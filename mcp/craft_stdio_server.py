#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v22.0.0 — Zero-Dependency Stdio MCP Server (`cineflow-craft-mcp`).

Exposes CineFlow's 61 deterministic tools: Official Blender 5.1+/5.3+ & Blender Lab MCP Studio (`2.5D` Multi-Plane Parallax & Cutout Armatures, `3D` Exploded Glass Layer Stacks, Turnaround+Expression Sheets, `Grease Pencil v3`, `Geometry Nodes / Gaussian Splatting`, `AgX` vs `Standard`, & `B1..B6` Safety Audit); Acoustic Worldizing (`FFmpeg afir` RIR/ITD/ISO-9613-1) & Physical 48kHz Foley Synthesis, Semantic Vector Motifs (SVG/RoughJS/Qalam/Bezier Morph/Lottie v5), Auteur Screenwriter & Dramaturgy (Chion Counterpoint, Dramatic Gap, Kishotenketsu, Evolving Leitmotif, Lens Psychology), Transhuman Lateral-Imagination (Koestler Bisociation, De Bono PO, Top-3 Cliche Ban, 3-Tier Pitches, Genie 4 -> NB3 -> Omni 1.2 Portals), and Post-Render Festival Jury & ITPRA Goosebump Gate (`Gate J`); plus 100-Transition x 4-Axis Combinatorial Engine (59 FFmpeg xfade / maskedmerge / displace + gl-transitions GLSL / Canvas + Remotion v4 + OTIO Transition.1), 80% Clean-Cut Spice Governor, Asymmetric Clip Handles, Synchronized Split-Screen Choreography Validator, 7-Pillar Pacing & Visual Breathing Room Auditor, Constant-Power Spatial Stereo Panning & 3-Layer SFX, Spectral-Centroid VO Patch Seam Auditor, 85-Skill Pro-Editor Craft Matrix, Platform VBR 2-Pass / YouTube 4K Delivery Matrix, and "Eighteen Apps. One Craft." 18-App Agentic Micro-Crafting Router; plus Autonomous Art Director, Anti-Dark-Box Law, Strict Dialect Purity Lock, Voice-First Word-Anchored EDL & Split-Bus Mastering, Tactile Two-Layer Paper-World Collage, 48 Whole-Layer HarfBuzz-Shaped Arabic Canvas Moves, 6 Deterministic seek(t) Motion Grammars, CDP sRGB->BT.709 Pipe & Dual-Pass Post-Mix ASR Intelligibility QA, 27-Style 5-Category 4D Visual & Editing Taxonomy Director, Algorithmic Soviet/Murch Montage Theory, Zero-Drift Beat Math,
Spatial Eye-Trace (x,y) & Cross-Cut 400-800% Peak Speed-Ramps, 5-Archetype Multi-Layer Collage (V1-V7),
Visual Design Aesthetics & Strict Super-8 vs VHS Separation, Asset-Scarcity Adaptation, Standardized
AI JSON Montage Specification, Cut-Aware 12-Point Forensic Montage QA, Reference Style Reverse-Engineering & Editor-Apprentice
Taste Learning, 17-Style SVG/Arabic Logo Skeleton Engine (Zhang-Suen + RTL Dijkstra), 18 Cloud Art
Styles & Real-UI `route_20_saas_app_demo`, Anti-AI-Tells / SUCKS / Sticky Sentences / Invisible
Threads / Gold-Marker Cold-Open / Arabic HookScore & Packaging, RTL Motion Physics, 12 Corpus
Choreographies, 22 Executable Templates, 42 Peak-Aligned Tactile Foley & Post-Render MP4
`motion_audit` / `craft_gate`, Living Video Design Sheet & 5-Stage Production Lifecycle
Gate (`design_sheet.json` + 4 PNG Style Frames + `60-30-10` WCAG AAA `>=7:1` + Creative Trinity
`Google AI Studio / Flow / Flow Music Lyria 4 4-Way Stem Split` + 10-Point Forensic QC),
Forced Audio-Caption-Visual Tri-Lock Sync Engine
(`<= 50ms` Acoustic Word Aligner + Karaoke Active-Word Highlight + 0% Silence Bleed Audit),
Kinetic Video Typography Science (`No Center-Slab Law` + Arabic Type Semiotics + HyperFrames CSS), 15-Dialect Creator Energy & Anti-Cliché Scripting (`54`
banned clichés), Per-Clip Diegetic Audio Micro-Harvester (`Nat-Sound Pop` + offline Whisper),
Complete 21-Tool Free/Open-Source Antigravity Video Arsenal (`22` entries + `10` NLE Exporters:
OTIO, FCP7 XML, CapCut CLI, Antigravity Script), 400-Tool Programmatic Encyclopedia & 300-Template
Studio OS, Editing Craft, Omni-Input & Raw-Footage Montage Director, Beat-Sync EDL, Speech-Ducking,
68-Font Arabic & Latin Typography Vault (54 SIL OFL 1.1 + 14 Optional Local), Shaping-Aware RTL
Typography Linter, 4-Layer Cognitive Director + 50 Design Schools, Academic Project Video Planner,
Depth-Composited Reels, Story/Camera/Lighting Arc Engine, 8 Unified Director Theme Packs + 3-Tier
Transitions + VFX, 48kHz Spatial Sound & Procedural Groove Designer, Song2MV, Huashu Energy Curve,
Flow Music, Google AI Studio TTS, Multi-Plugin Router, and CapCut/Multi-NLE Exporters over the Model
Context Protocol (JSON-RPC 2.0 over stdio) using 100% Python standard library.
"""

from __future__ import annotations

import importlib.util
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
    audit_forensic_dialect_and_visual_verdict,
    audit_generative_shot_feasibility,
    audit_mobile_caption_styling,
    audit_video_cut_seams_and_tail_snaps,
    build_multi_angle_and_storyboard_plan,
    build_speech_ducking_envelope,
    compile_flow_director_blueprint,
    generate_viral_hooks_and_outliers_plan,
    lint_flow_credit_waste_7_causes,
    plan_depth_composited_reel_or_mv,
    plan_energy_matched_beat_edl,
    run_specialist_craft_council,
    select_arabic_font_pairing,
)
from studio_config import STUDIO_VERSION  # noqa: E402  # pylint: disable=wrong-import-position
from story_lighting_sound_director import (  # noqa: E402  # pylint: disable=wrong-import-position
    ARC_OPERATING_MODES,
    DIRECTOR_THEME_PACKS,
    VALID_BACKING_MODES,
    VFX_INTENSITY_SCALES,
    VIDEO_ARCHETYPES,
    compile_story_camera_lighting_arc,
    generate_theme_3d_cube_lut,
    plan_3tier_cinematic_transitions,
    plan_spatial_sound_design,
    resolve_backing_mode,
    resolve_theme_pack,
    synthesize_choreographed_sfx_track_wav,
)
from typography_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    lint_arabic_typography_code,
    route_4layer_cognitive_director,
)
import art_direction_compositor as art_comp  # noqa: E402  # pylint: disable=wrong-import-position
from footage_montage_director import (  # noqa: E402  # pylint: disable=wrong-import-position
    VALID_MONTAGE_PROFILES,
    _resolve_fonts_dir,
    _resolve_format_dims,
    compile_omni_footage_montage_plan,
    ingest_and_analyze_raw_materials,
    render_omni_footage_montage,
)
from arsenal_400_catalog import (  # noqa: E402  # pylint: disable=wrong-import-position
    build_15s_beat_timeline_blueprint,
    query_400_arsenal,
    scaffold_four_pillar_workspace,
)
from kinetic_typography_director import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_typography_anti_slab,
    plan_kinetic_video_typography,
)
from storytelling_and_dialect_energy import (  # noqa: E402  # pylint: disable=wrong-import-position
    build_interactive_creator_script_blueprint,
    lint_anti_cliche_and_creator_energy,
)
from diegetic_audio_harvester import (  # noqa: E402  # pylint: disable=wrong-import-position
    harvest_folder_diegetic_audio,
    probe_and_load_offline_whisper,
)
from open_source_video_tools_hub import (  # noqa: E402  # pylint: disable=wrong-import-position
    build_ytdlp_reference_analysis_plan,
    route_open_source_video_tools,
    validate_open_source_tools_registry,
)
from audio_caption_sync_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    align_script_words_to_audio,
    audit_audio_caption_sync,
    build_synced_kinetic_caption_cues,
    voice_patch_resync,
)
from video_design_sheet_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    advance_5stage_pipeline_tracker,
    audit_design_sheet_10_point_qc,
    build_5stage_pipeline_tracker,
    compile_living_video_design_sheet,
)
from arabic_helpers import (  # noqa: E402  # pylint: disable=wrong-import-position
    normalize_arabic_numerals,
    scan_arabic_mojibake,
    tokenize_rtl_kinetic_words,
)
from kinetic_typography_director import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_rtl_land_and_hold,
    build_rtl_motion_physics_spec,
)
from reference_style_and_editor_apprentice import (  # noqa: E402  # pylint: disable=wrong-import-position
    compile_reference_style_bible,
    learn_editor_taste_profile,
    save_atomic_stage_checkpoint,
)
from logo_skeleton_and_art_styles_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    plan_logo_animation_17styles,
    route_18_visual_art_styles,
)
from human_storytelling_hookscore_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_retention_curve,
    build_surgical_deadair_edl,
    discover_invisible_threads,
    evaluate_sucks_framework,
    lint_ai_tells_bilingual,
    mine_cold_open_candidates,
    score_and_plan_sticky_sentences,
    score_arabic_title_thumbnail_pair,
    score_hook_bilingual,
    validate_studio_department_handoff,
)
from motion_grammar_corpus_and_foley_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_rendered_motion_and_craft,
    compile_motion_grammar_contract,
    compile_peak_aligned_foley_cues,
    verify_pre_microscope_asr_roundtrip,
)


def _call_academic_plan(args: Dict[str, Any]) -> Dict[str, Any]:
    repo_root = Path(__file__).resolve().parent.parent
    engine_path = repo_root / "ecosystem" / "academic-project-videos" / "scripts" / "academic_video_engine.py"
    if not engine_path.is_file():
        engine_path = Path.home() / ".gemini" / "config" / "skills" / "academic-project-videos" / "scripts" / "academic_video_engine.py"
    if not engine_path.is_file():
        raise FileNotFoundError(f"academic_video_engine.py not found at {engine_path}")
    spec = importlib.util.spec_from_file_location("cineflow_mcp_academic_engine", str(engine_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load academic_video_engine from {engine_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cineflow_mcp_academic_engine"] = mod
    spec.loader.exec_module(mod)
    return mod.build_academic_plan(
        str(args.get("mode", "graduation_capstone")),
        fmt=str(args.get("format", "16:9")),
        lang=str(args.get("lang", "ar")),
        title=args.get("title"),
        duration_s=float(args["duration_s"]) if args.get("duration_s") is not None else None,
    )

PROTOCOL_VERSION = "2024-11-05"

TOOL_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "cineflow_route_ecosystem",
        "description": "Route a video/motion/academic brief across all 11 installed plugins, standalone ecosystem skills (academic-project-videos, psychological-metaphor-reels), Flow Music, Google AI Studio & CapCut MCP without collisions.",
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
        "description": "Recommend an Arabic + Latin typography pairing from the 68-font Arabic & Latin Studio Vault (54 SIL OFL 1.1 + 14 optional local with open fallback) with @font-face & FFmpeg paths.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "description": "Genre, mood, academic preset, or creative brief (e.g. Arabian heritage, viral hook, Vox paper, graduation capstone)."},
                "design_school": {"type": "string", "description": "Optional design school id/name from the 50-school registry."},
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
        "description": "Compile a borderless-sanitized Nano Banana 3 2K image or Omni 1.2 / Veo 3.1 video generation contract for https://flow.google.com/ & flow-connector MCP.",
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
                "dialect": {"type": "string", "default": "Gulf Arabic"},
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
        "description": "GATE 1B hard pre-flight check for quality and phonetic continuity BEFORE rolling Google Flow video: flags dialogue >2.0 words/sec overload, >2 physical prop actions/shot, and unanchored hand-grip/flame-off physics requiring Nano Banana 3 2K Start->End Frames.",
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
    {
        "name": "cineflow_forensic_verdict",
        "description": "Zero-Flattery post-generation phonetic & visual physics verdict gate: compares expected vs heard Arabic dialect words (catching Fusha -ti case endings, hallucinated articles, lost shadda) and frame physics (residual flame, scale drift, gibberish text).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "word_ledger": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "target_word": {"type": "string"},
                            "expected_phonetics": {"type": "string"},
                            "heard_phonetics": {"type": "string"},
                        },
                        "required": ["target_word", "expected_phonetics", "heard_phonetics"],
                    },
                },
                "visual_checks": {"type": "object"},
                "max_scale_drift_pct": {"type": "number", "default": 8.0},
                "media_path": {"type": "string", "description": "Optional rendered MP4/WAV for v23.0.0 RULE #2 Multimodal Forensic Loop"},
                "expected_arabic_script": {"type": "string", "default": ""},
                "speech_mode": {"type": "string", "default": "offscreen_narrator"},
                "use_gemini_api": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "cineflow_multi_angle_storyboard_plan",
        "description": "Compile a Google Flow Storyboard Studio + @Character Voice-Profile + 4-angle Camera (Wide/Medium/OTS/CU from @MasterVideo Ingredient) + Scenebuilder Cut-on-Action & Maqam audio plan.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_title": {"type": "string"},
                "characters": {"type": "array", "items": {"type": "object"}},
                "location_handle": {"type": "string", "default": "@MainLocation"},
                "prop_handles": {"type": "array", "items": {"type": "string"}},
                "total_duration_s": {"type": "integer", "default": 16},
                "maqam": {"type": "string", "default": "Nahawand"},
                "dialect": {"type": "string", "default": "Gulf Arabic"},
            },
            "required": ["project_title"],
        },
    },
    {
        "name": "cineflow_director_blueprint",
        "description": "Compile a Master Google Flow Directorial JSON Blueprint (v11.0.0 / google-flow-director v3.9.0): Flow Agent ON + Agent Memory + 4-Method Location Lock + Split Entrance Hops + Multi-Hop Continuous Omni Extend & Surgical Video-to-Video Repair (/edit/<clip-id> BEFORE Extend) for cohesive stories (vs Manual Composer for standalone clips), Voice-Locked Ingredients, 180-Degree Axis & 2-Hand Anatomy Lock.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_title": {"type": "string"},
                "characters": {"type": "array", "items": {"type": "object"}},
                "shots_spec": {"type": "array", "items": {"type": "object"}},
                "location_lock": {"type": "string"},
                "lighting_lock": {"type": "string"},
                "aspect_ratio": {"type": "string", "default": "9:16"},
                "camera_profile": {
                    "type": "string",
                    "enum": [
                        "drama_anamorphic_warm",
                        "crisp_action_macro",
                        "shallow_portrait_isolation",
                        "deep_spatial_establishing",
                    ],
                    "default": "drama_anamorphic_warm",
                },
                "dialect": {"type": "string", "default": "Gulf Arabic"},
                "is_cohesive_story": {"type": "boolean", "default": True},
                "archetype": {"type": "string", "enum": list(VIDEO_ARCHETYPES)},
                "director_mode": {"type": "string", "enum": list(ARC_OPERATING_MODES)},
                "shots_override": {"type": "array", "items": {"type": "object"}},
                "backing_mode": {"type": "string"},
                "vfx_intensity": {"type": "string", "enum": ["none", "subtle", "cinematic", "intense"]},
                "lut": {"type": "string", "description": "Optional theme_id or .cube LUT identifier."},
            },
            "required": ["project_title"],
        },
    },
    {
        "name": "cineflow_prompt_check",
        "description": "Audit and surgically rewrite a Google Flow / Omni 1.2 Flash prompt against 8 empirical credit-wasting traps (vague scale superlatives, literal tripod draw, unstopped/conflicting camera moves, doors popping open, multi-quote wall text & tail speech repeat, hero ref bleed, scam phone filter, and negative-emitter 'zero fire/flame' positive-token re-ignition).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "duration_s": {"type": "number", "default": 8.0},
                "spoken_words_count": {"type": "integer"},
                "has_reference_still": {"type": "boolean", "default": True},
                "hero_appears_in_shot": {"type": "boolean", "default": True},
                "hero_sheet_attached": {"type": "boolean", "default": False},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "cineflow_cut_seam_audit",
        "description": "Deterministic FFmpeg cut-seam, dark-first-frame, 2-6 frame AI tail-snap, duplicate-frame-0 MAE, warm/cool R-B grade match (<=0.012), and ghost-dissolve auditor across rendered video clips.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "clip_paths": {"type": "array", "items": {"type": "string"}},
                "fps": {"type": "number", "default": 24.0},
                "uses_cross_dissolve_on_faces": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "cineflow_typo_lint",
        "description": "Shaping-aware 12-rule Arabic/RTL typography linter catching non-zero letter-spacing, word-break: break-all, disabled ligatures, tight line-height, sub-floor font sizes, char-split animations, Latin-only stacks, and missing dir='rtl'.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source_text": {"type": "string", "description": "HTML/CSS/JSX/ASS snippet to inspect."},
                "filename": {"type": "string", "default": "snippet.html"},
                "context": {"type": "string", "enum": ["auto", "web", "video"], "default": "auto"},
            },
            "required": ["source_text"],
        },
    },
    {
        "name": "cineflow_cognitive_style_route",
        "description": "Route a creative brief through the 4-Layer Cognitive Video Director (Intent-to-Style Router, Prompt Token Engine, Quantified Editing Params, 70/20/10 Global Style Lock across 50 Design Schools, Hard Conflict Matrix & 5-Check Self-QA Rubric).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string"},
                "platform": {"type": "string", "default": "9:16"},
                "goal": {"type": "string", "default": "auto"},
                "base_style": {"type": "string"},
                "editing_pacing": {"type": "string"},
                "design_school": {"type": "string"},
                "allow_conflict_override": {"type": "boolean", "default": False},
            },
            "required": ["brief"],
        },
    },
    {
        "name": "cineflow_academic_video_plan",
        "description": "Generate a Mayer-validated 16:9 or 9:16 school, university capstone, research explainer, or STEM formula walkthrough storyboard plan with BiDi equation isolation and 13-skill delegation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "enum": ["school_presentation", "graduation_capstone", "research_explainer", "stem_formula_walkthrough"],
                    "default": "graduation_capstone",
                },
                "format": {"type": "string", "enum": ["16:9", "9:16"], "default": "16:9"},
                "lang": {"type": "string", "enum": ["ar", "en"], "default": "ar"},
                "title": {"type": "string"},
                "duration_s": {"type": "number"},
                "backing_mode": {"type": "string"},
                "vfx_intensity": {"type": "string", "enum": ["none", "subtle", "cinematic", "intense"]},
                "lut": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_story_lighting_arc",
        "description": "Compile a Story, Camera & Lighting Arc (Color & Tension Script) across all 8 universal video archetypes and 4 operating modes (dual_pre_and_post, pre_production_prompts_only, post_production_grading_only, manual_shot_override).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "archetype": {"type": "string", "enum": list(VIDEO_ARCHETYPES), "default": "short_film_narrative"},
                "duration_s": {"type": "number", "default": 36.0},
                "shot_count": {"type": "integer"},
                "mode": {
                    "type": "string",
                    "enum": list(ARC_OPERATING_MODES),
                    "default": "dual_pre_and_post",
                },
                "director_mode": {
                    "type": "string",
                    "enum": list(ARC_OPERATING_MODES),
                    "description": "Optional alias for mode.",
                },
                "shots_override": {"type": "array", "items": {"type": "object"}},
                "theme_id": {"type": "string", "default": "auto"},
                "lut": {"type": "string", "description": "Optional theme_id / LUT override."},
                "backing_mode": {"type": "string"},
                "vfx_intensity": {"type": "string", "enum": ["none", "subtle", "cinematic", "intense"], "default": "cinematic"},
                "respectful_reverence_lock": {"type": "boolean"},
                "dramatic_peaks_s": {"type": "array", "items": {"type": "number"}},
                "brief": {"type": "string", "default": ""},
            },
        },
    },
    {
        "name": "cineflow_theme_vfx_transition_plan",
        "description": "Resolve a Unified Director Theme Pack (LUT, halation, VFX particles, RGBA backing mode, hero accent) and plan varied 3-Tier Cinematic Transitions (Velocity/Lens, Organic FBM Luma/Ember/Bokeh Burn, Continuity J/L/Match Cuts).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "theme_id": {"type": "string", "default": "auto"},
                "lut": {"type": "string", "description": "Optional theme_id or LUT preset override."},
                "lut_out_path": {"type": "string", "description": "Optional output path to materialize 33x33x33 .cube LUT."},
                "lut_size": {"type": "integer", "default": 33},
                "lut_intensity": {"type": "number", "default": 0.95},
                "genre": {"type": "string", "default": ""},
                "archetype": {"type": "string", "default": ""},
                "director_mode": {"type": "string", "enum": list(ARC_OPERATING_MODES)},
                "shots_override": {"type": "array", "items": {"type": "object"}},
                "vfx_intensity": {"type": "string", "enum": ["none", "subtle", "cinematic", "intense"], "default": "cinematic"},
                "backing_mode": {"type": "string", "description": "Optional RGBA backing mode (boxless_feathered_scrim, frosted_glass_pill, active_word_pill, swiss_editorial_card, or aliases)."},
                "cut_count": {"type": "integer", "default": 8},
                "transition_tier": {"type": "string", "enum": ["auto", "tier1", "tier2", "tier3"], "default": "auto"},
                "transition_duration_scale": {"type": "number", "default": 1.0},
                "energies": {"type": "array", "items": {"type": "integer"}},
            },
        },
    },
    {
        "name": "cineflow_spatial_sound_design",
        "description": "Build a 48kHz 3-layer Spatial Sound Design plan with immutable vocal spine, transition-synced Pre-Cut Riser (-0.35s) / +1f Impact / Spatial Tail (+0.45s) + J/L-cut bridges, automatic sacred non-musical lock, and 1–3.5 kHz Vocal-Presence Pocket EQ.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string", "default": "spoken_word_or_general"},
                "archetype": {"type": "string", "default": ""},
                "duration_s": {"type": "number", "default": 36.0},
                "seam_times_s": {"type": "array", "items": {"type": "number"}},
                "transitions": {"type": "array", "items": {"type": "object"}},
                "dramatic_peaks_s": {"type": "array", "items": {"type": "number"}},
                "respectful_reverence_lock": {"type": "boolean"},
                "target_lufs": {"type": "number"},
                "true_peak_ceiling_dbtp": {"type": "number"},
                "pre_cut_riser_s": {"type": "number", "default": 0.35},
                "spatial_tail_s": {"type": "number", "default": 0.45},
                "jl_cut_bridge_s": {"type": "number"},
                "sfx_out_wav": {"type": "string", "description": "Optional output path to synthesize 48kHz stereo WAV."},
            },
        },
    },
    {
        "name": "cineflow_ingest_and_score_footage",
        "description": "Scan a folder or list of raw video clips, photos, audio, transcripts, and story notes; compute 6-signal physical quality/hook scores, reject black/dead takes, classify A-Roll vs B-Roll, and detect retakes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_dir": {"type": "string", "description": "Folder containing raw footage/photos/audio/story files."},
                "inputs": {"type": "array", "items": {"type": "string"}, "description": "Explicit list of media/story paths."},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "story_text": {"type": "string", "default": ""},
                "brief": {"type": "string", "default": ""},
                "transcript_path": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_omni_montage_plan",
        "description": "Compile a complete human-editor creative concept, 0-3s viral hook, 4-act A/B-roll J/L-cut + 1.08x punch-in EDL, 32-bit RGBA stickers, rhythm bed, and automated Flow/FlowMusic/AI Studio gap-fill bundle.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_dir": {"type": "string"},
                "inputs": {"type": "array", "items": {"type": "string"}},
                "profile": {"type": "string", "enum": list(VALID_MONTAGE_PROFILES), "default": "auto"},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "target_duration_s": {"type": "number"},
                "story_text": {"type": "string", "default": ""},
                "brief": {"type": "string", "default": ""},
                "transcript_path": {"type": "string"},
                "video_theme": {"type": "string", "default": "auto"},
                "smart_reframe_video_path": {"type": "string", "description": "Optional video path for v23.0.0 4-Tier Active-Speaker Vision + Kalman 9:16 Reframe"},
            },
        },
    },
    {
        "name": "cineflow_omni_montage_render",
        "description": "Render an end-to-end mastered MP4 + SRT + montage_plan.json + gap_fill_trinity_bundle.json (Flow/FlowMusic/AI Studio) from raw video clips, photos, audio, or written story.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string", "description": "Output directory for mastered MP4, SRT, plan, and gap bundle."},
                "input_dir": {"type": "string"},
                "inputs": {"type": "array", "items": {"type": "string"}},
                "profile": {"type": "string", "enum": list(VALID_MONTAGE_PROFILES), "default": "auto"},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "target_duration_s": {"type": "number"},
                "story_text": {"type": "string", "default": ""},
                "brief": {"type": "string", "default": ""},
                "transcript_path": {"type": "string"},
                "voiceover_path": {"type": "string"},
                "music_path": {"type": "string"},
                "auto_music": {"type": "boolean", "default": True},
                "video_theme": {"type": "string", "default": "auto"},
                "vfx_intensity": {"type": "string", "enum": ["none", "subtle", "cinematic", "intense"], "default": "subtle"},
                "export_nle": {"type": "boolean", "default": False},
                "extract_keyframes": {"type": "boolean", "default": False},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "cineflow_rgba_sticker_pack",
        "description": "Batch-render 32-bit transparent RGBA vector stickers, social callouts, metric counters, and dual-speaker tags with safe-zone glassmorphism regions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sticker_events": {"type": "array", "items": {"type": "object"}},
                "out_dir": {"type": "string"},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "avoid_hook_zone": {"type": "boolean", "default": True},
            },
            "required": ["sticker_events", "out_dir"],
        },
    },
    {
        "name": "cineflow_query_400_arsenal",
        "description": "Query the 400-tool programmatic encyclopedia (100 Text Boxes, 100 VFX/Filters, 100 Beat-Sync FX, 100 Rhythmic Transitions + Top-15 Reels/TVC Presets) and return a conflict-free 3-Layer VFX Stack + Transition Fusion bundle.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {"type": "string", "enum": ["all", "text_boxes", "vfx_filters", "beat_sync_fx", "transitions"], "default": "all"},
                "category": {"type": "string", "default": ""},
                "stage": {"type": "string", "default": ""},
                "keyword": {"type": "string", "default": ""},
                "stack_slot": {"type": "string", "default": ""},
                "top_15_only": {"type": "boolean", "default": False},
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "cineflow_build_15s_beat_blueprint_and_folders",
        "description": "Generate a frame-accurate 15s (or custom runtime) beat-synced timeline blueprint (80%+ clean Hard/J/L cuts, 3-stage beat arc, 3-layer VFX stack) and optionally scaffold the 4-pillar pre-edit project workspace folders.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string", "enum": ["reels_promo", "commercial_tvc", "explainer_vox", "vlog_travel", "street_interview", "gaming_edm_amv"], "default": "reels_promo"},
                "bpm": {"type": "integer"},
                "duration_s": {"type": "number", "default": 15.0},
                "aspect_ratio": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "scaffold_out_dir": {"type": "string"},
                "project_name": {"type": "string", "default": "video_edit_project"},
            },
        },
    },
    {
        "name": "cineflow_kinetic_typography_plan",
        "description": "Plan semiotic kinetic video typography enforcing the No Center-Slab Law (lower_pocket_halo at Y=72-79%, expressive Display Hook + fluent Body font pairing, HyperFrames CSS preset) or audit subtitle cues for center-frame occlusion.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "default": ""},
                "genre": {"type": "string", "default": "auto"},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "shot_count": {"type": "integer", "default": 12},
                "hook_text": {"type": "string", "default": ""},
                "audit_subtitle_events": {"type": "array", "items": {"type": "object"}},
                "backing_mode": {"type": "string", "default": "lower_pocket_halo"},
                "caption_font": {"type": "string", "default": "Tajawal"},
                "hook_font": {"type": "string", "default": "Marhey"},
            },
        },
    },
    {
        "name": "cineflow_anti_cliche_and_dialect_energy",
        "description": "Audit a spoken script for creator energy, interactive hooks, and 54 banned promo clichés across 15 Arab dialect creator registers (including BAHRAINI_URBAN_CREATOR) or synthesize a non-cliché sensory script blueprint.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "script_text": {"type": "string", "default": ""},
                "dialect": {"type": "string", "default": "AUTO"},
                "content_type": {"type": "string", "default": "event_reel"},
                "build_blueprint": {"type": "boolean", "default": False},
                "sensory_anchors": {"type": "array", "items": {"type": "string"}},
                "duration_s": {"type": "number", "default": 35.0},
            },
        },
    },
    {
        "name": "cineflow_harvest_diegetic_audio",
        "description": "Classify each raw video clip's audio into 4 buckets (clean_speech_or_call, clean_foley_nat_sound, pa_music_bleed, wind_or_handling_noise) to weave Nat-Sound Pop breath windows without blindly muting 100%, or probe offline Whisper/faster-whisper.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_dir": {"type": "string"},
                "inputs": {"type": "array", "items": {"type": "string"}},
                "max_workers": {"type": "integer", "default": 4},
                "sample_s": {"type": "number", "default": 5.0},
                "whisper_probe": {"type": "boolean", "default": False},
                "transcript_json": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_route_21_opensource_tools",
        "description": "Route across all 21/22 free & open-source Antigravity video editing tools (Orkas-VideoStudio, HyperFrames, Remotion, OpenFilm, ChatCut, capcut-cli, Premiere Pro MCP, DaVinci Resolve Free, FFmpeg, faster-whisper, OpenTimelineIO, yt-dlp) or build a yt-dlp reference study plan.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "goal": {"type": "string", "default": ""},
                "category": {"type": "string", "default": "all"},
                "local_only": {"type": "boolean", "default": False},
                "limit": {"type": "integer", "default": 8},
                "validate_registry": {"type": "boolean", "default": False},
                "ytdlp_reference_url": {"type": "string"},
                "out_dir": {"type": "string", "default": "out/ref_study"},
            },
        },
    },
    {
        "name": "cineflow_align_audio_captions",
        "description": "Force-align verbatim spoken script words against an audio WAV/MP3/MP4 waveform at 5ms precision (<=50ms island-onset MAE, 0% silence linger), audit existing cues, or surgically patch a VO line with spectral/RMS matching, 20ms qsin crossfade & 6-track OTIO/SRT/JSON ripple (`action='voice_patch_resync'`).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["align", "audit", "voice_patch_resync"],
                    "default": "align",
                },
                "audio_path": {"type": "string"},
                "original_vo_path": {"type": "string"},
                "patched_line_path": {"type": "string"},
                "patch_start_s": {"type": "number"},
                "patch_end_s": {"type": "number"},
                "output_vo_path": {"type": "string"},
                "crossfade_ms": {"type": "number", "default": 20.0},
                "min_stretch_ratio": {"type": "number", "default": 0.95},
                "max_stretch_ratio": {"type": "number", "default": 1.08},
                "entry_modality": {"type": "string", "default": "idea_or_script_first"},
                "srt_path": {"type": "string"},
                "package_json_path": {"type": "string"},
                "otio_path": {"type": "string"},
                "out_srt_path": {"type": "string"},
                "out_package_json_path": {"type": "string"},
                "out_otio_path": {"type": "string"},
                "allow_time_stretch": {"type": "boolean", "default": True},
                "script_text": {"type": "string", "default": ""},
                "whisper_json": {"type": "string"},
                "audit_cues": {"type": "array", "items": {"type": "object"}},
                "max_onset_mae_ms": {"type": "number", "default": 55.0},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "1:1"], "default": "9:16"},
                "min_words": {"type": "integer", "default": 2},
                "max_words": {"type": "integer", "default": 4},
            },
        },
    },
    {
        "name": "cineflow_compile_video_design_sheet",
        "description": "Execute Stage-3 Living Video Design Sheet v3.1 engine supporting Case A (100% strict obedience to an attached custom_sheet_spec with zero default-theme bleed) and Case B (bespoke AI Design Sheet creation pausing at AWAITING_USER_APPROVAL before Stage-4 editing when require_user_approval=true), plus WCAG AAA 60-30-10 palette, pixel safe zones, Lyria 4 4-Way Stem Split, 4 PNG Style Frames, and 10-Point QC Gate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "default": "Living_Video_Design_Sheet_v3"},
                "input_dir": {"type": "string"},
                "inputs": {"type": "array", "items": {"type": "string"}},
                "brief": {"type": "string", "default": ""},
                "script_text": {"type": "string", "default": ""},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "4:5", "1:1"], "default": "9:16"},
                "archetype": {"type": "string", "default": "auto"},
                "fps": {"type": "integer", "default": 30},
                "duration_s": {"type": "number", "default": 30.0},
                "broadcast_tv": {"type": "boolean", "default": False},
                "out_dir": {"type": "string"},
                "render_style_frames": {"type": "boolean", "default": True},
                "custom_sheet_spec": {"type": "object"},
                "require_user_approval": {"type": "boolean", "default": False},
                "approved_by_user": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "cineflow_track_5stage_pipeline",
        "description": "Manage the 5-Stage Production Lifecycle Tracker enforcing the mandatory Stage-3 Look-Dev Lock (MUST_COMPLETE_BEFORE_TIMELINE_EDIT) or run the Pre-Export 10-Point Forensic QC Gate on a Living Design Sheet.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "default": "CineFlow_Project"},
                "tracker": {"type": "object"},
                "advance_stage": {
                    "type": "string",
                    "enum": [
                        "1_Pre_Production",
                        "2_Production",
                        "3_Living_Design_Sheet_and_Look_Dev",
                        "4_Post_Production",
                        "5_Forensic_QC_and_Final_Delivery",
                    ],
                },
                "design_sheet_locked": {"type": "boolean"},
                "approved_by_user": {"type": "boolean"},
                "audit_design_sheet": {"type": "object"},
                "style_frames_dir": {"type": "string"},
                "measured_lufs": {"type": "number"},
                "measured_dbtp": {"type": "number"},
                "broadcast_mode": {"type": "boolean", "default": False},
                "autopilot_brief": {"type": "string", "description": "Optional creative brief or .fountain screenplay to run v23.0.0 Stage-3-Gated Showrunner Autopilot"},
                "workspace_out": {"type": "string", "default": "./projects"},
                "aspect_ratio": {"type": "string", "default": "auto"},
                "duration_s": {"type": "number", "default": 15.0},
                "profile": {"type": "string", "default": "auto"},
                "stage3_approved": {"type": "boolean", "default": False},
                "render_previz_animatic": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "cineflow_reverse_engineer_reference_style",
        "description": "Reverse-engineer any reference video into a clean-room style_bible.json (0.1s 4x2 motion strips, k-means 60-30-10 palette, 6-event vocabulary, IP Do-Not-Copy firewall, and Stage-3 reference_style_dna).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "video_path": {"type": "string"},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "4:5", "1:1"], "default": "9:16"},
                "brief": {"type": "string", "default": ""},
                "duration_s": {"type": "number", "default": 15.0},
                "synthetic_cuts_s": {"type": "array", "items": {"type": "number"}},
                "out_path": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_learn_editor_style",
        "description": "Learn persistent editor_taste_profile.json rules and <= 5 targeted 'why?' apprentice questions from draft vs final NLE timelines (FCP7 XML, FCPXML, .prproj, OTIO, CapCut JSON, or clip lists), or save Stage-3-gated atomic stage_state.json checkpoints.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "draft_source": {},
                "final_source": {},
                "existing_profile": {"type": "object"},
                "out_path": {"type": "string"},
                "checkpoint_project_dir": {"type": "string"},
                "checkpoint_stage": {"type": "string"},
                "checkpoint_payload": {"type": "object"},
                "design_sheet_locked": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "cineflow_logo_skeleton_and_17styles",
        "description": "Run Zhang-Suen centerline thinning + RTL rightmost-first Dijkstra stroke planning on an SVG/Arabic logo and compile L01-L17 reveal plans, ProRes 4444/VP9 alpha stingers, and 6 Nano Banana 3 2K brand mockup prompts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "svg_text_or_path": {"type": "string", "default": ""},
                "style_id": {"type": "string", "default": "L02_arabic_calligraphic_handwriting"},
                "alpha_stinger": {"type": "boolean", "default": False},
                "target_format": {"type": "string", "enum": ["16:9", "9:16", "1:1", "4:5"], "default": "16:9"},
                "fps": {"type": "integer", "default": 60},
                "include_nb3_mockups": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "cineflow_route_18_art_styles_and_ui_demo",
        "description": "Route a creative brief across 18 visual/editorial art styles via the Flagship Cloud Creative Trinity (Nano Banana 3 + Omni 1.2 / Veo 3.1) and activate route_20_saas_app_demo Real-UI Order of Truth (2x SHA-256 captures, PhonePro, 1:2 cursor, PressTarget, ACTION_ZOOM).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "default": ""},
                "art_style_id": {"type": "string", "default": "auto"},
                "target_format": {"type": "string", "enum": ["9:16", "16:9", "4:5", "1:1"], "default": "9:16"},
                "real_ui_captures": {"type": "array", "items": {"type": "object"}},
            },
        },
    },
    {
        "name": "cineflow_human_story_ai_tells_and_threads",
        "description": "Audit scripts with 7 bilingual Anti-AI-Tells detectors (rewrite-over-patch >= 45), SUCKS (0-100), 5 Sticky Sentence devices, cross-source Invisible Threads TF-IDF graph discovery, and 6-department studio handoff validation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "script_text": {"type": "string", "default": ""},
                "language": {"type": "string", "default": "auto"},
                "documents": {"type": "array"},
                "handoff_from": {"type": "string"},
                "handoff_to": {"type": "string"},
                "handoff_payload": {"type": "object"},
            },
        },
    },
    {
        "name": "cineflow_cold_open_hookscore_and_retention",
        "description": "Mine verbatim Gold-Marker cold-open candidates, score weakest-link Arabic/English HookScore, audit retention curves (25/50/75% re-hooks), and build middle-only surgical dead-air EDLs preserving natural breaths.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "hook_text": {"type": "string", "default": ""},
                "transcript_segments": {"type": "array", "items": {"type": "object"}},
                "word_timestamps": {"type": "array", "items": {"type": "object"}},
                "beat_events": {"type": "array", "items": {"type": "object"}},
                "duration_s": {"type": "number", "default": 45.0},
                "mode": {"type": "string", "default": "reel_2_5s"},
                "target_format": {"type": "string", "default": "9:16"},
            },
        },
    },
    {
        "name": "cineflow_arabic_packaging_and_rtl_motion",
        "description": "Score 20-point Arabic Title+Thumbnail packaging (168x94 phone test + BiDi edge guard), compile RTL motion physics (+X->-X, inset(-0.3em), Land-and-Hold), tokenize merged <bdi> Latin runs, normalize numerals, and scan Arabic mojibake.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title_text": {"type": "string", "default": ""},
                "thumbnail_text": {"type": "string", "default": ""},
                "sample_text": {"type": "string", "default": ""},
                "numeral_policy": {"type": "string", "enum": ["western", "arabic_indic"], "default": "western"},
                "css_or_cues": {},
                "word_count": {"type": "integer", "default": 4},
                "fps": {"type": "integer", "default": 30},
            },
        },
    },
    {
        "name": "cineflow_motion_audit_and_tactile_foley",
        "description": "Compile 12-corpus choreography & 22-template motion grammar contracts, auto-bind 42 tactile foley cues by transient peak_ms (anti-flam MIN_GAP_FRAMES=3), run pre-microscope ASR round-trip, and run post-render MP4 motion_audit + PCM clip + RULE #3 craft_gate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "choreography_id": {"type": "string", "default": "whole_word_arabic_kinetic"},
                "template_id": {"type": "string", "default": "cf_explainer_reel"},
                "target_format": {"type": "string", "default": "9:16"},
                "fps": {"type": "integer", "default": 30},
                "visual_events": {"type": "array", "items": {"type": "object"}},
                "density_profile": {"type": "string", "default": "balanced"},
                "sacred_mode": {"type": "boolean", "default": False},
                "video_path": {"type": "string"},
                "plan": {"type": "object"},
                "frame_luma_diffs": {"type": "array", "items": {"type": "number"}},
                "pcm_samples": {"type": "array", "items": {"type": "integer"}},
                "ad_copy": {"type": "object"},
                "expected_script": {"type": "string"},
                "heard_transcript": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_soviet_and_cut_taxonomy_plan",
        "description": "Compile Kuleshov & Eisenstein 5-level montage sequences, Murch weighted Rule-of-Six tie-breakers (51/23/10/7/5/4%), zero-drift BPM frame grids, 9-cut frame physics (+2-3f action overlap, 108-114% eye-line punch-in, J/L cuts, 2-4f audio crossfades), Cross-Cutting vs Parallel schedules, and Documentary Radio-First B-Roll plans.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "soviet_mode": {"type": "string", "enum": ["kuleshov", "metric", "rhythmic", "tonal", "intellectual", "overtonal"], "default": "metric"},
                "cut_type": {"type": "string", "enum": ["hard_flow", "cut_on_action", "jump_cut", "match_cut", "smash_cut", "axial_progression", "cutaway_insert", "j_cut", "l_cut"], "default": "cut_on_action"},
                "bpm": {"type": "number", "default": 120.0},
                "fps": {"type": "integer", "default": 30},
                "duration_s": {"type": "number", "default": 30.0},
                "shot_count": {"type": "integer", "default": 7},
                "subdivision": {"type": "string", "default": "eighth"},
                "murch_candidates": {"type": "array", "items": {"type": "object"}},
            },
        },
    },
    {
        "name": "cineflow_eyetrace_and_peak_speedramp",
        "description": "Audit spatial Eye-Trace (x,y) focal saccade continuity across rapid cuts (<1.5s) and compile cross-cut 400-800% peak-velocity Speed-Ramp FFmpeg filtergraphs hiding cuts at peak speed into beat drops.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shots": {"type": "array", "items": {"type": "object"}},
                "max_saccade_fast_cut": {"type": "number", "default": 0.42},
                "fps": {"type": "integer", "default": 30},
                "ramp_frames": {"type": "integer", "default": 8},
                "peak_speed": {"type": "number", "default": 6.0},
                "cruise_speed": {"type": "number", "default": 0.75},
            },
        },
    },
    {
        "name": "cineflow_collage_v1_v7_and_aesthetics",
        "description": "Plan V1-V7 multi-layer collages across 5 archetypes (Grid Split, 2.5D Editorial Cutout, 8-12fps Stop-Motion, V7 Mixed Media, Blend Modes) with Crop-to-Subject & Single Focal Contrast, and compile visual aesthetics including 1.8x-3.0x Arabic kinetic sentence hierarchy and strict Super-8/16mm vs VHS/Hi8 separation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "archetype": {"type": "string", "default": "grid_asymmetric_split"},
                "aesthetic": {"type": "string", "default": "kinetic_typography_hero"},
                "sentence_ar": {"type": "string", "default": ""},
                "aspect_ratio": {"type": "string", "default": "9:16"},
                "fps": {"type": "integer", "default": 30},
                "panels": {"type": "array", "items": {"type": "object"}},
                "requested_artifacts": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
    {
        "name": "cineflow_ai_montage_json_spec",
        "description": "Route projects across the 6-row Montage Decision Matrix & 3 Asset-Scarcity compensation rules (audio-only 40/35/25%, static-photo 2.5D, single-cam PiP) and compile/validate standardized AI JSON Montage Specifications.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "default": "Editorial Montage Project"},
                "project_type": {"type": "string", "default": "short_performance_ad"},
                "platform": {"type": "string", "default": "instagram_reels"},
                "aspect_ratio": {"type": "string", "default": "9:16"},
                "available_assets": {"type": "string", "default": "full_video_and_vo"},
                "duration_sec": {"type": "number", "default": 30.0},
                "bpm": {"type": "number", "default": 120.0},
                "fps": {"type": "integer", "default": 30},
                "validate_spec": {"type": "object"},
            },
        },
    },
    {
        "name": "cineflow_forensic_12point_montage_qa",
        "description": "Execute the cut-aware 12-Point Forensic Pre/Post-Render Montage QA gate (orphan/gap flashes vs declared EDL cuts, AI freeze trim, Eye-Trace, RTL Golden Box, Collage crop, Zero-Drift BPM, micro audio crossfade, dialogue dominance, 180/30 axis, V7 cohesion, In Media Res hook, and LUFS/dBTP/PCM lock).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "spec_or_plan": {"type": "object"},
                "video_path": {"type": "string"},
                "measured_lufs": {"type": "number"},
                "measured_dbtp": {"type": "number"},
                "frame_luma_diffs": {"type": "array", "items": {"type": "number"}},
                "fps": {"type": "integer", "default": 30},
            },
        },
    },
    {
        "name": "cineflow_assets_index_and_creative_vault",
        "description": "Route any project across all 4 entry modalities (audio_first, raw_footage_folder, idea_or_script_first, ai_generative_cinema) and 8 genres with the 9-invariant Formal Logic Eligibility Firewall (I1..I9), bidirectional 4-Pillar/Project_Assets resolver, safe >=320px NVENC probe, two-layer Arabic shaping guard, Uiverse/Open Motion vault, and clean-room Pro-Editor 4-archetype visual DNA.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "entry_modality": {"type": "string", "default": "raw_footage_folder"},
                "genre": {"type": "string", "default": "cultural_event_coverage"},
                "sheet_mode": {"type": "string", "default": "bespoke_ai_sheet_case_b"},
                "delivery_target": {"type": "string", "default": "9:16_master_mp4"},
                "project_dir": {"type": "string"},
                "layout": {"type": "string", "default": "auto"},
                "component_id": {"type": "string"},
                "archetype_id": {"type": "string"},
                "shape_text": {"type": "string"},
                "music_policy": {"type": "string", "default": "standard"},
                "has_user_fonts_in_04_typo": {"type": "boolean", "default": False},
                "has_explicit_pricing_entity": {"type": "boolean", "default": False},
                "paid_video_clips": {"type": "integer", "default": 4},
                "probe_encoder": {"type": "boolean", "default": False},
                "dry_run_probe": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "cineflow_route_27_visual_editing_styles",
        "description": "Route projects across the 27-Style 5-Category 4D Visual & Editing Taxonomy (7 Artistic/Vintage, 7 Modern/Digital, 5 Illustration/Dimensional, 4 Expressive/Gritty + 4 Video-Exclusive Editing Engines), locking graphic materiality, motion/FPS, Vault Arabic/Latin fonts (<=2 Arabic families, WCAG >=7:1), matched Foley/Lyria 4 audio, top-3 contrasting Stage-3 directions, and the formal zero-conflict firewall (Case A, I5, Super 8 != VHS, Rule #3 Cloud Trinity).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "default": ""},
                "style_id": {"type": "string", "default": "auto"},
                "secondary_style_id": {"type": "string"},
                "editing_style_id": {"type": "string", "default": "auto"},
                "genre": {"type": "string", "default": "cultural_event_coverage"},
                "sheet_mode": {"type": "string", "default": "bespoke_ai_sheet_case_b"},
                "recommend_top_3": {"type": "boolean", "default": False},
                "list_category": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_tactile_collage_and_48_text_moves",
        "description": "Compile and audit tactile 2-layer 3-octave Paper-World collage specs, all 48 whole-layer HarfBuzz-shaped Arabic canvas text moves (4x12; banning per-char DOM splitting & CSS zig-zag polygons), 6 deterministic pure-function seek(t) motion grammars (coordinate-driven Bento, 7Hz feTurbulence doodle boil, Rule #3-scoped 3D glass UI), explicit sRGB->BT.709 FFmpeg args, and Dual-Pass Post-Mix ASR Intelligibility QA.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "default": ""},
                "grammar_id": {"type": "string", "default": "auto"},
                "move_ids": {"type": "array", "items": {"type": "string"}},
                "list_family": {"type": "string"},
                "list_grammars": {"type": "boolean", "default": False},
                "genre": {"type": "string", "default": "cultural_event_coverage"},
                "sheet_mode": {"type": "string", "default": "bespoke_ai_sheet_case_b"},
                "aspect_ratio": {"type": "string", "default": "9:16"},
                "fps": {"type": "integer", "default": 30},
                "raw_transcript": {"type": "string"},
                "mixed_transcript": {"type": "string"},
                "min_asr_ratio": {"type": "number", "default": 0.60},
                "per_char_dom_split": {"type": "boolean", "default": False},
                "uses_css_zigzag_polygon": {"type": "boolean", "default": False},
                "uses_css_scale_on_bento": {"type": "boolean", "default": False},
                "glass_3d_used_for_cinema": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "cineflow_autonomous_art_director_and_dialect_lock",
        "description": "Execute the v22.0.0 Autonomous Art Director 4-step silent self-critique (Anti-Dark-Box law, 70-96px 2-3 word typography, 0:00-0:03.5 rhythmic beat-hook, Cloud Trinity x 13 Rust ArtCraft x DaVinci Resolve 6-track orchestration), Strict Dialect Purity Lock & 1:1 cultural micro-forensics, Voice-First Word-to-Clip Semantic Sync & Upper-HUD Signage Yield audit, Split-Bus Broadcast Mastering & lossless -c:v copy remux spec, 4-Stem Onset-Snapped Beat Sync, 2-Pass Beat-Action Anchor Refinement, <15s Sub-Range Preview spec, and Filtergraph Dry-Run Prover (setsar=1, bt709).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_dialect": {"type": "string", "default": "CLASSICAL_FUSHA"},
                "script_text": {"type": "string", "default": ""},
                "tts_text": {"type": "string", "default": ""},
                "visible_cultural_entities": {"type": "array", "items": {"type": "string"}},
                "forbidden_unseen_entities": {"type": "array", "items": {"type": "string"}},
                "dark_bordered_box_count": {"type": "integer", "default": 0},
                "chaotic_multiline_scenes": {"type": "integer", "default": 0},
                "min_subtitle_px": {"type": "integer", "default": 74},
                "max_words_per_cue": {"type": "integer", "default": 3},
                "hook_pure_rhythm_duration_s": {"type": "number", "default": 3.5},
                "active_move_families_count": {"type": "integer", "default": 4},
                "editing_intensity_level": {"type": "integer", "default": 4},
                "genre": {"type": "string", "default": "cultural_event_coverage"},
                "sheet_mode": {"type": "string", "default": "bespoke_ai_sheet_case_b"},
                "stage3_approved": {"type": "boolean", "default": True},
                "beat_grid_s": {"type": "array", "items": {"type": "number"}},
                "transient_onsets_s": {"type": "array", "items": {"type": "number"}},
                "anchors": {"type": "array", "items": {"type": "object"}},
                "edl_segments": {"type": "array", "items": {"type": "object"}},
                "word_timestamps": {"type": "array", "items": {"type": "object"}},
                "hardcoded_badge_count": {"type": "integer", "default": 0},
                "upper_hud_over_signage_count": {"type": "integer", "default": 0},
                "include_split_bus_spec": {"type": "boolean", "default": True},
                "filtergraph_expr": {"type": "string"},
                "fps": {"type": "integer", "default": 30},
            },
        },
    },
    {
        "name": "cineflow_100_transitions_and_85_craft_matrix",
        "description": "Execute the v22.0.0 100-Transition x 4-Axis Combinatorial Engine (59 FFmpeg xfade / maskedmerge / displace + gl-transitions GLSL/Canvas + Remotion v4 + OTIO Transition.1), 80% Clean-Cut Spice Governor, Asymmetric Short-Clip Handle Solver, Synchronized Multi-Panel Split-Screen Choreography Validator, 7-Pillar Pacing & Visual Breathing Room Auditor, Constant-Power Spatial Stereo Panning & 3-Layer SFX Synthesizer Spec, Spectral-Centroid VO Patch Seam Auditor, 85-Skill Pro-Editor Craft Matrix (7 domains x 3 specialization axes), Platform VBR 2-Pass & YouTube 4K VP9/AV1 Delivery Matrix, and 'Eighteen Apps. One Craft.' 18-App Rust ArtCraft Agentic Micro-Crafting Router.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "transition": {"type": "string", "description": "Transition ID (1..100), slug, or English/Arabic name."},
                "direction": {"type": "string", "default": "rtl"},
                "easing": {"type": "string", "default": "expo_in_out"},
                "optical_layer": {"type": "string", "default": "none"},
                "duration_frames": {"type": "integer"},
                "backend": {"type": "string", "default": "auto"},
                "fps": {"type": "integer", "default": 30},
                "edl_segments": {"type": "array", "items": {"type": "object"}},
                "genre": {"type": "string", "default": "editorial_story"},
                "sheet_mode": {"type": "string", "default": "bespoke_ai_sheet_case_b"},
                "split_trajectories": {"type": "object"},
                "visual_x_norm": {"type": "number"},
                "is_voiceover": {"type": "boolean", "default": False},
                "use_riser": {"type": "boolean", "default": False},
                "craft_domain": {"type": "string", "default": "all"},
                "craft_keyword": {"type": "string", "default": ""},
                "delivery_platform": {"type": "string"},
                "stage_or_skill": {"type": "string"},
                "installed_apps": {"type": "array", "items": {"type": "string"}},
                "handle_spec": {"type": "object"},
                "seam_audit": {"type": "object"},
            },
        },
    },
    {
        "name": "cineflow_acoustic_worldize_and_foley",
        "description": "Execute v22.0.0 Walter Murch Acoustic Worldizing (48kHz stereo synthetic RIR, 6-tap early reflections, ISO 9613-1 air absorption, binaural ITD/ILD, occlusion LPF & FFmpeg afir filtergraph) plus Modal/Granular/Karplus-Strong physical 48kHz foley synthesis for all 42 tactile foley archetypes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "space_id": {"type": "string", "default": "stone_courtyard"},
                "distance_m": {"type": "number", "default": 1.8},
                "azimuth_deg": {"type": "number", "default": 0.0},
                "occlusion_material": {"type": "string", "default": "none"},
                "foley_id": {"type": "string"},
                "velocity": {"type": "number", "default": 0.85},
                "out_wav_path": {"type": "string"},
            },
        },
    },
    {
        "name": "cineflow_semantic_vector_motif",
        "description": "Execute v22.0.0 Semantic Vector Motif resolution from Arabic/English script concepts, parameterized SVG / RoughJS sketchy / Arabic Qalam calligraphic spline generation with RTL stroke-dashoffset draw-on, and 1:1 cubic Bezier morphing with Bodymovin/Lottie v5 JSON export.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "script_text": {"type": "string"},
                "concept_id": {"type": "string", "default": "transformation"},
                "to_concept": {"type": "string"},
                "style": {"type": "string", "default": "qalam_calligraphic"},
                "stroke_hex": {"type": "string", "default": "#F4C95D"},
                "rtl": {"type": "boolean", "default": True},
                "duration_frames": {"type": "integer", "default": 36},
                "fps": {"type": "integer", "default": 30},
            },
        },
    },
    {
        "name": "cineflow_auteur_dramaturgy_plan",
        "description": "Execute v22.0.0 Auteur Screenwriter & Dramaturgy planning: Michel Chion audiovisual counterpoint (counterpoint_exempt), Epistemic Dramatic Gap Payoff Debt audit, Kishotenketsu (Ki-Sho-Ten-Ketsu) 4-act non-conflict compiler, evolving Visual/Sonic Leitmotif lifecycle tracker, and Mise-en-Scene Lens Psychology bridged to borderless Google Flow prose.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "default": "Human craft and memory"},
                "duration_s": {"type": "number", "default": 60.0},
                "twist_perspective": {"type": "string", "default": ""},
                "emotional_state": {"type": "string", "default": "epic_awe_insignificance"},
                "power_relation": {"type": "string", "default": "eye_level_equal"},
                "scenes": {"type": "array", "items": {"type": "object"}},
                "leitmotif_events": {"type": "array", "items": {"type": "object"}},
            },
        },
    },
    {
        "name": "cineflow_transhuman_lateral_pitch",
        "description": "Execute v22.0.0 Transhuman Lateral-Imagination Engine: Koestler Bisociation & Fauconnier-Turner Conceptual Blending, De Bono PO Provocation, Top-3 Literal Cliche semantic-distance ban, 3-Tier Divergence Pitches, 3-stage Genie 4 -> NB3 2K -> Omni 1.2 portal choreography, and Streams 1-3 Consciousness Nourishment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "default": "Architectural memory across generations"},
                "matrix_b_domain": {"type": "string", "default": "horology"},
                "po_operator": {"type": "string", "default": "reversal"},
                "banned_top3_cliches": {"type": "array", "items": {"type": "string"}},
                "candidate_pitch": {"type": "string", "default": ""},
                "portal_template_id": {"type": "string", "default": "macro_to_cosmic_scale_morph"},
                "duration_s": {"type": "number", "default": 10.0},
                "reference_notes": {"type": "string", "default": ""},
            },
        },
    },
    {
        "name": "cineflow_festival_jury_goosebump_gate",
        "description": "Execute v22.0.0 Stream 4 Post-Render Festival Jury & ITPRA Goosebump Gate (Gate J) after 12/12 technical QA, auditing 6 affective/aesthetic axes (mean >= 7.5/10, min_axis >= 6.0/10) and emitting targeted repair directives on predictable or flat renders.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "axis_scores": {"type": "object"},
                "technical_12point_passed": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "cineflow_blender_25d_and_3d_studio",
        "description": "Execute v22.0.0 Blender 5.1+/5.3+ & Official Blender Lab MCP Studio compiler across 12 modes (zero tool-schema bloat): 2.5D Multi-Plane & Cutout Armature rigs, 3D Exploded Glass Layer Stacks, NB3 2K Turnaround+Expression Sheets, Batch Product Renderer, VFX Shadow Catcher + 16-bit DWAA Multi-Layer EXR (5.0+ compositing_node_group & file_output_items), 48kHz WAV Audio-Reactive VSE strips & Slotted Actions, 85mm 3-Point Turntable Studio, VRAM Hygiene, Declarative MCP JSON compiler, 6 wire-by-wire Node Blueprints, 6-Pillar Routing, and B1..B7 Safety Auditing.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "enum": [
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
                        "planar_corner_pin_track",
                        "zdepth_occlusion",
                        "matchmove_exr_bridge",
                        "comfyui_neural_pass",
                        "shot_color_match",
                        "eyeline_continuity",
                    ],
                    "default": "25d_rig",
                },
                "brief": {"type": "string", "default": ""},
                "bpy_code": {"type": "string", "default": ""},
                "blueprint_id": {"type": "string", "default": "all"},
                "focal_mm": {"type": "number", "default": 85.0},
                "solve_error_px": {"type": "number"},
                "scene_spec": {"type": "object"},
                "aspect_ratio": {"type": "string", "enum": ["9:16", "16:9", "1:1", "4:5", "2.39:1", "1.85:1", "21:9", "1.43:1"], "default": "9:16"},
                "duration_s": {"type": "number", "default": 5.0},
                "fps": {"type": "integer", "default": 30},
                "character_handles": {"type": "array", "items": {"type": "string"}},
                "video_path": {"type": "string"},
                "audio_path": {"type": "string"},
                "corners": {"type": "object"},
                "hud_label_text": {"type": "string", "default": ""},
                "neural_pass_type": {"type": "string", "enum": ["depth", "matte", "lipsync", "camera_ctrl"], "default": "depth"},
                "camera_pose": {"type": "string", "default": "dolly_in"},
                "source_stats": {"type": "object"},
                "reference_stats": {"type": "object"},
                "shots": {"type": "array", "items": {"type": "object"}},
            },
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
        "cineflow_font_pairing": lambda a: select_arabic_font_pairing(
            str(a.get("brief", "")),
            design_school=a.get("design_school"),
        ),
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
            dialect=str(a.get("dialect", "Gulf Arabic")),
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
        "cineflow_forensic_verdict": _handle_forensic_verdict_v23,
        "cineflow_multi_angle_storyboard_plan": lambda a: build_multi_angle_and_storyboard_plan(
            str(a.get("project_title", "CineFlow Multi-Angle Scene")),
            list(a.get("characters") or []),
            location_handle=str(a.get("location_handle", "@MainLocation")),
            prop_handles=list(a.get("prop_handles") or ["@HeroProp"]),
            total_duration_s=int(a.get("total_duration_s", 16)),
            maqam=str(a.get("maqam", "Nahawand")),
            dialect=str(a.get("dialect", "Gulf Arabic")),
        ),
        "cineflow_director_blueprint": lambda a: _handle_director_blueprint(a),
        "cineflow_prompt_check": lambda a: lint_flow_credit_waste_7_causes(
            str(a.get("prompt", "")),
            duration_s=float(a.get("duration_s", 8.0)),
            spoken_words_count=a.get("spoken_words_count"),
            has_reference_still=bool(a.get("has_reference_still", True)),
            hero_appears_in_shot=bool(a.get("hero_appears_in_shot", True)),
            hero_sheet_attached=bool(a.get("hero_sheet_attached", False)),
        ),
        "cineflow_cut_seam_audit": lambda a: audit_video_cut_seams_and_tail_snaps(
            list(a.get("clip_paths") or []),
            fps=float(a.get("fps", 24.0)),
            uses_cross_dissolve_on_faces=bool(a.get("uses_cross_dissolve_on_faces", False)),
        ),
        "cineflow_typo_lint": lambda a: lint_arabic_typography_code(
            str(a.get("source_text", "")),
            filename=str(a.get("filename", "snippet.html")),
            context=str(a.get("context", "auto")),
        ),
        "cineflow_cognitive_style_route": lambda a: route_4layer_cognitive_director(
            str(a.get("brief", "")),
            platform=str(a.get("platform", "9:16")),
            goal=str(a.get("goal", "auto")),
            base_style=a.get("base_style"),
            editing_pacing=a.get("editing_pacing"),
            design_school=a.get("design_school"),
            allow_conflict_override=bool(a.get("allow_conflict_override", False)),
        ),
        "cineflow_academic_video_plan": _handle_academic_plan,
        "cineflow_story_lighting_arc": lambda a: compile_story_camera_lighting_arc(
            archetype=str(a.get("archetype", "short_film_narrative")),
            duration_s=float(a.get("duration_s", 36.0)),
            shot_count=int(a["shot_count"]) if a.get("shot_count") is not None else None,
            mode=str(a.get("director_mode") or a.get("mode", "dual_pre_and_post")),
            theme_id=str(a.get("lut") or a.get("theme_id", "auto")),
            dramatic_peaks_s=a.get("dramatic_peaks_s"),
            brief=str(a.get("brief", "")),
            shots_override=a.get("shots_override"),
            backing_mode=a.get("backing_mode"),
            respectful_reverence_lock=a.get("respectful_reverence_lock"),
        ),
        "cineflow_theme_vfx_transition_plan": _handle_theme_vfx_transition_plan,
        "cineflow_spatial_sound_design": _handle_spatial_sound_design,
        "cineflow_ingest_and_score_footage": lambda a: ingest_and_analyze_raw_materials(
            inputs=a.get("inputs"),
            input_dir=a.get("input_dir"),
            story_text=str(a.get("story_text", "")),
            brief=str(a.get("brief", "")),
            transcript_path=a.get("transcript_path"),
            target_format=str(a.get("target_format", "9:16")),
        ),
        "cineflow_omni_montage_plan": _handle_omni_montage_plan_v23,
        "cineflow_omni_montage_render": lambda a: render_omni_footage_montage(
            out_dir=str(a["out_dir"]),
            inputs=a.get("inputs"),
            input_dir=a.get("input_dir"),
            profile=str(a.get("profile", "auto")),
            target_format=str(a.get("target_format", "9:16")),
            target_duration_s=float(a["target_duration_s"]) if a.get("target_duration_s") is not None else None,
            story_text=str(a.get("story_text", "")),
            brief=str(a.get("brief", "")),
            transcript_path=a.get("transcript_path"),
            voiceover_path=a.get("voiceover_path"),
            music_path=a.get("music_path"),
            auto_music=bool(a.get("auto_music", True)),
            video_theme=str(a.get("video_theme", "auto")),
            vfx_intensity=str(a.get("vfx_intensity", "subtle")),
            export_nle=bool(a.get("export_nle", False)),
            extract_keyframes=bool(a.get("extract_keyframes", False)),
        ),
        "cineflow_rgba_sticker_pack": lambda a: art_comp.render_rgba_stickers_batch(
            list(a.get("sticker_events") or []),
            str(a["out_dir"]),
            width=_resolve_format_dims(str(a.get("target_format", "9:16")))[0],
            height=_resolve_format_dims(str(a.get("target_format", "9:16")))[1],
            fonts_dir=_resolve_fonts_dir(),
            avoid_hook_zone=bool(a.get("avoid_hook_zone", True)),
        ),
        "cineflow_query_400_arsenal": lambda a: query_400_arsenal(
            domain=str(a.get("domain", "all")),
            category=str(a.get("category", "")),
            stage=str(a.get("stage", "")),
            keyword=str(a.get("keyword", "")),
            stack_slot=str(a.get("stack_slot", "")),
            top_15_only=bool(a.get("top_15_only", False)),
            limit=int(a.get("limit", 20)),
        ),
        "cineflow_build_15s_beat_blueprint_and_folders": _handle_15s_blueprint_and_folders,
        "cineflow_kinetic_typography_plan": _handle_kinetic_typography_plan,
        "cineflow_anti_cliche_and_dialect_energy": _handle_anti_cliche_and_dialect_energy,
        "cineflow_harvest_diegetic_audio": _handle_harvest_diegetic_audio,
        "cineflow_route_21_opensource_tools": _handle_route_21_opensource_tools,
        "cineflow_align_audio_captions": _handle_align_audio_captions,
        "cineflow_compile_video_design_sheet": _handle_compile_video_design_sheet,
        "cineflow_track_5stage_pipeline": _handle_track_5stage_pipeline,
        "cineflow_reverse_engineer_reference_style": _handle_reverse_engineer_reference_style,
        "cineflow_learn_editor_style": _handle_learn_editor_style,
        "cineflow_logo_skeleton_and_17styles": _handle_logo_skeleton_and_17styles,
        "cineflow_route_18_art_styles_and_ui_demo": _handle_route_18_art_styles_and_ui_demo,
        "cineflow_human_story_ai_tells_and_threads": _handle_human_story_ai_tells_and_threads,
        "cineflow_cold_open_hookscore_and_retention": _handle_cold_open_hookscore_and_retention,
        "cineflow_arabic_packaging_and_rtl_motion": _handle_arabic_packaging_and_rtl_motion,
        "cineflow_motion_audit_and_tactile_foley": _handle_motion_audit_and_tactile_foley,
        "cineflow_soviet_and_cut_taxonomy_plan": _handle_soviet_and_cut_taxonomy_plan,
        "cineflow_eyetrace_and_peak_speedramp": _handle_eyetrace_and_peak_speedramp,
        "cineflow_collage_v1_v7_and_aesthetics": _handle_collage_v1_v7_and_aesthetics,
        "cineflow_ai_montage_json_spec": _handle_ai_montage_json_spec,
        "cineflow_forensic_12point_montage_qa": _handle_forensic_12point_montage_qa,
        "cineflow_assets_index_and_creative_vault": _handle_assets_index_and_creative_vault,
        "cineflow_route_27_visual_editing_styles": _handle_route_27_visual_editing_styles,
        "cineflow_tactile_collage_and_48_text_moves": _handle_tactile_collage_and_48_text_moves,
        "cineflow_autonomous_art_director_and_dialect_lock": _handle_autonomous_art_director_and_dialect_lock,
        "cineflow_100_transitions_and_85_craft_matrix": _handle_100_transitions_and_85_craft_matrix,
        "cineflow_acoustic_worldize_and_foley": _handle_acoustic_worldize_and_foley,
        "cineflow_semantic_vector_motif": _handle_semantic_vector_motif,
        "cineflow_auteur_dramaturgy_plan": _handle_auteur_dramaturgy_plan,
        "cineflow_transhuman_lateral_pitch": _handle_transhuman_lateral_pitch,
        "cineflow_festival_jury_goosebump_gate": _handle_festival_jury_goosebump_gate,
        "cineflow_blender_25d_and_3d_studio": _handle_blender_25d_and_3d_studio,
    }
    if name not in handlers:
        raise KeyError(f"Unknown MCP tool: {name}")
    return handlers[name](args)


def _handle_director_blueprint(a: Dict[str, Any]) -> Dict[str, Any]:
    res = compile_flow_director_blueprint(
        str(a.get("project_title", "CineFlow Director Scene")),
        list(a.get("characters") or []),
        a.get("shots_spec") or a.get("shots_override"),
        location_lock=str(
            a.get(
                "location_lock",
                "Sunlit artisan horology workshop: precision brass mechanism & calibration bench anchored on screen-left, warm oak drafting counter anchored on screen-right",
            )
        ),
        lighting_lock=str(
            a.get(
                "lighting_lock",
                "Motivated warm directional key light from screen-left skylight + soft overhead workshop fill light with cool subtle rim separation",
            )
        ),
        aspect_ratio=str(a.get("aspect_ratio", "9:16")),
        camera_profile=str(a.get("camera_profile", "drama_anamorphic_warm")),
        dialect=str(a.get("dialect", "Gulf Arabic")),
        is_cohesive_story=bool(a.get("is_cohesive_story", True)),
    )
    if any(k in a for k in ("archetype", "director_mode", "backing_mode", "vfx_intensity", "lut")):
        arch = str(a.get("archetype") or "short_film_narrative")
        res["art_direction_passthrough"] = {
            "archetype": arch,
            "director_mode": str(a.get("director_mode") or "dual_pre_and_post"),
            "backing_mode": resolve_backing_mode(a.get("backing_mode"), archetype=arch),
            "vfx_intensity": str(a.get("vfx_intensity") or "cinematic"),
            "lut": str(a.get("lut") or "auto"),
        }
    return res


def _handle_academic_plan(a: Dict[str, Any]) -> Dict[str, Any]:
    res = _call_academic_plan(a)
    if any(k in a for k in ("backing_mode", "vfx_intensity", "lut")):
        res["art_direction_options"] = {
            "backing_mode": resolve_backing_mode(a.get("backing_mode"), archetype="academic_explainer", default="swiss_editorial_card"),
            "vfx_intensity": str(a.get("vfx_intensity") or "subtle"),
            "lut": str(a.get("lut") or "academic_swiss_clarity"),
        }
    return res


def _handle_theme_vfx_transition_plan(a: Dict[str, Any]) -> Dict[str, Any]:
    req_theme = str(a.get("lut") or a.get("theme_id", "auto"))
    genre = str(a.get("genre", ""))
    archetype = str(a.get("archetype", ""))
    backing_req = a.get("backing_mode")
    pack = resolve_theme_pack(req_theme, genre=genre, archetype=archetype, backing_mode=backing_req)

    vfx_int = str(a.get("vfx_intensity", "cinematic")).strip().lower()
    if vfx_int not in VFX_INTENSITY_SCALES:
        vfx_int = "cinematic"
    vfx_scale = VFX_INTENSITY_SCALES[vfx_int]
    eff_vfx_op = round(min(0.75, float(pack.get("vfx_opacity_default", 0.40)) * vfx_scale), 3)

    transitions = plan_3tier_cinematic_transitions(
        int(a.get("cut_count", 8)),
        theme_id=pack["theme_id"],
        transition_tier=str(a.get("transition_tier", "auto")),
        energies=a.get("energies"),
        transition_duration_scale=float(a.get("transition_duration_scale", 1.0)),
    )

    out: Dict[str, Any] = {
        "engine_version": STUDIO_VERSION,
        "theme_pack": pack,
        "backing_mode": pack["backing_mode"],
        "valid_backing_modes": list(VALID_BACKING_MODES),
        "vfx_intensity": vfx_int,
        "vfx_scale": vfx_scale,
        "effective_vfx_opacity": eff_vfx_op,
        "available_themes": sorted(DIRECTOR_THEME_PACKS.keys()),
        "transitions": transitions,
        "lut_recipe": {
            "theme_id": pack["theme_id"],
            "lut_size": int(a.get("lut_size", 33)),
            "lut_intensity": float(a.get("lut_intensity", 0.95)),
            "contrast": pack["lut_contrast"],
            "halation_opacity": pack["halation_opacity"],
        },
    }
    if a.get("lut_out_path"):
        out["lut_file"] = generate_theme_3d_cube_lut(
            pack["theme_id"],
            str(a["lut_out_path"]),
            size=int(a.get("lut_size", 33)),
            intensity=float(a.get("lut_intensity", 0.95)),
        )
    if a.get("director_mode") or a.get("shots_override"):
        out["director_arc"] = compile_story_camera_lighting_arc(
            archetype=archetype or "short_film_narrative",
            mode=str(a.get("director_mode") or "dual_pre_and_post"),
            theme_id=pack["theme_id"],
            shots_override=a.get("shots_override"),
            backing_mode=pack["backing_mode"],
        )
    return out


def _handle_spatial_sound_design(a: Dict[str, Any]) -> Dict[str, Any]:
    dur_s = float(a.get("duration_s", 36.0))
    plan = plan_spatial_sound_design(
        genre=str(a.get("genre", "spoken_word_or_general")),
        archetype=str(a.get("archetype", "")),
        duration_s=dur_s,
        seam_times_s=a.get("seam_times_s"),
        transitions=a.get("transitions"),
        dramatic_peaks_s=a.get("dramatic_peaks_s"),
        respectful_reverence_lock=a.get("respectful_reverence_lock"),
        target_lufs=float(a["target_lufs"]) if a.get("target_lufs") is not None else None,
        true_peak_ceiling_dbtp=float(a["true_peak_ceiling_dbtp"]) if a.get("true_peak_ceiling_dbtp") is not None else None,
        pre_cut_riser_s=float(a.get("pre_cut_riser_s", 0.35)),
        spatial_tail_s=float(a.get("spatial_tail_s", 0.45)),
        jl_cut_bridge_s=float(a["jl_cut_bridge_s"]) if a.get("jl_cut_bridge_s") is not None else None,
    )
    if a.get("sfx_out_wav"):
        plan["sfx_wav_info"] = synthesize_choreographed_sfx_track_wav(
            str(a["sfx_out_wav"]),
            duration_s=dur_s,
            sound_plan=plan,
            sample_rate=48000,
        )
    return plan


def _handle_capcut_export(args: Dict[str, Any]) -> Dict[str, Any]:
    pkg = args.get("package") or {}
    out_dir = str(args.get("output_dir") or "").strip()
    if not out_dir:
        raise ValueError("output_dir is required for cineflow_export_capcut_draft.")
    font_fam = str(args.get("font_family") or "Lyon Arabic Display")
    return export_capcut_project(pkg, out_dir, font_family=font_fam)


def _handle_15s_blueprint_and_folders(a: Dict[str, Any]) -> Dict[str, Any]:
    genre = str(a.get("genre", "reels_promo"))
    bpm_val = int(a["bpm"]) if a.get("bpm") is not None else None
    bp = build_15s_beat_timeline_blueprint(
        genre=genre,
        bpm=bpm_val,
        duration_s=float(a.get("duration_s", 15.0)),
        aspect_ratio=str(a.get("aspect_ratio", "9:16")),
    )
    if a.get("scaffold_out_dir"):
        bp["workspace_scaffold"] = scaffold_four_pillar_workspace(
            str(a["scaffold_out_dir"]),
            project_name=str(a.get("project_name", "video_edit_project")),
            genre=genre,
            bpm=int(bp["bpm"]),
        )
    return bp


def _handle_kinetic_typography_plan(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("audit_subtitle_events") is not None:
        return audit_typography_anti_slab(
            list(a.get("audit_subtitle_events") or []),
            backing_mode=str(a.get("backing_mode", "lower_pocket_halo")),
            aspect_ratio=str(a.get("target_format", "9:16")),
            caption_font=str(a.get("caption_font", "Tajawal")),
            hook_font=str(a.get("hook_font", "Marhey")),
            genre=str(a.get("genre", "festive_street_energetic")),
        )
    return plan_kinetic_video_typography(
        str(a.get("brief", "")),
        genre=str(a.get("genre", "auto")),
        target_format=str(a.get("target_format", "9:16")),
        shot_count=int(a.get("shot_count", 12)),
        hook_text=str(a.get("hook_text", "")),
    )


def _handle_anti_cliche_and_dialect_energy(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("build_blueprint"):
        return build_interactive_creator_script_blueprint(
            str(a.get("script_text", "")),
            dialect=str(a.get("dialect", "GULF_COASTAL")),
            sensory_anchors=a.get("sensory_anchors"),
            duration_s=float(a.get("duration_s", 35.0)),
        )
    return lint_anti_cliche_and_creator_energy(
        str(a.get("script_text", "")),
        dialect=str(a.get("dialect", "AUTO")),
        content_type=str(a.get("content_type", "event_reel")),
    )


def _handle_harvest_diegetic_audio(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("whisper_probe"):
        return probe_and_load_offline_whisper(transcript_json=a.get("transcript_json"))
    target = a.get("inputs") or a.get("input_dir")
    if not target:
        raise ValueError("input_dir or inputs is required for cineflow_harvest_diegetic_audio (unless whisper_probe=True).")
    return harvest_folder_diegetic_audio(
        target,
        max_workers=int(a.get("max_workers", 4)),
        sample_s=float(a.get("sample_s", 5.0)),
    )


def _handle_route_21_opensource_tools(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("validate_registry"):
        return validate_open_source_tools_registry()
    if a.get("ytdlp_reference_url"):
        return build_ytdlp_reference_analysis_plan(
            str(a["ytdlp_reference_url"]),
            out_dir=str(a.get("out_dir", "out/ref_study")),
        )
    return route_open_source_video_tools(
        str(a.get("goal", "")),
        category=str(a.get("category", "all")),
        local_only=bool(a.get("local_only", False)),
        limit=int(a.get("limit", 8)),
    )


def _handle_align_audio_captions(a: Dict[str, Any]) -> Dict[str, Any]:
    action = str(a.get("action") or ("audit" if a.get("audit_cues") is not None else "align")).strip().lower()
    if action == "voice_patch_resync":
        orig_vo = str(a.get("original_vo_path") or a.get("audio_path") or "").strip()
        patched_line = str(a.get("patched_line_path") or "").strip()
        out_vo = str(a.get("output_vo_path") or "").strip()
        if not orig_vo or not patched_line or not out_vo:
            raise ValueError(
                "original_vo_path (or audio_path), patched_line_path, and output_vo_path are required for action='voice_patch_resync'."
            )
        if a.get("patch_start_s") is None or a.get("patch_end_s") is None:
            raise ValueError("patch_start_s and patch_end_s are required for action='voice_patch_resync'.")
        return voice_patch_resync(
            orig_vo,
            patched_line,
            float(a["patch_start_s"]),
            float(a["patch_end_s"]),
            out_vo,
            crossfade_ms=float(a.get("crossfade_ms", 20.0)),
            min_stretch_ratio=float(a.get("min_stretch_ratio", 0.95)),
            max_stretch_ratio=float(a.get("max_stretch_ratio", 1.08)),
            entry_modality=str(a.get("entry_modality", "idea_or_script_first")),
            srt_path=a.get("srt_path"),
            package_json_path=a.get("package_json_path"),
            otio_path=a.get("otio_path"),
            out_srt_path=a.get("out_srt_path"),
            out_package_json_path=a.get("out_package_json_path"),
            out_otio_path=a.get("out_otio_path"),
            allow_time_stretch=bool(a.get("allow_time_stretch", True)),
        )

    audio_path = str(a.get("audio_path") or a.get("original_vo_path") or "").strip()
    if not audio_path:
        raise ValueError("audio_path is required for cineflow_align_audio_captions.")
    max_mae_ms = float(a.get("max_onset_mae_ms", 55.0))
    if action == "audit" or a.get("audit_cues") is not None:
        return audit_audio_caption_sync(
            list(a.get("audit_cues") or []),
            audio_path,
            expected_script=str(a.get("script_text", "")),
            max_onset_mae_ms=max_mae_ms,
        )
    script_txt = str(a.get("script_text") or "").strip()
    aligned = align_script_words_to_audio(
        script_txt,
        audio_path,
        whisper_json=a.get("whisper_json"),
    )
    cues = build_synced_kinetic_caption_cues(
        aligned,
        min_words=int(a.get("min_words", 2)),
        max_words=int(a.get("max_words", 4)),
        target_format=str(a.get("target_format", "9:16")),
    )
    audit = audit_audio_caption_sync(
        cues,
        audio_path,
        expected_script=script_txt,
        max_onset_mae_ms=max_mae_ms,
    )
    return {"alignment": aligned, "subtitle_events": cues, "sync_audit": audit}


def _handle_compile_video_design_sheet(a: Dict[str, Any]) -> Dict[str, Any]:
    return compile_living_video_design_sheet(
        project_name=str(a.get("project_name", "Living_Video_Design_Sheet_v3")),
        input_dir=a.get("input_dir"),
        inputs=a.get("inputs"),
        brief=str(a.get("brief", "")),
        script_text=str(a.get("script_text", "")),
        target_format=str(a.get("target_format", "9:16")),
        archetype=str(a.get("archetype", "auto")),
        fps=int(a.get("fps", 30)),
        duration_s=float(a.get("duration_s", 30.0)),
        broadcast_tv=bool(a.get("broadcast_tv", False)),
        out_dir=a.get("out_dir"),
        render_style_frames=bool(a.get("render_style_frames", True)),
        custom_sheet_spec=a.get("custom_sheet_spec") if isinstance(a.get("custom_sheet_spec"), dict) else None,
        require_user_approval=bool(a.get("require_user_approval", False)),
        approved_by_user=bool(a.get("approved_by_user", False)),
    )


def _handle_forensic_verdict_v23(a: Dict[str, Any]) -> Dict[str, Any]:
    word_ledger = list(a.get("word_ledger") or [])
    base_res = (
        audit_forensic_dialect_and_visual_verdict(
            word_ledger,
            a.get("visual_checks") if isinstance(a.get("visual_checks"), dict) else {},
            max_scale_drift_pct=float(a.get("max_scale_drift_pct", 8.0)),
        )
        if word_ledger or not a.get("media_path")
        else {}
    )
    if a.get("media_path"):
        from autopilot_pipeline import run_multimodal_forensic_loop
        mm_res = run_multimodal_forensic_loop(
            str(a["media_path"]),
            expected_arabic_script=str(a.get("expected_arabic_script") or ""),
            speech_mode=str(a.get("speech_mode") or "offscreen_narrator"),
            use_gemini_api=bool(a.get("use_gemini_api", True)),
        )
        if base_res:
            base_res["multimodal_forensic_loop"] = mm_res
            return base_res
        return mm_res
    return base_res


def _handle_omni_montage_plan_v23(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("smart_reframe_video_path"):
        from smart_human_montage_and_live_nle import track_subject_and_smooth_9x16_reframe
        return track_subject_and_smooth_9x16_reframe(str(a["smart_reframe_video_path"]))
    return compile_omni_footage_montage_plan(
        inputs=a.get("inputs"),
        input_dir=a.get("input_dir"),
        profile=str(a.get("profile", "auto")),
        target_format=str(a.get("target_format", "9:16")),
        target_duration_s=float(a["target_duration_s"]) if a.get("target_duration_s") is not None else None,
        story_text=str(a.get("story_text", "")),
        brief=str(a.get("brief", "")),
        transcript_path=a.get("transcript_path"),
        video_theme=str(a.get("video_theme", "auto")),
    )


def _handle_track_5stage_pipeline(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("autopilot_brief"):
        from autopilot_pipeline import run_showrunner_autopilot
        return run_showrunner_autopilot(
            str(a["autopilot_brief"]),
            str(a.get("workspace_out") or "./projects"),
            project_id=str(a.get("project_name") or "autopilot_prod_01").lower().replace(" ", "_"),
            title=str(a.get("project_name") or ""),
            profile=str(a.get("profile") or "auto"),
            aspect_ratio=str(a.get("aspect_ratio") or "auto"),
            duration_s=float(a.get("duration_s", 15.0)),
            stage3_approved=bool(a.get("stage3_approved", False)),
            render_previz_animatic=bool(a.get("render_previz_animatic", False)),
        )
    if isinstance(a.get("audit_design_sheet"), dict):
        return audit_design_sheet_10_point_qc(
            a["audit_design_sheet"],
            style_frames_dir=a.get("style_frames_dir"),
            measured_lufs=float(a["measured_lufs"]) if a.get("measured_lufs") is not None else None,
            measured_dbtp=float(a["measured_dbtp"]) if a.get("measured_dbtp") is not None else None,
            broadcast_mode=bool(a.get("broadcast_mode", False)),
        )
    base = a.get("tracker") if isinstance(a.get("tracker"), dict) else build_5stage_pipeline_tracker(
        project_name=str(a.get("project_name", "CineFlow_Project")),
        design_sheet_locked=bool(a.get("design_sheet_locked", False)),
    )
    if a.get("advance_stage"):
        return advance_5stage_pipeline_tracker(
            base,
            str(a["advance_stage"]),
            design_sheet_locked=a.get("design_sheet_locked"),
            approved_by_user=a.get("approved_by_user"),
            strict=False,
        )
    return base


def _handle_reverse_engineer_reference_style(a: Dict[str, Any]) -> Dict[str, Any]:
    return compile_reference_style_bible(
        a.get("video_path"),
        target_format=str(a.get("target_format", "9:16")),
        brief=str(a.get("brief", "")),
        out_path=a.get("out_path"),
        duration_s=float(a.get("duration_s", 15.0)),
        synthetic_cuts_s=a.get("synthetic_cuts_s"),
    )


def _handle_learn_editor_style(a: Dict[str, Any]) -> Dict[str, Any]:
    if a.get("checkpoint_project_dir") and a.get("checkpoint_stage"):
        return save_atomic_stage_checkpoint(
            str(a["checkpoint_project_dir"]),
            str(a["checkpoint_stage"]),
            a.get("checkpoint_payload") if isinstance(a.get("checkpoint_payload"), dict) else {},
            design_sheet_locked=bool(a.get("design_sheet_locked", False)),
        )
    return learn_editor_taste_profile(
        a.get("draft_source") or [],
        a.get("final_source") or [],
        existing_profile=a.get("existing_profile") if isinstance(a.get("existing_profile"), dict) else None,
        out_path=a.get("out_path"),
    )


def _handle_logo_skeleton_and_17styles(a: Dict[str, Any]) -> Dict[str, Any]:
    return plan_logo_animation_17styles(
        str(a.get("svg_text_or_path", "")),
        style_id=str(a.get("style_id", "L02_arabic_calligraphic_handwriting")),
        alpha_stinger=bool(a.get("alpha_stinger", False)),
        target_format=str(a.get("target_format", "16:9")),
        fps=int(a.get("fps", 60)),
        include_nb3_mockups=bool(a.get("include_nb3_mockups", True)),
    )


def _handle_route_18_art_styles_and_ui_demo(a: Dict[str, Any]) -> Dict[str, Any]:
    return route_18_visual_art_styles(
        str(a.get("brief", "")),
        art_style_id=str(a.get("art_style_id", "auto")),
        target_format=str(a.get("target_format", "9:16")),
        real_ui_captures=a.get("real_ui_captures"),
    )


def _handle_human_story_ai_tells_and_threads(a: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    script = str(a.get("script_text", ""))
    if script:
        out["ai_tells"] = lint_ai_tells_bilingual(script, language=str(a.get("language", "auto")))
        out["sucks_framework"] = evaluate_sucks_framework(script)
        out["sticky_sentences"] = score_and_plan_sticky_sentences(script)
    if a.get("documents"):
        out["invisible_threads"] = discover_invisible_threads(list(a["documents"]))
    if a.get("handoff_from") and a.get("handoff_to"):
        out["department_handoff"] = validate_studio_department_handoff(
            str(a["handoff_from"]),
            str(a["handoff_to"]),
            a.get("handoff_payload") if isinstance(a.get("handoff_payload"), dict) else {},
        )
    return out


def _handle_cold_open_hookscore_and_retention(a: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if a.get("hook_text"):
        out["hook_score"] = score_hook_bilingual(str(a["hook_text"]), target_format=str(a.get("target_format", "9:16")))
    if a.get("transcript_segments"):
        out["cold_open"] = mine_cold_open_candidates(list(a["transcript_segments"]), mode=str(a.get("mode", "reel_2_5s")))
    if a.get("word_timestamps"):
        out["deadair_edl"] = build_surgical_deadair_edl(list(a["word_timestamps"]))
    if a.get("beat_events") is not None:
        out["retention_curve"] = audit_retention_curve(float(a.get("duration_s", 45.0)), list(a.get("beat_events") or []))
    return out


def _handle_arabic_packaging_and_rtl_motion(a: Dict[str, Any]) -> Dict[str, Any]:
    sample = str(a.get("sample_text") or a.get("title_text") or "")
    out: Dict[str, Any] = {
        "rtl_motion_physics": build_rtl_motion_physics_spec(
            word_count=int(a.get("word_count", 4)),
            fps=int(a.get("fps", 30)),
        ),
        "rtl_tokens": tokenize_rtl_kinetic_words(sample),
        "normalized_numerals": normalize_arabic_numerals(sample, policy=str(a.get("numeral_policy", "western"))),
        "mojibake_scan": scan_arabic_mojibake(sample),
    }
    if a.get("title_text") or a.get("thumbnail_text"):
        out["packaging_pair"] = score_arabic_title_thumbnail_pair(
            str(a.get("title_text", "")),
            str(a.get("thumbnail_text", "")),
        )
    if a.get("css_or_cues") is not None:
        out["land_and_hold_audit"] = audit_rtl_land_and_hold(a["css_or_cues"])
    return out


def _handle_motion_audit_and_tactile_foley(a: Dict[str, Any]) -> Dict[str, Any]:
    motion_contract = compile_motion_grammar_contract(
        str(a.get("choreography_id", "whole_word_arabic_kinetic")),
        template_id=str(a.get("template_id", "cf_explainer_reel")),
        target_format=str(a.get("target_format", "9:16")),
        fps=int(a.get("fps", 30)),
        rtl=True,
    )
    events = list(a.get("visual_events") or [])
    foley = compile_peak_aligned_foley_cues(
        events,
        density_profile=str(a.get("density_profile", "balanced")),
        fps=int(a.get("fps", 30)),
        sacred_mode=bool(a.get("sacred_mode", False)),
        rtl=True,
    )
    craft_audit = audit_rendered_motion_and_craft(
        a.get("video_path"),
        plan=a.get("plan") if isinstance(a.get("plan"), dict) else None,
        frame_luma_diffs=a.get("frame_luma_diffs"),
        pcm_samples=a.get("pcm_samples"),
        ad_copy=a.get("ad_copy") if isinstance(a.get("ad_copy"), dict) else None,
        fps=int(a.get("fps", 30)),
    )
    out: Dict[str, Any] = {
        "motion_grammar": motion_contract,
        "peak_aligned_foley": foley,
        "craft_audit": craft_audit,
    }
    if a.get("expected_script") and a.get("heard_transcript"):
        out["asr_roundtrip"] = verify_pre_microscope_asr_roundtrip(
            str(a["expected_script"]),
            str(a["heard_transcript"]),
        )
    return out


def _handle_soviet_and_cut_taxonomy_plan(a: Dict[str, Any]) -> Dict[str, Any]:
    from algorithmic_montage_and_eyetrace_engine import (
        compute_zero_drift_beat_frames,
        plan_documentary_radio_and_broll,
        plan_frame_level_cut_taxonomy,
        plan_parallel_vs_crosscutting_schedule,
        plan_soviet_montage_sequence,
        resolve_murch_cut_conflict,
    )
    fps = int(a.get("fps", 30))
    dur = float(a.get("duration_s", 30.0))
    out: Dict[str, Any] = {
        "soviet_sequence": plan_soviet_montage_sequence(
            str(a.get("soviet_mode", "metric")),
            fps=fps,
            shot_count=int(a.get("shot_count", 7)),
        ),
        "cut_taxonomy": plan_frame_level_cut_taxonomy(
            str(a.get("cut_type", "cut_on_action")),
            fps=fps,
        ),
        "zero_drift_beat_grid": compute_zero_drift_beat_frames(
            float(a.get("bpm", 120.0)),
            fps=fps,
            duration_s=dur,
            subdivision=str(a.get("subdivision", "eighth")),
        ),
        "crosscut_schedule": plan_parallel_vs_crosscutting_schedule("cross_cutting", fps=fps),
        "documentary_radio_plan": plan_documentary_radio_and_broll(dur),
    }
    if isinstance(a.get("murch_candidates"), list) and a["murch_candidates"]:
        out["murch_resolution"] = resolve_murch_cut_conflict(a["murch_candidates"])
    return out


def _handle_eyetrace_and_peak_speedramp(a: Dict[str, Any]) -> Dict[str, Any]:
    from algorithmic_montage_and_eyetrace_engine import (
        audit_eyetrace_continuity,
        build_crosscut_peak_velocity_ramp_filter,
    )
    shots = list(a.get("shots") or [
        {"scene_id": "S01", "duration_s": 1.2, "focal_point_xy": [0.50, 0.44]},
        {"scene_id": "S02", "duration_s": 1.2, "focal_point_xy": [0.53, 0.42]},
    ])
    return {
        "eyetrace_audit": audit_eyetrace_continuity(
            shots,
            max_saccade_fast_cut=float(a.get("max_saccade_fast_cut", 0.42)),
        ),
        "peak_velocity_speedramp": build_crosscut_peak_velocity_ramp_filter(
            fps=int(a.get("fps", 30)),
            ramp_frames=int(a.get("ramp_frames", 8)),
            cruise_speed=float(a.get("cruise_speed", 0.75)),
            peak_speed=float(a.get("peak_speed", 6.0)),
        ),
    }


def _handle_collage_v1_v7_and_aesthetics(a: Dict[str, Any]) -> Dict[str, Any]:
    from collage_25d_aesthetics_and_12point_qa_engine import (
        build_collage_ffmpeg_filtergraph,
        compile_visual_aesthetic_and_retro_profile,
        plan_collage_v1_v7_stack,
    )
    collage = plan_collage_v1_v7_stack(
        str(a.get("archetype", "grid_asymmetric_split")),
        panels=a.get("panels"),
        fps=int(a.get("fps", 30)),
        aspect_ratio=str(a.get("aspect_ratio", "9:16")),
    )
    aesthetic = compile_visual_aesthetic_and_retro_profile(
        str(a.get("aesthetic", "kinetic_typography_hero")),
        sentence_ar=str(a.get("sentence_ar", "")),
        fps=int(a.get("fps", 30)),
        aspect_ratio=str(a.get("aspect_ratio", "9:16")),
        requested_artifacts=a.get("requested_artifacts"),
    )
    return {
        "collage_v1_v7_plan": collage,
        "collage_ffmpeg_filtergraph": build_collage_ffmpeg_filtergraph(collage),
        "visual_aesthetic_profile": aesthetic,
    }


def _handle_ai_montage_json_spec(a: Dict[str, Any]) -> Dict[str, Any]:
    from collage_25d_aesthetics_and_12point_qa_engine import (
        compile_and_validate_ai_montage_spec,
        validate_ai_montage_spec,
    )
    if isinstance(a.get("validate_spec"), dict):
        return {"validation": validate_ai_montage_spec(a["validate_spec"])}
    return compile_and_validate_ai_montage_spec(
        title=str(a.get("title", "Editorial Montage Project")),
        project_type=str(a.get("project_type", "short_performance_ad")),
        platform=str(a.get("platform", "instagram_reels")),
        aspect_ratio=str(a.get("aspect_ratio", "9:16")),
        fps=int(a.get("fps", 30)),
        duration_sec=float(a.get("duration_sec", 30.0)),
        bpm=float(a.get("bpm", 120.0)),
        available_assets=str(a.get("available_assets", "full_video_and_vo")),
    )


def _handle_forensic_12point_montage_qa(a: Dict[str, Any]) -> Dict[str, Any]:
    from collage_25d_aesthetics_and_12point_qa_engine import (
        audit_12point_forensic_montage_qa,
        compile_and_validate_ai_montage_spec,
    )
    spec = a.get("spec_or_plan") if isinstance(a.get("spec_or_plan"), dict) else compile_and_validate_ai_montage_spec()["spec"]
    return audit_12point_forensic_montage_qa(
        spec,
        video_path=a.get("video_path"),
        measured_lufs=float(a["measured_lufs"]) if a.get("measured_lufs") is not None else None,
        measured_dbtp=float(a["measured_dbtp"]) if a.get("measured_dbtp") is not None else None,
        frame_luma_diffs=a.get("frame_luma_diffs"),
        fps=int(a.get("fps", 30)),
    )


def _handle_assets_index_and_creative_vault(a: Dict[str, Any]) -> Dict[str, Any]:
    from assets_index_and_creative_vault_engine import (
        compile_pro_editor_visual_archetype,
        compile_uiverse_and_rtl_motion_recipe,
        load_or_build_project_assets_index,
        probe_hardware_video_encoder,
        route_adaptive_project_modality,
        shape_arabic_zero_disconnect,
    )
    routed = route_adaptive_project_modality(
        entry_modality=str(a.get("entry_modality", "raw_footage_folder")),
        genre=str(a.get("genre", "cultural_event_coverage")),
        sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
        delivery_target=str(a.get("delivery_target", "9:16_master_mp4")),
        has_user_fonts_in_04_typo=bool(a.get("has_user_fonts_in_04_typo", False)),
        has_explicit_pricing_entity=bool(a.get("has_explicit_pricing_entity", False)),
        music_policy=str(a.get("music_policy", "standard")),
        paid_video_clips=int(a.get("paid_video_clips", 4)),
    )
    out: Dict[str, Any] = {"adaptive_plan": routed}
    if a.get("project_dir"):
        out["assets_index"] = load_or_build_project_assets_index(
            str(a["project_dir"]),
            layout=str(a.get("layout", "auto")),
            entry_modality=str(a.get("entry_modality", "raw_footage_folder")),
            aspect_ratio=str(routed["layer1_intake"]["aspect_ratio"]),
        )
    if a.get("component_id"):
        out["uiverse_motion_recipe"] = compile_uiverse_and_rtl_motion_recipe(
            component_id=str(a["component_id"]),
            genre=str(a.get("genre", "cultural_event_coverage")),
            sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
        )
    if a.get("archetype_id"):
        out["pro_editor_archetype"] = compile_pro_editor_visual_archetype(
            archetype_id=str(a["archetype_id"]),
            genre=str(a.get("genre", "cultural_event_coverage")),
            sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
            aspect_ratio=str(routed["layer1_intake"]["aspect_ratio"]),
        )
    if a.get("shape_text"):
        out["arabic_shaping"] = shape_arabic_zero_disconnect(str(a["shape_text"]))
    if a.get("probe_encoder"):
        out["encoder_probe"] = probe_hardware_video_encoder(dry_run=bool(a.get("dry_run_probe", True)))
    return out


def _handle_route_27_visual_editing_styles(a: Dict[str, Any]) -> Dict[str, Any]:
    from visual_styles_27_director import (
        list_all_27_styles,
        recommend_top3_contrasting_styles,
        route_visual_and_editing_style,
    )
    if a.get("list_category"):
        cat = None if str(a["list_category"]) == "all" else str(a["list_category"])
        items = list_all_27_styles(cat)
        return {"engine_version": STUDIO_VERSION, "count": len(items), "styles": items}
    if a.get("recommend_top_3"):
        return recommend_top3_contrasting_styles(
            str(a.get("brief", "")),
            genre=str(a.get("genre", "cultural_event_coverage")),
            sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
        )
    return route_visual_and_editing_style(
        str(a.get("brief", "")),
        style_id=str(a.get("style_id", "auto")),
        secondary_style_id=a.get("secondary_style_id"),
        editing_style_id=str(a.get("editing_style_id", "auto")),
        genre=str(a.get("genre", "cultural_event_coverage")),
        sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
    )


def _handle_tactile_collage_and_48_text_moves(a: Dict[str, Any]) -> Dict[str, Any]:
    from tactile_collage_and_48moves_engine import (
        audit_post_mix_asr_intelligibility,
        list_6_motion_grammars,
        list_arabic_48_text_moves,
        select_tactile_world_and_moves,
        validate_whole_layer_arabic_moves,
    )
    if a.get("list_family"):
        fam = None if str(a["list_family"]) == "all" else str(a["list_family"])
        items = list_arabic_48_text_moves(fam)
        return {"engine_version": STUDIO_VERSION, "count": len(items), "moves": items}
    if a.get("list_grammars"):
        grams = list_6_motion_grammars()
        return {"engine_version": STUDIO_VERSION, "count": len(grams), "grammars": grams}
    if any(
        bool(a.get(flag, False))
        for flag in (
            "per_char_dom_split",
            "uses_css_zigzag_polygon",
            "uses_css_scale_on_bento",
            "glass_3d_used_for_cinema",
        )
    ):
        return validate_whole_layer_arabic_moves(
            list(a.get("move_ids") or ["mask_08"]),
            genre=str(a.get("genre", "cultural_event_coverage")),
            sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
            per_char_dom_split=bool(a.get("per_char_dom_split", False)),
            uses_css_zigzag_polygon=bool(a.get("uses_css_zigzag_polygon", False)),
            uses_css_scale_on_bento=bool(a.get("uses_css_scale_on_bento", False)),
            glass_3d_used_for_cinema=bool(a.get("glass_3d_used_for_cinema", False)),
        )
    res = select_tactile_world_and_moves(
        str(a.get("brief", "")),
        grammar_id=str(a.get("grammar_id", "auto")),
        move_ids=list(a["move_ids"]) if a.get("move_ids") else None,
        genre=str(a.get("genre", "cultural_event_coverage")),
        sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
        aspect_ratio=str(a.get("aspect_ratio", "9:16")),
        fps=int(a.get("fps", 30)),
    )
    if a.get("raw_transcript") is not None and a.get("mixed_transcript") is not None:
        res["post_mix_asr_audit"] = audit_post_mix_asr_intelligibility(
            str(a["raw_transcript"]),
            str(a["mixed_transcript"]),
            min_ratio=float(a.get("min_asr_ratio", 0.60)),
        )
    return res


def _handle_autonomous_art_director_and_dialect_lock(a: Dict[str, Any]) -> Dict[str, Any]:
    from autonomous_art_director_and_dialect_lock import (
        audit_dialect_purity_lock,
        audit_word_to_clip_semantic_sync,
        build_split_bus_mastering_spec,
        build_subrange_preview_spec,
        plan_stem_onset_snapped_cuts,
        prove_filtergraph_dry_run,
        refine_two_pass_beat_action_anchors,
        run_autonomous_art_director_self_critique,
    )
    critique = run_autonomous_art_director_self_critique(
        dark_bordered_box_count=int(a.get("dark_bordered_box_count", 0)),
        chaotic_multiline_scenes=int(a.get("chaotic_multiline_scenes", 0)),
        min_subtitle_px=int(a.get("min_subtitle_px", 74)),
        max_words_per_cue=int(a.get("max_words_per_cue", 3)),
        hook_pure_rhythm_duration_s=float(a.get("hook_pure_rhythm_duration_s", 3.5)),
        active_move_families_count=int(a.get("active_move_families_count", 4)),
        editing_intensity_level=int(a.get("editing_intensity_level", 4)),
        sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
        stage3_approved=bool(a.get("stage3_approved", True)),
        genre=str(a.get("genre", "cultural_event_coverage")),
    )
    ok = bool(critique.get("valid", False))
    out: Dict[str, Any] = {
        "engine_version": STUDIO_VERSION,
        "self_critique": critique,
        "subrange_preview_spec": build_subrange_preview_spec(0.0, 10.0),
    }
    if a.get("script_text"):
        d_res = audit_dialect_purity_lock(
            str(a["script_text"]),
            str(a.get("target_dialect", "CLASSICAL_FUSHA")),
            tts_text=str(a.get("tts_text", "")),
            visible_cultural_entities=a.get("visible_cultural_entities"),
            forbidden_unseen_entities=a.get("forbidden_unseen_entities"),
        )
        out["dialect_purity"] = d_res
        ok = ok and bool(d_res.get("valid", False))
    if a.get("beat_grid_s"):
        s_res = plan_stem_onset_snapped_cuts(
            list(a["beat_grid_s"]),
            transient_onsets_s=a.get("transient_onsets_s"),
        )
        out["stem_onset_plan"] = s_res
        ok = ok and bool(s_res.get("valid", False))
    if a.get("anchors"):
        out["refined_anchors"] = refine_two_pass_beat_action_anchors(
            list(a["anchors"]),
            fps=int(a.get("fps", 30)),
        )
    if a.get("edl_segments") or int(a.get("hardcoded_badge_count", 0)) > 0 or int(a.get("upper_hud_over_signage_count", 0)) > 0:
        ws_res = audit_word_to_clip_semantic_sync(
            list(a.get("edl_segments") or ()),
            a.get("word_timestamps"),
            fps=int(a.get("fps", 30)),
            hardcoded_badge_count=int(a.get("hardcoded_badge_count", 0)),
            upper_hud_over_signage_count=int(a.get("upper_hud_over_signage_count", 0)),
        )
        out["word_to_clip_sync"] = ws_res
        ok = ok and bool(ws_res.get("passed", False))
    if bool(a.get("include_split_bus_spec", True)):
        out["split_bus_mastering_spec"] = build_split_bus_mastering_spec()
    if a.get("filtergraph_expr"):
        fg_res = prove_filtergraph_dry_run(str(a["filtergraph_expr"]))
        out["filtergraph_prover"] = fg_res
        ok = ok and bool(fg_res.get("passed", False))
    out["valid"] = ok
    return out


def _handle_100_transitions_and_85_craft_matrix(a: Dict[str, Any]) -> Dict[str, Any]:
    from transitions_100_and_pro_craft_engine import (
        audit_7pillar_pacing_and_breathing_room,
        audit_patch_spectral_and_rms_seam,
        build_delivery_encoding_matrix,
        compile_4axis_transition_plan,
        compile_spatial_pan_and_sfx_layering_spec,
        query_pro_editor_85_craft_matrix,
        route_18app_agentic_micro_craft,
        route_and_compile_transition_4axis,
        solve_asymmetric_clip_handles,
        validate_split_screen_trajectories,
    )
    fps = int(a.get("fps", 30))
    out: Dict[str, Any] = {"engine_version": STUDIO_VERSION}
    ok = True
    if a.get("transition"):
        t_res = route_and_compile_transition_4axis(
            a["transition"],
            direction=str(a.get("direction", "rtl")),
            easing=str(a.get("easing", "expo_in_out")),
            optical_layer=str(a.get("optical_layer", "none")),
            duration_frames=int(a["duration_frames"]) if a.get("duration_frames") is not None else None,
            fps=fps,
            backend=str(a.get("backend", "auto")),
        )
        out["transition_4axis"] = t_res
        ok = ok and bool(t_res.get("valid", False))
    if a.get("edl_segments"):
        tp_res = compile_4axis_transition_plan(
            list(a["edl_segments"]),
            fps=fps,
            genre=str(a.get("genre", "editorial_story")),
            sheet_mode=str(a.get("sheet_mode", "bespoke_ai_sheet_case_b")),
        )
        pb_res = audit_7pillar_pacing_and_breathing_room(
            list(a["edl_segments"]),
            genre=str(a.get("genre", "editorial_story")),
        )
        out["transition_plan"] = tp_res
        out["pacing_breathing"] = pb_res
        ok = ok and bool(tp_res.get("valid", False)) and bool(pb_res.get("passed", False))
    if isinstance(a.get("split_trajectories"), dict):
        sp_res = validate_split_screen_trajectories(dict(a["split_trajectories"]))
        out["split_screen"] = sp_res
        ok = ok and bool(sp_res.get("valid", False))
    if a.get("visual_x_norm") is not None:
        out["spatial_pan_sfx"] = compile_spatial_pan_and_sfx_layering_spec(
            float(a["visual_x_norm"]),
            is_voiceover=bool(a.get("is_voiceover", False)),
            use_riser=bool(a.get("use_riser", False)),
            fps=fps,
        )
    if isinstance(a.get("handle_spec"), dict):
        hs = a["handle_spec"]
        h_res = solve_asymmetric_clip_handles(
            source_duration_s=float(hs.get("source_duration_s", 5.0)),
            orig_trim_start_s=float(hs.get("orig_trim_start_s", 0.5)),
            orig_slow_pts=float(hs.get("orig_slow_pts", 1.0)),
            n_frames=int(hs.get("n_frames", 60)),
            req_head_f=int(hs.get("req_head_f", 10)),
            req_tail_f=int(hs.get("req_tail_f", 10)),
            is_high_fps=bool(hs.get("is_high_fps", False)),
            fps=fps,
        )
        out["handle_solver"] = h_res
        ok = ok and bool(h_res.get("valid", False))
    if isinstance(a.get("seam_audit"), dict):
        sa = a["seam_audit"]
        sm_res = audit_patch_spectral_and_rms_seam(
            float(sa.get("left_tail_centroid_hz", 1800.0)),
            float(sa.get("right_head_centroid_hz", 1900.0)),
            float(sa.get("left_tail_rms_db", -20.0)),
            float(sa.get("right_head_rms_db", -20.5)),
            float(sa.get("valley_min_dbfs", -66.0)),
        )
        out["patch_seam_audit"] = sm_res
        ok = ok and bool(sm_res.get("passed", False))
    if a.get("delivery_platform"):
        out["delivery_matrix"] = build_delivery_encoding_matrix(platform=str(a["delivery_platform"]), fps=fps)
    if a.get("stage_or_skill"):
        out["artcraft_18_routing"] = route_18app_agentic_micro_craft(
            str(a["stage_or_skill"]),
            installed_apps=a.get("installed_apps"),
        )
    out["craft_matrix_85"] = query_pro_editor_85_craft_matrix(
        domain=str(a.get("craft_domain", "all")),
        keyword=str(a.get("craft_keyword", "")),
    )
    out["valid"] = ok
    return out


def _handle_acoustic_worldize_and_foley(a: Dict[str, Any]) -> Dict[str, Any]:
    from acoustic_worldizing_foley_engine import (
        build_synthetic_rir_48khz,
        compile_worldizing_afir_and_spatial_spec,
        synthesize_physical_foley_48khz,
    )
    space_id = str(a.get("space_id", "stone_courtyard"))
    dist = float(a.get("distance_m", 1.8))
    az = float(a.get("azimuth_deg", 0.0))
    spatial = compile_worldizing_afir_and_spatial_spec(
        space_id,
        distance_m=dist,
        azimuth_deg=az,
        occlusion_material=str(a.get("occlusion_material", "none")),
    )
    rir = build_synthetic_rir_48khz(space_id, duration_s=0.35)
    out: Dict[str, Any] = {"engine_version": STUDIO_VERSION, "spatial_worldizing": spatial, "rir_preview": rir}
    ok = bool(spatial.get("valid", False)) and bool(rir.get("valid", False))
    if a.get("foley_id"):
        foley = synthesize_physical_foley_48khz(
            str(a["foley_id"]),
            velocity=float(a.get("velocity", 0.85)),
            space_id=space_id,
            distance_m=dist,
            azimuth_deg=az,
            out_wav_path=a.get("out_wav_path"),
        )
        out["physical_foley"] = foley
        ok = ok and bool(foley.get("valid", False))
    out["valid"] = ok
    return out


def _handle_semantic_vector_motif(a: Dict[str, Any]) -> Dict[str, Any]:
    from semantic_vector_motif_engine import (
        compile_bezier_morph_and_lottie,
        generate_semantic_svg_motif,
        resolve_script_to_vector_motifs,
    )
    out: Dict[str, Any] = {"engine_version": STUDIO_VERSION}
    if a.get("script_text"):
        out["resolved_motifs"] = resolve_script_to_vector_motifs(str(a["script_text"]))
    cid = str(a.get("concept_id", "transformation"))
    svg_res = generate_semantic_svg_motif(
        cid,
        style=str(a.get("style", "qalam_calligraphic")),
        stroke_hex=str(a.get("stroke_hex", "#F4C95D")),
        rtl=bool(a.get("rtl", True)),
    )
    out["svg_motif"] = svg_res
    if a.get("to_concept"):
        out["bezier_morph_lottie"] = compile_bezier_morph_and_lottie(
            cid,
            str(a["to_concept"]),
            duration_frames=int(a.get("duration_frames", 36)),
            fps=int(a.get("fps", 30)),
            stroke_hex=str(a.get("stroke_hex", "#F4C95D")),
        )
    out["valid"] = bool(svg_res.get("valid", False))
    return out


def _handle_auteur_dramaturgy_plan(a: Dict[str, Any]) -> Dict[str, Any]:
    from auteur_dramaturgy_engine import (
        audit_dramatic_gap_curve,
        compile_kishotenketsu_blueprint,
        compile_lens_psychology_plan,
        plan_audiovisual_counterpoint,
        track_leitmotif_lifecycle,
    )
    kish = compile_kishotenketsu_blueprint(
        str(a.get("topic", "Human craft and memory")),
        duration_s=float(a.get("duration_s", 60.0)),
        twist_perspective=str(a.get("twist_perspective", "")),
    )
    lens = compile_lens_psychology_plan(
        str(a.get("emotional_state", "epic_awe_insignificance")),
        power_relation=str(a.get("power_relation", "eye_level_equal")),
    )
    out: Dict[str, Any] = {"engine_version": STUDIO_VERSION, "kishotenketsu": kish, "lens_psychology": lens}
    ok = bool(kish["valid"]) and bool(lens["valid"])
    if a.get("scenes"):
        scenes = list(a["scenes"])
        cp = plan_audiovisual_counterpoint(scenes)
        gap = audit_dramatic_gap_curve(scenes)
        out["counterpoint"] = cp
        out["dramatic_gap"] = gap
        ok = ok and bool(cp["valid"]) and bool(gap["passed"])
    if a.get("leitmotif_events"):
        lm = track_leitmotif_lifecycle(list(a["leitmotif_events"]))
        out["leitmotif_lifecycle"] = lm
        ok = ok and bool(lm["valid"])
    out["valid"] = ok
    return out


def _handle_transhuman_lateral_pitch(a: Dict[str, Any]) -> Dict[str, Any]:
    from transhuman_imagination_and_jury_engine import (
        audit_cliche_distance_and_3tier_pitches,
        compile_transhuman_portal_choreography,
        deconstruct_reference_dramaturgy_and_nourishment,
        generate_bisociation_and_po_concepts,
    )
    brief = str(a.get("brief", "Architectural memory across generations"))
    biso = generate_bisociation_and_po_concepts(
        brief,
        matrix_b_domain=str(a.get("matrix_b_domain", "horology")),
        po_operator=str(a.get("po_operator", "reversal")),
    )
    pitches = audit_cliche_distance_and_3tier_pitches(
        brief,
        banned_top3_cliches=a.get("banned_top3_cliches"),
        candidate_pitch=str(a.get("candidate_pitch", "")),
    )
    portal = compile_transhuman_portal_choreography(
        brief,
        template_id=str(a.get("portal_template_id", "macro_to_cosmic_scale_morph")),
        duration_s=float(a.get("duration_s", 10.0)),
    )
    nourish = deconstruct_reference_dramaturgy_and_nourishment(str(a.get("reference_notes", brief)))
    ok = bool(biso["valid"]) and bool(pitches["valid"]) and bool(portal["valid"])
    return {
        "engine_version": STUDIO_VERSION,
        "valid": ok,
        "bisociation_po": biso,
        "divergence_pitches": pitches,
        "genie4_portal": portal,
        "consciousness_streams_1_3": nourish,
    }


def _handle_festival_jury_goosebump_gate(a: Dict[str, Any]) -> Dict[str, Any]:
    from transhuman_imagination_and_jury_engine import evaluate_festival_jury_and_goosebump_gate
    return evaluate_festival_jury_and_goosebump_gate(
        dict(a.get("axis_scores") or {}),
        technical_12point_passed=bool(a.get("technical_12point_passed", True)),
    )


def _handle_blender_25d_and_3d_studio(a: Dict[str, Any]) -> Dict[str, Any]:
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
    mode = str(a.get("mode", "25d_rig"))
    aspect = str(a.get("aspect_ratio", "9:16"))
    if mode == "turnaround_plan":
        return compile_turnaround_and_expression_sheet_plan(
            a.get("character_handles"),
            environment_brief=str(a.get("brief") or "Sunlit stone heritage pathway beside water channel and palms"),
            aspect_ratio=aspect,
        )
    if mode == "exploded_stack":
        return compile_exploded_3d_layer_stack_py(
            duration_s=float(a.get("duration_s", 4.0)),
            fps=int(a.get("fps", 30)),
            aspect_ratio=aspect,
        )
    if mode == "route_6pillar":
        return route_blender_6pillar_studio_workflow(str(a.get("brief") or "2.5D anime multi-plane cutout rig"))
    if mode == "safety_audit":
        return audit_blender_bpy_script_safety(
            str(a.get("bpy_code") or a.get("brief") or ""),
            solve_error_px=a.get("solve_error_px"),
        )
    if mode == "batch_product":
        return compile_batch_commercial_product_renderer_py(aspect_ratios=[aspect, "16:9", "1:1"])
    if mode == "vfx_exr_compositor":
        solve_px = 0.28 if a.get("solve_error_px") is None else float(a.get("solve_error_px"))
        return compile_vfx_shadow_catcher_multilayer_exr_py(solve_error_px=solve_px)
    if mode == "audio_reactive_sync":
        return compile_audio_sync_48khz_and_reactive_fcurve_py(fps=int(a.get("fps", 30)))
    if mode == "turntable_85mm_studio":
        return compile_commercial_85mm_turntable_studio_py(
            focal_mm=float(a.get("focal_mm", 85.0)),
            fps=int(a.get("fps", 30)),
            aspect_ratio=aspect,
        )
    if mode == "studio_hygiene":
        return compile_studio_hygiene_vram_and_headless_cli_py()
    if mode == "mcp_scene_spec":
        return compile_mcp_json_scene_spec_to_bpy(a.get("scene_spec"))
    if mode == "node_blueprint":
        return get_blender_node_tree_blueprint(str(a.get("blueprint_id") or "all"))
    if mode == "planar_corner_pin_track":
        from feature_film_3d_compositor_and_blender_bridge import (
            compile_planar_corner_pin_hud_filtergraph,
            track_planar_quad_optical_flow,
        )
        corners = a.get("corners") if isinstance(a.get("corners"), dict) else {
            "top_left": [320, 220], "top_right": [920, 205], "bottom_left": [305, 625], "bottom_right": [940, 610],
        }
        trk = track_planar_quad_optical_flow(str(a["video_path"]), corners) if a.get("video_path") else None
        fg = compile_planar_corner_pin_hud_filtergraph(
            corners,
            corner_keyframes=trk.get("corner_keyframes") if isinstance(trk, dict) else None,
            aspect_ratio=aspect,
            fps=int(a.get("fps", 24)),
            hud_label_text=str(a.get("hud_label_text") or ""),
        )
        return {"tracking": trk, "compositor": fg} if trk else fg
    if mode == "zdepth_occlusion":
        from feature_film_3d_compositor_and_blender_bridge import compile_zdepth_occlusion_and_lightwrap_filtergraph
        return compile_zdepth_occlusion_and_lightwrap_filtergraph(aspect_ratio=aspect, fps=int(a.get("fps", 24)))
    if mode == "matchmove_exr_bridge":
        from feature_film_3d_compositor_and_blender_bridge import compile_blender53_matchmove_and_exr_bridge
        solve_px = 0.22 if a.get("solve_error_px") is None else float(a.get("solve_error_px"))
        return compile_blender53_matchmove_and_exr_bridge(aspect_ratio=aspect, fps=int(a.get("fps", 24)), solve_error_px=solve_px)
    if mode == "shot_color_match":
        from feature_film_3d_compositor_and_blender_bridge import compute_shot_color_match_filter
        src = a.get("source_stats") or a.get("video_path") or {"r_mean": 92.0, "g_mean": 98.0, "b_mean": 112.0}
        ref = a.get("reference_stats") or {"r_mean": 118.0, "g_mean": 112.0, "b_mean": 100.0}
        return compute_shot_color_match_filter(src, ref, aspect_ratio=aspect)
    if mode == "eyeline_continuity":
        from feature_film_3d_compositor_and_blender_bridge import audit_eyeline_and_action_match_continuity
        return audit_eyeline_and_action_match_continuity(list(a.get("shots") or []))
    if mode == "comfyui_neural_pass":
        from comfyui_video_bridge import (
            build_birefnet_sam2_matte_workflow,
            build_depth_anything_video_workflow,
            build_latentsync_s2v_lipsync_workflow,
            build_wan22_camera_control_workflow,
        )
        npt = str(a.get("neural_pass_type") or "depth").lower()
        vid_in = str(a.get("video_path") or "shot_plate.mp4")
        if npt == "matte":
            return build_birefnet_sam2_matte_workflow(vid_in, subject_prompt=str(a.get("brief") or "foreground human speaker"), fps=int(a.get("fps", 24)))
        if npt == "lipsync":
            return build_latentsync_s2v_lipsync_workflow(vid_in, str(a.get("audio_path") or "dialogue_48k.wav"))
        if npt == "camera_ctrl":
            return build_wan22_camera_control_workflow(vid_in, str(a.get("brief") or "Controlled cinema dolly"), camera_pose=str(a.get("camera_pose") or "dolly_in"), fps=int(a.get("fps", 24)))
        return build_depth_anything_video_workflow(vid_in, vram_gb=12, fps=int(a.get("fps", 24)))
    return compile_blender_25d_multiplane_and_cutout_rig_py(
        duration_s=float(a.get("duration_s", 5.0)),
        fps=int(a.get("fps", 30)),
        aspect_ratio=aspect,
    )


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
