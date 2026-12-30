#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive test suite for CineFlow AI Studio v21.0.1 (5-Layer Modular Router & 12 Profiles)."""

from __future__ import annotations

import json
import math
import re
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"

for _p in (str(ROOT_DIR), str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import craft_stdio_server  # noqa: E402
from arabic_helpers import compile_multi_platform_tool_payload  # noqa: E402
from nle_project_exporters import export_all_nle_bundles  # noqa: E402
from post_production_engine import build_guided_setup_wizard  # noqa: E402
from router_cli import (  # noqa: E402
    classify_prompt,
    generate_proxies,
    init_workspace,
    load_routing_matrix,
    resolve_isolated_references_for_profile,
    run_active_gates,
    validate_edl,
)
from studio_config import ECOSYSTEM_22_TOOLS_REGISTRY  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402
from verify_skill_references import verify_repository_references  # noqa: E402

from gates.gate_3_audio_loudness import (  # noqa: E402
    audit_ebur128,
    build_split_bus_ducking_filtergraph,
    mix_vo_and_music_with_ducking,
    normalize_loudness,
)
from gates.gate_4_safezones_captions import SAFE_ZONES, run_gate_4  # noqa: E402


def _write_sine_wav(path: Path, freq_hz: float = 440.0, dur_s: float = 2.0, amp: float = 0.25) -> None:
    sr = 48000
    n_samples = int(sr * dur_s)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n_samples):
            val = int(32767 * amp * math.sin(2.0 * math.pi * freq_hz * i / sr))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


def test_12_profiles_adapters_schemas_and_zero_filmora_guardrail_1() -> None:
    """Verify all 12 profiles, 6 adapters, 3 schemas exist and Filmora is completely excluded (Guardrail #1)."""
    matrix = load_routing_matrix()
    assert matrix["engine_version"] == "21.0.1"
    profiles = matrix["profiles"]
    assert len(profiles) == 12

    for pkey, cfg in profiles.items():
        assert (ROOT_DIR / cfg["profile_file"]).is_file(), f"Missing profile file for {pkey}"
        assert len(cfg["allowed_adapters"]) >= 1
        for adapter in cfg["allowed_adapters"]:
            assert (ROOT_DIR / adapter).is_file(), f"Missing adapter {adapter} for {pkey}"
        for pack in cfg.get("default_packs", []):
            assert (ROOT_DIR / pack).is_file(), f"Missing pack {pack} for {pkey}"

    # Guardrail #1: Zero Filmora anywhere in SKILL.md, schemas, modular layers, or router_cli.py
    schema_03 = json.loads((ROOT_DIR / "schemas" / "03_post_master.schema.json").read_text(encoding="utf-8"))
    nle_props = schema_03["properties"]["nle_exports"]["properties"]
    assert nle_props["exporter_engine"]["const"] == "scripts/nle_project_exporters.py"
    assert nle_props["target_nle"]["default"] == "DaVinci_Resolve_Free"
    assert nle_props["target_nle"]["enum"] == [
        "OpenTimelineIO_6Track",
        "DaVinci_Resolve_Free",
        "DaVinci_Resolve_Studio",
        "CapCut_Desktop_Free",
        "Blender_VSE",
    ]

    scan_targets = [ROOT_DIR / "SKILL.md", ROOT_DIR / "scripts" / "router_cli.py"]
    for dname in ("config", "profiles", "adapters", "packs", "gates", "schemas"):
        scan_targets.extend(p for p in (ROOT_DIR / dname).rglob("*") if p.is_file())
    for fp in scan_targets:
        txt = fp.read_text(encoding="utf-8", errors="ignore").lower()
        assert "filmora" not in txt, f"Guardrail #1 violated: Filmora found in {fp}"
        assert "wondershare" not in txt, f"Guardrail #1 violated: Wondershare found in {fp}"


