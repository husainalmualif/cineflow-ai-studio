#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive pure-stdlib unittest suite for psychological-metaphor-reels v2.1.0."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import audit_reel  # noqa: E402
import domain_catalog  # noqa: E402
import motion_layers  # noqa: E402
import safe_zone_ass  # noqa: E402
import sfx_and_audio_master  # noqa: E402


class TestDomainCatalogAndGates(unittest.TestCase):
    """Tests for domain catalog specs, safe-zone geometry, Gate 1B, and Gate 2."""

    EXPECTED_DOMAINS = (
        "psychology",
        "technology",
        "history",
        "society",
        "stories",
        "economics",
        "science_cosmos",
        "philosophy_models",
        "mystery_forensics",
    )

    def test_nine_domains_and_font_budget(self) -> None:
        """Verify all 9 domains satisfy font budget, palette, act count, and diacritic rules."""
        self.assertEqual(len(domain_catalog.DOMAINS), 9)
        for did in self.EXPECTED_DOMAINS:
            self.assertIn(did, domain_catalog.DOMAINS)
            dom = domain_catalog.get_domain(did)
            ok, errs = domain_catalog.validate_domain_font_budget(dom)
            self.assertTrue(ok, f"Domain {did} failed font/BPM validation: {errs}")
            self.assertLessEqual(len(dom["fonts"]["arabic_families"]), 2)
            self.assertEqual(len(dom["palette"]), 5)
            self.assertEqual(len(dom["acts"]), 4)
            for act in dom["acts"]:
                ratio = domain_catalog.compute_diacritic_ratio(act["tts_text"])
                self.assertGreaterEqual(
                    ratio,
                    0.85,
                    f"Domain {did} Act {act['act']} diacritic ratio {ratio} < 0.85",
                )

    def test_safe_zone_geometry_constants(self) -> None:
        """Verify 1080x1920 canvas, universal box, text box, and zone boundary constants."""
        sz = domain_catalog.SAFE_ZONE_SPEC
        self.assertEqual(sz["canvas_width"], 1080)
        self.assertEqual(sz["canvas_height"], 1920)
        self.assertEqual(sz["optical_center_x"], 510)
        self.assertEqual(sz["universal_box"]["x_min"], 60)
        self.assertEqual(sz["universal_box"]["x_max"], 960)
        self.assertEqual(sz["universal_box"]["y_min"], 252)
        self.assertEqual(sz["universal_box"]["y_max"], 1532)
        self.assertEqual(sz["text_box"]["x_min"], 105)
        self.assertEqual(sz["text_box"]["x_max"], 915)
        self.assertEqual(sz["text_box"]["max_width"], 810)
        self.assertEqual(sz["zones"]["hook"]["y_min"], 276)
        self.assertEqual(sz["zones"]["hook"]["y_max"], 560)
        self.assertEqual(sz["zones"]["focal"]["y_min"], 570)
        self.assertEqual(sz["zones"]["focal"]["y_max"], 1110)
        self.assertEqual(sz["zones"]["caption"]["y_min"], 1130)
        self.assertEqual(sz["zones"]["caption"]["y_max"], 1480)

    def test_gate1b_and_gate2_estimator(self) -> None:
        """Verify Gate 1B feasibility limits and Gate 2 credit pricing calculations."""
        # 7 Arabic words in 4.0s violates both 5.0s floor for 6-9 words (and 1.75 wps)
        bad_floor = domain_catalog.check_shot_feasibility("كلمة أولى ثانية ثالثة رابعة خامسة سادسة", 4.0)
        self.assertFalse(bad_floor["passed"])

        # > 2.0 wps fails
        too_fast = domain_catalog.check_shot_feasibility("واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة", 3.5)
        self.assertFalse(too_fast["passed"])

        # > 2 prop actions fails
        too_many_props = domain_catalog.check_shot_feasibility("كلمة واحدة", 5.0, prop_actions=3)
        self.assertFalse(too_many_props["passed"])

        # Negative emitter guard warns
        neg_prompt = domain_catalog.check_shot_feasibility(
            "اختبار قصير",
            5.0,
            visual_prompt="Clean dark room with no flames and no smoke",
        )
        self.assertTrue(neg_prompt["passed"])
        self.assertTrue(len(neg_prompt["warnings"]) >= 1)

        # GATE 2 pricing: 360p (12s -> 10 + 2*2 = 14) and 720p (12s -> 30 + 6*2 = 42)
        est_360 = domain_catalog.estimate_omni_gate2_credits(
            [{"duration_s": 12, "spoken_text": "نص قصير واضح", "prop_actions": 1}],
            resolution="360p",
            upscale_720p=True,
        )
        self.assertEqual(est_360["total_credits"], 16)  # 14 + 2 (upscale > 10s)
        self.assertTrue(est_360["requires_explicit_user_approval"])

        est_720 = domain_catalog.estimate_omni_gate2_credits(
            [{"duration_s": 10, "spoken_text": "نص قصير واضح", "prop_actions": 1}],
            resolution="720p",
            upscale_720p=True,
        )
        self.assertEqual(est_720["total_credits"], 30)  # 0 cr upscale for <= 10s


