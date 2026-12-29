#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tactile Two-Layer Paper-World Collage, 48 Whole-Layer Arabic Canvas Moves,
6 Deterministic seek(t) Motion Grammars, Frame-Exact setpts=N Overlay Sync,
Zero-Loop B-Roll Guard, CDP sRGB->BT.709 Pipe & Dual-Pass Post-Mix ASR
Intelligibility QA Engine (CineFlow AI Studio v21.0.0).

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
    """Load the clean-room v21.0.0 tactile collage, 48-move, and 6-grammar registry."""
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
            "frame_exact_overlay_mux": build_frame_exact_overlay_mux_spec(fps=fps),
            "safe_whisper_asr_pipe": build_safe_whisper_f32le_decode_spec(),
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
        "frame_exact_overlay_mux": build_frame_exact_overlay_mux_spec(fps=fps),
        "safe_whisper_asr_pipe": build_safe_whisper_f32le_decode_spec(),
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


def _soften_pause_endings(words: Sequence[str]) -> List[str]:
    """Normalize word-final feminine/pause orthographic variants (ة/ه vs ى/ي) on 4+ char words."""
    out: List[str] = []
    for tok in words:
        if len(tok) >= 4 and tok[-1] in ("ه", "ي", "ا"):
            out.append(tok[:-1] + "ه")
        else:
            out.append(tok)
    return out


def _best_window_match_ratio(
    chunk: Sequence[str],
    chunk_soft: Sequence[str],
    mix_words: Sequence[str],
    mix_soft: Sequence[str],
    span_lo: int,
    span_hi: int,
) -> float:
    """Compute max word-level and collapsed Arabic character-stream similarity over nearby slices."""
    if not mix_words:
        return 0.0
    raw_chars = "".join(chunk_soft)
    use_char = len(raw_chars) >= 6
    best_r = 0.0
    n_chunk = len(chunk)
    min_len = max(1, n_chunk - 2)
    max_len = n_chunk + 2
    for j in range(span_lo, max(span_lo + 1, span_hi)):
        avail = len(mix_words) - j
        if avail <= 0:
            break
        for c_len in range(min_len, min(avail, max_len) + 1):
            cand = mix_words[j: j + c_len]
            cand_soft = mix_soft[j: j + c_len]
            r_val = max(
                difflib.SequenceMatcher(None, chunk, cand).ratio(),
                difflib.SequenceMatcher(None, chunk_soft, cand_soft).ratio(),
            )
            if use_char:
                r_char = difflib.SequenceMatcher(None, raw_chars, "".join(cand_soft)).ratio()
                if r_char > r_val:
                    r_val = r_char
            if r_val > best_r:
                best_r = r_val
    return best_r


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
    raw_soft = _soften_pause_endings(raw_words)
    mix_soft = _soften_pause_endings(mix_words)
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
        max(
            difflib.SequenceMatcher(None, raw_words, mix_words).ratio(),
            difflib.SequenceMatcher(None, raw_soft, mix_soft).ratio(),
            difflib.SequenceMatcher(None, "".join(raw_soft), "".join(mix_soft)).ratio(),
        ),
        4,
    )
    win = max(2, int(window_words))
    masked_windows: List[Dict[str, Any]] = []
    step = max(1, win - 1)
    for idx in range(0, len(raw_words), step):
        chunk = raw_words[idx: idx + win]
        chunk_soft = raw_soft[idx: idx + win]
        if len(chunk) < 2 and idx > 0:
            continue
        best_r = _best_window_match_ratio(
            chunk,
            chunk_soft,
            mix_words,
            mix_soft,
            max(0, idx - win),
            min(len(mix_words), idx + win * 2),
        )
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


