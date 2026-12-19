#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R2 Multi-Genre Audio Classification & Bespoke Montage Director (`genre_director.py`).

Pure Python 3.9+ standard library + FFmpeg `libass` verification:
- Deterministic weighted scoring + tie-break + `spoken_word_or_general` fallback across 7 genres:
  `latmiya_hussainiya`, `islamic_nasheed`, `song_vocal`, `instrumental_music`,
  `lecture_khutbah`, `podcast_dialogue`, `spoken_word_or_general`.
- Bespoke `16:9` (1920x1080) and `9:16` (1080x1920, `optical_center_x = 510`) montage plans.
- Arabic Studio Font Vault v3.0.0 integration (`open_fallback_slug` remapping, `<= 2` Arabic families).
- Pure-RTL / BiDi ASS & SRT builder (`RLE..PDF`, `LRI..PDI`, `Aref Ruqaa` `ة` ZWJ,
  `TS Zunburk VF` `-ين` swap, em-dash `— -> ·`, zero mid-line color overrides,
  safe long-Latin/numeric wrapping, dual-geometry pixel-bbox audit).
- `GATE 1B` (`lint_flow_credit_waste_7_causes` + `audit_generative_shot_feasibility`) and
  `GATE 2` credit lock (`estimate_gate2_ai_clips`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

_REPO_SCRIPTS_DIR = Path(__file__).resolve().parents[3] / "scripts"
_CINEFLOW_SIBLING_SCRIPTS = Path(__file__).resolve().parents[2] / "cineflow-ai-studio" / "scripts"
for _cand_dir in (_REPO_SCRIPTS_DIR, _CINEFLOW_SIBLING_SCRIPTS):
    if _cand_dir.is_dir() and str(_cand_dir) not in sys.path:
        sys.path.insert(0, str(_cand_dir))

try:
    import story_lighting_sound_director as _sls_dir  # type: ignore  # noqa: E402
except ImportError:  # pragma: no cover - standalone fallback outside repo
    _sls_dir = None

try:
    import post_production_engine as _post_eng  # type: ignore  # noqa: E402
except ImportError:  # pragma: no cover - standalone fallback outside repo
    _post_eng = None

try:
    from typography_engine import (  # noqa: E402
        DESIGN_SCHOOLS_50,
        check_wcag_contrast,
        lint_arabic_typography_code,
        resolve_design_school,
    )
except ImportError:  # pragma: no cover - standalone fallback outside repo
    DESIGN_SCHOOLS_50 = ()  # type: ignore[assignment]

    def resolve_design_school(school_ref: Optional[str]) -> Optional[Dict[str, Any]]:
        """Minimal fallback when typography_engine is unavailable."""
        if not school_ref:
            return None
        sid = str(school_ref).strip().lower()
        return {
            "id": sid,
            "name_en": sid.replace("_", " ").title(),
            "family": "editorial_kinetic_illustrative",
            "palette_hints": ["#0B0F19", "#F8FAFC", "#38BDF8"],
            "arabic_font_pairing": {
                "headline": "Cairo",
                "body": "IBM Plex Sans Arabic",
                "open_fallback_headline": "Cairo",
                "open_fallback_body": "IBM Plex Sans Arabic",
            },
        }

    def check_wcag_contrast(fg_hex: str, bg_hex: str, *, is_large_text: bool = False) -> Dict[str, Any]:
        """Minimal WCAG contrast fallback."""
        def _lum(hx: str) -> float:
            c = hx.strip().lstrip("#")
            rgb = [int(c[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
            lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
            return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

        l1, l2 = _lum(fg_hex), _lum(bg_hex)
        ratio = round((max(l1, l2) + 0.05) / (min(l1, l2) + 0.05), 2)
        thr = 3.0 if is_large_text else 4.5
        return {"ratio": ratio, "threshold": thr, "passes_aa": ratio >= thr, "passed": ratio >= thr}

    def lint_arabic_typography_code(
        source_text: str,
        *,
        filename: str = "snippet.html",
        context: str = "auto",
        extra_arabic_fonts: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Minimal Arabic typography lint fallback."""
        _ = (extra_arabic_fonts,)
        txt = str(source_text or "")
        has_ar = bool(re.search(r"[\u0600-\u06FF]", txt))
        issues: List[Dict[str, str]] = []
        if has_ar and re.search(r"letter-spacing\s*:\s*(?!0(?:px|em|rem)?\b)[^;}\n]+", txt, re.IGNORECASE):
            issues.append({"rule_id": "AR_LETTER_SPACING_NONZERO", "severity": "error", "message": "Non-zero letter-spacing breaks Arabic shaping."})
        if has_ar and re.search(r"word-break\s*:\s*break-all", txt, re.IGNORECASE):
            issues.append({"rule_id": "AR_WORD_BREAK_ALL", "severity": "error", "message": "word-break: break-all breaks Arabic words."})
        return {"passed": len(issues) == 0, "arabic_context": has_ar, "issue_count": len(issues), "issues": issues, "filename": filename, "context": context}

try:
    from standalone_craft_engines import (  # noqa: E402
        audit_generative_shot_feasibility,
        build_speech_ducking_envelope,
        lint_flow_credit_waste_7_causes,
    )
except ImportError:  # pragma: no cover - standalone fallback outside repo
    def lint_flow_credit_waste_7_causes(
        prompt: str,
        *,
        duration_s: float = 8.0,
        spoken_words_count: Optional[int] = None,
        has_reference_still: bool = True,
        hero_appears_in_shot: bool = True,
        hero_sheet_attached: bool = False,
    ) -> Dict[str, Any]:
        """Standalone GATE 1B prompt waste linter fallback."""
        _ = (spoken_words_count, hero_appears_in_shot, hero_sheet_attached)
        raw = str(prompt or "").strip()
        rewritten = raw
        issues: List[Dict[str, str]] = []
        if not has_reference_still:
            issues.append({"cause_id": "1_STILLS_NOT_VERIFIED_FIRST", "trigger": "has_reference_still=False", "fix": "Verify 0-credit stills first."})
        m_scale = re.search(r"\b(huge|massive|towering|giant|gigantic|colossal)\b", rewritten, re.IGNORECASE)
        if m_scale:
            rewritten = re.sub(r"\b(huge|massive|towering|giant|gigantic|colossal)\b", "tall (human-proportioned)", rewritten, flags=re.IGNORECASE)
            issues.append({"cause_id": "2_UNANCHORED_SCALE_SUPERLATIVE", "trigger": m_scale.group(0), "fix": "Use human-body proportions."})
        m_tripod = re.search(r"\b(locked\s+tripod\s+camera|tripod\s+camera|film\s+crew|ring\s+light)\b", rewritten, re.IGNORECASE)
        if m_tripod:
            rewritten = re.sub(r"\b(locked\s+tripod\s+camera|tripod\s+camera|film\s+crew|ring\s+light)\b", "locked steady framing", rewritten, flags=re.IGNORECASE)
            issues.append({"cause_id": "3_LITERAL_TRIPOD_OR_CREW_DRAW_TRAP", "trigger": m_tripod.group(0), "fix": "Replace gear noun with framing."})
        low = rewritten.lower()
        if re.search(r"\b(static\s+camera|locked\s+steady\s+framing)\b", low) and re.search(r"\b(dolly|orbit|pan|panning|tilt|tracking|crane)\b", low):
            issues.append({"cause_id": "4_CONFLICTING_STATIC_AND_MOVING_CAMERA", "trigger": "static + moving", "fix": "Remove conflicting static camera cue."})
        return {
            "valid": len(issues) == 0,
            "defect_count": len(issues),
            "issues": issues,
            "original_prompt": raw,
            "surgically_rewritten_prompt": rewritten,
            "recommended_duration_s": float(duration_s),
        }

    def audit_generative_shot_feasibility(
        duration_s: float,
        dialogue_turns: List[Dict[str, Any]],
        physical_actions: Optional[List[str]] = None,
        *,
        mode: str = "ingredients",
        max_wps: float = 2.0,
        max_actions_per_shot: int = 2,
    ) -> Dict[str, Any]:
        """Standalone GATE 1B feasibility fallback."""
        _ = (mode, max_wps, max_actions_per_shot)
        actions = [a for a in (physical_actions or []) if str(a).strip()]
        ok = duration_s >= 3.0 and len(actions) <= max_actions_per_shot and not dialogue_turns
        return {
            "valid": ok,
            "passed": ok,
            "violations": [] if ok else [{"code": "FEASIBILITY_CHECK", "message": "Check duration/actions."}],
        }

    def build_speech_ducking_envelope(
        speech_segments: List[Dict[str, float]],
        *,
        music_base_db: float = -6.0,
        duck_depth_db: float = -12.0,
        ramp_down_s: float = 0.15,
        post_hold_s: float = 0.20,
        ramp_up_s: float = 0.50,
        pause_bridge_s: float = 0.85,
    ) -> Dict[str, Any]:
        """Standalone pure-stdlib ducking envelope fallback."""
        cleaned = sorted(
            ((float(s.get("start_s", 0.0)), float(s.get("end_s", 0.0))) for s in speech_segments if float(s.get("end_s", 0.0)) > float(s.get("start_s", 0.0))),
            key=lambda p: p[0],
        )
        merged: List[Tuple[float, float]] = []
        for st_t, en_t in cleaned:
            if merged and (st_t - merged[-1][1]) < pause_bridge_s:
                merged[-1] = (merged[-1][0], max(merged[-1][1], en_t))
            else:
                merged.append((st_t, en_t))
        ducked_db = round(music_base_db + duck_depth_db, 2)
        full_lin = round(10.0 ** (music_base_db / 20.0), 4)
        duck_lin = round(10.0 ** (ducked_db / 20.0), 4)
        windows = [
            {
                "ramp_down_start_s": round(max(0.0, st_t - ramp_down_s), 3),
                "duck_full_start_s": round(st_t, 3),
                "duck_hold_end_s": round(en_t + post_hold_s, 3),
                "recovery_end_s": round(en_t + post_hold_s + ramp_up_s, 3),
            }
            for st_t, en_t in merged
        ]
        expr = str(full_lin)
        for w in reversed(windows):
            r0, d0, d1, r1 = w["ramp_down_start_s"], w["duck_full_start_s"], w["duck_hold_end_s"], w["recovery_end_s"]
            down_span = max(0.02, round(d0 - r0, 3))
            up_span = max(0.05, round(r1 - d1, 3))
            expr = (
                f"if(between(t,{r0},{d0}),{full_lin}-({full_lin - duck_lin})*(t-{r0})/{down_span},"
                f"if(between(t,{d0},{d1}),{duck_lin},"
                f"if(between(t,{d1},{r1}),{duck_lin}+({full_lin - duck_lin})*(t-{d1})/{up_span},{expr})))"
            )
        return {
            "music_base_db": music_base_db,
            "ducked_floor_db": ducked_db,
            "pause_bridge_s": pause_bridge_s,
            "raw_segment_count": len(cleaned),
            "merged_window_count": len(windows),
            "bridged_breath_pauses": max(0, len(cleaned) - len(windows)),
            "windows": windows,
            "ffmpeg_keyframed_volume_filter": f"volume='{expr}':eval=frame",
            "ffmpeg_sidechain_fallback": f"[1:a]volume={music_base_db}dB[bgm];[bgm][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=500[ducked]",
        }

try:
    from governance_and_omni import sanitize_flow_video_prompt  # noqa: E402
except ImportError:  # pragma: no cover - standalone fallback outside repo
    def sanitize_flow_video_prompt(prompt: str) -> Dict[str, Any]:
        """Standalone pure-stdlib prompt sanitizer fallback."""
        text = str(prompt or "")
        applied_fixes: List[str] = []
        if re.search(r"\b\d{2,3}\s*mm\b|\bf/\d+(?:\.\d+)?\b", text, flags=re.IGNORECASE):
            text = re.sub(r"\b\d{2,3}\s*mm(?:\s+f/\d+(?:\.\d+)?)?\b", "intimate medium framing with shallow depth of field", text, flags=re.IGNORECASE)
            text = re.sub(r"\bf/\d+(?:\.\d+)?\b", "shallow depth of field", text, flags=re.IGNORECASE)
            applied_fixes.append("replaced_numeric_lens_hud_tokens")
        single = re.sub(r"\s{2,}", " ", re.sub(r"[\r\n]+", " ", text)).strip()
        return {"sanitized_prompt": single, "is_single_line": True, "applied_fixes": applied_fixes}

try:
    from ecosystem_audio_hub import build_google_flow_generation_plan  # noqa: E402
except ImportError:  # pragma: no cover - standalone fallback outside repo
    def build_google_flow_generation_plan(
        prompt: str,
        *,
        mode: str = "flow-text-to-image",
        model: str = "nano-banana-3",
        aspect_ratio: str = "9:16",
        duration_s: int = 5,
        reference_images: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Standalone pure-stdlib Google Flow / Nano Banana 3 plate plan fallback."""
        san = sanitize_flow_video_prompt(prompt)
        is_image = str(mode).strip().lower() in ("flow-text-to-image", "flow-image-to-image")
        return {
            "platform": "Google Flow",
            "mode": mode,
            "model": "nano-banana-3" if is_image else model,
            "is_image_plate": is_image,
            "aspect_ratio": aspect_ratio,
            "duration_s": 0 if is_image else int(duration_s),
            "estimated_flow_credits": 0 if is_image else int(duration_s) * 3,
            "sanitized_prompt": san["sanitized_prompt"],
            "applied_fixes": san["applied_fixes"],
            "reference_images": list(reference_images or []),
        }


SKILL_ROOT: Path = Path(__file__).resolve().parent.parent
PRESETS_PATH: Path = SKILL_ROOT / "templates" / "genre_presets.json"

VALID_GENRES: Tuple[str, ...] = (
    "latmiya_hussainiya",
    "islamic_nasheed",
    "song_vocal",
    "instrumental_music",
    "lecture_khutbah",
    "podcast_dialogue",
    "spoken_word_or_general",
)

VALID_FORMATS: Tuple[str, ...] = (
    "9:16",
    "16:9",
    "4:5",
    "1:1",
)

VALID_FONT_PROFILES: Tuple[str, ...] = (
    "sacred_naskh",
    "kufi_monumental",
    "ruqaa_calligraphy",
    "modern_kinetic",
    "prestige_editorial",
    "tech_broadcast",
    "viral_impact",
    "contemporary_clean",
)

VALID_TYPOGRAPHY_MOTIONS: Tuple[str, ...] = (
    "cinematic_fade_rise",
    "punch_pop",
    "editorial_slide",
    "beat_scale_pulse",
    "soft_glow_reveal",
    "vocal_word_reveal",
    "static_clean",
)

VALID_TEXT_BOX_STYLES: Tuple[str, ...] = (
    "auto",
    "none",
    "sanctuary_filigree",
    "dramatic_ribbon",
    "kinetic_brackets",
    "editorial_card",
)

VALID_LOWER_THIRD_MODES: Tuple[str, ...] = (
    "auto",
    "on",
    "none",
)

VALID_MOTION_GRAPHICS: Tuple[str, ...] = (
    "auto",
    "subtle",
    "dynamic",
    "none",
)

VALID_EDITING_STYLES: Tuple[str, ...] = (
    "short_form_retention",
    "commercial_promo",
    "narrative_cinematic",
    "educational_talking_head",
    "documentary_interview",
    "amv_vfx_beat_sync",
)

VALID_VIDEO_ARCHETYPES: Tuple[str, ...] = (
    "short_film_narrative",
    "poetic_elegy_nasheed",
    "commercial_tvc",
    "short_form_reel",
    "documentary_essay",
    "academic_explainer",
    "podcast_talking_head",
    "tech_product_launch",
)

VALID_DIRECTOR_MODES: Tuple[str, ...] = (
    "dual_pre_and_post",
    "pre_production_prompts_only",
    "post_production_grading_only",
    "manual_shot_override",
)

RLE = "\u202B"
PDF = "\u202C"
LRI = "\u2066"
PDI = "\u2069"
ZWJ = "\u200D"

_HARAKAT_STRIP_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u200C\u200D\u202B\u202C\u2066\u2069]")
_RIGHT_JOIN_ONLY = set("اأإآدذرزوؤةءٱ\u200D")
_AR_LETTER_RE = re.compile(r"[\u0621-\u064A]")
_YEH_NOON_END_RE = re.compile(r"ين$")
_MIDLINE_COLOR_RE = re.compile(r"\{\\[^}]*(?:\\c|\\1c|\\2c|\\3c|\\4c)[^}]*\}")
_BIDI_LTR_RE = re.compile(
    r"(https?://[^\s<>]+|"
    r"@[A-Za-z0-9_.-]+|"
    r"[-+]?\d+(?:[.:]\d+)*(?:\s*(?:%|ms|s|Hz|kHz|LUFS|dBTP|BPM|fps|px))?|"
    r"\b[A-Za-z][A-Za-z0-9_.:/-]*)"
)
_AR_NARROW_LETTERS = set("اأإآىلرزدذو")
_AR_WIDE_LETTERS = set("سشصضطظ")
_FALLBACK_LIBASS_FONTS = ("-> Arial", "-> Tahoma", "-> DejaVu", "-> Segoe")

_OPEN_FALLBACK_SPECS: Dict[str, Dict[str, Any]] = {
    "LyonArabic-DisplayBold.ttf": {"open_fallback_slug": "Cairo-Bold.ttf", "family": "Cairo", "ass_fontname": "Cairo", "ass_bold": -1},
    "LyonArabic-DisplayBoldSlanted.ttf": {"open_fallback_slug": "Amiri-BoldSlanted.ttf", "family": "Amiri", "ass_fontname": "Amiri", "ass_bold": -1},
    "TSZunburkVF-Black.ttf": {"open_fallback_slug": "Marhey-Bold.ttf", "family": "Marhey", "ass_fontname": "Marhey", "ass_bold": -1},
    "Tasees-Regular.ttf": {"open_fallback_slug": "ReemKufi-Bold.ttf", "family": "Reem Kufi", "ass_fontname": "Reem Kufi", "ass_bold": -1},
    "KhalidArt-Bold.ttf": {"open_fallback_slug": "Tajawal-Bold.ttf", "family": "Tajawal", "ass_fontname": "Tajawal", "ass_bold": -1},
    "ArslanWessam-Regular.ttf": {"open_fallback_slug": "Amiri-Bold.ttf", "family": "Amiri", "ass_fontname": "Amiri", "ass_bold": -1},
    "Guesswhat-Exceptional.otf": {"open_fallback_slug": "Cairo-Bold.ttf", "family": "Cairo", "ass_fontname": "Cairo", "ass_bold": -1},
    "Scheherazade_Bold.ttf": {"open_fallback_slug": "Amiri-Bold.ttf", "family": "Amiri", "ass_fontname": "Amiri", "ass_bold": -1},
    "Scheherazade_SemiBold.ttf": {"open_fallback_slug": "Amiri-Bold.ttf", "family": "Amiri", "ass_fontname": "Amiri", "ass_bold": -1},
    "Scheherazade_Medium.ttf": {"open_fallback_slug": "Amiri-Regular.ttf", "family": "Amiri", "ass_fontname": "Amiri", "ass_bold": 0},
    "Scheherazade_Regular.ttf": {"open_fallback_slug": "Amiri-Regular.ttf", "family": "Amiri", "ass_fontname": "Amiri", "ass_bold": 0},
}

_REVERENCE_FORBIDDEN_RE = re.compile(
    r"\b(?:guitar|piano|drum|drums|violin|oud|sax|saxophone|flute|trumpet|turntable|dj|party|disco|nightclub|confetti|dance|dancing)\b",
    re.IGNORECASE,
)

_SACRED_MODESTY_FORBIDDEN_RE = re.compile(
    r"(?:\b(?:woman|women|girl|girls|female|lady|ladies|flowing\s+hair|long\s+hair\s+blowing|uncovered\s+hair|unveiled|bikini|lingerie|bare\s+shoulders|cleavage)\b"
    r"|امرأة\s+سافرة|بدون\s+حجاب|شعر\s+مكشوف|نساء\s+سافرات|امرأة\s+مكشوفة|فتاة\s+بدون\s+حجاب)",
    re.IGNORECASE,
)

_SACRED_CASTING_ANCHOR_EN = (
    "authentic Middle Eastern Arab complexion (fair, wheat, or light-olive skin tone) "
    "in traditional modest historical Arab attire (turban, kuffiyeh, full-length bisht cloak)"
)


def enforce_sacred_and_cultural_guardrails(
    prompt: str,
    *,
    genre: str = "latmiya_hussainiya",
    reverence: bool = False,
) -> Dict[str, Any]:
    """
    Validate and enforce Shariah modesty, sacred non-facial reverence, zero-instrument imagery,
    and authentic historical Middle Eastern Arab casting for devotional genres.
    """
    txt = str(prompt or "").strip()
    is_sacred = bool(reverence or genre in ("latmiya_hussainiya", "islamic_nasheed"))
    if not is_sacred:
        return {"passed": True, "violations": [], "prompt": txt, "casting_anchor_applied": False}

    violations: List[str] = []
    modesty_hits = [m.group(0) for m in _SACRED_MODESTY_FORBIDDEN_RE.finditer(txt)]
    if modesty_hits:
        violations.append(
            f"Sacred modesty guardrail violation for '{genre}': disallowed unveiled/female tokens {sorted(set(h.lower() for h in modesty_hits))}."
        )
    rev_hits = [m.group(0) for m in _REVERENCE_FORBIDDEN_RE.finditer(txt)]
    if rev_hits:
        violations.append(
            f"Reverence lock violation for '{genre}': disallowed instrument/party tokens {sorted(set(h.lower() for h in rev_hits))}."
        )

    out_prompt = txt
    anchor_applied = False
    low = out_prompt.lower()
    human_terms = ("pilgrim", "knight", "rider", "warrior", "man", "men", "son", "father", "figure", "hand", "hands")
    if any(re.search(rf"\b{t}\b", low) for t in human_terms):
        if "middle eastern" not in low and "fair" not in low and "wheat" not in low and "light-olive" not in low:
            out_prompt = f"{out_prompt.rstrip('.')}. Subject casting: {_SACRED_CASTING_ANCHOR_EN}."
            anchor_applied = True

    return {
        "passed": len(violations) == 0,
        "violations": violations,
        "prompt": out_prompt,
        "casting_anchor_applied": anchor_applied,
    }


def load_genre_presets(presets_path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Load the canonical 7-genre presets & 16:9 / 9:16 format geometry contracts."""
    p = Path(presets_path).resolve() if presets_path else PRESETS_PATH
    return json.loads(p.read_text(encoding="utf-8"))


def _has_font_assets(candidate: Path) -> bool:
    if not candidate.is_dir():
        return False
    return (candidate / "font_registry.json").is_file() or any(candidate.glob("*.ttf")) or any(candidate.glob("*.otf"))


def resolve_fonts_dir(fonts_dir: Optional[Union[str, Path]] = None) -> Path:
    """Resolve Arabic Studio font vault dynamically without hardcoded OS usernames."""
    if fonts_dir is not None and str(fonts_dir).strip():
        return Path(fonts_dir).expanduser().resolve()
    env_dir = os.environ.get("ARABIC_STUDIO_FONTS_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    home_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()
    if _has_font_assets(home_vault):
        return home_vault
    for ancestor in SKILL_ROOT.parents:
        repo_vault = (ancestor / "resources" / "arabic-studio").resolve()
        if _has_font_assets(repo_vault):
            return repo_vault
    return home_vault


def _parse_sfnt_metadata(font_path: Path) -> Dict[str, Any]:
    data = font_path.read_bytes()
    if len(data) < 12:
        return {"file": font_path.name, "family_name_1": "", "subfamily_name_2": "", "full_name_4": "", "typographic_family_16": ""}
    _, num_tables = struct.unpack(">IH", data[:6])
    tables: Dict[str, Tuple[int, int]] = {}
    for idx in range(num_tables):
        off = 12 + idx * 16
        if off + 16 > len(data):
            break
        tag = data[off : off + 4].decode("latin1", errors="replace")
        _, t_off, t_len = struct.unpack(">III", data[off + 4 : off + 16])
        tables[tag] = (t_off, t_len)
    names: Dict[int, str] = {}
    if "name" in tables:
        n_off, _ = tables["name"]
        if n_off + 6 <= len(data):
            _, count, str_off = struct.unpack(">HHH", data[n_off : n_off + 6])
            base = n_off + str_off
            for i in range(count):
                rec = n_off + 6 + i * 12
                if rec + 12 > len(data):
                    break
                pid, _, _, nid, length, offset = struct.unpack(">HHHHHH", data[rec : rec + 12])
                if nid in (1, 2, 4, 16):
                    raw = data[base + offset : base + offset + length]
                    try:
                        val = raw.decode("utf-16-be") if pid in (0, 3) else raw.decode("latin1", errors="replace")
                    except UnicodeDecodeError:
                        val = raw.decode("latin1", errors="replace")
                    if pid == 3 or nid not in names:
                        names[nid] = val.strip("\x00")
    return {
        "file": font_path.name,
        "family_name_1": names.get(1, ""),
        "subfamily_name_2": names.get(2, ""),
        "full_name_4": names.get(4, ""),
        "typographic_family_16": names.get(16, ""),
    }


def _sfnt_to_ass_style(sfnt: Dict[str, Any], fallback_family: str = "") -> Tuple[str, str, int]:
    fam1 = sfnt.get("family_name_1") or fallback_family
    full4 = sfnt.get("full_name_4") or fam1
    sub2 = (sfnt.get("subfamily_name_2") or "").strip().lower()
    css_fam = sfnt.get("typographic_family_16") or fam1
    if sub2 in ("bold", "gras", "عريض", "عريض مائل"):
        return css_fam, fam1, -1
    if sub2 in ("regular", "normal", "slanted", "italic", "عادي", "مائل"):
        return css_fam, fam1, 0
    return css_fam, full4, 0


_EXTENDED_GLYPH_SAFE_SWAPS: Dict[str, str] = {
    "Tajawal-Bold.ttf": "Almarai-ExtraBold.ttf",
    "Tajawal-Black.ttf": "Almarai-ExtraBold.ttf",
    "ReadexPro-Bold.ttf": "Vazirmatn-Bold.ttf",
    "ReadexPro-SemiBold.ttf": "Vazirmatn-Bold.ttf",
    "TSZunburkVF-Black.ttf": "Marhey-Bold.ttf",
    "ArslanWessam-Regular.ttf": "Amiri-Bold.ttf",
    "Guesswhat-Exceptional.otf": "Cairo-Bold.ttf",
}
_EXTENDED_GLYPH_FALLBACK_ORDER: Tuple[str, ...] = (
    "Almarai-ExtraBold.ttf",
    "Cairo-Bold.ttf",
    "NotoKufiArabic-Bold.ttf",
    "Scheherazade_Bold.ttf",
    "Amiri-Bold.ttf",
)


def _parse_sfnt_cmap_arabic(font_path: Path) -> frozenset:
    """Pure-stdlib SFNT cmap parser extracting supported Arabic/extended-Arabic codepoints (`0x0600..0x077F`)."""
    data = font_path.read_bytes()
    if len(data) < 12:
        return frozenset()
    _, num_tables = struct.unpack(">IH", data[:6])
    cmap_off: Optional[int] = None
    for idx in range(num_tables):
        off = 12 + idx * 16
        if off + 16 > len(data):
            break
        tag = data[off : off + 4].decode("latin1", errors="replace")
        _, t_off, _ = struct.unpack(">III", data[off + 4 : off + 16])
        if tag == "cmap":
            cmap_off = t_off
            break
    if cmap_off is None or cmap_off + 4 > len(data):
        return frozenset()
    _, num_sub = struct.unpack(">HH", data[cmap_off : cmap_off + 4])
    cps = set()
    for i in range(num_sub):
        rec = cmap_off + 4 + i * 8
        if rec + 8 > len(data):
            break
        _, _, sub_off = struct.unpack(">HHI", data[rec : rec + 8])
        abs_off = cmap_off + sub_off
        if abs_off + 2 > len(data):
            continue
        (fmt,) = struct.unpack(">H", data[abs_off : abs_off + 2])
        if fmt == 4 and abs_off + 14 <= len(data):
            _, _, seg_x2 = struct.unpack(">HHH", data[abs_off + 2 : abs_off + 8])
            seg_cnt = seg_x2 // 2
            end_off = abs_off + 14
            start_off = end_off + 2 * seg_cnt + 2
            delta_off = start_off + 2 * seg_cnt
            range_off = delta_off + 2 * seg_cnt
            if range_off + 2 * seg_cnt > len(data):
                continue
            for s in range(seg_cnt):
                (ec,) = struct.unpack(">H", data[end_off + 2 * s : end_off + 2 * s + 2])
                (sc,) = struct.unpack(">H", data[start_off + 2 * s : start_off + 2 * s + 2])
                (delta,) = struct.unpack(">h", data[delta_off + 2 * s : delta_off + 2 * s + 2])
                (ro,) = struct.unpack(">H", data[range_off + 2 * s : range_off + 2 * s + 2])
                if sc == 0xFFFF or ec < 0x0600 or sc > 0x077F:
                    continue
                for cp in range(max(sc, 0x0600), min(ec, 0x077F) + 1):
                    if ro == 0:
                        gid = (cp + delta) & 0xFFFF
                    else:
                        g_addr = range_off + 2 * s + ro + 2 * (cp - sc)
                        if g_addr + 2 > len(data):
                            gid = 0
                        else:
                            (gid,) = struct.unpack(">H", data[g_addr : g_addr + 2])
                            if gid != 0:
                                gid = (gid + delta) & 0xFFFF
                    if gid != 0:
                        cps.add(cp)
        elif fmt == 12 and abs_off + 16 <= len(data):
            _, _, n_groups = struct.unpack(">III", data[abs_off + 4 : abs_off + 16])
            g_off = abs_off + 16
            for g in range(n_groups):
                if g_off + 12 * (g + 1) > len(data):
                    break
                sc, ec, _ = struct.unpack(">III", data[g_off + 12 * g : g_off + 12 * g + 12])
                if ec < 0x0600 or sc > 0x077F:
                    continue
                for cp in range(max(sc, 0x0600), min(ec, 0x077F) + 1):
                    cps.add(cp)
    return frozenset(cps)


def ensure_font_glyph_coverage(
    font_res: Dict[str, Any],
    texts: Sequence[str],
    *,
    registry: Dict[str, Any],
    allow_empty_cmap_swap: bool = False,
) -> Tuple[Dict[str, Any], Optional[str]]:
    """
    Guarantee the resolved font natively contains every Arabic/extended-Arabic base letter
    (including `چ گ پ ڤ ژ`) used in `texts`, preventing mid-word libass fallback breakage.
    """
    by_slug: Dict[str, Any] = registry.get("by_slug", {})
    if not by_slug or not texts:
        return font_res, None
    needed = set()
    for txt in texts:
        cleaned = _strip_marks(str(txt or ""))
        for ch in cleaned:
            cp = ord(ch)
            if 0x0600 <= cp <= 0x077F:
                needed.add(cp)
    if not needed:
        return font_res, None

    cur_slug = str(font_res.get("fontfile") or "")
    cur_entry = by_slug.get(cur_slug)
    if cur_entry is None and not allow_empty_cmap_swap:
        return font_res, None
    cur_cmap = (cur_entry.get("cmap_arabic") or frozenset()) if cur_entry is not None else frozenset()
    if not cur_cmap and not allow_empty_cmap_swap:
        return font_res, None
    missing = sorted(cp for cp in needed if cp not in cur_cmap)
    if not missing:
        return font_res, None

    missing_chars = "".join(chr(cp) for cp in missing[:8])
    candidates: List[str] = []
    preferred = _EXTENDED_GLYPH_SAFE_SWAPS.get(cur_slug)
    if preferred:
        candidates.append(preferred)
    candidates.extend(c for c in _EXTENDED_GLYPH_FALLBACK_ORDER if c not in candidates)

    for cand_slug in candidates:
        cand_entry = by_slug.get(cand_slug)
        if cand_entry is None:
            continue
        cand_cmap = cand_entry.get("cmap_arabic") or frozenset()
        if all(cp in cand_cmap for cp in needed):
            swapped = resolve_font_asset(cand_slug, registry=registry)
            swapped["optical_scale"] = _optical_scale_for_family(swapped.get("family", ""))
            for k in ("size_px_9x16", "size_px_16x9", "size_px_4x5", "size_px_1x1"):
                if k in font_res:
                    swapped[k] = font_res[k]
            swapped["remapped"] = True
            swapped["glyph_guard_swap_from"] = cur_slug
            swapped["missing_chars_detected"] = missing_chars
            warn = (
                f"Glyph-coverage guard swapped {cur_slug} -> {cand_slug} "
                f"(missing extended Arabic glyph(s): {missing_chars!r})."
            )
            return swapped, warn

    return font_res, f"Font {cur_slug} is missing glyph(s) {missing_chars!r} and no full-coverage swap was found."


def load_font_registry(fonts_dir: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Load `font_registry.json` (`v3.0.0`) and scan static TTF/OTF binaries on disk (including Arabic `cmap`)."""
    vdir = resolve_fonts_dir(fonts_dir)
    reg_path = vdir / "font_registry.json"
    registry: Dict[str, Any] = {"version": "unknown", "fonts": []}
    if reg_path.exists():
        registry = json.loads(reg_path.read_text(encoding="utf-8"))

    by_reg_slug = {f.get("slug"): f for f in registry.get("fonts", []) if f.get("slug")}
    disk_fonts: List[Dict[str, Any]] = []
    if vdir.exists():
        for p in sorted(list(vdir.glob("*.ttf")) + list(vdir.glob("*.otf")), key=lambda x: x.name.lower()):
            sfnt = _parse_sfnt_metadata(p)
            reg_entry = dict(by_reg_slug.get(p.name, {}))
            reg_entry.setdefault("slug", p.name)
            reg_entry.setdefault("family", sfnt["typographic_family_16"] or sfnt["family_name_1"])
            reg_entry.setdefault("css_family", sfnt["typographic_family_16"] or sfnt["family_name_1"])
            reg_entry["sfnt"] = sfnt
            reg_entry["cmap_arabic"] = _parse_sfnt_cmap_arabic(p)
            reg_entry["disk_path"] = str(p)
            disk_fonts.append(reg_entry)

    disk_by_slug = {f["slug"]: f for f in disk_fonts}
    fallback_map: Dict[str, str] = {k: v["open_fallback_slug"] for k, v in _OPEN_FALLBACK_SPECS.items()}
    for slug, entry in by_reg_slug.items():
        fb = str(entry.get("open_fallback_slug") or "").strip()
        if fb:
            fallback_map[slug] = fb

    return {
        "fonts_dir": str(vdir),
        "registry_version": registry.get("version", "unknown"),
        "disk_font_count": len(disk_fonts),
        "by_slug": disk_by_slug,
        "registry_by_slug": by_reg_slug,
        "fallback_map": fallback_map,
    }


def resolve_font_asset(
    font_cfg_or_slug: Union[Dict[str, Any], str],
    *,
    registry: Optional[Dict[str, Any]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Resolve a font config/slug to an on-disk font asset, remapping via `open_fallback_slug` if absent."""
    reg = registry if registry is not None else load_font_registry(fonts_dir)
    by_slug: Dict[str, Any] = reg.get("by_slug", {})
    reg_by_slug: Dict[str, Any] = reg.get("registry_by_slug", {})
    fallback_map: Dict[str, str] = reg.get("fallback_map", {})

    cfg = {"fontfile": font_cfg_or_slug} if isinstance(font_cfg_or_slug, str) else dict(font_cfg_or_slug)
    orig_slug = str(cfg.get("fontfile") or cfg.get("slug") or "").strip()

    if orig_slug and orig_slug in by_slug:
        disk_entry = by_slug[orig_slug]
        sfnt = disk_entry.get("sfnt", {})
        css_fam, ass_name, bold_flag = _sfnt_to_ass_style(
            sfnt,
            fallback_family=disk_entry.get("css_family") or disk_entry.get("family", ""),
        )
        cfg.setdefault("family", css_fam or disk_entry.get("family", ""))
        cfg["ass_fontname"] = ass_name or cfg.get("ass_fontname", cfg.get("family", "Cairo"))
        cfg["ass_bold"] = bold_flag if sfnt.get("family_name_1") else cfg.get("ass_bold", -1)
        cfg["fontfile"] = orig_slug
        cfg["remapped"] = False
        cfg["original_fontfile"] = orig_slug
        return cfg

    # Match by family / css_family name when caller passes a font family override instead of a filename slug
    if orig_slug and "." not in orig_slug:
        want = orig_slug.lower()
        fam_candidates: List[Tuple[int, str]] = []
        for slug, entry in by_slug.items():
            f_vals = {
                str(entry.get("family", "")).lower(),
                str(entry.get("css_family", "")).lower(),
                str((entry.get("sfnt") or {}).get("family_name_1", "")).lower(),
                str((entry.get("sfnt") or {}).get("typographic_family_16", "")).lower(),
            }
            if want in f_vals or any(want and want in fv for fv in f_vals):
                wt = int(entry.get("weight", 400) or 400)
                score = abs(700 - wt) + (0 if "bold" in slug.lower() else 50)
                fam_candidates.append((score, slug))
        if fam_candidates:
            fam_candidates.sort(key=lambda x: x[0])
            matched_slug = fam_candidates[0][1]
            disk_entry = by_slug[matched_slug]
            sfnt = disk_entry.get("sfnt", {})
            css_fam, ass_name, bold_flag = _sfnt_to_ass_style(
                sfnt,
                fallback_family=disk_entry.get("css_family") or disk_entry.get("family", ""),
            )
            cfg["family"] = css_fam or disk_entry.get("family", "")
            cfg["ass_fontname"] = ass_name or cfg.get("ass_fontname", cfg.get("family", "Cairo"))
            cfg["ass_bold"] = bold_flag if sfnt.get("family_name_1") else cfg.get("ass_bold", -1)
            cfg["fontfile"] = matched_slug
            cfg["remapped"] = False
            cfg["original_fontfile"] = orig_slug
            return cfg

    reg_entry = reg_by_slug.get(orig_slug, {})
    fb_slug = str(
        reg_entry.get("open_fallback_slug")
        or fallback_map.get(orig_slug)
        or _OPEN_FALLBACK_SPECS.get(orig_slug, {}).get("open_fallback_slug")
        or ""
    ).strip()

    if fb_slug and fb_slug in by_slug:
        fb_disk = by_slug[fb_slug]
        sfnt = fb_disk.get("sfnt", {})
        css_fam, ass_name, bold_flag = _sfnt_to_ass_style(
            sfnt,
            fallback_family=fb_disk.get("css_family") or fb_disk.get("family", ""),
        )
        spec_hint = _OPEN_FALLBACK_SPECS.get(orig_slug, {})
        cfg["family"] = css_fam or spec_hint.get("family", cfg.get("family", "Cairo"))
        cfg["ass_fontname"] = ass_name or spec_hint.get("ass_fontname", cfg.get("ass_fontname", "Cairo"))
        cfg["ass_bold"] = bold_flag if sfnt.get("family_name_1") else spec_hint.get("ass_bold", -1)
        cfg["fontfile"] = fb_slug
        cfg["remapped"] = True
        cfg["original_fontfile"] = orig_slug
        return cfg

    if orig_slug in _OPEN_FALLBACK_SPECS and not by_slug:
        spec_hint = _OPEN_FALLBACK_SPECS[orig_slug]
        cfg["family"] = spec_hint["family"]
        cfg["ass_fontname"] = spec_hint["ass_fontname"]
        cfg["ass_bold"] = spec_hint["ass_bold"]
        cfg["fontfile"] = spec_hint["open_fallback_slug"]
        cfg["remapped"] = True
        cfg["original_fontfile"] = orig_slug
        return cfg

    cfg["remapped"] = False
    cfg["original_fontfile"] = orig_slug
    return cfg


def classify_audio_genre(
    study_report: Dict[str, Any],
    *,
    genre_hint: str = "auto",
    title_or_brief: str = "",
) -> Dict[str, Any]:
    """
    Deterministic weighted classifier + tie-break + `spoken_word_or_general` fallback across all 7 genres.
    """
    presets = load_genre_presets()
    tie_order = tuple(presets.get("tie_break_order", VALID_GENRES))
    genres_cfg = presets["genres"]

    hint_norm = str(genre_hint or "auto").strip().lower()
    if hint_norm and hint_norm != "auto":
        if hint_norm not in genres_cfg:
            raise ValueError(f"Unsupported genre_hint {genre_hint!r}. Valid: {list(VALID_GENRES)}")
        return {
            "genre": hint_norm,
            "confidence": 1.0,
            "classification_source": "user_override",
            "scores": {g: (1.0 if g == hint_norm else 0.0) for g in tie_order},
            "reasons": [f"Explicit user genre override '{hint_norm}'."],
        }

    loud = study_report.get("loudness") or {}
    sub_b = study_report.get("sub_bands") or {}
    rhythm = study_report.get("rhythm") or {}
    speech = study_report.get("speech_analysis") or {}
    transcript = study_report.get("transcript") or {}

    is_silent = bool(loud.get("is_silent", False))
    sub_info = sub_b.get("sub_chest_35_130_hz") or {}
    voc_info = sub_b.get("vocal_300_3400_hz") or {}
    perc_info = sub_b.get("perc_4000_10000_hz") or {}

    sub_ratio = float(sub_info.get("energy_ratio", 0.0))
    sub_reg = float(sub_info.get("regularity", 0.0))
    vocal_ratio = float(voc_info.get("energy_ratio", 0.0))
    mod_idx = float(voc_info.get("modulation_index", 0.0))
    perc_ratio = float(perc_info.get("energy_ratio", 0.0))

    bpm = float(rhythm.get("bpm", 0.0))
    is_rubato = bool(rhythm.get("is_rubato", True))
    tempo_conf = float(rhythm.get("tempo_confidence", 0.0))

    silence_ratio = float(speech.get("silence_ratio", 0.0))
    mean_island_s = float(speech.get("mean_island_s", 0.0))
    turn_density = float(speech.get("turn_switch_density", 0.0))

    transcript_txt = str(transcript.get("full_text", "") or "").strip()
    combined_txt = f"{title_or_brief} {transcript_txt}".strip()
    combined_low = combined_txt.lower()

    lexical_hits: Dict[str, List[str]] = {}
    for gid in tie_order:
        g_cfg = genres_cfg[gid]
        hits: List[str] = []
        for kw in g_cfg.get("keywords_ar", []):
            if kw and kw in combined_txt:
                hits.append(kw)
        for kw in g_cfg.get("keywords_en", []):
            if kw and re.search(rf"(?<!\w){re.escape(kw.lower())}(?!\w)", combined_low):
                hits.append(kw)
        if hits:
            lexical_hits[gid] = hits

    has_lexical_context = bool(lexical_hits)
    cls_source = "transcript_plus_dsp" if has_lexical_context else "dsp_only"

    if is_silent:
        scores = {g: (0.45 if g == "spoken_word_or_general" else 0.0) for g in tie_order}
        return {
            "genre": "spoken_word_or_general",
            "confidence": 0.45,
            "classification_source": cls_source,
            "scores": scores,
            "reasons": ["Input audio is silent (is_silent=True); deterministic fallback to spoken_word_or_general."],
        }

    raw_scores: Dict[str, float] = {g: 0.0 for g in tie_order}
    reasons: List[str] = []

    # 1. latmiya_hussainiya (Rhythmic chest-latm OR 0-BPM Nai vocal lament)
    lat_rhythmic = 0.0
    if not is_rubato:
        if sub_ratio >= 0.30:
            lat_rhythmic += 0.40
        elif sub_ratio >= 0.18:
            lat_rhythmic += 0.24
        else:
            lat_rhythmic -= 0.35
        if sub_reg >= 0.45:
            lat_rhythmic += 0.26
        if perc_ratio <= 0.02:
            lat_rhythmic += 0.22
        elif perc_ratio <= 0.12:
            lat_rhythmic += 0.06
        else:
            lat_rhythmic -= 0.25
        if perc_ratio >= 0.04 and sub_ratio < 0.30:
            lat_rhythmic -= 0.25
        if vocal_ratio >= 0.28:
            lat_rhythmic += 0.12
        if 54.0 <= bpm <= 140.0:
            lat_rhythmic += 0.10
        if mod_idx >= 0.20:
            lat_rhythmic += 0.08
        elif mod_idx < 0.18:
            lat_rhythmic -= 0.45
    lat_nai = 0.0
    if is_rubato and mean_island_s >= 4.0 and silence_ratio < 0.16 and perc_ratio < 0.10:
        if vocal_ratio >= 0.62 and silence_ratio < 0.08 and mod_idx <= 0.36:
            lat_nai = 0.94
        elif sub_ratio >= 0.40 and vocal_ratio >= 0.35 and perc_ratio < 0.04:
            lat_nai = 0.90
    raw_scores["latmiya_hussainiya"] = max(0.0, max(lat_rhythmic, lat_nai))

    # 2. islamic_nasheed (Vocal syllabic chant + warm Daf/mid-low pulse, no harsh hats)
    nas_score = 0.0
    if vocal_ratio >= 0.40:
        nas_score += 0.20
    if mod_idx >= 0.25:
        nas_score += 0.28
    else:
        nas_score -= 0.40
    if 0.12 <= sub_ratio < 0.32:
        nas_score += 0.22
    elif 0.02 <= sub_ratio < 0.12:
        nas_score += 0.18
    elif sub_ratio >= 0.32:
        nas_score -= 0.25
    if perc_ratio <= 0.05:
        nas_score += 0.18
    elif perc_ratio <= 0.22:
        nas_score += 0.10
    else:
        nas_score -= 0.25
    if not is_rubato and 60.0 <= bpm <= 122.0:
        nas_score += 0.22
    elif is_rubato and vocal_ratio >= 0.55 and mod_idx > 0.36 and silence_ratio < 0.12:
        nas_score += 0.35
    if perc_ratio >= 0.07 and bpm > 122.0:
        nas_score -= 0.30
    raw_scores["islamic_nasheed"] = max(0.0, nas_score)

    # 3. song_vocal (Full-band vocal song with percussion & clear tempo)
    song_score = 0.0
    if vocal_ratio >= 0.32:
        song_score += 0.18
    if mod_idx >= 0.26:
        song_score += 0.28
    else:
        song_score -= 0.35
    if perc_ratio >= 0.18:
        song_score += 0.32
    elif perc_ratio >= 0.06:
        song_score += 0.24
    else:
        song_score -= 0.40
    if not is_rubato and tempo_conf >= 0.25:
        song_score += 0.22
    if bpm >= 115.0:
        song_score += 0.08
    raw_scores["song_vocal"] = max(0.0, song_score)

    # 4. instrumental_music (Rhythmic with low vocal_modulation_index or low vocal_ratio)
    inst_score = 0.0
    if not is_rubato and tempo_conf >= 0.22:
        inst_score += 0.28
    else:
        inst_score -= 0.30
    if mod_idx < 0.20:
        inst_score += 0.40
    elif mod_idx < 0.25:
        inst_score += 0.28
    else:
        inst_score -= 0.35
    if vocal_ratio < 0.35:
        inst_score += 0.26
    elif mod_idx < 0.25 and (perc_ratio >= 0.02 or sub_ratio < 0.15):
        inst_score += 0.28
    if sub_ratio >= 0.30 and perc_ratio < 0.02:
        inst_score -= 0.40
    raw_scores["instrumental_music"] = max(0.0, inst_score)

    # 5. lecture_khutbah (0-BPM single-speaker sustained islands, breath pauses)
    lec_score = 0.0
    if is_rubato:
        lec_score += 0.24
    else:
        lec_score -= 0.45
    if vocal_ratio >= 0.48:
        lec_score += 0.14
    if mod_idx >= 0.28:
        lec_score += 0.20
    else:
        lec_score -= 0.20
    if perc_ratio < 0.15:
        lec_score += 0.08
    if mean_island_s >= 2.2:
        lec_score += 0.26
    elif mean_island_s >= 1.8:
        lec_score += 0.16
    else:
        lec_score -= 0.25
    if turn_density < 0.18:
        lec_score += 0.16
    else:
        lec_score -= 0.25
    if 0.05 <= silence_ratio <= 0.35:
        lec_score += 0.14
    elif silence_ratio > 0.35:
        lec_score -= 0.28
    if sub_ratio >= 0.40 and silence_ratio < 0.16:
        lec_score -= 0.42
    raw_scores["lecture_khutbah"] = max(0.0, lec_score)

    # 6. podcast_dialogue (0-BPM alternating-register multi-speaker turns)
    pod_score = 0.0
    if is_rubato:
        pod_score += 0.22
    else:
        pod_score -= 0.45
    if vocal_ratio >= 0.45:
        pod_score += 0.14
    if mod_idx >= 0.28:
        pod_score += 0.20
    if perc_ratio < 0.15:
        pod_score += 0.08
    if turn_density >= 0.25:
        pod_score += 0.44
    elif turn_density >= 0.18:
        pod_score += 0.34
    else:
        pod_score -= 0.30
    if 0.5 <= mean_island_s <= 2.6:
        pod_score += 0.12
    raw_scores["podcast_dialogue"] = max(0.0, pod_score)

    # 7. spoken_word_or_general (Sparse dramatic speech or fallback)
    spk_score = 0.0
    if is_rubato:
        spk_score += 0.22
    else:
        spk_score -= 0.40
    if mod_idx >= 0.22:
        spk_score += 0.18
    if silence_ratio > 0.35:
        spk_score += 0.42
    if mean_island_s < 2.0 and turn_density < 0.18 and silence_ratio >= 0.20:
        spk_score += 0.26
    if perc_ratio < 0.15:
        spk_score += 0.08
    raw_scores["spoken_word_or_general"] = max(0.0, spk_score)

    for gid, hits in lexical_hits.items():
        raw_scores[gid] += 0.35
        reasons.append(f"Lexical domain match for '{gid}': {hits[:4]}")

    scores_norm = {g: round(min(1.0, max(0.0, raw_scores[g])), 4) for g in tie_order}
    max_score = max(scores_norm.values())
    if max_score < 0.42:
        chosen = "spoken_word_or_general"
        reasons.append(f"Max genre score {max_score:.2f} < 0.42 threshold; fallback to spoken_word_or_general.")
    else:
        chosen = max(tie_order, key=lambda g: (scores_norm[g], -tie_order.index(g)))
        reasons.append(
            f"DSP profile: bpm={bpm}, rubato={is_rubato}, sub={sub_ratio:.2f}, voc={vocal_ratio:.2f}, "
            f"perc={perc_ratio:.2f}, mod_idx={mod_idx:.2f}, sil={silence_ratio:.2f}, "
            f"mean_island={mean_island_s:.2f}s, turn_density={turn_density:.2f}"
        )

    return {
        "genre": chosen,
        "confidence": scores_norm[chosen],
        "classification_source": cls_source,
        "scores": scores_norm,
        "reasons": reasons,
    }


def select_design_school_for_genre(
    genre: str,
    study_report: Dict[str, Any],
    *,
    design_school_override: Optional[str] = None,
) -> Dict[str, Any]:
    """Select one of the 50 Design Schools tailored to the genre and acoustic energy profile."""
    if design_school_override:
        found = resolve_design_school(design_school_override)
        if found is None:
            raise ValueError(f"Unknown design_school '{design_school_override}' (expected one of 50 Design Schools).")
        return found

    presets = load_genre_presets()["genres"]
    default_id = presets.get(genre, {}).get("design_school", "editorial_magazine")

    if genre == "instrumental_music":
        sub_b = study_report.get("sub_bands") or {}
        rhythm = study_report.get("rhythm") or {}
        sub_r = float((sub_b.get("sub_chest_35_130_hz") or {}).get("energy_ratio", 0.0))
        perc_r = float((sub_b.get("perc_4000_10000_hz") or {}).get("energy_ratio", 0.0))
        bpm = float(rhythm.get("bpm", 0.0))
        if sub_r >= 0.30:
            default_id = "dark_mode_oled"
        elif perc_r >= 0.20 and bpm >= 122.0:
            default_id = "synthwave_outrun"
        elif bpm >= 115.0:
            default_id = "cyberpunk"
        elif rhythm.get("is_rubato"):
            default_id = "aurora_ui"
        else:
            default_id = "hud_fui"

    found = resolve_design_school(default_id)
    if found is not None:
        return found
    return {
        "id": default_id,
        "name_en": default_id.replace("_", " ").title(),
        "family": "editorial_kinetic_illustrative",
        "palette_hints": ["#0B0F19", "#F8FAFC", "#38BDF8"],
        "arabic_font_pairing": {
            "headline": "Cairo",
            "body": "IBM Plex Sans Arabic",
            "open_fallback_headline": "Cairo",
            "open_fallback_body": "IBM Plex Sans Arabic",
        },
    }


def _strip_marks(text: str) -> str:
    return _HARAKAT_STRIP_RE.sub("", str(text or ""))


def sanitize_em_dash(text: str) -> str:
    """Replace em-dash (`—`) with clean `·` separator across display fonts."""
    s = str(text or "").replace("\u2014", " · ").replace("—", " · ")
    return re.sub(r"\s{2,}", " ", s).strip()


def apply_aref_ruqaa_zwj_guard(text: str) -> str:
    """Insert ZWJ before `ة` when preceded by a connecting Arabic letter for Aref Ruqaa."""
    chars = list(str(text or ""))
    out: List[str] = []
    for i, ch in enumerate(chars):
        if ch == "ة" and i > 0:
            prev_base = ""
            for j in range(len(out) - 1, -1, -1):
                if out[j] in ("\u200D", "\u200C") or _HARAKAT_STRIP_RE.match(out[j]):
                    continue
                prev_base = out[j]
                break
            if prev_base and _AR_LETTER_RE.match(prev_base) and prev_base not in _RIGHT_JOIN_ONLY:
                if not out or out[-1] != ZWJ:
                    out.append(ZWJ)
        out.append(ch)
    return "".join(out)


def has_yeh_noon_ending(text: str) -> bool:
    """Detect Arabic words ending in `-ين` for TS Zunburk VF guard."""
    stripped = _HARAKAT_STRIP_RE.sub("", str(text or ""))
    words = re.findall(r"[\u0621-\u064A]+", stripped)
    return any(_YEH_NOON_END_RE.search(w) for w in words)


def isolate_bidi_ltr_tokens(text: str) -> str:
    """Wrap LTR numbers/timestamps/URLs/handles with LRI..PDI inside RTL lines."""
    cleaned = sanitize_em_dash(text)
    if not cleaned or (LRI in cleaned and PDI in cleaned):
        return cleaned

    def _repl(match: re.Match[str]) -> str:
        tok = match.group(0).strip()
        return f"{LRI}{tok}{PDI}"

    return _BIDI_LTR_RE.sub(_repl, cleaned)


def _estimate_line_width_px(line: str, font_size_px: int, outline_px: int = 4) -> float:
    vis = _strip_marks(line)
    if not vis:
        return 0.0
    width = 0.0
    for ch in vis:
        if ch.isspace():
            width += font_size_px * 0.25
        elif ch in ("·", "|", ".", ",", "،", ":", "!", "/"):
            width += font_size_px * 0.26
        elif ch in ("W", "M"):
            width += font_size_px * 0.95
        elif "A" <= ch <= "Z":
            width += font_size_px * 0.72
        elif "a" <= ch <= "z" or ch.isdigit() or ch == "%":
            width += font_size_px * 0.56
        elif ch in _AR_NARROW_LETTERS:
            width += font_size_px * 0.26
        elif ch in _AR_WIDE_LETTERS:
            width += font_size_px * 0.46
        else:
            width += font_size_px * 0.40
    return width + (outline_px * 2.5)


def _chunk_long_latin_token(token: str, font_size_px: int, max_width_px: int) -> List[str]:
    """Deterministically wrap oversized pure-Latin/numeric tokens without hyphenation or Arabic splitting."""
    if _AR_LETTER_RE.search(token) or _estimate_line_width_px(token, font_size_px) <= max_width_px:
        return [token]
    chunks: List[str] = []
    cur = ""
    for ch in token:
        cand = cur + ch
        if cur and _estimate_line_width_px(cand, font_size_px) > max_width_px:
            chunks.append(cur)
            cur = ch
        else:
            cur = cand
    if cur:
        chunks.append(cur)
    return chunks or [token]


def _optical_scale_for_family(family_name: str) -> float:
    """Return optical x-height compensation multiplier so script/naskh fonts match geometric display scale."""
    low = str(family_name or "").strip().lower()
    if "scheherazade" in low:
        return 1.24
    if any(tok in low for tok in ("amiri", "arslan", "decotype", "urdu")):
        return 1.18
    if "ruqaa" in low:
        return 1.16
    if any(tok in low for tok in ("messiri", "reem kufi", "reemkufi")):
        return 1.10
    if "lyon" in low:
        return 1.04
    return 1.00


def _size_key_for_format(fmt: str) -> str:
    if fmt == "9:16":
        return "size_px_9x16"
    if fmt == "4:5":
        return "size_px_4x5"
    if fmt == "1:1":
        return "size_px_1x1"
    return "size_px_16x9"


def resolve_font_profile(
    genre: str,
    editing_style: str,
    is_rubato: bool,
    *,
    font_profile: str = "auto",
    hook_font: Optional[str] = None,
    caption_font: Optional[str] = None,
    registry: Optional[Dict[str, Any]] = None,
    presets: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any], Dict[str, Any]]:
    """
    Resolve diverse Arabic font pairing `(profile_id, hook_res, cap_res)` across 8 curated profiles.
    Honors explicit `font_profile`, `hook_font`, or `caption_font` overrides while preserving
    `open_fallback_slug` remapping on 29-OFL CI vaults and keeping <= 2 Arabic families.
    """
    pr = presets if presets is not None else load_genre_presets()
    profiles = pr.get("font_profiles") or {}
    norm_prof = str(font_profile or "auto").strip().lower()

    if norm_prof and norm_prof != "auto":
        if norm_prof not in VALID_FONT_PROFILES or norm_prof not in profiles:
            raise ValueError(f"Unsupported font_profile {font_profile!r}. Valid: {list(VALID_FONT_PROFILES)}")
        chosen_id = norm_prof
    elif genre == "latmiya_hussainiya":
        chosen_id = (
            "sacred_naskh"
            if (is_rubato or editing_style == "narrative_cinematic")
            else "kufi_monumental"
        )
    elif genre == "islamic_nasheed":
        chosen_id = "sacred_naskh" if editing_style == "narrative_cinematic" else "ruqaa_calligraphy"
    elif genre == "song_vocal":
        chosen_id = "modern_kinetic" if editing_style in ("amv_vfx_beat_sync", "short_form_retention") else "prestige_editorial"
    elif genre == "instrumental_music":
        chosen_id = "contemporary_clean"
    elif genre == "lecture_khutbah":
        chosen_id = "tech_broadcast"
    elif genre == "podcast_dialogue":
        chosen_id = "modern_kinetic"
    else:
        chosen_id = "ruqaa_calligraphy" if editing_style == "narrative_cinematic" else "prestige_editorial"

    g_fonts = (pr.get("genres", {}).get(genre, {}) or {}).get("fonts") or {}
    prof_cfg = profiles.get(chosen_id) or {}
    base_hook = dict(g_fonts.get("hook") or {})
    base_cap = dict(g_fonts.get("caption") or {})
    if prof_cfg.get("hook"):
        ph = prof_cfg["hook"]
        if ph.get("family") and ph.get("family") != base_hook.get("family"):
            base_hook = {k: v for k, v in base_hook.items() if not k.startswith("size_px_")}
        merged_hook = {**base_hook, **ph}
    else:
        merged_hook = base_hook
    if prof_cfg.get("caption"):
        pc = prof_cfg["caption"]
        if pc.get("family") and pc.get("family") != base_cap.get("family"):
            base_cap = {k: v for k, v in base_cap.items() if not k.startswith("size_px_")}
        merged_cap = {**base_cap, **pc}
    else:
        merged_cap = base_cap

    if hook_font and str(hook_font).strip():
        hf_val = str(hook_font).strip()
        merged_hook["fontfile"] = hf_val
        merged_hook.pop("ass_fontname", None)
        merged_hook.pop("family", None)
        merged_hook.pop("optical_scale", None)
    if caption_font and str(caption_font).strip():
        cf_val = str(caption_font).strip()
        merged_cap["fontfile"] = cf_val
        merged_cap.pop("ass_fontname", None)
        merged_cap.pop("family", None)
        merged_cap.pop("optical_scale", None)

    hook_res = resolve_font_asset(merged_hook, registry=registry)
    cap_res = resolve_font_asset(merged_cap, registry=registry)
    hook_res["optical_scale"] = float(merged_hook.get("optical_scale") or _optical_scale_for_family(hook_res.get("family", "")))
    cap_res["optical_scale"] = float(merged_cap.get("optical_scale") or _optical_scale_for_family(cap_res.get("family", "")))
    return chosen_id, hook_res, cap_res


def resolve_typography_motion(
    genre: str,
    editing_style: str,
    typography_motion: str = "auto",
) -> str:
    """Resolve one of the 6 RTL-safe kinetic typography presets."""
    norm = str(typography_motion or "auto").strip().lower()
    if norm and norm != "auto":
        if norm not in VALID_TYPOGRAPHY_MOTIONS:
            raise ValueError(f"Unsupported typography_motion {typography_motion!r}. Valid: {list(VALID_TYPOGRAPHY_MOTIONS)}")
        return norm
    if editing_style == "amv_vfx_beat_sync":
        return "beat_scale_pulse"
    if editing_style in ("short_form_retention", "commercial_promo"):
        return "punch_pop"
    if editing_style in ("educational_talking_head", "documentary_interview"):
        return "editorial_slide"
    if genre in ("latmiya_hussainiya", "islamic_nasheed"):
        return "cinematic_fade_rise"
    return "soft_glow_reveal"


def resolve_motion_graphics_mode(
    genre: str,
    editing_style: str,
    motion_graphics: str = "auto",
    *,
    is_zero_word: bool = False,
) -> str:
    """Resolve motion-graphics overlay tier: 'none', 'subtle', or 'dynamic'."""
    norm = str(motion_graphics or "auto").strip().lower()
    if norm and norm != "auto":
        if norm not in VALID_MOTION_GRAPHICS:
            raise ValueError(f"Unsupported motion_graphics {motion_graphics!r}. Valid: {list(VALID_MOTION_GRAPHICS)}")
        return norm
    if is_zero_word:
        return "none"
    if editing_style in ("amv_vfx_beat_sync", "short_form_retention", "commercial_promo"):
        return "dynamic"
    if genre in ("lecture_khutbah", "podcast_dialogue"):
        return "subtle"
    return "subtle"


def _balance_two_lines(words: List[str], font_size_px: int, max_width_px: int) -> Optional[List[str]]:
    """If `words` fit cleanly onto 2 lines, return the split minimizing visual width imbalance."""
    if len(words) < 2:
        return None
    best_score: float = float("inf")
    best_lines: Optional[List[str]] = None
    for split_i in range(1, len(words)):
        ln1 = " ".join(words[:split_i])
        ln2 = " ".join(words[split_i:])
        w1 = _estimate_line_width_px(ln1, font_size_px)
        w2 = _estimate_line_width_px(ln2, font_size_px)
        if w1 <= max_width_px and w2 <= max_width_px:
            score = abs(w1 - w2) + (40.0 if len(words[:split_i]) == 1 and len(words) >= 4 else 0.0) + (40.0 if len(words[split_i:]) == 1 and len(words) >= 4 else 0.0)
            if best_lines is None or score < best_score:
                best_score = score
                best_lines = [ln1, ln2]
    return best_lines


def partition_safe_lines(
    text: str,
    font_size_px: int,
    *,
    max_width_px: int,
    max_words_per_line: int = 4,
    max_chars_per_line: int = 24,
    max_lines: int = 2,
    font_floor_px: Optional[int] = None,
) -> List[List[str]]:
    """
    Wrap text into 1..N balanced bursts of <= `max_lines` lines respecting `max_width_px`.
    - Keeps hemistichs separated by `·` together on 2 balanced lines whenever they fit at `eff_floor_px`.
    - Recursively wraps multi-part or ultra-long hemistichs without stranding `·` as a literal token.
    - Balances 2-line wraps to eliminate orphan 1-word trailing bursts.
    - Long pure-Latin/numeric tokens wrap deterministically without splitting cursive Arabic words.
    """
    cleaned = sanitize_em_dash(text)
    if _MIDLINE_COLOR_RE.search(cleaned):
        raise ValueError("Mid-line ASS color tags are forbidden in RTL lines.")
    if not cleaned.strip():
        return []

    eff_floor_px = (
        min(font_size_px, max(38, int(font_floor_px)))
        if font_floor_px is not None
        else max(38, int(round(font_size_px * 0.80)))
    )

    # 1. Single-line fast path if everything fits comfortably
    if _estimate_line_width_px(cleaned, font_size_px) <= max_width_px and len(cleaned.split()) <= max(max_words_per_line, 5) and len(_strip_marks(cleaned)) <= max(max_chars_per_line, 28):
        return [[cleaned]]

    # 2. Hemistich separator (`·`) fast path: keep both halves on 1 unified 2-line card
    if "·" in cleaned and max_lines >= 2:
        parts = [p.strip() for p in cleaned.split("·") if p.strip()]
        if len(parts) == 2:
            w0 = _estimate_line_width_px(parts[0], eff_floor_px)
            w1 = _estimate_line_width_px(parts[1], eff_floor_px)
            if w0 <= max_width_px and w1 <= max_width_px:
                return [[parts[0], parts[1]]]
        if parts:
            collected_lines: List[str] = []
            for part in parts:
                sub_bursts = partition_safe_lines(
                    part,
                    font_size_px,
                    max_width_px=max_width_px,
                    max_words_per_line=max_words_per_line,
                    max_chars_per_line=max_chars_per_line,
                    max_lines=max_lines,
                    font_floor_px=eff_floor_px,
                )
                for sb in sub_bursts:
                    collected_lines.extend(sb)
            if collected_lines:
                return [collected_lines[i : i + max_lines] for i in range(0, len(collected_lines), max_lines)]

    raw_words = [w for w in cleaned.split() if w.strip() and (max_lines == 1 or w != "·")]
    if not raw_words:
        return []

    words: List[str] = []
    for w in raw_words:
        words.extend(_chunk_long_latin_token(w, font_size_px, max_width_px))

    # 3. Balanced 2-line fast path prevents stranding a 1-word orphan into a second burst
    if max_lines >= 2 and 2 <= len(words) <= max(max_words_per_line * 2, 8):
        bal = _balance_two_lines(words, font_size_px, max_width_px)
        if bal is not None:
            return [bal]

    lines: List[str] = []
    cur: List[str] = []
    for w in words:
        candidate = " ".join(cur + [w])
        cand_chars = len(_strip_marks(candidate))
        cand_w = _estimate_line_width_px(candidate, font_size_px)
        if not cur:
            cur.append(w)
        elif (
            len(cur) + 1 <= max_words_per_line
            and cand_chars <= max_chars_per_line
            and cand_w <= max_width_px
        ):
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))

    return [lines[i : i + max_lines] for i in range(0, len(lines), max_lines)]


def _burst_weight(lines: Sequence[str]) -> float:
    """Estimate relative spoken duration weight for proportional multi-burst cue timing."""
    joined = " ".join(lines)
    chars = len(_strip_marks(joined).replace(" ", ""))
    words = len([w for w in joined.split() if w.strip()])
    return float(max(4, chars + 2 * words))


def audit_transcript_audio_sync(
    study_report: Dict[str, Any],
    subtitle_events: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Audit caption start/end timing against DSP `speech_islands` and `silence_intervals`
    to detect early-lead ("text faster than voice") cues before rendering.
    """
    captions = [ev for ev in subtitle_events if str(ev.get("zone", "caption")).lower() != "hook"]
    if not captions:
        return {
            "passed": True,
            "checked_cues": 0,
            "early_lead_s": 0.0,
            "first_speech_s": None,
            "first_caption_s": None,
            "silence_overlap_cues": 0,
            "warnings": [],
        }

    speech = study_report.get("speech_analysis") or {}
    islands = list(speech.get("speech_islands") or [])
    silences = list(speech.get("silence_intervals") or [])
    first_speech_s = round(float(islands[0]["start_s"]), 3) if islands else None
    first_cap_s = round(min(float(c["start_s"]) for c in captions), 3)

    early_lead_s = 0.0
    warnings: List[str] = []
    if first_speech_s is not None:
        early_lead_s = round(max(0.0, first_speech_s - first_cap_s), 3)
        if early_lead_s > 0.50:
            warnings.append(
                f"First caption starts at {first_cap_s:.2f}s, {early_lead_s:.2f}s before first speech onset ({first_speech_s:.2f}s)."
            )

    sil_overlap = 0
    for ev in captions:
        st = float(ev["start_s"])
        for sil in silences:
            s0 = float(sil.get("start_s", 0.0))
            s1 = float(sil.get("end_s", 0.0))
            if s0 + 0.05 <= st <= s1 - 0.15:
                sil_overlap += 1
                break

    if sil_overlap:
        warnings.append(f"{sil_overlap} caption cue(s) start inside detected silence intervals.")

    return {
        "passed": early_lead_s <= 0.50,
        "checked_cues": len(captions),
        "early_lead_s": early_lead_s,
        "first_speech_s": first_speech_s,
        "first_caption_s": first_cap_s,
        "silence_overlap_cues": sil_overlap,
        "warnings": warnings,
    }


def _hex_to_ass_bgr(hex_color: str, alpha: int = 0) -> str:
    clean = str(hex_color).strip().lstrip("#")
    if len(clean) != 6:
        raise ValueError(f"Expected #RRGGBB hex color, got {hex_color!r}")
    rr = int(clean[0:2], 16)
    gg = int(clean[2:4], 16)
    bb = int(clean[4:6], 16)
    return f"&H{alpha:02X}{bb:02X}{gg:02X}{rr:02X}"


def _format_ass_time(sec: float) -> str:
    total_cs = max(0, int(round(sec * 100)))
    h = total_cs // 360000
    rem = total_cs % 360000
    m = rem // 6000
    rem %= 6000
    s = rem // 100
    cs = rem % 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _format_srt_time(sec: float) -> str:
    total_ms = max(0, int(round(sec * 1000)))
    h = total_ms // 3600000
    rem = total_ms % 3600000
    m = rem // 60000
    rem %= 60000
    s = rem // 1000
    ms = rem % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _parse_ass_time(ts: str) -> float:
    parts = ts.strip().split(":")
    return int(parts[0]) * 3600.0 + int(parts[1]) * 60.0 + float(parts[2])


def resolve_editing_style(
    genre: str,
    is_rubato: bool,
    fmt: str,
    editing_style: str = "auto",
) -> str:
    """Resolve one of the 6 editing styles deterministically from `(genre, is_rubato, fmt)` or explicit override."""
    norm = str(editing_style or "auto").strip().lower()
    if norm and norm != "auto":
        if norm not in VALID_EDITING_STYLES:
            raise ValueError(f"Unsupported editing_style {editing_style!r}. Valid: {list(VALID_EDITING_STYLES)}")
        return norm

    if genre == "latmiya_hussainiya":
        if is_rubato:
            return "narrative_cinematic"
        return "short_form_retention" if fmt == "9:16" else "amv_vfx_beat_sync"
    if genre == "islamic_nasheed":
        return "narrative_cinematic" if is_rubato else "short_form_retention"
    if genre in ("song_vocal", "instrumental_music"):
        return "amv_vfx_beat_sync"
    if genre == "lecture_khutbah":
        return "educational_talking_head"
    if genre == "podcast_dialogue":
        return "documentary_interview"
    return "short_form_retention" if fmt == "9:16" else "narrative_cinematic"


def resolve_text_box_style(editing_style: str, text_box: str = "auto", *, is_zero_word: bool = False) -> str:
    """Resolve adaptive Text Box chrome style tailored to the active editing style."""
    norm = str(text_box or "auto").strip().lower()
    if norm not in VALID_TEXT_BOX_STYLES:
        raise ValueError(f"Unsupported text_box {text_box!r}. Valid: {list(VALID_TEXT_BOX_STYLES)}")
    if is_zero_word or norm == "none":
        return "none"
    if norm != "auto":
        return norm
    if editing_style == "narrative_cinematic":
        return "sanctuary_filigree"
    if editing_style == "short_form_retention":
        return "dramatic_ribbon"
    if editing_style in ("amv_vfx_beat_sync", "commercial_promo"):
        return "kinetic_brackets"
    return "editorial_card"


def resolve_lower_third_config(
    genre: str,
    editing_style: str,
    *,
    lower_third: str = "auto",
    title: str = "",
    subtitle: str = "",
    presets: Optional[Dict[str, Any]] = None,
    is_zero_word: bool = False,
) -> Dict[str, Any]:
    """Resolve broadcast Lower Third identification card configuration."""
    norm = str(lower_third or "auto").strip().lower()
    if norm not in VALID_LOWER_THIRD_MODES:
        raise ValueError(f"Unsupported lower_third {lower_third!r}. Valid: {list(VALID_LOWER_THIRD_MODES)}")
    t_str = sanitize_em_dash(title)
    s_str = sanitize_em_dash(subtitle)
    if is_zero_word or norm == "none":
        return {"enabled": False, "title": "", "subtitle": "", "start_s": 0.0, "end_s": 0.0}
    if norm == "auto" and not t_str and not s_str:
        return {"enabled": False, "title": "", "subtitle": "", "start_s": 0.0, "end_s": 0.0}
    if not t_str:
        pr = presets if presets is not None else load_genre_presets()
        g_name = str(((pr.get("genres") or {}).get(genre) or {}).get("name_ar") or genre)
        t_str = g_name
    if not s_str:
        style_ar_map = {
            "narrative_cinematic": "إخراج سينمائي",
            "short_form_retention": "مونتاج تفاعلي",
            "amv_vfx_beat_sync": "مونتاج إيقاعي",
            "commercial_promo": "عرض بصري",
            "educational_talking_head": "محتوى معرفي",
            "documentary_interview": "معالجة وثائقية",
        }
        s_str = style_ar_map.get(editing_style, "إخراج بصري")
    return {"enabled": True, "title": t_str, "subtitle": s_str, "start_s": 0.65, "end_s": 6.20}


def _pick_anti_repeat_transition(candidates: Sequence[str], used_tx: List[str], idx: int) -> str:
    """Choose a pro non-slide transition from `candidates` minimizing repeats across scene boundaries."""
    pool = [c for c in candidates if c] or ["dissolve", "fadegrays", "hblur", "fadeblack"]
    unused = [c for c in pool if c not in used_tx]
    if unused:
        chosen = unused[0]
    else:
        non_prev = [c for c in pool if not used_tx or c != used_tx[-1]]
        chosen = (non_prev or pool)[idx % len(non_prev or pool)]
    used_tx.append(chosen)
    return chosen


def _build_timeline_cuts(
    study_report: Dict[str, Any],
    genre: str,
    duration_s: float,
    *,
    editing_style: Optional[str] = None,
    style_cfg: Optional[Dict[str, Any]] = None,
    subtitle_events: Optional[Sequence[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    rhythm = study_report.get("rhythm") or {}
    sections = study_report.get("sections") or []
    speech = study_report.get("speech_analysis") or {}
    islands = speech.get("speech_islands") or []
    dramatic_peaks = list(study_report.get("dramatic_peaks") or [])
    ts_blk = study_report.get("timeline_series") or {}
    ts_times = [float(x) for x in (ts_blk.get("times_s") or [])]
    ts_rms = [float(x) for x in (ts_blk.get("rms_norm") or [])]

    is_rubato = bool(rhythm.get("is_rubato", True))
    beats = [float(x) for x in (rhythm.get("beats_s") or [])]
    downbeats = [float(x) for x in (rhythm.get("downbeats_s") or [])]
    onset_peaks = [float(x) for x in (rhythm.get("onset_peaks_s") or [])]
    if not onset_peaks and dramatic_peaks:
        onset_peaks = [float(p.get("time_s", 0.0)) for p in dramatic_peaks]

    cadence_pair = list((style_cfg or {}).get("cut_cadence_s") or [])
    min_cadence = float(cadence_pair[0]) if len(cadence_pair) >= 2 else 0.8
    max_cadence = float(cadence_pair[1]) if len(cadence_pair) >= 2 else 6.0
    base_trans_s = float((style_cfg or {}).get("transition_s", 0.30))
    trans_palette = list((style_cfg or {}).get("transition_palette") or [])
    if not trans_palette:
        trans_palette = ["dissolve", "fadeblack", "fade", "hblur", "zoomin"]

    # Collect caption onsets (excluding hook title at t=0) for lyric-locked scene editing
    cap_events = [
        ev for ev in (subtitle_events or [])
        if str(ev.get("zone", "caption")).lower() != "hook" and float(ev.get("start_s", 0.0)) >= 0.0
    ]
    cap_onsets = sorted(set(round(float(ev["start_s"]), 3) for ev in cap_events))

    def _snap_to_peak(t_val: float, radius_s: float = 0.28) -> float:
        pool = beats if (not is_rubato and beats) else onset_peaks
        if not pool:
            return round(t_val, 3)
        best = min(pool, key=lambda p: abs(p - t_val))
        return round(best, 3) if abs(best - t_val) <= radius_s else round(t_val, 3)

    cut_times: List[float] = [0.0]
    if cap_onsets and len(cap_onsets) >= 3 and genre in ("latmiya_hussainiya", "islamic_nasheed", "song_vocal", "spoken_word_or_general"):
        min_gap = max(1.6, min(3.0, min_cadence * 0.72))
        for raw_t in cap_onsets:
            snapped = _snap_to_peak(raw_t, radius_s=0.25)
            if snapped - cut_times[-1] >= min_gap and duration_s - snapped >= 0.8:
                cut_times.append(snapped)
    elif not is_rubato and len(beats) >= 4 and editing_style in (None, "amv_vfx_beat_sync", "short_form_retention", "commercial_promo"):
        stride = 4 if genre in ("latmiya_hussainiya", "islamic_nasheed") else 2
        if editing_style == "amv_vfx_beat_sync" or genre == "instrumental_music":
            stride = 2
        src_grid = downbeats if (stride == 4 and len(downbeats) >= 2) else beats[::stride]
        min_gap = max(0.8, min_cadence if editing_style == "short_form_retention" else 0.8)
        for t in src_grid:
            tf = round(float(t), 3)
            if tf - cut_times[-1] >= min_gap and duration_s - tf >= 0.5:
                cut_times.append(tf)
    elif genre in ("lecture_khutbah", "podcast_dialogue") and len(islands) >= 2:
        for isl in islands:
            tf = round(float(isl["start_s"]), 3)
            if tf - cut_times[-1] >= max(1.2, min_cadence * 0.6) and duration_s - tf >= 0.6:
                cut_times.append(tf)
    elif is_rubato and len(onset_peaks) >= 3:
        min_gap = max(1.8, min_cadence * 0.85)
        for p_t in onset_peaks:
            tf = round(float(p_t), 3)
            if tf - cut_times[-1] >= min_gap and duration_s - tf >= 0.8:
                cut_times.append(tf)
    elif len(sections) >= 2:
        for sec in sections[1:]:
            tf = round(float(sec["start_s"]), 3)
            if tf - cut_times[-1] >= max(1.0, min_cadence * 0.5) and duration_s - tf >= 0.5:
                cut_times.append(tf)

    # Subdivide overly long static gaps using strongest internal dramatic peaks / beats first
    if duration_s >= 4.0 and not (cap_onsets and len(cut_times) >= 5):
        max_gap_allowed = max(3.5, max_cadence)
        refined: List[float] = [0.0]
        bounds = cut_times + [round(duration_s, 3)]
        for i in range(len(bounds) - 1):
            b0 = bounds[i]
            b1 = bounds[i + 1]
            if b0 > refined[-1] + 0.4 and (duration_s - b0) >= 0.5:
                refined.append(b0)
            span = b1 - refined[-1]
            if span > max_gap_allowed + 1.0:
                internal_peaks = [
                    p for p in (dramatic_peaks or [])
                    if refined[-1] + 1.2 < float(p.get("time_s", 0.0)) < b1 - 1.0
                ]
                internal_peaks.sort(key=lambda p: float(p.get("intensity", 0.0)), reverse=True)
                n_sub = max(2, int(round(span / ((min_cadence + max_cadence) * 0.5))))
                chosen_sub: List[float] = []
                if internal_peaks:
                    for p in internal_peaks:
                        pt = round(float(p["time_s"]), 3)
                        if all(abs(pt - c) >= 1.2 for c in ([refined[-1], b1] + chosen_sub)):
                            chosen_sub.append(pt)
                            if len(chosen_sub) >= n_sub - 1:
                                break
                if not chosen_sub:
                    step = span / float(n_sub)
                    for k in range(1, n_sub):
                        cand = round(refined[-1] + step, 3)
                        if cand < b1 - 0.5 and (duration_s - cand) >= 0.5:
                            chosen_sub.append(cand)
                refined.extend(sorted(chosen_sub))
        cut_times = refined

    if len(cut_times) == 1 and duration_s >= 4.0:
        step = max(2.0, min(max_cadence, duration_s / 4.0))
        cur = step
        while cur < duration_s - 0.8:
            cut_times.append(round(cur, 3))
            cur += step

    motion_cycle = (
        "slow_push_in",
        "pan_drift_right",
        "gentle_pull_out",
        "pan_drift_left",
    )

    def _local_energy(t0: float, t1: float) -> int:
        if ts_times and ts_rms and len(ts_times) == len(ts_rms):
            vals = [r for t, r in zip(ts_times, ts_rms) if t0 <= t <= t1]
            if vals:
                peak_r = max(vals)
                avg_r = sum(vals) / float(len(vals))
                blended = 0.55 * avg_r + 0.45 * peak_r
                return int(max(3, min(10, round(2.5 + 7.5 * blended))))
        for sec in sections:
            if float(sec["start_s"]) <= t0 + 0.05 < float(sec["end_s"]):
                return int(sec.get("energy_level", 5))
        return 5

    def _peak_near(t_val: float, radius_s: float = 0.45) -> Optional[Dict[str, Any]]:
        near = [p for p in dramatic_peaks if abs(float(p.get("time_s", -99.0)) - t_val) <= radius_s]
        if not near:
            return None
        return max(near, key=lambda p: float(p.get("intensity", 0.0)))

    cuts: List[Dict[str, Any]] = []
    scale_cycle = ("MEDIUM", "WIDE", "CLOSE", "MCU")
    used_tx: List[str] = []
    impact_tx = ("fadeblack", "hblur", "zoomin", "fadegrays", "radial", "fadefast")
    for idx, st in enumerate(cut_times):
        en = cut_times[idx + 1] if idx + 1 < len(cut_times) else duration_s
        sec_label = "Verse"
        for sec in sections:
            if float(sec["start_s"]) <= st + 0.05 < float(sec["end_s"]):
                sec_label = str(sec.get("label", "Verse"))
                break
        e_level = _local_energy(st, en)
        end_peak = _peak_near(en, radius_s=0.40) if idx < len(cut_times) - 1 else None
        peak_intensity = float(end_peak.get("intensity", 0.0)) if end_peak else 0.0
        peak_kind = str(end_peak.get("kind", "")) if end_peak else ""

        if idx == len(cut_times) - 1:
            t_type = "none"
            t_dur = 0.0
            sfx_cue = "none"
        elif peak_kind == "impact" and peak_intensity >= 0.85:
            t_type = _pick_anti_repeat_transition(impact_tx, used_tx, idx)
            t_dur = round(min(0.45, max(0.28, base_trans_s * 0.85)), 3)
            sfx_cue = "sub_cinematic_thud"
        elif e_level >= 8 and not is_rubato and editing_style in (None, "amv_vfx_beat_sync", "short_form_retention"):
            t_type = _pick_anti_repeat_transition(trans_palette, used_tx, idx)
            t_dur = round(min(0.42, max(0.28, base_trans_s * 0.90)), 3)
            sfx_cue = "whoosh_soft_air" if t_type not in ("fadeblack", "fadegrays", "fadewhite") else "sub_cinematic_thud"
        else:
            t_type = _pick_anti_repeat_transition(trans_palette, used_tx, idx)
            t_dur = round(min(0.60, max(0.32, base_trans_s)), 3)
            sfx_cue = "whoosh_soft_air" if t_type in ("dissolve", "hblur", "zoomin", "radial", "fadefast", "fadeslow") else "none"

        if e_level >= 8 and (not is_rubato or peak_intensity >= 0.72):
            motion = "beat_punch_zoom"
        else:
            motion = motion_cycle[idx % len(motion_cycle)]

        cuts.append({
            "cut_index": idx + 1,
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(max(0.1, en - st), 3),
            "section_label": sec_label,
            "energy_level": e_level,
            "shot_scale": scale_cycle[idx % len(scale_cycle)],
            "camera_motion": motion,
            "transition_type": t_type,
            "transition_s": t_dur,
            "sfx_cue": sfx_cue,
            "peak_intensity": round(peak_intensity, 3),
        })
    return cuts


def _sanitize_reverence_positive_only(text: str, *, reverence: bool, allow_inst: bool) -> str:
    """Guarantee positive-only descriptors with zero forbidden party/instrument tokens."""
    out = str(text or "")
    if reverence or not allow_inst:
        out = _REVERENCE_FORBIDDEN_RE.sub("serene sanctuary stone", out)
        for tok in ("disco", "party", "guitar", "dj turntable", "sax"):
            out = re.sub(re.escape(tok), "sanctuary candlelight", out, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", out).strip()


def build_six_stage_workflow(
    study_report: Dict[str, Any],
    *,
    genre: str,
    fmt: str,
    fmt_spec: Dict[str, Any],
    style_id: str,
    style_cfg: Dict[str, Any],
    cuts: Sequence[Dict[str, Any]],
    active_families: Sequence[str],
    hook_res: Dict[str, Any],
    cap_res: Dict[str, Any],
    vis_dir: Dict[str, Any],
    linear_gain_db: float,
    allow_linear_gain_only: bool,
    presets: Dict[str, Any],
    highlight_window: Optional[Dict[str, Any]] = None,
    soundscape: bool = False,
    ducking_db: float = -22.0,
) -> Dict[str, Any]:
    """Compile the 6-stage filmmaking framework contract compounding all 12 ecosystem skills."""
    duration_s = float((study_report.get("source") or {}).get("duration_s") or 10.0)
    reverence = bool(vis_dir.get("respectful_reverence_lock", False))
    allow_inst = bool(vis_dir.get("allow_instrument_imagery", True))
    motif = str(vis_dir.get("motion_motif", "atmospheric_motion")).replace("_", " ")
    six_defs = presets.get("six_stage_defaults") or {}

    hook_end = round(min(float(style_cfg.get("hook_window_s", 2.0)), duration_s), 3)
    lens_by_scale = {"WIDE": 24, "MEDIUM": 35, "MCU": 50, "CLOSE": 85}

    if reverence and not allow_inst:
        plate_seeds = [
            f"Serene stone sanctuary archway with soft volumetric amber lantern rays and subtle drifting dust motes evoking {motif}, atmospheric depth, smooth composition",
            "Contemplative warm candlelight illuminating carved geometric stone relief in deep obsidian shadow, tranquil chiaroscuro atmosphere, balanced framing",
            "Quiet nocturnal courtyard with rain-kissed dark marble reflections and distant warm amber glow under deep indigo sky, dignified solemn mood",
            "Close architectural detail of aged sandstone calligraphy niche bathed in soft warm side light, serene matte stone surface, timeless calm",
        ]
    elif genre in ("lecture_khutbah", "podcast_dialogue", "spoken_word_or_general"):
        plate_seeds = [
            f"Warm editorial study interior with soft daylight across subtle architectural bookshelves and clean negative space matching {motif}, balanced framing",
            "Refined minimalist studio backdrop with gentle slate gradient light falloff and subtle geometric glass texture, calm thoughtful atmosphere",
            "Modern broadcast gallery with soft tungsten key light, warm wood slats, and clean uncluttered visual breathing room",
            "Close tactile surface of dark matte slate and warm brass trim catching gentle directional light, high clarity",
        ]
    else:
        plate_seeds = [
            f"Dynamic atmospheric stage with crisp volumetric light shafts and rich architectural depth matching {motif}, balanced open framing",
            "Sleek dark metallic and frosted glass geometric sculpture catching vibrant rim light and soft horizon haze, modern editorial aesthetic",
            "Wide nocturnal skyline horizon with clean glowing light ribbons and smooth atmospheric depth, energetic modern framing",
            "Abstract luminous wave sculpture over deep obsidian canvas with crisp cyan and warm amber accents, balanced composition",
        ]

    plate_prompts: List[Dict[str, Any]] = []
    for idx, raw_seed in enumerate(plate_seeds):
        clean_seed = _sanitize_reverence_positive_only(raw_seed, reverence=reverence, allow_inst=allow_inst)
        flow_plan = build_google_flow_generation_plan(
            clean_seed,
            mode="flow-text-to-image",
            model="nano-banana-3",
            aspect_ratio=fmt,
        )
        safe_prompt = _sanitize_reverence_positive_only(
            str(flow_plan.get("sanitized_prompt", clean_seed)),
            reverence=reverence,
            allow_inst=allow_inst,
        )
        plate_prompts.append({
            "plate_index": idx + 1,
            "provider": "nano-banana-3",
            "credits": 0,
            "aspect_ratio": fmt,
            "prompt": safe_prompt,
        })

    storyboard_cuts: List[Dict[str, Any]] = []
    for cut in cuts:
        sc = str(cut.get("shot_scale", "MEDIUM")).upper()
        p_idx = (int(cut.get("cut_index", 1)) - 1) % len(plate_prompts)
        storyboard_cuts.append({
            **cut,
            "lens_mm": lens_by_scale.get(sc, 35),
            "lighting_key": "chiaroscuro_amber_rim" if reverence else "balanced_editorial_key",
            "continuity_anchor": f"{genre}_{style_id}",
            "visual_plate_spec": f"plate_{p_idx + 1}",
        })

    # Stage 4 audio ducking preview via standalone_craft_engines
    clamped_duck = max(-25.0, min(-20.0, float(ducking_db)))
    islands = (study_report.get("speech_analysis") or {}).get("speech_islands") or [
        {"start_s": 0.0, "end_s": round(duration_s, 3)}
    ]
    duck_preview = build_speech_ducking_envelope(
        [{"start_s": float(i.get("start_s", 0.0)), "end_s": float(i.get("end_s", duration_s))} for i in islands[:12]],
        music_base_db=-28.0,
        duck_depth_db=clamped_duck,
    )

    # Stage 5 Arabic typography lint verification
    sample_css = (
        f".ar {{ dir: rtl; direction: rtl; font-family: '{hook_res['family']}', '{cap_res['family']}'; "
        f"letter-spacing: 0; line-height: 1.45; font-size: {hook_res.get('size_px_9x16', 124)}px; }}"
    )
    typo_lint = lint_arabic_typography_code(sample_css, filename="stage5_typography.css", context="video")

    target_fps = int(style_cfg.get("target_fps", fmt_spec["fps"]))
    sacred_presets = presets.get("sacred_calligraphy_presets") or {}
    sacred_match = sacred_presets.get(genre)

    return {
        "framework_version": "2.0.0",
        "ecosystem_skills_compounded": list(six_defs.get("ecosystem_skills_compounded") or []),
        "stage_1_preproduction": {
            "hook_window_s": [0.0, hook_end],
            "dramatic_arc": {
                "section_count": len(study_report.get("sections") or []),
                "sections": list(study_report.get("sections") or []),
                "climax_present": any(
                    str(s.get("label", "")) in ("Climax-Faza'a", "Chorus-Mustahall")
                    for s in (study_report.get("sections") or [])
                ),
            },
            "highlight_window": highlight_window,
            "storyboard_cuts": storyboard_cuts,
            "delegated_skills": list((six_defs.get("stage_1_preproduction") or {}).get("delegated_skills") or [
                "cineflow-ai-studio", "psychological-metaphor-reels", "hussaini-production-studio"
            ]),
        },
        "stage_2_visual_capture_or_generation": {
            "a_roll_b_roll_balance": {
                "a_roll_ratio": float((six_defs.get("stage_2_visual_capture_or_generation") or {}).get("a_roll_ratio", 0.4)),
                "b_roll_ratio": float((six_defs.get("stage_2_visual_capture_or_generation") or {}).get("b_roll_ratio", 0.6)),
            },
            "credit_mode": "0_credit_default",
            "plate_prompts": plate_prompts,
            "delegated_skills": list((six_defs.get("stage_2_visual_capture_or_generation") or {}).get("delegated_skills") or [
                "image-generator", "hyperframes", "openmotion-huashu", "google-flow-studio"
            ]),
        },
        "stage_3_editing_and_color": {
            "editing_style": style_id,
            "fps": target_fps,
            "source_unification": {
                "cfr_fps": target_fps,
                "hdr_to_sdr_tonemap": True,
                "exposure_wb_match": True,
                "color_grade_preset": str(style_cfg.get("color_grade_preset", "chiaroscuro_cinema")),
                "film_grain_strength": int(style_cfg.get("film_grain_strength", 4)),
                "vignette_angle": str(style_cfg.get("vignette_angle", "PI/5")),
            },
            "j_l_cut_transitions": {
                "transition_type": str(style_cfg.get("transition_type", "fade")),
                "transition_s": float(style_cfg.get("transition_s", 0.30)),
                "jl_cut_s": float(style_cfg.get("jl_cut_s", 0.25)),
            },
            "delegated_skills": list((six_defs.get("stage_3_editing_and_color") or {}).get("delegated_skills") or [
                "beat-sync-suite", "vidmoat-editing-craft", "claude-editing-reels"
            ]),
        },
        "stage_4_audio_engineering": {
            "immutable_spine": True,
            "voice_cleanup_policy": (
                "immutable_primary_spine_linear_gain_only"
                if allow_linear_gain_only
                else "immutable_primary_spine_zero_processing"
            ),
            "linear_gain_db": float(linear_gain_db),
            "soundscape_ambience": {
                "enabled": bool(soundscape),
                "type": "sacred_room_tone_wind" if reverence else "subtle_atmospheric_bed",
                "ducking_db": round(clamped_duck, 2),
                "ducked_floor_db": duck_preview.get("ducked_floor_db"),
                "merged_duck_windows": duck_preview.get("merged_window_count", 0),
            },
            "delegated_skills": list((six_defs.get("stage_4_audio_engineering") or {}).get("delegated_skills") or [
                "vidmoat-editing-craft", "beat-sync-suite", "hussaini-production-studio"
            ]),
        },
        "stage_5_arabic_typography": {
            "aspect_ratio": fmt,
            "optical_center_x": int(fmt_spec["optical_center_x"]),
            "safe_zone_spec": fmt_spec["safe_box"],
            "fonts": {
                "arabic_families": list(active_families),
                "hook_font": hook_res["fontfile"],
                "caption_font": cap_res["fontfile"],
                "sacred_calligraphy_preset": sacred_match,
            },
            "rtl_bidi_guards": list((six_defs.get("stage_5_arabic_typography") or {}).get("rtl_bidi_guards") or [
                "RLE..PDF", "LRI..PDI", "em_dash_to_middot", "ruqaa_zwj_guard", "zunburk_yeh_noon_guard"
            ]),
            "typography_lint_passed": bool(typo_lint.get("passed", True)),
            "delegated_skills": list((six_defs.get("stage_5_arabic_typography") or {}).get("delegated_skills") or [
                "arabic-creator-motion"
            ]),
        },
        "stage_6_export_and_templates": {
            "delivery_codec": "h264_high_l42_yuv420p_bt709",
            "audio_codec": "aac_192k_48000hz_stereo",
            "reusable_template_id": f"a2v_{genre}_{style_id}_{fmt.replace(':', 'x')}",
            "delegated_skills": list((six_defs.get("stage_6_export_and_templates") or {}).get("delegated_skills") or [
                "cineflow-ai-studio", "academic-project-videos", "psychological-metaphor-reels"
            ]),
        },
    }


def resolve_archetype_for_genre(genre: str, archetype: str = "auto") -> str:
    """Resolve one of the 8 canonical video archetypes from an explicit override or genre."""
    req = str(archetype or "auto").strip().lower()
    if req and req != "auto":
        if req not in VALID_VIDEO_ARCHETYPES:
            raise ValueError(f"Unsupported archetype {archetype!r}. Valid: {list(VALID_VIDEO_ARCHETYPES)}")
        return req
    g = str(genre or "").strip().lower()
    if g in VALID_VIDEO_ARCHETYPES:
        return g
    mapping = {
        "latmiya_hussainiya": "poetic_elegy_nasheed",
        "islamic_nasheed": "poetic_elegy_nasheed",
        "quran_recitation": "poetic_elegy_nasheed",
        "lecture_khutbah": "academic_explainer",
        "podcast_dialogue": "podcast_talking_head",
        "song_vocal": "short_form_reel",
        "instrumental_music": "short_film_narrative",
        "spoken_word_or_general": "documentary_essay",
        "commercial_promo": "commercial_tvc",
    }
    return mapping.get(g, "short_film_narrative")


def parse_shots_override(
    shots_override: Optional[Union[str, Path, Sequence[Dict[str, Any]]]],
) -> Optional[List[Dict[str, Any]]]:
    """Parse `--shots-override` from a JSON file path, inline JSON string, or Python sequence."""
    if shots_override is None:
        return None
    if isinstance(shots_override, (list, tuple)):
        return [dict(x) for x in shots_override if isinstance(x, dict)]
    raw_str = str(shots_override).strip()
    if not raw_str:
        return None
    if raw_str.startswith("[") or raw_str.startswith("{"):
        parsed = json.loads(raw_str)
    else:
        p = Path(raw_str).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"shots_override JSON file does not exist: {p}")
        parsed = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(parsed, dict):
        parsed = parsed.get("shots") or []
    if not isinstance(parsed, list):
        raise ValueError("shots_override must be a JSON list of shot objects or {'shots': [...]}.")
    return [dict(x) for x in parsed if isinstance(x, dict)]


def direct_montage_plan(
    study_report: Dict[str, Any],
    classification: Dict[str, Any],
    *,
    fmt: str = "9:16",
    design_school: Optional[str] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    title_or_brief: str = "",
    zero_word_mode: Optional[bool] = None,
    preserve_raw_gain: bool = False,
    editing_style: str = "auto",
    highlight_window: Optional[Dict[str, Any]] = None,
    soundscape: bool = False,
    ducking_db: float = -22.0,
    font_profile: str = "auto",
    hook_font: Optional[str] = None,
    caption_font: Optional[str] = None,
    typography_motion: str = "auto",
    motion_graphics: str = "auto",
    text_scale: float = 1.0,
    subtitle_offset_ms: float = 0.0,
    auto_align_subtitles: bool = False,
    text_box: str = "auto",
    lower_third: str = "auto",
    lower_third_title: str = "",
    lower_third_subtitle: str = "",
    archetype: str = "auto",
    director_mode: str = "dual_pre_and_post",
    shots_override: Optional[Union[str, Path, Sequence[Dict[str, Any]]]] = None,
    video_theme: str = "auto",
) -> Dict[str, Any]:
    """Build a bespoke `9:16`, `16:9`, `4:5`, or `1:1` montage plan with safe zones, diverse fonts, kinetic motion, and audio-synced subtitles."""
    if fmt not in VALID_FORMATS:
        raise ValueError(f"Unsupported video format {fmt!r}; expected one of {list(VALID_FORMATS)}.")
    resolved_director_mode = str(director_mode or "dual_pre_and_post").strip().lower()
    if resolved_director_mode not in VALID_DIRECTOR_MODES:
        raise ValueError(f"Unsupported director_mode {director_mode!r}; expected one of {list(VALID_DIRECTOR_MODES)}.")

    presets = load_genre_presets()
    fmt_spec = presets["formats"][fmt]
    genre = str(classification.get("genre", "spoken_word_or_general"))
    if genre not in presets["genres"]:
        raise ValueError(f"Unknown genre {genre!r}.")
    g_cfg = presets["genres"][genre]

    duration_s = float((study_report.get("source") or {}).get("duration_s") or 0.0)
    if duration_s <= 0.0:
        raise ValueError("study_report.source.duration_s must be > 0.")

    rhythm = study_report.get("rhythm") or {}
    is_rubato = bool(rhythm.get("is_rubato", True))
    style_id = resolve_editing_style(genre, is_rubato, fmt, editing_style=editing_style)
    style_cfg = dict((presets.get("editing_styles") or {}).get(style_id) or {})

    school_obj = select_design_school_for_genre(genre, study_report, design_school_override=design_school)
    palette = dict(g_cfg["palette"])

    # Contrast verification
    contrast_chk = check_wcag_contrast(palette["text"], palette["bg"], is_large_text=True)
    if not contrast_chk.get("passed", True):
        palette["text"] = "#F8FAFC"

    # Diverse font profile resolution (<= 2 Arabic families, open_fallback_slug remapping)
    reg = load_font_registry(fonts_dir)
    chosen_font_profile, hook_res, cap_res = resolve_font_profile(
        genre,
        style_id,
        is_rubato,
        font_profile=font_profile,
        hook_font=hook_font,
        caption_font=caption_font,
        registry=reg,
        presets=presets,
    )
    active_families = list(dict.fromkeys([hook_res["family"], cap_res["family"]]))[:2]

    vis_dir = dict(g_cfg["visual_directives"])
    is_zero_word = bool(vis_dir["zero_word_default"]) if zero_word_mode is None else bool(zero_word_mode)

    transcript = study_report.get("transcript") or {}
    cues = list(transcript.get("cues") or [])
    if cues and zero_word_mode is None and genre == "instrumental_music":
        is_zero_word = False

    resolved_typo_motion = resolve_typography_motion(genre, style_id, typography_motion=typography_motion)
    resolved_mg = resolve_motion_graphics_mode(genre, style_id, motion_graphics=motion_graphics, is_zero_word=is_zero_word)
    resolved_text_box = resolve_text_box_style(style_id, text_box=text_box, is_zero_word=is_zero_word)
    resolved_lt = resolve_lower_third_config(
        genre,
        style_id,
        lower_third=lower_third,
        title=lower_third_title,
        subtitle=lower_third_subtitle,
        presets=presets,
        is_zero_word=is_zero_word,
    )
    clamped_text_scale = round(max(0.75, min(1.35, float(text_scale))), 3)
    offset_s = float(subtitle_offset_ms) / 1000.0

    subtitle_events: List[Dict[str, Any]] = []
    if not is_zero_word:
        if title_or_brief.strip() and duration_s >= 2.0:
            hook_end = round(min(duration_s, 3.2), 3)
            subtitle_events.append({
                "text": title_or_brief.strip(),
                "start_s": 0.0,
                "end_s": hook_end,
                "zone": "hook",
                "highlight": True,
            })
        if cues:
            for cue in cues:
                st = max(0.0, min(duration_s - 0.1, float(cue["start_s"]) + offset_s))
                en = max(st + 0.1, min(duration_s, float(cue["end_s"]) + offset_s))
                if en > st + 0.1:
                    subtitle_events.append({
                        "text": str(cue["text"]).strip(),
                        "start_s": round(st, 3),
                        "end_s": round(en, 3),
                        "zone": "caption",
                        "highlight": False,
                    })
        elif title_or_brief.strip() and duration_s > 3.5:
            # Section-level title/chapter markers only when brief provided
            for sec in (study_report.get("sections") or [])[1:]:
                st = float(sec["start_s"])
                en = min(duration_s, st + 2.5, float(sec["end_s"]))
                if en - st >= 0.8:
                    subtitle_events.append({
                        "text": str(sec["label"]),
                        "start_s": round(st, 3),
                        "end_s": round(en, 3),
                        "zone": "caption",
                        "highlight": False,
                    })

    # Auto-guard fonts against missing extended Arabic glyphs (e.g. چ گ پ ڤ ژ)
    hook_texts = [str(ev["text"]) for ev in subtitle_events if ev.get("zone") == "hook"]
    cap_texts = [str(ev["text"]) for ev in subtitle_events if ev.get("zone") != "hook"]
    glyph_warnings: List[str] = []
    hook_res, hw_warn = ensure_font_glyph_coverage(hook_res, hook_texts, registry=reg)
    if hw_warn:
        glyph_warnings.append(hw_warn)
    cap_res, cw_warn = ensure_font_glyph_coverage(cap_res, cap_texts, registry=reg)
    if cw_warn:
        glyph_warnings.append(cw_warn)
    active_families = list(dict.fromkeys([hook_res["family"], cap_res["family"]]))[:2]

    # Optional automatic onset alignment if captions start ahead of first speech island
    applied_auto_shift_s = 0.0
    sync_audit = audit_transcript_audio_sync(study_report, subtitle_events)
    if auto_align_subtitles and sync_audit.get("early_lead_s", 0.0) > 0.50:
        shift = float(sync_audit["early_lead_s"])
        max_end = max((float(e["end_s"]) for e in subtitle_events if e.get("zone") != "hook"), default=duration_s)
        safe_shift = max(0.0, min(shift, max(0.0, duration_s - max_end)))
        if safe_shift > 0.05:
            for ev in subtitle_events:
                if ev.get("zone") != "hook":
                    ev["start_s"] = round(min(duration_s - 0.1, float(ev["start_s"]) + safe_shift), 3)
                    ev["end_s"] = round(min(duration_s, float(ev["end_s"]) + safe_shift), 3)
            applied_auto_shift_s = round(safe_shift, 3)
            sync_audit = audit_transcript_audio_sync(study_report, subtitle_events)
    sync_audit["subtitle_offset_ms"] = round(float(subtitle_offset_ms), 1)
    sync_audit["applied_auto_shift_s"] = applied_auto_shift_s
    sync_audit["glyph_warnings"] = glyph_warnings

    cuts = _build_timeline_cuts(
        study_report,
        genre,
        duration_s,
        editing_style=style_id,
        style_cfg=style_cfg,
        subtitle_events=subtitle_events,
    )

    resolved_archetype = resolve_archetype_for_genre(genre, archetype=archetype)
    parsed_overrides = parse_shots_override(shots_override)
    story_arc: Optional[Dict[str, Any]] = None
    if _sls_dir is not None:
        peaks_s = [
            float(p.get("time_s", 0.0)) if isinstance(p, dict) else float(p)
            for p in list(study_report.get("dramatic_peaks") or [])
        ]
        story_arc = _sls_dir.compile_story_camera_lighting_arc(
            archetype=resolved_archetype,
            duration_s=duration_s,
            shot_count=None if (parsed_overrides and resolved_director_mode == "manual_shot_override") else max(2, len(cuts)),
            mode=resolved_director_mode,
            theme_id=video_theme,
            dramatic_peaks_s=peaks_s,
            brief=title_or_brief,
            shots_override=parsed_overrides,
            respectful_reverence_lock=bool(vis_dir.get("respectful_reverence_lock", False)),
        )
        arc_shots = list(story_arc.get("shots") or [])
        if parsed_overrides and resolved_director_mode == "manual_shot_override" and any(
            ("start_s" in ov or "duration_s" in ov) for ov in parsed_overrides
        ):
            manual_cuts: List[Dict[str, Any]] = []
            for s_idx, sh in enumerate(arc_shots):
                st_s = float(sh.get("start_s", 0.0))
                en_s = float(sh.get("end_s", duration_s))
                is_last = (s_idx == len(arc_shots) - 1)
                ov_tx = parsed_overrides[s_idx] if s_idx < len(parsed_overrides) else {}
                t_type = "none" if is_last else str(ov_tx.get("transition_type") or cuts[min(s_idx, len(cuts) - 1)].get("transition_type", "dissolve"))
                t_dur = 0.0 if is_last else float(ov_tx.get("transition_s", 0.42))
                c_item: Dict[str, Any] = {
                    "cut_index": s_idx + 1,
                    "start_s": round(st_s, 3),
                    "end_s": round(en_s, 3),
                    "duration_s": round(max(0.1, en_s - st_s), 3),
                    "section_label": str(sh.get("act", "Scene")),
                    "energy_level": int(sh.get("energy_level", 6)),
                    "shot_scale": str(sh.get("shot_scale", "MS")),
                    "camera_motion": str(sh.get("camera_motion", "slow_push_in")),
                    "transition_type": t_type,
                    "transition_s": round(t_dur, 3),
                    "sfx_cue": "none" if is_last else "whoosh_soft_air",
                    "peak_intensity": 0.0,
                    "act": sh.get("act"),
                    "lighting_setup": sh.get("lighting_setup"),
                }
                if "post_grade_recipe" in sh:
                    c_item["post_grade_recipe"] = dict(sh["post_grade_recipe"])
                if "ai_lighting_prompt_tokens" in sh:
                    c_item["ai_lighting_prompt_tokens"] = sh["ai_lighting_prompt_tokens"]
                manual_cuts.append(c_item)
            if manual_cuts:
                cuts = manual_cuts
        else:
            for c_idx, c_item in enumerate(cuts):
                if arc_shots:
                    sh = arc_shots[min(c_idx, len(arc_shots) - 1)]
                    c_item["act"] = sh.get("act")
                    c_item["lighting_setup"] = sh.get("lighting_setup")
                    if "post_grade_recipe" in sh:
                        c_item["post_grade_recipe"] = dict(sh["post_grade_recipe"])
                    if "ai_lighting_prompt_tokens" in sh:
                        c_item["ai_lighting_prompt_tokens"] = sh["ai_lighting_prompt_tokens"]

    audio_policy = dict(g_cfg["audio_policy"])
    loud = study_report.get("loudness") or {}
    in_lufs = float(loud.get("integrated_lufs", -16.0))
    if _post_eng is not None:
        b_tgt = _post_eng.compute_broadcast_loudness_target(genre, archetype=resolved_archetype)
        if audio_policy.get("voice_spine_target_lufs") is None:
            audio_policy["broadcast_target_lufs"] = float(b_tgt["target_lufs"])
            audio_policy["true_peak_ceiling_dbtp"] = float(b_tgt["true_peak_ceiling_dbtp"])
    target_lufs = audio_policy.get("voice_spine_target_lufs") or audio_policy.get("broadcast_target_lufs")
    linear_gain_db = 0.0
    if (
        (audio_policy.get("allow_linear_gain_only") or target_lufs is not None)
        and target_lufs is not None
        and not preserve_raw_gain
        and not bool(loud.get("is_silent", False))
        and abs(float(target_lufs) - in_lufs) > 1.0
    ):
        tp = float(loud.get("true_peak_dbtp", -1.0))
        tp_ceil = float(audio_policy.get("true_peak_ceiling_dbtp", -1.5 if float(target_lufs) <= -18.0 else -1.0))
        max_headroom_gain = max(0.0, tp_ceil - tp)
        desired = float(target_lufs) - in_lufs
        linear_gain_db = round(min(desired, max_headroom_gain) if desired > 0 else desired, 3)

    audio_policy["applied_linear_gain_db"] = linear_gain_db
    audio_policy["preserve_raw_gain"] = bool(preserve_raw_gain)

    six_stage = build_six_stage_workflow(
        study_report,
        genre=genre,
        fmt=fmt,
        fmt_spec=fmt_spec,
        style_id=style_id,
        style_cfg=style_cfg,
        cuts=cuts,
        active_families=active_families,
        hook_res=hook_res,
        cap_res=cap_res,
        vis_dir=vis_dir,
        linear_gain_db=linear_gain_db,
        allow_linear_gain_only=bool(audio_policy.get("allow_linear_gain_only", False)),
        presets=presets,
        highlight_window=highlight_window,
        soundscape=soundscape,
        ducking_db=ducking_db,
    )

    target_fps = int(style_cfg.get("target_fps", fmt_spec["fps"]))
    ts_blk = study_report.get("timeline_series") or {}
    vocal_envelope = {
        "times_s": list(ts_blk.get("times_s") or []),
        "rms_norm": list(ts_blk.get("rms_norm") or []),
        "speech_islands": list(study_report.get("speech_islands") or []),
    }

    return {
        "schema_version": "2.0.0",
        "skill": "audio-to-video-director",
        "format": fmt,
        "width": int(fmt_spec["width"]),
        "height": int(fmt_spec["height"]),
        "fps": target_fps,
        "editing_style": style_id,
        "editing_style_config": style_cfg,
        "duration_s": round(duration_s, 4),
        "highlight_window": highlight_window,
        "safe_zone_spec": fmt_spec,
        "genre": genre,
        "archetype": resolved_archetype,
        "director_mode": resolved_director_mode,
        "shots_override": parsed_overrides,
        "story_camera_lighting_arc": story_arc,
        "classification": classification,
        "design_school": {
            "id": school_obj["id"],
            "name_en": school_obj["name_en"],
            "family": school_obj.get("family", ""),
        },
        "palette": palette,
        "wcag_contrast": contrast_chk,
        "font_profile": chosen_font_profile,
        "typography_motion": resolved_typo_motion,
        "motion_graphics": resolved_mg,
        "text_box_style": resolved_text_box,
        "lower_third": resolved_lt,
        "vocal_envelope": vocal_envelope,
        "text_scale": clamped_text_scale,
        "fonts": {
            "fonts_dir": reg["fonts_dir"],
            "profile_id": chosen_font_profile,
            "arabic_families": active_families,
            "hook": hook_res,
            "caption": cap_res,
        },
        "visual_directives": {
            **vis_dir,
            "zero_word_active": is_zero_word,
        },
        "respectful_reverence_lock": bool(vis_dir.get("respectful_reverence_lock", False)),
        "allow_instrument_imagery": bool(vis_dir.get("allow_instrument_imagery", True)),
        "audio_policy": audio_policy,
        "six_stage_workflow": six_stage,
        "rhythm": rhythm,
        "sections": study_report.get("sections") or [],
        "cuts": cuts,
        "subtitle_events": subtitle_events,
        "subtitle_sync_audit": sync_audit,
    }


def _fit_event_font_size(lines: Sequence[str], base_sz: int, max_width_px: int, floor_px: int) -> int:
    """Auto-step down font size only for extra-wide lines so safe-zone compliance stays 100% intact."""
    if not lines:
        return base_sz
    widest = max(_estimate_line_width_px(ln, base_sz, outline_px=6) for ln in lines)
    budget = max_width_px * 0.90
    if widest <= budget:
        return base_sz
    scaled = int(base_sz * (budget / widest))
    return max(min(floor_px, base_sz), max(38, scaled))


def _motion_tag_for_event(motion_id: str, cx: int, y_cur: int) -> str:
    """Build leading RTL-safe ASS kinetic entrance tag (strictly BEFORE RLE..PDF, zero mid-line color)."""
    if motion_id in ("cinematic_fade_rise", "vocal_word_reveal"):
        return f"{{\\an5\\move({cx},{y_cur + 14},{cx},{y_cur},0,220)\\fad(140,160)}}"
    if motion_id == "punch_pop":
        return f"{{\\an5\\pos({cx},{y_cur})\\fscx88\\fscy88\\t(0,130,\\fscx104\\fscy104)\\t(130,210,\\fscx100\\fscy100)\\fad(70,90)}}"
    if motion_id == "editorial_slide":
        return f"{{\\an5\\move({cx + 32},{y_cur},{cx},{y_cur},0,220)\\fad(180,150)}}"
    if motion_id == "beat_scale_pulse":
        return f"{{\\an5\\pos({cx},{y_cur})\\fscx92\\fscy92\\t(0,110,\\fscx106\\fscy106)\\t(110,210,\\fscx100\\fscy100)\\fad(60,90)}}"
    if motion_id == "soft_glow_reveal":
        return f"{{\\an5\\pos({cx},{y_cur})\\be4\\t(0,260,\\be0)\\fad(220,180)}}"
    return f"{{\\an5\\pos({cx},{y_cur})}}"


def _compute_acoustic_word_schedule(
    lines: Sequence[str],
    b_st: float,
    b_en: float,
    vocal_envelope: Optional[Dict[str, Any]] = None,
) -> List[List[Tuple[str, float, float]]]:
    """
    Compute audio-synced RTL word reveal windows `(word, w_start_s, w_end_s)` inside `[b_st, b_en]`.
    Uses local RMS energy from `vocal_envelope` so words pace with the voice and hold settled at end.
    """
    total_dur = max(0.25, b_en - b_st)
    hold_s = min(0.65, max(0.28, total_dur * 0.22))
    reveal_end = max(b_st + 0.20, b_en - hold_s)
    reveal_span = max(0.18, reveal_end - b_st)

    ts_t = list((vocal_envelope or {}).get("times_s") or [])
    ts_r = list((vocal_envelope or {}).get("rms_norm") or [])
    has_env = bool(ts_t and ts_r and len(ts_t) == len(ts_r))

    line_words: List[List[str]] = [[w for w in ln.split() if w.strip()] for ln in lines]
    flat_weights: List[float] = []
    for lw in line_words:
        for w in lw:
            flat_weights.append(float(max(2, len(_strip_marks(w)) + 1)))

    if not flat_weights:
        return []

    sum_w = max(1e-6, sum(flat_weights))
    # Weight cumulative acoustic energy curve if available so words track vocal phrases
    if has_env:
        bins: List[Tuple[float, float]] = [(t, max(0.18, float(r))) for t, r in zip(ts_t, ts_r) if b_st <= t <= reveal_end]
        if len(bins) >= 2:
            cum_e: List[float] = [0.0]
            for i in range(1, len(bins)):
                dt = max(0.0, bins[i][0] - bins[i - 1][0])
                cum_e.append(cum_e[-1] + dt * 0.5 * (bins[i - 1][1] + bins[i][1]))
            total_e = max(1e-6, cum_e[-1])

            def _map_frac(frac: float) -> float:
                target_e = max(0.0, min(1.0, frac)) * total_e
                for i in range(1, len(cum_e)):
                    if cum_e[i] >= target_e:
                        denom = max(1e-6, cum_e[i] - cum_e[i - 1])
                        alpha = (target_e - cum_e[i - 1]) / denom
                        return bins[i - 1][0] + alpha * (bins[i][0] - bins[i - 1][0])
                return reveal_end
        else:
            def _map_frac(frac: float) -> float:
                return b_st + reveal_span * max(0.0, min(1.0, frac))
    else:
        def _map_frac(frac: float) -> float:
            return b_st + reveal_span * max(0.0, min(1.0, frac))

    out: List[List[Tuple[str, float, float]]] = []
    acc_w = 0.0
    for lw in line_words:
        row: List[Tuple[str, float, float]] = []
        for w in lw:
            ww = float(max(2, len(_strip_marks(w)) + 1))
            f0 = acc_w / sum_w
            f1 = (acc_w + ww) / sum_w
            acc_w += ww
            w0 = _map_frac(f0)
            w1 = max(w0 + 0.08, _map_frac(f1))
            row.append((w, w0, min(reveal_end + 0.05, w1)))
        out.append(row)
    return out


def _build_rtl_word_clip_tags(
    word_sched: Sequence[Tuple[str, float, float]],
    *,
    b_st: float,
    cx: int,
    y_line: int,
    font_sz: int,
    safe_box: Dict[str, Any],
) -> str:
    """Build pure leading-block RTL right-to-left progressive `\\clip` reveal tags (zero mid-line tags!)."""
    if not word_sched:
        return ""
    full_ln = " ".join(w for w, _, _ in word_sched)
    total_w = _estimate_line_width_px(full_ln, font_sz, outline_px=6)
    sb_x0 = int(safe_box["x_min"]) + 4
    sb_x1 = int(safe_box["x_max"]) - 4
    x_right = min(sb_x1, int(round(cx + total_w * 0.56)) + 26)
    x_left_final = max(sb_x0, int(round(cx - total_w * 0.56)) - 26)
    y_top = max(int(safe_box["y_min"]) + 2, y_line - int(round(font_sz * 0.96)))
    y_bot = min(int(safe_box["y_max"]) - 2, y_line + int(round(font_sz * 0.96)))

    # Right-to-left cumulative pixel widths for each revealed prefix
    cum_w_list: List[float] = []
    acc_txt = ""
    for w, _, _ in word_sched:
        acc_txt = f"{acc_txt} {w}".strip() if acc_txt else w
        cum_w_list.append(_estimate_line_width_px(acc_txt, font_sz, outline_px=6))
    est_scale = (x_right - x_left_final) / max(1.0, total_w + 40.0)

    tags = [f"\\clip({x_right},{y_top},{x_right},{y_bot})"]
    for idx, ((_, w0, w1), cw) in enumerate(zip(word_sched, cum_w_list)):
        ms0 = max(0, int(round((w0 - b_st) * 1000.0)))
        ms1 = max(ms0 + 80, int(round((w1 - b_st) * 1000.0)))
        if idx == len(word_sched) - 1:
            x_cur = x_left_final
        else:
            x_cur = max(x_left_final, min(x_right - 8, int(round(x_right - (cw + 16.0) * est_scale))))
        tags.append(f"\\t({ms0},{ms1},\\clip({x_cur},{y_top},{x_right},{y_bot}))")
    return "".join(tags)


def _ass_chamfer_rect_path(w: int, h: int, c: int = 12) -> str:
    c = max(0, min(c, w // 4, h // 4))
    if c <= 0:
        return _ass_rect_path(w, h)
    return f"m {c} 0 l {w - c} 0 l {w} {c} l {w} {h - c} l {w - c} {h} l {c} {h} l 0 {h - c} l 0 {c}"


def _emit_styled_text_box(
    ass_events: List[str],
    *,
    style_id: str,
    b_st: float,
    b_en: float,
    cx: int,
    y_cur: int,
    lines: Sequence[str],
    font_sz: int,
    line_gap: int,
    safe_box: Dict[str, Any],
    is_highlight: bool,
    surface_bgr: str,
    accent1_bgr: str,
    accent2_bgr: str,
) -> None:
    """Emit style-tailored glass Text Box (`Layer 0` fill + `Layer 1` frame) strictly inside safe_box."""
    if style_id == "none" or not lines:
        return
    widest = max(_estimate_line_width_px(ln, font_sz, outline_px=6) for ln in lines)
    pad_x = int(max(32, min(62, round(font_sz * 0.40))))
    pad_y = int(max(18, min(36, round(font_sz * 0.24))))
    max_box_w = int(safe_box["x_max"]) - int(safe_box["x_min"]) - 20
    box_w = min(max_box_w, max(260, int(round(widest * 1.10)) + pad_x * 2))
    box_h = int(round((font_sz * 1.18 if len(lines) == 1 else (line_gap + font_sz * 1.08)) + pad_y * 1.6))

    x0 = max(int(safe_box["x_min"]) + 10, min(int(safe_box["x_max"]) - box_w - 10, cx - box_w // 2))
    y0 = max(int(safe_box["y_min"]) + 10, min(int(safe_box["y_max"]) - box_h - 20, y_cur - box_h // 2))
    t0_s = _format_ass_time(b_st)
    t1_s = _format_ass_time(b_en)
    bar_col = accent1_bgr if is_highlight else accent2_bgr

    if style_id == "sanctuary_filigree":
        # Chamfered dark obsidian glass + warm-gold top/bottom hairlines + top-center gold diamond
        ass_events.append(
            f"Dialogue: 0,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0})\\1c{surface_bgr}\\alpha&H5A&\\fad(180,160)\\p1}}{_ass_chamfer_rect_path(box_w, box_h, 16)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0 + 20},{y0})\\1c{accent1_bgr}\\alpha&H34&\\fad(180,160)\\p1}}{_ass_rect_path(max(40, box_w - 40), 3)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0 + 20},{y0 + box_h - 3})\\1c{accent1_bgr}\\alpha&H34&\\fad(180,160)\\p1}}{_ass_rect_path(max(40, box_w - 40), 3)}{{\\p0}}"
        )
        dx = x0 + box_w // 2 - 5
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({dx},{y0 - 4})\\1c{accent1_bgr}\\alpha&H18&\\fad(180,160)\\p1}}m 5 0 l 10 5 l 5 10 l 0 5{{\\p0}}"
        )
    elif style_id == "dramatic_ribbon":
        # Dark charcoal glass + bold 8px RTL right-side crimson/gold pillar + bottom accent line
        ass_events.append(
            f"Dialogue: 0,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0})\\1c{surface_bgr}\\alpha&H4E&\\fad(110,120)\\p1}}{_ass_rect_path(box_w, box_h)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0 + box_w - 8},{y0})\\1c{bar_col}\\alpha&H10&\\fad(100,120)\\p1}}{_ass_rect_path(8, box_h)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0 + box_h - 3})\\1c{accent1_bgr}\\alpha&H40&\\fad(110,120)\\p1}}{_ass_rect_path(box_w, 3)}{{\\p0}}"
        )
    elif style_id == "kinetic_brackets":
        # Dark smoke HUD capsule + twin left & right gold vector L-brackets
        ass_events.append(
            f"Dialogue: 0,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0})\\1c{surface_bgr}\\alpha&H56&\\fad(90,100)\\p1}}{_ass_chamfer_rect_path(box_w, box_h, 10)}{{\\p0}}"
        )
        bl = min(28, max(16, box_h // 4))
        bt = 4
        # Top-left, bottom-left, top-right, bottom-right L-brackets
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0})\\1c{accent1_bgr}\\alpha&H14&\\fad(90,100)\\p1}}{_ass_rect_path(bl, bt)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0})\\1c{accent1_bgr}\\alpha&H14&\\fad(90,100)\\p1}}{_ass_rect_path(bt, bl)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0 + box_w - bl},{y0 + box_h - bt})\\1c{accent1_bgr}\\alpha&H14&\\fad(90,100)\\p1}}{_ass_rect_path(bl, bt)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0 + box_w - bt},{y0 + box_h - bl})\\1c{accent1_bgr}\\alpha&H14&\\fad(90,100)\\p1}}{_ass_rect_path(bt, bl)}{{\\p0}}"
        )
    else:
        # editorial_card: clean rounded/chamfered dark slate card + right-edge stripe
        ass_events.append(
            f"Dialogue: 0,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0},{y0})\\1c{surface_bgr}\\alpha&H48&\\fad(150,150)\\p1}}{_ass_chamfer_rect_path(box_w, box_h, 8)}{{\\p0}}"
        )
        ass_events.append(
            f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({x0 + box_w - 6},{y0 + 10})\\1c{accent1_bgr}\\alpha&H18&\\fad(150,150)\\p1}}{_ass_rect_path(6, max(20, box_h - 20))}{{\\p0}}"
        )


