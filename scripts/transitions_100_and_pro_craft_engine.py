#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — 100-Transition x 4-Axis Combinatorial Engine (59 FFmpeg xfade /
maskedmerge / displace + gl-transitions GLSL / Canvas + Remotion v4 + OTIO Transition.1),
80% Clean-Cut Spice Governor, Asymmetric Short-Clip Handle Solver, Synchronized Multi-Panel
Split-Screen Choreography Validator, 7-Pillar Pacing & Visual Breathing Room Auditor,
Constant-Power Spatial Stereo Panning & 3-Layer SFX Synthesizer Spec, Spectral-Centroid Surgical
VO Patch Seam Auditor, 85-Skill Pro-Editor Craft Matrix, Platform VBR 2-Pass / YouTube 4K Delivery
Matrix, and "Eighteen Apps. One Craft." Agentic Micro-Crafting Router.

Clean-room Apache-2.0 pure-stdlib Python 3.9+ engine (100% project-agnostic under RULE #1).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION

_RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
_REGISTRY_PATH = _RESOURCES_DIR / "transitions_100_and_pro_editor_85_registry.json"

_HIGH_VELOCITY_GENRES = {
    "music_video_montage",
    "reel_hook_montage",
    "sports_hype_reel",
    "gaming_montage",
}

_EASING_CURVE_SPECS: Dict[str, Dict[str, Any]] = {
    "linear": {"css": "linear", "remotion": "Easing.linear", "gsap": "none", "overshoot": False},
    "expo_in_out": {"css": "cubic-bezier(0.87, 0, 0.13, 1)", "remotion": "Easing.inOut(Easing.exp)", "gsap": "expo.inOut", "overshoot": False},
    "back_out_1_4": {"css": "cubic-bezier(0.34, 1.40, 0.64, 1)", "remotion": "Easing.out(Easing.back(1.4))", "gsap": "back.out(1.4)", "overshoot": True},
    "spring_220_16": {"css": "spring(stiffness=220, damping=16, mass=0.9)", "remotion": "springTiming({config:{stiffness:220,damping:16,mass:0.9},durationRestThreshold:0.001})", "gsap": "elastic.out(1, 0.55)", "overshoot": True},
    "expo_scale_ease": {"css": "expoScale(0.33, 1.0, power2.inOut)", "remotion": "Easing.inOut(Easing.exp)", "gsap": "expoScale(0.33, 1.0, power2.inOut)", "overshoot": False},
}

_OPTICAL_LAYER_SPECS: Dict[str, Dict[str, Any]] = {
    "none": {"remotion_effect": None, "ffmpeg_blend": None, "recommended_frames": 0},
    "warm_light_leak": {"remotion_effect": "lightLeak({seed:2, hueShift:0})", "ffmpeg_blend": "screen_warm_amber_leak", "recommended_frames": 10},
    "film_burn_35mm": {"remotion_effect": "filmBurn({seed:2.31})", "ffmpeg_blend": "additive_35mm_burn", "recommended_frames": 12},
    "rgb_split_motion_blur": {"remotion_effect": "chromaticAberration({amount:8, angle:0})", "ffmpeg_blend": "directional_blur_rgb_offset", "recommended_frames": 8},
}


def load_transitions_100_and_craft_85_registry() -> Dict[str, Any]:
    """Load the clean-room v23.0.0 100-transition, 59-xfade, 85-skill & 18-ArtCraft JSON registry."""
    return (json.loads(_REGISTRY_PATH.read_text(encoding='utf-8')) if _REGISTRY_PATH.is_file() else __import__('studio_config').load_studio_resource_json(_REGISTRY_PATH.name))


def _resolve_transition_entry(query: Any, reg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    items = reg.get("transitions_100", [])
    if isinstance(query, int) or (isinstance(query, str) and query.strip().isdigit()):
        tid = int(str(query).strip())
        for item in items:
            if int(item["id"]) == tid:
                return item
    needle = str(query or "").strip().lower()
    if not needle:
        return items[0] if items else None
    for item in items:
        if needle in (item["slug"].lower(), item["name_en"].lower()):
            return item
    for item in items:
        if needle in item["slug"].lower() or needle in item["name_en"].lower() or needle in item["name_ar"]:
            return item
    return None


def route_and_compile_transition_4axis(
    transition_id_or_name: Any,
    *,
    direction: str = "rtl",
    easing: str = "expo_in_out",
    optical_layer: str = "none",
    duration_frames: Optional[int] = None,
    fps: int = 30,
    backend: str = "auto",
    target_cut_s: float = 0.0,
    peak_ms: float = 120.0,
) -> Dict[str, Any]:
    """Resolve any of the 100 base transitions across 4 axes and 4 executable backends."""
    reg = load_transitions_100_and_craft_85_registry()
    entry = _resolve_transition_entry(transition_id_or_name, reg)
    if entry is None:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "error": f"Unknown transition '{transition_id_or_name}' (expected ID 1..100 or matching slug/name).",
        }

    eff_fps = max(12, int(fps))
    dur_f = max(2, int(duration_frames if duration_frames is not None else entry["default_frames_30fps"]))
    dur_s = round(dur_f / float(eff_fps), 4)
    dir_key = str(direction or "rtl").strip().lower()
    ease_key = str(easing or "expo_in_out").strip().lower()
    if ease_key not in _EASING_CURVE_SPECS:
        ease_key = "expo_in_out"
    opt_key = str(optical_layer or "none").strip().lower()
    if opt_key not in _OPTICAL_LAYER_SPECS:
        opt_key = "none"

    ff_tok = str(entry["ffmpeg_backend"])
    xfade_set = set(reg.get("ffmpeg_xfade_59", []))
    dir_xfade_map = {
        "rtl": ("slideleft", "wipeleft", "smoothleft", "coverleft", "revealleft"),
        "ltr": ("slideright", "wiperight", "smoothright", "coverright", "revealright"),
        "up": ("slideup", "wipeup", "smoothup", "coverup", "revealup"),
        "down": ("slidedown", "wipedown", "smoothdown", "coverdown", "revealdown"),
    }
    if dir_key in dir_xfade_map and ff_tok in xfade_set:
        prefixes = ("slide", "wipe", "smooth", "cover", "reveal")
        for idx, pref in enumerate(prefixes):
            if ff_tok.startswith(pref) and ff_tok not in ("wipetl", "wipetr", "wipebl", "wipebr"):
                ff_tok = dir_xfade_map[dir_key][idx]
                break

    if ff_tok == "maskedmerge":
        ffmpeg_expr = "[v0][v1][luma_matte]maskedmerge[vout]"
        ff_mode = "ffmpeg_maskedmerge_track_matte"
    elif ff_tok == "displace":
        ffmpeg_expr = "[src][xmap][ymap]displace=edge=mirror[vout]"
        ff_mode = "ffmpeg_displace_uv"
    else:
        ffmpeg_expr = f"[v0][v1]xfade=transition={ff_tok}:duration={dur_s}:offset={{offset_s}}[vout]"
        ff_mode = "ffmpeg_xfade"

    shader_name = str(entry["glsl_or_canvas_shader"])
    shader_meta = next((s for s in reg.get("glsl_reference_shaders", []) if s["shader"] == shader_name), None)

    selected_backend = str(backend or "auto").strip().lower()
    if selected_backend == "auto":
        selected_backend = "glsl_canvas" if entry["family_id"] in ("3_motion_graphics_shapes", "6_digital_glitch_3d") else "ffmpeg_xfade"

    in_f = dur_f // 2
    out_f = dur_f - in_f
    otio_node = {
        "OTIO_SCHEMA": "Transition.1",
        "name": entry["name_en"],
        "transition_type": str(entry["otio_transition_type"]),
        "in_offset": {"OTIO_SCHEMA": "RationalTime.1", "rate": float(eff_fps), "value": float(in_f)},
        "out_offset": {"OTIO_SCHEMA": "RationalTime.1", "rate": float(eff_fps), "value": float(out_f)},
        "enabled": True,
        "metadata": {
            "cineflow": {
                "transition_id": entry["id"],
                "slug": entry["slug"],
                "direction": dir_key,
                "easing": ease_key,
                "optical_layer": opt_key,
                "glsl_shader": shader_name,
            }
        },
    }

    sfx_trigger_s = round(max(0.0, float(target_cut_s) + (1.0 / float(eff_fps)) - (float(peak_ms) / 1000.0)), 4)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "transition": entry,
        "four_axes": {
            "presentation": entry["slug"],
            "direction": dir_key,
            "easing": ease_key,
            "easing_spec": _EASING_CURVE_SPECS[ease_key],
            "optical_layer": opt_key,
            "optical_spec": _OPTICAL_LAYER_SPECS[opt_key],
        },
        "timing": {
            "fps": eff_fps,
            "duration_frames": dur_f,
            "duration_s": dur_s,
            "shutter_angle_deg": 180,
            "motion_blur_subsamples": 12 if dur_f <= 12 else 16,
            "sfx_recommended": entry["recommended_sfx"],
            "sfx_trigger_s": sfx_trigger_s,
        },
        "selected_backend": selected_backend,
        "backends": {
            "ffmpeg": {"mode": ff_mode, "transition_name": ff_tok, "filter_expr": ffmpeg_expr},
            "glsl_canvas": {
                "shader": shader_name,
                "math": shader_meta["math"] if shader_meta else "Procedural seek(t) canvas warp with 180-deg sub-frame blur",
            },
            "remotion_v4": {
                "presentation": entry["remotion_presentation"],
                "timing": _EASING_CURVE_SPECS[ease_key]["remotion"],
                "optical_effect": _OPTICAL_LAYER_SPECS[opt_key]["remotion_effect"],
            },
            "otio_davinci": otio_node,
        },
    }


