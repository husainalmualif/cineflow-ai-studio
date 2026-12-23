#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v15.0.0 — Kinetic Video Typography Semiotics, Anti-Slab Safe-Pocket
Director, and HyperFrames Motion Science Engine (`kinetic_typography_director.py`).

100% Pure Python 3.9+ standard library (`Apache-2.0`).
Provides:
1. `ARABIC_TYPE_SEMIOTICS_MATRIX`: 5 calligraphic & emotional genre tracks mapped to the
   Arabic Studio Font Vault (hook fonts, body fonts, backing modes, hero scale contrast).
2. `plan_kinetic_video_typography(...)`: Auto-routes a creative brief across the 5 tracks,
   enforces the No Center-Slab Law (`center_y_ratio = 0.74` on `9:16`, `0.78` on `16:9`,
   reserving center `0.44` strictly for `0-2.2s` Hooks / chapter bursts), emits a 4-tier
   typographic rhythm schedule (`hook_burst`, `lower_pocket_caption`, `micro_hud_callout`,
   `interactive_cta_card`), and builds a self-contained HyperFrames HTML/CSS kinetic snippet.
3. `audit_typography_anti_slab(...)`: Deterministic visual QA auditor flagging
   `CENTER_SLAB_OCCLUSION`, `MONOTONOUS_SINGLE_TEMPLATE`, and `FONT_MOOD_MISMATCH`.
4. CLI entry point with `route`, `audit`, and `hyperframes-preset` subcommands.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

ENGINE_VERSION: str = "18.1.0"
EASE_OUT_BEZIER: str = "cubic-bezier(0.16, 1, 0.3, 1)"

ARABIC_TYPE_SEMIOTICS_MATRIX: Dict[str, Dict[str, Any]] = {
    "festive_street_energetic": {
        "track_id": "festive_street_energetic",
        "label_en": "Festive Street & Energetic Culture",
        "label_ar": "الاحتفالي والشارع الحيوي",
        "calligraphic_lineage": "Display / Rounded / Poster Ruqah",
        "emotional_register": "joyful, tactile, vibrant, high-energy street atmosphere",
        "hook_fonts": ("Marhey", "Rakkas", "Lalezar", "Baloo Bhaijaan 2"),
        "body_fonts": ("Tajawal", "Readex Pro", "Changa"),
        "backing_mode": "lower_pocket_halo",
        "hook_mode": "festival_display_burst",
        "hero_scale": 1.28,
        "hero_scale_contrast": 2.2,
        "words_per_card": (2, 4),
        "palette": {
            "primary_text": "#FFFDF7",
            "hero_accent": "#FFB830",
            "hero_top": "#FFF3C4",
            "accent_secondary": "#FF5E5B",
            "halo_stroke": "rgba(8,10,16,0.94)",
        },
        "keywords": (
            "مهرجان", "بازار", "شارع", "أكل", "اكل", "احتفال", "طعام", "فعالية",
            "كرنفال", "سوق", "شعبي", "ليالي", "نكهة", "مطعم",
            "festival", "bazaar", "street", "food", "carnival", "market",
            "celebration", "night market", "street food", "culinary",
        ),
    },
    "modern_tech_commercial": {
        "track_id": "modern_tech_commercial",
        "label_en": "Modern Tech & Commercial Launch",
        "label_ar": "التقني والتجاري العصري",
        "calligraphic_lineage": "Neo-Kufi / Geometric Arabic Sans",
        "emotional_register": "crisp, engineered, modern, high-precision commercial",
        "hook_fonts": ("Alexandria", "Kufam", "Cairo"),
        "body_fonts": ("IBM Plex Sans Arabic", "Tajawal", "Mada"),
        "backing_mode": "kinetic_word_pop",
        "hook_mode": "festival_display_burst",
        "hero_scale": 1.22,
        "hero_scale_contrast": 2.0,
        "words_per_card": (2, 4),
        "palette": {
            "primary_text": "#F8FAFC",
            "hero_accent": "#38BDF8",
            "hero_top": "#E0F2FE",
            "accent_secondary": "#22D3EE",
            "halo_stroke": "rgba(8,12,24,0.94)",
        },
        "keywords": (
            "تقنية", "تقني", "تطبيق", "برمجة", "ذكاء", "منصة", "شركة", "منتج",
            "إطلاق", "اطلاق", "إعلان", "اعلان", "تطوير", "سحابة",
            "tech", "saas", "app", "software", "startup", "corporate",
            "commercial", "product", "promo", "platform", "coding", "ai",
        ),
    },
    "editorial_luxury_heritage": {
        "track_id": "editorial_luxury_heritage",
        "label_en": "Editorial Luxury, Heritage & Poetic Cinema",
        "label_ar": "الفخامة والتراث والشاعرية السينمائية",
        "calligraphic_lineage": "Ruqaa / Nastaliq / Classical Naskh",
        "emotional_register": "prestigious, poetic, serene, sculptural heritage",
        "hook_fonts": ("Aref Ruqaa", "Gulzar", "El Messiri"),
        "body_fonts": ("Scheherazade New", "Amiri", "Harmattan"),
        "backing_mode": "boxless_feathered_scrim",
        "hook_mode": "boxless_feathered_scrim",
        "hero_scale": 1.30,
        "hero_scale_contrast": 2.2,
        "words_per_card": (2, 5),
        "palette": {
            "primary_text": "#FAF6EE",
            "hero_accent": "#E6B85C",
            "hero_top": "#FFF4CE",
            "accent_secondary": "#C9963B",
            "halo_stroke": "rgba(8,6,10,0.90)",
        },
        "keywords": (
            "فخامة", "فاخر", "تراث", "قصيدة", "شعر", "سينما", "سينمائي",
            "رثاء", "أصالة", "اصالة", "عطور", "مجوهرات", "ملكي", "فن",
            "luxury", "heritage", "poetic", "poem", "elegy", "cinema",
            "cinematic", "editorial", "couture", "perfume", "artisan",
        ),
    },
    "documentary_trusted": {
        "track_id": "documentary_trusted",
        "label_en": "Documentary, Academic & Trusted Journalism",
        "label_ar": "الوثائقي والأكاديمي والصحفي الموثوق",
        "calligraphic_lineage": "Editorial Naskh / Architectural Kufi",
        "emotional_register": "authoritative, analytical, verifiable, calm",
        "hook_fonts": ("El Messiri", "Amiri", "Noto Kufi Arabic"),
        "body_fonts": ("Noto Naskh Arabic", "Harmattan", "IBM Plex Sans Arabic"),
        "backing_mode": "swiss_editorial_card",
        "hook_mode": "swiss_editorial_card",
        "hero_scale": 1.18,
        "hero_scale_contrast": 1.8,
        "words_per_card": (3, 6),
        "palette": {
            "primary_text": "#F8FAFC",
            "hero_accent": "#F3C669",
            "hero_top": "#FFF6D8",
            "accent_secondary": "#94A3B8",
            "halo_stroke": "rgba(10,14,22,0.92)",
        },
        "keywords": (
            "وثائقي", "تعليم", "تعليمي", "بحث", "أكاديمي", "اكاديمي", "جامعة",
            "تقرير", "صحافة", "تحقيق", "علمي", "محاضرة", "تاريخ", "شرح",
            "documentary", "academic", "doc", "journalism", "research",
            "university", "science", "lecture", "explainer", "history", "report",
        ),
    },
    "youth_pop_vlog": {
        "track_id": "youth_pop_vlog",
        "label_en": "Youth Pop, Street Interviews & Creator Vlogs",
        "label_ar": "الشبابي والفلوجات ومقابلات الشارع",
        "calligraphic_lineage": "Expressive Ruqah / Brush Display / Modern Rounded",
        "emotional_register": "spontaneous, witty, fast-paced, creator-first",
        "hook_fonts": ("Rakkas", "Changa", "Lemonada", "Marhey"),
        "body_fonts": ("Tajawal", "Readex Pro", "Cairo"),
        "backing_mode": "kinetic_word_pop",
        "hook_mode": "festival_display_burst",
        "hero_scale": 1.26,
        "hero_scale_contrast": 2.2,
        "words_per_card": (2, 4),
        "palette": {
            "primary_text": "#FFFFFF",
            "hero_accent": "#FFCE32",
            "hero_top": "#FFF7CC",
            "accent_secondary": "#FF4D6D",
            "halo_stroke": "rgba(10,10,18,0.95)",
        },
        "keywords": (
            "فلوج", "فلوغ", "مقابلة", "تحدي", "رياكشن", "ريل", "ريلز",
            "تيك توك", "مقارنة", "تجربة", "شباب", "كواليس",
            "vlog", "interview", "challenge", "creator", "viral",
            "reels", "tiktok", "shorts", "street interview", "pop",
        ),
    },
}

