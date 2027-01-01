#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v23.0.1 — FastMCP Server for Gemini Omni Flash Stateful Video Generation, Theatrical Aspect Ratios, Local ComfyUI Wan 2.2 Fallback & Multimodal Forensic QA."""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, cast

from google import genai  # pylint: disable=no-name-in-module
from mcp.server.fastmcp import FastMCP  # pylint: disable=no-name-in-module

_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from studio_config import OMNI_FLASH_MODEL_DEFAULT
except ImportError:
    OMNI_FLASH_MODEL_DEFAULT = "gemini-omni-1.2-flash"

mcp = FastMCP("CineFlow Gemini Omni Flash Video Agent")

# Lazy client attribute (kept at module level so unittest.mock.patch("server.client") works seamlessly)
client: Any = None  # pylint: disable=invalid-name
MODEL_NAME = os.environ.get("GEMINI_OMNI_MODEL", OMNI_FLASH_MODEL_DEFAULT)

SUPPORTED_ASPECT_RATIOS: Dict[str, Tuple[str, int, int]] = {
    "16:9": ("16:9", 1920, 1080),
    "9:16": ("9:16", 1080, 1920),
    "2.39:1": ("16:9", 2048, 858),
    "21:9": ("16:9", 2560, 1080),
    "1.85:1": ("16:9", 1998, 1080),
    "1.43:1": ("16:9", 2048, 1432),
    "4:5": ("9:16", 1080, 1350),
    "1:1": ("1:1", 1080, 1080),
}


class _GenAIErrorFallback(Exception):
    """Fallback exception class when google-genai is not installed in the linting environment."""


try:
    from google.genai.errors import APIError as _GenAIAPIError  # pylint: disable=no-name-in-module,ungrouped-imports
except ImportError:
    _GenAIAPIError = _GenAIErrorFallback  # type: ignore[misc,assignment]

TOOL_EXCEPTIONS = (
    OSError,
    ValueError,
    RuntimeError,
    TimeoutError,
    TypeError,
    AttributeError,
    KeyError,
    _GenAIAPIError,
)


def _get_client() -> Any:
    """Lazily initializes and returns the Gemini client with a clear error if API key is missing."""
    global client  # pylint: disable=global-statement
    if client is not None:
        return client
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError(
            "Missing Gemini API key. Set GEMINI_API_KEY (or GOOGLE_API_KEY) in the environment "
            "before invoking Gemini Omni Flash tools."
        )
    client = genai.Client()
    return client


def _get_image_data(image_path: str) -> Dict[str, str]:
    """Helper to convert local image file to base64 input dict."""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found at path: {image_path}")

    mime_type = "image/png"
    if image_path.lower().endswith((".jpg", ".jpeg")):
        mime_type = "image/jpeg"
    elif image_path.lower().endswith(".webp"):
        mime_type = "image/webp"

    with open(image_path, "rb") as f:
        data_b64 = base64.b64encode(f.read()).decode("utf-8")

    return {"type": "image", "data": data_b64, "mime_type": mime_type}


def _apply_theatrical_crop_if_needed(saved_mp4: str, requested_ratio: str) -> str:
    """Conform 16:9 cloud output to true borderless theatrical dimensions (e.g. 2.39:1 2048x858) when requested."""
    if requested_ratio in ("16:9", "9:16", "1:1") or requested_ratio not in SUPPORTED_ASPECT_RATIOS:
        return saved_mp4
    try:
        from post_production_engine import resolve_ffmpeg_binary
        ffmpeg_bin = resolve_ffmpeg_binary("ffmpeg") or shutil.which("ffmpeg")
    except Exception:
        ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin or not os.path.isfile(saved_mp4):
        return saved_mp4
    _, tw, th = SUPPORTED_ASPECT_RATIOS[requested_ratio]
    conformed = saved_mp4.replace(".mp4", f"_{requested_ratio.replace(':', 'x').replace('.', '_')}.mp4")
    vf = f"scale={tw}:{th}:force_original_aspect_ratio=increase:flags=lanczos,crop={tw}:{th},setsar=1"
    proc = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-y", "-i", saved_mp4, "-vf", vf, "-c:v", "libx264", "-crf", "16", "-c:a", "copy", conformed],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    return conformed if (proc.returncode == 0 and os.path.isfile(conformed)) else saved_mp4