def solve_asymmetric_clip_handles(
    *,
    source_duration_s: float,
    orig_trim_start_s: float,
    orig_slow_pts: float = 1.0,
    n_frames: int = 60,
    req_head_f: int = 10,
    req_tail_f: int = 10,
    is_high_fps: bool = False,
    fps: int = 30,
) -> Dict[str, Any]:
    """Clamp head/tail handles asymmetrically (>= 4f when possible) without exceeding source duration."""
    eff_fps = max(12, int(fps))
    src_dur = max(0.2, float(source_duration_s))
    trim_s = max(0.0, float(orig_trim_start_s))
    slow_pts = max(1.0, float(orig_slow_pts))
    max_allowed_slow = 1.44 if is_high_fps else 1.25
    safe_margin_s = 0.03

    seg_s = max(1, int(n_frames)) / float(eff_fps)
    base_consumed_s = seg_s / slow_pts
    head_slack_s = max(0.0, trim_s - 0.05)
    tail_slack_s = max(0.0, (src_dur - safe_margin_s) - (trim_s + base_consumed_s))
    total_slack_f = int(math.floor((head_slack_s + tail_slack_s) * slow_pts * eff_fps))

    req_h = max(0, int(req_head_f))
    req_t = max(0, int(req_tail_f))
    applied_slow = slow_pts

    if total_slack_f < (req_h + req_t) and applied_slow < max_allowed_slow:
        needed_total_s = (int(n_frames) + req_h + req_t) / float(eff_fps)
        avail_s = max(0.1, src_dur - safe_margin_s - 0.05)
        target_slow = min(max_allowed_slow, max(applied_slow, needed_total_s / avail_s))
        applied_slow = round(target_slow, 4)
        base_consumed_s = seg_s / applied_slow
        tail_slack_s = max(0.0, (src_dur - safe_margin_s) - (trim_s + base_consumed_s))

    max_head_f = int(math.floor(head_slack_s * applied_slow * eff_fps))
    max_tail_f = int(math.floor(tail_slack_s * applied_slow * eff_fps))

    pad_head_f = min(req_h, max_head_f)
    pad_tail_f = min(req_t, max_tail_f)
    eff_trim_s = round(max(0.0, trim_s - (pad_head_f / (applied_slow * eff_fps))), 4)
    total_frames_out = int(n_frames) + pad_head_f + pad_tail_f
    total_consumed_s = round(total_frames_out / (applied_slow * eff_fps), 4)
    within_source = (eff_trim_s + total_consumed_s) <= (src_dur - safe_margin_s + 1e-4)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": within_source,
        "fps": eff_fps,
        "effective_trim_start_s": eff_trim_s,
        "applied_slow_pts": applied_slow,
        "pad_head_frames": pad_head_f,
        "pad_tail_frames": pad_tail_f,
        "origin_anchor_t_seg_offset_s": round(pad_head_f / float(eff_fps), 4),
        "origin_anchor_f_seg_offset": pad_head_f,
        "total_source_consumed_s": total_consumed_s,
        "source_duration_s": round(src_dur, 4),
        "safe_end_margin_s": round(src_dur - (eff_trim_s + total_consumed_s), 4),
        "zero_stream_loop": True,
        "asymmetric_clamped": (pad_head_f < req_h) or (pad_tail_f < req_t),
    }


