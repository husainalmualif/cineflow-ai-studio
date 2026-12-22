#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v11.0.0 — Flow Music (flowmusic.app), Google AI Studio (aistudio.google.com),
and Zero-Collision Multi-Plugin Ecosystem Orchestration Hub.

Provides deterministic, executable compilers and auditors for:
1. `build_flowmusic_prompt`: Original songs, instrumental vocal-pocket beds, BPM-locked montage
   tracks, and Gemini ProducerAI conversational refinements for https://www.flowmusic.app/.
2. `build_aistudio_workflow`: Single/multi-speaker Gemini TTS voiceovers (with CineFlow Dual
   Arabic Dialect vocalization), multimodal video/audio analysis, and Imagen/Veo/Lyria workflows
   for https://aistudio.google.com/.
3. `route_to_installed_plugin`: Zero-collision orchestration across the 7 installed Antigravity
   video/motion plugins without duplicating skill definitions.
4. `audit_skill_ecosystem_collisions`: Scans global skills & plugins roots to guarantee zero
   conflicting active skill `name:` declarations and zero stale nested `.agents/` duplicates.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arabic_helpers import auto_vocalize_arabic_for_tts  # noqa: E402
from governance_and_omni import sanitize_flow_video_prompt  # noqa: E402
from studio_config import (  # noqa: E402
    DUAL_LOUDNESS_TARGETS,
    EXTERNAL_MCP_SERVERS_ECOSYSTEM,
    FLOWMUSIC_APP_URL,
    GOOGLE_AI_STUDIO_URL,
    GOOGLE_FLOW_STUDIO_URL,
    INSTALLED_PLUGIN_ECOSYSTEM_MAP,
    MIN_DIACRITIC_RATIO,
    SIDECHAIN_DUCKING_DB,
    STANDALONE_ECOSYSTEM_SKILLS_MAP,
)

VALID_FLOWMUSIC_MODES = {
    "instrumental_bed",
    "vocal_song",
    "beat_montage_track",
    "remix_extend",
}

VALID_AISTUDIO_MODES = {
    "tts_single",
    "tts_multispeaker",
    "multimodal_video_analysis",
    "forensic_video_qa",
    "imagen_keyframe",
    "veo_prototype",
    "lyria_sketch",
    "genie_4_world",
    "script_json_studio",
}

VALID_GOOGLE_FLOW_MODES = {
    "flow-text-to-image",
    "flow-image-to-image",
    "flow-text-to-video",
    "flow-frame-to-video",
    "flow-ingredients-to-video",
    "flow-extend-video",
}

VALID_GOOGLE_FLOW_MODELS = {
    "nano-banana-3",
    "nano-banana-2.1",
    "nano-banana-pro",
    "nano-banana-2",
    "nano-banana-2-lite",
    "omni-flash",
    "veo-3.1-lite",
    "veo-3.1-fast",
    "veo-3.1-quality",
}

_TAA_MARBUTA_PAUSE_RE = re.compile(r"ة(?=$|[\s،,.!؟؛:\-–—])")
_ARABIC_BASE_LETTER_RE = re.compile(r"[\u0621-\u063A\u0641-\u064A]")
_ARABIC_DIACRITIC_SET = set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670")


def _compute_diacritic_ratio(text: str) -> float:
    """Return fraction of Arabic base letters phonetically vocalized (explicit harakat + natural madd/AL when vocalized)."""
    base_count = 0
    explicit_marked = 0
    natural_unmarked = 0
    text_len = len(text)
    for idx, char in enumerate(text):
        if _ARABIC_BASE_LETTER_RE.match(char):
            base_count += 1
            next_idx = idx + 1
            has_mark = False
            while next_idx < text_len and text[next_idx] in _ARABIC_DIACRITIC_SET:
                has_mark = True
                next_idx += 1
            if has_mark:
                explicit_marked += 1
            else:
                prev_ch = text[idx - 1] if idx > 0 else ""
                is_madd = (
                    (char in ("ا", "ى") and prev_ch == "\u064E")
                    or (char == "و" and prev_ch == "\u064F")
                    or (char in ("ي", "ى") and prev_ch == "\u0650")
                )
                is_al_wasl = (
                    char == "ا"
                    and (idx + 1) < text_len
                    and text[idx + 1] == "ل"
                    and (
                        idx == 0
                        or prev_ch.isspace()
                        or prev_ch in ("\u064E", "\u0650")
                        and idx >= 2
                        and text[idx - 2] in ("ب", "ل", "ف", "و", "ك")
                    )
                )
                if is_madd or is_al_wasl:
                    natural_unmarked += 1
    if not base_count:
        return 1.0
    accounted = (explicit_marked + natural_unmarked) if explicit_marked > 0 else 0
    return min(1.0, accounted / float(base_count))


def _prepare_pause_safe_arabic_tts(text: str) -> str:
    """Apply CineFlow pause-final taa-marbuta softening (`ة -> هْ`) for external neural TTS."""
    return _TAA_MARBUTA_PAUSE_RE.sub("هْ", text.strip())


