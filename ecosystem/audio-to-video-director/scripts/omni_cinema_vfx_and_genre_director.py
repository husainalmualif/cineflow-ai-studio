#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Omni-Cinema, 3D/2D Animation, Hyper-Realism,
12 Optical VFX Illusions, Sci-Fi, Mythological & Monumental Epic Filmmaking Director.

Pure-stdlib Python 3.9+, Apache-2.0, 100% project-agnostic & location-agnostic (`RULE #1`).
Unites all 8 major filmmaking domains under deterministic pre-flight and post-production craft:
  1. `3d_feature_animation` (Pixar/Stylized PBR, SSS, 12 Animation Principles, Blender 5.2/5.3 AgX)
  2. `2d_cel_and_anime_cinema` (12fps/8fps Sakuga on 24fps multi-plane pan, smears, impact frames, Grease Pencil)
  3. `hyper_real_live_action` (Anti-plastic epidermal/fabric micro-texture, motivated practicals, 180-deg shutter)
  4. `auteur_theatrical_cinema` (2.39:1 / 16:9 / 9:16 blocking, Chiaroscuro, Murch 51% Emotion, J/L pre-laps)
  5. `vfx_illusions_and_compositing` (12 VFX Trick Blueprints, 3-Layer VFX Ceiling, Voice-Lock vs Frames split)
  6. `scifi_and_futuristic_worlds` (Relational megastructure scale, 32-bit RGBA <bdi> HUDs, vacuum vs hull acoustics)
  7. `mythological_and_legendary_fantasy` (Weathered ancient materiality, creature physics, >=0.85 Tashkeel Fusha, Maqam)
  8. `monumental_epic_spectacle` (3-Plane Anti-Crowd-Melt Staging, Halving Climax Ladder & 1.5s Silence Drop)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "23.0.0"

ENGINE_VERSION: str = STUDIO_VERSION
ROOT_DIR: Path = Path(__file__).resolve().parent.parent
REGISTRY_PATH: Path = ROOT_DIR / "resources" / "cinema_genres_vfx_and_animation_registry.json"

VALID_MEDIA: Tuple[str, ...] = (
    "auto",
    "3d_animation",
    "2d_anime_cel",
    "hyper_real_live_action",
    "hybrid_vfx_live",
)

VALID_CINEMA_PILLARS: Tuple[str, ...] = (
    "3d_feature_animation",
    "2d_cel_and_anime_cinema",
    "hyper_real_live_action",
    "auteur_theatrical_cinema",
    "vfx_illusions_and_compositing",
    "scifi_and_futuristic_worlds",
    "mythological_and_legendary_fantasy",
    "monumental_epic_spectacle",
)

VALID_ASPECT_RATIOS: Tuple[str, ...] = ("2.39:1", "16:9", "9:16", "4:5", "1:1")

_SUPERLATIVE_SCALE_RE = re.compile(
    r"\b(?:huge|massive|colossal|giant|gigantic|towering|enormous|gargantuan|mammoth)\b",
    re.IGNORECASE,
)

_RAW_LENS_FSTOP_RE = re.compile(
    r"\b(?:\d{2,3}\s*mm\s*f/\d+(?:\.\d+)?|f/\d+(?:\.\d+)?|t/\d+(?:\.\d+)?|kodak\s*2383|vision3\s*\d+t|arri\s*alexa(?:\s*65|\s*35|\s*mini)?|red\s*v-raptor|sony\s*venice)\b",
    re.IGNORECASE,
)

_LITERAL_CREW_GEAR_RE = re.compile(
    r"\b(?:on\s+a\s+tripod|camera\s+tripod|film\s+crew|camera\s+rig|studio\s+softbox\s+stand|boom\s+mic)\b",
    re.IGNORECASE,
)

_NEGATIVE_EMITTER_RE = re.compile(
    r"\b(?:no|not|without|zero)\s+(?:fire|flames?|smoke|lasers?|sparks?|glowing(?:\s+[a-z]+)?|thrusters?)\b",
    re.IGNORECASE,
)

_VFX_TRICK_KEYWORDS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("vfx_03_bullet_time_orbital_freeze", ("بولت تايم", "تجميد الزمن", "توقف الزمن", "bullet time", "bullet-time", "time freeze", "frozen rain")),
    ("vfx_04_impossible_portal_match_cut", ("بوابة", "انتقال مكاني", "مرآة سحرية", "portal", "doorway transition", "dimensional")),
    ("vfx_02_start_to_end_morph_transformation", ("تحول", "مسخ", "تغير شكل", "morph", "transform", "shapeshift", "metamorphosis")),
    ("vfx_08_elemental_destruction_and_shockwave", ("انفجار", "تدمير", "موجة صدمة", "تحطم", "انهيار", "destruction", "explosion", "shockwave", "shatter", "collapse")),
    ("vfx_05_zero_gravity_inertia_suspension", ("انعدام الجاذبية", "طفو", "فضاء خارجي", "zero gravity", "zero-g", "weightless", "floating")),
    ("vfx_06_forced_perspective_scale_illusion", ("عملاق", "عمالقة", "صرح", "مجسم ضخم", "colossus", "titan", "megastructure", "forced perspective")),
    ("vfx_07_spill_free_chroma_and_cryptomatte", ("كروما", "شاشة خضراء", "شاشة زرقاء", "تفريغ", "chroma", "green screen", "blue screen", "cryptomatte", "keying")),
    ("vfx_09_clone_multiplicity_locked_plate", ("استنساخ", "نسختين", "توأم", "clone", "multiplicity", "twin interaction")),
    ("vfx_10_scale_macro_to_cosmic_zoom", ("من الذرة", "زوم لا نهائي", "من العين إلى الفضاء", "macro to cosmic", "infinite zoom", "zoom through")),
    ("vfx_11_holographic_light_interaction", ("هولوغرام", "شاشة طائرة", "واجهة مستقبلية", "hologram", "holographic", "fui", "hud")),
    ("vfx_12_chrono_time_reversal_and_slit_time", ("عكس الزمن", "الزمن المعكوس", "يرجع للخلف", "time reversal", "reverse time", "tenet", "rewinding")),
    ("vfx_01_invisible_whip_and_pillar_wipe", ("قطع خفي", "لقطة واحدة", "ويب بان", "invisible cut", "one-take", "whip pan", "pillar wipe")),
)


