#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive test suite for CineFlow AI Studio v23.0.1 (8-Pillar Omni-Cinema & 12-VFX Director)."""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"

for _p in (str(ROOT_DIR), str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import craft_stdio_server  # noqa: E402
from omni_cinema_vfx_and_genre_director import (  # noqa: E402
    ENGINE_VERSION,
    SUPPORTED_ROUTER_PROFILES,
    audit_cinema_vfx_and_epic_plan,
    compile_cinema_shot_breakdown,
    list_cinema_pillars_and_vfx_tricks,
    route_omni_cinema_production,
    translate_scale_and_optics_for_flow,
)
from router_cli import load_routing_matrix, resolve_isolated_references_for_profile  # noqa: E402
from studio_config import STUDIO_VERSION  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402


ALLOWED_OMNI_PROFILES = (
    "02_product_showcase_cgi",
    "07_cinema_short_films",
    "08_action_scifi_vfx",
    "12_music_poetic_visuals",
)

BLOCKED_OMNI_PROFILES = (
    "01_commercial_ads",
    "03_corporate_b2b_promo",
    "04_tourism_hospitality",
    "05_events_exhibitions_recap",
    "06_real_estate_architecture",
    "09_documentary_investigative",
    "10_social_reels_sketches",
    "11_vodcast_edutainment",
)


def test_version_and_8_pillars_12_vfx_registry() -> None:
    """Verify v23.0.1 engine version, all 8 cinema pillars, and all 12 VFX blueprints."""
    assert STUDIO_VERSION == "23.0.1"
    assert ENGINE_VERSION == "23.0.1"
    assert SUPPORTED_ROUTER_PROFILES == ALLOWED_OMNI_PROFILES

    listing = list_cinema_pillars_and_vfx_tricks("all")
    assert listing["engine_version"] == "23.0.1"
    assert listing["pillar_count"] == 8
    assert listing["vfx_trick_count"] == 12
    assert len(listing["preferred_nle_targets"]) == 4

    pillars_only = list_cinema_pillars_and_vfx_tricks("pillars")
    assert pillars_only["pillar_count"] == 8

    vfx_only = list_cinema_pillars_and_vfx_tricks("vfx")
    assert vfx_only["vfx_trick_count"] == 12


def test_route_all_core_pillars_and_profile_mapping() -> None:
    """Verify 6-Department Bible compilation across 3D, 2D Anime, Hyper-Real, Sci-Fi, Mythic & Epic."""
    cases = [
        ("فيلم أنيميشن ثري دي سينمائي عن مخترع شاب", "3d_animation", "3d_feature_animation", "07_cinema_short_films"),
        ("مشهد أنمي تو دي ساكوغا قتال سيوف مع فريم تصادم", "2d_anime_cel", "2d_cel_and_anime_cinema", "08_action_scifi_vfx"),
        ("مشهد درامي واقعي بتصوير حقيقي وإضاءة ليلية", "hyper_real_live_action", "hyper_real_live_action", "07_cinema_short_films"),
        ("فيلم خيال علمي ملحمي مع بوابة زمنية وهولوغرام", "auto", "scifi_and_futuristic_worlds", "08_action_scifi_vfx"),
        ("قصيدة مرئية أسطورية ملحمية في صحراء تاريخية", "auto", "mythological_and_legendary_fantasy", "12_music_poetic_visuals"),
        ("معركة ملحمية كبرى وجيوش على خط الأفق", "auto", "monumental_epic_spectacle", "08_action_scifi_vfx"),
        ("تصوير منتج عطر ماكرو مع تحول خامات CGI", "3d_animation", "auto", "02_product_showcase_cgi"),
    ]

    for brief, medium, genre, expected_profile in cases:
        bible = route_omni_cinema_production(
            brief,
            medium=medium,
            genre=genre,
            aspect_ratio="2.39:1",
            duration_s=48.0,
            dialect="CLASSICAL_FUSHA",
        )
        assert bible["valid"] is True, bible["genius_10point_audit"]
        assert bible["genius_10point_audit"]["passed_count"] == 10
        assert bible["classification"]["recommended_profile_id"] == expected_profile
        assert bible["classification"]["recommended_profile_id"] in ALLOWED_OMNI_PROFILES
        assert bible["departments"]["5_epic_editorial_and_modern_nle_handoff"]["nle_exporter_engine"] == "scripts/nle_project_exporters.py"

    # Verify 2D Sakuga Anime 12fps-on-Twos over 24fps pan discipline (zero 60fps AI interpolation)
    anime_bible = route_omni_cinema_production(
        "مشهد أنمي ساكوغا",
        medium="2d_anime_cel",
        genre="2d_cel_and_anime_cinema",
        aspect_ratio="16:9",
        duration_s=36.0,
    )
    fps_cfg = anime_bible["departments"]["1_medium_and_animation_physics"]["fps_and_shutter"]
    assert fps_cfg["master_fps"] == 24
    assert "12fps" in fps_cfg["character_animation_fps"]

    # Verify Monumental Epic 3-Plane Anti-Crowd-Melt + 1.5s Acoustic Silence Drop
    epic_bible = route_omni_cinema_production(
        "فيلم ملحمي تاريخي بمعركة كبرى",
        genre="monumental_epic_spectacle",
        aspect_ratio="2.39:1",
        duration_s=48.0,
    )
    crowd_cfg = epic_bible["departments"]["3_worldbuilding_and_relational_scale_lock"]["three_plane_epic_crowd_staging"]
    assert crowd_cfg["required"] is True
    assert "plane_1_foreground_0_to_2m" in crowd_cfg
    act3 = epic_bible["departments"]["5_epic_editorial_and_modern_nle_handoff"]["rhythm_and_act_structure"]["acts"][2]
    assert act3["acoustic_silence_drop"]["enabled"] is True
    assert act3["acoustic_silence_drop"]["duration_s"] == 1.5


def test_shot_breakdown_voice_lock_gate_m_and_audit_rejections() -> None:
    """Verify GATE-1B shot breakdown separation, Gate M speech_mode, and 10-Point Audit failure detection."""
    shots_pkg = compile_cinema_shot_breakdown(
        "فيلم خيال علمي أسطوري مع بوابة زمنية وتجميد المطر",
        shot_count=6,
        medium="hybrid_vfx_live",
        vfx_trick="vfx_03_bullet_time_orbital_freeze",
        aspect_ratio="16:9",
        duration_s=36.0,
    )
    assert shots_pkg["valid"] is True
    assert shots_pkg["shot_count"] == 6

    frames_shots = [s for s in shots_pkg["shots"] if s["flow_generation_mode"] == "flow-frame-to-video"]
    assert len(frames_shots) >= 1
    for sh in frames_shots:
        assert sh["voice_locked_dialogue_allowed"] is False
        assert sh["gate_m_speech_mode"] == "mos_silent_action"
        assert sh["vfx_layers_active"] <= 3
        assert "single-camera" in sh["keyframe_requirement"].lower()

    for sh in shots_pkg["shots"]:
        assert sh["gate_m_speech_mode"] in ("onscreen_character_dialogue", "mos_silent_action")

    # Mutate plan to violate Voice-Lock on Frames and VFX > 3 layers -> Audit must fail
    bad_pkg = copy.deepcopy(shots_pkg)
    bad_pkg["shots"][3]["flow_generation_mode"] = "flow-frame-to-video"
    bad_pkg["shots"][3]["voice_locked_dialogue_allowed"] = True
    bad_pkg["shots"][3]["vfx_layers_active"] = 5
    audit_res = audit_cinema_vfx_and_epic_plan(bad_pkg)
    assert audit_res["valid"] is False
    assert audit_res["checks"]["2_voice_lock_vs_vfx_frames_separation"] is False
    assert audit_res["checks"]["3_three_layer_vfx_ceiling"] is False


def test_relational_scale_and_optical_sanitizer() -> None:
    """Verify superlatives, raw lens strings, equipment nouns, and negative emitters are rewritten."""
    raw = "Shot on 35mm f/1.4 on a tripod of a huge colossal spaceship with no glowing thrusters"
    san = translate_scale_and_optics_for_flow(
        raw,
        pillar_id="scifi_and_futuristic_worlds",
        aspect_ratio="2.39:1",
    )
    out_prompt = san["sanitized_flow_prompt"].lower()
    assert san["rewrite_count"] == 4
    assert "huge" not in out_prompt
    assert "colossal" not in out_prompt
    assert "35mm" not in out_prompt
    assert "tripod" not in out_prompt
    assert "no glowing" not in out_prompt
    assert "full-bleed borderless" in out_prompt


def test_lint_package_cinema_vfx_direct_cli(tmp_path: Path) -> None:
    """Verify `lint_package.py cinema-vfx-direct` CLI across list, plan, shots, sanitize, and audit."""
    cli = str(ROOT_DIR / "scripts" / "lint_package.py")

    res_list = subprocess.run(
        [sys.executable, cli, "cinema-vfx-direct", "--mode", "list", "--category", "all"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    parsed_list = json.loads(res_list.stdout)
    assert parsed_list["pillar_count"] == 8
    assert parsed_list["vfx_trick_count"] == 12

    bible_out = tmp_path / "bible.json"
    subprocess.run(
        [
            sys.executable,
            cli,
            "cinema-vfx-direct",
            "--mode",
            "plan",
            "--brief",
            "فيلم خيال علمي ملحمي مع بوابة زمنية",
            "--aspect-ratio",
            "2.39:1",
            "--out",
            str(bible_out),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert bible_out.is_file()
    bible_data = json.loads(bible_out.read_text(encoding="utf-8"))
    assert bible_data["valid"] is True

    shots_out = tmp_path / "shots.json"
    subprocess.run(
        [
            sys.executable,
            cli,
            "cinema-vfx-direct",
            "--mode",
            "shots",
            "--brief",
            "مشهد أنمي أسطوري قتال سيوف",
            "--medium",
            "2d_anime_cel",
            "--vfx-trick",
            "vfx_03_bullet_time_orbital_freeze",
            "--shots",
            "6",
            "--aspect-ratio",
            "16:9",
            "--out",
            str(shots_out),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert shots_out.is_file()

    res_san = subprocess.run(
        [
            sys.executable,
            cli,
            "cinema-vfx-direct",
            "--mode",
            "sanitize",
            "--brief",
            "Shot on 35mm f/1.4 of a huge colossal ship with no glowing thrusters",
            "--pillar",
            "scifi_and_futuristic_worlds",
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert json.loads(res_san.stdout)["rewrite_count"] >= 3

    res_aud = subprocess.run(
        [sys.executable, cli, "cinema-vfx-direct", "--mode", "audit", "--plan-json", str(shots_out)],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert json.loads(res_aud.stdout)["valid"] is True


def test_guardrail_2_reference_46_isolation_across_12_profiles() -> None:
    """Verify Reference #46 is allowed in Profiles 02/07/08/12 and blocked in all other 8 profiles."""
    matrix = load_routing_matrix()
    ref46 = "references/46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md"
    assert (ROOT_DIR / ref46).is_file()

    for pkey in ALLOWED_OMNI_PROFILES:
        iso = resolve_isolated_references_for_profile(pkey, matrix)
        assert ref46 in iso["allowed_legacy_references"], f"Expected {ref46} allowed in {pkey}"
        assert ref46 not in iso["blocked_legacy_references"], f"Unexpectedly blocked in {pkey}"

    for pkey in BLOCKED_OMNI_PROFILES:
        iso = resolve_isolated_references_for_profile(pkey, matrix)
        assert ref46 in iso["blocked_legacy_references"], f"Expected {ref46} blocked in {pkey}"
        assert ref46 not in iso["allowed_legacy_references"], f"Unexpectedly allowed in {pkey}"


def test_v21_1_invariants_frozen_61_mcp_privacy_zero_cost_boast_and_zero_purged_tools() -> None:
    """Verify frozen 61 MCP tools, SKILL.md byte cap, zero privacy leaks, zero cost-boasting, and zero purged tools."""
    assert len(craft_stdio_server.TOOL_DEFINITIONS) == 61
    assert (ROOT_DIR / "SKILL.md").stat().st_size <= 38912

    new_files = (
        ROOT_DIR / "scripts" / "omni_cinema_vfx_and_genre_director.py",
        ROOT_DIR / "resources" / "cinema_genres_vfx_and_animation_registry.json",
        ROOT_DIR / "references" / "46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md",
    )
    cost_boast_re = re.compile(
        r"(0-credit|zero-credit|\$0\.00|blocking credit waste|صفر رصيد|توفير الرصيد)",
        re.IGNORECASE,
    )
    purged_re = re.compile(
        r"\b(filmora|wondershare|cinema[\s_]*4d|c4d|apple[\s_]*motion|"
        r"veed[\s_.]*io|synthesia|magiclight|opusclip)\b",
        re.IGNORECASE,
    )
    for fp in new_files:
        assert fp.is_file(), f"Missing merged file: {fp}"
        txt = fp.read_text(encoding="utf-8")
        assert cost_boast_re.search(txt) is None, f"Cost-boasting term found in {fp.name}"
        assert purged_re.search(txt) is None, f"Purged proprietary tool found in {fp.name}"
        leak = scan_privacy_leaks(fp)
        assert leak["passed"], f"Privacy leak in {fp.name}: {leak['findings']}"