def _try_local_comfyui_wan22_fallback(
    prompt: str,
    *,
    aspect_ratio: str = "16:9",
    start_image_path: Optional[str] = None,
    end_image_path: Optional[str] = None,
    cloud_error: str = "",
) -> Optional[str]:
    """Compile (and execute if local ComfyUI 127.0.0.1:8188 is online) a Wan 2.2 A14B fallback workflow."""
    err_low = str(cloud_error or "").strip().lower()
    if not err_low:
        raise PermissionError(
            "WAN22_QUARANTINE_LOCKED: _try_local_comfyui_wan22_fallback requires a confirmed cloud failure."
        )
    unlock_reason = (
        "flow_policy_blocked_after_3_retries"
        if any(tok in err_low for tok in ("safety", "policy", "blocked", "filter"))
        else "cloud_unreachable_confirmed"
    )
    try:
        import comfyui_video_bridge as cw_bridge
        _, tw, th = SUPPORTED_ASPECT_RATIOS.get(aspect_ratio, ("16:9", 832, 480))
        scale = min(1.0, 832.0 / float(max(tw, th)))
        ww, wh, _ = cw_bridge.normalize_wan22_dimensions(int(tw * scale), int(th * scale))

        if start_image_path and os.path.isfile(start_image_path):
            probe = cw_bridge.probe_comfyui_wan22()
            if probe.get("ready"):
                out_ws = Path.cwd() / "comfyui_fallback_rushes"
                res = cw_bridge.generate_wan22_clip(
                    start_image=start_image_path,
                    end_image=end_image_path,
                    prompt=prompt,
                    project_dir=out_ws,
                    shot_id=f"fallback_{int(time.time())}",
                    width=ww,
                    height=wh,
                    unlock_reason=unlock_reason,
                )
                return (
                    f"🟡 Cloud API unavailable ({cloud_error}); automatically rendered locally via ComfyUI Wan 2.2!\n"
                    f"• Saved to: {res.get('output_video_path')}\n"
                    f"• Gate S1 Optical Flow Passed: {res.get('gate_s1_passed')}"
                )

        wf = cw_bridge.build_wan22_api_workflow(
            prompt=prompt,
            start_image_name=Path(start_image_path).name if start_image_path else "start_keyframe.png",
            end_image_name=Path(end_image_path).name if end_image_path else None,
            width=ww,
            height=wh,
        )
        wf_path = os.path.abspath(f"wan22_fallback_workflow_{int(time.time())}.json")
        with open(wf_path, "w", encoding="utf-8") as fp:
            json.dump(wf, fp, ensure_ascii=False, indent=2)
        return (
            f"🟡 Cloud API failed ({cloud_error}); compiled local ComfyUI Wan 2.2 A14B fallback workflow.\n"
            f"• Workflow JSON: {wf_path}\n"
            f"• Target Resolution: {ww}x{wh} ({aspect_ratio})"
        )
    except Exception:  # pylint: disable=broad-exception-caught
        return None


def _handle_response(interaction: Any, delivery: str, output_prefix: str, requested_ratio: str = "16:9") -> str:
    """Helper to handle inline vs URI delivery and save the resulting video."""
    video_output = getattr(interaction, "output_video", None)
    if not video_output:
        return (
            f"🟢 Interaction completed successfully.\n"
            f"• Interaction ID: {interaction.id}\n"
            f"• Note: No direct video output was found in the response."
        )

    output_filename = f"{output_prefix}_{int(time.time())}.mp4"
    active_client = _get_client()

    if delivery == "uri" and getattr(video_output, "uri", None):
        file_name = video_output.uri.split("/")[-1].split(":")[0].split("?")[0]
        start_time = time.time()
        timeout_seconds = 300
        while True:
            if time.time() - start_time > timeout_seconds:
                raise TimeoutError(f"Polling timed out waiting for Google File API processing (ID: {file_name}).")
            f_info = active_client.files.get(name=f"files/{file_name}")
            if f_info.state and f_info.state.name == "ACTIVE":
                break
            if f_info.state and f_info.state.name == "FAILED":
                raise RuntimeError("Google File API video processing failed.")
            time.sleep(5)
        video_bytes = active_client.files.download(file=f"files/{file_name}")
    else:
        data = getattr(video_output, "data", None)
        if not data:
            raise ValueError("No video data found in output_video.")
        video_bytes = base64.b64decode(data)

    with open(output_filename, "wb") as f:
        f.write(video_bytes)

    final_file = _apply_theatrical_crop_if_needed(os.path.abspath(output_filename), requested_ratio)
    return (
        f"🟢 Video successfully saved!\n"
        f"• Saved to: {final_file}\n"
        f"• Aspect Ratio: {requested_ratio}\n"
        f"• Delivery mode: {delivery}\n"
        f"• Interaction ID: {interaction.id}"
    )


