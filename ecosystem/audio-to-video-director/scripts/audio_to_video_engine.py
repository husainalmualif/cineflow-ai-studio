#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Audio-to-Video Director Orchestrator & CLI (`audio_to_video_engine.py`) — v2.0.0.

Pure Python 3.9+ standard library + FFmpeg/FFprobe orchestration connecting:
- R1 (`audio_study.py`): Deep FFmpeg/Python DSP audio study, transcript ingestion & `select_best_audio_window`
- R2 (`genre_director.py`): 7-genre classification, 6 editing styles, 6-stage filmmaking workflow,
  16:9/9:16 montage planning, RTL/BiDi ASS/SRT (`Scheherazade New` & OFL fallbacks), GATE 1B/2
- R3 (`cinematic_montage_engine.py` default `0-credit` / Track A renderer; `procedural_renderer.py`
  strictly for `--fallback-wireframe-only` CI diagnostics):
  * Priority 1: Local `--media-clips` / `--plates-dir`
  * Priority 2: Auto-enabled Headless HTML/SVG/Canvas Cinema Plates (`0` credits)
  * Priority 3: Offline FFmpeg chiaroscuro Cinema Plates (`0` credits)
  * `2x`-oversampled zero-jitter `zoompan`, clamped `xfade`, unified color grade/grain/vignette,
    immutable audio spine + optional `-20dB..-25dB` auto-ducked soundscapes, forensic audit.

CLI Subcommands:
- `study <audio>`
- `select-window <audio> --target-duration <sec>`
- `plan <audio>`
- `render <audio>`
- `estimate-gate2 <audio>`
- `audit <mp4> [--source-audio <audio> | --manifest <render_manifest.json>]`
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_study  # noqa: E402
import cinematic_montage_engine  # noqa: E402
import genre_director  # noqa: E402
import procedural_renderer  # noqa: E402


def _write_json(path: Optional[Union[str, Path]], payload: Dict[str, Any]) -> Optional[str]:
    if not path:
        return None
    out_p = Path(path).expanduser().resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(out_p)


def _normalize_formats(formats: Optional[Sequence[str]]) -> List[str]:
    raw = list(formats or ["9:16"])
    deduped: List[str] = []
    for fmt in raw:
        f = str(fmt).strip()
        if f not in genre_director.VALID_FORMATS:
            raise ValueError(f"Unsupported format {f!r}; expected one of {list(genre_director.VALID_FORMATS)}.")
        if f not in deduped:
            deduped.append(f)
    return deduped or ["9:16"]


def _validate_ducking_db(ducking_db: float) -> float:
    val = float(ducking_db)
    if val < -25.0 or val > -20.0:
        raise ValueError(f"ducking_db must be in [-25.0, -20.0], got {ducking_db!r}")
    return val


def _resolve_target_duration(
    target_duration_s: Optional[float],
    highlight: bool,
) -> Optional[float]:
    if target_duration_s is not None:
        td = float(target_duration_s)
        if td <= 0.0:
            raise ValueError(f"target_duration_s must be > 0, got {target_duration_s!r}")
        return td
    if highlight:
        return 60.0
    return None


_LATMIYA_FORBIDDEN_EN_TOKENS: Tuple[str, ...] = (
    "guitar", "piano", "violin", "oud", "drum", "drums", "sax", "saxophone",
    "trumpet", "flute", "harp", "cello", "synth", "synthesizer", "keyboard",
    "dj", "turntable", "microphone", "band", "orchestra", "instrument",
    "instruments", "daf", "disco", "party", "club", "nightclub", "dance",
    "dancing", "concert", "festival", "rave", "cocktail", "wine", "champagne",
)
_LATMIYA_FORBIDDEN_AR_TOKENS: Tuple[str, ...] = (
    "عود", "جيتار", "بيانو", "كمان", "طبل", "طبول", "دف", "موسيقى",
    "آلة موسيقية", "آلات موسيقية", "حفلة", "رقص", "ديسكو", "مهرجان", "نادي ليلي",
)
_REVERENCE_FORBIDDEN_EN_TOKENS: Tuple[str, ...] = (
    "disco", "party", "club", "nightclub", "dance", "dancing", "concert",
    "rave", "cocktail", "wine", "champagne", "guitar", "piano", "violin",
    "sax", "saxophone", "trumpet", "dj", "turntable", "orchestra",
)
_REVERENCE_FORBIDDEN_AR_TOKENS: Tuple[str, ...] = (
    "حفلة", "رقص", "ديسكو", "جيتار", "بيانو",
)


def _check_reverence_lock_prompt(plan: Dict[str, Any], prompt_txt: str) -> List[str]:
    """Check a custom generative prompt against genre reverence, zero-instrument, and sacred modesty locks."""
    genre = str(plan.get("genre", ""))
    vis_dir = plan.get("visual_directives") or {}
    reverence = bool(plan.get("respectful_reverence_lock", vis_dir.get("respectful_reverence_lock", False)))
    allow_inst = bool(plan.get("allow_instrument_imagery", vis_dir.get("allow_instrument_imagery", True)))

    if genre == "latmiya_hussainiya":
        en_tokens = _LATMIYA_FORBIDDEN_EN_TOKENS
        ar_tokens = _LATMIYA_FORBIDDEN_AR_TOKENS
    elif reverence and not allow_inst:
        en_tokens = _REVERENCE_FORBIDDEN_EN_TOKENS
        ar_tokens = _REVERENCE_FORBIDDEN_AR_TOKENS
    else:
        return []

    low = prompt_txt.lower()
    hits: List[str] = []
    for tok in en_tokens:
        if re.search(rf"(?<!\w){re.escape(tok)}(?!\w)", low):
            hits.append(tok)
    for tok in ar_tokens:
        if tok in prompt_txt:
            hits.append(tok)
    gr_res = genre_director.enforce_sacred_and_cultural_guardrails(
        prompt_txt,
        genre=genre,
        reverence=reverence,
    )
    if not gr_res["passed"]:
        for v in gr_res["violations"]:
            if v not in hits:
                hits.append(v)
    return hits


