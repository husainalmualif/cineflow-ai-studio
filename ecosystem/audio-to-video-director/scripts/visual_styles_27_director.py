#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v22.0.0 — 27-Style 4D Visual & Editing Taxonomy Director.

Pure-stdlib (Python 3.9+), Apache-2.0, 100% project-agnostic (`RULE #1`).
Breaks Stage-3 Case-B Design Sheet monotony (dark-obsidian rounded UI pills) by
routing projects across 27 cohesive styles in 5 categories (`23` visual styles +
`4` composable video-exclusive editing engines), enforcing 4-dimensional unity:
  1. Graphic materiality & surface texture
  2. Video motion / FPS cadence & cut grammar
  3. Bundled 68-Font Vault Arabic/Latin typography (<=2 Arabic families, WCAG >=7:1)
  4. Peak-aligned tactile Foley SFX + Lyria 4 musical genre
with a formal zero-conflict firewall (`Case A` supremacy, `I5` genre eligibility,
`retro VHS != vintage Super 8`, and `RULE #3` Cloud Creative Trinity mandate).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "22.0.0"

ENGINE_VERSION: str = STUDIO_VERSION
ROOT_DIR: Path = Path(__file__).resolve().parent.parent
REGISTRY_PATH: Path = ROOT_DIR / "resources" / "visual_and_editing_styles_27_registry.json"

VIDEO_EXCLUSIVE_CATEGORY_ID: str = "video_exclusive_editing_styles"

_BRIEF_KEYWORD_STYLE_HINTS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("collage_mixed_media", ("كولاج", "ورق", "قصاص", "مهرجان", "بازار", "حرف", "collage", "paper", "zine", "craft", "bazaar", "market", "festival")),
    ("street_art_graffiti", ("شارع", "جرافيتي", "شباب", "سكيتش", "اسكتش", "بخاخ", "street", "graffiti", "urban", "scribble", "youth")),
    ("pop_art", ("بوب", "كوميك", "كرتون", "ملصق", "pop art", "comic", "halftone", "vibrant")),
    ("brutalism", ("بروتالي", "جريء", "صادم", "ضخم", "brutal", "bold", "punk", "raw")),
    ("bauhaus", ("باوهاوس", "هندسي", "كوفي", "معماري", "bauhaus", "geometric", "architectural", "swiss")),
    ("art_deco", ("آرت ديكو", "فخم", "فاخر", "ذهبي", "عطر", "ساعة", "art deco", "luxury", "gold", "perfume", "watch")),
    ("vintage", ("فينتاج", "قديم", "تاريخي", "أرشيف", "تراث", "سوبر 8", "vintage", "super 8", "archival", "history", "heritage", "film")),
    ("retro", ("ريترو", "ثمانين", "تسعين", "فيديو قديم", "vhs", "retro", "80s", "90s", "synthwave")),
    ("surrealism", ("سريال", "حلم", "خيال", "استعارة", "نفس", "فلسف", "surreal", "dream", "metaphor", "psychology")),
    ("minimalism", ("بسيط", "مينيمال", "هادئ", "راقي", "نظيف", "minimal", "calm", "clean", "essay")),
    ("cyberpunk", ("سايبربانك", "نيون", "مستقبل", "هولوغرام", "cyberpunk", "neon", "futuristic", "sci-fi")),
    ("vaporwave", ("فيبر", "باستيل", "vaporwave", "pastel", "mallsoft")),
    ("glitch_art", ("جليتش", "تشويش", "تقطع", "glitch", "rgb", "hack")),
    ("glassmorphism", ("زجاج", "تطبيق", "واجهة", "برمجيات", "glass", "saas", "ui", "app", "dashboard")),
    ("neumorphism", ("ناعم", "لمسي", "أزرار", "neumorph", "tactile ui", "soft ui")),
    ("flat_design", ("فلات", "مسطح", "إنفوجرافيك", "شرح", "تعليمي", "flat", "explainer", "infographic", "corporate")),
    ("3d_and_claymorphism", ("ثلاثي", "صلصال", "مجسم", "3d", "clay", "sculpt", "character")),
    ("isometric", ("أيزومتري", "آيزومترك", "خريطة", "مدينة", "نظام", "isometric", "cutaway", "city", "system")),
    ("line_art", ("خط واحد", "قلم", "رسم", "أكاديمي", "معادلة", "line art", "sketch", "monoline", "academic", "stem")),
    ("pixel_art", ("بكسل", "لعبة", "ألعاب", "8-bit", "pixel", "arcade", "retro game", "gaming")),
    ("grunge", ("جرانج", "خشن", "غموض", "جنائي", "روك", "grunge", "gritty", "noir", "mystery")),
    ("typographic", ("تايبوغرافي", "كلمات", "نصوص", "اقتباس", "typography", "kinetic type", "quote")),
    ("psychedelic", ("سايكديلك", "متموج", "trippy", "psychedelic", "kaleidoscope")),
)

