#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Smart Human Montage, Multicam Waveform Auto-Director,
Kalman + Deadzone Dynamic 9:16 Face/Subject Reframe & Live Video Web NLE Studio.

Pure-stdlib Python 3.9+ (+ FFmpeg/FFprobe & optional opencv-python-headless), Apache-2.0,
100% project-agnostic and location-agnostic (`RULE #1`).

Three Core Production Capabilities:
1. Multicam Audio Cross-Correlation Sync & Auto-Director (`sync_multicam_audio_waveforms`,
   `compile_multicam_auto_director_edl`):
   - Extracts 16kHz PCM spectral-flux onset envelopes (`100 Hz` = `10 ms` resolution) and solves
     Normalized Cross-Correlation (`NCC`) with 3-point parabolic sub-sample refinement (`< 5 ms`)
     across 2..8 camera angles + optional master recorder WAV.
   - Compiles an anti-whiplash (`>= 1.8s` hold) Multicam Podcast/Interview EDL with Two-Shot
     establishing opens, active-speaker MCU switching, listener Reaction Cutaways, and direct
     6-Track `.otio` + `davinci_fcp7.xml` export compatibility.
2. Kalman + Deadzone Dynamic 9:16 Face/Subject Reframe (`track_subject_and_smooth_9x16_reframe`):
   - Tracks subject centroids across frames via optional `cv2` Haar face detection or pure-stdlib
     FFmpeg downscaled RGB Skin-Chroma + Temporal-Motion saliency centroids.
   - Filters noisy raw detections through a 1D Constant-Velocity Kalman Filter + Tripod Deadzone
     Hysteresis (`deadzone_norm = 0.045`) + scene-cut instant snap (`|Δx| >= 0.34`), emitting a
     piecewise-linear FFmpeg `crop=w:h:x='...':y='...',scale=1080:1920:flags=lanczos,setsar=1`
     filtergraph with zero micro-jitter.
3. Live Video Web NLE & Word-Anchored Stage (`build_live_video_web_nle_studio`,
   `serve_live_video_nle_http`):
   - Generates a browser-ready RTL/Arabic Non-Destructive Timeline Editor playing real `<video>`
     and `<audio>` media with WebAudio PCM waveform canvas rendering, word-anchored visual stage
     choreography (`FULL_SPEAKER`, `SPLIT_STAGE`, `FULL_STAGE`) obeying Calm Limits (`>= 2.0s`
     breathing room, `<= 68%` graphic share), interactive Blade/Trim/Undo, `9:16` (`X[90..930]`,
     `Y[240..1500]`) & `2.39:1` safe zones, and an optional local HTTP save/OTIO server.
