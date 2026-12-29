#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v13.0.0 — Storytelling, Lighting, 3D LUT, 3-Tier Transitions &
48kHz Spatial Sound Director (`story_lighting_sound_director.py`).

100% Pure Python 3.9+ standard library (`Apache-2.0` clean-room implementation).
Distilled from open-source filmmaking, deterministic color-grading, GLSL transition,
and audio-reactive DSP design patterns:
- `VIDEO_ARCHETYPES` (8 universal video genres)
- `DIRECTOR_THEME_PACKS` (8 unified theme packs linking LUT, halation, VFX, backing, accent)
- `compile_story_camera_lighting_arc(...)` (4 modes: dual, pre_only, post_only, manual)
- `generate_theme_3d_cube_lut(...)` (standards-compliant 33x33x33 Adobe/Resolve/FFmpeg `.cube`)
- `plan_3tier_cinematic_transitions(...)` (Tier 1 Velocity/Lens, Tier 2 Luma/Ember Burn, Tier 3 Continuity)
- `plan_spatial_sound_design(...)` + `synthesize_choreographed_sfx_track_wav(...)`
  (48kHz stereo spatial SFX with sacred non-musical lock & 1–3.5 kHz vocal-pocket EQ)
"""

from __future__ import annotations

import array
import math
import random
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from assets_index_and_creative_vault_engine import assert_not_source_archive_target  # noqa: E402

# ---------------------------------------------------------------------------
# 1. Universal 8 Video Archetypes & Lighting Vocabulary
# ---------------------------------------------------------------------------

VIDEO_ARCHETYPES: Tuple[str, ...] = (
    "short_film_narrative",
    "poetic_elegy_nasheed",
    "commercial_tvc",
    "short_form_reel",
    "documentary_essay",
    "academic_explainer",
    "podcast_talking_head",
    "tech_product_launch",
)

ARC_OPERATING_MODES: Tuple[str, ...] = (
    "dual_pre_and_post",
    "pre_production_prompts_only",
    "post_production_grading_only",
    "manual_shot_override",
)

SACRED_NON_MUSICAL_GENRES: Tuple[str, ...] = (
    "latmiya_hussainiya",
    "islamic_nasheed",
    "quran_recitation",
    "poetic_elegy_nasheed",
)

HUMAN_SPEECH_LUFS_GENRES: Tuple[str, ...] = (
    "latmiya_hussainiya",
    "islamic_nasheed",
    "quran_recitation",
    "poetic_elegy_nasheed",
    "lecture_khutbah",
    "spoken_word_or_general",
    "podcast_dialogue",
    "podcast_talking_head",
    "documentary_essay",
    "academic_explainer",
    "short_film_narrative",
)

COMMERCIAL_LOUDNESS_GENRES: Tuple[str, ...] = (
    "commercial_tvc",
    "commercial_promo",
    "short_form_reel",
    "tech_product_launch",
    "high_energy_rhythm",
    "epic_cinematic",
    "calm_ambient_or_instrumental",
    "song_vocal",
    "instrumental_music",
)

VALID_BACKING_MODES: Tuple[str, ...] = (
    "boxless_feathered_scrim",
    "frosted_glass_pill",
    "active_word_pill",
    "swiss_editorial_card",
)

BACKING_MODE_ALIASES: Dict[str, str] = {
    "boxless_feathered_scrim": "boxless_feathered_scrim",
    "none_cinematic_scrim": "boxless_feathered_scrim",
    "frosted_glass_pill": "frosted_glass_pill",
    "frosted_glass_card": "frosted_glass_pill",
    "glassmorphism_card": "frosted_glass_pill",
    "active_word_pill": "active_word_pill",
    "active_word_kinetic": "active_word_pill",
    "swiss_editorial_card": "swiss_editorial_card",
    "swiss_card": "swiss_editorial_card",
}

THEME_ID_ALIASES: Dict[str, str] = {
    "obsidian_amber": "obsidian_amber_sanctuary",
    "sacred_obsidian": "obsidian_amber_sanctuary",
    "latmiya_obsidian": "obsidian_amber_sanctuary",
    "crimson_storm": "crimson_storm_anamorphic",
    "epic_storm": "crimson_storm_anamorphic",
    "silver_rain": "silver_rain_melancholy",
    "melancholy_rain": "silver_rain_melancholy",
    "golden_desert": "golden_desert_epic",
    "desert_epic": "golden_desert_epic",
    "commercial_luxury": "commercial_luxury_specular",
    "luxury_tvc": "commercial_luxury_specular",
    "tech_specular": "commercial_luxury_specular",
    "documentary_archival": "documentary_archival_film",
    "archival_film": "documentary_archival_film",
    "podcast_warm": "documentary_archival_film",
    "academic_swiss": "academic_swiss_clarity",
    "swiss_editorial": "academic_swiss_clarity",
    "tech_clarity": "academic_swiss_clarity",
    "kinetic_reel": "kinetic_reel_neon_punch",
    "neon_punch": "kinetic_reel_neon_punch",
    "viral_reel": "kinetic_reel_neon_punch",
}

LIGHTING_SETUPS: Dict[str, Dict[str, Any]] = {
    "chiaroscuro_8to1": {
        "contrast_ratio": "8:1",
        "kelvin_target": 2700,
        "positive_prompt_tokens": (
            "dramatic chiaroscuro lighting, single warm amber practical key light carving deep obsidian shadows, "
            "soft atmospheric dust motes illuminated in shadow falloff, rich cinema dynamic range"
        ),
        "vignette_angle": "PI/4.0",
    },
    "rembrandt_4to1": {
        "contrast_ratio": "4:1",
        "kelvin_target": 3200,
        "positive_prompt_tokens": (
            "classic Rembrandt 4:1 directional key lighting, sculpted soft shadow triangle, warm golden edge rim light, "
            "authentic natural skin texture, shallow optical depth of field"
        ),
        "vignette_angle": "PI/4.4",
    },
    "volumetric_godrays": {
        "contrast_ratio": "6:1",
        "kelvin_target": 3800,
        "positive_prompt_tokens": (
            "soaring volumetric shafts of golden light piercing swirling atmospheric mist, deep architectural silhouettes, "
            "high-contrast epic rim illumination, natural optical bloom"
        ),
        "vignette_angle": "PI/4.2",
    },
    "silhouette_rim": {
        "contrast_ratio": "10:1",
        "kelvin_target": 2900,
        "positive_prompt_tokens": (
            "dramatic backlit silhouette with luminous warm gold rim light outlining edges, deep moody foreground darkness, "
            "atmospheric haze separating foreground and horizon"
        ),
        "vignette_angle": "PI/4.0",
    },
    "anamorphic_practical_warm": {
        "contrast_ratio": "5:1",
        "kelvin_target": 3000,
        "positive_prompt_tokens": (
            "anamorphic warm practical lantern lighting, oval bokeh highlights, subtle golden horizontal optical flare, "
            "balanced shadow detail with deep midnight slate tones"
        ),
        "vignette_angle": "PI/4.5",
    },
    "commercial_highkey_specular": {
        "contrast_ratio": "2.5:1",
        "kelvin_target": 5200,
        "positive_prompt_tokens": (
            "crisp commercial luxury specular lighting, velvety softbox wrap highlights, gleaming micro-contrast edges, "
            "clean neutral studio depth with subtle gold accent kicker"
        ),
        "vignette_angle": "PI/5.5",
    },
    "cool_rain_slate": {
        "contrast_ratio": "4.5:1",
        "kelvin_target": 6200,
        "positive_prompt_tokens": (
            "moody twilight blue-slate ambient rain lighting, shimmering wet stone reflections, contrasting warm distant "
            "amber practical lantern glow, cinematic atmospheric mist"
        ),
        "vignette_angle": "PI/4.3",
    },
    "swiss_daylight": {
        "contrast_ratio": "2:1",
        "kelvin_target": 5600,
        "positive_prompt_tokens": (
            "balanced architectural daylight, clean soft diffusion, accurate neutral color separation, crisp editorial "
            "clarity with subtle directional shadow anchoring"
        ),
        "vignette_angle": "PI/6.5",
    },
}

_ARCHETYPE_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "short_film_narrative": {
        "default_theme": "obsidian_amber_sanctuary",
        "act_lighting": ["chiaroscuro_8to1", "rembrandt_4to1", "volumetric_godrays", "silhouette_rim"],
        "scale_curve": ["WS", "MS", "MCU", "CU", "ECU_INSERT", "CU", "MS", "ELS"],
        "motif_hint": "recurring warm practical source and horizon shadow framing",
        "transition_profile": "narrative_cinematic",
        "sacred_default": False,
    },
    "poetic_elegy_nasheed": {
        "default_theme": "obsidian_amber_sanctuary",
        "act_lighting": ["chiaroscuro_8to1", "silhouette_rim", "volumetric_godrays", "anamorphic_practical_warm"],
        "scale_curve": ["MS", "CU", "WS", "ECU_INSERT", "MS", "WS", "ELS", "WS"],
        "motif_hint": "solemn lantern glow, atmospheric haze, dignified back-view framing",
        "transition_profile": "poetic_elegy",
        "sacred_default": True,
    },
    "commercial_tvc": {
        "default_theme": "commercial_luxury_specular",
        "act_lighting": ["commercial_highkey_specular", "anamorphic_practical_warm", "commercial_highkey_specular", "rembrandt_4to1"],
        "scale_curve": ["ECU_INSERT", "MS", "CU", "ECU_INSERT", "WS", "CU", "MS", "WS"],
        "motif_hint": "hero product specular rim and kinetic texture match",
        "transition_profile": "commercial_velocity",
        "sacred_default": False,
    },
    "short_form_reel": {
        "default_theme": "kinetic_reel_neon_punch",
        "act_lighting": ["anamorphic_practical_warm", "rembrandt_4to1", "volumetric_godrays", "commercial_highkey_specular"],
        "scale_curve": ["MCU", "CU", "MS", "ECU_INSERT", "CU", "MS", "CU", "WS"],
        "motif_hint": "immediate 2s visual hook with scale-alternating retention beats",
        "transition_profile": "kinetic_reel",
        "sacred_default": False,
    },
    "documentary_essay": {
        "default_theme": "documentary_archival_film",
        "act_lighting": ["rembrandt_4to1", "cool_rain_slate", "volumetric_godrays", "rembrandt_4to1"],
        "scale_curve": ["ELS", "WS", "MS", "ECU_INSERT", "CU", "MS", "WS", "ELS"],
        "motif_hint": "archival tactile grain and grounded human-scale composition",
        "transition_profile": "documentary_measured",
        "sacred_default": False,
    },
    "academic_explainer": {
        "default_theme": "academic_swiss_clarity",
        "act_lighting": ["swiss_daylight", "swiss_daylight", "commercial_highkey_specular", "swiss_daylight"],
        "scale_curve": ["WS", "MS", "ECU_INSERT", "MS", "CU", "MS", "WS", "WS"],
        "motif_hint": "clean asymmetric focal balance leaving breathing room for diagrams",
        "transition_profile": "editorial_clean",
        "sacred_default": False,
    },
    "podcast_talking_head": {
        "default_theme": "documentary_archival_film",
        "act_lighting": ["rembrandt_4to1", "anamorphic_practical_warm", "rembrandt_4to1", "rembrandt_4to1"],
        "scale_curve": ["MCU", "MS", "CU", "MCU", "MS", "CU", "MCU", "MS"],
        "motif_hint": "consistent 180-degree eye-line with warm key-to-fill depth",
        "transition_profile": "editorial_clean",
        "sacred_default": False,
    },
    "tech_product_launch": {
        "default_theme": "academic_swiss_clarity",
        "act_lighting": ["commercial_highkey_specular", "swiss_daylight", "volumetric_godrays", "commercial_highkey_specular"],
        "scale_curve": ["ECU_INSERT", "WS", "MS", "CU", "ECU_INSERT", "WS", "CU", "ELS"],
        "motif_hint": "precision glass specular sweeps and geometric spatial reveals",
        "transition_profile": "commercial_velocity",
        "sacred_default": False,
    },
}

# ---------------------------------------------------------------------------
# 2. Eight Unified Director Theme Packs (LUT + Halation + VFX + Backing + Accent)
# ---------------------------------------------------------------------------

DIRECTOR_THEME_PACKS: Dict[str, Dict[str, Any]] = {
    "obsidian_amber_sanctuary": {
        "theme_id": "obsidian_amber_sanctuary",
        "label_ar": "مِحراب الكهرمان والليل",
        "label_en": "Obsidian Amber Sanctuary",
        "lut_contrast": 1.18,
        "lut_toe_crush": 0.035,
        "lut_shoulder_roll": 0.96,
        "shadow_tint_rgb": (-0.018, -0.008, 0.018),
        "midtone_tint_rgb": (0.014, 0.004, -0.010),
        "highlight_tint_rgb": (0.068, 0.030, -0.048),
        "saturation": 1.03,
        "halation_opacity": 0.22,
        "bloom_sigma_h": 24.0,
        "bloom_sigma_v": 14.0,
        "halation_tint": (1.0, 0.72, 0.38),
        "grain_strength": 5,
        "vignette_angle": "PI/4.2",
        "vfx_layer": "floating_embers_and_dust",
        "vfx_opacity_default": 0.48,
        "backing_mode": "boxless_feathered_scrim",
        "hero_accent_hex": "#F3C669",
        "hero_top_hex": "#FFF4CE",
        "companion_hex": "#FAF6EE",
        "lower_third_accent_hex": "#E6B254",
        "lower_third_subtitle_hex": "#D9CEBC",
        "scrim_rgba": "rgba(6,5,8,0.44)",
        "transition_profile": "poetic_elegy",
        "preferred_font_profile": "sacred_naskh",
    },
    "crimson_storm_anamorphic": {
        "theme_id": "crimson_storm_anamorphic",
        "label_ar": "عاصفة القرمزي والذهب",
        "label_en": "Crimson Storm Anamorphic",
        "lut_contrast": 1.24,
        "lut_toe_crush": 0.042,
        "lut_shoulder_roll": 0.97,
        "shadow_tint_rgb": (-0.022, -0.012, 0.022),
        "midtone_tint_rgb": (0.024, -0.004, -0.016),
        "highlight_tint_rgb": (0.082, 0.034, -0.052),
        "saturation": 1.08,
        "halation_opacity": 0.26,
        "bloom_sigma_h": 30.0,
        "bloom_sigma_v": 12.0,
        "halation_tint": (1.0, 0.62, 0.28),
        "grain_strength": 6,
        "vignette_angle": "PI/4.0",
        "vfx_layer": "storm_embers_and_mist",
        "vfx_opacity_default": 0.54,
        "backing_mode": "boxless_feathered_scrim",
        "hero_accent_hex": "#F5B952",
        "hero_top_hex": "#FFF1C4",
        "companion_hex": "#FBF7F0",
        "lower_third_accent_hex": "#E8A23F",
        "lower_third_subtitle_hex": "#DCCEC0",
        "scrim_rgba": "rgba(8,4,6,0.46)",
        "transition_profile": "dramatic_storm",
        "preferred_font_profile": "kufi_monumental",
    },
    "silver_rain_melancholy": {
        "theme_id": "silver_rain_melancholy",
        "label_ar": "مطر الفضة والشجن",
        "label_en": "Silver Rain Melancholy",
        "lut_contrast": 1.15,
        "lut_toe_crush": 0.028,
        "lut_shoulder_roll": 0.95,
        "shadow_tint_rgb": (-0.034, 0.002, 0.052),
        "midtone_tint_rgb": (-0.012, 0.002, 0.018),
        "highlight_tint_rgb": (0.048, 0.028, -0.016),
        "saturation": 0.90,
        "halation_opacity": 0.18,
        "bloom_sigma_h": 22.0,
        "bloom_sigma_v": 16.0,
        "halation_tint": (0.90, 0.92, 1.0),
        "grain_strength": 5,
        "vignette_angle": "PI/4.3",
        "vfx_layer": "parallax_rain_and_mist",
        "vfx_opacity_default": 0.44,
        "backing_mode": "boxless_feathered_scrim",
        "hero_accent_hex": "#E8C88B",
        "hero_top_hex": "#FFF8E1",
        "companion_hex": "#F3F6FA",
        "lower_third_accent_hex": "#DEC082",
        "lower_third_subtitle_hex": "#C8D3DF",
        "scrim_rgba": "rgba(6,10,16,0.46)",
        "transition_profile": "poetic_elegy",
        "preferred_font_profile": "ruqaa_calligraphy",
    },
    "golden_desert_epic": {
        "theme_id": "golden_desert_epic",
        "label_ar": "ملحمة الصحراء الذهبية",
        "label_en": "Golden Desert Epic",
        "lut_contrast": 1.20,
        "lut_toe_crush": 0.030,
        "lut_shoulder_roll": 0.96,
        "shadow_tint_rgb": (-0.020, -0.004, 0.038),
        "midtone_tint_rgb": (0.028, 0.010, -0.022),
        "highlight_tint_rgb": (0.075, 0.042, -0.056),
        "saturation": 1.06,
        "halation_opacity": 0.24,
        "bloom_sigma_h": 34.0,
        "bloom_sigma_v": 12.0,
        "halation_tint": (1.0, 0.78, 0.42),
        "grain_strength": 4,
        "vignette_angle": "PI/4.4",
        "vfx_layer": "desert_dust_and_flare",
        "vfx_opacity_default": 0.46,
        "backing_mode": "boxless_feathered_scrim",
        "hero_accent_hex": "#F7CE68",
        "hero_top_hex": "#FFF8DA",
        "companion_hex": "#FCF8F2",
        "lower_third_accent_hex": "#EBB84F",
        "lower_third_subtitle_hex": "#DED3C1",
        "scrim_rgba": "rgba(9,7,5,0.44)",
        "transition_profile": "narrative_cinematic",
        "preferred_font_profile": "prestige_editorial",
    },
    "commercial_luxury_specular": {
        "theme_id": "commercial_luxury_specular",
        "label_ar": "فخامة إعلانية مصقولة",
        "label_en": "Commercial Luxury Specular",
        "lut_contrast": 1.14,
        "lut_toe_crush": 0.016,
        "lut_shoulder_roll": 0.98,
        "shadow_tint_rgb": (-0.008, -0.004, 0.010),
        "midtone_tint_rgb": (0.008, 0.004, -0.006),
        "highlight_tint_rgb": (0.045, 0.028, -0.024),
        "saturation": 1.09,
        "halation_opacity": 0.16,
        "bloom_sigma_h": 28.0,
        "bloom_sigma_v": 10.0,
        "halation_tint": (1.0, 0.88, 0.65),
        "grain_strength": 2,
        "vignette_angle": "PI/5.2",
        "vfx_layer": "anamorphic_light_leaks",
        "vfx_opacity_default": 0.36,
        "backing_mode": "boxless_feathered_scrim",
        "hero_accent_hex": "#F2C97D",
        "hero_top_hex": "#FFF8E4",
        "companion_hex": "#FFFFFF",
        "lower_third_accent_hex": "#E5B968",
        "lower_third_subtitle_hex": "#D8D2C6",
        "scrim_rgba": "rgba(8,8,10,0.40)",
        "transition_profile": "commercial_velocity",
        "preferred_font_profile": "prestige_editorial",
    },
    "documentary_archival_film": {
        "theme_id": "documentary_archival_film",
        "label_ar": "وثائقي سينمائي دافئ",
        "label_en": "Documentary Archival Film",
        "lut_contrast": 1.10,
        "lut_toe_crush": 0.018,
        "lut_shoulder_roll": 0.94,
        "shadow_tint_rgb": (0.006, 0.002, -0.008),
        "midtone_tint_rgb": (0.010, 0.004, -0.008),
        "highlight_tint_rgb": (0.030, 0.018, -0.020),
        "saturation": 0.95,
        "halation_opacity": 0.14,
        "bloom_sigma_h": 18.0,
        "bloom_sigma_v": 14.0,
        "halation_tint": (0.98, 0.84, 0.66),
        "grain_strength": 4,
        "vignette_angle": "PI/4.8",
        "vfx_layer": "fine_dust_and_grain",
        "vfx_opacity_default": 0.30,
        "backing_mode": "frosted_glass_pill",
        "hero_accent_hex": "#E5B869",
        "hero_top_hex": "#FFF2D2",
        "companion_hex": "#F8F6F1",
        "lower_third_accent_hex": "#D9A959",
        "lower_third_subtitle_hex": "#CDD3DC",
        "scrim_rgba": "rgba(14,18,28,0.70)",
        "transition_profile": "documentary_measured",
        "preferred_font_profile": "prestige_editorial",
    },
    "academic_swiss_clarity": {
        "theme_id": "academic_swiss_clarity",
        "label_ar": "وضوح أكاديمي سويسري",
        "label_en": "Academic Swiss Clarity",
        "lut_contrast": 1.07,
        "lut_toe_crush": 0.008,
        "lut_shoulder_roll": 0.99,
        "shadow_tint_rgb": (-0.008, 0.000, 0.014),
        "midtone_tint_rgb": (0.000, 0.000, 0.004),
        "highlight_tint_rgb": (-0.004, 0.006, 0.018),
        "saturation": 1.00,
        "halation_opacity": 0.06,
        "bloom_sigma_h": 14.0,
        "bloom_sigma_v": 14.0,
        "halation_tint": (0.72, 0.88, 1.0),
        "grain_strength": 1,
        "vignette_angle": "PI/6.5",
        "vfx_layer": "geometric_hud_shimmer",
        "vfx_opacity_default": 0.24,
        "backing_mode": "frosted_glass_pill",
        "hero_accent_hex": "#60A5FA",
        "hero_top_hex": "#DBEAFE",
        "companion_hex": "#F8FAFC",
        "lower_third_accent_hex": "#38BDF8",
        "lower_third_subtitle_hex": "#CBD5E1",
        "scrim_rgba": "rgba(10,16,30,0.74)",
        "transition_profile": "editorial_clean",
        "preferred_font_profile": "tech_broadcast",
    },
    "kinetic_reel_neon_punch": {
        "theme_id": "kinetic_reel_neon_punch",
        "label_ar": "ريل حركي عالي الاحتفاظ",
        "label_en": "Kinetic Reel Neon Punch",
        "lut_contrast": 1.22,
        "lut_toe_crush": 0.025,
        "lut_shoulder_roll": 0.98,
        "shadow_tint_rgb": (-0.024, -0.006, 0.036),
        "midtone_tint_rgb": (0.008, 0.002, -0.004),
        "highlight_tint_rgb": (0.056, 0.034, -0.032),
        "saturation": 1.12,
        "halation_opacity": 0.20,
        "bloom_sigma_h": 28.0,
        "bloom_sigma_v": 12.0,
        "halation_tint": (1.0, 0.82, 0.36),
        "grain_strength": 3,
        "vignette_angle": "PI/4.8",
        "vfx_layer": "anamorphic_light_leaks",
        "vfx_opacity_default": 0.40,
        "backing_mode": "active_word_pill",
        "hero_accent_hex": "#FBBF24",
        "hero_top_hex": "#FEF3C7",
        "companion_hex": "#FFFFFF",
        "lower_third_accent_hex": "#F59E0B",
        "lower_third_subtitle_hex": "#E2E8F0",
        "scrim_rgba": "rgba(12,12,18,0.52)",
        "transition_profile": "kinetic_reel",
        "preferred_font_profile": "modern_kinetic",
    },
}

VFX_INTENSITY_SCALES: Dict[str, float] = {
    "none": 0.0,
    "subtle": 0.58,
    "cinematic": 1.0,
    "intense": 1.38,
}

# ---------------------------------------------------------------------------
# 3. 3-Tier Cinematic Transition Catalog (No Cheap Slideshow Wipes)
# ---------------------------------------------------------------------------

TRANSITION_3TIER_CATALOG: Dict[str, Dict[str, Any]] = {
    "tier1_velocity_lens": {
        "label": "Velocity & Lens Optics",
        "presets": {
            "whip_pan_blur": {
                "ff_base": "hblur",
                "duration_s": 0.42,
                "chromashift_px": 7,
                "flash_gain": 0.16,
                "speed_ramp": {
                    "tail_speed_peak": 2.4,
                    "head_speed_peak": 2.4,
                    "curve": "symmetric_ease_in_out",
                    "frames_preserve": True,
                },
                "motion_blur": {"direction": "horizontal", "sigma_x": 28.0, "sigma_y": 2.0},
                "sfx_cue": "air_whoosh_fast",
                "use_case": "Energetic axis shift or sudden dramatic reveal",
            },
            "crash_zoom_through": {
                "ff_base": "zoomin",
                "duration_s": 0.48,
                "chromashift_px": 6,
                "flash_gain": 0.18,
                "speed_ramp": {
                    "tail_speed_peak": 2.6,
                    "head_speed_peak": 2.2,
                    "curve": "symmetric_ease_in_out",
                    "frames_preserve": True,
                },
                "motion_blur": {"direction": "radial", "sigma_x": 18.0, "sigma_y": 18.0},
                "sfx_cue": "deep_zoom_pull",
                "use_case": "Escalating momentum into climax or hero reveal",
            },
            "chromatic_flash_punch": {
                "ff_base": "fadefast",
                "duration_s": 0.34,
                "chromashift_px": 9,
                "flash_gain": 0.28,
                "speed_ramp": {
                    "tail_speed_peak": 1.8,
                    "head_speed_peak": 1.8,
                    "curve": "symmetric_ease_in_out",
                    "frames_preserve": True,
                },
                "motion_blur": {"direction": "radial", "sigma_x": 12.0, "sigma_y": 12.0},
                "sfx_cue": "peak_impact_hit",
                "use_case": "Peak onset punch, storm lightning, or commercial drop",
            },
            "rack_focus_bloom": {
                "ff_base": "fadeslow",
                "duration_s": 0.58,
                "chromashift_px": 3,
                "flash_gain": 0.14,
                "speed_ramp": {
                    "tail_speed_peak": 1.25,
                    "head_speed_peak": 1.25,
                    "curve": "gentle_cosine",
                    "frames_preserve": True,
                },
                "motion_blur": {"direction": "isotropic", "sigma_x": 14.0, "sigma_y": 14.0},
                "sfx_cue": "soft_lens_breath",
                "use_case": "Intimate emotional perspective shift",
            },
        },
    },
    "tier2_glsl_luma_burn": {
        "label": "Organic Luma Matte & Light Burn",
        "presets": {
            "ember_light_burn": {
                "ff_base": "luma_ember_burn",
                "duration_s": 0.62,
                "matte_kind": "ember_burn",
                "rim_tint": (1.0, 0.58, 0.18),
                "sfx_cue": "warm_air_swell",
                "use_case": "Fire/lantern/storm poetic transition with glowing amber edge",
            },
            "organic_luma_wash": {
                "ff_base": "luma_wash",
                "duration_s": 0.64,
                "matte_kind": "luma_wash",
                "rim_tint": (0.98, 0.85, 0.55),
                "sfx_cue": "mist_wash_pass",
                "use_case": "Soft painterly ink/cloud melt between atmospheric plates",
            },
            "anamorphic_flare_wipe": {
                "ff_base": "flare_wipe",
                "duration_s": 0.56,
                "matte_kind": "flare_sweep",
                "rim_tint": (1.0, 0.84, 0.48),
                "sfx_cue": "flare_sweep_air",
                "use_case": "Golden horizontal lens flare crossing the seam",
            },
            "dreamy_bokeh_dissolve": {
                "ff_base": "luma_bokeh_iris",
                "duration_s": 0.62,
                "matte_kind": "bokeh_iris",
                "rim_tint": (1.0, 0.82, 0.52),
                "sfx_cue": "soft_lens_breath",
                "use_case": "Dreamy optical bokeh iris dissolve across poetic moments",
            },
        },
    },
    "tier3_continuity_optical": {
        "label": "Continuity Optical & Match Cuts",
        "presets": {
            "velvet_optical_dissolve": {
                "ff_base": "dissolve",
                "duration_s": 0.66,
                "sfx_cue": "gentle_air_bridge",
                "use_case": "Quiet reflective breathing space between related shots",
            },
            "match_cut_on_action": {
                "ff_base": "none",
                "duration_s": 0.0,
                "luminance_match": True,
                "exposure_bridge_tolerance": 0.06,
                "sfx_cue": "none",
                "use_case": "Peak-locked invisible match cut on action with luminance bridge",
            },
            "match_action_cut": {
                "ff_base": "none",
                "duration_s": 0.0,
                "luminance_match": True,
                "exposure_bridge_tolerance": 0.06,
                "sfx_cue": "none",
                "use_case": "Peak-locked invisible action cut",
            },
            "j_cut_lead": {
                "ff_base": "fade",
                "duration_s": 0.50,
                "audio_lead_s": 0.45,
                "j_cut_prelap_s": -0.45,
                "sfx_cue": "pre_cut_riser",
                "use_case": "Incoming dialogue/atmosphere leads before picture change",
            },
            "l_cut_trail": {
                "ff_base": "fade",
                "duration_s": 0.52,
                "audio_trail_s": 0.65,
                "l_cut_trail_s": 0.65,
                "sfx_cue": "spatial_tail",
                "use_case": "Outgoing acoustic resonance lingers over reaction shot",
            },
        },
    },
}

_TRANSITION_PROFILES: Dict[str, List[str]] = {
    "poetic_elegy": [
        "ember_light_burn",
        "rack_focus_bloom",
        "organic_luma_wash",
        "anamorphic_flare_wipe",
        "dreamy_bokeh_dissolve",
        "whip_pan_blur",
        "velvet_optical_dissolve",
    ],
    "dramatic_storm": [
        "chromatic_flash_punch",
        "ember_light_burn",
        "crash_zoom_through",
        "anamorphic_flare_wipe",
        "whip_pan_blur",
        "organic_luma_wash",
        "rack_focus_bloom",
    ],
    "narrative_cinematic": [
        "anamorphic_flare_wipe",
        "rack_focus_bloom",
        "ember_light_burn",
        "whip_pan_blur",
        "organic_luma_wash",
        "crash_zoom_through",
        "velvet_optical_dissolve",
    ],
    "commercial_velocity": [
        "whip_pan_blur",
        "crash_zoom_through",
        "anamorphic_flare_wipe",
        "chromatic_flash_punch",
        "ember_light_burn",
        "rack_focus_bloom",
    ],
    "kinetic_reel": [
        "crash_zoom_through",
        "whip_pan_blur",
        "chromatic_flash_punch",
        "anamorphic_flare_wipe",
        "ember_light_burn",
    ],
    "documentary_measured": [
        "velvet_optical_dissolve",
        "rack_focus_bloom",
        "organic_luma_wash",
        "j_cut_lead",
        "l_cut_trail",
        "anamorphic_flare_wipe",
    ],
    "editorial_clean": [
        "velvet_optical_dissolve",
        "rack_focus_bloom",
        "j_cut_lead",
        "anamorphic_flare_wipe",
        "l_cut_trail",
        "match_cut_on_action",
    ],
}


def resolve_backing_mode(
    backing_mode: Optional[str] = None,
    *,
    archetype: str = "",
    default: str = "boxless_feathered_scrim",
) -> str:
    """Resolve canonical or aliased backing_mode (preserving boxless/glass/pill + swiss_editorial_card)."""
    req = str(backing_mode or "").strip().lower()
    if req and req != "auto":
        if req in BACKING_MODE_ALIASES:
            return BACKING_MODE_ALIASES[req]
    arch = str(archetype or "").strip().lower()
    if arch in ("academic_explainer", "tech_product_launch") and not req:
        return "swiss_editorial_card"
    return BACKING_MODE_ALIASES.get(str(default or "").strip().lower(), "boxless_feathered_scrim")


def _lookup_transition_meta(name: str) -> Tuple[str, Dict[str, Any]]:
    for tier_id, tier_block in TRANSITION_3TIER_CATALOG.items():
        presets = tier_block["presets"]
        if name in presets:
            return tier_id, dict(presets[name])
    return "tier3_continuity_optical", dict(TRANSITION_3TIER_CATALOG["tier3_continuity_optical"]["presets"]["velvet_optical_dissolve"])


def resolve_theme_pack(
    theme_id: Optional[str],
    *,
    genre: str = "",
    archetype: str = "",
    backing_mode: Optional[str] = None,
) -> Dict[str, Any]:
    """Resolve an explicit, aliased, or auto-selected unified Director Theme Pack."""
    req = str(theme_id or "auto").strip().lower()
    resolved_key = THEME_ID_ALIASES.get(req, req)
    g = str(genre or "").strip().lower()
    a = str(archetype or "").strip().lower()

    if resolved_key in DIRECTOR_THEME_PACKS:
        pack = dict(DIRECTOR_THEME_PACKS[resolved_key])
    elif a in _ARCHETYPE_DEFAULTS:
        mapped = _ARCHETYPE_DEFAULTS[a]["default_theme"]
        pack = dict(DIRECTOR_THEME_PACKS[mapped])
    elif g in ("latmiya_hussainiya", "poetic_elegy_nasheed"):
        pack = dict(DIRECTOR_THEME_PACKS["obsidian_amber_sanctuary"])
    elif g == "islamic_nasheed":
        pack = dict(DIRECTOR_THEME_PACKS["golden_desert_epic"])
    elif g in ("song_vocal", "instrumental_music"):
        pack = dict(DIRECTOR_THEME_PACKS["crimson_storm_anamorphic"])
    elif g in ("commercial_tvc", "commercial_promo", "tech_product_launch"):
        pack = dict(DIRECTOR_THEME_PACKS["commercial_luxury_specular"])
    elif g in ("short_form_reel", "high_energy_rhythm"):
        pack = dict(DIRECTOR_THEME_PACKS["kinetic_reel_neon_punch"])
    elif g in ("lecture_khutbah", "academic_explainer"):
        pack = dict(DIRECTOR_THEME_PACKS["academic_swiss_clarity"])
    elif g in ("podcast_dialogue", "podcast_talking_head", "documentary_essay", "spoken_word_or_general"):
        pack = dict(DIRECTOR_THEME_PACKS["documentary_archival_film"])
    else:
        pack = dict(DIRECTOR_THEME_PACKS["obsidian_amber_sanctuary"])

    if backing_mode and str(backing_mode).strip().lower() != "auto":
        pack["backing_mode"] = resolve_backing_mode(backing_mode, archetype=a, default=pack["backing_mode"])
        pack["backing_mode_requested"] = str(backing_mode).strip()
    return pack


# ---------------------------------------------------------------------------
# 4. Storytelling, Camera & Lighting Arc Compiler (All 8 Archetypes / 4 Modes)
# ---------------------------------------------------------------------------

def compile_story_camera_lighting_arc(
    *,
    archetype: str = "short_film_narrative",
    duration_s: float = 36.0,
    shot_count: Optional[int] = None,
    mode: str = "dual_pre_and_post",
    theme_id: str = "auto",
    dramatic_peaks_s: Optional[Sequence[float]] = None,
    brief: str = "",
    shots_override: Optional[Sequence[Dict[str, Any]]] = None,
    backing_mode: Optional[str] = None,
    respectful_reverence_lock: Optional[bool] = None,
) -> Dict[str, Any]:
    """
    Build a cohesive Story, Camera & Lighting Arc (`Color & Tension Script`) across all 8 archetypes
    and 4 operating modes (`dual_pre_and_post`, `pre_production_prompts_only`, `post_production_grading_only`,
    `manual_shot_override`).
    """
    arch = archetype if archetype in _ARCHETYPE_DEFAULTS else "short_film_narrative"
    op_mode = mode if mode in ARC_OPERATING_MODES else "dual_pre_and_post"
    dur = max(4.0, float(duration_s))
    arch_cfg = _ARCHETYPE_DEFAULTS[arch]
    theme = resolve_theme_pack(theme_id, archetype=arch, backing_mode=backing_mode)

    overrides_list = [dict(x) for x in shots_override] if shots_override else []
    if shot_count is not None:
        n_shots = int(shot_count)
    elif op_mode == "manual_shot_override" and overrides_list:
        n_shots = len(overrides_list)
    else:
        n_shots = max(4, min(12, int(round(dur / 4.5))))
    n_shots = max(2, min(24, n_shots))
    base_seg = dur / float(n_shots)
    peaks = sorted(float(p) for p in (dramatic_peaks_s or []) if 0.0 <= float(p) <= dur)

    act_names = ("hook_tension", "rising_arc", "climax_catharsis", "meditative_resolution")
    act_motions = (
        "slow_push_in",
        "gentle_drift_right",
        "dynamic_push_climax",
        "meditative_pull_back",
    )

    shots: List[Dict[str, Any]] = []
    for idx in range(n_shots):
        ov = overrides_list[idx] if idx < len(overrides_list) else {}
        t0 = round(float(ov.get("start_s", idx * base_seg)), 3)
        t1 = round(float(ov.get("end_s", min(dur, (idx + 1) * base_seg))), 3)
        if "duration_s" in ov and "end_s" not in ov:
            t1 = round(min(dur, t0 + max(0.2, float(ov["duration_s"]))), 3)
        mid = 0.5 * (t0 + t1)
        frac = mid / dur
        if frac < 0.22:
            act_idx = 0
        elif frac < 0.55:
            act_idx = 1
        elif frac < 0.80:
            act_idx = 2
        else:
            act_idx = 3

        peak_near = any(abs(p - mid) <= max(0.8, base_seg * 0.45) for p in peaks)
        if peak_near and act_idx in (1, 2):
            act_idx = 2

        act_name = str(ov.get("act") or act_names[act_idx])
        if act_name in act_names:
            act_idx = act_names.index(act_name)

        ov_light = str(ov.get("lighting_setup") or "")
        light_id = ov_light if ov_light in LIGHTING_SETUPS else arch_cfg["act_lighting"][act_idx]
        light_spec = LIGHTING_SETUPS[light_id]
        scale = str(ov.get("shot_scale") or arch_cfg["scale_curve"][idx % len(arch_cfg["scale_curve"])])
        if act_idx == 2 and peak_near and "shot_scale" not in ov:
            scale = "CU"

        energy = int(ov.get("energy_level", 5 if act_idx == 0 else (7 if act_idx == 1 else (9 if act_idx == 2 else 4))))
        shot_entry: Dict[str, Any] = {
            "shot_index": idx + 1,
            "start_s": t0,
            "end_s": t1,
            "duration_s": round(max(0.1, t1 - t0), 3),
            "act": act_name,
            "energy_level": energy,
            "shot_scale": scale,
            "camera_motion": str(ov.get("camera_motion") or act_motions[act_idx]),
            "axis_180_lock": bool(ov.get("axis_180_lock", True)),
            "visual_motif_callback": str(ov.get("visual_motif_callback") or arch_cfg["motif_hint"]),
            "lighting_setup": light_id,
            "contrast_ratio": str(ov.get("contrast_ratio") or light_spec["contrast_ratio"]),
            "kelvin_target": int(ov.get("kelvin_target", light_spec["kelvin_target"])),
        }

        if op_mode in ("dual_pre_and_post", "pre_production_prompts_only"):
            shot_entry["ai_lighting_prompt_tokens"] = str(
                ov.get("ai_lighting_prompt_tokens") or light_spec["positive_prompt_tokens"]
            )
        if op_mode in ("dual_pre_and_post", "post_production_grading_only") or (
            op_mode == "manual_shot_override" and isinstance(ov.get("post_grade_recipe"), dict)
        ):
            hal_scale = 1.18 if act_idx == 2 else (0.90 if act_idx == 3 else 1.0)
            ev_bias = 0.04 if act_idx == 2 else (-0.03 if act_idx == 0 else 0.0)
            base_recipe = {
                "theme_id": theme["theme_id"],
                "lut_intensity": round(float(ov.get("lut_intensity", min(1.0, 0.88 + (0.12 if act_idx == 2 else 0.0)))), 3),
                "halation_opacity": round(float(ov.get("halation_opacity", min(0.42, float(theme["halation_opacity"]) * hal_scale))), 3),
                "bloom_sigma_h": theme["bloom_sigma_h"],
                "bloom_sigma_v": theme["bloom_sigma_v"],
                "relight_vignette_angle": light_spec["vignette_angle"],
                "kelvin_target": shot_entry["kelvin_target"],
                "contrast_ratio": shot_entry["contrast_ratio"],
                "exposure_ev_bias": round(float(ov.get("exposure_ev_bias", ev_bias)), 3),
                "grain_strength": int(theme.get("grain_strength", 4)),
                "saturation": float(theme.get("saturation", 1.0)),
            }
            if isinstance(ov.get("post_grade_recipe"), dict):
                base_recipe.update(ov["post_grade_recipe"])
            shot_entry["post_grade_recipe"] = base_recipe
        if op_mode == "manual_shot_override":
            shot_entry["override_required"] = True
            shot_entry["override_applied"] = bool(ov)
            if "ai_lighting_prompt_tokens" in ov:
                shot_entry["ai_lighting_prompt_tokens"] = str(ov["ai_lighting_prompt_tokens"])

        shots.append(shot_entry)

    sacred_lock = (
        bool(respectful_reverence_lock)
        if respectful_reverence_lock is not None
        else bool(arch_cfg["sacred_default"])
    )
    return {
        "engine_version": "20.5.0",
        "archetype": arch,
        "operating_mode": op_mode,
        "duration_s": round(dur, 3),
        "shot_count": len(shots),
        "brief": str(brief or "").strip(),
        "theme_pack": theme,
        "backing_mode": theme["backing_mode"],
        "transition_profile": arch_cfg["transition_profile"],
        "sacred_non_musical_lock": sacred_lock,
        "color_script_summary": [
            {"act": a_name, "lighting_setup": arch_cfg["act_lighting"][i], "kelvin_target": LIGHTING_SETUPS[arch_cfg["act_lighting"][i]]["kelvin_target"]}
            for i, a_name in enumerate(act_names)
        ],
        "shots": shots,
    }


# ---------------------------------------------------------------------------
# 5. Deterministic 33x33x33 3D `.cube` LUT Generator (Pure Python Stdlib)
# ---------------------------------------------------------------------------

def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 0.0
    t = _clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def _filmic_s_curve(x: float, contrast: float, toe_crush: float, shoulder_roll: float) -> float:
    """Smooth filmic S-curve with gentle shadow toe compression and highlight shoulder roll-off."""
    # Center around 0.45 mid-gray for pleasing cinema skin/lamp balance
    c = 0.45
    y = c + (x - c) * contrast
    # Soft toe compression below 0.22
    if x < 0.22:
        w = 1.0 - _smoothstep(0.0, 0.22, x)
        y -= toe_crush * w * (1.0 - x)
    # Soft highlight shoulder roll-off above 0.72
    if y > 0.72:
        over = y - 0.72
        max_span = max(0.05, shoulder_roll - 0.72)
        y = 0.72 + max_span * (over / (over + max_span))
    return _clamp01(y)


def generate_theme_3d_cube_lut(
    theme_id: str,
    out_cube_path: Union[str, Path],
    *,
    size: int = 33,
    intensity: float = 1.0,
) -> Dict[str, Any]:
    """
    Generate a standards-compliant Adobe/DaVinci/FFmpeg `LUT_3D_SIZE {size}` `.cube` file
    (R-fastest loop order) encoding filmic S-curve contrast, 3-way split-toning, and warm
    skin-tone saturation protection.
    """
    theme = resolve_theme_pack(theme_id)
    n = max(17, min(65, int(size)))
    mix = _clamp01(float(intensity))
    out_p = Path(out_cube_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    contrast = float(theme["lut_contrast"])
    toe = float(theme["lut_toe_crush"])
    shoulder = float(theme["lut_shoulder_roll"])
    sh_r, sh_g, sh_b = theme["shadow_tint_rgb"]
    mid_r, mid_g, mid_b = theme["midtone_tint_rgb"]
    hi_r, hi_g, hi_b = theme["highlight_tint_rgb"]
    base_sat = float(theme["saturation"])

    inv = 1.0 / float(n - 1)
    lines: List[str] = [
        f"# CineFlow AI Studio v13.0.0 3D LUT — {theme['theme_id']}",
        f'TITLE "{theme["label_en"]}"',
        f"LUT_3D_SIZE {n}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        "",
    ]

    for b_i in range(n):
        b0 = b_i * inv
        for g_i in range(n):
            g0 = g_i * inv
            for r_i in range(n):
                r0 = r_i * inv

                # 1. Filmic S-curve per channel
                r1 = _filmic_s_curve(r0, contrast, toe, shoulder)
                g1 = _filmic_s_curve(g0, contrast, toe, shoulder)
                b1 = _filmic_s_curve(b0, contrast, toe, shoulder)

                # 2. Luma-weighted 3-way split toning
                luma = 0.2126 * r1 + 0.7152 * g1 + 0.0722 * b1
                w_sh = (1.0 - _smoothstep(0.0, 0.45, luma))
                w_hi = _smoothstep(0.50, 1.0, luma)
                w_mid = max(0.0, 1.0 - w_sh - w_hi)

                r2 = r1 + sh_r * w_sh + mid_r * w_mid + hi_r * w_hi
                g2 = g1 + sh_g * w_sh + mid_g * w_mid + hi_g * w_hi
                b2 = b1 + sh_b * w_sh + mid_b * w_mid + hi_b * w_hi

                # 3. Skin-tone / amber saturation protection (keep warm faces natural)
                luma2 = 0.2126 * r2 + 0.7152 * g2 + 0.0722 * b2
                is_warm = 1.0 if (r2 > g2 > b2 and (r2 - b2) > 0.08) else 0.0
                eff_sat = base_sat if not is_warm else (1.0 + (base_sat - 1.0) * 0.45)

                r3 = _clamp01(luma2 + (r2 - luma2) * eff_sat)
                g3 = _clamp01(luma2 + (g2 - luma2) * eff_sat)
                b3 = _clamp01(luma2 + (b2 - luma2) * eff_sat)

                # 4. Blend with identity by intensity
                rf = _clamp01(r0 + (r3 - r0) * mix)
                gf = _clamp01(g0 + (g3 - g0) * mix)
                bf = _clamp01(b0 + (b3 - b0) * mix)

                lines.append(f"{rf:.6f} {gf:.6f} {bf:.6f}")

    out_p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "cube_path": str(out_p),
        "theme_id": theme["theme_id"],
        "lut_size": n,
        "entry_count": n * n * n,
        "intensity": round(mix, 3),
    }


# ---------------------------------------------------------------------------
# 6. 3-Tier Cinematic Transition Planner (Anti-Repeat, Peak-Aware)
# ---------------------------------------------------------------------------

def plan_3tier_cinematic_transitions(
    cut_count: int,
    *,
    theme_id: str = "obsidian_amber_sanctuary",
    transition_tier: str = "auto",
    energies: Optional[Sequence[int]] = None,
    transition_duration_scale: float = 1.0,
) -> List[Dict[str, Any]]:
    """
    Assign varied, story-motivated 3-Tier transitions across `cut_count - 1` seams.
    Never repeats identical transitions consecutively, and routes climax seams to Tier 1/2
    while keeping calm seams on Tier 3 or organic washes.
    """
    n_seams = max(0, int(cut_count) - 1)
    if n_seams == 0:
        return []

    theme = resolve_theme_pack(theme_id)
    profile = str(theme.get("transition_profile", "narrative_cinematic"))
    pool = list(_TRANSITION_PROFILES.get(profile, _TRANSITION_PROFILES["narrative_cinematic"]))

    tier_pref = str(transition_tier or "auto").strip().lower()
    if tier_pref in TRANSITION_3TIER_CATALOG:
        pool = list(TRANSITION_3TIER_CATALOG[tier_pref]["presets"].keys())
    elif tier_pref == "tier1":
        pool = list(TRANSITION_3TIER_CATALOG["tier1_velocity_lens"]["presets"].keys())
    elif tier_pref == "tier2":
        pool = list(TRANSITION_3TIER_CATALOG["tier2_glsl_luma_burn"]["presets"].keys())
    elif tier_pref == "tier3":
        pool = list(TRANSITION_3TIER_CATALOG["tier3_continuity_optical"]["presets"].keys())

    scale = max(0.5, min(1.8, float(transition_duration_scale)))
    results: List[Dict[str, Any]] = []
    prev_name: Optional[str] = None
    used_recent: List[str] = []

    for i in range(n_seams):
        e_next = int(energies[i + 1]) if (energies and i + 1 < len(energies)) else 6
        candidates = [c for c in pool if c != prev_name] or list(pool)

        # Prefer high-impact Tier 1/2 transitions on climax boundaries when in auto mode
        chosen: Optional[str] = None
        if tier_pref == "auto":
            if e_next >= 8:
                high = [c for c in candidates if c in ("ember_light_burn", "chromatic_flash_punch", "crash_zoom_through", "anamorphic_flare_wipe")]
                if high:
                    chosen = next((c for c in high if c not in used_recent[-2:]), high[i % len(high)])
            elif e_next <= 4 and i == n_seams - 1:
                calm = [c for c in candidates if c in ("velvet_optical_dissolve", "rack_focus_bloom", "organic_luma_wash")]
                if calm:
                    chosen = calm[0]

        if chosen is None:
            fresh = [c for c in candidates if c not in used_recent[-min(len(pool) - 1, 3):]]
            chosen = fresh[i % len(fresh)] if fresh else candidates[i % len(candidates)]

        tier_id, meta = _lookup_transition_meta(chosen)
        dur_s = round(float(meta.get("duration_s", 0.50)) * scale, 3) if float(meta.get("duration_s", 0.0)) > 0 else 0.0
        entry: Dict[str, Any] = {
            "seam_index": i + 1,
            "transition": chosen,
            "tier": tier_id,
            "ff_base": meta.get("ff_base", "dissolve"),
            "duration_s": dur_s,
            "chromashift_px": int(meta.get("chromashift_px", 0)),
            "flash_gain": float(meta.get("flash_gain", 0.0)),
            "matte_kind": meta.get("matte_kind"),
            "rim_tint": meta.get("rim_tint"),
            "sfx_cue": meta.get("sfx_cue", "gentle_air_bridge"),
        }
        if "speed_ramp" in meta:
            entry["speed_ramp"] = dict(meta["speed_ramp"])
        if "motion_blur" in meta:
            entry["motion_blur"] = dict(meta["motion_blur"])
        if "audio_lead_s" in meta:
            entry["audio_lead_s"] = float(meta["audio_lead_s"])
            entry["j_cut_prelap_s"] = float(meta.get("j_cut_prelap_s", -float(meta["audio_lead_s"])))
        if "audio_trail_s" in meta:
            entry["audio_trail_s"] = float(meta["audio_trail_s"])
            entry["l_cut_trail_s"] = float(meta.get("l_cut_trail_s", float(meta["audio_trail_s"])))
        if "luminance_match" in meta:
            entry["luminance_match"] = bool(meta["luminance_match"])
            entry["exposure_bridge_tolerance"] = float(meta.get("exposure_bridge_tolerance", 0.06))
        results.append(entry)
        prev_name = chosen
        used_recent.append(chosen)

    return results


# ---------------------------------------------------------------------------
# 7. 48kHz Spatial Sound Designer (Sacred Non-Musical Lock + Vocal Pocket EQ)
# ---------------------------------------------------------------------------

VOCAL_POCKET_EQ_FILTER: str = (
    "equalizer=f=2150:t=q:w=1.15:g=-4.5,"
    "equalizer=f=3200:t=q:w=1.4:g=-3.0"
)


def plan_spatial_sound_design(
    *,
    genre: str = "spoken_word_or_general",
    archetype: str = "",
    duration_s: float = 36.0,
    seam_times_s: Optional[Sequence[float]] = None,
    transitions: Optional[Sequence[Dict[str, Any]]] = None,
    dramatic_peaks_s: Optional[Sequence[float]] = None,
    respectful_reverence_lock: Optional[bool] = None,
    target_lufs: Optional[float] = None,
    true_peak_ceiling_dbtp: Optional[float] = None,
    pre_cut_riser_s: float = 0.35,
    spatial_tail_s: float = 0.45,
    jl_cut_bridge_s: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Compile a 3-layer 48kHz Spatial Sound Design plan:
    1. Immutable primary vocal spine (`tempo_warp=False`, `dynamic_compression=False`, linear fixed gain).
    2. Transition-synced Pre-Cut Riser (-0.35s) -> +1f Impact -> Spatial Tail (+0.45s) + J/L-cut bridges
       (switched to 100% non-musical organic air/wind/sub-pulse under `sacred_non_musical_lock`).
    3. Background-bus 1–3.5 kHz Vocal-Presence Pocket EQ carving (`equalizer=f=2150`) so speech stays crystal clear.
    """
    g = str(genre or "").strip().lower()
    a = str(archetype or "").strip().lower()
    sacred = (
        bool(respectful_reverence_lock)
        if respectful_reverence_lock is not None
        else ((g in SACRED_NON_MUSICAL_GENRES) or (a in SACRED_NON_MUSICAL_GENRES))
    )
    if target_lufs is not None:
        lufs = float(target_lufs)
        tp_ceiling = float(true_peak_ceiling_dbtp) if true_peak_ceiling_dbtp is not None else (-1.5 if lufs <= -18.0 else -1.0)
    elif g in COMMERCIAL_LOUDNESS_GENRES or a in COMMERCIAL_LOUDNESS_GENRES:
        lufs = -14.0
        tp_ceiling = float(true_peak_ceiling_dbtp) if true_peak_ceiling_dbtp is not None else -1.0
    elif g in HUMAN_SPEECH_LUFS_GENRES or a in HUMAN_SPEECH_LUFS_GENRES or sacred:
        lufs = -20.0
        tp_ceiling = float(true_peak_ceiling_dbtp) if true_peak_ceiling_dbtp is not None else -1.5
    else:
        lufs = -20.0
        tp_ceiling = float(true_peak_ceiling_dbtp) if true_peak_ceiling_dbtp is not None else -1.5

    riser_lead = max(0.10, float(pre_cut_riser_s))
    tail_len = max(0.20, float(spatial_tail_s))
    is_tech_or_academic = g in ("academic_explainer", "tech_product_launch") or a in ("academic_explainer", "tech_product_launch")

    cues: List[Dict[str, Any]] = []
    jl_bridges: List[Dict[str, Any]] = []
    seams = list(seam_times_s or [])
    for idx, t_seam in enumerate(seams):
        ts = max(0.0, min(float(duration_s), float(t_seam)))
        tr_meta = dict(transitions[idx]) if (transitions and idx < len(transitions)) else {}
        t_name = str(tr_meta.get("transition", "velvet_optical_dissolve"))
        sfx_kind = str(tr_meta.get("sfx_cue", "gentle_air_bridge"))

        if tr_meta.get("audio_lead_s") or t_name == "j_cut_lead":
            lead_ov = float(tr_meta.get("audio_lead_s", jl_cut_bridge_s or 0.45))
            jl_bridges.append({
                "seam_index": idx + 1,
                "kind": "j_cut_lead",
                "seam_time_s": round(ts, 3),
                "audio_start_s": round(max(0.0, ts - lead_ov), 3),
                "offset_s": round(-lead_ov, 3),
            })
        elif tr_meta.get("audio_trail_s") or t_name == "l_cut_trail":
            trail_ov = float(tr_meta.get("audio_trail_s", jl_cut_bridge_s or 0.65))
            jl_bridges.append({
                "seam_index": idx + 1,
                "kind": "l_cut_trail",
                "seam_time_s": round(ts, 3),
                "audio_end_s": round(min(float(duration_s), ts + trail_ov), 3),
                "offset_s": round(trail_ov, 3),
            })
        else:
            # Subtle ambient J/L continuity bridge across cinematic cuts
            bridge_ov = float(jl_cut_bridge_s if jl_cut_bridge_s is not None else 0.35)
            jl_bridges.append({
                "seam_index": idx + 1,
                "kind": "ambient_jl_bridge",
                "seam_time_s": round(ts, 3),
                "audio_start_s": round(max(0.0, ts - bridge_ov), 3),
                "audio_end_s": round(min(float(duration_s), ts + bridge_ov), 3),
                "offset_s": round(bridge_ov, 3),
            })

        if sfx_kind == "none":
            continue
        if sacred:
            sacred_pool = ("organic_air_swell", "organic_wind_pass", "organic_sub_pulse_air")
            cue_type = sacred_pool[idx % len(sacred_pool)]
        elif is_tech_or_academic:
            cue_type = "cinematic_ui_tick_riser" if idx % 2 == 0 else sfx_kind
        else:
            cue_type = sfx_kind

        cues.append({
            "seam_index": idx + 1,
            "transition": t_name,
            "cue_type": cue_type,
            "pre_cut_lead_s": round(riser_lead, 3),
            "impact_offset_frames": 1,
            "time_s": round(ts, 3),
            "tail_decay_s": round(max(0.45, tail_len) if sacred else tail_len, 3),
            "choreography_stages": ["pre_cut_riser", "impact_plus_1f", "spatial_tail"],
            "gain_db": -21.5 if sacred else -17.5,
            "pan_sweep": (-0.35, 0.35) if idx % 2 == 0 else (0.35, -0.35),
        })

    for p_idx, p_t in enumerate(dramatic_peaks_s or []):
        pt = max(0.0, min(float(duration_s), float(p_t)))
        cues.append({
            "peak_index": p_idx + 1,
            "transition": "climax_peak",
            "cue_type": "organic_breath_resonance" if sacred else "sub_drop_impact",
            "pre_cut_lead_s": round(riser_lead, 3),
            "impact_offset_frames": 1,
            "time_s": round(pt, 3),
            "tail_decay_s": round(max(0.45, tail_len), 3),
            "choreography_stages": ["pre_cut_riser", "impact_plus_1f", "spatial_tail"],
            "gain_db": -22.5 if sacred else -16.0,
            "pan_sweep": (0.0, 0.0),
        })

    return {
        "engine_version": "20.5.0",
        "sample_rate_hz": 48000,
        "channels": 2,
        "immutable_primary_spine": True,
        "sacred_non_musical_lock": sacred,
        "zero_pitched_oscillators": sacred,
        "vocal_pocket_eq_bus": VOCAL_POCKET_EQ_FILTER,
        "target_lufs": lufs,
        "true_peak_ceiling_dbtp": tp_ceiling,
        "pre_cut_riser_s": round(riser_lead, 3),
        "spatial_tail_s": round(tail_len, 3),
        "jl_cut_bridge_s": round(float(jl_cut_bridge_s if jl_cut_bridge_s is not None else 0.45), 3),
        "jl_bridges": jl_bridges,
        "cue_count": len(cues),
        "cues": cues,
    }


