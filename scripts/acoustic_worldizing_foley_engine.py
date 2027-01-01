#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Acoustic Worldizing (Walter Murch RIR/FIR Convolution,
6-Tap Early Reflections, ISO 9613-1 Air Absorption, Binaural ITD/ILD, Occlusion) &
Physical 48kHz Foley Synthesizer (Modal Resonance Bank, Granular Surface Friction &
Karplus-Strong Waveguide backing all 42 tactile foley archetypes).

Clean-room Apache-2.0 pure-stdlib Python 3.9+ engine (100% project-agnostic under RULE #1).
"""

from __future__ import annotations

import array
import importlib
import json
import math
import random
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from assets_index_and_creative_vault_engine import assert_not_source_archive_target
from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION

_RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
_REGISTRY_PATH = _RESOURCES_DIR / "acoustic_rir_and_modal_presets.json"


def load_acoustic_worldizing_registry() -> Dict[str, Any]:
    """Load the clean-room v23.0.0 12-space RIR & 42-event physical foley JSON registry."""
    return (json.loads(_REGISTRY_PATH.read_text(encoding='utf-8')) if _REGISTRY_PATH.is_file() else __import__('studio_config').load_studio_resource_json(_REGISTRY_PATH.name))


def _resolve_space(space_id: str, reg: Dict[str, Any]) -> Dict[str, Any]:
    key = str(space_id or "stone_courtyard").strip().lower()
    for sp in reg.get("acoustic_spaces_12", []):
        if sp["space_id"].lower() == key:
            return sp
    return reg["acoustic_spaces_12"][0]


def _resolve_foley(foley_id: str, reg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    key = str(foley_id or "").strip().lower()
    for fp in reg.get("physical_foley_42_presets", []):
        if fp["event_id"].lower() == key:
            return fp
    return None


def _iso_9613_air_absorption_db_per_m(freq_hz: float, temp_c: float, rh_pct: float) -> float:
    """Approximate ISO 9613-1 atmospheric air absorption in dB/m at standard sea-level pressure."""
    t_k = max(233.15, float(temp_c) + 273.15)
    t_rel = t_k / 293.15
    rh = max(5.0, min(100.0, float(rh_pct)))
    p_sat = 10.0 ** (-6.8346 * ((273.16 / t_k) ** 1.261) + 4.6151)
    h = rh * p_sat
    fr_o = 24.0 + 4.04e4 * h * ((0.02 + h) / (0.391 + h))
    fr_n = (t_rel ** -0.5) * (9.0 + 280.0 * h * math.exp(-4.170 * ((t_rel ** (-1.0 / 3.0)) - 1.0)))
    f2 = float(freq_hz) ** 2
    alpha = (
        8.686
        * f2
        * (
            1.84e-11 * (t_rel ** 0.5)
            + (t_rel ** -2.5)
            * (
                0.01275 * math.exp(-2239.1 / t_k) / (fr_o + f2 / fr_o)
                + 0.1068 * math.exp(-3352.0 / t_k) / (fr_n + f2 / fr_n)
            )
        )
    )
    return round(max(0.0, alpha), 6)


def _write_stereo_wav_48khz(
    out_wav_path: Union[str, Path],
    left: List[float],
    right: List[float],
    sample_rate: int = 48000,
) -> Tuple[str, int]:
    """Write normalized 16-bit stereo PCM WAV while guarding 00_Source_Archive and counting clips."""
    out_p = Path(out_wav_path)
    assert_not_source_archive_target(out_p)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    peak = max([1e-9] + [abs(v) for v in left] + [abs(v) for v in right])
    # Target -1.5 dBFS ceiling (~0.841) to guarantee 0 clipped samples
    scale = min(1.0, 0.841 / peak) if peak > 0.841 else 1.0
    pcm = array.array("h")
    clipped = 0
    for lv, rv in zip(left, right):
        li = int(round(lv * scale * 32767.0))
        ri = int(round(rv * scale * 32767.0))
        if abs(li) >= 32767 or abs(ri) >= 32767:
            clipped += 1
        pcm.append(max(-32767, min(32767, li)))
        pcm.append(max(-32767, min(32767, ri)))
    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(pcm.tobytes())
    return str(out_p.resolve()), clipped


def build_synthetic_rir_48khz(
    space_id: str = "stone_courtyard",
    *,
    duration_s: Optional[float] = None,
    out_wav_path: Optional[Union[str, Path]] = None,
    sample_rate: int = 48000,
) -> Dict[str, Any]:
    """Synthesize a deterministic 48kHz stereo Room Impulse Response (6-tap ER + diffuse tail)."""
    reg = load_acoustic_worldizing_registry()
    space = _resolve_space(space_id, reg)
    sr = max(16000, int(sample_rate))
    rt60 = float(space["rt60_s"])
    dur = float(duration_s) if duration_s is not None else max(0.25, min(2.4, rt60 * 1.15))
    n_samples = max(256, int(round(dur * sr)))
    left = [0.0] * n_samples
    right = [0.0] * n_samples

    # Direct impulse
    left[0] = 0.82
    right[0] = 0.82

    # 6-tap geometric early reflections (decorrelated stereo micro-offsets)
    for idx, (tap_ms, gain) in enumerate(zip(space["early_reflections_6tap_ms"], space["early_gains"])):
        s_l = int(round((float(tap_ms) / 1000.0) * sr))
        s_r = int(round(((float(tap_ms) + (0.45 if idx % 2 == 0 else -0.35)) / 1000.0) * sr))
        if 0 < s_l < n_samples:
            left[s_l] += float(gain) * 0.55
        if 0 < s_r < n_samples:
            right[s_r] += float(gain) * 0.55

    # Exponentially decaying diffuse reverberation tail with 1-pole HF damping
    rng = random.Random(f"cineflow_rir_{space['space_id']}")
    tau = max(0.05, rt60 / 6.9078)
    rc_alpha = min(0.95, max(0.05, (2.0 * math.pi * float(space["hf_damping_hz"])) / (2.0 * math.pi * float(space["hf_damping_hz"]) + sr)))
    start_tail = min(n_samples - 1, int(round(0.022 * sr)))
    lp_l = 0.0
    lp_r = 0.0
    for i in range(start_tail, n_samples):
        env = math.exp(-((i - start_tail) / float(sr)) / tau) * 0.22
        lp_l += rc_alpha * (rng.uniform(-1.0, 1.0) - lp_l)
        lp_r += rc_alpha * (rng.uniform(-1.0, 1.0) - lp_r)
        left[i] += lp_l * env
        right[i] += lp_r * env

    written_path: Optional[str] = None
    clipped = 0
    if out_wav_path is not None:
        written_path, clipped = _write_stereo_wav_48khz(out_wav_path, left, right, sample_rate=sr)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": clipped == 0,
        "space": space,
        "sample_rate_hz": sr,
        "channels": 2,
        "duration_s": round(dur, 4),
        "samples_per_channel": n_samples,
        "early_reflection_taps": len(space["early_reflections_6tap_ms"]),
        "clipped_samples": clipped,
        "wav_path": written_path,
    }


def compile_worldizing_afir_and_spatial_spec(
    space_id: str = "stone_courtyard",
    *,
    distance_m: float = 1.8,
    azimuth_deg: float = 0.0,
    occlusion_material: str = "none",
    temperature_c: float = 22.0,
    humidity_pct: float = 50.0,
    input_channels: int = 1,
) -> Dict[str, Any]:
    """Compile Murch-style FFmpeg afir convolution graph + ISO 9613-1 + binaural ITD/ILD + occlusion."""
    reg = load_acoustic_worldizing_registry()
    space = _resolve_space(space_id, reg)
    dist = max(0.35, float(distance_m))
    az_clamped = max(-90.0, min(90.0, float(azimuth_deg)))
    occ_map = reg.get("occlusion_materials", {})
    occ_key = str(occlusion_material or "none").strip().lower()
    if occ_key not in occ_map:
        occ_key = "none"
    occ = occ_map[occ_key]

    # Inverse-square attenuation and Direct-to-Reverberant (D/R) dry/wet ratio
    inv_sq_gain = round(1.0 / max(dist, 0.35), 4)
    dr_db = float(space["direct_to_reverb_db"]) - 20.0 * math.log10(max(1.0, dist))
    dry_gain = round(max(0.12, min(1.0, inv_sq_gain * (10.0 ** (float(occ["occlusion_db"]) / 20.0)))), 4)
    wet_gain = round(max(0.15, min(1.8, (1.0 - 0.35 * dry_gain) + float(occ["diffraction_wet_boost"]))), 4)

    # ISO 9613-1 air absorption across 4 octave bands
    air_db_per_m = {
        "1kHz": _iso_9613_air_absorption_db_per_m(1000.0, temperature_c, humidity_pct),
        "2kHz": _iso_9613_air_absorption_db_per_m(2000.0, temperature_c, humidity_pct),
        "4kHz": _iso_9613_air_absorption_db_per_m(4000.0, temperature_c, humidity_pct),
        "8kHz": _iso_9613_air_absorption_db_per_m(8000.0, temperature_c, humidity_pct),
    }
    air_loss_8k_db = round(air_db_per_m["8kHz"] * dist, 3)

    # Woodworth binaural ITD (0..0.65ms) + constant-power cos/sin ILD
    theta = math.radians(abs(az_clamped))
    itd_ms = round(min(0.65, (0.0875 / 343.0) * (theta + math.sin(theta)) * 1000.0), 4)
    pan_p = 0.5 + (az_clamped / 180.0)
    ild_l = math.cos(pan_p * (math.pi * 0.5))
    ild_r = math.sin(pan_p * (math.pi * 0.5))
    power_sum = ild_l * ild_l + ild_r * ild_r

    eff_lp_hz = int(min(float(occ["lowpass_hz"]), max(1600.0, 19000.0 - dist * 950.0)))
    delay_l = itd_ms if az_clamped > 0 else 0.0
    delay_r = itd_ms if az_clamped < 0 else 0.0

    if int(input_channels) >= 2:
        spatial_chain = f"lowpass=f={eff_lp_hz},adelay={delay_l:.2f}|{delay_r:.2f}"
    else:
        spatial_chain = (
            f"lowpass=f={eff_lp_hz},adelay={delay_l:.2f}|{delay_r:.2f},"
            f"pan=stereo|c0={ild_l:.5f}*c0|c1={ild_r:.5f}*c1"
        )

    filtergraph = (
        f"[0:a]{spatial_chain},asplit=2[dry_sig][wet_in];"
        f"[wet_in][1:a]afir=dry=0:wet={wet_gain:.3f}:irnorm=1[wet_sig];"
        f"[dry_sig]volume={dry_gain:.3f}[dry_out];"
        f"[dry_out][wet_sig]amix=inputs=2:normalize=0[worldized_out]"
    )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": abs(power_sum - 1.0) < 1e-6 and 0.0 <= itd_ms <= 0.65,
        "space_id": space["space_id"],
        "distance_m": round(dist, 3),
        "azimuth_deg": round(az_clamped, 2),
        "occlusion_material": occ_key,
        "direct_to_reverb_db": round(dr_db, 2),
        "dry_gain": dry_gain,
        "wet_gain": wet_gain,
        "iso_9613_1_air_absorption_db_per_m": air_db_per_m,
        "iso_9613_1_8khz_loss_db": air_loss_8k_db,
        "binaural": {
            "itd_ms": itd_ms,
            "ild_gain_left": round(ild_l, 6),
            "ild_gain_right": round(ild_r, 6),
            "constant_power_sum": round(power_sum, 6),
        },
        "effective_lowpass_hz": eff_lp_hz,
        "ffmpeg_afir_filtergraph": filtergraph,
    }


def synthesize_physical_foley_48khz(
    foley_id: str = "wax_stamp_thump",
    *,
    velocity: float = 0.85,
    space_id: str = "wooden_study",
    distance_m: float = 0.9,
    azimuth_deg: float = 0.0,
    out_wav_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Synthesize physical 48kHz stereo foley (Modal, Granular Friction, or Karplus-Strong) + room ER."""
    reg = load_acoustic_worldizing_registry()
    preset = _resolve_foley(foley_id, reg)
    if preset is None:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "error": f"Unknown physical foley event '{foley_id}' (expected one of 42 catalog IDs).",
        }

    space = _resolve_space(space_id, reg)
    sr = 48000
    vel = max(0.15, min(1.0, float(velocity)))
    dur_s = float(preset["duration_s"])
    n_samples = max(512, int(round(dur_s * sr)))
    mono = [0.0] * n_samples
    rng = random.Random(f"cineflow_foley_{preset['event_id']}")

    eng_kind = str(preset["synthesis_engine"])
    modes = [float(f) for f in preset["modes_hz"]]
    taus = [float(t) for t in preset["taus_s"]]
    peak_target_s = float(preset["peak_ms"]) / 1000.0
    attack_n = max(16, min(n_samples // 2, int(round(peak_target_s * sr))))

    if eng_kind == "modal_resonance":
        for i in range(n_samples):
            t = i / float(sr)
            att = min(1.0, i / float(attack_n))
            val = 0.0
            for idx, (freq, tau) in enumerate(zip(modes, taus)):
                amp = (1.0 / (idx + 1.0)) * math.exp(-max(0.0, t - peak_target_s * 0.5) / max(0.004, tau))
                val += amp * math.sin(2.0 * math.pi * freq * t)
            if i < attack_n + 140:
                val += 0.35 * rng.uniform(-1.0, 1.0) * math.exp(-i / max(12.0, float(attack_n) * 0.5))
            mono[i] = val * att * vel
    elif eng_kind == "karplus_strong":
        fund = max(80.0, modes[0])
        delay_len = max(16, int(round(sr / fund)))
        ring = [rng.uniform(-1.0, 1.0) * vel for _ in range(delay_len)]
        ptr = 0
        for i in range(n_samples):
            att = min(1.0, i / float(attack_n))
            cur = ring[ptr]
            nxt = ring[(ptr + 1) % delay_len]
            avg = 0.496 * (cur + nxt)
            ring[ptr] = avg
            ptr = (ptr + 1) % delay_len
            mono[i] = cur * att
    else:
        # Granular surface friction: resonant bandpass over deterministic micro-grain impulse train
        f0 = max(180.0, float(preset["formant_hz"]))
        w0 = 2.0 * math.pi * f0 / float(sr)
        r_pole = 0.92
        y1 = 0.0
        y2 = 0.0
        grain_prob = min(0.25, float(preset["grain_density_hz"]) / float(sr) * 12.0)
        for i in range(n_samples):
            t = i / float(sr)
            env = (i / float(attack_n)) if i < attack_n else math.exp(-(t - peak_target_s) / max(0.03, dur_s * 0.35))
            exc = rng.uniform(-1.0, 1.0) if rng.random() < grain_prob else 0.08 * rng.uniform(-1.0, 1.0)
            y0 = exc + 2.0 * r_pole * math.cos(w0) * y1 - (r_pole * r_pole) * y2
            y2, y1 = y1, y0
            mono[i] = y0 * env * vel * 0.15

    # Worldize mono stem with binaural pan + first 3 geometric room early reflections
    spatial = compile_worldizing_afir_and_spatial_spec(space["space_id"], distance_m=distance_m, azimuth_deg=azimuth_deg)
    g_l = float(spatial["binaural"]["ild_gain_left"])
    g_r = float(spatial["binaural"]["ild_gain_right"])
    left = [v * g_l for v in mono]
    right = [v * g_r for v in mono]
    for tap_ms, tap_g in zip(space["early_reflections_6tap_ms"][:3], space["early_gains"][:3]):
        shift = int(round((float(tap_ms) / 1000.0) * sr))
        er_scale = float(tap_g) * 0.18
        for i in range(shift, n_samples):
            left[i] += mono[i - shift] * er_scale * g_r
            right[i] += mono[i - shift] * er_scale * g_l

    # Normalize to -1.5 dBFS ceiling (0 clipped samples) and measure actual transient peak_ms
    peak_idx = 0
    peak_abs = 1e-9
    for i, (lv, rv) in enumerate(zip(left, right)):
        mag = max(abs(lv), abs(rv))
        if mag > peak_abs:
            peak_abs = mag
            peak_idx = i
    measured_peak_ms = round((peak_idx / float(sr)) * 1000.0, 2)

    written_path: Optional[str] = None
    clipped = 0
    if out_wav_path is not None:
        written_path, clipped = _write_stereo_wav_48khz(out_wav_path, left, right, sample_rate=sr)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": clipped == 0,
        "event_id": preset["event_id"],
        "category": preset["category"],
        "synthesis_engine": eng_kind,
        "sacred_safe": bool(preset["sacred_safe"]),
        "sample_rate_hz": sr,
        "channels": 2,
        "duration_s": dur_s,
        "catalog_peak_ms": float(preset["peak_ms"]),
        "measured_peak_ms": measured_peak_ms,
        "clipped_samples": clipped,
        "space_id": space["space_id"],
        "spatial_spec": spatial,
        "wav_path": written_path,
    }


def detect_visual_combat_impact_peaks(
    frame_scores_or_clip: Union[str, Path, Sequence[float]],
    *,
    fps: float = 24.0,
    min_cooldown_s: float = 0.45,
    threshold_sigma: float = 1.15,
) -> Dict[str, Any]:
    """Detect visual combat impact peaks (blade clashes, spark bursts, thunder flashes) from
    per-frame motion/flash energy scores or a video clip path for frame-exact 48kHz foley syncing."""
    eff_fps = max(12.0, float(fps))
    scores: List[float] = []
    source_kind = "numeric_scores"

    if isinstance(frame_scores_or_clip, (str, Path)):
        cp = Path(frame_scores_or_clip)
        if not cp.is_file():
            return {
                "engine_version": ENGINE_VERSION,
                "valid": False,
                "error": f"Clip not found for impact peak detection: {cp}",
                "impact_events": [],
            }
        cv2_mod = importlib.import_module("cv2")
        np_mod = importlib.import_module("numpy")

        cap = cv2_mod.VideoCapture(str(cp))
        if not cap.isOpened():
            return {
                "engine_version": ENGINE_VERSION,
                "valid": False,
                "error": f"Unable to open clip for impact peak detection: {cp}",
                "impact_events": [],
            }
        cap_fps = float(cap.get(cv2_mod.CAP_PROP_FPS) or 0.0)
        if cap_fps > 5.0:
            eff_fps = cap_fps
        prev_gray = None
        while True:
            ok, bgr = cap.read()
            if not ok or bgr is None:
                break
            gray = cv2_mod.cvtColor(cv2_mod.resize(bgr, (160, 90)), cv2_mod.COLOR_BGR2GRAY).astype(np_mod.float32)
            if prev_gray is None:
                scores.append(0.0)
            else:
                diff = float(np_mod.mean(np_mod.abs(gray - prev_gray)))
                bright_sparks = float(np_mod.mean(gray > 215.0)) * 45.0
                scores.append(diff + bright_sparks)
            prev_gray = gray
        cap.release()
        source_kind = "video_clip"
    else:
        scores = [max(0.0, float(v)) for v in frame_scores_or_clip]

    if not scores:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "error": "No frame energy scores available.",
            "impact_events": [],
        }

    mean_s = sum(scores) / float(len(scores))
    var_s = sum((v - mean_s) ** 2 for v in scores) / float(len(scores))
    std_s = math.sqrt(var_s)
    thr = max(0.05, mean_s + float(threshold_sigma) * std_s)
    min_gap_frames = max(1, int(round(float(min_cooldown_s) * eff_fps)))

    peaks: List[Dict[str, Any]] = []
    last_idx = -min_gap_frames * 2
    max_score = max(scores) if scores else 1.0

    for idx, val in enumerate(scores):
        if val < thr:
            continue
        left_ok = (idx == 0) or (val >= scores[idx - 1])
        right_ok = (idx == len(scores) - 1) or (val >= scores[idx + 1])
        if not (left_ok and right_ok):
            continue
        if (idx - last_idx) < min_gap_frames:
            if peaks and val > peaks[-1]["raw_score"]:
                norm_int = min(1.0, val / max(max_score, 1e-6))
                foley_pick = (
                    "thunder_crack_shockwave"
                    if norm_int >= 0.88
                    else ("blade_clash_steel_ring" if norm_int >= 0.55 else "sword_parry_metallic_scrape")
                )
                peaks[-1] = {
                    "frame_idx": idx,
                    "time_s": round(idx / eff_fps, 4),
                    "raw_score": round(val, 4),
                    "intensity": round(norm_int, 3),
                    "recommended_foley_id": foley_pick,
                    "peak_ms": 14.0 if foley_pick == "blade_clash_steel_ring" else 22.0,
                }
                last_idx = idx
            continue
        norm_int = min(1.0, val / max(max_score, 1e-6))
        foley_pick = (
            "thunder_crack_shockwave"
            if norm_int >= 0.88
            else ("blade_clash_steel_ring" if norm_int >= 0.55 else "sword_parry_metallic_scrape")
        )
        peaks.append(
            {
                "frame_idx": idx,
                "time_s": round(idx / eff_fps, 4),
                "raw_score": round(val, 4),
                "intensity": round(norm_int, 3),
                "recommended_foley_id": foley_pick,
                "peak_ms": 14.0 if foley_pick == "blade_clash_steel_ring" else 22.0,
            }
        )
        last_idx = idx

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "source_kind": source_kind,
        "fps": round(eff_fps, 3),
        "frames_analyzed": len(scores),
        "threshold_score": round(thr, 4),
        "impact_count": len(peaks),
        "impact_events": peaks,
    }