"""

from __future__ import annotations

import argparse
import array
import html
import http.server
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.parse
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "23.0.0"

ENGINE_VERSION: str = STUDIO_VERSION
ENVELOPE_HZ: int = 100  # 10ms hop at 16kHz (160 samples/hop)
PCM_SAMPLE_RATE: int = 16000


def _decode_mono_16k_pcm(media_path: Union[str, Path], max_duration_s: float = 180.0) -> array.array:
    """Decode a WAV or video/audio container into mono 16kHz signed 16-bit PCM samples."""
    p = Path(media_path).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Media file not found: {p}")

    # Fast pure-stdlib path for uncompressed 16-bit PCM WAV files at 16kHz or 48kHz
    if p.suffix.lower() == ".wav":
        try:
            with wave.open(str(p), "rb") as wf:
                n_ch = wf.getnchannels()
                sw = wf.getsampwidth()
                sr = wf.getframerate()
                max_frames = min(wf.getnframes(), int(max_duration_s * sr))
                if sw == 2 and sr in (16000, 32000, 48000) and n_ch in (1, 2):
                    raw = wf.readframes(max_frames)
                    src = array.array("h")
                    src.frombytes(raw[: (len(raw) // 2) * 2])
                    step_ch = n_ch
                    decim = sr // 16000
                    stride = step_ch * decim
                    if n_ch == 1 and decim == 1:
                        return src
                    mono = array.array("h", (src[i] for i in range(0, len(src) - step_ch + 1, stride)))
                    return mono
        except (wave.Error, EOFError, OSError):
            pass

    ffmpeg_bin = _resolve_ff_bin("ffmpeg")
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-v",
            "error",
            "-t",
            f"{max(1.0, float(max_duration_s)):.3f}",
            "-i",
            str(p),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(PCM_SAMPLE_RATE),
            "-f",
            "s16le",
            "-",
        ],
        capture_output=True,
        timeout=60,
        check=False,
    )
    if proc.returncode != 0 or len(proc.stdout) < 320:
        raise RuntimeError(f"Failed to decode 16kHz mono PCM from '{p.name}'.")
    out = array.array("h")
    usable = (len(proc.stdout) // 2) * 2
    out.frombytes(proc.stdout[:usable])
    return out


def _compute_onset_and_rms_envelopes(
    samples: Sequence[int],
    *,
    sample_rate: int = PCM_SAMPLE_RATE,
    envelope_hz: int = ENVELOPE_HZ,
) -> Tuple[List[float], List[float]]:
    """Return `(onset_flux_envelope, rms_db_envelope)` at `envelope_hz` (10ms windows)."""
    hop = max(1, sample_rate // envelope_hz)
    rms_lin: List[float] = []
    rms_db: List[float] = []
    n = len(samples)
    for idx in range(0, n - hop + 1, hop):
        win = samples[idx : idx + hop]
        sq = 0.0
        for s in win:
            sq += float(s) * float(s)
        r = math.sqrt(sq / float(hop)) / 32768.0
        rms_lin.append(r)
        rms_db.append(20.0 * math.log10(max(1e-5, r)))

    if not rms_lin:
        return [0.0], [-100.0]

    # Half-wave rectified first derivative emphasizes speech consonants, claps & plosives
    onset: List[float] = [0.0]
    for i in range(1, len(rms_lin)):
        diff = rms_lin[i] - rms_lin[i - 1]
        onset.append(diff if diff > 0.0 else 0.0)
    # Blend 70% transient onset + 30% normalized energy for sustained vocal phrases
    mean_r = sum(rms_lin) / float(len(rms_lin)) or 1e-6
    blended = [0.70 * o + 0.30 * max(0.0, r - 0.5 * mean_r) for o, r in zip(onset, rms_lin)]
    return blended, rms_db


def _normalized_cross_correlation_offset_s(
    ref_env: Sequence[float],
    cand_env: Sequence[float],
    *,
    max_lag_s: float = 15.0,
    envelope_hz: int = ENVELOPE_HZ,
) -> Tuple[float, float]:
    """Compute sub-sample lag `offset_s` (where positive means `cand` started AFTER `ref` and
    must be placed at `+offset_s` on the master timeline, or negative means `cand` started BEFORE
    `ref` and must be trimmed by `-offset_s`) plus peak NCC score in `[0.0, 1.0]`.
    """
    n_ref = len(ref_env)
    n_cand = len(cand_env)
    if n_ref < 8 or n_cand < 8:
        return 0.0, 0.0

    mean_ref = sum(ref_env) / float(n_ref)
    mean_cand = sum(cand_env) / float(n_cand)
    z_ref = [v - mean_ref for v in ref_env]
    z_cand = [v - mean_cand for v in cand_env]

    min_len = min(n_ref, n_cand)
    min_overlap = max(16, int(0.35 * min_len)) if min_len >= 32 else max(8, min_len // 2)
    max_lag = min(int(round(max_lag_s * envelope_hz)), max(1, max(n_ref, n_cand) - min_overlap))
    best_lag = 0
    best_ncc = -1.0
    best_weighted = -1.0
    scores_by_lag: Dict[int, float] = {}

    # lag > 0: ref[t] aligns with cand[t - lag] => cand recording started `lag` steps AFTER ref
    for lag in range(-max_lag, max_lag + 1):
        r_start = max(0, lag)
        c_start = max(0, -lag)
        overlap = min(n_ref - r_start, n_cand - c_start)
        if overlap < min_overlap:
            continue
        num = 0.0
        den_r = 0.0
        den_c = 0.0
        for k in range(overlap):
            rv = z_ref[r_start + k]
            cv = z_cand[c_start + k]
            num += rv * cv
            den_r += rv * rv
            den_c += cv * cv
        denom = math.sqrt(den_r * den_c)
        ncc = (num / denom) if denom > 1e-12 else 0.0
        weighted = ncc * (0.85 + 0.15 * (float(overlap) / float(max(1, min_len))))
        scores_by_lag[lag] = ncc
        if weighted > best_weighted:
            best_weighted = weighted
            best_ncc = ncc
            best_lag = lag

    # Parabolic 3-point sub-sample interpolation around peak
    sub_shift = 0.0
    ym1 = scores_by_lag.get(best_lag - 1)
    yp1 = scores_by_lag.get(best_lag + 1)
    if ym1 is not None and yp1 is not None:
        denom_p = ym1 - 2.0 * best_ncc + yp1
        if abs(denom_p) > 1e-9:
            sub_shift = max(-0.5, min(0.5, 0.5 * (ym1 - yp1) / denom_p))

    offset_s = (float(best_lag) + sub_shift) / float(envelope_hz)
    return round(offset_s, 4), round(max(0.0, min(1.0, best_ncc)), 4)


def _resolve_ff_bin(tool_name: str = "ffmpeg") -> str:
    """Resolve ffmpeg/ffprobe via post_production_engine (including Windows WinGet installs)."""
    try:
        from post_production_engine import resolve_ffmpeg_binary
        found = resolve_ffmpeg_binary(tool_name)
        if found:
            return found
    except Exception:
        pass
    return shutil.which(tool_name) or tool_name


def _radix2_fft_inplace(buf: List[complex], inverse: bool = False) -> None:
    """Pure-stdlib iterative Cooley-Tukey Radix-2 FFT/IFFT fallback (length must be power of 2)."""
    n = len(buf)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            buf[i], buf[j] = buf[j], buf[i]
    length = 2
    sign = 1.0 if inverse else -1.0
    while length <= n:
        ang = sign * 2.0 * math.pi / float(length)
        wlen = complex(math.cos(ang), math.sin(ang))
        half = length >> 1
        for i in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(half):
                u = buf[i + k]
                v = buf[i + k + half] * w
                buf[i + k] = u + v
                buf[i + k + half] = u - v
                w *= wlen
        length <<= 1
    if inverse:
        inv_n = 1.0 / float(n)
        for i in range(n):
            buf[i] *= inv_n


def compute_gcc_phat_lag_s(
    ref_samples: Sequence[int],
    cand_samples: Sequence[int],
    sample_rate_hz: int = PCM_SAMPLE_RATE,
    *,
    max_lag_s: float = 15.0,
    band_low_hz: float = 80.0,
    band_high_hz: float = 4000.0,
) -> Tuple[float, float]:
    """Frequency-domain Generalized Cross-Correlation with Phase Transform (GCC-PHAT).

    Uses `numpy.fft.rfft`/`irfft` (via lazy importlib) when available at full sample rate,
    or a pure-stdlib iterative Cooley-Tukey Radix-2 FFT fallback on decimated 2kHz speech PCM.
    Positive lag means `cand` started AFTER `ref` (must be placed at `+offset_s` on timeline).
    """
    import importlib as _phat_importlib

    if len(ref_samples) < 64 or len(cand_samples) < 64:
        return 0.0, 0.0

    max_in_samples = min(int(32.0 * sample_rate_hz), max(len(ref_samples), len(cand_samples)))
    try:
        np_lib = _phat_importlib.import_module("numpy")
        a = np_lib.asarray(ref_samples[:max_in_samples], dtype=np_lib.float64)
        b = np_lib.asarray(cand_samples[:max_in_samples], dtype=np_lib.float64)
        a = a - float(a.mean())
        b = b - float(b.mean())
        if float(np_lib.std(a)) < 1e-6 or float(np_lib.std(b)) < 1e-6:
            return 0.0, 0.0
        n_fft = 1
        target_len = len(a) + len(b)
        while n_fft < target_len:
            n_fft <<= 1
        A = np_lib.fft.rfft(a, n=n_fft)
        B = np_lib.fft.rfft(b, n=n_fft)
        cross = A * np_lib.conj(B)
        freqs = np_lib.fft.rfftfreq(n_fft, d=1.0 / float(sample_rate_hz))
        mag = np_lib.abs(cross)
        weights = np_lib.where((freqs >= band_low_hz) & (freqs <= band_high_hz), 1.0 / (mag + 1e-9), 0.0)
        cc = np_lib.fft.irfft(cross * weights, n=n_fft)

        max_shift = min(int(round(max_lag_s * sample_rate_hz)), n_fft // 2 - 2)
        pos_slice = cc[: max_shift + 1]
        neg_slice = cc[n_fft - max_shift :]
        cc_window = np_lib.concatenate((neg_slice, pos_slice))
        peak_idx = int(np_lib.argmax(cc_window))
        peak_val = float(cc_window[peak_idx])
        excl_lo = max(0, peak_idx - 25)
        excl_hi = min(len(cc_window), peak_idx + 26)
        side_mask = np_lib.ones(len(cc_window), dtype=bool)
        side_mask[excl_lo:excl_hi] = False
        side_vals = cc_window[side_mask]
        side_std = float(np_lib.std(side_vals)) if side_vals.size > 8 else 1e-6
        side_mean = float(np_lib.mean(side_vals)) if side_vals.size > 8 else 0.0
        psr = (peak_val - side_mean) / max(1e-9, side_std)
        conf = max(0.0, min(1.0, (psr - 3.5) / 14.0))

        sub_shift = 0.0
        if 0 < peak_idx < len(cc_window) - 1:
            ym1 = float(cc_window[peak_idx - 1])
            yp1 = float(cc_window[peak_idx + 1])
            denom_p = ym1 - 2.0 * peak_val + yp1
            if abs(denom_p) > 1e-12:
                sub_shift = max(-0.5, min(0.5, 0.5 * (ym1 - yp1) / denom_p))

        lag_samples = float(peak_idx - max_shift) + sub_shift
        return round(lag_samples / float(sample_rate_hz), 5), round(conf, 4)
    except ImportError:
        pass

    decim = max(1, sample_rate_hz // 2000)
    eff_sr = float(sample_rate_hz) / float(decim)
    lim = min(int(8.0 * sample_rate_hz), max_in_samples)
    a_list = [float(ref_samples[i]) for i in range(0, min(lim, len(ref_samples)), decim)]
    b_list = [float(cand_samples[i]) for i in range(0, min(lim, len(cand_samples)), decim)]
    if len(a_list) < 32 or len(b_list) < 32:
        return 0.0, 0.0
    ma = sum(a_list) / float(len(a_list))
    mb = sum(b_list) / float(len(b_list))
    n_fft = 1
    while n_fft < (len(a_list) + len(b_list)):
        n_fft <<= 1
    buf_a = [complex(v - ma, 0.0) for v in a_list] + [0j] * (n_fft - len(a_list))
    buf_b = [complex(v - mb, 0.0) for v in b_list] + [0j] * (n_fft - len(b_list))
    _radix2_fft_inplace(buf_a, inverse=False)
    _radix2_fft_inplace(buf_b, inverse=False)
    prod: List[complex] = [0j] * n_fft
    for k in range(n_fft):
        fk = (k if k <= n_fft // 2 else n_fft - k) * eff_sr / float(n_fft)
        if band_low_hz <= fk <= min(band_high_hz, eff_sr * 0.48):
            c_val = buf_a[k] * buf_b[k].conjugate()
            mag_v = abs(c_val)
            prod[k] = c_val / (mag_v + 1e-9)
    _radix2_fft_inplace(prod, inverse=True)
    max_shift = min(int(round(max_lag_s * eff_sr)), n_fft // 2 - 2)
    win_vals = [prod[n_fft - max_shift + i].real for i in range(max_shift)] + [prod[i].real for i in range(max_shift + 1)]
    best_i = max(range(len(win_vals)), key=lambda idx: win_vals[idx])
    peak_v = win_vals[best_i]
    side = [win_vals[i] for i in range(len(win_vals)) if abs(i - best_i) > 12]
    s_mean = sum(side) / float(max(1, len(side)))
    s_std = math.sqrt(sum((v - s_mean) ** 2 for v in side) / float(max(1, len(side))))
    psr = (peak_v - s_mean) / max(1e-9, s_std)
    conf = max(0.0, min(1.0, (psr - 3.5) / 14.0))
    sub = 0.0
    if 0 < best_i < len(win_vals) - 1:
        denom_p = win_vals[best_i - 1] - 2.0 * peak_v + win_vals[best_i + 1]
        if abs(denom_p) > 1e-12:
            sub = max(-0.5, min(0.5, 0.5 * (win_vals[best_i - 1] - win_vals[best_i + 1]) / denom_p))
    return round((float(best_i - max_shift) + sub) / eff_sr, 5), round(conf, 4)


def sync_multicam_audio_waveforms(
    camera_paths: Sequence[Union[str, Path]],
    *,
    master_audio_path: Optional[Union[str, Path]] = None,
    camera_roles: Optional[Sequence[str]] = None,
    max_lag_s: float = 15.0,
    max_analyze_s: float = 120.0,
    sync_method: str = "hybrid",
) -> Dict[str, Any]:
    """Synchronize 2..8 camera clips (and optional master recorder WAV) via GCC-PHAT & Onset NCC."""
    if len(camera_paths) < 2:
        raise ValueError("Multicam sync requires at least 2 camera paths.")

    ref_path = Path(master_audio_path).expanduser().resolve() if master_audio_path else Path(camera_paths[0]).expanduser().resolve()
    ref_pcm = _decode_mono_16k_pcm(ref_path, max_duration_s=max_analyze_s)
    ref_onset, ref_rms_db = _compute_onset_and_rms_envelopes(ref_pcm)
    ref_dur_s = round(len(ref_pcm) / float(PCM_SAMPLE_RATE), 3)
    method_norm = str(sync_method or "hybrid").strip().lower()

    default_roles = ("wide_twoshot", "speaker_a_mcu", "speaker_b_mcu", "guest_c_mcu")
    cameras_out: List[Dict[str, Any]] = []
    for idx, raw_cam in enumerate(camera_paths):
        cp = Path(raw_cam).expanduser().resolve()
        role = (
            str(camera_roles[idx])
            if (camera_roles and idx < len(camera_roles))
            else default_roles[idx % len(default_roles)]
        )
        used_method = method_norm
        if cp == ref_path and master_audio_path is None and idx == 0:
            cam_pcm = ref_pcm
            cam_onset, cam_rms_db = ref_onset, ref_rms_db
            offset_s, conf = 0.0, 1.0
        else:
            cam_pcm = _decode_mono_16k_pcm(cp, max_duration_s=max_analyze_s)
            cam_onset, cam_rms_db = _compute_onset_and_rms_envelopes(cam_pcm)
            if method_norm == "gcc_phat":
                offset_s, conf = compute_gcc_phat_lag_s(ref_pcm, cam_pcm, PCM_SAMPLE_RATE, max_lag_s=max_lag_s)
                used_method = "gcc_phat"
            elif method_norm == "onset_ncc":
                offset_s, conf = _normalized_cross_correlation_offset_s(ref_onset, cam_onset, max_lag_s=max_lag_s)
                used_method = "onset_ncc"
            else:
                phat_off, phat_conf = compute_gcc_phat_lag_s(ref_pcm, cam_pcm, PCM_SAMPLE_RATE, max_lag_s=max_lag_s)
                ncc_off, ncc_conf = _normalized_cross_correlation_offset_s(ref_onset, cam_onset, max_lag_s=max_lag_s)
                if phat_conf >= 0.48 and (ncc_conf < 0.55 or abs(phat_off - ncc_off) <= 0.06):
                    offset_s, conf = phat_off, max(phat_conf, ncc_conf)
                    used_method = "gcc_phat"
                else:
                    offset_s, conf = ncc_off, ncc_conf
                    used_method = "onset_ncc"

        dur_s = round(len(cam_pcm) / float(PCM_SAMPLE_RATE), 3)
        timeline_start_s = round(max(0.0, offset_s), 4)
        source_in_trim_s = round(max(0.0, -offset_s), 4)

        bucket_step = max(1, ENVELOPE_HZ // 5)
        buckets_db = [
            round(sum(cam_rms_db[j : j + bucket_step]) / float(len(cam_rms_db[j : j + bucket_step])), 2)
            for j in range(0, len(cam_rms_db), bucket_step)
        ]
        cameras_out.append({
            "camera_id": f"cam_{idx + 1:02d}",
            "role": role,
            "path": str(cp),
            "duration_s": dur_s,
            "offset_to_master_s": offset_s,
            "offset_ms": round(offset_s * 1000.0, 2),
            "timeline_start_s": timeline_start_s,
            "source_in_trim_s": source_in_trim_s,
            "ncc_confidence": conf,
            "sync_method_used": used_method,
            "sync_passed": conf >= 0.45,
            "rms_200ms_db": buckets_db,
        })

    min_conf = min(c["ncc_confidence"] for c in cameras_out)
    return {
        "engine_version": ENGINE_VERSION,
        "valid": all(c["sync_passed"] for c in cameras_out),
        "sync_method": method_norm,
        "reference_master_path": str(ref_path),
        "reference_duration_s": ref_dur_s,
        "camera_count": len(cameras_out),
        "min_ncc_confidence": min_conf,
        "cameras": cameras_out,
    }


def compile_multicam_auto_director_edl(
    sync_report: Dict[str, Any],
    *,
    aspect_ratio: str = "16:9",
    fps: int = 24,
    min_cut_hold_s: float = 1.8,
    max_single_angle_hold_s: float = 7.5,
    establishing_open_s: float = 2.6,
    reaction_cut_s: float = 1.6,
    export_otio_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Compile an anti-whiplash Multicam Podcast / Interview Auto-Director EDL & optional 6-Track OTIO."""
    cameras = list(sync_report.get("cameras") or [])
    if len(cameras) < 2:
        raise ValueError("compile_multicam_auto_director_edl requires >= 2 synced cameras.")

    total_dur_s = min(
        max(1.0, float(sync_report.get("reference_duration_s", 12.0))),
        min(max(1.0, float(c["duration_s"]) - float(c["source_in_trim_s"])) for c in cameras),
    )
    wide_cam = next((c for c in cameras if "wide" in c["role"].lower() or "two" in c["role"].lower()), cameras[0])
    close_cams = [c for c in cameras if c["camera_id"] != wide_cam["camera_id"]] or cameras

    def _energy_at(cam: Dict[str, Any], tl_s: float) -> float:
        local_s = tl_s - float(cam["timeline_start_s"]) + float(cam["source_in_trim_s"])
        b_idx = int(local_s / 0.2)
        arr = cam.get("rms_200ms_db") or [-60.0]
        if 0 <= b_idx < len(arr):
            return float(arr[b_idx])
        return -60.0

    cuts: List[Dict[str, Any]] = []
    cursor = 0.0
    open_dur = min(total_dur_s, max(1.2, float(establishing_open_s)))
    cuts.append({
        "cut_index": 1,
        "camera_id": wide_cam["camera_id"],
        "role": wide_cam["role"],
        "editorial_reason": "establishing_wide_open",
        "tl_start_s": 0.0,
        "tl_end_s": round(open_dur, 3),
        "duration_s": round(open_dur, 3),
        "source_path": wide_cam["path"],
        "source_in_s": round(float(wide_cam["source_in_trim_s"]), 3),
    })
    cursor = open_dur
    active_cam = close_cams[0]
    step_s = max(1.2, float(min_cut_hold_s))
    since_reaction = 0.0

    while cursor < total_dur_s - 0.35:
        rem = total_dur_s - cursor
        win_dur = min(rem, step_s)
        if rem - win_dur < 0.8:
            win_dur = rem

        # Rank close cameras by mean vocal energy across this window
        scored = sorted(
            close_cams,
            key=lambda c: (_energy_at(c, cursor + 0.2) + _energy_at(c, cursor + 0.5 * win_dur)) * 0.5,
            reverse=True,
        )
        dominant = scored[0]
        dom_db = _energy_at(dominant, cursor + 0.2)
        prev_cut = cuts[-1]

        # Insert listener reaction shot or wide breather if single angle held too long
        chosen = dominant
        reason = "active_speaker_mcu"
        if prev_cut["camera_id"] == dominant["camera_id"] and prev_cut["duration_s"] >= max_single_angle_hold_s:
            if len(scored) > 1 and since_reaction >= 5.0:
                chosen = scored[1]
                win_dur = min(rem, max(1.2, float(reaction_cut_s)))
                reason = "listener_reaction_cutaway"
                since_reaction = 0.0
            else:
                chosen = wide_cam
                win_dur = min(rem, 2.2)
                reason = "wide_spatial_reanchor"
        elif dom_db < -42.0 and len(scored) > 1 and since_reaction >= 4.5:
            chosen = scored[1]
            win_dur = min(rem, max(1.2, float(reaction_cut_s)))
            reason = "breath_pause_reaction_shot"
            since_reaction = 0.0

        src_in = float(chosen["source_in_trim_s"]) + max(0.0, cursor - float(chosen["timeline_start_s"]))
        if prev_cut["camera_id"] == chosen["camera_id"]:
            prev_cut["tl_end_s"] = round(cursor + win_dur, 3)
            prev_cut["duration_s"] = round(prev_cut["tl_end_s"] - prev_cut["tl_start_s"], 3)
        else:
            cuts.append({
                "cut_index": len(cuts) + 1,
                "camera_id": chosen["camera_id"],
                "role": chosen["role"],
                "editorial_reason": reason,
                "tl_start_s": round(cursor, 3),
                "tl_end_s": round(cursor + win_dur, 3),
                "duration_s": round(win_dur, 3),
                "source_path": chosen["path"],
                "source_in_s": round(max(0.0, src_in), 3),
            })
        cursor += win_dur
        since_reaction += win_dur
        active_cam = chosen

    # Build CineFlow package representation so all 10 NLE exporters work out of the box
    blocks = [
        {
            "block_id": c["cut_index"],
            "duration_s": c["duration_s"],
            "dialogue_ar": "",
            "shots": [
                {
                    "shot_id": f"MC_{c['cut_index']:03d}",
                    "camera_movement": c["editorial_reason"],
                    "asset_rel_path": c["source_path"],
                    "visual_prompt": f"{c['camera_id']} ({c['role']})",
                }
            ],
        }
        for c in cuts
    ]
    nle_pkg = {
        "title": "CineFlow_Multicam_Switch",
        "project": {
            "title": "CineFlow_Multicam_Switch",
            "aspect_ratio": aspect_ratio,
            "primary_profile": "11_vodcast_edutainment",
            "montage": {"beat_map": {"fps": int(fps), "beats_s": []}},
        },
        "blocks": blocks,
    }
    nle_exports: Optional[Dict[str, Any]] = None
    if export_otio_dir:
        from nle_project_exporters import export_all_nle_bundles
        nle_exports = export_all_nle_bundles(nle_pkg, str(export_otio_dir))

    short_cuts = [c for c in cuts[:-1] if c["duration_s"] < min_cut_hold_s * 0.65]
    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(short_cuts) == 0,
        "aspect_ratio": aspect_ratio,
        "fps": int(fps),
        "total_duration_s": round(cursor, 3),
        "cut_count": len(cuts),
        "anti_whiplash_min_hold_s": min_cut_hold_s,
        "active_last_camera": active_cam["camera_id"],
        "edl_cuts": cuts,
        "nle_package": nle_pkg,
        "nle_exports": nle_exports,
    }


