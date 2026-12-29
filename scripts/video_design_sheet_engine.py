#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v20.7.0 — Custom/Bespoke Living Video Design Sheet, Stage-3 Approval Gate & Creative Trinity Engine.

Pure-stdlib (Python 3.9+) autonomous Art Director & Post-Production Look-Development engine:
- Enforces the sequential 5-Stage Production Lifecycle with a strict Stage-3 Look-Dev Lock
  (`MUST_COMPLETE_BEFORE_TIMELINE_EDIT`) before Stage-4 timeline editing.
- Executes the 7-Step Zero-Spec Autonomous Reverse-Design Engine whenever raw clips or a brief
  arrive without an attached Design Sheet:
  1. Multimodal media forensics (resolution, FPS, Log/HLG/HDR10 -> Rec.709 CST detection, duration).
  2. Context-to-Style 4-archetype inference matrix (`formal_editorial`, `high_energy_commercial`,
     `calm_cinematic`, `structured_explainer`).
  3. Master Living Video Design Sheet v3.0 JSON synthesis (`60-30-10` palette with programmatic
     `>= 7.0:1` WCAG AAA contrast enforcement, screen-optimized Arabic typography & containers,
     pixel-exact platform safe zones for `9:16` / `4:5` / `16:9` / `1:1`, non-linear Bezier easing,
     Visual Calm bounds, and `ITU-R BS.1770-5` `-14/-23 LUFS` + `<= -1.0 dBTP` + `Lyria 4`
     4-way `Stem-Aware Spectral Ducking` audio matrix) + compact v1 spec interoperability.
  4. Action-driven visual choreography anchored to spoken words & BPM beat grid.
  5. Zero-friction decision policy + non-blocking Spelling Doubt Ledger.
  6. 4 real PNG Style Frames (`01_hook_title_frame.png`..`04_payoff_cta_endcard_frame.png`) +
     self-contained RTL `design_sheet_board.html` + Pre-Export 10-Point Forensic QC Gate.
  7. Creative Trinity Live Handoff Bundle (`Google AI Studio` + `Google Flow` + `Google Flow Music / Lyria 4`).
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "20.7.0"

ENGINE_VERSION: str = STUDIO_VERSION

# Field-proven deterministic rendering guardrails for Arabic banners & zero-drift video spines (v18.2.0)
DEFAULT_RENDER_ENGINEERING_GUARDRAILS: Dict[str, Any] = {
    "arabic_banner_layout_engine": "css_flexbox_inline_flex_auto_stretch",
    "forbid_js_width_measure_before_font_ready": True,
    "zero_drift_concat_policy": "exact_integer_frames_v_with_timescale_30000",
    "ffmpeg_per_segment_flags": ["-frames:v", "<n_frames>", "-video_track_timescale", "30000"],
    "setpts_reset_per_segment": "setpts=PTS-STARTPTS",
}

BESPOKE_DESIGN_SHEET_9_SECTIONS: Tuple[str, ...] = (
    "01_style_master_board",
    "02_layered_component_geometry_table",
    "03_lettering_hierarchy_by_position",
    "04_canvas_pixel_placement_map",
    "05_cover_card_variants",
    "06_sequential_motion_and_land_hold_rules",
    "07_strict_prohibitions_negative_prompt",
    "08_transparent_reusable_asset_kit",
    "09_four_mandatory_style_frames_for_approval",
)

# ---------------------------------------------------------------------------
# 1. 5-Stage Production Pipeline Specification (v3.0 Creative Trinity)
# ---------------------------------------------------------------------------
FIVE_STAGE_PIPELINE_ORDER: Tuple[str, ...] = (
    "1_Pre_Production",
    "2_Production",
    "3_Living_Design_Sheet_and_Look_Dev",
    "4_Post_Production",
    "5_Forensic_QC_and_Final_Delivery",
)

FIVE_STAGE_PIPELINE_SPEC: List[Dict[str, Any]] = [
    {
        "stage": "1_Pre_Production",
        "owner": "Google_AI_Studio_Strategist",
        "tasks": [
            "Concept_and_Target_Outcome_Brief",
            "Hook_Driven_Scriptwriting_6_to_10s_Beats",
            "Shot_Feasibility_and_Arabic_G2P_Phonetics_Check",
        ],
    },
    {
        "stage": "2_Production",
        "owner": "Camera_Crew_or_Google_Flow_Generator",
        "tasks": [
            "Lighting_and_Clean_Audio_Setup_or_AI_Studio_TTS",
            "Filming_or_Flow_Generating_A_Roll_and_B_Roll",
            "Media_Organization_Metadata_and_Backup",
        ],
    },
    {
        "stage": "3_Living_Design_Sheet_and_Look_Dev",
        "owner": "AI_Agent_Orchestrating_AIStudio_Flow_FlowMusic",
        "gate_rule": "MUST_COMPLETE_BEFORE_TIMELINE_EDIT",
        "ai_fallback_actions_when_missing": [
            "AI_Studio_Run_Media_ASR_and_LUFS_Forensics",
            "AI_Studio_Synthesize_Bespoke_Visual_Design_Sheet_9_Sections",
            "Google_Flow_Generate_4_Flagship_Style_Frames_and_Consistency_Anchors",
            "Pause_for_Explicit_User_Approval_Before_Stage_4_Timeline_Edit",
            "Flow_Music_Lyria4_Generate_BPM_Song_Plan_and_4_Way_Stem_Split",
        ],
        "tasks": [
            "Visual_and_Technical_Specs_JSON_Lock",
            "Live_Style_Frames_Contrast_and_SafeZone_Approval",
            "Stem_Split_Audio_and_Motion_Assets_Preparation",
        ],
    },
    {
        "stage": "4_Post_Production",
        "owner": "Video_Editor_or_Programmatic_Remotion_FFmpeg_Engine",
        "tasks": [
            "Silence_Trimming_and_Beat_Grid_Rough_Cut",
            "Frame_Accurate_Fine_Cut_and_J_L_Cuts",
            "Word_Anchored_Motion_Graphics_and_Arabic_Typography",
            "Color_Space_Transform_and_Skin_Safe_Grading",
            "Stem_Aware_Spectral_Ducking_Motivated_SFX_and_LUFS_Mastering",
        ],
    },
    {
        "stage": "5_Forensic_QC_and_Final_Delivery",
        "owner": "Google_AI_Studio_Forensic_QA_Trinity",
        "tasks": [
            "End_to_End_Visual_Physics_Arabic_Phonetics_and_SafeZone_Audit",
            "Master_and_Web_Optimized_Export",
            "Multi_Platform_Aspect_Ratio_Versioning_and_SRT",
        ],
    },
]

# ---------------------------------------------------------------------------
# 2. Platform Safe-Zone Pixel Geometry, Archetypes & Anti-Patterns
# ---------------------------------------------------------------------------
FORMAT_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
}

PLATFORM_SAFE_ZONES_PX: Dict[str, Dict[str, Any]] = {
    "9:16": {
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "top_clearance": 240,
        "bottom_clearance": 420,
        "right_clearance": 150,
        "left_clearance": 90,
        "active_safe_box_px": [840, 1260],
        "instagram_grid_4x5_safe_y_range": [420, 1500],
        "caption_vertical_anchor_ratio": 0.72,
        "protect_face_bounding_box": True,
        "target_platforms": ["Instagram_Reels", "TikTok", "YouTube_Shorts"],
    },
    "4:5": {
        "aspect_ratio": "4:5",
        "resolution": "1080x1350",
        "top_clearance": 150,
        "bottom_clearance": 210,
        "right_clearance": 120,
        "left_clearance": 120,
        "active_safe_box_px": [840, 990],
        "instagram_grid_4x5_safe_y_range": [150, 1140],
        "caption_vertical_anchor_ratio": 0.74,
        "protect_face_bounding_box": True,
        "target_platforms": ["Instagram_Feed", "Meta_Feed", "LinkedIn_Feed"],
    },
    "1:1": {
        "aspect_ratio": "1:1",
        "resolution": "1080x1080",
        "top_clearance": 110,
        "bottom_clearance": 160,
        "right_clearance": 110,
        "left_clearance": 110,
        "active_safe_box_px": [860, 810],
        "instagram_grid_4x5_safe_y_range": [110, 920],
        "caption_vertical_anchor_ratio": 0.75,
        "protect_face_bounding_box": True,
        "target_platforms": ["Social_Square_Feed", "LinkedIn_Square"],
    },
    "16:9": {
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "top_clearance": 90,
        "bottom_clearance": 140,
        "right_clearance": 160,
        "left_clearance": 160,
        "active_safe_box_px": [1600, 850],
        "instagram_grid_4x5_safe_y_range": [90, 940],
        "caption_vertical_anchor_ratio": 0.78,
        "protect_face_bounding_box": True,
        "target_platforms": ["YouTube_Main", "Presentations", "Broadcast_Screens"],
    },
}

MANDATORY_STYLE_FRAMES: Tuple[Dict[str, str], ...] = (
    {
        "id": "01_Hook_Title_Frame_Flow_2K",
        "filename": "01_hook_title_frame.png",
        "role": "Hook / Opening Title Frame",
        "purpose_ar": "إطار الخطاف الافتتاحي (0–2.2s): يختبر العنوان البطولي وتوجيه بؤرة الانتباه",
    },
    {
        "id": "02_Speaker_Caption_and_LowerThird_Frame_Flow_2K",
        "filename": "02_typography_lower_third_frame.png",
        "role": "Typography & Lower-Third Frame",
        "purpose_ar": "إطار النصوص والتعريفات: يختبر التباين (>= 7:1) والجيب السفلي الآمن وحماية الوجه",
    },
    {
        "id": "03_Split_or_Full_Visual_Explanation_Frame_Flow_2K",
        "filename": "03_visual_stage_split_frame.png",
        "role": "Visual Stage / Split-Screen Frame",
        "purpose_ar": "إطار الشرح البصري المقسوم/الكامل: يختبر تناوب التكوين ولوحة الألوان 60-30-10",
    },
    {
        "id": "04_Payoff_and_CTA_EndCard_Frame_Flow_2K",
        "filename": "04_payoff_cta_endcard_frame.png",
        "role": "Payoff & CTA End-Card Frame",
        "purpose_ar": "إطار الخاتمة والدعوة لاتخاذ إجراء: يثبّت الشعار ولون التمييز 10% وقفلة Lyria 4",
    },
)

PROHIBITED_VISUAL_ANTI_PATTERNS: Tuple[str, ...] = (
    "Character-by-character Arabic text animation",
    "Splitting one Arabic multi-word headline into scattered separate boxes",
    "Unblurred or unscrimmed busy motion behind body text",
    "Stacking more than 2 concurrent independent moving elements",
    "Flashy 3D spins or star wipes",
)