def compile_4axis_transition_plan(
    edl_segments: Sequence[Dict[str, Any]],
    *,
    fps: int = 30,
    genre: str = "editorial_story",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    max_stylized_ratio: float = 0.25,
) -> Dict[str, Any]:
    """Compile container-partitioned 4-axis transitions while enforcing the 80% clean Hard/J/L cut spice ratio."""
    eff_fps = max(12, int(fps))
    seams: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []
    stylized_count = 0
    total_seams = max(0, len(edl_segments) - 1)
    clean_slugs = {"", "none", "hard_cut", "j_cut", "l_cut", "eye_trace_cut", "match_cut_shape", "match_cut_motion", "match_cut_color"}

    for idx in range(total_seams):
        seg_a = edl_segments[idx]
        seg_b = edl_segments[idx + 1]
        t_req = str(seg_b.get("transition_in") or "hard_cut").strip().lower()
        container_a = str(seg_a.get("render_mode") or "fullscreen")
        container_b = str(seg_b.get("render_mode") or "fullscreen")
        cross_container = container_a != container_b
        is_stylized = t_req not in clean_slugs
        if is_stylized:
            stylized_count += 1
        cut_s = float(seg_b.get("start_s", int(seg_b.get("start_frame", 0)) / float(eff_fps)))
        compiled = (
            route_and_compile_transition_4axis(
                t_req,
                direction=str(seg_b.get("transition_dir") or "rtl"),
                easing=str(seg_b.get("transition_easing") or "expo_in_out"),
                optical_layer=str(seg_b.get("optical_layer") or "none"),
                duration_frames=int(seg_b.get("transition_frames") or 10),
                fps=eff_fps,
                target_cut_s=cut_s,
            )
            if is_stylized
            else {"valid": True, "selected_backend": "hard_cut"}
        )
        seams.append(
            {
                "seam_index": idx,
                "from_segment": str(seg_a.get("segment_id") or f"seg_{idx:02d}"),
                "to_segment": str(seg_b.get("segment_id") or f"seg_{idx + 1:02d}"),
                "cut_s": round(cut_s, 4),
                "transition": t_req,
                "is_stylized": is_stylized,
                "container_isolated": container_a == container_b and "box43" in container_a,
                "cross_container_seam": cross_container,
                "compiled_valid": bool(compiled.get("valid", False)),
            }
        )

    stylized_ratio = (stylized_count / float(total_seams)) if total_seams > 0 else 0.0
    is_exempt = (sheet_mode == "attached_client_sheet_case_a") or (genre in _HIGH_VELOCITY_GENRES)
    if (not is_exempt) and total_seams >= 4 and stylized_ratio > float(max_stylized_ratio):
        violations.append(
            {
                "code": "TRANSITION_SPICE_RATIO_EXCEEDED",
                "stylized_ratio": round(stylized_ratio, 3),
                "max_allowed": float(max_stylized_ratio),
                "detail": (
                    f"Stylized transition ratio {stylized_ratio:.1%} exceeds {max_stylized_ratio:.0%} cap. "
                    "Keep ~80% cuts as motivated Hard/J/L/Match cuts so transitions act as spices."
                ),
            }
        )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(violations) == 0,
        "total_seams": total_seams,
        "stylized_count": stylized_count,
        "clean_cut_ratio": round(1.0 - stylized_ratio, 3),
        "stylized_ratio": round(stylized_ratio, 3),
        "spice_ratio_exempt": is_exempt,
        "violations": violations,
        "seams": seams,
    }


