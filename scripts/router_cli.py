#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v23.0.0 — Master 5-Layer Modular Router CLI & All-Intra Proxy Engine.

Capabilities:
- Pure-stdlib YAML loader fallback (zero PyYAML requirement on Python 3.9 CI).
- 12-profile prompt classification + Guardrail #2 runtime isolation of `references/01..46`.
- Workspace scaffolding (`01..06`) with automatic `.geminiignore` / `.gitignore` protection.
- JSON Schema + profile isolation validation (`02_shotlist_edl.json`).
- `720p -g 1` All-Intra edit proxy generation (`h264_nvenc` / multi-vendor fallback to `libx264`).
- Sequential `Gate 0..Gate 4` execution fused directly with real `Gate S1` (Pre-VFX Optical-Flow
  + Black-Corner Tear), `Gate M` (Character Speech Lock), and Anti-`minterpolate` enforcement.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
ROUTING_MATRIX_PATH = ROOT_DIR / "config" / "routing_matrix.yaml"
EDL_SCHEMA_PATH = ROOT_DIR / "schemas" / "02_shotlist_edl.schema.json"

for _p in (str(ROOT_DIR), str(SCRIPTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from assets_index_and_creative_vault_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    write_project_workspace_ignore_files,
)
from collage_25d_aesthetics_and_12point_qa_engine import (  # noqa: E402  # pylint: disable=wrong-import-position
    audit_character_mouth_speech_lock,
    audit_raw_clip_pre_vfx_optical_flow,
)
from studio_config import load_studio_resource_json  # noqa: E402  # pylint: disable=wrong-import-position
from gates.gate_0_cost_hardware import run_gate_0  # noqa: E402  # pylint: disable=wrong-import-position
from gates.gate_3_audio_loudness import audit_ebur128  # noqa: E402  # pylint: disable=wrong-import-position
from gates.gate_4_safezones_captions import run_gate_4  # noqa: E402  # pylint: disable=wrong-import-position

STANDARD_WORKSPACE_DIRS = [
    "01_Brief_and_Script",
    "02_Keyframes_and_Assets/keyframes",
    "02_Keyframes_and_Assets/brand_assets",
    "03_Raw_Generations_and_3D",
    "04_Audio_VO_and_SFX",
    "05_Proxies_and_Timelines/proxies",
    "06_Final_Masters",
]

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
CINEMA_ACTION_PROFILES = {"07_cinema_short_films", "08_action_scifi_vfx"}
VALID_SPEECH_MODES = {
    "offscreen_narrator",
    "mos_silent_action",
    "onscreen_character_dialogue",
}

# Mapping of blocked_modules tokens to legacy reference filename fragments (Guardrail #2)
_BLOCKED_MODULE_REF_HINTS: Dict[str, Tuple[str, ...]] = {
    "academic_manim_proofs": ("academic", "20-typography-design-schools"),
    "academic_charts_manim": ("academic",),
    "promo_cta_endcard": ("creative_strategy_and_marketing", "15-unified-editing-craft"),
    "promo_discount_badges": ("creative_strategy_and_marketing", "15-unified-editing-craft"),
    "commercial_hard_cta": ("creative_strategy_and_marketing",),
    "sales_cta_overlays": ("creative_strategy_and_marketing",),
    "social_stickers_and_emojis": ("17-depth-reels", "23-omni-footage-montage"),
    "word_by_word_pop_subtitles": ("26-kinetic-video-typography", "38-tactile-paper-world"),
    "fast_beat_edl_slicing": ("15-unified-editing-craft", "rhythmic-montage"),
    "hyper_fast_tiktok_cuts": ("15-unified-editing-craft", "17-depth-reels"),
    "neon_pop_captions": ("26-kinetic-video-typography", "38-tactile-paper-world"),
    "podcast_split_screen": ("17-depth-reels", "32-rtl-motion-grammar"),
    "static_image_ken_burns_pan": ("38-tactile-paper-world",),
    "combat_vfx_choreography": ("45-blender-5-mcp",),
    "heavy_sci_fi_vfx": ("44-transhuman-bisociation",),
    "fantasy_worldbuilding": ("44-transhuman-bisociation",),
}


def _optional_import(module_name: str) -> Any:
    """Safely imports an optional third-party module without static-import Pylint errors."""
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None


def _parse_yaml_scalar(val: str) -> Any:
    val = val.strip()
    if not val:
        return None
    if val.startswith("[") and val.endswith("]"):
        return json.loads(val)
    if val.startswith("{") and val.endswith("}"):
        json_like = re.sub(r'([{\s,])([A-Za-z0-9_]+)\s*:', r'\1"\2":', val)
        return json.loads(json_like)
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    if val.lower() in ("null", "~"):
        return None
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"-?\d+\.\d+", val):
        return float(val)
    return val