ARCHETYPE_INFERENCE_MATRIX: Dict[str, Dict[str, Any]] = {
    "formal_editorial": {
        "archetype_id": "formal_editorial",
        "label_ar": "تحريري إخباري / مؤسسي رصين",
        "visual_mood": "Formal Editorial Dark — clean, high-contrast, authoritative, zero clutter",
        "primary_60_bg": "#0F172A",
        "secondary_30_surface": "#1E293B",
        "secondary_support_accent": "#38BDF8",
        "accent_10_focal": "#F59E0B",
        "primary_text": "#FFFFFF",
        "grading_contrast": "Medium-High",
        "grading_temperature": "Neutral-Cool shadows with natural warm skin tones",
        "grading_saturation": "Balanced (102%)",
        "headline_font": "IBM Plex Sans Arabic",
        "headline_weight": 700,
        "body_font": "IBM Plex Sans Arabic",
        "body_weight": 500,
        "container_type": "dark_glassmorphism",
        "container_rgba": "rgba(15, 23, 42, 0.82)",
        "backdrop_blur_px": 12,
        "border_radius_px": 14,
        "cut_frequency_sec_range": [2.5, 4.0],
        "jump_cut_zoom_range": [1.0, 1.08],
        "easing_primary": "cubic-bezier(0.22, 1, 0.36, 1)",
        "easing_accent_pop": "cubic-bezier(0.34, 1.35, 0.64, 1)",
        "approved_transitions": ["Hard Cut", "J-Cut", "L-Cut", "Clean Match Cut"],
        "bpm": 100,
        "bpm_range": [95, 105],
        "music_feel": "Modern minimal tech pulse, warm sub-bass, subtle glass plucks, instrumental only",
    },
    "high_energy_commercial": {
        "archetype_id": "high_energy_commercial",
        "label_ar": "تسويقي وإعلاني حيوي عالي الطاقة",
        "visual_mood": "High-Energy Commercial — bold contrast, crisp focal highlights, energetic kinetic rhythm",
        "primary_60_bg": "#0B0F19",
        "secondary_30_surface": "#1F2937",
        "secondary_support_accent": "#FB923C",
        "accent_10_focal": "#EAB308",
        "primary_text": "#FFFFFF",
        "grading_contrast": "High",
        "grading_temperature": "Teal shadows with warm vibrant skin tones and amber highlights",
        "grading_saturation": "Vibrant (110%)",
        "headline_font": "Cairo",
        "headline_weight": 800,
        "body_font": "Readex Pro",
        "body_weight": 600,
        "container_type": "protected_free_caption",
        "container_rgba": "rgba(11, 15, 25, 0.78)",
        "backdrop_blur_px": 12,
        "border_radius_px": 16,
        "cut_frequency_sec_range": [1.5, 2.5],
        "jump_cut_zoom_range": [1.0, 1.12],
        "easing_primary": "cubic-bezier(0.25, 1, 0.5, 1)",
        "easing_accent_pop": "cubic-bezier(0.34, 1.35, 0.64, 1)",
        "approved_transitions": ["Hard Cut", "J-Cut", "Zoom Match Cut", "Whip Pan"],
        "bpm": 122,
        "bpm_range": [118, 126],
        "music_feel": "Energetic modern commercial groove, punchy kick, crisp percussion, decisive brand sting",
    },
    "calm_cinematic": {
        "archetype_id": "calm_cinematic",
        "label_ar": "سينمائي ووثائقي هادئ",
        "visual_mood": "Calm Cinematic — atmospheric warm dark shadows, breathing narrative pace, refined optics",
        "primary_60_bg": "#141619",
        "secondary_30_surface": "#272A30",
        "secondary_support_accent": "#94A3B8",
        "accent_10_focal": "#D97706",
        "primary_text": "#F8FAFC",
        "grading_contrast": "Medium-Soft Film Curve",
        "grading_temperature": "Warm golden highlights with deep charcoal shadows and natural skin tones",
        "grading_saturation": "Natural Filmic (98%)",
        "headline_font": "IBM Plex Sans Arabic",
        "headline_weight": 700,
        "body_font": "IBM Plex Sans Arabic",
        "body_weight": 500,
        "container_type": "protected_free_caption",
        "container_rgba": "rgba(20, 22, 25, 0.72)",
        "backdrop_blur_px": 10,
        "border_radius_px": 12,
        "cut_frequency_sec_range": [5.0, 8.0],
        "jump_cut_zoom_range": [1.0, 1.05],
        "easing_primary": "cubic-bezier(0.25, 1, 0.5, 1)",
        "easing_accent_pop": "cubic-bezier(0.22, 1, 0.36, 1)",
        "approved_transitions": ["Hard Cut", "L-Cut", "J-Cut", "Luma Fade"],
        "bpm": 78,
        "bpm_range": [70, 84],
        "music_feel": "Warm cinematic acoustic & orchestral score, gentle strings, deep expressive ambience",
    },
    "structured_explainer": {
        "archetype_id": "structured_explainer",
        "label_ar": "تعليمي وشرح خطوات منظم",
        "visual_mood": "Structured Explainer — crisp hierarchy, split-screen visual stages, calm cognitive cadence",
        "primary_60_bg": "#0F172A",
        "secondary_30_surface": "#1E293B",
        "secondary_support_accent": "#38BDF8",
        "accent_10_focal": "#F59E0B",
        "primary_text": "#FFFFFF",
        "grading_contrast": "Medium",
        "grading_temperature": "Clean neutral daylight white balance with skin-tone lock",
        "grading_saturation": "Natural (104%)",
        "headline_font": "IBM Plex Sans Arabic",
        "headline_weight": 700,
        "body_font": "Almarai",
        "body_weight": 400,
        "container_type": "dark_glassmorphism",
        "container_rgba": "rgba(15, 23, 42, 0.80)",
        "backdrop_blur_px": 12,
        "border_radius_px": 14,
        "cut_frequency_sec_range": [3.0, 5.0],
        "jump_cut_zoom_range": [1.0, 1.08],
        "easing_primary": "cubic-bezier(0.22, 1, 0.36, 1)",
        "easing_accent_pop": "cubic-bezier(0.34, 1.35, 0.64, 1)",
        "approved_transitions": ["Hard Cut", "J-Cut", "L-Cut", "Zoom Match Cut"],
        "bpm": 92,
        "bpm_range": [88, 96],
        "music_feel": "Warm lo-fi and soft studio keys, clean rhythmic texture, zero vocal distraction",
    },
}

_ARCHETYPE_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "high_energy_commercial": (
        "عرض", "خصم", "تسويق", "إعلان", "اعلان", "منتج", "شراء", "مهرجان", "فعالية", "فعاليات",
        "سوق", "بازار", "حماس", "حماسي", "مطعم", "مقهى", "ريل", "ريلز", "تيك توك",
        "commercial", "promo", "ad", "sale", "discount", "launch", "festival", "bazaar",
        "event", "ecommerce", "hype", "viral", "high_energy", "marketing_promo", "event_recap",
    ),
    "calm_cinematic": (
        "قصة", "وثائقي", "تراث", "تاريخ", "تأمل", "سينما", "سينمائي", "رحلة", "ثقافي", "شعر",
        "documentary", "story", "cinema", "cinematic", "heritage", "history", "calm",
        "reflection", "narrative", "story_cinema",
    ),
    "structured_explainer": (
        "شرح", "خطوات", "درس", "تعليمي", "تدريب", "برمجيات", "دليل", "جامعة", "تخرج", "مقارنة",
        "كيف", "تعلم", "إحصائيات", "explainer", "tutorial", "course", "steps", "how to",
        "educational", "capstone", "academic", "walkthrough", "saas", "guide",
    ),
    "formal_editorial": (
        "أعمال", "اعمال", "مال", "استثمار", "قانون", "استشارات", "تقرير", "إخباري", "اخباري",
        "مؤسسي", "شركة", "اقتصاد", "تقنية", "حوكمة", "مؤتمر", "تحليل",
        "business", "finance", "legal", "corporate", "editorial", "news", "report",
        "authority", "consulting", "executive", "talking_head_pro",
    ),
}

_ACTION_VISUAL_TRIGGERS: Tuple[Tuple[str, str, str], ...] = (
    (r"(?:نمو|ارتفاع|زيادة|تضاعف|قفز|growth|increase|scale|double|triple|\d+%|\d+x)", "growth_metric_chart", "full_screen_visual_payoff"),
    (r"(?:مقارنة|مقابل|الفرق|ضد|قبل|بعد|vs\.?|versus|compare|before|after)", "comparison_vs_split", "split_screen_stage"),
    (r"(?:خطوة|خطوات|أولاً|ثانياً|ثالثاً|مرحلة|مراحل|مسار|step\s*\d|first|second|stage|pipeline)", "step_sequence_flow", "split_screen_stage"),
    (r"(?:تكلفة|سعر|ميزانية|ريال|دينار|دولار|\$|cost|price|budget|roi|revenue)", "cost_price_callout", "split_screen_stage"),
    (r"(?:خطر|تحذير|خطأ|ممنوع|تجنب|فشل|warning|mistake|risk|avoid|danger)", "warning_do_dont_card", "split_screen_stage"),
    (r"(?:انتقال|تحول|تغيير|تجميع|ربط|دمج|transition|transform|connect|combine)", "process_transform_diagram", "split_screen_stage"),
)

_MEDIA_VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
_MEDIA_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
_MEDIA_AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg"}


# ---------------------------------------------------------------------------
# 3. WCAG AAA Contrast Math (`>= 7.0:1`) & 60-30-10 Palette Enforcement
# ---------------------------------------------------------------------------
def _parse_hex_rgb(hex_color: str) -> Tuple[int, int, int]:
    cleaned = str(hex_color or "#0B0F19").strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        return (11, 15, 25)
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def _rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    r = max(0, min(255, int(rgb[0])))
    g = max(0, min(255, int(rgb[1])))
    b = max(0, min(255, int(rgb[2])))
    return f"#{r:02X}{g:02X}{b:02X}"


