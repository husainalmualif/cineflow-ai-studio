#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v15.0.0 — 21-Item (22-Tool) Open-Source Antigravity Video Editing Arsenal Hub.

100% pure Python 3.9+ stdlib module providing:
- Strict schema & completeness validation of `resources/open_source_21_tools_registry.json`
  (5 categories, 22 free/open-source tools, zero omissions).
- Arabic + English intent-aware routing recommending the optimal free/open-source Antigravity
  editing stack paired with exact CineFlow 10-format NLE exporter & CLI handoffs.
- Safe, deterministic `yt-dlp` + `ffprobe` + `ffmpeg` scene-cut & rhythm reverse-engineering
  pipeline builder to distill cut cadence, BPM, framing, and caption pacing into reusable
  CineFlow templates.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union
from urllib.parse import urlparse

REGISTRY_PATH: Path = (
    Path(__file__).resolve().parent.parent / "resources" / "open_source_21_tools_registry.json"
)

EXPECTED_CATEGORY_IDS: Tuple[str, ...] = (
    "integrated_agent_studios",
    "local_code_motion_engines",
    "timeline_bridges_and_nle_mcp",
    "free_desktop_nles",
    "core_free_cli_and_standards",
)

EXPECTED_CATEGORY_COUNTS: Dict[str, int] = {
    "integrated_agent_studios": 5,
    "local_code_motion_engines": 5,
    "timeline_bridges_and_nle_mcp": 6,
    "free_desktop_nles": 2,
    "core_free_cli_and_standards": 4,
}

REQUIRED_TOOL_FIELDS: Tuple[str, ...] = (
    "index",
    "id",
    "name",
    "category_id",
    "category_ar",
    "category_en",
    "url",
    "license_tier",
    "local_100_percent",
    "cineflow_exporter_or_bridge",
    "supported_formats",
    "keywords",
    "best_for_ar",
    "best_for_en",
    "workflow_hint",
)

VALID_LICENSE_TIERS: Tuple[str, ...] = (
    "open_source_free",
    "free_tier_available",
    "free_desktop",
)

# Intent routing rules: (trigger tokens, tool_ids to boost, boost points, exporter CLI targets)
_INTENT_ROUTING_RULES: Tuple[Tuple[Tuple[str, ...], Tuple[str, ...], int, Tuple[str, ...]], ...] = (
    (
        ("davinci", "resolve", "otio", "opentimelineio", "color", "grading", "fairlight", "دافنشي", "تلوين", "خط زمني"),
        ("davinci_resolve_free", "opentimelineio_otio", "multicam_video_preprocessing", "openfilm"),
        10,
        ("otio", "fcp7-xml", "fcpxml", "resolve"),
    ),
    (
        ("capcut", "tiktok", "reels", "shorts", "كاب كت", "كابكت", "تيك توك", "ريلز", "شورتس"),
        ("capcut_desktop_free", "capcut_cli", "vectcutapi_capcut_mcp", "video_use_and_video_edit_skill"),
        10,
        ("capcut", "capcut-cli"),
    ),
    (
        ("premiere", "adobe", "بريمير", "أدوبي", "ادوبي"),
        ("premiere_pro_mcp_antigravity", "opentimelineio_otio", "openfilm"),
        10,
        ("fcpxml", "fcp7-xml", "edl"),
    ),
    (
        ("multicam", "podcast", "interview", "fcp7", "xmeml", "بودكاست", "كاميرات متعددة", "مقابله", "مقابلة"),
        ("multicam_video_preprocessing", "davinci_resolve_free", "chatcut", "whisper_faster_whisper"),
        10,
        ("fcp7-xml", "otio", "edl"),
    ),
    (
        ("motion", "gsap", "html", "css", "hyperframes", "remotion", "react", "موشن", "تايبوجرافي", "انيميشن"),
        ("hyperframes", "remotion", "lemo_opuscar", "coanimator_coa_cli"),
        10,
        ("otio", "capcut"),
    ),
    (
        ("explainer", "vox", "kurzgesagt", "three.js", "3d", "educational", "academic", "شارح", "تعليمي", "اكاديمي", "أكاديمي", "فوكس"),
        ("explainer_video_doorlessai", "remotion", "hyperframes", "coanimator_coa_cli"),
        10,
        ("otio", "blender"),
    ),
    (
        ("script.json", "kokoro", "tts", "voiceover", "autonomous", "script", "تعليق صوتي", "نص الي فيديو", "سكربت"),
        ("ai_antigravity_video_skill", "whisper_faster_whisper", "ffmpeg_ffprobe", "orkas_videostudio"),
        10,
        ("antigravity-script", "otio"),
    ),
    (
        ("talking head", "silence", "jump cut", "whisper", "captions", "subtitles", "متحدث", "صمت", "تفريغ", "ترجمه", "ترجمة", "كابشن"),
        ("video_use_and_video_edit_skill", "whisper_faster_whisper", "ffmpeg_ffprobe", "chatcut"),
        9,
        ("capcut", "otio"),
    ),
    (
        ("studio", "agent", "orkas", "qualixar", "craft-flow", "flow", "mcp", "استوديو", "وكيل", "شامل"),
        ("orkas_videostudio", "antigravity_studio_qualixar", "craft_flow", "openfilm"),
        8,
        ("antigravity-script", "otio", "fcpxml"),
    ),
    (
        ("yt-dlp", "ytdlp", "youtube", "reference", "cadence", "reverse", "benchmark", "مرجعي", "تحليل", "يوتيوب", "قالب"),
        ("yt_dlp", "ffmpeg_ffprobe", "whisper_faster_whisper"),
        11,
        ("otio", "edl"),
    ),
)