def test_classify_12_profiles_and_runtime_reference_isolation_guardrail_2() -> None:
    """Verify prompt routing across profiles and Guardrail #2 runtime isolation of references/01..45."""
    matrix = load_routing_matrix()

    cases = [
        ("حملة إعلانية ترويج منتج سريع مع CTA", "01_commercial_ads"),
        ("تصوير منتج عطر ماكرو CGI product", "02_product_showcase_cgi"),
        ("فيلم مؤسسي عن مصنع وخط إنتاج corporate video", "03_corporate_b2b_promo"),
        ("تغطية سياحية فندق ومطعم تراثي", "04_tourism_hospitality"),
        ("تغطية معرض ومؤتمر وفعالية expo", "05_events_exhibitions_recap"),
        ("تغطية عقار فيلا مشروع سكني architecture tour", "06_real_estate_architecture"),
        ("فيلم قصير درامي سينمائي روائي short film", "07_cinema_short_films"),
        ("فيلم أكشن قتال سيوف ومعركة خيال علمي VFX", "08_action_scifi_vfx"),
        ("فيلم وثائقي تاريخي استقصائي وأرشيف", "09_documentary_investigative"),
        ("ريلز تيك توك سكتش تحول مفاجئ plot twist", "10_social_reels_sketches"),
        ("حلقة فودكاست مرئي وشرح تعليمي vodcast", "11_vodcast_edutainment"),
        ("قصيدة مرئية ونشيد وموسيقى تصويرية poetic visual", "12_music_poetic_visuals"),
    ]
    for prompt, expected in cases:
        res = classify_prompt(prompt, matrix)
        assert res["selected_profile"] == expected
        assert res["confidence"] == "matched"
        assert "allowed_legacy_references" in res
        assert "blocked_legacy_references" in res

    # Guardrail #2: Cinema / Action profile must block marketing/reels/paper-collage references
    iso_action = resolve_isolated_references_for_profile("08_action_scifi_vfx", matrix)
    assert "references/creative_strategy_and_marketing.md" in iso_action["blocked_legacy_references"]
    assert "references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md" in iso_action["blocked_legacy_references"]
    assert "references/45-blender-5-mcp-25d-cutout-grease-pencil-and-3d-pipeline.md" in iso_action["allowed_legacy_references"]
    assert "references/41-acoustic-worldizing-and-physical-48khz-foley.md" in iso_action["allowed_legacy_references"]


def test_generalized_dialect_pack_and_zero_privacy_leaks_guardrail_3() -> None:
    """Verify Guardrail #3: generalized lockable dialect pack retains linguistic craft with 0 privacy leaks."""
    assert not (ROOT_DIR / "packs" / "dialects" / "bahraini_gulf_natural.md").exists()
    pack_path = ROOT_DIR / "packs" / "dialects" / "natural_arabic_dialects_and_gulf.md"
    assert pack_path.is_file()
    txt = pack_path.read_text(encoding="utf-8")
    assert "قاعدة التسكين الوقفي" in txt
    assert "audit_dialect_purity_lock" in txt
    assert "جِذِي" in txt
    assert "تِدِشْ" in txt
    assert "هل سئمت من البحث عن الجودة؟" in txt

    # Zero privacy leaks across all new modular directories and router_cli.py
    for rel_dir in ("config", "profiles", "adapters", "packs", "gates", "schemas"):
        res = scan_privacy_leaks(ROOT_DIR / rel_dir)
        assert res["passed"], f"Privacy leak in {rel_dir}: {res['findings']}"
    res_cli = scan_privacy_leaks(ROOT_DIR / "scripts" / "router_cli.py")
    assert res_cli["passed"], f"Privacy leak in router_cli.py: {res_cli['findings']}"

    # Anti-AI tell fixed in profile 09 and Blender upgraded to 5.1+/5.3+
    doc_09 = (ROOT_DIR / "profiles" / "09_documentary_investigative.md").read_text(encoding="utf-8")
    assert "لم تكن تلك السفن مجرد" not in doc_09
    bld_adapter = (ROOT_DIR / "adapters" / "blender_3d_stage.md").read_text(encoding="utf-8")
    assert "Blender 5.1+/5.3+" in bld_adapter
    assert "BLENDER_EEVEE" in bld_adapter
    assert "EEVEE Next" not in bld_adapter
    assert "4.4" not in bld_adapter


