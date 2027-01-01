#!/usr/bin/env python3
"""Centralized configuration, constants, dialect lexicons, and 190+ slash macros for CineFlow AI Studio.

Single Source of Truth (fixes H2, H3, H5, H6, D4, D6):
- All scripts (cineflow_compiler.py, validate_package.py, estimate_cost.py,
  make_srt.py, multi_agent_orchestrator.py) import thresholds from this module.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

import json as _studio_json
import re as _studio_re

_STUDIO_ROOT_DIR: Path = Path(__file__).resolve().parent.parent
_STUDIO_VAULT_CACHE: Dict[str, Any] = {}
_STUDIO_TPL_CACHE: Dict[str, Any] = {}
_STUDIO_BUNDLE_MD_CACHE: Dict[str, str] = {}


def load_studio_resource_json(filename: str) -> Dict[str, Any]:
    """Load `resources/<filename>` or `schemas/<filename>` directly or from `resources/studio_registries_vault.json`."""
    bname = Path(filename).name
    for folder in ("resources", "schemas"):
        direct = _STUDIO_ROOT_DIR / folder / bname
        if direct.is_file():
            return _studio_json.loads(direct.read_text(encoding="utf-8"))
    vault_path = _STUDIO_ROOT_DIR / "resources" / "studio_registries_vault.json"
    if not _STUDIO_VAULT_CACHE and vault_path.is_file():
        _STUDIO_VAULT_CACHE.update(_studio_json.loads(vault_path.read_text(encoding="utf-8")))
    if bname in _STUDIO_VAULT_CACHE:
        return _studio_json.loads(_studio_json.dumps(_STUDIO_VAULT_CACHE[bname]))
    raise FileNotFoundError(f"Studio resource '{bname}' not found directly or in studio_registries_vault.json")


def load_studio_template_json(filename: str) -> Dict[str, Any]:
    """Load `templates/<filename>` directly or from `templates/studio_starter_templates_bundle.json`."""
    bname = Path(filename).name
    direct = _STUDIO_ROOT_DIR / "templates" / bname
    if direct.is_file():
        return _studio_json.loads(direct.read_text(encoding="utf-8"))
    bundle_path = _STUDIO_ROOT_DIR / "templates" / "studio_starter_templates_bundle.json"
    if not _STUDIO_TPL_CACHE and bundle_path.is_file():
        _STUDIO_TPL_CACHE.update(_studio_json.loads(bundle_path.read_text(encoding="utf-8")))
    if bname in _STUDIO_TPL_CACHE:
        return _studio_json.loads(_studio_json.dumps(_STUDIO_TPL_CACHE[bname]))
    raise FileNotFoundError(f"Studio template '{bname}' not found directly or in studio_starter_templates_bundle.json")


def load_studio_modular_markdown(rel_path: str) -> str:
    """Load a modular markdown file (`profiles/...`, `adapters/...`, `packs/...`, `references/...`) directly or from bundle vault."""
    norm = rel_path.strip().lstrip("./").replace("\\", "/")
    direct = _STUDIO_ROOT_DIR / norm
    if direct.is_file():
        return direct.read_text(encoding="utf-8")
    bundle_md = _STUDIO_ROOT_DIR / "references" / "BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md"
    if not _STUDIO_BUNDLE_MD_CACHE and bundle_md.is_file():
        raw = bundle_md.read_text(encoding="utf-8")
        parts = _studio_re.split(r"\n## \[SECTION: `([^`]+)`\]\n", raw)
        for idx in range(1, len(parts) - 1, 2):
            key = parts[idx].strip()
            _STUDIO_BUNDLE_MD_CACHE[key] = parts[idx + 1].strip() + "\n"
            _STUDIO_BUNDLE_MD_CACHE[Path(key).name] = parts[idx + 1].strip() + "\n"
    if norm in _STUDIO_BUNDLE_MD_CACHE:
        return _STUDIO_BUNDLE_MD_CACHE[norm]
    if Path(norm).name in _STUDIO_BUNDLE_MD_CACHE:
        return _STUDIO_BUNDLE_MD_CACHE[Path(norm).name]
    raise FileNotFoundError(f"Studio markdown '{norm}' not found directly or in BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md")

# ---------------------------------------------------------------------------
# 1. Empirical Defaults & Hard Guardrails (Single Source of Truth)
# ---------------------------------------------------------------------------
# Percentage of Arabic base letters that must carry at least one diacritic mark
# in broadcast TTS scripts (tts_text / dialogue_tts_ar).
# CR3: Default 0.75 for standard text and 1.0 target for AI-spoken text (tuned_default).
MIN_DIACRITIC_RATIO: float = 0.75
MIN_DIACRITIC_RATIO_AI_TTS: float = 1.0

# CR1: Allowed per-clip generative durations (seconds) vs. Short-Form total video duration
# Updated for Gemini Omni 1.2 Flash (macaron_cookie): native 3s to 15s in 1-second increments
ALLOWED_CLIP_DURATIONS: Tuple[int, ...] = (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
ALLOWED_CLIP_SECONDS: List[int] = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
HARD_ALLOWED_CLIP_DURATIONS: Set[int] = {3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15}
MAX_SINGLE_SHOT_SECONDS: int = 15
SHORT_FORM_TOTAL_SECONDS: Tuple[int, int] = (10, 15)
LONG_FORM_CHAPTER_THRESHOLD_SECONDS: int = 60
LONG_FORM_CHAPTER_RANGE_SECONDS: Tuple[int, int] = (60, 90)
CAPABILITY_VERIFICATION_STATUS: str = "verify_live"

# Cumulative duration cap (seconds) for chained Extend blocks before requiring a new sequence
MAX_EXTEND_CHAIN_SECONDS: int = 40

# Block & shot density limits
MAX_SHOTS_PER_BLOCK: int = 3
MAX_PROMPT_WORDS_PER_BLOCK: int = 120
MAX_LIPSYNC_WORDS_PER_PHRASE: int = 8
MAX_WORDS_PER_SECOND_AR: float = 2.5
MAX_OVERLAY_WORDS: int = 6

# Rhythmic Montage & Beat Grid tuned defaults (CR2 & rhythmic_montage_engine)
SNAP_TOLERANCE_MS: float = 40.0
MIN_RAMP_SPEED: float = 0.25
MAX_RAMP_SPEED: float = 4.0
MAX_RAMPS_PER_CLIP: int = 1
MAX_SFX_PER_TWO_BEATS: int = 1
MAX_SFX_EVENTS_PER_MIN_STANDARD: int = 15

# Outro Safe-Zone tuned defaults (9:16) & Remotion v4.0.551 Video-First Layout Law (video-layout.md)
OUTRO_SAFE_ZONES: Dict[str, Any] = {
    "aspect_ratio": "9:16",
    "logo_zone": "Y 420..820",
    "cta_zone": "Y 950..1280, X 120..900",
    "avoid": ["أعلى 220", "أسفل من 1500", "يمين من 920"],
    "status": "tuned_default",
}
VIDEO_LAYOUT_MIN_HEADLINE_PX: int = 84
VIDEO_LAYOUT_MIN_SUPPORTING_PX: int = 44
VIDEO_LAYOUT_SAFE_MARGIN_X_PX: int = 80
VIDEO_LAYOUT_SAFE_MARGIN_Y_PX: int = 100
VIDEO_LAYOUT_MAX_FOCAL_POINTS_PER_SCENE: int = 1

# Gemini Omni Flash Stateful Interactions API & FastMCP Agent (`omni-skill-agy`)
# Single Source of Truth for Model IDs and Verification Metadata
STUDIO_VERSION: str = "23.0.0"
MODEL_REGISTRY_LAST_VERIFIED: str = "2027-01-01"
OMNI_FLASH_MODEL_DEFAULT: str = "gemini-omni-1.2-flash"
OMNI_FLASH_STABLE_MODEL: str = "gemini-omni-1.2-flash"
OMNI_FLASH_LEGACY_MODEL: str = "gemini-omni-1.1-flash"
VEO_PRIMARY_MODEL: str = "veo-3.1-quality"
SEEDANCE_PRIMARY_MODEL: str = "seedance-2.0"
KEYFRAME_REFERENCE_MODEL: str = "nano-banana-3"
KEYFRAME_LEGACY_MODEL_DEPRECATED: str = "nano-banana-pro"  # Leaving Google Flow Dec 22, 2026
TEXT_REASONING_MODEL: str = "gemini-2.5-pro"
MAX_DIALECT_WORDS_PER_SECOND_SPEAKING_WINDOW: float = 2.0
MAX_PROP_ACTIONS_PER_SINGLE_SHOT: int = 2

OMNI_1_2_FLASH_DIRECTOR_SPEC: Dict[str, Any] = {
    "edition": "Pure Gemini Omni 1.2 Flash + Nano Banana 3 Live Dec-2026 Edition (google-flow-director v3.9.0)",
    "release_date": "2026-11-05",
    "last_live_ui_audit": "2026-12-17",
    "source_url": "https://blog.google/innovation-and-ai/technology/developers-tools/introducing-gemini-omni-1-2-flash/",
    "target_platform": "https://flow.google.com/",
    "flow_ui_name": "Omni 1.2 Flash",
    "flow_internal_codename": "macaron_cookie",
    "gemini_api_model_id": "gemini-omni-1.2-flash",
    "vertex_ai_model_id": "omni-1-2-flash",
    "image_and_reference_engine": "Nano Banana 3 (1K/2K/4K/8K, native RGBA transparent alpha; Nano Banana Pro leaving Dec 22)",
    "flow_web_resolutions": ("360p", "720p"),
    "aistudio_api_resolutions": ("360p", "720p", "1080p", "4K"),
    "flow_builtin_voices_count": 28,
    "flow_style_presets_count": 15,
    "pricing_720p_usd_per_sec": 0.07,
    "price_reduction_vs_1_1": "30% lower than Gemini Omni 1.1 ($0.07/s for 720p video)",
    "native_duration_range_s": (3, 15),
    "first_last_and_extend_range_s": (3, 15),
    "flow_credits": {
        "360p_per_sec_3_to_10s": 1,
        "360p_per_sec_11_to_15s": 2,
        "360p_12s_exact_credits": 14,
        "720p_per_sec_3_to_10s": 3,
        "720p_per_sec_11_to_15s": 6,
        "720p_12s_direct_credits": 42,
        "720p_15s_direct_credits": 60,
        "veo_3_1_lite_flat_credits_4_6_8s": 5,
        "conversational_edit_360p_per_sec_credits": 1,
        "conversational_edit_max_context_turns": 3,
        "omni_extend_360p_per_sec_added_credits": 1,
        "omni_extend_720p_per_sec_added_credits": 3,
        "omni_extend_range_s": (3, 10),
        "omni_extend_max_image_references": 3,
        "omni_extend_supports_insert_remove_camera_after": False,
        "upscale_up_to_1080p_1_to_10s_credits": 0,
        "upscale_up_to_1080p_per_extra_sec_over_10s_credits": 1,
        "upscale_4k_1_to_10s_credits": 50,
        "upscale_4k_per_extra_sec_over_10s_credits": 5,
        "veo_3_1_lite_flat_credits_ultra": 5,
        "veo_3_1_lite_flat_credits_standard": 10,
        "veo_3_1_lite_lower_priority_ultra_20x_credits": 0,
    },
    "purged_legacy_rules": [
        "Single-Speaker Shot Lock (purged: Omni 1.2 Flash supports native Multi-Speaker Conditioning with 1s voice references routed to 4+ characters in one 15s clip with zero gender/identity morphing)",
        "Avoid Multi-Angle Front-and-Back References (purged: Omni 1.2 Flash natively locks faces, garment drape, back details, and packaging typography across front-and-back photos, 3s motion clips, and 360-degree turns)",
        "Full Clip Re-Generation on Background/Lighting/Aspect Changes (purged: replaced by up-to-3-turn stateful Multi-Turn Conversational Editing at standard 1 cr/s 360p rate without re-building from scratch)",
    ],
    "core_pillars_v3": [
        "Pillar 1: 360p Draft (1 cr/s up to 10s, +2 cr/s 11-15s) -> Stateful Visual-Only Edit (copies audio unchanged, -54.48 dB RMS) -> Upscale up to 1080p (0 cr for 1-10s, +1 cr/s over 10s)",
        "Pillar 2: Native 3s-to-15s (1s increments) Generation, First-to-Last Frame Interpolation & Multi-Hop Omni Extend (10s lookback, 3-slot math, Split Entrance + Multi-Sentence Hops)",
        "Pillar 3: 4-Method Location Lock (@LOCATION Plate, Location Profile, World Anchor, Shot/Scene Explorer + Scout360) & Multi-Modal Reference Adherence",
        "Pillar 4: Native Multi-Speaker Conditioning, Explicit Regional Imperatives, Zero Negative-Phoneme Priming & 0.65x Phoneme Microscope",
        "Pillar 5: Flow Agent /image /video /animate Commands, Stage-Scoped Memory Cards & Unbroken Cinematic Camera Control",
        "Pillar 6: Clean Scenebuilder Timeline Assembly (Approved 1080p/4K Masters Only)",
    ],
    "prompt_templates_v3": {
        "1_multi_speaker_15s_scene_360p_draft": (
            "[MODEL: Gemini Omni 1.2 Flash | RESOLUTION: 360p Draft | DURATION: 15s | ASPECT RATIO: 16:9]\n"
            "[REFERENCES: Scene Image + Character A & B Portraits + 1s Voice Reference A + 1s Voice Reference B]\n"
            "Continuous 15-second cinematic two-shot inside a futuristic coastal command center. Yousef stands on the "
            "left in a dark tactical jacket; Noura stands on the right beside a glowing holographic map. Camera "
            "executes a slow, unbroken orbital push-in.\n"
            "MULTI-SPEAKER ARABIC DIALECT LOCK (حوار ثنائي باللهجة الخليجية العامية بتزامن شفاه دقيق): "
            "Route Voice Reference A to Yousef and Voice Reference B to Noura with expressive lip-sync and natural "
            "timing.\n"
            '- At 01s, Yousef speaks in authentic Gulf Arabic dialect: "شوفي الإشاره وين تطلع.. عند البوابه الرئيسيه بالضبط!"\n'
            "- At 07s, Noura turns to him and replies in authentic Gulf Arabic dialect: "
            '"عيل لازم نتحرك الحين قبل لا تقفل البوابه، ما عندنا وقت!"'
        ),
        "2_multi_turn_conversational_edit": (
            "[MULTI-TURN CONVERSATIONAL EDIT — TURN 2]\n"
            "Keep both Yousef and Noura's exact performances, multi-speaker Gulf Arabic dialogue, lip-sync, garment "
            "reflections, and camera framing completely intact across all 15 seconds. Swap the interior command "
            "center background to a rainy rooftop overlooking an illuminated modern city skyline at night, and switch "
            "the aspect ratio to 9:16 vertical."
        ),
        "3_product_or_virtual_try_on_15s_with_references": (
            "[MODEL: Gemini Omni 1.2 Flash | RESOLUTION: 360p Draft -> 4K Upscale | DURATION: 15s | ASPECT RATIO: 9:16]\n"
            "[REFERENCES: Attach Front & Back Product Packaging Photos + Brand Logo Lock + 3s Motion Reference Clip]\n"
            "15-second commercial showcase with match cuts and a smooth 360-degree product spin on a sleek dark "
            "marble counter. Lock all Arabic and English packaging typography, brand colors, and surface textures "
            "from the first frame to the final frame with zero distortion, adding motion-tracked callouts."
        ),
    },
}

ECOSYSTEM_22_TOOLS_REGISTRY: Dict[str, Dict[str, Any]] = {
    "blender": {
        "category": "3d_motion",
        "name": "Blender 5.1+/5.3+ & Official Blender Lab MCP",
        "automation": "bpy live MCP & headless CLI + BLENDER_EEVEE Vulkan / CYCLES (AgX / Standard)",
    },
    "remotion_v4": {
        "category": "3d_motion",
        "name": "Remotion v4.0.551 (React Video & Captions)",
        "automation": "Programmatic RTL HarfBuzz motion, @remotion/transitions & OpenTimelineIO 6-track import",
    },
    "after_effects": {"category": "3d_motion", "name": "Adobe After Effects", "automation": "aerender CLI + JS Expressions + .mogrt"},
    "artcraft_18_suite": {
        "category": "3d_motion",
        "name": "ArtCraft 18-App Native Rust Suite",
        "automation": "craft-ai-mcp --stdio 4-meta-tool gateway (PhotoCraft, VectorCraft, EffectCraft, AniCraft, SoundCraft, FilmCraft exportOtio)",
    },
    "premiere_pro": {"category": "nle_post", "name": "Adobe Premiere Pro", "automation": "ExtendScript/UXP + FCPXML + Essential Sound ducking"},
    "davinci_resolve": {"category": "nle_post", "name": "DaVinci Resolve Studio", "automation": "DaVinciResolveScript + DWG 7-Node CST + Fairlight -14 LUFS"},
    "capcut": {"category": "nle_post", "name": "CapCut", "automation": "draft_content.json generator (µs timeline + RTL Cairo captions)"},
    "opentimelineio_6track": {
        "category": "nle_post",
        "name": "OpenTimelineIO 6-Track & DaVinci Resolve Free",
        "automation": "nle_project_exporters.py timeline.otio (Transition.1, V1-V3 + A1-A3) & FCP7 XML for DaVinci Resolve Free 18.5+",
    },
    "google_ai_studio_tts": {
        "category": "voice_audio",
        "name": "Google AI Studio (Gemini 3.8 Flash TTS & QA)",
        "automation": "48kHz dialect-locked Arabic Neural TTS + 0.65x phoneme microscope + Genie 4 + Forensic QA",
    },
    "lyria_flow_music": {
        "category": "voice_audio",
        "name": "Google Flow Music (Lyria 4 48kHz)",
        "automation": "48kHz instrumental scoring, 4-Way Stem Split (1-4kHz vocal pocket) & beat_grid.py sync",
    },
    "faster_whisper_trilock": {
        "category": "voice_audio",
        "name": "Faster-Whisper + HarfBuzz Audio-Caption Tri-Lock",
        "automation": "audio_caption_sync_engine.py (<= 50ms word timestamps, glossary.json & Split-Bus -14/-20 LUFS)",
    },
    "acoustic_worldizing_afir": {
        "category": "voice_audio",
        "name": "Acoustic Worldizing (FFmpeg afir) & 48kHz Foley",
        "automation": "acoustic_worldizing_foley_engine.py (12 RIR spaces, ISO 9613-1, ITD/ILD & 42 physical foley events)",
    },
    "comfyui_wan22": {
        "category": "generative_video",
        "name": "ComfyUI Portable + Wan 2.2 I2V A14B (GGUF)",
        "automation": "comfyui_video_bridge.py 3-Stage High-Motion + Single-Camera F2L Guard + Gate S1/Gate M",
    },
    "google_veo": {"category": "generative_video", "name": "Google Veo 3.1", "automation": "Lite/Fast (4/6/8s), Quality (8s), Extend (+8s Lite)"},
    "google_flow": {
        "category": "generative_video",
        "name": "Google Flow (Gemini Omni 1.2 Flash + Nano Banana 3)",
        "automation": "Nano Banana 3 (2K RGBA Start/End Frames) + Omni 1.2 Flash (3-15s 1s steps, 360p draft -> 1080p/4K upscale, 28 Voices, 15 Styles, Scenebuilder & Flow Agent)",
    },
    "runway": {"category": "generative_video", "name": "Runway Gen-4", "automation": "Affirmative motion prompt + Act-One facial performance transfer"},
    "kling_ai": {"category": "generative_video", "name": "Kling AI 2.1/3.0", "automation": "Elements (up to 4 cutouts) + 6-axis Camera Control + Motion Brush"},
    "hailuo_minimax": {"category": "generative_video", "name": "Hailuo AI / MiniMax", "automation": "I2V-01-Director bracketed camera commands [Push in, Pan right] + S2V-01"},
    "wan_ai": {"category": "generative_video", "name": "Wan 2.1 / 3.0 (VACE)", "automation": "FLF2V first-last-frame + VACE unified R2V/V2V/inpainting"},
    "dreamina": {"category": "generative_video", "name": "Dreamina (Jimeng AI)", "automation": "Seedream 3.0 bilingual typography + Seedance 2.0 micro-acting"},
    "seedance": {"category": "generative_video", "name": "Seedance 2.0", "automation": "@Image1/@Video1/@Audio1 multimodal binding + 2-4 shot narrative cuts"},
    "higgsfield": {"category": "generative_video", "name": "Higgsfield AI Studio", "automation": "Soul ID character lock + DoP cinema-rig presets (SnorriCam, Crash Zoom, Bullet Time)"},
}

MODEL_REGISTRY: Dict[str, Any] = {
    "last_verified_date": MODEL_REGISTRY_LAST_VERIFIED,
    "verification_policy": CAPABILITY_VERIFICATION_STATUS,
    "models": {
        "omni_flash_stateful": {
            "id": OMNI_FLASH_MODEL_DEFAULT,
            "stable_alias": OMNI_FLASH_STABLE_MODEL,
            "api": "interactions",
            "allowed_clip_seconds": ALLOWED_CLIP_SECONDS,
            "max_extend_chain_seconds": MAX_EXTEND_CHAIN_SECONDS,
        },
        "veo_quality": {
            "id": VEO_PRIMARY_MODEL,
            "platform": "google_flow",
            "allowed_clip_seconds": ALLOWED_CLIP_SECONDS,
        },
        "seedance": {
            "id": SEEDANCE_PRIMARY_MODEL,
            "platform": "dreamina_capcut",
            "allowed_clip_seconds": ALLOWED_CLIP_SECONDS,
        },
        "keyframe_reference": {
            "id": KEYFRAME_REFERENCE_MODEL,
            "platform": "google_labs",
            "cost_credits": 0,
        },
        "text_reasoning": {
            "id": TEXT_REASONING_MODEL,
            "platform": "gemini_api",
        },
    },
}

OMNI_INLINE_MAX_MB: float = 4.0
OMNI_FILE_API_TIMEOUT_SECONDS: int = 300
OMNI_MCP_TOOLS: Tuple[str, ...] = (
    "generate_video",
    "edit_video",
    "animate_image",
    "interpolate_images",
    "generate_with_subjects",
    "edit_user_video",
    "upload_to_youtube",
    "get_help",
)

# Runtime bounds (seconds)
MIN_TOTAL_RUNTIME_SECONDS: int = 3
MAX_TOTAL_RUNTIME_SECONDS: int = 600

# Audio & 3D WebGL empirical defaults (overridable in user config)
TARGET_INTEGRATED_LUFS: float = -14.0
MAX_TRUE_PEAK_DBTP: float = -1.0
SIDECHAIN_DUCKING_DB: float = -9.5
SILENCE_THRESHOLD_DB: float = -32.0
DEFAULT_UNREAL_BLOOM: Dict[str, float] = {
    "strength": 0.42,
    "radius": 0.45,
    "threshold": 0.78,
}

# ---------------------------------------------------------------------------
# 2. Canonical Taxonomy Sets (fixes H3: reject unknown values explicitly)
# ---------------------------------------------------------------------------
VALID_PURPOSES: Set[str] = {
    "Commercials & TVCs",
    "Corporate Videos",
    "Educational & Training",
    "Explainer Videos",
    "Testimonial Videos",
    "Documentaries",
    "Event Videos",
    "Entertainment Videos",
}

VALID_FORMATS: Set[str] = {
    "Live-Action",
    "Animation",
    "Animation (2D / 3D)",
    "Motion Graphics",
    "Live Streaming",
    "360 & Interactive",
}

VALID_STYLE_VARIANTS: Set[str] = {
    "Montage Sequence",
    "Music Videos",
    "Commercial Promo",
    "Short-Form Edits / AMV",
    "Edits / AMV",
    "Sizzle Reel",
    "Sizzle Reel / Recap",
    "Narrative Continuity Sequence",
    "montage_sequence",
    "music_video",
    "commercial_promo",
    "short_form_edit",
    "sizzle_reel",
    "none",
}

VALID_MONTAGE_STYLES: Set[str] = {
    "montage_sequence",
    "music_video",
    "commercial_promo",
    "short_form_edit",
    "sizzle_reel",
    "none",
}

MONTAGE_STYLE_ALIAS_MAP: Dict[str, str] = {
    "Montage Sequence": "montage_sequence",
    "montage_sequence": "montage_sequence",
    "Music Videos": "music_video",
    "music_video": "music_video",
    "Commercial Promo": "commercial_promo",
    "commercial_promo": "commercial_promo",
    "Short-Form Edits / AMV": "short_form_edit",
    "Edits / AMV": "short_form_edit",
    "short_form_edit": "short_form_edit",
    "Sizzle Reel": "sizzle_reel",
    "Sizzle Reel / Recap": "sizzle_reel",
    "sizzle_reel": "sizzle_reel",
    "Narrative Continuity Sequence": "none",
    "none": "none",
}

VALID_PLATFORMS: Set[str] = {
    "tiktok_reels_shorts_9x16",
    "youtube_16x9",
    "feed_4x5",
    "square_1x1",
    "cinema_21x9",
}

VALID_DELIVERY_PROMISES: Set[str] = {
    "motion_led",
    "dialogue_led",
    "music_led",
    "info_led",
}

# Protected Arabic words that must NEVER receive a tatweel/kashida (ـ)
KASHIDA_PROTECTED_WORDS: Set[str] = {
    "الله",
    "لله",
    "اللهم",
    "بسم",
    "الرحمن",
    "الرحيم",
    "محمد",
    "لا",
    "لأ",
    "لإ",
    "لآ",
}

# Non-connecting right-hand Arabic letters (cannot place kashida after them)
NON_CONNECTING_ARABIC_LETTERS: Set[str] = set("اأإآدذرزوؤةءى")

# ---------------------------------------------------------------------------
# 3. Comprehensive Arabic Dialect Lexicon Matrix
# ---------------------------------------------------------------------------
DIALECT_LEXICON: Dict[str, List[str]] = {
    "GULF_KHALEEJI": [
        "شحالك",
        "شخبارك",
        "الحين",
        "جذي",
        "شلونك",
        "يا خويي",
        "يا خوي",
        "ما عليه",
        "عيل",
        "وايد",
        "يبيله",
    ],
    "SAUDI_NAJDI": [
        "وش دعوة",
        "وش رايك",
        "يا طويل العمر",
        "أبشر",
        "ابشر",
        "لا تشيل هم",
        "توّنا",
        "تونا",
        "وشلون",
        "الربع",
    ],
    "SAUDI_HIJAZI": [
        "ايش تبغى",
        "إيش تبغى",
        "تبغى",
        "دحين",
        "يا واد",
        "سيبك",
        "كيف حالك",
        "مرّة",
        "عشان",
        "بكرة",
    ],
    "KUWAITI": [
        "شنو هذا",
        "شدعوة",
        "صج",
        "وايد",
        "يبه",
        "معود",
        "يا معود",
        "چذي",
        "اشلونك",
    ],
    "EMIRATI": [
        "رمسة",
        "هيه",
        "ما يقصر",
        "غاوي",
        "طارش",
        "اشحالك",
        "يا ريال",
    ],
    "IRAQI": [
        "شلونك",
        "شكو ماكو",
        "هسه",
        "كلش",
        "آني",
        "اني",
        "يا خويه",
        "يا بويه",
        "گلب",
        "چبد",
        "بلياك",
        "اريد",
    ],
    "LEVANTINE": [
        "كيفك",
        "شو أخبارك",
        "شو اخبارك",
        "شو",
        "هلق",
        "هلأ",
        "كثير",
        "كتير",
        "منيح",
        "بدي",
        "هيك",
        "معقول",
    ],
    "EGYPTIAN": [
        "إزيك",
        "ازيك",
        "عامل إيه",
        "عامل ايه",
        "كويس",
        "دلوقتي",
        "كده",
        "عايز",
        "عاوز",
        "أوي",
        "اوي",
        "مفيش",
        "فين",
    ],
    "MSA": [
        "إن",
        "حيث",
        "لقد",
        "سوف",
        "الذي",
        "التي",
        "الذين",
        "هذا",
        "هذه",
        "ذلك",
        "تلك",
        "يعد",
        "تتميز",
        "منظومة",
        "استراتيجية",
        "بواسطة",
        "خلال",
        "يمكنك",
        "نقدم",
        "الأول",
        "الذكي",
        "الفخامة",
        "الذاكرة",
    ],
}

# ---------------------------------------------------------------------------
# 4. Complete 185+ Cinematic Slash Macro Dictionary
# ---------------------------------------------------------------------------
MACRO_DICTIONARY: Dict[str, str] = {
    # Camera Translation (Dolly / Truck / Pedestal / Crane)
    "/dollyin": "smooth physical camera dolly push-in toward subject on precision rails",
    "/pushin": "smooth physical camera push-in tightening on the subject",
    "/dollyout": "controlled physical camera dolly pull-back revealing surrounding environment",
    "/pullout": "smooth camera pull-back from close-up to medium-wide",
    "/slowpush": "ultra-slow creeping camera push-in building psychological tension",
    "/fastpush": "rapid high-energy dolly rush toward hero subject",
    "/pullback": "wide cinematic pull-back unveiling spatial scale",
    "/truckleft": "lateral camera truck left parallel to moving subject",
    "/truckright": "lateral camera truck right with foreground parallax",
    "/pedestalup": "vertical camera pedestal rise keeping level horizon",
    "/pedestaldown": "vertical camera pedestal descent to low perspective",
    "/craneup": "sweeping jib crane ascent rising above scene action",
    "/cranedown": "graceful crane descent settling into eye-level framing",
    "/orbit": "continuous 180-degree orbital camera arc around central subject",
    "/orbit_360": "continuous 360-degree circular gimbal orbit around the locked central subject",
    "/orbitleft": "smooth counter-clockwise orbital camera movement",
    "/orbitright": "smooth clockwise orbital camera movement",
    "/sloworbit": "contemplative low-speed 45-degree orbital camera drift",
    "/track": "stabilized gimbal tracking shot following subject stride",
    "/follow": "smooth Steadicam follow shot moving behind the subject",
    "/leadtrack": "backward-moving lead tracking shot facing walking subject",
    "/followtrack": "over-the-shoulder follow tracking shot behind subject",
    "/fpv": "agile FPV drone flight threading through architectural gaps",
    "/fpvdrone": "high-adrenaline acrobatic FPV drone trajectory weaving dynamically through space",
    "/drone_fly": "sweeping high-altitude cinematic aerial drone flight with smooth gimbal stabilization",
    "/fpvdive": "vertical FPV proximity dive down facade with motion blur",
    "/flythrough": "seamless spatial camera fly-through across rooms",
    "/steadicam": "fluid Steadicam long-take movement with natural inertia",
    "/gimbal": "weightless 3-axis gimbal stabilization",
    "/handheld": "organic cinema handheld micro-motion with documentary urgency",
    "/locked": "tripod-locked zero-translation static architectural composition",
    "/static": "strictly motionless locked-off camera frame",
    "/slider": "precision motorized slider horizontal parallax glide",
    "/bullet_time": "ultra-slow-motion 1000fps bullet-time freeze while camera orbits around suspended particles",
    "/seamless_loop": "final frame matches exact camera position and lighting of first frame for seamless infinite loop",
    "/closeup": "intimate close-up framing (CU) with shallow f/1.4 bokeh",
    "/extremecloseup": "extreme close-up (ECU) isolating fine micro-details",
    "/wide": "cinematic wide establishing shot (WS)",
    "/slowmotion": "high-frame-rate 120fps slow-motion capture",
    "/identitylock": "strict Character & Product Identity Lock via reference ingredients",
    "/lipsync": "biometric neural lip-sync locked to short breath-paced Arabic phrases",
    "/ar 9:16": "vertical 9:16 (1080x1920) mobile composition",
    "/ar 16:9": "widescreen 16:9 (1920x1080) cinema composition",
    "/ar 1:1": "square 1:1 (1080x1080) social feed composition",
    # Camera Rotation & Lens Mechanics
    "/panleft": "smooth tripod pan left across horizon",
    "/panright": "smooth tripod pan right following action vector",
    "/whippan": "high-velocity whip-pan transition with directional motion blur",
    "/tiltup": "gradual camera tilt upward revealing towering verticality",
    "/tiltdown": "gradual camera tilt downward onto tabletop hero details",
    "/dutch": "canted 18-degree Dutch roll angle creating dynamic tension",
    "/roll": "360-degree barrel roll rotation around optical axis",
    "/rackfocus": "precision focus pull shifting from foreground silhouette to sharp background subject",
    "/pullfocus": "smooth optical focus transition isolating hero expression",
    "/crashzoom": " vintage snap crash-zoom onto subject eyes",
    "/slowzoom": "subtle optical servo zoom-in maintaining flat perspective",
    "/vertigo": "contrazoom dolly-zoom effect warping background perspective",
    "/splitdiopter": "split-field diopter keeping both extreme foreground and deep background razor-sharp",
    "/tiltshift": "selective-plane tilt-shift lens miniature focus band",
    # Framing & Camera Angles
    "/ecu": "extreme close-up isolating microscopic texture and eye reflections",
    "/cu": "intimate close-up framing face and collarbones",
    "/mcu": "medium close-up chest-up conversational framing",
    "/ms": "medium waist-up narrative shot with hand gesture space",
    "/mws": "medium-wide knee-up cowboy framing",
    "/ws": "wide establishing shot anchoring subject inside environment",
    "/ews": "extreme wide epic landscape framing with miniature human scale",
    "/macro": "100mm 1:1 macro probe lens capturing sub-millimeter droplets and surface grain",
    "/probe": "Laowa 24mm bug-eye macro probe gliding through tight tabletop objects",
    "/lowangle": "heroic low-angle camera looking up at subject against sky",
    "/highangle": "elevated high-angle camera looking down on subject",
    "/birdseye": "strict 90-degree overhead zenith top-down knolling perspective",
    "/overhead": "direct 90-degree flat-lay tabletop overhead framing",
    "/wormseye": "ground-level worm's-eye perspective looking straight up",
    "/ots": "over-the-shoulder conversational depth framing",
    "/pov": "first-person subjective point-of-view perspective",
    "/twoshot": "balanced two-shot framing both subjects in shared plane",
    "/insert": "tight narrative insert shot of hands and object interaction",
    "/silhouette": "high-contrast backlit silhouette against glowing horizon",
    "/profile": "strict 90-degree side-profile portrait composition",
    # Lenses & Optical Format
    "/14mm": "14mm rectilinear ultra-wide lens with dramatic perspective lines",
    "/18mm": "18mm wide cinema prime with deep environmental context",
    "/24mm": "24mm wide-angle cinema prime with tactile proximity",
    "/28mm": "28mm street-documentary focal length with natural field of view",
    "/35mm": "35mm classic narrative cinema prime lens",
    "/50mm": "50mm human-vision standard prime with natural proportions",
    "/85mm": "85mm f/1.4 portrait prime with creamy circular bokeh",
    "/100mm": "100mm macro telephoto prime isolating fine craft details",
    "/135mm": "135mm telephoto compression stacking background layers",
    "/200mm": "200mm long-telephoto lens compressing distant atmosphere",
    "/anamorphic": "2x anamorphic cinema lens with oval bokeh and horizontal blue streak flares",
    "/vintage": "vintage Cooke Speed Panchro glass with warm edge halation",
    "/fisheye": "ultra-wide 8mm circular fisheye distortion",
    "/shallowdof": "f/1.2 razor-thin depth of field melting background into bokeh",
    "/deepdof": "f/11 deep-focus cinematography sharp from foreground to infinity",
    "/bokeh": "luminous specular background bokeh spheres",
    # Lighting & Atmosphere
    "/goldenhour": "warm low-angle golden-hour sunlight with long amber shadows",
    "/bluehour": "twilight cobalt blue-hour ambient sky with warm practical tungsten glow",
    "/chiaroscuro": "dramatic Caravaggio chiaroscuro high-contrast single-key lighting",
    "/rembrandt": "classic 45-degree Rembrandt key light with cheek triangle highlight",
    "/rimlight": "crisp hair and shoulder rim backlight separating subject from dark background",
    "/backlight": "powerful motivated逆光 backlight creating translucent edge glow",
    "/lowkey": "moody low-key cinema lighting with 8:1 shadow-to-fill ratio",
    "/highkey": "bright commercial high-key softbox studio illumination",
    "/neon": "cyberpunk bi-color magenta and cyan wet-pavement neon reflections",
    "/volumetric": "dense volumetric Tyndall light beams cutting through atmospheric haze",
    "/godrays": "crepuscular sunbeams streaming through architectural windows",
    "/candlelight": "warm flickering 1800K candlelight with organic shadow falloff",
    "/moonlight": "cool silvery 5600K moonlight casting crisp night shadows",
    "/softbox": "large diffused overhead octabox beauty lighting",
    "/hardlight": "direct theatrical Fresnel hard spotlight with razor-sharp shadow edges",
    "/practicals": "motivated warm in-frame practical lamps and sconces",
    "/neonnoir": "rain-slicked neo-noir sodium-vapor and teal neon contrast",
    "/studio": "controlled 3-point commercial studio cyclorama lighting",
    "/overcast": "giant natural overcast sky diffusion with zero harsh shadows",
    "/sunset": "fiery crimson-gold horizon sunset backlighting",
    "/sunrise": "crisp misty dawn sunrise with cool shadows and warm highlights",
    "/dappled": "organic dappled sunlight filtering through wind-blown tree leaves",
    "/cyberlight": "holographic RGB screen-glow illuminating subject face",
    "/firelight": "dynamic dancing amber hearth firelight glow",
    # Film Stocks, Cameras & Color Grades (Borderless Full-Bleed Optical Descriptions — Zero Stock Rebate Text)
    "/arri": "full-bleed borderless large-format digital cinema sensor with wide dynamic range",
    "/red": "full-bleed borderless large-format 8K cinema optics with crisp micro-contrast",
    "/venice": "full-bleed borderless dual-base low-light cinema optics with natural skin roll-off",
    "/c500": "full-bleed borderless full-frame natural color science cinema capture",
    "/kodak2383": "full-bleed borderless warm theatrical print grade with rich shadow contrast and subtle halation",
    "/fuji": "full-bleed borderless soft pastel cinema highlight roll-off",
    "/35mmfilm": "full-bleed borderless cinema frame with subtle organic micro-texture and warm highlight halation",
    "/16mmfilm": "textured documentary cinema warmth in a full-bleed borderless frame",
    "/8mmfilm": "nostalgic warm vintage home-cinema color palette in a full-bleed borderless frame",
    "/tealorange": "blockbuster complementary teal shadows and warm amber skin tones",
    "/bleachbypass": "gritty silver-retention bleach-bypass desaturated high-contrast grade",
    "/monochrome": "high-contrast Leica Monochrom silver-gelatin black and white",
    "/noir": "high-contrast classic 1940s film noir monochrome shadows",
    "/pastel": "Wes Anderson symmetrical warm pastel color palette",
    "/warmgold": "luxury royal gold and deep espresso warm commercial grade",
    "/cybergrade": "obsidian dark slate with electric cyan and violet accents",
    "/rec709": "true-to-life calibrated broadcast Rec.709 neutral color science",
    "/hdr": "16-stop high dynamic range specular highlights and deep shadow detail",
    "/vhs": "1990s analog VHS tape scanlines and chroma bleed",
    "/polaroid": "instant-film creamy highlights and warm faded blacks",
    # Motion, Speed & Physics
    "/slowmo": "120fps high-speed Phantom Flex slow-motion physics capture",
    "/240fps": "ultra-slow 240fps fluid micro-droplet suspension in mid-air",
    "/speedramp": "dynamic speed-ramp accelerating at 1.8x then dropping to 0.4x on impact",
    "/timelapse": "compressed hyper-timelapse of moving clouds and city light trails",
    "/hyperlapse": "stabilized moving-camera architectural hyperlapse",
    "/stopmotion": "tactile 12fps handcrafted Dragonframe stop-motion animation feel",
    "/exploded_view": "precision engineering exploded-view assembly floating in mid-air",
    "/morph": "seamless geometric liquid-metal morph transition between forms",
    "/matchcut": "frame-accurate geometric match-cut preserving subject silhouette",
    "/whipcut": "invisible whip-pan hidden cut on peak motion blur",
    "/jcut": "J-cut audio lead where next scene's sound enters 0.15s before visual cut",
    "/lcut": "L-cut audio trail where voiceover resonates over incoming B-roll",
    "/loop": "seamless infinite visual loop matching final frame to frame 0",
    "/parallax": "multi-plane 2.5D foreground/midground/background depth parallax",
    "/zerog": "weightless zero-gravity floating product choreography",
    # Weather, Particles & Environmental VFX
    "/rain": "heavy cinematic rain streaks with wet asphalt specular puddles",
    "/mist": "low-lying morning ground mist swirling around subject ankles",
    "/fog": "dense atmospheric fog diffusing distant streetlights",
    "/smoke": "wispy aromatic steam and incense plumes rising in slow motion",
    "/steam": "curling hot espresso steam catching warm rim backlight",
    "/sparks": "glowing鍛造 ember sparks drifting across dark foreground",
    "/dust": "illuminated floating dust motes dancing inside a sunbeam",
    "/snow": "gentle falling snowflakes catching warm shopfront light",
    "/wind": "dynamic breeze rippling fabric and hair with natural physics",
    "/waterdrop": "crystalline water splash crown frozen at peak surface tension",
    "/goldleaf": "shimmering 24k gold-leaf particles drifting in dark studio air",
    "/confetti": "celebratory metallic confetti shower in slow motion",
    "/lensflare": "subtle organic optical lens flare from warm key source",
    "/wetstreet": "mirror-like rain-soaked cobblestone reflections at night",
    "/sandstorm": "blowing golden desert dune sand particles catching low sun",
    # 3D, UI, Typography & Stage Styles
    "/3drender": "physically based Octane/Redshift 3D studio render with subsurface scattering",
    "/unreal5": "Unreal Engine 5 Lumen global illumination and Nanite micro-geometry",
    "/blender": "Blender 4.5 Cycles procedural shader and clean studio lighting",
    "/clay": "tactile matte claymation shader with subtle thumbprint micro-texture",
    "/lowpoly": "stylized geometric low-poly isometric diorama",
    "/cel": "hand-drawn 2D anime cel-shaded linework with dynamic smears",
    "/glassui": "frosted acrylic glassmorphism UI cards with specular borders",
    "/keynote": "Apple Keynote dark-mode precision typography and spring physics",
    "/blueprint": "technical CAD cyan-on-navy engineering blueprint schematic",
    "/inksketch": "expressive sumi-e black ink brush strokes on textured rice paper",
    "/papercut": "layered craft paper-cut shadowbox diorama with drop shadows",
    "/swiss": "International Typographic Style bold grid and asymmetric hierarchy",
    "/brutal": "neo-brutalist high-contrast raw Swiss grid with bold strokes",
    "/terminal": "crisp developer CLI terminal window with syntax highlighting",
    "/hologram": "translucent volumetric sci-fi holographic projection",
    "/kashida": "pixel-sliced Arabic tatweel typography extending behind subject head",
    "/headout": "subject head breaking out above card border for 3D depth pop",
    # Resolution, Aspect Ratio & Audio Flags
    "/4k": "ultra-sharp 4K UHD master resolution with pristine micro-texture",
    "/8k": "8K large-format master resolution with zero compression artifacts",
    "/60fps": "butter-smooth 60fps progressive motion cadence",
    "/24fps": "classic 24fps cinema shutter (180-degree shutter angle)",
    "/9x16": "full-bleed borderless vertical portrait composition filling 100% of the canvas edge-to-edge",
    "/16x9": "full-bleed borderless widescreen horizontal composition filling 100% of the canvas edge-to-edge",
    "/21x9": "ultra-wide 2.39:1 anamorphic theatrical widescreen",
    "/1x1": "square 1:1 (1080x1080) social feed composition",
    "/4x5": "portrait 4:5 (1080x1350) editorial feed composition",
    "/ar": "aspect ratio override flag",
    "/asmr": "hyper-detailed close-up ASMR acoustic foley (crisp pour, fizz, tap)",
    "/dolby": "wide spatial stereo soundstage with sub-bass impact",
    "/cleanplate": "clean background plate with 35% negative space for RTL Arabic overlays",
    "/safezone": "strict 9:16 platform safe-zone framing keeping central 80% clear of UI",
    "/ugc": "authentic creator-shot iPhone 16 Pro UGC natural daylight aesthetic",
    "/packshot": "hero commercial tabletop packshot with revolving specular rim light",
    "/knolling": "symmetrical 90-degree overhead knolling arrangement of components",
}


# v8.0.0 Extended Post-Production, Scientific & On-Demand Tool Registry (keeps ECOSYSTEM_22_TOOLS_REGISTRY == 22)
DUAL_LOUDNESS_TARGETS: Dict[str, float] = {
    "own_human_voice_lufs": -20.0,
    "ai_tts_and_commercial_lufs": -14.0,
    "human_true_peak_dbtp": -1.0,
    "commercial_true_peak_dbtp": -1.5,
}

AUTONOMOUS_14_PIPELINES: Tuple[str, ...] = (
    "route_1_generative_cinema",
    "route_2_talking_head_reel",
    "route_3_motion_stage_60fps",
    "route_4_silent_broll_montage",
    "route_5_multicam_podcast",
    "route_6_3d_device_explainer",
    "route_7_documentary_montage",
    "route_8_character_animation_ink_theater",
    "route_9_3d_world_generation",
    "route_10_reference_video_cloner",
    "route_11_avatar_spokesperson",
    "route_12_localization_dub",
    "route_13_product_review_reel",
    "route_14_isometric_machine_explainer",
)

ECOSYSTEM_EXTENDED_TOOLS_REGISTRY: Dict[str, Dict[str, Any]] = {
    **ECOSYSTEM_22_TOOLS_REGISTRY,
    "manim_ce": {
        "category": "3d_motion",
        "name": "Manim Community Edition (AST-Verified)",
        "automation": "manim -qh --transparent + scan_generated_code_ast security gate",
    },
    "hyperframes_cli": {
        "category": "3d_motion",
        "name": "HyperFrames HTML/CSS/GSAP Engine",
        "automation": "npx hyperframes check --json --snapshots + Cut the Curve ledger.json + @hyperframes/shader-transitions",
    },
    "browser_nle_studio": {
        "category": "nle_post",
        "name": "CineFlow On-Demand Browser NLE Studio",
        "automation": "on_demand_tool_synthesizer.py synthesize browser_nle_studio (non-destructive spine + WebAudio SFX)",
    },
    "ffmpeg_filtergraph": {
        "category": "nle_post",
        "name": "FFmpeg Zero-Loss Post Engine",
        "automation": "post_production_engine.py (Scale-to-COVER + yuv444p bt709/tv + -20/-14 LUFS linear loudnorm)",
    },
}

# v8.1.0 Provider Refresh (2026-10-23) & HyperFrames Official 9-Skill Manifest
PROVIDER_REFRESH_2026_10_23: Dict[str, Dict[str, Any]] = {
    "elevenlabs_v4_dialogue": {
        "category": "voice_dialogue",
        "name": "ElevenLabs v4 Text-to-Dialogue",
        "capability": "Multi-speaker conversational TTS with overlapping turn cues and Arabic emotional prosody",
    },
    "flux_3_fibo_2": {
        "category": "keyframe_image",
        "name": "FLUX 3 / Bria Fibo 2 Structured Layout",
        "capability": "Deterministic JSON-controlled composition and brand-typography reference frames",
    },
    "vidu_q4": {
        "category": "generative_video",
        "name": "Vidu Q4 Multi-Entity Reference Video",
        "capability": "Up to 7 simultaneous entity references with fast storyboard-to-motion adherence",
    },
    "grok_imagine_1_5": {
        "category": "ideation_motion",
        "name": "Grok Imagine 1.5",
        "capability": "Rapid stylized concept-board and social hook motion ideation",
    },
    "bmts_lite_local": {
        "category": "local_montage",
        "name": "BMTS-Lite Audio-Led Beat Montage",
        "capability": "Zero-API local B-roll beat montage locked within <= 120ms of musical transients",
    },
}

HYPERFRAMES_9_OFFICIAL_SKILLS: Tuple[str, ...] = (
    "hyperframes",
    "hyperframes-cli",
    "hyperframes-registry",
    "media-use",
    "reverse-any-video",
    "style-sampling",
    "slideshow",
    "remotion-to-hyperframes",
    "figma",
)

# Never run `npx skills add ... --all` inside a HyperFrames repo checkout (wipes skills/); use:
HYPERFRAMES_SKILLS_UPDATE_COMMAND: str = "npx hyperframes skills update"

# v9.0.0 — Flow Music (flowmusic.app), Google AI Studio (aistudio.google.com) & Zero-Collision Plugin Hub
GOOGLE_FLOW_STUDIO_URL: str = "https://flow.google.com/"
FLOWMUSIC_APP_URL: str = "https://www.flowmusic.app/"
GOOGLE_AI_STUDIO_URL: str = "https://aistudio.google.com/"

AUTONOMOUS_16_PIPELINES: Tuple[str, ...] = (
    *AUTONOMOUS_14_PIPELINES,
    "route_15_flowmusic_song_and_score",
    "route_16_aistudio_voiceover_and_multimodal_studio",
)

AUTONOMOUS_17_PIPELINES: Tuple[str, ...] = (
    *AUTONOMOUS_16_PIPELINES,
    "route_17_academic_project_video",
)

AUTONOMOUS_18_PIPELINES: Tuple[str, ...] = (
    *AUTONOMOUS_17_PIPELINES,
    "route_18_audio_to_video_director",
)

ARABIC_STUDIO_OPEN_OFL_COUNT: int = 29
ARABIC_STUDIO_TOTAL_FONTS: int = 43

ACADEMIC_FORMAT_ZONES: Dict[str, Any] = {
    "16:9": {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "header": {"x_min": 80, "x_max": 1840, "y_min": 40, "y_max": 140, "font_px_range": (36, 48)},
        "stage": {"x_min": 80, "x_max": 1840, "y_min": 165, "y_max": 835},
        "caption": {"x_min": 120, "x_max": 1800, "y_min": 860, "y_max": 1020, "font_px_range": (44, 64)},
    },
    "9:16": {
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "optical_center_x": 510,
        "safe_text_x": (105, 915),
        "hook": {"x_min": 105, "x_max": 915, "y_min": 276, "y_max": 540, "font_px_range": (96, 132)},
        "stage": {"x_min": 105, "x_max": 915, "y_min": 560, "y_max": 1120},
        "caption": {"x_min": 105, "x_max": 915, "y_min": 1140, "y_max": 1480, "font_floor_px": 68, "burst_floor_px": 104},
    },
}

STANDALONE_ECOSYSTEM_SKILLS_MAP: Dict[str, Dict[str, Any]] = {
    "academic-project-videos": {
        "display_name": "Academic & University Project Videos Studio (16:9 & 9:16, Mayer 6 Principles)",
        "modes": ("school_presentation", "graduation_capstone", "research_explainer", "stem_formula_walkthrough"),
        "delegated_skills": (
            "course-editor",
            "explainer-producer",
            "explainer-video",
            "manim-composer",
            "manimce-best-practices",
            "beautiful-mermaid",
            "d3-viz",
            "chart-animation",
            "animated-infographic",
            "frametell-story-pages",
            "arabic-html-presentation",
            "slideshow",
            "hyperframes",
        ),
    },
    "audio-to-video-director": {
        "display_name": "Audio-to-Video Director (FFmpeg/Python DSP Study, 7-Genre Classification & 16:9/9:16 Montage)",
        "genres": (
            "latmiya_hussainiya",
            "islamic_nasheed",
            "song_vocal",
            "instrumental_music",
            "lecture_khutbah",
            "podcast_dialogue",
            "spoken_word_or_general",
        ),
        "formats": ("16:9", "9:16"),
        "pipeline_route": "route_18_audio_to_video_director",
    },
    "psychological-metaphor-reels": {
        "display_name": "Flagship Multi-Domain Arabic 9:16 Reels Studio (9 Domains, 43-Font / 29-OFL Fallback)",
        "domains": (
            "psychology",
            "technology",
            "history",
            "society",
            "stories",
            "economics",
            "science_cosmos",
            "philosophy_models",
            "mystery_forensics",
        ),
    },
}

ECOSYSTEM_EXTENDED_TOOLS_REGISTRY["flowmusic_app"] = {
    "category": "music_and_songs",
    "name": "Google Labs Flow Music (flowmusic.app/s)",
    "automation": "Lyria 4 (48kHz WAV, up to 307s) + Gemini ProducerAI custom songs, single-stem vocal-pocket instrumentals, BPM montage tracks & vocal/instrumental stems",
}
ECOSYSTEM_EXTENDED_TOOLS_REGISTRY["google_ai_studio"] = {
    "category": "voice_and_multimodal",
    "name": "Google AI Studio (aistudio.google.com)",
    "automation": "Gemini 3.8 Flash TTS (40 vocal tags, 2000+ voices), Nano Banana 3 (RGBA transparent), Omni 1.2 Flash (up to 4K via Interactions API), Lyria 4 (48kHz), Genie 4, Decision 1 / Transcribe 1 / Robotics-ER 2 forensic video QA",
}

ARABIC_STUDIO_FONT_VAULT_DIR: str = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").as_posix()

EXTERNAL_MCP_SERVERS_ECOSYSTEM: Dict[str, Dict[str, str]] = {
    "flow-connector": {
        "repo": "https://flow.google.com/",
        "transport": "stdio",
        "entrypoint": "flow-auto-mcp",
        "role": "Browser-session bridge for https://flow.google.com/ (flow_status, flow_generate, flow_get_job, flow_list_jobs: Nano Banana 3 2K images & Omni 1.2 Flash / Veo 3.1 9:16/16:9 videos)",
    },
    "cineflow-craft-mcp": {
        "repo": "https://github.com/husainalmualif/cineflow-ai-studio",
        "transport": "stdio",
        "entrypoint": "mcp/craft_stdio_server.py",
        "role": "Zero-dependency Python stdlib MCP server exposing 21 CineFlow Pre-Flight Shot Feasibility, Typography Linter, 4-Layer Cognitive Director, Academic Project Video Planner, Editing Craft, Beat-EDL, 43-Font Vault (29 SIL OFL 1.1 + 14 Optional Local), Depth Reels, Google Flow, Flow Music, AI Studio & CapCut Draft tools",
    },
    "capcut-drafts": {
        "repo": "https://github.com/JmsLdrn/capcut-mcp",
        "transport": "stdio",
        "entrypoint": "src/server.js",
        "role": "Direct local CapCut Desktop draft reader/editor (17 tools: list/read/clone/add_video/add_text/add_audio/split/trim/validate/save)",
    },
    "capcut-pro-api": {
        "repo": "https://github.com/Atx-Guy/capcut-mcp-server",
        "transport": "stdio_or_streamable_http",
        "entrypoint": "dist/index.js",
        "role": "TypeScript MCP server driving VectCutAPI / CapCut Pro HTTP automation on CAPCUT_API_URL (11 tools: keyframes, subtitles, effects, stickers)",
    },
    "craft-cms": {
        "repo": "https://github.com/stimmtdigital/craft-mcp",
        "transport": "streamable_http_or_php_stdio",
        "entrypoint": "https://<craft-cms-host>/mcp",
        "role": "Craft CMS 5.12+ PHP 8.3 content/asset management & validated publishing MCP endpoint",
    },
}

INSTALLED_PLUGIN_ECOSYSTEM_MAP: Dict[str, Dict[str, Any]] = {
    "video-ad-editor": {
        "display_name": "Video Ad Editor (Arabic Reels, BiRefNet Cutout, Motion & Montage)",
        "skill_count": 6,
        "core_skills": ("video-ad-editor", "montage-video", "motion-video", "podcast-video", "review-video", "thumbnail-video"),
    },
    "b-studio": {
        "display_name": "B Studio (Arabic Video Edit & Timeline Studio)",
        "skill_count": 3,
        "core_skills": ("edit-studio", "studio-chat", "video-edit"),
    },
    "beat-sync-suite": {
        "display_name": "Beat-Sync, Song2MV, Google Flow Studio, CapCut Reels, Local FFmpeg & Effects Atlas Suite",
        "skill_count": 9,
        "core_skills": (
            "beat-sync-edit",
            "beatsync-engine",
            "song2mv",
            "google-flow-studio",
            "capcut-reels",
            "ffmpeg-skill",
            "video-agents-atlas",
            "audio-ducking",
            "caption-styling",
        ),
    },
    "arabic-creator-motion": {
        "display_name": "Arabic Motion Graphics, Hojas Studio, Content Studio & 43-Font Arabic Studio Vault",
        "skill_count": 11,
        "core_skills": (
            "arabic-motion-graphics",
            "hojas-studio",
            "arabic-typography-fonts",
            "arabic-hooks-library",
            "arabic-content-producer",
            "arabic-brand-voice",
            "arabic-culture-guide",
            "arabic-seo-distributor",
        ),
    },
    "claude-editing-reels": {
        "display_name": "Claude Editing Reels (3D Orbit, Behind-the-Person, Trial Reels & Creator Suite)",
        "skill_count": 22,
        "core_skills": (
            "behind-the-person",
            "orbit-reel",
            "shape-shift",
            "trial-reels",
            "ranking-list",
            "scene-switch",
            "picture-stack",
            "visual-notes",
            "tenfold-reel-edit",
            "creator-video",
        ),
    },
    "openmotion-huashu": {
        "display_name": "OpenMotion Director (104 Recipes), Huashu Launch Films & Code Motion",
        "skill_count": 28,
        "core_skills": (
            "huashu-motion",
            "openmotion",
            "openmotion-director",
            "openmotion-design-remix",
            "openmotion-template-to-video",
            "animated-infographic",
            "chart-animation",
            "repo-launch-video",
            "talking-head-b-roll",
            "lower-thirds",
        ),
    },
    "hyperframes": {
        "display_name": "HyperFrames Official Motion & Video Engine",
        "skill_count": 15,
        "core_skills": ("hyperframes", "hyperframes-cli", "hyperframes-registry", "media-use", "motion-doctrine", "cut-the-curve", "seam-craft", "reverse-any-video", "figma"),
    },
    "video-agent-skills": {
        "display_name": "Video Agent Creator Skills",
        "skill_count": 14,
        "core_skills": ("editing", "short-editing", "youtube-editing", "clips", "broll", "vox", "steal", "studio-script", "publish"),
    },
    "vidmoat-editing-craft": {
        "display_name": "Vidmoat Editing Craft & Specialists",
        "skill_count": 58,
        "core_skills": ("beat-sync", "speed-ramps", "camera-motion", "colour-grade", "sound-designer", "seamless-loop", "j-l-cuts", "pacing", "shortform-strategist"),
    },
    "openmontage-studio": {
        "display_name": "OpenMontage Media, 3D, GSAP, Remotion & AI Video Suite",
        "skill_count": 86,
        "core_skills": (
            "ffmpeg",
            "ffmpeg-video-edit",
            "openmontage-motion-graphics",
            "remotion-best-practices",
            "threejs-world-generation",
            "gsap-timeline",
            "manimce-best-practices",
            "openmontage-hyperframes-core",
            "openmontage-hyperframes-animation",
            "openmontage-lyria-api",
            "openmontage-gemini-omni",
        ),
    },
    "cineflow-filmmaker-pack": {
        "display_name": "CineFlow Filmmaker, Short-Film Pre-Flight, AI Studio Forensic QA & Explainer Director Pack",
        "skill_count": 38,
        "core_skills": (
            "make-the-film",
            "cinematic-film",
            "orkas-video-studio",
            "orkas-video-craft",
            "brief2mp4",
            "showtime-studio",
            "aistudio-media-director",
            "video-director",
            "vox-collage-director",
            "arabic-video-studio",
            "arabic-html-presentation",
            "krillinai-cli",
        ),
    },
}

# ---------------------------------------------------------------------------
# CineFlow AI Studio v12.0.0 — Universal Art Direction, Themes & 3-Tier Transitions
# ---------------------------------------------------------------------------
VIDEO_ARCHETYPES_8: Tuple[str, ...] = (
    "short_film_narrative",
    "poetic_elegy_nasheed",
    "commercial_tvc",
    "short_form_reel",
    "documentary_essay",
    "academic_explainer",
    "podcast_talking_head",
    "tech_product_launch",
)

DIRECTOR_THEME_PACKS_IDS: Tuple[str, ...] = (
    "obsidian_amber_sanctuary",
    "crimson_storm_anamorphic",
    "silver_rain_melancholy",
    "golden_desert_epic",
    "commercial_luxury_specular",
    "documentary_archival_film",
    "academic_swiss_clarity",
    "kinetic_reel_neon_punch",
)

TRANSITION_3TIER_IDS: Tuple[str, ...] = (
    "tier1_velocity_lens",
    "tier2_glsl_luma_burn",
    "tier3_continuity_optical",
)