_EXPORTER_COMMANDS: Dict[str, Dict[str, str]] = {
    "otio": {
        "target": "otio",
        "output_file": "out/timeline.otio",
        "command": "python scripts/nle_project_exporters.py otio 06_package.json --output out/timeline.otio",
        "best_for": "DaVinci Resolve Free, OpenTimelineIO, OpenFilm, Orkas-VideoStudio",
    },
    "fcp7-xml": {
        "target": "fcp7-xml",
        "output_file": "out/davinci_fcp7.xml",
        "command": "python scripts/nle_project_exporters.py fcp7-xml 06_package.json --output out/davinci_fcp7.xml",
        "best_for": "DaVinci Resolve Free, multicam-video-preprocessing, Premiere Pro",
    },
    "capcut": {
        "target": "capcut",
        "output_file": "out/capcut_draft/draft_content.json",
        "command": "python scripts/nle_project_exporters.py capcut 06_package.json --output out/capcut_draft",
        "best_for": "CapCut Desktop Free, VectCutAPI / capcut-mcp",
    },
    "capcut-cli": {
        "target": "capcut-cli",
        "output_file": "out/capcut_cli_spec.json",
        "command": "python scripts/nle_project_exporters.py capcut-cli 06_package.json --output out/capcut_cli_spec.json",
        "best_for": "capcut-cli (renezander030/capcut-cli), CapCut Desktop Free",
    },
    "antigravity-script": {
        "target": "antigravity-script",
        "output_file": "out/antigravity_script.json",
        "command": "python scripts/nle_project_exporters.py antigravity-script 06_package.json --output out/antigravity_script.json",
        "best_for": "ai-antigravity-video-skill (Kokoro TTS + Whisper + SFX + FFmpeg)",
    },
    "fcpxml": {
        "target": "fcpxml",
        "output_file": "out/premiere_fcp_resolve.fcpxml",
        "command": "python scripts/nle_project_exporters.py fcpxml 06_package.json --output out/premiere_fcp_resolve.fcpxml",
        "best_for": "DaVinci Resolve Free, Premiere Pro MCP, OpenFilm, ChatCut",
    },
    "edl": {
        "target": "edl",
        "output_file": "out/timeline.edl",
        "command": "python scripts/nle_project_exporters.py edl 06_package.json --output out/timeline.edl",
        "best_for": "Universal CMX 3600 NLE interchange & conform reference",
    },
    "resolve": {
        "target": "resolve",
        "output_file": "out/davinci_resolve_setup.py",
        "command": "python scripts/nle_project_exporters.py resolve 06_package.json --output out/davinci_resolve_setup.py",
        "best_for": "DaVinci Resolve Python API 7-Node DWG automation",
    },
    "blender": {
        "target": "blender",
        "output_file": "out/blender_camera_rig.py",
        "command": "python scripts/nle_project_exporters.py blender 06_package.json --output out/blender_camera_rig.py",
        "best_for": "Blender 4.x/5.x AgX headless 3D camera rig",
    },
    "after-effects": {
        "target": "after-effects",
        "output_file": "out/after_effects_comp.jsx",
        "command": "python scripts/nle_project_exporters.py after-effects 06_package.json --output out/after_effects_comp.jsx",
        "best_for": "Adobe After Effects RTL pill & spring composition",
    },
}