def _relative_luminance(rgb: Tuple[int, int, int]) -> float:
    def _lin(channel: int) -> float:
        c = channel / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def compute_wcag_contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Compute exact WCAG 2.x relative-luminance contrast ratio between two HEX colors."""
    l1 = _relative_luminance(_parse_hex_rgb(fg_hex))
    l2 = _relative_luminance(_parse_hex_rgb(bg_hex))
    bright = max(l1, l2)
    dark = min(l1, l2)
    return round((bright + 0.05) / (dark + 0.05), 2)


def ensure_wcag_aaa_palette(
    primary_bg: str,
    secondary_surface: str,
    accent_focal: str,
    primary_text: str = "#FFFFFF",
    min_ratio: float = 7.0,
) -> Dict[str, Any]:
    """Guarantee >= 7.0:1 WCAG AAA contrast between primary text and primary/secondary backing surfaces."""
    p_bg = _rgb_to_hex(_parse_hex_rgb(primary_bg))
    s_bg = _rgb_to_hex(_parse_hex_rgb(secondary_surface))
    acc = _rgb_to_hex(_parse_hex_rgb(accent_focal))
    txt = _rgb_to_hex(_parse_hex_rgb(primary_text))

    adjusted = False
    ratio_primary = compute_wcag_contrast_ratio(txt, p_bg)
    if ratio_primary < min_ratio:
        r_white = compute_wcag_contrast_ratio("#FFFFFF", p_bg)
        r_dark = compute_wcag_contrast_ratio("#0F172A", p_bg)
        if max(r_white, r_dark) >= min_ratio:
            txt = "#FFFFFF" if r_white >= r_dark else "#0F172A"
            adjusted = True
        else:
            # Mid-tone background: darken surface cleanly to anchor white text >= 7.0:1
            r, g, b = _parse_hex_rgb(p_bg)
            for factor in (0.75, 0.55, 0.38, 0.25, 0.16):
                cand = _rgb_to_hex((int(r * factor), int(g * factor), int(b * factor)))
                if compute_wcag_contrast_ratio("#FFFFFF", cand) >= min_ratio:
                    p_bg = cand
                    txt = "#FFFFFF"
                    adjusted = True
                    break
            else:
                p_bg = "#0B0F19"
                txt = "#FFFFFF"
                adjusted = True
        ratio_primary = compute_wcag_contrast_ratio(txt, p_bg)

    ratio_secondary = compute_wcag_contrast_ratio(txt, s_bg)
    if ratio_secondary < min_ratio:
        sr, sg, sb = _parse_hex_rgb(s_bg)
        is_light_text = _relative_luminance(_parse_hex_rgb(txt)) > 0.5
        if is_light_text:
            for factor in (0.78, 0.60, 0.42, 0.28):
                cand = _rgb_to_hex((int(sr * factor), int(sg * factor), int(sb * factor)))
                if compute_wcag_contrast_ratio(txt, cand) >= min_ratio:
                    s_bg = cand
                    adjusted = True
                    break
            else:
                s_bg = "#1E293B"
                adjusted = True
        else:
            s_bg = "#F1F5F9"
            adjusted = True
        ratio_secondary = compute_wcag_contrast_ratio(txt, s_bg)

    return {
        "primary_60_bg": p_bg,
        "secondary_30_surface": s_bg,
        "accent_10_focal": acc,
        "primary_text": txt,
        "contrast_ratio_primary": ratio_primary,
        "contrast_ratio_secondary": ratio_secondary,
        "min_contrast_ratio": float(min_ratio),
        "wcag_aaa_passed": ratio_primary >= min_ratio and ratio_secondary >= min_ratio,
        "auto_adjusted": adjusted,
    }


# ---------------------------------------------------------------------------
# 4. Step 1 & Step 2: Multimodal Media Forensics & Context-to-Style Inference
# ---------------------------------------------------------------------------
def _ffprobe_one_clip(path: Path) -> Dict[str, Any]:
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin or not path.is_file():
        return {"path": str(path), "probed": False}
    try:
        proc = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-show_entries",
                "format=duration:stream=codec_type,width,height,r_frame_rate,color_transfer,color_space,pix_fmt",
                "-of",
                "json",
                str(path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return {"path": str(path), "probed": False}
        data = json.loads(proc.stdout)
        streams = data.get("streams") or []
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
        dur = float((data.get("format") or {}).get("duration") or 0.0)
        fps = 30.0
        if v_stream and v_stream.get("r_frame_rate"):
            num_s, _, den_s = str(v_stream["r_frame_rate"]).partition("/")
            try:
                num = float(num_s)
                den = float(den_s) if den_s else 1.0
                if den > 0 and num > 0:
                    fps = round(num / den, 2)
            except ValueError:
                fps = 30.0
        transfer = str((v_stream or {}).get("color_transfer") or "bt709").lower()
        cspace = str((v_stream or {}).get("color_space") or "bt709").lower()
        needs_cst = any(tok in transfer or tok in cspace for tok in ("smpte2084", "arib-std-b67", "log", "bt2020", "pq", "hlg"))
        return {
            "path": str(path),
            "probed": True,
            "width": int((v_stream or {}).get("width") or 0),
            "height": int((v_stream or {}).get("height") or 0),
            "fps": fps,
            "duration_s": round(dur, 3),
            "has_audio": a_stream is not None,
            "color_transfer": transfer,
            "color_space": cspace,
            "requires_cst_to_rec709": needs_cst,
        }
    except (OSError, ValueError, subprocess.SubprocessError):
        return {"path": str(path), "probed": False}


def probe_raw_media_for_design_sheet(
    input_dir: Optional[Union[str, Path]] = None,
    inputs: Optional[Sequence[Union[str, Path]]] = None,
) -> Dict[str, Any]:
    """Read-only forensic scan of raw video/image/audio inputs for Stage-3 Design Sheet synthesis."""
    discovered: List[Path] = []
    if input_dir:
        dpath = Path(input_dir).expanduser()
        if dpath.is_dir():
            for item in sorted(dpath.iterdir()):
                if item.is_file() and item.suffix.lower() in (_MEDIA_VIDEO_EXTS | _MEDIA_IMAGE_EXTS | _MEDIA_AUDIO_EXTS):
                    discovered.append(item)
    if inputs:
        for raw_p in inputs:
            p = Path(raw_p).expanduser()
            if p.is_file():
                discovered.append(p)

    # Deduplicate while preserving order
    seen: set = set()
    unique_paths: List[Path] = []
    for p in discovered:
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            unique_paths.append(p)

    video_clips: List[Dict[str, Any]] = []
    image_paths: List[str] = []
    audio_paths: List[str] = []
    for p in unique_paths:
        ext = p.suffix.lower()
        if ext in _MEDIA_VIDEO_EXTS:
            video_clips.append(_ffprobe_one_clip(p))
        elif ext in _MEDIA_IMAGE_EXTS:
            image_paths.append(str(p))
        elif ext in _MEDIA_AUDIO_EXTS:
            audio_paths.append(str(p))

    any_cst = any(bool(c.get("requires_cst_to_rec709")) for c in video_clips)
    total_video_dur = round(sum(float(c.get("duration_s") or 0.0) for c in video_clips), 3)
    sample_visuals = [c["path"] for c in video_clips[:4]] + image_paths[: max(0, 4 - len(video_clips))]

    detected_aspect: Optional[str] = None
    for c in video_clips:
        w, h = int(c.get("width") or 0), int(c.get("height") or 0)
        if w > 0 and h > 0:
            if h > w:
                detected_aspect = "9:16"
            elif abs(w - h) <= max(w, h) * 0.08:
                detected_aspect = "1:1"
            else:
                detected_aspect = "16:9"
            break

    return {
        "read_only_source_preserved": True,
        "video_clip_count": len(video_clips),
        "image_count": len(image_paths),
        "audio_count": len(audio_paths),
        "total_video_duration_s": total_video_dur,
        "detected_source_aspect": detected_aspect,
        "requires_cst_to_rec709": any_cst,
        "source_color_profile": "Log_or_HDR_Requires_CST_to_Rec709" if any_cst else "Auto_Detect_Rec709_or_Log_HDR_ToneMap",
        "sample_visual_paths": sample_visuals[:4],
        "video_clips": video_clips[:12],
    }


def infer_archetype_from_context(
    brief: str = "",
    script_text: str = "",
    profile_hint: str = "auto",
) -> str:
    """Context-to-Style Inference Matrix choosing one of the 4 canonical archetypes."""
    hint = str(profile_hint or "auto").strip().lower()
    if hint in ARCHETYPE_INFERENCE_MATRIX:
        return hint

    profile_map = {
        "marketing_promo": "high_energy_commercial",
        "event_recap": "high_energy_commercial",
        "street_interview": "high_energy_commercial",
        "vlog_creator": "high_energy_commercial",
        "talking_head_pro": "formal_editorial",
        "story_cinema": "calm_cinematic",
        "academic_explainer": "structured_explainer",
    }
    if hint in profile_map:
        return profile_map[hint]

    blob = f"{brief} {script_text}".lower()
    scores: Dict[str, int] = {k: 0 for k in ARCHETYPE_INFERENCE_MATRIX}
    for arch, keywords in _ARCHETYPE_KEYWORDS.items():
        for kw in keywords:
            if kw in blob:
                scores[arch] += 1

    best_arch = max(scores.items(), key=lambda kv: kv[1])
    if best_arch[1] > 0:
        return best_arch[0]
    return "formal_editorial"


# ---------------------------------------------------------------------------
# 5. Step 4 & Step 5: Action-Driven Visual Choreography & Doubt Ledger
# ---------------------------------------------------------------------------
def plan_action_visual_choreography(
    script_text: str,
    duration_s: float,
    *,
    bpm: int = 100,
) -> Dict[str, Any]:
    """Turn visualizable action sentences into beat-locked layout beats obeying Visual Calm caps."""
    dur = max(6.0, float(duration_s))
    beat_sec = 60.0 / max(50.0, float(bpm))
    no_graphic_before = 1.5
    min_rest = 2.0
    max_graphics_total = max(1, int(math.floor((dur / 30.0) * 5.0 + 0.5)))
    max_graphic_share = 0.68

    raw_sentences = [s.strip() for s in re.split(r"[.!؟?\n]+", str(script_text or "")) if s.strip()]
    if not raw_sentences:
        raw_sentences = [
            "افتتاح مباشر للمتحدث لبناء الثقة البصرية.",
            "مقارنة واضحة توضح الفارق بنسبة 3x في الأداء.",
            "خطوات عملية متسلسلة للتطبيق الفوري.",
            "الخلاصة والدعوة لاتخاذ إجراء واضح.",
        ]

    slot_dur = dur / max(1, len(raw_sentences))
    visual_beats: List[Dict[str, Any]] = []
    graphic_time_acc = 0.0
    next_allowed_graphic_t = no_graphic_before

    for idx, sent in enumerate(raw_sentences):
        t_start = round(idx * slot_dur, 2)
        t_end = round(min(dur, (idx + 1) * slot_dur), 2)
        snapped_start = round(round(t_start / beat_sec) * beat_sec, 2)

        matched_kind: Optional[str] = None
        matched_layout: str = "speaker_full_frame"
        for pattern, kind_id, layout_mode in _ACTION_VISUAL_TRIGGERS:
            if re.search(pattern, sent, re.IGNORECASE):
                matched_kind = kind_id
                matched_layout = layout_mode
                break

        can_place_graphic = (
            matched_kind is not None
            and len([b for b in visual_beats if b["layout_mode"] != "speaker_full_frame"]) < max_graphics_total
            and t_start >= next_allowed_graphic_t
            and (graphic_time_acc + (t_end - t_start)) / dur <= max_graphic_share
        )
        if can_place_graphic:
            g_start = max(no_graphic_before, snapped_start, next_allowed_graphic_t)
            g_end = min(dur, max(g_start + 1.5, t_end))
            if (graphic_time_acc + (g_end - g_start)) / dur <= max_graphic_share and g_start < dur - 0.5:
                graphic_time_acc += g_end - g_start
                next_allowed_graphic_t = round(g_end + min_rest, 2)
                visual_beats.append(
                    {
                        "beat_index": idx + 1,
                        "start_s": round(g_start, 2),
                        "end_s": round(g_end, 2),
                        "layout_mode": matched_layout,
                        "visual_cue": matched_kind,
                        "anchor_sentence": sent[:120],
                        "sync_method": "word_timestamp_anchor",
                    }
                )
                continue

        visual_beats.append(
            {
                "beat_index": idx + 1,
                "start_s": t_start,
                "end_s": t_end,
                "layout_mode": "speaker_full_frame",
                "visual_cue": "presenter_direct_connection",
                "anchor_sentence": sent[:120],
                "sync_method": "natural_speaker_breathing",
            }
        )

    graphic_count = sum(1 for b in visual_beats if b["layout_mode"] != "speaker_full_frame")
    graphic_ratio = round(graphic_time_acc / dur, 3)
    return {
        "duration_s": round(dur, 2),
        "bpm_beat_grid_sec": round(beat_sec, 3),
        "layout_modes_used": sorted({b["layout_mode"] for b in visual_beats}),
        "graphic_scene_count": graphic_count,
        "graphic_time_share_ratio": graphic_ratio,
        "visual_calm_compliant": graphic_ratio <= max_graphic_share and all(
            b["start_s"] >= no_graphic_before for b in visual_beats if b["layout_mode"] != "speaker_full_frame"
        ),
        "beats": visual_beats,
    }


def extract_spelling_doubt_ledger(
    script_text: str,
    *,
    auto_asr_used: bool = False,
) -> List[Dict[str, str]]:
    """Build a non-blocking review list of proper nouns, codes, or technical tokens for final delivery."""
    text = str(script_text or "")
    ledger: List[Dict[str, str]] = []
    seen: set = set()

    # Catch Latin acronyms/brand words embedded in Arabic scripts or numeric codes
    for m in re.finditer(r"\b[A-Z][A-Za-z0-9_-]{2,}\b|\b\d+(?:[.,]\d+)?%?\b", text):
        tok = m.group(0)
        if tok in seen:
            continue
        seen.add(tok)
        ledger.append(
            {
                "token": tok,
                "reason": "brand_or_technical_or_numeric_token",
                "suggested_verification": "تأكد من رسم الاسم أو الرقم النهائي قبل النشر.",
            }
        )
        if len(ledger) >= 12:
            break

    if auto_asr_used and not ledger:
        ledger.append(
            {
                "token": "ASR_DIALECT_REVIEW",
                "reason": "auto_asr_transcript_used",
                "suggested_verification": "مراجعة سريعة لأي أسماء أعلام أو مصطلحات لهجية ناتجة عن التفريغ الآلي.",
            }
        )
    return ledger


# ---------------------------------------------------------------------------
# 6. 5-Stage Production Pipeline Tracker & Mandatory Stage-3 Gate Lock
# ---------------------------------------------------------------------------
def build_5stage_pipeline_tracker(
    project_name: str = "CineFlow_Project",
    *,
    current_stage: str = "3_Living_Design_Sheet_and_Look_Dev",
    design_sheet_locked: bool = False,
    completed_stages: Optional[Sequence[str]] = None,
    sheet_source_mode: str = "ai_bespoke_pending_approval",
    awaiting_user_approval: bool = False,
    approved_by_user: bool = False,
) -> Dict[str, Any]:
    """Create a Production Pipeline Tracker JSON v3.1 governing all 5 sequential stages & Stage-3 approval gate."""
    done_set = set(completed_stages or [])
    effective_locked = bool(design_sheet_locked) and not bool(awaiting_user_approval)
    if effective_locked:
        done_set.add("3_Living_Design_Sheet_and_Look_Dev")
    if current_stage not in FIVE_STAGE_PIPELINE_ORDER:
        current_stage = "3_Living_Design_Sheet_and_Look_Dev"

    stages_out: List[Dict[str, Any]] = []
    for item in FIVE_STAGE_PIPELINE_SPEC:
        st_name = item["stage"]
        entry = dict(item)
        if st_name in done_set:
            entry["status"] = "completed"
        elif st_name == current_stage:
            entry["status"] = "awaiting_user_approval" if (st_name == "3_Living_Design_Sheet_and_Look_Dev" and awaiting_user_approval) else "in_progress"
        else:
            entry["status"] = "pending"
        stages_out.append(entry)

    return {
        "engine_version": ENGINE_VERSION,
        "project_name": project_name,
        "pipeline_version": "3.1_Custom_Sheet_Supremacy_and_Approval_Gate",
        "autonomous_mode_if_design_sheet_missing": True,
        "sheet_source_mode": sheet_source_mode,
        "awaiting_user_approval": bool(awaiting_user_approval),
        "approved_by_user": bool(approved_by_user),
        "current_stage": current_stage,
        "design_sheet_locked": effective_locked,
        "stage_3_gate_rule": "MUST_COMPLETE_BEFORE_TIMELINE_EDIT",
        "production_pipeline": stages_out,
    }


def advance_5stage_pipeline_tracker(
    tracker: Dict[str, Any],
    target_stage: str,
    *,
    design_sheet_locked: Optional[bool] = None,
    approved_by_user: Optional[bool] = None,
    strict: bool = False,
) -> Dict[str, Any]:
    """Advance pipeline tracker while strictly blocking Stage 4/5 if Stage 3 Look-Dev is unlocked or awaiting approval."""
    if target_stage not in FIVE_STAGE_PIPELINE_ORDER:
        raise ValueError(f"Unknown pipeline stage: {target_stage}. Valid: {FIVE_STAGE_PIPELINE_ORDER}")

    updated = json.loads(json.dumps(tracker))
    if approved_by_user is True:
        updated["approved_by_user"] = True
        updated["awaiting_user_approval"] = False
        if updated.get("sheet_source_mode") == "ai_bespoke_pending_approval":
            updated["sheet_source_mode"] = "ai_bespoke_approved"
        if design_sheet_locked is None:
            design_sheet_locked = True
    elif approved_by_user is False:
        updated["approved_by_user"] = False

    awaiting = bool(updated.get("awaiting_user_approval", False))
    locked = bool(updated.get("design_sheet_locked", False)) if design_sheet_locked is None else bool(design_sheet_locked)
    if awaiting and approved_by_user is not True:
        locked = False
    updated["design_sheet_locked"] = locked

    target_idx = FIVE_STAGE_PIPELINE_ORDER.index(target_stage)
    stage3_idx = FIVE_STAGE_PIPELINE_ORDER.index("3_Living_Design_Sheet_and_Look_Dev")

    if target_idx > stage3_idx and not locked:
        reason = (
            "Bespoke Design Sheet is still awaiting explicit user approval (`approved_by_user=True`)."
            if awaiting
            else "3_Living_Design_Sheet_and_Look_Dev is not locked with design_sheet.json and 4 Style Frames."
        )
        msg = (
            f"Stage-3 Gate Violation (MUST_COMPLETE_BEFORE_TIMELINE_EDIT): "
            f"Cannot enter 4_Post_Production or 5_Forensic_QC_and_Final_Delivery: {reason}"
        )
        if strict:
            raise ValueError(msg)
        updated["passed_gate"] = False
        updated["gate_blocked"] = True
        updated["status"] = "BLOCKED_BY_STAGE_3_GATE"
        updated["error"] = msg
        return updated

    for idx, st in enumerate(updated.get("production_pipeline") or []):
        if idx < target_idx:
            st["status"] = "completed"
        elif idx == target_idx:
            st["status"] = "completed" if (target_stage == "3_Living_Design_Sheet_and_Look_Dev" and locked) else "in_progress"
        else:
            st["status"] = "pending"

    updated["current_stage"] = target_stage
    updated["passed_gate"] = True
    updated["gate_blocked"] = False
    updated["status"] = "STAGE_ADVANCED"
    return updated


# ---------------------------------------------------------------------------
# 7. Fast Pure-Stdlib 4-Style-Frame PNG Renderer & Interactive HTML Lookbook
# ---------------------------------------------------------------------------
def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def _write_rgb_png(out_png: Path, width: int, height: int, rgb_buf: bytearray) -> Path:
    row_stride = width * 3
    raw = bytearray(height * (row_stride + 1))
    dst_pos = 0
    src_pos = 0
    for _ in range(height):
        raw[dst_pos] = 0
        raw[dst_pos + 1 : dst_pos + 1 + row_stride] = rgb_buf[src_pos : src_pos + row_stride]
        dst_pos += row_stride + 1
        src_pos += row_stride
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_png.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw), level=4))
        + _png_chunk(b"IEND", b"")
    )
    return out_png


def _fill_rect_blend(
    buf: bytearray,
    img_w: int,
    img_h: int,
    x0: int,
    y0: int,
    w: int,
    h: int,
    rgb: Tuple[int, int, int],
    alpha: float = 1.0,
) -> None:
    cx0 = max(0, min(img_w, int(x0)))
    cy0 = max(0, min(img_h, int(y0)))
    cx1 = max(cx0, min(img_w, int(x0 + w)))
    cy1 = max(cy0, min(img_h, int(y0 + h)))
    span = cx1 - cx0
    if span <= 0 or cy1 <= cy0:
        return
    r, g, b = rgb
    if alpha >= 0.999:
        row_bytes = bytes((r, g, b)) * span
        for y in range(cy0, cy1):
            off = (y * img_w + cx0) * 3
            buf[off : off + span * 3] = row_bytes
        return
    inv = 1.0 - alpha
    ar = r * alpha
    ag = g * alpha
    ab = b * alpha
    for y in range(cy0, cy1):
        base = (y * img_w + cx0) * 3
        for idx in range(span):
            p = base + idx * 3
            buf[p] = int(buf[p] * inv + ar)
            buf[p + 1] = int(buf[p + 1] * inv + ag)
            buf[p + 2] = int(buf[p + 2] * inv + ab)


def _draw_rect_outline(
    buf: bytearray,
    img_w: int,
    img_h: int,
    x0: int,
    y0: int,
    w: int,
    h: int,
    rgb: Tuple[int, int, int],
    thickness: int = 3,
    alpha: float = 0.85,
) -> None:
    t = max(1, thickness)
    _fill_rect_blend(buf, img_w, img_h, x0, y0, w, t, rgb, alpha)
    _fill_rect_blend(buf, img_w, img_h, x0, y0 + h - t, w, t, rgb, alpha)
    _fill_rect_blend(buf, img_w, img_h, x0, y0, t, h, rgb, alpha)
    _fill_rect_blend(buf, img_w, img_h, x0 + w - t, y0, t, h, rgb, alpha)


def _extract_sample_frame_rgb(media_path: Path, width: int, height: int) -> Optional[bytearray]:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin or not media_path.is_file():
        return None
    try:
        vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},format=rgb24"
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-v",
                "error",
                "-ss",
                "0.3",
                "-i",
                str(media_path),
                "-frames:v",
                "1",
                "-vf",
                vf,
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "pipe:1",
            ],
            capture_output=True,
            timeout=20,
            check=False,
        )
        expected = width * height * 3
        if proc.returncode == 0 and len(proc.stdout) >= expected:
            return bytearray(proc.stdout[:expected])
    except (OSError, subprocess.SubprocessError):
        return None
    return None


def _make_studio_backdrop_rgb(width: int, height: int, primary_rgb: Tuple[int, int, int], secondary_rgb: Tuple[int, int, int]) -> bytearray:
    buf = bytearray(width * height * 3)
    pr, pg, pb = primary_rgb
    sr, sg, sb = secondary_rgb
    for y in range(height):
        t = y / max(1.0, float(height - 1))
        r = max(0, min(255, int(pr * (1.0 - 0.35 * t) + sr * (0.35 * t))))
        g = max(0, min(255, int(pg * (1.0 - 0.35 * t) + sg * (0.35 * t))))
        b = max(0, min(255, int(pb * (1.0 - 0.35 * t) + sb * (0.35 * t))))
        row = bytes((r, g, b)) * width
        off = y * width * 3
        buf[off : off + width * 3] = row
    return buf


def render_4_style_frames_and_board(
    design_sheet: Dict[str, Any],
    out_dir: Union[str, Path],
    *,
    sample_media_paths: Optional[Sequence[Union[str, Path]]] = None,
    show_safe_zones: bool = True,
) -> Dict[str, Any]:
    """Render 4 high-res PNG Style Frames (01..04) and an interactive RTL HTML Design Sheet board."""
    out_p = Path(out_dir).expanduser().resolve()
    frames_dir = out_p / "style_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    aspect = str((design_sheet.get("technical_specs") or {}).get("aspect_ratio") or "9:16")
    full_w, full_h = FORMAT_DIMENSIONS.get(aspect, (1080, 1920))
    # Use crisp preview resolution matching exact aspect ratio (fast in CI & crisp in lookbook)
    w, h = (full_w // 2, full_h // 2)
    scale = 0.5

    safe = design_sheet.get("safe_zones_px") or PLATFORM_SAFE_ZONES_PX.get(aspect, PLATFORM_SAFE_ZONES_PX["9:16"])
    top_m = int(round(float(safe.get("top_clearance", 240)) * scale))
    bot_m = int(round(float(safe.get("bottom_clearance", 420)) * scale))
    right_m = int(round(float(safe.get("right_clearance", 150)) * scale))
    left_m = int(round(float(safe.get("left_clearance", 90)) * scale))
    safe_x = left_m
    safe_y = top_m
    safe_w = max(80, w - left_m - right_m)
    safe_h = max(80, h - top_m - bot_m)

    colors = design_sheet.get("color_architecture") or {}
    primary_rgb = _parse_hex_rgb(str(colors.get("primary_60_bg") or "#0B0F19"))
    secondary_rgb = _parse_hex_rgb(str(colors.get("secondary_30_surface") or "#1E293B"))
    support_rgb = _parse_hex_rgb(str(colors.get("secondary_support_accent") or "#38BDF8"))
    accent_rgb = _parse_hex_rgb(str(colors.get("accent_10_focal") or "#EAB308"))
    text_rgb = _parse_hex_rgb(str(colors.get("primary_text") or "#FFFFFF"))

    media_list = [Path(p).expanduser() for p in (sample_media_paths or []) if Path(p).expanduser().is_file()]
    rendered_frames: List[Dict[str, Any]] = []

    for idx, sf in enumerate(MANDATORY_STYLE_FRAMES):
        buf: Optional[bytearray] = None
        src_used = "procedural_60_30_10_studio_plate"
        if media_list:
            cand = media_list[idx % len(media_list)]
            buf = _extract_sample_frame_rgb(cand, w, h)
            if buf is not None:
                src_used = str(cand)
        if buf is None:
            buf = _make_studio_backdrop_rgb(w, h, primary_rgb, secondary_rgb)

        # Apply layout-specific Stage-3 visual blueprint per Style Frame
        if idx == 0:
            # 01 Hook / Title Frame: upper-center focal title block + 10% accent underline
            _fill_rect_blend(buf, w, h, 0, 0, w, h, primary_rgb, 0.30)
            card_h = int(safe_h * 0.24)
            card_y = safe_y + int(safe_h * 0.24)
            _fill_rect_blend(buf, w, h, safe_x + 12, card_y, safe_w - 24, card_h, primary_rgb, 0.80)
            _fill_rect_blend(buf, w, h, safe_x + 36, card_y + int(card_h * 0.28), int((safe_w - 72) * 0.78), 16, text_rgb, 0.95)
            _fill_rect_blend(buf, w, h, safe_x + 36, card_y + int(card_h * 0.58), int((safe_w - 72) * 0.45), 14, accent_rgb, 0.98)
            _draw_rect_outline(buf, w, h, safe_x + 12, card_y, safe_w - 24, card_h, accent_rgb, thickness=2, alpha=0.90)
        elif idx == 1:
            # 02 Typography & Lower-Third Frame: face-safe clear center + lower-pocket caption + editorial lower-third
            lt_y = safe_y + int(safe_h * 0.68)
            lt_h = int(safe_h * 0.13)
            _fill_rect_blend(buf, w, h, safe_x + 10, lt_y, safe_w - 20, lt_h, secondary_rgb, 0.86)
            _fill_rect_blend(buf, w, h, safe_x + safe_w - 18, lt_y, 8, lt_h, accent_rgb, 1.0)
            _fill_rect_blend(buf, w, h, safe_x + 28, lt_y + int(lt_h * 0.28), int((safe_w - 66) * 0.72), 12, text_rgb, 0.96)
            _fill_rect_blend(buf, w, h, safe_x + 28, lt_y + int(lt_h * 0.62), int((safe_w - 66) * 0.48), 9, support_rgb, 0.92)
            # Active-word highlight bar in lower pocket
            cap_y = safe_y + int(safe_h * 0.85)
            _fill_rect_blend(buf, w, h, safe_x + int(safe_w * 0.15), cap_y, int(safe_w * 0.42), 20, text_rgb, 0.95)
            _fill_rect_blend(buf, w, h, safe_x + int(safe_w * 0.60), cap_y - 2, int(safe_w * 0.25), 24, accent_rgb, 0.98)
        elif idx == 2:
            # 03 Split-Screen / Visual Explanation Stage: top presenter zone + bottom 60-30-10 visual stage
            split_y = safe_y + int(safe_h * 0.46)
            stage_h = int(safe_h * 0.50)
            _fill_rect_blend(buf, w, h, safe_x, split_y, safe_w, stage_h, primary_rgb, 0.88)
            _fill_rect_blend(buf, w, h, safe_x, split_y, safe_w, 4, support_rgb, 0.95)
            # 3 structured metric bars illustrating 60-30-10 data visual
            bar_w = max(24, int((safe_w - 80) / 3))
            for b_i, (bar_frac, b_col) in enumerate(((0.42, secondary_rgb), (0.66, support_rgb), (0.86, accent_rgb))):
                bx = safe_x + 20 + b_i * (bar_w + 20)
                bh = int((stage_h - 56) * bar_frac)
                by = split_y + stage_h - 24 - bh
                _fill_rect_blend(buf, w, h, bx, by, bar_w, bh, b_col, 0.95)
        else:
            # 04 Payoff & CTA End-Card Frame: dark full scrim + logo plate + 10% accent CTA button
            _fill_rect_blend(buf, w, h, 0, 0, w, h, primary_rgb, 0.82)
            logo_w = int(safe_w * 0.36)
            logo_h = int(safe_h * 0.16)
            logo_x = safe_x + (safe_w - logo_w) // 2
            logo_y = safe_y + int(safe_h * 0.22)
            _fill_rect_blend(buf, w, h, logo_x, logo_y, logo_w, logo_h, secondary_rgb, 0.95)
            _draw_rect_outline(buf, w, h, logo_x, logo_y, logo_w, logo_h, support_rgb, thickness=2, alpha=0.90)
            cta_w = int(safe_w * 0.62)
            cta_h = int(safe_h * 0.11)
            cta_x = safe_x + (safe_w - cta_w) // 2
            cta_y = safe_y + int(safe_h * 0.58)
            _fill_rect_blend(buf, w, h, cta_x, cta_y, cta_w, cta_h, accent_rgb, 0.98)
            _fill_rect_blend(buf, w, h, cta_x + 30, cta_y + cta_h // 2 - 6, cta_w - 60, 12, primary_rgb, 0.95)

        if show_safe_zones:
            _draw_rect_outline(buf, w, h, safe_x, safe_y, safe_w, safe_h, support_rgb, thickness=2, alpha=0.60)

        png_path = frames_dir / sf["filename"]
        _write_rgb_png(png_path, w, h, buf)
        rendered_frames.append(
            {
                "id": sf["id"],
                "role": sf["role"],
                "purpose_ar": sf["purpose_ar"],
                "path": str(png_path),
                "width": w,
                "height": h,
                "source_plate": src_used,
            }
        )

    # Render interactive self-contained RTL HTML Design Sheet Board
    meta = design_sheet.get("project_meta") or {}
    typo = design_sheet.get("arabic_typography") or {}
    audio = design_sheet.get("audio_engineering") or {}
    trinity = design_sheet.get("creative_trinity_orchestration") or {}
    sonic = trinity.get("sonic_identity_engine") or {}
    stems = sonic.get("stem_split_mixing_dbfs") or {}
    motion = design_sheet.get("motion_and_pacing") or {}

    frame_cards_html = "\n".join(
        f"""        <div class="frame-card">
          <img src="style_frames/{html.escape(Path(rf['path']).name)}" alt="{html.escape(rf['role'])}" />
          <div class="frame-meta">
            <strong>{html.escape(rf['role'])}</strong>
            <span>{html.escape(rf['purpose_ar'])}</span>
          </div>
        </div>"""
        for rf in rendered_frames
    )

    board_html = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Video Design Sheet — {html.escape(str(meta.get('project_name') or 'CineFlow'))}</title>
  <style>
    :root {{
      --primary: {html.escape(str(colors.get('primary_60_bg') or '#0B0F19'))};
      --secondary: {html.escape(str(colors.get('secondary_30_surface') or '#1E293B'))};
      --support: {html.escape(str(colors.get('secondary_support_accent') or '#38BDF8'))};
      --accent: {html.escape(str(colors.get('accent_10_focal') or '#EAB308'))};
      --text: {html.escape(str(colors.get('primary_text') or '#FFFFFF'))};
    }}
    body {{ margin: 0; font-family: '{html.escape(str(typo.get('headline_font') or 'IBM Plex Sans Arabic'))}', system-ui, sans-serif; background: var(--primary); color: var(--text); padding: 28px; line-height: 1.5; }}
    .wrap {{ max-width: 1220px; margin: 0 auto; }}
    .hero {{ background: var(--secondary); border: 1px solid rgba(255,255,255,0.12); border-radius: 18px; padding: 24px 28px; margin-bottom: 24px; }}
    .badge {{ display: inline-block; background: var(--accent); color: #0B0F19; font-weight: 800; padding: 4px 12px; border-radius: 999px; font-size: 13px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-bottom: 24px; }}
    .card {{ background: var(--secondary); border-radius: 14px; padding: 18px; border: 1px solid rgba(255,255,255,0.10); }}
    .swatches {{ display: flex; gap: 12px; margin-top: 10px; flex-wrap: wrap; }}
    .swatch {{ flex: 1; min-width: 90px; border-radius: 10px; padding: 12px; border: 1px solid rgba(255,255,255,0.18); font-size: 12px; }}
    .frames-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 18px; }}
    .frame-card {{ background: var(--secondary); border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.12); }}
    .frame-card img {{ width: 100%; display: block; background: #000; }}
    .frame-meta {{ padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; font-size: 13px; }}
    code {{ background: rgba(0,0,0,0.35); padding: 2px 6px; border-radius: 6px; color: var(--support); direction: ltr; display: inline-block; }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <span class="badge">CineFlow AI Studio v{html.escape(ENGINE_VERSION)} — Stage 3 Living Design Sheet</span>
      <h1>{html.escape(str(meta.get('project_name') or 'Living Video Design Sheet'))}</h1>
      <p>النمط: <code>{html.escape(str(meta.get('archetype') or 'formal_editorial'))}</code> | النبرة: {html.escape(str(meta.get('visual_mood') or ''))} | الأبعاد: <code>{html.escape(aspect)}</code></p>
    </section>
    <section class="grid-3">
      <div class="card">
        <h3>لوحة الألوان 60-30-10 وتباين WCAG AAA</h3>
        <div class="swatches">
          <div class="swatch" style="background: var(--primary);">60% Primary<br/><code>{html.escape(str(colors.get('primary_60_bg')))}</code></div>
          <div class="swatch" style="background: var(--secondary);">30% Surface<br/><code>{html.escape(str(colors.get('secondary_30_surface')))}</code></div>
          <div class="swatch" style="background: var(--accent); color: #0B0F19;">10% Accent<br/><code>{html.escape(str(colors.get('accent_10_focal')))}</code></div>
        </div>
        <p>نسبة التباين المقاسة: <code>{colors.get('contrast_ratio_primary', 7.0)}:1</code> (الحد الأدنى <code>&gt;= 7.0:1</code>)</p>
      </div>
      <div class="card">
        <h3>التايبوجرافي والهوامش الآمنة</h3>
        <p>العنوان: <code>{html.escape(str(typo.get('headline_font')))}</code> ({typo.get('headline_weight')}) | المتن: <code>{html.escape(str(typo.get('body_font') or typo.get('body_caption_font')))}</code></p>
        <p>الهوامش الآمنة (px): Top <code>{safe.get('top_clearance')}</code> | Bottom <code>{safe.get('bottom_clearance')}</code> | Right <code>{safe.get('right_clearance')}</code> | Left <code>{safe.get('left_clearance')}</code></p>
        <p>منحنى الحركة: <code>{html.escape(str(motion.get('easing_primary')))}</code></p>
      </div>
      <div class="card">
        <h3>الهندسة الصوتية وفصل طبقات Lyria 4</h3>
        <p>الهدف: <code>{audio.get('target_integrated_loudness_lufs', -14.0)} LUFS</code> | السقف: <code>{audio.get('max_true_peak_dbtp', -1.0)} dBTP</code></p>
        <p>Drums <code>{stems.get('drums_stem_during_speech', -20)} dB</code> | Bass <code>{stems.get('bass_stem_during_speech', -21)} dB</code> | Keys <code>{stems.get('keys_synths_stem_during_speech', -28)} dB</code> | Vocals <code>{stems.get('vocals_stem_during_speech', 'MUTED')}</code></p>
      </div>
    </section>
    <section>
      <h2>الإطارات المرجعية الأربعة الحية (4 Mandatory Style Frames)</h2>
      <div class="frames-grid">
{frame_cards_html}
      </div>
    </section>
  </div>
</body>
</html>
"""
    board_path = out_p / "design_sheet_board.html"
    board_path.write_text(board_html, encoding="utf-8")

    return {
        "board_html": str(board_path),
        "style_frames_dir": str(frames_dir),
        "frame_count": len(rendered_frames),
        "frames": rendered_frames,
    }


