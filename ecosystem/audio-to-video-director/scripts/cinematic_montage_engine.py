#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cinematic Montage Engine (`cinematic_montage_engine.py`) — v2.0.0 Default 0-Credit Renderer.

Pure Python 3.9+ standard library + FFmpeg/FFprobe (+ optional local headless Edge/Chrome):
- 3-Priority Visual Plate Resolver (`resolve_or_build_visual_plates`):
  1. User-supplied local photos, Nano Banana 3 stills, or local video clips (`--media-clips` / `--plates-dir`)
  2. Auto-enabled Headless HTML5/SVG/Canvas2D Cinema Plates (`0` credits, `15s` timeout, captured logs)
  3. Offline/CI `0`-Credit FFmpeg Cinema Plate Generator (`geq` chiaroscuro, `gblur` bloom, organic `noise`)
- Source Unification & `2x`-Oversampled Zero-Jitter `zoompan`:
  * HDR10/HLG -> BT.709 SDR tone-mapping (`zscale + tonemap=hable`)
  * Single-frame `2*W x 2*H` `zoompan` -> `lanczos` downsample (`0` jitter, alternating push/pull/drift)
  * Video clips normalized to CFR `24/30fps`, Scale-to-COVER, exposure/WB match
- Cohesive Finishing & Safe `xfade` Tree-Batching:
  * Clamped `xfade` transitions (hard-cut fallback `< 0.10s`, tree-batching `> 12` cuts)
  * Style color grade, unified film grain, optical vignette, translucent safe-zone contrast scrim
  * `libass` RTL burn-in (`Scheherazade New` & `Noto Kufi Arabic` / OFL fallbacks)
  * `H.264 High@L4.2`, `yuv420p`, `bt709`, `+faststart`
- Cinematic Audio Spine (`mux_cinematic_audio_spine`):
  * Unwarped immutable primary spine (zero `atempo`, pitch-shift, `loudnorm`, or `acompressor`)
  * Opt-in `48 kHz` atmospheric room-tone/wind bed ducked `-20dB..-25dB` under speech
"""

from __future__ import annotations

import array
import concurrent.futures
import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

# Resolve CineFlow v12.0.0 art-direction & lighting/sound sibling modules
# Prefer repo root `scripts/` inside monorepo, falling back to `_SELF_DIR` standalone.
_SELF_DIR = Path(__file__).resolve().parent
_REPO_SCRIPTS_DIR = _SELF_DIR.parent.parent.parent / "scripts"
if str(_SELF_DIR) not in sys.path:
    sys.path.insert(0, str(_SELF_DIR))
if _REPO_SCRIPTS_DIR.is_dir() and str(_REPO_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_REPO_SCRIPTS_DIR))
try:
    import art_direction_compositor as _art_comp  # type: ignore
    import story_lighting_sound_director as _sls_dir  # type: ignore
except ImportError:  # pragma: no cover - optional fallback for stripped mirrors
    _art_comp = None
    _sls_dir = None
try:
    import post_production_engine as _post_eng  # type: ignore
except ImportError:  # pragma: no cover - optional fallback for stripped mirrors
    _post_eng = None

ALLOWED_XFADE_TYPES: Tuple[str, ...] = (
    "fade",
    "fadeblack",
    "fadewhite",
    "fadefast",
    "fadeslow",
    "fadegrays",
    "dissolve",
    "hblur",
    "zoomin",
    "radial",
)


def _classify_asset_orientation(meta: Dict[str, Any]) -> str:
    ar = float(meta.get("aspect_ratio") or 1.0)
    if ar <= 0.85:
        return "portrait"
    if ar >= 1.15:
        return "landscape"
    return "square"


def _is_cross_aspect(meta: Dict[str, Any], target_w: int, target_h: int) -> bool:
    t_ar = target_w / float(max(1, target_h))
    c_ori = _classify_asset_orientation(meta)
    if t_ar > 1.25 and c_ori == "portrait":
        return True
    if t_ar < 0.80 and c_ori == "landscape":
        return True
    return False

import audio_study  # noqa: E402
import genre_director  # noqa: E402
import procedural_renderer  # noqa: E402


def _hex_to_rgb_floats(hex_color: str) -> Tuple[float, float, float]:
    r, g, b = procedural_renderer.hex_to_rgb(hex_color)
    return r / 255.0, g / 255.0, b / 255.0


def _find_headless_browser() -> Optional[str]:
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
            base_p = Path(base_val)
            candidates.extend([
                base_p / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                base_p / "Google" / "Chrome" / "Application" / "chrome.exe",
            ])

    candidates.extend([
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/chromium"),
        Path("/usr/bin/chromium-browser"),
    ])

    for cand_p in candidates:
        if cand_p.is_file():
            return str(cand_p.resolve())
    return None


def _build_html_cinema_plate(
    *,
    width: int,
    height: int,
    plate_idx: int,
    genre: str,
    palette: Dict[str, str],
    reverence: bool,
) -> str:
    """Build a self-contained, zero-text, layered HTML5+SVG+Canvas2D atmospheric cinema plate."""
    bg = palette.get("bg", "#080708")
    surface = palette.get("surface", "#1A0E10")
    accent1 = palette.get("accent1", "#C9A24D")
    accent2 = palette.get("accent2", "#B91C1C")
    muted = palette.get("muted_text", "#D6C7B2")

    is_sacred = reverence or genre in ("latmiya_hussainiya", "islamic_nasheed")
    is_editorial = genre in ("lecture_khutbah", "podcast_dialogue", "spoken_word_or_general")

    # Vary light direction & architectural composition across plate_idx (0..7)
    beam_angle = -24 + (plate_idx % 4) * 14
    glow_x = 50 + ((plate_idx % 3) - 1) * 16
    glow_y = 38 + (plate_idx % 2) * 14
    arch_scale = 0.85 + (plate_idx % 3) * 0.12
    seed_offset = plate_idx * 37 + 11

    if is_sacred:
        # Architectural arches, chiaroscuro volumetric rays, crescent / arabesque filigree, subtle ember motes
        arch_svg = ""
        if plate_idx % 3 == 0:
            # Pointed stone colonnade arches
            arch_svg = f"""
            <g opacity="0.55" transform="translate({width * 0.5}, {height * 0.52}) scale({arch_scale}) translate({-width * 0.5}, {-height * 0.52})">
              <path d="M {width*0.14} {height} L {width*0.14} {height*0.42} Q {width*0.14} {height*0.24} {width*0.50} {height*0.16} Q {width*0.86} {height*0.24} {width*0.86} {height*0.42} L {width*0.86} {height} Z" fill="none" stroke="{accent1}" stroke-width="2.5" stroke-opacity="0.38"/>
              <path d="M {width*0.23} {height} L {width*0.23} {height*0.45} Q {width*0.23} {height*0.30} {width*0.50} {height*0.23} Q {width*0.77} {height*0.30} {width*0.77} {height*0.45} L {width*0.77} {height} Z" fill="url(#archFill)" stroke="{accent1}" stroke-width="1.4" stroke-opacity="0.28"/>
              <line x1="{width*0.14}" y1="{height*0.42}" x2="{width*0.14}" y2="{height}" stroke="{surface}" stroke-width="18" stroke-opacity="0.7"/>
              <line x1="{width*0.86}" y1="{height*0.42}" x2="{width*0.86}" y2="{height}" stroke="{surface}" stroke-width="18" stroke-opacity="0.7"/>
            </g>
            """
        elif plate_idx % 3 == 1:
            # Geometric 8-fold arabesque rosette + crescent silhouette
            cx, cy = int(width * 0.5), int(height * 0.45)
            r_outer = int(min(width, height) * 0.28)
            r_inner = int(r_outer * 0.72)
            arch_svg = f"""
            <g opacity="0.42" transform="translate({cx},{cy})">
              <rect x="{-r_outer}" y="{-r_outer}" width="{r_outer*2}" height="{r_outer*2}" fill="none" stroke="{accent1}" stroke-width="2" stroke-opacity="0.45"/>
              <rect x="{-r_outer}" y="{-r_outer}" width="{r_outer*2}" height="{r_outer*2}" transform="rotate(45)" fill="none" stroke="{accent1}" stroke-width="2" stroke-opacity="0.45"/>
              <circle cx="0" cy="0" r="{r_inner}" fill="none" stroke="{accent2}" stroke-width="1.6" stroke-opacity="0.35"/>
              <circle cx="0" cy="0" r="{int(r_outer*1.18)}" fill="none" stroke="{accent1}" stroke-width="1" stroke-dasharray="10 14" stroke-opacity="0.35"/>
              <path d="M {-r_inner*0.35} {-r_inner*0.2} A {r_inner*0.42} {r_inner*0.42} 0 1 0 {r_inner*0.22} {r_inner*0.32} A {r_inner*0.34} {r_inner*0.34} 0 1 1 {-r_inner*0.35} {-r_inner*0.2} Z" fill="{accent1}" fill-opacity="0.22"/>
            </g>
            """
        else:
            # Sanctuary lantern silhouette + twin side columns + soft horizon glow
            cx, cy = int(width * 0.5), int(height * 0.36)
            arch_svg = f"""
            <g opacity="0.52">
              <rect x="{width*0.08}" y="0" width="{width*0.09}" height="{height}" fill="{surface}" fill-opacity="0.82"/>
              <rect x="{width*0.83}" y="0" width="{width*0.09}" height="{height}" fill="{surface}" fill-opacity="0.82"/>
              <line x1="{cx}" y1="0" x2="{cx}" y2="{cy - 44}" stroke="{accent1}" stroke-width="2" stroke-opacity="0.42"/>
              <polygon points="{cx},{cy-44} {cx+34},{cy} {cx+24},{cy+68} {cx-24},{cy+68} {cx-34},{cy}" fill="url(#lanternGlow)" stroke="{accent1}" stroke-width="1.8" stroke-opacity="0.55"/>
              <ellipse cx="{cx}" cy="{height*0.80}" rx="{width*0.36}" ry="{height*0.04}" fill="url(#floorGlow)" opacity="0.45"/>
            </g>
            """
        particle_hue = accent1 if plate_idx % 2 == 0 else accent2
        particle_count = 64
    elif is_editorial:
        # Clean architectural studio panels + gobo window light shafts + calm depth
        arch_svg = f"""
        <g opacity="0.45">
          <rect x="{width*0.10}" y="{height*0.12}" width="{width*0.36}" height="{height*0.76}" rx="12" fill="{surface}" fill-opacity="0.55" stroke="{accent1}" stroke-opacity="0.22" stroke-width="1.5"/>
          <rect x="{width*0.54}" y="{height*0.16}" width="{width*0.36}" height="{height*0.68}" rx="12" fill="{surface}" fill-opacity="0.40" stroke="{muted}" stroke-opacity="0.16" stroke-width="1"/>
          <line x1="{width*0.12}" y1="{height*0.50}" x2="{width*0.88}" y2="{height*0.50}" stroke="{accent1}" stroke-opacity="0.18" stroke-width="1.5"/>
          <circle cx="{width*(0.30 + (plate_idx%3)*0.2)}" cy="{height*0.44}" r="{int(min(width,height)*0.22)}" fill="none" stroke="{accent2}" stroke-opacity="0.20" stroke-width="1.5"/>
        </g>
        """
        particle_hue = accent1
        particle_count = 28
    else:
        # Energetic architectural prisms & volumetric light ribbons for music / song_vocal
        arch_svg = f"""
        <g opacity="0.58">
          <polygon points="{width*0.15},{height*0.75} {width*0.48},{height*0.18} {width*0.85},{height*0.75}" fill="none" stroke="{accent1}" stroke-width="2.5" stroke-opacity="0.45"/>
          <polygon points="{width*0.24},{height*0.70} {width*0.50},{height*0.26} {width*0.76},{height*0.70}" fill="url(#archFill)" stroke="{accent2}" stroke-width="1.8" stroke-opacity="0.40"/>
          <circle cx="{width*0.5}" cy="{height*0.48}" r="{int(min(width,height)*0.26)}" fill="none" stroke="{accent1}" stroke-width="1.5" stroke-opacity="0.32"/>
          <line x1="0" y1="{height*0.62}" x2="{width}" y2="{height*0.62}" stroke="{accent2}" stroke-width="1.5" stroke-opacity="0.26"/>
        </g>
        """
        particle_hue = accent2 if plate_idx % 2 else accent1
        particle_count = 54

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    background: {bg};
  }}
  .stage {{
    position: relative;
    width: {width}px;
    height: {height}px;
    background:
      radial-gradient(circle at {glow_x}% {glow_y}%, {surface} 0%, {bg} 62%, #030305 100%);
  }}
  .beam {{
    position: absolute;
    left: {glow_x - 24}%;
    top: -15%;
    width: 48%;
    height: 135%;
    transform: rotate({beam_angle}deg);
    background: linear-gradient(180deg, {accent1}42 0%, {accent2}22 45%, transparent 88%);
    filter: blur(42px);
    pointer-events: none;
  }}
  .beam-2 {{
    position: absolute;
    left: {100 - glow_x - 18}%;
    top: -10%;
    width: 34%;
    height: 120%;
    transform: rotate({-beam_angle * 0.7:.1f}deg);
    background: linear-gradient(180deg, {accent2}30 0%, {accent1}14 50%, transparent 90%);
    filter: blur(54px);
    pointer-events: none;
  }}
  svg, canvas {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
  }}
  .vignette {{
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse at 50% 48%, transparent 40%, rgba(0,0,0,0.72) 100%);
    pointer-events: none;
  }}
</style>
</head>
<body>
  <div class="stage">
    <div class="beam"></div>
    <div class="beam-2"></div>
    <svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="archFill" cx="50%" cy="42%" r="55%">
          <stop offset="0%" stop-color="{accent1}" stop-opacity="0.14"/>
          <stop offset="65%" stop-color="{surface}" stop-opacity="0.32"/>
          <stop offset="100%" stop-color="{bg}" stop-opacity="0.05"/>
        </radialGradient>
        <radialGradient id="lanternGlow" cx="50%" cy="50%" r="55%">
          <stop offset="0%" stop-color="{accent1}" stop-opacity="0.72"/>
          <stop offset="100%" stop-color="{accent2}" stop-opacity="0.12"/>
        </radialGradient>
        <radialGradient id="floorGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="{accent1}" stop-opacity="0.28"/>
          <stop offset="100%" stop-color="{bg}" stop-opacity="0"/>
        </radialGradient>
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" seed="{seed_offset}" result="n"/>
          <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.045 0"/>
        </filter>
      </defs>
      {arch_svg}
      <rect width="{width}" height="{height}" filter="url(#grain)" opacity="0.55"/>
    </svg>
    <canvas id="motes" width="{width}" height="{height}"></canvas>
    <div class="vignette"></div>
  </div>
  <script>
    (function() {{
      var c = document.getElementById('motes');
      var ctx = c.getContext('2d');
      var W = {width}, H = {height};
      var seed = {seed_offset};
      function rnd() {{
        seed = (seed * 1664525 + 1013904223) >>> 0;
        return seed / 4294967296;
      }}
      // Soft atmospheric mist clouds (full-canvas fill so zero rect seam edges)
      for (var b = 0; b < 4; b++) {{
        var bx = W * (0.25 + rnd() * 0.50);
        var by = H * (0.30 + b * 0.13);
        var br = Math.min(W, H) * (0.32 + rnd() * 0.18);
        var grad = ctx.createRadialGradient(bx, by, 4, bx, by, br);
        grad.addColorStop(0, '{accent1}24');
        grad.addColorStop(0.55, '{surface}20');
        grad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, W, H);
      }}
      // Soft bokeh / ember dust motes
      for (var i = 0; i < {particle_count}; i++) {{
        var px = rnd() * W;
        var py = H * (0.14 + rnd() * 0.74);
        var pr = 1.5 + rnd() * 9.0;
        var alpha = 0.08 + rnd() * 0.28;
        var g = ctx.createRadialGradient(px, py, 0, px, py, pr * 2.2);
        g.addColorStop(0, '{particle_hue}');
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.globalAlpha = alpha;
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(px, py, pr * 2.2, 0, Math.PI * 2);
        ctx.fill();
      }}
    }})();
  </script>
</body>
</html>
"""


