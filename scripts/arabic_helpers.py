#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Arabic Broadcast Linguistics, Kashida Engine, Remotion v4.0.551 ZWJ Letter Splitter,
Video-First Layout Validator, Lip-Sync Phraser, and Slash Macro Resolver for CineFlow AI Studio.
"""

from __future__ import annotations

import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio_config import (  # noqa: E402
    DIALECT_LEXICON,
    ECOSYSTEM_EXTENDED_TOOLS_REGISTRY,
    KASHIDA_PROTECTED_WORDS,
    MACRO_DICTIONARY,
    MAX_WORDS_PER_SECOND_AR,
    NON_CONNECTING_ARABIC_LETTERS,
    VIDEO_LAYOUT_MAX_FOCAL_POINTS_PER_SCENE,
    VIDEO_LAYOUT_MIN_HEADLINE_PX,
    VIDEO_LAYOUT_MIN_SUPPORTING_PX,
    VIDEO_LAYOUT_SAFE_MARGIN_X_PX,
    VIDEO_LAYOUT_SAFE_MARGIN_Y_PX,
)

HARAKAT_CHARS: Set[str] = set("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670")
ARABIC_BASE_RE = re.compile(r"[\u0621-\u063A\u0641-\u064A]")
_RTL_WORD_RE = re.compile(r"[\u0591-\u07FF\uFB1D-\uFDFD\uFE70-\uFEFC]")
_HARAKAT_EXT_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
_ARABIC_EXT_BASE_RE = re.compile(r"[\u0621-\u064A\u066E-\u066F\u0671-\u06D3\u06F0-\u06FC]")
_RIGHT_JOIN_ONLY_SET: Set[str] = set("اأإآدذرزوؤةءٱ")
_ALEF_WITH_LAM_SET: Set[str] = set("اأإآٱ")
_ZWJ: str = "\u200D"


def detect_arabic_dialect_with_confidence(text: str) -> Dict[str, Any]:
    """
    Detects the Arabic or regional dialect with confidence score and matched markers.
    Returns dialect='UNKNOWN (غير معروف)' and confidence=0.0 when text is empty, non-Arabic, or unmatched.
    """
    raw = str(text or "").strip()
    if not raw or not ARABIC_BASE_RE.search(raw):
        return {"dialect": "UNKNOWN (غير معروف)", "confidence": 0.0, "matched_markers": []}

    label_map = {
        "GULF_KHALEEJI": "GULF_KHALEEJI (اللهجة الخليجية العامية)",
        "SAUDI_HIJAZI": "SAUDI_HIJAZI (اللهجة الحجازية)",
        "SAUDI_NAJDI": "SAUDI_KHALEEJI (اللهجة النجدية / الخليجية)",
        "IRAQI": "IRAQI (اللهجة العراقية)",
        "KUWAITI": "KUWAITI_GULF (اللهجة الكويتية / الخليجية)",
        "EMIRATI": "EMIRATI_GULF (اللهجة الإماراتية)",
        "LEVANTINE": "LEVANTINE (اللهجة الشامية)",
        "EGYPTIAN": "EGYPTIAN (اللهجة المصرية)",
        "MSA": "MSA (العربية الفصحى العصرية)",
    }

    best_code = ""
    best_matches: List[str] = []
    for code in (
        "GULF_KHALEEJI",
        "SAUDI_HIJAZI",
        "SAUDI_NAJDI",
        "IRAQI",
        "KUWAITI",
        "EMIRATI",
        "LEVANTINE",
        "EGYPTIAN",
    ):
        matches = [m for m in DIALECT_LEXICON[code] if re.search(rf"(?<!\w){re.escape(m)}(?!\w)", raw)]
        if len(matches) > len(best_matches):
            best_code = code
            best_matches = matches

    if best_code:
        conf = min(0.98, round(0.65 + 0.12 * len(best_matches), 2))
        return {
            "dialect": label_map[best_code],
            "confidence": conf,
            "matched_markers": best_matches,
        }

    if re.search(r"(?<!\w)(الحين|تبي|عشان|اللي)(?!\w)", raw):
        return {
            "dialect": "KHALEEJI_GENERAL (اللهجة الخليجية البيضاء)",
            "confidence": 0.72,
            "matched_markers": ["خليجي عام"],
        }

    msa_matches = [m for m in DIALECT_LEXICON["MSA"] if re.search(rf"(?<!\w){re.escape(m)}(?!\w)", raw)]
    if msa_matches or re.search(r"[\u064B-\u0650]", raw):
        conf = min(0.95, round(0.60 + 0.10 * max(1, len(msa_matches)), 2))
        return {
            "dialect": label_map["MSA"],
            "confidence": conf,
            "matched_markers": msa_matches or ["تشكيل فصيح"],
        }

    return {"dialect": "UNKNOWN (غير معروف)", "confidence": 0.0, "matched_markers": []}


def detect_arabic_dialect(text: str) -> str:
    """Detect the specific Arabic or regional dialect from natural text or dialogue."""
    return str(detect_arabic_dialect_with_confidence(text)["dialect"])


def apply_safe_arabic_kashida(word: str, count: int = 3) -> str:
    """
    Insert Kashida (ـ) safely after the last valid connecting Arabic base letter,
    respecting Harakat/Tashkeel, protecting sacred/frozen words ('الله', 'لا', etc.),
    and never breaking non-connecting letters.
    """
    clean = str(word or "").strip()
    if len(clean) < 2:
        return clean

    stripped_unvocalized = re.sub(r"[\u064B-\u0652\u0670ـ]", "", clean)
    if stripped_unvocalized in KASHIDA_PROTECTED_WORDS:
        return clean

    clusters: List[str] = []
    for ch in clean:
        if ch in HARAKAT_CHARS and clusters:
            clusters[-1] += ch
        else:
            clusters.append(ch)

    if len(clusters) < 2:
        return clean

    valid_idx = -1
    for i in range(len(clusters) - 1):
        base_char = clusters[i][0]
        next_base = clusters[i + 1][0]
        if base_char == "ل" and next_base in {"ا", "أ", "إ", "آ"}:
            continue
        if base_char == "ل" and next_base == "ل" and i + 2 < len(clusters) and clusters[i + 2][0] == "ه":
            continue
        if base_char not in NON_CONNECTING_ARABIC_LETTERS and "\u0621" <= base_char <= "\u064a":
            valid_idx = i

    if valid_idx == -1:
        return clean

    kashida_bar = "ـ" * max(1, count)
    clusters[valid_idx] = clusters[valid_idx] + kashida_bar
    return "".join(clusters)


def is_rtl_text(text: str) -> bool:
    """
    Detect whether a string should use dir='rtl' by checking whether the majority
    of whitespace-delimited words contain RTL characters (remotion-markup/arabic-text.md).
    """
    words = [w for w in str(text or "").strip().split() if w]
    if not words:
        return True
    rtl_count = sum(1 for w in words if _RTL_WORD_RE.search(w))
    return rtl_count > (len(words) / 2.0)


def split_arabic_letters_zwj(word: str) -> List[str]:
    """
    Official Remotion v4.0.551 per-letter Arabic splitter (`remotion-markup/arabic-text.md`):
    - Attaches Harakat/Tashkeel marks to their base letter
    - Keeps Lam-Alef ligatures (لا، لأ، لإ، لآ، لٱ) as a single indivisible unit
    - Keeps consecutive non-Arabic characters (digits/Latin runs like '2026', 'iOS') together
    - Injects U+200D Zero-Width Joiners (ZWJ) before/after connected Arabic letters so
      isolated <span> elements preserve initial/medial/final contextual shaping.
    """
    clusters: List[Dict[str, str]] = []
    for ch in str(word or ""):
        if _HARAKAT_EXT_RE.match(ch) and clusters:
            clusters[-1]["marks"] += ch
        else:
            clusters.append({"base": ch, "marks": ""})

    units: List[Dict[str, Any]] = []
    i = 0
    while i < len(clusters):
        c = clusters[i]
        if c["base"] == "ل" and (i + 1) < len(clusters) and clusters[i + 1]["base"] in _ALEF_WITH_LAM_SET:
            nxt = clusters[i + 1]
            units.append({
                "text": c["base"] + c["marks"] + nxt["base"] + nxt["marks"],
                "first_base": c["base"],
                "last_base": nxt["base"],
                "is_arabic": True,
            })
            i += 2
            continue
        if _ARABIC_EXT_BASE_RE.match(c["base"]):
            units.append({
                "text": c["base"] + c["marks"],
                "first_base": c["base"],
                "last_base": c["base"],
                "is_arabic": True,
            })
        elif units and not units[-1]["is_arabic"]:
            units[-1]["text"] += c["base"] + c["marks"]
        else:
            units.append({
                "text": c["base"] + c["marks"],
                "first_base": c["base"],
                "last_base": c["base"],
                "is_arabic": False,
            })
        i += 1

    def _joins_right(unit: Dict[str, Any]) -> bool:
        return bool(unit["is_arabic"] and unit["first_base"] != "ء")

    def _joins_left(unit: Dict[str, Any]) -> bool:
        return bool(unit["is_arabic"] and unit["last_base"] not in _RIGHT_JOIN_ONLY_SET)

    result: List[str] = []
    for idx, unit in enumerate(units):
        prev_u = units[idx - 1] if idx > 0 else None
        next_u = units[idx + 1] if (idx + 1) < len(units) else None
        prefix = _ZWJ if (prev_u and _joins_left(prev_u) and _joins_right(unit)) else ""
        suffix = _ZWJ if (next_u and _joins_left(unit) and _joins_right(next_u)) else ""
        result.append(f"{prefix}{unit['text']}{suffix}")
    return result


def validate_video_first_layout(
    headline_px: int,
    supporting_px: int,
    margin_x_px: int = VIDEO_LAYOUT_SAFE_MARGIN_X_PX,
    margin_y_px: int = VIDEO_LAYOUT_SAFE_MARGIN_Y_PX,
    focal_points_per_scene: int = VIDEO_LAYOUT_MAX_FOCAL_POINTS_PER_SCENE,
    width: int = 1080,
) -> Dict[str, Any]:
    """
    Validate scene typography & layout against Remotion v4.0.551 `remotion-create/video-layout.md`:
    - 'You are designing a video, not a webpage.'
    - One primary focal point per scene (`focal_points_per_scene <= 1`).
    - Minimum font sizes scaled to composition width (for 1080px: Headline >= 84px, Supporting >= 44px).
    - Safe area margins >= 80px horizontal and >= 100px vertical (scaled to width).
    """
    scale = max(0.5, float(width) / 1080.0)
    min_headline = round(VIDEO_LAYOUT_MIN_HEADLINE_PX * scale)
    min_support = round(VIDEO_LAYOUT_MIN_SUPPORTING_PX * scale)
    min_margin_x = round(VIDEO_LAYOUT_SAFE_MARGIN_X_PX * scale)
    min_margin_y = round(VIDEO_LAYOUT_SAFE_MARGIN_Y_PX * scale)

    errors: List[str] = []
    if headline_px < min_headline:
        errors.append(
            f"Video-First Layout violation: Main headline ({headline_px}px) is below minimum "
            f"{min_headline}px for {width}px-wide video."
        )
    if supporting_px < min_support:
        errors.append(
            f"Video-First Layout violation: Supporting text ({supporting_px}px) is below minimum "
            f"{min_support}px for {width}px-wide video."
        )
    if margin_x_px < min_margin_x:
        errors.append(
            f"Video-First Layout violation: Horizontal safe margin ({margin_x_px}px) is below minimum {min_margin_x}px."
        )
    if margin_y_px < min_margin_y:
        errors.append(
            f"Video-First Layout violation: Vertical safe margin ({margin_y_px}px) is below minimum {min_margin_y}px."
        )
    if focal_points_per_scene > VIDEO_LAYOUT_MAX_FOCAL_POINTS_PER_SCENE:
        errors.append(
            f"Video-First Layout violation: Scene has {focal_points_per_scene} competing focal points "
            "(must be 1 primary focal point, not a webpage dashboard)."
        )
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "thresholds": {
            "min_headline_px": min_headline,
            "min_supporting_px": min_support,
            "min_margin_x_px": min_margin_x,
            "min_margin_y_px": min_margin_y,
            "max_focal_points_per_scene": VIDEO_LAYOUT_MAX_FOCAL_POINTS_PER_SCENE,
        },
    }


def generate_keyword_variants(keyword: str) -> List[str]:
    """
    Generate comprehensive Arabic orthographic variants for comment-keyword DM matching:
    - Initial/medial hamza (أ/إ/آ <-> ا)
    - Carrier hamza (ؤ -> و, ئ -> ي)
    - Final taa marbuta (ة <-> ه)
    - Final alef maqsura / yaa (ى <-> ي)
    """
    base = str(keyword or "").strip()
    if not base:
        return ["تفاصيل"]

    seeds: Set[str] = {base}
    for item in list(seeds):
        seeds.add(item.replace("ؤ", "و"))
        seeds.add(item.replace("ئ", "ي"))
        seeds.add(item.replace("ؤ", "و").replace("ئ", "ي"))

    for item in list(seeds):
        seeds.add(re.sub(r"[أإآ]", "ا", item))

    for item in list(seeds):
        if item.endswith("ة"):
            seeds.add(item[:-1] + "ه")
        elif item.endswith("ه"):
            seeds.add(item[:-1] + "ة")

    for item in list(seeds):
        if item.endswith("ى"):
            seeds.add(item[:-1] + "ي")
        elif item.endswith("ي"):
            seeds.add(item[:-1] + "ى")

    return sorted(seeds)


def optimize_arabic_lip_sync(raw_dialogue: str, duration_seconds: int) -> str:
    """
    Enforce the Audio-Math Law (Words <= Duration * 2.5 per shot) and split Arabic dialogue
    into crisp 4-word breath clauses separated by `.. [0.3s breath pause]`.
    """
    if not isinstance(duration_seconds, (int, float)) or isinstance(duration_seconds, bool) or duration_seconds <= 0:
        raise ValueError(f"duration_seconds must be > 0, got {duration_seconds!r}")

    if not raw_dialogue or not raw_dialogue.strip():
        return "[No Spoken Dialogue - Visual & SFX Driven]"

    all_words = [w for w in raw_dialogue.strip().split() if w]
    max_words_per_shot = max(1, math.floor(duration_seconds * MAX_WORDS_PER_SECOND_AR))

    shot_strings: List[str] = []
    for shot_start in range(0, len(all_words), max_words_per_shot):
        shot_slice = all_words[shot_start : shot_start + max_words_per_shot]
        clauses: List[str] = []
        for idx in range(0, len(shot_slice), 4):
            clauses.append(" ".join(shot_slice[idx : idx + 4]))
        shot_strings.append(" .. [0.3s breath pause] ".join(clauses))

    return " || [SHOT_SPLIT] || ".join(shot_strings)


def auto_vocalize_arabic_for_tts(text: str) -> str:
    """
    Deterministically vocalizes an Arabic dialogue string for broadcast TTS (`dialogue_tts_ar`)
    while strictly respecting author-supplied grammatical Arabic Tashkeel:
    - If >= 35% of Arabic base letters already carry explicit harakat, preserve every author
      vowel/shadda intact (never injecting heuristic Fathas onto long-vowel madd letters `ا/و/ي`
      or silent consonants) and soften `ة -> هْ` strictly at clause/sentence pause boundaries so
      Construct-State Idafa (`مَدِينَةِ الْفُنُونْ`) stays grammatically intact.
    - If < 35% (unvocalized raw text), apply deterministic fallback vocalization (`>= 80%`
      marked base letters) with pause-final `ة -> هْ` and dagger alif (`\\u0670`) normalization.
    """
    clean = str(text or "").replace("\u0670", "\u064e").strip()
    if not clean or clean.startswith("["):
        return ""

    clean = clean.replace("|| [SHOT_SPLIT] ||", " ، ").replace("[0.3s breath pause]", "").replace("..", "،")
    tokens = [t for t in clean.split() if t]

    base_cnt = 0
    marked_cnt = 0
    clean_chars = list(clean)
    for idx_c, ch_c in enumerate(clean_chars):
        if ARABIC_BASE_RE.match(ch_c):
            base_cnt += 1
            nxt_c = clean_chars[idx_c + 1] if idx_c + 1 < len(clean_chars) else ""
            if nxt_c in HARAKAT_CHARS:
                marked_cnt += 1
    already_grammatically_vocalized = bool(base_cnt > 0 and (marked_cnt / float(base_cnt)) >= 0.35)

    vocalized_tokens: List[str] = []
    for tok_idx, tok in enumerate(tokens):
        if re.fullmatch(r"[،.؛!؟…\"'()\[\]:-]+", tok):
            vocalized_tokens.append(tok)
            continue

        m_punc = re.match(r"^(.*?)([،.؛!؟…\"')\]»]*)$", tok)
        core = m_punc.group(1) if m_punc else tok
        trail = m_punc.group(2) if m_punc else ""

        if already_grammatically_vocalized:
            is_pause = bool(re.search(r"[،.؛!؟…]", trail)) or (tok_idx == len(tokens) - 1)
            if is_pause:
                core = re.sub(r"ة[\u064B-\u0652\u0651]*$", "هْ", core)
            vocalized_tokens.append(core + trail)
            continue

        core = re.sub(r"ة[\u064B-\u0652\u0651]*$", "هْ", core)

        out_chars: List[str] = []
        chars = list(core)
        for i, ch in enumerate(chars):
            out_chars.append(ch)
            if not ARABIC_BASE_RE.match(ch):
                continue
            next_ch = chars[i + 1] if i + 1 < len(chars) else ""
            if next_ch in HARAKAT_CHARS:
                continue
            if i == 0 and ch == "ا" and len(chars) >= 2 and chars[1] == "ل":
                continue
            if i == len(chars) - 1:
                out_chars.append("\u0652")
            else:
                out_chars.append("\u064e")
        vocalized_tokens.append("".join(out_chars) + trail)

    return " ".join(vocalized_tokens)


def resolve_slash_macros(idea: str) -> List[str]:
    """Extract and expand all slash macros found in the user's idea string."""
    lowered = str(idea or "").lower()
    expanded: List[str] = []
    for macro, description in MACRO_DICTIONARY.items():
        if macro in lowered:
            expanded.append(description)
    if not expanded:
        expanded.append(
            "smooth physical camera dolly push-in, 35mm anamorphic prime lens, volumetric cinematic lighting"
        )
    return expanded