class TestSafeZoneAssAndFonts(unittest.TestCase):
    """Tests for ASS/SRT safe-zone wrapping, Arabic font guards, and vault checks."""

    def test_rtl_wrapping_and_font_guards(self) -> None:
        """Verify em-dash sanitization, Aref Ruqaa ZWJ guard, and Zunburk auto-swap."""
        # Em-dash sanitized
        self.assertEqual(safe_zone_ass.sanitize_em_dash("الفكرة—الأولى"), "الفكرة · الأولى")

        # Aref Ruqaa 'ة' ZWJ guard inserted after connecting letter
        guarded = safe_zone_ass.apply_aref_ruqaa_zwj_guard("حكمة رائعة")
        self.assertIn("\u200Dة", guarded)
        # Non-connecting letter before 'ة' should not insert ZWJ
        non_conn = safe_zone_ass.apply_aref_ruqaa_zwj_guard("حياة")
        self.assertNotIn("\u200Dة", non_conn)

        # TS Zunburk VF '-ين' auto-swap
        res = safe_zone_ass.build_ass_and_srt(
            [{"text": "أسرار البراكين", "start_s": 0.0, "end_s": 2.5, "zone": "hook"}],
            domain_id="stories",
        )
        self.assertTrue(any("Zunburk" in w for w in res["warnings"]))
        self.assertIn("HookZunburkSafe", res["ass_text"])
        self.assertIn(safe_zone_ass.RLE, res["ass_text"])
        self.assertIn(safe_zone_ass.PDF, res["ass_text"])

    def test_strict_104px_floor_and_clause_splitting(self) -> None:
        """Verify sub-104px rejections, unbreakable token errors, and multi-burst splitting."""
        # Reject sub-104px burst size
        with self.assertRaises(ValueError):
            safe_zone_ass.build_ass_and_srt(
                [{"text": "كلمة", "start_s": 0.0, "end_s": 2.0, "zone": "caption", "font_size_px": 96}],
                domain_id="technology",
            )

        # Reject unbreakable overflowing single token
        with self.assertRaises(ValueError):
            safe_zone_ass.partition_burst_text("أبجدهوزحطيكلمنسعفصقرشتثخذضظغ", font_size_px=116)

        # Multi-word clause splits into shorter bursts rather than shrinking below 104px
        res = safe_zone_ass.build_ass_and_srt(
            [
                {
                    "text": "هذه جملة عربية طويلة جداً تنقسم إلى دفعات متتابعة",
                    "start_s": 0.0,
                    "end_s": 6.0,
                    "zone": "caption",
                }
            ],
            domain_id="psychology",
        )
        self.assertGreaterEqual(res["event_count"], 2)
        for ev in res["events"]:
            self.assertGreaterEqual(ev["font_size_px"], 104)
            self.assertLessEqual(len(ev["lines"]), 2)

    def test_pixel_rendered_ass_safe_zone_bbox(self) -> None:
        """Verify pixel-rendered ASS subtitle bounding boxes remain inside safe zone."""
        with tempfile.TemporaryDirectory() as tmp:
            ass_file = Path(tmp) / "test_safe.ass"
            safe_zone_ass.build_ass_and_srt(
                [
                    {"text": "سُرْعَةٌ مُضَاعَفَةٌ", "start_s": 0.0, "end_s": 2.0, "zone": "hook"},
                    {"text": "تَوْزِيعُ الذَّاكِرَةِ بِدِقَّةٍ", "start_s": 2.0, "end_s": 4.0, "zone": "caption"},
                    {"text": "الْحَقِيقَةُ هُنَا", "start_s": 4.0, "end_s": 5.5, "zone": "tactical_center_drop"},
                ],
                domain_id="technology",
                ass_out=ass_file,
            )
            audit = safe_zone_ass.audit_ass_safe_zone(ass_file)
            self.assertTrue(audit["passed"], f"ASS safe zone violations: {audit['violations']}")
            self.assertGreaterEqual(audit["checked_frames"], 3)
            for fr in audit["frames"]:
                bb = fr["bbox"]
                self.assertGreaterEqual(bb["x_min"], 60)
                self.assertLessEqual(bb["x_max"], 960)
                self.assertGreaterEqual(bb["y_min"], 252)
                self.assertLessEqual(bb["y_max"], 1532)

    def test_font_vault_static_and_libass_resolution(self) -> None:
        """Verify static font vault checks and libass font resolution pass without fallbacks."""
        report = audit_reel.check_font_vault()
        self.assertTrue(report["passed"], f"Font vault audit failed: {report}")
        self.assertEqual(report["fvar_failures"], [])
        self.assertEqual(report["fallback_hits"], [])
        self.assertGreaterEqual(report["disk_font_count"], 20)


