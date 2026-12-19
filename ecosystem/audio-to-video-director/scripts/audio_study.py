#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R1 Deep Audio Study Engine (`audio_study.py`).

Pure Python 3.9+ standard library + FFmpeg/FFprobe DSP analysis:
- Pre-decode `ffprobe` validation (raises ValueError on missing/0-byte/corrupt/no-audio inputs)
- Bounded-memory 1s chunked PCM streaming (`48,000` samples/chunk) from FFmpeg
- Pure-stdlib radix-2 Cooley-Tukey FFT multirate sub-band decomposition:
    * `sub_chest_35_130_hz`: 24:1 decimation (2000 Hz, 256-pt FFT, bins 5..17)
    * `vocal_300_3400_hz`: 4:1 decimation (12000 Hz, 256-pt FFT, bins 6..73) + `vocal_modulation_index`
    * `perc_4000_10000_hz`: direct 48000 Hz (256-pt FFT, bins 21..53)
- Adaptive onset flux, BPM & beat grid vs `0-BPM Rubato` detection
- Structural segmentation, `silencedetect` speech islands, `centroid_proxy` & `turn_switch_density`
- EBU R128 loudness (`integrated_lufs`, `lra_lu`, `true_peak_dbtp`, `is_silent`)
- Optional `.srt`, `.lrc`, `.txt` transcript ingestion (BOM, CRLF, HTML, multi-timestamp LRC)
- Peak-preserving `timeline_series` downsampling (`<= 3000` points for `> 180s`)
"""

from __future__ import annotations

import argparse
import array
import bisect
import copy
import json
import math
import os
import re
import statistics
import subprocess
import sys
from collections import deque
from pathlib import Path
from typing import Any, Deque, Dict, Iterable, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SAMPLE_RATE = 48000
HOP_SAMPLES = 960  # 20 ms -> 50.0 Hz frame rate
HOP_S = 0.02
CHUNK_SAMPLES = 48000  # 1 second per PCM streaming chunk
CHUNK_BYTES = CHUNK_SAMPLES * 2  # s16le mono
FFT_SIZE = 256
HALF_FFT = FFT_SIZE // 2
MOD_FFT_SIZE = 128

SUPPORTED_AUDIO_EXTENSIONS = frozenset({".wav", ".mp3", ".m4a", ".flac", ".mp4"})

_HANN_256: Tuple[float, ...] = tuple(
    0.5 * (1.0 - math.cos((2.0 * math.pi * i) / (FFT_SIZE - 1))) for i in range(FFT_SIZE)
)
_HANN_256_POW_NORM: float = sum(w * w for w in _HANN_256) / float(FFT_SIZE)
_BITREV_256: Tuple[int, ...] = tuple(int(f"{i:08b}"[::-1], 2) for i in range(FFT_SIZE))
_FFT_STAGES_256: Tuple[Tuple[int, int, Tuple[Tuple[float, float], ...]], ...] = tuple(
    (
        size,
        size // 2,
        tuple(
            (math.cos(-2.0 * math.pi * j / size), math.sin(-2.0 * math.pi * j / size))
            for j in range(size // 2)
        ),
    )
    for size in (8, 16, 32, 64, 128, 256)
)

_HANN_128: Tuple[float, ...] = tuple(
    0.5 * (1.0 - math.cos((2.0 * math.pi * i) / (MOD_FFT_SIZE - 1))) for i in range(MOD_FFT_SIZE)
)
_BITREV_128: Tuple[int, ...] = tuple(int(f"{i:07b}"[::-1], 2) for i in range(MOD_FFT_SIZE))
_FFT_STAGES_128: Tuple[Tuple[int, int, Tuple[Tuple[float, float], ...]], ...] = tuple(
    (
        size,
        size // 2,
        tuple(
            (math.cos(-2.0 * math.pi * j / size), math.sin(-2.0 * math.pi * j / size))
            for j in range(size // 2)
        ),
    )
    for size in (2, 4, 8, 16, 32, 64, 128)
)

_SRT_TIME_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
)
_LRC_TIME_RE = re.compile(r"\[(\d{1,3}):(\d{2})(?:[.:](\d{1,3}))?\]")
_LRC_META_RE = re.compile(r"^\[(?:ti|ar|al|au|by|offset|re|ve|length|la):.*\]$", re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_ARABIC_WORD_RE = re.compile(r"[\u0621-\u064A\u0671-\u06D3]+")
_LATIN_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{2,}")

_AR_STOPWORDS = frozenset({
    "في", "من", "على", "إلى", "عن", "مع", "هذا", "هذه", "ذلك", "التي", "الذي",
    "كان", "كما", "بعد", "قبل", "بين", "عند", "كل", "أو", "ثم", "أن", "إن", "لا", "ما",
})
_EN_STOPWORDS = frozenset({
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were", "have",
    "has", "not", "but", "you", "your", "into", "about", "when", "then", "they", "their",
})


def _clamp(val: float, lo: float, hi: float) -> float:
    if not math.isfinite(val):
        return lo
    return max(lo, min(hi, float(val)))


def _clamp_db(val: float) -> float:
    if not math.isfinite(val):
        return -120.0
    return round(_clamp(val, -120.0, 0.0), 3)


def _energy_to_db(energy: float) -> float:
    return _clamp_db(10.0 * math.log10(max(1e-12, float(energy))))


def _fft_power_pair_256(x1: Sequence[float], x2: Sequence[float]) -> Tuple[List[float], List[float]]:
    """Compute single-sided power spectra for two real 256-sample windowed signals via one complex FFT."""
    re_buf = [x1[b] for b in _BITREV_256]
    im_buf = [x2[b] for b in _BITREV_256]

    for k in range(0, FFT_SIZE, 4):
        a0, a1, a2, a3 = re_buf[k], re_buf[k + 1], re_buf[k + 2], re_buf[k + 3]
        b0, b1, b2, b3 = im_buf[k], im_buf[k + 1], im_buf[k + 2], im_buf[k + 3]
        t0r, t1r = a0 + a1, a0 - a1
        t2r, t3r = a2 + a3, a2 - a3
        t0i, t1i = b0 + b1, b0 - b1
        t2i, t3i = b2 + b3, b2 - b3
        re_buf[k] = t0r + t2r
        re_buf[k + 1] = t1r + t3i
        re_buf[k + 2] = t0r - t2r
        re_buf[k + 3] = t1r - t3i
        im_buf[k] = t0i + t2i
        im_buf[k + 1] = t1i - t3r
        im_buf[k + 2] = t0i - t2i
        im_buf[k + 3] = t1i + t3r

    for size, half, twiddles in _FFT_STAGES_256:
        for k in range(0, FFT_SIZE, size):
            for j, (wr, wi) in enumerate(twiddles):
                idx1 = k + j
                idx2 = idx1 + half
                r2 = re_buf[idx2]
                i2 = im_buf[idx2]
                tr = wr * r2 - wi * i2
                ti = wr * i2 + wi * r2
                re_buf[idx2] = re_buf[idx1] - tr
                im_buf[idx2] = im_buf[idx1] - ti
                re_buf[idx1] += tr
                im_buf[idx1] += ti

    p1 = [0.0] * (HALF_FFT + 1)
    p2 = [0.0] * (HALF_FFT + 1)
    p1[0] = re_buf[0] * re_buf[0]
    p2[0] = im_buf[0] * im_buf[0]
    p1[HALF_FFT] = re_buf[HALF_FFT] * re_buf[HALF_FFT]
    p2[HALF_FFT] = im_buf[HALF_FFT] * im_buf[HALF_FFT]
    for k in range(1, HALF_FFT):
        rk, ik = re_buf[k], im_buf[k]
        rn, in_ = re_buf[FFT_SIZE - k], im_buf[FFT_SIZE - k]
        r1 = 0.5 * (rk + rn)
        i1 = 0.5 * (ik - in_)
        r2 = 0.5 * (ik + in_)
        i2 = -0.5 * (rk - rn)
        p1[k] = r1 * r1 + i1 * i1
        p2[k] = r2 * r2 + i2 * i2
    return p1, p2


def _fft_power_real_128(x: Sequence[float]) -> List[float]:
    """Compute single-sided power spectrum for a 128-sample real signal."""
    re_buf = [x[b] for b in _BITREV_128]
    im_buf = [0.0] * MOD_FFT_SIZE
    for size, half, twiddles in _FFT_STAGES_128:
        for k in range(0, MOD_FFT_SIZE, size):
            for j, (wr, wi) in enumerate(twiddles):
                idx1 = k + j
                idx2 = idx1 + half
                r2 = re_buf[idx2]
                i2 = im_buf[idx2]
                tr = wr * r2 - wi * i2
                ti = wr * i2 + wi * r2
                re_buf[idx2] = re_buf[idx1] - tr
                im_buf[idx2] = im_buf[idx1] - ti
                re_buf[idx1] += tr
                im_buf[idx1] += ti
    half = MOD_FFT_SIZE // 2
    return [re_buf[k] * re_buf[k] + im_buf[k] * im_buf[k] for k in range(half + 1)]


def probe_audio_file(audio_path: Union[str, Path]) -> Dict[str, Any]:
    """Validate input media via ffprobe BEFORE decoding; raise ValueError on missing/corrupt/silent-video inputs."""
    path = Path(audio_path).expanduser().resolve()
    if not path.exists() or not path.is_file():
        raise ValueError(f"Audio source does not exist: {path}")
    ext = path.suffix.lower()
    if ext not in SUPPORTED_AUDIO_EXTENSIONS:
        raise ValueError(
            f"Unsupported audio container '{ext}' for {path.name}. "
            f"Supported: {sorted(SUPPORTED_AUDIO_EXTENSIONS)}"
        )
    if path.stat().st_size <= 0:
        raise ValueError(f"Audio file is empty (0 bytes): {path}")

    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(path),
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
    except OSError as exc:
        raise ValueError(f"Unable to invoke ffprobe for {path}: {exc}") from exc

    if proc.returncode != 0 or not proc.stdout.strip():
        err_msg = (proc.stderr or "").strip() or "ffprobe failed"
        raise ValueError(f"Corrupt or unreadable media file '{path.name}': {err_msg}")

    try:
        probe_data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid ffprobe JSON output for '{path.name}': {exc}") from exc

    streams = probe_data.get("streams") or []
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    if not audio_streams:
        raise ValueError(
            f"Input '{path.name}' contains 0 audio streams (audio_streams == 0); "
            "cannot direct video from silent video/empty container."
        )

    a0 = audio_streams[0]
    fmt_info = probe_data.get("format") or {}
    dur_raw = fmt_info.get("duration") or a0.get("duration") or 0.0
    try:
        duration_s = float(dur_raw)
    except (TypeError, ValueError):
        duration_s = 0.0
    if not math.isfinite(duration_s) or duration_s <= 0.0:
        raise ValueError(f"Input '{path.name}' reports non-positive duration ({dur_raw!r}).")

    try:
        sr_hz = int(a0.get("sample_rate") or SAMPLE_RATE)
    except (TypeError, ValueError):
        sr_hz = SAMPLE_RATE
    try:
        channels = int(a0.get("channels") or 1)
    except (TypeError, ValueError):
        channels = 1

    return {
        "path": str(path),
        "format": ext.lstrip("."),
        "duration_s": round(duration_s, 4),
        "sample_rate_hz": sr_hz,
        "channels": channels,
        "codec": str(a0.get("codec_name") or "unknown"),
    }


def measure_ebur128_ffmpeg(audio_path: Union[str, Path]) -> Dict[str, Any]:
    """Measure Integrated LUFS, LRA, and True Peak dBTP via FFmpeg `ebur128=peak=true`."""
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(audio_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
        check=False,
    )
    stderr_txt = proc.stderr or ""
    tail = stderr_txt[stderr_txt.rfind("Summary:") :] if "Summary:" in stderr_txt else stderr_txt
    m_i = re.search(r"I:\s*([-+]?\d+(?:\.\d+)?)\s*LUFS", tail)
    m_lra = re.search(r"LRA:\s*([-+]?\d+(?:\.\d+)?)\s*LU", tail)
    m_tp = re.search(r"True peak:[\s\S]*?Peak:\s*([-+]?\d+(?:\.\d+)?)\s*dBFS", tail)
    integrated = _clamp_db(float(m_i.group(1))) if m_i else -120.0
    lra = round(_clamp(float(m_lra.group(1)) if m_lra else 0.0, 0.0, 60.0), 3)
    tp = round(max(-120.0, min(24.0, float(m_tp.group(1)))), 3) if m_tp else -120.0
    return {
        "integrated_lufs": integrated,
        "lra_lu": lra,
        "true_peak_dbtp": tp,
        "is_silent": integrated <= -65.0,
    }


def detect_silences_ffmpeg(
    audio_path: Union[str, Path],
    *,
    duration_s: float,
    threshold_db: float = -32.0,
    min_silence_s: float = 0.35,
) -> List[Dict[str, float]]:
    """Run FFmpeg `silencedetect` and return sorted `{start_s, end_s, duration_s}` intervals."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(audio_path),
        "-vn",
        "-sn",
        "-dn",
        "-af",
        f"silencedetect=noise={threshold_db:.1f}dB:d={min_silence_s:.2f}",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
        check=False,
    )
    silences: List[Dict[str, float]] = []
    cur_start: Optional[float] = None
    for line in (proc.stderr or "").splitlines():
        m_start = re.search(r"silence_start:\s*([-+]?\d+(?:\.\d+)?)", line)
        if m_start:
            cur_start = max(0.0, float(m_start.group(1)))
            continue
        m_end = re.search(r"silence_end:\s*([-+]?\d+(?:\.\d+)?)", line)
        if m_end:
            end_t = min(float(duration_s), float(m_end.group(1)))
            st_t = cur_start if cur_start is not None else max(0.0, end_t - min_silence_s)
            if end_t > st_t:
                silences.append({
                    "start_s": round(st_t, 4),
                    "end_s": round(end_t, 4),
                    "duration_s": round(end_t - st_t, 4),
                })
            cur_start = None
    if cur_start is not None and duration_s > cur_start:
        silences.append({
            "start_s": round(cur_start, 4),
            "end_s": round(float(duration_s), 4),
            "duration_s": round(float(duration_s) - cur_start, 4),
        })
    return silences


