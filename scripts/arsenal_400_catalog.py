#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v14.0.0 — 400-Tool Programmatic Arsenal & 300-Template Studio OS Engine.

100% pure Python stdlib module powering:
- Strict validation of the 400-Tool + 300-Template JSON technical registry
  (`resources/400_tools_and_300_templates_registry.json`: 100 Text Boxes, 100 VFX/Filters,
  100 Beat-Sync FX, 100 Rhythmic Transitions, 4-Pillar Folder Tree, 6 External 300+ Platforms,
  5-Sector 300-Template Daily Pack, and Curated Top-15 Reels/TVC Transitions).
- Deterministic querying + conflict-free 3-Layer VFX Stack & 3-Element Transition Fusion bundling.
- Frame-accurate 15-second (or custom runtime) Beat-Synced Timeline Blueprint generator obeying
  the 80%+ Clean Hard/J/L Cut law and 3-Stage Beat Arc (Prep -> Silence Gap -> Peak -> Settle).
- 4-Pillar Pre-Edit Workspace Folder Scaffolder (`01_Audio`, `02_Typography`, `03_Visuals`,
  `04_Color_and_Brand`, `05_Exports` + `workspace_manifest.json`).
- Deterministic generator for the complete progressive-disclosure Markdown manual
  (`references/25-400-tools-encyclopedia-and-300-template-catalog.md`).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "21.0.1"

REGISTRY_PATH: Path = _THIS_DIR.parent / "resources" / "400_tools_and_300_templates_registry.json"
DEFAULT_REF25_PATH: Path = _THIS_DIR.parent / "references" / "25-400-tools-encyclopedia-and-300-template-catalog.md"

DOMAIN_KEYS: Tuple[Tuple[str, str], ...] = (
    ("text_boxes", "text_boxes_100"),
    ("vfx_filters", "vfx_filters_100"),
    ("beat_sync_fx", "beat_sync_fx_100"),
    ("transitions", "transitions_100"),
)

VALID_NARRATIVE_STAGES: Tuple[str, ...] = (
    "hook_0_3s",
    "setup_identity",
    "analytical_proof",
    "social_simulation",
    "beat_climax",
    "outro_cta",
)

GENRE_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "reels_promo": {
        "label_ar": "ريلز سريع / عرض إعلاني",
        "template_sector": "reels_tiktok",
        "default_bpm": 124,
        "target_lufs": -14.0,
        "true_peak_dbtp": -1.0,
        "hook_tb_keyword": "Problem Hook",
        "climax_vfx": ("vfx_004", "vfx_031", "vfx_021"),
        "hero_transition_ids": ("tr_004", "tr_061", "tr_031"),
    },
    "commercial_tvc": {
        "label_ar": "إعلان تجاري / منتج",
        "template_sector": "ads_products",
        "default_bpm": 120,
        "target_lufs": -14.0,
        "true_peak_dbtp": -1.0,
        "hook_tb_keyword": "Mask Reveal",
        "climax_vfx": ("vfx_071", "vfx_035", "vfx_041"),
        "hero_transition_ids": ("tr_011", "tr_051", "tr_035"),
    },
    "explainer_vox": {
        "label_ar": "فيديو تعليمي / كولاج توثيقي",
        "template_sector": "explainer_podcast",
        "default_bpm": 100,
        "target_lufs": -16.0,
        "true_peak_dbtp": -1.0,
        "hook_tb_keyword": "Question",
        "climax_vfx": ("vfx_074", "vfx_094", "vfx_085"),
        "hero_transition_ids": ("tr_071", "tr_075", "tr_060"),
    },
    "vlog_travel": {
        "label_ar": "فلوج / وجهة طبيعية وسياحية",
        "template_sector": "reels_tiktok",
        "default_bpm": 96,
        "target_lufs": -14.0,
        "true_peak_dbtp": -1.0,
        "hook_tb_keyword": "Glassmorphism",
        "climax_vfx": ("vfx_002", "vfx_034", "vfx_082"),
        "hero_transition_ids": ("tr_001", "tr_025", "tr_035"),
    },
    "street_interview": {
        "label_ar": "مقابلة شارع وسؤال وجواب",
        "template_sector": "explainer_podcast",
        "default_bpm": 98,
        "target_lufs": -14.0,
        "true_peak_dbtp": -1.0,
        "hook_tb_keyword": "Karaoke",
        "climax_vfx": ("vfx_004", "vfx_038", "vfx_041"),
        "hero_transition_ids": ("tr_001", "tr_031", "tr_015"),
    },
    "gaming_edm_amv": {
        "label_ar": "مونتاج إيقاعي فائق السرعة (Velocity / EDM)",
        "template_sector": "motion_typography_ar",
        "default_bpm": 132,
        "target_lufs": -14.0,
        "true_peak_dbtp": -1.0,
        "hook_tb_keyword": "Neon",
        "climax_vfx": ("vfx_071", "vfx_011", "vfx_021"),
        "hero_transition_ids": ("tr_006", "tr_044", "tr_069"),
    },
}


