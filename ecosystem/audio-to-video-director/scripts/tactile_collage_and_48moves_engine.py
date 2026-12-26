#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tactile Two-Layer Paper-World Collage, 48 Whole-Layer Arabic Canvas Moves,
6 Deterministic seek(t) Motion Grammars, CDP sRGB->BT.709 Pipe & Dual-Pass
Post-Mix ASR Intelligibility QA Engine (CineFlow AI Studio v18.7.0).

Clean-room Apache-2.0 pure-stdlib implementation enforcing:
- Authentic 2-layer 3-octave value-noise fibrous paper + 40-tick Sun + perforated stamps
  (hard ban on flat repeating CSS zig-zag polygons and box-shadow)
- Whole-Layer HarfBuzz-Shaped Arabic Canvas Sampling across all 48 text animations
  (zero character-level DOM splitting)
- 6 deterministic pure-function seek(t) motion grammars with RULE #3 (Cloud Trinity
  for cinema; 05_glass_3d scoped strictly to 5-8s UI/chart/logo moments), Case A
  Client Sheet Supremacy, and I5 genre firewall
- Explicit sRGB -> BT.709 FFmpeg color metadata flags preventing bt601 color shift
- Dual-Pass Post-Mix ASR Intelligibility audit detecting SFX-masked speech windows
"""

from __future__ import annotations

import difflib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION
_ROOT_DIR: Path = Path(__file__).resolve().parent.parent
_REGISTRY_PATH: Path = _ROOT_DIR / "resources" / "arabic_48_text_moves_and_6_motion_grammars.json"

_AR_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_PUNCT_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)
_SPACES_RE = re.compile(r"\s+")

_RESTRICTED_I5_GENRES = {
    "sacred_elegy_or_khutbah",
    "academic_stem_capstone",
}

_GRAMMAR_KEYWORDS: Dict[str, Sequence[str]] = {
    "03_paper_collage": ("collage", "paper", "cutout", "stamp", "editorial", "festival", "كولاج", "ورق", "قصاص", "طوابع", "مهرجان", "بازار"),
    "06_doodle_sketch": ("doodle", "sketch", "marker", "boil", "callout", "street", "food", "دودل", "قلم", "اسكتش", "رسم", "مطبخ", "أكل"),
    "02_bento_grid": ("bento", "dashboard", "stats", "grid", "metric", "report", "بينتو", "شبكة", "إحصاء", "تقرير", "بطاقات"),
    "04_documentary_map": ("map", "route", "geopolitics", "travel", "documentary", "flight", "خريطة", "وثائقي", "رحلة", "جغرافيا", "مسار"),
    "05_glass_3d": ("glass", "3d ui", "logo slab", "chart", "saas", "app", "زجاج", "تطبيق", "واجهة", "شعار"),
    "01_kinetic_typography": ("kinetic", "typography", "manifesto", "quote", "slam", "تايبو", "نص حركي", "اقتباس", "خطاب"),
}


def load_tactile_and_48moves_registry() -> Dict[str, Any]:
    """Load the clean-room v18.7.0 tactile collage, 48-move, and 6-grammar registry."""
    raw = _REGISTRY_PATH.read_text(encoding="utf-8")
    return json.loads(raw)


def list_arabic_48_text_moves(family: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return all 48 whole-layer Arabic canvas text moves, optionally filtered by family."""
    reg = load_tactile_and_48moves_registry()
    moves = list(reg.get("arabic_48_text_moves", []))
    if family and family.strip().lower() not in ("", "all"):
        fam_norm = family.strip().lower()
        return [m for m in moves if str(m.get("family", "")).lower() == fam_norm]
    return moves


def list_6_motion_grammars() -> List[Dict[str, Any]]:
    """Return all 6 deterministic pure-function seek(t) motion grammars."""
    reg = load_tactile_and_48moves_registry()
    return list(reg.get("deterministic_6_motion_grammars", []))