def _stdlib_yaml_load(text: str) -> Dict[str, Any]:
    """Lightweight stdlib parser for clean 2-space indented CineFlow YAML config files."""
    lines: List[Tuple[int, str]] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((indent, stripped))

    def parse_block(idx: int, base_indent: int) -> Tuple[Any, int]:
        if idx >= len(lines):
            return {}, idx
        is_list = lines[idx][1].startswith("- ")
        container: Any = [] if is_list else {}

        while idx < len(lines):
            indent, content = lines[idx]
            if indent < base_indent:
                break
            if is_list:
                if not content.startswith("- "):
                    break
                container.append(_parse_yaml_scalar(content[2:]))
                idx += 1
            else:
                if content.startswith("- "):
                    break
                key, _, rest = content.partition(":")
                key = key.strip().strip('"').strip("'")
                rest = rest.strip()
                idx += 1
                if rest:
                    container[key] = _parse_yaml_scalar(rest)
                else:
                    if idx < len(lines) and lines[idx][0] > indent:
                        child, idx = parse_block(idx, lines[idx][0])
                        container[key] = child
                    else:
                        container[key] = {}
        return container, idx

    parsed, _ = parse_block(0, 0)
    return parsed if isinstance(parsed, dict) else {}


def load_yaml_text(text: str) -> Dict[str, Any]:
    """Loads YAML using PyYAML if installed, else pure-stdlib fallback."""
    yaml_mod = _optional_import("yaml")
    if yaml_mod is not None:
        loaded = yaml_mod.safe_load(text)
        return loaded if isinstance(loaded, dict) else {}
    return _stdlib_yaml_load(text)


def load_routing_matrix(matrix_path: Path = ROUTING_MATRIX_PATH) -> Dict[str, Any]:
    """Loads the 12-profile isolation routing matrix from `config/routing_matrix.yaml`."""
    if not matrix_path.exists():
        raise FileNotFoundError(f"لم يتم العثور على مصفوفة التوجيه: {matrix_path}")
    return load_yaml_text(matrix_path.read_text(encoding="utf-8"))


def resolve_isolated_references_for_profile(
    profile_key: str,
    matrix: Dict[str, Any],
    repo_root: Path = ROOT_DIR,
) -> Dict[str, List[str]]:
    """
    Guardrail #2 (Runtime Isolation for `references/01..46`):
    Partitions top-level `references/*.md` files into `allowed_legacy_references`
    and `blocked_legacy_references` according to the active profile's `blocked_modules`
    and optional `blocked_reference_patterns` in `config/routing_matrix.yaml`.
    """
    profiles = matrix.get("profiles", {})
    cfg = profiles.get(profile_key, {}) if isinstance(profiles, dict) else {}
    blocked_modules = [str(m) for m in cfg.get("blocked_modules", [])]
    explicit_blocked = [str(p).lower() for p in cfg.get("blocked_reference_patterns", [])]

    blocked_tokens: List[str] = list(explicit_blocked)
    for mod in blocked_modules:
        blocked_tokens.extend(_BLOCKED_MODULE_REF_HINTS.get(mod, ()))

    refs_dir = repo_root / "references"
    allowed_refs: List[str] = []
    blocked_refs: List[str] = []
    candidate_names: List[str] = []
    seen_names: set = set()
    if refs_dir.is_dir():
        for ref_file in sorted(refs_dir.glob("*.md")):
            if not ref_file.name.startswith("BUNDLE_") and ref_file.name not in seen_names:
                seen_names.add(ref_file.name)
                candidate_names.append(ref_file.name)
        bundle_md = refs_dir / "BUNDLE_STUDIO_CORE_TRINITY_CRAFT_AND_ARSENAL.md"
        if bundle_md.is_file():
            for sec_m in re.finditer(r"\n## \[SECTION: `([^`]+)`\]\n", bundle_md.read_text(encoding="utf-8")):
                sec_rel = sec_m.group(1).strip()
                if sec_rel.startswith("references/") and "/" not in sec_rel[len("references/"):]:
                    bname = sec_rel[len("references/"):]
                    if not bname.startswith("BUNDLE_") and bname not in seen_names:
                        seen_names.add(bname)
                        candidate_names.append(bname)
    for fname in sorted(candidate_names):
        rel_posix = f"references/{fname}"
        lower_name = fname.lower()
        if any(tok and tok in lower_name for tok in blocked_tokens):
            blocked_refs.append(rel_posix)
        else:
            allowed_refs.append(rel_posix)

    return {
        "allowed_legacy_references": allowed_refs,
        "blocked_legacy_references": blocked_refs,
    }


