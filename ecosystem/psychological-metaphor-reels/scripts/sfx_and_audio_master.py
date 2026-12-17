#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pure-Stdlib 48 kHz Stereo SFX Synth (12 Interactive Cues), Energetic Domain Music Bed (98-138 BPM),
Lossless PCM Summing (Zero 1/N Attenuation), Optional `--vo` Ducking & Notch EQ, and
EBU R128 2-Pass Master (`-14.4 LUFS +-0.2 LU`, `True Peak <= -1.5 dBTP` via `alimiter=limit=0.758:level=false`).
"""

from __future__ import annotations

import array
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_catalog import get_domain  # noqa: E402

SAMPLE_RATE = 48000
CHANNELS = 2
SAMPLE_WIDTH = 2  # 16-bit PCM

SUPPORTED_SFX: Tuple[str, ...] = (
    "whoosh_fast",
    "whoosh_heavy",
    "ui_tick",
    "hud_lock",
    "pop_bright",
    "counter_tick_burst",
    "riser_tension",
    "sub_impact",
    "paper_snap",
    "shutter_click",
    "chime_reveal",
    "glitch_zap",
)

SFX_DURATIONS_S: Dict[str, float] = {
    "whoosh_fast": 0.28,
    "whoosh_heavy": 0.48,
    "ui_tick": 0.06,
    "hud_lock": 0.18,
    "pop_bright": 0.12,
    "counter_tick_burst": 0.60,
    "riser_tension": 1.10,
    "sub_impact": 1.15,
    "paper_snap": 0.14,
    "shutter_click": 0.10,
    "chime_reveal": 0.45,
    "glitch_zap": 0.18,
}

_KEY_ROOT_HZ: Dict[str, float] = {
    "C": 65.41,
    "C#": 69.30,
    "D": 73.42,
    "D#": 77.78,
    "E": 82.41,
    "F": 87.31,
    "F#": 92.50,
    "G": 49.00,
    "G#": 51.91,
    "A": 55.00,
    "A#": 58.27,
    "B": 61.74,
}


def _root_freq_from_key(key_str: str) -> float:
    m = re.match(r"^\s*([A-G]#?)", str(key_str or "D"))
    note = m.group(1) if m else "D"
    return _KEY_ROOT_HZ.get(note, 73.42)


def _float_stereo_to_pcm16(left: Sequence[float], right: Sequence[float]) -> bytes:
    n = min(len(left), len(right))
    interleaved = array.array("h", [0]) * (n * 2)
    for i in range(n):
        lv = left[i]
        rv = right[i]
        if lv > 1.0:
            lv = 1.0
        elif lv < -1.0:
            lv = -1.0
        if rv > 1.0:
            rv = 1.0
        elif rv < -1.0:
            rv = -1.0
        interleaved[2 * i] = int(lv * 32767.0)
        interleaved[2 * i + 1] = int(rv * 32767.0)
    return interleaved.tobytes()


def write_stereo_wav(path: Union[str, Path], left: Sequence[float], right: Sequence[float], sample_rate: int = SAMPLE_RATE) -> Path:
    """Write normalized float stereo channels `[-1.0, 1.0]` to a 16-bit PCM WAV file."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm = _float_stereo_to_pcm16(left, right)
    wf: Any = wave.open(str(out), "wb")
    with wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(SAMPLE_WIDTH)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm)
    return out


def read_stereo_wav(path: Union[str, Path]) -> Tuple[List[float], List[float], int]:
    """Read a 16-bit PCM WAV file into `(left, right, sample_rate)` float lists."""
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        frames = wf.readframes(wf.getnframes())
    if sw != 2:
        raise ValueError(f"Expected 16-bit PCM WAV, got sample width {sw} in {path}")
    arr = array.array("h")
    arr.frombytes(frames)
    scale = 1.0 / 32768.0
    if ch == 1:
        mono = [s * scale for s in arr]
        return list(mono), list(mono), sr
    left = [arr[i] * scale for i in range(0, len(arr), ch)]
    right = [arr[i + 1] * scale for i in range(0, len(arr), ch)]
    return left, right, sr


