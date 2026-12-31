#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for CineFlow AI Studio v19.2.0 — Tactile Two-Layer Paper-World Collage,
48 Whole-Layer HarfBuzz-Shaped Arabic Canvas Moves, 6 Deterministic seek(t) Motion Grammars,
Frame-Exact setpts=N Overlay Sync, Zero-Loop B-Roll Guard, Safe f32le ASR Pipe,
CDP sRGB->BT.709 Pipe, Dual-Pass Post-Mix ASR Intelligibility QA, CLI & 53-Tool Craft MCP."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
MCP_DIR = ROOT / "mcp"
for _p in (str(SCRIPTS), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import collage_25d_aesthetics_and_12point_qa_engine as qa12  # noqa: E402
import craft_stdio_server  # noqa: E402
import studio_config  # noqa: E402
import tactile_collage_and_48moves_engine as tac  # noqa: E402


class TestTactileCollageAnd48MovesV1870(unittest.TestCase):
    """Verify v19.2.0 registry, 48 Arabic moves, 6 grammars, firewall, frame-exact sync, BT.709, ASR QA, CLI & MCP #53."""

    def test_version_reference_38_and_53_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "21.0.3")
        self.assertEqual(tac.ENGINE_VERSION, "21.0.3")
        self.assertTrue((ROOT / "references" / "38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md").is_file())
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_tactile_collage_and_48_text_moves", names)

    def test_48_arabic_moves_and_6_grammars_completeness(self) -> None:
        reg = tac.load_tactile_and_48moves_registry()
        self.assertEqual(reg["registry_version"], "21.0.3")
        self.assertEqual(reg["total_arabic_text_moves"], 48)
        self.assertEqual(reg["total_motion_grammars"], 6)

        moves = tac.list_arabic_48_text_moves()
        self.assertEqual(len(moves), 48)
        self.assertEqual(len({m["move_id"] for m in moves}), 48)
        for fam in ("kinetic", "mask", "fx", "shape"):
            self.assertEqual(len(tac.list_arabic_48_text_moves(fam)), 12)
        for mv in moves:
            self.assertTrue(mv["whole_layer_canvas_required"])
            self.assertTrue(mv["zero_char_splitting"])

        grammars = tac.list_6_motion_grammars()
        self.assertEqual(len(grammars), 6)
        gids = {g["grammar_id"] for g in grammars}
        self.assertEqual(
            gids,
            {
                "01_kinetic_typography",
                "02_bento_grid",
                "03_paper_collage",
                "04_documentary_map",
                "05_glass_3d",
                "06_doodle_sketch",
            },
        )
        glass = next(g for g in grammars if g["grammar_id"] == "05_glass_3d")
        self.assertTrue(glass["rule3_ui_chart_logo_5_to_8s_only"])
        self.assertTrue(glass["cloud_trinity_for_cinema"])

    def test_firewall_blocks_forbidden_patterns_and_respects_case_a_and_i5(self) -> None:
        bad = tac.validate_whole_layer_arabic_moves(
            ["fx_03", "unknown_move_99"],
            genre="sacred_elegy_or_khutbah",
            per_char_dom_split=True,
            uses_css_zigzag_polygon=True,
            uses_css_scale_on_bento=True,
            glass_3d_used_for_cinema=True,
        )
        self.assertFalse(bad["valid"])
        codes = {c["code"] for c in bad["conflicts"]}
        self.assertIn("ARABIC_CHARACTER_SPLITTING_FORBIDDEN", codes)
        self.assertIn("PERIODIC_CSS_ZIGZAG_TORN_PAPER_FORBIDDEN", codes)
        self.assertIn("BENTO_CSS_SCALE_DISTORTION_FORBIDDEN", codes)
        self.assertIn("RULE3_GLASS_3D_CINEMA_SUBSTITUTE_FORBIDDEN", codes)
        self.assertIn("I5_GENRE_MOVE_INCOMPATIBLE", codes)
        self.assertIn("UNKNOWN_ARABIC_TEXT_MOVE", codes)

        case_a = tac.validate_whole_layer_arabic_moves(
            ["fx_05"],
            sheet_mode="attached_client_sheet_case_a",
        )
        self.assertTrue(case_a["valid"])
        self.assertEqual(case_a["status"], "CASE_A_CLIENT_SHEET_SUPREMACY")
        self.assertFalse(case_a["override_allowed"])

        blocked_doodle = tac.select_tactile_world_and_moves(
            "Formal academic physics lecture",
            grammar_id="06_doodle_sketch",
            genre="academic_stem_capstone",
        )
        self.assertFalse(blocked_doodle["valid"])
        self.assertEqual(blocked_doodle["status"], "I5_GRAMMAR_BLOCKED")

    def test_paper_world_spec_and_cdp_bt709_args(self) -> None:
        pw = tac.compile_paper_world_canvas_spec("Editorial street festival cutout", aspect_ratio="9:16", fps=30)
        self.assertEqual(pw["materiality"]["torn_edge_layers"], 2)
        self.assertEqual(pw["materiality"]["micro_fibers_count"], 420)
        self.assertTrue(pw["materiality"]["periodic_css_zigzag_banned"])
        self.assertEqual(pw["world_props"]["rotating_sun_radial_ticks"], 40)
        self.assertEqual(pw["world_props"]["perforated_stamps_op"], "destination-out")

        bt = tac.build_cdp_bt709_ffmpeg_args(fps=30, output_mp4="render_bt709.mp4")
        self.assertIn("--force-color-profile=srgb", bt["chrome_flags"])
        self.assertIn("colorspace=bt709", bt["ffmpeg_vf"])
        self.assertIn("-color_primaries", bt["ffmpeg_cmd"])
        self.assertIn("bt709", bt["ffmpeg_cmd"])

    def test_post_mix_asr_intelligibility_and_12point_qa_wiring(self) -> None:
        raw_vo = "ستة وستون مشروعاً شبابياً ينبض بالحياة والطيب والابتكار كل ليلة"
        clean_mix = "ستة وستون مشروعا شبابيا ينبض بالحياة والطيب والابتكار كل ليلة"
        masked_mix = "ستة وستون ... ضجيج ... كل ليلة"

        ok_res = tac.audit_post_mix_asr_intelligibility(raw_vo, clean_mix, min_ratio=0.60)
        self.assertTrue(ok_res["passed"])
        self.assertGreaterEqual(ok_res["overall_ratio"], 0.90)

        fail_res = tac.audit_post_mix_asr_intelligibility(raw_vo, masked_mix, min_ratio=0.60)
        self.assertFalse(fail_res["passed"])
        self.assertGreaterEqual(fail_res["masked_window_count"], 1)

        spec = qa12.compile_and_validate_ai_montage_spec()["spec"]
        qa_pass = qa12.audit_12point_forensic_montage_qa(
            spec,
            raw_vo_transcript=raw_vo,
            mixed_output_transcript=clean_mix,
        )
        self.assertTrue(qa_pass["passed"])
        self.assertTrue(qa_pass["post_mix_asr_audit"]["passed"])

        qa_fail = qa12.audit_12point_forensic_montage_qa(
            spec,
            raw_vo_transcript=raw_vo,
            mixed_output_transcript=masked_mix,
        )
        self.assertFalse(qa_fail["passed"])
        failed_ids = {c["id"] for c in qa_fail["failed_checks"]}
        self.assertIn(8, failed_ids)

    def test_cli_tactile_motion_craft_and_mcp_tool_53(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "lint_package.py"),
                "tactile-motion-craft",
                "--brief",
                "Paper cutout festival reel",
                "--grammar",
                "03_paper_collage",
                "--bt709-args",
                "--raw-asr",
                "ليالي السوق تجمع الفرح والطيب",
                "--mixed-asr",
                "ليالي السوق تجمع الفرح والطيب",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        cli_out = json.loads(proc.stdout)
        self.assertTrue(cli_out["valid"])
        self.assertEqual(cli_out["selected_grammar"]["grammar_id"], "03_paper_collage")
        self.assertTrue(cli_out["post_mix_asr_audit"]["passed"])

        resp = craft_stdio_server.handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": 53,
                "method": "tools/call",
                "params": {
                    "name": "cineflow_tactile_collage_and_48_text_moves",
                    "arguments": {
                        "brief": "Warm live bento dashboard",
                        "grammar_id": "02_bento_grid",
                        "raw_transcript": "أجواء ليلية مفتوحة ومشاريع محلية",
                        "mixed_transcript": "أجواء ليلية مفتوحة ومشاريع محلية",
                    },
                },
            }
        )
        self.assertIsNotNone(resp)
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        mcp_data = json.loads(resp["result"]["content"][0]["text"])
        self.assertTrue(mcp_data["valid"])
        self.assertEqual(mcp_data["selected_grammar"]["grammar_id"], "02_bento_grid")
        self.assertTrue(mcp_data["post_mix_asr_audit"]["passed"])
        self.assertIn("frame_exact_overlay_mux", mcp_data)
        self.assertIn("safe_whisper_asr_pipe", mcp_data)

    def test_v18_8_frame_exact_overlay_zero_loop_broll_window_audit_and_safe_asr(self) -> None:
        mux = tac.build_frame_exact_overlay_mux_spec(fps=30)
        self.assertIn("[0:v]settb=1/30,setpts=N[sp];", mux["filter_complex"])
        self.assertIn("[1:v]settb=1/30,setpts=N[ov];", mux["filter_complex"])
        self.assertIn("-colorspace", mux["ffmpeg_cmd"])
        self.assertTrue(mux["eliminates_bframe_rgba_pts_offset"])

        # Direct clean B-roll
        b_ok = tac.plan_zero_loop_broll_segment(5.0, 0.5, 90, fps=30)
        self.assertFalse(b_ok["allow_stream_loop"])
        self.assertEqual(b_ok["strategy"], "direct_trim_clean")
        self.assertEqual(b_ok["slow_pts_factor"], 1.0)

        # Sufficient total duration, trim_start too late -> clamp trim_start back
        b_clamp = tac.plan_zero_loop_broll_segment(4.99, 2.85, 64, fps=30)
        self.assertFalse(b_clamp["allow_stream_loop"])
        self.assertEqual(b_clamp["strategy"], "trim_start_clamped_zero_loop")
        self.assertLess(b_clamp["adjusted_trim_start_s"], 2.85)
        self.assertGreaterEqual(b_clamp["effective_avail_s"], b_clamp["needed_s"])

        # Short source clip -> smooth setpts slow-mo instead of -stream_loop -1
        b_slow = tac.plan_zero_loop_broll_segment(2.87, 0.20, 102, fps=30)
        self.assertFalse(b_slow["allow_stream_loop"])
        self.assertEqual(b_slow["strategy"], "smooth_setpts_slowmo_zero_loop")
        self.assertEqual(b_slow["adjusted_trim_start_s"], 0.0)
        self.assertGreater(b_slow["slow_pts_factor"], 1.15)
        self.assertIn("setpts=", b_slow["ffmpeg_pts_prefix"])

        # Hidden opaque backdrop allows loop safely
        b_bg = tac.plan_zero_loop_broll_segment(5.5, 0.4, 325, fps=30, is_opaque_covered_backdrop=True)
        self.assertTrue(b_bg["allow_stream_loop"])

        # Window boundary float-rounding leak + destination-out alpha-zoom haze audit
        edl = [
            {"start_frame": 0, "end_frame": 148},
            {"start_frame": 840, "end_frame": 911},
            {"start_frame": 1649, "end_frame": 1974},
        ]
        bad_wins = [
            {"window_id": "hook", "start_frame": 0, "end_frame": 148, "destination_out_with_canvas_alpha_zoom": True},
            {"window_id": "cta", "start_s": 54.97, "end_s": 65.80},
        ]
        aud_bad = tac.audit_integer_window_boundaries_and_cutout_haze(edl, bad_wins, fps=30)
        self.assertFalse(aud_bad["passed"])
        codes = {f["code"] for f in aud_bad["findings"]}
        self.assertIn("CUTOUT_ALPHA_ZOOM_GRAY_HAZE_FORBIDDEN", codes)
        self.assertIn("FLOAT_ROUNDING_ONE_FRAME_LEAK", codes)

        good_wins = [
            {"window_id": "hook", "start_frame": 0, "end_frame": 148},
            {"window_id": "chapter", "start_frame": 840, "end_frame": 911},
            {"window_id": "cta", "start_frame": 1649, "end_frame": 1974},
        ]
        aud_good = tac.audit_integer_window_boundaries_and_cutout_haze(edl, good_wins, fps=30)
        self.assertTrue(aud_good["passed"])
        self.assertEqual(aud_good["finding_count"], 0)

        # Safe FFmpeg 16kHz f32le -> faster-whisper CPU int8 spec
        asr_spec = tac.build_safe_whisper_f32le_decode_spec("mix.mp4", model_size="small", cpu_threads=4)
        self.assertIn("f32le", asr_spec["ffmpeg_decode_cmd"])
        self.assertEqual(asr_spec["whisper_model_kwargs"]["device"], "cpu")
        self.assertEqual(asr_spec["whisper_model_kwargs"]["compute_type"], "int8")
        self.assertTrue(asr_spec["avoid_windows_ctranslate2_cuda_deadlock"])


if __name__ == "__main__":
    unittest.main()
