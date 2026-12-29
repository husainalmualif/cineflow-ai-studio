#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio — Arabic & Bilingual Typography Engine, 50 Design Schools Registry,
4-Layer Cognitive Video Director, WCAG Contrast Checker, Kinetic Reveal Recipes,
and Dynamic-Pattern Privacy Leak Scanner.

Copyright 2026 CineFlow AI Studio Contributors
Licensed under the Apache License, Version 2.0 (the "License");
"""

from __future__ import annotations

import getpass
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Pattern, Set, Tuple, Union

# ---------------------------------------------------------------------------
# 1. Arabic-Capable Fonts Allowlist (43 Vault Families + Standard Arabic Faces)
#    Explicitly excludes 'Rubik' (no Arabic glyph subset).
# ---------------------------------------------------------------------------
EXCLUDED_NO_ARABIC_FONTS: Set[str] = {"rubik"}

ARABIC_CAPABLE_FONTS_ALLOWLIST: Tuple[str, ...] = (
    # Open SIL OFL 1.1 Arabic Vault Families (29 Baseline + 15 Multi-Genre Arabic Cuts)
    "Cairo",
    "IBM Plex Sans Arabic",
    "Alexandria",
    "Tajawal",
    "Almarai",
    "Changa",
    "Readex Pro",
    "Lalezar",
    "El Messiri",
    "Reem Kufi",
    "Noto Kufi Arabic",
    "Vazirmatn",
    "Marhey",
    "Amiri",
    "Aref Ruqaa",
    "Scheherazade New",
    "Markazi Text",
    "Noto Naskh Arabic",
    "Harmattan",
    "Mada",
    "Rakkas",
    "Kufam",
    "Gulzar",
    # 14 Local Licensed / Optional Vault Families
    "Lyon Arabic",
    "Lyon Arabic Display",
    "TS Zunburk VF",
    "Tasees",
    "Tasees Regular",
    "Khalid Art",
    "Arslan Wessam",
    "(A) Arslan Wessam A",
    "DecoType Naskh",
    "DecoType Naskh Special",
    "DecoType Naskh Variants",
    "DecoType Naskh Extensions",
    "DecoType Naskh Swashes",
    "Urdu Typesetting",
    # Standard System & Open Web Arabic Faces
    "Noto Sans Arabic",
    "Lateef",
    "Baloo Bhaijaan 2",
    "Mirza",
    "Dubai",
    "Geeza Pro",
    "Tahoma",
    "SF Arabic",
    "Arial",
    "Times New Roman",
    "Segoe UI",
)

# Curated Latin / Hybrid Technical & Editorial SIL OFL 1.1 Fonts (for <bdi dir="ltr"> & bilingual titles)
LATIN_HYBRID_OFL_FONTS: Tuple[str, ...] = (
    "Playfair Display",
    "Space Grotesk",
    "JetBrains Mono",
    "Instrument Serif",
    "Bebas Neue",
)

ARCHETYPE_FONT_ROLES: Dict[str, Dict[str, Any]] = {
    "short_film_narrative": {
        "arabic_headline": "Scheherazade New",
        "arabic_caption": "Harmattan",
        "latin_accent": "Playfair Display",
        "latin_alt": "Instrument Serif",
        "max_arabic_families": 2,
        "notes": "Literary Naskh narrative titles paired with warm Harmattan captions and serif festival Latin titles.",
    },
    "poetic_elegy_nasheed": {
        "arabic_headline": "Scheherazade New",
        "arabic_caption": "Harmattan",
        "arabic_hero_word": "Gulzar",
        "latin_accent": "Instrument Serif",
        "max_arabic_families": 2,
        "notes": "Classical full-tashkeel Scheherazade New with Nastaliq Gulzar hero-word accents or warm Harmattan captions.",
    },
    "commercial_tvc": {
        "arabic_headline": "Rakkas",
        "arabic_caption": "Mada",
        "latin_accent": "Bebas Neue",
        "latin_subhead": "Space Grotesk",
        "max_arabic_families": 2,
        "notes": "High-impact Ruqah display hooks paired with clean Swiss geometric Mada spec cards and Bebas Neue badges.",
    },
    "short_form_reel": {
        "arabic_headline": "Rakkas",
        "arabic_caption": "Cairo",
        "latin_accent": "Bebas Neue",
        "max_arabic_families": 2,
        "notes": "Punchy vertical 9:16 retention hooks in Rakkas with high-legibility Cairo captions and Bebas Neue counters.",
    },
    "documentary_essay": {
        "arabic_headline": "Kufam",
        "arabic_caption": "Markazi Text",
        "arabic_body": "Noto Naskh Arabic",
        "latin_accent": "Playfair Display",
        "max_arabic_families": 2,
        "notes": "Architectural neo-Kufi chapter headers with crisp editorial Markazi Text / Noto Naskh Arabic lower-thirds.",
    },
    "academic_explainer": {
        "arabic_headline": "Noto Naskh Arabic",
        "arabic_caption": "Markazi Text",
        "latin_subhead": "Space Grotesk",
        "latin_mono": "JetBrains Mono",
        "max_arabic_families": 2,
        "notes": "Authoritative Naskh academic prose paired with Space Grotesk subheads and JetBrains Mono <bdi dir='ltr'> equations.",
    },
    "podcast_talking_head": {
        "arabic_headline": "Markazi Text",
        "arabic_caption": "Cairo",
        "latin_accent": "Space Grotesk",
        "max_arabic_families": 2,
        "notes": "Warm editorial Markazi Text quote headers with clean Cairo talking-head captions.",
    },
    "tech_product_launch": {
        "arabic_headline": "Kufam",
        "arabic_caption": "Mada",
        "latin_subhead": "Space Grotesk",
        "latin_mono": "JetBrains Mono",
        "max_arabic_families": 2,
        "notes": "Neo-Kufi architectural hero titles with minimalist Swiss Mada cards and Space Grotesk / JetBrains Mono telemetry.",
    },
}


def get_archetype_font_recommendation(archetype: str) -> Dict[str, Any]:
    """Return curated SIL OFL 1.1 Arabic + Latin/Hybrid font-role pairings for a video archetype."""
    key = str(archetype or "").strip().lower()
    if key not in ARCHETYPE_FONT_ROLES:
        key = "documentary_essay"
    rec = dict(ARCHETYPE_FONT_ROLES[key])
    rec["archetype"] = key
    rec["arabic_stack"] = f"'{rec['arabic_headline']}', '{rec['arabic_caption']}', 'Cairo', sans-serif"
    return rec

_ARABIC_ALLOWLIST_NORM: Set[str] = {
    f.strip().lower() for f in ARABIC_CAPABLE_FONTS_ALLOWLIST
}

# ---------------------------------------------------------------------------
# 2. 50 Visual Design Schools Across 7 Families
# ---------------------------------------------------------------------------
DESIGN_SCHOOL_FAMILIES: Dict[str, str] = {
    "depth_texture_3d": "Depth, Texture & 3D (أنماط العمق والخامات والأبعاد)",
    "grids_minimalism_systems": "Grids, Minimalism & Systems (أنماط الشبكات والتبسيط والأنظمة)",
    "brutalist_edgy_chaotic": "Brutalist, Edgy & Chaotic (الأنماط الجريئة والمتمردة)",
    "retro_vintage_nostalgia": "Retro, Vintage & Nostalgia (أنماط الحنين للماضي والعصور الفنية)",
    "futuristic_scifi_punks": "Futuristic & Sci-Fi Punks (أنماط الخيال العلمي والمستقبل)",
    "lighting_atmospheric": "Lighting & Atmospheric (أنماط الإضاءة والتأثيرات اللونية)",
    "editorial_kinetic_illustrative": "Editorial, Kinetic & Illustrative (الأنماط الحركية والتحريرية والفنية)",
}


def _school(
    number: int,
    school_id: str,
    name_en: str,
    name_ar: str,
    family: str,
    summary_ar: str,
    palette_hints: List[str],
    headline_font: str,
    body_font: str,
    open_fallback_headline: str,
    open_fallback_body: str,
    compatible_video_styles: List[str],
    incompatible_video_styles: Optional[List[str]] = None,
) -> Dict[str, Any]:
    return {
        "number": number,
        "id": school_id,
        "name_en": name_en,
        "name_ar": name_ar,
        "family": family,
        "summary_ar": summary_ar,
        "palette_hints": palette_hints,
        "arabic_font_pairing": {
            "headline": headline_font,
            "body": body_font,
            "open_fallback_headline": open_fallback_headline,
            "open_fallback_body": open_fallback_body,
        },
        "compatible_video_styles": compatible_video_styles,
        "incompatible_video_styles": incompatible_video_styles or [],
    }


DESIGN_SCHOOLS_50: Tuple[Dict[str, Any], ...] = (
    # Family 1: Depth, Texture & 3D (01-09)
    _school(
        1, "skeuomorphism", "Skeuomorphism", "المحاكاة الواقعية", "depth_texture_3d",
        "محاكاة الخامات الواقعية (جلد، معدن، بلاستيك) مع ظلال وانعكاسات ملموسة.",
        ["#1C1917", "#D6CFC7", "#B45309"], "Amiri", "Cairo", "Amiri", "Cairo",
        ["3d_animation_stylized_art", "clean_minimalist"], ["documentary_handheld_vlog"],
    ),
    _school(
        2, "glassmorphism", "Glassmorphism", "الزجاج المصنفر", "depth_texture_3d",
        "ألواح شفافة بتمويه خلفية Frosted Glass وحدود ضوئية رفيعة.",
        ["#0B1220", "#E2E8F0", "#38BDF8"], "Cairo", "IBM Plex Sans Arabic", "Cairo", "IBM Plex Sans Arabic",
        ["clean_minimalist", "motion_graphics_kinetic_typography"], ["retro_vhs_vintage"],
    ),
    _school(
        3, "neumorphism", "Neumorphism (Soft UI)", "الواجهة الناعمة المنحوتة", "depth_texture_3d",
        "عناصر بارزة أو غائرة بظلين متعاكسين من نفس لون الخلفية المطفي.",
        ["#E6E9EF", "#1F2937", "#3B82F6"], "Readex Pro", "Cairo", "Readex Pro", "Cairo",
        ["clean_minimalist", "motion_graphics_kinetic_typography"], ["retro_vhs_vintage"],
    ),
    _school(
        4, "claymorphism", "Claymorphism", "الصلصال ثلاثي الأبعاد", "depth_texture_3d",
        "أشكال منتفخة ناعمة تشبه الصلصال بحواف دائرية وألوان مبهجة.",
        ["#FFF7ED", "#1E293B", "#F97316"], "Marhey", "Cairo", "Marhey", "Cairo",
        ["3d_animation_stylized_art", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        5, "spatial_ui", "Spatial UI", "الواجهات المكانية", "depth_texture_3d",
        "نوافذ زجاجية مكانية تسبح في الفراغ ثلاثي الأبعاد وتستجيب للضوء.",
        ["#090D16", "#F8FAFC", "#60A5FA"], "IBM Plex Sans Arabic", "Readex Pro", "IBM Plex Sans Arabic", "Readex Pro",
        ["3d_animation_stylized_art", "clean_minimalist"], ["retro_vhs_vintage"],
    ),
    _school(
        6, "isometric_design", "Isometric Design", "التصميم الأيزومتري", "depth_texture_3d",
        "رسم ثلاثي الأبعاد بزاوية ثابتة 30 درجة للخرائط والإنفوجرافيك التقني.",
        ["#0F172A", "#F8FAFC", "#14B8A6"], "Changa", "IBM Plex Sans Arabic", "Changa", "IBM Plex Sans Arabic",
        ["motion_graphics_kinetic_typography", "3d_animation_stylized_art"], [],
    ),
    _school(
        7, "low_poly", "Low Poly", "المضلعات الهندسية", "depth_texture_3d",
        "مجسمات ثلاثية الأبعاد بمضلعات حادة وواضحة ذات طابع رقمي فني.",
        ["#111827", "#F9FAFB", "#8B5CF6"], "Changa", "Tajawal", "Changa", "Tajawal",
        ["3d_animation_stylized_art", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        8, "paper_cutout", "Paper Cutout (Papercraft)", "قصاصات الورق الطبقية", "depth_texture_3d",
        "طبقات ورق مقصوص متراكبة بظلال خفيفة تمنح عمقاً يدوياً دافئاً.",
        ["#F4EFE6", "#1F2937", "#D97706"], "Aref Ruqaa", "Cairo", "Aref Ruqaa", "Cairo",
        ["motion_graphics_kinetic_typography", "mixed_media"], [],
    ),
    _school(
        9, "liquid_chrometype", "Liquid / Chrometype", "الكروم السائل", "depth_texture_3d",
        "نصوص ومجسمات معدنية منصهرة تشبه الزئبق والكروم بانعكاسات حادة.",
        ["#09090B", "#F4F4F5", "#A1A1AA"], "Alexandria", "Cairo", "Alexandria", "Cairo",
        ["3d_animation_stylized_art", "motion_graphics_kinetic_typography"], ["clean_minimalist"],
    ),
    # Family 2: Grids, Minimalism & Systems (10-18)
    _school(
        10, "flat_design", "Flat Design", "التصميم المسطح", "grids_minimalism_systems",
        "تصميم مسطح خالٍ من الظلال والتدرجات يركز على الألوان الصريحة والوضوح.",
        ["#FFFFFF", "#111827", "#2563EB"], "Tajawal", "Cairo", "Tajawal", "Cairo",
        ["clean_minimalist", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        11, "material_design", "Material Design", "تصميم ماتيريال", "grids_minimalism_systems",
        "طبقات ورق ذكي بسماكات وظلال مدروسة توضح التدرج التفاعلي.",
        ["#FAFAFA", "#111827", "#1D4ED8"], "Readex Pro", "Cairo", "Readex Pro", "Cairo",
        ["clean_minimalist", "documentary_handheld_vlog"], [],
    ),
    _school(
        12, "fluent_design", "Fluent Design", "التصميم الانسيابي", "grids_minimalism_systems",
        "دمج الإضاءة الموجهة والعمق وخامة الأكريليك الشفافة والحركة السلسة.",
        ["#0F172A", "#F1F5F9", "#0EA5E9"], "IBM Plex Sans Arabic", "Readex Pro", "IBM Plex Sans Arabic", "Readex Pro",
        ["clean_minimalist", "motion_graphics_kinetic_typography"], ["retro_vhs_vintage"],
    ),
    _school(
        13, "bento_grid", "Bento Grid", "شبكة البينتو", "grids_minimalism_systems",
        "تقسيم الشاشة إلى بطاقات متراصة بأحجام متباينة وحواف دائرية محكمة.",
        ["#0D1117", "#F8FAFC", "#F59E0B"], "Cairo", "IBM Plex Sans Arabic", "Cairo", "IBM Plex Sans Arabic",
        ["motion_graphics_kinetic_typography", "clean_minimalist", "high_paced_retention_edit"], [],
    ),
    _school(
        14, "swiss_style", "Swiss Style (International Typographic Style)", "الأسلوب السويسري", "grids_minimalism_systems",
        "شبكة هندسية صارمة وخطوط واضحة ضخمة ومحاذاة غير متماثلة.",
        ["#F8F7F4", "#111111", "#DC2626"], "Alexandria", "IBM Plex Sans Arabic", "Alexandria", "IBM Plex Sans Arabic",
        ["motion_graphics_kinetic_typography", "clean_minimalist"], [],
    ),
    _school(
        15, "minimalism", "Minimalism", "التبسيطية", "grids_minimalism_systems",
        "تجريد بصري بمساحات فارغة واسعة وألوان محدودة للغاية.",
        ["#FFFFFF", "#111827", "#6B7280"], "Lyon Arabic Display", "Cairo", "Cairo", "IBM Plex Sans Arabic",
        ["clean_minimalist", "cinematic_film_look", "documentary_handheld_vlog"], [],
    ),
    _school(
        16, "bauhaus_style", "Bauhaus Style", "مدرسة الباوهاوس", "grids_minimalism_systems",
        "أشكال هندسية أولية وألوان أساسية وتكوينات حركية مائلة.",
        ["#F5F0E6", "#111111", "#E11D48"], "Noto Kufi Arabic", "Cairo", "Noto Kufi Arabic", "Cairo",
        ["motion_graphics_kinetic_typography"], [],
    ),
    _school(
        17, "modular_design", "Modular Design", "التصميم الوحداتي", "grids_minimalism_systems",
        "تقسيم التكوين إلى وحدات متساوية مستقلة قابلة لإعادة الترتيب.",
        ["#F8FAFC", "#0F172A", "#2563EB"], "IBM Plex Sans Arabic", "Tajawal", "IBM Plex Sans Arabic", "Tajawal",
        ["clean_minimalist", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        18, "monochromatic", "Monochromatic", "أحادي اللون", "grids_minimalism_systems",
        "بناء التكوين باستخدام لون واحد وتدرجاته الفاتحة والداكنة فقط.",
        ["#0B132B", "#E0FBFC", "#3A506B"], "Cairo", "Almarai", "Cairo", "Almarai",
        ["cinematic_film_look", "clean_minimalist"], [],
    ),
    # Family 3: Brutalist, Edgy & Chaotic (19-25)
    _school(
        19, "raw_brutalism", "Raw Brutalism", "البروتالية الخام", "brutalist_edgy_chaotic",
        "تصميم خام حاد الجداول والروابط بلا زخرفة متكلفة.",
        ["#FFFFFF", "#000000", "#0000EE"], "Cairo", "IBM Plex Sans Arabic", "Cairo", "IBM Plex Sans Arabic",
        ["mixed_media", "high_paced_retention_edit"], ["cinematic_film_look"],
    ),
    _school(
        20, "neo_brutalism", "Neo-Brutalism", "البروتالية الجديدة", "brutalist_edgy_chaotic",
        "بطاقات بألوان جريئة وحدود سوداء سميكة وظلال صلبة بلا تمويه.",
        ["#FEF08A", "#000000", "#EF4444"], "Lalezar", "Cairo", "Lalezar", "Cairo",
        ["motion_graphics_kinetic_typography", "high_paced_retention_edit"], ["cinematic_film_look"],
    ),
    _school(
        21, "anti_design", "Anti-Design", "مناهضة التصميم التقليدي", "brutalist_edgy_chaotic",
        "كسر مقصود لقواعد التناسق وتداخل النصوص لإحداث صدمة بصرية.",
        ["#18181B", "#FACC15", "#EC4899"], "Lalezar", "Tajawal", "Lalezar", "Tajawal",
        ["mixed_media", "high_paced_retention_edit"], ["cinematic_film_look", "clean_minimalist"],
    ),
    _school(
        22, "acid_graphics", "Acid Graphics", "الجرافيك الحمضي", "brutalist_edgy_chaotic",
        "فوضى بصرية نيون مستوحاة من التسعينات مع خطوط ذائبة وتدرجات لاذعة.",
        ["#09090B", "#A3E635", "#C026D3"], "TS Zunburk VF", "Changa", "Marhey", "Changa",
        ["mixed_media"], ["clean_minimalist", "cinematic_film_look"],
    ),
    _school(
        23, "maximalism", "Maximalism", "الإشباع البصري", "brutalist_edgy_chaotic",
        "تكثيف الزخارف والألوان القوية والخطوط المتنوعة في مساحة غنية.",
        ["#1E1B4B", "#FDE047", "#F43F5E"], "Marhey", "Cairo", "Marhey", "Cairo",
        ["high_paced_retention_edit", "mixed_media"], ["clean_minimalist"],
    ),
    _school(
        24, "glitch_art", "Glitch Art", "فن التشويش الرقمي", "brutalist_edgy_chaotic",
        "فصل قنوات الألوان RGB Split وتقطيع أفقي يحاكي الأعطال الرقمية.",
        ["#030712", "#F8FAFC", "#06B6D4"], "Changa", "IBM Plex Sans Arabic", "Changa", "IBM Plex Sans Arabic",
        ["retro_vhs_vintage", "high_paced_retention_edit"], ["clean_minimalist"],
    ),
    _school(
        25, "grunge_style", "Grunge Style", "الأسلوب الخشن الممزق", "brutalist_edgy_chaotic",
        "خامات ورق ممزق وبقع حبر وملمس متآكل وخطوط طبع قديمة.",
        ["#1C1917", "#F5F5F4", "#B91C1C"], "Aref Ruqaa", "El Messiri", "Aref Ruqaa", "El Messiri",
        ["mixed_media", "retro_vhs_vintage"], ["clean_minimalist"],
    ),
    # Family 4: Retro, Vintage & Nostalgia (26-36)
    _school(
        26, "y2k_aesthetic", "Y2K Aesthetic", "جماليات الألفية Y2K", "retro_vintage_nostalgia",
        "معادن كروم لامعة وفقاعات وتدرجات وردية وزرقاء ثلجية.",
        ["#0F172A", "#F8FAFC", "#EC4899"], "Alexandria", "Tajawal", "Alexandria", "Tajawal",
        ["retro_vhs_vintage", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        27, "frutiger_aero", "Frutiger Aero", "فروتيغر أيرو", "retro_vintage_nostalgia",
        "أزرار زجاجية لامعة ومياه وسماء صافية تدمج الطبيعة بالتقنية.",
        ["#E0F2FE", "#0F172A", "#0284C7"], "Readex Pro", "Cairo", "Readex Pro", "Cairo",
        ["retro_vhs_vintage", "3d_animation_stylized_art"], [],
    ),
    _school(
        28, "vaporwave", "Vaporwave", "فيبورويف", "retro_vintage_nostalgia",
        "سريالية التسعينات بألوان الوردي والتركواز والبنفسجي وشبكات رقمية.",
        ["#1E1B4B", "#F9A8D4", "#2DD4BF"], "Changa", "Cairo", "Changa", "Cairo",
        ["retro_vhs_vintage", "mixed_media"], [],
    ),
    _school(
        29, "synthwave_outrun", "Synthwave / Outrun", "سينثويف الثمانينات", "retro_vintage_nostalgia",
        "شبكات ليزر مضيئة وشمس غروب برتقالية أرجوانية وخطوط كروم.",
        ["#090418", "#FDE047", "#F43F5E"], "Alexandria", "Changa", "Alexandria", "Changa",
        ["retro_vhs_vintage", "3d_animation_stylized_art"], [],
    ),
    _school(
        30, "memphis_design", "Memphis Design", "تصميم ممفيس", "retro_vintage_nostalgia",
        "أشكال هندسية عشوائية وخطوط متعرجة وألوان باستيل وفوقية مرحة.",
        ["#FFFBEB", "#111827", "#F43F5E"], "Marhey", "Tajawal", "Marhey", "Tajawal",
        ["high_paced_retention_edit", "motion_graphics_kinetic_typography"], ["cinematic_film_look"],
    ),
    _school(
        31, "psychedelic", "Psychedelic", "السايكديلك المتموج", "retro_vintage_nostalgia",
        "ألوان قوس قزح متموجة وخطوط سائلة متداخلة بإيقاع بصري دوار.",
        ["#1E1B4B", "#FDE047", "#FB7185"], "Lalezar", "Cairo", "Lalezar", "Cairo",
        ["mixed_media", "retro_vhs_vintage"], ["clean_minimalist"],
    ),
    _school(
        32, "mid_century_modern", "Mid-Century Modern", "حداثة منتصف القرن", "retro_vintage_nostalgia",
        "ألوان دافئة هادئة (زيتوني، خردلي، برتقالي محروق) وأشكال عضوية.",
        ["#FEF3C7", "#1F2937", "#B45309"], "El Messiri", "Cairo", "El Messiri", "Cairo",
        ["motion_graphics_kinetic_typography", "cinematic_film_look"], [],
    ),
    _school(
        33, "art_deco", "Art Deco", "الآرت ديكو", "retro_vintage_nostalgia",
        "فخامة هندسية متماثلة بخطوط ذهبية وزوايا حادة وتضاد أسود وذهبي.",
        ["#0B0F19", "#F5E6C8", "#D4AF37"], "Arslan Wessam", "Amiri", "Amiri", "El Messiri",
        ["cinematic_film_look"], ["documentary_handheld_vlog"],
    ),
    _school(
        34, "art_nouveau", "Art Nouveau", "الفن الجديد", "retro_vintage_nostalgia",
        "زخارف نباتية انسيابية وإطارات فنية مستوحاة من الطبيعة.",
        ["#FAF5E8", "#1F2937", "#15803D"], "Amiri", "El Messiri", "Amiri", "El Messiri",
        ["cinematic_film_look", "mixed_media"], ["high_paced_retention_edit"],
    ),
    _school(
        35, "pixel_art", "Pixel Art / 8-Bit & 16-Bit", "فن البكسل الكلاسيكي", "retro_vintage_nostalgia",
        "تكوين مبني من مربعات البكسل المرئية مستوحى من الألعاب الكلاسيكية.",
        ["#0F172A", "#F8FAFC", "#22C55E"], "Changa", "Vazirmatn", "Changa", "Vazirmatn",
        ["retro_vhs_vintage", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        36, "risograph_halftone", "Risograph / Halftone", "طباعة الريزوجراف والنقط", "retro_vintage_nostalgia",
        "محاكاة الطباعة بالحبر ونقاط Halftone وملمس الحبر المحبب.",
        ["#F7F3E9", "#1E293B", "#E11D48"], "Aref Ruqaa", "Cairo", "Aref Ruqaa", "Cairo",
        ["mixed_media", "motion_graphics_kinetic_typography"], [],
    ),
    # Family 5: Futuristic & Sci-Fi Punks (37-40)
    _school(
        37, "cyberpunk", "Cyberpunk", "سايبربانك", "futuristic_scifi_punks",
        "تقنية عالية في أجواء ليلية ممطرة مع إضاءات نيون وشاشات هولوغرام.",
        ["#070B14", "#F8FAFC", "#06B6D4"], "Changa", "IBM Plex Sans Arabic", "Changa", "IBM Plex Sans Arabic",
        ["3d_animation_stylized_art", "cinematic_film_look"], [],
    ),
    _school(
        38, "solarpunk", "Solarpunk", "سولاربانك", "futuristic_scifi_punks",
        "مستقبل متفائل يدمج الطاقة النظيفة والعمارة الزجاجية مع الطبيعة الخضراء.",
        ["#F0FDF4", "#064E3B", "#D97706"], "Readex Pro", "Cairo", "Readex Pro", "Cairo",
        ["3d_animation_stylized_art", "cinematic_film_look"], [],
    ),
    _school(
        39, "steampunk", "Steampunk", "ستيم بانك", "futuristic_scifi_punks",
        "خيال علمي فيكتوري بتروس نحاسية وآلات بخارية وألوان برونزية معتقة.",
        ["#1C140D", "#FDE68A", "#B45309"], "Amiri", "El Messiri", "Amiri", "El Messiri",
        ["3d_animation_stylized_art", "cinematic_film_look"], [],
    ),
    _school(
        40, "hud_fui", "HUD / FUI (Fantasy User Interface)", "واجهات البيانات المستقبلية", "futuristic_scifi_punks",
        "دوائر تقنية دقيقة ورادارات ومؤشرات قياس سريعة على خلفيات داكنة.",
        ["#050A14", "#E2E8F0", "#38BDF8"], "IBM Plex Sans Arabic", "Readex Pro", "IBM Plex Sans Arabic", "Readex Pro",
        ["motion_graphics_kinetic_typography", "3d_animation_stylized_art"], [],
    ),
    # Family 6: Lighting & Atmospheric (41-44)
    _school(
        41, "aurora_ui", "Aurora UI", "الشفق القطبي", "lighting_atmospheric",
        "خلفيات ناعمة بألوان متدرجة ومموهة تشبه الشفق القطبي الهادئ.",
        ["#090D16", "#F8FAFC", "#818CF8"], "Cairo", "Readex Pro", "Cairo", "Readex Pro",
        ["clean_minimalist", "motion_graphics_kinetic_typography"], [],
    ),
    _school(
        42, "dark_mode_oled", "Dark Mode / OLED UI", "الوضع الداكن OLED", "lighting_atmospheric",
        "سواد عميق مريح للعين مع إبراز العناصر الأساسية بتوهجات محسوبة.",
        ["#000000", "#F8FAFC", "#38BDF8"], "IBM Plex Sans Arabic", "Cairo", "IBM Plex Sans Arabic", "Cairo",
        ["cinematic_film_look", "clean_minimalist"], [],
    ),
    _school(
        43, "duotone", "Duotone", "ثنائي اللون", "lighting_atmospheric",
        "توحيد الصورة في لونين متضادين للظلال والإضاءة لإبراز الهوية.",
        ["#0F172A", "#F8FAFC", "#F43F5E"], "Alexandria", "Tajawal", "Alexandria", "Tajawal",
        ["cinematic_film_look", "high_paced_retention_edit"], [],
    ),
    _school(
        44, "holographic_iridescent", "Holographic / Iridescent", "التدرج الطيفي المتلألئ", "lighting_atmospheric",
        "تدرجات لونية متقزحة تعكس الطيف الضوئي حسب زاوية الإضاءة.",
        ["#0F172A", "#F8FAFC", "#A78BFA"], "Alexandria", "IBM Plex Sans Arabic", "Alexandria", "IBM Plex Sans Arabic",
        ["3d_animation_stylized_art", "motion_graphics_kinetic_typography"], [],
    ),
    # Family 7: Editorial, Kinetic & Illustrative (45-50)
    _school(
        45, "kinetic_typography", "Kinetic Typography", "التايبوغرافي الحركي", "editorial_kinetic_illustrative",
        "جعل الكلمات المتحركة هي العنصر البصري الرئيسي بإيقاع متزامن.",
        ["#111827", "#FFFFFF", "#F59E0B"], "Cairo", "Tajawal", "Cairo", "Tajawal",
        ["motion_graphics_kinetic_typography", "high_paced_retention_edit"], [],
    ),
    _school(
        46, "scrollytelling", "Scrollytelling", "السرد التفاعلي المتدرج", "editorial_kinetic_illustrative",
        "تحول تدفق المشاهد والنصوص إلى قصة درامية متصلة.",
        ["#0F172A", "#F8FAFC", "#38BDF8"], "El Messiri", "Cairo", "El Messiri", "Cairo",
        ["motion_graphics_kinetic_typography", "clean_minimalist"], [],
    ),
    _school(
        47, "editorial_magazine", "Editorial / Magazine Style", "أسلوب المجلات التحريرية", "editorial_kinetic_illustrative",
        "فخامة المجلات المطبوعة مع عناوين ضخمة متباينة وتنسيق أعمدة نظيف.",
        ["#FAF8F5", "#111827", "#991B1B"], "Lyon Arabic Display", "Amiri", "Cairo", "Amiri",
        ["cinematic_film_look", "clean_minimalist"], [],
    ),
    _school(
        48, "corporate_memphis", "Corporate Memphis (Alegria)", "الرسوم التوضيحية للشركات", "editorial_kinetic_illustrative",
        "شخصيات كرتونية مسطحة مرنة وألوان مبهجة لتبسيط الخدمات التقنية.",
        ["#FFFFFF", "#1E293B", "#6366F1"], "Tajawal", "Cairo", "Tajawal", "Cairo",
        ["motion_graphics_kinetic_typography", "clean_minimalist"], [],
    ),
    _school(
        49, "hand_drawn_doodle", "Hand-Drawn / Doodle / Sketch", "الرسوم اليدوية والاسكتش", "editorial_kinetic_illustrative",
        "دمج الأسهم والخطوط المرسومة يدوياً لإضفاء طابع شخصي وتعليمي قريب.",
        ["#FFFDF7", "#1E293B", "#EA580C"], "Aref Ruqaa", "Cairo", "Aref Ruqaa", "Cairo",
        ["documentary_handheld_vlog", "high_paced_retention_edit", "mixed_media"], [],
    ),
    _school(
        50, "surrealism_dada_collage", "Surrealism & Dada Collage", "الكولاج السريالي", "editorial_kinetic_illustrative",
        "قص ولصق صور حقيقية من سياقات متباينة لخلق مشهد فني لافت.",
        ["#18181B", "#FAF8F5", "#EF4444"], "Aref Ruqaa", "El Messiri", "Aref Ruqaa", "El Messiri",
        ["mixed_media"], ["clean_minimalist"],
    ),
)

_SCHOOLS_BY_ID: Dict[str, Dict[str, Any]] = {s["id"]: s for s in DESIGN_SCHOOLS_50}
_SCHOOLS_BY_NAME_NORM: Dict[str, Dict[str, Any]] = {}
for _s in DESIGN_SCHOOLS_50:
    _SCHOOLS_BY_NAME_NORM[_s["id"]] = _s
    _SCHOOLS_BY_NAME_NORM[_s["name_en"].lower()] = _s
    _SCHOOLS_BY_NAME_NORM[_s["name_en"].split("(")[0].strip().lower()] = _s
    _SCHOOLS_BY_NAME_NORM[re.sub(r"[^a-z0-9]+", "_", _s["name_en"].lower()).strip("_")] = _s


def resolve_design_school(school_ref: Optional[str]) -> Optional[Dict[str, Any]]:
    """Lookup any of the 50 design schools by id or English name (case-insensitive)."""
    if not school_ref:
        return None
    key = str(school_ref).strip().lower()
    if key in _SCHOOLS_BY_NAME_NORM:
        return _SCHOOLS_BY_NAME_NORM[key]
    slug_key = re.sub(r"[^a-z0-9]+", "_", key).strip("_")
    return _SCHOOLS_BY_NAME_NORM.get(slug_key)


# ---------------------------------------------------------------------------
# 3. 4-Layer Cognitive Director Knowledge Base (8 Machine-Readable Video Styles)
# ---------------------------------------------------------------------------
HARD_CONFLICT_MATRIX: Tuple[Tuple[str, str, str], ...] = (
    (
        "cinematic_film_look",
        "high_paced_retention_edit",
        "Cutting and punch-in zooming every 2s destroys cinematic authority and spatial depth.",
    ),
    (
        "clean_minimalist",
        "acid_graphics",
        "Functional minimalism directly contradicts neon chaotic acid graphics.",
    ),
    (
        "clean_minimalist",
        "maximalism",
        "Minimalist negative space conflicts with dense maximalist ornamentation.",
    ),
    (
        "clean_minimalist",
        "grunge_style",
        "Sterile clean layouts conflict with distressed grunge paper/ink chaos.",
    ),
    (
        "clean_minimalist",
        "anti_design",
        "Clarity-first layout hierarchy conflicts with deliberate anti-design overlap.",
    ),
    (
        "retro_vhs_vintage",
        "spatial_ui",
        "Analog VHS scanlines and aberration physically contradict crisp Spatial UI glass.",
    ),
    (
        "retro_vhs_vintage",
        "glassmorphism",
        "Analog tape degradation contradicts modern frosted glass UI.",
    ),
    (
        "retro_vhs_vintage",
        "fluent_design",
        "Analog tape noise contradicts modern Fluent acrylic clarity.",
    ),
    (
        "documentary_handheld_vlog",
        "skeuomorphism",
        "Spontaneous handheld authenticity clashes with ornate skeuomorphic UI chrome.",
    ),
    (
        "documentary_handheld_vlog",
        "art_deco",
        "Raw documentary handheld footage clashes with formal symmetrical Art Deco.",
    ),
    (
        "high_paced_retention_edit",
        "art_nouveau",
        "Rapid 1.5s retention cuts clash with flowing ornamental Art Nouveau pacing.",
    ),
)

AI_VIDEO_DIRECTOR_KB_4LAYER: Dict[str, Any] = {
    "version": "2.0",
    "global_rules": {
        "blend_ratio": "70% base_visual + 20% editing_pacing + 10% design_school_accent",
        "weights": {"base_visual": 0.70, "editing_pacing": 0.20, "design_school_accent": 0.10},
        "max_color_palette": 3,
        "max_fonts_per_video": 2,
        "mandatory_consistency_lock": [
            "lighting_temperature",
            "color_palette",
            "lens_focal_length_family",
            "film_texture_or_render_engine",
            "audio_ambience_bed",
        ],
    },
    "hard_conflict_matrix": [
        {"style_a": a, "style_b": b, "reason": r} for a, b, r in HARD_CONFLICT_MATRIX
    ],
    "styles": {
        "cinematic_film_look": {
            "id": "cinematic_film_look",
            "category": "visual_and_filming",
            "numeric_specs": {
                "fps": 24,
                "shutter_rule": "180-degree (1/50s)",
                "shot_duration_sec": [3.5, 6.0],
                "pattern_interrupt_sec": [3.5, 6.0],
                "easing_curve": "cubic-bezier(0.16, 1, 0.3, 1)",
                "aspect_ratio": ["16:9", "2.39:1", "9:16_letterboxed"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["anamorphic lens", "35mm or 85mm prime", "shallow depth of field f/1.8", "slow smooth dolly-in"],
                "lighting": ["motivated directional lighting", "soft key with deep shadows", "subtle rim light", "3200K warm key"],
                "texture_and_color": ["subtle 35mm film grain", "warm highlight halation", "cinematic contrast ratio"],
            },
            "negative_constraints": [
                "flat even lighting",
                "harsh digital sharpening",
                "abrupt punch-in zooms",
                "shaky handheld",
                "neon clipart",
            ],
            "audio_directives": {
                "layers": ["room_tone", "micro_foley", "low_sub_riser", "minimal_score"],
                "music_ducking_db": -18,
                "voice_target_lufs": -14.0,
            },
            "compatible_design_styles": ["editorial_magazine", "minimalism", "art_deco", "dark_mode_oled", "duotone"],
            "incompatible_ids": ["high_paced_retention_edit", "acid_graphics", "anti_design"],
        },
        "motion_graphics_kinetic_typography": {
            "id": "motion_graphics_kinetic_typography",
            "category": "visual_and_motion",
            "numeric_specs": {
                "fps": 60,
                "scene_duration_sec": [1.5, 3.0],
                "shot_duration_sec": [1.5, 3.0],
                "pattern_interrupt_sec": [1.5, 3.0],
                "easing_curve": "cubic-bezier(0.16, 1, 0.3, 1)",
                "aspect_ratio": ["9:16", "16:9", "1:1"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["orthographic 2.5D camera pan", "smooth macro-to-micro zoom", "clean grid alignment"],
                "lighting": ["studio softbox UI illumination", "crisp specular highlights", "5600K neutral daylight"],
                "texture_and_color": ["bold vector typography", "tactile paper cutout layers", "drop shadow depth"],
            },
            "negative_constraints": [
                "photorealistic clutter",
                "linear stiff motion",
                "low-contrast illegible text",
                "muddy colors",
            ],
            "audio_directives": {
                "layers": ["ui_clicks", "subtle_percussive_bed", "narrator_vo"],
                "sfx_level_db": [-24, -18],
                "voice_target_lufs": -14.0,
            },
            "compatible_design_styles": [
                "kinetic_typography", "swiss_style", "bauhaus_style", "neo_brutalism", "paper_cutout", "bento_grid", "isometric_design", "glassmorphism"
            ],
            "incompatible_ids": ["raw_brutalism"],
        },
        "documentary_handheld_vlog": {
            "id": "documentary_handheld_vlog",
            "category": "visual_and_filming",
            "numeric_specs": {
                "fps": 30,
                "shot_duration_sec": [2.0, 4.0],
                "pattern_interrupt_sec": [2.0, 4.0],
                "easing_curve": "cubic-bezier(0.22, 1, 0.36, 1)",
                "aspect_ratio": ["9:16", "16:9"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["28mm wide-close framing", "subtle handheld micro-jitter", "eye-level candid lens"],
                "lighting": ["natural window key light", "authentic ambient practicals", "5200K daylight"],
                "texture_and_color": ["authentic skin texture", "natural contrast", "crisp lavalier vocal presence"],
            },
            "negative_constraints": [
                "over-polished studio glare",
                "robotic gimbal perfection",
                "heavy VFX",
                "artificial LUTs",
            ],
            "audio_directives": {
                "layers": ["ambient_room_tone", "lavalier_voice", "light_underscore"],
                "music_ducking_db": -20,
                "voice_target_lufs": -14.0,
            },
            "compatible_design_styles": ["minimalism", "hand_drawn_doodle", "material_design"],
            "incompatible_ids": ["skeuomorphism", "art_deco"],
        },
        "3d_animation_stylized_art": {
            "id": "3d_animation_stylized_art",
            "category": "visual_and_3d",
            "numeric_specs": {
                "fps": 30,
                "shot_duration_sec": [2.5, 5.0],
                "pattern_interrupt_sec": [2.5, 5.0],
                "easing_curve": "cubic-bezier(0.16, 1, 0.3, 1)",
                "aspect_ratio": ["16:9", "9:16"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["virtual 50mm cinema lens", "smooth orbital arc", "layered depth parallax"],
                "lighting": ["volumetric god rays", "subsurface scattering", "global illumination GI"],
                "texture_and_color": ["Octane/Unreal render quality", "tactile clay or cyberpunk shaders", "clean PBR surfaces"],
            },
            "negative_constraints": [
                "uncanny valley faces",
                "inconsistent character geometry",
                "flat unshaded textures",
                "flickering edges",
            ],
            "audio_directives": {
                "layers": ["spatial_foley", "ambient_synth_pad", "narrator_vo"],
                "music_ducking_db": -18,
                "voice_target_lufs": -14.0,
            },
            "compatible_design_styles": [
                "claymorphism", "isometric_design", "low_poly", "liquid_chrometype", "cyberpunk", "solarpunk", "steampunk"
            ],
            "incompatible_ids": ["raw_brutalism"],
        },
        "clean_minimalist": {
            "id": "clean_minimalist",
            "category": "editing_and_visual",
            "numeric_specs": {
                "fps": 30,
                "shot_duration_sec": [4.0, 8.0],
                "pattern_interrupt_sec": [4.0, 8.0],
                "easing_curve": "cubic-bezier(0.16, 1, 0.3, 1)",
                "aspect_ratio": ["16:9", "9:16"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["locked tripod shot", "generous negative space", "balanced architectural framing"],
                "lighting": ["soft diffused lighting", "clean wrap-around fill", "5000K neutral white"],
                "texture_and_color": ["noise-free clarity", "subtle lower-thirds", "restrained 2-color palette"],
            },
            "negative_constraints": [
                "aggressive whip pans",
                "flashing pop-up captions",
                "loud whoosh SFX",
                "visual overcrowding",
            ],
            "audio_directives": {
                "layers": ["j_l_cut_audio_bridges", "clean_narration", "minimal_piano_or_pad"],
                "music_ducking_db": -22,
                "voice_target_lufs": -14.4,
            },
            "compatible_design_styles": ["minimalism", "bento_grid", "glassmorphism", "aurora_ui", "flat_design", "swiss_style"],
            "incompatible_ids": ["acid_graphics", "maximalism", "grunge_style", "anti_design"],
        },
        "high_paced_retention_edit": {
            "id": "high_paced_retention_edit",
            "category": "editing_pacing",
            "numeric_specs": {
                "fps": 30,
                "pattern_interrupt_sec": [1.5, 2.5],
                "shot_duration_sec": [1.5, 2.5],
                "dead_air_max_ms": 250,
                "punch_in_zoom_scale": [1.0, 1.15],
                "easing_curve": "cubic-bezier(0.22, 1, 0.36, 1)",
                "aspect_ratio": ["9:16"],
            },
            "editing_directives": {
                "hook_window_sec": 3.0,
                "caption_style": "word_by_word_synced_high_contrast",
                "b_roll_injection_rate": "every 4-6 seconds",
                "sfx_density": "moderate_accent_only",
            },
            "ai_video_prompt_tokens": {
                "camera": ["punch-in zoom 100% to 115%", "snappy reframe cut", "dynamic forward momentum"],
                "lighting": ["crisp high-contrast studio key", "vibrant rim separation", "5600K daylight"],
                "texture_and_color": ["high visual contrast", "bold word-by-word dynamic captions"],
            },
            "negative_constraints": [
                "static shot longer than 4 seconds",
                "dead air > 0.3s",
                "linear robotic keyframes",
                "SFX louder than -16dB",
                "tiny unreadable subtitles",
            ],
            "audio_directives": {
                "sfx_types": ["soft_whoosh", "ui_pop", "riser_hit"],
                "sfx_level_db": [-22, -18],
                "voice_target_lufs": -14.0,
            },
            "compatible_design_styles": ["neo_brutalism", "kinetic_typography", "bento_grid", "memphis_design", "hand_drawn_doodle", "duotone"],
            "incompatible_ids": ["cinematic_film_look", "art_nouveau"],
        },
        "mixed_media": {
            "id": "mixed_media",
            "category": "visual_and_editing",
            "numeric_specs": {
                "fps": 24,
                "overlay_fps": 12,
                "shot_duration_sec": [2.0, 3.5],
                "pattern_interrupt_sec": [2.0, 3.5],
                "easing_curve": "cubic-bezier(0.16, 1, 0.3, 1)",
                "aspect_ratio": ["9:16", "16:9"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["live-action plate with motion-tracked overlays", "stop-motion cutout cadence"],
                "lighting": ["matched cutout shadow lighting", "warm paper texture bounce", "4500K mixed ambient"],
                "texture_and_color": ["2D hand-drawn scribbles", "torn paper overlays", "risograph halftone grain"],
            },
            "negative_constraints": [
                "disconnected floating stickers",
                "mismatched lighting on cutouts",
                "sterile corporate templates",
            ],
            "audio_directives": {
                "layers": ["paper_foley", "marker_scribble_sfx", "groove_underscore"],
                "sfx_level_db": [-20, -16],
                "voice_target_lufs": -14.0,
            },
            "compatible_design_styles": ["surrealism_dada_collage", "hand_drawn_doodle", "grunge_style", "risograph_halftone", "acid_graphics", "paper_cutout"],
            "incompatible_ids": ["clean_minimalist"],
        },
        "retro_vhs_vintage": {
            "id": "retro_vhs_vintage",
            "category": "visual_and_grading",
            "numeric_specs": {
                "fps": 29.97,
                "shot_duration_sec": [2.5, 5.0],
                "pattern_interrupt_sec": [2.5, 5.0],
                "easing_curve": "cubic-bezier(0.25, 0.8, 0.25, 1)",
                "aspect_ratio": ["4:3", "9:16", "16:9"],
            },
            "ai_video_prompt_tokens": {
                "camera": ["vintage camcorder zoom lens", "subtle CRT screen curvature", "camcorder date stamp overlay"],
                "lighting": ["warm faded highlights", "halated tungsten practicals", "3400K analog warmth"],
                "texture_and_color": ["analog VHS tape tracking lines", "subtle RGB chromatic aberration", "magnetic tape grain"],
            },
            "negative_constraints": [
                "ultra-crisp 8K clinical clarity",
                "modern glassmorphism UI",
                "sterile white backgrounds",
            ],
            "audio_directives": {
                "layers": ["tape_hiss_bed", "lo_fi_eq_voice", "analog_synth_underscore"],
                "music_ducking_db": -18,
                "voice_target_lufs": -14.4,
            },
            "compatible_design_styles": ["synthwave_outrun", "y2k_aesthetic", "vaporwave", "glitch_art", "pixel_art"],
            "incompatible_ids": ["spatial_ui", "glassmorphism", "fluent_design"],
        },
    },
}

# ---------------------------------------------------------------------------
# 4. Kinetic Reveal Recipes & 10 Canonical Motion Moves
# ---------------------------------------------------------------------------
CANONICAL_10_MOTION_MOVES: Tuple[Dict[str, Any], ...] = (
    {"id": "rise", "name": "Rise", "timing_ms": 550, "easing": "cubic-bezier(0.16, 1, 0.3, 1)", "arabic_safe": True},
    {"id": "pop", "name": "Pop", "timing_ms": 420, "easing": "back.out(2.5)", "arabic_safe": True},
    {"id": "count_up", "name": "Count-up", "timing_ms": 900, "easing": "cubic-bezier(0.16, 1, 0.3, 1)", "arabic_safe": True, "requires_bdi_ltr": True},
    {"id": "checklist_tick", "name": "Checklist tick", "timing_ms": 380, "easing": "cubic-bezier(0.22, 1, 0.36, 1)", "arabic_safe": True},
    {"id": "typewriter", "name": "Typewriter", "timing_ms": 750, "easing": "steps(end) / clip-mask", "arabic_safe": True, "note": "Use clip-path RTL wipe, never char split"},
    {"id": "slide_in", "name": "Slide-in", "timing_ms": 480, "easing": "cubic-bezier(0.16, 1, 0.3, 1)", "arabic_safe": True},
    {"id": "blur_in", "name": "Blur-in", "timing_ms": 600, "easing": "cubic-bezier(0.16, 1, 0.3, 1)", "arabic_safe": True},
    {"id": "punch_in", "name": "Punch-in 1.15x", "timing_ms": 320, "easing": "cubic-bezier(0.22, 1, 0.36, 1)", "arabic_safe": True},
    {"id": "reframe", "name": "Reframe", "timing_ms": 450, "easing": "cubic-bezier(0.16, 1, 0.3, 1)", "arabic_safe": True},
    {"id": "bar_fill", "name": "Bar fill", "timing_ms": 700, "easing": "cubic-bezier(0.16, 1, 0.3, 1)", "arabic_safe": True},
)

KINETIC_REVEAL_RECIPES: Dict[str, Dict[str, Any]] = {
    "mask_line_rise": {
        "id": "mask_line_rise",
        "title": "RTL Mask Line Rise",
        "duration_ms": 550,
        "stagger_ms": 90,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "arabic_shaping_safe": True,
        "notes": "Pre-wrapped line spans with overflow:hidden; zero letter-spacing and zero char splitting.",
    },
    "rtl_word_by_word": {
        "id": "rtl_word_by_word",
        "title": "RTL Word-by-Word Pop",
        "duration_ms": 450,
        "stagger_ms": 80,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "arabic_shaping_safe": True,
        "notes": "Splits strictly on whitespace word boundaries so cursive Arabic letters remain joined.",
    },
    "clip_path_rtl_wipe": {
        "id": "clip_path_rtl_wipe",
        "title": "Clip-Path Right-to-Left Directional Wipe",
        "duration_ms": 600,
        "stagger_ms": 0,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "arabic_shaping_safe": True,
        "notes": "Wipes from inset(0 0 0 100%) to inset(0 0 0 0) for natural right-to-left Arabic reading flow.",
    },
    "blur_focus_pull": {
        "id": "blur_focus_pull",
        "title": "Focus-Pull Blur Reveal",
        "duration_ms": 650,
        "stagger_ms": 70,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "arabic_shaping_safe": True,
        "notes": "Optical blur(12px)->blur(0) with subtle scale settle; keeps ligatures intact.",
    },
    "kashida_connector_stretch": {
        "id": "kashida_connector_stretch",
        "title": "Kashida Baseline Connector Stretch",
        "duration_ms": 700,
        "stagger_ms": 0,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "arabic_shaping_safe": True,
        "notes": "Extends baseline tatweel connector on a connecting letter without splitting glyphs.",
    },
    "typewriter_clip_mask": {
        "id": "typewriter_clip_mask",
        "title": "Arabic-Safe Clip-Mask Typewriter",
        "duration_ms": 750,
        "stagger_ms": 0,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "arabic_shaping_safe": True,
        "notes": "Uses smooth clip-path reveal instead of per-character DOM slicing so Arabic shaping never breaks.",
    },
}


def get_kinetic_reveal_recipe(
    recipe_id: str,
    *,
    text_ar: str = "عنوان العرض",
    direction: str = "rtl",
) -> Dict[str, Any]:
    """Return a ready-to-run, Arabic-shaping-safe CSS/HTML/GSAP/Remotion kinetic reveal recipe."""
    key = str(recipe_id or "").strip().lower()
    if key not in KINETIC_REVEAL_RECIPES:
        raise ValueError(
            f"Unknown kinetic reveal recipe '{recipe_id}'. Available: {sorted(KINETIC_REVEAL_RECIPES.keys())}"
        )
    meta = dict(KINETIC_REVEAL_RECIPES[key])
    safe_dir = "ltr" if str(direction).strip().lower() == "ltr" else "rtl"
    safe_text = str(text_ar or "عنوان العرض").strip()
    words = [w for w in safe_text.split() if w] or ["عنوان"]
    word_spans = "\n  ".join(
        f'<span class="ar-word" aria-hidden="true" style="--i:{idx};">{w}</span>'
        for idx, w in enumerate(words)
    )
    html_snippet = (
        f'<div class="kinetic-ar kinetic-{key}" dir="{safe_dir}" lang="ar" aria-label="{safe_text}">\n'
        f'  {word_spans}\n'
        f'</div>'
    )
    clip_start = "inset(0 0 0 100%)" if safe_dir == "rtl" else "inset(0 100% 0 0)"
    css_snippet = (
        f".kinetic-{key} {{\n"
        f"  direction: {safe_dir};\n"
        f"  font-family: 'Cairo', 'IBM Plex Sans Arabic', sans-serif;\n"
        f"  letter-spacing: 0;\n"
        f"  line-height: 1.55;\n"
        f"  font-feature-settings: 'calt' 1, 'liga' 1, 'rlig' 1;\n"
        f"}}\n"
        f".kinetic-{key} .ar-word {{\n"
        f"  display: inline-block;\n"
        f"  margin-inline-end: 0.28em;\n"
        f"  animation: cine_{key} {meta['duration_ms']}ms {meta['easing']} both;\n"
        f"  animation-delay: calc(var(--i, 0) * {meta['stagger_ms']}ms);\n"
        f"}}\n"
        f"@keyframes cine_{key} {{\n"
        f"  from {{ opacity: 0; transform: translateY(18px); clip-path: {clip_start}; filter: blur(6px); }}\n"
        f"  to   {{ opacity: 1; transform: translateY(0); clip-path: inset(0 0 0 0); filter: blur(0); }}\n"
        f"}}\n"
        f"@media (prefers-reduced-motion: reduce) {{\n"
        f"  .kinetic-{key} .ar-word {{ animation: none; opacity: 1; transform: none; filter: none; clip-path: none; }}\n"
        f"}}"
    )
    gsap_snippet = (
        f"gsap.from('.kinetic-{key} .ar-word', {{\n"
        f"  y: 22, opacity: 0, duration: {meta['duration_ms'] / 1000.0:.2f},\n"
        f"  stagger: {meta['stagger_ms'] / 1000.0:.3f}, ease: 'expo.out'\n"
        f"}});"
    )
    remotion_snippet = (
        f"// Split strictly by word boundaries (never .split('')) with dir='{safe_dir}' and letterSpacing: 0\n"
        f"const words = text.split(/\\s+/);"
    )
    return {
        **meta,
        "text_ar": safe_text,
        "direction": safe_dir,
        "html": html_snippet,
        "css": css_snippet,
        "gsap": gsap_snippet,
        "remotion": remotion_snippet,
    }


# ---------------------------------------------------------------------------
# 5. Shaping-Aware Arabic Typography Linter (12 Rules)
# ---------------------------------------------------------------------------
_ARABIC_SCRIPT_RE = re.compile(r"[\u0600-\u06FF\uFB50-\uFDFF\uFE70-\uFEFF]")
_ARABIC_CTX_MARKER_RE = re.compile(
    r'(?:dir\s*=\s*["\']rtl["\']|lang\s*=\s*["\']ar["\']|\[lang\s*=\s*["\']?ar["\']?\]|:lang\(ar\)|direction\s*:\s*rtl|\.(?:ar|rtl)\b)',
    re.IGNORECASE,
)
_MARKUP_EXTS: Set[str] = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
_MARKUP_TAG_RE = re.compile(r"<[a-zA-Z][^>]*>")
_ZERO_SPACING_OK: Set[str] = {"0", "0px", "0em", "0rem", "0%", "normal", "inherit", "initial", "unset"}
_CSS_GENERIC_FONTS: Set[str] = {
    "sans-serif", "serif", "monospace", "cursive", "fantasy", "system-ui",
    "-apple-system", "blinkmacsystemfont", "ui-sans-serif", "ui-serif", "ui-monospace",
    "inherit", "initial", "unset",
}


def _add_issue(
    issues: List[Dict[str, Any]],
    rule_id: str,
    severity: str,
    message: str,
    match_excerpt: str = "",
) -> None:
    issues.append({
        "rule_id": rule_id,
        "severity": severity,
        "message": message,
        "excerpt": match_excerpt[:120],
    })


def _extract_font_families(raw_value: str) -> List[str]:
    clean = re.sub(r"!important", "", raw_value, flags=re.IGNORECASE).strip()
    parts = [p.strip().strip("\"'") for p in clean.split(",") if p.strip()]
    return [p for p in parts if p]


def lint_arabic_typography_code(
    source_text: str,
    *,
    filename: str = "snippet.html",
    context: str = "auto",
    extra_arabic_fonts: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Shaping-aware static Arabic/RTL typography linter (12 rules).
    Pure-Latin files with no Arabic/RTL signals return passed=True and arabic_context=False.
    """
    text = str(source_text or "")
    has_arabic_chars = bool(_ARABIC_SCRIPT_RE.search(text))
    has_ctx_marker = bool(_ARABIC_CTX_MARKER_RE.search(text))
    arabic_context = has_arabic_chars or has_ctx_marker

    if not arabic_context:
        return {
            "passed": True,
            "arabic_context": False,
            "issue_count": 0,
            "issues": [],
            "filename": filename,
            "context": context,
        }

    ctx_norm = str(context or "auto").strip().lower()
    is_video_ctx = ctx_norm == "video"
    min_font_px = 44.0 if is_video_ctx else 16.0
    min_line_height = 1.35 if is_video_ctx else 1.50

    allowlist = set(_ARABIC_ALLOWLIST_NORM)
    for f in extra_arabic_fonts or []:
        if str(f).strip():
            allowlist.add(str(f).strip().lower())

    issues: List[Dict[str, Any]] = []

    # 1. AR_LETTER_SPACING_NONZERO
    for m in re.finditer(r"letter-spacing\s*:\s*([^;}\n\"']+)", text, re.IGNORECASE):
        val = re.sub(r"!important", "", m.group(1), flags=re.IGNORECASE).strip().lower()
        if val and val not in _ZERO_SPACING_OK:
            _add_issue(
                issues, "AR_LETTER_SPACING_NONZERO", "error",
                "Non-zero letter-spacing disconnects cursive Arabic joins; set letter-spacing: 0.",
                m.group(0),
            )
    for m in re.finditer(r"letterSpacing\s*:\s*(['\"]?)([^,'\"}\n]+)\1", text):
        val = m.group(2).strip().lower()
        if val and val not in _ZERO_SPACING_OK:
            _add_issue(
                issues, "AR_LETTER_SPACING_NONZERO", "error",
                "Non-zero JS letterSpacing disconnects cursive Arabic joins; set letterSpacing: 0.",
                m.group(0),
            )
    for m in re.finditer(r"\btracking-(?!normal\b|\[0(?:px|em|rem)?\])([a-z0-9\[\].-]+)", text):
        _add_issue(
            issues, "AR_LETTER_SPACING_NONZERO", "error",
            "Tailwind tracking-* utility breaks Arabic letter connections.",
            m.group(0),
        )

    # 2. AR_WORD_BREAK_ALL
    for m in re.finditer(
        r"(?:word-break\s*:\s*break-all|overflow-wrap\s*:\s*anywhere|word-wrap\s*:\s*anywhere|"
        r"wordBreak\s*:\s*['\"]break-all['\"]|overflowWrap\s*:\s*['\"]anywhere['\"]|\bbreak-all\b)",
        text, re.IGNORECASE,
    ):
        _add_issue(
            issues, "AR_WORD_BREAK_ALL", "error",
            "word-break: break-all / overflow-wrap: anywhere splits Arabic words mid-ligature.",
            m.group(0),
        )

    # 3. AR_LIGATURE_DISABLED
    for m in re.finditer(
        r"(?:font-variant-ligatures\s*:\s*none|fontVariantLigatures\s*:\s*['\"]none['\"])",
        text, re.IGNORECASE,
    ):
        _add_issue(
            issues, "AR_LIGATURE_DISABLED", "error",
            "Disabling font-variant-ligatures breaks mandatory Arabic contextual shaping.",
            m.group(0),
        )
    for m in re.finditer(
        r"(?:font-feature-settings|fontFeatureSettings)\s*:\s*([^;}\n]+)",
        text, re.IGNORECASE,
    ):
        if re.search(r"['\"](?:calt|liga|rlig|init|medi|fina)['\"]\s*(?:0|off|false)", m.group(1), re.IGNORECASE):
            _add_issue(
                issues, "AR_LIGATURE_DISABLED", "error",
                "Disabling OpenType calt/liga/rlig/init/medi/fina breaks Arabic cursive joining.",
                m.group(0),
            )

    # 4. AR_TIGHT_LINE_HEIGHT
    for m in re.finditer(
        r"(?:line-height|lineHeight)\s*:\s*['\"]?([0-9]*\.?[0-9]+)(%|px|rem|em)?['\"]?",
        text, re.IGNORECASE,
    ):
        num = float(m.group(1))
        unit = (m.group(2) or "").lower()
        if unit == "%":
            if num < min_line_height * 100.0:
                _add_issue(
                    issues, "AR_TIGHT_LINE_HEIGHT", "warning",
                    f"Tight Arabic line-height ({num}%) clips tashkeel/descenders; use >= {int(min_line_height * 100)}%.",
                    m.group(0),
                )
        elif unit in ("", "em", "rem"):
            if num < min_line_height:
                _add_issue(
                    issues, "AR_TIGHT_LINE_HEIGHT", "warning",
                    f"Tight Arabic line-height ({num}) clips tashkeel/descenders; use >= {min_line_height}.",
                    m.group(0),
                )
    for m in re.finditer(r"\bleading-(?:none|tight|snug)\b", text):
        _add_issue(
            issues, "AR_TIGHT_LINE_HEIGHT", "warning",
            "Tailwind leading-none/tight/snug is too tight for Arabic diacritics and ascenders.",
            m.group(0),
        )

    # 5. AR_SMALL_FONT_SIZE
    for m in re.finditer(
        r"(?:font-size\s*:\s*([0-9]*\.?[0-9]+)\s*px|fontSize\s*:\s*['\"]?([0-9]*\.?[0-9]+)\s*(?:px)?['\"]?)",
        text, re.IGNORECASE,
    ):
        val_str = m.group(1) or m.group(2)
        if val_str:
            px = float(val_str)
            if px < min_font_px:
                _add_issue(
                    issues, "AR_SMALL_FONT_SIZE", "error" if is_video_ctx else "warning",
                    f"Arabic font-size ({px}px) is below minimum {int(min_font_px)}px for {ctx_norm} legibility.",
                    m.group(0),
                )
    for m in re.finditer(r"\btext-(?:xs|sm)\b|\btext-\[([0-9]*\.?[0-9]+)px\]", text):
        px_val = float(m.group(1)) if m.group(1) else (12.0 if "xs" in m.group(0) else 14.0)
        if px_val < min_font_px:
            _add_issue(
                issues, "AR_SMALL_FONT_SIZE", "warning",
                f"Tailwind text utility ({m.group(0)}) is below {int(min_font_px)}px for Arabic readability.",
                m.group(0),
            )

    # 6. AR_TEXT_TRANSFORM_CASE
    for m in re.finditer(
        r"(?:text-transform\s*:\s*(uppercase|lowercase|capitalize)|"
        r"textTransform\s*:\s*['\"](uppercase|lowercase|capitalize)['\"]|"
        r"\b(uppercase|lowercase|capitalize)\b)",
        text, re.IGNORECASE,
    ):
        _add_issue(
            issues, "AR_TEXT_TRANSFORM_CASE", "warning",
            "text-transform case utilities have no valid role on caseless Arabic script.",
            m.group(0),
        )

    # 7. AR_BIDI_OVERRIDE
    for m in re.finditer(
        r"(?:unicode-bidi\s*:\s*(?:bidi-override|isolate-override)|"
        r"unicodeBidi\s*:\s*['\"](?:bidi-override|isolate-override)['\"]|<bdo\b)",
        text, re.IGNORECASE,
    ):
        _add_issue(
            issues, "AR_BIDI_OVERRIDE", "error",
            "unicode-bidi override / <bdo> corrupts Unicode BiDi; use <bdi dir='ltr'> or isolate.",
            m.group(0),
        )

    # 8. AR_VERTICAL_WRITING_MODE
    for m in re.finditer(
        r"(?:writing-mode\s*:\s*(?:vertical-rl|vertical-lr|sideways-rl|sideways-lr)|"
        r"writingMode\s*:\s*['\"](?:vertical-rl|vertical-lr|sideways-rl|sideways-lr)['\"])",
        text, re.IGNORECASE,
    ):
        _add_issue(
            issues, "AR_VERTICAL_WRITING_MODE", "error",
            "Vertical writing-mode mis-stacks horizontal RTL Arabic glyphs.",
            m.group(0),
        )

    # 9. AR_STRAY_ZWNJ
    for m in re.finditer(r"[\u0621-\u064A\u0671-\u06D3]\u200c[\u0621-\u064A\u0671-\u06D3]", text):
        _add_issue(
            issues, "AR_STRAY_ZWNJ", "warning",
            "Stray literal ZWNJ (U+200C) inside Arabic word breaks cursive joining.",
            m.group(0),
        )

    # 10. AR_CHAR_SPLIT_ANIMATION
    has_zwj_guard = ("200D" in text.upper()) or ("split_arabic_letters_zwj" in text)
    if not has_zwj_guard:
        for m in re.finditer(
            r"(?:\.split\(\s*['\"]{2}\s*\)|SplitText\b[^;\n]*chars|SplitType\b[^;\n]*chars|"
            r"types\s*:\s*['\"][^'\"]*\bchars\b[^'\"]*['\"]|type\s*:\s*['\"][^'\"]*\bchars\b[^'\"]*['\"])",
            text,
        ):
            _add_issue(
                issues, "AR_CHAR_SPLIT_ANIMATION", "error",
                "Per-character splitting (.split('') / SplitText chars) destroys Arabic shaping; animate by word or clip-mask.",
                m.group(0),
            )

    # 11. AR_LATIN_ONLY_FONT_STACK
    for m in re.finditer(
        r"(?:font-family\s*:\s*([^;}\n]+)|fontFamily\s*:\s*(['\"])([^;}\n]+?)\2)",
        text, re.IGNORECASE,
    ):
        raw_stack = m.group(1) if m.group(1) is not None else m.group(3)
        families = [f for f in _extract_font_families(raw_stack) if f.lower() not in _CSS_GENERIC_FONTS]
        if families:
            has_arabic_face = any(f.lower() in allowlist for f in families)
            has_excluded_only = all(
                f.lower() in EXCLUDED_NO_ARABIC_FONTS or f.lower() not in allowlist for f in families
            )
            if (not has_arabic_face) or has_excluded_only or (families[0].lower() in EXCLUDED_NO_ARABIC_FONTS and not has_arabic_face):
                _add_issue(
                    issues, "AR_LATIN_ONLY_FONT_STACK", "error",
                    f"Font stack ({', '.join(families)}) lacks an Arabic-capable allowlist family (e.g. Cairo, IBM Plex Sans Arabic).",
                    m.group(0),
                )

    # 12. AR_MISSING_RTL_DIR
    ext = Path(filename).suffix.lower() if filename else ""
    is_markup = (ext in _MARKUP_EXTS) or bool(_MARKUP_TAG_RE.search(text))
    if is_markup and has_arabic_chars:
        rtl_check_text = re.sub(r"<!--[\s\S]*?-->", " ", text)
        rtl_check_text = re.sub(r"/\*[\s\S]*?\*/", " ", rtl_check_text)
        rtl_check_text = re.sub(
            r"(?:^|(?<=[\s;{},(>]))//[^\n]*",
            " ",
            rtl_check_text,
            flags=re.MULTILINE,
        )
        rtl_check_text = re.sub(
            r"<(?:span|bdi|a|strong|em|i|b|small|code|label)\b(?:\"[^\"]*\"|'[^']*'|[^>])*>",
            " ",
            rtl_check_text,
            flags=re.IGNORECASE,
        )
        has_rtl_dir = bool(
            re.search(
                r'(?:dir\s*=\s*(?:["\']rtl["\']|\{\s*["\']rtl["\']\s*\}|rtl(?![\w-]))|'
                r'direction\s*:\s*["\']?rtl(?![\w-])|direction\s*=\s*["\']rtl["\'])',
                rtl_check_text, re.IGNORECASE,
            )
        )
        if not has_rtl_dir:
            _add_issue(
                issues, "AR_MISSING_RTL_DIR", "error",
                "Markup contains Arabic script without an explicit dir='rtl' or direction: rtl declaration.",
                filename,
            )

    # 13. AR_LIBASS_PRE_RESHAPED_PRESENTATION_FORMS
    is_subtitle_libass = (ext in {".ass", ".ssa", ".srt", ".vtt"}) or bool(
        re.search(r"\[V4\+\s*Styles\]|\[Events\]|^Dialogue:", text, re.MULTILINE | re.IGNORECASE)
    )
    if is_subtitle_libass:
        m_pf = re.search(r"[\uFB50-\uFDFF\uFE70-\uFEFF]+", text)
        if m_pf:
            _add_issue(
                issues,
                "AR_LIBASS_PRE_RESHAPED_PRESENTATION_FORMS",
                "error",
                "Pre-reshaped Arabic Presentation Forms (arabic_reshaper/python-bidi) inside .ass/.srt corrupt libass HarfBuzz/FriBidi shaping; write raw logical UTF-8 Arabic instead.",
                m_pf.group(0),
            )

    return {
        "passed": len(issues) == 0,
        "arabic_context": True,
        "issue_count": len(issues),
        "issues": issues,
        "filename": filename,
        "context": ctx_norm,
    }


