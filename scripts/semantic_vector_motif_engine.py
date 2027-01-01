#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Semantic Vector Motifs & Cubic Bezier Kinematics Engine:
Script-to-Motif Semantic Resolver, Parameterized SVG + RoughJS Multi-Pass Sketchy Strokes +
Arabic Qalam Calligraphic Splines, RTL stroke-dashoffset Draw-On, Arc-Length Cubic Bezier
Topological Path Morphing, and Bodymovin/Lottie v5 JSON Export.

Clean-room Apache-2.0 pure-stdlib Python 3.9+ engine (100% project-agnostic under RULE #1).
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from assets_index_and_creative_vault_engine import assert_not_source_archive_target
from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION

_RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
_REGISTRY_PATH = _RESOURCES_DIR / "semantic_vector_motifs_registry.json"


def load_semantic_vector_motifs_registry() -> Dict[str, Any]:
    """Load the clean-room v23.0.0 16-concept Semantic Vector Motifs registry."""
    return (json.loads(_REGISTRY_PATH.read_text(encoding='utf-8')) if _REGISTRY_PATH.is_file() else __import__('studio_config').load_studio_resource_json(_REGISTRY_PATH.name))


def _resolve_motif(concept_id: str, reg: Dict[str, Any]) -> Dict[str, Any]:
    key = str(concept_id or "transformation").strip().lower()
    for item in reg.get("concept_motifs", []):
        if item["concept_id"].lower() == key or key in [k.lower() for k in item.get("keywords", [])]:
            return item
    return reg["concept_motifs"][0]


def _ring_to_cubic_segments(
    anchors: Sequence[Sequence[float]],
    width: int,
    height: int,
    *,
    tension: float = 0.22,
) -> List[Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]]:
    """Convert an 8-point normalized ring into closed Catmull-Rom-derived cubic Bezier segments."""
    pts = [(float(p[0]) * width, float(p[1]) * height) for p in anchors]
    n = len(pts)
    segs: List[Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]] = []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        p_next = pts[(i + 2) % n]
        c1 = (p0[0] + (p1[0] - p_prev[0]) * tension, p0[1] + (p1[1] - p_prev[1]) * tension)
        c2 = (p1[0] - (p_next[0] - p0[0]) * tension, p1[1] - (p_next[1] - p0[1]) * tension)
        segs.append((p0, c1, c2, p1))
    return segs


def _segments_to_svg_d(
    segs: Sequence[Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]],
) -> str:
    if not segs:
        return ""
    parts = [f"M {segs[0][0][0]:.2f} {segs[0][0][1]:.2f}"]
    for _, c1, c2, p1 in segs:
        parts.append(f"C {c1[0]:.2f} {c1[1]:.2f}, {c2[0]:.2f} {c2[1]:.2f}, {p1[0]:.2f} {p1[1]:.2f}")
    parts.append("Z")
    return " ".join(parts)


def _approx_path_length(
    segs: Sequence[Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]],
) -> float:
    total = 0.0
    for p0, c1, c2, p1 in segs:
        prev = p0
        for step in range(1, 9):
            t = step / 8.0
            mt = 1.0 - t
            x = mt**3 * p0[0] + 3 * mt**2 * t * c1[0] + 3 * mt * t**2 * c2[0] + t**3 * p1[0]
            y = mt**3 * p0[1] + 3 * mt**2 * t * c1[1] + 3 * mt * t**2 * c2[1] + t**3 * p1[1]
            total += math.hypot(x - prev[0], y - prev[1])
            prev = (x, y)
    return round(total, 2)


def resolve_script_to_vector_motifs(script_text: str, *, max_motifs: int = 4) -> Dict[str, Any]:
    """Extract semantic visual concepts from Arabic/English script text into parameterized motif plans."""
    reg = load_semantic_vector_motifs_registry()
    text_low = str(script_text or "").lower()
    scored: List[Tuple[int, Dict[str, Any], List[str]]] = []
    for item in reg.get("concept_motifs", []):
        hits = [kw for kw in item.get("keywords", []) if kw.lower() in text_low]
        if hits:
            scored.append((len(hits), item, hits))
    scored.sort(key=lambda tup: (-tup[0], tup[1]["concept_id"]))

    limit = max(1, int(max_motifs))
    chosen: List[Dict[str, Any]] = []
    for _, item, hits in scored[:limit]:
        chosen.append({
            "concept_id": item["concept_id"],
            "label_ar": item["label_ar"],
            "shape_archetype": item["shape_archetype"],
            "matched_keywords": hits,
            "qalam_nib_angle_deg": item["qalam_nib_angle_deg"],
        })
    if not chosen:
        fallback = _resolve_motif("transformation", reg)
        chosen.append({
            "concept_id": fallback["concept_id"],
            "label_ar": fallback["label_ar"],
            "shape_archetype": fallback["shape_archetype"],
            "matched_keywords": ["default_narrative_arc"],
            "qalam_nib_angle_deg": fallback["qalam_nib_angle_deg"],
        })
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "motif_count": len(chosen),
        "motifs": chosen,
    }


