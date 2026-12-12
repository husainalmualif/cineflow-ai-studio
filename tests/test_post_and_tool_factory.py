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
sys.path.insert(0, str(ROOT_DIR / "scripts"))
sys.path.insert(0, str(ROOT_DIR / "mcp"))

from arabic_helpers import (  # noqa: E402
    compile_multi_platform_tool_payload,
    compute_behind_head_kashida_gap,
    isolate_bidi_number_ranges,
    patch_ruqaa_taa_marbuta_zwj,
    resolve_slash_macros,
)
from cineflow_compiler import compile_cineflow_blueprint  # noqa: E402
from craft_stdio_server import TOOL_DEFINITIONS as CRAFT_MCP_TOOLS, handle_jsonrpc_message  # noqa: E402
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
    audit_mobile_caption_styling,
    build_speech_ducking_envelope,
    generate_viral_hooks_and_outliers_plan,
    humanize_script_check,
    plan_depth_composited_reel_or_mv,
    plan_energy_matched_beat_edl,
    run_specialist_craft_council,
    select_arabic_font_pairing,
)
from studio_config import (  # noqa: E402
    AUTONOMOUS_16_PIPELINES,
    ECOSYSTEM_EXTENDED_TOOLS_REGISTRY,
    EXTERNAL_MCP_SERVERS_ECOSYSTEM,
    FLOWMUSIC_APP_URL,
    GOOGLE_AI_STUDIO_URL,
    GOOGLE_FLOW_STUDIO_URL,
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
            self.assertEqual(set(all_bundles.keys()), {"capcut", "fcpxml", "edl", "davinci_resolve", "after_effects", "blender"})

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
        self.assertEqual(STUDIO_VERSION, "9.3.0")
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
        self.assertEqual(len(INSTALLED_PLUGIN_ECOSYSTEM_MAP), 10)
        self.assertEqual(len(EXTERNAL_MCP_SERVERS_ECOSYSTEM), 5)
        self.assertIn("flowmusic_app", ECOSYSTEM_EXTENDED_TOOLS_REGISTRY)
        self.assertIn("google_ai_studio", ECOSYSTEM_EXTENDED_TOOLS_REGISTRY)

        # 1. Pipeline routes 15 & 16
        r15 = select_pipeline_route("Entertainment Videos", "Live-Action", "Music Videos", "flowmusic")
        r16 = select_pipeline_route("Explainer Videos", "Live-Action", "Commercial Promo", "aistudio")
        self.assertEqual(r15, "route_15_flowmusic_song_and_score")
        self.assertEqual(r16, "route_16_aistudio_voiceover_and_multimodal_studio")

        # 2. Flow Music (flowmusic.app) soundtrack & custom song compiler
        fm_bed = build_flowmusic_prompt(
            "إعلان عطر بحريني فاخر",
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
            dialect="Bahraini / Gulf",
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

    def test_v9_2_depth_reels_font_vault_and_craft_mcp_server(self) -> None:
        """Verify v9.2.0 20-font Arabic pairing matrix, Depth Reels/Song2MV/Huashu planners,
        10-plugin ecosystem routing, and zero-dependency CineFlow Craft Stdio MCP server."""
        # 1. All 5 Arabic 20-Font Vault pairing presets
        p_bh = select_arabic_font_pairing("ريل تراثي بحريني عن الخيل")
        self.assertEqual(p_bh["selected_preset"], "national_khaleeji_heritage")
        self.assertEqual(p_bh["pairing"]["headline_font"], "Tasees")

        p_vox = select_arabic_font_pairing("شرح ورق متحرك بأسلوب الدحيح")
        self.assertEqual(p_vox["selected_preset"], "paper_collage_and_aldaheeh")
        self.assertTrue(p_vox["pairing"]["requires_ruqaa_zwj_guard"])

        p_poem = select_arabic_font_pairing("قصيدة شعر مشكولة بالحركات")
        self.assertEqual(p_poem["selected_preset"], "poetic_majlis_and_calligraphy")

        p_ad = select_arabic_font_pairing("إعلان إطلاق منتج تقني")
        self.assertEqual(p_ad["selected_preset"], "modern_commercial_launch")

        p_hook = select_arabic_font_pairing("هوك سريع")
        self.assertEqual(p_hook["selected_preset"], "viral_hook_reel")
        self.assertEqual(p_hook["pairing"]["headline_font"], "TS Zunburk VF")

        # 2. All 7 Depth Reel / Song2MV / Huashu modes
        for mode in (
            "orbit_reel_3d",
            "behind_the_person",
            "shape_shift_match_cut",
            "trial_reels_3x",
            "ranking_list_tier",
            "song2mv_code_mv",
            "huashu_launch_film",
        ):
            plan = plan_depth_composited_reel_or_mv(mode, duration_s=30.0, bpm=110.0, card_count=5)
            self.assertEqual(plan["mode"], mode)

        # 3. 10-Plugin ecosystem router delegates to new plugins & exposes MCP ecosystem
        routed_v92 = route_to_installed_plugin(
            "ريل عربي بأسلوب orbit خلف المتحدث مع خطوط تراثية وفيديو كليب song2mv وإطلاق huashu ومشروع capcut"
        )
        delegated_names = {item["plugin"] for item in routed_v92["delegated_plugins"]}
        self.assertIn("arabic-creator-motion", delegated_names)
        self.assertIn("claude-editing-reels", delegated_names)
        self.assertIn("openmotion-huashu", delegated_names)
        self.assertIn("beat-sync-suite", delegated_names)
        self.assertIn("capcut-drafts", routed_v92["mcp_servers_ecosystem"])
        self.assertIn("capcut-pro-api", routed_v92["mcp_servers_ecosystem"])
        self.assertIn("cineflow-craft-mcp", routed_v92["mcp_servers_ecosystem"])

        # 4. Zero-dependency Stdio MCP server (`mcp/craft_stdio_server.py`) JSON-RPC 2.0 protocol
        self.assertEqual(len(CRAFT_MCP_TOOLS), 12)
        init_resp = handle_jsonrpc_message(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}
        )
        self.assertIsNotNone(init_resp)
        assert init_resp is not None
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "cineflow-craft-mcp")
        self.assertEqual(init_resp["result"]["serverInfo"]["version"], "9.3.0")

        self.assertIsNone(handle_jsonrpc_message({"jsonrpc": "2.0", "method": "notifications/initialized"}))

        list_resp = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        assert list_resp is not None
        self.assertEqual(len(list_resp["result"]["tools"]), 12)

        call_font = handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "cineflow_font_pairing", "arguments": {"brief": "ريل بحريني تراثي"}},
            }
        )
        assert call_font is not None
        self.assertFalse(call_font["result"]["isError"])
        self.assertIn("national_khaleeji_heritage", call_font["result"]["content"][0]["text"])

        with tempfile.TemporaryDirectory() as td:
            cc_call = handle_jsonrpc_message(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "cineflow_export_capcut_draft",
                        "arguments": {"package": self.pkg, "output_dir": str(Path(td) / "cc_draft")},
                    },
                }
            )
            assert cc_call is not None
            self.assertFalse(cc_call["result"]["isError"])
            self.assertTrue((Path(td) / "cc_draft" / "draft_content.json").is_file())

        bad_tool = handle_jsonrpc_message(
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "nonexistent_tool", "arguments": {}}}
        )
        assert bad_tool is not None
        self.assertTrue(bad_tool["result"]["isError"])

        # 5. CLI smoke tests for v9.2.0 & v9.3.0 subcommands
        for cli_args in (
            ["font-pairing", "ريل تراثي بحريني"],
            ["depth-reel-plan", "--mode", "orbit_reel_3d", "--duration", "30", "--bpm", "110"],
            ["google-flow-plan", "35mm f/1.4 FPV archway portal into Manama skyline, no text", "--mode", "flow-text-to-video", "--aspect-ratio", "9:16"],
        ):
            with self.assertRaises(SystemExit) as cm_v92:
                lint_main(cli_args)
            self.assertEqual(cm_v92.exception.code, 0)

        # 6. Google Flow (https://flow.google.com/) Video & 0-Credit Image Generation Planner + MCP tool
        gf_vid = build_google_flow_generation_plan(
            "35mm f/1.4 FPV archway flythrough into Manama skyline, Kodak Vision3 500T, no text",
            mode="flow-text-to-video",
            model="omni-flash",
            aspect_ratio="9:16",
            duration_s=5,
        )
        self.assertEqual(gf_vid["platform_url"], GOOGLE_FLOW_STUDIO_URL)
        self.assertFalse(gf_vid["is_image_plate"])
        self.assertEqual(gf_vid["estimated_flow_credits"], 5)
        self.assertNotIn("35mm", gf_vid["sanitized_prompt"].lower())
        self.assertEqual(gf_vid["flow_connector_mcp_call"]["server"], "flow-connector")

        gf_img = build_google_flow_generation_plan(
            "Extreme macro luminous Bahraini pearl inside oyster shell underwater",
            mode="flow-text-to-image",
            model="nano-banana-pro",
            aspect_ratio="9:16",
        )
        self.assertTrue(gf_img["is_image_plate"])
        self.assertEqual(gf_img["estimated_flow_credits"], 0)

        routed_flow = route_to_installed_plugin("مونتاج ريل مع توليد مقاطع فيديو وصور من flow.google.com وموسيقى وتعليق صوتي")
        self.assertTrue(routed_flow["visual_generation_provider"]["enabled"])
        self.assertEqual(routed_flow["visual_generation_provider"]["url"], GOOGLE_FLOW_STUDIO_URL)

        mcp_flow = handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": 9,
                "method": "tools/call",
                "params": {
                    "name": "cineflow_google_flow_plan",
                    "arguments": {"prompt": "Macro Bahraini pearl underwater", "mode": "flow-text-to-image"},
                },
            }
        )
        assert mcp_flow is not None
        self.assertFalse(mcp_flow["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
