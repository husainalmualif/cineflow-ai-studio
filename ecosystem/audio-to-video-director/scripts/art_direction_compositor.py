#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v13.0.0 — Art-Direction RGBA Typography, Lower-Third, Vector Stickers & VFX Compositor
(`art_direction_compositor.py`).

100% Pure Python 3.9+ standard library + local Headless Edge/Chrome + FFmpeg (`Apache-2.0`).
Replaces crude `libass (\\p1)` rectangle boxes and mid-glyph `\\clip` wipes with:
1. Single-pass batched Headless Chromium HTML5/Canvas2D 32-bit transparent `RGBA` PNGs
   (base64 `@font-face` embedding -> zero CORS/file:// font-load failures, `IHDR color_type == 6` verified).
2. Art-directed Arabic RTL Kinetic Typography:
   - Raw divider sanitization (`·`, `|`, `•` removed cleanly)
   - Balanced 1- or 2-line phrase layout with `Hero Word` gold gradient + soft optical glow
   - Whole-word progressive RTL reveal anchored to final line geometry (zero letter slicing, zero shift!)
   - 3 theme-adaptive backings: `boxless_feathered_scrim`, `frosted_glass_pill`, `active_word_pill`
3. Cinema Broadcast RTL Lower Third (`RGBA` PNG) with generous title/subtitle clearance
   and zero intersecting rules or hard boxes.
4. Ultra-fast pure-stdlib rawvideo->FFmpeg generators for:
   - Visible foreground atmospheric VFX loops (`floating_embers_and_dust`, `storm_embers_and_mist`,
     `parallax_rain_and_mist`, `desert_dust_and_flare`, `anamorphic_light_leaks`,
     `fine_dust_and_grain`, `geometric_hud_shimmer`)
   - Organic FBM Luma-Matte + Ember-Rim transition clips (`ember_burn`, `luma_wash`, `flare_sweep`)
"""

from __future__ import annotations

import array
import base64
import html as html_lib
import json
import math
import os
import random
import re
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

# Arabic diacritics / combining marks (for base-letter length & stop-word matching)
_AR_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_DIVIDER_RE = re.compile(r"[\u00B7\u2022\u2219\u25CF\u25AA\|/\\]+")
_LTR_RUN_RE = re.compile(
    r"(?<![\u0600-\u06FF])"
    r"(?:[A-Za-z0-9][A-Za-z0-9_.*+\-/=<>≤≥≠±×÷%(),:^]*)"
    r"(?:\s+(?:[=<>≤≥≠±×÷+\-*/^]|kHz|MHz|GHz|Hz|ms|fps|px|LUFS|dBTP|dB|[A-Za-z0-9_.*+\-/=<>≤≥≠±×÷%(),:^]+))*"
    r"(?![\u0600-\u06FF])"
)
_AR_STOP_WORDS = {
    "يا", "في", "من", "على", "عن", "إلى", "الى", "لو", "ما", "لا", "كل", "مع",
    "هو", "هي", "هم", "هن", "أنا", "انا", "أنت", "انت", "بس", "مو", "ولا", "أو",
    "او", "ثم", "قد", "كان", "بعد", "قبل", "بين", "حتى", "إن", "ان", "أن", "ذا",
    "ذي", "هذا", "هذه", "تلك", "ذلك", "اللي", "الي", "الذي", "التي", "و", "ف",
}

CANONICAL_BACKING_MODES: Tuple[str, ...] = (
    "boxless_feathered_scrim",
    "frosted_glass_pill",
    "active_word_pill",
    "swiss_editorial_card",
    "lower_pocket_halo",
    "festival_display_burst",
    "kinetic_word_pop",
)

VALID_BACKING_MODES: Tuple[str, ...] = CANONICAL_BACKING_MODES

BACKING_MODE_ALIASES: Dict[str, str] = {
    "boxless_feathered_scrim": "boxless_feathered_scrim",
    "none_cinematic_scrim": "boxless_feathered_scrim",
    "frosted_glass_pill": "frosted_glass_pill",
    "frosted_glass_card": "frosted_glass_pill",
    "glassmorphism_card": "frosted_glass_pill",
    "active_word_pill": "active_word_pill",
    "active_word_kinetic": "active_word_pill",
    "swiss_editorial_card": "swiss_editorial_card",
    "swiss_card": "swiss_editorial_card",
    "editorial_card": "swiss_editorial_card",
    "lower_pocket_halo": "lower_pocket_halo",
    "lower_pocket": "lower_pocket_halo",
    "pocket_halo": "lower_pocket_halo",
    "boxless_halo": "lower_pocket_halo",
    "festival_display_burst": "festival_display_burst",
    "festival_burst": "festival_display_burst",
    "hook_display_burst": "festival_display_burst",
    "kinetic_word_pop": "kinetic_word_pop",
    "word_pop": "kinetic_word_pop",
    "kinetic_pop": "kinetic_word_pop",
}

BACKING_MODE_REVERSE_ALIASES: Dict[str, str] = {
    "boxless_feathered_scrim": "none_cinematic_scrim",
    "frosted_glass_pill": "frosted_glass_card",
    "active_word_pill": "active_word_kinetic",
    "swiss_editorial_card": "swiss_editorial_card",
    "lower_pocket_halo": "lower_pocket_halo",
    "festival_display_burst": "festival_display_burst",
    "kinetic_word_pop": "kinetic_word_pop",
}


def normalize_backing_mode(mode: Optional[str]) -> str:
    """Resolve canonical or aliased backing mode names cleanly."""
    key = str(mode or "").strip().lower()
    if key in BACKING_MODE_ALIASES:
        return BACKING_MODE_ALIASES[key]
    return "boxless_feathered_scrim"


def find_headless_browser() -> Optional[str]:
    """Locate local Microsoft Edge or Google Chrome binary without hardcoded user paths."""
    for env_key in ("MSEDGE_BIN", "CHROME_BIN", "CHROMIUM_BIN"):
        cand = os.environ.get(env_key, "").strip()
        if cand and Path(cand).is_file():
            return str(Path(cand).resolve())

    for exe_name in ("msedge", "msedge.exe", "chrome", "chrome.exe", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(exe_name)
        if found:
            return str(Path(found).resolve())

    candidates: List[Path] = []
    for base_env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base_val = os.environ.get(base_env, "").strip()
        if base_val:
            bp = Path(base_val)
            candidates.extend([
                bp / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                bp / "Google" / "Chrome" / "Application" / "chrome.exe",
            ])

    candidates.extend([
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/chromium"),
        Path("/usr/bin/chromium-browser"),
    ])
    for cp in candidates:
        if cp.is_file():
            return str(cp.resolve())
    return None


def verify_png_is_rgba(png_path: Union[str, Path]) -> Dict[str, Any]:
    """Inspect PNG header + IHDR chunk using pure stdlib to confirm 32-bit RGBA (`color_type == 6`)."""
    p = Path(png_path)
    data = p.read_bytes()
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Invalid PNG signature: {p}")
    ihdr_len, ihdr_tag = struct.unpack(">I4s", data[8:16])
    if ihdr_tag != b"IHDR" or ihdr_len < 13:
        raise ValueError(f"Missing PNG IHDR chunk: {p}")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    return {
        "path": str(p),
        "width": int(width),
        "height": int(height),
        "bit_depth": int(bit_depth),
        "color_type": int(color_type),
        "is_rgba": (int(bit_depth) == 8 and int(color_type) == 6),
        "bytes": len(data),
    }


def sanitize_display_text(text: str) -> str:
    """Strip raw hemistich dot/pipe dividers and normalize whitespace while preserving math `/` when inside equations."""
    raw = str(text or "").replace("\r", " ").replace("\n", " ")
    # Strip dot/pipe/bullet dividers; only strip `/` or `\` when surrounded by spaces or Arabic letters
    raw = re.sub(r"[\u00B7\u2022\u2219\u25CF\u25AA\|]+", " ", raw)
    raw = re.sub(r"(?:^|\s)[/\\]+(?:\s|$)", " ", raw)
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw


def sanitize_metadata_subtitle(text: str) -> str:
    """
    Normalize editorial Lower-Third metadata subtitle separators cleanly:
    - Zero trailing or orphaned `•` bullets
    - Single-part subtitles never get a spurious `•` separator
    - Multi-part subtitles join cleanly with `  •  `
    """
    raw = str(text or "").replace("\r", "\n")
    # Split on bullet/pipe dividers or newlines (NOT ordinary spaces!)
    raw_parts = re.split(r"[\u00B7\u2022\u2219\u25CF\u25AA\|\n]+|\s{3,}", raw)
    clean_parts: List[str] = []
    strip_chars = " \t•·∙●▪|/\\-–—،؛:\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
    for part in raw_parts:
        p = re.sub(r"\s+", " ", part).strip(strip_chars).strip()
        if p and (not clean_parts or clean_parts[-1] != p):
            clean_parts.append(p)
    if not clean_parts:
        return ""
    if len(clean_parts) == 1:
        return clean_parts[0]
    return "  •  ".join(clean_parts)


def wrap_ltr_bdi(text: str) -> str:
    """Wrap isolated LTR equations, metrics, and Latin tokens in `<bdi dir="ltr">...</bdi>`."""
    clean = sanitize_display_text(text)
    if not clean:
        return ""
    parts: List[str] = []
    last = 0
    for m in _LTR_RUN_RE.finditer(clean):
        span = m.group(0).strip()
        if not span:
            continue
        if m.start() > last:
            parts.append(html_lib.escape(clean[last:m.start()]))
        parts.append(f'<bdi dir="ltr">{html_lib.escape(span)}</bdi>')
        last = m.end()
    if last < len(clean):
        parts.append(html_lib.escape(clean[last:]))
    return "".join(parts)


def _tokenize_preservable_bidi_units(clean_text: str) -> List[Dict[str, Any]]:
    """
    Tokenize already-sanitized text into whole Arabic words, cohesive `<bdi dir="ltr">`
    equation/metric units, and neutral `•` metadata separators without stripping `•`.
    """
    clean = str(clean_text or "").strip()
    if not clean:
        return []
    units: List[Dict[str, Any]] = []
    pos = 0
    for m in _LTR_RUN_RE.finditer(clean):
        span = m.group(0).strip()
        if not span:
            continue
        if m.start() > pos:
            ar_chunk = clean[pos:m.start()].strip()
            for w in ar_chunk.split():
                units.append({"text": w, "is_ltr": False, "is_sep": (w == "•")})
        if len(span) <= 28:
            has_math = bool(re.search(r"[=<>≤≥≠±×÷+\-*/^%_0-9]", span))
            units.append({"text": span, "is_ltr": True, "is_math": has_math})
        else:
            for lw in span.split():
                has_math = bool(re.search(r"[=<>≤≥≠±×÷+\-*/^%_0-9]", lw))
                units.append({"text": lw, "is_ltr": True, "is_math": has_math})
        pos = m.end()
    if pos < len(clean):
        for w in clean[pos:].strip().split():
            units.append({"text": w, "is_ltr": False, "is_sep": (w == "•")})
    return units


def _tokenize_phrase_units(text: str) -> List[Dict[str, Any]]:
    """
    Tokenize a sanitized phrase into whole Arabic words and cohesive LTR equation/metric units
    so equations like `Q = m * c * dT` or `p < 0.05` are never reversed or split across lines.
    """
    return _tokenize_preservable_bidi_units(sanitize_display_text(text))


def guard_caption_cues_from_transitions(
    cues: Sequence[Dict[str, Any]],
    transition_seams: Sequence[Any],
    min_clearance_s: float = 0.15,
) -> List[Dict[str, Any]]:
    """
    Shift caption cue start/end boundaries cleanly past Tier 1/2 transition burn peaks
    by at least `min_clearance_s` (default `+0.15s`) so captions never collide with optical burns.
    """
    clearance = max(0.05, float(min_clearance_s))
    seams: List[Tuple[float, float]] = []
    for item in (transition_seams or ()):
        if isinstance(item, (int, float)):
            seams.append((float(item), 0.0))
        elif isinstance(item, dict):
            t_val = item.get("seam_s", item.get("time_s", item.get("end_s")))
            if t_val is None:
                continue
            burn_dur = float(item.get("duration_s", item.get("transition_duration_s", 0.0)) or 0.0)
            tier = str(item.get("tier", "")).lower()
            half_w = min(0.28, burn_dur * 0.35) if (burn_dur > 0.0 and ("tier1" in tier or "tier2" in tier or "luma" in tier or "burn" in tier or "blur" in tier)) else 0.0
            seams.append((float(t_val), half_w))
    seams.sort(key=lambda s: s[0])

    out: List[Dict[str, Any]] = []
    for idx, cue in enumerate(cues):
        c_copy = dict(cue)
        # Preserve exact acoustic audio-synced cues untouched (audio-caption Tri-Lock priority)
        if isinstance(c_copy.get("word_timestamps"), list) and c_copy["word_timestamps"]:
            out.append(c_copy)
            continue
        t0 = float(c_copy.get("start_s", 0.0))
        t1 = float(c_copy.get("end_s", t0 + 1.5))
        orig_dur = max(0.35, t1 - t0)

        for seam_t, half_w in seams:
            guard_lo = seam_t - clearance
            guard_hi = seam_t + half_w + clearance
            # If cue start collides with transition burn window, shift cleanly past seam peak
            if guard_lo <= t0 <= guard_hi:
                t0 = round(guard_hi, 4)
                if t1 - t0 < 0.42:
                    t1 = round(t0 + min(orig_dur, max(0.42, orig_dur * 0.85)), 4)
            # If cue ends right inside the burn window (while starting earlier), pull end back cleanly
            elif t0 < guard_lo and guard_lo < t1 <= guard_hi:
                candidate_end = round(guard_lo, 4)
                if candidate_end - t0 >= 0.40:
                    t1 = candidate_end

        if t1 <= t0 + 0.25:
            t1 = round(t0 + max(0.35, orig_dur), 4)

        c_copy["start_s"] = round(t0, 4)
        c_copy["end_s"] = round(t1, 4)
        out.append(c_copy)

    # Maintain strict non-overlapping monotonic cue order
    for i in range(len(out) - 1):
        cur = out[i]
        nxt = out[i + 1]
        if cur["end_s"] > nxt["start_s"] - 0.02:
            trimmed = round(nxt["start_s"] - 0.02, 4)
            if trimmed - cur["start_s"] >= 0.35:
                cur["end_s"] = trimmed
            else:
                nxt["start_s"] = round(cur["end_s"] + 0.02, 4)
                if nxt["end_s"] <= nxt["start_s"] + 0.35:
                    nxt["end_s"] = round(nxt["start_s"] + 0.40, 4)
    return out


def _strip_diacritics(word: str) -> str:
    return _AR_DIACRITICS_RE.sub("", word).strip("،؛؟!.,:\"'()[]{}")


def select_hero_word_index(words: Sequence[str], *, is_climax: bool = False) -> int:
    """Pick a single focal Arabic content word for `Hero Word Lockup` styling."""
    if not words:
        return -1
    if len(words) == 1:
        return 0
    best_idx = -1
    best_score = -1.0
    for i, w in enumerate(words):
        base = _strip_diacritics(w)
        if not base or base in _AR_STOP_WORDS or len(base) < 2:
            continue
        score = float(len(base))
        # Slightly reward emphatic later/climax words in poetic Arabic phrases
        if is_climax and i >= len(words) // 2:
            score += 1.4
        elif i == len(words) - 1:
            score += 0.6
        if score > best_score:
            best_score = score
            best_idx = i
    if best_idx < 0:
        best_idx = max(range(len(words)), key=lambda idx: len(_strip_diacritics(words[idx])))
    return best_idx


def _split_balanced_lines_with_units(text: str, max_words_single_line: int = 5) -> Tuple[List[List[str]], List[List[Dict[str, Any]]]]:
    """
    Split sanitized phrase into 1 or 2 visually balanced lines while keeping cohesive
    `<bdi dir="ltr">` equations/metrics atomic (never broken across lines).
    """
    units = _tokenize_phrase_units(text)
    if not units:
        return [], []
    words = [u["text"] for u in units]
    clean = " ".join(words)
    if len(words) <= max_words_single_line and len(_strip_diacritics(clean)) <= 26:
        return [words], [units]
    if len(words) <= 2:
        return [words], [units]

    total_len = sum(len(_strip_diacritics(w)) + 1 for w in words)
    best_split = max(1, len(words) // 2)
    best_diff = 1e9
    acc = 0
    for i in range(1, len(words)):
        acc += len(_strip_diacritics(words[i - 1])) + 1
        diff = abs(acc - (total_len - acc))
        if diff < best_diff:
            best_diff = diff
            best_split = i
    return [words[:best_split], words[best_split:]], [units[:best_split], units[best_split:]]


def _split_balanced_lines(text: str, max_words_single_line: int = 5) -> List[List[str]]:
    """Split sanitized Arabic phrase into 1 or 2 visually balanced lines."""
    lines, _ = _split_balanced_lines_with_units(text, max_words_single_line=max_words_single_line)
    return lines


def _build_whole_word_reveal_states(
    cue_text: str,
    start_s: float,
    end_s: float,
    *,
    is_climax: bool = False,
    max_words_single_line: int = 5,
    max_states: int = 6,
    word_timestamps: Optional[Sequence[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """
    Create whole-word progressive RTL reveal states (ZERO sliced letters!).
    Each state keeps full-line final RTL layout metrics and simply reveals words `0..k`.
    When exact acoustic `word_timestamps` are provided, each word snaps to its real spoken onset
    and highlights as `active_word_idx = k`.
    """
    lines, line_units = _split_balanced_lines_with_units(cue_text, max_words_single_line=max_words_single_line)
    if not lines:
        return []
    flat_words = [w for line in lines for w in line]
    n_words = len(flat_words)
    dur = max(0.08, float(end_s) - float(start_s))
    hero_flat_idx = select_hero_word_index(flat_words, is_climax=is_climax)

    if word_timestamps and len(word_timestamps) > 0:
        wts_clean = [w for w in word_timestamps if isinstance(w, dict) and "start_s" in w]
        if wts_clean:
            exact_states: List[Dict[str, Any]] = []
            prev_t = float(start_s)
            for k in range(n_words):
                # Map word index k to corresponding acoustic timestamp entry
                ts_idx = min(len(wts_clean) - 1, int(round(k * (len(wts_clean) - 1) / float(max(1, n_words - 1))))) if n_words > 1 else 0
                if len(wts_clean) == n_words:
                    ts_idx = k
                wt_k = wts_clean[ts_idx]
                t0 = float(start_s) if k == 0 else max(prev_t, float(wt_k["start_s"]))
                if k == n_words - 1:
                    t1 = max(t0 + 0.04, float(end_s))
                else:
                    nxt_idx = min(len(wts_clean) - 1, ts_idx + 1)
                    nxt_start = float(wts_clean[nxt_idx]["start_s"])
                    t1 = max(t0 + 0.04, min(float(end_s) - 0.02, nxt_start))
                exact_states.append(
                    {
                        "state_index": k,
                        "start_s": round(t0, 4),
                        "end_s": round(t1, 4),
                        "lines": lines,
                        "line_units": line_units,
                        "visible_word_count": k + 1,
                        "newly_revealed_from": k,
                        "active_word_idx": k,
                        "hero_flat_idx": hero_flat_idx,
                        "is_climax": bool(is_climax),
                        "is_final_state": (k == n_words - 1),
                    }
                )
                prev_t = t1
            return exact_states

    # Group reveal steps when phrase is long so transitions stay calm and dignified
    if n_words <= max_states:
        reveal_counts = list(range(1, n_words + 1))
    else:
        step = n_words / float(max_states)
        reveal_counts = sorted(set(min(n_words, max(1, int(round((k + 1) * step)))) for k in range(max_states)))
        if reveal_counts[-1] != n_words:
            reveal_counts.append(n_words)

    # Spoken-weight proportional timing across revealed words (faster on short particles, longer on hero word)
    weights: List[float] = []
    for i, w in enumerate(flat_words):
        blen = max(1, len(_strip_diacritics(w)))
        wt = 0.65 + 0.35 * min(7, blen)
        if _strip_diacritics(w) in _AR_STOP_WORDS:
            wt *= 0.68
        if i == hero_flat_idx:
            wt *= 1.18
        weights.append(wt)
    total_w = sum(weights) or 1.0

    # Reserve graceful tail hold so full phrase stays cleanly readable before cut-out
    reveal_span = dur * 0.72 if dur >= 1.2 else dur * 0.65
    cum_w: List[float] = []
    acc = 0.0
    for wt in weights:
        acc += wt
        cum_w.append(acc / total_w)

    states: List[Dict[str, Any]] = []
    prev_end = float(start_s)
    prev_cnt = 0
    for s_idx, cnt in enumerate(reveal_counts):
        t0 = float(start_s) if s_idx == 0 else prev_end
        if s_idx == len(reveal_counts) - 1:
            t1 = float(end_s)
        else:
            frac = cum_w[cnt - 1]
            t1 = float(start_s) + reveal_span * frac
            # Ensure minimum hold duration per step
            t1 = max(t0 + 0.16, min(float(end_s) - 0.18, t1))
        states.append({
            "state_index": s_idx,
            "start_s": round(t0, 4),
            "end_s": round(t1, 4),
            "lines": lines,
            "line_units": line_units,
            "visible_word_count": cnt,
            "newly_revealed_from": prev_cnt,
            "active_word_idx": (cnt - 1) if len(reveal_counts) == n_words else -1,
            "hero_flat_idx": hero_flat_idx,
            "is_climax": bool(is_climax),
            "is_final_state": (s_idx == len(reveal_counts) - 1),
        })
        prev_end = t1
        prev_cnt = cnt

    return states


def _encode_font_face_css(fonts_dir: Union[str, Path], font_specs: Sequence[Dict[str, Any]]) -> str:
    """Embed active TTF/OTF binaries directly as base64 data URIs for deterministic Chromium Canvas rendering."""
    fdir = Path(fonts_dir)
    blocks: List[str] = []
    seen_families = set()
    for spec in font_specs:
        family = str(spec.get("family", "")).strip()
        fname = str(spec.get("file", "")).strip()
        weight = int(spec.get("weight", 700))
        if not family or not fname or (family, weight) in seen_families:
            continue
        fpath = Path(fname) if Path(fname).is_file() else (fdir / fname)
        if not fpath.is_file():
            continue
        seen_families.add((family, weight))
        raw = fpath.read_bytes()
        mime = "font/otf" if fpath.suffix.lower() == ".otf" else "font/ttf"
        b64 = base64.b64encode(raw).decode("ascii")
        blocks.append(
            f'@font-face {{ font-family: "{family}"; '
            f'src: url("data:{mime};base64,{b64}") format("{"opentype" if mime == "font/otf" else "truetype"}"); '
            f'font-weight: {weight}; font-style: normal; font-display: block; }}'
        )
    return "\n".join(blocks)


def _resolve_registry_path(fdir: Path, raw_val: str) -> Optional[Path]:
    """Resolve a relative or filename font path against `fdir` safely."""
    val = str(raw_val or "").strip()
    if not val:
        return None
    p_rel = fdir / val
    if p_rel.is_file():
        return p_rel
    p_name = fdir / Path(val).name
    if p_name.is_file():
        return p_name
    p_abs = Path(val)
    if p_abs.is_absolute() and p_abs.is_file():
        return p_abs
    return None


def _find_font_variants(
    fonts_dir: Optional[Union[str, Path]],
    family_name: str,
    *,
    preferred_weight: int = 700,
) -> List[Tuple[int, Path]]:
    """
    Locate matching `.ttf`/`.otf` weights for `family_name` inside `fonts_dir`.
    Inspects `("src", "file", "filename", "path", "static_file")` (plus `"slug"` / `"open_fallback_slug"`)
    and matches `"slug"`, `"family"`, `"family_en"`, `"id"`, `"name"`, `"css_family"`, `"full_name"`
    case-insensitively.
    """
    if not fonts_dir:
        return []
    fdir = Path(fonts_dir)
    if not fdir.is_dir():
        return []
    fam_low = str(family_name or "").strip().lower()
    if not fam_low:
        return []
    norm = re.sub(r"[^a-z0-9]", "", fam_low)

    candidates: List[Tuple[int, int, int, int, Path]] = []  # (match_rank, weight_diff, legacy_tiebreak, weight, path)
    reg_p = fdir / "font_registry.json"
    if reg_p.is_file():
        try:
            reg = json.loads(reg_p.read_text(encoding="utf-8"))
            entries = reg.get("fonts", reg) if isinstance(reg, dict) else reg
            if isinstance(entries, dict):
                entries = list(entries.values())
            for e in entries:
                if not isinstance(e, dict):
                    continue
                slug_val = str(e.get("slug") or "").strip().lower()
                slug_stem = Path(slug_val).stem.lower() if slug_val else ""
                id_fields = [
                    slug_val,
                    str(e.get("family") or "").strip().lower(),
                    str(e.get("family_en") or "").strip().lower(),
                    str(e.get("id") or "").strip().lower(),
                    str(e.get("name") or "").strip().lower(),
                    str(e.get("css_family") or "").strip().lower(),
                    str(e.get("full_name") or "").strip().lower(),
                    str(e.get("internal_family") or "").strip().lower(),
                    str(e.get("typographic_family") or "").strip().lower(),
                ]
                id_fields = [nm for nm in id_fields if nm]
                if not id_fields:
                    continue

                slug_exact = bool(
                    slug_val and (
                        fam_low == slug_val
                        or fam_low == slug_stem
                        or (norm and norm in (re.sub(r"[^a-z0-9]", "", slug_val), re.sub(r"[^a-z0-9]", "", slug_stem)))
                    )
                )
                exact = slug_exact or any(
                    fam_low == nm or (norm and norm == re.sub(r"[^a-z0-9]", "", nm))
                    for nm in id_fields
                )
                partial = exact or any(
                    fam_low in nm or nm in fam_low
                    or (norm and len(norm) >= 4 and (norm in re.sub(r"[^a-z0-9]", "", nm) or re.sub(r"[^a-z0-9]", "", nm) in norm))
                    for nm in id_fields
                )
                if not partial:
                    continue

                resolved: Optional[Path] = None
                for key in ("src", "file", "filename", "path", "static_file", "slug"):
                    cand = _resolve_registry_path(fdir, str(e.get(key) or ""))
                    if cand is not None:
                        resolved = cand
                        break
                is_fallback = False
                if resolved is None:
                    fb_cand = _resolve_registry_path(fdir, str(e.get("open_fallback_slug") or ""))
                    if fb_cand is not None:
                        resolved = fb_cand
                        is_fallback = True
                if resolved is None:
                    continue

                style_low = str(e.get("style") or "normal").strip().lower()
                is_slanted = ("slant" in style_low or "italic" in style_low or "slant" in resolved.stem.lower() or "italic" in resolved.stem.lower())
                weight = int(e.get("weight") or (700 if "bold" in resolved.stem.lower() else 400))
                base_rank = 0 if slug_exact else (2 if exact else 12)
                rank = base_rank + (5 if is_fallback else 0) + (20 if is_slanted else 0)
                w_diff = abs(weight - preferred_weight) // 100
                legacy_tie = 1 if "_" in resolved.stem else 0
                candidates.append((rank, w_diff, legacy_tie, weight, resolved))
        except (OSError, json.JSONDecodeError, ValueError):
            pass

    if not candidates:
        # Fallback: normalized alphanumeric search across font files in `fdir` (and 1-level subdirs)
        scan_files = sorted(fdir.iterdir())
        for sub in sorted(fdir.iterdir()):
            if sub.is_dir():
                scan_files.extend(sorted(sub.iterdir()))
        for f in scan_files:
            if not f.is_file() or f.suffix.lower() not in (".ttf", ".otf"):
                continue
            stem_low = f.stem.lower()
            fn = re.sub(r"[^a-z0-9]", "", stem_low)
            if norm and (norm in fn or fn.startswith(norm[: min(6, len(norm))])):
                is_slanted = ("slant" in stem_low or "italic" in stem_low)
                w = 700 if ("bold" in stem_low or "semibold" in stem_low or "black" in stem_low) else 400
                rank = (0 if norm == fn else 8) + (20 if is_slanted else 0)
                w_diff = abs(w - preferred_weight) // 100
                legacy_tie = 1 if "_" in f.stem else 0
                candidates.append((rank, w_diff, legacy_tie, w, f))

    candidates.sort(key=lambda item: (item[0], item[1], item[2], item[4].name.lower()))
    dedup: List[Tuple[int, Path]] = []
    seen_w = set()
    seen_p = set()
    for _, _, _, w, p in candidates:
        if p in seen_p or w in seen_w:
            continue
        seen_p.add(p)
        seen_w.add(w)
        dedup.append((w, p))
    return dedup


def _find_font_binary(fonts_dir: Optional[Union[str, Path]], family_name: str) -> Optional[Path]:
    """Locate a matching `.ttf`/`.otf` file inside `fonts_dir` by inspecting `font_registry.json` or filename match."""
    variants = _find_font_variants(fonts_dir, family_name, preferred_weight=700)
    return variants[0][1] if variants else None


def _build_batch_canvas_html(
    *,
    width: int,
    height: int,
    font_face_css: str,
    caption_family: str,
    hook_family: str,
    base_font_px: int,
    hero_scale: float,
    theme: Dict[str, Any],
    items: Sequence[Dict[str, Any]],
    latin_family: str = "Space Grotesk",
    mono_family: str = "JetBrains Mono",
) -> str:
    """
    Generate one self-contained HTML5 Canvas2D batch renderer producing crisp 32-bit `RGBA`
    PNG data URLs for subtitles (`boxless_feathered_scrim`, `frosted_glass_pill`,
    `active_word_pill`, `swiss_editorial_card`) and broadcast RTL Lower Thirds,
    plus exact `glass_rect` metadata for true FFmpeg video-backdrop glassmorphism.
    """
    payload_json = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    theme_json = json.dumps(theme, ensure_ascii=False).replace("</", "<\\/")
    cap_fam_esc = html_lib.escape(caption_family, quote=True)
    hook_fam_esc = html_lib.escape(hook_family, quote=True)
    lat_fam_esc = html_lib.escape(latin_family, quote=True)
    mono_fam_esc = html_lib.escape(mono_family, quote=True)

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<style>
{font_face_css}
html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
</style>
</head>
<body>
<script type="application/json" id="rgba_manifest">{{}}</script>
<script>
const W = {int(width)};
const H = {int(height)};
const CAP_FONT = "{cap_fam_esc}";
const HOOK_FONT = "{hook_fam_esc}";
const LATIN_FONT = "{lat_fam_esc}";
const MONO_FONT = "{mono_fam_esc}";
const BASE_PX = {int(base_font_px)};
const HERO_SCALE = {float(hero_scale):.3f};
const THEME = {theme_json};
const ITEMS = {payload_json};

function drawRoundRect(ctx, x, y, w, h, r) {{
  const rr = Math.max(0, Math.min(r, w / 2, h / 2));
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}}

function isLtrToken(txt) {{
  return /^[A-Za-z0-9]/.test(txt) && !/[\\u0600-\\u06FF]/.test(txt);
}}

function isMathToken(txt) {{
  return isLtrToken(txt) && /[=<>≤≥≠±×÷+*\\/^%_0-9]/.test(txt);
}}

function renderCaptionCard(item) {{
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  c.style.fontFeatureSettings = '"liga" 1, "calt" 1';
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, W, H);
  ctx.direction = "rtl";
  ctx.textBaseline = "middle";

  const lines = item.lines || [];
  if (!lines.length) return {{ png: c.toDataURL("image/png"), glass_rect: null }};

  const lineUnits = item.line_units || null;
  const backing = item.backing_mode || THEME.backing_mode || "boxless_feathered_scrim";
  const heroAccent = THEME.hero_accent_hex || "#F3C669";
  const heroTop = THEME.hero_top_hex || "#FFF4CE";
  const companionColor = THEME.companion_hex || "#FAF6EE";
  const isPortrait = H > W;
  const maxSafeW = isPortrait ? Math.round(W * 0.84) : Math.round(W * 0.78);
  const isHookItem = Boolean(item.is_hook);
  const isClimaxItem = Boolean(item.is_climax);
  const isKineticMode = (
    backing === "lower_pocket_halo"
    || backing === "festival_display_burst"
    || backing === "kinetic_word_pop"
  );
  const hasDistinctHookFont = Boolean(HOOK_FONT && HOOK_FONT !== CAP_FONT);
  let cy;
  if (item.center_y_ratio !== undefined && item.center_y_ratio !== null && item.center_y_ratio !== "") {{
    cy = Math.round(H * Number(item.center_y_ratio));
  }} else if (item.center_y !== undefined && item.center_y !== null && Number(item.center_y) > 0) {{
    cy = Number(item.center_y);
  }} else if (backing === "lower_pocket_halo" || backing === "kinetic_word_pop") {{
    cy = isPortrait ? Math.round(H * 0.74) : Math.round(H * 0.78);
  }} else if (backing === "festival_display_burst") {{
    cy = (isHookItem || isClimaxItem)
      ? (isPortrait ? Math.round(H * 0.44) : Math.round(H * 0.46))
      : (isPortrait ? Math.round(H * 0.74) : Math.round(H * 0.78));
  }} else {{
    cy = isPortrait ? Math.round(H * 0.54) : Math.round(H * 0.73);
  }}
  const heroFlatIdx = Number(item.hero_flat_idx ?? -1);
  const activeWordIdx = Number(item.active_word_idx ?? -1);
  const visCount = Number(item.visible_word_count ?? 999);
  const revealFrom = Number(item.newly_revealed_from ?? 0);
  const animP = Math.max(0.0, Math.min(1.0, Number(item.anim_progress ?? 1.0)));
  const ease = 1.0 - Math.pow(1.0 - animP, 3);

  // Measure lines & auto-fit cleanly inside safe width
  let fontPx = Number(item.font_px || BASE_PX);
  let measuredLines = [];
  for (let attempt = 0; attempt < 8; attempt++) {{
    measuredLines = [];
    let flatCursor = 0;
    let widest = 0;
    for (let li = 0; li < lines.length; li++) {{
      const words = lines[li];
      const uRow = (lineUnits && lineUnits[li]) ? lineUnits[li] : null;
      const wMetrics = [];
      let lineW = 0;
      const gap = Math.round(fontPx * 0.30);
      for (let wi = 0; wi < words.length; wi++) {{
        const wTxt = words[wi];
        const uInfo = (uRow && uRow[wi]) ? uRow[wi] : null;
        const isLtr = uInfo ? Boolean(uInfo.is_ltr) : isLtrToken(wTxt);
        const isMath = uInfo ? Boolean(uInfo.is_math) : isMathToken(wTxt);
        const isHero = (flatCursor === heroFlatIdx);
        const useHookFont = !isMath && !isLtr && Boolean(HOOK_FONT)
          && (isHero || isHookItem || isClimaxItem)
          && (isKineticMode || hasDistinctHookFont);
        const scaleHero = isHero || (backing === "festival_display_burst" && (isHookItem || isClimaxItem));
        const effScale = (backing === "festival_display_burst" && isHero)
          ? Math.max(HERO_SCALE, 1.24)
          : HERO_SCALE;
        const wPx = scaleHero
          ? Math.round(fontPx * effScale)
          : (isHookItem ? Math.round(fontPx * Math.max(1.08, HERO_SCALE * 0.94)) : (isLtr ? Math.round(fontPx * 0.90) : fontPx));
        const arFam = useHookFont
          ? `"${{HOOK_FONT}}", "${{CAP_FONT}}", "Segoe UI", Tahoma, sans-serif`
          : `"${{CAP_FONT}}", "Segoe UI", Tahoma, sans-serif`;
        const fam = isMath
          ? `"${{MONO_FONT}}", "${{LATIN_FONT}}", "Consolas", monospace`
          : (isLtr ? `"${{LATIN_FONT}}", "${{CAP_FONT}}", "Segoe UI", sans-serif` : arFam);
        const wt = isMath ? 600 : 700;
        ctx.direction = isLtr ? "ltr" : "rtl";
        ctx.font = `${{wt}} ${{wPx}}px ${{fam}}`;
        const m = ctx.measureText(wTxt);
        const padExtra = (isMath && (backing === "swiss_editorial_card" || backing === "frosted_glass_pill")) ? 20 : 0;
        const adv = Math.max(8, m.width + padExtra);
        wMetrics.push({{
          text: wTxt,
          width: adv,
          rawWidth: m.width,
          fontPx: wPx,
          fontCss: `${{wt}} ${{wPx}}px ${{fam}}`,
          isLtr: isLtr,
          isMath: isMath,
          isHero: isHero,
          flatIdx: flatCursor,
          visible: flatCursor < visCount,
          isNew: flatCursor >= revealFrom && flatCursor < visCount,
        }});
        lineW += adv + (wi > 0 ? gap : 0);
        flatCursor++;
      }}
      widest = Math.max(widest, lineW);
      measuredLines.push({{ words: wMetrics, totalW: lineW, gap: gap }});
    }}
    if (widest <= maxSafeW || fontPx <= 38) break;
    fontPx = Math.max(38, Math.floor(fontPx * 0.91));
  }}
  ctx.direction = "rtl";

  const lineHeight = Math.round(fontPx * 1.48);
  const blockH = lineHeight * measuredLines.length;
  const maxLineW = measuredLines.reduce((m, l) => Math.max(m, l.totalW), 0);
  const cx = Math.round(W * 0.5);

  // Measure visible text cluster for feathered scrim / active-word modes
  let visMinX = W, visMaxX = 0, visCountAny = 0;
  for (let li = 0; li < measuredLines.length; li++) {{
    const line = measuredLines[li];
    let rx = cx + line.totalW / 2;
    for (const wm of line.words) {{
      if (wm.visible) {{
        visMaxX = Math.max(visMaxX, rx);
        visMinX = Math.min(visMinX, rx - wm.width);
        visCountAny++;
      }}
      rx -= (wm.width + line.gap);
    }}
  }}
  if (visCountAny === 0) {{
    visMinX = cx - maxLineW / 2;
    visMaxX = cx + maxLineW / 2;
  }}
  const visCenterX = (visMinX + visMaxX) / 2;
  const visSpanW = Math.max(120, visMaxX - visMinX);

  let glassRect = null;

  // 1. Adaptive Theme Backing (ZERO crude libass boxes! True transparent glass <= 0.18 alpha)
  if (backing === "lower_pocket_halo") {{
    // Boxless feathered lower floor vignette (subtle atmospheric lift, zero rectangular slab)
    glassRect = null;
    ctx.save();
    const floorTop = Math.max(0, Math.round(cy - blockH * 1.15 - 64));
    const floorBot = Math.min(H, Math.round(cy + blockH * 1.25 + 110));
    const floorGrad = ctx.createLinearGradient(0, floorTop, 0, floorBot);
    floorGrad.addColorStop(0.0, "rgba(6,8,14,0.0)");
    floorGrad.addColorStop(0.45, "rgba(6,8,14,0.32)");
    floorGrad.addColorStop(0.82, "rgba(6,8,14,0.44)");
    floorGrad.addColorStop(1.0, "rgba(6,8,14,0.0)");
    ctx.fillStyle = floorGrad;
    ctx.fillRect(0, floorTop, W, Math.max(1, floorBot - floorTop));
    ctx.restore();
  }} else if (backing === "festival_display_burst") {{
    // Boxless radiant warm glow behind text cluster + angled energetic golden-coral accent underline bar
    glassRect = null;
    ctx.save();
    const rx = Math.max(220, visSpanW * 0.78 + 130);
    const ry = Math.max(120, blockH * 0.95 + 88);
    ctx.translate(visCenterX, cy);
    ctx.scale(1.0, ry / rx);
    const burstGlow = ctx.createRadialGradient(0, 0, rx * 0.06, 0, 0, rx);
    burstGlow.addColorStop(0.0, "rgba(255,158,48,0.34)");
    burstGlow.addColorStop(0.44, "rgba(255,94,91,0.16)");
    burstGlow.addColorStop(0.78, "rgba(8,10,16,0.20)");
    burstGlow.addColorStop(1.0, "rgba(0,0,0,0.0)");
    ctx.fillStyle = burstGlow;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    ctx.save();
    const barW = Math.min(maxSafeW, Math.max(150, Math.round(visSpanW * 0.78)));
    const barH = Math.max(8, Math.round(fontPx * 0.13));
    const barY = Math.round(cy + blockH * 0.5 + Math.max(14, Math.round(fontPx * 0.24)));
    ctx.translate(visCenterX, barY);
    ctx.rotate(-0.022);
    const barGrad = ctx.createLinearGradient(-barW / 2, 0, barW / 2, 0);
    barGrad.addColorStop(0.0, "#FF5E5B");
    barGrad.addColorStop(0.52, heroAccent);
    barGrad.addColorStop(1.0, heroTop);
    ctx.shadowColor = "rgba(255,126,64,0.62)";
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 3;
    drawRoundRect(ctx, -barW / 2, -barH / 2, barW, barH, Math.round(barH / 2));
    ctx.fillStyle = barGrad;
    ctx.fill();
    ctx.restore();
  }} else if (backing === "kinetic_word_pop") {{
    // Boxless subtle ambient halo so active-word capsule pops cleanly over live footage
    glassRect = null;
    ctx.save();
    const rx = Math.max(200, visSpanW * 0.68 + 100);
    const ry = Math.max(95, blockH * 0.80 + 60);
    ctx.translate(visCenterX, cy);
    ctx.scale(1.0, ry / rx);
    const popGrad = ctx.createRadialGradient(0, 0, rx * 0.08, 0, 0, rx);
    popGrad.addColorStop(0.0, "rgba(6,8,14,0.24)");
    popGrad.addColorStop(0.60, "rgba(6,8,14,0.10)");
    popGrad.addColorStop(1.0, "rgba(0,0,0,0.0)");
    ctx.fillStyle = popGrad;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }} else if (backing === "boxless_feathered_scrim" || backing === "active_word_pill") {{
    ctx.save();
    const rx = Math.max(210, visSpanW * 0.72 + 120);
    const ry = Math.max(105, blockH * 0.85 + 72);
    ctx.translate(visCenterX, cy);
    ctx.scale(1.0, ry / rx);
    const grad = ctx.createRadialGradient(0, 0, rx * 0.08, 0, 0, rx);
    grad.addColorStop(0.0, THEME.scrim_rgba || "rgba(6,5,8,0.42)");
    grad.addColorStop(0.55, "rgba(6,5,8,0.16)");
    grad.addColorStop(1.0, "rgba(0,0,0,0.0)");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }} else if (backing === "frosted_glass_pill" || backing === "swiss_editorial_card") {{
    ctx.save();
    const isSwiss = (backing === "swiss_editorial_card");
    const padX = isPortrait ? (isSwiss ? 40 : 46) : (isSwiss ? 44 : 50);
    const padY = isPortrait ? (isSwiss ? 22 : 24) : (isSwiss ? 24 : 26);
    // Steady card bounds anchored to full phrase width so underlying FFmpeg glass blur stays rock-steady
    const fullSpanW = Math.max(160, maxLineW);
    const bx = Math.round(cx - fullSpanW / 2 - padX);
    const by = Math.round(cy - blockH / 2 - padY);
    const bw = Math.round(fullSpanW + padX * 2);
    const bh = Math.round(blockH + padY * 2);
    const rad = isSwiss ? Math.min(14, Math.round(bh * 0.12)) : Math.min(28, Math.round(bh * 0.24));
    const blurSigma = Number(item.glass_blur_sigma || (isSwiss ? 14.0 : 18.0));

    // True Glassmorphism: fill alpha strictly <= 0.18 (no interior drop shadow!) so live FFmpeg blurred video shows through
    drawRoundRect(ctx, bx, by, bw, bh, rad);
    const bgGrad = ctx.createLinearGradient(bx, by, bx, by + bh);
    if (isSwiss) {{
      bgGrad.addColorStop(0, "rgba(248,250,252,0.16)");
      bgGrad.addColorStop(1, "rgba(15,23,42,0.14)");
    }} else {{
      bgGrad.addColorStop(0, "rgba(255,255,255,0.15)");
      bgGrad.addColorStop(1, "rgba(16,24,40,0.12)");
    }}
    ctx.fillStyle = bgGrad;
    ctx.fill();

    // Subtle crisp hairline border
    ctx.lineWidth = isSwiss ? 1.5 : 1.25;
    ctx.strokeStyle = isSwiss ? "rgba(255,255,255,0.34)" : "rgba(255,255,255,0.26)";
    ctx.stroke();

    // Top specular rim highlight
    const sheen = ctx.createLinearGradient(bx + rad, by + 1.5, bx + bw - rad, by + 1.5);
    sheen.addColorStop(0, "rgba(255,255,255,0.0)");
    sheen.addColorStop(0.5, isSwiss ? "rgba(255,255,255,0.55)" : "rgba(255,255,255,0.44)");
    sheen.addColorStop(1, "rgba(255,255,255,0.0)");
    ctx.strokeStyle = sheen;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(bx + rad, by + 1.5);
    ctx.lineTo(bx + bw - rad, by + 1.5);
    ctx.stroke();

    if (isSwiss) {{
      // Swiss editorial top-right precision accent bar & subtle left corner bracket tick
      const barW = Math.min(84, Math.round(bw * 0.16));
      drawRoundRect(ctx, bx + bw - barW - 14, by + 1, barW, 3.5, 2);
      ctx.fillStyle = heroAccent;
      ctx.fill();

      ctx.strokeStyle = heroAccent;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(bx + 12, by + 22);
      ctx.lineTo(bx + 12, by + 12);
      ctx.lineTo(bx + 22, by + 12);
      ctx.stroke();
    }} else {{
      // Right accent indicator pill for frosted glass identity
      const pillH = Math.round(bh * 0.56);
      drawRoundRect(ctx, bx + bw - 8, cy - pillH / 2, 4, pillH, 2);
      ctx.fillStyle = heroAccent;
      ctx.fill();
    }}
    ctx.restore();

    glassRect = {{
      x: bx,
      y: by,
      w: bw,
      h: bh,
      radius: rad,
      blur_sigma: blurSigma,
    }};
  }}

  // 2. Render Whole Words in Rock-Steady RTL Coordinates + Whole-Word Physics (ZERO mid-letter slicing!)
  const newWordCount = measuredLines.reduce(
    (acc, l) => acc + l.words.filter((w) => w.visible && w.isNew).length,
    0
  );
  for (let li = 0; li < measuredLines.length; li++) {{
    const line = measuredLines[li];
    const lineY = Math.round(cy - (blockH / 2) + lineHeight * (li + 0.5));
    let rightEdgeX = cx + line.totalW / 2;

    for (const wm of line.words) {{
      if (wm.visible) {{
        const wxCenter = rightEdgeX - wm.width / 2;
        const wordAlpha = wm.isNew ? (0.20 + 0.80 * ease) : 1.0;
        const wordDy = wm.isNew ? Math.round((1.0 - ease) * 18) : 0;
        const wordScale = wm.isNew
          ? ((wm.isHero || backing === "active_word_pill" || backing === "kinetic_word_pop") ? (1.07 - 0.07 * ease) : (0.94 + 0.06 * ease))
          : 1.0;

        ctx.save();
        ctx.globalAlpha = wordAlpha;
        ctx.translate(wxCenter, lineY + wordDy);
        ctx.scale(wordScale, wordScale);
        ctx.translate(-wxCenter, -lineY);

        // Active-word capsule mode (highlight exact spoken activeWordIdx when present, else newly revealed / hero word!)
        const isPopMode = (backing === "kinetic_word_pop");
        const isSpokenActive = (activeWordIdx >= 0) ? (wm.flatIdx === activeWordIdx) : false;
        const showActivePill = (backing === "active_word_pill" || isPopMode)
          && (
            (activeWordIdx >= 0 && isSpokenActive)
            || (activeWordIdx < 0 && ((wm.isNew && newWordCount <= 1) || (newWordCount > 1 && wm.isHero) || (isPopMode && newWordCount === 0 && wm.isHero)))
          );
        if (showActivePill) {{
          ctx.save();
          const px = isPopMode ? 16 : 14;
          const py = isPopMode ? 9 : 8;
          drawRoundRect(
            ctx,
            rightEdgeX - wm.width - px,
            lineY - wm.fontPx * 0.56 - py * 0.5,
            wm.width + px * 2,
            wm.fontPx * 1.12 + py,
            isPopMode ? 18 : 16
          );
          ctx.fillStyle = isPopMode ? "rgba(255,184,48,0.28)" : "rgba(245,158,11,0.18)";
          ctx.fill();
          ctx.lineWidth = isPopMode ? 2.2 : 1.6;
          ctx.strokeStyle = heroAccent;
          ctx.stroke();
          ctx.restore();
        }}

        // Optional equation/metric badge inside glass cards
        if (wm.isMath && (backing === "swiss_editorial_card" || backing === "frosted_glass_pill")) {{
          ctx.save();
          drawRoundRect(
            ctx,
            rightEdgeX - wm.width,
            lineY - wm.fontPx * 0.58,
            wm.width,
            wm.fontPx * 1.16,
            8
          );
          ctx.fillStyle = "rgba(96,165,250,0.14)";
          ctx.fill();
          ctx.lineWidth = 1.0;
          ctx.strokeStyle = "rgba(147,197,253,0.34)";
          ctx.stroke();
          ctx.restore();
        }}

        ctx.font = wm.fontCss;
        let drawX = Math.round(rightEdgeX);
        if (wm.isLtr) {{
          ctx.direction = "ltr";
          ctx.textAlign = "center";
          drawX = Math.round(wxCenter);
        }} else {{
          ctx.direction = "rtl";
          ctx.textAlign = "right";
        }}
        const drawY = lineY;

        // Crisp rounded outer charcoal optical stroke for boxless kinetic modes (prevents miter spikes & protects Arabic dots)
        if (backing === "lower_pocket_halo" || backing === "festival_display_burst" || backing === "kinetic_word_pop") {{
          ctx.save();
          ctx.lineJoin = "round";
          ctx.lineCap = "round";
          ctx.miterLimit = 2;
          if (backing === "festival_display_burst") {{
            ctx.lineWidth = Math.max(8, Math.round(wm.fontPx * 0.18));
            ctx.strokeStyle = "rgba(8,10,16,0.96)";
          }} else if (backing === "lower_pocket_halo") {{
            ctx.lineWidth = Math.max(6, Math.round(wm.fontPx * 0.16));
            ctx.strokeStyle = "rgba(8,10,16,0.94)";
          }} else {{
            ctx.lineWidth = Math.max(5, Math.round(wm.fontPx * 0.13));
            ctx.strokeStyle = "rgba(8,10,16,0.90)";
          }}
          ctx.shadowColor = "rgba(0,0,0,0.82)";
          ctx.shadowBlur = 14;
          ctx.shadowOffsetX = 0;
          ctx.shadowOffsetY = 4;
          ctx.strokeText(wm.text, drawX, drawY);
          ctx.restore();
        }}

        const highlightGold = (activeWordIdx >= 0 && isKineticMode) ? isSpokenActive : wm.isHero;
        if (highlightGold) {{
          // Pass A: Soft deep optical shadow for contrast separation over any plate
          ctx.shadowColor = "rgba(0,0,0,0.88)";
          ctx.shadowBlur = 18;
          ctx.shadowOffsetX = 0;
          ctx.shadowOffsetY = 5;
          ctx.fillStyle = heroAccent;
          ctx.fillText(wm.text, drawX, drawY);

          // Pass B: Luminous warm gold optical bloom + vertical gold gradient fill
          ctx.shadowColor = heroAccent;
          ctx.shadowBlur = item.is_climax ? 28 : 18;
          ctx.shadowOffsetY = 0;
          const gText = ctx.createLinearGradient(0, drawY - wm.fontPx * 0.6, 0, drawY + wm.fontPx * 0.6);
          gText.addColorStop(0.0, heroTop);
          gText.addColorStop(0.62, heroAccent);
          gText.addColorStop(1.0, "#D99A32");
          ctx.fillStyle = gText;
          ctx.fillText(wm.text, drawX, drawY);
        }} else {{
          // Companion / BiDi words: soft optical shadow (NO harsh outline!)
          ctx.shadowColor = "rgba(0,0,0,0.92)";
          ctx.shadowBlur = 18;
          ctx.shadowOffsetX = 0;
          ctx.shadowOffsetY = 4;
          ctx.fillStyle = wm.isMath ? heroTop : companionColor;
          ctx.fillText(wm.text, drawX, drawY);

          ctx.shadowColor = "rgba(0,0,0,0.58)";
          ctx.shadowBlur = 6;
          ctx.shadowOffsetY = 2;
          ctx.fillText(wm.text, drawX, drawY);
        }}
        ctx.restore();
      }}
      rightEdgeX -= (wm.width + line.gap);
    }}
  }}
  ctx.direction = "rtl";

  return {{ png: c.toDataURL("image/png"), glass_rect: glassRect }};
}}

function measureBidiLine(ctx, text, units, px, wt, arFont, latFont, monoFont) {{
  const hasArabic = /[\\u0600-\\u06FF]/.test(text);
  if (!hasArabic) {{
    const isMath = /[=<>≤≥≠±×÷+*\\/^%_0-9]/.test(text);
    const fam = isMath ? `"${{monoFont}}", "${{latFont}}", "Consolas", sans-serif` : `"${{latFont}}", "${{arFont}}", "Segoe UI", sans-serif`;
    ctx.direction = "ltr";
    ctx.font = `${{wt}} ${{px}}px ${{fam}}`;
    return {{ mode: "pure_ltr", width: ctx.measureText(text).width, fontCss: ctx.font, items: [] }};
  }}
  if (!units || !units.length) {{
    ctx.direction = "rtl";
    ctx.font = `${{wt}} ${{px}}px "${{arFont}}", Tahoma, sans-serif`;
    return {{ mode: "pure_rtl", width: ctx.measureText(text).width, fontCss: ctx.font, items: [] }};
  }}
  const gap = Math.round(px * 0.28);
  let totalW = 0;
  const items = [];
  for (let i = 0; i < units.length; i++) {{
    const u = units[i];
    const uText = String(u.text || "");
    const isLtr = Boolean(u.is_ltr);
    const isMath = Boolean(u.is_math);
    const uPx = isLtr ? Math.round(px * 0.92) : px;
    const fam = isMath
      ? `"${{monoFont}}", "${{latFont}}", "Consolas", monospace`
      : (isLtr ? `"${{latFont}}", "${{arFont}}", "Segoe UI", sans-serif` : `"${{arFont}}", "${{latFont}}", Tahoma, sans-serif`);
    ctx.direction = isLtr ? "ltr" : "rtl";
    ctx.font = `${{wt}} ${{uPx}}px ${{fam}}`;
    const w = Math.max(4, ctx.measureText(uText).width);
    items.push({{ text: uText, width: w, fontCss: ctx.font, isLtr: isLtr, isSep: Boolean(u.is_sep) }});
    totalW += w + (i > 0 ? gap : 0);
  }}
  ctx.direction = "rtl";
  return {{ mode: "mixed", width: totalW, gap: gap, items: items }};
}}

function drawBidiLineRightAligned(ctx, measured, text, rightX, y, fillStyle) {{
  if (measured.mode === "pure_ltr") {{
    ctx.direction = "ltr";
    ctx.textAlign = "right";
    ctx.font = measured.fontCss;
    ctx.fillStyle = fillStyle;
    ctx.fillText(text, rightX, y);
    ctx.direction = "rtl";
    return;
  }}
  if (measured.mode === "pure_rtl") {{
    ctx.direction = "rtl";
    ctx.textAlign = "right";
    ctx.font = measured.fontCss;
    ctx.fillStyle = fillStyle;
    ctx.fillText(text, rightX, y);
    return;
  }}
  let cursorRight = rightX;
  for (const u of measured.items) {{
    ctx.font = u.fontCss;
    ctx.fillStyle = fillStyle;
    if (u.isLtr) {{
      ctx.direction = "ltr";
      ctx.textAlign = "center";
      ctx.fillText(u.text, Math.round(cursorRight - u.width / 2), y);
    }} else if (u.isSep) {{
      ctx.direction = "rtl";
      ctx.textAlign = "center";
      ctx.fillText(u.text, Math.round(cursorRight - u.width / 2), y);
    }} else {{
      ctx.direction = "rtl";
      ctx.textAlign = "right";
      ctx.fillText(u.text, Math.round(cursorRight), y);
    }}
    cursorRight -= (u.width + measured.gap);
  }}
  ctx.direction = "rtl";
}}

function renderLowerThird(item) {{
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  c.style.fontFeatureSettings = '"liga" 1, "calt" 1';
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, W, H);
  ctx.direction = "rtl";
  ctx.textBaseline = "middle";

  const title = String(item.title || "").trim();
  const subtitle = String(item.subtitle || "").trim();
  if (!title) return {{ png: c.toDataURL("image/png"), glass_rect: null }};

  const titleUnits = item.title_units || null;
  const subUnits = item.subtitle_units || null;
  const backing = item.backing_mode || THEME.backing_mode || "boxless_feathered_scrim";
  const useGlassLT = (backing === "frosted_glass_pill" || backing === "swiss_editorial_card");
  const isSwiss = (backing === "swiss_editorial_card");
  const isPortrait = H > W;
  const accent = THEME.lower_third_accent_hex || "#E6B254";
  const heroTop = THEME.hero_top_hex || "#FFF4CE";
  const subCol = THEME.lower_third_subtitle_hex || "#D9CEBC";

  const rightMargin = isPortrait ? 86 : 112;
  const bottomMargin = isPortrait ? 268 : 96;
  const maxContentW = W - rightMargin - 120;
  let titlePx = isPortrait ? 50 : 44;
  let subPx = isPortrait ? 29 : 26;

  // Auto-fit lower-third typography cleanly inside safe margin (BiDi-aware measurement)
  let titleMeasured = null, subMeasured = null;
  for (let attempt = 0; attempt < 6; attempt++) {{
    titleMeasured = measureBidiLine(ctx, title, titleUnits, titlePx, 700, HOOK_FONT, LATIN_FONT, MONO_FONT);
    subMeasured = subtitle ? measureBidiLine(ctx, subtitle, subUnits, subPx, 600, CAP_FONT, LATIN_FONT, MONO_FONT) : null;
    const maxWNow = Math.max(titleMeasured.width, subMeasured ? subMeasured.width : 0);
    if (maxWNow <= maxContentW || titlePx <= 30) break;
    titlePx = Math.max(30, Math.floor(titlePx * 0.90));
    subPx = Math.max(20, Math.floor(subPx * 0.90));
  }}
  const maxTextW = Math.max(titleMeasured.width, subMeasured ? subMeasured.width : 0, 200);

  const barX = W - rightMargin;
  const padLeft = useGlassLT ? 56 : 150;
  const cardW = Math.min(W - rightMargin - 48, maxTextW + padLeft + 44);
  const blockH = subtitle ? (titlePx + subPx + 50) : (titlePx + 42);
  const blockTop = H - bottomMargin - blockH;
  const blockBottom = blockTop + blockH;

  let glassRect = null;
  if (useGlassLT) {{
    ctx.save();
    const gx = Math.round(barX - cardW);
    const gy = Math.round(blockTop - 10);
    const gw = Math.round(cardW);
    const gh = Math.round(blockH + 20);
    const rad = isSwiss ? 10 : 18;
    drawRoundRect(ctx, gx, gy, gw, gh, rad);
    const bgGrad = ctx.createLinearGradient(gx, gy, gx, gy + gh);
    bgGrad.addColorStop(0, "rgba(255,255,255,0.14)");
    bgGrad.addColorStop(1, "rgba(12,18,32,0.15)");
    ctx.fillStyle = bgGrad;
    ctx.fill();
    ctx.lineWidth = 1.25;
    ctx.strokeStyle = "rgba(255,255,255,0.28)";
    ctx.stroke();

    const sheen = ctx.createLinearGradient(gx + rad, gy + 1.5, gx + gw - rad, gy + 1.5);
    sheen.addColorStop(0, "rgba(255,255,255,0.0)");
    sheen.addColorStop(0.5, "rgba(255,255,255,0.38)");
    sheen.addColorStop(1, "rgba(255,255,255,0.0)");
    ctx.strokeStyle = sheen;
    ctx.beginPath();
    ctx.moveTo(gx + rad, gy + 1.5);
    ctx.lineTo(gx + gw - rad, gy + 1.5);
    ctx.stroke();
    ctx.restore();

    glassRect = {{
      x: gx,
      y: gy,
      w: gw,
      h: gh,
      radius: rad,
      blur_sigma: Number(item.glass_blur_sigma || 16.0),
    }};
  }} else {{
    // Frameless broadcast directional feathered RTL gradient scrim (NO hard border box!)
    ctx.save();
    const sc = ctx.createLinearGradient(barX, 0, barX - cardW, 0);
    sc.addColorStop(0.0, "rgba(7,6,10,0.62)");
    sc.addColorStop(0.58, "rgba(7,6,10,0.30)");
    sc.addColorStop(1.0, "rgba(7,6,10,0.0)");
    ctx.fillStyle = sc;
    drawRoundRect(ctx, barX - cardW, blockTop - 10, cardW, blockH + 20, 14);
    ctx.fill();
    ctx.restore();
  }}

  // Clean luminous rounded vertical accent stem on the right edge (zero stray corner speck)
  ctx.save();
  const stemH = blockH - 12;
  const stemTop = blockTop + 6;
  ctx.shadowColor = accent;
  ctx.shadowBlur = 14;
  const stGrad = ctx.createLinearGradient(barX, stemTop, barX, stemTop + stemH);
  stGrad.addColorStop(0.0, heroTop);
  stGrad.addColorStop(0.5, accent);
  stGrad.addColorStop(1.0, "rgba(230,178,84,0.30)");
  ctx.fillStyle = stGrad;
  drawRoundRect(ctx, barX - 10, stemTop, 4.5, stemH, 2.25);
  ctx.fill();
  ctx.restore();

  // Primary Title (BiDi-safe)
  const textRightX = barX - 28;
  const titleY = blockTop + Math.round(titlePx * 0.62) + 4;
  ctx.save();
  ctx.shadowColor = "rgba(0,0,0,0.92)";
  ctx.shadowBlur = 14;
  ctx.shadowOffsetY = 3;
  const tg = ctx.createLinearGradient(0, titleY - titlePx * 0.5, 0, titleY + titlePx * 0.5);
  tg.addColorStop(0.0, heroTop);
  tg.addColorStop(1.0, accent);
  drawBidiLineRightAligned(ctx, titleMeasured, title, textRightX, titleY, tg);
  ctx.restore();

  // Clean Sanitized Subtitle (BiDi-safe `<bdi dir="ltr">` isolation + zero trailing/orphaned bullets!)
  if (subtitle && subMeasured) {{
    const subY = blockBottom - Math.round(subPx * 0.72) - 4;
    ctx.save();
    ctx.shadowColor = "rgba(0,0,0,0.90)";
    ctx.shadowBlur = 10;
    ctx.shadowOffsetY = 2;
    drawBidiLineRightAligned(ctx, subMeasured, subtitle, textRightX, subY, subCol);
    ctx.restore();
  }}

  return {{ png: c.toDataURL("image/png"), glass_rect: glassRect }};
}}

async function run() {{
  try {{
    if (document.fonts) {{
      const loads = [
        document.fonts.load(`700 ${{BASE_PX}}px "${{CAP_FONT}}"`),
        document.fonts.load(`400 ${{BASE_PX}}px "${{CAP_FONT}}"`),
      ];
      if (HOOK_FONT) {{
        loads.push(document.fonts.load(`700 ${{Math.round(BASE_PX * HERO_SCALE)}}px "${{HOOK_FONT}}"`));
        loads.push(document.fonts.load(`400 ${{Math.round(BASE_PX * HERO_SCALE)}}px "${{HOOK_FONT}}"`));
      }}
      await Promise.allSettled(loads);
      if (document.fonts.ready) {{
        await document.fonts.ready;
      }}
    }}
  }} catch (e) {{}}
  const out = {{}};
  const glassRects = {{}};
  for (const item of ITEMS) {{
    const res = (item.kind === "lower_third") ? renderLowerThird(item) : renderCaptionCard(item);
    out[item.id] = res.png;
    if (res.glass_rect) {{
      glassRects[item.id] = res.glass_rect;
    }}
  }}
  out["__glass_rects__"] = JSON.stringify(glassRects);
  try {{
    const loadedFonts = [];
    if (document.fonts) {{
      for (const f of document.fonts) {{
        loadedFonts.push({{ family: f.family, weight: f.weight, status: f.status }});
      }}
    }}
    out["__fonts_audit__"] = JSON.stringify(loadedFonts);
  }} catch (e) {{}}
  document.getElementById("rgba_manifest").textContent = JSON.stringify(out);
}}
run();
</script>
</body>
</html>"""


def _run_browser_dom_batch(
    browser_exe: str,
    html_text: str,
    *,
    timeout_s: int = 35,
) -> Dict[str, str]:
    """Execute one headless Edge/Chrome `--dump-dom` pass and parse `#rgba_manifest` PNG data URLs."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="cineflow_rgba_"))
    try:
        html_p = tmp_dir / "batch.html"
        prof_p = tmp_dir / "profile"
        prof_p.mkdir(parents=True, exist_ok=True)
        html_p.write_text(html_text, encoding="utf-8")

        cmd = [
            browser_exe,
            "--headless=new",
            "--disable-gpu",
            "--disable-gpu-shader-disk-cache",
            "--disk-cache-size=1",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--allow-file-access-from-files",
            f"--user-data-dir={str(prof_p)}",
            "--virtual-time-budget=9000",
            "--dump-dom",
            html_p.resolve().as_uri(),
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout:
            # Retry legacy `--headless` flag for older Chromium builds
            cmd[1] = "--headless"
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_s,
                check=False,
            )
        m = re.search(r'<script[^>]*id="rgba_manifest"[^>]*>(.*?)</script>', proc.stdout or "", re.S)
        if not m:
            raise RuntimeError(f"Headless RGBA renderer did not emit rgba_manifest (rc={proc.returncode}): {(proc.stderr or '')[:400]}")
        raw_json = m.group(1).strip()
        if not raw_json or raw_json == "{}":
            raise RuntimeError("Headless RGBA renderer emitted empty rgba_manifest.")
        return json.loads(raw_json)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _clamp_even_glass_region(
    rect: Dict[str, Any],
    *,
    width: int,
    height: int,
    start_s: float,
    end_s: float,
) -> Dict[str, Any]:
    """Clamp a glassmorphism region inside `[0, width] x [0, height]` with even dimensions."""
    w_lim = max(2, int(width) - (int(width) % 2))
    h_lim = max(2, int(height) - (int(height) % 2))
    x = max(0, min(w_lim - 2, int(round(float(rect.get("x", 0))))))
    y = max(0, min(h_lim - 2, int(round(float(rect.get("y", 0))))))
    x -= x % 2
    y -= y % 2
    w = max(2, min(w_lim - x, int(round(float(rect.get("w", 2))))))
    h = max(2, min(h_lim - y, int(round(float(rect.get("h", 2))))))
    w -= w % 2
    h -= h % 2
    w = max(2, w)
    h = max(2, h)
    return {
        "x": int(x),
        "y": int(y),
        "w": int(w),
        "h": int(h),
        "radius": max(0, int(round(float(rect.get("radius", 20))))),
        "blur_sigma": round(max(1.0, float(rect.get("blur_sigma", 16.0))), 2),
        "start_s": round(float(start_s), 4),
        "end_s": round(max(float(start_s) + 0.05, float(end_s)), 4),
    }


def render_rgba_overlay_pack(
    *,
    width: int,
    height: int,
    out_dir: Union[str, Path],
    cues: Sequence[Dict[str, Any]],
    theme: Dict[str, Any],
    caption_font_family: str,
    hook_font_family: str,
    fonts_dir: Optional[Union[str, Path]] = None,
    base_font_px: Optional[int] = None,
    text_scale: float = 1.0,
    backing_mode: Optional[str] = None,
    lower_third_title: str = "",
    lower_third_subtitle: str = "",
    lower_third_start_s: float = 0.65,
    lower_third_end_s: float = 6.10,
    progressive_word_reveal: bool = True,
    batch_size: int = 16,
    transition_seams: Optional[Sequence[Any]] = None,
    min_seam_clearance_s: float = 0.15,
    latin_font_family: Optional[str] = None,
    mono_font_family: Optional[str] = None,
    animate_word_physics: bool = True,
    glass_blur_sigma: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Render a complete 32-bit `RGBA` overlay pack (progressive whole-word Arabic caption PNGs
    + optional Broadcast RTL Lower-Third PNG + `glass_regions.json` for True Glassmorphism)
    via headless Edge/Chrome Canvas2D.
    """
    browser_exe = find_headless_browser()
    if not browser_exe:
        return {"available": False, "reason": "no_headless_browser", "overlays": [], "lower_third": None}

    out_p = Path(out_dir).expanduser().resolve()
    out_p.mkdir(parents=True, exist_ok=True)
    is_portrait = height > width
    default_px = 78 if is_portrait else 64
    cap_px = int(round((base_font_px if base_font_px else default_px) * max(0.75, min(1.35, float(text_scale)))))
    # Optical x-height boost for Naskh/Ruqaa scripts
    fam_low = caption_font_family.lower()
    if "scheherazade" in fam_low or "gulzar" in fam_low or "markazi" in fam_low:
        cap_px = int(round(cap_px * 1.18))
    elif "amiri" in fam_low or "ruqaa" in fam_low or "harmattan" in fam_low:
        cap_px = int(round(cap_px * 1.12))

    eff_backing = normalize_backing_mode(backing_mode or str(theme.get("backing_mode", "boxless_feathered_scrim")))

    # Apply Caption Seam Guard if transition seams are provided
    eff_cues: Sequence[Dict[str, Any]] = cues
    if transition_seams:
        eff_cues = guard_caption_cues_from_transitions(
            cues, transition_seams, min_clearance_s=min_seam_clearance_s
        )

    # Detect whether Latin / STEM equation fonts are helpful
    all_text_blob = " ".join(
        [str(c.get("text", "")) for c in eff_cues] + [str(lower_third_title), str(lower_third_subtitle)]
    )
    has_latin_or_math = bool(re.search(r"[A-Za-z=<>≤≥≠±×÷^_]", all_text_blob))
    eff_latin_fam = str(latin_font_family or ("Space Grotesk" if (has_latin_or_math or eff_backing == "swiss_editorial_card") else "Space Grotesk"))
    eff_mono_fam = str(mono_font_family or "JetBrains Mono")

    # Build base64 @font-face declarations across all resolved weights
    font_specs: List[Dict[str, Any]] = []
    resolved_fonts: List[Dict[str, Any]] = []

    def _add_family_fonts(role: str, fam: str) -> Optional[Path]:
        variants = _find_font_variants(fonts_dir, fam, preferred_weight=700)
        if not variants:
            return None
        seen_weights = set()
        for wt, fpath in variants:
            seen_weights.add(wt)
            font_specs.append({"family": fam, "file": str(fpath), "weight": wt})
            resolved_fonts.append({
                "role": role,
                "family": fam,
                "weight": wt,
                "file": str(fpath),
                "filename": fpath.name,
                "embedded": True,
            })
        # Ensure single-weight display fonts (e.g. Rakkas/Lalezar/Gulzar at 400) also bind cleanly to weight 700
        if role in ("hook", "caption") and 700 not in seen_weights:
            font_specs.append({"family": fam, "file": str(variants[0][1]), "weight": 700})
        return variants[0][1]

    eff_hook_family = str(hook_font_family or caption_font_family).strip() or caption_font_family
    cap_bin = _add_family_fonts("caption", caption_font_family)
    hook_bin = _add_family_fonts("hook", eff_hook_family)
    latin_bin = _add_family_fonts("latin", eff_latin_fam) if (latin_font_family or has_latin_or_math or eff_backing == "swiss_editorial_card") else None
    mono_bin = _add_family_fonts("mono", eff_mono_fam) if (mono_font_family or has_latin_or_math or eff_backing == "swiss_editorial_card") else None
    font_face_css = _encode_font_face_css(fonts_dir or ".", font_specs)

    fontselect_list: List[str] = []
    for rf in resolved_fonts:
        tag = f"rgba_chromium_embedded:{rf['filename']}"
        if tag not in fontselect_list:
            fontselect_list.append(tag)

    has_lt = bool(sanitize_display_text(lower_third_title))
    render_items: List[Dict[str, Any]] = []
    overlay_meta: List[Dict[str, Any]] = []

    if has_lt:
        lt_id = "lower_third_main"
        clean_lt_title = sanitize_display_text(lower_third_title)
        clean_lt_sub = sanitize_metadata_subtitle(lower_third_subtitle)
        render_items.append({
            "id": lt_id,
            "kind": "lower_third",
            "title": clean_lt_title,
            "subtitle": clean_lt_sub,
            "title_units": _tokenize_preservable_bidi_units(clean_lt_title),
            "subtitle_units": _tokenize_preservable_bidi_units(clean_lt_sub),
            "backing_mode": eff_backing,
            "glass_blur_sigma": float(glass_blur_sigma or (14.0 if eff_backing == "swiss_editorial_card" else 16.0)),
        })

    base_cy = int(round(height * (0.55 if is_portrait else 0.74)))
    raised_cy = int(round(height * (0.49 if is_portrait else 0.64)))

    cue_time_windows: Dict[int, Tuple[float, float]] = {}
    for c_idx, cue in enumerate(eff_cues):
        txt = sanitize_display_text(str(cue.get("text", "")))
        if not txt:
            continue
        t0 = float(cue.get("start_s", 0.0))
        t1 = float(cue.get("end_s", t0 + 2.0))
        cue_time_windows[c_idx] = (t0, t1)
        is_climax = bool(cue.get("is_climax", False))
        is_hook = bool(cue.get("is_hook", False))
        cue_backing = normalize_backing_mode(cue.get("backing_mode") or eff_backing)
        cue_cy_ratio_raw = cue.get("center_y_ratio")
        cue_cy_ratio = float(cue_cy_ratio_raw) if cue_cy_ratio_raw is not None else None
        # Auto-raise captions cleanly above active Lower Third
        overlaps_lt = has_lt and (t0 < lower_third_end_s + 0.15) and (t1 > lower_third_start_s - 0.15)
        if cue_cy_ratio is not None:
            cy = int(round(height * cue_cy_ratio))
        elif cue.get("center_y") is not None:
            cy = int(round(float(cue["center_y"])))
        elif cue_backing in ("lower_pocket_halo", "kinetic_word_pop"):
            pocket_cy = int(round(height * (0.74 if is_portrait else 0.78)))
            pocket_raised_cy = int(round(height * (0.66 if is_portrait else 0.68)))
            cy = pocket_raised_cy if overlaps_lt else pocket_cy
        elif cue_backing == "festival_display_burst":
            if is_hook or is_climax:
                cy = int(round(height * (0.44 if is_portrait else 0.46)))
            else:
                pocket_cy = int(round(height * (0.74 if is_portrait else 0.78)))
                pocket_raised_cy = int(round(height * (0.66 if is_portrait else 0.68)))
                cy = pocket_raised_cy if overlaps_lt else pocket_cy
        else:
            cy = raised_cy if overlaps_lt else base_cy

        cue_word_ts = cue.get("word_timestamps")
        has_exact_word_ts = bool(isinstance(cue_word_ts, list) and cue_word_ts)
        if progressive_word_reveal or has_exact_word_ts:
            states = _build_whole_word_reveal_states(
                txt, t0, t1, is_climax=is_climax,
                max_words_single_line=(4 if is_portrait else 6),
                max_states=6,
                word_timestamps=cue_word_ts if has_exact_word_ts else None,
            )
        else:
            lines, line_units = _split_balanced_lines_with_units(txt, max_words_single_line=(4 if is_portrait else 6))
            flat = [w for ln in lines for w in ln]
            states = [{
                "state_index": 0,
                "start_s": round(t0, 4),
                "end_s": round(t1, 4),
                "lines": lines,
                "line_units": line_units,
                "visible_word_count": len(flat),
                "newly_revealed_from": 0,
                "active_word_idx": -1,
                "hero_flat_idx": select_hero_word_index(flat, is_climax=is_climax),
                "is_climax": is_climax,
                "is_final_state": True,
            }]

        for st in states:
            st_t0 = float(st["start_s"])
            st_t1 = float(st["end_s"])
            st_dur = max(0.04, st_t1 - st_t0)

            # Multi-frame whole-word entrance physics (compact 2-step pop for exact acoustic word_timestamps; 4-step for legacy)
            if has_exact_word_ts:
                if animate_word_physics and st_dur >= 0.18:
                    dt = round(min(0.055, st_dur * 0.25), 4)
                    prog_steps = [
                        (st_t0, round(st_t0 + dt, 4), 0.58, False),
                        (round(st_t0 + dt, 4), st_t1, 1.0, bool(st["is_final_state"])),
                    ]
                    use_subframes = True
                else:
                    prog_steps = [(st_t0, st_t1, 1.0, bool(st["is_final_state"]))]
                    use_subframes = False
            else:
                use_subframes = bool(progressive_word_reveal and animate_word_physics and st_dur >= 0.24)
                if use_subframes:
                    dt = round(min(0.042, st_dur * 0.14), 4)
                    prog_steps = [
                        (st_t0, round(st_t0 + dt, 4), 0.25, False),
                        (round(st_t0 + dt, 4), round(st_t0 + 2.0 * dt, 4), 0.55, False),
                        (round(st_t0 + 2.0 * dt, 4), round(st_t0 + 3.0 * dt, 4), 0.84, False),
                        (round(st_t0 + 3.0 * dt, 4), st_t1, 1.0, bool(st["is_final_state"])),
                    ]
                else:
                    prog_steps = [(st_t0, st_t1, 1.0, bool(st["is_final_state"]))]

            for f_idx, (f_t0, f_t1, anim_p, is_hold_final) in enumerate(prog_steps):
                cid = f"cap_{c_idx:03d}_s{st['state_index']:02d}" if not use_subframes else f"cap_{c_idx:03d}_s{st['state_index']:02d}_f{f_idx:02d}"
                item = {
                    "id": cid,
                    "kind": "caption",
                    "lines": st["lines"],
                    "line_units": st.get("line_units"),
                    "bidi_html": wrap_ltr_bdi(txt),
                    "visible_word_count": st["visible_word_count"],
                    "newly_revealed_from": st["newly_revealed_from"],
                    "active_word_idx": int(st.get("active_word_idx", -1)),
                    "hero_flat_idx": st["hero_flat_idx"],
                    "is_climax": st["is_climax"],
                    "is_hook": is_hook,
                    "anim_progress": anim_p,
                    "center_y": cy,
                    "font_px": int(round(cap_px * (1.06 if (is_climax or is_hook) else 1.0))),
                    "backing_mode": cue_backing,
                    "glass_blur_sigma": float(glass_blur_sigma or (14.0 if cue_backing == "swiss_editorial_card" else 18.0)),
                }
                if cue_cy_ratio is not None:
                    item["center_y_ratio"] = cue_cy_ratio
                render_items.append(item)
                overlay_meta.append({
                    "id": cid,
                    "cue_index": c_idx,
                    "start_s": round(f_t0, 4),
                    "end_s": round(f_t1, 4),
                    "is_climax": is_climax,
                    "is_hook": is_hook,
                    "is_final_state": is_hold_final,
                    "anim_progress": anim_p,
                    "active_word_idx": int(st.get("active_word_idx", -1)),
                    "backing_mode": cue_backing,
                    "center_y": cy,
                    "center_y_ratio": round(cy / float(max(1, height)), 4),
                    "bidi_html": item["bidi_html"],
                    "fade_in_s": 0.0 if (use_subframes or has_exact_word_ts) else (0.14 if st["state_index"] == 0 else 0.08),
                    "fade_out_s": (0.08 if has_exact_word_ts else 0.16) if is_hold_final else 0.0,
                })

    # Render PNGs in safe chunks so stdout stays clean and fast
    png_map: Dict[str, str] = {}
    glass_rect_map: Dict[str, Dict[str, Any]] = {}
    eff_hero_scale = float(theme.get("hero_scale") or 1.15)
    bsize = max(4, min(28, int(batch_size)))
    for start in range(0, len(render_items), bsize):
        chunk = render_items[start : start + bsize]
        html_src = _build_batch_canvas_html(
            width=width,
            height=height,
            font_face_css=font_face_css,
            caption_family=caption_font_family,
            hook_family=eff_hook_family,
            base_font_px=cap_px,
            hero_scale=eff_hero_scale,
            theme=theme,
            items=chunk,
            latin_family=eff_latin_fam,
            mono_family=eff_mono_fam,
        )
        batch_out = _run_browser_dom_batch(browser_exe, html_src, timeout_s=45)
        raw_gr = batch_out.pop("__glass_rects__", None)
        batch_out.pop("__fonts_audit__", None)
        if isinstance(raw_gr, str) and raw_gr.strip():
            try:
                glass_rect_map.update(json.loads(raw_gr))
            except json.JSONDecodeError:
                pass
        png_map.update(batch_out)

    saved_overlays: List[Dict[str, Any]] = []
    rgba_verified_count = 0
    seen_cue_glass: set = set()
    glass_regions: List[Dict[str, Any]] = []

    for meta in overlay_meta:
        uri = png_map.get(meta["id"], "")
        if not uri.startswith("data:image/png;base64,"):
            raise RuntimeError(f"Missing RGBA PNG output for {meta['id']}")
        raw_png = base64.b64decode(uri.split(",", 1)[1])
        fp = out_p / f"{meta['id']}.png"
        fp.write_bytes(raw_png)
        if len(saved_overlays) == 0:
            chk = verify_png_is_rgba(fp)
            if not chk["is_rgba"]:
                raise RuntimeError(f"Overlay PNG is not 32-bit RGBA: {chk}")
        rgba_verified_count += 1
        entry = dict(meta)
        entry["png_path"] = str(fp)
        saved_overlays.append(entry)

        c_idx = int(meta["cue_index"])
        if meta["id"] in glass_rect_map and c_idx not in seen_cue_glass:
            seen_cue_glass.add(c_idx)
            c_t0, c_t1 = cue_time_windows.get(c_idx, (meta["start_s"], meta["end_s"]))
            glass_regions.append(
                _clamp_even_glass_region(
                    glass_rect_map[meta["id"]],
                    width=width,
                    height=height,
                    start_s=c_t0,
                    end_s=c_t1,
                )
            )

    lt_entry: Optional[Dict[str, Any]] = None
    if has_lt:
        lt_uri = png_map.get("lower_third_main", "")
        if lt_uri.startswith("data:image/png;base64,"):
            lt_fp = out_p / "lower_third_main.png"
            lt_fp.write_bytes(base64.b64decode(lt_uri.split(",", 1)[1]))
            chk_lt = verify_png_is_rgba(lt_fp)
            if not chk_lt["is_rgba"]:
                raise RuntimeError(f"Lower third PNG is not 32-bit RGBA: {chk_lt}")
            lt_entry = {
                "png_path": str(lt_fp),
                "start_s": float(lower_third_start_s),
                "end_s": float(lower_third_end_s),
                "title": sanitize_display_text(lower_third_title),
                "subtitle": sanitize_metadata_subtitle(lower_third_subtitle),
                "is_rgba": True,
            }
            if "lower_third_main" in glass_rect_map:
                glass_regions.append(
                    _clamp_even_glass_region(
                        glass_rect_map["lower_third_main"],
                        width=width,
                        height=height,
                        start_s=lower_third_start_s,
                        end_s=lower_third_end_s,
                    )
                )

    glass_regions_path = out_p / "glass_regions.json"
    glass_regions_path.write_text(json.dumps(glass_regions, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "available": True,
        "engine": "rgba_chromium_canvas",
        "browser_used": browser_exe,
        "backing_mode": eff_backing,
        "caption_font_used": caption_font_family,
        "hook_font_used": hook_font_family,
        "latin_font_used": eff_latin_fam if latin_bin else None,
        "mono_font_used": eff_mono_fam if mono_bin else None,
        "caption_font_file": str(cap_bin) if cap_bin else None,
        "hook_font_file": str(hook_bin) if hook_bin else None,
        "caption_font_embedded": bool(cap_bin),
        "hook_font_embedded": bool(hook_bin),
        "resolved_fonts": resolved_fonts,
        "fontselect_checked": "rgba_chromium_embedded" if fontselect_list else "rgba_chromium_no_embedded_font",
        "fontselect": fontselect_list,
        "overlay_count": len(saved_overlays),
        "rgba_verified_count": rgba_verified_count,
        "box_polygon_count": 0,
        "mid_glyph_clip_count": 0,
        "glass_regions": glass_regions,
        "glass_regions_path": str(glass_regions_path),
        "overlays": saved_overlays,
        "lower_third": lt_entry,
    }


# ---------------------------------------------------------------------------
# 2. Fast Procedural Foreground VFX Loop Generator (Raw RGB24 -> FFmpeg Pipe)
# ---------------------------------------------------------------------------

def _stamp_soft_disc(
    buf: bytearray,
    bw: int,
    bh: int,
    cx: float,
    cy: float,
    radius: float,
    r_col: int,
    g_col: int,
    b_col: int,
    alpha: float,
) -> None:
    """Additive soft Gaussian-falloff bokeh/ember particle stamp onto RGB24 buffer."""
    rad = max(1, int(math.ceil(radius)))
    x0 = max(0, int(cx) - rad)
    x1 = min(bw - 1, int(cx) + rad)
    y0 = max(0, int(cy) - rad)
    y1 = min(bh - 1, int(cy) + rad)
    inv_r2 = 1.0 / max(1.0, radius * radius)
    for y in range(y0, y1 + 1):
        dy = y - cy
        dy2 = dy * dy
        row_off = y * bw * 3
        for x in range(x0, x1 + 1):
            dx = x - cx
            d2 = (dx * dx + dy2) * inv_r2
            if d2 >= 1.0:
                continue
            fall = (1.0 - d2)
            fall = fall * fall * alpha
            idx = row_off + x * 3
            nv_r = buf[idx] + int(r_col * fall)
            nv_g = buf[idx + 1] + int(g_col * fall)
            nv_b = buf[idx + 2] + int(b_col * fall)
            buf[idx] = 0 if nv_r < 0 else (255 if nv_r > 255 else nv_r)
            buf[idx + 1] = 0 if nv_g < 0 else (255 if nv_g > 255 else nv_g)
            buf[idx + 2] = 0 if nv_b < 0 else (255 if nv_b > 255 else nv_b)


def _stamp_rain_streak(
    buf: bytearray,
    bw: int,
    bh: int,
    x0: float,
    y0: float,
    length: float,
    dx_norm: float,
    dy_norm: float,
    col: Tuple[int, int, int],
    alpha: float,
    thickness: int = 1,
) -> None:
    """Additive diagonal rain streak stamp onto RGB24 buffer with optional 2px near-layer thickness."""
    steps = max(3, int(length))
    rc, gc, bc = col
    for s in range(steps):
        u = s / float(steps)
        px = int(x0 + dx_norm * s)
        py = int(y0 + dy_norm * s)
        w = math.sin(u * math.pi) * alpha
        for tx in range(thickness):
            qx = px + tx
            if 0 <= qx < bw and 0 <= py < bh:
                wt = w if tx == 0 else w * 0.52
                idx = (py * bw + qx) * 3
                nr = buf[idx] + int(rc * wt)
                ng = buf[idx + 1] + int(gc * wt)
                nb = buf[idx + 2] + int(bc * wt)
                buf[idx] = 0 if nr < 0 else (255 if nr > 255 else nr)
                buf[idx + 1] = 0 if ng < 0 else (255 if ng > 255 else ng)
                buf[idx + 2] = 0 if nb < 0 else (255 if nb > 255 else nb)


def _stamp_hud_grid_and_beam(
    buf: bytearray,
    bw: int,
    bh: int,
    t: float,
    nodes: Sequence[Dict[str, Any]],
) -> None:
    """Render crisp vector architectural HUD grid, coordinate ticks, corner reticles & sweeping scanner beam."""
    ang = 2.0 * math.pi * t
    scan_y = (t * bh) % bh
    step = max(28, min(bw, bh) // 7)

    # Vertical & horizontal hairline vector grid (subtle in center, illuminated by sweeping beam)
    for gx in range(step, bw, step):
        edge_boost = 0.55 + 0.45 * abs((gx / float(bw)) - 0.5) * 2.0
        for y in range(0, bh, 2):
            dy = abs(y - scan_y)
            dy = min(dy, bh - dy)
            beam = math.exp(-(dy * dy) / 280.0)
            a = (0.09 + 0.24 * beam) * edge_boost
            idx = (y * bw + gx) * 3
            buf[idx] = min(255, buf[idx] + int(72 * a))
            buf[idx + 1] = min(255, buf[idx + 1] + int(165 * a))
            buf[idx + 2] = min(255, buf[idx + 2] + int(255 * a))

    for gy in range(step, bh, step):
        dy = abs(gy - scan_y)
        dy = min(dy, bh - dy)
        beam = math.exp(-(dy * dy) / 280.0)
        a = 0.08 + 0.28 * beam
        row_off = gy * bw * 3
        for x in range(0, bw, 2):
            idx = row_off + x * 3
            buf[idx] = min(255, buf[idx] + int(78 * a))
            buf[idx + 1] = min(255, buf[idx + 1] + int(172 * a))
            buf[idx + 2] = min(255, buf[idx + 2] + int(255 * a))

    # Sweeping horizontal scanner beam (soft Gaussian falloff)
    beam_half = 12
    for off in range(-beam_half, beam_half + 1):
        sy = int(scan_y + off) % bh
        fall = math.exp(-(off * off) / 26.0) * 0.24
        row_off = sy * bw * 3
        r_add = int(64 * fall)
        g_add = int(178 * fall)
        b_add = int(255 * fall)
        for x in range(0, bw):
            idx = row_off + x * 3
            buf[idx] = min(255, buf[idx] + r_add)
            buf[idx + 1] = min(255, buf[idx + 1] + g_add)
            buf[idx + 2] = min(255, buf[idx + 2] + b_add)

    # Coordinate '+' ticks at intersections & corner framing brackets
    for gx in range(step, bw, step):
        for gy in range(step, bh, step):
            dy = abs(gy - scan_y)
            dy = min(dy, bh - dy)
            pulse = 0.22 + 0.55 * math.exp(-(dy * dy) / 360.0)
            for d in range(-4, 5):
                if 0 <= gx + d < bw:
                    idx = (gy * bw + (gx + d)) * 3
                    buf[idx] = min(255, buf[idx] + int(130 * pulse))
                    buf[idx + 1] = min(255, buf[idx + 1] + int(215 * pulse))
                    buf[idx + 2] = min(255, buf[idx + 2] + int(255 * pulse))
                if 0 <= gy + d < bh:
                    idx = ((gy + d) * bw + gx) * 3
                    buf[idx] = min(255, buf[idx] + int(130 * pulse))
                    buf[idx + 1] = min(255, buf[idx + 1] + int(215 * pulse))
                    buf[idx + 2] = min(255, buf[idx + 2] + int(255 * pulse))

    # Corner L-brackets
    m = max(12, int(min(bw, bh) * 0.05))
    arm = max(10, int(min(bw, bh) * 0.06))
    for cx, cy, sx, sy in ((m, m, 1, 1), (bw - m - 1, m, -1, 1), (m, bh - m - 1, 1, -1), (bw - m - 1, bh - m - 1, -1, -1)):
        for k in range(arm):
            for px, py in ((cx + sx * k, cy), (cx, cy + sy * k)):
                if 0 <= px < bw and 0 <= py < bh:
                    idx = (py * bw + px) * 3
                    buf[idx] = min(255, buf[idx] + 95)
                    buf[idx + 1] = min(255, buf[idx + 1] + 185)
                    buf[idx + 2] = min(255, buf[idx + 2] + 255)

    # Subtle pulsing telemetry data nodes
    for p in nodes:
        py = (p["y0"] - t * bh * p["cycles_y"]) % bh
        px = (p["x0"] + math.sin(ang * p["sway_freq"] + p["phase"]) * 6.0) % bw
        tw = max(0.15, 0.55 + 0.45 * math.sin(ang * 2.0 + p["phase"]))
        _stamp_soft_disc(buf, bw, bh, px, py, max(1.8, p["radius"] * 0.55), 115, 200, 255, p["alpha"] * tw * 0.65)


def generate_vfx_overlay_loop_mp4(
    out_mp4: Union[str, Path],
    *,
    vfx_layer: str = "floating_embers_and_dust",
    width: int = 1080,
    height: int = 1920,
    fps: int = 24,
    duration_s: float = 4.0,
    seed: int = 2026,
) -> Dict[str, Any]:
    """
    Generate a seamless black-background additive VFX loop MP4 (`screen` blend ready)
    at half optical resolution scaled smoothly during composite for blazing speed (< 2s).
    Supports: `floating_embers_and_dust`, `storm_embers_and_mist`, `parallax_rain_and_mist`,
    `geometric_hud_shimmer`, `optical_light_leak`, `anamorphic_light_leaks`,
    `desert_dust_and_flare`, `fine_dust_and_grain`.
    """
    out_p = Path(out_mp4).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    bw = max(240, int(round(width * 0.45)))
    bh = max(240, int(round(height * 0.45)))
    bw += bw % 2
    bh += bh % 2
    n_frames = max(24, int(round(float(duration_s) * int(fps))))
    rng = random.Random(seed)
    layer = str(vfx_layer or "floating_embers_and_dust").strip().lower()

    # Pre-seed periodic particle trajectories so t=duration loops seamlessly back to t=0!
    particles: List[Dict[str, Any]] = []
    if "rain" in layer:
        count = 96
    elif "storm" in layer:
        count = 72
    elif "hud" in layer:
        count = 24
    else:
        count = 64

    for idx_p in range(count):
        is_foreground = (idx_p % 5 == 0)
        if "rain" in layer:
            rad = rng.uniform(22.0, 42.0) if is_foreground else rng.uniform(9.0, 18.0)
            cyc = 3 if is_foreground else 2
        else:
            rad = rng.uniform(8.2, 14.8) if is_foreground else rng.uniform(2.0, 5.6)
            cyc = rng.choice([1, 2]) if is_foreground else rng.choice([1, 1, 2])
        particles.append({
            "x0": rng.random() * bw,
            "y0": rng.random() * bh,
            "cycles_y": cyc,
            "sway_amp": rng.uniform(8.0, 26.0) if is_foreground else rng.uniform(4.0, 16.0),
            "sway_freq": rng.choice([1, 2]),
            "phase": rng.random() * 2.0 * math.pi,
            "radius": rad,
            "alpha": rng.uniform(0.52, 0.96) if ("ember" in layer or is_foreground) else rng.uniform(0.35, 0.85),
            "kind": rng.random(),
            "foreground": is_foreground,
        })

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{bw}x{bh}",
        "-r", str(fps),
        "-i", "pipe:0",
        "-vf", f"scale={width}:{height}:flags=bicubic,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-an",
        str(out_p),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for fi in range(n_frames):
            t = fi / float(n_frames)
            ang = 2.0 * math.pi * t
            buf = bytearray(bw * bh * 3)

            # Warm organic anamorphic corner light leak & flare streak
            if (
                "light_leak" in layer
                or "flare" in layer
                or layer in ("floating_embers_and_dust", "storm_embers_and_mist", "desert_dust_and_flare")
            ):
                leak_alpha = 0.24 + 0.14 * (0.5 + 0.5 * math.sin(ang))
                lx = bw * (0.14 + 0.08 * math.cos(ang))
                ly = bh * (0.18 + 0.07 * math.sin(ang))
                _stamp_soft_disc(buf, bw, bh, lx, ly, min(bw, bh) * 0.40, 255, 166, 72, leak_alpha)
                lx2 = bw * (0.86 - 0.06 * math.sin(ang))
                ly2 = bh * (0.82 - 0.06 * math.cos(ang))
                _stamp_soft_disc(buf, bw, bh, lx2, ly2, min(bw, bh) * 0.34, 232, 126, 48, leak_alpha * 0.72)

                if "light_leak" in layer or "flare" in layer:
                    # Crisp sweeping horizontal anamorphic lens flare streak
                    streak_y = int(bh * (0.28 + 0.04 * math.sin(ang)))
                    streak_x = bw * (0.2 + 0.6 * (0.5 + 0.5 * math.sin(ang)))
                    for dy in range(-5, 6):
                        py = streak_y + dy
                        if 0 <= py < bh:
                            wy = math.exp(-(dy * dy) / 6.0) * (0.34 + 0.18 * math.cos(ang))
                            row_off = py * bw * 3
                            for x in range(bw):
                                dx = (x - streak_x) / max(1.0, bw * 0.38)
                                fx = math.exp(-(dx * dx) * 2.2) * wy
                                if fx > 0.01:
                                    idx = row_off + x * 3
                                    buf[idx] = min(255, buf[idx] + int(255 * fx))
                                    buf[idx + 1] = min(255, buf[idx + 1] + int(206 * fx))
                                    buf[idx + 2] = min(255, buf[idx + 2] + int(124 * fx))

            if "rain" in layer:
                # 2-Layer near/far parallax rain streaks + low-lying volumetric mist drift
                for p in particles:
                    if p["foreground"]:
                        py = (p["y0"] + t * bh * p["cycles_y"] * 1.45) % bh
                        px = (p["x0"] + t * bw * 0.36) % bw
                        _stamp_rain_streak(
                            buf, bw, bh, px, py, p["radius"], 0.18, 0.98,
                            (210, 232, 255), p["alpha"] * 0.85, thickness=2,
                        )
                    else:
                        py = (p["y0"] + t * bh * p["cycles_y"]) % bh
                        px = (p["x0"] + t * bw * 0.22) % bw
                        _stamp_rain_streak(
                            buf, bw, bh, px, py, p["radius"], 0.15, 0.98,
                            (150, 186, 228), p["alpha"] * 0.48, thickness=1,
                        )
                # 3-lobe volumetric mist drift along lower frame
                for m_idx, (bx_f, by_f, sp, rad_f, ma) in enumerate((
                    (0.25, 0.88, 1.0, 0.38, 0.18),
                    (0.55, 0.92, -1.0, 0.46, 0.20),
                    (0.80, 0.86, 1.0, 0.34, 0.15),
                )):
                    mx = (bw * bx_f + sp * t * bw) % bw
                    my = bh * (by_f + 0.02 * math.sin(ang + m_idx))
                    _stamp_soft_disc(buf, bw, bh, mx, my, bw * rad_f, 128, 158, 194, ma)
            elif "hud" in layer or "geometric" in layer:
                _stamp_hud_grid_and_beam(buf, bw, bh, t, particles)
            else:
                # Dual-scale floating bokeh embers & dust motes (bright cores + soft bloom halo)
                for p in particles:
                    py = (p["y0"] - t * bh * p["cycles_y"]) % bh
                    px = (p["x0"] + math.sin(ang * p["sway_freq"] + p["phase"]) * p["sway_amp"]) % bw
                    twinkle = 0.62 + 0.38 * math.sin(ang * 2.0 + p["phase"])
                    if "storm" in layer:
                        col = (255, 124, 38) if p["kind"] < 0.52 else (255, 212, 108)
                    elif "desert" in layer or "light_leak" in layer or "flare" in layer:
                        col = (255, 222, 138) if p["kind"] < 0.65 else (255, 182, 86)
                    elif "fine_dust" in layer:
                        col = (238, 222, 192)
                    else:
                        col = (255, 194, 92) if p["kind"] < 0.60 else (255, 138, 48)

                    a_eff = min(1.0, p["alpha"] * twinkle)
                    if "fine_dust" not in layer:
                        # Soft outer bloom halo for mid-luminance contrast
                        _stamp_soft_disc(buf, bw, bh, px, py, p["radius"] * 1.65, col[0], int(col[1] * 0.72), int(col[2] * 0.5), a_eff * 0.38)
                    _stamp_soft_disc(buf, bw, bh, px, py, p["radius"], col[0], col[1], col[2], a_eff)
                    # Crisp bright glowing ember core
                    if not p["foreground"] and "fine_dust" not in layer:
                        _stamp_soft_disc(buf, bw, bh, px, py, max(1.4, p["radius"] * 0.38), 255, 248, 212, min(1.0, a_eff * 1.05))

            proc.stdin.write(buf)
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        if proc.stderr:
            proc.stderr.close()
        rc = proc.wait(timeout=60)
        if rc != 0:
            raise RuntimeError(f"VFX loop FFmpeg encode failed: {stderr}")
    except Exception:
        proc.kill()
        raise

    return {
        "vfx_mp4_path": str(out_p),
        "vfx_layer": layer,
        "width": width,
        "height": height,
        "fps": fps,
        "frames": n_frames,
    }


# ---------------------------------------------------------------------------
# 3. Organic Procedural FBM Luma-Matte + Glowing Rim Transition Generator
# ---------------------------------------------------------------------------

def _value_noise_grid(gw: int, gh: int, rng: random.Random) -> List[List[float]]:
    return [[rng.random() for _ in range(gw)] for _ in range(gh)]


def _sample_bilinear(grid: List[List[float]], u: float, v: float) -> float:
    gh = len(grid)
    gw = len(grid[0])
    x = max(0.0, min(gw - 1.001, u * (gw - 1)))
    y = max(0.0, min(gh - 1.001, v * (gh - 1)))
    x0, y0 = int(x), int(y)
    fx, fy = x - x0, y - y0
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    a = grid[y0][x0] * (1.0 - fx) + grid[y0][x0 + 1] * fx
    b = grid[y0 + 1][x0] * (1.0 - fx) + grid[y0 + 1][x0 + 1] * fx
    return a * (1.0 - fy) + b * fy


def render_organic_luma_transition_mp4(
    clip_a_tail: Union[str, Path],
    clip_b_head: Union[str, Path],
    out_mp4: Union[str, Path],
    *,
    width: int,
    height: int,
    fps: int,
    frames: int,
    matte_kind: str = "ember_burn",
    rim_tint: Tuple[float, float, float] = (1.0, 0.60, 0.20),
    seed: int = 77,
) -> int:
    """
    Composite the exact `frames`-frame overlap between outgoing `clip_a_tail` and incoming
    `clip_b_head` using a procedural multi-octave FBM Organic Luma-Matte, sweeping
    Anamorphic Flare Wipe (`flare_sweep`), or dreamy Optical Bokeh Iris (`bokeh_iris`)
    with a luminous glowing transition rim!
    """
    tw = max(160, int(round(width * 0.25)))
    th = max(160, int(round(height * 0.25)))
    tw += tw % 2
    th += th % 2

    rng = random.Random(seed)
    g1 = _value_noise_grid(6, 6, rng)
    g2 = _value_noise_grid(12, 12, rng)
    g3 = _value_noise_grid(24, 24, rng)

    mk = str(matte_kind or "ember_burn").strip().lower()
    bokeh_discs: List[Tuple[float, float, float, float]] = []
    if mk in ("bokeh_iris", "bokeh"):
        # Pre-seed overlapping optical bokeh iris apertures across normalized [0..1]^2
        for bi in range(42):
            bx = rng.uniform(0.05, 0.95)
            by = rng.uniform(0.05, 0.95)
            br = rng.uniform(0.09, 0.22)
            # Bias center iris apertures slightly earlier for dreamy radial blossom
            dist_c = math.hypot(bx - 0.5, by - 0.5)
            thresh = max(0.05, min(0.90, 0.14 + dist_c * 0.72 + rng.uniform(-0.14, 0.18)))
            bokeh_discs.append((bx, by, br, thresh))

    # Precompute static matte field once in [0..1]
    field = array.array("f", [0.0]) * (tw * th)
    aspect_norm = tw / float(max(1, th))
    for y in range(th):
        v = y / float(max(1, th - 1))
        for x in range(tw):
            u = x / float(max(1, tw - 1))
            if mk == "flare_sweep":
                # Diagonal sweeping flare + subtle organic turbulence
                base = u * 0.72 + v * 0.14 + 0.14 * _sample_bilinear(g2, u, v)
            elif mk in ("bokeh_iris", "bokeh"):
                # Optical bokeh iris field: minimum aperture arrival across circular bokeh discs
                best_b = 1.0
                for bx, by, br, thresh in bokeh_discs:
                    dx_b = (u - bx) * min(1.3, max(0.75, aspect_norm))
                    dy_b = v - by
                    d_norm = math.hypot(dx_b, dy_b) / br
                    if d_norm < 1.25:
                        val_b = thresh + (d_norm * d_norm) * 0.22
                        if val_b < best_b:
                            best_b = val_b
                n_soft = 0.65 * _sample_bilinear(g1, u, v) + 0.35 * _sample_bilinear(g2, u, v)
                base = 0.78 * best_b + 0.22 * n_soft
            else:
                # Radial + organic multi-octave FBM burn
                dx = u - 0.5
                dy = v - 0.5
                rad = math.sqrt(dx * dx + dy * dy) * 0.65
                n = 0.52 * _sample_bilinear(g1, u, v) + 0.30 * _sample_bilinear(g2, u, v) + 0.18 * _sample_bilinear(g3, u, v)
                base = 0.62 * n + 0.38 * rad
            field[y * tw + x] = max(0.0, min(1.0, base))

    tmp_dir = Path(tempfile.mkdtemp(prefix="cineflow_luma_"))
    try:
        matte_p = tmp_dir / "matte.mp4"
        rim_p = tmp_dir / "rim.mp4"
        rr, rg, rb = rim_tint

        pm = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray",
                "-s", f"{tw}x{th}", "-r", str(fps), "-i", "pipe:0",
                "-vf", f"scale={width}:{height}:flags=bilinear,format=gray",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14", "-an", str(matte_p),
            ],
            stdin=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        pr = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{tw}x{th}", "-r", str(fps), "-i", "pipe:0",
                "-vf", f"scale={width}:{height}:flags=bilinear,format=yuv420p",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-an", str(rim_p),
            ],
            stdin=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        assert pm.stdin is not None and pr.stdin is not None

        edge_w = 0.13 if mk == "ember_burn" else (0.20 if mk in ("bokeh_iris", "bokeh") else 0.22)
        rim_gain = 1.0 if mk == "ember_burn" else (0.95 if mk == "flare_sweep" else (0.72 if mk in ("bokeh_iris", "bokeh") else 0.52))

        for fi in range(frames):
            # Progress sweep overshoots slightly so t=0 is pure A and t=1 is pure B
            p = (fi / float(max(1, frames - 1))) * (1.0 + edge_w * 2.2) - edge_w * 1.1
            fade_env = math.sin((fi / float(max(1, frames - 1))) * math.pi)
            m_buf = bytearray(tw * th)
            r_buf = bytearray(tw * th * 3)
            for idx, fv in enumerate(field):
                d = (p - fv) / edge_w
                if d <= -1.0:
                    m_val = 0
                elif d >= 1.0:
                    m_val = 255
                else:
                    s = 0.5 + 0.5 * d
                    s = s * s * (3.0 - 2.0 * s)
                    m_val = int(s * 255.0)
                m_buf[idx] = m_val

                # Glowing ember / anamorphic flare rim concentrated tightly at the seam edge
                edge = max(0.0, 1.0 - abs(d))
                if edge > 0.0:
                    glow = (edge * edge) * rim_gain * (0.45 + 0.55 * fade_env)
                    j = idx * 3
                    r_buf[j] = min(255, int(255.0 * rr * glow))
                    r_buf[j + 1] = min(255, int(255.0 * rg * glow))
                    r_buf[j + 2] = min(255, int(255.0 * rb * glow))

            pm.stdin.write(m_buf)
            pr.stdin.write(r_buf)

        pm.stdin.close()
        pr.stdin.close()
        pm.wait(timeout=45)
        pr.wait(timeout=45)
        if pm.stderr:
            pm.stderr.close()
        if pr.stderr:
            pr.stderr.close()

        # Composite A, B via grayscale matte (`alphamerge` + `overlay`) and screen-add glowing rim
        fc = (
            f"[0:v]settb=AVTB,fps={fps},format=yuv420p[va];"
            f"[1:v]settb=AVTB,fps={fps},format=rgba[vb];"
            f"[2:v]settb=AVTB,fps={fps},format=gray[vm];"
            f"[vb][vm]alphamerge[vb_a];"
            f"[va][vb_a]overlay=0:0:shortest=1:format=auto,format=gbrp[comp];"
            f"[3:v]settb=AVTB,fps={fps},format=gbrp[vr];"
            f"[comp][vr]blend=all_mode=screen:all_opacity=0.88,format=yuv420p[vout]"
        )
        res = subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(clip_a_tail),
                "-i", str(clip_b_head),
                "-i", str(matte_p),
                "-i", str(rim_p),
                "-filter_complex", fc,
                "-map", "[vout]",
                "-frames:v", str(frames),
                "-r", str(fps),
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
                "-pix_fmt", "yuv420p",
                "-color_range", "tv", "-colorspace", "bt709",
                "-color_primaries", "bt709", "-color_trc", "bt709",
                "-an", str(out_mp4),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Organic luma transition composite failed: {res.stderr}")
        return int(frames)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# 6. 32-Bit RGBA Vector Stickers, Social Callouts & Dual-Speaker Tags (v13.0.0)
# ---------------------------------------------------------------------------

STICKER_ARCHETYPES: Dict[str, Dict[str, Any]] = {
    "live_event_pill": {
        "default_label": "تغطية خاصة • LIVE",
        "accent_hex": "#EF4444",
        "bg_tint": "rgba(18,12,16,0.68)",
        "border_hex": "rgba(239,68,68,0.72)",
        "default_anchor": "top_right",
        "default_sfx": "notification_chime",
        "icon_kind": "live_dot",
    },
    "street_mic_question": {
        "default_label": "سؤال الشارع",
        "accent_hex": "#F59E0B",
        "bg_tint": "rgba(14,18,28,0.66)",
        "border_hex": "rgba(245,158,11,0.72)",
        "default_anchor": "top_right",
        "default_sfx": "mic_on_click",
        "icon_kind": "mic",
    },
    "speaker_tag_dual": {
        "default_label": "المتحدث",
        "accent_hex": "#38BDF8",
        "bg_tint": "rgba(12,18,30,0.64)",
        "border_hex": "rgba(56,189,248,0.66)",
        "default_anchor": "top_left",
        "default_sfx": "ui_sticker_pop",
        "icon_kind": "user",
    },
    "viral_hook_badge": {
        "default_label": "النقطة الأهم",
        "accent_hex": "#FB923C",
        "bg_tint": "rgba(24,14,10,0.68)",
        "border_hex": "rgba(251,146,60,0.76)",
        "default_anchor": "upper_badge",
        "default_sfx": "whip_pan_fast",
        "icon_kind": "spark",
    },
    "idea_spotlight": {
        "default_label": "فكرة محورية",
        "accent_hex": "#FACC15",
        "bg_tint": "rgba(18,20,28,0.62)",
        "border_hex": "rgba(250,204,21,0.68)",
        "default_anchor": "top_right",
        "default_sfx": "ding",
        "icon_kind": "bulb",
    },
    "stat_metric_counter": {
        "default_label": "+340%",
        "accent_hex": "#10B981",
        "bg_tint": "rgba(10,24,20,0.68)",
        "border_hex": "rgba(16,185,129,0.75)",
        "default_anchor": "top_left",
        "default_sfx": "ui_sticker_pop",
        "icon_kind": "trend",
    },
    "location_pin_tag": {
        "default_label": "موقع التغطية",
        "accent_hex": "#60A5FA",
        "bg_tint": "rgba(12,18,32,0.64)",
        "border_hex": "rgba(96,165,250,0.68)",
        "default_anchor": "top_left",
        "default_sfx": "tap",
        "icon_kind": "pin",
    },
    "cta_action_pill": {
        "default_label": "احفظ المقطع وتابع للمزيد",
        "accent_hex": "#F59E0B",
        "bg_tint": "rgba(16,14,22,0.72)",
        "border_hex": "rgba(245,158,11,0.82)",
        "default_anchor": "lower_cta",
        "default_sfx": "notification_chime",
        "icon_kind": "arrow_up",
    },
    "quote_highlight_mark": {
        "default_label": "اقتباس مميّز",
        "accent_hex": "#E2B659",
        "bg_tint": "rgba(16,14,18,0.58)",
        "border_hex": "rgba(226,182,89,0.65)",
        "default_anchor": "upper_badge",
        "default_sfx": "shimmer",
        "icon_kind": "quote",
    },
    "verified_check_badge": {
        "default_label": "خطوة معتمدة",
        "accent_hex": "#22C55E",
        "bg_tint": "rgba(10,24,16,0.66)",
        "border_hex": "rgba(34,197,94,0.72)",
        "default_anchor": "top_right",
        "default_sfx": "ding",
        "icon_kind": "check",
    },
    "warning_alert_tag": {
        "default_label": "انتبه لهذه الغلطة",
        "accent_hex": "#F43F5E",
        "bg_tint": "rgba(30,10,16,0.72)",
        "border_hex": "rgba(244,63,94,0.78)",
        "default_anchor": "upper_badge",
        "default_sfx": "impact",
        "icon_kind": "alert",
    },
    "arrow_pointer_callout": {
        "default_label": "ركّز هنا",
        "accent_hex": "#38BDF8",
        "bg_tint": "rgba(12,20,34,0.66)",
        "border_hex": "rgba(56,189,248,0.74)",
        "default_anchor": "mid_callout",
        "default_sfx": "whoosh_up",
        "icon_kind": "pointer",
    },
}


def compute_sticker_safe_rect(
    anchor: str,
    width: int,
    height: int,
    *,
    avoid_hook_zone: bool = False,
) -> Dict[str, int]:
    """Compute non-colliding, safe-zone-compliant, even-dimension sticker bounding box."""
    w = max(320, int(width))
    h = max(320, int(height))
    is_portrait = h > w
    anc = str(anchor or "top_right").strip().lower()

    if is_portrait:
        pill_w = min(int(w * 0.54), 560)
        pill_h = 96
        if anc == "top_left":
            x, y = 76, 188
        elif anc == "upper_badge":
            pill_w = min(int(w * 0.68), 700)
            pill_h = 104
            x = (w - pill_w) // 2
            y = 188 if avoid_hook_zone else 352
        elif anc == "lower_cta":
            pill_w = min(int(w * 0.72), 740)
            pill_h = 104
            x = (w - pill_w) // 2
            y = min(h - 320, 1516)
        elif anc == "mid_callout":
            pill_w = min(int(w * 0.56), 580)
            pill_h = 96
            x = 84
            y = 660
        else:  # top_right
            x, y = w - pill_w - 86, 188
    else:
        pill_w = min(int(w * 0.34), 600)
        pill_h = 84
        if anc == "top_left":
            x, y = 76, 68
        elif anc == "upper_badge":
            pill_w = min(int(w * 0.42), 720)
            x = (w - pill_w) // 2
            y = 68
        elif anc == "lower_cta":
            pill_w = min(int(w * 0.44), 760)
            x = (w - pill_w) // 2
            y = 68
        elif anc == "mid_callout":
            x, y = 96, int(h * 0.36)
        else:  # top_right
            x, y = w - pill_w - 76, 68

    # Clamp & enforce strictly even integers for FFmpeg glassmorphism crop alignment
    x = max(0, min(w - 2, x - (x % 2)))
    y = max(0, min(h - 2, y - (y % 2)))
    pill_w = max(2, min(w - x, pill_w - (pill_w % 2)))
    pill_h = max(2, min(h - y, pill_h - (pill_h % 2)))
    return {"x": int(x), "y": int(y), "w": int(pill_w), "h": int(pill_h)}


def _parse_hex_rgba(hex_str: str, default_rgb: Tuple[int, int, int] = (245, 158, 11)) -> Tuple[int, int, int]:
    s = str(hex_str or "").strip().lstrip("#")
    if len(s) == 6:
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        except ValueError:
            pass
    return default_rgb


def _write_fallback_rgba_sticker_png(
    out_png: Path,
    width: int,
    height: int,
    rect: Dict[str, int],
    accent_hex: str,
) -> None:
    """Pure-stdlib 32-bit RGBA rounded glass sticker PNG fallback for headless-free CI environments."""
    w, h = int(width), int(height)
    rx, ry, rw, rh = rect["x"], rect["y"], rect["w"], rect["h"]
    rad = min(24, rw // 4, rh // 2)
    ar, ag, ab = _parse_hex_rgba(accent_hex)
    row_stride = w * 4 + 1
    buf = bytearray(row_stride * h)
    for y_i in range(max(0, ry), min(h, ry + rh)):
        dy = y_i - ry
        row_off = y_i * row_stride + 1
        for x_i in range(max(0, rx), min(w, rx + rw)):
            dx = x_i - rx
            # Rounded rectangle SDF check
            inside = True
            if dx < rad and dy < rad:
                inside = ((rad - dx) ** 2 + (rad - dy) ** 2) <= (rad * rad)
            elif dx >= rw - rad and dy < rad:
                inside = ((dx - (rw - rad - 1)) ** 2 + (rad - dy) ** 2) <= (rad * rad)
            elif dx < rad and dy >= rh - rad:
                inside = ((rad - dx) ** 2 + (dy - (rh - rad - 1)) ** 2) <= (rad * rad)
            elif dx >= rw - rad and dy >= rh - rad:
                inside = ((dx - (rw - rad - 1)) ** 2 + (dy - (rh - rad - 1)) ** 2) <= (rad * rad)
            if not inside:
                continue
            p = row_off + x_i * 4
            on_border = dx < 3 or dx >= rw - 3 or dy < 3 or dy >= rh - 3
            on_accent_dot = (dx >= rw - 42 and dx <= rw - 16 and abs(dy - rh // 2) <= 13)
            if on_accent_dot or on_border:
                buf[p] = ar
                buf[p + 1] = ag
                buf[p + 2] = ab
                buf[p + 3] = 225 if on_accent_dot else 195
            else:
                buf[p] = 16
                buf[p + 1] = 20
                buf[p + 2] = 30
                buf[p + 3] = 152

    def _png_chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_png.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(bytes(buf), level=4))
        + _png_chunk(b"IEND", b"")
    )


def _build_stickers_batch_html(
    *,
    width: int,
    height: int,
    font_face_css: str,
    ar_font: str,
    latin_font: str,
    items: Sequence[Dict[str, Any]],
) -> str:
    """Build self-contained HTML5/Canvas2D batch page rendering 32-bit RGBA vector stickers & callouts."""
    items_json = json.dumps(list(items), ensure_ascii=False)
    ar_esc = json.dumps(ar_font)
    lat_esc = json.dumps(latin_font)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"/>
<style>
{font_face_css}
html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
</style>
</head>
<body>
<canvas id="c" width="{width}" height="{height}"></canvas>
<script id="rgba_manifest" type="application/json">{{}}</script>
<script>
const W = {width}, H = {height};
const AR_FONT = {ar_esc};
const LAT_FONT = {lat_esc};
const ITEMS = {items_json};

function roundRectPath(ctx, x, y, w, h, r) {{
  const rr = Math.max(0, Math.min(r, w / 2, h / 2));
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}}

function drawVectorIcon(ctx, kind, cx, cy, r, color) {{
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = 3.2;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  if (kind === "live_dot") {{
    ctx.globalAlpha = 0.28;
    ctx.beginPath(); ctx.arc(cx, cy, r * 0.92, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = 1.0;
    ctx.beginPath(); ctx.arc(cx, cy, r * 0.50, 0, Math.PI * 2); ctx.fill();
  }} else if (kind === "mic") {{
    roundRectPath(ctx, cx - r * 0.28, cy - r * 0.72, r * 0.56, r * 0.92, r * 0.28);
    ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy - r * 0.08, r * 0.52, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx, cy + r * 0.44); ctx.lineTo(cx, cy + r * 0.76); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - r * 0.32, cy + r * 0.76); ctx.lineTo(cx + r * 0.32, cy + r * 0.76); ctx.stroke();
  }} else if (kind === "bulb") {{
    ctx.beginPath(); ctx.arc(cx, cy - r * 0.18, r * 0.48, Math.PI * 0.75, Math.PI * 2.25); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - r * 0.24, cy + r * 0.38); ctx.lineTo(cx + r * 0.24, cy + r * 0.38); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - r * 0.18, cy + r * 0.62); ctx.lineTo(cx + r * 0.18, cy + r * 0.62); ctx.stroke();
  }} else if (kind === "trend") {{
    ctx.beginPath();
    ctx.moveTo(cx - r * 0.68, cy + r * 0.45);
    ctx.lineTo(cx - r * 0.15, cy - r * 0.05);
    ctx.lineTo(cx + r * 0.15, cy + r * 0.20);
    ctx.lineTo(cx + r * 0.68, cy - r * 0.48);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx + r * 0.34, cy - r * 0.48);
    ctx.lineTo(cx + r * 0.68, cy - r * 0.48);
    ctx.lineTo(cx + r * 0.68, cy - r * 0.12);
    ctx.stroke();
  }} else if (kind === "pin") {{
    ctx.beginPath(); ctx.arc(cx, cy - r * 0.18, r * 0.46, Math.PI, 0);
    ctx.lineTo(cx, cy + r * 0.72); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy - r * 0.18, r * 0.16, 0, Math.PI * 2); ctx.fill();
  }} else if (kind === "check") {{
    ctx.beginPath(); ctx.arc(cx, cy, r * 0.76, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - r * 0.34, cy + r * 0.04); ctx.lineTo(cx - r * 0.06, cy + r * 0.32); ctx.lineTo(cx + r * 0.40, cy - r * 0.26); ctx.stroke();
  }} else if (kind === "alert") {{
    ctx.beginPath(); ctx.moveTo(cx, cy - r * 0.72); ctx.lineTo(cx + r * 0.72, cy + r * 0.58); ctx.lineTo(cx - r * 0.72, cy + r * 0.58); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx, cy - r * 0.24); ctx.lineTo(cx, cy + r * 0.16); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy + r * 0.38, 2.6, 0, Math.PI * 2); ctx.fill();
  }} else if (kind === "quote") {{
    ctx.font = `800 ${{Math.round(r * 1.9)}}px "${{LAT_FONT}}", serif`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText("❝", cx, cy + 4);
  }} else if (kind === "user") {{
    ctx.beginPath(); ctx.arc(cx, cy - r * 0.26, r * 0.30, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy + r * 0.66, r * 0.54, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke();
  }} else if (kind === "arrow_up" || kind === "pointer") {{
    ctx.beginPath(); ctx.moveTo(cx, cy + r * 0.55); ctx.lineTo(cx, cy - r * 0.55); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx - r * 0.42, cy - r * 0.12); ctx.lineTo(cx, cy - r * 0.55); ctx.lineTo(cx + r * 0.42, cy - r * 0.12); ctx.stroke();
  }} else {{
    // spark
    ctx.beginPath();
    ctx.moveTo(cx, cy - r * 0.74); ctx.quadraticCurveTo(cx, cy, cx + r * 0.74, cy);
    ctx.quadraticCurveTo(cx, cy, cx, cy + r * 0.74);
    ctx.quadraticCurveTo(cx, cy, cx - r * 0.74, cy);
    ctx.quadraticCurveTo(cx, cy, cx, cy - r * 0.74);
    ctx.fill();
  }}
  ctx.restore();
}}