# ---------------------------------------------------------------------------
# 8. Step 6: Pre-Export 10-Point Forensic QC Gate
# ---------------------------------------------------------------------------
def audit_design_sheet_10_point_qc(
    design_sheet: Dict[str, Any],
    *,
    style_frames_dir: Optional[Union[str, Path]] = None,
    measured_lufs: Optional[float] = None,
    measured_dbtp: Optional[float] = None,
    broadcast_mode: bool = False,
) -> Dict[str, Any]:
    """Run all 10 mandatory Pre-Export Forensic Quality Control checks on a Living Design Sheet."""
    typo = design_sheet.get("arabic_typography") or {}
    safe = design_sheet.get("safe_zones_px") or {}
    colors = design_sheet.get("color_architecture") or {}
    grading = colors.get("color_grading") or {}
    motion = design_sheet.get("motion_and_pacing") or {}
    calm = motion.get("visual_calm_limits") or {}
    audio = design_sheet.get("audio_engineering") or {}
    sfx_rules = audio.get("sfx_rules") or {}
    duck = audio.get("sidechain_ducking") or {}
    trinity = design_sheet.get("creative_trinity_orchestration") or {}
    stems = ((trinity.get("sonic_identity_engine") or {}).get("stem_split_mixing_dbfs") or {})
    tech = design_sheet.get("technical_specs") or {}

    aspect = str(tech.get("aspect_ratio") or "9:16")
    req_safe = PLATFORM_SAFE_ZONES_PX.get(aspect, PLATFORM_SAFE_ZONES_PX["9:16"])

    contrast_measured = compute_wcag_contrast_ratio(
        str(colors.get("primary_text") or "#FFFFFF"),
        str(colors.get("primary_60_bg") or "#0B0F19"),
    )

    target_lufs = -23.0 if broadcast_mode else float(audio.get("target_integrated_loudness_lufs", -14.0))
    eff_lufs = float(measured_lufs) if measured_lufs is not None else target_lufs
    eff_dbtp = float(measured_dbtp) if measured_dbtp is not None else float(audio.get("max_true_peak_dbtp", -1.0))
    lufs_tol = 1.5 if not broadcast_mode else 1.0

    frames_ok = len(design_sheet.get("style_frames_required") or []) >= 4
    if style_frames_dir:
        sf_dir = Path(style_frames_dir)
        pngs = [sf_dir / sf["filename"] for sf in MANDATORY_STYLE_FRAMES]
        frames_ok = frames_ok and all(p.is_file() and p.stat().st_size > 128 for p in pngs)

    checks: List[Dict[str, Any]] = [
        {
            "id": 1,
            "name": "arabic_connected_script_and_word_unit_animation",
            "passed": str(typo.get("animation_unit", "")) == "word_or_phrase_only_never_character"
            and float(typo.get("line_height", 0.0)) >= 1.35,
            "detail": f"animation_unit={typo.get('animation_unit')}, line_height={typo.get('line_height')}",
        },
        {
            "id": 2,
            "name": "unified_arabic_headline_block_no_scattered_boxes",
            "passed": bool(str(typo.get("headline_block_rule", "")).strip())
            and "never split" in str(typo.get("headline_block_rule", "")).lower(),
            "detail": str(typo.get("headline_block_rule", "")),
        },
        {
            "id": 3,
            "name": "face_and_eye_protection_no_center_occlusion",
            "passed": bool(safe.get("protect_face_bounding_box", False)),
            "detail": f"protect_face_bounding_box={safe.get('protect_face_bounding_box')}",
        },
        {
            "id": 4,
            "name": "platform_pixel_safe_zones_and_4_style_frames",
            "passed": int(safe.get("top_clearance", 0)) >= int(req_safe["top_clearance"])
            and int(safe.get("bottom_clearance", 0)) >= int(req_safe["bottom_clearance"])
            and int(safe.get("right_clearance", 0)) >= int(req_safe["right_clearance"])
            and int(safe.get("left_clearance", 0)) >= int(req_safe["left_clearance"])
            and frames_ok,
            "detail": f"aspect={aspect}, clearances=({safe.get('top_clearance')},{safe.get('bottom_clearance')},{safe.get('right_clearance')},{safe.get('left_clearance')}), style_frames_ok={frames_ok}",
        },
        {
            "id": 5,
            "name": "wcag_aaa_contrast_floor_7_to_1",
            "passed": contrast_measured >= 7.0 and float(colors.get("min_contrast_ratio", 0.0)) >= 7.0,
            "detail": f"measured_contrast={contrast_measured}:1 (min 7.0:1)",
        },
        {
            "id": 6,
            "name": "word_timestamp_and_bpm_beat_sync_anchor",
            "passed": str(calm.get("sync_method", "")) == "word_timestamp_anchor"
            and bool(motion.get("beat_locked_broll_cuts", False)),
            "detail": f"sync_method={calm.get('sync_method')}, beat_locked_broll={motion.get('beat_locked_broll_cuts')}",
        },
        {
            "id": 7,
            "name": "visual_calm_bounds_and_non_linear_bezier",
            "passed": float(calm.get("no_graphic_before_sec", 0.0)) >= 1.5
            and float(calm.get("min_speaker_rest_between_graphics_sec", 0.0)) >= 2.0
            and float(calm.get("max_graphic_time_share_ratio", 1.0)) <= 0.70
            and "cubic-bezier" in str(motion.get("easing_primary", "")).lower(),
            "detail": f"no_graphic_before={calm.get('no_graphic_before_sec')}s, rest={calm.get('min_speaker_rest_between_graphics_sec')}s, max_share={calm.get('max_graphic_time_share_ratio')}",
        },
        {
            "id": 8,
            "name": "cst_rec709_and_skin_tone_vectorscope_lock",
            "passed": str(tech.get("delivery_color_space", "")) == "Rec.709"
            and bool(grading.get("skin_tone_vectorscope_lock", False)),
            "detail": f"delivery_color_space={tech.get('delivery_color_space')}, skin_tone_lock={grading.get('skin_tone_vectorscope_lock')}",
        },
        {
            "id": 9,
            "name": "stem_aware_spectral_ducking_and_motivated_sfx",
            "passed": bool(duck.get("enabled", False))
            and bool(duck.get("stem_aware_spectral_priority", False))
            and str(stems.get("vocals_stem_during_speech", "")).upper() == "MUTED"
            and float(stems.get("keys_synths_stem_during_speech", 0)) <= -24.0
            and bool(sfx_rules.get("require_on_screen_visual_cause", False))
            and int(sfx_rules.get("peak_offset_frames_after_visual", 0)) >= 1,
            "detail": f"vocals={stems.get('vocals_stem_during_speech')}, keys={stems.get('keys_synths_stem_during_speech')}dB, sfx_offset=+{sfx_rules.get('peak_offset_frames_after_visual')}f",
        },
        {
            "id": 10,
            "name": "itu_bs1770_lufs_and_true_peak_ceiling",
            "passed": abs(eff_lufs - target_lufs) <= lufs_tol and eff_dbtp <= -1.0,
            "detail": f"lufs={eff_lufs} (target {target_lufs} +/- {lufs_tol}), true_peak={eff_dbtp} dBTP (<= -1.0)",
        },
    ]

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed_count == len(checks),
        "passed_count": passed_count,
        "total_checks": len(checks),
        "score_10": round((passed_count / float(len(checks))) * 10.0, 1),
        "failed_checks": [c["name"] for c in checks if not c["passed"]],
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# 9. Master Living Video Design Sheet Compiler (7-Step Autonomous Engine)
# ---------------------------------------------------------------------------
def _build_creative_trinity_handoff(
    project_name: str,
    arch_cfg: Dict[str, Any],
    aspect: str,
    palette: Dict[str, Any],
    brief: str,
) -> Dict[str, Any]:
    """Compile actionable Creative Trinity execution bundle (AI Studio + Flow + Flow Music Lyria 4)."""
    bpm = int(arch_cfg["bpm"])
    style_frame_prompts = [
        {
            "frame_id": sf["id"],
            "filename": sf["filename"],
            "tool": "Google Flow — Nano Banana 3 (2K, 0 video credits)",
            "aspect_ratio": aspect,
            "prompt": (
                f"Zero-text clean visual style frame for {sf['role']} ({project_name}). "
                f"Mood: {arch_cfg['visual_mood']}. "
                f"Dominant 60% surface tone {palette['primary_60_bg']}, 30% supporting {palette['secondary_30_surface']}, "
                f"10% focal light accent {palette['accent_10_focal']}. "
                f"Reserve clean negative space inside safe zone for Arabic typography overlay. Natural skin tones."
            ),
        }
        for sf in MANDATORY_STYLE_FRAMES
    ]

    return {
        "google_ai_studio": {
            "url": "https://aistudio.google.com/welcome",
            "role": "Brain, JSON Architect, GATE 1B Feasibility & Forensic QA",
            "actions": [
                "Lock design_sheet.json (60-30-10 HEX, WCAG >= 7:1, pixel safe zones, Cubic-Bezier motion)",
                "Run GATE 1B Shot Feasibility (<= 2.0 spoken words/sec, <= 2 physical actions/shot) & Arabic G2P Lock",
                "Generate 48kHz reference TTS & execute Stage-5 Pre-Export 10-Point Forensic QA",
            ],
            "brief_context": brief[:240],
        },
        "google_flow": {
            "url": "https://flow.google.com/",
            "role": "Live Nano Banana 3 2K 4 Style Frames & Consistency Anchors",
            "style_frame_generator": "Nano_Banana_3_2K_Flagship",
            "golden_separation_law": {
                "speaking_and_character_shots": "Video -> Ingredients (@Character with bound Voice Profile, <= 8% scale drift)",
                "locked_geometry_and_silent_inserts": "Video -> Frames (Start -> End keyframe continuity, Match Cuts, silent foley)",
            },
            "style_frame_prompts": style_frame_prompts,
        },
        "google_flow_music": {
            "url": "https://www.flowmusic.app/s",
            "model": "lyria-4",
            "sample_rate_hz": 48000,
            "upfront_song_plan": {
                "genre_and_feel": arch_cfg["music_feel"],
                "bpm": bpm,
                "time_signature": "4/4",
                "cta_brand_sting_inpaint_last_sec": 3.5,
            },
            "stem_split_mixing_dbfs": {
                "drums_stem_during_speech": -20,
                "bass_stem_during_speech": -21,
                "keys_synths_stem_during_speech": -28,
                "vocals_stem_during_speech": "MUTED",
                "full_stems_during_broll_transitions": -14,
            },
            "lyria_prompt": (
                f"Instrumental only, no vocals. {arch_cfg['music_feel']}. "
                f"Locked {bpm} BPM 4/4 grid matching video cut cadence, clean midrange pocket (1-4 kHz) for voiceover, "
                f"and decisive 3.5-second closing brand sting for end-card CTA."
            ),
        },
    }


