#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression suite for CineFlow AI Studio v20.0.0:
- Acoustic Worldizing (12 RIR spaces, 48kHz stereo WAV, ISO 9613-1, ITD/ILD, occlusion, FFmpeg afir)
  & Physical 48kHz Foley Synthesis (all 42 catalog events, 0 clipped samples, 00_Source_Archive guard)
- Semantic Vector Motifs (16 concepts, SVG / RoughJS / Arabic Qalam splines, RTL draw-on,
  1:1 cubic Bezier morph & Bodymovin/Lottie v5 JSON)
- Auteur Dramaturgy (Michel Chion counterpoint_exempt in audit_word_to_clip_semantic_sync,
  Epistemic Dramatic Gap Payoff Debt, Kishotenketsu 4-Act, Evolving Leitmotif, Lens Psychology -> Flow prose)
- Transhuman Lateral-Imagination (Koestler Bisociation, De Bono PO, Top-3 Cliche novelty distance,
  3-Tier Pitches, Genie 4 -> NB3 2K -> Omni 1.2 choreography, Streams 1-3 Consciousness Nourishment)
- Post-Render Festival Jury & ITPRA Goosebump Gate (Gate J >= 7.5/10 mean, >= 6.0 min axis + 12-Pt QA hook)
- 5 CLI Subcommands & Craft MCP Tools #56-#60 (60 total tools)
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

import acoustic_worldizing_foley_engine as aw  # noqa: E402
import auteur_dramaturgy_engine as ad  # noqa: E402
import autonomous_art_director_and_dialect_lock as artdir  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as qa12  # noqa: E402
import craft_stdio_server  # noqa: E402
import semantic_vector_motif_engine as svm  # noqa: E402
import transhuman_imagination_and_jury_engine as thi  # noqa: E402
from studio_config import STUDIO_VERSION  # noqa: E402