def generate_semantic_svg_motif(
    concept_id: str = "transformation",
    *,
    style: str = "clean_editorial",
    width: int = 512,
    height: int = 512,
    stroke_hex: str = "#F4C95D",
    rtl: bool = True,
    out_svg_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Generate parameterized SVG markup supporting clean, RoughJS sketchy, or Arabic qalam splines."""
    reg = load_semantic_vector_motifs_registry()
    motif = _resolve_motif(concept_id, reg)
    w = max(64, int(width))
    h = max(64, int(height))
    st = str(style or "clean_editorial").strip().lower()
    if st not in ("clean_editorial", "rough_sketch", "qalam_calligraphic"):
        st = "clean_editorial"

    anchors = list(motif["ring_anchors_8"])
    if rtl:
        anchors = list(reversed(anchors))
    base_segs = _ring_to_cubic_segments(anchors, w, h)
    path_len = _approx_path_length(base_segs)
    paths_svg: List[str] = []

    if st == "clean_editorial":
        d_str = _segments_to_svg_d(base_segs)
        paths_svg.append(
            f'  <path id="motif_primary" d="{d_str}" fill="none" stroke="{stroke_hex}" '
            f'stroke-width="6" stroke-linecap="round" stroke-linejoin="round" '
            f'stroke-dasharray="{path_len}" stroke-dashoffset="{path_len}" />'
        )
    elif st == "rough_sketch":
        rng = random.Random(f"cineflow_rough_{motif['concept_id']}")
        bow = float(motif["rough_bowing"]) * (w / 512.0) * 4.5
        for pass_idx in range(2):
            jittered = [
                [
                    p[0] + rng.uniform(-bow, bow) / w,
                    p[1] + rng.uniform(-bow, bow) / h,
                ]
                for p in anchors
            ]
            j_segs = _ring_to_cubic_segments(jittered, w, h, tension=0.25)
            d_str = _segments_to_svg_d(j_segs)
            op = "0.95" if pass_idx == 0 else "0.62"
            sw = "5.0" if pass_idx == 0 else "3.2"
            paths_svg.append(
                f'  <path id="rough_pass_{pass_idx}" d="{d_str}" fill="none" stroke="{stroke_hex}" '
                f'stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="round" '
                f'stroke-dasharray="{path_len}" stroke-dashoffset="{path_len}" />'
            )
    else:
        # Arabic Qalam variable-width calligraphic ribbon approximated via oblique nib offset polygon
        nib_rad = math.radians(float(motif["qalam_nib_angle_deg"]))
        half_w = max(4.0, w * 0.022)
        dx = math.cos(nib_rad) * half_w
        dy = math.sin(nib_rad) * half_w
        outer_pts: List[str] = []
        inner_pts: List[str] = []
        for p0, c1, c2, p1 in base_segs:
            for step in range(4):
                t = step / 4.0
                mt = 1.0 - t
                x = mt**3 * p0[0] + 3 * mt**2 * t * c1[0] + 3 * mt * t**2 * c2[0] + t**3 * p1[0]
                y = mt**3 * p0[1] + 3 * mt**2 * t * c1[1] + 3 * mt * t**2 * c2[1] + t**3 * p1[1]
                outer_pts.append(f"{x + dx:.1f},{y + dy:.1f}")
                inner_pts.append(f"{x - dx:.1f},{y - dy:.1f}")
        ribbon_pts = " ".join(outer_pts + list(reversed(inner_pts)))
        paths_svg.append(f'  <polygon id="qalam_ribbon" points="{ribbon_pts}" fill="{stroke_hex}" fill-opacity="0.92" />')
        paths_svg.append(
            f'  <path id="qalam_spine" d="{_segments_to_svg_d(base_segs)}" fill="none" '
            f'stroke="{stroke_hex}" stroke-width="2" stroke-dasharray="{path_len}" stroke-dashoffset="{path_len}" />'
        )

    svg_text = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'data-direction="{"rtl" if rtl else "ltr"}" data-concept="{motif["concept_id"]}" data-style="{st}">\n'
        + "\n".join(paths_svg)
        + "\n</svg>\n"
    )

    written_path: Optional[str] = None
    if out_svg_path is not None:
        out_p = Path(out_svg_path)
        assert_not_source_archive_target(out_p)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(svg_text, encoding="utf-8")
        written_path = str(out_p.resolve())

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "concept_id": motif["concept_id"],
        "style": st,
        "rtl_draw_on": bool(rtl),
        "path_length_px": path_len,
        "stroke_dashoffset_keyframes": {"start": path_len, "end": 0.0},
        "svg_markup": svg_text,
        "svg_path": written_path,
    }


def _hex_to_lottie_rgb(hex_color: str) -> List[float]:
    h = str(hex_color or "#F4C95D").lstrip("#")
    if len(h) != 6:
        h = "F4C95D"
    return [round(int(h[i : i + 2], 16) / 255.0, 4) for i in (0, 2, 4)] + [1.0]


def compile_bezier_morph_and_lottie(
    from_concept: str = "tension",
    to_concept: str = "harmony",
    *,
    duration_frames: int = 36,
    fps: int = 30,
    width: int = 512,
    height: int = 512,
    stroke_hex: str = "#F4C95D",
) -> Dict[str, Any]:
    """Compile topological 1:1 cubic Bezier morph keyframes and Bodymovin/Lottie v5 JSON."""
    reg = load_semantic_vector_motifs_registry()
    m_a = _resolve_motif(from_concept, reg)
    m_b = _resolve_motif(to_concept, reg)
    dur_f = max(6, int(duration_frames))
    eff_fps = max(12, int(fps))

    ring_a = m_a["ring_anchors_8"]
    ring_b = m_b["ring_anchors_8"]
    sampled_paths: Dict[str, str] = {}
    for label, alpha in (("t_0.0", 0.0), ("t_0.5", 0.5), ("t_1.0", 1.0)):
        interp = [
            [
                round(a[0] + (b[0] - a[0]) * alpha, 4),
                round(a[1] + (b[1] - a[1]) * alpha, 4),
            ]
            for a, b in zip(ring_a, ring_b)
        ]
        sampled_paths[label] = _segments_to_svg_d(_ring_to_cubic_segments(interp, width, height))

    def _to_lottie_shape(anchors: Sequence[Sequence[float]]) -> Dict[str, Any]:
        segs = _ring_to_cubic_segments(anchors, width, height)
        verts: List[List[float]] = []
        in_t: List[List[float]] = []
        out_t: List[List[float]] = []
        n = len(segs)
        for i in range(n):
            p0 = segs[i][0]
            c_out = segs[i][1]
            c_in = segs[(i - 1) % n][2]
            verts.append([round(p0[0], 2), round(p0[1], 2)])
            in_t.append([round(c_in[0] - p0[0], 2), round(c_in[1] - p0[1], 2)])
            out_t.append([round(c_out[0] - p0[0], 2), round(c_out[1] - p0[1], 2)])
        return {"c": True, "v": verts, "i": in_t, "o": out_t}

    lottie_doc: Dict[str, Any] = {
        "v": "5.9.0",
        "fr": eff_fps,
        "ip": 0,
        "op": dur_f,
        "w": width,
        "h": height,
        "nm": f"CineFlow_Morph_{m_a['concept_id']}_to_{m_b['concept_id']}",
        "ddd": 0,
        "assets": [],
        "layers": [
            {
                "ddd": 0,
                "ind": 1,
                "ty": 4,
                "nm": "SemanticBezierMorph",
                "sr": 1,
                "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [0, 0, 0]}, "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100, 100, 100]}},
                "shapes": [
                    {
                        "ty": "sh",
                        "nm": "MorphPath",
                        "ks": {
                            "a": 1,
                            "k": [
                                {
                                    "t": 0,
                                    "s": [_to_lottie_shape(ring_a)],
                                    "o": {"x": [0.22], "y": [1.0]},
                                    "i": {"x": [0.36], "y": [1.0]},
                                },
                                {
                                    "t": dur_f,
                                    "s": [_to_lottie_shape(ring_b)],
                                },
                            ],
                        },
                    },
                    {
                        "ty": "st",
                        "nm": "MotifStroke",
                        "c": {"a": 0, "k": _hex_to_lottie_rgb(stroke_hex)},
                        "o": {"a": 0, "k": 100},
                        "w": {"a": 0, "k": 6},
                        "lc": 2,
                        "lj": 2,
                    },
                ],
                "ip": 0,
                "op": dur_f,
                "st": 0,
            }
        ],
    }

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(ring_a) == len(ring_b) == 8,
        "from_concept": m_a["concept_id"],
        "to_concept": m_b["concept_id"],
        "matched_vertex_count": len(ring_a),
        "duration_frames": dur_f,
        "fps": eff_fps,
        "sampled_svg_paths": sampled_paths,
        "lottie_v5_json": lottie_doc,
    }