def build_flowmusic_prompt(
    brief: str,
    *,
    mode: str = "instrumental_bed",
    genre: str = "cinematic electronic",
    mood: str = "uplifting, high-energy, polished",
    bpm: int = 120,
    duration_s: int = 60,
    key_signature: str = "D minor",
    language: str = "ar",
    custom_lyrics: Optional[str] = None,
    has_voiceover: bool = True,
    instruments: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Compile a production-ready soundtrack/song brief for https://www.flowmusic.app/.

    Enforces:
    - Open mid-range vocal pocket (800-3500 Hz) whenever `has_voiceover=True` or `mode='instrumental_bed'`.
    - Explicit BPM & drop markers when `mode='beat_montage_track'` so `beat_grid.py` locks cleanly.
    - Structured `[Verse]/[Chorus]/[Drop]/[Outro]` scaffolding when `mode='vocal_song'`.
    - Conversational Gemini ProducerAI refinement prompts + stem separation + loudness handoff.
    """
    norm_mode = str(mode).strip().lower()
    if norm_mode not in VALID_FLOWMUSIC_MODES:
        raise ValueError(
            f"Unsupported Flow Music mode '{mode}'. Must be one of {sorted(VALID_FLOWMUSIC_MODES)}."
        )
    if not brief or not str(brief).strip():
        raise ValueError("brief must be a non-empty description of the video or musical goal.")
    if bpm < 50 or bpm > 200:
        raise ValueError("bpm must be between 50 and 200.")

    inst_list = instruments or (
        ["warm sub-bass", "crisp percussion", "ambient synth pads", "subtle plucked oud"]
        if "ar" in language.lower()
        else ["punchy sub-bass", "tight drums", "atmospheric pads", "cinematic strings"]
    )
    inst_str = ", ".join(inst_list)
    vocal_pocket_safe = bool(has_voiceover or norm_mode == "instrumental_bed")

    if norm_mode == "instrumental_bed":
        prompt_en = (
            f"Instrumental only, no vocals. {genre} soundtrack for: {brief.strip()}. "
            f"Mood: {mood}. Tempo: {bpm} BPM in {key_signature}. "
            f"Instrumentation: {inst_str}. No lead vocalists, no spoken words. "
            f"Keep the mid-range (800Hz-3.5kHz) spacious and uncluttered for clear voiceover narration, "
            f"with a clean rhythmic pulse and a resolved final downbeat at {duration_s}s."
        )
        lyrics_block = ""
    elif norm_mode == "beat_montage_track":
        prompt_en = (
            f"Instrumental only, no vocals. High-energy {genre} beat-synced montage track for: {brief.strip()}. "
            f"Strict steady {bpm} BPM in {key_signature}, mood: {mood}. "
            f"Structure: 3-second anticipation intro with rising tension leading into a heavy bass drop at 0:03, "
            f"driving rhythmic groove with crisp snares and kick transients through the body, "
            f"brief melodic breakdown before the final climax drop, and a tight hard-stop downbeat at {duration_s}s. "
            f"Instrumentation: {inst_str}."
        )
        lyrics_block = ""
    elif norm_mode == "vocal_song":
        lang_label = "Arabic" if language.lower().startswith("ar") else language
        prompt_en = (
            f"Full-length original {lang_label} {genre} song for: {brief.strip()}. "
            f"Mood: {mood}. Tempo: {bpm} BPM in {key_signature}. "
            f"Expressive lead vocals with clear diction and memorable hook chorus, backed by {inst_str}. "
            f"Polished studio mix with clean intro and crisp resolved ending."
        )
        lyrics_block = (
            custom_lyrics.strip()
            if custom_lyrics and custom_lyrics.strip()
            else (
                "[Intro - Instrumental Hook]\n"
                "[Verse 1]\n"
                "(أضف أبيات المقطع الأول هنا)\n"
                "[Pre-Chorus - Rising Energy]\n"
                "[Chorus - Catchy Hook]\n"
                "(أضف اللازمة الرئيسية هنا)\n"
                "[Outro - Clean Resolved Beat]"
            )
        )
    else:  # remix_extend
        prompt_en = (
            f"Conversational ProducerAI remix/extension for: {brief.strip()}. "
            f"Keep the core harmonic progression in {key_signature} at {bpm} BPM, "
            f"refine the arrangement with {inst_str}, enhance low-end clarity, and align energy build to {duration_s}s."
        )
        lyrics_block = (custom_lyrics or "").strip()

    target_lufs = (
        DUAL_LOUDNESS_TARGETS["own_human_voice_lufs"]
        if vocal_pocket_safe and norm_mode == "instrumental_bed"
        else DUAL_LOUDNESS_TARGETS["ai_tts_and_commercial_lufs"]
    )
    producer_edits = [
        "Make the kick and sub-bass drop punchier at the chorus while keeping the tempo locked.",
        "Remove the lead synth/melody across the entire track while keeping bass, pads, and drums unchanged to open the 1kHz-3.5kHz vocal pocket.",
        "Separate vocal and instrumental stems (or export 48kHz WAV) if layering under spoken dialogue.",
    ]

    return {
        "platform": "Google Labs Flow Music",
        "platform_url": FLOWMUSIC_APP_URL,
        "engine_family": "Google Lyria 4 (48kHz) + Gemini ProducerAI",
        "model_id": "lyria-4",
        "sample_rate_hz": 48000,
        "max_duration_s": 307,
        "api_endpoint": "POST https://generativelanguage.googleapis.com/v1beta/interactions",
        "mode": norm_mode,
        "bpm": bpm,
        "key_signature": key_signature,
        "target_duration_s": duration_s,
        "vocal_pocket_safe": vocal_pocket_safe,
        "prompt_en": prompt_en,
        "lyrics_block": lyrics_block,
        "producer_ai_followup_edits": producer_edits,
        "stem_separation_recommended": norm_mode == "vocal_song" and has_voiceover,
        "workflow_steps": [
            f"1. Open {FLOWMUSIC_APP_URL} and sign in with your Google account.",
            "2. Paste `prompt_en` (and `lyrics_block` if generating a vocal song) to generate candidates.",
            "3. Iterate via Gemini ProducerAI chat (swap instruments, tighten drop, adjust mood/length).",
            "4. Export WAV/MP3 (and extract Vocal/Instrumental stems if layering under speech).",
            f"5. Run `python scripts/beat_grid.py --bpm {bpm} --fps 60 --duration {duration_s}` to verify real beats.",
            f"6. Duck music by {SIDECHAIN_DUCKING_DB} dB under narration and master to {target_lufs} LUFS.",
        ],
        "post_production_handoff": {
            "target_lufs": target_lufs,
            "sidechain_ducking_db": SIDECHAIN_DUCKING_DB if has_voiceover else 0.0,
            "beat_grid_command": f"python scripts/beat_grid.py --bpm {bpm} --time-signature 4/4 --fps 60 --duration {duration_s}",
            "ffmpeg_normalize_cmd": (
                f"ffmpeg -y -i flowmusic_export.wav -ar 48000 -ac 2 "
                f"-af \"loudnorm=I={target_lufs}:TP=-1.5:LRA=8:linear=true\" music_master_48k.wav"
            ),
        },
        "rights_verification_note": (
            "Verify commercial usage rights tier in Flow Music before paid advertising or commercial distribution."
        ),
    }


def build_aistudio_workflow(
    task_mode: str,
    prompt_or_script: str,
    *,
    language: str = "ar",
    dialect: str = "Gulf Arabic",
    voice_style: str = "warm, confident, broadcast-clear narrator",
    speakers: Optional[List[Dict[str, str]]] = None,
    media_input_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Build an executable workflow & prompt contract for https://aistudio.google.com/.

    Covers:
    - `tts_single` & `tts_multispeaker`: Gemini Flash TTS Speech Playground with Arabic vocalization
      ratio checking (`>= 0.75` floor), pause-final `ة -> هْ` softening, and 48kHz `-14.0 LUFS` mastering.
    - `multimodal_video_analysis`: Video/audio inspection for beat, hook, pacing, and transcript extraction.
    - `imagen_keyframe`, `veo_prototype`, `lyria_sketch`, `script_json_studio`: Media & script prototyping.
    """
    norm_mode = str(task_mode).strip().lower()
    if norm_mode not in VALID_AISTUDIO_MODES:
        raise ValueError(
            f"Unsupported Google AI Studio mode '{task_mode}'. Must be one of {sorted(VALID_AISTUDIO_MODES)}."
        )
    if not prompt_or_script or not str(prompt_or_script).strip():
        raise ValueError("prompt_or_script must be non-empty.")

    raw_text = prompt_or_script.strip()
    is_arabic = language.lower().startswith("ar") or bool(re.search(r"[\u0600-\u06FF]", raw_text))
    result: Dict[str, Any] = {
        "platform": "Google AI Studio",
        "platform_url": GOOGLE_AI_STUDIO_URL,
        "task_mode": norm_mode,
        "language": "ar" if is_arabic else language,
        "api_cli_bridge": "Available via `gemini-api` plugin (`GEMINI_API_KEY`) or directly in browser at https://aistudio.google.com/",
    }

    if norm_mode in ("tts_single", "tts_multispeaker"):
        tts_text = _prepare_pause_safe_arabic_tts(raw_text) if is_arabic else raw_text
        diacritic_ratio = round(_compute_diacritic_ratio(tts_text), 3) if is_arabic else 1.0
        auto_vocalized = _prepare_pause_safe_arabic_tts(auto_vocalize_arabic_for_tts(raw_text)) if is_arabic else raw_text
        needs_more_vocalization = bool(is_arabic and diacritic_ratio < MIN_DIACRITIC_RATIO)
        speaker_map = speakers or (
            [
                {"alias": "Speaker 1", "role": "Host / Narrator", "style": voice_style},
                {"alias": "Speaker 2", "role": "Guest / Co-Host", "style": "conversational, natural, engaged"},
            ]
            if norm_mode == "tts_multispeaker"
            else [{"alias": "Speaker 1", "role": "Primary Voiceover", "style": voice_style}]
        )
        style_instructions = (
            f"Deliver in {dialect} ({'Arabic' if is_arabic else language}). "
            f"Tone & pacing: {voice_style}. Maintain natural breath pauses, crisp consonant clarity, "
            f"and broadcast-ready emotional phrasing without robotic rushing."
        )
        result.update(
            {
                "recommended_surface": "Speech / TTS Playground — Gemini 3.8 Flash TTS (/generate-speech, 40 vocal tags, 2,000+ voices)",
                "display_text": raw_text,
                "tts_text": tts_text,
                "auto_vocalized_tts_text": auto_vocalized,
                "arabic_diacritic_ratio": diacritic_ratio,
                "vocalization_floor": MIN_DIACRITIC_RATIO,
                "vocalization_warning": (
                    f"Arabic diacritic ratio is {diacritic_ratio} (< {MIN_DIACRITIC_RATIO}); "
                    "add full harakat before external TTS synthesis for zero mispronunciation."
                    if needs_more_vocalization
                    else None
                ),
                "style_instructions": style_instructions,
                "supported_inline_vocal_tags": ["<gasp>", "<sigh>", "<chuckle>", "<phew>", "<short pause>", "<whisper>"],
                "speakers": speaker_map,
                "steps": [
                    f"1. Open {GOOGLE_AI_STUDIO_URL}generate-speech and select Gemini 3.8 Flash TTS.",
                    f"2. Choose {'Multi-speaker (+ Add speech block)' if norm_mode == 'tts_multispeaker' else 'Single-speaker'} mode (note: steer Arabic dialect via Style/Voice Design since dropdown has no Arabic filter chip).",
                    "3. Paste `style_instructions` into the Style / Director prompt field and map `speakers`.",
                    "4. Paste `tts_text` (keep `display_text` separate for clean RTL subtitles) and click Run.",
                    "5. Download the WAV/PCM export and conform to 48kHz stereo at -14.0 LUFS (-1.5 dBTP).",
                ],
                "ffmpeg_master_cmd": (
                    "ffmpeg -y -i aistudio_vo.wav -ar 48000 -ac 2 "
                    "-af \"highpass=f=80,loudnorm=I=-14.0:TP=-1.5:LRA=7:linear=true\" vo_master_48k.wav"
                ),
            }
        )
    elif norm_mode == "forensic_video_qa":
        result.update(
            {
                "recommended_surface": "Forensic QA Trinity — Gemini Decision 1 + Gemini Transcribe 1 + Gemini Robotics-ER 2 Preview",
                "media_input_path": media_input_path or "<attach_rendered_master_mp4>",
                "forensic_models": {
                    "physical_prop_and_flame_audit": "gemini-robotics-er-2-preview",
                    "dialect_and_syllable_entanglement_audit": "gemini-transcribe-1",
                    "binary_pass_fail_rubric_judge": "gemini-decision-1",
                },
                "forensic_rubric_prompt": (
                    f"Forensically audit the attached video against every requirement in: {raw_text}. "
                    "1) Verify hand-to-prop finger grip contact (no floating lids/glasses) and emitter state transitions "
                    "(e.g. gas stove flame 100% extinguished when knob is turned off). "
                    "2) Transcribe every spoken Arabic word with timestamps, flagging any dropped clauses, MSA drift, "
                    "or tangled/rushed syllables. "
                    "3) Return strict JSON {passed: bool, physical_defects: [], audio_dialect_defects: [], fix_plan: str}."
                ),
                "steps": [
                    f"1. Upload `{media_input_path or 'rendered_clip.mp4'}` at full resolution to {GOOGLE_AI_STUDIO_URL}.",
                    "2. Run `gemini-robotics-er-2-preview` on Start/Mid/End action frames to verify finger grips & prop states.",
                    "3. Run `gemini-transcribe-1` on the audio track to verify 100% verbatim dialect words & clean pacing.",
                    "4. Gate final delivery through `gemini-decision-1` (`passed: true` required before shipping).",
                ],
            }
        )
    elif norm_mode == "multimodal_video_analysis":
        result.update(
            {
                "recommended_surface": "Chat / Multimodal Playground (Gemini 2.5 Pro / Flash + Gemini Transcribe 1)",
                "media_input_path": media_input_path or "<attach_raw_video_or_audio_file>",
                "analysis_prompt": (
                    f"Analyze the attached media for: {raw_text}. "
                    "Return a JSON table with exact [start_s, end_s] timestamps, shot scale (WIDE/MEDIUM/CU), "
                    "camera movement direction, lighting/focus quality (1-10), spoken transcript, and recommended hook/cut points."
                ),
                "steps": [
                    f"1. Open {GOOGLE_AI_STUDIO_URL} and attach `{media_input_path or 'your raw video/audio'}`.",
                    "2. Paste `analysis_prompt` with JSON Structured Output enabled.",
                    "3. Feed the verified timestamps into `cineflow_compiler.py` or `beat_grid.py`.",
                ],
            }
        )
    else:
        surface_map = {
            "imagen_keyframe": "Images Playground — Nano Banana 3 (1K/2K/4K/8K, Background: Transparent RGBA + Acetate layer splitter)",
            "veo_prototype": "Video Playground — Gemini Omni 1.2 Flash (360p/720p/1080p/4K up to 15s 24fps)",
            "lyria_sketch": "Music Playground — Lyria 4 (lyria-4, 48kHz WAV/MP3 up to 5m/307s, single-stem midrange carve & section inpaint/outpaint via v1beta/interactions; lyria-3.5 for image inputs)",
            "genie_4_world": "3D World Playground — Genie 4 real-time interactive 3D world & camera blocking scout",
            "script_json_studio": "Structured Output Playground — Gemini 2.5 Pro / Gemini Decision 1 Script & Blueprint JSON",
        }
        result.update(
            {
                "recommended_surface": surface_map[norm_mode],
                "prompt": raw_text,
                "steps": [
                    f"1. Open {GOOGLE_AI_STUDIO_URL} and select `{surface_map[norm_mode]}`.",
                    "2. Run the prompt, verify visual/phonetic continuity, and proceed into Google Flow production (reserve GATE 2 prompts strictly for bulk sweeps > 15 paid clips).",
                    "3. Save approved assets into the project folder and validate via `lint_package.py`.",
                ],
            }
        )

    return result


def build_google_flow_generation_plan(
    prompt: str,
    *,
    mode: str = "flow-text-to-video",
    model: str = "omni-flash",
    aspect_ratio: str = "9:16",
    duration_s: int = 5,
    reference_images: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Compile a borderless-sanitized generation contract for https://flow.google.com/ & flow-connector MCP."""
    norm_mode = str(mode).strip().lower()
    if norm_mode not in VALID_GOOGLE_FLOW_MODES:
        raise ValueError(f"Unsupported Google Flow mode '{mode}'. Choose from {sorted(VALID_GOOGLE_FLOW_MODES)}.")
    norm_model = str(model).strip().lower()
    if norm_model not in VALID_GOOGLE_FLOW_MODELS:
        raise ValueError(f"Unsupported Google Flow model '{model}'. Choose from {sorted(VALID_GOOGLE_FLOW_MODELS)}.")
    if not prompt or not str(prompt).strip():
        raise ValueError("prompt must be non-empty.")
    if aspect_ratio not in {"9:16", "16:9", "1:1", "4:5", "3:4", "4:3"}:
        raise ValueError(f"Unsupported aspect_ratio '{aspect_ratio}'.")

    sanitized_res = sanitize_flow_video_prompt(str(prompt).strip())
    clean_prompt = sanitized_res["sanitized_prompt"]
    is_image = norm_mode in {"flow-text-to-image", "flow-image-to-image"}
    effective_model = "nano-banana-3" if (is_image and not norm_model.startswith("nano-banana")) else norm_model
    deprecation_warning = (
        "Nano Banana Pro is marked 'Leaving Dec 22' on flow.google.com; prefer 'nano-banana-3' (1K/2K/4K + RGBA transparency)."
        if effective_model == "nano-banana-pro"
        else None
    )
    clamped_dur = max(3, min(15, int(duration_s)))
    mcp_dur = str(min(10, max(4, ((clamped_dur + 1) // 2) * 2)))

    if is_image:
        est_credits = 0
    elif effective_model == "omni-flash":
        est_credits = clamped_dur if clamped_dur <= 10 else (10 + (clamped_dur - 10) * 2)
    elif effective_model == "veo-3.1-lite":
        est_credits = 5
    elif effective_model == "veo-3.1-fast":
        est_credits = clamped_dur * 3
    else:
        est_credits = clamped_dur * 10

    refs = list(reference_images or [])
    mcp_args: Dict[str, Any] = {
        "mode": norm_mode,
        "prompt": clean_prompt,
        "image_model": effective_model,
        "aspect_ratio": aspect_ratio if aspect_ratio != "4:5" else "3:4",
    }
    if not is_image:
        mcp_args["duration"] = mcp_dur
    if refs:
        mcp_args["image_paths"] = refs

    return {
        "platform": "Google Flow",
        "platform_url": GOOGLE_FLOW_STUDIO_URL,
        "mode": norm_mode,
        "model": effective_model,
        "is_image_plate": is_image,
        "aspect_ratio": aspect_ratio,
        "duration_s": 0 if is_image else clamped_dur,
        "estimated_flow_credits": est_credits,
        "upscale_720p_from_360p_credits": 0 if is_image else 2,
        "deprecation_warning": deprecation_warning,
        "preflight_gate_reminder": "Run `python scripts/lint_package.py shot-feasibility` BEFORE spending credits whenever dialogue or >2 prop actions are present.",
        "sanitized_prompt": clean_prompt,
        "applied_fixes": sanitized_res["applied_fixes"],
        "flow_connector_mcp_call": {
            "server": "flow-connector",
            "status_precheck_tool": "flow_status",
            "generate_tool": "flow_generate",
            "arguments": mcp_args,
            "poll_tool": "flow_get_job",
        },
        "browser_fallback_steps": [
            f"1. Open {GOOGLE_FLOW_STUDIO_URL} in the authenticated browser session.",
            f"2. Switch aspect ratio to {aspect_ratio} ({'Portrait' if aspect_ratio == '9:16' else 'Landscape'}) and select {'Images (Nano Banana)' if is_image else f'Videos ({effective_model})'}.",
            "3. Submit `sanitized_prompt` (attaching `reference_images` if using Frame/Ingredients mode).",
            "4. Download the generated asset at original resolution (2K image or 720p/1080p MP4) for local 60fps compositing.",
        ],
    }


def route_to_installed_plugin(
    intent_text: str,
    *,
    needs_visual_gen: bool = False,
    needs_music: bool = False,
    needs_voiceover: bool = False,
) -> Dict[str, Any]:
    """Zero-collision orchestrator routing a user brief to exact installed plugins & skills.

    Never duplicates skill content: delegates cleanly by exact plugin & skill identifier,
    attaching Flow Music (flowmusic.app) and Google AI Studio (aistudio.google.com) whenever
    soundtracks/songs or expressive TTS/multimodal tools are needed.
    """
    text = str(intent_text or "").strip().lower()
    selected: List[Dict[str, Any]] = []

    def _add(plugin_key: str, skills: List[str], reason: str) -> None:
        if any(item["plugin"] == plugin_key for item in selected):
            return
        meta = INSTALLED_PLUGIN_ECOSYSTEM_MAP[plugin_key]
        selected.append(
            {
                "plugin": plugin_key,
                "display_name": meta["display_name"],
                "skills": skills,
                "reason": reason,
            }
        )

    standalone_engines: List[Dict[str, str]] = []

    def _add_native(engine_id: str, cli_cmd: str, reference_doc: str) -> None:
        if any(item["engine_id"] == engine_id for item in standalone_engines):
            return
        standalone_engines.append(
            {
                "engine_id": engine_id,
                "cli_command": cli_cmd,
                "reference_manual": reference_doc,
            }
        )

    # 0. Academic, School, University, Graduation/Capstone, Thesis, Research, Whiteboard & STEM Formula Explainers
    ecosystem_skills: List[Dict[str, Any]] = []

    # 00. Omni-Input & Raw-Footage Human-Editor Montage Director (route_19_omni_footage_montage)
    footage_intent_phrases = (
        "raw footage",
        "footage folder",
        "street interview",
        "event recap",
        "event coverage",
        "random clips",
        "omni montage",
        "مقابلة شارع",
        "تغطية فعالية",
        "فعالية",
        "مقاطع عشوائية",
        "مقاطع عشاوئيه",
        "مقاطع فيديو",
        "فلوجر",
        "فلوج",
        "مونتاج متكامل",
        "ستيكرات",
        "قصة وكلام مكتوب",
    )
    if any(k in text for k in footage_intent_phrases):
        _add_native(
            "footage_montage_director",
            "python scripts/lint_package.py omni-montage-render --input-dir <raw_folder> --profile auto --format 9:16 --out-dir <out>",
            "references/23-omni-footage-montage-stickers-rhythm-and-trinity-gap-director.md",
        )

    # 0a. Existing-Audio-to-Video Director (route_18_audio_to_video_director) — precedes music-gen / song2mv / podcast-video
    audio_ext_hit = bool(re.search(r"\.(?:wav|mp3|m4a|flac)\b", text))
    audio_intent_phrases = (
        "audio to video",
        "audio-to-video",
        "from this audio",
        "audio file",
        "ملف صوتي",
        "صوت إلى فيديو",
        "صوت الى فيديو",
        "تحليل صوت",
        "لطمية",
        "لطميه",
        "أنشودة",
        "انشودة",
        "أنشوده",
        "انشوده",
        "خطبة",
        "خطبه",
        "تواشيح",
        "نعي",
    )
    is_audio_to_video = audio_ext_hit or any(k in text for k in audio_intent_phrases)
    if is_audio_to_video:
        a2v_meta = STANDALONE_ECOSYSTEM_SKILLS_MAP["audio-to-video-director"]
        ecosystem_skills.append(
            {
                "skill": "audio-to-video-director",
                "display_name": a2v_meta["display_name"],
                "pipeline_route": "route_18_audio_to_video_director",
                "genres": list(a2v_meta["genres"]),
                "formats": list(a2v_meta["formats"]),
                "cli_command": "python ecosystem/audio-to-video-director/scripts/audio_to_video_engine.py render",
                "reason": "Existing audio (.wav/.mp3/.m4a/.flac) FFmpeg/Python DSP study, 7-genre classification & unwarped-audio 16:9/9:16 cinematic montage",
            }
        )
        _add_native(
            "audio_to_video_engine",
            "python scripts/lint_package.py audio-to-video <audio_path> --formats 9:16",
            "references/21-audio-to-video-director-and-dsp-engine.md",
        )

    academic_keywords = (
        "academic", "school", "university", "graduation", "capstone", "thesis", "research",
        "whiteboard", "diagram", "formula", "stem", "mayer", "classroom",
        "تخرج", "جامع", "مدرس", "بحث علمي", "ورقة بحث", "ورقة علمية", "معادلة", "سبورة", "مخطط", "مشروع طالب",
    )
    is_academic = any(k in text for k in academic_keywords)
    if is_academic:
        acad_meta = STANDALONE_ECOSYSTEM_SKILLS_MAP["academic-project-videos"]
        ecosystem_skills.append(
            {
                "skill": "academic-project-videos",
                "display_name": acad_meta["display_name"],
                "pipeline_route": "route_17_academic_project_video",
                "delegated_skills": list(acad_meta["delegated_skills"]),
                "cli_command": "python ecosystem/academic-project-videos/scripts/academic_video_engine.py plan",
                "reason": "School/university presentations, graduation capstones, research explainers & STEM walkthroughs (16:9 & 9:16, vector STEM + Cloud Trinity)",
            }
        )
        _add(
            "openmotion-huashu",
            ["chart-animation", "animated-infographic", "explainer-video"],
            "Academic KPI dashboards, animated charts, and code-drawn explainers",
        )
        _add(
            "openmontage-studio",
            ["manim-composer", "manimce-best-practices", "beautiful-mermaid", "d3-viz"],
            "Deterministic Manim STEM derivations, Mermaid architecture diagrams, and D3 scientific plots",
        )
        _add(
            "vidmoat-editing-craft",
            ["course-editor", "explainer-producer"],
            "Lesson pacing, zoom callouts, and narration-led educational structure",
        )
        _add(
            "cineflow-filmmaker-pack",
            ["frametell-story-pages", "arabic-html-presentation"],
            "Warm-story/chalkboard/whiteboard study pages and RTL Arabic HTML presentations",
        )
        _add(
            "hyperframes",
            ["slideshow", "hyperframes"],
            "HTML presentation slides and deterministic HTML-to-MP4 rendering",
        )
        _add_native(
            "academic_video_engine",
            "python scripts/lint_package.py academic-plan --mode graduation_capstone --format 16:9 --lang ar",
            "references/20-typography-design-schools-and-academic-videos.md",
        )
        _add_native(
            "cognitive_4layer_director",
            "python scripts/lint_package.py director-style-route \"academic research explainer\" --platform 16:9",
            "references/20-typography-design-schools-and-academic-videos.md",
        )

    # 0b. 9-Domain Vertical Metaphor Reels (psychological-metaphor-reels v2.1.0)
    metaphor_keywords = (
        "psychology", "technology", "history", "society", "stories", "economics",
        "science_cosmos", "philosophy_models", "mystery_forensics", "metaphor",
        "safe zone", "علم النفس", "استعارة", "نماذج القرار", "تحقيقات",
    )
    if any(k in text for k in metaphor_keywords):
        pmr_meta = STANDALONE_ECOSYSTEM_SKILLS_MAP["psychological-metaphor-reels"]
        ecosystem_skills.append(
            {
                "skill": "psychological-metaphor-reels",
                "display_name": pmr_meta["display_name"],
                "domains": list(pmr_meta["domains"]),
                "cli_command": "python ecosystem/psychological-metaphor-reels/scripts/reel_engine.py plan",
                "reason": "9-domain vertical 9:16 reels with X=510 safe zones, 104-156px 43-font/29-OFL typography & 98-138 BPM energetic audio",
            }
        )

    # 1. Beat-sync / velocity montage / AMV / Song2MV lyric video / CapCut Reels / Google Flow generation
    _explicit_song2mv_or_flow = any(
        k in text for k in ("song2mv", "lyric", "كاريوكي", "كلمات أغنية", "كلمات اغنية", "capcut", "كاب كات", "flow.google", "توليد فيديو", "توليد صور")
    )
    if (not is_audio_to_video and any(k in text for k in ("beat", "bpm", "velocity", "montage", "amv", "song2mv", "lyric", "capcut", "كاب كات", "flow.google", "توليد فيديو", "توليد صور", "كليب", "كاريوكي", "كلمات أغنية", "إيقاع", "نبض", "مونتاج سريع", "ريل"))) or (is_audio_to_video and _explicit_song2mv_or_flow):
        _add(
            "beat-sync-suite",
            ["beat-sync-edit", "beatsync-engine", "song2mv", "google-flow-studio", "capcut-reels", "ffmpeg-skill", "video-agents-atlas", "audio-ducking"],
            "Beat-locked editing, Google Flow AI shots/plates, Song2MV code-drawn music/lyric videos, CapCut Reels MCP pipeline, local FFmpeg & 890+ effect recipes",
        )
        _add("vidmoat-editing-craft", ["beat-sync", "speed-ramps", "camera-motion", "seamless-loop"], "Craft standards for ramps & loops")
        _add_native(
            "plan_energy_matched_beat_edl",
            "python scripts/lint_package.py plan-beat-edl",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        )
        _add_native(
            "build_speech_ducking_envelope",
            "python scripts/lint_package.py ducking-envelope",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        )

    # 1b. Arabic Motion Graphics, Hojas Studio, Arabic Hooks & 43-Font Typography Vault
    if any(k in text for k in ("عربي", "خط", "خطوط", "موشن", "هوجاس", "hojas", "الدحيح", "ورق متحرك", "رقعة", "نسخ", "ليون", "تأسيس", "زنبرك", "تراث", "خليجي", "arabic")):
        _add(
            "arabic-creator-motion",
            ["arabic-motion-graphics", "hojas-studio", "arabic-typography-fonts", "arabic-hooks-library", "arabic-content-producer", "arabic-culture-guide"],
            "Arabic RTL code motion, Hojas Studio 4.70 timeline, Arabic hooks & 43-font (29 OFL + 14 local) Arabic Studio Vault",
        )
        _add_native(
            "select_arabic_font_pairing",
            "python scripts/lint_package.py font-pairing",
            "references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md",
        )

    # 1c. Depth-Composited Talking-Head Reels (3D Orbit, Behind-the-Person, Shape-Shift, Trial Reels, Ranking)
    if any(k in text for k in ("orbit", "خلف المتحدث", "خلف الرأس", "behind", "shape-shift", "trial", "تجربة", "ranking", "تصنيف", "tier", "picture-stack", "tenfold")):
        _add(
            "claude-editing-reels",
            ["orbit-reel", "behind-the-person", "shape-shift", "trial-reels", "ranking-list", "picture-stack", "tenfold-reel-edit"],
            "3D Orbit cards, Behind-the-Person depth cutout titles, Shape-Shift match cuts & 3x Trial Reels",
        )
        _add_native(
            "plan_depth_composited_reel_or_mv",
            "python scripts/lint_package.py depth-reel-plan",
            "references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md",
        )

    # 1d. Huashu Launch Films, OpenMotion 104 Style Recipes, Animated Charts & Infographics
    if any(k in text for k in ("launch", "إطلاق", "huashu", "openmotion", "chart", "رسم بياني", "إنفوجرافيك", "infographic", "lower-third", "repo")):
        _add(
            "openmotion-huashu",
            ["huashu-motion", "openmotion-director", "openmotion-template-to-video", "animated-infographic", "chart-animation", "repo-launch-video", "lower-thirds"],
            "Huashu commercial launch films, OpenMotion 104 recipes & animated charts/infographics",
        )
        _add_native(
            "plan_depth_composited_reel_or_mv",
            "python scripts/lint_package.py depth-reel-plan --mode huashu_launch_film",
            "references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md",
        )

    # 2. Arabic talking-head, product review, multicam podcast, thumbnails, ink machine explainer
    _explicit_talking_cam = any(
        k in text for k in ("أمام الكاميرا", "متحدث للكاميرا", "talking head", "talking-head", "podcast-video", "review-video", "thumbnail-video", "كاميرا", "شعر")
    )
    if (not is_audio_to_video and any(k in text for k in ("كلام", "متحدث", "talking", "سكتات", "كابشن", "إعلان", "شعر", "منتج", "مراجعة", "بودكاست", "كفر", "ثمبنيل", "اشرح لي"))) or (is_audio_to_video and _explicit_talking_cam):
        _add(
            "video-ad-editor",
            ["video-ad-editor", "montage-video", "motion-video", "podcast-video", "review-video", "thumbnail-video"],
            "Arabic 9:16 Reels, BiRefNet soft hair cutout, captions, product reviews & 3D explainers",
        )
        _add_native(
            "audit_mobile_caption_styling",
            "python scripts/lint_package.py caption-audit",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        )
        _add_native(
            "arabic_visual_polish_and_review_council",
            "python scripts/lint_package.py craft-council --specialist arabic_visual_polish",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        )

    # 3. B Studio live desktop timeline editing
    if any(k in text for k in ("b studio", "b-studio", "استوديو المونتاج", "تايم لاين", "timeline")):
        _add("b-studio", ["edit-studio", "studio-chat", "video-edit"], "B Studio desktop NLE live timeline control")
        _add_native(
            "bstudio_preflight_and_browser_nle",
            "python scripts/lint_package.py preflight-audit",
            "references/b-studio-and-video-edit-mastery.md",
        )

    # 4. HyperFrames HTML/GSAP motion, Reverse-Any-Video, Figma-to-Video, Slideshow
    if any(k in text for k in ("hyperframes", "seam", "cut-the-curve", "reverse", "فكك الفيديو", "قلد", "figma", "فيجما", "slideshow", "عرض تقديمي", "launch video")):
        _add(
            "hyperframes",
            ["hyperframes", "motion-doctrine", "cut-the-curve", "seam-craft", "reverse-any-video", "figma"],
            "Official HyperFrames motion doctrine, velocity seams & video recreation",
        )
        _add_native(
            "hyperframes_5_velocity_seams",
            "python scripts/lint_package.py craft-council --specialist hyperframes_5_seams",
            "references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md",
        )

    # 5. Creator workflow: Vox collage, clone creator style, YouTube dual-rush, clips, outliers, publish
    if any(k in text for k in ("vox", "كولاج", "steal", "ستايل", "youtube", "يوتيوب", "clips", "تقطيع", "broll", "insta-audit", "outliers", "publish", "ترجمة صوت", "hook", "هوك")):
        _add(
            "video-agent-skills",
            ["editing", "short-editing", "youtube-editing", "clips", "vox", "steal", "broll", "publish"],
            "Creator short/long-form workflows, Vox paper-collage, style cloning & clipping",
        )
        _add_native(
            "generate_viral_hooks_and_outliers_plan",
            "python scripts/lint_package.py hooks-outliers",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        )

    # 6. 3D Three.js, GSAP, Manim math, Remotion, FFmpeg local ops, Seedance/Kling/ElevenLabs/ComfyUI
    if any(k in text for k in ("threejs", "three.js", "3d", "ثلاثي", "gsap", "manim", "مانيم", "remotion", "ريموشن", "ffmpeg", "seedance", "kling", "comfyui", "ltx", "elevenlabs", "mermaid", "d3", "rig")):
        _add(
            "openmontage-studio",
            ["ffmpeg-video-edit", "openmontage-motion-graphics", "remotion-best-practices", "threejs-world-generation", "gsap-timeline", "manimce-best-practices"],
            "Programmatic 3D/GSAP/Manim/Remotion & non-colliding FFmpeg/AI provider suite",
        )
        _add_native(
            "threejs_gsap_manim_rig_council",
            "python scripts/lint_package.py craft-council --specialist threejs_gsap_manim_rig",
            "references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md",
        )

    # 7. Short-Film Pre-Flight Direction, Storyboard->Frames Continuity, AI Studio Forensic QA, Explainers & Dubbing
    if any(
        k in text
        for k in (
            "فيلم",
            "مشهد",
            "تمثيل",
            "شخصيات",
            "بيكسار",
            "pixar",
            "short film",
            "storyboard",
            "ستوري بورد",
            "حوار",
            "orkas",
            "showtime",
            "brief2mp4",
            "فحص فيديو",
            "forensic",
            "aistudio",
            "ai studio",
            "دبلجة",
            "krillin",
            "عرض عربي",
            "شرائح",
            "انيميشن",
            "كرتون",
        )
    ):
        _add(
            "cineflow-filmmaker-pack",
            [
                "make-the-film",
                "cinematic-film",
                "orkas-video-studio",
                "orkas-video-craft",
                "brief2mp4",
                "showtime-studio",
                "aistudio-media-director",
                "video-director",
                "arabic-video-studio",
                "arabic-html-presentation",
                "krillinai-cli",
            ],
            "Filmmaking pre-flight timing, Start->End Frames continuity, AI Studio forensic QA (Decision 1 / Transcribe 1 / Robotics-ER 2), 82 art forms & dubbing",
        )
        _add_native(
            "audit_generative_shot_feasibility",
            "python scripts/lint_package.py shot-feasibility",
            "references/09-google-flow-agent-scenes-and-tools-mastery.md",
        )

    # Default fallback if brief is broad
    if not selected and not is_audio_to_video:
        _add("video-ad-editor", ["video-ad-editor", "montage-video"], "Default Arabic vertical video suite")
        _add("vidmoat-editing-craft", ["pacing", "colour-grade", "sound-designer"], "Universal editing craft & audio review")
        _add_native(
            "specialist_craft_council_all",
            "python scripts/lint_package.py craft-council --specialist all",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        )

    # Detect Google Flow visual generation (video clips / bridging transitions / images) need automatically
    auto_flow = needs_visual_gen or any(
        k in text for k in ("flow.google", "google flow", "توليد فيديو", "توليد مقاطع", "توليد صور", "لقطات ذكاء", "بوابة", "انتقال مستحيل", "generate video", "generate image", "ai b-roll", "omni 1.2", "nano banana", "veo")
    )
    # Detect music / song generation need automatically (suppressed for existing-audio briefs unless explicitly requested)
    explicit_music_gen_phrases = ("generate music", "flowmusic", "lyria", "توليد موسيقى", "اصنع أغنية", "اصنع اغنية")
    if is_audio_to_video:
        auto_music = needs_music or any(k in text for k in explicit_music_gen_phrases)
    else:
        auto_music = needs_music or any(
            k in text for k in ("موسيقى", "أغنية", "اغنية", "خلفية صوتية", "لحن", "أنشودة", "music", "song", "soundtrack", "bgm", "jingle", "flowmusic")
        )
    # Detect voiceover / AI Studio multimodal need automatically (avoid bare 'صوت' match on existing audio files)
    if is_audio_to_video:
        auto_vo = needs_voiceover or any(
            k in text for k in ("تعليق صوتي", "فويس أوفر", "فويس اوفر", "دبلجة", "voiceover", "tts", "narration", "aistudio", "ai studio", "تحليل فيديو")
        )
    else:
        auto_vo = needs_voiceover or any(
            k in text for k in ("تعليق صوتي", "فويس أوفر", "فويس اوفر", "صوت", "حوار", "دبلجة", "voiceover", "tts", "narration", "aistudio", "ai studio", "تحليل فيديو")
        )

    return {
        "orchestrator": "cineflow-ai-studio",
        "standalone_ready": True,
        "anti_collision_policy": "standalone_native_engines_plus_zero_collision_plugin_delegation",
        "standalone_native_engines": standalone_engines,
        "ecosystem_skills": ecosystem_skills,
        "delegated_plugins": selected,
        "audio_to_video_provider": (
            {
                "enabled": True,
                "skill": "audio-to-video-director",
                "pipeline_route": "route_18_audio_to_video_director",
                "cli_helper": "python scripts/lint_package.py audio-to-video",
                "genres": list(STANDALONE_ECOSYSTEM_SKILLS_MAP["audio-to-video-director"]["genres"]),
                "formats": list(STANDALONE_ECOSYSTEM_SKILLS_MAP["audio-to-video-director"]["formats"]),
            }
            if is_audio_to_video
            else {"enabled": False}
        ),
        "academic_project_provider": (
            {
                "enabled": True,
                "skill": "academic-project-videos",
                "pipeline_route": "route_17_academic_project_video",
                "cli_helper": "python scripts/lint_package.py academic-plan",
                "delegated_13_skills": list(STANDALONE_ECOSYSTEM_SKILLS_MAP["academic-project-videos"]["delegated_skills"]),
            }
            if is_academic
            else {"enabled": False}
        ),
        "visual_generation_provider": (
            {
                "enabled": True,
                "platform": "Google Flow",
                "url": GOOGLE_FLOW_STUDIO_URL,
                "mcp_server": "flow-connector",
                "skill": "google-flow-studio",
                "cli_helper": "python scripts/lint_package.py google-flow-plan",
            }
            if auto_flow
            else {"enabled": False, "url": GOOGLE_FLOW_STUDIO_URL, "mcp_server": "flow-connector"}
        ),
        "music_and_song_provider": (
            {
                "enabled": True,
                "platform": "Google Labs Flow Music",
                "url": FLOWMUSIC_APP_URL,
                "cli_helper": "python scripts/lint_package.py flowmusic-prompt",
                "pipeline_route": "route_15_flowmusic_song_and_score",
            }
            if auto_music
            else {"enabled": False, "url": FLOWMUSIC_APP_URL}
        ),
        "voiceover_and_media_provider": (
            {
                "enabled": True,
                "platform": "Google AI Studio",
                "url": GOOGLE_AI_STUDIO_URL,
                "cli_helper": "python scripts/lint_package.py aistudio-plan",
                "pipeline_route": "route_16_aistudio_voiceover_and_multimodal_studio",
            }
            if auto_vo
            else {"enabled": False, "url": GOOGLE_AI_STUDIO_URL}
        ),
        "renamed_collision_guards": {
            "openmontage-studio:video-edit": "ffmpeg-video-edit (preserves b-studio:video-edit)",
            "claude-editing-reels:video-edit": "tenfold-reel-edit (preserves b-studio:video-edit)",
            "claude-editing-reels:split-screen": "claude-split-screen (preserves vidmoat-editing-craft:split-screen)",
            "arabic-creator-motion:content_studio": "arabic-logo-designer & arabic-podcast-production (clear Arabic namespace)",
            "openmotion-huashu:104_style_recipes": "stored as recipe-catalog/*/RECIPE.md + recipe_index.json (zero prompt bloat & zero collision with superpowers:brainstorming or gsap-*)",
            "openmontage-studio:motion-graphics": "openmontage-motion-graphics (preserves vidmoat-editing-craft:motion-graphics)",
            "openmontage-studio:hyperframes-*": "openmontage-hyperframes-{core,creative,animation,media} (preserves official hyperframes plugin)",
            "openmontage-studio:audio_and_api": "elevenlabs-{agents,music,sound-effects,speech-to-text}, heygen-text-to-speech, openmontage-{lyria-api,gemini-omni}",
            "cineflow-ai-studio:remotion_refs": "cineflow-ref-remotion-* (prevents colliding with openmontage-studio:remotion-best-practices)",
            "cineflow-filmmaker-pack:disambiguations": "orkas-video-studio vs arabic-video-studio, vox-collage-director (preserves video-agent-skills:vox), skipped duplicate explainer-video & huashu-art-motion",
        },
        "mcp_servers_ecosystem": EXTERNAL_MCP_SERVERS_ECOSYSTEM,
    }


_MARKETPLACE_VENDORED_SUBDIRS = {"inactive-skills", "skills-figquery", "domains", "opencode", "node_modules", ".git", "__pycache__"}


def audit_skill_ecosystem_collisions(config_root: Optional[str] = None) -> Dict[str, Any]:
    """Scan global skills (`skills/**/SKILL.md`) and plugins (`plugins/**/SKILL.md`)
    to verify ZERO duplicate skill names (top-level or nested user references) and ZERO stale `.agents/` shadows."""
    base = Path(config_root) if config_root else (Path.home() / ".gemini" / "config")
    active_files: List[Path] = []
    stale_dirs: List[str] = []

    skills_dir = base / "skills"
    if skills_dir.is_dir():
        for child in sorted(skills_dir.iterdir()):
            if child.is_dir():
                if (child / ".agents").exists():
                    stale_dirs.append(str(child / ".agents"))
                for skill_md in sorted(child.rglob("SKILL.md")):
                    if _MARKETPLACE_VENDORED_SUBDIRS.isdisjoint(skill_md.relative_to(child).parts):
                        active_files.append(skill_md)

    plugins_dir = base / "plugins"
    if plugins_dir.is_dir():
        for plugin in sorted(plugins_dir.iterdir()):
            if not plugin.is_dir():
                continue
            for skill_md in sorted(plugin.rglob("SKILL.md")):
                rel_parts = set(skill_md.relative_to(plugin).parts)
                if _MARKETPLACE_VENDORED_SUBDIRS & rel_parts:
                    continue
                active_files.append(skill_md)

    # When auditing the real user config root, also guard against stale scratch/.agents workspace shadows
    if config_root is None:
        scratch_agents = Path.home() / ".gemini" / "antigravity" / "scratch" / ".agents"
        if scratch_agents.exists():
            stale_dirs.append(str(scratch_agents))

    seen: Dict[str, str] = {}
    collisions: List[Dict[str, str]] = []
    missing_names: List[str] = []

    for md_path in active_files:
        content = md_path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"(?m)^name:\s*(.+)$", content)
        if not match:
            missing_names.append(str(md_path))
            continue
        skill_name = match.group(1).strip().strip('"').strip("'")
        if skill_name in seen:
            collisions.append(
                {"name": skill_name, "first": seen[skill_name], "duplicate": str(md_path)}
            )
        else:
            seen[skill_name] = str(md_path)

    return {
        "valid": not collisions and not missing_names and not stale_dirs,
        "config_root": str(base),
        "active_skills_scanned": len(active_files),
        "unique_skill_names": len(seen),
        "collisions": collisions,
        "missing_names": missing_names,
        "stale_nested_dirs": stale_dirs,
    }