SUPPORTED_ROUTER_PROFILES: Tuple[str, ...] = (
    "02_product_showcase_cgi",
    "07_cinema_short_films",
    "08_action_scifi_vfx",
    "12_music_poetic_visuals",
)


def _resolve_router_profile_id(primary_pillar_id: str, brief: str) -> str:
    """Map an 8-Pillar cinema classification to one of the 4 allowed isolated Router Profiles."""
    text = (brief or "").strip().lower()
    product_kws = ("product", "macro", "packshot", "tabletop", "perfume", "cgi product", "منتج", "ماكرو", "عطر", "مشويات", "أغذية")
    poetic_kws = ("music video", "poetic", "elegy", "nasheed", "فيديو كليب", "قصيدة", "نشيد", "رثاء", "موسيقى تصويرية")
    action_kws = ("action", "combat", "sword", "battle", "chase", "duel", "أكشن", "قتال", "معركة", "سيف", "سيوف", "مطاردة")

    if any(kw in text for kw in product_kws):
        return "02_product_showcase_cgi"
    if any(kw in text for kw in poetic_kws):
        return "12_music_poetic_visuals"
    if primary_pillar_id in (
        "scifi_and_futuristic_worlds",
        "vfx_illusions_and_compositing",
        "monumental_epic_spectacle",
    ) or any(kw in text for kw in action_kws):
        return "08_action_scifi_vfx"
    return "07_cinema_short_films"


def load_cinema_genres_vfx_registry() -> Dict[str, Any]:
    """Load the v23.0.0 8-Pillar Cinema, Animation & 12-VFX Illusions Registry."""
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def list_cinema_pillars_and_vfx_tricks(category: Optional[str] = None) -> Dict[str, Any]:
    """List all 8 cinema pillars and/or all 12 VFX optical illusion blueprints."""
    reg = load_cinema_genres_vfx_registry()
    pillars = list(reg["eight_cinema_pillars"].values())
    tricks = list(reg["twelve_vfx_illusion_blueprints"])
    cat = (category or "all").strip().lower()
    if cat == "pillars":
        return {"engine_version": ENGINE_VERSION, "pillar_count": len(pillars), "pillars": pillars}
    if cat in ("vfx", "tricks"):
        return {"engine_version": ENGINE_VERSION, "vfx_trick_count": len(tricks), "vfx_tricks": tricks}
    return {
        "engine_version": ENGINE_VERSION,
        "pillar_count": len(pillars),
        "vfx_trick_count": len(tricks),
        "pillars": pillars,
        "vfx_tricks": tricks,
        "preferred_nle_targets": reg["preferred_nle_targets"],
    }


def _detect_pillars_and_medium(
    brief: str,
    *,
    medium: str = "auto",
    genre: str = "auto",
) -> Tuple[str, str, List[str]]:
    """Resolve primary cinema pillar, medium class, and secondary compound pillars from brief + hints."""
    reg = load_cinema_genres_vfx_registry()
    pillars_map = reg["eight_cinema_pillars"]
    text = (brief or "").strip().lower()

    explicit_genre = (genre or "auto").strip().lower()
    alias_map = {
        "3d": "3d_feature_animation",
        "3d_animation": "3d_feature_animation",
        "3d_feature_animation": "3d_feature_animation",
        "2d": "2d_cel_and_anime_cinema",
        "2d_anime": "2d_cel_and_anime_cinema",
        "anime": "2d_cel_and_anime_cinema",
        "2d_cel_and_anime_cinema": "2d_cel_and_anime_cinema",
        "realistic": "hyper_real_live_action",
        "hyperreal": "hyper_real_live_action",
        "hyper_real_live_action": "hyper_real_live_action",
        "cinematic": "auteur_theatrical_cinema",
        "auteur": "auteur_theatrical_cinema",
        "auteur_theatrical_cinema": "auteur_theatrical_cinema",
        "vfx": "vfx_illusions_and_compositing",
        "vfx_illusions_and_compositing": "vfx_illusions_and_compositing",
        "scifi": "scifi_and_futuristic_worlds",
        "sci_fi": "scifi_and_futuristic_worlds",
        "sci-fi": "scifi_and_futuristic_worlds",
        "scifi_and_futuristic_worlds": "scifi_and_futuristic_worlds",
        "mythic": "mythological_and_legendary_fantasy",
        "mythological": "mythological_and_legendary_fantasy",
        "fantasy": "mythological_and_legendary_fantasy",
        "mythological_and_legendary_fantasy": "mythological_and_legendary_fantasy",
        "epic": "monumental_epic_spectacle",
        "monumental_epic_spectacle": "monumental_epic_spectacle",
    }

    matched: List[str] = []
    # Score keyword hits across all 8 pillars
    scores: List[Tuple[int, str]] = []
    for pid, pdata in pillars_map.items():
        hits = 0
        for kw in pdata.get("keywords_ar", []):
            if kw.lower() in text:
                hits += 2
        for kw in pdata.get("keywords_en", []):
            if kw.lower() in text:
                hits += 2
        if hits > 0:
            scores.append((hits, pid))

    scores.sort(key=lambda item: (-item[0], VALID_CINEMA_PILLARS.index(item[1])))
    matched = [pid for _, pid in scores]

    if explicit_genre in alias_map:
        primary_pillar = alias_map[explicit_genre]
        if primary_pillar not in matched:
            matched.insert(0, primary_pillar)
    elif matched:
        primary_pillar = matched[0]
    else:
        primary_pillar = "auteur_theatrical_cinema"
        matched = [primary_pillar]

    explicit_med = (medium or "auto").strip().lower()
    med_aliases = {
        "3d": "3d_animation",
        "3d_animation": "3d_animation",
        "2d": "2d_anime_cel",
        "anime": "2d_anime_cel",
        "2d_anime_cel": "2d_anime_cel",
        "realistic": "hyper_real_live_action",
        "live_action": "hyper_real_live_action",
        "hyper_real_live_action": "hyper_real_live_action",
        "hybrid": "hybrid_vfx_live",
        "vfx": "hybrid_vfx_live",
        "hybrid_vfx_live": "hybrid_vfx_live",
    }
    if explicit_med in med_aliases:
        resolved_medium = med_aliases[explicit_med]
        # Ensure corresponding medium pillar is included in compound pillars
        if resolved_medium == "3d_animation" and "3d_feature_animation" not in matched:
            matched.append("3d_feature_animation")
        elif resolved_medium == "2d_anime_cel" and "2d_cel_and_anime_cinema" not in matched:
            matched.append("2d_cel_and_anime_cinema")
        elif resolved_medium == "hyper_real_live_action" and "hyper_real_live_action" not in matched:
            matched.append("hyper_real_live_action")
    elif "3d_feature_animation" in matched:
        resolved_medium = "3d_animation"
    elif "2d_cel_and_anime_cinema" in matched:
        resolved_medium = "2d_anime_cel"
    else:
        resolved_medium = str(pillars_map[primary_pillar]["medium_class"])

    secondary = [p for p in matched if p != primary_pillar]
    return primary_pillar, resolved_medium, secondary


