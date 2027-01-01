#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Transhuman Lateral-Imagination Engine (Koestler Bisociation,
Fauconnier-Turner Conceptual Blending, De Bono PO Provocation, Top-3 Literal Cliche Ban,
3-Tier Divergence Pitches, Genie 4 -> NB3 2K -> Omni 1.2 Portal/Scale-Morph Choreography) &
4-Stream Consciousness Nourishment + Post-Render Festival Jury & Goosebump Gate (Gate J).

Clean-room Apache-2.0 pure-stdlib Python 3.9+ engine (100% project-agnostic under RULE #1).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set

from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION

_RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
_REGISTRY_PATH = _RESOURCES_DIR / "transhuman_bisociation_and_jury_rubric.json"
_DRAMATURGY_PATH = _RESOURCES_DIR / "auteur_dramaturgy_and_canon_patterns.json"
_TOKEN_RE = re.compile(r"[\w\u0600-\u06FF]+", re.UNICODE)


def load_transhuman_and_jury_registry() -> Dict[str, Any]:
    """Load the clean-room v23.0.0 Bisociation, Genie 4 Choreography & Gate J Jury registry."""
    return (json.loads(_REGISTRY_PATH.read_text(encoding='utf-8')) if _REGISTRY_PATH.is_file() else __import__('studio_config').load_studio_resource_json(_REGISTRY_PATH.name))


def _char_trigrams(text: str) -> Set[str]:
    norm = " ".join(_TOKEN_RE.findall(str(text or "").lower()))
    if len(norm) < 3:
        return {norm} if norm else set()
    return {norm[i : i + 3] for i in range(len(norm) - 2)}


def _semantic_novelty_distance(candidate: str, cliches: Sequence[str]) -> float:
    c_grams = _char_trigrams(candidate)
    if not c_grams or not cliches:
        return 1.0
    max_sim = 0.0
    for cl in cliches:
        b_grams = _char_trigrams(cl)
        if not b_grams:
            continue
        inter = len(c_grams & b_grams)
        union = len(c_grams | b_grams)
        sim = (inter / float(union)) if union > 0 else 0.0
        max_sim = max(max_sim, sim)
    return round(1.0 - max_sim, 4)


def generate_bisociation_and_po_concepts(
    brief: str,
    *,
    matrix_b_domain: str = "horology",
    po_operator: str = "reversal",
) -> Dict[str, Any]:
    """Collide Matrix A (brief) x Matrix B (orthogonal domain) via Koestler Bisociation & De Bono PO."""
    reg = load_transhuman_and_jury_registry()
    domains = reg.get("bisociation_matrix_b_domains", [])
    d_key = str(matrix_b_domain or "horology").strip().lower()
    domain = next((d for d in domains if d["domain_id"] == d_key), domains[0])

    po_map = reg.get("de_bono_po_operators", {})
    p_key = str(po_operator or "reversal").strip().lower()
    if p_key not in po_map:
        p_key = "reversal"
    po_spec = po_map[p_key]

    brief_clean = str(brief or "Human craft and memory").strip()
    prims = ", ".join(domain["primitives"])
    blend_premise = (
        f"Double-Scope Blend [{brief_clean}] x [{domain['domain_id']}]: "
        f"use {prims} to {domain['transform_verb']}."
    )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "matrix_a_brief": brief_clean,
        "matrix_b_domain": domain["domain_id"],
        "matrix_b_primitives": domain["primitives"],
        "emergent_bisociation_premise": blend_premise,
        "de_bono_po_operator": p_key,
        "de_bono_po_statement": po_spec["po_template"],
        "movement_extraction_directive": po_spec["movement_rule"],
    }


def audit_cliche_distance_and_3tier_pitches(
    brief: str,
    *,
    banned_top3_cliches: Optional[Sequence[str]] = None,
    candidate_pitch: str = "",
    min_novelty_distance: float = 0.65,
) -> Dict[str, Any]:
    """Enforce Top-3 Literal Cliche Ban via trigram novelty distance and emit 3-Tier Divergence Pitches."""
    brief_clean = str(brief or "Editorial story").strip()
    cliches = [str(c).strip() for c in (banned_top3_cliches or ()) if str(c).strip()]
    if len(cliches) < 3:
        defaults = [
            f"Literal stock slow-motion montage of {brief_clean} at sunset",
            f"Generic talking narrator explaining {brief_clean} over cliché corporate music",
            f"Obvious clock ticking or calendar pages flipping for {brief_clean}",
        ]
        for item in defaults:
            if len(cliches) >= 3:
                break
            cliches.append(item)

    b_lat = generate_bisociation_and_po_concepts(brief_clean, matrix_b_domain="optics", po_operator="reversal")
    b_por = generate_bisociation_and_po_concepts(brief_clean, matrix_b_domain="origami_topology", po_operator="exaggeration")

    pitches = {
        "tier_1_elevated_grounded": (
            f"Observational cinema on '{brief_clean}' anchored in tactile diegetic micro-sounds, "
            "natural foreground veils, and a 1.5s pre-climax room-tone breath without literal exposition."
        ),
        "tier_2_lateral_bisociation": b_lat["emergent_bisociation_premise"] + " Paired with Chion audiovisual counterpoint.",
        "tier_3_transhuman_portal": (
            b_por["emergent_bisociation_premise"]
            + " Choreographed via Genie 4 interactive camera blocking -> NB3 2K Start/End anchors -> Omni 1.2 continuous scale-morph."
        ),
    }

    cand = str(candidate_pitch or "").strip() or pitches["tier_2_lateral_bisociation"]
    dist = _semantic_novelty_distance(cand, cliches[:3])
    passed = dist >= float(min_novelty_distance)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": passed,
        "cliche_consensus_top3_banned": cliches[:3],
        "candidate_pitch": cand,
        "novelty_distance": dist,
        "min_novelty_distance": float(min_novelty_distance),
        "cliche_violation": None if passed else "CANDIDATE_TOO_CLOSE_TO_TOP3_LITERAL_CLICHE",
        "three_tier_pitches": pitches,
    }


