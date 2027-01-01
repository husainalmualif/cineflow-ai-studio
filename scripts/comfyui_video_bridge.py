#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.0 — Local ComfyUI Wan 2.2 A14B (I2V / F2L) Direct Python API Bridge.

Zero new MCP servers/tools (preserves the frozen 61-tool MCP budget).
Provides a 100% project-agnostic, path-agnostic Python API and CLI that:
1. Probes a local ComfyUI server (default http://127.0.0.1:8188 or COMFYUI_BASE_URL) for
   UnetLoaderGGUF, WanImageToVideo, WanFirstLastFrameToVideo, VHS_VideoCombine, and Wan 2.2 A14B models.
2. Uploads start/end keyframes via POST /upload/image (multipart/form-data).
3. Compiles Dual-Expert MoE (High-Noise + Low-Noise GGUF Q4_K_M + 4-Step LightX2V LoRAs)
   API graphs for both I2V (single start frame) and F2L (start + end frame) at 24fps MP4.
4. Submits to POST /prompt, polls /history/<prompt_id>, saves the raw rendered .mp4 into
   <project_dir>/03_Flow_Rushes/<shot_id>.mp4, and IMMEDIATELY executes Pre-VFX Gate S1
   (audit_raw_clip_pre_vfx_optical_flow) before any clip may enter FilmCraft / NLE assembly.

Wired into Cinema_Action_Mode as Automatic Fallback #1 whenever Google Flow filters block
action/sword-combat shots or when unrestricted local cinema generation is requested.
"""

from __future__ import annotations

import argparse
import copy
import importlib
import json
import math
import mimetypes
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_TEMPLATE_PATH = REPO_ROOT / "templates" / "wan22_i2v_f2l_api.template.json"
DEFAULT_BASE_URL = "http://127.0.0.1:8188"
ENGINE_VERSION = "23.0.0"

DEFAULT_NEGATIVE_PROMPT = (
    "static image, frozen frame, slideshow, zoompan, blurry, low quality, deformed hands, "
    "extra limbs, three arms, watermark, text overlay, subtitles, UI frame, jitter, flicker, "
    "oversaturated artifacts, plastic skin, morphing sword blade"
)

DEFAULT_MODELS: Dict[str, str] = {
    "high_noise_unet": "Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf",
    "low_noise_unet": "Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf",
    "text_encoder": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
    "vae": "wan_2.1_vae.safetensors",
    "high_noise_lora": "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors",
    "low_noise_lora": "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors",
}

VIDEO_EXTENSIONS = (".mp4", ".webm", ".mov", ".mkv")

SPEECH_MODE_CHOICES: Tuple[str, ...] = (
    "offscreen_narrator",
    "mos_silent_action",
    "onscreen_character_dialogue",
)

SILENT_MOUTH_POSITIVE_GUARD = (
    "closed mouth, firmly clenched jaw, stoic silent facial expression, zero lip movement"
)
SILENT_MOUTH_NEGATIVE_GUARD = (
    "talking, speaking, moving lips, mouth opening and closing, dialogue, "
    "chattering jaw, singing, unsynced lip movement"
)


def apply_speech_mode_prompt_guard(
    prompt: str,
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
    *,
    speech_mode: str = "offscreen_narrator",
) -> Dict[str, Any]:
    """Enforce Gate M prompt contract: suppress phantom talking under off-screen VO/MOS,
    or mandate audio-driven lip-sync engines for genuine on-screen character dialogue."""
    norm_mode = str(speech_mode or "offscreen_narrator").strip().lower()
    if norm_mode not in SPEECH_MODE_CHOICES:
        raise ValueError(
            f"Unsupported speech_mode '{speech_mode}'; expected one of {SPEECH_MODE_CHOICES}."
        )
    pos = str(prompt or "").strip()
    neg = str(negative_prompt or DEFAULT_NEGATIVE_PROMPT).strip()

    if norm_mode in ("offscreen_narrator", "mos_silent_action"):
        if "closed mouth" not in pos.lower():
            pos = f"{pos}, {SILENT_MOUTH_POSITIVE_GUARD}" if pos else SILENT_MOUTH_POSITIVE_GUARD
        if "unsynced lip movement" not in neg.lower():
            neg = f"{SILENT_MOUTH_NEGATIVE_GUARD}, {neg}" if neg else SILENT_MOUTH_NEGATIVE_GUARD
        return {
            "engine_version": ENGINE_VERSION,
            "speech_mode": norm_mode,
            "prompt": pos,
            "negative_prompt": neg,
            "silent_mouth_guard_injected": True,
            "requires_audio_driven_lipsync": False,
            "zero_audio_frankenstein_law": True,
        }

    return {
        "engine_version": ENGINE_VERSION,
        "speech_mode": norm_mode,
        "prompt": pos,
        "negative_prompt": neg,
        "silent_mouth_guard_injected": False,
        "requires_audio_driven_lipsync": True,
        "zero_audio_frankenstein_law": True,
        "recommended_lipsync_engines": [
            "google_flow_ingredients_character_dialogue",
            "aistudio_multispeaker_tts_plus_comfyui_wan22_s2v_or_latentsync_or_musetalk",
            "blender_5_3_rigged_48khz_phoneme_mouth_rig",
        ],
    }


def _to_rgb_grid_16x16(image_or_grid: Any) -> List[List[Tuple[float, float, float]]]:
    """Convert a disk image path or nested 2D/3D numeric grid into a 16x16 RGB float grid (0..255)."""
    if isinstance(image_or_grid, (str, Path)):
        src = Path(image_or_grid)
        if not src.exists():
            raise FileNotFoundError(f"Keyframe image not found for F2L continuity audit: {src}")
        try:
            pil_image = importlib.import_module("PIL.Image")
            with pil_image.open(src) as im:
                rgb_im = im.convert("RGB").resize((16, 16))
                raw_rgb = rgb_im.tobytes()
            return [
                [
                    (
                        float(raw_rgb[(r * 16 + c) * 3]),
                        float(raw_rgb[(r * 16 + c) * 3 + 1]),
                        float(raw_rgb[(r * 16 + c) * 3 + 2]),
                    )
                    for c in range(16)
                ]
                for r in range(16)
            ]
        except ImportError:
            cv2_mod = importlib.import_module("cv2")
            bgr = cv2_mod.imread(str(src))
            if bgr is None:
                raise RuntimeError(f"Failed to decode keyframe image: {src}") from None
            small = cv2_mod.resize(bgr, (16, 16))
            return [
                [
                    (float(small[r, c, 2]), float(small[r, c, 1]), float(small[r, c, 0]))
                    for c in range(16)
                ]
                for r in range(16)
            ]

    rows_raw = list(image_or_grid)
    h_in = len(rows_raw)
    if h_in == 0:
        raise ValueError("Empty image grid supplied to F2L continuity audit.")
    w_in = len(rows_raw[0])
    if w_in == 0:
        raise ValueError("Empty image row supplied to F2L continuity audit.")

    grid: List[List[Tuple[float, float, float]]] = []
    for gr in range(16):
        sr = min(h_in - 1, int(gr * h_in / 16))
        row_out: List[Tuple[float, float, float]] = []
        for gc in range(16):
            sc = min(w_in - 1, int(gc * w_in / 16))
            val = rows_raw[sr][sc]
            if isinstance(val, (int, float)):
                fv = float(val)
                row_out.append((fv, fv, fv))
            else:
                seq = list(val)
                r_v = float(seq[0])
                g_v = float(seq[1]) if len(seq) > 1 else r_v
                b_v = float(seq[2]) if len(seq) > 2 else r_v
                row_out.append((r_v, g_v, b_v))
        grid.append(row_out)
    return grid


def _pearson_corr(xs: Sequence[float], ys: Sequence[float], *, flat_delta_tol: float = 12.0) -> float:
    """Pure-stdlib Pearson correlation with safe handling for flat/constant distributions."""
    n = min(len(xs), len(ys))
    if n == 0:
        return 0.0
    mx = sum(xs[:n]) / float(n)
    my = sum(ys[:n]) / float(n)
    vx = sum((x - mx) ** 2 for x in xs[:n])
    vy = sum((y - my) ** 2 for y in ys[:n])
    if vx < 1e-9 and vy < 1e-9:
        return 1.0 if abs(mx - my) <= flat_delta_tol else 0.0
    if vx < 1e-9 or vy < 1e-9:
        return 0.0
    cov = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    return max(-1.0, min(1.0, cov / math.sqrt(vx * vy)))


def audit_f2l_keyframe_spatial_continuity(
    start_image: Any,
    end_image: Any,
    *,
    min_hist_corr: float = 0.52,
    max_luma_jump: float = 48.0,
    min_grid_corr: float = 0.30,
) -> Dict[str, Any]:
    """Single-Camera Spatial-Continuity Guard for WanFirstLastFrameToVideo (F2L).

    Restricts F2L strictly to continuous single-camera motion sharing the same lighting,
    horizon geometry, and actor composition; rejects cross-scene/cross-angle morphing
    and recommends High-Motion 3-Stage I2V per camera angle + clean NLE hard/J/L cuts.
    """
    g1 = _to_rgb_grid_16x16(start_image)
    g2 = _to_rgb_grid_16x16(end_image)

    # 3-channel 16-bin histograms
    hist_corrs: List[float] = []
    for ch in range(3):
        h1 = [0.0] * 16
        h2 = [0.0] * 16
        for r in range(16):
            for c in range(16):
                b1 = max(0, min(15, int(g1[r][c][ch] / 16.0)))
                b2 = max(0, min(15, int(g2[r][c][ch] / 16.0)))
                h1[b1] += 1.0
                h2[b2] += 1.0
        hist_corrs.append(_pearson_corr(h1, h2, flat_delta_tol=2.0))
    hist_corr = sum(hist_corrs) / 3.0

    # Luminance grids + global & top-third sky luminance jump
    luma1 = [[0.299 * g1[r][c][0] + 0.587 * g1[r][c][1] + 0.114 * g1[r][c][2] for c in range(16)] for r in range(16)]
    luma2 = [[0.299 * g2[r][c][0] + 0.587 * g2[r][c][1] + 0.114 * g2[r][c][2] for c in range(16)] for r in range(16)]

    mean_l1 = sum(v for row in luma1 for v in row) / 256.0
    mean_l2 = sum(v for row in luma2 for v in row) / 256.0
    global_luma_jump = abs(mean_l1 - mean_l2)

    top_l1 = sum(v for row in luma1[:5] for v in row) / 80.0
    top_l2 = sum(v for row in luma2[:5] for v in row) / 80.0
    top_third_luma_jump = abs(top_l1 - top_l2)

    # 4x4 spatial layout correlation
    blk1: List[float] = []
    blk2: List[float] = []
    for br in range(4):
        for bc in range(4):
            s1 = sum(luma1[br * 4 + dr][bc * 4 + dc] for dr in range(4) for dc in range(4)) / 16.0
            s2 = sum(luma2[br * 4 + dr][bc * 4 + dc] for dr in range(4) for dc in range(4)) / 16.0
            blk1.append(s1)
            blk2.append(s2)
    grid_corr = _pearson_corr(blk1, blk2, flat_delta_tol=18.0)

    reasons: List[str] = []
    if hist_corr < float(min_hist_corr):
        reasons.append(f"3-channel histogram correlation {hist_corr:.3f} < {min_hist_corr:.2f}")
    if global_luma_jump > float(max_luma_jump):
        reasons.append(f"global luminance jump {global_luma_jump:.1f} > {max_luma_jump:.1f}")
    if top_third_luma_jump > float(max_luma_jump) * 1.15:
        reasons.append(
            f"top-third sky/horizon luminance jump {top_third_luma_jump:.1f} > {max_luma_jump * 1.15:.1f}"
        )
    if grid_corr < float(min_grid_corr):
        reasons.append(f"4x4 spatial grid correlation {grid_corr:.3f} < {min_grid_corr:.2f}")

    passed = len(reasons) == 0
    violations: List[Dict[str, Any]] = []
    if not passed:
        violations.append(
            {
                "code": "CROSS_SCENE_F2L_MORPH_RISK_DETECTED",
                "detail": (
                    "Start and end keyframes show a cross-scene or cross-angle jump ("
                    + "; ".join(reasons)
                    + "). Do NOT morph across camera cuts with F2L; use High-Motion 3-Stage I2V "
                    "per camera angle and assemble with clean NLE Hard/J/L cuts."
                ),
            }
        )

    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed,
        "verdict": "SINGLE_CAMERA_F2L_SAFE" if passed else "CROSS_SCENE_F2L_MORPH_RISK_DETECTED",
        "recommended_action": (
            "PROCEED_F2L_SINGLE_CAMERA" if passed else "USE_I2V_PER_CAMERA_ANGLE_WITH_CLEAN_NLE_CUT"
        ),
        "metrics": {
            "hist_corr_rgb": round(hist_corr, 4),
            "global_luma_jump": round(global_luma_jump, 2),
            "top_third_luma_jump": round(top_third_luma_jump, 2),
            "spatial_grid_4x4_corr": round(grid_corr, 4),
        },
        "violations": violations,
    }


def get_base_url(base_url: Optional[str] = None) -> str:
    """Resolve ComfyUI server base URL from argument or COMFYUI_BASE_URL env var."""
    raw = str(base_url or os.environ.get("COMFYUI_BASE_URL") or DEFAULT_BASE_URL).strip()
    return raw.rstrip("/")


def normalize_wan22_dimensions(
    width: int = 832,
    height: int = 480,
    frames: int = 81,
) -> Tuple[int, int, int]:
    """Snap width/height to multiples of 16 (>= 256) and frame count to valid Wan 4n+1 (>= 17)."""
    w = max(256, int(round(int(width) / 16.0)) * 16)
    h = max(256, int(round(int(height) / 16.0)) * 16)
    f_raw = max(17, int(frames))
    n = max(4, int(round((f_raw - 1) / 4.0)))
    f = 4 * n + 1
    return w, h, f


def _http_json(
    url: str,
    *,
    method: str = "GET",
    payload: Optional[Dict[str, Any]] = None,
    timeout_s: float = 15.0,
) -> Any:
    """Perform an HTTP JSON request using Python stdlib urllib."""
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        body = resp.read().decode("utf-8", errors="replace")
        return json.loads(body) if body.strip() else {}


def _extract_combo_options(node_info: Dict[str, Any], input_key: str) -> List[str]:
    """Extract dropdown string choices from a ComfyUI /object_info node schema."""
    inp = node_info.get("input") or {}
    for bucket in ("required", "optional"):
        spec = (inp.get(bucket) or {}).get(input_key)
        if isinstance(spec, list) and spec:
            first = spec[0]
            if isinstance(first, list):
                return [str(x) for x in first]
            if isinstance(first, str) and first == "COMBO" and len(spec) > 1 and isinstance(spec[1], dict):
                opts = spec[1].get("options")
                if isinstance(opts, list):
                    return [str(x) for x in opts]
    return []


def resolve_model_filename(
    preferred: str,
    available: Sequence[str],
    fallback_tokens: Sequence[str] = (),
) -> Optional[str]:
    """Match an exact filename, basename (ignoring Windows/POSIX subfolder), or keyword tokens."""
    if not available:
        return None
    pref_norm = preferred.replace("\\", "/").lower()
    pref_base = pref_norm.rsplit("/", 1)[-1]
    for item in available:
        if item.replace("\\", "/").lower() == pref_norm:
            return item
    for item in available:
        if item.replace("\\", "/").lower().rsplit("/", 1)[-1] == pref_base:
            return item
    if fallback_tokens:
        toks = [t.lower() for t in fallback_tokens if t]
        for item in available:
            low = item.lower()
            if all(t in low for t in toks):
                return item
    return None


def probe_comfyui_wan22(
    base_url: Optional[str] = None,
    *,
    timeout_s: float = 10.0,
) -> Dict[str, Any]:
    """Probe ComfyUI /system_stats and /object_info for Wan 2.2 A14B GGUF + VHS readiness."""
    root = get_base_url(base_url)
    try:
        stats = _http_json(f"{root}/system_stats", timeout_s=timeout_s)
    except Exception as exc:
        return {
            "engine_version": ENGINE_VERSION,
            "base_url": root,
            "reachable": False,
            "ready": False,
            "error": str(exc),
            "missing_nodes": [],
            "resolved_models": {},
            "missing_models": list(DEFAULT_MODELS.keys()),
        }

    check_nodes = [
        "UnetLoaderGGUF",
        "CLIPLoader",
        "VAELoader",
        "LoraLoaderModelOnly",
        "ModelSamplingSD3",
        "WanImageToVideo",
        "WanFirstLastFrameToVideo",
        "KSamplerAdvanced",
        "VAEDecode",
        "LoadImage",
        "VHS_VideoCombine",
        "CreateVideo",
        "SaveVideo",
    ]
    node_schemas: Dict[str, Any] = {}
    for cls_name in check_nodes:
        try:
            info = _http_json(f"{root}/object_info/{urllib.parse.quote(cls_name)}", timeout_s=timeout_s)
            if isinstance(info, dict) and cls_name in info:
                node_schemas[cls_name] = info[cls_name]
        except Exception:
            continue

    required_core = [
        "UnetLoaderGGUF",
        "CLIPLoader",
        "VAELoader",
        "LoraLoaderModelOnly",
        "ModelSamplingSD3",
        "WanImageToVideo",
        "WanFirstLastFrameToVideo",
        "KSamplerAdvanced",
        "VAEDecode",
        "LoadImage",
    ]
    missing_nodes = [n for n in required_core if n not in node_schemas]
    has_vhs = "VHS_VideoCombine" in node_schemas
    has_native_video = "CreateVideo" in node_schemas and "SaveVideo" in node_schemas
    if has_vhs:
        video_backend = "vhs"
    elif has_native_video:
        video_backend = "native"
    else:
        video_backend = "none"
        missing_nodes.append("VHS_VideoCombine")

    unets = _extract_combo_options(node_schemas.get("UnetLoaderGGUF", {}), "unet_name")
    clips = _extract_combo_options(node_schemas.get("CLIPLoader", {}), "clip_name")
    vaes = _extract_combo_options(node_schemas.get("VAELoader", {}), "vae_name")
    loras = _extract_combo_options(node_schemas.get("LoraLoaderModelOnly", {}), "lora_name")

    resolved_models = {
        "high_noise_unet": resolve_model_filename(
            DEFAULT_MODELS["high_noise_unet"], unets, ("wan2.2", "i2v", "high", "gguf")
        ),
        "low_noise_unet": resolve_model_filename(
            DEFAULT_MODELS["low_noise_unet"], unets, ("wan2.2", "i2v", "low", "gguf")
        ),
        "text_encoder": resolve_model_filename(
            DEFAULT_MODELS["text_encoder"], clips, ("umt5_xxl", "fp8")
        ),
        "vae": resolve_model_filename(
            DEFAULT_MODELS["vae"], vaes, ("wan_2.1_vae",)
        ),
        "high_noise_lora": resolve_model_filename(
            DEFAULT_MODELS["high_noise_lora"], loras, ("i2v", "high_noise")
        ),
        "low_noise_lora": resolve_model_filename(
            DEFAULT_MODELS["low_noise_lora"], loras, ("i2v", "low_noise")
        ),
    }
    missing_models = [k for k, v in resolved_models.items() if not v]

    devices = []
    for dev in stats.get("devices") or []:
        if isinstance(dev, dict):
            devices.append(
                {
                    "name": dev.get("name"),
                    "type": dev.get("type"),
                    "vram_total_gb": round(float(dev.get("vram_total", 0)) / (1024**3), 2),
                    "vram_free_gb": round(float(dev.get("vram_free", 0)) / (1024**3), 2),
                }
            )

    return {
        "engine_version": ENGINE_VERSION,
        "base_url": root,
        "reachable": True,
        "ready": len(missing_nodes) == 0 and len(missing_models) == 0,
        "video_output_backend": video_backend,
        "gpu_devices": devices,
        "missing_nodes": missing_nodes,
        "resolved_models": resolved_models,
        "missing_models": missing_models,
    }


def upload_image_to_comfyui(
    image_path: Union[str, Path],
    *,
    base_url: Optional[str] = None,
    overwrite: bool = True,
    subfolder: str = "",
    timeout_s: float = 30.0,
) -> Dict[str, Any]:
    """Upload a local keyframe image to ComfyUI via POST /upload/image (multipart/form-data)."""
    src = Path(image_path)
    if not src.exists() or not src.is_file():
        raise FileNotFoundError(f"Keyframe image not found: {src}")

    root = get_base_url(base_url)
    boundary = f"----CineFlowComfyBoundary{uuid.uuid4().hex}"
    mime_type = mimetypes.guess_type(src.name)[0] or "application/octet-stream"
    file_bytes = src.read_bytes()

    parts: List[bytes] = []

    def _add_field(name: str, value: str) -> None:
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )

    _add_field("type", "input")
    _add_field("overwrite", "true" if overwrite else "false")
    if subfolder:
        _add_field("subfolder", subfolder)

    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{src.name}"\r\n'
        f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8")
        + file_bytes
        + b"\r\n"
        + f"--{boundary}--\r\n".encode("utf-8")
    )
    body = b"".join(parts)

    req = urllib.request.Request(
        f"{root}/upload/image",
        data=body,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Content-Length": str(len(body)),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        res = json.loads(resp.read().decode("utf-8", errors="replace"))

    name = str(res.get("name") or src.name)
    sub = str(res.get("subfolder") or "").strip("/")
    load_ref = f"{sub}/{name}" if sub else name
    return {
        "name": name,
        "subfolder": sub,
        "type": str(res.get("type") or "input"),
        "load_image_ref": load_ref,
    }


def build_wan22_api_workflow(
    *,
    prompt: str,
    start_image_name: str,
    end_image_name: Optional[str] = None,
    mode: str = "auto",
    speech_mode: str = "offscreen_narrator",
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
    width: int = 832,
    height: int = 480,
    frames: int = 81,
    fps: int = 24,
    seed: Optional[int] = None,
    use_lightning_lora: bool = True,
    high_motion_3stage: bool = False,
    steps: Optional[int] = None,
    split_step: Optional[int] = None,
    cfg: Optional[float] = None,
    shift: Optional[float] = None,
    lora_strength: float = 1.0,
    high_lora_strength: Optional[float] = None,
    filename_prefix: str = "cineflow_wan22",
    video_backend: str = "vhs",
    models: Optional[Dict[str, Optional[str]]] = None,
    template_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Compile a ready-to-submit ComfyUI API prompt dict for Wan 2.2 A14B I2V or F2L (24fps MP4)."""
    tpl_file = Path(template_path) if template_path else DEFAULT_TEMPLATE_PATH
    workflow: Dict[str, Any] = copy.deepcopy(json.loads(tpl_file.read_text(encoding="utf-8")))

    eff_mode = mode.strip().lower()
    if eff_mode == "auto":
        eff_mode = "f2l" if end_image_name else "i2v"
    if eff_mode not in ("i2v", "f2l"):
        raise ValueError(f"Unsupported Wan 2.2 mode '{mode}'; expected 'i2v', 'f2l', or 'auto'.")
    if eff_mode == "f2l" and not end_image_name:
        raise ValueError("F2L mode requires end_image_name in addition to start_image_name.")

    speech_guard = apply_speech_mode_prompt_guard(
        prompt,
        negative_prompt,
        speech_mode=speech_mode,
    )

    w, h, length = normalize_wan22_dimensions(width, height, frames)
    eff_fps = max(12, min(60, int(fps)))
    eff_seed = int(seed) if seed is not None else random.randint(1, 2**31 - 1)

    resolved = dict(DEFAULT_MODELS)
    if models:
        for key, val in models.items():
            if val:
                resolved[key] = str(val)

    # Text encoder, prompts, VAE, start image
    workflow["1"]["inputs"]["clip_name"] = resolved["text_encoder"]
    workflow["2"]["inputs"]["text"] = speech_guard["prompt"]
    workflow["3"]["inputs"]["text"] = speech_guard["negative_prompt"]
    workflow["4"]["inputs"]["vae_name"] = resolved["vae"]
    workflow["5"]["inputs"]["image"] = str(start_image_name)

    # Dual-Expert GGUF UNets
    workflow["6"]["inputs"]["unet_name"] = resolved["high_noise_unet"]
    workflow["9"]["inputs"]["unet_name"] = resolved["low_noise_unet"]

    eff_shift = float(shift) if shift is not None else (8.0 if high_motion_3stage else 5.0)
    eff_high_lora = float(high_lora_strength) if high_lora_strength is not None else (
        0.75 if high_motion_3stage else float(lora_strength)
    )

    # Conditioning: WanImageToVideo (I2V) vs WanFirstLastFrameToVideo (F2L)
    cond_inputs: Dict[str, Any] = {
        "positive": ["2", 0],
        "negative": ["3", 0],
        "vae": ["4", 0],
        "width": w,
        "height": h,
        "length": length,
        "batch_size": 1,
        "start_image": ["5", 0],
    }
    if eff_mode == "f2l":
        workflow["17"] = {
            "class_type": "LoadImage",
            "inputs": {"image": str(end_image_name)},
            "_meta": {"title": "Load End Keyframe (F2L Target Anchor)"},
        }
        cond_inputs["end_image"] = ["17", 0]
        workflow["12"] = {
            "class_type": "WanFirstLastFrameToVideo",
            "inputs": cond_inputs,
            "_meta": {"title": "Wan 2.2 First-to-Last Frame Conditioning (F2L)"},
        }
    else:
        workflow["12"] = {
            "class_type": "WanImageToVideo",
            "inputs": cond_inputs,
            "_meta": {"title": "Wan 2.2 Image-to-Video Conditioning (I2V)"},
        }

    # Sampling topology:
    # A) high_motion_3stage: Pass 1 un-damped High-Noise Base (NO LoRA, cfg=3.5, 0->1)
    #    -> Pass 2 High-Noise LightX2V (strength=0.75, cfg=1.0, 1->3)
    #    -> Pass 3 Low-Noise LightX2V (strength=1.0, cfg=1.0, 3->6), shift=8.0
    # B) Standard 4-step LightX2V (0->2 High-LoRA, 2->4 Low-LoRA, cfg=1.0, shift=5.0)
    # C) Full-step non-LoRA (0->10 High-Base, 10->20 Low-Base, cfg=3.5, shift=5.0)
    if high_motion_3stage:
        eff_steps = int(steps) if steps is not None else 6
        eff_base_end = 1
        eff_split = int(split_step) if split_step is not None else max(2, eff_steps // 2)
        base_cfg = float(cfg) if cfg is not None else 3.5

        workflow["8b"] = {
            "class_type": "ModelSamplingSD3",
            "inputs": {"model": ["6", 0], "shift": eff_shift},
            "_meta": {"title": "ModelSamplingSD3 Shift (Un-damped High-Noise Base, NO LoRA)"},
        }
        workflow["7"]["inputs"]["lora_name"] = resolved["high_noise_lora"]
        workflow["7"]["inputs"]["strength_model"] = eff_high_lora
        workflow["8"]["inputs"]["model"] = ["7", 0]
        workflow["8"]["inputs"]["shift"] = eff_shift

        workflow["10"]["inputs"]["lora_name"] = resolved["low_noise_lora"]
        workflow["10"]["inputs"]["strength_model"] = float(lora_strength)
        workflow["11"]["inputs"]["model"] = ["10", 0]
        workflow["11"]["inputs"]["shift"] = eff_shift

        workflow["13a"] = {
            "class_type": "KSamplerAdvanced",
            "inputs": {
                "model": ["8b", 0],
                "add_noise": "enable",
                "noise_seed": eff_seed,
                "steps": eff_steps,
                "cfg": base_cfg,
                "sampler_name": "euler",
                "scheduler": "simple",
                "positive": ["12", 0],
                "negative": ["12", 1],
                "latent_image": ["12", 2],
                "start_at_step": 0,
                "end_at_step": eff_base_end,
                "return_with_leftover_noise": "enable",
            },
            "_meta": {"title": "KSamplerAdvanced Pass 1 (Un-damped High-Noise Base: Steps 0..1)"},
        }
        workflow["13"]["inputs"].update(
            {
                "model": ["8", 0],
                "add_noise": "disable",
                "noise_seed": eff_seed,
                "steps": eff_steps,
                "cfg": 1.0,
                "latent_image": ["13a", 0],
                "start_at_step": eff_base_end,
                "end_at_step": eff_split,
                "return_with_leftover_noise": "enable",
            }
        )
        workflow["14"]["inputs"].update(
            {
                "model": ["11", 0],
                "add_noise": "disable",
                "noise_seed": eff_seed,
                "steps": eff_steps,
                "cfg": 1.0,
                "latent_image": ["13", 0],
                "start_at_step": eff_split,
                "end_at_step": eff_steps,
                "return_with_leftover_noise": "disable",
            }
        )
    else:
        if use_lightning_lora:
            workflow["7"]["inputs"]["lora_name"] = resolved["high_noise_lora"]
            workflow["7"]["inputs"]["strength_model"] = eff_high_lora
            workflow["10"]["inputs"]["lora_name"] = resolved["low_noise_lora"]
            workflow["10"]["inputs"]["strength_model"] = float(lora_strength)
            workflow["8"]["inputs"]["model"] = ["7", 0]
            workflow["11"]["inputs"]["model"] = ["10", 0]
            eff_steps = int(steps) if steps is not None else 4
            eff_split = int(split_step) if split_step is not None else max(1, eff_steps // 2)
            eff_cfg = float(cfg) if cfg is not None else 1.0
        else:
            workflow.pop("7", None)
            workflow.pop("10", None)
            workflow["8"]["inputs"]["model"] = ["6", 0]
            workflow["11"]["inputs"]["model"] = ["9", 0]
            eff_steps = int(steps) if steps is not None else 20
            eff_split = int(split_step) if split_step is not None else max(1, eff_steps // 2)
            eff_cfg = float(cfg) if cfg is not None else 3.5

        workflow["8"]["inputs"]["shift"] = eff_shift
        workflow["11"]["inputs"]["shift"] = eff_shift

        workflow["13"]["inputs"].update(
            {
                "noise_seed": eff_seed,
                "steps": eff_steps,
                "cfg": eff_cfg,
                "start_at_step": 0,
                "end_at_step": eff_split,
                "add_noise": "enable",
                "return_with_leftover_noise": "enable",
            }
        )
        workflow["14"]["inputs"].update(
            {
                "noise_seed": eff_seed,
                "steps": eff_steps,
                "cfg": eff_cfg,
                "start_at_step": eff_split,
                "end_at_step": eff_steps,
                "add_noise": "disable",
                "return_with_leftover_noise": "disable",
            }
        )

    # Video output node: VHS_VideoCombine (default) or ComfyUI native CreateVideo + SaveVideo
    if video_backend == "native":
        workflow["16"] = {
            "class_type": "CreateVideo",
            "inputs": {
                "images": ["15", 0],
                "fps": float(eff_fps),
            },
            "_meta": {"title": "Create 24fps Video Tensor (Native Fallback)"},
        }
        workflow["18"] = {
            "class_type": "SaveVideo",
            "inputs": {
                "video": ["16", 0],
                "filename_prefix": str(filename_prefix),
                "format": "mp4",
                "codec": "h264",
            },
            "_meta": {"title": "Save H.264 MP4 Video (Native Fallback)"},
        }
    else:
        workflow["16"]["inputs"].update(
            {
                "frame_rate": eff_fps,
                "filename_prefix": str(filename_prefix),
                "format": "video/h264-mp4",
                "pix_fmt": "yuv420p",
                "crf": 17,
                "save_metadata": True,
                "trim_to_audio": False,
                "pingpong": False,
                "save_output": True,
            }
        )

    return workflow


def submit_prompt(
    workflow: Dict[str, Any],
    *,
    base_url: Optional[str] = None,
    client_id: Optional[str] = None,
    timeout_s: float = 30.0,
) -> str:
    """Submit a compiled ComfyUI API workflow to POST /prompt and return prompt_id."""
    root = get_base_url(base_url)
    cid = client_id or f"cineflow-{uuid.uuid4().hex[:12]}"
    try:
        res = _http_json(
            f"{root}/prompt",
            method="POST",
            payload={"prompt": workflow, "client_id": cid},
            timeout_s=timeout_s,
        )
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
        raise RuntimeError(f"ComfyUI /prompt rejected workflow (HTTP {exc.code}): {err_body}") from exc

    node_errors = res.get("node_errors")
    if node_errors:
        raise RuntimeError(f"ComfyUI node validation errors: {json.dumps(node_errors, ensure_ascii=False)}")
    prompt_id = res.get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI /prompt returned no prompt_id: {res}")
    return str(prompt_id)


def wait_for_prompt_completion(
    prompt_id: str,
    *,
    base_url: Optional[str] = None,
    poll_interval_s: float = 2.0,
    timeout_s: float = 1200.0,
) -> Dict[str, Any]:
    """Poll /history/<prompt_id> until execution completes or raises an error."""
    root = get_base_url(base_url)
    deadline = time.monotonic() + float(timeout_s)
    interval = max(0.05, float(poll_interval_s))

    while True:
        hist = _http_json(f"{root}/history/{urllib.parse.quote(prompt_id)}", timeout_s=15.0)
        if isinstance(hist, dict) and prompt_id in hist:
            entry = hist[prompt_id]
            status = entry.get("status") or {}
            status_str = str(status.get("status_str") or "").lower()
            if status_str == "error":
                raise RuntimeError(
                    f"ComfyUI execution failed for prompt_id={prompt_id}: "
                    f"{json.dumps(status.get('messages') or status, ensure_ascii=False)}"
                )
            if status.get("completed") is True or entry.get("outputs"):
                return entry
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out after {timeout_s:.0f}s waiting for ComfyUI prompt_id={prompt_id}.")
        time.sleep(interval)


def extract_output_video_info(history_entry: Dict[str, Any]) -> Dict[str, str]:
    """Extract the rendered video file descriptor from a completed ComfyUI /history entry."""
    outputs = history_entry.get("outputs") or {}
    fallback_entry: Optional[Dict[str, str]] = None
    for _, node_out in outputs.items():
        if not isinstance(node_out, dict):
            continue
        for key in ("gifs", "videos", "images"):
            items = node_out.get(key)
            if not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict) or not item.get("filename"):
                    continue
                fname = str(item["filename"])
                info = {
                    "filename": fname,
                    "subfolder": str(item.get("subfolder") or ""),
                    "type": str(item.get("type") or "output"),
                }
                if fname.lower().endswith(VIDEO_EXTENSIONS):
                    return info
                if fallback_entry is None and key in ("gifs", "videos"):
                    fallback_entry = info
    if fallback_entry:
        return fallback_entry
    raise RuntimeError(f"No MP4/video output found in ComfyUI history outputs: {outputs}")


def download_comfyui_output(
    video_info: Dict[str, str],
    dest_path: Union[str, Path],
    *,
    base_url: Optional[str] = None,
    timeout_s: float = 120.0,
) -> Path:
    """Download the generated video via ComfyUI /view directly to dest_path atomically."""
    root = get_base_url(base_url)
    target = Path(dest_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    params = urllib.parse.urlencode(
        {
            "filename": video_info["filename"],
            "subfolder": video_info.get("subfolder", ""),
            "type": video_info.get("type", "output"),
        }
    )
    url = f"{root}/view?{params}"
    tmp = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(url, timeout=timeout_s) as resp:
        data = resp.read()
    if not data:
        raise RuntimeError(f"Downloaded empty video payload from {url}")
    tmp.write_bytes(data)
    os.replace(str(tmp), str(target))
    return target


def run_pre_vfx_gate_s1_on_clip(clip_path: Union[str, Path], *, clip_id: Optional[str] = None) -> Dict[str, Any]:
    """Run CineFlow v23.0.0 Stage S1 Pre-VFX Optical-Flow + 4-DOF RANSAC gate on a raw clip."""
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    from collage_25d_aesthetics_and_12point_qa_engine import audit_raw_clip_pre_vfx_optical_flow

    return audit_raw_clip_pre_vfx_optical_flow(
        str(clip_path),
        clip_id=clip_id or Path(clip_path).name,
    )


def generate_wan22_clip(
    *,
    start_image: Union[str, Path],
    prompt: str,
    project_dir: Union[str, Path],
    shot_id: str,
    end_image: Optional[Union[str, Path]] = None,
    mode: str = "auto",
    speech_mode: str = "offscreen_narrator",
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
    width: int = 832,
    height: int = 480,
    frames: int = 81,
    fps: int = 24,
    seed: Optional[int] = None,
    use_lightning_lora: bool = True,
    high_motion_3stage: bool = False,
    steps: Optional[int] = None,
    split_step: Optional[int] = None,
    cfg: Optional[float] = None,
    shift: Optional[float] = None,
    high_lora_strength: Optional[float] = None,
    base_url: Optional[str] = None,
    auto_probe: bool = True,
    poll_interval_s: float = 2.0,
    timeout_s: float = 1200.0,
    enforce_gate_s1: bool = True,
    enforce_f2l_continuity: bool = True,
    auto_downgrade_f2l_to_i2v: bool = False,
) -> Dict[str, Any]:
    """End-to-end Wan 2.2 A14B I2V/F2L generation -> 03_Flow_Rushes/<shot_id>.mp4 -> Pre-VFX Gate S1."""
    root = get_base_url(base_url)
    t0 = time.monotonic()

    speech_guard = apply_speech_mode_prompt_guard(
        prompt,
        negative_prompt,
        speech_mode=speech_mode,
    )

    eff_end_image = end_image
    eff_mode = mode
    eff_high_motion = bool(high_motion_3stage)
    f2l_continuity: Optional[Dict[str, Any]] = None
    downgraded_f2l_to_i2v = False
    wants_f2l = (eff_mode.strip().lower() == "f2l") or (eff_mode.strip().lower() == "auto" and eff_end_image is not None)
    if wants_f2l and eff_end_image is not None and enforce_f2l_continuity:
        f2l_continuity = audit_f2l_keyframe_spatial_continuity(start_image, eff_end_image)
        if not f2l_continuity.get("passed"):
            if auto_downgrade_f2l_to_i2v:
                eff_end_image = None
                eff_mode = "i2v"
                eff_high_motion = True
                downgraded_f2l_to_i2v = True
            else:
                detail = f2l_continuity["violations"][0]["detail"] if f2l_continuity.get("violations") else "Cross-scene F2L rejected."
                raise ValueError(f"CROSS_SCENE_F2L_MORPH_RISK_DETECTED: {detail}")

    resolved_models: Optional[Dict[str, Optional[str]]] = None
    video_backend = "vhs"
    if auto_probe:
        probe = probe_comfyui_wan22(root)
        if not probe.get("reachable"):
            raise ConnectionError(f"ComfyUI server unreachable at {root}: {probe.get('error')}")
        if not probe.get("ready"):
            raise RuntimeError(
                f"ComfyUI Wan 2.2 prerequisites incomplete at {root}: "
                f"missing_nodes={probe.get('missing_nodes')}, missing_models={probe.get('missing_models')}"
            )
        resolved_models = probe.get("resolved_models")
        video_backend = str(probe.get("video_output_backend") or "vhs")

    start_upload = upload_image_to_comfyui(start_image, base_url=root)
    end_image_ref: Optional[str] = None
    if eff_end_image:
        end_upload = upload_image_to_comfyui(eff_end_image, base_url=root)
        end_image_ref = str(end_upload["load_image_ref"])

    safe_shot_id = "".join(c if (c.isalnum() or c in ("-", "_")) else "_" for c in str(shot_id).strip()) or "wan22_shot"
    workflow = build_wan22_api_workflow(
        prompt=prompt,
        start_image_name=start_upload["load_image_ref"],
        end_image_name=end_image_ref,
        mode=eff_mode,
        speech_mode=speech_mode,
        negative_prompt=negative_prompt,
        width=width,
        height=height,
        frames=frames,
        fps=fps,
        seed=seed,
        use_lightning_lora=use_lightning_lora,
        high_motion_3stage=eff_high_motion,
        steps=steps,
        split_step=split_step,
        cfg=cfg,
        shift=shift,
        high_lora_strength=high_lora_strength,
        filename_prefix=f"cineflow_{safe_shot_id}",
        video_backend=video_backend,
        models=resolved_models,
    )

    prompt_id = submit_prompt(workflow, base_url=root)
    history_entry = wait_for_prompt_completion(
        prompt_id,
        base_url=root,
        poll_interval_s=poll_interval_s,
        timeout_s=timeout_s,
    )
    video_info = extract_output_video_info(history_entry)

    rushes_dir = Path(project_dir) / "03_Flow_Rushes"
    rushes_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(video_info["filename"]).suffix or ".mp4"
    dest_mp4 = rushes_dir / f"{safe_shot_id}{ext}"
    download_comfyui_output(video_info, dest_mp4, base_url=root)

    gate_s1: Optional[Dict[str, Any]] = None
    gate_s1_passed = True
    gate_s1_path: Optional[Path] = None
    if enforce_gate_s1:
        gate_s1 = run_pre_vfx_gate_s1_on_clip(dest_mp4, clip_id=dest_mp4.name)
        gate_s1_passed = bool(gate_s1.get("passed"))
        gate_s1_path = rushes_dir / f"{safe_shot_id}.gate_s1.json"
        gate_s1_path.write_text(json.dumps(gate_s1, indent=2, ensure_ascii=False), encoding="utf-8")

    w_eff, h_eff, f_eff = normalize_wan22_dimensions(width, height, frames)
    return {
        "engine_version": ENGINE_VERSION,
        "engine": "comfyui_local_wan2_2_a14b_i2v_f2l",
        "mode": "f2l" if end_image_ref else "i2v",
        "speech_mode": speech_guard["speech_mode"],
        "speech_guard": speech_guard,
        "f2l_continuity_audit": f2l_continuity,
        "downgraded_f2l_to_i2v": downgraded_f2l_to_i2v,
        "base_url": root,
        "prompt_id": prompt_id,
        "shot_id": safe_shot_id,
        "output_mp4": str(dest_mp4),
        "output_bytes": dest_mp4.stat().st_size,
        "width": w_eff,
        "height": h_eff,
        "frames": f_eff,
        "fps": int(fps),
        "elapsed_s": round(time.monotonic() - t0, 2),
        "gate_s1_enforced": bool(enforce_gate_s1),
        "gate_s1_passed": gate_s1_passed,
        "gate_s1_report_path": str(gate_s1_path) if gate_s1_path else None,
        "gate_s1_audit": gate_s1,
        "ready_for_filmcraft": gate_s1_passed,
    }


def build_depth_anything_video_workflow(
    video_filename: str,
    *,
    model_name: Optional[str] = None,
    vram_gb: int = 12,
    backend: str = "video_depth_anything",
    max_res: int = 1024,
    fps: int = 24,
    near_is_bright: bool = True,
    filename_prefix: str = "cineflow_zdepth_pass",
) -> Dict[str, Any]:
    """Compile a temporally coherent ComfyUI Video-Depth-Anything API workflow with VRAM auto-tiering.

    Official Video-Depth-Anything benchmarks (1x32x518x518):
    - Small (`vits`, 28.4M): ~6.8 GB FP16 -> safe default for 12 GB GPUs.
    - Base (`vitb`, 113.1M): ~13-15 GB FP16 -> 16-23 GB GPUs.
    - Large (`vitl`, 381.8M): ~23.6 GB FP16 -> >= 24 GB GPUs ONLY.
    """
    vram = max(6, int(vram_gb))
    if model_name:
        eff_model = str(model_name)
    elif vram >= 24:
        eff_model = "video_depth_anything_vitl_fp16.safetensors"
    elif vram >= 16:
        eff_model = "video_depth_anything_vitb_fp16.safetensors"
    else:
        eff_model = "video_depth_anything_vits_fp16.safetensors"

    be = str(backend or "video_depth_anything").strip().lower()
    if be == "depth_anything_v2":
        loader_node = {"class_type": "DownloadAndLoadDepthAnythingV2Model", "inputs": {"model": eff_model, "precision": "fp16"}}
        proc_node = {"class_type": "DepthAnything_V2", "inputs": {"da_model": ["2", 0], "images": ["1", 0], "max_res": int(max_res)}}
    else:
        loader_node = {"class_type": "DownloadAndLoadVideoDepthAnythingModel", "inputs": {"model": eff_model, "precision": "fp16"}}
        proc_node = {"class_type": "VideoDepthAnythingPreprocessor", "inputs": {"model": ["2", 0], "images": ["1", 0], "max_res": int(max_res)}}

    return {
        "engine_version": ENGINE_VERSION,
        "workflow_type": "comfyui_video_depth_anything_pass",
        "backend": be,
        "selected_model": eff_model,
        "vram_gb": vram,
        "zdepth_compositor_compatible": True,
        "near_is_bright": bool(near_is_bright),
        "vram_profile": f"{vram}gb_fp16_temporal_depth",
        "api_prompt": {
            "1": {
                "class_type": "VHS_LoadVideo",
                "inputs": {
                    "video": str(video_filename),
                    "force_rate": int(fps),
                    "custom_width": 0,
                    "custom_height": 0,
                    "frame_load_cap": 0,
                    "skip_first_frames": 0,
                    "select_every_nth": 1,
                },
            },
            "2": loader_node,
            "3": proc_node,
            "4": {
                "class_type": "VHS_VideoCombine",
                "inputs": {
                    "images": ["3", 0],
                    "frame_rate": int(fps),
                    "loop_count": 0,
                    "filename_prefix": str(filename_prefix),
                    "format": "video/h264-mp4",
                    "pix_fmt": "yuv420p",
                    "crf": 14,
                    "save_output": True,
                },
            },
        },
    }


def build_birefnet_sam2_matte_workflow(
    video_filename: str,
    *,
    engine: str = "birefnet_hrsod",
    subject_prompt: str = "foreground human speaker",
    detail_erode_px: int = 1,
    detail_dilate_px: int = 2,
    guided_filter_radius: int = 4,
    fps: int = 24,
    filename_prefix: str = "cineflow_alpha_matte",
) -> Dict[str, Any]:
    """Compile a hair-strand accurate ComfyUI BiRefNet / SAM2 Video Alpha Matting API workflow."""
    eng = str(engine or "birefnet_hrsod").strip().lower()
    use_sam2 = "sam2" in eng
    seg_node = (
        {
            "class_type": "Sam2VideoSegmentation",
            "inputs": {"images": ["1", 0], "prompt": str(subject_prompt), "precision": "fp16"},
        }
        if use_sam2
        else {
            "class_type": "BiRefNet_Hugo",
            "inputs": {
                "image": ["1", 0],
                "model": "BiRefNet-HRSOD_DHU-epoch_115.pth",
                "mask_blur": 0,
                "mask_offset": 0,
                "background": "Alpha",
            },
        }
    )
    mask_out_idx = 0 if use_sam2 else 1
    return {
        "engine_version": ENGINE_VERSION,
        "workflow_type": "comfyui_hair_alpha_video_matting",
        "matting_engine": "sam2_video" if use_sam2 else "birefnet_hrsod",
        "vram_profile": "12gb_fp16_guided_hair_refinement",
        "api_prompt": {
            "1": {
                "class_type": "VHS_LoadVideo",
                "inputs": {
                    "video": str(video_filename),
                    "force_rate": int(fps),
                    "custom_width": 0,
                    "custom_height": 0,
                    "frame_load_cap": 0,
                    "skip_first_frames": 0,
                    "select_every_nth": 1,
                },
            },
            "2": seg_node,
            "3": {
                "class_type": "VITMatteDetailRefine",
                "inputs": {
                    "image": ["1", 0],
                    "mask": ["2", mask_out_idx],
                    "detail_erode": int(detail_erode_px),
                    "detail_dilate": int(detail_dilate_px),
                    "guided_filter_radius": int(guided_filter_radius),
                },
            },
            "4": {"class_type": "MaskToImage", "inputs": {"mask": ["3", 0]}},
            "5": {
                "class_type": "VHS_VideoCombine",
                "inputs": {
                    "images": ["4", 0],
                    "frame_rate": int(fps),
                    "loop_count": 0,
                    "filename_prefix": str(filename_prefix),
                    "format": "video/h264-mp4",
                    "pix_fmt": "yuv420p",
                    "crf": 14,
                    "save_output": True,
                },
            },
        },
    }


def build_latentsync_s2v_lipsync_workflow(
    media_filename: str,
    audio_filename: str,
    *,
    engine: str = "wan22_s2v_14b_gguf",
    prompt: str = "Natural Arabic speaker with accurate lip articulation, steady eye contact, subtle breathing",
    width: int = 832,
    height: int = 480,
    fps: int = 16,
    frames: int = 77,
    steps: int = 6,
    guidance_scale: float = 1.5,
    tiled_vae: bool = True,
    seed: int = 42,
    filename_prefix: str = "cineflow_arabic_lipsync",
) -> Dict[str, Any]:
    """Compile a verified native ComfyUI audio-driven 48kHz Arabic Lip-Sync workflow.

    Uses real native `AudioEncoderLoader` + `AudioEncoderEncode` + `WanSoundImageToVideo` +
    `KSampler` + `VAEDecodeTiled` (verified against `comfy_extras/nodes_wan.py` & Comfy-Org Wan2.2-S2V)
    or `LatentSyncNode` (`latentsync_15`), governed by `Gate M` (`onscreen_character_dialogue`).
    """
    eng = str(engine or "wan22_s2v_14b_gguf").strip().lower()
    guard = apply_speech_mode_prompt_guard(prompt, speech_mode="onscreen_character_dialogue")
    w_eff, h_eff, f_eff = normalize_wan22_dimensions(width, height, frames)

    if "latentsync" in eng:
        api_graph: Dict[str, Any] = {
            "1": {"class_type": "VHS_LoadVideo", "inputs": {"video": str(media_filename), "force_rate": int(fps)}},
            "2": {"class_type": "VHS_LoadAudioUpload", "inputs": {"audio": str(audio_filename)}},
            "3": {
                "class_type": "LatentSyncNode",
                "inputs": {
                    "images": ["1", 0],
                    "audio": ["2", 0],
                    "seed": int(seed),
                    "lips_expression": round(float(guidance_scale), 2),
                    "inference_steps": max(10, int(steps) * 3),
                },
            },
            "4": {
                "class_type": "VHS_VideoCombine",
                "inputs": {
                    "images": ["3", 0],
                    "audio": ["2", 0],
                    "frame_rate": int(fps),
                    "filename_prefix": str(filename_prefix),
                    "format": "video/h264-mp4",
                    "pix_fmt": "yuv420p",
                    "crf": 16,
                    "save_output": True,
                },
            },
        }
    else:
        vae_cls = "VAEDecodeTiled" if tiled_vae else "VAEDecode"
        vae_inputs: Dict[str, Any] = {"samples": ["11", 0], "vae": ["3", 0]}
        if tiled_vae:
            vae_inputs.update({"tile_size": 256, "overlap": 64, "temporal_size": 32, "temporal_overlap": 8})
        pos_txt = str(guard.get("prompt", guard.get("positive_prompt", prompt)))
        neg_txt = str(guard.get("negative_prompt", DEFAULT_NEGATIVE_PROMPT))
        api_graph = {
            "1": {"class_type": "LoadImage", "inputs": {"image": str(media_filename)}},
            "2": {"class_type": "VHS_LoadAudioUpload", "inputs": {"audio": str(audio_filename)}},
            "3": {"class_type": "VAELoader", "inputs": {"vae_name": DEFAULT_MODELS.get("vae", "wan_2.1_vae.safetensors")}},
            "4": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "Wan2.2-S2V-14B-Q4_K_M.gguf"}},
            "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": DEFAULT_MODELS.get("text_encoder", "umt5_xxl_fp8_e4m3fn_scaled.safetensors"), "type": "wan"}},
            "6": {"class_type": "CLIPTextEncode", "inputs": {"text": pos_txt, "clip": ["5", 0]}},
            "7": {"class_type": "CLIPTextEncode", "inputs": {"text": neg_txt, "clip": ["5", 0]}},
            "8": {"class_type": "AudioEncoderLoader", "inputs": {"audio_encoder_name": "wav2vec2_large_english_fp16.safetensors"}},
            "9": {"class_type": "AudioEncoderEncode", "inputs": {"audio_encoder": ["8", 0], "audio": ["2", 0]}},
            "10": {
                "class_type": "WanSoundImageToVideo",
                "inputs": {
                    "positive": ["6", 0],
                    "negative": ["7", 0],
                    "vae": ["3", 0],
                    "width": w_eff,
                    "height": h_eff,
                    "length": f_eff,
                    "batch_size": 1,
                    "audio_encoder_output": ["9", 0],
                    "ref_image": ["1", 0],
                },
            },
            "11": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["4", 0],
                    "positive": ["10", 0],
                    "negative": ["10", 1],
                    "latent_image": ["10", 2],
                    "seed": int(seed),
                    "steps": int(steps),
                    "cfg": round(float(guidance_scale), 2),
                    "sampler_name": "euler",
                    "scheduler": "simple",
                    "denoise": 1.0,
                },
            },
            "12": {"class_type": vae_cls, "inputs": vae_inputs},
            "13": {
                "class_type": "VHS_VideoCombine",
                "inputs": {
                    "images": ["12", 0],
                    "audio": ["2", 0],
                    "frame_rate": int(fps),
                    "filename_prefix": str(filename_prefix),
                    "format": "video/h264-mp4",
                    "pix_fmt": "yuv420p",
                    "crf": 16,
                    "save_output": True,
                },
            },
        }
    return {
        "engine_version": ENGINE_VERSION,
        "workflow_type": "comfyui_audio_driven_arabic_lipsync",
        "lipsync_engine": "latentsync_15" if "latentsync" in eng else "wan22_s2v_14b_gguf",
        "native_comfy_nodes_verified": True,
        "speech_mode": "onscreen_character_dialogue",
        "tiled_vae_12gb_safe": bool(tiled_vae),
        "api_prompt": api_graph,
    }


