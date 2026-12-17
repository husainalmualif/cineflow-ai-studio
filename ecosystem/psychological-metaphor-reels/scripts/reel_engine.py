#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified CLI Orchestrator for `psychological-metaphor-reels` v2.1.0:
- `plan`: Generate validated 4-act domain production blueprint JSON.
- `estimate-gate2`: Enforce GATE 1B shot feasibility + GATE 2 Omni 1.2 Flash credit estimate.
- `build-demo`: Render 0-credit procedural motion + safe-zone ASS/SRT + energetic music + synced SFX + EBU R128 master MP4.
- `audit`: Run automated QA checks (leak scan, font vault, RTL shaping, MP4 verification, 0.65x phoneme slicer).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_reel  # noqa: E402
from domain_catalog import (  # noqa: E402
    DOMAIN_IDS,
    SAFE_ZONE_SPEC,
    compute_diacritic_ratio,
    estimate_omni_gate2_credits,
    get_domain,
    validate_domain_font_budget,
)
from motion_layers import normalize_local_clip, render_procedural_motion_video  # noqa: E402
from safe_zone_ass import audit_ass_safe_zone, build_ass_and_srt  # noqa: E402
from sfx_and_audio_master import build_domain_audio_master  # noqa: E402


def build_domain_blueprint(domain_id: str, *, duration_s: Optional[float] = None) -> Dict[str, Any]:
    """Assemble a complete 4-act reel blueprint from the domain catalog."""
    dom = get_domain(domain_id)
    ok_budget, budget_errs = validate_domain_font_budget(dom)
    if not ok_budget:
        raise ValueError(f"Domain {domain_id!r} failed validation: {'; '.join(budget_errs)}")

    orig_total = float(dom["acts"][-1]["time_range_s"][1])
    target_dur = float(duration_s) if duration_s is not None else orig_total
    scale = target_dur / max(1.0, orig_total)

    subtitle_events: List[Dict[str, Any]] = []
    sfx_cues: List[Dict[str, Any]] = []
    act_diacritics: List[Dict[str, Any]] = []

    for act in dom["acts"]:
        a0 = float(act["time_range_s"][0]) * scale
        a1 = float(act["time_range_s"][1]) * scale
        act_span = max(0.25, a1 - a0)
        bursts = list(act.get("display_bursts", []))

        sfx_cues.append({"sfx": act["sfx_cue"], "time_s": round(a0, 3), "gain": 0.85})
        if act["act"] == 1 and bursts:
            # Hook headline stays in Hook zone [276, 560], with an accent burst in Caption zone on beat 2
            pad = min(0.06, act_span * 0.06)
            if len(bursts) > 1 and act_span >= 0.40:
                split_t = a0 + act_span * 0.60
                subtitle_events.append({
                    "text": bursts[0],
                    "start_s": round(a0 + pad, 3),
                    "end_s": round(split_t - pad * 0.4, 3),
                    "zone": "hook",
                    "highlight": False,
                })
                subtitle_events.append({
                    "text": bursts[1],
                    "start_s": round(split_t + pad * 0.4, 3),
                    "end_s": round(a1 - pad, 3),
                    "zone": "caption",
                    "highlight": True,
                })
            else:
                subtitle_events.append({
                    "text": bursts[0],
                    "start_s": round(a0 + pad, 3),
                    "end_s": round(a1 - pad, 3),
                    "zone": "hook",
                    "highlight": False,
                })
        else:
            # Distribute bursts cleanly across Act 2..4 in Caption zone
            slot = act_span / max(1, len(bursts))
            pad = min(0.04, slot * 0.08)
            for b_i, b_txt in enumerate(bursts):
                bs = a0 + b_i * slot + pad
                be = a0 + (b_i + 1) * slot - pad
                if be <= bs + 0.05:
                    be = bs + max(0.08, slot * 0.7)
                subtitle_events.append({
                    "text": b_txt,
                    "start_s": round(bs, 3),
                    "end_s": round(be, 3),
                    "zone": "caption",
                    "highlight": (b_i == len(bursts) - 1),
                })
                if b_i > 0:
                    sfx_cues.append({
                        "sfx": dom["sfx_triggers"].get("cut", "whoosh_fast"),
                        "time_s": round(bs, 3),
                        "gain": 0.68,
                    })

        act_diacritics.append({
            "act": act["act"],
            "diacritic_ratio": compute_diacritic_ratio(act["tts_text"]),
        })

    return {
        "version": "2.1.0",
        "domain": dom,
        "duration_s": round(target_dur, 3),
        "safe_zone_spec": SAFE_ZONE_SPEC,
        "subtitle_events": subtitle_events,
        "sfx_cues": sfx_cues,
        "act_diacritic_ratios": act_diacritics,
    }


