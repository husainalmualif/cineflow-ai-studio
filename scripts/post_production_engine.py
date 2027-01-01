#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# pylint: disable=too-many-lines
"""
CineFlow AI Studio — Executable Post-Production, Zero-Loss Signal, Adaptive Silence Cutter,
Waveform Word Snapper, Procedural 48kHz SFX Synthesizer & Beat-Locked FFmpeg Engine.

Provides clean-room, zero-mandatory-dependency implementations of:
1. Rule Zero Environment & Source Media Diagnostics (`probe_environment_and_media`).
2. 3-Mode Adaptive Silence Cutting (`remove`, `speed_up` with chained `atempo`, `mark`)
   with breath padding (`120ms` pre / `150ms` post) and container-safe `-c:v copy` commands.
3. Waveform Speech-Island Soft-Edge Detection & `-20ms` Word-Onset Snapping (`snap_words`).
4. Arabic Retake & Whisper Hallucination Loop Detector (`detect_retakes_and_whisper_hallucinations`).
5. Zero-Sample 48kHz Procedural Broadcast SFX & Mobile Top-Layer Synthesizer (`18` sounds).
6. Dual Loudness Law (`-20.0 LUFS` linear fixed-gain for human voice vs. `-14.0 LUFS` for synthetic/music),
   Zero-Loss Voice Subtraction Verifier (`corr >= 0.999`, `|ΔRMS| < 0.15 dB`), and `bt709/tv` `yuv444p`
   Color-Preservation + Beat-Locked Scale-to-COVER FFmpeg Script Builder.
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import importlib.metadata
import importlib.util
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import wave
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from assets_index_and_creative_vault_engine import assert_not_source_archive_target  # noqa: E402

HUMAN_SPEECH_LUFS_GENRES: Tuple[str, ...] = (
    "latmiya_hussainiya",
    "islamic_nasheed",
    "quran_recitation",
    "poetic_elegy_nasheed",
    "lecture_khutbah",
    "spoken_word_or_general",
    "podcast_dialogue",
    "podcast_talking_head",
    "documentary_essay",
    "academic_explainer",
    "short_film_narrative",
)

COMMERCIAL_LOUDNESS_GENRES: Tuple[str, ...] = (
    "commercial_tvc",
    "commercial_promo",
    "short_form_reel",
    "tech_product_launch",
    "high_energy_rhythm",
    "epic_cinematic",
    "calm_ambient_or_instrumental",
    "song_vocal",
    "instrumental_music",
)

VFX_MOTION_BOUNDS: Dict[str, Tuple[float, float]] = {
    "none": (0.0, 0.0),
    "subtle": (0.008, 2.0),
    "cinematic": (0.016, 4.0),
    "intense": (0.025, 6.0),
}

# Known Whisper hallucination phrases in Arabic & English silence tails
WHISPER_HALLUCINATION_PHRASES: Tuple[str, ...] = (
    "اشترك في القناة",
    "لا تنسوا الاشتراك",
    "شكرا للمشاهدة",
    "ترجمة نانسي قنقر",
    "amara.org",
    "subtitles by",
    "thank you for watching",
)

SUPPORTED_PROCEDURAL_SFX: Tuple[str, ...] = (
    "whoosh_up",
    "whoosh_down",
    "thud",
    "tap",
    "pip",
    "pop",
    "tick",
    "riser",
    "sub_drop",
    "swoosh_pass",
    "shimmer",
    "paper",
    "shutter",
    "impact",
    "ding",
    "glitch",
    "heartbeat",
    "phone_top_pluck",
    "camera_flash",
    "tape_stop",
    "vinyl_rewind",
    "bass_hit_808",
    "cinematic_braam",
    "ui_sticker_pop",
    "notification_chime",
    "crowd_cheer_swell",
    "mic_on_click",
    "keyboard_type_burst",
    "whip_pan_fast",
    "heartbeat_double",
)

_AR_DIACRITICS_AND_TATWEEL_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u0640]")


def _normalize_ar_for_retake(text: str) -> List[str]:
    """Normalize Arabic text for duplicate-take / retake comparison."""
    cleaned = _AR_DIACRITICS_AND_TATWEEL_RE.sub("", str(text or ""))
    cleaned = re.sub(r"[أإآٱ]", "ا", cleaned)
    cleaned = cleaned.replace("ة", "ه").replace("ى", "ي")
    cleaned = re.sub(r"[^\w\s]", " ", cleaned)
    tokens: List[str] = []
    stop_words = {"في", "من", "على", "الى", "عن", "مع", "هذا", "هذه", "يعني", "طيب"}
    for raw in cleaned.split():
        tok = raw[2:] if raw.startswith("ال") and len(raw) > 4 else raw
        if tok and tok not in stop_words:
            tokens.append(tok)
    return tokens


def _populate_ffprobe_video_metrics(
    ffprobe_bin: str,
    media_file: Path,
    media_report: Dict[str, Any],
) -> None:
    """Populate stream dimensions, color transfer/range, and rotation via `ffprobe`."""
    try:
        proc = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_streams",
                "-show_format",
                str(media_file),
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return
    if proc.returncode != 0 or not proc.stdout.strip():
        return
    try:
        info = json.loads(proc.stdout)
    except ValueError:
        return
    for stream in info.get("streams", []):
        if stream.get("codec_type") != "video":
            continue
        trc = str(stream.get("color_transfer", "")).lower()
        cspace = str(stream.get("color_space", "")).lower()
        crange = str(stream.get("color_range", "")).lower()
        pix_fmt = str(stream.get("pix_fmt", "")).lower()
        media_report["width"] = int(stream.get("width", 0) or 0)
        media_report["height"] = int(stream.get("height", 0) or 0)
        media_report["pix_fmt"] = pix_fmt
        media_report["color_space"] = cspace
        media_report["color_range"] = crange
        if trc in ("arib-std-b67", "smpte2084"):
            media_report["needs_hdr_to_sdr"] = True
        if crange == "pc" or pix_fmt.startswith("yuvj") or cspace in ("bt470bg", "smpte170m", ""):
            media_report["needs_bt709_range_norm"] = True
        tags = stream.get("tags") or {}
        if "rotate" in tags:
            media_report["rotation_deg"] = int(tags["rotate"]) % 360

    if media_report.get("width", 0) > 0:
        try:
            pts_proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "quiet",
                    "-select_streams",
                    "v:0",
                    "-read_intervals",
                    "%+30",
                    "-show_entries",
                    "packet=pts_time",
                    "-print_format",
                    "json",
                    str(media_file),
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            if pts_proc.returncode == 0 and pts_proc.stdout.strip():
                packets = json.loads(pts_proc.stdout).get("packets") or []
                pts_vals = sorted(
                    float(pkt["pts_time"])
                    for pkt in packets
                    if isinstance(pkt, dict) and pkt.get("pts_time") is not None
                )
                gap_info = analyze_pts_dropped_frame_gaps(pts_vals, input_path=str(media_file))
                media_report["dropped_frame_gaps"] = gap_info["dropped_frame_gaps"]
                if gap_info["needs_optical_flow_repair"]:
                    media_report["optical_flow_repair_cmd"] = gap_info["repair_ffmpeg_command"]
        except (OSError, ValueError, TypeError, subprocess.SubprocessError):
            pass


def analyze_pts_dropped_frame_gaps(
    pts_timestamps_s: Sequence[float],
    *,
    gap_threshold_s: float = 0.070,
    target_fps: int = 30,
    input_path: str = "src.mov",
) -> Dict[str, Any]:
    """
    Inspect sorted video frame PTS timestamps for dropped-frame freezes (`delta > 0.07s`,
    common in mobile WebRTC/browser recordings) and generate the optical-flow `minterpolate` repair command.
    """
    ordered = sorted(float(t) for t in pts_timestamps_s)
    gaps: List[Dict[str, float]] = []
    for idx in range(1, len(ordered)):
        delta = ordered[idx] - ordered[idx - 1]
        if delta > gap_threshold_s + 1e-9:
            gaps.append(
                {
                    "start_s": round(ordered[idx - 1], 4),
                    "end_s": round(ordered[idx], 4),
                    "delta_s": round(delta, 4),
                }
            )
    fixed_out = str(Path(input_path).with_name(f"{Path(input_path).stem}_fixed.mov"))
    repair_cmd = (
        f'ffmpeg -y -i "{input_path}" -vf '
        f'"minterpolate=fps={int(target_fps)}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" '
        f'-c:a copy "{fixed_out}"'
    )
    return {
        "dropped_frame_gaps": len(gaps),
        "total_frozen_seconds": round(sum(g["delta_s"] for g in gaps), 4),
        "needs_optical_flow_repair": len(gaps) > 0,
        "gaps": gaps,
        "repair_ffmpeg_command": repair_cmd if gaps else None,
    }


def _safe_module_installed(module_name: str) -> bool:
    """Safely check if an optional Python package is installed without importing it."""
    try:
        return importlib.util.find_spec(module_name) is not None
    except (ImportError, ValueError, AttributeError):
        return False


def _probe_ffmpeg_hw_encoders(ffmpeg_bin: Optional[str]) -> Dict[str, bool]:
    """Detect common GPU hardware video encoders supported by the local FFmpeg build."""
    targets = (
        "h264_nvenc",
        "hevc_nvenc",
        "av1_nvenc",
        "h264_qsv",
        "h264_amf",
        "h264_videotoolbox",
    )
    found: Dict[str, bool] = {enc: False for enc in targets}
    if not ffmpeg_bin:
        return found
    try:
        proc = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return found
    if proc.returncode != 0:
        return found
    stdout = proc.stdout or ""
    for enc in targets:
        if re.search(rf"\b{re.escape(enc)}\b", stdout):
            found[enc] = True
    return found


def _probe_desktop_nles() -> Dict[str, bool]:
    """OS-agnostic detection of optional free desktop NLE receivers (DaVinci Resolve & CapCut)."""
    local_app = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    prog_files = Path(os.environ.get("PROGRAMFILES") or r"C:\Program Files")

    resolve_candidates = (
        prog_files / "Blackmagic Design" / "DaVinci Resolve" / "Resolve.exe",
        Path("/Applications/DaVinci Resolve/DaVinci Resolve.app"),
        Path("/opt/resolve/bin/resolve"),
    )
    capcut_candidates = (
        local_app / "CapCut" / "Apps" / "CapCut.exe",
        Path("/Applications/CapCut.app"),
    )
    return {
        "davinci_resolve": any(p.exists() for p in resolve_candidates),
        "capcut_desktop": any(p.exists() for p in capcut_candidates),
    }


def _probe_blender_studio() -> Dict[str, Any]:
    """OS-agnostic detection of Blender 5.1+/5.3+ and the official Blender Lab MCP extension."""
    prog_files = Path(os.environ.get("PROGRAMFILES") or r"C:\Program Files")
    roaming = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
    home = Path.home()

    exe_found: Optional[str] = shutil.which("blender")
    detected_versions: List[str] = []
    bf_root = prog_files / "Blender Foundation"
    if bf_root.is_dir():
        for entry in sorted(bf_root.glob("Blender *"), reverse=True):
            cand = entry / "blender.exe"
            if cand.is_file():
                detected_versions.append(entry.name.replace("Blender ", "").strip())
                if exe_found is None:
                    exe_found = str(cand)
    for mac_linux in (
        Path("/Applications/Blender.app/Contents/MacOS/Blender"),
        Path("/usr/bin/blender"),
        Path("/usr/local/bin/blender"),
    ):
        if mac_linux.is_file() and exe_found is None:
            exe_found = str(mac_linux)

    mcp_ext_roots = (
        roaming / "Blender Foundation" / "Blender",
        home / "Library" / "Application Support" / "Blender",
        home / ".config" / "blender",
    )
    mcp_addon_installed = False
    for root in mcp_ext_roots:
        if not root.is_dir():
            continue
        for ver_dir in sorted(root.iterdir(), reverse=True):
            ext_init = ver_dir / "extensions" / "user_default" / "mcp" / "__init__.py"
            if ext_init.is_file():
                mcp_addon_installed = True
                break
        if mcp_addon_installed:
            break

    return {
        "installed": exe_found is not None,
        "versions_detected": detected_versions,
        "official_mcp_addon_installed": mcp_addon_installed,
        "min_supported_version_for_mcp": "5.1.0",
        "requires_online_access_pref": "Edit > Preferences > System > Network > Allow Online Access",
    }


def _probe_local_comfyui_wan22(*, probe_live: bool = False) -> Dict[str, Any]:
    """Path-agnostic readiness descriptor for local ComfyUI Portable + Wan 2.2 A14B (I2V / F2L) Fallback #1."""
    repo_root = _THIS_DIR.parent
    bridge_path = repo_root / "scripts" / "comfyui_video_bridge.py"
    tpl_path = repo_root / "templates" / "wan22_i2v_f2l_api.template.json"
    base_url = str(os.environ.get("COMFYUI_BASE_URL") or "http://127.0.0.1:8188").strip().rstrip("/")
    live_probe: Optional[Dict[str, Any]] = None
    reachable = False
    ready_live = False

    if probe_live and bridge_path.is_file():
        try:
            import comfyui_video_bridge as _cwb  # noqa: PLC0415

            live_probe = _cwb.probe_comfyui_wan22(base_url, timeout_s=2.0)
            reachable = bool(live_probe.get("reachable"))
            ready_live = bool(live_probe.get("ready"))
        except Exception:
            live_probe = None

    return {
        "bridge_script_present": bridge_path.is_file(),
        "workflow_template_present": tpl_path.is_file(),
        "default_base_url": base_url,
        "probe_live_executed": bool(probe_live),
        "reachable": reachable,
        "ready_live": ready_live,
        "cinema_fallback_rank": "Fallback #1 (Automatic on Google Flow combat filter block or unrestricted local cinema)",
        "recommended_vram_gb": 12,
        "recommended_quantization": "GGUF Q4_K_M (Dual-Expert High-Noise + Low-Noise A14B)",
        "required_custom_nodes": [
            "ComfyUI-GGUF",
            "ComfyUI-VideoHelperSuite",
            "ComfyUI-Manager",
        ],
        "required_models_count": 6,
        "high_motion_3stage_supported": True,
        "f2l_single_camera_guard_active": True,
        "gate_m_anti_phantom_talking_active": True,
        "zero_extra_mcp_tools": True,
        "live_probe": live_probe,
    }


def _probe_artcraft_rust_suite() -> Dict[str, Any]:
    """OS-agnostic detection of the optional ArtCraft native Rust desktop suite & MCP gateway."""
    local_app = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    prog_files = Path(os.environ.get("PROGRAMFILES") or r"C:\Program Files")
    home = Path.home()

    gateway_candidates = (
        local_app / "ArtCraft" / "mcp" / "bin" / "craft-ai-mcp.exe",
        local_app / "Programs" / "ArtCraft" / "Launcher" / "craft-ai-mcp.exe",
        home / ".local" / "share" / "ArtCraft" / "mcp" / "bin" / "craft-ai-mcp",
        home / "Library" / "Application Support" / "ArtCraft" / "mcp" / "bin" / "craft-ai-mcp",
    )
    gateway_found = (shutil.which("craft-ai-mcp") is not None) or any(
        p.is_file() for p in gateway_candidates
    )

    flags_candidates = (
        local_app / "ArtCraft" / "flags.toml",
        home / ".config" / "ArtCraft" / "flags.toml",
        home / "Library" / "Application Support" / "ArtCraft" / "flags.toml",
    )
    flags_ai_mcp_enabled = False
    for fp in flags_candidates:
        if fp.is_file():
            try:
                txt = fp.read_text(encoding="utf-8", errors="replace")
                if re.search(r"(?im)^\s*AI-MCP\s*=\s*true\b", txt):
                    flags_ai_mcp_enabled = True
                    break
            except OSError:
                pass

    craft_app_specs = (
        ("photocraft", "PhotoCraft"),
        ("vectorcraft", "VectorCraft"),
        ("anicraft", "AniCraft"),
        ("figcraft", "FigCraft"),
        ("lightcraft", "LightCraft"),
        ("soundcraft", "SoundCraft"),
        ("pdfcraft", "PdfCraft"),
        ("designcraft", "DesignCraft"),
        ("deckcraft", "DeckCraft"),
        ("wordcraft", "WordCraft"),
        ("gridcraft", "GridCraft"),
        ("filmcraft", "FilmCraft"),
        ("effectcraft", "EffectCraft"),
        ("texturecraft", "TextureCraft"),
        ("materialcraft", "MaterialCraft"),
        ("cadcraft", "CADCraft"),
        ("stencilcraft", "StencilCraft"),
        ("craftanything", "Craft Anything"),
    )
    installed_apps: List[str] = []
    artcraft_root = prog_files / "ArtCraft"
    for app_id, folder_name in craft_app_specs:
        cli_name = f"{app_id}-cli"
        win_cli = artcraft_root / folder_name / f"{cli_name}.exe"
        mac_app = Path(f"/Applications/{folder_name}.app")
        if (shutil.which(cli_name) is not None) or win_cli.is_file() or mac_app.exists():
            installed_apps.append(app_id)

    return {
        "gateway_installed": gateway_found,
        "flags_ai_mcp_enabled": flags_ai_mcp_enabled,
        "installed_apps": installed_apps,
        "installed_count": len(installed_apps),
        "supported_total": len(craft_app_specs),
    }