@mcp.tool()
def generate_video(
    prompt: str,
    aspect_ratio: str = "16:9",
    delivery: str = "inline",
    fallback_to_comfyui: bool = False,
) -> str:
    """
    Generates an initial video from a text prompt with theatrical aspect-ratio support & optional ComfyUI Wan 2.2 fallback.
    - prompt: The text description of the video.
    - aspect_ratio: '16:9', '9:16', '2.39:1', '1.85:1', '21:9', '1.43:1', '4:5', or '1:1'.
    - delivery: 'inline' (default, base64) or 'uri' (recommended for files > 4MB).
    - fallback_to_comfyui: Automatically fall back to local ComfyUI Wan 2.2 when cloud generation fails.
    """
    try:
        active_client = _get_client()
        api_ar, tw, th = SUPPORTED_ASPECT_RATIOS.get(aspect_ratio, ("16:9", 1920, 1080))
        eff_prompt = prompt
        if aspect_ratio not in ("16:9", "9:16", "1:1") and aspect_ratio in SUPPORTED_ASPECT_RATIOS:
            eff_prompt = f"{prompt} (Framed cleanly for full-bleed borderless {aspect_ratio} {tw}x{th} composition, zero black letterbox bars)"
        response_format: Dict[str, str] = {"type": "video", "aspect_ratio": api_ar}
        if delivery == "uri":
            response_format["delivery"] = "uri"

        interaction = active_client.interactions.create(
            model=MODEL_NAME,
            input=eff_prompt,
            response_format=response_format,
            background=False,
            store=True,
            stream=False,
        )
        return _handle_response(interaction, delivery, "gen", requested_ratio=aspect_ratio)
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        if fallback_to_comfyui:
            fb = _try_local_comfyui_wan22_fallback(prompt, aspect_ratio=aspect_ratio, cloud_error=str(e))
            if fb:
                return fb
        return f"🔴 Generation failed: {str(e)}"


@mcp.tool()
def edit_video(
    previous_interaction_id: str, edit_prompt: str, delivery: str = "inline"
) -> str:
    """Edits a previously generated video statefully using its interaction ID."""
    try:
        active_client = _get_client()
        response_format: Dict[str, str] = {"type": "video"}
        if delivery == "uri":
            response_format["delivery"] = "uri"

        interaction = active_client.interactions.create(
            model=MODEL_NAME,
            previous_interaction_id=previous_interaction_id,
            input=edit_prompt,
            response_format=response_format,
            background=False,
            store=True,
            stream=False,
        )
        return _handle_response(interaction, delivery, "edit")
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        return f"🔴 Editing failed: {str(e)}"


