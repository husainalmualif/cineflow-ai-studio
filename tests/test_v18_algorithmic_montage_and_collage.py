#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive v18.0.0 test suite: Algorithmic Montage Theory, Multi-Layer V1-V7 Collage,
Spatial Eye-Trace, Peak Speed-Ramps, Visual Aesthetics & Strict Retro Separation,
Asset-Scarcity Rules, AI JSON Montage Spec, Cut-Aware Flash Fix, 12-Point QA & 50 MCP Tools.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
MCP_DIR = ROOT / "mcp"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

import algorithmic_montage_and_eyetrace_engine as ame  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as cae  # noqa: E402
import craft_stdio_server  # noqa: E402
import motion_grammar_corpus_and_foley_engine as mgf  # noqa: E402
import studio_config  # noqa: E402
import typography_engine  # noqa: E402


class TestV18AlgorithmicMontageAndCollage(unittest.TestCase):
    """Verify every v18.0.0 engine, schema, preset, cut-aware flash fix, CLI & 50 MCP tools."""

    def test_version_skill_size_and_50_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "20.4.0")
        self.assertEqual(ame.ENGINE_VERSION, "20.4.0")
        self.assertEqual(cae.ENGINE_VERSION, "20.4.0")
        self.assertEqual(mgf.ENGINE_VERSION, "20.4.0")

        manifest_path = ROOT / "SKILL.md" if (ROOT / "SKILL.md").is_file() else ROOT / "GUIDE.md"
        self.assertTrue(manifest_path.is_file(), f"Missing root manifest: {manifest_path}")
        skill_bytes = manifest_path.stat().st_size
        self.assertLess(skill_bytes, 45000, f"{manifest_path.name} exceeded 45KB budget: {skill_bytes}")

        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        tool_names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        for expected in (
            "cineflow_soviet_and_cut_taxonomy_plan",
            "cineflow_eyetrace_and_peak_speedramp",
            "cineflow_collage_v1_v7_and_aesthetics",
            "cineflow_ai_montage_json_spec",
            "cineflow_forensic_12point_montage_qa",
        ):
            self.assertIn(expected, tool_names)

    def test_murch_weighted_conflict_resolver(self) -> None:
        res = ame.resolve_murch_cut_conflict([
            {"id": "tech_perfect_flat_emotion", "emotion": 0.25, "story": 0.4, "rhythm": 1.0, "eye_trace": 1.0, "screen_2d_plane": 1.0, "space_3d": 1.0},
            {"id": "emotional_truth_slight_jump", "emotion": 0.96, "story": 0.92, "rhythm": 0.7, "eye_trace": 0.6, "screen_2d_plane": 0.5, "space_3d": 0.4},
        ])
        self.assertEqual(res["winner_id"], "emotional_truth_slight_jump")
        self.assertGreater(res["winner_score"], 80.0)
        self.assertAlmostEqual(sum(res["weights"].values()), 1.0, places=4)

    def test_zero_drift_beat_math_alternates_7_and_8_frames(self) -> None:
        # 120 BPM @ 30fps -> 15 frames/beat -> eighth note = 7.5f -> alternates [7, 8] with 0.0 drift
        res = ame.compute_zero_drift_beat_frames(120.0, fps=30, duration_s=16.0, subdivision="eighth")
        self.assertAlmostEqual(res["frames_per_beat"], 15.0, places=3)
        self.assertAlmostEqual(res["step_frames_exact"], 7.5, places=3)
        self.assertEqual(res["unique_step_deltas"], [7, 8])
        self.assertTrue(res["zero_cumulative_drift"])
        self.assertEqual(res["cumulative_drift_frames"], 0.0)
        self.assertGreater(len(res["anti_monotony_cuts"]), 4)

    def test_soviet_5_levels_and_kuleshov(self) -> None:
        kuleshov = ame.plan_soviet_montage_sequence("kuleshov", fps=24)
        self.assertEqual(kuleshov["shot_count"], 3)
        self.assertTrue(kuleshov["passed"])

        metric = ame.plan_soviet_montage_sequence("metric", fps=24, shot_count=7)
        self.assertTrue(metric["passed"])
        fast_shots = [s for s in metric["shots"] if s["duration_frames"] < 12]
        self.assertTrue(fast_shots)
        for sh in fast_shots:
            self.assertTrue(sh["focal_lock_center_required"])
            self.assertEqual(sh["focal_point_xy"], [0.5, 0.5])

        # Intellectual metaphor > 2.0s triggers subtlety warning
        bad_intel = ame.plan_soviet_montage_sequence(
            "intellectual",
            fps=30,
            shots=[
                {"id": "s1", "role": "diegetic_reality", "duration_s": 2.5},
                {"id": "s2", "role": "non_diegetic_metaphor", "duration_s": 3.4},
            ],
        )
        self.assertFalse(bad_intel["passed"])
        self.assertTrue(any("subtlety" in w for w in bad_intel["warnings"]))

        # Overtonal merges all layers
        over = ame.plan_soviet_montage_sequence("overtonal", fps=30, shot_count=6)
        self.assertEqual(over["soviet_mode"], "overtonal")
        self.assertTrue(any(s["intellectual_insert_anchor"] for s in over["shots"]))

    def test_9_cut_frame_physics_and_parallel_vs_crosscutting(self) -> None:
        coa = ame.plan_frame_level_cut_taxonomy("cut_on_action", fps=30, is_wide_to_close_fast_action=True)
        self.assertEqual(coa["action_overlap_compensation_frames"], 3)
        self.assertIn("acrossfade=d=", coa["ffmpeg_audio_seam_filter"])

        jc = ame.plan_frame_level_cut_taxonomy("jump_cut", fps=30)
        self.assertGreaterEqual(jc["recommended_punch_in_scale"], 1.08)
        self.assertLessEqual(jc["recommended_punch_in_scale"], 1.14)

        j_cut = ame.plan_frame_level_cut_taxonomy("j_cut", fps=30)
        l_cut = ame.plan_frame_level_cut_taxonomy("l_cut", fps=30)
        self.assertLess(j_cut["audio_lead_or_trail_frames"], 0)
        self.assertGreater(l_cut["audio_lead_or_trail_frames"], 0)

        bad_axial = ame.plan_frame_level_cut_taxonomy("axial_progression", fps=30, angle_delta_deg=15.0)
        self.assertFalse(bad_axial["passed"])

        cc = ame.plan_parallel_vs_crosscutting_schedule("cross_cutting", fps=30)
        self.assertTrue(cc["converges_in_same_time"])
        self.assertGreater(cc["segments"][0]["duration_s"], cc["segments"][-1]["duration_s"])

        doc = ame.plan_documentary_radio_and_broll(total_duration_s=90.0)
        self.assertEqual(doc["workflow"], "A-Roll_Radio_Edit_First_Then_B-Roll_Layering")
        self.assertTrue(doc["return_to_aroll_on_emotional_peaks"])

    def test_eyetrace_continuity_and_crosscut_peak_speedramp(self) -> None:
        smooth = ame.audit_eyetrace_continuity([
            {"scene_id": "s1", "duration_s": 0.9, "focal_point_xy": [0.50, 0.42]},
            {"scene_id": "s2", "duration_s": 0.8, "focal_point_xy": [0.54, 0.45]},
            {"scene_id": "s3", "duration_s": 1.1, "focal_point_xy": [0.48, 0.44]},
        ])
        self.assertTrue(smooth["passed"])
        self.assertLess(smooth["max_saccade_distance"], 0.15)

        jarring = ame.audit_eyetrace_continuity([
            {"scene_id": "s1", "duration_s": 0.8, "focal_point_xy": [0.12, 0.18]},
            {"scene_id": "s2", "duration_s": 0.7, "focal_point_xy": [0.88, 0.84]},
        ])
        self.assertFalse(jarring["passed"])
        self.assertEqual(jarring["violations"][0]["code"], "EYETRACE_EXCESSIVE_FAST_SACCADE")

        ramp = ame.build_crosscut_peak_velocity_ramp_filter(fps=30, ramp_frames=8, peak_speed=6.0)
        self.assertEqual(ramp["peak_speed_pct"], 600.0)
        self.assertTrue(ramp["motion_blur_enabled"])
        self.assertIn("tblend=all_mode=average", ramp["ffmpeg_filter_complex"])
        self.assertIn("concat=n=4", ramp["ffmpeg_filter_complex"])

    def test_5_collage_archetypes_v1_v7_and_no_black_bar_shrink(self) -> None:
        presets = cae.load_collage_and_aesthetics_presets()
        self.assertEqual(len(presets["collage_archetypes"]), 5)
        for arch in presets["collage_archetypes"]:
            plan = cae.plan_collage_v1_v7_stack(arch, fps=30, aspect_ratio="9:16")
            self.assertTrue(plan["passed"], f"Archetype {arch} failed: {plan['warnings']}")
            tracks = {lyr["track"] for lyr in plan["layers_v1_v7"]}
            for tr in ("V1", "V2", "V3", "V5", "V6", "V7"):
                self.assertIn(tr, tracks)
            ff = cae.build_collage_ffmpeg_filtergraph(plan)
            self.assertIn("[vout]", ff)

        # Reject shrink_full_frame_black_bars
        bad = cae.plan_collage_v1_v7_stack(
            "grid_asymmetric_split",
            panels=[{"id": "p1", "crop_mode": "shrink_full_frame_black_bars"}],
        )
        self.assertFalse(bad["passed"])
        self.assertTrue(any("shrink_full_frame_black_bars" in w for w in bad["warnings"]))

    def test_visual_aesthetics_and_strict_retro_non_mixing(self) -> None:
        kt = cae.compile_visual_aesthetic_and_retro_profile(
            "kinetic_typography_hero",
            sentence_ar="تحقيق 300% نمو في أول ثانية",
        )
        self.assertTrue(kt["passed"])
        self.assertEqual(kt["arabic_rules"]["letter_spacing_px"], 0)
        self.assertTrue(kt["arabic_rules"]["zero_character_split"])
        hero_tokens = [t for t in kt["sentence_hierarchy_tokens"] if t["role"] == "hero_keyword"]
        self.assertEqual(len(hero_tokens), 1)
        self.assertGreaterEqual(hero_tokens[0]["scale_multiplier"], 1.8)

        mini = cae.compile_visual_aesthetic_and_retro_profile("minimalist_editorial")
        self.assertEqual(mini["negative_space_ratio_range"], [0.45, 0.65])
        self.assertTrue(mini["sharp_whooshes_forbidden"])

        vox = cae.compile_visual_aesthetic_and_retro_profile("ui_screen_centric_vox")
        self.assertEqual(vox["click_press_physics"]["scale"], 0.94)
        self.assertEqual(vox["click_press_physics"]["duration_frames"], 3)

        # Clean Super 8 passes
        s8_ok = cae.compile_visual_aesthetic_and_retro_profile(
            "retro_super8_16mm",
            requested_artifacts=["organic_film_grain", "gate_weave", "halation"],
        )
        self.assertTrue(s8_ok["passed"])

        # Mixing Super 8 with VHS scanlines/tracking_bars FAILS
        s8_bad = cae.compile_visual_aesthetic_and_retro_profile(
            "retro_super8_16mm",
            requested_artifacts=["organic_film_grain", "scanlines", "tracking_bars"],
        )
        self.assertFalse(s8_bad["passed"])
        self.assertEqual(s8_bad["violations"][0]["code"], "RETRO_CROSS_FAMILY_CONTAMINATION")

        # Mixing VHS with sprocket_holes FAILS
        vhs_bad = cae.compile_visual_aesthetic_and_retro_profile(
            "retro_vhs_hi8",
            requested_artifacts=["scanlines", "sprocket_holes"],
        )
        self.assertFalse(vhs_bad["passed"])

        scribble = cae.compile_visual_aesthetic_and_retro_profile("rotoscope_scribble_12fps")
        self.assertEqual(scribble["scribble_fps"], 12)
        parallax = cae.compile_visual_aesthetic_and_retro_profile("parallax_3d_projection")
        self.assertTrue(parallax["clean_plate_inpainting_required"])

    def test_decision_matrix_asset_scarcity_and_ai_montage_json_spec(self) -> None:
        presets = cae.load_collage_and_aesthetics_presets()
        self.assertEqual(len(presets["project_decision_matrix"]), 6)
        self.assertEqual(len(presets["asset_scarcity_rules"]), 3)

        for scarcity_mode, expected_vis in (
            ("audio_or_script_only", "kinetic_typography_hero"),
            ("static_photos_only", "parallax_3d_projection"),
            ("single_static_talking_head", None),
        ):
            routed = cae.select_paradigm_and_scarcity_compensation(
                project_type="youtube_documentary",
                available_assets=scarcity_mode,
            )
            self.assertTrue(routed["scarcity_compensation_active"])
            if expected_vis:
                self.assertEqual(routed["recommendation"]["visual_aesthetic"], expected_vis)

        compiled = cae.compile_and_validate_ai_montage_spec(
            title="Editorial Launch Film",
            project_type="short_performance_ad",
            aspect_ratio="9:16",
            bpm=120.0,
            fps=30,
        )
        self.assertTrue(compiled["validation"]["valid"], compiled["validation"])
        schema = cae.load_ai_montage_spec_schema()
        self.assertIn("timeline_scenes", schema["required"])

        # Reject invalid spec (non-zero Arabic letter_spacing)
        bad_spec = json.loads(json.dumps(compiled["spec"]))
        bad_spec["design_system"]["arabic_typography"]["letter_spacing"] = 2
        val = cae.validate_ai_montage_spec(bad_spec)
        self.assertFalse(val["valid"])

    def test_cut_aware_flash_fix_distinguishes_declared_cuts_from_glitches(self) -> None:
        # Simulate 30fps stream with a single clean hard cut at t=2.0s (frame 60)
        diffs = [2.0] * 120
        diffs[60] = 68.0  # clean cut between two steady shots

        # With declared cut at frame 60 in timeline_scenes -> 0 false-positive flashes!
        plan_with_cut = {
            "fps": 30,
            "timeline_scenes": [
                {"scene_id": "S1", "start_frame": 0, "end_frame": 60},
                {"scene_id": "S2", "start_frame": 60, "end_frame": 120},
            ],
        }
        res_clean = mgf.audit_rendered_motion_and_craft(plan=plan_with_cut, frame_luma_diffs=diffs, fps=30)
        self.assertTrue(res_clean["passed"], res_clean["craft_gate"])
        self.assertEqual(res_clean["motion_audit"]["one_frame_flashes"], 0)
        self.assertEqual(res_clean["motion_audit"]["verified_intentional_hard_cuts"], 1)

        # Undeclared mid-shot spike at frame 30 (not in EDL) -> caught!
        diffs_undeclared = list(diffs)
        diffs_undeclared[30] = 75.0
        res_undeclared = mgf.audit_rendered_motion_and_craft(plan=plan_with_cut, frame_luma_diffs=diffs_undeclared, fps=30)
        self.assertFalse(res_undeclared["passed"])
        self.assertEqual(res_undeclared["motion_audit"]["one_frame_flashes"], 1)

        # Genuine 1-frame flash (back-to-back double spike even near cut) -> caught!
        diffs_double = list(diffs)
        diffs_double[61] = 66.0
        res_double = mgf.audit_rendered_motion_and_craft(plan=plan_with_cut, frame_luma_diffs=diffs_double, fps=30)
        self.assertFalse(res_double["passed"])
        self.assertGreaterEqual(res_double["motion_audit"]["one_frame_flashes"], 1)

    def test_12point_forensic_qa_pass_and_targeted_failures(self) -> None:
        spec = cae.compile_and_validate_ai_montage_spec(
            title="QA Pass Showcase",
            project_type="short_performance_ad",
            aspect_ratio="9:16",
            bpm=120.0,
            fps=30,
            duration_sec=12.0,
        )["spec"]
        qa_pass = cae.audit_12point_forensic_montage_qa(spec, measured_lufs=-14.0, measured_dbtp=-1.2)
        self.assertTrue(qa_pass["passed"], qa_pass["failed_checks"])
        self.assertEqual(qa_pass["score_12"], 12)

        # Targeted failure: fade_from_black hook + bad true peak + bad eye-trace jump
        bad_spec = json.loads(json.dumps(spec))
        bad_spec["timeline_scenes"][0]["cut_in_type"] = "fade_from_black"
        bad_spec["timeline_scenes"][0]["end_frame"] = 24
        bad_spec["timeline_scenes"][0]["focal_point_xy"] = [0.1, 0.1]
        bad_spec["timeline_scenes"][1]["start_frame"] = 24
        bad_spec["timeline_scenes"][1]["end_frame"] = 48
        bad_spec["timeline_scenes"][1]["focal_point_xy"] = [0.9, 0.9]
        qa_fail = cae.audit_12point_forensic_montage_qa(bad_spec, measured_lufs=-14.0, measured_dbtp=-0.2)
        self.assertFalse(qa_fail["passed"])
        failed_names = {c["name"] for c in qa_fail["failed_checks"]}
        self.assertIn("eyetrace_spatial_continuity", failed_names)
        self.assertIn("in_media_res_hook_and_reverb_payoff", failed_names)
        self.assertIn("delivery_spec_lock_lufs_dbtp_pcm", failed_names)

    def test_5_new_mcp_tools_dispatch_and_5_new_cli_commands(self) -> None:
        mcp_calls = [
            ("cineflow_soviet_and_cut_taxonomy_plan", {"mode": "metric", "cut_type": "cut_on_action", "bpm": 120, "fps": 30}),
            ("cineflow_eyetrace_and_peak_speedramp", {"fps": 30, "ramp_frames": 8, "peak_speed": 6.0}),
            ("cineflow_collage_v1_v7_and_aesthetics", {"archetype": "editorial_cutout_2_5d", "aesthetic": "retro_super8_16mm"}),
            ("cineflow_ai_montage_json_spec", {"title": "MCP Spec", "project_type": "saas_product_explainer", "aspect_ratio": "16:9"}),
            ("cineflow_forensic_12point_montage_qa", {"measured_lufs": -14.0, "measured_dbtp": -1.2}),
        ]
        for tool_name, arguments in mcp_calls:
            out = craft_stdio_server.dispatch_tool_call(tool_name, arguments)
            self.assertIsInstance(out, dict, f"MCP tool {tool_name} failed")

        with tempfile.TemporaryDirectory() as tmp:
            spec_path = Path(tmp) / "spec.json"
            cli_runs = [
                ["soviet-and-cut-plan", "--mode", "metric", "--bpm", "120", "--fps", "30"],
                ["eyetrace-and-speedramp", "--fps", "30", "--peak-speed", "6.0"],
                ["collage-and-aesthetic-plan", "--archetype", "grid_asymmetric_split", "--aesthetic", "minimalist_editorial"],
                ["ai-montage-spec", "--title", "CLI Test", "--out", str(spec_path)],
                ["forensic-12point-qa", "--spec", str(spec_path), "--lufs", "-14.0", "--dbtp", "-1.2"],
            ]
            for argv in cli_runs:
                proc = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "lint_package.py"), *argv],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, f"CLI {argv} failed: {proc.stderr}\n{proc.stdout}")
                parsed = json.loads(proc.stdout)
                self.assertIsInstance(parsed, dict)

        # Zero privacy leaks across entire repo including all new v18 artifacts
        priv = typography_engine.scan_privacy_leaks(ROOT)
        self.assertTrue(priv["passed"], priv.get("leaks"))


if __name__ == "__main__":
    unittest.main()