def build_frame_exact_overlay_mux_spec(
    fps: int = 30,
    *,
    spine_input: str = "spine_rec709.mp4",
    overlay_input: str = "overlay_rgba.mov",
    audio_input: str = "master_48k.wav",
    output_mp4: str = "final_master.mp4",
    prefer_nvenc: bool = True,
) -> Dict[str, Any]:
    """Return frame-locked setpts=N overlay filter_complex and explicit BT.709 mux args.

    Normalizes both the H.264 B-frame spine and intra-only RGBA overlay to exact
    zero-based decoded frame index PTS (`settb=1/{fps},setpts=N`) prior to `overlay`,
    eliminating +1-frame edit-list PTS offsets across graphic cut seams.
    """
    eff_fps = max(12, int(fps))
    fc = (
        f"[0:v]settb=1/{eff_fps},setpts=N[sp];"
        f"[1:v]settb=1/{eff_fps},setpts=N[ov];"
        "[sp][ov]overlay=0:0:shortest=1:format=auto,"
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
        "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709[vout]"
    )
    video_enc = (
        ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "19", "-b:v", "0"]
        if prefer_nvenc
        else ["-c:v", "libx264", "-preset", "medium", "-crf", "17"]
    )
    fallback_enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "17"]
    common_tail = [
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(output_mp4),
    ]
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(spine_input), "-i", str(overlay_input), "-i", str(audio_input),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a:0",
        *video_enc,
        *common_tail,
    ]
    return {
        "engine_version": ENGINE_VERSION,
        "fps": eff_fps,
        "pts_lock_mode": f"settb=1/{eff_fps},setpts=N",
        "eliminates_bframe_rgba_pts_offset": True,
        "filter_complex": fc,
        "ffmpeg_cmd": cmd,
        "software_fallback_video_args": fallback_enc,
    }


def plan_zero_loop_broll_segment(
    src_duration_s: float,
    trim_start_s: float,
    target_frames: int,
    *,
    fps: int = 30,
    safety_pad_s: float = 0.08,
    is_opaque_covered_backdrop: bool = False,
) -> Dict[str, Any]:
    """Plan a B-roll spine segment without mid-shot `-stream_loop -1` jump-back flashes.

    For visible B-roll (`is_opaque_covered_backdrop=False`), never uses `-stream_loop -1`:
    clamps `trim_start_s` back when source length suffices, or applies smooth `setpts`
    slow-motion when the source clip is shorter than the target frame duration.
    """
    eff_fps = max(12, int(fps))
    n_frames = max(1, int(target_frames))
    need_s = n_frames / float(eff_fps)
    src_dur = max(0.2, float(src_duration_s))
    req_trim = max(0.0, float(trim_start_s))
    pad = max(0.0, float(safety_pad_s))
    avail_s = src_dur - req_trim

    if is_opaque_covered_backdrop:
        return {
            "engine_version": ENGINE_VERSION,
            "strategy": "opaque_covered_backdrop_loop_allowed",
            "allow_stream_loop": True,
            "adjusted_trim_start_s": round(req_trim, 4),
            "slow_pts_factor": 1.0,
            "ffmpeg_pts_prefix": "",
            "needed_s": round(need_s, 4),
            "effective_avail_s": round(max(avail_s, need_s), 4),
            "loop_jump_risk": False,
        }

    if avail_s >= need_s + pad:
        return {
            "engine_version": ENGINE_VERSION,
            "strategy": "direct_trim_clean",
            "allow_stream_loop": False,
            "adjusted_trim_start_s": round(req_trim, 4),
            "slow_pts_factor": 1.0,
            "ffmpeg_pts_prefix": "",
            "needed_s": round(need_s, 4),
            "effective_avail_s": round(avail_s, 4),
            "loop_jump_risk": False,
        }

    if src_dur >= need_s + pad:
        clamped_trim = max(0.0, round(src_dur - need_s - pad - 0.04, 4))
        return {
            "engine_version": ENGINE_VERSION,
            "strategy": "trim_start_clamped_zero_loop",
            "allow_stream_loop": False,
            "adjusted_trim_start_s": clamped_trim,
            "slow_pts_factor": 1.0,
            "ffmpeg_pts_prefix": "",
            "needed_s": round(need_s, 4),
            "effective_avail_s": round(src_dur - clamped_trim, 4),
            "loop_jump_risk": False,
        }

    slow_pts = round((need_s + pad + 0.07) / src_dur, 4)
    return {
        "engine_version": ENGINE_VERSION,
        "strategy": "smooth_setpts_slowmo_zero_loop",
        "allow_stream_loop": False,
        "adjusted_trim_start_s": 0.0,
        "slow_pts_factor": slow_pts,
        "ffmpeg_pts_prefix": f"setpts={slow_pts:.4f}*PTS,",
        "needed_s": round(need_s, 4),
        "effective_avail_s": round(src_dur * slow_pts, 4),
        "loop_jump_risk": False,
    }


