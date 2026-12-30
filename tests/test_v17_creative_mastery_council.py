#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive v17.0.0 Creative Mastery Council unit & integration test suite."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
MCP_DIR = REPO_ROOT / "mcp"
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import arabic_helpers  # noqa: E402
import craft_stdio_server  # noqa: E402
import human_storytelling_hookscore_engine as story_eng  # noqa: E402
import kinetic_typography_director as ktd  # noqa: E402
import logo_skeleton_and_art_styles_engine as logo_art  # noqa: E402
import make_srt  # noqa: E402
import motion_grammar_corpus_and_foley_engine as motion_foley  # noqa: E402
import reference_style_and_editor_apprentice as ref_apprentice  # noqa: E402
import story_lighting_sound_director as sound_dir  # noqa: E402
import studio_config  # noqa: E402
import typography_engine  # noqa: E402
import video_design_sheet_engine as ds_eng  # noqa: E402


class TestV17CreativeMasteryCouncil(unittest.TestCase):
    """Verify all v17.0.0 engines, registries, RTL helpers, privacy/Rule-3 guards, CLI & 50 MCP tools."""

    def test_version_and_45_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "21.0.1")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        expected_v17 = {
            "cineflow_reverse_engineer_reference_style",
            "cineflow_learn_editor_style",
            "cineflow_logo_skeleton_and_17styles",
            "cineflow_route_18_art_styles_and_ui_demo",
            "cineflow_human_story_ai_tells_and_threads",
            "cineflow_cold_open_hookscore_and_retention",
            "cineflow_arabic_packaging_and_rtl_motion",
            "cineflow_motion_audit_and_tactile_foley",
        }
        self.assertTrue(expected_v17.issubset(names))

        # Smoke-test JSON-RPC tools/call dispatch across all 8 new MCP tools
        calls = [
            ("cineflow_reverse_engineer_reference_style", {"brief": "Kinetic reel", "duration_s": 12.0}),
            (
                "cineflow_learn_editor_style",
                {
                    "draft_source": [{"clip_id": "c1", "source_in_s": 0.0, "source_out_s": 3.0, "scale": 1.0}],
                    "final_source": [{"clip_id": "c1", "source_in_s": 0.3, "source_out_s": 2.7, "scale": 1.08}],
                },
            ),
            ("cineflow_logo_skeleton_and_17styles", {"style_id": "L08_alpha_broadcast_stinger", "alpha_stinger": True}),
            ("cineflow_route_18_art_styles_and_ui_demo", {"brief": "SaaS app UI demo launch"}),
            (
                "cineflow_human_story_ai_tells_and_threads",
                {"script_text": "لماذا يفشل 73% من المونتاج في أول 3 ثوان؟ شاهد الفرق بعينك الآن."},
            ),
            (
                "cineflow_cold_open_hookscore_and_retention",
                {"hook_text": "ليش 80% من المقاطع تخسر المشاهد في أول 3 ثوان؟ شاهد السبب هنا"},
            ),
            (
                "cineflow_arabic_packaging_and_rtl_motion",
                {"title_text": "كيف تضاعف احتفاظ الريلز 3 مرات بقاعدة واحدة", "thumbnail_text": "سر أول 3 ثوان"},
            ),
            (
                "cineflow_motion_audit_and_tactile_foley",
                {
                    "visual_events": [{"time_s": 1.0, "foley_id": "whoosh_rtl_silk", "priority": 4}],
                    "frame_luma_diffs": [5.2, 6.4, 4.9, 7.1, 5.8],
                    "pcm_samples": [1000, -1200, 4500, -3200],
                },
            ),
        ]
        for idx, (tool_name, tool_args) in enumerate(calls, start=100):
            resp = craft_stdio_server.handle_jsonrpc_message({
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": tool_args},
            })
            self.assertIsNotNone(resp)
            assert resp is not None
            self.assertFalse(resp["result"]["isError"], f"MCP tool {tool_name} returned error: {resp}")

    def test_privacy_scanner_expanded_and_repo_clean(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            leak_file = Path(tmpdir) / "sample.tsx"
            # Assemble blocked tokens dynamically so this test file never self-matches.
            tok_brand = "".join(["stu", "dyai"])
            tok_mac = "/" + "Us" + "ers/" + "".join(["charl", "esdeist"]) + "/proj"
            leak_file.write_text(f"const brand = '{tok_brand}';\nconst p = '{tok_mac}';\n", encoding="utf-8")
            bad_scan = typography_engine.scan_privacy_leaks(tmpdir)
            self.assertFalse(bad_scan["passed"])
            self.assertGreaterEqual(bad_scan["leak_count"], 2)

        repo_scan = typography_engine.scan_privacy_leaks(REPO_ROOT)
        self.assertTrue(repo_scan["passed"], f"Privacy leaks found in repo: {repo_scan['findings']}")
        self.assertEqual(repo_scan["leak_count"], 0)

    def test_rule3_anti_fallback_and_procedural_deprecation(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_out = Path(tmpdir) / "smoke.wav"
            groove = sound_dir.synthesize_procedural_music_groove_wav(wav_out, duration_s=1.5, bpm=120)
            self.assertTrue(groove.get("deprecated_for_production"))
            self.assertIn("Lyria 4", groove.get("rule3_production_mandate", ""))

        bad_audit = motion_foley.audit_trinity_anti_fallback({"music": {"deprecated_for_production": True}, "scene": "LatheGeometry"})
        self.assertFalse(bad_audit["passed"])
        self.assertGreaterEqual(bad_audit["violation_count"], 2)

        good_audit = motion_foley.audit_trinity_anti_fallback({"music": "Flow Music Lyria 4", "visual": "Nano Banana 3"})
        self.assertTrue(good_audit["passed"])

    def test_rule3_no_zero_credit_default_in_skill_manifests(self) -> None:
        """Prevent RULE #3 regression: no skill manifest may push 0-credit procedural defaults or single-project GATE 2 stalls."""
        banned_phrases = (
            "0-credit procedural",
            "0-credit default",
            "0 credits default",
            "at 0 credits by default",
            "render a 0-credit",
            "gate 2 credit locks",
            "gate 2-protected",
            "gate 2 credit approval",
        )
        root_manifest = REPO_ROOT / "SKILL.md" if (REPO_ROOT / "SKILL.md").is_file() else REPO_ROOT / "GUIDE.md"
        manifests = [
            root_manifest,
            REPO_ROOT / "ecosystem" / "academic-project-videos" / "SKILL.template.md",
            REPO_ROOT / "ecosystem" / "audio-to-video-director" / "SKILL.template.md",
            REPO_ROOT / "ecosystem" / "psychological-metaphor-reels" / "SKILL.template.md",
        ]
        for mf in manifests:
            self.assertTrue(mf.is_file(), f"Missing skill manifest: {mf}")
            low = mf.read_text(encoding="utf-8").lower()
            for phrase in banned_phrases:
                self.assertNotIn(phrase, low, f"RULE #3 regression in {mf.name}: found banned phrase '{phrase}'")

    def test_rtl_helpers_kinetic_physics_and_srt_rlm(self) -> None:
        tokens = arabic_helpers.tokenize_rtl_kinetic_words("تجربة AI Studio بدقة 4K 60fps كاملة")
        ltr_islands = [t for t in tokens if t["is_ltr_island"]]
        self.assertEqual(len(ltr_islands), 2)
        self.assertEqual(ltr_islands[0]["text"], "AI Studio")
        self.assertEqual(ltr_islands[0]["html"], '<bdi dir="ltr">AI Studio</bdi>')
        self.assertEqual(ltr_islands[1]["text"], "4K 60fps")

        self.assertEqual(arabic_helpers.normalize_arabic_numerals("رقم ١٢٣ و 45", "western"), "رقم 123 و 45")
        self.assertEqual(arabic_helpers.normalize_arabic_numerals("رقم 123", "arabic_indic"), "رقم ١٢٣")

        self.assertTrue(arabic_helpers.scan_arabic_mojibake("نص عربي سليم تماماً")["passed"])
        self.assertFalse(arabic_helpers.scan_arabic_mojibake("broken \ufffd text Ø§Ù„")["passed"])

        phys = ktd.build_rtl_motion_physics_spec(word_count=5, fps=30)
        self.assertEqual(phys["enter_from_x_px"], 48)
        self.assertEqual(phys["exit_to_x_px"], -48)
        self.assertEqual(phys["progress_bar_transform_origin"], "right center")
        self.assertAlmostEqual(phys["min_hold_s"], 2.6, places=2)

        bad_css = ".title { animation: pulse 2s infinite; clip-path: inset(0 0 0 20%); transform-origin: left center; }"
        css_audit = ktd.audit_rtl_land_and_hold(bad_css, rtl=True)
        self.assertFalse(css_audit["passed"])
        self.assertEqual(css_audit["error_count"], 3)

        pkg = {
            "blocks": [
                {"block_id": "b1", "duration_s": 4.0, "shots": [{"shot_id": "s1", "t_range": "0-4", "dialogue_ar": "مرحباً بكم في الاستوديو!"}]}
            ]
        }
        srt_rlm = make_srt.build_srt_string(pkg, prepend_rlm=True)
        self.assertIn("\u200fمرحباً بكم في الاستوديو!", srt_rlm)

    def test_engine_a_reference_style_editor_apprentice_and_checkpoint(self) -> None:
        bible = ref_apprentice.compile_reference_style_bible(
            None,
            target_format="9:16",
            brief="Fast-cut editorial showcase",
            duration_s=15.0,
            synthetic_cuts_s=[1.8, 3.6, 5.4, 7.2, 9.5, 11.4, 13.2],
            synthetic_rgb_samples=[(10, 14, 22)] * 12 + [(28, 34, 48)] * 6 + [(245, 158, 11)] * 3,
        )
        self.assertTrue(bible["ip_do_not_copy_firewall"]["enforced"])
        self.assertEqual(len(bible["motion_6_vocabulary"]), 6)
        self.assertTrue(bible["reference_style_dna"]["stage3_design_sheet_compatible"])

        draft_xml = """<xmeml version="4"><sequence><media><video><track>
            <clipitem><name>shot_a</name><rate><timebase>30</timebase></rate><in>0</in><out>90</out><start>0</start><end>90</end></clipitem>
            <clipitem><name>shot_b</name><rate><timebase>30</timebase></rate><in>0</in><out>90</out><start>90</start><end>180</end></clipitem>
        </track></video></media></sequence></xmeml>"""
        final_xml = """<xmeml version="4"><sequence><media><video><track>
            <clipitem><name>shot_a</name><rate><timebase>30</timebase></rate><in>9</in><out>75</out><start>0</start><end>66</end>
            <filter><effect><parameter><name>Scale</name><value>110</value></parameter></effect></filter></clipitem>
        </track></video></media></sequence></xmeml>"""
        taste = ref_apprentice.learn_editor_taste_profile(draft_xml, final_xml)
        self.assertEqual(taste["sessions_learned"], 1)
        self.assertGreater(taste["learned_rules"]["default_head_trim_s"], 0.2)
        self.assertGreaterEqual(taste["learned_rules"]["punch_in_zoom_scale"], 1.09)
        self.assertLessEqual(len(taste["apprentice_why_questions"]), 5)

        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError):
                ref_apprentice.save_atomic_stage_checkpoint(tmpdir, "4_Post_Production", {"ok": True}, design_sheet_locked=False)
            saved = ref_apprentice.save_atomic_stage_checkpoint(tmpdir, "4_Post_Production", {"ok": True}, design_sheet_locked=True)
            self.assertTrue(Path(saved["saved_path"]).is_file())
            loaded = ref_apprentice.load_stage_checkpoint(tmpdir)
            self.assertTrue(loaded["exists"])
            self.assertTrue(loaded["design_sheet_locked"])

        # Verify Stage-3 Design Sheet accepts v17 extensions cleanly
        ds_res = ds_eng.compile_living_video_design_sheet(
            brief="Editorial launch showcase",
            render_style_frames=False,
            reference_style_dna=bible["reference_style_dna"],
            art_style_id="oled_keynote_precision",
            editor_taste_profile=taste,
        )
        self.assertIn("v17_creative_craft_extensions", ds_res["design_sheet"])
        self.assertTrue(ds_res["design_sheet"]["v17_creative_craft_extensions"]["editor_taste_profile_applied"])

    def test_engine_b_logo_skeleton_17styles_18art_and_route20(self) -> None:
        val = logo_art.validate_logo_and_art_registries()
        self.assertTrue(val["valid"], str(val["errors"]))
        self.assertEqual(val["logo_style_count"], 17)
        self.assertEqual(val["nb3_mockup_count"], 6)
        self.assertEqual(val["art_style_count"], 18)

        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100">'
            '<path d="M180 60 L130 60 L100 35 L40 60" />'
            '<circle cx="155" cy="25" r="3" />'
            "</svg>"
        )
        skel = logo_art.extract_arabic_logo_skeleton(svg, grid_size=40)
        self.assertGreater(skel["skeleton_pixel_count"], 0)
        self.assertGreaterEqual(skel["stroke_count"], 1)
        self.assertEqual(skel["algorithm"], "zhang_suen_thinning_plus_rtl_dijkstra")

        plan = logo_art.plan_logo_animation_17styles(svg, style_id="L08_alpha_broadcast_stinger", alpha_stinger=True)
        self.assertEqual(plan["selected_style"]["code"], "L08")
        self.assertIsNotNone(plan["alpha_stinger_spec"])
        self.assertEqual(len(plan["nb3_brand_mockups_6"]), 6)

        art_route = logo_art.route_18_visual_art_styles(
            "SaaS mobile app dashboard demo launch",
            art_style_id="auto",
            target_format="16:9",
            real_ui_captures=[{"label": "home", "device_scale_factor": 2.0, "is_real_ui": True}],
        )
        self.assertTrue(art_route["route_20_activated"])
        self.assertEqual(art_route["route_20_saas_app_demo"]["order_of_truth_tier"], "tier1_verified_real_2x_ui_capture")
        self.assertEqual(art_route["route_20_saas_app_demo"]["cursor_physics"]["arrival_to_dwell_ratio"], "1:2")

    def test_engine_c_storytelling_threads_hookscore_and_packaging(self) -> None:
        ai_slop = (
            "في عالم يتسارع اليوم، هذا التطبيق ليس مجرد أداة بل نقلة نوعية! "
            "بلا تعقيد. بلا تأخير. بلا مجهود. "
            "والسؤال هنا: هل يفتح آفاقاً جديدة؟ It's not just software, it's a game-changer."
        )
        ai_res = story_eng.lint_ai_tells_bilingual(ai_slop)
        self.assertGreaterEqual(ai_res["ai_tell_score"], 45)
        self.assertTrue(ai_res["rewrite_over_patch"])

        human_script = "ليش 73% من المشاهدين يغلقون الفيديو قبل الثانية الرابعة؟ اسمع صوت القطع الأول وشوف حركة الكاميرا بعينك."
        clean_res = story_eng.lint_ai_tells_bilingual(human_script)
        self.assertTrue(clean_res["passed"])
        self.assertFalse(clean_res["rewrite_over_patch"])

        sucks = story_eng.evaluate_sucks_framework(human_script)
        self.assertGreaterEqual(sucks["sucks_total_score"], 70)

        sticky = story_eng.score_and_plan_sticky_sentences(human_script)
        self.assertIn("concrete_number_anchor", sticky["detected_devices"])

        docs = [
            {"source_id": "interview_1", "text": "القهوة المحمصة على نار هادئة 14 دقيقة تعطي رائحة هيل واضحة في السوق القديم صباحاً."},
            {"source_id": "interview_2", "text": "في السوق القديم صباحاً يتجمع الحرفيون حول القهوة المحمصة برائحة هيل طازجة بعد 14 دقيقة."},
            {"source_id": "field_note_3", "text": "لاحظنا 14 دقيقة تحميص للقهوة والهيل داخل السوق القديم قبل فتح الأبواب للزوار."},
        ]
        threads = story_eng.discover_invisible_threads(docs, chunk_words=60, min_sources=2)
        self.assertGreaterEqual(threads["thread_count"], 1)
        self.assertGreaterEqual(threads["invisible_threads"][0]["source_count"], 2)

        cold = story_eng.mine_cold_open_candidates([
            {"start_s": 0.0, "end_s": 4.0, "text": "السلام عليكم أهلاً بكم في حلقة جديدة اليوم"},
            {"start_s": 18.0, "end_s": 21.5, "text": "فجأة توقفت الكاميرا قبل 3 ثوان من العرض وشاهدنا السر الحقيقي!"},
        ])
        self.assertEqual(cold["ranked_candidates"][0]["start_s"], 18.0)
        self.assertEqual(cold["top_cold_open"], cold["ranked_candidates"][0])

        hook = story_eng.score_hook_bilingual("ليش 80% من المقاطع تفقد المشاهد في أول 3 ثوان؟ شوف السر بعينك")
        self.assertTrue(hook["passed"])

        deadair = story_eng.build_surgical_deadair_edl([
            {"word": "شوف", "start_s": 0.0, "end_s": 0.3},
            {"word": "شوف", "start_s": 0.35, "end_s": 0.6},
            {"word": "الفرق", "start_s": 1.8, "end_s": 2.2},
        ])
        self.assertEqual(len(deadair["deadair_cuts"]), 1)
        self.assertGreater(deadair["total_time_saved_s"], 0.8)
        self.assertEqual(deadair["flagged_repeats_and_fillers"][0]["kind"], "stuttered_repeat")

        pair = story_eng.score_arabic_title_thumbnail_pair("كيف تضاعف احتفاظ الريلز 3 مرات بقاعدة واحدة", "سر أول 3 ثوان")
        self.assertTrue(pair["passed"])
        self.assertGreaterEqual(pair["total_score_20"], 16)

        handoff = story_eng.validate_studio_department_handoff(
            "art_design_sheet",
            "production",
            {"design_sheet_locked": True, "style_frames_4": ["1", "2", "3", "4"], "palette_60_30_10": {"primary_60": "#090B10"}},
        )
        self.assertTrue(handoff["passed"])

    def test_engine_d_motion_grammar_peak_foley_and_craft_audit(self) -> None:
        reg_val = motion_foley.validate_motion_and_foley_registries()
        self.assertTrue(reg_val["valid"])
        self.assertEqual(reg_val["choreography_count"], 12)
        self.assertEqual(reg_val["template_count"], 22)
        self.assertEqual(reg_val["foley_event_count"], 42)

        contract = motion_foley.compile_motion_grammar_contract("whole_word_arabic_kinetic", template_id="cf_explainer_reel")
        self.assertTrue(contract["lut_white_parity"]["parity_passed"])
        self.assertTrue(contract["pre_render_advise"]["passed"])

        foley = motion_foley.compile_peak_aligned_foley_cues(
            [
                {"time_s": 1.0, "foley_id": "whoosh_rtl_silk", "priority": 4},
                {"time_s": 1.02, "foley_id": "ui_crisp_pop", "priority": 3},  # Suppressed by MIN_GAP_FRAMES=3
                {"time_s": 3.0, "foley_id": "sub_lock_thud", "priority": 5},
            ],
            density_profile="balanced",
            fps=30,
            rtl=True,
        )
        self.assertEqual(foley["scheduled_count"], 2)
        self.assertEqual(foley["suppressed_count"], 1)
        # whoosh_rtl_silk peak_ms=85 -> 1.0 - 0.085 = 0.915s
        self.assertAlmostEqual(foley["cues"][0]["audio_start_s"], 0.915, places=3)

        asr = motion_foley.verify_pre_microscope_asr_roundtrip("أهلاً بكم في العرض المباشر اليوم", "اهلا بكم في العرض المباشر اليوم")
        self.assertTrue(asr["passed"])
        self.assertGreaterEqual(asr["similarity_ratio"], 0.95)

        pcm_bad = motion_foley.audit_post_encode_mp4_pcm(pcm_samples=[100, 32767, -200])
        self.assertFalse(pcm_bad["passed"])
        self.assertEqual(pcm_bad["clipped_sample_count"], 1)

        craft_bad = motion_foley.audit_rendered_motion_and_craft(
            frame_luma_diffs=[0.05] * 80 + [55.0, 0.1],  # freeze > 2.2s + 1-frame flash
            pcm_samples=[100, 32767],
            fps=30,
        )
        self.assertFalse(craft_bad["passed"])
        codes = {b["code"] for b in craft_bad["craft_gate"]["p0_blockers"]}
        self.assertIn("MOTION_DEAD_FREEZE_HOLD", codes)
        self.assertIn("AUDIO_POST_ENCODE_PCM_CLIPPING", codes)

        craft_good = motion_foley.audit_rendered_motion_and_craft(
            frame_luma_diffs=[4.5, 5.1, 6.2, 4.9, 5.3, 6.0],
            pcm_samples=[500, -1200, 2400, -1800],
            ad_copy={"primary_text": "اكتشف سر المونتاج السريع في 30 ثانية", "headline": "مونتاج سينمائي ذكي", "description": "جرّب الآن"},
            fps=30,
        )
        self.assertTrue(craft_good["passed"])
        self.assertEqual(len(craft_good["craft_gate"]["receipt_sha256"]), 64)

    def test_v17_eight_cli_subcommands(self) -> None:
        py_exe = sys.executable
        lint_py = str(SCRIPTS_DIR / "lint_package.py")
        commands = [
            [py_exe, lint_py, "reverse-style", "--format", "9:16", "--brief", "Test editorial reel"],
            [py_exe, lint_py, "learn-editor-style", "--mode", "diff-handoff"],
            [py_exe, lint_py, "logo-animate-plan", "--style", "L02_arabic_calligraphic_handwriting", "--alpha"],
            [py_exe, lint_py, "art-style-route", "--brief", "SaaS app demo launch", "--art-style", "oled_keynote_precision"],
            [py_exe, lint_py, "human-story-audit", "--script", "ليش 73% من الفيديوهات تفشل في أول 3 ثوان؟ شاهد بعينك."],
            [py_exe, lint_py, "retention-hook-audit", "--hook", "ليش 80% من المقاطع تفقد المشاهد في أول 3 ثوان؟", "--title", "كيف تضاعف الاحتفاظ 3 مرات", "--thumb-text", "سر أول 3 ثوان"],
            [py_exe, lint_py, "foley-and-choreography", "--template", "cf_explainer_reel", "--choreography", "whole_word_arabic_kinetic"],
            [py_exe, lint_py, "motion-craft-audit"],
        ]
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        for cmd in commands:
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, check=False)
            self.assertEqual(proc.returncode, 0, f"CLI failed ({cmd[2]}): {proc.stderr}")
            parsed = json.loads(proc.stdout)
            self.assertIsInstance(parsed, dict)


if __name__ == "__main__":
    unittest.main()