_GENRE_ALIASES: Dict[str, str] = {
    "festive": "festive_street_energetic",
    "festival": "festive_street_energetic",
    "street_food": "festive_street_energetic",
    "street": "festive_street_energetic",
    "tech": "modern_tech_commercial",
    "saas": "modern_tech_commercial",
    "commercial": "modern_tech_commercial",
    "corporate": "modern_tech_commercial",
    "luxury": "editorial_luxury_heritage",
    "heritage": "editorial_luxury_heritage",
    "editorial": "editorial_luxury_heritage",
    "poetic": "editorial_luxury_heritage",
    "documentary": "documentary_trusted",
    "academic": "documentary_trusted",
    "journalism": "documentary_trusted",
    "doc": "documentary_trusted",
    "vlog": "youth_pop_vlog",
    "youth": "youth_pop_vlog",
    "interview": "youth_pop_vlog",
    "creator": "youth_pop_vlog",
}

_SLAB_BACKING_MODES = {
    "frosted_glass_pill",
    "frosted_glass_card",
    "glassmorphism_card",
    "swiss_editorial_card",
    "swiss_card",
    "editorial_card",
}

_NEUTRAL_CORPORATE_HOOK_FONTS = {
    "cairo",
    "arial",
    "tahoma",
    "segoe ui",
    "sans-serif",
}

_AR_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")


def _normalize_match_text(text: str) -> str:
    """Normalize Arabic/Latin text for tolerant keyword routing without altering source text."""
    cleaned = _AR_DIACRITICS_RE.sub("", str(text or "").strip().lower())
    cleaned = cleaned.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    cleaned = cleaned.replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"\s+", " ", cleaned)


def _normalize_format(target_format: str) -> Tuple[str, int, int, float, float]:
    """Return `(format_label, width, height, body_y_ratio, hook_y_ratio)`."""
    raw = str(target_format or "9:16").strip().lower()
    if raw in ("16:9", "landscape", "youtube", "1920x1080"):
        return ("16:9", 1920, 1080, 0.78, 0.46)
    if raw in ("1:1", "square", "1080x1080"):
        return ("1:1", 1080, 1080, 0.76, 0.45)
    if raw in ("4:5", "feed", "1080x1350"):
        return ("4:5", 1080, 1350, 0.75, 0.44)
    return ("9:16", 1080, 1920, 0.74, 0.44)