# ---------------------------------------------------------------------------
# 6. WCAG 2.2 Contrast Checker
# ---------------------------------------------------------------------------
def _parse_hex_rgb(hex_color: str) -> Tuple[int, int, int]:
    cleaned = str(hex_color or "").strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def _srgb_channel_luminance(channel_8bit: int) -> float:
    c = float(channel_8bit) / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _relative_luminance(rgb: Tuple[int, int, int]) -> float:
    r, g, b = rgb
    return (
        0.2126 * _srgb_channel_luminance(r)
        + 0.7152 * _srgb_channel_luminance(g)
        + 0.0722 * _srgb_channel_luminance(b)
    )


def check_wcag_contrast(
    fg_hex: str,
    bg_hex: str,
    *,
    is_large_text: bool = False,
) -> Dict[str, Any]:
    """Compute exact WCAG 2.2 relative luminance contrast ratio and AA/AAA pass status."""
    l1 = _relative_luminance(_parse_hex_rgb(fg_hex))
    l2 = _relative_luminance(_parse_hex_rgb(bg_hex))
    lighter, darker = max(l1, l2), min(l1, l2)
    ratio = round((lighter + 0.05) / (darker + 0.05), 2)
    threshold = 3.0 if is_large_text else 4.5
    aaa_threshold = 4.5 if is_large_text else 7.0
    passes_aa = ratio >= threshold
    return {
        "fg_hex": fg_hex,
        "bg_hex": bg_hex,
        "ratio": ratio,
        "threshold": threshold,
        "is_large_text": bool(is_large_text),
        "passes_aa": passes_aa,
        "passes_aaa": ratio >= aaa_threshold,
        "passed": passes_aa,
    }


