#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v13.0.0 — Human-Editor Omni-Input & Raw-Footage Montage Showrunner
(`footage_montage_director.py`).

100% Pure Python 3.9+ standard library + FFmpeg/FFprobe (+ optional local Headless Edge/Chrome).
Clean-room `Apache-2.0` implementation enabling CineFlow to work like an end-to-end human video
editor from ANY simple starting materials:
- A folder of raw video clips (event coverage, street interviews, marketing shoots, vlogs,
  talking-head speakers, or random clips)
- A folder of photos/stills
- An existing audio file
- A written story, script, or simple creative brief (even with ZERO media files!)
- Any mixed combination of videos, photos, audio, transcripts, and story notes.

Core Capabilities:
1. `ingest_and_analyze_raw_materials`: Scans folders/files, runs 6-signal FFmpeg/Python forensic
   scoring (exposure, sharpness/edge energy, motion energy, speech islands & SNR, framing fit,
   hook salience), auto-rejects black/corrupt/micro garbage takes, classifies `a_roll_speech` vs
   `b_roll_action` vs `b_roll_atmosphere`, and trims silences + Arabic/English retakes.
2. `compile_omni_footage_montage_plan`: Synthesizes an editorial concept, strong 0-3s Cold-Open
   Viral Hook, 4-act dramatic EDL with `A-Roll` lip-sync preservation + `1.08x` jump-cut punch-in
   alternation + `B-Roll` L/J-cut cutaways over continuing speech + beat-locked showcases, 32-bit
   RGBA vector stickers, kinetic Arabic captions, and `48 kHz` rhythm/SFX choreography.
3. `detect_and_compile_trinity_gaps`: Automatically detects missing B-roll, missing custom music,
   or missing voiceover/transcription and emits ready-to-run `https://flow.google.com/` (GATE 1B
   verified; autonomous Creative Trinity ready, GATE 2 reserved for >15-clip bulk sweeps), `https://www.flowmusic.app/` (`Lyria 4`), and
   `https://aistudio.google.com/` (`Gemini 3.8 Flash TTS` / `Transcribe 1` / `Forensic QA`) bundles.
4. `render_omni_footage_montage`: Renders the complete broadcast-ready H.264/AAC `.mp4` + `.srt` +
   `montage_plan.json` + `gap_fill_trinity_bundle.json` + optional Multi-NLE / CapCut export at `0`
   paid credits by default.
