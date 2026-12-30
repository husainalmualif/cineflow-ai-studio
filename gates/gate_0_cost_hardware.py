#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gate 0: Cloud Cost & Universal Local Hardware Readiness Audit (CineFlow v21.0.2).
Balances cloud credit usage vs. local multi-vendor GPU/CPU execution
(ComfyUI Wan 2.2 / Blender 5.1+/5.3+ / NVENC-VideoToolbox-QSV-AMF-libx264).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ADAPTER_CLOUD_WEIGHTS: Dict[str, float] = {
    "adapters/nano_banana_keyframes.md": 1.0,
    "adapters/flow_omni_scenebuilder.md": 4.5,
    "adapters/lyria_audio_scoring.md": 2.0,
    "adapters/comfy_wan_kinetic.md": 0.0,
    "adapters/blender_3d_stage.md": 0.0,
    "adapters/programmatic_motion.md": 0.0,
}

MIN_FREE_DISK_GIB = 25.0
MIN_VRAM_MIB_FOR_WAN = 11000
_HW_ENCODER_CANDIDATES = (
    "h264_nvenc",
    "h264_videotoolbox",
    "h264_qsv",
    "h264_amf",
)


def query_nvidia_gpu() -> Dict[str, Any]:
    """Queries local NVIDIA GPU name and total/free VRAM via nvidia-smi."""
    if not shutil.which("nvidia-smi"):
        return {"available": False, "reason": "nvidia-smi not found in PATH"}

    try:
        cmd = [
            "nvidia-smi",
            "--query-gpu=name,memory.total,memory.free",
            "--format=csv,noheader,nounits",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=10)
        lines = [ln.strip() for ln in res.stdout.strip().splitlines() if ln.strip()]
        if not lines:
            return {"available": False, "reason": "Empty nvidia-smi output"}
        parts = [part.strip() for part in lines[0].split(",")]
        if len(parts) < 3:
            return {"available": False, "reason": f"Unexpected nvidia-smi format: {lines[0]}"}
        return {
            "available": True,
            "name": parts[0],
            "vram_total_mib": int(parts[1]),
            "vram_free_mib": int(parts[2]),
        }
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"available": False, "reason": str(exc)}


