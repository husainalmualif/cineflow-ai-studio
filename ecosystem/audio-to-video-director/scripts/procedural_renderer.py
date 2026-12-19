#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R3 Hybrid Procedural Renderer, Track A Local Media Cutter, Immutable Audio Spine Mux & Post-Render Auditor.

Pure Python 3.9+ standard library + FFmpeg/FFprobe only:
- Pre-baked `plate_base` (`bytearray`) + C-speed `memoryview` dirty-rect updates at target `fps` (`30` default)
  supporting both `16:9` (`1920x1080`) and `9:16` (`1080x1920`) across all 7 audio genres:
    * `latmiya_hussainiya`: chiaroscuro radial glow + bounded drifting embers + 35-130 Hz pulse horizon bar
    * `islamic_nasheed`: 8-point geometric arabesque frame + vector star segments + Daf pulse rings
    * `song_vocal` / `instrumental_music`: Design-School spectrum equalizer bars + beat border + energy ribbon
    * `lecture_khutbah` / `podcast_dialogue` / `spoken_word_or_general`: speech-island waveform + chapter bar + speaker badge
- `Track A` local media cutter (`--media-clips`) with `-loop 1` stills, `-stream_loop -1` short videos,
  HDR10/HLG -> BT.709 SDR tone-mapping, Scale-to-COVER, safe-zone contrast scrims, and exact frame lock
- Immutable Audio Spine Mux: zero `atempo`, zero pitch-shift, zero `loudnorm` compression; strictly
  linear fixed-gain `-af volume=<dB>` only for `lecture_khutbah` / `--normalize-voice` when allowed
- `audit_rendered_output()`: stream-level `ffprobe` video+audio duration match, `ebur128`, `libass`
  `fontselect:` + dual-geometry safe-zone bbox audit, and optional Start/Mid/Climax/End keyframes.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_study  # noqa: E402
import genre_director  # noqa: E402

IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".bmp"})
VIDEO_EXTENSIONS = frozenset({".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"})