def _evaluate_gate1b_and_gate2(
    plan: Dict[str, Any],
    *,
    ai_clips: int = 0,
    resolution: str = "720p",
    gate_1b_approved: bool = False,
    gate_2_approved: bool = False,
    ai_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """Evaluate GATE 1B prompt waste/feasibility, reverence lock, and GATE 2 spending locks."""
    gate_report = genre_director.estimate_gate2_ai_clips(
        plan,
        ai_clips=ai_clips,
        resolution=resolution,
        gate_1b_approved=gate_1b_approved,
        gate_2_approved=gate_2_approved,
    )
    for shot in gate_report.get("candidate_shots") or []:
        shot_wl = shot.get("waste_lint") or {}
        shot_feas = shot.get("feasibility") or {}
        shot_valid = bool(
            shot_wl.get("valid", True)
            and shot_feas.get("valid", shot_feas.get("passed", True))
        )
        if not shot_valid:
            shot["gate_1b_passed"] = False
            gate_report["gate_1b_passed"] = False
            gate_report["gate_status"] = "BLOCKED_GATE_1B_FAILED"
            gate_report["allowed"] = False
            gate_report["requires_explicit_user_approval"] = True

    if ai_clips > 0 and ai_prompt and str(ai_prompt).strip():
        prompt_txt = str(ai_prompt).strip()
        waste_lint = genre_director.lint_flow_credit_waste_7_causes(
            prompt_txt,
            duration_s=5.0,
            has_reference_still=True,
        )
        feas = genre_director.audit_generative_shot_feasibility(
            5.0,
            dialogue_turns=[],
            physical_actions=["smooth camera push-in"],
            mode="ingredients",
        )
        feas_ok = bool(feas.get("valid", feas.get("passed", True)))
        rev_hits = _check_reverence_lock_prompt(plan, prompt_txt)
        custom_ok = bool(waste_lint.get("valid", True) and feas_ok and not rev_hits)
        gate_report["custom_prompt_audit"] = {
            "prompt": prompt_txt,
            "gate_1b_passed": custom_ok,
            "waste_lint": waste_lint,
            "feasibility": feas,
            "reverence_lock_violations": rev_hits,
        }
        if not custom_ok:
            gate_report["gate_1b_passed"] = False
            gate_report["gate_status"] = "BLOCKED_GATE_1B_FAILED"
            gate_report["allowed"] = False
            gate_report["requires_explicit_user_approval"] = True
    return gate_report


def run_study(
    audio_path: Union[str, Path],
    *,
    transcript_path: Optional[Union[str, Path]] = None,
    silence_threshold_db: float = -32.0,
    min_silence_s: float = 0.35,
    out_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Execute R1 deep audio study on an existing audio/video file."""
    report = audio_study.study_audio_file(
        audio_path,
        transcript_path=transcript_path,
        silence_threshold_db=silence_threshold_db,
        min_silence_s=min_silence_s,
    )
    _write_json(out_path, report)
    return report


def run_select_window(
    audio_path: Union[str, Path],
    *,
    target_duration_s: float,
    transcript_path: Optional[Union[str, Path]] = None,
    extract_out_path: Optional[Union[str, Path]] = None,
    audit_065x_dir: Optional[Union[str, Path]] = None,
    out_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Select best dramatic highlight window snapped at phrase/breath/RMS-valley boundaries."""
    report = audio_study.study_audio_file(audio_path, transcript_path=transcript_path)
    result = audio_study.select_best_audio_window(
        report,
        target_duration_s,
        audio_path=audio_path,
        extract_out_path=extract_out_path,
    )
    if audit_065x_dir:
        audit_src = result.get("extracted_audio_path")
        if not audit_src:
            raise ValueError("--audit-065x-dir requires --extract-out to generate edge 0.65x audit WAVs.")
        result["edge_phoneme_audit_065x"] = audio_study.slice_edge_phoneme_audit_065x(
            audit_src,
            audit_065x_dir,
        )
    _write_json(out_path, result)
    return result


def run_plan(
    audio_path: Union[str, Path],
    *,
    genre: str = "auto",
    formats: Sequence[str] = ("9:16",),
    design_school: Optional[str] = None,
    transcript_path: Optional[Union[str, Path]] = None,
    title_or_brief: str = "",
    preserve_raw_gain: bool = False,
    fonts_dir: Optional[Union[str, Path]] = None,
    out_path: Optional[Union[str, Path]] = None,
    target_duration_s: Optional[float] = None,
    highlight: bool = False,
    editing_style: str = "auto",
    soundscape: bool = False,
    ducking_db: float = -22.0,
    fps: Optional[int] = None,
    font_profile: str = "auto",
    hook_font: Optional[str] = None,
    caption_font: Optional[str] = None,
    typography_motion: str = "auto",
    motion_graphics: str = "auto",
    text_scale: float = 1.0,
    subtitle_offset_ms: float = 0.0,
    auto_align_subtitles: bool = False,
    text_box: str = "auto",
    lower_third: str = "auto",
    lower_third_title: str = "",
    lower_third_subtitle: str = "",
    video_theme: str = "auto",
    vfx_intensity: str = "cinematic",
    transition_tier: str = "auto",
    overlay_engine: str = "rgba",
    archetype: str = "auto",
    director_mode: str = "dual_pre_and_post",
    shots_override: Optional[Union[str, Path, Sequence[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """Run R1 audio study + optional open/custom highlight slice + R2 genre classification + multi-format montage plans."""
    fmt_list = _normalize_formats(formats)
    duck_val = _validate_ducking_db(ducking_db)
    resolved_target = _resolve_target_duration(target_duration_s, highlight)
    eff_soundscape = bool(soundscape) and not bool(preserve_raw_gain)
    if fps is not None and int(fps) not in (24, 30):
        raise ValueError(f"Unsupported fps {fps!r}; expected 24 or 30.")

    full_study = audio_study.study_audio_file(audio_path, transcript_path=transcript_path)
    classification = genre_director.classify_audio_genre(
        full_study,
        genre_hint=genre,
        title_or_brief=title_or_brief,
    )

    highlight_window: Optional[Dict[str, Any]] = None
    active_study = full_study
    if resolved_target is not None:
        highlight_window = audio_study.select_best_audio_window(
            full_study,
            resolved_target,
            audio_path=audio_path,
        )
        if not highlight_window.get("short_track_clamped", False):
            active_study = audio_study.slice_study_report_to_window(
                full_study,
                float(highlight_window["start_s"]),
                float(highlight_window["end_s"]),
            )

    plans: Dict[str, Dict[str, Any]] = {}
    for fmt in fmt_list:
        plans[fmt] = genre_director.direct_montage_plan(
            active_study,
            classification,
            fmt=fmt,
            design_school=design_school,
            fonts_dir=fonts_dir,
            title_or_brief=title_or_brief,
            preserve_raw_gain=preserve_raw_gain,
            editing_style=editing_style,
            highlight_window=highlight_window,
            soundscape=eff_soundscape,
            ducking_db=duck_val,
            font_profile=font_profile,
            hook_font=hook_font,
            caption_font=caption_font,
            typography_motion=typography_motion,
            motion_graphics=motion_graphics,
            text_scale=text_scale,
            subtitle_offset_ms=subtitle_offset_ms,
            auto_align_subtitles=auto_align_subtitles,
            text_box=text_box,
            lower_third=lower_third,
            lower_third_title=lower_third_title,
            lower_third_subtitle=lower_third_subtitle,
            archetype=archetype,
            director_mode=director_mode,
            shots_override=shots_override,
            video_theme=video_theme,
        )
        if fps is not None:
            plans[fmt]["fps"] = int(fps)
    result = {
        "schema_version": "2.0.0",
        "skill": "audio-to-video-director",
        "credits_spent": 0,
        "formats": fmt_list,
        "classification": classification,
        "highlight_window": highlight_window,
        "study_report": active_study,
        "plans": plans,
    }
    _write_json(out_path, result)
    return result


def run_estimate_gate2(
    audio_path: Union[str, Path],
    *,
    genre: str = "auto",
    ai_clips: int = 0,
    resolution: str = "720p",
    gate_1b_approved: bool = False,
    gate_2_approved: bool = False,
    ai_prompt: Optional[str] = None,
    design_school: Optional[str] = None,
    transcript_path: Optional[Union[str, Path]] = None,
    title_or_brief: str = "",
    fonts_dir: Optional[Union[str, Path]] = None,
    out_path: Optional[Union[str, Path]] = None,
    editing_style: str = "auto",
    archetype: str = "auto",
    director_mode: str = "dual_pre_and_post",
    shots_override: Optional[Union[str, Path, Sequence[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """Compute GATE 1B lint + GATE 2 credit estimate without spending credits."""
    study_report = audio_study.study_audio_file(audio_path, transcript_path=transcript_path)
    classification = genre_director.classify_audio_genre(
        study_report,
        genre_hint=genre,
        title_or_brief=title_or_brief,
    )
    plan = genre_director.direct_montage_plan(
        study_report,
        classification,
        fmt="9:16",
        design_school=design_school,
        fonts_dir=fonts_dir,
        title_or_brief=title_or_brief,
        editing_style=editing_style,
        archetype=archetype,
        director_mode=director_mode,
        shots_override=shots_override,
    )
    gate = _evaluate_gate1b_and_gate2(
        plan,
        ai_clips=ai_clips,
        resolution=resolution,
        gate_1b_approved=gate_1b_approved,
        gate_2_approved=gate_2_approved,
        ai_prompt=ai_prompt,
    )
    payload = {
        "schema_version": "2.0.0",
        "skill": "audio-to-video-director",
        "genre": classification["genre"],
        **gate,
    }
    _write_json(out_path, payload)
    return payload


def run_render(
    audio_path: Union[str, Path],
    *,
    genre: str = "auto",
    formats: Sequence[str] = ("9:16",),
    media_clips: Optional[Sequence[Union[str, Path]]] = None,
    video_clips: Optional[Sequence[Union[str, Path]]] = None,
    video_clips_9x16: Optional[Sequence[Union[str, Path]]] = None,
    video_clips_16x9: Optional[Sequence[Union[str, Path]]] = None,
    plates_dir_9x16: Optional[Union[str, Path]] = None,
    plates_dir_16x9: Optional[Union[str, Path]] = None,
    strict_aspect_match: bool = False,
    sfx_sweeteners: bool = True,
    transcript_path: Optional[Union[str, Path]] = None,
    design_school: Optional[str] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    title_or_brief: str = "",
    preserve_raw_gain: bool = False,
    normalize_voice: bool = False,
    ai_clips: int = 0,
    resolution: str = "720p",
    gate_1b_approved: bool = False,
    gate_2_approved: bool = False,
    ai_prompt: Optional[str] = None,
    fps: Optional[int] = None,
    out_dir: Optional[Union[str, Path]] = None,
    extract_keyframes: bool = False,
    target_duration_s: Optional[float] = None,
    highlight: bool = False,
    editing_style: str = "auto",
    plates_dir: Optional[Union[str, Path]] = None,
    html_plates: bool = True,
    soundscape: bool = False,
    ducking_db: float = -22.0,
    fallback_wireframe_only: bool = False,
    font_profile: str = "auto",
    hook_font: Optional[str] = None,
    caption_font: Optional[str] = None,
    typography_motion: str = "auto",
    motion_graphics: str = "auto",
    text_scale: float = 1.0,
    subtitle_offset_ms: float = 0.0,
    auto_align_subtitles: bool = False,
    text_box: str = "auto",
    lower_third: str = "auto",
    lower_third_title: str = "",
    lower_third_subtitle: str = "",
    video_theme: str = "auto",
    vfx_intensity: str = "cinematic",
    transition_tier: str = "auto",
    overlay_engine: str = "rgba",
    archetype: str = "auto",
    director_mode: str = "dual_pre_and_post",
    shots_override: Optional[Union[str, Path, Sequence[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """
    Execute end-to-end R1 -> R2 -> R3 audio-to-video production in `16:9` and/or `9:16`.
    Routes to `cinematic_montage_engine.py` by default (`0` credits); `--fallback-wireframe-only`
    routes to `procedural_renderer.py` strictly for CI diagnostics.
    Enforces strict GATE 1B & GATE 2 locks when `ai_clips > 0`.
    """
    fmt_list = _normalize_formats(formats)
    duck_val = _validate_ducking_db(ducking_db)
    resolved_target = _resolve_target_duration(target_duration_s, highlight)
    eff_soundscape = bool(soundscape) and not bool(preserve_raw_gain)
    src_audio = Path(audio_path).expanduser().resolve()

    if fps is not None and int(fps) not in (24, 30):
        raise ValueError(f"Unsupported fps {fps!r}; expected 24 or 30.")

    full_study = audio_study.study_audio_file(src_audio, transcript_path=transcript_path)
    classification = genre_director.classify_audio_genre(
        full_study,
        genre_hint=genre,
        title_or_brief=title_or_brief,
    )

    highlight_window: Optional[Dict[str, Any]] = None
    prelim_study = full_study
    if resolved_target is not None:
        highlight_window = audio_study.select_best_audio_window(
            full_study,
            resolved_target,
            audio_path=src_audio,
        )
        if not highlight_window.get("short_track_clamped", False):
            prelim_study = audio_study.slice_study_report_to_window(
                full_study,
                float(highlight_window["start_s"]),
                float(highlight_window["end_s"]),
            )

    gate_plan = genre_director.direct_montage_plan(
        prelim_study,
        classification,
        fmt=fmt_list[0],
        design_school=design_school,
        fonts_dir=fonts_dir,
        title_or_brief=title_or_brief,
        preserve_raw_gain=preserve_raw_gain,
        editing_style=editing_style,
        highlight_window=highlight_window,
        soundscape=eff_soundscape,
        ducking_db=duck_val,
        font_profile=font_profile,
        hook_font=hook_font,
        caption_font=caption_font,
        typography_motion=typography_motion,
        motion_graphics=motion_graphics,
        text_scale=text_scale,
        subtitle_offset_ms=subtitle_offset_ms,
        auto_align_subtitles=auto_align_subtitles,
        text_box=text_box,
        lower_third=lower_third,
        lower_third_title=lower_third_title,
        lower_third_subtitle=lower_third_subtitle,
        archetype=archetype,
        director_mode=director_mode,
        shots_override=shots_override,
        video_theme=video_theme,
    )
    gate_report = _evaluate_gate1b_and_gate2(
        gate_plan,
        ai_clips=ai_clips,
        resolution=resolution,
        gate_1b_approved=gate_1b_approved,
        gate_2_approved=gate_2_approved,
        ai_prompt=ai_prompt,
    )
    if ai_clips > 0 and not gate_report.get("allowed", False):
        return {
            "schema_version": "2.0.0",
            "skill": "audio-to-video-director",
            "status": "blocked",
            "gate_status": gate_report["gate_status"],
            "credits_spent": 0,
            "estimated_credits": gate_report["estimated_credits"],
            "gate2": gate_report,
            "classification": classification,
            "highlight_window": highlight_window,
            "renders": {},
        }

    dest_dir = (
        Path(out_dir).expanduser().resolve()
        if out_dir
        else (src_audio.parent / f"a2v_{src_audio.stem}").resolve()
    )
    dest_dir.mkdir(parents=True, exist_ok=True)

    effective_audio_path = src_audio
    study_report = full_study
    if resolved_target is not None and highlight_window is not None:
        if not highlight_window.get("short_track_clamped", False):
            hw_wav = dest_dir / "highlight_window.wav"
            highlight_window = audio_study.select_best_audio_window(
                full_study,
                resolved_target,
                audio_path=src_audio,
                extract_out_path=hw_wav,
            )
            effective_audio_path = Path(highlight_window["extracted_audio_path"] or hw_wav).resolve()
            re_study = audio_study.study_audio_file(effective_audio_path)
            sliced_meta = audio_study.slice_study_report_to_window(
                full_study,
                float(highlight_window["start_s"]),
                float(highlight_window["end_s"]),
            )
            re_study["transcript"] = sliced_meta["transcript"]
            re_study["source"]["window_slice"] = sliced_meta["source"].get("window_slice")
            study_report = re_study

    plans: Dict[str, Dict[str, Any]] = {}
    for fmt in fmt_list:
        plans[fmt] = genre_director.direct_montage_plan(
            study_report,
            classification,
            fmt=fmt,
            design_school=design_school,
            fonts_dir=fonts_dir,
            title_or_brief=title_or_brief,
            preserve_raw_gain=preserve_raw_gain,
            editing_style=editing_style,
            highlight_window=highlight_window,
            soundscape=eff_soundscape,
            ducking_db=duck_val,
            font_profile=font_profile,
            hook_font=hook_font,
            caption_font=caption_font,
            typography_motion=typography_motion,
            motion_graphics=motion_graphics,
            text_scale=text_scale,
            subtitle_offset_ms=subtitle_offset_ms,
            auto_align_subtitles=auto_align_subtitles,
            text_box=text_box,
            lower_third=lower_third,
            lower_third_title=lower_third_title,
            lower_third_subtitle=lower_third_subtitle,
            archetype=archetype,
            director_mode=director_mode,
            shots_override=shots_override,
            video_theme=video_theme,
        )
        if fps is not None:
            plans[fmt]["fps"] = int(fps)

    study_json_path = _write_json(dest_dir / "study_report.json", study_report)
    clips_list = [str(Path(c).expanduser().resolve()) for c in (media_clips or [])]
    video_clips_list = [str(Path(c).expanduser().resolve()) for c in (video_clips or [])]
    renders: Dict[str, Dict[str, Any]] = {}
    all_audits_passed = True

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for fmt in fmt_list:
            fmt_tag = fmt.replace(":", "x")
            plan = plans[fmt]
            target_fps = int(fps) if fps is not None else int(plan.get("fps", 30))
            plan["fps"] = target_fps

            plan_path = _write_json(dest_dir / f"plan_{fmt_tag}.json", plan)
            ass_p = dest_dir / f"subtitles_{fmt_tag}.ass"
            srt_p = dest_dir / f"subtitles_{fmt_tag}.srt"

            ass_res = genre_director.build_director_ass_and_srt(
                plan,
                ass_out=ass_p,
                srt_out=srt_p,
                fonts_dir=fonts_dir,
            )

            silent_mp4 = tmp / f"silent_{fmt_tag}.mp4"
            final_mp4 = dest_dir / f"video_{fmt_tag}.mp4"

            if fallback_wireframe_only:
                video_res = procedural_renderer.render_procedural_video(
                    plan,
                    study_report,
                    silent_mp4,
                    fps=target_fps,
                    ass_path=ass_p,
                    fonts_dir=fonts_dir,
                    allow_fallback_wireframe=True,
                )
                render_mode = "fallback_wireframe_diagnostic"
                mux_res = procedural_renderer.mux_immutable_audio_spine(
                    silent_mp4,
                    effective_audio_path,
                    final_mp4,
                    study_report=study_report,
                    plan=plan,
                    preserve_raw_gain=preserve_raw_gain,
                    normalize_voice=normalize_voice,
                )
            else:
                fmt_vclips = video_clips_list
                fmt_pdir = plates_dir
                if fmt == "9:16":
                    if video_clips_9x16:
                        fmt_vclips = [str(Path(c).expanduser().resolve()) for c in video_clips_9x16]
                    if plates_dir_9x16:
                        fmt_pdir = plates_dir_9x16
                elif fmt == "16:9":
                    if video_clips_16x9:
                        fmt_vclips = [str(Path(c).expanduser().resolve()) for c in video_clips_16x9]
                    if plates_dir_16x9:
                        fmt_pdir = plates_dir_16x9

                video_res = cinematic_montage_engine.render_cinematic_montage(
                    plan,
                    study_report,
                    silent_mp4,
                    media_clips=clips_list or None,
                    video_clips=fmt_vclips or None,
                    plates_dir=fmt_pdir,
                    enable_html_plates=bool(html_plates),
                    fps=target_fps,
                    ass_path=ass_p,
                    fonts_dir=fonts_dir,
                    cache_dir=dest_dir / ".plates_cache",
                    strict_aspect_match=bool(strict_aspect_match),
                    video_theme=str(video_theme or "auto"),
                    vfx_intensity=str(vfx_intensity or "cinematic"),
                    transition_tier=str(transition_tier or "auto"),
                    overlay_engine=str(overlay_engine or "rgba"),
                    archetype=str(plan.get("archetype") or archetype or "auto"),
                    director_mode=str(plan.get("director_mode") or director_mode or "dual_pre_and_post"),
                    shots_override=shots_override,
                )
                render_mode = str(video_res.get("render_mode", "cinematic_montage_0_credit"))
                mux_res = cinematic_montage_engine.mux_cinematic_audio_spine(
                    silent_mp4,
                    effective_audio_path,
                    final_mp4,
                    study_report=study_report,
                    plan=plan,
                    preserve_raw_gain=preserve_raw_gain,
                    normalize_voice=normalize_voice,
                    soundscape=eff_soundscape,
                    sfx_sweeteners=bool(sfx_sweeteners) and not bool(preserve_raw_gain),
                    ducking_db=duck_val,
                )

            kf_dir = (dest_dir / f"keyframes_{fmt_tag}") if extract_keyframes else None
            audit_res = procedural_renderer.audit_rendered_output(
                final_mp4,
                source_audio_path=effective_audio_path,
                ass_path=ass_p,
                fmt=fmt,
                fonts_dir=fonts_dir,
                extract_keyframes_dir=kf_dir,
            )
            if (
                video_res.get("overlay_engine") == "rgba_chromium_canvas"
                and video_res.get("rgba_fontselect")
                and audit_res.get("fontselect_checked") != "skipped_no_text_events"
            ):
                audit_res["fontselect"] = list(video_res["rgba_fontselect"])
                audit_res["fontselect_checked"] = str(
                    video_res.get("rgba_fontselect_checked") or "rgba_chromium_embedded"
                )
                filtered_v = [
                    v for v in (audit_res.get("violations") or [])
                    if "font fallback" not in str(v).lower() and "fontselect" not in str(v).lower()
                ]
                audit_res["violations"] = filtered_v
                audit_res["passed"] = (len(filtered_v) == 0)
            if not audit_res.get("passed", False):
                all_audits_passed = False

            renders[fmt] = {
                "format": fmt,
                "render_mode": render_mode,
                "archetype": plan.get("archetype"),
                "director_mode": plan.get("director_mode"),
                "editing_style": plan.get("editing_style"),
                "font_profile": plan.get("font_profile"),
                "typography_motion": plan.get("typography_motion"),
                "motion_graphics": plan.get("motion_graphics"),
                "text_box_style": plan.get("text_box_style"),
                "lower_third": plan.get("lower_third"),
                "text_scale": plan.get("text_scale"),
                "video_theme": video_res.get("video_theme", video_theme),
                "vfx_intensity": str(vfx_intensity or "cinematic"),
                "transition_tier": str(transition_tier or "auto"),
                "overlay_engine": video_res.get("overlay_engine", overlay_engine),
                "media_mix": {
                    "video_clip_count": int(video_res.get("video_clip_count", 0)),
                    "still_count": int(video_res.get("still_count", video_res.get("plate_count", 0))),
                    "hybrid_mode": bool(video_res.get("hybrid_mode", False)),
                },
                "fps": target_fps,
                "mp4_path": str(final_mp4),
                "ass_path": ass_res["ass_path"],
                "srt_path": ass_res["srt_path"],
                "plan_path": plan_path,
                "subtitle_event_count": ass_res["event_count"],
                "subtitle_sync_audit": plan.get("subtitle_sync_audit"),
                "video_render": video_res,
                "audio_spine": mux_res,
                "audit": audit_res,
            }

    manifest = {
        "schema_version": "2.0.0",
        "skill": "audio-to-video-director",
        "status": "completed" if all_audits_passed else "audit_failed",
        "gate_status": gate_report["gate_status"],
        "credits_spent": 0,
        "estimated_credits": gate_report["estimated_credits"],
        "all_audits_passed": all_audits_passed,
        "source_audio": str(src_audio),
        "effective_audio_path": str(effective_audio_path),
        "highlight_window": highlight_window,
        "out_dir": str(dest_dir),
        "study_report_path": study_json_path,
        "classification": classification,
        "gate2": gate_report,
        "renders": renders,
    }
    _write_json(dest_dir / "render_manifest.json", manifest)
    return manifest


def run_audit(
    mp4_path: Union[str, Path],
    *,
    source_audio_path: Optional[Union[str, Path]] = None,
    ass_path: Optional[Union[str, Path]] = None,
    fmt: Optional[str] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
    keyframes_dir: Optional[Union[str, Path]] = None,
    out_path: Optional[Union[str, Path]] = None,
    manifest_path: Optional[Union[str, Path]] = None,
    target_duration_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Run forensic post-render audit on a rendered `.mp4`."""
    resolved_audio: Optional[Union[str, Path]] = source_audio_path
    resolved_ass: Optional[Union[str, Path]] = ass_path
    resolved_fmt: Optional[str] = fmt

    matched_render: Optional[Dict[str, Any]] = None
    if manifest_path is not None and str(manifest_path).strip():
        m_p = Path(manifest_path).expanduser().resolve()
        if not m_p.is_file():
            raise FileNotFoundError(f"Manifest file does not exist: {m_p}")
        m_data = json.loads(m_p.read_text(encoding="utf-8"))
        resolved_audio = m_data.get("effective_audio_path") or m_data.get("source_audio") or resolved_audio
        mp4_res = str(Path(mp4_path).expanduser().resolve())
        for f_key, r_info in (m_data.get("renders") or {}).items():
            if str(Path(r_info.get("mp4_path", "")).resolve()) == mp4_res:
                matched_render = dict(r_info)
                if resolved_fmt is None:
                    resolved_fmt = f_key
                if resolved_ass is None and r_info.get("ass_path"):
                    resolved_ass = r_info["ass_path"]
                break

    if not resolved_audio:
        raise ValueError("Either source_audio_path (--source-audio) or manifest_path (--manifest) is required for audit.")

    if target_duration_s is not None and manifest_path is None:
        src_meta = audio_study.probe_audio_file(resolved_audio)
        if float(src_meta["duration_s"]) > float(target_duration_s) + 0.5:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_wav = Path(tmpdir) / "audit_highlight.wav"
                rep = audio_study.study_audio_file(resolved_audio)
                hw = audio_study.select_best_audio_window(
                    rep,
                    float(target_duration_s),
                    audio_path=resolved_audio,
                    extract_out_path=tmp_wav,
                )
                audit_audio = hw.get("extracted_audio_path") or tmp_wav
                report = procedural_renderer.audit_rendered_output(
                    mp4_path,
                    source_audio_path=audit_audio,
                    ass_path=resolved_ass,
                    fmt=resolved_fmt,
                    fonts_dir=fonts_dir,
                    extract_keyframes_dir=keyframes_dir,
                )
                _write_json(out_path, report)
                return report

    report = procedural_renderer.audit_rendered_output(
        mp4_path,
        source_audio_path=resolved_audio,
        ass_path=resolved_ass,
        fmt=resolved_fmt,
        fonts_dir=fonts_dir,
        extract_keyframes_dir=keyframes_dir,
    )
    if matched_render is not None:
        v_r = dict(matched_render.get("video_render") or {})
        if (
            v_r.get("overlay_engine") == "rgba_chromium_canvas"
            and v_r.get("rgba_fontselect")
            and report.get("fontselect_checked") != "skipped_no_text_events"
        ):
            report["fontselect"] = list(v_r["rgba_fontselect"])
            report["fontselect_checked"] = str(
                v_r.get("rgba_fontselect_checked") or "rgba_chromium_embedded"
            )
            filtered_v = [
                v for v in (report.get("violations") or [])
                if "font fallback" not in str(v).lower() and "fontselect" not in str(v).lower()
            ]
            report["violations"] = filtered_v
            report["passed"] = (len(filtered_v) == 0)
    _write_json(out_path, report)
    return report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="audio_to_video_engine",
        description="Unified Audio-to-Video Director Engine v2.0.0 (R1 DSP Study -> R2 7-Genre Director -> R3 Cinematic Montage).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. study
    p_study = sub.add_parser("study", help="Run deep FFmpeg + pure-stdlib DSP audio study.")
    p_study.add_argument("audio", help="Input audio/video file (.wav, .mp3, .m4a, .flac, .mp4)")
    p_study.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
    p_study.add_argument("--out", default=None, help="Optional output JSON path")

    # 1b. select-window
    p_win = sub.add_parser("select-window", help="Select best dramatic highlight window snapped at phrase/breath boundaries.")
    p_win.add_argument("audio", help="Input audio/video file (.wav, .mp3, .m4a, .flac, .mp4)")
    p_win.add_argument("--target-duration", type=float, required=True, help="Target highlight duration in seconds")
    p_win.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
    p_win.add_argument("--extract-out", default=None, help="Optional WAV path for sample-accurate extracted window")
    p_win.add_argument("--audit-065x-dir", default=None, help="Optional directory for 0.65x edge phoneme audit WAVs")
    p_win.add_argument("--out", default=None, help="Optional output JSON path")

    style_choices = ["auto", *genre_director.VALID_EDITING_STYLES]
    format_choices = list(genre_director.VALID_FORMATS)
    font_profile_choices = ["auto", *genre_director.VALID_FONT_PROFILES]
    typo_motion_choices = ["auto", *genre_director.VALID_TYPOGRAPHY_MOTIONS]
    mg_choices = list(genre_director.VALID_MOTION_GRAPHICS)
    tb_choices = list(genre_director.VALID_TEXT_BOX_STYLES)
    lt_choices = list(genre_director.VALID_LOWER_THIRD_MODES)
    archetype_choices = ["auto", *genre_director.VALID_VIDEO_ARCHETYPES]
    director_mode_choices = list(genre_director.VALID_DIRECTOR_MODES)

    # 2. plan
    p_plan = sub.add_parser("plan", help="Classify audio genre and build flexible multi-format montage plans.")
    p_plan.add_argument("audio", help="Input audio/video file")
    p_plan.add_argument("--genre", default="auto", help="auto or explicit genre ID")
    p_plan.add_argument("--formats", nargs="+", default=["9:16"], choices=format_choices)
    p_plan.add_argument("--design-school", default=None, help="Optional Design School override")
    p_plan.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
    p_plan.add_argument("--brief", default="", help="Optional title or creative brief")
    p_plan.add_argument("--preserve-raw-gain", action="store_true", help="Keep raw audio gain untouched")
    p_plan.add_argument("--fonts-dir", default=None, help="Optional Arabic Studio fonts directory")
    p_plan.add_argument("--font-profile", default="auto", choices=font_profile_choices, help="Diverse Arabic font profile")
    p_plan.add_argument("--hook-font", default=None, help="Optional explicit hook font slug or family")
    p_plan.add_argument("--caption-font", default=None, help="Optional explicit caption font slug or family")
    p_plan.add_argument("--typography-motion", default="auto", choices=typo_motion_choices, help="RTL-safe kinetic text motion")
    p_plan.add_argument("--motion-graphics", default="auto", choices=mg_choices, help="Vector motion graphics tier")
    p_plan.add_argument("--text-box", default="auto", choices=tb_choices, help="Adaptive styled Text Box chrome")
    p_plan.add_argument("--lower-third", default="auto", choices=lt_choices, help="Broadcast RTL Lower Third card mode")
    p_plan.add_argument("--lower-third-title", default="", help="Optional Lower Third primary title")
    p_plan.add_argument("--lower-third-subtitle", default="", help="Optional Lower Third subtitle")
    p_plan.add_argument("--video-theme", default="auto", help="Unified Director Theme Pack ID or auto")
    p_plan.add_argument("--vfx-intensity", default="cinematic", choices=["none", "subtle", "cinematic", "intense"], help="Foreground VFX & light-leak intensity")
    p_plan.add_argument("--transition-tier", default="auto", choices=["auto", "tier1", "tier2", "tier3"], help="3-Tier cinematic transition policy")
    p_plan.add_argument("--overlay-engine", default="rgba", choices=["rgba", "ass"], help="Overlay renderer: rgba or ass")
    p_plan.add_argument("--archetype", default="auto", choices=archetype_choices, help="Video archetype (auto or explicit archetype ID)")
    p_plan.add_argument("--director-mode", default="dual_pre_and_post", choices=director_mode_choices, help="Story/Camera/Lighting/Sound Director operating mode")
    p_plan.add_argument("--shots-override", default=None, help="Optional JSON string or path overriding per-shot arc directives")
    p_plan.add_argument("--text-scale", type=float, default=1.0, help="Font readability multiplier [0.75..1.35]")
    p_plan.add_argument("--subtitle-offset-ms", type=float, default=0.0, help="Manual caption timing shift in ms")
    p_plan.add_argument("--auto-align-subtitles", action="store_true", help="Shift captions forward to match first speech onset")
    p_plan.add_argument("--target-duration", type=float, default=None, help="Optional custom highlight duration in seconds (omit for full open audio length)")
    p_plan.add_argument("--highlight", action="store_true", help="Enable highlight arc extraction (defaults to 60s if --target-duration omitted)")
    p_plan.add_argument("--editing-style", default="auto", choices=style_choices, help="Editing style preset")
    p_plan.add_argument("--plates-dir", default=None, help="Optional directory of visual plates/clips")
    p_plan.add_argument("--no-html-plates", action="store_true", help="Disable auto Priority 2 HTML/SVG cinema plates")
    p_plan.add_argument("--soundscape", dest="soundscape", action="store_true", default=False, help="Enable subtle -20..-25dB auto-ducked ambience bed")
    p_plan.add_argument("--no-soundscape", dest="soundscape", action="store_false", help="Disable ambience soundscape bed")
    p_plan.add_argument("--ducking-db", type=float, default=-22.0, help="Soundscape ducking depth in [-25.0, -20.0] dB")
    p_plan.add_argument("--fps", type=int, default=None, choices=[24, 30], help="Optional CFR fps override (24 or 30)")
    p_plan.add_argument("--out", default=None, help="Optional output JSON path")

    # 3. render
    p_render = sub.add_parser("render", help="Render 0-credit cinematic montage or hybrid video+still MP4(s).")
    p_render.add_argument("audio", help="Input audio/video file")
    p_render.add_argument("--genre", default="auto", help="auto or explicit genre ID")
    p_render.add_argument("--formats", nargs="+", default=["9:16"], choices=format_choices)
    p_render.add_argument("--media-clips", nargs="+", default=None, help="Local images/videos for Track A or hybrid mode")
    p_render.add_argument("--video-clips", nargs="+", default=None, help="Local B-roll video clips to interleave with stills")
    p_render.add_argument("--video-clips-9x16", nargs="+", default=None, help="Native portrait 9:16 video clips for 9:16 renders")
    p_render.add_argument("--video-clips-16x9", nargs="+", default=None, help="Native landscape 16:9 video clips for 16:9 renders")
    p_render.add_argument("--plates-dir", default=None, help="Optional directory of visual plates/images/videos")
    p_render.add_argument("--plates-dir-9x16", default=None, help="Optional directory of native 9:16 plates/clips")
    p_render.add_argument("--plates-dir-16x9", default=None, help="Optional directory of native 16:9 plates/clips")
    p_render.add_argument("--strict-aspect-match", action="store_true", help="Fail hard if portrait clips are routed to 16:9 or landscape clips to 9:16")
    p_render.add_argument("--sfx-sweeteners", dest="sfx_sweeteners", action="store_true", default=True, help="Mix subtle non-musical contextual SFX sweeteners at cut boundaries (default ON)")
    p_render.add_argument("--no-sfx-sweeteners", dest="sfx_sweeteners", action="store_false", help="Disable contextual SFX sweeteners")
    p_render.add_argument("--no-html-plates", action="store_true", help="Disable auto Priority 2 HTML/SVG cinema plates")
    p_render.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
    p_render.add_argument("--design-school", default=None, help="Optional Design School override")
    p_render.add_argument("--brief", default="", help="Optional title or creative brief")
    p_render.add_argument("--fonts-dir", default=None, help="Optional Arabic Studio fonts directory")
    p_render.add_argument("--font-profile", default="auto", choices=font_profile_choices, help="Diverse Arabic font profile")
    p_render.add_argument("--hook-font", default=None, help="Optional explicit hook font slug or family")
    p_render.add_argument("--caption-font", default=None, help="Optional explicit caption font slug or family")
    p_render.add_argument("--typography-motion", default="auto", choices=typo_motion_choices, help="RTL-safe kinetic text motion")
    p_render.add_argument("--motion-graphics", default="auto", choices=mg_choices, help="Vector motion graphics tier")
    p_render.add_argument("--text-box", default="auto", choices=tb_choices, help="Adaptive styled Text Box chrome")
    p_render.add_argument("--lower-third", default="auto", choices=lt_choices, help="Broadcast RTL Lower Third card mode")
    p_render.add_argument("--lower-third-title", default="", help="Optional Lower Third primary title")
    p_render.add_argument("--lower-third-subtitle", default="", help="Optional Lower Third subtitle")
    p_render.add_argument("--video-theme", default="auto", help="Unified Director Theme Pack ID or auto")
    p_render.add_argument("--vfx-intensity", default="cinematic", choices=["none", "subtle", "cinematic", "intense"], help="Foreground VFX & light-leak intensity")
    p_render.add_argument("--transition-tier", default="auto", choices=["auto", "tier1", "tier2", "tier3"], help="3-Tier cinematic transition policy")
    p_render.add_argument("--overlay-engine", default="rgba", choices=["rgba", "ass"], help="Overlay renderer: rgba (Headless Chromium 32-bit RGBA) or ass (libass explicit)")
    p_render.add_argument("--archetype", default="auto", choices=archetype_choices, help="Video archetype (auto or explicit archetype ID)")
    p_render.add_argument("--director-mode", default="dual_pre_and_post", choices=director_mode_choices, help="Story/Camera/Lighting/Sound Director operating mode")
    p_render.add_argument("--shots-override", default=None, help="Optional JSON string or path overriding per-shot arc directives")
    p_render.add_argument("--text-scale", type=float, default=1.0, help="Font readability multiplier [0.75..1.35]")
    p_render.add_argument("--subtitle-offset-ms", type=float, default=0.0, help="Manual caption timing shift in ms")
    p_render.add_argument("--auto-align-subtitles", action="store_true", help="Shift captions forward to match first speech onset")
    p_render.add_argument("--preserve-raw-gain", action="store_true", help="Keep raw audio gain untouched")
    p_render.add_argument("--normalize-voice", action="store_true", help="Apply linear-only voice normalization")
    p_render.add_argument("--target-duration", type=float, default=None, help="Optional custom highlight duration in seconds (omit for full open audio length)")
    p_render.add_argument("--highlight", action="store_true", help="Enable highlight arc extraction (defaults to 60s if --target-duration omitted)")
    p_render.add_argument("--editing-style", default="auto", choices=style_choices, help="Editing style preset")
    p_render.add_argument("--soundscape", dest="soundscape", action="store_true", default=False, help="Enable subtle -20..-25dB auto-ducked ambience bed")
    p_render.add_argument("--no-soundscape", dest="soundscape", action="store_false", help="Disable ambience soundscape bed")
    p_render.add_argument("--ducking-db", type=float, default=-22.0, help="Soundscape ducking depth in [-25.0, -20.0] dB")
    p_render.add_argument("--ai-clips", type=int, default=0, help="Optional paid AI clip count (default 0)")
    p_render.add_argument("--resolution", default="720p", choices=["360p", "720p"])
    p_render.add_argument("--gate-1b-approved", action="store_true", help="Explicit GATE 1B approval")
    p_render.add_argument("--gate-2-approved", action="store_true", help="Explicit GATE 2 spending approval")
    p_render.add_argument("--ai-prompt", default=None, help="Optional custom generative AI prompt to GATE 1B lint")
    p_render.add_argument("--fps", type=int, default=None, choices=[24, 30], help="Target output frame rate (24 or 30 CFR)")
    p_render.add_argument("--keyframes", action="store_true", help="Extract Start/Mid/Climax/End audit PNGs")
    p_render.add_argument("--fallback-wireframe-only", action="store_true", help="CI diagnostic wireframe mode only")
    p_render.add_argument("--out-dir", default=None, help="Output directory")

    # 4. estimate-gate2
    p_est = sub.add_parser("estimate-gate2", help="Compute GATE 1B lint & GATE 2 credit quote (0 credits).")
    p_est.add_argument("audio", help="Input audio/video file")
    p_est.add_argument("--genre", default="auto", help="auto or explicit genre ID")
    p_est.add_argument("--ai-clips", type=int, default=0, help="Requested AI clip count")
    p_est.add_argument("--resolution", default="720p", choices=["360p", "720p"])
    p_est.add_argument("--gate-1b-approved", action="store_true", help="Explicit GATE 1B approval")
    p_est.add_argument("--gate-2-approved", action="store_true", help="Explicit GATE 2 spending approval")
    p_est.add_argument("--ai-prompt", default=None, help="Optional custom generative AI prompt to GATE 1B lint")
    p_est.add_argument("--design-school", default=None, help="Optional Design School override")
    p_est.add_argument("--transcript", default=None, help="Optional .srt, .lrc, or .txt transcript")
    p_est.add_argument("--brief", default="", help="Optional title or creative brief")
    p_est.add_argument("--editing-style", default="auto", choices=style_choices, help="Editing style preset")
    p_est.add_argument("--archetype", default="auto", choices=archetype_choices, help="Video archetype (auto or explicit archetype ID)")
    p_est.add_argument("--director-mode", default="dual_pre_and_post", choices=director_mode_choices, help="Director operating mode")
    p_est.add_argument("--shots-override", default=None, help="Optional JSON string or path overriding per-shot arc directives")
    p_est.add_argument("--out", default=None, help="Optional output JSON path")

    # 5. audit
    p_audit = sub.add_parser("audit", help="Audit rendered MP4 duration, streams, ebur128, and libass fonts.")
    p_audit.add_argument("mp4", help="Rendered MP4 path")
    p_audit.add_argument("--source-audio", default=None, help="Original immutable source audio file")
    p_audit.add_argument("--manifest", default=None, help="Optional render_manifest.json resolving effective_audio_path")
    p_audit.add_argument("--target-duration", type=float, default=None, help="Optional highlight target duration when auditing without manifest")
    p_audit.add_argument("--ass", default=None, help="Optional ASS file for libass fontselect & safe-zone check")
    p_audit.add_argument("--fmt", default=None, choices=format_choices, help="Optional expected format")
    p_audit.add_argument("--fonts-dir", default=None, help="Optional Arabic Studio fonts directory")
    p_audit.add_argument("--keyframes-dir", default=None, help="Optional directory for Start/Mid/Climax/End PNGs")
    p_audit.add_argument("--out", default=None, help="Optional output JSON path")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for `audio_to_video_engine.py`."""
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    try:
        if args.command == "study":
            res = run_study(args.audio, transcript_path=args.transcript, out_path=args.out)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0

        if args.command == "select-window":
            res = run_select_window(
                args.audio,
                target_duration_s=args.target_duration,
                transcript_path=args.transcript,
                extract_out_path=args.extract_out,
                audit_065x_dir=args.audit_065x_dir,
                out_path=args.out,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0

        if args.command == "plan":
            res = run_plan(
                args.audio,
                genre=args.genre,
                formats=args.formats,
                design_school=args.design_school,
                transcript_path=args.transcript,
                title_or_brief=args.brief,
                preserve_raw_gain=args.preserve_raw_gain,
                fonts_dir=args.fonts_dir,
                out_path=args.out,
                target_duration_s=args.target_duration,
                highlight=args.highlight,
                editing_style=args.editing_style,
                soundscape=args.soundscape,
                ducking_db=args.ducking_db,
                fps=args.fps,
                font_profile=args.font_profile,
                hook_font=args.hook_font,
                caption_font=args.caption_font,
                typography_motion=args.typography_motion,
                motion_graphics=args.motion_graphics,
                text_scale=args.text_scale,
                subtitle_offset_ms=args.subtitle_offset_ms,
                auto_align_subtitles=args.auto_align_subtitles,
                text_box=args.text_box,
                lower_third=args.lower_third,
                lower_third_title=args.lower_third_title,
                lower_third_subtitle=args.lower_third_subtitle,
                video_theme=args.video_theme,
                vfx_intensity=args.vfx_intensity,
                transition_tier=args.transition_tier,
                overlay_engine=args.overlay_engine,
                archetype=args.archetype,
                director_mode=args.director_mode,
                shots_override=args.shots_override,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0

        if args.command == "estimate-gate2":
            res = run_estimate_gate2(
                args.audio,
                genre=args.genre,
                ai_clips=args.ai_clips,
                resolution=args.resolution,
                gate_1b_approved=args.gate_1b_approved,
                gate_2_approved=args.gate_2_approved,
                ai_prompt=args.ai_prompt,
                design_school=args.design_school,
                transcript_path=args.transcript,
                title_or_brief=args.brief,
                editing_style=args.editing_style,
                out_path=args.out,
                archetype=args.archetype,
                director_mode=args.director_mode,
                shots_override=args.shots_override,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0

        if args.command == "render":
            res = run_render(
                args.audio,
                genre=args.genre,
                formats=args.formats,
                media_clips=args.media_clips,
                video_clips=args.video_clips,
                video_clips_9x16=args.video_clips_9x16,
                video_clips_16x9=args.video_clips_16x9,
                plates_dir_9x16=args.plates_dir_9x16,
                plates_dir_16x9=args.plates_dir_16x9,
                strict_aspect_match=bool(args.strict_aspect_match),
                sfx_sweeteners=bool(args.sfx_sweeteners),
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
                target_duration_s=args.target_duration,
                highlight=args.highlight,
                editing_style=args.editing_style,
                plates_dir=args.plates_dir,
                html_plates=not bool(args.no_html_plates),
                soundscape=args.soundscape,
                ducking_db=args.ducking_db,
                fallback_wireframe_only=bool(args.fallback_wireframe_only),
                font_profile=args.font_profile,
                hook_font=args.hook_font,
                caption_font=args.caption_font,
                typography_motion=args.typography_motion,
                motion_graphics=args.motion_graphics,
                text_scale=args.text_scale,
                subtitle_offset_ms=args.subtitle_offset_ms,
                auto_align_subtitles=args.auto_align_subtitles,
                text_box=args.text_box,
                lower_third=args.lower_third,
                lower_third_title=args.lower_third_title,
                lower_third_subtitle=args.lower_third_subtitle,
                video_theme=args.video_theme,
                vfx_intensity=args.vfx_intensity,
                transition_tier=args.transition_tier,
                overlay_engine=args.overlay_engine,
                archetype=args.archetype,
                director_mode=args.director_mode,
                shots_override=args.shots_override,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            if res.get("status") == "blocked" or not res.get("all_audits_passed", True):
                return 1
            return 0

        if args.command == "audit":
            res = run_audit(
                args.mp4,
                source_audio_path=args.source_audio,
                ass_path=args.ass,
                fmt=args.fmt,
                fonts_dir=args.fonts_dir,
                keyframes_dir=args.keyframes_dir,
                out_path=args.out,
                manifest_path=args.manifest,
                target_duration_s=args.target_duration,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("passed", False) else 1

    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