class TestAudioMotionAndForensics(unittest.TestCase):
    """Tests for SFX synthesis, EBU R128 mastering, motion layers, 0.65x slicing, and CLI."""

    def test_all_12_sfx_and_ebur128_master_with_and_without_vo(self) -> None:
        """Verify all 12 SFX cues synthesize cleanly and EBU R128 mastering hits targets."""
        self.assertEqual(len(sfx_and_audio_master.SUPPORTED_SFX), 12)
        for sfx_name in sfx_and_audio_master.SUPPORTED_SFX:
            l_buf, r_buf = sfx_and_audio_master.synthesize_sfx_samples(sfx_name)
            self.assertGreater(len(l_buf), 1000)
            self.assertEqual(len(l_buf), len(r_buf))

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            # 1. Instrumental mode (no --vo)
            inst_wav = tdir / "inst_master.wav"
            rep_inst = sfx_and_audio_master.build_domain_audio_master("psychology", 6.0, inst_wav)
            self.assertEqual(rep_inst["vo_mode"], "instrumental_no_ducking")
            self.assertTrue(rep_inst["master"]["passed"], f"Inst master failed: {rep_inst}")
            self.assertAlmostEqual(rep_inst["master"]["post"]["integrated_lufs"], -14.4, delta=0.2)
            self.assertLessEqual(rep_inst["master"]["post"]["true_peak_dbtp"], -1.5)

            # 2. VO-present mode (--vo ducking + 1.5-3.5kHz notch)
            sr = 48000
            vo_n = sr * 6
            vo_l = [
                (0.28 * math.sin(2.0 * math.pi * 190.0 * (i / sr)) if (sr <= i <= sr * 4) else 0.0)
                for i in range(vo_n)
            ]
            vo_wav = tdir / "vo_synth.wav"
            sfx_and_audio_master.write_stereo_wav(vo_wav, vo_l, vo_l)

            vo_master = tdir / "vo_master.wav"
            rep_vo = sfx_and_audio_master.build_domain_audio_master("psychology", 6.0, vo_master, vo_wav=vo_wav)
            self.assertEqual(rep_vo["vo_mode"], "vo_ducked_eq")
            self.assertTrue(rep_vo["master"]["passed"], f"VO master failed: {rep_vo}")
            self.assertAlmostEqual(rep_vo["master"]["post"]["integrated_lufs"], -14.4, delta=0.2)
            self.assertLessEqual(rep_vo["master"]["post"]["true_peak_dbtp"], -1.5)

    def test_motion_layers_render_and_track_a_filtergraph(self) -> None:
        """Verify Track A filtergraphs and procedural motion video rendering dimensions."""
        fg_hdr = motion_layers.build_track_a_clip_filtergraph(target_fps=30, is_hdr=True, placement="cover")
        self.assertIn("tonemap=hable", fg_hdr)
        self.assertIn("scale=1080:1920", fg_hdr)
        self.assertIn("drawbox=", fg_hdr)

        fg_card = motion_layers.build_track_a_clip_filtergraph(target_fps=24, is_hdr=False, placement="focal_card")
        self.assertIn("scale=810:540", fg_card)

        with tempfile.TemporaryDirectory() as tmp:
            out_mp4 = Path(tmp) / "motion_test.mp4"
            res = motion_layers.render_procedural_motion_video(
                "economics",
                duration_s=2.0,
                out_mp4=out_mp4,
                fps=30,
                debug_safe_zone=True,
            )
            self.assertTrue(out_mp4.exists())
            self.assertEqual(res["width"], 1080)
            self.assertEqual(res["height"], 1920)
            self.assertEqual(res["total_frames"], 60)

    def test_065x_phoneme_slicer(self) -> None:
        """Verify 0.65x phoneme forensic slicer splits turns and scales durations accurately."""
        sr = 48000
        # 2 active speech turns separated by 0.6s silence
        samples = [0.0] * (sr * 4)
        for i in range(int(0.3 * sr), int(1.3 * sr)):
            samples[i] = 0.25 * math.sin(2.0 * math.pi * 220.0 * (i / sr))
        for i in range(int(2.0 * sr), int(3.0 * sr)):
            samples[i] = 0.25 * math.sin(2.0 * math.pi * 260.0 * (i / sr))

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            src_wav = tdir / "speech_turns.wav"
            sfx_and_audio_master.write_stereo_wav(src_wav, samples, samples)
            out_dir = tdir / "sliced_065x"
            rep = audit_reel.slice_speech_065x(src_wav, out_dir)
            self.assertEqual(rep["turn_count"], 2)
            for turn in rep["turns"]:
                p100 = Path(turn["wav_100x"])
                p065 = Path(turn["wav_065x"])
                self.assertTrue(p100.exists())
                self.assertTrue(p065.exists())
                with wave.open(str(p100), "rb") as w1, wave.open(str(p065), "rb") as w2:
                    d1 = w1.getnframes() / w1.getframerate()
                    d2 = w2.getnframes() / w2.getframerate()
                    self.assertAlmostEqual(d2 / d1, 1.0 / 0.65, delta=0.08)

    def test_leak_scan_clean_on_skill_root(self) -> None:
        """Verify privacy leak scan reports zero findings on the skill root directory."""
        res = audit_reel.run_leak_scan([SKILL_ROOT])
        self.assertTrue(res["passed"], f"Leak scan failed: {res['findings']}")

    def test_rtl_shaping_linter_and_fallback_spec(self) -> None:
        """Verify RTL code linter rules, domain ASS checks, and empty-registry fallback."""
        bad_html = '<div style="letter-spacing: 2px;">عربي</div><script>el.innerText.split(\'\')</script>'
        bad_rep = audit_reel.lint_rtl_code(bad_html, filename="bad.html")
        self.assertFalse(bad_rep["passed"])
        rules = {iss["rule"] for iss in bad_rep["issues"]}
        self.assertIn("AR_LETTER_SPACING_NONZERO", rules)
        self.assertIn("AR_CHAR_SPLIT_ANIMATION", rules)
        self.assertIn("AR_MISSING_RTL_DIR", rules)

        good_html = '<div dir="rtl" lang="ar" style="letter-spacing: 0; line-height: 1.6;">نص عربي سليم</div>'
        good_rep = audit_reel.lint_rtl_code(good_html, filename="good.html")
        self.assertTrue(good_rep["passed"], f"Good RTL HTML flagged: {good_rep['issues']}")

        rtl_all = audit_reel.check_rtl_shaping()
        self.assertTrue(rtl_all["passed"], f"Domain ASS RTL check failed: {rtl_all}")
        self.assertEqual(rtl_all["checked_count"], 9)

        # Fallback resolution works cleanly even with an empty font registry dict
        empty_reg = {"fonts_dir": "", "disk_font_count": 0, "by_slug": {}, "registry_by_slug": {}, "fallback_map": {}}
        remapped = domain_catalog.resolve_font_asset(
            {"family": "TS Zunburk VF", "ass_fontname": "TS Zunburk VF Black", "ass_bold": 0, "fontfile": "TSZunburkVF-Black.ttf"},
            registry=empty_reg,
        )
        self.assertTrue(remapped["remapped"])
        self.assertEqual(remapped["fontfile"], "Marhey-Bold.ttf")
        self.assertEqual(remapped["family"], "Marhey")

    def test_cli_plan_and_estimate_gate2(self) -> None:
        """Verify `reel_engine.py` CLI `plan` and `estimate-gate2` JSON outputs."""
        engine = SCRIPTS_DIR / "reel_engine.py"
        p_res = subprocess.run(
            [sys.executable, str(engine), "plan", "--domain", "mystery_forensics", "--duration", "24"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        bp = json.loads(p_res.stdout)
        self.assertEqual(bp["domain"]["id"], "mystery_forensics")
        self.assertEqual(bp["duration_s"], 24.0)

        g2_res = subprocess.run(
            [sys.executable, str(engine), "estimate-gate2", "--domain", "science_cosmos", "--resolution", "360p"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        g2 = json.loads(g2_res.stdout)
        self.assertEqual(g2["gate"], "GATE_2_CREDIT_APPROVAL_REQUIRED")
        self.assertTrue(g2["requires_explicit_user_approval"])
        self.assertGreater(g2["total_credits"], 0)


if __name__ == "__main__":
    unittest.main()