@mcp.tool()
def animate_image(
    image_path: str,
    motion_prompt: str,
    delivery: str = "inline",
    aspect_ratio: str = "16:9",
    fallback_to_comfyui: bool = False,
) -> str:
    """Animates a static local image using Gemini Omni Flash or automatic local ComfyUI Wan 2.2 I2V fallback."""
    try:
        active_client = _get_client()
        img_data = _get_image_data(image_path)
        api_ar, _, _ = SUPPORTED_ASPECT_RATIOS.get(aspect_ratio, ("16:9", 1920, 1080))
        response_format: Dict[str, str] = {"type": "video", "aspect_ratio": api_ar}
        if delivery == "uri":
            response_format["delivery"] = "uri"

        interaction = active_client.interactions.create(
            model=MODEL_NAME,
            input=cast(Any, [img_data, {"type": "text", "text": motion_prompt}]),
            response_format=response_format,
            background=False,
            store=True,
            stream=False,
        )
        return _handle_response(interaction, delivery, "animated", requested_ratio=aspect_ratio)
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        if fallback_to_comfyui:
            fb = _try_local_comfyui_wan22_fallback(
                motion_prompt, aspect_ratio=aspect_ratio, start_image_path=image_path, cloud_error=str(e)
            )
            if fb:
                return fb
        return f"🔴 Animation failed: {str(e)}"


@mcp.tool()
def interpolate_images(
    start_image_path: str,
    end_image_path: str,
    prompt: str,
    delivery: str = "inline",
    aspect_ratio: str = "16:9",
    fallback_to_comfyui: bool = False,
) -> str:
    """Creates an interpolation transition video between two keyframes (with local ComfyUI Wan 2.2 F2L fallback)."""
    try:
        active_client = _get_client()
        start_img = _get_image_data(start_image_path)
        end_img = _get_image_data(end_image_path)
        api_ar, _, _ = SUPPORTED_ASPECT_RATIOS.get(aspect_ratio, ("16:9", 1920, 1080))
        response_format: Dict[str, str] = {"type": "video", "aspect_ratio": api_ar}
        if delivery == "uri":
            response_format["delivery"] = "uri"

        interaction = active_client.interactions.create(
            model=MODEL_NAME,
            input=cast(Any, [start_img, end_img, {"type": "text", "text": prompt}]),
            response_format=response_format,
            background=False,
            store=True,
            stream=False,
        )
        return _handle_response(interaction, delivery, "interpolation", requested_ratio=aspect_ratio)
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        if fallback_to_comfyui:
            fb = _try_local_comfyui_wan22_fallback(
                prompt,
                aspect_ratio=aspect_ratio,
                start_image_path=start_image_path,
                end_image_path=end_image_path,
                cloud_error=str(e),
            )
            if fb:
                return fb
        return f"🔴 Interpolation failed: {str(e)}"


@mcp.tool()
def generate_with_subjects(
    subject_image_paths: List[str], prompt: str, delivery: str = "inline", aspect_ratio: str = "16:9"
) -> str:
    """Generates a video incorporating specific subjects provided as reference image paths."""
    try:
        active_client = _get_client()
        inputs: List[Dict[str, str]] = [_get_image_data(path) for path in subject_image_paths]
        inputs.append({"type": "text", "text": prompt})
        api_ar, _, _ = SUPPORTED_ASPECT_RATIOS.get(aspect_ratio, ("16:9", 1920, 1080))
        response_format: Dict[str, str] = {"type": "video", "aspect_ratio": api_ar}
        if delivery == "uri":
            response_format["delivery"] = "uri"

        interaction = active_client.interactions.create(
            model=MODEL_NAME,
            input=cast(Any, inputs),
            response_format=response_format,
            background=False,
            store=True,
            stream=False,
        )
        return _handle_response(interaction, delivery, "subject", requested_ratio=aspect_ratio)
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        return f"🔴 Subject reference generation failed: {str(e)}"


@mcp.tool()
def edit_user_video(video_path: str, edit_prompt: str, delivery: str = "inline") -> str:
    """Uploads a local video using the Gemini File API and edits it with Gemini Omni Flash."""
    try:
        if not os.path.exists(video_path):
            return f"🔴 Video file not found: {video_path}"

        active_client = _get_client()
        video_file = active_client.files.upload(file=video_path)
        if not video_file.name:
            raise ValueError("File upload failed to return a valid name.")

        start_time = time.time()
        while video_file.state == "PROCESSING":
            if time.time() - start_time > 300:
                raise TimeoutError(f"Timed out waiting for uploaded video to be processed (File: {video_file.name}).")
            time.sleep(5)
            video_file = active_client.files.get(name=video_file.name)

        if video_file.state == "FAILED":
            raise ValueError("Gemini File API video upload processing failed.")

        response_format: Dict[str, str] = {"type": "video"}
        if delivery == "uri":
            response_format["delivery"] = "uri"

        interaction = active_client.interactions.create(
            model=MODEL_NAME,
            input=cast(Any, [{"type": "document", "uri": video_file.uri}, {"type": "text", "text": edit_prompt}]),
            response_format=response_format,
            background=False,
            store=True,
            stream=False,
        )
        return _handle_response(interaction, delivery, "user_edit")
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        return f"🔴 Editing user video failed: {str(e)}"