_BRIEF_KEYWORD_EDITING_HINTS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("speed_ramping", ("سرعة", "حماس", "مهرجان", "شباب", "إعلان", "ريل", "speed", "ramp", "promo", "event", "sport", "energy")),
    ("hyperlapse_timelapse", ("هايبرلابس", "تايم لابس", "مدينة", "جولة", "مشي", "hyperlapse", "timelapse", "walkthrough", "tour")),
    ("match_cut", ("متطابق", "انتقال", "سلس", "سينما", "فخامة", "match cut", "seamless", "luxury", "cinema")),
    ("faceless_broll_montage", ("تعليق", "تغطية", "شرح", "وثائقي", "نفس", "قصة", "b-roll", "faceless", "voiceover", "story", "documentary")),
)

_GENRE_DEFAULT_TOP3: Dict[str, Tuple[Tuple[str, str], ...]] = {
    "cultural_event_coverage": (
        ("collage_mixed_media", "speed_ramping"),
        ("pop_art", "speed_ramping"),
        ("bauhaus", "match_cut"),
    ),
    "commercial_product_tvc": (
        ("art_deco", "match_cut"),
        ("brutalism", "speed_ramping"),
        ("3d_and_claymorphism", "match_cut"),
    ),
    "tech_saas_real_ui_launch": (
        ("glassmorphism", "match_cut"),
        ("isometric", "hyperlapse_timelapse"),
        ("typographic", "speed_ramping"),
    ),
    "academic_stem_capstone": (
        ("line_art", "faceless_broll_montage"),
        ("flat_design", "match_cut"),
        ("minimalism", "faceless_broll_montage"),
    ),
    "documentary_interview_podcast": (
        ("vintage", "faceless_broll_montage"),
        ("collage_mixed_media", "match_cut"),
        ("minimalism", "faceless_broll_montage"),
    ),
    "knowledge_metaphor_reel": (
        ("collage_mixed_media", "faceless_broll_montage"),
        ("surrealism", "match_cut"),
        ("typographic", "speed_ramping"),
    ),
    "narrative_cinema_drama": (
        ("vintage", "match_cut"),
        ("minimalism", "match_cut"),
        ("surrealism", "faceless_broll_montage"),
    ),
    "sacred_elegy_or_khutbah": (
        ("minimalism", "faceless_broll_montage"),
        ("vintage", "match_cut"),
        ("line_art", "faceless_broll_montage"),
    ),
}


def load_visual_and_editing_styles_27_registry() -> Dict[str, Any]:
    """Load the 27-style 5-category 4D Visual & Editing Taxonomy registry."""
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def _build_style_index() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, str]]:
    reg = load_visual_and_editing_styles_27_registry()
    by_id: Dict[str, Dict[str, Any]] = {}
    cat_of: Dict[str, str] = {}
    for cat in reg.get("categories", []):
        cat_id = str(cat["category_id"])
        for entry in cat.get("styles", []):
            sid = str(entry["id"])
            enriched = dict(entry)
            enriched["category_id"] = cat_id
            enriched["category_name_ar"] = cat.get("name_ar", "")
            enriched["category_name_en"] = cat.get("name_en", "")
            enriched["style_kind"] = cat.get("style_kind", "visual_style")
            by_id[sid] = enriched
            cat_of[sid] = cat_id
    return by_id, cat_of