def resolve_typography_genre(brief: str, genre: str = "auto") -> Tuple[str, List[str]]:
    """
    Resolve one of the 5 tracks in `ARABIC_TYPE_SEMIOTICS_MATRIX` from an explicit
    genre or by scoring bilingual Arabic/English keywords in `brief`.
    """
    req = str(genre or "auto").strip().lower()
    if req in ARABIC_TYPE_SEMIOTICS_MATRIX:
        return (req, ["explicit_genre"])
    if req in _GENRE_ALIASES:
        return (_GENRE_ALIASES[req], [f"alias:{req}"])

    norm_brief = _normalize_match_text(brief)
    if not norm_brief:
        return ("modern_tech_commercial", ["default_fallback"])

    best_track = "modern_tech_commercial"
    best_score = 0
    best_matches: List[str] = []

    for track_id, cfg in ARABIC_TYPE_SEMIOTICS_MATRIX.items():
        score = 0
        hits: List[str] = []
        for kw in cfg["keywords"]:
            norm_kw = _normalize_match_text(kw)
            if not norm_kw:
                continue
            if re.fullmatch(r"[a-z0-9 ]+", norm_kw):
                pat = rf"(?<![a-z0-9]){re.escape(norm_kw)}(?![a-z0-9])"
                matched = bool(re.search(pat, norm_brief))
            else:
                matched = norm_kw in norm_brief
            if matched:
                weight = 3 if " " in norm_kw else (2 if len(norm_kw) >= 5 else 1)
                score += weight
                hits.append(kw)
        if score > best_score:
            best_score = score
            best_track = track_id
            best_matches = hits

    if best_score == 0:
        return ("modern_tech_commercial", ["default_fallback"])
    return (best_track, best_matches)


def build_hyperframes_css_preset(
    track: Dict[str, Any],
    *,
    target_format: str = "9:16",
    hook_text: str = "",
) -> str:
    """
    Generate a self-contained W3C-ALREQ-compliant HyperFrames HTML/CSS kinetic caption
    snippet implementing the No Center-Slab Law, rounded optical contour halo, whole-word
    RTL animations, `cubic-bezier(0.16, 1, 0.3, 1)` ease-out physics, and reduced-motion guard.
    """
    fmt_label, width, height, body_y_ratio, hook_y_ratio = _normalize_format(target_format)
    hook_font = str(track["hook_fonts"][0])
    body_font = str(track["body_fonts"][0])
    hero_scale = float(track["hero_scale"])
    pal = track["palette"]
    body_top_pct = int(round(body_y_ratio * 100))
    hook_top_pct = int(round(hook_y_ratio * 100))
    sample_hook = html_lib.escape(hook_text.strip() or "لحظة تخطف الأنظار")
    sample_body_a = "نكهة"
    sample_body_hero = "لا تُنسى"
    sample_body_b = "في كل لقطة"

    return f"""<!-- CineFlow v{ENGINE_VERSION} HyperFrames Kinetic Typography Preset ({track['track_id']} | {fmt_label}) -->
<style>
  :root {{
    --cf-canvas-w: {width}px;
    --cf-canvas-h: {height}px;
    --cf-hook-font: "{hook_font}", "{body_font}", "Segoe UI", Tahoma, sans-serif;
    --cf-body-font: "{body_font}", "Segoe UI", Tahoma, sans-serif;
    --cf-text-primary: {pal['primary_text']};
    --cf-hero-accent: {pal['hero_accent']};
    --cf-hero-top: {pal['hero_top']};
    --cf-accent-secondary: {pal['accent_secondary']};
    --cf-halo-stroke: {pal['halo_stroke']};
    --cf-hero-scale: {hero_scale:.2f};
    --cf-ease-out: {EASE_OUT_BEZIER};
    --cf-body-y: {body_top_pct}%;
    --cf-hook-y: {hook_top_pct}%;
  }}

  .cf-kinetic-stage {{
    position: relative;
    width: var(--cf-canvas-w);
    height: var(--cf-canvas-h);
    direction: rtl;
    unicode-bidi: isolate;
    overflow: hidden;
    font-feature-settings: "liga" 1, "calt" 1;
    letter-spacing: 0;
  }}

  /* Tier 1: 0-2.2s Explosive Hook Burst (center zone strictly time-boxed) */
  .cf-hook-burst {{
    position: absolute;
    inset-inline: 8%;
    top: var(--cf-hook-y);
    transform: translateY(-50%);
    text-align: center;
    font-family: var(--cf-hook-font, "{hook_font}", "{body_font}", "Segoe UI", Tahoma, sans-serif);
    font-size: clamp(64px, 7.8vw, 132px);
    font-weight: 800;
    line-height: 1.38;
    letter-spacing: 0;
    color: var(--cf-text-primary);
    -webkit-text-stroke: 10px var(--cf-halo-stroke);
    paint-order: stroke fill;
    text-shadow: 0 8px 24px rgba(0, 0, 0, 0.85), 0 0 28px rgba(255, 184, 48, 0.45);
    animation: cfWordRise 320ms var(--cf-ease-out) both;
  }}

  .cf-hook-burst::after {{
    content: "";
    display: block;
    width: 48%;
    height: 10px;
    margin: 14px auto 0;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--cf-accent-secondary), var(--cf-hero-accent), var(--cf-hero-top));
    transform: rotate(-1.3deg);
    box-shadow: 0 4px 18px rgba(255, 126, 64, 0.55);
  }}

  /* Tier 2: Boxless Lower Safe-Pocket Caption (No Center-Slab Law) */
  .cf-lower-pocket {{
    position: absolute;
    inset-inline: 9%;
    top: var(--cf-body-y);
    transform: translateY(-50%);
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    align-items: baseline;
    gap: 0.28em;
    text-align: center;
    font-family: var(--cf-body-font, "{body_font}", "Segoe UI", Tahoma, sans-serif);
    font-size: clamp(48px, 5.8vw, 82px);
    font-weight: 700;
    line-height: 1.48;
    letter-spacing: 0;
    color: var(--cf-text-primary);
  }}

  .cf-word {{
    display: inline-block;
    letter-spacing: 0;
    -webkit-text-stroke: 7px var(--cf-halo-stroke);
    paint-order: stroke fill;
    text-shadow: 0 4px 16px rgba(0, 0, 0, 0.88);
    animation: cfWordRise 260ms var(--cf-ease-out) both;
  }}

  .cf-word--hero {{
    font-family: var(--cf-hook-font, "{hook_font}", "{body_font}", "Segoe UI", Tahoma, sans-serif);
    font-size: calc(1em * var(--cf-hero-scale));
    color: var(--cf-hero-accent);
    text-shadow: 0 6px 22px rgba(0, 0, 0, 0.90), 0 0 22px rgba(255, 184, 48, 0.42);
  }}

  .cf-word--active-pop {{
    padding: 0.08em 0.34em;
    border-radius: 16px;
    background: rgba(255, 184, 48, 0.24);
    border: 2px solid var(--cf-hero-accent);
  }}

  @keyframes cfWordRise {{
    from {{
      opacity: 0;
      transform: translate3d(0, 20px, 0) scale(0.94);
    }}
    to {{
      opacity: 1;
      transform: translate3d(0, 0, 0) scale(1);
    }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    .cf-hook-burst,
    .cf-word {{
      animation: none;
    }}
  }}
</style>
<section class="cf-kinetic-stage" lang="ar" dir="rtl" aria-label="Kinetic Arabic Caption Stage">
  <div class="cf-hook-burst" data-tier="hook_burst" data-window="0.0-2.2">{sample_hook}</div>
  <div class="cf-lower-pocket" data-tier="lower_pocket_caption">
    <span class="cf-word">{sample_body_a}</span>
    <span class="cf-word cf-word--hero cf-word--active-pop">{sample_body_hero}</span>
    <span class="cf-word">{sample_body_b}</span>
  </div>
</section>"""