def check_ffmpeg_nvenc() -> Dict[str, Any]:
    """Checks FFmpeg presence and multi-vendor hardware H.264 encoder availability."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return {
            "ffmpeg": False,
            "h264_nvenc": False,
            "hardware_encoders": [],
            "preferred_encoder": "none",
        }
    try:
        res = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        stdout = res.stdout or ""
        hw_found = [enc for enc in _HW_ENCODER_CANDIDATES if enc in stdout]
        preferred = hw_found[0] if hw_found else "libx264"
        return {
            "ffmpeg": True,
            "h264_nvenc": "h264_nvenc" in hw_found,
            "hardware_encoders": hw_found,
            "preferred_encoder": preferred,
        }
    except (OSError, subprocess.SubprocessError):
        return {
            "ffmpeg": True,
            "h264_nvenc": False,
            "hardware_encoders": [],
            "preferred_encoder": "libx264",
        }


def run_gate_0(
    edl_path: Path,
    workspace_dir: Path,
    max_cloud_units: float = 150.0,
) -> Dict[str, Any]:
    """Audits disk headroom, FFmpeg encoder tier, GPU VRAM for local Wan 2.2, and cloud credit budget."""
    edl_data = json.loads(edl_path.read_text(encoding="utf-8"))
    shots = edl_data.get("shots", [])

    disk_usage = shutil.disk_usage(workspace_dir.resolve())
    free_gib = round(disk_usage.free / (1024 ** 3), 2)

    gpu_info = query_nvidia_gpu()
    ffmpeg_info = check_ffmpeg_nvenc()

    cloud_units_total = 0.0
    local_wan_shots = 0
    local_blender_shots = 0

    for shot in shots:
        adapter = shot.get("target_adapter", "")
        cloud_units_total += ADAPTER_CLOUD_WEIGHTS.get(adapter, 1.0)
        if adapter == "adapters/comfy_wan_kinetic.md":
            local_wan_shots += 1
        elif adapter == "adapters/blender_3d_stage.md":
            local_blender_shots += 1

    cloud_units_total += ADAPTER_CLOUD_WEIGHTS["adapters/lyria_audio_scoring.md"]

    errors: List[str] = []
    warnings: List[str] = []

    if free_gib < MIN_FREE_DISK_GIB:
        errors.append(
            f"المساحة الحرة على القرص ({free_gib} GiB) أقل من الحد الآمن ({MIN_FREE_DISK_GIB} GiB) "
            "لتخزين اللقطات الخام والبروكسي."
        )

    if not ffmpeg_info["ffmpeg"]:
        errors.append("أداة FFmpeg غير مثبتة أو غير مضافة إلى متغيرات النظام PATH.")
    elif not ffmpeg_info["hardware_encoders"]:
        warnings.append(
            "لا يوجد مشفر عتادي متاح (NVENC/VideoToolbox/QSV/AMF)؛ "
            "سيعمل النظام تلقائياً بالبديل البرمجي libx264."
        )

    if local_wan_shots > 0:
        if not gpu_info.get("available"):
            errors.append(
                f"يوجد {local_wan_shots} لقطة موجهة إلى ComfyUI Wan 2.2 المحلي، "
                "لكن لم يتم رصد بطاقة GPU متوافقة عبر nvidia-smi."
            )
        elif int(gpu_info.get("vram_total_mib", 0)) < MIN_VRAM_MIB_FOR_WAN:
            warnings.append(
                f"إجمالي ذاكرة البطاقة ({gpu_info.get('vram_total_mib')} MiB) أقل من السعة الموصى بها "
                "لنموذج Wan 2.2 A14B GGUF؛ تأكد من تفعيل VAEDecodeTiled وتفريغ النصوص إلى ذاكرة النظام RAM."
            )

    comfy_dir = os.environ.get("COMFYUI_DIR")
    if local_wan_shots > 0 and comfy_dir and not Path(comfy_dir).exists():
        warnings.append(f"المسار المحدد في COMFYUI_DIR غير موجود: {comfy_dir}")

    if cloud_units_total > max_cloud_units:
        warnings.append(
            f"استهلاك الوحدات السحابية التقديري ({cloud_units_total}) يتجاوز السقف المرجعي "
            f"({max_cloud_units})؛ يُفضل تحويل لقطات الحركة إلى Wan 2.2 المحلي."
        )

    passed = len(errors) == 0
    report: Dict[str, Any] = {
        "gate": "gate_0_cost_hardware",
        "passed": passed,
        "metrics": {
            "total_shots": len(shots),
            "local_wan_kinetic_shots": local_wan_shots,
            "local_blender_3d_shots": local_blender_shots,
            "estimated_cloud_units": round(cloud_units_total, 2),
            "free_disk_gib": free_gib,
            "gpu": gpu_info,
            "ffmpeg": ffmpeg_info,
        },
        "errors": errors,
        "warnings": warnings,
    }

    report_out = workspace_dir / "01_Brief_and_Script" / "gate_0_report.json"
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> None:
    """CLI entry point for Gate 0 hardware and cloud budget verification."""
    parser = argparse.ArgumentParser(description="Gate 0: Cost & Universal Local Hardware Audit")
    parser.add_argument("--edl", required=True, type=Path, help="Path to 02_shotlist_edl.json")
    parser.add_argument("--workspace", required=True, type=Path, help="Project workspace root")
    parser.add_argument("--max-cloud-units", type=float, default=150.0)
    args = parser.parse_args()

    report = run_gate_0(args.edl, args.workspace, args.max_cloud_units)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