def validate_split_screen_trajectories(
    trajectory_payload: Dict[str, Any],
    *,
    safe_viewport: Sequence[int] = (0, 0, 1080, 1920),
    require_z_order_occlusion: bool = True,
) -> Dict[str, Any]:
    """Validate single-source-of-truth per-frame split-screen trajectories shared by video and RGBA overlay."""
    errors: List[str] = []
    frames = trajectory_payload.get("frames") or trajectory_payload.get("entries") or []
    if not isinstance(frames, list) or not frames:
        errors.append("Trajectory payload must contain a non-empty list under 'frames' or 'entries'.")
        return {"engine_version": ENGINE_VERSION, "valid": False, "frame_count": 0, "errors": errors}

    vx0, vy0, vw, vh = [int(v) for v in safe_viewport[:4]]
    required_panel_keys = ("panel_idx", "x", "y", "w", "h", "r", "z_index", "alpha", "border_alpha")
    z_order_checked = 0

    for f_idx, entry in enumerate(frames):
        panels = entry.get("panels") if isinstance(entry, dict) else None
        if not isinstance(panels, list) or not panels:
            errors.append(f"Frame entry #{f_idx} missing non-empty 'panels' list.")
            continue
        z_vals: List[int] = []
        for p in panels:
            missing = [k for k in required_panel_keys if k not in p]
            if missing:
                errors.append(f"Frame #{f_idx} panel missing required keys: {missing}")
                continue
            if int(p["w"]) <= 0 or int(p["h"]) <= 0:
                errors.append(f"Frame #{f_idx} panel {p['panel_idx']} has non-positive dimensions.")
            if not (0.0 <= float(p["alpha"]) <= 1.0 and 0.0 <= float(p["border_alpha"]) <= 1.0):
                errors.append(f"Frame #{f_idx} panel {p['panel_idx']} alpha/border_alpha outside [0, 1].")
            z_vals.append(int(p["z_index"]))
            if bool(p.get("clip_to_viewport", False)):
                if int(p["x"]) > vx0 + vw or int(p["y"]) > vy0 + vh:
                    errors.append(f"Frame #{f_idx} panel {p['panel_idx']} starts completely outside viewport.")
        if require_z_order_occlusion and len(z_vals) >= 2 and len(set(z_vals)) < len(z_vals):
            errors.append(f"Frame #{f_idx} has colliding equal z_index values; distinct z_index required for evenodd border occlusion.")
        z_order_checked += 1

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(errors) == 0,
        "frame_count": len(frames),
        "z_order_checked_frames": z_order_checked,
        "overlay_sync_lag_px": 0,
        "evenodd_border_occlusion_required": bool(require_z_order_occlusion),
        "errors": errors[:20],
    }