def compile_living_video_design_sheet(
    *,
    project_name: str = "Living_Video_Design_Sheet_v3",
    input_dir: Optional[Union[str, Path]] = None,
    inputs: Optional[Sequence[Union[str, Path]]] = None,
    brief: str = "",
    script_text: str = "",
    target_format: str = "9:16",
    archetype: str = "auto",
    fps: int = 30,
    duration_s: float = 30.0,
    broadcast_tv: bool = False,
    primary_hex: Optional[str] = None,
    secondary_hex: Optional[str] = None,
    accent_hex: Optional[str] = None,
    headline_font: Optional[str] = None,
    body_font: Optional[str] = None,
    out_dir: Optional[Union[str, Path]] = None,
    render_style_frames: bool = True,
    reference_style_dna: Optional[Dict[str, Any]] = None,
    art_style_id: str = "auto",
    editor_taste_profile: Optional[Dict[str, Any]] = None,
    custom_sheet_spec: Optional[Dict[str, Any]] = None,
    require_user_approval: bool = False,
    approved_by_user: bool = False,
    style_id: Optional[str] = None,
    secondary_style_id: Optional[str] = None,
    editing_style_id: Optional[str] = None,
    genre: str = "cultural_event_coverage",
) -> Dict[str, Any]:
    """Execute Stage-3 Design Sheet compilation supporting Case A (Attached Custom Sheet Supremacy) & Case B (Bespoke AI Sheet + User Approval Gate)."""
    has_custom_sheet = isinstance(custom_sheet_spec, dict) and len(custom_sheet_spec) > 0
    cs: Dict[str, Any] = dict(custom_sheet_spec) if has_custom_sheet else {}
    if has_custom_sheet:
        sheet_source_mode = "attached_custom_sheet"
        awaiting_approval = False
        user_approved = True
    elif require_user_approval and not approved_by_user:
        sheet_source_mode = "ai_bespoke_pending_approval"
        awaiting_approval = True
        user_approved = False
    elif require_user_approval and approved_by_user:
        sheet_source_mode = "ai_bespoke_approved"
        awaiting_approval = False
        user_approved = True
    else:
        sheet_source_mode = "ai_bespoke_autonomous_legacy"
        awaiting_approval = False
        user_approved = bool(approved_by_user)

    fmt_raw = str(cs.get("aspect_ratio") or target_format)
    fmt = fmt_raw if fmt_raw in FORMAT_DIMENSIONS else "9:16"
    media_probe = probe_raw_media_for_design_sheet(input_dir=input_dir, inputs=inputs)

    resolved_arch = infer_archetype_from_context(brief=brief, script_text=script_text, profile_hint=archetype)
    arch_cfg = dict(ARCHETYPE_INFERENCE_MATRIX[resolved_arch])

    style_4d_result: Optional[Dict[str, Any]] = None
    explicit_style_active = False
    if not has_custom_sheet:
        try:
            from visual_styles_27_director import route_visual_and_editing_style

            style_4d_result = route_visual_and_editing_style(
                brief or script_text,
                style_id=style_id or "auto",
                secondary_style_id=secondary_style_id,
                editing_style_id=editing_style_id or "auto",
                genre=genre,
                sheet_mode="bespoke_ai_sheet_case_b",
            )
            if (
                style_id
                and str(style_id).strip().lower() != "auto"
                and style_4d_result.get("valid")
                and isinstance(style_4d_result.get("resolved_4d_blueprint"), dict)
            ):
                explicit_style_active = True
                bp4d = style_4d_result["resolved_4d_blueprint"]
                mat = bp4d["dimension_1_graphic_materiality"]
                pal4d = mat["palette_60_30_10"]
                typo4d = bp4d["dimension_3_typography_vault"]
                aud4d = bp4d["dimension_4_audio_and_sfx"]
                arch_cfg["primary_60_bg"] = pal4d["primary_60"]
                arch_cfg["secondary_30_surface"] = pal4d["secondary_30"]
                arch_cfg["accent_10_focal"] = pal4d["accent_10"]
                arch_cfg["primary_text"] = pal4d["primary_text"]
                arch_cfg["headline_font"] = typo4d["arabic_headline"]
                arch_cfg["body_font"] = typo4d["arabic_body"]
                arch_cfg["container_type"] = mat["container_archetype"]
                arch_cfg["border_radius_px"] = int(mat["border_radius_px"])
                arch_cfg["visual_mood"] = (
                    f"{bp4d['visual_style']['name_en']} ({bp4d['visual_style']['name_ar']}) "
                    f"x {bp4d['video_editing_engine']['name_en']}"
                )
                bpm_rng = aud4d.get("bpm_range") or [108, 124]
                arch_cfg["bpm"] = int(round((bpm_rng[0] + bpm_rng[1]) / 2.0))
                arch_cfg["bpm_range"] = list(bpm_rng)
                arch_cfg["music_feel"] = str(aud4d.get("lyria4_genre") or arch_cfg["music_feel"])
        except ImportError:
            style_4d_result = None

    cs_colors = cs.get("colors") if isinstance(cs.get("colors"), dict) else {}
    p_hex_in = str(cs_colors.get("primary_60_bg") or primary_hex or arch_cfg["primary_60_bg"])
    s_hex_in = str(cs_colors.get("secondary_30_surface") or secondary_hex or arch_cfg["secondary_30_surface"])
    a_hex_in = str(cs_colors.get("accent_10_focal") or accent_hex or arch_cfg["accent_10_focal"])
    t_hex_in = str(cs_colors.get("primary_text") or arch_cfg["primary_text"])

    if has_custom_sheet and cs_colors:
        # Case A Supremacy: preserve exact client-attached hex codes verbatim (zero default-theme override!)
        r_prim = compute_wcag_contrast_ratio(t_hex_in, p_hex_in)
        r_sec = compute_wcag_contrast_ratio(t_hex_in, s_hex_in)
        palette = {
            "primary_60_bg": p_hex_in,
            "secondary_30_surface": s_hex_in,
            "accent_10_focal": a_hex_in,
            "primary_text": t_hex_in,
            "contrast_ratio_primary": r_prim,
            "contrast_ratio_secondary": r_sec,
            "min_contrast_ratio": 7.0,
            "wcag_aaa_passed": r_prim >= 7.0 and r_sec >= 7.0,
            "auto_adjusted": False,
            "client_exact_hexes_preserved": True,
        }
    else:
        palette = ensure_wcag_aaa_palette(
            primary_bg=p_hex_in,
            secondary_surface=s_hex_in,
            accent_focal=a_hex_in,
            primary_text=t_hex_in,
            min_ratio=7.0,
        )

    safe_zone = dict(PLATFORM_SAFE_ZONES_PX[fmt])
    eff_dur = max(6.0, float(duration_s or media_probe.get("total_video_duration_s") or 30.0))
    eff_fps = int(fps) if int(fps) in (24, 25, 30, 50, 60) else 30
    target_lufs = -23.0 if broadcast_tv else -14.0
    cs_typo = cs.get("typography") if isinstance(cs.get("typography"), dict) else {}
    hl_font = str(cs_typo.get("headline_font") or headline_font or arch_cfg["headline_font"])
    bd_font = str(cs_typo.get("body_font") or body_font or arch_cfg["body_font"])
    bpm = int(arch_cfg["bpm"])

    cs_prohibitions = [str(p).strip() for p in (cs.get("prohibitions") or []) if str(p).strip()]
    prohib_lower = {p.lower() for p in cs_prohibitions}
    forbid_blur = any(tok in prohib_lower for tok in ("no_blur", "zero_blur", "no_backdrop_blur"))
    forbid_dimming = any(tok in prohib_lower for tok in ("no_video_dimming", "zero_video_dimming"))
    forbid_shadow = any(tok in prohib_lower for tok in ("no_soft_shadow", "no_drop_shadow", "zero_drop_shadow"))
    forbid_glow = any(tok in prohib_lower for tok in ("no_glow", "zero_glow"))
    forbid_3d = any(tok in prohib_lower for tok in ("no_3d_tilt", "no_3d", "flat_2d_only"))

    trinity_handoff = _build_creative_trinity_handoff(
        project_name=project_name,
        arch_cfg=arch_cfg,
        aspect=fmt,
        palette=palette,
        brief=brief or script_text,
    )
    choreography = plan_action_visual_choreography(script_text or brief, eff_dur, bpm=bpm)
    doubt_ledger = extract_spelling_doubt_ledger(script_text or brief, auto_asr_used=bool(media_probe["video_clip_count"]))

    w, h = FORMAT_DIMENSIONS[fmt]
    headline_px = int(cs_typo.get("headline_size_px") or (76 if fmt == "9:16" else (84 if fmt == "16:9" else 70)))
    body_px = int(cs_typo.get("body_size_px") or (56 if fmt == "9:16" else (52 if fmt == "16:9" else 50)))

    container_style_obj: Dict[str, Any] = {
        "type": str(cs.get("container_type") or ("flat_two_layer_custom_sheet" if has_custom_sheet else arch_cfg["container_type"])),
        "background_rgba": str(cs.get("container_rgba") or arch_cfg["container_rgba"]),
        "backdrop_blur_px": 0 if (forbid_blur or has_custom_sheet) else arch_cfg["backdrop_blur_px"],
        "border_radius_px": int(cs.get("border_radius_px") or arch_cfg["border_radius_px"]),
        "active_word_highlight": str(cs.get("active_word_highlight") or ("none_static_banner_hold" if has_custom_sheet else "scale_1.08_or_accent_pill")),
        "dynamic_width_engine": DEFAULT_RENDER_ENGINEERING_GUARDRAILS["arabic_banner_layout_engine"],
    }
    merged_prohibitions = list(dict.fromkeys(list(PROHIBITED_VISUAL_ANTI_PATTERNS) + cs_prohibitions))

    design_sheet: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "project_meta": {
            "project_name": project_name,
            "design_sheet_mode": "attached_custom_sheet_supremacy" if has_custom_sheet else "living_executable_trinity",
            "sheet_source_mode": sheet_source_mode,
            "archetype": resolved_arch,
            "archetype_label_ar": arch_cfg["label_ar"],
            "visual_mood": str(cs.get("visual_mood") or arch_cfg["visual_mood"]),
            "target_platforms": list(safe_zone["target_platforms"]),
        },
        "custom_sheet_governance": {
            "sheet_source_mode": sheet_source_mode,
            "attached_sheet_overrides_defaults": has_custom_sheet,
            "default_studio_theme_bleed_blocked": has_custom_sheet,
            "approval_gate": {
                "requires_user_approval_before_stage4": bool(require_user_approval) and not has_custom_sheet,
                "awaiting_user_approval": awaiting_approval,
                "approved_by_user": user_approved,
                "bespoke_sheet_sections_required": list(BESPOKE_DESIGN_SHEET_9_SECTIONS),
            },
            "enforced_prohibitions": {
                "declared": cs_prohibitions,
                "no_blur": forbid_blur,
                "no_soft_shadow": forbid_shadow,
                "no_glow": forbid_glow,
                "no_3d_tilt": forbid_3d,
                "no_video_dimming": forbid_dimming,
            },
            "attached_sheet_contract": cs if has_custom_sheet else None,
            "render_engineering_guardrails": dict(DEFAULT_RENDER_ENGINEERING_GUARDRAILS),
        },
        "creative_trinity_orchestration": {
            "brain_and_architect": {
                "platform": "Google_AI_Studio",
                "responsibilities": [
                    "JSON_Spec_and_ShotList_Generation",
                    "Prompt_Sanitization_and_Arabic_G2P_Lock",
                    "Reference_48kHz_TTS_and_Post_Render_Forensic_QA",
                ],
            },
            "visual_look_dev": {
                "platform": "Google_Flow",
                "style_frame_generator": "Nano_Banana_3_2K_Flagship",
                "video_generation_routing": {
                    "speaking_and_character_shots": "Video_Ingredients_Mode_with_Bound_Character_Voice_Profile",
                    "exact_geometry_transitions_and_silent_inserts": "Video_Frames_Start_to_End_Mode",
                    "max_character_scale_drift_percent": 8,
                },
                "consistency_anchors": ["@PresenterAnchor", "@LocationEnvironment", "@HeroAssetClean"],
            },
            "sonic_identity_engine": {
                "platform": "Google_Flow_Music",
                "model": "Lyria_4_48kHz_Studio",
                "upfront_song_plan": trinity_handoff["google_flow_music"]["upfront_song_plan"],
                "stem_split_mixing_dbfs": trinity_handoff["google_flow_music"]["stem_split_mixing_dbfs"],
            },
        },
        "technical_specs": {
            "aspect_ratio": fmt,
            "resolution": f"{w}x{h}",
            "fps": eff_fps,
            "source_color_profile": media_probe["source_color_profile"],
            "requires_cst_to_rec709": bool(media_probe["requires_cst_to_rec709"]),
            "delivery_color_space": "Rec.709",
            "video_codec": "H.264_High_Profile",
            "archival_codec": "Apple_ProRes_422_HQ",
            "audio_codec": "AAC_LC_192kbps_48kHz",
            "target_bitrate_mbps": 18 if fmt == "9:16" else 24,
        },
        "safe_zones_px": {
            "top_clearance": safe_zone["top_clearance"],
            "bottom_clearance": safe_zone["bottom_clearance"],
            "right_clearance": safe_zone["right_clearance"],
            "left_clearance": safe_zone["left_clearance"],
            "active_safe_box_px": safe_zone["active_safe_box_px"],
            "instagram_grid_4x5_safe_y_range": safe_zone["instagram_grid_4x5_safe_y_range"],
            "caption_vertical_anchor_ratio": safe_zone["caption_vertical_anchor_ratio"],
            "protect_face_bounding_box": True,
        },
        "color_architecture": {
            "primary_60_bg": palette["primary_60_bg"],
            "secondary_30_surface": palette["secondary_30_surface"],
            "secondary_support_accent": arch_cfg["secondary_support_accent"],
            "accent_10_focal": palette["accent_10_focal"],
            "primary_text": palette["primary_text"],
            "min_contrast_ratio": 7.0,
            "contrast_ratio_primary": palette["contrast_ratio_primary"],
            "contrast_ratio_secondary": palette["contrast_ratio_secondary"],
            "wcag_aaa_passed": palette["wcag_aaa_passed"],
            "color_grading": {
                "contrast": arch_cfg["grading_contrast"],
                "temperature": arch_cfg["grading_temperature"],
                "saturation": arch_cfg["grading_saturation"],
                "skin_tone_vectorscope_lock": True,
            },
        },
        "arabic_typography": {
            "headline_font": hl_font,
            "headline_weight": arch_cfg["headline_weight"],
            "headline_size_px": headline_px,
            "headline_block_rule": "Keep multi-word phrase unified in 1-2 connected lines; never split into separate boxes",
            "body_caption_font": bd_font,
            "body_weight": arch_cfg["body_weight"],
            "body_size_px": body_px,
            "line_height": 1.4,
            "animation_unit": "word_or_phrase_only_never_character",
            "container_style": container_style_obj,
        },
        "style_frames_required": [sf["id"] for sf in MANDATORY_STYLE_FRAMES],
        "motion_and_pacing": {
            "cut_frequency_sec_range": list(arch_cfg["cut_frequency_sec_range"]),
            "beat_locked_broll_cuts": True,
            "silence_removal_policy": "trim_dead_air_preserve_natural_breath_150ms",
            "jump_cut_zoom_range": list(arch_cfg["jump_cut_zoom_range"]),
            "easing_primary": arch_cfg["easing_primary"],
            "easing_accent_pop": arch_cfg["easing_accent_pop"],
            "approved_transitions": list(arch_cfg["approved_transitions"]),
            "prohibited_effects": merged_prohibitions,
            "visual_calm_limits": {
                "no_graphic_before_sec": 1.5,
                "min_speaker_rest_between_graphics_sec": 2.0,
                "max_graphics_per_30_sec": 5,
                "max_graphic_time_share_ratio": 0.68,
                "max_concurrent_moving_elements": 2,
                "sync_method": "word_timestamp_anchor",
            },
        },
        "audio_engineering": {
            "standard": "EBU_R128_Broadcast" if broadcast_tv else "ITU_R_BS1770_5_Digital",
            "target_integrated_loudness_lufs": target_lufs,
            "max_true_peak_dbtp": -1.0,
            "levels_dbfs": {
                "voiceover_dialogue_range": [-10, -6],
                "motivated_sfx_range": [-18, -14],
                "bgm_combined_during_speech_range": [-26, -22],
                "bgm_pause_swell_dbfs": -14,
            },
            "voice_processing": {
                "high_pass_filter_hz": 80,
                "dynamic_compression": "gentle_broadcast_leveling",
            },
            "sfx_rules": {
                "require_on_screen_visual_cause": True,
                "peak_offset_frames_after_visual": 1,
                "rotate_variations_to_prevent_repetition": True,
            },
            "sidechain_ducking": {
                "enabled": True,
                "stem_aware_spectral_priority": True,
                "attack_ms": 40,
                "release_ms": 500,
            },
        },
        "compact_spec_v1": {
            "project_name": project_name,
            "specs": {"aspect_ratio": fmt, "resolution": f"{w}x{h}", "fps": eff_fps},
            "colors": {
                "background": palette["primary_60_bg"],
                "primary_text": palette["primary_text"],
                "accent_highlight": palette["accent_10_focal"],
                "grading": f"{arch_cfg['grading_contrast']}, {arch_cfg['grading_temperature']}",
            },
            "typography": {
                "arabic_headline": f"{hl_font} Bold",
                "arabic_body": f"{bd_font} Regular",
                "text_box_style": f"{arch_cfg['container_type']} (blur {arch_cfg['backdrop_blur_px']}px)",
            },
            "motion_and_pacing": {
                "cut_frequency_sec": round(sum(arch_cfg["cut_frequency_sec_range"]) / 2.0, 2),
                "easing": arch_cfg["easing_primary"],
                "transitions": list(arch_cfg["approved_transitions"][:2]),
            },
            "audio_mix_db": {"voiceover": -6, "sfx": -14, "music": -24},
        },
        "action_choreography": choreography,
        "doubt_ledger": doubt_ledger,
    }

    if not has_custom_sheet and isinstance(style_4d_result, dict):
        design_sheet["visual_and_editing_4d_style_lock"] = {
            "explicit_style_applied": explicit_style_active,
            "status": style_4d_result.get("status"),
            "valid": bool(style_4d_result.get("valid")),
            "conflicts": list(style_4d_result.get("conflicts") or []),
            "resolved_4d_blueprint": style_4d_result.get("resolved_4d_blueprint"),
            "top3_contrasting_directions": style_4d_result.get("top3_contrasting_directions") or [],
        }

    if reference_style_dna or editor_taste_profile or str(art_style_id or "auto") != "auto":
        design_sheet["v17_creative_craft_extensions"] = {
            "reference_style_dna": dict(reference_style_dna) if isinstance(reference_style_dna, dict) else None,
            "art_style_id": str(art_style_id or "auto"),
            "rtl_motion_physics_lock": {
                "enter_from_x_px": 48,
                "exit_to_x_px": -48,
                "progress_origin": "right center",
                "clip_path_template": "inset(-0.3em 0 -0.3em {pct}%)",
                "land_and_hold_enforced": True,
            },
            "editor_taste_profile_applied": bool(editor_taste_profile),
            "editor_taste_rules": (
                dict(editor_taste_profile.get("learned_rules") or {})
                if isinstance(editor_taste_profile, dict)
                else None
            ),
        }

    style_frames_res: Optional[Dict[str, Any]] = None
    artifacts_written: Dict[str, str] = {}

    if out_dir is not None:
        out_p = Path(out_dir).expanduser().resolve()
        out_p.mkdir(parents=True, exist_ok=True)
        if render_style_frames:
            style_frames_res = render_4_style_frames_and_board(
                design_sheet,
                out_p,
                sample_media_paths=media_probe.get("sample_visual_paths"),
                show_safe_zones=True,
            )
            artifacts_written["design_sheet_board_html"] = style_frames_res["board_html"]
            artifacts_written["style_frames_dir"] = style_frames_res["style_frames_dir"]

        qc_res = audit_design_sheet_10_point_qc(
            design_sheet,
            style_frames_dir=(style_frames_res["style_frames_dir"] if style_frames_res else None),
            broadcast_mode=broadcast_tv,
        )
        stage3_unlocked = bool(qc_res["passed"]) and not awaiting_approval
        pipeline_tracker = build_5stage_pipeline_tracker(
            project_name=project_name,
            current_stage="3_Living_Design_Sheet_and_Look_Dev",
            design_sheet_locked=stage3_unlocked,
            completed_stages=["1_Pre_Production", "2_Production"] + (["3_Living_Design_Sheet_and_Look_Dev"] if stage3_unlocked else []),
            sheet_source_mode=sheet_source_mode,
            awaiting_user_approval=awaiting_approval,
            approved_by_user=user_approved,
        )

        ds_path = out_p / "design_sheet.json"
        tr_path = out_p / "production_pipeline_tracker.json"
        th_path = out_p / "trinity_handoff_bundle.json"
        ds_path.write_text(json.dumps(design_sheet, ensure_ascii=False, indent=2), encoding="utf-8")
        tr_path.write_text(json.dumps(pipeline_tracker, ensure_ascii=False, indent=2), encoding="utf-8")
        th_path.write_text(json.dumps(trinity_handoff, ensure_ascii=False, indent=2), encoding="utf-8")
        artifacts_written["design_sheet_json"] = str(ds_path)
        artifacts_written["production_pipeline_tracker_json"] = str(tr_path)
        artifacts_written["trinity_handoff_bundle_json"] = str(th_path)
    else:
        qc_res = audit_design_sheet_10_point_qc(design_sheet, broadcast_mode=broadcast_tv)
        stage3_unlocked = bool(qc_res["passed"]) and not awaiting_approval
        pipeline_tracker = build_5stage_pipeline_tracker(
            project_name=project_name,
            current_stage="3_Living_Design_Sheet_and_Look_Dev",
            design_sheet_locked=stage3_unlocked,
            completed_stages=["1_Pre_Production", "2_Production"] + (["3_Living_Design_Sheet_and_Look_Dev"] if stage3_unlocked else []),
            sheet_source_mode=sheet_source_mode,
            awaiting_user_approval=awaiting_approval,
            approved_by_user=user_approved,
        )

    if awaiting_approval:
        final_status = "AWAITING_USER_APPROVAL"
    elif has_custom_sheet and (qc_res["passed"] or bool(palette.get("client_exact_hexes_preserved"))):
        final_status = "ATTACHED_SHEET_LOCKED"
    elif qc_res["passed"]:
        final_status = "STAGE_3_LOCKED"
    else:
        final_status = "NEEDS_LOOK_DEV_FIX"

    if has_custom_sheet and final_status == "ATTACHED_SHEET_LOCKED":
        pipeline_tracker["design_sheet_locked"] = True

    return {
        "engine_version": ENGINE_VERSION,
        "status": final_status,
        "sheet_source_mode": sheet_source_mode,
        "awaiting_user_approval": awaiting_approval,
        "media_probe": media_probe,
        "design_sheet": design_sheet,
        "pipeline_tracker": pipeline_tracker,
        "trinity_handoff_bundle": trinity_handoff,
        "style_frames": style_frames_res,
        "qc_10_point_gate": qc_res,
        "artifacts": artifacts_written,
    }