def compile_transhuman_portal_choreography(
    brief: str,
    *,
    template_id: str = "macro_to_cosmic_scale_morph",
    duration_s: float = 10.0,
) -> Dict[str, Any]:
    """Compile a 3-stage Genie 4 (models/genie-4) -> NB3 2K Anchors -> Omni 1.2 / Veo 3.1 choreography."""
    reg = load_transhuman_and_jury_registry()
    templates = reg.get("genie4_portal_choreographies", [])
    key = str(template_id or "macro_to_cosmic_scale_morph").strip().lower()
    tpl = next((t for t in templates if t["template_id"] == key), templates[0])
    dur = max(3.0, min(40.0, float(duration_s)))

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "template_id": tpl["template_id"],
        "brief": str(brief or "").strip(),
        "duration_s": dur,
        "stage_1_genie4_world_scout": {
            "model_id": "models/genie-4",
            "fps": 24,
            "audio_sample_rate_hz": 48000,
            "camera_blocking": tpl["genie4_camera"],
        },
        "stage_2_nb3_2k_anchor_lock": {
            "platform": "https://flow.google.com/",
            "model": "Nano Banana 3 (2K)",
            "paired_anchors": tpl["nb3_anchors"],
            "max_scale_drift_pct": 8.0,
        },
        "stage_3_omni_execution": {
            "models": ["Omni 1.2 Flash", "Veo 3.1"],
            "execution_mode": tpl["omni_execution"],
            "seam_continuity_rule": "Verify <=8% drift and zero residual emitters before upscale.",
        },
    }


def deconstruct_reference_dramaturgy_and_nourishment(
    reference_notes: str,
    *,
    silent_windows_s: Optional[Sequence[float]] = None,
    counterpoint_count: int = 0,
) -> Dict[str, Any]:
    """Synthesize Streams 1-3 of Digital/Visual Consciousness Nourishment (Canon, Reference, Cross-Art)."""
    dram = json.loads(_DRAMATURGY_PATH.read_text(encoding="utf-8"))
    reg = load_transhuman_and_jury_registry()
    silences = [float(s) for s in (silent_windows_s or ()) if float(s) > 0]
    notes_low = str(reference_notes or "").lower()
    matched_canon = [
        p for p in dram.get("auteur_canon_patterns", [])
        if any(tok in notes_low for tok in p["pattern_id"].split("_"))
    ]
    if not matched_canon:
        matched_canon = dram.get("auteur_canon_patterns", [])[:3]

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "stream_1_auteur_canon_matches": matched_canon,
        "stream_2_deep_reference_deconstruction": {
            "intentional_silence_windows_count": len(silences),
            "total_silence_breath_s": round(sum(silences), 3),
            "detected_counterpoint_beats": int(counterpoint_count),
            "beyond_surface_rgb_k4": True,
        },
        "stream_3_cross_art_metaphor_domains": [
            d["domain_id"] for d in reg.get("bisociation_matrix_b_domains", [])[:6]
        ],
    }


def evaluate_festival_jury_and_goosebump_gate(
    axis_scores: Dict[str, float],
    *,
    technical_12point_passed: bool = True,
) -> Dict[str, Any]:
    """Execute Stream 4 Post-Render Festival Jury & ITPRA Goosebump Gate (Gate J) after 12/12 technical QA."""
    reg = load_transhuman_and_jury_registry()
    rubric = reg.get("gate_j_itpra_rubric", {})
    min_comp = float(rubric.get("min_composite_score", 7.5))
    min_axis = float(rubric.get("min_axis_score", 6.0))
    axes = rubric.get("axes", [])

    weighted_sum = 0.0
    total_w = 0.0
    normalized_scores: Dict[str, float] = {}
    failing_axes: List[Dict[str, Any]] = []
    repairs: List[str] = []

    for ax in axes:
        aid = str(ax["axis_id"])
        weight = float(ax["weight"])
        raw_val = axis_scores.get(aid)
        score = max(0.0, min(10.0, float(raw_val))) if raw_val is not None else 0.0
        normalized_scores[aid] = round(score, 2)
        weighted_sum += score * weight
        total_w += weight
        if score < min_axis:
            failing_axes.append({"axis_id": aid, "score": round(score, 2), "min_required": min_axis})
            repairs.append(f"[{aid}] {ax['repair_directive']}")

    composite = round(weighted_sum / total_w, 2) if total_w > 0 else 0.0
    if composite < min_comp and not repairs:
        repairs.append("Composite aesthetic score below 7.5/10: elevate surprise pivot, silence contrast, and counterpoint depth.")

    gate_passed = bool(technical_12point_passed) and (composite >= min_comp) and (len(failing_axes) == 0)
    if not technical_12point_passed:
        verdict = "BLOCKED_BY_TECHNICAL_12POINT_QA"
    elif gate_passed:
        verdict = "FESTIVAL_JURY_APPROVED"
    else:
        verdict = "JURY_RE_EDIT_REQUIRED"

    return {
        "engine_version": ENGINE_VERSION,
        "gate_id": "Gate_J_Festival_Jury_ITPRA",
        "technical_12point_passed": bool(technical_12point_passed),
        "passed": gate_passed,
        "verdict": verdict,
        "composite_score_10": composite,
        "min_composite_required": min_comp,
        "min_axis_required": min_axis,
        "axis_scores": normalized_scores,
        "failing_axes": failing_axes,
        "repair_directives": repairs,
    }