def validate_whole_layer_arabic_moves(
    move_ids: Sequence[str],
    *,
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    per_char_dom_split: bool = False,
    uses_css_zigzag_polygon: bool = False,
    uses_css_scale_on_bento: bool = False,
    glass_3d_used_for_cinema: bool = False,
) -> Dict[str, Any]:
    """Audit requested Arabic canvas moves & tactile craft invariants against the zero-conflict firewall."""
    conflicts: List[Dict[str, str]] = []
    if sheet_mode == "attached_client_sheet_case_a":
        return {
            "engine_version": ENGINE_VERSION,
            "valid": True,
            "status": "CASE_A_CLIENT_SHEET_SUPREMACY",
            "override_allowed": False,
            "conflicts": [],
            "validated_moves": [],
            "note": "Case A attached client Design Sheet takes 100% precedence; bespoke tactile/move presets remain on standby.",
        }

    if per_char_dom_split:
        conflicts.append(
            {
                "code": "ARABIC_CHARACTER_SPLITTING_FORBIDDEN",
                "detail": "Never split Arabic strings into per-character DOM spans; render once via HarfBuzz to an offscreen canvas and transform integer pixel slices only.",
            }
        )
    if uses_css_zigzag_polygon:
        conflicts.append(
            {
                "code": "PERIODIC_CSS_ZIGZAG_TORN_PAPER_FORBIDDEN",
                "detail": "Replace flat uniform CSS clip-path zig-zag polygons with genuine 2-layer 3-octave value-noise torn rims + fibrous texture + directional drop-shadow.",
            }
        )
    if uses_css_scale_on_bento:
        conflicts.append(
            {
                "code": "BENTO_CSS_SCALE_DISTORTION_FORBIDDEN",
                "detail": "Animate Bento hero expansion using real left/top/width/height layout coordinates (expo.inOut), never CSS scale(), to prevent corner/font distortion.",
            }
        )
    if glass_3d_used_for_cinema:
        conflicts.append(
            {
                "code": "RULE3_GLASS_3D_CINEMA_SUBSTITUTE_FORBIDDEN",
                "detail": "05_glass_3d (Three.js MeshPhysicalMaterial) is strictly scoped to 5-8s UI/chart/logo moments; execute 3D/live cinema on the Cloud Creative Trinity.",
            }
        )

    reg_moves = {m["move_id"]: m for m in list_arabic_48_text_moves()}
    validated: List[Dict[str, Any]] = []
    is_restricted = genre in _RESTRICTED_I5_GENRES
    for mid in move_ids:
        entry = reg_moves.get(str(mid).strip())
        if entry is None:
            conflicts.append(
                {
                    "code": "UNKNOWN_ARABIC_TEXT_MOVE",
                    "detail": f"Move ID '{mid}' is not in the 48-move Arabic canvas registry.",
                }
            )
            continue
        if is_restricted and not bool(entry.get("safe_for_sacred_and_academic", True)):
            conflicts.append(
                {
                    "code": "I5_GENRE_MOVE_INCOMPATIBLE",
                    "detail": f"Move '{mid}' ({entry['name']}) is blocked under I5 Eligibility Firewall for genre '{genre}'.",
                }
            )
            continue
        validated.append(entry)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(conflicts) == 0,
        "status": "WHOLE_LAYER_ARABIC_CRAFT_VALIDATED" if not conflicts else "FIREWALL_CONFLICT_BLOCKED",
        "override_allowed": True,
        "genre": genre,
        "conflicts": conflicts,
        "validated_moves": validated,
    }


def compile_paper_world_canvas_spec(
    brief: str = "",
    *,
    accent_hex: str = "#E31E38",
    paper_dark_hex: str = "#171918",
    paper_light_hex: str = "#F2EFE6",
    aspect_ratio: str = "9:16",
    fps: int = 30,
) -> Dict[str, Any]:
    """Compile a deterministic two-layer fibrous Paper-World Canvas 2D specification."""
    reg = load_tactile_and_48moves_registry()
    pw = reg["tactile_paper_world_spec"]
    dims = {"9:16": (1080, 1920), "16:9": (1920, 1080), "4:5": (1080, 1350), "1:1": (1080, 1080)}
    width, height = dims.get(aspect_ratio, (1080, 1920))
    return {
        "engine_version": ENGINE_VERSION,
        "world_id": "paper_world_cutout_studio",
        "brief_summary": str(brief).strip()[:160],
        "canvas": {
            "width": width,
            "height": height,
            "aspect_ratio": aspect_ratio,
            "fps": int(fps),
            "explicit_rtl_direction": True,
            "pure_function_render_f": True,
        },
        "palette": {
            "paper_dark_60": paper_dark_hex,
            "paper_light_30": paper_light_hex,
            "brand_accent_10": accent_hex,
            "min_wcag_contrast_ratio": 7.0,
        },
        "materiality": {
            "paper_octaves_px": list(pw["paper_texture_octaves_px"]),
            "micro_fibers_count": int(pw["micro_fibers_count"]),
            "torn_edge_layers": int(pw["torn_edge_layers"]),
            "torn_edge_noise_formula": pw["torn_edge_noise_formula"],
            "outer_rim_inset_px": list(pw["outer_rim_inset_px"]),
            "tilt_deg_range": list(pw["tilt_deg_range"]),
            "periodic_css_zigzag_banned": True,
            "shadow_rule": pw["shadow_rule"],
            "stepped_grain_fps": int(pw["stepped_overlay_grain_fps"]),
        },
        "world_props": {
            "rotating_sun_radial_ticks": int(pw["focal_sun_radial_ticks"]),
            "matte_key_hex": pw["matte_chroma_key_hex"],
            "cutout_paper_rim_px": float(pw["cutout_paper_rim_px"]),
            "cutout_dilation_angles": int(pw["cutout_rim_dilation_angles"]),
            "perforated_stamps_op": pw["perforated_stamp_composite_op"],
            "props_list": list(pw["world_props"]),
            "world_transitions": list(pw["world_transitions"]),
        },
    }