def build_wan22_camera_control_workflow(
    start_image_name: str,
    prompt: str,
    *,
    camera_pose: str = "dolly_in",
    speech_mode: str = "offscreen_narrator",
    width: int = 832,
    height: int = 480,
    frames: int = 81,
    fps: int = 24,
    steps: int = 6,
    cfg: float = 1.5,
    seed: int = 42,
    tiled_vae: bool = True,
    filename_prefix: str = "cineflow_wan22_camctrl",
) -> Dict[str, Any]:
    """v23.0.0 Native ComfyUI `WanCameraImageToVideo` 3D Camera-Pose Controlled Generation Bridge.

    Verified directly against `comfy_extras/nodes_wan.py` (`WanCameraImageToVideo` inputs:
    `positive`, `negative`, `vae`, `width`, `height`, `length`, `batch_size`, `start_image`, `camera_conditions`).
    """
    pose_map = {
        "dolly_in": "Zoom In",
        "dolly_out": "Zoom Out",
        "pan_left": "Pan Left",
        "pan_right": "Pan Right",
        "tilt_up": "Tilt Up",
        "tilt_down": "Tilt Down",
        "orbit_arc": "Anti Clockwise (ACW)",
    }
    pose_key = str(camera_pose or "dolly_in").strip().lower()
    comfy_pose = pose_map.get(pose_key, "Zoom In")
    w_eff, h_eff, f_eff = normalize_wan22_dimensions(width, height, frames)
    guard = apply_speech_mode_prompt_guard(prompt, speech_mode=speech_mode)
    pos_txt = str(guard.get("prompt", guard.get("positive_prompt", prompt)))
    neg_txt = str(guard.get("negative_prompt", DEFAULT_NEGATIVE_PROMPT))
    vae_cls = "VAEDecodeTiled" if tiled_vae else "VAEDecode"
    vae_inputs: Dict[str, Any] = {"samples": ["9", 0], "vae": ["2", 0]}
    if tiled_vae:
        vae_inputs.update({"tile_size": 256, "overlap": 64, "temporal_size": 32, "temporal_overlap": 8})

    api_graph: Dict[str, Any] = {
        "1": {"class_type": "LoadImage", "inputs": {"image": str(start_image_name)}},
        "2": {"class_type": "VAELoader", "inputs": {"vae_name": DEFAULT_MODELS.get("vae", "wan_2.1_vae.safetensors")}},
        "3": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": DEFAULT_MODELS.get("high_noise_unet", DEFAULT_MODELS.get("unet_high", "wan2.2_i2v_high_noise_14B_Q4_K_M.gguf"))}},
        "4": {"class_type": "CLIPLoader", "inputs": {"clip_name": DEFAULT_MODELS.get("text_encoder", "umt5_xxl_fp8_e4m3fn_scaled.safetensors"), "type": "wan"}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": pos_txt, "clip": ["4", 0]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": neg_txt, "clip": ["4", 0]}},
        "7": {
            "class_type": "WanCameraEmbedding",
            "inputs": {"camera_pose": comfy_pose, "width": w_eff, "height": h_eff, "length": f_eff, "speed": 1.0, "fx": 0.5, "fy": 0.5, "cx": 0.5, "cy": 0.5},
        },
        "8": {
            "class_type": "WanCameraImageToVideo",
            "inputs": {
                "positive": ["5", 0],
                "negative": ["6", 0],
                "vae": ["2", 0],
                "width": w_eff,
                "height": h_eff,
                "length": f_eff,
                "batch_size": 1,
                "start_image": ["1", 0],
                "camera_conditions": ["7", 0],
            },
        },
        "9": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["3", 0],
                "positive": ["8", 0],
                "negative": ["8", 1],
                "latent_image": ["8", 2],
                "seed": int(seed),
                "steps": int(steps),
                "cfg": round(float(cfg), 2),
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1.0,
            },
        },
        "10": {"class_type": vae_cls, "inputs": vae_inputs},
        "11": {
            "class_type": "VHS_VideoCombine",
            "inputs": {
                "images": ["10", 0],
                "frame_rate": int(fps),
                "filename_prefix": str(filename_prefix),
                "format": "video/h264-mp4",
                "pix_fmt": "yuv420p",
                "crf": 16,
                "save_output": True,
            },
        },
    }
    return {
        "engine_version": ENGINE_VERSION,
        "workflow_type": "comfyui_wan22_camera_control_i2v",
        "camera_pose": pose_key,
        "comfy_camera_pose": comfy_pose,
        "speech_mode": guard["speech_mode"],
        "tiled_vae_12gb_safe": bool(tiled_vae),
        "api_prompt": api_graph,
    }