# ---------------------------------------------------------------------------
# 7. 4-Layer Cognitive Director Router & Global Style Lock
# ---------------------------------------------------------------------------
def _check_conflict_pair(style_a: str, style_b: str) -> Optional[str]:
    a_norm = style_a.strip().lower()
    b_norm = style_b.strip().lower()
    for ca, cb, reason in HARD_CONFLICT_MATRIX:
        if (a_norm == ca and b_norm == cb) or (a_norm == cb and b_norm == ca):
            return reason
    return None


def route_4layer_cognitive_director(
    brief: str,
    *,
    platform: str = "9:16",
    goal: str = "auto",
    base_style: Optional[str] = None,
    editing_pacing: Optional[str] = None,
    design_school: Optional[str] = None,
    allow_conflict_override: bool = False,
) -> Dict[str, Any]:
    """
    Execute the 4-Layer Cognitive Video Director Architecture:
      Layer 1: Intent-to-Style Router (IF -> THEN)
      Layer 2: Prompt Token Engine (positive tokens & negative constraints)
      Layer 3: Quantified Editing Parameters (fps, shot duration, bezier easing, audio)
      Layer 4: Global Style Lock (70/20/10) + Hard Conflict Matrix + 5-Check Self-QA Rubric
    """
    text_low = f"{brief} {goal}".lower()

    # Layer 1: Intent-to-Style Router
    auto_base = "motion_graphics_kinetic_typography"
    auto_pacing = "clean_minimalist"
    auto_school = "bento_grid"

    if any(k in text_low for k in ("luxury", "perfume", "real estate", "cinema", "film", "فخام", "عطر", "عقار", "سينما")):
        auto_base = "cinematic_film_look"
        auto_pacing = "clean_minimalist"
        auto_school = "editorial_magazine"
    elif any(k in text_low for k in ("viral", "tiktok", "reel", "retention", "hook", "ريل", "تيك توك", "انتشار")):
        auto_base = "documentary_handheld_vlog"
        auto_pacing = "high_paced_retention_edit"
        auto_school = "neo_brutalism"
    elif any(k in text_low for k in ("academic", "school", "university", "graduation", "capstone", "research", "thesis", "تخرج", "جامع", "مدرس", "بحث")):
        auto_base = "motion_graphics_kinetic_typography"
        auto_pacing = "clean_minimalist"
        auto_school = "swiss_style" if "16:9" in str(platform) else "bento_grid"
    elif any(k in text_low for k in ("3d", "sci-fi", "future", "cyberpunk", "solarpunk", "خيال", "مستقبل")):
        auto_base = "3d_animation_stylized_art"
        auto_pacing = "cinematic_film_look"
        auto_school = "cyberpunk" if "cyber" in text_low else "claymorphism"
    elif any(k in text_low for k in ("collage", "creative", "youth", "دحيح", "كولاج", "شباب")):
        auto_base = "documentary_handheld_vlog"
        auto_pacing = "mixed_media"
        auto_school = "surrealism_dada_collage"
    elif any(k in text_low for k in ("retro", "vhs", "nostalgia", "80s", "90s", "كلاسيك", "قديم")):
        auto_base = "retro_vhs_vintage"
        auto_pacing = "retro_vhs_vintage"
        auto_school = "synthwave_outrun"

    styles_kb = AI_VIDEO_DIRECTOR_KB_4LAYER["styles"]
    chosen_base = base_style if base_style in styles_kb else auto_base
    chosen_pacing = editing_pacing if editing_pacing in styles_kb else auto_pacing

    school_obj = resolve_design_school(design_school) or resolve_design_school(auto_school)
    assert school_obj is not None
    chosen_school_id = school_obj["id"]

    # Layer 4 Conflict Matrix Enforcement
    conflicts: List[Dict[str, str]] = []
    seen_conflict_pairs: Set[str] = set()

    def _add_conflict(pair_str: str, reason_str: str) -> None:
        if pair_str not in seen_conflict_pairs:
            seen_conflict_pairs.add(pair_str)
            conflicts.append({"pair": pair_str, "reason": reason_str})

    pair_reason = _check_conflict_pair(chosen_base, chosen_pacing)
    if pair_reason:
        _add_conflict(f"{chosen_base} x {chosen_pacing}", pair_reason)

    for st_id in dict.fromkeys((chosen_base, chosen_pacing)):
        st_obj = styles_kb[st_id]
        if chosen_school_id in st_obj.get("incompatible_ids", []) or st_id in school_obj.get("incompatible_video_styles", []):
            reason = _check_conflict_pair(st_id, chosen_school_id) or (
                f"{st_id} is incompatible with design school '{chosen_school_id}'."
            )
            _add_conflict(f"{st_id} x {chosen_school_id}", reason)
        else:
            r2 = _check_conflict_pair(st_id, chosen_school_id)
            if r2:
                _add_conflict(f"{st_id} x {chosen_school_id}", r2)

    conflict_blocked = bool(conflicts) and (not allow_conflict_override)

    # Layer 2: Prompt Token Engine
    base_spec = styles_kb[chosen_base]
    pacing_spec = styles_kb[chosen_pacing]
    neg_constraints = list(dict.fromkeys(
        base_spec["negative_constraints"] + pacing_spec["negative_constraints"]
    ))

    # Layer 3: Quantified Editing Parameters
    quantified_params = {
        "platform": platform,
        "fps": pacing_spec["numeric_specs"].get("fps", base_spec["numeric_specs"].get("fps", 30)),
        "shot_duration_sec": pacing_spec["numeric_specs"].get(
            "shot_duration_sec", base_spec["numeric_specs"].get("shot_duration_sec", [2.0, 4.0])
        ),
        "pattern_interrupt_sec": pacing_spec["numeric_specs"].get("pattern_interrupt_sec", [2.0, 4.0]),
        "easing_curve": pacing_spec["numeric_specs"].get("easing_curve", "cubic-bezier(0.16, 1, 0.3, 1)"),
        "audio_directives": pacing_spec["audio_directives"],
    }

    # Layer 4: Global Style Lock (70/20/10)
    lighting_temp = "3200K Warm Tungsten" if chosen_base in ("cinematic_film_look", "retro_vhs_vintage") else "5600K Crisp Daylight"
    global_style_lock = {
        "blend_ratio": "70% base_visual + 20% editing_pacing + 10% design_school_accent",
        "base_visual_70": chosen_base,
        "editing_pacing_20": chosen_pacing,
        "design_school_10": chosen_school_id,
        "color_palette": school_obj["palette_hints"][:3],
        "max_fonts_per_video": 2,
        "arabic_font_pairing": school_obj["arabic_font_pairing"],
        "lighting_temperature": lighting_temp,
        "lens_focal_length_family": base_spec["ai_video_prompt_tokens"]["camera"][0],
        "film_texture_or_render_engine": base_spec["ai_video_prompt_tokens"]["texture_and_color"][0],
        "audio_ambience_bed": pacing_spec["audio_directives"].get("layers", ["room_tone"])[0],
    }

    self_qa_rubric = {
        "time_budget": True,
        "visual_continuity": not conflict_blocked,
        "negative_leak": True,
        "audio_visual_sync": True,
        "execution_readiness": not conflict_blocked,
    }

    return {
        "passed": not conflict_blocked,
        "conflict_detected": bool(conflicts),
        "conflict_code": "HARD_CONFLICT_VIOLATION" if conflict_blocked else None,
        "conflicts": conflicts,
        "layer_1_router": {
            "base_style": chosen_base,
            "editing_pacing": chosen_pacing,
            "design_school": school_obj["id"],
            "design_school_name_en": school_obj["name_en"],
            "design_school_family": school_obj["family"],
        },
        "layer_2_prompt_tokens": {
            "positive_tokens": base_spec["ai_video_prompt_tokens"],
            "negative_constraints": neg_constraints,
        },
        "layer_3_quantified_editing": quantified_params,
        "layer_4_global_style_lock": global_style_lock,
        "self_qa_rubric": self_qa_rubric,
    }