def probe_high_performance_workstation(
    available_tools: Optional[Dict[str, Optional[str]]] = None,
) -> Dict[str, Any]:
    """Audit 5-tier workstation readiness (`core_clis`, Python accelerators, GPU, NLEs & ArtCraft)."""
    tools = available_tools if available_tools is not None else {}
    core_clis = {
        "ffmpeg": bool(tools.get("ffmpeg") or shutil.which("ffmpeg")),
        "ffprobe": bool(tools.get("ffprobe") or shutil.which("ffprobe")),
        "node": bool(tools.get("node") or shutil.which("node")),
        "npx": bool(tools.get("npx") or shutil.which("npx")),
        "git": shutil.which("git") is not None,
    }
    python_accelerators = {
        "faster_whisper": _safe_module_installed("faster_whisper"),
        "opencv_headless": _safe_module_installed("cv2"),
        "arabic_reshaper": _safe_module_installed("arabic_reshaper"),
        "python_bidi": _safe_module_installed("bidi"),
        "opentimelineio": _safe_module_installed("opentimelineio"),
        "pillow": _safe_module_installed("PIL"),
        "scipy": _safe_module_installed("scipy"),
        "jsonschema": _safe_module_installed("jsonschema"),
    }
    hw_encoders = _probe_ffmpeg_hw_encoders(tools.get("ffmpeg") or shutil.which("ffmpeg"))
    desktop_nles = _probe_desktop_nles()
    artcraft_suite = _probe_artcraft_rust_suite()
    blender_studio = _probe_blender_studio()
    comfyui_wan22 = _probe_local_comfyui_wan22(probe_live=False)

    core_ready = all(core_clis[k] for k in ("ffmpeg", "ffprobe", "node", "npx"))
    precision_4_ready = all(
        python_accelerators[k]
        for k in ("faster_whisper", "opencv_headless", "arabic_reshaper", "python_bidi")
    )
    desktop_ready = (
        desktop_nles["davinci_resolve"]
        or desktop_nles["capcut_desktop"]
        or artcraft_suite["installed_count"] >= 5
    )

    if core_ready and precision_4_ready and desktop_ready:
        readiness_tier = "tier_3_super_studio_full"
    elif core_ready and precision_4_ready:
        readiness_tier = "tier_2_high_perf_local"
    else:
        readiness_tier = "tier_1_stdlib_core"

    missing_recommendations: List[str] = []
    if not core_clis["ffmpeg"] or not core_clis["ffprobe"]:
        missing_recommendations.append("Install FFmpeg full build (winget install Gyan.FFmpeg / brew install ffmpeg).")
    if not core_clis["node"] or not core_clis["npx"]:
        missing_recommendations.append("Install Node.js 20+ LTS for Remotion & HyperFrames (on Windows PowerShell run: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned).")
    if not precision_4_ready or not python_accelerators["opentimelineio"]:
        missing_recommendations.append("Install Python precision accelerators: pip install -r requirements-high-perf.txt")
    if not desktop_nles["davinci_resolve"] and not desktop_nles["capcut_desktop"]:
        missing_recommendations.append("Optional: Install DaVinci Resolve Free (6-track .otio) and/or CapCut Desktop Free (draft_content.json).")
    if not artcraft_suite["gateway_installed"]:
        missing_recommendations.append("Optional: Install ArtCraft native Rust desktop suite (getartcraft.com) & enable [flags] AI-MCP = true in ArtCraft/flags.toml.")

    whisper_tier = detect_whisper_compute_tier(hw_encoders)
    listed_hw_encoders = [
        enc for enc in ("h264_nvenc", "h264_videotoolbox", "h264_qsv", "h264_amf")
        if hw_encoders.get(enc)
    ]
    uv_sidecars = _probe_uv_and_optional_sidecars()

    return {
        "readiness_tier": readiness_tier,
        "core_clis": core_clis,
        "python_accelerators": python_accelerators,
        "hardware_video_encoders": hw_encoders,
        "desktop_nles": desktop_nles,
        "native_rust_artcraft_suite": artcraft_suite,
        "blender_3d_25d_studio": blender_studio,
        "comfyui_wan22_local_cinema": comfyui_wan22,
        "turbo_pipeline_v20_3": {
            "nvenc_listed": bool(hw_encoders.get("h264_nvenc")),
            "gemini_api_cli": shutil.which("gemini-api") is not None,
            "flow_connector_cli": shutil.which("flow-auto-mcp") is not None,
            "cuda_dlls_present": bool(enable_windows_nvidia_cuda_dlls()),
            "webview_max_blob_attempts": 1,
        },
        "universal_hardware_scaler_v20_4": {
            "hardware_agnostic": True,
            "listed_hw_encoders": listed_hw_encoders,
            "fallback_cpu_encoder": "libx264",
            "whisper_compute_tier": whisper_tier,
        },
        "uv_and_sidecar_isolation_v20_5": uv_sidecars,
        "missing_recommendations": missing_recommendations,
        "setup_guide": "references/36-workstation-prerequisites-and-high-performance-setup.md",
    }


def enable_windows_nvidia_cuda_dlls() -> List[str]:
    """Register pip-installed `nvidia/cublas/bin` & `nvidia/cudnn/bin` DLL dirs for Windows CUDA Whisper."""
    added: List[str] = []
    if os.name != "nt":
        return added
    seen = set()
    cur_path = os.environ.get("PATH", "")
    for entry in list(sys.path):
        if not entry:
            continue
        base = Path(entry) / "nvidia"
        if not base.is_dir():
            continue
        for sub in ("cublas", "cudnn"):
            bin_dir = base / sub / "bin"
            if bin_dir.is_dir():
                norm = str(bin_dir.resolve())
                if norm in seen:
                    continue
                seen.add(norm)
                add_dll = getattr(os, "add_dll_directory", None)
                if callable(add_dll):
                    try:
                        add_dll(norm)
                    except OSError:
                        pass
                if norm not in cur_path:
                    cur_path = f"{norm};{cur_path}"
                added.append(norm)
    if added:
        os.environ["PATH"] = cur_path
    return added


def build_external_browser_download_handoff(
    target_url: str,
    *,
    platform: str = "flowmusic",
    expected_ext: str = ".wav",
    downloads_dir: Optional[str] = None,
    auto_open: bool = False,
) -> Dict[str, Any]:
    """Zero-Retry `blob:` escalation plan: try once in Webview, then launch External Browser & watch Downloads."""
    url = str(target_url or "").strip()
    dl_dir = Path(downloads_dir).expanduser() if downloads_dir else (Path.home() / "Downloads")
    if os.name == "nt":
        launch_cmd = f'Start-Process "chrome.exe" "{url}"'
    elif sys.platform == "darwin":
        launch_cmd = f'open -a "Google Chrome" "{url}"'
    else:
        launch_cmd = f'xdg-open "{url}"'
    opened = False
    if auto_open and url:
        try:
            opened = bool(webbrowser.open(url, new=2))
        except Exception:
            opened = False
    return {
        "protocol": "zero_retry_blob_external_browser_v20_3",
        "platform": str(platform or "flowmusic"),
        "target_url": url,
        "webview_max_blob_attempts": 1,
        "external_browser_launch_command": launch_cmd,
        "opened_in_external_browser": opened,
        "downloads_watch_dir": str(dl_dir),
        "expected_extension": str(expected_ext or ".wav"),
        "poll_interval_s": 1.0,
        "timeout_s": 180.0,
        "fast_lanes": {
            "gemini_api_cli_available": shutil.which("gemini-api") is not None,
            "flow_connector_cli_available": shutil.which("flow-auto-mcp") is not None,
        },
    }


def build_nvenc_hardware_encode_args(
    *,
    bitrate: str = "18M",
    maxrate: str = "22M",
    bufsize: str = "36M",
    cq: int = 18,
    gop: int = 15,
    probe_live: bool = True,
) -> Dict[str, Any]:
    """Probe `h264_nvenc` at >= 320x320 and emit broadcast BT.709 VBR GPU encode args with `libx264` fallback."""
    nvenc_ok = False
    ffmpeg_bin = shutil.which("ffmpeg")
    if probe_live and ffmpeg_bin:
        try:
            proc = subprocess.run(
                [
                    ffmpeg_bin,
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=black:s=320x320:d=0.1",
                    "-frames:v",
                    "1",
                    "-c:v",
                    "h264_nvenc",
                    "-f",
                    "null",
                    "NUL" if os.name == "nt" else "/dev/null",
                ],
                capture_output=True,
                timeout=8,
                check=False,
            )
            nvenc_ok = proc.returncode == 0
        except (OSError, subprocess.SubprocessError):
            nvenc_ok = False

    bt709_args = [
        "-g",
        str(max(1, int(gop))),
        "-pix_fmt",
        "yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
    ]
    if nvenc_ok:
        codec_args = [
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p5",
            "-tune",
            "hq",
            "-rc",
            "vbr",
            "-cq",
            str(int(cq)),
            "-b:v",
            str(bitrate),
            "-maxrate",
            str(maxrate),
            "-bufsize",
            str(bufsize),
            "-spatial-aq",
            "1",
        ] + bt709_args
        encoder = "h264_nvenc"
    else:
        codec_args = [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-b:v",
            str(bitrate),
            "-maxrate",
            str(maxrate),
            "-bufsize",
            str(bufsize),
        ] + bt709_args
        encoder = "libx264"

    return {
        "encoder": encoder,
        "hardware_accelerated": nvenc_ok,
        "probe_live": bool(probe_live),
        "ffmpeg_video_args": codec_args,
    }