def synthesize_sfx_samples(name: str, sample_rate: int = SAMPLE_RATE) -> Tuple[List[float], List[float]]:
    """Synthesize a 48 kHz stereo SFX buffer in pure Python stdlib."""
    key = str(name or "").strip().lower()
    if key not in SFX_DURATIONS_S:
        raise ValueError(f"Unsupported SFX {name!r}. Supported: {', '.join(SUPPORTED_SFX)}")

    dur = SFX_DURATIONS_S[key]
    n = int(round(dur * sample_rate))
    left = [0.0] * n
    right = [0.0] * n
    rng = random.Random(zlib.crc32(key.encode("utf-8")) & 0xFFFFFFFF)
    two_pi = 2.0 * math.pi

    if key in ("whoosh_fast", "whoosh_heavy"):
        bp_l = 0.0
        bp_r = 0.0
        lp_l = 0.0
        lp_r = 0.0
        base_cut = 0.14 if key == "whoosh_fast" else 0.08
        amp = 0.65 if key == "whoosh_fast" else 0.78
        for i in range(n):
            u = i / max(1, n - 1)
            env = math.sin(math.pi * u) ** 1.4
            sweep = base_cut + 0.35 * math.sin(math.pi * u)
            nl = rng.uniform(-1.0, 1.0)
            nr = rng.uniform(-1.0, 1.0)
            lp_l += sweep * (nl - lp_l)
            lp_r += sweep * (nr - lp_r)
            bp_l += 0.25 * (lp_l - bp_l)
            bp_r += 0.25 * (lp_r - bp_r)
            sub = 0.25 * math.sin(two_pi * (75.0 - 30.0 * u) * (i / sample_rate)) if key == "whoosh_heavy" else 0.0
            left[i] = (lp_l - bp_l * 0.4) * env * amp + sub * env
            right[i] = (lp_r - bp_r * 0.4) * env * amp + sub * env

    elif key == "ui_tick":
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-t * 95.0)
            freq = 1650.0 - 450.0 * (i / max(1, n))
            s = (0.75 * math.sin(two_pi * freq * t) + 0.25 * math.sin(two_pi * freq * 2.1 * t)) * env * 0.65
            left[i] = s
            right[i] = s * 0.92

    elif key == "hud_lock":
        for i in range(n):
            t = i / sample_rate
            u = i / max(1, n - 1)
            env1 = math.exp(-t * 40.0)
            env2 = math.exp(-max(0.0, t - 0.055) * 35.0) if t >= 0.055 else 0.0
            s1 = math.sin(two_pi * 880.0 * t) * env1 * 0.55
            s2 = math.sin(two_pi * 1320.0 * t) * env2 * 0.55
            click = rng.uniform(-0.15, 0.15) * math.exp(-t * 140.0)
            left[i] = s1 + s2 + click
            right[i] = (s1 * 0.9 + s2 * 1.0 + click) * (1.0 - 0.08 * u)

    elif key == "pop_bright":
        phase = 0.0
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-t * 42.0) * (1.0 - math.exp(-t * 450.0))
            freq = 320.0 + 980.0 * math.exp(-t * 45.0)
            phase += two_pi * freq / sample_rate
            s = math.sin(phase) * env * 0.78
            left[i] = s
            right[i] = s * 0.96

    elif key == "counter_tick_burst":
        # 6 crisp accelerating ticks across 0.60s
        tick_times = (0.0, 0.09, 0.18, 0.27, 0.36, 0.46)
        for idx, tt in enumerate(tick_times):
            start_i = int(tt * sample_rate)
            f0 = 1100.0 + idx * 140.0
            for j in range(int(0.055 * sample_rate)):
                pos = start_i + j
                if pos >= n:
                    break
                tj = j / sample_rate
                env = math.exp(-tj * 90.0)
                val = math.sin(two_pi * f0 * tj) * env * 0.58
                pan_l = 0.85 if idx % 2 == 0 else 1.0
                pan_r = 1.0 if idx % 2 == 0 else 0.85
                left[pos] += val * pan_l
                right[pos] += val * pan_r

    elif key == "riser_tension":
        phase = 0.0
        lp = 0.0
        for i in range(n):
            t = i / sample_rate
            u = i / max(1, n - 1)
            env = (u ** 1.8) * (1.0 - (u ** 16))
            freq = 110.0 * (2.0 ** (2.6 * u))
            phase += two_pi * freq / sample_rate
            tone = math.sin(phase) + 0.45 * math.sin(phase * 1.5)
            lp += (0.04 + 0.30 * u) * (rng.uniform(-1.0, 1.0) - lp)
            val = (0.55 * tone + 0.45 * lp) * env * 0.62
            left[i] = val
            right[i] = val * (0.94 + 0.06 * math.sin(two_pi * 3.0 * t))

    elif key == "sub_impact":
        phase = 0.0
        for i in range(n):
            t = i / sample_rate
            attack = 1.0 - math.exp(-t * 320.0)
            decay = math.exp(-t * 3.2)
            freq = 44.0 + 135.0 * math.exp(-t * 24.0)
            phase += two_pi * freq / sample_rate
            sub = math.sin(phase) + 0.25 * math.sin(phase * 2.0) * math.exp(-t * 10.0)
            transient = rng.uniform(-0.35, 0.35) * math.exp(-t * 85.0)
            val = (sub * 0.85 + transient) * attack * decay
            left[i] = val
            right[i] = val

    elif key == "paper_snap":
        hp_prev = 0.0
        x_prev = 0.0
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-t * 48.0) * (1.0 - math.exp(-t * 500.0))
            x = rng.uniform(-1.0, 1.0)
            hp = 0.82 * (hp_prev + x - x_prev)
            hp_prev = hp
            x_prev = x
            body = 0.3 * math.sin(two_pi * 240.0 * t) * math.exp(-t * 65.0)
            left[i] = (hp * 0.65 + body) * env
            right[i] = (hp * 0.58 + body) * env

    elif key == "shutter_click":
        for i in range(n):
            t = i / sample_rate
            env1 = math.exp(-t * 180.0)
            env2 = math.exp(-max(0.0, t - 0.028) * 160.0) if t >= 0.028 else 0.0
            c1 = (rng.uniform(-0.7, 0.7) + math.sin(two_pi * 2100.0 * t) * 0.5) * env1
            c2 = (rng.uniform(-0.6, 0.6) + math.sin(two_pi * 1450.0 * t) * 0.5) * env2
            val = (c1 + c2) * 0.62
            left[i] = val
            right[i] = val * 0.95

    elif key == "chime_reveal":
        freqs = (523.25, 659.25, 783.99, 1046.50)
        for i in range(n):
            t = i / sample_rate
            env = (1.0 - math.exp(-t * 180.0)) * math.exp(-t * 7.2)
            s_l = 0.0
            s_r = 0.0
            for idx, f in enumerate(freqs):
                w = math.sin(two_pi * f * t) / (idx + 1.0)
                if idx % 2 == 0:
                    s_l += w
                    s_r += w * 0.85
                else:
                    s_l += w * 0.85
                    s_r += w
            left[i] = s_l * env * 0.48
            right[i] = s_r * env * 0.48

    elif key == "glitch_zap":
        phase = 0.0
        for i in range(n):
            t = i / sample_rate
            u = i / max(1, n - 1)
            env = math.exp(-t * 18.0) * (1.0 if int(u * 14) % 3 != 1 else 0.25)
            freq = 220.0 + 1800.0 * ((1.0 - u) ** 2)
            phase += two_pi * freq / sample_rate
            sq = math.tanh(2.2 * math.sin(phase))
            nz = rng.uniform(-0.22, 0.22)
            left[i] = (sq * 0.58 + nz) * env * 0.58
            right[i] = (-sq * 0.52 + nz) * env * 0.58

    return left, right