def _build_4tier_rhythm_schedule(
    track: Dict[str, Any],
    *,
    shot_count: int,
    target_format: str,
    hook_text: str,
) -> List[Dict[str, Any]]:
    """Build a varied 4-tier typographic rhythm schedule across `shot_count` shots."""
    fmt_label, _, _, body_y, hook_y = _normalize_format(target_format)
    hud_y = 0.18 if fmt_label == "9:16" else 0.14
    cta_y = 0.70 if fmt_label == "9:16" else 0.74
    count = max(1, int(shot_count))
    hook_font = str(track["hook_fonts"][0])
    body_font = str(track["body_fonts"][0])
    body_mode = str(track["backing_mode"])
    hook_mode = str(track["hook_mode"])
    cta_mode = (
        "festival_display_burst"
        if track["track_id"] in ("festive_street_energetic", "youth_pop_vlog", "modern_tech_commercial")
        else body_mode
    )
    min_w, max_w = track["words_per_card"]

    # Place strategic micro HUD callouts at ~33% and ~67% re-hook beats on longer timelines
    hud_indices = set()
    if count >= 5:
        hud_indices.add(max(2, int(round((count - 1) * 0.35))))
    if count >= 9:
        hud_indices.add(max(4, int(round((count - 1) * 0.68))))

    schedule: List[Dict[str, Any]] = []
    for idx in range(count):
        if idx == 0:
            tier = "hook_burst"
            bmode = hook_mode
            y_ratio = hook_y
            font_fam = hook_font
            is_hook = True
            is_climax = True
            word_budget = (2, min(4, max_w))
            window_hint = (0.0, 2.2)
            note = hook_text.strip() or "0-2.2s opening kinetic hook in center optical focal burst"
        elif count >= 4 and idx == count - 1:
            tier = "interactive_cta_card"
            bmode = cta_mode
            y_ratio = cta_y
            font_fam = hook_font
            is_hook = False
            is_climax = True
            word_budget = (2, 4)
            window_hint = (round(idx * 2.2, 2), round((idx + 1) * 2.2, 2))
            note = "Closing interactive CTA payoff card anchored safely above bottom UI chrome"
        elif idx in hud_indices:
            tier = "micro_hud_callout"
            bmode = "kinetic_word_pop" if body_mode != "swiss_editorial_card" else "swiss_editorial_card"
            y_ratio = hud_y
            font_fam = body_font
            is_hook = False
            is_climax = False
            word_budget = (1, 3)
            window_hint = (round(idx * 2.2, 2), round((idx + 1) * 2.2, 2))
            note = "Mid-reel pattern-interrupt micro HUD callout (top safe band)"
        else:
            tier = "lower_pocket_caption"
            bmode = body_mode
            y_ratio = body_y
            font_fam = body_font
            is_hook = False
            is_climax = (count >= 6 and idx == count - 2)
            word_budget = (min_w, max_w)
            window_hint = (round(idx * 2.2, 2), round((idx + 1) * 2.2, 2))
            note = "Lower safe-pocket body caption (No Center-Slab Law active)"

        schedule.append({
            "shot_index": idx,
            "tier": tier,
            "backing_mode": bmode,
            "center_y_ratio": y_ratio,
            "font_family": font_fam,
            "is_hook": is_hook,
            "is_climax": is_climax,
            "words_per_card": {"min": word_budget[0], "max": word_budget[1]},
            "ease_out_bezier": EASE_OUT_BEZIER,
            "suggested_window_s": {"start_s": window_hint[0], "end_s": window_hint[1]},
            "notes": note,
        })
    return schedule