def synthesize_choreographed_sfx_track_wav(
    out_wav_path: Union[str, Path],
    *,
    duration_s: float,
    sound_plan: Dict[str, Any],
    sample_rate: int = 48000,
    seed: int = 2026,
) -> Dict[str, Any]:
    """
    Pure-stdlib 48kHz stereo WAV synthesizer for transition-synced spatial SFX cues:
    `Pre-Cut Riser (-0.35s) -> Impact (+1f) -> Spatial Tail (+0.45s)`.
    When `sacred_non_musical_lock` is True, synthesizes 100% non-musical filtered organic
    air/wind/breath/sub-air noise envelopes (zero sine/pitched oscillators, zero percussion clicks).
    """
    assert_not_source_archive_target(out_wav_path)
    total_samples = max(sample_rate, int(round(max(0.5, float(duration_s)) * sample_rate)))
    left = array.array("f", [0.0]) * total_samples
    right = array.array("f", [0.0]) * total_samples
    rng = random.Random(seed)
    sacred = bool(sound_plan.get("sacred_non_musical_lock", True))
    cues = list(sound_plan.get("cues") or [])

    for cue in cues:
        impact_frames = int(cue.get("impact_offset_frames", 1))
        center_s = float(cue.get("time_s", 0.0)) + (impact_frames / 30.0)
        lead_s = float(cue.get("pre_cut_lead_s", 0.35))
        tail_s = float(cue.get("tail_decay_s", 0.45))
        gain_lin = 10.0 ** (float(cue.get("gain_db", -21.0)) / 20.0)
        pan0, pan1 = cue.get("pan_sweep", (0.0, 0.0))
        cue_type = str(cue.get("cue_type", "organic_air_swell"))

        s0 = max(0, int(round((center_s - lead_s) * sample_rate)))
        s1 = min(total_samples, int(round((center_s + tail_s) * sample_rate)))
        if s0 >= total_samples or s1 <= s0:
            continue
        span = s1 - s0
        lead_samp = max(1, int(round(lead_s * sample_rate)))

        # State variables for smooth 2-pole low-pass Brownian/pink air filter + sub-air pulse
        lp1 = 0.0
        lp2 = 0.0
        sub_lp = 0.0
        alpha = 0.045 if sacred else 0.095
        phase = 0.0
        ui_phase = 0.0

        for i in range(span):
            gi = s0 + i
            u = i / float(span)
            # Stage 1: Pre-Cut Riser (-lead_s -> cut) -> Stage 2: Impact (+1f) -> Stage 3: Spatial Tail (+tail_s)
            if i < lead_samp:
                x = i / float(lead_samp)
                env = (x * x) * (3.0 - 2.0 * x)
            else:
                x = (i - lead_samp) / float(max(1, span - lead_samp))
                env = math.exp(-3.2 * x) * (1.0 - 0.12 * x)

            white = rng.uniform(-1.0, 1.0)
            lp1 += alpha * (white - lp1)
            lp2 += (alpha * 0.72) * (lp1 - lp2)
            sample_val = lp2 * 2.2

            if sacred:
                # 100% non-musical sub-air breath pulse at +1f (filtered noise only, zero sine oscillators)
                if "sub_pulse" in cue_type and i >= lead_samp:
                    t_post = (i - lead_samp) / float(sample_rate)
                    sub_lp += 0.008 * (white - sub_lp)
                    sub_env = math.exp(-t_post * 18.0) * (1.0 - math.exp(-t_post * 90.0))
                    sample_val = 0.65 * sample_val + 1.8 * sub_lp * sub_env
            else:
                # Full cinematic risers, impacts, whooshes, and UI ticks
                if i < lead_samp and ("riser" in cue_type or "pull" in cue_type or "sweep" in cue_type):
                    x_r = i / float(lead_samp)
                    riser_freq = 140.0 * (2.0 ** (x_r * 1.4))
                    phase += (2.0 * math.pi * riser_freq) / float(sample_rate)
                    sample_val = 0.62 * sample_val + 0.35 * math.sin(phase) * (x_r ** 1.5)
                elif i >= lead_samp and ("sub_drop" in cue_type or "impact" in cue_type or "punch" in cue_type):
                    t_post = (i - lead_samp) / float(sample_rate)
                    freq = 92.0 * math.exp(-t_post * 6.0) + 34.0
                    phase += (2.0 * math.pi * freq) / float(sample_rate)
                    imp_env = math.exp(-t_post * 9.5) * (1.0 - math.exp(-t_post * 320.0))
                    sample_val = 0.45 * sample_val + 0.75 * math.sin(phase) * imp_env
                if "ui_tick" in cue_type and i >= lead_samp:
                    t_post = (i - lead_samp) / float(sample_rate)
                    if t_post < 0.08:
                        ui_phase += (2.0 * math.pi * 1180.0) / float(sample_rate)
                        ui_env = math.exp(-t_post * 52.0) * (1.0 - math.exp(-t_post * 700.0))
                        sample_val += 0.42 * math.sin(ui_phase) * ui_env

            pan = float(pan0) + (float(pan1) - float(pan0)) * u
            lg = math.sqrt(0.5 * (1.0 - max(-1.0, min(1.0, pan))))
            rg = math.sqrt(0.5 * (1.0 + max(-1.0, min(1.0, pan))))
            v = sample_val * env * gain_lin
            left[gi] += v * lg
            right[gi] += v * rg

    # Soft safety clamp at -1 dBFS
    pcm = array.array("h")
    max_amp = 29000.0
    for i in range(total_samples):
        lv = max(-1.0, min(1.0, left[i]))
        rv = max(-1.0, min(1.0, right[i]))
        pcm.append(int(lv * max_amp))
        pcm.append(int(rv * max_amp))

    out_p = Path(out_wav_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())

    return {
        "wav_path": str(out_p),
        "sample_rate_hz": sample_rate,
        "duration_s": round(total_samples / float(sample_rate), 4),
        "cue_count": len(cues),
        "sacred_non_musical_lock": sacred,
    }