def _parse_srt_time(h: str, m: str, s: str, ms: str) -> float:
    ms_pad = ms.ljust(3, "0")[:3]
    return int(h) * 3600.0 + int(m) * 60.0 + int(s) + int(ms_pad) / 1000.0


def _parse_lrc_time(m: str, s: str, frac: Optional[str]) -> float:
    mins = int(m)
    secs = int(s)
    if not frac:
        ms_val = 0.0
    elif len(frac) == 1:
        ms_val = int(frac) * 0.1
    elif len(frac) == 2:
        ms_val = int(frac) * 0.01
    else:
        ms_val = int(frac[:3]) * 0.001
    return mins * 60.0 + secs + ms_val


def _clean_transcript_text(raw: str) -> str:
    no_bom = str(raw or "").lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    no_html = _HTML_TAG_RE.sub("", no_bom)
    return no_html


def parse_transcript_file(
    transcript_path: Optional[Union[str, Path]],
    *,
    duration_s: float = 0.0,
    speech_islands: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Ingest optional `.srt`, `.lrc`, or `.txt` transcript with BOM/CRLF/HTML/multi-timestamp LRC support."""
    if not transcript_path:
        return {"source_type": "none", "cues": [], "keywords": [], "full_text": ""}

    p = Path(transcript_path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        raise ValueError(f"Transcript file does not exist: {p}")

    ext = p.suffix.lower().lstrip(".")
    if ext not in ("srt", "lrc", "txt"):
        raise ValueError(f"Unsupported transcript extension '.{ext}'; expected .srt, .lrc, or .txt")

    cleaned = _clean_transcript_text(p.read_text(encoding="utf-8", errors="replace"))
    cues: List[Dict[str, Any]] = []

    if ext == "srt":
        blocks = re.split(r"\n\s*\n+", cleaned.strip())
        for blk in blocks:
            lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
            if not lines:
                continue
            time_idx = -1
            m_time: Optional[re.Match[str]] = None
            for idx_ln, ln in enumerate(lines[:3]):
                cand_m = _SRT_TIME_RE.search(ln)
                if cand_m:
                    time_idx = idx_ln
                    m_time = cand_m
                    break
            if m_time is None:
                continue
            st_s = _parse_srt_time(m_time.group(1), m_time.group(2), m_time.group(3), m_time.group(4))
            en_s = _parse_srt_time(m_time.group(5), m_time.group(6), m_time.group(7), m_time.group(8))
            txt = " ".join(lines[time_idx + 1 :]).strip()
            txt = re.sub(r"\s{2,}", " ", txt)
            if txt and en_s > st_s:
                cues.append({
                    "index": len(cues) + 1,
                    "start_s": round(st_s, 3),
                    "end_s": round(en_s, 3),
                    "text": txt,
                })
    elif ext == "lrc":
        raw_lrc: List[Tuple[float, str]] = []
        for raw_ln in cleaned.splitlines():
            ln = raw_ln.strip()
            if not ln or _LRC_META_RE.match(ln):
                continue
            matches = list(_LRC_TIME_RE.finditer(ln))
            if not matches:
                continue
            lyric_txt = _LRC_TIME_RE.sub("", ln).strip()
            if not lyric_txt:
                continue
            for tm in matches:
                ts = _parse_lrc_time(tm.group(1), tm.group(2), tm.group(3))
                raw_lrc.append((ts, lyric_txt))
        raw_lrc.sort(key=lambda item: item[0])
        for idx_c, (st_s, txt) in enumerate(raw_lrc):
            if idx_c + 1 < len(raw_lrc):
                nxt_s = raw_lrc[idx_c + 1][0]
                en_s = max(st_s + 0.35, min(nxt_s, st_s + 4.0))
            else:
                cap_end = duration_s if duration_s > st_s else st_s + 4.0
                en_s = max(st_s + 0.35, min(cap_end, st_s + 4.0))
            cues.append({
                "index": idx_c + 1,
                "start_s": round(st_s, 3),
                "end_s": round(en_s, 3),
                "text": txt,
            })
    else:
        lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
        islands = [isl for isl in (speech_islands or []) if float(isl.get("duration_s", 0.0)) > 0.0]
        if lines:
            if islands:
                total_isl_dur = sum(float(isl["duration_s"]) for isl in islands)
                max_end = float(duration_s) if duration_s > 0.0 else float(islands[-1]["end_s"])
                if len(lines) * 0.8 > total_isl_dur:
                    span_start = float(islands[0]["start_s"])
                    span_end = min(max_end, float(islands[-1]["end_s"]))
                    if span_end <= span_start:
                        span_start = 0.0
                        span_end = max(0.5, max_end)
                    step = (span_end - span_start) / float(len(lines))
                    for idx_l, ln in enumerate(lines):
                        st_s = span_start + idx_l * step
                        en_s = span_end if idx_l == len(lines) - 1 else (span_start + (idx_l + 1) * step)
                        cues.append({
                            "index": idx_l + 1,
                            "start_s": round(st_s, 3),
                            "end_s": round(max(st_s + 0.05, en_s), 3),
                            "text": ln,
                        })
                else:
                    total_chars = sum(max(1, len(ln)) for ln in lines)
                    isl_cursor = 0
                    cur_isl_end = min(max_end, float(islands[0]["end_s"]))
                    t_pos = float(islands[0]["start_s"])
                    for idx_l, ln in enumerate(lines):
                        share = (max(1, len(ln)) / max(1, total_chars)) * total_isl_dur
                        remaining_lines = len(lines) - idx_l - 1
                        st_s = t_pos
                        raw_end = st_s + max(0.8, share)
                        cap_end = min(cur_isl_end, max_end - remaining_lines * 0.1)
                        en_s = max(st_s + 0.05, min(cap_end, raw_end))
                        if idx_l == len(lines) - 1:
                            en_s = max(st_s + 0.05, min(max_end, float(islands[-1]["end_s"])))
                        cues.append({
                            "index": idx_l + 1,
                            "start_s": round(st_s, 3),
                            "end_s": round(en_s, 3),
                            "text": ln,
                        })
                        t_pos = en_s
                        while isl_cursor + 1 < len(islands) and t_pos >= cur_isl_end - 0.05:
                            isl_cursor += 1
                            cur_isl_end = min(max_end, float(islands[isl_cursor]["end_s"]))
                            t_pos = max(t_pos, float(islands[isl_cursor]["start_s"]))
            else:
                dur_use = float(duration_s) if duration_s > 0.0 else (len(lines) * 1.5)
                step = dur_use / len(lines)
                for idx_l, ln in enumerate(lines):
                    st_s = idx_l * step
                    en_s = (idx_l + 1) * step
                    cues.append({
                        "index": idx_l + 1,
                        "start_s": round(st_s, 3),
                        "end_s": round(en_s, 3),
                        "text": ln,
                    })

    full_text = " ".join(c["text"] for c in cues).strip()
    keywords = _extract_keywords(full_text)
    return {
        "source_type": ext,
        "cues": cues,
        "keywords": keywords,
        "full_text": full_text,
    }


def _extract_keywords(text: str, limit: int = 16) -> List[str]:
    if not text:
        return []
    freq: Dict[str, int] = {}
    for w in _ARABIC_WORD_RE.findall(text):
        if len(w) >= 3 and w not in _AR_STOPWORDS:
            freq[w] = freq.get(w, 0) + 1
    for w in _LATIN_WORD_RE.findall(text.lower()):
        if w not in _EN_STOPWORDS:
            freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:limit]]


class _StreamingAudioAccumulator:
    """Incrementally processes 48 kHz mono samples in 20 ms (`960`-sample) frames with bounded memory."""

    def __init__(self, sample_rate: int = SAMPLE_RATE) -> None:
        if sample_rate != SAMPLE_RATE:
            raise ValueError(f"Expected {SAMPLE_RATE} Hz mono PCM, got {sample_rate} Hz.")
        self.sample_rate = sample_rate
        self.total_samples = 0
        self.max_abs = 0.0

        self._tail: List[float] = []
        self._sub_ring: Deque[float] = deque([0.0] * FFT_SIZE, maxlen=FFT_SIZE)
        self._voc_ring: Deque[float] = deque([0.0] * FFT_SIZE, maxlen=FFT_SIZE)

        self.e_sub: List[float] = []
        self.e_voc: List[float] = []
        self.e_perc: List[float] = []
        self.full_e: List[float] = []
        self.full_rms_db: List[float] = []
        self.vocal_centroid_hz: List[float] = []
        self.flatness_mid: List[float] = []

        self.flux_all: List[float] = []
        self.flux_sub: List[float] = []
        self.flux_perc: List[float] = []

        self._prev_sub_mag: Optional[List[float]] = None
        self._prev_voc_mag: Optional[List[float]] = None
        self._prev_perc_mag: Optional[List[float]] = None

    def feed(self, samples: Sequence[float]) -> None:
        """Consume a chunk of normalized mono float samples in [-1.0, 1.0]."""
        if not samples:
            return
        self.total_samples += len(samples)
        if self._tail:
            buf = self._tail + list(samples)
            self._tail = []
        else:
            buf = samples

        n_buf = len(buf)
        pos = 0
        while pos + HOP_SAMPLES <= n_buf:
            frame = buf[pos : pos + HOP_SAMPLES]
            self._process_frame(frame)
            pos += HOP_SAMPLES

        if pos < n_buf:
            self._tail = list(buf[pos:])

    def finish(self) -> None:
        """Flush trailing partial frame safely so short clips (<20ms) still yield at least 1 frame."""
        if self._tail and (len(self._tail) >= 240 or not self.full_e):
            padded = self._tail + [0.0] * (HOP_SAMPLES - len(self._tail))
            self._process_frame(padded)
        self._tail = []

    def _process_frame(self, frame: Sequence[float]) -> None:
        sq_sum = 0.0
        f_peak = 0.0
        for s in frame:
            ab = -s if s < 0.0 else s
            if ab > f_peak:
                f_peak = ab
            sq_sum += s * s
        if f_peak > self.max_abs:
            self.max_abs = f_peak

        frame_e = sq_sum / float(HOP_SAMPLES)
        self.full_e.append(frame_e)
        self.full_rms_db.append(_energy_to_db(frame_e))

        # Boxcar decimation 24:1 (40 samples) and 4:1 (240 samples)
        for i in range(0, HOP_SAMPLES, 24):
            self._sub_ring.append(sum(frame[i : i + 24]) / 24.0)
        for i in range(0, HOP_SAMPLES, 4):
            self._voc_ring.append(sum(frame[i : i + 4]) / 4.0)

        if f_peak < 1e-6 and (not self.e_sub or self.e_sub[-1] < 1e-11):
            self.e_sub.append(0.0)
            self.e_voc.append(0.0)
            self.e_perc.append(0.0)
            self.vocal_centroid_hz.append(1850.0)
            self.flatness_mid.append(0.0)
            self.flux_all.append(0.0)
            self.flux_sub.append(0.0)
            self.flux_perc.append(0.0)
            self._prev_sub_mag = None
            self._prev_voc_mag = None
            self._prev_perc_mag = None
            return

        sub_w = [s * w for s, w in zip(self._sub_ring, _HANN_256)]
        voc_w = [s * w for s, w in zip(self._voc_ring, _HANN_256)]
        p_sub, p_voc = _fft_power_pair_256(sub_w, voc_w)

        perc_w1 = [frame[i] * _HANN_256[i] for i in range(FFT_SIZE)]
        perc_w2 = [frame[480 + i] * _HANN_256[i] for i in range(FFT_SIZE)]
        p_p1, p_p2 = _fft_power_pair_256(perc_w1, perc_w2)

        scale = 2.0 / (FFT_SIZE * FFT_SIZE * _HANN_256_POW_NORM)

        # Sub-band: bins 5..17 (39..133 Hz at 2000 Hz)
        sub_bins = p_sub[5:18]
        e_sub = sum(sub_bins) * scale

        # Vocal band: bins 6..73 (281..3422 Hz at 12000 Hz)
        voc_bins = p_voc[6:74]
        e_voc_raw = sum(voc_bins)
        e_voc = e_voc_raw * scale

        # Perc band: bins 21..53 (3937..9937 Hz at 48000 Hz) averaged across two sub-windows
        perc_bins = [0.5 * (p_p1[k] + p_p2[k]) for k in range(21, 54)]
        e_perc = sum(perc_bins) * scale

        self.e_sub.append(e_sub)
        self.e_voc.append(e_voc)
        self.e_perc.append(e_perc)

        if e_voc_raw > 1e-12:
            weighted_hz = sum((6 + idx) * 46.875 * val for idx, val in enumerate(voc_bins))
            self.vocal_centroid_hz.append(weighted_hz / e_voc_raw)
            arith_m = e_voc_raw / float(len(voc_bins))
            log_sum = sum(math.log(max(1e-18, val)) for val in voc_bins)
            geom_m = math.exp(log_sum / float(len(voc_bins)))
            self.flatness_mid.append(_clamp(geom_m / max(1e-18, arith_m), 0.0, 1.0))
        else:
            self.vocal_centroid_hz.append(1850.0)
            self.flatness_mid.append(0.0)

        sub_mag = [math.sqrt(v * scale) for v in sub_bins]
        voc_mag = [math.sqrt(v * scale) for v in voc_bins]
        perc_mag = [math.sqrt(v * scale) for v in perc_bins]

        if self._prev_sub_mag is None:
            f_sub = sum(sub_mag)
            f_voc = sum(voc_mag)
            f_perc = sum(perc_mag)
        else:
            f_sub = sum(max(0.0, a - b) for a, b in zip(sub_mag, self._prev_sub_mag))
            f_voc = sum(max(0.0, a - b) for a, b in zip(voc_mag, self._prev_voc_mag or []))
            f_perc = sum(max(0.0, a - b) for a, b in zip(perc_mag, self._prev_perc_mag or []))

        self._prev_sub_mag = sub_mag
        self._prev_voc_mag = voc_mag
        self._prev_perc_mag = perc_mag

        self.flux_sub.append(f_sub)
        self.flux_perc.append(f_perc)
        self.flux_all.append(f_sub + f_voc + f_perc)


def _compute_vocal_modulation_index(
    e_voc: Sequence[float],
    flatness_mid: Sequence[float],
) -> Tuple[float, float]:
    """Compute 4-12 Hz syllabic AM modulation index and active mid-band spectral flatness."""
    n_frames = len(e_voc)
    if n_frames == 0:
        return 0.0, 0.0

    voc_rms = [math.sqrt(max(0.0, e)) for e in e_voc]
    active_flat = [f for e, f in zip(e_voc, flatness_mid) if e > 1e-8]
    mean_flat = (sum(active_flat) / len(active_flat)) if active_flat else 0.0

    win_len = 100
    hop_win = 25
    am_ratios: List[float] = []

    starts = list(range(0, max(1, n_frames - win_len + 1), hop_win))
    for st in starts:
        seg = voc_rms[st : st + win_len]
        seg_mean = sum(seg) / float(len(seg))
        if seg_mean < 1e-4:
            continue
        dc_rem = [v - seg_mean for v in seg]
        if len(dc_rem) < MOD_FFT_SIZE:
            dc_rem = dc_rem + [0.0] * (MOD_FFT_SIZE - len(dc_rem))
        windowed = [dc_rem[i] * _HANN_128[i] for i in range(MOD_FFT_SIZE)]
        pwr = _fft_power_real_128(windowed)
        # 50 Hz / 128 = 0.390625 Hz/bin -> bins 10..31 = 3.91..12.11 Hz
        syllable_e = sum(pwr[10:32])
        total_ac = sum(pwr[1:64])
        if total_ac > 1e-10:
            seg_var = sum(x * x for x in dc_rem) / float(len(dc_rem))
            cv = math.sqrt(seg_var) / max(1e-6, seg_mean)
            depth_gate = _clamp(cv / 0.18, 0.0, 1.0)
            am_ratios.append((syllable_e / total_ac) * depth_gate)

    mean_am = (sum(am_ratios) / len(am_ratios)) if am_ratios else 0.0
    mod_idx = _clamp(0.85 * mean_am + 0.15 * min(1.0, mean_flat * 2.0), 0.0, 1.0)
    return round(mod_idx, 4), round(_clamp(mean_flat, 0.0, 1.0), 4)


def _pick_onsets(
    flux: Sequence[float],
    *,
    min_inter_onset_s: float = 0.12,
    std_mult: float = 1.35,
    noise_floor: float = 1e-3,
) -> List[float]:
    n = len(flux)
    if n < 3:
        return []
    half_win = 10  # 0.4s total window at 50 Hz
    min_gap_frames = max(1, int(round(min_inter_onset_s / HOP_S)))
    onsets: List[float] = []
    last_idx = -min_gap_frames

    for i in range(1, n - 1):
        val = flux[i]
        if val <= noise_floor or val < flux[i - 1] or val < flux[i + 1]:
            continue
        lo = max(0, i - half_win)
        hi = min(n, i + half_win + 1)
        win = flux[lo:hi]
        loc_mean = sum(win) / float(len(win))
        var = sum((x - loc_mean) ** 2 for x in win) / float(len(win))
        loc_std = math.sqrt(var)
        thresh = max(noise_floor, loc_mean + std_mult * loc_std)
        if val >= thresh and (i - last_idx) >= min_gap_frames:
            onsets.append(round(i * HOP_S, 3))
            last_idx = i
    return onsets


def _normalized_ac_curve(series: Sequence[float], min_lag: int = 16, max_lag: int = 62) -> Dict[int, float]:
    n = len(series)
    if n <= min_lag + 4:
        return {}
    mean_v = sum(series) / float(n)
    centered = [x - mean_v for x in series]
    ac_map: Dict[int, float] = {}
    upper = min(max_lag, n - 2)
    for lag in range(min_lag, upper + 1):
        m = n - lag
        dot = 0.0
        n1 = 0.0
        n2 = 0.0
        for i in range(m):
            a = centered[i]
            b = centered[i + lag]
            dot += a * b
            n1 += a * a
            n2 += b * b
        denom = math.sqrt(n1 * n2)
        ac_map[lag] = (dot / denom) if denom > 1e-12 else 0.0
    return ac_map


def _estimate_rhythm_and_beats(
    acc: _StreamingAudioAccumulator,
    *,
    duration_s: float,
    silence_ratio: float,
    perc_ratio: float,
    mod_idx: float,
    is_silent: bool,
) -> Tuple[Dict[str, Any], float]:
    # Sub-band peak regularity (35-130 Hz alone)
    sub_mean_e = (sum(acc.e_sub) / max(1, len(acc.e_sub))) if acc.e_sub else 0.0
    if sub_mean_e > 1e-7 and len(acc.flux_sub) >= 40:
        sub_ac = _normalized_ac_curve(acc.flux_sub, 16, 62)
        if sub_ac:
            sub_peak = max(sub_ac.values())
            sub_med = statistics.median(sub_ac.values())
            sub_regularity = round(_clamp((sub_peak - sub_med) / max(0.35, 1.0 - sub_med), 0.0, 1.0), 4)
        else:
            sub_regularity = 0.0
    else:
        sub_regularity = 0.0

    onset_times = _pick_onsets(acc.flux_all)
    sub_onsets = _pick_onsets(acc.flux_sub, noise_floor=5e-4)
    perc_onsets = _pick_onsets(acc.flux_perc, noise_floor=5e-4)
    onset_density = round(len(onset_times) / max(0.1, duration_s), 3)

    # Weight rhythmic sub+perc drivers above mid-band vocal syllable flux
    has_rhythmic_driver = (sub_regularity >= 0.25) or (perc_ratio >= 0.015)
    if (sub_mean_e > 1e-7) or (perc_ratio >= 0.015):
        env = [0.25 * a + 2.0 * s + 2.0 * p for a, s, p in zip(acc.flux_all, acc.flux_sub, acc.flux_perc)]
    else:
        env = list(acc.flux_all)
    ac_map = _normalized_ac_curve(env, 16, 62)

    sub_iois = [sub_onsets[i] - sub_onsets[i - 1] for i in range(1, len(sub_onsets))]
    sub_ioi_cv = (
        statistics.pstdev(sub_iois) / max(1e-6, sum(sub_iois) / len(sub_iois))
        if len(sub_iois) >= 2
        else 1.0
    )

    tempo_conf = 0.0
    raw_bpm = 0.0
    best_lag = 25
    peak_ac = 0.0

    if ac_map and duration_s >= 1.5 and not is_silent and has_rhythmic_driver:
        # Octave-checked peak selection: prefer fundamental tempo in [68..165 BPM] (lags 18..44)
        best_lag = max(ac_map.keys(), key=lambda lg: ac_map[lg])
        peak_ac = ac_map[best_lag]
        half_lag = round(best_lag / 2.0)
        if half_lag in ac_map and ac_map[half_lag] >= 0.78 * peak_ac:
            best_lag = half_lag
            peak_ac = ac_map[half_lag]
        # Also check 1/3 subharmonic if triple-lag was chosen
        third_lag = round(best_lag / 3.0)
        if third_lag in ac_map and ac_map[third_lag] >= 0.78 * peak_ac:
            best_lag = third_lag
            peak_ac = ac_map[third_lag]

        med_ac = statistics.median(ac_map.values())
        tempo_conf = round(_clamp((peak_ac - med_ac) / max(0.35, 1.0 - med_ac), 0.0, 1.0), 4)

        # Parabolic refinement around best_lag
        if (best_lag - 1) in ac_map and (best_lag + 1) in ac_map:
            y_l = ac_map[best_lag - 1]
            y_c = ac_map[best_lag]
            y_r = ac_map[best_lag + 1]
            denom = y_l - 2.0 * y_c + y_r
            if abs(denom) > 1e-9:
                delta = _clamp(0.5 * (y_l - y_r) / denom, -0.5, 0.5)
                refined_lag = best_lag + delta
            else:
                refined_lag = float(best_lag)
        else:
            refined_lag = float(best_lag)
        raw_bpm = round(3000.0 / max(12.0, refined_lag), 1)

    # Free-tempo vocal vibrato/melisma guard: zero percussion + weak sub + non-isochronous sweep
    is_non_isochronous_melisma = (
        perc_ratio < 0.02
        and (sum(acc.e_sub) / max(1, sum(acc.e_sub) + sum(acc.e_voc) + sum(acc.e_perc))) < 0.12
        and (peak_ac < 0.68 or sub_ioi_cv > 0.30)
    )

    is_rubato = bool(
        duration_s < 1.5
        or is_silent
        or not has_rhythmic_driver
        or is_non_isochronous_melisma
        or tempo_conf < 0.22
        or (silence_ratio > 0.22 and perc_ratio < 0.14 and sub_regularity < 0.30)
    )

    if is_rubato:
        return (
            {
                "bpm": 0.0,
                "is_rubato": True,
                "tempo_confidence": tempo_conf,
                "time_signature": "rubato",
                "onset_density_per_sec": onset_density,
                "beats_s": [],
                "downbeats_s": [],
                "drops_s": [],
                "onset_times_s": onset_times,
                "sub_onset_times_s": sub_onsets,
                "perc_onset_times_s": perc_onsets,
            },
            sub_regularity,
        )

    period_s = 60.0 / max(40.0, raw_bpm)
    period_frames = max(1, int(round(period_s / HOP_S)))
    best_phase = 0
    best_phase_score = -1.0
    for ph in range(period_frames):
        score = sum(env[idx] for idx in range(ph, len(env), period_frames))
        if score > best_phase_score:
            best_phase_score = score
            best_phase = ph

    phase_s = best_phase * HOP_S
    beats_s: List[float] = []
    t_b = phase_s
    while t_b <= duration_s + 1e-6:
        beats_s.append(round(t_b, 3))
        t_b += period_s

    # Check 3/4 vs 4/4 via beat-level energy autocorrelation at lag 3*period vs 4*period
    time_signature = "4/4"
    if len(beats_s) >= 8:
        beat_e = [
            env[min(len(env) - 1, max(0, int(round(bt / HOP_S))))]
            for bt in beats_s
        ]
        ac3 = sum(beat_e[i] * beat_e[i + 3] for i in range(len(beat_e) - 3)) / max(1, len(beat_e) - 3)
        ac4 = sum(beat_e[i] * beat_e[i + 4] for i in range(len(beat_e) - 4)) / max(1, len(beat_e) - 4)
        if ac4 > 1e-9 and ac3 > ac4 * 1.15:
            time_signature = "3/4"

    bpb = 3 if time_signature == "3/4" else 4
    downbeats_s = [beats_s[i] for i in range(0, len(beats_s), bpb)]

    # Detect drops as sudden 2s RMS surges (> +4.5 dB over preceding 2s)
    drops_s: List[float] = []
    if len(acc.full_e) >= 200:
        win_f = 100
        for i in range(win_f, len(acc.full_e) - win_f, 50):
            prev_e = sum(acc.full_e[i - win_f : i]) / win_f
            next_e = sum(acc.full_e[i : i + win_f]) / win_f
            if next_e > 1e-7 and (10.0 * math.log10(next_e / max(1e-12, prev_e))) >= 4.5:
                t_cand = round(i * HOP_S, 3)
                if not drops_s or (t_cand - drops_s[-1]) >= 6.0:
                    drops_s.append(t_cand)

    return (
        {
            "bpm": raw_bpm,
            "is_rubato": False,
            "tempo_confidence": tempo_conf,
            "time_signature": time_signature,
            "onset_density_per_sec": onset_density,
            "beats_s": beats_s,
            "downbeats_s": downbeats_s,
            "drops_s": drops_s,
            "onset_times_s": onset_times,
            "sub_onset_times_s": sub_onsets,
            "perc_onset_times_s": perc_onsets,
        },
        sub_regularity,
    )


def _detect_silences_from_rms(
    full_rms_db: Sequence[float],
    *,
    duration_s: float,
    threshold_db: float = -32.0,
    min_silence_s: float = 0.35,
) -> List[Dict[str, float]]:
    min_frames = max(1, int(round(min_silence_s / HOP_S)))
    silences: List[Dict[str, float]] = []
    start_idx: Optional[int] = None
    n = len(full_rms_db)
    for i, db in enumerate(full_rms_db):
        if db <= threshold_db:
            if start_idx is None:
                start_idx = i
        else:
            if start_idx is not None:
                if (i - start_idx) >= min_frames:
                    st = round(start_idx * HOP_S, 4)
                    en = round(min(duration_s, i * HOP_S), 4)
                    if en > st:
                        silences.append({"start_s": st, "end_s": en, "duration_s": round(en - st, 4)})
                start_idx = None
    if start_idx is not None and (n - start_idx) >= min_frames:
        st = round(start_idx * HOP_S, 4)
        en = round(duration_s, 4)
        if en > st:
            silences.append({"start_s": st, "end_s": en, "duration_s": round(en - st, 4)})
    return silences


def _analyze_speech_islands(
    acc: _StreamingAudioAccumulator,
    silences: Sequence[Dict[str, float]],
    *,
    duration_s: float,
    threshold_db: float = -32.0,
) -> Dict[str, Any]:
    # Merge silences from FFmpeg + any >=0.20s micro-pauses in RMS for turn-switch granularity
    rms_micro = _detect_silences_from_rms(
        acc.full_rms_db,
        duration_s=duration_s,
        threshold_db=threshold_db,
        min_silence_s=0.20,
    )
    all_sil_spans: List[Tuple[float, float]] = []
    for s in list(silences) + list(rms_micro):
        st = max(0.0, float(s["start_s"]))
        en = min(duration_s, float(s["end_s"]))
        if en > st:
            all_sil_spans.append((st, en))
    all_sil_spans.sort()

    merged_sil: List[Tuple[float, float]] = []
    for st, en in all_sil_spans:
        if merged_sil and st <= merged_sil[-1][1] + 0.02:
            merged_sil[-1] = (merged_sil[-1][0], max(merged_sil[-1][1], en))
        else:
            merged_sil.append((st, en))

    islands_raw: List[Tuple[float, float]] = []
    cursor = 0.0
    for st, en in merged_sil:
        if st - cursor >= 0.15:
            islands_raw.append((cursor, st))
        cursor = max(cursor, en)
    if duration_s - cursor >= 0.15:
        islands_raw.append((cursor, duration_s))

    speech_islands: List[Dict[str, Any]] = []
    n_frames = len(acc.full_e)
    for st, en in islands_raw:
        i0 = max(0, min(n_frames - 1, int(round(st / HOP_S)))) if n_frames else 0
        i1 = max(i0 + 1, min(n_frames, int(round(en / HOP_S)))) if n_frames else 0
        if i1 > i0 and n_frames > 0:
            mean_e = sum(acc.full_e[i0:i1]) / float(i1 - i0)
            es = sum(acc.e_sub[i0:i1])
            ev = sum(acc.e_voc[i0:i1])
            ep = sum(acc.e_perc[i0:i1])
            if ev > 1e-12:
                voc_hz = sum(
                    acc.vocal_centroid_hz[k] * acc.e_voc[k] for k in range(i0, i1)
                ) / ev
            else:
                voc_hz = 1850.0
            c_hz = (82.5 * es + voc_hz * ev + 7000.0 * ep) / max(1e-12, es + ev + ep)
            c_norm = _clamp((c_hz - 82.5) / (7000.0 - 82.5), 0.0, 1.0)
            rms_db = _energy_to_db(mean_e)
        else:
            c_norm = 0.25
            rms_db = -120.0
        speech_islands.append({
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(en - st, 3),
            "mean_rms_db": rms_db,
            "centroid_proxy": round(c_norm, 4),
        })

    # Turn-switch density across consecutive islands separated by >=0.20s pause
    turn_switches = 0
    for idx in range(1, len(speech_islands)):
        prev = speech_islands[idx - 1]
        curr = speech_islands[idx]
        gap = curr["start_s"] - prev["end_s"]
        if gap >= 0.20:
            delta_c = abs(curr["centroid_proxy"] - prev["centroid_proxy"])
            delta_db = abs(curr["mean_rms_db"] - prev["mean_rms_db"])
            if delta_c >= 0.18 or delta_db >= 4.5:
                turn_switches += 1

    total_sil_s = sum(float(s["duration_s"]) for s in silences)
    if not silences and merged_sil:
        total_sil_s = sum(en - st for st, en in merged_sil)
    silence_ratio = round(_clamp(total_sil_s / max(0.1, duration_s), 0.0, 1.0), 4)
    speech_ratio = round(_clamp(1.0 - silence_ratio, 0.0, 1.0), 4)
    mean_island_s = (
        round(sum(isl["duration_s"] for isl in speech_islands) / len(speech_islands), 3)
        if speech_islands
        else 0.0
    )
    turn_switch_density = round(turn_switches / max(1.0, duration_s), 4)

    return {
        "silences": list(silences),
        "speech_islands": speech_islands,
        "speech_ratio": speech_ratio,
        "silence_ratio": silence_ratio,
        "mean_island_s": mean_island_s,
        "turn_switch_density": turn_switch_density,
    }


def _segment_sections(
    acc: _StreamingAudioAccumulator,
    *,
    duration_s: float,
    is_silent: bool,
) -> List[Dict[str, Any]]:
    if duration_s < 1.5 or is_silent or len(acc.full_rms_db) < 75:
        mean_e = (sum(acc.full_e) / max(1, len(acc.full_e))) if acc.full_e else 0.0
        return [{
            "label": "Intro",
            "start_s": 0.0,
            "end_s": round(duration_s, 3),
            "duration_s": round(duration_s, 3),
            "mean_rms_db": _energy_to_db(mean_e),
            "energy_level": 1 if is_silent else 4,
            "dominant_band": "vocal_300_3400_hz",
        }]

    # 2.0s sliding window (100 frames), 0.5s hop (25 frames)
    win_f = 100
    hop_f = 25
    win_rms: List[float] = []
    win_starts: List[float] = []
    n = len(acc.full_e)
    for st in range(0, max(1, n - win_f + 1), hop_f):
        sl = acc.full_e[st : min(n, st + win_f)]
        win_rms.append(_energy_to_db(sum(sl) / max(1, len(sl))))
        win_starts.append(st * HOP_S)

    if len(win_rms) < 3:
        mean_e = sum(acc.full_e) / max(1, n)
        return [{
            "label": "Intro",
            "start_s": 0.0,
            "end_s": round(duration_s, 3),
            "duration_s": round(duration_s, 3),
            "mean_rms_db": _energy_to_db(mean_e),
            "energy_level": 5,
            "dominant_band": "vocal_300_3400_hz",
        }]

    sorted_db = sorted(win_rms)
    p20 = sorted_db[max(0, int(0.20 * (len(sorted_db) - 1)))]
    p60 = sorted_db[max(0, int(0.60 * (len(sorted_db) - 1)))]
    p80 = sorted_db[max(0, int(0.80 * (len(sorted_db) - 1)))]

    # Pick boundary indices where energy novelty exceeds 3.0 dB, min segment 2.0s
    boundaries = [0.0]
    for i in range(1, len(win_rms)):
        t_cur = win_starts[i]
        if abs(win_rms[i] - win_rms[i - 1]) >= 3.0 and (t_cur - boundaries[-1]) >= 2.0 and (duration_s - t_cur) >= 2.0:
            boundaries.append(round(t_cur, 3))
    if len(boundaries) == 1 and duration_s >= 6.0:
        boundaries.extend([round(duration_s * 0.25, 3), round(duration_s * 0.65, 3), round(duration_s * 0.85, 3)])
    boundaries.append(round(duration_s, 3))

    sections: List[Dict[str, Any]] = []
    db_min = sorted_db[0]
    db_span = max(3.0, sorted_db[-1] - db_min)

    for idx in range(len(boundaries) - 1):
        st = boundaries[idx]
        en = boundaries[idx + 1]
        i0 = max(0, min(n - 1, int(round(st / HOP_S))))
        i1 = max(i0 + 1, min(n, int(round(en / HOP_S))))
        seg_e = sum(acc.full_e[i0:i1]) / float(i1 - i0)
        seg_db = _energy_to_db(seg_e)
        e_sub = sum(acc.e_sub[i0:i1])
        e_voc = sum(acc.e_voc[i0:i1])
        e_perc = sum(acc.e_perc[i0:i1])
        band_pairs = (
            ("sub_chest_35_130_hz", e_sub),
            ("vocal_300_3400_hz", e_voc),
            ("perc_4000_10000_hz", e_perc),
        )
        dom_band = max(band_pairs, key=lambda kv: kv[1])[0]
        e_level = int(_clamp(round(1.0 + 9.0 * ((seg_db - db_min) / db_span)), 1.0, 10.0))

        if idx == 0:
            label = "Intro"
        elif idx == len(boundaries) - 2 and seg_db <= p60:
            label = "Outro"
        elif seg_db <= p20 and seg_db <= -30.0:
            label = "Silence Drops"
        elif seg_db >= p80:
            label = "Climax-Faza'a"
        elif seg_db >= p60:
            label = "Chorus-Mustahall"
        else:
            label = "Verse"

        sections.append({
            "label": label,
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(en - st, 3),
            "mean_rms_db": seg_db,
            "energy_level": e_level,
            "dominant_band": dom_band,
        })

    return sections


def _build_timeline_series(acc: _StreamingAudioAccumulator, duration_s: float) -> Dict[str, List[float]]:
    n = len(acc.full_e)
    if n == 0:
        return {"times_s": [], "sub_norm": [], "vocal_norm": [], "perc_norm": [], "rms_norm": []}

    max_sub = max(1e-12, max(acc.e_sub))
    max_voc = max(1e-12, max(acc.e_voc))
    max_perc = max(1e-12, max(acc.e_perc))
    max_rms = max(1e-12, max(acc.full_e))

    sub_norm = [round(math.sqrt(v / max_sub), 4) for v in acc.e_sub]
    voc_norm = [round(math.sqrt(v / max_voc), 4) for v in acc.e_voc]
    perc_norm = [round(math.sqrt(v / max_perc), 4) for v in acc.e_perc]
    rms_norm = [round(math.sqrt(v / max_rms), 4) for v in acc.full_e]
    times_s = [round(i * HOP_S, 3) for i in range(n)]

    if duration_s > 180.0 or n > 3000:
        stride = max(2, math.ceil(n / 3000))
        ds_t: List[float] = []
        ds_s: List[float] = []
        ds_v: List[float] = []
        ds_p: List[float] = []
        ds_r: List[float] = []
        for i in range(0, n, stride):
            hi = min(n, i + stride)
            mid = i + (hi - i) // 2
            ds_t.append(times_s[mid])
            ds_s.append(max(sub_norm[i:hi]))
            ds_v.append(max(voc_norm[i:hi]))
            ds_p.append(max(perc_norm[i:hi]))
            ds_r.append(max(rms_norm[i:hi]))
        return {
            "times_s": ds_t,
            "sub_norm": ds_s,
            "vocal_norm": ds_v,
            "perc_norm": ds_p,
            "rms_norm": ds_r,
        }

    return {
        "times_s": times_s,
        "sub_norm": sub_norm,
        "vocal_norm": voc_norm,
        "perc_norm": perc_norm,
        "rms_norm": rms_norm,
    }


def _detect_dramatic_peaks(
    acc: _StreamingAudioAccumulator,
    *,
    duration_s: float,
    is_silent: bool,
    min_spacing_s: float = 0.55,
    max_peaks: int = 36,
) -> List[Dict[str, Any]]:
    """
    Detect salient acoustic transients (`impact`) and vocal surges (`vocal_swell`) across
    both rhythmic and rubato tracks so cuts & transitions react directly to audio energy.
    """
    n = len(acc.full_e)
    if n < 10 or is_silent or duration_s < 1.0:
        return []
    raw_flux = [
        float(acc.flux_all[i]) + 1.6 * float(acc.flux_sub[i])
        for i in range(n)
    ]
    max_f = max(raw_flux) if raw_flux else 0.0
    if max_f <= 1e-6:
        return []
    sorted_f = sorted(raw_flux)
    med = sorted_f[n // 2]
    mean_v = sum(raw_flux) / float(n)
    var = sum((x - mean_v) ** 2 for x in raw_flux) / float(n)
    std_v = math.sqrt(var)
    thresh = max(max_f * 0.24, med + 1.1 * std_v)
    min_gap_frames = max(1, int(round(min_spacing_s / HOP_S)))

    candidates: List[Tuple[int, float, str]] = []
    for i in range(2, n - 2):
        v = raw_flux[i]
        if v < thresh:
            continue
        if v >= raw_flux[i - 1] and v >= raw_flux[i + 1] and v >= raw_flux[i - 2] and v >= raw_flux[i + 2]:
            sub_ratio_i = float(acc.flux_sub[i]) / max(1e-9, float(acc.flux_all[i]))
            kind = "impact" if (sub_ratio_i >= 0.22 or v >= max_f * 0.65) else "vocal_swell"
            candidates.append((i, v / max_f, kind))

    # Non-maximum suppression keeping highest peaks >= min_spacing_s apart
    candidates.sort(key=lambda item: item[1], reverse=True)
    kept: List[Tuple[int, float, str]] = []
    for idx, norm_i, kind in candidates:
        if all(abs(idx - k[0]) >= min_gap_frames for k in kept):
            kept.append((idx, norm_i, kind))
            if len(kept) >= max_peaks:
                break
    kept.sort(key=lambda item: item[0])
    return [
        {
            "time_s": round(idx * HOP_S, 3),
            "intensity": round(_clamp(norm_i, 0.0, 1.0), 3),
            "kind": kind,
        }
        for idx, norm_i, kind in kept
    ]


def _finalize_study_report(
    acc: _StreamingAudioAccumulator,
    *,
    source_meta: Dict[str, Any],
    loudness: Dict[str, Any],
    silences: Sequence[Dict[str, float]],
    transcript: Dict[str, Any],
    silence_threshold_db: float = -32.0,
) -> Dict[str, Any]:
    acc.finish()
    duration_s = float(source_meta.get("duration_s") or (acc.total_samples / float(acc.sample_rate)))
    if duration_s <= 0.0:
        duration_s = max(HOP_S, len(acc.full_e) * HOP_S)
    source_meta = dict(source_meta)
    source_meta["duration_s"] = round(duration_s, 4)

    mean_sub = sum(acc.e_sub) / max(1, len(acc.e_sub))
    mean_voc = sum(acc.e_voc) / max(1, len(acc.e_voc))
    mean_perc = sum(acc.e_perc) / max(1, len(acc.e_perc))
    peak_sub = max(acc.e_sub) if acc.e_sub else 0.0
    peak_voc = max(acc.e_voc) if acc.e_voc else 0.0
    peak_perc = max(acc.e_perc) if acc.e_perc else 0.0

    band_sum = max(1e-12, mean_sub + mean_voc + mean_perc)
    sub_ratio = round(mean_sub / band_sum, 4)
    vocal_ratio = round(mean_voc / band_sum, 4)
    perc_ratio = round(mean_perc / band_sum, 4)

    mod_idx, spec_flat_mid = _compute_vocal_modulation_index(acc.e_voc, acc.flatness_mid)

    speech_analysis = _analyze_speech_islands(
        acc,
        silences,
        duration_s=duration_s,
        threshold_db=silence_threshold_db,
    )

    is_silent = bool(loudness.get("is_silent", False))
    rhythm, sub_regularity = _estimate_rhythm_and_beats(
        acc,
        duration_s=duration_s,
        silence_ratio=speech_analysis["silence_ratio"],
        perc_ratio=perc_ratio,
        mod_idx=mod_idx,
        is_silent=is_silent,
    )
    dramatic_peaks = _detect_dramatic_peaks(acc, duration_s=duration_s, is_silent=is_silent)
    rhythm["onset_peaks_s"] = [p["time_s"] for p in dramatic_peaks]

    sections = _segment_sections(acc, duration_s=duration_s, is_silent=is_silent)
    timeline_series = _build_timeline_series(acc, duration_s)

    return {
        "schema_version": "1.0.0",
        "source": source_meta,
        "loudness": loudness,
        "sub_bands": {
            "hop_s": HOP_S,
            "sub_chest_35_130_hz": {
                "mean_db": _energy_to_db(mean_sub),
                "peak_db": _energy_to_db(peak_sub),
                "energy_ratio": sub_ratio,
                "regularity": sub_regularity,
            },
            "vocal_300_3400_hz": {
                "mean_db": _energy_to_db(mean_voc),
                "peak_db": _energy_to_db(peak_voc),
                "energy_ratio": vocal_ratio,
                "modulation_index": mod_idx,
                "spectral_flatness": spec_flat_mid,
            },
            "perc_4000_10000_hz": {
                "mean_db": _energy_to_db(mean_perc),
                "peak_db": _energy_to_db(peak_perc),
                "energy_ratio": perc_ratio,
            },
        },
        "rhythm": rhythm,
        "dramatic_peaks": dramatic_peaks,
        "sections": sections,
        "speech_analysis": speech_analysis,
        "transcript": transcript,
        "timeline_series": timeline_series,
    }


def analyze_pcm_samples(
    samples: Sequence[float],
    sample_rate: int = SAMPLE_RATE,
    *,
    silence_threshold_db: float = -32.0,
    min_silence_s: float = 0.35,
    transcript_path: Optional[Union[str, Path]] = None,
    source_meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run deterministic pure-stdlib DSP study directly on normalized float PCM samples `[-1.0, 1.0]`."""
    if not samples:
        raise ValueError("Cannot analyze empty PCM sample buffer.")
    acc = _StreamingAudioAccumulator(sample_rate=sample_rate)
    for start in range(0, len(samples), CHUNK_SAMPLES):
        acc.feed(samples[start : start + CHUNK_SAMPLES])
    acc.finish()

    duration_s = len(samples) / float(sample_rate)
    meta = dict(source_meta or {
        "path": "<pcm_buffer>",
        "format": "pcm",
        "duration_s": round(duration_s, 4),
        "sample_rate_hz": sample_rate,
        "channels": 1,
        "codec": "pcm_f32",
    })

    # Compute pure-stdlib loudness & silence stats
    peak_frame_db = max(acc.full_rms_db) if acc.full_rms_db else -120.0
    gated = [e for e, db in zip(acc.full_e, acc.full_rms_db) if db > -70.0]
    mean_gated_e = (sum(gated) / len(gated)) if gated else 0.0
    integrated_lufs = _clamp_db(_energy_to_db(mean_gated_e) - 0.691) if gated else -120.0
    active_dbs = sorted(db for db in acc.full_rms_db if db > -70.0)
    if len(active_dbs) >= 4:
        p10 = active_dbs[int(0.10 * (len(active_dbs) - 1))]
        p95 = active_dbs[int(0.95 * (len(active_dbs) - 1))]
        lra_lu = round(_clamp(p95 - p10, 0.0, 60.0), 3)
    else:
        lra_lu = 0.0
    true_peak_dbtp = _clamp_db(20.0 * math.log10(max(1e-12, acc.max_abs)))
    is_silent = bool(integrated_lufs <= -65.0 or peak_frame_db <= -70.0)

    loudness = {
        "integrated_lufs": integrated_lufs,
        "lra_lu": lra_lu,
        "true_peak_dbtp": true_peak_dbtp,
        "is_silent": is_silent,
    }
    silences = _detect_silences_from_rms(
        acc.full_rms_db,
        duration_s=duration_s,
        threshold_db=silence_threshold_db,
        min_silence_s=min_silence_s,
    )
    speech_preview = _analyze_speech_islands(
        acc,
        silences,
        duration_s=duration_s,
        threshold_db=silence_threshold_db,
    )
    transcript = parse_transcript_file(
        transcript_path,
        duration_s=duration_s,
        speech_islands=speech_preview["speech_islands"],
    )
    return _finalize_study_report(
        acc,
        source_meta=meta,
        loudness=loudness,
        silences=silences,
        transcript=transcript,
        silence_threshold_db=silence_threshold_db,
    )


def _read_exact_chunk(stream: Any, size: int) -> bytes:
    """Read up to `size` bytes from a pipe, looping over partial OS reads until EOF."""
    parts: List[bytes] = []
    remaining = size
    while remaining > 0:
        piece = stream.read(remaining)
        if not piece:
            break
        parts.append(piece)
        remaining -= len(piece)
    return b"".join(parts)


def study_audio_file(
    audio_path: Union[str, Path],
    *,
    transcript_path: Optional[Union[str, Path]] = None,
    silence_threshold_db: float = -32.0,
    min_silence_s: float = 0.35,
) -> Dict[str, Any]:
    """Run full FFmpeg pre-validation, 1s chunked PCM streaming DSP study, silencedetect, and ebur128."""
    source_meta = probe_audio_file(audio_path)
    src_path = source_meta["path"]
    duration_s = float(source_meta["duration_s"])

    acc = _StreamingAudioAccumulator(sample_rate=SAMPLE_RATE)
    cmd_pcm = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        src_path,
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(SAMPLE_RATE),
        "-f",
        "s16le",
        "pipe:1",
    ]
    need_byteswap = sys.byteorder == "big"
    scale_inv = 1.0 / 32768.0
    leftover = b""

    with subprocess.Popen(
        cmd_pcm,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as proc:
        assert proc.stdout is not None
        while True:
            raw = _read_exact_chunk(proc.stdout, CHUNK_BYTES)
            if not raw:
                break
            data = leftover + raw
            usable_len = len(data) - (len(data) % 2)
            leftover = data[usable_len:]
            if usable_len == 0:
                continue
            arr = array.array("h")
            arr.frombytes(data[:usable_len])
            if need_byteswap:
                arr.byteswap()
            samples = [v * scale_inv for v in arr]
            acc.feed(samples)
        stderr_bytes = proc.stderr.read() if proc.stderr is not None else b""
        ret = proc.wait(timeout=60)
        if ret != 0:
            err_txt = stderr_bytes.decode("utf-8", errors="replace").strip()
            raise ValueError(f"FFmpeg PCM decode failed for '{Path(src_path).name}': {err_txt}")

    if acc.total_samples == 0:
        raise ValueError(f"Decoded 0 PCM samples from '{Path(src_path).name}'.")

    loudness = measure_ebur128_ffmpeg(src_path)
    peak_frame_db = max(acc.full_rms_db) if acc.full_rms_db else -120.0
    if peak_frame_db <= -70.0:
        loudness["is_silent"] = True

    silences = detect_silences_ffmpeg(
        src_path,
        duration_s=duration_s,
        threshold_db=silence_threshold_db,
        min_silence_s=min_silence_s,
    )
    speech_preview = _analyze_speech_islands(
        acc,
        silences,
        duration_s=duration_s,
        threshold_db=silence_threshold_db,
    )
    transcript = parse_transcript_file(
        transcript_path,
        duration_s=duration_s,
        speech_islands=speech_preview["speech_islands"],
    )
    return _finalize_study_report(
        acc,
        source_meta=source_meta,
        loudness=loudness,
        silences=silences,
        transcript=transcript,
        silence_threshold_db=silence_threshold_db,
    )


def _resample_timeline_half_sec(
    study_report: Dict[str, Any],
    duration_s: float,
) -> Tuple[List[float], List[float], List[float], List[float]]:
    """Resample timeline_series onto a uniform 0.5s grid; fallback to sections/islands if sparse."""
    grid_dt = 0.5
    n_grid = max(2, int(math.floor(duration_s / grid_dt)) + 1)
    g_times = [round(i * grid_dt, 3) for i in range(n_grid)]

    ts_blk = study_report.get("timeline_series") or {}
    raw_t = [float(x) for x in (ts_blk.get("times_s") or [])]
    raw_v = [float(x) for x in (ts_blk.get("vocal_norm") or [])]
    raw_s = [float(x) for x in (ts_blk.get("sub_norm") or [])]
    raw_r = [float(x) for x in (ts_blk.get("rms_norm") or [])]

    if len(raw_t) >= 4 and len(raw_t) == len(raw_v) == len(raw_s) == len(raw_r):
        g_v: List[float] = []
        g_s: List[float] = []
        g_r: List[float] = []
        n_raw = len(raw_t)
        for tg in g_times:
            pos = bisect.bisect_left(raw_t, tg)
            if pos <= 0:
                g_v.append(raw_v[0])
                g_s.append(raw_s[0])
                g_r.append(raw_r[0])
            elif pos >= n_raw:
                g_v.append(raw_v[-1])
                g_s.append(raw_s[-1])
                g_r.append(raw_r[-1])
            else:
                t0, t1 = raw_t[pos - 1], raw_t[pos]
                alpha = (tg - t0) / max(1e-6, t1 - t0) if t1 > t0 else 0.0
                alpha = _clamp(alpha, 0.0, 1.0)
                g_v.append(raw_v[pos - 1] + alpha * (raw_v[pos] - raw_v[pos - 1]))
                g_s.append(raw_s[pos - 1] + alpha * (raw_s[pos] - raw_s[pos - 1]))
                g_r.append(raw_r[pos - 1] + alpha * (raw_r[pos] - raw_r[pos - 1]))
        return g_times, g_v, g_s, g_r

    # Sparse fallback from sections and speech_islands
    sections = study_report.get("sections") or []
    islands = (study_report.get("speech_analysis") or {}).get("speech_islands") or []
    g_v = []
    g_s = []
    g_r = []
    for tg in g_times:
        sec_e = 0.45
        for sec in sections:
            if float(sec.get("start_s", 0.0)) <= tg <= float(sec.get("end_s", 0.0)):
                sec_e = _clamp(float(sec.get("energy_level", 5)) / 10.0, 0.05, 1.0)
                break
        in_isl = any(
            float(isl.get("start_s", 0.0)) <= tg <= float(isl.get("end_s", 0.0))
            for isl in islands
        )
        g_v.append(0.75 if in_isl else 0.12)
        g_s.append(sec_e * 0.7)
        g_r.append(sec_e)
    return g_times, g_v, g_s, g_r


def _scan_edge_pcm_rms_20ms(
    audio_path: Union[str, Path],
    edge_lo: float,
    edge_hi: float,
    *,
    min_silence_s: float = 0.18,
    silence_db: float = -32.0,
) -> Dict[str, Any]:
    """
    Targeted 20ms-hop PCM RMS scan across `[edge_lo, edge_hi]` via FFmpeg.
    Captures stdout/stderr strictly and computes smoothed 100ms RMS valleys and silence spans.
    """
    lo = max(0.0, float(edge_lo))
    hi = max(lo + 0.1, float(edge_hi))
    span_s = hi - lo
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-ss",
        f"{lo:.4f}",
        "-t",
        f"{span_s:.4f}",
        "-i",
        str(Path(audio_path).expanduser().resolve()),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(SAMPLE_RATE),
        "-f",
        "s16le",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=30, check=False)
    raw = proc.stdout or b""
    usable = len(raw) - (len(raw) % 2)
    if proc.returncode != 0 or usable < HOP_SAMPLES * 2:
        return {"times_s": [], "rms_db": [], "smooth_db": [], "silences": [], "valleys": []}

    arr = array.array("h")
    arr.frombytes(raw[:usable])
    if sys.byteorder == "big":
        arr.byteswap()

    inv = 1.0 / 32768.0
    times_s: List[float] = []
    frame_e: List[float] = []
    rms_db: List[float] = []

    n_samples = len(arr)
    idx = 0
    while idx + HOP_SAMPLES <= n_samples:
        sq = 0.0
        for s in arr[idx : idx + HOP_SAMPLES]:
            v = s * inv
            sq += v * v
        e = sq / float(HOP_SAMPLES)
        t_mid = lo + ((idx + HOP_SAMPLES * 0.5) / float(SAMPLE_RATE))
        times_s.append(round(t_mid, 4))
        frame_e.append(e)
        rms_db.append(_energy_to_db(e))
        idx += HOP_SAMPLES

    n_f = len(frame_e)
    if n_f < 3:
        return {"times_s": times_s, "rms_db": rms_db, "smooth_db": list(rms_db), "silences": [], "valleys": []}

    # 100ms moving average (5 frames = +/-2)
    smooth_db: List[float] = []
    for i in range(n_f):
        w0 = max(0, i - 2)
        w1 = min(n_f, i + 3)
        smooth_db.append(_energy_to_db(sum(frame_e[w0:w1]) / float(w1 - w0)))

    # Local 1.0s phrase energy (50 frames = +/-25)
    local_phrase_db: List[float] = []
    for i in range(n_f):
        w0 = max(0, i - 25)
        w1 = min(n_f, i + 26)
        local_phrase_db.append(_energy_to_db(sum(frame_e[w0:w1]) / float(w1 - w0)))

    # Fine-scan silence intervals
    min_frames = max(1, int(round(min_silence_s / HOP_S)))
    silences: List[Dict[str, float]] = []
    s_start_i: Optional[int] = None
    for i, db in enumerate(rms_db):
        if db <= silence_db:
            if s_start_i is None:
                s_start_i = i
        else:
            if s_start_i is not None and (i - s_start_i) >= min_frames:
                st = round(lo + s_start_i * HOP_S, 4)
                en = round(min(hi, lo + i * HOP_S), 4)
                if en > st:
                    silences.append({"start_s": st, "end_s": en, "duration_s": round(en - st, 4)})
            s_start_i = None
    if s_start_i is not None and (n_f - s_start_i) >= min_frames:
        st = round(lo + s_start_i * HOP_S, 4)
        en = round(hi, 4)
        if en > st:
            silences.append({"start_s": st, "end_s": en, "duration_s": round(en - st, 4)})

    # Local RMS troughs on 100ms smoothed envelope
    valleys: List[Dict[str, float]] = []
    for i in range(1, n_f - 1):
        if smooth_db[i] <= smooth_db[i - 1] and smooth_db[i] <= smooth_db[i + 1]:
            drop_db = local_phrase_db[i] - smooth_db[i]
            valleys.append({
                "time_s": times_s[i],
                "smooth_db": smooth_db[i],
                "drop_db": round(drop_db, 3),
                "meets_3db": drop_db >= 3.0,
            })

    return {
        "times_s": times_s,
        "rms_db": rms_db,
        "smooth_db": smooth_db,
        "silences": silences,
        "valleys": valleys,
    }