def plan_kinetic_video_typography(
    brief: str,
    *,
    genre: str = "auto",
    target_format: str = "9:16",
    shot_count: int = 12,
    hook_text: str = "",
) -> Dict[str, Any]:
    """
    Compile a complete kinetic video typography direction plan enforcing:
    - Arabic calligraphic/emotional semiotics routing across 5 tracks
    - The No Center-Slab Law (`center_y_ratio = 0.74` on `9:16`, `0.78` on `16:9`)
    - Center `0.44` strictly reserved for `0-2.2s` explosive Hook bursts or chapter cards
    - 4-tier typographic rhythm schedule + HyperFrames HTML/CSS preset
    """
    resolved_genre, matched_keywords = resolve_typography_genre(brief, genre=genre)
    track = ARABIC_TYPE_SEMIOTICS_MATRIX[resolved_genre]
    fmt_label, width, height, body_y_ratio, hook_y_ratio = _normalize_format(target_format)
    schedule = _build_4tier_rhythm_schedule(
        track,
        shot_count=shot_count,
        target_format=fmt_label,
        hook_text=hook_text,
    )
    hyperframes_snippet = build_hyperframes_css_preset(
        track,
        target_format=fmt_label,
        hook_text=hook_text,
    )

    hook_font = str(track["hook_fonts"][0])
    body_font = str(track["body_fonts"][0])
    uses_ruqaa = ("aref ruqaa" in hook_font.lower()) or ("aref ruqaa" in body_font.lower())

    rhythm_tiers = {
        "hook_burst": {
            "window_s": "0.0-2.2",
            "backing_mode": track["hook_mode"],
            "center_y_ratio": hook_y_ratio,
            "font_family": hook_font,
            "purpose": "High-contrast scroll-stopper hook strictly limited to opening 0-2.2s or explicit chapter breaks.",
        },
        "lower_pocket_caption": {
            "window_s": "body_beats",
            "backing_mode": track["backing_mode"],
            "center_y_ratio": body_y_ratio,
            "font_family": body_font,
            "purpose": "Boxless optical contour halo or active-word pop keeping central 35%-65% subject footage 100% unobstructed.",
        },
        "micro_hud_callout": {
            "window_s": "pattern_interrupt_rehooks",
            "backing_mode": "kinetic_word_pop" if track["backing_mode"] != "swiss_editorial_card" else "swiss_editorial_card",
            "center_y_ratio": 0.18 if fmt_label == "9:16" else 0.14,
            "font_family": body_font,
            "purpose": "Compact 1-3 word top-band metric/context badge refreshing viewer eye-trace mid-video.",
        },
        "interactive_cta_card": {
            "window_s": "closing_payoff",
            "backing_mode": "festival_display_burst" if resolved_genre in ("festive_street_energetic", "youth_pop_vlog", "modern_tech_commercial") else track["backing_mode"],
            "center_y_ratio": 0.70 if fmt_label == "9:16" else 0.74,
            "font_family": hook_font,
            "purpose": "Final emotional or action payoff above bottom platform chrome.",
        },
    }

    return {
        "engine": "cineflow_kinetic_typography_director",
        "version": ENGINE_VERSION,
        "brief": str(brief or "").strip(),
        "genre": resolved_genre,
        "matched_keywords": matched_keywords,
        "target_format": fmt_label,
        "canvas": {"width": width, "height": height},
        "calligraphic_lineage": track["calligraphic_lineage"],
        "emotional_register": track["emotional_register"],
        "fonts": {
            "hook_font": hook_font,
            "hook_fonts": list(track["hook_fonts"]),
            "body_font": body_font,
            "body_fonts": list(track["body_fonts"]),
            "max_arabic_families": 2,
            "ruqaa_zwj_guard_required": uses_ruqaa,
        },
        "backing_mode": track["backing_mode"],
        "hook_mode": track["hook_mode"],
        "hero_scale": float(track["hero_scale"]),
        "hero_scale_contrast": float(track["hero_scale_contrast"]),
        "ease_out_bezier": EASE_OUT_BEZIER,
        "body_center_y_ratio": body_y_ratio,
        "hook_center_y_ratio": hook_y_ratio,
        "safe_pockets": {
            "no_center_slab_law": True,
            "protected_subject_band_y": [0.35, 0.65],
            "body_center_y_ratio": body_y_ratio,
            "hook_center_y_ratio": hook_y_ratio,
            "hook_max_window_s": 2.2,
            "hud_center_y_ratio": 0.18 if fmt_label == "9:16" else 0.14,
            "cta_center_y_ratio": 0.70 if fmt_label == "9:16" else 0.74,
            "platform_ui_chrome_avoidance": (
                {"top_dead_zone_y": [0.0, 0.13], "bottom_dead_zone_y": [0.82, 1.0], "right_rail_x": [0.86, 1.0]}
                if fmt_label == "9:16"
                else {"top_dead_zone_y": [0.0, 0.08], "bottom_dead_zone_y": [0.88, 1.0], "right_rail_x": [0.94, 1.0]}
            ),
        },
        "motion_physics": {
            "ease_out_bezier": EASE_OUT_BEZIER,
            "entry_duration_ms": 260,
            "exit_duration_ms": 180,
            "words_per_card_min": int(track["words_per_card"][0]),
            "words_per_card_max": int(track["words_per_card"][1]),
            "hero_scale": float(track["hero_scale"]),
            "hero_scale_contrast": float(track["hero_scale_contrast"]),
            "whole_word_arabic_only": True,
            "optical_contour_stroke_ratio": 0.16,
        },
        "palette": dict(track["palette"]),
        "rhythm_tiers": rhythm_tiers,
        "rhythm_schedule": schedule,
        "hyperframes_css_preset": hyperframes_snippet,
    }


