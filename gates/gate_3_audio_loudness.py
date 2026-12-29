#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gate 3: Broadcast & Digital Platform Audio Mastering (-14.0 / -20.0 LUFS, -1.0 dBTP, 48kHz).
Supports:
- Split-Bus Mastering (`adeclick`-only on VO preserving 5-12kHz Arabic sibilants; `adeclick + 13.5kHz LPF` on BG)
- Automatic Music Ducking under Voiceover/Dialogue via FFmpeg sidechaincompress
- 1-Pass (fast preview) and 2-Pass (linear mastering) loudnorm
- Cross-platform null sink (`NUL` on Windows, `/dev/null` on POSIX)
- Post-mastering verification audit via FFmpeg ebur128 filter
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NULL_SINK = "NUL" if os.name == "nt" else "/dev/null"


def require_ffmpeg() -> str:
    """Returns FFmpeg binary path or raises RuntimeError when missing."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("لم يتم العثور على أداة FFmpeg في النظام.")
    return ffmpeg_bin


def build_split_bus_ducking_filtergraph(
    ducking_db: float = -12.0,
    *,
    split_bus: bool = True,
    bg_lowpass_hz: int = 13500,
) -> str:
    """Builds the deterministic FFmpeg Split-Bus + sidechain ducking filtergraph."""
    vo_chain = "aresample=48000,adeclick=w=25:o=75:t=2.5" if split_bus else "aresample=48000"
    bg_chain = (
        f"aresample=48000,adeclick=w=25:o=75:t=2.5,lowpass=f={int(bg_lowpass_hz)}:poles=2"
        if split_bus
        else "aresample=48000"
    )
    abs_duck = max(0.0, min(24.0, abs(ducking_db)))
    if abs_duck < 1.0:
        return (
            f"[0:a]{vo_chain}[vo];"
            f"[1:a]{bg_chain}[bg];"
            "[vo][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[outa]"
        )
    ratio = round(2.0 + (abs_duck / 2.5), 2)
    threshold = 0.03
    return (
        f"[0:a]{vo_chain},asplit=2[vo_main][vo_sc];"
        f"[1:a]{bg_chain}[bg];"
        f"[bg][vo_sc]sidechaincompress=threshold={threshold}:ratio={ratio}:"
        "attack=150:release=450:makeup=1[bg_ducked];"
        "[vo_main][bg_ducked]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[outa]"
    )


def mix_vo_and_music_with_ducking(
    vo_path: Path,
    music_path: Path,
    output_mix_path: Path,
    ducking_db: float = -12.0,
    *,
    split_bus: bool = True,
    bg_lowpass_hz: int = 13500,
) -> Path:
    """
    Mixes isolated Voiceover/Dialogue WAV with Music WAV using Split-Bus Mastering
    (`adeclick`-only VO preserving Arabic sibilants; `adeclick + 13.5kHz LPF` BG)
    and sidechain ducking whenever voice activity is present.
    """
    ffmpeg_bin = require_ffmpeg()
    output_mix_path.parent.mkdir(parents=True, exist_ok=True)
    filter_graph = build_split_bus_ducking_filtergraph(
        ducking_db,
        split_bus=split_bus,
        bg_lowpass_hz=bg_lowpass_hz,
    )

    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-y",
        "-i",
        str(vo_path),
        "-i",
        str(music_path),
        "-filter_complex",
        filter_graph,
        "-map",
        "[outa]",
        "-ar",
        "48000",
        "-c:a",
        "pcm_s24le",
        str(output_mix_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return output_mix_path


def normalize_loudness(
    input_audio: Path,
    output_audio: Path,
    target_lufs: float = -14.0,
    true_peak_dbtp: float = -1.0,
    lra: float = 11.0,
    two_pass: bool = True,
) -> Dict[str, Any]:
    """
    Normalizes audio to target LUFS (-14.0 AI/Commercial or -20.0 own voice) / -1.0 dBTP
    at 48kHz 24-bit WAV using 1-pass (fast) or 2-pass (precision linear) loudnorm.
    """
    ffmpeg_bin = require_ffmpeg()
    output_audio.parent.mkdir(parents=True, exist_ok=True)

    if not two_pass:
        cmd_1p = [
            ffmpeg_bin,
            "-hide_banner",
            "-y",
            "-i",
            str(input_audio),
            "-af",
            f"loudnorm=I={target_lufs}:TP={true_peak_dbtp}:LRA={lra}",
            "-ar",
            "48000",
            "-c:a",
            "pcm_s24le",
            str(output_audio),
        ]
        subprocess.run(cmd_1p, check=True, capture_output=True, text=True)
        return {"mode": "1-pass", "measured_pass1": None, "target_lufs": target_lufs}

    cmd_p1 = [
        ffmpeg_bin,
        "-hide_banner",
        "-nostats",
        "-i",
        str(input_audio),
        "-af",
        f"loudnorm=I={target_lufs}:TP={true_peak_dbtp}:LRA={lra}:print_format=json",
        "-f",
        "null",
        NULL_SINK,
    ]
    res_p1 = subprocess.run(cmd_p1, check=True, capture_output=True, text=True)

    json_match = re.search(r'\{\s*"input_i".*?\}', res_p1.stderr, re.DOTALL)
    if not json_match:
        raise RuntimeError("تعذر استخراج قراءات المرحلة الأولى من فلتر loudnorm.")

    stats = json.loads(json_match.group(0))

    loudnorm_p2 = (
        f"loudnorm=I={target_lufs}:TP={true_peak_dbtp}:LRA={lra}:"
        f"measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:"
        "linear=true:print_format=summary"
    )

    cmd_p2 = [
        ffmpeg_bin,
        "-hide_banner",
        "-y",
        "-i",
        str(input_audio),
        "-af",
        loudnorm_p2,
        "-ar",
        "48000",
        "-c:a",
        "pcm_s24le",
        str(output_audio),
    ]
    subprocess.run(cmd_p2, check=True, capture_output=True, text=True)
    return {"mode": "2-pass", "measured_pass1": stats, "target_lufs": target_lufs}


def audit_ebur128(
    media_path: Path,
    target_lufs: float = -14.0,
    max_true_peak_dbtp: float = -1.0,
    tolerance_lu: float = 1.0,
) -> Dict[str, Any]:
    """
    Runs independent FFmpeg ebur128 inspection on final audio or muxed video
    and validates integrated loudness and true peak compliance.
    """
    ffmpeg_bin = require_ffmpeg()
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-nostats",
        "-i",
        str(media_path),
        "-filter_complex",
        "ebur128=peak=true",
        "-f",
        "null",
        NULL_SINK,
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    summary_section = res.stderr.split("Summary:")[-1]

    i_match = re.search(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", summary_section)
    lra_match = re.search(r"LRA:\s*(\d+(?:\.\d+)?)\s*LU", summary_section)
    peak_match = re.search(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", summary_section)

    if not i_match:
        raise RuntimeError("تعذر قراءة ملخص ebur128 من الملف الصوتي.")

    integrated_lufs = float(i_match.group(1))
    lra_lu = float(lra_match.group(1)) if lra_match else 0.0
    true_peak_db = float(peak_match.group(1)) if peak_match else -99.0

    lufs_diff = abs(integrated_lufs - target_lufs)
    lufs_ok = lufs_diff <= tolerance_lu
    peak_ok = true_peak_db <= (max_true_peak_dbtp + 0.25)

    errors: List[str] = []
    if not lufs_ok:
        errors.append(
            f"شدة الصوت المتكاملة ({integrated_lufs} LUFS) خارج النطاق المسموح حول الهدف "
            f"({target_lufs} ± {tolerance_lu} LUFS)."
        )
    if not peak_ok:
        errors.append(
            f"سقف الذروة الحقيقية ({true_peak_db} dBTP) يتجاوز الحد الأقصى المسموح ({max_true_peak_dbtp} dBTP)."
        )

    return {
        "gate": "gate_3_audio_loudness",
        "file": str(media_path),
        "passed": lufs_ok and peak_ok,
        "ebur128_summary": {
            "integrated_lufs": integrated_lufs,
            "target_lufs": target_lufs,
            "loudness_range_lu": lra_lu,
            "true_peak_dbtp": true_peak_db,
            "max_true_peak_dbtp": max_true_peak_dbtp,
        },
        "errors": errors,
    }


def main() -> None:
    """CLI entry point for Gate 3 Split-Bus mastering and ebur128 verification."""
    parser = argparse.ArgumentParser(description="Gate 3: Split-Bus -14/-20 LUFS Mastering & ebur128 Audit")
    parser.add_argument("--input", type=Path, help="Input audio/video file to normalize or audit")
    parser.add_argument("--vo", type=Path, help="Optional isolated VO WAV for Split-Bus ducking mix")
    parser.add_argument("--music", type=Path, help="Optional Music WAV for Split-Bus ducking mix")
    parser.add_argument("--ducking-db", type=float, default=-12.0, help="Music ducking attenuation in dB")
    parser.add_argument(
        "--target-lufs",
        type=float,
        default=-14.0,
        help="Target integrated loudness (-14.0 AI/Commercial or -20.0 own human voice)",
    )
    parser.add_argument("--no-split-bus", action="store_true", help="Disable Split-Bus adeclick/13.5kHz BG filter")
    parser.add_argument("--output", type=Path, help="Output mastered 48kHz WAV path")
    parser.add_argument("--single-pass", action="store_true", help="Use fast 1-pass instead of 2-pass loudnorm")
    parser.add_argument("--audit-only", action="store_true", help="Run ebur128 audit without re-rendering")
    parser.add_argument("--report", type=Path, help="Optional path to save JSON audit report")
    args = parser.parse_args()

    target_for_audit: Optional[Path] = args.input

    if not args.audit_only:
        working_source = args.input
        if args.vo and args.music:
            if not args.output:
                parser.error("يجب تحديد --output عند دمج التعليق الصوتي مع الموسيقى.")
            temp_mix = args.output.with_name(args.output.stem + "_pre_loudnorm.wav")
            working_source = mix_vo_and_music_with_ducking(
                args.vo,
                args.music,
                temp_mix,
                args.ducking_db,
                split_bus=not args.no_split_bus,
            )

        if not working_source or not args.output:
            parser.error("يجب تحديد --input و --output للمعايرة الصوتية، أو استخدام --audit-only.")

        norm_info = normalize_loudness(
            working_source,
            args.output,
            target_lufs=args.target_lufs,
            true_peak_dbtp=-1.0,
            two_pass=not args.single_pass,
        )
        target_for_audit = args.output
    else:
        norm_info = {"mode": "audit-only", "target_lufs": args.target_lufs}

    if not target_for_audit:
        parser.error("لا يوجد ملف لفحصه عبر ebur128.")

    audit_result = audit_ebur128(target_for_audit, target_lufs=args.target_lufs)
    audit_result["normalization"] = norm_info

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(audit_result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(audit_result, ensure_ascii=False, indent=2))
    sys.exit(0 if audit_result["passed"] else 1)


if __name__ == "__main__":
    main()
