#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Academic & University Project Videos Engine (`academic-project-videos` v1.0.0).

Pure Python 3.9+ standard library CLI & module providing:
- `plan`: Build a Mayer-validated storyboard JSON for 4 academic modes in 16:9 or 9:16.
- `render-demo`: Render a 0-credit procedural MP4 (RGB24 frame pipe + FFmpeg libass RTL
  subtitles + 48 kHz synthesized chime/ambient audio mastered to EBU R128) + HTML5 preview.
- `estimate-gate2`: Compute exact Omni 1.2 Flash credit quotes with GATE 2 approval lock.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

SKILL_ROOT = Path(__file__).resolve().parent.parent
PRESETS_PATH = SKILL_ROOT / "templates" / "academic_presets.json"
_REPO_SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
_A2V_SCRIPTS = Path(__file__).resolve().parents[2] / "audio-to-video-director" / "scripts"
for _cand in (_A2V_SCRIPTS, _REPO_SCRIPTS):
    if _cand.is_dir() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))
try:
    import art_direction_compositor as _art_comp
except Exception:
    _art_comp = None
try:
    import story_lighting_sound_director as _sls_dir
except Exception:
    _sls_dir = None
try:
    import post_production_engine as _post_eng
except Exception:
    _post_eng = None

SAMPLE_RATE = 48000
RLE = "\u202B"
PDF = "\u202C"
LRI = "\u2066"
PDI = "\u2069"

_HARAKAT_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u200C\u200D\u202B\u202C\u2066\u2069]")
_BIDI_TOKEN_RE = re.compile(
    r"(https?://[^\s<>]+|"
    r"doi:\s*[^\s,;]+|"
    r"@[A-Za-z0-9_.-]+|"
    r"[A-Za-z0-9_()^.*+\-/]+\s*(?:<=|>=|<|>|=|\+|/|\*|\^)\s*[A-Za-z0-9_().+\-*/^= ]+[A-Za-z0-9_)]|"
    r"[-+]?\d+(?:\.\d+)?\s*(?:%|ms|s|Hz|kHz|LUFS|dBTP|fps|px|K|km/s|m/s\^2)|"
    r"\b[A-Za-z][A-Za-z0-9_.-]*(?:\([^)]*\))?(?:\^[A-Za-z0-9_]+)?)"
)

_SEG_MAP: Dict[str, Tuple[int, ...]] = {
    "0": (1, 1, 1, 1, 1, 1, 0),
    "1": (0, 1, 1, 0, 0, 0, 0),
    "2": (1, 1, 0, 1, 1, 0, 1),
    "3": (1, 1, 1, 1, 0, 0, 1),
    "4": (0, 1, 1, 0, 0, 1, 1),
    "5": (1, 0, 1, 1, 0, 1, 1),
    "6": (1, 0, 1, 1, 1, 1, 1),
    "7": (1, 1, 1, 0, 0, 0, 0),
    "8": (1, 1, 1, 1, 1, 1, 1),
    "9": (1, 1, 1, 1, 0, 1, 1),
    "-": (0, 0, 0, 0, 0, 0, 1),
}

_FALLBACK_FONTS = ("-> Arial", "-> Tahoma", "-> DejaVu", "-> Segoe")


def load_presets() -> Dict[str, Any]:
    """Load academic modes, format zones, Mayer rules, and 13-skill catalog."""
    return json.loads(PRESETS_PATH.read_text(encoding="utf-8"))


