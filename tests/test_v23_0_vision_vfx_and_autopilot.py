#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive acceptance & regression tests for CineFlow AI Studio v23.0.1 Total Integration."""

from __future__ import annotations

import ast
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
for _p in (str(ROOT_DIR), str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import autopilot_pipeline as ap  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as c12  # noqa: E402
import comfyui_video_bridge as cwb  # noqa: E402
import compile_gemini_skill_bundle as bundler  # noqa: E402
import craft_stdio_server as mcp_srv  # noqa: E402
import feature_film_3d_compositor_and_blender_bridge as ff3d  # noqa: E402
from post_production_engine import resolve_ffmpeg_binary  # noqa: E402
import smart_human_montage_and_live_nle as shm  # noqa: E402
from studio_config import STUDIO_VERSION  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402
from verify_skill_references import verify_repository_references  # noqa: E402


def _write_wav_16k(path: Path, samples: list) -> None:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        clamped = [max(-32000, min(32000, int(s))) for s in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *clamped))


class CineFlowV23TotalIntegrationTests(unittest.TestCase):
    """Verify v23.0.1 Zero-Loss repo integrity, all 8 bug fixes, and all 4 new visual/DSP/directing gap-closers."""

    def test_01_version_zero_loss_assets_skill_budget_and_all_61_mcp_tools_in_evals(self) -> None:
        self.assertEqual(STUDIO_VERSION, "23.0.1")
        skill_bytes = (ROOT_DIR / "SKILL.md").stat().st_size
        self.assertLessEqual(skill_bytes, 38_912, f"SKILL.md exceeded cap: {skill_bytes}")
        self.assertGreaterEqual(skill_bytes, 35_000, f"SKILL.md unexpectedly truncated: {skill_bytes}")

        tools = [t["name"] for t in mcp_srv.TOOL_DEFINITIONS]
        self.assertEqual(len(tools), 61)

        evals_doc = json.loads((ROOT_DIR / "resources" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_doc["version"], "23.0.1")
        self.assertGreaterEqual(len(evals_doc["cases"]), 50)
        evals_blob = json.dumps(evals_doc, ensure_ascii=False)
        for tname in tools:
            self.assertIn(tname, evals_blob, f"MCP tool {tname} missing from resources/evals.json coverage")

        # Anti-loss guard: >= 54 local .ttf fonts and all 17 visual showcase assets must stay intact (>10KB each)
        fonts = list((ROOT_DIR / "resources" / "arabic-studio").glob("*.ttf"))
        self.assertGreaterEqual(len(fonts), 54)
        showcase_assets = list((ROOT_DIR / "assets").glob("*.png")) + list((ROOT_DIR / "assets" / "previews").glob("*.webp"))
        self.assertGreaterEqual(len(showcase_assets), 17)
        for asset in showcase_assets:
            self.assertGreater(asset.stat().st_size, 10_000, f"Corrupted stub asset detected: {asset.name}")

    def test_02_pure_stdlib_ast_imports_in_v23_scripts(self) -> None:
        banned_top_imports = {"cv2", "numpy", "mediapipe", "google", "torch", "onnxruntime"}
        for rel in (
            "scripts/autopilot_pipeline.py",
            "scripts/smart_human_montage_and_live_nle.py",
            "scripts/feature_film_3d_compositor_and_blender_bridge.py",
            "scripts/comfyui_video_bridge.py",
            "scripts/router_cli.py",
        ):
            tree = ast.parse((ROOT_DIR / rel).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotIn(alias.name.split(".")[0], banned_top_imports, f"Non-stdlib import in {rel}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn(node.module.split(".")[0], banned_top_imports, f"Non-stdlib from-import in {rel}")

    def test_03_active_speaker_4tier_vision_and_true_gcc_phat_reverb_sync(self) -> None:
        w, h = 160, 90
        f0 = bytearray([30, 35, 42] * (w * h))
        f1 = bytearray([30, 35, 42] * (w * h))
        for yy in range(22, 58):
            for xx in range(24, 52):  # Left passive speaker
                idx = (yy * w + xx) * 3
                f0[idx : idx + 3] = bytes((210, 155, 125))
                f1[idx : idx + 3] = bytes((210, 155, 125))
            for xx in range(108, 136):  # Right active speaker
                idx = (yy * w + xx) * 3
                f0[idx : idx + 3] = bytes((210, 155, 125))
                f1[idx : idx + 3] = bytes((95, 55, 48)) if (42 <= yy <= 54) else bytes((210, 155, 125))

        _, luma0 = shm.detect_faces_modern_vision(bytes(f0), w, h, t_s=0.0, detector_preference="stdlib")
        det1, _ = shm.detect_faces_modern_vision(bytes(f1), w, h, prev_luma=luma0, t_s=0.2, detector_preference="stdlib")
        self.assertEqual(det1["detector_backend"], "stdlib_ycbcr_active_speaker")
        self.assertGreater(det1["x_norm"], 0.60)
        self.assertIn(det1["gaze_direction"], ("left", "center", "right"))

        # True GCC-PHAT test: 0.375s delay + multi-tap synthetic room reverb echoes (35ms & 72ms)
        sr = 16000
        dur_n = sr * 3
        rng_sig = [0.0] * dur_n
        for burst_s in (0.4, 1.1, 1.85, 2.3):
            b0 = int(burst_s * sr)
            for k in range(1400):
                if b0 + k < dur_n:
                    env = math.sin(math.pi * k / 1400.0)
                    # Broadband pseudo-speech chirp across 250..2400 Hz
                    rng_sig[b0 + k] += 18000.0 * env * (
                        0.5 * math.sin(2.0 * math.pi * (280.0 + 0.9 * k) * k / sr)
                        + 0.3 * math.sin(2.0 * math.pi * (790.0 + 0.5 * k) * k / sr)
                        + 0.2 * math.cos(2.0 * math.pi * (1620.0 + 0.2 * k) * k / sr)
                    )
        delay_samples = int(0.375 * sr)  # cand has 0.375s leading pre-roll before ref bursts => offset_to_master_s = -0.375s
        cand_sig = [0.0] * dur_n
        for i in range(delay_samples, dur_n):
            src_i = i - delay_samples
            val = rng_sig[src_i]
            if src_i >= 560:  # 35ms early reflection
                val += 0.38 * rng_sig[src_i - 560]
            if src_i >= 1152:  # 72ms room tail reflection
                val += 0.22 * rng_sig[src_i - 1152]
            cand_sig[i] = val

        with tempfile.TemporaryDirectory() as tmp:
            w_ref = Path(tmp) / "ref.wav"
            w_cam = Path(tmp) / "cam_b_reverb.wav"
            _write_wav_16k(w_ref, rng_sig)
            _write_wav_16k(w_cam, cand_sig)
            sync_res = shm.sync_multicam_audio_waveforms([w_ref, w_cam], sync_method="gcc_phat")
            self.assertTrue(sync_res["valid"], sync_res)
            cam_b = sync_res["cameras"][1]
            self.assertEqual(cam_b["sync_method_used"], "gcc_phat")
            self.assertAlmostEqual(cam_b["offset_to_master_s"], -0.375, delta=0.003)
            self.assertAlmostEqual(cam_b["source_in_trim_s"], 0.375, delta=0.003)

    def test_04_in_frame_lucas_kanade_corner_pin_executed_live_on_ffmpeg(self) -> None:
        ffmpeg_bin = resolve_ffmpeg_binary("ffmpeg") or shutil.which("ffmpeg")
        if not ffmpeg_bin:
            self.skipTest("FFmpeg not installed")

        with tempfile.TemporaryDirectory() as tmp:
            vid = Path(tmp) / "moving_screen.mp4"
            fc = (
                "[1:v]drawbox=x=20:y=20:w=60:h=40:color=0x1E3A5F@1:t=fill,"
                "drawbox=x=120:y=60:w=70:h=45:color=0xD97724@1:t=fill[card];"
                "[0:v][card]overlay=x='140+t*48':y='80+t*12':shortest=1,format=yuv420p[vout]"
            )
            subprocess.run(
                [
                    ffmpeg_bin, "-hide_banner", "-y",
                    "-f", "lavfi", "-i", "color=c=0x141820:s=640x360:d=1.2:r=24",
                    "-f", "lavfi", "-i", "color=c=0xE8EEF5:s=220x140:d=1.2:r=24",
                    "-filter_complex", fc, "-map", "[vout]", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(vid),
                ],
                check=True, capture_output=True, text=True,
            )
            init_corners = {
                "top_left": [140, 80], "top_right": [360, 80],
                "bottom_left": [140, 220], "bottom_right": [360, 220],
            }
            trk = ff3d.track_planar_quad_optical_flow(vid, init_corners, sample_fps=12.0)
            self.assertTrue(trk["valid"])
            self.assertGreaterEqual(trk["frames_tracked"], 10)
            kfs = trk["corner_keyframes"]
            self.assertGreater(kfs[-1]["top_left"][0] - kfs[0]["top_left"][0], 20.0)

            comp = ff3d.compile_planar_corner_pin_hud_filtergraph(
                init_corners,
                corner_keyframes=kfs,
                aspect_ratio="16:9",
                fps=24,
                hud_label_text="المسار A9 سرعة 180 km/h",
            )
            self.assertTrue(comp["valid"])
            self.assertEqual(comp["tracking_mode"], "per_frame_keyframed_homography")
            self.assertIn("eval=frame", comp["filter_complex"])
            self.assertIn("lt(in,", comp["filter_complex"])
            self.assertNotIn("lt(t,", comp["filter_complex"])
            self.assertIn(":flags=neighbor", comp["filter_complex"])
            self.assertIn('<bdi dir="ltr">', comp["bidi_safe_hud_html"])

            # Live FFmpeg execution proving zero `Undefined constant 't'` error!
            out_pinned = Path(tmp) / "pinned_live.mp4"
            p_run = subprocess.run(
                [
                    ffmpeg_bin, "-hide_banner", "-v", "error", "-y",
                    "-i", str(vid),
                    "-f", "lavfi", "-i", "color=c=0xEE4422:s=320x180:d=1.2:r=24",
                    "-filter_complex", comp["filter_complex"],
                    "-map", "[vout]", "-frames:v", "6", "-c:v", "libx264", "-preset", "ultrafast", str(out_pinned),
                ],
                capture_output=True, text=True, check=False, timeout=30,
            )
            self.assertEqual(p_run.returncode, 0, f"Live FFmpeg corner-pin failed: {p_run.stderr}")
            self.assertTrue(out_pinned.is_file() and out_pinned.stat().st_size > 0)

    def test_05_shot_color_continuity_matcher_and_eyeline_reciprocity_auditor(self) -> None:
        cm = ff3d.compute_shot_color_match_filter(
            {"r_mean": 82.0, "g_mean": 92.0, "b_mean": 118.0, "r_p05": 12.0, "g_p05": 14.0, "b_p05": 24.0},
            {"r_mean": 124.0, "g_mean": 114.0, "b_mean": 96.0, "r_p05": 18.0, "g_p05": 16.0, "b_p05": 14.0},
            aspect_ratio="2.39:1",
            strength=0.85,
        )
        self.assertTrue(cm["valid"])
        self.assertIn("format=gbrp,lutrgb=", cm["filter_complex"])
        self.assertGreater(cm["rgb_gains"]["r"], 1.0)
        self.assertLess(cm["rgb_gains"]["b"], 1.0)

        bad_eyelines = ff3d.audit_eyeline_and_action_match_continuity([
            {"shot_id": "SH01", "scene_id": "SC01", "speaker": "hero", "gaze_direction": "right", "motion_vector_x": 0.8},
            {"shot_id": "SH02", "scene_id": "SC01", "speaker": "rival", "gaze_direction": "right", "cut_type": "action_match_cut", "motion_vector_x": -0.7},
        ])
        self.assertFalse(bad_eyelines["passed"])
        codes = {v["code"] for v in bad_eyelines["violations"]}
        self.assertIn("EYELINE_RECIPROCITY_VIOLATION", codes)
        self.assertIn("ACTION_MATCH_VECTOR_REVERSAL", codes)

        good_eyelines = ff3d.audit_eyeline_and_action_match_continuity([
            {"shot_id": "SH01", "scene_id": "SC01", "speaker": "hero", "gaze_direction": "right", "motion_vector_x": 0.8},
            {"shot_id": "SH02", "scene_id": "SC01", "speaker": "rival", "gaze_direction": "left", "cut_type": "action_match_cut", "motion_vector_x": 0.75, "action_overlap_frames": 2},
        ])
        self.assertTrue(good_eyelines["passed"], good_eyelines)

    def test_06_verified_native_comfyui_depth_vram_matte_s2v_and_camctrl_workflows(self) -> None:
        wf_d12 = cwb.build_depth_anything_video_workflow("plate.mp4", vram_gb=12, fps=24)
        self.assertEqual(wf_d12["selected_model"], "video_depth_anything_vits_fp16.safetensors")
        self.assertEqual(wf_d12["api_prompt"]["3"]["class_type"], "VideoDepthAnythingPreprocessor")

        wf_d24 = cwb.build_depth_anything_video_workflow("plate.mp4", vram_gb=24, backend="depth_anything_v2")
        self.assertEqual(wf_d24["selected_model"], "video_depth_anything_vitl_fp16.safetensors")
        self.assertEqual(wf_d24["api_prompt"]["3"]["class_type"], "DepthAnything_V2")

        wf_m = cwb.build_birefnet_sam2_matte_workflow("speaker.mp4", engine="sam2_video", fps=30)
        self.assertEqual(wf_m["api_prompt"]["3"]["class_type"], "VITMatteDetailRefine")

        wf_l = cwb.build_latentsync_s2v_lipsync_workflow("hero.png", "arabic_vo_48k.wav", engine="wan22_s2v_14b_gguf")
        self.assertTrue(wf_l["tiled_vae_12gb_safe"])
        cls_types = {node["class_type"] for node in wf_l["api_prompt"].values()}
        self.assertIn("AudioEncoderLoader", cls_types)
        self.assertIn("AudioEncoderEncode", cls_types)
        self.assertIn("WanSoundImageToVideo", cls_types)
        self.assertIn("VAEDecodeTiled", cls_types)
        self.assertNotIn("WanSpeechToVideoSampler", cls_types)

        wf_cam = cwb.build_wan22_camera_control_workflow("s01.png", "Slow push forward", camera_pose="dolly_in")
        cam_types = {node["class_type"] for node in wf_cam["api_prompt"].values()}
        self.assertIn("WanCameraImageToVideo", cam_types)
        self.assertIn("WanCameraEmbedding", cam_types)

        mcp_np = mcp_srv.dispatch_tool_call(
            "cineflow_blender_25d_and_3d_studio",
            {"mode": "comfyui_neural_pass", "neural_pass_type": "camera_ctrl", "video_path": "s01.png", "camera_pose": "orbit_arc"},
        )
        self.assertEqual(mcp_np["workflow_type"], "comfyui_wan22_camera_control_i2v")

    def test_07_autopilot_stage3_gate_rule1_default_previz_isolation_and_real_gate_s1(self) -> None:
        fountain_text = "\n".join([
            "داخلي - مرصد فضائي مستقبلي - ليل",
            "القائد يراقب خريطة النجوم عبر النافذة البانورامية.",
            "خارجي - مدار الكوكب الأزرق - فجر",
            "المسبار يندفع نحو البوابة الضوئية بسرعة عالية.",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            # 1. Case B MUST pause at Stage 3 without writing anything into 06_Final_Masters/
            res_p = ap.run_showrunner_autopilot(
                fountain_text, tmp, project_id="scifi_fountain_v23", aspect_ratio="2.39:1", duration_s=9.0, use_gemini_forensic_api=False,
            )
            self.assertTrue(res_p["valid"], res_p)
            self.assertEqual(res_p["dialect"], "CLASSICAL_FUSHA")
            self.assertEqual(res_p["status"], "PAUSED_AWAITING_STAGE3_APPROVAL")
            self.assertTrue(res_p["stage3_approval_required"])
            self.assertEqual(len(res_p["completed_stages"]), 3)
            self.assertEqual(list((Path(res_p["workspace"]) / "06_Final_Masters").glob("*.mp4")), [])

            # 2. Resume after Stage-3 approval with opt-in pre-viz animatic isolated inside 05_Proxies_and_Timelines/
            res_done = ap.run_showrunner_autopilot(
                fountain_text, tmp, project_id="scifi_fountain_v23", aspect_ratio="2.39:1", duration_s=9.0,
                stage3_approved=True, render_previz_animatic=True, use_gemini_forensic_api=False,
            )
            self.assertEqual(res_done["status"], "COMPLETED_ALL_5_STAGES")
            self.assertEqual(len(res_done["completed_stages"]), 5)
            self.assertEqual(list((Path(res_done["workspace"]) / "06_Final_Masters").glob("*.mp4")), [])
            self.assertTrue(Path(res_done["nle_exports"]["otio_6track"]).is_file())
            self.assertTrue(Path(res_done["nle_exports"]["davinci_fcp7_xml"]).is_file())

            ffmpeg_bin = resolve_ffmpeg_binary("ffmpeg") or shutil.which("ffmpeg")
            if ffmpeg_bin:
                previz_p = Path(res_done["previz_render"]["previz_mp4"])
                self.assertTrue(previz_p.is_file())
                fv = mcp_srv.dispatch_tool_call(
                    "cineflow_forensic_verdict",
                    {"media_path": str(previz_p), "use_gemini_api": False},
                )
                self.assertTrue(fv["valid"])
                self.assertTrue(Path(fv["inspection_bundle"]["fullres_hero_frames"]["50pct"]).is_file())
                self.assertTrue(Path(fv["inspection_bundle"]["slow_065x_audio_wav"]).is_file())
                self.assertEqual(fv["telemetry"]["clipped_pcm_samples"], 0)
                # Ensure Gate S1 ran cleanly without TypeError!
                self.assertNotIn("min_motion_score", json.dumps(fv["telemetry"]["gate_s1_optical_flow"]))

    def test_08_bundle_integrity_and_zero_privacy_leaks(self) -> None:
        repo_errs = verify_repository_references(ROOT_DIR)
        self.assertEqual(repo_errs, [], f"Full repo reference errors: {repo_errs}")

        for scan_rel in (
            "SKILL.md",
            "scripts/autopilot_pipeline.py",
            "mcp/server.py",
            "references/49-v23-multimodal-forensic-vision-cornerpin-and-autopilot.md",
        ):
            leak = scan_privacy_leaks(ROOT_DIR / scan_rel)
            self.assertTrue(leak["passed"], f"Privacy leak in {scan_rel}: {leak['findings']}")

        with tempfile.TemporaryDirectory() as tmp:
            b_dir = Path(tmp) / "cineflow_v23_bundle"
            rep = bundler.compile_skill_bundle(ROOT_DIR, b_dir)
            self.assertTrue(rep["valid"], rep)
            self.assertLess(rep["total_files"], 90)
            b_errs = verify_repository_references(b_dir)
            self.assertEqual(b_errs, [], f"Compiled bundle reference errors: {b_errs}")

    def test_09_v23_0_1_wan22_quarantine_cli_and_anti_mediocrity_gate(self) -> None:
        """Verify v23.0.1 programmatic Wan 2.2 quarantine (--unlock-reason) & 4Q Anti-Mediocrity Gate."""
        # 1. Missing or invalid unlock_reason MUST raise PermissionError
        for bad_reason in (None, "", "lazy_photo_wiggle", "default_fallback"):
            with self.assertRaises(PermissionError):
                cwb.validate_wan22_unlock_reason(bad_reason)

        # 2. All 3 audited emergency unlock reasons pass
        self.assertEqual(len(cwb.ALLOWED_WAN22_UNLOCK_REASONS), 3)
        for ok_reason in cwb.ALLOWED_WAN22_UNLOCK_REASONS:
            self.assertEqual(cwb.validate_wan22_unlock_reason(ok_reason), ok_reason)

        # 3. CLI `generate` parser MUST fail without --unlock-reason and succeed with a valid one
        parser = cwb.build_cli_parser()
        with self.assertRaises(SystemExit):
            parser.parse_args([
                "generate",
                "--start-image", "kf.png",
                "--prompt", "Cinematic scene",
                "--project-dir", "out",
                "--shot-id", "sh_01",
            ])
        parsed = parser.parse_args([
            "generate",
            "--start-image", "kf.png",
            "--prompt", "Cinematic stunt sword parry",
            "--project-dir", "out",
            "--shot-id", "sh_01",
            "--unlock-reason", "flow_policy_blocked_after_3_retries",
        ])
        self.assertEqual(parsed.unlock_reason, "flow_policy_blocked_after_3_retries")

        # 4. Anti-Mediocrity 4-Question Disqualification Gate triggers AUTOMATIC_FAIL on any defect
        clean_res = c12.audit_anti_mediocrity_disqualification_gate(audio_lra_lu=7.8)
        self.assertTrue(clean_res["passed"])
        self.assertEqual(clean_res["verdict"], "PASS_STUDIO_GRADE")

        for kw in (
            {"frozen_humans_in_static_plate": True},
            {"flat_2d_sticker_or_numpy_spill": True},
            {"unjustified_fallback_tool_used": True},
            {"recycled_mismatched_music": True},
            {"audio_lra_lu": 3.6},
        ):
            bad_res = c12.audit_anti_mediocrity_disqualification_gate(**kw)
            self.assertFalse(bad_res["passed"], f"Expected disqualification for {kw}")
            self.assertEqual(bad_res["verdict"], "AUTOMATIC_FAIL_DISQUALIFIED")
            self.assertLessEqual(bad_res["max_allowed_score"], 4.0)


if __name__ == "__main__":
    unittest.main()