def ff_filter_escape(path: Union[str, Path], *, quoted: bool = True) -> str:
    """
    Escape a filesystem path for FFmpeg `-vf` filter arguments on Windows/POSIX.

    When `quoted=True` (default, for `ass=filename='...':fontsdir='...'`), normalizes
    backslashes to `/`, escapes `:` (`\\:`), and escapes single quotes `'` using FFmpeg
    two-level filter escaping (`'\\\\\\''`) so paths with `'quote'` and `[brackets]`
    render without `BrokenPipeError`.
    When `quoted=False`, applies full two-level unquoted filtergraph escaping.
    """
    s = str(path).replace("\\", "/")
    if quoted:
        return s.replace(":", "\\:").replace("'", "'\\\\\\''")
    s2 = s.replace(":", "\\:").replace("'", "\\'").replace("=", "\\=")
    return (
        s2.replace(":", "\\:")
        .replace("'", "\\'")
        .replace("[", "\\[")
        .replace("]", "\\]")
        .replace(",", "\\,")
        .replace(";", "\\;")
        .replace("=", "\\=")
        .replace(" ", "\\ ")
    )


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert `#RRGGBB` hex color into an `(R, G, B)` tuple."""
    clean = str(hex_color).strip().lstrip("#")
    if len(clean) != 6:
        raise ValueError(f"Expected #RRGGBB hex color, got {hex_color!r}")
    return int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16)


def blend_rgb(a: Tuple[int, int, int], b: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    """Linearly interpolate between two `(R, G, B)` colors."""
    u = max(0.0, min(1.0, float(t)))
    return (
        int(a[0] + (b[0] - a[0]) * u),
        int(a[1] + (b[1] - a[1]) * u),
        int(a[2] + (b[2] - a[2]) * u),
    )


def fill_rect(
    buf: bytearray,
    width: int,
    height: int,
    x: int,
    y: int,
    w: int,
    h: int,
    rgb: Tuple[int, int, int],
) -> None:
    """Fast `memoryview` slice rectangle fill clamped to `(width, height)`."""
    x0 = max(0, int(x))
    y0 = max(0, int(y))
    x1 = min(width, int(x + w))
    y1 = min(height, int(y + h))
    if x1 <= x0 or y1 <= y0:
        return
    span_w = x1 - x0
    row_patch = bytes(rgb) * span_w
    row_bytes = width * 3
    mv = memoryview(buf)
    for row_y in range(y0, y1):
        off = row_y * row_bytes + x0 * 3
        mv[off : off + span_w * 3] = row_patch


def draw_rect_outline(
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
    """Draw a rectangular outline of `thickness` pixels."""
    th = max(1, int(thickness))
    fill_rect(buf, width, height, x, y, w, th, rgb)
    fill_rect(buf, width, height, x, y + h - th, w, th, rgb)
    fill_rect(buf, width, height, x, y, th, h, rgb)
    fill_rect(buf, width, height, x + w - th, y, th, h, rgb)


def draw_line(
    buf: bytearray,
    width: int,
    height: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    thickness: int,
    rgb: Tuple[int, int, int],
) -> None:
    """Draw a thick line segment using bounded square stamps."""
    dx = x1 - x0
    dy = y1 - y0
    steps = max(1, int(max(abs(dx), abs(dy))))
    th = max(1, int(thickness))
    half = th // 2
    step_inc = max(1, th // 2)
    for s in range(0, steps + 1, step_inc):
        px = int(x0 + dx * s / steps)
        py = int(y0 + dy * s / steps)
        fill_rect(buf, width, height, px - half, py - half, th, th, rgb)


def draw_ring_arc(
    buf: bytearray,
    width: int,
    height: int,
    cx: int,
    cy: int,
    radius: int,
    thickness: int,
    progress: float,
    rgb: Tuple[int, int, int],
    *,
    start_deg: float = -90.0,
) -> None:
    """Draw a circular arc or full ring via polar stamps without full-frame loops."""
    p = max(0.0, min(1.0, float(progress)))
    if p <= 0.0 or radius <= 0:
        return
    arc_deg = 360.0 * p
    steps = max(24, int(radius * 2.2 * p))
    th = max(1, int(thickness))
    half = th // 2
    for i in range(steps + 1):
        ang = math.radians(start_deg + arc_deg * (i / max(1, steps)))
        px = int(cx + math.cos(ang) * radius)
        py = int(cy + math.sin(ang) * radius)
        fill_rect(buf, width, height, px - half, py - half, th, th, rgb)


def draw_filled_circle(
    buf: bytearray,
    width: int,
    height: int,
    cx: int,
    cy: int,
    radius: int,
    rgb: Tuple[int, int, int],
) -> None:
    """Draw a filled circle via horizontal scanline slice fills."""
    r = max(1, int(radius))
    r2 = r * r
    for dy in range(-r, r + 1):
        dx = int(math.isqrt(max(0, r2 - dy * dy)))
        if dx > 0:
            fill_rect(buf, width, height, cx - dx, cy + dy, dx * 2, 1, rgb)


def draw_arabesque_star(
    buf: bytearray,
    width: int,
    height: int,
    cx: int,
    cy: int,
    radius: int,
    angle_rad: float,
    thickness: int,
    rgb: Tuple[int, int, int],
) -> None:
    """Draw an 8-point geometric arabesque star (two interlocking rotated squares)."""
    for square_offset in (0.0, math.pi / 4.0):
        pts: List[Tuple[int, int]] = []
        for k in range(4):
            ang = angle_rad + square_offset + k * (math.pi / 2.0)
            pts.append((int(cx + math.cos(ang) * radius), int(cy + math.sin(ang) * radius)))
        for k in range(4):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % 4]
            draw_line(buf, width, height, x0, y0, x1, y1, thickness, rgb)


def _stage_bounds(plan: Dict[str, Any]) -> Tuple[int, int, int, int]:
    """Return `(x0, y0, x1, y1)` stage bounds from `plan.safe_zone_spec`."""
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    zones = (plan.get("safe_zone_spec") or {}).get("zones") or {}
    stage = zones.get("stage") or {}
    x0 = int(stage.get("x_min", 80))
    x1 = int(stage.get("x_max", width - 80))
    y0 = int(stage.get("y_min", int(height * 0.22)))
    y1 = int(stage.get("y_max", int(height * 0.72)))
    return x0, y0, x1, y1


def build_static_genre_plate(plan: Dict[str, Any]) -> bytearray:
    """
    Pre-bake static genre & Design-School background plate ONCE into `plate_base` (`bytearray`).
    Zero full-frame per-pixel Python loops; uses fast row-slice `fill_rect` & vector primitives.
    """
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    genre = str(plan.get("genre", "spoken_word_or_general"))
    pal = plan.get("palette") or {}

    bg = hex_to_rgb(pal.get("bg", "#0B0F19"))
    surface = hex_to_rgb(pal.get("surface", "#162033"))
    accent1 = hex_to_rgb(pal.get("accent1", "#38BDF8"))
    accent2 = hex_to_rgb(pal.get("accent2", "#F59E0B"))
    muted = hex_to_rgb(pal.get("muted_text", "#94A3B8"))

    buf = bytearray(bytes(bg) * (width * height))

    # Top and bottom atmospheric vignette bands (4px horizontal row slices)
    edge_dark = blend_rgb(bg, (0, 0, 0), 0.62)
    top_band = int(height * 0.14)
    bot_band_start = int(height * 0.84)
    for y in range(0, top_band, 4):
        fill_rect(buf, width, height, 0, y, width, 4, blend_rgb(edge_dark, bg, y / max(1, top_band)))
    for y in range(bot_band_start, height, 4):
        u = (y - bot_band_start) / max(1, height - bot_band_start)
        fill_rect(buf, width, height, 0, y, width, 4, blend_rgb(bg, edge_dark, u))

    sx0, sy0, sx1, sy1 = _stage_bounds(plan)
    sw = max(64, sx1 - sx0)
    sh = max(64, sy1 - sy0)
    cx = (sx0 + sx1) // 2
    cy = (sy0 + sy1) // 2

    if genre == "latmiya_hussainiya":
        # Karbalaei chiaroscuro radial glow plate (zero instruments; reverence lock)
        for step in range(8, 0, -1):
            frac = step / 8.0
            rw = int(sw * (0.35 + 0.62 * frac))
            rh = int(sh * (0.35 + 0.62 * frac))
            glow_col = blend_rgb(surface, bg, frac * 0.85)
            fill_rect(buf, width, height, cx - rw // 2, cy - rh // 2, rw, rh, glow_col)
        draw_rect_outline(buf, width, height, sx0, sy0, sw, sh, 2, blend_rgb(surface, accent1, 0.35))
        fill_rect(buf, width, height, sx0, sy0, sw, 4, accent1)
        fill_rect(buf, width, height, sx0, sy1 - 4, sw, 4, accent2)
    elif genre == "islamic_nasheed":
        # Luminous geometric arabesque frame
        fill_rect(buf, width, height, sx0, sy0, sw, sh, blend_rgb(bg, surface, 0.72))
        draw_rect_outline(buf, width, height, sx0, sy0, sw, sh, 3, blend_rgb(surface, accent1, 0.55))
        draw_rect_outline(buf, width, height, sx0 + 14, sy0 + 14, sw - 28, sh - 28, 1, blend_rgb(surface, accent2, 0.35))
        outer_r = max(48, int(min(sw, sh) * 0.38))
        draw_arabesque_star(buf, width, height, cx, cy, outer_r, 0.0, 2, blend_rgb(surface, accent1, 0.40))
    elif genre in ("song_vocal", "instrumental_music"):
        # Design-School-themed stage frame + subtle frequency grid
        fill_rect(buf, width, height, sx0, sy0, sw, sh, blend_rgb(bg, surface, 0.80))
        grid_col = blend_rgb(surface, muted, 0.14)
        for gx in range(sx0 + 60, sx1 - 20, 80):
            fill_rect(buf, width, height, gx, sy0 + 12, 1, sh - 24, grid_col)
        for gy in range(sy0 + 48, sy1 - 20, 64):
            fill_rect(buf, width, height, sx0 + 12, gy, sw - 24, 1, grid_col)
        draw_rect_outline(buf, width, height, sx0, sy0, sw, sh, 2, blend_rgb(surface, accent1, 0.45))
        fill_rect(buf, width, height, sx0, sy0, sw, 5, accent1)
        fill_rect(buf, width, height, sx0, sy1 - 4, sw, 4, accent2)
    else:
        # Lecture / Podcast / Spoken word editorial stage + chapter timeline track
        fill_rect(buf, width, height, sx0, sy0, sw, sh, blend_rgb(bg, surface, 0.82))
        draw_rect_outline(buf, width, height, sx0, sy0, sw, sh, 2, blend_rgb(surface, accent1, 0.40))
        fill_rect(buf, width, height, sx0, sy0, sw, 4, accent1)
        # Subtle baseline ruler
        fill_rect(buf, width, height, sx0 + 32, cy, sw - 64, 2, blend_rgb(surface, muted, 0.25))

    return buf


def _sample_timeline_energy(
    study_report: Dict[str, Any],
    t_sec: float,
) -> Tuple[float, float, float, float]:
    """O(1) proportional sample of `(sub_norm, vocal_norm, perc_norm, rms_norm)` at time `t_sec`."""
    ts = study_report.get("timeline_series") or {}
    times = ts.get("times_s") or []
    n = len(times)
    if n == 0:
        return 0.35, 0.45, 0.20, 0.40
    dur = max(0.05, float((study_report.get("source") or {}).get("duration_s") or times[-1] or 1.0))
    idx = int(max(0, min(n - 1, round((t_sec / dur) * (n - 1)))))
    sub_arr = ts.get("sub_norm") or []
    voc_arr = ts.get("vocal_norm") or []
    perc_arr = ts.get("perc_norm") or []
    rms_arr = ts.get("rms_norm") or []
    sub_v = float(sub_arr[idx]) if idx < len(sub_arr) else 0.3
    voc_v = float(voc_arr[idx]) if idx < len(voc_arr) else 0.4
    perc_v = float(perc_arr[idx]) if idx < len(perc_arr) else 0.2
    rms_v = float(rms_arr[idx]) if idx < len(rms_arr) else 0.4
    return sub_v, voc_v, perc_v, rms_v


def _compute_beat_pulse(beats_s: Sequence[float], t_sec: float, decay_s: float = 0.14) -> float:
    """Compute decaying `[0.0, 1.0]` beat impulse at time `t_sec`."""
    if not beats_s:
        return 0.0
    # Binary search nearest preceding beat
    lo, hi = 0, len(beats_s) - 1
    best_dt = 999.0
    while lo <= hi:
        mid = (lo + hi) // 2
        bt = float(beats_s[mid])
        if bt <= t_sec:
            best_dt = t_sec - bt
            lo = mid + 1
        else:
            hi = mid - 1
    if best_dt < 0.0 or best_dt > 0.6:
        return 0.0
    return math.exp(-best_dt / max(0.03, decay_s))


def render_genre_motion_frame(
    plate_base: bytearray,
    plan: Dict[str, Any],
    study_report: Dict[str, Any],
    frame_idx: int,
    total_frames: int,
    fps: int,
) -> bytearray:
    """
    Clone `plate_base` at C-speed (`bytearray(plate_base)`) and update ONLY dirty rects
    inside the visual stage for the current frame.
    """
    frame = bytearray(plate_base)
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    genre = str(plan.get("genre", "spoken_word_or_general"))
    pal = plan.get("palette") or {}

    surface = hex_to_rgb(pal.get("surface", "#162033"))
    text_rgb = hex_to_rgb(pal.get("text", "#F8FAFC"))
    accent1 = hex_to_rgb(pal.get("accent1", "#38BDF8"))
    accent2 = hex_to_rgb(pal.get("accent2", "#F59E0B"))
    muted = hex_to_rgb(pal.get("muted_text", "#94A3B8"))

    t_sec = frame_idx / float(max(1, fps))
    dur_s = max(0.1, float(plan.get("duration_s") or (total_frames / float(max(1, fps)))))
    global_u = min(1.0, frame_idx / float(max(1, total_frames - 1)))

    sx0, sy0, sx1, sy1 = _stage_bounds(plan)
    sw = max(64, sx1 - sx0)
    sh = max(64, sy1 - sy0)
    cx = (sx0 + sx1) // 2
    cy = (sy0 + sy1) // 2

    sub_v, voc_v, perc_v, rms_v = _sample_timeline_energy(study_report, t_sec)
    rhythm = study_report.get("rhythm") or {}
    beats_s = rhythm.get("beats_s") or []
    beat_pulse = _compute_beat_pulse(beats_s, t_sec)

    if genre == "latmiya_hussainiya":
        # 1. Bounded drifting ember stamps inside stage (zero instruments)
        for idx in range(14):
            seed_x = ((idx * 173 + 47) % 100) / 100.0
            speed = 0.09 + (idx % 4) * 0.03
            drift_y = 1.0 - ((t_sec * speed + idx * 0.13) % 1.0)
            sway_x = math.sin(t_sec * 1.4 + idx * 0.9) * (sw * 0.03)
            ex = int(sx0 + 36 + seed_x * (sw - 72) + sway_x)
            ey = int(sy0 + 28 + drift_y * (sh - 90))
            rad = 3 + (idx % 3) * 2 + int(2 * sub_v)
            col = blend_rgb(accent2, accent1, (idx % 5) / 4.0)
            draw_filled_circle(frame, width, height, ex, ey, rad, col)

        # 2. Chest-latm 35-130 Hz pulse horizon bar & soft concentric pulse rings
        pulse_strength = min(1.0, 0.30 * sub_v + 0.70 * max(sub_v, beat_pulse))
        bar_w = int((sw - 96) * (0.25 + 0.75 * pulse_strength))
        bar_h = int(14 + 26 * pulse_strength)
        bar_col = blend_rgb(accent2, accent1, 0.45 + 0.55 * pulse_strength)
        fill_rect(frame, width, height, cx - bar_w // 2, cy - bar_h // 2, bar_w, bar_h, bar_col)
        fill_rect(frame, width, height, cx - bar_w // 2, cy - 2, bar_w, 4, text_rgb)
        ring_r = int(min(sw, sh) * (0.16 + 0.18 * pulse_strength))
        draw_ring_arc(frame, width, height, cx, cy, ring_r, 4, 1.0, blend_rgb(surface, accent1, 0.55 + 0.45 * pulse_strength))

    elif genre == "islamic_nasheed":
        # 8-point geometric arabesque star rotation + Daf pulse rings
        pulse_r = max(0.0, min(1.0, 0.45 * voc_v + 0.35 * sub_v + 0.45 * beat_pulse))
        base_r = max(44, int(min(sw, sh) * (0.26 + 0.08 * pulse_r)))
        draw_arabesque_star(frame, width, height, cx, cy, base_r, t_sec * 0.28, 4, accent1)
        draw_arabesque_star(frame, width, height, cx, cy, int(base_r * 0.72), -t_sec * 0.20, 3, accent2)
        draw_ring_arc(frame, width, height, cx, cy, int(base_r * 1.18), 5, max(0.15, voc_v), accent1, start_deg=-90.0 + t_sec * 25.0)
        draw_ring_arc(frame, width, height, cx, cy, int(base_r * 0.48), 4, max(0.20, sub_v), accent2, start_deg=90.0 - t_sec * 35.0)

    elif genre in ("song_vocal", "instrumental_music"):
        # Design-School spectrum equalizer bars (35-130 Hz, 300-3400 Hz, 4-10 kHz) + beat border + energy ribbon
        if beat_pulse > 0.35:
            b_col = blend_rgb(accent1, accent2, beat_pulse)
            draw_rect_outline(frame, width, height, sx0, sy0, sw, sh, 5, b_col)

        n_bars = 24
        margin_x = 48
        usable_w = max(120, sw - margin_x * 2)
        slot_w = usable_w // n_bars
        bar_w = max(8, int(slot_w * 0.68))
        base_y = sy1 - 54
        max_bar_h = max(48, int(sh * 0.56))

        for b_i in range(n_bars):
            frac = b_i / float(max(1, n_bars - 1))
            if frac < 0.30:
                band_v = sub_v
                b_col = accent2
            elif frac < 0.72:
                band_v = voc_v
                b_col = accent1
            else:
                band_v = perc_v
                b_col = blend_rgb(accent1, text_rgb, 0.40)
            wave_mod = 0.65 + 0.35 * abs(math.sin(t_sec * 5.2 + b_i * 0.55))
            amp = min(1.0, (0.18 + 0.82 * band_v) * wave_mod + 0.22 * beat_pulse)
            bh = max(10, int(max_bar_h * amp))
            bx = sx0 + margin_x + b_i * slot_w
            by = base_y - bh
            fill_rect(frame, width, height, bx, by, bar_w, bh, b_col)
            fill_rect(frame, width, height, bx, max(sy0 + 16, by - 8), bar_w, 4, text_rgb)

        # Energy ribbon across top third of stage
        rib_y_mid = sy0 + int(sh * 0.22)
        rib_amp = int(sh * 0.09)
        pts = 18
        prev_rx = sx0 + margin_x
        prev_ry = rib_y_mid
        for p_i in range(1, pts):
            u = p_i / float(pts - 1)
            sample_t = max(0.0, min(dur_s, t_sec - 0.6 + u * 1.2))
            _, _, _, r_val = _sample_timeline_energy(study_report, sample_t)
            rx = int(sx0 + margin_x + u * (usable_w - 8))
            ry = int(rib_y_mid - math.sin(u * math.pi * 2.0 + t_sec * 3.0) * rib_amp * (0.25 + 0.75 * r_val))
            draw_line(frame, width, height, prev_rx, prev_ry, rx, ry, 4, accent2)
            prev_rx, prev_ry = rx, ry

    else:
        # Speech-island waveform bars + chapter timeline progress + active speaker indicator
        n_bars = 20
        margin_x = 56
        usable_w = max(120, sw - margin_x * 2)
        slot_w = usable_w // n_bars
        bar_w = max(8, int(slot_w * 0.62))
        max_half_h = max(32, int(sh * 0.26))
        speech_level = max(voc_v, rms_v)

        for b_i in range(n_bars):
            env = 0.45 + 0.55 * abs(math.sin(t_sec * 6.0 + b_i * 0.48))
            half_h = max(6, int(max_half_h * (0.14 + 0.86 * speech_level) * env))
            bx = sx0 + margin_x + b_i * slot_w
            col = accent1 if (b_i % 2 == 0) else blend_rgb(accent1, accent2, 0.35)
            fill_rect(frame, width, height, bx, cy - half_h, bar_w, half_h * 2, col)

        # Active speaker indicator badge (alternates by speech island in podcast_dialogue)
        active_spk = 0
        islands = (study_report.get("speech_analysis") or {}).get("speech_islands") or []
        for idx_isl, isl in enumerate(islands):
            if float(isl.get("start_s", 0.0)) <= t_sec <= float(isl.get("end_s", 0.0)):
                active_spk = idx_isl % 2 if genre == "podcast_dialogue" else 0
                break
        badge_w = min(220, int(sw * 0.28))
        badge_h = 26
        badge_x = sx0 + 36 if active_spk == 0 else (sx1 - 36 - badge_w)
        badge_y = sy0 + 22
        badge_col = accent1 if active_spk == 0 else accent2
        fill_rect(frame, width, height, badge_x, badge_y, badge_w, badge_h, badge_col)
        draw_filled_circle(frame, width, height, badge_x + 16, badge_y + badge_h // 2, 6, text_rgb)

    # Bottom stage timeline scrubber with section markers (all genres)
    sb_x = sx0 + 36
    sb_w = max(80, sw - 72)
    sb_y = sy1 - 24
    sb_h = 10
    fill_rect(frame, width, height, sb_x, sb_y, sb_w, sb_h, blend_rgb(surface, (0, 0, 0), 0.50))
    fill_rect(frame, width, height, sb_x, sb_y, max(6, int(sb_w * global_u)), sb_h, accent1)
    for sec in study_report.get("sections") or []:
        st = float(sec.get("start_s", 0.0))
        if 0.0 < st < dur_s:
            tick_x = int(sb_x + sb_w * (st / dur_s))
            fill_rect(frame, width, height, tick_x - 1, sb_y - 3, 2, sb_h + 6, muted)

    return frame


def _ass_has_dialogue_events(ass_path: Optional[Union[str, Path]]) -> bool:
    if ass_path is None:
        return False
    p = Path(ass_path)
    if not p.is_file():
        return False
    return any(ln.startswith("Dialogue:") for ln in p.read_text(encoding="utf-8", errors="replace").splitlines())


def render_procedural_video(
    plan: Dict[str, Any],
    study_report: Dict[str, Any],
    out_silent_mp4: Union[str, Path],
    *,
    fps: Optional[int] = None,
    ass_path: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    allow_fallback_wireframe: bool = False,
) -> Dict[str, Any]:
    """
    DEPRECATED FOR PRODUCTION: Diagnostic wireframe/pixel-bar fallback renderer.
    Strictly gated behind `allow_fallback_wireframe=True` (`--fallback-wireframe-only`).
    """
    if not allow_fallback_wireframe:
        raise ValueError(
            "render_procedural_video is deprecated for production deliverables; "
            "use cinematic_montage_engine.render_cinematic_montage or pass "
            "allow_fallback_wireframe=True (--fallback-wireframe-only) for CI diagnostics only."
        )
    print(
        "DEPRECATION NOTICE: Pixel-bar wireframe rendering is strictly for "
        "--fallback-wireframe-only CI diagnostics, never as a production deliverable.",
        file=sys.stderr,
    )
    target_fps = int(fps or plan.get("fps", 30))
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    duration_s = float(plan.get("duration_s") or (study_report.get("source") or {}).get("duration_s") or 1.0)
    total_frames = max(1, int(round(duration_s * target_fps)))

    out_path = Path(out_silent_mp4).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plate_base = build_static_genre_plate(plan)
    vf_parts: List[str] = ["format=yuv420p"]
    has_text = _ass_has_dialogue_events(ass_path)
    if has_text and ass_path is not None:
        vdir = genre_director.resolve_fonts_dir(fonts_dir or (plan.get("fonts") or {}).get("fonts_dir"))
        vf_parts.insert(
            0,
            f"ass=filename='{ff_filter_escape(Path(ass_path).resolve())}':fontsdir='{ff_filter_escape(vdir)}'",
        )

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
        f"{width}x{height}",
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
        "-r",
        str(target_fps),
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-an",
        str(out_path),
    ]

    stderr_b = b""
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        assert proc.stdin is not None
        try:
            for f_idx in range(total_frames):
                frame_buf = render_genre_motion_frame(plate_base, plan, study_report, f_idx, total_frames, target_fps)
                proc.stdin.write(frame_buf)
            proc.stdin.close()
            stderr_b = proc.stderr.read() if proc.stderr else b""
            if proc.stdout:
                proc.stdout.read()
            rc = proc.wait(timeout=300)
        except Exception:
            proc.kill()
            raise

    if rc != 0:
        raise RuntimeError(f"FFmpeg procedural render failed (rc={rc}): {stderr_b.decode('utf-8', errors='replace')}")

    return {
        "video_path": str(out_path),
        "render_mode": "fallback_wireframe_diagnostic",
        "width": width,
        "height": height,
        "fps": target_fps,
        "total_frames": total_frames,
        "duration_s": round(total_frames / float(target_fps), 4),
        "has_ass_overlay": has_text,
    }


def probe_media_clip(clip_path: Union[str, Path]) -> Dict[str, Any]:
    """Inspect a local image or video clip via `ffprobe` for dimensions, aspect ratio, HDR/SDR, and duration."""
    p = Path(clip_path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        raise ValueError(f"Track A media clip does not exist: {p}")

    ext = p.suffix.lower()
    is_image = ext in IMAGE_EXTENSIONS
    if not is_image and ext not in VIDEO_EXTENSIONS:
        raise ValueError(f"Unsupported Track A media extension '{ext}' for {p.name}")

    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(p)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        check=False,
    )
    if is_image:
        w_val, h_val = 0, 0
        if proc.returncode == 0 and proc.stdout.strip():
            try:
                data = json.loads(proc.stdout)
                for st in data.get("streams") or []:
                    if st.get("codec_type") == "video":
                        w_val = int(st.get("width") or 0)
                        h_val = int(st.get("height") or 0)
                        break
            except (json.JSONDecodeError, TypeError, ValueError):
                w_val, h_val = 0, 0
        ar_val = round(w_val / float(h_val), 4) if (w_val > 0 and h_val > 0) else 1.0
        return {
            "path": str(p),
            "is_image": True,
            "is_hdr": False,
            "duration_s": 0.0,
            "fps": 30.0,
            "width": w_val,
            "height": h_val,
            "aspect_ratio": ar_val,
        }

    if proc.returncode != 0 or not proc.stdout.strip():
        raise ValueError(f"Unable to ffprobe Track A clip '{p.name}': {proc.stderr}")

    data = json.loads(proc.stdout)
    is_hdr = False
    dur_s = 0.0
    fps_val = 30.0
    w_val = 0
    h_val = 0
    fmt_info = data.get("format") or {}
    try:
        dur_s = float(fmt_info.get("duration") or 0.0)
    except (TypeError, ValueError):
        dur_s = 0.0

    for st in data.get("streams") or []:
        if st.get("codec_type") == "video":
            w_val = int(st.get("width") or 0)
            h_val = int(st.get("height") or 0)
            trc = str(st.get("color_transfer", "")).lower()
            if trc in ("smpte2084", "arib-std-b67"):
                is_hdr = True
            if dur_s <= 0.0:
                try:
                    dur_s = float(st.get("duration") or 0.0)
                except (TypeError, ValueError):
                    pass
            rfr = str(st.get("r_frame_rate", "30/1"))
            if "/" in rfr:
                num_s, den_s = rfr.split("/", 1)
                if float(den_s) > 0:
                    fps_val = float(num_s) / float(den_s)
            break

    ar_val = round(w_val / float(h_val), 4) if (w_val > 0 and h_val > 0) else 1.0
    return {
        "path": str(p),
        "is_image": False,
        "is_hdr": is_hdr,
        "duration_s": dur_s,
        "fps": round(fps_val, 3),
        "width": w_val,
        "height": h_val,
        "aspect_ratio": ar_val,
    }


def build_track_a_segment_filtergraph(
    *,
    width: int,
    height: int,
    fmt: str,
    target_fps: int = 30,
    is_hdr: bool = False,
    add_contrast_scrim: bool = True,
    scrim_opacity: float = 0.40,
) -> str:
    """
    Build uniform Track A FFmpeg video filtergraph:
    - `fps=<fps>`
    - HDR10/HLG (`smpte2084`/`arib-std-b67`) -> BT.709 SDR tone mapping
    - `scale=W:H:force_original_aspect_ratio=increase:flags=lanczos,crop=W:H,setsar=1`
    - Dark contrast scrim behind safe-zone text boxes (`16:9` or `9:16`)
    - `format=yuv420p`
    """
    filters: List[str] = [f"fps={int(target_fps)}"]
    if is_hdr:
        filters.extend([
            "zscale=t=linear:npl=100",
            "format=gbrpf32le",
            "zscale=p=bt709",
            "tonemap=hable:desat=0",
            "zscale=t=bt709:m=bt709:r=tv",
        ])

    filters.append(f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos")
    filters.append(f"crop={width}:{height}")
    filters.append("setsar=1")

    if add_contrast_scrim:
        op = max(0.30, min(0.50, float(scrim_opacity)))
        if fmt == "9:16":
            filters.append(f"drawbox=x=60:y=252:w=900:h=310:color=black@{op:.2f}:t=fill")
            filters.append(f"drawbox=x=60:y=1120:w=900:h=412:color=black@{op:.2f}:t=fill")
        else:
            filters.append(f"drawbox=x=80:y=40:w=1760:h=105:color=black@{op:.2f}:t=fill")
            filters.append(f"drawbox=x=80:y=855:w=1760:h=170:color=black@{op:.2f}:t=fill")

    filters.append("format=yuv420p")
    return ",".join(filters)


def render_track_a_media_video(
    plan: Dict[str, Any],
    media_clips: Sequence[Union[str, Path]],
    out_silent_mp4: Union[str, Path],
    *,
    fps: Optional[int] = None,
    ass_path: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Cut, loop, normalize (SDR/BT.709, Scale-to-COVER, safe-zone scrims), and concatenate local
    images/videos locked to `plan["cuts"]` and exact frame count `N = max(1, int(round(duration_s * fps)))`.
    """
    if not media_clips:
        raise ValueError("media_clips must contain at least one image or video file for Track A mode.")

    clip_metas = [probe_media_clip(c) for c in media_clips]
    fmt = str(plan.get("format", "9:16"))
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    target_fps = int(fps or plan.get("fps", 30))
    duration_s = float(plan.get("duration_s") or 1.0)
    total_frames = max(1, int(round(duration_s * target_fps)))
    add_scrim = not bool((plan.get("visual_directives") or {}).get("zero_word_active", False))

    cuts = list(plan.get("cuts") or [])
    if not cuts:
        cuts = [{"cut_index": 1, "start_s": 0.0, "end_s": duration_s, "duration_s": duration_s}]

    # Allocate exact integer frames per cut summing to `total_frames`
    raw_durs = [max(0.05, float(c.get("duration_s", duration_s / len(cuts)))) for c in cuts]
    sum_durs = max(1e-6, sum(raw_durs))
    seg_frames_list: List[int] = []
    used_frames = 0
    for idx, d in enumerate(raw_durs):
        if idx == len(raw_durs) - 1:
            f_cnt = max(1, total_frames - used_frames)
        else:
            remaining_cuts = len(raw_durs) - idx - 1
            f_cnt = max(1, int(round((d / sum_durs) * total_frames)))
            f_cnt = min(f_cnt, max(1, total_frames - used_frames - remaining_cuts))
        seg_frames_list.append(f_cnt)
        used_frames += f_cnt

    out_path = Path(out_silent_mp4).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    has_text = _ass_has_dialogue_events(ass_path)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        seg_paths: List[Path] = []
        for idx, f_cnt in enumerate(seg_frames_list):
            meta = clip_metas[idx % len(clip_metas)]
            seg_dur = f_cnt / float(target_fps)
            seg_mp4 = tmp / f"seg_{idx:03d}.mp4"
            vf_seg = build_track_a_segment_filtergraph(
                width=width,
                height=height,
                fmt=fmt,
                target_fps=target_fps,
                is_hdr=bool(meta["is_hdr"]),
                add_contrast_scrim=add_scrim,
            )

            cmd_seg: List[str] = ["ffmpeg", "-y", "-v", "error"]
            if meta["is_image"]:
                cmd_seg.extend(["-loop", "1", "-t", f"{seg_dur + 0.25:.4f}", "-i", meta["path"]])
            else:
                if float(meta["duration_s"]) <= seg_dur + 0.15:
                    cmd_seg.extend(["-stream_loop", "-1"])
                cmd_seg.extend(["-i", meta["path"]])

            cmd_seg.extend([
                "-vf",
                f"{vf_seg},tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={f_cnt},setpts=PTS-STARTPTS",
                "-frames:v",
                str(f_cnt),
                "-r",
                str(target_fps),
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
                "-pix_fmt",
                "yuv420p",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-colorspace",
                "bt709",
                "-an",
                str(seg_mp4),
            ])
            res_seg = subprocess.run(cmd_seg, capture_output=True, text=True, encoding="utf-8", timeout=120, check=False)
            if res_seg.returncode != 0:
                raise RuntimeError(f"Track A segment {idx} normalization failed: {res_seg.stderr}")
            seg_paths.append(seg_mp4)

        concat_list = tmp / "concat_list.txt"
        concat_lines = [f"file '{str(p).replace(chr(92), '/')}'" for p in seg_paths]
        concat_list.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        vf_final_parts: List[str] = [
            f"fps={target_fps}",
            "tpad=stop_mode=clone:stop_duration=0.5",
            f"trim=end_frame={total_frames}",
            "setpts=PTS-STARTPTS",
        ]
        if has_text and ass_path is not None:
            vdir = genre_director.resolve_fonts_dir(fonts_dir or (plan.get("fonts") or {}).get("fonts_dir"))
            vf_final_parts.append(
                f"ass=filename='{ff_filter_escape(Path(ass_path).resolve())}':fontsdir='{ff_filter_escape(vdir)}'"
            )
        vf_final_parts.append("format=yuv420p")

        cmd_cat = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-vf",
            ",".join(vf_final_parts),
            "-frames:v",
            str(total_frames),
            "-r",
            str(target_fps),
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
            "-an",
            str(out_path),
        ]
        res_cat = subprocess.run(cmd_cat, capture_output=True, text=True, encoding="utf-8", timeout=180, check=False)
        if res_cat.returncode != 0:
            raise RuntimeError(f"Track A concat/overlay failed: {res_cat.stderr}")

    return {
        "video_path": str(out_path),
        "width": width,
        "height": height,
        "fps": target_fps,
        "total_frames": total_frames,
        "duration_s": round(total_frames / float(target_fps), 4),
        "segment_count": len(seg_frames_list),
        "clip_count": len(clip_metas),
        "has_ass_overlay": has_text,
    }