def list_all_27_styles(category_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return all 27 styles (or filter by one of the 5 category_ids)."""
    by_id, _ = _build_style_index()
    items = list(by_id.values())
    if category_id:
        items = [s for s in items if s["category_id"] == category_id]
    return items


def get_style_entry(style_id: str) -> Dict[str, Any]:
    """Lookup one style by its canonical ID (case-insensitive)."""
    key = str(style_id or "").strip().lower()
    by_id, _ = _build_style_index()
    if key not in by_id:
        raise ValueError(f"Unknown style_id '{style_id}'. Valid IDs: {sorted(by_id.keys())}")
    return by_id[key]


def _relative_luminance(hex_color: str) -> float:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        return 0.0
    rgb = [int(cleaned[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio_hex(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio between two 6-digit hex colors."""
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def validate_style_hybrid_compatibility(
    visual_style_id: str,
    *,
    editing_style_id: Optional[str] = None,
    secondary_style_id: Optional[str] = None,
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
) -> Dict[str, Any]:
    """Validate zero-conflict compatibility across visual style, optional secondary style, editing engine, genre & Case A."""
    by_id, _ = _build_style_index()
    conflicts: List[Dict[str, str]] = []

    if sheet_mode == "attached_client_sheet_case_a":
        return {
            "engine_version": ENGINE_VERSION,
            "valid": True,
            "case_a_supremacy_active": True,
            "conflicts": [],
            "note": "Attached Client Design Sheet (Case A) overrides all automatic taxonomy styling 100%.",
        }

    if visual_style_id not in by_id:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "conflicts": [{"code": "UNKNOWN_VISUAL_STYLE", "detail": f"Unknown visual_style_id '{visual_style_id}'."}],
        }

    vis = by_id[visual_style_id]
    vis_fw = vis["4d_lock"]["conflict_firewall"]

    if genre in vis_fw.get("hard_ban_genres", []):
        conflicts.append({
            "code": "I5_GENRE_STYLE_BAN",
            "detail": f"Style '{visual_style_id}' is hard-banned in genre '{genre}' by the I5 Aesthetic Eligibility Firewall.",
        })

    if secondary_style_id:
        if secondary_style_id not in by_id:
            conflicts.append({"code": "UNKNOWN_SECONDARY_STYLE", "detail": f"Unknown secondary_style_id '{secondary_style_id}'."})
        else:
            sec = by_id[secondary_style_id]
            sec_fw = sec["4d_lock"]["conflict_firewall"]
            if genre in sec_fw.get("hard_ban_genres", []):
                conflicts.append({
                    "code": "I5_GENRE_SECONDARY_BAN",
                    "detail": f"Secondary style '{secondary_style_id}' is hard-banned in genre '{genre}'.",
                })
            if secondary_style_id in vis_fw.get("incompatible_styles", []) or visual_style_id in sec_fw.get("incompatible_styles", []):
                conflicts.append({
                    "code": "VISUAL_STYLE_CONFLICT",
                    "detail": f"Incompatible style pair: '{visual_style_id}' cannot be blended with '{secondary_style_id}'.",
                })
            if {visual_style_id, secondary_style_id} == {"retro", "vintage"}:
                conflicts.append({
                    "code": "RETRO_VHS_VS_SUPER8_VINTAGE_BAN",
                    "detail": "Strict non-mixing law: VHS/Hi8 'retro' artifacts must never be mixed with Super 8/16mm 'vintage' film artifacts.",
                })

    if editing_style_id:
        if editing_style_id not in by_id or by_id[editing_style_id]["category_id"] != VIDEO_EXCLUSIVE_CATEGORY_ID:
            conflicts.append({
                "code": "INVALID_EDITING_STYLE",
                "detail": f"'{editing_style_id}' is not one of the 4 video-exclusive editing styles.",
            })
        else:
            ed = by_id[editing_style_id]
            ed_fw = ed["4d_lock"]["conflict_firewall"]
            if genre in ed_fw.get("hard_ban_genres", []):
                conflicts.append({
                    "code": "I5_GENRE_EDITING_BAN",
                    "detail": f"Editing engine '{editing_style_id}' is hard-banned in genre '{genre}'.",
                })

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(conflicts) == 0,
        "case_a_supremacy_active": False,
        "visual_style_id": visual_style_id,
        "secondary_style_id": secondary_style_id,
        "editing_style_id": editing_style_id,
        "genre": genre,
        "conflicts": conflicts,
    }


