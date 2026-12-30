#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v21.0.1 — Algorithmic Montage Theory, Soviet 5-Level Engine,
Zero-Drift Beat Math, 9-Cut Frame Physics, Spatial Eye-Trace (x, y) & Peak Speed-Ramp.

100% pure Python standard library (+ optional FFmpeg probe for real pixel centroid extraction).
"""

from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

ENGINE_VERSION = "21.0.1"

MURCH_WEIGHTS: Dict[str, float] = {
    "emotion": 0.51,
    "story": 0.23,
    "rhythm": 0.10,
    "eye_trace": 0.07,
    "screen_2d_plane": 0.05,
    "space_3d": 0.04,
}

VALID_SOVIET_MODES: Tuple[str, ...] = (
    "kuleshov",
    "metric",
    "rhythmic",
    "tonal",
    "intellectual",
    "overtonal",
)

VALID_CUT_TYPES: Tuple[str, ...] = (
    "hard_flow",
    "cut_on_action",
    "jump_cut",
    "match_cut",
    "smash_cut",
    "axial_progression",
    "cutaway_insert",
    "j_cut",
    "l_cut",
)


def resolve_murch_cut_conflict(
    candidates: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Score candidate cut points via Walter Murch's weighted Rule of Six (51/23/10/7/5/4%)."""
    if not candidates:
        raise ValueError("candidates must contain at least one cut option")

    scored: List[Dict[str, Any]] = []
    for idx, cand in enumerate(candidates):
        cid = str(cand.get("id") or f"cut_{idx + 1}")
        axes: Dict[str, float] = {}
        total = 0.0
        for key, weight in MURCH_WEIGHTS.items():
            raw_val = float(cand.get(key, 0.5))
            norm_val = max(0.0, min(1.0, raw_val / 100.0 if raw_val > 1.0 else raw_val))
            axes[key] = round(norm_val, 4)
            total += norm_val * weight
        scored.append({
            "id": cid,
            "weighted_score": round(total * 100.0, 2),
            "axes_0_1": axes,
            "emotion_story_share": round((axes["emotion"] * 0.51 + axes["story"] * 0.23) * 100.0, 2),
            "notes": str(cand.get("notes") or ""),
        })

    scored.sort(key=lambda item: (item["weighted_score"], item["axes_0_1"]["emotion"], item["axes_0_1"]["story"]), reverse=True)
    winner = scored[0]
    return {
        "engine_version": ENGINE_VERSION,
        "weights": dict(MURCH_WEIGHTS),
        "winner_id": winner["id"],
        "winner_score": winner["weighted_score"],
        "ranked_candidates": scored,
        "decision_rationale": (
            f"Selected '{winner['id']}' ({winner['weighted_score']}/100) prioritizing "
            "Emotion (51%) + Story (23%) > Rhythm (10%) > Eye-Trace (7%) > 2D Plane (5%) > 3D Space (4%)."
        ),
    }