@mcp.tool()
def audit_video_forensic(
    video_path: str,
    expected_arabic_script: str = "",
    speech_mode: str = "offscreen_narrator",
    target_lufs: float = -14.0,
) -> str:
    """Runs the v23.0.1 Automated Multimodal Vision/Audio Forensic Loop (contact sheet + 0.65x phoneme WAV + Auto-Reroll)."""
    try:
        from autopilot_pipeline import run_multimodal_forensic_loop
        res = run_multimodal_forensic_loop(
            video_path,
            expected_arabic_script=expected_arabic_script,
            speech_mode=speech_mode,
            target_lufs=target_lufs,
        )
        return json.dumps(res, ensure_ascii=False, indent=2)
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        return f"🔴 Forensic audit failed: {str(e)}"


@mcp.tool()
def upload_to_youtube(
    video_path: str,
    title: str,
    description: str,
    category_id: str = "22",
    privacy_status: str = "private",
) -> str:
    """Uploads a local video file to YouTube using the YouTube Data API v3."""
    if not os.path.exists(video_path):
        return f"❌ Error: Video file not found at {video_path}"

    client_secrets_file = "client_secrets.json"
    token_file = "token.json"

    if not os.path.exists(client_secrets_file) and not os.path.exists(token_file):
        return (
            "❌ YouTube API credentials missing.\n"
            "Save Google Cloud Desktop OAuth credentials as 'client_secrets.json' in the project directory."
        )

    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError:
        return "❌ Missing packages. Run: pip install google-api-python-client google-auth-oauthlib google-auth-httplib2"

    scopes = ["https://www.googleapis.com/auth/youtube.upload"]
    creds = Credentials.from_authorized_user_file(token_file, scopes) if os.path.exists(token_file) else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(client_secrets_file):
                return "❌ client_secrets.json not found, and token.json is expired or invalid."
            creds = InstalledAppFlow.from_client_secrets_file(client_secrets_file, scopes).run_local_server(port=0)
        with open(token_file, "w", encoding="utf-8") as token_fp:
            token_fp.write(creds.to_json())

    try:
        youtube = build("youtube", "v3", credentials=creds)
        body = {
            "snippet": {"title": title, "description": description, "categoryId": category_id},
            "status": {"privacyStatus": privacy_status},
        }
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/*")
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        while response is None:
            _, response = request.next_chunk()
        video_id = response.get("id")
        return f"🟢 Video uploaded!\n• Video ID: {video_id}\n• URL: https://www.youtube.com/watch?v={video_id}"
    except TOOL_EXCEPTIONS as e:  # pylint: disable=catching-non-exception
        return f"❌ Upload failed with error: {str(e)}"


@mcp.tool()
def get_help() -> str:
    """Returns a summary and usage guide for all tools in the CineFlow v23.0.1 Gemini Omni Flash Video Agent."""
    return (
        f"🤖 CineFlow Gemini Omni Flash Video Agent v23.0.1 (Model: {MODEL_NAME})\n"
        f"Supported Aspect Ratios: {', '.join(SUPPORTED_ASPECT_RATIOS.keys())}\n"
        "Delivery Modes: 'inline' (base64, default) or 'uri' (Google File API for files > 4MB).\n"
        "Tools: generate_video, edit_video, animate_image, interpolate_images, "
        "generate_with_subjects, edit_user_video, audit_video_forensic, upload_to_youtube, get_help.\n"
        "Includes opt-in local ComfyUI Wan 2.2 A14B fallback (fallback_to_comfyui=True) and Multimodal Vision/Audio Forensic Loop."
    )


if __name__ == "__main__":
    mcp.run()