def _valleys_from_timeline_series(
    study_report: Dict[str, Any],
    lo: float,
    hi: float,
) -> List[Dict[str, float]]:
    """Fallback acoustic valley extraction from `timeline_series` when `audio_path=None`."""
    ts_blk = study_report.get("timeline_series") or {}
    times = [float(t) for t in (ts_blk.get("times_s") or [])]
    rms_n = [float(r) for r in (ts_blk.get("rms_norm") or [])]
    if len(times) < 3 or len(times) != len(rms_n):
        return []
    valleys: List[Dict[str, float]] = []
    for i in range(1, len(times) - 1):
        t = times[i]
        if t < lo or t > hi:
            continue
        if rms_n[i] <= rms_n[i - 1] and rms_n[i] <= rms_n[i + 1]:
            w0 = max(0, i - 4)
            w1 = min(len(rms_n), i + 5)
            loc_mean = sum(rms_n[w0:w1]) / float(w1 - w0)
            drop_db = 20.0 * math.log10(max(1e-4, loc_mean) / max(1e-4, rms_n[i]))
            valleys.append({
                "time_s": round(t, 4),
                "smooth_db": _energy_to_db(rms_n[i] * rms_n[i]),
                "drop_db": round(drop_db, 3),
                "meets_3db": drop_db >= 3.0,
            })
    return valleys