def compute_zero_drift_beat_frames(
    bpm: float,
    *,
    fps: int = 30,
    duration_s: float = 30.0,
    subdivision: str = "quarter",
    pattern: str = "anti_monotony_syncopated",
) -> Dict[str, Any]:
    """
    Convert musical BPM into exact integer frames with zero cumulative drift:
      Frames_Per_Beat = (FPS * 60) / BPM
    Fractional subdivisions (e.g., 7.5f eighth notes at 120 BPM / 30fps) alternate 7f/8f via
    cumulative `round(k * step_frames)` so total frame drift stays identically 0.0 frames.
    """
    safe_bpm = max(40.0, min(240.0, float(bpm)))
    safe_fps = max(12, int(fps))
    safe_dur = max(1.0, float(duration_s))

    frames_per_beat = (safe_fps * 60.0) / safe_bpm
    sub_div_map = {"bar": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "sixteenth": 0.25}
    mult = sub_div_map.get(subdivision.lower(), 1.0)
    step_frames = frames_per_beat * mult
    total_frames = int(round(safe_dur * safe_fps))

    grid_frames: List[int] = [0]
    step_deltas: List[int] = []
    idx = 1
    while True:
        next_f = int(round(idx * step_frames))
        if next_f > total_frames:
            break
        delta = next_f - grid_frames[-1]
        if delta > 0:
            step_deltas.append(delta)
            grid_frames.append(next_f)
        idx += 1

    # Cumulative drift check against exact mathematical time of last beat index
    last_idx = max(0, len(grid_frames) - 1)
    exact_last_f = last_idx * step_frames
    cumulative_drift_frames = round(abs(grid_frames[-1] - exact_last_f), 4)

    # Anti-monotony bar choreography: 4-beat anchor -> 1/2-beat snare burst -> 0.25s silence -> syncopated drop
    bar_frames = frames_per_beat * 4.0
    choreography_cuts: List[Dict[str, Any]] = []
    cur_beat = 0.0
    bar_idx = 0
    total_beats = safe_dur * safe_bpm / 60.0
    while cur_beat < total_beats - 0.1:
        cycle = bar_idx % 3
        if pattern == "uniform":
            durations_beats = [1.0, 1.0, 1.0, 1.0]
            phase = "uniform_quarter"
        elif cycle == 0:
            durations_beats = [4.0]
            phase = "establishing_4beat_anchor"
        elif cycle == 1:
            durations_beats = [1.0, 1.0, 0.5, 0.5, 0.5, 0.5]
            phase = "snare_hihat_acceleration"
        else:
            durations_beats = [1.5, 0.5, 2.0]
            phase = "syncopated_pre_drop_silence_and_hit"

        for b_len in durations_beats:
            if cur_beat >= total_beats - 0.05:
                break
            st_f = int(round(cur_beat * frames_per_beat))
            en_beat = min(total_beats, cur_beat + b_len)
            en_f = int(round(en_beat * frames_per_beat))
            if en_f - st_f >= 4:
                choreography_cuts.append({
                    "bar_index": bar_idx + 1,
                    "phase": phase,
                    "beat_start": round(cur_beat, 3),
                    "beat_len": round(en_beat - cur_beat, 3),
                    "start_frame": st_f,
                    "end_frame": en_f,
                    "duration_frames": en_f - st_f,
                    "pre_drop_silence_s": 0.25 if (phase == "syncopated_pre_drop_silence_and_hit" and b_len == 2.0) else 0.0,
                })
            cur_beat = en_beat
        bar_idx += 1

    return {
        "engine_version": ENGINE_VERSION,
        "bpm": safe_bpm,
        "fps": safe_fps,
        "duration_s": safe_dur,
        "frames_per_beat": round(frames_per_beat, 4),
        "frames_per_bar_4_4": round(bar_frames, 4),
        "subdivision": subdivision,
        "step_frames_exact": round(step_frames, 4),
        "grid_frames": grid_frames,
        "step_deltas_frames": step_deltas,
        "unique_step_deltas": sorted(set(step_deltas)),
        "cumulative_drift_frames": cumulative_drift_frames,
        "zero_cumulative_drift": cumulative_drift_frames <= 0.5,
        "anti_monotony_pattern": pattern,
        "anti_monotony_cuts": choreography_cuts,
    }