def _extract_cue_y_ratio(
    cue: Dict[str, Any],
    *,
    cue_backing: str,
    is_portrait: bool,
) -> float:
    """Resolve effective vertical ratio `y in [0.0, 1.0]` for an audited cue."""
    if cue.get("center_y_ratio") is not None:
        return float(cue["center_y_ratio"])
    if cue.get("y_ratio") is not None:
        return float(cue["y_ratio"])
    if cue.get("center_y") is not None:
        raw_y = float(cue["center_y"])
        if raw_y <= 1.0:
            return raw_y
        canvas_h = 1920.0 if is_portrait else 1080.0
        return raw_y / canvas_h
    if cue_backing in ("lower_pocket_halo", "kinetic_word_pop"):
        return 0.74 if is_portrait else 0.78
    if cue_backing == "festival_display_burst":
        if bool(cue.get("is_hook")) or bool(cue.get("is_climax")):
            return 0.44 if is_portrait else 0.46
        return 0.74 if is_portrait else 0.78
    return 0.54 if is_portrait else 0.73


def audit_typography_anti_slab(
    subtitle_events: Sequence[Dict[str, Any]],
    *,
    backing_mode: str = "frosted_glass_pill",
    aspect_ratio: str = "9:16",
    caption_font: str = "Cairo",
    hook_font: str = "Cairo",
    genre: str = "festive_street_energetic",
) -> Dict[str, Any]:
    """
    Audit a subtitle/caption timeline against CineFlow v15 Kinetic Typography Science:
    1. `CENTER_SLAB_OCCLUSION`: Flags glass/card slabs sitting in `0.35 <= y <= 0.65` on `9:16` body cues.
    2. `MONOTONOUS_SINGLE_TEMPLATE`: Flags `>= 6` cues locked to one identical mode+Y without hook/CTA variety.
    3. `FONT_MOOD_MISMATCH`: Flags neutral corporate `Cairo` as `hook_font` on festive or luxury/heritage tracks.
    """
    resolved_genre, _ = resolve_typography_genre("", genre=genre)
    track = ARABIC_TYPE_SEMIOTICS_MATRIX[resolved_genre]
    fmt_label, _, _, rec_body_y, rec_hook_y = _normalize_format(aspect_ratio)
    is_portrait = fmt_label in ("9:16", "4:5")
    base_backing = str(backing_mode or "frosted_glass_pill").strip().lower()
    events = [ev for ev in (subtitle_events or []) if isinstance(ev, dict)]

    violations: List[Dict[str, Any]] = []
    penalty = 0

    # 1. Check CENTER_SLAB_OCCLUSION on 9:16 body cues
    slab_culprits: List[int] = []
    distinct_states = set()
    has_hook_treatment = False
    has_cta_or_hud = False

    for idx, cue in enumerate(events):
        cue_backing = str(cue.get("backing_mode") or base_backing).strip().lower()
        tier = str(cue.get("tier") or "").strip().lower()
        is_hook = bool(cue.get("is_hook")) or tier == "hook_burst"
        is_chapter = bool(cue.get("is_chapter")) or tier == "chapter_card"
        is_cta_or_hud = bool(cue.get("is_cta")) or tier in ("interactive_cta_card", "micro_hud_callout")
        y_val = _extract_cue_y_ratio(cue, cue_backing=cue_backing, is_portrait=is_portrait)

        if is_hook:
            has_hook_treatment = True
        if is_cta_or_hud:
            has_cta_or_hud = True
        distinct_states.add((cue_backing, round(y_val, 2)))

        if is_portrait and not is_hook and not is_chapter:
            if cue_backing in _SLAB_BACKING_MODES and 0.35 <= y_val <= 0.65:
                slab_culprits.append(idx)

    # Even if no events were supplied yet, flag a portrait slab default configuration proactively
    default_slab_occlusion = (
        is_portrait
        and not events
        and base_backing in _SLAB_BACKING_MODES
    )

    if slab_culprits or default_slab_occlusion:
        penalty += 40
        violations.append({
            "code": "CENTER_SLAB_OCCLUSION",
            "severity": "error",
            "affected_cue_indices": slab_culprits,
            "message": (
                f"Detected {len(slab_culprits) if slab_culprits else 'default'} body cue(s) using "
                f"slab backing ('{base_backing}') inside the protected vertical subject zone "
                f"(0.35 <= y <= 0.65) on {fmt_label}. Move body cues to lower safe pocket "
                f"y={rec_body_y:.2f} with '{track['backing_mode']}'."
            ),
        })

    # 2. Check MONOTONOUS_SINGLE_TEMPLATE (>= 6 cues with 1 identical visual state and zero hook/CTA variety)
    if len(events) >= 6 and len(distinct_states) <= 1 and not has_hook_treatment and not has_cta_or_hud:
        penalty += 25
        violations.append({
            "code": "MONOTONOUS_SINGLE_TEMPLATE",
            "severity": "error",
            "affected_cue_indices": list(range(len(events))),
            "message": (
                f"All {len(events)} cues share identical backing mode and vertical anchor with no "
                "distinct opening hook_burst or closing interactive_cta_card. Introduce at least "
                "2-4 rhythm tiers (hook_burst, lower_pocket_caption, micro_hud_callout, interactive_cta_card)."
            ),
        })

    # 3. Check FONT_MOOD_MISMATCH (neutral corporate Cairo as hook_font on festive or luxury/heritage)
    hook_low = str(hook_font or "").strip().lower()
    if resolved_genre in ("festive_street_energetic", "editorial_luxury_heritage") and hook_low in _NEUTRAL_CORPORATE_HOOK_FONTS:
        penalty += 25
        violations.append({
            "code": "FONT_MOOD_MISMATCH",
            "severity": "error",
            "affected_cue_indices": [],
            "message": (
                f"Hook font '{hook_font}' is a neutral corporate face mismatched with "
                f"'{resolved_genre}'. Switch hook_font to one of {list(track['hook_fonts'])}."
            ),
        })

    score = max(0, 100 - penalty)
    action_steps: List[str] = []
    codes = {v["code"] for v in violations}
    if "CENTER_SLAB_OCCLUSION" in codes:
        action_steps.append(
            f"Switch body backing_mode from '{base_backing}' to '{track['backing_mode']}' "
            f"and anchor body cues at center_y_ratio={rec_body_y:.2f}."
        )
    if "MONOTONOUS_SINGLE_TEMPLATE" in codes:
        action_steps.append(
            f"Assign cue 0 as is_hook=True ({track['hook_mode']} at center_y_ratio={rec_hook_y:.2f}) "
            "and add a mid-reel micro_hud_callout plus closing interactive_cta_card."
        )
    if "FONT_MOOD_MISMATCH" in codes:
        action_steps.append(
            f"Replace hook_font '{hook_font}' with '{track['hook_fonts'][0]}' "
            f"(pair with body_font '{track['body_fonts'][0]}')."
        )

    return {
        "passed": len(violations) == 0,
        "score": int(score),
        "violations": violations,
        "metrics": {
            "cue_count": len(events),
            "aspect_ratio": fmt_label,
            "genre": resolved_genre,
            "backing_mode": base_backing,
            "caption_font": str(caption_font),
            "hook_font": str(hook_font),
            "center_slab_cue_count": len(slab_culprits),
            "distinct_visual_states": len(distinct_states),
            "has_hook_treatment": has_hook_treatment,
            "has_cta_or_hud": has_cta_or_hud,
        },
        "recommended_fix": {
            "genre": resolved_genre,
            "backing_mode": track["backing_mode"],
            "hook_mode": track["hook_mode"],
            "body_center_y_ratio": rec_body_y,
            "hook_center_y_ratio": rec_hook_y,
            "hook_font": track["hook_fonts"][0],
            "body_font": track["body_fonts"][0],
            "hero_scale": float(track["hero_scale"]),
            "action_steps": action_steps,
        },
    }


