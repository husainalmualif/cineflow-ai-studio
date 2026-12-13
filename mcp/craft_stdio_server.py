#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v9.2.0 — Zero-Dependency Stdio MCP Server (`cineflow-craft-mcp`).

Exposes CineFlow's deterministic Editing Craft, Beat-Sync EDL, Speech-Ducking,
20-Font Arabic Typography Vault, Depth-Composited Reels (3D Orbit / Behind-the-Person /
Trial Reels), Song2MV, Huashu Energy Curve, Flow Music, Google AI Studio TTS,
Multi-Plugin Router, and CapCut/Multi-NLE Exporters over the Model Context Protocol
(JSON-RPC 2.0 over stdio) using 100% Python standard library.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from ecosystem_audio_hub import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_skill_ecosystem_collisions,
    build_aistudio_workflow,
    build_flowmusic_prompt,
    build_google_flow_generation_plan,
    route_to_installed_plugin,
)
from nle_project_exporters import export_capcut_project  # noqa: E402  # pylint: disable=wrong-import-position
from standalone_craft_engines import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_generative_shot_feasibility,
    audit_mobile_caption_styling,
    build_speech_ducking_envelope,
    generate_viral_hooks_and_outliers_plan,
    plan_depth_composited_reel_or_mv,
    plan_energy_matched_beat_edl,
    run_specialist_craft_council,
    select_arabic_font_pairing,
)
from studio_config import STUDIO_VERSION  # noqa: E402  # pylint: disable=wrong-import-position

PROTOCOL_VERSION = "2024-11-05"