def mux_immutable_audio_spine(
    silent_video_mp4: Union[str, Path],
    source_audio_path: Union[str, Path],
    out_final_mp4: Union[str, Path],
    *,
    study_report: Dict[str, Any],
    plan: Dict[str, Any],
    preserve_raw_gain: bool = False,
    normalize_voice: bool = False,
) -> Dict[str, Any]:
    """
    Mux the unwarped source audio spine onto the rendered video stream.
    NEVER uses `atempo`, pitch-shifting, `loudnorm`, or `acompressor`.
    For `lecture_khutbah` (or `normalize_voice=True`) when `integrated_lufs` deviates
    by `> 1.0 LU` and `preserve_raw_gain` is False, applies strictly linear fixed gain
    (`-af "volume=<delta>dB"` clamped so `true_peak <= -1.0 dBTP`).
    """
    vid_p = Path(silent_video_mp4).resolve()
    aud_p = Path(source_audio_path).resolve()
    out_p = Path(out_final_mp4).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    genre = str(plan.get("genre") or "spoken_word_or_general")
    audio_policy = dict(plan.get("audio_policy") or {})
    loud = dict(study_report.get("loudness") or {})
    dur_s = float((study_report.get("source") or {}).get("duration_s") or plan.get("duration_s") or 1.0)

    in_lufs = float(loud.get("integrated_lufs", -16.0))
    tp_dbtp = float(loud.get("true_peak_dbtp", -1.0))
    is_silent = bool(loud.get("is_silent", False))

    allow_voice_norm = (genre == "lecture_khutbah" or bool(normalize_voice)) and not bool(preserve_raw_gain)
    target_lufs = float(audio_policy.get("voice_spine_target_lufs") or -16.0)
    linear_gain_db = 0.0
    if allow_voice_norm and not is_silent and abs(target_lufs - in_lufs) > 1.0:
        desired = target_lufs - in_lufs
        max_headroom_gain = max(0.0, -1.0 - tp_dbtp)
        linear_gain_db = round(min(desired, max_headroom_gain) if desired > 0 else desired, 3)

    af_str = f"volume={linear_gain_db:.3f}dB" if abs(linear_gain_db) > 0.01 else ""

    cmd: List[str] = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        str(vid_p),
        "-i",
        str(aud_p),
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
        "48000",
        "-ac",
        "2",
    ]
    if af_str:
        cmd.extend(["-af", af_str])
    cmd.extend([
        "-t",
        f"{dur_s:.4f}",
        "-movflags",
        "+faststart",
        str(out_p),
    ])

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=180, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Immutable audio spine mux failed: {proc.stderr}")

    return {
        "mp4_path": str(out_p),
        "immutable_spine": True,
        "dynamic_compression_applied": False,
        "tempo_warp_applied": False,
        "preserve_raw_gain": bool(preserve_raw_gain),
        "linear_gain_db": float(linear_gain_db),
        "source_integrated_lufs": in_lufs,
        "target_lufs": target_lufs if allow_voice_norm else None,
        "audio_filter": af_str or "none",
    }


