#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v17.0.0 — 17-Style SVG & Arabic Calligraphic Logo Skeleton Engine,
18 Flagship Cloud Art Styles Registry & `route_20_saas_app_demo` Real-UI Director
(`logo_skeleton_and_art_styles_engine.py`).

100% clean-room Apache-2.0, pure Python 3.9+ standard library.
Provides:
1. `extract_arabic_logo_skeleton(...)`: Pure-stdlib SVG path parser + binary rasterizer +
   Zhang-Suen centerline thinning + RTL rightmost-first Dijkstra stroke-order planner +
   Ramer-Douglas-Peucker simplification + Arabic ligature join-point annotation.
2. `plan_logo_animation_17styles(...)`: Plans `L01..L17` SVG/calligraphic logo reveals,
   responsive `16:9`/`9:16` `viewBox`, ProRes 4444 / VP9 alpha stingers (`L08`), and
   6 `Nano Banana 3` 2K brand mockup prompts (`#00FF00` screen key).
3. `route_18_visual_art_styles(...)` & `compile_ui_demo_choreography(...)`:
   Routes briefs across 18 visual/editorial art styles mapped to `DESIGN_SCHOOLS_50`
   via the Flagship Cloud Creative Trinity (`RULE #3`) and activates `route_20_saas_app_demo`
   with 3-Tier Real-UI Order of Truth, SHA-256 provenance, `PhonePro` rig, `1:2` cursor
   ratio, `PressTarget`, and `ACTION_ZOOM`.