def cmd_plan(args: argparse.Namespace) -> int:
    """CLI handler for `plan`: generate and optionally save a 4-act domain blueprint."""
    bp = build_domain_blueprint(args.domain, duration_s=args.duration)
    payload = json.dumps(bp, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(payload, encoding="utf-8")
    print(payload)
    return 0


def cmd_estimate_gate2(args: argparse.Namespace) -> int:
    """CLI handler for `estimate-gate2`: run GATE 1B feasibility and GATE 2 credit quote."""
    if args.shots_json:
        shots = json.loads(Path(args.shots_json).read_text(encoding="utf-8"))
        if isinstance(shots, dict) and "shots" in shots:
            shots = shots["shots"]
    else:
        dom = get_domain(args.domain or "technology")
        shots = []
        for idx, act in enumerate(dom["acts"], start=1):
            dur = min(10.0, max(5.0, round(act["time_range_s"][1] - act["time_range_s"][0])))
            shots.append({
                "shot_index": idx,
                "duration_s": dur,
                "spoken_text": act["tts_text"][:45],
                "prop_actions": 1,
                "visual_prompt": f"{dom['visual_theme']}, clean uncluttered composition",
                "mode": "dialogue",
            })

    report = estimate_omni_gate2_credits(
        shots,
        resolution=args.resolution,
        upscale_720p=bool(args.upscale_720p),
    )
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(payload, encoding="utf-8")
    print(payload)
    return 0


def cmd_build_demo(args: argparse.Namespace) -> int:
    """CLI handler for `build-demo`: render a 0-credit procedural + audio + ASS demo reel MP4."""
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    duration_s = float(args.duration)
    bp = build_domain_blueprint(args.domain, duration_s=duration_s)
    (out_dir / "demo_blueprint.json").write_text(json.dumps(bp, ensure_ascii=False, indent=2), encoding="utf-8")

    ass_path = out_dir / "captions.ass"
    srt_path = out_dir / "captions.srt"
    sub_res = build_ass_and_srt(
        bp["subtitle_events"],
        domain_id=args.domain,
        fonts_dir=args.fonts_dir,
        ass_out=ass_path,
        srt_out=srt_path,
    )

    ass_audit = audit_ass_safe_zone(ass_path, fonts_dir=args.fonts_dir)
    if not ass_audit["passed"]:
        raise RuntimeError(f"ASS safe-zone pixel audit failed: {ass_audit['violations']}")

    audio_wav = out_dir / "audio_master.wav"
    audio_res = build_domain_audio_master(
        args.domain,
        duration_s=duration_s,
        out_wav=audio_wav,
        sfx_cues=bp["sfx_cues"],
        vo_wav=args.vo,
    )

    final_mp4 = out_dir / "demo_master_1080p.mp4"
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        video_only = tmp / "video_only.mp4"

        if args.clips:
            # Track A: Normalize provided local short clips and composite focal/cover reel with ASS
            norm_clips: List[Path] = []
            clip_dur = max(1.4, min(2.6, duration_s / len(args.clips)))
            for idx, clip_p in enumerate(args.clips, start=1):
                nc = tmp / f"clip_{idx:02d}.mp4"
                normalize_local_clip(
                    clip_p,
                    nc,
                    target_duration_s=clip_dur,
                    target_fps=int(args.fps or bp["domain"]["fps"]),
                    placement="cover",
                    strip_audio=True,
                )
                norm_clips.append(nc)
            concat_txt = tmp / "concat.txt"
            concat_txt.write_text(
                "\n".join(f"file '{p.as_posix()}'" for p in norm_clips) + "\n",
                encoding="utf-8",
            )
            from domain_catalog import resolve_fonts_dir
            from safe_zone_ass import ff_filter_escape
            vdir = resolve_fonts_dir(args.fonts_dir)
            vf = f"ass=filename='{ff_filter_escape(ass_path)}':fontsdir='{ff_filter_escape(vdir)}',format=yuv420p"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-stream_loop",
                    "-1",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(concat_txt),
                    "-t",
                    f"{duration_s:.3f}",
                    "-vf",
                    vf,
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
                    str(video_only),
                ],
                check=True,
                timeout=120,
            )
            video_res: Dict[str, Any] = {"track": "Track_A_Local_Clips", "clip_count": len(norm_clips)}
        else:
            video_res = render_procedural_motion_video(
                args.domain,
                duration_s=duration_s,
                out_mp4=video_only,
                fps=args.fps,
                ass_path=ass_path,
                fonts_dir=args.fonts_dir,
                debug_safe_zone=bool(args.debug_safe_zone),
            )

        # Mux video + mastered EBU R128 48kHz audio -> AAC 192k 48kHz MP4
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(video_only),
                "-i",
                str(audio_wav),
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
                "-shortest",
                "-movflags",
                "+faststart",
                str(final_mp4),
            ],
            check=True,
            timeout=90,
        )

    mp4_audit = audit_reel.verify_mp4(final_mp4, ass_path=ass_path, fonts_dir=args.fonts_dir)
    report = {
        "passed": bool(mp4_audit["passed"] and ass_audit["passed"]),
        "domain_id": args.domain,
        "out_dir": str(out_dir),
        "mp4_path": str(final_mp4),
        "ass_path": str(ass_path),
        "srt_path": str(srt_path),
        "audio_master_wav": str(audio_wav),
        "subtitles": {"event_count": sub_res["event_count"], "warnings": sub_res["warnings"]},
        "ass_audit": ass_audit,
        "audio": audio_res,
        "video": video_res,
        "mp4_audit": mp4_audit,
    }
    (out_dir / "audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 2


def cmd_audit(args: argparse.Namespace) -> int:
    """CLI handler for `audit`: forward QA flags to `audit_reel.main`."""
    cli_args: List[str] = []
    if args.leak_scan:
        cli_args.append("--leak-scan")
    if args.check_fonts:
        cli_args.append("--check-fonts")
    if args.check_rtl is not None:
        cli_args.append("--check-rtl")
        cli_args.extend(args.check_rtl)
    if args.fonts_dir:
        cli_args.extend(["--fonts-dir", args.fonts_dir])
    if args.verify_mp4:
        cli_args.extend(["--verify-mp4", args.verify_mp4])
    if args.ass:
        cli_args.extend(["--ass", args.ass])
    if args.slice_065x:
        cli_args.extend(["--slice-065x", args.slice_065x])
    if args.out_065x:
        cli_args.extend(["--out-065x", args.out_065x])
    return audit_reel.main(cli_args)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser for `reel_engine.py`."""
    parser = argparse.ArgumentParser(description="Psychological-Metaphor Reels v2.1.0 Studio Engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Generate a 4-act domain blueprint JSON")
    p_plan.add_argument("--domain", required=True, choices=DOMAIN_IDS, help="Target domain ID")
    p_plan.add_argument("--duration", type=float, default=None, help="Optional target runtime seconds")
    p_plan.add_argument("--out", default=None, help="Optional JSON output file path")
    p_plan.set_defaults(func=cmd_plan)

    p_g2 = sub.add_parser("estimate-gate2", help="Run GATE 1B feasibility + GATE 2 Omni 1.2 Flash credit estimate")
    p_g2.add_argument("--domain", choices=DOMAIN_IDS, default=None, help="Domain template to estimate")
    p_g2.add_argument("--shots-json", default=None, help="Path to custom shots JSON list")
    p_g2.add_argument("--resolution", choices=("360p", "720p"), default="360p", help="Omni 1.2 Flash resolution")
    p_g2.add_argument("--upscale-720p", action="store_true", help="Include 720p upscale calculation")
    p_g2.add_argument("--out", default=None, help="Optional JSON output file path")
    p_g2.set_defaults(func=cmd_estimate_gate2)

    p_demo = sub.add_parser("build-demo", help="Build a 0-credit procedural + audio + safe-zone demo reel MP4")
    p_demo.add_argument("--domain", default="technology", choices=DOMAIN_IDS, help="Target domain ID")
    p_demo.add_argument("--out", required=True, help="Output directory for demo artifacts")
    p_demo.add_argument("--duration", type=float, default=24.0, help="Demo duration in seconds (default 24.0)")
    p_demo.add_argument("--fps", type=int, default=None, help="Optional FPS override (default domain fps)")
    p_demo.add_argument("--vo", default=None, help="Optional voiceover WAV path for speech ducking + notch EQ")
    p_demo.add_argument("--clips", nargs="*", default=None, help="Optional Track A local video clips")
    p_demo.add_argument("--debug-safe-zone", action="store_true", help="Overlay safe-zone boundary guides")
    p_demo.add_argument("--fonts-dir", default=None, help="Optional override for Arabic font vault")
    p_demo.set_defaults(func=cmd_build_demo)

    p_aud = sub.add_parser("audit", help="Run automated QA audit checks")
    p_aud.add_argument("--leak-scan", action="store_true")
    p_aud.add_argument("--check-fonts", action="store_true")
    p_aud.add_argument("--check-rtl", nargs="*", default=None)
    p_aud.add_argument("--fonts-dir", default=None)
    p_aud.add_argument("--verify-mp4", default=None)
    p_aud.add_argument("--ass", default=None)
    p_aud.add_argument("--slice-065x", default=None)
    p_aud.add_argument("--out-065x", default=None)
    p_aud.set_defaults(func=cmd_audit)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for the psychological-metaphor-reels studio engine."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