def _emit_lower_third(
    ass_events: List[str],
    *,
    lt_cfg: Dict[str, Any],
    fmt: str,
    safe_box: Dict[str, Any],
    duration_s: float,
    surface_bgr: str,
    accent1_bgr: str,
    accent2_bgr: str,
    is_ruqaa: bool,
) -> None:
    """Emit broadcast RTL Lower Third identification card strictly inside safe_box."""
    if not lt_cfg.get("enabled") or duration_s < 2.2:
        return
    t0 = max(0.35, float(lt_cfg.get("start_s", 0.65)))
    t1 = min(duration_s - 0.35, float(lt_cfg.get("end_s", 6.20)))
    if t1 <= t0 + 1.0:
        return
    title_txt = str(lt_cfg.get("title") or "").strip()
    sub_txt = str(lt_cfg.get("subtitle") or "").strip()
    if is_ruqaa:
        title_txt = apply_aref_ruqaa_zwj_guard(title_txt)
        sub_txt = apply_aref_ruqaa_zwj_guard(sub_txt)
    title_txt = isolate_bidi_ltr_tokens(title_txt)
    sub_txt = isolate_bidi_ltr_tokens(sub_txt)

    if fmt == "9:16":
        card_w = min(610, int(safe_box["x_max"]) - int(safe_box["x_min"]) - 40)
        card_h = 112
        x0 = int(safe_box["x_max"]) - card_w - 16
        y0 = int(safe_box["y_max"]) - card_h - 32
        t_y = y0 + 40
        s_y = y0 + 82
        pad_r = 26
    else:
        card_w = min(600, int(safe_box["x_max"]) - int(safe_box["x_min"]) - 60)
        card_h = 108
        x0 = int(safe_box["x_max"]) - card_w - 18
        y0 = int(safe_box["y_max"]) - card_h - 28
        t_y = y0 + 38
        s_y = y0 + 80
        pad_r = 26

    t0_s = _format_ass_time(t0)
    t1_s = _format_ass_time(t1)
    # Dark obsidian card slides cleanly in from right
    ass_events.append(
        f"Dialogue: 0,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
        f"{{\\an7\\move({x0 + 40},{y0},{x0},{y0},0,300)\\1c{surface_bgr}\\alpha&H3C&\\fad(220,280)\\p1}}{_ass_chamfer_rect_path(card_w, card_h, 10)}{{\\p0}}"
    )
    # RTL right vertical accent bar + thin top gold line
    ass_events.append(
        f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
        f"{{\\an7\\move({x0 + card_w + 30},{y0},{x0 + card_w - 10},{y0},0,300)\\1c{accent1_bgr}\\alpha&H08&\\fad(180,260)\\p1}}{_ass_rect_path(10, card_h)}{{\\p0}}"
    )
    ass_events.append(
        f"Dialogue: 1,{t0_s},{t1_s},MotionAccent,,0,0,0,,"
        f"{{\\an7\\move({x0 + 40},{y0},{x0},{y0},0,300)\\1c{accent2_bgr}\\alpha&H20&\\fad(220,280)\\p1}}{_ass_rect_path(card_w - 10, 3)}{{\\p0}}"
    )
    tx_r = x0 + card_w - pad_r
    ass_events.append(
        f"Dialogue: 2,{t0_s},{t1_s},LowerThirdTitle,,0,0,0,,"
        f"{{\\an6\\move({tx_r + 36},{t_y},{tx_r},{t_y},0,320)\\fad(240,280)}}{RLE}{title_txt}{PDF}"
    )
    if sub_txt:
        ass_events.append(
            f"Dialogue: 2,{t0_s},{t1_s},LowerThirdSub,,0,0,0,,"
            f"{{\\an6\\move({tx_r + 36},{s_y},{tx_r},{s_y},0,360)\\fad(320,280)}}{RLE}{sub_txt}{PDF}"
        )