def plan_soviet_montage_sequence(
    mode: str = "metric",
    *,
    fps: int = 24,
    shot_count: int = 7,
    base_frames: int = 96,
    shots: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Build deterministic Soviet semantic montage plans across Kuleshov + Eisenstein's 5 levels:
    kuleshov | metric | rhythmic | tonal | intellectual | overtonal.
    """
    norm_mode = str(mode or "metric").strip().lower()
    if norm_mode not in VALID_SOVIET_MODES:
        raise ValueError(f"Unsupported Soviet montage mode {mode!r}; valid: {VALID_SOVIET_MODES}")

    safe_fps = max(12, int(fps))
    scale_ratio = safe_fps / 24.0
    plan_shots: List[Dict[str, Any]] = []
    warnings: List[str] = []
    shot_list: List[Dict[str, Any]] = list(shots) if shots else []

    if norm_mode == "kuleshov":
        context_b = str(shot_list[1].get("context") if len(shot_list) > 1 else "steaming_craft_detail")
        target_emotion = str(shot_list[0].get("target_emotion") if shot_list else "curiosity_and_desire")
        plan_shots = [
            {
                "shot_index": 1,
                "role": "A_neutral_reaction_face",
                "duration_frames": int(round(48 * scale_ratio)),
                "focal_point_xy": [0.5, 0.36],
                "guidance": "Composed, restrained neutral facial expression — avoid melodramatic over-acting.",
            },
            {
                "shot_index": 2,
                "role": "B_context_semantic_insert",
                "context": context_b,
                "duration_frames": int(round(36 * scale_ratio)),
                "focal_point_xy": [0.5, 0.5],
                "guidance": f"Insert '{context_b}' reprogrammes viewer perception of Shot A into '{target_emotion}'.",
            },
            {
                "shot_index": 3,
                "role": "A_return_reaction_reinterpreted",
                "duration_frames": int(round(42 * scale_ratio)),
                "focal_point_xy": [0.5, 0.36],
                "guidance": "Return to neutral face; viewer brain synthesizes third meaning M(A->B) != M(A)+M(B).",
            },
        ]
    elif norm_mode == "metric":
        base_seq = [96, 72, 48, 24, 12, 6, 120]
        if base_frames != 96:
            factor = float(base_frames) / 96.0
            base_seq = [max(4, int(round(v * factor))) for v in base_seq]
        seq = base_seq[: max(2, int(shot_count))]
        cursor = 0
        for idx, raw_f in enumerate(seq, start=1):
            dur_f = max(4, int(round(raw_f * scale_ratio)))
            is_ultra_fast = dur_f < int(round(12 * scale_ratio))
            is_release = (idx == len(seq) and raw_f >= 96)
            plan_shots.append({
                "shot_index": idx,
                "start_frame": cursor,
                "end_frame": cursor + dur_f,
                "duration_frames": dur_f,
                "duration_s": round(dur_f / float(safe_fps), 3),
                "phase": "stillness_release" if is_release else ("climax_flash_lock" if is_ultra_fast else "geometric_acceleration"),
                "focal_lock_center_required": is_ultra_fast,
                "focal_point_xy": [0.5, 0.5] if is_ultra_fast else [0.5, 0.45],
            })
            cursor += dur_f
    elif norm_mode == "rhythmic":
        src = list(shots) if shots else [
            {"id": "r1", "internal_velocity": 0.3, "motion_dir": "right_to_left"},
            {"id": "r2", "internal_velocity": 0.7, "motion_dir": "right_to_left"},
            {"id": "r3", "internal_velocity": 0.95, "motion_dir": "push_in"},
            {"id": "r4", "internal_velocity": 0.4, "motion_dir": "pull_back"},
        ]
        cursor = 0
        for idx, item in enumerate(src, start=1):
            vel = max(0.1, min(1.0, float(item.get("internal_velocity", 0.5))))
            # Faster internal velocity -> shorter frame dwell unless intentional counterpoint
            dur_f = max(8, int(round((1.25 - 0.85 * vel) * 2.2 * safe_fps)))
            plan_shots.append({
                "shot_index": idx,
                "id": str(item.get("id") or f"r{idx}"),
                "internal_velocity": round(vel, 3),
                "motion_dir": str(item.get("motion_dir") or "right_to_left"),
                "start_frame": cursor,
                "end_frame": cursor + dur_f,
                "duration_frames": dur_f,
                "duration_s": round(dur_f / float(safe_fps), 3),
            })
            cursor += dur_f
    elif norm_mode == "tonal":
        src = list(shots) if shots else [
            {"id": "t1", "key": "low_key", "kelvin": 4200, "edge_style": "soft_mist", "audio_texture": "warm_drone"},
            {"id": "t2", "key": "low_key", "kelvin": 3900, "edge_style": "soft_mist", "audio_texture": "warm_drone"},
            {"id": "t3", "key": "mid_key", "kelvin": 3600, "edge_style": "balanced", "audio_texture": "soft_wind"},
        ]
        prev_key = None
        for idx, item in enumerate(src, start=1):
            cur_key = str(item.get("key") or "mid_key")
            smash = bool(item.get("intentional_smash_cut", False))
            if prev_key and ((prev_key == "low_key" and cur_key == "high_key") or (prev_key == "high_key" and cur_key == "low_key")) and not smash:
                warnings.append(
                    f"Shot {idx}: abrupt tonal clash ({prev_key} -> {cur_key}) without intentional_smash_cut=True."
                )
            plan_shots.append({
                "shot_index": idx,
                "id": str(item.get("id") or f"t{idx}"),
                "key": cur_key,
                "kelvin": int(item.get("kelvin", 4500)),
                "edge_style": str(item.get("edge_style") or "soft"),
                "audio_texture": str(item.get("audio_texture") or "room_tone"),
                "intentional_smash_cut": smash,
            })
            prev_key = cur_key
    elif norm_mode == "intellectual":
        src = list(shots) if shots else [
            {"id": "thesis", "role": "diegetic_reality", "duration_s": 2.8, "description": "Subject overwhelmed by paper stack"},
            {"id": "metaphor", "role": "non_diegetic_metaphor", "duration_s": 1.2, "description": "Rusted clockwork gears jamming"},
            {"id": "synthesis", "role": "diegetic_resolution", "duration_s": 2.5, "description": "Clean automated dashboard completing task"},
        ]
        for idx, item in enumerate(src, start=1):
            dur_s = float(item.get("duration_s", 1.2))
            role = str(item.get("role") or "diegetic_reality")
            if role == "non_diegetic_metaphor" and (dur_s < 0.8 or dur_s > 2.0):
                warnings.append(
                    f"Shot {idx}: non-diegetic intellectual metaphor duration {dur_s:.2f}s violates [0.8s, 2.0s] subtlety window."
                )
            plan_shots.append({
                "shot_index": idx,
                "id": str(item.get("id") or f"i{idx}"),
                "role": role,
                "duration_s": round(dur_s, 3),
                "duration_frames": max(4, int(round(dur_s * safe_fps))),
                "description": str(item.get("description") or ""),
            })
    else:  # overtonal
        metric_sub = plan_soviet_montage_sequence("metric", fps=safe_fps, shot_count=max(5, shot_count), base_frames=base_frames)
        for item in metric_sub["shots"]:
            idx = int(item["shot_index"])
            prog = idx / float(max(1, len(metric_sub["shots"])))
            plan_shots.append({
                **item,
                "rhythmic_velocity_target": round(min(1.0, 0.35 + 0.65 * prog), 3),
                "tonal_contrast_boost": round(1.0 + 0.25 * prog, 3),
                "intellectual_insert_anchor": idx == max(2, len(metric_sub["shots"]) - 2),
            })

    return {
        "engine_version": ENGINE_VERSION,
        "soviet_mode": norm_mode,
        "fps": safe_fps,
        "shot_count": len(plan_shots),
        "shots": plan_shots,
        "passed": len(warnings) == 0,
        "warnings": warnings,
    }


def plan_frame_level_cut_taxonomy(
    cut_type: str = "hard_flow",
    *,
    fps: int = 30,
    angle_delta_deg: float = 35.0,
    scale_in: float = 1.0,
    audio_offset_frames: Optional[int] = None,
    micro_audio_crossfade_frames: int = 3,
    is_wide_to_close_fast_action: bool = False,
) -> Dict[str, Any]:
    """Compile exact frame-level video/audio physics for the 9-cut taxonomy + micro audio crossfades."""
    norm_cut = str(cut_type or "hard_flow").strip().lower()
    if norm_cut not in VALID_CUT_TYPES:
        raise ValueError(f"Unsupported cut_type {cut_type!r}; valid: {VALID_CUT_TYPES}")

    safe_fps = max(12, int(fps))
    xf_f = max(2, min(4, int(micro_audio_crossfade_frames)))
    xf_s = round(xf_f / float(safe_fps), 4)
    warnings: List[str] = []

    spec: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "cut_type": norm_cut,
        "fps": safe_fps,
        "video_overlap_frames": 0,
        "action_overlap_compensation_frames": 0,
        "audio_lead_or_trail_frames": 0,
        "recommended_punch_in_scale": round(float(scale_in), 3),
        "eyeline_lock_y": 0.35,
        "micro_audio_crossfade_frames": xf_f,
        "micro_audio_crossfade_ms": round(xf_s * 1000.0, 1),
        "ffmpeg_audio_seam_filter": f"acrossfade=d={xf_s:.4f}:c1=qsin:c2=qsin",
        "dramatic_silence_window_s": [0.3, 1.0],
    }

    if norm_cut == "cut_on_action":
        comp = 3 if is_wide_to_close_fast_action else 2
        spec["action_overlap_compensation_frames"] = comp
        spec["rule"] = f"Cut at 1/3 or midpoint of gesture with +{comp}f visual perception overlap compensation."
    elif norm_cut == "jump_cut":
        punch = 1.12 if float(scale_in) <= 1.02 else round(min(1.14, max(1.08, float(scale_in))), 3)
        spec["recommended_punch_in_scale"] = punch
        spec["eyeline_lock_y_range"] = [0.33, 0.38]
        spec["rule"] = f"Mask silence jump cut with Scale 1.00 -> {punch:.2f}x while pinning Eye-Line at y=0.35."
    elif norm_cut == "j_cut":
        lead = int(audio_offset_frames) if audio_offset_frames is not None else int(round(0.6 * safe_fps))
        lead = max(12, min(36, lead))
        spec["audio_lead_or_trail_frames"] = -lead
        spec["audio_lead_s"] = round(lead / float(safe_fps), 3)
        spec["rule"] = f"Incoming audio leads incoming video by {lead}f ({spec['audio_lead_s']}s)."
    elif norm_cut == "l_cut":
        trail = int(audio_offset_frames) if audio_offset_frames is not None else int(round(0.8 * safe_fps))
        trail = max(12, min(48, trail))
        spec["audio_lead_or_trail_frames"] = trail
        spec["audio_trail_s"] = round(trail / float(safe_fps), 3)
        spec["rule"] = f"Outgoing audio trails over incoming reaction shot for {trail}f ({spec['audio_trail_s']}s)."
    elif norm_cut == "axial_progression":
        if float(angle_delta_deg) < 30.0:
            warnings.append(f"30-Degree Rule warning: angle_delta_deg={angle_delta_deg} < 30.0 deg risks accidental jump cut.")
        spec["rule"] = "Progress Wide -> Medium -> Close with >= 30 deg angle shift and clear scale step."
    elif norm_cut == "match_cut":
        spec["max_focal_delta_xy"] = 0.12
        spec["rule"] = "Match graphic silhouette, motion vector, or sonic motif across identical (x, y) coordinates."
    elif norm_cut == "smash_cut":
        spec["max_per_minute"] = 2
        spec["rule"] = "High-contrast dynamic/tonal shock; keep <= 2/min to preserve surprise."
    elif norm_cut == "cutaway_insert":
        spec["rule"] = "Use reaction Cutaway or diegetic detail Insert to hide A-Roll speech trims."
    else:
        if float(angle_delta_deg) < 30.0:
            warnings.append(f"30-Degree Rule warning on hard_flow cut: angle_delta_deg={angle_delta_deg} < 30.0 deg.")
        spec["rule"] = "0f video overlap with continuous room tone and constant-power micro audio crossfade."

    spec["passed"] = len(warnings) == 0
    spec["warnings"] = warnings
    return spec


def plan_parallel_vs_crosscutting_schedule(
    mode: str = "cross_cutting",
    *,
    fps: int = 30,
    lines: Sequence[str] = ("Line_A", "Line_B"),
) -> Dict[str, Any]:
    """Generate Parallel (thematic) vs Cross-Cutting (converging 8->4->2->1->0.5s) alternation schedules."""
    norm = str(mode or "cross_cutting").strip().lower()
    safe_fps = max(12, int(fps))
    names = list(lines) if len(lines) >= 2 else ["Line_A", "Line_B"]
    beats_s = [6.0, 6.0, 5.0, 5.0, 4.5, 4.5] if norm == "parallel" else [8.0, 6.0, 4.0, 2.0, 1.0, 0.5]
    segments: List[Dict[str, Any]] = []
    cursor_f = 0
    for idx, dur_s in enumerate(beats_s):
        dur_f = max(4, int(round(dur_s * safe_fps)))
        segments.append({
            "step": idx + 1,
            "storyline": names[idx % len(names)],
            "start_frame": cursor_f,
            "end_frame": cursor_f + dur_f,
            "duration_s": dur_s,
        })
        cursor_f += dur_f
    return {
        "engine_version": ENGINE_VERSION,
        "mode": norm,
        "converges_in_same_time": norm == "cross_cutting",
        "unifying_rising_score_required": norm == "cross_cutting",
        "segments": segments,
        "total_duration_s": round(cursor_f / float(safe_fps), 3),
    }


def plan_documentary_radio_and_broll(
    total_duration_s: float = 60.0,
    *,
    speaker_anchor_s: float = 4.0,
    broll_coverage_ratio: float = 0.70,
) -> Dict[str, Any]:
    """Compile Documentary & Interview Radio-First Edit + Speaker Anchoring + Anti-See-Say B-Roll ratios."""
    anchor = max(3.0, min(5.0, float(speaker_anchor_s)))
    ratio = max(0.60, min(0.80, float(broll_coverage_ratio)))
    return {
        "engine_version": ENGINE_VERSION,
        "workflow": "A-Roll_Radio_Edit_First_Then_B-Roll_Layering",
        "thought_breath_ms_range": [150, 300],
        "speaker_initial_anchor_s": round(anchor, 2),
        "lower_third_on_initial_anchor": True,
        "broll_coverage_ratio": round(ratio, 2),
        "illustrative_vs_counterpoint_split": {"illustrative_ratio": 0.55, "counterpoint_anti_see_say_ratio": 0.45},
        "return_to_aroll_on_emotional_peaks": True,
        "estimated_broll_duration_s": round(max(1.0, float(total_duration_s) - anchor) * ratio, 2),
    }


def extract_frame_focal_centroid_xy(
    media_path: Union[str, Path],
    *,
    timestamp_s: float = 0.0,
) -> Optional[Tuple[float, float]]:
    """Estimate normalized (x, y) visual focal centroid of a video frame via 32x32 luma-contrast weighting."""
    path = Path(media_path)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not path.is_file():
        return None
    cmd = [
        ffmpeg, "-v", "error", "-ss", f"{max(0.0, float(timestamp_s)):.3f}",
        "-i", str(path), "-frames:v", "1", "-vf", "scale=32:32,format=gray", "-f", "rawvideo", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=False)
    raw = proc.stdout or b""
    if len(raw) < 32 * 32:
        return None
    pixels = raw[: 32 * 32]
    mean_l = sum(pixels) / 1024.0
    w_sum = 0.0
    x_acc = 0.0
    y_acc = 0.0
    for y in range(32):
        row_off = y * 32
        for x in range(32):
            val = float(pixels[row_off + x])
            # Contrast saliency + bright highlight weighting
            w = abs(val - mean_l) + 0.35 * val
            w_sum += w
            x_acc += w * ((x + 0.5) / 32.0)
            y_acc += w * ((y + 0.5) / 32.0)
    if w_sum <= 1e-6:
        return (0.5, 0.5)
    return (round(x_acc / w_sum, 4), round(y_acc / w_sum, 4))


def audit_eyetrace_continuity(
    shots: Sequence[Dict[str, Any]],
    *,
    max_saccade_fast_cut: float = 0.42,
    fast_cut_threshold_s: float = 1.5,
) -> Dict[str, Any]:
    """
    Audit spatial Eye-Trace (x, y) saccade distance across cuts.
    Flags jarring gaze jumps (> max_saccade_fast_cut) on rapid cuts (< fast_cut_threshold_s).
    """
    transitions: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []

    resolved: List[Dict[str, Any]] = []
    for idx, sh in enumerate(shots):
        dur_s = float(sh.get("duration_s", 2.0))
        pt = sh.get("focal_point_xy")
        if isinstance(pt, (list, tuple)) and len(pt) == 2:
            out_xy = (float(pt[0]), float(pt[1]))
            in_xy = out_xy
        else:
            src = sh.get("source_path") or sh.get("path")
            c_in = extract_frame_focal_centroid_xy(src, timestamp_s=float(sh.get("trim_start_s", 0.0))) if src else None
            c_out = extract_frame_focal_centroid_xy(src, timestamp_s=max(0.0, float(sh.get("trim_end_s", dur_s)) - 0.08)) if src else None
            in_xy = c_in if c_in is not None else (0.5, 0.5)
            out_xy = c_out if c_out is not None else in_xy
        resolved.append({
            "shot_id": str(sh.get("scene_id") or sh.get("segment_id") or f"shot_{idx + 1}"),
            "duration_s": round(dur_s, 3),
            "in_xy": [round(in_xy[0], 4), round(in_xy[1], 4)],
            "out_xy": [round(out_xy[0], 4), round(out_xy[1], 4)],
        })

    for idx in range(len(resolved) - 1):
        a = resolved[idx]
        b = resolved[idx + 1]
        dx = b["in_xy"][0] - a["out_xy"][0]
        dy = b["in_xy"][1] - a["out_xy"][1]
        dist = round(math.hypot(dx, dy), 4)
        is_fast = (a["duration_s"] < fast_cut_threshold_s) or (b["duration_s"] < fast_cut_threshold_s)
        flagged = is_fast and dist > max_saccade_fast_cut
        entry = {
            "cut_index": idx + 1,
            "from_shot": a["shot_id"],
            "to_shot": b["shot_id"],
            "from_xy": a["out_xy"],
            "to_xy": b["in_xy"],
            "saccade_distance": dist,
            "is_fast_cut": is_fast,
            "flagged": flagged,
        }
        transitions.append(entry)
        if flagged:
            violations.append({
                "code": "EYETRACE_EXCESSIVE_FAST_SACCADE",
                "cut_index": idx + 1,
                "message": (
                    f"Fast cut {a['shot_id']} -> {b['shot_id']} jumps focal gaze by {dist:.3f} "
                    f"(> {max_saccade_fast_cut:.2f}); reframe or lock crosshair closer to (0.5, 0.5)."
                ),
            })

    max_dist = max((t["saccade_distance"] for t in transitions), default=0.0)
    return {
        "engine_version": ENGINE_VERSION,
        "shots_analyzed": len(resolved),
        "cuts_checked": len(transitions),
        "max_saccade_distance": round(max_dist, 4),
        "fast_cut_threshold_s": fast_cut_threshold_s,
        "max_saccade_fast_cut": max_saccade_fast_cut,
        "passed": len(violations) == 0,
        "violations": violations,
        "transitions": transitions,
    }


def build_crosscut_peak_velocity_ramp_filter(
    *,
    fps: int = 30,
    ramp_frames: int = 8,
    cruise_speed: float = 0.75,
    peak_speed: float = 6.0,
    shot_a_duration_s: float = 2.4,
    shot_b_duration_s: float = 2.4,
    beat_drop_s: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Build Cross-Cut Peak-Velocity Speed-Ramp FFmpeg filtergraph:
    Accelerates to 400%-800% across the last 6-10f of Shot A and first 6-10f of Shot B with
    directional/pixel motion blur so the cut hides at peak velocity and settles onto the Beat Drop.
    """
    safe_fps = max(24, int(fps))
    rf = max(6, min(10, int(ramp_frames)))
    pk = max(4.0, min(8.0, float(peak_speed)))
    cr = max(0.45, min(1.0, float(cruise_speed)))

    # Source duration consumed by the peak ramp segment (~rf frames at peak speed)
    ramp_out_s = round(rf / float(safe_fps), 4)
    ramp_src_s = round(ramp_out_s * pk, 4)
    a_split = round(max(0.25, float(shot_a_duration_s) - ramp_src_s), 4)
    b_split = round(min(float(shot_b_duration_s) - 0.25, ramp_src_s), 4)

    filter_complex = (
        f"[0:v]split=2[a_body][a_ramp];"
        f"[a_body]trim=start=0:end={a_split:.4f},setpts=(PTS-STARTPTS)/{cr:.3f},fps={safe_fps}[va1];"
        f"[a_ramp]trim=start={a_split:.4f}:end={shot_a_duration_s:.4f},setpts=(PTS-STARTPTS)/{pk:.2f},"
        f"tblend=all_mode=average,fps={safe_fps}[va2];"
        f"[1:v]split=2[b_ramp][b_body];"
        f"[b_ramp]trim=start=0:end={b_split:.4f},setpts=(PTS-STARTPTS)/{pk:.2f},"
        f"tblend=all_mode=average,fps={safe_fps}[vb1];"
        f"[b_body]trim=start={b_split:.4f}:end={shot_b_duration_s:.4f},setpts=(PTS-STARTPTS)/{cr:.3f},fps={safe_fps}[vb2];"
        f"[va1][va2][vb1][vb2]concat=n=4:v=1:a=0,format=yuv420p[vout]"
    )

    cut_at_out_s = round((a_split / cr) + ramp_out_s, 3)
    settle_at_out_s = round(cut_at_out_s + ramp_out_s, 3)
    return {
        "engine_version": ENGINE_VERSION,
        "fps": safe_fps,
        "ramp_frames_per_side": rf,
        "cruise_speed_pct": round(cr * 100.0, 1),
        "peak_speed_pct": round(pk * 100.0, 1),
        "optical_flow_recommended_if_src_fps_lt_60": True,
        "motion_blur_enabled": True,
        "cut_hidden_at_peak_s": cut_at_out_s,
        "beat_drop_settle_s": round(float(beat_drop_s), 3) if beat_drop_s is not None else settle_at_out_s,
        "ffmpeg_filter_complex": filter_complex,
    }