def _select_vfx_trick(
    brief: str,
    *,
    vfx_trick: str = "auto",
    primary_pillar: str = "auteur_theatrical_cinema",
) -> Dict[str, Any]:
    """Select the optimal VFX optical illusion blueprint from the 12 registered tricks."""
    reg = load_cinema_genres_vfx_registry()
    tricks = list(reg["twelve_vfx_illusion_blueprints"])
    by_id = {str(t["id"]): t for t in tricks}

    req = (vfx_trick or "auto").strip().lower()
    if req != "auto":
        if req in by_id:
            return by_id[req]
        for tid, tobj in by_id.items():
            if req in tid.lower():
                return tobj
        raise ValueError(f"Unknown vfx_trick '{vfx_trick}'. Valid IDs: {sorted(by_id.keys())}")

    text = (brief or "").strip().lower()
    for tid, kws in _VFX_TRICK_KEYWORDS:
        if any(k in text for k in kws):
            return by_id[tid]

    pillar_defaults = {
        "scifi_and_futuristic_worlds": "vfx_11_holographic_light_interaction",
        "mythological_and_legendary_fantasy": "vfx_02_start_to_end_morph_transformation",
        "monumental_epic_spectacle": "vfx_08_elemental_destruction_and_shockwave",
        "vfx_illusions_and_compositing": "vfx_03_bullet_time_orbital_freeze",
        "3d_feature_animation": "vfx_04_impossible_portal_match_cut",
        "2d_cel_and_anime_cinema": "vfx_01_invisible_whip_and_pillar_wipe",
        "hyper_real_live_action": "vfx_01_invisible_whip_and_pillar_wipe",
        "auteur_theatrical_cinema": "vfx_01_invisible_whip_and_pillar_wipe",
    }
    return by_id[pillar_defaults.get(primary_pillar, "vfx_01_invisible_whip_and_pillar_wipe")]


def translate_scale_and_optics_for_flow(
    prompt_text: str,
    *,
    pillar_id: str = "auteur_theatrical_cinema",
    aspect_ratio: str = "2.39:1",
) -> Dict[str, Any]:
    """Rewrite Flow credit-wasting traps (scale superlatives, lens/f-stop codes, literal rigs, negative emitters)
    into relational architectural/human-ratio scale anchors and borderless optical physics.
    """
    reg = load_cinema_genres_vfx_registry()
    rel_dict = reg["relational_scale_dictionary"]["domain_replacements"]
    scale_clause = rel_dict.get(pillar_id, rel_dict["default_cinema"])
    aspect_cfg = reg["aspect_ratio_contracts"].get(aspect_ratio, reg["aspect_ratio_contracts"]["16:9"])

    raw = (prompt_text or "").strip()
    rewrites: List[Dict[str, str]] = []
    cleaned = raw

    if _SUPERLATIVE_SCALE_RE.search(cleaned):
        found = sorted({m.group(0) for m in _SUPERLATIVE_SCALE_RE.finditer(cleaned)})
        cleaned = _SUPERLATIVE_SCALE_RE.sub("monumentally proportioned", cleaned)
        cleaned = f"{cleaned.rstrip('. ')}. Relational scale lock: {scale_clause}."
        rewrites.append({
            "trap": "CAUSE_2_SCALE_SUPERLATIVE_MORPH_TRAP",
            "replaced_tokens": ", ".join(found),
            "fix_applied": scale_clause,
        })

    if _RAW_LENS_FSTOP_RE.search(cleaned):
        found = sorted({m.group(0) for m in _RAW_LENS_FSTOP_RE.finditer(cleaned)})
        cleaned = _RAW_LENS_FSTOP_RE.sub(
            "shallow cinema focal plane isolating subject micro-texture against smooth background bokeh",
            cleaned,
        )
        rewrites.append({
            "trap": "PILLAR_5_RAW_LENS_OR_STOCK_REBATE_CODE",
            "replaced_tokens": ", ".join(found),
            "fix_applied": "Translated raw lens/f-stop/camera-brand codes into borderless optical physics.",
        })

    if _LITERAL_CREW_GEAR_RE.search(cleaned):
        found = sorted({m.group(0) for m in _LITERAL_CREW_GEAR_RE.finditer(cleaned)})
        cleaned = _LITERAL_CREW_GEAR_RE.sub("locked zero-translation architectural framing", cleaned)
        rewrites.append({
            "trap": "CAUSE_3_LITERAL_EQUIPMENT_DRAW_TRAP",
            "replaced_tokens": ", ".join(found),
            "fix_applied": "Replaced literal camera/crew equipment nouns with camera-motion behavior.",
        })

    if _NEGATIVE_EMITTER_RE.search(cleaned):
        found = sorted({m.group(0) for m in _NEGATIVE_EMITTER_RE.finditer(cleaned)})
        cleaned = _NEGATIVE_EMITTER_RE.sub("cool unlit dark surface resting in ambient shadow", cleaned)
        rewrites.append({
            "trap": "CAUSE_8_NEGATIVE_EMITTER_PRIMING_TRAP",
            "replaced_tokens": ", ".join(found),
            "fix_applied": "Replaced negative emitter priming with positive unlit physical state.",
        })

    if "full-bleed borderless" not in cleaned.lower():
        cleaned = f"{cleaned.rstrip('. ')}. {aspect_cfg['optical_signature']}."

    return {
        "original_prompt": raw,
        "sanitized_flow_prompt": cleaned,
        "rewrite_count": len(rewrites),
        "rewrites": rewrites,
        "aspect_ratio": aspect_ratio,
        "pillar_id": pillar_id,
    }