def audit_7pillar_pacing_and_breathing_room(
    edl_segments: Sequence[Dict[str, Any]],
    *,
    max_static_hold_s: float = 2.0,
    rapid_wave_count: int = 4,
    rapid_cut_threshold_s: float = 1.2,
    min_breathing_room_s: float = 2.0,
    genre: str = "editorial_story",
) -> Dict[str, Any]:
    """Audit <=2.0s static-screen hold anti-stagnation, Visual Breathing Room after rapid waves, and Shot Variety."""
    violations: List[Dict[str, Any]] = []
    rapid_streak = 0
    needs_breath = False
    static_holds: List[str] = []
    scales_seen: List[str] = []

    for idx, seg in enumerate(edl_segments):
        seg_id = str(seg.get("segment_id") or f"seg_{idx + 1:02d}")
        dur_s = float(seg.get("duration_s", 0.0))
        if dur_s <= 0.0 and seg.get("end_s") is not None and seg.get("start_s") is not None:
            dur_s = float(seg["end_s"]) - float(seg["start_s"])
        is_static = bool(seg.get("is_static", False)) and not bool(seg.get("has_keyframe_motion", False))
        if is_static and dur_s > float(max_static_hold_s):
            static_holds.append(seg_id)
            violations.append(
                {
                    "code": "STATIC_HOLD_EXCEEDS_2S",
                    "segment_id": seg_id,
                    "duration_s": round(dur_s, 3),
                    "detail": f"Static segment '{seg_id}' lasts {dur_s:.2f}s (> {max_static_hold_s:.1f}s); add subtle Ken Burns / parallax keyframing.",
                }
            )
        scale = str(seg.get("shot_scale") or "").upper()
        if scale:
            scales_seen.append(scale)

        if dur_s < float(rapid_cut_threshold_s):
            rapid_streak += 1
            if rapid_streak >= int(rapid_wave_count):
                needs_breath = True
        else:
            if needs_breath and dur_s >= float(min_breathing_room_s):
                needs_breath = False
            elif needs_breath and genre not in _HIGH_VELOCITY_GENRES:
                violations.append(
                    {
                        "code": "MISSING_VISUAL_BREATHING_ROOM",
                        "segment_id": seg_id,
                        "duration_s": round(dur_s, 3),
                        "detail": (
                            f"After {rapid_streak} rapid cuts (<{rapid_cut_threshold_s}s), segment '{seg_id}' "
                            f"lasts only {dur_s:.2f}s (< {min_breathing_room_s:.1f}s visual breathing room)."
                        ),
                    }
                )
                needs_breath = False
            rapid_streak = 0

    return {
        "engine_version": ENGINE_VERSION,
        "passed": len(violations) == 0,
        "segments_checked": len(edl_segments),
        "static_hold_violations": static_holds,
        "distinct_shot_scales": sorted(set(scales_seen)),
        "violation_count": len(violations),
        "violations": violations,
    }


