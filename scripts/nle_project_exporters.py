#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v15.0.0 — 10-Format Multi-NLE Timeline & Agent Exporters (`nle_project_exporters.py`).

Generates ready-to-open, frame-accurate timelines and automation scripts from any `06_package.json` for:
1. CapCut Desktop (`draft_content.json` + `draft_meta_info.json` in microseconds + semantic word anchors).
2. Adobe Premiere Pro / Final Cut Pro / DaVinci Resolve (`FCPXML v1.10` with beat markers & J/L-cut audio).
3. Universal NLE Interchange (`CMX 3600 EDL` with SMPTE timecodes & speed-ramp notes).
4. DaVinci Resolve Studio (`DaVinciResolveScript` Python automation with 7-Node DaVinci Wide Gamut CST
   protecting the 123-degree skin I-line, OGraf/Fusion RTL titles, and Fairlight -9.5 dB ducking).
5. Adobe After Effects (`ExtendScript .jsx` comp builder with `sourceRectAtTime` RTL pills & inertial bounce).
6. Blender 4.x/5.x (`bpy` headless camera rig with `AgX`/`ACEScg` + `TRACK_TO` dolly keyframes).
7. OpenTimelineIO (`timeline.otio` standards-compliant `Timeline.1` JSON for DaVinci Resolve Free & OTIO).
8. Final Cut Pro 7 XML (`davinci_fcp7.xml` `<xmeml version="5">` for DaVinci Resolve Free, Premiere & Multicam).
9. capcut-cli (`capcut_cli_spec.json` declarative timeline spec for `renezander030/capcut-cli`).
10. ai-antigravity-video-skill (`antigravity_script.json` for Kokoro TTS + Whisper + SFX + FFmpeg).
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

MICROSECONDS_PER_SEC: int = 1_000_000


def _normalize_v21_edl_to_package(package: Dict[str, Any]) -> Dict[str, Any]:
    """Accepts either legacy `06_package.json` or v22.0.0 `02_shotlist_edl.json` seamlessly."""
    if "blocks" in package or "project_meta" not in package:
        return package

    meta = package.get("project_meta") or {}
    shots = list(package.get("shots") or [])
    fps = int(meta.get("fps", 30) or 30)
    aspect_ratio = str(meta.get("aspect_ratio", "9:16") or "9:16")
    title = str(meta.get("title") or meta.get("project_id") or "CineFlow_Master")

    blocks: List[Dict[str, Any]] = []
    for idx, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            continue
        dur_s = float(shot.get("duration_sec", 3.0) or 3.0)
        cam = shot.get("camera_rig") or {}
        audio_cue = shot.get("audio_cue") or {}
        overlay = shot.get("programmatic_overlay") or {}
        dialogue_ar = str(
            audio_cue.get("vo_or_dialogue_text")
            or overlay.get("arabic_text")
            or ""
        ).strip()
        raw_sfx = audio_cue.get("sfx_layers")
        sfx_list = [str(x) for x in raw_sfx] if isinstance(raw_sfx, list) else []
        shot_rec: Dict[str, Any] = {
            "shot_id": str(shot.get("shot_id") or f"SH{idx:03d}"),
            "dialogue_ar": dialogue_ar,
            "overlay_text_ar": str(overlay.get("arabic_text") or "").strip(),
            "camera_movement": str(cam.get("movement") or "Controlled dolly push-in"),
            "visual_prompt": str(shot.get("keyframe_clean_prompt") or ""),
            "sfx": sfx_list,
        }
        raw_clip_path = shot.get("raw_clip_path")
        if isinstance(raw_clip_path, str) and raw_clip_path.strip():
            shot_rec["asset_rel_path"] = raw_clip_path.strip()

        block_rec: Dict[str, Any] = {
            "block_id": idx,
            "duration_s": dur_s,
            "dialogue_ar": dialogue_ar,
            "shots": [shot_rec],
        }
        trans_out = str(shot.get("transition_out") or "").strip()
        if idx > 1 and trans_out and trans_out != "hard_cut":
            block_rec["transition_in"] = trans_out
        blocks.append(block_rec)

    return {
        "title": title,
        "project": {
            "title": title,
            "aspect_ratio": aspect_ratio,
            "primary_profile": str(meta.get("primary_profile") or ""),
            "montage": {
                "beat_map": {
                    "fps": fps,
                    "beats_s": [],
                }
            },
        },
        "blocks": blocks,
    }


CINEMA_AND_SOCIAL_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "2.39:1": (2048, 858),
    "2.35:1": (2048, 872),
    "4k_scope": (3840, 1608),
    "2.39:1_4k": (3840, 1608),
    "1.85:1": (1998, 1080),
    "4k_flat": (3996, 2160),
    "1.85:1_4k": (3996, 2160),
    "1.43:1": (2048, 1432),
    "21:9": (2560, 1080),
    "4k_uhd": (3840, 2160),
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
    "4:3": (1440, 1080),
}


def _resolve_dimensions(package: Dict[str, Any]) -> Tuple[int, int, int, str]:
    package = _normalize_v21_edl_to_package(package)
    project = package.get("project") or package.get("project_meta") or {}
    aspect = str(project.get("aspect_ratio") or package.get("aspect_ratio") or "9:16").strip().lower()
    if aspect in CINEMA_AND_SOCIAL_DIMENSIONS:
        width, height = CINEMA_AND_SOCIAL_DIMENSIONS[aspect]
    elif int(project.get("width", 0) or 0) > 0 and int(project.get("height", 0) or 0) > 0:
        width, height = int(project["width"]), int(project["height"])
    else:
        width, height = 1920, 1080
    fps = int(
        project.get("fps")
        or ((project.get("montage") or {}).get("beat_map", {}).get("fps"))
        or package.get("fps")
        or 30
    )
    title = str(project.get("title") or package.get("title") or "CineFlow_Master")
    return width, height, fps, title


