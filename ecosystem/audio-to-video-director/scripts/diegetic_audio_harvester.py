#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v15.0.0 — Diegetic Audio Micro-Harvester & Offline Whisper Word-Sync Engine
(`diegetic_audio_harvester.py`).

100% Pure Python 3.9+ standard library + FFmpeg/FFprobe subprocess calls (with graceful optional
probing for local `faster_whisper` / `whisper` offline transcription engines).
Project-agnostic, location-agnostic, read-only toward all raw media directories.

Core Capabilities:
1. `classify_clip_diegetic_audio`: Multi-band FFmpeg acoustic forensics separating raw footage
   audio into 5 deterministic buckets (`clean_speech_or_call`, `clean_foley_nat_sound`,
   `pa_music_bleed`, `wind_or_handling_noise`, `no_audio`) to prevent festival/mall PA music
   or wind rumble from clashing with a custom score while preserving authentic foley texture.
2. `harvest_folder_diegetic_audio`: Parallel read-only directory/list scanner that aggregates
   bucket statistics and schedules `1.0s-1.8s` `nat_sound_pop_windows` strictly inside non-speech
   gaps of `speech_windows` (or act-paced across the edit when `speech_windows` is omitted).
3. `render_diegetic_natsound_bed_wav`: Renders an exact-duration `48 kHz` stereo WAV bed by
   harvesting raw audio exclusively from clean foley/speech segments, muting PA bleed & wind
   segments (or optionally bridging clean neighboring room tone at `-22 dB`), applying clean EQ
   (`highpass=f=140,lowpass=f=11000`), click-free `80 ms` boundary fades, voiceover ducking
   (`base_bed_db`), and smooth real-world breath lifts (`nat_pop_db`) during `nat_pop_windows`.
4. `probe_and_load_offline_whisper`: Detects local offline `faster_whisper` / `whisper` CLI
   installations without throwing and converts Whisper word-level JSON (`segments[].words[]` or
   flat `words[]`) into CineFlow `word_events` and grouped `2-4` word kinetic caption cards.