def _generate_ffmpeg_cinema_plate(
    *,
    width: int,
    height: int,
    plate_idx: int,
    palette: Dict[str, str],
    out_png: Path,
) -> bool:
    """Generate a single 0-credit atmospheric cinema plate purely via FFmpeg C-speed filters."""
    bg_r, bg_g, bg_b = procedural_renderer.hex_to_rgb(palette.get("bg", "#080708"))
    sf_r, sf_g, sf_b = procedural_renderer.hex_to_rgb(palette.get("surface", "#1A0E10"))
    a1_r, a1_g, a1_b = procedural_renderer.hex_to_rgb(palette.get("accent1", "#C9A24D"))
    a2_r, a2_g, a2_b = procedural_renderer.hex_to_rgb(palette.get("accent2", "#B91C1C"))

    cx_frac = 0.36 + 0.14 * (plate_idx % 3)
    cy_frac = 0.35 + 0.12 * (plate_idx % 2)
    beam_slope = -0.35 + 0.22 * (plate_idx % 4)
    # Build smooth radial chiaroscuro + diagonal volumetric light shaft in FFmpeg geq
    # Normalized coords nx = X/W, ny = Y/H
    rad_expr = f"exp(-4.5*((X/W-{cx_frac:.2f})*(X/W-{cx_frac:.2f})+(Y/H-{cy_frac:.2f})*(Y/H-{cy_frac:.2f})))"
    beam_expr = f"0.35*exp(-18.0*pow((X/W-{cx_frac:.2f})-({beam_slope:.2f})*(Y/H-0.1),2))*(1-0.65*Y/H)"
    blend_expr = f"clip({rad_expr}+{beam_expr},0,1)"

    r_expr = f"clip({bg_r}+({sf_r}-{bg_r})*0.75*{blend_expr}+({a1_r}-{sf_r})*0.35*pow({blend_expr},2),0,255)"
    g_expr = f"clip({bg_g}+({sf_g}-{bg_g})*0.75*{blend_expr}+({a1_g}-{sf_g})*0.30*pow({blend_expr},2)+({a2_g}-{bg_g})*0.08*{rad_expr},0,255)"
    b_expr = f"clip({bg_b}+({sf_b}-{bg_b})*0.75*{blend_expr}+({a1_b}-{sf_b})*0.28*pow({blend_expr},2)+({a2_b}-{bg_b})*0.10*{rad_expr},0,255)"

    vf = (
        f"geq=r='{r_expr}':g='{g_expr}':b='{b_expr}',"
        f"gblur=sigma=10,"
        f"noise=alls=7:allf=t+u,"
        f"vignette=angle=PI/4.5"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"color=c=black:s={width}x{height}:r=1:d=1",
        "-vf",
        vf,
        "-frames:v",
        "1",
        str(out_png),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30, check=False)
    return proc.returncode == 0 and out_png.is_file() and out_png.stat().st_size > 10240