def _ass_rect_path(w: int, h: int) -> str:
    return f"m 0 0 l {w} 0 l {w} {h} l 0 {h}"


def _normalize_probe_ass_line(raw_dialogue: str) -> str:
    """Normalize kinetic tags on a probe Dialogue line so 0.1s bbox audit inspects settled full-opacity text."""
    parts = raw_dialogue.split(",", 9)
    if len(parts) != 10:
        return raw_dialogue
    body = parts[9]
    m_lead = re.match(r"^(\{[^}]*\})(.*)$", body)
    if m_lead:
        lead, rest = m_lead.group(1), m_lead.group(2)
        lead = re.sub(r"\\move\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)(?:[^)]*)\)", r"\\pos(\3,\4)", lead)
        lead = re.sub(r"\\fad\([^)]*\)", "", lead)
        lead = re.sub(r"\\fade\([^)]*\)", "", lead)
        lead = re.sub(r"\\be\d+(?:\.\d+)?", "", lead)
        lead = re.sub(r"\\fscx\d+(?:\.\d+)?", "", lead)
        lead = re.sub(r"\\fscy\d+(?:\.\d+)?", "", lead)
        # Strip nested `\t(..., \clip(...))` first, then any initial `\clip(...)`
        while "\\t(" in lead:
            nxt = re.sub(r"\\t\([^()]*(?:\([^()]*\)[^()]*)*\)", "", lead)
            if nxt == lead:
                break
            lead = nxt
        lead = re.sub(r"\\clip\([^)]*\)", "", lead)
        parts[9] = f"{lead}{rest}"
    return ",".join(parts)


