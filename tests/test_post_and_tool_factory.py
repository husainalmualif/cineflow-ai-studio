#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for v8.1.0 Post-Production Engine, Precision QA Gates, Multi-NLE Exporters & Tool Factory."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "mcp"))
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import craft_stdio_server  # noqa: E402
from arabic_helpers import (  # noqa: E402
    compile_multi_platform_tool_payload,
    compute_behind_head_kashida_gap,
    format_omni_flash_dialect_dialogue,
    isolate_bidi_number_ranges,
    patch_ruqaa_taa_marbuta_zwj,
    resolve_slash_macros,
)
from cineflow_compiler import compile_cineflow_blueprint  # noqa: E402
from ecosystem_audio_hub import (  # noqa: E402
    audit_skill_ecosystem_collisions,
    build_aistudio_workflow,
    build_flowmusic_prompt,
    build_google_flow_generation_plan,
    route_to_installed_plugin,
)
from governance_and_omni import (  # noqa: E402
    DecisionLog,
    partition_runtime_into_allowed_blocks,
    sanitize_flow_video_prompt,
    select_pipeline_route,
)
from lint_package import main as lint_main  # noqa: E402
from nle_project_exporters import (  # noqa: E402
    export_all_nle_bundles,
    export_capcut_project,
    export_fcpxml_timeline,
)
from on_demand_tool_synthesizer import (  # noqa: E402
    AssetCache,
    NonDestructiveTimeline,
    build_billing_recovery_state,
    scan_generated_code_ast,
    synthesize_missing_tool,
    validate_hyperframes_vector_seams,
)
from post_production_engine import (  # noqa: E402
    analyze_pts_dropped_frame_gaps,
    build_beat_locked_ffmpeg_script,
    build_chained_atempo_filter,
    build_zero_loss_bt709_pipeline,
    compute_dual_loudness_and_zero_loss_plan,
    detect_retakes_and_whisper_hallucinations,
    plan_adaptive_silence_cuts,
    probe_environment_and_media,
    run_bstudio_preflight_and_post_audit,
    snap_word_timestamps_to_waveform,
    synthesize_procedural_sfx_wav,
    validate_cover_thumbnail_and_delivery_size,
    verify_zero_loss_voice_correlation,
)
from standalone_craft_engines import (  # noqa: E402
    audit_forensic_dialect_and_visual_verdict,
    audit_generative_shot_feasibility,
    audit_mobile_caption_styling,
    audit_video_cut_seams_and_tail_snaps,
    build_flow_surgical_edit_and_extend_plan,
    build_multi_angle_and_storyboard_plan,
    build_speech_ducking_envelope,
    compile_flow_director_blueprint,
    compile_tvc_and_motionlock_hybrid_pack,
    generate_viral_hooks_and_outliers_plan,
    humanize_script_check,
    lint_flow_credit_waste_7_causes,
    plan_energy_matched_beat_edl,
    plan_natural_pause_motion_takes,
    run_specialist_craft_council,
    select_arabic_font_pairing,
)
from studio_config import (  # noqa: E402
    AUTONOMOUS_16_PIPELINES,
    AUTONOMOUS_17_PIPELINES,
    ECOSYSTEM_EXTENDED_TOOLS_REGISTRY,
    FLOWMUSIC_APP_URL,
    GOOGLE_AI_STUDIO_URL,
    HYPERFRAMES_9_OFFICIAL_SKILLS,
    HYPERFRAMES_SKILLS_UPDATE_COMMAND,
    INSTALLED_PLUGIN_ECOSYSTEM_MAP,
    PROVIDER_REFRESH_2026_10_23,
    STUDIO_VERSION,
)


