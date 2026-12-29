#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression suite for CineFlow AI Studio v19.2.0:
- 100-Transition x 4-Axis Combinatorial Engine (59 FFmpeg xfade / maskedmerge / displace,
  14 gl-transitions GLSL shaders, Remotion v4, OTIO Transition.1)
- 80% Clean Hard/J/L Cut Spice-Ratio Governor & Case-A / High-Velocity Exemptions
- Asymmetric Short-Clip Handle Solver (>= 4f, consumed <= dur - 0.03s, zero stream_loop)
- Synchronized Multi-Panel Split-Screen Choreography Validator (0px lag, z_index evenodd)
- 7-Pillar Pacing & Visual Breathing Room Auditor (<= 2.0s static holds, post-wave rest)
- Constant-Power Spatial Stereo Panning (L^2+R^2=1, VO centered) & 3-Layer SFX + Mic De-Essing
- Spectral-Centroid & Active-RMS Surgical Patch Seam Auditor + Full-Turn Fallback
- 85-Skill Pro-Editor Craft Matrix (7 Domains x 3 Specialization Axes)
- Platform VBR 2-Pass & YouTube 4K VP9/AV1 Delivery Matrix (-use_editlist 0, Closed GOP)
- "Eighteen Apps. One Craft." 18-App Official Rust ArtCraft Router across 7 Stages
- OTIO Transition.1 Export, 12-Point QA Check #5/#6 Hooks, CLI & Craft MCP Tool #55
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

import collage_25d_aesthetics_and_12point_qa_engine as qa12  # noqa: E402
import craft_stdio_server  # noqa: E402
import nle_project_exporters as nle  # noqa: E402
import transitions_100_and_pro_craft_engine as eng  # noqa: E402
from studio_config import STUDIO_VERSION  # noqa: E402