"""

from __future__ import annotations

import argparse
import array
import concurrent.futures
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from arabic_helpers import auto_vocalize_arabic_for_tts  # noqa: E402
import art_direction_compositor as art_comp  # noqa: E402
from assets_index_and_creative_vault_engine import assert_not_source_archive_target  # noqa: E402
from ecosystem_audio_hub import (  # noqa: E402
    build_aistudio_workflow,
    build_flowmusic_prompt,
    build_google_flow_generation_plan,
)
from nle_project_exporters import export_all_nle_bundles  # noqa: E402
import video_design_sheet_engine as vds_eng  # noqa: E402
import post_production_engine as post_eng  # noqa: E402
from standalone_craft_engines import (  # noqa: E402
    HOOK_22_ARCHETYPES,
    audit_generative_shot_feasibility,
    build_speech_ducking_envelope,
    lint_flow_credit_waste_7_causes,
)
import story_lighting_sound_director as sls_dir  # noqa: E402
from studio_config import STUDIO_VERSION  # noqa: E402


VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg"}
TRANSCRIPT_EXTS = {".srt", ".vtt", ".json"}
TEXT_EXTS = {".txt", ".md"}

MONTAGE_PROFILES: Dict[str, Dict[str, Any]] = {
    "event_recap": {
        "label_ar": "تغطية فعالية ومؤتمر",
        "archetype": "commercial_tvc",
        "theme_id": "commercial_luxury_specular",
        "groove_style": "event_electronic_drive",
        "bpm": 124,
        "target_lufs": -14.0,
        "cut_cadence_s": 2.2,
        "broll_cutaway_ratio": 0.65,
        "backing_mode": "active_word_pill",
        "caption_font": "Cairo",
        "hook_font": "Rakkas",
        "cold_open": True,
        "default_stickers": ("live_event_pill", "viral_hook_badge", "location_pin_tag", "cta_action_pill"),
    },
    "street_interview": {
        "label_ar": "مقابلة شارع وسؤال وجواب",
        "archetype": "podcast_talking_head",
        "theme_id": "kinetic_reel_neon_punch",
        "groove_style": "street_hiphop_boom",
        "bpm": 96,
        "target_lufs": -14.0,
        "cut_cadence_s": 2.8,
        "broll_cutaway_ratio": 0.40,
        "backing_mode": "active_word_pill",
        "caption_font": "Cairo",
        "hook_font": "Kufam",
        "cold_open": True,
        "default_stickers": ("street_mic_question", "speaker_tag_dual", "viral_hook_badge", "cta_action_pill"),
    },
    "marketing_promo": {
        "label_ar": "فيديو تسويقي وإعلان منتج",
        "archetype": "commercial_tvc",
        "theme_id": "commercial_luxury_specular",
        "groove_style": "commercial_modern_pulse",
        "bpm": 120,
        "target_lufs": -14.0,
        "cut_cadence_s": 2.0,
        "broll_cutaway_ratio": 0.70,
        "backing_mode": "active_word_pill",
        "caption_font": "Cairo",
        "hook_font": "Kufam",
        "cold_open": True,
        "default_stickers": ("viral_hook_badge", "stat_metric_counter", "verified_check_badge", "cta_action_pill"),
    },
    "vlog_creator": {
        "label_ar": "فلوج ويوميات صانع محتوى",
        "archetype": "short_form_reel",
        "theme_id": "golden_desert_epic",
        "groove_style": "vlog_warm_lofi_groove",
        "bpm": 92,
        "target_lufs": -14.0,
        "cut_cadence_s": 2.6,
        "broll_cutaway_ratio": 0.45,
        "backing_mode": "frosted_glass_pill",
        "caption_font": "Cairo",
        "hook_font": "El Messiri",
        "cold_open": True,
        "default_stickers": ("location_pin_tag", "idea_spotlight", "quote_highlight_mark", "cta_action_pill"),
    },
    "talking_head_pro": {
        "label_ar": "متحدث مباشر وشرح إبداعي",
        "archetype": "podcast_talking_head",
        "theme_id": "documentary_archival_film",
        "groove_style": "ambient_doc_pulse",
        "bpm": 84,
        "target_lufs": -20.0,
        "cut_cadence_s": 3.0,
        "broll_cutaway_ratio": 0.45,
        "backing_mode": "frosted_glass_pill",
        "caption_font": "Cairo",
        "hook_font": "El Messiri",
        "cold_open": True,
        "default_stickers": ("idea_spotlight", "verified_check_badge", "warning_alert_tag", "cta_action_pill"),
    },
    "story_cinema": {
        "label_ar": "قصة سينمائية من نص ومواد بسيطة",
        "archetype": "short_film_narrative",
        "theme_id": "obsidian_amber_sanctuary",
        "groove_style": "cinematic_tension_percussion",
        "bpm": 108,
        "target_lufs": -20.0,
        "cut_cadence_s": 3.4,
        "broll_cutaway_ratio": 0.50,
        "backing_mode": "frosted_glass_pill",
        "caption_font": "El Messiri",
        "hook_font": "Scheherazade New",
        "cold_open": False,
        "default_stickers": ("idea_spotlight", "quote_highlight_mark", "arrow_pointer_callout", "cta_action_pill"),
    },
}

VALID_MONTAGE_PROFILES: Tuple[str, ...] = ("auto",) + tuple(MONTAGE_PROFILES.keys())

_SACRED_BRIEF_TOKENS: Tuple[str, ...] = (
    "لطمية", "لطميه", "حسيني", "حسينية", "عاشوراء", "كربلاء", "مأتم", "نعي",
    "قرآن", "قران", "تلاوة", "تواشيح", "latmiya", "hussainiya", "quran",
)


def _resolve_fonts_dir(fonts_dir: Optional[Union[str, Path]] = None) -> Path:
    if fonts_dir:
        cand = Path(fonts_dir).expanduser().resolve()
        if cand.is_dir():
            return cand
    repo_fonts = _THIS_DIR.parent / "resources" / "arabic-studio"
    if repo_fonts.is_dir():
        return repo_fonts
    home_fonts = Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio"
    if home_fonts.is_dir():
        return home_fonts
    return repo_fonts


def _resolve_format_dims(fmt: str) -> Tuple[int, int]:
    key = str(fmt or "9:16").strip()
    if key == "16:9":
        return (1920, 1080)
    if key == "1:1":
        return (1080, 1080)
    return (1080, 1920)


def _read_jpeg_exif_rotation(path: Path) -> int:
    """Pure-stdlib JPEG APP1 EXIF Orientation (`0x0112`) reader returning 0, 90, 180, or 270."""
    if path.suffix.lower() not in (".jpg", ".jpeg"):
        return 0
    try:
        data = path.read_bytes()[:65536]
    except OSError:
        return 0
    if len(data) < 12 or data[:2] != b"\xff\xd8":
        return 0
    pos = 2
    while pos + 4 < len(data):
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        if marker in (0xD9, 0xDA):
            break
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            break
        if marker == 0xE1 and data[pos + 4 : pos + 10] == b"Exif\x00\x00":
            tiff = data[pos + 10 : pos + 2 + seg_len]
            if len(tiff) < 14:
                return 0
            endian = "<" if tiff[:2] == b"II" else (">" if tiff[:2] == b"MM" else "")
            if not endian:
                return 0
            ifd_off = struct.unpack(endian + "I", tiff[4:8])[0]
            if ifd_off + 2 > len(tiff):
                return 0
            n_entries = struct.unpack(endian + "H", tiff[ifd_off : ifd_off + 2])[0]
            for idx in range(n_entries):
                ent_off = ifd_off + 2 + idx * 12
                if ent_off + 12 > len(tiff):
                    break
                tag = struct.unpack(endian + "H", tiff[ent_off : ent_off + 2])[0]
                if tag == 0x0112:
                    orient = struct.unpack(endian + "H", tiff[ent_off + 8 : ent_off + 10])[0]
                    if orient in (6, 5):
                        return -90
                    if orient in (8, 7):
                        return 90
                    if orient == 3:
                        return 180
                    return 0
            return 0
        pos += 2 + seg_len
    return 0


def _ffprobe_media_info(path: Path) -> Dict[str, Any]:
    ffprobe_bin = shutil.which("ffprobe") or "ffprobe"
    proc = subprocess.run(
        [
            ffprobe_bin, "-v", "error", "-print_format", "json",
            "-show_streams", "-show_format", str(path),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"valid": False, "path": str(path)}
    try:
        raw = json.loads(proc.stdout)
    except ValueError:
        return {"valid": False, "path": str(path)}

    fmt_info = raw.get("format") or {}
    dur = 0.0
    try:
        dur = max(0.0, float(fmt_info.get("duration") or 0.0))
    except (TypeError, ValueError):
        dur = 0.0

    v_stream = next((s for s in (raw.get("streams") or []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in (raw.get("streams") or []) if s.get("codec_type") == "audio"), None)
    w = int(v_stream.get("width", 0) or 0) if v_stream else 0
    h = int(v_stream.get("height", 0) or 0) if v_stream else 0
    trc = str(v_stream.get("color_transfer", "")).lower() if v_stream else ""
    rot = 0
    if v_stream:
        raw_rot = (v_stream.get("tags") or {}).get("rotate", 0)
        try:
            rot = int(round(float(raw_rot)))
        except (TypeError, ValueError):
            rot = 0
        for sd in (v_stream.get("side_data_list") or []):
            if isinstance(sd, dict) and "rotation" in sd:
                try:
                    rot = int(round(float(sd["rotation"])))
                except (TypeError, ValueError):
                    pass
    if rot == 0 and path.suffix.lower() in (".jpg", ".jpeg"):
        rot = _read_jpeg_exif_rotation(path)
    if abs(rot) % 180 == 90 and w > 0 and h > 0:
        w, h = h, w

    fps = 30.0
    if v_stream:
        rfr = str(v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1")
        if "/" in rfr:
            num, den = rfr.split("/", 1)
            try:
                if float(den) > 0:
                    fps = float(num) / float(den)
            except ValueError:
                fps = 30.0
        if dur <= 0.0:
            try:
                dur = max(0.0, float(v_stream.get("duration") or 0.0))
            except (TypeError, ValueError):
                pass
    if dur <= 0.0 and a_stream:
        try:
            dur = max(0.0, float(a_stream.get("duration") or 0.0))
        except (TypeError, ValueError):
            pass

    return {
        "valid": bool(v_stream or a_stream),
        "path": str(path),
        "width": w,
        "height": h,
        "rotation_deg": rot,
        "aspect_ratio": round(w / float(max(1, h)), 4) if w and h else 1.0,
        "fps": round(max(1.0, min(120.0, fps)), 3),
        "duration_s": round(dur, 4),
        "has_video": bool(v_stream),
        "has_audio": bool(a_stream),
        "needs_hdr_to_sdr": trc in ("arib-std-b67", "smpte2084"),
    }


def _sample_gray_frame(clip_path: Path, timestamp_s: float, sw: int = 160, sh: int = 90) -> Optional[bytes]:
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    proc = subprocess.run(
        [
            ffmpeg_bin, "-v", "error", "-ss", f"{max(0.0, timestamp_s):.3f}",
            "-i", str(clip_path), "-frames:v", "1",
            "-vf", f"scale={sw}:{sh}:flags=fast_bilinear,format=gray",
            "-f", "rawvideo", "-",
        ],
        capture_output=True, timeout=20, check=False,
    )
    expected = sw * sh
    if proc.returncode != 0 or len(proc.stdout) < expected:
        return None
    return proc.stdout[:expected]


def _measure_frame_metrics(frame_bytes: bytes, sw: int = 160, sh: int = 90) -> Dict[str, float]:
    n = max(1, len(frame_bytes))
    mean_y = sum(frame_bytes) / float(n)
    var_y = sum((b - mean_y) ** 2 for b in frame_bytes) / float(n)
    std_y = math.sqrt(max(0.0, var_y))
    # Spatial Sobel-proxy gradient edge energy for sharpness/detail scoring
    grad_sum = 0.0
    grad_cnt = 0
    for y in range(0, sh - 1, 2):
        row = y * sw
        next_row = (y + 1) * sw
        for x in range(0, sw - 1, 2):
            p = frame_bytes[row + x]
            grad_sum += abs(frame_bytes[row + x + 1] - p) + abs(frame_bytes[next_row + x] - p)
            grad_cnt += 1
    sharpness = grad_sum / float(max(1, grad_cnt))
    return {
        "mean_luma": round(mean_y, 2),
        "luma_std": round(std_y, 2),
        "sharpness": round(sharpness, 2),
    }


def _extract_audio_rms_metrics(clip_path: Path, duration_s: float) -> Dict[str, Any]:
    """Measure speech ratio, active RMS, SNR proxy, and silence-trimmed speech segments."""
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    try:
        silences, det_dur = post_eng.detect_media_silences_ffmpeg(
            str(clip_path), noise_db=-32.0, min_silence_s=0.35,
        )
    except (RuntimeError, FileNotFoundError, OSError, subprocess.SubprocessError):
        silences, det_dur = [], duration_s
    eff_dur = max(0.1, duration_s if duration_s > 0.0 else det_dur)
    cut_plan = post_eng.plan_adaptive_silence_cuts(
        silences, eff_dur, mode="remove", input_path=str(clip_path),
    )
    kept = list(cut_plan.get("kept_speech_segments") or [])

    # Extract up to 25s of 16kHz mono PCM to compute true active speech RMS & floor SNR
    proc = subprocess.run(
        [
            ffmpeg_bin, "-v", "error", "-t", "25", "-i", str(clip_path), "-vn",
            "-ac", "1", "-ar", "16000", "-f", "s16le", "-",
        ],
        capture_output=True, timeout=30, check=False,
    )
    if proc.returncode != 0 or len(proc.stdout) < 640:
        return {
            "rms_db": -60.0,
            "peak_db": -60.0,
            "speech_snr_db": 0.0,
            "speech_ratio": 0.0,
            "silences": silences,
            "kept_speech_segments": [],
        }

    samples = array.array("h")
    usable_len = (len(proc.stdout) // 2) * 2
    samples.frombytes(proc.stdout[:usable_len])
    hop = 1600  # 100ms windows
    win_dbs: List[float] = []
    peak_abs = 1
    for i in range(0, len(samples), hop):
        chunk = samples[i : i + hop]
        if not chunk:
            continue
        sq = 0.0
        for v in chunk:
            av = abs(v)
            if av > peak_abs:
                peak_abs = av
            sq += float(v * v)
        rms = math.sqrt(sq / float(len(chunk))) / 32768.0
        win_dbs.append(20.0 * math.log10(max(1e-5, rms)))

    if not win_dbs:
        return {
            "rms_db": -60.0,
            "peak_db": -60.0,
            "speech_snr_db": 0.0,
            "speech_ratio": 0.0,
            "silences": silences,
            "kept_speech_segments": [],
        }
    sorted_dbs = sorted(win_dbs)
    p15 = sorted_dbs[max(0, int(len(sorted_dbs) * 0.15))]
    p85 = sorted_dbs[min(len(sorted_dbs) - 1, int(len(sorted_dbs) * 0.85))]
    active_wins = [d for d in win_dbs if d > -29.0]
    speech_ratio = len(active_wins) / float(len(win_dbs))
    # Exclude quiet outdoor ambient tracks where p85 stays below -26 dB
    if p85 < -26.0:
        kept = []
        speech_ratio = 0.0
    snr_db = max(0.0, p85 - p15) if p85 >= -26.0 else 0.0
    if p85 > -24.5 and snr_db < 7.5 and speech_ratio >= 0.70:
        # Continuous close-mic studio speech with no silence floor still has high vocal presence
        snr_db = max(snr_db, p85 - (-40.0))
    return {
        "rms_db": round(sum(win_dbs) / float(len(win_dbs)), 2),
        "p85_db": round(p85, 2),
        "peak_db": round(20.0 * math.log10(max(1e-5, peak_abs / 32768.0)), 2),
        "speech_snr_db": round(snr_db, 2),
        "speech_ratio": round(speech_ratio, 3),
        "silences": [{"start_s": round(a, 3), "end_s": round(b, 3)} for a, b in silences],
        "kept_speech_segments": kept,
    }


def _detect_scene_splits(clip_path: Path, duration_s: float) -> List[Tuple[float, float]]:
    """Detect internal shot boundaries via downscaled FFmpeg scene threshold on longer multi-take clips."""
    if duration_s <= 12.5:
        return [(0.0, round(duration_s, 3))]
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    proc = subprocess.run(
        [
            ffmpeg_bin, "-hide_banner", "-i", str(clip_path), "-an",
            "-vf", "scale=160:90:flags=fast_bilinear,select='gt(scene,0.32)',showinfo",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45, check=False,
    )
    cuts: List[float] = [0.0]
    for line in (proc.stderr or "").splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            try:
                ts = float(m.group(1))
                if ts - cuts[-1] >= 1.0 and (duration_s - ts) >= 0.8:
                    cuts.append(round(ts, 3))
            except ValueError:
                pass
    cuts.append(round(duration_s, 3))
    return [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]


def analyze_video_clip_forensics(
    clip_path: Union[str, Path],
    *,
    target_w: int = 1080,
    target_h: int = 1920,
) -> Dict[str, Any]:
    """Run 6-signal physical forensic scoring & role classification on a raw video clip."""
    p = Path(clip_path).expanduser().resolve()
    info = _ffprobe_media_info(p)
    if not info.get("valid") or not info.get("has_video"):
        return {
            "id": p.stem,
            "path": str(p),
            "media_kind": "video",
            "role": "rejected_dead_take",
            "rejected_reason": "unreadable_or_no_video_stream",
            "quality_score": 0.0,
            "hook_score": 0.0,
            "duration_s": 0.0,
        }

    dur = float(info["duration_s"])
    if dur < 0.45:
        return {
            **info,
            "id": p.stem,
            "media_kind": "video",
            "role": "rejected_dead_take",
            "rejected_reason": f"clip_too_short_{dur:.2f}s",
            "quality_score": 5.0,
            "hook_score": 0.0,
        }

    sample_ts = [dur * 0.20, dur * 0.50, dur * 0.80]
    frames: List[bytes] = []
    frame_stats: List[Dict[str, float]] = []
    for ts in sample_ts:
        fb = _sample_gray_frame(p, ts)
        if fb is not None:
            frames.append(fb)
            frame_stats.append(_measure_frame_metrics(fb))

    if not frame_stats:
        return {
            **info,
            "id": p.stem,
            "media_kind": "video",
            "role": "rejected_dead_take",
            "rejected_reason": "failed_to_decode_frames",
            "quality_score": 0.0,
            "hook_score": 0.0,
        }

    mean_luma = sum(s["mean_luma"] for s in frame_stats) / float(len(frame_stats))
    luma_std = sum(s["luma_std"] for s in frame_stats) / float(len(frame_stats))
    sharpness = sum(s["sharpness"] for s in frame_stats) / float(len(frame_stats))

    # Motion energy across sampled timestamps
    motion_diffs: List[float] = []
    for i in range(len(frames) - 1):
        fa, fb = frames[i], frames[i + 1]
        diff = sum(abs(a - b) for a, b in zip(fa[::4], fb[::4])) / float(max(1, len(fa) // 4))
        motion_diffs.append(diff)
    motion_energy = round(sum(motion_diffs) / float(max(1, len(motion_diffs))), 2) if motion_diffs else 0.0

    # Audio speech forensics
    audio_metrics = _extract_audio_rms_metrics(p, dur) if info.get("has_audio") else {
        "rms_db": -60.0, "peak_db": -60.0, "speech_snr_db": 0.0,
        "speech_ratio": 0.0, "silences": [], "kept_speech_segments": [],
    }

    # Dead / blank / black-screen rejection gate
    rejected_reason: Optional[str] = None
    if mean_luma < 12.0:
        rejected_reason = f"dead_black_frame_luma_{mean_luma:.1f}"
    elif mean_luma > 246.0:
        rejected_reason = f"blown_white_frame_luma_{mean_luma:.1f}"
    elif luma_std < 2.2 and sharpness < 1.5 and motion_energy < 1.0:
        rejected_reason = "flat_blank_unusable_frame"

    # 6-Signal Quality Score (0..100)
    exp_score = max(0.0, 100.0 - abs(mean_luma - 118.0) * 0.95)
    sharp_score = min(100.0, sharpness * 4.2 + luma_std * 0.8)
    motion_score = 82.0 if (4.0 <= motion_energy <= 55.0) else (62.0 if motion_energy < 4.0 else max(35.0, 95.0 - motion_energy * 0.6))
    speech_score = min(100.0, audio_metrics["speech_ratio"] * 65.0 + audio_metrics["speech_snr_db"] * 2.2) if audio_metrics["speech_ratio"] > 0.0 else 50.0
    target_ar = target_w / float(max(1, target_h))
    clip_ar = float(info.get("aspect_ratio", 1.0))
    ar_delta = abs(math.log(max(0.1, clip_ar) / max(0.1, target_ar)))
    framing_score = max(40.0, 100.0 - ar_delta * 48.0)

    quality_score = round(
        0.24 * exp_score + 0.24 * sharp_score + 0.18 * motion_score + 0.18 * speech_score + 0.16 * framing_score,
        1,
    )
    hook_score = round(
        min(100.0, 0.35 * sharp_score + 0.30 * min(100.0, motion_energy * 2.6 + 30.0) + 0.35 * speech_score),
        1,
    )

    if rejected_reason:
        role = "rejected_dead_take"
        quality_score = min(quality_score, 18.0)
        hook_score = 0.0
    elif (
        audio_metrics["speech_ratio"] >= 0.28
        and audio_metrics["speech_snr_db"] >= 7.5
        and float(audio_metrics.get("p85_db", audio_metrics["rms_db"])) >= -25.0
        and audio_metrics["kept_speech_segments"]
    ):
        role = "a_roll_speech"
    elif motion_energy >= 6.0:
        role = "b_roll_action"
    else:
        role = "b_roll_atmosphere"

    sub_shots = _detect_scene_splits(p, dur) if role != "rejected_dead_take" else []

    return {
        **info,
        "id": p.stem,
        "media_kind": "video",
        "role": role,
        "rejected_reason": rejected_reason,
        "quality_score": quality_score,
        "hook_score": hook_score,
        "signals": {
            "mean_luma": round(mean_luma, 2),
            "luma_std": round(luma_std, 2),
            "sharpness": round(sharpness, 2),
            "motion_energy": motion_energy,
            "speech_ratio": audio_metrics["speech_ratio"],
            "speech_snr_db": audio_metrics["speech_snr_db"],
            "audio_rms_db": audio_metrics["rms_db"],
            "framing_fit_score": round(framing_score, 1),
        },
        "silences": audio_metrics["silences"],
        "kept_speech_segments": audio_metrics["kept_speech_segments"],
        "sub_shots": [{"start_s": a, "end_s": b, "duration_s": round(b - a, 3)} for a, b in sub_shots],
    }


def _analyze_image_asset(img_path: Path, target_w: int, target_h: int) -> Dict[str, Any]:
    info = _ffprobe_media_info(img_path)
    fb = _sample_gray_frame(img_path, 0.0)
    stats = _measure_frame_metrics(fb) if fb else {"mean_luma": 100.0, "luma_std": 30.0, "sharpness": 14.0}
    target_ar = target_w / float(max(1, target_h))
    clip_ar = float(info.get("aspect_ratio", 1.0))
    framing_score = max(45.0, 100.0 - abs(math.log(max(0.1, clip_ar) / max(0.1, target_ar))) * 44.0)
    quality = round(min(100.0, 0.45 * min(100.0, stats["sharpness"] * 4.5 + stats["luma_std"]) + 0.55 * framing_score), 1)
    return {
        **info,
        "id": img_path.stem,
        "media_kind": "image",
        "role": "b_roll_atmosphere",
        "rejected_reason": None,
        "quality_score": quality,
        "hook_score": round(quality * 0.78, 1),
        "signals": {**stats, "motion_energy": 0.0, "speech_ratio": 0.0, "speech_snr_db": 0.0, "framing_fit_score": round(framing_score, 1)},
        "kept_speech_segments": [],
        "sub_shots": [],
    }


def _load_transcript_file(tp: Path) -> List[Dict[str, Any]]:
    raw = tp.read_text(encoding="utf-8", errors="replace")
    if tp.suffix.lower() in (".srt", ".vtt"):
        return post_eng._parse_srt_to_sentences(raw)  # pylint: disable=protected-access
    try:
        loaded = json.loads(raw)
    except ValueError:
        return []
    if isinstance(loaded, list):
        return [dict(x) for x in loaded if isinstance(x, dict)]
    if isinstance(loaded, dict):
        items = loaded.get("sentences") or loaded.get("segments") or loaded.get("cues") or []
        return [dict(x) for x in items if isinstance(x, dict)]
    return []


def ingest_and_analyze_raw_materials(
    *,
    inputs: Optional[Sequence[Union[str, Path]]] = None,
    input_dir: Optional[Union[str, Path]] = None,
    story_text: str = "",
    brief: str = "",
    transcript_path: Optional[Union[str, Path]] = None,
    target_format: str = "9:16",
) -> Dict[str, Any]:
    """
    Scan any combination of raw videos, photos, audio files, transcripts, and written story notes.
    Computes 6-signal quality/hook scores, filters dead takes, detects speech islands, and audits retakes.
    """
    target_w, target_h = _resolve_format_dims(target_format)
    discovered: List[Path] = []
    seen: set[str] = set()

    def _add_path(raw_p: Union[str, Path]) -> None:
        p = Path(raw_p).expanduser().resolve()
        if p.is_dir():
            for child in sorted(p.rglob("*"), key=lambda x: x.as_posix().lower()):
                if child.is_file():
                    key = str(child)
                    if key not in seen:
                        seen.add(key)
                        discovered.append(child)
        elif p.is_file():
            key = str(p)
            if key not in seen:
                seen.add(key)
                discovered.append(p)

    if input_dir:
        _add_path(input_dir)
    for item in (inputs or []):
        _add_path(item)

    videos: List[Dict[str, Any]] = []
    images: List[Dict[str, Any]] = []
    audios: List[Dict[str, Any]] = []
    transcript_cues: List[Dict[str, Any]] = []
    per_clip_transcripts: Dict[str, List[Dict[str, Any]]] = {}
    story_chunks: List[str] = []
    if story_text and story_text.strip():
        story_chunks.append(story_text.strip())

    # Load explicit transcript if passed
    if transcript_path:
        tp = Path(transcript_path).expanduser().resolve()
        if tp.is_file():
            transcript_cues.extend(_load_transcript_file(tp))

    video_stems: set[str] = set()
    for p in discovered:
        ext = p.suffix.lower()
        if ext in VIDEO_EXTS:
            video_stems.add(p.stem.lower())

    video_paths: List[Path] = []
    image_paths: List[Path] = []
    for p in discovered:
        ext = p.suffix.lower()
        if ext in VIDEO_EXTS:
            video_paths.append(p)
        elif ext in IMAGE_EXTS:
            image_paths.append(p)
        elif ext in AUDIO_EXTS:
            info = _ffprobe_media_info(p)
            if info.get("valid"):
                audios.append({**info, "id": p.stem, "media_kind": "audio"})
        elif ext in TRANSCRIPT_EXTS:
            cues = _load_transcript_file(p)
            if p.stem.lower() in video_stems:
                per_clip_transcripts[p.stem.lower()] = cues
            elif not transcript_path:
                transcript_cues.extend(cues)
        elif ext in TEXT_EXTS:
            txt = p.read_text(encoding="utf-8", errors="replace").strip()
            if txt:
                story_chunks.append(txt)

    # Parallel multi-worker forensic scan (up to 8 workers) for fast 4K multi-clip folders
    if len(video_paths) > 1:
        max_w = min(8, os.cpu_count() or 4, len(video_paths))
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_w) as pool:
            videos = list(pool.map(lambda vp: analyze_video_clip_forensics(vp, target_w=target_w, target_h=target_h), video_paths))
    else:
        videos = [analyze_video_clip_forensics(vp, target_w=target_w, target_h=target_h) for vp in video_paths]

    images = [_analyze_image_asset(ip, target_w, target_h) for ip in image_paths]

    # Run retake & Whisper hallucination detection on transcripts
    retake_report: Dict[str, Any] = {
        "retakes_detected": [],
        "hallucinations_detected": [],
        "dropped_indices": [],
        "clean_sentences": transcript_cues,
    }
    if transcript_cues:
        retake_report = post_eng.detect_retakes_and_whisper_hallucinations(transcript_cues)
    clean_per_clip_tx: Dict[str, List[Dict[str, Any]]] = {}
    for stem, cues in per_clip_transcripts.items():
        rep = post_eng.detect_retakes_and_whisper_hallucinations(cues)
        clean_per_clip_tx[stem] = list(rep.get("clean_sentences") or cues)
        retake_report["retakes_detected"].extend(rep.get("retakes_detected") or [])

    a_roll = sorted([v for v in videos if v["role"] == "a_roll_speech"], key=lambda x: x["quality_score"], reverse=True)
    b_roll = sorted(
        [v for v in videos if v["role"] in ("b_roll_action", "b_roll_atmosphere")] + images,
        key=lambda x: x["quality_score"],
        reverse=True,
    )
    rejected = [v for v in videos if v["role"] == "rejected_dead_take"]
    all_usable = sorted(a_roll + b_roll, key=lambda x: x["hook_score"], reverse=True)

    combined_story = "\n".join(story_chunks).strip()
    if a_roll and b_roll:
        input_modality = "mixed_aroll_and_broll"
    elif a_roll:
        input_modality = "aroll_talking_footage"
    elif b_roll and audios:
        input_modality = "audio_plus_visuals"
    elif b_roll:
        input_modality = "silent_footage_or_photos"
    elif audios:
        input_modality = "audio_only"
    else:
        input_modality = "story_or_brief_only"

    return {
        "engine_version": STUDIO_VERSION,
        "target_format": target_format,
        "input_modality": input_modality,
        "brief": str(brief or "").strip(),
        "story_text": combined_story,
        "counts": {
            "total_videos": len(videos),
            "a_roll_speech": len(a_roll),
            "b_roll_visuals": len(b_roll),
            "images": len(images),
            "audios": len(audios),
            "rejected_dead_takes": len(rejected),
            "transcript_cues_clean": len(retake_report["clean_sentences"]),
            "retakes_removed": len(retake_report["retakes_detected"]),
        },
        "a_roll_clips": a_roll,
        "b_roll_clips": b_roll,
        "audio_assets": audios,
        "rejected_takes": rejected,
        "top_hook_candidates": [
            {"id": c["id"], "role": c["role"], "hook_score": c["hook_score"], "quality_score": c["quality_score"], "path": c["path"]}
            for c in all_usable[:3]
        ],
        "clean_transcript": list(retake_report["clean_sentences"]),
        "per_clip_transcripts": clean_per_clip_tx,
        "retake_audit": retake_report,
    }


def _infer_montage_profile(scan: Dict[str, Any], requested_profile: str = "auto") -> str:
    req = str(requested_profile or "auto").strip().lower()
    if req in MONTAGE_PROFILES:
        return req
    blob = f"{scan.get('brief', '')} {scan.get('story_text', '')}".lower()
    if any(k in blob for k in ("مقابلة", "شارع", "سؤال الشارع", "interview", "vox pop", "street")):
        return "street_interview"
    if any(k in blob for k in ("فعالية", "مؤتمر", "افتتاح", "حفل", "event", "recap", "conference", "expo")):
        return "event_recap"
    if any(k in blob for k in ("تسويق", "تسويقي", "إعلان", "اعلان", "منتج", "عرض", "marketing", "promo", "commercial", "product")):
        return "marketing_promo"
    if any(k in blob for k in ("فلوج", "فلوجر", "رحلة", "يوميات", "سفر", "vlog", "travel", "day in my life")):
        return "vlog_creator"
    if any(k in blob for k in ("متحدث", "بودكاست", "شرح", "نصيحة", "talking head", "podcast", "speaker")):
        return "talking_head_pro"
    if any(k in blob for k in ("قصة", "حكاية", "سيناريو", "فيلم", "story", "narrative", "cinema")):
        return "story_cinema"

    counts = scan.get("counts") or {}
    if counts.get("a_roll_speech", 0) >= 2:
        return "street_interview"
    if counts.get("a_roll_speech", 0) == 1:
        return "talking_head_pro" if counts.get("b_roll_visuals", 0) == 0 else "vlog_creator"
    if counts.get("b_roll_visuals", 0) >= 2:
        return "event_recap"
    return "story_cinema"


def _truncate_whole_words(text: str, max_chars: int = 26) -> str:
    """Truncate text cleanly at whole-word boundaries so Arabic/Latin words are never sliced mid-word."""
    clean = re.sub(r"\s+", " ", str(text or "").strip())
    if len(clean) <= max_chars:
        return clean
    words = clean.split()
    out: List[str] = []
    cur_len = 0
    for w in words:
        add_len = len(w) + (1 if out else 0)
        if out and (cur_len + add_len) > max_chars:
            break
        out.append(w)
        cur_len += add_len
    return " ".join(out) if out else clean[:max_chars]


def _split_story_clauses(text: str, *, min_clauses: int = 4, max_clauses: int = 8) -> List[str]:
    clean = re.sub(r"\s+", " ", str(text or "").strip())
    if not clean:
        return [
            "اللحظة الأولى تصنع الفارق الكامل في انتباه المشاهد",
            "خلف كل لقطة ناجحة إيقاع بصري مدروس يروي الفكرة بوضوح",
            "الانتقال السلس بين الصوت والصورة يرفع التفاعل والاحتفاظ",
            "هكذا يتحوّل التصوير البسيط إلى مونتاج سينمائي متكامل",
        ]
    raw_parts = [p.strip(" ،,.!؟؛:-–—") for p in re.split(r"[.!؟\n؛،]+", clean) if p.strip(" ،,.!؟؛:-–—")]
    clauses: List[str] = []
    for part in raw_parts:
        words = part.split()
        if len(words) <= 9:
            clauses.append(part)
        else:
            for i in range(0, len(words), 7):
                chunk = " ".join(words[i : i + 7]).strip()
                if chunk:
                    clauses.append(chunk)
    while len(clauses) < min_clauses:
        clauses.append(clauses[-1] if clauses else "مشهد إبداعي متكامل")
    return clauses[:max_clauses]


def _measure_raw_diacritic_ratio(text: str) -> float:
    """Measure raw Arabic diacritic-to-base-letter ratio prior to heuristic auto-vocalization."""
    s = str(text or "")
    base = len(re.findall(r"[\u0621-\u064A]", s))
    if base <= 0:
        return 1.0
    marks = len(re.findall(r"[\u064B-\u0652]", s))
    return round(marks / float(base), 3)


def _sync_timeline_after_transition_overlaps(
    edl_segments: List[Dict[str, Any]],
    subtitle_events: List[Dict[str, Any]],
    sfx_events: List[Dict[str, Any]],
    *,
    fps: int,
) -> float:
    """Recompute exact post-transition-overlap `tl_start_s`/`tl_end_s` and remap captions/SFX to zero drift."""
    if not edl_segments:
        return 1.5
    t_frames_default = max(6, min(14, int(round(0.38 * fps))))
    seg_frames = [max(1, int(round(float(s["duration_s"]) * fps))) for s in edl_segments]
    overlaps: List[int] = []
    for i in range(len(edl_segments) - 1):
        sa = edl_segments[i]
        sb = edl_segments[i + 1]
        t_kind = str(sa.get("transition_out", "hard_cut")).lower()
        if sa.get("keep_source_audio") or sb.get("keep_source_audio") or t_kind in ("hard_cut", "camera_flash", "none"):
            overlaps.append(0)
        else:
            tf = min(t_frames_default, seg_frames[i] // 3, seg_frames[i + 1] // 3)
            overlaps.append(tf if tf >= 6 else 0)

    old_slots = [(float(s["tl_start_s"]), float(s["tl_end_s"])) for s in edl_segments]
    net_f = 0
    new_slots: List[Tuple[float, float]] = []
    for i, seg in enumerate(edl_segments):
        slot_start_f = net_f
        slot_net_f = max(1, seg_frames[i] - (overlaps[i - 1] if i > 0 else 0))
        slot_end_f = slot_start_f + slot_net_f
        new_s = round(slot_start_f / float(fps), 3)
        new_e = round(slot_end_f / float(fps), 3)
        seg["tl_start_s"] = new_s
        seg["tl_end_s"] = new_e
        seg["transition_overlap_s"] = round(overlaps[i] / float(fps), 3) if i < len(overlaps) else 0.0
        new_slots.append((new_s, new_e))
        net_f = slot_end_f

    total_s = round(max(1.5, net_f / float(fps)), 3)
    if not any(ov > 0 for ov in overlaps):
        return total_s

    def _find_owner(ts: float) -> int:
        for idx, (os0, os1) in enumerate(old_slots):
            if idx < len(old_slots) - 1:
                if os0 - 0.02 <= ts < os1 - 1e-6:
                    return idx
            else:
                if os0 - 0.02 <= ts <= os1 + 0.05:
                    return idx
        return max(0, min(len(old_slots) - 1, min(range(len(old_slots)), key=lambda k: abs(ts - old_slots[k][0]))))

    for ev in subtitle_events:
        mid = 0.5 * (float(ev["start_s"]) + float(ev["end_s"]))
        owner = _find_owner(mid)
        ns, ne = new_slots[owner]
        pad = min(0.14, max(0.04, (ne - ns) * 0.08))
        ev["start_s"] = round(min(total_s - 0.1, ns + pad), 3)
        ev["end_s"] = round(min(total_s, max(ev["start_s"] + 0.25, ne - pad)), 3)

    for ev in sfx_events:
        t_old = float(ev["time_s"])
        owner = _find_owner(t_old)
        os0, _ = old_slots[owner]
        ns, ne = new_slots[owner]
        shifted = ns + max(0.0, t_old - os0)
        ev["time_s"] = round(max(0.0, min(total_s - 0.05, min(ne, shifted))), 3)

    return total_s


def detect_and_compile_trinity_gaps(
    scan: Dict[str, Any],
    *,
    profile_id: str,
    editorial_concept: Dict[str, Any],
    edl_segments: Sequence[Dict[str, Any]],
    target_format: str,
    bpm: int,
    duration_s: float,
    has_external_music: bool,
    has_external_voiceover: bool,
    respectful_reverence_lock: bool = False,
) -> Dict[str, Any]:
    """
    Inspect the montage plan and automatically build ready-to-run gap-fill contracts for:
    1. `https://flow.google.com/` (missing establishing/hero/metaphor B-roll shots, GATE 1B checked; autonomous execution, GATE 2 reserved for >15-clip bulk sweeps)
    2. `https://www.flowmusic.app/` (`Lyria 4` 48kHz BPM-locked score)
    3. `https://aistudio.google.com/` (`Gemini 3.8 Flash TTS`, `Gemini Transcribe 1`, `Forensic Video QA`)
    """
    counts = scan.get("counts") or {}
    brief = str(scan.get("brief") or editorial_concept.get("creative_angle_ar") or "Cinematic Arabic montage").strip()
    gaps_detected: List[Dict[str, Any]] = []
    flow_plans: List[Dict[str, Any]] = []

    # 1. Visual / B-Roll Gaps -> https://flow.google.com/
    broll_count = int(counts.get("b_roll_visuals", 0))
    usable_videos = int(counts.get("a_roll_speech", 0)) + broll_count
    plate_segs = [s for s in edl_segments if s.get("source_kind") == "procedural_plate"]
    if usable_videos < 3 or plate_segs:
        gap_reason = (
            "no_live_broll_supplied_for_story_or_cutaways"
            if usable_videos == 0
            else f"limited_visual_variety_{usable_videos}_usable_assets"
        )
        gaps_detected.append({
            "gap_type": "missing_visual_broll_or_hero_shots",
            "platform": "https://flow.google.com/",
            "reason": gap_reason,
            "zero_credit_fallback_active": True,
        })
        shot_prompts = [
            f"Cinematic establishing sweeping shot illustrating {brief}, natural golden atmospheric lighting, smooth gimbal push-in, photorealistic live-action texture",
            f"Dynamic close-up B-roll cutaway detail reinforcing {brief}, shallow depth of field, warm specular rim light, fluid camera orbit",
        ]
        for idx, sp in enumerate(shot_prompts[: (2 if usable_videos == 0 else 1)], start=1):
            plan = build_google_flow_generation_plan(
                sp, mode="flow-text-to-video", model="omni-flash", aspect_ratio=target_format, duration_s=5,
            )
            waste = lint_flow_credit_waste_7_causes(plan["sanitized_prompt"], duration_s=5.0, has_reference_still=True)
            feas = audit_generative_shot_feasibility(5.0, dialogue_turns=[], physical_actions=["smooth camera push-in"])
            flow_plans.append({
                "slot_id": f"gap_flow_shot_{idx:02d}",
                "gate_1b_passed": bool(waste.get("valid", True) and feas.get("valid", feas.get("passed", True))),
                "gate_2_approval_required": True,
                "credits_spent": 0,
                "zero_credit_keyframe_first": build_google_flow_generation_plan(
                    sp, mode="flow-text-to-image", model="nano-banana-3", aspect_ratio=target_format,
                ),
                "video_plan": plan,
            })

    # 2. Music Score Gap -> https://www.flowmusic.app/
    flowmusic_plan: Optional[Dict[str, Any]] = None
    if not has_external_music and not respectful_reverence_lock:
        gaps_detected.append({
            "gap_type": "custom_music_soundtrack",
            "platform": "https://www.flowmusic.app/",
            "reason": "no_external_music_track_supplied_using_0_credit_procedural_groove",
            "zero_credit_fallback_active": True,
        })
        fm_mode = "beat_montage_track" if profile_id in ("event_recap", "marketing_promo") else "instrumental_bed"
        flowmusic_plan = build_flowmusic_prompt(
            brief,
            mode=fm_mode,
            bpm=int(bpm),
            duration_s=max(15, int(round(duration_s))),
            has_voiceover=bool(editorial_concept.get("needs_voiceover") or counts.get("a_roll_speech", 0) > 0),
        )
        flowmusic_plan["gemini_api_cli_cmd"] = (
            f'gemini-api music "{flowmusic_plan["prompt_en"]}" -m lyria-4 --out flowmusic_master.wav'
        )

    # 3. Voiceover, Multimodal Transcription & Forensic QA -> https://aistudio.google.com/
    aistudio_plans: Dict[str, Any] = {}
    if editorial_concept.get("needs_voiceover") and not has_external_voiceover:
        vo_raw = str(editorial_concept.get("voiceover_script_ar", "")).strip() or brief
        needs_tashkeel_review = _measure_raw_diacritic_ratio(vo_raw) < 0.35
        vo_voc = auto_vocalize_arabic_for_tts(vo_raw)
        gaps_detected.append({
            "gap_type": "arabic_voiceover_narration",
            "platform": "https://aistudio.google.com/",
            "reason": "visual_or_story_montage_benefits_from_expressive_narration",
            "zero_credit_fallback_active": True,
        })
        tts_wf = build_aistudio_workflow("tts_single", vo_voc, language="ar", dialect="Gulf Arabic")
        tts_wf["display_text"] = re.sub(r"[\u064B-\u0652\u0670]", "", vo_raw)
        tts_wf["raw_unvocalized_script_ar"] = vo_raw
        tts_wf["requires_grammatical_tashkeel_review"] = needs_tashkeel_review
        tts_wf["tashkeel_governance_note"] = (
            "Heuristic fallback vocalization detected: author true morphological/grammatical Arabic Tashkeel "
            "(preserving regional stem vowels and pause-final softening) and audit at 0.65x speed before final release."
            if needs_tashkeel_review
            else None
        )
        tts_wf["gemini_api_cli_cmd"] = 'gemini-api tts -f vo_script_vocalized.txt -m gemini-3.8-flash-tts --out voiceover_48k.wav'
        aistudio_plans["voiceover_tts"] = tts_wf

    if counts.get("a_roll_speech", 0) > 0 and counts.get("transcript_cues_clean", 0) == 0:
        gaps_detected.append({
            "gap_type": "raw_clip_speech_transcription",
            "platform": "https://aistudio.google.com/",
            "reason": "a_roll_speech_detected_without_srt_transcript",
            "zero_credit_fallback_active": True,
        })
        first_aroll = scan["a_roll_clips"][0]["path"]
        mm_wf = build_aistudio_workflow(
            "multimodal_video_analysis",
            f"Transcribe every spoken Arabic line with word timestamps and flag top viral hooks for {profile_id}",
            media_input_path=first_aroll,
        )
        mm_wf["gemini_api_transcribe_cmd"] = f'gemini-api transcribe -m gemini-transcribe-1 -i "{first_aroll}" --format srt --out clip_transcript.srt'
        aistudio_plans["multimodal_clip_transcription"] = mm_wf

    aistudio_plans["forensic_video_qa"] = build_aistudio_workflow(
        "forensic_video_qa",
        f"Audit final {profile_id} master video for clean Arabic captions, zero sticker overlap, lip-sync, and smooth transitions",
        media_input_path=f"master_{target_format.replace(':', 'x')}.mp4",
    )

    total_est_flow_credits = sum(int(p["video_plan"].get("estimated_flow_credits", 0)) for p in flow_plans)
    return {
        "has_gaps": len(gaps_detected) > 0,
        "zero_credit_playable_now": True,
        "credits_spent": 0,
        "gate_2_estimated_flow_credits_if_approved": total_est_flow_credits,
        "gate_2_status": "LOCKED_AWAITING_USER_APPROVAL" if total_est_flow_credits > 0 else "ZERO_CREDIT_READY",
        "gaps_detected": gaps_detected,
        "google_flow_broll_and_hooks": flow_plans,
        "flowmusic_custom_score": flowmusic_plan,
        "aistudio_voice_and_qa": aistudio_plans,
        "remount_cli_hint": (
            "Drop generated assets back into one command: "
            "python scripts/footage_montage_director.py render --input-dir <raw_dir> "
            "--music flowmusic_master.wav --voiceover voiceover_48k.wav --out-dir <out>"
        ),
    }


def compile_omni_footage_montage_plan(
    *,
    inputs: Optional[Sequence[Union[str, Path]]] = None,
    input_dir: Optional[Union[str, Path]] = None,
    profile: str = "auto",
    target_format: str = "9:16",
    target_duration_s: Optional[float] = None,
    story_text: str = "",
    brief: str = "",
    transcript_path: Optional[Union[str, Path]] = None,
    video_theme: str = "auto",
    has_external_music: bool = False,
    has_external_voiceover: bool = False,
    scan_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Human-editor creative brain: analyzes raw materials, picks profile/hook/4-act structure,
    compiles A-Roll + B-Roll J/L-cut + 1.08x punch-in EDL, schedules 32-bit RGBA stickers,
    captions, and SFX, and generates the Creative Trinity gap-fill bundle.
    """
    scan = scan_override if scan_override is not None else ingest_and_analyze_raw_materials(
        inputs=inputs,
        input_dir=input_dir,
        story_text=story_text,
        brief=brief,
        transcript_path=transcript_path,
        target_format=target_format,
    )
    profile_id = _infer_montage_profile(scan, profile)
    pcfg = MONTAGE_PROFILES[profile_id]
    blob_low = f"{scan.get('brief', '')} {scan.get('story_text', '')}".lower()
    sacred = any(tok in blob_low for tok in _SACRED_BRIEF_TOKENS)

    theme_req = video_theme if (video_theme and video_theme != "auto") else pcfg["theme_id"]
    theme_pack = sls_dir.resolve_theme_pack(theme_req, archetype=pcfg["archetype"])
    width, height = _resolve_format_dims(target_format)
    fps = 24 if profile_id == "story_cinema" else 30
    bpm = int(pcfg["bpm"])
    beat_s = 60.0 / float(bpm)

    a_rolls = list(scan.get("a_roll_clips") or [])
    b_rolls = list(scan.get("b_roll_clips") or [])
    audios = list(scan.get("audio_assets") or [])
    clean_tx = list(scan.get("clean_transcript") or [])
    per_clip_tx = dict(scan.get("per_clip_transcripts") or {})

    topic_label = (scan.get("brief") or "").strip() or pcfg["label_ar"]
    short_topic = _truncate_whole_words(topic_label, 24)
    hook_formula = HOOK_22_ARCHETYPES[0 if profile_id != "marketing_promo" else 1]
    clauses = _split_story_clauses(scan.get("story_text") or scan.get("brief") or "")
    all_sidecar_cues = [c for cues in per_clip_tx.values() for c in cues]

    # Build Hook Headline (prefer actual spoken transcript or story line over generic template)
    if clean_tx:
        hook_headline = str(clean_tx[0].get("text", "")).strip() or clauses[0]
    elif all_sidecar_cues:
        hook_headline = str(all_sidecar_cues[-1].get("text", "")).strip() or clauses[0]
    elif scan.get("story_text"):
        hook_headline = clauses[0]
    else:
        hook_headline = hook_formula["ar_template"].format(topic=short_topic, proof="نتيجة ملموسة")

    edl_segments: List[Dict[str, Any]] = []
    subtitle_events: List[Dict[str, Any]] = []
    sticker_events: List[Dict[str, Any]] = []
    sfx_events: List[Dict[str, Any]] = []
    lower_third_title = _truncate_whole_words(topic_label, 44)
    lower_third_subtitle = f"{pcfg['label_ar']}  •  {bpm} BPM"

    max_dur = float(target_duration_s) if (target_duration_s and target_duration_s > 2.0) else (
        34.0 if len(b_rolls) >= 15 else (28.0 if (a_rolls or b_rolls) else 18.0)
    )
    cursor = 0.0
    seg_idx = 0
    broll_idx = 0

    def _next_broll() -> Optional[Dict[str, Any]]:
        nonlocal broll_idx
        if not b_rolls:
            return None
        chosen = b_rolls[broll_idx % len(b_rolls)]
        broll_idx += 1
        return chosen

    if a_rolls:
        # CASE 1: A-Roll + B-Roll Human Edit (Street Interview / Talking Head / Vlog)
        # 1a. Optional Cold-Open Viral Hook (pull top hook A-Roll / B-Roll burst to t=0.0s)
        if pcfg["cold_open"] and (len(a_rolls) >= 1):
            top_a = max(a_rolls, key=lambda c: float(c.get("hook_score", 0.0)))
            k_segs = list(top_a.get("kept_speech_segments") or [])
            if k_segs:
                best_seg = k_segs[-1] if len(k_segs) > 1 else k_segs[0]
                h_start = float(best_seg["start_s"])
                h_dur = min(2.4, max(1.4, float(best_seg["duration_s"])))
            else:
                h_start = 0.0
                h_dur = min(2.2, max(1.2, float(top_a["duration_s"]) * 0.45))
            seg_idx += 1
            edl_segments.append({
                "segment_id": f"seg_{seg_idx:02d}_cold_open",
                "act": 1,
                "act_label": "Cold-Open Viral Hook",
                "role": "a_roll_hook",
                "source_kind": "video",
                "source_id": top_a["id"],
                "source_path": top_a["path"],
                "trim_start_s": round(h_start, 3),
                "trim_end_s": round(h_start + h_dur, 3),
                "duration_s": round(h_dur, 3),
                "tl_start_s": round(cursor, 3),
                "tl_end_s": round(cursor + h_dur, 3),
                "keep_source_audio": True,
                "zoom_factor": 1.06,
                "broll_cutaway": None,
                "transition_out": "camera_flash",
                "transition_overlap_s": 0.0,
            })
            # Bind Cold-Open spoken line directly from matching clip sidecar transcript
            hook_line = hook_headline
            for ct in per_clip_tx.get(top_a["id"].lower(), []):
                ct_s = float(ct.get("start_s", 0.0))
                if h_start - 0.6 <= ct_s <= h_start + h_dur + 0.4:
                    cand_txt = str(ct.get("text", "")).strip()
                    if cand_txt:
                        hook_line = cand_txt
                        break
            subtitle_events.append({
                "text": hook_line,
                "start_s": round(cursor + 0.08, 3),
                "end_s": round(cursor + h_dur - 0.08, 3),
                "is_climax": True,
            })
            sfx_events.append({"time_s": round(cursor + h_dur, 3), "sfx": "whip_pan_fast", "gain_db": -12.0})
            cursor += h_dur

        # 1b. Sequence silence-trimmed A-Roll speech segments with 1.08x jump-cut punch-in & B-Roll L-cuts
        prev_source_id: Optional[str] = None
        punch_toggle = False
        speaker_num = 0
        for clip in a_rolls:
            speaker_num += 1
            kept_list = list(clip.get("kept_speech_segments") or [])
            if not kept_list:
                kept_list = [{"start_s": 0.0, "end_s": min(5.0, float(clip["duration_s"])), "duration_s": min(5.0, float(clip["duration_s"]))}]
            clip_tx = per_clip_tx.get(clip["id"].lower()) or []
            for seg in kept_list:
                if cursor >= max_dur - 0.8:
                    break
                s0 = float(seg["start_s"])
                s1 = float(seg["end_s"])
                dur = min(max_dur - cursor, max(0.8, s1 - s0))
                if dur < 0.7:
                    continue
                if prev_source_id == clip["id"]:
                    punch_toggle = not punch_toggle
                else:
                    punch_toggle = False
                    # Tag each distinct speaker cleanly on entrance
                    if profile_id == "street_interview":
                        sticker_events.append({
                            "kind": "speaker_tag_dual",
                            "label": f"المتحدث {speaker_num}",
                            "subtitle": "مقابلة ميدانية",
                            "anchor": "top_left",
                            "start_s": round(cursor + 0.15, 3),
                            "end_s": round(min(cursor + dur - 0.1, cursor + 2.4), 3),
                        })
                zoom_f = 1.08 if punch_toggle else 1.00

                # Attach B-Roll L-Cut cutaway over middle of longer A-Roll speech while keeping speaker voice!
                cutaway: Optional[Dict[str, Any]] = None
                if b_rolls and dur >= 2.4:
                    br = _next_broll()
                    if br is not None:
                        c_lead = round(dur * 0.28, 3)
                        c_span = round(min(dur * 0.55, max(1.0, float(br.get("duration_s") or 2.2))), 3)
                        cutaway = {
                            "source_id": br["id"],
                            "source_path": br["path"],
                            "media_kind": br["media_kind"],
                            "needs_hdr_to_sdr": bool(br.get("needs_hdr_to_sdr", False)),
                            "source_start_s": 0.0,
                            "rel_start_s": c_lead,
                            "rel_end_s": round(min(dur - 0.15, c_lead + c_span), 3),
                        }

                seg_idx += 1
                act_num = 2 if cursor < max_dur * 0.45 else (3 if cursor < max_dur * 0.80 else 4)
                edl_segments.append({
                    "segment_id": f"seg_{seg_idx:02d}_aroll",
                    "act": act_num,
                    "act_label": f"Act {act_num} — Speaker Dialogue",
                    "role": "a_roll_speech",
                    "source_kind": "video",
                    "source_id": clip["id"],
                    "source_path": clip["path"],
                    "needs_hdr_to_sdr": bool(clip.get("needs_hdr_to_sdr", False)),
                    "source_has_audio": bool(clip.get("has_audio", True)),
                    "trim_start_s": round(s0, 3),
                    "trim_end_s": round(s0 + dur, 3),
                    "duration_s": round(dur, 3),
                    "tl_start_s": round(cursor, 3),
                    "tl_end_s": round(cursor + dur, 3),
                    "keep_source_audio": True,
                    "zoom_factor": zoom_f,
                    "broll_cutaway": cutaway,
                    "transition_out": "hard_cut",
                    "transition_overlap_s": 0.0,
                })
                # Map transcript or clause to caption event
                matched_txt = ""
                for ct in clip_tx:
                    ct_s = float(ct.get("start_s", 0.0))
                    if s0 - 0.5 <= ct_s <= s0 + dur + 0.3:
                        matched_txt = str(ct.get("text", "")).strip()
                        break
                if not matched_txt and clean_tx:
                    matched_txt = str(clean_tx[(seg_idx - 1) % len(clean_tx)].get("text", "")).strip()
                if not matched_txt:
                    matched_txt = clauses[(seg_idx - 1) % len(clauses)]
                subtitle_events.append({
                    "text": matched_txt,
                    "start_s": round(cursor + 0.08, 3),
                    "end_s": round(cursor + dur - 0.08, 3),
                    "is_climax": (act_num in (1, 4)),
                })
                prev_source_id = clip["id"]
                cursor += dur

            # Beat-synced B-Roll breather between distinct A-Roll speakers
            if b_rolls and cursor < max_dur - 2.0:
                br = _next_broll()
                if br is not None:
                    br_dur = round(max(1.2, min(2.0, beat_s * 3.0)), 3)
                    seg_idx += 1
                    edl_segments.append({
                        "segment_id": f"seg_{seg_idx:02d}_broll_breather",
                        "act": 3,
                        "act_label": "Act 3 — Beat-Locked B-Roll Breather",
                        "role": "b_roll_showcase",
                        "source_kind": br["media_kind"],
                        "source_id": br["id"],
                        "source_path": br["path"],
                        "trim_start_s": 0.0,
                        "trim_end_s": br_dur,
                        "duration_s": br_dur,
                        "tl_start_s": round(cursor, 3),
                        "tl_end_s": round(cursor + br_dur, 3),
                        "keep_source_audio": False,
                        "zoom_factor": 1.00,
                        "broll_cutaway": None,
                        "transition_out": "tier1_whip",
                        "transition_overlap_s": 0.0,
                    })
                    sfx_events.append({"time_s": round(cursor, 3), "sfx": "whoosh_up", "gain_db": -14.0})
                    cursor += br_dur
    elif b_rolls:
        # CASE 2: Event / Marketing / Travel / Random B-Roll & Photos Montage (Beat-Locked + Chronological Chapter Stratification)
        target_dur = min(max_dur, max(8.0, sum(min(3.5, max(2.0, float(b.get("duration_s") or 2.8))) for b in b_rolls)))
        beats_per_cut = 4 if bpm >= 115 else 3
        cut_dur_base = round(max(1.4, min(3.2, beats_per_cut * beat_s)), 3)
        max_cuts = 16 if len(b_rolls) >= 14 else 10
        n_cuts = max(4, min(max_cuts, int(round(target_dur / cut_dur_base))))

        # Chronological chapter stratification when pool exceeds `n_cuts` so the entire shoot timeline is represented
        if len(b_rolls) > n_cuts:
            chrono = sorted(b_rolls, key=lambda b: Path(str(b["path"])).name.lower())
            selected_brolls: List[Dict[str, Any]] = []
            for ci in range(n_cuts):
                b0 = int(round(ci * len(chrono) / float(n_cuts)))
                b1 = max(b0 + 1, int(round((ci + 1) * len(chrono) / float(n_cuts))))
                bucket = chrono[b0:b1]
                winner = max(
                    bucket,
                    key=lambda x: 0.55 * float(x.get("quality_score", 0.0)) + 0.45 * float(x.get("hook_score", 0.0)),
                )
                selected_brolls.append(winner)
            # Promote the single best visual video hook candidate to Cut 0 without duplicating
            best_hook = max(
                [b for b in b_rolls if b.get("media_kind") == "video"] or b_rolls,
                key=lambda x: float(x.get("hook_score", 0.0)),
            )
            if best_hook["id"] != selected_brolls[0]["id"]:
                selected_brolls = [best_hook] + [x for x in selected_brolls if x["id"] != best_hook["id"]][: n_cuts - 1]
        else:
            selected_brolls = b_rolls

        act_nums = [1 if k == 0 else (2 if k < n_cuts * 0.45 else (3 if k < n_cuts - 1 else 4)) for k in range(n_cuts)]
        for ci in range(n_cuts):
            asset = selected_brolls[ci % len(selected_brolls)]
            reuse_n = ci // len(selected_brolls)
            a_dur = float(asset.get("duration_s") or 4.0)
            seg_d = round(cut_dur_base * (0.85 if ci == 0 else (1.15 if ci == n_cuts - 1 else 1.0)), 3)
            if asset["media_kind"] == "video" and a_dur >= seg_d + 1.1 and reuse_n == 0:
                # Skip initial 0.55s handheld camera record-button shake & tail 0.35s stop-button shake
                trim_s = round(max(0.55, min(a_dur - seg_d - 0.35, (a_dur - seg_d) * 0.35)), 3)
            elif asset["media_kind"] == "video" and a_dur > seg_d + 0.4:
                trim_s = round((reuse_n * seg_d) % max(0.1, a_dur - seg_d), 3)
            else:
                trim_s = 0.0
            act_num = act_nums[ci]
            seg_idx += 1
            # Obey Murch/Hollywood 80%+ clean-cut law: keep intra-act cuts crisp (`hard_cut`) and reserve
            # stylized 3-tier transitions strictly for Act boundaries (1->2, 2->3, 3->4)
            is_act_boundary = (ci < n_cuts - 1) and (act_nums[ci] != act_nums[ci + 1])
            if is_act_boundary:
                trans_name = "tier1_whip" if act_num == 1 else ("tier2_ember_burn" if act_num == 2 else "tier3_dissolve")
            else:
                trans_name = "hard_cut"
            edl_segments.append({
                "segment_id": f"seg_{seg_idx:02d}_broll",
                "act": act_num,
                "act_label": f"Act {act_num} — Beat Showcase",
                "role": "b_roll_showcase",
                "source_kind": asset["media_kind"],
                "source_id": asset["id"],
                "source_path": asset["path"],
                "needs_hdr_to_sdr": bool(asset.get("needs_hdr_to_sdr", False)),
                "source_has_audio": bool(asset.get("has_audio", False)),
                "trim_start_s": trim_s,
                "trim_end_s": round(trim_s + seg_d, 3),
                "duration_s": seg_d,
                "tl_start_s": round(cursor, 3),
                "tl_end_s": round(cursor + seg_d, 3),
                "keep_source_audio": False,
                "zoom_factor": 1.00,
                "broll_cutaway": None,
                "transition_out": trans_name,
                "transition_overlap_s": 0.0,
            })
            cap_text = hook_headline if ci == 0 else clauses[ci % len(clauses)]
            subtitle_events.append({
                "text": cap_text,
                "start_s": round(cursor + 0.12, 3),
                "end_s": round(cursor + seg_d - 0.12, 3),
                "is_climax": (ci in (0, n_cuts - 1)),
            })
            prev_was_boundary = (ci > 0) and (act_nums[ci - 1] != act_nums[ci])
            if ci > 0 and (ci == 1 or prev_was_boundary or ci % 3 == 0):
                sfx_events.append({
                    "time_s": round(cursor, 3),
                    "sfx": "bass_hit_808" if ci == 1 else ("camera_flash" if prev_was_boundary else "whip_pan_fast"),
                    "gain_db": -13.5,
                })
            cursor += seg_d
    else:
        # CASE 3: Story / Brief / Audio Only -> 4-Act Directed Cinema Plates + Captions + Rhythm
        n_acts = max(4, min(6, len(clauses)))
        t_ov_pad_s = (max(6, min(14, int(round(0.38 * fps)))) / float(fps)) * ((n_acts - 1) / float(n_acts))
        per_act_s = round(max(2.6, min(4.6, ((max_dur if max_dur > 8 else 16.0) / float(n_acts)) + t_ov_pad_s)), 3)
        for ci in range(n_acts):
            act_num = min(4, 1 + int((ci / float(n_acts)) * 4))
            seg_idx += 1
            edl_segments.append({
                "segment_id": f"seg_{seg_idx:02d}_story_plate",
                "act": act_num,
                "act_label": f"Act {act_num} — Story Scene {ci + 1}",
                "role": "story_cinema_plate",
                "source_kind": "procedural_plate",
                "source_id": f"cinema_plate_{ci:02d}",
                "source_path": "",
                "plate_index": ci,
                "trim_start_s": 0.0,
                "trim_end_s": per_act_s,
                "duration_s": per_act_s,
                "tl_start_s": round(cursor, 3),
                "tl_end_s": round(cursor + per_act_s, 3),
                "keep_source_audio": False,
                "zoom_factor": 1.00,
                "broll_cutaway": None,
                "transition_out": "tier2_ember_burn" if ci % 2 == 0 else "tier3_dissolve",
                "transition_overlap_s": 0.0,
            })
            subtitle_events.append({
                "text": clauses[ci % len(clauses)],
                "start_s": round(cursor + 0.18, 3),
                "end_s": round(cursor + per_act_s - 0.18, 3),
                "is_climax": (ci in (0, n_acts - 1)),
            })
            if ci > 0:
                sfx_events.append({
                    "time_s": round(cursor, 3),
                    "sfx": "cinematic_braam" if ci == n_acts - 1 else "whoosh_up",
                    "gain_db": -14.0,
                })
            cursor += per_act_s

    total_duration_s = _sync_timeline_after_transition_overlaps(
        edl_segments, subtitle_events, sfx_events, fps=fps,
    )

    # Ensure Hook subtitle exists on Act 1 if Cold-Open didn't add one
    if not subtitle_events or subtitle_events[0]["start_s"] > 1.2:
        subtitle_events.insert(0, {
            "text": hook_headline,
            "start_s": 0.12,
            "end_s": round(min(2.3, total_duration_s * 0.30), 3),
            "is_climax": True,
        })

    # Schedule choreographed 32-bit RGBA vector stickers across the 4 acts
    default_stks = list(pcfg["default_stickers"])
    if not any(s["kind"] == default_stks[0] for s in sticker_events):
        stk0_kind = default_stks[0]
        stk0_label = (
            "تغطية خاصة • LIVE" if stk0_kind == "live_event_pill"
            else ("سؤال الشارع" if stk0_kind == "street_mic_question"
                  else ("النقطة الأهم" if stk0_kind == "viral_hook_badge"
                        else art_comp.STICKER_ARCHETYPES[stk0_kind]["default_label"]))
        )
        sticker_events.append({
            "kind": stk0_kind,
            "label": stk0_label,
            "subtitle": _truncate_whole_words(topic_label, 26) if stk0_kind in ("street_mic_question", "live_event_pill") else "",
            "start_s": 0.25,
            "end_s": round(min(3.4, total_duration_s * 0.40), 3),
        })
    if len(default_stks) >= 2 and total_duration_s >= 5.0:
        mid_kind = default_stks[1]
        if mid_kind != "speaker_tag_dual" or not any(s["kind"] == "speaker_tag_dual" for s in sticker_events):
            mid_st = round(total_duration_s * 0.42, 3)
            mid_en = round(min(total_duration_s - 0.6, mid_st + 2.8), 3)
            sticker_events.append({
                "kind": mid_kind,
                "label": "+340%" if mid_kind == "stat_metric_counter" else art_comp.STICKER_ARCHETYPES[mid_kind]["default_label"],
                "subtitle": "نمو التفاعل" if mid_kind == "stat_metric_counter" else "",
                "start_s": mid_st,
                "end_s": mid_en,
            })
    if len(default_stks) >= 4 and total_duration_s >= 6.0:
        cta_st = round(max(total_duration_s - 2.8, total_duration_s * 0.76), 3)
        sticker_events.append({
            "kind": default_stks[-1],
            "label": "احفظ المقطع وتابع للمزيد",
            "anchor": "lower_cta",
            "start_s": cta_st,
            "end_s": round(total_duration_s - 0.15, 3),
        })

    # Add synchronized pop/chime SFX for every sticker entrance
    for stk in sticker_events:
        spec = art_comp.STICKER_ARCHETYPES.get(stk["kind"], art_comp.STICKER_ARCHETYPES["viral_hook_badge"])
        sfx_events.append({
            "time_s": round(float(stk["start_s"]), 3),
            "sfx": str(stk.get("sfx") or spec["default_sfx"]),
            "gain_db": -13.5,
        })

    needs_voiceover = bool((not a_rolls) and (not audios))
    vo_script_raw = " ".join(c["text"] for c in subtitle_events[:6]).strip()
    editorial_concept = {
        "profile_id": profile_id,
        "profile_label_ar": pcfg["label_ar"],
        "creative_angle_ar": f"{pcfg['label_ar']}: {topic_label}",
        "hook_formula_id": hook_formula["id"],
        "hook_headline_ar": hook_headline,
        "cold_open_enabled": bool(pcfg["cold_open"] and a_rolls),
        "needs_voiceover": needs_voiceover,
        "voiceover_script_ar": vo_script_raw if needs_voiceover else "",
        "voiceover_tts_vocalized_ar": auto_vocalize_arabic_for_tts(vo_script_raw) if needs_voiceover else "",
        "requires_grammatical_tashkeel_review": bool(needs_voiceover and (_measure_raw_diacritic_ratio(vo_script_raw) < 0.35)),
        "respectful_reverence_lock": sacred,
        "acts_summary": [
            {"act": 1, "goal": "Hook & Pattern Interrupt (0-15%)"},
            {"act": 2, "goal": "Setup / Context / First Answer (15-45%)"},
            {"act": 3, "goal": "Proof / B-Roll L-Cut Escalation (45-80%)"},
            {"act": 4, "goal": "Payoff / Takeaway / CTA (80-100%)"},
        ],
    }

    trinity_gaps = detect_and_compile_trinity_gaps(
        scan,
        profile_id=profile_id,
        editorial_concept=editorial_concept,
        edl_segments=edl_segments,
        target_format=target_format,
        bpm=bpm,
        duration_s=total_duration_s,
        has_external_music=has_external_music,
        has_external_voiceover=has_external_voiceover,
        respectful_reverence_lock=sacred,
    )

    ds_bundle = vds_eng.compile_living_video_design_sheet(
        project_name=editorial_concept["creative_angle_ar"],
        brief=brief or story_text or topic_label,
        script_text=vo_script_raw or story_text or brief,
        target_format=target_format,
        archetype=profile_id,
        fps=fps,
        duration_s=total_duration_s,
        accent_hex=str(theme_pack.get("hero_accent_hex") or "#EAB308"),
        headline_font=pcfg["hook_font"],
        body_font=pcfg["caption_font"],
        out_dir=None,
        render_style_frames=False,
    )

    return {
        "engine_version": STUDIO_VERSION,
        "pipeline_route": "route_19_omni_footage_montage",
        "profile": profile_id,
        "format": target_format,
        "width": width,
        "height": height,
        "fps": fps,
        "bpm": bpm,
        "duration_s": total_duration_s,
        "target_lufs": -20.0 if (sacred or profile_id in ("talking_head_pro", "story_cinema")) else float(pcfg["target_lufs"]),
        "groove_style": pcfg["groove_style"],
        "theme_pack": theme_pack,
        "backing_mode": pcfg["backing_mode"],
        "caption_font": pcfg["caption_font"],
        "hook_font": pcfg["hook_font"],
        "lower_third": {
            "title": lower_third_title,
            "subtitle": lower_third_subtitle,
            "start_s": 0.65,
            "end_s": round(min(4.8, total_duration_s * 0.55), 3),
        },
        "editorial_concept": editorial_concept,
        "living_design_sheet": ds_bundle["design_sheet"],
        "production_pipeline_tracker": ds_bundle["pipeline_tracker"],
        "source_scan": scan,
        "edl_segments": edl_segments,
        "subtitle_events": subtitle_events,
        "sticker_events": sticker_events,
        "sfx_events": sorted(sfx_events, key=lambda x: float(x["time_s"])),
        "creative_trinity_gaps": trinity_gaps,
        "credits_spent": 0,
    }