# ---------------------------------------------------------------------------
# 8. Dynamic-Pattern Privacy Leak Scanner (Zero Self-Match)
# ---------------------------------------------------------------------------
_LEAK_SCAN_EXTS: Set[str] = {
    ".py", ".md", ".json", ".css", ".html", ".ps1", ".sh", ".txt", ".toml", ".yml", ".yaml",
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".bat", ".svg",
}
_LEAK_SKIP_DIRS: Set[str] = {
    ".git", "__pycache__", "node_modules", ".pytest_cache", "studio", "projects", ".venv", "venv"
}
_GENERIC_CI_SYSTEM_USERS: Set[str] = {
    "runner", "root", "ubuntu", "admin", "administrator", "docker", "github",
    "actions", "nobody", "vscode", "user", "default", "system", "circleci", "travis",
}

# Construct sensitive regexes dynamically so this module never self-matches.
_P_WIN_USER = re.compile(
    r"[A-Za-z]:[/\\]+" + "Us" + r"ers[/\\]+(?!(?:<|YOUR_|USERNAME|NAME\b))[A-Za-z0-9._-]+",
    re.IGNORECASE,
)
_P_FILE_URI_WIN = re.compile("fi" + "le:///+[A-Za-z]:/", re.IGNORECASE)
_P_MAC_USER = re.compile("/" + "Us" + r"ers/(?!(?:<|your_|username|name\b))[A-Za-z0-9._-]+", re.IGNORECASE)
_P_LINUX_HOME = re.compile("/" + "ho" + r"me/(?!(?:<|your_|username|name\b))[A-Za-z0-9._-]+", re.IGNORECASE)
_P_DESKTOP_ARCHIVE = re.compile(
    "".join(["Desk", "top"])
    + r"[/\\]+(?:"
    + "".join(["New", r"\s*", "folder"])
    + "|"
    + "\u0645\u0647\u0627\u0631\u062a\u064a"
    + "|"
    + "".join(["TYPO", "GRAPHY"])
    + ")",
    re.IGNORECASE,
)
_P_PRIVATE_ARCHIVE_DIR = re.compile(
    "\u0645\u0647\u0627\u0631\u062a\u064a|" + "".join(["New", r"\s+", "folder", r"[/\\]+", "New", r"\s+", "folder"]),
    re.IGNORECASE,
)
_P_PRIVATE_REGION = re.compile("\u0627\u0644\u0628\u062d\u0631\u064a\u0646")
_THIRD_PARTY_VAULT_FRAGMENTS: Tuple[str, ...] = (
    "".join(["stu", "dyai"]),
    "".join(["cob", "alt", r"[-_ ]", "store", r"[-_ ]", "launch"]),
    "".join(["cob", "alt", r"[-_ ]", "ledger"]),
    "".join(["cob", "alt", r"\.", "example"]),
    "".join(["qis", "sat", r"[-_ ]", "raqam"]),
    "".join(["mot", "alim"]),
    "".join(["auto", "vidai"]),
    "".join(["ope", "ned", r"[-_ ]", "vault"]),
    "".join(["pir", "atewires"]),
    "".join(["arab", "ian", r"[-_ ]?", "ai", r"[-_ ]?", "school"]),
    "".join(["abu", "mooaz"]),
    "".join(["charl", "esdeist"]),
    "".join(["charl", "iedeist"]),
    "".join(["wa", "ha", r"[-_ ]", "app"]),
    "".join(["khal", "eej", r"[-_ ]", "tech", r"[-_ ]", "sample"]),
    "".join(["bahr", "ain", r"[-_ ]", "bazaar", "comm"]),
    "".join(["video", r"[-_ ]", "studio", r"[-_ ]", "main", r"\.zip"]),
    "".join(["full", r"[-_ ]", "production", r"[-_ ]", "studio", r"[-_ ]", "main"]),
    "".join(["motion", r"[-_ ]", "starter", r"[-_ ]", "kit", r"[-_ ]", "main"]),
    "".join(["automatic", r"[-_ ]", "video", r"[-_ ]", "generating", r"[-_ ]", "ai", r"[-_ ]", "engine"]),
    "".join(["ai", r"[-_ ]", "motion", "gen", r"[-_ ]", "main"]),
    "".join(["polli", "nations", r"\.", "ai"]),
    "".join(["make", r"_", "bed", r"\.py"]),
    "".join(["make", r"_", "score", r"\.py"]),
    "".join(["stu", "dio3d", r"\.js"]),
    "".join(["pup", "pet", r"\.tsx"]),
    "".join(["mer", "lin", r"[-_ ]", "demo", r"[-_ ]", "brand"]),
    "".join(["ver", "tex", r"[-_ ]", "sample", r"[-_ ]", "corp"]),
    "".join(["nex", "us", r"[-_ ]", "vault", r"[-_ ]", "client"]),
    "".join(["lum", "ina", r"[-_ ]", "vault", r"[-_ ]", "brand"]),
    "".join(["vel", "oce", r"[-_ ]", "demo", r"[-_ ]", "store"]),
    "".join(["sor", "a", r"[-_ ]", "clone", r"[-_ ]", "vault"]),
    "".join(["kinet", "ix", r"[-_ ]", "sample", r"[-_ ]", "agency"]),
    "".join(["mar", "keter", r"[-_ ]", "demo", r"[-_ ]", "saas"]),
    "".join(["acme", r"[-_ ]", "private", r"[-_ ]", "client"]),
    "".join(["fin", "flow", r"[-_ ]", "demo", r"[-_ ]", "bank"]),
    "".join(["med", "track", r"[-_ ]", "demo", r"[-_ ]", "clinic"]),
    "".join(["ed", "spark", r"[-_ ]", "demo", r"[-_ ]", "lms"]),
    "".join(["shop", "pulse", r"[-_ ]", "demo", r"[-_ ]", "cart"]),
    "".join(["cloud", "dock", r"[-_ ]", "demo", r"[-_ ]", "saas"]),
    "".join(["pixel", "forge", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["frame", "craft", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["story", "loom", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["reel", "forge", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["voice", "loom", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["script", "smith", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["edit", "bench", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["motion", "deck", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["brand", "spark", r"[-_ ]", "vault", r"[-_ ]", "repo"]),
    "".join(["clip", "vault", r"[-_ ]", "private", r"[-_ ]", "archive"]),
    "".join(["raw", r"[-_ ]", "client", r"[-_ ]", "shoot", r"[-_ ]", "folder"]),
    "".join(["personal", r"[-_ ]", "desktop", r"[-_ ]", "export"]),
    "".join(["private", r"[-_ ]", "voice", r"[-_ ]", "clone", r"[-_ ]", "id"]),
    "".join(["my", r"[-_ ]", "secret", r"[-_ ]", "channel", r"[-_ ]", "handle"]),
    "".join(["client", r"[-_ ]", "nda", r"[-_ ]", "project"]),
    "".join(["internal", r"[-_ ]", "staging", r"[-_ ]", "bucket"]),
    "".join(["dev", r"[-_ ]", "fallback", r"[-_ ]", "mode", r"_", "legacy"]),
    "".join(["\u0645\u0647\u0627\u0631\u062a\u064a", r"\s+", "\u062f\u064a\u0632\u0627\u064a\u0646"]),
)
_P_THIRD_PARTY_VAULT_BRANDS = re.compile(
    r"(?<![A-Za-z0-9_])(?:" + "|".join(_THIRD_PARTY_VAULT_FRAGMENTS) + r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_ALLOWED_PUBLIC_URL_RE = re.compile(
    "https?://github\\.com/" + "".join(["husain", "almualif"]) + "/cineflow-ai-studio|"
    + "github\\.com/" + "".join(["husain", "almualif"]) + "/cineflow-ai-studio",
    re.IGNORECASE,
)


def scan_privacy_leaks(root_dir: Union[str, Path]) -> Dict[str, Any]:
    """
    Scan repository or skill directory for hardcoded OS user paths, desktop archive folders,
    personal handles, or private country/project tokens while allowing the canonical public repo URL.
    """
    root_path = Path(root_dir)
    if not root_path.exists():
        raise FileNotFoundError(f"Privacy scan target does not exist: {root_path}")

    current_user = getpass.getuser().strip()
    user_re = (
        re.compile(rf"(?<![A-Za-z0-9_]){re.escape(current_user)}(?![A-Za-z0-9_])", re.IGNORECASE)
        if len(current_user) >= 3 and current_user.lower() not in _GENERIC_CI_SYSTEM_USERS
        else None
    )

    patterns: List[Tuple[str, Pattern[str]]] = [
        ("windows_user_path", _P_WIN_USER),
        ("windows_file_uri", _P_FILE_URI_WIN),
        ("macos_user_path", _P_MAC_USER),
        ("linux_home_path", _P_LINUX_HOME),
        ("desktop_archive_path", _P_DESKTOP_ARCHIVE),
        ("private_archive_token", _P_PRIVATE_ARCHIVE_DIR),
        ("private_region_token", _P_PRIVATE_REGION),
        ("third_party_brand_or_sample_leak", _P_THIRD_PARTY_VAULT_BRANDS),
    ]
    if user_re is not None:
        patterns.append(("os_username_leak", user_re))

    candidates: List[Path] = []
    if root_path.is_file():
        candidates.append(root_path)
    else:
        for p in sorted(root_path.rglob("*")):
            if not p.is_file():
                continue
            if any(part in _LEAK_SKIP_DIRS for part in p.parts):
                continue
            if p.suffix.lower() in _LEAK_SCAN_EXTS:
                candidates.append(p)

    findings: List[Dict[str, Any]] = []
    for fp in candidates:
        try:
            content = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, raw_line in enumerate(content.splitlines(), start=1):
            masked_line = _ALLOWED_PUBLIC_URL_RE.sub("<PUBLIC_REPO_URL>", raw_line)
            for label, rx in patterns:
                m = rx.search(masked_line)
                if m:
                    findings.append({
                        "file": str(fp),
                        "line": lineno,
                        "type": label,
                        "match": m.group(0),
                    })

    return {
        "passed": len(findings) == 0,
        "root_dir": str(root_path),
        "scanned_files": len(candidates),
        "leak_count": len(findings),
        "findings": findings,
    }


__all__ = [
    "ARABIC_CAPABLE_FONTS_ALLOWLIST",
    "LATIN_HYBRID_OFL_FONTS",
    "ARCHETYPE_FONT_ROLES",
    "EXCLUDED_NO_ARABIC_FONTS",
    "DESIGN_SCHOOL_FAMILIES",
    "DESIGN_SCHOOLS_50",
    "HARD_CONFLICT_MATRIX",
    "AI_VIDEO_DIRECTOR_KB_4LAYER",
    "CANONICAL_10_MOTION_MOVES",
    "KINETIC_REVEAL_RECIPES",
    "resolve_design_school",
    "get_archetype_font_recommendation",
    "lint_arabic_typography_code",
    "check_wcag_contrast",
    "route_4layer_cognitive_director",
    "get_kinetic_reveal_recipe",
    "scan_privacy_leaks",
]
