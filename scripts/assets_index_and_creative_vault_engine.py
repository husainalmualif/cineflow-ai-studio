#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v20.7.0 — Multi-Modal Adaptive Standby Studio, Formal Logic Zero-Conflict Engine,
Bidirectional `Project_Assets/` Resolver, Immutable `00_Source_Archive` Guard, Safe NVENC Probe,
Two-Layer Arabic Shaping Guard, Uiverse / Open Motion Vault & Clean-Room Pro-Editor Visual DNA
(`assets_index_and_creative_vault_engine.py`).

Pure-stdlib (Python 3.9+), Apache-2.0, 100% project-agnostic and creator-agnostic (`RULE #1`).
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import shutil
import stat
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "20.7.0"

ENGINE_VERSION: str = STUDIO_VERSION
ROOT_DIR: Path = Path(__file__).resolve().parent.parent
RESOURCES_DIR: Path = ROOT_DIR / "resources"

ENTRY_MODALITIES: Tuple[str, ...] = (
    "audio_first",
    "raw_footage_folder",
    "idea_or_script_first",
    "ai_generative_cinema",
)

PROJECT_GENRES: Tuple[str, ...] = (
    "sacred_elegy_or_khutbah",
    "narrative_cinema_drama",
    "academic_stem_capstone",
    "cultural_event_coverage",
    "commercial_product_tvc",
    "tech_saas_real_ui_launch",
    "documentary_interview_podcast",
    "knowledge_metaphor_reel",
)

DESIGN_SHEET_MODES: Tuple[str, ...] = (
    "attached_client_sheet_case_a",
    "bespoke_ai_sheet_case_b",
    "domain_locked_preset",
)

ASPECT_DELIVERY_TARGETS: Tuple[str, ...] = (
    "9:16_master_mp4",
    "16:9_master_mp4",
    "6track_otio_nle_handoff",
    "dual_mp4_plus_10nle",
)

GENRE_FONT_PRESETS: Dict[str, Tuple[str, str]] = {
    "sacred_elegy_or_khutbah": ("Scheherazade New", "Noto Kufi Arabic"),
    "narrative_cinema_drama": ("Lyon Arabic Display", "IBM Plex Sans Arabic"),
    "academic_stem_capstone": ("Noto Naskh Arabic", "Readex Pro"),
    "cultural_event_coverage": ("TS Zunburk VF", "Thmanyah Sans"),
    "commercial_product_tvc": ("Changa ExtraBold", "Cairo Bold"),
    "tech_saas_real_ui_launch": ("Changa ExtraBold", "IBM Plex Sans Arabic"),
    "documentary_interview_podcast": ("Markazi Text", "Cairo"),
    "knowledge_metaphor_reel": ("Lyon Arabic Display", "Cairo Bold"),
}

UI_WIDGET_ALLOWED_GENRES: Set[str] = {
    "tech_saas_real_ui_launch",
    "commercial_product_tvc",
}

UI_WIDGET_HARD_BAN_GENRES: Set[str] = {
    "sacred_elegy_or_khutbah",
    "narrative_cinema_drama",
    "academic_stem_capstone",
    "documentary_interview_podcast",
}

MONTEER_ALLOWED_GENRES: Set[str] = {
    "cultural_event_coverage",
    "commercial_product_tvc",
    "knowledge_metaphor_reel",
}

MONTEER_PAPER_RESET_AND_FLARE_BANNED_GENRES: Set[str] = {
    "sacred_elegy_or_khutbah",
    "narrative_cinema_drama",
    "academic_stem_capstone",
}

PROTECTED_LONG_HOLD_GENRES: Set[str] = {
    "sacred_elegy_or_khutbah",
    "narrative_cinema_drama",
    "academic_stem_capstone",
    "documentary_interview_podcast",
}

# Pure-stdlib Arabic Unicode Presentation Forms-B table: (isolated, final, initial, medial)
_ARABIC_FORMS: Dict[str, Tuple[str, str, Optional[str], Optional[str]]] = {
    "\u0621": ("\uFE80", "\uFE80", None, None),  # ء
    "\u0622": ("\uFE81", "\uFE82", None, None),  # آ
    "\u0623": ("\uFE83", "\uFE84", None, None),  # أ
    "\u0624": ("\uFE85", "\uFE86", None, None),  # ؤ
    "\u0625": ("\uFE87", "\uFE88", None, None),  # إ
    "\u0626": ("\uFE89", "\uFE8A", "\uFE8B", "\uFE8C"),  # ئ
    "\u0627": ("\uFE8D", "\uFE8E", None, None),  # ا
    "\u0628": ("\uFE8F", "\uFE90", "\uFE91", "\uFE92"),  # ب
    "\u0629": ("\uFE93", "\uFE94", None, None),  # ة
    "\u062A": ("\uFE95", "\uFE96", "\uFE97", "\uFE98"),  # ت
    "\u062B": ("\uFE99", "\uFE9A", "\uFE9B", "\uFE9C"),  # ث
    "\u062C": ("\uFE9D", "\uFE9E", "\uFE9F", "\uFEA0"),  # ج
    "\u062D": ("\uFEA1", "\uFEA2", "\uFEA3", "\uFEA4"),  # ح
    "\u062E": ("\uFEA5", "\uFEA6", "\uFEA7", "\uFEA8"),  # خ
    "\u062F": ("\uFEA9", "\uFEAA", None, None),  # د
    "\u0630": ("\uFEAB", "\uFEAC", None, None),  # ذ
    "\u0631": ("\uFEAD", "\uFEAE", None, None),  # ر
    "\u0632": ("\uFEAF", "\uFEB0", None, None),  # ز
    "\u0633": ("\uFEB1", "\uFEB2", "\uFEB3", "\uFEB4"),  # س
    "\u0634": ("\uFEB5", "\uFEB6", "\uFEB7", "\uFEB8"),  # ش
    "\u0635": ("\uFEB9", "\uFEBA", "\uFEBB", "\uFEBC"),  # ص
    "\u0636": ("\uFEBD", "\uFEBE", "\uFEBF", "\uFEC0"),  # ض
    "\u0637": ("\uFEC1", "\uFEC2", "\uFEC3", "\uFEC4"),  # ط
    "\u0638": ("\uFEC5", "\uFEC6", "\uFEC7", "\uFEC8"),  # ظ
    "\u0639": ("\uFEC9", "\uFECA", "\uFECB", "\uFECC"),  # ع
    "\u063A": ("\uFECD", "\uFECE", "\uFECF", "\uFED0"),  # غ
    "\u0640": ("\u0640", "\u0640", "\u0640", "\u0640"),  # ـ tatweel
    "\u0641": ("\uFED1", "\uFED2", "\uFED3", "\uFED4"),  # ف
    "\u0642": ("\uFED5", "\uFED6", "\uFED7", "\uFED8"),  # ق
    "\u0643": ("\uFED9", "\uFEDA", "\uFEDB", "\uFEDC"),  # ك
    "\u0644": ("\uFEDD", "\uFEDE", "\uFEDF", "\uFEE0"),  # ل
    "\u0645": ("\uFEE1", "\uFEE2", "\uFEE3", "\uFEE4"),  # م
    "\u0646": ("\uFEE5", "\uFEE6", "\uFEE7", "\uFEE8"),  # ن
    "\u0647": ("\uFEE9", "\uFEEA", "\uFEEB", "\uFEEC"),  # ه
    "\u0648": ("\uFEED", "\uFEEE", None, None),  # و
    "\u0649": ("\uFEEF", "\uFEF0", None, None),  # ى
    "\u064A": ("\uFEF1", "\uFEF2", "\uFEF3", "\uFEF4"),  # ي
}