def _build_epic_halving_rhythm_ladder(duration_s: float, pillar_id: str) -> Dict[str, Any]:
    """Build a 4-Act dramatic arc with Halving Climax Cut Ladder and Acoustic Silence Drop."""
    dur = max(12.0, float(duration_s))
    is_high_spectacle = pillar_id in (
        "monumental_epic_spectacle",
        "scifi_and_futuristic_worlds",
        "mythological_and_legendary_fantasy",
        "vfx_illusions_and_compositing",
        "2d_cel_and_anime_cinema",
    )
    silence_drop_dur = 1.5 if dur >= 24.0 else 0.9
    climax_hit_s = round(dur * 0.78, 2)
    silence_start_s = round(max(4.0, climax_hit_s - silence_drop_dur), 2)

    return {
        "total_duration_s": round(dur, 2),
        "halving_ladder_active": is_high_spectacle,
        "acts": [
            {
                "act": "Act_1_World_Anchor_and_Hook",
                "window_s": [0.0, round(dur * 0.24, 2)],
                "avg_shot_length_s": 2.8 if is_high_spectacle else 3.4,
                "editorial_rule": "In Media Res visual hook + World Anchor scale reveal + J-cut atmospheric drone pre-lap",
            },
            {
                "act": "Act_2_Character_Stakes_and_Escalation",
                "window_s": [round(dur * 0.24, 2), round(dur * 0.58, 2)],
                "avg_shot_length_s": 1.8 if is_high_spectacle else 2.6,
                "editorial_rule": "Murch 51% Emotion OTS/CU exchanges + motivated ostinato build + <=2 prop actions per shot",
            },
            {
                "act": "Act_3_Halving_Build_and_Silence_Drop",
                "window_s": [round(dur * 0.58, 2), climax_hit_s],
                "cut_cadence_halving_s": [1.4, 0.9, 0.55, 0.28] if is_high_spectacle else [2.0, 1.4, 1.0],
                "acoustic_silence_drop": {
                    "enabled": is_high_spectacle,
                    "start_s": silence_start_s,
                    "end_s": climax_hit_s,
                    "duration_s": round(climax_hit_s - silence_start_s, 2),
                    "audio_rule": "Mute orchestral/synth stems completely; keep only close breath, wind, or single heartbeat transient",
                },
            },
            {
                "act": "Act_4_Monumental_Climax_and_Resonant_Resolve",
                "window_s": [climax_hit_s, round(dur, 2)],
                "avg_shot_length_s": 2.4,
                "editorial_rule": "Downbeat climax impact (+1f sub-bass braam / VFX apex) -> resonant wide pull-back & borderless title lockup",
            },
        ],
    }