def _extract_audit_keyframes(mp4_path: Path, duration_s: float, out_dir: Path) -> Dict[str, str]:
    """Extract full-resolution Start, Mid, Climax, and End PNG keyframes for visual inspection."""
    out_dir.mkdir(parents=True, exist_ok=True)
    marks = (
        ("Start", min(0.05, max(0.0, duration_s * 0.05))),
        ("Mid", max(0.0, duration_s * 0.50)),
        ("Climax", max(0.0, duration_s * 0.75)),
        ("End", max(0.0, duration_s - 0.12)),
    )
    extracted: Dict[str, str] = {}
    for label, ts in marks:
        png_p = out_dir / f"keyframe_{label.lower()}.png"
        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-ss",
            f"{ts:.3f}",
            "-i",
            str(mp4_path),
            "-frames:v",
            "1",
            str(png_p),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
        if res.returncode == 0 and png_p.is_file():
            extracted[label] = str(png_p.resolve())
    return extracted


def _audit_ass_quote_safe(
    ass_path: Path,
    *,
    fmt: str,
    fonts_dir: Path,
    max_samples: int = 16,
) -> Dict[str, Any]:
    """Run dual-geometry `libass` pixel-bbox & `fontselect:` audit using quote-safe `ff_filter_escape`."""
    presets = genre_director.load_genre_presets()["formats"]
    if fmt not in presets:
        raise ValueError(f"Unsupported format {fmt!r}")
    fspec = presets[fmt]
    width = int(fspec["width"])
    height = int(fspec["height"])
    safe_box = fspec["safe_box"]

    lines = ass_path.read_text(encoding="utf-8").splitlines()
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
                parsed_events.append((
                    len(parsed_events),
                    genre_director._parse_ass_time(parts[1]),  # pylint: disable=protected-access
                    genre_director._parse_ass_time(parts[2]),  # pylint: disable=protected-access
                    parts[3].strip(),
                    ln,
                ))

    if not parsed_events:
        return {
            "passed": True,
            "format": fmt,
            "checked_frames": 0,
            "fontselect_checked": "skipped_no_text_events",
            "fontselect": [],
            "violations": [],
            "warnings": ["No Dialogue events found (zero-word mode)."],
        }

    violations: List[str] = []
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
        norm_ln = genre_director._normalize_probe_ass_line(raw_dialogue)  # pylint: disable=protected-access
        parts = norm_ln.split(",", 9)
        parts[1] = genre_director._format_ass_time(slot_idx * slot_dur)  # pylint: disable=protected-access
        parts[2] = genre_director._format_ass_time((slot_idx + 1) * slot_dur)  # pylint: disable=protected-access
        probe_lines.append(",".join(parts))

    total_probe_dur = len(sampled) * slot_dur
    frame_size = width * height
    frame_reports: List[Dict[str, Any]] = []
    fontselect_lines: List[str] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        probe_ass = Path(tmpdir) / "probe.ass"
        probe_ass.write_text("\n".join(probe_lines) + "\n", encoding="utf-8")
        vf = f"ass=filename='{ff_filter_escape(probe_ass)}':fontsdir='{ff_filter_escape(fonts_dir)}'"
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
            if any(fb in fs_ln for fb in ("-> Arial", "-> Tahoma", "-> DejaVu", "-> Segoe")) or "missing glyph" in low_fs or "glyph 0x" in low_fs:
                violations.append(f"libass font fallback detected: {fs_ln}")

        raw_out = proc.stdout
        for idx, (orig_idx, s_t, e_t, style_name, _) in enumerate(sampled):
            chunk = raw_out[idx * frame_size : (idx + 1) * frame_size]
            bbox = genre_director._scan_gray_bbox(chunk, width=width, height=height)  # pylint: disable=protected-access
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