def _infer_grammar_from_brief(brief: str, genre: str) -> str:
    low = str(brief or "").lower()
    best_id = "03_paper_collage"
    best_score = 0
    for gid, kws in _GRAMMAR_KEYWORDS.items():
        score = sum(1 for kw in kws if kw in low)
        if score > best_score:
            best_score = score
            best_id = gid
    if best_score == 0:
        if genre in _RESTRICTED_I5_GENRES:
            return "01_kinetic_typography"
        if genre == "tech_saas_real_ui_launch":
            return "02_bento_grid"
        if genre == "documentary_interview_podcast":
            return "04_documentary_map"
    if genre in _RESTRICTED_I5_GENRES and best_id == "06_doodle_sketch":
        return "01_kinetic_typography"
    return best_id


def select_tactile_world_and_moves(
    brief: str = "",
    *,
    grammar_id: str = "auto",
    move_ids: Optional[Sequence[str]] = None,
    genre: str = "cultural_event_coverage",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    aspect_ratio: str = "9:16",
    fps: int = 30,
) -> Dict[str, Any]:
    """Select a conflict-free deterministic seek(t) motion grammar + whole-layer Arabic canvas moves."""
    if sheet_mode == "attached_client_sheet_case_a":
        return {
            "engine_version": ENGINE_VERSION,
            "valid": True,
            "status": "CASE_A_CLIENT_SHEET_SUPREMACY",
            "selected_grammar": None,
            "validated_moves": [],
            "cdp_bt709": build_cdp_bt709_ffmpeg_args(fps=fps),
        }

    grammars = {g["grammar_id"]: g for g in list_6_motion_grammars()}
    resolved_gid = _infer_grammar_from_brief(brief, genre) if (not grammar_id or grammar_id == "auto") else grammar_id
    if resolved_gid not in grammars:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "status": "UNKNOWN_MOTION_GRAMMAR",
            "error": f"Unknown grammar_id '{resolved_gid}'. Valid: {sorted(grammars.keys())}",
        }

    selected_grammar = grammars[resolved_gid]
    if genre in _RESTRICTED_I5_GENRES and not bool(selected_grammar.get("safe_for_sacred_and_academic", True)):
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "status": "I5_GRAMMAR_BLOCKED",
            "error": f"Grammar '{resolved_gid}' is blocked under I5 Eligibility Firewall for genre '{genre}'.",
        }

    default_moves_by_grammar: Dict[str, List[str]] = {
        "01_kinetic_typography": ["kinetic_01", "mask_01", "shape_08"],
        "02_bento_grid": ["kinetic_12", "mask_11", "shape_11"],
        "03_paper_collage": ["mask_08", "mask_09", "shape_05"],
        "04_documentary_map": ["kinetic_12", "fx_10", "shape_08"],
        "05_glass_3d": ["fx_09", "fx_02", "mask_01"],
        "06_doodle_sketch": ["fx_05", "mask_09", "kinetic_02"],
    }
    chosen_moves = list(move_ids) if move_ids else default_moves_by_grammar[resolved_gid]
    if genre in _RESTRICTED_I5_GENRES and not move_ids:
        chosen_moves = ["kinetic_12", "mask_01", "shape_08"]

    move_check = validate_whole_layer_arabic_moves(chosen_moves, genre=genre, sheet_mode=sheet_mode)
    out: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "valid": bool(move_check["valid"]),
        "status": "TACTILE_MOTION_CRAFT_LOCKED" if move_check["valid"] else move_check["status"],
        "genre": genre,
        "aspect_ratio": aspect_ratio,
        "fps": int(fps),
        "selected_grammar": selected_grammar,
        "moves_validation": move_check,
        "cdp_bt709": build_cdp_bt709_ffmpeg_args(fps=fps),
    }
    if resolved_gid == "03_paper_collage":
        out["paper_world_spec"] = compile_paper_world_canvas_spec(brief, aspect_ratio=aspect_ratio, fps=fps)
    return out