def generate_sfx_file(name: str, out_wav: Union[str, Path], sample_rate: int = SAMPLE_RATE) -> Path:
    """Synthesize a named SFX cue and write it to a 48 kHz stereo WAV file."""
    left, right = synthesize_sfx_samples(name, sample_rate=sample_rate)
    return write_stereo_wav(out_wav, left, right, sample_rate=sample_rate)


def synthesize_energetic_music_bed(
    domain_id: str,
    duration_s: float,
    *,
    drop_window_s: Optional[Tuple[float, float]] = None,
    sample_rate: int = SAMPLE_RATE,
) -> Tuple[List[float], List[float], Dict[str, Any]]:
    """
    Fast pure-stdlib 48 kHz stereo energetic music synthesizer (98-138 BPM) tailored to domain BPM & key.
    Uses 1-bar precomputed pattern wavetables for <0.5s generation speed.
    """
    dom = get_domain(domain_id)
    music = dom["music"]
    bpm = int(music["bpm"])
    root_hz = _root_freq_from_key(music["key"])
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0
    bar_n = max(1, int(round(bar_s * sample_rate)))
    total_n = max(1, int(round(duration_s * sample_rate)))

    two_pi = 2.0 * math.pi
    rng = random.Random(zlib.crc32(dom["id"].encode("utf-8")) & 0xFFFFFFFF)

    # Precompute 1 bar of energetic kick, bassline, hi-hat groove, and minor arp pulse
    bar_l = [0.0] * bar_n
    bar_r = [0.0] * bar_n
    minor_ratios = (1.0, 1.1892, 1.4983, 1.7818, 2.0, 1.4983, 1.3348, 1.1892)

    for i in range(bar_n):
        t = i / sample_rate
        beat_pos = (t / beat_s) % 1.0
        beat_t = beat_pos * beat_s

        # 1. Punchy 4-on-the-floor / driving kick on every beat
        kick_env = math.exp(-beat_t * 16.0)
        kick_f = 46.0 + 115.0 * math.exp(-beat_t * 38.0)
        kick = math.sin(two_pi * kick_f * beat_t) * kick_env * 0.42

        # 2. Off-beat driving sub/synth bass (16th pulse)
        sub_pos = (t / (beat_s * 0.5)) % 1.0
        sub_t = sub_pos * (beat_s * 0.5)
        bass_env = (1.0 - math.exp(-sub_t * 180.0)) * math.exp(-sub_t * 7.5)
        bass_note = root_hz * (1.0 if int(t / (beat_s * 2.0)) % 2 == 0 else 1.1892)
        bass = (
            0.7 * math.sin(two_pi * bass_note * t)
            + 0.3 * math.sin(two_pi * bass_note * 2.0 * t)
        ) * bass_env * 0.28

        # 3. Crisp 8th-note hi-hat / shaker groove
        hat_pos = (t / (beat_s * 0.5)) % 1.0
        hat_t = hat_pos * (beat_s * 0.5)
        hat_env = math.exp(-hat_t * 58.0)
        hat = rng.uniform(-0.14, 0.14) * hat_env

        # 4. Energetic minor arpeggio (low-mid pocket friendly, <=1.4 kHz fundamental)
        step_idx = int(t / (beat_s * 0.5)) % len(minor_ratios)
        arp_f = root_hz * 4.0 * minor_ratios[step_idx]
        arp_env = math.exp(-hat_t * 14.0) * 0.14
        arp_l = math.sin(two_pi * arp_f * t) * arp_env
        arp_r = math.sin(two_pi * arp_f * 1.003 * t) * arp_env

        # 5. Subtle snare/clap on beats 2 and 4
        beat_idx = int(t / beat_s) % 4
        clap = 0.0
        if beat_idx in (1, 3):
            clap = rng.uniform(-0.22, 0.22) * math.exp(-beat_t * 28.0)

        bar_l[i] = kick + bass + hat * 0.8 + clap + arp_l
        bar_r[i] = kick + bass + hat * 1.1 + clap + arp_r

    # Tile across full duration with 4-act energy dynamics + brief tactical drop
    if drop_window_s is None:
        drop_dur = float(music.get("drop_duration_s", 0.65))
        drop_start = max(2.2, min(duration_s * 0.42, duration_s - 4.0))
        drop_window_s = (drop_start, drop_start + drop_dur)

    d0, d1 = drop_window_s
    left = [0.0] * total_n
    right = [0.0] * total_n
    fade_in_n = int(0.15 * sample_rate)
    fade_out_n = int(0.35 * sample_rate)

    for i in range(total_n):
        b_i = i % bar_n
        t = i / sample_rate
        # 4-act intensity curve
        frac = t / max(0.01, duration_s)
        if frac < 0.18:
            act_gain = 0.88
        elif frac < 0.55:
            act_gain = 0.96
        elif frac < 0.85:
            act_gain = 1.05
        else:
            act_gain = 0.95

        if d0 <= t <= d1:
            # Brief tactical drop (0.5s-0.85s) retaining faint sub weight
            act_gain *= 0.06
        if i < fade_in_n:
            act_gain *= i / max(1, fade_in_n)
        if i > total_n - fade_out_n:
            act_gain *= (total_n - i) / max(1, fade_out_n)

        left[i] = bar_l[b_i] * act_gain
        right[i] = bar_r[b_i] * act_gain

    return left, right, {
        "domain_id": dom["id"],
        "bpm": bpm,
        "key": music["key"],
        "genre": music["genre"],
        "duration_s": round(duration_s, 3),
        "drop_window_s": [round(d0, 3), round(d1, 3)],
    }


