#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v20.4.0 — Multi-Layer Collage (V1-V7), Visual Design Aesthetics & Strict Retro
Separation, Asset-Scarcity Adaptation, Standardized AI JSON Montage Spec & 12-Point Forensic QA.

100% pure Python standard library.
"""

from __future__ import annotations

import json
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

ENGINE_VERSION = "20.4.0"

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
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[base];"
            f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[tex];"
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

    # 2. AI seam & head/tail freeze trim check
    max_hold = float(motion_res["motion_audit"]["max_hold_s"])
    c2_pass = max_hold <= 2.2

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
    }