def route_omni_cinema_production(
    brief: str,
    *,
    medium: str = "auto",
    genre: str = "auto",
    vfx_trick: str = "auto",
    aspect_ratio: str = "2.39:1",
    duration_s: float = 45.0,
    dialect: str = "CLASSICAL_FUSHA",
    use_local_wan22_fallback: bool = False,
    vram_gb: float = 12.0,
) -> Dict[str, Any]:
    """Compile a complete 6-Department Master Film Production Bible across any medium & genre."""
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise ValueError(f"Unsupported aspect_ratio '{aspect_ratio}'. Valid: {VALID_ASPECT_RATIOS}")

    reg = load_cinema_genres_vfx_registry()
    primary_pillar_id, resolved_medium, secondary_pillars = _detect_pillars_and_medium(
        brief, medium=medium, genre=genre
    )
    pillar = reg["eight_cinema_pillars"][primary_pillar_id]
    medium_pillar_map = {
        "3d_animation": reg["eight_cinema_pillars"]["3d_feature_animation"],
        "2d_anime_cel": reg["eight_cinema_pillars"]["2d_cel_and_anime_cinema"],
        "hyper_real_live_action": reg["eight_cinema_pillars"]["hyper_real_live_action"],
        "hybrid_vfx_live": pillar,
    }
    med_spec = medium_pillar_map.get(resolved_medium, pillar)
    aspect_cfg = reg["aspect_ratio_contracts"][aspect_ratio]
    trick_spec = _select_vfx_trick(brief, vfx_trick=vfx_trick, primary_pillar=primary_pillar_id)
    rel_scale = reg["relational_scale_dictionary"]["domain_replacements"].get(
        primary_pillar_id,
        reg["relational_scale_dictionary"]["domain_replacements"]["default_cinema"],
    )

    wan22_cfg = dict(reg["local_wan22_fallback_bridge"])
    pre_vfx_gate_s1_passed = (not use_local_wan22_fallback) or (float(vram_gb) >= 12.0)
    wan22_status = {
        "enabled": bool(use_local_wan22_fallback),
        "role": wan22_cfg["role"],
        "api_url_env": wan22_cfg["endpoint_env_var"],
        "pre_vfx_gate_s1_passed": pre_vfx_gate_s1_passed,
        "detected_or_declared_vram_gb": float(vram_gb),
        "recommended_profile": (
            "scripts/comfyui_video_bridge.py Wan2.2-I2V-A14B HighNoise+LowNoise GGUF Q4_K_M 3-Stage High-Motion I2V + Single-Camera F2L Guard (silent VFX & combat plates only, native 24fps)"
            if use_local_wan22_fallback and pre_vfx_gate_s1_passed
            else ("Cloud Creative Trinity Primary (local fallback disabled)" if not use_local_wan22_fallback else "BLOCKED_BY_PRE_VFX_GATE_S1_LOW_VRAM")
        ),
        "guardrails": wan22_cfg["pre_vfx_gate_s1"]["mandatory_checks"],
    }

    rhythm_ladder = _build_epic_halving_rhythm_ladder(duration_s, primary_pillar_id)
    recommended_profile_id = _resolve_router_profile_id(primary_pillar_id, brief)

    bible: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "pipeline_route": reg["pipeline_route"],
        "brief": brief,
        "classification": {
            "primary_pillar_id": primary_pillar_id,
            "primary_pillar_ar": pillar["name_ar"],
            "primary_pillar_en": pillar["name_en"],
            "resolved_medium": resolved_medium,
            "compound_secondary_pillars": secondary_pillars,
            "recommended_profile_id": recommended_profile_id,
            "supported_router_profiles": list(SUPPORTED_ROUTER_PROFILES),
            "aspect_ratio": aspect_ratio,
            "duration_s": round(float(duration_s), 2),
            "dialect_lock": dialect,
        },
        "departments": {
            "1_medium_and_animation_physics": {
                "medium_class": resolved_medium,
                "fps_and_shutter": med_spec["fps_and_shutter"],
                "material_and_shader_physics": list(dict.fromkeys(med_spec["material_and_shader_physics"] + pillar["material_and_shader_physics"])),
                "motion_and_acting_laws": list(dict.fromkeys(med_spec["animation_craft_laws"] + pillar["animation_craft_laws"])),
            },
            "2_dop_camera_lighting_and_color_bible": {
                "aspect_contract": aspect_cfg,
                "recommended_theme_pack": pillar["recommended_theme_pack"],
                "lut_and_color_space": f"{med_spec['fps_and_shutter']['color_transform']} + 33x33x33 3D .cube LUT",
                "borderless_optical_rule": "Zero raw camera-brand, focal-mm, f-stop, or Kodak rebate strings; express depth-of-field, bokeh geometry, and motivated key-to-fill contrast purely as visual physics.",
            },
            "3_worldbuilding_and_relational_scale_lock": {
                "flow_4_method_location_lock": [
                    "@LOCATION Master World Plate (Nano Banana 3 2K)",
                    "Location Profile (fixed cardinal light direction & material palette)",
                    "World Anchor (horizon height & spatial landmarks)",
                    "Shot Explorer + 10s Omni Extend continuity",
                ],
                "relational_scale_anchor": rel_scale,
                "three_plane_epic_crowd_staging": {
                    "required": primary_pillar_id in ("monumental_epic_spectacle", "mythological_and_legendary_fantasy", "scifi_and_futuristic_worlds"),
                    "plane_1_foreground_0_to_2m": "1-2 razor-sharp hero figures, banners, or drifting embers framing edges",
                    "plane_2_midground_4_to_15m": "3-6 distinct choreographed figures/vehicles with clear silhouettes and dust interaction",
                    "plane_3_far_horizon_100m_plus": "Atmospheric smoke/haze plumes, distant sunlit banner/spear glints, and low horizon terrain relief (zero flat crowd-melt)",
                },
            },
            "4_vfx_illusions_and_compositing_plan": {
                "selected_vfx_trick": trick_spec,
                "simultaneous_vfx_layers_ceiling": 3,
                "voice_consistency_iron_law": "Route all speaking character shots through Flow Ingredients / Omni Extend (@Character Voice Lock); isolate heavy VFX morphs/portals/destruction strictly into 2.5-4.5s SILENT Nano Banana 3 2K Start->End Frames bridges.",
                "single_camera_f2l_guard": "Restrict F2L Start->End bridges strictly to continuous single-camera motion sharing actor count & lighting (audit_f2l_keyframe_spatial_continuity <= 8% drift); use 3-Stage High-Motion I2V + Hard/J/L cuts across angle jumps; deliver native 24fps without CPU minterpolate.",
                "diegetic_hud_and_typography_rule": "Never generate Arabic or telemetry HUD text inside video diffusion; composite 32-bit RGBA HarfBuzz / <bdi dir='ltr'> vector overlays in post with Anti-Dark-Box borderless scrims.",
                "local_wan22_fallback_bridge": wan22_status,
            },
            "5_epic_editorial_and_modern_nle_handoff": {
                "rhythm_and_act_structure": rhythm_ladder,
                "murch_cut_hierarchy": "Emotion 51% > Story 23% > Rhythm 10% > Eye-Trace 7% > 2D Plane 5% > 3D Space 4% (80-95% clean Hard / J / L cuts)",
                "nle_exporter_engine": "scripts/nle_project_exporters.py",
                "preferred_nle_handoffs": reg["preferred_nle_targets"],
                "excluded_legacy_nle_classes": reg.get("excluded_legacy_nle_classes", ["legacy_consumer_non_otio_editors"]),
                "six_track_otio_layout": [
                    "V1_Primary_Cinema_Plates_and_Ingredients_Dialogue",
                    "V2_Silent_Frames_VFX_Bridges_and_Blender_CG_Passes",
                    "V3_32bit_RGBA_HarfBuzz_Arabic_Titles_and_Diegetic_HUD",
                    "A1_Locked_Dialogue_and_AI_Studio_TTS_Spine",
                    "A2_Lyria4_48kHz_4Stem_Ducked_Score",
                    "A3_Peak_Aligned_Spatial_Foley_and_Sub_Braams",
                ],
            },
            "6_sound_maqam_and_arabic_voice_score": {
                "lyria4_score_profile": pillar["lyria4_score_profile"],
                "arabic_font_pair": pillar["arabic_font_pair"],
                "latin_font_pair": pillar["latin_font_pair"],
                "dialect_and_phonetic_lock": {
                    "target_dialect": dialect,
                    "tashkeel_floor": 0.85 if dialect == "CLASSICAL_FUSHA" else 0.75,
                    "zero_audio_frankenstein_law": "Never splice external TTS or atempo-warped speech over a visible speaking mouth; keep speaking mouths on Flow native @Character voice conditioning and use AI Studio Gemini 3.8 Flash TTS strictly over off-screen/B-roll/inner-monologue beats.",
                },
                "loudness_targets": {
                    "theatrical_and_commercial_mix_lufs": -14.0,
                    "true_peak_ceiling_dbtp": -1.5,
                    "pure_human_narration_lufs": -20.0,
                },
            },
        },
        "primary_execution_stack": pillar["primary_execution_stack"],
    }
    bible["genius_10point_audit"] = audit_cinema_vfx_and_epic_plan(bible)
    bible["valid"] = bool(bible["genius_10point_audit"]["valid"])
    return bible


