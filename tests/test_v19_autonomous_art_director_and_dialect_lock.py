#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for CineFlow AI Studio v19.2.0 — Autonomous Art Director 4-Step Self-Critique,
Anti-Dark-Box Law, Strict Dialect Purity & 1:1 Cultural Lock, 4-Stem Onset-Snapped Beat Sync,
2-Pass Beat-Action Anchor Refinement, <15s Sub-Range Preview, Filtergraph Dry-Run Prover,
setsar=1 QA Guard, Arabic Pause-Softening Post-Mix ASR, CLI & 54-Tool Craft MCP."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
MCP_DIR = ROOT / "mcp"
for _p in (str(SCRIPTS), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import autonomous_art_director_and_dialect_lock as aad  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as qa12  # noqa: E402
import craft_stdio_server  # noqa: E402
import studio_config  # noqa: E402
import tactile_collage_and_48moves_engine as tac  # noqa: E402


class TestAutonomousArtDirectorAndDialectLockV19(unittest.TestCase):
    """Verify v19.2.0 engine, Reference 39, SKILL.md byte ceiling, CLI, and 54-tool MCP."""

    def test_version_reference_39_skill_bytes_and_54_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "23.0.0")
        self.assertEqual(aad.ENGINE_VERSION, "23.0.0")
        self.assertTrue((ROOT / "references" / "39-autonomous-art-director-anti-darkbox-dialect-lock-and-chrono-era.md").is_file())
        self.assertLessEqual((ROOT / "SKILL.md").stat().st_size, 38912)
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_autonomous_art_director_and_dialect_lock", names)

    def test_self_critique_rejects_dark_boxes_small_fonts_and_unapproved_case_b(self) -> None:
        bad = aad.run_autonomous_art_director_self_critique(
            dark_bordered_box_count=4,
            chaotic_multiline_scenes=0,
            min_subtitle_px=52,
            max_words_per_cue=6,
            hook_pure_rhythm_duration_s=1.0,
            active_move_families_count=1,
            sheet_mode="bespoke_ai_sheet_case_b",
            stage3_approved=False,
        )
        self.assertFalse(bad["valid"])
        codes = {r["code"] for r in bad["rejections"]}
        self.assertIn("STAGE3_CASE_B_APPROVAL_REQUIRED", codes)
        self.assertIn("DARK_BOX_CRUTCH_REJECTED", codes)
        self.assertIn("SHRUNK_SUBTITLE_FONT_REJECTED", codes)
        self.assertIn("CROWDED_SUBTITLE_CUE_REJECTED", codes)
        self.assertIn("WEAK_NON_RHYTHMIC_HOOK_REJECTED", codes)
        self.assertIn("REPETITIVE_MOTION_CHOREOGRAPHY_REJECTED", codes)

        good = aad.run_autonomous_art_director_self_critique(
            dark_bordered_box_count=0,
            min_subtitle_px=76,
            max_words_per_cue=3,
            hook_pure_rhythm_duration_s=3.6,
            active_move_families_count=4,
            sheet_mode="bespoke_ai_sheet_case_b",
            stage3_approved=True,
        )
        self.assertTrue(good["valid"])
        self.assertTrue(good["hybrid_orchestration"]["artcraft_13_routing"]["filmcraft_export_otio_only"])
        self.assertTrue(good["hybrid_orchestration"]["artcraft_13_routing"]["filmcraft_arabic_tts_banned"])
        self.assertEqual(len(good["master_4_motion_transitions"]), 4)

        case_a = aad.run_autonomous_art_director_self_critique(
            dark_bordered_box_count=3,
            min_subtitle_px=72,
            max_words_per_cue=3,
            hook_pure_rhythm_duration_s=3.5,
            active_move_families_count=4,
            sheet_mode="attached_client_sheet_case_a",
            stage3_approved=False,
        )
        self.assertTrue(case_a["valid"])
        self.assertEqual(case_a["status"], "CASE_A_CLIENT_SHEET_LOCKED_AND_VALIDATED")

    def test_strict_dialect_purity_lock_liaison_sanitizer_and_1to1_cultural_check(self) -> None:
        bad = aad.audit_dialect_purity_lock(
            "اليوم الفعالية تلبس أحلى حلتها وعايز تشوف الطبق الوهمي دلوقتي",
            "BAHRANI_LOCAL",
            tts_text="بَدَتِ الْحِكايَهْ مِنَ السّوقْ",
            visible_cultural_entities=["طبق تقليدي محلي"],
            forbidden_unseen_entities=["الطبق الوهمي"],
        )
        self.assertFalse(bad["valid"])
        codes = {v["code"] for v in bad["violations"]}
        self.assertIn("CROSS_DIALECT_CONTAMINATION", codes)
        self.assertIn("FORMAL_BROCHURE_DRIFT_IN_SPOKEN_DIALECT", codes)
        self.assertIn("FUSHA_LIAISON_KASRA_IN_SPOKEN_TTS", codes)
        self.assertIn("MISSING_VISIBLE_CULTURAL_ENTITY", codes)
        self.assertIn("HALLUCINATED_UNSEEN_CULTURAL_ENTITY", codes)
        self.assertIn("بَدَتْ الْحِكايَهْ", bad["sanitized_tts_text"])
        self.assertIn("مِنْ السّوقْ", bad["sanitized_tts_text"])

        clean = aad.audit_dialect_purity_lock(
            "هني شلون الساحة مولعة والطبق التراثي حار بحار من التاوة وحياكم الليلة",
            "BAHRANI_LOCAL",
            tts_text="هْني شْلونْ السّاحَهْ مْوَلْعَهْ وَالطَّبَقْ التُّراثِي حارْ بْحارْ مِنْ التّاوَهْ وَحَيّاكُمْ اللَّيْلَهْ",
            visible_cultural_entities=["الطبق التراثي"],
            forbidden_unseen_entities=["طبق غير ظاهر"],
        )
        self.assertTrue(clean["valid"])
        self.assertTrue(clean["ban_filmcraft_local_tts"])
        self.assertTrue(clean["ban_44khz_manual_fallback"])

    def test_stem_onset_sync_safety_bans_2pass_anchors_and_filtergraph_prover(self) -> None:
        banned = aad.plan_stem_onset_snapped_cuts(
            [0.5, 1.0, 1.5],
            allow_horizontal_mirror_arabic=True,
            allow_pingpong_reverse_broll=True,
        )
        self.assertFalse(banned["valid"])
        codes = {v["code"] for v in banned["violations"]}
        self.assertIn("MIRROR_X_ARABIC_SIGNAGE_FORBIDDEN", codes)
        self.assertIn("PINGPONG_REVERSE_BROLL_FORBIDDEN", codes)

        ok_cuts = aad.plan_stem_onset_snapped_cuts(
            [0.50, 1.04, 1.58, 2.12],
            transient_onsets_s=[0.52, 1.02, 1.60, 2.10],
            stem_energy_at_beats=[
                {"drums": 0.9, "bass": 0.3},
                {"drums": 0.2, "bass": 0.85},
                {"drums": 0.3, "lead": 0.95},
                {"drums": 0.88, "lead": 0.2},
            ],
            camera_cooldown_s=3.5,
            candidate_clip_ids=["c1", "c2", "c3", "c4"],
        )
        self.assertTrue(ok_cuts["valid"])
        self.assertEqual(ok_cuts["snapped_beats_count"], 4)
        self.assertEqual(ok_cuts["cuts"][0]["visual_trigger"], "hard_cut_or_shutter_flash")
        self.assertEqual(ok_cuts["cuts"][1]["visual_trigger"], "scale_or_glow_pulse")
        self.assertEqual(ok_cuts["cuts"][2]["visual_trigger"], "whip_pan_or_speed_ramp")

        ref = aad.refine_two_pass_beat_action_anchors(
            [
                {
                    "clip_id": "hero_dish",
                    "beat_s": 2.0,
                    "slot_start_s": 1.5,
                    "slot_duration_s": 2.0,
                    "source_duration_s": 6.0,
                    "coarse_action_s": 2.0,
                    "fine_peak_action_s": 2.30,
                }
            ],
            fps=30,
        )
        self.assertTrue(ref["valid"])
        self.assertEqual(ref["anchors"][0]["frame_error"], 0)
        self.assertAlmostEqual(ref["anchors"][0]["trim_start_s"], 1.80, places=2)

        fg_bad = aad.prove_filtergraph_dry_run("scale=1080:1920")
        self.assertFalse(fg_bad["passed"])
        fg_ok = aad.prove_filtergraph_dry_run(
            "[0:v]settb=1/30,setpts=N,scale=1080:1920,setsar=1,setparams=colorspace=bt709[vout]"
        )
        self.assertTrue(fg_ok["passed"])

        with tempfile.TemporaryDirectory() as td:
            p_base = Path(td) / "reels_final.mp4"
            p_base.write_bytes(b"v1")
            ver = aad.plan_non_destructive_versioned_output(td, "reels_final", ".mp4")
            self.assertEqual(ver["version_number"], 2)
            self.assertTrue(ver["next_output_path"].endswith("reels_final_v2.mp4"))

    def test_post_mix_asr_pause_softening_setsar_qa_cli_and_mcp_tool_54(self) -> None:
        # Pause-softening & colloquial clitic boundary split equivalence transcribed by ASR
        asr_eq = tac.audit_post_mix_asr_intelligibility(
            "حكاية المدينة القديمة تبدأ هنا اليوم",
            "حكايه المدينى القديمى تبدأ هنا اليوم",
            min_ratio=0.80,
        )
        self.assertTrue(asr_eq["passed"])
        self.assertEqual(asr_eq["masked_window_count"], 0)

        asr_clitic = tac.audit_post_mix_asr_intelligibility(
            "والساحة مولعة بدقة الإيقاع واكتبوا لنا بالتعليقات",
            "و الساحم ولعب دقة الايقاع كتبوا للنا بالتعليقات",
            min_ratio=0.60,
        )
        self.assertTrue(asr_clitic["passed"])
        self.assertEqual(asr_clitic["masked_window_count"], 0)

        # setsar=1 QA Check #5 guard
        spec = qa12.compile_and_validate_ai_montage_spec()["spec"]
        spec["non_unit_sar_detected"] = True
        qa_sar = qa12.audit_12point_forensic_montage_qa(spec)
        self.assertFalse(qa_sar["passed"])
        self.assertIn(5, {c["id"] for c in qa_sar["failed_checks"]})

        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "lint_package.py"),
                "art-director-audit",
                "--dialect",
                "BAHRANI_LOCAL",
                "--script",
                "هني شلون الساحة مولعة وحياكم الليلة",
                "--dark-boxes",
                "0",
                "--min-font-px",
                "76",
                "--hook-beat-s",
                "3.5",
                "--filtergraph",
                "scale=1080:1920,setsar=1,setparams=colorspace=bt709",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        cli_data = json.loads(proc.stdout)
        self.assertTrue(cli_data["valid"])

        resp = craft_stdio_server.handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": 54,
                "method": "tools/call",
                "params": {
                    "name": "cineflow_autonomous_art_director_and_dialect_lock",
                    "arguments": {
                        "target_dialect": "SAUDI_NAJDI",
                        "script_text": "ابشر يا طويل العمر تونا بدينا والربع مجتمعين",
                        "dark_bordered_box_count": 0,
                        "min_subtitle_px": 78,
                        "hook_pure_rhythm_duration_s": 3.5,
                        "beat_grid_s": [0.5, 1.0, 1.5],
                        "filtergraph_expr": "scale=1080:1920,setsar=1,setparams=colorspace=bt709",
                    },
                },
            }
        )
        self.assertIsNotNone(resp)
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        mcp_data = json.loads(resp["result"]["content"][0]["text"])
        self.assertTrue(mcp_data["valid"])
        self.assertTrue(mcp_data["dialect_purity"]["valid"])
        self.assertTrue(mcp_data["filtergraph_prover"]["passed"])

    def test_v19_1_word_anchored_edl_semantic_sync_silence_valleys_and_split_bus(self) -> None:
        words = [
            {"word": "هني", "start": 0.40, "end": 0.70},
            {"word": "البوابة", "start": 1.10, "end": 1.65},
            {"word": "التراثية", "start": 1.70, "end": 2.20},
            {"word": "وصوب", "start": 2.60, "end": 2.95},
            {"word": "المكتبة", "start": 3.00, "end": 3.55},
            {"word": "القديمة", "start": 3.60, "end": 4.10},
            {"word": "والطبق", "start": 4.50, "end": 5.00},
            {"word": "الحار", "start": 5.05, "end": 5.55},
        ]
        anchors = [
            {"segment_id": "seg_gate", "clip_id": "clip_gate", "anchor_word": "البوابة", "has_upper_signage": True, "upper_hud_visible": False},
            {"segment_id": "seg_library", "clip_id": "clip_library", "anchor_word": "المكتبة"},
            {"segment_id": "seg_dish", "clip_id": "clip_dish", "anchor_word": "والطبق"},
        ]
        compiled = aad.compile_word_anchored_edl_cuts(
            words,
            anchors,
            era_start_frame=0,
            era_end_frame=210,
            fps=30,
            j_cut_lead_frames=2,
            min_segment_frames=24,
        )
        self.assertTrue(compiled["valid"], compiled["errors"])
        self.assertEqual(compiled["segment_count"], 3)
        self.assertEqual(compiled["seg_frames_map"]["seg_library"][0], 88)
        self.assertEqual(compiled["seg_frames_map"]["seg_dish"][0], 133)

        sync_ok = aad.audit_word_to_clip_semantic_sync(compiled["segments"], words, fps=30)
        self.assertTrue(sync_ok["passed"], sync_ok["violations"])
        self.assertEqual(sync_ok["checked_anchor_count"], 3)

        drifted_edl = [
            {
                "segment_id": "seg_late",
                "start_frame": 150,
                "end_frame": 160,
                "anchor_word": "المكتبة",
                "word_start_s": 3.00,
                "word_end_s": 5.80,
                "has_upper_signage": True,
                "upper_hud_visible": True,
            }
        ]
        sync_bad = aad.audit_word_to_clip_semantic_sync(
            drifted_edl,
            fps=30,
            hardcoded_badge_count=2,
        )
        self.assertFalse(sync_bad["passed"])
        codes = {v["code"] for v in sync_bad["violations"]}
        self.assertIn("SEMANTIC_CLIP_LATE_ARRIVAL", codes)
        self.assertIn("SEMANTIC_CLIP_PREMATURE_CUTAWAY", codes)
        self.assertIn("HARDCODED_OVERLAY_BADGE_DRIFT_RISK", codes)
        self.assertIn("UPPER_HUD_SIGNAGE_OCCLUSION", codes)

        # 12-Point QA Check #6 catches semantic clip lag automatically and passes on compiled word-locked EDL
        spec_bad = qa12.compile_and_validate_ai_montage_spec()["spec"]
        spec_bad["edl_segments"] = drifted_edl
        qa_bad = qa12.audit_12point_forensic_montage_qa(spec_bad)
        self.assertFalse(qa_bad["passed"])
        self.assertIn(6, {c["id"] for c in qa_bad["failed_checks"]})
        self.assertIsNotNone(qa_bad["word_to_clip_sync_audit"])

        spec_ok = qa12.compile_and_validate_ai_montage_spec()["spec"]
        spec_ok["edl_segments"] = compiled["segments"]
        spec_ok["word_timestamps"] = words
        qa_ok = qa12.audit_12point_forensic_montage_qa(spec_ok)
        self.assertTrue(qa_ok["passed"], qa_ok["failed_checks"])
        self.assertTrue(qa_ok["word_to_clip_sync_audit"]["passed"])

        # Digital-silence valley thought-breath planner & isolated paragraph active-speech RMS match
        valleys = aad.plan_silence_valley_thought_breaths(
            [
                {"label": "clause_1", "timestamp_s": 4.2, "min_25ms_rms": 0.0004, "insert_silence_s": 0.30},
                {"label": "mid_breath", "timestamp_s": 7.5, "min_25ms_rms": 0.0320, "insert_silence_s": 0.25},
            ]
        )
        self.assertFalse(valleys["valid"])
        self.assertEqual(valleys["approved_count"], 1)
        self.assertEqual(valleys["rejected_splits"][0]["code"], "MID_BREATH_SPLICE_REJECTED")

        rms_match = aad.compute_active_speech_rms_match(0.120, 0.100)
        self.assertTrue(rms_match["valid"])
        self.assertAlmostEqual(rms_match["gain_linear"], 1.2, places=3)
        self.assertTrue(rms_match["requires_065x_microscope"])

        # Split-Bus Mastering & lossless -c:v copy audio-only remux contract
        sb = aad.build_split_bus_mastering_spec()
        self.assertTrue(sb["vo_bus"]["vo_lowpass_banned"])
        self.assertEqual(sb["background_bus"]["bg_lowpass_hz"], 13500)
        self.assertTrue(sb["envelope_and_noise_floor"]["step_gain_np_where_banned"])
        self.assertEqual(sb["envelope_and_noise_floor"]["min_active_speech_bg_floor_dbfs"], -39.5)
        self.assertTrue(sb["qa_measurement_contract"]["decimated_pcm_slice_banned"])
        self.assertTrue(sb["pre_script_visual_curation"]["contact_sheet_index_map_only"])
        self.assertEqual(sb["pre_script_visual_curation"]["long_clip_sample_fractions"], [0.15, 0.50, 0.85])
        self.assertIn("-c:v copy", sb["lossless_audio_only_remux"]["command_template"])
        self.assertIn("256k", sb["lossless_audio_only_remux"]["command_template"])

        # CLI --edl-json --words-json --split-bus-spec & MCP Tool #54 word-to-clip check
        with tempfile.TemporaryDirectory() as td:
            edl_p = Path(td) / "edl.json"
            words_p = Path(td) / "words.json"
            edl_p.write_text(json.dumps(compiled["segments"], ensure_ascii=False), encoding="utf-8")
            words_p.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "lint_package.py"),
                    "art-director-audit",
                    "--edl-json",
                    str(edl_p),
                    "--words-json",
                    str(words_p),
                    "--split-bus-spec",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            cli_out = json.loads(proc.stdout)
            self.assertTrue(cli_out["valid"])
            self.assertTrue(cli_out["word_to_clip_sync"]["passed"])
            self.assertTrue(cli_out["split_bus_mastering_spec"]["vo_bus"]["vo_lowpass_banned"])

        mcp_resp = craft_stdio_server.handle_jsonrpc_message(
            {
                "jsonrpc": "2.0",
                "id": 541,
                "method": "tools/call",
                "params": {
                    "name": "cineflow_autonomous_art_director_and_dialect_lock",
                    "arguments": {
                        "edl_segments": compiled["segments"],
                        "word_timestamps": words,
                        "include_split_bus_spec": True,
                    },
                },
            }
        )
        self.assertIsNotNone(mcp_resp)
        assert mcp_resp is not None
        self.assertFalse(mcp_resp["result"]["isError"])
        mcp_payload = json.loads(mcp_resp["result"]["content"][0]["text"])
        self.assertTrue(mcp_payload["valid"])
        self.assertTrue(mcp_payload["word_to_clip_sync"]["passed"])
        self.assertTrue(mcp_payload["split_bus_mastering_spec"]["vo_bus"]["vo_lowpass_banned"])


if __name__ == "__main__":
    unittest.main()