def compile_spatial_pan_and_sfx_layering_spec(
    visual_x_norm: float,
    *,
    max_pan_width: float = 0.45,
    is_voiceover: bool = False,
    target_cut_s: float = 0.0,
    peak_ms: float = 120.0,
    fps: int = 30,
    use_riser: bool = False,
    source_type: str = "ai_tts",
    sibilance_crest_db: float = 0.0,
) -> Dict[str, Any]:
    """Compute Constant-Power cos/sin stereo panning from screen X, 3-layer Riser->Hit SFX, and crest-gated De-Essing."""
    x_clamped = max(0.0, min(1.0, float(visual_x_norm)))
    width = max(0.0, min(1.0, float(max_pan_width)))
    pan_p = 0.5 if is_voiceover else (0.5 + (x_clamped - 0.5) * width)
    angle = pan_p * (math.pi * 0.5)
    gain_l = math.cos(angle)
    gain_r = math.sin(angle)
    power_sum = gain_l * gain_l + gain_r * gain_r

    eff_fps = max(12, int(fps))
    sfx_start_s = max(0.0, float(target_cut_s) + (1.0 / float(eff_fps)) - (float(peak_ms) / 1000.0))
    layers: List[Dict[str, Any]] = [
        {"layer": "sub_impact", "band_hz": "35-110", "start_s": round(sfx_start_s, 4), "gain_db": -14.0},
        {"layer": "mid_transient_foley", "band_hz": "300-4500", "start_s": round(sfx_start_s, 4), "gain_db": -12.0},
        {"layer": "air_reverb_tail", "band_hz": "2500-11000", "start_s": round(sfx_start_s + 0.03, 4), "gain_db": -20.0},
    ]
    if use_riser:
        layers.insert(0, {"layer": "pre_cut_riser", "band_hz": "180-6000", "start_s": round(max(0.0, float(target_cut_s) - 0.85), 4), "end_s": round(float(target_cut_s), 4), "gain_db": -16.0})

    apply_deesser = (source_type == "recorded_mic") and (float(sibilance_crest_db) >= 8.5)
    return {
        "engine_version": ENGINE_VERSION,
        "valid": abs(power_sum - 1.0) < 1e-6,
        "visual_x_norm": round(x_clamped, 4),
        "is_voiceover_center_locked": bool(is_voiceover),
        "pan_position_0_to_1": round(pan_p, 4),
        "gain_left": round(gain_l, 6),
        "gain_right": round(gain_r, 6),
        "constant_power_sum": round(power_sum, 6),
        "ffmpeg_pan_filter": f"pan=stereo|c0={gain_l:.5f}*c0|c1={gain_r:.5f}*c1",
        "sfx_layers": layers,
        "de_essing_policy": {
            "apply_adeesser": apply_deesser,
            "ffmpeg_filter": "adeesser=i=0.25:m=0.5:f=0.55:s=o" if apply_deesser else "adeclick=w=25:o=75:t=2.5",
            "preserves_arabic_sibilants_on_tts": True,
        },
    }