def audit_integer_window_boundaries_and_cutout_haze(
    edl_segments: Sequence[Dict[str, Any]],
    graphic_windows: Sequence[Dict[str, Any]],
    *,
    fps: int = 30,
) -> Dict[str, Any]:
    """Audit full-screen graphic windows for ±1-frame float-rounding leaks and destination-out haze."""
    eff_fps = max(12, int(fps))
    cut_frames: List[int] = [0]
    for seg in edl_segments:
        for fk in ("start_frame", "end_frame"):
            if fk in seg and seg[fk] is not None:
                cut_frames.append(int(seg[fk]))
        for sk in ("tl_start_s", "tl_end_s"):
            if sk in seg and seg[sk] is not None and "start_frame" not in seg:
                cut_frames.append(int(round(float(seg[sk]) * eff_fps)))
    unique_cuts = sorted(set(cut_frames))

    findings: List[Dict[str, Any]] = []
    for win in graphic_windows:
        wid = str(win.get("window_id") or win.get("name") or "unnamed_window")
        if bool(win.get("destination_out_with_canvas_alpha_zoom", False)):
            findings.append(
                {
                    "window_id": wid,
                    "code": "CUTOUT_ALPHA_ZOOM_GRAY_HAZE_FORBIDDEN",
                    "detail": (
                        "Never apply globalAlpha < 1.0 + full-canvas zoom directly on a "
                        "destination-out cutout canvas; cut cleanly on integer EDL frames or composite offscreen."
                    ),
                }
            )

        for key_f, key_s in (("start_frame", "start_s"), ("end_frame", "end_s")):
            if key_f in win and win[key_f] is not None:
                w_frame = int(win[key_f])
                nearest = min(unique_cuts, key=lambda cf, target=w_frame: abs(cf - target))
                if nearest != w_frame:
                    findings.append(
                        {
                            "window_id": wid,
                            "code": "WINDOW_BOUNDARY_OFF_EDL_CUT_FRAME",
                            "boundary": key_f,
                            "window_frame": w_frame,
                            "nearest_edl_cut_frame": nearest,
                            "delta_frames": w_frame - nearest,
                        }
                    )
            elif key_s in win and win[key_s] is not None:
                val_s = float(win[key_s])
                nearest = min(unique_cuts, key=lambda cf, target=val_s: abs((cf / float(eff_fps)) - target))
                exact_s = nearest / float(eff_fps)
                # Float check: would t = f/fps miss the exact integer cut frame?
                leaks_cut = (
                    (key_s == "start_s" and exact_s < val_s - 1e-6)
                    or (key_s == "end_s" and exact_s > val_s + 1e-6)
                    or (key_s == "end_s" and (nearest / float(eff_fps)) < val_s - 1e-6)
                )
                if leaks_cut or abs(exact_s - val_s) > 0.002:
                    findings.append(
                        {
                            "window_id": wid,
                            "code": "FLOAT_ROUNDING_ONE_FRAME_LEAK",
                            "boundary": key_s,
                            "window_s": val_s,
                            "exact_edl_cut_frame": nearest,
                            "exact_edl_cut_s": round(exact_s, 4),
                            "detail": (
                                "Dispatch graphic windows by exact integer frame index "
                                "(f >= start_frame && f < end_frame), never rounded float seconds."
                            ),
                        }
                    )

    return {
        "engine_version": ENGINE_VERSION,
        "passed": len(findings) == 0,
        "fps": eff_fps,
        "windows_checked": len(graphic_windows),
        "finding_count": len(findings),
        "findings": findings,
    }


def build_safe_whisper_f32le_decode_spec(
    media_path: str = "audio.wav",
    *,
    model_size: str = "small",
    cpu_threads: int = 4,
) -> Dict[str, Any]:
    """Return deadlock-free FFmpeg 16kHz f32le -> faster-whisper CPU int8 decode specification.

    Prevents PyAV `metadata_errors` TypeErrors on path-based decode and avoids
    multi-instance CTranslate2 CUDA deadlocks on Windows workstations during QA.
    """
    eff_threads = max(1, int(cpu_threads))
    return {
        "engine_version": ENGINE_VERSION,
        "ffmpeg_decode_cmd": [
            "ffmpeg", "-v", "error", "-i", str(media_path),
            "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1",
        ],
        "numpy_dtype": "float32",
        "sample_rate_hz": 16000,
        "channels": 1,
        "whisper_model_kwargs": {
            "model_size_or_path": str(model_size),
            "device": "cpu",
            "compute_type": "int8",
            "cpu_threads": eff_threads,
        },
        "avoid_direct_path_pyav_decode": True,
        "avoid_windows_ctranslate2_cuda_deadlock": True,
    }