def classify_prompt(prompt: str, matrix: Dict[str, Any], repo_root: Path = ROOT_DIR) -> Dict[str, Any]:
    """Scores user prompt against the 12 isolated profiles and returns its isolated load manifest."""
    prompt_norm = prompt.lower()
    profiles = matrix.get("profiles", {})

    scores: List[Tuple[str, int]] = []
    for profile_key, cfg in profiles.items():
        score = 0
        for kw in cfg.get("trigger_keywords", []):
            if str(kw).lower() in prompt_norm:
                score += 2 if " " in str(kw) else 1
        scores.append((profile_key, score))

    scores.sort(key=lambda item: item[1], reverse=True)
    best_key, best_score = scores[0]

    selected_key = best_key if best_score > 0 else "01_commercial_ads"
    selected_cfg = profiles[selected_key]
    ref_isolation = resolve_isolated_references_for_profile(selected_key, matrix, repo_root=repo_root)

    return {
        "selected_profile": selected_key,
        "confidence": "matched" if best_score > 0 else "fallback_needs_confirmation",
        "score": best_score,
        "title": selected_cfg.get("title"),
        "files_to_load": {
            "profile": selected_cfg.get("profile_file"),
            "allowed_adapters": selected_cfg.get("allowed_adapters", []),
            "default_packs": selected_cfg.get("default_packs", []),
        },
        "isolated_blocked_modules": selected_cfg.get("blocked_modules", []),
        "allowed_legacy_references": ref_isolation["allowed_legacy_references"],
        "blocked_legacy_references": ref_isolation["blocked_legacy_references"],
        "gates_config": selected_cfg.get("gates_config", {}),
    }