def compile_cinema_shot_breakdown(
    brief: str,
    *,
    shot_count: int = 6,
    medium: str = "auto",
    genre: str = "auto",
    vfx_trick: str = "auto",
    aspect_ratio: str = "2.39:1",
    duration_s: float = 36.0,
    dialect: str = "CLASSICAL_FUSHA",
    hero_handle: str = "@HeroProtagonist",
    location_handle: str = "@PrimaryWorldSet",
) -> Dict[str, Any]:
    """Generate a GATE-1B-compliant shot-by-shot cinema & VFX storyboard (`S01..SNN`)."""
    n_shots = max(3, min(16, int(shot_count)))
    bible = route_omni_cinema_production(
        brief,
        medium=medium,
        genre=genre,
        vfx_trick=vfx_trick,
        aspect_ratio=aspect_ratio,
        duration_s=duration_s,
        dialect=dialect,
    )
    pillar_id = bible["classification"]["primary_pillar_id"]
    resolved_medium = bible["classification"]["resolved_medium"]
    trick = bible["departments"]["4_vfx_illusions_and_compositing_plan"]["selected_vfx_trick"]
    rel_scale = bible["departments"]["3_worldbuilding_and_relational_scale_lock"]["relational_scale_anchor"]

    medium_style_prefix = {
        "3d_animation": "Stylized physically based 3D feature animation frame with warm subsurface skin scattering, tactile fabric weave micro-displacement, and rich AgX global illumination",
        "2d_anime_cel": "Hand-drawn 2D sakuga anime cel-animated cinema frame on 12fps twos over a smooth 24fps multi-plane painted gouache background with crisp tapered ink linework and hard 2-step cel shadows",
        "hyper_real_live_action": "Photorealistic live-action cinema capture with visible skin pore micro-relief, natural wet corneal catchlights, heavy physical cloth creases, motivated practical light falloff, and zero plastic sheen",
        "hybrid_vfx_live": "Photorealistic theatrical VFX cinema plate with physically grounded surface patina, interactive bounce lighting, volumetric atmosphere, and zero plastic CGI sheen",
    }[resolved_medium]

    archetype_beats: List[Tuple[str, str, str, bool, str]] = [
        ("World_Anchor_Establishing", "EWS", "flow-ingredients-to-video", False, f"Sweeping crane reveal of {location_handle}; {rel_scale}"),
        ("Protagonist_Arrival_and_Tension", "MS", "flow-ingredients-to-video", True, f"{hero_handle} enters {location_handle} with deliberate weight transfer as motivated key light sculpts facial micro-expression"),
        ("Tactile_Mechanism_or_Relic_Insert", "ECU", "flow-ingredients-to-video", False, f"Tight macro insert of {hero_handle}'s two hands interacting with a weathered focal object; dust motes drift across shallow bokeh"),
        ("VFX_Optical_Illusion_Apex_Bridge", "MWS", "flow-frame-to-video", False, f"Silent Start-to-End VFX transformation executing {trick['name_en']} inside {location_handle} with interactive colored light-wrap on surrounding surfaces"),
        ("Emotional_Reaction_and_Stakes_Turn", "CU", "flow-ingredients-to-video", True, f"Intimate close-up of {hero_handle} reacting to the luminous shift; subtle eye-saccade and resolute breath before speaking"),
        ("Monumental_Climax_and_Horizon_Resolve", "WS", "flow-ingredients-to-video", False, f"3-plane depth climax inside {location_handle}: foreground drifting embers, midground {hero_handle} in silhouette, far horizon atmospheric light columns"),
    ]

    total_dur = max(12.0, float(duration_s))
    base_dur = total_dur / float(n_shots)
    shots: List[Dict[str, Any]] = []
    cursor_s = 0.0

    for idx in range(n_shots):
        role_name, scale_code, flow_mode, has_dialogue, raw_desc = archetype_beats[idx % len(archetype_beats)]
        # Keep silent Frames VFX bridges crisp (3-5s integer) and all Flow durations in 3..15s
        if flow_mode == "flow-frame-to-video":
            clip_s = max(3, min(5, int(round(base_dur))))
            has_dialogue = False  # Iron Law: never place dialogue in Frames mode
        else:
            clip_s = max(3, min(15, int(round(base_dur))))

        sanitized = translate_scale_and_optics_for_flow(
            f"{medium_style_prefix}. {raw_desc}",
            pillar_id=pillar_id,
            aspect_ratio=aspect_ratio,
        )
        max_words = int(max(3, round((clip_s - 1.2) * 1.8))) if has_dialogue else 0
        shots.append({
            "shot_id": f"S{idx + 1:02d}",
            "role": role_name,
            "shot_scale": scale_code,
            "start_s": round(cursor_s, 2),
            "duration_s": clip_s,
            "end_s": round(cursor_s + clip_s, 2),
            "flow_generation_mode": flow_mode,
            "gate_m_speech_mode": "onscreen_character_dialogue" if has_dialogue else "mos_silent_action",
            "voice_locked_dialogue_allowed": has_dialogue,
            "max_arabic_words_budget_at_1_8_wps": max_words,
            "max_physical_actions": 1 if flow_mode == "flow-frame-to-video" else 2,
            "vfx_layers_active": trick["vfx_layers_used"] if flow_mode == "flow-frame-to-video" else 1,
            "otio_video_track": "V2_Silent_Frames_VFX_Bridges_and_Blender_CG_Passes" if flow_mode == "flow-frame-to-video" else "V1_Primary_Cinema_Plates_and_Ingredients_Dialogue",
            "keyframe_requirement": (
                "Generate matched 2K KF1 (Start) + KF2 (End) in Nano Banana 3 for single-camera continuous motion (<=8% scale drift via audit_f2l_keyframe_spatial_continuity; zero cross-angle F2L morphing; native 24fps without CPU minterpolate) before rolling silent Frames bridge"
                if flow_mode == "flow-frame-to-video"
                else f"Attach {location_handle} World Anchor + {hero_handle} Turnaround & 1s Voice Reference in Flow Ingredients"
            ),
            "sanitized_flow_prompt": sanitized["sanitized_flow_prompt"],
        })
        cursor_s += clip_s

    payload = {
        "engine_version": ENGINE_VERSION,
        "shot_count": len(shots),
        "assembled_runtime_s": round(cursor_s, 2),
        "production_bible": bible,
        "shots": shots,
    }
    payload["genius_10point_audit"] = audit_cinema_vfx_and_epic_plan(payload)
    payload["valid"] = bool(payload["genius_10point_audit"]["valid"])
    return payload