def _render_editorial_cinema_plate(
    out_png: Path,
    *,
    width: int,
    height: int,
    plate_index: int,
    theme_pack: Dict[str, Any],
) -> Path:
    """Render a clean atmospheric editorial backdrop plate (Headless Chromium HTML/SVG -> FFmpeg fallback)."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    accent = str(theme_pack.get("hero_accent_hex", "#F3C669"))
    browser_exe = art_comp.find_headless_browser()
    if browser_exe:
        tmp_dir = Path(tempfile.mkdtemp(prefix="cineflow_story_plate_"))
        try:
            html_p = tmp_dir / "plate.html"
            prof_p = tmp_dir / "profile"
            prof_p.mkdir(parents=True, exist_ok=True)
            angle = -22 + (plate_index % 4) * 16
            gx = 34 + (plate_index % 3) * 18
            gy = 32 + (plate_index % 2) * 18
            bg_palettes = [
                ("#090C14", "#1B263B", accent),
                ("#140B10", "#2C1620", accent),
                ("#091412", "#14302A", "#34D399"),
                ("#110E09", "#2D2110", "#F59E0B"),
            ]
            c0, c1, c2 = bg_palettes[plate_index % len(bg_palettes)]
            html_src = f"""<!DOCTYPE html><html><body style="margin:0;overflow:hidden;background:{c0};">