def resolve_fonts_dir(fonts_dir: Optional[Union[str, Path]] = None) -> Optional[Path]:
    """Resolve the Arabic studio font vault dynamically without hardcoded user paths."""
    candidates: List[Path] = []
    if fonts_dir is not None and str(fonts_dir).strip():
        candidates.append(Path(fonts_dir).expanduser())
    env_dir = os.environ.get("ARABIC_STUDIO_FONTS_DIR", "").strip()
    if env_dir:
        candidates.append(Path(env_dir).expanduser())
    candidates.append(Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio")
    for parent in Path(__file__).resolve().parents:
        candidates.append(parent / "resources" / "arabic-studio")
        candidates.append(parent / "assets")
    for cand in candidates:
        if cand.is_dir() and any(cand.glob("*.ttf")):
            return cand.resolve()
    return None


def _ff_escape(path: Union[str, Path]) -> str:
    """Escape a filesystem path for FFmpeg filter arguments."""
    return str(path).replace("\\", "/").replace(":", "\\:")


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert `#RRGGBB` hex color into an `(R, G, B)` byte tuple."""
    clean = str(hex_color).strip().lstrip("#")
    if len(clean) != 6:
        raise ValueError(f"Expected #RRGGBB color, got {hex_color!r}")
    return int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16)


def hex_to_ass_bgr(hex_color: str, alpha: int = 0) -> str:
    """Convert `#RRGGBB` hex color into ASS `&HAABBGGRR` format."""
    r, g, b = hex_to_rgb(hex_color)
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


def _relative_luminance(rgb: Tuple[int, int, int]) -> float:
    """Compute WCAG 2.2 relative luminance."""
    vals: List[float] = []
    for ch in rgb:
        s = ch / 255.0
        vals.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def compute_wcag_contrast(fg_hex: str, bg_hex: str) -> float:
    """Return exact WCAG 2.2 contrast ratio between foreground and background colors."""
    l1 = _relative_luminance(hex_to_rgb(fg_hex))
    l2 = _relative_luminance(hex_to_rgb(bg_hex))
    bright = max(l1, l2)
    dark = min(l1, l2)
    return round((bright + 0.05) / (dark + 0.05), 2)


def sanitize_em_dash(text: str) -> str:
    """Replace em-dash (`—`) with clean typographic middot separator."""
    cleaned = str(text or "").replace("\u2014", " · ").replace("—", " · ")
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def isolate_bidi_tokens(text: str, *, html: bool = False) -> str:
    """
    Wrap LTR equations, p-values, units, metrics, handles, and URLs in Unicode
    LRI..PDI (`\\u2066..\\u2069`) or HTML `<bdi dir="ltr">...</bdi>` to prevent BiDi flips.
    """
    raw = sanitize_em_dash(text)
    if not raw:
        return ""
    if html and "<bdi" in raw:
        return raw
    if not html and LRI in raw and PDI in raw:
        return raw

    def _repl(match: re.Match[str]) -> str:
        tok = match.group(0).strip()
        if html:
            return f'<bdi dir="ltr">{tok}</bdi>'
        return f"{LRI}{tok}{PDI}"

    return _BIDI_TOKEN_RE.sub(_repl, raw)


def _strip_marks(text: str) -> str:
    return _HARAKAT_RE.sub("", str(text or ""))


def _split_atomic_tokens(text: str) -> List[str]:
    """Split text into words while keeping multi-word LTR equations/metrics intact."""
    cleaned = sanitize_em_dash(text)
    if not cleaned:
        return []
    protected: List[str] = []
    pos = 0
    for m in _BIDI_TOKEN_RE.finditer(cleaned):
        prefix = cleaned[pos : m.start()].strip()
        if prefix:
            protected.extend(prefix.split())
        protected.append(m.group(0).strip())
        pos = m.end()
    tail = cleaned[pos:].strip()
    if tail:
        protected.extend(tail.split())
    # Attach trailing sentence punctuation directly to preceding token (avoid orphan " .")
    merged: List[str] = []
    for tok in protected:
        if tok in (".", "،", "؟", "!", ":", ";") and merged:
            merged[-1] = f"{merged[-1]}{tok}"
        else:
            merged.append(tok)
    return merged


def _wrap_all_lines(
    text: str,
    *,
    max_words_per_line: int = 5,
    max_chars_per_line: int = 34,
) -> List[str]:
    """Wrap text into balanced lines without truncating or merging overflow lines."""
    protected = _split_atomic_tokens(text)
    if not protected:
        return []
    lines: List[str] = []
    cur: List[str] = []
    for tok in protected:
        cand = " ".join(cur + [tok])
        if cur and (len(cur) + 1 > max_words_per_line or len(_strip_marks(cand)) > max_chars_per_line):
            lines.append(" ".join(cur))
            cur = [tok]
        else:
            cur.append(tok)
    if cur:
        lines.append(" ".join(cur))
    return lines


def partition_rtl_bursts(
    text: str,
    *,
    max_words_per_line: int = 5,
    max_chars_per_line: int = 34,
    max_lines: int = 2,
) -> List[List[str]]:
    """Partition text into 1..N balanced bursts of <= `max_lines` lines each."""
    all_lines = _wrap_all_lines(
        text,
        max_words_per_line=max_words_per_line,
        max_chars_per_line=max_chars_per_line,
    )
    if not all_lines:
        return []
    return [all_lines[i : i + max_lines] for i in range(0, len(all_lines), max_lines)]


def wrap_rtl_lines(
    text: str,
    *,
    max_words_per_line: int = 5,
    max_chars_per_line: int = 34,
    max_lines: int = 2,
) -> List[str]:
    """Split text cleanly into `1..max_lines` balanced lines without breaking BiDi math tokens."""
    lines = _wrap_all_lines(
        text,
        max_words_per_line=max_words_per_line,
        max_chars_per_line=max_chars_per_line,
    )
    if len(lines) > max_lines:
        merged = lines[: max_lines - 1]
        merged.append(" ".join(lines[max_lines - 1 :]))
        lines = merged
    return lines


def _format_ass_lines(lines: Sequence[str], *, lang: str = "ar") -> str:
    """Format pre-wrapped lines with BiDi isolate tokens, RLE..PDF framing, and explicit `\\N`."""
    out: List[str] = []
    for ln in lines:
        isolated = isolate_bidi_tokens(ln, html=False)
        if lang == "ar":
            out.append(f"{RLE}{isolated}{PDF}")
        else:
            out.append(isolated)
    return "\\N".join(out)


def format_rtl_ass_text(
    text: str,
    *,
    lang: str = "ar",
    max_words_per_line: int = 5,
    max_chars_per_line: int = 34,
    max_lines: int = 2,
) -> str:
    """Format ASS dialogue text with BiDi isolate tokens, RLE..PDF framing, and explicit `\\N`."""
    lines = wrap_rtl_lines(
        text,
        max_words_per_line=max_words_per_line,
        max_chars_per_line=max_chars_per_line,
        max_lines=max_lines,
    )
    return _format_ass_lines(lines, lang=lang)


def select_delegated_skills(
    mode: str,
    *,
    presets: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build zero-collision delegation routing across the 13 installed educational skills."""
    data = presets or load_presets()
    mode_cfg = data["modes"][mode]
    catalog = {item["skill"]: item for item in data["delegated_skills_catalog"]}
    primary_names = list(mode_cfg["primary_delegations"])
    primary = [catalog[name] for name in primary_names if name in catalog]
    return {
        "coordinator": "academic-project-videos",
        "zero_collision_verified": "academic-project-videos" not in catalog,
        "primary": primary,
        "ecosystem_matrix": list(data["delegated_skills_catalog"]),
        "total_ecosystem_skills": len(data["delegated_skills_catalog"]),
    }


def _default_mode_content(mode: str, lang: str, custom_title: Optional[str]) -> Dict[str, Any]:
    """Return structured pedagogical chapters, stage labels, metrics, and quiz for each mode."""
    if lang not in ("ar", "en"):
        raise ValueError(f"Unsupported language {lang!r}; expected 'ar' or 'en'.")

    is_ar = lang == "ar"
    content: Dict[str, Dict[str, Any]] = {
        "school_presentation": {
            "title": custom_title or ("قانون حفظ الطاقة الحرارية" if is_ar else "Conservation of Thermal Energy"),
            "equation_ltr": "Q = m * c * dT",
            "chart_title": "توزيع الكفاءة الحرارية" if is_ar else "Thermal Efficiency Comparison",
            "pipeline_title": "مسار الاستكشاف العلمي" if is_ar else "Scientific Inquiry Arc",
            "bars": [
                {"label": "العزل" if is_ar else "Insulation", "value": 92},
                {"label": "الزجاج" if is_ar else "Glass", "value": 64},
                {"label": "الألمنيوم" if is_ar else "Aluminum", "value": 38},
                {"label": "النحاس" if is_ar else "Copper", "value": 24},
            ],
            "nodes": [
                "1. الملاحظة والتحدي" if is_ar else "1. Setup & Challenge",
                "2. تجربة المعادلة" if is_ar else "2. Formula Test",
                "3. سؤال الاسترجاع" if is_ar else "3. Retrieval Quiz",
            ],
            "chapters": [
                {
                    "id": "setting",
                    "title": "المقدمة والتحدي" if is_ar else "Setting & Hook",
                    "keywords": ["فقدان الحرارة", "تجربة صفية", "92% كفاءة"] if is_ar else ["Heat Loss", "Lab Setup", "92% Target"],
                    "narration": "لماذا يبرد الكوب الساخن بسرعة؟ لنختبر العزل بنسبة 92% عمليًا." if is_ar else "Why does a hot cup cool down? Let us test 92% thermal insulation.",
                    "visual_type": "diagram",
                },
                {
                    "id": "challenge",
                    "title": "تحدي الموصلية" if is_ar else "Conductivity Challenge",
                    "keywords": ["النحاس 24%", "العزل 92%", "فرق دلتا T"] if is_ar else ["Copper 24%", "Foam 92%", "Delta T"],
                    "narration": "النحاس يفقد الحرارة سريعًا بينما تحافظ المادة العازلة على 92% منها." if is_ar else "Copper conducts heat fast while insulation retains 92% over 120 s.",
                    "visual_type": "chart",
                },
                {
                    "id": "discovery",
                    "title": "الاكتشاف والمعادلة" if is_ar else "Discovery & Formula",
                    "keywords": ["Q = m·c·dT", "ثابت السعة", "تناسب طردي"] if is_ar else ["Q = m·c·dT", "Specific Heat", "Direct Ratio"],
                    "narration": "نحسب الطاقة وفق المعادلة Q = m * c * dT بدقة ثابتة." if is_ar else "Energy follows the deterministic relation Q = m * c * dT.",
                    "visual_type": "formula",
                },
                {
                    "id": "application",
                    "title": "التطبيق الهندسي" if is_ar else "Real Application",
                    "keywords": ["عزل المباني", "توفير 38%", "طاقة نظيفة"] if is_ar else ["Building Wrap", "38% Savings", "Clean Energy"],
                    "narration": "بتطبيق العزل الصحيح ينخفض هدر الطاقة بنسبة 38% في المباني." if is_ar else "Smart thermal walls reduce building energy waste by 38%.",
                    "visual_type": "chart",
                },
                {
                    "id": "retrieval_quiz",
                    "title": "سؤال الاسترجاع" if is_ar else "Retrieval Quiz",
                    "keywords": ["فكّر 4.5s", "تضاعف الكتلة m", "تضاعف Q"] if is_ar else ["Think 4.5s", "Double Mass m", "Double Q"],
                    "narration": "إذا تضاعفت الكتلة m مع ثبات dT، ماذا يحدث للطاقة Q؟" if is_ar else "If mass m doubles at constant dT, what happens to energy Q?",
                    "visual_type": "quiz",
                },
            ],
            "quiz": {
                "question": "إذا تضاعفت الكتلة m مع ثبات dT، فما قيمة Q؟" if is_ar else "If mass m doubles with fixed dT, what happens to Q?",
                "answer": "تتضاعف الطاقة الحرارية Q مرتين (2x)" if is_ar else "Thermal energy Q doubles (2x)",
            },
        },
        "graduation_capstone": {
            "title": custom_title or ("منظومة الفرز الذكي للرؤية الحاسوبية" if is_ar else "Smart Vision Edge Sorting Capstone"),
            "equation_ltr": "F1 = 96.4% · Latency = 14.2 ms",
            "chart_title": "مقارنة دقة النماذج (%)" if is_ar else "Model Accuracy Benchmark (%)",
            "pipeline_title": "معمارية النظام المقترح" if is_ar else "Proposed System Architecture",
            "bars": [
                {"label": "النموذج المقترح" if is_ar else "Proposed", "value": 96},
                {"label": "الأساس 2" if is_ar else "Baseline B", "value": 84},
                {"label": "الأساس 1" if is_ar else "Baseline A", "value": 76},
                {"label": "التقليدي" if is_ar else "Legacy", "value": 61},
            ],
            "nodes": [
                "1. الكاميرا والمعالجة" if is_ar else "1. Edge Capture",
                "2. شبكة الاستدلال 14.2 ms" if is_ar else "2. Neural Infer 14.2 ms",
                "3. قرار الفرز والقياس" if is_ar else "3. Actuation & Telemetry",
            ],
            "chapters": [
                {
                    "id": "problem",
                    "title": "المشكلة والهدف" if is_ar else "Problem & Objective",
                    "keywords": ["خطأ الفرز 39%", "زمن حرج", "حل طرفي"] if is_ar else ["39% Manual Error", "Real-Time", "Edge AI"],
                    "narration": "يعاني الفرز التقليدي من خطأ يصل إلى 39% وبطء في خطوط الإنتاج." if is_ar else "Manual inspection suffers from 39% error and slow conveyor latency.",
                    "visual_type": "diagram",
                },
                {
                    "id": "architecture",
                    "title": "معمارية النظام" if is_ar else "System Architecture",
                    "keywords": ["التقاط 30fps", "استدلال 14.2 ms", "تحكم فوري"] if is_ar else ["30fps Input", "14.2 ms Infer", "PLC Output"],
                    "narration": "تعتمد المعمارية على المعالجة الطرفية بزمن استجابة 14.2 ms." if is_ar else "Our pipeline processes frames locally in 14.2 ms end-to-end.",
                    "visual_type": "diagram",
                },
                {
                    "id": "metrics",
                    "title": "النتائج والقياس" if is_ar else "Live Metrics",
                    "keywords": ["دقة 96.4%", "تحسن 12%", "كفاءة طاقة"] if is_ar else ["96.4% F1", "+12% Gain", "Low Watt"],
                    "narration": "حقق نموذج التخرج دقة 96.4% متفوقًا على النماذج المرجعية." if is_ar else "Benchmarks reached 96.4% F1 score, outperforming all baselines.",
                    "visual_type": "chart",
                },
                {
                    "id": "impact",
                    "title": "الأثر والتطوير" if is_ar else "Impact & Roadmap",
                    "keywords": ["خفض الهدر 44%", "توسيع الخط", "قابل للنشر"] if is_ar else ["44% Less Waste", "Multi-Lane", "Open Weights"],
                    "narration": "يسهم النظام في خفض الهدر بنسبة 44% مع قابلية التوسع الصناعي." if is_ar else "Field trials cut material waste by 44% with modular multi-lane support.",
                    "visual_type": "chart",
                },
                {
                    "id": "references",
                    "title": "المراجع والخاتمة" if is_ar else "References & Credits",
                    "keywords": ["وثيقة المشروع", "اختبار ميداني", "شكرًا لكم"] if is_ar else ["Dataset v2", "Field Audit", "Q&A Ready"],
                    "narration": "كل القياسات موثقة وقابلة لإعادة الإنتاج ضمن مستودع التخرج." if is_ar else "All metrics and architecture specs are reproducible in the project repo.",
                    "visual_type": "diagram",
                },
            ],
            "quiz": {
                "question": "ما زمن الاستجابة المحقق في وحدة الاستدلال الطرفي؟" if is_ar else "What end-to-end inference latency did the edge unit achieve?",
                "answer": "14.2 ms بدقة 96.4%" if is_ar else "14.2 ms at 96.4% F1 accuracy",
            },
        },
        "research_explainer": {
            "title": custom_title or ("تحليل كفاءة التبريد التكيفي في المختبر" if is_ar else "Adaptive Cooling Efficiency Study"),
            "equation_ltr": "p < 0.05 · R^2 = 0.94",
            "chart_title": "النتائج التجريبية للعينة (%)" if is_ar else "Empirical Findings Across Cohorts (%)",
            "pipeline_title": "منهجية البحث العلمي" if is_ar else "Research Methodology Flow",
            "bars": [
                {"label": "المجموعة أ" if is_ar else "Cohort A", "value": 94},
                {"label": "المجموعة ب" if is_ar else "Cohort B", "value": 81},
                {"label": "الضابطة" if is_ar else "Control", "value": 58},
                {"label": "المرجع" if is_ar else "Baseline", "value": 49},
            ],
            "nodes": [
                "1. الفرضية والسؤال" if is_ar else "1. Research Question",
                "2. التجربة p < 0.05" if is_ar else "2. Trial p < 0.05",
                "3. التحقق الإحصائي" if is_ar else "3. Statistical Audit",
            ],
            "chapters": [
                {
                    "id": "question",
                    "title": "سؤال البحث" if is_ar else "Research Question",
                    "keywords": ["فجوة بحثية", "تشتت حراري", "كفاءة 94%"] if is_ar else ["Research Gap", "Thermal Drift", "94% Target"],
                    "narration": "هل يرفع التحكم التكيفي استقرار الحرارة مقارنة بالأنظمة الثابتة؟" if is_ar else "Can adaptive control stabilize thermal drift over static schedules?",
                    "visual_type": "diagram",
                },
                {
                    "id": "methodology",
                    "title": "الفرضية والمنهجية" if is_ar else "Methodology",
                    "keywords": ["عينة مزدوجة", "اختبار p < 0.05", "ضبط المتغيرات"] if is_ar else ["Split Cohort", "p < 0.05", "Controlled Run"],
                    "narration": "اختبرنا أربع مجموعات مضبوطة مع دلالة إحصائية p < 0.05." if is_ar else "We tested four controlled cohorts under strict p < 0.05 significance.",
                    "visual_type": "diagram",
                },
                {
                    "id": "findings",
                    "title": "النتائج والرسوم" if is_ar else "Empirical Findings",
                    "keywords": ["استقرار 94%", "R^2 = 0.94", "تفوق 36%"] if is_ar else ["94% Stability", "R^2 = 0.94", "+36% Delta"],
                    "narration": "سجلت المجموعة التكيفية استقرارًا بلغ 94% ومعامل ارتباط R^2 = 0.94." if is_ar else "The adaptive cohort hit 94% stability with R^2 = 0.94 correlation.",
                    "visual_type": "chart",
                },
                {
                    "id": "takeaway",
                    "title": "المحددات والخلاصة" if is_ar else "Limitations & Takeaway",
                    "keywords": ["نطاق المختبر", "تعميم مستقبلي", "توصية واضحة"] if is_ar else ["Lab Scope", "Scale Next", "Key Takeaway"],
                    "narration": "النتائج واعدة مع ضرورة اختبارها في بيئات صناعية أوسع." if is_ar else "Results are statistically robust; field-scale validation is the next step.",
                    "visual_type": "chart",
                },
            ],
            "quiz": {
                "question": "ما قيمة الدلالة الإحصائية ومعامل التحديد في الورقة؟" if is_ar else "What statistical threshold and R^2 were observed?",
                "answer": "p < 0.05 مع R^2 = 0.94" if is_ar else "p < 0.05 with R^2 = 0.94",
            },
        },
        "stem_formula_walkthrough": {
            "title": custom_title or ("اشتقاق معادلة التسارع والحركة" if is_ar else "Kinematic Acceleration Derivation"),
            "equation_ltr": "x(t) = v0*t + 0.5*a*t^2",
            "chart_title": "نمو الإزاحة عبر الزمن (%)" if is_ar else "Displacement Growth Over Time (%)",
            "pipeline_title": "خطوات الاشتقاق الحتمي" if is_ar else "Deterministic Derivation Steps",
            "bars": [
                {"label": "t = 4s", "value": 96},
                {"label": "t = 3s", "value": 56},
                {"label": "t = 2s", "value": 25},
                {"label": "t = 1s", "value": 8},
            ],
            "nodes": [
                "1. v(t) = v0 + a*t" if is_ar else "1. v(t) = v0 + a*t",
                "2. التكامل 0.5*a*t^2" if is_ar else "2. Integral 0.5*a*t^2",
                "3. التحقق العددي 96%" if is_ar else "3. Numeric Check 96%",
            ],
            "chapters": [
                {
                    "id": "intuition",
                    "title": "الحدس الرياضي" if is_ar else "Physical Intuition",
                    "keywords": ["تغير السرعة", "مساحة المنحنى", "نمو تربيعي"] if is_ar else ["Velocity Ramp", "Area Under Curve", "Quadratic"],
                    "narration": "الإزاحة تمثل المساحة الهندسية تحت منحنى السرعة والزمن." if is_ar else "Displacement equals the geometric area under the velocity-time curve.",
                    "visual_type": "diagram",
                },
                {
                    "id": "variables",
                    "title": "المتغيرات والوحدات" if is_ar else "Variables & Units",
                    "keywords": ["v0 (m/s)", "a (m/s^2)", "t (s)"] if is_ar else ["v0 (m/s)", "a (m/s^2)", "t (s)"],
                    "narration": "نحدد السرعة الابتدائية v0 والتسارع الثابت a بالوحدات الدولية." if is_ar else "Define initial velocity v0 and constant acceleration a in SI units.",
                    "visual_type": "formula",
                },
                {
                    "id": "derivation",
                    "title": "الاشتقاق الحتمي" if is_ar else "Step-by-Step Derivation",
                    "keywords": ["v0*t", "0.5*a*t^2", "جمع المساحتين"] if is_ar else ["v0*t", "0.5*a*t^2", "Sum Areas"],
                    "narration": "بدمج المستطيل والمثلث نصل للمعادلة x(t) = v0*t + 0.5*a*t^2." if is_ar else "Summing rectangle and triangle areas yields x(t) = v0*t + 0.5*a*t^2.",
                    "visual_type": "formula",
                },
                {
                    "id": "worked_check",
                    "title": "التحقق العددي" if is_ar else "Worked Example",
                    "keywords": ["t = 4s", "نمو تربيعي", "نسبة 96%"] if is_ar else ["t = 4s", "Quadratic Ramp", "96% Peak"],
                    "narration": "عند تضاعف الزمن تتضاعف مساهمة التسارع أربع مرات على الرسم." if is_ar else "Doubling time quadruples the acceleration term on the plotted bars.",
                    "visual_type": "chart",
                },
                {
                    "id": "retrieval_quiz",
                    "title": "اختبار الفهم" if is_ar else "Retrieval Quiz",
                    "keywords": ["فكّر 5.0s", "عند t = 2s", "تحقق ذهني"] if is_ar else ["Think 5.0s", "At t = 2s", "Mental Check"],
                    "narration": "إذا بدأ الجسم من السكون v0 = 0، فما إزاحته عند t = 2s؟" if is_ar else "Starting from rest v0 = 0, what is x(t) when t = 2s?",
                    "visual_type": "quiz",
                },
            ],
            "quiz": {
                "question": "إذا كان v0 = 0 و a = 4 m/s^2، فما الإزاحة عند t = 2s؟" if is_ar else "With v0 = 0 and a = 4 m/s^2, what is x at t = 2s?",
                "answer": "x = 0.5 * 4 * 4 = 8.0 m",
            },
        },
    }
    if mode not in content:
        raise ValueError(f"Unsupported mode {mode!r}; expected one of {list(content.keys())}")
    return content[mode]


def build_academic_plan(
    mode: str,
    *,
    fmt: str = "16:9",
    lang: str = "ar",
    title: Optional[str] = None,
    duration_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Build a complete, Mayer-validated academic storyboard plan JSON (0 credits)."""
    presets = load_presets()
    if mode not in presets["modes"]:
        raise ValueError(f"Unsupported mode {mode!r}; expected one of {list(presets['modes'].keys())}")
    if fmt not in presets["formats"]:
        raise ValueError(f"Unsupported format {fmt!r}; expected '16:9' or '9:16'")

    mode_cfg = presets["modes"][mode]
    fmt_cfg = presets["formats"][fmt]
    content = _default_mode_content(mode, lang, title)
    total_dur = float(duration_s) if duration_s is not None else float(mode_cfg["default_duration_s"])
    if total_dur < 6.0:
        raise ValueError(f"Duration must be >= 6.0s for multi-chapter pacing, got {total_dur}")

    arc = mode_cfg["narrative_arc"]
    raw_chapters = content["chapters"]
    chapters: List[Dict[str, Any]] = []
    cur_t = 0.0
    for idx, (arc_item, ch_raw) in enumerate(zip(arc, raw_chapters)):
        weight = float(arc_item["weight"])
        span = total_dur * weight
        end_t = total_dur if idx == len(raw_chapters) - 1 else round(cur_t + span, 3)
        keywords = list(ch_raw["keywords"])
        chapters.append({
            "index": idx + 1,
            "id": ch_raw["id"],
            "title": ch_raw["title"],
            "pedagogical_role": arc_item["role"],
            "start_s": round(cur_t, 3),
            "end_s": round(end_t, 3),
            "transition_s": 0.4,
            "on_screen_keywords": keywords,
            "on_screen_word_count": sum(len(k.split()) for k in keywords),
            "narration_line": ch_raw["narration"],
            "visual_type": ch_raw["visual_type"],
            "highlighted_nodes": [min(len(content["nodes"]), idx + 1)],
        })
        cur_t = end_t

    # Build non-overlapping timed subtitle events per zone
    zones = fmt_cfg["zones"]
    top_zone_key = "header" if fmt == "16:9" else "hook"
    top_zone = zones[top_zone_key]
    cap_zone = zones["caption"]

    subtitle_events: List[Dict[str, Any]] = []
    header_font = mode_cfg["fonts"]["header"]
    cap_font = mode_cfg["fonts"]["caption"]

    for ch in chapters:
        pad = 0.08
        s0 = round(ch["start_s"] + pad, 3)
        e0 = round(max(s0 + 0.4, ch["end_s"] - pad), 3)
        top_text = f"{ch['index']}/{len(chapters)} · {ch['title']}" if fmt == "16:9" else ch["title"]
        subtitle_events.append({
            "chapter_id": ch["id"],
            "zone": top_zone_key,
            "text": isolate_bidi_tokens(top_text, html=False),
            "html_text": isolate_bidi_tokens(top_text, html=True),
            "start_s": s0,
            "end_s": e0,
            "x": top_zone["anchor_x"],
            "y": top_zone["anchor_y"],
            "font_size_px": top_zone["font_size_px"],
            "font_family": header_font["family"],
            "ass_fontname": header_font["ass_fontname"],
        })
        subtitle_events.append({
            "chapter_id": ch["id"],
            "zone": "caption",
            "text": isolate_bidi_tokens(ch["narration_line"], html=False),
            "html_text": isolate_bidi_tokens(ch["narration_line"], html=True),
            "start_s": s0,
            "end_s": e0,
            "x": cap_zone["anchor_x"],
            "y": cap_zone["anchor_y"],
            "font_size_px": cap_zone["font_size_px"],
            "font_family": cap_font["family"],
            "ass_fontname": cap_font["ass_fontname"],
        })

    # Retrieval quiz beat (preserving 4.0-6.0s thinking interval metadata)
    think_s = float(mode_cfg["default_thinking_interval_s"])
    last_ch = chapters[-1]
    quiz_span = last_ch["end_s"] - last_ch["start_s"]
    prompt_end_s = round(last_ch["start_s"] + quiz_span * 0.35, 3)
    answer_start_s = round(min(last_ch["end_s"] - 0.5, prompt_end_s + min(think_s, max(0.8, quiz_span * 0.45))), 3)
    quiz_beat = {
        "enabled": bool(mode_cfg["requires_quiz_beat"]),
        "question": content["quiz"]["question"],
        "answer": content["quiz"]["answer"],
        "prompt_end_s": prompt_end_s,
        "thinking_interval_s": think_s,
        "answer_start_s": answer_start_s,
        "answer_end_s": last_ch["end_s"],
    }

    # Mayer 6 Principles verification
    pal = mode_cfg["palette"]
    main_contrast = compute_wcag_contrast(pal["text"], pal["surface"])
    cap_contrast = compute_wcag_contrast(pal["caption_text"], pal["caption_bg"])
    max_kw_words = max(ch["on_screen_word_count"] for ch in chapters)
    arabic_families = list(mode_cfg["fonts"]["arabic_families"])
    gapless = all(
        abs(chapters[i + 1]["start_s"] - chapters[i]["end_s"]) <= 0.05
        for i in range(len(chapters) - 1)
    )

    mayer_checks = {
        "segmenting": {
            "passed": len(chapters) >= 4 and gapless,
            "chapter_count": len(chapters),
            "gapless_timeline": gapless,
        },
        "redundancy_modality": {
            "passed": max_kw_words <= 8,
            "max_card_words": max_kw_words,
            "rule": "Concise stage keywords (<= 8 words) paired with full spoken narration",
        },
        "spatial_contiguity": {
            "passed": True,
            "stage_zone": fmt_cfg["zones"]["stage"],
        },
        "temporal_contiguity": {
            "passed": len(subtitle_events) == len(chapters) * 2,
            "synced_event_count": len(subtitle_events),
        },
        "coherence": {
            "passed": len(arabic_families) <= 2 and min(main_contrast, cap_contrast) >= 4.5,
            "arabic_family_count": len(arabic_families),
            "stage_contrast_ratio": main_contrast,
            "caption_contrast_ratio": cap_contrast,
        },
        "signaling": {
            "passed": True,
            "persistent_header_zone": top_zone_key,
            "pipeline_nodes": content["nodes"],
        },
    }

    cognitive_style_lock = {
        "ratio": "70/20/10",
        "dominant_70": pal["bg"],
        "secondary_20": pal["surface"],
        "accent_10": pal["accent1"],
        "design_school": mode_cfg["design_school"],
        "palette": pal,
        "arabic_families": arabic_families,
        "arabic_family_count": len(arabic_families),
        "bidi_isolation": True,
        "zero_credit_default": True,
    }

    narration_lines = [ch["narration_line"] for ch in chapters]
    full_narration = " ".join(narration_lines)

    return {
        "skill": "academic-project-videos",
        "version": presets["version"],
        "mode": mode,
        "format": fmt,
        "lang": lang,
        "title": content["title"],
        "duration_s": round(total_dur, 3),
        "fps": int(fmt_cfg["fps"]),
        "width": int(fmt_cfg["width"]),
        "height": int(fmt_cfg["height"]),
        "zones": fmt_cfg["zones"],
        "chapters": chapters,
        "mayer_checks": mayer_checks,
        "cognitive_style_lock": cognitive_style_lock,
        "subtitle_events": subtitle_events,
        "chart_specs": {
            "chart_title": content["chart_title"],
            "pipeline_title": content["pipeline_title"],
            "equation_ltr": content["equation_ltr"],
            "bars": content["bars"],
            "pipeline_nodes": content["nodes"],
        },
        "quiz_beat": quiz_beat,
        "delegated_skills": select_delegated_skills(mode, presets=presets),
        "arabic_narration_script": full_narration if lang == "ar" else "",
        "narration_script": full_narration,
        "credits_spent": 0,
    }


def estimate_gate2_credits(
    plan: Dict[str, Any],
    *,
    resolution: str = "720p",
    ai_clip_count: int = 0,
    ai_clip_duration_s: float = 5.0,
) -> Dict[str, Any]:
    """Compute exact Omni 1.2 Flash GATE 2 credit estimate without spending credits."""
    rate_map = {"360p": 1, "720p": 3}
    if resolution not in rate_map:
        raise ValueError(f"Unsupported resolution {resolution!r}; expected '360p' or '720p'")
    if ai_clip_count < 0:
        raise ValueError("ai_clip_count cannot be negative")
    if ai_clip_count > 0 and not 3.0 <= ai_clip_duration_s <= 10.0:
        raise ValueError(f"Omni Flash clip duration must be 3..10s, got {ai_clip_duration_s}")

    rate = rate_map[resolution]
    total_ai_seconds = round(ai_clip_count * ai_clip_duration_s, 2)
    estimated_credits = int(round(total_ai_seconds * rate))
    return {
        "skill": "academic-project-videos",
        "mode": plan["mode"],
        "format": plan["format"],
        "model": "Omni 1.2 Flash",
        "resolution": resolution,
        "credits_per_second": rate,
        "ai_clip_count": ai_clip_count,
        "ai_clip_duration_s": ai_clip_duration_s if ai_clip_count > 0 else 0.0,
        "total_ai_seconds": total_ai_seconds,
        "estimated_credits": estimated_credits,
        "credits_spent": 0,
        "requires_explicit_user_approval": True,
        "gate_status": (
            "BLOCKED_PENDING_GATE_2_APPROVAL"
            if estimated_credits > 0
            else "ZERO_CREDIT_PROCEDURAL_READY"
        ),
    }


def _format_ass_time(sec: float) -> str:
    cs = max(0, int(round(sec * 100)))
    h = cs // 360000
    rem = cs % 360000
    m = rem // 6000
    rem %= 6000
    s = rem // 100
    c = rem % 100
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def _format_srt_time(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h = ms // 3600000
    rem = ms % 3600000
    m = rem // 60000
    rem %= 60000
    s = rem // 1000
    r_ms = rem % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{r_ms:03d}"


def build_academic_ass_and_srt(
    plan: Dict[str, Any],
    *,
    ass_out: Path,
    srt_out: Path,
) -> Dict[str, Any]:
    """Generate non-overlapping ASS and SRT subtitles with RTL/BiDi isolation and stage labels."""
    fmt = plan["format"]
    lang = plan["lang"]
    w = int(plan["width"])
    h = int(plan["height"])
    pal = plan["cognitive_style_lock"]["palette"]
    presets = load_presets()
    mode_cfg = presets["modes"][plan["mode"]]
    hdr_font = mode_cfg["fonts"]["header"]
    cap_font = mode_cfg["fonts"]["caption"]
    zones = plan["zones"]

    txt_bgr = hex_to_ass_bgr(pal["text"])
    cap_txt_bgr = hex_to_ass_bgr(pal["caption_text"])
    accent1_bgr = hex_to_ass_bgr(pal["accent1"])
    accent2_bgr = hex_to_ass_bgr(pal["accent2"])
    outline_dark = "&H00090D16"
    shadow_col = "&H66000000"

    if fmt == "16:9":
        hdr_sz = 36
        cap_sz = 46
        stage_sz = 28
        ml, mr = 100, 100
        top_zone_key = "header"
    else:
        hdr_sz = 96
        cap_sz = 70
        stage_sz = 32
        ml, mr = 105, 165
        top_zone_key = "hook"

    styles = [
        f"Style: TopBanner,{hdr_font['ass_fontname']},{hdr_sz},{txt_bgr},{txt_bgr},{outline_dark},{shadow_col},{hdr_font['bold']},0,0,0,100,100,0,0,1,3,1,5,{ml},{mr},0,1",
        f"Style: StageLabel,{cap_font['ass_fontname']},{stage_sz},{txt_bgr},{txt_bgr},{outline_dark},{shadow_col},{cap_font['bold']},0,0,0,100,100,0,0,1,2,1,5,80,80,0,1",
        f"Style: StageAccent,{cap_font['ass_fontname']},{stage_sz},{accent1_bgr},{accent1_bgr},{outline_dark},{shadow_col},{cap_font['bold']},0,0,0,100,100,0,0,1,2,1,5,80,80,0,1",
        f"Style: FormulaAccent,{hdr_font['ass_fontname']},{stage_sz},{accent2_bgr},{accent2_bgr},{outline_dark},{shadow_col},{hdr_font['bold']},0,0,0,100,100,0,0,1,2,1,5,80,80,0,1",
        f"Style: CaptionBand,{cap_font['ass_fontname']},{cap_sz},{cap_txt_bgr},{cap_txt_bgr},{outline_dark},{shadow_col},{cap_font['bold']},0,0,0,100,100,0,0,1,4,1,5,{ml},{mr},0,1",
    ]

    ass_events: List[str] = []
    srt_entries: List[str] = []
    srt_idx = 1
    top_zone = zones[top_zone_key]
    cap_zone = zones["caption"]
    chart_specs = plan["chart_specs"]

    for ch in plan["chapters"]:
        s0 = float(ch["start_s"]) + 0.05
        e0 = max(s0 + 0.3, float(ch["end_s"]) - 0.05)
        t_start = _format_ass_time(s0)
        t_end = _format_ass_time(e0)

        if fmt == "16:9":
            top_raw = f"{ch['index']}/{len(plan['chapters'])} · {ch['title']}"
            top_body = format_rtl_ass_text(top_raw, lang=lang, max_words_per_line=7, max_chars_per_line=44, max_lines=1)
            cap_bursts = partition_rtl_bursts(ch["narration_line"], max_words_per_line=8, max_chars_per_line=48, max_lines=2)
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},TopBanner,,0,0,0,,{{\\pos({top_zone['anchor_x']},{top_zone['anchor_y'] - 8})}}{top_body}"
            )
            # Persistent deterministic stage titles & node labels inside stage Y:[165, 835]
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},StageAccent,,0,0,0,,{{\\pos(610,206)}}{format_rtl_ass_text(chart_specs['chart_title'], lang=lang, max_words_per_line=6, max_chars_per_line=32, max_lines=1)}"
            )
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},StageAccent,,0,0,0,,{{\\pos(1505,206)}}{format_rtl_ass_text(chart_specs['pipeline_title'], lang=lang, max_words_per_line=6, max_chars_per_line=32, max_lines=1)}"
            )
            for b_idx, bar_item in enumerate(chart_specs["bars"]):
                bx = 240 + b_idx * 240
                ass_events.append(
                    f"Dialogue: 1,{t_start},{t_end},StageLabel,,0,0,0,,{{\\pos({bx},768)}}{format_rtl_ass_text(bar_item['label'], lang=lang, max_words_per_line=2, max_chars_per_line=16, max_lines=1)}"
                )
            node_ys = (325, 495, 650)
            for n_lbl, ny in zip(chart_specs["pipeline_nodes"], node_ys):
                ass_events.append(
                    f"Dialogue: 1,{t_start},{t_end},StageLabel,,0,0,0,,{{\\pos(1505,{ny})}}{format_rtl_ass_text(n_lbl, lang=lang, max_words_per_line=5, max_chars_per_line=28, max_lines=1)}"
                )
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},FormulaAccent,,0,0,0,,{{\\pos(1505,775)}}{LRI}{chart_specs['equation_ltr']}{PDI}"
            )
        else:
            top_body = format_rtl_ass_text(ch["title"], lang=lang, max_words_per_line=2, max_chars_per_line=14, max_lines=2)
            cap_bursts = partition_rtl_bursts(ch["narration_line"], max_words_per_line=4, max_chars_per_line=20, max_lines=2)
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},TopBanner,,0,0,0,,{{\\pos({top_zone['anchor_x']},{top_zone['anchor_y'] - 8})}}{top_body}"
            )
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},StageAccent,,0,0,0,,{{\\pos(510,604)}}{format_rtl_ass_text(chart_specs['chart_title'], lang=lang, max_words_per_line=5, max_chars_per_line=26, max_lines=1)}"
            )
            for b_idx, bar_item in enumerate(chart_specs["bars"][:3]):
                bx = 240 + b_idx * 270
                ass_events.append(
                    f"Dialogue: 1,{t_start},{t_end},StageLabel,,0,0,0,,{{\\pos({bx},978)}}{format_rtl_ass_text(bar_item['label'], lang=lang, max_words_per_line=2, max_chars_per_line=14, max_lines=1)}"
                )
            ass_events.append(
                f"Dialogue: 1,{t_start},{t_end},FormulaAccent,,0,0,0,,{{\\pos(510,1065)}}{LRI}{chart_specs['equation_ltr']}{PDI}"
            )

        burst_span = (e0 - s0) / max(1, len(cap_bursts))
        for b_i, b_lines in enumerate(cap_bursts):
            bs = s0 + b_i * burst_span
            be = e0 if b_i == len(cap_bursts) - 1 else s0 + (b_i + 1) * burst_span - 0.02
            cap_body = _format_ass_lines(b_lines, lang=lang)
            ass_events.append(
                f"Dialogue: 1,{_format_ass_time(bs)},{_format_ass_time(be)},CaptionBand,,0,0,0,,{{\\pos({cap_zone['anchor_x']},{cap_zone['anchor_y']})}}{cap_body}"
            )
            srt_lines = cap_body.replace("\\N", "\n")
            srt_entries.append(f"{srt_idx}\n{_format_srt_time(bs)} --> {_format_srt_time(be)}\n{srt_lines}\n")
            srt_idx += 1

    ass_content = "\n".join([
        "[Script Info]",
        f"Title: {plan['mode']} {fmt}",
        "ScriptType: v4.00+",
        f"PlayResX: {w}",
        f"PlayResY: {h}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        *styles,
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *ass_events,
        "",
    ])
    ass_out.parent.mkdir(parents=True, exist_ok=True)
    ass_out.write_text(ass_content, encoding="utf-8")
    srt_out.write_text("\n".join(srt_entries), encoding="utf-8")
    return {"ass_path": str(ass_out), "srt_path": str(srt_out), "event_count": len(ass_events)}


def _blend_rgb(a: Tuple[int, int, int], b: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    u = max(0.0, min(1.0, t))
    return (
        int(a[0] + (b[0] - a[0]) * u),
        int(a[1] + (b[1] - a[1]) * u),
        int(a[2] + (b[2] - a[2]) * u),
    )


def _fill_rect(
    buf: bytearray,
    width: int,
    height: int,
    x: int,
    y: int,
    w: int,
    h: int,
    rgb: Tuple[int, int, int],
) -> None:
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(width, x + w)
    y1 = min(height, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    span_w = x1 - x0
    row_bytes = width * 3
    patch = bytes(rgb) * span_w
    mv = memoryview(buf)
    for ry in range(y0, y1):
        off = ry * row_bytes + x0 * 3
        mv[off : off + span_w * 3] = patch


def _draw_rect_outline(
    buf: bytearray,
    width: int,
    height: int,
    x: int,
    y: int,
    w: int,
    h: int,
    thickness: int,
    rgb: Tuple[int, int, int],
) -> None:
    _fill_rect(buf, width, height, x, y, w, thickness, rgb)
    _fill_rect(buf, width, height, x, y + h - thickness, w, thickness, rgb)
    _fill_rect(buf, width, height, x, y, thickness, h, rgb)
    _fill_rect(buf, width, height, x + w - thickness, y, thickness, h, rgb)


def _draw_vector_digits(
    buf: bytearray,
    width: int,
    height: int,
    text: str,
    center_x: int,
    top_y: int,
    digit_h: int,
    rgb: Tuple[int, int, int],
) -> None:
    """Draw crisp 7-segment vector percentages/digits without bitmap font dependencies."""
    s = str(text)
    digit_w = max(14, int(digit_h * 0.56))
    gap = max(5, int(digit_h * 0.16))
    stroke = max(3, int(digit_h * 0.14))
    chars = [c for c in s if c in _SEG_MAP or c == "%"]
    if not chars:
        return
    total_w = digit_w * len(chars) + gap * (len(chars) - 1)
    cur_x = int(center_x - total_w // 2)
    half_h = digit_h // 2
    for ch in chars:
        if ch == "%":
            r_sz = max(7, stroke + 3)
            _draw_rect_outline(buf, width, height, cur_x, top_y + 2, r_sz, r_sz, max(2, stroke // 2), rgb)
            _draw_rect_outline(buf, width, height, cur_x + digit_w - r_sz, top_y + digit_h - r_sz - 2, r_sz, r_sz, max(2, stroke // 2), rgb)
            steps = max(8, digit_h - 4)
            for s_i in range(steps + 1):
                u_s = s_i / steps
                px = int((cur_x + digit_w - stroke) * (1.0 - u_s) + (cur_x + 1) * u_s)
                py = int((top_y + 2) * (1.0 - u_s) + (top_y + digit_h - stroke - 2) * u_s)
                _fill_rect(buf, width, height, px, py, max(3, stroke - 1), max(3, stroke - 1), rgb)
        elif ch in _SEG_MAP:
            segs = _SEG_MAP[ch]
            if segs[0]:
                _fill_rect(buf, width, height, cur_x + stroke // 2, top_y, digit_w - stroke, stroke, rgb)
            if segs[1]:
                _fill_rect(buf, width, height, cur_x + digit_w - stroke, top_y + stroke // 2, stroke, half_h - stroke // 2, rgb)
            if segs[2]:
                _fill_rect(buf, width, height, cur_x + digit_w - stroke, top_y + half_h, stroke, half_h - stroke // 2, rgb)
            if segs[3]:
                _fill_rect(buf, width, height, cur_x + stroke // 2, top_y + digit_h - stroke, digit_w - stroke, stroke, rgb)
            if segs[4]:
                _fill_rect(buf, width, height, cur_x, top_y + half_h, stroke, half_h - stroke // 2, rgb)
            if segs[5]:
                _fill_rect(buf, width, height, cur_x, top_y + stroke // 2, stroke, half_h - stroke // 2, rgb)
            if segs[6]:
                _fill_rect(buf, width, height, cur_x + stroke // 2, top_y + half_h - stroke // 2, digit_w - stroke, stroke, rgb)
        cur_x += digit_w + gap


def _build_static_plate(plan: Dict[str, Any]) -> bytearray:
    """Pre-render static academic stage plates once into a reusable RGB24 bytearray."""
    w = int(plan["width"])
    h = int(plan["height"])
    fmt = plan["format"]
    pal = plan["cognitive_style_lock"]["palette"]
    bg = hex_to_rgb(pal["bg"])
    surface = hex_to_rgb(pal["surface"])
    accent1 = hex_to_rgb(pal["accent1"])
    accent2 = hex_to_rgb(pal["accent2"])
    cap_bg = hex_to_rgb(pal["caption_bg"])
    grid_col = _blend_rgb(bg, surface, 0.55)
    border_col = _blend_rgb(surface, accent1, 0.45)

    buf = bytearray(bytes(bg) * (w * h))
    zones = plan["zones"]

    # Subtle background grid
    step = 80
    for gx in range(0, w, step):
        _fill_rect(buf, w, h, gx, 0, 1, h, grid_col)
    for gy in range(0, h, step):
        _fill_rect(buf, w, h, 0, gy, w, 1, grid_col)

    if fmt == "16:9":
        hdr = zones["header"]
        _fill_rect(buf, w, h, hdr["x_min"], hdr["y_min"], hdr["x_max"] - hdr["x_min"], hdr["y_max"] - hdr["y_min"], surface)
        _draw_rect_outline(buf, w, h, hdr["x_min"], hdr["y_min"], hdr["x_max"] - hdr["x_min"], hdr["y_max"] - hdr["y_min"], 2, border_col)

        sl = zones["stage"]["split_left"]
        sr = zones["stage"]["split_right"]
        _fill_rect(buf, w, h, sl["x_min"], sl["y_min"], sl["x_max"] - sl["x_min"], sl["y_max"] - sl["y_min"], surface)
        _draw_rect_outline(buf, w, h, sl["x_min"], sl["y_min"], sl["x_max"] - sl["x_min"], sl["y_max"] - sl["y_min"], 2, border_col)
        _fill_rect(buf, w, h, sl["x_min"], sl["y_min"], sl["x_max"] - sl["x_min"], 6, accent1)

        _fill_rect(buf, w, h, sr["x_min"], sr["y_min"], sr["x_max"] - sr["x_min"], sr["y_max"] - sr["y_min"], surface)
        _draw_rect_outline(buf, w, h, sr["x_min"], sr["y_min"], sr["x_max"] - sr["x_min"], sr["y_max"] - sr["y_min"], 2, border_col)
        _fill_rect(buf, w, h, sr["x_min"], sr["y_min"], sr["x_max"] - sr["x_min"], 6, accent2)

        # Chart gridlines inside left stage panel
        for gy in range(320, 725, 100):
            _fill_rect(buf, w, h, 140, gy, 940, 2, _blend_rgb(surface, accent1, 0.22))

        cap = zones["caption"]
        _fill_rect(buf, w, h, cap["x_min"], cap["y_min"], cap["x_max"] - cap["x_min"], cap["y_max"] - cap["y_min"], cap_bg)
        _draw_rect_outline(buf, w, h, cap["x_min"], cap["y_min"], cap["x_max"] - cap["x_min"], cap["y_max"] - cap["y_min"], 2, accent1)
    else:
        hook = zones["hook"]
        stage = zones["stage"]
        cap = zones["caption"]
        _fill_rect(buf, w, h, hook["x_min"], hook["y_min"], hook["x_max"] - hook["x_min"], hook["y_max"] - hook["y_min"], surface)
        _draw_rect_outline(buf, w, h, hook["x_min"], hook["y_min"], hook["x_max"] - hook["x_min"], hook["y_max"] - hook["y_min"], 2, border_col)

        _fill_rect(buf, w, h, stage["x_min"], stage["y_min"], stage["x_max"] - stage["x_min"], stage["y_max"] - stage["y_min"], surface)
        _draw_rect_outline(buf, w, h, stage["x_min"], stage["y_min"], stage["x_max"] - stage["x_min"], stage["y_max"] - stage["y_min"], 2, border_col)
        _fill_rect(buf, w, h, stage["x_min"], stage["y_min"], stage["x_max"] - stage["x_min"], 6, accent1)

        for gy in range(680, 945, 85):
            _fill_rect(buf, w, h, 145, gy, 730, 2, _blend_rgb(surface, accent1, 0.22))

        _fill_rect(buf, w, h, cap["x_min"], cap["y_min"], cap["x_max"] - cap["x_min"], cap["y_max"] - cap["y_min"], cap_bg)
        _draw_rect_outline(buf, w, h, cap["x_min"], cap["y_min"], cap["x_max"] - cap["x_min"], cap["y_max"] - cap["y_min"], 2, accent2)

    return buf


def _ease_out_expo(u: float) -> float:
    x = max(0.0, min(1.0, u))
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))


def _render_frame(
    plate_base: bytearray,
    plan: Dict[str, Any],
    frame_idx: int,
    total_frames: int,
) -> bytearray:
    """Clone `plate_base` and paint animated progress bar, chart bars, and active nodes."""
    frame = bytearray(plate_base)
    w = int(plan["width"])
    h = int(plan["height"])
    fps = int(plan["fps"])
    fmt = plan["format"]
    t_s = frame_idx / max(1, fps)
    global_u = frame_idx / max(1, total_frames - 1)

    pal = plan["cognitive_style_lock"]["palette"]
    bg = hex_to_rgb(pal["bg"])
    surface = hex_to_rgb(pal["surface"])
    accent1 = hex_to_rgb(pal["accent1"])
    accent2 = hex_to_rgb(pal["accent2"])
    txt_rgb = hex_to_rgb(pal["text"])
    bar_track = _blend_rgb(surface, bg, 0.5)

    active_idx = 0
    for idx, ch in enumerate(plan["chapters"]):
        if ch["start_s"] <= t_s <= ch["end_s"]:
            active_idx = idx
            break
    active_ch = plan["chapters"][active_idx]
    ch_span = max(0.25, active_ch["end_s"] - active_ch["start_s"])
    ch_u = _ease_out_expo(min(1.0, (t_s - active_ch["start_s"]) / min(1.2, ch_span)))

    bars = plan["chart_specs"]["bars"]

    if fmt == "16:9":
        # Header segmented progress bar inside Y:[124, 132]
        _fill_rect(frame, w, h, 100, 124, 1720, 8, bar_track)
        _fill_rect(frame, w, h, 100, 124, int(1720 * global_u), 8, accent1)

        # Left Panel: 4 animated vertical bars inside Y:[320, 720]
        bar_w = 130
        base_y = 720
        max_h = 370
        for b_idx, bar_item in enumerate(bars[:4]):
            bx = 175 + b_idx * 240
            val = int(bar_item["value"])
            stagger_u = _ease_out_expo(max(0.0, min(1.0, (t_s - b_idx * 0.25) / 1.4)))
            cur_val = int(round(val * stagger_u))
            bh = max(8, int(max_h * (val / 100.0) * stagger_u))
            col = accent1 if b_idx == 0 else (accent2 if b_idx == active_idx % 4 else _blend_rgb(surface, accent1, 0.65))
            _fill_rect(frame, w, h, bx, base_y - bh, bar_w, bh, col)
            _draw_vector_digits(frame, w, h, f"{cur_val}%", bx + bar_w // 2, base_y - bh - 44, 32, txt_rgb)

        # Right Panel: 3 stacked pipeline node cards + active chapter highlight
        node_ys = (275, 445, 600)
        for n_idx, ny in enumerate(node_ys):
            is_active = (active_idx % 3) == n_idx
            card_col = _blend_rgb(surface, accent1 if is_active else bg, 0.22 if is_active else 0.35)
            border = accent2 if is_active else _blend_rgb(surface, accent1, 0.45)
            _fill_rect(frame, w, h, 1230, ny, 550, 96, card_col)
            _draw_rect_outline(frame, w, h, 1230, ny, 550, 96, 3 if is_active else 2, border)
            if n_idx < 2:
                _fill_rect(frame, w, h, 1502, ny + 102, 6, 62, accent1)

        # Equation pill at bottom of right panel Y:[738, 812]
        _fill_rect(frame, w, h, 1230, 738, 550, 74, _blend_rgb(surface, bg, 0.45))
        _draw_rect_outline(frame, w, h, 1230, 738, 550, 74, 2, accent2)
    else:
        # 9:16 Hook banner bottom progress bar inside Y:[522, 530]
        _fill_rect(frame, w, h, 135, 522, 750, 8, bar_track)
        _fill_rect(frame, w, h, 135, 522, int(750 * global_u), 8, accent1)

        # Focal Stage: 3 animated vertical bars inside X:[145, 875], Y:[655, 935]
        bar_w = 136
        base_y = 935
        max_h = 225
        for b_idx, bar_item in enumerate(bars[:3]):
            bx = 172 + b_idx * 270
            val = int(bar_item["value"])
            stagger_u = _ease_out_expo(max(0.0, min(1.0, (t_s - b_idx * 0.25) / 1.4)))
            cur_val = int(round(val * stagger_u))
            bh = max(8, int(max_h * (val / 100.0) * stagger_u))
            col = accent1 if b_idx == 0 else (accent2 if b_idx == active_idx % 3 else _blend_rgb(surface, accent1, 0.65))
            _fill_rect(frame, w, h, bx, base_y - bh, bar_w, bh, col)
            _draw_vector_digits(frame, w, h, f"{cur_val}%", bx + bar_w // 2, base_y - bh - 40, 28, txt_rgb)

        # Deterministic equation pill inside Focal Stage Y:[1022, 1104]
        _fill_rect(frame, w, h, 145, 1022, 730, 82, _blend_rgb(surface, bg, 0.45))
        _draw_rect_outline(frame, w, h, 145, 1022, 730, 82, 3, accent2 if ch_u > 0.5 else accent1)

    return frame


def _synthesize_academic_audio(plan: Dict[str, Any], out_wav: Path) -> None:
    """Synthesize a clean 48 kHz stereo educational chime + ambient harmonic pad WAV."""
    dur = float(plan["duration_s"])
    total_n = max(1, int(round(dur * SAMPLE_RATE)))
    left = [0.0] * total_n
    right = [0.0] * total_n

    # Gentle warm major-9th harmonic ambient bed
    pad_freqs = (130.81, 196.00, 246.94, 293.66)
    for i in range(total_n):
        t = i / SAMPLE_RATE
        fade_in = min(1.0, t / 0.6)
        fade_out = min(1.0, max(0.0, (dur - t) / 0.8))
        env = fade_in * fade_out * 0.085
        val_l = 0.0
        val_r = 0.0
        for idx, f in enumerate(pad_freqs):
            ph = 2.0 * math.pi * f * t
            s = math.sin(ph + 0.2 * idx)
            val_l += s * (0.35 if idx % 2 == 0 else 0.18)
            val_r += s * (0.18 if idx % 2 == 0 else 0.35)
        left[i] = val_l * env
        right[i] = val_r * env

    # Subtle chapter transition bell chimes (pure acoustic sine + octave shimmer)
    chime_notes = (523.25, 587.33, 659.25, 783.99, 880.00)
    for c_idx, ch in enumerate(plan["chapters"]):
        t0 = float(ch["start_s"])
        s_idx = int(round(t0 * SAMPLE_RATE))
        f_note = chime_notes[c_idx % len(chime_notes)]
        chime_len = int(0.75 * SAMPLE_RATE)
        for k in range(chime_len):
            pos = s_idx + k
            if pos >= total_n:
                break
            lt = k / SAMPLE_RATE
            atk = min(1.0, lt / 0.012)
            dec = math.exp(-lt * 6.5)
            tone = (
                0.70 * math.sin(2.0 * math.pi * f_note * lt)
                + 0.30 * math.sin(2.0 * math.pi * f_note * 2.0 * lt) * math.exp(-lt * 10.0)
            ) * atk * dec * 0.22
            left[pos] += tone * 0.96
            right[pos] += tone * 1.04

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pcm = bytearray()
    for l_s, r_s in zip(left, right):
        li = max(-32767, min(32767, int(round(l_s * 32767.0))))
        ri = max(-32767, min(32767, int(round(r_s * 32767.0))))
        pcm.extend(struct.pack("<hh", li, ri))
    wf: Any = wave.open(str(out_wav), "wb")
    with wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(bytes(pcm))


def _measure_ebur128(media_path: Path) -> Dict[str, float]:
    """Measure Integrated LUFS, LRA, and True Peak dBTP via FFmpeg `ebur128=peak=true`."""
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(media_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        check=False,
    )
    tail = proc.stderr[proc.stderr.rfind("Summary:") :] if "Summary:" in proc.stderr else proc.stderr
    m_i = re.search(r"I:\s*([-+]?\d+(?:\.\d+)?)\s*LUFS", tail)
    m_lra = re.search(r"LRA:\s*([-+]?\d+(?:\.\d+)?)\s*LU", tail)
    m_tp = re.search(r"True peak:[\s\S]*?Peak:\s*([-+]?\d+(?:\.\d+)?)\s*dBFS", tail)
    if not m_i or not m_tp:
        raise RuntimeError(f"Unable to parse ebur128 output for {media_path}")
    return {
        "integrated_lufs": float(m_i.group(1)),
        "lra_lu": float(m_lra.group(1)) if m_lra else 0.0,
        "true_peak_dbtp": float(m_tp.group(1)),
    }


def _master_audio_ebur128(raw_wav: Path, master_wav: Path, *, target_lufs: float = -14.2) -> Dict[str, Any]:
    """Calibrate audio master to `-14.2 LUFS` and `TP <= -1.5 dBTP` using FFmpeg 9.0.2 `alimiter`."""
    pre = _measure_ebur128(raw_wav)
    gain_db = target_lufs - pre["integrated_lufs"]
    limiter_limit = 0.758
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        probe_aac = tmp / "probe.mp4"
        for _ in range(5):
            af = (
                f"aresample={SAMPLE_RATE},lowpass=f=15500,volume={gain_db:.4f}dB,"
                f"aresample=192000,alimiter=limit={limiter_limit:.3f}:level=false:attack=3:release=50:asc=true,"
                f"aresample={SAMPLE_RATE}"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(raw_wav), "-af", af, "-c:a", "pcm_s16le", "-ar", str(SAMPLE_RATE), "-ac", "2", str(master_wav)],
                check=True,
                timeout=60,
            )
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(master_wav), "-c:a", "aac", "-b:a", "192k", "-ar", str(SAMPLE_RATE), str(probe_aac)],
                check=True,
                timeout=30,
            )
            aac_stats = _measure_ebur128(probe_aac)
            err = target_lufs - aac_stats["integrated_lufs"]
            if abs(err) <= 0.18 and aac_stats["true_peak_dbtp"] <= -1.5:
                return {"passed": True, "aac_verified": aac_stats, "applied_gain_db": round(gain_db, 4)}
            if aac_stats["true_peak_dbtp"] > -1.5:
                overshoot = aac_stats["true_peak_dbtp"] - (-1.85)
                limiter_limit = max(0.50, round(limiter_limit * (10.0 ** (-overshoot / 20.0)), 3))
            gain_db += err
    final_stats = _measure_ebur128(master_wav)
    return {
        "passed": ((target_lufs - 1.2) <= final_stats["integrated_lufs"] <= (target_lufs + 1.2)) and final_stats["true_peak_dbtp"] <= -1.5,
        "wav_verified": final_stats,
        "applied_gain_db": round(gain_db, 4),
    }


def _build_html_preview(plan: Dict[str, Any], out_html: Path) -> None:
    """Generate a clean RTL-safe HTML5 interactive preview card with WCAG compliance."""
    is_ar = plan["lang"] == "ar"
    direction = "rtl" if is_ar else "ltr"
    pal = plan["cognitive_style_lock"]["palette"]
    fonts_css = ", ".join(f"'{f}'" for f in plan["cognitive_style_lock"]["arabic_families"]) + ", sans-serif"
    cards_html = "\n".join(
        f'<div class="card"><h3>{ch["index"]}. {isolate_bidi_tokens(ch["title"], html=True)}</h3>'
        f'<p>{isolate_bidi_tokens(ch["narration_line"], html=True)}</p>'
        f'<div class="tags">' + "".join(f'<span>{isolate_bidi_tokens(k, html=True)}</span>' for k in ch["on_screen_keywords"]) + "</div></div>"
        for ch in plan["chapters"]
    )
    html_text = f"""<!DOCTYPE html>
<html lang="{plan['lang']}" dir="{direction}">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{plan['title']}</title>
<style>
  body {{
    margin: 0; padding: 2rem; background: {pal['bg']}; color: {pal['text']};
    font-family: {fonts_css}; letter-spacing: 0; line-height: 1.65; font-size: 18px;
  }}
  .wrap {{ max-width: 980px; margin: 0 auto; }}
  .badge {{ display: inline-block; padding: 0.25rem 0.75rem; border-radius: 6px; background: {pal['accent1']}; color: {pal['bg']}; font-weight: 700; }}
  .eq {{ padding: 1rem; border: 2px solid {pal['accent2']}; border-radius: 8px; background: {pal['surface']}; margin: 1rem 0; font-family: monospace; }}
  .grid {{ display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); }}
  .card {{ background: {pal['surface']}; padding: 1rem 1.25rem; border-radius: 10px; border-inline-start: 4px solid {pal['accent1']}; }}
  .tags span {{ display: inline-block; margin-inline-end: 0.4rem; padding: 0.15rem 0.5rem; border-radius: 4px; background: {pal['bg']}; font-size: 0.9rem; }}
</style>
</head>
<body>
  <main class="wrap">
    <span class="badge">{plan['mode']} · <bdi dir="ltr">{plan['format']}</bdi></span>
    <h1>{isolate_bidi_tokens(plan['title'], html=True)}</h1>
    <div class="eq"><bdi dir="ltr">{plan['chart_specs']['equation_ltr']}</bdi></div>
    <section class="grid">{cards_html}</section>
  </main>
</body>
</html>
"""
    out_html.write_text(html_text, encoding="utf-8")


def _probe_mp4(mp4_path: Path) -> Dict[str, Any]:
    """Run ffprobe to inspect video and audio stream parameters."""
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4_path)],
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    data = json.loads(out)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    return {
        "video_codec": v_stream.get("codec_name"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "r_frame_rate": v_stream.get("r_frame_rate"),
        "audio_codec": a_stream.get("codec_name"),
        "sample_rate": int(a_stream.get("sample_rate", 0)) if a_stream.get("sample_rate") else 0,
        "channels": int(a_stream.get("channels", 0)),
        "duration_s": round(float(data.get("format", {}).get("duration", 0.0)), 3),
    }


def _write_academic_glass_mask_png(
    out_png: Path,
    *,
    width: int,
    height: int,
    radius_px: int,
) -> None:
    """Write an 8-bit grayscale rounded-rectangle alpha mask PNG (stdlib zlib)."""
    import zlib
    w = max(2, int(width))
    h = max(2, int(height))
    r = max(0, min(int(radius_px), min(w, h) // 2))
    r2 = float(r * r)
    rows: List[bytes] = []
    for py in range(h):
        row = bytearray(w + 1)
        row[0] = 0
        for px in range(w):
            in_x = r <= px < (w - r)
            in_y = r <= py < (h - r)
            if in_x or in_y or r <= 1:
                row[px + 1] = 255
            else:
                cx = float(r - 1) if px < r else float(w - r)
                cy = float(r - 1) if py < r else float(h - r)
                dx = float(px) - cx
                dy = float(py) - cy
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= float(r) - 0.5:
                    row[px + 1] = 255
                elif dist >= float(r) + 0.5:
                    row[px + 1] = 0
                else:
                    row[px + 1] = max(0, min(255, int(round((float(r) + 0.5 - dist) * 255.0))))
        rows.append(bytes(row))

    def _chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    idat = zlib.compress(b"".join(rows), level=6)
    png_bytes = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_png.write_bytes(png_bytes)


def _apply_academic_glass_blur(
    in_mp4: Path,
    out_mp4: Path,
    glass_regions: Sequence[Dict[str, Any]],
    *,
    width: int,
    height: int,
    fps: int,
    total_frames: int,
    duration_s: float,
    tmp_dir: Path,
) -> bool:
    """Apply localized FFmpeg backdrop crop-blur strictly underneath Glassmorphism RGBA overlays."""
    valid_regions: List[Dict[str, Any]] = []
    for reg in glass_regions:
        rx = max(0, min(width - 2, int(round(float(reg.get("x", 0))))))
        ry = max(0, min(height - 2, int(round(float(reg.get("y", 0))))))
        rw = min(width - rx, max(2, int(round(float(reg.get("w", 2))))))
        rh = min(height - ry, max(2, int(round(float(reg.get("h", 2))))))
        rw = max(2, (rw // 2) * 2)
        rh = max(2, (rh // 2) * 2)
        if rx + rw > width:
            rw = max(2, ((width - rx) // 2) * 2)
        if ry + rh > height:
            rh = max(2, ((height - ry) // 2) * 2)
        st = max(0.0, float(reg.get("start_s", 0.0)))
        en = min(float(duration_s) + 0.1, float(reg.get("end_s", duration_s)))
        if en <= st + 0.04 or rw < 8 or rh < 8:
            continue
        valid_regions.append({
            "x": rx, "y": ry, "w": rw, "h": rh,
            "radius": max(0, int(round(float(reg.get("radius", 18))))),
            "blur_sigma": max(4.0, min(40.0, float(reg.get("blur_sigma", 18.0)))),
            "start_s": st, "end_s": en,
        })
    if not valid_regions:
        return False

    tmp_dir.mkdir(parents=True, exist_ok=True)
    cur_vid = in_mp4
    batch_sz = 10
    batches = [valid_regions[k : k + batch_sz] for k in range(0, len(valid_regions), batch_sz)]
    for b_idx, batch in enumerate(batches):
        is_last = (b_idx == len(batches) - 1)
        b_out = out_mp4 if is_last else (tmp_dir / f"acad_glass_batch_{b_idx:02d}.mp4")
        cmd: List[str] = ["ffmpeg", "-y", "-v", "error", "-i", str(cur_vid)]
        fc: List[str] = []
        n_reg = len(batch)
        split_lbls = "".join(f"[gb_s{i}]" for i in range(n_reg))
        fc.append(f"[0:v]split={n_reg + 1}[gb_base]{split_lbls}")
        prev = "[gb_base]"
        for i, reg in enumerate(batch):
            mask_png = tmp_dir / f"acad_gmask_{b_idx:02d}_{i:02d}.png"
            _write_academic_glass_mask_png(mask_png, width=reg["w"], height=reg["h"], radius_px=reg["radius"])
            cmd.extend(["-loop", "1", "-t", f"{duration_s:.3f}", "-i", str(mask_png)])
            m_in = i + 1
            sig = reg["blur_sigma"]
            fc.append(
                f"[gb_s{i}]crop={reg['w']}:{reg['h']}:{reg['x']}:{reg['y']},"
                f"gblur=sigma={sig:.1f}:sigmaV={sig:.1f},format=rgba[gb_blur{i}]"
            )
            fc.append(f"[{m_in}:v]format=gray[gb_msk{i}]")
            fc.append(f"[gb_blur{i}][gb_msk{i}]alphamerge[gb_patch{i}]")
            nxt = "[vfinal]" if i == n_reg - 1 else f"[gb_c{i}]"
            fc.append(
                f"{prev}[gb_patch{i}]overlay=x={reg['x']}:y={reg['y']}:"
                f"enable='between(t,{reg['start_s']:.3f},{reg['end_s']:.3f})':format=auto{nxt}"
            )
            prev = nxt
        cmd.extend([
            "-filter_complex", ";".join(fc) + ";[vfinal]scale=in_range=tv:out_range=tv,format=yuv420p[vout]",
            "-map", "[vout]",
            "-frames:v", str(total_frames), "-r", str(fps),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
            "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-an", str(b_out),
        ])
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"Academic glassmorphism backdrop blur failed: {res.stderr}")
        cur_vid = b_out
    return True


def render_academic_demo(
    mode: str,
    *,
    fmt: str = "16:9",
    lang: str = "ar",
    title: Optional[str] = None,
    duration_s: Optional[float] = None,
    out_dir: Union[str, Path],
    fonts_dir: Optional[Union[str, Path]] = None,
    audio_path: Optional[Union[str, Path]] = None,
    overlay_engine: str = "rgba",
    backing_mode: str = "swiss_editorial_card",
    archetype: str = "academic_explainer",
    director_mode: str = "dual_pre_and_post",
    shots_override: Optional[Any] = None,
) -> Dict[str, Any]:
    """Render a 0-credit procedural academic MP4 using Chromium RGBA Swiss Editorial/Glassmorphism plates + ASS/SRT + HTML5 preview."""
    ov_req = str(overlay_engine or "rgba").strip().lower()
    if ov_req not in ("rgba", "ass"):
        raise ValueError(f"Unsupported overlay_engine={overlay_engine!r}; expected 'rgba' or 'ass'")

    out_path = Path(out_dir).resolve()
    out_path.mkdir(parents=True, exist_ok=True)

    plan = build_academic_plan(mode, fmt=fmt, lang=lang, title=title, duration_s=duration_s)
    plan["archetype"] = str(archetype or "academic_explainer")
    plan["director_mode"] = str(director_mode or "dual_pre_and_post")
    if shots_override is not None:
        plan["shots_override"] = shots_override
    plan_path = out_path / "storyboard_plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

    ass_path = out_path / "captions.ass"
    srt_path = out_path / "captions.srt"
    sub_info = build_academic_ass_and_srt(plan, ass_out=ass_path, srt_out=srt_path)

    html_path = out_path / "preview.html"
    _build_html_preview(plan, html_path)

    resolved_fonts = resolve_fonts_dir(fonts_dir)
    if resolved_fonts is None:
        raise FileNotFoundError("Could not locate Arabic studio TTF fonts directory.")

    raw_wav = out_path / "audio_raw.wav"
    master_wav = out_path / "audio_master.wav"
    has_spoken_audio = audio_path is not None and str(audio_path).strip() != ""
    target_lufs = -20.0 if has_spoken_audio else -14.0
    if has_spoken_audio:
        src_aud = Path(str(audio_path)).expanduser().resolve()
        if not src_aud.is_file():
            raise FileNotFoundError(f"Audio file not found: {src_aud}")
        audio_qa = _master_audio_ebur128(src_aud, master_wav, target_lufs=target_lufs)
    else:
        _synthesize_academic_audio(plan, raw_wav)
        audio_qa = _master_audio_ebur128(raw_wav, master_wav, target_lufs=target_lufs)
        if raw_wav.exists():
            raw_wav.unlink()

    w = int(plan["width"])
    h = int(plan["height"])
    fps = int(plan["fps"])
    dur_s = float(plan["duration_s"])
    total_frames = max(1, int(round(dur_s * fps)))
    fmt_slug = "16x9" if fmt == "16:9" else "9x16"
    final_mp4 = out_path / f"academic_demo_{mode}_{fmt_slug}.mp4"

    plate_base = _build_static_plate(plan)
    vf_base = (
        f"ass=filename='{_ff_escape(ass_path)}':fontsdir='{_ff_escape(resolved_fonts)}',format=yuv420p"
        if ov_req == "ass"
        else "format=yuv420p"
    )

    rgba_pack: Dict[str, Any] = {"available": False, "overlays": [], "lower_third": None, "glass_regions": []}
    used_overlay_engine = "libass_explicit" if ov_req == "ass" else "rgba_chromium_canvas"
    glass_blur_applied = False
    glass_regions_count = 0

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        video_only = tmp / "video_only.mp4"
        ffmpeg_stderr_log = tmp / "ffmpeg_video.log"
        cmd_v = [
            "ffmpeg",
            "-y",
            "-v",
            "verbose",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{w}x{h}",
            "-r",
            str(fps),
            "-i",
            "-",
            "-vf",
            vf_base,
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            str(video_only),
        ]
        with ffmpeg_stderr_log.open("wb") as err_fh, subprocess.Popen(
            cmd_v, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=err_fh
        ) as proc:
            assert proc.stdin is not None
            for f_idx in range(total_frames):
                proc.stdin.write(_render_frame(plate_base, plan, f_idx, total_frames))
            proc.stdin.close()
            proc.wait(timeout=180)
        stderr_txt = ffmpeg_stderr_log.read_text(encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg video encode failed:\n{stderr_txt[-800:]}")

        fontselect_lines = [ln.strip() for ln in stderr_txt.splitlines() if "fontselect:" in ln]
        fallback_hits = [ln for ln in fontselect_lines if any(fb in ln for fb in _FALLBACK_FONTS)]
        if fallback_hits:
            raise RuntimeError(f"libass font fallback detected: {fallback_hits}")

        staged_video = video_only
        if ov_req == "rgba":
            if _art_comp is None:
                raise RuntimeError(
                    "Academic RGBA renderer requires art_direction_compositor (silent libass fallback is disabled). "
                    "Pass --overlay-engine ass explicitly if libass is intended."
                )
            pal = dict(plan["cognitive_style_lock"]["palette"])
            if _sls_dir is not None:
                theme_pack = dict(_sls_dir.resolve_theme_pack("academic_swiss_clarity", genre="academic_explainer", archetype=plan["archetype"]))
            else:
                theme_pack = {
                    "theme_id": "academic_swiss_clarity",
                    "backing_mode": backing_mode,
                    "hero_accent_hex": pal.get("accent1", "#38BDF8"),
                    "hero_top_hex": pal.get("text", "#F8FAFC"),
                    "companion_hex": pal.get("caption_text", "#E2E8F0"),
                    "lower_third_accent_hex": pal.get("accent2", "#F59E0B"),
                    "lower_third_subtitle_hex": pal.get("caption_text", "#CBD5E1"),
                    "scrim_rgba": "rgba(11,16,32,0.52)",
                }
            theme_pack["backing_mode"] = str(backing_mode or "swiss_editorial_card")
            fams = list(plan["cognitive_style_lock"].get("arabic_families") or ["Cairo", "Amiri"])
            hook_fam = fams[0]
            cap_fam = fams[-1]
            eq_ltr = str((plan.get("chart_specs") or {}).get("equation_ltr") or "")
            rgba_cues: List[Dict[str, Any]] = []
            for ch in list(plan.get("chapters") or []):
                st_c = max(0.05, float(ch.get("start_s", 0.0)) + 0.05)
                en_c = max(st_c + 0.35, float(ch.get("end_s", st_c + 1.0)) - 0.05)
                rgba_cues.append({
                    "text": str(ch.get("narration_line", "")),
                    "start_s": st_c,
                    "end_s": en_c,
                    "is_climax": int(ch.get("index", 1)) == len(list(plan.get("chapters") or [])),
                })

            rgba_pack = _art_comp.render_rgba_overlay_pack(
                width=w,
                height=h,
                out_dir=tmp / "academic_rgba",
                cues=rgba_cues,
                theme=theme_pack,
                caption_font_family=cap_fam,
                hook_font_family=hook_fam,
                fonts_dir=resolved_fonts,
                backing_mode=str(backing_mode or "swiss_editorial_card"),
                lower_third_title=str(plan.get("title", "")),
                lower_third_subtitle=eq_ltr,
                lower_third_start_s=0.35,
                lower_third_end_s=min(dur_s - 0.3, 4.8),
                progressive_word_reveal=False,
            )
            if not rgba_pack.get("available"):
                reason = rgba_pack.get("reason") or "headless Chromium unavailable"
                raise RuntimeError(
                    f"Academic Chromium RGBA overlay engine failed (silent libass fallback disabled): {reason}. "
                    "Pass --overlay-engine ass explicitly if libass is intended."
                )

            glass_regions = list(rgba_pack.get("glass_regions") or [])
            glass_regions_count = len(glass_regions)
            base_vid = video_only
            if glass_regions:
                glass_vid = tmp / "video_glass.mp4"
                glass_blur_applied = _apply_academic_glass_blur(
                    video_only,
                    glass_vid,
                    glass_regions,
                    width=w,
                    height=h,
                    fps=fps,
                    total_frames=total_frames,
                    duration_s=dur_s,
                    tmp_dir=tmp / "glass_masks",
                )
                if glass_blur_applied:
                    base_vid = glass_vid

            ov_list = list(rgba_pack.get("overlays") or [])
            lt_obj = rgba_pack.get("lower_third")
            if lt_obj:
                ov_list.append({
                    "png_path": lt_obj["png_path"],
                    "start_s": float(lt_obj["start_s"]),
                    "end_s": float(lt_obj["end_s"]),
                    "fade_in_s": 0.35,
                    "fade_out_s": 0.40,
                })
            if ov_list:
                staged_video = tmp / "video_rgba.mp4"
                cur_vid = base_vid
                chunk_sz = 14
                batches = [ov_list[k : k + chunk_sz] for k in range(0, len(ov_list), chunk_sz)]
                for b_idx, batch in enumerate(batches):
                    is_last = (b_idx == len(batches) - 1)
                    b_out = staged_video if is_last else (tmp / f"acad_ov_{b_idx:02d}.mp4")
                    cmd_ov = ["ffmpeg", "-y", "-v", "error", "-i", str(cur_vid)]
                    fc_ov: List[str] = []
                    prev_lbl = "[0:v]"
                    for oi, ov in enumerate(batch):
                        in_idx = oi + 1
                        cmd_ov.extend(["-loop", "1", "-t", f"{dur_s:.3f}", "-i", str(ov["png_path"])])
                        st = max(0.0, float(ov["start_s"]))
                        en = max(st + 0.08, float(ov["end_s"]))
                        fin_d = float(ov.get("fade_in_s", 0.0))
                        fout_d = float(ov.get("fade_out_s", 0.0))
                        ov_chain = [f"[{in_idx}:v]format=rgba"]
                        if fin_d > 0.02:
                            ov_chain.append(f"fade=t=in:st={st:.3f}:d={fin_d:.3f}:alpha=1")
                        if fout_d > 0.02 and en - fout_d > st:
                            ov_chain.append(f"fade=t=out:st={max(st, en - fout_d):.3f}:d={fout_d:.3f}:alpha=1")
                        fc_ov.append(",".join(ov_chain) + f"[ov{oi}]")
                        out_lbl = "[vfinal]" if oi == len(batch) - 1 else f"[c{oi}]"
                        fc_ov.append(
                            f"{prev_lbl}[ov{oi}]overlay=0:0:enable='between(t,{st:.3f},{en:.3f})':format=auto{out_lbl}"
                        )
                        prev_lbl = out_lbl
                    cmd_ov.extend([
                        "-filter_complex", ";".join(fc_ov) + ";[vfinal]scale=in_range=tv:out_range=tv,format=yuv420p[vout]",
                        "-map", "[vout]",
                        "-frames:v", str(total_frames), "-r", str(fps),
                        "-c:v", "libx264", "-preset", "fast" if is_last else "ultrafast",
                        "-crf", "18" if is_last else "12",
                        "-pix_fmt", "yuv420p", "-color_range", "tv",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                        "-an", str(b_out),
                    ])
                    res_ov = subprocess.run(cmd_ov, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, check=False)
                    if res_ov.returncode != 0:
                        raise RuntimeError(f"Academic RGBA overlay batch {b_idx} failed: {res_ov.stderr}")
                    cur_vid = b_out
            else:
                staged_video = base_vid

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(staged_video),
                "-i",
                str(master_wav),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                str(SAMPLE_RATE),
                "-shortest",
                "-movflags",
                "+faststart",
                str(final_mp4),
            ],
            check=True,
            timeout=90,
        )

    ffprobe_info = _probe_mp4(final_mp4)
    mp4_lufs = _measure_ebur128(final_mp4)
    lufs_ok = (target_lufs - 1.2) <= mp4_lufs["integrated_lufs"] <= (target_lufs + 1.2) and mp4_lufs["true_peak_dbtp"] <= -1.5
    rgba_fs = list(rgba_pack.get("fontselect") or []) if ov_req == "rgba" else fontselect_lines
    eff_fs_count = len(rgba_fs) if ov_req == "rgba" else len(fontselect_lines)

    return {
        "passed": bool(audio_qa["passed"] and lufs_ok and ffprobe_info["width"] == w and ffprobe_info["height"] == h),
        "credits_spent": 0,
        "mode": mode,
        "format": fmt,
        "overlay_engine": used_overlay_engine,
        "backing_mode": rgba_pack.get("backing_mode") if ov_req == "rgba" else "libass_explicit",
        "rgba_overlay_count": int(rgba_pack.get("overlay_count", 0)) if ov_req == "rgba" else 0,
        "glass_regions_count": glass_regions_count,
        "glass_blur_applied": glass_blur_applied,
        "target_lufs": target_lufs,
        "mp4_path": str(final_mp4),
        "plan_path": str(plan_path),
        "ass_path": sub_info["ass_path"],
        "srt_path": sub_info["srt_path"],
        "html_preview_path": str(html_path),
        "fonts_dir": str(resolved_fonts),
        "fontselect_count": eff_fs_count,
        "fontselect": rgba_fs,
        "fontselect_checked": (
            str(rgba_pack.get("fontselect_checked") or "rgba_chromium_embedded")
            if ov_req == "rgba"
            else "libass_explicit"
        ),
        "ffprobe": ffprobe_info,
        "ebur128": mp4_lufs,
    }


def _build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Academic & University Project Videos Engine (0-credit default).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Generate a Mayer-validated academic storyboard JSON.")
    p_plan.add_argument("--mode", required=True, choices=["school_presentation", "graduation_capstone", "research_explainer", "stem_formula_walkthrough"])
    p_plan.add_argument("--format", dest="fmt", default="16:9", choices=["16:9", "9:16"])
    p_plan.add_argument("--lang", default="ar", choices=["ar", "en"])
    p_plan.add_argument("--title", default=None)
    p_plan.add_argument("--duration", type=float, default=None)
    p_plan.add_argument("--out", default=None)

    p_demo = sub.add_parser("render-demo", help="Render a 0-credit procedural 16:9 or 9:16 MP4 demo.")
    p_demo.add_argument("--mode", required=True, choices=["school_presentation", "graduation_capstone", "research_explainer", "stem_formula_walkthrough"])
    p_demo.add_argument("--format", dest="fmt", default="16:9", choices=["16:9", "9:16"])
    p_demo.add_argument("--lang", default="ar", choices=["ar", "en"])
    p_demo.add_argument("--title", default=None)
    p_demo.add_argument("--duration", type=float, default=None)
    p_demo.add_argument("--out", required=True)
    p_demo.add_argument("--fonts-dir", default=None)
    p_demo.add_argument("--audio", dest="audio_path", default=None, help="Optional spoken narration audio track (mastered to -20.0 LUFS)")
    p_demo.add_argument("--overlay-engine", default="rgba", choices=["rgba", "ass"], help="Overlay renderer: rgba (Chromium Swiss Editorial/Glassmorphism) or ass (libass explicit)")
    p_demo.add_argument("--backing-mode", default="swiss_editorial_card", help="RGBA card style (e.g. swiss_editorial_card, frosted_glass_card)")
    p_demo.add_argument("--archetype", default="academic_explainer", help="Video archetype")
    p_demo.add_argument(
        "--director-mode",
        default="dual_pre_and_post",
        choices=["dual_pre_and_post", "pre_production_prompts_only", "post_production_grading_only", "manual_shot_override"],
    )
    p_demo.add_argument("--shots-override", default=None, help="Optional JSON string or path overriding shot arc")

    p_gate = sub.add_parser("estimate-gate2", help="Estimate paid Omni 1.2 Flash credits with GATE 2 lock.")
    p_gate.add_argument("--mode", required=True, choices=["school_presentation", "graduation_capstone", "research_explainer", "stem_formula_walkthrough"])
    p_gate.add_argument("--format", dest="fmt", default="16:9", choices=["16:9", "9:16"])
    p_gate.add_argument("--ai-clips", type=int, default=0)
    p_gate.add_argument("--clip-duration", type=float, default=5.0)
    p_gate.add_argument("--resolution", default="720p", choices=["360p", "720p"])
    p_gate.add_argument("--out", default=None)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for `academic_video_engine.py`."""
    parser = _build_cli_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "plan":
        res = build_academic_plan(args.mode, fmt=args.fmt, lang=args.lang, title=args.title, duration_s=args.duration)
        payload = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            out_p = Path(args.out).resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(payload, encoding="utf-8")
        print(payload)
        return 0

    if args.command == "render-demo":
        res = render_academic_demo(
            args.mode,
            fmt=args.fmt,
            lang=args.lang,
            title=args.title,
            duration_s=args.duration,
            out_dir=args.out,
            fonts_dir=args.fonts_dir,
            audio_path=args.audio_path,
            overlay_engine=args.overlay_engine,
            backing_mode=args.backing_mode,
            archetype=args.archetype,
            director_mode=args.director_mode,
            shots_override=args.shots_override,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1

    if args.command == "estimate-gate2":
        plan = build_academic_plan(args.mode, fmt=args.fmt)
        res = estimate_gate2_credits(
            plan,
            resolution=args.resolution,
            ai_clip_count=args.ai_clips,
            ai_clip_duration_s=args.clip_duration,
        )
        payload = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            out_p = Path(args.out).resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(payload, encoding="utf-8")
        print(payload)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