def audit_cinema_vfx_and_epic_plan(plan_or_spec: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the deterministic 10-Point Cinema, Animation, VFX & Epic Genius Audit Gate."""
    bible = plan_or_spec.get("production_bible", plan_or_spec)
    depts = bible.get("departments") or {}
    cls_info = bible.get("classification") or {}
    shots = list(plan_or_spec.get("shots") or [])

    all_prompts_text = " ".join(
        [str(s.get("sanitized_flow_prompt") or s.get("prompt") or "") for s in shots]
        + [str((depts.get("3_worldbuilding_and_relational_scale_lock") or {}).get("relational_scale_anchor") or "")]
    )

    findings: List[str] = []

    # 1. Superlative scale morph-trap check
    sup_hits = sorted({m.group(0) for m in _SUPERLATIVE_SCALE_RE.finditer(all_prompts_text)})
    c1_ok = len(sup_hits) == 0
    if not c1_ok:
        findings.append(f"SUPERLATIVE_SCALE_TRAP: Remove morph-inducing scale tokens {sup_hits}; use relational human/architectural ratios.")

    # 2. Voice-Lock vs VFX Frames separation
    frames_speech_violations = [
        s.get("shot_id", "?")
        for s in shots
        if str(s.get("flow_generation_mode", "")) in ("flow-frame-to-video", "frames")
        and (bool(s.get("voice_locked_dialogue_allowed")) or bool(str(s.get("dialogue_ar") or "").strip()))
    ]
    c2_ok = len(frames_speech_violations) == 0
    if not c2_ok:
        findings.append(f"VOICE_LOCK_FRAMES_VIOLATION: Shots {frames_speech_violations} place dialogue inside Frames mode (drops @Character Voice Lock).")

    # 3. 3-Layer simultaneous VFX ceiling
    vfx_plan = depts.get("4_vfx_illusions_and_compositing_plan") or {}
    max_layers = max(
        [int(vfx_plan.get("simultaneous_vfx_layers_ceiling", 3))]
        + [int(s.get("vfx_layers_active", 1)) for s in shots]
    )
    c3_ok = max_layers <= 3
    if not c3_ok:
        findings.append(f"VFX_LAYER_CEILING_EXCEEDED: max simultaneous VFX layers={max_layers} exceeds ceiling of 3.")

    # 4. Anti-plastic materiality presence
    mat_rules = (depts.get("1_medium_and_animation_physics") or {}).get("material_and_shader_physics") or []
    c4_ok = len(mat_rules) >= 3
    if not c4_ok:
        findings.append("ANTI_PLASTIC_MATERIALITY_MISSING: Specify >=3 physical surface/shader micro-texture rules.")

    # 5. Frame cadence discipline (2D 12fps-on-24fps pan, 3D/Cinema 24fps)
    fps_cfg = (depts.get("1_medium_and_animation_physics") or {}).get("fps_and_shutter") or {}
    med = str(cls_info.get("resolved_medium", "hyper_real_live_action"))
    if med == "2d_anime_cel":
        cam_pan_str = str(fps_cfg.get("camera_pan_fps", ""))
        c5_ok = (
            "12fps" in str(fps_cfg.get("character_animation_fps", ""))
            and int(fps_cfg.get("master_fps", 24)) == 24
            and ("NEVER" in cam_pan_str.upper() or "60FPS" not in cam_pan_str.upper())
        )
    else:
        c5_ok = int(fps_cfg.get("master_fps", 24)) in (24, 30)
    if not c5_ok:
        findings.append("FRAME_CADENCE_INVALID: Lock master cinema cadence to 24fps (12fps on Twos for 2D cel characters).")

    # 6. 3-Plane anti-crowd-melt epic staging
    crowd_cfg = (depts.get("3_worldbuilding_and_relational_scale_lock") or {}).get("three_plane_epic_crowd_staging") or {}
    c6_ok = all(k in crowd_cfg for k in ("plane_1_foreground_0_to_2m", "plane_2_midground_4_to_15m", "plane_3_far_horizon_100m_plus"))
    if not c6_ok:
        findings.append("THREE_PLANE_CROWD_GUARD_MISSING: Define 3-plane foreground/midground/horizon staging for epic scale.")

    # 7. Borderless optical sanitization
    lens_hits = sorted({m.group(0) for m in _RAW_LENS_FSTOP_RE.finditer(all_prompts_text)})
    gear_hits = sorted({m.group(0) for m in _LITERAL_CREW_GEAR_RE.finditer(all_prompts_text)})
    c7_ok = len(lens_hits) == 0 and len(gear_hits) == 0
    if not c7_ok:
        findings.append(f"RAW_OPTICAL_OR_RIG_TOKENS: Strip raw lens/camera-gear tokens {lens_hits + gear_hits}.")

    # 8. Positive emitter physics
    neg_hits = sorted({m.group(0) for m in _NEGATIVE_EMITTER_RE.finditer(all_prompts_text)})
    c8_ok = len(neg_hits) == 0
    if not c8_ok:
        findings.append(f"NEGATIVE_EMITTER_PRIMING: Replace {neg_hits} with positive unlit physical descriptions.")

    # 9. Safe-zone & aspect contract lock (9:16 -> X[90..930], Y[240..1500])
    asp_contract = (depts.get("2_dop_camera_lighting_and_color_bible") or {}).get("aspect_contract") or {}
    if str(cls_info.get("aspect_ratio")) == "9:16":
        c9_ok = list(asp_contract.get("title_safe_x") or []) == [90, 930] and list(asp_contract.get("title_safe_y") or []) == [240, 1500]
    else:
        c9_ok = bool(asp_contract.get("title_safe_x")) and bool(asp_contract.get("title_safe_y"))
    if not c9_ok:
        findings.append("SAFE_ZONE_CONTRACT_MISMATCH: Vertical 9:16 must lock X[90..930], Y[240..1500] safe boundaries.")

    # 10. Modern 6-track OTIO/Resolve/Blender/CapCut NLE handoff & Pre-VFX Gate S1
    nle_dept = depts.get("5_epic_editorial_and_modern_nle_handoff") or {}
    pref_nles = [str(x).lower() for x in (nle_dept.get("preferred_nle_handoffs") or [])]
    allowed_modern_nles = {
        "opentimelineio_6track_otio",
        "davinci_resolve_studio_and_free",
        "blender_5_2_5_3_vse_eevee_cycles_agx",
        "capcut_desktop_free",
    }
    wan_blk = vfx_plan.get("local_wan22_fallback_bridge") or {}
    wan_ok = (not bool(wan_blk.get("enabled"))) or bool(wan_blk.get("pre_vfx_gate_s1_passed"))
    c10_ok = len(pref_nles) >= 3 and set(pref_nles).issubset(allowed_modern_nles) and wan_ok
    if not c10_ok:
        findings.append(
            "MODERN_NLE_OR_PRE_VFX_GATE_S1_FAIL: Use approved 6-track OTIO/Resolve/Blender/CapCut exporters via scripts/nle_project_exporters.py and ensure Pre-VFX Gate S1 (>=12GB VRAM) passes when local Wan 2.2 fallback is active."
        )

    checks = {
        "1_superlative_scale_trap_free": c1_ok,
        "2_voice_lock_vs_vfx_frames_separation": c2_ok,
        "3_three_layer_vfx_ceiling": c3_ok,
        "4_anti_plastic_hyperreal_materiality": c4_ok,
        "5_frame_cadence_discipline": c5_ok,
        "6_three_plane_epic_crowd_guard": c6_ok,
        "7_borderless_optical_sanitization": c7_ok,
        "8_positive_emitter_physics": c8_ok,
        "9_safe_zone_and_aspect_lock": c9_ok,
        "10_modern_nle_and_pre_vfx_gate_s1": c10_ok,
    }
    passed_count = sum(1 for v in checks.values() if v)
    return {
        "valid": passed_count == len(checks),
        "passed_count": passed_count,
        "total_checks": len(checks),
        "checks": checks,
        "findings": findings,
    }


def _build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="CineFlow v23.0.0 Omni-Cinema (3D, 2D, Hyper-Real, Cinematic, 12-VFX, Sci-Fi, Mythological & Epic) Director."
    )
    sub = p.add_subparsers(dest="subcommand", required=True)

    p_list = sub.add_parser("list", help="List all 8 cinema pillars and 12 VFX optical illusion blueprints")
    p_list.add_argument("--category", default="all", choices=["all", "pillars", "vfx"])

    p_plan = sub.add_parser("plan", help="Compile a 6-Department Master Film Production Bible")
    p_plan.add_argument("brief", help="Arabic or English film concept / brief")
    p_plan.add_argument("--medium", default="auto")
    p_plan.add_argument("--genre", default="auto")
    p_plan.add_argument("--vfx-trick", default="auto")
    p_plan.add_argument("--aspect-ratio", default="2.39:1", choices=list(VALID_ASPECT_RATIOS))
    p_plan.add_argument("--duration", type=float, default=45.0)
    p_plan.add_argument("--dialect", default="CLASSICAL_FUSHA")
    p_plan.add_argument("--wan22-fallback", action="store_true")
    p_plan.add_argument("--vram-gb", type=float, default=12.0)
    p_plan.add_argument("--out", default=None)

    p_shots = sub.add_parser("shots", help="Compile a GATE-1B-compliant shot-by-shot cinema & VFX breakdown")
    p_shots.add_argument("brief", help="Arabic or English film concept / scene brief")
    p_shots.add_argument("--shots", type=int, default=6)
    p_shots.add_argument("--medium", default="auto")
    p_shots.add_argument("--genre", default="auto")
    p_shots.add_argument("--vfx-trick", default="auto")
    p_shots.add_argument("--aspect-ratio", default="2.39:1", choices=list(VALID_ASPECT_RATIOS))
    p_shots.add_argument("--duration", type=float, default=36.0)
    p_shots.add_argument("--dialect", default="CLASSICAL_FUSHA")
    p_shots.add_argument("--hero", default="@HeroProtagonist")
    p_shots.add_argument("--location", default="@PrimaryWorldSet")
    p_shots.add_argument("--out", default=None)

    p_san = sub.add_parser("sanitize-cinema", help="Rewrite scale superlatives, lens codes & negative emitters for Google Flow")
    p_san.add_argument("prompt", help="Raw cinema/VFX prompt")
    p_san.add_argument("--pillar", default="auteur_theatrical_cinema", choices=list(VALID_CINEMA_PILLARS))
    p_san.add_argument("--aspect-ratio", default="2.39:1", choices=list(VALID_ASPECT_RATIOS))

    p_aud = sub.add_parser("audit", help="Run the 10-Point Cinema & VFX Genius Audit Gate on a JSON plan")
    p_aud.add_argument("plan_json", help="Path to compiled cinema bible or shot breakdown JSON")

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_cli().parse_args(list(argv) if argv is not None else None)
    if args.subcommand == "list":
        res = list_cinema_pillars_and_vfx_tricks(args.category)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.subcommand == "plan":
        res = route_omni_cinema_production(
            args.brief,
            medium=args.medium,
            genre=args.genre,
            vfx_trick=args.vfx_trick,
            aspect_ratio=args.aspect_ratio,
            duration_s=args.duration,
            dialect=args.dialect,
            use_local_wan22_fallback=bool(args.wan22_fallback),
            vram_gb=args.vram_gb,
        )
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            out_p = Path(args.out).resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if res["valid"] else 1

    if args.subcommand == "shots":
        res = compile_cinema_shot_breakdown(
            args.brief,
            shot_count=args.shots,
            medium=args.medium,
            genre=args.genre,
            vfx_trick=args.vfx_trick,
            aspect_ratio=args.aspect_ratio,
            duration_s=args.duration,
            dialect=args.dialect,
            hero_handle=args.hero,
            location_handle=args.location,
        )
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            out_p = Path(args.out).resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if res["valid"] else 1

    if args.subcommand == "sanitize-cinema":
        res = translate_scale_and_optics_for_flow(
            args.prompt,
            pillar_id=args.pillar,
            aspect_ratio=args.aspect_ratio,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.subcommand == "audit":
        loaded = json.loads(Path(args.plan_json).read_text(encoding="utf-8"))
        res = audit_cinema_vfx_and_epic_plan(loaded)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["valid"] else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