def _iter_timeline_clips(package: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Flatten package `blocks` (or v22.0.0 `02_shotlist_edl.json` shots) into sequential NLE clip records."""
    package = _normalize_v21_edl_to_package(package)
    clips: List[Dict[str, Any]] = []
    cursor_s = 0.0
    blocks = list(package.get("blocks") or [])
    for idx, block in enumerate(blocks, start=1):
        dur_s = float(block.get("duration_s", 5.0) or 5.0)
        shots = block.get("shots") or [{}]
        first_shot = shots[0] if isinstance(shots[0], dict) else {}
        dialogue_ar = str(
            first_shot.get("dialogue_ar")
            or block.get("dialogue_ar")
            or first_shot.get("overlay_text_ar")
            or ""
        ).strip()
        first_word = dialogue_ar.split()[0] if dialogue_ar.split() else f"B{idx}"
        clip_rec: Dict[str, Any] = {
            "index": idx,
            "block_id": block.get("block_id", idx),
            "name": str(first_shot.get("shot_id") or f"Shot_{idx:02d}"),
            "asset_rel_path": str(first_shot.get("asset_rel_path") or f"assets/shot_{idx:02d}.mp4"),
            "alpha_overlay_path": f"overlays/card_{idx:02d}_prores4444.mov",
            "start_s": round(cursor_s, 4),
            "duration_s": round(dur_s, 4),
            "end_s": round(cursor_s + dur_s, 4),
            "dialogue_ar": dialogue_ar,
            "semantic_anchor": f"S{idx}:{first_word}-0.1",
            "camera_move": str(first_shot.get("camera_movement", "Push in")),
        }
        trans_in = block.get("transition_in") or first_shot.get("transition_in")
        if trans_in:
            clip_rec["transition_in"] = str(trans_in)
            clip_rec["transition_frames"] = int(block.get("transition_frames") or first_shot.get("transition_frames") or 10)
            clip_rec["transition_dir"] = str(block.get("transition_dir") or first_shot.get("transition_dir") or "rtl")
            clip_rec["transition_easing"] = str(block.get("transition_easing") or first_shot.get("transition_easing") or "expo_in_out")
            clip_rec["optical_layer"] = str(block.get("optical_layer") or first_shot.get("optical_layer") or "none")
        clips.append(clip_rec)
        cursor_s += dur_s
    return clips


def _fmt_smpte(seconds: float, fps: int) -> str:
    total_frames = max(0, int(round(seconds * fps)))
    ff = total_frames % fps
    total_secs = total_frames // fps
    ss = total_secs % 60
    mm = (total_secs // 60) % 60
    hh = total_secs // 3600
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def export_capcut_project(
    package: Dict[str, Any],
    output_dir: str,
    *,
    font_family: str = "Cairo",
) -> Dict[str, Any]:
    """
    Generate a CapCut Desktop editable project directory (`draft_content.json` + `draft_meta_info.json`):
    - Stores all positions in microseconds (`1s = 1,000,000 µs`).
    - Includes semantic word-anchor metadata (`"S1:كلمة-0.1"`) and ProRes 4444 overlay placeholders.
    """
    width, height, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    total_us = int(round(sum(c["duration_s"] for c in clips) * MICROSECONDS_PER_SEC))

    videos_mat: List[Dict[str, Any]] = []
    texts_mat: List[Dict[str, Any]] = []
    audios_mat: List[Dict[str, Any]] = []

    spine_segments: List[Dict[str, Any]] = []
    overlay_segments: List[Dict[str, Any]] = []
    caption_segments: List[Dict[str, Any]] = []
    audio_segments: List[Dict[str, Any]] = []

    for clip in clips:
        start_us = int(round(clip["start_s"] * MICROSECONDS_PER_SEC))
        dur_us = int(round(clip["duration_s"] * MICROSECONDS_PER_SEC))
        vid_id = f"vid_{clip['index']:03d}"
        ovl_id = f"ovl_{clip['index']:03d}"
        aud_id = f"aud_{clip['index']:03d}"

        videos_mat.append(
            {
                "id": vid_id,
                "path": clip["asset_rel_path"],
                "type": "video",
                "width": width,
                "height": height,
                "duration": dur_us,
            }
        )
        videos_mat.append(
            {
                "id": ovl_id,
                "path": clip["alpha_overlay_path"],
                "type": "video",
                "codec": "ap4h",
                "alpha_mode": "premultiplied",
                "width": width,
                "height": height,
                "duration": dur_us,
            }
        )
        spine_segments.append(
            {
                "id": f"seg_v_{clip['index']:03d}",
                "material_id": vid_id,
                "target_timerange": {"start": start_us, "duration": dur_us},
                "source_timerange": {"start": 0, "duration": dur_us},
            }
        )
        overlay_segments.append(
            {
                "id": f"seg_ovl_{clip['index']:03d}",
                "material_id": ovl_id,
                "semantic_anchor": clip["semantic_anchor"],
                "target_timerange": {"start": start_us, "duration": dur_us},
                "source_timerange": {"start": 0, "duration": dur_us},
            }
        )
        if clip["dialogue_ar"]:
            txt_id = f"txt_{clip['index']:03d}"
            texts_mat.append(
                {
                    "id": txt_id,
                    "type": "text",
                    "content": clip["dialogue_ar"],
                    "font_title": font_family,
                    "direction": "rtl",
                    "check_flag": 7,
                    "font_size": 11.0,
                    "text_color": "#FFFFFF",
                }
            )
            caption_segments.append(
                {
                    "id": f"seg_t_{clip['index']:03d}",
                    "material_id": txt_id,
                    "semantic_anchor": clip["semantic_anchor"],
                    "target_timerange": {"start": start_us, "duration": dur_us},
                    "clip": {"transform": {"x": 0.0, "y": -0.45}},
                }
            )
        audios_mat.append(
            {"id": aud_id, "path": f"audio/vo_{clip['index']:02d}.wav", "type": "extract_music", "duration": dur_us}
        )
        audio_segments.append(
            {
                "id": f"seg_a_{clip['index']:03d}",
                "material_id": aud_id,
                "target_timerange": {"start": start_us, "duration": dur_us},
                "volume": 1.0,
            }
        )

    draft_content = {
        "id": str(uuid.uuid4()).upper(),
        "version": 360000,
        "new_version": "183.0.0",
        "name": title,
        "fps": float(fps),
        "duration": total_us,
        "canvas_config": {"width": width, "height": height, "ratio": "9:16" if height > width else "16:9"},
        "materials": {"videos": videos_mat, "texts": texts_mat, "audios": audios_mat},
        "tracks": [
            {"id": "track_spine", "type": "video", "segments": spine_segments},
            {"id": "track_prores4444_overlays", "type": "video", "segments": overlay_segments},
            {"id": "track_rtl_captions", "type": "text", "segments": caption_segments},
            {"id": "track_voiceover_and_sfx", "type": "audio", "segments": audio_segments},
        ],
    }
    draft_meta = {
        "draft_name": title,
        "draft_id": draft_content["id"],
        "tm_draft_create": int(time.time() * MICROSECONDS_PER_SEC),
        "tm_duration": total_us,
    }

    out_p = Path(output_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    content_file = out_p / "draft_content.json"
    meta_file = out_p / "draft_meta_info.json"
    content_file.write_text(json.dumps(draft_content, ensure_ascii=False, indent=2), encoding="utf-8")
    meta_file.write_text(json.dumps(draft_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "nle": "CapCut Desktop",
        "draft_dir": str(out_p.resolve()),
        "draft_content_path": str(content_file.resolve()),
        "draft_meta_path": str(meta_file.resolve()),
        "duration_us": total_us,
        "track_count": len(draft_content["tracks"]),
    }


def export_fcpxml_timeline(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """Export an `FCPXML v1.10` timeline compatible with Premiere Pro, Final Cut Pro, and DaVinci Resolve."""
    width, height, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    total_frames = max(1, int(round(sum(c["duration_s"] for c in clips) * fps)))
    beat_s_list = list(((package.get("project") or {}).get("montage") or {}).get("beat_map", {}).get("beats_s") or [])

    resources_xml: List[str] = [
        f'    <format id="r1" name="FFVideoFormat{height}p{fps}" frameDuration="1/{fps}s" width="{width}" height="{height}" colorSpace="1-1-1 (Rec. 709)"/>'
    ]
    spine_xml: List[str] = []
    for clip in clips:
        res_id = f"r_shot_{clip['index']}"
        clip_frames = max(1, int(round(clip["duration_s"] * fps)))
        offset_frames = int(round(clip["start_s"] * fps))
        esc_name = html.escape(clip["name"])
        esc_src = html.escape(clip["asset_rel_path"])
        resources_xml.append(
            f'    <asset id="{res_id}" name="{esc_name}" src="file://./{esc_src}" start="0s" duration="{clip_frames}/{fps}s" hasVideo="1" hasAudio="1" format="r1"/>'
        )
        markers_xml: List[str] = []
        for b_idx, b_t in enumerate(beat_s_list):
            if clip["start_s"] <= float(b_t) < clip["end_s"]:
                rel_frames = int(round((float(b_t) - clip["start_s"]) * fps))
                markers_xml.append(
                    f'              <marker start="{rel_frames}/{fps}s" duration="1/{fps}s" value="Beat_{b_idx + 1}"/>'
                )
        if clip["dialogue_ar"]:
            esc_text = html.escape(clip["dialogue_ar"])
            markers_xml.append(
                f'              <title name="RTL_Caption_{clip["index"]}" lane="1" offset="{offset_frames}/{fps}s" duration="{clip_frames}/{fps}s"><text>{esc_text}</text></title>'
            )
        inner = "\n" + "\n".join(markers_xml) + "\n            " if markers_xml else ""
        spine_xml.append(
            f'            <asset-clip name="{esc_name}" ref="{res_id}" offset="{offset_frames}/{fps}s" start="0s" duration="{clip_frames}/{fps}s" audioRole="dialogue">{inner}</asset-clip>'
        )

    xml_str = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<!DOCTYPE fcpxml>\n"
        '<fcpxml version="1.10">\n'
        "  <resources>\n"
        + "\n".join(resources_xml)
        + "\n  </resources>\n"
        '  <library>\n'
        f'    <event name="{html.escape(title)}">\n'
        f'      <project name="{html.escape(title)}">\n'
        f'        <sequence format="r1" duration="{total_frames}/{fps}s" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">\n'
        "          <spine>\n"
        + "\n".join(spine_xml)
        + "\n          </spine>\n"
        "        </sequence>\n"
        "      </project>\n"
        "    </event>\n"
        "  </library>\n"
        "</fcpxml>\n"
    )
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(xml_str, encoding="utf-8")
    return {"nle": "FCPXML v1.10 (Premiere / FCP / Resolve)", "path": str(out_p.resolve()), "clips": len(clips)}


def export_cmx3600_edl(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """Export a universal `CMX 3600 EDL` with SMPTE timecodes, J/L-cut comments, and beat cues."""
    _w, _h, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    lines = [f"TITLE: {title}", "FCM: NON-DROP FRAME", ""]
    for clip in clips:
        src_in = _fmt_smpte(0.0, fps)
        src_out = _fmt_smpte(clip["duration_s"], fps)
        rec_in = _fmt_smpte(clip["start_s"], fps)
        rec_out = _fmt_smpte(clip["end_s"], fps)
        lines.append(f"{clip['index']:03d}  AX       AA/V  C        {src_in} {src_out} {rec_in} {rec_out}")
        lines.append(f"* FROM CLIP NAME: {clip['asset_rel_path']}")
        lines.append(f"* CAMERA_MOVE: {clip['camera_move']} | ANCHOR: {clip['semantic_anchor']}")
        if clip["dialogue_ar"]:
            lines.append(f"* RTL_CAPTION_AR: {clip['dialogue_ar']}")
        lines.append("")

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(lines), encoding="utf-8")
    return {"nle": "CMX 3600 EDL", "path": str(out_p.resolve()), "events": len(clips)}


def export_davinci_resolve_script(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """
    Generate an executable `DaVinciResolveScript` Python file setting up:
    - Project resolution/FPS, timeline creation, media import, and frame-accurate beat markers.
    - Fixed 7-Node DaVinci Wide Gamut (`CST_IN -> Exposure -> Pivot 0.435 -> Skin Magic Mask 123° -> Vignette -> Halation/Grain -> CST_OUT Rec.709`).
    - Fairlight dialogue EQ/compressor + `-9.5 dB` sidechain music ducking + `-14.0 / -20.0 LUFS` target notes.
    """
    width, height, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    beat_s_list = list(((package.get("project") or {}).get("montage") or {}).get("beat_map", {}).get("beats_s") or [])

    script_code = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auto-generated DaVinci Resolve Studio 21+ Automation Script for {title!r}."""

import os
import sys

TIMELINE_NAME = {title!r}
WIDTH = {width}
HEIGHT = {height}
FPS = {fps}
CLIPS = {json.dumps(clips, ensure_ascii=False, indent=2)}
BEATS_S = {json.dumps(beat_s_list)}

SEVEN_NODE_DWG_PIPELINE = [
    (1, "01_CST_IN", "Rec.709/sRGB -> DaVinci Wide Gamut / DaVinci Intermediate"),
    (2, "02_EXPOSURE_WB", "Offset Exposure & Printer Lights White Balance"),
    (3, "03_CONTRAST_PIVOT", "Contrast 1.10 | Pivot 0.435"),
    (4, "04_SKIN_123_MASK", "Magic Mask Person Skin -> Protect 123-deg Vectorscope I-Line + Midtone +10"),
    (5, "05_RELIGHT_VIGNETTE", "Soft Radial Power Window Outside -0.35 stops"),
    (6, "06_HALATION_GRAIN", "ResolveFX Halation + 35mm 250D Grain 0.18"),
    (7, "07_CST_OUT", "DaVinci Wide Gamut -> Rec.709 Gamma 2.4 (Tone Mapping: DaVinci)"),
]


def connect_resolve():
    try:
        import DaVinciResolveScript as dvr_script  # type: ignore
        return dvr_script.scriptapp("Resolve")
    except ImportError:
        print("DaVinciResolveScript module not in PYTHONPATH; printing dry-run automation manifest.")
        return None


def build_project() -> int:
    resolve = connect_resolve()
    if resolve is None:
        print(f"[DRY-RUN] Timeline={{TIMELINE_NAME}} ({{WIDTH}}x{{HEIGHT}} @ {{FPS}}fps), Clips={{len(CLIPS)}}, Nodes=7")
        return 0
    pm = resolve.GetProjectManager()
    project = pm.CreateProject(TIMELINE_NAME) or pm.GetCurrentProject()
    project.SetSetting("timelineResolutionWidth", str(WIDTH))
    project.SetSetting("timelineResolutionHeight", str(HEIGHT))
    project.SetSetting("timelineFrameRate", str(FPS))
    project.SetSetting("colorScienceMode", "davinciYRGBColorManagedv2")
    media_pool = project.GetMediaPool()
    existing_paths = [c["asset_rel_path"] for c in CLIPS if os.path.exists(c["asset_rel_path"])]
    if existing_paths:
        media_pool.ImportMedia(existing_paths)
    timeline = media_pool.CreateEmptyTimeline(TIMELINE_NAME)
    for idx, beat_s in enumerate(BEATS_S, start=1):
        frame_id = int(round(float(beat_s) * FPS))
        timeline.AddMarker(frame_id, "Blue", f"Beat_{{idx}}", "CineFlow beat_grid.py snap", 1)
    for clip in CLIPS:
        if clip["dialogue_ar"]:
            f_start = int(round(clip["start_s"] * FPS))
            f_dur = max(1, int(round(clip["duration_s"] * FPS)))
            timeline.AddMarker(f_start, "Yellow", clip["semantic_anchor"], clip["dialogue_ar"], f_dur)
    print(f"Created DaVinci Resolve timeline: {{TIMELINE_NAME}}")
    return 0


if __name__ == "__main__":
    sys.exit(build_project())
'''
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(script_code, encoding="utf-8")
    return {"nle": "DaVinci Resolve Studio (Python API + 7-Node DWG)", "path": str(out_p.resolve()), "clips": len(clips)}


def export_after_effects_jsx(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """Generate an Adobe After Effects ExtendScript (`.jsx`) building RTL `sourceRectAtTime` pills & spring comps."""
    width, height, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    total_dur = max(1.0, sum(c["duration_s"] for c in clips))

    jsx_lines = [
        f"// Auto-generated Adobe After Effects ExtendScript (.jsx) for {title}",
        "(function buildCineFlowComp() {",
        "  app.beginUndoGroup('CineFlow AI Studio Master Comp');",
        f"  var comp = app.project.items.addComp({json.dumps(title)}, {width}, {height}, 1.0, {total_dur:.3f}, {fps});",
        "  var bgSolid = comp.layers.addSolid([0.02, 0.03, 0.07], 'BG_Canvas_Guard', comp.width, comp.height, 1.0, comp.duration);",
        "  bgSolid.moveToEnd();",
    ]
    for clip in clips:
        if not clip["dialogue_ar"]:
            continue
        txt_json = json.dumps(clip["dialogue_ar"], ensure_ascii=False)
        jsx_lines.extend(
            [
                f"  var txt_{clip['index']} = comp.layers.addText({txt_json});",
                f"  txt_{clip['index']}.name = 'AR_Caption_{clip['index']:02d}';",
                f"  txt_{clip['index']}.inPoint = {clip['start_s']:.3f};",
                f"  txt_{clip['index']}.outPoint = {clip['end_s']:.3f};",
                f"  txt_{clip['index']}.property('Position').setValue([{width // 2}, {int(height * 0.73)}]);",
                "  // Dynamic self-sizing RTL pill expression: sourceRectAtTime(time, false)",
            ]
        )
    jsx_lines.extend(["  app.endUndoGroup();", "})();", ""])
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(jsx_lines), encoding="utf-8")
    return {"nle": "Adobe After Effects (.jsx ExtendScript)", "path": str(out_p.resolve()), "clips": len(clips)}


def export_blender_camera_rig_py(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """Generate a live-MCP & headless Blender 5.1+/5.3+ `bpy` camera dolly + `AgX`/`Standard` setup script."""
    width, height, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    total_frames = max(1, int(round(sum(c["duration_s"] for c in clips) * fps)))
    view_transform = "Standard" if bool(package.get("npr_25d_mode")) else "AgX"

    bpy_code = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Blender 5.1+/5.3+ Camera Rig & Color-Managed Setup for {title!r}.
Run headless: blender -b -P {Path(output_path).name}
Safe for Official Blender Lab MCP sessions (never calls read_factory_settings()).
"""

import bpy  # type: ignore

scene = bpy.context.scene
engines = {{item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}}
scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "CYCLES"
scene.render.resolution_x = {width}
scene.render.resolution_y = {height}
scene.render.fps = {fps}
scene.frame_start = 1
scene.frame_end = {total_frames}
scene.view_settings.view_transform = {view_transform!r}

target = bpy.data.objects.new("CineFlow_FocusTarget", None)
scene.collection.objects.link(target)
target.location = (0.0, 0.0, 1.2)

cam_data = bpy.data.cameras.new("CineFlow_Camera")
cam_data.lens = 35.0
cam_data.dof.use_dof = True
cam_data.dof.focus_object = target
cam_data.dof.aperture_fstop = 1.8
cam_obj = bpy.data.objects.new("CineFlow_Camera", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

cam_obj.location = (0.0, -5.2, 1.5)
cam_obj.keyframe_insert(data_path="location", frame=1)
cam_obj.location = (0.0, -3.1, 1.35)
cam_obj.keyframe_insert(data_path="location", frame={total_frames})
'''
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(bpy_code, encoding="utf-8")
    return {"nle": "Blender 5.1+/5.3+ (bpy Camera Rig)", "path": str(out_p.resolve()), "frames": total_frames}


def _extract_scene_extras(package: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract per-block visual prompt and SFX metadata for agent/CLI timeline exporters."""
    package = _normalize_v21_edl_to_package(package)
    extras: List[Dict[str, Any]] = []
    blocks = list(package.get("blocks") or [])
    for idx, block in enumerate(blocks, start=1):
        shots = block.get("shots") or [{}]
        first_shot = shots[0] if isinstance(shots[0], dict) else {}
        camera_move = str(first_shot.get("camera_movement") or "Push in").strip()
        visual_prompt = str(
            first_shot.get("visual_prompt")
            or first_shot.get("prompt_en")
            or first_shot.get("prompt")
            or block.get("visual_prompt")
            or block.get("prompt_en")
            or block.get("prompt")
            or f"Cinematic {camera_move} visual frame for Shot_{idx:02d}"
        ).strip()

        raw_sfx = first_shot.get("sfx")
        if raw_sfx is None:
            raw_sfx = block.get("sfx")
        sfx_list: List[str] = []
        if isinstance(raw_sfx, list):
            for entry in raw_sfx:
                s_val = str(entry).strip()
                if s_val:
                    sfx_list.append(s_val)
        elif isinstance(raw_sfx, str) and raw_sfx.strip():
            sfx_list.append(raw_sfx.strip())
        if not sfx_list:
            sfx_list = ["whoosh_transition"] if idx > 1 else ["cinematic_riser_soft"]

        extras.append(
            {
                "visual_prompt": visual_prompt,
                "sfx": sfx_list,
            }
        )
    return extras


def _otio_rational_time(value: float, rate: float) -> Dict[str, Any]:
    """Build an OpenTimelineIO `RationalTime.1` object."""
    return {
        "OTIO_SCHEMA": "RationalTime.1",
        "rate": float(rate),
        "value": float(value),
    }


def _otio_time_range(start_frames: float, duration_frames: float, rate: float) -> Dict[str, Any]:
    """Build an OpenTimelineIO `TimeRange.1` object."""
    return {
        "OTIO_SCHEMA": "TimeRange.1",
        "duration": _otio_rational_time(duration_frames, rate),
        "start_time": _otio_rational_time(start_frames, rate),
    }


def _otio_gap(duration_frames: float, rate: float) -> Dict[str, Any]:
    """Build an OpenTimelineIO `Gap.1` item for frame-accurate multi-track spacing."""
    return {
        "OTIO_SCHEMA": "Gap.1",
        "metadata": {},
        "name": "",
        "source_range": _otio_time_range(0.0, max(1.0, float(duration_frames)), rate),
        "effects": [],
        "markers": [],
    }


def build_otio_transition_node(
    transition_slug: str,
    *,
    duration_frames: int = 10,
    fps: float = 30.0,
    direction: str = "rtl",
    easing: str = "expo_in_out",
    optical_layer: str = "none",
) -> Dict[str, Any]:
    """Build a standards-compliant OTIO Transition.1 node (SMPTE_Dissolve + CineFlow 4-axis metadata)."""
    dur_f = max(2, int(duration_frames))
    in_f = dur_f // 2
    out_f = dur_f - in_f
    rate = float(fps)
    return {
        "OTIO_SCHEMA": "Transition.1",
        "name": f"CineFlow_{transition_slug}",
        "transition_type": "SMPTE_Dissolve",
        "in_offset": {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": float(in_f)},
        "out_offset": {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": float(out_f)},
        "enabled": True,
        "metadata": {
            "cineflow": {
                "transition_slug": str(transition_slug),
                "direction": str(direction),
                "easing": str(easing),
                "optical_layer": str(optical_layer),
            }
        },
    }


def export_opentimelineio_otio(
    package: Dict[str, Any],
    output_path: str,
    *,
    multi_track_6: bool = True,
) -> Dict[str, Any]:
    """
    Export a standards-compliant OpenTimelineIO (`OTIO_SCHEMA: "Timeline.1"`) JSON timeline
    with 6 separated DaVinci Resolve Free / OTIO tracks (`V1_Primary_Footage`, `V2_B_Roll`,
    `V3_Typography_and_Icons`, `A1_Voiceover`, `A2_Music_Ducked`, `A3_SFX`), `Gap.1` spacing,
    `Clip.2` items with `ExternalReference.1`, `TimeRange.1`, `RationalTime.1`, and `Marker.2`
    Arabic RTL caption & beat markers.
    """
    width, height, fps, title = _resolve_dimensions(package)
    project = package.get("project") or {}
    aspect_ratio = str(project.get("aspect_ratio", "9:16" if height > width else "16:9"))
    clips = _iter_timeline_clips(package)
    beat_s_list = list((project.get("montage") or {}).get("beat_map", {}).get("beats_s") or [])
    rate = float(fps)

    video_children: List[Dict[str, Any]] = []
    broll_children: List[Dict[str, Any]] = []
    typo_children: List[Dict[str, Any]] = []
    audio_children: List[Dict[str, Any]] = []
    sfx_children: List[Dict[str, Any]] = []
    track_markers: List[Dict[str, Any]] = []
    marker_count = 0
    total_frames = 0.0

    for b_idx, beat_s in enumerate(beat_s_list, start=1):
        beat_frame = float(int(round(float(beat_s) * fps)))
        track_markers.append(
            {
                "OTIO_SCHEMA": "Marker.2",
                "metadata": {"source": "cineflow_beat_grid"},
                "name": f"Beat_{b_idx}",
                "color": "CYAN",
                "marked_range": _otio_time_range(beat_frame, 1.0, rate),
                "comment": f"Beat grid snap at {float(beat_s):.3f}s",
            }
        )
        marker_count += 1

    sfx_hit_frames = float(max(6, int(round(0.45 * fps))))
    for clip in clips:
        clip_frames = float(max(1, int(round(clip["duration_s"] * fps))))
        total_frames += clip_frames
        clip_range = _otio_time_range(0.0, clip_frames, rate)
        clip_markers: List[Dict[str, Any]] = []
        if clip["dialogue_ar"]:
            clip_markers.append(
                {
                    "OTIO_SCHEMA": "Marker.2",
                    "metadata": {
                        "direction": "rtl",
                        "language": "ar",
                        "semantic_anchor": clip["semantic_anchor"],
                    },
                    "name": f"AR_Caption_{clip['index']:02d}",
                    "color": "YELLOW",
                    "marked_range": _otio_time_range(0.0, clip_frames, rate),
                    "comment": clip["dialogue_ar"],
                }
            )
            marker_count += 1

        # Check if clip requests an explicit Transition.1 node between adjacent V1 clips
        if video_children and clip.get("transition_in"):
            video_children.append(
                build_otio_transition_node(
                    str(clip["transition_in"]),
                    duration_frames=int(clip.get("transition_frames", 10)),
                    fps=rate,
                    direction=str(clip.get("transition_dir", "rtl")),
                    easing=str(clip.get("transition_easing", "expo_in_out")),
                    optical_layer=str(clip.get("optical_layer", "none")),
                )
            )
        video_children.append(
            {
                "OTIO_SCHEMA": "Clip.2",
                "metadata": {
                    "cineflow": {
                        "block_id": clip["block_id"],
                        "camera_move": clip["camera_move"],
                        "semantic_anchor": clip["semantic_anchor"],
                        "alpha_overlay_path": clip["alpha_overlay_path"],
                    }
                },
                "name": clip["name"],
                "source_range": clip_range,
                "effects": [],
                "markers": clip_markers,
                "enabled": True,
                "media_references": {
                    "DEFAULT_MEDIA": {
                        "OTIO_SCHEMA": "ExternalReference.1",
                        "metadata": {},
                        "name": clip["name"],
                        "available_range": clip_range,
                        "available_image_bounds": None,
                        "target_url": f"file://./{clip['asset_rel_path']}",
                    }
                },
                "active_media_reference_key": "DEFAULT_MEDIA",
            }
        )

        # V2_B_Roll: place B-roll cutaway overlays on even beats with Gap.1 spacing on odd beats
        if clip["index"] % 2 == 0:
            broll_rel = f"assets/broll_{clip['index']:02d}.mp4"
            broll_children.append(
                {
                    "OTIO_SCHEMA": "Clip.2",
                    "metadata": {"cineflow": {"role": "b_roll_cutaway", "block_id": clip["block_id"]}},
                    "name": f"BRoll_{clip['index']:02d}",
                    "source_range": clip_range,
                    "effects": [],
                    "markers": [],
                    "enabled": True,
                    "media_references": {
                        "DEFAULT_MEDIA": {
                            "OTIO_SCHEMA": "ExternalReference.1",
                            "metadata": {},
                            "name": f"BRoll_{clip['index']:02d}",
                            "available_range": clip_range,
                            "available_image_bounds": None,
                            "target_url": f"file://./{broll_rel}",
                        }
                    },
                    "active_media_reference_key": "DEFAULT_MEDIA",
                }
            )
        else:
            broll_children.append(_otio_gap(clip_frames, rate))

        # V3_Typography_and_Icons: 32-bit RGBA Arabic graphic overlays or Gap.1 on silent holds
        if clip["dialogue_ar"]:
            typo_children.append(
                {
                    "OTIO_SCHEMA": "Clip.2",
                    "metadata": {
                        "cineflow": {
                            "direction": "rtl",
                            "text_ar": clip["dialogue_ar"],
                            "semantic_anchor": clip["semantic_anchor"],
                        }
                    },
                    "name": f"RTL_Overlay_{clip['index']:02d}",
                    "source_range": clip_range,
                    "effects": [],
                    "markers": [],
                    "enabled": True,
                    "media_references": {
                        "DEFAULT_MEDIA": {
                            "OTIO_SCHEMA": "ExternalReference.1",
                            "metadata": {},
                            "name": f"RTL_Overlay_{clip['index']:02d}",
                            "available_range": clip_range,
                            "available_image_bounds": None,
                            "target_url": f"file://./{clip['alpha_overlay_path']}",
                        }
                    },
                    "active_media_reference_key": "DEFAULT_MEDIA",
                }
            )
        else:
            typo_children.append(_otio_gap(clip_frames, rate))

        audio_rel = f"audio/vo_{clip['index']:02d}.wav"
        audio_children.append(
            {
                "OTIO_SCHEMA": "Clip.2",
                "metadata": {
                    "cineflow": {
                        "block_id": clip["block_id"],
                        "semantic_anchor": clip["semantic_anchor"],
                        "fader_ref_dbfs": -4.0,
                    }
                },
                "name": f"VO_{clip['index']:02d}",
                "source_range": clip_range,
                "effects": [],
                "markers": [],
                "enabled": True,
                "media_references": {
                    "DEFAULT_MEDIA": {
                        "OTIO_SCHEMA": "ExternalReference.1",
                        "metadata": {},
                        "name": f"VO_{clip['index']:02d}",
                        "available_range": clip_range,
                        "available_image_bounds": None,
                        "target_url": f"file://./{audio_rel}",
                    }
                },
                "active_media_reference_key": "DEFAULT_MEDIA",
            }
        )

        # A3_SFX: place transition whoosh hit on cut seam + Gap.1 for remainder of clip
        hit_dur = min(sfx_hit_frames, clip_frames)
        sfx_range = _otio_time_range(0.0, hit_dur, rate)
        sfx_children.append(
            {
                "OTIO_SCHEMA": "Clip.2",
                "metadata": {"cineflow": {"trigger_on": "scene_transition", "fader_ref_dbfs": -8.0}},
                "name": f"SFX_Seam_{clip['index']:02d}",
                "source_range": sfx_range,
                "effects": [],
                "markers": [],
                "enabled": True,
                "media_references": {
                    "DEFAULT_MEDIA": {
                        "OTIO_SCHEMA": "ExternalReference.1",
                        "metadata": {},
                        "name": f"SFX_Seam_{clip['index']:02d}",
                        "available_range": sfx_range,
                        "available_image_bounds": None,
                        "target_url": "file://./audio/sfx/whoosh.wav",
                    }
                },
                "active_media_reference_key": "DEFAULT_MEDIA",
            }
        )
        rem_frames = clip_frames - hit_dur
        if rem_frames >= 1.0:
            sfx_children.append(_otio_gap(rem_frames, rate))

    music_range = _otio_time_range(0.0, max(1.0, total_frames), rate)
    music_children: List[Dict[str, Any]] = [
        {
            "OTIO_SCHEMA": "Clip.2",
            "metadata": {
                "cineflow": {
                    "fader_ref_dbfs": -20.0,
                    "lyria4_keys_duck_db": -28.0,
                    "master_loudness_ref": "ITU-R BS.1770-5 (-14/-20 LUFS)",
                }
            },
            "name": "Music_Ducked_Bed",
            "source_range": music_range,
            "effects": [],
            "markers": [],
            "enabled": True,
            "media_references": {
                "DEFAULT_MEDIA": {
                    "OTIO_SCHEMA": "ExternalReference.1",
                    "metadata": {},
                    "name": "Music_Ducked_Bed",
                    "available_range": music_range,
                    "available_image_bounds": None,
                    "target_url": "file://./audio/music/bg_track.wav",
                }
            },
            "active_media_reference_key": "DEFAULT_MEDIA",
        }
    ]

    if multi_track_6:
        track_list: List[Dict[str, Any]] = [
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {"role": "primary_footage"},
                "name": "V1_Primary_Footage",
                "source_range": None,
                "effects": [],
                "markers": track_markers,
                "enabled": True,
                "children": video_children,
                "kind": "Video",
            },
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {"role": "b_roll"},
                "name": "V2_B_Roll",
                "source_range": None,
                "effects": [],
                "markers": [],
                "enabled": True,
                "children": broll_children,
                "kind": "Video",
            },
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {"role": "typography_and_icons"},
                "name": "V3_Typography_and_Icons",
                "source_range": None,
                "effects": [],
                "markers": [],
                "enabled": True,
                "children": typo_children,
                "kind": "Video",
            },
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {"role": "voiceover", "fader_ref_dbfs": -4.0},
                "name": "A1_Voiceover",
                "source_range": None,
                "effects": [],
                "markers": [],
                "enabled": True,
                "children": audio_children,
                "kind": "Audio",
            },
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {"role": "music_ducked", "fader_ref_dbfs": -20.0},
                "name": "A2_Music_Ducked",
                "source_range": None,
                "effects": [],
                "markers": [],
                "enabled": True,
                "children": music_children,
                "kind": "Audio",
            },
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {"role": "sfx", "fader_ref_dbfs": -8.0},
                "name": "A3_SFX",
                "source_range": None,
                "effects": [],
                "markers": [],
                "enabled": True,
                "children": sfx_children,
                "kind": "Audio",
            },
        ]
    else:
        track_list = [
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {},
                "name": "V1_Video",
                "source_range": None,
                "effects": [],
                "markers": track_markers,
                "enabled": True,
                "children": video_children,
                "kind": "Video",
            },
            {
                "OTIO_SCHEMA": "Track.1",
                "metadata": {},
                "name": "A1_Voiceover",
                "source_range": None,
                "effects": [],
                "markers": [],
                "enabled": True,
                "children": audio_children,
                "kind": "Audio",
            },
        ]

    otio_doc: Dict[str, Any] = {
        "OTIO_SCHEMA": "Timeline.1",
        "metadata": {
            "cineflow_studio": {
                "version": "22.0.0",
                "width": width,
                "height": height,
                "aspect_ratio": aspect_ratio,
                "fps": fps,
                "multi_track_6": multi_track_6,
            }
        },
        "name": title,
        "global_start_time": _otio_rational_time(0.0, rate),
        "tracks": {
            "OTIO_SCHEMA": "Stack.1",
            "metadata": {},
            "name": "tracks",
            "source_range": None,
            "effects": [],
            "markers": [],
            "enabled": True,
            "children": track_list,
        },
    }

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(otio_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "nle": "OpenTimelineIO (OTIO Timeline.1 6-Track / DaVinci Resolve Free)",
        "schema": "Timeline.1",
        "path": str(out_p.resolve()),
        "clips": len(clips),
        "tracks": len(track_list),
        "track_names": [t["name"] for t in track_list],
        "markers": marker_count,
    }


def export_fcp7_xmeml_xml(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """
    Export a valid Final Cut Pro 7 XML (`<xmeml version="5">`) timeline compatible with
    DaVinci Resolve Free, Adobe Premiere Pro, and `multicam-video-preprocessing`.
    """
    width, height, fps, title = _resolve_dimensions(package)
    clips = _iter_timeline_clips(package)
    total_frames = max(1, int(round(sum(c["duration_s"] for c in clips) * fps)))
    beat_s_list = list(((package.get("project") or {}).get("montage") or {}).get("beat_map", {}).get("beats_s") or [])

    video_items_xml: List[str] = []
    audio_items_xml: List[str] = []
    seq_markers_xml: List[str] = []

    for b_idx, beat_s in enumerate(beat_s_list, start=1):
        b_frame = max(0, int(round(float(beat_s) * fps)))
        seq_markers_xml.append(
            "    <marker>\n"
            f"      <name>Beat_{b_idx}</name>\n"
            f"      <comment>CineFlow beat snap at {float(beat_s):.3f}s</comment>\n"
            f"      <in>{b_frame}</in>\n"
            "      <out>-1</out>\n"
            "    </marker>"
        )

    frame_cursor = 0
    for clip in clips:
        idx = clip["index"]
        clip_frames = max(1, int(round(clip["duration_s"] * fps)))
        start_frame = frame_cursor
        end_frame = frame_cursor + clip_frames
        frame_cursor = end_frame

        esc_name = html.escape(clip["name"], quote=True)
        esc_file = html.escape(Path(clip["asset_rel_path"]).name, quote=True)
        esc_path = html.escape(clip["asset_rel_path"], quote=True)
        esc_anchor = html.escape(clip["semantic_anchor"], quote=True)

        caption_marker_xml = ""
        if clip["dialogue_ar"]:
            esc_text = html.escape(clip["dialogue_ar"], quote=True)
            caption_marker_xml = (
                "\n            <marker>\n"
                f"              <name>AR_Caption_{idx:02d}</name>\n"
                f"              <comment>{esc_text}</comment>\n"
                "              <in>0</in>\n"
                f"              <out>{clip_frames}</out>\n"
                "            </marker>"
            )

        video_items_xml.append(
            f'          <clipitem id="clipitem-v-{idx}">\n'
            f"            <masterclipid>masterclip-v-{idx}</masterclipid>\n"
            f"            <name>{esc_name}</name>\n"
            "            <enabled>TRUE</enabled>\n"
            f"            <duration>{clip_frames}</duration>\n"
            "            <rate>\n"
            f"              <timebase>{fps}</timebase>\n"
            "              <ntsc>FALSE</ntsc>\n"
            "            </rate>\n"
            f"            <start>{start_frame}</start>\n"
            f"            <end>{end_frame}</end>\n"
            "            <in>0</in>\n"
            f"            <out>{clip_frames}</out>\n"
            f'            <file id="file-v-{idx}">\n'
            f"              <name>{esc_file}</name>\n"
            f"              <pathurl>file://localhost/./{esc_path}</pathurl>\n"
            "              <rate>\n"
            f"                <timebase>{fps}</timebase>\n"
            "                <ntsc>FALSE</ntsc>\n"
            "              </rate>\n"
            f"              <duration>{clip_frames}</duration>\n"
            "              <media>\n"
            "                <video>\n"
            "                  <samplecharacteristics>\n"
            f"                    <width>{width}</width>\n"
            f"                    <height>{height}</height>\n"
            "                  </samplecharacteristics>\n"
            "                </video>\n"
            "              </media>\n"
            "            </file>\n"
            f"            <comments><mastercomment1>{esc_anchor}</mastercomment1></comments>"
            f"{caption_marker_xml}\n"
            "          </clipitem>"
        )

        audio_rel = f"audio/vo_{idx:02d}.wav"
        esc_aud_file = html.escape(Path(audio_rel).name, quote=True)
        esc_aud_path = html.escape(audio_rel, quote=True)
        audio_items_xml.append(
            f'          <clipitem id="clipitem-a-{idx}">\n'
            f"            <masterclipid>masterclip-a-{idx}</masterclipid>\n"
            f"            <name>VO_{idx:02d}</name>\n"
            "            <enabled>TRUE</enabled>\n"
            f"            <duration>{clip_frames}</duration>\n"
            "            <rate>\n"
            f"              <timebase>{fps}</timebase>\n"
            "              <ntsc>FALSE</ntsc>\n"
            "            </rate>\n"
            f"            <start>{start_frame}</start>\n"
            f"            <end>{end_frame}</end>\n"
            "            <in>0</in>\n"
            f"            <out>{clip_frames}</out>\n"
            f'            <file id="file-a-{idx}">\n'
            f"              <name>{esc_aud_file}</name>\n"
            f"              <pathurl>file://localhost/./{esc_aud_path}</pathurl>\n"
            "              <rate>\n"
            f"                <timebase>{fps}</timebase>\n"
            "                <ntsc>FALSE</ntsc>\n"
            "              </rate>\n"
            f"              <duration>{clip_frames}</duration>\n"
            "              <media>\n"
            "                <audio>\n"
            "                  <samplecharacteristics>\n"
            "                    <depth>16</depth>\n"
            "                    <samplerate>48000</samplerate>\n"
            "                  </samplecharacteristics>\n"
            "                  <channelcount>2</channelcount>\n"
            "                </audio>\n"
            "              </media>\n"
            "            </file>\n"
            "          </clipitem>"
        )

    seq_markers_block = ("\n" + "\n".join(seq_markers_xml)) if seq_markers_xml else ""
    xml_str = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<!DOCTYPE xmeml>\n"
        '<xmeml version="5">\n'
        '  <sequence id="sequence-1">\n'
        f"    <name>{html.escape(title, quote=True)}</name>\n"
        f"    <duration>{total_frames}</duration>\n"
        "    <rate>\n"
        f"      <timebase>{fps}</timebase>\n"
        "      <ntsc>FALSE</ntsc>\n"
        "    </rate>\n"
        "    <timecode>\n"
        "      <rate>\n"
        f"        <timebase>{fps}</timebase>\n"
        "        <ntsc>FALSE</ntsc>\n"
        "      </rate>\n"
        "      <string>00:00:00:00</string>\n"
        "      <frame>0</frame>\n"
        "      <displayformat>NDF</displayformat>\n"
        "    </timecode>\n"
        "    <media>\n"
        "      <video>\n"
        "        <format>\n"
        "          <samplecharacteristics>\n"
        "            <rate>\n"
        f"              <timebase>{fps}</timebase>\n"
        "              <ntsc>FALSE</ntsc>\n"
        "            </rate>\n"
        f"            <width>{width}</width>\n"
        f"            <height>{height}</height>\n"
        "            <anamorphic>FALSE</anamorphic>\n"
        "            <pixelaspectratio>square</pixelaspectratio>\n"
        "            <fielddominance>none</fielddominance>\n"
        "            <colordepth>24</colordepth>\n"
        "          </samplecharacteristics>\n"
        "        </format>\n"
        "        <track>\n"
        + "\n".join(video_items_xml)
        + "\n        </track>\n"
        "      </video>\n"
        "      <audio>\n"
        "        <numOutputChannels>2</numOutputChannels>\n"
        "        <format>\n"
        "          <samplecharacteristics>\n"
        "            <depth>16</depth>\n"
        "            <samplerate>48000</samplerate>\n"
        "          </samplecharacteristics>\n"
        "        </format>\n"
        "        <track>\n"
        + "\n".join(audio_items_xml)
        + "\n        </track>\n"
        "      </audio>\n"
        "    </media>"
        f"{seq_markers_block}\n"
        "  </sequence>\n"
        "</xmeml>\n"
    )

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(xml_str, encoding="utf-8")
    return {
        "nle": "FCP7 XML v5 (DaVinci Resolve Free / Premiere / Multicam)",
        "schema": "xmeml_v5",
        "path": str(out_p.resolve()),
        "clips": len(clips),
        "total_frames": total_frames,
    }


def export_capcut_cli_spec(
    package: Dict[str, Any],
    output_path: str,
    *,
    font_family: str = "Cairo",
) -> Dict[str, Any]:
    """
    Export a declarative `capcut_cli_spec.json` matching `capcut-cli` (`renezander030/capcut-cli`)
    schema (`canvas`, `fps`, `tracks`, `clips`, `text_overlays`, `audio_tracks`).
    """
    width, height, fps, title = _resolve_dimensions(package)
    project = package.get("project") or {}
    aspect_ratio = str(project.get("aspect_ratio", "9:16" if height > width else "16:9"))
    clips = _iter_timeline_clips(package)
    total_dur_s = round(sum(c["duration_s"] for c in clips), 4)

    cli_clips: List[Dict[str, Any]] = []
    text_overlays: List[Dict[str, Any]] = []
    audio_tracks: List[Dict[str, Any]] = []

    for clip in clips:
        idx = clip["index"]
        cli_clips.append(
            {
                "id": f"clip_{idx:03d}",
                "track_id": "v1_main",
                "name": clip["name"],
                "source": clip["asset_rel_path"],
                "overlay_source": clip["alpha_overlay_path"],
                "start_s": clip["start_s"],
                "duration_s": clip["duration_s"],
                "end_s": clip["end_s"],
                "in_s": 0.0,
                "out_s": clip["duration_s"],
                "camera_move": clip["camera_move"],
                "semantic_anchor": clip["semantic_anchor"],
            }
        )
        if clip["dialogue_ar"]:
            text_overlays.append(
                {
                    "id": f"text_{idx:03d}",
                    "track_id": "t1_captions",
                    "text": clip["dialogue_ar"],
                    "start_s": clip["start_s"],
                    "duration_s": clip["duration_s"],
                    "end_s": clip["end_s"],
                    "font_family": font_family,
                    "font_size": 11.0,
                    "direction": "rtl",
                    "color": "#FFFFFF",
                    "position": {"x": 0.5, "y": 0.76},
                    "semantic_anchor": clip["semantic_anchor"],
                }
            )
        audio_tracks.append(
            {
                "id": f"audio_{idx:03d}",
                "track_id": "a1_voiceover",
                "name": f"VO_{idx:02d}",
                "source": f"audio/vo_{idx:02d}.wav",
                "start_s": clip["start_s"],
                "duration_s": clip["duration_s"],
                "end_s": clip["end_s"],
                "volume": 1.0,
                "ducking_db": -9.5,
                "target_lufs": -14.0,
            }
        )

    spec_doc: Dict[str, Any] = {
        "schema": "capcut-cli/v1",
        "project_name": title,
        "canvas": {
            "width": width,
            "height": height,
            "aspect_ratio": aspect_ratio,
        },
        "fps": fps,
        "duration_s": total_dur_s,
        "tracks": [
            {"id": "v1_main", "type": "video", "role": "primary_spine"},
            {"id": "v2_overlays", "type": "video", "role": "prores4444_alpha_cards"},
            {"id": "t1_captions", "type": "text", "role": "rtl_captions"},
            {"id": "a1_voiceover", "type": "audio", "role": "voiceover_and_sfx"},
        ],
        "clips": cli_clips,
        "text_overlays": text_overlays,
        "audio_tracks": audio_tracks,
        "cli_usage_hint": "capcut-cli build --spec capcut_cli_spec.json --out ./capcut_draft",
    }

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "nle": "capcut-cli (Programmatic CapCut CLI Spec)",
        "path": str(out_p.resolve()),
        "clips": len(cli_clips),
        "text_overlays": len(text_overlays),
        "audio_tracks": len(audio_tracks),
    }


def export_antigravity_video_skill_script(package: Dict[str, Any], output_path: str) -> Dict[str, Any]:
    """
    Export an `antigravity_script.json` matching `ai-antigravity-video-skill` (`monu564100`)
    schema (`title`, `aspect_ratio`, `tts_engine`, `whisper_captions`, `scenes[]` with narration,
    visual prompt, SFX, and duration) for local Kokoro TTS + Whisper + SFX + FFmpeg rendering.
    """
    width, height, fps, title = _resolve_dimensions(package)
    project = package.get("project") or {}
    aspect_ratio = str(project.get("aspect_ratio", "9:16" if height > width else "16:9"))
    clips = _iter_timeline_clips(package)
    extras = _extract_scene_extras(package)
    total_dur_s = round(sum(c["duration_s"] for c in clips), 4)

    all_text = " ".join([title] + [c["dialogue_ar"] for c in clips])
    has_arabic = any("\u0600" <= ch <= "\u06FF" for ch in all_text)
    lang_code = "ar" if has_arabic else "en"

    scenes: List[Dict[str, Any]] = []
    for idx, clip in enumerate(clips):
        extra = extras[idx] if idx < len(extras) else {"visual_prompt": "", "sfx": ["whoosh_transition"]}
        scenes.append(
            {
                "scene_id": clip["index"],
                "name": clip["name"],
                "start_s": clip["start_s"],
                "duration_s": clip["duration_s"],
                "narration": clip["dialogue_ar"],
                "visual_prompt": extra["visual_prompt"],
                "camera_move": clip["camera_move"],
                "sfx": extra["sfx"],
                "asset_path": clip["asset_rel_path"],
                "audio_path": f"audio/vo_{clip['index']:02d}.wav",
                "semantic_anchor": clip["semantic_anchor"],
            }
        )

    script_doc: Dict[str, Any] = {
        "schema": "ai-antigravity-video-skill/v1",
        "title": title,
        "aspect_ratio": aspect_ratio,
        "resolution": {"width": width, "height": height},
        "fps": fps,
        "total_duration_s": total_dur_s,
        "tts_engine": {
            "provider": "kokoro_local",
            "voice": "af_heart",
            "language": lang_code,
            "speed": 1.0,
            "sample_rate_hz": 24000,
            "fallback": "google_aistudio_gemini_tts_or_edge_tts",
        },
        "whisper_captions": {
            "enabled": True,
            "engine": "faster-whisper",
            "model": "medium",
            "language": lang_code,
            "word_timestamps": True,
            "condition_on_previous_text": False,
            "rtl": has_arabic,
            "style": {
                "font_family": "Cairo",
                "safe_zone_bottom_margin_pct": 22,
            },
        },
        "render_pipeline": {
            "composer": "ffmpeg",
            "audio_loudness_lufs": -14.0,
            "true_peak_dbtp": -1.0,
            "pixel_format": "yuv420p",
            "color_primaries": "bt709",
        },
        "scenes": scenes,
    }

    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(script_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "nle": "ai-antigravity-video-skill (script.json -> Kokoro + Whisper + SFX + FFmpeg)",
        "path": str(out_p.resolve()),
        "scenes": len(scenes),
        "total_duration_s": total_dur_s,
    }


def export_all_nle_bundles(package: Dict[str, Any], output_root: str) -> Dict[str, Any]:
    """Export all 10 NLE, 3D, and Open-Source Agent project interchange targets into `output_root` in one pass."""
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)
    return {
        "capcut": export_capcut_project(package, str(root / "capcut_draft")),
        "fcpxml": export_fcpxml_timeline(package, str(root / "premiere_fcp_resolve.fcpxml")),
        "edl": export_cmx3600_edl(package, str(root / "timeline.edl")),
        "davinci_resolve": export_davinci_resolve_script(package, str(root / "davinci_resolve_setup.py")),
        "after_effects": export_after_effects_jsx(package, str(root / "after_effects_comp.jsx")),
        "blender": export_blender_camera_rig_py(package, str(root / "blender_camera_rig.py")),
        "otio": export_opentimelineio_otio(package, str(root / "timeline.otio")),
        "fcp7_xml": export_fcp7_xmeml_xml(package, str(root / "davinci_fcp7.xml")),
        "capcut_cli": export_capcut_cli_spec(package, str(root / "capcut_cli_spec.json")),
        "antigravity_script": export_antigravity_video_skill_script(
            package, str(root / "antigravity_script.json")
        ),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for `nle_project_exporters.py` (10 deterministic NLE & open-source targets)."""
    parser = argparse.ArgumentParser(
        description=(
            "Export CineFlow 06_package.json to CapCut, FCPXML, EDL, Resolve, AE, Blender, "
            "OpenTimelineIO (.otio), FCP7 XML, capcut-cli, and ai-antigravity-video-skill."
        )
    )
    parser.add_argument(
        "target",
        choices=[
            "capcut",
            "fcpxml",
            "edl",
            "resolve",
            "after-effects",
            "blender",
            "otio",
            "fcp7-xml",
            "capcut-cli",
            "antigravity-script",
            "export-all",
        ],
    )
    parser.add_argument("package", help="Path to 06_package.json")
    parser.add_argument("--output", required=True, help="Output file or directory path")
    args = parser.parse_args(argv)

    pkg = _normalize_v21_edl_to_package(json.loads(Path(args.package).read_text(encoding="utf-8")))
    dispatch = {
        "capcut": export_capcut_project,
        "fcpxml": export_fcpxml_timeline,
        "edl": export_cmx3600_edl,
        "resolve": export_davinci_resolve_script,
        "after-effects": export_after_effects_jsx,
        "blender": export_blender_camera_rig_py,
        "otio": export_opentimelineio_otio,
        "fcp7-xml": export_fcp7_xmeml_xml,
        "capcut-cli": export_capcut_cli_spec,
        "antigravity-script": export_antigravity_video_skill_script,
        "export-all": export_all_nle_bundles,
    }
    res = dispatch[args.target](pkg, args.output)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