def _snap_edge_boundary(
    *,
    raw_edge: float,
    search_lo: float,
    search_hi: float,
    is_start: bool,
    cue_gaps: Sequence[float],
    silences: Sequence[Dict[str, float]],
    speech_islands: Sequence[Dict[str, Any]],
    valleys: Sequence[Dict[str, float]],
    min_boundary_silence_s: float,
    edge_pad_s: float,
) -> Tuple[float, str]:
    """Snap a raw edge to priority boundary: transcript_gap -> silence_interval -> rms_valley."""
    lo = max(0.0, float(search_lo))
    hi = max(lo, float(search_hi))
    pad = max(0.0, float(edge_pad_s))
    tail_pad = max(0.15, pad)

    def _inside_active_island(t: float) -> Optional[Dict[str, Any]]:
        for isl in speech_islands:
            ist = float(isl.get("start_s", 0.0))
            ien = float(isl.get("end_s", 0.0))
            if ist + 0.06 < t < ien - 0.06:
                return isl
        return None

    # Priority 1: Transcript cue gap midpoint (>= 0.15s)
    gap_cands = [g for g in cue_gaps if lo <= g <= hi]
    if gap_cands:
        best_g = min(gap_cands, key=lambda g: abs(g - raw_edge))
        return round(best_g, 4), "transcript_gap"

    # Priority 2: Silence interval / breath pause with speech-island guard
    sil_cands: List[float] = []
    for sil in silences:
        s_st = float(sil.get("start_s", 0.0))
        s_en = float(sil.get("end_s", 0.0))
        s_dur = s_en - s_st
        if s_dur < min_boundary_silence_s:
            continue
        if is_start:
            cand = max(s_st, s_en - min(pad, 0.45 * s_dur))
        else:
            cand = min(s_en, s_st + min(tail_pad, 0.45 * s_dur))
        if lo <= cand <= hi:
            sil_cands.append(cand)

    # Also consider explicit speech-island edges adjacent to pauses
    for idx_i, isl in enumerate(speech_islands):
        ist = float(isl.get("start_s", 0.0))
        ien = float(isl.get("end_s", 0.0))
        if is_start:
            prev_end = float(speech_islands[idx_i - 1].get("end_s", 0.0)) if idx_i > 0 else 0.0
            if ist <= 0.05 or (ist - prev_end) < min_boundary_silence_s:
                continue
            cand = max(0.0, ist - pad)
        else:
            if idx_i + 1 >= len(speech_islands):
                continue
            next_start = float(speech_islands[idx_i + 1].get("start_s", 0.0))
            if (next_start - ien) < min_boundary_silence_s:
                continue
            cand = ien + tail_pad
        if lo <= cand <= hi and _inside_active_island(cand) is None:
            sil_cands.append(cand)

    if sil_cands:
        best_s = min(sil_cands, key=lambda t: abs(t - raw_edge))
        return round(best_s, 4), "silence_interval"

    # Priority 3: Acoustic valley from 20ms RMS envelope (or timeline_series fallback)
    in_range_valleys = [v for v in valleys if lo <= float(v["time_s"]) <= hi]
    strong_valleys = [v for v in in_range_valleys if v.get("meets_3db")]
    pool = strong_valleys or in_range_valleys
    if pool:
        best_v = min(
            pool,
            key=lambda v: (float(v["smooth_db"]), abs(float(v["time_s"]) - raw_edge)),
        )
        return round(float(best_v["time_s"]), 4), "rms_valley"

    # Last resort: clamp raw_edge inside [lo, hi]
    return round(_clamp(raw_edge, lo, hi), 4), "grid_unvoiced_fallback"


