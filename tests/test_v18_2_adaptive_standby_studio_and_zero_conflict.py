#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v18.2.0 — Adaptive Multi-Modal Standby Studio,
Formal Logic Zero-Conflict Firewall (384 Cartesian States + 9 Traps), 6-Track OTIO,
Safe >=320px NVENC Probe, Two-Layer Arabic Shaping Guard, Clean-Room Registries & 51-Tool MCP."""

from __future__ import annotations

import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import assets_index_and_creative_vault_engine as aicv  # noqa: E402
import craft_stdio_server  # noqa: E402
import nle_project_exporters as nle_exp  # noqa: E402
import studio_config  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402


class TestV182AdaptiveStandbyStudioAndZeroConflict(unittest.TestCase):
    """Verify all v18.2.0 formal-logic invariants, registries, 6-Track OTIO, CLI & 51 MCP tools."""

    def test_version_reference_35_and_51_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "20.7.0")
        self.assertEqual(aicv.ENGINE_VERSION, "20.7.0")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_assets_index_and_creative_vault", names)
        ref35 = ROOT_DIR / "references" / "35-adaptive-multimodal-standby-studio-6track-otio-uiverse-and-pro-editor-dna.md"
        self.assertTrue(ref35.is_file())
        manifest_path = ROOT_DIR / "SKILL.md" if (ROOT_DIR / "SKILL.md").is_file() else ROOT_DIR / "GUIDE.md"
        self.assertTrue(manifest_path.is_file(), f"Missing root manifest: {manifest_path}")
        skill_bytes = manifest_path.stat().st_size
        self.assertLess(skill_bytes, 45000, f"{manifest_path.name} exceeded 45KB budget: {skill_bytes}")

    def test_384_cartesian_formal_logic_states_zero_conflicts(self) -> None:
        total = 0
        for modality, genre, sheet_mode, delivery in itertools.product(
            aicv.ENTRY_MODALITIES,
            aicv.PROJECT_GENRES,
            aicv.DESIGN_SHEET_MODES,
            aicv.ASPECT_DELIVERY_TARGETS,
        ):
            total += 1
            plan = aicv.route_adaptive_project_modality(modality, genre, sheet_mode, delivery)
            audit = plan["formal_logic_audit"]
            self.assertTrue(audit["passed"], msg=f"Conflict in {(modality, genre, sheet_mode, delivery)}: {audit}")
            self.assertEqual(audit["conflicts"], [])
        self.assertEqual(total, 384)

    def test_9_counterexample_traps_caught_by_firewall(self) -> None:
        # 1. 16:9 Academic blocked from MP4
        p1 = aicv.route_adaptive_project_modality("idea_or_script_first", "academic_stem_capstone", "bespoke_ai_sheet_case_b", "16:9_master_mp4")
        p1["layer1_intake"]["render_mp4"] = False
        self.assertIn("I1_16x9_BLOCKED_FROM_RENDERING_MP4", aicv.audit_modality_and_aesthetic_compatibility(p1)["conflicts"])

        # 2. Idea-to-Video crashing on empty 01_Footage/
        p2 = aicv.route_adaptive_project_modality("idea_or_script_first", "narrative_cinema_drama", "bespoke_ai_sheet_case_b", "16:9_master_mp4")
        p2["layer1_intake"]["accepts_empty_01_footage"] = False
        self.assertIn("I2_NON_FOOTAGE_MODALITY_REQUIRES_LOCAL_01_FOOTAGE", aicv.audit_modality_and_aesthetic_compatibility(p2)["conflicts"])

        # 3. Case A font lock violated
        p3 = aicv.route_adaptive_project_modality("raw_footage_folder", "cultural_event_coverage", "attached_client_sheet_case_a", "9:16_master_mp4")
        p3["layer3_standby_skills_and_vaults"]["font_tier"] = "tier2_genre_semiotics_vault_with_tier3_ofl_fallback"
        self.assertIn("I3_CASE_A_FONT_LOCK_VIOLATED", aicv.audit_modality_and_aesthetic_compatibility(p3)["conflicts"])

        # 4. Sacred Audio-First injected with competing music
        p4 = aicv.route_adaptive_project_modality("audio_first", "sacred_elegy_or_khutbah", "domain_locked_preset", "9:16_master_mp4")
        p4["layer4_audio_pacing_post"]["allow_competing_music"] = True
        c4 = aicv.audit_modality_and_aesthetic_compatibility(p4)["conflicts"]
        self.assertIn("I4_AUDIO_FIRST_COMPETING_MUSIC_INJECTED", c4)
        self.assertIn("I4_SACRED_REVERENCE_LOCK_BROKEN", c4)

        # 5. Uiverse UI bleed into Narrative Cinema + Price tag bleed into Cultural Event
        p5 = aicv.route_adaptive_project_modality("ai_generative_cinema", "narrative_cinema_drama", "bespoke_ai_sheet_case_b", "16:9_master_mp4")
        p5["layer3_standby_skills_and_vaults"]["uiverse_ui_enabled"] = True
        self.assertIn("I5_UIVERSE_UI_BLEED_INTO_BANNED_GENRE", aicv.audit_modality_and_aesthetic_compatibility(p5)["conflicts"])

        p5b = aicv.route_adaptive_project_modality("raw_footage_folder", "cultural_event_coverage", "bespoke_ai_sheet_case_b", "9:16_master_mp4")
        p5b["layer3_standby_skills_and_vaults"]["pricing_cards_enabled"] = True
        self.assertIn("I5_UNSOLICITED_PRICE_TAG_CONTAMINATION", aicv.audit_modality_and_aesthetic_compatibility(p5b)["conflicts"])

        # 6. Fast cuts chopping lip-sync cinema
        p6 = aicv.route_adaptive_project_modality("ai_generative_cinema", "narrative_cinema_drama", "bespoke_ai_sheet_case_b", "16:9_master_mp4")
        p6["layer4_audio_pacing_post"]["force_1_5s_to_3s_cuts"] = True
        self.assertIn("I6_FAST_CUTS_CHOP_LIPSYNC_OR_COMPREHENSION", aicv.audit_modality_and_aesthetic_compatibility(p6)["conflicts"])

        # 7. Hero center title colliding with speech captions
        p7 = aicv.route_adaptive_project_modality("raw_footage_folder", "cultural_event_coverage", "bespoke_ai_sheet_case_b", "9:16_master_mp4")
        p7["layer4_audio_pacing_post"]["typography_windows"]["simultaneous_center_hero_and_speech_captions"] = True
        self.assertIn("I7_HERO_CENTER_TITLE_COLLIDES_WITH_SPEECH_CAPTIONS", aicv.audit_modality_and_aesthetic_compatibility(p7)["conflicts"])

        # 8. Out-of-spec LUFS and <256px NVENC probe
        p8 = aicv.route_adaptive_project_modality("raw_footage_folder", "commercial_product_tvc", "bespoke_ai_sheet_case_b", "9:16_master_mp4")
        p8["layer4_audio_pacing_post"]["master_loudness_lufs"] = -3.0
        p8["layer4_audio_pacing_post"]["hw_encoder_probe_min_px"] = 128
        c8 = aicv.audit_modality_and_aesthetic_compatibility(p8)["conflicts"]
        self.assertIn("I4_DUAL_LOUDNESS_OUT_OF_SPEC", c8)
        self.assertIn("I9_NVENC_MIN_DIMENSION_UNDER_256PX", c8)

    def test_bidirectional_project_assets_6track_otio_and_nvenc_guard(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cf_v182_") as td:
            # Bidirectional resolver: Project_Assets empty footage allowed for idea_or_script_first
            idx_v2 = aicv.load_or_build_project_assets_index(
                str(Path(td) / "pa_v2"),
                layout="project_assets_v2",
                entry_modality="idea_or_script_first",
                create_dirs=True,
            )
            self.assertEqual(idx_v2["resolved_layout"], "project_assets_v2")
            self.assertTrue(idx_v2["valid_empty_footage_for_modality"])

            # Bidirectional resolver: 4-Pillar compatibility
            idx_4p = aicv.load_or_build_project_assets_index(
                str(Path(td) / "four_p"),
                layout="four_pillar",
                entry_modality="audio_first",
                create_dirs=True,
            )
            self.assertEqual(idx_4p["resolved_layout"], "four_pillar")
            self.assertTrue(idx_4p["valid_empty_footage_for_modality"])

            # 6-Track DaVinci Resolve OTIO with Gap.1 alignment
            pkg = {
                "project": {"title": "Adaptive 6-Track Test", "aspect_ratio": "16:9", "montage": {"beat_map": {"fps": 30, "beats_s": [0.5, 2.0]}}},
                "blocks": [
                    {"block_id": 1, "duration_s": 3.0, "shots": [{"dialogue_ar": "افتتاحية مشوقة"}]},
                    {"block_id": 2, "duration_s": 4.0, "shots": [{"dialogue_ar": "تفاصيل المشهد الثاني"}]},
                ],
            }
            otio_path = Path(td) / "timeline_6track.otio"
            res_otio = nle_exp.export_opentimelineio_otio(pkg, str(otio_path))
            self.assertEqual(res_otio["tracks"], 6)
            otio_doc = json.loads(otio_path.read_text(encoding="utf-8"))
            track_names = [t["name"] for t in otio_doc["tracks"]["children"]]
            self.assertEqual(
                track_names,
                ["V1_Primary_Footage", "V2_B_Roll", "V3_Typography_and_Icons", "A1_Voiceover", "A2_Music_Ducked", "A3_SFX"],
            )
            broll_schemas = [c["OTIO_SCHEMA"] for c in otio_doc["tracks"]["children"][1]["children"]]
            self.assertIn("Gap.1", broll_schemas)
            self.assertIn("Clip.2", broll_schemas)

            # Safe NVENC probe rejects < 256px and succeeds dry-run at 320x320
            with self.assertRaises(ValueError):
                aicv.probe_hardware_video_encoder(min_width=128, min_height=128, dry_run=True)
            probe = aicv.probe_hardware_video_encoder(min_width=320, min_height=320, dry_run=True)
            self.assertEqual(probe["probe_dimensions"], "320x320")
            self.assertEqual(probe["selected_encoder"], "libx264")

    def test_arabic_shaping_vault_firewall_and_fft_quarantine(self) -> None:
        shaped = aicv.shape_arabic_zero_disconnect("مشروع الأمل 2026 بلا حدود")
        self.assertIn('<bdi dir="ltr">2026</bdi>', shaped["html_harfbuzz_primary"])
        self.assertTrue(shaped["zero_disconnect_verified"])

        # Uiverse allowed in tech_saas, blocked in sacred & Case A
        ui_ok = aicv.compile_uiverse_and_rtl_motion_recipe("rotating_conic_border_beam", "tech_saas_real_ui_launch")
        self.assertTrue(ui_ok["uiverse_allowed"])
        ui_ban = aicv.compile_uiverse_and_rtl_motion_recipe("rotating_conic_border_beam", "sacred_elegy_or_khutbah")
        self.assertTrue(ui_ban["blocked_by_firewall"])

        # Pro-editor paper reset allowed in cultural_event_coverage, blocked in academic_stem_capstone
        arch_ok = aicv.compile_pro_editor_visual_archetype("archetype_b_luminance_inversion_editorial_paper", "cultural_event_coverage")
        self.assertTrue(arch_ok["allowed"])
        arch_ban = aicv.compile_pro_editor_visual_archetype("archetype_b_luminance_inversion_editorial_paper", "academic_stem_capstone")
        self.assertTrue(arch_ban["blocked_by_firewall"])

        # FFT noise quarantine: forbidden on standard musical production & when real WAV exists
        with tempfile.TemporaryDirectory(prefix="cf_fft_") as td:
            wav_p = Path(td) / "soft_air.wav"
            with self.assertRaises(ValueError):
                aicv.synthesize_music_free_fft_sfx("soft_air", str(wav_p), music_policy="standard")
            with self.assertRaises(ValueError):
                aicv.synthesize_music_free_fft_sfx("soft_air", str(wav_p), music_policy="vocal_or_no_music_only", real_wav_available=True)
            ok_sfx = aicv.synthesize_music_free_fft_sfx("soft_air", str(wav_p), music_policy="vocal_or_no_music_only", real_wav_available=False)
            self.assertTrue(wav_p.is_file())
            self.assertFalse(ok_sfx["uses_sine_wave"])

    def test_registries_privacy_and_cli_mcp_parity(self) -> None:
        open_reg = aicv.load_open_creative_assets_registry()
        self.assertGreaterEqual(len(open_reg["motion_and_ui_repos"]), 4)
        self.assertGreaterEqual(len(open_reg["open_creative_directories"]), 10)

        pro_reg = aicv.load_arabic_pro_editor_visual_presets()
        self.assertEqual(len(pro_reg["six_core_foundations"]), 6)
        self.assertEqual(len(pro_reg["four_applied_archetypes"]), 4)

        # CLI parity
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "lint_package.py"),
                "assets-index-route",
                "--modality",
                "audio_first",
                "--genre",
                "sacred_elegy_or_khutbah",
                "--sheet-mode",
                "domain_locked_preset",
                "--delivery",
                "16:9_master_mp4",
                "--probe-encoder",
                "--dry-run-probe",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        cli_out = json.loads(proc.stdout)
        self.assertTrue(cli_out["adaptive_plan"]["formal_logic_audit"]["passed"])
        self.assertTrue(cli_out["adaptive_plan"]["layer1_intake"]["render_mp4"])
        self.assertFalse(cli_out["adaptive_plan"]["layer4_audio_pacing_post"]["allow_competing_music"])

        # MCP #51 parity
        mcp_out = craft_stdio_server.dispatch_tool_call(
            "cineflow_assets_index_and_creative_vault",
            {
                "entry_modality": "idea_or_script_first",
                "genre": "tech_saas_real_ui_launch",
                "sheet_mode": "bespoke_ai_sheet_case_b",
                "delivery_target": "dual_mp4_plus_10nle",
                "component_id": "rotating_conic_border_beam",
                "shape_text": "إطلاق 2026",
            },
        )
        self.assertTrue(mcp_out["adaptive_plan"]["formal_logic_audit"]["passed"])
        self.assertTrue(mcp_out["uiverse_motion_recipe"]["uiverse_allowed"])

        # Privacy leak scan (RULE #1)
        leak_res = scan_privacy_leaks(ROOT_DIR)
        self.assertTrue(leak_res.get("clean", leak_res.get("leak_count", 0) == 0), msg=f"Privacy leak: {leak_res}")


if __name__ == "__main__":
    unittest.main()
