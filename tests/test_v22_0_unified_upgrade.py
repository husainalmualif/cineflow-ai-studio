#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression & acceptance tests for CineFlow AI Studio v23.0.1 Zero-Loss Unified Upgrade."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
for _p in (str(ROOT_DIR), str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import acoustic_worldizing_foley_engine as awe  # noqa: E402
import blender_25d_and_3d_studio_engine as bl_eng  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as c12  # noqa: E402
import compile_gemini_skill_bundle as bundle_comp  # noqa: E402
import craft_stdio_server as mcp_srv  # noqa: E402
import feature_film_3d_compositor_and_blender_bridge as ff3d  # noqa: E402
import nle_project_exporters as nle_exp  # noqa: E402
import post_production_engine as pp_eng  # noqa: E402
import router_cli  # noqa: E402
import smart_human_montage_and_live_nle as shm  # noqa: E402
from studio_config import STUDIO_VERSION  # noqa: E402


class CineFlowV22UnifiedUpgradeTests(unittest.TestCase):
    """Verify zero-loss merge, 4 new v22 capabilities, 5 field fixes & frozen 61 MCP tools."""

    def test_01_version_skill_budget_and_frozen_61_mcp_tools(self) -> None:
        self.assertEqual(STUDIO_VERSION, "23.0.1")
        skill_bytes = (ROOT_DIR / "SKILL.md").stat().st_size
        self.assertLessEqual(skill_bytes, 38_912, f"SKILL.md exceeded cap: {skill_bytes}")
        tools = getattr(mcp_srv, "CRAFT_TOOLS", getattr(mcp_srv, "TOOL_DEFINITIONS", []))
        self.assertEqual(len(tools), 61)
        # Verify zero v21.1.0 modules or local fonts were dropped
        for req_rel in (
            "scripts/comfyui_video_bridge.py",
            "scripts/acoustic_worldizing_foley_engine.py",
            "scripts/transitions_100_and_pro_craft_engine.py",
            "scripts/semantic_vector_motif_engine.py",
            "scripts/auteur_dramaturgy_engine.py",
            "scripts/transhuman_imagination_and_jury_engine.py",
            "scripts/omni_cinema_vfx_and_genre_director.py",
            "scripts/smart_human_montage_and_live_nle.py",
            "scripts/feature_film_3d_compositor_and_blender_bridge.py",
            "scripts/compile_gemini_skill_bundle.py",
            "references/46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md",
            "references/47-smart-multicam-kalman-reframe-and-live-video-nle.md",
            "references/48-feature-film-continuity-zdepth-planar-vfx-and-blender-matchmove.md",
            "gates/gate_3_audio_loudness.py",
        ):
            self.assertTrue((ROOT_DIR / req_rel).is_file(), f"Missing required file: {req_rel}")
        fonts = list((ROOT_DIR / "resources" / "arabic-studio").glob("*.ttf"))
        self.assertGreaterEqual(len(fonts), 54)

    def test_02_profile_isolation_for_ref_47_and_48(self) -> None:
        matrix = router_cli.load_routing_matrix()
        for prof in ("07_cinema_short_films", "08_action_scifi_vfx"):
            iso = router_cli.resolve_isolated_references_for_profile(prof, matrix, ROOT_DIR)
            blocked = " ".join(iso["blocked_legacy_references"])
            allowed = " ".join(iso["allowed_legacy_references"])
            self.assertIn("47-smart-multicam", blocked)
            self.assertIn("48-feature-film", allowed)
        for prof in ("01_commercial_ads", "10_social_reels_sketches", "11_vodcast_edutainment"):
            iso = router_cli.resolve_isolated_references_for_profile(prof, matrix, ROOT_DIR)
            blocked = " ".join(iso["blocked_legacy_references"])
            allowed = " ".join(iso["allowed_legacy_references"])
            self.assertIn("48-feature-film", blocked)
            self.assertIn("47-smart-multicam", allowed)

    def test_03_field_fix_ffmpeg9_and_gbrp_halation(self) -> None:
        args = pp_eng.build_ffmpeg_filter_complex_cli_args("[0:v]null[vout]")
        self.assertEqual(args[0], "-filter_complex")
        self.assertNotIn("-filter_complex_script", args)

        spec = awe.compile_worldizing_afir_and_spatial_spec("tiled_hall", distance_m=1.5, azimuth_deg=0.0)
        self.assertNotIn("again=", spec["ffmpeg_afir_filtergraph"])

        fg = c12.build_collage_ffmpeg_filtergraph({
            "archetype": "abstract_kinetic_blend",
            "canvas": {"width": 1080, "height": 1920},
            "fps": 24,
        })
        self.assertIn("format=gbrp", fg)
        self.assertIn("blend=all_mode=screen", fg)

    def test_04_field_fix_gate_m_face_present_and_headless_chrome_harfbuzz(self) -> None:
        res_non_face = c12.audit_character_mouth_speech_lock(
            [],
            speech_mode="mos_silent_action",
            face_present=False,
            clip_id="SH003_hands_macro",
        )
        self.assertTrue(res_non_face["passed"])
        self.assertEqual(res_non_face["verdict"], "NON_FACE_MOS_SILENT_ACTION_VERIFIED")

        with tempfile.TemporaryDirectory() as tmp:
            html_p = Path(tmp) / "ov.html"
            out_p = Path(tmp) / "ov.png"
            html_p.write_text("<html><body>مرحباً</body></html>", encoding="utf-8")
            cmd = pp_eng.build_headless_chrome_harfbuzz_rgba_cmd(html_p, out_p, width=1080, height=1920)
            self.assertIn("--headless=new", cmd)
            self.assertIn("--default-background-color=00000000", cmd)
            self.assertIn("--force-color-profile=srgb", cmd)

    def test_05_smart_human_montage_word_stage_and_live_nle(self) -> None:
        words = [
            {"word": "أهلاً", "start": 0.2, "end": 0.6},
            {"word": "اليوم", "start": 2.9, "end": 3.4},
            {"word": "نتعلم", "start": 6.2, "end": 6.8},
        ]
        directives = [
            {"anchor_word": "اليوم", "layout": "SPLIT_STAGE", "headline": "محور أول"},
            {"anchor_word": "نتعلم", "layout": "FULL_STAGE", "headline": "ملخص"},
        ]
        stage = shm.resolve_word_anchored_stage_scenes(words, directives, total_duration_s=10.0)
        self.assertIn("scenes", stage)
        self.assertGreaterEqual(len(stage["scenes"]), 1)

        with tempfile.TemporaryDirectory() as tmp:
            vid_p = Path(tmp) / "demo.mp4"
            vid_p.write_bytes(b"")
            nle_dir = Path(tmp) / "nle"
            nle = shm.build_live_video_web_nle_studio(
                nle_dir,
                video_sources=[str(vid_p)],
                words=words,
                aspect_ratio="9:16",
            )
            self.assertTrue((nle_dir / "index.html").is_file() or any(nle_dir.glob("*.html")))
            self.assertTrue(nle.get("valid", True))

    def test_06_feature_film_fountain_180_axis_zdepth_planar_and_blender_bridge(self) -> None:
        script = (
            "# الفصل الأول\n"
            "داخلي - قاعة العرش - ليل\n"
            "البطل يمسك السيف تحت المطر.\n"
            "البطل (بهدوء): افتحوا البوابة.\n"
            "خارجي - فناء القلعة - فجر\n"
            "القائد ينظر نحو الأفق.\n"
        )
        parsed = ff3d.parse_fountain_screenplay(script, default_aspect_ratio="2.39:1", target_fps=24)
        self.assertGreaterEqual(len(parsed["scenes"]), 2)

        axis = ff3d.audit_180_degree_axis_and_eyeline([
            {"shot_id": "S1", "scene_id": "SC1", "camera_azimuth_deg": 20.0, "line_side": 1, "focal_length_mm": 35},
            {"shot_id": "S2", "scene_id": "SC1", "camera_azimuth_deg": -25.0, "line_side": -1, "focal_length_mm": 50},
        ])
        self.assertFalse(axis.get("passed", True))
        codes = " ".join(v.get("code", "") for v in axis.get("violations", []))
        self.assertIn("CONTINUITY_180_AXIS_CROSS", codes)

        zfg = ff3d.compile_zdepth_occlusion_and_lightwrap_filtergraph(aspect_ratio="2.39:1", fps=24)
        self.assertTrue(zfg["valid"])
        self.assertIn("format=gbrp", zfg["filter_complex"])

        pfg = ff3d.compile_planar_corner_pin_hud_filtergraph(
            {"top_left": [320, 220], "top_right": [920, 205], "bottom_left": [305, 625], "bottom_right": [940, 610]},
            aspect_ratio="2.39:1",
            fps=24,
            hud_label_text="القطاع B7 سرعة 240 km/h",
        )
        self.assertTrue(pfg["valid"])
        self.assertIn("<bdi dir=\"ltr\">", pfg["bidi_safe_hud_html"])

        mm = bl_eng.compile_matchmove_exr_bridge_plan(aspect_ratio="2.39:1", fps=24, solve_error_px=0.22)
        self.assertTrue(mm["valid"])
        self.assertTrue(mm["safety_audit"]["passed"])

    def test_07_theatrical_nle_dimensions_and_bundle_compiler_tempdir(self) -> None:
        self.assertEqual(nle_exp.CINEMA_AND_SOCIAL_DIMENSIONS["2.39:1"], (2048, 858))
        self.assertEqual(nle_exp.CINEMA_AND_SOCIAL_DIMENSIONS["4k_scope"], (3840, 1608))
        self.assertEqual(nle_exp.CINEMA_AND_SOCIAL_DIMENSIONS["1.85:1"], (1998, 1080))
        self.assertEqual(nle_exp.CINEMA_AND_SOCIAL_DIMENSIONS["1.43:1"], (2048, 1432))

        with tempfile.TemporaryDirectory() as tmp:
            out_bundle = Path(tmp) / "bundle_out"
            rep = bundle_comp.compile_skill_bundle(ROOT_DIR, out_bundle)
            self.assertLess(rep["total_files"], 100, f"Bundle had {rep['total_files']} files")
            self.assertTrue((out_bundle / "SKILL.md").is_file())
            self.assertTrue((out_bundle / "references" / "47-smart-multicam-kalman-reframe-and-live-video-nle.md").is_file())
            self.assertTrue((out_bundle / "references" / "48-feature-film-continuity-zdepth-planar-vfx-and-blender-matchmove.md").is_file())

    def test_08_zero_cost_boasting_in_updated_v22_files(self) -> None:
        cb_re = re.compile(r"(0-credit|zero-credit|\$0\.00|blocking credit waste|صفر رصيد|توفير الرصيد)", re.I)
        for rel in (
            "scripts/studio_config.py",
            "scripts/smart_human_montage_and_live_nle.py",
            "scripts/feature_film_3d_compositor_and_blender_bridge.py",
            "scripts/compile_gemini_skill_bundle.py",
            "references/47-smart-multicam-kalman-reframe-and-live-video-nle.md",
            "references/48-feature-film-continuity-zdepth-planar-vfx-and-blender-matchmove.md",
        ):
            txt = (ROOT_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(cb_re.search(txt), f"Cost-boasting string leaked into {rel}")


if __name__ == "__main__":
    unittest.main()