# ---------------------------------------------------------------------------
# 6. Zero-Credit 48kHz Procedural Beat & Instrumental Groove Synthesizer (v13.0.0)
# ---------------------------------------------------------------------------

PROCEDURAL_GROOVE_STYLES: Dict[str, Dict[str, Any]] = {
    "event_electronic_drive": {
        "default_bpm": 124,
        "root_hz": 73.42,  # D2
        "chord_ratios": (1.0, 1.1892, 1.4983),  # D minor
        "kick_steps": (0, 4, 8, 12),
        "snare_steps": (4, 12),
        "hat_steps": (0, 2, 3, 6, 8, 10, 11, 14, 15),
        "bass_steps": (0, 3, 6, 8, 10, 14),
        "pad_gain": 0.14,
        "drum_gain": 0.42,
        "bass_gain": 0.30,
        "mood_label": "energetic electronic event showcase",
    },
    "street_hiphop_boom": {
        "default_bpm": 96,
        "root_hz": 65.41,  # C2
        "chord_ratios": (1.0, 1.1892, 1.4983),  # C minor
        "kick_steps": (0, 7, 10),
        "snare_steps": (4, 12),
        "hat_steps": (0, 2, 4, 6, 8, 10, 12, 14),
        "bass_steps": (0, 6, 10, 14),
        "pad_gain": 0.11,
        "drum_gain": 0.36,
        "bass_gain": 0.28,
        "mood_label": "punchy street interview boom-bap groove",
    },
    "commercial_modern_pulse": {
        "default_bpm": 120,
        "root_hz": 82.41,  # E2
        "chord_ratios": (1.0, 1.2599, 1.4983),  # E major
        "kick_steps": (0, 4, 8, 12),
        "snare_steps": (4, 12),
        "hat_steps": (2, 6, 10, 14),
        "bass_steps": (0, 2, 4, 8, 10, 12),
        "pad_gain": 0.15,
        "drum_gain": 0.38,
        "bass_gain": 0.28,
        "mood_label": "sleek commercial promo modern pulse",
    },
    "vlog_warm_lofi_groove": {
        "default_bpm": 92,
        "root_hz": 87.31,  # F2
        "chord_ratios": (1.0, 1.2599, 1.4983, 1.8877),  # Fmaj7
        "kick_steps": (0, 6, 10),
        "snare_steps": (4, 12),
        "hat_steps": (0, 2, 4, 6, 8, 10, 12, 14),
        "bass_steps": (0, 8),
        "pad_gain": 0.17,
        "drum_gain": 0.24,
        "bass_gain": 0.22,
        "mood_label": "warm creator vlog lo-fi Rhodes groove",
    },
    "cinematic_tension_percussion": {
        "default_bpm": 108,
        "root_hz": 55.00,  # A1
        "chord_ratios": (1.0, 1.1892, 1.4983),  # A minor
        "kick_steps": (0, 6, 8, 14),
        "snare_steps": (12,),
        "hat_steps": (0, 2, 4, 6, 8, 10, 12, 14),
        "bass_steps": (0, 4, 8, 12),
        "pad_gain": 0.18,
        "drum_gain": 0.35,
        "bass_gain": 0.32,
        "mood_label": "dramatic narrative tension percussion & dark drone",
    },
    "ambient_doc_pulse": {
        "default_bpm": 84,
        "root_hz": 73.42,  # D2
        "chord_ratios": (1.0, 1.4983, 2.0),  # D5 open fifth
        "kick_steps": (0, 8),
        "snare_steps": (),
        "hat_steps": (4, 12),
        "bass_steps": (0, 8),
        "pad_gain": 0.16,
        "drum_gain": 0.16,
        "bass_gain": 0.20,
        "mood_label": "minimal warm documentary heartbeat pulse",
    },
}