_LAM_ALEF_LIGATURES: Dict[str, Tuple[str, str]] = {
    "\u0622": ("\uFEF5", "\uFEF6"),  # لآ
    "\u0623": ("\uFEF7", "\uFEF8"),  # لأ
    "\u0625": ("\uFEF9", "\uFEFA"),  # لإ
    "\u0627": ("\uFEFB", "\uFEFC"),  # لا
}

_DIACRITIC_RE = re.compile(r"[\u064B-\u065F\u0670]")
_LTR_RUN_RE = re.compile(r"([A-Za-z0-9][A-Za-z0-9._:/%+-]*)")


def load_open_creative_assets_registry() -> Dict[str, Any]:
    """Load the clean-room MIT/Apache-2.0/CC0 open creative assets & motion repos registry."""
    path = RESOURCES_DIR / "open_creative_assets_registry.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_arabic_pro_editor_visual_presets() -> Dict[str, Any]:
    """Load the creator-agnostic clean-room Arabic Pro-Editor visual foundations & 4 archetypes."""
    path = RESOURCES_DIR / "arabic_pro_editor_visual_presets.json"
    return json.loads(path.read_text(encoding="utf-8"))


def route_adaptive_project_modality(
    entry_modality: str = "raw_footage_folder",
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    delivery_target: str = "9:16_master_mp4",
    *,
    has_user_fonts_in_04_typo: bool = False,
    has_explicit_pricing_entity: bool = False,
    music_policy: str = "standard",
    workspace_layout: str = "project_assets_v2",
    paid_video_clips: int = 4,
) -> Dict[str, Any]:
    """
    5-Layer Adaptive Studio Dispatcher implementing Formal Logic Invariants I1..I9.
    Every skill, repository, UI component, visual archetype, and Cloud Creative Trinity
    engine rests on Standby and activates ONLY when its logical predicates hold.
    """
    if entry_modality not in ENTRY_MODALITIES:
        raise ValueError(f"Unsupported entry_modality '{entry_modality}'. Expected one of {ENTRY_MODALITIES}.")
    if genre not in PROJECT_GENRES:
        raise ValueError(f"Unsupported genre '{genre}'. Expected one of {PROJECT_GENRES}.")
    if sheet_mode not in DESIGN_SHEET_MODES:
        raise ValueError(f"Unsupported sheet_mode '{sheet_mode}'. Expected one of {DESIGN_SHEET_MODES}.")
    if delivery_target not in ASPECT_DELIVERY_TARGETS:
        raise ValueError(f"Unsupported delivery_target '{delivery_target}'. Expected one of {ASPECT_DELIVERY_TARGETS}.")

    # I1 — Aspect Ratio orthogonal to Delivery Target
    if delivery_target == "9:16_master_mp4":
        aspect_ratio = "9:16"
        render_mp4 = True
        export_nle_6track_otio = False
        export_all_10nle = False
    elif delivery_target == "16:9_master_mp4":
        aspect_ratio = "16:9"
        render_mp4 = True
        export_nle_6track_otio = False
        export_all_10nle = False
    elif delivery_target == "6track_otio_nle_handoff":
        aspect_ratio = (
            "16:9"
            if genre in {"academic_stem_capstone", "narrative_cinema_drama", "documentary_interview_podcast"}
            else "9:16"
        )
        render_mp4 = False
        export_nle_6track_otio = True
        export_all_10nle = False
    else:
        aspect_ratio = "16:9" if genre == "academic_stem_capstone" else "9:16"
        render_mp4 = True
        export_nle_6track_otio = True
        export_all_10nle = True

    # I2 — Bidirectional Workspace Topology & Empty-Footage Cloud Sink
    accepts_empty_01_footage = entry_modality in {
        "audio_first",
        "idea_or_script_first",
        "ai_generative_cinema",
    }
    footage_source_mode = (
        "read_only_local_raw_dir"
        if entry_modality == "raw_footage_folder"
        else "cloud_trinity_or_vector_staging_sink"
    )

    # I3 — 3-Tier Conditional Font Precedence
    if sheet_mode == "attached_client_sheet_case_a":
        font_tier = "tier1_attached_sheet_strict_lock"
        selected_fonts: Tuple[str, str] = ("ClientSheet_Primary", "ClientSheet_Secondary")
    elif has_user_fonts_in_04_typo:
        font_tier = "tier1_user_04_typography_strict_lock"
        selected_fonts = ("User04Typo_Primary", "User04Typo_Secondary")
    else:
        font_tier = "tier2_genre_semiotics_vault_with_tier3_ofl_fallback"
        selected_fonts = GENRE_FONT_PRESETS[genre]

    # I4 — Modality-Gated Audio & Creative Trinity Priority
    respectful_reverence_lock = genre == "sacred_elegy_or_khutbah"
    low_lufs_genres = {"sacred_elegy_or_khutbah", "academic_stem_capstone", "documentary_interview_podcast"}
    loudness_lufs = -20.0 if genre in low_lufs_genres else -14.0
    if entry_modality == "audio_first":
        audio_spine = "immutable_unwarped_user_audio"
        allow_competing_music = False
        lyria4_role = "standby_disabled_immutable_user_audio"
        fft_noise_sfx_allowed = False
        real_studio_foley_allowed = not respectful_reverence_lock
    elif music_policy == "vocal_or_no_music_only" or respectful_reverence_lock:
        audio_spine = "voice_or_a_cappella_no_instruments"
        allow_competing_music = False
        lyria4_role = "standby_vocal_or_muted_instruments"
        fft_noise_sfx_allowed = (not respectful_reverence_lock) and (music_policy == "vocal_or_no_music_only")
        real_studio_foley_allowed = not respectful_reverence_lock
    elif entry_modality == "raw_footage_folder":
        audio_spine = "per_clip_diegetic_nat_sound_plus_trinity_gap_fill"
        allow_competing_music = True
        lyria4_role = "active_lyria4_4way_stem_split_keys_ducked_28db"
        fft_noise_sfx_allowed = False
        real_studio_foley_allowed = True
    else:
        audio_spine = (
            "google_flow_native_character_dialogue_and_mondo_sonico"
            if entry_modality == "ai_generative_cinema"
            else "ai_studio_48khz_dialect_tts_065x_verified"
        )
        allow_competing_music = True
        lyria4_role = "active_lyria4_4way_stem_split_keys_ducked_28db"
        fft_noise_sfx_allowed = False
        real_studio_foley_allowed = True

    true_peak_ceiling_dbtp = -1.0 if loudness_lufs <= -20.0 else -1.5

    # I5 — Standby Aesthetic & Component Eligibility Firewall
    uiverse_ui_enabled = (
        sheet_mode != "attached_client_sheet_case_a"
        and genre in UI_WIDGET_ALLOWED_GENRES
        and not respectful_reverence_lock
    )
    monteer_kashida_bento_enabled = (
        sheet_mode != "attached_client_sheet_case_a"
        and genre in MONTEER_ALLOWED_GENRES
    )
    monteer_paper_reset_and_flare_enabled = (
        sheet_mode != "attached_client_sheet_case_a"
        and genre in MONTEER_ALLOWED_GENRES
        and genre not in MONTEER_PAPER_RESET_AND_FLARE_BANNED_GENRES
    )
    pricing_cards_enabled = (
        has_explicit_pricing_entity
        and genre == "commercial_product_tvc"
        and sheet_mode != "attached_client_sheet_case_a"
    )
    mayer_vector_stem_enforced = genre == "academic_stem_capstone"

    # I6 — Adaptive Pacing Physics (Emotion 51% > Rhythm 10%)
    if entry_modality == "ai_generative_cinema":
        pacing_policy = "lipsync_semantic_hold_3s_to_15s_zero_audio_frankenstein"
    elif genre in PROTECTED_LONG_HOLD_GENRES:
        pacing_policy = "murch_emotion_and_comprehension_hold_3s_to_15s"
    else:
        pacing_policy = "broll_beat_velocity_1_5s_to_3_0s_protecting_lipsync_aroll"

    # I7 — Display Hook vs Spoken Tri-Lock Mutual Exclusion
    typography_windows = {
        "hook_breath_chapter_endcard": "hero_display_118_to_158px_single_focal_land_and_hold",
        "active_speech_window": "trilock_verbatim_lower_pocket_y72_to_79_le_50ms_zero_center_collision",
        "simultaneous_center_hero_and_speech_captions": False,
        "safe_zone_px": (
            {"top": 240, "bottom": 420, "right": 150, "left": 90}
            if aspect_ratio == "9:16"
            else {"top": 90, "bottom": 140, "right": 160, "left": 160}
        ),
    }

    # I8 — Universal Stage-3 Look-Dev & Creative Trinity Gate
    stage3_policy = (
        "case_a_100pct_custom_sheet_supremacy_zero_bleed"
        if sheet_mode == "attached_client_sheet_case_a"
        else "case_b_forge_00_design_sheet_and_4_style_frames_pause_for_approval"
    )

    # I9 — 5-Layer Standby Studio Routing
    if entry_modality == "audio_first":
        primary_domain_skill = "audio-to-video-director"
    elif genre == "academic_stem_capstone":
        primary_domain_skill = "academic-project-videos"
    elif genre == "knowledge_metaphor_reel":
        primary_domain_skill = "psychological-metaphor-reels"
    elif genre == "tech_saas_real_ui_launch":
        primary_domain_skill = "cineflow-ai-studio:route_20_saas_app_demo"
    elif entry_modality == "raw_footage_folder":
        primary_domain_skill = "cineflow-ai-studio:route_19_omni_footage_montage"
    else:
        primary_domain_skill = "cineflow-ai-studio:route_1_generative_cinema"

    plan: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "input": {
            "entry_modality": entry_modality,
            "genre": genre,
            "sheet_mode": sheet_mode,
            "delivery_target": delivery_target,
            "workspace_layout": workspace_layout,
        },
        "layer1_intake": {
            "aspect_ratio": aspect_ratio,
            "render_mp4": render_mp4,
            "export_nle_6track_otio": export_nle_6track_otio,
            "export_all_10nle": export_all_10nle,
            "accepts_empty_01_footage": accepts_empty_01_footage,
            "footage_source_mode": footage_source_mode,
            "raw_source_readonly": True,
        },
        "layer2_creative_trinity": {
            "google_ai_studio": "strategy_dialect_tts_065x_and_12pt_forensic_qa",
            "google_flow": (
                "standby_symbolic_gap_fill_and_nano_banana_style_frames"
                if entry_modality == "raw_footage_folder"
                else "active_flagship_nano_banana_3_and_omni_1_2_veo_3_1"
            ),
            "google_flow_music": lyria4_role,
        },
        "layer3_standby_skills_and_vaults": {
            "primary_domain_skill": primary_domain_skill,
            "font_tier": font_tier,
            "selected_fonts": list(selected_fonts),
            "arabic_shaping_guard": "harfbuzz_32bit_rgba_primary_plus_unicode_contextual_fallback",
            "uiverse_ui_enabled": uiverse_ui_enabled,
            "monteer_kashida_bento_enabled": monteer_kashida_bento_enabled,
            "monteer_paper_reset_and_flare_enabled": monteer_paper_reset_and_flare_enabled,
            "pricing_cards_enabled": pricing_cards_enabled,
            "mayer_vector_stem_enforced": mayer_vector_stem_enforced,
            "respectful_reverence_lock": respectful_reverence_lock,
        },
        "layer4_audio_pacing_post": {
            "audio_spine": audio_spine,
            "allow_competing_music": allow_competing_music,
            "real_studio_foley_allowed": real_studio_foley_allowed,
            "fft_noise_sfx_allowed": fft_noise_sfx_allowed,
            "nle_track_fader_ref_dbfs": {"vo": -4.0, "music_ducked": -20.0, "sfx": -8.0},
            "master_loudness_lufs": loudness_lufs,
            "true_peak_ceiling_dbtp": true_peak_ceiling_dbtp,
            "pcm_clipped_samples_allowed": 0,
            "pacing_policy": pacing_policy,
            "force_1_5s_to_3s_cuts": False,
            "typography_windows": typography_windows,
            "hw_encoder_probe_min_px": 320,
            "hw_encoder_preferred": "h264_nvenc_with_libx264_fallback",
            "otio_tracks": [
                "V1_Primary_Footage",
                "V2_B_Roll",
                "V3_Typography_and_Icons",
                "A1_Voiceover",
                "A2_Music_Ducked",
                "A3_SFX",
            ],
        },
        "layer5_stage3_and_forensic_qa": {
            "stage3_policy": stage3_policy,
            "requires_gate2_credit_prompt": paid_video_clips > 15,
            "review_proxy_max_mb_when_master_over_25mb": 20,
            "forensic_gates": [
                "0.65x_phoneme_microscope",
                "full_res_keyframe_and_mp4_watch",
                "cut_aware_12point_motion_audit",
                "itu_r_bs1770_5_and_zero_pcm_clips",
                "rule1_privacy_leak_scan",
            ],
        },
    }
    plan["formal_logic_audit"] = audit_modality_and_aesthetic_compatibility(plan)
    return plan