TOOL_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "cineflow_route_ecosystem",
        "description": "Route a video/motion brief across all 11 installed plugins (288+ plugin skills, 385 total skills), Flow Music, Google AI Studio & CapCut MCP without collisions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "intent": {"type": "string", "description": "Arabic or English creative video brief."},
                "needs_music": {"type": "boolean", "default": False},
                "needs_voiceover": {"type": "boolean", "default": False},
            },
            "required": ["intent"],
        },
    },
    {
        "name": "cineflow_plan_beat_edl",
        "description": "Compile an energy-matched, scale-alternating 60fps beat-locked Edit Decision List (EDL) and FFmpeg filtergraph.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "bpm": {"type": "number", "default": 120.0},
                "duration_s": {"type": "number", "default": 30.0},
                "beat_stride": {"type": "integer", "default": 1},
                "finish_style": {
                    "type": "string",
                    "enum": ["clean_cut", "white_flash_montage", "overunder_960x1080"],
                    "default": "clean_cut",
                },
                "clips": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "Optional list of tagged clip dicts ({id, duration_s, energy, scale, quality}).",
                },
            },
        },
    },
    {
        "name": "cineflow_ducking_envelope",
        "description": "Compute a non-pumping speech-lookahead music ducking envelope (0.85s breath bridge) for FFmpeg volume expressions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "speech_segments": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "start_s": {"type": "number"},
                            "end_s": {"type": "number"},
                        },
                        "required": ["start_s", "end_s"],
                    },
                },
                "music_base_db": {"type": "number", "default": -6.0},
                "duck_depth_db": {"type": "number", "default": -10.5},
                "pause_bridge_s": {"type": "number", "default": 0.85},
            },
            "required": ["speech_segments"],
        },
    },
    {
        "name": "cineflow_font_pairing",
        "description": "Recommend an Arabic + Latin typography pairing from the 20-font Arabic Studio Vault with @font-face & FFmpeg paths.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "description": "Genre, mood, or creative brief (e.g. Bahrain heritage, viral hook, Vox paper)."},
            },
            "required": ["brief"],
        },
    },
    {
        "name": "cineflow_depth_reel_plan",
        "description": "Compile staging math for 3D Orbit Reel, Behind-the-Person, Shape-Shift Match Cut, 3x Trial Reels, S-to-F Ranking, Song2MV, or Huashu Launch Film.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "enum": [
                        "orbit_reel_3d",
                        "behind_the_person",
                        "shape_shift_match_cut",
                        "trial_reels_3x",
                        "ranking_list_tier",
                        "song2mv_code_mv",
                        "huashu_launch_film",
                    ],
                    "default": "orbit_reel_3d",
                },
                "duration_s": {"type": "number", "default": 30.0},
                "bpm": {"type": "number", "default": 120.0},
                "card_count": {"type": "integer", "default": 5},
            },
        },
    },
    {
        "name": "cineflow_google_flow_plan",
        "description": "Compile a borderless-sanitized video or 0-credit 2K image generation contract for https://flow.google.com/ & flow-connector MCP.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Visual motion or image prompt."},
                "mode": {
                    "type": "string",
                    "enum": [
                        "flow-text-to-image",
                        "flow-image-to-image",
                        "flow-text-to-video",
                        "flow-frame-to-video",
                        "flow-ingredients-to-video",
                        "flow-extend-video",
                    ],
                    "default": "flow-text-to-video",
                },
                "model": {
                    "type": "string",
                    "enum": [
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
                    "default": "omni-flash",
                },
                "aspect_ratio": {"type": "string", "default": "9:16"},
                "duration_s": {"type": "integer", "default": 5},
                "reference_images": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "cineflow_flowmusic_prompt",
        "description": "Compile an original soundtrack, BPM-locked montage track, or custom vocal song prompt for https://www.flowmusic.app/.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string"},
                "mode": {
                    "type": "string",
                    "enum": ["instrumental_bed", "vocal_song", "beat_montage_track", "remix_extend"],
                    "default": "beat_montage_track",
                },
                "bpm": {"type": "integer", "default": 120},
                "duration_s": {"type": "integer", "default": 60},
                "has_voiceover": {"type": "boolean", "default": True},
            },
            "required": ["brief"],
        },
    },
    {
        "name": "cineflow_aistudio_plan",
        "description": "Compile a Gemini 3.8 Flash TTS voiceover, Forensic Video QA (Decision 1 / Transcribe 1 / Robotics-ER 2), Nano Banana 3 RGBA, or Genie 4 workflow for https://aistudio.google.com/.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "enum": [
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
                    "default": "tts_single",
                },
                "text": {"type": "string"},
                "dialect": {"type": "string", "default": "Gulf / Bahraini"},
                "media_input_path": {"type": "string"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "cineflow_craft_council",
        "description": "Run CineFlow's Specialist Editing Craft Council (retention, shortform safe-zones, HyperFrames 5 seams, seamless loop, Arabic polish).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "specialist": {
                    "type": "string",
                    "enum": [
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
                    "default": "all",
                },
                "duration_s": {"type": "number", "default": 60.0},
                "bpm": {"type": "number", "default": 120.0},
            },
        },
    },
    {
        "name": "cineflow_hooks_and_captions",
        "description": "Generate 22 viral hook archetypes + anti-AI humanizer audit and validate mobile 9:16 caption safe-zones.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "proof_metric": {"type": "string", "default": "3.2x retention"},
                "language": {"type": "string", "default": "ar"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "cineflow_export_capcut_draft",
        "description": "Export a CineFlow package dict directly into a CapCut Desktop draft directory (draft_content.json + draft_meta_info.json) ready for capcut-drafts MCP.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "package": {"type": "object", "description": "CineFlow package JSON object with blocks/shots/captions."},
                "output_dir": {"type": "string", "description": "Target CapCut draft folder path."},
                "font_family": {"type": "string", "default": "Lyon Arabic Display"},
            },
            "required": ["package", "output_dir"],
        },
    },
    {
        "name": "cineflow_audit_collisions",
        "description": "Verify zero duplicate active SKILL.md names across global skills and plugins.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "config_root": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_shot_feasibility_gate",
        "description": "GATE 1B hard pre-flight check BEFORE spending Google Flow credits: flags dialogue >2.0 words/sec overload, >2 physical prop actions/shot, and unanchored hand-grip/flame-off physics requiring 0-credit Nano Banana 3 Start->End Frames.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "duration_s": {"type": "number", "default": 12.0},
                "dialogue_turns": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "speaker": {"type": "string"},
                            "text": {"type": "string"},
                            "start_s": {"type": "number"},
                            "end_s": {"type": "number"},
                        },
                        "required": ["text"],
                    },
                },
                "physical_actions": {"type": "array", "items": {"type": "string"}},
                "mode": {
                    "type": "string",
                    "enum": ["ingredients", "text", "frames", "extend"],
                    "default": "ingredients",
                },
                "max_wps": {"type": "number", "default": 2.0},
                "max_actions_per_shot": {"type": "integer", "default": 2},
            },
            "required": ["duration_s", "dialogue_turns"],
        },
    },
]


def _default_sample_clips() -> List[Dict[str, Any]]:
    return [
        {"id": "clip_hook_wide", "duration_s": 6.0, "energy": 0.92, "scale": "WIDE", "motion": "push_in", "quality": 9.4},
        {"id": "clip_detail_cu", "duration_s": 5.0, "energy": 0.64, "scale": "CU", "motion": "tracking", "quality": 8.9},
        {"id": "clip_action_med", "duration_s": 6.0, "energy": 0.85, "scale": "MEDIUM", "motion": "whip_pan", "quality": 9.1},
    ]