def test_init_workspace_validate_gates_and_nle_export(tmp_path: Path) -> None:
    """Verify workspace scaffolding, `.geminiignore`, EDL validation, Gate 0..4, and direct NLE export."""
    matrix = load_routing_matrix()
    ws = init_workspace(
        "test_action_v21",
        "Storm Blade Sequence",
        "08_action_scifi_vfx",
        tmp_path,
        matrix,
    )
    assert (ws / ".geminiignore").is_file()
    assert (ws / ".gitignore").is_file()
    brief_path = ws / "01_Brief_and_Script" / "project_brief.json"
    edl_path = ws / "01_Brief_and_Script" / "02_shotlist_edl.json"
    assert brief_path.is_file() and edl_path.is_file()

    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    assert brief["engine_version"] == "21.0.1"
    assert "allowed_legacy_references" in brief
    assert "references/creative_strategy_and_marketing.md" in brief["blocked_legacy_references"]

    # Default initialized EDL passes validation and active gates
    val_ok = validate_edl(edl_path, matrix)
    assert val_ok["passed"], val_ok
    gates_ok = run_active_gates(ws, edl_path, matrix)
    assert gates_ok["overall_passed"], gates_ok

    # Direct export from v21.0.1 02_shotlist_edl.json via nle_project_exporters.py
    edl_data = json.loads(edl_path.read_text(encoding="utf-8"))
    nle_out = tmp_path / "nle_out"
    nle_res = export_all_nle_bundles(edl_data, str(nle_out))
    assert Path(nle_res["otio"]["path"]).is_file()
    assert Path(nle_res["fcp7_xml"]["path"]).is_file()
    assert Path(nle_res["capcut"]["draft_content_path"]).is_file()
    assert Path(nle_res["blender"]["path"]).is_file()
    otio_doc = json.loads(Path(nle_res["otio"]["path"]).read_text(encoding="utf-8"))
    assert otio_doc["OTIO_SCHEMA"] == "Timeline.1"
    assert len(otio_doc["tracks"]["children"]) == 6

    # Reject disallowed adapter, blocked reference, and CPU minterpolate in cinema mode
    bad_edl = json.loads(edl_path.read_text(encoding="utf-8"))
    bad_edl["project_meta"]["loaded_references"] = ["references/creative_strategy_and_marketing.md"]
    bad_edl["shots"][0]["target_adapter"] = "adapters/programmatic_motion.md"
    bad_edl["shots"][0]["shot_category"] = "kinetic_combat_and_complex_physics"
    bad_edl["shots"][0]["transition_out"] = "minterpolate=fps=60"
    bad_path = ws / "01_Brief_and_Script" / "bad_edl.json"
    bad_path.write_text(json.dumps(bad_edl, ensure_ascii=False, indent=2), encoding="utf-8")
    val_bad = validate_edl(bad_path, matrix)
    assert not val_bad["passed"]
    assert any("Guardrail #2" in e for e in val_bad["errors"])
    assert any("minterpolate" in e for e in val_bad["errors"])
    assert any("Gate S" in e for e in val_bad["errors"])


def test_gate_4_tightened_safezones_and_libass_double_reshape_guard(tmp_path: Path) -> None:
    """Verify Gate 4 tightened 9:16/16:9 safe zones and AR_LIBASS_DOUBLE_RESHAPE_GUARD."""
    assert SAFE_ZONES["9:16"]["x_max"] == 930
    assert SAFE_ZONES["9:16"]["y_min"] == 240
    assert SAFE_ZONES["16:9"]["x_min"] == 160

    edl = {
        "project_meta": {
            "project_id": "g4_test",
            "title": "Gate 4 Check",
            "primary_profile": "10_social_reels_sketches",
            "aspect_ratio": "9:16",
            "fps": 30,
            "total_duration_sec": 3.0,
        },
        "audio_master_config": {
            "target_lufs": -14.0,
            "true_peak_dbtp": -1.0,
            "sample_rate_hz": 48000,
            "music_ducking_db": -12.0,
        },
        "shots": [
            {
                "shot_id": "SH001",
                "scene_id": "SC01",
                "duration_sec": 2.0,
                "shot_category": "arabic_typography_and_data_motion",
                "target_adapter": "adapters/programmatic_motion.md",
                "keyframe_clean_prompt": "Clean cinematic vertical room, zero text.",
                "motion_physics_spec": {
                    "subject_action": "Presenter gestures clearly",
                    "environment_reaction": "Soft daylight shifts",
                    "is_static_pan_rejected": True,
                },
                "programmatic_overlay": {
                    "arabic_text": "نص متناسق \uFE8E مكسور",
                    "remotion_template": "CaptionCard",
                    "safe_zone_verified": True,
                    "bbox": {"x1": 90, "y1": 300, "x2": 960, "y2": 500},
                },
                "gates_check": {"clean_frame_gate_1": True, "kinetic_motion_gate_2": True},
            }
        ],
    }
    edl_path = tmp_path / "edl_g4.json"
    edl_path.write_text(json.dumps(edl, ensure_ascii=False, indent=2), encoding="utf-8")
    res = run_gate_4(edl_path, enforce_safe_zones=True)
    assert not res["passed"]
    assert any("AR_LIBASS_DOUBLE_RESHAPE_GUARD" in e for e in res["errors"])
    assert any("X[90..930]" in e for e in res["errors"])