def _compute_vo_duck_envelope(
    vo_left: Sequence[float],
    vo_right: Sequence[float],
    sample_rate: int = SAMPLE_RATE,
    duck_db: float = -9.5,
) -> List[float]:
    """Compute smooth per-sample music ducking envelope from active speech energy."""
    n = min(len(vo_left), len(vo_right))
    win = int(0.020 * sample_rate)  # 20ms RMS blocks
    duck_gain = 10.0 ** (duck_db / 20.0)
    block_targets: List[float] = []
    for start in range(0, n, win):
        end = min(n, start + win)
        sq = 0.0
        for i in range(start, end):
            m = 0.5 * (vo_left[i] + vo_right[i])
            sq += m * m
        rms = math.sqrt(sq / max(1, end - start))
        block_targets.append(duck_gain if rms > 0.018 else 1.0)

    env = [1.0] * n
    cur = 1.0
    # Smooth release/attack across blocks
    for b_idx, target in enumerate(block_targets):
        alpha = 0.35 if target < cur else 0.12
        cur = cur + alpha * (target - cur)
        s0 = b_idx * win
        s1 = min(n, s0 + win)
        for i in range(s0, s1):
            env[i] = cur
    return env


def _measure_ebur128(wav_or_media: Path) -> Dict[str, float]:
    """Run FFmpeg `ebur128=peak=true` and parse Integrated LUFS, LRA, and True Peak dBTP."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(wav_or_media),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, check=False)
    stderr = proc.stderr
    summary_idx = stderr.rfind("Summary:")
    tail = stderr[summary_idx:] if summary_idx >= 0 else stderr

    m_i = re.search(r"I:\s*([-+]?\d+(?:\.\d+)?)\s*LUFS", tail)
    m_lra = re.search(r"LRA:\s*([-+]?\d+(?:\.\d+)?)\s*LU", tail)
    m_tp = re.search(r"True peak:[\s\S]*?Peak:\s*([-+]?\d+(?:\.\d+)?)\s*dBFS", tail)
    if not m_i or not m_tp:
        raise RuntimeError(f"Failed to parse FFmpeg ebur128 summary for {wav_or_media}:\n{tail[-600:]}")
    return {
        "integrated_lufs": float(m_i.group(1)),
        "lra_lu": float(m_lra.group(1)) if m_lra else 0.0,
        "true_peak_dbtp": float(m_tp.group(1)),
    }


def calibrate_ebu_r128_master(
    raw_mix_wav: Union[str, Path],
    out_master_wav: Union[str, Path],
    *,
    target_lufs: float = -14.4,
    max_true_peak_dbtp: float = -1.5,
) -> Dict[str, Any]:
    """
    2-pass EBU R128 loudness master with mandatory `level=false` on FFmpeg 9.0.2 `alimiter`:
      `alimiter=limit=0.758:level=false:attack=3:release=50:asc=true`
    Verifies post-limiter Integrated LUFS (-14.4 +-0.2) & True Peak (<= -1.5 dBTP).
    """
    src = Path(raw_mix_wav).resolve()
    dst = Path(out_master_wav).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)

    pre = _measure_ebur128(src)
    gain_db = target_lufs - pre["integrated_lufs"]
    limiter_limit = 0.758
    applied_filter = ""

    with tempfile.TemporaryDirectory() as tmpdir:
        pass1_wav = Path(tmpdir) / "pass1.wav"
        probe_m4a = Path(tmpdir) / "probe_aac.mp4"
        max_attempts = 6
        for attempt in range(max_attempts):
            target_out = dst if attempt == max_attempts - 1 else pass1_wav
            limiter_expr = f"alimiter=limit={limiter_limit:.3f}:level=false:attack=3:release=50:asc=true"
            af = (
                f"aresample={SAMPLE_RATE},"
                "lowpass=f=15500,"
                f"volume={gain_db:.4f}dB,"
                "aresample=192000,"
                f"{limiter_expr},"
                f"aresample={SAMPLE_RATE}"
            )
            cmd = [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(src),
                "-af",
                af,
                "-c:a",
                "pcm_s16le",
                "-ar",
                str(SAMPLE_RATE),
                "-ac",
                "2",
                str(target_out),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
            if res.returncode != 0:
                raise RuntimeError(f"FFmpeg EBU R128 master pass failed: {res.stderr}")

            # Verify both PCM WAV and 192k AAC MDCT True Peak / LUFS
            post = _measure_ebur128(target_out)
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(target_out),
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-ar",
                    str(SAMPLE_RATE),
                    str(probe_m4a),
                ],
                check=True,
                timeout=30,
            )
            aac_post = _measure_ebur128(probe_m4a)
            applied_filter = limiter_expr
            err = target_lufs - aac_post["integrated_lufs"]

            if abs(err) <= 0.12 and aac_post["true_peak_dbtp"] <= max_true_peak_dbtp and post["true_peak_dbtp"] <= max_true_peak_dbtp:
                if target_out != dst:
                    dst.write_bytes(target_out.read_bytes())
                return {
                    "passed": True,
                    "pre": pre,
                    "post": post,
                    "aac_verified": aac_post,
                    "applied_gain_db": round(gain_db, 4),
                    "alimiter_filter": applied_filter,
                    "master_wav": str(dst),
                }
            if aac_post["true_peak_dbtp"] > max_true_peak_dbtp:
                overshoot_db = aac_post["true_peak_dbtp"] - (max_true_peak_dbtp - 0.35)
                limiter_limit = max(0.50, round(limiter_limit * (10.0 ** (-overshoot_db / 20.0)), 3))
            gain_db += err

        post = _measure_ebur128(dst)
        passed = abs(post["integrated_lufs"] - target_lufs) <= 0.2 and post["true_peak_dbtp"] <= max_true_peak_dbtp
        return {
            "passed": passed,
            "pre": pre,
            "post": post,
            "applied_gain_db": round(gain_db, 4),
            "alimiter_filter": applied_filter,
            "master_wav": str(dst),
        }


def build_domain_audio_master(
    domain_id: str,
    duration_s: float,
    out_wav: Union[str, Path],
    *,
    sfx_cues: Optional[Sequence[Dict[str, Any]]] = None,
    vo_wav: Optional[Union[str, Path]] = None,
    music_gain: float = 0.42,
) -> Dict[str, Any]:
    """
    Generate energetic domain music + scheduled SFX cues + optional `--vo` speech ducking/notch,
    sum losslessly in pure Python PCM (zero 1/N attenuation), and EBU R128 master to `-14.4 LUFS`.
    """
    dom = get_domain(domain_id)
    out_path = Path(out_wav).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Default SFX cues from domain 4-act structure if none supplied
    if sfx_cues is None:
        trig = dom["sfx_triggers"]
        cues: List[Dict[str, Any]] = []
        scale = duration_s / max(1.0, float(dom.get("runtime_target_s", 50.0)))
        for act in dom["acts"]:
            t0 = float(act["time_range_s"][0]) * scale
            if t0 < duration_s - 0.3:
                cues.append({"sfx": act["sfx_cue"], "time_s": round(t0, 3), "gain": 0.85})
        # Add kinetic mid-act cut SFX
        cut_sfx = trig.get("cut", "whoosh_fast")
        t_cut = round(duration_s * 0.28, 3)
        if t_cut < duration_s - 0.3:
            cues.append({"sfx": cut_sfx, "time_s": t_cut, "gain": 0.72})
    else:
        cues = list(sfx_cues)

    mus_l, mus_r, mus_meta = synthesize_energetic_music_bed(domain_id, duration_s)
    total_n = len(mus_l)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        vo_active = False
        vo_l: List[float] = []
        vo_r: List[float] = []

        if vo_wav is not None and str(vo_wav).strip():
            vo_src = Path(vo_wav).resolve()
            if not vo_src.exists():
                raise FileNotFoundError(f"VO audio file not found: {vo_src}")
            vo_active = True

            # Normalize VO to 48kHz stereo PCM WAV
            vo_48k = tmp / "vo_48k.wav"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(vo_src),
                    "-af",
                    f"aresample={SAMPLE_RATE},highpass=f=75",
                    "-c:a",
                    "pcm_s16le",
                    "-ar",
                    str(SAMPLE_RATE),
                    "-ac",
                    "2",
                    str(vo_48k),
                ],
                check=True,
                timeout=60,
            )
            vo_l, vo_r, _ = read_stereo_wav(vo_48k)

            # Carve 1.5-3.5 kHz (-3.0 dB) voice pocket on music bed via FFmpeg equalizer
            mus_raw = tmp / "mus_raw.wav"
            mus_eq = tmp / "mus_eq.wav"
            write_stereo_wav(mus_raw, mus_l, mus_r)
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(mus_raw),
                    "-af",
                    "equalizer=f=2400:t=q:w=1.2:g=-3.0",
                    "-c:a",
                    "pcm_s16le",
                    "-ar",
                    str(SAMPLE_RATE),
                    "-ac",
                    "2",
                    str(mus_eq),
                ],
                check=True,
                timeout=60,
            )
            mus_l, mus_r, _ = read_stereo_wav(mus_eq)
            mus_l = mus_l[:total_n]
            mus_r = mus_r[:total_n]

            # Apply -9.5 dB speech ducking under active VO
            duck_env = _compute_vo_duck_envelope(vo_l, vo_r, sample_rate=SAMPLE_RATE, duck_db=-9.5)
            eff_mus_gain = music_gain * 0.68
            mix_l = [0.0] * total_n
            mix_r = [0.0] * total_n
            for i in range(total_n):
                d_g = duck_env[i] if i < len(duck_env) else 1.0
                vl = vo_l[i] if i < len(vo_l) else 0.0
                vr = vo_r[i] if i < len(vo_r) else 0.0
                mix_l[i] = vl + mus_l[i] * eff_mus_gain * d_g
                mix_r[i] = vr + mus_r[i] * eff_mus_gain * d_g
        else:
            mix_l = [s * music_gain for s in mus_l]
            mix_r = [s * music_gain for s in mus_r]

        # Sum SFX stems directly in PCM (zero 1/N attenuation!)
        sfx_cache: Dict[str, Tuple[List[float], List[float]]] = {}
        placed_cues: List[Dict[str, Any]] = []
        for cue in cues:
            sname = str(cue["sfx"])
            t_s = max(0.0, float(cue.get("time_s", 0.0)))
            g = float(cue.get("gain", 0.85))
            if sname not in sfx_cache:
                sfx_cache[sname] = synthesize_sfx_samples(sname)
            sl, sr = sfx_cache[sname]
            start_i = int(round(t_s * SAMPLE_RATE))
            if start_i >= total_n:
                continue
            limit = min(len(sl), total_n - start_i)
            for j in range(limit):
                mix_l[start_i + j] += sl[j] * g
                mix_r[start_i + j] += sr[j] * g
            placed_cues.append({"sfx": sname, "time_s": round(t_s, 3), "gain": g})

        # Gentle safety headroom scaling before EBU R128 pass so pre-limiter PCM never hard-clips
        peak_abs = max(
            max((abs(v) for v in mix_l), default=0.0),
            max((abs(v) for v in mix_r), default=0.0),
        )
        if peak_abs > 0.92:
            norm_s = 0.92 / peak_abs
            mix_l = [v * norm_s for v in mix_l]
            mix_r = [v * norm_s for v in mix_r]

        pre_master = tmp / "pre_master.wav"
        write_stereo_wav(pre_master, mix_l, mix_r)
        master_report = calibrate_ebu_r128_master(pre_master, out_path)

    return {
        "domain_id": dom["id"],
        "vo_mode": "vo_ducked_eq" if vo_active else "instrumental_no_ducking",
        "music": mus_meta,
        "sfx_cues": placed_cues,
        "master": master_report,
    }