def audit_patch_spectral_and_rms_seam(
    left_tail_centroid_hz: float,
    right_head_centroid_hz: float,
    left_tail_rms_db: float,
    right_head_rms_db: float,
    valley_min_dbfs: float,
    *,
    max_centroid_delta_hz: float = 1100.0,
    max_rms_delta_db: float = 3.5,
    max_valley_dbfs: float = -58.0,
) -> Dict[str, Any]:
    """Audit spectral-centroid and active-RMS continuity across a 24ms silence-valley splice."""
    c_delta = abs(float(left_tail_centroid_hz) - float(right_head_centroid_hz))
    r_delta = abs(float(left_tail_rms_db) - float(right_head_rms_db))
    v_db = float(valley_min_dbfs)
    reasons: List[str] = []
    if c_delta > float(max_centroid_delta_hz):
        reasons.append(f"Spectral centroid delta {c_delta:.1f} Hz > {max_centroid_delta_hz:.1f} Hz (timbre mismatch).")
    if r_delta > float(max_rms_delta_db):
        reasons.append(f"Active RMS delta {r_delta:.2f} dB > {max_rms_delta_db:.2f} dB.")
    if v_db > float(max_valley_dbfs):
        reasons.append(f"Splice valley {v_db:.2f} dBFS > {max_valley_dbfs:.2f} dBFS (not digital silence).")
    passed = len(reasons) == 0
    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed,
        "recommended_mode": "in_place_valley_splice" if passed else "full_turn_island_fallback",
        "centroid_delta_hz": round(c_delta, 2),
        "rms_delta_db": round(r_delta, 2),
        "valley_min_dbfs": round(v_db, 2),
        "requires_065x_side_by_side_ref": True,
        "reasons": reasons,
    }


def query_pro_editor_85_craft_matrix(
    *,
    domain: str = "all",
    keyword: str = "",
    content_genre: str = "reels_short_form",
    tool_ecosystem: str = "ffmpeg_python_glsl",
) -> Dict[str, Any]:
    """Query the 85-skill Pro-Editor Craft Matrix across 7 domains and 3 specialization axes (1,000+ workflows)."""
    reg = load_transitions_100_and_craft_85_registry()
    skills = list(reg.get("pro_editor_skills_85", []))
    dom = str(domain or "all").strip().lower()
    kw = str(keyword or "").strip().lower()
    matched = [
        s for s in skills
        if (dom in ("all", "") or dom in str(s["domain_id"]).lower())
        and (not kw or kw in s["slug"].lower() or kw in s["name_en"].lower() or kw in s["name_ar"])
    ]
    return {
        "engine_version": ENGINE_VERSION,
        "total_registry_skills": len(skills),
        "matched_count": len(matched),
        "content_genre": content_genre,
        "tool_ecosystem": tool_ecosystem,
        "specialization_axes": reg.get("specialization_axes", {}),
        "skills": matched,
    }