def plan_visual_impact_synced_combat_foley(
    impact_events: Sequence[Dict[str, Any]],
    *,
    edl_fingerprint: str = "",
    previous_audio_edl_fingerprint: str = "",
    reused_previous_version_mix: bool = False,
    fps: int = 24,
) -> Dict[str, Any]:
    """Schedule frame-accurate 48kHz combat foley (`t_impact + 1f - peak_ms`) and ban reusing
    a stale previous-version audio mix whenever the visual EDL changed."""
    eff_fps = max(12, int(fps))
    violations: List[Dict[str, Any]] = []

    stale_fp = bool(
        edl_fingerprint
        and previous_audio_edl_fingerprint
        and str(edl_fingerprint).strip() != str(previous_audio_edl_fingerprint).strip()
    )
    if bool(reused_previous_version_mix) or stale_fp:
        violations.append(
            {
                "code": "STALE_PREVIOUS_VERSION_FOLEY_MIX_BANNED",
                "detail": (
                    "Reusing a previous-version audio mix after visual EDL/cut edits is banned; "
                    "re-render 48kHz visual-impact-synced combat foley for the current EDL fingerprint."
                ),
            }
        )

    cues: List[Dict[str, Any]] = []
    for idx, ev in enumerate(impact_events, start=1):
        t_imp = max(0.0, float(ev.get("time_s", 0.0)))
        peak_ms = max(0.0, float(ev.get("peak_ms", 16.0)))
        placement_s = max(0.0, round(t_imp + (1.0 / float(eff_fps)) - (peak_ms / 1000.0), 4))
        cues.append(
            {
                "cue_id": f"combat_foley_{idx:02d}",
                "foley_id": str(ev.get("foley_id") or ev.get("recommended_foley_id") or "blade_clash_steel_ring"),
                "impact_time_s": round(t_imp, 4),
                "peak_ms": round(peak_ms, 2),
                "placement_s": placement_s,
                "velocity": round(max(0.25, min(1.0, float(ev.get("intensity", 0.85)))), 3),
                "azimuth_deg": round(max(-90.0, min(90.0, float(ev.get("azimuth_deg", 0.0)))), 2),
                "sample_rate_hz": 48000,
                "sync_formula": "t_impact + 1f - peak_ms",
            }
        )

    if not cues:
        violations.append(
            {
                "code": "EMPTY_COMBAT_FOLEY_CUE_LIST",
                "detail": "At least one visual impact event is required to schedule synced combat foley.",
            }
        )

    passed = len(violations) == 0
    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed,
        "valid": passed,
        "fps": eff_fps,
        "sample_rate_hz": 48000,
        "edl_fingerprint": str(edl_fingerprint or ""),
        "previous_audio_edl_fingerprint": str(previous_audio_edl_fingerprint or ""),
        "cue_count": len(cues),
        "cues": cues,
        "violations": violations,
    }