<canvas id="c" width="{width}" height="{height}"></canvas>
<script>
const c=document.getElementById('c'), ctx=c.getContext('2d'), W={width}, H={height};
const g=ctx.createRadialGradient(W*{gx/100:.2f}, H*{gy/100:.2f}, 20, W*0.5, H*0.5, Math.max(W,H)*0.85);
g.addColorStop(0,'{c1}'); g.addColorStop(0.55,'{c0}'); g.addColorStop(1,'#040508');
ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
ctx.save(); ctx.translate(W*0.5,H*0.48); ctx.rotate({angle}*Math.PI/180);
const beam=ctx.createLinearGradient(-W*0.5,0,W*0.5,0);
beam.addColorStop(0,'rgba(0,0,0,0)'); beam.addColorStop(0.5,'{c2}33'); beam.addColorStop(1,'rgba(0,0,0,0)');
ctx.fillStyle=beam; ctx.fillRect(-W*0.5,-H*0.8,W,H*1.6); ctx.restore();
ctx.strokeStyle='{c2}44'; ctx.lineWidth=2;
for(let i=0;i<5;i++){{ ctx.beginPath(); ctx.arc(W*0.5, H*0.46, Math.min(W,H)*(0.14+i*0.09), 0, Math.PI*2); ctx.stroke(); }}
let seed={plate_index * 97 + 17};
function rnd(){{ seed=(seed*1664525+1013904223)>>>0; return seed/4294967296; }}
for(let i=0;i<72;i++){{
  const px=rnd()*W, py=rnd()*H, pr=2+rnd()*8;
  const mg=ctx.createRadialGradient(px,py,0,px,py,pr*2.5);
  mg.addColorStop(0,'{c2}88'); mg.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=mg; ctx.beginPath(); ctx.arc(px,py,pr*2.5,0,Math.PI*2); ctx.fill();
}}
</script></body></html>"""
            html_p.write_text(html_src, encoding="utf-8")
            cmd = [
                browser_exe, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-sandbox", "--disable-dev-shm-usage",
                f"--user-data-dir={str(prof_p)}", f"--window-size={width},{height}",
                "--force-device-scale-factor=1", "--virtual-time-budget=400",
                f"--screenshot={str(out_png)}", html_p.resolve().as_uri(),
            ]
            pr = subprocess.run(cmd, capture_output=True, text=True, timeout=18, check=False)
            if pr.returncode == 0 and out_png.is_file() and out_png.stat().st_size > 12000:
                return out_png
        except (OSError, subprocess.SubprocessError):
            pass
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    # Pure FFmpeg offline cinema gradient plate fallback
    cx_f = 0.35 + 0.15 * (plate_index % 3)
    cy_f = 0.36 + 0.14 * (plate_index % 2)
    vf = (
        f"geq=r='clip(16+95*exp(-4.0*((X/W-{cx_f:.2f})^2+(Y/H-{cy_f:.2f})^2)),0,255)':"
        f"g='clip(18+68*exp(-4.0*((X/W-{cx_f:.2f})^2+(Y/H-{cy_f:.2f})^2)),0,255)':"
        f"b='clip(28+44*exp(-4.0*((X/W-{cx_f:.2f})^2+(Y/H-{cy_f:.2f})^2)),0,255)',"
        f"gblur=sigma=8,noise=alls=6:allf=t+u,vignette=angle=PI/4.2"
    )
    subprocess.run(
        [
            shutil.which("ffmpeg") or "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"color=c=black:s={width}x{height}:r=1:d=1",
            "-vf", vf, "-frames:v", "1", str(out_png),
        ],
        capture_output=True, text=True, timeout=30, check=True,
    )
    return out_png


def _render_single_segment_video_and_audio(
    seg: Dict[str, Any],
    out_vid: Path,
    out_aud: Path,
    *,
    width: int,
    height: int,
    fps: int,
    theme_pack: Dict[str, Any],
    tmp_dir: Path,
    ambient_audio_db: Optional[float] = None,
    smart_reframe_9x16: bool = False,
) -> int:
    """Render one EDL segment to exact CFR video + exact sample-aligned 48kHz stereo PCM audio."""
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    dur = max(0.4, float(seg.get("duration_s", 2.0)))
    frames = max(12, int(round(dur * fps)))
    exact_dur = frames / float(fps)
    src_kind = str(seg.get("source_kind", "video"))
    src_path = str(seg.get("source_path", ""))
    trim_s = max(0.0, float(seg.get("trim_start_s", 0.0)))
    zoom_f = max(1.0, min(1.18, float(seg.get("zoom_factor", 1.0))))
    keep_audio = bool(seg.get("keep_source_audio", False)) and src_kind == "video" and Path(src_path).is_file()
    is_hdr = bool(seg.get("needs_hdr_to_sdr", False))
    src_has_audio = bool(seg.get("source_has_audio", False)) and src_kind == "video" and Path(src_path).is_file()

    # Build base video segment (Scale-to-COVER + optional 1.08x jump-cut punch-in + 2x oversampled zoompan for stills)
    if src_kind == "procedural_plate" or not Path(src_path).is_file():
        plate_png = _render_editorial_cinema_plate(
            tmp_dir / f"{seg['segment_id']}_plate.png",
            width=width, height=height, plate_index=int(seg.get("plate_index", 0)), theme_pack=theme_pack,
        )
        src_kind = "image"
        src_path = str(plate_png)

    hdr_tonemap_chain = [
        "zscale=t=linear:npl=203",
        "format=gbrpf32le",
        "zscale=p=bt709",
        "tonemap=mobius:desat=0",
        "zscale=t=bt709:m=bt709:r=tv",
        "eq=saturation=1.18:contrast=1.04",
    ]

    if src_kind == "image":
        up_w, up_h = width * 2, height * 2
        z_expr = f"1.0+0.08*(on/{max(1, frames)})"
        vf = (
            f"scale={up_w}:{up_h}:force_original_aspect_ratio=increase,crop={up_w}:{up_h},"
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps},"
            f"format=yuv420p"
        )
        cmd_v = [
            ffmpeg_bin, "-y", "-v", "error", "-i", src_path,
            "-vf", vf, "-frames:v", str(frames), "-r", str(fps),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
            "-an", str(out_vid),
        ]
    else:
        scaled_w = int(round(width * zoom_f))
        scaled_h = int(round(height * zoom_f))
        scaled_w += scaled_w % 2
        scaled_h += scaled_h % 2
        crop_x = (scaled_w - width) // 2
        # Slight upper bias for talking-head punch-in to preserve headroom
        crop_y = max(0, int((scaled_h - height) * 0.36))
        crop_expr_override: Optional[str] = None
        if smart_reframe_9x16 and width < height:
            try:
                import smart_human_montage_and_live_nle as _shm_eng
                tr_res = _shm_eng.track_subject_and_smooth_9x16_reframe(
                    src_path,
                    target_width=width,
                    target_height=height,
                )
                if tr_res.get("ffmpeg_vf_filter"):
                    crop_expr_override = str(tr_res["ffmpeg_vf_filter"])
            except Exception:
                crop_expr_override = None
        if crop_expr_override:
            vf_parts = [f"fps={fps}", crop_expr_override]
        else:
            vf_parts = [
                f"fps={fps}",
                f"scale={scaled_w}:{scaled_h}:force_original_aspect_ratio=increase:flags=lanczos",
                f"crop={width}:{height}:{crop_x}:{crop_y}",
            ]
        if is_hdr:
            # Empirically calibrated 10-bit HDR10/HLG -> BT.709 SDR Mobius tonemap (preserves daylight vibrancy)
            vf_parts.extend(hdr_tonemap_chain)
        else:
            # Exposure/WB match on 8-bit SDR footage
            try:
                st = post_eng.analyze_clip_luma_chroma(src_path)
                uni = post_eng.build_shot_unification_filter(st, target_y=118.0)
                if uni.get("vf_filter"):
                    vf_parts.append(str(uni["vf_filter"]))
            except (RuntimeError, OSError, ValueError):
                pass
        # Optional subtle flash pulse at tail when `transition_out == 'camera_flash'`
        if seg.get("transition_out") == "camera_flash":
            vf_parts.append(f"eq=brightness='if(gt(t,{max(0.0, exact_dur - 0.14):.3f}),0.38,0)':eval=frame")
        vf_parts.append("format=yuv420p")
        cmd_v = [
            ffmpeg_bin, "-y", "-v", "error",
            "-ss", f"{trim_s:.4f}", "-t", f"{exact_dur + 0.10:.4f}", "-i", src_path,
            "-vf", ",".join(vf_parts), "-frames:v", str(frames), "-r", str(fps),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
            "-an", str(out_vid),
        ]

    pr_v = subprocess.run(cmd_v, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False)
    if pr_v.returncode != 0:
        raise RuntimeError(f"Segment video render failed ({seg['segment_id']}): {pr_v.stderr}")

    # Optional B-Roll Cutaway Picture-Over-Voice (L-Cut / J-Cut) while keeping A-Roll audio untouched!
    cutaway = seg.get("broll_cutaway")
    if isinstance(cutaway, dict) and Path(str(cutaway.get("source_path", ""))).is_file():
        c0 = max(0.05, float(cutaway.get("rel_start_s", 0.3)))
        c1 = min(exact_dur - 0.08, float(cutaway.get("rel_end_s", exact_dur - 0.15)))
        if c1 > c0 + 0.4:
            br_path = str(cutaway["source_path"])
            br_is_img = str(cutaway.get("media_kind", "video")) == "image"
            br_hdr = bool(cutaway.get("needs_hdr_to_sdr", False))
            comp_vid = tmp_dir / f"{seg['segment_id']}_with_broll.mp4"
            in_args = ["-loop", "1", "-t", f"{exact_dur:.4f}", "-i", br_path] if br_is_img else [
                "-stream_loop", "-1", "-t", f"{exact_dur:.4f}", "-i", br_path,
            ]
            br_tm = ("," + ",".join(hdr_tonemap_chain)) if (br_hdr and not br_is_img) else ""
            fc = (
                f"[1:v]fps={fps},scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={width}:{height}{br_tm},format=yuv420p[br];"
                f"[0:v][br]overlay=0:0:enable='between(t,{c0:.3f},{c1:.3f})':shortest=1,format=yuv420p[vout]"
            )
            pr_br = subprocess.run(
                [
                    ffmpeg_bin, "-y", "-v", "error", "-i", str(out_vid), *in_args,
                    "-filter_complex", fc, "-map", "[vout]",
                    "-frames:v", str(frames), "-r", str(fps),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                    "-an", str(comp_vid),
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False,
            )
            if pr_br.returncode == 0 and comp_vid.is_file():
                shutil.move(str(comp_vid), str(out_vid))

    # Extract sample-accurate 48kHz stereo PCM audio (A-Roll speech, subtle natural B-Roll ambient bed, or silence)
    exact_samples = int(round(exact_dur * 48000))
    if keep_audio or (ambient_audio_db is not None and src_has_audio):
        fade_out_st = max(0.0, exact_dur - 0.025)
        if keep_audio:
            af = (
                f"aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,"
                f"apad,atrim=0:{exact_dur:.6f},afade=t=in:st=0:d=0.018,afade=t=out:st={fade_out_st:.6f}:d=0.02"
            )
        else:
            af = (
                f"aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,"
                f"highpass=f=120,lowpass=f=9000,volume={float(ambient_audio_db):.1f}dB,"
                f"apad,atrim=0:{exact_dur:.6f},afade=t=in:st=0:d=0.025,afade=t=out:st={fade_out_st:.6f}:d=0.025"
            )
        pr_a = subprocess.run(
            [
                ffmpeg_bin, "-y", "-v", "error",
                "-ss", f"{trim_s:.4f}", "-t", f"{exact_dur + 0.05:.4f}", "-i", src_path,
                "-vn", "-af", af, "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(out_aud),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False,
        )
        if pr_a.returncode == 0 and out_aud.is_file():
            return frames

    # Exact silence WAV matching `exact_samples`
    out_aud.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_aud), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(48000)
        wf.writeframes(b"\x00" * (exact_samples * 4))
    return frames


def _join_segments_with_3tier_transitions(
    seg_vids: Sequence[Path],
    seg_meta: Sequence[Dict[str, Any]],
    seg_frame_counts: Sequence[int],
    out_mp4: Path,
    *,
    width: int,
    height: int,
    fps: int,
    theme_pack: Dict[str, Any],
    tmp_dir: Path,
) -> Tuple[int, List[float]]:
    """
    Join normalized CFR segments cleanly:
    - Preserves `0`-frame hard cuts / `camera_flash` between lip-synced `A-Roll` segments (zero A/V drift!)
    - Renders real Tier 2 Organic FBM Luma Burn (`render_organic_luma_transition_mp4`), Tier 1 directional
      whip-flash, or Tier 3 optical dissolve across non-A-Roll B-roll & Story Cinema seams.
    Returns `(actual_total_frames, list_of_seam_times_s)`.
    """
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    if len(seg_vids) == 1:
        shutil.copy2(seg_vids[0], out_mp4)
        return int(seg_frame_counts[0]), []

    accent_rgb = art_comp._parse_hex_rgba(str(theme_pack.get("hero_accent_hex", "#F3C669")))  # pylint: disable=protected-access
    rim_tint = (accent_rgb[0] / 255.0, accent_rgb[1] / 255.0, accent_rgb[2] / 255.0)
    t_frames_default = max(6, min(14, int(round(0.38 * fps))))

    # Decide per-boundary overlap frames (strictly 0 whenever either side is lip-synced A-Roll)
    overlaps: List[int] = []
    for i in range(len(seg_vids) - 1):
        sa = seg_meta[i]
        sb = seg_meta[i + 1]
        t_kind = str(sa.get("transition_out", "hard_cut")).lower()
        if sa.get("keep_source_audio") or sb.get("keep_source_audio") or t_kind in ("hard_cut", "camera_flash", "none"):
            overlaps.append(0)
        else:
            tf = min(t_frames_default, seg_frame_counts[i] // 3, seg_frame_counts[i + 1] // 3)
            overlaps.append(tf if tf >= 6 else 0)

    pieces: List[Path] = []
    seam_times: List[float] = []
    actual_frames = 0
    for i, vid in enumerate(seg_vids):
        in_trim = overlaps[i - 1] if i > 0 else 0
        out_trim = overlaps[i] if i < len(overlaps) else 0
        keep_n = max(1, seg_frame_counts[i] - in_trim - out_trim)
        if in_trim > 0 or out_trim > 0:
            body_p = tmp_dir / f"body_{i:03d}.mp4"
            st_s = in_trim / float(fps)
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-v", "error", "-ss", f"{st_s:.5f}", "-i", str(vid),
                    "-frames:v", str(keep_n), "-r", str(fps),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                    "-an", str(body_p),
                ],
                capture_output=True, text=True, timeout=90, check=True,
            )
            pieces.append(body_p)
        else:
            pieces.append(vid)
        actual_frames += keep_n

        if i < len(overlaps):
            seam_times.append(round(actual_frames / float(fps), 3))
            tf = overlaps[i]
            if tf > 0:
                tail_a = tmp_dir / f"tail_a_{i:03d}.mp4"
                head_b = tmp_dir / f"head_b_{i:03d}.mp4"
                trans_p = tmp_dir / f"trans_{i:03d}.mp4"
                a_start_s = max(0.0, (seg_frame_counts[i] - tf) / float(fps))
                subprocess.run(
                    [
                        ffmpeg_bin, "-y", "-v", "error", "-ss", f"{a_start_s:.5f}", "-i", str(vid),
                        "-frames:v", str(tf), "-r", str(fps),
                        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p",
                        "-an", str(tail_a),
                    ],
                    capture_output=True, text=True, timeout=60, check=True,
                )
                subprocess.run(
                    [
                        ffmpeg_bin, "-y", "-v", "error", "-i", str(seg_vids[i + 1]),
                        "-frames:v", str(tf), "-r", str(fps),
                        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p",
                        "-an", str(head_b),
                    ],
                    capture_output=True, text=True, timeout=60, check=True,
                )
                t_kind = str(seg_meta[i].get("transition_out", "tier2_ember_burn")).lower()
                if t_kind == "tier1_whip":
                    matte_k = "flare_sweep"
                elif t_kind == "tier3_dissolve":
                    matte_k = "bokeh_iris"
                else:
                    matte_k = "ember_burn"
                art_comp.render_organic_luma_transition_mp4(
                    tail_a, head_b, trans_p,
                    width=width, height=height, fps=fps, frames=tf,
                    matte_kind=matte_k, rim_tint=rim_tint, seed=1300 + i * 19,
                )
                pieces.append(trans_p)
                actual_frames += tf

    concat_txt = tmp_dir / "v_pieces_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in pieces), encoding="utf-8")
    subprocess.run(
        [
            ffmpeg_bin, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-r", str(fps), "-frames:v", str(actual_frames),
            "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-color_range", "tv", "-an", str(out_mp4),
        ],
        capture_output=True, text=True, timeout=240, check=True,
    )
    return actual_frames, seam_times


def _build_sfx_bus_wav(
    sfx_events: Sequence[Dict[str, Any]],
    out_wav: Path,
    *,
    duration_s: float,
    sample_rate: int = 48000,
    sacred: bool = False,
) -> Path:
    """Render all timed SFX cues (whooshes, sticker pops, flashes, 808 hits) into one 48kHz stereo WAV."""
    total_samples = max(sample_rate, int(round(max(0.5, duration_s) * sample_rate)))
    left = array.array("f", [0.0]) * total_samples
    right = array.array("f", [0.0]) * total_samples

    if not sacred:
        tmp_dir = Path(tempfile.mkdtemp(prefix="cineflow_sfx_bus_"))
        try:
            cache: Dict[str, List[float]] = {}
            for idx, ev in enumerate(sfx_events):
                kind = str(ev.get("sfx", "ui_sticker_pop")).strip().lower()
                if kind not in post_eng.SUPPORTED_PROCEDURAL_SFX:
                    kind = "ui_sticker_pop"
                if kind not in cache:
                    wav_p = tmp_dir / f"{kind}.wav"
                    sfx_dur = 0.22 if kind in ("ui_sticker_pop", "mic_on_click", "tap", "pop", "whip_pan_fast") else 0.45
                    post_eng.synthesize_procedural_sfx_wav(kind, str(wav_p), duration_s=sfx_dur, sample_rate=sample_rate)
                    with wave.open(str(wav_p), "rb") as wf:
                        raw = wf.readframes(wf.getnframes())
                    arr = array.array("h")
                    arr.frombytes(raw)
                    cache[kind] = [x / 32768.0 for x in arr]
                s_data = cache[kind]
                start_idx = max(0, int(round(float(ev.get("time_s", 0.0)) * sample_rate)))
                gain_lin = 10.0 ** (float(ev.get("gain_db", -13.0)) / 20.0)
                pan = -0.18 if (idx % 2 == 0) else 0.18
                lg = math.sqrt(0.5 * (1.0 - pan)) * gain_lin
                rg = math.sqrt(0.5 * (1.0 + pan)) * gain_lin
                end_idx = min(total_samples, start_idx + len(s_data))
                for k in range(end_idx - start_idx):
                    v = s_data[k]
                    left[start_idx + k] += v * lg
                    right[start_idx + k] += v * rg
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    pcm = array.array("h")
    for i in range(total_samples):
        pcm.append(int(max(-1.0, min(1.0, left[i])) * 29000.0))
        pcm.append(int(max(-1.0, min(1.0, right[i])) * 29000.0))
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return out_wav


def _write_rounded_mask_png(out_png: Path, w: int, h: int, radius: int) -> None:
    r = max(0, min(radius, w // 2, h // 2))
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        dy = (r - y) if y < r else ((y - (h - 1 - r)) if y >= h - r else 0)
        for x in range(w):
            dx = (r - x) if x < r else ((x - (w - 1 - r)) if x >= w - r else 0)
            if dx > 0 and dy > 0:
                dist = math.hypot(dx, dy)
                if dist <= r - 0.5:
                    rows.append(255)
                elif dist >= r + 0.5:
                    rows.append(0)
                else:
                    rows.append(int(round(255.0 * (r + 0.5 - dist))))
            else:
                rows.append(255)

    def _chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_png.write_bytes(
        b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(bytes(rows), level=4)) + _chunk(b"IEND", b"")
    )


def _apply_glass_blur_regions(
    in_mp4: Path,
    out_mp4: Path,
    glass_regions: Sequence[Dict[str, Any]],
    *,
    width: int,
    height: int,
    fps: int,
    total_frames: int,
    duration_s: float,
    tmp_dir: Path,
) -> Path:
    if not glass_regions:
        return in_mp4
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    cur = in_mp4
    batches = [list(glass_regions[i : i + 6]) for i in range(0, len(glass_regions), 6)]
    for b_idx, batch in enumerate(batches):
        is_last = b_idx == len(batches) - 1
        target = out_mp4 if is_last else (tmp_dir / f"glass_b{b_idx:02d}.mp4")
        cmd: List[str] = [ffmpeg_bin, "-y", "-v", "error", "-i", str(cur)]
        for r_i, reg in enumerate(batch):
            mk = tmp_dir / f"gm_{b_idx}_{r_i}.png"
            _write_rounded_mask_png(mk, int(reg["w"]), int(reg["h"]), int(reg.get("radius", 18)))
            cmd.extend(["-loop", "1", "-t", f"{duration_s:.3f}", "-i", str(mk)])
        split_lbls = ["[gbase]"] + [f"[gsrc{i}]" for i in range(len(batch))]
        fc: List[str] = [f"[0:v]split={len(batch) + 1}{''.join(split_lbls)}"]
        prev = "[gbase]"
        for r_i, reg in enumerate(batch):
            out_l = "[gvout]" if r_i == len(batch) - 1 else f"[gst{r_i}]"
            fc.append(
                f"[gsrc{r_i}]crop={reg['w']}:{reg['h']}:{reg['x']}:{reg['y']},"
                f"gblur=sigma={float(reg.get('blur_sigma', 14.0)):.1f},format=rgba[gbl{r_i}]"
            )
            fc.append(f"[{r_i + 1}:v]format=gray[gmk{r_i}]")
            fc.append(f"[gbl{r_i}][gmk{r_i}]alphamerge=shortest=1[gp{r_i}]")
            fc.append(
                f"{prev}[gp{r_i}]overlay=x={reg['x']}:y={reg['y']}:"
                f"enable='between(t,{float(reg['start_s']):.3f},{float(reg['end_s']):.3f})':format=auto{out_l}"
            )
            prev = out_l
        cmd.extend([
            "-filter_complex", ";".join(fc) + ";[gvout]format=yuv420p[vout]",
            "-map", "[vout]", "-frames:v", str(total_frames), "-r", str(fps),
            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
            "-an", str(target),
        ])
        pr = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, check=False)
        if pr.returncode != 0:
            return cur
        cur = target
    return cur


def _composite_rgba_png_overlays(
    in_mp4: Path,
    out_mp4: Path,
    png_events: Sequence[Dict[str, Any]],
    *,
    fps: int,
    total_frames: int,
    tmp_dir: Path,
) -> Path:
    if not png_events:
        return in_mp4
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    cur = in_mp4
    batches = [list(png_events[i : i + 14]) for i in range(0, len(png_events), 14)]
    for b_idx, batch in enumerate(batches):
        is_last = b_idx == len(batches) - 1
        target = out_mp4 if is_last else (tmp_dir / f"ov_b{b_idx:02d}.mp4")
        cmd: List[str] = [ffmpeg_bin, "-y", "-v", "error", "-i", str(cur)]
        for ev in batch:
            cmd.extend(["-i", str(ev["png_path"])])
        fc: List[str] = []
        prev = "[0:v]"
        for i, ev in enumerate(batch):
            out_l = "[vout]" if i == len(batch) - 1 else f"[ov{i}]"
            st = float(ev["start_s"])
            en = float(ev["end_s"])
            fc.append(f"{prev}[{i + 1}:v]overlay=0:0:enable='gte(t,{st:.4f})*lt(t,{en:.4f})':format=auto{out_l}")
            prev = out_l
        cmd.extend([
            "-filter_complex", ";".join(fc),
            "-map", "[vout]", "-frames:v", str(total_frames), "-r", str(fps),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
            "-an", str(target),
        ])
        pr = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, check=False)
        if pr.returncode != 0:
            raise RuntimeError(f"RGBA overlay composite failed (batch {b_idx}): {pr.stderr}")
        cur = target
    return cur


def _write_clean_srt(subtitle_events: Sequence[Dict[str, Any]], srt_path: Path) -> None:
    def _fmt(sec: float) -> str:
        ms = max(0, int(round(sec * 1000.0)))
        h, rem = divmod(ms, 3600000)
        m, rem = divmod(rem, 60000)
        s, rem_ms = divmod(rem, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{rem_ms:03d}"

    lines: List[str] = []
    for idx, ev in enumerate(subtitle_events, start=1):
        txt = art_comp.sanitize_display_text(str(ev.get("text", "")))
        if not txt:
            continue
        lines.append(f"{idx}\n{_fmt(float(ev['start_s']))} --> {_fmt(float(ev['end_s']))}\n{txt}\n")
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def _measure_ebur128(media_path: Path) -> Dict[str, float]:
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    pr = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-i", str(media_path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False,
    )
    log = (pr.stderr or "") + "\n" + (pr.stdout or "")
    lufs = -16.0
    tp = -2.0
    m_i = re.findall(r"I:\s*([-0-9.]+)\s*LUFS", log)
    if m_i:
        lufs = float(m_i[-1])
    m_p = re.findall(r"Peak:\s*([-0-9.]+)\s*dBFS", log)
    if m_p:
        tp = float(m_p[-1])
    return {"integrated_lufs": round(lufs, 2), "true_peak_dbfs": round(tp, 2)}


def _plan_to_nle_package(plan: Dict[str, Any]) -> Dict[str, Any]:
    """Convert an omni montage plan into a CineFlow `06_package.json`-compatible dict for CapCut/NLE export."""
    blocks: List[Dict[str, Any]] = []
    for idx, seg in enumerate(plan.get("edl_segments") or [], start=1):
        blocks.append({
            "block_id": idx,
            "duration_s": float(seg["duration_s"]),
            "shot_title": seg["act_label"],
            "visual_prompt": f"{seg['role']} ({seg['source_id']})",
            "asset_path": seg.get("source_path") or "",
            "dialogue_ar": "",
        })
    return {
        "project": {
            "title": plan["editorial_concept"]["creative_angle_ar"],
            "aspect_ratio": plan["format"],
            "runtime_s": plan["duration_s"],
            "montage": {"beat_map": {"bpm": plan["bpm"], "fps": plan["fps"]}},
        },
        "blocks": blocks,
    }


def render_omni_footage_montage(
    *,
    out_dir: Union[str, Path],
    inputs: Optional[Sequence[Union[str, Path]]] = None,
    input_dir: Optional[Union[str, Path]] = None,
    profile: str = "auto",
    target_format: str = "9:16",
    target_duration_s: Optional[float] = None,
    story_text: str = "",
    brief: str = "",
    transcript_path: Optional[Union[str, Path]] = None,
    voiceover_path: Optional[Union[str, Path]] = None,
    music_path: Optional[Union[str, Path]] = None,
    auto_music: bool = True,
    video_theme: str = "auto",
    vfx_intensity: str = "subtle",
    fonts_dir: Optional[Union[str, Path]] = None,
    export_nle: bool = False,
    extract_keyframes: bool = False,
    ambient_audio_db: Optional[float] = -22.0,
    smart_reframe_9x16: bool = False,
    use_hardware_gpu: bool = True,
    plan_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Execute the complete end-to-end human-editor footage montage render at `0` paid credits:
    - Normalizes & grades mixed-aspect raw clips (A-Roll lip-sync + 1.08x jump-cut punch-in + B-Roll L-cuts)
    - Applies 33x33x33 3D `.cube` LUT + optical halation + optional VFX + True Glassmorphism blur
    - Composites 32-bit RGBA Arabic kinetic captions, Lower Third, and 32-bit RGBA vector stickers
    - Mixes 4-bus 48kHz audio (A-Roll/VO + lookahead-ducked music/groove + choreographed SFX -> broadcast LUFS)
    """
    assert_not_source_archive_target(out_dir)
    out_p = Path(out_dir).expanduser().resolve()
    out_p.mkdir(parents=True, exist_ok=True)
    has_ext_music = bool(music_path and Path(music_path).expanduser().is_file())
    has_ext_vo = bool(voiceover_path and Path(voiceover_path).expanduser().is_file())

    plan = plan_override if plan_override is not None else compile_omni_footage_montage_plan(
        inputs=inputs,
        input_dir=input_dir,
        profile=profile,
        target_format=target_format,
        target_duration_s=target_duration_s,
        story_text=story_text,
        brief=brief,
        transcript_path=transcript_path,
        video_theme=video_theme,
        has_external_music=has_ext_music,
        has_external_voiceover=has_ext_vo,
    )

    width = int(plan["width"])
    height = int(plan["height"])
    fps = int(plan["fps"])
    theme_pack = dict(plan["theme_pack"])
    sacred = bool(plan["editorial_concept"].get("respectful_reverence_lock", False))
    target_lufs = float(plan["target_lufs"])
    eff_fonts_dir = _resolve_fonts_dir(fonts_dir)
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"

    # Stage 3 Mandatory Look-Dev Lock: materialize 00_Design_Sheet (design_sheet.json + 4 Style Frames + tracker) BEFORE Stage 4 cutting
    ds_dir = out_p / "00_Design_Sheet"
    sample_clip_paths = [
        str(s.get("source_path"))
        for s in (plan.get("edl_segments") or [])
        if s.get("source_path") and Path(str(s["source_path"])).is_file()
    ][:4]
    ds_res = vds_eng.compile_living_video_design_sheet(
        project_name=str((plan.get("editorial_concept") or {}).get("creative_angle_ar") or "CineFlow_Montage"),
        inputs=sample_clip_paths or None,
        brief=brief or story_text,
        script_text=str((plan.get("editorial_concept") or {}).get("voiceover_script_ar") or story_text or brief),
        target_format=str(plan.get("format", "9:16")),
        archetype=str(plan.get("profile", "auto")),
        fps=fps,
        duration_s=float(plan.get("duration_s", 30.0)),
        accent_hex=str(theme_pack.get("hero_accent_hex") or "#EAB308"),
        headline_font=str(plan.get("hook_font") or "Cairo"),
        body_font=str(plan.get("caption_font") or "IBM Plex Sans Arabic"),
        out_dir=ds_dir,
        render_style_frames=True,
    )
    plan["living_design_sheet"] = ds_res["design_sheet"]
    plan["production_pipeline_tracker"] = vds_eng.advance_5stage_pipeline_tracker(
        ds_res["pipeline_tracker"],
        "4_Post_Production",
        design_sheet_locked=True,
        strict=False,
    )

    tmp_dir = Path(tempfile.mkdtemp(prefix="cineflow_v13_render_"))
    try:
        # 1. Render every EDL segment with exact frame count & sample-aligned 48kHz audio
        seg_vids: List[Path] = []
        seg_auds: List[Path] = []
        seg_frame_counts: List[int] = []
        speech_windows: List[Dict[str, float]] = []
        tl_cur = 0.0
        eff_ambient_db = (
            ambient_audio_db
            if (ambient_audio_db is not None and plan.get("profile") in ("vlog_creator", "event_recap", "story_cinema", "marketing_promo"))
            else None
        )
        for idx, seg in enumerate(plan["edl_segments"]):
            sv = tmp_dir / f"seg_{idx:03d}.mp4"
            sa = tmp_dir / f"seg_{idx:03d}.wav"
            f_cnt = _render_single_segment_video_and_audio(
                seg, sv, sa, width=width, height=height, fps=fps, theme_pack=theme_pack,
                tmp_dir=tmp_dir, ambient_audio_db=eff_ambient_db,
                smart_reframe_9x16=bool(smart_reframe_9x16),
            )
            seg_vids.append(sv)
            seg_auds.append(sa)
            seg_frame_counts.append(f_cnt)
            seg_exact_dur = f_cnt / float(fps)
            if seg.get("keep_source_audio"):
                speech_windows.append({"start_s": round(tl_cur, 3), "end_s": round(tl_cur + seg_exact_dur, 3)})
            tl_cur += seg_exact_dur

        # 2. Join CFR video segments with 3-Tier zero-slide transitions (0-frame overlap on A-Roll lip-sync!)
        raw_video_p = tmp_dir / "raw_concat.mp4"
        total_frames, _seam_times = _join_segments_with_3tier_transitions(
            seg_vids, plan["edl_segments"], seg_frame_counts, raw_video_p,
            width=width, height=height, fps=fps, theme_pack=theme_pack, tmp_dir=tmp_dir,
        )
        exact_total_s = total_frames / float(fps)

        a_list_p = tmp_dir / "a_concat.txt"
        a_list_p.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_auds), encoding="utf-8")
        dialogue_wav_p = tmp_dir / "dialogue_spine.wav"
        subprocess.run(
            [
                ffmpeg_bin, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(a_list_p),
                "-af", f"apad,atrim=0:{exact_total_s:.6f}",
                "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(dialogue_wav_p),
            ],
            capture_output=True, text=True, timeout=120, check=True,
        )

        # Overlay external voiceover or single input audio asset when supplied
        ext_vo_src: Optional[Path] = None
        if has_ext_vo and voiceover_path:
            ext_vo_src = Path(voiceover_path).expanduser().resolve()
        elif not speech_windows and plan["source_scan"].get("audio_assets"):
            ext_vo_src = Path(plan["source_scan"]["audio_assets"][0]["path"]).expanduser().resolve()

        if ext_vo_src and ext_vo_src.is_file():
            mixed_vo = tmp_dir / "dialogue_plus_vo.wav"
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-v", "error", "-i", str(dialogue_wav_p), "-i", str(ext_vo_src),
                    "-filter_complex",
                    f"[1:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,apad,atrim=0:{exact_total_s:.6f}[vo];"
                    f"[0:a][vo]amix=inputs=2:duration=first:normalize=0[aout]",
                    "-map", "[aout]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(mixed_vo),
                ],
                capture_output=True, text=True, timeout=120, check=True,
            )
            dialogue_wav_p = mixed_vo
            vo_detected: List[Dict[str, float]] = []
            try:
                vo_sils, vo_dur = post_eng.detect_media_silences_ffmpeg(
                    str(ext_vo_src), noise_db=-34.0, min_silence_s=0.35,
                )
                vo_plan = post_eng.plan_adaptive_silence_cuts(
                    vo_sils, max(0.1, float(vo_dur or exact_total_s)), mode="remove",
                )
                for seg_s in vo_plan.get("kept_speech_segments") or []:
                    s0 = max(0.0, min(exact_total_s, float(seg_s.get("start_s", 0.0))))
                    s1 = max(0.0, min(exact_total_s, float(seg_s.get("end_s", exact_total_s))))
                    if s1 > s0 + 0.08:
                        vo_detected.append({"start_s": round(s0, 3), "end_s": round(s1, 3)})
            except (RuntimeError, OSError, ValueError):
                vo_detected = []
            if vo_detected:
                speech_windows.extend(vo_detected)
            else:
                speech_windows.append({"start_s": 0.0, "end_s": round(exact_total_s, 3)})

        # 3. Apply 33x33x33 3D .cube LUT (gentle daylight-safe intensity on HDR10 sources) + subtle vignette + optional VFX
        any_hdr = any(bool(s.get("needs_hdr_to_sdr")) for s in plan["edl_segments"])
        lut_intensity = 0.42 if any_hdr else 0.85
        lut_path = tmp_dir / "theme_grade.cube"
        sls_dir.generate_theme_3d_cube_lut(theme_pack["theme_id"], lut_path, size=33, intensity=lut_intensity)
        lut_esc = lut_path.as_posix().replace(":", r"\:")
        graded_p = tmp_dir / "graded.mp4"
        grade_vf = (
            f"lut3d=file='{lut_esc}':interp=trilinear,"
            f"vignette=angle={theme_pack.get('vignette_angle', 'PI/4.5')},format=yuv420p"
        )
        subprocess.run(
            [
                ffmpeg_bin, "-y", "-v", "error", "-i", str(raw_video_p),
                "-vf", grade_vf, "-frames:v", str(total_frames), "-r", str(fps),
                "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                "-an", str(graded_p),
            ],
            capture_output=True, text=True, timeout=240, check=True,
        )
        cur_vid = graded_p

        vfx_scale_map = {"none": 0.0, "subtle": 0.55, "cinematic": 0.90, "intense": 1.25}
        vfx_scale = vfx_scale_map.get(str(vfx_intensity or "subtle").lower(), 0.55)
        if vfx_scale > 0.0:
            vfx_mp4 = tmp_dir / "vfx_loop.mp4"
            vfx_op = min(0.55, float(theme_pack.get("vfx_opacity_default", 0.36)) * vfx_scale)
            art_comp.generate_vfx_overlay_loop_mp4(
                vfx_mp4,
                vfx_layer=str(theme_pack.get("vfx_layer", "fine_dust_and_grain")),
                width=width, height=height, fps=fps, duration_s=min(4.0, exact_total_s),
            )
            vfx_comp = tmp_dir / "with_vfx.mp4"
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-v", "error",
                    "-i", str(cur_vid), "-stream_loop", "-1", "-t", f"{exact_total_s:.4f}", "-i", str(vfx_mp4),
                    "-filter_complex",
                    f"[0:v]format=gbrp[vb];[1:v]fps={fps},scale={width}:{height}:flags=bilinear,format=gbrp[vf];"
                    f"[vb][vf]blend=all_mode=screen:all_opacity={vfx_op:.3f},format=yuv420p[vout]",
                    "-map", "[vout]", "-frames:v", str(total_frames), "-r", str(fps),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                    "-an", str(vfx_comp),
                ],
                capture_output=True, text=True, timeout=240, check=True,
            )
            cur_vid = vfx_comp

        # 4. Auto Forced Audio-Caption Tri-Lock Alignment + 32-bit RGBA Arabic Kinetic Captions + Stickers
        audio_caption_sync_audit: Optional[Dict[str, Any]] = None
        if ext_vo_src and ext_vo_src.is_file():
            try:
                import audio_caption_sync_engine as acs_eng
                existing_subs = list(plan.get("subtitle_events") or [])
                has_word_ts = bool(existing_subs) and all(
                    isinstance(c.get("word_timestamps"), list) and len(c["word_timestamps"]) > 0
                    for c in existing_subs
                )
                vo_script_txt = str((plan.get("editorial_concept") or {}).get("voiceover_script_ar") or "").strip()
                if (not has_word_ts) and vo_script_txt and bool(plan.get("auto_align_captions_to_voiceover", True)):
                    aligned_vo = acs_eng.align_script_words_to_audio(vo_script_txt, ext_vo_src)
                    synced_cues = acs_eng.build_synced_kinetic_caption_cues(
                        aligned_vo,
                        target_format=str(plan.get("format", "9:16")),
                    )
                    if synced_cues:
                        plan["subtitle_events"] = synced_cues
                audio_caption_sync_audit = acs_eng.audit_audio_caption_sync(
                    plan.get("subtitle_events") or [],
                    ext_vo_src,
                    expected_script=vo_script_txt,
                )
            except (ImportError, OSError, ValueError):
                audio_caption_sync_audit = None

        eff_prog_reveal = bool(
            plan.get(
                "progressive_word_reveal",
                plan["backing_mode"] in ("active_word_pill", "kinetic_word_pop", "lower_pocket_halo", "festival_display_burst"),
            )
        )
        ov_pack = art_comp.render_rgba_overlay_pack(
            width=width,
            height=height,
            out_dir=tmp_dir / "rgba_captions",
            cues=plan["subtitle_events"],
            theme=theme_pack,
            caption_font_family=plan["caption_font"],
            hook_font_family=plan["hook_font"],
            fonts_dir=eff_fonts_dir,
            backing_mode=plan["backing_mode"],
            lower_third_title=plan["lower_third"]["title"],
            lower_third_subtitle=plan["lower_third"]["subtitle"],
            lower_third_start_s=float(plan["lower_third"]["start_s"]),
            lower_third_end_s=float(plan["lower_third"]["end_s"]),
            progressive_word_reveal=eff_prog_reveal,
        )
        stk_pack = art_comp.render_rgba_stickers_batch(
            plan["sticker_events"],
            tmp_dir / "rgba_stickers",
            width=width,
            height=height,
            fonts_dir=eff_fonts_dir,
            theme_pack=theme_pack,
            avoid_hook_zone=True,
        )

        all_glass = list(ov_pack.get("glass_regions") or []) + list(stk_pack.get("glass_regions") or [])
        if all_glass:
            cur_vid = _apply_glass_blur_regions(
                cur_vid, tmp_dir / "with_glass.mp4", all_glass,
                width=width, height=height, fps=fps, total_frames=total_frames, duration_s=exact_total_s, tmp_dir=tmp_dir,
            )

        png_overlays: List[Dict[str, Any]] = []
        if ov_pack.get("available"):
            if ov_pack.get("lower_third"):
                png_overlays.append(ov_pack["lower_third"])
            png_overlays.extend(ov_pack.get("overlays") or [])
        png_overlays.extend(stk_pack.get("stickers") or [])
        if png_overlays:
            cur_vid = _composite_rgba_png_overlays(
                cur_vid, tmp_dir / "with_overlays.mp4", png_overlays,
                fps=fps, total_frames=total_frames, tmp_dir=tmp_dir,
            )

        # 5. Build 4-Bus 48kHz Audio Master (Dialogue/A-Roll + Ducked Music/Groove + Choreographed SFX)
        music_wav_p: Optional[Path] = None
        if has_ext_music and music_path:
            music_wav_p = tmp_dir / "ext_music_48k.wav"
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-v", "error", "-stream_loop", "-1", "-t", f"{exact_total_s:.4f}",
                    "-i", str(Path(music_path).expanduser().resolve()),
                    "-vn", "-af", f"aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,{sls_dir.VOCAL_POCKET_EQ_FILTER}",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(music_wav_p),
                ],
                capture_output=True, text=True, timeout=120, check=True,
            )
        elif auto_music and not sacred:
            gen_m = sls_dir.synthesize_procedural_music_groove_wav(
                tmp_dir / "proc_groove.wav",
                duration_s=exact_total_s,
                groove_style=plan["groove_style"],
                bpm=int(plan["bpm"]),
                respectful_reverence_lock=sacred,
            )
            if gen_m:
                music_wav_p = Path(gen_m["wav_path"])

        sfx_wav_p = _build_sfx_bus_wav(
            plan["sfx_events"], tmp_dir / "sfx_bus.wav", duration_s=exact_total_s, sacred=sacred,
        )

        # Duck music bus cleanly during speech windows using CineFlow's non-pumping lookahead ducking envelope
        duck_expr = "1.0"
        if speech_windows and music_wav_p is not None:
            duck_plan = build_speech_ducking_envelope(
                speech_windows, music_base_db=-6.5, duck_depth_db=-10.5, pause_bridge_s=0.65,
            )
            duck_expr = str(duck_plan.get("ffmpeg_volume_expression") or "0.35")

        mixed_audio_p = tmp_dir / "master_audio_pre.wav"
        if music_wav_p is not None:
            music_gain = f"volume='{duck_expr}':eval=frame" if speech_windows else "volume=-4.5dB"
            a_fc = (
                f"[0:a]aresample=48000,atrim=0:{exact_total_s:.6f}[dlg];"
                f"[1:a]aresample=48000,{sls_dir.VOCAL_POCKET_EQ_FILTER},{music_gain},atrim=0:{exact_total_s:.6f}[mus];"
                f"[2:a]aresample=48000,atrim=0:{exact_total_s:.6f}[sfx];"
                f"[dlg][mus][sfx]amix=inputs=3:duration=first:normalize=0,"
                f"loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=9:linear=true,"
                f"alimiter=limit=0.891:level=false:asc=true[aout]"
            )
            a_inputs = ["-i", str(dialogue_wav_p), "-i", str(music_wav_p), "-i", str(sfx_wav_p)]
        else:
            a_fc = (
                f"[0:a]aresample=48000,atrim=0:{exact_total_s:.6f}[dlg];"
                f"[1:a]aresample=48000,atrim=0:{exact_total_s:.6f}[sfx];"
                f"[dlg][sfx]amix=inputs=2:duration=first:normalize=0,"
                f"loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=9:linear=true,"
                f"alimiter=limit=0.891:level=false:asc=true[aout]"
            )
            a_inputs = ["-i", str(dialogue_wav_p), "-i", str(sfx_wav_p)]

        subprocess.run(
            [
                ffmpeg_bin, "-y", "-v", "error", *a_inputs,
                "-filter_complex", a_fc, "-map", "[aout]",
                "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(mixed_audio_p),
            ],
            capture_output=True, text=True, timeout=180, check=True,
        )

        # 6. Mux final broadcast MP4 (`NVENC/VideoToolbox/QSV/AMF -> libx264` + AAC-LC 192k 48kHz + faststart)
        hw_master = post_eng.build_universal_hardware_encode_args(
            bitrate="18M", maxrate="22M", bufsize="36M", cq=17, gop=max(12, fps),
            probe_live=bool(use_hardware_gpu),
        )
        fmt_tag = plan["format"].replace(":", "x")
        master_mp4 = out_p / f"master_{fmt_tag}.mp4"
        subprocess.run(
            [
                ffmpeg_bin, "-y", "-v", "error", "-i", str(cur_vid), "-i", str(mixed_audio_p),
                "-map", "0:v:0", "-map", "1:a:0",
                *hw_master["ffmpeg_video_args"],
                "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", "-movflags", "+faststart", str(master_mp4),
            ],
            capture_output=True, text=True, timeout=240, check=True,
        )
        plan["video_encoder_used"] = hw_master["encoder"]

        # 7. Write deliverables: captions.srt, montage_plan.json, gap_fill_trinity_bundle.json, optional keyframes & NLE
        srt_path = out_p / "captions.srt"
        _write_clean_srt(plan["subtitle_events"], srt_path)

        plan_json_p = out_p / "montage_plan.json"
        plan_json_p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

        trinity_json_p = out_p / "gap_fill_trinity_bundle.json"
        trinity_json_p.write_text(
            json.dumps(plan["creative_trinity_gaps"], ensure_ascii=False, indent=2), encoding="utf-8",
        )

        nle_summary: Optional[Dict[str, Any]] = None
        if export_nle:
            nle_pkg = _plan_to_nle_package(plan)
            nle_summary = export_all_nle_bundles(nle_pkg, str(out_p / "nle_exports"))

        keyframes_paths: List[str] = []
        if extract_keyframes:
            kf_dir = out_p / "keyframes"
            kf_dir.mkdir(parents=True, exist_ok=True)
            for tag, frac in (("hook", 0.08), ("mid", 0.48), ("climax", 0.82)):
                ts = max(0.1, min(exact_total_s - 0.1, exact_total_s * frac))
                kf_p = kf_dir / f"kf_{tag}.png"
                subprocess.run(
                    [ffmpeg_bin, "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(master_mp4), "-frames:v", "1", str(kf_p)],
                    capture_output=True, text=True, timeout=30, check=False,
                )
                if kf_p.is_file():
                    keyframes_paths.append(str(kf_p))

        final_probe = _ffprobe_media_info(master_mp4)
        loudness = _measure_ebur128(master_mp4)
        ds_qc = vds_eng.audit_design_sheet_10_point_qc(
            ds_res["design_sheet"],
            style_frames_dir=ds_dir / "style_frames",
            measured_lufs=loudness.get("integrated_lufs"),
            measured_dbtp=loudness.get("true_peak_dbfs"),
        )
        final_tracker = vds_eng.advance_5stage_pipeline_tracker(
            plan["production_pipeline_tracker"],
            "5_Forensic_QC_and_Final_Delivery",
            design_sheet_locked=True,
            strict=False,
        )
        tracker_json_p = ds_dir / "production_pipeline_tracker.json"
        tracker_json_p.write_text(json.dumps(final_tracker, ensure_ascii=False, indent=2), encoding="utf-8")

        return {
            "engine_version": STUDIO_VERSION,
            "status": "PASS",
            "profile": plan["profile"],
            "format": plan["format"],
            "master_mp4": str(master_mp4),
            "captions_srt": str(srt_path),
            "montage_plan_json": str(plan_json_p),
            "gap_fill_trinity_bundle_json": str(trinity_json_p),
            "design_sheet_dir": str(ds_dir),
            "design_sheet_json": str(ds_dir / "design_sheet.json"),
            "pipeline_tracker_json": str(tracker_json_p),
            "style_frames": (ds_res.get("style_frames") or {}).get("frames") or [],
            "design_sheet_qc": ds_qc,
            "nle_exports": nle_summary,
            "keyframes": keyframes_paths,
            "probe": final_probe,
            "loudness": loudness,
            "video_audio_drift_s": round(abs(float(final_probe.get("duration_s", exact_total_s)) - exact_total_s), 4),
            "audio_caption_sync_audit": audio_caption_sync_audit,
            "sticker_count": int(stk_pack.get("count", 0)),
            "sticker_engine": stk_pack.get("engine"),
            "caption_engine": "rgba_chromium_canvas" if ov_pack.get("available") else "none",
            "glass_regions_count": len(all_glass),
            "rejected_dead_takes": len(plan["source_scan"].get("rejected_takes") or []),
            "credits_spent": 0,
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for `footage_montage_director.py` (`scan`, `plan`, `render`, `stickers`)."""
    parser = argparse.ArgumentParser(
        description="CineFlow AI Studio v13.0.0 — Human-Editor Omni-Input & Raw-Footage Montage Director."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan & forensically score raw videos, photos, audio, and transcripts")
    p_scan.add_argument("--input-dir", default=None)
    p_scan.add_argument("--inputs", nargs="*", default=None)
    p_scan.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    p_scan.add_argument("--story-text", default="")
    p_scan.add_argument("--brief", default="")
    p_scan.add_argument("--transcript", default=None)
    p_scan.add_argument("--out", default=None)

    p_plan = sub.add_parser("plan", help="Compile full editorial concept, hook, A/B-roll EDL, stickers & Trinity gap bundle")
    p_plan.add_argument("--input-dir", default=None)
    p_plan.add_argument("--inputs", nargs="*", default=None)
    p_plan.add_argument("--profile", default="auto", choices=list(VALID_MONTAGE_PROFILES))
    p_plan.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    p_plan.add_argument("--target-duration", type=float, default=None)
    p_plan.add_argument("--story-text", default="")
    p_plan.add_argument("--brief", default="")
    p_plan.add_argument("--transcript", default=None)
    p_plan.add_argument("--theme", default="auto")
    p_plan.add_argument("--out", default=None)

    p_ren = sub.add_parser("render", help="Render complete mastered MP4 + SRT + Creative Trinity Gap Bundle")
    p_ren.add_argument("--input-dir", default=None)
    p_ren.add_argument("--inputs", nargs="*", default=None)
    p_ren.add_argument("--profile", default="auto", choices=list(VALID_MONTAGE_PROFILES))
    p_ren.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    p_ren.add_argument("--target-duration", type=float, default=None)
    p_ren.add_argument("--story-text", default="")
    p_ren.add_argument("--brief", default="")
    p_ren.add_argument("--transcript", default=None)
    p_ren.add_argument("--voiceover", default=None)
    p_ren.add_argument("--music", default=None)
    p_ren.add_argument("--no-auto-music", action="store_true")
    p_ren.add_argument("--theme", default="auto")
    p_ren.add_argument("--vfx-intensity", default="subtle", choices=["none", "subtle", "cinematic", "intense"])
    p_ren.add_argument("--export-nle", action="store_true")
    p_ren.add_argument("--keyframes", action="store_true")
    p_ren.add_argument("--out-dir", required=True)

    p_stk = sub.add_parser("stickers", help="Batch-render 32-bit RGBA vector stickers & social callout badges")
    p_stk.add_argument("--stickers-json", required=True, help="JSON string or path to sticker events list")
    p_stk.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    p_stk.add_argument("--out-dir", required=True)

    args = parser.parse_args(argv)
    if args.command == "scan":
        res = ingest_and_analyze_raw_materials(
            inputs=args.inputs, input_dir=args.input_dir, story_text=args.story_text,
            brief=args.brief, transcript_path=args.transcript, target_format=args.format,
        )
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
        print(txt)
        return 0
    if args.command == "plan":
        res = compile_omni_footage_montage_plan(
            inputs=args.inputs, input_dir=args.input_dir, profile=args.profile, target_format=args.format,
            target_duration_s=args.target_duration, story_text=args.story_text, brief=args.brief,
            transcript_path=args.transcript, video_theme=args.theme,
        )
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
        print(txt)
        return 0
    if args.command == "render":
        res = render_omni_footage_montage(
            out_dir=args.out_dir, inputs=args.inputs, input_dir=args.input_dir, profile=args.profile,
            target_format=args.format, target_duration_s=args.target_duration, story_text=args.story_text,
            brief=args.brief, transcript_path=args.transcript, voiceover_path=args.voiceover,
            music_path=args.music, auto_music=not bool(args.no_auto_music), video_theme=args.theme,
            vfx_intensity=args.vfx_intensity, export_nle=bool(args.export_nle), extract_keyframes=bool(args.keyframes),
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.command == "stickers":
        raw_arg = str(args.stickers_json).strip()
        cand_p = Path(raw_arg)
        ev_list = json.loads(cand_p.read_text(encoding="utf-8")) if cand_p.is_file() else json.loads(raw_arg)
        w, h = _resolve_format_dims(args.format)
        res = art_comp.render_rgba_stickers_batch(ev_list, args.out_dir, width=w, height=h, fonts_dir=_resolve_fonts_dir())
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