def select_best_audio_window(
    study_report: Dict[str, Any],
    target_duration_s: float,
    *,
    audio_path: Optional[Union[str, Path]] = None,
    min_boundary_silence_s: float = 0.18,
    edge_pad_s: float = 0.12,
    snap_window_s: float = 3.5,
    extract_out_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Select the strongest dramatic highlight window of ~`target_duration_s` snapped cleanly
    at phrase/breath/RMS-valley boundaries (`0` warping/looping/stretching).
    """
    target_dur = float(target_duration_s)
    if not math.isfinite(target_dur) or target_dur <= 0.0:
        raise ValueError(f"target_duration_s must be > 0, got {target_duration_s!r}")

    duration_s = float((study_report.get("source") or {}).get("duration_s") or 0.0)
    if not math.isfinite(duration_s) or duration_s <= 0.0:
        raise ValueError(f"study_report.source.duration_s must be > 0, got {duration_s!r}")

    src_audio_str: Optional[str] = None
    if audio_path is not None and str(audio_path).strip():
        src_audio_str = str(Path(audio_path).expanduser().resolve())

    def _maybe_extract(st_s: float, en_s: float) -> Optional[str]:
        if extract_out_path is None or src_audio_str is None:
            return None
        out_p = Path(extract_out_path).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        act_d = max(0.05, en_s - st_s)
        fade_out_st = max(0.02, act_d - 0.02)
        af = (
            f"atrim=start={st_s:.4f}:end={en_s:.4f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.02,afade=t=out:st={fade_out_st:.4f}:d=0.02"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            src_audio_str,
            "-vn",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "-af",
            af,
            str(out_p),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"Failed to extract highlight window to '{out_p}': {(proc.stderr or '').strip()}")
        return str(out_p)

    # Short-track edge case: clamp cleanly without looping, padding, or stretching
    if duration_s <= target_dur + 0.5:
        st_clamped = 0.0
        en_clamped = round(duration_s, 4)
        ext_path = _maybe_extract(st_clamped, en_clamped)
        return {
            "target_duration_s": round(target_dur, 4),
            "source_duration_s": round(duration_s, 4),
            "start_s": st_clamped,
            "end_s": en_clamped,
            "actual_duration_s": en_clamped,
            "short_track_clamped": True,
            "full_track_used": True,
            "arc_score": 1.0,
            "boundary_snap_method": "full_track_shorter_than_target",
            "start_snap_method": "full_track_shorter_than_target",
            "end_snap_method": "full_track_shorter_than_target",
            "extracted_audio_path": ext_path,
        }

    # Dramatic arc scoring over 0.5s uniform grid
    g_times, g_voc, g_sub, g_rms = _resample_timeline_half_sec(study_report, duration_s)
    n_grid = len(g_times)

    cues = list((study_report.get("transcript") or {}).get("cues") or [])
    cue_gaps: List[float] = []
    for idx in range(len(cues) - 1):
        c_end = float(cues[idx].get("end_s", 0.0))
        n_start = float(cues[idx + 1].get("start_s", 0.0))
        if (n_start - c_end) >= 0.15:
            cue_gaps.append(round(0.5 * (c_end + n_start), 4))

    speech_blk = study_report.get("speech_analysis") or {}
    report_silences = list(speech_blk.get("silences") or [])
    speech_islands = list(speech_blk.get("speech_islands") or [])

    # Synthesize micro-pauses between consecutive speech islands if not already covered
    boundary_silences: List[Dict[str, float]] = list(report_silences)
    for idx in range(len(speech_islands) - 1):
        gap_st = float(speech_islands[idx].get("end_s", 0.0))
        gap_en = float(speech_islands[idx + 1].get("start_s", 0.0))
        if (gap_en - gap_st) >= min_boundary_silence_s:
            boundary_silences.append({
                "start_s": round(gap_st, 4),
                "end_s": round(gap_en, 4),
                "duration_s": round(gap_en - gap_st, 4),
            })

    sections = list(study_report.get("sections") or [])
    climax_spans: List[Tuple[float, float]] = [
        (float(sec.get("start_s", 0.0)), float(sec.get("end_s", 0.0)))
        for sec in sections
        if str(sec.get("label", "")) in ("Climax-Faza'a", "Chorus-Mustahall")
        or int(sec.get("energy_level", 0)) >= 7
    ]
    drops_s = [float(d) for d in ((study_report.get("rhythm") or {}).get("drops_s") or [])]

    landmark_times: List[float] = list(cue_gaps)
    for s in boundary_silences:
        if float(s.get("duration_s", 0.0)) >= min_boundary_silence_s:
            landmark_times.append(float(s["start_s"]))
            landmark_times.append(float(s["end_s"]))
    landmark_times.sort()

    def _edge_cleanliness(t_edge: float) -> float:
        if t_edge <= 0.15 or abs(duration_s - t_edge) <= 0.25:
            return 1.0
        if not landmark_times:
            return 0.25
        pos = bisect.bisect_left(landmark_times, t_edge)
        dists: List[float] = []
        if pos < len(landmark_times):
            dists.append(abs(landmark_times[pos] - t_edge))
        if pos > 0:
            dists.append(abs(landmark_times[pos - 1] - t_edge))
        d_min = min(dists) if dists else snap_window_s
        return _clamp(1.0 - (d_min / max(0.5, snap_window_s)), 0.0, 1.0)

    max_start = max(0.0, duration_s - target_dur)
    cand_starts: List[float] = []
    cur_t = 0.0
    while cur_t <= max_start + 1e-6:
        cand_starts.append(round(min(cur_t, max_start), 3))
        cur_t += 0.5
    if not cand_starts or (max_start - cand_starts[-1]) > 0.15:
        cand_starts.append(round(max_start, 3))

    best_t0 = 0.0
    best_score = -1.0

    for t0 in cand_starts:
        t1 = min(duration_s, t0 + target_dur)
        i0 = max(0, min(n_grid - 1, int(round(t0 / 0.5))))
        i1 = max(i0 + 1, min(n_grid, int(round(t1 / 0.5))))

        voc_sl = g_voc[i0:i1]
        sub_sl = g_sub[i0:i1]
        rms_sl = g_rms[i0:i1]
        m = len(rms_sl)

        mean_voc = sum(voc_sl) / float(m)
        mean_sub = sum(sub_sl) / float(m)
        mean_rms = sum(rms_sl) / float(m)
        max_rms = max(rms_sl)

        q1_end = max(1, m // 4)
        mean_q1 = sum(rms_sl[:q1_end]) / float(q1_end)
        c0 = min(m - 1, int(0.45 * m))
        c1 = max(c0 + 1, min(m, int(0.90 * m)))
        peak_back = max(rms_sl[c0:c1])
        std_rms = math.sqrt(sum((x - mean_rms) ** 2 for x in rms_sl) / float(m))

        has_climax = any(max(t0, cs) < min(t1, ce) for cs, ce in climax_spans) or any(
            (t0 + 0.1 * target_dur) <= d <= (t1 - 0.05 * target_dur) for d in drops_s
        )
        climax_bonus = 0.15 if has_climax else 0.0
        arc_build = _clamp(max(0.0, peak_back - mean_q1) + 0.5 * std_rms + climax_bonus, 0.0, 1.0)
        drive_e = _clamp(0.6 * mean_sub + 0.4 * max_rms, 0.0, 1.0)
        clean_b = 0.5 * (_edge_cleanliness(t0) + _edge_cleanliness(t1))

        score = (0.35 * mean_voc) + (0.30 * arc_build) + (0.20 * drive_e) + (0.15 * clean_b)
        if score > best_score:
            best_score = score
            best_t0 = t0

    raw_start = best_t0
    raw_end = min(duration_s, raw_start + target_dur)
    snap_w = max(0.0, float(snap_window_s))
    max_drift = min(4.0, target_dur * 0.15)

    # Fine 20ms PCM RMS scan around start/end when audio_path is provided
    start_scan = (
        _scan_edge_pcm_rms_20ms(
            src_audio_str,
            max(0.0, raw_start - snap_w),
            min(duration_s, raw_start + snap_w),
            min_silence_s=min_boundary_silence_s,
        )
        if src_audio_str is not None and raw_start > 0.15
        else None
    )

    if raw_start <= 0.15:
        start_s = 0.0
        start_snap = "anchor_to_zero"
    else:
        start_lo = max(0.0, raw_start - snap_w)
        start_hi = min(duration_s - max(1.0, target_dur - max_drift), raw_start + snap_w)
        if start_hi < start_lo:
            start_hi = start_lo
        s_silences = list(boundary_silences) + (start_scan["silences"] if start_scan else [])
        s_valleys = (
            start_scan["valleys"]
            if start_scan is not None
            else _valleys_from_timeline_series(study_report, start_lo, start_hi)
        )
        start_s, start_snap = _snap_edge_boundary(
            raw_edge=raw_start,
            search_lo=start_lo,
            search_hi=start_hi,
            is_start=True,
            cue_gaps=cue_gaps,
            silences=s_silences,
            speech_islands=speech_islands,
            valleys=s_valleys,
            min_boundary_silence_s=min_boundary_silence_s,
            edge_pad_s=edge_pad_s,
        )

    ideal_end = min(duration_s, start_s + target_dur)
    end_min_dur = max(1.0, target_dur - max_drift)
    end_max_dur = target_dur + max_drift
    end_lo = max(start_s + end_min_dur, ideal_end - snap_w)
    end_hi = min(duration_s, start_s + end_max_dur, ideal_end + snap_w)
    if end_hi < end_lo:
        end_lo = max(start_s + 1.0, min(duration_s, start_s + end_min_dur))
        end_hi = min(duration_s, start_s + end_max_dur)

    if (duration_s - ideal_end) <= 0.25 and (duration_s - start_s) <= end_max_dur:
        end_s = round(duration_s, 4)
        end_snap = "anchor_to_end"
    else:
        end_scan = (
            _scan_edge_pcm_rms_20ms(
                src_audio_str,
                max(0.0, ideal_end - snap_w),
                min(duration_s, ideal_end + snap_w),
                min_silence_s=min_boundary_silence_s,
            )
            if src_audio_str is not None
            else None
        )
        e_silences = list(boundary_silences) + (end_scan["silences"] if end_scan else [])
        e_valleys = (
            end_scan["valleys"]
            if end_scan is not None
            else _valleys_from_timeline_series(study_report, end_lo, end_hi)
        )
        end_s, end_snap = _snap_edge_boundary(
            raw_edge=ideal_end,
            search_lo=end_lo,
            search_hi=end_hi,
            is_start=False,
            cue_gaps=cue_gaps,
            silences=e_silences,
            speech_islands=speech_islands,
            valleys=e_valleys,
            min_boundary_silence_s=min_boundary_silence_s,
            edge_pad_s=edge_pad_s,
        )

    start_s = round(_clamp(start_s, 0.0, max(0.0, duration_s - 0.5)), 4)
    end_s = round(_clamp(end_s, min(duration_s, start_s + 0.5), duration_s), 4)
    actual_dur = round(end_s - start_s, 4)
    ext_path = _maybe_extract(start_s, end_s)

    return {
        "target_duration_s": round(target_dur, 4),
        "source_duration_s": round(duration_s, 4),
        "start_s": start_s,
        "end_s": end_s,
        "actual_duration_s": actual_dur,
        "short_track_clamped": False,
        "full_track_used": False,
        "arc_score": round(_clamp(best_score, 0.0, 1.0), 4),
        "boundary_snap_method": f"{start_snap}->{end_snap}",
        "start_snap_method": start_snap,
        "end_snap_method": end_snap,
        "extracted_audio_path": ext_path,
    }


def slice_study_report_to_window(
    study_report: Dict[str, Any],
    start_s: float,
    end_s: float,
) -> Dict[str, Any]:
    """Deterministically slice and time-shift (`t' = t - start_s`) a `study_report` to `[start_s, end_s]`."""
    st = max(0.0, float(start_s))
    en = max(st + 0.05, float(end_s))
    win_dur = round(en - st, 4)

    sliced = copy.deepcopy(study_report)
    source = sliced.setdefault("source", {})
    source["duration_s"] = win_dur
    source["window_slice"] = {"start_s": round(st, 4), "end_s": round(en, 4)}

    def _shift_times(arr: Sequence[float]) -> List[float]:
        return [round(float(t) - st, 3) for t in arr if st <= float(t) <= en]

    rhythm = sliced.setdefault("rhythm", {})
    for key in ("beats_s", "downbeats_s", "drops_s", "onset_times_s", "sub_onset_times_s", "perc_onset_times_s"):
        if key in rhythm and isinstance(rhythm[key], list):
            rhythm[key] = _shift_times(rhythm[key])
    if "onset_times_s" in rhythm:
        rhythm["onset_density_per_sec"] = round(len(rhythm["onset_times_s"]) / max(0.1, win_dur), 3)

    # Sections
    new_sections: List[Dict[str, Any]] = []
    for sec in sliced.get("sections") or []:
        s0 = max(st, float(sec.get("start_s", 0.0)))
        s1 = min(en, float(sec.get("end_s", 0.0)))
        if s1 - s0 >= 0.05:
            item = dict(sec)
            item["start_s"] = round(s0 - st, 3)
            item["end_s"] = round(s1 - st, 3)
            item["duration_s"] = round(s1 - s0, 3)
            new_sections.append(item)
    if not new_sections:
        new_sections = [{
            "label": "Intro",
            "start_s": 0.0,
            "end_s": round(win_dur, 3),
            "duration_s": round(win_dur, 3),
            "mean_rms_db": -20.0,
            "energy_level": 5,
            "dominant_band": "vocal_300_3400_hz",
        }]
    sliced["sections"] = new_sections

    # Speech analysis
    speech = sliced.setdefault("speech_analysis", {})
    new_sil: List[Dict[str, float]] = []
    for sil in speech.get("silences") or []:
        s0 = max(st, float(sil.get("start_s", 0.0)))
        s1 = min(en, float(sil.get("end_s", 0.0)))
        if s1 > s0:
            new_sil.append({"start_s": round(s0 - st, 4), "end_s": round(s1 - st, 4), "duration_s": round(s1 - s0, 4)})
    new_isl: List[Dict[str, Any]] = []
    for isl in speech.get("speech_islands") or []:
        s0 = max(st, float(isl.get("start_s", 0.0)))
        s1 = min(en, float(isl.get("end_s", 0.0)))
        if s1 - s0 >= 0.1:
            item = dict(isl)
            item["start_s"] = round(s0 - st, 3)
            item["end_s"] = round(s1 - st, 3)
            item["duration_s"] = round(s1 - s0, 3)
            new_isl.append(item)
    total_sil_s = sum(s["duration_s"] for s in new_sil)
    sil_ratio = round(_clamp(total_sil_s / max(0.1, win_dur), 0.0, 1.0), 4)
    speech["silences"] = new_sil
    speech["speech_islands"] = new_isl
    speech["silence_ratio"] = sil_ratio
    speech["speech_ratio"] = round(_clamp(1.0 - sil_ratio, 0.0, 1.0), 4)
    speech["mean_island_s"] = (
        round(sum(i["duration_s"] for i in new_isl) / len(new_isl), 3) if new_isl else 0.0
    )

    # Transcript cues
    tr = sliced.setdefault("transcript", {})
    new_cues: List[Dict[str, Any]] = []
    for cue in tr.get("cues") or []:
        c0 = max(st, float(cue.get("start_s", 0.0)))
        c1 = min(en, float(cue.get("end_s", 0.0)))
        if c1 - c0 >= 0.1:
            new_cues.append({
                "index": len(new_cues) + 1,
                "start_s": round(c0 - st, 3),
                "end_s": round(c1 - st, 3),
                "text": str(cue.get("text", "")),
            })
    tr["cues"] = new_cues
    full_text = " ".join(c["text"] for c in new_cues).strip()
    tr["full_text"] = full_text
    tr["keywords"] = _extract_keywords(full_text)

    # Timeline series
    ts_blk = sliced.get("timeline_series") or {}
    raw_t = ts_blk.get("times_s") or []
    keep_idx = [i for i, t in enumerate(raw_t) if st <= float(t) <= en]
    if keep_idx:
        sliced["timeline_series"] = {
            "times_s": [round(float(raw_t[i]) - st, 3) for i in keep_idx],
            "sub_norm": [ts_blk["sub_norm"][i] for i in keep_idx],
            "vocal_norm": [ts_blk["vocal_norm"][i] for i in keep_idx],
            "perc_norm": [ts_blk["perc_norm"][i] for i in keep_idx],
            "rms_norm": [ts_blk["rms_norm"][i] for i in keep_idx],
        }
    else:
        sliced["timeline_series"] = {"times_s": [], "sub_norm": [], "vocal_norm": [], "perc_norm": [], "rms_norm": []}

    return sliced


def slice_edge_phoneme_audit_065x(
    window_audio_path: Union[str, Path],
    out_dir: Union[str, Path],
) -> Dict[str, Any]:
    """
    Generate `edge_start_065x.wav` (first 3.0s at 0.65x) and `edge_end_065x.wav` (last 3.0s at 0.65x)
    for offline forensic phoneme/syllable audit at boundary cuts.
    """
    meta = probe_audio_file(window_audio_path)
    win_p = Path(meta["path"])
    dur_s = float(meta["duration_s"])
    edge_span = min(3.0, dur_s)
    tail_start = max(0.0, dur_s - edge_span)

    out_d = Path(out_dir).expanduser().resolve()
    out_d.mkdir(parents=True, exist_ok=True)
    start_wav = out_d / "edge_start_065x.wav"
    end_wav = out_d / "edge_end_065x.wav"

    jobs = [
        (0.0, edge_span, start_wav),
        (tail_start, dur_s, end_wav),
    ]
    for s0, s1, target_p in jobs:
        af = f"atrim=start={s0:.4f}:end={s1:.4f},asetpts=PTS-STARTPTS,atempo=0.65"
        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(win_p),
            "-vn",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "2",
            "-af",
            af,
            str(target_p),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"Failed to render 0.65x edge audit WAV '{target_p.name}': {(proc.stderr or '').strip()}")

    return {
        "window_audio_path": str(win_p),
        "window_duration_s": round(dur_s, 4),
        "edge_span_s": round(edge_span, 4),
        "tempo": 0.65,
        "edge_start_065x_wav": str(start_wav),
        "edge_end_065x_wav": str(end_wav),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for standalone audio study and `select-window` subcommand."""
    raw_argv = list(argv) if argv is not None else sys.argv[1:]
    if raw_argv and raw_argv[0] == "select-window":
        p_win = argparse.ArgumentParser(
            prog="audio_study.py select-window",
            description="Select best dramatic highlight window snapped at phrase/breath boundaries.",
        )
        p_win.add_argument("audio", help="Input audio/video file (.wav, .mp3, .m4a, .flac, .mp4)")
        p_win.add_argument("--target-duration", type=float, required=True, help="Target highlight duration in seconds")
        p_win.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
        p_win.add_argument("--extract-out", default=None, help="Optional WAV path for sample-accurate extracted window")
        p_win.add_argument("--audit-065x-dir", default=None, help="Optional directory for 0.65x edge phoneme audit WAVs")
        p_win.add_argument("--out", default=None, help="Optional output JSON path")
        args = p_win.parse_args(raw_argv[1:])

        try:
            report = study_audio_file(args.audio, transcript_path=args.transcript)
            result = select_best_audio_window(
                report,
                args.target_duration,
                audio_path=args.audio,
                extract_out_path=args.extract_out,
            )
            if args.audit_065x_dir:
                audit_src = result.get("extracted_audio_path")
                if not audit_src:
                    raise ValueError("--audit-065x-dir requires --extract-out to generate edge 0.65x audit WAVs.")
                result["edge_phoneme_audit_065x"] = slice_edge_phoneme_audit_065x(audit_src, args.audit_065x_dir)
        except (ValueError, RuntimeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1

        payload = json.dumps(result, ensure_ascii=False, indent=2)
        if args.out:
            out_p = Path(args.out).expanduser().resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(payload, encoding="utf-8")
        print(payload)
        return 0

    parser = argparse.ArgumentParser(description="Deep FFmpeg + Pure-Stdlib Audio Study Engine (R1).")
    parser.add_argument("audio", help="Input audio/video file (.wav, .mp3, .m4a, .flac, .mp4)")
    parser.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
    parser.add_argument("--out", default=None, help="Optional output JSON path")
    args = parser.parse_args(raw_argv)

    try:
        report = study_audio_file(args.audio, transcript_path=args.transcript)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(payload, encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