def build_rtl_motion_physics_spec(
    word_count: int = 4,
    *,
    fps: int = 30,
    exit_speed_ratio: float = 0.6,
) -> Dict[str, Any]:
    """Compile v17.0.0 Arabic RTL motion physics, diacritic-safe clip-path, reading dwell, and Land-and-Hold rules."""
    words = max(1, int(word_count))
    eff_fps = max(24, int(fps))
    enter_frames = max(8, round(0.35 * eff_fps))
    ratio = max(0.4, min(0.85, float(exit_speed_ratio)))
    exit_frames = max(6, round(enter_frames * ratio))
    min_hold_s = round(0.6 + 0.4 * words, 2)
    return {
        "engine_version": ENGINE_VERSION,
        "direction": "rtl",
        "enter_from_x_px": 48,
        "settle_x_px": 0,
        "exit_to_x_px": -48,
        "enter_frames": enter_frames,
        "exit_frames": exit_frames,
        "exit_speed_ratio": round(ratio, 2),
        "easing_curve": EASE_OUT_BEZIER,
        "progress_bar_transform_origin": "right center",
        "clip_path_template": "inset(-0.3em 0 -0.3em {pct}%)",
        "clip_path_vertical_bleed_em": 0.3,
        "min_hold_s": min_hold_s,
        "reading_dwell_formula": "0.6 + 0.4 * words",
        "land_and_hold_enforced": True,
        "forbidden_idle_animations": ["pulse", "bounce", "wiggle", "infinite-scale"],
    }