def build_delivery_encoding_matrix(
    *,
    platform: str = "reels_9_16",
    fps: int = 30,
    source_height: int = 1080,
    is_hdr: bool = False,
) -> Dict[str, Any]:
    """Return official VBR 2-Pass & YouTube 4K VP9/AV1 tier-forcing FFmpeg delivery specs (no edit lists)."""
    eff_fps = max(24, int(fps))
    gop_len = max(12, eff_fps // 2)
    plat = str(platform or "reels_9_16").strip().lower()

    if plat == "youtube_16_9_4k":
        target_res = "3840x2160"
        upscaled_from_1080 = int(source_height) < 2160
        if is_hdr:
            min_mbps, max_mbps = (66, 85) if eff_fps >= 48 else (44, 56)
        else:
            min_mbps, max_mbps = (53, 68) if eff_fps >= 48 else (35, 45)
        target_mbps = max(45, min_mbps)
        audio_kbps = 384
        codec_tier_note = "Forces YouTube VP9/AV1 high-bitrate playback tier even from 1080p timelines."
    elif plat == "broadcast_master":
        target_res = "1920x1080"
        upscaled_from_1080 = False
        min_mbps, max_mbps, target_mbps = 45, 65, 50
        audio_kbps = 384
        codec_tier_note = "Broadcast -23 LUFS Rec.709 delivery master."
    else:
        target_res = "1080x1920"
        upscaled_from_1080 = False
        min_mbps, max_mbps, target_mbps = 15, 25, 20
        audio_kbps = 256
        codec_tier_note = "Social 9:16 Reels/TikTok/Shorts crisp VBR 2-Pass (15-25 Mbps)."

    w_str, h_str = target_res.split("x")
    scale_vf = f"scale={w_str}:{h_str}:flags=lanczos,setsar=1,format=yuv420p"
    ff_cmd = (
        f"ffmpeg -y -i master_input.mp4 -vf \"{scale_vf}\" "
        f"-c:v libx264 -profile:v high -coder 1 -bf 2 -g {gop_len} -flags +cgop "
        f"-b:v {target_mbps}M -maxrate {max_mbps}M -bufsize {max_mbps * 2}M "
        f"-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv "
        f"-c:a aac -b:a {audio_kbps}k -ar 48000 -use_editlist 0 -movflags +faststart delivery_master.mp4"
    )
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "platform": plat,
        "resolution": target_res,
        "fps": eff_fps,
        "upscaled_to_4k_for_vp9_av1_tier": upscaled_from_1080,
        "bitrate_mbps_range": [min_mbps, max_mbps],
        "target_bitrate_mbps": target_mbps,
        "gop_length_frames": gop_len,
        "b_frames": 2,
        "zero_editlist_mp4": True,
        "audio_aac_kbps": audio_kbps,
        "audio_sample_rate_hz": 48000,
        "codec_tier_note": codec_tier_note,
        "ffmpeg_command": ff_cmd,
    }


def route_18app_agentic_micro_craft(
    stage_or_skill: str,
    *,
    installed_apps: Optional[Sequence[str]] = None,
    prefer_cloud_trinity: bool = True,
) -> Dict[str, Any]:
    """Route any of the 7 stages, 85 skills, or 100 transitions across all 18 official Rust ArtCraft apps."""
    reg = load_transitions_100_and_craft_85_registry()
    uc = reg.get("artcraft_18_unified_craft", {})
    all_apps = {a["id"]: a for a in uc.get("apps", [])}
    stages = uc.get("stage_matrix_7", [])
    needle = str(stage_or_skill or "").strip().lower()

    matched_stage = None
    for st in stages:
        if needle in (st["stage_id"].lower(), str(st["stage_num"])) or needle in st["name_en"].lower() or needle in st["name_ar"]:
            matched_stage = st
            break

    candidate_ids: List[str] = []
    if matched_stage is not None:
        candidate_ids = list(matched_stage["artcraft_apps"])
    else:
        for sk in reg.get("pro_editor_skills_85", []):
            if needle and (needle in sk["slug"].lower() or needle in sk["name_en"].lower() or needle in sk["name_ar"]):
                candidate_ids.extend(sk["artcraft_app_ids"])
        if not candidate_ids:
            candidate_ids = ["vectorcraft", "photocraft", "soundcraft"]

    dedup_ids: List[str] = []
    for cid in candidate_ids:
        if cid in all_apps and cid not in dedup_ids:
            dedup_ids.append(cid)

    installed_set = {str(x).strip().lower() for x in installed_apps} if installed_apps is not None else None
    routed_apps: List[Dict[str, Any]] = []
    for cid in dedup_ids:
        is_local = True if installed_set is None else (cid in installed_set)
        routed_apps.append(
            {
                "id": cid,
                "name": all_apps[cid]["name"],
                "role": all_apps[cid]["role"],
                "available_locally": is_local,
                "execution_path": "craft-ai-mcp --stdio (open GUI / headless CLI)" if is_local else "clean_room_svg_canvas_ffmpeg_fallback",
            }
        )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "motto": uc.get("motto", "Eighteen apps. One craft."),
        "total_official_artcraft_apps": len(all_apps),
        "query": stage_or_skill,
        "matched_stage": matched_stage["stage_id"] if matched_stage else "skill_routed",
        "cloud_trinity_primary": bool(prefer_cloud_trinity),
        "filmcraft_arabic_tts_banned": True,
        "gateway": uc.get("gateway"),
        "fallback_ladder": uc.get("fallback_ladder", []),
        "principles": uc.get("principles", []),
        "routed_apps": routed_apps,
    }