def build_cdp_bt709_ffmpeg_args(
    fps: int = 30,
    output_mp4: str = "out.mp4",
    crf: int = 18,
) -> Dict[str, Any]:
    """Return deterministic headless-Chrome sRGB -> FFmpeg explicit BT.709 piping arguments."""
    reg = load_tactile_and_48moves_registry()
    spec = reg["cdp_bt709_pipeline_spec"]
    vf_chain = str(spec["ffmpeg_vf_bt709"])
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "image2pipe",
        "-vcodec", "png",
        "-framerate", str(int(fps)),
        "-i", "-",
        "-vf", vf_chain,
        "-c:v", "libx264",
        "-crf", str(int(crf)),
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-color_range", "tv",
        "-movflags", "+faststart",
        str(output_mp4),
    ]
    return {
        "engine_version": ENGINE_VERSION,
        "chrome_flags": list(spec["chrome_flags"]),
        "forbidden_runtime_constructs": list(spec["forbidden_runtime_constructs"]),
        "ffmpeg_vf": vf_chain,
        "ffmpeg_cmd": cmd,
    }


def _normalize_arabic_words(text: str) -> List[str]:
    cleaned = _AR_DIACRITICS_RE.sub("", str(text or ""))
    cleaned = cleaned.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    cleaned = _PUNCT_RE.sub(" ", cleaned)
    cleaned = _SPACES_RE.sub(" ", cleaned).strip().lower()
    return [tok for tok in cleaned.split(" ") if tok]


def audit_post_mix_asr_intelligibility(
    raw_transcript: str,
    mixed_transcript: str,
    *,
    min_ratio: float = 0.60,
    window_words: int = 5,
) -> Dict[str, Any]:
    """Dual-Pass Post-Mix ASR Intelligibility QA comparing raw VO transcript vs final mixed MP4 ASR."""
    raw_words = _normalize_arabic_words(raw_transcript)
    mix_words = _normalize_arabic_words(mixed_transcript)
    if not raw_words:
        return {
            "engine_version": ENGINE_VERSION,
            "passed": True,
            "overall_ratio": 1.0,
            "min_ratio_threshold": float(min_ratio),
            "masked_windows": [],
            "detail": "Empty raw transcript; nothing to audit.",
        }

    overall_ratio = round(
        difflib.SequenceMatcher(None, raw_words, mix_words).ratio(),
        4,
    )
    win = max(2, int(window_words))
    masked_windows: List[Dict[str, Any]] = []
    step = max(1, win - 1)
    for idx in range(0, len(raw_words), step):
        chunk = raw_words[idx: idx + win]
        if len(chunk) < 2 and idx > 0:
            continue
        # Find best matching contiguous slice of similar length in mixed transcript
        best_r = 0.0
        span_lo = max(0, idx - win)
        span_hi = min(len(mix_words), idx + win * 2)
        if mix_words:
            for j in range(span_lo, max(span_lo + 1, span_hi - len(chunk) + 1)):
                cand = mix_words[j: j + len(chunk)]
                r = difflib.SequenceMatcher(None, chunk, cand).ratio()
                if r > best_r:
                    best_r = r
        if best_r < float(min_ratio):
            masked_windows.append(
                {
                    "word_index_start": idx,
                    "word_index_end": idx + len(chunk) - 1,
                    "raw_phrase": " ".join(chunk),
                    "matched_ratio": round(best_r, 4),
                    "cause_hint": "Possible SFX or music masking spoken dialogue after mix",
                }
            )

    passed = (overall_ratio >= float(min_ratio)) and (len(masked_windows) == 0)
    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed,
        "overall_ratio": overall_ratio,
        "min_ratio_threshold": float(min_ratio),
        "raw_word_count": len(raw_words),
        "mixed_word_count": len(mix_words),
        "masked_window_count": len(masked_windows),
        "masked_windows": masked_windows,
    }