def _partition_even(items: List[Any], parts: int) -> List[List[Any]]:
    """
    Balanced word partitioning (`even(ws, n)` from B Studio `Captions.tsx` Rule 76).
    Splits `items` into `parts` contiguous slices of nearly equal size so no single
    orphan word is left alone on a line or caption card.
    """
    total = len(items)
    if parts <= 1 or total <= 1:
        return [items] if items else []
    parts = min(parts, total)
    out: List[List[Any]] = []
    for idx in range(parts):
        start_i = int(round(idx * total / parts))
        end_i = int(round((idx + 1) * total / parts))
        if end_i > start_i:
            out.append(items[start_i:end_i])
    return out


def split_caption_cards_balanced(
    words: List[Dict[str, Any]],
    max_chars_per_line: int = 24,
    max_lines: int = 2,
) -> List[Dict[str, Any]]:
    """
    Implements B Studio Rule 76 (`Captions.tsx`):
    - Maximum `max_lines` (default 2) lines per caption card.
    - If a sentence wraps to > `max_lines`, splits it into `ceil(lines / max_lines)` cards
      with balanced word counts (`_partition_even`) so no orphan single-word card is produced.
    - Inside each card, balances words across at most 2 lines and enforces
      `pre_spoken_css = "visibility:hidden"` so the card bounding box never jumps as words reveal.
    """
    if not words:
        return []

    normalized: List[Dict[str, Any]] = []
    for idx, item in enumerate(words):
        if isinstance(item, dict):
            text = str(item.get("t", item.get("word", ""))).strip()
            start_s = float(item.get("s", item.get("start", idx * 0.35)))
            end_s = float(item.get("e", item.get("end", start_s + 0.32)))
            hi = bool(item.get("hi", False))
        else:
            text = str(item).strip()
            start_s = round(idx * 0.35, 3)
            end_s = round(start_s + 0.32, 3)
            hi = False
        if text:
            normalized.append({"t": text, "s": start_s, "e": end_s, "hi": hi})

    if not normalized:
        return []

    total_chars = sum(len(w["t"]) + 1 for w in normalized) - 1
    estimated_lines = max(1, (total_chars + max_chars_per_line - 1) // max(1, max_chars_per_line))
    num_cards = max(1, (estimated_lines + max_lines - 1) // max(1, max_lines))

    card_slices = _partition_even(normalized, num_cards)
    cards: List[Dict[str, Any]] = []
    for card_words in card_slices:
        card_chars = sum(len(w["t"]) + 1 for w in card_words) - 1
        line_count = 2 if (card_chars > max_chars_per_line and len(card_words) >= 2) else 1
        lines = _partition_even(card_words, line_count)
        cards.append(
            {
                "s": card_words[0]["s"],
                "e": card_words[-1]["e"],
                "w": card_words,
                "lines": [[w["t"] for w in ln] for ln in lines],
                "line_count": len(lines),
                "max_lines_enforced": max_lines,
                "pre_spoken_css": "visibility:hidden",
                "has_orphan_word_card": len(card_words) == 1 and len(normalized) > 1,
            }
        )
    return cards


_ARABIC_DIALECT_LABELS: Dict[str, str] = {
    "msa": "بالعربية الفصحى",
    "fusha": "بالعربية الفصحى",
    "modern standard": "بالعربية الفصحى",
    "najd": "باللهجة النجدية",
    "hijaz": "باللهجة الحجازية",
    "sharq": "باللهجة الشرقية",
    "saudi": "باللهجة السعودية",
    "kuwait": "باللهجة الكويتية",
    "qatar": "باللهجة القطرية",
    "emirat": "باللهجة الإماراتية",
    "uae": "باللهجة الإماراتية",
    "oman": "باللهجة العمانية",
    "iraq": "باللهجة العراقية",
    "levant": "باللهجة الشامية",
    "shami": "باللهجة الشامية",
    "syria": "باللهجة السورية",
    "leban": "باللهجة اللبنانية",
    "jordan": "باللهجة الأردنية",
    "egypt": "باللهجة المصرية",
    "maghreb": "باللهجة المغاربية",
    "morocc": "باللهجة المغربية",
    "khaleej": "باللهجة الخليجية",
    "gulf": "باللهجة الخليجية",
}


def _soften_non_construct_gulf_taa_marbuta(text: str) -> str:
    """Convert non-construct Taa-Marbuta (`ة`) to spoken `ه` for colloquial Arabic video G2P.

    Prevents multimodal LLMs (`Omni 1.2 Flash` / `Veo 3.1`) from applying Fusha Wasl case-endings
    (e.g. misreading `رتّب الغرفة بسرعة` as `al-ghurfati`), while preserving genuine Construct-State
    (`Idafa`) `ة` when an indefinite noun directly precedes an `الـ`-definite noun (e.g. `إدارة المشروع`).
    """
    tokens = text.split(" ")
    out_tokens: List[str] = []
    _tok_re = re.compile(r"^([^\w\u0621-\u065F\u0670-\u06D3\u06D5-\u06FF]*)(.*?)([^\w\u0621-\u065F\u0670-\u06D3\u06D5-\u06FF]*)$")
    for idx, tok in enumerate(tokens):
        m = _tok_re.match(tok)
        if not m:
            out_tokens.append(tok)
            continue
        lead_p, core, trail_p = m.group(1), m.group(2), m.group(3)
        if core.endswith("ة"):
            is_definite = core.startswith(("ال", "وال", "بال", "كال", "فال", "لل"))
            has_pause_punct = bool(trail_p)
            next_core = ""
            if idx + 1 < len(tokens):
                nm = _tok_re.match(tokens[idx + 1])
                next_core = nm.group(2) if nm else tokens[idx + 1]
            # Keep ة ONLY if indefinite noun with no trailing punctuation is directly followed by an الـ noun (Idafa)
            is_idafa_before_al = (not is_definite) and (not has_pause_punct) and next_core.startswith("ال")
            if not is_idafa_before_al:
                core = core[:-1] + "ه"
        out_tokens.append(f"{lead_p}{core}{trail_p}")
    return " ".join(out_tokens)


_GULF_IMPERATIVE_STEM_VOWEL_LOCKS: Tuple[Tuple[str, str], ...] = (
    ("وگّف", "وَگِّف"),
    ("وگف", "وَگِّف"),
    ("وقّف", "وَقِّف"),
    ("رتّب", "رَتِّب"),
    ("كمّل", "كَمِّل"),
    ("سكّر", "سَكِّر"),
    ("ثبّت", "ثَبِّت"),
    ("طفّ", "طَفِّ"),
    ("غطّ", "غَطِّ"),
)


def _preserve_stem_vowels_for_omni_flash(raw_text: str) -> str:
    """Preserve internal stem vowels + Shadda while stripping only tanween, tatweel, and word-final I'rab case vowels."""
    preserved = re.sub(r"[\u0640\u064B-\u064D\u0670]", "", raw_text)
    # Strip word-final short case vowels on Taa-Marbuta / Ha before whitespace or punctuation
    preserved = re.sub(r"(?<=[ةه])[\u064E-\u0650](?=\s|$|[،.؟!\":»”])", "", preserved)
    preserved = re.sub(r"\s+", " ", preserved).strip()
    preserved = _soften_non_construct_gulf_taa_marbuta(preserved)
    for bare_tok, vocal_tok in _GULF_IMPERATIVE_STEM_VOWEL_LOCKS:
        preserved = re.sub(rf"(?<!\w)([وف]?){re.escape(bare_tok)}(?!\w)", rf"\1{vocal_tok}", preserved)
    return preserved


def format_omni_flash_dialect_dialogue(
    dialogue_ar: str,
    dialect: str = "Gulf Arabic",
    voice_gender: str = "male",
) -> Dict[str, Any]:
    """
    Implements the Google Flow `Gemini Omni 1.2 Flash` Native Dialect & Multi-Speaker Phonology Law (`v9.9.0`):
    1. Preserves `Shadda` (`\\u0651`) in `clean_dialect_ar` AND preserves internal stem vowels (`Fatha/Damma/Kasra/Sukun`)
       plus explicit Form-II/doubled imperative stem vocalization (`رَتِّب`, `وَقِّف / وَگِّف`, `طَفِّ`, `غَطِّ`) in
       `vocalized_stem_dialect_ar` so G2P NEVER collapses imperatives into passive Damma (`وُقِف / طُفّ / رُتَب`) or Fusha `أَوْقِف`.
    2. Converts non-construct `ة` (`Taa-Marbuta`) into spoken `ه` (`الغرفة -> الغرفه`, `جديدة؟ -> جديده؟`) while
       preserving construct-state `Idafa` (`إدارة المشروع`), eliminating Fusha `-ti/-tu` case-linking errors.
    3. Emits targeted phonetic & monophthongization anchors alongside `يتحدث باللهجة الخليجية: "<النص>"`.
    """
    raw = str(dialogue_ar or "").strip()
    has_tanween = bool(re.search(r"[\u064B-\u064D]", raw))
    # clean_dialect_ar: display-clean text with Shadda preserved and non-construct ة softened to ه
    clean_dialect_ar = re.sub(r"[\u0640\u064B-\u0650\u0652\u0670]", "", raw)
    clean_dialect_ar = re.sub(r"\s+", " ", clean_dialect_ar).strip()
    clean_dialect_ar = _soften_non_construct_gulf_taa_marbuta(clean_dialect_ar)
    # vocalized_stem_dialect_ar: keeps internal stem vowels + explicit imperative Fatha+Shadda-Kasra locks for G2P
    vocalized_stem_ar = _preserve_stem_vowels_for_omni_flash(raw)

    d_low = str(dialect or "").lower()
    dialect_label_ar = "باللهجة الخليجية"
    for key_sub, ar_label in _ARABIC_DIALECT_LABELS.items():
        if key_sub in d_low:
            dialect_label_ar = ar_label
            break
    if re.search(r"[\u0600-\u06FF]", str(dialect or "")):
        dialect_label_ar = str(dialect).strip()
        if not dialect_label_ar.startswith("ب"):
            dialect_label_ar = f"ب{dialect_label_ar}"

    bare_lookup = clean_dialect_ar.replace("\u0651", "")
    phonetic_notes: List[str] = [
        "zero South-Asian or foreign accent",
        "zero Fusha tanween or -ti/-tu case endings",
    ]
    if "باجر" in bare_lookup or "باگر" in bare_lookup:
        phonetic_notes.append('pronouncing "باجر" as "Baa-gir" with a hard G as in Good and soft r at the end')
    if "رتب" in bare_lookup:
        phonetic_notes.append('pronouncing imperative "رَتِّب" as "rat-tib" with open Fatha [ra-] and doubled T, never passive "ru-tab"')
    if "وگف" in bare_lookup or "وقف" in bare_lookup:
        phonetic_notes.append(
            'pronouncing imperative "وَگِّف" as "wag-gif" with open Fatha [wa-] and doubled voiced G [gg], never passive "wu-gif" and never Fusha "aw-qif"'
        )
    if re.search(r"(?<!\w)طف(?!\w)", bare_lookup):
        phonetic_notes.append('pronouncing imperative "طَفِّ" as "taff" with open Fatha [ta-], never passive Damma "tuff"')
    if "بتجهزه" in bare_lookup:
        phonetic_notes.append('pronouncing "بتجهّزه" cleanly as "bit-jah-hi-zah" WITHOUT adding "al-" (never "bil-tajheez")')
    if "بتطفيه" in bare_lookup:
        phonetic_notes.append('pronouncing "بتطفّيه" cleanly as "bit-taf-feeh" WITHOUT adding "al-" (never "bil-tatfeeh")')
    g_words = [
        w
        for w in ("تقول", "أقول", "يقول", "دقايق", "عقب", "قبل", "اقعد", "گال", "گبل")
        if w in bare_lookup
    ]
    if g_words:
        phonetic_notes.append(f'pronouncing "{" / ".join(g_words)}" with voiced Gulf G [g]')
    mono_pairs = [
        pair
        for token, pair in (
            ("البيت", "البيت [il-beːt]"),
            ("الليل", "الليل [il-leːl]"),
            ("الزيت", "الزيت [iz-zeːt]"),
            ("عليه", "عليه [aleːh]"),
            ("علينا", "علينا [aleːna]"),
            ("اليوم", "اليوم [il-yoːm]"),
            ("لو", "لو [loː]"),
        )
        if re.search(rf"(?<!\w){re.escape(token)}(?!\w)", bare_lookup)
    ]
    if mono_pairs:
        phonetic_notes.append(f'smoothing Gulf monophthongs: {", ".join(mono_pairs)}')

    bracket_str = ", ".join(phonetic_notes)
    direct_ar_clause = f'يتحدث {dialect_label_ar}: "{vocalized_stem_ar}"'
    prompt_segment = (
        f"speaking in a warm, deep, natural conversational {dialect} {voice_gender} voice "
        f"({bracket_str})، {direct_ar_clause}"
    )
    return {
        "clean_dialect_ar": clean_dialect_ar,
        "vocalized_stem_dialect_ar": vocalized_stem_ar,
        "dialect_label_ar": dialect_label_ar,
        "flow_direct_dialect_clause": direct_ar_clause,
        "had_msa_tanween_stripped": has_tanween,
        "phonetic_notes": phonetic_notes,
        "omni_flash_prompt_segment": prompt_segment,
    }


_HAILUO_CAMERA_MAP: Dict[str, str] = {
    "push_in": "[Push in]",
    "dolly_in": "[Push in]",
    "pull_out": "[Pull out]",
    "dolly_out": "[Pull out]",
    "truck_left": "[Truck left]",
    "truck_right": "[Truck right]",
    "pan_left": "[Pan left]",
    "pan_right": "[Pan right]",
    "tilt_up": "[Tilt up]",
    "tilt_down": "[Tilt down]",
    "pedestal_up": "[Pedestal up]",
    "pedestal_down": "[Pedestal down]",
    "tracking": "[Tracking shot]",
    "orbit_arc": "[Truck left, Pan right]",
}

_HIGGSFIELD_DOP_PRESETS: Dict[str, str] = {
    "crash_zoom": "Crash Zoom In",
    "bullet_time": "Bullet Time",
    "snorricam": "SnorriCam",
    "roboarm": "RoboArm",
    "fpv_drone": "FPV Drone",
    "whip_pan": "Whip Pan",
    "dutch_angle": "Dutch Angle",
    "push_in": "Super Dolly",
    "dolly_in": "Super Dolly",
    "orbit_arc": "Arc Left",
}


def audit_cultural_and_dialect_authenticity(
    script_text: str,
    visual_prompt: str,
    target_dialect: str = "AUTO",
) -> Dict[str, Any]:
    """
    Human-level Cultural Anthropology, Social Etiquette & Dialect Cross-Contamination Auditor
    (`references/12-human-cultural-dialects-and-media-psychology.md`):
    1. Flags Arabic coffee / Majlis hand-etiquette errors (offering Finjan with left hand, holding Dallah
       in right hand while pouring, or filling Finjan to the brim).
    2. Flags cross-dialect lexical contamination (e.g., Egyptian `دلوقتي/كده` or Levantine `هلأ/كتير`
       inside a declared Gulf/Saudi/Kuwaiti/Emirati script).
    3. Flags inappropriate toast/clinking-glasses gestures in GCC/family visual prompts.
    """
    violations: List[str] = []
    recommendations: List[str] = []
    vis_low = str(visual_prompt or "").lower()
    clean_script = re.sub(r"[\u064B-\u0652\u0670]", "", str(script_text or ""))

    _left_finjan_re = (
        r"(?:finjan|coffee\s+cup)\s+(?:with|in)\s+(?:his\s+|her\s+|the\s+)?left\s+hand"
        r"|(?:offer|hand|give|present)\w*\s+(?:the\s+|a\s+)?(?:finjan|coffee(?:\s+cup)?|cup)\s+"
        r"(?:with|in)\s+(?:his\s+|her\s+|the\s+)?left\s+hand"
        r"|dallah\s+(?:with|in)\s+(?:his\s+|her\s+|the\s+)?right\s+hand"
    )
    if re.search(_left_finjan_re, vis_low):
        violations.append(
            "CulturalEtiquette_MajlisHand: Finjan/coffee must be offered with the RIGHT hand and Dallah held in the LEFT hand."
        )
    if re.search(r"(?:finjan|arabic\s+coffee\s+cup)[^.]*(?:full\s+to\s+the\s+brim|filled\s+to\s+the\s+top|overflowing)", vis_low):
        violations.append(
            "CulturalEtiquette_FinjanFill: Authentic Arabic coffee finjan is poured to the bottom third, never filled to the brim."
        )
    if re.search(r"\b(?:clink(?:ing)?\s+glasses|champagne\s+toast|toast(?:ing)?\s+glasses)\b", vis_low):
        violations.append(
            "CulturalEtiquette_Modesty: Avoid clinking-glasses toast gestures in GCC/Arab family contexts."
        )
    if ("coffee" in vis_low or "finjan" in vis_low or "dallah" in vis_low) and "right hand" not in vis_low:
        recommendations.append(
            "Specify 'holding the brass Dallah in the left hand and offering the Finjan with the right hand (filled one-third)'."
        )

    detected_info = detect_arabic_dialect_with_confidence(clean_script)
    effective_dialect = (
        str(detected_info.get("dialect_code", detected_info.get("dialect", "UNKNOWN")))
        if target_dialect == "AUTO"
        else target_dialect.upper()
    )
    gulf_dialects = {"SAUDI_NAJDI", "SAUDI_HIJAZI", "SAUDI_SHARQAWI", "GULF_KHALEEJI", "KUWAITI", "QATARI", "EMIRATI", "OMANI"}
    if any(g in effective_dialect for g in gulf_dialects):
        non_gulf_markers = [w for w in ("دلوقتي", "ازيك", "إزيك", "كده", "هلأ", "هلق", "كتير", "كرمال", "دابا", "بزاف") if w in clean_script]
        if non_gulf_markers:
            violations.append(
                f"DialectContamination: Non-Gulf lexical markers {non_gulf_markers} found inside '{effective_dialect}' script."
            )

    return {
        "valid": len(violations) == 0,
        "effective_dialect": effective_dialect,
        "violations": violations,
        "recommendations": recommendations,
    }


def compile_multi_platform_tool_payload(
    prompt: str,
    tool_id: str,
    camera_preset: str = "push_in",
    duration_s: int = 8,
    handles: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Compiles a zero-error, tool-specific prompt and automation payload for any of the 22 creative
    and generative video tools (`references/11-22-tool-video-ecosystem-and-nle-mastery.md`).
    """
    norm_tool = str(tool_id or "").strip().lower().replace("-", "_").replace(" ", "_").replace(".", "_")
    if norm_tool not in ECOSYSTEM_EXTENDED_TOOLS_REGISTRY:
        raise ValueError(
            f"Unknown tool_id '{tool_id}'. Supported tools ({len(ECOSYSTEM_EXTENDED_TOOLS_REGISTRY)}): "
            f"{sorted(ECOSYSTEM_EXTENDED_TOOLS_REGISTRY.keys())}"
        )
    meta = ECOSYSTEM_EXTENDED_TOOLS_REGISTRY[norm_tool]
    clean_prompt = re.sub(r"\s{2,}", " ", str(prompt or "").replace("\r", " ").replace("\n", " ")).strip()
    h_list = list(handles or ["@LeadSubject", "@HeroProduct"])

    if norm_tool == "hailuo_minimax":
        cam_bracket = _HAILUO_CAMERA_MAP.get(camera_preset.lower(), "[Push in]")
        formatted = f"{cam_bracket} {clean_prompt}"
    elif norm_tool in ("seedance", "dreamina"):
        b1 = h_list[0] if h_list else "@Image1"
        formatted = (
            f"Use @Image1 ({b1}) for character appearance and @Audio1 for beat rhythm. "
            f"Shot 1 (0s-{duration_s // 2}s): {clean_prompt} "
            f"Shot 2 ({duration_s // 2}s-{duration_s}s): Hard cut to close-up payoff synchronized with @Audio1."
        )
    elif norm_tool == "higgsfield":
        dop = _HIGGSFIELD_DOP_PRESETS.get(camera_preset.lower(), "Super Dolly")
        hashtag = f"#{camera_preset.lower()}"
        formatted = f"[Soul ID Locked | DoP Preset: {dop} | {hashtag}] {clean_prompt}"
    elif norm_tool == "comfyui_wan22":
        b1 = h_list[0] if h_list else "@LeadSubject"
        formatted = f"[Wan 2.2 A14B 3-Stage High-Motion | SpeechLock: offscreen_narrator | Ref: {b1}] {clean_prompt}"
    elif norm_tool == "wan_vace":
        b1 = h_list[0] if h_list else "@LeadSubject"
        formatted = f"[Wan VACE VCU | Ref: {b1} | Motion: {camera_preset}] {clean_prompt}"
    elif norm_tool == "runway":
        no_neg = re.sub(r"--no\s+.*$", "", clean_prompt, flags=re.I).strip()
        formatted = f"Smooth {camera_preset.replace('_', ' ')} camera movement: {no_neg}"
    elif norm_tool == "google_flow":
        formatted = f"[MODEL: Gemini Omni 1.2 Flash | RESOLUTION: 360p Draft | DURATION: {int(duration_s)}s] {clean_prompt}"
    else:
        formatted = clean_prompt

    return {
        "tool_id": norm_tool,
        "tool_name": meta["name"],
        "category": meta["category"],
        "automation_hook": meta["automation"],
        "duration_s": int(duration_s),
        "camera_preset": camera_preset,
        "compiled_prompt": formatted,
    }

def compile_omni_1_2_native_prompt(
    template_type: str = "1_multi_speaker_15s_scene_360p_draft",
    duration_s: int = 15,
    aspect_ratio: str = "16:9",
    resolution: str = "360p Draft",
    scene_description: str = "",
    speakers: Optional[List[Dict[str, Any]]] = None,
    edit_instruction: str = "",
    turn_number: int = 2,
    references: str = "",
) -> Dict[str, Any]:
    """
    Compiles native `Gemini Omni 1.2 Flash` prompts following `google-flow-director v3.0.0` (`prompt_templates_v3`):
    - Supports `1_multi_speaker_15s_scene_360p_draft` (or `multi_speaker`), `2_multi_turn_conversational_edit`
      (or `conversational_edit`), and `3_product_or_virtual_try_on_15s_with_references` (or `product_try_on`).
    - Enforces native 3s-to-15s duration (1s steps), Multi-Speaker Conditioning with 1s voice references,
      official 360p Multi-Turn Conversational Editing billing (1 cr/s for 3-10s, +2 cr/s for 11-15s), and Front/Back + 3s Motion Reference adherence.
    """
    dur = int(duration_s)
    if dur < 3 or dur > 15:
        raise ValueError(f"Gemini Omni 1.2 Flash native duration must be 3..15s (1s steps); got {duration_s!r}.")

    t_norm = str(template_type or "").strip().lower()
    if t_norm in ("2_multi_turn_conversational_edit", "conversational_edit", "edit"):
        body = str(edit_instruction or scene_description or "").strip() or (
            "Keep both Yousef and Noura's exact performances, multi-speaker Gulf Arabic dialogue, lip-sync, garment "
            "reflections, and camera framing completely intact across all 15 seconds. Swap the interior command "
            "center background to a rainy rooftop overlooking an illuminated modern city skyline at night, and switch "
            "the aspect ratio to 9:16 vertical."
        )
        compiled = f"[MULTI-TURN CONVERSATIONAL EDIT — TURN {int(turn_number)}]\n{body}"
        edit_credits = dur if dur <= 10 else 10 + 2 * (dur - 10)
        return {
            "template_type": "2_multi_turn_conversational_edit",
            "model": "Gemini Omni 1.2 Flash",
            "duration_s": dur,
            "flow_credits": edit_credits,
            "flow_credits_per_sec_360p": 1,
            "turn_number": int(turn_number),
            "compiled_prompt": compiled,
        }

    if t_norm in ("3_product_or_virtual_try_on_15s_with_references", "product_try_on", "product"):
        refs = str(references or "").strip() or (
            "Attach Front & Back Product Packaging Photos + Brand Logo Lock + 3s Motion Reference Clip"
        )
        body = str(scene_description or "").strip() or (
            f"{dur}-second commercial showcase with match cuts and a smooth 360-degree product spin on a sleek dark "
            "marble counter. Lock all Arabic and English packaging typography, brand colors, and surface textures "
            "from the first frame to the final frame with zero distortion, adding motion-tracked callouts."
        )
        res_label = resolution if "->" in resolution else f"{resolution} -> 4K Upscale"
        compiled = (
            f"[MODEL: Gemini Omni 1.2 Flash | RESOLUTION: {res_label} | DURATION: {dur}s | ASPECT RATIO: {aspect_ratio}]\n"
            f"[REFERENCES: {refs}]\n"
            f"{body}"
        )
        return {
            "template_type": "3_product_or_virtual_try_on_15s_with_references",
            "model": "Gemini Omni 1.2 Flash",
            "duration_s": dur,
            "aspect_ratio": aspect_ratio,
            "compiled_prompt": compiled,
        }

    speaker_list = list(
        speakers
        or [
            {
                "name": "Yousef",
                "voice_ref": "Voice Reference A",
                "timestamp_s": 1,
                "dialect": "Gulf Arabic",
                "line_ar": "شوفي الإشارة وين تطلع.. عند البوابة الرئيسية بالضبط!",
            },
            {
                "name": "Noura",
                "voice_ref": "Voice Reference B",
                "timestamp_s": 7,
                "dialect": "Gulf Arabic",
                "line_ar": "عيل لازم نتحرك الحين قبل لا تقفل البوابة، ما عندنا وقت!",
            },
        ]
    )
    refs = str(references or "").strip() or (
        "Scene Image + Character A & B Portraits + 1s Voice Reference A + 1s Voice Reference B"
    )
    scene_desc = str(scene_description or "").strip() or (
        f"Continuous {dur}-second cinematic two-shot inside a futuristic coastal command center. Yousef stands on the "
        "left in a dark tactical jacket; Noura stands on the right beside a glowing holographic map. Camera executes "
        "a slow, unbroken orbital push-in."
    )
    routing_pairs = " and ".join(
        f"{sp.get('voice_ref', f'Voice Reference {idx + 1}')} to {sp.get('name', f'Speaker {idx + 1}')}"
        for idx, sp in enumerate(speaker_list)
    )
    bullet_lines: List[str] = []
    for sp in speaker_list:
        ts = int(sp.get("timestamp_s", 1))
        name = str(sp.get("name", "Speaker"))
        sp_dialect = str(sp.get("dialect", "Gulf Arabic"))
        dialect_info = format_omni_flash_dialect_dialogue(
            str(sp.get("line_ar", "")),
            dialect=sp_dialect,
        )
        bullet_lines.append(
            f'- At {ts:02d}s, {name} speaks in authentic {sp_dialect} dialect ({dialect_info["flow_direct_dialect_clause"]}): '
            f'"{dialect_info["clean_dialect_ar"]}"'
        )

    compiled = (
        f"[MODEL: Gemini Omni 1.2 Flash | RESOLUTION: {resolution} | DURATION: {dur}s | ASPECT RATIO: {aspect_ratio}]\n"
        f"[REFERENCES: {refs}]\n"
        f"{scene_desc}\n"
        "MULTI-SPEAKER ARABIC DIALECT LOCK (حوار ثنائي باللهجة الخليجية العامية بتزامن شفاه دقيق): "
        f"Route {routing_pairs} with expressive lip-sync and natural timing.\n"
        + "\n".join(bullet_lines)
    )
    return {
        "template_type": "1_multi_speaker_15s_scene_360p_draft",
        "model": "Gemini Omni 1.2 Flash",
        "duration_s": dur,
        "aspect_ratio": aspect_ratio,
        "speaker_count": len(speaker_list),
        "compiled_prompt": compiled,
    }



def patch_ruqaa_taa_marbuta_zwj(text: str) -> str:
    """Inject U+200D ZWJ before isolated Taa-Marbuta after non-connecting letters for Aref Ruqaa."""
    zwj = "\u200D"
    return re.sub(r"([اأإآدذرزوؤءٱ])(ة)", lambda m: m.group(1) + zwj + m.group(2), str(text or ""))


def compute_behind_head_kashida_gap(
    word: str,
    head_width_px: int = 240,
    font_size_px: int = 180,
) -> Dict[str, Any]:
    """
    Compute behind-the-head Kashida stretch (`headGap` v6.5.1 rule) so 100% of Arabic base letters and dots sit
    clearly to the right and left of the speaker's head while ONLY the stretched Kashida (`ـ`) crosses behind.
    """
    clean = str(word or "").strip()
    right_join_only = set("اأإآدذرزوؤةءىٱ")
    base_indices = [i for i, ch in enumerate(clean) if "ء" <= ch <= "ي" and ch != "ـ"]
    split_char_idx = -1
    for pos in base_indices[:-1]:
        ch = clean[pos]
        if ch not in right_join_only:
            if ch == "ل" and pos + 1 < len(clean) and clean[pos + 1] in "اأإآٱ":
                continue
            split_char_idx = pos
            break

    tatweel_unit_px = max(12.0, font_size_px * 0.28)
    needed_tatweels = max(2, int(round((head_width_px + 36) / tatweel_unit_px)))
    if split_char_idx == -1 or "الله" in clean or "لله" in clean:
        return {
            "supported": False,
            "original_word": clean,
            "stretched_word": clean,
            "reason": "no_safe_connecting_joint_or_sacred_ligature",
        }

    insert_at = split_char_idx + 1
    while insert_at < len(clean) and "ً" <= clean[insert_at] <= "ٟ":
        insert_at += 1
    stretched = clean[:insert_at] + ("ـ" * needed_tatweels) + clean[insert_at:]
    return {
        "supported": True,
        "original_word": clean,
        "stretched_word": stretched,
        "head_width_px": int(head_width_px),
        "tatweel_count": needed_tatweels,
        "letters_occluded_by_head": 0,
    }


_BIDI_RANGE_RE = re.compile(
    r"(?<![0-9\u0660-\u0669])"
    r"([0-9\u0660-\u0669]+(?:[.,][0-9\u0660-\u0669]+)?%?"
    r"\s*[\-\u2013\u2014/:]\s*"
    r"[0-9\u0660-\u0669]+(?:[.,][0-9\u0660-\u0669]+)?%?)"
    r"(?![0-9\u0660-\u0669%])"
)


def isolate_bidi_number_ranges(text: str) -> str:
    """
    Wrap numeric ranges (e.g. '25–30', '10 - 15%', '٢٥–٣٠', '9:30') in Unicode LTR Isolate
    marks (U+2066 LRI ... U+2069 PDI) so RTL Arabic captions and motion cards never visually
    invert '25–30' into '30–25' (`video-ad-editor` v6.2.1 BiDi range law). Idempotent.
    """
    raw = str(text or "")
    if not raw:
        return ""
    unwrapped = re.sub(r"\u2066([^\u2066\u2069]+)\u2069", r"\1", raw)
    return _BIDI_RANGE_RE.sub("\u2066\\1\u2069", unwrapped)


_BIDI_ISOLATE_TOKEN_RE = re.compile(
    r"(<bdi\b[^>]*>.*?</bdi>|\u2066[^\u2066\u2069]*\u2069)"
    r"|(https?://[^\s<>\"']+)"
    r"|(@[A-Za-z0-9_.-]+)"
    r"|([A-Za-z][A-Za-z0-9_]*(?:\s*[=<>±×÷*/^+-]\s*[A-Za-z0-9_.^+-]+)+)"
    r"|([+-]?[0-9\u0660-\u0669]+(?:[.,][0-9\u0660-\u0669]+)?(?:\s*[\-\u2013\u2014/:]\s*[0-9\u0660-\u0669]+(?:[.,][0-9\u0660-\u0669]+)?)*(?:\s*%|\s*(?:LUFS|dBTP|dB|ms|fps|px|kHz|Hz|MB|GB|km|m|s|K)\b)?)"
    r"|([A-Za-z][A-Za-z0-9_.-]*(?:\s+[A-Za-z][A-Za-z0-9_.-]*)*)",
    re.IGNORECASE,
)


def format_bidi_isolated_text(text: str, *, mode: str = "html") -> str:
    """
    Idempotently wrap LTR islands (URLs, @handles, STEM equations, metrics/units,
    numeric ranges, and Latin identifiers) inside RTL Arabic strings using either
    `<bdi dir="ltr">...</bdi>` (mode='html') or Unicode LRI..PDI (`\\u2066..\\u2069`).
    """
    raw = str(text or "")
    if not raw:
        return ""
    use_unicode = str(mode or "html").strip().lower() in ("unicode", "plain", "ass", "srt", "lri")

    def _repl(m: Any) -> str:
        existing = m.group(1)
        if existing is not None:
            if use_unicode and existing.lower().startswith("<bdi"):
                inner = re.sub(r"^<bdi\b[^>]*>|</bdi>$", "", existing, flags=re.IGNORECASE)
                return f"\u2066{inner}\u2069"
            if (not use_unicode) and existing.startswith("\u2066"):
                inner = existing[1:-1]
                return f'<bdi dir="ltr">{inner}</bdi>'
            return existing
        token = m.group(0).strip()
        if not token:
            return m.group(0)
        if use_unicode:
            return f"\u2066{token}\u2069"
        return f'<bdi dir="ltr">{token}</bdi>'

    return _BIDI_ISOLATE_TOKEN_RE.sub(_repl, raw)


def validate_kashida_string(text: str) -> Dict[str, Any]:
    """
    Validate Tatweel/Kashida (`U+0640`) placement inside Arabic text:
    - Rejects Kashida inside protected words (e.g., 'الله', 'لا').
    - Rejects Kashida after non-connecting right-join-only letters (`اأإآدذرزوؤةءٱى`).
    - Rejects Kashida breaking Lam-Alef ligatures or placed at word boundaries.
    """
    raw = str(text or "")
    kashida_count = raw.count("\u0640")
    if kashida_count == 0:
        return {"valid": True, "kashida_count": 0, "issues": []}

    issues: List[Dict[str, Any]] = []
    non_conn = set(NON_CONNECTING_ARABIC_LETTERS) | _RIGHT_JOIN_ONLY_SET | {"ى"}
    words = [w for w in re.split(r"\s+", raw.strip()) if w and "\u0640" in w]

    for word in words:
        clean_word = re.sub(r"[\u064B-\u0652\u0670\u0640]", "", word)
        if clean_word in KASHIDA_PROTECTED_WORDS:
            issues.append({
                "rule_id": "KASHIDA_PROTECTED_WORD",
                "word": word,
                "message": f"Kashida must not be inserted inside protected word '{clean_word}'.",
            })

        chars = list(word)
        for idx, ch in enumerate(chars):
            if ch != "\u0640":
                continue
            # Find previous base character (skipping harakat and adjacent tatweels)
            prev_base = ""
            for j in range(idx - 1, -1, -1):
                if chars[j] not in HARAKAT_CHARS and chars[j] != "\u0640":
                    prev_base = chars[j]
                    break
            # Find next base character (skipping harakat and adjacent tatweels)
            next_base = ""
            for j in range(idx + 1, len(chars)):
                if chars[j] not in HARAKAT_CHARS and chars[j] != "\u0640":
                    next_base = chars[j]
                    break

            if not prev_base:
                issues.append({
                    "rule_id": "KASHIDA_WORD_START",
                    "word": word,
                    "position": idx,
                    "message": "Kashida cannot appear at the beginning of a word.",
                })
                continue
            if not ARABIC_BASE_RE.match(prev_base):
                issues.append({
                    "rule_id": "KASHIDA_NON_ARABIC_PREV",
                    "word": word,
                    "position": idx,
                    "message": f"Kashida follows non-Arabic character '{prev_base}'.",
                })
                continue
            if prev_base in non_conn:
                issues.append({
                    "rule_id": "KASHIDA_AFTER_NON_CONNECTING",
                    "word": word,
                    "position": idx,
                    "message": f"Kashida cannot follow non-connecting letter '{prev_base}'.",
                })
            if prev_base == "ل" and next_base in _ALEF_WITH_LAM_SET:
                issues.append({
                    "rule_id": "KASHIDA_BREAKS_LAM_ALEF",
                    "word": word,
                    "position": idx,
                    "message": "Kashida cannot break a Lam-Alef ligature.",
                })
            if not next_base or not ARABIC_BASE_RE.match(next_base):
                issues.append({
                    "rule_id": "KASHIDA_WORD_END",
                    "word": word,
                    "position": idx,
                    "message": "Kashida must connect between two Arabic letters, not at word end.",
                })

    return {
        "valid": len(issues) == 0,
        "kashida_count": kashida_count,
        "issues": issues,
    }


_LTR_RUN_TOKEN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+:/_%#@&-]*$")
_ARABIC_INDIC_MAP: Dict[str, str] = {
    "0": "\u0660", "1": "\u0661", "2": "\u0662", "3": "\u0663", "4": "\u0664",
    "5": "\u0665", "6": "\u0666", "7": "\u0667", "8": "\u0668", "9": "\u0669",
}
_WESTERN_DIGIT_MAP: Dict[str, str] = {v: k for k, v in _ARABIC_INDIC_MAP.items()}
_WESTERN_DIGIT_MAP.update({
    "\u06f0": "0", "\u06f1": "1", "\u06f2": "2", "\u06f3": "3", "\u06f4": "4",
    "\u06f5": "5", "\u06f6": "6", "\u06f7": "7", "\u06f8": "8", "\u06f9": "9",
})
_MOJIBAKE_PATTERNS: Tuple[Tuple[str, Any], ...] = (
    ("replacement_char", re.compile(r"\ufffd")),
    ("cp1256_utf8_mojibake", re.compile(r"(?:[\u00d8\u00d9][\u0080-\u00bf\u00a0-\u00ff]){2,}")),
    ("latin1_utf8_mojibake", re.compile(r"(?:\u00c3[\u0080-\u00bf]|\u00e2\u20ac[\u2018-\u203a\u0153\u009d\u009c\u0094\u0093])")),
    ("isolated_presentation_forms", re.compile(r"[\ufb50-\ufdff\ufe70-\ufeff]{3,}")),
)


def tokenize_rtl_kinetic_words(text: str) -> List[Dict[str, Any]]:
    """Split an RTL sentence into kinetic word units, merging adjacent Latin/numeric runs into one `<bdi>` token."""
    raw_words = [w for w in str(text or "").strip().split() if w]
    if not raw_words:
        return []
    merged: List[Dict[str, Any]] = []
    idx = 0
    while idx < len(raw_words):
        tok = raw_words[idx]
        if _LTR_RUN_TOKEN_RE.match(tok) and not _RTL_WORD_RE.search(tok):
            run = [tok]
            while (idx + 1) < len(raw_words):
                nxt = raw_words[idx + 1]
                if _LTR_RUN_TOKEN_RE.match(nxt) and not _RTL_WORD_RE.search(nxt):
                    run.append(nxt)
                    idx += 1
                else:
                    break
            joined = " ".join(run)
            merged.append({
                "index": len(merged),
                "text": joined,
                "is_ltr_island": True,
                "word_span": len(run),
                "html": f'<bdi dir="ltr">{joined}</bdi>',
                "unicode_isolated": f"\u2066{joined}\u2069",
            })
        else:
            merged.append({
                "index": len(merged),
                "text": tok,
                "is_ltr_island": False,
                "word_span": 1,
                "html": tok,
                "unicode_isolated": tok,
            })
        idx += 1
    return merged


def normalize_arabic_numerals(text: str, policy: str = "western") -> str:
    """Normalize mixed Arabic-Indic / Eastern / Western numerals to a single consistent policy."""
    raw = str(text or "")
    mode = str(policy or "western").strip().lower()
    if mode in ("arabic_indic", "arabic-indic", "hindi", "eastern"):
        westernized = "".join(_WESTERN_DIGIT_MAP.get(ch, ch) for ch in raw)
        return "".join(_ARABIC_INDIC_MAP.get(ch, ch) for ch in westernized)
    return "".join(_WESTERN_DIGIT_MAP.get(ch, ch) for ch in raw)


def scan_arabic_mojibake(text: str) -> Dict[str, Any]:
    """Detect encoding corruption (U+FFFD, UTF-8/cp1256/Latin-1 mojibake, raw presentation forms) in Arabic text."""
    raw = str(text or "")
    matches: List[Dict[str, Any]] = []
    for kind, rx in _MOJIBAKE_PATTERNS:
        for found in rx.finditer(raw):
            matches.append({
                "kind": kind,
                "span": [found.start(), found.end()],
                "sample": found.group(0)[:24],
            })
    return {
        "passed": len(matches) == 0,
        "issue_count": len(matches),
        "matches": matches,
    }