def detect_faces_modern_vision(
    rgb_bytes: bytes,
    width: int,
    height: int,
    *,
    prev_luma: Optional[Sequence[float]] = None,
    t_s: float = 0.0,
    detector_preference: str = "auto",
    yunet_model_path: Optional[Union[str, Path]] = None,
) -> Tuple[Dict[str, Any], List[float]]:
    """v23.0.0 4-Tier Active-Speaker Face & Gaze Vision Detector (pure-stdlib AST, lazy importlib)."""
    import importlib as _shm_importlib

    n_px = width * height
    cur_luma: List[float] = [0.0] * n_px
    for p_i in range(n_px):
        r = rgb_bytes[p_i * 3]
        g = rgb_bytes[p_i * 3 + 1]
        b = rgb_bytes[p_i * 3 + 2]
        cur_luma[p_i] = 0.299 * r + 0.587 * g + 0.114 * b

    prev_buf: List[float] = list(prev_luma) if (prev_luma is not None and len(prev_luma) == n_px) else []

    scene_diff = 0.0
    if prev_buf:
        step = max(1, n_px // 4000)
        samples = range(0, n_px, step)
        scene_diff = sum(abs(cur_luma[i] - prev_buf[i]) for i in samples) / float(max(1, len(samples)))
    is_cut = 1.0 if scene_diff >= 42.0 else 0.0

    def _roi_motion(x0: int, y0: int, x1: int, y1: int) -> float:
        if not prev_buf:
            return 0.0
        xa, xb = max(0, min(width - 1, x0)), max(1, min(width, x1))
        ya, yb = max(0, min(height - 1, y0)), max(1, min(height, y1))
        if xb <= xa or yb <= ya:
            return 0.0
        tot = 0.0
        cnt = 0
        for yy in range(ya, yb):
            row_off = yy * width
            for xx in range(xa, xb):
                tot += abs(cur_luma[row_off + xx] - prev_buf[row_off + xx])
                cnt += 1
        return min(1.0, (tot / float(max(1, cnt))) / 22.0)

    def _dir_from_offset(offset_ratio: float) -> str:
        if offset_ratio >= 0.12:
            return "right"
        if offset_ratio <= -0.12:
            return "left"
        return "center"

    pref = str(detector_preference or "auto").strip().lower()
    cv2_lib = None
    np_lib = None
    if pref != "stdlib":
        try:
            cv2_lib = _shm_importlib.import_module("cv2")
            np_lib = _shm_importlib.import_module("numpy")
        except ImportError:
            cv2_lib = None
            np_lib = None

    # Tier 1: OpenCV FaceDetectorYN (YuNet ONNX) when model file is available
    if cv2_lib is not None and np_lib is not None and pref in ("auto", "yunet", "yunet_onnx") and hasattr(cv2_lib, "FaceDetectorYN"):
        cand_paths = []
        if yunet_model_path:
            cand_paths.append(Path(yunet_model_path))
        env_yn = os.environ.get("CINEFLOW_YUNET_ONNX", "")
        if env_yn:
            cand_paths.append(Path(env_yn))
        cand_paths.append(Path(__file__).resolve().parent.parent / "resources" / "models" / "face_detection_yn_2023mar.onnx")
        yn_file = next((cp for cp in cand_paths if cp.is_file()), None)
        if yn_file is not None:
            try:
                bgr = np_lib.frombuffer(rgb_bytes, dtype=np_lib.uint8).reshape((height, width, 3))[:, :, ::-1].copy()
                det_yn = cv2_lib.FaceDetectorYN.create(str(yn_file), "", (width, height), 0.6, 0.3, 50)
                _, yn_faces = det_yn.detect(bgr)
                if yn_faces is not None and len(yn_faces) > 0:
                    best_item: Optional[Dict[str, Any]] = None
                    best_pri = -1.0
                    for row in yn_faces:
                        fx, fy, fw, fh = float(row[0]), float(row[1]), float(row[2]), float(row[3])
                        re_x, le_x, nose_x = float(row[4]), float(row[6]), float(row[8])
                        rm_x, rm_y, lm_x, lm_y = float(row[10]), float(row[11]), float(row[12]), float(row[13])
                        conf = float(row[14])
                        eye_mid = 0.5 * (re_x + le_x)
                        eye_span = max(4.0, abs(le_x - re_x))
                        nose_offset = (nose_x - eye_mid) / (0.65 * eye_span)
                        gaze = max(0.0, 1.0 - min(1.0, abs(nose_offset)))
                        mx0 = int(min(rm_x, lm_x) - 0.15 * fw)
                        mx1 = int(max(rm_x, lm_x) + 0.15 * fw)
                        my0 = int(min(rm_y, lm_y) - 0.12 * fh)
                        my1 = int(max(rm_y, lm_y) + 0.16 * fh)
                        m_mot = _roi_motion(mx0, my0, mx1, my1)
                        area_n = min(1.0, (fw * fh) / float(max(1, n_px) * 0.18))
                        pri = area_n * 0.32 + gaze * 0.30 + m_mot * 0.38
                        if pri > best_pri:
                            best_pri = pri
                            best_item = {
                                "t_s": t_s,
                                "x_norm": round(max(0.05, min(0.95, (fx + 0.5 * fw) / float(width))), 4),
                                "y_norm": round(max(0.10, min(0.90, (fy + 0.42 * fh) / float(height))), 4),
                                "confidence": round(min(0.99, conf), 4),
                                "scene_cut": is_cut,
                                "gaze_score": round(gaze, 4),
                                "gaze_direction": _dir_from_offset(nose_offset),
                                "mouth_motion_score": round(m_mot, 4),
                                "active_speaker_priority": round(pri, 4),
                                "detector_backend": "yunet_onnx",
                            }
                    if best_item is not None:
                        return best_item, cur_luma
            except Exception:
                pass

    # Tier 2: MediaPipe FaceDetection when installed
    if pref in ("auto", "mediapipe") and np_lib is not None:
        try:
            mp_pkg = _shm_importlib.import_module("mediapipe")
            mp_fd = getattr(getattr(mp_pkg, "solutions", None), "face_detection", None)
            if mp_fd is not None:
                rgb_arr = np_lib.frombuffer(rgb_bytes, dtype=np_lib.uint8).reshape((height, width, 3))
                with mp_fd.FaceDetection(model_selection=1, min_detection_confidence=0.55) as fd:
                    mp_res = fd.process(rgb_arr)
                if mp_res and getattr(mp_res, "detections", None):
                    best_item = None
                    best_pri = -1.0
                    for d_obj in mp_res.detections:
                        bb = d_obj.location_data.relative_bounding_box
                        kps = d_obj.location_data.relative_keypoints
                        fx, fy = bb.xmin * width, bb.ymin * height
                        fw, fh = bb.width * width, bb.height * height
                        gaze = 0.78
                        nose_offset = 0.0
                        if len(kps) >= 4:
                            eye_mid = 0.5 * (kps[0].x + kps[1].x)
                            eye_span = max(0.02, abs(kps[1].x - kps[0].x))
                            nose_offset = (kps[2].x - eye_mid) / (0.65 * eye_span)
                            gaze = max(0.0, 1.0 - min(1.0, abs(nose_offset)))
                        m_mot = _roi_motion(
                            int(fx + 0.22 * fw),
                            int(fy + 0.60 * fh),
                            int(fx + 0.78 * fw),
                            int(fy + 0.95 * fh),
                        )
                        area_n = min(1.0, max(0.02, bb.width * bb.height) / 0.18)
                        conf = float(d_obj.score[0]) if getattr(d_obj, "score", None) else 0.9
                        pri = area_n * 0.32 + gaze * 0.30 + m_mot * 0.38
                        if pri > best_pri:
                            best_pri = pri
                            best_item = {
                                "t_s": t_s,
                                "x_norm": round(max(0.05, min(0.95, bb.xmin + 0.5 * bb.width)), 4),
                                "y_norm": round(max(0.10, min(0.90, bb.ymin + 0.42 * bb.height)), 4),
                                "confidence": round(min(0.99, conf), 4),
                                "scene_cut": is_cut,
                                "gaze_score": round(gaze, 4),
                                "gaze_direction": _dir_from_offset(nose_offset),
                                "mouth_motion_score": round(m_mot, 4),
                                "active_speaker_priority": round(pri, 4),
                                "detector_backend": "mediapipe",
                            }
                    if best_item is not None:
                        return best_item, cur_luma
        except ImportError:
            pass

    # Tier 3: OpenCV Frontal + Profile Cascades with Active-Speaker Mouth-ROI & Gaze Symmetry Scoring
    if cv2_lib is not None and np_lib is not None and pref in ("auto", "opencv", "opencv_haar"):
        arr_gray = np_lib.array(cur_luma, dtype=np_lib.uint8).reshape((height, width))
        cand_boxes: List[Tuple[int, int, int, int, float]] = []
        frontal_p = Path(cv2_lib.data.haarcascades) / "haarcascade_frontalface_default.xml"
        profile_p = Path(cv2_lib.data.haarcascades) / "haarcascade_profileface.xml"
        if frontal_p.is_file():
            fc = cv2_lib.CascadeClassifier(str(frontal_p))
            for (fx, fy, fw, fh) in fc.detectMultiScale(arr_gray, scaleFactor=1.15, minNeighbors=3, minSize=(14, 14)):
                cand_boxes.append((int(fx), int(fy), int(fw), int(fh), 0.92))
        if not cand_boxes and profile_p.is_file():
            pc = cv2_lib.CascadeClassifier(str(profile_p))
            for (fx, fy, fw, fh) in pc.detectMultiScale(arr_gray, scaleFactor=1.15, minNeighbors=3, minSize=(14, 14)):
                cand_boxes.append((int(fx), int(fy), int(fw), int(fh), 0.62))
        if cand_boxes:
            best_item = None
            best_pri = -1.0
            for fx, fy, fw, fh, base_gaze in cand_boxes:
                ey0, ey1 = max(0, fy + int(0.18 * fh)), min(height, fy + int(0.52 * fh))
                ex_mid = fx + fw // 2
                half_w = max(1, fw // 3)
                left_slice = arr_gray[ey0:ey1, max(0, ex_mid - half_w):ex_mid]
                right_slice = arr_gray[ey0:ey1, ex_mid:min(width, ex_mid + half_w)]
                sym_diff = 0.0
                if left_slice.size > 0 and right_slice.size > 0:
                    sym_diff = (float(right_slice.mean()) - float(left_slice.mean())) / 110.0
                sym_pen = min(0.35, abs(sym_diff))
                gaze = max(0.25, round(base_gaze - sym_pen, 4))
                m_mot = _roi_motion(
                    fx + int(0.22 * fw),
                    fy + int(0.62 * fh),
                    fx + int(0.78 * fw),
                    fy + int(0.95 * fh),
                )
                area_n = min(1.0, (fw * fh) / float(max(1, n_px) * 0.18))
                pri = area_n * 0.34 + gaze * 0.26 + m_mot * 0.40
                if pri > best_pri:
                    best_pri = pri
                    cx_norm = max(0.05, min(0.95, (fx + 0.5 * fw) / float(width)))
                    g_dir = _dir_from_offset(0.5 - cx_norm if abs(sym_diff) < 0.08 else sym_diff)
                    best_item = {
                        "t_s": t_s,
                        "x_norm": round(cx_norm, 4),
                        "y_norm": round(max(0.10, min(0.90, (fy + 0.44 * fh) / float(height))), 4),
                        "confidence": 0.95,
                        "scene_cut": is_cut,
                        "gaze_score": round(gaze, 4),
                        "gaze_direction": g_dir,
                        "mouth_motion_score": round(m_mot, 4),
                        "active_speaker_priority": round(pri, 4),
                        "detector_backend": "opencv_haar_active_speaker",
                    }
            if best_item is not None:
                return best_item, cur_luma

    # Tier 4: Pure-Stdlib Dual-Cluster YCbCr Skin Chroma + Active-Speaker Temporal Motion Priority
    bins = [
        {"w": 0.0, "wx": 0.0, "wy": 0.0, "mot_w": 0.0},
        {"w": 0.0, "wx": 0.0, "wy": 0.0, "mot_w": 0.0},
    ]
    for y in range(4, height - 4, 2):
        yn = y / float(height)
        y_prior = 1.28 if (0.14 <= yn <= 0.68) else 0.52
        for x in range(4, width - 4, 2):
            idx = y * width + x
            r = rgb_bytes[idx * 3]
            g = rgb_bytes[idx * 3 + 1]
            b = rgb_bytes[idx * 3 + 2]
            cb = 128.0 - 0.168736 * r - 0.331264 * g + 0.5 * b
            cr = 128.0 + 0.5 * r - 0.418688 * g - 0.081312 * b
            is_skin = (77.0 <= cb <= 127.0 and 133.0 <= cr <= 173.0 and r > 60)
            skin_w = 22.0 if is_skin else 0.0
            mot = abs(cur_luma[idx] - prev_buf[idx]) if prev_buf else 0.0
            contrast_w = max(0.0, abs(cur_luma[idx] - 118.0) * 0.10)
            sal = (mot * 1.85 + skin_w + contrast_w) * y_prior
            if sal > 4.2:
                b_idx = 0 if x < (width // 2) else 1
                bins[b_idx]["w"] += sal
                bins[b_idx]["wx"] += sal * ((x + 0.5) / float(width))
                bins[b_idx]["wy"] += sal * ((y + 0.5) / float(height))
                if is_skin:
                    bins[b_idx]["mot_w"] += mot

    b0, b1 = bins[0], bins[1]
    tot_w = b0["w"] + b1["w"]
    if tot_w > 25.0:
        score0 = b0["w"] * (1.0 + min(1.5, b0["mot_w"] / 140.0))
        score1 = b1["w"] * (1.0 + min(1.5, b1["mot_w"] / 140.0))
        if max(score0, score1) >= 1.35 * min(score0, score1) and max(b0["w"], b1["w"]) > 20.0:
            win = b0 if score0 >= score1 else b1
            cx = max(0.08, min(0.92, win["wx"] / win["w"]))
            cy = max(0.15, min(0.85, win["wy"] / win["w"]))
            m_score = min(1.0, (win["mot_w"] / max(1.0, win["w"])) * 2.2)
        else:
            cx = max(0.08, min(0.92, (b0["wx"] + b1["wx"]) / tot_w))
            cy = max(0.15, min(0.85, (b0["wy"] + b1["wy"]) / tot_w))
            m_score = min(1.0, ((b0["mot_w"] + b1["mot_w"]) / tot_w) * 2.2)
        conf = min(0.89, 0.36 + math.log10(max(1.0, tot_w)) * 0.14)
        gaze_est = round(max(0.35, 1.0 - abs(cx - 0.5) * 0.7), 4)
    else:
        cx, cy, conf, m_score, gaze_est = 0.5, 0.42, 0.25, 0.0, 0.5

    gaze_dir = "right" if cx < 0.38 else ("left" if cx > 0.62 else "center")
    return (
        {
            "t_s": t_s,
            "x_norm": round(cx, 4),
            "y_norm": round(cy, 4),
            "confidence": round(conf, 3),
            "scene_cut": is_cut,
            "gaze_score": round(gaze_est, 4),
            "gaze_direction": gaze_dir,
            "mouth_motion_score": round(m_score, 4),
            "active_speaker_priority": round(conf * 0.5 + gaze_est * 0.2 + m_score * 0.3, 4),
            "detector_backend": "stdlib_ycbcr_active_speaker",
        },
        cur_luma,
    )


def _sample_subject_centroids_ffmpeg(
    video_path: Path,
    *,
    sample_fps: float = 5.0,
    max_duration_s: float = 90.0,
) -> Tuple[int, int, float, List[Dict[str, Any]]]:
    """Detect per-sample Active-Speaker & Gaze centroids via 4-tier `detect_faces_modern_vision`."""
    ffprobe_bin = _resolve_ff_bin("ffprobe")
    pr_info = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,duration:format=duration",
            "-print_format",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    src_w, src_h, dur_s = 1920, 1080, 6.0
    if pr_info.returncode == 0 and pr_info.stdout.strip():
        meta = json.loads(pr_info.stdout)
        streams = meta.get("streams") or [{}]
        src_w = int(streams[0].get("width") or 1920)
        src_h = int(streams[0].get("height") or 1080)
        dur_s = float(
            streams[0].get("duration")
            or (meta.get("format") or {}).get("duration")
            or 6.0
        )
    dur_s = min(max_duration_s, max(0.4, dur_s))

    sw, sh = 160, 90
    ffmpeg_bin = _resolve_ff_bin("ffmpeg")
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-v",
            "error",
            "-t",
            f"{dur_s:.3f}",
            "-i",
            str(video_path),
            "-vf",
            f"fps={sample_fps:.2f},scale={sw}:{sh}:flags=fast_bilinear,format=rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        capture_output=True,
        timeout=60,
        check=False,
    )
    frame_bytes = sw * sh * 3
    raw = proc.stdout
    n_frames = len(raw) // frame_bytes
    if proc.returncode != 0 or n_frames == 0:
        return src_w, src_h, dur_s, [{"t_s": 0.0, "x_norm": 0.5, "y_norm": 0.42, "confidence": 0.5, "scene_cut": 0.0, "gaze_direction": "center"}]

    detections: List[Dict[str, Any]] = []
    prev_luma: List[float] = []
    for f_idx in range(n_frames):
        buf = raw[f_idx * frame_bytes : (f_idx + 1) * frame_bytes]
        t_s = round(f_idx / float(sample_fps), 4)
        det, prev_luma = detect_faces_modern_vision(buf, sw, sh, prev_luma=prev_luma if prev_luma else None, t_s=t_s)
        detections.append(det)

    return src_w, src_h, dur_s, detections


def track_subject_and_smooth_9x16_reframe(
    video_path: Optional[Union[str, Path]] = None,
    *,
    detections: Optional[Sequence[Dict[str, float]]] = None,
    source_width: int = 1920,
    source_height: int = 1080,
    target_width: int = 1080,
    target_height: int = 1920,
    deadzone_norm: float = 0.045,
    max_pan_norm_per_s: float = 0.38,
    process_noise_q: float = 0.008,
    measurement_noise_r: float = 0.065,
) -> Dict[str, Any]:
    """Smooth subject trajectory via 1D Constant-Velocity Kalman + Deadzone Hysteresis and emit
    a jitter-free piecewise-linear FFmpeg `crop` filtergraph for `16:9` / `2.39:1` -> `9:16` reframe.
    """
    if video_path is not None and detections is None:
        vp = Path(video_path).expanduser().resolve()
        source_width, source_height, dur_s, raw_dets = _sample_subject_centroids_ffmpeg(vp)
    else:
        raw_dets = [dict(d) for d in (detections or [{"t_s": 0.0, "x_norm": 0.5, "y_norm": 0.42, "confidence": 0.8}])]
        dur_s = max(0.5, float(raw_dets[-1].get("t_s", 4.0)) if raw_dets else 4.0)

    target_ar = float(target_width) / float(max(1, target_height))
    crop_h = source_height
    crop_w = min(source_width, int(round(crop_h * target_ar)))
    crop_w -= crop_w % 2
    crop_h -= crop_h % 2
    pan_slack_px = max(0, source_width - crop_w)

    # 1D Constant-Velocity Kalman Filter on normalized X center [x, vx]
    x_est = float(raw_dets[0].get("x_norm", 0.5))
    v_est = 0.0
    p00, p01, p10, p11 = 0.04, 0.0, 0.0, 0.04
    anchor_x = x_est
    prev_t = float(raw_dets[0].get("t_s", 0.0))

    smoothed_track: List[Dict[str, Any]] = []
    for idx, det in enumerate(raw_dets):
        t_cur = float(det.get("t_s", idx * 0.2))
        dt = max(0.02, t_cur - prev_t) if idx > 0 else 0.2
        z_x = max(0.05, min(0.95, float(det.get("x_norm", 0.5))))
        conf = max(0.1, min(1.0, float(det.get("confidence", 0.7))))
        is_cut = bool(det.get("scene_cut", 0.0) >= 0.5) or (idx > 0 and abs(z_x - x_est) >= 0.36 and conf >= 0.75)

        if is_cut:
            # Instant tripod snap across hard scene cut (never pan across an edit seam!)
            x_est = z_x
            v_est = 0.0
            anchor_x = z_x
            p00, p01, p10, p11 = 0.03, 0.0, 0.0, 0.03
        else:
            # Predict
            x_pred = x_est + v_est * dt
            p00_p = p00 + dt * (p10 + p01) + dt * dt * p11 + process_noise_q
            p01_p = p01 + dt * p11
            p10_p = p10 + dt * p11
            p11_p = p11 + process_noise_q * 2.0

            # Adaptive measurement noise inversely weighted by confidence
            r_eff = measurement_noise_r / max(0.2, conf)
            s_cov = p00_p + r_eff
            k0 = p00_p / s_cov
            k1 = p10_p / s_cov
            innov = z_x - x_pred

            x_est = max(0.05, min(0.95, x_pred + k0 * innov))
            v_est = max(-max_pan_norm_per_s, min(max_pan_norm_per_s, v_est + k1 * innov))
            p00 = (1.0 - k0) * p00_p
            p01 = (1.0 - k0) * p01_p
            p10 = -k1 * p00_p + p10_p
            p11 = -k1 * p01_p + p11_p

            # Tripod Deadzone Hysteresis: hold virtual camera rock-steady for micro head motion
            delta_anchor = x_est - anchor_x
            if abs(delta_anchor) > deadzone_norm:
                max_step = max_pan_norm_per_s * dt
                desired = x_est - math.copysign(deadzone_norm * 0.5, delta_anchor)
                step = max(-max_step, min(max_step, desired - anchor_x))
                anchor_x = max(0.0, min(1.0, anchor_x + step))

        # Convert normalized subject center to top-left crop_x pixel coordinate
        desired_left = anchor_x * source_width - 0.5 * crop_w
        crop_x_px = int(round(max(0.0, min(float(pan_slack_px), desired_left))))
        smoothed_track.append({
            "t_s": round(t_cur, 3),
            "raw_x_norm": round(z_x, 4),
            "kalman_x_norm": round(x_est, 4),
            "camera_x_norm": round(anchor_x, 4),
            "crop_x_px": crop_x_px,
            "scene_cut": is_cut,
        })
        prev_t = t_cur

    # Compress smoothed trajectory into <= 14 piecewise-linear keyframes (RDP-like simplification)
    keyframes: List[Dict[str, Any]] = [smoothed_track[0]]
    for pt in smoothed_track[1:-1]:
        if pt["scene_cut"] or abs(pt["crop_x_px"] - keyframes[-1]["crop_x_px"]) >= max(6, pan_slack_px // 28):
            keyframes.append(pt)
    if len(smoothed_track) > 1 and keyframes[-1]["t_s"] != smoothed_track[-1]["t_s"]:
        keyframes.append(smoothed_track[-1])
    if len(keyframes) > 14:
        stride = max(1, len(keyframes) // 12)
        keyframes = [keyframes[0]] + keyframes[1:-1:stride][:12] + [keyframes[-1]]

    # Build exact FFmpeg `x` expression
    if pan_slack_px == 0 or len(keyframes) <= 1 or all(k["crop_x_px"] == keyframes[0]["crop_x_px"] for k in keyframes):
        static_x = keyframes[0]["crop_x_px"] if keyframes else (pan_slack_px // 2)
        x_expr = str(static_x)
    else:
        # Nested `if(lt(t, t1), x0 + (x1-x0)*(t-t0)/(t1-t0), ...)`
        expr = str(keyframes[-1]["crop_x_px"])
        for i in range(len(keyframes) - 2, -1, -1):
            k0 = keyframes[i]
            k1 = keyframes[i + 1]
            t0, t1 = float(k0["t_s"]), float(k1["t_s"])
            x0, x1 = int(k0["crop_x_px"]), int(k1["crop_x_px"])
            if k1.get("scene_cut") or abs(t1 - t0) < 1e-4 or x0 == x1:
                seg_expr = str(x0)
            else:
                slope = round((x1 - x0) / (t1 - t0), 3)
                seg_expr = f"({x0}+{slope}*(t-{t0:.3f}))"
            expr = f"if(lt(t,{t1:.3f}),{seg_expr},{expr})"
        x_expr = f"clip({expr},0,{pan_slack_px})"

    vf_filter = (
        f"crop={crop_w}:{crop_h}:x='{x_expr}':y=0,"
        f"scale={target_width}:{target_height}:flags=lanczos,setsar=1"
    )

    raw_jitter = sum(
        abs(smoothed_track[i]["raw_x_norm"] - smoothed_track[i - 1]["raw_x_norm"])
        for i in range(1, len(smoothed_track))
        if not smoothed_track[i]["scene_cut"]
    )
    cam_jitter = sum(
        abs(smoothed_track[i]["camera_x_norm"] - smoothed_track[i - 1]["camera_x_norm"])
        for i in range(1, len(smoothed_track))
        if not smoothed_track[i]["scene_cut"]
    )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "duration_s": round(dur_s, 3),
        "source_resolution": {"width": source_width, "height": source_height},
        "crop_window": {"width": crop_w, "height": crop_h, "pan_slack_px": pan_slack_px},
        "target_resolution": {"width": target_width, "height": target_height},
        "deadzone_norm": deadzone_norm,
        "keyframe_count": len(keyframes),
        "jitter_reduction_ratio": round(1.0 - (cam_jitter / max(1e-6, raw_jitter)), 4) if raw_jitter > 1e-5 else 1.0,
        "ffmpeg_crop_x_expr": x_expr,
        "ffmpeg_vf_filter": vf_filter,
        "keyframes": keyframes,
        "samples_count": len(smoothed_track),
    }


def resolve_word_anchored_stage_scenes(
    words: Sequence[Dict[str, Any]],
    scenes: Sequence[Dict[str, Any]],
    *,
    total_duration_s: float,
    min_speaker_rest_s: float = 2.0,
    no_graphic_before_s: float = 1.5,
    max_graphic_share: float = 0.68,
) -> Dict[str, Any]:
    """Bind visual stage scenes (`FULL_SPEAKER` / `SPLIT_STAGE` / `FULL_STAGE`) to exact spoken
    Arabic/English words (`word` -> timestamp) and audit Calm-Limits (`reels-editor` + CineFlow hybrid).
    """
    norm_words = [
        {
            "word": str(w.get("word") or w.get("text") or "").strip(),
            "start_s": float(w.get("start_s", w.get("program_s", idx * 0.45))),
            "end_s": float(w.get("end_s", float(w.get("start_s", idx * 0.45)) + 0.35)),
        }
        for idx, w in enumerate(words)
        if str(w.get("word") or w.get("text") or "").strip()
    ]

    resolved: List[Dict[str, Any]] = []
    warnings: List[str] = []
    search_from_idx = 0

    for s_idx, sc in enumerate(scenes, start=1):
        anchor_word = str(sc.get("word") or "").strip()
        layout = str(sc.get("layout") or "SPLIT_STAGE").upper()
        if layout not in ("SPLIT_STAGE", "FULL_STAGE", "FULL_SPEAKER"):
            layout = "SPLIT_STAGE"

        matched_start: Optional[float] = None
        if anchor_word:
            tokens = anchor_word.split()
            first_tok = tokens[0]
            for w_i in range(search_from_idx, len(norm_words)):
                if first_tok in norm_words[w_i]["word"] or norm_words[w_i]["word"] in first_tok:
                    matched_start = norm_words[w_i]["start_s"]
                    search_from_idx = w_i + 1
                    break
            if matched_start is None:
                warnings.append(f"scene_{s_idx}: anchor word '{anchor_word}' not found; used fallback start_s.")

        raw_start = matched_start if matched_start is not None else float(sc.get("start_s", max(no_graphic_before_s, s_idx * 3.5)))
        start_s = round(max(0.0, raw_start - 0.08), 3)
        max_dur_cap = 6.0 if layout == "FULL_STAGE" else 9.0
        dur_s = min(max_dur_cap, max(2.0, float(sc.get("duration_s", 3.2))))
        end_s = round(min(total_duration_s, start_s + dur_s), 3)

        if start_s < no_graphic_before_s:
            warnings.append(
                f"scene_{s_idx}: opens at {start_s:.2f}s (< {no_graphic_before_s:.1f}s speaker-first opening rule)."
            )
        if resolved and (start_s - resolved[-1]["end_s"]) < min_speaker_rest_s:
            warnings.append(
                f"scene_{s_idx}: rest gap {start_s - resolved[-1]['end_s']:.2f}s < {min_speaker_rest_s:.1f}s speaker breathing room."
            )

        resolved.append({
            "scene_id": str(sc.get("scene_id") or f"stage_{s_idx:02d}"),
            "layout": layout,
            "anchor_word": anchor_word,
            "title_ar": str(sc.get("title_ar") or anchor_word or f"مشهد {s_idx}"),
            "visual_action": str(sc.get("visual_action") or "animated_vector_stage"),
            "objects": list(sc.get("objects") or ["icon_card", "flow_arrow"]),
            "start_s": start_s,
            "end_s": end_s,
            "duration_s": round(max(0.1, end_s - start_s), 3),
        })

    graphic_dur = sum(r["duration_s"] for r in resolved if r["layout"] != "FULL_SPEAKER")
    share = graphic_dur / max(1.0, float(total_duration_s))
    if share > max_graphic_share:
        warnings.append(f"total_graphic_share={share:.2f} exceeds calm ceiling {max_graphic_share:.2f}.")

    return {
        "valid": len(warnings) == 0,
        "total_duration_s": round(float(total_duration_s), 3),
        "graphic_share": round(share, 3),
        "scene_count": len(resolved),
        "scenes": resolved,
        "calm_warnings": warnings,
    }


def build_live_video_web_nle_studio(
    output_dir: Union[str, Path],
    *,
    package: Optional[Dict[str, Any]] = None,
    video_sources: Optional[Sequence[str]] = None,
    audio_source: Optional[str] = None,
    words: Optional[Sequence[Dict[str, Any]]] = None,
    stage_scenes: Optional[Sequence[Dict[str, Any]]] = None,
    aspect_ratio: str = "9:16",
    title: str = "CineFlow Live Video Web NLE v22.0",
) -> Dict[str, Any]:
    """Materialize a real HTML5 `<video>` + WebAudio PCM Waveform + Word-Anchored Stage NLE (`live_video_nle.html`
    + `plan.json` + `serve_live_nle.py`) that plays actual local video files, edits Arabic captions/hot-words,
    splits/trims non-destructively, and exports `.otio` & `plan.json`.
    """
    out_root = Path(output_dir).expanduser().resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    pkg = package or {
        "project": {"title": title, "aspect_ratio": aspect_ratio, "fps": 30},
        "blocks": [
            {"block_id": 1, "duration_s": 4.0, "shots": [{"dialogue_ar": "البداية القوية تخطف انتباه المشاهد فوراً", "asset_rel_path": (video_sources[0] if video_sources else "shot_01.mp4")}]},
            {"block_id": 2, "duration_s": 4.5, "shots": [{"dialogue_ar": "ثم يظهر المشهد التوضيحي مربوطاً بالكلمة المنطوقة", "asset_rel_path": (video_sources[1] if (video_sources and len(video_sources) > 1) else (video_sources[0] if video_sources else "shot_02.mp4"))}]},
        ],
    }

    proj = pkg.get("project") or {}
    eff_aspect = str(proj.get("aspect_ratio") or aspect_ratio)
    eff_title = str(proj.get("title") or title)

    clips: List[Dict[str, Any]] = []
    auto_words: List[Dict[str, Any]] = []
    cursor = 0.0
    for idx, blk in enumerate(pkg.get("blocks") or [], start=1):
        dur_s = float(blk.get("duration_s", 4.0) or 4.0)
        sh = (blk.get("shots") or [{}])[0]
        src = str(sh.get("asset_rel_path") or blk.get("asset_path") or (video_sources[(idx - 1) % len(video_sources)] if video_sources else f"assets/shot_{idx:02d}.mp4"))
        line = str(sh.get("dialogue_ar") or blk.get("dialogue_ar") or "").strip()
        cid = f"clip_{idx:02d}"
        clips.append({
            "id": cid,
            "src": src,
            "in_s": 0.0,
            "dur_s": round(dur_s, 3),
            "layout": "FULL_SPEAKER" if idx == 1 else "SPLIT_STAGE",
            "zoom": 1.0 if idx % 2 == 1 else 1.08,
            "j_l_offset_s": 0.0,
            "caption_ar": line,
        })
        toks = line.split()
        for w_i, tok in enumerate(toks):
            ws = round(cursor + (w_i / max(1, len(toks))) * dur_s * 0.88, 3)
            auto_words.append({"word": tok, "start_s": ws, "end_s": round(ws + 0.32, 3), "hot": w_i == 0})
        cursor += dur_s

    eff_words = list(words) if words is not None else auto_words
    default_stage = list(stage_scenes) if stage_scenes is not None else (
        [{"word": eff_words[min(4, len(eff_words) - 1)]["word"], "layout": "SPLIT_STAGE", "title_ar": "تحليل بصري حي", "objects": ["laptop", "arrow", "metric"]}]
        if eff_words
        else []
    )
    stage_resolved = resolve_word_anchored_stage_scenes(
        eff_words, default_stage, total_duration_s=max(3.0, cursor),
    )

    plan_doc: Dict[str, Any] = {
        "schema": "cineflow-live-video-nle/v22.0",
        "title": eff_title,
        "aspect_ratio": eff_aspect,
        "audio_master": audio_source or "",
        "total_duration_s": round(cursor, 3),
        "safe_zone": (
            {"x": [90, 930], "y": [240, 1500], "canvas": [1080, 1920]}
            if eff_aspect == "9:16"
            else ({"x": [140, 1908], "y": [64, 794], "canvas": [2048, 858]} if eff_aspect == "2.39:1" else {"x": [160, 1760], "y": [90, 940], "canvas": [1920, 1080]})
        ),
        "clips": clips,
        "words": eff_words,
        "stage_scenes": stage_resolved["scenes"],
        "calm_warnings": stage_resolved["calm_warnings"],
    }

    plan_path = out_root / "plan.json"
    plan_path.write_text(json.dumps(plan_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    esc_title = html.escape(eff_title)
    plan_inline = json.dumps(plan_doc, ensure_ascii=False)
    html_doc = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{esc_title} — CineFlow Live Video Web NLE v22.0</title>
<style>
  :root {{ --bg:#060913; --panel:#0f172a; --border:#1e293b; --acc:#f59e0b; --acc2:#38bdf8; --fg:#f8fafc; --mut:#94a3b8; }}
  * {{ box-sizing:border-box; font-family:"IBM Plex Sans Arabic","Cairo",system-ui,sans-serif; }}
  body {{ margin:0; background:var(--bg); color:var(--fg); display:grid; grid-template-rows:auto 1fr auto; height:100vh; overflow:hidden; }}
  header {{ padding:10px 18px; background:var(--panel); border-bottom:1px solid var(--border); display:flex; justify-content:space-between; align-items:center; gap:10px; }}
  .pill {{ background:#1e293b; color:var(--acc); padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700; }}
  main {{ display:grid; grid-template-columns:310px 1fr 310px; gap:12px; padding:12px; overflow:hidden; }}
  .panel {{ background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:12px; overflow:auto; }}
  .viewport-wrap {{ display:grid; place-items:center; background:#020617; border:1px solid var(--border); border-radius:14px; position:relative; overflow:hidden; }}
  .stage-frame {{ position:relative; width:360px; aspect-ratio:9/16; background:#050811; border-radius:12px; overflow:hidden; box-shadow:0 20px 55px rgba(0,0,0,.65); }}
  .stage-frame.wide {{ width:640px; aspect-ratio:16/9; }}
  .stage-frame.scope {{ width:680px; aspect-ratio:2048/858; }}
  video#liveVideo {{ width:100%; height:100%; object-fit:cover; display:block; transition:transform 0.18s ease-out; }}
  .split-top video#liveVideo {{ height:52%; }}
  #vectorStage {{ position:absolute; left:0; right:0; bottom:0; height:48%; background:linear-gradient(180deg,#0f172a,#020617); border-top:2px solid var(--acc); display:none; place-items:center; padding:14px; text-align:center; }}
  #vectorStage.full {{ top:0; height:100%; background:rgba(6,9,19,0.92); backdrop-filter:blur(10px); }}
  #liveCaption {{ position:absolute; left:8%; right:8%; bottom:19%; text-align:center; font-size:22px; font-weight:800; color:#fff; text-shadow:0 3px 14px rgba(0,0,0,.92); pointer-events:none; line-height:1.45; }}
  #safeOverlay {{ position:absolute; inset:0; border:1px dashed rgba(56,189,248,.65); pointer-events:none; }}
  footer {{ background:var(--panel); border-top:1px solid var(--border); padding:10px 16px; display:grid; gap:8px; }}
  .track-row {{ display:flex; gap:6px; overflow-x:auto; padding:4px 0; }}
  .clip-item {{ padding:8px 10px; border-radius:10px; background:#1e293b; border:2px solid #334155; cursor:pointer; min-width:120px; }}
  .clip-item.active {{ border-color:var(--acc); background:#27272a; }}
  .stage-chip {{ padding:5px 10px; border-radius:8px; background:rgba(56,189,248,.16); border:1px solid var(--acc2); font-size:12px; }}
  button, select, input {{ background:#1e293b; color:var(--fg); border:1px solid #334155; border-radius:8px; padding:6px 10px; cursor:pointer; font-size:13px; }}
  button.primary {{ background:var(--acc); color:#000; font-weight:800; border-color:var(--acc); }}
  canvas#waveCanvas {{ width:100%; height:44px; background:#020617; border-radius:8px; border:1px solid var(--border); }}
</style>
</head>
<body>
<header>
  <div><strong>🎬 {esc_title}</strong> <span class="pill">Live HTML5 Video + Waveform + Word-Anchored Stage</span></div>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    <label style="font-size:12px;background:#1e293b;padding:6px 10px;border-radius:8px;cursor:pointer">📂 ربط ملفات فيديو محلية <input type="file" id="localFiles" accept="video/*,audio/*" multiple style="display:none" onchange="bindLocalMedia(this.files)"/></label>
    <button onclick="toggleSafe()">شبكة الأمان</button>
    <button onclick="saveToServer()">💾 حفظ الخطة</button>
    <button class="primary" onclick="downloadOtioAndPlan()">تصدير plan.json + OTIO</button>
  </div>
</header>
<main>
  <section class="panel">
    <h4 style="margin:0 0 10px">خصائص اللقطة والوضع البصري</h4>
    <div id="inspector"></div>
    <h4 style="margin:14px 0 8px">المشاهد المربوطة بالكلمات (Stage)</h4>
    <div id="stageList" style="display:grid;gap:6px"></div>
  </section>
  <section class="viewport-wrap">
    <div id="stageFrame" class="stage-frame">
      <video id="liveVideo" playsinline preload="metadata"></video>
      <div id="vectorStage"></div>
      <div id="liveCaption"></div>
      <div id="safeOverlay"></div>
    </div>
  </section>
  <section class="panel">
    <h4 style="margin:0 0 10px">النص المنطوق والكلمات البارزة</h4>
    <div id="wordsEditor" style="display:grid;gap:6px"></div>
  </section>
</main>
<footer>
  <div style="display:flex;gap:8px;align-items:center">
    <button class="primary" id="playBtn" onclick="togglePlay()">▶ تشغيل الفيديو الحي</button>
    <input type="range" id="scrubber" min="0" max="10" step="0.02" value="0" style="flex:1" oninput="seekProgram(this.value)"/>
    <span id="clock">0.00s</span>
    <button onclick="bladeClip()">✂️ قص عند المؤشر</button>
    <button onclick="undoState()">↩ تراجع</button>
  </div>
  <canvas id="waveCanvas" width="1200" height="44"></canvas>
  <div class="track-row" id="clipsTrack"></div>
</footer>
<script>
let PLAN = {plan_inline};
let historyStack = [];
let playhead = 0, isPlaying = false, activeIdx = 0, showSafe = true, raf = null, lastTick = 0;
const blobMap = {{}};
const videoEl = document.getElementById('liveVideo');
const frameEl = document.getElementById('stageFrame');
if (PLAN.aspect_ratio === '16:9') frameEl.classList.add('wide');
if (PLAN.aspect_ratio === '2.39:1') frameEl.classList.add('scope');

function totalDuration() {{ return Math.max(0.5, PLAN.clips.reduce((s, c) => s + c.dur_s, 0)); }}
function pushHistory() {{ historyStack.push(JSON.stringify(PLAN)); if (historyStack.length > 40) historyStack.shift(); }}
function undoState() {{ if (historyStack.length) {{ PLAN = JSON.parse(historyStack.pop()); syncUI(); }} }}
function toggleSafe() {{ showSafe = !showSafe; document.getElementById('safeOverlay').style.display = showSafe ? 'block' : 'none'; }}

async function bindLocalMedia(fileList) {{
  for (const f of fileList) {{
    blobMap[f.name] = URL.createObjectURL(f);
    if (f.type.startsWith('video/') || f.type.startsWith('audio/')) await drawWaveformFromFile(f);
  }}
  PLAN.clips.forEach((c, i) => {{
    const base = c.src.split(/[\\\\/]/).pop();
    if (blobMap[base]) c.blobUrl = blobMap[base];
    else if (fileList[i]) c.blobUrl = URL.createObjectURL(fileList[i]);
  }});
  loadClipIntoPlayer(activeIdx, 0);
  syncUI();
}}

async function drawWaveformFromFile(file) {{
  try {{
    const ctxA = new (window.AudioContext || window.webkitAudioContext)();
    const buf = await file.arrayBuffer();
    const audioBuf = await ctxA.decodeAudioData(buf);
    const data = audioBuf.getChannelData(0);
    const cv = document.getElementById('waveCanvas'), g = cv.getContext('2d');
    g.clearRect(0, 0, cv.width, cv.height);
    g.fillStyle = '#38bdf8';
    const step = Math.max(1, Math.floor(data.length / cv.width));
    for (let x = 0; x < cv.width; x++) {{
      let peak = 0;
      for (let j = 0; j < step; j++) peak = Math.max(peak, Math.abs(data[x * step + j] || 0));
      const h = Math.max(2, peak * cv.height);
      g.fillRect(x, (cv.height - h) / 2, 1, h);
    }}
  }} catch (_e) {{}}
}}

function clipAtTime(t) {{
  let acc = 0;
  for (let i = 0; i < PLAN.clips.length; i++) {{
    const c = PLAN.clips[i];
    if (t >= acc && t < acc + c.dur_s) return {{ idx: i, clip: c, localT: c.in_s + (t - acc), startT: acc }};
    acc += c.dur_s;
  }}
  const last = PLAN.clips[PLAN.clips.length - 1];
  return {{ idx: PLAN.clips.length - 1, clip: last, localT: last ? last.in_s : 0, startT: Math.max(0, acc - (last ? last.dur_s : 0)) }};
}}

function loadClipIntoPlayer(idx, localT) {{
  const c = PLAN.clips[idx];
  if (!c) return;
  const targetSrc = c.blobUrl || c.src;
  if (videoEl.dataset.activeSrc !== targetSrc) {{
    videoEl.dataset.activeSrc = targetSrc;
    videoEl.src = targetSrc;
  }}
  try {{ if (Math.abs(videoEl.currentTime - localT) > 0.12) videoEl.currentTime = localT; }} catch (_e) {{}}
  videoEl.style.transform = `scale(${{c.zoom || 1.0}})`;
}}

function updateViewport() {{
  const hit = clipAtTime(playhead);
  if (hit.idx !== activeIdx) {{ activeIdx = hit.idx; syncTrackHighlight(); }}
  loadClipIntoPlayer(hit.idx, hit.localT);

  const activeStage = PLAN.stage_scenes.find(s => playhead >= s.start_s && playhead <= s.end_s);
  const vs = document.getElementById('vectorStage');
  const layout = activeStage ? activeStage.layout : (hit.clip ? hit.clip.layout : 'FULL_SPEAKER');
  frameEl.classList.toggle('split-top', layout === 'SPLIT_STAGE');
  if (layout === 'SPLIT_STAGE' || layout === 'FULL_STAGE') {{
    vs.style.display = 'grid';
    vs.classList.toggle('full', layout === 'FULL_STAGE');
    const title = activeStage ? activeStage.title_ar : (hit.clip ? hit.clip.caption_ar : '');
    vs.innerHTML = `<div><div style="color:#f59e0b;font-weight:800;font-size:18px">${{title}}</div><div style="color:#94a3b8;font-size:12px;margin-top:6px">ربط تلقائي بالكلمة: ${{activeStage ? activeStage.anchor_word : 'مباشر'}}</div></div>`;
  }} else {{
    vs.style.display = 'none';
  }}

  const activeWord = PLAN.words.find(w => playhead >= w.start_s && playhead <= w.end_s + 0.18);
  document.getElementById('liveCaption').innerHTML = hit.clip
    ? hit.clip.caption_ar.split(' ').map(tok => {{
        const isNow = activeWord && tok === activeWord.word;
        return `<span style="padding:2px 6px;border-radius:6px;background:${{isNow ? '#f59e0b' : 'transparent'}};color:${{isNow ? '#000' : '#fff'}}">${{tok}}</span>`;
      }}).join(' ')
    : '';
  document.getElementById('clock').textContent = `${{playhead.toFixed(2)}}s / ${{totalDuration().toFixed(2)}}s`;
  document.getElementById('scrubber').value = playhead;
}}

function togglePlay() {{
  isPlaying = !isPlaying;
  document.getElementById('playBtn').textContent = isPlaying ? '⏸ إيقاف' : '▶ تشغيل الفيديو الحي';
  if (isPlaying) {{ videoEl.play().catch(()=>{{}}); lastTick = performance.now(); raf = requestAnimationFrame(tick); }}
  else {{ videoEl.pause(); cancelAnimationFrame(raf); }}
}}
function tick(now) {{
  if (!isPlaying) return;
  playhead += (now - lastTick) / 1000; lastTick = now;
  if (playhead >= totalDuration()) playhead = 0;
  updateViewport();
  raf = requestAnimationFrame(tick);
}}
function seekProgram(v) {{ playhead = parseFloat(v) || 0; updateViewport(); }}

function bladeClip() {{
  const hit = clipAtTime(playhead);
  const c = hit.clip;
  const rel = playhead - hit.startT;
  if (!c || rel < 0.25 || rel > c.dur_s - 0.25) return;
  pushHistory();
  const right = JSON.parse(JSON.stringify(c));
  c.dur_s = +rel.toFixed(3);
  right.id = c.id + '_b';
  right.in_s = +(c.in_s + rel).toFixed(3);
  right.dur_s = +(right.dur_s - rel).toFixed(3);
  right.zoom = c.zoom === 1.0 ? 1.08 : 1.0;
  PLAN.clips.splice(hit.idx + 1, 0, right);
  syncUI();
}}

function syncTrackHighlight() {{
  document.querySelectorAll('.clip-item').forEach((el, i) => el.classList.toggle('active', i === activeIdx));
}}

function syncUI() {{
  document.getElementById('scrubber').max = totalDuration().toFixed(2);
  const tr = document.getElementById('clipsTrack');
  tr.innerHTML = '';
  PLAN.clips.forEach((c, i) => {{
    const d = document.createElement('div');
    d.className = 'clip-item' + (i === activeIdx ? ' active' : '');
    d.style.flex = String(Math.max(1, c.dur_s));
    d.innerHTML = `<strong>${{c.id}}</strong><br/><small>${{c.layout}} · ${{c.dur_s.toFixed(2)}}s · ${{c.zoom}}x</small>`;
    d.onclick = () => {{ activeIdx = i; syncUI(); }};
    tr.appendChild(d);
  }});
  const c = PLAN.clips[activeIdx] || PLAN.clips[0];
  if (c) {{
    document.getElementById('inspector').innerHTML = `
      <label>المصدر:</label><input value="${{c.src}}" onchange="pushHistory();PLAN.clips[${{activeIdx}}].src=this.value;syncUI()" style="width:100%;margin:4px 0 10px"/>
      <label>وضع الشاشة:</label>
      <select onchange="pushHistory();PLAN.clips[${{activeIdx}}].layout=this.value;updateViewport()" style="width:100%;margin:4px 0 10px">
        ${{['FULL_SPEAKER','SPLIT_STAGE','FULL_STAGE'].map(m => `<option value="${{m}}" ${{c.layout===m?'selected':''}}>${{m}}</option>`).join('')}}
      </select>
      <label>المدة (ثانية):</label><input type="number" step="0.2" min="0.4" value="${{c.dur_s}}" onchange="pushHistory();PLAN.clips[${{activeIdx}}].dur_s=Math.max(0.4,parseFloat(this.value)||2);syncUI()" style="width:100%;margin:4px 0 10px"/>
      <label>النص العربي للقطة:</label><input value="${{c.caption_ar}}" onchange="pushHistory();PLAN.clips[${{activeIdx}}].caption_ar=this.value;updateViewport()" style="width:100%;margin:4px 0 10px"/>
    `;
  }}
  document.getElementById('stageList').innerHTML = PLAN.stage_scenes.map((s, idx) =>
    `<div class="stage-chip">🎬 <strong>${{s.title_ar}}</strong> (${{s.start_s}}s–${{s.end_s}}s) · كلمة: <code>${{s.anchor_word}}</code></div>`
  ).join('');
  document.getElementById('wordsEditor').innerHTML = PLAN.words.slice(0, 30).map((w, i) =>
    `<div style="display:flex;gap:6px"><input value="${{w.word}}" style="flex:1" onchange="PLAN.words[${{i}}].word=this.value;updateViewport()"/><span style="font-size:11px;color:#94a3b8">${{w.start_s}}s</span></div>`
  ).join('');
  updateViewport();
}}

async function saveToServer() {{
  try {{
    const res = await fetch('/api/save', {{ method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify(PLAN, null, 2) }});
    if (res.ok) alert('تم حفظ التعديلات مباشرة في plan.json!');
    else downloadOtioAndPlan();
  }} catch (_e) {{ downloadOtioAndPlan(); }}
}}

function downloadOtioAndPlan() {{
  const blob = new Blob([JSON.stringify(PLAN, null, 2)], {{ type:'application/json' }});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'plan.json'; a.click();
}}
syncUI();
</script>
</body>
</html>
"""
    html_path = out_root / "live_video_nle.html"
    html_path.write_text(html_doc, encoding="utf-8")

    server_py = out_root / "serve_live_nle.py"
    server_py.write_text(
        "#!/usr/bin/env python3\n"
        "import sys\n"
        f"sys.path.insert(0, {str(_SCRIPTS_DIR)!r})\n"
        "from smart_human_montage_and_live_nle import serve_live_video_nle_http\n"
        f"serve_live_video_nle_http({str(out_root)!r}, port=4173)\n",
        encoding="utf-8",
    )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "html_editor_path": str(html_path),
        "plan_json_path": str(plan_path),
        "server_script_path": str(server_py),
        "default_url": "http://127.0.0.1:4173/live_video_nle.html",
        "clip_count": len(clips),
        "word_count": len(eff_words),
        "stage_scene_count": len(stage_resolved["scenes"]),
        "calm_warnings": stage_resolved["calm_warnings"],
    }


def serve_live_video_nle_http(studio_dir: Union[str, Path], *, port: int = 4173) -> None:
    """Serve `live_video_nle.html` and local media files with `/api/save` persistence."""
    root = Path(studio_dir).expanduser().resolve()

    class _Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, directory=str(root), **kwargs)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/save":
                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length).decode("utf-8")
                loaded = json.loads(body)
                (root / "plan.json").write_text(json.dumps(loaded, ensure_ascii=False, indent=2), encoding="utf-8")
                resp = json.dumps({"saved": True, "path": str(root / "plan.json")}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
                return
            self.send_error(404)

    with http.server.ThreadingHTTPServer(("127.0.0.1", int(port)), _Handler) as httpd:
        print(f"المحرّر الحي شغّال: http://127.0.0.1:{port}/live_video_nle.html")
        httpd.serve_forever()


def _build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="CineFlow v23.0.0 Smart Human Montage (Multicam Sync, Kalman 9:16 Face Reframe & Live Video Web NLE)."
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_mc = sub.add_parser("multicam", help="Sync 2..8 camera angles by GCC-PHAT / Onset NCC & compile auto-switched EDL/OTIO")
    p_mc.add_argument("--cameras", nargs="+", required=True, help="Paths to 2+ camera video/audio files")
    p_mc.add_argument("--master-audio", default=None, help="Optional external master recorder WAV")
    p_mc.add_argument("--roles", nargs="*", default=None)
    p_mc.add_argument("--sync-method", default="hybrid", choices=["hybrid", "gcc_phat", "onset_ncc"])
    p_mc.add_argument("--aspect-ratio", default="16:9")
    p_mc.add_argument("--fps", type=int, default=24)
    p_mc.add_argument("--min-hold", type=float, default=1.8)
    p_mc.add_argument("--export-nle-dir", default=None)
    p_mc.add_argument("--out", default=None)

    p_rf = sub.add_parser("smart-reframe", help="Kalman + Deadzone dynamic 9:16 subject/face tracking reframe filtergraph")
    p_rf.add_argument("--video", required=True, help="Input 16:9 or 2.39:1 video clip")
    p_rf.add_argument("--deadzone", type=float, default=0.045)
    p_rf.add_argument("--out", default=None)

    p_nle = sub.add_parser("live-nle", help="Build real HTML5 <video> + waveform + word-anchored stage Web NLE")
    p_nle.add_argument("--out-dir", required=True)
    p_nle.add_argument("--package", default=None)
    p_nle.add_argument("--videos", nargs="*", default=None)
    p_nle.add_argument("--aspect-ratio", default="9:16")
    p_nle.add_argument("--title", default="CineFlow Live Video Web NLE v22.0")

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_cli().parse_args(list(argv) if argv is not None else None)
    if args.command == "multicam":
        sync_res = sync_multicam_audio_waveforms(
            args.cameras, master_audio_path=args.master_audio, camera_roles=args.roles, sync_method=args.sync_method,
        )
        edl_res = compile_multicam_auto_director_edl(
            sync_res,
            aspect_ratio=args.aspect_ratio,
            fps=args.fps,
            min_cut_hold_s=args.min_hold,
            export_otio_dir=args.export_nle_dir,
        )
        payload = {"sync": sync_res, "multicam_edl": edl_res, "valid": sync_res["valid"] and edl_res["valid"]}
        txt = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if payload["valid"] else 1

    if args.command == "smart-reframe":
        res = track_subject_and_smooth_9x16_reframe(args.video, deadzone_norm=args.deadzone)
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
        print(txt)
        return 0

    if args.command == "live-nle":
        pkg = json.loads(Path(args.package).read_text(encoding="utf-8")) if args.package else None
        res = build_live_video_web_nle_studio(
            args.out_dir, package=pkg, video_sources=args.videos, aspect_ratio=args.aspect_ratio, title=args.title,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