class TestV20AuteurImaginationWorldizingAndJury(unittest.TestCase):
    """Verify all 4 v20.0.0 engines, Gate J, counterpoint QA, CLI commands, and Craft MCP #56-#60."""

    def test_acoustic_worldizing_12_spaces_afir_iso9613_and_archive_guard(self) -> None:
        reg = aw.load_acoustic_worldizing_registry()
        self.assertEqual(reg["registry_version"], STUDIO_VERSION)
        self.assertEqual(len(reg["acoustic_spaces_12"]), 12)
        self.assertEqual(len(reg["physical_foley_42_presets"]), 42)

        sp = aw.compile_worldizing_afir_and_spatial_spec(
            "stone_courtyard",
            distance_m=3.2,
            azimuth_deg=35.0,
            occlusion_material="wooden_door",
        )
        self.assertTrue(sp["valid"])
        self.assertIn("afir=dry=0:wet=", sp["ffmpeg_afir_filtergraph"])
        self.assertNotIn(":again=1", sp["ffmpeg_afir_filtergraph"])
        self.assertIn("pan=stereo", sp["ffmpeg_afir_filtergraph"])
        self.assertGreater(sp["iso_9613_1_8khz_loss_db"], 0.0)

        sp_stereo = aw.compile_worldizing_afir_and_spatial_spec(
            "stone_courtyard",
            distance_m=2.0,
            azimuth_deg=20.0,
            input_channels=2,
        )
        self.assertTrue(sp_stereo["valid"])
        self.assertIn("afir=dry=0:wet=", sp_stereo["ffmpeg_afir_filtergraph"])
        self.assertNotIn(":again=1", sp_stereo["ffmpeg_afir_filtergraph"])
        self.assertNotIn("pan=stereo", sp_stereo["ffmpeg_afir_filtergraph"])
        self.assertGreater(sp["binaural"]["itd_ms"], 0.0)
        self.assertLessEqual(sp["binaural"]["itd_ms"], 0.65)
        self.assertAlmostEqual(sp["binaural"]["constant_power_sum"], 1.0, places=5)
        self.assertLessEqual(sp["effective_lowpass_hz"], 1800)

        with tempfile.TemporaryDirectory() as td:
            rir_wav = Path(td) / "stone_courtyard_rir.wav"
            rir = aw.build_synthetic_rir_48khz("stone_courtyard", duration_s=0.35, out_wav_path=rir_wav)
            self.assertTrue(rir["valid"])
            self.assertEqual(rir["clipped_samples"], 0)
            self.assertTrue(rir_wav.is_file())
            with wave.open(str(rir_wav), "rb") as wf:
                self.assertEqual(wf.getframerate(), 48000)
                self.assertEqual(wf.getnchannels(), 2)

            # 00_Source_Archive protection must refuse writes
            protected = Path(td) / "00_Source_Archive" / "bad_rir.wav"
            with self.assertRaises(PermissionError):
                aw.build_synthetic_rir_48khz("stone_courtyard", duration_s=0.25, out_wav_path=protected)

    def test_physical_foley_48khz_synthesizes_all_42_catalog_events_zero_clips(self) -> None:
        cat = json.loads((ROOT_DIR / "resources" / "tactile_foley_42_catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cat["events"]), 42)
        engines_seen = set()
        for ev in cat["events"]:
            res = aw.synthesize_physical_foley_48khz(ev["event_id"], space_id="wooden_study")
            self.assertTrue(res["valid"], f"Failed foley synthesis for {ev['event_id']}")
            self.assertEqual(res["clipped_samples"], 0)
            self.assertEqual(res["sample_rate_hz"], 48000)
            engines_seen.add(res["synthesis_engine"])
        self.assertEqual(engines_seen, {"modal_resonance", "granular_friction", "karplus_strong"})

        with tempfile.TemporaryDirectory() as td:
            out_w = Path(td) / "wax_stamp.wav"
            w_res = aw.synthesize_physical_foley_48khz("wax_stamp_thump", out_wav_path=out_w)
            self.assertTrue(w_res["valid"])
            self.assertTrue(out_w.is_file())

        bad = aw.synthesize_physical_foley_48khz("nonexistent_foley_xyz")
        self.assertFalse(bad["valid"])

    def test_semantic_vector_motifs_svg_rough_qalam_bezier_morph_and_lottie(self) -> None:
        resolved = svm.resolve_script_to_vector_motifs("رحلة عبر بوابة الزمن نحو التحول والتوازن")
        self.assertTrue(resolved["valid"])
        ids = {m["concept_id"] for m in resolved["motifs"]}
        self.assertTrue({"time", "threshold", "transformation"} & ids)

        for style_name in ("clean_editorial", "rough_sketch", "qalam_calligraphic"):
            svg_res = svm.generate_semantic_svg_motif("transformation", style=style_name, rtl=True)
            self.assertTrue(svg_res["valid"])
            self.assertIn("<svg", svg_res["svg_markup"])
            self.assertIn('data-direction="rtl"', svg_res["svg_markup"])
            self.assertGreater(svg_res["path_length_px"], 0.0)

        morph = svm.compile_bezier_morph_and_lottie("tension", "harmony", duration_frames=36, fps=30)
        self.assertTrue(morph["valid"])
        self.assertEqual(morph["matched_vertex_count"], 8)
        lottie = morph["lottie_v5_json"]
        self.assertEqual(lottie["v"], "5.9.0")
        self.assertEqual(lottie["op"], 36)
        self.assertEqual(len(lottie["layers"][0]["shapes"][0]["ks"]["k"]), 2)

    def test_auteur_dramaturgy_counterpoint_gap_kishotenketsu_leitmotif_and_lens_psych(self) -> None:
        cp = ad.plan_audiovisual_counterpoint([
            {"scene_id": "s1", "visual_surface": "Quiet empty corridor", "spoken_subtext": "Crowded memories still echo", "chion_mode": "ironic_counterpoint"},
        ])
        self.assertEqual(cp["counterpoint_exempt_count"], 1)
        self.assertEqual(cp["scenes"][0]["sync_mode"], "counterpoint_exempt")

        # Integration with audit_word_to_clip_semantic_sync: counterpoint_exempt passes with thesis, fails without it
        seg_ok = [{
            "segment_id": "s1",
            "start_s": 4.0,
            "end_s": 6.0,
            "anchor_word": "echo",
            "word_start_s": 1.0,
            "sync_mode": "counterpoint_exempt",
            "subtext_tension_thesis": "Deliberate visual-verbal irony",
        }]
        ws_ok = artdir.audit_word_to_clip_semantic_sync(seg_ok)
        self.assertTrue(ws_ok["passed"])
        self.assertEqual(ws_ok["counterpoint_exempt_count"], 1)

        seg_bad = [{
            "segment_id": "s1",
            "start_s": 4.0,
            "end_s": 6.0,
            "sync_mode": "counterpoint_exempt",
            "subtext_tension_thesis": "",
        }]
        ws_bad = artdir.audit_word_to_clip_semantic_sync(seg_bad)
        self.assertFalse(ws_bad["passed"])
        self.assertEqual(ws_bad["violations"][0]["code"], "COUNTERPOINT_MISSING_SUBTEXT_THESIS")

        # Dramatic Gap Payoff Debt
        gap_fail = ad.audit_dramatic_gap_curve([
            {"scene_id": "s1", "audience_knows": ["hidden_key"], "subject_knows": [], "opens_questions": ["who_locked_door"]},
        ])
        self.assertFalse(gap_fail["passed"])
        self.assertEqual(gap_fail["final_payoff_debt"], 1)

        gap_pass = ad.audit_dramatic_gap_curve([
            {"scene_id": "s1", "audience_knows": ["hidden_key"], "subject_knows": [], "opens_questions": ["who_locked_door"]},
            {"scene_id": "s2", "resolves_questions": ["who_locked_door"]},
        ])
        self.assertTrue(gap_pass["passed"])

        # Kishotenketsu 4-Act & hard-sell rejection
        k_ok = ad.compile_kishotenketsu_blueprint("Artisan handcraft", duration_s=60.0)
        self.assertTrue(k_ok["valid"])
        self.assertEqual([a["act"] for a in k_ok["acts"]], ["ki", "sho", "ten", "ketsu"])
        k_bad = ad.compile_kishotenketsu_blueprint("Artisan handcraft", twist_perspective="Buy now with discount promo code!")
        self.assertFalse(k_bad["valid"])

        # Evolving Leitmotif vs flat spam
        lm_ok = ad.track_leitmotif_lifecycle([
            {"motif_id": "brass_bell", "stage": "seed", "color_or_scale": "macro_warm", "acoustic_or_maqam": "dry_close"},
            {"motif_id": "brass_bell", "stage": "mutation", "color_or_scale": "wide_dusk", "acoustic_or_maqam": "courtyard_rir"},
            {"motif_id": "brass_bell", "stage": "payoff", "color_or_scale": "monumental_dawn", "acoustic_or_maqam": "cathedral_tail"},
        ])
        self.assertTrue(lm_ok["valid"])
        self.assertTrue(lm_ok["leitmotifs"][0]["exempt_rule55_semantic_repeat"])

        lm_flat = ad.track_leitmotif_lifecycle([
            {"motif_id": "ping", "stage": "seed", "color_or_scale": "same", "acoustic_or_maqam": "same"},
            {"motif_id": "ping", "stage": "payoff", "color_or_scale": "same", "acoustic_or_maqam": "same"},
        ])
        self.assertFalse(lm_flat["valid"])

        # Lens Psychology -> borderless Flow prose (zero mm/f/ HUD tokens)
        lens = ad.compile_lens_psychology_plan("epic_awe_insignificance", power_relation="vulnerable_subject")
        self.assertTrue(lens["valid"])
        self.assertEqual(lens["stripped_numeric_hud_tokens"], [])
        self.assertEqual(lens["internal_optical_telemetry"]["focal_length_mm"], 24)

    def test_transhuman_bisociation_cliche_ban_genie4_and_gate_j_jury(self) -> None:
        biso = thi.generate_bisociation_and_po_concepts("Architectural memory", matrix_b_domain="horology", po_operator="exaggeration")
        self.assertTrue(biso["valid"])
        self.assertIn("horology", biso["emergent_bisociation_premise"])

        # Candidate copying a Top-3 cliche must fail novelty distance; lateral pitch must pass
        cliches = ["Literal stock sunset montage of city streets", "Talking head with corporate piano", "Clock ticking over calendar"]
        fail_cliche = thi.audit_cliche_distance_and_3tier_pitches(
            "City heritage",
            banned_top3_cliches=cliches,
            candidate_pitch="Literal stock sunset montage of city streets",
        )
        self.assertFalse(fail_cliche["valid"])
        self.assertEqual(fail_cliche["cliche_violation"], "CANDIDATE_TOO_CLOSE_TO_TOP3_LITERAL_CLICHE")

        ok_pitch = thi.audit_cliche_distance_and_3tier_pitches("City heritage", banned_top3_cliches=cliches)
        self.assertTrue(ok_pitch["valid"])
        self.assertGreaterEqual(ok_pitch["novelty_distance"], 0.65)
        self.assertIn("tier_3_transhuman_portal", ok_pitch["three_tier_pitches"])

        portal = thi.compile_transhuman_portal_choreography("Memory portal", template_id="reflection_time_portal", duration_s=12.0)
        self.assertTrue(portal["valid"])
        self.assertEqual(portal["stage_1_genie4_world_scout"]["model_id"], "models/genie-4")
        self.assertEqual(portal["stage_2_nb3_2k_anchor_lock"]["max_scale_drift_pct"], 8.0)

        nourish = thi.deconstruct_reference_dramaturgy_and_nourishment("Uses silence drop and negative space", silent_windows_s=[1.5, 2.0], counterpoint_count=2)
        self.assertTrue(nourish["valid"])
        self.assertEqual(nourish["stream_2_deep_reference_deconstruction"]["intentional_silence_windows_count"], 2)

        # Gate J Festival Jury: high scores pass; flat/predictable scores fail even after 12/12 technical pass
        high_scores = {
            "itpra_expectation_violation": 8.5,
            "dramatic_gap_payoff_earnedness": 8.0,
            "frisson_and_goosebump_peak": 8.8,
            "subtext_and_counterpoint_depth": 8.2,
            "leitmotif_transformation_closure": 7.9,
            "festival_jury_defensibility": 8.4,
        }
        j_ok = thi.evaluate_festival_jury_and_goosebump_gate(high_scores, technical_12point_passed=True)
        self.assertTrue(j_ok["passed"])
        self.assertEqual(j_ok["verdict"], "FESTIVAL_JURY_APPROVED")

        flat_scores = dict(high_scores)
        flat_scores["frisson_and_goosebump_peak"] = 5.2
        j_fail = thi.evaluate_festival_jury_and_goosebump_gate(flat_scores, technical_12point_passed=True)
        self.assertFalse(j_fail["passed"])
        self.assertEqual(j_fail["verdict"], "JURY_RE_EDIT_REQUIRED")
        self.assertTrue(len(j_fail["repair_directives"]) >= 1)

        # Wired inside 12-Point QA
        spec = qa12.compile_and_validate_ai_montage_spec(title="GateJDemo", duration_sec=12.0)["spec"]
        spec["jury_axis_scores"] = high_scores
        qa_res = qa12.audit_12point_forensic_montage_qa(spec)
        self.assertTrue(qa_res["passed"])
        self.assertTrue(qa_res["festival_jury_gate_j"]["passed"])

    def test_cli_subcommands_and_60_craft_mcp_tools(self) -> None:
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        for tool in (
            "cineflow_acoustic_worldize_and_foley",
            "cineflow_semantic_vector_motif",
            "cineflow_auteur_dramaturgy_plan",
            "cineflow_transhuman_lateral_pitch",
            "cineflow_festival_jury_goosebump_gate",
        ):
            self.assertIn(tool, names)

        r56 = craft_stdio_server.dispatch_tool_call("cineflow_acoustic_worldize_and_foley", {"space_id": "tiled_hall", "foley_id": "reed_qalam_stroke"})
        self.assertTrue(r56["valid"])
        r57 = craft_stdio_server.dispatch_tool_call("cineflow_semantic_vector_motif", {"concept_id": "time", "to_concept": "horizon", "style": "rough_sketch"})
        self.assertTrue(r57["valid"])
        r58 = craft_stdio_server.dispatch_tool_call("cineflow_auteur_dramaturgy_plan", {"topic": "Craft", "emotional_state": "nostalgic_warmth"})
        self.assertTrue(r58["valid"])
        r59 = craft_stdio_server.dispatch_tool_call("cineflow_transhuman_lateral_pitch", {"brief": "Living geometry", "matrix_b_domain": "optics"})
        self.assertTrue(r59["valid"])
        r60 = craft_stdio_server.dispatch_tool_call(
            "cineflow_festival_jury_goosebump_gate",
            {
                "axis_scores": {
                    "itpra_expectation_violation": 8.0,
                    "dramatic_gap_payoff_earnedness": 8.0,
                    "frisson_and_goosebump_peak": 8.0,
                    "subtext_and_counterpoint_depth": 8.0,
                    "leitmotif_transformation_closure": 8.0,
                    "festival_jury_defensibility": 8.0,
                }
            },
        )
        self.assertTrue(r60["passed"])

        cli_cmds = [
            ["acoustic-worldize-foley", "--space", "stone_courtyard", "--foley-id", "wax_stamp_thump"],
            ["semantic-vector-motif", "--concept", "tension", "--to-concept", "harmony", "--style", "qalam_calligraphic"],
            ["auteur-dramaturgy", "--topic", "Craft", "--mode", "kishotenketsu"],
            ["transhuman-lateral-pitch", "--brief", "Memory", "--matrix-b", "horology"],
            ["festival-jury-gate", "--min-score-fill", "8.4"],
        ]
        for args in cli_cmds:
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "lint_package.py")] + args,
                capture_output=True,
                text=True,
                check=True,
            )
            payload = json.loads(proc.stdout)
            self.assertTrue(payload.get("valid", payload.get("passed", False)), f"CLI failed for {args}")


if __name__ == "__main__":
    unittest.main()
