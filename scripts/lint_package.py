#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow governance linter — CLI for the B Studio / Google Flow rule checkers.

Exposes the functions of `governance_and_omni.py` that had no command-line entry point,
so the deterministic pipeline in SKILL.md can actually enforce them.

Sub-commands:
    check      Lint a package JSON: Flow prompt continuity, SFX governor, window/face guard.
    sanitize   Apply the Google Flow / Gemini Omni 1.2 Flash prompt sanitizer to a prompt string.
    storyboard Build the contract-compliant storyboard contact-sheet prompt from a spec JSON.

Examples:
    python scripts/lint_package.py check studio/project/06_package.json
    python scripts/lint_package.py check pkg.json --surface flow --model omni-flash --handles @Kwame
    python scripts/lint_package.py check pkg.json --windows windows.json --word-timestamps words.json
    python scripts/lint_package.py sanitize "35mm f/1.4 portrait, no text"
    python scripts/lint_package.py storyboard spec.json

Exit code: 0 = clean, 1 = rule violations (or warnings with --strict), 2 = unreadable input.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arabic_helpers import (  # noqa: E402
    audit_cultural_and_dialect_authenticity,
    compile_multi_platform_tool_payload,
)
from ecosystem_audio_hub import (  # noqa: E402
    audit_skill_ecosystem_collisions,
    build_aistudio_workflow,
    build_flowmusic_prompt,
    build_google_flow_generation_plan,
    route_to_installed_plugin,
)
from governance_and_omni import (  # noqa: E402
    audit_sfx_governor,
    generate_contract_storyboard_prompt,
    lint_flow_continuity_and_platform_profile,
    sanitize_flow_video_prompt,
    validate_window_schedule_and_face_guard,
)
from nle_project_exporters import export_all_nle_bundles  # noqa: E402
from on_demand_tool_synthesizer import synthesize_missing_tool, validate_hyperframes_vector_seams  # noqa: E402
from post_production_engine import (  # noqa: E402
    run_bstudio_preflight_and_post_audit,
    validate_cover_thumbnail_and_delivery_size,
)
from standalone_craft_engines import (  # noqa: E402
    audit_forensic_dialect_and_visual_verdict,
    audit_generative_shot_feasibility,
    audit_mobile_caption_styling,
    audit_video_cut_seams_and_tail_snaps,
    build_multi_angle_and_storyboard_plan,
    build_speech_ducking_envelope,
    compile_flow_director_blueprint,
    compile_tvc_and_motionlock_hybrid_pack,
    generate_viral_hooks_and_outliers_plan,
    lint_flow_credit_waste_7_causes,
    plan_depth_composited_reel_or_mv,
    plan_energy_matched_beat_edl,
    plan_natural_pause_motion_takes,
    run_specialist_craft_council,
    select_arabic_font_pairing,
)
from sync_ecosystem_skills import sync_ecosystem  # noqa: E402
from typography_engine import (  # noqa: E402
    lint_arabic_typography_code,
    route_4layer_cognitive_director,
    scan_privacy_leaks,
)
from validate_package import convert_scene_breakdown_to_package  # noqa: E402

# Package block modes (Google Flow UI names) -> machine mode names in FLOW_SURFACE_MODE_DURATIONS.
BLOCK_MODE_TO_FLOW_MODE: Dict[str, str] = {
    "ingredients": "references-to-video",
    "frames": "first-last-frame",
    "extend": "extend",
    "text": "text-to-video",
}

# Neutral combination that is valid in the platform matrix: used when --model is not given so that
# only the text rules (backward refs, token leaks, em dash, handles) run, without a platform verdict.
NEUTRAL_PROFILE: Tuple[str, str, str, int] = ("flow", "omni-flash", "text-to-video", 8)

_MMSS_RE = re.compile(r"^(\d{1,3}):(\d{2})(?:\.(\d+))?$")


