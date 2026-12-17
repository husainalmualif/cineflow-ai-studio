#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fast Pure-Stdlib 1080x1920 Procedural Motion Graphics Engine & Track A Local Clip Normalizer.

Performance Architecture:
- Pre-renders static domain background plate + subtle grid + focal card ONCE into `plate_base` (`bytearray`).
- Per frame: clones `plate_base` in C-speed (`bytearray(plate_base)`) and updates ONLY dirty bounding
  rectangles inside Focal Stage `X:[105, 915], Y:[570, 1110]` using `memoryview` / slice fills.
- Renders a 20-30s 30fps 1080x1920 video well under the <15s budget without PIL or numpy.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_catalog import SAFE_ZONE_SPEC, get_domain  # noqa: E402

WIDTH = int(SAFE_ZONE_SPEC["canvas_width"])
HEIGHT = int(SAFE_ZONE_SPEC["canvas_height"])
ROW_BYTES = WIDTH * 3

# Clean 7-segment bitmask for crisp scalable vector HUD counters (0-9, -, %, x, #, .)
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


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert `#RRGGBB` hex color into an `(R, G, B)` byte tuple."""
    c = str(hex_color).strip().lstrip("#")
    if len(c) != 6:
        raise ValueError(f"Expected #RRGGBB, got {hex_color!r}")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _blend_rgb(a: Tuple[int, int, int], b: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    u = max(0.0, min(1.0, t))
    return (
        int(a[0] + (b[0] - a[0]) * u),
        int(a[1] + (b[1] - a[1]) * u),
        int(a[2] + (b[2] - a[2]) * u),
    )


def fill_rect(buf: bytearray, x: int, y: int, w: int, h: int, rgb: Tuple[int, int, int]) -> None:
    """Fast slice-based rectangle fill clamped to 1080x1920."""
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + w)
    y1 = min(HEIGHT, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    span_w = x1 - x0
    row_patch = bytes(rgb) * span_w
    mv = memoryview(buf)
    for row_y in range(y0, y1):
        off = row_y * ROW_BYTES + x0 * 3
        mv[off : off + span_w * 3] = row_patch


def draw_rect_outline(buf: bytearray, x: int, y: int, w: int, h: int, thickness: int, rgb: Tuple[int, int, int]) -> None:
    """Draw a rectangular outline of `thickness` pixels onto an RGB24 buffer."""
    fill_rect(buf, x, y, w, thickness, rgb)
    fill_rect(buf, x, y + h - thickness, w, thickness, rgb)
    fill_rect(buf, x, y, thickness, h, rgb)
    fill_rect(buf, x + w - thickness, y, thickness, h, rgb)


def draw_line(buf: bytearray, x0: int, y0: int, x1: int, y1: int, thickness: int, rgb: Tuple[int, int, int]) -> None:
    """Draw a thick line segment between `(x0, y0)` and `(x1, y1)` onto an RGB24 buffer."""
    dx = x1 - x0
    dy = y1 - y0
    steps = max(1, int(max(abs(dx), abs(dy))))
    half = max(0, thickness // 2)
    r, g, b = rgb
    for s in range(0, steps + 1, max(1, thickness // 2)):
        px = int(x0 + dx * s / steps)
        py = int(y0 + dy * s / steps)
        fill_rect(buf, px - half, py - half, thickness, thickness, (r, g, b))


def draw_ring_arc(
    buf: bytearray,
    cx: int,
    cy: int,
    radius: int,
    thickness: int,
    progress: float,
    rgb: Tuple[int, int, int],
    *,
    start_deg: float = -90.0,
) -> None:
    """Fast polar arc drawer using small square stamps (updates only ring pixels)."""
    p = max(0.0, min(1.0, progress))
    arc_deg = 360.0 * p
    steps = max(24, int(radius * 2.4 * p))
    half = max(1, thickness // 2)
    for i in range(steps + 1):
        ang = math.radians(start_deg + arc_deg * (i / max(1, steps)))
        px = int(cx + math.cos(ang) * radius)
        py = int(cy + math.sin(ang) * radius)
        fill_rect(buf, px - half, py - half, thickness, thickness, rgb)


def draw_vector_digits(
    buf: bytearray,
    text: str,
    center_x: int,
    top_y: int,
    digit_h: int,
    rgb: Tuple[int, int, int],
) -> None:
    """Draw crisp scalable 7-segment digits centered around `center_x` (`digit_h` in 64..136px)."""
    s = str(text)
    digit_w = max(24, int(digit_h * 0.56))
    gap = max(10, int(digit_h * 0.16))
    stroke = max(6, int(digit_h * 0.12))
    chars = [c for c in s if c in _SEG_MAP or c in ("%", ".", "+", ":")]
    if not chars:
        return

    widths = [max(14, stroke * 2) if c in (".", ":") else digit_w for c in chars]
    total_w = sum(widths) + gap * (len(chars) - 1)
    cur_x = int(center_x - total_w // 2)
    half_h = digit_h // 2

    for c, cw in zip(chars, widths):
        if c == ".":
            fill_rect(buf, cur_x, top_y + digit_h - stroke, stroke + 2, stroke, rgb)
        elif c == "%":
            r_sz = max(10, stroke + 4)
            draw_rect_outline(buf, cur_x, top_y + 4, r_sz, r_sz, max(3, stroke // 3), rgb)
            draw_rect_outline(buf, cur_x + cw - r_sz, top_y + digit_h - r_sz - 4, r_sz, r_sz, max(3, stroke // 3), rgb)
            draw_line(buf, cur_x + cw - 4, top_y + 6, cur_x + 4, top_y + digit_h - 6, max(4, stroke // 2), rgb)
        elif c in _SEG_MAP:
            segs = _SEG_MAP[c]
            # a(top), b(tr), c(br), d(bot), e(bl), f(tl), g(mid)
            if segs[0]:
                fill_rect(buf, cur_x + stroke // 2, top_y, cw - stroke, stroke, rgb)
            if segs[1]:
                fill_rect(buf, cur_x + cw - stroke, top_y + stroke // 2, stroke, half_h - stroke // 2, rgb)
            if segs[2]:
                fill_rect(buf, cur_x + cw - stroke, top_y + half_h, stroke, half_h - stroke // 2, rgb)
            if segs[3]:
                fill_rect(buf, cur_x + stroke // 2, top_y + digit_h - stroke, cw - stroke, stroke, rgb)
            if segs[4]:
                fill_rect(buf, cur_x, top_y + half_h, stroke, half_h - stroke // 2, rgb)
            if segs[5]:
                fill_rect(buf, cur_x, top_y + stroke // 2, stroke, half_h - stroke // 2, rgb)
            if segs[6]:
                fill_rect(buf, cur_x + stroke // 2, top_y + half_h - stroke // 2, cw - stroke, stroke, rgb)
        cur_x += cw + gap


def build_static_domain_plate(domain_id: str, *, debug_safe_zone: bool = False) -> bytearray:
    """Pre-render the 1080x1920 domain background plate + subtle grid + focal card ONCE."""
    dom = get_domain(domain_id)
    pal = dom["palette"]
    bg = hex_to_rgb(pal["bg"])
    surface = hex_to_rgb(pal["surface"])
    accent1 = hex_to_rgb(pal["accent1"])
    accent2 = hex_to_rgb(pal["accent2"])

    buf = bytearray(bytes(bg) * (WIDTH * HEIGHT))

    # Subtle radial-like top/bottom vignette darkening bands (fast row slice ops)
    edge_dark = _blend_rgb(bg, (0, 0, 0), 0.55)
    for y in range(0, 220, 4):
        c = _blend_rgb(edge_dark, bg, y / 220.0)
        fill_rect(buf, 0, y, WIDTH, 4, c)
    for y in range(1660, HEIGHT, 4):
        c = _blend_rgb(bg, edge_dark, (y - 1660) / (HEIGHT - 1660))
        fill_rect(buf, 0, y, WIDTH, 4, c)

    # Subtle cyber/editorial grid inside safe zone
    grid_col = _blend_rgb(bg, surface, 0.55)
    for gx in range(105, 916, 90):
        fill_rect(buf, gx, 270, 1, 1242, grid_col)
    for gy in range(270, 1513, 90):
        fill_rect(buf, 105, gy, 810, 1, grid_col)

    # Focal Visual Stage card strictly inside X:[105, 915], Y:[570, 1110]
    focal = SAFE_ZONE_SPEC["zones"]["focal"]
    fx0, fx1 = focal["x_min"], focal["x_max"]
    fy0, fy1 = focal["y_min"], focal["y_max"]
    fw, fh = fx1 - fx0, fy1 - fy0

    fill_rect(buf, fx0, fy0, fw, fh, surface)
    draw_rect_outline(buf, fx0, fy0, fw, fh, 2, _blend_rgb(surface, accent1, 0.45))
    # Top and bottom accent rails
    fill_rect(buf, fx0, fy0, fw, 6, accent1)
    fill_rect(buf, fx0, fy1 - 4, fw, 4, accent2)

    if debug_safe_zone:
        univ = SAFE_ZONE_SPEC["universal_box"]
        tbox = SAFE_ZONE_SPEC["text_box"]
        zones = SAFE_ZONE_SPEC["zones"]
        cx = int(SAFE_ZONE_SPEC["optical_center_x"])
        # Universal box (cyan/green)
        draw_rect_outline(buf, univ["x_min"], univ["y_min"], univ["width"], univ["height"], 3, (0, 230, 140))
        # Inner 5% text buffer (amber)
        draw_rect_outline(buf, tbox["x_min"], tbox["y_min"], tbox["max_width"], tbox["max_height"], 2, (255, 195, 0))
        # Hook zone dashed guide
        draw_rect_outline(buf, tbox["x_min"], zones["hook"]["y_min"], tbox["max_width"], zones["hook"]["y_max"] - zones["hook"]["y_min"], 2, (56, 189, 248))
        # Caption zone guide
        draw_rect_outline(buf, tbox["x_min"], zones["caption"]["y_min"], tbox["max_width"], zones["caption"]["y_max"] - zones["caption"]["y_min"], 2, (244, 114, 182))
        # Optical center line X = 510
        for dy in range(univ["y_min"], univ["y_max"], 24):
            fill_rect(buf, cx - 1, dy, 2, 12, (255, 80, 80))

    return buf


def render_motion_frame(
    plate_base: bytearray,
    dom: Dict[str, Any],
    frame_idx: int,
    total_frames: int,
    fps: int,
) -> bytearray:
    """Clone `plate_base` and update ONLY dirty rects inside Focal Stage X:[105, 915], Y:[570, 1110]."""
    frame = bytearray(plate_base)
    pal = dom["palette"]
    surface = hex_to_rgb(pal["surface"])
    text_rgb = hex_to_rgb(pal["text"])
    accent1 = hex_to_rgb(pal["accent1"])
    accent2 = hex_to_rgb(pal["accent2"])

    t = frame_idx / max(1, fps)
    global_u = min(1.0, frame_idx / max(1, total_frames - 1))

    # Determine active Act (1..4) and HUD metric interpolation
    acts = dom["acts"]
    orig_total = max(1.0, float(acts[-1]["time_range_s"][1]))
    scaled_t = global_u * orig_total
    active_act = acts[-1]
    for a in acts:
        if a["time_range_s"][0] <= scaled_t <= a["time_range_s"][1]:
            active_act = a
            break

    a0, a1 = active_act["time_range_s"]
    act_u = max(0.0, min(1.0, (scaled_t - a0) / max(0.05, a1 - a0)))
    # Ease-out cubic for snappy kinetic HUD motion
    eased = 1.0 - (1.0 - act_u) ** 3

    metric = active_act.get("hud_metric", {"start": 0, "end": 100, "unit": "%"})
    m_start = float(metric.get("start", 0))
    m_end = float(metric.get("end", 100))
    val = int(round(m_start + (m_end - m_start) * eased))
    unit = str(metric.get("unit", ""))
    val_str = f"{val}%" if unit == "%" else str(val)

    focal = SAFE_ZONE_SPEC["zones"]["focal"]
    cx = int(SAFE_ZONE_SPEC["optical_center_x"])  # 510
    cy = int(focal["center_y"])  # 840
    widget = dom.get("motion_grammar", {}).get("hud_widget", "telemetry_bars_and_counter")

    # 1. Domain-specific animated focal widget inside X:[135, 885], Y:[600, 1080]
    if widget in ("neural_pulse_gauge", "orbital_rings_and_scale"):
        pulse = 0.5 + 0.5 * math.sin(t * 4.2)
        ring_col = _blend_rgb(accent1, accent2, pulse)
        draw_ring_arc(frame, cx, cy - 30, 185, 8, 1.0, _blend_rgb(surface, accent1, 0.25))
        draw_ring_arc(frame, cx, cy - 30, 185, 10, eased, accent1, start_deg=-90.0 + t * 35.0)
        draw_ring_arc(frame, cx, cy - 30, 145, 6, 0.65, ring_col, start_deg=90.0 - t * 55.0)
        draw_vector_digits(frame, val_str, cx, cy - 82, 104, text_rgb)

    elif widget in ("telemetry_bars_and_counter", "bar_chart_race"):
        draw_vector_digits(frame, val_str, cx, 610, 108, accent1)
        bar_x = 165
        bar_max_w = 690
        for b_i in range(4):
            by = 755 + b_i * 64
            fill_rect(frame, bar_x, by, bar_max_w, 34, _blend_rgb(surface, (0, 0, 0), 0.35))
            phase_u = 0.25 + 0.75 * abs(math.sin(global_u * math.pi * 2.0 + b_i * 0.85))
            bw = int(bar_max_w * min(1.0, eased * 0.6 + phase_u * 0.4))
            b_col = accent1 if b_i % 2 == 0 else accent2
            fill_rect(frame, bar_x, by, bw, 34, b_col)

    elif widget == "compounding_curve_and_ticker":
        draw_vector_digits(frame, val_str, cx, 608, 110, accent2)
        gx0, gy0, gw, gh = 160, 750, 700, 260
        fill_rect(frame, gx0, gy0, gw, gh, _blend_rgb(surface, (0, 0, 0), 0.28))
        pts = 18
        prev_x, prev_y = gx0 + 20, gy0 + gh - 24
        active_pts = max(2, int(pts * (0.2 + 0.8 * eased)))
        for k in range(1, active_pts):
            u = k / (pts - 1)
            px = int(gx0 + 20 + (gw - 40) * u)
            py = int(gy0 + gh - 24 - (gh - 52) * (u ** 1.85))
            draw_line(frame, prev_x, prev_y, px, py, 6, accent1)
            fill_rect(frame, px - 5, py - 5, 10, 10, accent2)
            prev_x, prev_y = px, py

    elif widget == "decision_matrix_2x2":
        draw_vector_digits(frame, val_str, cx, 605, 98, text_rgb)
        qw, qh = 310, 130
        gap = 20
        gx0 = cx - qw - gap // 2
        gy0 = 735
        active_q = int(t * 1.4) % 4
        for q_idx in range(4):
            qx = gx0 + (q_idx % 2) * (qw + gap)
            qy = gy0 + (q_idx // 2) * (qh + gap)
            is_on = q_idx == active_q
            q_fill = _blend_rgb(surface, accent1 if is_on else accent2, 0.42 if is_on else 0.10)
            fill_rect(frame, qx, qy, qw, qh, q_fill)
            draw_rect_outline(frame, qx, qy, qw, qh, 3, accent1 if is_on else _blend_rgb(surface, text_rgb, 0.25))

    elif widget == "evidence_dossier_and_gauge":
        draw_vector_digits(frame, val_str, cx, 610, 104, accent2)
        draw_line(frame, 180, 960, 420, 790, 5, accent1)
        draw_line(frame, 420, 790, 680, 930, 5, accent1)
        draw_line(frame, 680, 930, 840, 770, 5, accent1)
        for px, py in ((180, 960), (420, 790), (680, 930), (840, 770)):
            fill_rect(frame, px - 10, py - 10, 20, 20, accent2)
        draw_ring_arc(frame, cx, 935, 76, 8, eased, accent1)

    else:
        # timeline_scrubber / chapter_card_progress
        draw_vector_digits(frame, val_str, cx, 620, 112, accent1)
        tx0, tx1, ty = 165, 855, 880
        fill_rect(buf=frame, x=tx0, y=ty - 4, w=tx1 - tx0, h=8, rgb=_blend_rgb(surface, text_rgb, 0.25))
        prog_w = int((tx1 - tx0) * global_u)
        fill_rect(frame, tx0, ty - 4, prog_w, 8, accent1)
        for node_i in range(4):
            nx = int(tx0 + (tx1 - tx0) * (node_i / 3.0))
            reached = global_u >= (node_i / 3.0) - 0.05
            fill_rect(frame, nx - 12, ty - 12, 24, 24, accent2 if reached else surface)
            draw_rect_outline(frame, nx - 12, ty - 12, 24, 24, 3, accent1)

    # 2. Universal Act Progress Scrubber at bottom of focal stage (Y=1048..1068)
    sb_x, sb_y, sb_w, sb_h = 155, 1052, 710, 16
    fill_rect(frame, sb_x, sb_y, sb_w, sb_h, _blend_rgb(surface, (0, 0, 0), 0.45))
    fill_rect(frame, sb_x, sb_y, max(8, int(sb_w * global_u)), sb_h, accent1)
    # 4 act divider ticks
    for div_i in range(1, 4):
        dx = int(sb_x + sb_w * (div_i / 4.0))
        fill_rect(frame, dx - 1, sb_y - 4, 2, sb_h + 8, text_rgb)

    return frame


def render_procedural_motion_video(
    domain_id: str,
    duration_s: float,
    out_mp4: Union[str, Path],
    *,
    fps: Optional[int] = None,
    ass_path: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    debug_safe_zone: bool = False,
) -> Dict[str, Any]:
    """
    Stream pure-stdlib procedural 1080x1920 RGB24 frames directly into FFmpeg H.264 High@L4.2.
    Optionally burns in `.ass` safe-zone captions in the same single encode pass.
    """
    dom = get_domain(domain_id)
    target_fps = int(fps or dom.get("fps", 30))
    total_frames = max(1, int(round(duration_s * target_fps)))
    out_path = Path(out_mp4).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plate_base = build_static_domain_plate(domain_id, debug_safe_zone=debug_safe_zone)

    vf_parts: List[str] = ["format=yuv420p"]
    if ass_path is not None:
        from domain_catalog import resolve_fonts_dir
        from safe_zone_ass import ff_filter_escape
        vdir = resolve_fonts_dir(fonts_dir)
        vf_parts.insert(0, f"ass=filename='{ff_filter_escape(Path(ass_path).resolve())}':fontsdir='{ff_filter_escape(vdir)}'")

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(target_fps),
        "-i",
        "-",
        "-vf",
        ",".join(vf_parts),
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-level:v",
        "4.2",
        "-preset",
        "fast",
        "-crf",
        "18",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-movflags",
        "+faststart",
        str(out_path),
    ]

    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        assert proc.stdin is not None
        try:
            for f_idx in range(total_frames):
                frame_buf = render_motion_frame(plate_base, dom, f_idx, total_frames, target_fps)
                proc.stdin.write(frame_buf)
            proc.stdin.close()
            stderr_b = proc.stderr.read() if proc.stderr else b""
            if proc.stdout:
                proc.stdout.read()
            rc = proc.wait(timeout=120)
        except Exception:
            proc.kill()
            raise

    if rc != 0:
        raise RuntimeError(f"FFmpeg procedural render failed (rc={rc}): {stderr_b.decode('utf-8', errors='replace')}")

    return {
        "domain_id": dom["id"],
        "video_path": str(out_path),
        "width": WIDTH,
        "height": HEIGHT,
        "fps": target_fps,
        "total_frames": total_frames,
        "duration_s": round(total_frames / target_fps, 3),
        "debug_safe_zone": debug_safe_zone,
    }


def probe_clip_metadata(clip_path: Union[str, Path]) -> Dict[str, Any]:
    """Inspect local short clip stream properties via `ffprobe`."""
    p = Path(clip_path).resolve()
    proc = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(p)],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"path": str(p), "is_hdr": False, "has_audio": False, "fps": 30.0}
    data = json.loads(proc.stdout)
    is_hdr = False
    has_audio = False
    fps_val = 30.0
    for st in data.get("streams", []):
        if st.get("codec_type") == "video":
            trc = str(st.get("color_transfer", "")).lower()
            if trc in ("smpte2084", "arib-std-b67"):
                is_hdr = True
            rfr = str(st.get("r_frame_rate", "30/1"))
            if "/" in rfr:
                num, den = rfr.split("/", 1)
                if float(den) > 0:
                    fps_val = float(num) / float(den)
        elif st.get("codec_type") == "audio":
            has_audio = True
    return {"path": str(p), "is_hdr": is_hdr, "has_audio": has_audio, "fps": round(fps_val, 3)}


def build_track_a_clip_filtergraph(
    *,
    target_fps: int = 30,
    is_hdr: bool = False,
    placement: str = "cover",
    add_contrast_scrim: bool = True,
    scrim_opacity: float = 0.40,
) -> str:
    """
    Build Track A FFmpeg video filtergraph for normalizing local short clips:
    - VFR -> CFR (`fps=<target_fps>`)
    - HDR10/HLG -> BT.709 SDR (`zscale + tonemap=hable`)
    - `Scale-to-COVER` `1080x1920` OR focal card `810x540`
    - Dark contrast scrim under Hook (`Y:[252,560]`) and Caption (`Y:[1130,1532]`) zones
    """
    filters: List[str] = [f"fps={target_fps}"]
    if is_hdr:
        filters.extend([
            "zscale=t=linear:npl=100",
            "format=gbrpf32le",
            "zscale=p=bt709",
            "tonemap=hable:desat=0",
            "zscale=t=bt709:m=bt709:r=tv",
        ])

    if placement == "focal_card":
        focal = SAFE_ZONE_SPEC["zones"]["focal"]
        fw = focal["x_max"] - focal["x_min"]
        fh = focal["y_max"] - focal["y_min"]
        filters.append(f"scale={fw}:{fh}:force_original_aspect_ratio=increase:flags=lanczos")
        filters.append(f"crop={fw}:{fh}")
    else:
        filters.append(f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase:flags=lanczos")
        filters.append(f"crop={WIDTH}:{HEIGHT}")
        if add_contrast_scrim:
            op = max(0.35, min(0.45, float(scrim_opacity)))
            filters.append(f"drawbox=x=60:y=252:w=900:h=310:color=black@{op:.2f}:t=fill")
            filters.append(f"drawbox=x=60:y=1120:w=900:h=412:color=black@{op:.2f}:t=fill")

    filters.append("format=yuv420p")
    return ",".join(filters)


def normalize_local_clip(
    src_clip: Union[str, Path],
    out_mp4: Union[str, Path],
    *,
    target_duration_s: float = 2.2,
    target_fps: int = 30,
    placement: str = "cover",
    strip_audio: bool = True,
) -> Dict[str, Any]:
    """Normalize a Track A local short clip cleanly to BT.709 CFR MP4."""
    src = Path(src_clip).resolve()
    dst = Path(out_mp4).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    meta = probe_clip_metadata(src)
    vf = build_track_a_clip_filtergraph(
        target_fps=target_fps,
        is_hdr=bool(meta["is_hdr"]),
        placement=placement,
        add_contrast_scrim=(placement == "cover"),
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-stream_loop",
        "-1",
        "-i",
        str(src),
        "-t",
        f"{target_duration_s:.3f}",
        "-vf",
        vf,
        "-fps_mode",
        "cfr",
        "-r",
        str(target_fps),
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-level:v",
        "4.2",
        "-crf",
        "18",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
    ]
    if strip_audio or not meta["has_audio"]:
        cmd.append("-an")
    else:
        cmd.extend(["-af", "volume=-20dB,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"])
    cmd.append(str(dst))

    res = subprocess.run(cmd, capture_output=True, text=True, timeout=90, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Track A clip normalization failed: {res.stderr}")
    return {"source": str(src), "normalized": str(dst), "meta": meta, "vf": vf, "duration_s": target_duration_s}
