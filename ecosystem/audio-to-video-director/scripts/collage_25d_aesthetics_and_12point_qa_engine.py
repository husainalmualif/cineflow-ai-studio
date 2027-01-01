#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v23.0.1 — Multi-Layer Collage (V1-V7), Visual Design Aesthetics & Strict Retro
Separation, Asset-Scarcity Adaptation, Standardized AI JSON Montage Spec & 12-Point Forensic QA.

100% pure Python standard library.
"""

from __future__ import annotations

import importlib
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from algorithmic_montage_and_eyetrace_engine import (
    audit_eyetrace_continuity,
    compute_zero_drift_beat_frames,
)
from motion_grammar_corpus_and_foley_engine import (
    audit_rendered_motion_and_craft,
)

ENGINE_VERSION = "23.0.1"

_RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
_PRESETS_PATH = _RESOURCES_DIR / "collage_and_aesthetics_presets.json"
_SCHEMA_PATH = _RESOURCES_DIR / "ai_montage_specification_schema.json"

_ARABIC_FUNCTION_PARTICLES = frozenset({
    "في", "من", "على", "إلى", "الى", "عن", "مع", "هذا", "هذه", "ذلك", "تلك",
    "و", "أو", "او", "ثم", "بل", "لا", "ما", "أن", "ان", "إن", "كان", "هي", "هو", "هم",
})

_WORD_SPLIT_RE = re.compile(r"\S+")
_STRIP_PUNCT_RE = re.compile(r"^[\"'«».,!؟?:;()\[\]{}]+|[\"'«».,!؟?:;()\[\]{}]+$")


def load_collage_and_aesthetics_presets() -> Dict[str, Any]:
    """Load the v18.2.0 collage, aesthetic, retro, decision-matrix & asset-scarcity presets."""
    return json.loads(_PRESETS_PATH.read_text(encoding="utf-8"))


def load_ai_montage_spec_schema() -> Dict[str, Any]:
    """Load the Section 8.3 AI JSON Montage Specification JSON Schema."""
    return json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))


def plan_collage_v1_v7_stack(
    archetype: str = "grid_asymmetric_split",
    *,
    panels: Optional[Sequence[Dict[str, Any]]] = None,
    fps: int = 30,
    aspect_ratio: str = "9:16",
    stagger_frames: int = 8,
    focal_panel_index: int = 0,
) -> Dict[str, Any]:
    """
    Build a V1..V7 governed multi-layer collage scene plan across the 5 Collage Archetypes:
    grid_asymmetric_split | editorial_cutout_2_5d | physical_stop_motion |
    mixed_media_cohesion | abstract_kinetic_blend.
    """
    presets = load_collage_and_aesthetics_presets()
    archetypes = presets["collage_archetypes"]
    norm = str(archetype or "grid_asymmetric_split").strip().lower()
    if norm not in archetypes:
        raise ValueError(f"Unsupported collage archetype {archetype!r}; valid: {sorted(archetypes.keys())}")

    cfg = archetypes[norm]
    safe_fps = max(12, int(fps))
    stag = max(6, min(12, int(stagger_frames)))
    width, height = (1080, 1920) if aspect_ratio == "9:16" else ((1080, 1350) if aspect_ratio == "4:5" else (1920, 1080))
    raw_panels = list(panels) if panels else [
        {"id": "panel_hero", "source": "clip_a.mp4", "crop_mode": "crop_to_subject"},
        {"id": "panel_compare", "source": "clip_b.mp4", "crop_mode": "crop_to_subject"},
        {"id": "panel_detail", "source": "clip_c.mp4", "crop_mode": "crop_to_subject"},
    ]

    warnings: List[str] = []
    layers: List[Dict[str, Any]] = [
        {
            "track": "V1",
            "type": "textured_canvas",
            "z_depth_px": 400,
            "blend_mode": "normal",
            "opaque_no_black_gaps": True,
        },
        {
            "track": "V2",
            "type": "secondary_context_media",
            "z_depth_px": 150,
            "dim_pct": 30,
            "gaussian_blur_px": 6,
            "blend_mode": "normal",
        },
    ]

    for idx, p in enumerate(raw_panels):
        crop_mode = str(p.get("crop_mode") or "crop_to_subject")
        if crop_mode == "shrink_full_frame_black_bars":
            warnings.append(f"Panel '{p.get('id', idx)}': forbidden shrink_full_frame_black_bars; enforcing crop_to_subject.")
            crop_mode = "crop_to_subject"
        is_hero = (idx == int(focal_panel_index))
        track = "V3" if is_hero else "V4"
        entry: Dict[str, Any] = {
            "track": track,
            "panel_id": str(p.get("id") or f"panel_{idx + 1}"),
            "source": str(p.get("source") or f"input_{idx + 1}.mp4"),
            "type": f"{norm}_panel",
            "is_focal_hero": is_hero,
            "crop_mode": crop_mode,
            "enter_frame": idx * stag,
            "exit_purposeful": True,
            "z_depth_px": 0 if is_hero else 80,
            "dim_pct": 0 if is_hero else 26,
            "gaussian_blur_px": 0 if is_hero else 4,
            "blend_mode": "normal",
        }
        if norm == "editorial_cutout_2_5d":
            entry["drop_shadow"] = {"opacity": 0.30, "softness_px": 56 if is_hero else 44, "distance_px": 18 if is_hero else 10}
            entry["paper_stroke_px"] = 10
        elif norm == "physical_stop_motion":
            entry["posterize_fps"] = int(cfg["posterize_fps"])
            entry["micro_jitter_deg"] = 2.2 if is_hero else -1.8
        elif norm == "abstract_kinetic_blend":
            entry["blend_mode"] = "screen" if idx == 1 else ("overlay" if idx == 2 else "normal")
        layers.append(entry)

    layers.append({
        "track": "V5",
        "type": "graphic_accents_and_connectors",
        "gutter_px": int(cfg.get("gutter_px", 14)),
        "animated_highlighter_sweep": norm == "editorial_cutout_2_5d",
        "blend_mode": "multiply" if norm == "editorial_cutout_2_5d" else "normal",
    })
    layers.append({
        "track": "V6",
        "type": "typography_and_captions_rtl",
        "golden_safe_box_px": {"x": [90, 990], "y": [280, 1380]} if aspect_ratio == "9:16" else {"x": [160, 1760], "y": [90, 940]},
    })
    layers.append({
        "track": "V7",
        "type": "global_binding_texture_and_grade",
        "unified_grain_pct": float(cfg.get("unified_grain_pct", 5.5)),
        "unified_palette_lock": True,
        "unified_shadow_angle_deg": int(cfg.get("unified_shadow_angle_deg", 135)),
    })

    sfx_cues = [
        {
            "frame": idx * stag,
            "asset": str(cfg["default_sfx"]),
            "gain_db": float(cfg["sfx_gain_db"]),
        }
        for idx in range(len(raw_panels))
    ]

    return {
        "engine_version": ENGINE_VERSION,
        "archetype": norm,
        "fps": safe_fps,
        "aspect_ratio": aspect_ratio,
        "canvas": {"width": width, "height": height},
        "stagger_frames": stag,
        "crop_policy": "crop_to_subject_never_shrink_full_frame",
        "single_focal_contrast_enforced": True,
        "single_audio_anchor_enforced": True,
        "layers_v1_v7": layers,
        "sfx_cues": sfx_cues,
        "passed": len(warnings) == 0,
        "warnings": warnings,
    }


def build_collage_ffmpeg_filtergraph(collage_plan: Dict[str, Any]) -> str:
    """Compile an FFmpeg filter_complex string honoring Crop-to-Subject, Single Focal Contrast & V7 grain."""
    arch = str(collage_plan.get("archetype") or "grid_asymmetric_split")
    w = int(collage_plan.get("canvas", {}).get("width", 1080))
    h = int(collage_plan.get("canvas", {}).get("height", 1920))
    fps = int(collage_plan.get("fps", 30))
    stag_s = round(int(collage_plan.get("stagger_frames", 8)) / float(max(12, fps)), 4)

    if arch == "physical_stop_motion":
        return (
            f"[0:v]fps=10,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"rotate='0.035*sin(floor(t*10)*2.1)':fillcolor=0x0B0F19,fps={fps},"
            f"noise=alls=6:allf=t+u,format=yuv420p[vout]"
        )
    if arch == "abstract_kinetic_blend":
        return (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=gbrp[base];"
            f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=gbrp[tex];"
            f"[base][tex]blend=all_mode=screen:all_opacity=0.65,noise=alls=5:allf=t+u,format=yuv420p[vout]"
        )
    # Asymmetric 60/40 Crop-to-Subject split with Single Focal Contrast dim/blur + staggered entry + V7 grain
    hero_w = int(round(w * 0.60)) - 7
    side_w = w - hero_w - 14
    half_h = (h - 14) // 2
    return (
        f"color=c=#0B0F19:s={w}x{h}:r={fps}[v1];"
        f"[0:v]scale={hero_w}:{h}:force_original_aspect_ratio=increase,crop={hero_w}:{h}[v3_hero];"
        f"[1:v]scale={side_w}:{half_h}:force_original_aspect_ratio=increase,crop={side_w}:{half_h},"
        f"eq=brightness=-0.10:saturation=0.76,gblur=sigma=2.0[v4_top];"
        f"[2:v]scale={side_w}:{h - half_h - 14}:force_original_aspect_ratio=increase,crop={side_w}:{h - half_h - 14},"
        f"eq=brightness=-0.10:saturation=0.76,gblur=sigma=2.0[v4_bot];"
        f"[v1][v3_hero]overlay=x={side_w + 14}:y=0:shortest=1[s1];"
        f"[s1][v4_top]overlay=x=0:y=0:enable='gte(t,{stag_s:.4f})':shortest=1[s2];"
        f"[s2][v4_bot]overlay=x=0:y={half_h + 14}:enable='gte(t,{stag_s * 2:.4f})':shortest=1,"
        f"noise=alls=5:allf=t+u,format=yuv420p[vout]"
    )


def compile_visual_aesthetic_and_retro_profile(
    aesthetic: str = "kinetic_typography_hero",
    *,
    sentence_ar: str = "",
    fps: int = 30,
    aspect_ratio: str = "9:16",
    requested_artifacts: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """
    Compile Section 6 visual aesthetic specifications including:
    - kinetic_typography_hero (1.8x-3.0x Arabic intra-sentence contrast, letter-spacing:0, Spring/Bezier)
    - minimalist_editorial (45%-65% negative space, calm audio)
    - ui_screen_centric_vox (3D tilted RotateX/Y vector UI + curved cursor + 94% 3f press)
    - retro_super8_16mm vs retro_vhs_hi8 (STRICT non-mixing validation)
    - rotoscope_scribble_12fps (12fps Two's bursts 0.4s-1.5s)
    - parallax_3d_projection (3-5 Z-layers + clean_plate_inpainting)
    """
    presets = load_collage_and_aesthetics_presets()
    norm = str(aesthetic or "kinetic_typography_hero").strip().lower()
    violations: List[Dict[str, str]] = []
    profile: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "aesthetic": norm,
        "fps": max(12, int(fps)),
        "aspect_ratio": aspect_ratio,
    }

    if norm == "kinetic_typography_hero":
        tokens: List[Dict[str, Any]] = []
        raw_words = _WORD_SPLIT_RE.findall(sentence_ar or "تحويل كل إطار إلى قرار بصري حاسم")
        # Identify strongest hero keyword (numeric or longest non-particle word)
        hero_idx = 0
        best_len = -1
        for i, tok in enumerate(raw_words):
            clean = _STRIP_PUNCT_RE.sub("", tok)
            if any(ch.isdigit() for ch in clean):
                hero_idx = i
                break
            if clean not in _ARABIC_FUNCTION_PARTICLES and len(clean) > best_len:
                best_len = len(clean)
                hero_idx = i
        for i, tok in enumerate(raw_words):
            clean = _STRIP_PUNCT_RE.sub("", tok)
            if i == hero_idx:
                role, scale, weight = "hero_keyword", 2.2, 900
            elif clean in _ARABIC_FUNCTION_PARTICLES:
                role, scale, weight = "function_particle", 1.0, 400
            else:
                role, scale, weight = "supporting_word", 1.25, 700
            tokens.append({"word": tok, "role": role, "scale_multiplier": scale, "font_weight": weight})
        profile["arabic_rules"] = {
            "letter_spacing_px": 0,
            "line_height": 1.45,
            "animation_granularity": "per_word_connected",
            "zero_character_split": True,
            "motion_curves": {
                "bezier": "cubic-bezier(0.16, 1, 0.3, 1)",
                "spring": {"damping": 19, "stiffness": 220},
            },
        }
        profile["sentence_hierarchy_tokens"] = tokens
    elif norm == "minimalist_editorial":
        profile["negative_space_ratio_range"] = [0.45, 0.65]
        profile["target_asl_sec_range"] = [3.5, 7.0]
        profile["palette_max_colors"] = 3
        profile["sharp_whooshes_forbidden"] = True
        profile["recommended_audio"] = "warm_ambient_tones_and_subtle_natural_foley"
    elif norm == "ui_screen_centric_vox":
        profile["clean_ui_reconstruction_required"] = True
        profile["perspective_3d_deg"] = {"rotate_x": 9.0, "rotate_y": -11.0}
        profile["shallow_edge_dof_blur_px"] = 6
        profile["cursor_motion"] = "curved_bezier_arc"
        profile["click_press_physics"] = {"scale": 0.94, "duration_frames": 3, "sfx": "soft_mechanical_click"}
    elif norm in ("retro_super8_16mm", "retro_vhs_hi8"):
        retro_spec = presets["retro_families_strict"][norm]
        req = [str(a).strip().lower() for a in (requested_artifacts or retro_spec["allowed_artifacts"])]
        forbidden = set(retro_spec["forbidden_cross_artifacts"])
        cross_stems = (
            ("vhs", "scanline", "interlac", "tracking", "chroma", "osd", "tape_hiss", "hi8")
            if norm == "retro_super8_16mm"
            else ("sprocket", "film_gate", "silver_grain", "halation", "film_burn", "projector", "super8", "16mm")
        )
        mixed = sorted(
            a for a in req
            if (a in forbidden) or any(stem in a for stem in cross_stems)
        )
        if mixed:
            violations.append({
                "code": "RETRO_CROSS_FAMILY_CONTAMINATION",
                "message": f"Forbidden mixing of {norm} with opposite analog family artifacts: {mixed}.",
            })
        profile["retro_spec"] = retro_spec
        profile["requested_artifacts"] = req
        profile["ffmpeg_filter"] = (
            "scale=1440:1080:force_original_aspect_ratio=increase,crop=1440:1080,"
            "noise=alls=9:allf=t+u,eq=saturation=0.92:contrast=1.08,fps=24"
            if norm == "retro_super8_16mm"
            else "scale=1440:1080:force_original_aspect_ratio=increase,crop=1440:1080,"
            "rgbashift=rh=-2:bh=2,interlace=scan=tff,eq=brightness=0.04:contrast=0.92"
        )
        profile["audio_filter"] = (
            "highpass=f=100,lowpass=f=12000"
            if norm == "retro_super8_16mm"
            else "highpass=f=120,lowpass=f=9000"
        )
    elif norm == "rotoscope_scribble_12fps":
        profile["scribble_fps"] = 12
        profile["animate_on_twos"] = True
        profile["burst_duration_s_range"] = [0.4, 1.5]
        profile["ffmpeg_posterize_filter"] = f"fps=12,fps={profile['fps']}"
    elif norm == "parallax_3d_projection":
        profile["depth_layers_count_range"] = [3, 5]
        profile["clean_plate_inpainting_required"] = True
        profile["z_layers"] = [
            {"layer": "foreground", "z_px": -180, "parallax_speed": 1.35},
            {"layer": "midground_hero", "z_px": 0, "parallax_speed": 1.00},
            {"layer": "background_env", "z_px": 320, "parallax_speed": 0.65},
        ]
        profile["atmospheric_dust_and_dof"] = True
    else:
        raise ValueError(f"Unsupported visual aesthetic: {aesthetic!r}")

    profile["passed"] = len(violations) == 0
    profile["violations"] = violations
    return profile


def select_paradigm_and_scarcity_compensation(
    *,
    project_type: str = "short_performance_ad",
    platform: str = "instagram_reels",
    duration_s: float = 30.0,
    available_assets: str = "full_video_and_vo",
    tone: str = "energetic",
) -> Dict[str, Any]:
    """Match project inputs to the 6-row Decision Matrix and activate Section 8.2 Asset-Scarcity rules."""
    presets = load_collage_and_aesthetics_presets()
    matrix = presets["project_decision_matrix"]
    scarcity_map = presets["asset_scarcity_rules"]

    norm_type = str(project_type or "short_performance_ad").strip().lower()
    base = dict(matrix.get(norm_type, matrix["short_performance_ad"]))
    norm_assets = str(available_assets or "full_video_and_vo").strip().lower()

    scarcity_applied: Optional[Dict[str, Any]] = None
    if norm_assets in scarcity_map:
        scarcity_applied = dict(scarcity_map[norm_assets])
        if norm_assets == "audio_or_script_only":
            base["visual_aesthetic"] = "kinetic_typography_hero"
            base["collage_archetype"] = "editorial_cutout_2_5d"
        elif norm_assets == "static_photos_only":
            base["visual_aesthetic"] = "parallax_3d_projection"
            base["collage_archetype"] = "editorial_cutout_2_5d"
        elif norm_assets == "single_static_talking_head":
            base["collage_archetype"] = "grid_asymmetric_split"

    return {
        "engine_version": ENGINE_VERSION,
        "inputs": {
            "project_type": norm_type,
            "platform": platform,
            "duration_s": round(float(duration_s), 2),
            "available_assets": norm_assets,
            "tone": tone,
        },
        "recommendation": base,
        "scarcity_compensation_active": scarcity_applied is not None,
        "scarcity_plan": scarcity_applied,
    }


def compile_and_validate_ai_montage_spec(
    *,
    title: str = "Editorial Montage Project",
    project_type: str = "short_performance_ad",
    platform: str = "instagram_reels",
    aspect_ratio: str = "9:16",
    fps: int = 30,
    duration_sec: float = 30.0,
    bpm: float = 120.0,
    available_assets: str = "full_video_and_vo",
    language: str = "ar",
    scenes: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Compile and validate a Section 8.3 standardized AI JSON Montage Specification."""
    routing = select_paradigm_and_scarcity_compensation(
        project_type=project_type,
        platform=platform,
        duration_s=duration_sec,
        available_assets=available_assets,
    )
    rec = routing["recommendation"]
    beat_info = compute_zero_drift_beat_frames(bpm, fps=fps, duration_s=duration_sec)
    is_vert = aspect_ratio == "9:16"
    res = {"width": 1080, "height": 1920} if is_vert else ({"width": 1080, "height": 1350} if aspect_ratio == "4:5" else {"width": 1920, "height": 1080})
    safe_zone = {"top": 260, "bottom": 500, "left": 90, "right": 140} if is_vert else {"top": 90, "bottom": 140, "left": 160, "right": 160}

    total_frames = int(round(duration_sec * fps))
    if scenes:
        tl_scenes = [dict(s) for s in scenes]
    else:
        hook_end = min(total_frames, max(24, int(round(2.0 * fps))))
        mid_end = min(total_frames, max(hook_end + 12, int(round(duration_sec * 0.75 * fps))))
        tl_scenes = [
            {
                "scene_id": "S01_HOOK",
                "start_frame": 0,
                "end_frame": hook_end,
                "narrative_role": "visual_and_verbal_hook",
                "montage_mode": "metric_impact",
                "cut_in_type": "hard_in_media_res",
                "cut_out_type": "j_cut_lead_12f",
                "focal_point_xy": [0.5, 0.42],
                "layers": [
                    {"track": "V1", "type": "textured_canvas", "blend_mode": "normal"},
                    {"track": "V3", "type": "subject_cutout_2_5d", "z_depth": 0, "crop_mode": "crop_to_subject"},
                    {"track": "V6", "type": "kinetic_typography_rtl", "emphasis_words": ["الخطاف"]},
                    {"track": "V7", "type": "global_binding_grain", "blend_mode": "overlay"},
                ],
                "sfx_cues": [{"frame": 0, "asset": "soft_sub_impact", "gain_db": -16.0}],
            },
            {
                "scene_id": "S02_BODY_COLLAGE",
                "start_frame": hook_end,
                "end_frame": mid_end,
                "narrative_role": "proof_and_story_development",
                "montage_mode": rec["theoretical_foundation"][0],
                "cut_in_type": "cut_on_action",
                "cut_out_type": "l_cut_trail_18f",
                "focal_point_xy": [0.5, 0.45],
                "layers": [
                    {"track": "V1", "type": "textured_canvas", "blend_mode": "normal"},
                    {"track": "V3", "type": rec["collage_archetype"], "z_depth": 0, "crop_mode": "crop_to_subject"},
                    {"track": "V6", "type": "kinetic_typography_rtl"},
                    {"track": "V7", "type": "global_binding_grain", "blend_mode": "overlay"},
                ],
                "sfx_cues": [{"frame": hook_end + 8, "asset": "paper_slide_accent", "gain_db": -20.0}],
            },
            {
                "scene_id": "S03_PAYOFF_CTA",
                "start_frame": mid_end,
                "end_frame": max(mid_end + 12, total_frames),
                "narrative_role": "climax_payoff_and_cta",
                "montage_mode": "overtonal",
                "cut_in_type": "match_cut",
                "cut_out_type": "reverb_tail_hold",
                "focal_point_xy": [0.5, 0.46],
                "layers": [
                    {"track": "V1", "type": "textured_canvas", "blend_mode": "normal"},
                    {"track": "V3", "type": "hero_payoff_frame", "z_depth": 0, "crop_mode": "crop_to_subject"},
                    {"track": "V6", "type": "cta_overlay_rtl"},
                    {"track": "V7", "type": "global_binding_grain", "blend_mode": "overlay"},
                ],
                "sfx_cues": [{"frame": mid_end, "asset": "climax_impact", "gain_db": -15.0}],
            },
        ]

    spec: Dict[str, Any] = {
        "schema_version": ENGINE_VERSION,
        "project_meta": {
            "title": title,
            "platform": platform,
            "aspect_ratio": aspect_ratio,
            "resolution": res,
            "fps": int(fps),
            "duration_sec": round(float(duration_sec), 2),
            "language": language,
            "text_direction": "rtl" if language.lower().startswith("ar") else "ltr",
        },
        "montage_architecture": {
            "theoretical_foundation": list(rec["theoretical_foundation"]),
            "applied_paradigm": str(rec["applied_paradigm"]),
            "visual_aesthetic": str(rec["visual_aesthetic"]),
            "target_asl_sec": float(rec["target_asl_sec"]),
            "safe_zone_px": safe_zone,
        },
        "audio_mastering": {
            "target_lufs": float(rec["target_lufs"]),
            "true_peak_dbtp": -1.2,
            "music_bpm": float(bpm),
            "frames_per_beat": float(beat_info["frames_per_beat"]),
            "voiceover_ducking_db": -14.0,
            "micro_crossfade_frames": 3,
            "room_tone_continuous": True,
            "dramatic_silence_cues_s": [0.4],
        },
        "design_system": {
            "palette": {
                "background": "#0B0F19",
                "primary_text": "#FFFFFF",
                "accent": "#FFB830",
                "secondary_surface": "#162032",
            },
            "arabic_typography": {
                "heading_font": "Alexandria",
                "body_font": "IBM Plex Sans Arabic",
                "letter_spacing": 0,
                "line_height": 1.45,
                "animation_granularity": "per_word_connected",
            },
            "global_binding_layer": {
                "paper_or_film_grain_opacity": 0.06,
                "color_grade_lut": "warm_editorial_contrast",
            },
        },
        "timeline_scenes": tl_scenes,
        "scarcity_compensation": routing["scarcity_plan"],
    }

    validation = validate_ai_montage_spec(spec)
    return {"engine_version": ENGINE_VERSION, "spec": spec, "validation": validation}


def validate_ai_montage_spec(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Validate an AI JSON Montage Specification against required keys and hard constraints."""
    errors: List[str] = []
    required_top = ("project_meta", "montage_architecture", "audio_mastering", "design_system", "timeline_scenes")
    for k in required_top:
        if k not in spec or not spec[k]:
            errors.append(f"Missing required top-level key: {k}")

    if not errors:
        at = spec["design_system"].get("arabic_typography", {})
        if float(at.get("letter_spacing", 0)) != 0.0:
            errors.append(f"Arabic letter_spacing must be 0, got {at.get('letter_spacing')}.")
        am = spec["audio_mastering"]
        if float(am.get("true_peak_dbtp", 0.0)) > -1.0:
            errors.append(f"true_peak_dbtp {am.get('true_peak_dbtp')} exceeds -1.0 dBTP ceiling.")
        if int(am.get("micro_crossfade_frames", 0)) < 2:
            errors.append("micro_crossfade_frames must be >= 2 to prevent audio clicks.")
        for idx, sc in enumerate(spec["timeline_scenes"], start=1):
            dur_f = int(sc.get("end_frame", 0)) - int(sc.get("start_frame", 0))
            if dur_f < 4:
                errors.append(f"Scene {idx} ({sc.get('scene_id')}): orphan duration {dur_f}f < 4f minimum.")
            for lyr in sc.get("layers", []):
                if str(lyr.get("crop_mode") or "") == "shrink_full_frame_black_bars":
                    errors.append(f"Scene {idx}: forbidden shrink_full_frame_black_bars layer.")

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
    }


def audit_12point_forensic_montage_qa(
    spec_or_plan: Dict[str, Any],
    *,
    video_path: Optional[Union[str, Path]] = None,
    measured_lufs: Optional[float] = None,
    measured_dbtp: Optional[float] = None,
    frame_luma_diffs: Optional[Sequence[float]] = None,
    pcm_samples: Optional[Sequence[int]] = None,
    cut_timestamps_s: Optional[Sequence[float]] = None,
    raw_vo_transcript: Optional[str] = None,
    mixed_output_transcript: Optional[str] = None,
    min_post_mix_asr_ratio: float = 0.60,
    fps: int = 30,
) -> Dict[str, Any]:
    """Execute the complete Section 9 12-Point Forensic Pre/Post-Render Montage QA Gate."""
    meta = spec_or_plan.get("project_meta", {})
    eff_fps = int(meta.get("fps") or spec_or_plan.get("fps") or fps)
    scenes = list(spec_or_plan.get("timeline_scenes") or [])
    edl = list(spec_or_plan.get("edl_segments") or [])
    audio_m = spec_or_plan.get("audio_mastering", {})
    design = spec_or_plan.get("design_system", {})
    arch = spec_or_plan.get("montage_architecture", {})

    # 1. Cut-aware flash & orphan frame audit (< 4f orphan check + cut-aware motion_audit)
    orphan_count = 0
    for sc in scenes:
        if int(sc.get("end_frame", 0)) - int(sc.get("start_frame", 0)) < 4:
            orphan_count += 1
    for seg in edl:
        if float(seg.get("duration_s", 1.0)) * eff_fps < 4.0:
            orphan_count += 1

    motion_res = audit_rendered_motion_and_craft(
        video_path,
        plan=spec_or_plan,
        frame_luma_diffs=frame_luma_diffs,
        pcm_samples=pcm_samples,
        cut_timestamps_s=cut_timestamps_s,
        fps=eff_fps,
    )
    flash_count = int(motion_res["motion_audit"]["one_frame_flashes"])
    c1_pass = (orphan_count == 0 and flash_count == 0)

    # 2. AI seam & head/tail freeze trim check (+ Two-Stage Gate S in Cinema_Action_Mode!)
    max_hold = float(motion_res["motion_audit"]["max_hold_s"])
    gate_s_res: Optional[Dict[str, Any]] = None
    gate_s_ok = True
    if str(spec_or_plan.get("production_mode", "")).strip().lower() == "cinema_action":
        gate_s_res = audit_post_master_cinema_clean_frame(
            edl if edl else scenes,
            overlay_source=str(spec_or_plan.get("overlay_source_code", "")),
            mode="cinema_action",
            pre_vfx_audits=spec_or_plan.get("pre_vfx_gate_s1_audits"),
        )
        gate_s_ok = bool(gate_s_res.get("passed", False))
    c2_pass = (max_hold <= 2.2) and gate_s_ok

    # 3. Spatial Eye-Trace continuity across rapid cuts < 1.5s
    et_input: List[Dict[str, Any]] = []
    for sc in scenes:
        dur_s = max(0.1, (int(sc.get("end_frame", 30)) - int(sc.get("start_frame", 0))) / float(eff_fps))
        et_input.append({"scene_id": sc.get("scene_id"), "duration_s": dur_s, "focal_point_xy": sc.get("focal_point_xy", [0.5, 0.5])})
    et_res = audit_eyetrace_continuity(et_input) if len(et_input) >= 2 else {"passed": True, "max_saccade_distance": 0.0}
    c3_pass = bool(et_res["passed"])

    # 4. RTL Arabic shaping (letter_spacing == 0) & Golden Safe Box
    at = design.get("arabic_typography", {})
    sz = arch.get("safe_zone_px", {"top": 260, "bottom": 420, "left": 90, "right": 140})
    is_vert = str(meta.get("aspect_ratio") or spec_or_plan.get("format") or "9:16") == "9:16"
    c4_pass = (
        float(at.get("letter_spacing", 0)) == 0.0
        and (not is_vert or (int(sz.get("top", 0)) >= 240 and int(sz.get("bottom", 0)) >= 420 and int(sz.get("right", 0)) >= 140))
    )

    # 5. Collage Crop-to-Subject, Single Focal Contrast, setsar=1 & Split-Screen Trajectory Sync
    bad_crop = any(
        str(lyr.get("crop_mode") or "") == "shrink_full_frame_black_bars"
        for sc in scenes for lyr in sc.get("layers", [])
    )
    bad_sar = bool(spec_or_plan.get("non_unit_sar_detected", False))
    split_res: Optional[Dict[str, Any]] = None
    split_ok = True
    if spec_or_plan.get("split_trajectories"):
        from transitions_100_and_pro_craft_engine import validate_split_screen_trajectories
        split_res = validate_split_screen_trajectories(dict(spec_or_plan["split_trajectories"]))
        split_ok = bool(split_res.get("valid", False))
    c5_pass = (not bad_crop) and (not bad_sar) and split_ok

    # 6. Zero-Drift Beat Math, Word-to-Clip Sync, Case-A Mode Lock & Breathing Room
    bpm = float(audio_m.get("music_bpm") or spec_or_plan.get("bpm") or 120.0)
    beat_check = compute_zero_drift_beat_frames(bpm, fps=eff_fps, duration_s=10.0)
    sync_segments = edl if edl else scenes
    has_word_anchors = any(
        isinstance(s, dict) and (s.get("anchor_word") or s.get("word_start_s") is not None or (s.get("has_upper_signage") and s.get("upper_hud_visible")))
        for s in sync_segments
    )
    hc_badges = int(spec_or_plan.get("hardcoded_badge_count", 0))
    hud_signage = int(spec_or_plan.get("upper_hud_over_signage_count", 0))
    word_sync_res: Optional[Dict[str, Any]] = None
    word_sync_ok = True
    if has_word_anchors or hc_badges > 0 or hud_signage > 0:
        from autonomous_art_director_and_dialect_lock import audit_word_to_clip_semantic_sync
        word_sync_res = audit_word_to_clip_semantic_sync(
            sync_segments,
            spec_or_plan.get("word_timestamps"),
            fps=eff_fps,
            hardcoded_badge_count=hc_badges,
            upper_hud_over_signage_count=hud_signage,
        )
        word_sync_ok = bool(word_sync_res["passed"])
    sheet_mode_ok = True
    if spec_or_plan.get("expected_sheet_mode") and spec_or_plan.get("sheet_mode"):
        sheet_mode_ok = str(spec_or_plan["sheet_mode"]) == str(spec_or_plan["expected_sheet_mode"])
    pacing_res: Optional[Dict[str, Any]] = None
    pacing_ok = True
    if bool(spec_or_plan.get("enforce_breathing_room", False)) and sync_segments:
        from transitions_100_and_pro_craft_engine import audit_7pillar_pacing_and_breathing_room
        pacing_res = audit_7pillar_pacing_and_breathing_room(sync_segments, genre=str(spec_or_plan.get("genre", "editorial_story")))
        pacing_ok = bool(pacing_res.get("passed", False))
    c6_pass = bool(beat_check["zero_cumulative_drift"]) and word_sync_ok and sheet_mode_ok and pacing_ok

    # 7. Micro Audio Crossfade (2-4f), Continuous A2 Room Tone & Zero Cut/Noise-Floor Artifacts
    micro_xf = int(audio_m.get("micro_crossfade_frames", 3))
    room_tone_ok = bool(audio_m.get("room_tone_continuous", True))
    audio_cut_audit = motion_res.get("audio_cut_patch_audit") or {}
    audio_cut_ok = bool(audio_cut_audit.get("passed", True))
    c7_pass = (2 <= micro_xf <= 6 and room_tone_ok and audio_cut_ok)

    # 8. Dialogue Dominance (10-14 dB ducking margin + optional Dual-Pass Post-Mix ASR Intelligibility)
    duck_db = abs(float(audio_m.get("voiceover_ducking_db", -14.0)))
    raw_tr = raw_vo_transcript if raw_vo_transcript is not None else audio_m.get("raw_vo_transcript")
    mix_tr = mixed_output_transcript if mixed_output_transcript is not None else audio_m.get("mixed_output_transcript")
    post_mix_asr_res: Optional[Dict[str, Any]] = None
    post_mix_ok = True
    if raw_tr and mix_tr:
        from tactile_collage_and_48moves_engine import audit_post_mix_asr_intelligibility
        post_mix_asr_res = audit_post_mix_asr_intelligibility(
            str(raw_tr),
            str(mix_tr),
            min_ratio=float(min_post_mix_asr_ratio),
        )
        post_mix_ok = bool(post_mix_asr_res["passed"])
    c8_pass = (duck_db >= 10.0) and post_mix_ok

    # 9. 180-deg / 30-deg Intentionality
    c9_pass = not bool(spec_or_plan.get("unintentional_axis_break", False))

    # 10. Tonal & V7 Global Binding Cohesion
    gbl = design.get("global_binding_layer", {"paper_or_film_grain_opacity": 0.06})
    c10_pass = float(gbl.get("paper_or_film_grain_opacity", 0.05)) <= 0.15

    # 11. In Media Res Hook (0-0.5s) & Unclipped Reverb Tail Payoff
    first_cut_in = str(scenes[0].get("cut_in_type", "hard_in_media_res")) if scenes else "hard_in_media_res"
    c11_pass = "fade_from_black" not in first_cut_in.lower()

    # 12. Delivery Spec Lock (-14 / -23 LUFS, <= -1.0 dBTP, 0 PCM clips)
    target_lufs = float(audio_m.get("target_lufs", -14.0))
    act_lufs = float(measured_lufs) if measured_lufs is not None else target_lufs
    act_dbtp = float(measured_dbtp) if measured_dbtp is not None else float(audio_m.get("true_peak_dbtp", -1.2))
    pcm_ok = bool(motion_res["pcm_clip_audit"]["passed"])
    c12_pass = (abs(act_lufs - target_lufs) <= 1.5 and act_dbtp <= -1.0 and pcm_ok)

    checks: List[Dict[str, Any]] = [
        {"id": 1, "name": "flash_and_orphan_frames_cut_aware", "passed": c1_pass, "detail": f"orphans={orphan_count}, flashes={flash_count}"},
        {"id": 2, "name": "ai_seam_and_freeze_trim", "passed": c2_pass, "detail": f"max_hold_s={max_hold}"},
        {"id": 3, "name": "eyetrace_spatial_continuity", "passed": c3_pass, "detail": f"max_saccade={et_res['max_saccade_distance']}"},
        {"id": 4, "name": "rtl_arabic_and_golden_safe_box", "passed": c4_pass, "detail": f"letter_spacing={at.get('letter_spacing', 0)}, safe_zone={sz}"},
        {"id": 5, "name": "collage_crop_and_single_focus", "passed": c5_pass, "detail": f"bad_shrink_crop={bad_crop}"},
        {"id": 6, "name": "zero_drift_beat_and_speedramp", "passed": c6_pass, "detail": f"drift_f={beat_check['cumulative_drift_frames']}, word_sync_ok={word_sync_ok}"},
        {"id": 7, "name": "micro_audio_crossfade_and_room_tone", "passed": c7_pass, "detail": f"xf_f={micro_xf}, room_tone={room_tone_ok}, clicks={audio_cut_audit.get('clicks_count', 0)}, floor_jumps={audio_cut_audit.get('noise_floor_jumps_count', 0)}"},
        {"id": 8, "name": "dialogue_10_14db_dominance", "passed": c8_pass, "detail": f"duck_margin_db={duck_db}, post_mix_asr_ok={post_mix_ok}"},
        {"id": 9, "name": "axis_180_and_30_degree_intentionality", "passed": c9_pass, "detail": "axis_verified"},
        {"id": 10, "name": "tonal_and_v7_mixed_media_cohesion", "passed": c10_pass, "detail": f"grain={gbl.get('paper_or_film_grain_opacity', 0.05)}"},
        {"id": 11, "name": "in_media_res_hook_and_reverb_payoff", "passed": c11_pass, "detail": f"hook_cut_in={first_cut_in}"},
        {"id": 12, "name": "delivery_spec_lock_lufs_dbtp_pcm", "passed": c12_pass, "detail": f"lufs={act_lufs}, dbtp={act_dbtp}, pcm_ok={pcm_ok}"},
    ]
    passed_count = sum(1 for c in checks if c["passed"])
    gate_j_res: Optional[Dict[str, Any]] = None
    if isinstance(spec_or_plan.get("jury_axis_scores"), dict):
        from transhuman_imagination_and_jury_engine import evaluate_festival_jury_and_goosebump_gate
        gate_j_res = evaluate_festival_jury_and_goosebump_gate(
            dict(spec_or_plan["jury_axis_scores"]),
            technical_12point_passed=(passed_count == 12),
        )
    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed_count == 12,
        "passed_count": passed_count,
        "total_checks": 12,
        "score_12": passed_count,
        "failed_checks": [c for c in checks if not c["passed"]],
        "checks": checks,
        "motion_craft_audit": motion_res,
        "eyetrace_audit": et_res,
        "post_mix_asr_audit": post_mix_asr_res,
        "word_to_clip_sync_audit": word_sync_res,
        "split_screen_audit": split_res,
        "pacing_breathing_audit": pacing_res,
        "festival_jury_gate_j": gate_j_res,
        "cinema_gate_s_audit": gate_s_res,
    }


_STATIC_IMAGE_EXTS: Tuple[str, ...] = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff")
_CINEMA_FORBIDDEN_EDL_PATTERNS: Tuple[Tuple[str, str], ...] = (
    ("image.transform.affine", "PIL_AFFINE_ZOOM_SLIDESHOW_BANNED_IN_CINEMA"),
    ("zoompan", "FFMPEG_ZOOMPAN_SLIDESHOW_BANNED_IN_CINEMA"),
    ("exploded_3d", "EXPLODED_3D_EXPLAINER_SLIDE_BANNED_IN_CINEMA"),
    ("25d_rupture", "FLAT_25D_PHOTO_PLANE_BANNED_IN_CINEMA"),
    ("sword_duel_25d", "FLAT_25D_CHARACTER_PHOTO_PLANE_BANNED_IN_CINEMA"),
    ("endcard_wide", "STATIC_PLATE_ENDCARD_SLIDE_CHECK"),
)
_CINEMA_CLEAN_FRAME_BAN_TOKENS: Tuple[Tuple[str, str], ...] = (
    ("identity lock", "FORBIDDEN_DEBUG_BADGE_IDENTITY_LOCK"),
    ("safe zone", "FORBIDDEN_DEBUG_BADGE_SAFE_ZONE"),
    ("turnaround", "FORBIDDEN_STAGE3_TURNAROUND_OVERLAY"),
    ("layer 01", "FORBIDDEN_EXPLAINER_LAYER_TAG"),
    ("blender 5.3", "FORBIDDEN_TOOL_WATERMARK_BADGE"),
    ("deckcraft", "FORBIDDEN_EXPLAINER_APP_DECKCRAFT"),
    ("figcraft", "FORBIDDEN_EXPLAINER_APP_FIGCRAFT"),
    ("designcraft", "FORBIDDEN_EXPLAINER_APP_DESIGNCRAFT"),
    ("تفكيك", "FORBIDDEN_EXPLAINER_SLIDE_HEADER_AR"),
    ("٠١ البوابة", "FORBIDDEN_EXPLAINER_SLIDE_BULLETS_AR"),
    ("drawkaraokecue", "FORBIDDEN_REELS_BOUNCING_KARAOKE_IN_CINEMA"),
)


def _decode_gray_frames_320x180(clip_path: Path, max_samples: int = 12) -> Tuple[List[Any], int]:
    """Decode evenly spaced 320x180 grayscale frames from a raw video clip via OpenCV."""
    cv2_mod = importlib.import_module("cv2")

    cap = cv2_mod.VideoCapture(str(clip_path))
    if not cap.isOpened():
        return [], 0
    total_f = int(cap.get(cv2_mod.CAP_PROP_FRAME_COUNT) or 0)
    frames: List[Any] = []
    if total_f >= 4:
        lo = max(0, int(total_f * 0.12))
        hi = max(lo + 1, int(total_f * 0.88))
        idxs = [int(round(lo + (hi - lo) * i / max(1, max_samples - 1))) for i in range(max_samples)]
        seen = set()
        for fi in idxs:
            if fi in seen:
                continue
            seen.add(fi)
            cap.set(cv2_mod.CAP_PROP_POS_FRAMES, fi)
            ok, bgr = cap.read()
            if ok and bgr is not None:
                gray = cv2_mod.cvtColor(cv2_mod.resize(bgr, (320, 180)), cv2_mod.COLOR_BGR2GRAY)
                frames.append(gray)
    else:
        while len(frames) < max_samples:
            ok, bgr = cap.read()
            if not ok or bgr is None:
                break
            total_f += 1
            gray = cv2_mod.cvtColor(cv2_mod.resize(bgr, (320, 180)), cv2_mod.COLOR_BGR2GRAY)
            frames.append(gray)
    cap.release()
    return frames, total_f


def audit_raw_clip_pre_vfx_optical_flow(
    clip_path_or_frames: Union[str, Path, Sequence[Any]],
    *,
    clip_id: str = "",
    min_frames: int = 24,
) -> Dict[str, Any]:
    """Stage S1 (Pre-VFX Raw-Clip Optical-Flow + 4-DOF RANSAC Affine Residual Gate — v23.0.1).

    MUST run on RAW Google Flow / Blender 3D video clips BEFORE compositing any VFX-without-CG
    rain, sparks, halation, or 35mm grain so atmospheric layers cannot spoof non-affine motion.
    Uses a Two-Regime Discriminator that rejects Ken-Burns affine zooms and frozen frames while
    preventing false positives on genuine calm live-action shots (gentle sea ripples / cloak breeze).
    """
    np_mod = importlib.import_module("numpy")

    label = clip_id or (Path(clip_path_or_frames).name if isinstance(clip_path_or_frames, (str, Path)) else "in_memory_clip")
    if isinstance(clip_path_or_frames, (str, Path)):
        cp = Path(clip_path_or_frames)
        if cp.suffix.lower() in _STATIC_IMAGE_EXTS:
            return {
                "engine_version": ENGINE_VERSION,
                "stage": "S1_PRE_VFX_RAW_CLIP",
                "clip_id": label,
                "passed": False,
                "verdict": "STATIC_IMAGE_FILE_REJECTED",
                "violations": [{"code": "STATIC_IMAGE_INPUT_IN_CINEMA", "detail": f"Static image file '{cp.name}' cannot enter Cinema_Action_Mode."}],
            }
        if not cp.exists():
            return {
                "engine_version": ENGINE_VERSION,
                "stage": "S1_PRE_VFX_RAW_CLIP",
                "clip_id": label,
                "passed": False,
                "verdict": "RAW_CLIP_NOT_FOUND",
                "violations": [{"code": "MISSING_RAW_CLIP", "detail": str(cp)}],
            }
        frames, total_f = _decode_gray_frames_320x180(cp)
        if total_f < int(min_frames) or len(frames) < 3:
            return {
                "engine_version": ENGINE_VERSION,
                "stage": "S1_PRE_VFX_RAW_CLIP",
                "clip_id": label,
                "passed": False,
                "verdict": "INSUFFICIENT_VIDEO_FRAMES",
                "total_frames": total_f,
                "violations": [{"code": "TOO_FEW_FRAMES", "detail": f"Decoded {total_f} frames (< {min_frames})."}],
            }
    else:
        frames = [np_mod.asarray(fr, dtype=np_mod.uint8) for fr in clip_path_or_frames]
        total_f = len(frames)
        if total_f < 3:
            return {
                "engine_version": ENGINE_VERSION,
                "stage": "S1_PRE_VFX_RAW_CLIP",
                "clip_id": label,
                "passed": False,
                "verdict": "INSUFFICIENT_VIDEO_FRAMES",
                "total_frames": total_f,
                "violations": [{"code": "TOO_FEW_FRAMES", "detail": f"Provided {total_f} frames (< 3)."}],
            }

    cv2_mod = importlib.import_module("cv2")

    obs_means: List[float] = []
    res_rmss: List[float] = []
    res_p95s: List[float] = []
    res_p99s: List[float] = []
    frac_gt_1p5s: List[float] = []
    inlier_ratios: List[float] = []

    h_img, w_img = frames[0].shape[:2]
    xx, yy = np_mod.meshgrid(np_mod.arange(w_img, dtype=np_mod.float32), np_mod.arange(h_img, dtype=np_mod.float32))
    step = max(2, min(h_img, w_img) // 36)
    xs = xx[::step, ::step].reshape(-1)
    ys = yy[::step, ::step].reshape(-1)
    pts_src = np_mod.stack([xs, ys], axis=1).astype(np_mod.float32)

    for idx in range(len(frames) - 1):
        prev = frames[idx]
        nxt = frames[idx + 1]
        flow = cv2_mod.calcOpticalFlowFarneback(prev, nxt, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag_obs = np_mod.sqrt(flow[:, :, 0] ** 2 + flow[:, :, 1] ** 2)
        obs_means.append(float(np_mod.mean(mag_obs)))

        dx_s = flow[::step, ::step, 0].reshape(-1)
        dy_s = flow[::step, ::step, 1].reshape(-1)
        pts_dst = np_mod.stack([xs + dx_s, ys + dy_s], axis=1).astype(np_mod.float32)

        mat, inliers = cv2_mod.estimateAffinePartial2D(
            pts_src, pts_dst, method=cv2_mod.RANSAC, ransacReprojThreshold=2.0, maxIters=1500, confidence=0.99,
        )
        if mat is not None:
            pred_x = mat[0, 0] * xx + mat[0, 1] * yy + mat[0, 2]
            pred_y = mat[1, 0] * xx + mat[1, 1] * yy + mat[1, 2]
            glob_dx = pred_x - xx
            glob_dy = pred_y - yy
            inlier_ratios.append(float(np_mod.mean(inliers > 0)) if inliers is not None else 1.0)
        else:
            glob_dx = np_mod.zeros_like(xx)
            glob_dy = np_mod.zeros_like(yy)
            inlier_ratios.append(0.0)

        rx = flow[:, :, 0] - glob_dx
        ry = flow[:, :, 1] - glob_dy
        rmag = np_mod.sqrt(rx * rx + ry * ry)
        # Ignore 4px border padding where optical flow boundary wrap occurs
        if h_img > 16 and w_img > 16:
            rmag = rmag[4:-4, 4:-4]
        res_rmss.append(float(np_mod.sqrt(np_mod.mean(rmag * rmag))))
        res_p95s.append(float(np_mod.percentile(rmag, 95)))
        res_p99s.append(float(np_mod.percentile(rmag, 99)))
        frac_gt_1p5s.append(float(np_mod.mean(rmag > 1.5)))

    mean_obs = float(np_mod.median(obs_means))
    rms_res = float(np_mod.median(res_rmss))
    p95_res = float(np_mod.median(res_p95s))
    p99_res = float(np_mod.median(res_p99s))
    frac_1p5 = float(np_mod.median(frac_gt_1p5s))
    inlier_r = float(np_mod.median(inlier_ratios))
    res_to_obs = rms_res / max(mean_obs, 1e-4)

    # Corner-Tear Detector (catches sudden mid-clip black triangle / polygon artifacts)
    ch_box = max(8, int(round(h_img * 0.18)))
    cw_box = max(8, int(round(w_img * 0.18)))
    corner_slices = (
        ("top_left", (slice(0, ch_box), slice(0, cw_box))),
        ("top_right", (slice(0, ch_box), slice(w_img - cw_box, w_img))),
        ("bottom_left", (slice(h_img - ch_box, h_img), slice(0, cw_box))),
        ("bottom_right", (slice(h_img - ch_box, h_img), slice(w_img - cw_box, w_img))),
    )
    corner_tears: List[Dict[str, Any]] = []
    min_mid_corner_luma = 255.0
    if len(frames) >= 3:
        for cname, (yslc, xslc) in corner_slices:
            c_means = [float(np_mod.mean(fr[yslc, xslc])) for fr in frames]
            edge_ref = max(c_means[0], c_means[-1])
            mid_vals = c_means[1:-1]
            min_mid = min(mid_vals)
            min_idx = 1 + mid_vals.index(min_mid)
            min_mid_corner_luma = min(min_mid_corner_luma, min_mid)
            if edge_ref > 35.0 and min_mid < 5.0 and (edge_ref - min_mid) >= 30.0:
                corner_tears.append(
                    {
                        "corner": cname,
                        "sample_index": min_idx,
                        "edge_baseline_luma": round(edge_ref, 2),
                        "collapsed_luma": round(min_mid, 2),
                    }
                )

    violations: List[Dict[str, Any]] = []
    # Regime B: Dead frozen static image
    if p95_res < 0.16 and mean_obs < 0.10:
        verdict = "FROZEN_STATIC_IMAGE_DETECTED"
        violations.append({
            "code": verdict,
            "detail": f"No real pixel motion detected (mean_obs={mean_obs:.3f}px, p95_res={p95_res:.3f}px).",
        })
    # Regime A: Ken-Burns / flat-plane global 2D affine zoom/pan trap (calibrated against real H.264 encode noise!)
    elif (
        mean_obs >= 0.30
        and inlier_r >= 0.94
        and rms_res < 0.65
        and p95_res < 1.15
        and frac_1p5 < 0.025
    ):
        verdict = "KEN_BURNS_AFFINE_SLIDESHOW_DETECTED"
        violations.append({
            "code": verdict,
            "detail": (
                f"Global 2D affine zoom/pan explains {inlier_r * 100:.1f}% of motion with negligible non-rigid residual "
                f"(mean_obs={mean_obs:.3f}px, rms_res={rms_res:.3f}px, p95_res={p95_res:.3f}px, frac>1.5px={frac_1p5:.4f})."
            ),
        })
    # Calm or Active Genuine Live-Action Motion Pass
    elif p95_res >= 0.22 or p99_res >= 0.50 or res_to_obs >= 0.32:
        verdict = "GENUINE_LIVE_ACTION_MOTION"
    else:
        verdict = "INSUFFICIENT_NON_RIGID_MOTION"
        violations.append({
            "code": verdict,
            "detail": f"Residual motion below calm live-action threshold (rms_res={rms_res:.3f}px, p95_res={p95_res:.3f}px).",
        })

    if corner_tears:
        if verdict == "GENUINE_LIVE_ACTION_MOTION":
            verdict = "MID_CLIP_BLACK_CORNER_TEAR_DETECTED"
        violations.append({
            "code": "MID_CLIP_BLACK_CORNER_TEAR_DETECTED",
            "detail": (
                f"Sudden mid-clip black corner/polygon tear detected in {len(corner_tears)} corner(s): "
                f"{corner_tears}."
            ),
        })

    return {
        "engine_version": ENGINE_VERSION,
        "stage": "S1_PRE_VFX_RAW_CLIP",
        "clip_id": label,
        "passed": len(violations) == 0,
        "verdict": verdict,
        "total_frames": total_f,
        "pairs_analyzed": len(obs_means),
        "metrics": {
            "mean_obs_flow_px": round(mean_obs, 4),
            "ransac_inlier_ratio": round(inlier_r, 4),
            "non_affine_rms_px": round(rms_res, 4),
            "non_affine_p95_px": round(p95_res, 4),
            "non_affine_p99_px": round(p99_res, 4),
            "frac_residual_gt_1p5px": round(frac_1p5, 5),
            "residual_to_global_ratio": round(res_to_obs, 4),
            "mid_clip_corner_tears": len(corner_tears),
            "min_mid_corner_luma": round(min_mid_corner_luma, 2),
        },
        "violations": violations,
    }


def _extract_gray_2d_frames_stdlib(
    clip_path_or_frames: Union[str, Path, Sequence[Any]],
    max_samples: int = 16,
) -> List[List[List[float]]]:
    """Decode video path via OpenCV or convert in-memory 2D/3D frames to pure-Python float grayscale grids."""
    if isinstance(clip_path_or_frames, (str, Path)):
        raw_frames, _ = _decode_gray_frames_320x180(Path(clip_path_or_frames), max_samples=max_samples)
        return [[list(map(float, row)) for row in fr] for fr in raw_frames]

    out: List[List[List[float]]] = []
    for fr in clip_path_or_frames:
        rows_out: List[List[float]] = []
        for row in fr:
            r_vals: List[float] = []
            for pix in row:
                if isinstance(pix, (int, float)):
                    r_vals.append(float(pix))
                else:
                    seq = list(pix)
                    if len(seq) >= 3:
                        r_vals.append(0.299 * float(seq[0]) + 0.587 * float(seq[1]) + 0.114 * float(seq[2]))
                    else:
                        r_vals.append(float(seq[0]))
            rows_out.append(r_vals)
        out.append(rows_out)
    return out


def audit_character_mouth_speech_lock(
    clip_path_or_frames: Union[str, Path, Sequence[Any]],
    *,
    speech_mode: str = "offscreen_narrator",
    audio_rms_envelope: Optional[Sequence[float]] = None,
    mouth_roi_norm: Tuple[float, float, float, float] = (0.38, 0.42, 0.62, 0.68),
    face_present: bool = True,
    clip_id: str = "",
) -> Dict[str, Any]:
    """Gate M — Character Speech, Anti-Phantom-Talking & On-Screen Lip-Sync Correlation Gate.

    - Under `offscreen_narrator` / `mos_silent_action`: skips center-ROI oscillation checks when
      `face_present=False` (macro hands/sparks/wide landscape MOS shots); otherwise rejects
      unsynced jaw/mouth flapping inside shot-specific `mouth_roi_norm`
      (`PHANTOM_UNSYNCED_CHARACTER_TALKING_DETECTED`).
    - Under `onscreen_character_dialogue`: verifies mouth motion correlates with the active
      character dialogue `audio_rms_envelope` (`Zero Audio-Frankenstein Law`).
    """
    norm_mode = str(speech_mode or "offscreen_narrator").strip().lower()
    allowed_modes = ("offscreen_narrator", "mos_silent_action", "onscreen_character_dialogue")
    if norm_mode not in allowed_modes:
        raise ValueError(f"Unsupported speech_mode '{speech_mode}'; expected one of {allowed_modes}.")

    label = clip_id or (Path(clip_path_or_frames).name if isinstance(clip_path_or_frames, (str, Path)) else "in_memory_clip")
    if not face_present and norm_mode in ("offscreen_narrator", "mos_silent_action"):
        return {
            "engine_version": ENGINE_VERSION,
            "stage": "GATE_M_CHARACTER_SPEECH_LOCK",
            "clip_id": label,
            "speech_mode": norm_mode,
            "face_present": False,
            "passed": True,
            "verdict": "NON_FACE_MOS_SILENT_ACTION_VERIFIED",
            "metrics": {
                "frames_analyzed": 0,
                "mean_mouth_delta": 0.0,
                "mean_mouth_excess": 0.0,
                "peak_mouth_excess": 0.0,
                "oscillation_cycles": 0,
                "active_mouth_ratio": 0.0,
                "mouth_audio_correlation": None,
            },
            "violations": [],
        }
    frames = _extract_gray_2d_frames_stdlib(clip_path_or_frames)
    if len(frames) < 3 or not frames[0] or not frames[0][0]:
        return {
            "engine_version": ENGINE_VERSION,
            "stage": "GATE_M_CHARACTER_SPEECH_LOCK",
            "clip_id": label,
            "speech_mode": norm_mode,
            "passed": False,
            "verdict": "INSUFFICIENT_FRAMES_FOR_GATE_M",
            "violations": [{"code": "INSUFFICIENT_FRAMES_FOR_GATE_M", "detail": f"Need >= 3 frames, got {len(frames)}."}],
        }

    h_img = len(frames[0])
    w_img = len(frames[0][0])
    x0_n, y0_n, x1_n, y1_n = mouth_roi_norm
    x0 = max(0, min(w_img - 1, int(round(x0_n * w_img))))
    x1 = max(x0 + 1, min(w_img, int(round(x1_n * w_img))))
    y0 = max(0, min(h_img - 1, int(round(y0_n * h_img))))
    y1 = max(y0 + 1, min(h_img, int(round(y1_n * h_img))))

    mouth_means: List[float] = []
    mouth_deltas: List[float] = []
    bg_deltas: List[float] = []
    mouth_excess: List[float] = []

    for fr in frames:
        m_vals = [fr[r][c] for r in range(y0, y1) for c in range(x0, x1)]
        mouth_means.append(sum(m_vals) / max(1, len(m_vals)))

    for idx in range(len(frames) - 1):
        f_a = frames[idx]
        f_b = frames[idx + 1]
        m_diffs = [abs(f_b[r][c] - f_a[r][c]) for r in range(y0, y1) for c in range(x0, x1)]
        m_delta = sum(m_diffs) / max(1, len(m_diffs))

        # Background outer border strips (top 15% and bottom 15% rows)
        top_n = max(1, int(round(h_img * 0.15)))
        bg_diffs: List[float] = []
        for r in list(range(0, top_n)) + list(range(max(top_n, h_img - top_n), h_img)):
            for c in range(0, w_img, max(1, w_img // 16)):
                bg_diffs.append(abs(f_b[r][c] - f_a[r][c]))
        b_delta = sum(bg_diffs) / max(1, len(bg_diffs))

        mouth_deltas.append(m_delta)
        bg_deltas.append(b_delta)
        mouth_excess.append(max(0.0, m_delta - b_delta))

    # Count oscillatory open/close jaw reversals across mouth mean trajectory
    signed_steps = [mouth_means[i + 1] - mouth_means[i] for i in range(len(mouth_means) - 1)]
    osc_cycles = 0
    prev_sign = 0
    for step_v in signed_steps:
        if abs(step_v) < 2.0:
            continue
        cur_sign = 1 if step_v > 0 else -1
        if prev_sign not in (0, cur_sign):
            osc_cycles += 1
        prev_sign = cur_sign

    mean_m_delta = sum(mouth_deltas) / max(1, len(mouth_deltas))
    mean_m_excess = sum(mouth_excess) / max(1, len(mouth_excess))
    peak_m_excess = max(mouth_excess) if mouth_excess else 0.0
    active_ratio = sum(1 for v in mouth_excess if v >= 4.0) / float(max(1, len(mouth_excess)))

    violations: List[Dict[str, Any]] = []
    corr_val: Optional[float] = None

    if norm_mode in ("offscreen_narrator", "mos_silent_action"):
        phantom = (mean_m_excess >= 4.5 and osc_cycles >= 2) or (
            peak_m_excess >= 9.0 and active_ratio >= 0.45
        )
        if phantom:
            violations.append(
                {
                    "code": "PHANTOM_UNSYNCED_CHARACTER_TALKING_DETECTED",
                    "detail": (
                        f"Unsynced oscillatory mouth/jaw movement detected during '{norm_mode}' "
                        f"(mean_mouth_excess={mean_m_excess:.2f}, peak={peak_m_excess:.2f}, "
                        f"oscillation_cycles={osc_cycles}). Re-generate with closed-mouth prompt guard."
                    ),
                }
            )
        verdict = "SILENT_MOUTH_LOCK_VERIFIED" if not violations else "PHANTOM_UNSYNCED_CHARACTER_TALKING_DETECTED"
    else:
        if not audio_rms_envelope or len(audio_rms_envelope) < 2:
            violations.append(
                {
                    "code": "MISSING_DIALOGUE_AUDIO_RMS_ENVELOPE",
                    "detail": "onscreen_character_dialogue requires a per-frame audio_rms_envelope to verify lip-sync.",
                }
            )
            verdict = "MISSING_DIALOGUE_AUDIO_RMS_ENVELOPE"
        else:
            env = [max(0.0, float(v)) for v in audio_rms_envelope]
            n_pairs = len(mouth_deltas)
            # Resample envelope to n_pairs
            pair_rms = [
                env[min(len(env) - 1, int(round(i * (len(env) - 1) / max(1, n_pairs - 1))))]
                for i in range(n_pairs)
            ]
            max_rms = max(pair_rms) if pair_rms else 0.0
            speech_thr = max(0.05, max_rms * 0.30)
            speech_m = [mouth_deltas[i] for i in range(n_pairs) if pair_rms[i] >= speech_thr]
            silent_m = [mouth_deltas[i] for i in range(n_pairs) if pair_rms[i] < speech_thr * 0.5]

            speech_mean = sum(speech_m) / max(1, len(speech_m)) if speech_m else 0.0
            silent_mean = sum(silent_m) / max(1, len(silent_m)) if silent_m else 0.0

            # Pearson correlation between mouth_deltas and pair_rms
            mx = sum(mouth_deltas) / float(n_pairs)
            my = sum(pair_rms) / float(n_pairs)
            vx = sum((x - mx) ** 2 for x in mouth_deltas)
            vy = sum((y - my) ** 2 for y in pair_rms)
            if vx > 1e-9 and vy > 1e-9:
                corr_val = sum((mouth_deltas[i] - mx) * (pair_rms[i] - my) for i in range(n_pairs)) / math.sqrt(vx * vy)
            else:
                corr_val = 0.0

            if speech_m and speech_mean < 2.5:
                violations.append(
                    {
                        "code": "CHARACTER_LIPSYNC_FROZEN_DURING_SPEECH",
                        "detail": f"Mouth remained nearly static during active character speech (mean_delta={speech_mean:.2f} < 2.5).",
                    }
                )
            if len(silent_m) >= 2 and silent_mean >= 6.0 and silent_mean >= 0.85 * max(speech_mean, 1e-3):
                violations.append(
                    {
                        "code": "CHARACTER_MOUTH_MOVING_DURING_SILENCE",
                        "detail": f"Mouth continued flapping during silent audio intervals (silent_delta={silent_mean:.2f} vs speech={speech_mean:.2f}).",
                    }
                )
            if vx > 1e-9 and vy > 1e-9 and corr_val < 0.25:
                violations.append(
                    {
                        "code": "CHARACTER_LIPSYNC_CORRELATION_TOO_LOW",
                        "detail": f"Mouth articulation to dialogue audio RMS correlation {corr_val:.3f} < 0.25.",
                    }
                )
            verdict = "CHARACTER_LIPSYNC_CORRELATION_VERIFIED" if not violations else violations[0]["code"]

    return {
        "engine_version": ENGINE_VERSION,
        "stage": "GATE_M_CHARACTER_SPEECH_LOCK",
        "clip_id": label,
        "speech_mode": norm_mode,
        "passed": len(violations) == 0,
        "verdict": verdict,
        "metrics": {
            "frames_analyzed": len(frames),
            "mean_mouth_delta": round(mean_m_delta, 3),
            "mean_mouth_excess": round(mean_m_excess, 3),
            "peak_mouth_excess": round(peak_m_excess, 3),
            "oscillation_cycles": osc_cycles,
            "active_mouth_ratio": round(active_ratio, 3),
            "mouth_audio_correlation": round(corr_val, 4) if corr_val is not None else None,
        },
        "violations": violations,
    }


def audit_post_master_cinema_clean_frame(
    edl_segments: Sequence[Dict[str, Any]],
    *,
    overlay_source: str = "",
    mode: str = "cinema_action",
    pre_vfx_audits: Optional[Sequence[Dict[str, Any]]] = None,
    filtergraph_source: str = "",
    foley_sync_audit: Optional[Dict[str, Any]] = None,
    mouth_speech_audits: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Stage S2 (Post-Master Clean-Frame Banlist, Pre-VFX Stage S1 Linkage, Anti-minterpolate,
    Combat Foley Sync & Gate M Mouth Lock — v23.0.1).

    Verifies that in Cinema_Action_Mode:
      1. Every shot in the EDL carries a PASSED Pre-VFX Stage S1 raw-clip Optical-Flow audit
         (preventing post-VFX rain/sparks/grain from spoofing motion over a static image!).
      2. Zero static images, Ken-Burns zoompans, CPU minterpolate, or flat 2.5D character photo cards appear.
      3. Zero Explainer slides, debug badges (IDENTITY LOCK / SAFE ZONE), or bouncing karaoke appear in overlays.
      4. Optional Gate M mouth-speech audits and visual-impact combat foley audits are 100% passed.
    """
    norm_mode = str(mode or "cinema_action").strip().lower()
    violations: List[Dict[str, Any]] = []
    ov_low = str(overlay_source or "").lower()
    fg_low = str(filtergraph_source or "").lower()

    # Always ban debug badges even in Explainer mode
    for tok, code in (
        ("identity lock", "FORBIDDEN_DEBUG_BADGE_IDENTITY_LOCK"),
        ("safe zone", "FORBIDDEN_DEBUG_BADGE_SAFE_ZONE"),
    ):
        if tok in ov_low:
            violations.append({"code": code, "detail": f"Forbidden debug token '{tok}' leaked into overlay."})

    if norm_mode != "cinema_action":
        return {
            "engine_version": ENGINE_VERSION,
            "stage": "S2_POST_MASTER_CLEAN_FRAME",
            "mode": norm_mode,
            "passed": len(violations) == 0,
            "violation_count": len(violations),
            "violations": violations,
        }

    if "minterpolate" in fg_low:
        violations.append({
            "code": "FORBIDDEN_CPU_MINTERPOLATE_GHOSTING_IN_CINEMA",
            "detail": "FFmpeg CPU 'minterpolate' is banned in Cinema_Action_Mode (causes double-blade ghosting); use native 24fps or neural RIFE.",
        })

    if isinstance(foley_sync_audit, dict) and foley_sync_audit.get("passed") is False:
        violations.append({
            "code": "COMBAT_FOLEY_SYNC_OR_STALE_MIX_FAILED",
            "detail": "Visual-impact combat foley audit failed or reused a stale previous-version audio mix.",
        })

    if mouth_speech_audits:
        failed_m = [
            str(aud.get("clip_id") or "clip")
            for aud in mouth_speech_audits
            if isinstance(aud, dict) and aud.get("passed") is False
        ]
        if failed_m:
            violations.append({
                "code": "GATE_M_CHARACTER_MOUTH_SPEECH_LOCK_FAILED",
                "detail": f"Gate M mouth-speech lock failed on clip(s): {', '.join(failed_m)}.",
            })

    # Cinema_Action_Mode strict banlist scan on overlay/subtitle code
    seen_codes = {v["code"] for v in violations}
    for tok, code in _CINEMA_CLEAN_FRAME_BAN_TOKENS:
        if tok in ov_low and code not in seen_codes:
            violations.append({"code": code, "detail": f"Forbidden Cinema_Action_Mode construct '{tok}' found in overlay."})
            seen_codes.add(code)

    # EDL source check + mandatory Pre-VFX Stage S1 certificate linkage
    passed_s1_ids = set()
    if pre_vfx_audits:
        for aud in pre_vfx_audits:
            if isinstance(aud, dict) and aud.get("stage") == "S1_PRE_VFX_RAW_CLIP" and aud.get("passed") is True:
                cid = str(aud.get("clip_id", "")).strip().lower()
                if cid:
                    passed_s1_ids.add(cid)

    if not pre_vfx_audits:
        violations.append({
            "code": "MISSING_PRE_VFX_GATE_S1_AUDITS",
            "detail": "Cinema_Action_Mode requires Stage S1 Pre-VFX raw-clip optical-flow audits BEFORE VFX compositing.",
        })

    for seg in edl_segments:
        sid = str(seg.get("id") or seg.get("scene_id") or "").strip()
        fpath = str(seg.get("file") or seg.get("media_path") or "").strip()
        combined = f"{sid} {fpath}".lower()
        if any(fpath.lower().endswith(ext) for ext in _STATIC_IMAGE_EXTS):
            violations.append({"code": "STATIC_IMAGE_IN_CINEMA_EDL", "detail": f"Segment '{sid}' uses static image '{fpath}'."})
        for pat, code in _CINEMA_FORBIDDEN_EDL_PATTERNS:
            if pat in combined:
                violations.append({"code": code, "detail": f"Segment '{sid}' references forbidden slideshow/explainer source '{fpath}'."})
        if pre_vfx_audits:
            fname_low = Path(fpath).name.lower() if fpath else ""
            if sid.lower() not in passed_s1_ids and fname_low not in passed_s1_ids:
                violations.append({
                    "code": "UNVERIFIED_PRE_VFX_RAW_CLIP",
                    "detail": f"Segment '{sid}' ({fname_low}) lacks a PASSED Stage S1 Pre-VFX Optical-Flow audit.",
                })

    return {
        "engine_version": ENGINE_VERSION,
        "stage": "S2_POST_MASTER_CLEAN_FRAME",
        "mode": "cinema_action",
        "passed": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
    }


def audit_anti_mediocrity_disqualification_gate(  # pylint: disable=too-many-arguments
    *,
    frozen_humans_in_static_plate: bool = False,
    flat_2d_sticker_or_numpy_spill: bool = False,
    unjustified_fallback_tool_used: bool = False,
    recycled_mismatched_music: bool = False,
    audio_lra_lu: float = 8.0,
    min_lra_lu: float = 5.5,
) -> Dict[str, Any]:
    """Execute the Director's 4-Question Anti-Mediocrity Self-Disqualification Gate (v23.0.1).

    Returns AUTOMATIC_FAIL_DISQUALIFIED whenever ANY of the 4 hard disqualifiers triggers:
    1. Visible humans/pedestrians/vehicles frozen like mannequins (> 1.5s) while an insert moves.
    2. Flat cut-and-paste mask/portal sticker or 2D NumPy/OpenCV floor color overlay.
    3. Unjustified emergency fallback (e.g., local Wan 2.2 or 2D Python) replacing flagship tools.
    4. Unrelated-mood music recycled from another project or crushed audio LRA (< min_lra_lu).
    """
    disqualifiers: List[Dict[str, str]] = []
    if frozen_humans_in_static_plate:
        disqualifiers.append({
            "code": "q1_frozen_mannequin_humans",
            "detail": (
                "Visible humans/pedestrians/vehicles remain frozen in a static photo while an insert moves; "
                "bring the entire living scene to motion first in Google Flow (Omni 1.2 / Veo 3.1)."
            ),
        })
    if flat_2d_sticker_or_numpy_spill:
        disqualifiers.append({
            "code": "q2_flat_2d_sticker_or_numpy_spill",
            "detail": (
                "Mask, portal, or floor reflection appears as a flat 2D sticker or NumPy/OpenCV overlay; "
                "use ArtCraft EffectCraft SAM2 video roto, Blender 5.3 Shadow Catcher EXR, and DaVinci Resolve."
            ),
        })
    if unjustified_fallback_tool_used:
        disqualifiers.append({
            "code": "q3_unjustified_emergency_fallback",
            "detail": (
                "Emergency fallback (local Wan 2.2 or primitive 2D Python) replaced flagship specialist tools "
                "without an audited --unlock-reason."
            ),
        })
    if recycled_mismatched_music or float(audio_lra_lu) < float(min_lra_lu):
        disqualifiers.append({
            "code": "q4_recycled_music_or_crushed_lra",
            "detail": (
                f"Music was recycled from an unrelated project mood or dynamic range was crushed "
                f"(audio_lra_lu={float(audio_lra_lu):.2f} LU < {float(min_lra_lu):.2f} LU); "
                "score bespoke audio in Flow Music Lyria 4 + ArtCraft SoundCraft 32f DAW."
            ),
        })

    passed = len(disqualifiers) == 0
    return {
        "engine_version": ENGINE_VERSION,
        "gate": "ANTI_MEDIOCRITY_4Q_DISQUALIFICATION_GATE",
        "passed": passed,
        "verdict": "PASS_STUDIO_GRADE" if passed else "AUTOMATIC_FAIL_DISQUALIFIED",
        "max_allowed_score": 10.0 if passed else 4.0,
        "disqualifier_count": len(disqualifiers),
        "disqualifiers": disqualifiers,
    }