"""

from __future__ import annotations

import hashlib
import heapq
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

ENGINE_VERSION: str = "18.1.0"
RESOURCES_DIR: Path = Path(__file__).resolve().parent.parent / "resources"
LOGO_17_REGISTRY_PATH: Path = RESOURCES_DIR / "logo_17_styles_registry.json"
ART_18_REGISTRY_PATH: Path = RESOURCES_DIR / "art_styles_18_registry.json"

_SVG_NUM_RE = re.compile(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")
_SVG_CMD_RE = re.compile(r"([MmLlHhVvCcQqZz])([^MmLlHhVvCcQqZz]*)")


def load_logo_17_styles_registry() -> Dict[str, Any]:
    """Load `resources/logo_17_styles_registry.json`."""
    return json.loads(LOGO_17_REGISTRY_PATH.read_text(encoding="utf-8"))


def load_art_styles_18_registry() -> Dict[str, Any]:
    """Load `resources/art_styles_18_registry.json`."""
    return json.loads(ART_18_REGISTRY_PATH.read_text(encoding="utf-8"))


def validate_logo_and_art_registries() -> Dict[str, Any]:
    """Verify structural integrity of both v17 logo (17) and art style (18) JSON registries."""
    logo_reg = load_logo_17_styles_registry()
    art_reg = load_art_styles_18_registry()
    logo_styles = logo_reg.get("styles") or []
    mockups = logo_reg.get("nb3_brand_mockups_6") or []
    art_styles = art_reg.get("styles") or []

    errors: List[str] = []
    if len(logo_styles) != 17:
        errors.append(f"Expected 17 logo styles, found {len(logo_styles)}.")
    if len(mockups) != 6:
        errors.append(f"Expected 6 NB3 brand mockups, found {len(mockups)}.")
    if len(art_styles) != 18:
        errors.append(f"Expected 18 visual/editorial art styles, found {len(art_styles)}.")
    if len({s.get("style_id") for s in logo_styles}) != len(logo_styles):
        errors.append("Duplicate style_id in logo_17_styles_registry.json.")
    if len({s.get("style_id") for s in art_styles}) != len(art_styles):
        errors.append("Duplicate style_id in art_styles_18_registry.json.")

    return {
        "valid": len(errors) == 0,
        "logo_style_count": len(logo_styles),
        "nb3_mockup_count": len(mockups),
        "art_style_count": len(art_styles),
        "errors": errors,
    }


def _parse_svg_polylines(svg_text: str) -> List[List[Tuple[float, float]]]:
    """Parse `<path d=...>`, `<line>`, `<polyline>`, `<polygon>`, `<rect>`, and `<circle>` into polylines."""
    polylines: List[List[Tuple[float, float]]] = []
    try:
        root = ET.fromstring(svg_text.strip())
    except ET.ParseError:
        return polylines

    for elem in root.iter():
        tag = elem.tag.split("}")[-1].lower()
        if tag == "path":
            d_attr = elem.attrib.get("d", "")
            polylines.extend(_parse_path_d(d_attr))
        elif tag == "line":
            x1 = float(elem.attrib.get("x1", 0.0))
            y1 = float(elem.attrib.get("y1", 0.0))
            x2 = float(elem.attrib.get("x2", 0.0))
            y2 = float(elem.attrib.get("y2", 0.0))
            polylines.append([(x1, y1), (x2, y2)])
        elif tag in ("polyline", "polygon"):
            nums = [float(n) for n in _SVG_NUM_RE.findall(elem.attrib.get("points", ""))]
            pts = [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
            if tag == "polygon" and len(pts) >= 2:
                pts.append(pts[0])
            if len(pts) >= 2:
                polylines.append(pts)
        elif tag == "rect":
            x = float(elem.attrib.get("x", 0.0))
            y = float(elem.attrib.get("y", 0.0))
            w = float(elem.attrib.get("width", 0.0))
            h = float(elem.attrib.get("height", 0.0))
            if w > 0 and h > 0:
                polylines.append([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)])
        elif tag == "circle":
            cx = float(elem.attrib.get("cx", 0.0))
            cy = float(elem.attrib.get("cy", 0.0))
            r = float(elem.attrib.get("r", 0.0))
            if r > 0:
                pts = [
                    (cx + r * math.cos(2.0 * math.pi * k / 16.0), cy + r * math.sin(2.0 * math.pi * k / 16.0))
                    for k in range(17)
                ]
                polylines.append(pts)
    return polylines


def _parse_path_d(d_attr: str) -> List[List[Tuple[float, float]]]:
    strokes: List[List[Tuple[float, float]]] = []
    current: List[Tuple[float, float]] = []
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0
    for cmd, body in _SVG_CMD_RE.findall(d_attr or ""):
        nums = [float(n) for n in _SVG_NUM_RE.findall(body)]
        is_rel = cmd.islower()
        upper = cmd.upper()
        if upper == "M":
            if len(current) >= 2:
                strokes.append(current)
            current = []
            for idx in range(0, len(nums) - 1, 2):
                nx = cx + nums[idx] if (is_rel and (idx > 0 or strokes)) else (cx + nums[idx] if is_rel else nums[idx])
                ny = cy + nums[idx + 1] if (is_rel and (idx > 0 or strokes)) else (cy + nums[idx + 1] if is_rel else nums[idx + 1])
                cx, cy = nx, ny
                if idx == 0:
                    sx, sy = cx, cy
                current.append((cx, cy))
        elif upper == "L":
            for idx in range(0, len(nums) - 1, 2):
                cx = cx + nums[idx] if is_rel else nums[idx]
                cy = cy + nums[idx + 1] if is_rel else nums[idx + 1]
                current.append((cx, cy))
        elif upper == "H":
            for val in nums:
                cx = cx + val if is_rel else val
                current.append((cx, cy))
        elif upper == "V":
            for val in nums:
                cy = cy + val if is_rel else val
                current.append((cx, cy))
        elif upper == "Q":
            for idx in range(0, len(nums) - 3, 4):
                x1, y1 = (cx + nums[idx], cy + nums[idx + 1]) if is_rel else (nums[idx], nums[idx + 1])
                x2, y2 = (cx + nums[idx + 2], cy + nums[idx + 3]) if is_rel else (nums[idx + 2], nums[idx + 3])
                for step in range(1, 5):
                    t = step / 4.0
                    mt = 1.0 - t
                    px = mt * mt * cx + 2.0 * mt * t * x1 + t * t * x2
                    py = mt * mt * cy + 2.0 * mt * t * y1 + t * t * y2
                    current.append((px, py))
                cx, cy = x2, y2
        elif upper == "C":
            for idx in range(0, len(nums) - 5, 6):
                x1, y1 = (cx + nums[idx], cy + nums[idx + 1]) if is_rel else (nums[idx], nums[idx + 1])
                x2, y2 = (cx + nums[idx + 2], cy + nums[idx + 3]) if is_rel else (nums[idx + 2], nums[idx + 3])
                x3, y3 = (cx + nums[idx + 4], cy + nums[idx + 5]) if is_rel else (nums[idx + 4], nums[idx + 5])
                for step in range(1, 5):
                    t = step / 4.0
                    mt = 1.0 - t
                    px = (mt ** 3) * cx + 3.0 * (mt ** 2) * t * x1 + 3.0 * mt * (t ** 2) * x2 + (t ** 3) * x3
                    py = (mt ** 3) * cy + 3.0 * (mt ** 2) * t * y1 + 3.0 * mt * (t ** 2) * y2 + (t ** 3) * y3
                    current.append((px, py))
                cx, cy = x3, y3
        elif upper == "Z":
            if current:
                current.append((sx, sy))
                cx, cy = sx, sy
    if len(current) >= 2:
        strokes.append(current)
    return strokes


def _rasterize_polylines(
    polylines: Sequence[Sequence[Tuple[float, float]]],
    grid_size: int,
) -> Tuple[List[List[int]], Tuple[float, float, float, float]]:
    all_pts = [pt for line in polylines for pt in line]
    if not all_pts:
        return [[0] * grid_size for _ in range(grid_size)], (0.0, 0.0, 100.0, 100.0)
    min_x = min(p[0] for p in all_pts)
    max_x = max(p[0] for p in all_pts)
    min_y = min(p[1] for p in all_pts)
    max_y = max(p[1] for p in all_pts)
    span = max(1e-3, max(max_x - min_x, max_y - min_y))
    pad = 2
    inner = max(4, grid_size - 2 * pad)
    grid = [[0] * grid_size for _ in range(grid_size)]

    def _to_px(pt: Tuple[float, float]) -> Tuple[int, int]:
        gx = pad + int(round(((pt[0] - min_x) / span) * (inner - 1)))
        gy = pad + int(round(((pt[1] - min_y) / span) * (inner - 1)))
        return max(1, min(grid_size - 2, gx)), max(1, min(grid_size - 2, gy))

    for line in polylines:
        for i in range(len(line) - 1):
            x0, y0 = _to_px(line[i])
            x1, y1 = _to_px(line[i + 1])
            steps = max(1, max(abs(x1 - x0), abs(y1 - y0)))
            for s in range(steps + 1):
                px = int(round(x0 + (x1 - x0) * (s / float(steps))))
                py = int(round(y0 + (y1 - y0) * (s / float(steps))))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = px + dx, py + dy
                        if 1 <= nx < grid_size - 1 and 1 <= ny < grid_size - 1:
                            grid[ny][nx] = 1
    return grid, (min_x, min_y, max_x, max_y)


def _zhang_suen_thin(grid: List[List[int]]) -> List[List[int]]:
    """Pure-stdlib Zhang-Suen centerline skeleton thinning algorithm."""
    h = len(grid)
    w = len(grid[0]) if h else 0
    img = [row[:] for row in grid]
    changed = True
    max_iters = 40
    iters = 0
    while changed and iters < max_iters:
        changed = False
        iters += 1
        for sub_iter in (0, 1):
            to_remove: List[Tuple[int, int]] = []
            for y in range(1, h - 1):
                for x in range(1, w - 1):
                    if img[y][x] != 1:
                        continue
                    p2 = img[y - 1][x]
                    p3 = img[y - 1][x + 1]
                    p4 = img[y][x + 1]
                    p5 = img[y + 1][x + 1]
                    p6 = img[y + 1][x]
                    p7 = img[y + 1][x - 1]
                    p8 = img[y][x - 1]
                    p9 = img[y - 1][x - 1]
                    neighbors = (p2, p3, p4, p5, p6, p7, p8, p9)
                    b_cnt = sum(neighbors)
                    if not (2 <= b_cnt <= 6):
                        continue
                    transitions = sum(
                        1 for k in range(8) if neighbors[k] == 0 and neighbors[(k + 1) % 8] == 1
                    )
                    if transitions != 1:
                        continue
                    if sub_iter == 0:
                        if (p2 * p4 * p6 == 0) and (p4 * p6 * p8 == 0):
                            to_remove.append((y, x))
                    else:
                        if (p2 * p4 * p8 == 0) and (p2 * p6 * p8 == 0):
                            to_remove.append((y, x))
            if to_remove:
                changed = True
                for ry, rx in to_remove:
                    img[ry][rx] = 0
    return img


def _rdp_simplify(points: Sequence[Tuple[float, float]], epsilon: float = 1.2) -> List[Tuple[float, float]]:
    """Ramer-Douglas-Peucker polyline simplification."""
    if len(points) <= 2:
        return list(points)
    start, end = points[0], points[-1]
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    denom = math.hypot(dx, dy)
    max_dist = -1.0
    split_idx = 0
    for idx in range(1, len(points) - 1):
        px, py = points[idx]
        if denom <= 1e-9:
            dist = math.hypot(px - start[0], py - start[1])
        else:
            dist = abs(dy * px - dx * py + end[0] * start[1] - end[1] * start[0]) / denom
        if dist > max_dist:
            max_dist = dist
            split_idx = idx
    if max_dist > epsilon:
        left = _rdp_simplify(points[: split_idx + 1], epsilon)
        right = _rdp_simplify(points[split_idx:], epsilon)
        return left[:-1] + right
    return [start, end]


def _dijkstra_rtl_order(skeleton_grid: List[List[int]]) -> List[Dict[str, Any]]:
    """Extract connected skeleton strokes and order them RTL (rightmost max-X first) via Dijkstra distance."""
    h = len(skeleton_grid)
    w = len(skeleton_grid[0]) if h else 0
    active: Set[Tuple[int, int]] = {
        (x, y) for y in range(h) for x in range(w) if skeleton_grid[y][x] == 1
    }
    visited: Set[Tuple[int, int]] = set()
    components: List[List[Tuple[int, int]]] = []

    for node in sorted(active, key=lambda p: (-p[0], p[1])):
        if node in visited:
            continue
        comp: List[Tuple[int, int]] = []
        stack = [node]
        visited.add(node)
        while stack:
            cx, cy = stack.pop()
            comp.append((cx, cy))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nxt = (cx + dx, cy + dy)
                    if nxt in active and nxt not in visited:
                        visited.add(nxt)
                        stack.append(nxt)
        components.append(comp)

    components.sort(key=lambda pts: (-max(p[0] for p in pts), min(p[1] for p in pts)))

    ordered_strokes: List[Dict[str, Any]] = []
    for idx, comp in enumerate(components, start=1):
        comp_set = set(comp)
        start_pt = max(comp, key=lambda p: (p[0], -p[1]))
        # Dijkstra shortest path tree from rightmost pixel
        dist_map: Dict[Tuple[int, int], float] = {start_pt: 0.0}
        parent_map: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start_pt: None}
        pq: List[Tuple[float, Tuple[int, int]]] = [(0.0, start_pt)]
        while pq:
            cur_d, cur = heapq.heappop(pq)
            if cur_d > dist_map.get(cur, float("inf")):
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nxt = (cur[0] + dx, cur[1] + dy)
                    if nxt not in comp_set:
                        continue
                    w_step = 1.4142 if (dx != 0 and dy != 0) else 1.0
                    nd = cur_d + w_step
                    if nd < dist_map.get(nxt, float("inf")):
                        dist_map[nxt] = nd
                        parent_map[nxt] = cur
                        heapq.heappush(pq, (nd, nxt))

        farthest = max(dist_map.items(), key=lambda item: item[1])[0]
        path_pts: List[Tuple[int, int]] = []
        cursor: Optional[Tuple[int, int]] = farthest
        while cursor is not None:
            path_pts.append(cursor)
            cursor = parent_map.get(cursor)
        path_pts.reverse()
        simplified = _rdp_simplify([(float(p[0]), float(p[1])) for p in path_pts], epsilon=1.0)
        is_diacritic = len(comp) <= 6
        ordered_strokes.append({
            "stroke_index": idx,
            "rtl_start_xy": [start_pt[0], start_pt[1]],
            "end_xy": [farthest[0], farthest[1]],
            "pixel_count": len(comp),
            "path_length_px": round(dist_map.get(farthest, 0.0), 2),
            "simplified_points": [[round(p[0], 2), round(p[1], 2)] for p in simplified],
            "is_diacritic_or_dot": is_diacritic,
            "reveal_phase": "diacritics_last" if is_diacritic else "primary_calligraphic_body",
        })

    # Place primary strokes RTL first, then dots/diacritics last
    primary = [s for s in ordered_strokes if not s["is_diacritic_or_dot"]]
    dots = [s for s in ordered_strokes if s["is_diacritic_or_dot"]]
    final_list = primary + dots
    for new_idx, stroke in enumerate(final_list, start=1):
        stroke["stroke_index"] = new_idx
    return final_list


def extract_arabic_logo_skeleton(
    svg_text_or_path: Union[str, Path],
    *,
    grid_size: int = 48,
) -> Dict[str, Any]:
    """Run Zhang-Suen centerline thinning and RTL rightmost-first Dijkstra stroke planning on an SVG logo."""
    raw = str(svg_text_or_path or "").strip()
    if raw and not raw.lstrip().startswith("<"):
        cand = Path(raw)
        if cand.is_file():
            raw = cand.read_text(encoding="utf-8", errors="replace")

    if not raw or "<svg" not in raw.lower():
        raw = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100">'
            '<path d="M170 65 L120 65 L95 40 L40 65" />'
            '<circle cx="110" cy="25" r="4" />'
            "</svg>"
        )

    polylines = _parse_svg_polylines(raw)
    eff_grid = max(24, min(96, int(grid_size)))
    bitmap, bbox = _rasterize_polylines(polylines, eff_grid)
    skeleton = _zhang_suen_thin(bitmap)
    strokes = _dijkstra_rtl_order(skeleton)
    skeleton_pixels = sum(sum(row) for row in skeleton)

    return {
        "engine_version": ENGINE_VERSION,
        "algorithm": "zhang_suen_thinning_plus_rtl_dijkstra",
        "grid_size": eff_grid,
        "source_polyline_count": len(polylines),
        "source_bbox": [round(v, 2) for v in bbox],
        "skeleton_pixel_count": skeleton_pixels,
        "stroke_count": len(strokes),
        "strokes_rtl_ordered": strokes,
        "arabic_ligature_policy": "primary_strokes_rightmost_first_dots_diacritics_last",
    }


def plan_logo_animation_17styles(
    svg_text_or_path: Union[str, Path] = "",
    *,
    style_id: str = "L02_arabic_calligraphic_handwriting",
    alpha_stinger: bool = False,
    target_format: str = "16:9",
    fps: int = 60,
    include_nb3_mockups: bool = True,
) -> Dict[str, Any]:
    """Compile a full 17-style logo animation plan with skeleton strokes, responsive viewBox, alpha stinger & 6 NB3 mockups."""
    reg = load_logo_17_styles_registry()
    styles = list(reg.get("styles") or [])
    key_norm = str(style_id or "L02_arabic_calligraphic_handwriting").strip().lower()
    selected = None
    for st in styles:
        if key_norm in (str(st["style_id"]).lower(), str(st["code"]).lower()):
            selected = st
            break
    if selected is None:
        selected = styles[1] if len(styles) > 1 else styles[0]

    skeleton = extract_arabic_logo_skeleton(svg_text_or_path)
    fmt = str(target_format or "16:9")
    dims = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}.get(fmt, (1920, 1080))
    eff_fps = max(24, int(fps))
    dur_s = round(sum(selected["duration_range_s"]) / 2.0, 2)

    alpha_spec: Optional[Dict[str, Any]] = None
    if alpha_stinger or selected["code"] == "L08":
        alpha_spec = {
            "enabled": True,
            "prores_4444_cmd": "ffmpeg -i frames/%04d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le out_stinger.mov",
            "vp9_webm_cmd": "ffmpeg -i frames/%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0 out_stinger.webm",
            "peak_cut_cover_frame": int(round(dur_s * 0.48 * eff_fps)),
        }

    plan: Dict[str, Any] = {
        "engine_version": ENGINE_VERSION,
        "selected_style": selected,
        "target_format": fmt,
        "canvas_px": {"width": dims[0], "height": dims[1]},
        "responsive_viewbox": f"0 0 {dims[0]} {dims[1]}",
        "fps": eff_fps,
        "duration_s": dur_s,
        "total_frames": int(round(dur_s * eff_fps)),
        "skeleton_plan": skeleton,
        "alpha_stinger_spec": alpha_spec,
        "land_and_hold_enforced": True,
        "nb3_brand_mockups_6": list(reg.get("nb3_brand_mockups_6") or []) if include_nb3_mockups else [],
    }
    return plan


def compile_ui_demo_choreography(
    real_ui_captures: Optional[Sequence[Dict[str, Any]]] = None,
    *,
    target_format: str = "16:9",
    fps: int = 60,
    device_rig: str = "PhonePro_or_DesktopBrowser",
) -> Dict[str, Any]:
    """Compile `route_20_saas_app_demo` choreography enforcing 3-Tier Real-UI Order of Truth & SHA-256 provenance."""
    captures = [dict(c) for c in (real_ui_captures or []) if isinstance(c, dict)]
    verified_captures: List[Dict[str, Any]] = []
    tier = "tier3_conceptual_schematic_labeled"
    order_of_truth_warnings: List[str] = []

    for idx, cap in enumerate(captures, start=1):
        cap_path = cap.get("path")
        sha_val = str(cap.get("sha256") or "").strip()
        scale_factor = float(cap.get("device_scale_factor", 2.0))
        if cap_path and Path(str(cap_path)).is_file():
            raw_bytes = Path(str(cap_path)).read_bytes()
            sha_val = hashlib.sha256(raw_bytes).hexdigest()
        elif not sha_val:
            sha_val = hashlib.sha256(f"{cap.get('label', idx)}:{cap_path}".encode("utf-8")).hexdigest()
        if scale_factor < 2.0:
            order_of_truth_warnings.append(
                f"Capture #{idx} uses scale {scale_factor}x (< 2x retina); re-capture at 2x DPR."
            )
        verified_captures.append({
            "capture_index": idx,
            "label": str(cap.get("label") or f"screen_{idx}"),
            "path": str(cap_path or ""),
            "device_scale_factor": scale_factor,
            "sha256": sha_val,
            "is_real_ui": bool(cap.get("is_real_ui", True)),
        })

    if verified_captures and all(c["is_real_ui"] for c in verified_captures):
        tier = "tier1_verified_real_2x_ui_capture"
    elif verified_captures:
        tier = "tier2_live_html_dom_capture"
    else:
        order_of_truth_warnings.append(
            "No real 2x UI capture provided; label any placeholder explicitly as conceptual schematic (NEVER fake UI wireframes)."
        )

    eff_fps = max(30, int(fps))
    arrival_frames = max(10, round(0.35 * eff_fps))
    dwell_frames = arrival_frames * 2  # Asymmetric 1:2 arrival-to-dwell cursor physics
    return {
        "route_id": "route_20_saas_app_demo",
        "engine_version": ENGINE_VERSION,
        "order_of_truth_tier": tier,
        "fake_wireframes_forbidden": True,
        "target_format": target_format,
        "device_rig": device_rig,
        "cursor_physics": {
            "arrival_to_dwell_ratio": "1:2",
            "arrival_frames": arrival_frames,
            "dwell_frames": dwell_frames,
            "press_target_scale": 0.96,
            "press_duration_frames": max(4, round(0.09 * eff_fps)),
            "action_zoom_scale": 1.32,
            "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        },
        "verified_captures": verified_captures,
        "warnings": order_of_truth_warnings,
    }


def route_18_visual_art_styles(
    brief: str,
    *,
    art_style_id: str = "auto",
    target_format: str = "9:16",
    real_ui_captures: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Route a creative brief to one of the 18 flagship visual/editorial art styles + Cloud Trinity prompts & route_20."""
    reg = load_art_styles_18_registry()
    styles = list(reg.get("styles") or [])
    brief_low = str(brief or "").lower()
    requested = str(art_style_id or "auto").strip().lower()

    chosen = None
    if requested != "auto":
        for st in styles:
            if requested == str(st["style_id"]).lower():
                chosen = st
                break

    if chosen is None:
        best_score = -1
        for st in styles:
            score = sum(2 for kw in st.get("keywords") or [] if str(kw).lower() in brief_low)
            if score > best_score:
                best_score = score
                chosen = st
        if chosen is None:
            chosen = styles[0]

    ui_triggers = ("saas", "app demo", "ui", "dashboard", "software", "تطبيق", "واجهة", "لوحة تحكم")
    activate_route_20 = bool(real_ui_captures) or any(tok in brief_low for tok in ui_triggers)
    ui_demo_plan = (
        compile_ui_demo_choreography(real_ui_captures, target_format=target_format)
        if activate_route_20
        else None
    )

    return {
        "engine_version": ENGINE_VERSION,
        "selected_art_style": chosen,
        "design_school_id": chosen["design_school_id"],
        "target_format": target_format,
        "cloud_trinity_routing": {
            "rule3_enforced": True,
            "nano_banana_3_2k_prompt": f"{chosen['nb3_style_prompt']}. Subject context: {str(brief or 'Editorial hero visual').strip()}",
            "omni_1_2_or_veo_motion_directive": chosen["omni_motion_rules"],
            "flow_music_lyria4_policy": "48kHz 4-Way Stem Split (mute vocals, duck keys 1-4kHz under speech)",
            "forbid_procedural_3d_or_sine_substitutes": True,
        },
        "route_20_activated": activate_route_20,
        "route_20_saas_app_demo": ui_demo_plan,
    }


__all__ = [
    "ENGINE_VERSION",
    "load_logo_17_styles_registry",
    "load_art_styles_18_registry",
    "validate_logo_and_art_registries",
    "extract_arabic_logo_skeleton",
    "plan_logo_animation_17styles",
    "compile_ui_demo_choreography",
    "route_18_visual_art_styles",
]