def dispatch_tool_call(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    """Execute one CineFlow Craft MCP tool deterministically and return a JSON-serializable dict."""
    handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
        "cineflow_route_ecosystem": lambda a: route_to_installed_plugin(
            str(a.get("intent", "")),
            needs_visual_gen=bool(a.get("needs_visual_gen", False)),
            needs_music=bool(a.get("needs_music", False)),
            needs_voiceover=bool(a.get("needs_voiceover", False)),
        ),
        "cineflow_google_flow_plan": lambda a: build_google_flow_generation_plan(
            str(a.get("prompt", "")),
            mode=str(a.get("mode", "flow-text-to-video")),
            model=str(a.get("model", "omni-flash")),
            aspect_ratio=str(a.get("aspect_ratio", "9:16")),
            duration_s=int(a.get("duration_s", 5)),
            reference_images=list(a.get("reference_images") or []),
        ),
        "cineflow_plan_beat_edl": lambda a: plan_energy_matched_beat_edl(
            a.get("clips") or _default_sample_clips(),
            bpm=float(a.get("bpm", 120.0)),
            duration_s=float(a.get("duration_s", 30.0)),
            beat_stride=int(a.get("beat_stride", 1)),
            finish_style=str(a.get("finish_style", "clean_cut")),
        ),
        "cineflow_ducking_envelope": lambda a: build_speech_ducking_envelope(
            list(a.get("speech_segments") or []),
            music_base_db=float(a.get("music_base_db", -6.0)),
            duck_depth_db=float(a.get("duck_depth_db", -10.5)),
            pause_bridge_s=float(a.get("pause_bridge_s", 0.85)),
        ),
        "cineflow_font_pairing": lambda a: select_arabic_font_pairing(str(a.get("brief", ""))),
        "cineflow_depth_reel_plan": lambda a: plan_depth_composited_reel_or_mv(
            str(a.get("mode", "orbit_reel_3d")),
            duration_s=float(a.get("duration_s", 30.0)),
            bpm=float(a.get("bpm", 120.0)),
            card_count=int(a.get("card_count", 5)),
        ),
        "cineflow_flowmusic_prompt": lambda a: build_flowmusic_prompt(
            str(a.get("brief", "")),
            mode=str(a.get("mode", "beat_montage_track")),
            bpm=int(a.get("bpm", 120)),
            duration_s=int(a.get("duration_s", 60)),
            has_voiceover=bool(a.get("has_voiceover", True)),
        ),
        "cineflow_aistudio_plan": lambda a: build_aistudio_workflow(
            str(a.get("mode", "tts_single")),
            str(a.get("text", "")),
            dialect=str(a.get("dialect", "Gulf / Bahraini")),
            media_input_path=a.get("media_input_path"),
        ),
        "cineflow_craft_council": lambda a: run_specialist_craft_council(
            {"duration_s": float(a.get("duration_s", 60.0)), "bpm": float(a.get("bpm", 120.0))},
            specialist=str(a.get("specialist", "all")),
        ),
        "cineflow_hooks_and_captions": lambda a: {
            "hooks": generate_viral_hooks_and_outliers_plan(
                str(a.get("topic", "")),
                proof_metric=str(a.get("proof_metric", "3.2x retention")),
                language=str(a.get("language", "ar")),
            ),
            "sample_caption_audit": audit_mobile_caption_styling(
                [{"start_s": 0.2, "end_s": 2.4, "text": str(a.get("topic", "عنوان"))[:28]}],
                aspect_ratio="9:16",
            ),
        },
        "cineflow_export_capcut_draft": _handle_capcut_export,
        "cineflow_audit_collisions": lambda a: audit_skill_ecosystem_collisions(a.get("config_root")),
        "cineflow_shot_feasibility_gate": lambda a: audit_generative_shot_feasibility(
            float(a.get("duration_s", 12.0)),
            list(a.get("dialogue_turns") or []),
            list(a.get("physical_actions") or []),
            mode=str(a.get("mode", "ingredients")),
            max_wps=float(a.get("max_wps", 2.0)),
            max_actions_per_shot=int(a.get("max_actions_per_shot", 2)),
        ),
    }
    if name not in handlers:
        raise KeyError(f"Unknown MCP tool: {name}")
    return handlers[name](args)


def _handle_capcut_export(args: Dict[str, Any]) -> Dict[str, Any]:
    pkg = args.get("package") or {}
    out_dir = str(args.get("output_dir") or "").strip()
    if not out_dir:
        raise ValueError("output_dir is required for cineflow_export_capcut_draft.")
    font_fam = str(args.get("font_family") or "Lyon Arabic Display")
    return export_capcut_project(pkg, out_dir, font_family=font_fam)


def handle_jsonrpc_message(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Process one MCP JSON-RPC 2.0 request/notification and return response dict (or None for notifications)."""
    method = msg.get("method", "")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if msg_id is None:
        return None

    if method == "initialize":
        client_proto = str(params.get("protocolVersion") or PROTOCOL_VERSION)
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": client_proto,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "cineflow-craft-mcp", "version": STUDIO_VERSION},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOL_DEFINITIONS}}

    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args = params.get("arguments") or {}
        try:
            payload = dispatch_tool_call(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            }
        except (KeyError, ValueError, TypeError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": f"ERROR: {exc}"}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    """Run the line-delimited JSON-RPC 2.0 MCP loop on stdin/stdout."""
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle_jsonrpc_message(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    serve_stdio()