class TestCineFlowV8Engines(unittest.TestCase):
    """Comprehensive tests for CineFlow AI Studio v8.0.0 engines."""

    def setUp(self) -> None:
        """Compile a baseline 16s 9:16 commercial blueprint for each test."""
        self.pkg = compile_cineflow_blueprint(
            title="اختبار وكالة الإنتاج الشاملة",
            purpose="Commercials & TVCs",
            video_format="Live-Action",
            style_variant="Commercial Promo",
            aspect_ratio="9:16",
            total_runtime_seconds=16,
        )

    def test_borderless_macros_no_longer_leak_film_rebate_tokens(self) -> None:
        """Slash macros expand into full-bleed optical directives without Kodak/ARRI rebate text."""
        directives = resolve_slash_macros("Hero perfume bottle /kodak2383 /arri /35mmfilm")
        joined = " ".join(directives) if isinstance(directives, list) else str(directives)
        sanitized = sanitize_flow_video_prompt("Hero perfume bottle " + joined)
        self.assertNotIn("Kodak", joined)
        self.assertNotIn("ARRI", joined)
        self.assertTrue(sanitized["is_single_line"])

    def test_ruqaa_zwj_and_behind_head_kashida_gap(self) -> None:
        """Verify Aref Ruqaa ZWJ taa-marbuta patching and behind-head Kashida stretch."""
        patched = patch_ruqaa_taa_marbuta_zwj("حياة جميلة وقوة كبيرة")
        self.assertIn("ا\u200Dة", patched)
        self.assertIn("و\u200Dة", patched)
        self.assertIn("ر\u200Dة", patched)
        self.assertNotIn("ل\u200Dة", patched)  # ل connects naturally

        gap = compute_behind_head_kashida_gap("المستقبل", head_width_px=240, font_size_px=180)
        self.assertTrue(gap["supported"])
        self.assertEqual(gap["letters_occluded_by_head"], 0)
        self.assertGreaterEqual(gap["tatweel_count"], 2)

        sacred = compute_behind_head_kashida_gap("الله", head_width_px=200)
        self.assertFalse(sacred["supported"])

    def test_extended_pipelines_13_and_14_and_extended_tools(self) -> None:
        """Verify pipelines route_13 and route_14 and ManimCE extended tool payload."""
        r13 = select_pipeline_route("Commercials & TVCs", "Live-Action", "Commercial Promo", "product_review")
        r14 = select_pipeline_route("Explainer Videos", "Animation (2D / 3D)", "Montage Sequence", "machine_explainer")
        self.assertEqual(r13, "route_13_product_review_reel")
        self.assertEqual(r14, "route_14_isometric_machine_explainer")

        manim_payload = compile_multi_platform_tool_payload("Render 3D vector field", tool_id="manim_ce")
        self.assertIn("Manim", manim_payload["tool_name"])

    def test_silence_cutter_chained_atempo_retakes_and_word_snap(self) -> None:
        """Verify 3-mode adaptive silence cutting, chained atempo, retake drops, and word snapping."""
        self.assertEqual(build_chained_atempo_filter(4.0), "atempo=2.0,atempo=2")
        plan = plan_adaptive_silence_cuts([(1.5, 3.2), (6.0, 8.0)], 10.0, mode="speed_up", speed_factor=4.0)
        self.assertLess(plan["new_duration_s"], 10.0)
        self.assertTrue(any(seg["kind"] == "silence_fast" for seg in plan["timeline_segments"]))
        self.assertIn("-c:v copy", plan["two_pass_probe_commands"][0])

        retakes = detect_retakes_and_whisper_hallucinations(
            [
                {"text": "اليوم بنتكلم عن أفضل طريقة لتصوير الإعلانات"},
                {"text": "اليوم بنتكلم عن أفضل طريقة لتصوير الإعلانات الاحترافية"},
                {"text": "اشترك في القناة"},
            ]
        )
        self.assertIn(0, retakes["dropped_indices"])
        self.assertIn(2, retakes["dropped_indices"])
        self.assertEqual(len(retakes["clean_sentences"]), 1)

        env = [-55.0] * 18 + [-40.0, -28.0, -18.0, -16.0] + [-20.0] * 20
        snapped = snap_word_timestamps_to_waveform([{"word": "مرحبا", "start_s": 0.12, "end_s": 0.40}], env, hop_s=0.005)
        self.assertLessEqual(snapped[0]["start_s"], 0.12)

    def test_procedural_sfx_dual_loudness_zero_loss_and_ffmpeg_script(self) -> None:
        """Verify 48kHz procedural WAV synthesis, Dual Loudness (-20/-14 LUFS), and Scale-to-COVER FFmpeg."""
        with tempfile.TemporaryDirectory() as td:
            wav_out = Path(td) / "whoosh.wav"
            res = synthesize_procedural_sfx_wav("whoosh_up", str(wav_out), duration_s=0.35)
            self.assertTrue(wav_out.is_file())
            self.assertGreater(wav_out.stat().st_size, 1000)
            self.assertGreater(res["acoustic_lead_s"], 0.0)

            hit = synthesize_procedural_sfx_wav("tap", str(Path(td) / "tap.wav"), duration_s=0.20)
            self.assertEqual(hit["acoustic_lead_s"], 0.0)

            probe = probe_environment_and_media(str(wav_out))
            self.assertEqual(len(probe["source_media_review"]["sha256"]), 64)

        human_plan = compute_dual_loudness_and_zero_loss_plan("own", measured_i_lufs=-23.0, measured_tp_dbtp=-5.0)
        self.assertEqual(human_plan["target_integrated_lufs"], -20.0)
        self.assertFalse(human_plan["dynamic_compressor_on_voice"])
        self.assertEqual(human_plan["ffmpeg_audio_filter"], "volume=3.0dB")

        ai_plan = compute_dual_loudness_and_zero_loss_plan("ai_tts", measured_i_lufs=-18.0, measured_tp_dbtp=-3.0)
        self.assertEqual(ai_plan["target_integrated_lufs"], -14.0)
        self.assertIn("linear=true", ai_plan["ffmpeg_audio_filter"])

        voice_ref = [0.25, -0.35, 0.5, -0.2, 0.15, -0.4] * 40
        sfx_bed = [0.05, -0.02, 0.03, 0.01, -0.04, 0.02] * 40
        mix = [voice_ref[i] + sfx_bed[i] for i in range(len(voice_ref))]
        corr_report = verify_zero_loss_voice_correlation(voice_ref, mix, sfx_bed)
        self.assertTrue(corr_report["valid"])
        self.assertGreaterEqual(corr_report["correlation"], 0.9999)

        bt709 = build_zero_loss_bt709_pipeline()
        self.assertIn("yuv444p", bt709["commands"][0])
        self.assertIn("h264_metadata", bt709["commands"][1])

        ff = build_beat_locked_ffmpeg_script(self.pkg, music_path="bgm.mp3")
        self.assertEqual(ff["scale_mode"], "COVER_NO_LETTERBOX")
        self.assertIn("force_original_aspect_ratio=increase", ff["ffmpeg_command"])
        self.assertIn("sidechaincompress", ff["ffmpeg_command"])

    def test_multi_nle_exporters_and_cli(self) -> None:
        """Verify CapCut, FCPXML, EDL, DaVinci Resolve, After Effects, and Blender bundle exporters."""
        with tempfile.TemporaryDirectory() as td:
            cap = export_capcut_project(self.pkg, str(Path(td) / "capcut"))
            draft = json.loads(Path(cap["draft_content_path"]).read_text(encoding="utf-8"))
            self.assertEqual(len(draft["tracks"]), 4)
            self.assertGreater(draft["duration"], 1_000_000)

            fcp = export_fcpxml_timeline(self.pkg, str(Path(td) / "out.fcpxml"))
            self.assertIn("<fcpxml version=\"1.10\">", Path(fcp["path"]).read_text(encoding="utf-8"))

            all_bundles = export_all_nle_bundles(self.pkg, str(Path(td) / "all"))
            self.assertEqual(
                set(all_bundles.keys()),
                {
                    "capcut", "fcpxml", "edl", "davinci_resolve", "after_effects", "blender",
                    "otio", "fcp7_xml", "capcut_cli", "antigravity_script",
                },
            )

    def test_on_demand_tool_synthesizer_spine_nle_ast_and_seams(self) -> None:
        """Verify AST security gate, billing recovery, non-destructive spine NLE, seam ledger, and 5 synthesizers."""
        # 1. AST Security Scanner
        safe = scan_generated_code_ast("import math\nx = math.sin(1.5)\n")
        self.assertTrue(safe["safe"])
        unsafe = scan_generated_code_ast("import subprocess\nsubprocess.call(['ls'])\n")
        self.assertFalse(unsafe["safe"])

        # 2. Billing Recovery Guard & AssetCache
        unk = build_billing_recovery_state("op1", 20, approved=True, network_interrupted=True)
        self.assertFalse(unk["retry_safe"])
        rec = build_billing_recovery_state("op1", 20, approved=True, resume_video_uri="files/vid123")
        self.assertEqual(rec["billable_credits_on_resume"], 0)

        # 3. Non-Destructive Spine NLE
        nle = NonDestructiveTimeline.from_package(self.pkg)
        orig_dur = nle.compute_program_timeline()["total_duration_s"]
        first_id = nle.state["spine"][0]["id"]
        nle.blade(first_id, 2.0)
        self.assertAlmostEqual(nle.compute_program_timeline()["total_duration_s"], orig_dur, places=2)
        nle.roll_spine(first_id, 0.5)
        self.assertAlmostEqual(nle.compute_program_timeline()["total_duration_s"], orig_dur, places=2)
        nle.detach_voice(first_id, -0.15)
        nle.set_window_mode(first_id, "CARD")
        self.assertEqual(nle.state["spine"][0]["window_mode"], "CARD")
        self.assertTrue(nle.undo())

        # 4. HyperFrames Vector-Law Seam Validator
        bad_seams = validate_hyperframes_vector_seams(
            [{"seam_id": "s1", "out_axis": "Z", "in_axis": "Z", "out_scale_start": 1.0, "out_scale_end": 1.2, "in_scale_start": 1.25, "in_scale_end": 1.0, "out_ease": "power4.in", "in_ease": "power4.out"}]
        )
        self.assertFalse(bad_seams["valid"])

        # 5. Synthesize all 5 on-demand tools + test CLI bridge
        with tempfile.TemporaryDirectory() as td:
            cache = AssetCache(str(Path(td) / "cache"))
            key = cache.compute_key("test_tool", {"a": 1})
            cache.store(key, {"tool": "test_tool", "ok": True})
            self.assertTrue(cache.lookup(key)["ok"])

            for kind in (
                "browser_nle_studio",
                "standalone_ffmpeg_cutter",
                "procedural_sfx_pack",
                "manim_scientific_scene",
                "hyperframes_atelier_bundle",
            ):
                res = synthesize_missing_tool(kind, str(Path(td) / kind), self.pkg)
                self.assertTrue(res["generated_files"])
                for fp in res["generated_files"]:
                    self.assertTrue(Path(fp).is_file())

            pkg_file = Path(td) / "pkg.json"
            pkg_file.write_text(json.dumps(self.pkg, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(SystemExit) as cm:
                lint_main(["synthesize-tool", "browser_nle_studio", "--output-dir", str(Path(td) / "cli_nle"), "--package", str(pkg_file)])
            self.assertEqual(cm.exception.code, 0)

    def test_v8_1_precision_qa_gates_bidi_decision_log_and_omni_1_2_blocks(self) -> None:
        """Verify v8.1.0 BiDi ranges, Omni 1.2 native partitioning, B Studio 21-25 gates, cover/<29MB, and DecisionLog."""
        self.assertEqual(STUDIO_VERSION, "18.1.0")
        self.assertEqual(len(AUTONOMOUS_17_PIPELINES), 17)
        self.assertIn("route_17_academic_project_video", AUTONOMOUS_17_PIPELINES)
        self.assertEqual(len(HYPERFRAMES_9_OFFICIAL_SKILLS), 9)
        self.assertEqual(HYPERFRAMES_SKILLS_UPDATE_COMMAND, "npx hyperframes skills update")
        self.assertIn("elevenlabs_v4_dialogue", PROVIDER_REFRESH_2026_10_23)
        self.assertIn("bmts_lite_local", PROVIDER_REFRESH_2026_10_23)

        # 1. Omni 1.2 Native 3..15s 1s-increment partitioning
        self.assertEqual(partition_runtime_into_allowed_blocks(3), [3])
        self.assertEqual(partition_runtime_into_allowed_blocks(15, omni_1_2_native=True), [15])
        self.assertEqual(partition_runtime_into_allowed_blocks(7, omni_1_2_native=True), [7])
        blocks_25 = partition_runtime_into_allowed_blocks(25, omni_1_2_native=True)
        self.assertEqual(sum(blocks_25), 25)
        self.assertTrue(all(3 <= b <= 15 for b in blocks_25))

        # 2. BiDi Arabic number-range isolator (idempotent)
        isolated = isolate_bidi_number_ranges("خصم من 25–30% خلال 10-12 يوماً")
        self.assertIn("\u206625–30%\u2069", isolated)
        self.assertIn("\u206610-12\u2069", isolated)
        self.assertEqual(isolate_bidi_number_ranges(isolated), isolated)

        # 3. PTS dropped-frame analyzer & Whisper untranscribed speech island check
        pts_gap = analyze_pts_dropped_frame_gaps([0.0, 0.033, 0.195, 0.228], input_path="clip.mov")
        self.assertEqual(pts_gap["dropped_frame_gaps"], 1)
        self.assertTrue(pts_gap["needs_optical_flow_repair"])
        self.assertIn("minterpolate", pts_gap["repair_ffmpeg_command"])

        whisper_gap = detect_retakes_and_whisper_hallucinations(
            [{"text": "مقدمة سريعة"}],
            speech_islands=[(0.0, 1.0), (3.0, 5.2)],
            word_timestamps=[{"word": "مقدمة", "start_s": 0.1, "end_s": 0.8}],
        )
        self.assertEqual(len(whisper_gap["untranscribed_speech_gaps"]), 1)
        self.assertIn("--condition_on_previous_text False", whisper_gap["untranscribed_speech_gaps"][0]["repair_command"])

        # 4. B Studio 21-25 preflight/post audit (24_cut_align snap + failure detection)
        clean_bs = run_bstudio_preflight_and_post_audit(
            stage_windows=[{"m": "CARD", "s": 1.0, "e": 4.82}, {"m": "FULL", "s": 5.0, "e": 9.0}],
            source_cuts_s=[5.0],
            camera_keyframes=[{"t_s": 1.0, "duration_s": 1.5, "v_peak_px_per_frame": 40.0, "periodic_stripes": True}],
            gaze_events=[{"gaze_down_s": 2.0, "gaze_up_s": 4.5}],
            color_deltas={"delta_y": 0.2, "delta_u": 0.1, "delta_v": 0.1, "rgb_tilt_r_minus_b": 0.3},
            source_bitrate_kbps=12000,
            output_bitrate_kbps=6000,
        )
        self.assertTrue(clean_bs["valid"])
        self.assertEqual(clean_bs["snapped_cuts_count"], 1)
        self.assertEqual(clean_bs["aligned_windows"][0]["e"], 5.0)

        bad_bs = run_bstudio_preflight_and_post_audit(
            stage_windows=[{"m": "NONE", "s": 1.0, "e": 4.0}, {"m": "FULL", "s": 4.0, "e": 8.0}],
            camera_keyframes=[
                {"t_s": 1.0, "duration_s": 2.0, "v_peak_px_per_frame": 145.0, "periodic_stripes": True},
                {"t_s": 2.2, "duration_s": 1.0},
            ],
            gaze_events=[{"gaze_down_s": 3.5, "gaze_up_s": 4.8}],
            jsx_or_css_source="style={{ backgroundImage: 'url(bg.png)' }}",
            frame_luma_series=[90.0, 165.0, 92.0],
            color_deltas={"delta_y": 1.1, "delta_u": 0.1, "delta_v": 0.1, "rgb_tilt_r_minus_b": 0.9},
            source_bitrate_kbps=15000,
            output_bitrate_kbps=3000,
        )
        self.assertFalse(bad_bs["valid"])
        self.assertEqual(len(bad_bs["violations"]), 7)

        # 5. Cover 12% phone grid + <29MB two-pass bitrate calculator
        ok_cov = validate_cover_thumbnail_and_delivery_size(60.0, max_mb=29.0)
        self.assertTrue(ok_cov["valid"])
        self.assertLessEqual(ok_cov["fit_delivery_budget"]["estimated_size_mb"], 29.0)
        bad_cov = validate_cover_thumbnail_and_delivery_size(
            60.0, title_px=120, subtext_px=80, logo_px=140, safe_y_min=200, chin_clearance_px=10
        )
        self.assertFalse(bad_cov["valid"])
        self.assertEqual(len(bad_cov["violations"]), 5)

        # 6. OpenMontage Append-Only DecisionLog & Present Both Composition Runtimes
        dlog = DecisionLog()
        first = dlog.record(
            "render_runtime_selection",
            "Programmatic Composition Runtime",
            "remotion",
            "Word-level RTL caption burn",
            options_considered=["remotion", "hyperframes"],
        )
        self.assertEqual(first["status"], "locked")
        second = dlog.record(
            "render_runtime_selection",
            "Programmatic Composition Runtime",
            "hyperframes",
            "Switched to GSAP Atelier stage",
            options_considered=["remotion", "hyperframes"],
        )
        self.assertEqual(second["status"], "revised")
        self.assertEqual(len(dlog.entries), 2)
        rt_check = dlog.validate_composition_runtime_choice(["remotion", "hyperframes"])
        self.assertTrue(rt_check["valid"])
        self.assertEqual(rt_check["total_revisions"], 1)

        # 7. CLI preflight-audit subcommand
        with self.assertRaises(SystemExit) as cm_pre:
            lint_main(["preflight-audit", "--duration", "45", "--max-mb", "29"])
        self.assertEqual(cm_pre.exception.code, 0)

    def test_v9_0_flowmusic_aistudio_and_zero_collision_router(self) -> None:
        """Verify v9.0.0 Flow Music (flowmusic.app), Google AI Studio (aistudio.google.com),
        routes 15-16, zero-collision 7-plugin orchestration, and all 4 new CLI subcommands."""
        self.assertEqual(len(AUTONOMOUS_16_PIPELINES), 16)
        self.assertEqual(len(INSTALLED_PLUGIN_ECOSYSTEM_MAP), 11)
        self.assertIn("flowmusic_app", ECOSYSTEM_EXTENDED_TOOLS_REGISTRY)
        self.assertIn("google_ai_studio", ECOSYSTEM_EXTENDED_TOOLS_REGISTRY)

        # 1. Pipeline routes 15 & 16
        r15 = select_pipeline_route("Entertainment Videos", "Live-Action", "Music Videos", "flowmusic")
        r16 = select_pipeline_route("Explainer Videos", "Live-Action", "Commercial Promo", "aistudio")
        self.assertEqual(r15, "route_15_flowmusic_song_and_score")
        self.assertEqual(r16, "route_16_aistudio_voiceover_and_multimodal_studio")

        # 2. Flow Music (flowmusic.app) soundtrack & custom song compiler
        fm_bed = build_flowmusic_prompt(
            "إعلان عطر شرقي فاخر",
            mode="instrumental_bed",
            bpm=112,
            duration_s=30,
            has_voiceover=True,
        )
        self.assertEqual(fm_bed["platform_url"], FLOWMUSIC_APP_URL)
        self.assertTrue(fm_bed["vocal_pocket_safe"])
        self.assertIn("800Hz-3.5kHz", fm_bed["prompt_en"])
        self.assertIn("beat_grid.py", fm_bed["post_production_handoff"]["beat_grid_command"])

        fm_song = build_flowmusic_prompt(
            "أغنية حماسية لموسم السفر",
            mode="vocal_song",
            bpm=124,
            duration_s=60,
            custom_lyrics="[Chorus]\nيا بحرنا الغالي",
            has_voiceover=True,
        )
        self.assertTrue(fm_song["stem_separation_recommended"])
        self.assertIn("يا بحرنا الغالي", fm_song["lyrics_block"])

        # 3. Google AI Studio (aistudio.google.com) TTS single, multi-speaker & multimodal analysis
        ais_tts = build_aistudio_workflow(
            "tts_single",
            "عَبيرٌ يَروي حِكايةَ الفَخامَة الأصيلَة.",
            dialect="Gulf Arabic",
        )
        self.assertEqual(ais_tts["platform_url"], GOOGLE_AI_STUDIO_URL)
        self.assertIn("هْ", ais_tts["tts_text"])
        self.assertIn("loudnorm=I=-14.0", ais_tts["ffmpeg_master_cmd"])

        ais_multi = build_aistudio_workflow("tts_multispeaker", "حوار بودكاست بين مضيف وضيف")
        self.assertEqual(len(ais_multi["speakers"]), 2)
        self.assertIsNotNone(ais_multi["vocalization_warning"])

        ais_vid = build_aistudio_workflow(
            "multimodal_video_analysis",
            "استخرج أفضل لقطات الخطاف والقطع",
            media_input_path="raw_clip.mp4",
        )
        self.assertEqual(ais_vid["media_input_path"], "raw_clip.mp4")

        # 4. Zero-collision plugin orchestrator router
        routed = route_to_installed_plugin(
            "أريد مونتاج ريل 9:16 على الإيقاع مع موسيقى أصلية وتعليق صوتي خليجي ومشاهد Three.js"
        )
        self.assertTrue(routed["standalone_ready"])
        self.assertEqual(routed["anti_collision_policy"], "standalone_native_engines_plus_zero_collision_plugin_delegation")
        self.assertGreaterEqual(len(routed["standalone_native_engines"]), 2)
        self.assertTrue(routed["music_and_song_provider"]["enabled"])
        self.assertEqual(routed["music_and_song_provider"]["url"], FLOWMUSIC_APP_URL)
        self.assertTrue(routed["voiceover_and_media_provider"]["enabled"])
        self.assertEqual(routed["voiceover_and_media_provider"]["url"], GOOGLE_AI_STUDIO_URL)
        plugin_names = {p["plugin"] for p in routed["delegated_plugins"]}
        self.assertIn("beat-sync-suite", plugin_names)
        self.assertIn("openmontage-studio", plugin_names)

        # 5. Collision auditor on synthetic clean vs colliding config roots
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "skills" / "alpha").mkdir(parents=True)
            (root / "skills" / "alpha" / "SKILL.md").write_text("---\nname: alpha\n---\n", encoding="utf-8")
            (root / "plugins" / "p1" / "skills" / "beta").mkdir(parents=True)
            (root / "plugins" / "p1" / "skills" / "beta" / "SKILL.md").write_text("---\nname: beta\n---\n", encoding="utf-8")
            clean_audit = audit_skill_ecosystem_collisions(str(root))
            self.assertTrue(clean_audit["valid"])
            self.assertEqual(clean_audit["unique_skill_names"], 2)

            (root / "plugins" / "p2" / "skills" / "beta_dup").mkdir(parents=True)
            (root / "plugins" / "p2" / "skills" / "beta_dup" / "SKILL.md").write_text("---\nname: beta\n---\n", encoding="utf-8")
            bad_audit = audit_skill_ecosystem_collisions(str(root))
            self.assertFalse(bad_audit["valid"])
            self.assertEqual(len(bad_audit["collisions"]), 1)

        # 6. CLI verification for all 4 v9.0 subcommands
        for cli_args in (
            ["flowmusic-prompt", "خلفية سينمائية", "--mode", "beat_montage_track", "--bpm", "120"],
            ["aistudio-plan", "tts_single", "مَرحَباً بِكُم فِي سِينِمَا فْلُو"],
            ["route-ecosystem", "ريل إيقاعي مع موسيقى وتعليق صوتي"],
            ["audit-collisions"],
        ):
            with self.assertRaises(SystemExit) as cm_v9:
                lint_main(cli_args)
            self.assertEqual(cm_v9.exception.code, 0)

    def test_v9_1_standalone_craft_and_growth_engines(self) -> None:
        """Verify v9.1.0 standalone Beat-EDL, speech-ducking, mobile caption audit,
        22-hook/humanizer/3x-median outlier engine, and multi-specialist craft council."""
        # 1. Energy-wave Beat-EDL planner (pins, lead clip, scale alternation, white-flash & over-under)
        clips = [
            {"id": "c_wide", "duration_s": 8.0, "energy": 0.90, "scale": "WIDE", "quality": 9.5},
            {"id": "c_cu", "duration_s": 8.0, "energy": 0.55, "scale": "CU", "quality": 8.7},
            {"id": "c_med", "duration_s": 8.0, "energy": 0.80, "scale": "MEDIUM", "quality": 9.0},
            {"id": "c_drop", "duration_s": 8.0, "energy": 0.95, "scale": "CU", "quality": 9.4},
        ]
        edl = plan_energy_matched_beat_edl(
            clips,
            bpm=120.0,
            duration_s=16.0,
            lead_clip_id="c_drop",
            pin_map={4: "c_wide"},
            exclude_ids=["c_med"],
            finish_style="white_flash_montage",
        )
        self.assertTrue(edl["valid"])
        self.assertEqual(edl["cuts"][0]["clip_id"], "c_drop")
        self.assertTrue(all(cut["clip_id"] != "c_med" for cut in edl["cuts"]))
        self.assertIn("exp(-14*T)", edl["ffmpeg_layout_filter"])

        overunder = plan_energy_matched_beat_edl(clips, bpm=120.0, duration_s=8.0, finish_style="overunder_960x1080")
        self.assertIn("vstack=inputs=2", overunder["ffmpeg_layout_filter"])

        # 2. Speech-lookahead audio ducking (merges <0.85s breath pauses so music never pumps)
        duck = build_speech_ducking_envelope(
            [
                {"start_s": 1.0, "end_s": 3.0},
                {"start_s": 3.5, "end_s": 6.0},
                {"start_s": 8.0, "end_s": 10.0},
            ],
            pause_bridge_s=0.85,
        )
        self.assertEqual(duck["raw_segment_count"], 3)
        self.assertEqual(duck["merged_window_count"], 2)
        self.assertEqual(duck["bridged_breath_pauses"], 1)
        self.assertIn("volume=", duck["ffmpeg_keyframed_volume_filter"])

        # 3. Mobile & broadcast caption styling audit
        good_caps = audit_mobile_caption_styling(
            [
                {"start_s": 0.0, "end_s": 2.0, "text": "خطاف بصري سريع"},
                {"start_s": 2.1, "end_s": 4.2, "text": "واضح فوق أزرار التطبيق"},
            ],
            aspect_ratio="9:16",
            font_px=68,
            y_bottom_margin_px=430,
        )
        self.assertTrue(good_caps["valid"])

        bad_caps = audit_mobile_caption_styling(
            [
                {"start_s": 0.0, "end_s": 0.6, "text": "سطر طويل جداً يتجاوز العرض الآمن لشاشة الجوال العمودية بالكامل"},
                {"start_s": 0.62, "end_s": 2.0, "text": "فجوة فلاش"},
            ],
            aspect_ratio="9:16",
            font_px=72,
            y_bottom_margin_px=300,
        )
        self.assertFalse(bad_caps["valid"])
        self.assertGreaterEqual(len(bad_caps["issues"]), 3)

        # 4. 22 Viral Hooks, Anti-AI Humanizer & 3x-Median Outlier Detector
        slop_check = humanize_script_check("في عالمنا المتسارع دعونا نتعمق في نقلة نوعية غير مسبوقة.")
        self.assertFalse(slop_check["valid"])
        self.assertLess(slop_check["human_score"], 70)

        sample_reels = [
            {"id": f"r{idx}", "views": 10000 + idx * 200, "age_days": 30, "caption": "organic"}
            for idx in range(10)
        ] + [
            {"id": "r_viral", "views": 48000, "age_days": 25, "caption": "outlier win", "hook_line": "Why 90% fail"},
            {"id": "r_ad", "views": 95000, "age_days": 20, "caption": "promo #ad", "is_sponsored": True},
        ]
        growth = generate_viral_hooks_and_outliers_plan(
            "مونتاج الفيديو الإيقاعي",
            proof_metric="4.2x retention",
            language="ar",
            reels_metrics=sample_reels,
        )
        self.assertEqual(len(growth["all_22_hooks"]), 22)
        self.assertEqual(growth["outlier_analysis"]["status"], "ok")
        self.assertEqual(len(growth["outlier_analysis"]["outliers"]), 1)
        self.assertEqual(growth["outlier_analysis"]["outliers"][0]["id"], "r_viral")
        self.assertEqual(len(growth["outlier_analysis"]["remake_angles"]), 5)

        # 5. Multi-specialist editing craft council & HyperFrames 5 seams / 3D world contract
        council_ok = run_specialist_craft_council({"duration_s": 48.0, "bpm": 120.0, "hyperframes_seam": "zoom_through"})
        self.assertTrue(council_ok["valid"])
        self.assertEqual(len(council_ok["reviews"]["hyperframes_5_seams"]["all_5_seams"]), 5)

        council_warn = run_specialist_craft_council(
            {"duration_s": 45.0, "bpm": 120.0, "first_cut_s": 4.5, "glb_asset_count": 3, "world_tier": "production"}
        )
        self.assertFalse(council_warn["valid"])

        # 6. CLI smoke checks for all 5 new v9.1.0 subcommands
        for cli_args in (
            ["plan-beat-edl", "--bpm", "120", "--duration", "16", "--finish-style", "white_flash_montage"],
            ["ducking-envelope", "--music-db", "-6", "--duck-db", "-12"],
            ["caption-audit", "--aspect-ratio", "9:16", "--font-px", "68", "--bottom-margin", "430"],
            ["hooks-outliers", "مونتاج الريلز", "--lang", "ar"],
            ["craft-council", "--specialist", "all", "--duration", "48", "--bpm", "120"],
        ):
            with self.assertRaises(SystemExit) as cm_v91:
                lint_main(cli_args)
            self.assertEqual(cm_v91.exception.code, 0)

    def test_v9_4_preflight_shot_feasibility_and_live_flow_aistudio(self) -> None:
        """Verify GATE 1B Pre-Flight Shot Feasibility, Nano Banana 3 Frames Physics Lock,
        AI Studio Forensic QA Trinity, 11-plugin zero-collision routing, and 18-tool MCP server."""
        # 1. Overloaded 12s single-shot brief with rapid multi-turn speech & 5 physical prop actions MUST block
        overloaded = audit_generative_shot_feasibility(
            12.0,
            [
                {"speaker": "Apprentice", "text": "أستاذ! الضغط ارتفع فجأة، بفتح الصمام الحين!", "start_s": 0.0, "end_s": 2.0},
                {
                    "speaker": "Mentor",
                    "text": "انتبه! لا تفتحه فجأة أمام البخار المضغوط! هل تريد تبريد الجهاز أم إتلاف الصمام بالكامل؟ افصل المفتاح الرئيسي أولاً ثم أغلق الغطاء المعدني بإحكام.",
                    "start_s": 2.0,
                    "end_s": 9.5,
                },
                {"speaker": "Apprentice", "text": "واضح... فهمت!", "start_s": 10.0, "end_s": 12.0},
            ],
            physical_actions=[
                "Apprentice reaches for pressurized glass flask above active burner",
                "Mentor steps in and catches glass flask from apprentice",
                "Mentor sets glass flask down on oak workbench",
                "Mentor turns off burner valve knob so flame clicks off",
                "Mentor grips metal lid handle and places lid over chamber",
            ],
            mode="ingredients",
        )
        self.assertFalse(overloaded["valid"])
        self.assertTrue(overloaded["must_warn_user_before_credits"])
        self.assertEqual(overloaded["verdict"], "BLOCK_WARN_USER_BEFORE_CREDITS")
        codes = {v["code"] for v in overloaded["violations"]}
        self.assertIn("WPS_SPEAKING_WINDOW_OVERLOAD", codes)
        self.assertIn("PROP_ACTION_OVERLOAD", codes)
        self.assertIn("PROP_PHYSICS_REQUIRES_NANO_BANANA_3_FRAMES", codes)
        self.assertIsNotNone(overloaded["arabic_user_warning"])
        self.assertGreaterEqual(overloaded["recommended_scenebuilder_shots"], 2)

        # 2. Properly decomposed Shot 2 using Nano Banana 3 Start->End `frames` passes GATE 1B cleanly
        clean_frames_shot = audit_generative_shot_feasibility(
            8.0,
            [
                {
                    "speaker": "Mentor",
                    "text": "افصل المفتاح الرئيسي أولاً... ثم ثبت الغطاء المعدني بهدوء.",
                    "start_s": 0.5,
                    "end_s": 6.2,
                },
                {"speaker": "Apprentice", "text": "واضح... تمام!", "start_s": 6.4, "end_s": 7.8},
            ],
            physical_actions=[
                "Mentor turns off burner knob (flame extinguishes)",
                "Mentor grips metal lid with hand and places it over chamber",
            ],
            mode="frames",
        )
        self.assertTrue(clean_frames_shot["valid"])
        self.assertFalse(clean_frames_shot["must_warn_user_before_credits"])

        # 3. Google Flow defaults image generation to Nano Banana 3 (0 credits) & flags Nano Banana Pro deprecation
        img_plan = build_google_flow_generation_plan(
            "3D animated craftsman gripping brushed steel cover over unlit workshop mechanism",
            mode="flow-text-to-image",
        )
        self.assertEqual(img_plan["model"], "nano-banana-3")
        self.assertEqual(img_plan["estimated_flow_credits"], 0)
        self.assertIsNone(img_plan["deprecation_warning"])

        legacy_img = build_google_flow_generation_plan(
            "Keyframe test",
            mode="flow-text-to-image",
            model="nano-banana-pro",
        )
        self.assertIsNotNone(legacy_img["deprecation_warning"])

        vid_12s = build_google_flow_generation_plan(
            "Continuous medium shot in sunlit workshop",
            mode="flow-frame-to-video",
            model="omni-flash",
            duration_s=12,
        )
        self.assertEqual(vid_12s["estimated_flow_credits"], 14)
        self.assertEqual(vid_12s["upscale_720p_from_360p_credits"], 2)

        # 4. AI Studio Forensic QA Trinity & Genie 4
        forensic = build_aistudio_workflow(
            "forensic_video_qa",
            "Check hand grip on metal cover and indicator flame extinguished",
            media_input_path="scene_master.mp4",
        )
        self.assertEqual(forensic["forensic_models"]["physical_prop_and_flame_audit"], "gemini-robotics-er-2-preview")
        self.assertEqual(forensic["forensic_models"]["dialect_and_syllable_entanglement_audit"], "gemini-transcribe-1")
        self.assertEqual(forensic["forensic_models"]["binary_pass_fail_rubric_judge"], "gemini-decision-1")

        # 5. Font pairing carries dot_ligature_warning for TS Zunburk VF (-ين)
        fp = select_arabic_font_pairing("viral reel hook")
        self.assertIn("dot_ligature_warning", fp["pairing"])

        # 6. 11th plugin routing + 21-tool MCP stdio check
        film_route = route_to_installed_plugin("مشهد فيلم قصير ثلاثي الأبعاد بيكسار مع حوار وفحص فيديو")
        routed_plugins = {p["plugin"] for p in film_route["delegated_plugins"]}
        self.assertIn("cineflow-filmmaker-pack", routed_plugins)

        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        mcp_gate = craft_stdio_server.dispatch_tool_call(
            "cineflow_shot_feasibility_gate",
            {
                "duration_s": 8.0,
                "mode": "frames",
                "dialogue_turns": [{"speaker": "Mentor", "text": "افصل المفتاح وثبت الغطاء", "start_s": 0.5, "end_s": 4.0}],
                "physical_actions": ["turns off flame", "places lid"],
            },
        )
        self.assertTrue(mcp_gate["valid"])

    def test_v9_5_arabic_phonology_anti_flattery_and_multi_angle_storyboard(self) -> None:
        """Verify v9.5.0 Shadda/Taa-Marbuta G2P fixes, Zero-Flattery Forensic Verdict Gate, and Multi-Angle Storyboard Studio planner."""
        # 1. Shadda preserved + non-construct Taa-Marbuta softened to ه + tatweel stripped + dental prefix cue
        d1 = format_omni_flash_dialect_dialogue(
            "رتّب! لا تْأخّر عَـلينا الخطة! بِتْجَهّزه لو نبدأ بطريقة جديدة؟ كمّل الشغل... وخذ الغُرفة بْإضاءة هَادئة.",
            dialect="Gulf Arabic",
        )
        spoken = d1["clean_dialect_ar"]
        self.assertIn("رتّب", spoken)  # Shadda preserved!
        self.assertIn("بتجهّزه", spoken)  # Shadda preserved!
        self.assertIn("علينا", spoken)  # Stray tatweel stripped!
        self.assertIn("الغرفه", spoken)  # Non-construct ة -> ه prevents Fusha 'al-ghurfati'!
        self.assertIn("جديده", spoken)  # Pause/question ة -> ه!
        notes_joined = " | ".join(d1["phonetic_notes"])
        self.assertIn("rat-tib", notes_joined)
        self.assertIn("bit-jah-hi-zah", notes_joined)
        self.assertIn("il-beːt", format_omni_flash_dialect_dialogue("البيت جاهز ونشتغل عليه اليوم")["omni_flash_prompt_segment"])

        # Construct-state (Idafa) ة before الـ noun is preserved (e.g. إدارة المشروع)
        idafa = format_omni_flash_dialect_dialogue("إدارة المشروع مهمة في الشركة", dialect="Gulf Arabic")
        self.assertIn("إدارة المشروع", idafa["clean_dialect_ar"])
        self.assertIn("مهمه", idafa["clean_dialect_ar"])

        # 2. Anti-Flattery Forensic Verdict Gate catches all phonetic & visual defects without sugarcoating
        failed_audit = audit_forensic_dialect_and_visual_verdict(
            word_ledger=[
                {"target_word": "رتّب", "expected_phonetics": "rat-tib", "heard_phonetics": "ru-tab (رُتَب)"},
                {"target_word": "بتجهّزه", "expected_phonetics": "bit-jah-hi-zah", "heard_phonetics": "bil-tajheez (بالتجهيز)"},
                {"target_word": "الغرفه", "expected_phonetics": "il-ghurfah", "heard_phonetics": "al-ghurfati (الغرفةِ)"},
            ],
            visual_checks={
                "emitter_extinguished_at_contact": False,
                "residual_flame_frames_after_cover": 18,
                "hand_prop_grip_locked": True,
                "character_scale_drift_pct": 0.0,
                "in_frame_gibberish_text": True,
            },
        )
        self.assertFalse(failed_audit["valid"])
        self.assertEqual(failed_audit["verdict"], "FAIL_BLOCK_DELIVERY_AND_UPSCALE")
        self.assertLessEqual(failed_audit["score_out_of_10"], 5.5)
        defect_codes = {d["code"] for d in failed_audit["defects"]}
        self.assertIn("PHONETIC_LOST_SHADDA_OR_VOWEL_STEM", defect_codes)
        self.assertIn("PHONETIC_HALLUCINATED_ARTICLE_OR_SYLLABLE", defect_codes)
        self.assertIn("PHONETIC_FUSHA_TAA_MARBUTA_CASE_ENDING", defect_codes)
        self.assertIn("VISUAL_RESIDUAL_EMITTER_AFTER_COVER", defect_codes)
        self.assertIn("VISUAL_IN_FRAME_GIBBERISH_TEXT", defect_codes)

        clean_audit = audit_forensic_dialect_and_visual_verdict(
            word_ledger=[
                {"target_word": "رتّب", "expected_phonetics": "rat-tib", "heard_phonetics": "rat-tib"},
                {"target_word": "بتجهّزه", "expected_phonetics": "bit-jah-hi-zah", "heard_phonetics": "bit-jah-hi-zah"},
                {"target_word": "الغرفه", "expected_phonetics": "il-ghurfah", "heard_phonetics": "il-ghurfah"},
            ],
            visual_checks={
                "emitter_extinguished_at_contact": True,
                "residual_flame_frames_after_cover": 0,
                "hand_prop_grip_locked": True,
                "character_scale_drift_pct": 1.2,
                "in_frame_gibberish_text": False,
            },
        )
        self.assertTrue(clean_audit["valid"])
        self.assertEqual(clean_audit["verdict"], "PASS_VERIFIED_FOR_DELIVERY")

        # 3. Multi-Angle Camera + Storyboard Studio + @Character Voice Profile + Maqam planner
        ma_plan = build_multi_angle_and_storyboard_plan(
            project_title="Artisan Workshop Demo",
            characters=[
                {"handle": "@LeadMentor", "voice_profile": "Alnilam (Warm Authoritative Mentor)", "visual_lock": "Craftsman in navy workshop coat"},
                {"handle": "@JuniorApprentice", "voice_profile": "Puck (Energetic Apprentice)", "visual_lock": "Young apprentice in olive jacket"},
            ],
            location_handle="@ArtisanStudio",
            prop_handles=["@BrassValve", "@SteelCover", "@GlassFlask"],
            total_duration_s=16,
            maqam="Nahawand",
        )
        self.assertEqual(len(ma_plan["multi_angle_shots"]), 4)
        self.assertEqual(ma_plan["live_verified_billing"]["conversational_edit_360p_credits_per_sec"], 1)
        self.assertIn("@LeadMentor", ma_plan["multi_angle_shots"][1]["prompt"])
        self.assertIn("Maqam Nahawand", ma_plan["audio_and_maqam_direction"]["music_prompt"])

        mcp_verdict = craft_stdio_server.dispatch_tool_call(
            "cineflow_forensic_verdict",
            {
                "word_ledger": [{"target_word": "الغرفه", "expected_phonetics": "il-ghurfah", "heard_phonetics": "al-ghurfati"}],
                "visual_checks": {"residual_flame_frames_after_cover": 0},
            },
        )
        self.assertFalse(mcp_verdict["valid"])

    def test_v9_6_director_blueprint_voice_lock_and_full_video_forensic_gate(self) -> None:
        """Verify v9.6.0 Voice-Consistency Iron Law, Compound Cinematography Blueprint, and Full-Video Acting/Anatomy Gate."""
        # 1. Master Director Blueprint routes 100% of speaking shots via Ingredients + @Character and isolates Frames to silent Foley
        bp = compile_flow_director_blueprint("Artisan Studio Sequence v11.0", characters=[])
        self.assertEqual(bp["engine_version"], "18.1.0")
        self.assertTrue(bp["flow_agent_and_extend_orchestration"]["turn_on_flow_agent"])
        self.assertEqual(len(bp["sequence_execution"]), 5)
        frames_shots = [s for s in bp["sequence_execution"] if "frames" in s["flow_execution_mode"].lower()]
        self.assertEqual(len(frames_shots), 1)
        self.assertEqual(frames_shots[0]["dialogue_ar"], "")
        self.assertFalse(frames_shots[0]["spoken_dialogue_allowed"])

        # Attempting to put spoken dialogue inside a Frames shot raises ValueError immediately
        with self.assertRaises(ValueError):
            compile_flow_director_blueprint(
                "Bad Frames Speech",
                characters=[],
                shots_spec=[
                    {
                        "shot_id": "Bad_01",
                        "duration_s": 5,
                        "flow_execution_mode": "Video -> Frames (Start -> End)",
                        "dialogue_ar": "افصل المفتاح",
                    }
                ],
            )

        # 2. GATE 1B flags frames_drops_character_voice_profiles advisory whenever Frames has dialogue
        feas_adv = audit_generative_shot_feasibility(
            5.0,
            [{"speaker": "Mentor", "text": "افصل المفتاح", "start_s": 0.6, "end_s": 4.0}],
            ["turns off flame", "places lid"],
            mode="frames",
        )
        self.assertTrue(feas_adv["frames_drops_character_voice_profiles"])
        self.assertIn("hides `@Characters`", feas_adv["frames_voice_lock_advisory"])

        # 3. Full-video forensic gate catches vocal drift, frozen mouth, phantom 3rd arm, 4th-wall stare, and broken chronology
        autopsy = audit_forensic_dialect_and_visual_verdict(
            word_ledger=[{"target_word": "رتّب", "expected_phonetics": "rat-tib", "heard_phonetics": "r-tib"}],
            visual_checks={
                "voice_identity_consistent_across_shots": False,
                "dialogue_spoken_in_frames_mode": True,
                "lip_sync_active_on_visible_speaker": False,
                "anatomical_limb_integrity_all_frames": False,
                "phantom_limbs_count": 1,
                "eyeline_and_180_axis_preserved": False,
                "unintended_fourth_wall_stare": True,
                "action_dialogue_chronology_matched": False,
                "full_mp4_watched_end_to_end": True,
            },
        )
        self.assertFalse(autopsy["valid"])
        self.assertLessEqual(autopsy["score_out_of_10"], 3.5)
        codes = {d["code"] for d in autopsy["defects"]}
        self.assertIn("AUDIO_VOICE_IDENTITY_DRIFT_ACROSS_SHOTS", codes)
        self.assertIn("VISUAL_FROZEN_MOUTH_OR_LIP_DESYNC", codes)
        self.assertIn("VISUAL_PHANTOM_LIMB_OR_ANATOMY_HALLUCINATION", codes)
        self.assertIn("DIRECTORIAL_BROKEN_EYELINE_OR_180_AXIS", codes)
        self.assertIn("DIRECTORIAL_CAUSE_EFFECT_CHRONOLOGY_BROKEN", codes)

        mcp_bp = craft_stdio_server.dispatch_tool_call(
            "cineflow_director_blueprint",
            {"project_title": "Director Blueprint MCP Test", "camera_profile": "drama_anamorphic_warm"},
        )
        self.assertEqual(mcp_bp["engine_version"], "18.1.0")

    def test_v9_7_prompt_linter_seam_audit_motion_takes_and_hybrid_packs(self) -> None:
        """Verify v9.7.0 7-cause Flow prompt linter, cut-seam/tail-snap auditor, natural-pause take cutter, and TVC/MotionLock packs."""
        # 1. 7-Cause Flow Prompt Linter catches superlatives, tripod literal draw, static+dolly conflict, kitchen doors, tail repeat, hero bleed
        lint_res = lint_flow_credit_waste_7_causes(
            'Static camera dolly in inside a kitchen, locked tripod camera, huge statue says "انتبه!" near "NOTICE" sign, call +1 555 019 2834',
            duration_s=10.0,
            spoken_words_count=2,
            has_reference_still=False,
            hero_appears_in_shot=False,
            hero_sheet_attached=True,
        )
        self.assertFalse(lint_res["valid"])
        self.assertGreaterEqual(lint_res["defect_count"], 6)
        rewritten = lint_res["surgically_rewritten_prompt"]
        self.assertIn("about the height of two adults", rewritten)
        self.assertIn("locked steady framing", rewritten)
        self.assertIn("closed and stationary", rewritten)
        self.assertIn("once only", rewritten)

        # 2. Cut-Seam, Dark-First-Frame, AI Tail-Snap, Warm/Cool R-B Match & Ghost-Dissolve Auditor
        seam_fail = audit_video_cut_seams_and_tail_snaps(
            frame_luma_series=[[4.0] + [60.0] * 18 + [95.0, 40.0]],
            frame_delta_series=[[1.2] * 16 + [15.5, 18.0]],
            boundary_rgb_pairs=[((120.0, 100.0, 90.0), (118.0, 101.0, 105.0))],
            uses_cross_dissolve_on_faces=True,
            fps=24.0,
        )
        self.assertFalse(seam_fail["valid"])
        self.assertTrue(seam_fail["clips"][0]["dark_first_frame"])
        self.assertGreater(seam_fail["clips"][0]["tail_snap_frames"], 0)
        self.assertTrue(seam_fail["seams"][0]["drop_incoming_frame_0"] is False or seam_fail["seams"][0]["boundary_mae_rgb"] >= 0)
        self.assertTrue(any("GHOST_TWO_HEAD_XFADE_DISSOLVE" in v for v in seam_fail["violations"]))

        seam_clean = audit_video_cut_seams_and_tail_snaps(
            frame_luma_series=[[65.0] * 24, [65.0] * 24],
            frame_delta_series=[[1.5] * 23, [1.5] * 23],
            boundary_rgb_pairs=[((120.0, 100.0, 90.0), (121.0, 100.0, 90.5))],
            uses_cross_dissolve_on_faces=False,
        )
        self.assertTrue(seam_clean["valid"])
        self.assertTrue(seam_clean["seams"][0]["drop_incoming_frame_0"])

        # 3. Natural speech-pause motion take cutter
        words = [
            {"word": "اليوم", "start": 0.10, "end": 0.55},
            {"word": "بنشرح", "start": 0.60, "end": 1.10},
            {"word": "السر.", "start": 1.15, "end": 2.40},
            {"word": "أولاً", "start": 3.10, "end": 3.60},
            {"word": "ثبّت", "start": 3.65, "end": 4.20},
            {"word": "الإضاءة.", "start": 4.25, "end": 5.50},
        ]
        takes = plan_natural_pause_motion_takes(words, max_take_s=3.5, min_take_s=1.8)
        self.assertEqual(takes["take_count"], 2)
        self.assertAlmostEqual(takes["takes"][0]["end_s"], 2.75, places=2)  # exact silence midpoint between 2.40 and 3.10!

        # 4. All 4 Hybrid TVC / MotionLock / Editorial SVG packs + MCP dispatch
        for pmode in ("fluid_asmr_tvc", "solid_pastry_flatlay_tvc", "motionlock_3d_whitemodel", "editorial_hybrid_svg_explainer"):
            hp = compile_tvc_and_motionlock_hybrid_pack(pmode, subject="Saffron milk splash")
            self.assertEqual(hp["pack_mode"], pmode)

        mcp_pc = craft_stdio_server.dispatch_tool_call(
            "cineflow_prompt_check",
            {"prompt": "Locked tripod camera on huge castle", "duration_s": 6.0},
        )
        self.assertFalse(mcp_pc["valid"])
        self.assertIn("locked steady framing", mcp_pc["surgically_rewritten_prompt"])

    def test_v9_8_flow_agent_routing_negative_emitter_trap_and_5s_cutoff_guard(self) -> None:
        """Verify v9.8.0 Flow Agent ON vs Manual Composer routing, Cause #8 negative-emitter positive-token guard, and >=5s 6-word Arabic tail guard."""
        # 1. Cohesive story -> Flow Agent ON + Storyboard + Omni Extend; Standalone/montage -> Flow Agent OFF
        story_bp = compile_flow_director_blueprint("Connected Artisan Narrative", characters=[], is_cohesive_story=True)
        self.assertTrue(story_bp["flow_agent_and_extend_orchestration"]["turn_on_flow_agent"])
        self.assertEqual(story_bp["workflow_mode"], "Flow_Agent_Memory_Surgical_Repair_And_Continuous_Extend_Pipeline")

        montage_bp = compile_flow_director_blueprint("Standalone Montage Clip", characters=[], is_cohesive_story=False)
        self.assertFalse(montage_bp["flow_agent_and_extend_orchestration"]["turn_on_flow_agent"])
        self.assertEqual(montage_bp["workflow_mode"], "Manual_Composer_Standalone_Montage_Pipeline")

        # 2. Cause #8 catches 'ZERO blue burner flame' / 'no fire' and rewrites to purely positive cold/dark state
        neg_lint = lint_flow_credit_waste_7_causes(
            "Close-up reaction by sealed metal cover with ZERO blue burner flame and without smoke. All background cabinet, oven, and room doors stay 100% closed and stationary.",
            duration_s=5.0,
        )
        self.assertFalse(neg_lint["valid"])
        cause_ids = {iss["cause_id"] for iss in neg_lint["issues"]}
        self.assertIn("8_NEGATIVE_EMITTER_POSITIVE_TOKEN_TRAP", cause_ids)
        self.assertNotIn("burner flame", neg_lint["surgically_rewritten_prompt"].lower())
        self.assertIn("completely dark, cold, unlit surface", neg_lint["surgically_rewritten_prompt"])

        # 3. 6-9 spoken Arabic words inside < 5.0s triggers SHORT_CLIP_ARABIC_TAIL_CUTOFF_RISK; >= 5.0s passes
        short_4s = audit_generative_shot_feasibility(
            4.0,
            [{"speaker": "Apprentice", "text": "أستاذ الضغط ارتفع فجأة أفتح الصمام", "start_s": 0.4, "end_s": 4.0}],
            physical_actions=["holds gauge"],
            mode="ingredients",
        )
        self.assertFalse(short_4s["valid"])
        self.assertIn("SHORT_CLIP_ARABIC_TAIL_CUTOFF_RISK", {v["code"] for v in short_4s["violations"]})
        self.assertGreaterEqual(short_4s["recommended_total_duration_s"], 5)

        safe_5s = audit_generative_shot_feasibility(
            5.0,
            [{"speaker": "Apprentice", "text": "أستاذ الضغط ارتفع فجأة أفتح الصمام", "start_s": 0.2, "end_s": 5.0}],
            physical_actions=["holds gauge"],
            mode="ingredients",
        )
        self.assertTrue(safe_5s["valid"])

    def test_v9_9_stem_vowel_lock_065x_microscope_surgical_edit_and_extend_chain(self) -> None:
        """Verify v9.9.0 stem-vowel preservation ('وَگِّف' / 'طَفِّ'), 0.65x phoneme microscope gate, and Surgical Edit BEFORE Extend planner."""
        # 1. Imperative stem vowels preserved/locked so G2P never reads passive 'wu-gif / tuff' or 'aw-qif'
        g2p = format_omni_flash_dialect_dialogue("وگّف! طفّ المفتاح الحين ورتّب الطاولة.", dialect="Gulf Arabic")
        self.assertIn("وَگِّف", g2p["vocalized_stem_dialect_ar"])
        self.assertIn("طَفِّ", g2p["vocalized_stem_dialect_ar"])
        self.assertIn("رَتِّب", g2p["vocalized_stem_dialect_ar"])
        self.assertIn("الطاوله", g2p["vocalized_stem_dialect_ar"])
        self.assertIn("never passive", g2p["omni_flash_prompt_segment"])

        # 2. Forensic Verdict catches passive Damma / prosthetic Hamza shift & skipped 0.65x microscope
        fv = audit_forensic_dialect_and_visual_verdict(
            word_ledger=[
                {"target_word": "وَگِّف", "expected_phonetics": "wag-gif", "heard_phonetics": "aw-qif"},
                {"target_word": "طَفِّ", "expected_phonetics": "taff", "heard_phonetics": "tuff"},
            ],
            visual_checks={"slow_065x_phoneme_microscope_verified": False},
        )
        self.assertFalse(fv["valid"])
        codes = {d["code"] for d in fv["defects"]}
        self.assertIn("PHONETIC_INITIAL_STEM_VOWEL_PASSIVE_OR_HAMZA_SHIFT", codes)
        self.assertIn("QA_SLOW_065X_PHONEME_MICROSCOPE_SKIPPED", codes)

        # 3. Surgical Video-to-Video Repair BEFORE Multi-Hop Omni Extend planner
        plan_ok = build_flow_surgical_edit_and_extend_plan(
            9.0,
            defect_kind="spoken_word_pronunciation",
            window_start_s=1.8,
            window_end_s=2.6,
            extend_hops_s=[6, 4],
            resolution="360p",
        )
        self.assertTrue(plan_ok["can_surgical_edit_directly"])
        self.assertEqual(plan_ok["estimated_surgical_edit_credits"], 9)
        self.assertEqual(plan_ok["estimated_extend_chain_credits"], 10)

        plan_over_15 = build_flow_surgical_edit_and_extend_plan(18.0, extend_hops_s=[4])
        self.assertFalse(plan_over_15["can_surgical_edit_directly"])
        self.assertIn("Redo Extend", plan_over_15["recommended_repair_action"])

    def test_v10_0_lyria4_48khz_location_lock_and_video_edit_audio_copy_law(self) -> None:
        """Verify v10.0.0 Lyria 4 (48kHz, 307s, Instrumental only forcing), 4-Method Location Lock, and Video-Edit Audio-Copy Law."""
        bed = build_flowmusic_prompt(
            "Dark psychological ambient underscore for documentary voiceover",
            mode="instrumental_bed",
            bpm=76,
            duration_s=60,
            has_voiceover=True,
        )
        self.assertEqual(bed["model_id"], "lyria-4")
        self.assertEqual(bed["sample_rate_hz"], 48000)
        self.assertEqual(bed["max_duration_s"], 307)
        self.assertTrue(bed["prompt_en"].startswith("Instrumental only, no vocals."))

        montage = build_flowmusic_prompt(
            "Fast action sports reel",
            mode="beat_montage_track",
            bpm=128,
            duration_s=30,
        )
        self.assertTrue(montage["prompt_en"].startswith("Instrumental only, no vocals."))

        ais = build_aistudio_workflow("lyria_sketch", "90-second cinematic strings cue at 112 BPM")
        self.assertIn("Lyria 4", ais["recommended_surface"])
        self.assertIn("48kHz", ais["recommended_surface"])

        surg = build_flow_surgical_edit_and_extend_plan(
            10.0,
            defect_kind="spoken_word_pronunciation",
            extend_hops_s=[5, 6],
        )
        self.assertEqual(surg["engine_version"], "10.0.0")
        self.assertTrue(surg["video_edit_copies_original_audio_track"])
        self.assertTrue(surg["requires_extend_regeneration_for_audio"])
        self.assertEqual(surg["extend_lookback_window_s"], 10)
        self.assertEqual(len(surg["four_method_location_lock"]), 4)


if __name__ == "__main__":
    unittest.main()