class TestV192Transitions100AndProCraft(unittest.TestCase):
    """Verify every v19.2.0 engine function, OTIO/QA hook, CLI subcommand, and MCP Tool #55."""

    def test_registry_completeness_100_transitions_59_xfade_85_skills_18_artcraft(self) -> None:
        reg = eng.load_transitions_100_and_craft_85_registry()
        self.assertEqual(reg["registry_version"], STUDIO_VERSION)
        self.assertEqual(len(reg["transitions_100"]), 100)
        self.assertEqual(len(reg["ffmpeg_xfade_59"]), 59)
        self.assertEqual(len(reg["glsl_reference_shaders"]), 14)
        self.assertEqual(len(reg["pro_editor_skills_85"]), 85)
        apps = reg["artcraft_18_unified_craft"]["apps"]
        self.assertEqual(len(apps), 18)
        app_ids = {a["id"] for a in apps}
        for added in ("texturecraft", "materialcraft", "cadcraft", "stencilcraft", "craftanything"):
            self.assertIn(added, app_ids)
        self.assertEqual(len(reg["artcraft_18_unified_craft"]["stage_matrix_7"]), 7)

    def test_route_and_compile_transition_4axis_across_4_backends(self) -> None:
        res = eng.route_and_compile_transition_4axis(
            1,
            direction="ltr",
            easing="back_out_1_4",
            optical_layer="warm_light_leak",
            duration_frames=10,
            fps=30,
            target_cut_s=4.0,
            peak_ms=120.0,
        )
        self.assertTrue(res["valid"])
        self.assertEqual(res["transition"]["slug"], "whip_pan_lr")
        self.assertEqual(res["backends"]["ffmpeg"]["transition_name"], "slideright")
        self.assertEqual(res["backends"]["otio_davinci"]["OTIO_SCHEMA"], "Transition.1")
        self.assertEqual(res["backends"]["otio_davinci"]["transition_type"], "SMPTE_Dissolve")
        self.assertEqual(res["four_axes"]["easing_spec"]["gsap"], "back.out(1.4)")
        self.assertIn("lightLeak", str(res["backends"]["remotion_v4"]["optical_effect"]))

        # Maskedmerge & displace routing
        res_mask = eng.route_and_compile_transition_4axis("paper_tear_collage_cut", backend="auto")
        self.assertTrue(res_mask["valid"])
        self.assertEqual(res_mask["backends"]["ffmpeg"]["mode"], "ffmpeg_maskedmerge_track_matte")
        res_disp = eng.route_and_compile_transition_4axis(86, backend="auto")
        self.assertTrue(res_disp["valid"])
        self.assertEqual(res_disp["backends"]["ffmpeg"]["mode"], "ffmpeg_displace_uv")
        self.assertEqual(res_disp["selected_backend"], "glsl_canvas")

        # Unknown transition returns valid=False
        bad = eng.route_and_compile_transition_4axis("nonexistent_transition_xyz")
        self.assertFalse(bad["valid"])

    def test_asymmetric_short_clip_handle_solver_clamps_without_looping(self) -> None:
        res = eng.solve_asymmetric_clip_handles(
            source_duration_s=2.40,
            orig_trim_start_s=0.10,
            orig_slow_pts=1.0,
            n_frames=60,
            req_head_f=10,
            req_tail_f=10,
            is_high_fps=False,
            fps=30,
        )
        self.assertTrue(res["valid"])
        self.assertTrue(res["zero_stream_loop"])
        self.assertGreaterEqual(res["safe_end_margin_s"], 0.029)
        self.assertLessEqual(res["applied_slow_pts"], 1.25)

        hi = eng.solve_asymmetric_clip_handles(
            source_duration_s=2.10,
            orig_trim_start_s=0.05,
            orig_slow_pts=1.0,
            n_frames=60,
            req_head_f=10,
            req_tail_f=10,
            is_high_fps=True,
            fps=30,
        )
        self.assertTrue(hi["valid"])
        self.assertLessEqual(hi["applied_slow_pts"], 1.44)

    def test_spice_ratio_governor_enforces_80pct_clean_cuts_and_exemptions(self) -> None:
        segs_over = [
            {"segment_id": f"s{i}", "start_s": i * 2.0, "transition_in": "whip_pan_lr"}
            for i in range(6)
        ]
        bad = eng.compile_4axis_transition_plan(segs_over, genre="editorial_story")
        self.assertFalse(bad["valid"])
        self.assertEqual(bad["violations"][0]["code"], "TRANSITION_SPICE_RATIO_EXCEEDED")

        # Case-A client sheet and high-velocity montage genres are exempt
        ok_case_a = eng.compile_4axis_transition_plan(segs_over, sheet_mode="attached_client_sheet_case_a")
        self.assertTrue(ok_case_a["valid"])
        self.assertTrue(ok_case_a["spice_ratio_exempt"])

        segs_balanced = [
            {"segment_id": "s0", "start_s": 0.0, "transition_in": "hard_cut"},
            {"segment_id": "s1", "start_s": 2.0, "transition_in": "j_cut"},
            {"segment_id": "s2", "start_s": 4.0, "transition_in": "l_cut"},
            {"segment_id": "s3", "start_s": 6.0, "transition_in": "match_cut_motion"},
            {"segment_id": "s4", "start_s": 8.0, "transition_in": "whip_pan_lr"},
            {"segment_id": "s5", "start_s": 10.0, "transition_in": "hard_cut"},
        ]
        ok_bal = eng.compile_4axis_transition_plan(segs_balanced)
        self.assertTrue(ok_bal["valid"])
        self.assertGreaterEqual(ok_bal["clean_cut_ratio"], 0.80)

    def test_split_screen_trajectories_validator_and_z_order_occlusion(self) -> None:
        good_payload = {
            "frames": [
                {
                    "frame": 0,
                    "panels": [
                        {"panel_idx": 0, "x": 40, "y": 320, "w": 300, "h": 1100, "r": 24, "z_index": 1, "alpha": 1.0, "border_alpha": 1.0},
                        {"panel_idx": 1, "x": 380, "y": 340, "w": 300, "h": 1100, "r": 24, "z_index": 2, "alpha": 1.0, "border_alpha": 1.0},
                        {"panel_idx": 2, "x": 720, "y": 360, "w": 300, "h": 1100, "r": 24, "z_index": 3, "alpha": 1.0, "border_alpha": 1.0},
                    ],
                }
            ]
        }
        ok = eng.validate_split_screen_trajectories(good_payload)
        self.assertTrue(ok["valid"])
        self.assertEqual(ok["overlay_sync_lag_px"], 0)

        bad_z = {
            "frames": [
                {
                    "frame": 0,
                    "panels": [
                        {"panel_idx": 0, "x": 40, "y": 320, "w": 300, "h": 1100, "r": 24, "z_index": 1, "alpha": 1.0, "border_alpha": 1.0},
                        {"panel_idx": 1, "x": 380, "y": 340, "w": 300, "h": 1100, "r": 24, "z_index": 1, "alpha": 1.0, "border_alpha": 1.0},
                    ],
                }
            ]
        }
        fail = eng.validate_split_screen_trajectories(bad_z)
        self.assertFalse(fail["valid"])

    def test_7pillar_pacing_static_hold_and_breathing_room_auditor(self) -> None:
        bad_segs = [
            {"segment_id": "s1", "duration_s": 0.9, "shot_scale": "CU"},
            {"segment_id": "s2", "duration_s": 0.8, "shot_scale": "MEDIUM"},
            {"segment_id": "s3", "duration_s": 0.9, "shot_scale": "WIDE"},
            {"segment_id": "s4", "duration_s": 1.0, "shot_scale": "CU"},
            {"segment_id": "s5", "duration_s": 1.4, "shot_scale": "MEDIUM"},
            {"segment_id": "s6", "duration_s": 3.0, "is_static": True, "has_keyframe_motion": False},
        ]
        res = eng.audit_7pillar_pacing_and_breathing_room(bad_segs)
        self.assertFalse(res["passed"])
        codes = {v["code"] for v in res["violations"]}
        self.assertIn("MISSING_VISUAL_BREATHING_ROOM", codes)
        self.assertIn("STATIC_HOLD_EXCEEDS_2S", codes)

        good_segs = [
            {"segment_id": "s1", "duration_s": 0.9, "shot_scale": "CU"},
            {"segment_id": "s2", "duration_s": 0.9, "shot_scale": "MEDIUM"},
            {"segment_id": "s3", "duration_s": 0.9, "shot_scale": "WIDE"},
            {"segment_id": "s4", "duration_s": 0.9, "shot_scale": "CU"},
            {"segment_id": "s5", "duration_s": 2.6, "shot_scale": "WIDE", "is_static": True, "has_keyframe_motion": True},
        ]
        ok = eng.audit_7pillar_pacing_and_breathing_room(good_segs)
        self.assertTrue(ok["passed"])

    def test_constant_power_stereo_panning_3layer_sfx_and_mic_only_deesser(self) -> None:
        pan_sfx = eng.compile_spatial_pan_and_sfx_layering_spec(
            0.85,
            is_voiceover=False,
            target_cut_s=10.0,
            peak_ms=120.0,
            use_riser=True,
            source_type="ai_tts",
            sibilance_crest_db=10.0,
        )
        self.assertTrue(pan_sfx["valid"])
        self.assertAlmostEqual(pan_sfx["constant_power_sum"], 1.0, places=5)
        self.assertGreater(pan_sfx["gain_right"], pan_sfx["gain_left"])
        self.assertEqual(len(pan_sfx["sfx_layers"]), 4)
        self.assertFalse(pan_sfx["de_essing_policy"]["apply_adeesser"])

        vo_mic = eng.compile_spatial_pan_and_sfx_layering_spec(
            0.1,
            is_voiceover=True,
            source_type="recorded_mic",
            sibilance_crest_db=9.5,
        )
        self.assertAlmostEqual(vo_mic["gain_left"], vo_mic["gain_right"], places=5)
        self.assertTrue(vo_mic["de_essing_policy"]["apply_adeesser"])

    def test_spectral_centroid_and_rms_patch_seam_auditor(self) -> None:
        good = eng.audit_patch_spectral_and_rms_seam(1850.0, 2100.0, -21.0, -22.2, -64.0)
        self.assertTrue(good["passed"])
        self.assertEqual(good["recommended_mode"], "in_place_valley_splice")

        bad = eng.audit_patch_spectral_and_rms_seam(1500.0, 3200.0, -18.0, -24.5, -45.0)
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["recommended_mode"], "full_turn_island_fallback")
        self.assertEqual(len(bad["reasons"]), 3)

    def test_85_skill_matrix_delivery_matrix_and_18app_artcraft_router(self) -> None:
        all_sk = eng.query_pro_editor_85_craft_matrix(domain="all")
        self.assertEqual(all_sk["total_registry_skills"], 85)
        self.assertEqual(all_sk["matched_count"], 85)

        audio_sk = eng.query_pro_editor_85_craft_matrix(domain="2_audio_engineering")
        self.assertEqual(audio_sk["matched_count"], 15)

        yt4k = eng.build_delivery_encoding_matrix(platform="youtube_16_9_4k", fps=30, source_height=1080)
        self.assertEqual(yt4k["resolution"], "3840x2160")
        self.assertTrue(yt4k["upscaled_to_4k_for_vp9_av1_tier"])
        self.assertTrue(yt4k["zero_editlist_mp4"])
        self.assertIn("-use_editlist 0", yt4k["ffmpeg_command"])
        self.assertEqual(yt4k["audio_aac_kbps"], 384)

        reels = eng.build_delivery_encoding_matrix(platform="reels_9_16", fps=30)
        self.assertEqual(reels["resolution"], "1080x1920")
        self.assertEqual(reels["bitrate_mbps_range"], [15, 25])

        r18 = eng.route_18app_agentic_micro_craft(
            "stage_4_motion_and_transitions",
            installed_apps=["anicraft", "effectcraft", "vectorcraft", "photocraft"],
        )
        self.assertEqual(r18["total_official_artcraft_apps"], 18)
        self.assertEqual(r18["motto"], "Eighteen apps. One craft.")
        self.assertTrue(r18["filmcraft_arabic_tts_banned"])
        by_id = {x["id"]: x for x in r18["routed_apps"]}
        self.assertTrue(by_id["anicraft"]["available_locally"])
        self.assertFalse(by_id["stencilcraft"]["available_locally"])
        self.assertEqual(by_id["stencilcraft"]["execution_path"], "clean_room_svg_canvas_ffmpeg_fallback")

    def test_otio_transition_1_and_12point_qa_hooks(self) -> None:
        pkg = {
            "project": {"title": "TransitionDemo", "aspect_ratio": "9:16"},
            "blocks": [
                {"block_id": 1, "duration_s": 3.0, "shots": [{"dialogue_ar": "لقطة أولى"}]},
                {
                    "block_id": 2,
                    "duration_s": 3.0,
                    "transition_in": "whip_pan_lr",
                    "transition_frames": 10,
                    "shots": [{"dialogue_ar": "لقطة ثانية"}],
                },
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            out_otio = Path(td) / "timeline.otio"
            nle.export_opentimelineio_otio(pkg, str(out_otio))
            doc = json.loads(out_otio.read_text(encoding="utf-8"))
            v1_children = doc["tracks"]["children"][0]["children"]
            schemas = [c["OTIO_SCHEMA"] for c in v1_children]
            self.assertEqual(schemas, ["Clip.2", "Transition.1", "Clip.2"])
            self.assertEqual(v1_children[1]["transition_type"], "SMPTE_Dissolve")
            self.assertEqual(v1_children[1]["metadata"]["cineflow"]["transition_slug"], "whip_pan_lr")

        # 12-Point QA Check #5 (split_trajectories) & Check #6 (expected_sheet_mode / breathing room)
        base_spec = qa12.compile_and_validate_ai_montage_spec(
            title="QA192",
            project_type="short_performance_ad",
            duration_sec=12.0,
        )["spec"]
        base_spec["split_trajectories"] = {
            "frames": [
                {
                    "frame": 0,
                    "panels": [
                        {"panel_idx": 0, "x": 10, "y": 10, "w": 300, "h": 900, "r": 20, "z_index": 1, "alpha": 1.0, "border_alpha": 1.0},
                        {"panel_idx": 1, "x": 320, "y": 10, "w": 300, "h": 900, "r": 20, "z_index": 2, "alpha": 1.0, "border_alpha": 1.0},
                    ],
                }
            ]
        }
        base_spec["expected_sheet_mode"] = "attached_client_sheet_case_a"
        base_spec["sheet_mode"] = "bespoke_ai_sheet_case_b"
        qa_fail = qa12.audit_12point_forensic_montage_qa(base_spec)
        self.assertFalse(qa_fail["passed"])
        self.assertIsNotNone(qa_fail["split_screen_audit"])
        self.assertTrue(qa_fail["split_screen_audit"]["valid"])
        failed_ids = {c["id"] for c in qa_fail["failed_checks"]}
        self.assertIn(6, failed_ids)

    def test_cli_subcommand_and_mcp_tool_55(self) -> None:
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        tool_names = [t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS]
        self.assertIn("cineflow_100_transitions_and_85_craft_matrix", tool_names)

        mcp_res = craft_stdio_server.dispatch_tool_call(
            "cineflow_100_transitions_and_85_craft_matrix",
            {
                "transition": "film_burn_35mm",
                "direction": "rtl",
                "easing": "expo_in_out",
                "optical_layer": "film_burn_35mm",
                "visual_x_norm": 0.75,
                "delivery_platform": "youtube_16_9_4k",
                "stage_or_skill": "stage_2_design_and_lookdev",
                "craft_domain": "4_motion_graphics",
            },
        )
        self.assertTrue(mcp_res["valid"])
        self.assertEqual(mcp_res["artcraft_18_routing"]["total_official_artcraft_apps"], 18)
        self.assertEqual(mcp_res["craft_matrix_85"]["matched_count"], 15)
        self.assertEqual(mcp_res["delivery_matrix"]["resolution"], "3840x2160")

        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "lint_package.py"),
                "transitions-100-and-craft",
                "--transition",
                "whip_pan_lr",
                "--stage",
                "stage_4_motion_and_transitions",
                "--delivery-platform",
                "youtube_16_9_4k",
                "--pan-x",
                "0.8",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["artcraft_18_routing"]["total_official_artcraft_apps"], 18)
        self.assertEqual(payload["craft_matrix_85"]["total_registry_skills"], 85)


if __name__ == "__main__":
    unittest.main()