def _infer_style_from_brief(brief: str, genre: str) -> Tuple[str, str]:
    text = str(brief or "").lower()
    by_id, _ = _build_style_index()
    best_vis: Optional[str] = None
    best_vis_score = 0
    for sid, keywords in _BRIEF_KEYWORD_STYLE_HINTS:
        if genre in by_id[sid]["4d_lock"]["conflict_firewall"].get("hard_ban_genres", []):
            continue
        score = sum(1 for kw in keywords if kw in text)
        if score > best_vis_score:
            best_vis_score = score
            best_vis = sid

    if not best_vis:
        defaults = _GENRE_DEFAULT_TOP3.get(genre, _GENRE_DEFAULT_TOP3["cultural_event_coverage"])
        best_vis = defaults[0][0]

    best_ed: Optional[str] = None
    best_ed_score = 0
    for eid, keywords in _BRIEF_KEYWORD_EDITING_HINTS:
        if genre in by_id[eid]["4d_lock"]["conflict_firewall"].get("hard_ban_genres", []):
            continue
        score = sum(1 for kw in keywords if kw in text)
        if score > best_ed_score:
            best_ed_score = score
            best_ed = eid

    if not best_ed:
        compat = by_id[best_vis]["4d_lock"]["video_motion"].get("compatible_editing_styles", ["faceless_broll_montage"])
        for cand in compat:
            if genre not in by_id[cand]["4d_lock"]["conflict_firewall"].get("hard_ban_genres", []):
                best_ed = cand
                break
        best_ed = best_ed or "faceless_broll_montage"

    return best_vis, best_ed