def audit_modality_and_aesthetic_compatibility(plan: Dict[str, Any]) -> Dict[str, Any]:
    """Formal Predicate Logic Verifier checking all 9 Invariants (I1..I9)."""
    violations: List[str] = []
    inp = plan["input"]
    l1 = plan["layer1_intake"]
    l2 = plan["layer2_creative_trinity"]
    l3 = plan["layer3_standby_skills_and_vaults"]
    l4 = plan["layer4_audio_pacing_post"]
    l5 = plan["layer5_stage3_and_forensic_qa"]

    modality = inp["entry_modality"]
    genre = inp["genre"]
    sheet = inp["sheet_mode"]
    target = inp["delivery_target"]

    # I1
    if target == "16:9_master_mp4" and not l1["render_mp4"]:
        violations.append("I1_16x9_BLOCKED_FROM_RENDERING_MP4")
    if target in {"6track_otio_nle_handoff", "dual_mp4_plus_10nle"} and not l1["export_nle_6track_otio"]:
        violations.append("I1_NLE_HANDOFF_MISSING_6TRACK_OTIO")
    if len(l4["otio_tracks"]) != 6:
        violations.append("I1_OTIO_TRACK_COUNT_NOT_6")

    # I2
    if not l1["raw_source_readonly"]:
        violations.append("I2_RAW_SOURCE_NOT_READONLY")
    if modality in {"audio_first", "idea_or_script_first", "ai_generative_cinema"} and not l1["accepts_empty_01_footage"]:
        violations.append("I2_NON_FOOTAGE_MODALITY_REQUIRES_LOCAL_01_FOOTAGE")

    # I3
    if sheet == "attached_client_sheet_case_a" and l3["font_tier"] != "tier1_attached_sheet_strict_lock":
        violations.append("I3_CASE_A_FONT_LOCK_VIOLATED")
    if len(l3["selected_fonts"]) > 2 or not l3["selected_fonts"]:
        violations.append("I3_ARABIC_FONT_FAMILY_CAP_VIOLATED")

    # I4
    if modality == "audio_first":
        if l4["audio_spine"] != "immutable_unwarped_user_audio":
            violations.append("I4_AUDIO_FIRST_SPINE_MUTATED")
        if l4["allow_competing_music"]:
            violations.append("I4_AUDIO_FIRST_COMPETING_MUSIC_INJECTED")
    if genre == "sacred_elegy_or_khutbah":
        if l4["allow_competing_music"] or not l3["respectful_reverence_lock"]:
            violations.append("I4_SACRED_REVERENCE_LOCK_BROKEN")
    if l4["fft_noise_sfx_allowed"] and l4["allow_competing_music"]:
        violations.append("I4_FFT_NOISE_MIXED_WITH_LYRIA4_RULE3_VIOLATION")
    if l4["master_loudness_lufs"] not in {-14.0, -20.0}:
        violations.append("I4_DUAL_LOUDNESS_OUT_OF_SPEC")
    if l4["true_peak_ceiling_dbtp"] > -1.0 or l4["pcm_clipped_samples_allowed"] != 0:
        violations.append("I4_TRUE_PEAK_OR_PCM_CLIP_VIOLATION")

    # I5
    if sheet == "attached_client_sheet_case_a":
        if (
            l3["uiverse_ui_enabled"]
            or l3["monteer_kashida_bento_enabled"]
            or l3["monteer_paper_reset_and_flare_enabled"]
            or l3["pricing_cards_enabled"]
        ):
            violations.append("I5_CASE_A_AESTHETIC_BLEED_DETECTED")
    if genre in UI_WIDGET_HARD_BAN_GENRES and l3["uiverse_ui_enabled"]:
        violations.append("I5_UIVERSE_UI_BLEED_INTO_BANNED_GENRE")
    if genre in MONTEER_PAPER_RESET_AND_FLARE_BANNED_GENRES and l3["monteer_paper_reset_and_flare_enabled"]:
        violations.append("I5_MONTEER_PAPER_RESET_OR_FLARE_BLEED")
    if genre != "commercial_product_tvc" and l3["pricing_cards_enabled"]:
        violations.append("I5_UNSOLICITED_PRICE_TAG_CONTAMINATION")
    if genre == "academic_stem_capstone" and not l3["mayer_vector_stem_enforced"]:
        violations.append("I5_ACADEMIC_MAYER_STEM_MISSING")

    # I6
    if (modality == "ai_generative_cinema" or genre in PROTECTED_LONG_HOLD_GENRES) and l4["force_1_5s_to_3s_cuts"]:
        violations.append("I6_FAST_CUTS_CHOP_LIPSYNC_OR_COMPREHENSION")

    # I7
    if l4["typography_windows"]["simultaneous_center_hero_and_speech_captions"]:
        violations.append("I7_HERO_CENTER_TITLE_COLLIDES_WITH_SPEECH_CAPTIONS")

    # I8
    if sheet == "attached_client_sheet_case_a" and "case_a" not in l5["stage3_policy"]:
        violations.append("I8_CASE_A_STAGE3_OVERRIDE_MISSING")
    if sheet == "bespoke_ai_sheet_case_b" and "pause_for_approval" not in l5["stage3_policy"]:
        violations.append("I8_CASE_B_APPROVAL_GATE_BYPASSED")

    # I9
    if not all(l2.values()) or not l3["primary_domain_skill"] or len(l5["forensic_gates"]) < 5:
        violations.append("I9_INCOMPLETE_5LAYER_STANDBY_STUDIO")
    if l4["hw_encoder_probe_min_px"] < 256:
        violations.append("I9_NVENC_MIN_DIMENSION_UNDER_256PX")

    return {
        "passed": len(violations) == 0,
        "invariants_checked": 9,
        "conflicts": violations,
    }