def init_workspace(
    project_id: str,
    title: str,
    profile_key: str,
    output_root: Path,
    matrix: Dict[str, Any],
) -> Path:
    """Creates numbered folders 01..06, `.geminiignore`/`.gitignore`, `project_brief.json`, and starter EDL."""
    profiles = matrix.get("profiles", {})
    if profile_key not in profiles:
        raise ValueError(f"المسار غير معرف في مصفوفة التوجيه: {profile_key}")

    cfg = profiles[profile_key]
    workspace = output_root / project_id

    for rel_dir in STANDARD_WORKSPACE_DIRS:
        (workspace / rel_dir).mkdir(parents=True, exist_ok=True)

    write_project_workspace_ignore_files(workspace)

    aspect_ratio = str(cfg.get("aspect_ratio_default", "9:16"))
    resolution = "1080x1920" if aspect_ratio == "9:16" else "1920x1080"
    gates_cfg = cfg.get("gates_config", {})
    shot_dur = float(cfg.get("shot_duration_sec", {}).get("target_avg", 2.5))
    allowed_adapters = list(cfg.get("allowed_adapters", ["adapters/flow_omni_scenebuilder.md"]))
    visual_adapters = [a for a in allowed_adapters if "lyria_audio_scoring" not in a] or [
        "adapters/flow_omni_scenebuilder.md"
    ]
    default_packs = list(cfg.get("default_packs", []))
    dialect_pack = next(
        (p for p in default_packs if "dialects/" in p),
        "packs/dialects/natural_arabic_dialects_and_gulf.md",
    )
    ref_isolation = resolve_isolated_references_for_profile(profile_key, matrix)

    brief = {
        "project_id": project_id,
        "title": title,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "engine_version": matrix.get("engine_version", "23.0.0"),
        "primary_profile": profile_key,
        "secondary_hybrid_profile": None,
        "profile_file": cfg.get("profile_file"),
        "allowed_adapters": allowed_adapters,
        "blocked_modules": cfg.get("blocked_modules", []),
        "default_packs": default_packs,
        "allowed_legacy_references": ref_isolation["allowed_legacy_references"],
        "blocked_legacy_references": ref_isolation["blocked_legacy_references"],
        "gates_config": gates_cfg,
    }

    starter_edl = {
        "project_meta": {
            "project_id": project_id,
            "title": title,
            "primary_profile": profile_key,
            "secondary_hybrid_profile": None,
            "dialect_pack": dialect_pack,
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
            "fps": 24 if any(k in profile_key for k in ("cinema", "action", "documentary", "poetic")) else 30,
            "total_duration_sec": round(shot_dur * 2, 1),
        },
        "audio_master_config": {
            "target_lufs": -14.0,
            "true_peak_dbtp": -1.0,
            "sample_rate_hz": 48000,
            "music_ducking_db": float(gates_cfg.get("music_ducking_db", -12.0)),
            "beat_grid_sync": bool(gates_cfg.get("use_beat_grid", False)),
        },
        "shots": [
            {
                "shot_id": "SH001",
                "scene_id": "SC01",
                "duration_sec": shot_dur,
                "shot_category": "narrative_continuity_and_location_lock",
                "target_adapter": visual_adapters[0],
                "speech_mode": "offscreen_narrator",
                "raw_clip_path": None,
                "keyframe_clean_prompt": (
                    "Clean cinematic reference frame, natural micro-textures, "
                    "zero embedded text or UI overlays."
                ),
                "camera_rig": {
                    "focal_length_mm": 35,
                    "movement": "Controlled dolly push-in",
                    "location_lock_id": "LOC_MAIN_01",
                },
                "motion_physics_spec": {
                    "subject_action": "Active physical movement of primary subject within scene space",
                    "environment_reaction": "Natural light shift and subtle environmental motion response",
                    "is_static_pan_rejected": True,
                },
                "audio_cue": {
                    "vo_or_dialogue_text": None,
                    "sfx_layers": ["ambient_room_tone"],
                },
                "programmatic_overlay": {
                    "arabic_text": None,
                    "remotion_template": None,
                    "safe_zone_verified": True,
                },
                "transition_out": "hard_cut",
                "gates_check": {
                    "clean_frame_gate_1": True,
                    "kinetic_motion_gate_2": True,
                },
            }
        ],
    }

    (workspace / "01_Brief_and_Script" / "project_brief.json").write_text(
        json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (workspace / "01_Brief_and_Script" / "02_shotlist_edl.json").write_text(
        json.dumps(starter_edl, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return workspace


def validate_edl(edl_path: Path, matrix: Dict[str, Any]) -> Dict[str, Any]:
    """Validates EDL against JSON Schema AND enforces profile isolation, duration, speech_mode, and anti-minterpolate rules."""
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    errors: List[str] = []
    warnings: List[str] = []

    jsonschema_mod = _optional_import("jsonschema")
    schema: Optional[Dict[str, Any]] = None
    if jsonschema_mod is not None:
        try:
            schema = json.loads(EDL_SCHEMA_PATH.read_text(encoding="utf-8")) if EDL_SCHEMA_PATH.exists() else load_studio_resource_json("02_shotlist_edl.schema.json")
        except FileNotFoundError:
            schema = None
    if jsonschema_mod is not None and schema is not None:
        validator_cls = getattr(
            jsonschema_mod,
            "Draft202012Validator",
            getattr(jsonschema_mod, "Draft7Validator", None),
        )
        if validator_cls is not None:
            validator = validator_cls(schema)
            for err in validator.iter_errors(edl):
                path_str = ".".join(str(p) for p in err.path) or "root"
                errors.append(f"خطأ مخطط JSON عند [{path_str}]: {err.message}")

    meta = edl.get("project_meta", {})
    profile_key = str(meta.get("primary_profile", ""))
    profiles = matrix.get("profiles", {})

    if profile_key not in profiles:
        errors.append(f"المسار [{profile_key}] غير موجود في config/routing_matrix.yaml.")
        return {"passed": False, "errors": errors, "warnings": warnings}

    cfg = profiles[profile_key]
    allowed_adapters = set(cfg.get("allowed_adapters", []))
    dur_bounds = cfg.get("shot_duration_sec", {"min": 0.5, "max": 15.0})
    gates_cfg = cfg.get("gates_config", {})
    ref_isolation = resolve_isolated_references_for_profile(profile_key, matrix)
    blocked_refs = set(ref_isolation["blocked_legacy_references"])

    requested_refs = meta.get("loaded_references") or []
    if isinstance(requested_refs, list):
        for r_item in requested_refs:
            r_str = str(r_item)
            if r_str in blocked_refs:
                errors.append(
                    f"عزل السياق (Guardrail #2): المرجع ({r_str}) محظور داخل مسار ({profile_key})."
                )

    for shot in edl.get("shots", []):
        sid = str(shot.get("shot_id", "UNKNOWN"))
        adapter = str(shot.get("target_adapter", ""))
        dur = float(shot.get("duration_sec", 0))
        category = str(shot.get("shot_category", ""))
        speech_mode = shot.get("speech_mode")

        if adapter not in allowed_adapters:
            errors.append(
                f"[{sid}] المحول ({adapter}) غير مسموح به داخل مسار ({profile_key}) لمنع تداخل الأنماط."
            )

        if speech_mode is not None and str(speech_mode) not in VALID_SPEECH_MODES:
            errors.append(
                f"[{sid}] قيمة speech_mode ({speech_mode}) غير صالحة؛ القيم المعتمدة: {sorted(VALID_SPEECH_MODES)}."
            )

        if profile_key in CINEMA_ACTION_PROFILES:
            shot_blob = json.dumps(shot, ensure_ascii=False).lower()
            if "minterpolate" in shot_blob:
                errors.append(
                    f"[{sid}] حظر Anti-minterpolate في المسار السينمائي ({profile_key}): "
                    "يُمنع استخدام فلتر CPU FFmpeg minterpolate لتجنب تضاعف الأسلحة والأشباح؛ التزم بمعدل 24fps الأصلي أو RIFE."
                )

        if dur < float(dur_bounds["min"]) or dur > float(dur_bounds["max"]):
            warnings.append(
                f"[{sid}] مدة اللقطة ({dur}s) خارج الإيقاع القياسي لمسار ({profile_key}) "
                f"[{dur_bounds['min']}s - {dur_bounds['max']}s]."
            )

        if gates_cfg.get("require_3d_or_wan_for_combat") and category == "kinetic_combat_and_complex_physics":
            if adapter not in {"adapters/comfy_wan_kinetic.md", "adapters/blender_3d_stage.md"}:
                errors.append(
                    f"[{sid}] بوابة Gate S ترفض توجيه لقطات القتال والفيزياء المعقدة إلى ({adapter})؛ "
                    "يجب توجيهها إلى comfy_wan_kinetic أو blender_3d_stage."
                )

    return {
        "passed": len(errors) == 0,
        "profile": profile_key,
        "errors": errors,
        "warnings": warnings,
    }


def has_nvenc_support(ffmpeg_bin: str) -> bool:
    """Checks whether the installed FFmpeg binary exposes h264_nvenc."""
    try:
        res = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        return "h264_nvenc" in (res.stdout or "")
    except (OSError, subprocess.SubprocessError):
        return False


def _build_proxy_cmd(ffmpeg_bin: str, src: Path, dst: Path, scale_filter: str, encoder: str) -> List[str]:
    base = [ffmpeg_bin, "-hide_banner", "-y", "-i", str(src), "-vf", scale_filter]
    if encoder == "h264_nvenc":
        v_args = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "23", "-g", "1", "-pix_fmt", "yuv420p"]
    else:
        v_args = ["-c:v", "libx264", "-preset", "superfast", "-crf", "23", "-g", "1", "-pix_fmt", "yuv420p"]
    a_args = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(dst)]
    return base + v_args + a_args


def _resolve_ffmpeg_bin() -> Optional[str]:
    """Resolve FFmpeg from PATH or Windows WinGet Gyan.FFmpeg install directory."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        winget_root = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if winget_root.is_dir():
            for cand in sorted(winget_root.rglob("ffmpeg.exe"), reverse=True):
                if cand.is_file():
                    return str(cand)
    return None


def generate_proxies(workspace: Path, force_cpu: bool = False) -> Dict[str, Any]:
    """
    Converts raw shots in `03_Raw_Generations_and_3D/` and `03_Flow_Rushes/` into
    `720p All-Intra (-g 1)` edit proxies inside `05_Proxies_and_Timelines/proxies/`
    using `h264_nvenc` with automatic runtime fallback to `libx264`.
    """
    ffmpeg_bin = _resolve_ffmpeg_bin()
    if not ffmpeg_bin:
        raise RuntimeError("لم يتم العثور على أداة FFmpeg لتوليد ملفات البروكسي.")

    raw_dirs = [workspace / "03_Raw_Generations_and_3D", workspace / "03_Flow_Rushes"]
    proxy_dir = workspace / "05_Proxies_and_Timelines" / "proxies"
    proxy_dir.mkdir(parents=True, exist_ok=True)

    seen_stems: set = set()
    source_files: List[Path] = []
    for raw_dir in raw_dirs:
        if not raw_dir.is_dir():
            continue
        for p in sorted(raw_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS and p.stem not in seen_stems:
                seen_stems.add(p.stem)
                source_files.append(p)

    use_nvenc = (not force_cpu) and has_nvenc_support(ffmpeg_bin)
    scale_filter = "scale='if(gte(iw,ih),-2,720)':'if(gte(iw,ih),720,-2)'"

    converted: List[Dict[str, str]] = []
    failed: List[Dict[str, str]] = []

    for src in source_files:
        dst = proxy_dir / f"{src.stem}_proxy_720p.mp4"
        chosen_encoder = "h264_nvenc" if use_nvenc else "libx264"
        try:
            subprocess.run(
                _build_proxy_cmd(ffmpeg_bin, src, dst, scale_filter, chosen_encoder),
                check=True,
                capture_output=True,
                text=True,
            )
            converted.append({"source": src.name, "proxy": dst.name, "encoder": chosen_encoder})
        except subprocess.CalledProcessError as first_err:
            if chosen_encoder == "h264_nvenc":
                try:
                    subprocess.run(
                        _build_proxy_cmd(ffmpeg_bin, src, dst, scale_filter, "libx264"),
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                    converted.append({"source": src.name, "proxy": dst.name, "encoder": "libx264_fallback"})
                    continue
                except subprocess.CalledProcessError as cpu_err:
                    err_tail = (cpu_err.stderr or "")[-300:]
                    failed.append({"source": src.name, "error": err_tail or "libx264 encoding failed"})
            else:
                err_tail = (first_err.stderr or "")[-300:]
                failed.append({"source": src.name, "error": err_tail or "FFmpeg encoding failed"})

    return {
        "raw_files_found": len(source_files),
        "proxies_created": len(converted),
        "failed_count": len(failed),
        "items": converted,
        "failures": failed,
    }


def _run_gate_2_forensic(
    workspace: Path,
    edl: Dict[str, Any],
    profile_key: str,
) -> Dict[str, Any]:
    """Runs Gate 2 fused with real Gate S1 (Pre-VFX Optical-Flow), Gate M (Speech Lock), and Anti-minterpolate."""
    unverified_g2: List[str] = []
    minterpolate_violations: List[str] = []
    s1_audits: List[Dict[str, Any]] = []
    gate_m_audits: List[Dict[str, Any]] = []
    pixel_failures: List[str] = []

    for shot in edl.get("shots", []):
        sid = str(shot.get("shot_id", "UNKNOWN"))
        gcheck = shot.get("gates_check") or {}
        mphys = shot.get("motion_physics_spec") or {}
        if not gcheck.get("kinetic_motion_gate_2", False) or not mphys.get("is_static_pan_rejected", False):
            unverified_g2.append(sid)

        if profile_key in CINEMA_ACTION_PROFILES:
            if "minterpolate" in json.dumps(shot, ensure_ascii=False).lower():
                minterpolate_violations.append(sid)

        raw_rel = shot.get("raw_clip_path")
        if isinstance(raw_rel, str) and raw_rel.strip():
            clip_path = Path(raw_rel)
            if not clip_path.is_absolute():
                clip_path = workspace / clip_path
            if clip_path.is_file():
                s1_res = audit_raw_clip_pre_vfx_optical_flow(clip_path, clip_id=sid)
                s1_audits.append(s1_res)
                if s1_res.get("passed") is False:
                    pixel_failures.append(f"{sid}:Gate_S1")

                speech_mode = str(shot.get("speech_mode") or "offscreen_narrator")
                face_present = bool(shot.get("face_present", True))
                roi_raw = shot.get("mouth_roi_norm")
                gm_kwargs: Dict[str, Any] = {
                    "speech_mode": speech_mode,
                    "face_present": face_present,
                    "clip_id": sid,
                }
                if isinstance(roi_raw, (list, tuple)) and len(roi_raw) == 4:
                    gm_kwargs["mouth_roi_norm"] = (
                        float(roi_raw[0]),
                        float(roi_raw[1]),
                        float(roi_raw[2]),
                        float(roi_raw[3]),
                    )
                gm_res = audit_character_mouth_speech_lock(clip_path, **gm_kwargs)
                gate_m_audits.append(gm_res)
                if gm_res.get("passed") is False:
                    pixel_failures.append(f"{sid}:Gate_M({speech_mode})")

    g2_pass = (
        len(unverified_g2) == 0
        and len(minterpolate_violations) == 0
        and len(pixel_failures) == 0
    )
    return {
        "passed": g2_pass,
        "unverified_shots": unverified_g2,
        "minterpolate_violations": minterpolate_violations,
        "s1_optical_flow_audits": s1_audits,
        "gate_m_speech_lock_audits": gate_m_audits,
        "pixel_failures": pixel_failures,
    }


def run_active_gates(
    workspace: Path,
    edl_path: Path,
    matrix: Dict[str, Any],
    master_audio_or_video: Optional[Path] = None,
) -> Dict[str, Any]:
    """Executes all active gates configured for the project's profile in sequence."""
    val_report = validate_edl(edl_path, matrix)
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    profile_key = str(edl.get("project_meta", {}).get("primary_profile", "01_commercial_ads"))
    profile_cfg = matrix.get("profiles", {}).get(profile_key, {})
    gates_cfg = profile_cfg.get("gates_config", {})
    active_gates = list(gates_cfg.get("active_gates", ["gate_0", "gate_1", "gate_2", "gate_3", "gate_4"]))

    results: Dict[str, Any] = {"edl_validation": val_report, "gates": {}}
    overall_passed = bool(val_report["passed"])

    if "gate_0" in active_gates:
        g0 = run_gate_0(edl_path, workspace)
        results["gates"]["gate_0"] = g0
        overall_passed = overall_passed and bool(g0["passed"])

    if "gate_1" in active_gates:
        unverified_g1 = [
            str(s.get("shot_id", "UNKNOWN"))
            for s in edl.get("shots", [])
            if not (s.get("gates_check") or {}).get("clean_frame_gate_1", False)
        ]
        g1_pass = len(unverified_g1) == 0
        results["gates"]["gate_1"] = {"passed": g1_pass, "unverified_shots": unverified_g1}
        overall_passed = overall_passed and g1_pass

    if "gate_2" in active_gates:
        g2 = _run_gate_2_forensic(workspace, edl, profile_key)
        results["gates"]["gate_2"] = g2
        overall_passed = overall_passed and bool(g2["passed"])

    if "gate_3" in active_gates:
        target_lufs = float(edl.get("audio_master_config", {}).get("target_lufs", -14.0))
        if master_audio_or_video is not None and master_audio_or_video.exists():
            g3 = audit_ebur128(master_audio_or_video, target_lufs=target_lufs)
            results["gates"]["gate_3"] = g3
            overall_passed = overall_passed and bool(g3["passed"])
        else:
            results["gates"]["gate_3"] = {
                "passed": True,
                "status": "pending_master_render",
                "target_lufs": target_lufs,
                "note": "سيتم فحص ebur128 فور توفر ملف الماستر الصوتي أو النهائي.",
            }

    if "gate_4" in active_gates:
        g4 = run_gate_4(edl_path, enforce_safe_zones=bool(gates_cfg.get("enforce_safe_zones", True)))
        results["gates"]["gate_4"] = g4
        overall_passed = overall_passed and bool(g4["passed"])

    results["overall_passed"] = overall_passed
    status_out = workspace / "01_Brief_and_Script" / "pipeline_gates_status.json"
    status_out.parent.mkdir(parents=True, exist_ok=True)
    status_out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point for the CineFlow v23.0.0 5-Layer Modular Router."""
    parser = argparse.ArgumentParser(description="CineFlow AI Studio v23.0.0 — Master Router CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_cls = sub.add_parser("classify", help="Classify project prompt into an isolated profile")
    p_cls.add_argument("--prompt", required=True, help="Project idea or user request")

    p_init = sub.add_parser("init", help="Scaffold numbered workspace (01..06) for a profile")
    p_init.add_argument("--id", required=True, help="Project folder slug (e.g., coastal_tourism_01)")
    p_init.add_argument("--title", required=True, help="Human-readable project title")
    p_init.add_argument("--profile", required=True, help="Profile key from routing_matrix.yaml")
    p_init.add_argument("--out", type=Path, default=Path("./projects"), help="Parent output directory")

    p_val = sub.add_parser("validate", help="Validate 02_shotlist_edl.json against schema & isolation rules")
    p_val.add_argument("--edl", required=True, type=Path)

    p_prx = sub.add_parser("proxies", help="Generate 720p -g 1 NVENC/libx264 edit proxies")
    p_prx.add_argument("--workspace", required=True, type=Path)
    p_prx.add_argument("--cpu-only", action="store_true", help="Force libx264 instead of NVENC")

    p_gates = sub.add_parser("run-gates", help="Execute all active quality gates for the project")
    p_gates.add_argument("--workspace", required=True, type=Path)
    p_gates.add_argument("--edl", type=Path, help="Defaults to workspace/01_Brief_and_Script/02_shotlist_edl.json")
    p_gates.add_argument("--master-media", type=Path, help="Optional final WAV/MP4 for Gate 3 ebur128 check")

    p_auto = sub.add_parser("autopilot", help="Run v23.0.0 Stage-3-Gated Showrunner Autopilot (lazy dispatch, zero cyclic import)")
    p_auto.add_argument("--brief", required=True, help="Creative brief text or path to .fountain screenplay")
    p_auto.add_argument("--id", default="autopilot_prod_01")
    p_auto.add_argument("--out", type=Path, default=Path("./projects"))
    p_auto.add_argument("--profile", default="auto")
    p_auto.add_argument("--aspect-ratio", default="auto")
    p_auto.add_argument("--duration", type=float, default=15.0)
    p_auto.add_argument("--dialect", default="CLASSICAL_FUSHA")
    p_auto.add_argument("--stage3-approved", action="store_true")
    p_auto.add_argument("--render-previz-animatic", action="store_true")
    p_auto.add_argument("--offline-forensic", action="store_true")

    args = parser.parse_args(argv)
    if args.command == "autopilot":
        ap_mod = importlib.import_module("autopilot_pipeline")
        res = ap_mod.run_showrunner_autopilot(
            args.brief,
            args.out,
            project_id=args.id,
            profile=args.profile,
            aspect_ratio=args.aspect_ratio,
            duration_s=args.duration,
            dialect=args.dialect,
            stage3_approved=args.stage3_approved,
            render_previz_animatic=args.render_previz_animatic,
            use_gemini_forensic_api=not args.offline_forensic,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("valid") else 1

    matrix = load_routing_matrix()

    if args.command == "classify":
        print(json.dumps(classify_prompt(args.prompt, matrix), ensure_ascii=False, indent=2))
        return 0

    if args.command == "init":
        ws = init_workspace(args.id, args.title, args.profile, args.out, matrix)
        print(json.dumps({"status": "initialized", "workspace": str(ws.resolve())}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "validate":
        res = validate_edl(args.edl, matrix)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1

    if args.command == "proxies":
        res = generate_proxies(args.workspace, force_cpu=args.cpu_only)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["failed_count"] == 0 else 1

    if args.command == "run-gates":
        edl_file = args.edl or (args.workspace / "01_Brief_and_Script" / "02_shotlist_edl.json")
        res = run_active_gates(args.workspace, edl_file, matrix, args.master_media)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["overall_passed"] else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
