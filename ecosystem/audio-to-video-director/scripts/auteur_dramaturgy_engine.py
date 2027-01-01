#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Auteur Screenwriter & Cinematic Dramaturg Engine:
Michel Chion Audiovisual Counterpoint (`counterpoint_exempt`), Epistemic Dramatic Gap
Tracker (`Payoff Debt`), Kishotenketsu (`Ki-Sho-Ten-Ketsu`) 4-Act Non-Conflict Compiler,
Visual/Sonic Leitmotif Lifecycle Tracker (`Seed -> Mutation -> Payoff`), and
Mise-en-Scene Lens Psychology Matrix bridged to Borderless Flow Prose.

Clean-room Apache-2.0 pure-stdlib Python 3.9+ engine (100% project-agnostic under RULE #1).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION

_RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
_REGISTRY_PATH = _RESOURCES_DIR / "auteur_dramaturgy_and_canon_patterns.json"

_OPTICAL_TOKEN_RE = re.compile(r"\b\d+\s*mm\b|\bf/\d+(?:\.\d+)?\b|\bT\d+(?:\.\d+)?\b", re.IGNORECASE)
_HARD_SELL_TEN_RE = re.compile(r"buy now|discount|limited offer|promo code|اشتر الآن|خصم|عرض محدود|كود خصم", re.IGNORECASE)


def load_auteur_dramaturgy_registry() -> Dict[str, Any]:
    """Load the clean-room v23.0.0 Auteur Dramaturgy & Canon Patterns registry."""
    return (json.loads(_REGISTRY_PATH.read_text(encoding='utf-8')) if _REGISTRY_PATH.is_file() else __import__('studio_config').load_studio_resource_json(_REGISTRY_PATH.name))


def plan_audiovisual_counterpoint(
    scenes: Sequence[Dict[str, Any]],
    *,
    default_mode: str = "ironic_counterpoint",
) -> Dict[str, Any]:
    """Apply Michel Chion's Audiovisual Contract and mark intentional subtext scenes as counterpoint_exempt."""
    reg = load_auteur_dramaturgy_registry()
    modes = reg.get("chion_counterpoint_modes", {})
    fallback_mode = str(default_mode or "ironic_counterpoint").strip().lower()
    if fallback_mode not in modes:
        fallback_mode = "ironic_counterpoint"

    annotated: List[Dict[str, Any]] = []
    exempt_count = 0
    for idx, sc in enumerate(scenes):
        rec = dict(sc)
        mode = str(rec.get("chion_mode") or fallback_mode).strip().lower()
        if mode not in modes:
            mode = fallback_mode
        contract = modes[mode]
        sync_mode = str(contract["sync_mode"])
        vis_x = str(rec.get("visual_surface") or rec.get("visual") or "visual_frame")
        aud_y = str(rec.get("spoken_subtext") or rec.get("dialogue") or "spoken_line")
        thesis = str(rec.get("subtext_tension_thesis") or "").strip()
        if sync_mode == "counterpoint_exempt":
            exempt_count += 1
            if not thesis:
                thesis = f"Counterpoint ({mode}): Visual '{vis_x}' collides with Audio '{aud_y}' to yield unspoken emotional subtext."
        rec["scene_id"] = str(rec.get("scene_id") or f"scene_{idx + 1:02d}")
        rec["chion_mode"] = mode
        rec["sync_mode"] = sync_mode
        rec["subtext_tension_thesis"] = thesis
        annotated.append(rec)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "scene_count": len(annotated),
        "counterpoint_exempt_count": exempt_count,
        "scenes": annotated,
    }


def audit_dramatic_gap_curve(
    scenes: Sequence[Dict[str, Any]],
    *,
    allow_open_ending: bool = False,
) -> Dict[str, Any]:
    """Track epistemic asymmetry (Audience vs Subject knowledge) and unanswered Payoff Debt."""
    open_questions: Dict[str, str] = {}
    curve: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []

    for idx, sc in enumerate(scenes):
        sid = str(sc.get("scene_id") or f"scene_{idx + 1:02d}")
        aud_k = set(sc.get("audience_knows") or ())
        sub_k = set(sc.get("subject_knows") or ())
        for q in sc.get("opens_questions") or ():
            open_questions[str(q)] = sid
        for q in sc.get("resolves_questions") or ():
            open_questions.pop(str(q), None)

        if aud_k - sub_k:
            gap_mode = "dramatic_irony_suspense"
        elif sub_k - aud_k:
            gap_mode = "mystery_curiosity"
        elif sc.get("resolves_questions"):
            gap_mode = "revelation_payoff"
        else:
            gap_mode = "shared_baseline"

        curve.append({
            "scene_id": sid,
            "epistemic_mode": gap_mode,
            "audience_only_count": len(aud_k - sub_k),
            "subject_only_count": len(sub_k - aud_k),
            "active_payoff_debt": len(open_questions),
        })

    unresolved = sorted(open_questions.keys())
    if unresolved and not allow_open_ending:
        violations.append({
            "code": "UNRESOLVED_DRAMATIC_GAP_PAYOFF_DEBT",
            "unresolved_questions": unresolved,
            "detail": f"{len(unresolved)} planted narrative question(s) remain unclosed at finale: {unresolved}",
        })

    return {
        "engine_version": ENGINE_VERSION,
        "passed": len(violations) == 0,
        "scenes_audited": len(curve),
        "final_payoff_debt": len(unresolved),
        "unresolved_questions": unresolved,
        "epistemic_curve": curve,
        "violations": violations,
    }


