#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression suite for CineFlow AI Studio v23.0.1 & v23.0.1:
- Strict Mode Separation (Cinema_Action_Mode vs Explainer_Motion_Mode + 18-App ArtCraft Scoping + VFX without CG)
- Best-Tool-First Law & 3-Retry PG-13 Combat Stunt Choreography Prompt Variants + ComfyUI Wan 2.2 A14B Fallback #1
- F2L Single-Camera Spatial-Continuity Guard (rejects cross-scene/cross-angle morphs, recommends I2V + NLE Hard Cuts)
- Hard Ban on CPU FFmpeg minterpolate (mci) ghosting in Cinema_Action_Mode (native 24fps / neural RIFE)
- Gate M Character Speech, Anti-Phantom-Talking & Multi-Character Lip-Sync Correlation Lock
- Visual-Impact-Synced 48kHz Combat Foley + Stale Previous-Version Audio Mix Ban
- Two-Stage Gate S: Stage S1 Pre-VFX Optical-Flow + 4-DOF RANSAC + Mid-Clip Black-Corner Tear Detector + Stage S2
- ComfyUI Wan 2.2 Workstation Probe & 6-Station Guided Setup Wizard Integration (61 frozen MCP tools).
"""

from __future__ import annotations

import contextlib
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, List
from unittest import mock

try:
    import cv2  # type: ignore
    import numpy as np  # type: ignore

    HAS_CV2 = True
except ImportError:
    cv2 = None  # type: ignore
    np = None  # type: ignore
    HAS_CV2 = False

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "mcp"))

import acoustic_worldizing_foley_engine as awf  # noqa: E402
import autonomous_art_director_and_dialect_lock as aad  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as cqa  # noqa: E402
import comfyui_video_bridge as cvb  # noqa: E402
import craft_stdio_server  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import studio_config  # noqa: E402


def _make_textured_base(h: int = 180, w: int = 320, seed: int = 42) -> Any:
    """Create a rich, high-texture synthetic grayscale cinema plate for deterministic optical flow."""
    rng = np.random.default_rng(seed)
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    base = (
        128.0
        + 45.0 * np.sin(xx * 0.14) * np.cos(yy * 0.11)
        + 35.0 * np.sin((xx + yy) * 0.08)
        + rng.normal(0.0, 18.0, size=(h, w))
    )
    img = np.clip(base, 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(img, (3, 3), 0.7)


def _make_synthetic_face_frames(mouth_luma_seq: List[float], h: int = 24, w: int = 24) -> List[List[List[float]]]:
    """Pure-stdlib synthetic grayscale frames with controlled luminance inside mouth ROI (38%..62% x, 42%..68% y)."""
    frames: List[List[List[float]]] = []
    for ml in mouth_luma_seq:
        grid = [[110.0 for _ in range(w)] for _ in range(h)]
        for r in range(10, 17):
            for c in range(9, 15):
                grid[r][c] = float(ml)
        frames.append(grid)
    return frames


class TestV206AndV207CinemaModeGates(unittest.TestCase):
    """Verify v23.0.1 & v23.0.1 Cinema Mode, Gate S1/S2, Gate M, F2L Guard, Anti-minterpolate & Impact Foley."""

    def test_version_size_budget_and_frozen_61_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "23.0.1")
        self.assertEqual(aad.ENGINE_VERSION, "23.0.1")
        self.assertEqual(cqa.ENGINE_VERSION, "23.0.1")
        self.assertEqual(cvb.ENGINE_VERSION, "23.0.1")
        self.assertEqual(awf.ENGINE_VERSION, "23.0.1")
        self.assertLessEqual((ROOT / "SKILL.md").stat().st_size, 38912)
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)

    def test_mode_separation_cinema_vs_explainer_and_vfx_without_cg(self) -> None:
        cin = aad.route_production_mode_and_best_tool("فلم سينمائي قصير قتال بالسيوف وخيال علمي مثل الأوديسة")
        self.assertEqual(cin["production_mode"], "cinema_action")
        self.assertTrue(cin["best_tool_first_law"])
        self.assertEqual(cin["recommended_cinema_fps"], 24)
        self.assertIn("deckcraft", cin["banned_artcraft_apps"])
        self.assertIn("figcraft", cin["banned_artcraft_apps"])
        self.assertIn("designcraft", cin["banned_artcraft_apps"])
        self.assertIn("effectcraft", cin["allowed_artcraft_apps"])
        self.assertIn("lightcraft", cin["allowed_artcraft_apps"])
        self.assertIn("filmcraft", cin["allowed_artcraft_apps"])
        self.assertIn("ffmpeg_cpu_minterpolate_mci_on_combat", cin["banned_motion_shortcuts"])
        self.assertIn("cross_scene_f2l_keyframe_morph", cin["banned_motion_shortcuts"])
        self.assertIn("unsynced_phantom_character_talking_under_vo", cin["banned_motion_shortcuts"])
        self.assertTrue(cin["character_speech_contract"]["gate_m_anti_phantom_talking"])
        self.assertFalse(cin["subtitle_policy"]["burn_karaoke_during_action"])
        self.assertEqual(cin["gate_s_contract"]["vo_production_speed"], 1.0)
        self.assertEqual(
            cin["gate_s_contract"]["stage_s1_timing"],
            "PRE_VFX_RAW_CLIPS_BEFORE_RAIN_SPARKS_OR_GRAIN",
        )
        self.assertIsNotNone(cin["vfx_without_cg_spec"])

        exp = aad.route_production_mode_and_best_tool("SaaS UI demo explainer tutorial slides")
        self.assertEqual(exp["production_mode"], "explainer_motion")
        self.assertIn("deckcraft", exp["allowed_artcraft_apps"])
        self.assertIn("figcraft", exp["allowed_artcraft_apps"])

    def test_v207_anti_cpu_minterpolate_guard_in_cinema_mode(self) -> None:
        bad_fg = "scale=1920:1080,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc,setsar=1,setparams=colorspace=bt709"
        res_cin_bad = aad.prove_filtergraph_dry_run(bad_fg, production_mode="cinema_action")
        self.assertFalse(res_cin_bad["passed"])
        self.assertFalse(res_cin_bad["verified_invariants"]["zero_cpu_minterpolate_in_cinema"])
        self.assertTrue(any("FORBIDDEN_CPU_MINTERPOLATE_GHOSTING_IN_CINEMA" in e for e in res_cin_bad["errors"]))

        good_fg = "scale=1920:1080:flags=lanczos,fps=24,setsar=1,setparams=colorspace=bt709"
        res_cin_ok = aad.prove_filtergraph_dry_run(good_fg, production_mode="cinema_action")
        self.assertTrue(res_cin_ok["passed"])
        self.assertTrue(res_cin_ok["verified_invariants"]["zero_cpu_minterpolate_in_cinema"])

        # Explainer mode preserves backward compatibility when minterpolate is used for non-combat repair
        res_exp = aad.prove_filtergraph_dry_run(bad_fg, production_mode="explainer_motion")
        self.assertTrue(res_exp["passed"])

    def test_v207_f2l_single_camera_spatial_continuity_guard(self) -> None:
        # 1. Matching single-camera gradient (dark storm sky top, bright deck bottom) with small shift -> PASS
        start_grid = [[(30.0 + r * 10.0, 35.0 + r * 9.0, 50.0 + c * 4.0) for c in range(16)] for r in range(16)]
        end_grid = [[(34.0 + r * 10.0, 38.0 + r * 9.0, 54.0 + c * 4.0) for c in range(16)] for r in range(16)]
        res_ok = cvb.audit_f2l_keyframe_spatial_continuity(start_grid, end_grid)
        self.assertTrue(res_ok["passed"], f"Same-camera pair must PASS F2L continuity guard: {res_ok}")
        self.assertEqual(res_ok["recommended_action"], "PROCEED_F2L_SINGLE_CAMERA")

        # 2. Cross-scene jump (dark night storm -> bright golden dawn sky inverted) -> REJECT
        dawn_grid = [[(245.0 - r * 8.0, 210.0 - r * 6.0, 140.0) for _ in range(16)] for r in range(16)]
        res_bad = cvb.audit_f2l_keyframe_spatial_continuity(start_grid, dawn_grid)
        self.assertFalse(res_bad["passed"], f"Cross-scene jump must FAIL F2L continuity guard: {res_bad}")
        self.assertEqual(res_bad["verdict"], "CROSS_SCENE_F2L_MORPH_RISK_DETECTED")
        self.assertEqual(res_bad["recommended_action"], "USE_I2V_PER_CAMERA_ANGLE_WITH_CLEAN_NLE_CUT")

    def test_v207_gate_m_character_speech_and_lipsync_lock(self) -> None:
        # 1. Prompt guard auto-injects closed-mouth guard under offscreen_narrator & mos_silent_action
        g_off = cvb.apply_speech_mode_prompt_guard("Warrior raises bronze sword", speech_mode="offscreen_narrator")
        self.assertTrue(g_off["silent_mouth_guard_injected"])
        self.assertFalse(g_off["requires_audio_driven_lipsync"])
        self.assertIn("closed mouth", g_off["prompt"].lower())
        self.assertIn("unsynced lip movement", g_off["negative_prompt"].lower())

        g_dlg = cvb.apply_speech_mode_prompt_guard("Hero delivers battle oath", speech_mode="onscreen_character_dialogue")
        self.assertFalse(g_dlg["silent_mouth_guard_injected"])
        self.assertTrue(g_dlg["requires_audio_driven_lipsync"])

        # 2. Dialogue router covers offscreen anti-phantom and multi-character lip-sync
        plan_off = aad.route_character_dialogue_and_lipsync_plan("offscreen_narrator")
        self.assertEqual(plan_off["gate_m_mode"], "anti_phantom_talking")
        self.assertFalse(plan_off["lip_sync_required"])

        plan_dlg = aad.route_character_dialogue_and_lipsync_plan(
            "onscreen_character_dialogue",
            speakers=[
                {"speaker_id": "captain", "voice_profile": "deep_baritone", "dialect": "CLASSICAL_FUSHA"},
                {"speaker_id": "challenger", "voice_profile": "raspy_tenor", "dialect": "CLASSICAL_FUSHA"},
            ],
        )
        self.assertEqual(plan_dlg["gate_m_mode"], "audio_locked_lipsync_correlation")
        self.assertTrue(plan_dlg["lip_sync_required"])
        self.assertEqual(plan_dlg["speaker_count"], 2)
        self.assertTrue(all(sp["requires_065x_phoneme_microscope"] for sp in plan_dlg["speakers"]))

        # 3. Gate M mouth detector catches oscillatory phantom talking under offscreen_narrator
        flapping_frames = _make_synthetic_face_frames([110, 60, 120, 55, 118, 58, 115])
        m_phantom = cqa.audit_character_mouth_speech_lock(
            flapping_frames,
            speech_mode="offscreen_narrator",
            clip_id="shot_04_phantom_talk.mp4",
        )
        self.assertFalse(m_phantom["passed"])
        self.assertEqual(m_phantom["verdict"], "PHANTOM_UNSYNCED_CHARACTER_TALKING_DETECTED")

        # 4. Stoic clenched-jaw silent frames PASS under offscreen_narrator
        stoic_frames = _make_synthetic_face_frames([110, 111, 110, 109, 110, 111, 110])
        m_stoic = cqa.audit_character_mouth_speech_lock(
            stoic_frames,
            speech_mode="offscreen_narrator",
            clip_id="shot_04_stoic.mp4",
        )
        self.assertTrue(m_stoic["passed"], f"Stoic closed mouth must PASS Gate M: {m_stoic}")

        # 5. On-screen dialogue passes when mouth motion correlates with audio_rms_envelope, fails if frozen
        synced_frames = _make_synthetic_face_frames([110, 110, 60, 125, 55, 120, 110, 110])
        rms_env = [0.01, 0.78, 0.85, 0.82, 0.79, 0.02, 0.01]
        m_sync_ok = cqa.audit_character_mouth_speech_lock(
            synced_frames,
            speech_mode="onscreen_character_dialogue",
            audio_rms_envelope=rms_env,
            clip_id="dialogue_synced.mp4",
        )
        self.assertTrue(m_sync_ok["passed"], f"Synced dialogue clip must PASS Gate M: {m_sync_ok}")

        m_frozen_dlg = cqa.audit_character_mouth_speech_lock(
            stoic_frames,
            speech_mode="onscreen_character_dialogue",
            audio_rms_envelope=[0.8, 0.85, 0.9, 0.8, 0.75, 0.8],
            clip_id="dialogue_frozen.mp4",
        )
        self.assertFalse(m_frozen_dlg["passed"])
        self.assertEqual(m_frozen_dlg["verdict"], "CHARACTER_LIPSYNC_FROZEN_DURING_SPEECH")

    def test_v207_visual_impact_synced_combat_foley_and_stale_mix_ban(self) -> None:
        # Per-frame synthetic energy scores with 3 clear sword-clash / shockwave spikes at frames 12, 36, 60
        scores = [1.0] * 72
        scores[12] = 14.5
        scores[36] = 18.0
        scores[60] = 24.0
        peaks = awf.detect_visual_combat_impact_peaks(scores, fps=24.0, min_cooldown_s=0.45)
        self.assertTrue(peaks["valid"])
        self.assertEqual(peaks["impact_count"], 3)
        self.assertEqual([ev["frame_idx"] for ev in peaks["impact_events"]], [12, 36, 60])

        # Fresh EDL fingerprint matches -> PASS with t_impact + 1f - peak_ms math
        foley_ok = awf.plan_visual_impact_synced_combat_foley(
            peaks["impact_events"],
            edl_fingerprint="edl_v3_sha256",
            previous_audio_edl_fingerprint="edl_v3_sha256",
            fps=24,
        )
        self.assertTrue(foley_ok["passed"])
        self.assertEqual(foley_ok["cue_count"], 3)
        self.assertEqual(foley_ok["sample_rate_hz"], 48000)

        # Reusing v1 mix on a changed v2/v3 EDL -> MUST FAIL with STALE_PREVIOUS_VERSION_FOLEY_MIX_BANNED
        foley_stale = awf.plan_visual_impact_synced_combat_foley(
            peaks["impact_events"],
            edl_fingerprint="edl_v2_new",
            previous_audio_edl_fingerprint="edl_v1_stale",
            fps=24,
        )
        self.assertFalse(foley_stale["passed"])
        self.assertEqual(foley_stale["violations"][0]["code"], "STALE_PREVIOUS_VERSION_FOLEY_MIX_BANNED")

    def test_v207_workstation_probe_and_6station_wizard_include_comfyui_wan22(self) -> None:
        hpr = ppe.probe_high_performance_workstation()
        self.assertIn("comfyui_wan22_local_cinema", hpr)
        cinfo = hpr["comfyui_wan22_local_cinema"]
        self.assertTrue(cinfo["bridge_script_present"])
        self.assertTrue(cinfo["workflow_template_present"])
        self.assertTrue(cinfo["zero_extra_mcp_tools"])

        wiz = ppe.build_guided_setup_wizard(verify_mcp_live=False, probe_gpu_live=False)
        self.assertEqual(wiz["total_stations"], 6)
        self.assertEqual(len(wiz["stations"]), 6)
        self.assertIn("comfyui_wan22_local_cinema", wiz)
        self.assertIn("comfyui_wan22_local_cinema", wiz["stations"][3]["details"])

        drift = ppe.audit_upstream_tool_drift(check_pypi_live=False)
        self.assertIn("comfyui_wan22_local_cinema", drift)

    @unittest.skipUnless(HAS_CV2, "OpenCV + NumPy required for Stage S1 optical-flow array tests")
    def test_stage_s1_rejects_ken_burns_frozen_and_mid_clip_black_corner_tear(self) -> None:
        base = _make_textured_base(180, 320, seed=101)
        h, w = base.shape
        # 1. Pure Ken-Burns zoom-in (uniform 2D affine scale 1.00 -> 1.12 across 6 frames)
        kb_frames = []
        for i in range(6):
            s = 1.0 + 0.022 * i
            mat = cv2.getRotationMatrix2D((w * 0.5, h * 0.5), 0.0, s)
            kb_frames.append(cv2.warpAffine(base, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
        kb_res = cqa.audit_raw_clip_pre_vfx_optical_flow(kb_frames, clip_id="synthetic_ken_burns")
        self.assertFalse(kb_res["passed"], f"Ken Burns zoom must FAIL Stage S1: {kb_res}")
        self.assertEqual(kb_res["verdict"], "KEN_BURNS_AFFINE_SLIDESHOW_DETECTED")

        # 2. Dead frozen static sequence
        frozen_res = cqa.audit_raw_clip_pre_vfx_optical_flow([base.copy() for _ in range(5)], clip_id="synthetic_frozen")
        self.assertFalse(frozen_res["passed"])
        self.assertEqual(frozen_res["verdict"], "FROZEN_STATIC_IMAGE_DETECTED")

        # 3. Static image file extension immediately rejected
        img_res = cqa.audit_raw_clip_pre_vfx_optical_flow("plate_02_sword_duel.jpg")
        self.assertFalse(img_res["passed"])
        self.assertEqual(img_res["verdict"], "STATIC_IMAGE_FILE_REJECTED")

        # 4. Mid-clip black corner polygon tear on an otherwise moving live-action sequence -> FAIL S1
        xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        tear_frames = []
        for i in range(6):
            dx = 4.5 * np.sin(yy * 0.08 + i * 0.6) * (xx > 70).astype(np.float32)
            dy = 2.5 * np.cos(xx * 0.07 + i * 0.5) * (yy > 30).astype(np.float32)
            warped = cv2.remap(
                base,
                np.clip(xx - dx, 0, w - 1),
                np.clip(yy - dy, 0, h - 1),
                interpolation=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REFLECT,
            )
            if i == 3:
                # Simulate mid-clip dark corner tear artifact (top-right 22%x22% collapses to pure black)
                warped[0 : int(h * 0.22), int(w * 0.78) : w] = 0
            tear_frames.append(warped)
        tear_res = cqa.audit_raw_clip_pre_vfx_optical_flow(tear_frames, clip_id="shot_05_corner_tear")
        self.assertFalse(tear_res["passed"], f"Mid-clip black corner tear must FAIL S1: {tear_res}")
        self.assertEqual(tear_res["verdict"], "MID_CLIP_BLACK_CORNER_TEAR_DETECTED")

    @unittest.skipUnless(HAS_CV2, "OpenCV + NumPy required for Stage S1 calm live-action test")
    def test_stage_s1_passes_calm_live_action_localized_motion_zero_false_positive(self) -> None:
        """Shot 6 protection: calm live-action sea ripples + gentle cloak flutter must PASS Stage S1."""
        base = _make_textured_base(180, 320, seed=202)
        h, w = base.shape
        xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        calm_frames = []
        for i in range(6):
            mask = ((yy > 110) | (xx < 90)).astype(np.float32)
            dx = mask * (2.4 * np.sin(yy * 0.12 + i * 0.9))
            dy = mask * (1.2 * np.cos(xx * 0.10 + i * 0.8))
            map_x = np.clip(xx - dx, 0, w - 1)
            map_y = np.clip(yy - dy, 0, h - 1)
            warped = cv2.remap(base, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            calm_frames.append(warped)
        calm_res = cqa.audit_raw_clip_pre_vfx_optical_flow(calm_frames, clip_id="shot_06_dawn_calm")
        self.assertTrue(calm_res["passed"], f"Calm live-action shot must PASS without False Positive: {calm_res}")
        self.assertEqual(calm_res["verdict"], "GENUINE_LIVE_ACTION_MOTION")

    def test_stage_s2_clean_frame_minterpolate_foley_and_gate_m_integration(self) -> None:
        # Missing Pre-VFX S1 audits + IDENTITY LOCK + Exploded Stack + minterpolate + stale foley + Gate M fail -> FAIL!
        dirty_edl = [
            {"id": "S01_Storm", "file": "flow_clip_01.mp4", "start_frame": 0, "end_frame": 90},
            {"id": "S02_Stack", "file": "blender_exploded_3d_stack.mp4", "start_frame": 90, "end_frame": 180},
        ]
        dirty_ov = "ctx.fillText('IDENTITY LOCK', 100, 100); ctx.fillText('تفكيك الانقلاب', 200, 200);"
        s2_bad = cqa.audit_post_master_cinema_clean_frame(
            dirty_edl,
            overlay_source=dirty_ov,
            mode="cinema_action",
            pre_vfx_audits=None,
            filtergraph_source="minterpolate=fps=24:mi_mode=mci",
            foley_sync_audit={"passed": False},
            mouth_speech_audits=[{"clip_id": "S01_Storm", "passed": False}],
        )
        self.assertFalse(s2_bad["passed"])
        codes = {v["code"] for v in s2_bad["violations"]}
        self.assertIn("MISSING_PRE_VFX_GATE_S1_AUDITS", codes)
        self.assertIn("FORBIDDEN_DEBUG_BADGE_IDENTITY_LOCK", codes)
        self.assertIn("FORBIDDEN_EXPLAINER_SLIDE_HEADER_AR", codes)
        self.assertIn("EXPLODED_3D_EXPLAINER_SLIDE_BANNED_IN_CINEMA", codes)
        self.assertIn("FORBIDDEN_CPU_MINTERPOLATE_GHOSTING_IN_CINEMA", codes)
        self.assertIn("COMBAT_FOLEY_SYNC_OR_STALE_MIX_FAILED", codes)
        self.assertIn("GATE_M_CHARACTER_MOUTH_SPEECH_LOCK_FAILED", codes)

        # Clean Cinema EDL + Passed S1 + Clean Filtergraph + Synced Foley + Passed Gate M -> PASS!
        clean_edl = [
            {"id": "shot_01", "file": "raw_shot_01.mp4", "start_frame": 0, "end_frame": 120},
            {"id": "shot_02", "file": "raw_shot_02.mp4", "start_frame": 120, "end_frame": 240},
        ]
        s1_certs = [
            {"stage": "S1_PRE_VFX_RAW_CLIP", "clip_id": "raw_shot_01.mp4", "passed": True},
            {"stage": "S1_PRE_VFX_RAW_CLIP", "clip_id": "raw_shot_02.mp4", "passed": True},
        ]
        s2_ok = cqa.audit_post_master_cinema_clean_frame(
            clean_edl,
            overlay_source="ctx.fillText('أُودِيسَةُ نَصْلِ الأُفُق', 960, 540);",
            mode="cinema_action",
            pre_vfx_audits=s1_certs,
            filtergraph_source="scale=1920:1080,fps=24,setsar=1,setparams=colorspace=bt709",
            foley_sync_audit={"passed": True},
            mouth_speech_audits=[{"clip_id": "raw_shot_01.mp4", "passed": True}],
        )
        self.assertTrue(s2_ok["passed"], f"Clean Cinema EDL with passed S1/M/Foley must PASS: {s2_ok}")

        # Verify 12/12 Forensic Montage QA rejects Cinema_Action_Mode without S1 certs!
        spec = cqa.compile_and_validate_ai_montage_spec(
            title="Test Cinema", aspect_ratio="16:9", fps=30, duration_sec=8.0, bpm=108.0, scenes=clean_edl,
        )["spec"]
        spec["production_mode"] = "cinema_action"
        spec["overlay_source_code"] = "IDENTITY LOCK"
        qa_fail = cqa.audit_12point_forensic_montage_qa(spec, measured_lufs=-14.0, measured_dbtp=-1.5)
        self.assertFalse(qa_fail["passed"])

    def test_combat_stunt_prompt_variants_3_retries_and_no_static_fallback(self) -> None:
        res = aad.build_combat_stunt_prompt_variants("Violent deadly sword fight slashing blood on deck")
        self.assertEqual(res["max_flow_stunt_retries"], 3)
        self.assertEqual(len(res["variants"]), 3)
        self.assertTrue(res["static_photo_fallback_banned"])
        self.assertEqual(res["fallback_engine"], "comfyui_local_wan2_2_a14b_i2v_f2l")
        self.assertEqual(res["fallback_1_engine"], "comfyui_local_wan2_2_a14b_i2v_f2l")
        self.assertEqual(res["fallback_2_engine"], "blender_5_3_rigged_3d_physics_never_static_image")
        for v in res["variants"]:
            low = v["prompt"].lower()
            self.assertNotIn("bloody", low)
            self.assertTrue("no blood" in low or "zero blood" in low)

        cin = aad.route_production_mode_and_best_tool("فلم قتال سيوف وخيال علمي")
        self.assertEqual(cin["fallback_chain"]["fallback_1_auto"], "comfyui_local_wan2_2_a14b_i2v_f2l")
        self.assertEqual(cin["fallback_chain"]["fallback_1_bridge_script"], "scripts/comfyui_video_bridge.py")
        self.assertIn("comfyui_local_wan2_2_a14b_i2v_f2l", cin["mandatory_motion_engines"])

    def test_comfyui_wan22_workflow_compilation_pure_stdlib(self) -> None:
        # 1. Dimension snapping (multiple of 16) and Wan frame count snapping (4n + 1)
        self.assertEqual(cvb.normalize_wan22_dimensions(830, 478, 80), (832, 480, 81))
        self.assertEqual(cvb.normalize_wan22_dimensions(1280, 720, 97), (1280, 720, 97))

        # 2. I2V workflow compilation (4-step Lightning Dual-Expert MoE + 24fps VHS MP4 + Gate M prompt guard)
        wf_i2v = cvb.build_wan22_api_workflow(
            prompt="Dynamic storm duel on wooden deck",
            start_image_name="plate_02.jpg",
            speech_mode="offscreen_narrator",
            width=832,
            height=480,
            frames=81,
            fps=24,
            seed=777,
        )
        self.assertEqual(wf_i2v["12"]["class_type"], "WanImageToVideo")
        self.assertEqual(wf_i2v["6"]["class_type"], "UnetLoaderGGUF")
        self.assertEqual(wf_i2v["9"]["class_type"], "UnetLoaderGGUF")
        self.assertIn("closed mouth", wf_i2v["2"]["inputs"]["text"].lower())
        self.assertIn("unsynced lip movement", wf_i2v["3"]["inputs"]["text"].lower())
        self.assertEqual(wf_i2v["13"]["inputs"]["steps"], 4)
        self.assertEqual(wf_i2v["13"]["inputs"]["end_at_step"], 2)
        self.assertEqual(wf_i2v["14"]["inputs"]["start_at_step"], 2)
        self.assertEqual(wf_i2v["16"]["class_type"], "VHS_VideoCombine")
        self.assertEqual(wf_i2v["16"]["inputs"]["frame_rate"], 24)
        self.assertEqual(wf_i2v["16"]["inputs"]["format"], "video/h264-mp4")

        # 3. F2L workflow compilation upgrades node 12 to WanFirstLastFrameToVideo + node 17 LoadImage
        wf_f2l = cvb.build_wan22_api_workflow(
            prompt="Continuous single-camera sword lock push-in",
            start_image_name="plate_02.jpg",
            end_image_name="plate_03.jpg",
            mode="auto",
        )
        self.assertEqual(wf_f2l["12"]["class_type"], "WanFirstLastFrameToVideo")
        self.assertEqual(wf_f2l["12"]["inputs"]["end_image"], ["17", 0])
        self.assertEqual(wf_f2l["17"]["class_type"], "LoadImage")
        self.assertEqual(wf_f2l["17"]["inputs"]["image"], "plate_03.jpg")

        # 4. High-motion 3-stage sampler chain (un-damped Base 0->1 -> High-LoRA 1->3 -> Low-LoRA 3->6, shift=8.0)
        wf_hm = cvb.build_wan22_api_workflow(
            prompt="Explosive sword charge into clash",
            start_image_name="kf_02a.jpg",
            end_image_name="plate_02.jpg",
            fps=24,
            high_motion_3stage=True,
        )
        self.assertEqual(wf_hm["8b"]["class_type"], "ModelSamplingSD3")
        self.assertEqual(wf_hm["8b"]["inputs"]["model"], ["6", 0])
        self.assertEqual(wf_hm["8b"]["inputs"]["shift"], 8.0)
        self.assertEqual(wf_hm["7"]["inputs"]["strength_model"], 0.75)
        self.assertEqual(wf_hm["13a"]["inputs"]["cfg"], 3.5)
        self.assertEqual(wf_hm["13a"]["inputs"]["start_at_step"], 0)
        self.assertEqual(wf_hm["13a"]["inputs"]["end_at_step"], 1)
        self.assertEqual(wf_hm["13"]["inputs"]["latent_image"], ["13a", 0])
        self.assertEqual(wf_hm["13"]["inputs"]["start_at_step"], 1)
        self.assertEqual(wf_hm["13"]["inputs"]["end_at_step"], 3)
        self.assertEqual(wf_hm["14"]["inputs"]["start_at_step"], 3)
        self.assertEqual(wf_hm["14"]["inputs"]["end_at_step"], 6)
        self.assertEqual(wf_hm["16"]["inputs"]["frame_rate"], 24)

    @unittest.skipUnless(HAS_CV2, "OpenCV + NumPy required for mocked end-to-end Gate S1 MP4 bridge test")
    def test_comfyui_wan22_end_to_end_gate_s1_and_f2l_downgrade_bridge(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            start_img = td_path / "start.png"
            jump_img = td_path / "jump_dawn.png"
            base = _make_textured_base(180, 320, seed=303)
            cv2.imwrite(str(start_img), base)
            # High-contrast different scene (bright golden uniform sky) to trigger F2L continuity guard
            cv2.imwrite(str(jump_img), np.full((180, 320, 3), (120, 220, 250), dtype=np.uint8))

            good_mp4 = td_path / "server_good.mp4"
            bad_mp4 = td_path / "server_frozen.mp4"
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            w_good = cv2.VideoWriter(str(good_mp4), fourcc, 24.0, (320, 180))
            w_bad = cv2.VideoWriter(str(bad_mp4), fourcc, 24.0, (320, 180))
            xx, yy = np.meshgrid(np.arange(320, dtype=np.float32), np.arange(180, dtype=np.float32))
            for idx in range(36):
                dx = 5.0 * np.sin(yy * 0.08 + idx * 0.45) * (xx > 80).astype(np.float32)
                dy = 3.0 * np.cos(xx * 0.07 + idx * 0.35) * (yy > 40).astype(np.float32)
                warped = cv2.remap(
                    base,
                    np.clip(xx - dx, 0, 319),
                    np.clip(yy - dy, 0, 179),
                    interpolation=cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REFLECT,
                )
                w_good.write(cv2.cvtColor(warped, cv2.COLOR_GRAY2BGR))
                w_bad.write(cv2.cvtColor(base, cv2.COLOR_GRAY2BGR))
            w_good.release()
            w_bad.release()

            proj_dir = td_path / "demo_project"

            def _mock_download(video_info: dict, dest_path: Path, **_kwargs: object) -> Path:
                src = good_mp4 if "good" in video_info["filename"] else bad_mp4
                Path(dest_path).parent.mkdir(parents=True, exist_ok=True)
                Path(dest_path).write_bytes(src.read_bytes())
                return Path(dest_path)

            # 0. Calling generate_wan22_clip without an audited unlock_reason MUST raise PermissionError (v23.0.1 Quarantine)
            with self.assertRaises(PermissionError):
                cvb.generate_wan22_clip(
                    start_image=start_img,
                    prompt="Ordinary photo animation without unlock reason",
                    project_dir=proj_dir,
                    shot_id="shot_quarantine_block",
                    auto_probe=False,
                )

            # 1. Cross-scene F2L raises ValueError by default
            with self.assertRaises(ValueError):
                cvb.generate_wan22_clip(
                    start_image=start_img,
                    end_image=jump_img,
                    prompt="Cross scene jump",
                    project_dir=proj_dir,
                    shot_id="shot_jump_block",
                    auto_probe=False,
                    unlock_reason="flow_policy_blocked_after_3_retries",
                )

            # 2. Cross-scene F2L with auto_downgrade_f2l_to_i2v=True switches cleanly to I2V + passes Gate S1
            with contextlib.ExitStack() as stack:
                stack.enter_context(
                    mock.patch.object(
                        cvb,
                        "upload_image_to_comfyui",
                        return_value={"name": "start.png", "subfolder": "", "type": "input", "load_image_ref": "start.png"},
                    )
                )
                stack.enter_context(mock.patch.object(cvb, "submit_prompt", return_value="pid-001"))
                stack.enter_context(
                    mock.patch.object(
                        cvb,
                        "wait_for_prompt_completion",
                        return_value={"outputs": {"16": {"gifs": [{"filename": "good_00001.mp4", "subfolder": "", "type": "output"}]}}},
                    )
                )
                stack.enter_context(mock.patch.object(cvb, "download_comfyui_output", side_effect=_mock_download))
                res_ok = cvb.generate_wan22_clip(
                    start_image=start_img,
                    end_image=jump_img,
                    prompt="Real motion duel",
                    project_dir=proj_dir,
                    shot_id="shot_02_good",
                    auto_probe=False,
                    auto_downgrade_f2l_to_i2v=True,
                    poll_interval_s=0.05,
                    unlock_reason="flow_policy_blocked_after_3_retries",
                )
                self.assertEqual(res_ok["unlock_reason"], "flow_policy_blocked_after_3_retries")
                self.assertTrue(res_ok["downgraded_f2l_to_i2v"])
                self.assertEqual(res_ok["mode"], "i2v")
                self.assertTrue(res_ok["gate_s1_passed"], f"Real motion clip must pass Gate S1: {res_ok}")
                self.assertTrue(res_ok["ready_for_filmcraft"])
                self.assertTrue((proj_dir / "03_Flow_Rushes" / "shot_02_good.mp4").exists())
                self.assertTrue((proj_dir / "03_Flow_Rushes" / "shot_02_good.gate_s1.json").exists())

            # 3. Frozen clip MUST fail Pre-VFX Gate S1
            with contextlib.ExitStack() as stack:
                stack.enter_context(
                    mock.patch.object(
                        cvb,
                        "upload_image_to_comfyui",
                        return_value={"name": "start.png", "subfolder": "", "type": "input", "load_image_ref": "start.png"},
                    )
                )
                stack.enter_context(mock.patch.object(cvb, "submit_prompt", return_value="pid-002"))
                stack.enter_context(
                    mock.patch.object(
                        cvb,
                        "wait_for_prompt_completion",
                        return_value={"outputs": {"16": {"gifs": [{"filename": "frozen_00001.mp4", "subfolder": "", "type": "output"}]}}},
                    )
                )
                stack.enter_context(mock.patch.object(cvb, "download_comfyui_output", side_effect=_mock_download))
                res_bad = cvb.generate_wan22_clip(
                    start_image=start_img,
                    prompt="Frozen still",
                    project_dir=proj_dir,
                    shot_id="shot_03_frozen",
                    auto_probe=False,
                    poll_interval_s=0.05,
                    unlock_reason="flow_policy_blocked_after_3_retries",
                )
                self.assertFalse(res_bad["gate_s1_passed"], "Frozen clip must FAIL Pre-VFX Gate S1!")
                self.assertFalse(res_bad["ready_for_filmcraft"])


if __name__ == "__main__":
    unittest.main()