def test_gate_3_split_bus_loudnorm_and_all_intra_proxies(tmp_path: Path) -> None:
    """Verify Gate 3 Split-Bus filtergraph, 2-pass loudnorm + ebur128, and 720p -g 1 proxies."""
    fg = build_split_bus_ducking_filtergraph(-12.0, split_bus=True)
    assert "[0:a]aresample=48000,adeclick=w=25:o=75:t=2.5,asplit=2[vo_main][vo_sc];" in fg
    assert "lowpass=f=13500:poles=2" in fg
    assert "[0:a]" in fg and "lowpass" not in fg.split(";", maxsplit=1)[0]

    if not shutil.which("ffmpeg"):
        pytest.skip("FFmpeg not installed")

    vo_wav = tmp_path / "vo.wav"
    bg_wav = tmp_path / "bg.wav"
    mix_wav = tmp_path / "mix.wav"
    norm_wav = tmp_path / "master_14.wav"
    _write_sine_wav(vo_wav, freq_hz=440.0, dur_s=2.0, amp=0.25)
    _write_sine_wav(bg_wav, freq_hz=220.0, dur_s=2.0, amp=0.12)

    mix_vo_and_music_with_ducking(vo_wav, bg_wav, mix_wav, ducking_db=-12.0, split_bus=True)
    assert mix_wav.is_file()
    norm_info = normalize_loudness(mix_wav, norm_wav, target_lufs=-14.0, true_peak_dbtp=-1.0, two_pass=True)
    assert norm_info["mode"] == "2-pass"
    ebur = audit_ebur128(norm_wav, target_lufs=-14.0, max_true_peak_dbtp=-1.0)
    assert ebur["passed"], ebur

    # Test 720p -g 1 All-Intra proxy generation
    ws = tmp_path / "proxy_ws"
    raw_dir = ws / "03_Raw_Generations_and_3D"
    raw_dir.mkdir(parents=True)
    raw_mp4 = raw_dir / "shot_01.mp4"
    subprocess.run(
        [
            shutil.which("ffmpeg") or "ffmpeg",
            "-hide_banner",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=navy:s=1280x720:d=1:r=24",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=48000:cl=stereo",
            "-t",
            "1",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            str(raw_mp4),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    prx = generate_proxies(ws, force_cpu=True)
    assert prx["raw_files_found"] == 1
    assert prx["proxies_created"] == 1
    assert prx["failed_count"] == 0
    assert (ws / "05_Proxies_and_Timelines" / "proxies" / "shot_01_proxy_720p.mp4").is_file()


def test_invariants_frozen_61_mcp_tools_6_wizard_stations_and_skill_size() -> None:
    """Verify frozen 61 Craft MCP tools, 6 setup-wizard stations, SKILL.md byte cap, and repo references."""
    assert len(craft_stdio_server.TOOL_DEFINITIONS) == 61
    wiz = build_guided_setup_wizard()
    assert wiz["total_stations"] == 6
    assert (ROOT_DIR / "SKILL.md").stat().st_size <= 38912
    assert not verify_repository_references(ROOT_DIR)


def test_purged_unused_proprietary_tools_and_active_22_registry() -> None:
    """Verify all 8 unused proprietary tools are purged and replaced by active studio engines (v21.0.1)."""
    assert len(ECOSYSTEM_22_TOOLS_REGISTRY) == 22
    purged_keys = (
        "cinema_4d",
        "apple_motion",
        "filmora",
        "heygen",
        "synthesia",
        "magiclight_ai",
        "veed_io",
        "opusclip",
    )
    for key in purged_keys:
        assert key not in ECOSYSTEM_22_TOOLS_REGISTRY, f"Purged tool still registered: {key}"

    active_replacements = (
        "remotion_v4",
        "artcraft_18_suite",
        "opentimelineio_6track",
        "google_ai_studio_tts",
        "lyria_flow_music",
        "faster_whisper_trilock",
        "acoustic_worldizing_afir",
        "comfyui_wan22",
    )
    for key in active_replacements:
        assert key in ECOSYSTEM_22_TOOLS_REGISTRY, f"Missing active replacement engine: {key}"
        payload = compile_multi_platform_tool_payload("Cinematic showcase scene", tool_id=key)
        assert payload["tool_id"] == key
        assert payload["compiled_prompt"]

    purged_re = re.compile(
        r"\b(filmora|wondershare|cinema[\s_]*4d|c4d|apple[\s_]*motion|"
        r"veed[\s_.]*io|synthesia|magiclight|opusclip)\b",
        re.IGNORECASE,
    )
    scan_files = [ROOT_DIR / "SKILL.md"]
    for dname in ("scripts", "references", "config", "profiles", "adapters", "packs", "gates", "schemas"):
        for fp in sorted((ROOT_DIR / dname).rglob("*")):
            if fp.is_file() and fp.suffix in (".py", ".md", ".json", ".yaml", ".yml"):
                scan_files.append(fp)

    for fp in scan_files:
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        match = purged_re.search(txt)
        assert match is None, f"Unused proprietary tool '{match.group(0)}' found in {fp.relative_to(ROOT_DIR)}"