"""

from __future__ import annotations

import argparse
import array
import concurrent.futures
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union


DIEGETIC_AUDIO_BUCKETS: Tuple[str, ...] = (
    "clean_speech_or_call",
    "clean_foley_nat_sound",
    "pa_music_bleed",
    "wind_or_handling_noise",
    "no_audio",
)

SUPPORTED_MEDIA_EXTS: Tuple[str, ...] = (
    ".mp4",
    ".mov",
    ".mkv",
    ".wav",
    ".m4a",
)

_BUCKET_ACTION_MAP: Dict[str, Tuple[str, float]] = {
    "clean_speech_or_call": ("keep_primary_0db", 0.0),
    "clean_foley_nat_sound": ("weave_bed_and_nat_pop", -17.0),
    "pa_music_bleed": ("mute_pa_bleed", -96.0),
    "wind_or_handling_noise": ("mute_wind", -96.0),
    "no_audio": ("mute_silent", -96.0),
}

_LABELED_VOL_RE = re.compile(
    r"\[volumedetect@(full|low|speech|high)[^\]]*\]\s+mean_volume:\s*([-+]?\d+(?:\.\d+)?)\s*dB"
)
_GENERIC_VOL_RE = re.compile(r"mean_volume:\s*([-+]?\d+(?:\.\d+)?)\s*dB")
_SILENCE_START_RE = re.compile(r"silence_start:\s*([-+]?\d+(?:\.\d+)?)")
_SILENCE_END_RE = re.compile(
    r"silence_end:\s*([-+]?\d+(?:\.\d+)?)\s*\|\s*silence_duration:\s*([-+]?\d+(?:\.\d+)?)"
)
_CLAUSE_END_CHARS = frozenset(".!?؟،,;؛:—–")

_SILENT_FLOOR_DB = -91.0
_DEFAULT_FADE_S = 0.08
_MIN_NAT_POP_S = 1.0
_MAX_NAT_POP_S = 1.8
_TARGET_NAT_POP_S = 1.5


def _norm_path_key(path_value: Union[str, Path]) -> str:
    """Normalize a filesystem path into a deterministic cross-platform lookup key."""
    raw = str(path_value or "").strip()
    if not raw:
        return ""
    try:
        resolved = str(Path(raw).expanduser().resolve())
    except OSError:
        resolved = raw
    return os.path.normcase(os.path.normpath(resolved))


def _db_to_linear(db_value: float) -> float:
    """Convert decibels to a positive linear amplitude multiplier."""
    if db_value <= -120.0:
        return 0.0
    return float(10.0 ** (db_value / 20.0))


def _ffprobe_audio_stream_info(clip_path: Path) -> Dict[str, Any]:
    """Probe audio stream existence and clip duration via `ffprobe` (read-only)."""
    if not clip_path.is_file():
        return {"exists": False, "has_audio": False, "duration_s": 0.0}

    ffprobe_bin = shutil.which("ffprobe") or "ffprobe"
    try:
        proc = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-print_format",
                "json",
                "-show_streams",
                "-show_format",
                str(clip_path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return {"exists": True, "has_audio": False, "duration_s": 0.0}

    if proc.returncode != 0 or not proc.stdout.strip():
        return {"exists": True, "has_audio": False, "duration_s": 0.0}

    try:
        payload = json.loads(proc.stdout)
    except ValueError:
        return {"exists": True, "has_audio": False, "duration_s": 0.0}

    streams = payload.get("streams")
    if not isinstance(streams, list):
        streams = []
    audio_stream = next(
        (s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"),
        None,
    )
    video_stream = next(
        (s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"),
        None,
    )

    fmt_obj = payload.get("format")
    if not isinstance(fmt_obj, dict):
        fmt_obj = {}

    duration_s = 0.0
    for candidate in (
        fmt_obj.get("duration"),
        audio_stream.get("duration") if isinstance(audio_stream, dict) else None,
        video_stream.get("duration") if isinstance(video_stream, dict) else None,
    ):
        if candidate is None:
            continue
        try:
            parsed = float(candidate)
        except (TypeError, ValueError):
            continue
        if parsed > 0.0:
            duration_s = parsed
            break

    return {
        "exists": True,
        "has_audio": audio_stream is not None,
        "duration_s": round(max(0.0, duration_s), 4),
    }


def _parse_silence_ratio(stderr_text: str, eff_sample_s: float) -> float:
    """Compute fraction of sampled audio spent in silence from FFmpeg `silencedetect` logs."""
    if eff_sample_s <= 0.0:
        return 1.0

    total_silence = 0.0
    open_start: Optional[float] = None
    for line in stderr_text.splitlines():
        start_match = _SILENCE_START_RE.search(line)
        if start_match is not None:
            try:
                open_start = max(0.0, float(start_match.group(1)))
            except ValueError:
                open_start = None
            continue
        end_match = _SILENCE_END_RE.search(line)
        if end_match is not None:
            try:
                end_t = float(end_match.group(1))
                dur_t = float(end_match.group(2))
            except ValueError:
                open_start = None
                continue
            if open_start is not None:
                clipped = max(0.0, min(end_t, eff_sample_s) - open_start)
                total_silence += clipped
            else:
                total_silence += max(0.0, dur_t)
            open_start = None

    if open_start is not None and open_start < eff_sample_s:
        total_silence += eff_sample_s - open_start

    return round(min(1.0, max(0.0, total_silence / max(0.05, eff_sample_s))), 4)


def _measure_single_band_mean_db(
    ffmpeg_bin: str,
    clip_path: Path,
    eff_sample_s: float,
    band_filter: str,
) -> float:
    """Fallback single-band FFmpeg `volumedetect` measurement."""
    af_chain = f"atrim=0:{eff_sample_s:.3f},asetpts=PTS-STARTPTS,aresample=48000"
    if band_filter:
        af_chain = f"{af_chain},{band_filter}"
    af_chain = f"{af_chain},volumedetect"
    try:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-hide_banner",
                "-nostats",
                "-v",
                "info",
                "-i",
                str(clip_path),
                "-vn",
                "-t",
                f"{eff_sample_s:.3f}",
                "-af",
                af_chain,
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=25,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return _SILENT_FLOOR_DB

    matches = _GENERIC_VOL_RE.findall(proc.stderr or "")
    if not matches:
        return _SILENT_FLOOR_DB
    try:
        return float(matches[-1])
    except ValueError:
        return _SILENT_FLOOR_DB


def _measure_acoustic_bands(clip_path: Path, eff_sample_s: float) -> Dict[str, float]:
    """Run single-pass multi-band FFmpeg acoustic forensics on up to `eff_sample_s` seconds."""
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    dur_str = f"{eff_sample_s:.3f}"
    filter_complex = (
        f"[0:a]atrim=0:{dur_str},asetpts=PTS-STARTPTS,aresample=48000,asplit=4[f][l][s][h];"
        "[f]volumedetect@full[of];"
        "[l]lowpass=f=110,volumedetect@low[ol];"
        "[s]highpass=f=300,lowpass=f=3400,silencedetect=noise=-34dB:d=0.20,volumedetect@speech[os];"
        "[h]highpass=f=2400,volumedetect@high[oh]"
    )

    stderr_text = ""
    try:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-hide_banner",
                "-nostats",
                "-v",
                "info",
                "-t",
                dur_str,
                "-i",
                str(clip_path),
                "-vn",
                "-filter_complex",
                filter_complex,
                "-map",
                "[of]",
                "-map",
                "[ol]",
                "-map",
                "[os]",
                "-map",
                "[oh]",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
        stderr_text = proc.stderr or ""
    except (OSError, subprocess.SubprocessError):
        return {
            "full_rms_db": _SILENT_FLOOR_DB,
            "low_rms_db": _SILENT_FLOOR_DB,
            "speech_rms_db": _SILENT_FLOOR_DB,
            "high_rms_db": _SILENT_FLOOR_DB,
            "silence_ratio": 1.0,
        }

    band_values: Dict[str, float] = {}
    for label, val_str in _LABELED_VOL_RE.findall(stderr_text):
        try:
            band_values[label] = float(val_str)
        except ValueError:
            continue

    # Graceful compatibility fallback if an older FFmpeg build omitted `@name` prefixes
    if len(band_values) < 4:
        band_specs = (
            ("full", ""),
            ("low", "lowpass=f=110"),
            ("speech", "highpass=f=300,lowpass=f=3400"),
            ("high", "highpass=f=2400"),
        )
        for key, flt in band_specs:
            if key not in band_values:
                band_values[key] = _measure_single_band_mean_db(
                    ffmpeg_bin, clip_path, eff_sample_s, flt
                )

    silence_ratio = _parse_silence_ratio(stderr_text, eff_sample_s)
    return {
        "full_rms_db": round(band_values.get("full", _SILENT_FLOOR_DB), 2),
        "low_rms_db": round(band_values.get("low", _SILENT_FLOOR_DB), 2),
        "speech_rms_db": round(band_values.get("speech", _SILENT_FLOOR_DB), 2),
        "high_rms_db": round(band_values.get("high", _SILENT_FLOOR_DB), 2),
        "silence_ratio": silence_ratio,
    }


def _classify_metrics(has_audio: bool, metrics: Dict[str, float]) -> Tuple[str, bool]:
    """Map acoustic metrics deterministically to `(bucket, nat_pop_eligible)`."""
    full_db = float(metrics.get("full_rms_db", _SILENT_FLOOR_DB))
    low_db = float(metrics.get("low_rms_db", _SILENT_FLOOR_DB))
    speech_db = float(metrics.get("speech_rms_db", _SILENT_FLOOR_DB))
    high_db = float(metrics.get("high_rms_db", _SILENT_FLOOR_DB))
    silence_ratio = float(metrics.get("silence_ratio", 1.0))

    if not has_audio or full_db < -62.0:
        return ("no_audio", False)

    if (low_db - full_db) >= -3.0 and high_db < -42.0:
        return ("wind_or_handling_noise", False)

    # Rich pure high-frequency shimmer (e.g., close-up sizzling grill / pouring) dominates
    # above the speech/mid band without loudspeaker bass/mid music body.
    is_pure_hf_sizzle = (
        high_db >= -36.0
        and (high_db - speech_db) >= 3.0
        and low_db < (full_db - 8.0)
    )

    if full_db >= -26.5 and silence_ratio < 0.06 and not is_pure_hf_sizzle:
        return ("pa_music_bleed", False)

    if (
        speech_db >= -30.0
        and silence_ratio >= 0.06
        and (speech_db - low_db) >= 3.0
    ):
        return ("clean_speech_or_call", True)

    nat_pop_eligible = bool(full_db >= -48.0 or high_db >= -44.0)
    return ("clean_foley_nat_sound", nat_pop_eligible)


def classify_clip_diegetic_audio(
    clip_path: Union[str, Path],
    *,
    sample_s: float = 5.0,
) -> Dict[str, Any]:
    """Classify a single media clip's diegetic audio track into one of 5 actionable buckets.

    Uses `ffprobe` to confirm audio stream existence & duration, followed by multi-band FFmpeg
    acoustic forensics (`full`, `<110 Hz`, `300-3400 Hz` + `silencedetect`, `>2400 Hz`) on up to
    `sample_s` seconds of audio. Never writes to the clip's directory.
    """
    path_obj = Path(clip_path)
    probe = _ffprobe_audio_stream_info(path_obj)
    duration_s = float(probe.get("duration_s", 0.0))
    has_audio = bool(probe.get("has_audio", False))

    if not has_audio or duration_s <= 0.0:
        metrics = {
            "full_rms_db": _SILENT_FLOOR_DB,
            "low_rms_db": _SILENT_FLOOR_DB,
            "speech_rms_db": _SILENT_FLOOR_DB,
            "high_rms_db": _SILENT_FLOOR_DB,
            "silence_ratio": 1.0,
        }
        bucket = "no_audio"
        nat_pop_eligible = False
    else:
        eff_sample_s = min(duration_s, max(0.25, float(sample_s)))
        metrics = _measure_acoustic_bands(path_obj, eff_sample_s)
        bucket, nat_pop_eligible = _classify_metrics(True, metrics)

    action, gain_db = _BUCKET_ACTION_MAP[bucket]
    return {
        "path": str(path_obj),
        "id": path_obj.stem,
        "duration_s": round(duration_s, 3),
        "bucket": bucket,
        "recommended_action": action,
        "recommended_gain_db": gain_db,
        "nat_pop_eligible": nat_pop_eligible,
        "metrics": metrics,
    }


def _discover_media_paths(
    inputs_or_dir: Union[str, Path, Sequence[Union[str, Path]]],
) -> List[Path]:
    """Collect deduplicated media file paths in deterministic order (100% read-only)."""
    raw_items: List[Union[str, Path]]
    if isinstance(inputs_or_dir, (str, Path)):
        raw_items = [inputs_or_dir]
    else:
        raw_items = list(inputs_or_dir)

    discovered: List[Path] = []
    seen: Set[str] = set()

    def _add_file(candidate: Path) -> None:
        key = _norm_path_key(candidate)
        if key and key not in seen:
            seen.add(key)
            discovered.append(candidate)

    for item in raw_items:
        p = Path(item)
        if p.is_dir():
            direct = sorted(
                child
                for child in p.iterdir()
                if child.is_file() and child.suffix.lower() in SUPPORTED_MEDIA_EXTS
            )
            for child in direct:
                _add_file(child)
        elif p.is_file():
            _add_file(p)
        elif not isinstance(inputs_or_dir, (str, Path)):
            # Keep explicit non-existent file entries so caller sees `no_audio` classification
            _add_file(p)

    return discovered


def _build_clip_lookup(clips: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Build multi-key lookup mapping normalized path, basename, and stem ID to clip dicts."""
    lookup: Dict[str, Dict[str, Any]] = {}
    for clip in clips:
        if not isinstance(clip, dict):
            continue
        p_str = str(clip.get("path", "")).strip()
        cid = str(clip.get("id", "")).strip()
        if p_str:
            norm_k = _norm_path_key(p_str)
            if norm_k:
                lookup[f"path:{norm_k}"] = clip
            name_k = Path(p_str).name.lower()
            if name_k and f"name:{name_k}" not in lookup:
                lookup[f"name:{name_k}"] = clip
            stem_k = Path(p_str).stem.lower()
            if stem_k and f"id:{stem_k}" not in lookup:
                lookup[f"id:{stem_k}"] = clip
        if cid:
            id_k = cid.lower()
            if f"id:{id_k}" not in lookup:
                lookup[f"id:{id_k}"] = clip
    return lookup