def audit_rtl_land_and_hold(
    cues_or_css: Union[str, Sequence[Dict[str, Any]]],
    *,
    rtl: bool = True,
) -> Dict[str, Any]:
    """Audit CSS snippets or subtitle cue dicts for Land-and-Hold violations, tight clip masks, and short reading dwells."""
    violations: List[Dict[str, Any]] = []
    if isinstance(cues_or_css, str):
        css = cues_or_css
        if re.search(r"(?:animation|@keyframes)[^\n;{}]*(?:pulse|bounce|wiggle)|infinite[^\n;{}]*scale", css, re.IGNORECASE):
            violations.append({
                "code": "LAND_AND_HOLD_IDLE_PULSE",
                "severity": "error",
                "message": "Landed titles must stay dead-still; remove idle pulse/infinite scale loops.",
            })
        if rtl and re.search(r"clip-path\s*:\s*inset\(\s*0(?:px|em|%)?\s+", css, re.IGNORECASE):
            violations.append({
                "code": "DIACRITIC_CLIP_MASK_TIGHT",
                "severity": "error",
                "message": "Arabic clip-path masks must use vertical bleed `inset(-0.3em 0 -0.3em p%)` to avoid clipping diacritics and dots.",
            })
        if rtl and re.search(r"transform-origin\s*:\s*left\b", css, re.IGNORECASE):
            violations.append({
                "code": "RTL_PROGRESS_ORIGIN_WRONG",
                "severity": "error",
                "message": "RTL progress bars and wipes must anchor `transform-origin: right center`.",
            })
    else:
        for idx, cue in enumerate(cues_or_css or []):
            if not isinstance(cue, dict):
                continue
            anim = str(cue.get("idle_animation") or cue.get("animation") or "").lower()
            if any(bad in anim for bad in ("pulse", "bounce", "wiggle", "infinite")):
                violations.append({
                    "code": "LAND_AND_HOLD_IDLE_PULSE",
                    "severity": "error",
                    "cue_index": idx,
                    "message": f"Cue #{idx} uses forbidden idle animation '{anim}' after landing.",
                })
            text = str(cue.get("text") or cue.get("text_ar") or "").strip()
            words = [w for w in text.split() if w]
            if words and cue.get("start_s") is not None and cue.get("end_s") is not None:
                dur = float(cue["end_s"]) - float(cue["start_s"])
                min_hold = round(0.6 + 0.4 * len(words), 2)
                if dur < min_hold:
                    violations.append({
                        "code": "READING_DWELL_TOO_SHORT",
                        "severity": "warning",
                        "cue_index": idx,
                        "message": f"Cue #{idx} duration {dur:.2f}s is below Arabic reading floor {min_hold:.2f}s for {len(words)} word(s).",
                    })
    error_count = sum(1 for v in violations if v["severity"] == "error")
    return {
        "passed": error_count == 0,
        "error_count": error_count,
        "warning_count": len(violations) - error_count,
        "violations": violations,
    }


def _configure_utf8_stdout() -> None:
    """Ensure clean UTF-8 output on Windows consoles when emitting Arabic JSON."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for `route`, `audit`, and `hyperframes-preset`."""
    _configure_utf8_stdout()
    parser = argparse.ArgumentParser(
        prog="kinetic_typography_director.py",
        description="CineFlow v15.0.0 Kinetic Video Typography Semiotics & Anti-Slab Director",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_route = sub.add_parser("route", help="Route a brief to an Arabic typographic track and 4-tier rhythm plan.")
    p_route.add_argument("brief", help="Creative brief text (Arabic or English).")
    p_route.add_argument("--genre", default="auto", help="Track override or 'auto'.")
    p_route.add_argument("--format", dest="target_format", default="9:16", help="Target aspect ratio (9:16, 16:9, 1:1, 4:5).")
    p_route.add_argument("--shots", type=int, default=12, help="Number of timeline shots.")
    p_route.add_argument("--hook", default="", help="Optional opening hook text.")

    p_audit = sub.add_parser("audit", help="Audit subtitle events for center-slab occlusion, monotony, and font mismatch.")
    p_audit.add_argument("--cues-json", default="", help="Optional JSON file containing a list of subtitle event dicts.")
    p_audit.add_argument("--backing-mode", default="frosted_glass_pill", help="Global backing mode under audit.")
    p_audit.add_argument("--aspect-ratio", default="9:16", help="Canvas aspect ratio.")
    p_audit.add_argument("--caption-font", default="Cairo", help="Body caption font family.")
    p_audit.add_argument("--hook-font", default="Cairo", help="Hook display font family.")
    p_audit.add_argument("--genre", default="festive_street_energetic", help="Expected semiotic genre track.")

    p_hf = sub.add_parser("hyperframes-preset", help="Emit a self-contained HyperFrames HTML/CSS kinetic caption preset.")
    p_hf.add_argument("--genre", default="festive_street_energetic", help="Track key or 'auto' (used with --brief).")
    p_hf.add_argument("--brief", default="", help="Optional brief for auto-routing.")
    p_hf.add_argument("--format", dest="target_format", default="9:16", help="Target aspect ratio.")
    p_hf.add_argument("--hook", default="", help="Optional sample hook text.")
    p_hf.add_argument("--raw", action="store_true", help="Print raw HTML/CSS snippet instead of JSON wrapper.")

    args = parser.parse_args(argv)

    if args.command == "route":
        plan = plan_kinetic_video_typography(
            args.brief,
            genre=args.genre,
            target_format=args.target_format,
            shot_count=args.shots,
            hook_text=args.hook,
        )
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    if args.command == "audit":
        cues: List[Dict[str, Any]] = []
        if args.cues_json:
            raw_data = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
            if isinstance(raw_data, list):
                cues = raw_data
            elif isinstance(raw_data, dict) and isinstance(raw_data.get("cues"), list):
                cues = raw_data["cues"]
        report = audit_typography_anti_slab(
            cues,
            backing_mode=args.backing_mode,
            aspect_ratio=args.aspect_ratio,
            caption_font=args.caption_font,
            hook_font=args.hook_font,
            genre=args.genre,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["passed"] else 1

    resolved_genre, _ = resolve_typography_genre(args.brief, genre=args.genre)
    track = ARABIC_TYPE_SEMIOTICS_MATRIX[resolved_genre]
    snippet = build_hyperframes_css_preset(
        track,
        target_format=args.target_format,
        hook_text=args.hook,
    )
    if args.raw:
        print(snippet)
        return 0
    print(
        json.dumps(
            {
                "genre": resolved_genre,
                "target_format": args.target_format,
                "ease_out_bezier": EASE_OUT_BEZIER,
                "hook_font": track["hook_fonts"][0],
                "body_font": track["body_fonts"][0],
                "backing_mode": track["backing_mode"],
                "hyperframes_css_preset": snippet,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