def recommend_top3_contrasting_styles(
    brief: str = "",
    *,
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
) -> Dict[str, Any]:
    """Recommend 3 genuinely contrasting conflict-free style directions from 3 distinct categories for Stage-3 Case B."""
    if sheet_mode == "attached_client_sheet_case_a":
        return {
            "engine_version": ENGINE_VERSION,
            "sheet_mode": sheet_mode,
            "recommendations": [],
            "note": "Case A attached sheet locked — automatic top-3 recommendations disabled to prevent default theme bleed.",
        }

    by_id, cat_of = _build_style_index()
    primary_vis, primary_ed = _infer_style_from_brief(brief, genre)

    chosen: List[Tuple[str, str]] = [(primary_vis, primary_ed)]
    used_categories = {cat_of[primary_vis]}

    # Pull remaining contrasting options from genre defaults first, then distinct categories across the 23 visual styles
    seed_pairs = list(_GENRE_DEFAULT_TOP3.get(genre, _GENRE_DEFAULT_TOP3["cultural_event_coverage"]))
    for sid, entry in by_id.items():
        if entry["category_id"] == VIDEO_EXCLUSIVE_CATEGORY_ID:
            continue
        compat = entry["4d_lock"]["video_motion"].get("compatible_editing_styles", ["match_cut"])
        seed_pairs.append((sid, compat[0]))

    for cand_vis, cand_ed in seed_pairs:
        if len(chosen) >= 3:
            break
        if any(cand_vis == c[0] for c in chosen):
            continue
        if cat_of[cand_vis] in used_categories:
            continue
        chk = validate_style_hybrid_compatibility(cand_vis, editing_style_id=cand_ed, genre=genre, sheet_mode=sheet_mode)
        if not chk["valid"]:
            # Try faceless_broll_montage or match_cut if editing style conflicted with genre
            for alt_ed in ("match_cut", "faceless_broll_montage"):
                alt_chk = validate_style_hybrid_compatibility(cand_vis, editing_style_id=alt_ed, genre=genre, sheet_mode=sheet_mode)
                if alt_chk["valid"]:
                    cand_ed = alt_ed
                    chk = alt_chk
                    break
        if chk["valid"]:
            chosen.append((cand_vis, cand_ed))
            used_categories.add(cat_of[cand_vis])

    recs: List[Dict[str, Any]] = []
    for idx, (vid, eid) in enumerate(chosen[:3], start=1):
        v = by_id[vid]
        e = by_id[eid]
        lock = v["4d_lock"]
        recs.append({
            "option_rank": idx,
            "recommended_default": idx == 1,
            "visual_style_id": vid,
            "visual_style_name_ar": v["name_ar"],
            "visual_style_name_en": v["name_en"],
            "category_id": v["category_id"],
            "editing_style_id": eid,
            "editing_style_name_ar": e["name_ar"],
            "editing_style_name_en": e["name_en"],
            "container_archetype": lock["graphic_materiality"]["container_archetype"],
            "palette_60_30_10": lock["graphic_materiality"]["palette_60_30_10"],
            "typography_vault": lock["typography_vault"],
            "audio_and_sfx": lock["audio_and_sfx_lock"],
        })

    return {
        "engine_version": ENGINE_VERSION,
        "genre": genre,
        "sheet_mode": sheet_mode,
        "distinct_categories_count": len({r["category_id"] for r in recs}),
        "recommendations": recs,
    }