def audit_rendered_output(
    mp4_path: Union[str, Path],
    *,
    source_audio_path: Union[str, Path],
    ass_path: Optional[Union[str, Path]] = None,
    fmt: Optional[str] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    extract_keyframes_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Forensic post-render verification:
    - Stream-level `ffprobe` checks BOTH `video_stream.duration` AND `audio_stream.duration`
      individually against `source_audio_duration_s` (`<= 0.1s` tolerance), plus `h264`, `yuv420p`, `(W, H)`, `aac 48000 Hz`.
    - Runs `ebur128` loudness audit on output MP4.
    - Runs `libass` `fontselect:` + dual-geometry safe-zone check when ASS has `Dialogue:` events,
      or explicitly records `fontselect_checked: "skipped_no_text_events"` when 0 text events exist.
    - Optionally extracts full-resolution Start/Mid/Climax/End PNG keyframes.
    """
    mp4_p = Path(mp4_path).expanduser().resolve()
    if not mp4_p.is_file():
        raise FileNotFoundError(f"Rendered MP4 does not exist: {mp4_p}")
    src_meta = audio_study.probe_audio_file(source_audio_path)
    source_dur_s = float(src_meta["duration_s"])

    probe_proc = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(mp4_p)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )
    if probe_proc.returncode != 0 or not probe_proc.stdout.strip():
        raise RuntimeError(f"ffprobe failed on rendered MP4 '{mp4_p.name}': {probe_proc.stderr}")
    probe_data = json.loads(probe_proc.stdout)

    streams = probe_data.get("streams") or []
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    fmt_info = probe_data.get("format") or {}

    violations: List[str] = []
    if len(v_streams) != 1:
        violations.append(f"Expected exactly 1 video stream, found {len(v_streams)}.")
    if len(a_streams) != 1:
        violations.append(f"Expected exactly 1 audio stream, found {len(a_streams)}.")

    vs = v_streams[0] if v_streams else {}
    as_ = a_streams[0] if a_streams else {}

    v_codec = str(vs.get("codec_name", ""))
    v_pix = str(vs.get("pix_fmt", ""))
    v_w = int(vs.get("width", 0) or 0)
    v_h = int(vs.get("height", 0) or 0)
    a_codec = str(as_.get("codec_name", ""))
    a_sr = int(as_.get("sample_rate", 0) or 0)

    formats_spec = genre_director.load_genre_presets()["formats"]
    if fmt in formats_spec:
        fmt_resolved = fmt
    elif v_w == v_h:
        fmt_resolved = "1:1"
    elif v_h > v_w and abs((v_w / float(max(1, v_h))) - 0.8) < 0.08:
        fmt_resolved = "4:5"
    else:
        fmt_resolved = "16:9" if v_w >= v_h else "9:16"
    exp_w = int(formats_spec[fmt_resolved]["width"])
    exp_h = int(formats_spec[fmt_resolved]["height"])

    if v_codec != "h264":
        violations.append(f"Expected video codec 'h264', got {v_codec!r}.")
    if v_pix != "yuv420p":
        violations.append(f"Expected video pix_fmt 'yuv420p', got {v_pix!r}.")
    if (v_w, v_h) != (exp_w, exp_h):
        violations.append(f"Expected dimensions {exp_w}x{exp_h} for {fmt_resolved}, got {v_w}x{v_h}.")
    if a_codec != "aac":
        violations.append(f"Expected audio codec 'aac', got {a_codec!r}.")
    if a_sr != 48000:
        violations.append(f"Expected audio sample_rate 48000 Hz, got {a_sr}.")

    v_dur = float(vs.get("duration") or fmt_info.get("duration") or 0.0)
    a_dur = float(as_.get("duration") or fmt_info.get("duration") or 0.0)
    v_delta = abs(v_dur - source_dur_s)
    a_delta = abs(a_dur - source_dur_s)
    if v_delta > 0.1:
        violations.append(f"Video stream duration {v_dur:.4f}s deviates from source audio {source_dur_s:.4f}s by {v_delta:.4f}s (>0.1s).")
    if a_delta > 0.1:
        violations.append(f"Audio stream duration {a_dur:.4f}s deviates from source audio {source_dur_s:.4f}s by {a_delta:.4f}s (>0.1s).")

    ebur = audio_study.measure_ebur128_ffmpeg(mp4_p)

    ass_audit: Optional[Dict[str, Any]] = None
    fontselect_checked = "skipped_no_text_events"
    fontselect_list: List[str] = []
    if ass_path is not None and Path(ass_path).is_file():
        ass_p = Path(ass_path).resolve()
        vdir = genre_director.resolve_fonts_dir(fonts_dir)
        needs_quote_safe_probe = ("'" in str(ass_p)) or ("'" in str(vdir))
        if needs_quote_safe_probe:
            ass_audit = _audit_ass_quote_safe(ass_p, fmt=fmt_resolved, fonts_dir=vdir)
        else:
            ass_audit = genre_director.audit_ass_safe_zone_dual(
                ass_p,
                fmt=fmt_resolved,
                fonts_dir=vdir,
            )
        fontselect_checked = str(ass_audit.get("fontselect_checked", "skipped_no_text_events"))
        fontselect_list = list(ass_audit.get("fontselect") or [])
        if not ass_audit.get("passed", False):
            violations.extend(str(v) for v in (ass_audit.get("violations") or []))

    keyframes: Dict[str, str] = {}
    if extract_keyframes_dir is not None:
        keyframes = _extract_audit_keyframes(mp4_p, v_dur or source_dur_s, Path(extract_keyframes_dir).resolve())

    return {
        "passed": len(violations) == 0,
        "mp4_path": str(mp4_p),
        "source_audio_path": src_meta["path"],
        "format": fmt_resolved,
        "expected_dimensions": [exp_w, exp_h],
        "video_stream": {
            "codec_name": v_codec,
            "pix_fmt": v_pix,
            "width": v_w,
            "height": v_h,
            "duration_s": round(v_dur, 4),
            "duration_delta_s": round(v_delta, 4),
        },
        "audio_stream": {
            "codec_name": a_codec,
            "sample_rate_hz": a_sr,
            "duration_s": round(a_dur, 4),
            "duration_delta_s": round(a_delta, 4),
        },
        "source_audio_duration_s": round(source_dur_s, 4),
        "ebur128": ebur,
        "fontselect_checked": fontselect_checked,
        "fontselect": fontselect_list,
        "ass_audit": ass_audit,
        "keyframes": keyframes,
        "violations": violations,
    }