def compile_kishotenketsu_blueprint(
    topic: str,
    *,
    duration_s: float = 60.0,
    twist_perspective: str = "",
) -> Dict[str, Any]:
    """Compile and validate a 4-act non-conflict Kishotenketsu (Ki-Sho-Ten-Ketsu) blueprint."""
    reg = load_auteur_dramaturgy_registry()
    dur = max(12.0, float(duration_s))
    topic_clean = str(topic or "Editorial human portrait").strip()
    ten_text = str(twist_perspective or "").strip() or (
        f"Shift temporal or spatial scale on '{topic_clean}' to reveal an unexpected emotional symmetry."
    )

    violations: List[Dict[str, str]] = []
    if _HARD_SELL_TEN_RE.search(ten_text):
        violations.append({
            "code": "KISHOTENKETSU_TEN_CORRUPTED_BY_HARD_SELL",
            "detail": "Act 3 (Ten) must pivot perspective or scale harmoniously, never collapse into a hard-sell promo offer.",
        })

    ratios = (0.25, 0.30, 0.23, 0.22)
    acts_meta = reg.get("kishotenketsu_acts", [])
    cursor = 0.0
    acts_out: List[Dict[str, Any]] = []
    for meta, frac in zip(acts_meta, ratios):
        act_dur = round(dur * frac, 2)
        acts_out.append({
            "act": meta["act"],
            "label": meta["label"],
            "start_s": round(cursor, 2),
            "end_s": round(min(dur, cursor + act_dur), 2),
            "duration_s": act_dur,
            "dramaturgical_role": meta["role"],
            "prompt_focus": ten_text if meta["act"] == "ten" else f"{meta['label']} for: {topic_clean}",
        })
        cursor += act_dur

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(violations) == 0,
        "structure": "kishotenketsu_4act_non_conflict",
        "topic": topic_clean,
        "duration_s": dur,
        "acts": acts_out,
        "violations": violations,
    }


def track_leitmotif_lifecycle(events: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate Visual/Sonic Leitmotif evolution (Seed -> Mutation -> Payoff) vs flat spam."""
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for ev in events:
        mid = str(ev.get("motif_id") or "motif_default")
        grouped.setdefault(mid, []).append(dict(ev))

    reports: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []
    for mid, items in grouped.items():
        stages = [str(it.get("stage") or "").lower() for it in items]
        signatures = [
            (
                str(it.get("color_or_scale") or ""),
                str(it.get("acoustic_or_maqam") or ""),
                str(it.get("meaning_shift") or ""),
            )
            for it in items
        ]
        distinct_mutations = len(set(signatures))
        has_seed = "seed" in stages
        has_payoff = "payoff" in stages
        mutated = distinct_mutations >= 2 or "mutation" in stages
        evolved = has_seed and has_payoff and mutated
        if len(items) >= 2 and not mutated:
            violations.append({
                "code": "FLAT_UNMUTATED_MOTIF_REPEAT",
                "motif_id": mid,
                "detail": f"Motif '{mid}' repeats {len(items)} times with identical sensory parameters; mutate scale, light, or acoustics.",
            })
        reports.append({
            "motif_id": mid,
            "appearances": len(items),
            "has_seed": has_seed,
            "has_mutation": mutated,
            "has_payoff": has_payoff,
            "distinct_sensory_states": distinct_mutations,
            "resolved": evolved,
            "exempt_rule55_semantic_repeat": evolved,
        })

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(violations) == 0 and all(r["resolved"] for r in reports) if reports else False,
        "motifs_tracked": len(reports),
        "leitmotifs": reports,
        "violations": violations,
    }


def compile_lens_psychology_plan(
    emotional_state: str = "intimacy_vulnerability",
    *,
    power_relation: str = "eye_level_equal",
) -> Dict[str, Any]:
    """Map dramatic emotion to internal optical telemetry and clean borderless Google Flow prose."""
    reg = load_auteur_dramaturgy_registry()
    matrix = reg.get("lens_psychology_matrix", {})
    key = str(emotional_state or "intimacy_vulnerability").strip().lower()
    if key not in matrix:
        key = "intimacy_vulnerability"
    spec = dict(matrix[key])
    prose = str(spec["flow_borderless_prose"])
    power_note = {
        "dominant_subject": "Camera respects the subject from slightly beneath eye level to accentuate quiet authority.",
        "vulnerable_subject": "Camera observes from a gently elevated angle so surrounding architecture weighs on the frame.",
        "eye_level_equal": "Camera holds empathetic eye-level parity with the subject.",
    }.get(str(power_relation or "eye_level_equal").strip().lower(), "Camera holds empathetic eye-level parity.")
    full_prose = f"{prose} {power_note}"
    hud_leaks = _OPTICAL_TOKEN_RE.findall(full_prose)

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(hud_leaks) == 0,
        "emotional_state": key,
        "power_relation": power_relation,
        "internal_optical_telemetry": {
            "focal_length_mm": spec["focal_length_mm"],
            "t_stop": spec["t_stop"],
            "camera_height": spec["camera_height"],
            "blocking_geometry": spec["blocking_geometry"],
            "negative_space_ratio": spec["negative_space_ratio"],
        },
        "flow_borderless_prose": full_prose,
        "stripped_numeric_hud_tokens": hud_leaks,
    }