def route_visual_and_editing_style(
    brief: str = "",
    *,
    style_id: str = "auto",
    editing_style_id: str = "auto",
    secondary_style_id: Optional[str] = None,
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
) -> Dict[str, Any]:
    """Route a project to a conflict-free 4D visual+editing style blueprint + top-3 contrasting directions."""
    if sheet_mode == "attached_client_sheet_case_a":
        return {
            "engine_version": ENGINE_VERSION,
            "status": "CASE_A_CLIENT_SHEET_SUPREMACY",
            "valid": True,
            "conflicts": [],
            "resolved_4d_blueprint": None,
            "top3_contrasting_directions": [],
        }

    inferred_vis, inferred_ed = _infer_style_from_brief(brief, genre)
    sel_vis = inferred_vis if (not style_id or style_id == "auto") else str(style_id).strip().lower()
    sel_ed = inferred_ed if (not editing_style_id or editing_style_id == "auto") else str(editing_style_id).strip().lower()
    sel_sec = str(secondary_style_id).strip().lower() if secondary_style_id else None

    compat = validate_style_hybrid_compatibility(
        sel_vis,
        editing_style_id=sel_ed,
        secondary_style_id=sel_sec,
        genre=genre,
        sheet_mode=sheet_mode,
    )
    if not compat["valid"]:
        return {
            "engine_version": ENGINE_VERSION,
            "status": "CONFLICT_BLOCKED",
            "valid": False,
            "conflicts": compat["conflicts"],
            "resolved_4d_blueprint": None,
            "top3_contrasting_directions": recommend_top3_contrasting_styles(brief, genre=genre, sheet_mode=sheet_mode)["recommendations"],
        }

    vis = get_style_entry(sel_vis)
    ed = get_style_entry(sel_ed)
    sec = get_style_entry(sel_sec) if sel_sec else None
    vlock = vis["4d_lock"]
    elock = ed["4d_lock"]

    pal = vlock["graphic_materiality"]["palette_60_30_10"]
    contrast_primary = contrast_ratio_hex(pal["primary_text"], pal["primary_60"])
    contrast_secondary = contrast_ratio_hex(pal["primary_text"], pal["secondary_30"])

    if sec is not None:
        sec_lock = sec["4d_lock"]
        sec_foley = list(sec_lock["audio_and_sfx_lock"]["foley_event_ids"][:2])
        sec_apps = list(sec_lock["execution_routing"]["artcraft_apps"])
        sec_cloud = bool(sec_lock["execution_routing"]["cloud_trinity_required"])
        sec_cadence = sec_lock["video_motion"]["cadence_mode"]
        sec_summary: Optional[Dict[str, Any]] = {
            "id": sec["id"],
            "category_id": sec["category_id"],
            "name_ar": sec["name_ar"],
            "name_en": sec["name_en"],
        }
    else:
        sec_foley = []
        sec_apps = []
        sec_cloud = False
        sec_cadence = None
        sec_summary = None

    merged_foley = list(dict.fromkeys(
        list(vlock["audio_and_sfx_lock"]["foley_event_ids"])
        + sec_foley
        + list(elock["audio_and_sfx_lock"]["foley_event_ids"][:2])
    ))
    merged_artcraft = list(dict.fromkeys(
        list(vlock["execution_routing"]["artcraft_apps"])
        + sec_apps
        + list(elock["execution_routing"]["artcraft_apps"])
    ))
    requires_cloud = bool(
        vlock["execution_routing"]["cloud_trinity_required"] or sec_cloud
    )

    blueprint: Dict[str, Any] = {
        "visual_style": {
            "id": vis["id"],
            "category_id": vis["category_id"],
            "name_ar": vis["name_ar"],
            "name_en": vis["name_en"],
            "graphic_design_traits": vis["graphic_design_traits"],
            "video_motion_traits": vis["video_motion_traits"],
        },
        "secondary_style": sec_summary,
        "video_editing_engine": {
            "id": ed["id"],
            "name_ar": ed["name_ar"],
            "name_en": ed["name_en"],
            "video_motion_traits": ed["video_motion_traits"],
            "cadence_mode": elock["video_motion"]["cadence_mode"],
            "recommended_cuts": elock["video_motion"]["recommended_cuts"],
        },
        "dimension_1_graphic_materiality": {
            **vlock["graphic_materiality"],
            "wcag_contrast_primary": contrast_primary,
            "wcag_contrast_secondary": contrast_secondary,
            "wcag_aaa_passed": contrast_primary >= 7.0 and contrast_secondary >= 7.0,
        },
        "dimension_2_motion_and_fps": {
            **vlock["video_motion"],
            "secondary_overlay_cadence": sec_cadence,
            "editing_engine_cadence": elock["video_motion"]["cadence_mode"],
        },
        "dimension_3_typography_vault": {
            **vlock["typography_vault"],
            "max_arabic_families": 2,
            "arabic_css_stack": (
                f"'{vlock['typography_vault']['arabic_headline']}', "
                f"'{vlock['typography_vault']['arabic_body']}', 'Cairo', sans-serif"
            ),
            "letter_spacing_px": 0,
        },
        "dimension_4_audio_and_sfx": {
            "foley_event_ids": merged_foley,
            "visual_sfx_traits_ar": vis["audio_and_sfx"],
            "editing_sfx_traits_ar": ed["audio_and_sfx"],
            "lyria4_genre": vlock["audio_and_sfx_lock"]["lyria4_genre"],
            "bpm_range": vlock["audio_and_sfx_lock"]["bpm_range"],
        },
        "execution_routing": {
            "primary_owner": vlock["execution_routing"]["primary_owner"],
            "artcraft_apps": merged_artcraft,
            "cloud_trinity_required": requires_cloud,
            "rule_3_ban_primitive_3d_audio": True,
        },
    }

    return {
        "engine_version": ENGINE_VERSION,
        "status": "4D_STYLE_LOCKED",
        "valid": True,
        "genre": genre,
        "sheet_mode": sheet_mode,
        "conflicts": [],
        "resolved_4d_blueprint": blueprint,
        "top3_contrasting_directions": recommend_top3_contrasting_styles(brief, genre=genre, sheet_mode=sheet_mode)["recommendations"],
    }