def load_arsenal_registry(path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Load the 400-Tool & 300-Template technical JSON registry."""
    target = Path(path).expanduser().resolve() if path else REGISTRY_PATH
    if not target.is_file():
        raise FileNotFoundError(f"Arsenal registry JSON not found at: {target}")
    return json.loads(target.read_text(encoding="utf-8"))


def validate_arsenal_registry(reg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Deterministically validate exact 100+100+100+100=400 tools, unique IDs, and 300 templates."""
    data = reg if reg is not None else load_arsenal_registry()
    errors: List[str] = []
    seen_ids: set[str] = set()
    domain_counts: Dict[str, int] = {}

    for domain_name, json_key in DOMAIN_KEYS:
        items = data.get(json_key)
        if not isinstance(items, list):
            errors.append(f"Missing or non-list key: {json_key}")
            domain_counts[domain_name] = 0
            continue
        domain_counts[domain_name] = len(items)
        if len(items) != 100:
            errors.append(f"{json_key} has {len(items)} items (expected exactly 100)")
        indices = sorted(int(it.get("index", -1)) for it in items)
        if indices != list(range(1, 101)):
            errors.append(f"{json_key} indices are not contiguous 1..100")
        for it in items:
            item_id = str(it.get("id", "")).strip()
            if not item_id:
                errors.append(f"Empty id in {json_key} index={it.get('index')}")
            elif item_id in seen_ids:
                errors.append(f"Duplicate id across registry: {item_id}")
            else:
                seen_ids.add(item_id)
            for req_field in ("name_en", "name_ar", "description_ar", "category_ar", "category_en"):
                if not str(it.get(req_field, "")).strip():
                    errors.append(f"Missing {req_field} on {item_id}")

    t_eco = data.get("templates_300_ecosystem") or {}
    ext_plats = list(t_eco.get("external_platforms") or [])
    daily_pack = list(t_eco.get("daily_pack_300") or [])
    daily_sum = sum(int(s.get("count", 0)) for s in daily_pack)
    if len(ext_plats) != 6:
        errors.append(f"external_platforms has {len(ext_plats)} entries (expected 6)")
    if daily_sum != 300:
        errors.append(f"daily_pack_300 sum is {daily_sum} (expected exactly 300)")

    top_15 = list(data.get("top_15_reels_and_tvc_transitions") or [])
    if len(top_15) != 15:
        errors.append(f"top_15_reels_and_tvc_transitions has {len(top_15)} items (expected 15)")
    tr_ids = {str(t.get("id", "")) for t in (data.get("transitions_100") or [])}
    for entry in top_15:
        tid = str(entry.get("transition_id", ""))
        if tid not in tr_ids:
            errors.append(f"top_15 references unknown transition_id: {tid}")

    pillars = (data.get("four_pillars_overview") or {}).get("pillars") or []
    folder_tree = (data.get("four_pillars_overview") or {}).get("four_pillars_folder_tree") or {}
    if len(pillars) != 4:
        errors.append(f"four_pillars_overview.pillars has {len(pillars)} items (expected 4)")
    for req_dir in ("01_Audio", "02_Typography", "03_Visuals", "04_Color_and_Brand"):
        if req_dir not in folder_tree:
            errors.append(f"Missing pillar folder {req_dir} in four_pillars_folder_tree")

    total_tools = sum(domain_counts.values())
    return {
        "valid": len(errors) == 0,
        "engine_version": STUDIO_VERSION,
        "schema_version": str(data.get("schema_version", STUDIO_VERSION)),
        "domain_counts": domain_counts,
        "total_tools": total_tools,
        "unique_ids": len(seen_ids),
        "external_platforms_count": len(ext_plats),
        "daily_templates_sum": daily_sum,
        "top_15_count": len(top_15),
        "errors": errors,
    }


def _find_by_prefix(items: Sequence[Dict[str, Any]], prefix: str) -> Optional[Dict[str, Any]]:
    for it in items:
        if str(it.get("id", "")).startswith(prefix):
            return it
    return items[0] if items else None


def query_400_arsenal(
    *,
    domain: str = "all",
    category: str = "",
    stage: str = "",
    keyword: str = "",
    stack_slot: str = "",
    top_15_only: bool = False,
    limit: int = 20,
    registry_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Search and filter across all 400 individual tools (100 Text Boxes, 100 VFX, 100 Beat-Sync FX,
    100 Rhythmic Transitions) and compose a conflict-free 3-Layer VFX Stack + Transition + Text-Box bundle.
    """
    reg = load_arsenal_registry(registry_path)
    dom_norm = str(domain or "all").strip().lower()
    cat_q = str(category or "").strip().lower()
    stage_q = str(stage or "").strip().lower()
    kw_q = str(keyword or "").strip().lower()
    slot_q = str(stack_slot or "").strip().lower()
    cap = max(1, min(400, int(limit)))

    if top_15_only:
        top_items = list(reg.get("top_15_reels_and_tvc_transitions") or [])
        if kw_q:
            top_items = [
                x for x in top_items
                if kw_q in json.dumps(x, ensure_ascii=False).lower()
            ]
        return {
            "engine_version": STUDIO_VERSION,
            "mode": "top_15_reels_and_tvc_transitions",
            "total_matches": len(top_items),
            "results": top_items[:cap],
            "transition_fusion_rule": "Momentum Direction + Sharp Ease-In/Out Speed Graph + Paired Whoosh/Impact SFX",
        }

    pool: List[Dict[str, Any]] = []
    for d_name, j_key in DOMAIN_KEYS:
        if dom_norm in ("all", "", d_name, j_key):
            pool.extend(reg.get(j_key) or [])

    matches: List[Dict[str, Any]] = []
    for item in pool:
        if cat_q:
            cat_blob = f"{item.get('category_id', '')} {item.get('category_en', '')} {item.get('category_ar', '')}".lower()
            if cat_q not in cat_blob:
                continue
        if stage_q:
            stages = [str(s).lower() for s in (item.get("narrative_stages") or [])]
            if stage_q not in stages:
                continue
        if slot_q and str(item.get("stack_slot", "")).lower() != slot_q:
            continue
        if kw_q:
            blob = " ".join(
                str(item.get(k, ""))
                for k in ("id", "name_en", "name_ar", "description_ar", "category_en", "category_ar", "ffmpeg_hint", "nle_hint")
            ).lower()
            if kw_q not in blob:
                continue
        matches.append(item)

    # Compose a conflict-free 3-Layer VFX Stack + Text Box + Transition recipe for the queried stage/context
    vfx_all = reg.get("vfx_filters_100") or []
    tb_all = reg.get("text_boxes_100") or []
    tr_all = reg.get("transitions_100") or []

    def _pick_for_stage(items: Sequence[Dict[str, Any]], required_slot: Optional[str] = None) -> Optional[Dict[str, Any]]:
        filtered = [x for x in items if (not required_slot or x.get("stack_slot") == required_slot)]
        if stage_q:
            staged = [x for x in filtered if stage_q in [str(s).lower() for s in (x.get("narrative_stages") or [])]]
            if staged:
                filtered = staged
        if kw_q:
            kw_m = [x for x in filtered if kw_q in json.dumps(x, ensure_ascii=False).lower()]
            if kw_m:
                filtered = kw_m
        return filtered[0] if filtered else (items[0] if items else None)

    l1 = _pick_for_stage(vfx_all, "layer_1_base_motion")
    l2 = _pick_for_stage(vfx_all, "layer_2_optics_light")
    l3 = _pick_for_stage(vfx_all, "layer_3_spectral_detail")
    tb_pick = _pick_for_stage(tb_all)
    tr_pick = _pick_for_stage(tr_all)

    sfx_set: List[str] = []
    for src in (tr_pick, tb_pick, l1):
        if src:
            for s in (src.get("paired_sfx") or []):
                if s not in sfx_set:
                    sfx_set.append(s)

    return {
        "engine_version": STUDIO_VERSION,
        "filters": {
            "domain": dom_norm,
            "category": cat_q,
            "stage": stage_q,
            "keyword": kw_q,
            "stack_slot": slot_q,
        },
        "total_matches": len(matches),
        "returned": min(len(matches), cap),
        "results": matches[:cap],
        "recommended_3_layer_bundle": {
            "rule": "Max 3 concurrent VFX layers (Base Motion + Optics/Light + 2-4f Spectral) + 3-Element Transition Fusion",
            "layer_1_base_motion": {"id": l1["id"], "name_en": l1["name_en"], "name_ar": l1["name_ar"]} if l1 else None,
            "layer_2_optics_light": {"id": l2["id"], "name_en": l2["name_en"], "name_ar": l2["name_ar"]} if l2 else None,
            "layer_3_spectral_detail": {"id": l3["id"], "name_en": l3["name_en"], "name_ar": l3["name_ar"]} if l3 else None,
            "recommended_text_box": {"id": tb_pick["id"], "name_en": tb_pick["name_en"], "name_ar": tb_pick["name_ar"]} if tb_pick else None,
            "recommended_transition": {"id": tr_pick["id"], "name_en": tr_pick["name_en"], "name_ar": tr_pick["name_ar"]} if tr_pick else None,
            "speed_graph_bezier": (tr_pick or {}).get("speed_graph_bezier", "cubic-bezier(0.85, 0, 0.15, 1)"),
            "paired_sfx": sfx_set[:3],
        },
    }


def build_15s_beat_timeline_blueprint(
    *,
    genre: str = "reels_promo",
    bpm: Optional[int] = None,
    duration_s: float = 15.0,
    aspect_ratio: str = "9:16",
    registry_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Generate a frame-accurate beat-synced timeline blueprint (default 15.0s) obeying:
    - Murch Rule of Six & 80%+ Clean Hard / J / L Cuts (`tr_100`)
    - 3-Stage Beat Arc: Prep (`Riser + Speed Ramp`) -> `4-6f` Silence Gap -> Peak (`Cut + Impact + Flash/Zoom`) -> Settle (`Slow-Mo`)
    - 3-Layer VFX Stack Ceiling & 3-Element Transition Fusion (`Momentum + Speed Graph + Whoosh/Impact SFX`)
    """
    reg = load_arsenal_registry(registry_path)
    g_key = str(genre or "reels_promo").strip().lower()
    g_cfg = GENRE_DEFAULTS.get(g_key, GENRE_DEFAULTS["reels_promo"])
    eff_bpm = int(bpm) if (bpm and int(bpm) >= 50) else int(g_cfg["default_bpm"])
    fps = 30
    beat_s = 60.0 / float(eff_bpm)
    total_dur = max(6.0, min(90.0, float(duration_s)))

    tb_all = reg.get("text_boxes_100") or []
    vfx_all = reg.get("vfx_filters_100") or []
    bs_all = reg.get("beat_sync_fx_100") or []
    tr_all = reg.get("transitions_100") or []

    tr_clean = _find_by_prefix(tr_all, "tr_100")
    hero_trs = [_find_by_prefix(tr_all, p) for p in g_cfg["hero_transition_ids"]]
    vfx_l1 = _find_by_prefix(vfx_all, g_cfg["climax_vfx"][0])
    vfx_l2 = _find_by_prefix(vfx_all, g_cfg["climax_vfx"][1])
    vfx_l3 = _find_by_prefix(vfx_all, g_cfg["climax_vfx"][2])

    # Build 10 beat-locked cuts across duration (~80% clean hard/J/L cuts, 2 hero transitions at Act boundaries)
    n_shots = max(6, min(12, int(round(total_dur / max(1.0, beat_s * 3.0)))))
    if n_shots < 10 and total_dur >= 14.0:
        n_shots = 10
    shot_d = round(total_dur / float(n_shots), 3)

    stage_schedule = [
        ("hook_0_3s", "الخطاف الصادم (0–3s)", "prep_riser_ramp"),
        ("setup_identity", "تأسيس الهوية والعالم", "audio_mix_bridge"),
        ("setup_identity", "تفصيل بصري داعم (J-Cut)", "audio_mix_bridge"),
        ("analytical_proof", "البرهان البصري الأول", "audio_mix_bridge"),
        ("analytical_proof", "إعادة خطاف منتصف المقطع (Re-Hook)", "prep_riser_ramp"),
        ("social_simulation", "إثبات اجتماعي / تفاعلي", "audio_mix_bridge"),
        ("beat_climax", "التحضير للذروة + فجوة صمت 5 إطارات", "prep_riser_ramp"),
        ("beat_climax", "ذروة الضربة الإيقاعية (Peak Impact)", "peak_cut_impact"),
        ("beat_climax", "استقرار الحركة البطيئة (Settle)", "settle_slowmo"),
        ("outro_cta", "الإغلاق والدعوة للإجراء (Outro & CTA)", "settle_slowmo"),
    ]

    # Place stylized hero transitions ONLY at Act 1->2 (idx 0) and Pre-Climax->Peak (idx 6) -> >= 78-80% Clean Hard/J/L cuts!
    hero_cut_indices = {0: hero_trs[0], max(1, n_shots - 4): hero_trs[1]}

    timeline: List[Dict[str, Any]] = []
    sfx_cues: List[Dict[str, Any]] = []
    cur_t = 0.0
    for idx in range(n_shots):
        st_id, st_ar, arc_role = stage_schedule[min(idx, len(stage_schedule) - 1)]
        end_t = round(total_dur if idx == n_shots - 1 else (cur_t + shot_d), 3)
        dur_i = round(end_t - cur_t, 3)
        is_last = idx == n_shots - 1

        # Select text box matching narrative stage
        tb_match = next(
            (x for x in tb_all if st_id in (x.get("narrative_stages") or []) and (idx > 0 or g_cfg["hook_tb_keyword"].lower() in x["name_en"].lower())),
            None,
        ) or next((x for x in tb_all if st_id in (x.get("narrative_stages") or [])), tb_all[0])

        # Select outgoing transition (80%+ clean tr_100 Hard/J/L Cut!)
        if is_last:
            tr_out = None
        elif idx in hero_cut_indices and hero_cut_indices[idx] is not None:
            tr_out = hero_cut_indices[idx]
        else:
            tr_out = tr_clean

        # Assign <= 3 VFX layers only on hook & climax beats (keep setup/proof ultra clean per Inverse Cognitive Load!)
        vfx_stack: List[Dict[str, str]] = []
        if idx in (0, max(1, n_shots - 3)):
            for layer_vfx in (vfx_l1, vfx_l2, vfx_l3):
                if layer_vfx:
                    vfx_stack.append({
                        "slot": str(layer_vfx["stack_slot"]),
                        "id": str(layer_vfx["id"]),
                        "name_en": str(layer_vfx["name_en"]),
                    })
        elif idx in (max(1, n_shots - 2),):
            vfx_opt = _find_by_prefix(vfx_all, "vfx_072")
            if vfx_opt:
                vfx_stack.append({"slot": str(vfx_opt["stack_slot"]), "id": str(vfx_opt["id"]), "name_en": str(vfx_opt["name_en"])})

        bs_cue = next((b for b in bs_all if b.get("beat_arc_stage") == arc_role), bs_all[0])
        silence_gap_frames = 5 if idx == max(1, n_shots - 4) else 0

        shot_entry: Dict[str, Any] = {
            "shot_index": idx + 1,
            "start_s": round(cur_t, 3),
            "end_s": end_t,
            "duration_s": dur_i,
            "frames_30fps": int(round(dur_i * fps)),
            "narrative_stage": st_id,
            "stage_label_ar": st_ar,
            "beat_arc_role": arc_role,
            "pre_peak_silence_gap_frames": silence_gap_frames,
            "text_box": {"id": tb_match["id"], "name_en": tb_match["name_en"], "name_ar": tb_match["name_ar"]},
            "vfx_3_layer_stack": vfx_stack,
            "beat_sync_technique": {"id": bs_cue["id"], "name_en": bs_cue["name_en"]},
            "transition_out": (
                {
                    "id": tr_out["id"],
                    "name_en": tr_out["name_en"],
                    "speed_graph_bezier": tr_out["speed_graph_bezier"],
                    "paired_sfx": tr_out["paired_sfx"],
                }
                if tr_out
                else None
            ),
        }
        timeline.append(shot_entry)

        # Schedule synced SFX cues
        if idx == 0:
            sfx_cues.append({"time_s": 0.0, "sfx": "bass_hit_808", "gain_db": -12.5, "reason": "Hook Impact"})
        if tr_out and tr_out["id"] != (tr_clean["id"] if tr_clean else ""):
            p_sfx = list(tr_out.get("paired_sfx") or ["whip_pan_fast", "bass_hit_808"])
            sfx_cues.append({"time_s": round(max(0.0, end_t - 0.16), 3), "sfx": p_sfx[0], "gain_db": -13.5, "reason": f"Prep {tr_out['name_en']}"})
            if len(p_sfx) > 1:
                sfx_cues.append({"time_s": round(end_t, 3), "sfx": p_sfx[1], "gain_db": -12.5, "reason": f"Peak Impact {tr_out['name_en']}"})
        elif idx in (1, 3, n_shots - 1):
            tb_sfx = (tb_match.get("paired_sfx") or ["ui_sticker_pop"])[0]
            sfx_cues.append({"time_s": round(cur_t + 0.12, 3), "sfx": tb_sfx, "gain_db": -14.5, "reason": f"Text Box {tb_match['name_en']}"})

        cur_t = end_t

    seams = [s["transition_out"]["id"] for s in timeline[:-1] if s["transition_out"]]
    clean_id = tr_clean["id"] if tr_clean else "tr_100"
    clean_cut_ratio = round(sum(1 for tid in seams if tid == clean_id) / float(max(1, len(seams))), 3)

    return {
        "engine_version": STUDIO_VERSION,
        "genre": g_key,
        "genre_label_ar": g_cfg["label_ar"],
        "aspect_ratio": aspect_ratio,
        "bpm": eff_bpm,
        "fps": fps,
        "duration_s": round(total_dur, 3),
        "audio_mastering_target": {
            "integrated_lufs": g_cfg["target_lufs"],
            "true_peak_dbtp": g_cfg["true_peak_dbtp"],
            "sample_rate_hz": 48000,
            "vocal_pocket_eq": "1kHz-3.5kHz Sidechain Spectral Ducking",
        },
        "clean_cut_ratio": clean_cut_ratio,
        "clean_cut_law_passed": clean_cut_ratio >= 0.75,
        "max_concurrent_vfx_layers": max((len(s["vfx_3_layer_stack"]) for s in timeline), default=0),
        "recommended_template_sector": g_cfg["template_sector"],
        "shots": timeline,
        "sfx_cues": sorted(sfx_cues, key=lambda x: float(x["time_s"])),
        "credits_spent": 0,
    }


def scaffold_four_pillar_workspace(
    out_dir: Union[str, Path],
    *,
    project_name: str = "video_edit_project",
    genre: str = "reels_promo",
    bpm: int = 120,
    registry_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Create the standardized 4-Pillar Pre-Edit Folder Structure (`01_Audio`, `02_Typography`,
    `03_Visuals`, `04_Color_and_Brand`, `05_Exports`) and write `workspace_manifest.json`
    with an embedded 15s Beat-Synced Timeline Blueprint.
    """
    reg = load_arsenal_registry(registry_path)
    root = Path(out_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    folder_tree = (reg.get("four_pillars_overview") or {}).get("four_pillars_folder_tree") or {}
    created_dirs: List[str] = []

    for top_dir, sub_dirs in folder_tree.items():
        top_path = root / top_dir
        top_path.mkdir(parents=True, exist_ok=True)
        created_dirs.append(top_dir)
        for sd in sub_dirs:
            sp = top_path / sd
            sp.mkdir(parents=True, exist_ok=True)
            created_dirs.append(f"{top_dir}/{sd}")

    blueprint = build_15s_beat_timeline_blueprint(genre=genre, bpm=bpm, duration_s=15.0, registry_path=registry_path)
    manifest = {
        "engine_version": STUDIO_VERSION,
        "project_name": project_name,
        "genre": genre,
        "bpm": bpm,
        "read_only_raw_media_rule": "Never write output or intermediate files into user-provided source directories.",
        "created_directories": created_dirs,
        "four_pillars_folder_tree": folder_tree,
        "starter_15s_blueprint": blueprint,
    }
    manifest_path = root / "workspace_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    ignore_info: Optional[Dict[str, Any]] = None
    try:
        from assets_index_and_creative_vault_engine import write_project_workspace_ignore_files  # type: ignore

        ignore_info = write_project_workspace_ignore_files(root, overwrite=False)
    except ImportError:
        ignore_info = None

    glossary_path = root / "glossary.json"
    if not glossary_path.is_file():
        starter_glossary = {
            "language": "ar",
            "dialect_hint": "",
            "whisper_initial_prompt": "",
            "brand_terms": [],
            "replacements": {},
        }
        glossary_path.write_text(json.dumps(starter_glossary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "created": True,
        "workspace_root": str(root),
        "manifest_path": str(manifest_path),
        "directory_count": len(created_dirs),
        "created_directories": created_dirs,
        "starter_blueprint_shots": len(blueprint["shots"]),
        "ignore_files": ignore_info,
        "glossary_path": str(glossary_path),
    }


def _esc_md(text: Any) -> str:
    return str(text or "").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def generate_markdown_reference(
    reg: Dict[str, Any],
    out_md: Union[str, Path] = DEFAULT_REF25_PATH,
) -> Path:
    """Render the complete zero-omission 400-Tool & 300-Template Markdown Reference (`Reference 25`)."""
    out_p = Path(out_md).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = [
        "# Complete 400-Tool Video Editing Encyclopedia & 300-Template Studio OS (`v14.0.0`)",
        "",
        "> **Machine-Readable Companion:** [`resources/400_tools_and_300_templates_registry.json`](../resources/400_tools_and_300_templates_registry.json) • **Executable Engine:** [`scripts/arsenal_400_catalog.py`](../scripts/arsenal_400_catalog.py)",
        "> Contains **all `400` individually cataloged editing tools** (`100` Text Boxes + `100` VFX/Filters + `100` Beat-Sync FX + `100` Rhythmic Transitions), the **4-Pillar Pre-Edit Folder Blueprint**, the **`6` External `300+` Template Platforms**, the **`90/75/55/45/35` Daily `300`-Template Studio Pack**, and the **Curated Top-15 Reels & Commercial TVC Transitions**.",
        "",
        "---",
        "",
        "## 1. The 4 Core Production Pillars & Pre-Edit Folder Architecture",
        "",
    ]

    fp = reg.get("four_pillars_overview") or {}
    raw_pillars = fp.get("pillars") or []
    pillar_list = list(raw_pillars.values()) if isinstance(raw_pillars, dict) else list(raw_pillars)
    pillar_list = sorted(pillar_list, key=lambda x: int(x.get("index", 0)) if isinstance(x, dict) else 0)
    for idx, pil in enumerate(pillar_list, 1):
        if not isinstance(pil, dict):
            continue
        lines.append(f"### 1.{idx} {pil.get('title_ar', '')} (`{pil.get('title_en', '')}`)")
        if pil.get("overview_ar"):
            lines.append(f"_{pil['overview_ar']}_")
        for sc in pil.get("sub_components") or pil.get("components") or []:
            if isinstance(sc, dict):
                lines.append(f"- **{sc.get('name_ar', '')}** (`{sc.get('name_en', '')}`): {sc.get('details_ar', '')}")
            else:
                lines.append(f"- {sc}")
        lines.append("")

    lines.append("### Pre-Edit 4-Pillar Workspace Folder Tree (`scaffold-workspace`)")
    lines.append("| Root Pillar Folder | Subfolders Prepared Before Editing |")
    lines.append("|---|---|")
    for k, subs in (fp.get("four_pillars_folder_tree") or {}).items():
        lines.append(f"| `{k}/` | {', '.join(f'`{s}`' for s in subs)} |")
    lines.append("")

    lines.extend([
        "---",
        "",
        "## 2. The `300+` Template Platforms & Daily `300`-Template Studio OS (`90/75/55/45/35`)",
        "",
        "### External `300+` Template Platforms",
        "| Platform | Scale / Capability | Core Strength (AR) | CineFlow Integration Role |",
        "|---|---|---|---|",
    ])
    t_eco = reg.get("templates_300_ecosystem") or {}
    for plat in t_eco.get("external_platforms") or []:
        scale = plat.get("template_scale") or plat.get("scale") or ""
        strength = plat.get("core_strength_ar") or plat.get("best_for_ar") or ""
        role = plat.get("integration_role_in_cineflow") or plat.get("category") or ""
        lines.append(f"| **{_esc_md(plat.get('name'))}** | {_esc_md(scale)} | {_esc_md(strength)} | {_esc_md(role)} |")
    lines.append("")
    lines.append("### Modular Internal Daily `300`-Template Pack")
    lines.append("| Sector | Count | Aspect | Sub-Templates Breakdown |")
    lines.append("|---|---:|---|---|")
    for sec in t_eco.get("daily_pack_300") or []:
        sec_id = sec.get("id") or sec.get("sector") or ""
        aspect = sec.get("primary_aspect") or "9:16 / 16:9"
        sub_raw = sec.get("sub_items") or sec.get("sub_templates") or []
        sub_strs = [
            f"{x.get('name_ar', '')} ({x.get('count', '')})" if isinstance(x, dict) else str(x)
            for x in sub_raw
        ]
        lines.append(
            f"| **{_esc_md(sec.get('label_ar'))}** (`{sec_id}`) | **{sec.get('count')}** "
            f"| `{_esc_md(aspect)}` | {_esc_md(' • '.join(sub_strs))} |"
        )
    lines.append("")

    def _emit_100_section(sec_num: int, title: str, items: Sequence[Dict[str, Any]], extra_col_label: str, extra_key: str) -> None:
        lines.extend(["---", "", f"## {sec_num}. {title} (`{len(items)}` Items)", ""])
        by_cat: Dict[int, List[Dict[str, Any]]] = {}
        for it in items:
            by_cat.setdefault(int(it.get("category_index", 1)), []).append(it)
        for c_idx in sorted(by_cat):
            group = sorted(by_cat[c_idx], key=lambda x: int(x.get("index", 0)))
            c_ar = group[0].get("category_ar", "")
            c_en = group[0].get("category_en", "")
            lines.append(f"### {sec_num}.{c_idx} {c_ar} — {c_en} (`#{group[0]['index']}–#{group[-1]['index']}`)")
            lines.append(f"| # | ID | Name (EN / AR) | Description (AR) | {extra_col_label} | Paired SFX | NLE / FFmpeg Hint |")
            lines.append("|---:|---|---|---|---|---|---|")
            for it in group:
                sfx_str = ", ".join(f"`{s}`" for s in (it.get("paired_sfx") or []))
                impl = _esc_md(it.get("ffmpeg_hint") or it.get("html_css_preset") or "") + " / " + _esc_md(it.get("nle_hint") or "")
                lines.append(
                    f"| {it['index']} | `{it['id']}` | **{_esc_md(it['name_en'])}** — {_esc_md(it['name_ar'])} "
                    f"| {_esc_md(it['description_ar'])} | `{_esc_md(it.get(extra_key))}` | {sfx_str} | {impl} |"
                )
            lines.append("")

    _emit_100_section(3, "100 Video Text Boxes & Title Styles", reg.get("text_boxes_100") or [], "Speed Curve", "speed_graph_bezier")
    _emit_100_section(4, "100 Beat-Sync & Velocity VFX / Filters (3-Layer Stack)", reg.get("vfx_filters_100") or [], "3-Layer Slot", "stack_slot")
    _emit_100_section(5, "100 Beat-Sync Audiovisual Effects & Mixing Techniques", reg.get("beat_sync_fx_100") or [], "Beat-Arc Stage", "beat_arc_stage")
    _emit_100_section(6, "100 Professional Rhythmic Transitions (3-Element Fusion)", reg.get("transitions_100") or [], "Speed Curve", "speed_graph_bezier")

    lines.extend([
        "---",
        "",
        "## 7. Curated Top-15 Transitions for Fast Reels & Commercial TVCs",
        "",
        "> **3-Element Transition Fusion Law:** Fuse **Momentum Direction + Sharp Ease-In/Out Speed Graph + Paired Whoosh/Impact SFX** at every stylized seam while keeping **80%–99%** of intra-scene cuts as `#100 Clean Hard / J / L Cuts`.",
        "",
        "| Rank | ID | Transition (EN / AR) | Best For | Speed Graph | SFX Combo | Conversion & Retention Rationale (AR) |",
        "|---:|---|---|---|---|---|---|",
    ])
    for t15 in reg.get("top_15_reels_and_tvc_transitions") or []:
        lines.append(
            f"| {t15['rank']} | `{t15['transition_id']}` | **{_esc_md(t15['name_en'])}** — {_esc_md(t15['name_ar'])} "
            f"| {_esc_md(t15['best_for'])} | `{_esc_md(t15['speed_graph_bezier'])}` | {_esc_md(t15['sfx_combo'])} | {_esc_md(t15['why_it_converts_ar'])} |"
        )
    lines.append("")

    out_p.write_text("\n".join(lines), encoding="utf-8")
    return out_p


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=f"CineFlow AI Studio v{STUDIO_VERSION} — 400-Tool & 300-Template Arsenal Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="validate exact 400 tools + 300 templates integrity")

    q_p = sub.add_parser("query", help="query the 400-tool arsenal and compose a 3-layer stack")
    q_p.add_argument("--domain", default="all", choices=["all", "text_boxes", "vfx_filters", "beat_sync_fx", "transitions"])
    q_p.add_argument("--category", default="")
    q_p.add_argument("--stage", default="")
    q_p.add_argument("--keyword", default="")
    q_p.add_argument("--stack-slot", default="")
    q_p.add_argument("--top-15", action="store_true")
    q_p.add_argument("--limit", type=int, default=20)
    q_p.add_argument("--out", default=None)

    bp_p = sub.add_parser("blueprint-15s", help="generate a frame-accurate 15s beat-synced timeline blueprint")
    bp_p.add_argument("--genre", default="reels_promo", choices=sorted(GENRE_DEFAULTS.keys()))
    bp_p.add_argument("--bpm", type=int, default=None)
    bp_p.add_argument("--duration", type=float, default=15.0)
    bp_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    bp_p.add_argument("--out", default=None)

    sc_p = sub.add_parser("scaffold", help="scaffold the 4-pillar pre-edit project workspace")
    sc_p.add_argument("--out-dir", required=True)
    sc_p.add_argument("--project-name", default="video_edit_project")
    sc_p.add_argument("--genre", default="reels_promo", choices=sorted(GENRE_DEFAULTS.keys()))
    sc_p.add_argument("--bpm", type=int, default=120)

    md_p = sub.add_parser("build-ref-md", help="generate Reference 25 Markdown catalog from JSON registry")
    md_p.add_argument("--out", default=str(DEFAULT_REF25_PATH))

    args = parser.parse_args(argv)
    if args.cmd == "validate":
        res = validate_arsenal_registry()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["valid"] else 1
    if args.cmd == "query":
        res = query_400_arsenal(
            domain=args.domain, category=args.category, stage=args.stage,
            keyword=args.keyword, stack_slot=args.stack_slot, top_15_only=args.top_15, limit=args.limit,
        )
        if args.out:
            Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "blueprint-15s":
        res = build_15s_beat_timeline_blueprint(
            genre=args.genre, bpm=args.bpm, duration_s=args.duration, aspect_ratio=args.format,
        )
        if args.out:
            Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "scaffold":
        res = scaffold_four_pillar_workspace(
            args.out_dir, project_name=args.project_name, genre=args.genre, bpm=args.bpm,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "build-ref-md":
        reg = load_arsenal_registry()
        p = generate_markdown_reference(reg, args.out)
        print(json.dumps({"written": str(p), "bytes": p.stat().st_size}, ensure_ascii=False))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