def compile_custom_or_bespoke_design_sheet(
    *,
    project_name: str = "Bespoke_Video_Design_Sheet",
    custom_sheet_spec: Optional[Dict[str, Any]] = None,
    approved_by_user: bool = False,
    **kwargs: Any,
) -> Dict[str, Any]:
    """v18.3.0 convenience entry point enforcing Case A (Attached Sheet Supremacy) & Case B (Approval Gate before Stage 4)."""
    has_custom = isinstance(custom_sheet_spec, dict) and len(custom_sheet_spec) > 0
    return compile_living_video_design_sheet(
        project_name=project_name,
        custom_sheet_spec=custom_sheet_spec,
        require_user_approval=not has_custom,
        approved_by_user=True if has_custom else bool(approved_by_user),
        **kwargs,
    )


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for `video_design_sheet_engine.py` (`compile`, `tracker`, `qc`)."""
    parser = argparse.ArgumentParser(
        description="CineFlow AI Studio v20.7.0 — Custom/Bespoke Living Video Design Sheet & Stage-3 Approval Gate Engine."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_comp = sub.add_parser("compile", help="Synthesize Living Video Design Sheet v3.0, 4 Style Frames & Trinity bundle")
    p_comp.add_argument("--project-name", default="Living_Video_Design_Sheet_v3")
    p_comp.add_argument("--input-dir", default=None)
    p_comp.add_argument("--inputs", nargs="*", default=None)
    p_comp.add_argument("--brief", default="")
    p_comp.add_argument("--script", default="")
    p_comp.add_argument("--format", default="9:16", choices=list(FORMAT_DIMENSIONS.keys()))
    p_comp.add_argument("--archetype", default="auto")
    p_comp.add_argument("--fps", type=int, default=30)
    p_comp.add_argument("--duration", type=float, default=30.0)
    p_comp.add_argument("--broadcast", action="store_true")
    p_comp.add_argument("--custom-sheet-json", default=None)
    p_comp.add_argument("--style-id", default=None)
    p_comp.add_argument("--secondary-style", default=None)
    p_comp.add_argument("--editing-style", default=None)
    p_comp.add_argument("--genre", default="cultural_event_coverage")
    p_comp.add_argument("--require-approval", action="store_true")
    p_comp.add_argument("--approved", action="store_true")
    p_comp.add_argument("--no-style-frames", action="store_true")
    p_comp.add_argument("--out-dir", default=None)
    p_comp.add_argument("--out", default=None)

    p_trk = sub.add_parser("tracker", help="Create or advance a 5-stage production pipeline tracker enforcing Stage-3 lock")
    p_trk.add_argument("--project-name", default="CineFlow_Project")
    p_trk.add_argument("--tracker-json", default=None)
    p_trk.add_argument("--advance-stage", default="3_Living_Design_Sheet_and_Look_Dev", choices=list(FIVE_STAGE_PIPELINE_ORDER))
    p_trk.add_argument("--lock-design-sheet", action="store_true")
    p_trk.add_argument("--out", default=None)

    p_qc = sub.add_parser("qc", help="Run Pre-Export 10-Point Forensic QC Gate against a design_sheet.json")
    p_qc.add_argument("--design-sheet", required=True)
    p_qc.add_argument("--style-frames-dir", default=None)
    p_qc.add_argument("--measured-lufs", type=float, default=None)
    p_qc.add_argument("--measured-dbtp", type=float, default=None)
    p_qc.add_argument("--broadcast", action="store_true")
    p_qc.add_argument("--out", default=None)

    args = parser.parse_args(argv)
    if args.command == "compile":
        custom_spec = json.loads(Path(args.custom_sheet_json).read_text(encoding="utf-8")) if args.custom_sheet_json else None
        res = compile_living_video_design_sheet(
            project_name=args.project_name,
            input_dir=args.input_dir,
            inputs=args.inputs,
            brief=args.brief,
            script_text=args.script,
            target_format=args.format,
            archetype=args.archetype,
            fps=args.fps,
            duration_s=args.duration,
            broadcast_tv=bool(args.broadcast),
            out_dir=args.out_dir,
            render_style_frames=not bool(args.no_style_frames),
            custom_sheet_spec=custom_spec,
            require_user_approval=bool(args.require_approval),
            approved_by_user=bool(args.approved),
            style_id=getattr(args, "style_id", None),
            secondary_style_id=getattr(args, "secondary_style", None),
            editing_style_id=getattr(args, "editing_style", None),
            genre=str(getattr(args, "genre", "cultural_event_coverage")),
        )
    elif args.command == "tracker":
        if args.tracker_json and Path(args.tracker_json).is_file():
            base_trk = json.loads(Path(args.tracker_json).read_text(encoding="utf-8"))
        else:
            base_trk = build_5stage_pipeline_tracker(project_name=args.project_name)
        res = advance_5stage_pipeline_tracker(
            base_trk,
            args.advance_stage,
            design_sheet_locked=True if args.lock_design_sheet else None,
            strict=False,
        )
    else:
        ds_data = json.loads(Path(args.design_sheet).read_text(encoding="utf-8"))
        res = audit_design_sheet_10_point_qc(
            ds_data,
            style_frames_dir=args.style_frames_dir,
            measured_lufs=args.measured_lufs,
            measured_dbtp=args.measured_dbtp,
            broadcast_mode=bool(args.broadcast),
        )

    out_txt = json.dumps(res, ensure_ascii=False, indent=2)
    if getattr(args, "out", None):
        out_file = Path(args.out).expanduser().resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(out_txt, encoding="utf-8")
    print(out_txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