def _load_json(path: str) -> Any:
    """Load a JSON file or raise SystemExit(2) with a readable message."""
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read JSON '{path}': {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


def _parse_time_s(raw: Any) -> Optional[float]:
    """Parse seconds from a number or an 'MM:SS' string; return None when unusable."""
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return float(raw)
    if isinstance(raw, str):
        match = _MMSS_RE.match(raw.strip())
        if match:
            frac = float(f"0.{match.group(3)}") if match.group(3) else 0.0
            return int(match.group(1)) * 60 + int(match.group(2)) + frac
        try:
            return float(raw)
        except ValueError:
            return None
    return None


def extract_sfx_events(package: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Normalize SFX cues from either package layout into the governor's event shape.

    Supported layouts:
      * `project.montage.sfx_cues`: {t_s, layer, name, pre_roll_ms}
      * `audio_map.sfx_cues`:       {t: "MM:SS", cue}
    """
    raw_cues: List[Any] = []
    project = package.get("project")
    montage = project.get("montage") if isinstance(project, dict) else None
    if isinstance(montage, dict) and isinstance(montage.get("sfx_cues"), list):
        raw_cues = montage["sfx_cues"]
    audio_map = package.get("audio_map")
    if not raw_cues and isinstance(audio_map, dict) and isinstance(audio_map.get("sfx_cues"), list):
        raw_cues = audio_map["sfx_cues"]

    events: List[Dict[str, Any]] = []
    for cue in raw_cues:
        if not isinstance(cue, dict):
            continue
        time_s = _parse_time_s(cue.get("t_s", cue.get("t", cue.get("time_s"))))
        if time_s is None:
            continue
        layer = str(cue.get("layer", "")).lower()
        name = str(cue.get("name", cue.get("cue", "sfx"))).strip() or "sfx"
        events.append(
            {
                "time_s": time_s,
                "name": name,
                "category": "transition" if "transition" in layer or "whoosh" in layer else "semantic",
                "lead_s": float(cue.get("pre_roll_ms", 0) or 0) / 1000.0,
            }
        )
    return events


def package_duration_s(package: Dict[str, Any], default: float = 60.0) -> float:
    """Return the package runtime in seconds (project.total_runtime_s) or a default."""
    project = package.get("project")
    if isinstance(project, dict):
        try:
            value = float(project.get("total_runtime_s", 0) or 0)
        except (TypeError, ValueError):
            value = 0.0
        if value > 0:
            return value
    return default


def iter_shot_prompts(package: Dict[str, Any]) -> List[Tuple[int, str, str, int, str]]:
    """Return (block_id, shot_id, flow_mode, duration_s, prompt) for every shot with a prompt."""
    rows: List[Tuple[int, str, str, int, str]] = []
    for index, block in enumerate(package.get("blocks") or [], start=1):
        if not isinstance(block, dict):
            continue
        block_id = block.get("block_id", index)
        flow_mode = BLOCK_MODE_TO_FLOW_MODE.get(str(block.get("mode", "")).strip().lower(), "text-to-video")
        try:
            duration_s = int(block.get("duration_s", 8))
        except (TypeError, ValueError):
            duration_s = 8
        for shot in block.get("shots") or []:
            if isinstance(shot, dict) and shot.get("visual_prompt_en"):
                rows.append((int(block_id), str(shot.get("shot_id", "?")), flow_mode, duration_s, str(shot["visual_prompt_en"])))
    return rows


def lint_package_dict(
    package: Dict[str, Any],
    *,
    surface: Optional[str] = None,
    model: Optional[str] = None,
    handles: Optional[List[str]] = None,
    windows: Optional[List[Dict[str, Any]]] = None,
    word_timestamps: Optional[List[float]] = None,
    face_top_y: int = 578,
) -> Dict[str, Any]:
    """Run every applicable governance check and return a structured report."""
    data = convert_scene_breakdown_to_package(package) if isinstance(package, dict) else {}
    errors: List[str] = []
    warnings: List[str] = []
    notes: List[str] = []

    # 1) Flow prompt continuity & platform profile (per shot).
    platform_enabled = model is not None
    if not platform_enabled:
        notes.append("platform profile skipped (pass --model to verify surface/model/mode/duration)")
    prompts = iter_shot_prompts(data)
    for block_id, shot_id, flow_mode, duration_s, prompt in prompts:
        if platform_enabled:
            result = lint_flow_continuity_and_platform_profile(
                prompt, surface or "flow", str(model), flow_mode, duration_s, handles or []
            )
        else:
            n_surface, n_model, n_mode, n_duration = NEUTRAL_PROFILE
            result = lint_flow_continuity_and_platform_profile(
                prompt, n_surface, n_model, n_mode, n_duration, handles or []
            )
        for err in result["errors"]:
            errors.append(f"block {block_id} shot {shot_id}: {err['code']}: {err['message']}")
        for warn in result["warnings"]:
            warnings.append(f"block {block_id} shot {shot_id}: {warn['code']}: {warn['message']}")
    if not prompts:
        notes.append("no shots with visual_prompt_en found; continuity lint skipped")

    # 2) SFX governor.
    sfx_events = extract_sfx_events(data)
    duration_s = package_duration_s(data)
    if sfx_events:
        sfx_report = audit_sfx_governor(sfx_events, word_timestamps, duration_s)
        errors.extend(f"sfx: {violation}" for violation in sfx_report["violations"])
    else:
        notes.append("no SFX cues found; SFX governor skipped")

    # 3) Window schedule & face guard (needs explicit stage windows).
    stage_windows = windows
    if stage_windows is None and isinstance(data.get("stage_windows"), list):
        stage_windows = data["stage_windows"]
    if stage_windows:
        window_report = validate_window_schedule_and_face_guard(stage_windows, duration_s, face_top_y)
        errors.extend(f"window: {violation}" for violation in window_report["violations"])
    else:
        notes.append("no stage windows provided (--windows or package.stage_windows); window guard skipped")

    return {"valid": not errors, "errors": errors, "warnings": warnings, "notes": notes}


def _cmd_check(args: argparse.Namespace) -> int:
    package = _load_json(args.package)
    if not isinstance(package, dict):
        print("FAIL: top-level package JSON must be an object", file=sys.stderr)
        return 2
    windows = _load_json(args.windows) if args.windows else None
    if isinstance(windows, dict):
        windows = windows.get("windows") or windows.get("stage_windows")
    words = _load_json(args.word_timestamps) if args.word_timestamps else None
    if isinstance(words, dict):
        words = words.get("word_timestamps") or words.get("words")

    report = lint_package_dict(
        package,
        surface=args.surface,
        model=args.model,
        handles=args.handles,
        windows=windows,
        word_timestamps=[float(w) for w in words] if words else None,
        face_top_y=args.face_top_y,
    )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for line in report["errors"]:
            print("ERROR:", line)
        for line in report["warnings"]:
            print("WARN:", line)
        for line in report["notes"]:
            print("NOTE:", line)
        print("PASS" if report["valid"] else "FAIL", f"({len(report['errors'])} errors, {len(report['warnings'])} warnings)")
    failed = bool(report["errors"]) or (args.strict and bool(report["warnings"]))
    return 1 if failed else 0


def _cmd_sanitize(args: argparse.Namespace) -> int:
    text = sys.stdin.read() if args.prompt == "-" else args.prompt
    print(json.dumps(sanitize_flow_video_prompt(text), ensure_ascii=False, indent=2))
    return 0


def _cmd_storyboard(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec)
    if not isinstance(spec, dict):
        print("FAIL: storyboard spec must be a JSON object", file=sys.stderr)
        return 2
    print(json.dumps(generate_contract_storyboard_prompt(spec), ensure_ascii=False, indent=2))
    return 0


def _cmd_tool_payload(args: argparse.Namespace) -> int:
    try:
        res = compile_multi_platform_tool_payload(
            prompt=args.prompt,
            tool_id=args.tool,
            camera_preset=args.camera,
            duration_s=args.duration,
            handles=args.handles,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_cultural_audit(args: argparse.Namespace) -> int:
    res = audit_cultural_and_dialect_authenticity(
        script_text=args.script,
        visual_prompt=args.visual_prompt,
        target_dialect=args.dialect,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_export_nle(args: argparse.Namespace) -> int:
    pkg = _load_json(args.package)
    res = export_all_nle_bundles(pkg, args.output_dir)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_synthesize_tool(args: argparse.Namespace) -> int:
    pkg = _load_json(args.package) if args.package else None
    res = synthesize_missing_tool(args.kind, args.output_dir, pkg)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_validate_seams(args: argparse.Namespace) -> int:
    ledger = _load_json(args.ledger)
    res = validate_hyperframes_vector_seams(ledger)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_preflight_audit(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec) if args.spec else {}
    if not isinstance(spec, dict):
        print("FAIL: preflight spec must be a JSON object", file=sys.stderr)
        return 2
    bstudio_res = run_bstudio_preflight_and_post_audit(
        stage_windows=spec.get("stage_windows"),
        source_cuts_s=spec.get("source_cuts_s"),
        camera_keyframes=spec.get("camera_keyframes"),
        gaze_events=spec.get("gaze_events"),
        jsx_or_css_source=str(spec.get("jsx_or_css_source", "")),
        frame_luma_series=spec.get("frame_luma_series"),
        color_deltas=spec.get("color_deltas"),
        source_bitrate_kbps=spec.get("source_bitrate_kbps"),
        output_bitrate_kbps=spec.get("output_bitrate_kbps"),
    )
    cover_cfg = spec.get("cover") if isinstance(spec.get("cover"), dict) else {}
    cover_res = validate_cover_thumbnail_and_delivery_size(
        duration_s=float(spec.get("duration_s", args.duration)),
        title_px=int(cover_cfg.get("title_px", 180)),
        subtext_px=int(cover_cfg.get("subtext_px", 116)),
        logo_px=int(cover_cfg.get("logo_px", 220)),
        safe_y_min=int(cover_cfg.get("safe_y_min", 440)),
        safe_y_max=int(cover_cfg.get("safe_y_max", 1480)),
        chin_clearance_px=int(cover_cfg.get("chin_clearance_px", 42)),
        max_mb=float(spec.get("max_mb", args.max_mb)),
    )
    report = {
        "valid": bstudio_res["valid"] and cover_res["valid"],
        "bstudio_preflight": bstudio_res,
        "cover_and_delivery": cover_res,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


def _cmd_flowmusic_prompt(args: argparse.Namespace) -> int:
    try:
        res = build_flowmusic_prompt(
            brief=args.brief,
            mode=args.mode,
            genre=args.genre,
            mood=args.mood,
            bpm=args.bpm,
            duration_s=args.duration,
            key_signature=args.key,
            language=args.lang,
            custom_lyrics=args.lyrics,
            has_voiceover=not args.no_voiceover,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_aistudio_plan(args: argparse.Namespace) -> int:
    try:
        res = build_aistudio_workflow(
            task_mode=args.mode,
            prompt_or_script=args.text,
            language=args.lang,
            dialect=args.dialect,
            voice_style=args.voice_style,
            media_input_path=args.media,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_route_ecosystem(args: argparse.Namespace) -> int:
    res = route_to_installed_plugin(
        args.intent,
        needs_visual_gen=args.needs_flow,
        needs_music=args.needs_music,
        needs_voiceover=args.needs_voiceover,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_google_flow_plan(args: argparse.Namespace) -> int:
    try:
        res = build_google_flow_generation_plan(
            args.prompt,
            mode=args.mode,
            model=args.model,
            aspect_ratio=args.aspect_ratio,
            duration_s=args.duration,
            reference_images=args.images,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_audit_collisions(args: argparse.Namespace) -> int:
    res = audit_skill_ecosystem_collisions(args.config_root)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_plan_beat_edl(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec) if args.spec else {}
    clips = spec.get("clips") or [
        {"id": "clip_hook_wide", "duration_s": 6.0, "energy": 0.90, "scale": "WIDE", "motion": "push_in", "quality": 9.2},
        {"id": "clip_detail_cu", "duration_s": 5.0, "energy": 0.62, "scale": "CU", "motion": "tracking", "quality": 8.8},
        {"id": "clip_action_med", "duration_s": 6.0, "energy": 0.82, "scale": "MEDIUM", "motion": "whip_pan", "quality": 9.0},
    ]
    try:
        res = plan_energy_matched_beat_edl(
            clips,
            beats_s=spec.get("beats_s"),
            bpm=float(spec.get("bpm", args.bpm)),
            duration_s=float(spec.get("duration_s", args.duration)),
            energy_wave=spec.get("energy_wave"),
            beat_stride=int(spec.get("beat_stride", args.beat_stride)),
            exclude_ids=spec.get("exclude_ids"),
            lead_clip_id=spec.get("lead_clip_id", args.lead_clip),
            finish_style=str(spec.get("finish_style", args.finish_style)),
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_ducking_envelope(args: argparse.Namespace) -> int:
    segments = _load_json(args.segments) if args.segments else [
        {"start_s": 0.40, "end_s": 3.20},
        {"start_s": 3.75, "end_s": 7.10},
        {"start_s": 9.50, "end_s": 13.00},
    ]
    res = build_speech_ducking_envelope(
        segments,
        music_base_db=args.music_db,
        duck_depth_db=args.duck_db,
        pause_bridge_s=args.pause_bridge,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_caption_audit(args: argparse.Namespace) -> int:
    cues = _load_json(args.cues) if args.cues else [
        {"start_s": 0.20, "end_s": 2.40, "text": "خطاف بصري يخطف\nالانتباه فوراً"},
        {"start_s": 2.50, "end_s": 4.90, "text": "مع كابشن واضح\nفوق منطقة الأزرار"},
    ]
    res = audit_mobile_caption_styling(
        cues,
        aspect_ratio=args.aspect_ratio,
        font_px=args.font_px,
        caption_mode=args.mode,
        y_bottom_margin_px=args.bottom_margin,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_hooks_outliers(args: argparse.Namespace) -> int:
    reels = _load_json(args.reels_json) if args.reels_json else None
    try:
        res = generate_viral_hooks_and_outliers_plan(
            args.topic,
            proof_metric=args.proof,
            language=args.lang,
            script_draft=args.script,
            reels_metrics=reels,
            outlier_threshold_x=args.threshold_x,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_craft_council(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec) if args.spec else {"duration_s": args.duration, "bpm": args.bpm}
    try:
        res = run_specialist_craft_council(spec, specialist=args.specialist)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_font_pairing(args: argparse.Namespace) -> int:
    res = select_arabic_font_pairing(args.brief, design_school=getattr(args, "design_school", None))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_depth_reel_plan(args: argparse.Namespace) -> int:
    try:
        res = plan_depth_composited_reel_or_mv(
            args.mode,
            duration_s=args.duration,
            bpm=args.bpm,
            card_count=args.cards,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_shot_feasibility(args: argparse.Namespace) -> int:
    if args.spec:
        spec = _load_json(args.spec)
        duration_s = float(spec.get("duration_s", args.duration))
        turns = list(spec.get("dialogue_turns") or [])
        actions = list(spec.get("physical_actions") or [])
        mode = str(spec.get("mode", args.mode))
    else:
        duration_s = float(args.duration)
        win_start, win_end = 0.0, duration_s
        if args.window:
            parts = [float(x.strip()) for x in str(args.window).split("-") if x.strip()]
            if len(parts) == 2:
                win_start, win_end = parts[0], parts[1]
        turns = (
            [{"speaker": "Speaker", "text": args.dialogue, "start_s": win_start, "end_s": win_end}]
            if args.dialogue
            else []
        )
        actions = list(args.actions or [])
        mode = str(args.mode)
    try:
        res = audit_generative_shot_feasibility(
            duration_s,
            turns,
            actions,
            mode=mode,
            max_wps=args.max_wps,
            max_actions_per_shot=args.max_actions,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_forensic_verdict(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec)
    if not isinstance(spec, dict):
        print("FAIL: forensic spec must be a JSON object", file=sys.stderr)
        return 2
    res = audit_forensic_dialect_and_visual_verdict(
        list(spec.get("word_ledger") or []),
        spec.get("visual_checks") if isinstance(spec.get("visual_checks"), dict) else {},
        max_scale_drift_pct=args.max_scale_drift,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_multi_angle_plan(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec) if args.spec else {}
    chars = list(spec.get("characters") or [])
    res = build_multi_angle_and_storyboard_plan(
        str(spec.get("project_title") or args.title),
        chars,
        location_handle=str(spec.get("location_handle") or args.location),
        prop_handles=list(spec.get("prop_handles") or args.props or ["@HeroProp"]),
        total_duration_s=int(spec.get("total_duration_s", args.duration)),
        maqam=str(spec.get("maqam") or args.maqam),
        dialect=str(spec.get("dialect") or args.dialect),
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_director_blueprint(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec) if args.spec else {}
    try:
        res = compile_flow_director_blueprint(
            str(spec.get("project_title") or args.title),
            list(spec.get("characters") or []),
            spec.get("shots_spec"),
            location_lock=str(spec.get("location_lock") or args.location_lock),
            lighting_lock=str(spec.get("lighting_lock") or args.lighting_lock),
            aspect_ratio=str(spec.get("aspect_ratio") or args.aspect_ratio),
            camera_profile=str(spec.get("camera_profile") or args.camera_profile),
            dialect=str(spec.get("dialect") or args.dialect),
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_prompt_check(args: argparse.Namespace) -> int:
    try:
        res = lint_flow_credit_waste_7_causes(
            args.prompt,
            duration_s=args.duration,
            spoken_words_count=args.spoken_words,
            has_reference_still=not args.no_still,
            hero_appears_in_shot=not args.non_hero_shot,
            hero_sheet_attached=args.hero_sheet_attached,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_seam_audit(args: argparse.Namespace) -> int:
    spec = _load_json(args.spec) if args.spec else {}
    res = audit_video_cut_seams_and_tail_snaps(
        list(args.clips or spec.get("clip_paths") or []),
        frame_luma_series=spec.get("frame_luma_series"),
        frame_delta_series=spec.get("frame_delta_series"),
        boundary_rgb_pairs=spec.get("boundary_rgb_pairs"),
        uses_cross_dissolve_on_faces=bool(args.cross_dissolve_faces or spec.get("uses_cross_dissolve_on_faces", False)),
        fps=float(spec.get("fps", args.fps)),
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_cut_motion_takes(args: argparse.Namespace) -> int:
    data = _load_json(args.words_json)
    words = data["words"] if isinstance(data, dict) and "words" in data else list(data)
    try:
        res = plan_natural_pause_motion_takes(words, max_take_s=args.max_take, min_take_s=args.min_take)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_hybrid_pack(args: argparse.Namespace) -> int:
    try:
        res = compile_tvc_and_motionlock_hybrid_pack(
            args.mode,
            subject=args.subject,
            duration_s=args.duration,
            aspect_ratio=args.aspect_ratio,
        )
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _load_academic_engine() -> Any:
    """Dynamically load `ecosystem/academic-project-videos/scripts/academic_video_engine.py`."""
    repo_root = Path(__file__).resolve().parent.parent
    engine_path = repo_root / "ecosystem" / "academic-project-videos" / "scripts" / "academic_video_engine.py"
    if not engine_path.is_file():
        engine_path = Path.home() / ".gemini" / "config" / "skills" / "academic-project-videos" / "scripts" / "academic_video_engine.py"
    if not engine_path.is_file():
        raise FileNotFoundError(f"academic_video_engine.py not found at {engine_path}")
    spec = importlib.util.spec_from_file_location("cineflow_academic_video_engine", str(engine_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module spec from {engine_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cineflow_academic_video_engine"] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_audio_to_video_engine() -> Any:
    """Dynamically load `ecosystem/audio-to-video-director/scripts/audio_to_video_engine.py`."""
    repo_root = Path(__file__).resolve().parent.parent
    engine_path = repo_root / "ecosystem" / "audio-to-video-director" / "scripts" / "audio_to_video_engine.py"
    if not engine_path.is_file():
        engine_path = Path.home() / ".gemini" / "config" / "skills" / "audio-to-video-director" / "scripts" / "audio_to_video_engine.py"
    if not engine_path.is_file():
        raise FileNotFoundError(f"audio_to_video_engine.py not found at {engine_path}")
    spec = importlib.util.spec_from_file_location("cineflow_audio_to_video_engine", str(engine_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module spec from {engine_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cineflow_audio_to_video_engine"] = mod
    spec.loader.exec_module(mod)
    return mod


def _cmd_typo_lint(args: argparse.Namespace) -> int:
    if args.file:
        try:
            source_text = Path(args.file).read_text(encoding="utf-8")
            fname = args.file
        except OSError as exc:
            print(f"FAIL: cannot read file '{args.file}': {exc}", file=sys.stderr)
            return 2
    elif args.code is not None:
        source_text = args.code
        fname = "snippet.html"
    else:
        print("FAIL: provide either --file <path> or --code <snippet>", file=sys.stderr)
        return 2

    res = lint_arabic_typography_code(source_text, filename=fname, context=args.context)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["passed"] else 1


def _cmd_director_style_route(args: argparse.Namespace) -> int:
    res = route_4layer_cognitive_director(
        args.brief,
        platform=args.platform,
        base_style=args.base_style,
        editing_pacing=args.pacing,
        design_school=args.school,
        allow_conflict_override=args.allow_conflict_override,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["passed"] else 1


def _cmd_academic_plan(args: argparse.Namespace) -> int:
    try:
        mod = _load_academic_engine()
        plan = mod.build_academic_plan(
            args.mode,
            fmt=args.format,
            lang=args.lang,
            title=args.title,
            duration_s=args.duration,
        )
    except (ValueError, OSError, ImportError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


def _cmd_privacy_scan(args: argparse.Namespace) -> int:
    target = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    try:
        res = scan_privacy_leaks(target)
    except FileNotFoundError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["passed"] else 1


def _cmd_sync_ecosystem(args: argparse.Namespace) -> int:
    res = sync_ecosystem(args.target_config, dry_run=args.dry_run)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["valid"] else 1


def _cmd_audio_study(args: argparse.Namespace) -> int:
    try:
        mod = _load_audio_to_video_engine()
        res = mod.run_study(
            args.audio,
            transcript_path=args.transcript,
            out_path=args.out,
        )
    except (ValueError, OSError, ImportError, RuntimeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_audio_to_video(args: argparse.Namespace) -> int:
    try:
        mod = _load_audio_to_video_engine()
        res = mod.run_render(
            args.audio,
            genre=args.genre,
            formats=args.formats,
            media_clips=args.media_clips,
            transcript_path=args.transcript,
            design_school=args.design_school,
            fonts_dir=args.fonts_dir,
            title_or_brief=args.brief,
            preserve_raw_gain=args.preserve_raw_gain,
            normalize_voice=args.normalize_voice,
            ai_clips=args.ai_clips,
            resolution=args.resolution,
            gate_1b_approved=args.gate_1b_approved,
            gate_2_approved=args.gate_2_approved,
            ai_prompt=args.ai_prompt,
            fps=args.fps,
            out_dir=args.out_dir,
            extract_keyframes=args.keyframes,
            video_theme=args.video_theme,
            vfx_intensity=args.vfx_intensity,
            transition_tier=args.transition_tier,
            overlay_engine=args.overlay_engine,
            archetype=args.archetype,
            director_mode=args.director_mode,
            shots_override=args.shots_override,
        )
    except (ValueError, OSError, ImportError, RuntimeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if res.get("status") == "blocked" or not res.get("all_audits_passed", True):
        return 1
    return 0


def _cmd_story_lighting_arc(args: argparse.Namespace) -> int:
    from story_lighting_sound_director import compile_story_camera_lighting_arc
    res = compile_story_camera_lighting_arc(
        archetype=args.archetype,
        duration_s=args.duration,
        shot_count=args.shots,
        mode=args.mode,
        theme_id=args.theme,
        brief=args.brief,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_theme_vfx_plan(args: argparse.Namespace) -> int:
    from story_lighting_sound_director import DIRECTOR_THEME_PACKS, plan_3tier_cinematic_transitions, resolve_theme_pack
    theme = resolve_theme_pack(args.theme, genre=args.genre, archetype=args.archetype)
    out = {
        "theme_pack": theme,
        "available_themes": sorted(DIRECTOR_THEME_PACKS.keys()),
        "transitions": plan_3tier_cinematic_transitions(
            args.cuts, theme_id=theme["theme_id"], transition_tier=args.transition_tier,
        ),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def _cmd_spatial_sound_plan(args: argparse.Namespace) -> int:
    from story_lighting_sound_director import plan_spatial_sound_design
    seams = [float(x) for x in (args.seams or [])]
    peaks = [float(x) for x in (args.peaks or [])]
    res = plan_spatial_sound_design(
        genre=args.genre, duration_s=args.duration, seam_times_s=seams, dramatic_peaks_s=peaks,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_export_theme_lut(args: argparse.Namespace) -> int:
    from story_lighting_sound_director import generate_theme_3d_cube_lut
    res = generate_theme_3d_cube_lut(args.theme, args.out, size=args.size, intensity=args.intensity)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_footage_scan(args: argparse.Namespace) -> int:
    from footage_montage_director import ingest_and_analyze_raw_materials
    res = ingest_and_analyze_raw_materials(
        inputs=args.inputs,
        input_dir=args.input_dir,
        story_text=args.story_text,
        brief=args.brief,
        transcript_path=args.transcript,
        target_format=args.format,
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_omni_montage_plan(args: argparse.Namespace) -> int:
    from footage_montage_director import compile_omni_footage_montage_plan
    res = compile_omni_footage_montage_plan(
        inputs=args.inputs,
        input_dir=args.input_dir,
        profile=args.profile,
        target_format=args.format,
        target_duration_s=args.target_duration,
        story_text=args.story_text,
        brief=args.brief,
        transcript_path=args.transcript,
        video_theme=args.theme,
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_omni_montage_render(args: argparse.Namespace) -> int:
    from footage_montage_director import render_omni_footage_montage
    res = render_omni_footage_montage(
        out_dir=args.out_dir,
        inputs=args.inputs,
        input_dir=args.input_dir,
        profile=args.profile,
        target_format=args.format,
        target_duration_s=args.target_duration,
        story_text=args.story_text,
        brief=args.brief,
        transcript_path=args.transcript,
        voiceover_path=args.voiceover,
        music_path=args.music,
        auto_music=not bool(args.no_auto_music),
        video_theme=args.theme,
        vfx_intensity=args.vfx_intensity,
        export_nle=bool(args.export_nle),
        extract_keyframes=bool(args.keyframes),
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_render_stickers(args: argparse.Namespace) -> int:
    import art_direction_compositor as art_comp
    from footage_montage_director import _resolve_fonts_dir, _resolve_format_dims  # pylint: disable=protected-access
    raw_arg = str(args.stickers_json).strip()
    cand_p = Path(raw_arg)
    ev_list = json.loads(cand_p.read_text(encoding="utf-8")) if cand_p.is_file() else json.loads(raw_arg)
    w, h = _resolve_format_dims(args.format)
    res = art_comp.render_rgba_stickers_batch(ev_list, args.out_dir, width=w, height=h, fonts_dir=_resolve_fonts_dir())
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_arsenal_query(args: argparse.Namespace) -> int:
    from arsenal_400_catalog import query_400_arsenal
    res = query_400_arsenal(
        domain=args.domain,
        category=args.category,
        stage=args.stage,
        keyword=args.keyword,
        stack_slot=args.stack_slot,
        top_15_only=bool(args.top_15),
        limit=args.limit,
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_arsenal_15s_blueprint(args: argparse.Namespace) -> int:
    from arsenal_400_catalog import build_15s_beat_timeline_blueprint
    res = build_15s_beat_timeline_blueprint(
        genre=args.genre,
        bpm=args.bpm,
        duration_s=args.duration,
        aspect_ratio=args.format,
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_scaffold_workspace(args: argparse.Namespace) -> int:
    from arsenal_400_catalog import scaffold_four_pillar_workspace
    res = scaffold_four_pillar_workspace(
        args.out_dir,
        project_name=args.project_name,
        genre=args.genre,
        bpm=args.bpm,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_typo_mood_route(args: argparse.Namespace) -> int:
    from kinetic_typography_director import audit_typography_anti_slab, plan_kinetic_video_typography
    if args.audit_json:
        cues = _load_json(args.audit_json)
        res = audit_typography_anti_slab(
            cues if isinstance(cues, list) else cues.get("subtitle_events", []),
            backing_mode=args.backing_mode,
            aspect_ratio=args.format,
            caption_font=args.caption_font,
            hook_font=args.hook_font,
            genre=args.genre if args.genre != "auto" else "festive_street_energetic",
        )
    else:
        res = plan_kinetic_video_typography(
            args.brief,
            genre=args.genre,
            target_format=args.format,
            shot_count=args.shots,
            hook_text=args.hook_text,
        )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_anti_cliche_lint(args: argparse.Namespace) -> int:
    from storytelling_and_dialect_energy import (
        build_interactive_creator_script_blueprint,
        lint_anti_cliche_and_creator_energy,
    )
    if args.blueprint:
        res = build_interactive_creator_script_blueprint(
            args.script,
            dialect=args.dialect,
            duration_s=args.duration,
        )
    else:
        res = lint_anti_cliche_and_creator_energy(
            args.script,
            dialect=args.dialect,
            content_type=args.content_type,
        )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_harvest_nat_sound(args: argparse.Namespace) -> int:
    from diegetic_audio_harvester import harvest_folder_diegetic_audio, probe_and_load_offline_whisper
    if args.whisper_probe:
        res = probe_and_load_offline_whisper(transcript_json=args.transcript_json)
    else:
        target = args.inputs if args.inputs else args.input_dir
        if not target:
            print("FAIL: provide --input-dir or --inputs (or --whisper-probe).", file=sys.stderr)
            return 2
        res = harvest_folder_diegetic_audio(
            target,
            max_workers=args.workers,
            sample_s=args.sample_s,
        )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_open_tools_route(args: argparse.Namespace) -> int:
    from open_source_video_tools_hub import (
        build_ytdlp_reference_analysis_plan,
        route_open_source_video_tools,
        validate_open_source_tools_registry,
    )
    if args.validate:
        res = validate_open_source_tools_registry()
    elif args.ytdlp_url:
        res = build_ytdlp_reference_analysis_plan(args.ytdlp_url, out_dir=args.ref_out_dir)
    else:
        res = route_open_source_video_tools(
            args.goal,
            category=args.category,
            local_only=bool(args.local_only),
            limit=args.limit,
        )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_audio_caption_sync(args: argparse.Namespace) -> int:
    from audio_caption_sync_engine import (
        align_script_words_to_audio,
        audit_audio_caption_sync,
        build_synced_kinetic_caption_cues,
    )
    max_mae_ms = float(getattr(args, "max_onset_mae_ms", 55.0))
    if args.audit_cues:
        cues_raw = _load_json(args.audit_cues)
        cues_list = cues_raw if isinstance(cues_raw, list) else cues_raw.get("subtitle_events", [])
        exp_raw = str(args.script or "")
        ep = Path(exp_raw) if exp_raw else None
        exp_txt = ep.read_text(encoding="utf-8") if (ep and ep.is_file()) else exp_raw
        res = audit_audio_caption_sync(
            cues_list,
            args.audio,
            expected_script=exp_txt,
            max_onset_mae_ms=max_mae_ms,
        )
    else:
        if not args.script:
            print("FAIL: --script is required unless --audit-cues is set.", file=sys.stderr)
            return 2
        sp = Path(args.script)
        script_txt = sp.read_text(encoding="utf-8") if sp.is_file() else str(args.script)
        aligned = align_script_words_to_audio(script_txt, args.audio, whisper_json=args.whisper_json)
        cues = build_synced_kinetic_caption_cues(
            aligned,
            min_words=args.min_words,
            max_words=args.max_words,
            target_format=args.format,
        )
        audit = audit_audio_caption_sync(
            cues,
            args.audio,
            expected_script=script_txt,
            max_onset_mae_ms=max_mae_ms,
        )
        res = {"alignment": aligned, "subtitle_events": cues, "sync_audit": audit}
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).expanduser().resolve().write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_voice_patch_resync(args: argparse.Namespace) -> int:
    from audio_caption_sync_engine import voice_patch_resync
    target_vo = args.out_vo or args.out
    if not target_vo:
        print("FAIL: --out-vo (or --out) is required for voice-patch-resync.", file=sys.stderr)
        return 2
    json_out = args.out if args.out_vo else None
    res = voice_patch_resync(
        args.original_vo,
        args.patched_line,
        args.patch_start,
        args.patch_end,
        target_vo,
        crossfade_ms=args.crossfade_ms,
        min_stretch_ratio=args.min_stretch_ratio,
        max_stretch_ratio=args.max_stretch_ratio,
        entry_modality=args.entry_modality,
        srt_path=args.srt,
        package_json_path=args.package_json,
        otio_path=args.otio,
        out_srt_path=args.out_srt,
        out_package_json_path=args.out_package_json,
        out_otio_path=args.out_otio,
        allow_time_stretch=not bool(args.no_time_stretch),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(json_out, txt)
    print(txt)
    return 0


def _cmd_design_sheet(args: argparse.Namespace) -> int:
    from video_design_sheet_engine import compile_living_video_design_sheet
    script_txt = str(args.script or "")
    if script_txt and Path(script_txt).is_file():
        script_txt = Path(script_txt).read_text(encoding="utf-8")
    res = compile_living_video_design_sheet(
        project_name=args.project_name,
        input_dir=args.input_dir,
        inputs=args.inputs,
        brief=args.brief,
        script_text=script_txt,
        target_format=args.format,
        archetype=args.archetype,
        fps=args.fps,
        duration_s=args.duration,
        broadcast_tv=bool(args.broadcast),
        out_dir=args.out_dir,
        render_style_frames=bool(args.render_style_frames or args.out_dir),
        custom_sheet_spec=_load_json(args.custom_sheet_json) if getattr(args, "custom_sheet_json", None) else None,
        require_user_approval=bool(getattr(args, "require_approval", False)),
        approved_by_user=bool(getattr(args, "approved", False)),
        style_id=getattr(args, "style_id", None),
        secondary_style_id=getattr(args, "secondary_style", None),
        editing_style_id=getattr(args, "editing_style", None),
        genre=str(getattr(args, "genre", "cultural_event_coverage")),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(txt, encoding="utf-8")
    print(txt)
    return 0


def _cmd_pipeline_tracker(args: argparse.Namespace) -> int:
    from video_design_sheet_engine import (
        advance_5stage_pipeline_tracker,
        build_5stage_pipeline_tracker,
    )
    tracker_path: Optional[Path] = None
    if args.tracker_json:
        tracker_path = Path(args.tracker_json).expanduser().resolve()
    elif args.project_dir:
        cand = Path(args.project_dir).expanduser().resolve() / "00_Design_Sheet" / "production_pipeline_tracker.json"
        if cand.is_file():
            tracker_path = cand
        else:
            tracker_path = Path(args.project_dir).expanduser().resolve() / "production_pipeline_tracker.json"

    if tracker_path and tracker_path.is_file():
        base_trk = json.loads(tracker_path.read_text(encoding="utf-8"))
    else:
        base_trk = build_5stage_pipeline_tracker(
            project_name=args.project_name,
            design_sheet_locked=bool(args.lock_design_sheet),
        )

    if args.advance_stage:
        res = advance_5stage_pipeline_tracker(
            base_trk,
            args.advance_stage,
            design_sheet_locked=True if args.lock_design_sheet else None,
            approved_by_user=True if getattr(args, "approved", False) else None,
            strict=False,
        )
    else:
        res = base_trk

    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(txt, encoding="utf-8")
    elif tracker_path and res.get("passed_gate", True):
        tracker_path.parent.mkdir(parents=True, exist_ok=True)
        tracker_path.write_text(txt, encoding="utf-8")
    print(txt)
    return 0 if res.get("passed_gate", True) else 1


def _cmd_design_sheet_qc(args: argparse.Namespace) -> int:
    from video_design_sheet_engine import audit_design_sheet_10_point_qc
    ds_data = _load_json(args.design_sheet)
    ds_obj = ds_data.get("design_sheet", ds_data) if isinstance(ds_data, dict) else {}
    meas_lufs = args.measured_lufs
    meas_dbtp = args.measured_dbtp
    if args.master_mp4 and Path(args.master_mp4).is_file() and meas_lufs is None:
        from footage_montage_director import _measure_ebur128
        eb = _measure_ebur128(Path(args.master_mp4).expanduser().resolve())
        meas_lufs = eb.get("integrated_lufs")
        meas_dbtp = eb.get("true_peak_dbfs")
    res = audit_design_sheet_10_point_qc(
        ds_obj,
        style_frames_dir=args.style_frames_dir,
        measured_lufs=meas_lufs,
        measured_dbtp=meas_dbtp,
        broadcast_mode=bool(args.broadcast),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(txt, encoding="utf-8")
    print(txt)
    return 0 if res.get("passed") else 1


def _write_optional_out(out_arg: Optional[str], text: str) -> None:
    if out_arg:
        out_p = Path(out_arg).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(text, encoding="utf-8")


def _cmd_reverse_style(args: argparse.Namespace) -> int:
    from reference_style_and_editor_apprentice import compile_reference_style_bible
    res = compile_reference_style_bible(
        args.video,
        target_format=args.target_format,
        brief=args.brief,
        out_path=args.out,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_learn_editor_style(args: argparse.Namespace) -> int:
    from reference_style_and_editor_apprentice import learn_editor_taste_profile
    existing: Optional[Dict[str, Any]] = None
    if args.profile and Path(args.profile).is_file():
        existing = _load_json(args.profile)
    draft_src: Any = args.ours or [{"clip_id": "c1", "source_in_s": 0.0, "source_out_s": 3.0, "scale": 1.0}]
    final_src: Any = args.final or [{"clip_id": "c1", "source_in_s": 0.25, "source_out_s": 2.6, "scale": 1.08}]
    out_target = args.out or args.profile
    res = learn_editor_taste_profile(
        draft_src,
        final_src,
        existing_profile=existing,
        out_path=out_target,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def _cmd_logo_animate_plan(args: argparse.Namespace) -> int:
    from logo_skeleton_and_art_styles_engine import plan_logo_animation_17styles
    res = plan_logo_animation_17styles(
        args.svg or "",
        style_id=args.style,
        alpha_stinger=bool(args.alpha),
        target_format=args.target_format,
        fps=int(args.fps),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0


def _cmd_art_style_route(args: argparse.Namespace) -> int:
    from logo_skeleton_and_art_styles_engine import route_18_visual_art_styles
    captures = _load_json(args.ui_captures_json) if args.ui_captures_json else None
    res = route_18_visual_art_styles(
        args.brief,
        art_style_id=args.art_style,
        target_format=args.target_format,
        real_ui_captures=captures if isinstance(captures, list) else None,
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0


def _cmd_human_story_audit(args: argparse.Namespace) -> int:
    from human_storytelling_hookscore_engine import (
        discover_invisible_threads,
        evaluate_sucks_framework,
        lint_ai_tells_bilingual,
        score_and_plan_sticky_sentences,
    )
    raw_script = str(args.script or "").strip()
    if raw_script and Path(raw_script).is_file():
        raw_script = Path(raw_script).read_text(encoding="utf-8", errors="replace")
    ai_tells = lint_ai_tells_bilingual(raw_script, language=args.language)
    sucks = evaluate_sucks_framework(raw_script)
    sticky = score_and_plan_sticky_sentences(raw_script)
    threads: Optional[Dict[str, Any]] = None
    if args.threads_dir and Path(args.threads_dir).is_dir():
        docs: List[Dict[str, str]] = []
        for fp in sorted(Path(args.threads_dir).glob("*.txt")) + sorted(Path(args.threads_dir).glob("*.md")):
            docs.append({"source_id": fp.stem, "text": fp.read_text(encoding="utf-8", errors="replace")})
        threads = discover_invisible_threads(docs)
    res: Dict[str, Any] = {
        "ai_tells": ai_tells,
        "sucks_framework": sucks,
        "sticky_sentences": sticky,
        "invisible_threads": threads,
    }
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0


def _cmd_retention_hook_audit(args: argparse.Namespace) -> int:
    from human_storytelling_hookscore_engine import (
        audit_retention_curve,
        mine_cold_open_candidates,
        score_arabic_title_thumbnail_pair,
        score_hook_bilingual,
    )
    res: Dict[str, Any] = {}
    if args.hook:
        res["hook_score"] = score_hook_bilingual(args.hook, target_format=args.target_format)
    if args.transcript:
        tr_path = Path(args.transcript)
        segs: List[Dict[str, Any]] = []
        if tr_path.is_file():
            content = tr_path.read_text(encoding="utf-8", errors="replace")
            if content.lstrip().startswith(("[", "{")):
                parsed = json.loads(content)
                segs = parsed if isinstance(parsed, list) else list(parsed.get("segments") or [])
            else:
                blocks = [b.strip() for b in re.split(r"\r?\n\r?\n+", content) if b.strip()]
                for idx, blk in enumerate(blocks):
                    lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
                    text_ln = " ".join(lines[2:]) if len(lines) >= 3 else lines[-1]
                    segs.append({"start_s": idx * 3.0, "end_s": idx * 3.0 + 3.0, "text": text_ln})
        else:
            segs = [{"start_s": 0.0, "end_s": 3.5, "text": args.transcript}]
        res["cold_open"] = mine_cold_open_candidates(segs)
    if args.title and args.thumb_text:
        res["packaging_pair"] = score_arabic_title_thumbnail_pair(args.title, args.thumb_text)
    beat_events = [{"time_s": round(args.duration * f, 2)} for f in (0.12, 0.25, 0.38, 0.50, 0.63, 0.75, 0.88)]
    res["retention_curve"] = audit_retention_curve(float(args.duration), beat_events)
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0


def _cmd_foley_and_choreography(args: argparse.Namespace) -> int:
    from motion_grammar_corpus_and_foley_engine import (
        compile_motion_grammar_contract,
        compile_peak_aligned_foley_cues,
    )
    motion_plan = compile_motion_grammar_contract(
        args.choreography,
        template_id=args.template,
        target_format=args.target_format,
        fps=int(args.fps),
        rtl=True,
    )
    events = _load_json(args.events_json) if args.events_json else [
        {"time_s": 0.5, "foley_id": "whoosh_rtl_silk", "priority": 4},
        {"time_s": 2.4, "foley_id": "ui_crisp_pop", "priority": 3},
        {"time_s": 4.8, "foley_id": "sub_lock_thud", "priority": 5},
    ]
    foley_plan = compile_peak_aligned_foley_cues(
        events if isinstance(events, list) else [],
        density_profile=args.density,
        fps=int(args.fps),
        sacred_mode=bool(args.sacred),
        rtl=True,
    )
    res = {"motion_grammar": motion_plan, "peak_aligned_foley": foley_plan}
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0


def _cmd_motion_craft_audit(args: argparse.Namespace) -> int:
    from motion_grammar_corpus_and_foley_engine import audit_rendered_motion_and_craft
    plan_obj = _load_json(args.plan) if args.plan else None
    res = audit_rendered_motion_and_craft(
        args.video,
        plan=plan_obj if isinstance(plan_obj, dict) else None,
        fps=int(args.fps),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if res.get("passed") else 1


def _cmd_soviet_and_cut_plan(args: argparse.Namespace) -> int:
    from algorithmic_montage_and_eyetrace_engine import (
        compute_zero_drift_beat_frames,
        plan_documentary_radio_and_broll,
        plan_frame_level_cut_taxonomy,
        plan_parallel_vs_crosscutting_schedule,
        plan_soviet_montage_sequence,
        resolve_murch_cut_conflict,
    )
    res: Dict[str, Any] = {
        "soviet_sequence": plan_soviet_montage_sequence(
            args.mode,
            fps=int(args.fps),
            shot_count=int(args.shots),
        ),
        "cut_taxonomy": plan_frame_level_cut_taxonomy(
            args.cut_type,
            fps=int(args.fps),
            angle_delta_deg=float(args.angle_delta),
        ),
        "zero_drift_beat_grid": compute_zero_drift_beat_frames(
            float(args.bpm),
            fps=int(args.fps),
            duration_s=float(args.duration),
            subdivision=args.subdivision,
        ),
        "crosscut_schedule": plan_parallel_vs_crosscutting_schedule("cross_cutting", fps=int(args.fps)),
        "documentary_radio_plan": plan_documentary_radio_and_broll(float(args.duration)),
        "murch_tiebreak_demo": resolve_murch_cut_conflict([
            {"id": "emotional_peak_cut", "emotion": 0.95, "story": 0.85, "rhythm": 0.80, "eye_trace": 0.70, "screen_2d_plane": 0.65, "space_3d": 0.40},
            {"id": "rigid_spatial_cut", "emotion": 0.45, "story": 0.60, "rhythm": 0.70, "eye_trace": 0.80, "screen_2d_plane": 0.90, "space_3d": 0.95},
        ]),
    }
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0


def _cmd_eyetrace_and_speedramp(args: argparse.Namespace) -> int:
    from algorithmic_montage_and_eyetrace_engine import (
        audit_eyetrace_continuity,
        build_crosscut_peak_velocity_ramp_filter,
    )
    if args.points_json:
        raw_pts = _load_json(args.points_json)
        shots = raw_pts if isinstance(raw_pts, list) else list(raw_pts.get("shots") or [])
    elif args.clips:
        shots = [{"scene_id": Path(c).stem, "source_path": c, "duration_s": 1.2} for c in args.clips]
    else:
        shots = [
            {"scene_id": "S01", "duration_s": 1.1, "focal_point_xy": [0.50, 0.44]},
            {"scene_id": "S02", "duration_s": 1.2, "focal_point_xy": [0.54, 0.42]},
            {"scene_id": "S03", "duration_s": 1.4, "focal_point_xy": [0.48, 0.46]},
        ]
    res = {
        "eyetrace_audit": audit_eyetrace_continuity(shots),
        "peak_velocity_speedramp": build_crosscut_peak_velocity_ramp_filter(
            fps=int(args.fps),
            ramp_frames=int(args.ramp_frames),
            peak_speed=float(args.peak_speed),
        ),
    }
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if res["eyetrace_audit"]["passed"] else 1


def _cmd_collage_and_aesthetic_plan(args: argparse.Namespace) -> int:
    from collage_25d_aesthetics_and_12point_qa_engine import (
        build_collage_ffmpeg_filtergraph,
        compile_visual_aesthetic_and_retro_profile,
        plan_collage_v1_v7_stack,
    )
    collage = plan_collage_v1_v7_stack(
        args.archetype,
        fps=int(args.fps),
        aspect_ratio=args.target_format,
    )
    aesthetic = compile_visual_aesthetic_and_retro_profile(
        args.aesthetic,
        sentence_ar=args.sentence,
        fps=int(args.fps),
        aspect_ratio=args.target_format,
    )
    res = {
        "collage_v1_v7_plan": collage,
        "collage_ffmpeg_filtergraph": build_collage_ffmpeg_filtergraph(collage),
        "visual_aesthetic_profile": aesthetic,
    }
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if (collage["passed"] and aesthetic["passed"]) else 1


def _cmd_ai_montage_spec(args: argparse.Namespace) -> int:
    from collage_25d_aesthetics_and_12point_qa_engine import (
        compile_and_validate_ai_montage_spec,
        validate_ai_montage_spec,
    )
    if args.validate:
        loaded = _load_json(args.validate)
        res = {"validation": validate_ai_montage_spec(loaded if isinstance(loaded, dict) else {})}
        ok = bool(res["validation"]["valid"])
    else:
        res = compile_and_validate_ai_montage_spec(
            title=args.title,
            project_type=args.project_type,
            platform=args.platform,
            aspect_ratio=args.target_format,
            fps=int(args.fps),
            duration_sec=float(args.duration),
            bpm=float(args.bpm),
            available_assets=args.assets,
        )
        ok = bool(res["validation"]["valid"])
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_forensic_12point_qa(args: argparse.Namespace) -> int:
    from collage_25d_aesthetics_and_12point_qa_engine import (
        audit_12point_forensic_montage_qa,
        compile_and_validate_ai_montage_spec,
    )
    if args.spec:
        raw = _load_json(args.spec)
        spec_obj = raw.get("spec", raw) if isinstance(raw, dict) else {}
    else:
        spec_obj = compile_and_validate_ai_montage_spec()["spec"]
    res = audit_12point_forensic_montage_qa(
        spec_obj,
        video_path=args.video,
        measured_lufs=float(args.lufs) if args.lufs is not None else None,
        measured_dbtp=float(args.dbtp) if args.dbtp is not None else None,
        fps=int(args.fps),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if res.get("passed") else 1


def _cmd_assets_index_route(args: argparse.Namespace) -> int:
    from assets_index_and_creative_vault_engine import (
        compile_pro_editor_visual_archetype,
        compile_uiverse_and_rtl_motion_recipe,
        load_or_build_project_assets_index,
        probe_hardware_video_encoder,
        route_adaptive_project_modality,
        shape_arabic_zero_disconnect,
    )
    routed = route_adaptive_project_modality(
        entry_modality=str(args.modality),
        genre=str(args.genre),
        sheet_mode=str(args.sheet_mode),
        delivery_target=str(args.delivery),
        has_user_fonts_in_04_typo=bool(args.has_user_fonts),
        has_explicit_pricing_entity=bool(args.has_pricing),
        music_policy=str(args.music_policy),
        paid_video_clips=int(args.paid_clips),
    )
    payload: Dict[str, Any] = {"adaptive_plan": routed}
    if args.project_dir:
        payload["assets_index"] = load_or_build_project_assets_index(
            args.project_dir,
            layout=str(args.layout),
            entry_modality=str(args.modality),
            aspect_ratio=str(routed["layer1_intake"]["aspect_ratio"]),
        )
    if args.component:
        payload["uiverse_motion_recipe"] = compile_uiverse_and_rtl_motion_recipe(
            component_id=str(args.component),
            genre=str(args.genre),
            sheet_mode=str(args.sheet_mode),
        )
    if args.archetype:
        payload["pro_editor_archetype"] = compile_pro_editor_visual_archetype(
            archetype_id=str(args.archetype),
            genre=str(args.genre),
            sheet_mode=str(args.sheet_mode),
            aspect_ratio=str(routed["layer1_intake"]["aspect_ratio"]),
        )
    if args.shape_text:
        payload["arabic_shaping"] = shape_arabic_zero_disconnect(str(args.shape_text))
    if args.probe_encoder:
        payload["encoder_probe"] = probe_hardware_video_encoder(dry_run=bool(args.dry_run_probe))
    txt = json.dumps(payload, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if routed["formal_logic_audit"]["passed"] else 1


def _cmd_style_taxonomy_route(args: argparse.Namespace) -> int:
    from visual_styles_27_director import (
        list_all_27_styles,
        recommend_top3_contrasting_styles,
        route_visual_and_editing_style,
    )
    if args.list_category:
        cat = None if args.list_category == "all" else str(args.list_category)
        items = list_all_27_styles(cat)
        payload: Dict[str, Any] = {"count": len(items), "category": args.list_category, "styles": items}
        txt = json.dumps(payload, ensure_ascii=False, indent=2)
        _write_optional_out(args.out, txt)
        print(txt)
        return 0
    if args.recommend_top_3:
        res = recommend_top3_contrasting_styles(
            str(args.brief or ""),
            genre=str(args.genre),
            sheet_mode=str(args.sheet_mode),
        )
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        _write_optional_out(args.out, txt)
        print(txt)
        return 0
    res = route_visual_and_editing_style(
        str(args.brief or ""),
        style_id=str(args.style_id or "auto"),
        secondary_style_id=args.secondary_style,
        editing_style_id=str(args.editing_style or "auto"),
        genre=str(args.genre),
        sheet_mode=str(args.sheet_mode),
    )
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if res.get("valid", False) else 1


def _cmd_tactile_motion_craft(args: argparse.Namespace) -> int:
    from tactile_collage_and_48moves_engine import (
        audit_post_mix_asr_intelligibility,
        build_cdp_bt709_ffmpeg_args,
        list_6_motion_grammars,
        list_arabic_48_text_moves,
        select_tactile_world_and_moves,
    )
    if args.list_family:
        moves = list_arabic_48_text_moves(None if args.list_family == "all" else str(args.list_family))
        payload: Dict[str, Any] = {"count": len(moves), "family": args.list_family, "moves": moves}
        txt = json.dumps(payload, ensure_ascii=False, indent=2)
        _write_optional_out(args.out, txt)
        print(txt)
        return 0
    if args.list_grammars:
        grammars = list_6_motion_grammars()
        payload = {"count": len(grammars), "grammars": grammars}
        txt = json.dumps(payload, ensure_ascii=False, indent=2)
        _write_optional_out(args.out, txt)
        print(txt)
        return 0
    res: Dict[str, Any] = select_tactile_world_and_moves(
        str(args.brief or ""),
        grammar_id=str(args.grammar or "auto"),
        move_ids=list(args.moves) if args.moves else None,
        genre=str(args.genre),
        sheet_mode=str(args.sheet_mode),
        aspect_ratio=str(args.target_format),
        fps=int(args.fps),
    )
    ok = bool(res.get("valid", False))
    if args.raw_asr is not None and args.mixed_asr is not None:
        asr_res = audit_post_mix_asr_intelligibility(
            str(args.raw_asr),
            str(args.mixed_asr),
            min_ratio=float(args.min_asr_ratio),
        )
        res["post_mix_asr_audit"] = asr_res
        ok = ok and bool(asr_res.get("passed", False))
    if args.bt709_args:
        res["cdp_bt709"] = build_cdp_bt709_ffmpeg_args(fps=int(args.fps))
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_art_director_audit(args: argparse.Namespace) -> int:
    from autonomous_art_director_and_dialect_lock import (
        audit_dialect_purity_lock,
        audit_word_to_clip_semantic_sync,
        build_split_bus_mastering_spec,
        build_subrange_preview_spec,
        plan_stem_onset_snapped_cuts,
        prove_filtergraph_dry_run,
        run_autonomous_art_director_self_critique,
    )
    critique = run_autonomous_art_director_self_critique(
        dark_bordered_box_count=int(args.dark_boxes),
        chaotic_multiline_scenes=int(args.chaotic_scenes),
        min_subtitle_px=int(args.min_font_px),
        max_words_per_cue=int(args.max_words),
        hook_pure_rhythm_duration_s=float(args.hook_beat_s),
        active_move_families_count=int(args.move_families),
        editing_intensity_level=int(args.intensity),
        sheet_mode=str(args.sheet_mode),
        stage3_approved=not bool(args.unapproved_case_b),
        genre=str(args.genre),
    )
    ok = bool(critique.get("valid", False))
    res: Dict[str, Any] = {"self_critique": critique}
    if args.script:
        dialect_audit = audit_dialect_purity_lock(
            str(args.script),
            str(args.dialect),
            tts_text=str(args.tts_text or ""),
            visible_cultural_entities=list(args.visible_entities or ()),
            forbidden_unseen_entities=list(args.forbidden_entities or ()),
        )
        res["dialect_purity"] = dialect_audit
        ok = ok and bool(dialect_audit.get("valid", False))
    if args.filtergraph:
        fg_audit = prove_filtergraph_dry_run(str(args.filtergraph))
        res["filtergraph_prover"] = fg_audit
        ok = ok and bool(fg_audit.get("passed", False))
    if args.beat_grid:
        beats = [float(x.strip()) for x in str(args.beat_grid).split(",") if x.strip()]
        stem_plan = plan_stem_onset_snapped_cuts(beats)
        res["stem_onset_plan"] = stem_plan
        ok = ok and bool(stem_plan.get("valid", False))
    if args.edl_json or int(args.hardcoded_badges) > 0 or int(args.hud_over_signage) > 0:
        edl_data = json.loads(Path(args.edl_json).read_text(encoding="utf-8")) if args.edl_json else []
        if isinstance(edl_data, dict):
            edl_data = edl_data.get("segments") or edl_data.get("edl_segments") or []
        words_data = json.loads(Path(args.words_json).read_text(encoding="utf-8")) if args.words_json else None
        ws_audit = audit_word_to_clip_semantic_sync(
            edl_data,
            words_data,
            hardcoded_badge_count=int(args.hardcoded_badges),
            upper_hud_over_signage_count=int(args.hud_over_signage),
        )
        res["word_to_clip_sync"] = ws_audit
        ok = ok and bool(ws_audit.get("passed", False))
    if args.split_bus_spec:
        res["split_bus_mastering_spec"] = build_split_bus_mastering_spec()
    res["subrange_preview_spec"] = build_subrange_preview_spec(0.0, 10.0)
    res["valid"] = ok
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_transitions_100_and_craft(args: argparse.Namespace) -> int:
    from transitions_100_and_pro_craft_engine import (
        build_delivery_encoding_matrix,
        compile_spatial_pan_and_sfx_layering_spec,
        query_pro_editor_85_craft_matrix,
        route_18app_agentic_micro_craft,
        route_and_compile_transition_4axis,
    )
    res: Dict[str, Any] = {}
    ok = True
    if args.transition:
        t_res = route_and_compile_transition_4axis(
            args.transition,
            direction=str(args.direction),
            easing=str(args.easing),
            optical_layer=str(args.optical),
            fps=int(args.fps),
            backend=str(args.backend),
        )
        res["transition_4axis"] = t_res
        ok = ok and bool(t_res.get("valid", False))
    if args.stage:
        res["artcraft_18_routing"] = route_18app_agentic_micro_craft(str(args.stage))
    if args.delivery_platform:
        res["delivery_matrix"] = build_delivery_encoding_matrix(
            platform=str(args.delivery_platform),
            fps=int(args.fps),
        )
    if args.pan_x is not None:
        res["spatial_pan_sfx"] = compile_spatial_pan_and_sfx_layering_spec(
            float(args.pan_x),
            fps=int(args.fps),
        )
    res["craft_matrix_85"] = query_pro_editor_85_craft_matrix(
        domain=str(args.craft_domain),
        keyword=str(args.craft_query or ""),
    )
    res["valid"] = ok
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_acoustic_worldize_foley(args: argparse.Namespace) -> int:
    from acoustic_worldizing_foley_engine import (
        build_synthetic_rir_48khz,
        compile_worldizing_afir_and_spatial_spec,
        synthesize_physical_foley_48khz,
    )
    spatial = compile_worldizing_afir_and_spatial_spec(
        str(args.space),
        distance_m=float(args.distance),
        azimuth_deg=float(args.azimuth),
        occlusion_material=str(args.occlusion),
    )
    rir = build_synthetic_rir_48khz(str(args.space), duration_s=0.35)
    out: Dict[str, Any] = {"spatial_worldizing": spatial, "rir_preview": rir}
    ok = bool(spatial.get("valid", False)) and bool(rir.get("valid", False))
    if args.foley_id:
        foley = synthesize_physical_foley_48khz(
            str(args.foley_id),
            space_id=str(args.space),
            distance_m=float(args.distance),
            azimuth_deg=float(args.azimuth),
            out_wav_path=args.out_wav,
        )
        out["physical_foley"] = foley
        ok = ok and bool(foley.get("valid", False))
    out["valid"] = ok
    txt = json.dumps(out, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_semantic_vector_motif(args: argparse.Namespace) -> int:
    from semantic_vector_motif_engine import (
        compile_bezier_morph_and_lottie,
        generate_semantic_svg_motif,
        resolve_script_to_vector_motifs,
    )
    out: Dict[str, Any] = {}
    if args.script:
        out["resolved_motifs"] = resolve_script_to_vector_motifs(str(args.script))
    svg_res = generate_semantic_svg_motif(
        str(args.concept),
        style=str(args.style),
        out_svg_path=args.out_svg,
    )
    out["svg_motif"] = svg_res
    if args.to_concept:
        out["bezier_morph_lottie"] = compile_bezier_morph_and_lottie(str(args.concept), str(args.to_concept))
    out["valid"] = bool(svg_res.get("valid", False))
    txt = json.dumps(out, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if out["valid"] else 1


def _cmd_auteur_dramaturgy(args: argparse.Namespace) -> int:
    from auteur_dramaturgy_engine import (
        compile_kishotenketsu_blueprint,
        compile_lens_psychology_plan,
        plan_audiovisual_counterpoint,
    )
    out: Dict[str, Any] = {
        "kishotenketsu": compile_kishotenketsu_blueprint(str(args.topic), duration_s=float(args.duration)),
        "lens_psychology": compile_lens_psychology_plan(str(args.emotion)),
    }
    if args.mode == "counterpoint":
        out["counterpoint"] = plan_audiovisual_counterpoint([
            {"scene_id": "s1", "visual_surface": str(args.topic), "spoken_subtext": "Unspoken interior realization"},
        ])
    ok = bool(out["kishotenketsu"]["valid"]) and bool(out["lens_psychology"]["valid"])
    out["valid"] = ok
    txt = json.dumps(out, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_transhuman_lateral_pitch(args: argparse.Namespace) -> int:
    from transhuman_imagination_and_jury_engine import (
        audit_cliche_distance_and_3tier_pitches,
        compile_transhuman_portal_choreography,
        generate_bisociation_and_po_concepts,
    )
    biso = generate_bisociation_and_po_concepts(
        str(args.brief),
        matrix_b_domain=str(args.matrix_b),
        po_operator=str(args.po_op),
    )
    pitches = audit_cliche_distance_and_3tier_pitches(
        str(args.brief),
        candidate_pitch=str(args.candidate_pitch or ""),
    )
    portal = compile_transhuman_portal_choreography(str(args.brief), template_id=str(args.portal_template))
    ok = bool(biso["valid"]) and bool(pitches["valid"]) and bool(portal["valid"])
    out = {"valid": ok, "bisociation_po": biso, "divergence_pitches": pitches, "genie4_portal": portal}
    txt = json.dumps(out, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if ok else 1


def _cmd_festival_jury_gate(args: argparse.Namespace) -> int:
    from transhuman_imagination_and_jury_engine import evaluate_festival_jury_and_goosebump_gate
    if args.scores_json:
        scores = json.loads(Path(args.scores_json).read_text(encoding="utf-8"))
    else:
        fill = float(args.min_score_fill)
        scores = {
            "itpra_expectation_violation": fill,
            "dramatic_gap_payoff_earnedness": fill,
            "frisson_and_goosebump_peak": fill,
            "subtext_and_counterpoint_depth": fill,
            "leitmotif_transformation_closure": fill,
            "festival_jury_defensibility": fill,
        }
    res = evaluate_festival_jury_and_goosebump_gate(scores, technical_12point_passed=not bool(args.tech_failed))
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    return 0 if res["passed"] else 1


def _cmd_blender_25d_studio(args: argparse.Namespace) -> int:
    from blender_25d_and_3d_studio_engine import (
        audit_blender_bpy_script_safety,
        compile_audio_sync_48khz_and_reactive_fcurve_py,
        compile_batch_commercial_product_renderer_py,
        compile_blender_25d_multiplane_and_cutout_rig_py,
        compile_commercial_85mm_turntable_studio_py,
        compile_exploded_3d_layer_stack_py,
        compile_mcp_json_scene_spec_to_bpy,
        compile_studio_hygiene_vram_and_headless_cli_py,
        compile_turnaround_and_expression_sheet_plan,
        compile_vfx_shadow_catcher_multilayer_exr_py,
        get_blender_node_tree_blueprint,
        route_blender_6pillar_studio_workflow,
    )
    mode = str(args.mode)
    if mode == "turnaround_plan":
        res = compile_turnaround_and_expression_sheet_plan(
            aspect_ratio=str(args.aspect_ratio),
            environment_brief=str(args.brief or "Sunlit stone heritage pathway beside water channel and palms"),
        )
    elif mode == "exploded_stack":
        res = compile_exploded_3d_layer_stack_py(
            duration_s=float(args.duration),
            fps=int(args.fps),
            aspect_ratio=str(args.aspect_ratio),
        )
    elif mode == "route_6pillar":
        res = route_blender_6pillar_studio_workflow(str(args.brief or "2.5D anime multi-plane parallax and cutout rig"))
    elif mode == "safety_audit":
        code_txt = Path(args.script_file).read_text(encoding="utf-8") if args.script_file else str(args.brief or "")
        res = audit_blender_bpy_script_safety(code_txt, solve_error_px=args.solve_error_px)
    elif mode == "batch_product":
        res = compile_batch_commercial_product_renderer_py(aspect_ratios=[str(args.aspect_ratio), "16:9", "1:1"])
    elif mode == "vfx_exr_compositor":
        solve_px = 0.28 if args.solve_error_px is None else float(args.solve_error_px)
        res = compile_vfx_shadow_catcher_multilayer_exr_py(solve_error_px=solve_px)
    elif mode == "audio_reactive_sync":
        res = compile_audio_sync_48khz_and_reactive_fcurve_py(fps=int(args.fps))
    elif mode == "turntable_85mm_studio":
        res = compile_commercial_85mm_turntable_studio_py(
            focal_mm=float(args.focal_mm),
            fps=int(args.fps),
            aspect_ratio=str(args.aspect_ratio),
        )
    elif mode == "studio_hygiene":
        res = compile_studio_hygiene_vram_and_headless_cli_py()
    elif mode == "mcp_scene_spec":
        spec_obj = json.loads(Path(args.spec_json).read_text(encoding="utf-8")) if args.spec_json else None
        res = compile_mcp_json_scene_spec_to_bpy(spec_obj)
    elif mode == "node_blueprint":
        res = get_blender_node_tree_blueprint(str(args.blueprint_id or "all"))
    else:
        res = compile_blender_25d_multiplane_and_cutout_rig_py(
            duration_s=float(args.duration),
            fps=int(args.fps),
            aspect_ratio=str(args.aspect_ratio),
        )
    if args.out_py and isinstance(res, dict) and res.get("bpy_script"):
        out_py = Path(args.out_py)
        out_py.parent.mkdir(parents=True, exist_ok=True)
        out_py.write_text(str(res["bpy_script"]), encoding="utf-8")
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    _write_optional_out(args.out, txt)
    print(txt)
    ok = bool(res.get("valid", res.get("passed", False)))
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(description="CineFlow governance linter (SFX governor, window guard, Flow continuity, 22-tool payloads & cultural audit).")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="lint a package JSON file")
    check.add_argument("package", help="path to the package/blueprint JSON")
    check.add_argument("--surface", default=None, help="flow | gemini-api (used only with --model)")
    check.add_argument("--model", default=None, help="e.g. omni-flash, veo-3.1-lite; enables the platform-profile check")
    check.add_argument("--handles", nargs="*", default=None, help="declared @PascalCase handles")
    check.add_argument("--windows", default=None, help="JSON list of stage windows (m/s/e or mode/start_s/end_s)")
    check.add_argument("--word-timestamps", default=None, help="JSON list of spoken-word timestamps in seconds")
    check.add_argument("--face-top-y", type=int, default=578, help="face top Y in px for 9:16 (default 578)")
    check.add_argument("--strict", action="store_true", help="treat warnings as failures")
    check.add_argument("--json", action="store_true", help="print the report as JSON")
    check.set_defaults(func=_cmd_check)

    sanitize = sub.add_parser("sanitize", help="sanitize a Google Flow video prompt")
    sanitize.add_argument("prompt", help="prompt text, or '-' to read stdin")
    sanitize.set_defaults(func=_cmd_sanitize)

    storyboard = sub.add_parser("storyboard", help="build the storyboard contact-sheet prompt")
    storyboard.add_argument("spec", help="path to the storyboard spec JSON")
    storyboard.set_defaults(func=_cmd_storyboard)

    tool_p = sub.add_parser("tool-payload", help="compile a prompt for any of the 22 creative/AI video tools")
    tool_p.add_argument("tool", help="tool_id from ECOSYSTEM_22_TOOLS_REGISTRY (e.g. hailuo_minimax, higgsfield, seedance, davinci_resolve)")
    tool_p.add_argument("prompt", help="visual action prompt")
    tool_p.add_argument("--camera", default="push_in", help="camera move preset (default: push_in)")
    tool_p.add_argument("--duration", type=int, default=8, help="duration in seconds (default: 8)")
    tool_p.add_argument("--handles", nargs="*", default=None, help="optional @PascalCase handles")
    tool_p.set_defaults(func=_cmd_tool_payload)

    cult = sub.add_parser("cultural-audit", help="audit Arabic dialect and Majlis/cultural etiquette")
    cult.add_argument("script", help="spoken Arabic script")
    cult.add_argument("visual_prompt", help="English visual prompt")
    cult.add_argument("--dialect", default="AUTO", help="target dialect code (default: AUTO)")
    cult.set_defaults(func=_cmd_cultural_audit)
    exp_nle = sub.add_parser("export-nle", help="export CapCut, FCPXML, EDL, Resolve, AE & Blender project bundles")
    exp_nle.add_argument("package", help="path to 06_package.json")
    exp_nle.add_argument("--output-dir", required=True, help="directory for exported NLE timelines")
    exp_nle.set_defaults(func=_cmd_export_nle)

    syn_t = sub.add_parser("synthesize-tool", help="build missing editing/montage tools on the spot")
    syn_t.add_argument("kind", choices=["browser_nle_studio", "standalone_ffmpeg_cutter", "procedural_sfx_pack", "manim_scientific_scene", "hyperframes_atelier_bundle"])
    syn_t.add_argument("--output-dir", required=True, help="output directory for synthesized tool")
    syn_t.add_argument("--package", default=None, help="optional 06_package.json")
    syn_t.set_defaults(func=_cmd_synthesize_tool)

    seams = sub.add_parser("validate-seams", help="validate HyperFrames Motion Doctrine ledger.json")
    seams.add_argument("ledger", help="path to ledger.json")
    seams.set_defaults(func=_cmd_validate_seams)

    preflight = sub.add_parser(
        "preflight-audit",
        help="run B Studio 21-25 preflight/post checks, 12%% phone cover guard & <29MB 2-pass calculator",
    )
    preflight.add_argument("--spec", default=None, help="optional JSON spec with windows, cuts, camera, color, cover")
    preflight.add_argument("--duration", type=float, default=45.0, help="video duration in seconds (default: 45)")
    preflight.add_argument("--max-mb", type=float, default=29.0, help="target max size in MB (default: 29)")
    preflight.set_defaults(func=_cmd_preflight_audit)

    flowmusic_p = sub.add_parser("flowmusic-prompt", help="compile a Flow Music (flowmusic.app) soundtrack or song prompt")
    flowmusic_p.add_argument("brief", help="video theme or musical brief")
    flowmusic_p.add_argument("--mode", default="instrumental_bed", choices=["instrumental_bed", "vocal_song", "beat_montage_track", "remix_extend"])
    flowmusic_p.add_argument("--genre", default="cinematic electronic")
    flowmusic_p.add_argument("--mood", default="uplifting, high-energy, polished")
    flowmusic_p.add_argument("--bpm", type=int, default=120)
    flowmusic_p.add_argument("--duration", type=int, default=60)
    flowmusic_p.add_argument("--key", default="D minor")
    flowmusic_p.add_argument("--lang", default="ar")
    flowmusic_p.add_argument("--lyrics", default=None)
    flowmusic_p.add_argument("--no-voiceover", action="store_true")
    flowmusic_p.set_defaults(func=_cmd_flowmusic_prompt)

    aistudio_p = sub.add_parser("aistudio-plan", help="compile a Google AI Studio (aistudio.google.com) TTS, Forensic QA, or multimodal workflow")
    aistudio_p.add_argument(
        "mode",
        choices=[
            "tts_single",
            "tts_multispeaker",
            "multimodal_video_analysis",
            "forensic_video_qa",
            "imagen_keyframe",
            "veo_prototype",
            "lyria_sketch",
            "genie_4_world",
            "script_json_studio",
        ],
    )
    aistudio_p.add_argument("text", help="spoken script or media prompt")
    aistudio_p.add_argument("--lang", default="ar")
    aistudio_p.add_argument("--dialect", default="Gulf Arabic")
    aistudio_p.add_argument("--voice-style", default="warm, confident, broadcast-clear narrator")
    aistudio_p.add_argument("--media", default=None)
    aistudio_p.set_defaults(func=_cmd_aistudio_plan)

    route_p = sub.add_parser("route-ecosystem", help="zero-collision orchestrator router across installed plugins, Google Flow, Flow Music & AI Studio")
    route_p.add_argument("intent", help="project request or creative brief")
    route_p.add_argument("--needs-flow", action="store_true")
    route_p.add_argument("--needs-music", action="store_true")
    route_p.add_argument("--needs-voiceover", action="store_true")
    route_p.set_defaults(func=_cmd_route_ecosystem)

    gflow_p = sub.add_parser("google-flow-plan", help="compile a sanitized Google Flow (flow.google.com) + flow-connector MCP video/image generation plan")
    gflow_p.add_argument("prompt", help="visual scene or keyframe prompt")
    gflow_p.add_argument(
        "--mode",
        default="flow-text-to-video",
        choices=[
            "flow-text-to-image",
            "flow-image-to-image",
            "flow-text-to-video",
            "flow-frame-to-video",
            "flow-ingredients-to-video",
            "flow-extend-video",
        ],
    )
    gflow_p.add_argument(
        "--model",
        default="omni-flash",
        choices=[
            "nano-banana-3",
            "nano-banana-2.1",
            "nano-banana-pro",
            "nano-banana-2",
            "nano-banana-2-lite",
            "omni-flash",
            "veo-3.1-lite",
            "veo-3.1-fast",
            "veo-3.1-quality",
        ],
    )
    gflow_p.add_argument("--aspect-ratio", default="9:16", choices=["9:16", "16:9", "1:1", "4:5", "3:4", "4:3"])
    gflow_p.add_argument("--duration", type=int, default=5)
    gflow_p.add_argument("--images", nargs="*", default=None)
    gflow_p.set_defaults(func=_cmd_google_flow_plan)

    col_p = sub.add_parser("audit-collisions", help="verify zero duplicate active skill names across global skills and plugins")
    col_p.add_argument("--config-root", default=None, help="optional config directory (defaults to ~/.gemini/config)")
    col_p.set_defaults(func=_cmd_audit_collisions)

    edl_p = sub.add_parser("plan-beat-edl", help="compile an energy-matched, scale-alternating beat-locked EDL")
    edl_p.add_argument("--spec", default=None, help="optional JSON spec with clips, beats_s, energy_wave")
    edl_p.add_argument("--bpm", type=float, default=120.0)
    edl_p.add_argument("--duration", type=float, default=24.0)
    edl_p.add_argument("--beat-stride", type=int, default=1)
    edl_p.add_argument("--lead-clip", default=None)
    edl_p.add_argument("--finish-style", default="clean_cut", choices=["clean_cut", "white_flash_montage", "overunder_960x1080"])
    edl_p.set_defaults(func=_cmd_plan_beat_edl)

    duck_p = sub.add_parser("ducking-envelope", help="compute non-pumping speech-lookahead music ducking envelope")
    duck_p.add_argument("--segments", default=None, help="optional JSON list of {start_s, end_s} speech segments")
    duck_p.add_argument("--music-db", type=float, default=-6.0)
    duck_p.add_argument("--duck-db", type=float, default=-12.0)
    duck_p.add_argument("--pause-bridge", type=float, default=0.85)
    duck_p.set_defaults(func=_cmd_ducking_envelope)

    cap_p = sub.add_parser("caption-audit", help="validate mobile/broadcast caption safe-width, CPS & UI safe zones")
    cap_p.add_argument("--cues", default=None, help="optional JSON list of {start_s, end_s, text} cues")
    cap_p.add_argument("--aspect-ratio", default="9:16", choices=["9:16", "16:9"])
    cap_p.add_argument("--font-px", type=int, default=68)
    cap_p.add_argument("--mode", default="sentence", choices=["sentence", "punchy_shortform"])
    cap_p.add_argument("--bottom-margin", type=int, default=430)
    cap_p.set_defaults(func=_cmd_caption_audit)

    hook_p = sub.add_parser("hooks-outliers", help="generate 22-archetype viral hooks, humanizer score & 3x-median outlier remakes")
    hook_p.add_argument("topic", help="video topic or core idea")
    hook_p.add_argument("--proof", default="3.4x watch-time lift", help="concrete proof metric or outcome")
    hook_p.add_argument("--lang", default="ar", help="ar or en")
    hook_p.add_argument("--script", default=None, help="optional draft script to run through anti-AI humanizer")
    hook_p.add_argument("--reels-json", default=None, help="optional JSON list of account reels for 3x median outlier ranking")
    hook_p.add_argument("--threshold-x", type=float, default=3.0)
    hook_p.set_defaults(func=_cmd_hooks_outliers)

    council_p = sub.add_parser("craft-council", help="run multi-specialist editing craft council, HyperFrames 5-seam law & 3D/rig blueprints")
    council_p.add_argument(
        "--specialist",
        default="all",
        choices=[
            "all",
            "shortform_strategist",
            "retention_editor",
            "trailer_editor",
            "seamless_loop",
            "podcast_and_review",
            "arabic_visual_polish",
            "hyperframes_5_seams",
            "threejs_gsap_manim_rig",
        ],
    )
    council_p.add_argument("--spec", default=None, help="optional project spec JSON")
    council_p.add_argument("--duration", type=float, default=48.0)
    council_p.add_argument("--bpm", type=float, default=120.0)
    council_p.set_defaults(func=_cmd_craft_council)

    font_p = sub.add_parser("font-pairing", help="recommend an optimal <=2-family Arabic + Latin font pairing from the 43-font (29 SIL OFL 1.1 + 14 optional local) vault")
    font_p.add_argument("brief", help="creative brief, genre, or visual style")
    font_p.add_argument("--design-school", default=None, help="optional design school id/name from the 50-school registry")
    font_p.set_defaults(func=_cmd_font_pairing)

    depth_p = sub.add_parser("depth-reel-plan", help="compile 3D Orbit, Behind-the-Person, Shape-Shift, Trial Reels, Song2MV, or Huashu Launch plans")
    depth_p.add_argument(
        "--mode",
        default="orbit_reel_3d",
        choices=[
            "orbit_reel_3d",
            "behind_the_person",
            "shape_shift_match_cut",
            "trial_reels_3x",
            "ranking_list_tier",
            "song2mv_code_mv",
            "huashu_launch_film",
        ],
    )
    depth_p.add_argument("--duration", type=float, default=30.0)
    depth_p.add_argument("--bpm", type=float, default=120.0)
    depth_p.add_argument("--cards", type=int, default=5)
    depth_p.set_defaults(func=_cmd_depth_reel_plan)

    feas_p = sub.add_parser(
        "shot-feasibility",
        help="GATE 1B hard pre-flight check for dialogue WPS overload & prop-physics Start->End Frames requirement BEFORE spending Flow credits",
    )
    feas_p.add_argument("--spec", default=None, help="optional JSON file with {duration_s, mode, dialogue_turns, physical_actions}")
    feas_p.add_argument("--duration", type=float, default=12.0, help="shot duration in seconds (default: 12)")
    feas_p.add_argument("--dialogue", default="", help="spoken dialogue line for quick CLI check")
    feas_p.add_argument("--window", default=None, help="speaking window 'start-end' in seconds, e.g. '2.0-9.5'")
    feas_p.add_argument("--actions", nargs="*", default=None, help="list of physical prop actions in this shot")
    feas_p.add_argument("--mode", default="ingredients", choices=["ingredients", "text", "frames", "extend"])
    feas_p.add_argument("--max-wps", type=float, default=2.0)
    feas_p.add_argument("--max-actions", type=int, default=2)
    feas_p.set_defaults(func=_cmd_shot_feasibility)

    for_p = sub.add_parser(
        "forensic-verdict",
        help="Zero-Flattery post-gen word-by-word phonetic & visual physics verdict gate BEFORE upscaling or delivery",
    )
    for_p.add_argument("spec", help="JSON file with {word_ledger: [...], visual_checks: {...}}")
    for_p.add_argument("--max-scale-drift", type=float, default=8.0)
    for_p.set_defaults(func=_cmd_forensic_verdict)

    ma_p = sub.add_parser(
        "multi-angle-plan",
        help="compile Google Flow Storyboard Studio + @Character Voice-Profile + Multi-Angle Camera & Maqam blueprint",
    )
    ma_p.add_argument("--title", default="CineFlow Multi-Angle Scene", help="project title")
    ma_p.add_argument("--spec", default=None, help="optional JSON spec with characters/props")
    ma_p.add_argument("--location", default="@MainLocation")
    ma_p.add_argument("--props", nargs="*", default=None)
    ma_p.add_argument("--duration", type=int, default=16)
    ma_p.add_argument("--maqam", default="Nahawand")
    ma_p.add_argument("--dialect", default="Gulf Arabic")
    ma_p.set_defaults(func=_cmd_multi_angle_plan)

    db_p = sub.add_parser(
        "director-blueprint",
        help="compile Master Google Flow Directorial JSON Blueprint (Storyboard Studio, Voice-Locked Ingredients + Silent Frames Insert, 180° Axis, Compound Moves & Simulation Physics)",
    )
    db_p.add_argument("--title", default="Artisan Studio Precision Sequence", help="project title")
    db_p.add_argument("--spec", default=None, help="optional JSON spec with characters and shots_spec")
    db_p.add_argument(
        "--location-lock",
        default="Sunlit artisan horology workshop: precision brass mechanism & calibration bench anchored on screen-left, warm oak drafting counter anchored on screen-right",
    )
    db_p.add_argument(
        "--lighting-lock",
        default="Motivated warm directional key light from screen-left skylight + soft overhead workshop fill light with cool subtle rim separation",
    )
    db_p.add_argument("--aspect-ratio", default="9:16", choices=["9:16", "16:9", "1:1"])
    db_p.add_argument(
        "--camera-profile",
        default="drama_anamorphic_warm",
        choices=["drama_anamorphic_warm", "crisp_action_macro", "shallow_portrait_isolation", "deep_spatial_establishing"],
    )
    db_p.add_argument("--dialect", default="Gulf Arabic")
    db_p.set_defaults(func=_cmd_director_blueprint)

    pc_p = sub.add_parser(
        "prompt-check",
        help="audit & surgically rewrite a Google Flow prompt against 7 empirical credit-wasting traps (scale superlatives, tripod literal draw, door pop-open, speech repeat tail, hero ref bleed)",
    )
    pc_p.add_argument("prompt", help="Google Flow / Omni 1.2 Flash prompt text")
    pc_p.add_argument("--duration", type=float, default=8.0)
    pc_p.add_argument("--spoken-words", type=int, default=None)
    pc_p.add_argument("--no-still", action="store_true", help="flag when Nano Banana 3 2K keyframe stills are not yet checked")
    pc_p.add_argument("--non-hero-shot", action="store_true", help="mark shot where primary hero character does NOT appear")
    pc_p.add_argument("--hero-sheet-attached", action="store_true", help="flag if hero sheet is attached")
    pc_p.set_defaults(func=_cmd_prompt_check)

    sa_p = sub.add_parser(
        "seam-audit",
        help="audit rendered clips for dark first frames, 2-6 frame AI tail snaps, cut-boundary RGB MAE, warm/cool R-B grade match & ghost xfade dissolves",
    )
    sa_p.add_argument("--clips", nargs="*", default=None, help="paths to rendered .mp4 clips")
    sa_p.add_argument("--spec", default=None, help="optional JSON spec for offline/unit-test frame series")
    sa_p.add_argument("--fps", type=float, default=24.0)
    sa_p.add_argument("--cross-dissolve-faces", action="store_true")
    sa_p.set_defaults(func=_cmd_seam_audit)

    mt_p = sub.add_parser(
        "cut-motion-takes",
        help="slice word-timestamped transcripts into 3-15s natural-pause Omni 1.2 Flash takes at exact silence midpoints",
    )
    mt_p.add_argument("words_json", help="JSON file with {words: [{word, start, end}, ...]}")
    mt_p.add_argument("--max-take", type=float, default=10.0)
    mt_p.add_argument("--min-take", type=float, default=2.0)
    mt_p.set_defaults(func=_cmd_cut_motion_takes)

    hp_p = sub.add_parser(
        "hybrid-pack",
        help="compile Commercial TVC (Fluid/Solid ASMR), MotionLock 3D Faceless White-Model, or Editorial Hybrid AI+SVG Explainer packs",
    )
    hp_p.add_argument(
        "--mode",
        default="fluid_asmr_tvc",
        choices=["fluid_asmr_tvc", "solid_pastry_flatlay_tvc", "motionlock_3d_whitemodel", "editorial_hybrid_svg_explainer"],
    )
    hp_p.add_argument("--subject", default="Artisanal iced latte splash")
    hp_p.add_argument("--duration", type=int, default=5)
    hp_p.add_argument("--aspect-ratio", default="9:16", choices=["9:16", "16:9", "1:1"])
    hp_p.set_defaults(func=_cmd_hybrid_pack)

    tl_p = sub.add_parser("typo-lint", help="run shaping-aware Arabic/RTL typography linter (12 rules)")
    tl_p.add_argument("--file", default=None, help="path to HTML/CSS/JSX/ASS/text file")
    tl_p.add_argument("--code", default=None, help="inline code/HTML/CSS snippet string")
    tl_p.add_argument("--context", default="auto", choices=["auto", "web", "video"])
    tl_p.add_argument("--json", action="store_true", help="emit structured JSON output")
    tl_p.set_defaults(func=_cmd_typo_lint)

    ds_p = sub.add_parser("director-style-route", help="route brief through the 4-layer Cognitive Video Director + 50 Design Schools + 70/20/10 Lock")
    ds_p.add_argument("brief", help="project brief or creative intent")
    ds_p.add_argument("--platform", default="9:16")
    ds_p.add_argument("--school", default=None, help="optional design school id or English name")
    ds_p.add_argument("--base-style", default=None, help="optional base visual style id")
    ds_p.add_argument("--pacing", default=None, help="optional editing pacing style id")
    ds_p.add_argument("--allow-conflict-override", action="store_true")
    ds_p.set_defaults(func=_cmd_director_style_route)

    ac_p = sub.add_parser("academic-plan", help="generate a Mayer-validated 16:9 or 9:16 school/university/research video plan")
    ac_p.add_argument(
        "--mode",
        default="graduation_capstone",
        choices=["school_presentation", "graduation_capstone", "research_explainer", "stem_formula_walkthrough"],
    )
    ac_p.add_argument("--format", default="16:9", choices=["16:9", "9:16"])
    ac_p.add_argument("--lang", default="ar", choices=["ar", "en"])
    ac_p.add_argument("--title", default=None)
    ac_p.add_argument("--duration", type=float, default=None)
    ac_p.add_argument("--out", default=None, help="optional output JSON file path")
    ac_p.set_defaults(func=_cmd_academic_plan)

    ps_p = sub.add_parser("privacy-scan", help="scan repository or directory for hardcoded user paths, desktop archives, or private identifiers")
    ps_p.add_argument("--root", default=None, help="root directory or file to scan (defaults to repo root)")
    ps_p.set_defaults(func=_cmd_privacy_scan)

    se_p = sub.add_parser("sync-ecosystem", help="materialize ecosystem SKILL.template.md -> SKILL.md and sync 54 open OFL fonts into ~/.gemini/config")
    se_p.add_argument("--target-config", default=None, help="target config root (defaults to ~/.gemini/config)")
    se_p.add_argument("--dry-run", action="store_true")
    se_p.set_defaults(func=_cmd_sync_ecosystem)

    as_p = sub.add_parser("audio-study", help="run pure-stdlib FFmpeg/Python DSP audio study on an existing audio/video file")
    as_p.add_argument("audio", help="input audio/video file (.wav, .mp3, .m4a, .flac, .mp4)")
    as_p.add_argument("--transcript", default=None, help="optional .srt, .lrc, or .txt transcript")
    as_p.add_argument("--out", default=None, help="optional output JSON path")
    as_p.set_defaults(func=_cmd_audio_study)

    a2v_p = sub.add_parser("audio-to-video", help="classify existing audio across 7 genres and render an unwarped-audio 16:9 / 9:16 cinematic montage")
    a2v_p.add_argument("audio", help="input audio/video file (.wav, .mp3, .m4a, .flac, .mp4)")
    a2v_p.add_argument("--genre", default="auto", help="auto or explicit genre ID")
    a2v_p.add_argument("--formats", nargs="+", default=["9:16"], choices=["16:9", "9:16"])
    a2v_p.add_argument("--media-clips", nargs="+", default=None, help="optional local images/videos for Track A mode")
    a2v_p.add_argument("--transcript", default=None, help="optional .srt, .lrc, or .txt transcript")
    a2v_p.add_argument("--design-school", default=None, help="optional Design School override")
    a2v_p.add_argument("--brief", default="", help="optional title or creative brief")
    a2v_p.add_argument("--fonts-dir", default=None, help="optional Arabic Studio fonts directory")
    a2v_p.add_argument("--preserve-raw-gain", action="store_true", help="keep raw audio gain untouched")
    a2v_p.add_argument("--normalize-voice", action="store_true", help="apply linear-only voice normalization")
    a2v_p.add_argument("--ai-clips", type=int, default=0, help="optional paid AI clip count (default 0)")
    a2v_p.add_argument("--resolution", default="720p", choices=["360p", "720p"])
    a2v_p.add_argument("--gate-1b-approved", action="store_true", help="explicit GATE 1B approval")
    a2v_p.add_argument("--gate-2-approved", action="store_true", help="explicit GATE 2 bulk-sweep (>15 paid clips) spending approval")
    a2v_p.add_argument("--ai-prompt", default=None, help="optional custom generative AI prompt for GATE 1B lint")
    a2v_p.add_argument("--fps", type=int, default=30, help="target output frame rate (default 30)")
    a2v_p.add_argument("--keyframes", action="store_true", help="extract Start/Mid/Climax/End audit PNGs")
    a2v_p.add_argument("--video-theme", default="auto", help="Unified Director Theme Pack ID or auto")
    a2v_p.add_argument("--vfx-intensity", default="cinematic", choices=["none", "subtle", "cinematic", "intense"])
    a2v_p.add_argument("--transition-tier", default="auto", choices=["auto", "tier1", "tier2", "tier3"])
    a2v_p.add_argument("--overlay-engine", default="rgba", choices=["rgba", "ass"])
    a2v_p.add_argument("--archetype", default="auto", help="Video archetype (auto or explicit archetype ID)")
    a2v_p.add_argument(
        "--director-mode",
        default="dual_pre_and_post",
        choices=["dual_pre_and_post", "pre_production_prompts_only", "post_production_grading_only", "manual_shot_override"],
    )
    a2v_p.add_argument("--shots-override", default=None, help="Optional JSON string or path overriding per-shot arc directives")
    a2v_p.add_argument("--out-dir", default=None, help="output directory")
    a2v_p.set_defaults(func=_cmd_audio_to_video)

    sl_p = sub.add_parser("story-lighting-arc", help="compile a Story, Camera & Lighting Arc across 8 video archetypes and 4 modes")
    sl_p.add_argument("--archetype", default="short_film_narrative")
    sl_p.add_argument("--duration", type=float, default=36.0)
    sl_p.add_argument("--shots", type=int, default=None)
    sl_p.add_argument("--mode", default="dual_pre_and_post", choices=["dual_pre_and_post", "pre_production_prompts_only", "post_production_grading_only", "manual_shot_override"])
    sl_p.add_argument("--theme", default="auto")
    sl_p.add_argument("--brief", default="")
    sl_p.set_defaults(func=_cmd_story_lighting_arc)

    tv_p = sub.add_parser("theme-vfx-plan", help="resolve a Unified Director Theme Pack and plan 3-Tier Cinematic Transitions")
    tv_p.add_argument("--theme", default="auto")
    tv_p.add_argument("--genre", default="")
    tv_p.add_argument("--archetype", default="")
    tv_p.add_argument("--cuts", type=int, default=8)
    tv_p.add_argument("--transition-tier", default="auto", choices=["auto", "tier1", "tier2", "tier3"])
    tv_p.set_defaults(func=_cmd_theme_vfx_plan)

    ss_p = sub.add_parser("spatial-sound-plan", help="plan 48kHz 3-layer spatial sound design with sacred non-musical lock and vocal pocket EQ")
    ss_p.add_argument("--genre", default="spoken_word_or_general")
    ss_p.add_argument("--duration", type=float, default=36.0)
    ss_p.add_argument("--seams", nargs="*", default=[])
    ss_p.add_argument("--peaks", nargs="*", default=[])
    ss_p.set_defaults(func=_cmd_spatial_sound_plan)

    lut_p = sub.add_parser("export-theme-lut", help="generate a standards-compliant 33x33x33 3D .cube LUT for any Director Theme Pack")
    lut_p.add_argument("--theme", default="obsidian_amber_sanctuary")
    lut_p.add_argument("--size", type=int, default=33)
    lut_p.add_argument("--intensity", type=float, default=1.0)
    lut_p.add_argument("--out", required=True)
    lut_p.set_defaults(func=_cmd_export_theme_lut)

    fs_p = sub.add_parser("footage-scan", help="scan and 6-signal score a folder/list of raw videos, photos, audio, and story notes")
    fs_p.add_argument("--input-dir", default=None)
    fs_p.add_argument("--inputs", nargs="*", default=None)
    fs_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    fs_p.add_argument("--story-text", default="")
    fs_p.add_argument("--brief", default="")
    fs_p.add_argument("--transcript", default=None)
    fs_p.add_argument("--out", default=None)
    fs_p.set_defaults(func=_cmd_footage_scan)

    omp_p = sub.add_parser("omni-montage-plan", help="compile human-editor concept, hook, A/B-roll J/L-cut EDL, stickers & Trinity gap bundle")
    omp_p.add_argument("--input-dir", default=None)
    omp_p.add_argument("--inputs", nargs="*", default=None)
    omp_p.add_argument("--profile", default="auto", choices=["auto", "event_recap", "street_interview", "marketing_promo", "vlog_creator", "talking_head_pro", "story_cinema"])
    omp_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    omp_p.add_argument("--target-duration", type=float, default=None)
    omp_p.add_argument("--story-text", default="")
    omp_p.add_argument("--brief", default="")
    omp_p.add_argument("--transcript", default=None)
    omp_p.add_argument("--theme", default="auto")
    omp_p.add_argument("--out", default=None)
    omp_p.set_defaults(func=_cmd_omni_montage_plan)

    omr_p = sub.add_parser("omni-montage-render", help="render end-to-end mastered MP4 + SRT + Creative Trinity Gap Bundle from raw footage/story")
    omr_p.add_argument("--input-dir", default=None)
    omr_p.add_argument("--inputs", nargs="*", default=None)
    omr_p.add_argument("--profile", default="auto", choices=["auto", "event_recap", "street_interview", "marketing_promo", "vlog_creator", "talking_head_pro", "story_cinema"])
    omr_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    omr_p.add_argument("--target-duration", type=float, default=None)
    omr_p.add_argument("--story-text", default="")
    omr_p.add_argument("--brief", default="")
    omr_p.add_argument("--transcript", default=None)
    omr_p.add_argument("--voiceover", default=None)
    omr_p.add_argument("--music", default=None)
    omr_p.add_argument("--no-auto-music", action="store_true")
    omr_p.add_argument("--theme", default="auto")
    omr_p.add_argument("--vfx-intensity", default="subtle", choices=["none", "subtle", "cinematic", "intense"])
    omr_p.add_argument("--export-nle", action="store_true")
    omr_p.add_argument("--keyframes", action="store_true")
    omr_p.add_argument("--out-dir", required=True)
    omr_p.set_defaults(func=_cmd_omni_montage_render)

    rst_p = sub.add_parser("render-stickers", help="batch-render 32-bit RGBA vector stickers, callouts & dual-speaker tags")
    rst_p.add_argument("--stickers-json", required=True)
    rst_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    rst_p.add_argument("--out-dir", required=True)
    rst_p.set_defaults(func=_cmd_render_stickers)

    aq_p = sub.add_parser("arsenal-query", help="query the 400-tool programmatic encyclopedia (100 text boxes, 100 VFX, 100 beat-sync, 100 transitions) and compose a 3-layer stack")
    aq_p.add_argument("--domain", default="all", choices=["all", "text_boxes", "vfx_filters", "beat_sync_fx", "transitions"])
    aq_p.add_argument("--category", default="")
    aq_p.add_argument("--stage", default="")
    aq_p.add_argument("--keyword", default="")
    aq_p.add_argument("--stack-slot", default="")
    aq_p.add_argument("--top-15", action="store_true")
    aq_p.add_argument("--limit", type=int, default=20)
    aq_p.add_argument("--out", default=None)
    aq_p.set_defaults(func=_cmd_arsenal_query)

    abp_p = sub.add_parser("arsenal-15s-blueprint", help="generate a frame-accurate 15s beat-synced timeline blueprint (80%+ clean cuts, 3-stage beat arc, 3-layer VFX stack)")
    abp_p.add_argument("--genre", default="reels_promo", choices=["reels_promo", "commercial_tvc", "explainer_vox", "vlog_travel", "street_interview", "gaming_edm_amv"])
    abp_p.add_argument("--bpm", type=int, default=None)
    abp_p.add_argument("--duration", type=float, default=15.0)
    abp_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    abp_p.add_argument("--out", default=None)
    abp_p.set_defaults(func=_cmd_arsenal_15s_blueprint)

    sw_p = sub.add_parser("scaffold-workspace", help="scaffold the 4-pillar pre-edit project workspace folders and starter 15s beat blueprint")
    sw_p.add_argument("--out-dir", required=True)
    sw_p.add_argument("--project-name", default="video_edit_project")
    sw_p.add_argument("--genre", default="reels_promo", choices=["reels_promo", "commercial_tvc", "explainer_vox", "vlog_travel", "street_interview", "gaming_edm_amv"])
    sw_p.add_argument("--bpm", type=int, default=120)
    sw_p.set_defaults(func=_cmd_scaffold_workspace)

    tmr_p = sub.add_parser("typo-mood-route", help="plan semiotic kinetic video typography (No Center-Slab Law, lower_pocket_halo + HyperFrames CSS) or audit cues")
    tmr_p.add_argument("brief", nargs="?", default="", help="creative brief for semiotic font & motion routing")
    tmr_p.add_argument("--genre", default="auto")
    tmr_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    tmr_p.add_argument("--shots", type=int, default=12)
    tmr_p.add_argument("--hook-text", default="")
    tmr_p.add_argument("--audit-json", default=None, help="optional subtitle events JSON file to audit for center-slab occlusion")
    tmr_p.add_argument("--backing-mode", default="lower_pocket_halo")
    tmr_p.add_argument("--caption-font", default="Tajawal")
    tmr_p.add_argument("--hook-font", default="Marhey")
    tmr_p.add_argument("--out", default=None)
    tmr_p.set_defaults(func=_cmd_typo_mood_route)

    acl_p = sub.add_parser("anti-cliche-lint", help="audit creator dialect energy & 54 banned promo clichés across 15 Arab dialects (or build an interactive blueprint)")
    acl_p.add_argument("script", help="spoken script text (or topic when --blueprint is set)")
    acl_p.add_argument("--dialect", default="AUTO")
    acl_p.add_argument("--content-type", default="event_reel")
    acl_p.add_argument("--blueprint", action="store_true")
    acl_p.add_argument("--duration", type=float, default=35.0)
    acl_p.add_argument("--out", default=None)
    acl_p.set_defaults(func=_cmd_anti_cliche_lint)

    hns_p = sub.add_parser("harvest-nat-sound", help="classify per-clip diegetic audio into 4 buckets (Never Blindly Mute 100%) and plan Nat-Sound Pop windows")
    hns_p.add_argument("--input-dir", default=None)
    hns_p.add_argument("--inputs", nargs="*", default=None)
    hns_p.add_argument("--workers", type=int, default=4)
    hns_p.add_argument("--sample-s", type=float, default=5.0)
    hns_p.add_argument("--whisper-probe", action="store_true")
    hns_p.add_argument("--transcript-json", default=None)
    hns_p.add_argument("--out", default=None)
    hns_p.set_defaults(func=_cmd_harvest_nat_sound)

    otr_p = sub.add_parser("open-tools-route", help="route across the complete 21-tool (22 entries) free/open-source Antigravity video editing arsenal & yt-dlp reference analyzer")
    otr_p.add_argument("goal", nargs="?", default="", help="editing, motion, NLE export, or transcription goal")
    otr_p.add_argument("--category", default="all")
    otr_p.add_argument("--local-only", action="store_true")
    otr_p.add_argument("--limit", type=int, default=8)
    otr_p.add_argument("--validate", action="store_true")
    otr_p.add_argument("--ytdlp-url", default=None)
    otr_p.add_argument("--ref-out-dir", default="out/ref_study")
    otr_p.add_argument("--out", default=None)
    otr_p.set_defaults(func=_cmd_open_tools_route)

    acs_p = sub.add_parser("audio-caption-sync", help="force-align verbatim spoken words to audio waveform (<=50ms MAE, 0% silence linger) or audit existing cues")
    acs_p.add_argument("--audio", required=True, help="Path to voiceover audio WAV/MP3/MP4")
    acs_p.add_argument("--script", default="", help="Spoken script text (or path to UTF-8 text file)")
    acs_p.add_argument("--whisper-json", default=None, help="Optional offline Whisper word-timestamp JSON")
    acs_p.add_argument("--audit-cues", default=None, help="Optional existing cues JSON file to audit against audio")
    acs_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    acs_p.add_argument("--min-words", type=int, default=2)
    acs_p.add_argument("--max-words", type=int, default=4)
    acs_p.add_argument("--max-onset-mae-ms", type=float, default=55.0)
    acs_p.add_argument("--out", default=None)
    acs_p.set_defaults(func=_cmd_audio_caption_sync)

    vpr_p = sub.add_parser("voice-patch-resync", help="surgically patch a VO line with spectral/RMS match, 20ms qsin crossfade & 6-track OTIO/SRT/JSON ripple")
    vpr_p.add_argument("--original-vo", required=True)
    vpr_p.add_argument("--patched-line", required=True)
    vpr_p.add_argument("--patch-start", type=float, required=True)
    vpr_p.add_argument("--patch-end", type=float, required=True)
    vpr_p.add_argument("--out-vo", default=None)
    vpr_p.add_argument("--crossfade-ms", type=float, default=20.0)
    vpr_p.add_argument("--min-stretch-ratio", type=float, default=0.95)
    vpr_p.add_argument("--max-stretch-ratio", type=float, default=1.08)
    vpr_p.add_argument("--entry-modality", default="idea_or_script_first")
    vpr_p.add_argument("--srt", default=None)
    vpr_p.add_argument("--package-json", default=None)
    vpr_p.add_argument("--otio", default=None)
    vpr_p.add_argument("--out-srt", default=None)
    vpr_p.add_argument("--out-package-json", default=None)
    vpr_p.add_argument("--out-otio", default=None)
    vpr_p.add_argument("--no-time-stretch", action="store_true")
    vpr_p.add_argument("--out", default=None)
    vpr_p.set_defaults(func=_cmd_voice_patch_resync)

    ds_p = sub.add_parser("design-sheet", help="synthesize Stage-3 Living Video Design Sheet v3.0, 4 PNG Style Frames, HTML board & Creative Trinity bundle")
    ds_p.add_argument("--project-name", default="Living_Video_Design_Sheet_v3")
    ds_p.add_argument("--input-dir", default=None)
    ds_p.add_argument("--inputs", nargs="*", default=None)
    ds_p.add_argument("--brief", default="")
    ds_p.add_argument("--script", default="")
    ds_p.add_argument("--format", default="9:16", choices=["9:16", "16:9", "4:5", "1:1"])
    ds_p.add_argument("--archetype", default="auto")
    ds_p.add_argument("--fps", type=int, default=30)
    ds_p.add_argument("--duration", type=float, default=30.0)
    ds_p.add_argument("--broadcast", action="store_true")
    ds_p.add_argument("--custom-sheet-json", default=None, help="Optional attached custom Design Sheet JSON spec (Case A supremacy)")
    ds_p.add_argument("--style-id", default=None, help="Optional 27-style taxonomy visual style ID (breaks dark-pill monotony in Case B)")
    ds_p.add_argument("--secondary-style", default=None, help="Optional compatible secondary visual style accent ID")
    ds_p.add_argument("--editing-style", default=None, help="Optional video-exclusive editing engine ID (hyperlapse_timelapse, match_cut, speed_ramping, faceless_broll_montage)")
    ds_p.add_argument("--genre", default="cultural_event_coverage", help="Project genre for I5 firewall validation")
    ds_p.add_argument("--require-approval", action="store_true", help="Case B: pause at AWAITING_USER_APPROVAL before Stage 4 until approved")
    ds_p.add_argument("--approved", action="store_true", help="Mark bespoke Design Sheet explicitly approved by user")
    ds_p.add_argument("--render-style-frames", action="store_true")
    ds_p.add_argument("--out-dir", default=None)
    ds_p.add_argument("--out", default=None)
    ds_p.set_defaults(func=_cmd_design_sheet)

    pt_p = sub.add_parser("pipeline-tracker", help="create or advance the 5-stage production pipeline tracker enforcing Stage-3 Look-Dev lock")
    pt_p.add_argument("--project-dir", default=None)
    pt_p.add_argument("--tracker-json", default=None)
    pt_p.add_argument("--project-name", default="CineFlow_Project")
    pt_p.add_argument(
        "--advance-stage",
        default=None,
        choices=[
            "1_Pre_Production",
            "2_Production",
            "3_Living_Design_Sheet_and_Look_Dev",
            "4_Post_Production",
            "5_Forensic_QC_and_Final_Delivery",
        ],
    )
    pt_p.add_argument("--lock-design-sheet", action="store_true")
    pt_p.add_argument("--approved", action="store_true", help="Record explicit user approval unlocking Stage-3 gate")
    pt_p.add_argument("--out", default=None)
    pt_p.set_defaults(func=_cmd_pipeline_tracker)

    dsq_p = sub.add_parser("design-sheet-qc", help="run the Pre-Export 10-Point Forensic QC Gate on a Living Video Design Sheet")
    dsq_p.add_argument("--design-sheet", required=True)
    dsq_p.add_argument("--style-frames-dir", default=None)
    dsq_p.add_argument("--master-mp4", default=None)
    dsq_p.add_argument("--measured-lufs", type=float, default=None)
    dsq_p.add_argument("--measured-dbtp", type=float, default=None)
    dsq_p.add_argument("--broadcast", action="store_true")
    dsq_p.add_argument("--out", default=None)
    dsq_p.set_defaults(func=_cmd_design_sheet_qc)

    rs_p = sub.add_parser("reverse-style", help="reverse-engineer a reference video into style_bible.json + Stage-3 reference_style_dna")
    rs_p.add_argument("--video", default=None, help="optional reference video path")
    rs_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5", "1:1"])
    rs_p.add_argument("--brief", default="")
    rs_p.add_argument("--out", default=None)
    rs_p.set_defaults(func=_cmd_reverse_style)

    les_p = sub.add_parser("learn-editor-style", help="learn persistent editor_taste_profile.json from draft vs final NLE/XML/OTIO/CapCut handoffs")
    les_p.add_argument("--mode", default="diff-handoff", choices=["diff-handoff", "checkpoint"])
    les_p.add_argument("--ours", default=None, help="draft timeline path (FCP7 XML, FCPXML, OTIO, CapCut JSON, or .prproj)")
    les_p.add_argument("--final", default=None, help="final editor timeline path")
    les_p.add_argument("--profile", default=None, help="existing or output editor_taste_profile.json path")
    les_p.add_argument("--out", default=None)
    les_p.set_defaults(func=_cmd_learn_editor_style)

    lap_p = sub.add_parser("logo-animate-plan", help="extract Arabic/SVG logo skeleton (Zhang-Suen + RTL Dijkstra) & plan L01-L17 + 6 NB3 mockups")
    lap_p.add_argument("--svg", default=None, help="SVG file path or raw SVG markup")
    lap_p.add_argument("--style", default="L02_arabic_calligraphic_handwriting")
    lap_p.add_argument("--alpha", action="store_true", help="include ProRes 4444 / VP9 transparent alpha stinger specs")
    lap_p.add_argument("--format", dest="target_format", default="16:9", choices=["9:16", "16:9", "4:5", "1:1"])
    lap_p.add_argument("--fps", type=int, default=60)
    lap_p.add_argument("--out", default=None)
    lap_p.set_defaults(func=_cmd_logo_animate_plan)

    asr_p = sub.add_parser("art-style-route", help="route brief across 18 visual/editorial cloud art styles and activate route_20 real-UI demo director")
    asr_p.add_argument("--brief", default="", help="creative brief")
    asr_p.add_argument("--art-style", default="auto")
    asr_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5", "1:1"])
    asr_p.add_argument("--ui-captures-json", default=None)
    asr_p.add_argument("--out", default=None)
    asr_p.set_defaults(func=_cmd_art_style_route)

    hsa_p = sub.add_parser("human-story-audit", help="run 7-detector bilingual Anti-AI-Tells, SUCKS (0-100), Sticky Sentences & Invisible Threads")
    hsa_p.add_argument("--script", required=True, help="script text or UTF-8 text file path")
    hsa_p.add_argument("--language", default="auto")
    hsa_p.add_argument("--dialect", default="AUTO")
    hsa_p.add_argument("--threads-dir", default=None, help="optional directory of .txt/.md source notes for Invisible Threads")
    hsa_p.add_argument("--out", default=None)
    hsa_p.set_defaults(func=_cmd_human_story_audit)

    rha_p = sub.add_parser("retention-hook-audit", help="mine Gold-Marker Cold-Open, score Arabic HookScore, retention curve & 20-pt Title+Thumbnail pair")
    rha_p.add_argument("--transcript", default=None, help="optional SRT/JSON transcript file or raw text")
    rha_p.add_argument("--hook", default="")
    rha_p.add_argument("--title", default="")
    rha_p.add_argument("--thumb-text", default="")
    rha_p.add_argument("--duration", type=float, default=45.0)
    rha_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5", "1:1"])
    rha_p.add_argument("--out", default=None)
    rha_p.set_defaults(func=_cmd_retention_hook_audit)

    fac_p = sub.add_parser("foley-and-choreography", help="compile 12-corpus choreography, 22-template contract & 42-event peak_ms-aligned tactile foley")
    fac_p.add_argument("--template", default="cf_explainer_reel")
    fac_p.add_argument("--choreography", default="whole_word_arabic_kinetic")
    fac_p.add_argument("--density", default="balanced", choices=["none", "minimal", "balanced", "editorial", "punchy"])
    fac_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5", "1:1"])
    fac_p.add_argument("--fps", type=int, default=30)
    fac_p.add_argument("--events-json", default=None)
    fac_p.add_argument("--sacred", action="store_true")
    fac_p.add_argument("--out", default=None)
    fac_p.set_defaults(func=_cmd_foley_and_choreography)

    mca_p = sub.add_parser("motion-craft-audit", help="run post-render MP4 motion_audit, PCM clip verifier, RULE #3 anti-fallback & P0/P1/P2 craft_gate")
    mca_p.add_argument("--video", default=None, help="optional master MP4 path")
    mca_p.add_argument("--plan", default=None, help="optional montage/package JSON path")
    mca_p.add_argument("--fps", type=int, default=30)
    mca_p.add_argument("--out", default=None)
    mca_p.set_defaults(func=_cmd_motion_craft_audit)

    sac_p = sub.add_parser("soviet-and-cut-plan", help="compile Soviet 5-level/Kuleshov sequence, Murch weighted tie-breaker, 9-cut physics & zero-drift BPM grid")
    sac_p.add_argument("--mode", default="metric", choices=["kuleshov", "metric", "rhythmic", "tonal", "intellectual", "overtonal"])
    sac_p.add_argument("--cut-type", default="cut_on_action", choices=["hard_flow", "cut_on_action", "jump_cut", "match_cut", "smash_cut", "axial_progression", "cutaway_insert", "j_cut", "l_cut"])
    sac_p.add_argument("--bpm", type=float, default=120.0)
    sac_p.add_argument("--fps", type=int, default=30)
    sac_p.add_argument("--duration", type=float, default=30.0)
    sac_p.add_argument("--shots", type=int, default=7)
    sac_p.add_argument("--subdivision", default="eighth", choices=["bar", "half", "quarter", "eighth", "sixteenth"])
    sac_p.add_argument("--angle-delta", type=float, default=35.0)
    sac_p.add_argument("--out", default=None)
    sac_p.set_defaults(func=_cmd_soviet_and_cut_plan)

    ets_p = sub.add_parser("eyetrace-and-speedramp", help="audit spatial Eye-Trace (x,y) continuity across fast cuts and build 400-800% cross-cut peak speed-ramp filter")
    ets_p.add_argument("--points-json", default=None, help="optional JSON list of shots with focal_point_xy and duration_s")
    ets_p.add_argument("--clips", nargs="*", default=None, help="optional video clips for FFmpeg centroid extraction")
    ets_p.add_argument("--fps", type=int, default=30)
    ets_p.add_argument("--ramp-frames", type=int, default=8)
    ets_p.add_argument("--peak-speed", type=float, default=6.0)
    ets_p.add_argument("--out", default=None)
    ets_p.set_defaults(func=_cmd_eyetrace_and_speedramp)

    cap_p = sub.add_parser("collage-and-aesthetic-plan", help="plan V1-V7 multi-layer collage (5 archetypes) and compile visual aesthetic/strict retro profile")
    cap_p.add_argument("--archetype", default="grid_asymmetric_split", choices=["grid_asymmetric_split", "editorial_cutout_2_5d", "physical_stop_motion", "mixed_media_cohesion", "abstract_kinetic_blend"])
    cap_p.add_argument("--aesthetic", default="kinetic_typography_hero", choices=["kinetic_typography_hero", "minimalist_editorial", "ui_screen_centric_vox", "retro_super8_16mm", "retro_vhs_hi8", "rotoscope_scribble_12fps", "parallax_3d_projection"])
    cap_p.add_argument("--sentence", default="تحويل كل إطار إلى قرار بصري حاسم")
    cap_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5"])
    cap_p.add_argument("--fps", type=int, default=30)
    cap_p.add_argument("--out", default=None)
    cap_p.set_defaults(func=_cmd_collage_and_aesthetic_plan)

    ams_p = sub.add_parser("ai-montage-spec", help="compile or validate a standardized AI JSON Montage Specification with Asset-Scarcity routing")
    ams_p.add_argument("--title", default="Editorial Montage Project")
    ams_p.add_argument("--project-type", default="short_performance_ad")
    ams_p.add_argument("--platform", default="instagram_reels")
    ams_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5"])
    ams_p.add_argument("--assets", default="full_video_and_vo", choices=["full_video_and_vo", "audio_or_script_only", "static_photos_only", "single_static_talking_head"])
    ams_p.add_argument("--duration", type=float, default=30.0)
    ams_p.add_argument("--bpm", type=float, default=120.0)
    ams_p.add_argument("--fps", type=int, default=30)
    ams_p.add_argument("--validate", default=None, help="existing AI JSON Montage Spec file to validate")
    ams_p.add_argument("--out", default=None)
    ams_p.set_defaults(func=_cmd_ai_montage_spec)

    f12_p = sub.add_parser("forensic-12point-qa", help="execute cut-aware 12-Point Forensic Pre/Post-Render Montage QA gate")
    f12_p.add_argument("--spec", default=None, help="AI JSON Montage Spec or montage_plan.json path")
    f12_p.add_argument("--video", default=None, help="optional rendered MP4 path")
    f12_p.add_argument("--lufs", type=float, default=None)
    f12_p.add_argument("--dbtp", type=float, default=None)
    f12_p.add_argument("--fps", type=int, default=30)
    f12_p.add_argument("--out", default=None)
    f12_p.set_defaults(func=_cmd_forensic_12point_qa)

    air_p = sub.add_parser(
        "assets-index-route",
        help="route 4-modality Adaptive Standby Studio plan (I1..I9 zero-conflict firewall), bidirectional Project_Assets index, Uiverse/Pro-Editor vaults & safe NVENC probe",
    )
    air_p.add_argument("--modality", default="raw_footage_folder", choices=["audio_first", "raw_footage_folder", "idea_or_script_first", "ai_generative_cinema"])
    air_p.add_argument(
        "--genre",
        default="cultural_event_coverage",
        choices=[
            "sacred_elegy_or_khutbah",
            "narrative_cinema_drama",
            "academic_stem_capstone",
            "cultural_event_coverage",
            "commercial_product_tvc",
            "tech_saas_real_ui_launch",
            "documentary_interview_podcast",
            "knowledge_metaphor_reel",
        ],
    )
    air_p.add_argument("--sheet-mode", default="bespoke_ai_sheet_case_b", choices=["attached_client_sheet_case_a", "bespoke_ai_sheet_case_b", "domain_locked_preset"])
    air_p.add_argument("--delivery", default="9:16_master_mp4", choices=["9:16_master_mp4", "16:9_master_mp4", "6track_otio_nle_handoff", "dual_mp4_plus_10nle"])
    air_p.add_argument("--project-dir", default=None)
    air_p.add_argument("--layout", default="auto", choices=["auto", "four_pillar", "project_assets_v2"])
    air_p.add_argument("--component", default=None)
    air_p.add_argument("--archetype", default=None)
    air_p.add_argument("--shape-text", default=None)
    air_p.add_argument("--music-policy", default="standard", choices=["standard", "vocal_or_no_music_only"])
    air_p.add_argument("--has-user-fonts", action="store_true")
    air_p.add_argument("--has-pricing", action="store_true")
    air_p.add_argument("--paid-clips", type=int, default=4)
    air_p.add_argument("--probe-encoder", action="store_true")
    air_p.add_argument("--dry-run-probe", action="store_true")
    air_p.add_argument("--out", default=None)
    air_p.set_defaults(func=_cmd_assets_index_route)

    str_p = sub.add_parser(
        "style-taxonomy-route",
        help="route 27-style 5-category 4D Visual & Editing Taxonomy (graphic materiality + motion/FPS + Vault fonts + peak_ms Foley/Lyria 4) with top-3 contrasting directions and zero-conflict firewall",
    )
    str_p.add_argument("--brief", default="")
    str_p.add_argument("--style-id", default="auto")
    str_p.add_argument("--secondary-style", default=None)
    str_p.add_argument("--editing-style", default="auto")
    str_p.add_argument("--genre", default="cultural_event_coverage")
    str_p.add_argument("--sheet-mode", default="bespoke_ai_sheet_case_b", choices=["attached_client_sheet_case_a", "bespoke_ai_sheet_case_b", "domain_locked_preset"])
    str_p.add_argument("--recommend-top-3", action="store_true")
    str_p.add_argument("--list-category", default=None, help="List styles in one category or 'all'")
    str_p.add_argument("--out", default=None)
    str_p.set_defaults(func=_cmd_style_taxonomy_route)

    tmc_p = sub.add_parser(
        "tactile-motion-craft",
        help="route tactile 2-layer Paper-World collage, 48 whole-layer HarfBuzz Arabic canvas moves, 6 deterministic seek(t) grammars, CDP sRGB->BT.709 args & Dual-Pass Post-Mix ASR Intelligibility QA",
    )
    tmc_p.add_argument("--brief", default="")
    tmc_p.add_argument("--grammar", default="auto")
    tmc_p.add_argument("--moves", nargs="*", default=None)
    tmc_p.add_argument("--list-family", default=None, help="List Arabic canvas moves by family (kinetic, mask, fx, shape, or 'all')")
    tmc_p.add_argument("--list-grammars", action="store_true")
    tmc_p.add_argument("--genre", default="cultural_event_coverage")
    tmc_p.add_argument("--sheet-mode", default="bespoke_ai_sheet_case_b", choices=["attached_client_sheet_case_a", "bespoke_ai_sheet_case_b", "domain_locked_preset"])
    tmc_p.add_argument("--format", dest="target_format", default="9:16", choices=["9:16", "16:9", "4:5", "1:1"])
    tmc_p.add_argument("--fps", type=int, default=30)
    tmc_p.add_argument("--raw-asr", default=None)
    tmc_p.add_argument("--mixed-asr", default=None)
    tmc_p.add_argument("--min-asr-ratio", type=float, default=0.60)
    tmc_p.add_argument("--bt709-args", action="store_true")
    tmc_p.add_argument("--out", default=None)
    tmc_p.set_defaults(func=_cmd_tactile_motion_craft)

    ada_p = sub.add_parser(
        "art-director-audit",
        help="run v23.0.0 Autonomous Art Director 4-step self-critique, Anti-Dark-Box law, Strict Dialect Purity Lock, 4-Stem onset sync & filtergraph dry-run prover",
    )
    ada_p.add_argument("--dialect", default="CLASSICAL_FUSHA")
    ada_p.add_argument("--script", default="")
    ada_p.add_argument("--tts-text", default="")
    ada_p.add_argument("--visible-entities", nargs="*", default=None)
    ada_p.add_argument("--forbidden-entities", nargs="*", default=None)
    ada_p.add_argument("--dark-boxes", type=int, default=0)
    ada_p.add_argument("--chaotic-scenes", type=int, default=0)
    ada_p.add_argument("--min-font-px", type=int, default=74)
    ada_p.add_argument("--max-words", type=int, default=3)
    ada_p.add_argument("--hook-beat-s", type=float, default=3.5)
    ada_p.add_argument("--move-families", type=int, default=4)
    ada_p.add_argument("--intensity", type=int, default=4)
    ada_p.add_argument("--genre", default="cultural_event_coverage")
    ada_p.add_argument("--sheet-mode", default="bespoke_ai_sheet_case_b", choices=["attached_client_sheet_case_a", "bespoke_ai_sheet_case_b", "domain_locked_preset"])
    ada_p.add_argument("--unapproved-case-b", action="store_true")
    ada_p.add_argument("--filtergraph", default="")
    ada_p.add_argument("--beat-grid", default="")
    ada_p.add_argument("--edl-json", default=None)
    ada_p.add_argument("--words-json", default=None)
    ada_p.add_argument("--hardcoded-badges", type=int, default=0)
    ada_p.add_argument("--hud-over-signage", type=int, default=0)
    ada_p.add_argument("--split-bus-spec", action="store_true")
    ada_p.add_argument("--out", default=None)
    ada_p.set_defaults(func=_cmd_art_director_audit)

    tr_p = sub.add_parser(
        "transitions-100-and-craft",
        help="run v23.0.0 100-Transition x 4-Axis compiler, 85-Skill Pro Craft Matrix, Constant-Power Spatial Pan, VBR/4K Delivery Matrix & 18-App Rust ArtCraft router",
    )
    tr_p.add_argument("--transition", default="whip_pan_lr")
    tr_p.add_argument("--direction", default="rtl")
    tr_p.add_argument("--easing", default="expo_in_out")
    tr_p.add_argument("--optical", default="none")
    tr_p.add_argument("--backend", default="auto")
    tr_p.add_argument("--fps", type=int, default=30)
    tr_p.add_argument("--craft-domain", default="all")
    tr_p.add_argument("--craft-query", default="")
    tr_p.add_argument("--stage", default=None)
    tr_p.add_argument("--delivery-platform", default=None, choices=["reels_9_16", "youtube_16_9_4k", "broadcast_master"])
    tr_p.add_argument("--pan-x", type=float, default=None)
    tr_p.add_argument("--out", default=None)
    tr_p.set_defaults(func=_cmd_transitions_100_and_craft)

    aw_p = sub.add_parser("acoustic-worldize-foley", help="run v23.0.0 Acoustic Worldizing (FFmpeg afir RIR/ITD/ISO-9613-1) & physical 48kHz foley synthesis")
    aw_p.add_argument("--space", default="stone_courtyard")
    aw_p.add_argument("--distance", type=float, default=1.8)
    aw_p.add_argument("--azimuth", type=float, default=0.0)
    aw_p.add_argument("--occlusion", default="none")
    aw_p.add_argument("--foley-id", default="wax_stamp_thump")
    aw_p.add_argument("--out-wav", default=None)
    aw_p.add_argument("--out", default=None)
    aw_p.set_defaults(func=_cmd_acoustic_worldize_foley)

    sv_p = sub.add_parser("semantic-vector-motif", help="run v23.0.0 Semantic Vector Motif SVG/RoughJS/Qalam generator & cubic Bezier Lottie morph")
    sv_p.add_argument("--concept", default="transformation")
    sv_p.add_argument("--to-concept", default="harmony")
    sv_p.add_argument("--style", default="qalam_calligraphic", choices=["clean_editorial", "rough_sketch", "qalam_calligraphic"])
    sv_p.add_argument("--script", default="")
    sv_p.add_argument("--out-svg", default=None)
    sv_p.add_argument("--out", default=None)
    sv_p.set_defaults(func=_cmd_semantic_vector_motif)

    ad_p = sub.add_parser("auteur-dramaturgy", help="run v23.0.0 Auteur Dramaturgy (Kishotenketsu, Chion Counterpoint & Lens Psychology)")
    ad_p.add_argument("--topic", default="Human craft and memory")
    ad_p.add_argument("--mode", default="kishotenketsu", choices=["kishotenketsu", "counterpoint", "lens"])
    ad_p.add_argument("--emotion", default="epic_awe_insignificance")
    ad_p.add_argument("--duration", type=float, default=60.0)
    ad_p.add_argument("--out", default=None)
    ad_p.set_defaults(func=_cmd_auteur_dramaturgy)

    tl_p = sub.add_parser("transhuman-lateral-pitch", help="run v23.0.0 Koestler Bisociation, De Bono PO, Top-3 Cliche Ban, 3-Tier Pitches & Genie 4 Portal Choreography")
    tl_p.add_argument("--brief", default="Architectural memory across generations")
    tl_p.add_argument("--matrix-b", default="horology")
    tl_p.add_argument("--po-op", default="reversal")
    tl_p.add_argument("--portal-template", default="macro_to_cosmic_scale_morph")
    tl_p.add_argument("--candidate-pitch", default="")
    tl_p.add_argument("--out", default=None)
    tl_p.set_defaults(func=_cmd_transhuman_lateral_pitch)

    fj_p = sub.add_parser("festival-jury-gate", help="run v23.0.0 Post-Render Festival Jury & ITPRA Goosebump Gate (Gate J)")
    fj_p.add_argument("--scores-json", default=None)
    fj_p.add_argument("--min-score-fill", type=float, default=8.2)
    fj_p.add_argument("--tech-failed", action="store_true")
    fj_p.add_argument("--out", default=None)
    fj_p.set_defaults(func=_cmd_festival_jury_gate)

    bl_p = sub.add_parser(
        "blender-25d-studio",
        help="run v23.0.0 Blender 5.1+/5.3+ 2.5D/3D Studio (12 modes: 2.5D Rig, Exploded Stack, VFX EXR 5.x, Batch Product, Audio 48kHz, 85mm Turntable, Hygiene, MCP JSON, 6 Node Blueprints & B1..B7 Auditor)",
    )
    bl_p.add_argument(
        "--mode",
        default="25d_rig",
        choices=[
            "25d_rig",
            "exploded_stack",
            "turnaround_plan",
            "route_6pillar",
            "safety_audit",
            "batch_product",
            "vfx_exr_compositor",
            "audio_reactive_sync",
            "turntable_85mm_studio",
            "studio_hygiene",
            "mcp_scene_spec",
            "node_blueprint",
        ],
    )
    bl_p.add_argument("--brief", default="")
    bl_p.add_argument("--script-file", default=None)
    bl_p.add_argument("--blueprint-id", default="all")
    bl_p.add_argument("--focal-mm", type=float, default=85.0)
    bl_p.add_argument("--solve-error-px", type=float, default=None)
    bl_p.add_argument("--spec-json", default=None)
    bl_p.add_argument("--aspect-ratio", default="9:16", choices=["9:16", "16:9", "1:1", "4:5"])
    bl_p.add_argument("--duration", type=float, default=5.0)
    bl_p.add_argument("--fps", type=int, default=30)
    bl_p.add_argument("--out-py", default=None)
    bl_p.add_argument("--out", default=None)
    bl_p.set_defaults(func=_cmd_blender_25d_studio)

    cs_p = sub.add_parser(
        "cinema-anti-slideshow-audit",
        help="run v23.0.0 Mode Separation, Best-Tool-First, Stunt Combat Variants, Gate M Speech Lock, F2L Continuity Guard, Anti-minterpolate & Two-Stage Gate S",
    )
    cs_p.add_argument("--mode", default="cinema_action", choices=["cinema_action", "explainer_motion"])
    cs_p.add_argument("--brief", default="")
    cs_p.add_argument("--raw-clips", nargs="*", default=[])
    cs_p.add_argument("--edl-json", default=None)
    cs_p.add_argument("--overlay-file", default=None)
    cs_p.add_argument("--combat-prompt", default="")
    cs_p.add_argument(
        "--speech-mode",
        default="offscreen_narrator",
        choices=["offscreen_narrator", "mos_silent_action", "onscreen_character_dialogue"],
    )
    cs_p.add_argument("--filtergraph", default="")
    cs_p.add_argument("--f2l-pair", nargs=2, default=None, metavar=("START_IMG", "END_IMG"))
    cs_p.add_argument("--out", default=None)
    cs_p.set_defaults(func=_cmd_cinema_anti_slideshow_audit)

    cvd_p = sub.add_parser(
        "cinema-vfx-direct",
        help="run v23.0.0 8-Pillar Omni-Cinema (3D, 2D/Anime, Hyper-Real, Theatrical, 12-VFX, Sci-Fi, Mythological & Epic) 6-Department Bible, GATE-1B shots, relational scale sanitizer & 10-Point Genius Audit",
    )
    cvd_p.add_argument("--mode", default="plan", choices=["plan", "shots", "list", "sanitize", "audit"])
    cvd_p.add_argument("--brief", default="")
    cvd_p.add_argument("--category", default="all", choices=["all", "pillars", "vfx"])
    cvd_p.add_argument("--medium", default="auto")
    cvd_p.add_argument("--genre", default="auto")
    cvd_p.add_argument("--vfx-trick", default="auto")
    cvd_p.add_argument("--pillar", default="auteur_theatrical_cinema")
    cvd_p.add_argument("--aspect-ratio", default="2.39:1", choices=["2.39:1", "16:9", "9:16", "4:5", "1:1"])
    cvd_p.add_argument("--duration", type=float, default=45.0)
    cvd_p.add_argument("--shots", type=int, default=6)
    cvd_p.add_argument("--dialect", default="CLASSICAL_FUSHA")
    cvd_p.add_argument("--hero", default="@HeroProtagonist")
    cvd_p.add_argument("--location", default="@PrimaryWorldSet")
    cvd_p.add_argument("--wan22-fallback", action="store_true")
    cvd_p.add_argument("--vram-gb", type=float, default=12.0)
    cvd_p.add_argument("--plan-json", default=None)
    cvd_p.add_argument("--out", default=None)
    cvd_p.set_defaults(func=_cmd_cinema_vfx_direct)

    sm_p = sub.add_parser(
        "smart-montage",
        help="run v23.0.0 Smart Human Montage: GCC-PHAT/NCC multicam sync, 4-tier Active-Speaker Kalman 9:16 reframe & Live Video Web NLE",
    )
    sm_p.add_argument("--action", default="multicam", choices=["multicam", "smart-reframe", "live-nle"])
    sm_p.add_argument("--inputs", nargs="+", default=[])
    sm_p.add_argument("--sync-method", default="hybrid", choices=["hybrid", "gcc_phat", "onset_ncc"])
    sm_p.add_argument("--transcript-json", default=None)
    sm_p.add_argument("--aspect-ratio", default="9:16")
    sm_p.add_argument("--out-dir", default="out/smart_montage")
    sm_p.set_defaults(func=_cmd_smart_montage)

    fc3d_p = sub.add_parser(
        "feature-cinema-3d",
        help="run v23.0.0 bilingual Fountain, 180/eyeline continuity, 2.5D Z-Depth/Light-Wrap, in-frame corner-pin, shot color-match & Blender 5.3 EXR",
    )
    fc3d_p.add_argument(
        "--action",
        default="fountain",
        choices=["fountain", "zdepth-vfx", "planar-pin", "track-corner-pin", "color-match", "eyeline-continuity", "matchmove-exr"],
    )
    fc3d_p.add_argument("--script-file", default=None)
    fc3d_p.add_argument("--video", default=None)
    fc3d_p.add_argument("--source", default=None)
    fc3d_p.add_argument("--reference", default=None)
    fc3d_p.add_argument("--shots-json", default=None)
    fc3d_p.add_argument("--aspect-ratio", default="2.39:1")
    fc3d_p.add_argument("--fps", type=int, default=24)
    fc3d_p.add_argument("--depth-threshold", type=int, default=148)
    fc3d_p.add_argument("--corners-json", default=None)
    fc3d_p.add_argument("--hud-text", default="")
    fc3d_p.add_argument("--solve-error-px", type=float, default=0.22)
    fc3d_p.add_argument("--out-edl", default=None)
    fc3d_p.add_argument("--out", default=None)
    fc3d_p.set_defaults(func=_cmd_feature_cinema_3d)

    ap_p = sub.add_parser(
        "autopilot",
        help="run v23.0.0 Stage-3-Gated Showrunner Autopilot & RULE #2 Multimodal Forensic Loop",
    )
    ap_p.add_argument("--mode", default="run", choices=["run", "forensic-loop"])
    ap_p.add_argument("--brief", default="")
    ap_p.add_argument("--media", default="")
    ap_p.add_argument("--id", default="autopilot_prod_01")
    ap_p.add_argument("--out", default="./projects")
    ap_p.add_argument("--profile", default="auto")
    ap_p.add_argument("--aspect-ratio", default="auto")
    ap_p.add_argument("--duration", type=float, default=15.0)
    ap_p.add_argument("--dialect", default="CLASSICAL_FUSHA")
    ap_p.add_argument("--stage3-approved", action="store_true")
    ap_p.add_argument("--render-previz-animatic", action="store_true")
    ap_p.add_argument("--offline", action="store_true")
    ap_p.set_defaults(func=_cmd_autopilot)
    return parser


def _cmd_cinema_anti_slideshow_audit(args: argparse.Namespace) -> int:
    """CLI handler for v23.0.0 Mode Separation, Gate M Speech Lock, F2L Continuity & Two-Stage Gate S."""
    from autonomous_art_director_and_dialect_lock import (
        build_combat_stunt_prompt_variants,
        prove_filtergraph_dry_run,
        route_character_dialogue_and_lipsync_plan,
        route_production_mode_and_best_tool,
    )
    from collage_25d_aesthetics_and_12point_qa_engine import (
        audit_post_master_cinema_clean_frame,
        audit_raw_clip_pre_vfx_optical_flow,
    )
    from comfyui_video_bridge import audit_f2l_keyframe_spatial_continuity

    routing = route_production_mode_and_best_tool(
        args.brief or ("cinematic action short film" if args.mode == "cinema_action" else "explainer reel"),
        explicit_mode=args.mode,
    )
    speech_plan = route_character_dialogue_and_lipsync_plan(args.speech_mode)
    fg_audit = (
        prove_filtergraph_dry_run(args.filtergraph, production_mode=args.mode)
        if args.filtergraph
        else None
    )
    f2l_audit = (
        audit_f2l_keyframe_spatial_continuity(args.f2l_pair[0], args.f2l_pair[1])
        if args.f2l_pair
        else None
    )
    s1_results = [audit_raw_clip_pre_vfx_optical_flow(c) for c in (args.raw_clips or [])]
    s2_result = None
    if args.edl_json or args.overlay_file:
        edl_raw = _load_json(args.edl_json) if args.edl_json else []
        segs = edl_raw.get("segments", edl_raw.get("blocks", edl_raw)) if isinstance(edl_raw, dict) else edl_raw
        ov_txt = Path(args.overlay_file).read_text(encoding="utf-8") if args.overlay_file else ""
        s2_result = audit_post_master_cinema_clean_frame(
            segs if isinstance(segs, list) else [],
            overlay_source=ov_txt,
            mode=args.mode,
            pre_vfx_audits=s1_results if s1_results else None,
            filtergraph_source=args.filtergraph,
        )
    combat_res = build_combat_stunt_prompt_variants(args.combat_prompt) if args.combat_prompt else None
    all_passed = (
        all(r.get("passed") for r in s1_results)
        and (s2_result is None or bool(s2_result.get("passed")))
        and (fg_audit is None or bool(fg_audit.get("passed")))
        and (f2l_audit is None or bool(f2l_audit.get("passed")))
    )
    payload = {
        "mode_routing": routing,
        "speech_mode_plan": speech_plan,
        "filtergraph_audit": fg_audit,
        "f2l_continuity_audit": f2l_audit,
        "stage_s1_pre_vfx_raw_clips": s1_results,
        "stage_s2_post_master_clean_frame": s2_result,
        "combat_stunt_variants": combat_res,
        "passed": all_passed,
    }
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0 if all_passed else 1


def _cmd_cinema_vfx_direct(args: argparse.Namespace) -> int:
    """CLI handler for v23.0.0 8-Pillar Omni-Cinema & 12-VFX Optical Illusions Director."""
    from omni_cinema_vfx_and_genre_director import (
        audit_cinema_vfx_and_epic_plan,
        compile_cinema_shot_breakdown,
        list_cinema_pillars_and_vfx_tricks,
        route_omni_cinema_production,
        translate_scale_and_optics_for_flow,
    )

    mode = str(args.mode)
    if mode == "list":
        res = list_cinema_pillars_and_vfx_tricks(str(args.category))
        ok = True
    elif mode == "shots":
        res = compile_cinema_shot_breakdown(
            str(args.brief or "Epic theatrical cinema sequence"),
            shot_count=int(args.shots),
            medium=str(args.medium),
            genre=str(args.genre),
            vfx_trick=str(args.vfx_trick),
            aspect_ratio=str(args.aspect_ratio),
            duration_s=float(args.duration),
            dialect=str(args.dialect),
            hero_handle=str(args.hero),
            location_handle=str(args.location),
        )
        ok = bool(res.get("valid", False))
    elif mode == "sanitize":
        res = translate_scale_and_optics_for_flow(
            str(args.brief or ""),
            pillar_id=str(args.pillar),
            aspect_ratio=str(args.aspect_ratio),
        )
        ok = True
    elif mode == "audit" and args.plan_json:
        loaded = json.loads(Path(args.plan_json).read_text(encoding="utf-8"))
        res = audit_cinema_vfx_and_epic_plan(loaded)
        ok = bool(res.get("valid", False))
    else:
        res = route_omni_cinema_production(
            str(args.brief or "Epic theatrical cinema sequence"),
            medium=str(args.medium),
            genre=str(args.genre),
            vfx_trick=str(args.vfx_trick),
            aspect_ratio=str(args.aspect_ratio),
            duration_s=float(args.duration),
            dialect=str(args.dialect),
            use_local_wan22_fallback=bool(args.wan22_fallback),
            vram_gb=float(args.vram_gb),
        )
        ok = bool(res.get("valid", False))

    out_txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(out_txt, encoding="utf-8")
    print(out_txt)
    return 0 if ok else 1


def _cmd_smart_montage(args: argparse.Namespace) -> int:
    """CLI handler for v23.0.0 Smart Human Montage, Multicam Sync, Kalman 9:16 Reframe & Live NLE."""
    import smart_human_montage_and_live_nle as shm

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    action = str(args.action)
    if action == "multicam":
        sync_res = shm.sync_multicam_audio_waveforms(list(args.inputs), sync_method=str(args.sync_method))
        res = shm.compile_multicam_auto_director_edl(sync_res, aspect_ratio=str(args.aspect_ratio))
    elif action == "smart-reframe":
        vid = args.inputs[0] if args.inputs else ""
        res = shm.track_subject_and_smooth_9x16_reframe(vid)
    else:
        vid = args.inputs[0] if args.inputs else ""
        words = json.loads(Path(args.transcript_json).read_text(encoding="utf-8")) if args.transcript_json else []
        res = shm.build_live_video_web_nle_studio(
            out_dir,
            video_sources=[vid] if vid else None,
            words=words if isinstance(words, list) else [],
            aspect_ratio=str(args.aspect_ratio),
        )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if bool(res.get("valid", True)) else 1


def _cmd_feature_cinema_3d(args: argparse.Namespace) -> int:
    """CLI handler for v23.0.0 Feature-Film Continuity, 2.5D Z-Depth/Planar VFX & Blender 5.3 Matchmove EXR."""
    import feature_film_3d_compositor_and_blender_bridge as ff3d

    action = str(args.action)
    if action == "fountain":
        txt = Path(args.script_file).read_text(encoding="utf-8") if args.script_file else ""
        parsed = ff3d.parse_fountain_screenplay(
            txt,
            default_aspect_ratio=str(args.aspect_ratio),
            target_fps=int(args.fps),
        )
        res = ff3d.compile_feature_stripboard_and_animatic(parsed)
        if args.out_edl:
            Path(args.out_edl).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out_edl).write_text(json.dumps(res.get("edl_02_shotlist", res), ensure_ascii=False, indent=2), encoding="utf-8")
    elif action == "zdepth-vfx":
        res = ff3d.compile_zdepth_occlusion_and_lightwrap_filtergraph(
            aspect_ratio=str(args.aspect_ratio),
            fps=int(args.fps),
            depth_threshold=int(args.depth_threshold),
        )
    elif action == "planar-pin":
        corners = json.loads(args.corners_json) if args.corners_json else {
            "top_left": [320, 220], "top_right": [920, 205], "bottom_left": [305, 625], "bottom_right": [940, 610],
        }
        res = ff3d.compile_planar_corner_pin_hud_filtergraph(
            corners,
            aspect_ratio=str(args.aspect_ratio),
            fps=int(args.fps),
            hud_label_text=str(args.hud_text),
        )
    elif action == "track-corner-pin":
        corners = json.loads(args.corners_json) if args.corners_json else {
            "top_left": [320, 220], "top_right": [920, 205], "bottom_left": [305, 625], "bottom_right": [940, 610],
        }
        trk = ff3d.track_planar_quad_optical_flow(str(args.video or ""), corners)
        comp = ff3d.compile_planar_corner_pin_hud_filtergraph(
            corners, corner_keyframes=trk.get("corner_keyframes"), aspect_ratio=str(args.aspect_ratio), fps=int(args.fps), hud_label_text=str(args.hud_text),
        )
        res = {"valid": bool(trk.get("valid") and comp.get("valid")), "tracking": trk, "compositor": comp}
    elif action == "color-match":
        src_arg = json.loads(args.source) if (args.source and args.source.strip().startswith("{")) else (args.source or {"r_mean": 90.0, "g_mean": 95.0, "b_mean": 110.0})
        ref_arg = json.loads(args.reference) if (args.reference and args.reference.strip().startswith("{")) else (args.reference or {"r_mean": 120.0, "g_mean": 112.0, "b_mean": 100.0})
        res = ff3d.compute_shot_color_match_filter(src_arg, ref_arg, aspect_ratio=str(args.aspect_ratio))
    elif action == "eyeline-continuity":
        raw_sh = args.shots_json or "[]"
        p_sh = Path(raw_sh)
        shots_arr = json.loads(p_sh.read_text(encoding="utf-8") if p_sh.is_file() else raw_sh)
        res = ff3d.audit_eyeline_and_action_match_continuity(shots_arr)
        res["valid"] = res["passed"]
    else:
        res = ff3d.compile_blender53_matchmove_and_exr_bridge(
            aspect_ratio=str(args.aspect_ratio),
            fps=int(args.fps),
            solve_error_px=float(args.solve_error_px),
        )
    out_txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(out_txt, encoding="utf-8")
    print(out_txt)
    return 0 if bool(res.get("valid", True)) else 1


def _cmd_autopilot(args: argparse.Namespace) -> int:
    """CLI handler for v23.0.0 Stage-3-Gated Showrunner Autopilot & RULE #2 Multimodal Forensic Loop."""
    import autopilot_pipeline as ap_mod

    if args.mode == "forensic-loop":
        res = ap_mod.run_multimodal_forensic_loop(
            args.media,
            use_gemini_api=not args.offline,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if bool(res.get("passed")) else 1

    res = ap_mod.run_showrunner_autopilot(
        args.brief or "Cinematic film brief",
        args.out,
        project_id=args.id,
        profile=args.profile,
        aspect_ratio=args.aspect_ratio,
        duration_s=args.duration,
        dialect=args.dialect,
        stage3_approved=args.stage3_approved,
        render_previz_animatic=args.render_previz_animatic,
        use_gemini_forensic_api=not args.offline,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if bool(res.get("valid")) else 1


def main(argv: Optional[List[str]] = None) -> None:
    """CLI entry point."""
    args = build_parser().parse_args(argv)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