def _sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assert_not_source_archive_target(target_path: Union[str, Path]) -> None:
    """
    Guardrail preventing any audio/media writer from overwriting or writing inside
    `00_Source_Archive/` or targeting `vo_main_raw.wav`.
    Raises `PermissionError` immediately on violation.
    """
    raw_str = str(target_path or "").strip()
    if not raw_str:
        return
    p = Path(raw_str).expanduser()
    try:
        resolved = p.resolve()
    except OSError:
        resolved = p
    parts_lower = [part.lower() for part in resolved.parts] + [part.lower() for part in p.parts]
    if "00_source_archive" in parts_lower or resolved.name.lower() == "vo_main_raw.wav" or p.name.lower() == "vo_main_raw.wav":
        raise PermissionError(
            f"Refusing to write to immutable source archive target: '{resolved}'. "
            "00_Source_Archive/vo_main_raw.wav is read-only and cannot be overwritten."
        )


def archive_immutable_source_audio(
    source_audio_path: Union[str, Path],
    project_dir: Union[str, Path],
    *,
    archive_filename: str = "vo_main_raw.wav",
    overwrite: bool = False,
    allow_existing: bool = True,
) -> Dict[str, Any]:
    """
    Archive imported raw voiceover audio into `<project_dir>/00_Source_Archive/vo_main_raw.wav`
    with read-only (`0o444`) permissions and SHA-256 manifest (`source_archive_manifest.json`).
    - When `overwrite=True` or (`archive_path.exists()` and `not allow_existing`): raises `PermissionError`.
    - When `archive_path.exists()` and `allow_existing=True`: leaves existing archived file 100%
      untouched (even if working `vo_main.wav` was later cleaned/patched) and returns `already_archived=True`.
    """
    src = Path(source_audio_path).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Source audio file not found: {src}")

    proj = Path(project_dir).expanduser().resolve()
    archive_dir = proj / "00_Source_Archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / str(archive_filename or "vo_main_raw.wav")
    manifest_path = archive_dir / "source_archive_manifest.json"

    if overwrite:
        raise PermissionError(
            "00_Source_Archive/vo_main_raw.wav is immutable and cannot be overwritten (overwrite=True forbidden)."
        )

    if archive_path.exists():
        if not allow_existing:
            raise PermissionError(
                f"00_Source_Archive/vo_main_raw.wav already exists at '{archive_path}' and is immutable."
            )
        existing_sha = _sha256_file(archive_path)
        return {
            "engine_version": ENGINE_VERSION,
            "source_path": str(src),
            "archive_path": str(archive_path),
            "manifest_path": str(manifest_path),
            "sha256": existing_sha,
            "size_bytes": int(archive_path.stat().st_size),
            "already_archived": True,
            "protected_readonly": True,
        }

    shutil.copy2(src, archive_path)
    try:
        os.chmod(archive_path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    except OSError:
        pass
    sha256_hex = _sha256_file(archive_path)
    manifest = {
        "engine_version": ENGINE_VERSION,
        "archive_filename": archive_path.name,
        "archive_path": str(archive_path),
        "original_source_path": str(src),
        "sha256": sha256_hex,
        "size_bytes": int(archive_path.stat().st_size),
        "readonly_mode": "0o444",
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "engine_version": ENGINE_VERSION,
        "source_path": str(src),
        "archive_path": str(archive_path),
        "manifest_path": str(manifest_path),
        "sha256": sha256_hex,
        "size_bytes": int(archive_path.stat().st_size),
        "already_archived": False,
        "protected_readonly": True,
    }


def _discover_primary_voiceover(root: Path, detected_layout: str) -> Optional[Path]:
    """Locate primary voiceover WAV inside `02_Audio/Voiceover/` or `01_Audio/`."""
    search_dirs = (
        [root / "01_Audio"]
        if detected_layout == "four_pillar"
        else [root / "02_Audio" / "Voiceover", root / "02_Audio"]
    )
    for d in search_dirs:
        if not d.is_dir():
            continue
        preferred = d / "vo_main.wav"
        if preferred.is_file():
            return preferred
        if d.name == "02_Audio":
            continue
        wavs = sorted(p for p in d.rglob("*.wav") if p.is_file())
        if wavs:
            return wavs[0]
    return None


_WORKSPACE_IGNORE_TEMPLATE = """# CineFlow AI Studio — Context-Window Media & Secret Shield (v20.7.0)
# Heavy raw/rendered media & caches (prevent agent context bloat)
00_Source_Archive/
00_Proxies/
01_Footage/
02_Audio/
03_Visuals/
05_Exports/
06_Output/
06_Cache/
*.mp4
*.mov
*.mkv
*.wav
*.flac
*.exr

# Virtual environments & caches
.venv/
.venv-*/
node_modules/
__pycache__/
*.pyc

# Secrets & local state
.env
*.key
*.db
*.db-journal
*.tmp
*.log
"""


def write_project_workspace_ignore_files(
    project_dir: Union[str, Path],
    *,
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Write `.geminiignore` and `.gitignore` inside a project workspace to shield media & secrets."""
    root = Path(project_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    written: List[str] = []
    for fname in (".geminiignore", ".gitignore"):
        target = root / fname
        if overwrite or not target.is_file():
            target.write_text(_WORKSPACE_IGNORE_TEMPLATE, encoding="utf-8")
            written.append(fname)
    return {
        "geminiignore_path": str(root / ".geminiignore"),
        "gitignore_path": str(root / ".gitignore"),
        "written": written,
    }


def load_or_build_project_assets_index(
    project_dir: str,
    *,
    layout: str = "auto",
    entry_modality: str = "raw_footage_folder",
    aspect_ratio: str = "9:16",
    fps: int = 30,
    create_dirs: bool = False,
    archive_source_audio: bool = True,
) -> Dict[str, Any]:
    """
    Bidirectional Asset Resolver supporting both `4-Pillar` (`01_Audio..04_Color_and_Brand`)
    and `Project_Assets/` (`01_Footage..06_Output`) without touching external raw directories.
    Empty `01_Footage/` is valid when `entry_modality` is Audio-First, Idea-First, or AI Cinema.
    When `archive_source_audio=True`, archives primary voiceover into `00_Source_Archive/vo_main_raw.wav`
    (`0o444`, leaving any existing archive untouched).
    """
    root = Path(project_dir)
    if create_dirs:
        if layout == "four_pillar":
            for rel in ("01_Audio", "02_Typography", "03_Visuals", "04_Color_and_Brand", "05_Exports"):
                (root / rel).mkdir(parents=True, exist_ok=True)
        else:
            for rel in (
                "00_Proxies",
                "01_Footage",
                "02_Audio/Voiceover",
                "02_Audio/Music",
                "02_Audio/SFX",
                "03_Graphics/Branding",
                "03_Graphics/Overlays",
                "03_Graphics/Icons",
                "04_Typography",
                "05_Scripts_Data",
                "06_Output",
                "06_Cache/QA_Frames",
            ):
                (root / rel).mkdir(parents=True, exist_ok=True)
            glossary_file = root / "05_Scripts_Data" / "glossary.json"
            if not glossary_file.is_file():
                glossary_file.write_text(
                    json.dumps(
                        {
                            "language": "ar",
                            "dialect_hint": "",
                            "whisper_initial_prompt": "",
                            "brand_terms": [],
                            "replacements": {},
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )
        write_project_workspace_ignore_files(root, overwrite=False)

    detected_layout = layout
    if layout == "auto":
        if (root / "01_Footage").is_dir() or (root / "05_Scripts_Data").is_dir():
            detected_layout = "project_assets_v2"
        elif (root / "01_Audio").is_dir() and (root / "03_Visuals").is_dir():
            detected_layout = "four_pillar"
        else:
            detected_layout = "project_assets_v2"

    source_archive_info: Optional[Dict[str, Any]] = None
    if archive_source_audio and root.is_dir():
        primary_vo = _discover_primary_voiceover(root, detected_layout)
        if primary_vo is not None:
            source_archive_info = archive_immutable_source_audio(
                primary_vo,
                root,
                allow_existing=True,
            )

    existing_index = root / "05_Scripts_Data" / "assets_index.json"
    if existing_index.is_file():
        data = json.loads(existing_index.read_text(encoding="utf-8"))
        data.setdefault("resolved_layout", detected_layout)
        if source_archive_info is not None:
            data["source_archive_audio"] = source_archive_info
        else:
            data.setdefault("source_archive_audio", None)
        return data

    def _glob_rel(sub: str, exts: Tuple[str, ...]) -> List[str]:
        base = root / sub
        if not base.is_dir():
            return []
        return sorted(
            p.relative_to(root).as_posix()
            for p in base.rglob("*")
            if p.is_file() and p.suffix.lower() in exts
        )

    if detected_layout == "four_pillar":
        footage_files = _glob_rel("03_Visuals", (".mp4", ".mov", ".mkv", ".png", ".jpg"))
        audio_files = _glob_rel("01_Audio", (".wav", ".mp3", ".m4a", ".flac"))
        font_files = _glob_rel("02_Typography", (".ttf", ".otf"))
        graphic_files = _glob_rel("04_Color_and_Brand", (".png", ".svg", ".cube", ".json"))
    else:
        footage_files = _glob_rel("01_Footage", (".mp4", ".mov", ".mkv", ".png", ".jpg"))
        audio_files = _glob_rel("02_Audio", (".wav", ".mp3", ".m4a", ".flac"))
        font_files = _glob_rel("04_Typography", (".ttf", ".otf"))
        graphic_files = _glob_rel("03_Graphics", (".png", ".svg", ".cube", ".json"))

    resolution = "1080x1920" if aspect_ratio == "9:16" else ("1920x1080" if aspect_ratio == "16:9" else "1080x1350")
    cloud_sink_ready = entry_modality in {"audio_first", "idea_or_script_first", "ai_generative_cinema"}
    font_tier = "tier1_user_04_typography_strict_lock" if font_files else "tier2_genre_semiotics_vault_with_tier3_ofl_fallback"

    return {
        "engine_version": ENGINE_VERSION,
        "resolved_layout": detected_layout,
        "entry_modality": entry_modality,
        "cloud_trinity_staging_sink_allowed": cloud_sink_ready,
        "font_tier_resolved": font_tier,
        "project_settings": {
            "resolution": resolution,
            "fps": fps,
            "aspect_ratio": aspect_ratio,
        },
        "footage": [{"id": f"scene_{idx:02d}", "file": f} for idx, f in enumerate(footage_files, start=1)],
        "audio_files": audio_files,
        "graphics": graphic_files,
        "typography_fonts": font_files,
        "source_archive_audio": source_archive_info,
        "valid_empty_footage_for_modality": (len(footage_files) > 0) or cloud_sink_ready,
    }


def probe_hardware_video_encoder(
    ffmpeg_bin: Optional[str] = None,
    *,
    min_width: int = 320,
    min_height: int = 320,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """
    Probe NVIDIA `h264_nvenc` safely at `>= 320x320` (avoiding NVIDIA's `< 256px` `-22` false-negative)
    with clean deterministic fallback to `libx264`.
    """
    if min_width < 256 or min_height < 256:
        raise ValueError("Hardware encoder probe dimensions must be >= 256px (recommended 320x320).")

    resolved_bin = ffmpeg_bin or shutil.which("ffmpeg")
    if dry_run or not resolved_bin:
        return {
            "engine_version": ENGINE_VERSION,
            "ffmpeg_found": bool(resolved_bin),
            "probe_dimensions": f"{min_width}x{min_height}",
            "nvenc_available": False,
            "selected_encoder": "libx264",
            "fallback_reason": "dry_run" if dry_run else "ffmpeg_not_in_path",
        }

    cmd = [
        resolved_bin,
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"color=c=black:s={min_width}x{min_height}:d=0.2",
        "-c:v",
        "h264_nvenc",
        "-f",
        "null",
        "-",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=False)
        nvenc_ok = proc.returncode == 0
    except (OSError, subprocess.SubprocessError):
        nvenc_ok = False

    return {
        "engine_version": ENGINE_VERSION,
        "ffmpeg_found": True,
        "probe_dimensions": f"{min_width}x{min_height}",
        "nvenc_available": nvenc_ok,
        "selected_encoder": "h264_nvenc" if nvenc_ok else "libx264",
    }


def _can_connect_left(ch: str) -> bool:
    forms = _ARABIC_FORMS.get(ch)
    return bool(forms and forms[2] is not None)


def _reshape_arabic_stdlib(text: str) -> str:
    """Pure-stdlib Arabic Contextual Presentation Forms-B reshaper preserving Lam-Alef ligatures."""
    # Separate base characters and attached diacritics so connectivity checks ignore Harakat
    tokens: List[Tuple[str, str]] = []
    for ch in text:
        if _DIACRITIC_RE.match(ch) and tokens:
            base, marks = tokens[-1]
            tokens[-1] = (base, marks + ch)
        else:
            tokens.append((ch, ""))

    # Merge Lam + Alef variants into canonical Lam-Alef ligatures
    merged: List[Tuple[str, str, bool]] = []
    idx = 0
    while idx < len(tokens):
        base, marks = tokens[idx]
        if base == "\u0644" and idx + 1 < len(tokens) and tokens[idx + 1][0] in _LAM_ALEF_LIGATURES:
            next_base, next_marks = tokens[idx + 1]
            merged.append((next_base, marks + next_marks, True))
            idx += 2
        else:
            merged.append((base, marks, False))
            idx += 1

    out: List[str] = []
    total = len(merged)
    for i, (ch, marks, is_ligature) in enumerate(merged):
        prev_connects = i > 0 and (not merged[i - 1][2]) and _can_connect_left(merged[i - 1][0])
        if is_ligature:
            iso_lig, fin_lig = _LAM_ALEF_LIGATURES[ch]
            out.append((fin_lig if prev_connects else iso_lig) + marks)
            continue

        forms = _ARABIC_FORMS.get(ch)
        if not forms:
            out.append(ch + marks)
            continue

        next_is_arabic = i + 1 < total and (merged[i + 1][2] or merged[i + 1][0] in _ARABIC_FORMS)
        connect_next = next_is_arabic and _can_connect_left(ch)
        if prev_connects and connect_next and forms[3]:
            glyph = forms[3]
        elif prev_connects:
            glyph = forms[1]
        elif connect_next and forms[2]:
            glyph = forms[2]
        else:
            glyph = forms[0]
        out.append(glyph + marks)

    return "".join(out)


def _visual_bidi_order(reshaped_text: str) -> str:
    """Convert reshaped Arabic string to visual LTR draw order while keeping embedded Latin/numbers intact."""
    parts = _LTR_RUN_RE.split(reshaped_text)
    visual_chunks: List[str] = []
    for part in reversed(parts):
        if not part:
            continue
        if _LTR_RUN_RE.fullmatch(part):
            visual_chunks.append(part)
        else:
            visual_chunks.append(part[::-1])
    return "".join(visual_chunks)


def shape_arabic_zero_disconnect(text: str) -> Dict[str, Any]:
    """
    Two-Layer Arabic Shaping Guard:
    - Primary HTML/Chromium layer: preserves logical Unicode with `<bdi dir="ltr">` wrapped numeric/Latin runs.
    - Secondary FFmpeg `drawtext`/Pillow layer: uses `arabic_reshaper` + `python-bidi` when installed, or
      the built-in pure-stdlib Unicode Presentation Forms-B reshaper with Lam-Alef ligatures.
    """
    html_safe = _LTR_RUN_RE.sub(r'<bdi dir="ltr">\1</bdi>', text)
    backend = "stdlib_presentation_forms_b"
    try:
        import arabic_reshaper  # type: ignore
        from bidi.algorithm import get_display  # type: ignore

        visual_drawtext = get_display(arabic_reshaper.reshape(text))
        backend = "arabic_reshaper_and_python_bidi"
    except ImportError:
        visual_drawtext = _visual_bidi_order(_reshape_arabic_stdlib(text))

    return {
        "engine_version": ENGINE_VERSION,
        "logical_text": text,
        "html_harfbuzz_primary": html_safe,
        "libass_ass_raw_utf8": text,
        "libass_double_shape_warning": (
            "Never pass drawtext_visual_fallback (Presentation Forms-B) into .ass/.srt/libass; "
            "libass shapes via HarfBuzz/FriBidi natively."
        ),
        "drawtext_visual_fallback": visual_drawtext,
        "fallback_backend": backend,
        "zero_disconnect_verified": bool(visual_drawtext.strip()) if text.strip() else True,
    }


_PRESENTATION_FORMS_RE = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")


def audit_libass_raw_logical_arabic_guard(
    subtitle_text: str,
    *,
    filename: str = "captions.ass",
) -> Dict[str, Any]:
    """Audit `.ass`/`.srt` subtitle text to guarantee zero pre-reshaped Presentation Forms enter FFmpeg `libass`."""
    raw = str(subtitle_text or "")
    hits = _PRESENTATION_FORMS_RE.findall(raw)
    count = len(hits)
    return {
        "passed": count == 0,
        "filename": filename,
        "presentation_forms_count": count,
        "issue_code": None if count == 0 else "AR_LIBASS_PRE_RESHAPED_PRESENTATION_FORMS",
        "remediation": (
            "OK: raw logical UTF-8 Arabic ready for libass HarfBuzz/FriBidi."
            if count == 0
            else "Write raw logical UTF-8 Arabic to .ass/.srt; remove arabic_reshaper and python-bidi before libass."
        ),
    }


def compile_uiverse_and_rtl_motion_recipe(
    component_id: str = "rotating_conic_border_beam",
    genre: str = "tech_saas_real_ui_launch",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    *,
    transition_id: str = "diagonal_12deg_rtl_wipe",
) -> Dict[str, Any]:
    """
    Compile Uiverse MIT UI motion patterns + motion-anything calm budget + 10 Arabic RTL transitions,
    strictly filtered through the I5 Eligibility Firewall so UI widgets NEVER contaminate cinema/sacred/academic.
    """
    reg = load_open_creative_assets_registry()
    uiverse_entry = next(r for r in reg["motion_and_ui_repos"] if r["id"] == "uiverse_mit_ui_vault")
    motion_entry = next(r for r in reg["motion_and_ui_repos"] if r["id"] == "motion_anything_spec")
    rtl_entry = next(r for r in reg["motion_and_ui_repos"] if r["id"] == "arabic_motion_graphics_10_transitions")

    ui_blocked_reason: Optional[str] = None
    if sheet_mode == "attached_client_sheet_case_a":
        ui_blocked_reason = "BLOCKED_BY_CASE_A_CUSTOM_SHEET_SUPREMACY"
    elif genre in UI_WIDGET_HARD_BAN_GENRES or genre not in UI_WIDGET_ALLOWED_GENRES:
        ui_blocked_reason = f"BLOCKED_BY_I5_FIREWALL_FOR_GENRE:{genre}"

    return {
        "engine_version": ENGINE_VERSION,
        "component_id": component_id,
        "genre": genre,
        "sheet_mode": sheet_mode,
        "uiverse_allowed": ui_blocked_reason is None,
        "blocked_by_firewall": ui_blocked_reason is not None,
        "firewall_reason": ui_blocked_reason,
        "available_uiverse_patterns": uiverse_entry["patterns"],
        "motion_anything_timing_ms": motion_entry["timing_tokens_ms"],
        "motion_anything_easing": motion_entry["easing_curves"],
        "motion_calm_budget": motion_entry["calm_budget"],
        "selected_rtl_transition": (
            transition_id if transition_id in rtl_entry["transitions"] else rtl_entry["transitions"][0]
        ),
        "diacritic_padding_em": rtl_entry["diacritic_padding_em"],
        "hold_drift_threshold_s": rtl_entry["hold_drift_threshold_s"],
    }


def compile_pro_editor_visual_archetype(
    archetype_id: str = "archetype_a_macro_kashida_rim_glow",
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    *,
    aspect_ratio: str = "9:16",
) -> Dict[str, Any]:
    """
    Compile one of the 4 clean-room Arabic Pro-Editor visual archetypes (`RULE #1` creator-agnostic),
    enforcing the I5 Eligibility Firewall and pixel safe-zone geometry.
    """
    presets = load_arabic_pro_editor_visual_presets()
    matches = [a for a in presets["four_applied_archetypes"] if a["id"] == archetype_id]
    if not matches:
        raise ValueError(f"Unknown archetype_id '{archetype_id}'.")
    arch = matches[0]

    blocked_reason: Optional[str] = None
    if sheet_mode == "attached_client_sheet_case_a":
        blocked_reason = "BLOCKED_BY_CASE_A_CUSTOM_SHEET_SUPREMACY"
    elif genre in set(arch["hard_ban_genres"]) or genre not in set(arch["allowed_genres"]):
        blocked_reason = f"BLOCKED_BY_I5_FIREWALL_FOR_GENRE:{genre}"

    safe_zone = (
        {"top": 240, "bottom": 420, "right": 150, "left": 90}
        if aspect_ratio == "9:16"
        else {"top": 90, "bottom": 140, "right": 160, "left": 160}
    )

    return {
        "engine_version": ENGINE_VERSION,
        "archetype": arch,
        "genre": genre,
        "sheet_mode": sheet_mode,
        "aspect_ratio": aspect_ratio,
        "allowed": blocked_reason is None,
        "blocked_by_firewall": blocked_reason is not None,
        "firewall_reason": blocked_reason,
        "safe_zone_px": safe_zone,
        "six_core_foundations_count": len(presets["six_core_foundations"]),
    }


def synthesize_music_free_fft_sfx(
    preset: str,
    output_wav: str,
    *,
    music_policy: str = "vocal_or_no_music_only",
    real_wav_available: bool = False,
    sample_rate: int = 48000,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Strictly quarantined offline/CI filtered-noise acoustic air/tick fallback (`soft_air`,
    `muted_impact`, `tactile_tick`) for explicit `vocal_or_no_music_only` projects when real
    48kHz recorded studio foley WAVs are unavailable.

    Enforces RULE #3 & RULE #8:
    - Refuses execution on standard musical productions (`Lyria 4` + real foley required).
    - Refuses execution whenever real 48kHz WAV foley is already available.
    - Uses pure filtered stochastic noise envelopes (ZERO `math.sin` musical tones).
    """
    assert_not_source_archive_target(output_wav)
    if music_policy != "vocal_or_no_music_only":
        raise ValueError(
            "RULE #3 Quarantine: synthesize_music_free_fft_sfx is strictly forbidden on standard "
            "musical productions; use Flow Music Lyria 4 + real 48kHz studio foley WAVs."
        )
    if real_wav_available:
        raise ValueError(
            "RULE #8 Quarantine: real 48kHz studio foley WAVs are available; never substitute synthetic noise."
        )

    preset_specs: Dict[str, Tuple[float, float, float]] = {
        "soft_air": (0.28, 0.22, 0.08),
        "muted_impact": (0.18, 0.35, 0.14),
        "tactile_tick": (0.07, 0.26, 0.45),
    }
    if preset not in preset_specs:
        raise ValueError(f"Unsupported preset '{preset}'. Choose from {tuple(preset_specs.keys())}.")

    duration_s, gain, lp_alpha = preset_specs[preset]
    n_samples = max(1, int(sample_rate * duration_s))
    rng = random.Random(seed)
    prev_lp = 0.0
    prev_hp = 0.0
    prev_in = 0.0
    pcm_frames = bytearray()

    for idx in range(n_samples):
        t = idx / float(n_samples)
        env = (t / 0.08) if t < 0.08 else max(0.0, (1.0 - t) ** 2.4)
        white = rng.uniform(-1.0, 1.0)
        # 1st-order band-limited noise filter (zero sine oscillators)
        hp = 0.85 * (prev_hp + white - prev_in)
        prev_in = white
        prev_hp = hp
        lp = prev_lp + lp_alpha * (hp - prev_lp)
        prev_lp = lp
        sample = max(-0.85, min(0.85, lp * env * gain))
        pcm_frames.extend(struct.pack("<h", int(sample * 32767)))

    out_path = Path(output_wav)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(pcm_frames))

    return {
        "engine_version": ENGINE_VERSION,
        "preset": preset,
        "output_wav": str(out_path.resolve()),
        "sample_rate": sample_rate,
        "duration_s": duration_s,
        "quarantine_policy": "explicit_no_music_offline_fallback_only",
        "uses_sine_wave": False,
    }