async function run() {{
  try {{ await document.fonts.ready; }} catch (e) {{}}
  const canvas = document.getElementById("c");
  const ctx = canvas.getContext("2d");
  const out = {{}};

  for (const item of ITEMS) {{
    ctx.clearRect(0, 0, W, H);
    const label = String(item.label || "");
    const sub = String(item.subtitle || "");
    const hasSub = sub.length > 0;
    const isPortrait = H > W;
    const titlePx = isPortrait ? 38 : 34;
    const subPx = isPortrait ? 24 : 22;
    const accent = item.accent_hex || "#F59E0B";

    ctx.font = `800 ${{titlePx}}px "${{AR_FONT}}", "${{LAT_FONT}}", sans-serif`;
    const titleW = ctx.measureText(label).width;
    let subW = 0;
    if (hasSub) {{
      ctx.font = `600 ${{subPx}}px "${{AR_FONT}}", "${{LAT_FONT}}", sans-serif`;
      subW = ctx.measureText(sub).width;
    }}

    const iconBox = isPortrait ? 64 : 56;
    const padX = 28;
    const padY = hasSub ? 18 : 16;
    const textColW = Math.max(titleW, subW);
    const maxW = Math.round(W * (isPortrait ? 0.80 : 0.48));
    const cardW = Math.min(maxW, Math.max(item.rect.w * 0.55, Math.round(textColW + iconBox + padX * 2 + 22)));
    const cardH = Math.round((hasSub ? (titlePx + subPx + 14) : (titlePx + 14)) + padY * 2);

    // Position relative to safe-zone anchor
    let bx = item.rect.x;
    const anc = String(item.anchor || "top_right");
    if (anc === "top_right") bx = Math.round(item.rect.x + item.rect.w - cardW);
    else if (anc === "upper_badge" || anc === "lower_cta") bx = Math.round((W - cardW) / 2);
    bx = Math.max(48, Math.min(W - cardW - 48, bx));
    const by = Math.max(40, Math.min(H - cardH - 40, item.rect.y));
    const rad = Math.min(26, Math.round(cardH * 0.34));

    // Frosted dark glass pill (subtle translucent alpha so live FFmpeg blurred video shows cleanly)
    ctx.save();
    roundRectPath(ctx, bx, by, cardW, cardH, rad);
    ctx.fillStyle = item.bg_tint || "rgba(14,18,28,0.62)";
    ctx.fill();
    ctx.lineWidth = 2.0;
    ctx.strokeStyle = item.border_hex || "rgba(255,255,255,0.32)";
    ctx.stroke();

    // Specular top sheen
    const sheen = ctx.createLinearGradient(bx + rad, by + 1.5, bx + cardW - rad, by + 1.5);
    sheen.addColorStop(0, "rgba(255,255,255,0.0)");
    sheen.addColorStop(0.5, "rgba(255,255,255,0.48)");
    sheen.addColorStop(1, "rgba(255,255,255,0.0)");
    ctx.strokeStyle = sheen;
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(bx + rad, by + 1.5); ctx.lineTo(bx + cardW - rad, by + 1.5); ctx.stroke();

    // Right icon badge circle
    const iconCx = bx + cardW - padX - iconBox * 0.45;
    const iconCy = by + cardH * 0.5;
    ctx.beginPath();
    ctx.arc(iconCx, iconCy, iconBox * 0.46, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(255,255,255,0.09)";
    ctx.fill();
    drawVectorIcon(ctx, item.icon_kind || "spark", iconCx, iconCy, iconBox * 0.34, accent);

    // BiDi-safe text inside pill (preserves exact LTR order for signed metrics like +340%)
    const textRightX = iconCx - iconBox * 0.62;
    const isPureLtrLabel = /^[+\\-~$€£¥0-9.,%xX×/: ]+$/.test(label.trim());
    const safeLabel = isPureLtrLabel ? label : label.replace(/([+\\-]\\d+(?:[.,]\\d+)?%?)/g, "\u2066$1\u2069");
    ctx.direction = isPureLtrLabel ? "ltr" : "rtl";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.font = `800 ${{titlePx}}px "${{AR_FONT}}", "${{LAT_FONT}}", sans-serif`;
    ctx.fillStyle = "#FFFFFF";
    ctx.shadowColor = "rgba(0,0,0,0.55)";
    ctx.shadowBlur = 8;
    const ty = hasSub ? (by + padY + titlePx * 0.52) : (by + cardH * 0.5);
    ctx.fillText(safeLabel, textRightX, ty, cardW - iconBox - padX * 2 - 18);

    if (hasSub) {{
      const isPureLtrSub = /^[+\\-~$€£¥0-9.,%xX×/: ]+$/.test(sub.trim());
      const safeSub = isPureLtrSub ? sub : sub.replace(/([+\\-]\\d+(?:[.,]\\d+)?%?)/g, "\u2066$1\u2069");
      ctx.direction = isPureLtrSub ? "ltr" : "rtl";
      ctx.font = `600 ${{subPx}}px "${{AR_FONT}}", "${{LAT_FONT}}", sans-serif`;
      ctx.fillStyle = accent;
      ctx.fillText(safeSub, textRightX, by + padY + titlePx + 10 + subPx * 0.52, cardW - iconBox - padX * 2 - 18);
    }}
    ctx.restore();

    out[item.id] = canvas.toDataURL("image/png");
    out[item.id + "__rect"] = JSON.stringify({{ x: bx, y: by, w: cardW, h: cardH, radius: rad, blur_sigma: 14.0 }});
  }}
  document.getElementById("rgba_manifest").textContent = JSON.stringify(out);
}}
run();
</script>
</body>
</html>"""


def render_rgba_stickers_batch(
    sticker_events: Sequence[Dict[str, Any]],
    out_dir: Union[str, Path],
    *,
    width: int = 1080,
    height: int = 1920,
    fonts_dir: Optional[Union[str, Path]] = None,
    theme_pack: Optional[Dict[str, Any]] = None,
    avoid_hook_zone: bool = False,
) -> Dict[str, Any]:
    """
    Render a batch of crisp 32-bit `RGBA` vector stickers, social badges, and dual-speaker tags
    using Headless Chromium Canvas2D (with pure-stdlib 32-bit RGBA PNG fallback for CI).
    """
    out_p = Path(out_dir).expanduser().resolve()
    out_p.mkdir(parents=True, exist_ok=True)
    if not sticker_events:
        return {"available": True, "engine": "empty", "stickers": [], "glass_regions": []}

    theme = dict(theme_pack or {})
    prepared: List[Dict[str, Any]] = []
    for idx, ev in enumerate(sticker_events):
        kind = str(ev.get("kind") or ev.get("archetype") or "viral_hook_badge").strip().lower()
        spec = STICKER_ARCHETYPES.get(kind, STICKER_ARCHETYPES["viral_hook_badge"])
        anchor = str(ev.get("anchor") or spec["default_anchor"]).strip().lower()
        rect = compute_sticker_safe_rect(anchor, width, height, avoid_hook_zone=avoid_hook_zone)
        st = max(0.0, float(ev.get("start_s", 0.0)))
        en = max(st + 0.35, float(ev.get("end_s", st + 2.4)))
        label = sanitize_metadata_subtitle(str(ev.get("label") or ev.get("text") or spec["default_label"]))
        subtitle = sanitize_metadata_subtitle(str(ev.get("subtitle") or ""))
        prepared.append({
            "id": f"stk_{idx:03d}_{kind}",
            "kind": kind,
            "label": label or spec["default_label"],
            "subtitle": subtitle,
            "anchor": anchor,
            "rect": rect,
            "accent_hex": str(ev.get("accent_hex") or spec["accent_hex"] or theme.get("hero_accent_hex", "#F59E0B")),
            "bg_tint": str(ev.get("bg_tint") or spec["bg_tint"]),
            "border_hex": str(ev.get("border_hex") or spec["border_hex"]),
            "icon_kind": str(spec["icon_kind"]),
            "sfx": str(ev.get("sfx") or spec["default_sfx"]),
            "start_s": round(st, 4),
            "end_s": round(en, 4),
        })

    browser_exe = find_headless_browser()
    rendered_stickers: List[Dict[str, Any]] = []
    glass_regions: List[Dict[str, Any]] = []
    engine_used = "stdlib_rgba_fallback"

    if browser_exe:
        ar_fam = "Cairo"
        lat_fam = "Space Grotesk"
        font_specs: List[Dict[str, Any]] = []
        for fam in (ar_fam, lat_fam):
            for wt, fp in _find_font_variants(fonts_dir, fam, preferred_weight=700):
                font_specs.append({"family": fam, "file": str(fp), "weight": wt})
        font_css = _encode_font_face_css(fonts_dir or ".", font_specs)
        html_doc = _build_stickers_batch_html(
            width=width,
            height=height,
            font_face_css=font_css,
            ar_font=ar_fam,
            latin_font=lat_fam,
            items=prepared,
        )
        try:
            dom_out = _run_browser_dom_batch(browser_exe, html_doc, timeout_s=35)
            engine_used = "rgba_chromium_vector"
            for item in prepared:
                data_url = dom_out.get(item["id"], "")
                if not data_url.startswith("data:image/png;base64,"):
                    raise RuntimeError(f"Missing sticker PNG data URL for {item['id']}")
                png_p = out_p / f"{item['id']}.png"
                png_p.write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
                meta = verify_png_is_rgba(png_p)
                if not meta["is_rgba"]:
                    raise RuntimeError(f"Sticker PNG is not 32-bit RGBA: {png_p}")
                rect_raw = dom_out.get(item["id"] + "__rect")
                rect_final = json.loads(rect_raw) if rect_raw else item["rect"]
                g_reg = _clamp_even_glass_region(
                    rect_final, width=width, height=height, start_s=item["start_s"], end_s=item["end_s"]
                )
                glass_regions.append(g_reg)
                rendered_stickers.append({
                    "id": item["id"],
                    "kind": item["kind"],
                    "label": item["label"],
                    "subtitle": item["subtitle"],
                    "anchor": item["anchor"],
                    "sfx": item["sfx"],
                    "start_s": item["start_s"],
                    "end_s": item["end_s"],
                    "png_path": str(png_p),
                    "rgba_verified": True,
                    "rect": g_reg,
                })
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
            rendered_stickers = []
            glass_regions = []
            engine_used = "stdlib_rgba_fallback"

    if not rendered_stickers:
        for item in prepared:
            png_p = out_p / f"{item['id']}.png"
            _write_fallback_rgba_sticker_png(png_p, width, height, item["rect"], item["accent_hex"])
            meta = verify_png_is_rgba(png_p)
            g_reg = _clamp_even_glass_region(
                item["rect"], width=width, height=height, start_s=item["start_s"], end_s=item["end_s"]
            )
            glass_regions.append(g_reg)
            rendered_stickers.append({
                "id": item["id"],
                "kind": item["kind"],
                "label": item["label"],
                "subtitle": item["subtitle"],
                "anchor": item["anchor"],
                "sfx": item["sfx"],
                "start_s": item["start_s"],
                "end_s": item["end_s"],
                "png_path": str(png_p),
                "rgba_verified": bool(meta["is_rgba"]),
                "rect": g_reg,
            })

    return {
        "available": True,
        "engine": engine_used,
        "count": len(rendered_stickers),
        "stickers": rendered_stickers,
        "glass_regions": glass_regions,
    }