def build_cli_parser() -> argparse.ArgumentParser:
    """Build CLI parser for probe, compile-workflow, and generate commands."""
    parser = argparse.ArgumentParser(
        description="CineFlow AI Studio v23.0.0 — Local ComfyUI Wan 2.2 A14B (I2V / F2L) API Bridge"
    )
    parser.add_argument("--base-url", default=None, help="ComfyUI server URL (default: http://127.0.0.1:8188)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("probe", help="Check ComfyUI /system_stats, Wan 2.2 custom nodes, and installed models")

    f2l_p = sub.add_parser("audit-f2l", help="Run Single-Camera Spatial-Continuity Guard on a Start/End keyframe pair")
    f2l_p.add_argument("--start-image", required=True, help="Path to start keyframe image")
    f2l_p.add_argument("--end-image", required=True, help="Path to end keyframe image")

    cp = sub.add_parser("compile-workflow", help="Compile a Wan 2.2 I2V/F2L ComfyUI API JSON workflow offline")
    cp.add_argument("--prompt", required=True)
    cp.add_argument("--start-image", required=True, help="ComfyUI input image filename")
    cp.add_argument("--end-image", default=None, help="Optional end keyframe filename (activates F2L mode)")
    cp.add_argument("--mode", default="auto", choices=["auto", "i2v", "f2l"])
    cp.add_argument("--speech-mode", default="offscreen_narrator", choices=list(SPEECH_MODE_CHOICES))
    cp.add_argument("--negative-prompt", default=DEFAULT_NEGATIVE_PROMPT)
    cp.add_argument("--width", type=int, default=832)
    cp.add_argument("--height", type=int, default=480)
    cp.add_argument("--frames", type=int, default=81)
    cp.add_argument("--fps", type=int, default=24)
    cp.add_argument("--seed", type=int, default=42)
    cp.add_argument("--no-lightning", action="store_true")
    cp.add_argument("--high-motion", action="store_true")
    cp.add_argument("--steps", type=int, default=None)
    cp.add_argument("--shift", type=float, default=None)
    cp.add_argument("--high-lora-strength", type=float, default=None)
    cp.add_argument("--video-backend", default="vhs", choices=["vhs", "native"])
    cp.add_argument("--out", default=None)

    gp = sub.add_parser("generate", help="Upload frames, generate MP4 via ComfyUI Wan 2.2 A14B, save to 03_Flow_Rushes/, and run Pre-VFX Gate S1")
    gp.add_argument("--start-image", required=True, help="Path to local start keyframe image")
    gp.add_argument("--end-image", default=None, help="Optional path to local end keyframe image (F2L)")
    gp.add_argument("--prompt", required=True, help="Cinematic motion prompt")
    gp.add_argument("--negative-prompt", default=DEFAULT_NEGATIVE_PROMPT)
    gp.add_argument("--project-dir", required=True, help="Project workspace root (writes to 03_Flow_Rushes/)")
    gp.add_argument("--shot-id", required=True, help="Output shot filename stem (e.g. shot_02_sword_clash)")
    gp.add_argument("--mode", default="auto", choices=["auto", "i2v", "f2l"])
    gp.add_argument("--speech-mode", default="offscreen_narrator", choices=list(SPEECH_MODE_CHOICES))
    gp.add_argument("--allow-cross-scene-f2l", action="store_true")
    gp.add_argument("--auto-i2v-on-jump", action="store_true")
    gp.add_argument("--width", type=int, default=832)
    gp.add_argument("--height", type=int, default=480)
    gp.add_argument("--frames", type=int, default=81)
    gp.add_argument("--fps", type=int, default=24)
    gp.add_argument("--seed", type=int, default=None)
    gp.add_argument("--no-lightning", action="store_true")
    gp.add_argument("--high-motion", action="store_true")
    gp.add_argument("--steps", type=int, default=None)
    gp.add_argument("--shift", type=float, default=None)
    gp.add_argument("--high-lora-strength", type=float, default=None)
    gp.add_argument("--timeout", type=float, default=1200.0)
    gp.add_argument("--skip-probe", action="store_true")
    gp.add_argument("--out-json", default=None)

    dp = sub.add_parser("compile-depth", help="Compile Video-Depth-Anything temporal Z-depth pass workflow (VRAM-tiered)")
    dp.add_argument("--video", required=True, help="ComfyUI input video filename")
    dp.add_argument("--vram-gb", type=int, default=12)
    dp.add_argument("--backend", default="video_depth_anything", choices=["video_depth_anything", "depth_anything_v2"])
    dp.add_argument("--fps", type=int, default=24)
    dp.add_argument("--max-res", type=int, default=1024)
    dp.add_argument("--out", default=None)

    mp = sub.add_parser("compile-matte", help="Compile BiRefNet / SAM2 hair-accurate video alpha matting workflow")
    mp.add_argument("--video", required=True, help="ComfyUI input video filename")
    mp.add_argument("--engine", default="birefnet_hrsod", choices=["birefnet_hrsod", "sam2_video"])
    mp.add_argument("--subject", default="foreground human speaker")
    mp.add_argument("--fps", type=int, default=24)
    mp.add_argument("--out", default=None)

    lp = sub.add_parser("compile-lipsync", help="Compile native WanSoundImageToVideo / LatentSync 48kHz Arabic lip-sync workflow")
    lp.add_argument("--media", required=True, help="ComfyUI reference image or face video filename")
    lp.add_argument("--audio", required=True, help="ComfyUI 48kHz speech WAV filename")
    lp.add_argument("--engine", default="wan22_s2v_14b_gguf", choices=["wan22_s2v_14b_gguf", "latentsync_15"])
    lp.add_argument("--fps", type=int, default=16)
    lp.add_argument("--frames", type=int, default=77)
    lp.add_argument("--out", default=None)

    cc = sub.add_parser("compile-camera-ctrl", help="Compile native WanCameraImageToVideo 3D camera-pose controlled I2V workflow")
    cc.add_argument("--start-image", required=True, help="ComfyUI input image filename")
    cc.add_argument("--prompt", required=True, help="Motion prompt")
    cc.add_argument("--camera-pose", default="dolly_in", choices=["dolly_in", "dolly_out", "pan_left", "pan_right", "tilt_up", "tilt_down", "orbit_arc"])
    cc.add_argument("--speech-mode", default="offscreen_narrator", choices=list(SPEECH_MODE_CHOICES))
    cc.add_argument("--fps", type=int, default=24)
    cc.add_argument("--frames", type=int, default=81)
    cc.add_argument("--out", default=None)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint."""
    args = build_cli_parser().parse_args(argv)
    if args.command == "compile-depth":
        wf = build_depth_anything_video_workflow(args.video, vram_gb=args.vram_gb, backend=args.backend, max_res=args.max_res, fps=args.fps)
        out_txt = json.dumps(wf, indent=2, ensure_ascii=False)
        if args.out:
            Path(args.out).write_text(out_txt, encoding="utf-8")
        print(out_txt)
        return 0

    if args.command == "compile-matte":
        wf = build_birefnet_sam2_matte_workflow(args.video, engine=args.engine, subject_prompt=args.subject, fps=args.fps)
        out_txt = json.dumps(wf, indent=2, ensure_ascii=False)
        if args.out:
            Path(args.out).write_text(out_txt, encoding="utf-8")
        print(out_txt)
        return 0

    if args.command == "compile-lipsync":
        wf = build_latentsync_s2v_lipsync_workflow(args.media, args.audio, engine=args.engine, fps=args.fps, frames=args.frames)
        out_txt = json.dumps(wf, indent=2, ensure_ascii=False)
        if args.out:
            Path(args.out).write_text(out_txt, encoding="utf-8")
        print(out_txt)
        return 0

    if args.command == "compile-camera-ctrl":
        wf = build_wan22_camera_control_workflow(
            args.start_image, args.prompt, camera_pose=args.camera_pose, speech_mode=args.speech_mode, fps=args.fps, frames=args.frames,
        )
        out_txt = json.dumps(wf, indent=2, ensure_ascii=False)
        if args.out:
            Path(args.out).write_text(out_txt, encoding="utf-8")
        print(out_txt)
        return 0
    if args.command == "probe":
        res = probe_comfyui_wan22(args.base_url)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("ready") else 1

    if args.command == "audit-f2l":
        res = audit_f2l_keyframe_spatial_continuity(args.start_image, args.end_image)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("passed") else 1

    if args.command == "compile-workflow":
        wf = build_wan22_api_workflow(
            prompt=args.prompt,
            start_image_name=args.start_image,
            end_image_name=args.end_image,
            mode=args.mode,
            speech_mode=args.speech_mode,
            negative_prompt=args.negative_prompt,
            width=args.width,
            height=args.height,
            frames=args.frames,
            fps=args.fps,
            seed=args.seed,
            use_lightning_lora=not args.no_lightning,
            high_motion_3stage=args.high_motion,
            steps=args.steps,
            shift=args.shift,
            high_lora_strength=args.high_lora_strength,
            video_backend=args.video_backend,
        )
        txt = json.dumps(wf, indent=2, ensure_ascii=False)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(txt, encoding="utf-8")
        print(txt)
        return 0

    if args.command == "generate":
        res = generate_wan22_clip(
            start_image=args.start_image,
            end_image=args.end_image,
            prompt=args.prompt,
            negative_prompt=args.negative_prompt,
            project_dir=args.project_dir,
            shot_id=args.shot_id,
            mode=args.mode,
            speech_mode=args.speech_mode,
            width=args.width,
            height=args.height,
            frames=args.frames,
            fps=args.fps,
            seed=args.seed,
            use_lightning_lora=not args.no_lightning,
            high_motion_3stage=args.high_motion,
            steps=args.steps,
            shift=args.shift,
            high_lora_strength=args.high_lora_strength,
            base_url=args.base_url,
            auto_probe=not args.skip_probe,
            timeout_s=args.timeout,
            enforce_gate_s1=True,
            enforce_f2l_continuity=not args.allow_cross_scene_f2l,
            auto_downgrade_f2l_to_i2v=args.auto_i2v_on_jump,
        )
        txt = json.dumps(res, indent=2, ensure_ascii=False)
        if args.out_json:
            Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out_json).write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if res.get("gate_s1_passed") else 2

    return 1


if __name__ == "__main__":
    sys.exit(main())