def _lookup_segment_clip(
    seg: Dict[str, Any],
    clip_lookup: Dict[str, Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    """Resolve an EDL segment dict to its harvested clip classification dict."""
    src_path = str(
        seg.get("source_path") or seg.get("path") or seg.get("clip_path") or ""
    ).strip()
    src_id = str(seg.get("source_id") or seg.get("id") or "").strip()

    if src_path:
        norm_k = f"path:{_norm_path_key(src_path)}"
        if norm_k in clip_lookup:
            return clip_lookup[norm_k]
        name_k = f"name:{Path(src_path).name.lower()}"
        if name_k in clip_lookup:
            return clip_lookup[name_k]
        stem_k = f"id:{Path(src_path).stem.lower()}"
        if stem_k in clip_lookup:
            return clip_lookup[stem_k]
    if src_id:
        id_k = f"id:{src_id.lower()}"
        if id_k in clip_lookup:
            return clip_lookup[id_k]
    return None


def _normalize_edl_segments(
    edl_segments: Optional[Sequence[Dict[str, Any]]],
    clip_lookup: Dict[str, Dict[str, Any]],
    *,
    total_duration_s: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """Normalize EDL segments into sorted timeline spans with trim bounds and clip metadata."""
    if not edl_segments:
        return []

    normalized: List[Dict[str, Any]] = []
    cursor = 0.0
    for idx, seg in enumerate(edl_segments):
        if not isinstance(seg, dict):
            continue
        src_path = str(
            seg.get("source_path") or seg.get("path") or seg.get("clip_path") or ""
        ).strip()
        src_id = str(
            seg.get("source_id") or seg.get("id") or (Path(src_path).stem if src_path else f"seg_{idx:02d}")
        ).strip()

        trim_start = float(seg.get("trim_start_s", seg.get("in_s", 0.0)) or 0.0)
        trim_start = max(0.0, trim_start)

        has_tl = ("tl_start_s" in seg) and ("tl_end_s" in seg)
        has_se = ("start_s" in seg) and ("end_s" in seg)
        if has_tl:
            tl_start = max(0.0, float(seg["tl_start_s"]))
            tl_end = max(tl_start, float(seg["tl_end_s"]))
        elif has_se:
            tl_start = max(0.0, float(seg["start_s"]))
            tl_end = max(tl_start, float(seg["end_s"]))
        else:
            raw_dur = seg.get("duration_s")
            if raw_dur is not None:
                dur = max(0.0, float(raw_dur))
            elif "trim_end_s" in seg:
                dur = max(0.0, float(seg["trim_end_s"]) - trim_start)
            else:
                clip_ref = _lookup_segment_clip(seg, clip_lookup)
                dur = float(clip_ref["duration_s"]) if clip_ref is not None else 0.0
            tl_start = cursor
            tl_end = cursor + dur

        if total_duration_s is not None and total_duration_s > 0.0:
            if tl_start >= total_duration_s:
                continue
            tl_end = min(total_duration_s, tl_end)

        seg_dur = tl_end - tl_start
        if seg_dur <= 0.01:
            continue

        cursor = max(cursor, tl_end)
        clip_info = _lookup_segment_clip(seg, clip_lookup)
        normalized.append(
            {
                "index": idx,
                "segment_id": str(seg.get("segment_id") or f"seg_{idx + 1:02d}"),
                "source_id": src_id,
                "source_path": src_path or (str(clip_info.get("path", "")) if clip_info else ""),
                "trim_start_s": round(trim_start, 4),
                "tl_start_s": round(tl_start, 4),
                "tl_end_s": round(tl_end, 4),
                "duration_s": round(seg_dur, 4),
                "clip": clip_info,
            }
        )

    normalized.sort(key=lambda item: (item["tl_start_s"], item["index"]))
    return normalized


def _normalize_speech_windows(
    speech_windows: Optional[Sequence[Dict[str, float]]],
    total_duration_s: float,
) -> List[Tuple[float, float]]:
    """Normalize, clamp, sort, and merge speech windows into non-overlapping intervals."""
    if not speech_windows or total_duration_s <= 0.0:
        return []
    raw: List[Tuple[float, float]] = []
    for win in speech_windows:
        if not isinstance(win, dict):
            continue
        raw_start = win.get("start_s", win.get("start"))
        raw_end = win.get("end_s", win.get("end"))
        if raw_start is None or raw_end is None:
            continue
        start_t = max(0.0, min(total_duration_s, float(raw_start)))
        end_t = max(0.0, min(total_duration_s, float(raw_end)))
        if end_t > start_t:
            raw.append((start_t, end_t))
    if not raw:
        return []
    raw.sort(key=lambda pair: pair[0])
    merged: List[Tuple[float, float]] = [raw[0]]
    for start_t, end_t in raw[1:]:
        prev_start, prev_end = merged[-1]
        if start_t <= prev_end + 0.02:
            merged[-1] = (prev_start, max(prev_end, end_t))
        else:
            merged.append((start_t, end_t))
    return merged


def _compute_non_speech_gaps(
    merged_speech: Sequence[Tuple[float, float]],
    total_duration_s: float,
) -> List[Tuple[float, float]]:
    """Return all complementary non-speech intervals within `[0.0, total_duration_s]`."""
    if total_duration_s <= 0.0:
        return []
    if not merged_speech:
        return [(0.0, total_duration_s)]

    gaps: List[Tuple[float, float]] = []
    cursor = 0.0
    for s_start, s_end in merged_speech:
        if s_start > cursor + 0.01:
            gaps.append((cursor, s_start))
        cursor = max(cursor, s_end)
    if total_duration_s > cursor + 0.01:
        gaps.append((cursor, total_duration_s))
    return gaps


def _compute_nat_sound_pop_windows(
    clips: Sequence[Dict[str, Any]],
    edl_segments: Optional[Sequence[Dict[str, Any]]],
    speech_windows: Optional[Sequence[Dict[str, float]]],
    total_duration_s: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """Schedule `1.0s-1.8s` real-world nat-sound pop windows strictly inside eligible spans.

    When `speech_windows` is provided, pop windows are placed strictly inside non-speech gaps
    that overlap a `nat_pop_eligible` EDL clip (or folder clip when EDL is omitted).
    When `speech_windows` is omitted, pop windows are evenly paced across acts.
    """
    clip_lookup = _build_clip_lookup(clips)
    eligible_clips = [c for c in clips if bool(c.get("nat_pop_eligible", False))]

    norm_edl = _normalize_edl_segments(
        edl_segments, clip_lookup, total_duration_s=total_duration_s
    )

    if total_duration_s is not None and total_duration_s > 0.0:
        timeline_s = float(total_duration_s)
    elif norm_edl:
        timeline_s = max(seg["tl_end_s"] for seg in norm_edl)
    elif speech_windows:
        max_sw = 0.0
        for sw in speech_windows:
            if isinstance(sw, dict):
                val = sw.get("end_s", sw.get("end", 0.0))
                max_sw = max(max_sw, float(val or 0.0))
        timeline_s = max_sw + 1.5
    else:
        timeline_s = sum(float(c.get("duration_s", 0.0)) for c in clips)

    if timeline_s < _MIN_NAT_POP_S:
        return []

    # Build list of eligible timeline spans: (start, end, source_id, source_path, bucket)
    eligible_spans: List[Tuple[float, float, str, str, str]] = []
    if norm_edl:
        for seg in norm_edl:
            clip_info = seg.get("clip")
            if isinstance(clip_info, dict) and bool(clip_info.get("nat_pop_eligible", False)):
                eligible_spans.append(
                    (
                        float(seg["tl_start_s"]),
                        float(seg["tl_end_s"]),
                        str(seg["source_id"]),
                        str(seg["source_path"]),
                        str(clip_info.get("bucket", "clean_foley_nat_sound")),
                    )
                )
    elif eligible_clips:
        # No EDL supplied: treat timeline as backed by eligible harvested clips
        cursor = 0.0
        per_clip_fallback = timeline_s / float(len(eligible_clips))
        for clip in eligible_clips:
            span_dur = float(clip.get("duration_s", 0.0))
            if span_dur <= 0.0:
                span_dur = per_clip_fallback
            end_t = min(timeline_s, cursor + span_dur)
            if end_t > cursor:
                eligible_spans.append(
                    (
                        cursor,
                        end_t,
                        str(clip.get("id", "")),
                        str(clip.get("path", "")),
                        str(clip.get("bucket", "clean_foley_nat_sound")),
                    )
                )
            cursor = end_t
        if cursor < timeline_s and eligible_spans:
            last = eligible_spans[-1]
            eligible_spans[-1] = (last[0], timeline_s, last[2], last[3], last[4])

    if not eligible_spans:
        return []

    # Build merged contiguous eligible spans fallback for short adjacent clean cuts
    sorted_elig = sorted(eligible_spans, key=lambda sp: (sp[0], sp[1]))
    merged_elig: List[Tuple[float, float, str, str, str]] = []
    for sp in sorted_elig:
        if merged_elig and sp[0] <= merged_elig[-1][1] + 0.05:
            prev = merged_elig[-1]
            merged_elig[-1] = (prev[0], max(prev[1], sp[1]), prev[2], prev[3], prev[4])
        else:
            merged_elig.append(sp)

    merged_speech = _normalize_speech_windows(speech_windows, timeline_s)
    pop_windows: List[Dict[str, Any]] = []

    if merged_speech:
        gaps = _compute_non_speech_gaps(merged_speech, timeline_s)
        for gap_start, gap_end in gaps:
            gap_len = gap_end - gap_start
            if gap_len < _MIN_NAT_POP_S:
                continue
            # Intersect gap with eligible spans (fall back to contiguous merged spans if needed)
            candidates: List[Tuple[float, float, str, str, str]] = []
            for sp_s, sp_e, src_id, src_path, bkt in eligible_spans:
                ov_s = max(gap_start, sp_s)
                ov_e = min(gap_end, sp_e)
                if ov_e - ov_s >= _MIN_NAT_POP_S:
                    candidates.append((ov_s, ov_e, src_id, src_path, bkt))
            if not candidates:
                for sp_s, sp_e, src_id, src_path, bkt in merged_elig:
                    ov_s = max(gap_start, sp_s)
                    ov_e = min(gap_end, sp_e)
                    if ov_e - ov_s >= _MIN_NAT_POP_S:
                        candidates.append((ov_s, ov_e, src_id, src_path, bkt))
            if not candidates:
                continue
            # Prefer clean_foley_nat_sound over speech if both overlap the same gap, else longest
            candidates.sort(
                key=lambda item: (
                    1 if item[4] == "clean_foley_nat_sound" else 0,
                    item[1] - item[0],
                ),
                reverse=True,
            )
            ov_s, ov_e, src_id, src_path, bkt = candidates[0]
            avail = ov_e - ov_s
            margin = min(0.08, max(0.0, (avail - _MIN_NAT_POP_S) * 0.25))
            safe_s = ov_s + margin
            safe_e = ov_e - margin
            safe_len = safe_e - safe_s
            if safe_len < _MIN_NAT_POP_S:
                continue

            # Place 1 pop per short gap, or spaced pops in long non-speech gaps
            n_slots = max(1, min(3, int(safe_len // 6.0) + 1))
            slot_step = safe_len / float(n_slots)
            for slot_idx in range(n_slots):
                slot_center = safe_s + (slot_idx + 0.5) * slot_step
                pop_dur = min(_MAX_NAT_POP_S, max(_MIN_NAT_POP_S, min(safe_len, _TARGET_NAT_POP_S)))
                win_s = max(safe_s, min(safe_e - pop_dur, slot_center - pop_dur * 0.5))
                win_e = min(safe_e, win_s + pop_dur)
                if (win_e - win_s) < (_MIN_NAT_POP_S - 1e-4):
                    continue
                if pop_windows and win_s < pop_windows[-1]["end_s"] + 0.25:
                    continue
                pop_windows.append(
                    {
                        "start_s": round(win_s, 3),
                        "end_s": round(win_e, 3),
                        "duration_s": round(win_e - win_s, 3),
                        "source_id": src_id,
                        "source_path": src_path,
                        "bucket": bkt,
                        "reason": "non_speech_gap_nat_pop",
                    }
                )
        return pop_windows

    # Omitted speech_windows: evenly pace nat-sound pops across editorial acts
    act_count = max(1, min(4, int(timeline_s // 5.0) + (1 if timeline_s >= _MIN_NAT_POP_S else 0)))
    if timeline_s < 4.0:
        act_count = 1
    elif timeline_s < 10.0:
        act_count = min(2, act_count)

    act_centers = [
        timeline_s * (idx + 0.5) / float(act_count) for idx in range(act_count)
    ]
    used_intervals: List[Tuple[float, float]] = []

    for center in act_centers:
        # Find eligible span nearest to act center with >= 1.0s duration
        viable = [
            sp for sp in eligible_spans if (sp[1] - sp[0]) >= _MIN_NAT_POP_S
        ]
        if not viable:
            viable = [
                sp for sp in merged_elig if (sp[1] - sp[0]) >= _MIN_NAT_POP_S
            ]
        if not viable:
            break
        viable.sort(
            key=lambda sp, target=center: (
                0.0 if sp[0] <= target <= sp[1] else min(abs(target - sp[0]), abs(target - sp[1])),
                0 if sp[4] == "clean_foley_nat_sound" else 1,
            )
        )
        for sp_s, sp_e, src_id, src_path, bkt in viable:
            span_len = sp_e - sp_s
            pop_dur = min(_MAX_NAT_POP_S, max(_MIN_NAT_POP_S, min(span_len, _TARGET_NAT_POP_S)))
            win_s = max(sp_s, min(sp_e - pop_dur, center - pop_dur * 0.5))
            win_e = min(sp_e, win_s + pop_dur)
            overlaps_existing = any(
                not (win_e + 0.25 <= u_s or win_s >= u_e + 0.25)
                for u_s, u_e in used_intervals
            )
            if overlaps_existing:
                continue
            used_intervals.append((win_s, win_e))
            pop_windows.append(
                {
                    "start_s": round(win_s, 3),
                    "end_s": round(win_e, 3),
                    "duration_s": round(win_e - win_s, 3),
                    "source_id": src_id,
                    "source_path": src_path,
                    "bucket": bkt,
                    "reason": "act_paced_nat_pop",
                }
            )
            break

    pop_windows.sort(key=lambda item: item["start_s"])
    return pop_windows


def harvest_folder_diegetic_audio(
    inputs_or_dir: Union[str, Path, Sequence[Union[str, Path]]],
    *,
    edl_segments: Optional[Sequence[Dict[str, Any]]] = None,
    speech_windows: Optional[Sequence[Dict[str, float]]] = None,
    max_workers: int = 4,
    sample_s: float = 5.0,
) -> Dict[str, Any]:
    """Scan a raw media folder or file list in parallel and plan diegetic nat-sound harvesting.

    100% read-only toward `inputs_or_dir`: never creates or modifies files in raw source folders.
    Returns bucket counts, categorized clip lists (`clean_foley_clips`, `clean_speech_clips`,
    `pa_bleed_muted_clips`), and optimal `1.0s-1.8s` `nat_sound_pop_windows`.
    """
    media_paths = _discover_media_paths(inputs_or_dir)
    workers = max(1, min(int(max_workers), max(1, len(media_paths))))

    if len(media_paths) > 1 and workers > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            clips = list(
                pool.map(
                    lambda p: classify_clip_diegetic_audio(p, sample_s=sample_s),
                    media_paths,
                )
            )
    else:
        clips = [
            classify_clip_diegetic_audio(p, sample_s=sample_s)
            for p in media_paths
        ]

    bucket_counts: Dict[str, int] = {bucket: 0 for bucket in DIEGETIC_AUDIO_BUCKETS}
    for clip in clips:
        bkt = clip["bucket"]
        bucket_counts[bkt] = bucket_counts.get(bkt, 0) + 1

    clean_foley_clips = [c for c in clips if c["bucket"] == "clean_foley_nat_sound"]
    clean_speech_clips = [c for c in clips if c["bucket"] == "clean_speech_or_call"]
    pa_bleed_muted_clips = [c for c in clips if c["bucket"] == "pa_music_bleed"]
    wind_muted_clips = [c for c in clips if c["bucket"] == "wind_or_handling_noise"]
    no_audio_clips = [c for c in clips if c["bucket"] == "no_audio"]

    nat_sound_pop_windows = _compute_nat_sound_pop_windows(
        clips=clips,
        edl_segments=edl_segments,
        speech_windows=speech_windows,
    )

    return {
        "total_clips": len(clips),
        "bucket_counts": bucket_counts,
        "clips": clips,
        "clean_foley_clips": clean_foley_clips,
        "clean_speech_clips": clean_speech_clips,
        "pa_bleed_muted_clips": pa_bleed_muted_clips,
        "wind_muted_clips": wind_muted_clips,
        "no_audio_clips": no_audio_clips,
        "nat_sound_pop_windows": nat_sound_pop_windows,
    }


def _extract_segment_pcm_s16le(
    source_path: Union[str, Path],
    *,
    trim_start_s: float,
    duration_s: float,
    sample_rate: int,
    bucket: str,
    loop_source: bool = False,
    gain_db: float = 0.0,
) -> bytes:
    """Extract clean EQ'd, fade-smoothed stereo `s16le` PCM for a single EDL segment."""
    src = Path(source_path)
    if not src.is_file() or duration_s <= 0.01:
        return b""

    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    fade_d = min(_DEFAULT_FADE_S, max(0.005, duration_s * 0.45))
    fade_out_st = max(0.0, duration_s - fade_d)

    if bucket == "clean_speech_or_call":
        eq_filter = "highpass=f=100,lowpass=f=12000"
    else:
        eq_filter = "highpass=f=140,lowpass=f=11000"

    af_parts = [
        eq_filter,
        f"afade=t=in:st=0:d={fade_d:.4f}",
        f"afade=t=out:st={fade_out_st:.4f}:d={fade_d:.4f}",
    ]
    if abs(gain_db) > 0.01:
        af_parts.append(f"volume={gain_db:.2f}dB")

    cmd: List[str] = [ffmpeg_bin, "-hide_banner", "-v", "error"]
    if loop_source:
        cmd.extend(["-stream_loop", "-1"])
    elif trim_start_s > 0.0:
        cmd.extend(["-ss", f"{trim_start_s:.4f}"])
    cmd.extend(
        [
            "-i",
            str(src),
            "-vn",
            "-t",
            f"{duration_s:.4f}",
            "-af",
            ",".join(af_parts),
            "-ac",
            "2",
            "-ar",
            str(int(sample_rate)),
            "-f",
            "s16le",
            "-",
        ]
    )

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return b""

    if proc.returncode != 0 or not proc.stdout:
        return b""

    usable = (len(proc.stdout) // 4) * 4
    return proc.stdout[:usable]


def _pick_roomtone_bridge_clip(
    seg_index: int,
    norm_edl: Sequence[Dict[str, Any]],
    clean_foley_clips: Sequence[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    """Select the nearest or cleanest `clean_foley_nat_sound` clip for gentle roomtone bridging."""
    best_neighbor: Optional[Dict[str, Any]] = None
    best_dist = 10**9
    for idx, other in enumerate(norm_edl):
        clip = other.get("clip")
        if not isinstance(clip, dict):
            continue
        if clip.get("bucket") != "clean_foley_nat_sound":
            continue
        if not Path(str(clip.get("path", ""))).is_file():
            continue
        dist = abs(idx - seg_index)
        if dist < best_dist:
            best_dist = dist
            best_neighbor = clip
    if best_neighbor is not None:
        return best_neighbor

    valid_foley = [
        c
        for c in clean_foley_clips
        if isinstance(c, dict) and Path(str(c.get("path", ""))).is_file()
    ]
    if not valid_foley:
        return None
    def _foley_rms_distance(clip_obj: Dict[str, Any]) -> float:
        metrics_obj = clip_obj.get("metrics")
        if not isinstance(metrics_obj, dict):
            return 100.0
        return abs(float(metrics_obj.get("full_rms_db", -34.0)) - (-34.0))

    valid_foley.sort(key=_foley_rms_distance)
    return valid_foley[0]


def _build_bed_volume_expression(
    nat_pop_windows: Sequence[Dict[str, Any]],
    *,
    base_bed_db: float,
    nat_pop_db: float,
) -> str:
    """Build an FFmpeg frame-evaluated volume expression for bed ducking & smooth nat-sound pops."""
    base_lin = _db_to_linear(base_bed_db)
    pop_lin = _db_to_linear(nat_pop_db)
    delta_lin = pop_lin - base_lin

    if not nat_pop_windows or abs(delta_lin) < 1e-5:
        return f"{base_lin:.6f}"

    terms: List[str] = []
    for win in nat_pop_windows:
        p0 = float(win.get("start_s", 0.0))
        p1 = float(win.get("end_s", p0))
        dur = p1 - p0
        if dur <= 0.05:
            continue
        ramp = min(0.15, max(0.03, dur * 0.25))
        term = (
            f"(between(t,{p0:.3f},{p1:.3f})"
            f"*min(1,min((t-{p0:.3f})/{ramp:.3f},({p1:.3f}-t)/{ramp:.3f})))"
        )
        terms.append(term)

    if not terms:
        return f"{base_lin:.6f}"

    pop_sum = "+".join(terms)
    return f"{base_lin:.6f}+({delta_lin:.6f})*min(1,{pop_sum})"


def _apply_bed_envelope_ffmpeg(
    raw_pcm: bytes,
    *,
    sample_rate: int,
    volume_expr: str,
) -> bytes:
    """Apply smooth dynamic gain envelope & zero-latency safety limiter via FFmpeg pipe."""
    if not raw_pcm:
        return raw_pcm
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    filter_chain = (
        f"volume='{volume_expr}':eval=frame,"
        "alimiter=limit=0.95:attack=5:release=50:level=disabled:latency=enabled"
    )

    def _run_pipe(use_script: bool) -> bytes:
        if use_script:
            with tempfile.TemporaryDirectory(prefix="cineflow_diegetic_") as tmp_dir:
                script_path = Path(tmp_dir) / "bed_envelope.af"
                script_path.write_text(filter_chain, encoding="utf-8")
                proc = subprocess.run(
                    [
                        ffmpeg_bin,
                        "-hide_banner",
                        "-v",
                        "error",
                        "-f",
                        "s16le",
                        "-ar",
                        str(int(sample_rate)),
                        "-ac",
                        "2",
                        "-i",
                        "pipe:0",
                        "-filter_script:a",
                        str(script_path),
                        "-f",
                        "s16le",
                        "-ar",
                        str(int(sample_rate)),
                        "-ac",
                        "2",
                        "pipe:1",
                    ],
                    input=raw_pcm,
                    capture_output=True,
                    timeout=60,
                    check=False,
                )
        else:
            proc = subprocess.run(
                [
                    ffmpeg_bin,
                    "-hide_banner",
                    "-v",
                    "error",
                    "-f",
                    "s16le",
                    "-ar",
                    str(int(sample_rate)),
                    "-ac",
                    "2",
                    "-i",
                    "pipe:0",
                    "-af",
                    filter_chain,
                    "-f",
                    "s16le",
                    "-ar",
                    str(int(sample_rate)),
                    "-ac",
                    "2",
                    "pipe:1",
                ],
                input=raw_pcm,
                capture_output=True,
                timeout=60,
                check=False,
            )
        if proc.returncode != 0 or not proc.stdout:
            return b""
        return proc.stdout

    try:
        processed = _run_pipe(len(filter_chain) > 1500)
    except (OSError, subprocess.SubprocessError):
        processed = b""

    return processed if processed else raw_pcm


def render_diegetic_natsound_bed_wav(
    edl_segments: Sequence[Dict[str, Any]],
    harvest_report: Dict[str, Any],
    out_wav: Union[str, Path],
    *,
    total_duration_s: float,
    speech_windows: Optional[Sequence[Dict[str, float]]] = None,
    base_bed_db: float = -17.0,
    nat_pop_db: float = -7.5,
    sample_rate: int = 48000,
    bridge_clean_roomtone: bool = False,
    roomtone_bridge_db: float = -22.0,
) -> Dict[str, Any]:
    """Render an exact-duration stereo WAV diegetic nat-sound bed from harvested clean footage.

    Extracts audio exclusively from segments classified as `clean_foley_nat_sound` or
    `clean_speech_or_call`, mutes `pa_music_bleed` and `wind_or_handling_noise` segments to
    silence (or gently bridges clean neighboring room tone at `-22 dB` when
    `bridge_clean_roomtone=True`), applies clean EQ (`highpass=f=140,lowpass=f=11000`) with
    click-free `80 ms` boundary fades, ducks to `base_bed_db` under voiceover windows, and lifts
    smoothly to `nat_pop_db` during `nat_sound_pop_windows`.
    """
    eff_duration = max(0.1, float(total_duration_s))
    sr = max(8000, int(sample_rate))
    total_frames = max(1, int(round(eff_duration * sr)))
    total_samples = total_frames * 2

    report_clips: List[Dict[str, Any]] = []
    if isinstance(harvest_report, dict):
        raw_clips = harvest_report.get("clips")
        if isinstance(raw_clips, list):
            report_clips = [c for c in raw_clips if isinstance(c, dict)]
        else:
            for key in (
                "clean_foley_clips",
                "clean_speech_clips",
                "pa_bleed_muted_clips",
                "wind_muted_clips",
                "no_audio_clips",
            ):
                bucket_list = harvest_report.get(key)
                if isinstance(bucket_list, list):
                    report_clips.extend(c for c in bucket_list if isinstance(c, dict))

    clip_lookup = _build_clip_lookup(report_clips)

    # Ensure any EDL segment not present in harvest_report is classified on demand
    extra_clips: List[Dict[str, Any]] = []
    for seg in edl_segments:
        if not isinstance(seg, dict):
            continue
        if _lookup_segment_clip(seg, clip_lookup) is None:
            src_path = str(
                seg.get("source_path") or seg.get("path") or seg.get("clip_path") or ""
            ).strip()
            if src_path and Path(src_path).is_file():
                classified = classify_clip_diegetic_audio(src_path)
                extra_clips.append(classified)
                clip_lookup.update(_build_clip_lookup([classified]))

    all_clips = report_clips + extra_clips
    norm_edl = _normalize_edl_segments(
        edl_segments, clip_lookup, total_duration_s=eff_duration
    )

    # Compute exact nat_pop_windows aligned to EDL segments and speech_windows
    nat_pop_windows = _compute_nat_sound_pop_windows(
        clips=all_clips,
        edl_segments=edl_segments,
        speech_windows=speech_windows,
        total_duration_s=eff_duration,
    )

    clean_foley_pool = [
        c for c in all_clips if c.get("bucket") == "clean_foley_nat_sound"
    ]

    mix_buf = array.array("h", [0]) * total_samples
    occupied_end = 0
    harvested_segments = 0
    muted_pa_bleed_segments = 0
    muted_wind_segments = 0
    bridged_roomtone_segments = 0

    for idx, seg in enumerate(norm_edl):
        clip_info = seg.get("clip")
        bucket = (
            str(clip_info.get("bucket", "no_audio"))
            if isinstance(clip_info, dict)
            else "no_audio"
        )
        src_path = str(seg.get("source_path", ""))
        trim_start_s = float(seg["trim_start_s"])
        tl_start_s = float(seg["tl_start_s"])
        seg_dur = float(seg["duration_s"])

        pcm_bytes = b""
        if bucket in ("clean_foley_nat_sound", "clean_speech_or_call"):
            pcm_bytes = _extract_segment_pcm_s16le(
                src_path,
                trim_start_s=trim_start_s,
                duration_s=seg_dur,
                sample_rate=sr,
                bucket=bucket,
            )
            if pcm_bytes:
                harvested_segments += 1
        else:
            if bucket == "pa_music_bleed":
                muted_pa_bleed_segments += 1
            elif bucket == "wind_or_handling_noise":
                muted_wind_segments += 1

            if bridge_clean_roomtone:
                bridge_clip = _pick_roomtone_bridge_clip(idx, norm_edl, clean_foley_pool)
                if bridge_clip is not None:
                    # Relative pre-scale so after bed base_bed_db gain, bridge sits at roomtone_bridge_db
                    rel_bridge_db = min(0.0, float(roomtone_bridge_db) - float(base_bed_db))
                    pcm_bytes = _extract_segment_pcm_s16le(
                        str(bridge_clip["path"]),
                        trim_start_s=0.0,
                        duration_s=seg_dur,
                        sample_rate=sr,
                        bucket="clean_foley_nat_sound",
                        loop_source=True,
                        gain_db=rel_bridge_db,
                    )
                    if pcm_bytes:
                        bridged_roomtone_segments += 1

        if not pcm_bytes:
            continue

        seg_arr = array.array("h")
        seg_arr.frombytes(pcm_bytes)
        if sys.byteorder == "big":
            seg_arr.byteswap()

        start_sample = max(0, int(round(tl_start_s * sr)) * 2)
        if start_sample >= total_samples:
            continue
        copy_len = min(len(seg_arr), total_samples - start_sample)
        if copy_len <= 0:
            continue

        end_sample = start_sample + copy_len
        if start_sample >= occupied_end:
            # Fast non-overlapping slice copy
            mix_buf[start_sample:end_sample] = seg_arr[:copy_len]
        else:
            for offset in range(copy_len):
                val = mix_buf[start_sample + offset] + seg_arr[offset]
                if val > 32767:
                    val = 32767
                elif val < -32768:
                    val = -32768
                mix_buf[start_sample + offset] = val
        occupied_end = max(occupied_end, end_sample)

    if sys.byteorder == "big":
        mix_buf.byteswap()
    raw_pcm = mix_buf.tobytes()

    has_signal = (harvested_segments > 0) or (bridged_roomtone_segments > 0)
    if has_signal:
        vol_expr = _build_bed_volume_expression(
            nat_pop_windows,
            base_bed_db=float(base_bed_db),
            nat_pop_db=float(nat_pop_db),
        )
        final_pcm = _apply_bed_envelope_ffmpeg(
            raw_pcm,
            sample_rate=sr,
            volume_expr=vol_expr,
        )
    else:
        final_pcm = raw_pcm

    expected_bytes = total_frames * 4
    if len(final_pcm) < expected_bytes:
        final_pcm = final_pcm + (b"\x00" * (expected_bytes - len(final_pcm)))
    elif len(final_pcm) > expected_bytes:
        final_pcm = final_pcm[:expected_bytes]

    out_path = Path(out_wav)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(final_pcm)

    return {
        "wav_path": str(out_path),
        "duration_s": round(total_frames / float(sr), 4),
        "sample_rate": sr,
        "harvested_segments": harvested_segments,
        "muted_pa_bleed_segments": muted_pa_bleed_segments,
        "muted_wind_segments": muted_wind_segments,
        "bridged_roomtone_segments": bridged_roomtone_segments,
        "nat_pop_windows": nat_pop_windows,
    }


def _safe_find_module_spec(module_name: str) -> bool:
    """Safely check if a Python module is installed without importing or raising."""
    try:
        return importlib.util.find_spec(module_name) is not None
    except (ImportError, ValueError, AttributeError):
        return False


def _extract_word_events_from_payload(payload: Any) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Parse Whisper/faster-whisper JSON (`segments[].words[]` or flat `words[]`) into word_events."""
    raw_words: List[Dict[str, Any]] = []
    language: Optional[str] = None

    def _collect_word_item(item: Any) -> None:
        if not isinstance(item, dict):
            return
        text = str(item.get("word", item.get("text", ""))).strip()
        if not text:
            return
        raw_start = item.get("start_s", item.get("start"))
        raw_end = item.get("end_s", item.get("end"))
        if raw_start is None:
            return
        try:
            start_s = max(0.0, float(raw_start))
            end_s = float(raw_end) if raw_end is not None else (start_s + 0.15)
        except (TypeError, ValueError):
            return
        if end_s <= start_s:
            end_s = start_s + 0.04
        raw_words.append(
            {
                "word": text,
                "start_s": round(start_s, 3),
                "end_s": round(end_s, 3),
            }
        )

    def _collect_segment_item(seg: Any) -> None:
        if not isinstance(seg, dict):
            return
        seg_words = seg.get("words")
        if isinstance(seg_words, list) and seg_words:
            for w_item in seg_words:
                _collect_word_item(w_item)
            return
        # Graceful fallback for segment-level Whisper JSON lacking `words[]`
        seg_text = str(seg.get("text", "")).strip()
        tokens = [tok for tok in seg_text.split() if tok]
        if not tokens:
            return
        raw_s = seg.get("start_s", seg.get("start", 0.0))
        raw_e = seg.get("end_s", seg.get("end", raw_s))
        try:
            s_val = max(0.0, float(raw_s))
            e_val = max(s_val + 0.05 * len(tokens), float(raw_e))
        except (TypeError, ValueError):
            return
        step = (e_val - s_val) / float(len(tokens))
        for idx, tok in enumerate(tokens):
            w_s = s_val + idx * step
            w_e = s_val + (idx + 1) * step
            raw_words.append(
                {
                    "word": tok,
                    "start_s": round(w_s, 3),
                    "end_s": round(max(w_s + 0.03, w_e), 3),
                }
            )

    if isinstance(payload, dict):
        raw_lang = payload.get("language")
        if isinstance(raw_lang, str) and raw_lang.strip():
            language = raw_lang.strip()
        if isinstance(payload.get("words"), list) and payload["words"]:
            for item in payload["words"]:
                _collect_word_item(item)
        elif isinstance(payload.get("segments"), list):
            for seg in payload["segments"]:
                _collect_segment_item(seg)
    elif isinstance(payload, list):
        for entry in payload:
            if isinstance(entry, dict) and ("word" in entry):
                _collect_word_item(entry)
            else:
                _collect_segment_item(entry)

    raw_words.sort(key=lambda w: (w["start_s"], w["end_s"]))
    return (raw_words, language)


def _group_words_into_caption_cards(
    word_events: Sequence[Dict[str, Any]],
    *,
    min_words: int = 2,
    max_words: int = 4,
    pause_break_s: float = 0.45,
) -> List[Dict[str, Any]]:
    """Group word-level timing events into rhythmic `2-4` word kinetic caption cards."""
    if not word_events:
        return []

    min_w = max(1, int(min_words))
    max_w = max(min_w, int(max_words))
    cards: List[Dict[str, Any]] = []
    buf: List[Dict[str, Any]] = []
    total = len(word_events)

    def _flush() -> None:
        if not buf:
            return
        cards.append(
            {
                "text": " ".join(w["word"] for w in buf),
                "start_s": round(float(buf[0]["start_s"]), 3),
                "end_s": round(float(buf[-1]["end_s"]), 3),
                "words": list(buf),
            }
        )
        buf.clear()

    for idx, word_evt in enumerate(word_events):
        buf.append(word_evt)
        remaining = total - (idx + 1)
        next_gap = (
            float(word_events[idx + 1]["start_s"]) - float(word_evt["end_s"])
            if remaining > 0
            else 0.0
        )
        ends_clause = bool(word_evt["word"]) and (word_evt["word"][-1] in _CLAUSE_END_CHARS)

        if remaining == 0:
            _flush()
            continue

        # Avoid leaving a 1-word orphan card at the end of the transcript
        if len(buf) == (max_w - 1) and remaining == 2 and min_w >= 2:
            _flush()
            continue

        if len(buf) >= max_w:
            _flush()
            continue

        if len(buf) >= min_w and remaining >= min_w:
            if ends_clause or next_gap >= pause_break_s:
                _flush()

    _flush()
    return cards


def probe_and_load_offline_whisper(
    *,
    transcript_json: Optional[Union[str, Path]] = None,
    min_words_per_card: int = 2,
    max_words_per_card: int = 4,
) -> Dict[str, Any]:
    """Probe local offline Whisper availability and optionally parse word-level transcript JSON.

    Never throws when `faster_whisper` or `whisper` CLI is not installed. When `transcript_json`
    is supplied, parses `segments[].words[]` or flat `words[]` into CineFlow `word_events`
    (`[{word, start_s, end_s}]`) and grouped `2-4` word kinetic caption cards
    (`[{text, start_s, end_s, words}]`).
    """
    faster_whisper_avail = _safe_find_module_spec("faster_whisper")
    openai_whisper_avail = _safe_find_module_spec("whisper")
    whisper_cli_path = shutil.which("whisper")
    faster_cli_path = shutil.which("faster-whisper") or shutil.which("whisper-ctranslate2")
    whisper_cli_avail = whisper_cli_path is not None

    if faster_whisper_avail:
        recommended_backend = "faster_whisper"
    elif whisper_cli_avail:
        recommended_backend = "whisper_cli"
    elif openai_whisper_avail:
        recommended_backend = "openai_whisper_python"
    elif faster_cli_path is not None:
        recommended_backend = "faster_whisper_cli"
    else:
        recommended_backend = "none"

    offline_available = (
        faster_whisper_avail
        or whisper_cli_avail
        or openai_whisper_avail
        or (faster_cli_path is not None)
    )

    result: Dict[str, Any] = {
        "offline_available": offline_available,
        "faster_whisper_available": faster_whisper_avail,
        "openai_whisper_available": openai_whisper_avail,
        "whisper_cli_available": whisper_cli_avail,
        "whisper_cli_path": whisper_cli_path,
        "faster_whisper_cli_path": faster_cli_path,
        "recommended_backend": recommended_backend,
        "transcript_loaded": False,
        "transcript_path": None,
        "language": None,
        "word_count": 0,
        "card_count": 0,
        "word_events": [],
        "caption_cards": [],
    }

    if transcript_json is None:
        return result

    tx_path = Path(transcript_json)
    result["transcript_path"] = str(tx_path)
    if not tx_path.is_file():
        raise FileNotFoundError(f"Transcript JSON not found: {tx_path}")

    raw_text = tx_path.read_text(encoding="utf-8")
    payload = json.loads(raw_text)
    word_events, language = _extract_word_events_from_payload(payload)
    caption_cards = _group_words_into_caption_cards(
        word_events,
        min_words=min_words_per_card,
        max_words=max_words_per_card,
    )

    result["transcript_loaded"] = True
    result["language"] = language
    result["word_count"] = len(word_events)
    result["card_count"] = len(caption_cards)
    result["word_events"] = word_events
    result["caption_cards"] = caption_cards
    return result


def _load_json_list_or_key(path_str: Optional[str], key_name: str) -> Optional[List[Dict[str, Any]]]:
    """Load a JSON file containing either a top-level list or a dict wrapping `key_name`."""
    if not path_str:
        return None
    data = json.loads(Path(path_str).read_text(encoding="utf-8"))
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict) and isinstance(data.get(key_name), list):
        return [item for item in data[key_name] if isinstance(item, dict)]
    return []


def _build_cli_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser with `scan`, `render-bed`, and `whisper-probe` subcommands."""
    parser = argparse.ArgumentParser(
        prog="diegetic_audio_harvester",
        description=(
            "CineFlow Diegetic Audio Micro-Harvester & Offline Whisper Word-Sync Engine"
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser(
        "scan",
        help="Read-only acoustic classification of a media directory or clip list.",
    )
    p_scan.add_argument(
        "inputs",
        nargs="+",
        help="Directory path or one or more media file paths.",
    )
    p_scan.add_argument("--sample-s", type=float, default=5.0)
    p_scan.add_argument("--max-workers", type=int, default=4)
    p_scan.add_argument("--edl-json", default=None)
    p_scan.add_argument("--speech-windows-json", default=None)
    p_scan.add_argument("--out-json", default=None)

    p_bed = sub.add_parser(
        "render-bed",
        help="Render an exact-length 48 kHz stereo diegetic nat-sound bed WAV.",
    )
    p_bed.add_argument("--edl-json", required=True)
    p_bed.add_argument("--harvest-json", default=None)
    p_bed.add_argument("--out-wav", required=True)
    p_bed.add_argument("--total-duration-s", type=float, default=None)
    p_bed.add_argument("--speech-windows-json", default=None)
    p_bed.add_argument("--base-bed-db", type=float, default=-17.0)
    p_bed.add_argument("--nat-pop-db", type=float, default=-7.5)
    p_bed.add_argument("--sample-rate", type=int, default=48000)
    p_bed.add_argument("--bridge-clean-roomtone", action="store_true")
    p_bed.add_argument("--roomtone-bridge-db", type=float, default=-22.0)

    p_wh = sub.add_parser(
        "whisper-probe",
        help="Probe offline Whisper availability and optionally parse word-level JSON.",
    )
    p_wh.add_argument("--transcript-json", default=None)
    p_wh.add_argument("--out-json", default=None)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint supporting `scan`, `render-bed`, and `whisper-probe`."""
    parser = _build_cli_parser()
    args = parser.parse_args(argv)

    if args.command == "scan":
        edl_segs = _load_json_list_or_key(args.edl_json, "edl_segments")
        speech_wins = _load_json_list_or_key(args.speech_windows_json, "speech_windows")
        inputs_arg: Union[str, List[str]] = (
            args.inputs[0] if len(args.inputs) == 1 else list(args.inputs)
        )
        report = harvest_folder_diegetic_audio(
            inputs_arg,
            edl_segments=edl_segs,
            speech_windows=speech_wins,
            max_workers=args.max_workers,
            sample_s=args.sample_s,
        )
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        if args.out_json:
            out_p = Path(args.out_json)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return 0

    if args.command == "render-bed":
        edl_segs = _load_json_list_or_key(args.edl_json, "edl_segments") or []
        speech_wins = _load_json_list_or_key(args.speech_windows_json, "speech_windows")
        if args.harvest_json:
            harvest_rep = json.loads(Path(args.harvest_json).read_text(encoding="utf-8"))
        else:
            src_paths = [
                str(s.get("source_path") or s.get("path") or s.get("clip_path") or "")
                for s in edl_segs
            ]
            valid_paths = [p for p in src_paths if p]
            harvest_rep = harvest_folder_diegetic_audio(
                valid_paths,
                edl_segments=edl_segs,
                speech_windows=speech_wins,
            )

        total_dur = args.total_duration_s
        if total_dur is None or total_dur <= 0.0:
            rep_clips = harvest_rep.get("clips") if isinstance(harvest_rep, dict) else None
            clip_list = rep_clips if isinstance(rep_clips, list) else []
            norm = _normalize_edl_segments(edl_segs, _build_clip_lookup(clip_list))
            total_dur = max((s["tl_end_s"] for s in norm), default=1.0)

        bed_res = render_diegetic_natsound_bed_wav(
            edl_segs,
            harvest_rep,
            args.out_wav,
            total_duration_s=float(total_dur),
            speech_windows=speech_wins,
            base_bed_db=args.base_bed_db,
            nat_pop_db=args.nat_pop_db,
            sample_rate=args.sample_rate,
            bridge_clean_roomtone=bool(args.bridge_clean_roomtone),
            roomtone_bridge_db=args.roomtone_bridge_db,
        )
        print(json.dumps(bed_res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "whisper-probe":
        probe_res = probe_and_load_offline_whisper(transcript_json=args.transcript_json)
        rendered = json.dumps(probe_res, ensure_ascii=False, indent=2)
        if args.out_json:
            out_p = Path(args.out_json)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