_ARABIC_NORM_TABLE = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ى": "ي",
        "ة": "ه",
        "ؤ": "و",
        "ئ": "ي",
    }
)
_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")
_TOKEN_RE = re.compile(r"[a-z0-9\u0600-\u06FF._+-]+")
_UNSAFE_SHELL_CHARS_RE = re.compile(r"[\r\n\x00;`$|<>]")


def _normalize_text(text: str) -> str:
    """Normalize Arabic/English query text for resilient case- and hamza-insensitive matching."""
    cleaned = _ARABIC_DIACRITICS_RE.sub("", str(text or "").strip().lower())
    return cleaned.translate(_ARABIC_NORM_TABLE)


def load_open_source_tools_registry(path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Load the 5-category, 22-tool Antigravity open-source video editing registry JSON."""
    target = Path(path).expanduser().resolve() if path else REGISTRY_PATH
    if not target.is_file():
        raise FileNotFoundError(f"Open-source 21-tools registry JSON not found at: {target}")
    return json.loads(target.read_text(encoding="utf-8"))


def validate_open_source_tools_registry(reg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Validate structural completeness of `open_source_21_tools_registry.json`:
    - Exactly 5 canonical categories with expected tool counts (5 + 5 + 6 + 2 + 4 = 22).
    - Exactly 22 tools indexed contiguously 1..22 with unique non-empty IDs.
    - Every required metadata field populated with valid types and HTTPS URLs.
    """
    data = reg if reg is not None else load_open_source_tools_registry()
    errors: List[str] = []

    categories = data.get("categories")
    if not isinstance(categories, list):
        errors.append("Top-level 'categories' must be a list.")
        categories = []

    tools = data.get("tools")
    if not isinstance(tools, list):
        errors.append("Top-level 'tools' must be a list.")
        tools = []

    category_ids_found: List[str] = []
    declared_cat_counts: Dict[str, int] = {}
    for cat in categories:
        if not isinstance(cat, dict):
            errors.append("Every entry in 'categories' must be an object.")
            continue
        cid = str(cat.get("id", "")).strip()
        if not cid:
            errors.append("Found category with empty 'id'.")
            continue
        category_ids_found.append(cid)
        declared_cat_counts[cid] = int(cat.get("tool_count", -1))

    if len(categories) != 5:
        errors.append(f"Expected exactly 5 categories, found {len(categories)}.")
    if set(category_ids_found) != set(EXPECTED_CATEGORY_IDS):
        missing = sorted(set(EXPECTED_CATEGORY_IDS) - set(category_ids_found))
        extra = sorted(set(category_ids_found) - set(EXPECTED_CATEGORY_IDS))
        errors.append(f"Category IDs mismatch (missing={missing}, extra={extra}).")

    if len(tools) != 22:
        errors.append(f"Expected exactly 22 tools, found {len(tools)}.")

    seen_ids: Set[str] = set()
    indices: List[int] = []
    actual_cat_counts: Dict[str, int] = {cid: 0 for cid in EXPECTED_CATEGORY_IDS}
    local_count = 0

    for item in tools:
        if not isinstance(item, dict):
            errors.append("Every entry in 'tools' must be an object.")
            continue

        item_id = str(item.get("id", "")).strip()
        if not item_id:
            errors.append(f"Tool at index={item.get('index')} has empty 'id'.")
        elif item_id in seen_ids:
            errors.append(f"Duplicate tool id: {item_id}")
        else:
            seen_ids.add(item_id)

        for req_field in REQUIRED_TOOL_FIELDS:
            if req_field not in item:
                errors.append(f"Tool '{item_id}' missing required field '{req_field}'.")

        idx_val = item.get("index")
        if isinstance(idx_val, int) and not isinstance(idx_val, bool):
            indices.append(idx_val)
        else:
            errors.append(f"Tool '{item_id}' has non-integer index: {idx_val!r}")

        for str_field in (
            "name",
            "category_id",
            "category_ar",
            "category_en",
            "url",
            "license_tier",
            "cineflow_exporter_or_bridge",
            "best_for_ar",
            "best_for_en",
            "workflow_hint",
        ):
            val = item.get(str_field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"Tool '{item_id}' has empty or invalid string field '{str_field}'.")

        url_val = str(item.get("url", ""))
        if not url_val.startswith("https://"):
            errors.append(f"Tool '{item_id}' url must start with 'https://': {url_val!r}")

        tier_val = str(item.get("license_tier", ""))
        if tier_val not in VALID_LICENSE_TIERS:
            errors.append(f"Tool '{item_id}' invalid license_tier '{tier_val}'.")

        local_flag = item.get("local_100_percent")
        if not isinstance(local_flag, bool):
            errors.append(f"Tool '{item_id}' field 'local_100_percent' must be boolean.")
        elif local_flag:
            local_count += 1

        for list_field in ("supported_formats", "keywords"):
            list_val = item.get(list_field)
            if not isinstance(list_val, list) or len(list_val) == 0:
                errors.append(f"Tool '{item_id}' field '{list_field}' must be a non-empty list.")

        cat_id = str(item.get("category_id", "")).strip()
        if cat_id in actual_cat_counts:
            actual_cat_counts[cat_id] += 1
        else:
            errors.append(f"Tool '{item_id}' references unknown category_id '{cat_id}'.")

    if sorted(indices) != list(range(1, 23)):
        errors.append(f"Tool indices must be contiguous 1..22; found {sorted(indices)}.")

    for cid, exp_cnt in EXPECTED_CATEGORY_COUNTS.items():
        got_cnt = actual_cat_counts.get(cid, 0)
        if got_cnt != exp_cnt:
            errors.append(f"Category '{cid}' has {got_cnt} tools (expected {exp_cnt}).")
        if cid in declared_cat_counts and declared_cat_counts[cid] != exp_cnt:
            errors.append(
                f"Category '{cid}' declared tool_count={declared_cat_counts[cid]} (expected {exp_cnt})."
            )

    return {
        "valid": len(errors) == 0,
        "schema_version": str(data.get("schema_version", "")),
        "total_tools": len(tools),
        "categories_count": len(categories),
        "category_breakdown": actual_cat_counts,
        "local_100_percent_count": local_count,
        "errors": errors,
    }


def route_open_source_video_tools(
    goal: str,
    *,
    category: str = "all",
    local_only: bool = False,
    limit: int = 8,
) -> Dict[str, Any]:
    """
    Score and recommend the best free/open-source Antigravity video editing stack and exact
    CineFlow NLE exporter/CLI handoff for any Arabic or English production brief.
    """
    if category != "all" and category not in EXPECTED_CATEGORY_IDS:
        valid_choices = ("all",) + EXPECTED_CATEGORY_IDS
        raise ValueError(f"Unknown category '{category}'. Valid options: {', '.join(valid_choices)}")

    safe_limit = max(1, min(int(limit), 22))
    reg = load_open_source_tools_registry()
    tools = list(reg.get("tools", []))

    norm_goal = _normalize_text(goal)
    goal_tokens = set(_TOKEN_RE.findall(norm_goal))

    # Collect intent boosts & exporter suggestions from triggered rules.
    rule_boosts: Dict[str, int] = {}
    rule_reasons: Dict[str, List[str]] = {}
    exporter_keys: List[str] = []

    for triggers, boosted_ids, boost_pts, exp_targets in _INTENT_ROUTING_RULES:
        matched_triggers = [
            trig for trig in triggers if _normalize_text(trig) in norm_goal
        ]
        if matched_triggers:
            for tid in boosted_ids:
                rule_boosts[tid] = rule_boosts.get(tid, 0) + boost_pts
                existing_r = rule_reasons.setdefault(tid, [])
                existing_r.append(f"intent:{matched_triggers[0]}")
            for exp_k in exp_targets:
                if exp_k not in exporter_keys:
                    exporter_keys.append(exp_k)

    # Always include foundational local/free defaults if goal is broad or no specific exporter matched.
    foundation_defaults: Dict[str, int] = {
        "ffmpeg_ffprobe": 3,
        "davinci_resolve_free": 3,
        "opentimelineio_otio": 3,
        "hyperframes": 2,
        "orkas_videostudio": 2,
        "whisper_faster_whisper": 2,
    }
    if not exporter_keys:
        exporter_keys = ["otio", "fcp7-xml", "capcut", "antigravity-script"]

    scored: List[Tuple[int, int, Dict[str, Any]]] = []
    for tool in tools:
        if category != "all" and tool.get("category_id") != category:
            continue
        if local_only and not bool(tool.get("local_100_percent")):
            continue

        tid = str(tool["id"])
        score = foundation_defaults.get(tid, 1)
        reasons: List[str] = list(rule_reasons.get(tid, []))
        score += rule_boosts.get(tid, 0)

        norm_name = _normalize_text(str(tool.get("name", "")))
        norm_id = _normalize_text(tid.replace("_", " "))
        if norm_name and norm_name in norm_goal:
            score += 15
            reasons.append(f"direct_name:{tool['name']}")
        elif norm_id and norm_id in norm_goal:
            score += 14
            reasons.append(f"direct_id:{tid}")

        for kw in tool.get("keywords", []):
            norm_kw = _normalize_text(str(kw))
            if not norm_kw:
                continue
            if norm_kw in goal_tokens:
                score += 6
                reasons.append(f"kw:{kw}")
            elif len(norm_kw) >= 3 and norm_kw in norm_goal:
                score += 4
                reasons.append(f"kw:{kw}")

        for fmt in tool.get("supported_formats", []):
            norm_fmt = _normalize_text(str(fmt))
            if norm_fmt and len(norm_fmt) >= 3 and norm_fmt in goal_tokens:
                score += 3
                reasons.append(f"format:{fmt}")

        if bool(tool.get("local_100_percent")):
            score += 1

        # Deduplicate reasons while preserving order.
        unique_reasons: List[str] = []
        for reason in reasons:
            if reason not in unique_reasons:
                unique_reasons.append(reason)

        scored.append(
            (
                score,
                int(tool["index"]),
                {
                    "index": tool["index"],
                    "id": tid,
                    "name": tool["name"],
                    "category_id": tool["category_id"],
                    "category_ar": tool["category_ar"],
                    "category_en": tool["category_en"],
                    "url": tool["url"],
                    "license_tier": tool["license_tier"],
                    "local_100_percent": tool["local_100_percent"],
                    "score": score,
                    "match_reasons": unique_reasons[:6],
                    "cineflow_exporter_or_bridge": tool["cineflow_exporter_or_bridge"],
                    "best_for_ar": tool["best_for_ar"],
                    "best_for_en": tool["best_for_en"],
                    "workflow_hint": tool["workflow_hint"],
                },
            )
        )

    scored.sort(key=lambda entry: (-entry[0], entry[1]))
    selected = [entry[2] for entry in scored[:safe_limit]]

    exporter_handoffs = [
        _EXPORTER_COMMANDS[k] for k in exporter_keys if k in _EXPORTER_COMMANDS
    ]

    top_names = ", ".join(item["name"] for item in selected[:4])
    return {
        "goal": goal,
        "category_filter": category,
        "local_only": local_only,
        "matched_count": len(selected),
        "recommended_stack_ids": [item["id"] for item in selected],
        "recommended_tools": selected,
        "recommended_cineflow_exporters": exporter_handoffs,
        "pipeline_summary_ar": (
            f"أفضل حزمة مجانية ومفتوحة المصدر لهذا الهدف: {top_names} — "
            "مع تصدير مباشر عبر scripts/nle_project_exporters.py بدون اشتراكات مدفوعة."
        ),
        "pipeline_summary_en": (
            f"Recommended free/open-source Antigravity stack: {top_names} — "
            "paired with deterministic CineFlow NLE exports via scripts/nle_project_exporters.py."
        ),
        "native_desktop_companions": match_native_desktop_companions(goal, reg),
        "remotion_otio_consumer": reg.get("remotion_otio_consumer"),
    }


def get_native_desktop_craft_suite(reg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Return the optional ArtCraft native desktop suite metadata registered alongside the 22 OS tools."""
    data = reg if reg is not None else load_open_source_tools_registry()
    return dict(data.get("native_desktop_craft_suite") or {})


def match_native_desktop_companions(goal: str, reg: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Recommend matching ArtCraft native desktop apps (`craft-ai-mcp` bridge) for a production brief."""
    suite = get_native_desktop_craft_suite(reg)
    apps = list(suite.get("apps") or [])
    if not apps:
        return []
    norm_goal = _normalize_text(goal)
    hits: List[Tuple[int, Dict[str, Any]]] = []
    for app in apps:
        pts = 0
        for kw in app.get("keywords") or []:
            nkw = _normalize_text(str(kw))
            if nkw and nkw in norm_goal:
                pts += 5
        if pts > 0:
            hits.append((pts, app))
    hits.sort(key=lambda pair: (-pair[0], str(pair[1].get("id", ""))))
    return [pair[1] for pair in hits[:4]]


def build_ytdlp_reference_analysis_plan(
    reference_url: str,
    *,
    out_dir: str = "out/ref_study",
) -> Dict[str, Any]:
    """
    Generate a safe, deterministic `yt-dlp` + `ffprobe` + `ffmpeg` scene-cut & rhythm analysis
    command plan to reverse-engineer cut cadence, BPM, framing, and caption pacing from a
    reference video into a reusable CineFlow template.
    """
    raw_url = str(reference_url or "").strip()
    errors: List[str] = []

    if not raw_url:
        errors.append("reference_url must be a non-empty http:// or https:// URL.")
    elif _UNSAFE_SHELL_CHARS_RE.search(raw_url):
        errors.append("reference_url contains disallowed control or shell metacharacters.")

    parsed = urlparse(raw_url)
    if raw_url and parsed.scheme not in ("http", "https"):
        errors.append(f"Unsupported URL scheme '{parsed.scheme}'; only http/https allowed.")
    if raw_url and not parsed.netloc:
        errors.append("reference_url must include a valid host name.")

    clean_out = str(out_dir or "out/ref_study").strip().replace("\\", "/")
    if not clean_out or _UNSAFE_SHELL_CHARS_RE.search(clean_out):
        errors.append("out_dir contains invalid or empty path characters.")

    if errors:
        return {
            "valid": False,
            "reference_url": raw_url,
            "out_dir": clean_out,
            "errors": errors,
            "pipeline_steps": [],
        }

    base = clean_out.rstrip("/")
    ref_mp4 = f"{base}/reference_video.mp4"
    meta_json = f"{base}/reference_metadata.json"
    probe_json = f"{base}/ffprobe_streams.json"
    cuts_log = f"{base}/scene_cuts.log"
    audio_wav = f"{base}/reference_audio_48k.wav"
    whisper_dir = f"{base}/transcript"
    beat_json = f"{base}/beat_grid.json"
    contact_png = f"{base}/contact_sheet_framing.png"
    template_json = f"{base}/reusable_cineflow_template.json"

    q_url = shlex.quote(raw_url)
    q_mp4 = shlex.quote(ref_mp4)
    q_meta = shlex.quote(meta_json)
    q_probe = shlex.quote(probe_json)
    q_cuts = shlex.quote(cuts_log)
    q_wav = shlex.quote(audio_wav)
    q_wdir = shlex.quote(whisper_dir)
    q_beat = shlex.quote(beat_json)
    q_contact = shlex.quote(contact_png)

    pipeline_steps: List[Dict[str, Any]] = [
        {
            "step": 1,
            "id": "ytdlp_metadata_probe",
            "tool": "yt-dlp",
            "purpose_ar": "فحص البيانات الوصفية والفصول والأبعاد ومعدل الإطارات قبل التحميل",
            "purpose_en": "Inspect duration, chapters, resolution, and available streams before download.",
            "command": f"yt-dlp --dump-single-json --no-playlist --no-warnings {q_url} > {q_meta}",
            "output_artifact": meta_json,
        },
        {
            "step": 2,
            "id": "ytdlp_bounded_reference_fetch",
            "tool": "yt-dlp",
            "purpose_ar": "تحميل نسخة مرجعية نظيفة (حتى 1080p MP4) للدراسة الهيكلية فقط",
            "purpose_en": "Fetch bounded <=1080p MP4 reference clip for structural cadence analysis.",
            "command": (
                "yt-dlp --no-playlist "
                '-f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/b" '
                f"--merge-output-format mp4 -o {q_mp4} {q_url}"
            ),
            "output_artifact": ref_mp4,
        },
        {
            "step": 3,
            "id": "ffprobe_stream_inspection",
            "tool": "FFprobe",
            "purpose_ar": "استخراج الأبعاد ومعدل الإطارات وتنسيق الألوان وتردد الصوت بدقة",
            "purpose_en": "Capture exact FPS, canvas aspect ratio, color primaries, and audio sample rate.",
            "command": (
                f"ffprobe -v quiet -print_format json -show_format -show_streams {q_mp4} > {q_probe}"
            ),
            "output_artifact": probe_json,
        },
        {
            "step": 4,
            "id": "ffmpeg_scene_cut_cadence",
            "tool": "FFmpeg",
            "purpose_ar": "كشف نقاط القطع (Scene Cuts) وحساب متوسط طول اللقطة وإيقاع أول 3 ثوانٍ",
            "purpose_en": "Detect shot boundaries (threshold 0.32) to compute cut cadence and ASL.",
            "command": (
                f"ffmpeg -hide_banner -i {q_mp4} "
                "-vf \"select='gt(scene,0.32)',showinfo\" -f null - 2> "
                f"{q_cuts}"
            ),
            "output_artifact": cuts_log,
        },
        {
            "step": 5,
            "id": "audio_extract_whisper_and_bpm",
            "tool": "FFmpeg + faster-whisper + CineFlow beat_grid.py",
            "purpose_ar": "استخراج الصوت 48kHz وتوقيت الكلمات والـ BPM لقياس سرعة الإلقاء وتزامن الإيقاع",
            "purpose_en": "Extract 48kHz WAV, run word-level transcription, and detect BPM/beat transients.",
            "command": (
                f"ffmpeg -y -i {q_mp4} -vn -ac 2 -ar 48000 -c:a pcm_s16le {q_wav} && "
                f"whisper {q_wav} --model medium --word_timestamps True "
                f"--condition_on_previous_text False --output_format json --output_dir {q_wdir} && "
                f"python scripts/beat_grid.py {q_wav} --out {q_beat}"
            ),
            "output_artifact": beat_json,
        },
        {
            "step": 6,
            "id": "framing_contact_sheet",
            "tool": "FFmpeg",
            "purpose_ar": "توليد لوحة إطارات زمنية (Contact Sheet) لتحليل التكوين ومواقع النصوص الآمنة",
            "purpose_en": "Render timestamped contact sheet mosaic to audit camera framing & safe zones.",
            "command": (
                f"ffmpeg -y -i {q_mp4} "
                "-vf \"fps=1/2,scale=360:-1,tile=5x4\" -frames:v 1 "
                f"{q_contact}"
            ),
            "output_artifact": contact_png,
        },
    ]

    return {
        "valid": True,
        "reference_url": raw_url,
        "host": parsed.netloc,
        "out_dir": base,
        "errors": [],
        "output_files": {
            "metadata_json": meta_json,
            "reference_video": ref_mp4,
            "ffprobe_json": probe_json,
            "scene_cuts_log": cuts_log,
            "audio_wav": audio_wav,
            "whisper_dir": whisper_dir,
            "beat_grid_json": beat_json,
            "contact_sheet_png": contact_png,
            "reusable_template_json": template_json,
        },
        "pipeline_steps": pipeline_steps,
        "metrics_to_extract": [
            "hook_0_3s_cut_count_and_first_cut_ms",
            "average_shot_length_asl_seconds",
            "bpm_and_beat_snap_alignment_pct",
            "camera_framing_distribution_ws_ms_cu",
            "caption_safe_zone_y_band_and_chars_per_sec",
            "rehook_pattern_interrupt_timestamps_pct",
        ],
        "cineflow_template_handoff": {
            "target_template_path": template_json,
            "next_step_command": (
                "python scripts/nle_project_exporters.py export-all 06_package.json --output out/nle_bundle"
            ),
            "notes": (
                "Convert extracted cut cadence, BPM, framing ratios, and caption safe-zone metrics "
                "into an original CineFlow 06_package.json blueprint; never copy copyrighted source media."
            ),
        },
        "compliance_notice": (
            "Use strictly for structural pacing, cadence, and craft analysis on authorized or "
            "publicly accessible reference material; produce 100% original visuals, audio, and script."
        ),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for `open_source_video_tools_hub.py` (`validate`, `route`, `ytdlp-plan`)."""
    parser = argparse.ArgumentParser(
        description="CineFlow AI Studio v15.0.0 — 21-Item (22-Tool) Free & Open-Source Antigravity Video Tools Hub."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate resources/open_source_21_tools_registry.json (5 categories / 22 tools).")
    p_val.add_argument("--registry", default=None, help="Optional custom path to registry JSON.")

    p_route = sub.add_parser("route", help="Route an Arabic or English editing brief to the optimal free/open-source tool stack.")
    p_route.add_argument("goal", help="Editing goal or brief (Arabic or English).")
    p_route.add_argument(
        "--category",
        default="all",
        choices=("all",) + EXPECTED_CATEGORY_IDS,
        help="Optional category filter.",
    )
    p_route.add_argument("--local-only", action="store_true", help="Restrict recommendations to 100% local tools.")
    p_route.add_argument("--limit", type=int, default=8, help="Maximum tools to return (1..22).")

    p_yt = sub.add_parser("ytdlp-plan", help="Generate a safe yt-dlp + ffprobe + scene-cut cadence analysis pipeline.")
    p_yt.add_argument("reference_url", help="Reference http(s) video URL to analyze structurally.")
    p_yt.add_argument("--out-dir", default="out/ref_study", help="Output directory for reference study artifacts.")

    args = parser.parse_args(argv)

    if args.command == "validate":
        reg = load_open_source_tools_registry(args.registry)
        report = validate_open_source_tools_registry(reg)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["valid"] else 1

    if args.command == "route":
        result = route_open_source_video_tools(
            args.goal,
            category=args.category,
            local_only=args.local_only,
            limit=args.limit,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "ytdlp-plan":
        plan = build_ytdlp_reference_analysis_plan(args.reference_url, out_dir=args.out_dir)
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0 if plan["valid"] else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
