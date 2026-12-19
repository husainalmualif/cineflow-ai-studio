#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit and integration tests for `academic-project-videos` v1.0.0."""

from __future__ import annotations

import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from typing import List

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import academic_video_engine as ave  # noqa: E402

EXPECTED_13_SKILLS = {
    "manim-composer",
    "manimce-best-practices",
    "beautiful-mermaid",
    "d3-viz",
    "chart-animation",
    "animated-infographic",
    "frametell-story-pages",
    "arabic-html-presentation",
    "slideshow",
    "course-editor",
    "explainer-producer",
    "explainer-video",
    "hyperframes",
}


class TestAcademicProjectVideos(unittest.TestCase):
    """Comprehensive tests for `academic_video_engine` and skill artifacts."""

    def test_all_modes_and_formats_plan(self) -> None:
        """All 4 modes x 2 formats x 2 languages generate valid Mayer-checked plans."""
        modes = (
            "school_presentation",
            "graduation_capstone",
            "research_explainer",
            "stem_formula_walkthrough",
        )
        for mode in modes:
            for fmt in ("16:9", "9:16"):
                for lang in ("ar", "en"):
                    plan = ave.build_academic_plan(mode, fmt=fmt, lang=lang, duration_s=18.0)
                    self.assertEqual(plan["skill"], "academic-project-videos")
                    self.assertEqual(plan["credits_spent"], 0)
                    self.assertEqual(plan["fps"], 30)
                    if fmt == "16:9":
                        self.assertEqual((plan["width"], plan["height"]), (1920, 1080))
                    else:
                        self.assertEqual((plan["width"], plan["height"]), (1080, 1920))
                        self.assertEqual(plan["zones"]["hook"]["anchor_x"], 510)
                        self.assertEqual(plan["zones"]["caption"]["anchor_x"], 510)

                    # Verify all 6 Mayer checks pass
                    checks = plan["mayer_checks"]
                    self.assertEqual(
                        set(checks.keys()),
                        {
                            "segmenting",
                            "redundancy_modality",
                            "spatial_contiguity",
                            "temporal_contiguity",
                            "coherence",
                            "signaling",
                        },
                    )
                    for cname, cdata in checks.items():
                        self.assertTrue(cdata["passed"], f"{mode} {fmt} {cname} failed: {cdata}")

                    # Verify <= 2 Arabic font families & 70/20/10 lock
                    lock = plan["cognitive_style_lock"]
                    self.assertEqual(lock["ratio"], "70/20/10")
                    self.assertLessEqual(lock["arabic_family_count"], 2)
                    self.assertTrue(lock["zero_credit_default"])

    def test_bidi_equation_and_metric_isolation(self) -> None:
        """Equations, p-values, units, and URLs are wrapped in LRI..PDI or <bdi dir='ltr'>."""
        sample = "نحسب الطاقة وفق Q = m * c * dT بنسبة 98.4% عند p < 0.05 ومعامل R^2 = 0.94 راجع https://example.org/paper"
        ass_iso = ave.isolate_bidi_tokens(sample, html=False)
        self.assertIn(f"{ave.LRI}Q = m * c * dT{ave.PDI}", ass_iso)
        self.assertIn(f"{ave.LRI}98.4%{ave.PDI}", ass_iso)
        self.assertIn(f"{ave.LRI}p < 0.05{ave.PDI}", ass_iso)
        self.assertIn(f"{ave.LRI}R^2 = 0.94{ave.PDI}", ass_iso)
        self.assertIn(f"{ave.LRI}https://example.org/paper{ave.PDI}", ass_iso)

        bursts = ave.partition_rtl_bursts(
            "سجلت المجموعة التكيفية استقرارًا بلغ 94% ومعامل ارتباط R^2 = 0.94.",
            max_words_per_line=4,
            max_chars_per_line=20,
            max_lines=2,
        )
        self.assertGreaterEqual(len(bursts), 2)
        for burst in bursts:
            self.assertLessEqual(len(burst), 2)

        html_iso = ave.isolate_bidi_tokens(sample, html=True)
        self.assertIn('<bdi dir="ltr">Q = m * c * dT</bdi>', html_iso)
        self.assertIn('<bdi dir="ltr">p < 0.05</bdi>', html_iso)

        rtl_ass = ave.format_rtl_ass_text("نتائج p < 0.05 — بدقة 94%", lang="ar")
        self.assertNotIn("—", rtl_ass)
        self.assertIn(ave.RLE, rtl_ass)
        self.assertIn(ave.PDF, rtl_ass)
        self.assertIn(ave.LRI, rtl_ass)

    def test_13_skill_zero_collision_delegation(self) -> None:
        """Delegated ecosystem covers all 13 installed educational skills with zero collisions."""
        deleg = ave.select_delegated_skills("stem_formula_walkthrough")
        self.assertTrue(deleg["zero_collision_verified"])
        self.assertEqual(deleg["coordinator"], "academic-project-videos")
        matrix_names = {item["skill"] for item in deleg["ecosystem_matrix"]}
        self.assertEqual(matrix_names, EXPECTED_13_SKILLS)
        self.assertNotIn("academic-project-videos", matrix_names)
        primary_names = {item["skill"] for item in deleg["primary"]}
        self.assertIn("manim-composer", primary_names)
        self.assertIn("manimce-best-practices", primary_names)

    def test_gate2_credit_lock(self) -> None:
        """GATE 2 credit estimator spends 0 credits and enforces explicit approval."""
        plan = ave.build_academic_plan("graduation_capstone", fmt="16:9", lang="ar")
        zero_quote = ave.estimate_gate2_credits(plan, ai_clip_count=0)
        self.assertEqual(zero_quote["credits_spent"], 0)
        self.assertEqual(zero_quote["estimated_credits"], 0)
        self.assertEqual(zero_quote["gate_status"], "ZERO_CREDIT_PROCEDURAL_READY")
        self.assertTrue(zero_quote["requires_explicit_user_approval"])

        paid_quote = ave.estimate_gate2_credits(plan, resolution="720p", ai_clip_count=2, ai_clip_duration_s=5.0)
        self.assertEqual(paid_quote["credits_spent"], 0)
        self.assertEqual(paid_quote["estimated_credits"], 30)
        self.assertEqual(paid_quote["gate_status"], "BLOCKED_PENDING_GATE_2_APPROVAL")
        self.assertTrue(paid_quote["requires_explicit_user_approval"])

    def test_ass_srt_and_html_preview_generation(self) -> None:
        """ASS, SRT, and HTML5 preview files are generated cleanly without rendering heavy video."""
        plan = ave.build_academic_plan("school_presentation", fmt="9:16", lang="ar", duration_s=15.0)
        self.assertTrue(plan["quiz_beat"]["enabled"])
        self.assertGreaterEqual(plan["quiz_beat"]["thinking_interval_s"], 4.0)
        self.assertLessEqual(plan["quiz_beat"]["thinking_interval_s"], 6.0)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ass_p = tmp / "captions.ass"
            srt_p = tmp / "captions.srt"
            html_p = tmp / "preview.html"
            res = ave.build_academic_ass_and_srt(plan, ass_out=ass_p, srt_out=srt_p)
            ave._build_html_preview(plan, html_p)  # pylint: disable=protected-access

            self.assertGreater(res["event_count"], 5)
            ass_txt = ass_p.read_text(encoding="utf-8")
            self.assertIn("PlayResX: 1080", ass_txt)
            self.assertIn("PlayResY: 1920", ass_txt)
            self.assertIn(ave.LRI, ass_txt)

            html_txt = html_p.read_text(encoding="utf-8")
            self.assertIn('dir="rtl"', html_txt)
            self.assertIn('<bdi dir="ltr">', html_txt)
            self.assertIn("letter-spacing: 0", html_txt)

    def test_cli_plan_and_estimate_gate2(self) -> None:
        """CLI subcommands `plan` and `estimate-gate2` succeed cleanly with JSON output."""
        script = SCRIPTS_DIR / "academic_video_engine.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            plan_out = Path(tmpdir) / "plan.json"
            proc_plan = subprocess.run(
                [sys.executable, str(script), "plan", "--mode", "research_explainer", "--format", "16:9", "--lang", "ar", "--out", str(plan_out)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
                timeout=30,
            )
            self.assertEqual(proc_plan.returncode, 0, proc_plan.stderr)
            loaded = json.loads(plan_out.read_text(encoding="utf-8"))
            self.assertEqual(loaded["mode"], "research_explainer")

            proc_gate = subprocess.run(
                [sys.executable, str(script), "estimate-gate2", "--mode", "research_explainer", "--ai-clips", "1", "--resolution", "360p", "--clip-duration", "6"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
                timeout=30,
            )
            self.assertEqual(proc_gate.returncode, 0, proc_gate.stderr)
            gate_json = json.loads(proc_gate.stdout)
            self.assertEqual(gate_json["estimated_credits"], 6)
            self.assertTrue(gate_json["requires_explicit_user_approval"])

    def test_zero_private_leaks_in_skill_tree(self) -> None:
        """Verify zero private OS paths, local usernames, or local folder names exist."""
        # Build regexes dynamically so this test file never self-matches
        u_prefix = "C:" + "\\" + "Users" + "\\"
        p_user = "/" + "Users" + "/"
        d_tok = "Desk" + "top"
        a_folder = "\u0645\u0647\u0627\u0631\u062a\u064a"
        t_tok = "TYPO" + "GRAPHY"
        patterns: List[re.Pattern[str]] = [
            re.compile(re.escape(u_prefix)),
            re.compile(re.escape(p_user)),
            re.compile(re.escape(d_tok), re.I),
            re.compile(re.escape(a_folder)),
            re.compile(re.escape(t_tok)),
        ]
        exts = {".md", ".py", ".json"}
        for path in SKILL_ROOT.rglob("*"):
            if "__pycache__" in path.parts or not path.is_file() or path.suffix.lower() not in exts:
                continue
            txt = path.read_text(encoding="utf-8", errors="replace")
            for pat in patterns:
                self.assertIsNone(pat.search(txt), f"Privacy leak {pat.pattern} found in {path}")

    def test_render_academic_demo_rgba_and_lufs_targets(self) -> None:
        """Verify academic RGBA Chromium rendering, zero libass burn-in, glass blur, and -14/-20 LUFS."""
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            self.skipTest("ffmpeg and ffprobe required")
        if ave._art_comp is None or not ave._art_comp.find_headless_browser():
            self.skipTest("Headless browser + art_direction_compositor required for RGBA render test")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            res_syn = ave.render_academic_demo(
                "stem_formula_walkthrough",
                fmt="16:9",
                lang="ar",
                duration_s=8.0,
                out_dir=tmp / "syn",
                overlay_engine="rgba",
                backing_mode="swiss_editorial_card",
            )
            self.assertTrue(res_syn["passed"], res_syn)
            self.assertEqual(res_syn["credits_spent"], 0)
            self.assertEqual(res_syn["overlay_engine"], "rgba_chromium_canvas")
            self.assertGreater(res_syn["rgba_overlay_count"], 0)
            self.assertGreater(res_syn["glass_regions_count"], 0)
            self.assertTrue(res_syn["glass_blur_applied"])
            self.assertEqual(res_syn["target_lufs"], -14.0)
            self.assertAlmostEqual(res_syn["ebur128"]["integrated_lufs"], -14.0, delta=1.2)
            self.assertLessEqual(res_syn["ebur128"]["true_peak_dbtp"], -1.5)
            self.assertTrue(Path(res_syn["mp4_path"]).is_file())

            # Spoken narration WAV path targets -20.0 LUFS
            spoken_wav = tmp / "spoken.wav"
            with wave.open(str(spoken_wav), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(48000)
                buf = bytearray()
                for idx in range(48000 * 6):
                    env = 0.6 + 0.4 * math.sin(2.0 * math.pi * 2.5 * idx / 48000.0)
                    val = int(11000 * env * math.sin(2.0 * math.pi * 210.0 * idx / 48000.0))
                    buf.extend(struct.pack("<h", val))
                wf.writeframes(bytes(buf))

            res_sp = ave.render_academic_demo(
                "research_explainer",
                fmt="16:9",
                lang="ar",
                duration_s=6.0,
                out_dir=tmp / "spoken",
                audio_path=spoken_wav,
                overlay_engine="rgba",
                backing_mode="frosted_glass_pill",
            )
            self.assertTrue(res_sp["passed"], res_sp)
            self.assertEqual(res_sp["overlay_engine"], "rgba_chromium_canvas")
            self.assertEqual(res_sp["target_lufs"], -20.0)
            self.assertAlmostEqual(res_sp["ebur128"]["integrated_lufs"], -20.0, delta=1.2)
            self.assertLessEqual(res_sp["ebur128"]["true_peak_dbtp"], -1.5)


if __name__ == "__main__":
    unittest.main()