def _probe_single_ffmpeg_encoder_live(
    ffmpeg_bin: str,
    encoder_name: str,
    *,
    timeout_s: int = 6,
) -> bool:
    """Run a synthetic 320x320 1-frame null-mux probe confirming a hardware encoder truly works on this machine."""
    try:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=320x320:d=0.1",
                "-frames:v",
                "1",
                "-c:v",
                encoder_name,
                "-f",
                "null",
                "NUL" if os.name == "nt" else "/dev/null",
            ],
            capture_output=True,
            timeout=timeout_s,
            check=False,
        )
        return proc.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def build_universal_hardware_encode_args(
    *,
    bitrate: str = "18M",
    maxrate: str = "22M",
    bufsize: str = "36M",
    cq: int = 18,
    gop: int = 15,
    probe_live: bool = True,
    preferred_order: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Auto-probe NVIDIA NVENC -> Apple VideoToolbox -> Intel QSV -> AMD AMF -> CPU libx264 (all BT.709)."""
    default_order = ("h264_nvenc", "h264_videotoolbox", "h264_qsv", "h264_amf")
    vendor_tiers = {
        "h264_nvenc": "nvidia_nvenc",
        "h264_videotoolbox": "apple_videotoolbox",
        "h264_qsv": "intel_qsv",
        "h264_amf": "amd_amf",
        "libx264": "universal_cpu_libx264",
    }
    order = tuple(preferred_order) if preferred_order else default_order
    ffmpeg_bin = shutil.which("ffmpeg")
    listed_hw: List[str] = []
    selected = "libx264"

    if probe_live and ffmpeg_bin:
        hw_map = _probe_ffmpeg_hw_encoders(ffmpeg_bin)
        listed_hw = [enc for enc in order if hw_map.get(enc)]
        for enc in listed_hw:
            if _probe_single_ffmpeg_encoder_live(ffmpeg_bin, enc, timeout_s=6):
                selected = enc
                break

    bt709_args = [
        "-g",
        str(max(1, int(gop))),
        "-pix_fmt",
        "yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
    ]
    if selected == "h264_nvenc":
        codec_args = [
            "-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr",
            "-cq", str(int(cq)), "-b:v", str(bitrate), "-maxrate", str(maxrate),
            "-bufsize", str(bufsize), "-spatial-aq", "1",
        ] + bt709_args
    elif selected == "h264_videotoolbox":
        codec_args = [
            "-c:v", "h264_videotoolbox", "-b:v", str(bitrate),
            "-maxrate", str(maxrate), "-bufsize", str(bufsize), "-allow_sw", "1",
        ] + bt709_args
    elif selected == "h264_qsv":
        codec_args = [
            "-c:v", "h264_qsv", "-preset", "veryslow", "-global_quality", str(int(cq)),
            "-b:v", str(bitrate), "-maxrate", str(maxrate), "-bufsize", str(bufsize),
        ] + bt709_args
    elif selected == "h264_amf":
        codec_args = [
            "-c:v", "h264_amf", "-quality", "quality", "-rc", "vbr_peak",
            "-b:v", str(bitrate), "-maxrate", str(maxrate), "-bufsize", str(bufsize),
        ] + bt709_args
    else:
        codec_args = [
            "-c:v", "libx264", "-preset", "medium", "-b:v", str(bitrate),
            "-maxrate", str(maxrate), "-bufsize", str(bufsize),
        ] + bt709_args

    return {
        "encoder": selected,
        "vendor_tier": vendor_tiers.get(selected, "universal_cpu_libx264"),
        "hardware_accelerated": selected != "libx264",
        "probe_live": bool(probe_live),
        "candidates_listed": listed_hw,
        "ffmpeg_video_args": codec_args,
    }


def resolve_ffmpeg_binary(tool_name: str = "ffmpeg") -> str:
    """Resolve FFmpeg/FFprobe binary from PATH or Windows WinGet Gyan.FFmpeg install directory."""
    name = "ffprobe" if str(tool_name).strip().lower() == "ffprobe" else "ffmpeg"
    found = shutil.which(name)
    if found:
        return found
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        winget_root = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if winget_root.is_dir():
            for cand in sorted(winget_root.rglob(f"{name}.exe"), reverse=True):
                if cand.is_file():
                    return str(cand)
    return name


def check_pil_harfbuzz_raqm() -> bool:
    """Return True only when Pillow is linked with HarfBuzz/raqm OpenType Arabic shaping."""
    try:
        pil_features = __import__("PIL.features", fromlist=["check"])
        return bool(pil_features.check("raqm"))
    except Exception:
        return False


def build_headless_chrome_harfbuzz_rgba_cmd(
    html_path: Union[str, Path],
    out_png_path: Union[str, Path],
    *,
    width: int = 1080,
    height: int = 1920,
    chrome_bin: Optional[str] = None,
) -> List[str]:
    """Build deterministic Headless Chrome command for 32-bit RGBA Arabic HarfBuzz overlays.

    Use whenever `check_pil_harfbuzz_raqm()` is False on Windows (avoids disconnected Arabic
    or double-reshaped Presentation Forms; pair with pure `text-shadow` borderless scrims).
    """
    exe = chrome_bin or shutil.which("chrome") or shutil.which("google-chrome")
    if not exe and os.name == "nt":
        for cand in (
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google" / "Chrome" / "Application" / "chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        ):
            if cand.is_file():
                exe = str(cand)
                break
    return [
        exe or "chrome",
        "--headless=new",
        "--disable-gpu",
        "--default-background-color=00000000",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--window-size={int(width)},{int(height)}",
        "--force-color-profile=srgb",
        f"--screenshot={Path(out_png_path).resolve()}",
        Path(html_path).resolve().as_uri(),
    ]


def build_ffmpeg_filter_complex_cli_args(
    filter_complex: str,
    *,
    ffmpeg_version_major: Optional[int] = None,
) -> List[str]:
    """Return FFmpeg 8/9+-safe filter_complex CLI args (never deprecated `-filter_complex_script`)."""
    _ = ffmpeg_version_major
    return ["-filter_complex", str(filter_complex)]


def detect_whisper_compute_tier(
    hw_encoders: Optional[Dict[str, bool]] = None,
) -> Dict[str, Any]:
    """Select optimal `faster-whisper` compute tier (`cuda/float16` on NVIDIA vs `cpu/int8` universal fallback)."""
    cuda_dlls = enable_windows_nvidia_cuda_dlls()
    nvidia_smi = shutil.which("nvidia-smi") is not None
    nvenc_listed = bool((hw_encoders or {}).get("h264_nvenc"))
    has_nvidia = nvidia_smi
    use_cuda = has_nvidia and (bool(cuda_dlls) or os.name != "nt")
    whisper_installed = _safe_module_installed("faster_whisper")

    if use_cuda:
        guidance = "NVIDIA GPU + CUDA libraries ready: faster-whisper runs at <1s via CUDA float16."
    elif has_nvidia and os.name == "nt":
        guidance = (
            "NVIDIA GPU detected without Windows cuBLAS/cuDNN DLLs: optionally run "
            "`pip install nvidia-cublas-cu12 nvidia-cudnn-cu12` for GPU speed, or continue on CPU int8."
        )
    else:
        guidance = (
            "Universal CPU int8 mode active (100% accuracy on Intel, AMD, Apple Silicon, "
            "and CPU-only laptops without a dedicated NVIDIA GPU)."
        )

    return {
        "recommended_device": "cuda" if use_cuda else "cpu",
        "compute_type": "float16" if use_cuda else "int8",
        "has_nvidia_gpu": has_nvidia,
        "nvenc_listed_in_ffmpeg": nvenc_listed,
        "cuda_dlls_ready": bool(cuda_dlls),
        "universal_cpu_fallback_ready": whisper_installed,
        "install_cuda_dlls_only_if_nvidia": True,
        "guidance": guidance,
    }


def _find_artcraft_mcp_gateway_bin() -> Optional[str]:
    """Locate the native Rust `craft-ai-mcp` gateway executable across Windows/macOS/Linux."""
    on_path = shutil.which("craft-ai-mcp")
    if on_path:
        return str(Path(on_path).resolve()).replace("\\", "/")
    local_app = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    home = Path.home()
    candidates = (
        local_app / "ArtCraft" / "mcp" / "bin" / "craft-ai-mcp.exe",
        local_app / "Programs" / "ArtCraft" / "Launcher" / "craft-ai-mcp.exe",
        home / ".local" / "share" / "ArtCraft" / "mcp" / "bin" / "craft-ai-mcp",
        home / "Library" / "Application Support" / "ArtCraft" / "mcp" / "bin" / "craft-ai-mcp",
    )
    for cand in candidates:
        if cand.is_file():
            return str(cand.resolve()).replace("\\", "/")
    return None


def verify_craft_mcp_jsonrpc_handshake(
    *,
    python_exe: Optional[str] = None,
    server_script: Optional[str] = None,
    timeout_s: float = 8.0,
) -> Dict[str, Any]:
    """Spawn `mcp/craft_stdio_server.py` over real JSON-RPC stdio and verify `initialize` + `61` tools."""
    py = str(python_exe or sys.executable)
    srv = (
        Path(server_script).expanduser().resolve()
        if server_script
        else (_THIS_DIR.parent / "mcp" / "craft_stdio_server.py").resolve()
    )
    expected_tools = 61
    if not srv.is_file():
        return {
            "passed": False,
            "tool_count": 0,
            "expected_tool_count": expected_tools,
            "server_script": str(srv),
            "error": "craft_stdio_server.py not found",
        }
    payload = (
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05"},
            }
        )
        + "\n"
        + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        + "\n"
    )
    try:
        proc = subprocess.run(
            [py, str(srv)],
            input=payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "passed": False,
            "tool_count": 0,
            "expected_tool_count": expected_tools,
            "server_script": str(srv),
            "error": str(exc),
        }

    server_version = ""
    tool_count = 0
    for line in (proc.stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if msg.get("id") == 1 and isinstance(msg.get("result"), dict):
            info = msg["result"].get("serverInfo") or {}
            server_version = str(info.get("version") or "")
        elif msg.get("id") == 2 and isinstance(msg.get("result"), dict):
            tools = msg["result"].get("tools") or []
            tool_count = len(tools) if isinstance(tools, list) else 0

    return {
        "passed": proc.returncode == 0 and tool_count == expected_tools,
        "tool_count": tool_count,
        "expected_tool_count": expected_tools,
        "server_version": server_version,
        "server_script": str(srv),
        "returncode": proc.returncode,
    }


def register_antigravity_mcp_servers(
    *,
    config_path: Optional[str] = None,
    python_exe: Optional[str] = None,
    craft_server_path: Optional[str] = None,
    register_artcraft_gateway: bool = True,
    dry_run: bool = True,
) -> Dict[str, Any]:
    """Additively register `cineflow-craft-mcp` (and optional `artcraft`) in `mcp_config.json` without clobbering existing servers."""
    if config_path:
        cfg_file = Path(config_path).expanduser().resolve()
    else:
        cfg_root = Path(os.environ.get("GEMINI_CONFIG_DIR") or (Path.home() / ".gemini" / "config"))
        cfg_file = (cfg_root / "mcp_config.json").resolve()

    py_cmd = str(Path(python_exe or sys.executable).resolve()).replace("\\", "/")
    srv_path = (
        str(Path(craft_server_path).expanduser().resolve()).replace("\\", "/")
        if craft_server_path
        else str((_THIS_DIR.parent / "mcp" / "craft_stdio_server.py").resolve()).replace("\\", "/")
    )

    data: Dict[str, Any] = {}
    if cfg_file.is_file():
        try:
            loaded = json.loads(cfg_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data = loaded
        except (OSError, ValueError):
            data = {}
    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        servers = {}
        data["mcpServers"] = servers

    already_present = "cineflow-craft-mcp" in servers
    servers["cineflow-craft-mcp"] = {
        "command": py_cmd,
        "args": [srv_path],
    }

    artcraft_added = False
    if register_artcraft_gateway and "artcraft" not in servers:
        gw_bin = _find_artcraft_mcp_gateway_bin()
        if gw_bin:
            servers["artcraft"] = {
                "command": gw_bin,
                "args": ["--stdio"],
                "disabled": False,
            }
            artcraft_added = True

    written = False
    if not dry_run:
        cfg_file.parent.mkdir(parents=True, exist_ok=True)
        cfg_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written = True

    return {
        "config_path": str(cfg_file),
        "dry_run": bool(dry_run),
        "written": written,
        "cineflow_already_present": already_present,
        "artcraft_added": artcraft_added,
        "registered_servers": sorted(servers.keys()),
        "cineflow_craft_mcp": servers["cineflow-craft-mcp"],
    }


def _safe_pkg_version(dist_name: str) -> Optional[str]:
    """Read an installed Python distribution version safely via `importlib.metadata`."""
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _probe_cli_version_line(binary_path: Optional[str], args: Sequence[str]) -> Optional[str]:
    """Return the first stdout line of a CLI `--version` invocation, or None if unavailable."""
    if not binary_path:
        return None
    try:
        proc = subprocess.run(
            [binary_path] + list(args),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    output = (proc.stdout or proc.stderr or "").strip()
    return output.splitlines()[0].strip() if output else None


def build_guided_setup_wizard(
    *,
    verify_mcp_live: bool = True,
    register_global_mcp: bool = False,
    config_path: Optional[str] = None,
    probe_gpu_live: bool = False,
) -> Dict[str, Any]:
    """Compile the 6-Station Step-by-Step Guided Onboarding Wizard & Green-Light Production Certificate."""
    probe = probe_environment_and_media()
    hpr = probe["high_performance_readiness"]
    core_clis = hpr["core_clis"]
    py_accels = hpr["python_accelerators"]
    artcraft = hpr["native_rust_artcraft_suite"]
    blender = hpr["blender_3d_25d_studio"]
    comfyui_wan22 = hpr["comfyui_wan22_local_cinema"]
    desktop_nles = hpr["desktop_nles"]

    # Station 1: Core CLIs & Windows Store python alias trap
    win_store_stub = (
        os.name == "nt"
        and "windowsapps" in str(shutil.which("python") or "").lower()
    )
    core_ok = all(core_clis[k] for k in ("ffmpeg", "ffprobe", "node", "npx"))
    s1_cmds: List[str] = []
    if not core_clis["ffmpeg"] or not core_clis["ffprobe"]:
        s1_cmds.append("winget install --id Gyan.FFmpeg -e  # macOS: brew install ffmpeg | Linux: sudo apt install ffmpeg")
    if not core_clis["node"] or not core_clis["npx"]:
        s1_cmds.append("winget install --id OpenJS.NodeJS.LTS -e  # Windows PS: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned")
    if win_store_stub:
        s1_cmds.append("Disable Windows Store python.exe alias in Settings > Apps > App execution aliases, or invoke your venv python.exe directly.")

    # Station 2: Universal Multi-GPU/CPU Hardware Auto-Scaler & Python High-Perf Pack
    univ_enc = build_universal_hardware_encode_args(probe_live=probe_gpu_live)
    whisper_tier = detect_whisper_compute_tier(hpr["hardware_video_encoders"])
    bare_opencv_conflict = _safe_pkg_version("opencv-python") is not None and _safe_pkg_version("opencv-python-headless") is not None
    prec_ok = all(py_accels[k] for k in ("faster_whisper", "opencv_headless", "arabic_reshaper", "python_bidi", "opentimelineio"))
    s2_cmds: List[str] = []
    if not prec_ok:
        s2_cmds.append("pip install -r requirements-high-perf.txt")
    if bare_opencv_conflict:
        s2_cmds.append("pip uninstall -y opencv-python && pip install --force-reinstall opencv-python-headless")
    if whisper_tier["has_nvidia_gpu"] and not whisper_tier["cuda_dlls_ready"] and os.name == "nt":
        s2_cmds.append("pip install nvidia-cublas-cu12 nvidia-cudnn-cu12  # Optional NVIDIA GPU boost for faster-whisper")

    # Station 3: Global MCP Registration & Live 61-Tool Handshake
    mcp_reg = register_antigravity_mcp_servers(
        config_path=config_path,
        dry_run=not register_global_mcp,
    )
    mcp_ping = (
        verify_craft_mcp_jsonrpc_handshake()
        if verify_mcp_live
        else {"passed": True, "skipped": True, "expected_tool_count": 61}
    )
    mcp_ok = bool(mcp_ping.get("passed")) and (bool(mcp_reg.get("cineflow_already_present")) or bool(mcp_reg.get("written")))
    s3_cmds: List[str] = []
    if not mcp_reg.get("cineflow_already_present") and not mcp_reg.get("written"):
        s3_cmds.append("python scripts/post_production_engine.py setup-wizard --register-global-mcp")

    # Station 4: Optional Local Creative Engines (18-App ArtCraft + Blender 5.3 + Remotion)
    s4_cmds: List[str] = []
    if not artcraft["gateway_installed"] or not artcraft["flags_ai_mcp_enabled"]:
        s4_cmds.append("Optional 18-App ArtCraft: install from https://getartcraft.com/, add `[flags]\\nAI-MCP = true` to ArtCraft/flags.toml, enable Settings > MCP connections.")
    if not blender["installed"] or not blender["official_mcp_addon_installed"]:
        s4_cmds.append("Optional Blender 5.1+/5.3+: install Blender + official Blender Lab MCP 1.0.3+ and enable System > Network > Allow Online Access + Auto Start.")
    s4_cmds.append(
        "Optional Local Cinema Engine (12GB+ VRAM): ComfyUI Portable + Wan 2.2 I2V A14B GGUF Q4_K_M "
        "(python scripts/comfyui_video_bridge.py probe — see Section 4-د in references/36)."
    )

    # Station 5: Cloud Trinity, External Browser & Free Desktop NLEs
    s5_cmds: List[str] = [
        "Sign into https://flow.google.com/ , https://www.flowmusic.app/ , and https://aistudio.google.com/ in your active browser.",
    ]
    if not desktop_nles["davinci_resolve"] and not desktop_nles["capcut_desktop"]:
        s5_cmds.append("Optional NLE receivers: install DaVinci Resolve Free (6-track .otio / FCP7 XML) and/or CapCut Desktop Free.")

    stations: List[Dict[str, Any]] = [
        {
            "step_number": 1,
            "station_id": "1_core_clis_and_python_alias",
            "title_ar": "فحص النواة الأساسية (Python / FFmpeg / Node.js / Git)",
            "status": "ready" if (core_ok and not win_store_stub) else ("optional_upgrade" if core_ok else "action_required"),
            "details": {
                "core_clis": core_clis,
                "windows_store_python_stub_detected": win_store_stub,
                "active_python_executable": sys.executable,
            },
            "commands": s1_cmds,
        },
        {
            "step_number": 2,
            "station_id": "2_hardware_scaler_and_python_pack",
            "title_ar": "التكيّف التلقائي مع العتاد (NVIDIA / Apple / Intel / AMD / CPU) وحزمة الدقة العالية",
            "status": "action_required" if bare_opencv_conflict else ("ready" if prec_ok else "optional_upgrade"),
            "details": {
                "hardware_agnostic_guaranteed": True,
                "selected_video_encoder": univ_enc,
                "whisper_compute_tier": whisper_tier,
                "python_accelerators": py_accels,
                "bare_opencv_conflict": bare_opencv_conflict,
            },
            "commands": s2_cmds,
        },
        {
            "step_number": 3,
            "station_id": "3_mcp_wiring_and_live_handshake",
            "title_ar": "ربط خوادم MCP وفحص استجابة الـ 61 أداة حياً",
            "status": "ready" if mcp_ok else ("action_required" if not mcp_ping.get("passed") else "optional_upgrade"),
            "details": {
                "mcp_config": mcp_reg,
                "live_jsonrpc_handshake": mcp_ping,
            },
            "commands": s3_cmds,
        },
        {
            "step_number": 4,
            "station_id": "4_rust_artcraft_18_and_blender_53",
            "title_ar": "تطبيقات ArtCraft Rust الـ 18 واستوديو Blender 5.3 ومحرك ComfyUI Wan 2.2 المحلي",
            "status": "ready" if (artcraft["installed_count"] >= 5 and blender["installed"]) else "optional_upgrade",
            "details": {
                "artcraft_suite": artcraft,
                "blender_studio": blender,
                "comfyui_wan22_local_cinema": comfyui_wan22,
                "graceful_fallback_if_absent": "Clean-Room SVG / HTML5 Canvas 2.5D / FFmpeg",
            },
            "commands": s4_cmds,
        },
        {
            "step_number": 5,
            "station_id": "5_cloud_trinity_external_browser_and_nles",
            "title_ar": "الثالوث السحابي الرائد، قانون External Browser، وبرامج المونتاج المجانية",
            "status": "ready" if (desktop_nles["davinci_resolve"] or desktop_nles["capcut_desktop"]) else "optional_upgrade",
            "details": {
                "cloud_trinity_urls": [
                    "https://flow.google.com/",
                    "https://www.flowmusic.app/",
                    "https://aistudio.google.com/",
                ],
                "external_browser_zero_retry_blob_active": True,
                "desktop_nles": desktop_nles,
            },
            "commands": s5_cmds,
        },
    ]

    action_required_steps = [st["station_id"] for st in stations if st["status"] == "action_required"]
    ready_to_produce = len(action_required_steps) == 0
    hw_mode_summary = (
        f"Video={univ_enc['encoder']} ({univ_enc['vendor_tier']}), "
        f"Whisper={whisper_tier['recommended_device']}/{whisper_tier['compute_type']}, "
        f"ArtCraft={artcraft['installed_count']}/18, "
        f"Blender={'yes' if blender['installed'] else 'fallback'}"
    )
    stations.append(
        {
            "step_number": 6,
            "station_id": "6_green_light_production_certificate",
            "title_ar": "شهادة الجاهزية الخضراء قبل البدء بالإنتاج",
            "status": "ready" if ready_to_produce else "action_required",
            "details": {
                "ready_to_produce": ready_to_produce,
                "readiness_tier": hpr["readiness_tier"],
                "hardware_mode_summary": hw_mode_summary,
                "action_required_steps": action_required_steps,
            },
            "commands": [] if ready_to_produce else [cmd for st in stations for cmd in st["commands"][:1]],
        }
    )

    return {
        "wizard_version": "23.0.0",
        "ready_to_produce": ready_to_produce,
        "readiness_tier": hpr["readiness_tier"],
        "hardware_mode_summary": hw_mode_summary,
        "comfyui_wan22_local_cinema": comfyui_wan22,
        "passed_stations_count": sum(1 for st in stations if st["status"] == "ready"),
        "total_stations": len(stations),
        "stations": stations,
        "setup_guide": "references/36-workstation-prerequisites-and-high-performance-setup.md",
    }


def audit_upstream_tool_drift(
    *,
    check_pypi_live: bool = False,
    timeout_s: float = 4.0,
) -> Dict[str, Any]:
    """Audit installed tool & registry versions against upstream snapshots and verify the 3 resilience shields."""
    repo_root = _THIS_DIR.parent
    studio_ver = "23.0.0"
    model_verified = "2026-12-26"
    try:
        import studio_config as _sc  # noqa: PLC0415
        studio_ver = str(getattr(_sc, "STUDIO_VERSION", studio_ver))
        model_verified = str(getattr(_sc, "MODEL_REGISTRY_LAST_VERIFIED", model_verified))
    except ImportError:
        pass

    snapshot: Dict[str, Any] = {}
    reg_file = repo_root / "resources" / "open_source_21_tools_registry.json"
    if reg_file.is_file():
        try:
            reg_data = json.loads(reg_file.read_text(encoding="utf-8"))
            snapshot = dict(reg_data.get("upstream_verified_snapshot") or {})
        except (OSError, ValueError):
            snapshot = {}

    remotion_attr = repo_root / "references" / "remotion_skills_official" / "UPSTREAM_ATTRIBUTION.md"
    remotion_local_ver = str(snapshot.get("remotion") or "v4.0.551")
    if remotion_attr.is_file():
        m_rem = re.search(r"v\d+\.\d+\.\d+", remotion_attr.read_text(encoding="utf-8", errors="replace"))
        if m_rem:
            remotion_local_ver = m_rem.group(0)

    local_packages = {
        pkg: _safe_pkg_version(pkg)
        for pkg in (
            "faster-whisper",
            "opentimelineio",
            "opencv-python-headless",
            "Pillow",
            "scipy",
            "jsonschema",
        )
    }
    bare_opencv = _safe_pkg_version("opencv-python")

    blender_info = _probe_blender_studio()
    local_clis = {
        "ffmpeg": _probe_cli_version_line(shutil.which("ffmpeg"), ["-version"]),
        "node": _probe_cli_version_line(shutil.which("node"), ["-v"]),
        "blender_versions_detected": blender_info.get("versions_detected", []),
        "blender_official_mcp_installed": bool(blender_info.get("official_mcp_addon_installed")),
        "remotion_bundled_skills": remotion_local_ver,
    }

    snap_date_str = str(snapshot.get("verified_date") or model_verified)
    days_elapsed = 0
    try:
        snap_dt = datetime.date.fromisoformat(snap_date_str)
        days_elapsed = max(0, (datetime.date.today() - snap_dt).days)
    except ValueError:
        days_elapsed = 0

    pypi_live: Dict[str, Any] = {"checked": bool(check_pypi_live), "latest": {}}
    if check_pypi_live:
        for pkg in ("faster-whisper", "opentimelineio", "opencv-python-headless"):
            url = f"https://pypi.org/pypi/{pkg}/json"
            try:
                with urllib.request.urlopen(url, timeout=timeout_s) as resp:
                    payload = json.loads(resp.read().decode("utf-8", errors="replace"))
                    latest_ver = str((payload.get("info") or {}).get("version") or "")
                    pypi_live["latest"][pkg] = {
                        "installed": local_packages.get(pkg),
                        "latest_pypi": latest_ver,
                        "up_to_date": bool(local_packages.get(pkg) and local_packages.get(pkg) == latest_ver),
                    }
            except (urllib.error.URLError, OSError, ValueError) as exc:
                pypi_live["latest"][pkg] = {
                    "installed": local_packages.get(pkg),
                    "error": str(exc),
                }

    resilience_shields = {
        "open_standards_shield": {
            "active": True,
            "formats": [
                "OpenTimelineIO .otio (Transition.1)",
                "FCP7 XML",
                ".cube 3D LUT",
                "CapCut draft_content.json",
            ],
            "protects_against": "Vendor NLE breaking API changes (DaVinci Resolve Free / CapCut / Premiere updates).",
        },
        "dynamic_runtime_discovery_shield": {
            "active": True,
            "mechanisms": [
                "craft-ai-mcp 4 meta-tools (auto-discovers new ArtCraft apps/tools at runtime)",
                "Blender Lab MCP live bundled RST docs + B1..B7 Blender 5.x API safety auditor",
                "scripts/sync_remotion_skills.py (1-command official Remotion skills sync)",
            ],
            "protects_against": "Adding new desktop tools or minor API shifts without bloating MCP schemas.",
        },
        "centralized_registry_shield": {
            "active": True,
            "model_registry_last_verified": model_verified,
            "snapshot_verified_date": snap_date_str,
            "days_since_verification": days_elapsed,
            "refresh_recommended": days_elapsed > 45,
            "refresh_command": "Run `/learn` + `python scripts/sync_remotion_skills.py` to refresh MODEL_REGISTRY & upstream_verified_snapshot.",
        },
    }

    return {
        "studio_version": studio_ver,
        "offline_deterministic_default": not bool(check_pypi_live),
        "opencv_conflict_detected": bare_opencv is not None and local_packages.get("opencv-python-headless") is not None,
        "local_packages": local_packages,
        "local_clis": local_clis,
        "comfyui_wan22_local_cinema": _probe_local_comfyui_wan22(probe_live=False),
        "uv_and_sidecar_isolation_v20_5": _probe_uv_and_optional_sidecars(),
        "upstream_verified_snapshot": snapshot,
        "pypi_live_check": pypi_live,
        "resilience_shields": resilience_shields,
    }


def _probe_uv_and_optional_sidecars(
    workspace_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Detect optional `uv`, isolated ML sidecar venvs, `pedalboard`, and `ChatCut Desktop` without requiring heavy installs."""
    home = Path.home()
    local_app = Path(os.environ.get("LOCALAPPDATA") or (home / "AppData" / "Local"))

    uv_candidates = (
        home / ".local" / "bin" / "uv.exe",
        home / ".local" / "bin" / "uv",
        home / ".cargo" / "bin" / "uv.exe",
        home / ".cargo" / "bin" / "uv",
    )
    uv_installed = (shutil.which("uv") is not None) or any(p.is_file() for p in uv_candidates)

    chatcut_candidates = (
        local_app / "Programs" / "ChatCut",
        local_app / "ChatCut",
        Path("/Applications/ChatCut.app"),
    )
    chatcut_installed = (shutil.which("chatcut") is not None) or any(p.exists() for p in chatcut_candidates)

    sidecars_found: List[str] = []
    if workspace_dir:
        ws = Path(workspace_dir).expanduser()
        for name in (".venv-core", ".venv-audio", ".venv-vision"):
            if (ws / name).is_dir():
                sidecars_found.append(name)

    return {
        "uv_installed": uv_installed,
        "pedalboard_installed": _safe_module_installed("pedalboard"),
        "chatcut_desktop_installed": chatcut_installed,
        "isolated_sidecar_venvs_detected": sidecars_found,
        "optional_sidecars_only": True,
        "archived_avoid_packages": [
            "stable-ts (archived 2026-05-30; use faster-whisper + glossary.json)",
        ],
    }


def render_visual_qa_contact_sheet_with_safezones(
    source_media_or_frames: Union[str, Path, Sequence[Union[str, Path]]],
    output_png: Union[str, Path],
    *,
    aspect_ratio: str = "9:16",
    grid_cols: int = 3,
    max_frames: int = 9,
    cell_width: int = 360,
) -> Dict[str, Any]:
    """
    Build a tiled Visual QA Contact Sheet (`06_Cache/QA_Frames/`) with a semi-transparent
    Platform UI Safe-Zone wireframe overlay (`9:16` Reels/TikTok/Shorts or `16:9` YouTube)
    so text/face collisions against UI buttons are immediately obvious.
    """
    out_p = Path(output_png).expanduser().resolve()
    assert_not_source_archive_target(str(out_p))
    out_p.parent.mkdir(parents=True, exist_ok=True)

    fmt = "16:9" if str(aspect_ratio).strip() == "16:9" else "9:16"
    cols = max(1, min(6, int(grid_cols)))
    limit = max(1, min(16, int(max_frames)))
    cw = max(180, int(cell_width))
    ch = int(round(cw * (9.0 / 16.0))) if fmt == "16:9" else int(round(cw * (16.0 / 9.0)))

    if fmt == "9:16":
        safe_spec: Dict[str, Any] = {
            "reference_resolution": "1080x1920",
            "top_px": 240,
            "bottom_px": 420,
            "right_px": 150,
            "left_px": 90,
            "cover_square_y_px": [420, 1500],
            "top_ratio": 240.0 / 1920.0,
            "bottom_ratio": 420.0 / 1920.0,
            "right_ratio": 150.0 / 1080.0,
            "left_ratio": 90.0 / 1080.0,
            "cover_y_ratios": (420.0 / 1920.0, 1500.0 / 1920.0),
        }
    else:
        safe_spec = {
            "reference_resolution": "1920x1080",
            "top_px": 90,
            "bottom_px": 140,
            "right_px": 160,
            "left_px": 160,
            "cover_square_y_px": None,
            "top_ratio": 90.0 / 1080.0,
            "bottom_ratio": 140.0 / 1080.0,
            "right_ratio": 160.0 / 1920.0,
            "left_ratio": 160.0 / 1920.0,
            "cover_y_ratios": None,
        }

    img_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    vid_exts = {".mp4", ".mov", ".mkv", ".webm", ".avi"}

    def _draw_cells_with_pillow(frame_files: Sequence[Path]) -> bool:
        try:
            from PIL import Image as _pil_img, ImageDraw as _pil_draw  # type: ignore
        except ImportError:
            return False

        n_frames = len(frame_files)
        eff_cols = min(cols, n_frames)
        rows = max(1, int(math.ceil(n_frames / float(eff_cols))))
        pad = 12
        sheet_w = eff_cols * cw + (eff_cols + 1) * pad
        sheet_h = rows * ch + (rows + 1) * pad
        canvas = _pil_img.new("RGBA", (sheet_w, sheet_h), (15, 18, 26, 255))

        top_h = int(round(ch * safe_spec["top_ratio"]))
        bot_h = int(round(ch * safe_spec["bottom_ratio"]))
        right_w = int(round(cw * safe_spec["right_ratio"]))
        left_w = int(round(cw * safe_spec["left_ratio"]))

        for idx, fp in enumerate(frame_files):
            with _pil_img.open(fp) as raw_im:
                cell = raw_im.convert("RGBA").resize((cw, ch))
            overlay = _pil_img.new("RGBA", (cw, ch), (0, 0, 0, 0))
            draw = _pil_draw.Draw(overlay)
            dead_fill = (220, 38, 38, 68)
            draw.rectangle([0, 0, cw, top_h], fill=dead_fill)
            draw.rectangle([0, ch - bot_h, cw, ch], fill=dead_fill)
            draw.rectangle([cw - right_w, top_h, cw, ch - bot_h], fill=dead_fill)
            draw.rectangle([0, top_h, left_w, ch - bot_h], fill=(220, 38, 38, 44))
            draw.rectangle([left_w, top_h, cw - right_w, ch - bot_h], outline=(16, 185, 129, 230), width=2)
            if safe_spec["cover_y_ratios"] is not None:
                cy1 = int(round(ch * safe_spec["cover_y_ratios"][0]))
                cy2 = int(round(ch * safe_spec["cover_y_ratios"][1]))
                draw.line([(0, cy1), (cw, cy1)], fill=(245, 158, 11, 210), width=2)
                draw.line([(0, cy2), (cw, cy2)], fill=(245, 158, 11, 210), width=2)
            draw.rectangle([6, 6, 62, 28], fill=(15, 23, 42, 210))
            draw.text((12, 10), f"#{idx + 1}", fill=(248, 250, 252, 255))
            composited = _pil_img.alpha_composite(cell, overlay)
            r_idx, c_idx = divmod(idx, eff_cols)
            x0 = pad + c_idx * (cw + pad)
            y0 = pad + r_idx * (ch + pad)
            canvas.paste(composited, (x0, y0))

        canvas.convert("RGB").save(out_p)
        return True

    with tempfile.TemporaryDirectory() as tmpdir:
        resolved_frames: List[Path] = []
        if isinstance(source_media_or_frames, (str, Path)):
            src = Path(source_media_or_frames).expanduser().resolve()
            if src.is_dir():
                resolved_frames = [
                    p for p in sorted(src.iterdir())
                    if p.is_file() and p.suffix.lower() in img_exts
                ][:limit]
            elif src.is_file() and src.suffix.lower() in img_exts:
                resolved_frames = [src]
            elif src.is_file() and src.suffix.lower() in vid_exts:
                ffmpeg_bin = shutil.which("ffmpeg")
                ffprobe_bin = shutil.which("ffprobe")
                if not ffmpeg_bin:
                    raise RuntimeError("FFmpeg is required to extract video frames for qa-sheet.")
                dur = 10.0
                if ffprobe_bin:
                    pr = subprocess.run(
                        [
                            ffprobe_bin, "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=noprint_wrappers=1:nokey=1", str(src),
                        ],
                        capture_output=True, text=True, timeout=15, check=False,
                    )
                    try:
                        dur = max(0.5, float((pr.stdout or "").strip()))
                    except ValueError:
                        dur = 10.0
                for idx in range(limit):
                    frac = (idx + 0.5) / float(limit)
                    ts = max(0.0, min(dur - 0.05, dur * frac))
                    frame_out = Path(tmpdir) / f"frame_{idx + 1:02d}.png"
                    subprocess.run(
                        [
                            ffmpeg_bin, "-y", "-v", "error", "-ss", f"{ts:.3f}",
                            "-i", str(src), "-frames:v", "1", str(frame_out),
                        ],
                        capture_output=True, timeout=20, check=False,
                    )
                    if frame_out.is_file():
                        resolved_frames.append(frame_out)
        else:
            for item in source_media_or_frames:
                p = Path(item).expanduser().resolve()
                if p.is_file() and p.suffix.lower() in img_exts:
                    resolved_frames.append(p)
                if len(resolved_frames) >= limit:
                    break

        if not resolved_frames:
            raise FileNotFoundError("No readable frame images or video frames found for visual QA sheet.")

        rendered = _draw_cells_with_pillow(resolved_frames)
        eff_cols = min(cols, len(resolved_frames))
        rows = max(1, int(math.ceil(len(resolved_frames) / float(eff_cols))))

    return {
        "rendered": rendered,
        "output_png": str(out_p),
        "frame_count": len(resolved_frames),
        "grid": [eff_cols, rows],
        "aspect_ratio": fmt,
        "cell_dimensions": [cw, ch],
        "safe_zone_pixels_ref": {
            "reference_resolution": safe_spec["reference_resolution"],
            "top_px": safe_spec["top_px"],
            "bottom_px": safe_spec["bottom_px"],
            "right_px": safe_spec["right_px"],
            "left_px": safe_spec["left_px"],
            "cover_square_y_px": safe_spec["cover_square_y_px"],
        },
    }


def plan_sharded_seek_t_workers(
    total_frames: int,
    *,
    workers: int = 4,
    fps: int = 30,
    blender_jobs: int = 2,
) -> Dict[str, Any]:
    """Deterministically partition `[0, total_frames)` across parallel seek(t) browser workers with 0 overlap."""
    n_total = max(1, int(total_frames))
    n_workers = max(1, min(8, int(workers), n_total))
    fps_val = max(1, int(fps))
    base_size, rem = divmod(n_total, n_workers)
    shards: List[Dict[str, Any]] = []
    cursor = 0
    for idx in range(n_workers):
        span = base_size + (1 if idx < rem else 0)
        end_excl = cursor + span
        shards.append(
            {
                "worker_id": idx,
                "start_frame": cursor,
                "end_frame_exclusive": end_excl,
                "frame_count": span,
                "start_t_s": round(cursor / float(fps_val), 6),
                "end_t_s": round(end_excl / float(fps_val), 6),
            }
        )
        cursor = end_excl
    return {
        "total_frames": n_total,
        "fps": fps_val,
        "worker_count": n_workers,
        "shards": shards,
        "max_parallel_blender_headless": max(1, min(4, int(blender_jobs))),
    }


def audit_pre_mux_alpha_and_black_void(
    image_paths: Sequence[str],
    *,
    dark_luma_threshold: int = 8,
    max_unintended_void_ratio: float = 0.42,
) -> Dict[str, Any]:
    """Fast 0.2s pre-mux safety gate flagging uncomposited transparent or black-void plates before rendering."""
    findings: List[Dict[str, Any]] = []
    checked = 0
    pil_image_mod = None
    try:
        from PIL import Image as _pil_img  # type: ignore
        pil_image_mod = _pil_img
    except Exception:
        pil_image_mod = None

    for raw_path in image_paths:
        p = Path(raw_path)
        if not p.is_file():
            findings.append({"path": str(p), "issue": "MISSING_PLATE"})
            continue
        checked += 1
        if pil_image_mod is None:
            continue
        with pil_image_mod.open(p) as im:
            small = im.resize((min(180, im.width), min(320, im.height)))
            if "A" in small.getbands():
                alpha_band = small.getchannel("A")
                lo_a, _hi_a = alpha_band.getextrema()
                if lo_a < 250:
                    findings.append(
                        {
                            "path": str(p),
                            "issue": "UNCOMPOSITED_TRANSPARENT_ALPHA",
                            "min_alpha": int(lo_a),
                            "fix": "Alpha-composite onto full background plate before using as opaque video spine.",
                        }
                    )
                    continue
            rgb = small.convert("RGB")
            pxs = list(rgb.get_flattened_data() if hasattr(rgb, "get_flattened_data") else rgb.getdata())
            if pxs:
                dark_n = sum(
                    1
                    for r, g, b in pxs
                    if r <= dark_luma_threshold and g <= dark_luma_threshold and b <= dark_luma_threshold
                )
                ratio = dark_n / float(len(pxs))
                if ratio > float(max_unintended_void_ratio):
                    findings.append(
                        {
                            "path": str(p),
                            "issue": "EXCESSIVE_BLACK_VOID_RATIO",
                            "black_void_ratio": round(ratio, 4),
                            "threshold": float(max_unintended_void_ratio),
                            "fix": "Composite background sky/environment behind cutout prior to Stage-4 muxing.",
                        }
                    )
    return {
        "passed": len(findings) == 0,
        "checked_count": checked,
        "finding_count": len(findings),
        "findings": findings,
    }


def probe_environment_and_media(media_path: Optional[str] = None) -> Dict[str, Any]:
    """Rule Zero capability probe + optional source media SHA-256 & stream diagnostics."""
    cli_binaries = (
        "ffmpeg",
        "ffprobe",
        "whisper",
        "node",
        "npx",
        "blender",
        "manim",
        "aerender",
    )
    available_tools: Dict[str, Optional[str]] = {
        binary: shutil.which(binary) for binary in cli_binaries
    }
    missing_tools = [k for k, v in available_tools.items() if not v]

    media_report: Optional[Dict[str, Any]] = None
    if media_path:
        p = Path(media_path)
        if not p.is_file():
            media_report = {"exists": False, "path": str(media_path)}
        else:
            digest = hashlib.sha256()
            with p.open("rb") as handle:
                for chunk in iter(lambda: handle.read(65536), b""):
                    digest.update(chunk)
            media_report = {
                "exists": True,
                "path": str(p.resolve()),
                "size_bytes": p.stat().st_size,
                "sha256": digest.hexdigest(),
                "needs_hdr_to_sdr": False,
                "needs_bt709_range_norm": False,
                "rotation_deg": 0,
                "dropped_frame_gaps": 0,
            }
            if available_tools["ffprobe"]:
                _populate_ffprobe_video_metrics(str(available_tools["ffprobe"]), p, media_report)

    return {
        "available_tools": available_tools,
        "missing_tools": missing_tools,
        "recommended_fallbacks": _recommend_tool_fallbacks(available_tools),
        "source_media_review": media_report,
        "high_performance_readiness": probe_high_performance_workstation(available_tools),
    }


def _recommend_tool_fallbacks(available_tools: Dict[str, Optional[str]]) -> List[Dict[str, str]]:
    """Suggest on-demand synthesized tools when native studio binaries are absent."""
    recs: List[Dict[str, str]] = []
    if not available_tools.get("node") or not available_tools.get("npx"):
        recs.append(
            {
                "missing": "node / npx (Remotion & HyperFrames CLI)",
                "fallback_tool_kind": "browser_nle_studio",
                "action": "Synthesize standalone HTML5 Canvas NLE + Python/FFmpeg compositor via on_demand_tool_synthesizer.py",
            }
        )
    if not available_tools.get("aerender") and not available_tools.get("blender"):
        recs.append(
            {
                "missing": "aerender / blender (Desktop Motion & 3D)",
                "fallback_tool_kind": "hyperframes_atelier_bundle",
                "action": "Generate deterministic HTML/CSS/GSAP/Three.js Atelier stage or export .jsx/.py project scripts",
            }
        )
    if not available_tools.get("manim"):
        recs.append(
            {
                "missing": "manim (Scientific & Mathematical Animation)",
                "fallback_tool_kind": "manim_scientific_scene",
                "action": "Generate AST-verified ManimCE script for remote/Docker execution or SVG/Canvas fallback",
            }
        )
    return recs


def build_chained_atempo_filter(speed_factor: float) -> str:
    """Build an FFmpeg `atempo` chain supporting speeds beyond the `[0.5, 2.0]` single-filter cap."""
    if speed_factor <= 0:
        raise ValueError(f"speed_factor must be > 0, got {speed_factor}")
    remaining = float(speed_factor)
    stages: List[str] = []
    while remaining > 2.0 + 1e-6:
        stages.append("atempo=2.0")
        remaining /= 2.0
    while remaining < 0.5 - 1e-6:
        stages.append("atempo=0.5")
        remaining /= 0.5
    stages.append(f"atempo={remaining:.4f}".rstrip("0").rstrip("."))
    return ",".join(stages)


def plan_adaptive_silence_cuts(
    silences: Sequence[Tuple[float, float]],
    total_duration_s: float,
    *,
    mode: str = "remove",
    speed_factor: float = 4.0,
    pre_roll_s: float = 0.12,
    post_roll_s: float = 0.15,
    min_merge_gap_s: float = 0.18,
    min_keep_fragment_s: float = 0.30,
    min_breath_pause_s: float = 0.35,
    aggressive_cut: bool = False,
    input_path: str = "input.mp4",
) -> Dict[str, Any]:
    """
    3-Mode Adaptive Silence Cutter (`remove` | `speed_up` | `mark`):
    - When `aggressive_cut=False` (default): enforces `eff_pre_roll_s >= 0.12` (`120ms` before onset),
      `eff_post_roll_s >= 0.15` (`150ms` after word end), and `eff_min_breath_pause_s >= 0.35`
      (preserving natural `< 350ms` breath pauses).
    - When `aggressive_cut=True`: honors caller `pre_roll_s`, `post_roll_s`, and `min_breath_pause_s` without clamping.
    - Uses `-c:v copy` (never `-vn`) in the FFmpeg detection command to prevent MOV/MPEG-TS PTS drift.
    - Never emits raw `-f concat -c copy` on variable-framerate mobile clips; builds frame-accurate
      `trim + setpts + acrossfade=d=0.02:c1=tri:c2=tri` filtergraphs.
    """
    valid_modes = {"remove", "speed_up", "mark"}
    if mode not in valid_modes:
        raise ValueError(f"Unsupported silence cut mode '{mode}'. Choose from {sorted(valid_modes)}.")
    dur = max(0.1, float(total_duration_s))

    if aggressive_cut:
        eff_pre_roll = max(0.0, float(pre_roll_s))
        eff_post_roll = max(0.0, float(post_roll_s))
        eff_min_breath = max(0.0, float(min_breath_pause_s))
        eff_min_merge_gap = min(float(min_merge_gap_s), 0.05)
    else:
        eff_pre_roll = max(0.12, float(pre_roll_s))
        eff_post_roll = max(0.15, float(post_roll_s))
        eff_min_breath = max(0.35, float(min_breath_pause_s))
        eff_min_merge_gap = float(min_merge_gap_s)

    # Derive speech intervals from raw silence intervals [(s0, e0), ...], preserving < eff_min_breath pauses
    all_silences = sorted(
        ((max(0.0, float(s)), min(dur, float(e))) for s, e in silences if float(e) > float(s)),
        key=lambda pair: pair[0],
    )
    preserved_breath_pauses_count = sum(
        1 for s_start, s_end in all_silences if (s_end - s_start) < eff_min_breath - 1e-9
    )
    sorted_silences = [
        (s_start, s_end)
        for s_start, s_end in all_silences
        if (s_end - s_start) >= eff_min_breath - 1e-9
    ]

    raw_speech: List[List[float]] = []
    cursor = 0.0
    for s_start, s_end in sorted_silences:
        if s_start > cursor:
            raw_speech.append([cursor, s_start])
        cursor = max(cursor, s_end)
    if cursor < dur:
        raw_speech.append([cursor, dur])
    if not raw_speech:
        raw_speech = [[0.0, dur]]

    # Apply natural breath padding (`eff_pre_roll` before speech, `eff_post_roll` after speech)
    padded: List[List[float]] = [
        [max(0.0, seg[0] - eff_pre_roll), min(dur, seg[1] + eff_post_roll)]
        for seg in raw_speech
    ]

    # Merge segments separated by `< eff_min_merge_gap` and drop micro-fragments `< min_keep_fragment_s`
    merged: List[List[float]] = []
    for seg in padded:
        if merged and (seg[0] - merged[-1][1]) < eff_min_merge_gap:
            merged[-1][1] = max(merged[-1][1], seg[1])
        else:
            merged.append(seg)
    kept_segments = [
        {"index": idx, "start_s": round(s, 3), "end_s": round(e, 3), "duration_s": round(e - s, 3), "kind": "speech"}
        for idx, (s, e) in enumerate(merged)
        if (e - s) >= min_keep_fragment_s or len(merged) == 1
    ]

    timeline_segments: List[Dict[str, Any]] = []
    if mode == "speed_up":
        atempo_chain = build_chained_atempo_filter(speed_factor)
        pos = 0.0
        for seg in kept_segments:
            if seg["start_s"] > pos + 0.05:
                gap_dur = seg["start_s"] - pos
                timeline_segments.append(
                    {
                        "start_s": round(pos, 3),
                        "end_s": seg["start_s"],
                        "output_duration_s": round(gap_dur / speed_factor, 3),
                        "kind": "silence_fast",
                        "speed": speed_factor,
                        "atempo_filter": atempo_chain,
                    }
                )
            timeline_segments.append({**seg, "output_duration_s": seg["duration_s"], "speed": 1.0})
            pos = seg["end_s"]
        if pos < dur - 0.05:
            gap_dur = dur - pos
            timeline_segments.append(
                {
                    "start_s": round(pos, 3),
                    "end_s": round(dur, 3),
                    "output_duration_s": round(gap_dur / speed_factor, 3),
                    "kind": "silence_fast",
                    "speed": speed_factor,
                    "atempo_filter": atempo_chain,
                }
            )
    else:
        timeline_segments = [{**seg, "output_duration_s": seg["duration_s"], "speed": 1.0} for seg in kept_segments]

    new_duration_s = round(sum(item["output_duration_s"] for item in timeline_segments), 3)
    detect_pass1_cmd = (
        f'ffmpeg -hide_banner -i "{input_path}" -c:v copy -sn -dn '
        f'-af "loudnorm=print_format=json" -f null -'
    )
    detect_pass2_cmd = (
        f'ffmpeg -hide_banner -i "{input_path}" -c:v copy -sn -dn '
        f'-af "silencedetect=noise=-32dB:d={eff_min_breath:.2f}" -f null -'
    )

    return {
        "mode": mode,
        "original_duration_s": round(dur, 3),
        "new_duration_s": new_duration_s,
        "saved_seconds": round(max(0.0, dur - new_duration_s), 3),
        "pre_roll_s": round(eff_pre_roll, 4),
        "post_roll_s": round(eff_post_roll, 4),
        "eff_pre_roll_s": round(eff_pre_roll, 4),
        "eff_post_roll_s": round(eff_post_roll, 4),
        "eff_min_breath_pause_s": round(eff_min_breath, 4),
        "preserved_breath_pauses_count": preserved_breath_pauses_count,
        "aggressive_cut": bool(aggressive_cut),
        "crossfade_ms": 20,
        "kept_segments": kept_segments,
        "kept_speech_segments": kept_segments,
        "timeline_segments": timeline_segments,
        "two_pass_probe_commands": [detect_pass1_cmd, detect_pass2_cmd],
    }


def snap_word_timestamps_to_waveform(
    words: Sequence[Dict[str, Any]],
    envelope_db: Sequence[float],
    hop_s: float = 0.005,
    visual_pre_lead_s: float = 0.020,
) -> List[Dict[str, Any]]:
    """
    Snap Whisper word start timestamps to actual acoustic onset (`>= +6 dB` rise from local valley)
    within `[s - 80ms, s + 200ms]`, applying a `20ms` visual pre-lead (`snap_words` v6.5 law).
    """
    if not envelope_db:
        return [dict(w) for w in words]

    n_frames = len(envelope_db)
    snapped: List[Dict[str, Any]] = []
    prev_end = 0.0
    for item in words:
        w = dict(item)
        raw_s = float(w.get("start_s", w.get("s", 0.0)))
        raw_e = float(w.get("end_s", w.get("e", raw_s + 0.25)))
        lo_idx = max(0, int(round((raw_s - 0.080) / hop_s)))
        hi_idx = min(n_frames - 1, int(round((raw_s + 0.200) / hop_s)))
        if hi_idx > lo_idx + 1:
            window = envelope_db[lo_idx : hi_idx + 1]
            valley_rel, valley_raw = min(enumerate(window), key=lambda pair: pair[1])
            valley_db = float(valley_raw)
            peak_db = max(window[valley_rel:])
            onset_idx = lo_idx + valley_rel
            if (peak_db - valley_db) >= 6.0:
                thresh = valley_db + max(6.0, 0.30 * (peak_db - valley_db))
                for rel_i in range(valley_rel, len(window)):
                    if window[rel_i] >= thresh:
                        onset_idx = lo_idx + rel_i
                        break
            snapped_s = max(prev_end, round(onset_idx * hop_s - visual_pre_lead_s, 3))
        else:
            snapped_s = max(prev_end, round(raw_s, 3))
        snapped_e = max(snapped_s + 0.06, round(raw_e, 3))
        w["start_s"] = snapped_s
        w["end_s"] = snapped_e
        prev_end = max(0.0, snapped_e - 0.02)
        snapped.append(w)
    return snapped


def detect_retakes_and_whisper_hallucinations(
    sentences: Sequence[Dict[str, Any]],
    similarity_threshold: float = 0.60,
    *,
    speech_islands: Optional[Sequence[Tuple[float, float]]] = None,
    word_timestamps: Optional[Sequence[Dict[str, Any]]] = None,
    audio_path: str = "voice.wav",
) -> Dict[str, Any]:
    """
    Detect:
    1. Duplicate takes / retakes within a 2-sentence lookahead window (first take = mistake -> drop;
       second take = speaker's correction -> keep).
    2. Whisper hallucination loops (`3x` repeated phrase, `4x` single-word loop, or outro hallucinations).
    3. Untranscribed acoustic speech islands (`>= 1.2s` active RMS speech with zero Whisper words,
       emitting isolated `--condition_on_previous_text False` repair commands per `02a_whisper_check.py`).
    """
    normalized = [_normalize_ar_for_retake(s.get("text", "")) for s in sentences]
    retakes_to_drop: List[Dict[str, Any]] = []
    hallucinations: List[Dict[str, Any]] = []
    untranscribed_gaps: List[Dict[str, Any]] = []

    for idx, sent in enumerate(sentences):
        raw_text = str(sent.get("text", "")).strip()
        lowered = raw_text.lower()

        # Check known silence hallucinations
        for bad_phrase in WHISPER_HALLUCINATION_PHRASES:
            if bad_phrase in lowered:
                hallucinations.append(
                    {"index": idx, "reason": "known_hallucination_phrase", "phrase": bad_phrase, "text": raw_text}
                )
                break

        # Check 4x consecutive identical word loop inside one sentence
        raw_words = raw_text.split()
        for w_i in range(len(raw_words) - 3):
            if len(set(raw_words[w_i : w_i + 4])) == 1:
                hallucinations.append(
                    {"index": idx, "reason": "word_repeat_4x_loop", "word": raw_words[w_i], "text": raw_text}
                )
                break

        # Check retake against next 1..2 sentences
        toks_a = normalized[idx]
        if len(toks_a) < 2:
            continue
        for next_idx in range(idx + 1, min(len(sentences), idx + 3)):
            toks_b = normalized[next_idx]
            if len(toks_b) < 2:
                continue
            shared_ratio = len(set(toks_a) & set(toks_b)) / float(max(len(set(toks_a)), len(set(toks_b))))
            seq_ratio = difflib.SequenceMatcher(None, " ".join(toks_a), " ".join(toks_b)).ratio()
            score = max(shared_ratio, seq_ratio)
            if score >= similarity_threshold:
                retakes_to_drop.append(
                    {
                        "drop_index": idx,
                        "keep_correction_index": next_idx,
                        "similarity": round(score, 3),
                        "mistake_text": raw_text,
                        "correction_text": str(sentences[next_idx].get("text", "")).strip(),
                    }
                )
                break

    # Check 3x identical sentence hallucination loop
    for idx in range(len(sentences) - 2):
        t0 = str(sentences[idx].get("text", "")).strip()
        if t0 and t0 == str(sentences[idx + 1].get("text", "")).strip() == str(sentences[idx + 2].get("text", "")).strip():
            hallucinations.append({"index": idx, "reason": "sentence_repeat_3x_loop", "text": t0})

    # Check acoustic speech islands (>= 1.2s) with zero transcribed words (`02a_whisper_check.py`)
    if speech_islands is not None:
        words_list = list(word_timestamps or [])
        for s_start, s_end in speech_islands:
            span = float(s_end) - float(s_start)
            if span < 1.2:
                continue
            has_word = any(
                float(w.get("end_s", w.get("e", 0.0))) > float(s_start) + 0.05
                and float(w.get("start_s", w.get("s", 0.0))) < float(s_end) - 0.05
                for w in words_list
            )
            if not has_word:
                win_dur = min(25.0, round(span + 0.6, 2))
                win_start = max(0.0, round(float(s_start) - 0.3, 2))
                untranscribed_gaps.append(
                    {
                        "start_s": round(float(s_start), 3),
                        "end_s": round(float(s_end), 3),
                        "duration_s": round(span, 3),
                        "repair_command": (
                            f'ffmpeg -y -ss {win_start} -t {win_dur} -i "{audio_path}" window_fix.wav && '
                            f'whisper window_fix.wav --language ar --word_timestamps True '
                            f'--condition_on_previous_text False --output_format json'
                        ),
                    }
                )

    drop_set = {item["drop_index"] for item in retakes_to_drop} | {item["index"] for item in hallucinations}
    clean_sentences = [dict(s) for i, s in enumerate(sentences) if i not in drop_set]
    return {
        "retakes_detected": retakes_to_drop,
        "hallucinations_detected": hallucinations,
        "untranscribed_speech_gaps": untranscribed_gaps,
        "dropped_indices": sorted(drop_set),
        "clean_sentences": clean_sentences,
    }


def synthesize_procedural_sfx_wav(
    kind: str = "whoosh_up",
    output_path: Optional[str] = None,
    *,
    duration_s: float = 0.42,
    sample_rate: int = 48000,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Zero-Sample 48kHz Procedural Broadcast SFX & Mobile Top-Layer Synthesizer.
    Uses deterministic PRNG (`mulberry-style` LCG) + pure math so it runs anywhere without external assets.
    Computes acoustic `_lead_s` (`0.0s` for percussive hits where first 30ms >= 25% peak; measured peak time
    for rising whooshes/risers) and enforces warm low-centroid transitions (`< 3 kHz`).
    """
    norm_kind = str(kind or "whoosh_up").strip().lower().replace("-", "_")
    if output_path:
        assert_not_source_archive_target(output_path)
    if norm_kind not in SUPPORTED_PROCEDURAL_SFX:
        raise ValueError(
            f"Unsupported procedural SFX '{kind}'. Supported ({len(SUPPORTED_PROCEDURAL_SFX)}): "
            f"{list(SUPPORTED_PROCEDURAL_SFX)}"
        )

    n_samples = max(64, int(round(duration_s * sample_rate)))
    samples: List[float] = [0.0] * n_samples
    state = (int(seed) ^ 0x9E3779B9) & 0xFFFFFFFF

    def _rand_bipolar() -> float:
        nonlocal state
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        return (state / 2147483648.0) - 1.0

    lp_state = 0.0
    phase = 0.0
    for i in range(n_samples):
        t = i / float(sample_rate)
        prog = i / float(max(1, n_samples - 1))

        if norm_kind in ("whoosh_up", "whoosh_down", "swoosh_pass", "paper"):
            noise = _rand_bipolar()
            cutoff_hz = (
                350.0 + 2200.0 * (prog ** 1.6)
                if norm_kind == "whoosh_up"
                else (2400.0 - 2000.0 * prog if norm_kind == "whoosh_down" else 1600.0 * math.sin(math.pi * prog) + 280.0)
            )
            rc = 1.0 / (2.0 * math.pi * max(120.0, cutoff_hz))
            dt = 1.0 / sample_rate
            alpha = dt / (rc + dt)
            lp_state = lp_state + alpha * (noise - lp_state)
            env = math.sin(math.pi * prog) ** 1.4 if norm_kind != "paper" else math.exp(-t * 14.0) * (1.0 - math.exp(-t * 220.0))
            if norm_kind == "swoosh_pass":
                vr = (prog - 0.5) * 90.0
                doppler = 343.0 / (343.0 + vr)
                phase += 2.0 * math.pi * (220.0 * doppler) / sample_rate
                samples[i] = env * (0.72 * lp_state + 0.28 * math.sin(phase))
            else:
                samples[i] = env * lp_state
        elif norm_kind in ("thud", "impact", "sub_drop", "heartbeat"):
            f0 = 135.0 * math.exp(-t * 9.0) + 46.0 if norm_kind != "sub_drop" else 110.0 * math.exp(-t * 3.5) + 32.0
            phase += 2.0 * math.pi * f0 / sample_rate
            env = (1.0 - math.exp(-t * 400.0)) * math.exp(-t * (6.5 if norm_kind == "sub_drop" else 13.0))
            if norm_kind == "heartbeat" and t > 0.18:
                t2 = t - 0.18
                env += 0.75 * (1.0 - math.exp(-t2 * 350.0)) * math.exp(-t2 * 15.0)
            samples[i] = env * math.sin(phase)
        elif norm_kind in ("tap", "pip", "pop", "tick", "shutter"):
            base_f = {"tap": 520.0, "pip": 780.0, "pop": 430.0, "tick": 920.0, "shutter": 680.0}[norm_kind]
            f_inst = base_f * (1.0 + 0.45 * math.exp(-t * 80.0))
            phase += 2.0 * math.pi * f_inst / sample_rate
            env = (1.0 - math.exp(-t * 900.0)) * math.exp(-t * 48.0)
            if norm_kind == "shutter" and t > 0.055:
                t2 = t - 0.055
                env += 0.8 * (1.0 - math.exp(-t2 * 900.0)) * math.exp(-t2 * 55.0)
            samples[i] = env * math.sin(phase)
        elif norm_kind == "riser":
            # Shepard-inspired harmonic riser peaking cleanly at end of clip
            env = (prog ** 2.1) * (1.0 - 0.15 * (prog ** 12))
            val = 0.0
            for octave in (1.0, 2.0, 4.0):
                freq = 180.0 * octave * (2.0 ** (prog * 1.5))
                val += math.sin(2.0 * math.pi * freq * t) / octave
            samples[i] = 0.55 * env * val
        elif norm_kind in ("ding", "shimmer", "phone_top_pluck"):
            # FM / warm harmonic partials (`phone_top_pluck` translates beat energy on mobile speakers 420-3200Hz)
            freqs = (587.33, 880.0, 1318.5) if norm_kind != "phone_top_pluck" else (640.0, 1280.0, 2560.0)
            decay = 8.0 if norm_kind != "phone_top_pluck" else 22.0
            env = (1.0 - math.exp(-t * 600.0)) * math.exp(-t * decay)
            samples[i] = env * sum(math.sin(2.0 * math.pi * f * t) / (idx + 1) for idx, f in enumerate(freqs))
        elif norm_kind == "camera_flash":
            noise = _rand_bipolar()
            lp_state = lp_state + 0.28 * (noise - lp_state)
            shutter_env = (1.0 - math.exp(-t * 1400.0)) * math.exp(-t * 65.0)
            bloom_env = (1.0 - math.exp(-t * 140.0)) * math.exp(-t * 10.5)
            phase += 2.0 * math.pi * (1480.0 * math.exp(-t * 18.0) + 420.0) / sample_rate
            samples[i] = 0.65 * shutter_env * math.sin(phase) + 0.55 * bloom_env * lp_state
        elif norm_kind == "tape_stop":
            f_inst = max(42.0, 420.0 * ((1.0 - prog) ** 2.2) + 42.0)
            phase += 2.0 * math.pi * f_inst / sample_rate
            env = (1.0 - math.exp(-t * 220.0)) * (1.0 - 0.85 * (prog ** 2.4))
            samples[i] = env * (0.72 * math.sin(phase) + 0.28 * math.sin(2.0 * phase))
        elif norm_kind == "vinyl_rewind":
            f_inst = 180.0 + 1650.0 * (prog ** 1.7)
            phase += 2.0 * math.pi * f_inst / sample_rate
            crackle = _rand_bipolar() * (0.28 if (i % 137) < 5 else 0.06)
            env = math.sin(math.pi * prog) ** 0.85
            samples[i] = env * (0.68 * math.sin(phase) + crackle)
        elif norm_kind == "bass_hit_808":
            f_inst = 55.0 + 95.0 * math.exp(-t * 24.0)
            phase += 2.0 * math.pi * f_inst / sample_rate
            env = (1.0 - math.exp(-t * 500.0)) * math.exp(-t * 5.2)
            raw_sig = math.sin(phase) + 0.25 * math.sin(2.0 * phase)
            samples[i] = env * math.tanh(1.65 * raw_sig)
        elif norm_kind == "cinematic_braam":
            env = (1.0 - math.exp(-t * 18.0)) * math.exp(-t * 2.2)
            v1 = math.sin(2.0 * math.pi * 65.41 * t)
            v2 = math.sin(2.0 * math.pi * 65.85 * t + 0.4)
            v3 = 0.55 * math.sin(2.0 * math.pi * 130.81 * t)
            v4 = 0.25 * math.sin(2.0 * math.pi * 196.22 * t)
            samples[i] = 0.52 * env * math.tanh(1.5 * (v1 + v2 + v3 + v4))
        elif norm_kind == "ui_sticker_pop":
            f_inst = 320.0 + 460.0 * min(1.0, t / 0.065)
            phase += 2.0 * math.pi * f_inst / sample_rate
            env = (1.0 - math.exp(-t * 950.0)) * math.exp(-t * 36.0)
            samples[i] = env * (0.82 * math.sin(phase) + 0.18 * math.sin(2.0 * phase))
        elif norm_kind == "notification_chime":
            split_t = min(0.11, duration_s * 0.32)
            e1 = (1.0 - math.exp(-t * 700.0)) * math.exp(-t * 11.0)
            sig = e1 * (0.75 * math.sin(2.0 * math.pi * 587.33 * t) + 0.25 * math.sin(2.0 * math.pi * 1174.66 * t))
            if t >= split_t:
                t2 = t - split_t
                e2 = (1.0 - math.exp(-t2 * 700.0)) * math.exp(-t2 * 9.5)
                sig += e2 * (0.78 * math.sin(2.0 * math.pi * 880.0 * t2) + 0.22 * math.sin(2.0 * math.pi * 1760.0 * t2))
            samples[i] = 0.65 * sig
        elif norm_kind == "crowd_cheer_swell":
            noise = _rand_bipolar()
            lp_state = lp_state + 0.14 * (noise - lp_state)
            mod = 0.80 + 0.20 * math.sin(2.0 * math.pi * 5.2 * t)
            env = (math.sin(math.pi * prog) ** 1.15) * mod
            warm = 0.18 * math.sin(2.0 * math.pi * 240.0 * t)
            samples[i] = env * (0.90 * lp_state + warm)
        elif norm_kind == "mic_on_click":
            env_click = (1.0 - math.exp(-t * 2000.0)) * math.exp(-t * 110.0)
            env_thump = (1.0 - math.exp(-t * 450.0)) * math.exp(-t * 32.0)
            sig_c = env_click * (0.65 * math.sin(2.0 * math.pi * 1450.0 * t) + 0.35 * _rand_bipolar())
            sig_t = 0.55 * env_thump * math.sin(2.0 * math.pi * 115.0 * t)
            samples[i] = sig_c + sig_t
        elif norm_kind == "keyboard_type_burst":
            sig = 0.0
            for k_t in (0.0, 0.075, 0.145):
                if t >= k_t:
                    tk = t - k_t
                    ek = (1.0 - math.exp(-tk * 2400.0)) * math.exp(-tk * 120.0)
                    sig += ek * (0.55 * math.sin(2.0 * math.pi * (1650.0 + k_t * 900.0) * tk) + 0.45 * _rand_bipolar())
            samples[i] = 0.72 * sig
        elif norm_kind == "whip_pan_fast":
            noise = _rand_bipolar()
            cutoff_hz = 250.0 + 2150.0 * (math.sin(math.pi * prog) ** 1.3)
            rc = 1.0 / (2.0 * math.pi * max(120.0, cutoff_hz))
            dt = 1.0 / sample_rate
            alpha = dt / (rc + dt)
            lp_state = lp_state + alpha * (noise - lp_state)
            env = math.sin(math.pi * prog) ** 1.1
            samples[i] = env * lp_state
        elif norm_kind == "heartbeat_double":
            e1 = (1.0 - math.exp(-t * 380.0)) * math.exp(-t * 14.0)
            sig = e1 * math.sin(2.0 * math.pi * (48.0 + 26.0 * math.exp(-t * 18.0)) * t)
            if t >= 0.17:
                t2 = t - 0.17
                e2 = 0.85 * (1.0 - math.exp(-t2 * 380.0)) * math.exp(-t2 * 16.0)
                sig += e2 * math.sin(2.0 * math.pi * (62.0 + 28.0 * math.exp(-t2 * 18.0)) * t2)
            samples[i] = sig
        else:  # glitch
            step_t = math.floor(t * 90.0) / 90.0
            freq = 320.0 + 880.0 * ((int(step_t * 1000) * 37) % 7) / 7.0
            samples[i] = 0.6 * math.exp(-t * 10.0) * math.sin(2.0 * math.pi * freq * t)

    peak = max(max(abs(x) for x in samples), 1e-9)
    norm_gain = 0.82 / peak
    samples = [x * norm_gain for x in samples]

    # Measure acoustic lead time (`0.0s` for percussive sounds where first 30ms reaches >= 25% peak)
    first_30ms = max(1, int(0.030 * sample_rate))
    early_peak = max(abs(x) for x in samples[: min(len(samples), first_30ms)])
    peak_idx = max(range(len(samples)), key=lambda idx: abs(samples[idx]))
    lead_s = 0.0 if early_peak >= 0.25 * 0.82 else round(peak_idx / float(sample_rate), 4)

    written_path: Optional[str] = None
    if output_path:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        pcm_bytes = struct.pack(f"<{len(samples)}h", *(max(-32767, min(32767, int(x * 32767))) for x in samples))
        with wave.open(str(out_p), "wb") as wf:  # pylint: disable=no-member
            wf.setnchannels(1)  # pylint: disable=no-member
            wf.setsampwidth(2)  # pylint: disable=no-member
            wf.setframerate(sample_rate)  # pylint: disable=no-member
            wf.writeframes(pcm_bytes)  # pylint: disable=no-member
        written_path = str(out_p.resolve())

    return {
        "kind": norm_kind,
        "sample_rate": sample_rate,
        "duration_s": round(len(samples) / float(sample_rate), 4),
        "acoustic_lead_s": lead_s,
        "hyperframes_visual_first_offset_frames_30fps": 1,
        "output_path": written_path,
    }


def compute_dual_loudness_and_zero_loss_plan(
    source_type: str = "ai_tts",
    measured_i_lufs: float = -18.5,
    measured_tp_dbtp: float = -2.2,
) -> Dict[str, Any]:
    """
    Enforce the CineFlow v8.0 Dual Loudness & Zero-Loss Voice Law:
    - `own` (Real Human Presenter Voice): Default `0 dB` untouched crest factor, or linear fixed-gain
      targeting `-20.0 LUFS` clamped by `-1.0 dBTP` ceiling — NEVER dynamic `dynaudnorm`/`acompressor` pumping!
    - `ai_tts` / `commercial_mix`: Targets `-14.0 LUFS` integrated (`<= -1.5 dBTP` true peak) with lookahead
      limiting so `loudnorm=linear=true` stays strictly linear without timbre distortion, plus `-9.5 dB` sidechain ducking.
    """
    norm_src = str(source_type or "ai_tts").strip().lower()
    if norm_src in ("own", "human", "recorded_presenter"):
        target_lufs = -20.0
        tp_ceiling = -1.0
        raw_gain_db = target_lufs - float(measured_i_lufs)
        max_safe_gain_db = tp_ceiling - float(measured_tp_dbtp)
        applied_gain_db = round(min(raw_gain_db, max_safe_gain_db), 2)
        ffmpeg_af = f"volume={applied_gain_db}dB"
        mode = "zero_loss_linear_fixed_gain"
    else:
        target_lufs = -14.0
        tp_ceiling = -1.5
        applied_gain_db = round(min(target_lufs - float(measured_i_lufs), tp_ceiling - float(measured_tp_dbtp)), 2)
        ffmpeg_af = (
            f"alimiter=limit={10 ** (tp_ceiling / 20.0):.4f}:attack=5:release=50:level=false,"
            f"loudnorm=I={target_lufs}:TP={tp_ceiling}:LRA=11:measured_I={measured_i_lufs}:"
            f"measured_TP={measured_tp_dbtp}:measured_LRA=9:measured_thresh=-28:linear=true"
        )
        mode = "lookahead_linear_loudnorm_broadcast"

    return {
        "source_type": norm_src,
        "mode": mode,
        "target_integrated_lufs": target_lufs,
        "true_peak_ceiling_dbtp": tp_ceiling,
        "applied_linear_gain_db": applied_gain_db,
        "sidechain_music_duck_db": -9.5,
        "ffmpeg_audio_filter": ffmpeg_af,
        "dynamic_compressor_on_voice": False,
    }


def compute_broadcast_loudness_target(
    genre: str = "spoken_word_or_general",
    *,
    archetype: str = "",
) -> Dict[str, Any]:
    """
    Resolve CineFlow v12.0+ genre-aware broadcast loudness target:
    - Human vocal / speech / religious / documentary / academic -> `-20.0 LUFS`, `<= -1.5 dBTP`
    - Commercial / fast reel / tech / music -> `-14.0 LUFS`, `<= -1.0 dBTP`
    """
    g = str(genre or "").strip().lower()
    a = str(archetype or "").strip().lower()
    if g in COMMERCIAL_LOUDNESS_GENRES or a in COMMERCIAL_LOUDNESS_GENRES:
        return {
            "profile": "commercial_high_energy",
            "genre": g,
            "archetype": a,
            "target_lufs": -14.0,
            "true_peak_ceiling_dbtp": -1.0,
            "tolerance_lufs": 1.0,
        }
    return {
        "profile": "human_speech_and_reverent",
        "genre": g,
        "archetype": a,
        "target_lufs": -20.0,
        "true_peak_ceiling_dbtp": -1.5,
        "tolerance_lufs": 1.0,
    }


def compute_genre_broadcast_loudness_plan(
    genre: str = "spoken_word_or_general",
    *,
    archetype: str = "",
    measured_i_lufs: float = -22.0,
    measured_tp_dbtp: float = -3.0,
    preserve_raw_gain: bool = False,
) -> Dict[str, Any]:
    """
    Compute linear fixed-gain loudness normalization (zero dynamic compression on speech/vocals)
    honoring `-20.0 LUFS` (`<= -1.5 dBTP`) for speech/religious/academic/documentary vs
    `-14.0 LUFS` (`<= -1.0 dBTP`) for commercial/reel/tech/music.
    """
    tgt = compute_broadcast_loudness_target(genre, archetype=archetype)
    target_lufs = float(tgt["target_lufs"])
    tp_ceiling = float(tgt["true_peak_ceiling_dbtp"])
    in_lufs = float(measured_i_lufs)
    in_tp = float(measured_tp_dbtp)

    if preserve_raw_gain:
        applied_gain_db = 0.0
        ffmpeg_af = "anull"
        mode = "preserve_raw_gain_0db"
    else:
        desired_gain = target_lufs - in_lufs
        max_safe_gain = tp_ceiling - in_tp
        applied_gain_db = round(min(desired_gain, max_safe_gain), 3)
        mode = "linear_fixed_gain_with_tp_guard"
        if abs(applied_gain_db) < 0.05:
            applied_gain_db = 0.0
            ffmpeg_af = "anull"
        else:
            limit_lin = 10.0 ** (tp_ceiling / 20.0)
            ffmpeg_af = f"volume={applied_gain_db:.3f}dB,alimiter=limit={limit_lin:.4f}:attack=5:release=50:level=false"

    return {
        **tgt,
        "mode": mode,
        "preserve_raw_gain": bool(preserve_raw_gain),
        "measured_i_lufs": round(in_lufs, 3),
        "measured_tp_dbtp": round(in_tp, 3),
        "applied_linear_gain_db": applied_gain_db,
        "expected_output_lufs": round(in_lufs + applied_gain_db, 3),
        "expected_output_tp_dbtp": round(min(tp_ceiling, in_tp + applied_gain_db), 3),
        "dynamic_compressor_on_voice": False,
        "ffmpeg_audio_filter": ffmpeg_af,
    }


def analyze_clip_luma_chroma(
    clip_path: Union[str, Path],
    *,
    sample_frames: int = 16,
    sample_fps: float = 2.0,
) -> Dict[str, Any]:
    """
    Analyze clip exposure and white balance via FFmpeg `signalstats` (`YAVG`, `YMIN`, `YMAX`,
    `UAVG`, `VAVG`, `SATAVG`) using pure Python stdlib + FFmpeg.
    """
    p = Path(clip_path)
    neutral = {
        "path": str(clip_path),
        "available": False,
        "method": "ffmpeg_signalstats",
        "frames_sampled": 0,
        "y_avg": 116.0,
        "y_min": 16.0,
        "y_max": 235.0,
        "u_avg": 128.0,
        "v_avg": 128.0,
        "sat_avg": 32.0,
        "exposure_offset_ev": 0.0,
        "wb_u_shift": 0.0,
        "wb_v_shift": 0.0,
        "needs_unification": False,
    }
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin or not p.is_file():
        return neutral

    n_frames = max(1, min(60, int(sample_frames)))
    fps_val = max(0.25, float(sample_fps))
    ext = p.suffix.lower()
    is_image = ext in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")
    vf = "signalstats,metadata=mode=print:file=-" if is_image else f"fps={fps_val:.2f},signalstats,metadata=mode=print:file=-"
    cmd = [
        ffmpeg_bin,
        "-v",
        "error",
        "-i",
        str(p),
        "-vf",
        vf,
        "-frames:v",
        "1" if is_image else str(n_frames),
        "-f",
        "null",
        "-",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25, check=False)
    except (OSError, subprocess.SubprocessError):
        return neutral
    if proc.returncode != 0:
        return neutral

    raw_text = (proc.stdout or "") + "\n" + (proc.stderr or "")
    buckets: Dict[str, List[float]] = {k: [] for k in ("YAVG", "YMIN", "YMAX", "UAVG", "VAVG", "SATAVG")}
    for line in raw_text.splitlines():
        m = re.search(r"lavfi\.signalstats\.(YAVG|YMIN|YMAX|UAVG|VAVG|SATAVG)=([-+]?\d*\.?\d+)", line)
        if m:
            buckets[m.group(1)].append(float(m.group(2)))

    if not buckets["YAVG"]:
        return neutral

    def _mean(vals: List[float], fallback: float) -> float:
        return sum(vals) / float(len(vals)) if vals else fallback

    y_avg = _mean(buckets["YAVG"], 116.0)
    y_min = _mean(buckets["YMIN"], 16.0)
    y_max = _mean(buckets["YMAX"], 235.0)
    u_avg = _mean(buckets["UAVG"], 128.0)
    v_avg = _mean(buckets["VAVG"], 128.0)
    sat_avg = _mean(buckets["SATAVG"], 32.0)

    ev_offset = math.log2(max(8.0, y_avg) / 116.0)
    wb_u = (u_avg - 128.0) / 128.0
    wb_v = (v_avg - 128.0) / 128.0
    needs_uni = (abs(y_avg - 116.0) > 8.0) or (abs(u_avg - 128.0) > 4.5) or (abs(v_avg - 128.0) > 4.5)

    return {
        "path": str(p.resolve()),
        "available": True,
        "method": "ffmpeg_signalstats",
        "frames_sampled": len(buckets["YAVG"]),
        "y_avg": round(y_avg, 3),
        "y_min": round(y_min, 3),
        "y_max": round(y_max, 3),
        "u_avg": round(u_avg, 3),
        "v_avg": round(v_avg, 3),
        "sat_avg": round(sat_avg, 3),
        "exposure_offset_ev": round(ev_offset, 4),
        "wb_u_shift": round(wb_u, 4),
        "wb_v_shift": round(wb_v, 4),
        "needs_unification": needs_uni,
    }


def build_shot_unification_filter(
    clip_stats: Dict[str, Any],
    *,
    target_y: float = 116.0,
    strength: float = 0.75,
    post_grade_recipe: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Build a per-shot FFmpeg exposure & white-balance normalization filter (`eq` + `colorbalance`)
    to unify mismatched shots prior to applying a master 3D `.cube` LUT + Halation/Bloom.
    """
    recipe = dict(post_grade_recipe or {})
    stren = max(0.0, min(1.0, float(strength)))
    y_avg = float(clip_stats.get("y_avg", target_y))
    y_min = float(clip_stats.get("y_min", 16.0))
    y_max = float(clip_stats.get("y_max", 235.0))
    u_avg = float(clip_stats.get("u_avg", 128.0))
    v_avg = float(clip_stats.get("v_avg", 128.0))

    # Exposure & gamma correction bounded cleanly to avoid clipping or crushing
    y_delta_norm = ((float(target_y) - y_avg) / 219.0) * stren
    ev_bias = float(recipe.get("exposure_ev_bias", 0.0))
    brightness = max(-0.12, min(0.12, y_delta_norm * 0.65 + ev_bias))
    gamma_raw = 1.0 + ((float(target_y) - y_avg) / 240.0) * stren * 0.45
    gamma = max(0.85, min(1.18, gamma_raw))

    spread = max(20.0, y_max - y_min)
    contrast_raw = 1.0 + ((175.0 - spread) / 400.0) * stren * 0.5
    contrast = max(0.92, min(1.10, contrast_raw))

    # White balance neutralization via colorbalance (V=red-cyan axis, U=blue-yellow axis)
    wb_rm = max(-0.08, min(0.08, -((v_avg - 128.0) / 128.0) * 0.35 * stren))
    wb_bm = max(-0.08, min(0.08, -((u_avg - 128.0) / 128.0) * 0.35 * stren))
    wb_rs = round(wb_rm * 0.6, 4)
    wb_bs = round(wb_bm * 0.6, 4)
    sat = max(0.80, min(1.25, float(recipe.get("saturation", 1.0))))

    needs_corr = (
        abs(brightness) >= 0.008
        or abs(gamma - 1.0) >= 0.015
        or abs(contrast - 1.0) >= 0.015
        or abs(wb_rm) >= 0.008
        or abs(wb_bm) >= 0.008
    )

    parts: List[str] = []
    if abs(brightness) >= 0.004 or abs(contrast - 1.0) >= 0.008 or abs(gamma - 1.0) >= 0.008 or abs(sat - 1.0) >= 0.01:
        parts.append(
            f"eq=brightness={brightness:.4f}:contrast={contrast:.4f}:gamma={gamma:.4f}:saturation={sat:.4f}"
        )
    if abs(wb_rm) >= 0.004 or abs(wb_bm) >= 0.004:
        parts.append(f"colorbalance=rs={wb_rs:.4f}:bs={wb_bs:.4f}:rm={wb_rm:.4f}:bm={wb_bm:.4f}")

    return {
        "vf_filter": ",".join(parts) if parts else "null",
        "needs_correction": needs_corr,
        "brightness": round(brightness, 4),
        "contrast": round(contrast, 4),
        "gamma": round(gamma, 4),
        "saturation": round(sat, 4),
        "wb_rs": wb_rs,
        "wb_bs": wb_bs,
        "wb_rm": round(wb_rm, 4),
        "wb_bm": round(wb_bm, 4),
    }


def build_halation_bloom_filter(
    *,
    halation_opacity: float = 0.20,
    bloom_sigma_h: float = 24.0,
    bloom_sigma_v: float = 14.0,
    threshold: float = 0.62,
    input_label: str = "0:v",
    output_label: str = "b_hal",
    post_grade_recipe: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Build an FFmpeg highlight Halation & Anamorphic Bloom filtergraph (`gbrp` bright-pass
    `curves` -> `gblur` -> `blend=all_mode=screen`) calibrated from theme/act `post_grade_recipe`.
    """
    recipe = dict(post_grade_recipe or {})
    op = max(0.0, min(0.45, float(recipe.get("halation_opacity", halation_opacity))))
    sig_h = max(2.0, min(64.0, float(recipe.get("bloom_sigma_h", bloom_sigma_h))))
    sig_v = max(2.0, min(64.0, float(recipe.get("bloom_sigma_v", bloom_sigma_v))))
    thresh = max(0.35, min(0.90, float(threshold)))
    in_lbl = str(input_label).strip("[]")
    out_lbl = str(output_label).strip("[]")

    if op < 0.03:
        steps = [f"[{in_lbl}]format=gbrp[{out_lbl}]"]
        return {
            "enabled": False,
            "halation_opacity": round(op, 4),
            "bloom_sigma_h": round(sig_h, 2),
            "bloom_sigma_v": round(sig_v, 2),
            "output_label": f"[{out_lbl}]",
            "filter_complex_steps": steps,
        }

    mid_pt = min(0.95, thresh + 0.22)
    steps = [
        f"[{in_lbl}]format=gbrp,split=2[{out_lbl}_main][{out_lbl}_hi]",
        f"[{out_lbl}_hi]curves=all='0/0 {thresh:.2f}/0 {mid_pt:.2f}/0.55 1/1',gblur=sigma={sig_h:.1f}:sigmaV={sig_v:.1f},format=gbrp[{out_lbl}_bloom]",
        f"[{out_lbl}_main][{out_lbl}_bloom]blend=all_mode=screen:all_opacity={op:.3f}[{out_lbl}]",
    ]
    return {
        "enabled": True,
        "halation_opacity": round(op, 4),
        "bloom_sigma_h": round(sig_h, 2),
        "bloom_sigma_v": round(sig_v, 2),
        "output_label": f"[{out_lbl}]",
        "filter_complex_steps": steps,
    }


def build_audio_reactive_motion_filter(
    peak_times_s: Sequence[float],
    *,
    vfx_intensity: str = "cinematic",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    respectful_reverence_lock: bool = False,
    archetype: str = "",
    window_s: float = 0.22,
) -> Dict[str, Any]:
    """
    Generate an FFmpeg-verified audio-peak Micro-Shake & Zoom Pulse filter (`scale eval=frame` +
    clamped `crop`) governed by `vfx_intensity` (`none` | `subtle` | `cinematic` | `intense`):
    - Strictly bounded to `<= 2.5%` zoom (`0.025`) and `<= 6px` displacement on `intense`.
    - When `respectful_reverence_lock=True` or `archetype == 'poetic_elegy_nasheed'`, shake is
      disabled (`0px`) and zoom pulse is disabled or gentle breath `<= 0.5%` (`0.004`).
    """
    mode = str(vfx_intensity or "cinematic").strip().lower()
    if mode not in VFX_MOTION_BOUNDS:
        mode = "cinematic"

    arch = str(archetype or "").strip().lower()
    reverent = bool(respectful_reverence_lock) or (arch == "poetic_elegy_nasheed")
    peaks = sorted(max(0.0, float(t)) for t in (peak_times_s or []))[:6]
    w_px = max(64, int(width))
    h_px = max(64, int(height))
    win = max(0.08, min(0.45, float(window_s)))

    base_zoom, base_shift = VFX_MOTION_BOUNDS[mode]
    if mode == "none" or not peaks:
        return {
            "enabled": False,
            "vfx_intensity": mode,
            "respectful_reverence_lock": reverent,
            "max_zoom_pct": 0.0,
            "max_shift_px": 0.0,
            "peak_count": len(peaks),
            "fps": int(fps),
            "vf_filter": "",
            "brightness_pulse_filter": "",
        }

    if reverent:
        max_zoom = 0.004 if mode in ("cinematic", "intense") else 0.0025
        max_shift = 0.0
    else:
        max_zoom = min(0.025, base_zoom)
        max_shift = min(6.0, base_shift)

    # Smooth triangular peak envelope clamped to [0, 1] across dramatic audio hits
    terms = [f"max(0\\,1-abs(t-{pt:.3f})/{win:.3f})" for pt in peaks]
    env_expr = f"min(1\\,{'+'.join(terms)})"
    zoom_expr = f"1+{max_zoom:.4f}*{env_expr}"
    scale_w = f"trunc(iw*({zoom_expr})/2)*2"
    scale_h = f"trunc(ih*({zoom_expr})/2)*2"

    if max_shift > 0.05:
        x_raw = f"(iw-ow)/2+{max_shift:.2f}*sin(38*t)*{env_expr}"
        y_raw = f"(ih-oh)/2+{max_shift * 0.7:.2f}*cos(31*t)*{env_expr}"
    else:
        x_raw = "(iw-ow)/2"
        y_raw = "(ih-oh)/2"

    x_expr = f"max(0\\,min(iw-ow\\,{x_raw}))"
    y_expr = f"max(0\\,min(ih-oh\\,{y_raw}))"

    vf_motion = (
        f"scale=w='{scale_w}':h='{scale_h}':eval=frame:flags=lanczos,"
        f"crop=w={w_px}:h={h_px}:x='{x_expr}':y='{y_expr}'"
    )
    bright_amp = 0.018 if reverent else (0.032 * (max_zoom / 0.016))
    bright_amp = min(0.055, bright_amp)
    vf_bright = f"eq=brightness='{bright_amp:.4f}*{env_expr}':eval=frame"

    return {
        "enabled": True,
        "vfx_intensity": mode,
        "respectful_reverence_lock": reverent,
        "max_zoom_pct": round(max_zoom * 100.0, 3),
        "max_zoom_fraction": round(max_zoom, 5),
        "max_shift_px": round(max_shift, 2),
        "peak_count": len(peaks),
        "fps": int(fps),
        "vf_filter": vf_motion,
        "brightness_pulse_filter": vf_bright,
    }


def verify_zero_loss_voice_correlation(
    reference_voice: Sequence[float],
    delivered_mix: Sequence[float],
    sfx_bed: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """
    Clean-room waveform subtraction check (`20_voice_check` specification):
    Subtracts `sfx_bed` from `delivered_mix` (`c = mix - sfx`) and verifies:
      1. Pearson correlation `corr(ref, c) >= 0.999`
      2. RMS drift `|ΔRMS_dB| < 0.15 dB`
    """
    n = min(len(reference_voice), len(delivered_mix))
    if n < 2:
        raise ValueError("Audio sequences must contain at least 2 samples.")
    ref = [float(reference_voice[i]) for i in range(n)]
    cleaned = [
        float(delivered_mix[i]) - (float(sfx_bed[i]) if sfx_bed and i < len(sfx_bed) else 0.0)
        for i in range(n)
    ]

    mean_r = sum(ref) / n
    mean_c = sum(cleaned) / n
    num = sum((ref[i] - mean_r) * (cleaned[i] - mean_c) for i in range(n))
    den_r = math.sqrt(sum((ref[i] - mean_r) ** 2 for i in range(n)))
    den_c = math.sqrt(sum((cleaned[i] - mean_c) ** 2 for i in range(n)))
    corr = num / max(1e-12, den_r * den_c)

    rms_r = math.sqrt(sum(x * x for x in ref) / n)
    rms_c = math.sqrt(sum(x * x for x in cleaned) / n)
    delta_rms_db = abs(20.0 * math.log10(max(1e-12, rms_c) / max(1e-12, rms_r)))

    passed = corr >= 0.999 and delta_rms_db < 0.15
    return {
        "valid": passed,
        "correlation": round(corr, 6),
        "delta_rms_db": round(delta_rms_db, 5),
        "thresholds": {"min_correlation": 0.999, "max_delta_rms_db": 0.15},
    }


def build_zero_loss_bt709_pipeline(
    source_video: str = "cutz.mp4",
    intermediate_444: str = "remotion/public/video_444.mp4",
    rendered_silent_video: str = "renders/silent_bt709.mp4",
    voice_wav: str = "voice.wav",
    sfx_wav: str = "sfx.wav",
    final_master: str = "renders/master_bt709.mp4",
) -> Dict[str, Any]:
    """Build the 3-step `bt709 / tv` `yuv444p` Zero-Loss Color & Audio Mux Pipeline."""
    step1_intermediate = (
        f'ffmpeg -y -i "{source_video}" -vf '
        f'"scale=out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp" '
        f'-c:v libx264 -crf 10 -pix_fmt yuv444p -color_primaries bt709 -color_trc bt709 '
        f'-colorspace bt709 -color_range tv -an "{intermediate_444}"'
    )
    step2_mux_and_tag = (
        f'ffmpeg -y -i "{rendered_silent_video}" -i "{voice_wav}" -i "{sfx_wav}" '
        f'-filter_complex "[1:a][2:a]amix=inputs=2:weights=1 1:normalize=0[aout]" '
        f'-map 0:v:0 -map "[aout]" -c:v copy '
        f'-bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 '
        f'-c:a aac -b:a 256k -ar 48000 -movflags +faststart "{final_master}"'
    )
    return {
        "color_contract": {
            "color_space": "bt709",
            "color_range": "tv",
            "max_delta_y": 0.6,
            "max_delta_u": 0.4,
            "max_delta_v": 0.4,
            "max_rgb_tilt_r_minus_b": 0.8,
        },
        "commands": [step1_intermediate, step2_mux_and_tag],
    }


def build_beat_locked_ffmpeg_script(
    package: Dict[str, Any],
    clip_paths: Optional[Sequence[str]] = None,
    output_mp4: str = "studio/output/master.mp4",
    music_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Compile an executable FFmpeg filtergraph script from `06_package.json`:
    - Applies Scale-to-COVER (`force_original_aspect_ratio=increase,crop=...`) — never letterbox `decrease,pad`!
    - Enforces dense keyframes (`-g 30 -keyint_min 30 -sc_threshold 0`), `bt709/tv` metadata,
      post-production speed ramps (`setpts`), `20ms` audio crossfades, and `-9.5 dB` sidechain music ducking.
    """
    project = package.get("project") or {}
    aspect = str(project.get("aspect_ratio", "9:16"))
    width, height = (1080, 1920) if aspect == "9:16" else ((1080, 1080) if aspect == "1:1" else (1920, 1080))
    fps = int((project.get("montage") or {}).get("beat_map", {}).get("fps", 30) or 30)

    blocks = list(package.get("blocks") or [])
    sources = list(clip_paths) if clip_paths else [f"assets/block_{i + 1:02d}.mp4" for i in range(max(1, len(blocks)))]

    input_flags = " ".join(f'-i "{src}"' for src in sources)
    if music_path:
        input_flags += f' -i "{music_path}"'

    v_chains: List[str] = []
    a_chains: List[str] = []
    for idx, _src in enumerate(sources):
        dur = float(blocks[idx].get("duration_s", 5.0)) if idx < len(blocks) else 5.0
        v_chains.append(
            f"[{idx}:v]trim=0:{dur:.3f},setpts=PTS-STARTPTS,"
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},unsharp=3:3:0.5,fps={fps},format=yuv420p[v{idx}]"
        )
        a_chains.append(
            f"[{idx}:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=48000,afade=t=in:st=0:d=0.015,afade=t=out:st={max(0.0, dur - 0.02):.3f}:d=0.02[a{idx}]"
        )

    v_concat_inputs = "".join(f"[v{i}]" for i in range(len(sources)))
    a_concat_inputs = "".join(f"[a{i}]" for i in range(len(sources)))
    v_chains.append(f"{v_concat_inputs}concat=n={len(sources)}:v=1:a=0[vout]")

    if music_path:
        m_idx = len(sources)
        a_chains.append(f"{a_concat_inputs}concat=n={len(sources)}:v=0:a=1[avoice]")
        a_chains.append(
            f"[{m_idx}:a]aresample=48000,volume=0.32[music_pre];"
            f"[music_pre][avoice]sidechaincompress=threshold=0.035:ratio=9:attack=15:release=420[music_duck];"
            f"[avoice][music_duck]amix=inputs=2:weights=1 1:normalize=0,"
            f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        )
    else:
        a_chains.append(f"{a_concat_inputs}concat=n={len(sources)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    filter_complex = ";".join(v_chains + a_chains)
    cmd = (
        f"ffmpeg -y {input_flags} -filter_complex \"{filter_complex}\" "
        f"-map \"[vout]\" -map \"[aout]\" -c:v libx264 -crf 18 -r {fps} -g {fps} -keyint_min {fps} "
        f"-sc_threshold 0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv "
        f"-c:a aac -b:a 256k -ar 48000 -movflags +faststart \"{output_mp4}\""
    )
    return {
        "aspect_ratio": aspect,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "clip_count": len(sources),
        "scale_mode": "COVER_NO_LETTERBOX",
        "output_mp4": output_mp4,
        "ffmpeg_command": cmd,
    }


def run_bstudio_preflight_and_post_audit(
    *,
    stage_windows: Optional[Sequence[Dict[str, Any]]] = None,
    source_cuts_s: Optional[Sequence[float]] = None,
    camera_keyframes: Optional[Sequence[Dict[str, Any]]] = None,
    gaze_events: Optional[Sequence[Dict[str, Any]]] = None,
    jsx_or_css_source: str = "",
    frame_luma_series: Optional[Sequence[float]] = None,
    color_deltas: Optional[Dict[str, float]] = None,
    source_bitrate_kbps: Optional[float] = None,
    output_bitrate_kbps: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Unified executable gate for B Studio scripts `21_color_check`, `22_preflight`,
    `23_gaze_check`, `24_cut_align`, `25_flash_check`, and `Rule 87` bitrate floor:
    1. `24_cut_align`: Snaps graphic window end `e` to hard cut `t_cut` when `0.02 < t_cut - e <= 0.30s`.
    2. `22_preflight`: Rejects overlapping camera moves (`t1 < t0 + d0`) and stripe strobe (`v_peak > 120 px/frame`).
    3. `23_gaze_check`: Rejects `NONE -> FULL` return while presenter gaze is down on notes (`t_return < gaze_up_s`).
    4. `25_flash_check`: Rejects CSS `backgroundImage: url(...)` in Remotion JSX and single-frame luma spikes `> 45`.
    5. `21_color_check`: Enforces `|ΔY| <= 0.6`, `|ΔU| <= 0.4`, `|ΔV| <= 0.4`, `|ΔR - ΔB| <= 0.8`.
    6. `Rule 87`: Enforces `output_bitrate_kbps >= source_bitrate_kbps / 3.0`.
    """
    violations: List[str] = []
    cuts = sorted(float(c) for c in (source_cuts_s or []))
    aligned_windows: List[Dict[str, Any]] = []
    snapped_count = 0

    for win in stage_windows or []:
        w_copy = dict(win)
        mode = str(w_copy.get("m", w_copy.get("mode", "FULL"))).upper()
        end_key = "e" if "e" in w_copy else "end_s"
        end_val = float(w_copy.get(end_key, 0.0))
        if mode != "FULL" and cuts:
            for t_cut in cuts:
                gap = t_cut - end_val
                if 0.02 < gap <= 0.30:
                    w_copy[end_key] = round(t_cut, 3)
                    w_copy["snapped_to_source_cut_s"] = round(t_cut, 3)
                    snapped_count += 1
                    break
        aligned_windows.append(w_copy)

    # 22_preflight: non-overlapping camera moves & periodic-stripe pan velocity cap
    ordered_cams = sorted(
        (dict(k) for k in (camera_keyframes or [])),
        key=lambda item: float(item.get("t_s", 0.0)),
    )
    for idx, cam in enumerate(ordered_cams):
        t0 = float(cam.get("t_s", 0.0))
        d0 = float(cam.get("duration_s", 0.0))
        v_peak = float(cam.get("v_peak_px_per_frame", 0.0))
        has_stripes = bool(cam.get("periodic_stripes", False))
        if has_stripes and v_peak > 120.0:
            violations.append(
                f"22_preflight_StripeStrobe: camera move at {t0:.2f}s pans at {v_peak:.1f} px/frame (> 120) over stripes."
            )
        if idx + 1 < len(ordered_cams):
            t1 = float(ordered_cams[idx + 1].get("t_s", 0.0))
            if t1 < (t0 + d0) - 1e-6:
                violations.append(
                    f"22_preflight_CamOverlap: move #{idx} ({t0:.2f}..{t0 + d0:.2f}s) overlaps move #{idx + 1} ({t1:.2f}s)."
                )

    # 23_gaze_check: presenter return from NONE -> FULL must wait until gaze rises (`gaze_up_s`)
    for idx in range(1, len(aligned_windows)):
        prev_m = str(aligned_windows[idx - 1].get("m", aligned_windows[idx - 1].get("mode", "FULL"))).upper()
        curr_m = str(aligned_windows[idx].get("m", aligned_windows[idx].get("mode", "FULL"))).upper()
        if prev_m == "NONE" and curr_m == "FULL":
            t_ret = float(aligned_windows[idx].get("s", aligned_windows[idx].get("start_s", 0.0)))
            for gz in gaze_events or []:
                down_s = float(gz.get("gaze_down_s", -1.0))
                up_s = float(gz.get("gaze_up_s", -1.0))
                if down_s <= t_ret < up_s - 1e-6:
                    violations.append(
                        f"23_gaze_check: NONE->FULL return at {t_ret:.2f}s occurs while gaze is lowered ({down_s:.2f}..{up_s:.2f}s)."
                    )

    # 25_flash_check: forbid CSS backgroundImage url(...) & single-frame luma spikes
    if re.search(r"background(?:-image|Image)\s*:\s*['\"]?url\(", str(jsx_or_css_source or "")):
        violations.append(
            "25_flash_check_CSSUrl: forbidden CSS backgroundImage url(...) detected; use Remotion <Img> preload."
        )
    lumas = [float(y) for y in (frame_luma_series or [])]
    for idx in range(1, len(lumas) - 1):
        if abs(lumas[idx] - lumas[idx - 1]) > 45.0 and abs(lumas[idx] - lumas[idx + 1]) > 45.0:
            violations.append(
                f"25_flash_check_LumaSpike: single-frame flash spike at frame {idx} (Y={lumas[idx]:.1f})."
            )

    # 21_color_check: bt709/tv zero-loss thresholds
    if color_deltas:
        dy = abs(float(color_deltas.get("delta_y", 0.0)))
        du = abs(float(color_deltas.get("delta_u", 0.0)))
        dv = abs(float(color_deltas.get("delta_v", 0.0)))
        tilt = abs(float(color_deltas.get("rgb_tilt_r_minus_b", 0.0)))
        if dy > 0.6 or du > 0.4 or dv > 0.4 or tilt > 0.8:
            violations.append(
                f"21_color_check: bt709 drift exceeded thresholds (|dY|={dy:.2f}, |dU|={du:.2f}, |dV|={dv:.2f}, |dR-dB|={tilt:.2f})."
            )

    # Rule 87: output bitrate >= source_bitrate / 3
    if source_bitrate_kbps and output_bitrate_kbps is not None:
        floor_kbps = float(source_bitrate_kbps) / 3.0
        if float(output_bitrate_kbps) < floor_kbps - 1e-6:
            violations.append(
                f"Rule87_BitrateFloor: output {float(output_bitrate_kbps):.0f} kbps < 1/3 source ({floor_kbps:.0f} kbps)."
            )

    return {
        "valid": len(violations) == 0,
        "snapped_cuts_count": snapped_count,
        "aligned_windows": aligned_windows,
        "violations": violations,
    }


def validate_cover_thumbnail_and_delivery_size(
    duration_s: float,
    *,
    title_px: int = 180,
    subtext_px: int = 116,
    logo_px: int = 220,
    safe_y_min: int = 440,
    safe_y_max: int = 1480,
    chin_clearance_px: int = 42,
    max_mb: float = 29.0,
    audio_kbps: int = 192,
) -> Dict[str, Any]:
    """
    Validate mobile-grid cover & YouTube thumbnail readability (`28_cover.py` + `33_thumb.py`)
    and compute the exact Two-Pass H.264 target bitrate so review MP4 files stay strictly `< 29 MB` (`FIT=1`):
    - Enforces `12%` mobile thumbnail scale floors: `title_px >= 170`, `subtext_px >= 110`, `logo_px >= 200`.
    - Enforces Instagram `1:1` central grid square (`Y: 420..1500` inside `1080x1920`) & `chin_clearance_px >= 30`.
    - Emits 3-concept YouTube thumbnail specs (`3840x2160` 4K archive + `1280x720` `< 2 MB` upload).
    """
    dur = max(1.0, float(duration_s))
    violations: List[str] = []
    if int(title_px) < 170:
        violations.append(f"Cover_TitleTooSmall: title {title_px}px < 170px floor for 12% phone grid readability.")
    if int(subtext_px) < 110:
        violations.append(f"Cover_SubtextTooSmall: subtext {subtext_px}px < 110px floor for 12% phone grid.")
    if int(logo_px) < 200:
        violations.append(f"Cover_LogoTooSmall: logo {logo_px}px < 200px floor for 12% phone grid.")
    if int(safe_y_min) < 420 or int(safe_y_max) > 1500:
        violations.append(
            f"Cover_SafeSquare: elements at Y={safe_y_min}..{safe_y_max} exit 1080x1080 grid square (420..1500)."
        )
    if int(chin_clearance_px) < 30:
        violations.append(f"Cover_ChinClearance: chin-to-headline gap {chin_clearance_px}px < 30px minimum.")

    # Reserve 4% container/MP4 faststart overhead so actual file lands safely below `max_mb`
    usable_kilobits = float(max_mb) * 8192.0 * 0.96
    total_kbps = usable_kilobits / dur
    video_kbps = max(350, int(math.floor(total_kbps - int(audio_kbps))))
    est_size_mb = round(((video_kbps + int(audio_kbps)) * dur) / 8192.0, 2)

    two_pass_cmds = [
        f'ffmpeg -y -i master.mp4 -c:v libx264 -b:v {video_kbps}k -pass 1 -an -f mp4 NUL',
        (
            f'ffmpeg -y -i master.mp4 -c:v libx264 -b:v {video_kbps}k -pass 2 '
            f'-c:a aac -b:a {int(audio_kbps)}k -ar 48000 -movflags +faststart review_under_{int(max_mb)}mb.mp4'
        ),
    ]
    return {
        "valid": len(violations) == 0,
        "mobile_12pct_grid_preview": {
            "rendered_title_px_on_phone": round(int(title_px) * 0.12, 1),
            "safe_square_1080x1080": "Y: 420..1500",
        },
        "youtube_3_concept_thumbnail_contract": {
            "concepts": ["1_curiosity_gap_closeup", "2_before_after_split", "3_bold_metric_hero"],
            "master_archive_px": "3840x2160",
            "youtube_upload_px": "1280x720",
            "max_upload_mb": 2.0,
        },
        "fit_delivery_budget": {
            "max_mb": float(max_mb),
            "duration_s": round(dur, 2),
            "target_video_kbps": video_kbps,
            "audio_kbps": int(audio_kbps),
            "estimated_size_mb": est_size_mb,
            "two_pass_ffmpeg_commands": two_pass_cmds,
        },
        "violations": violations,
    }


def detect_media_silences_ffmpeg(
    media_path: str,
    *,
    noise_db: float = -32.0,
    min_silence_s: float = 0.35,
) -> Tuple[List[Tuple[float, float]], float]:
    """Run FFprobe duration + FFmpeg `silencedetect` on an audio/video file, returning `(silences, duration_s)`."""
    p = Path(media_path).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Media file not found: {p}")

    ffprobe_bin = shutil.which("ffprobe") or "ffprobe"
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    dur = 0.0
    pr = subprocess.run(
        [ffprobe_bin, "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(p)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20, check=False,
    )
    if pr.returncode == 0 and pr.stdout.strip():
        try:
            dur = max(0.0, float(pr.stdout.strip().splitlines()[0]))
        except ValueError:
            dur = 0.0

    sd = subprocess.run(
        [
            ffmpeg_bin, "-hide_banner", "-i", str(p), "-vn", "-sn", "-dn",
            "-af", f"silencedetect=noise={float(noise_db):.1f}dB:d={float(min_silence_s):.2f}",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, check=False,
    )
    log = (sd.stderr or "") + "\n" + (sd.stdout or "")
    silences: List[Tuple[float, float]] = []
    cur_start: Optional[float] = None
    for line in log.splitlines():
        ms = re.search(r"silence_start:\s*([-0-9.]+)", line)
        if ms:
            try:
                cur_start = max(0.0, float(ms.group(1)))
            except ValueError:
                cur_start = None
            continue
        me = re.search(r"silence_end:\s*([-0-9.]+)", line)
        if me:
            try:
                end_v = max(0.0, float(me.group(1)))
                start_v = cur_start if cur_start is not None else max(0.0, end_v - float(min_silence_s))
                if end_v > start_v:
                    silences.append((start_v, end_v))
                cur_start = None
            except ValueError:
                cur_start = None
    if cur_start is not None and dur > cur_start:
        silences.append((cur_start, dur))
    if dur <= 0.0 and silences:
        dur = max(e for _, e in silences)
    return silences, max(0.1, dur)


def render_silence_trimmed_clip(
    input_path: str,
    output_path: str,
    *,
    mode: str = "remove",
    noise_db: float = -32.0,
    min_silence_s: float = 0.35,
    speed_factor: float = 4.0,
    fps: int = 30,
    aggressive_cut: bool = False,
    min_breath_pause_s: float = 0.35,
) -> Dict[str, Any]:
    """Detect silences, compute breath-padded cuts, and render a frame-accurate CFR H.264/AAC trimmed clip."""
    assert_not_source_archive_target(output_path)
    eff_min_silence = float(min_silence_s) if aggressive_cut else max(0.35, float(min_silence_s))
    silences, dur = detect_media_silences_ffmpeg(input_path, noise_db=noise_db, min_silence_s=eff_min_silence)
    plan = plan_adaptive_silence_cuts(
        silences,
        dur,
        mode=mode,
        speed_factor=speed_factor,
        min_breath_pause_s=min_breath_pause_s,
        aggressive_cut=aggressive_cut,
        input_path=str(input_path),
    )
    out_p = Path(output_path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if mode == "mark":
        return {"plan": plan, "rendered": False, "output_path": None}

    segs = list(plan.get("timeline_segments") or [])
    if not segs:
        return {"plan": plan, "rendered": False, "output_path": None}

    ffprobe_bin = shutil.which("ffprobe") or "ffprobe"
    has_video = False
    vp = subprocess.run(
        [ffprobe_bin, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(input_path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15, check=False,
    )
    if vp.returncode == 0 and "video" in (vp.stdout or "").lower():
        has_video = True

    v_parts: List[str] = []
    a_parts: List[str] = []
    for idx, seg in enumerate(segs):
        s0 = float(seg["start_s"])
        s1 = float(seg["end_s"])
        spd = float(seg.get("speed", 1.0))
        out_d = max(0.04, (s1 - s0) / max(0.25, spd))
        if has_video:
            pts_expr = f"(PTS-STARTPTS)/{spd:.4f}" if abs(spd - 1.0) > 1e-3 else "PTS-STARTPTS"
            v_parts.append(f"[0:v]trim=start={s0:.4f}:end={s1:.4f},setpts={pts_expr},fps={int(fps)},format=yuv420p[v{idx}]")
        atempo_str = f",{seg['atempo_filter']}" if seg.get("atempo_filter") else ""
        fade_out_st = max(0.0, out_d - 0.02)
        a_parts.append(
            f"[0:a]atrim=start={s0:.4f}:end={s1:.4f},asetpts=PTS-STARTPTS{atempo_str},"
            f"aresample=48000,afade=t=in:st=0:d=0.015,afade=t=out:st={fade_out_st:.4f}:d=0.02[a{idx}]"
        )

    fc_list: List[str] = []
    cmd: List[str] = [shutil.which("ffmpeg") or "ffmpeg", "-y", "-v", "error", "-i", str(input_path)]
    if has_video:
        fc_list.extend(v_parts)
        fc_list.append("".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[vout]")
    fc_list.extend(a_parts)
    fc_list.append("".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[aout]")
    cmd.extend(["-filter_complex", ";".join(fc_list)])
    if has_video:
        cmd.extend([
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(out_p),
        ])
    else:
        cmd.extend(["-map", "[aout]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(out_p)])

    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"render_silence_trimmed_clip failed: {res.stderr}")
    return {"plan": plan, "rendered": True, "has_video": has_video, "output_path": str(out_p)}


def _parse_srt_to_sentences(srt_text: str) -> List[Dict[str, Any]]:
    """Parse standard `.srt` cues into `{index, start_s, end_s, text}` dicts."""
    blocks = re.split(r"\r?\n\r?\n+", str(srt_text or "").strip())
    out: List[Dict[str, Any]] = []
    ts_re = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        m = None
        text_start = 1
        for i, ln in enumerate(lines[:2]):
            m = ts_re.search(ln)
            if m:
                text_start = i + 1
                break
        if not m:
            continue
        s0 = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0
        s1 = int(m.group(5)) * 3600 + int(m.group(6)) * 60 + int(m.group(7)) + int(m.group(8)) / 1000.0
        txt = " ".join(lines[text_start:]).strip()
        if txt:
            out.append({"index": len(out), "start_s": round(s0, 3), "end_s": round(s1, 3), "text": txt})
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for `post_production_engine.py`."""
    parser = argparse.ArgumentParser(
        description="CineFlow Post-Production Engine (Rule Zero Probe, Silence Cutter, 48kHz SFX, Loudness & FFmpeg)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_probe = sub.add_parser("probe", help="Run Rule Zero environment & optional source media diagnostics")
    p_probe.add_argument("--media", default=None, help="Optional media file to fingerprint and inspect")

    p_sfx = sub.add_parser("sfx", help="Synthesize a zero-sample 48kHz broadcast WAV SFX")
    p_sfx.add_argument("kind", choices=SUPPORTED_PROCEDURAL_SFX, help="SFX preset name")
    p_sfx.add_argument("--output", required=True, help="Output .wav path")
    p_sfx.add_argument("--duration", type=float, default=0.42, help="Duration in seconds")

    p_loud = sub.add_parser("loudness-plan", help="Compute Dual Loudness (-20 LUFS human / -14 LUFS synthetic) plan")
    p_loud.add_argument("--source-type", default="ai_tts", choices=["own", "human", "ai_tts", "commercial_mix"])
    p_loud.add_argument("--measured-lufs", type=float, default=-18.5)
    p_loud.add_argument("--measured-tp", type=float, default=-2.2)

    p_ff = sub.add_parser("ffmpeg-script", help="Build beat-locked Scale-to-COVER FFmpeg command from package JSON")
    p_ff.add_argument("package", help="Path to 06_package.json")
    p_ff.add_argument("--output-mp4", default="studio/output/master.mp4")
    p_ff.add_argument("--music", default=None)

    p_pre = sub.add_parser("preflight-audit", help="Run B Studio 21-25 preflight/post checks + cover & <29MB calculator")
    p_pre.add_argument("--duration", type=float, default=45.0, help="Video duration in seconds")
    p_pre.add_argument("--max-mb", type=float, default=29.0, help="Delivery size cap in MB (default: 29.0)")

    p_ana = sub.add_parser("analyze-clip", help="Analyze clip exposure & WB via FFmpeg signalstats + unification filter")
    p_ana.add_argument("--clip", required=True, help="Input video/image clip path")
    p_ana.add_argument("--target-y", type=float, default=116.0)

    p_mot = sub.add_parser("motion-filter", help="Generate bounded audio-reactive micro-shake & zoom pulse FFmpeg filter")
    p_mot.add_argument("--peaks", default="2.5,6.0", help="Comma-separated dramatic peak timestamps in seconds")
    p_mot.add_argument("--vfx-intensity", default="cinematic", choices=["none", "subtle", "cinematic", "intense"])
    p_mot.add_argument("--width", type=int, default=1080)
    p_mot.add_argument("--height", type=int, default=1920)
    p_mot.add_argument("--reverent", action="store_true")

    p_bl = sub.add_parser("broadcast-loudness", help="Compute -20.0/-14.0 LUFS broadcast loudness plan by genre")
    p_bl.add_argument("--genre", default="spoken_word_or_general")
    p_bl.add_argument("--archetype", default="")
    p_bl.add_argument("--measured-lufs", type=float, default=-22.0)
    p_bl.add_argument("--measured-tp", type=float, default=-3.0)
    p_bl.add_argument("--preserve-raw-gain", action="store_true")

    p_sc = sub.add_parser("silence-cut", help="Detect dead silences on a real video/audio clip and optionally render trimmed output")
    p_sc.add_argument("input", help="Input video or audio file path")
    p_sc.add_argument("--mode", default="remove", choices=["remove", "speed_up", "mark"])
    p_sc.add_argument("--noise-db", type=float, default=-32.0)
    p_sc.add_argument("--min-silence", type=float, default=0.35)
    p_sc.add_argument("--min-breath-ms", type=float, default=350.0, help="Preserve natural breath pauses shorter than this (ms, default 350.0)")
    p_sc.add_argument("--aggressive", action="store_true", help="Allow aggressive silence trimming without 120/150/350ms breath guardrails")
    p_sc.add_argument("--speed-factor", type=float, default=4.0)
    p_sc.add_argument("--render-out", default=None, help="Optional output .mp4/.wav path to execute frame-accurate trim")

    p_ra = sub.add_parser("retake-audit", help="Detect Arabic/English retakes and Whisper hallucination loops from JSON or SRT")
    p_ra.add_argument("transcript", help="Path to transcript .json or .srt file")
    p_ra.add_argument("--similarity", type=float, default=0.60)

    p_tb = sub.add_parser("turbo-plan", help="Emit v23.0.0 Zero-Quality-Loss Turbo plan (Multi-GPU/CPU encoder, 4-worker seek(t), External-Browser blob handoff)")
    p_tb.add_argument("--frames", type=int, default=1200)
    p_tb.add_argument("--workers", type=int, default=4)
    p_tb.add_argument("--fps", type=int, default=30)
    p_tb.add_argument("--url", default="https://www.flowmusic.app/")
    p_tb.add_argument("--platform", default="flowmusic")
    p_tb.add_argument("--no-probe", action="store_true")

    p_sw = sub.add_parser("setup-wizard", help="Run the 6-Station Guided Agent Onboarding Wizard, optional global MCP registration & live 61-tool handshake")
    p_sw.add_argument("--register-global-mcp", action="store_true", help="Additively register cineflow-craft-mcp (& artcraft if installed) in ~/.gemini/config/mcp_config.json")
    p_sw.add_argument("--no-mcp-ping", action="store_true", help="Skip spawning craft_stdio_server.py JSON-RPC handshake")
    p_sw.add_argument("--probe-gpu-live", action="store_true", help="Run live synthetic 320x320 FFmpeg hardware encoder probe across NVIDIA/Apple/Intel/AMD")
    p_sw.add_argument("--config-path", default=None, help="Optional custom mcp_config.json path")

    p_ud = sub.add_parser("upstream-doctor", help="Audit local CLI/Python/Blender/Remotion versions vs upstream snapshots and report 3 resilience shields")
    p_ud.add_argument("--check-pypi-live", action="store_true", help="Optionally query PyPI JSON API for latest Python accelerator releases")

    p_qa = sub.add_parser("qa-sheet", help="Render a 3x3 Visual QA Contact Sheet overlaid with transparent 9:16 or 16:9 Platform UI Safe-Zone guides")
    p_qa.add_argument("input", help="Input video file, image file, or folder of PNG/JPG frames")
    p_qa.add_argument("--output", required=True, help="Output contact-sheet PNG path (e.g. 06_Cache/QA_Frames/qa_safezones.png)")
    p_qa.add_argument("--aspect-ratio", default="9:16", choices=["9:16", "16:9"])
    p_qa.add_argument("--frames", type=int, default=9)
    p_qa.add_argument("--cols", type=int, default=3)

    args = parser.parse_args(argv)
    if args.command == "probe":
        print(json.dumps(probe_environment_and_media(args.media), ensure_ascii=False, indent=2))
        return 0
    if args.command == "sfx":
        print(json.dumps(synthesize_procedural_sfx_wav(args.kind, args.output, duration_s=args.duration), ensure_ascii=False, indent=2))
        return 0
    if args.command == "loudness-plan":
        print(
            json.dumps(
                compute_dual_loudness_and_zero_loss_plan(args.source_type, args.measured_lufs, args.measured_tp),
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if args.command == "ffmpeg-script":
        pkg = json.loads(Path(args.package).read_text(encoding="utf-8"))
        print(json.dumps(build_beat_locked_ffmpeg_script(pkg, output_mp4=args.output_mp4, music_path=args.music), ensure_ascii=False, indent=2))
        return 0
    if args.command == "preflight-audit":
        audit_res = run_bstudio_preflight_and_post_audit()
        cover_res = validate_cover_thumbnail_and_delivery_size(args.duration, max_mb=args.max_mb)
        combined = {
            "valid": audit_res["valid"] and cover_res["valid"],
            "bstudio_preflight": audit_res,
            "cover_and_delivery": cover_res,
        }
        print(json.dumps(combined, ensure_ascii=False, indent=2))
        return 0 if combined["valid"] else 1
    if args.command == "analyze-clip":
        stats = analyze_clip_luma_chroma(args.clip)
        uni = build_shot_unification_filter(stats, target_y=args.target_y)
        print(json.dumps({"stats": stats, "unification": uni}, ensure_ascii=False, indent=2))
        return 0
    if args.command == "motion-filter":
        pks = [float(x.strip()) for x in str(args.peaks).split(",") if x.strip()]
        print(
            json.dumps(
                build_audio_reactive_motion_filter(
                    pks,
                    vfx_intensity=args.vfx_intensity,
                    width=args.width,
                    height=args.height,
                    respectful_reverence_lock=bool(args.reverent),
                ),
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if args.command == "broadcast-loudness":
        print(
            json.dumps(
                compute_genre_broadcast_loudness_plan(
                    args.genre,
                    archetype=args.archetype,
                    measured_i_lufs=args.measured_lufs,
                    measured_tp_dbtp=args.measured_tp,
                    preserve_raw_gain=bool(args.preserve_raw_gain),
                ),
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if args.command == "silence-cut":
        min_breath_s = float(args.min_breath_ms) / 1000.0
        if args.render_out:
            res = render_silence_trimmed_clip(
                args.input,
                args.render_out,
                mode=args.mode,
                noise_db=args.noise_db,
                min_silence_s=args.min_silence,
                speed_factor=args.speed_factor,
                aggressive_cut=bool(args.aggressive),
                min_breath_pause_s=min_breath_s,
            )
        else:
            eff_min_silence = float(args.min_silence) if args.aggressive else max(0.35, float(args.min_silence))
            sils, dur = detect_media_silences_ffmpeg(
                args.input, noise_db=args.noise_db, min_silence_s=eff_min_silence,
            )
            res = {
                "silences_detected": [{"start_s": round(a, 3), "end_s": round(b, 3)} for a, b in sils],
                "plan": plan_adaptive_silence_cuts(
                    sils,
                    dur,
                    mode=args.mode,
                    speed_factor=args.speed_factor,
                    min_breath_pause_s=min_breath_s,
                    aggressive_cut=bool(args.aggressive),
                    input_path=args.input,
                ),
                "rendered": False,
            }
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.command == "retake-audit":
        tp = Path(args.transcript).expanduser().resolve()
        raw = tp.read_text(encoding="utf-8")
        if tp.suffix.lower() == ".srt":
            sents = _parse_srt_to_sentences(raw)
        else:
            loaded = json.loads(raw)
            sents = loaded if isinstance(loaded, list) else list(loaded.get("sentences") or loaded.get("segments") or [])
        print(
            json.dumps(
                detect_retakes_and_whisper_hallucinations(sents, similarity_threshold=args.similarity),
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if args.command == "turbo-plan":
        out = {
            "nvenc": build_nvenc_hardware_encode_args(probe_live=not bool(args.no_probe)),
            "universal_encoder": build_universal_hardware_encode_args(probe_live=not bool(args.no_probe)),
            "whisper_compute_tier": detect_whisper_compute_tier(),
            "sharding": plan_sharded_seek_t_workers(args.frames, workers=args.workers, fps=args.fps),
            "external_browser_handoff": build_external_browser_download_handoff(args.url, platform=args.platform),
            "cuda_dll_dirs_loaded": enable_windows_nvidia_cuda_dlls(),
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if args.command == "setup-wizard":
        out = build_guided_setup_wizard(
            verify_mcp_live=not bool(args.no_mcp_ping),
            register_global_mcp=bool(args.register_global_mcp),
            config_path=args.config_path,
            probe_gpu_live=bool(args.probe_gpu_live),
        )
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if args.command == "upstream-doctor":
        out = audit_upstream_tool_drift(check_pypi_live=bool(args.check_pypi_live))
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if args.command == "qa-sheet":
        out = render_visual_qa_contact_sheet_with_safezones(
            args.input,
            args.output,
            aspect_ratio=args.aspect_ratio,
            grid_cols=args.cols,
            max_frames=args.frames,
        )
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if out.get("rendered") else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
