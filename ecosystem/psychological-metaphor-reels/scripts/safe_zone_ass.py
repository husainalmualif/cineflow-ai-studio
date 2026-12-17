#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pure-RTL Safe-Zone ASS & SRT Subtitle Generator + Pixel-Rendered Bounding Box Auditor.

Enforces:
- Universal 1080x1920 Safe Box: X in [60, 960], Y in [252, 1532]
- Text Box (~5% inner horizontal buffer): X in [105, 915] (max_width = 810), center X = 510
- Zones: Hook Y in [276, 560], Focal Y in [570, 1110], Burst Caption Y in [1130, 1480] (cap 1532),
  Tactical Center-Drop Y in [820, 1080]
- Strict typography floors: >= 104px burst captions, >= 118px hook titles (splits clauses instead of shrinking)
- Explicit `\\N` line breaks (1-3 words/line, <= 14 base chars/line, max 2 lines)
- Pure RTL `\\u202B...\\u202C` wrapping with zero mid-line color tag switching
- Font-specific guards: Aref Ruqaa `ة` ZWJ, TS Zunburk VF `-ين` auto-swap, em-dash `—` -> `·`
- Pixel-rendered bounding box audit via FFmpeg `libass` raw grayscale frame scan (pure stdlib)
"""

from __future__ import annotations

import os
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_catalog import (  # noqa: E402
    SAFE_ZONE_SPEC,
    get_domain,
    load_font_registry,
    resolve_font_asset,
    resolve_fonts_dir,
)

RLE = "\u202B"
PDF = "\u202C"
ZWJ = "\u200D"

_HARAKAT_STRIP_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u200C\u200D\u202B\u202C]")
_RIGHT_JOIN_ONLY = set("اأإآدذرزوؤةءٱ\u200D")
_AR_LETTER_RE = re.compile(r"[\u0621-\u064A]")
_YEH_NOON_END_RE = re.compile(r"ين$")
_MIDLINE_COLOR_RE = re.compile(r"\{\\[^}]*(?:\\c|\\1c|\\2c|\\3c|\\4c)[^}]*\}")

_ZUNBURK_SWAP_FALLBACKS = (
    ("Marhey", "Marhey", -1, "Marhey-Bold.ttf"),
    ("Lyon Arabic Display", "Lyon Arabic Display Bold", 0, "LyonArabic-DisplayBold.ttf"),
    ("Cairo", "Cairo", -1, "Cairo-Bold.ttf"),
)
_AR_NARROW_LETTERS = set("اأإآىلرزدذو")
_AR_WIDE_LETTERS = set("سشصضطظ")
# Empirically verified vertical ink-center bias at 156px (positive shifts pos DOWN, negative shifts UP)
_HOOK_2LINE_Y_SHIFT_156PX: Dict[str, float] = {
    "Alexandria-Black.ttf": 14.0,
    "Alexandria-Bold.ttf": 12.0,
    "ReemKufi-Bold.ttf": -7.0,
    "NotoKufiArabic-ExtraBold.ttf": -4.0,
    "NotoKufiArabic-Bold.ttf": -4.0,
    "Cairo-Black.ttf": -4.0,
    "Cairo-Bold.ttf": -4.0,
    "Lalezar-Regular.ttf": 15.0,
    "Changa-ExtraBold.ttf": 2.0,
    "Changa-Bold.ttf": 2.0,
    "TSZunburkVF-Black.ttf": 8.0,
    "Marhey-Bold.ttf": -12.0,
    "ArefRuqaa-Bold.ttf": 4.0,
}
_FONT_VMETRICS_CACHE: Dict[str, Dict[str, Any]] = {}


def ff_filter_escape(path: Union[str, Path]) -> str:
    """Escape a filesystem path for FFmpeg filter arguments on Windows/POSIX."""
    return str(path).replace("\\", "/").replace(":", "\\:")


def hex_to_ass_bgr(hex_color: str, alpha: int = 0) -> str:
    """Convert `#RRGGBB` to ASS `&HAABBGGRR` color literal."""
    clean = str(hex_color).strip().lstrip("#")
    if len(clean) != 6:
        raise ValueError(f"Expected #RRGGBB hex color, got {hex_color!r}")
    rr = int(clean[0:2], 16)
    gg = int(clean[2:4], 16)
    bb = int(clean[4:6], 16)
    return f"&H{alpha:02X}{bb:02X}{gg:02X}{rr:02X}"


def sanitize_em_dash(text: str) -> str:
    """Replace em-dash (`—`) with clean separator `·` across display fonts."""
    s = str(text or "").replace("\u2014", " · ").replace("—", " · ")
    return re.sub(r"\s{2,}", " ", s).strip()


def apply_aref_ruqaa_zwj_guard(text: str) -> str:
    """Insert ZWJ before `ة` when preceded by a connecting Arabic letter for Aref Ruqaa."""
    chars = list(str(text or ""))
    out: List[str] = []
    for i, ch in enumerate(chars):
        if ch == "ة" and i > 0:
            # Find previous base letter (skipping harakat)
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
    """Detect Arabic words ending in `-ين` (ignoring diacritics and punctuation)."""
    stripped = _HARAKAT_STRIP_RE.sub("", str(text or ""))
    words = re.findall(r"[\u0621-\u064A]+", stripped)
    return any(_YEH_NOON_END_RE.search(w) for w in words)


def _strip_marks(text: str) -> str:
    return _HARAKAT_STRIP_RE.sub("", str(text or ""))


def _read_font_vmetrics_and_ascii(font_path: Path) -> Dict[str, Any]:
    """Read SFNT vertical metrics (`head`, `hhea`, `OS/2`) and ASCII `cmap` coverage."""
    key = str(font_path)
    if key in _FONT_VMETRICS_CACHE:
        return _FONT_VMETRICS_CACHE[key]
    info: Dict[str, Any] = {"has_ascii_alpha": True, "y_bias_ratio": 0.0, "bbox_inflation": 1.0}
    if not font_path.exists():
        _FONT_VMETRICS_CACHE[key] = info
        return info
    try:
        data = font_path.read_bytes()
        _, nt = struct.unpack(">IH", data[:6])
        tabs: Dict[str, Tuple[int, int]] = {}
        for i in range(nt):
            off = 12 + i * 16
            if off + 16 > len(data):
                break
            tag = data[off : off + 4].decode("latin1", errors="replace")
            _, toff, tlen = struct.unpack(">III", data[off + 4 : off + 16])
            tabs[tag] = (toff, tlen)
        if "head" in tabs and "hhea" in tabs:
            upm = max(1, struct.unpack(">H", data[tabs["head"][0] + 18 : tabs["head"][0] + 20])[0])
            _, ymin, _, ymax = struct.unpack(">hhhh", data[tabs["head"][0] + 36 : tabs["head"][0] + 44])
            h_asc, h_desc, _ = struct.unpack(">hhh", data[tabs["hhea"][0] + 4 : tabs["hhea"][0] + 10])
            h_span = max(1, h_asc - h_desc)
            win_asc = h_asc
            if "OS/2" in tabs and tabs["OS/2"][1] >= 78:
                win_asc = struct.unpack(">H", data[tabs["OS/2"][0] + 74 : tabs["OS/2"][0] + 76])[0]
            # Positive bias when diacritics/top-heavy glyphs extend above hhea ascender
            top_overhang = max(0, max(ymax, win_asc) - h_asc) / upm
            info["y_bias_ratio"] = top_overhang * 0.25
            info["bbox_inflation"] = (ymax - ymin) / h_span
        # Quick cmap format-4/12 check for ASCII 'A' (65) and 'W' (87)
        if "cmap" in tabs:
            c_off, _ = tabs["cmap"]
            num_sub = struct.unpack(">H", data[c_off + 2 : c_off + 4])[0]
            has_a = False
            for i in range(num_sub):
                _, _, sub_off = struct.unpack(">HHI", data[c_off + 4 + i * 8 : c_off + 12 + i * 8])
                s_pos = c_off + sub_off
                if s_pos + 14 > len(data):
                    continue
                fmt = struct.unpack(">H", data[s_pos : s_pos + 2])[0]
                if fmt == 4:
                    seg_x2 = struct.unpack(">H", data[s_pos + 6 : s_pos + 8])[0]
                    seg_cnt = seg_x2 // 2
                    end_codes = struct.unpack(f">{seg_cnt}H", data[s_pos + 14 : s_pos + 14 + seg_x2])
                    start_off = s_pos + 16 + seg_x2
                    start_codes = struct.unpack(f">{seg_cnt}H", data[start_off : start_off + seg_x2])
                    for sc, ec in zip(start_codes, end_codes):
                        if sc <= 87 <= ec:
                            has_a = True
                            break
                elif fmt == 12 and s_pos + 16 <= len(data):
                    n_grp = struct.unpack(">I", data[s_pos + 12 : s_pos + 16])[0]
                    for g in range(min(n_grp, 256)):
                        g_pos = s_pos + 16 + g * 12
                        if g_pos + 12 > len(data):
                            break
                        sc, ec, _ = struct.unpack(">III", data[g_pos : g_pos + 12])
                        if sc <= 87 <= ec:
                            has_a = True
                            break
                if has_a:
                    break
            info["has_ascii_alpha"] = has_a
    except Exception:
        pass
    _FONT_VMETRICS_CACHE[key] = info
    return info


def _calibrate_hook_y(fontfile: str, font_size_px: int, num_lines: int, vdir: Path) -> int:
    """Compute vertical anchor Y keeping 1-line and 2-line hooks strictly inside Y:[252, 560]."""
    base_mid = 406  # exact midpoint of [252, 560]
    if num_lines <= 1:
        return base_mid
    scale = font_size_px / 156.0
    if fontfile in _HOOK_2LINE_Y_SHIFT_156PX:
        shift = _HOOK_2LINE_Y_SHIFT_156PX[fontfile] * scale
    else:
        meta = _read_font_vmetrics_and_ascii(vdir / fontfile)
        shift = meta["y_bias_ratio"] * font_size_px
    return int(round(base_mid + shift))


def _estimate_line_width_px(line: str, font_size_px: int, outline_px: int = 6) -> float:
    """
    Calibrated width estimator accounting for Arabic cursive shaping (zero-width combining marks,
    narrow joining letters, wider sibilants) and wide uppercase Latin glyphs (W/M).
    """
    vis = _strip_marks(line)
    if not vis:
        return 0.0
    width = 0.0
    for ch in vis:
        if ch.isspace():
            width += font_size_px * 0.25
        elif ch in ("·", "|", ".", ",", "،", ":", "!"):
            width += font_size_px * 0.24
        elif ch in ("W", "M"):
            width += font_size_px * 0.98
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


def _split_tokens_to_lines(
    words: Sequence[str],
    font_size_px: int,
    max_width_px: int,
    max_words_per_line: int,
    max_chars_per_line: int,
) -> List[str]:
    lines: List[str] = []
    cur: List[str] = []
    for w in words:
        candidate = " ".join(cur + [w])
        cand_chars = len(_strip_marks(candidate))
        cand_w = _estimate_line_width_px(candidate, font_size_px)
        if not cur:
            if _estimate_line_width_px(w, font_size_px) > max_width_px:
                raise ValueError(
                    f"Single unbreakable token {w!r} exceeds safe width {max_width_px}px at {font_size_px}px."
                )
            cur.append(w)
        elif (
            len(cur) + 1 <= max_words_per_line
            and cand_chars <= max_chars_per_line
            and cand_w <= max_width_px
        ):
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            if _estimate_line_width_px(w, font_size_px) > max_width_px:
                raise ValueError(
                    f"Single unbreakable token {w!r} exceeds safe width {max_width_px}px at {font_size_px}px."
                )
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def partition_burst_text(
    text: str,
    font_size_px: int,
    *,
    max_width_px: int = 810,
    max_words_per_line: int = 3,
    max_chars_per_line: int = 14,
    max_lines: int = 2,
) -> List[List[str]]:
    """
    Split `text` into 1..N timed bursts, each containing 1..2 lines with explicit `\\N` breaks.
    Never shrinks `font_size_px`; raises `ValueError` if an unbreakable token overflows `max_width_px`.
    """
    cleaned = sanitize_em_dash(text)
    if _MIDLINE_COLOR_RE.search(cleaned):
        raise ValueError("Mid-line ASS color tags are forbidden in pure-RTL Arabic lines.")
    words = [w for w in cleaned.split() if w.strip()]
    if not words:
        return []

    all_lines = _split_tokens_to_lines(
        words,
        font_size_px=font_size_px,
        max_width_px=max_width_px,
        max_words_per_line=max_words_per_line,
        max_chars_per_line=max_chars_per_line,
    )
    bursts: List[List[str]] = []
    for idx in range(0, len(all_lines), max_lines):
        bursts.append(all_lines[idx : idx + max_lines])
    return bursts


def format_rtl_ass_lines(lines: Sequence[str], *, font_family: str = "") -> str:
    """Wrap each line strictly in RLE ... PDF and join with explicit ASS `\\N`."""
    processed: List[str] = []
    is_ruqaa = "ruqaa" in font_family.lower()
    for ln in lines:
        s = sanitize_em_dash(ln)
        if is_ruqaa:
            s = apply_aref_ruqaa_zwj_guard(s)
        processed.append(f"{RLE}{s}{PDF}")
    return "\\N".join(processed)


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
    h = int(parts[0])
    m = int(parts[1])
    s = float(parts[2])
    return h * 3600.0 + m * 60.0 + s


def _resolve_zunburk_safe_font(vault_by_slug: Dict[str, Any]) -> Tuple[str, str, int, str]:
    for fam, ass_name, bold_flag, slug in _ZUNBURK_SWAP_FALLBACKS:
        if not vault_by_slug or slug in vault_by_slug:
            return fam, ass_name, bold_flag, slug
    return "Cairo", "Cairo", -1, "Cairo-Bold.ttf"


def build_ass_and_srt(
    events: Sequence[Dict[str, Any]],
    *,
    domain_id: str = "technology",
    fonts_dir: Optional[Union[str, Path]] = None,
    ass_out: Optional[Path] = None,
    srt_out: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Build validated pure-RTL `.ass` and `.srt` files from timed caption/hook/tactical events.

    Each event dict:
      - `text`: str
      - `start_s`: float
      - `end_s`: float
      - `zone`: "hook" | "caption" | "tactical_center_drop" (default "caption")
      - `font_size_px`: optional int override (enforces >=118 hook, >=104 burst)
      - `highlight`: optional bool (uses domain accent1/accent2 at event level, never mid-line)
    """
    dom = get_domain(domain_id)
    palette = dom["palette"]
    fonts_cfg = dom["fonts"]
    floors = SAFE_ZONE_SPEC["typography_floors"]
    text_box = SAFE_ZONE_SPEC["text_box"]
    zones = SAFE_ZONE_SPEC["zones"]
    cx = int(SAFE_ZONE_SPEC["optical_center_x"])

    reg = load_font_registry(fonts_dir)
    by_slug = reg.get("by_slug", {})

    warnings: List[str] = []
    hook_cfg = resolve_font_asset(fonts_cfg["hook"], registry=reg)
    cap_cfg = resolve_font_asset(fonts_cfg["caption"], registry=reg)
    if hook_cfg.get("remapped"):
        warnings.append(
            f"Hook font {hook_cfg['original_fontfile']} absent on disk; remapped to OFL fallback {hook_cfg['fontfile']} ({hook_cfg['ass_fontname']})."
        )
    if cap_cfg.get("remapped"):
        warnings.append(
            f"Caption font {cap_cfg['original_fontfile']} absent on disk; remapped to OFL fallback {cap_cfg['fontfile']} ({cap_cfg['ass_fontname']})."
        )

    hook_size = max(int(hook_cfg["size_px"]), int(floors["hook_lead_min_px"]))
    cap_size = max(int(cap_cfg["size_px"]), int(floors["burst_context_min_px"]))

    # Optional safe swap style if TS Zunburk VF encounters '-ين'
    swap_fam, swap_ass, swap_bold, swap_slug = _resolve_zunburk_safe_font(by_slug)

    primary_white = hex_to_ass_bgr(palette["text"], alpha=0)
    accent1_bgr = hex_to_ass_bgr(palette["accent1"], alpha=0)
    accent2_bgr = hex_to_ass_bgr(palette["accent2"], alpha=0)
    outline_black = "&H00000000"
    back_shadow = "&H80000000"

    styles = [
        f"Style: Hook,{hook_cfg['ass_fontname']},{hook_size},{primary_white},{primary_white},{outline_black},{back_shadow},{hook_cfg['ass_bold']},0,0,0,100,100,0,0,1,6,2,5,{text_box['margin_l']},{text_box['margin_r']},0,1",
        f"Style: HookAccent,{hook_cfg['ass_fontname']},{hook_size},{accent2_bgr},{accent2_bgr},{outline_black},{back_shadow},{hook_cfg['ass_bold']},0,0,0,100,100,0,0,1,6,2,5,{text_box['margin_l']},{text_box['margin_r']},0,1",
        f"Style: HookZunburkSafe,{swap_ass},{hook_size},{primary_white},{primary_white},{outline_black},{back_shadow},{swap_bold},0,0,0,100,100,0,0,1,6,2,5,{text_box['margin_l']},{text_box['margin_r']},0,1",
        f"Style: CaptionBurst,{cap_cfg['ass_fontname']},{cap_size},{primary_white},{primary_white},{outline_black},{back_shadow},{cap_cfg['ass_bold']},0,0,0,100,100,0,0,1,6,2,5,{text_box['margin_l']},{text_box['margin_r']},0,1",
        f"Style: CaptionAccent,{cap_cfg['ass_fontname']},{cap_size},{accent1_bgr},{accent1_bgr},{outline_black},{back_shadow},{cap_cfg['ass_bold']},0,0,0,100,100,0,0,1,6,2,5,{text_box['margin_l']},{text_box['margin_r']},0,1",
        f"Style: TacticalDrop,{cap_cfg['ass_fontname']},{max(120, cap_size)},{accent2_bgr},{accent2_bgr},{outline_black},{back_shadow},{cap_cfg['ass_bold']},0,0,0,100,100,0,0,1,6,2,5,{text_box['margin_l']},{text_box['margin_r']},0,1",
    ]

    ass_events: List[str] = []
    srt_entries: List[str] = []
    normalized_events: List[Dict[str, Any]] = []
    srt_idx = 1

    for ev in events:
        raw_text = str(ev.get("text", "")).strip()
        if not raw_text:
            continue
        start_s = float(ev["start_s"])
        end_s = float(ev["end_s"])
        if end_s <= start_s:
            raise ValueError(f"Invalid subtitle interval {start_s} -> {end_s} for {raw_text!r}")

        zone = str(ev.get("zone", "caption")).strip().lower()
        if zone not in ("hook", "caption", "tactical_center_drop"):
            raise ValueError(f"Unsupported subtitle zone {zone!r}")

        highlight = bool(ev.get("highlight", False))
        active_fontfile = cap_cfg["fontfile"]
        if zone == "hook":
            min_floor = int(floors["hook_lead_min_px"])
            default_sz = hook_size
            anchor_y = int(zones["hook"]["anchor_y"])
            active_family = hook_cfg["family"]
            active_fontfile = hook_cfg["fontfile"]
            style_name = "HookAccent" if highlight else "Hook"
            need_ascii = bool(re.search(r"[A-Za-z]", raw_text))
            has_ascii = _read_font_vmetrics_and_ascii(Path(reg["fonts_dir"]) / active_fontfile).get("has_ascii_alpha", True)
            orig_hook_family = str(fonts_cfg["hook"].get("family", ""))
            is_zunburk_slot = "zunburk" in active_family.lower() or "zunburk" in orig_hook_family.lower()
            if (is_zunburk_slot and has_yeh_noon_ending(raw_text)) or (need_ascii and not has_ascii):
                style_name = "HookZunburkSafe"
                active_family = swap_fam
                active_fontfile = swap_slug
                reason = "ASCII Latin coverage" if (need_ascii and not has_ascii) else "`-ين` ligature"
                warnings.append(
                    f"{orig_hook_family or hook_cfg['family']} {reason} guard triggered on {raw_text!r}; swapped to {swap_fam}."
                )
        elif zone == "tactical_center_drop":
            min_floor = int(floors["burst_context_min_px"])
            default_sz = max(120, cap_size)
            anchor_y = int(zones["tactical_center_drop"]["anchor_y"])
            active_family = cap_cfg["family"]
            style_name = "TacticalDrop"
        else:
            min_floor = int(floors["burst_context_min_px"])
            default_sz = cap_size
            anchor_y = int(zones["caption"]["anchor_y"])
            active_family = cap_cfg["family"]
            style_name = "CaptionAccent" if highlight else "CaptionBurst"

        req_sz = int(ev.get("font_size_px") or default_sz)
        if req_sz < min_floor:
            raise ValueError(
                f"Font size {req_sz}px violates strict {zone} floor >= {min_floor}px (no sub-104px shrink allowed)."
            )

        # Tactical center-drop (260px tall) and high-inflation 2-line hooks (>=300px tall) use 1-line timed bursts
        vdir_path = Path(reg["fonts_dir"])
        vmetrics = _read_font_vmetrics_and_ascii(vdir_path / active_fontfile)
        hook_2line_overflow = zone == "hook" and (vmetrics.get("bbox_inflation", 1.0) * 1.38 * req_sz) > 296.0
        if (zone == "tactical_center_drop" and req_sz >= 110) or hook_2line_overflow:
            zone_max_lines = 1
        else:
            zone_max_lines = int(floors["max_lines_per_burst"])

        bursts = partition_burst_text(
            raw_text,
            font_size_px=req_sz,
            max_width_px=int(text_box["max_width"]),
            max_words_per_line=int(floors["max_words_per_line"]),
            max_chars_per_line=int(floors["max_chars_per_line"]),
            max_lines=zone_max_lines,
        )

        # Font-aware vertical headroom calibration so 2-line Hooks stay inside [252,560] and Captions <=1532
        sub_dur = (end_s - start_s) / max(1, len(bursts))
        vdir_path = Path(reg["fonts_dir"])
        for b_idx, lines in enumerate(bursts):
            b_start = start_s + b_idx * sub_dur
            b_end = end_s if b_idx == len(bursts) - 1 else start_s + (b_idx + 1) * sub_dur
            y_pos = anchor_y
            if zone == "hook":
                y_pos = _calibrate_hook_y(active_fontfile, req_sz, len(lines), vdir_path)
            elif zone == "caption" and len(lines) == 2:
                y_pos = min(anchor_y, 1300)

            rtl_body = format_rtl_ass_lines(lines, font_family=active_family)
            fs_tag = f"\\fs{req_sz}" if req_sz != default_sz else ""
            pos_tag = f"{{\\pos({cx},{y_pos}){fs_tag}}}"
            ass_events.append(
                f"Dialogue: 0,{_format_ass_time(b_start)},{_format_ass_time(b_end)},{style_name},,0,0,0,,{pos_tag}{rtl_body}"
            )
            srt_text = "\n".join(f"{RLE}{sanitize_em_dash(ln)}{PDF}" for ln in lines)
            srt_entries.append(
                f"{srt_idx}\n{_format_srt_time(b_start)} --> {_format_srt_time(b_end)}\n{srt_text}\n"
            )
            srt_idx += 1
            normalized_events.append({
                "zone": zone,
                "style": style_name,
                "font_family": active_family,
                "font_size_px": req_sz,
                "start_s": round(b_start, 3),
                "end_s": round(b_end, 3),
                "x": cx,
                "y": y_pos,
                "lines": lines,
            })

    ass_content = "\n".join([
        "[Script Info]",
        f"Title: {dom['id']} 9:16 Safe-Zone Captions",
        "ScriptType: v4.00+",
        f"PlayResX: {SAFE_ZONE_SPEC['canvas_width']}",
        f"PlayResY: {SAFE_ZONE_SPEC['canvas_height']}",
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
        ass_out.parent.mkdir(parents=True, exist_ok=True)
        ass_out.write_text(ass_content, encoding="utf-8")
    if srt_out is not None:
        srt_out.parent.mkdir(parents=True, exist_ok=True)
        srt_out.write_text(srt_content, encoding="utf-8")

    return {
        "domain_id": dom["id"],
        "event_count": len(normalized_events),
        "events": normalized_events,
        "warnings": warnings,
        "ass_text": ass_content,
        "srt_text": srt_content,
        "ass_path": str(ass_out) if ass_out else None,
        "srt_path": str(srt_out) if srt_out else None,
    }


def _scan_gray_bbox(frame_bytes: bytes, width: int = 1080, height: int = 1920, threshold: int = 4) -> Optional[Tuple[int, int, int, int]]:
    """Return (x_min, y_min, x_max, y_max) of non-zero rendered pixels in a 1080x1920 grayscale frame."""
    expected = width * height
    if len(frame_bytes) < expected:
        return None
    y_min = height
    y_max = -1
    x_min = width
    x_max = -1
    mv = memoryview(frame_bytes)[:expected]
    for y in range(height):
        row = mv[y * width : (y + 1) * width]
        # Fast C-level check if row has any lit pixel before scanning columns
        if max(row) <= threshold:
            continue
        if y < y_min:
            y_min = y
        if y > y_max:
            y_max = y
        for x in range(width):
            if row[x] > threshold:
                if x < x_min:
                    x_min = x
                break
        for x in range(width - 1, -1, -1):
            if row[x] > threshold:
                if x > x_max:
                    x_max = x
                break
    if y_max < 0:
        return None
    return (x_min, y_min, x_max, y_max)


def _classify_style_zone(style_name: str) -> str:
    low = style_name.lower()
    if "hook" in low:
        return "hook"
    if "tactical" in low:
        return "tactical_center_drop"
    return "caption"


def audit_ass_safe_zone(
    ass_path: Union[str, Path],
    *,
    fonts_dir: Optional[Union[str, Path]] = None,
    max_samples: int = 24,
) -> Dict[str, Any]:
    """
    Render ASS events onto a 1080x1920 black canvas via `ffmpeg -vf ass=... -f rawvideo -pix_fmt gray`
    and assert rendered glyph+outline bounding boxes stay strictly inside safe zones.
    """
    src = Path(ass_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"ASS file not found: {src}")
    vdir = resolve_fonts_dir(fonts_dir)
    text = src.read_text(encoding="utf-8")

    # Parse [Script Info] + [V4+ Styles] and Dialogue events
    lines = text.splitlines()
    header_lines: List[str] = []
    parsed_events: List[Tuple[int, float, float, str, str]] = []
    in_events = False
    for line in lines:
        if line.strip().lower() == "[events]":
            in_events = True
            header_lines.append(line)
            continue
        if not in_events:
            header_lines.append(line)
        else:
            if line.startswith("Format:"):
                header_lines.append(line)
            elif line.startswith("Dialogue:"):
                parts = line.split(",", 9)
                if len(parts) == 10:
                    s_t = _parse_ass_time(parts[1])
                    e_t = _parse_ass_time(parts[2])
                    parsed_events.append((len(parsed_events), s_t, e_t, parts[3].strip(), line))

    if not parsed_events:
        return {"passed": True, "checked_frames": 0, "violations": [], "warnings": ["No Dialogue events found."]}

    # Check static ASS constraints (midline color tags, font sizes)
    static_violations: List[str] = []
    for line in lines:
        if line.startswith("Style:"):
            cols = line.split(",")
            if len(cols) >= 3:
                sname = cols[0].replace("Style:", "").strip()
                fs = float(cols[2])
                if "hook" in sname.lower() and fs < 118:
                    static_violations.append(f"Style {sname} size {fs}px < 118px hook floor.")
                elif "caption" in sname.lower() and fs < 104:
                    static_violations.append(f"Style {sname} size {fs}px < 104px burst floor.")
        elif line.startswith("Dialogue:"):
            body = line.split(",", 9)[-1]
            # Strip leading override block {...} then forbid mid-line color overrides
            stripped_lead = re.sub(r"^\{[^}]*\}", "", body)
            if _MIDLINE_COLOR_RE.search(stripped_lead):
                static_violations.append(f"Mid-line color tag detected in ASS event: {body!r}")

    # Compact sampled events into 0.1s slots so a single 10fps FFmpeg render inspects actual pixels in <0.4s
    step = max(1, len(parsed_events) // max_samples)
    sampled = parsed_events[::step][:max_samples]

    # Also detect simultaneously active events with different zones in the real timeline
    overlap_pairs: List[str] = []
    for i in range(len(parsed_events)):
        _, s1, e1, st1, _ = parsed_events[i]
        z1 = _classify_style_zone(st1)
        for j in range(i + 1, len(parsed_events)):
            _, s2, e2, st2, _ = parsed_events[j]
            if s2 >= e1:
                break
            z2 = _classify_style_zone(st2)
            if z1 == z2 and min(e1, e2) - max(s1, s2) > 0.05:
                overlap_pairs.append(f"Overlapping same-zone events ({z1}) at {max(s1, s2):.2f}s")

    probe_lines = list(header_lines)
    slot_dur = 0.1
    for slot_idx, (_, _, _, _, raw_dialogue) in enumerate(sampled):
        parts = raw_dialogue.split(",", 9)
        t0 = slot_idx * slot_dur
        t1 = (slot_idx + 1) * slot_dur
        parts[1] = _format_ass_time(t0)
        parts[2] = _format_ass_time(t1)
        probe_lines.append(",".join(parts))

    total_probe_dur = len(sampled) * slot_dur
    width = SAFE_ZONE_SPEC["canvas_width"]
    height = SAFE_ZONE_SPEC["canvas_height"]
    frame_size = width * height

    univ = SAFE_ZONE_SPEC["universal_box"]
    tbox = SAFE_ZONE_SPEC["text_box"]
    zones = SAFE_ZONE_SPEC["zones"]

    violations: List[str] = list(static_violations) + overlap_pairs
    warnings: List[str] = []
    frame_reports: List[Dict[str, Any]] = []
    fontselect_lines: List[str] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        probe_ass = Path(tmpdir) / "probe.ass"
        probe_ass.write_text("\n".join(probe_lines) + "\n", encoding="utf-8")
        vf = f"ass=filename='{ff_filter_escape(probe_ass)}':fontsdir='{ff_filter_escape(vdir)}'"
        cmd = [
            "ffmpeg",
            "-v",
            "verbose",
            "-f",
            "lavfi",
            "-i",
            f"color=c=black:s={width}x{height}:r=10:d={total_probe_dur:.2f}",
            "-vf",
            vf,
            "-frames:v",
            str(len(sampled)),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "-",
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=30, check=False)
        stderr_txt = proc.stderr.decode("utf-8", errors="replace")
        fontselect_lines = [ln.strip() for ln in stderr_txt.splitlines() if "fontselect:" in ln]
        for fs_ln in fontselect_lines:
            if any(fb in fs_ln for fb in ("-> Arial", "-> Tahoma", "-> DejaVu", "-> Segoe")):
                violations.append(f"Font fallback detected in libass: {fs_ln}")

        raw_out = proc.stdout
        for idx, (orig_idx, s_t, e_t, style_name, _) in enumerate(sampled):
            chunk = raw_out[idx * frame_size : (idx + 1) * frame_size]
            bbox = _scan_gray_bbox(chunk, width=width, height=height)
            zone = _classify_style_zone(style_name)
            if bbox is None:
                warnings.append(f"Event #{orig_idx} ({style_name}) rendered empty pixels.")
                continue
            bx0, by0, bx1, by1 = bbox
            frame_reports.append({
                "event_index": orig_idx,
                "zone": zone,
                "style": style_name,
                "start_s": round(s_t, 2),
                "end_s": round(e_t, 2),
                "bbox": {"x_min": bx0, "y_min": by0, "x_max": bx1, "y_max": by1},
            })

            if bx0 < univ["x_min"] or bx1 > univ["x_max"]:
                violations.append(
                    f"Event #{orig_idx} ({zone}) X=[{bx0},{bx1}] escapes universal safe box [{univ['x_min']},{univ['x_max']}]."
                )
            elif bx0 < tbox["x_min"] or bx1 > tbox["x_max"]:
                warnings.append(
                    f"Event #{orig_idx} ({zone}) X=[{bx0},{bx1}] enters inner 5% bleed buffer [{tbox['x_min']},{tbox['x_max']}]."
                )

            if by0 < univ["y_min"] or by1 > univ["y_max"]:
                violations.append(
                    f"Event #{orig_idx} ({zone}) Y=[{by0},{by1}] escapes universal safe box [{univ['y_min']},{univ['y_max']}]."
                )

            if zone == "hook" and (by0 < univ["y_min"] or by1 > zones["hook"]["y_max"]):
                violations.append(
                    f"Hook event #{orig_idx} Y=[{by0},{by1}] violates Hook zone [{univ['y_min']},{zones['hook']['y_max']}]."
                )
            elif zone == "caption" and (by0 < zones["caption"]["y_min"] or by1 > univ["y_max"]):
                violations.append(
                    f"Caption event #{orig_idx} Y=[{by0},{by1}] violates Caption zone [{zones['caption']['y_min']},{univ['y_max']}]."
                )
            elif zone == "tactical_center_drop" and (by0 < zones["tactical_center_drop"]["y_min"] or by1 > zones["tactical_center_drop"]["y_max"]):
                violations.append(
                    f"Tactical drop event #{orig_idx} Y=[{by0},{by1}] violates center-drop zone [{zones['tactical_center_drop']['y_min']},{zones['tactical_center_drop']['y_max']}]."
                )

    return {
        "passed": len(violations) == 0,
        "checked_frames": len(frame_reports),
        "violations": violations,
        "warnings": warnings,
        "fontselect": fontselect_lines,
        "frames": frame_reports,
    }