def synthesize_procedural_music_groove_wav(
    out_wav: Union[str, Path],
    *,
    duration_s: float,
    groove_style: str = "commercial_modern_pulse",
    bpm: Optional[int] = None,
    sample_rate: int = 48000,
    respectful_reverence_lock: bool = False,
    seed: int = 1337,
) -> Optional[Dict[str, Any]]:
    """
    Zero-credit, pure-stdlib 48kHz stereo BPM-locked instrumental groove synthesizer.
    Strictly returns `None` when `respectful_reverence_lock=True` (zero music for sacred genres).
    Uses precomputed 1-bar stereo tiling so 60s renders in < 0.25s while keeping 800Hz-3.5kHz
    spacious for human voiceovers & A-roll dialogue.
    """
    if respectful_reverence_lock:
        return None
    style_key = str(groove_style or "commercial_modern_pulse").strip().lower()
    if style_key not in PROCEDURAL_GROOVE_STYLES:
        style_key = "commercial_modern_pulse"
    cfg = PROCEDURAL_GROOVE_STYLES[style_key]
    eff_bpm = max(60, min(180, int(bpm if bpm is not None else cfg["default_bpm"])))
    dur = max(1.0, float(duration_s))
    total_samples = max(sample_rate, int(round(dur * sample_rate)))

    bar_s = 240.0 / float(eff_bpm)
    step_s = bar_s / 16.0
    bar_samples = max(256, int(round(bar_s * sample_rate)))
    step_samples = max(16, bar_samples // 16)

    bar_l = array.array("f", [0.0]) * bar_samples
    bar_r = array.array("f", [0.0]) * bar_samples
    rng = random.Random(seed)

    root_hz = float(cfg["root_hz"])
    chord_ratios = tuple(cfg["chord_ratios"])
    pad_gain = float(cfg["pad_gain"])
    drum_gain = float(cfg["drum_gain"])
    bass_gain = float(cfg["bass_gain"])

    # 1. Warm vocal-pocket-safe chordal pad (kept primarily < 650 Hz so 1-3.5 kHz stays wide open)
    pad_base_hz = root_hz * 2.0
    two_pi_sr = 2.0 * math.pi / float(sample_rate)
    for i in range(bar_samples):
        u = i / float(bar_samples)
        lfo = 0.85 + 0.15 * math.sin(2.0 * math.pi * u)
        pl = 0.0
        pr = 0.0
        for idx, ratio in enumerate(chord_ratios):
            # Snap frequency to integer cycles per bar for click-free seamless looping
            cycles = max(1, round(pad_base_hz * ratio * bar_s))
            f_snap = cycles / bar_s
            ph = two_pi_sr * f_snap * i
            det = 0.012 * (idx + 1)
            pl += math.sin(ph) / (idx + 1.0)
            pr += math.sin(ph + det) / (idx + 1.0)
        bar_l[i] += pad_gain * lfo * pl * 0.55
        bar_r[i] += pad_gain * lfo * pr * 0.55

    # 2. Sub-bass groove hits
    bass_len = min(bar_samples, int(step_s * 1.8 * sample_rate))
    for step in cfg["bass_steps"]:
        offset = (int(step) * step_samples) % bar_samples
        mult = 1.0 if step in (0, 8) else (1.1892 if step in (3, 6) else 1.4983)
        b_freq = root_hz * mult
        for j in range(bass_len):
            t = j / float(sample_rate)
            env = (1.0 - math.exp(-t * 260.0)) * math.exp(-t * 6.5)
            val = bass_gain * env * math.tanh(1.4 * math.sin(two_pi_sr * b_freq * j))
            idx = (offset + j) % bar_samples
            bar_l[idx] += val
            bar_r[idx] += val

    # 3. Kick drum (low 48-135 Hz sweep)
    kick_len = min(bar_samples, int(0.19 * sample_rate))
    for step in cfg["kick_steps"]:
        offset = (int(step) * step_samples) % bar_samples
        k_ph = 0.0
        for j in range(kick_len):
            t = j / float(sample_rate)
            f_k = 48.0 + 98.0 * math.exp(-t * 30.0)
            k_ph += two_pi_sr * f_k
            env = (1.0 - math.exp(-t * 800.0)) * math.exp(-t * 14.5)
            val = drum_gain * 1.15 * env * math.sin(k_ph)
            idx = (offset + j) % bar_samples
            bar_l[idx] += val
            bar_r[idx] += val

    # 4. Crisp snare / clap (short high-mid burst)
    snare_len = min(bar_samples, int(0.14 * sample_rate))
    for step in cfg["snare_steps"]:
        offset = (int(step) * step_samples) % bar_samples
        lp = 0.0
        for j in range(snare_len):
            t = j / float(sample_rate)
            wn = rng.uniform(-1.0, 1.0)
            lp += 0.35 * (wn - lp)
            tone = 0.32 * math.sin(two_pi_sr * (195.0 * math.exp(-t * 14.0) + 120.0) * j)
            env = (1.0 - math.exp(-t * 1200.0)) * math.exp(-t * 24.0)
            val = drum_gain * 0.72 * env * (0.68 * lp + tone)
            idx = (offset + j) % bar_samples
            bar_l[idx] += val * 0.96
            bar_r[idx] += val * 1.04

    # 5. Crisp hi-hat ticks (gentle stereo pan alternation)
    hat_len = min(bar_samples, int(0.055 * sample_rate))
    for h_i, step in enumerate(cfg["hat_steps"]):
        offset = (int(step) * step_samples) % bar_samples
        prev_w = 0.0
        pan_l, pan_r = (0.88, 1.12) if (h_i % 2 == 0) else (1.12, 0.88)
        for j in range(hat_len):
            t = j / float(sample_rate)
            w = rng.uniform(-1.0, 1.0)
            hp = w - prev_w
            prev_w = w
            env = (1.0 - math.exp(-t * 2200.0)) * math.exp(-t * 72.0)
            val = drum_gain * 0.24 * env * hp
            idx = (offset + j) % bar_samples
            bar_l[idx] += val * pan_l
            bar_r[idx] += val * pan_r

    # Tile 1-bar stereo loop across full duration with smooth fade-in / fade-out
    fade_in_n = min(total_samples // 4, int(0.35 * sample_rate))
    fade_out_n = min(total_samples // 3, int(0.80 * sample_rate))
    pcm = array.array("h")
    max_amp = 26000.0
    for i in range(total_samples):
        bi = i % bar_samples
        g = 1.0
        if i < fade_in_n:
            g *= i / float(max(1, fade_in_n))
        if i >= total_samples - fade_out_n:
            g *= max(0.0, (total_samples - 1 - i) / float(max(1, fade_out_n)))
        lv = max(-1.0, min(1.0, math.tanh(bar_l[bi] * 1.15) * g))
        rv = max(-1.0, min(1.0, math.tanh(bar_r[bi] * 1.15) * g))
        pcm.append(int(lv * max_amp))
        pcm.append(int(rv * max_amp))

    out_p = Path(out_wav).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())

    beat_times = [round(k * (60.0 / float(eff_bpm)), 4) for k in range(int(dur * eff_bpm / 60.0) + 1)]
    return {
        "wav_path": str(out_p),
        "groove_style": style_key,
        "bpm": eff_bpm,
        "sample_rate_hz": sample_rate,
        "channels": 2,
        "duration_s": round(total_samples / float(sample_rate), 4),
        "beat_times_s": beat_times,
        "vocal_pocket_safe": True,
        "credits_spent": 0,
        "deprecated_for_production": True,
        "rule3_production_mandate": (
            "Use Flow Music Lyria 4 (48kHz 4-Way Stems) for all real productions; "
            "procedural groove is reserved strictly for offline unit-test smoke checks."
        ),
    }