def build_director_ass_and_srt(
    plan: Dict[str, Any],
    *,
    ass_out: Optional[Union[str, Path]] = None,
    srt_out: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    typography_motion: Optional[str] = None,
    motion_graphics: Optional[str] = None,
    text_scale: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Build validated RTL/BiDi `.ass` and `.srt` files for `9:16`, `16:9`, `4:5`, or `1:1` plans.
    Supports optical-scale larger readable fonts, balanced wrapping, spoken-weight burst timing,
    kinetic typography tags, and safe-zone vector motion graphics.
    """
    fmt = str(plan["format"])
    fmt_spec = plan["safe_zone_spec"]
    width = int(fmt_spec["width"])
    height = int(fmt_spec["height"])
    safe_box = fmt_spec["safe_box"]
    text_box = fmt_spec["text_box"]
    zones = fmt_spec["zones"]
    cx = int(fmt_spec["optical_center_x"])

    palette = plan["palette"]
    fonts = plan["fonts"]
    reg = load_font_registry(fonts_dir or fonts.get("fonts_dir"))
    by_slug = reg.get("by_slug", {})

    hook_cfg = resolve_font_asset(fonts["hook"], registry=reg)
    cap_cfg = resolve_font_asset(fonts["caption"], registry=reg)
    _ev_list = list(plan.get("subtitle_events") or [])
    _glyph_warns: List[str] = []
    _hook_ass_texts = [str(e.get("text", "")) for e in _ev_list if str(e.get("zone", "caption")).lower() == "hook"]
    _lt_title_txt = str((plan.get("lower_third") or {}).get("title") or "")
    if _lt_title_txt.strip():
        _hook_ass_texts.append(_lt_title_txt)
    _all_ass_texts = [str(e.get("text", "")) for e in _ev_list] + ([_lt_title_txt] if _lt_title_txt.strip() else [])
    _latin_only_hook_tokens = ("playfair", "space grotesk", "spacegrotesk", "bebas", "instrument serif", "instrumentserif", "jetbrains")
    if any(tok in str(hook_cfg.get("family", "")).lower() or tok in str(hook_cfg.get("fontfile", "")).lower() for tok in _latin_only_hook_tokens):
        _hook_ass_texts = _all_ass_texts or _hook_ass_texts
    hook_cfg, _hw_warn = ensure_font_glyph_coverage(
        hook_cfg, _hook_ass_texts, registry=reg, allow_empty_cmap_swap=True,
    )
    if _hw_warn:
        _glyph_warns.append(_hw_warn)
    cap_cfg, _cw_warn = ensure_font_glyph_coverage(
        cap_cfg, [str(e.get("text", "")) for e in _ev_list if str(e.get("zone", "caption")).lower() != "hook"],
        registry=reg, allow_empty_cmap_swap=True,
    )
    if _cw_warn:
        _glyph_warns.append(_cw_warn)

    eff_text_scale = max(0.75, min(1.35, float(plan.get("text_scale", 1.0) if text_scale is None else text_scale)))
    eff_motion = resolve_typography_motion(
        str(plan.get("genre", "spoken_word_or_general")),
        str(plan.get("editing_style", "narrative_cinematic")),
        typography_motion=str(typography_motion or plan.get("typography_motion", "auto")),
    )
    eff_mg = resolve_motion_graphics_mode(
        str(plan.get("genre", "spoken_word_or_general")),
        str(plan.get("editing_style", "narrative_cinematic")),
        motion_graphics=str(motion_graphics or plan.get("motion_graphics", "auto")),
        is_zero_word=bool((plan.get("visual_directives") or {}).get("zero_word_active", False)),
    )

    size_key = _size_key_for_format(fmt)
    hook_zone_key = "header" if fmt == "16:9" else "hook"
    hook_zone = zones[hook_zone_key]
    cap_zone = zones["caption"]

    hook_opt = float(fonts["hook"].get("optical_scale") or _optical_scale_for_family(hook_cfg["family"]))
    cap_opt = float(fonts["caption"].get("optical_scale") or _optical_scale_for_family(cap_cfg["family"]))

    hook_floor = int(hook_zone["font_floor_px"])
    hook_max = int(hook_zone["font_max_px"])
    raw_hook_sz = max(float(hook_cfg.get(size_key, 0.0)), float(hook_zone["font_size_px"]) * hook_opt) * eff_text_scale
    hook_sz = max(hook_floor, min(hook_max, int(round(raw_hook_sz))))

    cap_density = str((plan.get("visual_directives") or {}).get("caption_density", "burst"))
    if fmt == "9:16":
        cap_floor = int(cap_zone.get("dense_floor_px", cap_zone["font_floor_px"])) if cap_density == "dense" else int(cap_zone["font_floor_px"])
    else:
        cap_floor = int(cap_zone.get("dense_floor_px", cap_zone["font_floor_px"])) if cap_density == "dense" else int(cap_zone["font_floor_px"])
    cap_max = int(cap_zone["font_max_px"])
    raw_cap_sz = max(float(cap_cfg.get(size_key, 0.0)), float(cap_zone["font_size_px"]) * cap_opt) * eff_text_scale
    cap_sz = max(cap_floor, min(cap_max, int(round(raw_cap_sz))))

    primary_text = _hex_to_ass_bgr(palette["text"], alpha=0)
    muted_text = _hex_to_ass_bgr(palette.get("muted_text", "#D6C7B2"), alpha=0)
    surface_bgr = _hex_to_ass_bgr(palette.get("surface", "#120C0E"), alpha=0)
    accent1_bgr = _hex_to_ass_bgr(palette["accent1"], alpha=0)
    accent2_bgr = _hex_to_ass_bgr(palette.get("accent2", palette["accent1"]), alpha=0)
    accent_soft_bgr = _hex_to_ass_bgr(palette["accent1"], alpha=0x48)
    outline_black = "&H00000000"
    back_shadow = "&H80000000"

    swap_fam, swap_ass, swap_bold, _ = ("Marhey", "Marhey", -1, "Marhey-Bold.ttf")
    if by_slug and "Marhey-Bold.ttf" not in by_slug:
        swap_fam, swap_ass, swap_bold = "Cairo", "Cairo", -1

    is_zero_word = bool((plan.get("visual_directives") or {}).get("zero_word_active", False))
    eff_text_box = resolve_text_box_style(
        str(plan.get("editing_style", "narrative_cinematic")),
        str(plan.get("text_box_style", "auto")),
        is_zero_word=is_zero_word,
    )
    lt_cfg = dict(plan.get("lower_third") or {"enabled": False})
    vocal_env = plan.get("vocal_envelope")
    use_word_reveal = (eff_motion == "vocal_word_reveal")

    lt_title_sz = 52 if fmt == "9:16" else 48
    lt_sub_sz = 34 if fmt == "9:16" else 31

    ml = int(text_box["margin_l"])
    mr = int(text_box["margin_r"])
    outline_w = 5 if fmt == "9:16" else 4
    shadow_d = 3 if fmt == "9:16" else 2
    styles = [
        f"Style: Hook,{hook_cfg['ass_fontname']},{hook_sz},{primary_text},{primary_text},{outline_black},{back_shadow},{hook_cfg['ass_bold']},0,0,0,100,100,0,0,1,{outline_w},{shadow_d},5,{ml},{mr},0,1",
        f"Style: HookAccent,{hook_cfg['ass_fontname']},{hook_sz},{accent1_bgr},{accent1_bgr},{outline_black},{back_shadow},{hook_cfg['ass_bold']},0,0,0,100,100,0,0,1,{outline_w},{shadow_d},5,{ml},{mr},0,1",
        f"Style: HookSafeSwap,{swap_ass},{hook_sz},{primary_text},{primary_text},{outline_black},{back_shadow},{swap_bold},0,0,0,100,100,0,0,1,{outline_w},{shadow_d},5,{ml},{mr},0,1",
        f"Style: Caption,{cap_cfg['ass_fontname']},{cap_sz},{primary_text},{primary_text},{outline_black},{back_shadow},{cap_cfg['ass_bold']},0,0,0,100,100,0,0,1,{outline_w},{shadow_d},5,{ml},{mr},0,1",
        f"Style: CaptionAccent,{cap_cfg['ass_fontname']},{cap_sz},{accent1_bgr},{accent1_bgr},{outline_black},{back_shadow},{cap_cfg['ass_bold']},0,0,0,100,100,0,0,1,{outline_w},{shadow_d},5,{ml},{mr},0,1",
        f"Style: MotionAccent,{cap_cfg['ass_fontname']},24,{accent_soft_bgr},{accent_soft_bgr},&HFF000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        f"Style: LowerThirdTitle,{hook_cfg['ass_fontname']},{lt_title_sz},{accent1_bgr},{accent1_bgr},{outline_black},{back_shadow},{hook_cfg['ass_bold']},0,0,0,100,100,0,0,1,2,1,6,0,0,0,1",
        f"Style: LowerThirdSub,{cap_cfg['ass_fontname']},{lt_sub_sz},{muted_text},{muted_text},{outline_black},{back_shadow},{cap_cfg['ass_bold']},0,0,0,100,100,0,0,1,1,1,6,0,0,0,1",
    ]

    ass_events: List[str] = []
    srt_entries: List[str] = []
    normalized_events: List[Dict[str, Any]] = []
    warnings: List[str] = list(_glyph_warns)
    srt_idx = 1

    max_w = int(text_box["max_width"])
    duration_s = float(plan.get("duration_s") or 0.0)

    # Motion graphics layer (strictly vector hairlines / progress bar inside safe_box; zero dark boxes!)
    if eff_mg in ("subtle", "dynamic") and duration_s >= 1.0:
        bar_pad_x = 40
        sb_x0 = int(safe_box["x_min"]) + bar_pad_x
        sb_x1 = int(safe_box["x_max"]) - bar_pad_x
        bar_w = max(80, sb_x1 - sb_x0)
        bar_h = 4
        if eff_mg == "dynamic":
            prog_y = int(safe_box["y_max"]) - 12
            # Subtle background track + stepped progress fill synced to timeline duration
            ass_events.append(
                f"Dialogue: 0,{_format_ass_time(0.0)},{_format_ass_time(duration_s)},MotionAccent,,0,0,0,,"
                f"{{\\an7\\pos({sb_x0},{prog_y})\\alpha&HAA&\\p1}}{_ass_rect_path(bar_w, bar_h)}{{\\p0}}"
            )
            n_steps = max(4, min(24, int(round(duration_s / 2.5))))
            step_dt = duration_s / float(n_steps)
            for s_i in range(n_steps):
                t0 = s_i * step_dt
                t1 = duration_s if s_i == n_steps - 1 else (s_i + 1) * step_dt
                fill_w = max(8, int(round(bar_w * ((s_i + 1) / float(n_steps)))))
                ass_events.append(
                    f"Dialogue: 0,{_format_ass_time(t0)},{_format_ass_time(t1)},MotionAccent,,0,0,0,,"
                    f"{{\\an7\\pos({sb_x0},{prog_y})\\alpha&H30&\\p1}}{_ass_rect_path(fill_w, bar_h)}{{\\p0}}"
                )
        # Tasteful top accent hairline + centered diamond ornament strictly inside safe_box
        top_line_w = min(280 if fmt == "9:16" else 360, bar_w)
        top_line_x = max(int(safe_box["x_min"]) + 8, min(int(safe_box["x_max"]) - top_line_w - 8, cx - top_line_w // 2))
        top_line_y = int(safe_box["y_min"]) + 10
        ass_events.append(
            f"Dialogue: 0,{_format_ass_time(0.0)},{_format_ass_time(duration_s)},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({top_line_x},{top_line_y})\\alpha&H68&\\p1}}{_ass_rect_path(top_line_w, 3)}{{\\p0}}"
        )
        d_x = max(int(safe_box["x_min"]) + 12, min(int(safe_box["x_max"]) - 12, cx - 5))
        d_y = top_line_y - 4
        ass_events.append(
            f"Dialogue: 0,{_format_ass_time(0.0)},{_format_ass_time(duration_s)},MotionAccent,,0,0,0,,"
            f"{{\\an7\\pos({d_x},{d_y})\\alpha&H30&\\p1}}m 5 0 l 10 5 l 5 10 l 0 5{{\\p0}}"
        )

    # Broadcast Lower Third identification card (RTL lower-right, zero overlap with lifted caption box!)
    _emit_lower_third(
        ass_events,
        lt_cfg=lt_cfg,
        fmt=fmt,
        safe_box=safe_box,
        duration_s=duration_s,
        surface_bgr=surface_bgr,
        accent1_bgr=accent1_bgr,
        accent2_bgr=accent2_bgr,
        is_ruqaa=("ruqaa" in hook_cfg["family"].lower() or "ruqaa" in cap_cfg["family"].lower()),
    )

    plan_cuts = list(plan.get("cuts") or [])
    for ev in plan.get("subtitle_events", []):
        raw_txt = sanitize_em_dash(str(ev.get("text", "")))
        if not raw_txt:
            continue
        st = float(ev["start_s"])
        en = float(ev["end_s"])
        if en <= st:
            continue

        zone = str(ev.get("zone", "caption")).lower()
        hi = bool(ev.get("highlight", False))
        # Auto-promote peak-energy climax verses to gold CaptionAccent (whole-line RTL-safe)
        if not hi and zone != "hook" and eff_mg == "dynamic" and plan_cuts:
            ev_mid = 0.5 * (st + en)
            for pc in plan_cuts:
                if float(pc.get("start_s", 0.0)) <= ev_mid <= float(pc.get("end_s", 0.0)):
                    if int(pc.get("energy_level", 5)) >= 9:
                        hi = True
                    break
        if zone == "hook":
            active_fam = hook_cfg["family"]
            active_sz = hook_sz
            active_floor = hook_floor
            y_pos = int(hook_zone["anchor_y"])
            style_name = "HookAccent" if hi else "Hook"
            if "zunburk" in active_fam.lower() and has_yeh_noon_ending(raw_txt):
                style_name = "HookSafeSwap"
                active_fam = swap_fam
                warnings.append(f"TS Zunburk VF `-ين` guard swapped to {swap_fam} for {raw_txt!r}.")
            max_words = 4 if fmt == "9:16" else 6
            max_chars = 22 if fmt == "9:16" else 38
        else:
            active_fam = cap_cfg["family"]
            active_sz = cap_sz
            active_floor = cap_floor
            y_pos = int(cap_zone["anchor_y"])
            style_name = "CaptionAccent" if hi else "Caption"
            max_words = (5 if cap_density == "burst" else 6) if fmt == "9:16" else 8
            max_chars = (26 if cap_density == "burst" else 32) if fmt == "9:16" else 48

        bursts = partition_safe_lines(
            raw_txt,
            active_sz,
            max_width_px=max_w,
            max_words_per_line=max_words,
            max_chars_per_line=max_chars,
            max_lines=2 if (fmt != "16:9" or zone == "caption") else 1,
            font_floor_px=active_floor,
        )
        # Spoken-weight proportional burst timing so longer bursts get proportionally more time
        weights = [_burst_weight(lines) for lines in bursts]
        total_w = max(1e-6, sum(weights))
        total_dur = en - st
        raw_durs = [total_dur * (w / total_w) for w in weights]
        if len(raw_durs) > 1 and total_dur >= 0.65 * len(raw_durs):
            raw_durs = [max(0.65, d) for d in raw_durs]
            scale_d = total_dur / sum(raw_durs)
            raw_durs = [d * scale_d for d in raw_durs]

        is_ruqaa = "ruqaa" in active_fam.lower()
        t_cursor = st

        for b_idx, lines in enumerate(bursts):
            b_st = t_cursor
            b_en = en if b_idx == len(bursts) - 1 else (t_cursor + raw_durs[b_idx])
            t_cursor = b_en
            lt_overlaps = bool(
                lt_cfg.get("enabled")
                and b_st < float(lt_cfg.get("end_s", 6.20)) + 0.15
                and b_en > float(lt_cfg.get("start_s", 0.65)) - 0.15
            )
            y_cur = y_pos
            if fmt == "9:16" and zone == "caption":
                y_cur = min(y_pos, 1180 if len(lines) == 2 else 1205)
                if lt_overlaps:
                    y_cur = min(y_cur, 1165)
            elif fmt == "16:9" and zone == "caption":
                y_cur = min(y_pos, 835 if len(lines) == 2 else 865)
                if lt_overlaps:
                    y_cur = min(y_cur, 725)

            fitted_sz = _fit_event_font_size(lines, active_sz, max_w, active_floor)
            fs_tag = f"\\fs{fitted_sz}" if fitted_sz != active_sz else ""
            line_gap = int(round(fitted_sz * 1.12))

            # Styled adaptive Text Box behind active caption/hook
            if eff_text_box != "none":
                _emit_styled_text_box(
                    ass_events,
                    style_id=eff_text_box,
                    b_st=b_st,
                    b_en=b_en,
                    cx=cx,
                    y_cur=y_cur,
                    lines=lines,
                    font_sz=fitted_sz,
                    line_gap=line_gap,
                    safe_box=safe_box,
                    is_highlight=hi,
                    surface_bgr=surface_bgr,
                    accent1_bgr=accent1_bgr,
                    accent2_bgr=accent2_bgr,
                )

            proc_lines: List[str] = []
            for ln in lines:
                s_ln = isolate_bidi_ltr_tokens(ln)
                if is_ruqaa:
                    s_ln = apply_aref_ruqaa_zwj_guard(s_ln)
                proc_lines.append(f"{RLE}{s_ln}{PDF}")

            if use_word_reveal and zone != "hook":
                # Pure-RTL per-line progressive acoustic word-by-word reveal (zero mid-line tags!)
                word_sched = _compute_acoustic_word_schedule(lines, b_st, b_en, vocal_env)
                n_ln = len(proc_lines)
                for l_idx, p_ln in enumerate(proc_lines):
                    y_line = y_cur if n_ln == 1 else (y_cur - line_gap // 2 + l_idx * line_gap)
                    l_sched = word_sched[l_idx] if l_idx < len(word_sched) else []
                    base_tag = _motion_tag_for_event(eff_motion, cx, y_line)
                    clip_tags = _build_rtl_word_clip_tags(
                        l_sched, b_st=b_st, cx=cx, y_line=y_line, font_sz=fitted_sz, safe_box=safe_box
                    )
                    tag_final = base_tag[:-1] + fs_tag + clip_tags + "}"
                    ass_events.append(
                        f"Dialogue: 2,{_format_ass_time(b_st)},{_format_ass_time(b_en)},{style_name},,0,0,0,,{tag_final}{p_ln}"
                    )
            else:
                motion_tag = _motion_tag_for_event(eff_motion, cx, y_cur)
                if fs_tag:
                    motion_tag = motion_tag[:-1] + fs_tag + "}"
                ass_body = "\\N".join(proc_lines)
                ass_events.append(
                    f"Dialogue: 2,{_format_ass_time(b_st)},{_format_ass_time(b_en)},{style_name},,0,0,0,,{motion_tag}{ass_body}"
                )

            # Subtle animated divider + twin pulse wing ticks beneath text box only when no Text Box owns the border
            if eff_mg in ("subtle", "dynamic") and eff_text_box == "none":
                div_w = min(220 if fmt == "9:16" else 320, int(max_w * 0.45))
                div_x = max(int(safe_box["x_min"]) + 8, min(int(safe_box["x_max"]) - div_w - 8, cx - div_w // 2))
                offset_below = int(round(fitted_sz * (0.95 if len(lines) == 1 else 1.55)))
                div_y = min(int(safe_box["y_max"]) - 28, max(int(safe_box["y_min"]) + 24, y_cur + offset_below))
                ass_events.append(
                    f"Dialogue: 1,{_format_ass_time(b_st)},{_format_ass_time(b_en)},MotionAccent,,0,0,0,,"
                    f"{{\\an7\\pos({div_x},{div_y})\\fad(180,150)\\alpha&H48&\\p1}}{_ass_rect_path(div_w, 3)}{{\\p0}}"
                )
                if eff_mg == "dynamic" and hi:
                    tick_w = 18
                    lx = max(int(safe_box["x_min"]) + 8, div_x - tick_w - 10)
                    rx = min(int(safe_box["x_max"]) - tick_w - 8, div_x + div_w + 10)
                    for tx_pos in (lx, rx):
                        ass_events.append(
                            f"Dialogue: 1,{_format_ass_time(b_st)},{_format_ass_time(b_en)},MotionAccent,,0,0,0,,"
                            f"{{\\an7\\pos({tx_pos},{div_y - 1})\\fad(140,140)\\alpha&H28&\\p1}}{_ass_rect_path(tick_w, 5)}{{\\p0}}"
                        )

            srt_txt = "\n".join(proc_lines)
            srt_entries.append(
                f"{srt_idx}\n{_format_srt_time(b_st)} --> {_format_srt_time(b_en)}\n{srt_txt}\n"
            )
            srt_idx += 1
            normalized_events.append({
                "zone": zone,
                "style": style_name,
                "font_family": active_fam,
                "font_size_px": fitted_sz,
                "start_s": round(b_st, 3),
                "end_s": round(b_en, 3),
                "x": cx,
                "y": y_cur,
                "lines": lines,
                "typography_motion": eff_motion,
                "text_box_style": eff_text_box,
            })

    ass_content = "\n".join([
        "[Script Info]",
        f"Title: {plan['genre']} {fmt} Montage",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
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
    srt_content = "\n".join(srt_entries)

    if ass_out is not None:
        p_ass = Path(ass_out).resolve()
        p_ass.parent.mkdir(parents=True, exist_ok=True)
        p_ass.write_text(ass_content, encoding="utf-8")
    if srt_out is not None:
        p_srt = Path(srt_out).resolve()
        p_srt.parent.mkdir(parents=True, exist_ok=True)
        p_srt.write_text(srt_content, encoding="utf-8")

    return {
        "format": fmt,
        "width": width,
        "height": height,
        "event_count": len(normalized_events),
        "events": normalized_events,
        "typography_motion": eff_motion,
        "motion_graphics": eff_mg,
        "warnings": warnings,
        "ass_text": ass_content,
        "srt_text": srt_content,
        "ass_path": str(Path(ass_out).resolve()) if ass_out else None,
        "srt_path": str(Path(srt_out).resolve()) if srt_out else None,
    }


def build_montage_ass(
    plan: Dict[str, Any],
    *,
    ass_out: Optional[Union[str, Path]] = None,
    srt_out: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Alias wrapper around `build_director_ass_and_srt` for ASS/SRT generation."""
    return build_director_ass_and_srt(
        plan,
        ass_out=ass_out,
        srt_out=srt_out,
        fonts_dir=fonts_dir,
    )


def ff_filter_escape(path: Union[str, Path]) -> str:
    """Escape filesystem paths for single-quoted FFmpeg filter options (`filename='...':fontsdir='...'`)."""
    return str(path).replace("\\", "/").replace(":", "\\:").replace("'", "'\\\\\\''")


def _ff_filter_escape(path: Union[str, Path]) -> str:
    return ff_filter_escape(path)


def _scan_gray_bbox(frame_bytes: bytes, width: int, height: int, threshold: int = 4) -> Optional[Tuple[int, int, int, int]]:
    expected = width * height
    if len(frame_bytes) < expected:
        return None
    y_min, y_max = height, -1
    x_min, x_max = width, -1
    mv = memoryview(frame_bytes)[:expected]
    for y in range(height):
        row = mv[y * width : (y + 1) * width]
        if max(row) <= threshold:
            continue
        y_min = min(y_min, y)
        y_max = max(y_max, y)
        for x in range(width):
            if row[x] > threshold:
                x_min = min(x_min, x)
                break
        for x in range(width - 1, -1, -1):
            if row[x] > threshold:
                x_max = max(x_max, x)
                break
    return None if y_max < 0 else (x_min, y_min, x_max, y_max)


def audit_ass_safe_zone_dual(
    ass_path: Union[str, Path],
    *,
    fmt: str = "9:16",
    fonts_dir: Optional[Union[str, Path]] = None,
    max_samples: int = 16,
) -> Dict[str, Any]:
    """Audit rendered ASS glyph bounding boxes & `libass` fontselect logs for `16:9` or `9:16`."""
    src = Path(ass_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"ASS file not found: {src}")
    vdir = resolve_fonts_dir(fonts_dir)
    presets = load_genre_presets()["formats"]
    if fmt not in presets:
        raise ValueError(f"Unsupported format {fmt!r}")
    fspec = presets[fmt]
    width = int(fspec["width"])
    height = int(fspec["height"])
    safe_box = fspec["safe_box"]

    text = src.read_text(encoding="utf-8")
    lines = text.splitlines()
    header_lines: List[str] = []
    parsed_events: List[Tuple[int, float, float, str, str]] = []
    in_events = False
    for ln in lines:
        if ln.strip().lower() == "[events]":
            in_events = True
            header_lines.append(ln)
            continue
        if not in_events or ln.startswith("Format:"):
            header_lines.append(ln)
        elif ln.startswith("Dialogue:"):
            parts = ln.split(",", 9)
            if len(parts) == 10:
                parsed_events.append((len(parsed_events), _parse_ass_time(parts[1]), _parse_ass_time(parts[2]), parts[3].strip(), ln))

    if not parsed_events:
        return {
            "passed": True,
            "format": fmt,
            "checked_frames": 0,
            "fontselect_checked": "skipped_no_text_events",
            "violations": [],
            "warnings": ["No Dialogue events found (zero-word mode)."],
        }

    violations: List[str] = []
    for ln in lines:
        if ln.startswith("Dialogue:"):
            body = ln.split(",", 9)[-1]
            stripped_lead = re.sub(r"^\{[^}]*\}", "", body)
            if _MIDLINE_COLOR_RE.search(stripped_lead):
                violations.append(f"Mid-line ASS color tag detected: {body!r}")

    text_events = [e for e in parsed_events if e[3] != "MotionAccent"]
    accent_events = [e for e in parsed_events if e[3] == "MotionAccent"]
    text_cap = max(max_samples, 64)
    if len(text_events) <= text_cap:
        sampled_text = text_events
    else:
        step = max(1, len(text_events) // text_cap)
        sampled_text = text_events[::step][:text_cap]
    if len(accent_events) <= 6:
        sampled_acc = accent_events
    else:
        acc_step = max(1, len(accent_events) // 6)
        sampled_acc = accent_events[::acc_step][:6]
    sampled = sampled_text + sampled_acc
    probe_lines = list(header_lines)
    slot_dur = 0.1
    for slot_idx, (_, _, _, _, raw_dialogue) in enumerate(sampled):
        norm_ln = _normalize_probe_ass_line(raw_dialogue)
        parts = norm_ln.split(",", 9)
        parts[1] = _format_ass_time(slot_idx * slot_dur)
        parts[2] = _format_ass_time((slot_idx + 1) * slot_dur)
        probe_lines.append(",".join(parts))

    total_probe_dur = len(sampled) * slot_dur
    frame_size = width * height
    frame_reports: List[Dict[str, Any]] = []
    fontselect_lines: List[str] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        probe_ass = Path(tmpdir) / "probe.ass"
        probe_ass.write_text("\n".join(probe_lines) + "\n", encoding="utf-8")
        vf = f"ass=filename='{_ff_filter_escape(probe_ass)}':fontsdir='{_ff_filter_escape(vdir)}'"
        cmd = [
            "ffmpeg", "-v", "verbose", "-f", "lavfi",
            "-i", f"color=c=black:s={width}x{height}:r=10:d={total_probe_dur:.2f}",
            "-vf", vf, "-frames:v", str(len(sampled)), "-f", "rawvideo", "-pix_fmt", "gray", "-",
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=60, check=False)
        stderr_txt = proc.stderr.decode("utf-8", errors="replace")
        fontselect_lines = [ln.strip() for ln in stderr_txt.splitlines() if "fontselect:" in ln]
        for fs_ln in fontselect_lines:
            low_fs = fs_ln.lower()
            if any(fb in fs_ln for fb in _FALLBACK_LIBASS_FONTS) or "missing glyph" in low_fs or "glyph 0x" in low_fs:
                violations.append(f"libass font fallback detected: {fs_ln}")

        raw_out = proc.stdout
        for idx, (orig_idx, s_t, e_t, style_name, _) in enumerate(sampled):
            chunk = raw_out[idx * frame_size : (idx + 1) * frame_size]
            bbox = _scan_gray_bbox(chunk, width=width, height=height)
            if bbox is None:
                continue
            bx0, by0, bx1, by1 = bbox
            frame_reports.append({
                "event_index": orig_idx,
                "style": style_name,
                "start_s": round(s_t, 2),
                "end_s": round(e_t, 2),
                "bbox": {"x_min": bx0, "y_min": by0, "x_max": bx1, "y_max": by1},
            })
            if bx0 < safe_box["x_min"] or bx1 > safe_box["x_max"] or by0 < safe_box["y_min"] or by1 > safe_box["y_max"]:
                violations.append(
                    f"Event #{orig_idx} ({style_name}) bbox [{bx0},{by0},{bx1},{by1}] escapes {fmt} safe_box "
                    f"[{safe_box['x_min']},{safe_box['y_min']},{safe_box['x_max']},{safe_box['y_max']}]."
                )

    return {
        "passed": len(violations) == 0,
        "format": fmt,
        "checked_frames": len(frame_reports),
        "fontselect_checked": "passed" if not any("fallback" in v for v in violations) else "failed",
        "fontselect": fontselect_lines,
        "violations": violations,
        "warnings": [],
        "frames": frame_reports,
    }


def estimate_gate2_ai_clips(
    plan: Dict[str, Any],
    *,
    ai_clips: int = 0,
    resolution: str = "720p",
    gate_1b_approved: bool = False,
    gate_2_approved: bool = False,
    candidate_prompts: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """
    Compute GATE 2 Omni 1.2 Flash credit quote & enforce GATE 1B + GATE 2 approval locks.
    `ai_clips == 0` stays `0 credits`; `ai_clips > 0` is blocked until GATE 1B passes and both approvals are True.
    """
    n_clips = max(0, int(ai_clips))
    res = str(resolution or "720p").strip().lower()
    if res not in ("360p", "720p"):
        raise ValueError(f"Unsupported AI clip resolution {resolution!r}; expected '360p' or '720p'.")

    if n_clips == 0:
        return {
            "gate_status": "ZERO_CREDIT_LOCAL_ONLY",
            "allowed": True,
            "credits_spent": 0,
            "estimated_credits": 0,
            "ai_clips": 0,
            "resolution": res,
            "gate_1b_passed": True,
            "gate_1b_approved": True,
            "gate_2_approved": True,
            "requires_explicit_user_approval": False,
            "candidate_shots": [],
        }

    genre = str(plan.get("genre", "spoken_word_or_general"))
    vis_dir = plan.get("visual_directives") or {}
    reverence = bool(plan.get("respectful_reverence_lock", vis_dir.get("respectful_reverence_lock", False)))
    allow_inst = bool(plan.get("allow_instrument_imagery", vis_dir.get("allow_instrument_imagery", True)))
    palette = plan.get("palette") or {}
    cuts = list(plan.get("cuts") or [])
    provided_prompts = list(candidate_prompts or plan.get("candidate_ai_prompts") or [])

    rate_per_sec = 1 if res == "360p" else 3
    total_credits = 0
    all_1b_passed = True
    candidate_shots: List[Dict[str, Any]] = []

    for idx in range(n_clips):
        cut = cuts[idx % len(cuts)] if cuts else {"duration_s": 5.0, "section_label": "Scene"}
        clip_dur = max(3, min(10, int(round(float(cut.get("duration_s", 5.0))))))
        motif = str(vis_dir.get("motion_motif", "atmospheric_motion")).replace("_", " ")
        if idx < len(provided_prompts) and str(provided_prompts[idx]).strip():
            prompt = str(provided_prompts[idx]).strip()
        elif reverence and not allow_inst:
            prompt = (
                f"Medium architectural interior framing at eye level: serene chiaroscuro candlelight and soft "
                f"drifting dust motes matching {motif}, smooth slow dolly push-in, calm matte stone walls."
            )
        else:
            prompt = (
                f"Medium wide visual stage framing: tactile {motif} surface motion synced to {genre} energy, "
                f"smooth Steadicam glide in crisp balanced studio lighting with clean open negative space."
            )
        _ = palette  # never leak hex codes into generative video prompts

        waste_lint = lint_flow_credit_waste_7_causes(
            prompt,
            duration_s=float(clip_dur),
            has_reference_still=True,
        )
        feas = audit_generative_shot_feasibility(
            float(clip_dur),
            dialogue_turns=[],
            physical_actions=["smooth camera push-in"],
            mode="ingredients",
        )
        reverence_violations: List[str] = []
        if reverence or not allow_inst:
            gr_res = enforce_sacred_and_cultural_guardrails(prompt, genre=genre, reverence=reverence)
            if not gr_res["passed"]:
                reverence_violations.extend(gr_res["violations"])

        feas_ok = bool(feas.get("valid", feas.get("passed", True)))
        shot_ok = bool(waste_lint.get("valid", True) and feas_ok and not reverence_violations)
        if not shot_ok:
            all_1b_passed = False

        shot_credits = clip_dur * rate_per_sec
        total_credits += shot_credits
        candidate_shots.append({
            "clip_index": idx + 1,
            "duration_s": clip_dur,
            "resolution": res,
            "estimated_credits": shot_credits,
            "prompt": waste_lint.get("surgically_rewritten_prompt", prompt),
            "gate_1b_passed": shot_ok,
            "reverence_violations": reverence_violations,
            "waste_lint": waste_lint,
            "feasibility": feas,
        })

    if not all_1b_passed:
        status = "BLOCKED_GATE_1B_FAILED"
        allowed = False
    elif not (gate_1b_approved and gate_2_approved):
        status = "BLOCKED_PENDING_GATE_2_APPROVAL"
        allowed = False
    else:
        status = "APPROVED"
        allowed = True

    return {
        "gate_status": status,
        "allowed": allowed,
        "credits_spent": 0,
        "estimated_credits": total_credits,
        "ai_clips": n_clips,
        "resolution": res,
        "gate_1b_passed": all_1b_passed,
        "gate_1b_approved": bool(gate_1b_approved),
        "gate_2_approved": bool(gate_2_approved),
        "requires_explicit_user_approval": not allowed,
        "zero_credit_alternative": "Default 0-credit procedural motion canvas + Track A local media cuts.",
        "candidate_shots": candidate_shots,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for testing genre classification & montage planning from a study JSON."""
    parser = argparse.ArgumentParser(description="Multi-Genre Montage Director (R2).")
    parser.add_argument("study_json", help="Path to study_report.json from audio_study.py")
    parser.add_argument("--genre", default="auto", help="auto or explicit genre ID")
    parser.add_argument("--format", dest="fmt", default="9:16", choices=list(VALID_FORMATS))
    parser.add_argument("--editing-style", default="auto", help="auto or one of 6 editing styles")
    parser.add_argument("--font-profile", default="auto", choices=["auto", *VALID_FONT_PROFILES])
    parser.add_argument("--typography-motion", default="auto", choices=["auto", *VALID_TYPOGRAPHY_MOTIONS])
    parser.add_argument("--motion-graphics", default="auto", choices=list(VALID_MOTION_GRAPHICS))
    parser.add_argument("--text-scale", type=float, default=1.0)
    parser.add_argument("--design-school", default=None)
    parser.add_argument("--archetype", default="auto", choices=["auto", *VALID_VIDEO_ARCHETYPES])
    parser.add_argument("--director-mode", default="dual_pre_and_post", choices=list(VALID_DIRECTOR_MODES))
    parser.add_argument("--shots-override", default=None)
    parser.add_argument("--brief", default="")
    parser.add_argument("--out", default=None)
    args = parser.parse_args(list(argv) if argv is not None else None)

    study = json.loads(Path(args.study_json).read_text(encoding="utf-8"))
    cls = classify_audio_genre(study, genre_hint=args.genre, title_or_brief=args.brief)
    plan = direct_montage_plan(
        study,
        cls,
        fmt=args.fmt,
        design_school=args.design_school,
        title_or_brief=args.brief,
        editing_style=args.editing_style,
        font_profile=args.font_profile,
        typography_motion=args.typography_motion,
        motion_graphics=args.motion_graphics,
        text_scale=args.text_scale,
        archetype=args.archetype,
        director_mode=args.director_mode,
        shots_override=args.shots_override,
    )
    payload = json.dumps(plan, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(payload, encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