def _interleave_hybrid_plates(
    video_metas: Sequence[Dict[str, Any]],
    still_metas: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Interleave video clips and still plates so high-energy/alternating cuts use real motion video."""
    out: List[Dict[str, Any]] = []
    v_list = list(video_metas)
    s_list = list(still_metas)
    max_len = max(len(v_list), len(s_list))
    for i in range(max_len):
        if i < len(v_list):
            out.append(v_list[i])
        if i < len(s_list):
            out.append(s_list[i])
    return out


def _compute_video_clip_seek_s(clip_dur_s: float, seg_dur_s: float, reuse_idx: int) -> float:
    """Step forward across a longer video clip on repeated cuts so B-roll never replays t=0.0s."""
    if reuse_idx <= 0 or clip_dur_s <= seg_dur_s + 0.5:
        return 0.0
    max_start = max(0.1, clip_dur_s - seg_dur_s)
    return round((reuse_idx * seg_dur_s) % max_start, 3)


def resolve_or_build_visual_plates(
    plan: Dict[str, Any],
    *,
    media_clips: Optional[Sequence[Union[str, Path]]] = None,
    video_clips: Optional[Sequence[Union[str, Path]]] = None,
    plates_dir: Optional[Union[str, Path]] = None,
    cache_dir: Optional[Union[str, Path]] = None,
    enable_html_plates: bool = True,
    plate_count: int = 6,
    strict_aspect_match: bool = False,
) -> Dict[str, Any]:
    """
    Resolve real visual plates in 3 strict priorities (`0` credits by default):
    1. User-supplied `--media-clips`, `--video-clips`, or `--plates-dir` (`Track A` local media / hybrid)
       with automatic orientation partitioning and optional `--strict-aspect-match` enforcement.
    2. Auto-enabled Headless HTML/SVG/Canvas Cinema Plates via local Edge/Chrome (`> 20 KB` verified)
    3. Offline/CI FFmpeg atmospheric chiaroscuro Cinema Plates (zero Python pixel bars)
    """
    target_w = int(plan.get("width", 1080))
    target_h = int(plan.get("height", 1920))
    collected: List[Union[str, Path]] = []
    if video_clips:
        collected.extend(video_clips)
    if media_clips:
        collected.extend(media_clips)
    if plates_dir is not None and str(plates_dir).strip():
        p_dir = Path(plates_dir).expanduser().resolve()
        if not p_dir.is_dir():
            raise ValueError(f"plates_dir does not exist or is not a directory: {p_dir}")
        valid_exts = procedural_renderer.IMAGE_EXTENSIONS | procedural_renderer.VIDEO_EXTENSIONS
        dir_files = sorted(
            [p for p in p_dir.iterdir() if p.is_file() and p.suffix.lower() in valid_exts],
            key=lambda p: p.name.lower(),
        )
        if not dir_files:
            raise ValueError(f"plates_dir contains no supported image/video files: {p_dir}")
        collected.extend(dir_files)

    if collected:
        # Deduplicate while preserving order
        seen_paths: set[str] = set()
        deduped: List[Union[str, Path]] = []
        for c in collected:
            key = str(Path(c).expanduser().resolve())
            if key not in seen_paths:
                seen_paths.add(key)
                deduped.append(c)

        metas = [procedural_renderer.probe_media_clip(c) for c in deduped]
        # Auto-filter cross-aspect clips when a mixed pool already has native-orientation assets
        native_metas = [m for m in metas if not _is_cross_aspect(m, target_w, target_h)]
        aspect_warnings: List[str] = []
        if native_metas and len(native_metas) < len(metas):
            dropped = len(metas) - len(native_metas)
            aspect_warnings.append(
                f"Filtered out {dropped} cross-aspect asset(s) to preserve native {target_w}x{target_h} framing."
            )
            metas = native_metas

        cross_metas = [m for m in metas if _is_cross_aspect(m, target_w, target_h)]
        if strict_aspect_match and cross_metas:
            bad = cross_metas[0]
            raise ValueError(
                f"Strict aspect-match violation for {plan.get('format', f'{target_w}x{target_h}')}: "
                f"'{Path(bad['path']).name}' is {bad.get('width', '?')}x{bad.get('height', '?')} "
                f"(aspect_ratio={bad.get('aspect_ratio', '?')}), which would crop severely."
            )
        for bm in cross_metas:
            aspect_warnings.append(
                f"Cross-aspect crop on '{Path(bm['path']).name}' ({bm.get('width', '?')}x{bm.get('height', '?')}) -> {target_w}x{target_h}."
            )

        v_metas = [m for m in metas if not m.get("is_image", True)]
        s_metas = [m for m in metas if m.get("is_image", True)]
        ordered_metas = _interleave_hybrid_plates(v_metas, s_metas) if (v_metas and s_metas) else metas
        return {
            "priority": "priority_1_local_media",
            "render_mode": "cinematic_montage_track_a_hybrid" if (v_metas and s_metas) else "cinematic_montage_track_a",
            "plates": ordered_metas,
            "plate_count": len(ordered_metas),
            "video_clip_count": len(v_metas),
            "still_count": len(s_metas),
            "hybrid_mode": bool(v_metas and s_metas),
            "cross_aspect_crop_count": len(cross_metas),
            "aspect_warnings": aspect_warnings,
            "credits_spent": 0,
            "browser_used": None,
        }

    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    fmt_tag = str(plan.get("format", "9:16")).replace(":", "x")
    genre = str(plan.get("genre", "spoken_word_or_general"))
    style_id = str(plan.get("editing_style", "narrative_cinematic"))
    palette = dict(plan.get("palette") or {})
    reverence = bool(plan.get("respectful_reverence_lock", False))
    target_n = max(4, min(8, int(plate_count)))

    cache_mode = "html" if enable_html_plates else "ff"
    if cache_dir is not None:
        base_cache = Path(cache_dir).expanduser().resolve() / f"plates_{fmt_tag}_{genre}_{style_id}_{cache_mode}"
    else:
        base_cache = Path(tempfile.mkdtemp(prefix="a2v_plates_")).resolve()
    base_cache.mkdir(parents=True, exist_ok=True)

    # Check if valid cached plates already exist in `base_cache`
    cached_pngs = [base_cache / f"plate_{i:02d}.png" for i in range(target_n)]
    if all(p.is_file() and p.stat().st_size > 20480 for p in cached_pngs):
        metas = [procedural_renderer.probe_media_clip(p) for p in cached_pngs]
        return {
            "priority": "priority_2_cached_plates" if enable_html_plates else "priority_3_ffmpeg_cinema_plates",
            "render_mode": "cinematic_montage_0_credit",
            "plates": metas,
            "plate_count": len(metas),
            "credits_spent": 0,
            "browser_used": "cached" if enable_html_plates else None,
        }

    # Priority 2: Auto-enabled Headless HTML5/SVG/Canvas Cinema Plates
    browser_exe = _find_headless_browser() if enable_html_plates else None
    if browser_exe:
        def _render_single_html_plate(idx: int, html_dir: Path) -> bool:
            html_p = html_dir / f"plate_{idx:02d}.html"
            png_p = base_cache / f"plate_{idx:02d}.png"
            profile_dir = html_dir / f"profile_{idx:02d}"
            profile_dir.mkdir(parents=True, exist_ok=True)
            html_src = _build_html_cinema_plate(
                width=width,
                height=height,
                plate_idx=idx,
                genre=genre,
                palette=palette,
                reverence=reverence,
            )
            html_p.write_text(html_src, encoding="utf-8")
            cmd = [
                browser_exe,
                "--headless",
                "--disable-gpu",
                "--disable-gpu-shader-disk-cache",
                "--disk-cache-size=1",
                "--hide-scrollbars",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                f"--user-data-dir={str(profile_dir)}",
                f"--window-size={width},{height}",
                "--force-device-scale-factor=1",
                "--virtual-time-budget=350",
                f"--screenshot={str(png_p)}",
                html_p.resolve().as_uri(),
            ]
            try:
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=15,
                    check=False,
                )
                return proc.returncode == 0 and png_p.is_file() and png_p.stat().st_size > 20480
            except (subprocess.TimeoutExpired, OSError):
                return False

        html_ok = True
        html_dir = Path(tempfile.mkdtemp(prefix="a2v_html_"))
        try:
            workers = min(4, target_n)
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(lambda i: _render_single_html_plate(i, html_dir), range(target_n)))
            html_ok = all(results)
        finally:
            shutil.rmtree(html_dir, ignore_errors=True)

        if html_ok:
            metas = [procedural_renderer.probe_media_clip(base_cache / f"plate_{i:02d}.png") for i in range(target_n)]
            return {
                "priority": "priority_2_html_svg_cinema_plates",
                "render_mode": "cinematic_montage_0_credit",
                "plates": metas,
                "plate_count": len(metas),
                "credits_spent": 0,
                "browser_used": Path(browser_exe).name,
            }

    # Priority 3: Offline / Headless-Absent / CI 0-Credit FFmpeg Cinema Plate Generator
    ff_metas: List[Dict[str, Any]] = []
    for idx in range(target_n):
        png_p = base_cache / f"plate_{idx:02d}.png"
        ok = _generate_ffmpeg_cinema_plate(
            width=width,
            height=height,
            plate_idx=idx,
            palette=palette,
            out_png=png_p,
        )
        if not ok:
            raise RuntimeError(f"FFmpeg cinema plate generation failed for plate {idx}")
        ff_metas.append(procedural_renderer.probe_media_clip(png_p))

    return {
        "priority": "priority_3_ffmpeg_cinema_plates",
        "render_mode": "cinematic_montage_0_credit",
        "plates": ff_metas,
        "plate_count": len(ff_metas),
        "credits_spent": 0,
        "browser_used": None,
    }


def _style_grade_filters(editing_style: str) -> Tuple[str, int, str]:
    """Return `(color_grade_vf, grain_strength, vignette_angle)` for the active editing style."""
    if editing_style == "narrative_cinematic":
        return "eq=contrast=1.06:brightness=-0.01:saturation=0.96,colorbalance=rs=0.02:gs=0.00:bs=-0.02:rh=0.03:bh=-0.02", 6, "PI/4.5"
    if editing_style == "commercial_promo":
        return "eq=contrast=1.08:brightness=0.01:saturation=1.08,colorbalance=rh=0.03:gh=0.01:bh=-0.02", 3, "PI/5"
    if editing_style == "short_form_retention":
        return "eq=contrast=1.07:brightness=0.00:saturation=1.05", 4, "PI/5"
    if editing_style == "educational_talking_head":
        return "eq=contrast=1.02:brightness=0.00:saturation=1.00", 2, "PI/6"
    if editing_style == "documentary_interview":
        return "eq=contrast=1.04:brightness=0.00:saturation=0.98,colorbalance=rs=0.02:bh=-0.02", 4, "PI/5"
    # amv_vfx_beat_sync
    return "eq=contrast=1.10:brightness=0.00:saturation=1.10", 5, "PI/5"


def build_unified_segment_filtergraph(
    *,
    width: int,
    height: int,
    target_fps: int,
    f_cnt: int,
    cut_index: int,
    is_image: bool,
    is_hdr: bool = False,
    camera_motion: str = "slow_push_in",
    energy_level: int = 5,
    pts_factor: float = 1.0,
    unification_vf: Optional[str] = None,
) -> str:
    """
    Build unified per-cut filtergraph:
    - Still/generated plates: single-frame `2x`-oversampled `zoompan` (`2*W x 2*H` -> `W x H` Lanczos)
      with alternating push-in, pull-out, and gentle drift (`0` jitter!).
    - Video clips: HDR->SDR tonemap, optional smooth optical slow-mo `setpts` time-fit (ZERO `-stream_loop`
      jump-back-to-0!), CFR `fps`, subtle smooth oversampled pan/push crop motion + warm luminance swell
      on climax cuts (`energy_level >= 8`), `settb=AVTB`, exact frame trim.
    """
    filters: List[str] = []
    if is_hdr:
        filters.extend([
            "zscale=t=linear:npl=100",
            "format=gbrpf32le",
            "zscale=p=bt709",
            "tonemap=hable:desat=0",
            "zscale=t=bt709:m=bt709:r=tv",
        ])

    if is_image:
        w2 = width * 2
        h2 = height * 2
        denom = max(1, f_cnt - 1)
        p_expr = f"min(1\\,on/{denom})"
        pattern = (cut_index - 1) % 6
        if "beat" in camera_motion and pattern % 2 == 0:
            z_expr = f"1.0+0.08*{p_expr}"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        elif pattern == 0:
            # Smooth push-in 1.00 -> 1.07
            z_expr = f"1.0+0.07*{p_expr}"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        elif pattern == 1:
            # Smooth pull-out 1.07 -> 1.00
            z_expr = f"1.07-0.07*{p_expr}"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        elif pattern == 2:
            # Gentle rightward drift + push
            z_expr = f"1.02+0.05*{p_expr}"
            x_expr = f"(iw-iw/zoom)*(0.35+0.30*{p_expr})"
            y_expr = "ih/2-(ih/zoom/2)"
        elif pattern == 3:
            # Gentle leftward drift + pull
            z_expr = f"1.07-0.05*{p_expr}"
            x_expr = f"(iw-iw/zoom)*(0.65-0.30*{p_expr})"
            y_expr = "ih/2-(ih/zoom/2)"
        elif pattern == 4:
            # Gentle vertical tilt + push
            z_expr = f"1.02+0.05*{p_expr}"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = f"(ih-ih/zoom)*(0.65-0.30*{p_expr})"
        else:
            # Subtle diagonal drift
            z_expr = f"1.01+0.06*{p_expr}"
            x_expr = f"(iw-iw/zoom)*(0.42+0.16*{p_expr})"
            y_expr = f"(ih-ih/zoom)*(0.42+0.16*{p_expr})"

        filters.extend([
            f"scale={w2}:{h2}:in_range=pc:out_range=tv:force_original_aspect_ratio=increase:flags=lanczos",
            f"crop={w2}:{h2}",
            f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={f_cnt}:fps={target_fps}:s={w2}x{h2}",
            f"scale={width}:{height}:out_range=tv:flags=lanczos",
            "setsar=1",
            "settb=AVTB",
            f"fps={target_fps}",
            f"trim=end_frame={f_cnt}",
            "setpts=PTS-STARTPTS",
        ])
        if unification_vf and unification_vf.strip() and unification_vf.strip() != "null":
            filters.append(unification_vf.strip())
        filters.append("format=yuv420p")
    else:
        # Dynamic smooth camera motion on real moving video clips via 1.07x oversampled crop drift
        zoom_factor = 1.08 if ("beat" in camera_motion or energy_level >= 8) else 1.06
        scale_w = int(round(width * zoom_factor))
        scale_h = int(round(height * zoom_factor))
        scale_w += scale_w % 2
        scale_h += scale_h % 2
        denom_f = max(1, f_cnt - 1)
        prog_expr = f"min(1\\,n/{denom_f})"
        mot_low = str(camera_motion or "slow_push_in").lower()
        if "right" in mot_low:
            cx_expr = f"(iw-{width})*(0.15+0.70*{prog_expr})"
            cy_expr = f"(ih-{height})/2"
        elif "left" in mot_low:
            cx_expr = f"(iw-{width})*(0.85-0.70*{prog_expr})"
            cy_expr = f"(ih-{height})/2"
        elif "pull" in mot_low:
            cx_expr = f"(iw-{width})/2"
            cy_expr = f"(ih-{height})*(0.20+0.60*{prog_expr})"
        elif "beat" in mot_low or "punch" in mot_low:
            cx_expr = f"(iw-{width})*(0.5+0.30*sin(2*PI*{prog_expr}))"
            cy_expr = f"(ih-{height})*(0.5-0.25*cos(PI*{prog_expr}))"
        else:
            cx_expr = f"(iw-{width})/2"
            cy_expr = f"(ih-{height})*(0.75-0.50*{prog_expr})"

        if abs(pts_factor - 1.0) > 0.005:
            filters.append(f"setpts={pts_factor:.6f}*(PTS-STARTPTS)")
        filters.extend([
            f"fps={target_fps}",
            f"scale={scale_w}:{scale_h}:in_range=tv:out_range=tv:force_original_aspect_ratio=increase:flags=lanczos",
            f"crop=w={width}:h={height}:x='{cx_expr}':y='{cy_expr}'",
            "setsar=1",
            "settb=AVTB",
            "tpad=stop_mode=clone:stop_duration=0.25",
            f"trim=end_frame={f_cnt}",
            "setpts=PTS-STARTPTS",
        ])
        if energy_level >= 8:
            filters.append("eq=brightness=0.02:contrast=1.04:saturation=1.05")
        if unification_vf and unification_vf.strip() and unification_vf.strip() != "null":
            filters.append(unification_vf.strip())
        filters.append("format=yuv420p")

    return ",".join(filters)


def _concat_or_xfade_batch(
    seg_paths: Sequence[Path],
    seg_frames: Sequence[int],
    trans_frames: Sequence[int],
    *,
    target_fps: int,
    xfade_type: str,
    out_mp4: Path,
    trans_types: Optional[Sequence[str]] = None,
) -> int:
    """
    Join `<= 12` segments using per-boundary `xfade` (when `trans_frames[i] > 0`) or hard-cut `concat`.
    Returns exact output frame count `cur_len`.
    """
    n = len(seg_paths)
    if n == 0:
        raise ValueError("Cannot concatenate 0 segments.")
    if n == 1:
        shutil.copyfile(seg_paths[0], out_mp4)
        return int(seg_frames[0])

    cmd: List[str] = ["ffmpeg", "-y", "-v", "error"]
    for p in seg_paths:
        cmd.extend(["-i", str(p)])

    fc_parts: List[str] = []
    for i in range(n):
        fc_parts.append(f"[{i}:v]settb=AVTB,fps={target_fps},setsar=1,format=yuv420p[v{i}]")

    cur_lbl = "[v0]"
    cur_len = int(seg_frames[0])
    for i in range(n - 1):
        nxt_lbl = f"[v{i + 1}]"
        out_lbl = "[vout]" if i == n - 2 else f"[m{i}]"
        tf = int(trans_frames[i])
        t_kind = str(trans_types[i]) if (trans_types and i < len(trans_types)) else xfade_type
        if t_kind not in ALLOWED_XFADE_TYPES:
            t_kind = xfade_type if xfade_type in ALLOWED_XFADE_TYPES else "fade"
        if tf >= 2 and cur_len > tf and seg_frames[i + 1] > tf and (not trans_types or trans_types[i] != "none"):
            offset_s = (cur_len - tf) / float(target_fps)
            dur_s = tf / float(target_fps)
            fc_parts.append(
                f"{cur_lbl}{nxt_lbl}xfade=transition={t_kind}:duration={dur_s:.6f}:offset={offset_s:.6f}{out_lbl}"
            )
            cur_len = cur_len + int(seg_frames[i + 1]) - tf
        else:
            fc_parts.append(f"{cur_lbl}{nxt_lbl}concat=n=2:v=1:a=0{out_lbl}")
            cur_len = cur_len + int(seg_frames[i + 1])
        cur_lbl = out_lbl

    cmd.extend([
        "-filter_complex",
        ";".join(fc_parts),
        "-map",
        "[vout]",
        "-frames:v",
        str(cur_len),
        "-r",
        str(target_fps),
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "10",
        "-pix_fmt",
        "yuv420p",
        "-color_range",
        "tv",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-an",
        str(out_mp4),
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg xfade/concat batch failed: {proc.stderr}")
    return cur_len


def _tree_join_segments(
    seg_paths: Sequence[Path],
    seg_frames: Sequence[int],
    trans_frames: Sequence[int],
    *,
    target_fps: int,
    xfade_type: str,
    tmp_dir: Path,
    out_mp4: Path,
    trans_types: Optional[Sequence[str]] = None,
) -> int:
    """Tree-batch join segments in groups of <= 10 so FFmpeg filtergraphs never blow up."""
    if len(seg_paths) <= 10:
        return _concat_or_xfade_batch(
            seg_paths,
            seg_frames,
            trans_frames,
            target_fps=target_fps,
            xfade_type=xfade_type,
            out_mp4=out_mp4,
            trans_types=trans_types,
        )

    batch_size = 10
    cur_paths = list(seg_paths)
    cur_frames = list(seg_frames)
    cur_trans = list(trans_frames)
    cur_types = list(trans_types) if trans_types is not None else [xfade_type] * len(trans_frames)
    level = 0

    while len(cur_paths) > 10:
        nxt_paths: List[Path] = []
        nxt_frames: List[int] = []
        nxt_trans: List[int] = []
        nxt_types: List[str] = []
        for b_idx, start in enumerate(range(0, len(cur_paths), batch_size)):
            end = min(len(cur_paths), start + batch_size)
            sub_p = cur_paths[start:end]
            sub_f = cur_frames[start:end]
            sub_t = cur_trans[start : end - 1]
            sub_ty = cur_types[start : end - 1]
            b_out = tmp_dir / f"tree_L{level}_B{b_idx:02d}.mp4"
            joined_len = _concat_or_xfade_batch(
                sub_p,
                sub_f,
                sub_t,
                target_fps=target_fps,
                xfade_type=xfade_type,
                out_mp4=b_out,
                trans_types=sub_ty,
            )
            nxt_paths.append(b_out)
            nxt_frames.append(joined_len)
            if end < len(cur_paths):
                nxt_trans.append(cur_trans[end - 1])
                nxt_types.append(cur_types[end - 1])
        cur_paths = nxt_paths
        cur_frames = nxt_frames
        cur_trans = nxt_trans
        cur_types = nxt_types
        level += 1

    return _concat_or_xfade_batch(
        cur_paths,
        cur_frames,
        cur_trans,
        target_fps=target_fps,
        xfade_type=xfade_type,
        out_mp4=out_mp4,
        trans_types=cur_types,
    )


def _local_source_rms_db(study_report: Dict[str, Any], t_center_s: float, radius_s: float = 0.35) -> float:
    ts_blk = study_report.get("timeline_series") or {}
    raw_t = ts_blk.get("times_s") or []
    raw_r = ts_blk.get("rms_norm") or []
    if not raw_t or len(raw_t) != len(raw_r):
        return -18.0
    vals = [float(r) for t, r in zip(raw_t, raw_r) if abs(float(t) - t_center_s) <= radius_s]
    if not vals:
        return -18.0
    peak_n = max(vals)
    # Approximate dBFS offset relative to source integrated LUFS
    in_lufs = float((study_report.get("loudness") or {}).get("integrated_lufs", -16.0))
    return in_lufs + 20.0 * math.log10(max(1e-4, peak_n)) + 4.0


def synthesize_contextual_sfx_wav(
    out_wav: Union[str, Path],
    *,
    duration_s: float,
    cuts: Sequence[Dict[str, Any]],
    study_report: Dict[str, Any],
    genre: str = "latmiya_hussainiya",
    reverence: bool = True,
    sample_rate: int = 48000,
) -> Dict[str, Any]:
    """
    Pure-stdlib 48 kHz 16-bit stereo non-musical contextual SFX sweetener track:
    - `whoosh_soft_air`: gentle filtered air sweep at dynamic cut boundaries.
    - `sub_cinematic_thud`: restrained 58Hz->34Hz low resonance on climax cuts ONLY when
      source audio peak RMS < -8.0 dBFS (never clips or double-stacks existing impacts!).
    Zero musical instruments, zero melodies.
    """
    n_total = max(1, int(round(duration_s * sample_rate)))
    left = [0.0] * n_total
    right = [0.0] * n_total
    is_sacred = bool(reverence or genre in ("latmiya_hussainiya", "islamic_nasheed"))
    rng = random.Random(202612)
    placed_cues: List[Dict[str, Any]] = []

    for cut in cuts:
        cue = str(cut.get("sfx_cue", "none")).lower()
        t_edge = float(cut.get("end_s", 0.0))
        if cue == "none" or t_edge <= 0.25 or t_edge >= duration_s - 0.35:
            continue

        if cue == "sub_cinematic_thud":
            src_db = _local_source_rms_db(study_report, t_edge)
            if src_db >= -8.0:
                # Source already contains strong impact/thunder -> skip thud, place airy cue instead
                cue = "whoosh_soft_air"
            else:
                dur = 0.62
                n_s = int(round(dur * sample_rate))
                start_i = max(0, int(round((t_edge - 0.06) * sample_rate)))
                phase = 0.0
                for j in range(n_s):
                    pos = start_i + j
                    if pos >= n_total:
                        break
                    t_j = j / float(sample_rate)
                    u = j / float(max(1, n_s - 1))
                    freq = 58.0 - 24.0 * (u ** 0.7)
                    phase += 2.0 * math.pi * freq / float(sample_rate)
                    env = (1.0 - math.exp(-t_j * 55.0)) * math.exp(-t_j * 5.2)
                    val = math.sin(phase) * env * 0.26
                    left[pos] += val
                    right[pos] += val
                placed_cues.append({"time_s": round(t_edge, 3), "cue": "sub_cinematic_thud"})
                continue

        if cue == "whoosh_soft_air":
            dur = 0.38
            n_s = int(round(dur * sample_rate))
            start_i = max(0, int(round((t_edge - 0.20) * sample_rate)))
            lp_l = 0.0
            lp_r = 0.0
            base_alpha = 0.045 if is_sacred else 0.095
            for j in range(n_s):
                pos = start_i + j
                if pos >= n_total:
                    break
                u = j / float(max(1, n_s - 1))
                env = (math.sin(math.pi * u) ** 1.6) * 0.20
                alpha = base_alpha + (0.09 if is_sacred else 0.16) * math.sin(math.pi * u)
                lp_l += alpha * (rng.uniform(-1.0, 1.0) - lp_l)
                lp_r += alpha * (rng.uniform(-1.0, 1.0) - lp_r)
                pan_l = 0.75 + 0.25 * (1.0 - u)
                pan_r = 0.75 + 0.25 * u
                left[pos] += lp_l * env * pan_l
                right[pos] += lp_r * env * pan_r
            placed_cues.append({"time_s": round(t_edge, 3), "cue": "whoosh_soft_air"})

    out_p = Path(out_wav).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    interleaved = array.array("h", [0]) * (n_total * 2)
    for i in range(n_total):
        lv = max(-1.0, min(1.0, left[i]))
        rv = max(-1.0, min(1.0, right[i]))
        interleaved[2 * i] = int(lv * 32767.0)
        interleaved[2 * i + 1] = int(rv * 32767.0)
    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(interleaved.tobytes())

    return {
        "sfx_wav": str(out_p),
        "cue_count": len(placed_cues),
        "cues": placed_cues,
    }


def _apply_tier1_speed_ramp_and_blur(
    in_mp4: Path,
    out_mp4: Path,
    *,
    width: int,
    height: int,
    fps: int,
    frames: int,
    is_tail: bool,
    speed_peak: float = 2.0,
    blur_dir: str = "horizontal",
    blur_sigma_x: float = 20.0,
    blur_sigma_y: float = 2.0,
) -> None:
    """
    Apply a symmetric `setpts` velocity speed-ramp integrating to `1.0` over `[0, T]`
    (so `fps={fps},trim=end_frame={frames}` preserves exact `frames`!) + directional motion blur.
    - `is_tail=True`: `f(u) = u + a * sin(PI * u)` accelerates smoothly into the cut seam.
    - `is_tail=False`: `g(u) = u - a * sin(PI * u)` decelerates smoothly out of the cut seam.
    """
    if frames < 4 or speed_peak <= 1.05:
        shutil.copyfile(in_mp4, out_mp4)
        return
    t_dur = max(0.05, frames / float(max(1, fps)))
    a_ramp = min(0.20, max(0.05, (1.0 - (1.0 / max(1.1, float(speed_peak)))) / math.pi))
    sign = "+" if is_tail else "-"
    u_expr = f"min(1\\,max(0\\,(PTS-STARTPTS)*TB/{t_dur:.6f}))"
    ramp_pts = f"({t_dur:.6f}*({u_expr}{sign}{a_ramp:.5f}*sin(PI*{u_expr})))/TB"

    vf_parts: List[str] = [
        "setpts=PTS-STARTPTS",
        f"setpts='{ramp_pts}'",
        f"fps={fps}",
        "tpad=stop_mode=clone:stop_duration=0.15",
        f"trim=end_frame={frames}",
        "setpts=PTS-STARTPTS",
    ]
    n0 = max(0, frames // 2) if is_tail else 0
    n1 = max(0, frames - 1) if is_tail else max(0, frames // 2)
    bdir = str(blur_dir or "horizontal").lower()
    sx = max(1.0, min(28.0, float(blur_sigma_x)))
    sy = max(1.0, min(28.0, float(blur_sigma_y)))
    if bdir == "radial":
        denom = max(1, frames - 1)
        env = f"pow(sin(PI*min(1\\,n/{denom})),2)"
        vf_parts.append(
            f"scale=w='trunc(iw*(1+0.12*{env})/2)*2':h='trunc(ih*(1+0.12*{env})/2)*2':eval=frame:flags=lanczos,"
            f"crop=w={width}:h={height}:x='(iw-ow)/2':y='(ih-oh)/2',setsar=1"
        )
        vf_parts.append(f"gblur=sigma={min(16.0, sx):.1f}:sigmaV={min(16.0, sy):.1f}:enable='between(n,{n0},{n1})'")
    elif bdir == "isotropic":
        vf_parts.append(f"gblur=sigma={min(14.0, sx):.1f}:sigmaV={min(14.0, sy):.1f}:enable='between(n,{n0},{n1})'")
    else:
        vf_parts.append(f"gblur=sigma={sx:.1f}:sigmaV={max(1.0, min(4.0, sy)):.1f}:enable='between(n,{n0},{n1})'")
    vf_parts.extend(["setsar=1", "format=yuv420p"])

    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(in_mp4),
        "-vf", ",".join(vf_parts),
        "-frames:v", str(frames), "-r", str(fps),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
        "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False)
    if proc.returncode != 0:
        shutil.copyfile(in_mp4, out_mp4)


def _apply_tier1_fx_window(
    in_mp4: Path,
    out_mp4: Path,
    *,
    width: int,
    height: int,
    fps: int,
    frames: int,
    chromashift_px: int,
    flash_gain: float,
    blur_dir: str = "horizontal",
    blur_sigma_x: float = 0.0,
    blur_sigma_y: float = 0.0,
) -> None:
    """Apply localized optical velocity/chromatic punch + directional blur + brief specular flash pulse across Tier-1 seam frames."""
    mid = max(1.0, (frames - 1) * 0.5)
    # Use smooth cosine envelope peaking exactly in the middle of the transition seam
    env = f"pow(sin(PI*min(1\\,n/{max(1, frames - 1)})),2)"
    vf_parts: List[str] = ["format=yuv420p"]
    if blur_sigma_x >= 4.0 and frames >= 4:
        b0 = max(0, (frames // 2) - 2)
        b1 = min(frames - 1, (frames // 2) + 2)
        if str(blur_dir).lower() == "horizontal":
            vf_parts.append(f"gblur=sigma={min(24.0, blur_sigma_x * 0.75):.1f}:sigmaV={max(1.0, min(3.0, blur_sigma_y)):.1f}:enable='between(n,{b0},{b1})'")
        else:
            vf_parts.append(f"gblur=sigma={min(14.0, blur_sigma_x * 0.65):.1f}:sigmaV={min(14.0, blur_sigma_y * 0.65):.1f}:enable='between(n,{b0},{b1})'")
    if chromashift_px >= 2:
        vf_parts.append(f"chromashift=cbh={chromashift_px}:crh=-{chromashift_px}:enable='between(n,1,{max(1, frames - 2)})'")
    if flash_gain > 0.01:
        vf_parts.append(f"eq=brightness='{flash_gain:.3f}*{env}':contrast='1+0.08*{env}':eval=frame")
    vf_parts.extend(["setsar=1", "format=yuv420p"])
    _ = (width, height, mid)
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(in_mp4),
        "-vf", ",".join(vf_parts),
        "-frames:v", str(frames), "-r", str(fps),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
        "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False)
    if proc.returncode != 0:
        shutil.copyfile(in_mp4, out_mp4)


def _trim_frame_slice(src_mp4: Path, out_mp4: Path, *, start_frame: int, end_frame: int, fps: int) -> int:
    """Frame-exact lossless-quality slice `[start_frame, end_frame)` for 3-tier seam compositing."""
    cnt = max(1, int(end_frame) - int(start_frame))
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(src_mp4),
        "-vf", f"trim=start_frame={int(start_frame)}:end_frame={int(end_frame)},setpts=PTS-STARTPTS,fps={fps},settb=AVTB,setsar=1,format=yuv420p",
        "-frames:v", str(cnt), "-r", str(fps),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
        "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Frame slice failed ({src_mp4.name} [{start_frame}:{end_frame}]): {proc.stderr}")
    return cnt


def _apply_match_cut_luminance_bridge(
    path_a: Path,
    path_b: Path,
    out_b_mp4: Path,
    *,
    frames_b: int,
    fps: int,
    tolerance: float = 0.06,
) -> bool:
    """Align head luminance of segment B smoothly toward tail luminance of segment A for Tier-3 match cuts."""
    if _post_eng is None or frames_b < 6:
        return False
    stats_a = _post_eng.analyze_clip_luma_chroma(path_a, sample_frames=4, sample_fps=4.0)
    stats_b = _post_eng.analyze_clip_luma_chroma(path_b, sample_frames=4, sample_fps=4.0)
    if not stats_a.get("available") or not stats_b.get("available"):
        return False
    diff_norm = (float(stats_a["y_avg"]) - float(stats_b["y_avg"])) / 219.0
    if abs(diff_norm) <= max(0.03, float(tolerance)):
        return False
    delta = max(-0.14, min(0.14, diff_norm * 0.70))
    vf = (
        f"eq=brightness='{delta:.4f}*max(0\\,1-t/0.28)':eval=frame,"
        f"fps={fps},trim=end_frame={frames_b},setpts=PTS-STARTPTS,format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(path_b),
        "-vf", vf, "-frames:v", str(frames_b), "-r", str(fps),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
        "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", str(out_b_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False)
    return proc.returncode == 0 and out_b_mp4.is_file()


def _is_special_3tier_seam(tr_spec: Dict[str, Any]) -> bool:
    ff_base = str(tr_spec.get("ff_base", ""))
    tier = str(tr_spec.get("tier", ""))
    chroma = int(tr_spec.get("chromashift_px", 0))
    flash = float(tr_spec.get("flash_gain", 0.0))
    if ff_base in ("luma_ember_burn", "luma_wash", "flare_wipe", "luma_bokeh_iris") or str(tr_spec.get("matte_kind") or "") == "bokeh_iris":
        return _art_comp is not None
    if tier == "tier1_velocity_lens" and (chroma >= 2 or flash > 0.01 or bool(tr_spec.get("speed_ramp"))):
        return True
    if bool(tr_spec.get("luminance_match")) or str(tr_spec.get("transition", "")) in ("match_cut_on_action", "match_action_cut"):
        return True
    return False


def _join_pair_3tier(
    path_a: Path,
    frames_a: int,
    path_b: Path,
    frames_b: int,
    tf: int,
    tr_spec: Dict[str, Any],
    *,
    width: int,
    height: int,
    target_fps: int,
    tmp_dir: Path,
    out_mp4: Path,
    pair_idx: int,
) -> int:
    """
    Join segment A and segment B across exact `tf` overlap frames using CineFlow v12.0.0
    3-Tier Transition Compositing:
    - Tier 2 (`ember_light_burn`, `organic_luma_wash`, `anamorphic_flare_wipe`, `dreamy_bokeh_dissolve`):
      procedural FBM luma-matte / bokeh_iris + glowing seam rim via `art_direction_compositor`.
    - Tier 1 (`whip_pan_blur`, `crash_zoom_through`, `chromatic_flash_punch`, `rack_focus_bloom`):
      symmetric `setpts` velocity speed-ramp + directional motion blur + chromatic punch & flash pulse.
    - Tier 3 (`velvet_optical_dissolve`, `j_cut_lead`, `l_cut_trail`, `match_cut_on_action`):
      filmic dissolve or luminance-matched peak-locked cut.
    """
    ff_base = str(tr_spec.get("ff_base", "dissolve"))
    is_match_cut = bool(tr_spec.get("luminance_match")) or str(tr_spec.get("transition", "")) in ("match_cut_on_action", "match_action_cut")

    if tf < 2 or frames_a <= tf + 2 or frames_b <= tf + 2:
        eff_b = path_b
        if is_match_cut:
            bridged_b = tmp_dir / f"p{pair_idx:03d}_b_match.mp4"
            if _apply_match_cut_luminance_bridge(
                path_a, path_b, bridged_b, frames_b=frames_b, fps=target_fps,
                tolerance=float(tr_spec.get("exposure_bridge_tolerance", 0.06)),
            ):
                eff_b = bridged_b
        return _concat_or_xfade_batch(
            [path_a, eff_b], [frames_a, frames_b], [0],
            target_fps=target_fps, xfade_type="fade", out_mp4=out_mp4,
        )

    is_luma = (
        ff_base in ("luma_ember_burn", "luma_wash", "flare_wipe", "luma_bokeh_iris")
        or str(tr_spec.get("matte_kind") or "") == "bokeh_iris"
    ) and _art_comp is not None
    tier = str(tr_spec.get("tier", "tier3_continuity_optical"))
    chroma = int(tr_spec.get("chromashift_px", 0))
    flash = float(tr_spec.get("flash_gain", 0.0))
    has_ramp = bool(tr_spec.get("speed_ramp"))

    if is_luma or (tier == "tier1_velocity_lens" and (chroma >= 2 or flash > 0.01 or has_ramp)):
        p_a_body = tmp_dir / f"p{pair_idx:03d}_abody.mp4"
        p_a_tail = tmp_dir / f"p{pair_idx:03d}_atail.mp4"
        p_b_head = tmp_dir / f"p{pair_idx:03d}_bhead.mp4"
        p_b_body = tmp_dir / f"p{pair_idx:03d}_bbody.mp4"
        p_seam = tmp_dir / f"p{pair_idx:03d}_seam.mp4"

        a_split = frames_a - tf
        _trim_frame_slice(path_a, p_a_body, start_frame=0, end_frame=a_split, fps=target_fps)
        _trim_frame_slice(path_a, p_a_tail, start_frame=a_split, end_frame=frames_a, fps=target_fps)
        _trim_frame_slice(path_b, p_b_head, start_frame=0, end_frame=tf, fps=target_fps)
        _trim_frame_slice(path_b, p_b_body, start_frame=tf, end_frame=frames_b, fps=target_fps)

        if is_luma:
            matte_kind = str(tr_spec.get("matte_kind") or ("bokeh_iris" if ff_base == "luma_bokeh_iris" else "ember_burn"))
            rim_tint_raw = tr_spec.get("rim_tint") or (1.0, 0.58, 0.18)
            rim_tint = (float(rim_tint_raw[0]), float(rim_tint_raw[1]), float(rim_tint_raw[2]))
            _art_comp.render_organic_luma_transition_mp4(
                p_a_tail, p_b_head, p_seam,
                width=width, height=height, fps=target_fps, frames=tf,
                matte_kind=matte_kind, rim_tint=rim_tint, seed=101 + pair_idx * 19,
            )
        else:
            sr_cfg = dict(tr_spec.get("speed_ramp") or {})
            mb_cfg = dict(tr_spec.get("motion_blur") or {})
            tail_spd = float(sr_cfg.get("tail_speed_peak", 2.0))
            head_spd = float(sr_cfg.get("head_speed_peak", 2.0))
            b_dir = str(mb_cfg.get("direction", "horizontal"))
            b_sx = float(mb_cfg.get("sigma_x", 18.0))
            b_sy = float(mb_cfg.get("sigma_y", 2.0))

            p_a_tail_r = tmp_dir / f"p{pair_idx:03d}_atail_ramp.mp4"
            p_b_head_r = tmp_dir / f"p{pair_idx:03d}_bhead_ramp.mp4"
            _apply_tier1_speed_ramp_and_blur(
                p_a_tail, p_a_tail_r, width=width, height=height, fps=target_fps, frames=tf,
                is_tail=True, speed_peak=tail_spd, blur_dir=b_dir, blur_sigma_x=b_sx, blur_sigma_y=b_sy,
            )
            _apply_tier1_speed_ramp_and_blur(
                p_b_head, p_b_head_r, width=width, height=height, fps=target_fps, frames=tf,
                is_tail=False, speed_peak=head_spd, blur_dir=b_dir, blur_sigma_x=b_sx, blur_sigma_y=b_sy,
            )

            p_raw_seam = tmp_dir / f"p{pair_idx:03d}_rawseam.mp4"
            t_xf = ff_base if ff_base in ALLOWED_XFADE_TYPES else "hblur"
            cmd_xf = [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(p_a_tail_r), "-i", str(p_b_head_r),
                "-filter_complex",
                f"[0:v]settb=AVTB,fps={target_fps},setsar=1,format=yuv420p[a];"
                f"[1:v]settb=AVTB,fps={target_fps},setsar=1,format=yuv420p[b];"
                f"[a][b]xfade=transition={t_xf}:duration={tf / float(target_fps):.6f}:offset=0,setsar=1,format=yuv420p[v]",
                "-map", "[v]", "-frames:v", str(tf), "-r", str(target_fps),
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
                "-pix_fmt", "yuv420p", "-an", str(p_raw_seam),
            ]
            res_xf = subprocess.run(cmd_xf, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False)
            if res_xf.returncode != 0:
                shutil.copyfile(p_b_head_r, p_raw_seam)
            _apply_tier1_fx_window(
                p_raw_seam, p_seam, width=width, height=height, fps=target_fps,
                frames=tf, chromashift_px=chroma, flash_gain=flash,
                blur_dir=b_dir, blur_sigma_x=b_sx, blur_sigma_y=b_sy,
            )

        out_frames = a_split + tf + (frames_b - tf)
        cmd_cat = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(p_a_body), "-i", str(p_seam), "-i", str(p_b_body),
            "-filter_complex",
            f"[0:v]settb=AVTB,fps={target_fps},setsar=1,format=yuv420p[v0];"
            f"[1:v]settb=AVTB,fps={target_fps},setsar=1,format=yuv420p[v1];"
            f"[2:v]settb=AVTB,fps={target_fps},setsar=1,format=yuv420p[v2];"
            "[v0][v1][v2]concat=n=3:v=1:a=0,setsar=1,format=yuv420p[vout]",
            "-map", "[vout]", "-frames:v", str(out_frames), "-r", str(target_fps),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
            "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-an", str(out_mp4),
        ]
        res_cat = subprocess.run(cmd_cat, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False)
        if res_cat.returncode != 0:
            raise RuntimeError(f"3-Tier seam concat failed: {res_cat.stderr}")
        return out_frames

    # Tier 3 / standard approved xfade
    t_kind = ff_base if ff_base in ALLOWED_XFADE_TYPES else "dissolve"
    return _concat_or_xfade_batch(
        [path_a, path_b], [frames_a, frames_b], [tf],
        target_fps=target_fps, xfade_type=t_kind, out_mp4=out_mp4, trans_types=[t_kind],
    )


def _tree_join_3tier_segments(
    seg_paths: Sequence[Path],
    seg_frames: Sequence[int],
    trans_frames: Sequence[int],
    trans_specs: Sequence[Dict[str, Any]],
    *,
    width: int,
    height: int,
    target_fps: int,
    xfade_type: str,
    tmp_dir: Path,
    out_mp4: Path,
) -> int:
    """
    Chunked/batched pairwise 3-tier segment joiner supporting ANY number of segments (`> 18` cuts too)
    without ever collapsing Tier 2 (`luma_ember_burn`, `luma_wash`, `flare_wipe`, `luma_bokeh_iris`)
    or Tier 1 velocity seams to plain `xfade=dissolve`.
    """
    n = len(seg_paths)
    if n == 0:
        raise ValueError("Cannot join 0 segments.")
    if n == 1:
        shutil.copyfile(seg_paths[0], out_mp4)
        return int(seg_frames[0])

    pair_counter = [0]

    def _join_small_run(
        paths: Sequence[Path],
        frames: Sequence[int],
        t_frames: Sequence[int],
        t_specs: Sequence[Dict[str, Any]],
        dest_mp4: Path,
        tag: str,
    ) -> int:
        if len(paths) == 1:
            shutil.copyfile(paths[0], dest_mp4)
            return int(frames[0])
        if not any(_is_special_3tier_seam(sp) for sp in t_specs):
            return _concat_or_xfade_batch(
                paths, frames, t_frames,
                target_fps=target_fps, xfade_type=xfade_type, out_mp4=dest_mp4,
                trans_types=[str(sp.get("ff_base", "dissolve")) for sp in t_specs],
            )
        acc_p = paths[0]
        acc_f = int(frames[0])
        for k in range(len(paths) - 1):
            nxt_p = dest_mp4 if (k == len(paths) - 2) else (tmp_dir / f"j3_{tag}_{k:02d}.mp4")
            pair_counter[0] += 1
            acc_f = _join_pair_3tier(
                acc_p, acc_f, paths[k + 1], int(frames[k + 1]),
                int(t_frames[k]), t_specs[k],
                width=width, height=height, target_fps=target_fps,
                tmp_dir=tmp_dir, out_mp4=nxt_p, pair_idx=pair_counter[0],
            )
            acc_p = nxt_p
        return acc_f

    batch_size = 6
    cur_paths = list(seg_paths)
    cur_frames = [int(f) for f in seg_frames]
    cur_tf = [int(tf) for tf in trans_frames]
    cur_specs = list(trans_specs)
    level = 0

    while len(cur_paths) > batch_size:
        nxt_paths: List[Path] = []
        nxt_frames: List[int] = []
        nxt_tf: List[int] = []
        nxt_specs: List[Dict[str, Any]] = []
        for b_idx, start in enumerate(range(0, len(cur_paths), batch_size)):
            end = min(len(cur_paths), start + batch_size)
            b_out = tmp_dir / f"t3_L{level}_B{b_idx:02d}.mp4"
            joined_f = _join_small_run(
                cur_paths[start:end],
                cur_frames[start:end],
                cur_tf[start : end - 1],
                cur_specs[start : end - 1],
                b_out,
                tag=f"L{level}B{b_idx}",
            )
            nxt_paths.append(b_out)
            nxt_frames.append(joined_f)
            if end < len(cur_paths):
                nxt_tf.append(cur_tf[end - 1])
                nxt_specs.append(cur_specs[end - 1])
        cur_paths = nxt_paths
        cur_frames = nxt_frames
        cur_tf = nxt_tf
        cur_specs = nxt_specs
        level += 1

    return _join_small_run(
        cur_paths, cur_frames, cur_tf, cur_specs, out_mp4, tag=f"L{level}final",
    )


def _write_rounded_rect_mask_png(out_png: Path, width: int, height: int, radius: int) -> None:
    """Write a pure-stdlib 8-bit grayscale rounded-rectangle alpha mask PNG for True Glassmorphism."""
    w = max(2, int(width))
    h = max(2, int(height))
    r = max(0, min(w // 2, h // 2, int(radius)))
    rows: List[bytes] = []
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            if r > 0:
                dx = max(r - x, 0, x - (w - 1 - r))
                dy = max(r - y, 0, y - (h - 1 - r))
                if dx > 0 and dy > 0:
                    d = math.hypot(dx, dy)
                    a = 255 if d <= r - 0.5 else (0 if d >= r + 0.5 else int(round(255.0 * (r + 0.5 - d))))
                else:
                    a = 255
            else:
                a = 255
            row.append(a)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def _chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_png.write_bytes(
        b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(raw, level=4)) + _chunk(b"IEND", b"")
    )


def _apply_glassmorphism_backdrop_blur(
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
    """
    Composite True Glassmorphism localized crop-blur patches underneath transparent RGBA glass PNGs:
    - Clamps every region to `[0, W-2]`/`[0, H-2]` with strictly even `w`/`h`
    - Gates each blurred crop patch by `enable='between(t,s,e)'`
    - Batches in chunks of `<= 8` regions so FFmpeg filtergraphs never exceed complexity limits.
    """
    if not glass_regions:
        return False

    w_lim = max(2, int(width) - (int(width) % 2))
    h_lim = max(2, int(height) - (int(height) % 2))
    sanitized: List[Dict[str, Any]] = []
    for reg in glass_regions:
        x = max(0, min(w_lim - 2, int(round(float(reg.get("x", 0))))))
        y = max(0, min(h_lim - 2, int(round(float(reg.get("y", 0))))))
        x -= x % 2
        y -= y % 2
        rw = max(2, min(w_lim - x, int(round(float(reg.get("w", 2))))))
        rh = max(2, min(h_lim - y, int(round(float(reg.get("h", 2))))))
        rw -= rw % 2
        rh -= rh % 2
        rw = max(2, rw)
        rh = max(2, rh)
        st = max(0.0, float(reg.get("start_s", 0.0)))
        en = max(st + 0.05, float(reg.get("end_s", st + 1.0)))
        sigma = max(2.0, min(32.0, float(reg.get("blur_sigma", 16.0))))
        rad = max(0, min(rw // 2, rh // 2, int(round(float(reg.get("radius", 16))))))
        sanitized.append({"x": x, "y": y, "w": rw, "h": rh, "radius": rad, "blur_sigma": sigma, "start_s": st, "end_s": en})

    if not sanitized:
        return False

    tmp_dir.mkdir(parents=True, exist_ok=True)
    cur_vid = in_mp4
    chunk_sz = 8
    batches = [sanitized[k : k + chunk_sz] for k in range(0, len(sanitized), chunk_sz)]
    for b_idx, batch in enumerate(batches):
        is_last = (b_idx == len(batches) - 1)
        b_out = out_mp4 if is_last else (tmp_dir / f"glass_batch_{b_idx:02d}.mp4")
        cmd: List[str] = ["ffmpeg", "-y", "-v", "error", "-i", str(cur_vid)]
        mask_paths: List[Path] = []
        for r_i, reg in enumerate(batch):
            mk_p = tmp_dir / f"gmask_{b_idx:02d}_{r_i:02d}.png"
            _write_rounded_rect_mask_png(mk_p, reg["w"], reg["h"], reg["radius"])
            mask_paths.append(mk_p)
            cmd.extend(["-loop", "1", "-t", f"{duration_s:.3f}", "-i", str(mk_p)])

        split_n = len(batch) + 1
        split_lbls = ["[gbase]"] + [f"[gsrc{i}]" for i in range(len(batch))]
        fc_parts: List[str] = [f"[0:v]split={split_n}{''.join(split_lbls)}"]
        prev_lbl = "[gbase]"
        for r_i, reg in enumerate(batch):
            in_idx = r_i + 1
            out_lbl = "[gvout]" if r_i == len(batch) - 1 else f"[gstep{r_i}]"
            fc_parts.append(
                f"[gsrc{r_i}]crop={reg['w']}:{reg['h']}:{reg['x']}:{reg['y']},"
                f"gblur=sigma={reg['blur_sigma']:.1f},format=rgba[gblur{r_i}]"
            )
            fc_parts.append(f"[{in_idx}:v]format=gray[gmk{r_i}]")
            fc_parts.append(f"[gblur{r_i}][gmk{r_i}]alphamerge=shortest=1[gpatch{r_i}]")
            fc_parts.append(
                f"{prev_lbl}[gpatch{r_i}]overlay=x={reg['x']}:y={reg['y']}:"
                f"enable='between(t,{reg['start_s']:.3f},{reg['end_s']:.3f})':format=auto{out_lbl}"
            )
            prev_lbl = out_lbl

        cmd.extend([
            "-filter_complex", ";".join(fc_parts) + ";[gvout]scale=in_range=tv:out_range=tv,format=yuv420p[vout]",
            "-map", "[vout]",
            "-frames:v", str(total_frames), "-r", str(fps),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "11",
            "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-an", str(b_out),
        ])
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"Glassmorphism backdrop blur batch {b_idx} failed: {proc.stderr}")
        cur_vid = b_out
    return True


def render_cinematic_montage(
    plan: Dict[str, Any],
    study_report: Dict[str, Any],
    out_silent_mp4: Union[str, Path],
    *,
    media_clips: Optional[Sequence[Union[str, Path]]] = None,
    video_clips: Optional[Sequence[Union[str, Path]]] = None,
    plates_dir: Optional[Union[str, Path]] = None,
    enable_html_plates: bool = True,
    fps: Optional[int] = None,
    ass_path: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    cache_dir: Optional[Union[str, Path]] = None,
    strict_aspect_match: bool = False,
    video_theme: str = "auto",
    vfx_intensity: str = "cinematic",
    transition_tier: str = "auto",
    overlay_engine: str = "rgba",
    archetype: Optional[str] = None,
    director_mode: Optional[str] = None,
    shots_override: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    CineFlow v12.0.0 Default `0-credit` Art-Directed Cinematic Montage Renderer:
    - Resolves visual plates (Priority 1 local videos/stills -> Priority 2 headless HTML/SVG -> Priority 3 FFmpeg cinema plates)
    - Supports hybrid video+still interleaving with zero `-stream_loop` jump cuts (smooth `setpts` / boomerang fallback)
    - Joins cuts with 3-Tier Cinematic Transitions (Tier 1 Velocity/Lens, Tier 2 Organic FBM Luma/Ember/Bokeh, Tier 3 Continuity)
    - Applies Unified Director Theme Pack: Per-shot Unification + 33x33x33 3D `.cube` LUT + Optical Highlight Halation +
      Visible Foreground Atmospheric VFX Loop + Audio-Reactive Motion/Peak Exposure Bloom Pulse + Localized Glassmorphism Blur
    - Composites 32-bit `RGBA` Headless Chromium Arabic Typography (`Hero Word` + Whole-Word Reveal,
      zero `libass \\p1` boxes!) & Broadcast RTL Lower Third (`--overlay-engine rgba` strict default; `--overlay-engine ass` explicit).
    """
    ov_req = str(overlay_engine or "rgba").strip().lower()
    if ov_req not in ("rgba", "ass"):
        raise ValueError(f"Unsupported overlay_engine={overlay_engine!r}; expected 'rgba' or 'ass'")

    fmt = str(plan.get("format", "9:16"))
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    target_fps = int(fps or plan.get("fps", 30))
    editing_style = str(plan.get("editing_style", "narrative_cinematic"))
    style_cfg = dict(plan.get("editing_style_config") or {})
    genre = str(plan.get("genre", "spoken_word_or_general"))
    duration_s = float(plan.get("duration_s") or 1.0)
    total_frames = max(1, int(round(duration_s * target_fps)))
    add_scrim = not bool((plan.get("visual_directives") or {}).get("zero_word_active", False))
    has_text = procedural_renderer._ass_has_dialogue_events(ass_path)  # pylint: disable=protected-access
    subtitle_events = list(plan.get("subtitle_events") or [])
    lower_third_cfg = dict(plan.get("lower_third") or {})

    resolved_arch = str(archetype or plan.get("archetype") or "").strip()
    if not resolved_arch or resolved_arch == "auto":
        resolved_arch = genre_director.resolve_archetype_for_genre(genre, editing_style)
    resolved_dir_mode = str(director_mode or plan.get("director_mode") or "dual_pre_and_post").strip().lower()
    if resolved_dir_mode not in genre_director.VALID_DIRECTOR_MODES:
        resolved_dir_mode = "dual_pre_and_post"

    # Resolve Unified Director Theme Pack (v12.0.0)
    if _sls_dir is not None:
        theme_pack = _sls_dir.resolve_theme_pack(video_theme, genre=genre, archetype=resolved_arch)
    else:
        theme_pack = {
            "theme_id": "obsidian_amber_sanctuary",
            "vfx_layer": "floating_embers_and_dust",
            "vfx_opacity_default": 0.44,
            "halation_opacity": 0.20,
            "bloom_sigma_h": 24.0,
            "bloom_sigma_v": 14.0,
            "grain_strength": 5,
            "vignette_angle": "PI/4.2",
            "backing_mode": "boxless_feathered_scrim",
            "hero_accent_hex": "#F3C669",
            "hero_top_hex": "#FFF4CE",
            "companion_hex": "#FAF6EE",
            "lower_third_accent_hex": "#E6B254",
            "lower_third_subtitle_hex": "#D9CEBC",
            "scrim_rgba": "rgba(6,5,8,0.44)",
        }

    vfx_scale_map = {"none": 0.0, "subtle": 0.58, "cinematic": 1.0, "intense": 1.38}
    vfx_scale = vfx_scale_map.get(str(vfx_intensity or "cinematic").lower(), 1.0)
    eff_vfx_opacity = min(0.75, float(theme_pack.get("vfx_opacity_default", 0.44)) * vfx_scale)

    cuts = list(plan.get("cuts") or [])
    if not cuts:
        cuts = [{
            "cut_index": 1,
            "start_s": 0.0,
            "end_s": duration_s,
            "duration_s": duration_s,
            "camera_motion": "slow_push_in",
            "energy_level": 6,
        }]

    # Allocate base display frames per cut summing exactly to `total_frames`
    raw_durs = [max(0.05, float(c.get("duration_s", duration_s / len(cuts)))) for c in cuts]
    sum_durs = max(1e-6, sum(raw_durs))
    base_frames: List[int] = []
    used_frames = 0
    for idx, d in enumerate(raw_durs):
        if idx == len(raw_durs) - 1:
            f_cnt = max(1, total_frames - used_frames)
        else:
            remaining = len(raw_durs) - idx - 1
            f_cnt = max(1, int(round((d / sum_durs) * total_frames)))
            f_cnt = min(f_cnt, max(1, total_frames - used_frames - remaining))
        base_frames.append(f_cnt)
        used_frames += f_cnt

    # Plan 3-Tier Cinematic Transitions (v12.0.0) across cut boundaries
    cut_energies = [int(c.get("energy_level", 6)) for c in cuts]
    planned_3tier: List[Dict[str, Any]] = []
    if _sls_dir is not None and len(cuts) > 1:
        planned_3tier = _sls_dir.plan_3tier_cinematic_transitions(
            len(cuts),
            theme_id=theme_pack["theme_id"],
            transition_tier=transition_tier,
            energies=cut_energies,
        )

    cfg_trans_s = float(style_cfg.get("transition_s", 0.48))
    xfade_type = str(style_cfg.get("transition_type", "dissolve"))
    if xfade_type not in ALLOWED_XFADE_TYPES:
        xfade_type = "dissolve"

    trans_frames: List[int] = []
    trans_types: List[str] = []
    trans_specs: List[Dict[str, Any]] = []
    for i in range(len(base_frames) - 1):
        dur_a = base_frames[i] / float(target_fps)
        dur_b = base_frames[i + 1] / float(target_fps)
        if i < len(planned_3tier):
            spec = dict(planned_3tier[i])
            cut_t_dur = float(spec.get("duration_s", cfg_trans_s))
            cut_t_label = str(spec.get("transition", "velvet_optical_dissolve"))
        else:
            cut_t_label = str(cuts[i].get("transition_type", xfade_type)).lower()
            cut_t_dur = float(cuts[i].get("transition_s", cfg_trans_s))
            spec = {"transition": cut_t_label, "tier": "tier3_continuity_optical", "ff_base": cut_t_label, "duration_s": cut_t_dur}

        if spec.get("ff_base") == "none" or cut_t_dur < 0.10:
            trans_frames.append(0)
            trans_types.append("none")
            trans_specs.append({**spec, "duration_s": 0.0})
            continue
        clamped_t = min(cut_t_dur, 0.35 * min(dur_a, dur_b))
        if clamped_t < 0.10 or min(base_frames[i], base_frames[i + 1]) < 8:
            trans_frames.append(0)
            trans_types.append("none")
            trans_specs.append({**spec, "duration_s": 0.0})
        else:
            tf = max(2, int(round(clamped_t * target_fps)))
            tf = min(tf, min(base_frames[i], base_frames[i + 1]) - 3)
            tf = max(0, tf)
            trans_frames.append(tf)
            trans_types.append(cut_t_label if tf >= 2 else "none")
            trans_specs.append(spec)

    seg_frames = [
        base_frames[i] + (trans_frames[i] if i < len(trans_frames) else 0)
        for i in range(len(base_frames))
    ]

    # Collect dramatic peak timestamps for audio-reactive motion/bloom pulses
    raw_peaks = list(study_report.get("dramatic_peaks") or [])
    peak_times: List[float] = []
    for pk in raw_peaks[:8]:
        pt = float(pk.get("time_s", -1.0)) if isinstance(pk, dict) else float(pk)
        if 0.4 <= pt <= duration_s - 0.4:
            peak_times.append(round(pt, 3))

    # Resolve Story Camera & Lighting Arc + per-shot post_grade_recipe
    story_arc = dict(plan.get("story_camera_lighting_arc") or {})
    if _sls_dir is not None and not story_arc:
        parsed_ov = genre_director.parse_shots_override(shots_override) if shots_override is not None else None
        story_arc = _sls_dir.compile_story_camera_lighting_arc(
            archetype=resolved_arch,
            duration_s=duration_s,
            shot_count=max(1, len(cuts)),
            mode=resolved_dir_mode,
            theme_id=str(theme_pack.get("theme_id", video_theme)),
            dramatic_peaks_s=peak_times,
            shots_override=parsed_ov,
            respectful_reverence_lock=(
                None if plan.get("respectful_reverence_lock") is None else bool(plan.get("respectful_reverence_lock"))
            ),
        )
    arc_shots = list(story_arc.get("shots") or [])
    plan["transition_specs"] = trans_specs
    transition_seams: List[Dict[str, Any]] = []
    cum_f = 0
    for i in range(len(base_frames) - 1):
        cum_f += base_frames[i]
        if trans_frames[i] > 0:
            transition_seams.append({
                "time_s": round(cum_f / float(target_fps), 4),
                "duration_s": round(trans_frames[i] / float(target_fps), 4),
                "transition": trans_types[i],
                "tier": str(trans_specs[i].get("tier", "")),
            })

    out_path = Path(out_silent_mp4).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        plate_cache = Path(cache_dir).resolve() if cache_dir else (tmp / "plates")
        plate_info = resolve_or_build_visual_plates(
            plan,
            media_clips=media_clips,
            video_clips=video_clips,
            plates_dir=plates_dir,
            cache_dir=plate_cache,
            enable_html_plates=enable_html_plates,
            plate_count=min(8, max(4, len(cuts))),
            strict_aspect_match=strict_aspect_match,
        )
        plate_metas = plate_info["plates"]

        # Smart sequential 1-to-1 / anti-adjacency cut-to-plate assignment
        asset_usage_counts: Dict[str, int] = {}
        video_reuse_counts: Dict[str, int] = {}
        assigned_items: List[Tuple[int, Dict[str, Any], int, Dict[str, Any], float]] = []
        v_only = [m for m in plate_metas if not m.get("is_image", True)]
        s_only = [m for m in plate_metas if m.get("is_image", True)]
        hybrid_active = bool(v_only and s_only)
        v_cursor = 0
        s_cursor = 0

        for idx, (cut, f_cnt) in enumerate(zip(cuts, seg_frames)):
            if hybrid_active:
                e_lvl = int(cut.get("energy_level", 5))
                use_video = (e_lvl >= 7) or (idx % 2 == 0)
                if use_video:
                    meta = v_only[v_cursor % len(v_only)]
                    v_cursor += 1
                else:
                    meta = s_only[s_cursor % len(s_only)]
                    s_cursor += 1
            else:
                meta = plate_metas[idx % len(plate_metas)]
            m_path = str(meta["path"])
            asset_usage_counts[m_path] = asset_usage_counts.get(m_path, 0) + 1
            seg_dur = f_cnt / float(target_fps)
            seek_s = 0.0
            if not meta.get("is_image", True):
                r_idx = video_reuse_counts.get(m_path, 0)
                seek_s = _compute_video_clip_seek_s(float(meta.get("duration_s", 0.0)), seg_dur, r_idx)
                video_reuse_counts[m_path] = r_idx + 1
            assigned_items.append((idx, cut, f_cnt, meta, seek_s))

        # Per-unique-asset Luma/Chroma forensic analysis for Shot Unification
        clip_stats_cache: Dict[str, Dict[str, Any]] = {}
        if _post_eng is not None:
            for u_p in sorted({str(item[3]["path"]) for item in assigned_items}):
                try:
                    clip_stats_cache[u_p] = _post_eng.analyze_clip_luma_chroma(u_p)
                except Exception:
                    clip_stats_cache[u_p] = {}
        shot_unification_applied = bool(_post_eng is not None and clip_stats_cache)

        stretched_segments: List[Dict[str, Any]] = []
        boomerang_segments: List[int] = []

        def _render_seg(item: Tuple[int, Dict[str, Any], int, Dict[str, Any], float]) -> Path:
            idx, cut, f_cnt, meta, seek_s = item
            seg_dur = f_cnt / float(target_fps)
            seg_mp4 = tmp / f"seg_{idx:03d}.mp4"
            is_img = bool(meta["is_image"])
            pts_factor = 1.0
            use_boomerang = False
            if not is_img:
                clip_dur = max(0.25, float(meta.get("duration_s", seg_dur)))
                usable_dur = max(0.20, clip_dur - seek_s - 0.04)
                if usable_dur < seg_dur + 0.04:
                    ratio = (seg_dur + 0.12) / usable_dur
                    if ratio <= 1.85:
                        pts_factor = ratio
                        stretched_segments.append({
                            "cut_index": idx + 1,
                            "clip": Path(meta["path"]).name,
                            "clip_dur_s": round(clip_dur, 3),
                            "seg_dur_s": round(seg_dur, 3),
                            "pts_factor": round(pts_factor, 3),
                        })
                    else:
                        use_boomerang = True
                        boomerang_segments.append(idx + 1)

            shot_recipe = arc_shots[idx].get("post_grade_recipe") if idx < len(arc_shots) else None
            unif_vf = ""
            st_data = clip_stats_cache.get(str(meta["path"]))
            if _post_eng is not None and st_data:
                try:
                    u_res = _post_eng.build_shot_unification_filter(
                        st_data, target_y=116.0, strength=0.72, post_grade_recipe=shot_recipe,
                    )
                    unif_vf = str(u_res.get("vf_filter") or "")
                except Exception:
                    unif_vf = ""

            vf_seg = build_unified_segment_filtergraph(
                width=width,
                height=height,
                target_fps=target_fps,
                f_cnt=f_cnt,
                cut_index=idx + 1,
                is_image=is_img,
                is_hdr=bool(meta.get("is_hdr", False)),
                camera_motion=str(cut.get("camera_motion", "slow_push_in")),
                energy_level=int(cut.get("energy_level", 5)),
                pts_factor=pts_factor,
                unification_vf=unif_vf,
            )
            cmd_seg: List[str] = ["ffmpeg", "-y", "-v", "error"]
            if not is_img and seek_s > 0.05:
                cmd_seg.extend(["-ss", f"{seek_s:.3f}"])
            cmd_seg.extend(["-i", meta["path"]])
            if use_boomerang:
                clip_dur = max(0.25, float(meta.get("duration_s", 1.0)))
                usable_dur = max(0.20, clip_dur - seek_s - 0.04)
                reps = max(1, int(math.ceil((seg_dur + 0.25) / (2.0 * usable_dur))))
                fc_parts: List[str] = [f"[0:v]setpts=PTS-STARTPTS,split={reps * 2}" + "".join(f"[s{k}]" for k in range(reps * 2))]
                chain_lbls: List[str] = []
                for r_i in range(reps):
                    rev_k = reps + r_i
                    fc_parts.append(f"[s{rev_k}]reverse[rv{r_i}]")
                    chain_lbls.append(f"[s{r_i}]")
                    chain_lbls.append(f"[rv{r_i}]")
                fc_parts.append("".join(chain_lbls) + f"concat=n={len(chain_lbls)}:v=1:a=0,{vf_seg}[vout]")
                cmd_seg.extend(["-filter_complex", ";".join(fc_parts), "-map", "[vout]"])
            else:
                cmd_seg.extend(["-vf", vf_seg])
            cmd_seg.extend([
                "-frames:v", str(f_cnt), "-r", str(target_fps),
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-threads", "2",
                "-pix_fmt", "yuv420p", "-color_range", "tv",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-an", str(seg_mp4),
            ])
            res_seg = subprocess.run(cmd_seg, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False)
            if res_seg.returncode != 0:
                raise RuntimeError(f"Cinematic segment {idx} render failed: {res_seg.stderr}")
            return seg_mp4

        seg_workers = min(4, max(1, len(assigned_items)))
        with concurrent.futures.ThreadPoolExecutor(max_workers=seg_workers) as pool:
            seg_paths = list(pool.map(_render_seg, assigned_items))

        # Join segments with chunked/batched 3-Tier Transitions (supports any cut count!)
        joined_mp4 = tmp / "joined_silent.mp4"
        if len(seg_paths) == 1:
            shutil.copyfile(seg_paths[0], joined_mp4)
        else:
            _tree_join_3tier_segments(
                seg_paths,
                seg_frames,
                trans_frames,
                trans_specs,
                width=width,
                height=height,
                target_fps=target_fps,
                xfade_type=xfade_type,
                tmp_dir=tmp,
                out_mp4=joined_mp4,
            )

        # ---- Unified Director Theme Grade: post_grade_recipe + 3D .cube LUT + Halation + VFX + Audio-Reactive Motion ----
        recipes = [
            dict(s.get("post_grade_recipe") or {})
            for s in arc_shots
            if isinstance(s, dict) and s.get("post_grade_recipe")
        ]
        rep_recipe: Optional[Dict[str, Any]] = None
        avg_lut_intensity = 0.92
        if recipes:
            avg_lut_intensity = max(
                0.45,
                min(1.0, sum(float(r.get("lut_intensity", 0.92)) for r in recipes) / float(len(recipes))),
            )
            rep_recipe = dict(recipes[len(recipes) // 2])
            rep_recipe["lut_intensity"] = round(avg_lut_intensity, 3)

        lut_applied = False
        lut_cube_path: Optional[Path] = None
        if _sls_dir is not None:
            lut_cube_path = tmp / "theme_master.cube"
            _sls_dir.generate_theme_3d_cube_lut(
                theme_pack["theme_id"], lut_cube_path, size=33, intensity=avg_lut_intensity,
            )
            lut_applied = lut_cube_path.is_file()

        vfx_applied = False
        vfx_mp4_path: Optional[Path] = None
        vfx_layer = str(theme_pack.get("vfx_layer", "floating_embers_and_dust"))
        if _art_comp is not None and eff_vfx_opacity > 0.02 and width >= 240 and height >= 240:
            vfx_mp4_path = tmp / "vfx_loop.mp4"
            _art_comp.generate_vfx_overlay_loop_mp4(
                vfx_mp4_path, vfx_layer=vfx_layer,
                width=width, height=height, fps=target_fps, duration_s=4.0,
            )
            vfx_applied = vfx_mp4_path.is_file()

        # Render 32-bit RGBA Arabic Typography + Broadcast Lower Third via Headless Chromium (strict; no silent libass fallback)
        rgba_pack: Dict[str, Any] = {"available": False, "overlays": [], "lower_third": None, "glass_regions": []}
        lt_enabled = bool(lower_third_cfg.get("enabled", False)) and bool(str(lower_third_cfg.get("title", "")).strip())
        want_text_overlays = bool(subtitle_events or lt_enabled)
        if ov_req == "rgba" and want_text_overlays:
            if _art_comp is None:
                raise RuntimeError(
                    "overlay_engine='rgba' requires art_direction_compositor (silent libass fallback is disabled). "
                    "Pass --overlay-engine ass explicitly if you want libass burn-in."
                )
            vdir = genre_director.resolve_fonts_dir(fonts_dir or (plan.get("fonts") or {}).get("fonts_dir"))
            cap_fam = str(((plan.get("fonts") or {}).get("caption") or {}).get("family") or "Cairo")
            hook_fam = str(((plan.get("fonts") or {}).get("hook") or {}).get("family") or cap_fam)
            cues_for_rgba = [
                {
                    "text": str(ev.get("text", "")),
                    "start_s": float(ev.get("start_s", 0.0)),
                    "end_s": float(ev.get("end_s", 2.0)),
                    "is_climax": bool(ev.get("highlight", False) or str(ev.get("zone", "")).lower() == "climax"),
                }
                for ev in subtitle_events
            ]
            cues_for_rgba = _art_comp.guard_caption_cues_from_transitions(
                cues_for_rgba, transition_seams, min_clearance_s=0.15,
            )
            try:
                eff_backing_mode = (
                    "swiss_editorial_card"
                    if str(plan.get("text_box_style") or "").lower() == "editorial_card"
                    and theme_pack.get("backing_mode") not in ("frosted_glass_pill", "swiss_editorial_card")
                    else theme_pack.get("backing_mode")
                )
                rgba_pack = _art_comp.render_rgba_overlay_pack(
                    width=width,
                    height=height,
                    out_dir=tmp / "rgba_cards",
                    cues=cues_for_rgba,
                    theme=theme_pack,
                    caption_font_family=cap_fam,
                    hook_font_family=hook_fam,
                    fonts_dir=vdir,
                    text_scale=float(plan.get("text_scale", 1.0)),
                    backing_mode=eff_backing_mode,
                    lower_third_title=str(lower_third_cfg.get("title", "")) if lt_enabled else "",
                    lower_third_subtitle=str(lower_third_cfg.get("subtitle", "")) if lt_enabled else "",
                    lower_third_start_s=float(lower_third_cfg.get("start_s", 0.65)),
                    lower_third_end_s=float(lower_third_cfg.get("end_s", 6.10)),
                    progressive_word_reveal=True,
                    transition_seams=transition_seams,
                    min_seam_clearance_s=0.15,
                )
            except Exception as exc:
                raise RuntimeError(
                    f"Strict Chromium RGBA overlay render failed (silent libass fallback disabled): {exc}"
                ) from exc
            if not rgba_pack.get("available"):
                reason = rgba_pack.get("reason") or "headless Chromium unavailable"
                raise RuntimeError(
                    f"Strict Chromium RGBA overlay engine unavailable (silent libass fallback disabled): {reason}. "
                    "Pass --overlay-engine ass explicitly if you want libass burn-in."
                )

        # Stage 1: Graded + Halation + Audio-Reactive Motion/Bloom + Visible VFX Loop
        graded_mp4 = tmp / "graded_vfx.mp4"
        grade_vf_fallback, grain_fallback, vig_fallback = _style_grade_filters(editing_style)
        grain_str = int(theme_pack.get("grain_strength", grain_fallback))
        vig_angle = str(theme_pack.get("vignette_angle", vig_fallback))
        halation_op = float((rep_recipe or {}).get("halation_opacity", theme_pack.get("halation_opacity", 0.20)))
        bs_h = float((rep_recipe or {}).get("bloom_sigma_h", theme_pack.get("bloom_sigma_h", 24.0)))
        bs_v = float((rep_recipe or {}).get("bloom_sigma_v", theme_pack.get("bloom_sigma_v", 14.0)))

        reactive_motion_vf = ""
        peak_filter = ""
        if _post_eng is not None and peak_times:
            eff_rev_render = (
                bool(plan.get("respectful_reverence_lock"))
                if plan.get("respectful_reverence_lock") is not None
                else (
                    _sls_dir is not None
                    and (
                        genre in set(getattr(_sls_dir, "SACRED_NON_MUSICAL_GENRES", ()))
                        or resolved_arch in set(getattr(_sls_dir, "SACRED_NON_MUSICAL_GENRES", ()))
                    )
                )
            )
            rm_res = _post_eng.build_audio_reactive_motion_filter(
                peak_times,
                vfx_intensity=vfx_intensity,
                width=width,
                height=height,
                fps=target_fps,
                respectful_reverence_lock=eff_rev_render,
                archetype=resolved_arch,
            )
            if rm_res.get("enabled"):
                if rm_res.get("vf_filter"):
                    reactive_motion_vf = "," + str(rm_res["vf_filter"])
                if rm_res.get("brightness_pulse_filter"):
                    peak_filter = "," + str(rm_res["brightness_pulse_filter"])
        elif peak_times:
            peak_terms = [f"max(0\\,1-abs(t-{pt:.3f})/0.32)" for pt in peak_times[:5]]
            peak_expr = ("+").join(peak_terms)
            peak_filter = f",eq=brightness='0.032*min(1\\,{peak_expr})':eval=frame"

        base_chain = [
            f"fps={target_fps}",
            "tpad=stop_mode=clone:stop_duration=0.5",
            f"trim=end_frame={total_frames}",
            "setpts=PTS-STARTPTS",
        ]
        if lut_applied and lut_cube_path is not None:
            base_chain.append(f"lut3d=file='{procedural_renderer.ff_filter_escape(lut_cube_path)}':interp=tetrahedral")
        else:
            base_chain.append(grade_vf_fallback)

        cmd_g: List[str] = ["ffmpeg", "-y", "-v", "error", "-i", str(joined_mp4)]
        if vfx_applied and vfx_mp4_path is not None:
            cmd_g.extend(["-stream_loop", "-1", "-i", str(vfx_mp4_path)])

        fc_g: List[str] = []
        if _post_eng is not None:
            fc_g.append(f"[0:v]{','.join(base_chain)}[b_in]")
            hal_res = _post_eng.build_halation_bloom_filter(
                halation_opacity=halation_op,
                bloom_sigma_h=bs_h,
                bloom_sigma_v=bs_v,
                input_label="b_in",
                output_label="b_hal",
                post_grade_recipe=rep_recipe,
            )
            if hal_res.get("enabled") and hal_res.get("filter_complex_steps"):
                fc_g.extend(list(hal_res["filter_complex_steps"]))
                cur_g = str(hal_res.get("output_label") or "[b_hal]")
                halation_op = float(hal_res.get("halation_opacity", halation_op))
            else:
                fc_g.append("[b_in]format=gbrp[b_hal]")
                cur_g = "[b_hal]"
        elif halation_op >= 0.04:
            fc_g.append(f"[0:v]{','.join(base_chain)},format=gbrp,split=2[b_main][b_hi]")
            fc_g.append(
                f"[b_hi]curves=all='0/0 0.62/0 0.85/0.55 1/1',"
                f"gblur=sigma={bs_h:.1f}:sigmaV={bs_v:.1f},format=gbrp[b_bloom]"
            )
            fc_g.append(f"[b_main][b_bloom]blend=all_mode=screen:all_opacity={halation_op:.3f}[b_hal]")
            cur_g = "[b_hal]"
        else:
            fc_g.append(f"[0:v]{','.join(base_chain)},format=gbrp[b_hal]")
            cur_g = "[b_hal]"

        if vfx_applied and vfx_mp4_path is not None:
            fc_g.append(f"[1:v]fps={target_fps},trim=end_frame={total_frames},setpts=PTS-STARTPTS,format=gbrp[vfx_in]")
            fc_g.append(f"{cur_g}[vfx_in]blend=all_mode=screen:all_opacity={eff_vfx_opacity:.3f}[b_vfx]")
            cur_g = "[b_vfx]"

        fc_g.append(
            f"{cur_g}format=yuv420p{reactive_motion_vf},setsar=1{peak_filter},"
            f"noise=alls={grain_str}:allf=t+u,"
            f"vignette=angle={vig_angle},"
            f"scale=in_range=tv:out_range=tv,setsar=1,format=yuv420p[gout]"
        )

        cmd_g.extend([
            "-filter_complex", ";".join(fc_g),
            "-map", "[gout]",
            "-frames:v", str(total_frames), "-r", str(target_fps),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
            "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-an", str(graded_mp4),
        ])
        res_g = subprocess.run(cmd_g, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False)
        if res_g.returncode != 0:
            raise RuntimeError(f"Theme LUT/Halation/VFX pass failed: {res_g.stderr}")

        # Stage 2: Glassmorphism Localized Backdrop Blur + Razor-Sharp 32-bit RGBA Overlays (or explicit --overlay-engine ass)
        _ = add_scrim
        used_overlay_engine = "none"
        glass_regions = list(rgba_pack.get("glass_regions") or []) if rgba_pack.get("available") else []
        glass_blur_applied = False
        if rgba_pack.get("available"):
            used_overlay_engine = "rgba_chromium_canvas"
            ov_list = list(rgba_pack.get("overlays") or [])
            lt_obj = rgba_pack.get("lower_third")
            if lt_obj:
                ov_list.append({
                    "png_path": lt_obj["png_path"],
                    "start_s": float(lt_obj["start_s"]),
                    "end_s": float(lt_obj["end_s"]),
                    "fade_in_s": 0.55,
                    "fade_out_s": 0.65,
                    "is_lower_third": True,
                })

            base_for_ov = graded_mp4
            if glass_regions:
                glass_mp4 = tmp / "graded_glass.mp4"
                glass_blur_applied = _apply_glassmorphism_backdrop_blur(
                    graded_mp4,
                    glass_mp4,
                    glass_regions,
                    width=width,
                    height=height,
                    fps=target_fps,
                    total_frames=total_frames,
                    duration_s=duration_s,
                    tmp_dir=tmp / "glass_masks",
                )
                if glass_blur_applied:
                    base_for_ov = glass_mp4

            # Chunked overlay pass (<= 14 overlays per FFmpeg call so filtergraphs stay lean & fast)
            cur_vid = base_for_ov
            chunk_sz = 14
            if not ov_list:
                shutil.copyfile(cur_vid, out_path)
            else:
                batches = [ov_list[k : k + chunk_sz] for k in range(0, len(ov_list), chunk_sz)]
                for b_idx, batch in enumerate(batches):
                    is_last = (b_idx == len(batches) - 1)
                    b_out = out_path if is_last else (tmp / f"ov_batch_{b_idx:02d}.mp4")
                    cmd_ov = ["ffmpeg", "-y", "-v", "error", "-i", str(cur_vid)]
                    fc_ov: List[str] = []
                    prev_lbl = "[0:v]"
                    for oi, ov in enumerate(batch):
                        in_idx = oi + 1
                        cmd_ov.extend(["-loop", "1", "-t", f"{duration_s:.3f}", "-i", str(ov["png_path"])])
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
                        if ov.get("is_lower_third"):
                            x_expr = f"if(lt(t\\,{st + 0.55:.3f})\\,22*pow(1-(t-{st:.3f})/0.55\\,3)\\,0)"
                            fc_ov.append(
                                f"{prev_lbl}[ov{oi}]overlay=x='{x_expr}':y=0:enable='between(t,{st:.3f},{en:.3f})':format=auto{out_lbl}"
                            )
                        else:
                            fc_ov.append(
                                f"{prev_lbl}[ov{oi}]overlay=0:0:enable='between(t,{st:.3f},{en:.3f})':format=auto{out_lbl}"
                            )
                        prev_lbl = out_lbl

                    cmd_ov.extend([
                        "-filter_complex", ";".join(fc_ov) + ";[vfinal]scale=in_range=tv:out_range=tv,format=yuv420p[vout]",
                        "-map", "[vout]",
                        "-frames:v", str(total_frames), "-r", str(target_fps),
                        "-c:v", "libx264",
                        "-profile:v", "high", "-level:v", "4.2",
                        "-preset", "fast" if is_last else "ultrafast",
                        "-crf", "18" if is_last else "12",
                        "-pix_fmt", "yuv420p", "-color_range", "tv",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                        "-an", str(b_out),
                    ])
                    res_ov = subprocess.run(cmd_ov, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False)
                    if res_ov.returncode != 0:
                        raise RuntimeError(f"RGBA overlay batch {b_idx} failed: {res_ov.stderr}")
                    cur_vid = b_out
        else:
            fin_parts: List[str] = ["format=yuv420p"]
            if ov_req == "ass" and has_text and ass_path is not None:
                used_overlay_engine = "libass_explicit"
                vdir = genre_director.resolve_fonts_dir(fonts_dir or (plan.get("fonts") or {}).get("fonts_dir"))
                fin_parts.append(
                    f"ass=filename='{procedural_renderer.ff_filter_escape(Path(ass_path).resolve())}'"
                    f":fontsdir='{procedural_renderer.ff_filter_escape(vdir)}'"
                )
            elif ov_req == "rgba" and not want_text_overlays:
                used_overlay_engine = "rgba_chromium_canvas"
            fin_parts.extend(["scale=in_range=tv:out_range=tv", "format=yuv420p"])
            cmd_fin = [
                "ffmpeg", "-y", "-v", "error", "-i", str(graded_mp4),
                "-vf", ",".join(fin_parts),
                "-frames:v", str(total_frames), "-r", str(target_fps),
                "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
                "-preset", "fast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-color_range", "tv",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-an", str(out_path),
            ]
            res_fin = subprocess.run(cmd_fin, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, check=False)
            if res_fin.returncode != 0:
                raise RuntimeError(f"Cinematic finishing pass failed: {res_fin.stderr}")

    unique_used = len(asset_usage_counts)
    max_reuse = max(asset_usage_counts.values()) if asset_usage_counts else 0
    distinct_transitions = sorted(set(t for t, tf in zip(trans_types, trans_frames) if tf >= 2 and t != "none"))
    distinct_tiers = sorted(set(str(sp.get("tier", "")) for sp, tf in zip(trans_specs, trans_frames) if tf >= 2 and sp.get("tier")))
    rgba_fs = list(rgba_pack.get("fontselect") or []) if rgba_pack.get("available") else []
    rgba_fs_checked = str(rgba_pack.get("fontselect_checked") or "rgba_chromium_embedded") if rgba_pack.get("available") else None

    return {
        "video_path": str(out_path),
        "render_mode": plate_info["render_mode"],
        "plate_priority": plate_info["priority"],
        "plate_count": plate_info["plate_count"],
        "video_clip_count": int(plate_info.get("video_clip_count", 0)),
        "still_count": int(plate_info.get("still_count", plate_info["plate_count"])),
        "hybrid_mode": bool(plate_info.get("hybrid_mode", False)),
        "unique_source_count": unique_used,
        "max_asset_reuse_count": max_reuse,
        "cross_aspect_crop_count": int(plate_info.get("cross_aspect_crop_count", 0)),
        "aspect_warnings": list(plate_info.get("aspect_warnings") or []),
        "browser_used": plate_info["browser_used"] or rgba_pack.get("browser_used"),
        "editing_style": editing_style,
        "archetype": resolved_arch,
        "director_mode": resolved_dir_mode,
        "video_theme": theme_pack["theme_id"],
        "lut3d_applied": lut_applied,
        "shot_unification_applied": shot_unification_applied,
        "audio_reactive_motion_applied": bool(reactive_motion_vf),
        "halation_applied": halation_op >= 0.04,
        "halation_opacity": round(halation_op, 3),
        "vfx_layer": vfx_layer if vfx_applied else "none",
        "vfx_opacity": round(eff_vfx_opacity, 3) if vfx_applied else 0.0,
        "overlay_engine": used_overlay_engine,
        "backing_mode": rgba_pack.get("backing_mode") if rgba_pack.get("available") else ("libass_explicit" if ov_req == "ass" else "none"),
        "box_polygon_count": 0 if rgba_pack.get("available") else None,
        "mid_glyph_clip_count": 0 if rgba_pack.get("available") else None,
        "rgba_overlay_count": int(rgba_pack.get("overlay_count", 0)),
        "rgba_lower_third_active": bool(rgba_pack.get("lower_third")),
        "glass_regions_count": len(glass_regions),
        "glass_blur_applied": glass_blur_applied,
        "rgba_fontselect": rgba_fs,
        "rgba_fontselect_checked": rgba_fs_checked,
        "fontselect": rgba_fs,
        "fontselect_checked": rgba_fs_checked,
        "transition_tiers_used": distinct_tiers,
        "width": width,
        "height": height,
        "fps": target_fps,
        "total_frames": total_frames,
        "duration_s": round(total_frames / float(target_fps), 4),
        "segment_count": len(seg_frames),
        "xfade_count": sum(1 for tf in trans_frames if tf > 0),
        "distinct_transitions": distinct_transitions,
        "loop_wrap_count": 0,
        "time_fit_stretched_segments": sorted(stretched_segments, key=lambda x: x["cut_index"]),
        "boomerang_segments": sorted(boomerang_segments),
        "has_ass_overlay": has_text or bool(rgba_pack.get("available")),
    }


def mux_cinematic_audio_spine(
    silent_video_mp4: Union[str, Path],
    source_audio_path: Union[str, Path],
    out_final_mp4: Union[str, Path],
    *,
    study_report: Dict[str, Any],
    plan: Dict[str, Any],
    preserve_raw_gain: bool = False,
    normalize_voice: bool = False,
    soundscape: bool = False,
    sfx_sweeteners: bool = True,
    ducking_db: float = -22.0,
) -> Dict[str, Any]:
    """
    Mux immutable unwarped primary audio spine (`0` atempo, `0` pitch-shift, `0` compression).
    Broadcast loudness targets (when `preserve_raw_gain=False`):
    - Human vocal/speech/religious/documentary/academic genres: `-20.0 LUFS` (`<= -1.5 dBTP`, linear fixed gain).
    - Commercial/reel/tech/music genres: `-14.0 LUFS` (`<= -1.0 dBTP`, linear fixed gain).
    When `soundscape=True` and/or `sfx_sweeteners=True` (and `preserve_raw_gain=False`), mixes
    a subtle `48 kHz` stereo atmospheric room-tone/wind bed and/or contextual SFX sweeteners
    (100% non-musical when `respectful_reverence_lock=True`) with `VOCAL_POCKET_EQ_FILTER` applied
    strictly to SFX/ambient buses, J/L cut bridges (`-0.45s`/`+0.65s`), and auto-ducking `-20..-25 dB`.
    """
    duck_val = float(ducking_db)
    if duck_val < -25.0 or duck_val > -20.0:
        raise ValueError(f"ducking_db must be in [-25.0, -20.0], got {ducking_db!r}")

    effective_soundscape = bool(soundscape) and not bool(preserve_raw_gain)
    effective_sfx = bool(sfx_sweeteners) and not bool(preserve_raw_gain)
    if bool(preserve_raw_gain) and not effective_soundscape and not effective_sfx:
        base_res = procedural_renderer.mux_immutable_audio_spine(
            silent_video_mp4,
            source_audio_path,
            out_final_mp4,
            study_report=study_report,
            plan=plan,
            preserve_raw_gain=preserve_raw_gain,
            normalize_voice=normalize_voice,
        )
        return {
            **base_res,
            "soundscape_enabled": False,
            "sfx_sweeteners_enabled": False,
            "sfx_cue_count": 0,
            "ducking_db": None,
            "jl_cut_enabled": False,
            "jl_bridges": [],
            "true_peak_ceiling_dbtp": None,
        }

    vid_p = Path(silent_video_mp4).resolve()
    aud_p = Path(source_audio_path).resolve()
    out_p = Path(out_final_mp4).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    genre = str(plan.get("genre") or "spoken_word_or_general")
    arch = str(plan.get("archetype") or "")
    raw_rev = plan.get("respectful_reverence_lock")
    if raw_rev is not None:
        reverence = bool(raw_rev)
    elif _sls_dir is not None:
        sacred_set = set(getattr(_sls_dir, "SACRED_NON_MUSICAL_GENRES", ()))
        reverence = (genre in sacred_set) or (arch in sacred_set)
    else:
        reverence = genre in ("latmiya_hussainiya", "islamic_nasheed", "quran_recitation", "poetic_elegy_nasheed")
    audio_policy = dict(plan.get("audio_policy") or {})
    loud = dict(study_report.get("loudness") or {})
    dur_s = float((study_report.get("source") or {}).get("duration_s") or plan.get("duration_s") or 1.0)

    in_lufs = float(loud.get("integrated_lufs", -16.0))
    tp_dbtp = float(loud.get("true_peak_dbtp", -1.0))
    is_silent = bool(loud.get("is_silent", False))

    high_energy_genres = {
        "commercial_promo", "motivational_reel", "tech_product_launch",
        "energetic_tiktok_reel", "instrumental_music", "song_vocal",
    }
    high_energy_archs = {
        "commercial_tvc", "short_form_reel", "tech_product_launch",
        "commercial_ad_trailer", "product_launch_showcase",
        "social_vertical_reel", "music_visualizer",
    }
    is_commercial_tier = (not reverence) and (genre in high_energy_genres or arch in high_energy_archs)
    default_lufs = -14.0 if is_commercial_tier else -20.0
    default_tp = -1.0 if is_commercial_tier else -1.5

    if _post_eng is not None:
        l_plan = _post_eng.compute_genre_broadcast_loudness_plan(
            genre,
            archetype=arch,
            measured_i_lufs=in_lufs,
            measured_tp_dbtp=tp_dbtp,
            preserve_raw_gain=preserve_raw_gain,
        )
        if is_commercial_tier:
            target_lufs = float(audio_policy.get("voice_spine_target_lufs") or -14.0)
            tp_ceiling = -1.0
        else:
            target_lufs = float(audio_policy.get("voice_spine_target_lufs") or l_plan.get("target_lufs", -20.0))
            tp_ceiling = min(-1.5, float(l_plan.get("true_peak_ceiling_dbtp", -1.5)))
    else:
        target_lufs = float(audio_policy.get("voice_spine_target_lufs") or default_lufs)
        tp_ceiling = default_tp

    _ = normalize_voice  # accepted for API compatibility; linear normalization runs by default unless preserve_raw_gain=True
    allow_voice_norm = not bool(preserve_raw_gain)
    linear_gain_db = 0.0
    if allow_voice_norm and not is_silent and abs(target_lufs - in_lufs) > 0.5:
        desired = target_lufs - in_lufs
        max_headroom_gain = tp_ceiling - tp_dbtp
        if desired > 0.0:
            linear_gain_db = round(min(desired, max(0.0, max_headroom_gain)), 3)
        else:
            linear_gain_db = round(desired, 3)

    pri_gain_vf = f"volume={linear_gain_db:.3f}dB," if abs(linear_gain_db) > 0.01 else ""
    pre_aac_margin_db = 0.80
    limit_lin = 10.0 ** ((tp_ceiling - pre_aac_margin_db) / 20.0)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        sfx_info: Dict[str, Any] = {"cue_count": 0, "cues": []}
        jl_bridges: List[Dict[str, Any]] = []
        sfx_wav_path: Optional[Path] = None
        cuts_list = list(plan.get("cuts") or [])
        trans_specs = list(plan.get("transition_specs") or [])
        if not trans_specs and len(cuts_list) > 1:
            trans_specs = [
                {
                    "transition": str(c.get("transition_type", "dissolve")),
                    "time_s": float(c.get("end_s", 0.0)),
                    "duration_s": float(c.get("transition_s", 0.48)),
                }
                for c in cuts_list[:-1]
            ]

        if effective_sfx or _sls_dir is not None:
            seam_ts = [float(c.get("end_s", 0.0)) for c in cuts_list[:-1]]
            peak_ts = [
                float(pk.get("time_s", 0.0)) if isinstance(pk, dict) else float(pk)
                for pk in list(study_report.get("dramatic_peaks") or [])[:6]
            ]
            if _sls_dir is not None:
                sp_plan = _sls_dir.plan_spatial_sound_design(
                    genre=genre,
                    archetype=arch,
                    duration_s=dur_s,
                    seam_times_s=seam_ts,
                    transitions=trans_specs,
                    dramatic_peaks_s=peak_ts,
                    respectful_reverence_lock=raw_rev if raw_rev is not None else None,
                    target_lufs=target_lufs,
                    true_peak_ceiling_dbtp=tp_ceiling,
                )
                jl_bridges = list(sp_plan.get("jl_bridges") or [])
                if effective_sfx:
                    sfx_wav_path = tmp / "ctx_sfx.wav"
                    sfx_info = _sls_dir.synthesize_choreographed_sfx_track_wav(
                        sfx_wav_path, duration_s=dur_s, sound_plan=sp_plan, sample_rate=48000,
                    )
            elif effective_sfx:
                sfx_wav_path = tmp / "ctx_sfx.wav"
                sfx_info = synthesize_contextual_sfx_wav(
                    sfx_wav_path,
                    duration_s=dur_s,
                    cuts=cuts_list,
                    study_report=study_report,
                    genre=genre,
                    reverence=reverence,
                )

        # Build FFmpeg graph combining immutable primary spine + optional room-tone + optional SFX
        # Apply 1–3.5 kHz vocal-presence pocket EQ strictly to the background/SFX bus (NEVER to [pri])!
        pocket_eq = _sls_dir.VOCAL_POCKET_EQ_FILTER if _sls_dir is not None else "equalizer=f=2150:t=q:w=1.15:g=-4.5"
        # Choreographed SFX track already bakes -21.5dB (sacred) / -17.5dB (non-sacred); avoid double -16dB attenuation
        sfx_bus_gain = ("-6.0dB" if reverence else "-3.5dB") if _sls_dir is not None else "-15.0dB"

        def _build_and_run_mux(bus_corr_db: float, lim_lin: float) -> None:
            cmd: List[str] = ["ffmpeg", "-y", "-v", "error", "-i", str(vid_p), "-i", str(aud_p)]
            next_in = 2
            amb_in_idx: Optional[int] = None
            sfx_in_idx: Optional[int] = None
            if effective_soundscape:
                amb_src = f"anoisesrc=color=pink:amplitude=0.04:sample_rate=48000:duration={dur_s:.4f}"
                cmd.extend(["-f", "lavfi", "-i", amb_src])
                amb_in_idx = next_in
                next_in += 1
            if effective_sfx and sfx_wav_path is not None and sfx_wav_path.is_file():
                cmd.extend(["-i", str(sfx_wav_path)])
                sfx_in_idx = next_in
                next_in += 1

            fc_parts: List[str] = []
            mix_labels: List[str] = ["[pri]"]
            need_sidechain = (amb_in_idx is not None) or (sfx_in_idx is not None)
            if need_sidechain:
                fc_parts.append(f"[1:a]{pri_gain_vf}aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[pri][sc]")
            else:
                fc_parts.append(f"[1:a]{pri_gain_vf}aformat=sample_rates=48000:channel_layouts=stereo[pri]")

            jl_expr_terms = [
                f"between(t\\,{max(0.0, float(jb.get('start_s', 0.0))):.3f}\\,{min(dur_s, float(jb.get('end_s', 0.0))):.3f})"
                for jb in jl_bridges[:6]
                if float(jb.get("end_s", 0.0)) > float(jb.get("start_s", 0.0))
            ]
            amb_jl_vf = (
                f",volume='1+0.35*min(1\\,{'+'.join(jl_expr_terms)})':eval=frame"
                if jl_expr_terms
                else ""
            )

            if amb_in_idx is not None:
                amb_shape = f"highpass=f=55,lowpass=f=380,{pocket_eq},aformat=sample_rates=48000:channel_layouts=stereo"
                fc_parts.append(
                    f"[{amb_in_idx}:a]{amb_shape},volume=-28dB{amb_jl_vf},"
                    f"afade=t=in:st=0:d=0.30,afade=t=out:st={max(0.0, dur_s - 0.35):.4f}:d=0.30[amb]"
                )
                if sfx_in_idx is not None:
                    fc_parts.append(
                        f"[{sfx_in_idx}:a]{pocket_eq},aformat=sample_rates=48000:channel_layouts=stereo,volume={sfx_bus_gain}[sfx]"
                    )
                    fc_parts.append("[amb][sfx]amix=inputs=2:weights=1 1:normalize=0[bed]")
                    fc_parts.append("[bed][sc]sidechaincompress=threshold=0.02:ratio=8:attack=12:release=380[duck]")
                    mix_labels.append("[duck]")
                else:
                    fc_parts.append("[amb][sc]sidechaincompress=threshold=0.02:ratio=12:attack=15:release=450[duck]")
                    mix_labels.append("[duck]")
            elif sfx_in_idx is not None:
                fc_parts.append(
                    f"[{sfx_in_idx}:a]{pocket_eq},aformat=sample_rates=48000:channel_layouts=stereo,volume={sfx_bus_gain}[sfx]"
                )
                fc_parts.append("[sfx][sc]sidechaincompress=threshold=0.025:ratio=6:attack=10:release=320[duck]")
                mix_labels.append("[duck]")

            trim_vf = f"volume={bus_corr_db:.3f}dB," if abs(bus_corr_db) > 0.01 else ""
            limiter_chain = (
                f"{trim_vf}"
                f"alimiter=limit={lim_lin:.4f}:level=false:attack=5:release=60:asc=true,"
                f"atrim=0:{dur_s:.4f},asetpts=PTS-STARTPTS[aout]"
            )
            if len(mix_labels) > 1:
                fc_parts.append(
                    f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:weights={' '.join(['1'] * len(mix_labels))}:normalize=0,"
                    + limiter_chain
                )
            else:
                fc_parts.append("[pri]" + limiter_chain)

            cmd.extend([
                "-filter_complex",
                ";".join(fc_parts),
                "-map",
                "0:v:0",
                "-map",
                "[aout]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-t",
                f"{dur_s:.4f}",
                "-movflags",
                "+faststart",
                str(out_p),
            ])
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"Cinematic soundscape/SFX audio mux failed: {proc.stderr}")

        _build_and_run_mux(0.0, limit_lin)
        post_ebur = audio_study.measure_ebur128_ffmpeg(out_p)
        bus_corr_db = 0.0
        if allow_voice_norm and not is_silent:
            out_i = float(post_ebur.get("integrated_lufs", target_lufs))
            out_tp = float(post_ebur.get("true_peak_dbtp", tp_ceiling))
            need_lufs_fix = abs(out_i - target_lufs) > 0.75
            need_tp_fix = out_tp > tp_ceiling
            if need_lufs_fix or need_tp_fix:
                corr = target_lufs - out_i
                headroom = (tp_ceiling - 0.30) - out_tp
                if need_tp_fix:
                    corr = min(corr, headroom)
                elif corr > 0.0:
                    corr = min(corr, max(0.0, headroom))
                next_lim = 10.0 ** ((tp_ceiling - ((pre_aac_margin_db + 0.55) if need_tp_fix else pre_aac_margin_db)) / 20.0)
                if abs(corr) > 0.15 or need_tp_fix:
                    bus_corr_db = round(corr, 3)
                    _build_and_run_mux(bus_corr_db, next_lim)
                    post_ebur = audio_study.measure_ebur128_ffmpeg(out_p)
                    linear_gain_db = round(linear_gain_db + bus_corr_db, 3)

    tags: List[str] = []
    if pri_gain_vf:
        tags.append(pri_gain_vf.rstrip(","))
    tags.append(f"alimiter={tp_ceiling:.1f}dBTP:level=false")
    if effective_soundscape:
        tags.append(f"soundscape_ducked_{duck_val:.1f}dB")
    if effective_sfx:
        tags.append(f"sfx_sweeteners_{sfx_info['cue_count']}cues")

    return {
        "mp4_path": str(out_p),
        "immutable_spine": True,
        "dynamic_compression_applied": False,
        "tempo_warp_applied": False,
        "preserve_raw_gain": bool(preserve_raw_gain),
        "linear_gain_db": float(linear_gain_db),
        "source_integrated_lufs": in_lufs,
        "target_lufs": target_lufs if allow_voice_norm else None,
        "true_peak_ceiling_dbtp": tp_ceiling if allow_voice_norm else None,
        "output_integrated_lufs": post_ebur.get("integrated_lufs"),
        "output_true_peak_dbtp": post_ebur.get("true_peak_dbtp"),
        "audio_filter": ",".join(tags) if tags else "immutable_copy",
        "soundscape_enabled": effective_soundscape,
        "sfx_sweeteners_enabled": effective_sfx,
        "sfx_cue_count": int(sfx_info.get("cue_count", 0)),
        "ducking_db": round(duck_val, 2) if (effective_soundscape or effective_sfx) else None,
        "jl_cut_enabled": True,
        "jl_bridges": jl_bridges,
    }
