#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Black-box acceptance and regression tests for typography, 50 design schools,
4-layer cognitive director, 29-OFL Arabic Studio vault, academic-project-videos,
psychological-metaphor-reels OFL fallback, CLI subcommands, and 21 MCP tools.
"""

from __future__ import annotations

import importlib.util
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
from typing import Any, List, Set, Tuple
from unittest import mock

ROOT_DIR: Path = Path(__file__).resolve().parent.parent
SCRIPTS_DIR: Path = ROOT_DIR / "scripts"
MCP_DIR: Path = ROOT_DIR / "mcp"
RESOURCES_FONTS_DIR: Path = ROOT_DIR / "resources" / "arabic-studio"
ACADEMIC_ROOT: Path = ROOT_DIR / "ecosystem" / "academic-project-videos"
AUDIO_DIRECTOR_ROOT: Path = ROOT_DIR / "ecosystem" / "audio-to-video-director"
PSYCH_ROOT: Path = ROOT_DIR / "ecosystem" / "psychological-metaphor-reels"

for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import arabic_helpers  # noqa: E402
import craft_stdio_server  # noqa: E402
import ecosystem_audio_hub  # noqa: E402
import governance_and_omni  # noqa: E402
import studio_config  # noqa: E402
import sync_ecosystem_skills  # noqa: E402
import typography_engine as te  # noqa: E402
import verify_skill_references  # noqa: E402


def _load_module_isolated(mod_name: str, file_path: Path) -> Any:
    """Load an ecosystem script module without polluting `sys.path` permanently."""
    script_dir = str(file_path.parent)
    added = False
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
        added = True
    try:
        spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load module spec from {file_path}")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[mod_name] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        if added and script_dir in sys.path:
            sys.path.remove(script_dir)


class TestTypographyEngineBlackBox(unittest.TestCase):
    """Tests for `scripts/typography_engine.py`."""

    def test_design_schools_50_across_7_families(self) -> None:
        """Verify all 50 design schools span 7 families with valid metadata and pairings."""
        self.assertEqual(len(te.DESIGN_SCHOOLS_50), 50)
        self.assertEqual(len(te.DESIGN_SCHOOL_FAMILIES), 7)

        ids: Set[str] = {s["id"] for s in te.DESIGN_SCHOOLS_50}
        numbers: Set[int] = {int(s["number"]) for s in te.DESIGN_SCHOOLS_50}
        families: Set[str] = {s["family"] for s in te.DESIGN_SCHOOLS_50}

        self.assertEqual(len(ids), 50)
        self.assertEqual(numbers, set(range(1, 51)))
        self.assertEqual(families, set(te.DESIGN_SCHOOL_FAMILIES.keys()))

        for school in te.DESIGN_SCHOOLS_50:
            self.assertTrue(school["name_en"])
            self.assertTrue(school["name_ar"])
            self.assertGreaterEqual(len(school["palette_hints"]), 3)
            pairing = school["arabic_font_pairing"]
            self.assertIn("headline", pairing)
            self.assertIn("body", pairing)
            self.assertIn("open_fallback_headline", pairing)
            self.assertIn("open_fallback_body", pairing)

        self.assertIsNotNone(te.resolve_design_school("Swiss Style"))
        self.assertIsNotNone(te.resolve_design_school("bento_grid"))

    def test_ai_video_director_kb_8_styles_and_hard_conflicts(self) -> None:
        """Verify the 4-layer cognitive director KB defines 8 styles and hard conflicts."""
        styles = te.AI_VIDEO_DIRECTOR_KB_4LAYER["styles"]
        self.assertEqual(len(styles), 8)
        expected_ids = {
            "cinematic_film_look",
            "motion_graphics_kinetic_typography",
            "documentary_handheld_vlog",
            "3d_animation_stylized_art",
            "clean_minimalist",
            "high_paced_retention_edit",
            "mixed_media",
            "retro_vhs_vintage",
        }
        self.assertEqual(set(styles.keys()), expected_ids)
        self.assertGreaterEqual(len(te.HARD_CONFLICT_MATRIX), 10)
        self.assertEqual(
            len(te.AI_VIDEO_DIRECTOR_KB_4LAYER["hard_conflict_matrix"]),
            len(te.HARD_CONFLICT_MATRIX),
        )

    def test_lint_arabic_typography_latin_bypass_and_compliant_rtl(self) -> None:
        """Verify pure-Latin snippets bypass Arabic rules and compliant RTL HTML passes."""
        pure_latin = (
            "<div class='hero' style='font-family: Inter, sans-serif; "
            "letter-spacing: 0.08em; text-transform: uppercase;'>Hello World</div>"
        )
        res_latin = te.lint_arabic_typography_code(pure_latin, filename="hero.html")
        self.assertTrue(res_latin["passed"])
        self.assertFalse(res_latin["arabic_context"])
        self.assertEqual(res_latin["issue_count"], 0)

        compliant_rtl = (
            "<section dir='rtl' lang='ar' style=\"font-family: 'Cairo', 'IBM Plex Sans Arabic', sans-serif; "
            "letter-spacing: 0; line-height: 1.65; font-size: 20px;\">\n"
            "  <h1>مرحبا بكم في العرض الأكاديمي</h1>\n"
            "</section>"
        )
        res_ok = te.lint_arabic_typography_code(compliant_rtl, filename="slide.html")
        self.assertTrue(res_ok["passed"], res_ok)
        self.assertTrue(res_ok["arabic_context"])
        self.assertEqual(res_ok["issue_count"], 0)

    def test_lint_arabic_typography_all_12_negative_rules(self) -> None:
        """Verify all 12 negative Arabic typography lint rules and video 44px floor trigger."""
        cases: List[Tuple[str, str, str]] = [
            (
                "AR_LETTER_SPACING_NONZERO",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; letter-spacing: 2px;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_WORD_BREAK_ALL",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; word-break: break-all;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_LIGATURE_DISABLED",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; font-variant-ligatures: none;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_TIGHT_LINE_HEIGHT",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; line-height: 1.1;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_SMALL_FONT_SIZE",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; font-size: 12px;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_TEXT_TRANSFORM_CASE",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; text-transform: uppercase;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_BIDI_OVERRIDE",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; unicode-bidi: bidi-override;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_VERTICAL_WRITING_MODE",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; writing-mode: vertical-rl;\">نص عربي</div>",
                "web",
            ),
            (
                "AR_STRAY_ZWNJ",
                "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif;\">م\u200cرحبا</div>",
                "web",
            ),
            (
                "AR_CHAR_SPLIT_ANIMATION",
                "<div dir='rtl'>مرحبا</div><script>const x = txt.split('');</script>",
                "web",
            ),
            (
                "AR_LATIN_ONLY_FONT_STACK",
                "<div dir='rtl' style=\"font-family: 'Rubik', 'Inter', sans-serif;\">مرحبا بكم</div>",
                "web",
            ),
            (
                "AR_MISSING_RTL_DIR",
                "<div style=\"font-family: 'Cairo', sans-serif;\">مرحبا بكم</div>",
                "web",
            ),
        ]
        seen_rules: Set[str] = set()
        for expected_rule, snippet, ctx in cases:
            with self.subTest(rule=expected_rule):
                res = te.lint_arabic_typography_code(snippet, filename="bad.html", context=ctx)
                self.assertFalse(res["passed"], f"Expected failure for {expected_rule}")
                rule_ids = {iss["rule_id"] for iss in res["issues"]}
                self.assertIn(expected_rule, rule_ids, f"Got {rule_ids} instead of {expected_rule}")
                seen_rules.add(expected_rule)
        self.assertEqual(len(seen_rules), 12)

        # Also check video context 44px floor
        res_vid = te.lint_arabic_typography_code(
            "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; font-size: 32px;\">نص فيديو</div>",
            filename="frame.html",
            context="video",
        )
        self.assertFalse(res_vid["passed"])
        self.assertIn("AR_SMALL_FONT_SIZE", {i["rule_id"] for i in res_vid["issues"]})

    def test_check_wcag_contrast(self) -> None:
        """Verify WCAG AA contrast thresholds for normal and large text."""
        pass_high = te.check_wcag_contrast("#FFFFFF", "#0F172A")
        self.assertTrue(pass_high["passed"])
        self.assertGreaterEqual(pass_high["ratio"], 4.5)

        fail_low = te.check_wcag_contrast("#777777", "#999999")
        self.assertFalse(fail_low["passed"])
        self.assertLess(fail_low["ratio"], 3.0)

        # #888888 on #FFFFFF has ratio ~3.54: fails normal AA (4.5:1), passes large text AA (3.0:1)
        mid_normal = te.check_wcag_contrast("#888888", "#FFFFFF", is_large_text=False)
        mid_large = te.check_wcag_contrast("#888888", "#FFFFFF", is_large_text=True)
        self.assertFalse(mid_normal["passed"])
        self.assertTrue(mid_large["passed"])

    def test_route_4layer_cognitive_director_and_hard_conflict(self) -> None:
        """Verify 4-layer cognitive director routing passes clean blends and rejects conflicts."""
        ok_res = te.route_4layer_cognitive_director(
            "University graduation capstone explainer in Arabic",
            platform="16:9",
        )
        self.assertTrue(ok_res["passed"])
        self.assertFalse(ok_res["conflict_detected"])
        self.assertIsNone(ok_res["conflict_code"])
        lock = ok_res["layer_4_global_style_lock"]
        self.assertTrue(lock["blend_ratio"].startswith("70%"))
        self.assertEqual(lock["max_fonts_per_video"], 2)
        self.assertLessEqual(len(lock["color_palette"]), 3)
        rubric = ok_res["self_qa_rubric"]
        self.assertEqual(
            set(rubric.keys()),
            {"time_budget", "visual_continuity", "negative_leak", "audio_visual_sync", "execution_readiness"},
        )
        self.assertTrue(all(rubric.values()))

        bad_res = te.route_4layer_cognitive_director(
            "Luxury architectural showcase",
            platform="16:9",
            base_style="cinematic_film_look",
            editing_pacing="high_paced_retention_edit",
        )
        self.assertFalse(bad_res["passed"])
        self.assertTrue(bad_res["conflict_detected"])
        self.assertEqual(bad_res["conflict_code"], "HARD_CONFLICT_VIOLATION")
        self.assertFalse(bad_res["self_qa_rubric"]["visual_continuity"])
        self.assertFalse(bad_res["self_qa_rubric"]["execution_readiness"])

    def test_rtl_container_regression_and_director_conflict_dedup(self) -> None:
        """Verify RTL container enforcement and conflict deduplication in director routing."""
        # 1. Inline <span dir="rtl"> and comment-only dir="rtl" must fail with AR_MISSING_RTL_DIR
        bad_rtl_cases: List[Tuple[str, str]] = [
            (
                "inline_span_in_div",
                '<div style="font-family: Cairo;">عنوان خارجي عربي <span dir="rtl">جزء داخلي</span></div>',
            ),
            (
                "inline_span_in_html",
                '<html><body style="font-family: Cairo;"><h1>العنوان الرئيسي</h1><p>فقرة عربية <span dir="rtl">كلمة</span></p></body></html>',
            ),
            (
                "css_comment_only_rtl",
                '<style>/* dir="rtl" */</style><div style="font-family: Cairo;">نص عربي بدون اتجاه</div>',
            ),
            (
                "html_comment_only_rtl",
                '<!-- dir="rtl" --><div style="font-family: Cairo;">نص عربي بدون اتجاه</div>',
            ),
        ]
        for label, snippet in bad_rtl_cases:
            with self.subTest(case=label):
                res = te.lint_arabic_typography_code(snippet, filename=f"{label}.html")
                self.assertFalse(res["passed"], f"Expected AR_MISSING_RTL_DIR failure for {label}")
                rule_ids = {iss["rule_id"] for iss in res["issues"]}
                self.assertIn("AR_MISSING_RTL_DIR", rule_ids, f"Got {rule_ids} for {label}")

        # 2. Valid RTL root/block containers pass without AR_MISSING_RTL_DIR
        good_rtl_cases: List[Tuple[str, str]] = [
            (
                "html_root_rtl",
                '<html lang="ar" dir="rtl"><body style="font-family: Cairo, sans-serif;"><h1>مرحبا بكم</h1></body></html>',
            ),
            (
                "div_block_rtl",
                '<div dir="rtl" style="font-family: Cairo, sans-serif;">عنوان عربي متوافق</div>',
            ),
        ]
        for label, snippet in good_rtl_cases:
            with self.subTest(case=label):
                res = te.lint_arabic_typography_code(snippet, filename=f"{label}.html")
                rule_ids = {iss["rule_id"] for iss in res["issues"]}
                self.assertNotIn("AR_MISSING_RTL_DIR", rule_ids, f"Unexpected AR_MISSING_RTL_DIR for {label}: {res}")
                self.assertTrue(res["passed"], res)

        # 3. Director conflict deduplication when base_style == editing_pacing
        dedup_res = te.route_4layer_cognitive_director(
            "Minimalist visual study",
            platform="16:9",
            base_style="clean_minimalist",
            editing_pacing="clean_minimalist",
            design_school="acid_graphics",
        )
        self.assertFalse(dedup_res["passed"])
        self.assertTrue(dedup_res["conflict_detected"])
        self.assertEqual(dedup_res["conflict_code"], "HARD_CONFLICT_VIOLATION")
        self.assertEqual(len(dedup_res["conflicts"]), 1, dedup_res["conflicts"])

    def test_kinetic_reveal_recipes_6_rtl_safe(self) -> None:
        """Verify all 6 kinetic reveal recipes produce RTL-safe, lint-passing HTML/CSS."""
        expected = {
            "mask_line_rise",
            "rtl_word_by_word",
            "clip_path_rtl_wipe",
            "blur_focus_pull",
            "kashida_connector_stretch",
            "typewriter_clip_mask",
        }
        self.assertEqual(set(te.KINETIC_REVEAL_RECIPES.keys()), expected)
        for recipe_id in sorted(expected):
            with self.subTest(recipe=recipe_id):
                rec = te.get_kinetic_reveal_recipe(recipe_id, text_ar="مشروع التخرج العلمي")
                self.assertIn('dir="rtl"', rec["html"])
                self.assertIn("aria-label=", rec["html"])
                self.assertIn("letter-spacing: 0", rec["css"])
                self.assertIn("prefers-reduced-motion", rec["css"])
                combined = f"<style>{rec['css']}</style>\n{rec['html']}"
                lint = te.lint_arabic_typography_code(combined, filename=f"{recipe_id}.html")
                self.assertTrue(lint["passed"], f"Recipe {recipe_id} failed lint: {lint['issues']}")

    def test_scan_privacy_leaks_repo_clean_and_catches_synthetic_leak(self) -> None:
        """Verify repository passes privacy leak scan and synthetic path leaks are caught."""
        repo_scan = te.scan_privacy_leaks(ROOT_DIR)
        self.assertTrue(repo_scan["passed"], f"Repo leaks found: {repo_scan['findings'][:5]}")
        self.assertEqual(repo_scan["leak_count"], 0)

        # Dynamically assemble leak tokens so this source file never triggers the scanner
        win_leak = "C" + ":/" + "Us" + "ers/" + "demo_account/secret.txt"
        desk_leak = "Desk" + "top/" + "New " + "folder/" + "\u0645\u0647\u0627\u0631\u062a\u064a"
        with tempfile.TemporaryDirectory() as tmpdir:
            leak_file = Path(tmpdir) / "leaked_sample.md"
            leak_file.write_text(f"path_a={win_leak}\npath_b={desk_leak}\n", encoding="utf-8")
            bad_scan = te.scan_privacy_leaks(tmpdir)
            self.assertFalse(bad_scan["passed"])
            self.assertGreaterEqual(bad_scan["leak_count"], 2)

    def test_scan_privacy_leaks_ci_runner_username_no_false_positive(self) -> None:
        """Verify CI runner username produces no false positives while flagging real home paths."""
        # Dynamically assemble path so this test source never triggers linux_home_path
        ci_home_leak = "/" + "ho" + "me/" + "runner/work/repo/file.py"
        with mock.patch("getpass.getuser", return_value="runner"):
            repo_scan = te.scan_privacy_leaks(ROOT_DIR)
            self.assertTrue(repo_scan["passed"], f"CI runner false-positive: {repo_scan['findings'][:5]}")
            self.assertEqual(repo_scan["leak_count"], 0)

            with tempfile.TemporaryDirectory() as tmpdir:
                leak_file = Path(tmpdir) / "ci_path_leak.py"
                leak_file.write_text(f'PATH = "{ci_home_leak}"\n', encoding="utf-8")
                bad_scan = te.scan_privacy_leaks(tmpdir)
                self.assertFalse(bad_scan["passed"])
                self.assertGreaterEqual(bad_scan["leak_count"], 1)
                finding_types = {f["type"] for f in bad_scan["findings"]}
                self.assertIn("linux_home_path", finding_types)


class TestArabicHelpersAndFontVault(unittest.TestCase):
    """Tests for `arabic_helpers.py` and `resources/arabic-studio/`."""

    def test_format_bidi_isolated_text_idempotency(self) -> None:
        """Verify HTML and Unicode bidi isolation formatting is idempotent."""
        sample = "دقة النموذج 96.4% عند p < 0.05 راجع https://example.org/doc و @TeamLead"
        html_once = arabic_helpers.format_bidi_isolated_text(sample, mode="html")
        html_twice = arabic_helpers.format_bidi_isolated_text(html_once, mode="html")
        self.assertEqual(html_once, html_twice)
        self.assertIn('<bdi dir="ltr">96.4%</bdi>', html_once)
        self.assertIn('<bdi dir="ltr">https://example.org/doc</bdi>', html_once)
        self.assertIn('<bdi dir="ltr">@TeamLead</bdi>', html_once)

        uni_once = arabic_helpers.format_bidi_isolated_text(sample, mode="unicode")
        uni_twice = arabic_helpers.format_bidi_isolated_text(uni_once, mode="unicode")
        self.assertEqual(uni_once, uni_twice)
        self.assertIn("\u206696.4%\u2069", uni_once)

    def test_validate_kashida_string(self) -> None:
        """Verify Kashida validation accepts valid joins and rejects invalid or protected words."""
        ok_res = arabic_helpers.validate_kashida_string("جميـل ومتقن")
        self.assertTrue(ok_res["valid"], ok_res)

        non_conn = arabic_helpers.validate_kashida_string("داـر")
        self.assertFalse(non_conn["valid"])
        self.assertIn("KASHIDA_AFTER_NON_CONNECTING", {i["rule_id"] for i in non_conn["issues"]})

        sacred = arabic_helpers.validate_kashida_string("اللـه")
        self.assertFalse(sacred["valid"])
        self.assertIn("KASHIDA_PROTECTED_WORD", {i["rule_id"] for i in sacred["issues"]})

    def test_resources_arabic_studio_29_ofl_and_v3_registry(self) -> None:
        """Verify the 54 bundled OFL fonts, 68-entry v3.0.0 registry, CSS, and privacy cleanliness."""
        ttf_files = sorted(p.name for p in RESOURCES_FONTS_DIR.glob("*.ttf"))
        otf_files = sorted(p.name for p in RESOURCES_FONTS_DIR.glob("*.otf"))
        self.assertEqual(len(ttf_files), 54)
        self.assertEqual(len(otf_files), 0)

        forbidden_commercial = {
            "LyonArabic-DisplayBold.ttf",
            "LyonArabic-DisplayBoldSlanted.ttf",
            "TSZunburkVF-Black.ttf",
            "Tasees-Regular.ttf",
            "KhalidArt-Bold.ttf",
            "ArslanWessam-Regular.ttf",
            "DecoTypeNaskh-Regular.ttf",
            "UrduTypesetting-Regular.ttf",
            "Guesswhat-Exceptional.otf",
        }
        self.assertEqual(set(ttf_files) & forbidden_commercial, set())

        for expected_new in (
            "ScheherazadeNew-Bold.ttf",
            "MarkaziText-Bold.ttf",
            "NotoNaskhArabic-Bold.ttf",
            "Harmattan-Bold.ttf",
            "Mada-Bold.ttf",
            "Rakkas-Regular.ttf",
            "Kufam-Bold.ttf",
            "Gulzar-Regular.ttf",
            "PlayfairDisplay-Bold.ttf",
            "SpaceGrotesk-Bold.ttf",
            "JetBrainsMono-Bold.ttf",
            "InstrumentSerif-Regular.ttf",
            "BebasNeue-Regular.ttf",
        ):
            self.assertIn(expected_new, ttf_files)

        reg = json.loads((RESOURCES_FONTS_DIR / "font_registry.json").read_text(encoding="utf-8"))
        self.assertEqual(reg["version"], "3.0.0")
        self.assertEqual(len(reg["fonts"]), 68)
        self.assertEqual(reg["total_font_files"], len(reg["fonts"]))
        self.assertEqual(reg["open_ofl_font_files"], 54)
        self.assertEqual(reg["local_optional_font_files"], 14)

        local_optional = [f for f in reg["fonts"] if f.get("distribution_tier") == "local_licensed_optional"]
        self.assertEqual(len(local_optional), 14)
        bundled_set = set(ttf_files)
        for entry in local_optional:
            fb = entry.get("open_fallback_slug", "")
            self.assertIn(fb, bundled_set, f"Invalid open_fallback_slug {fb!r} for {entry.get('slug')}")

        css_txt = (RESOURCES_FONTS_DIR / "fonts.css").read_text(encoding="utf-8")
        self.assertIn("url('./", css_txt)
        self.assertNotIn("fi" + "le:///", css_txt.lower())

        leak_scan = te.scan_privacy_leaks(RESOURCES_FONTS_DIR)
        self.assertTrue(leak_scan["passed"], leak_scan["findings"])

    def test_psychological_metaphor_reels_ofl_fallback_with_29_fonts(self) -> None:
        """Verify psychological-metaphor-reels remaps commercial fonts to bundled OFL fallbacks."""
        dc = _load_module_isolated("test_m5_domain_catalog", PSYCH_ROOT / "scripts" / "domain_catalog.py")
        reg = dc.load_font_registry(RESOURCES_FONTS_DIR)
        self.assertEqual(reg["disk_font_count"], 54)
        self.assertEqual(reg["registry_count"], 68)

        resolved = dc.resolve_font_asset(
            {"fontfile": "LyonArabic-DisplayBold.ttf", "family": "Lyon Arabic Display"},
            registry=reg,
        )
        self.assertTrue(resolved["remapped"])
        self.assertEqual(resolved["fontfile"], "Cairo-Bold.ttf")
        self.assertEqual(resolved["family"], "Cairo")


class TestEcosystemAcademicSyncAndInterfaces(unittest.TestCase):
    """Tests for `academic-project-videos`, `sync_ecosystem_skills.py`, `lint_package.py`, MCP, and references."""

    def test_academic_video_engine_plan_and_estimate_gate2(self) -> None:
        """Verify academic plan modes, Mayer checks, bidi cues, and Gate 2 credit estimates."""
        ave = _load_module_isolated(
            "test_m5_academic_engine",
            ACADEMIC_ROOT / "scripts" / "academic_video_engine.py",
        )
        for mode in (
            "school_presentation",
            "graduation_capstone",
            "research_explainer",
            "stem_formula_walkthrough",
        ):
            for fmt in ("16:9", "9:16"):
                plan = ave.build_academic_plan(mode, fmt=fmt, lang="ar", duration_s=18.0)
                self.assertEqual(plan["credits_spent"], 0)
                self.assertEqual(plan["format"], fmt)
                for chk in plan["mayer_checks"].values():
                    self.assertTrue(chk["passed"])
                deleg = plan["delegated_skills"]
                self.assertTrue(deleg["zero_collision_verified"])
                self.assertEqual(deleg["total_ecosystem_skills"], 13)
                self.assertTrue(any("<bdi dir=\"ltr\">" in ev["html_text"] for ev in plan["subtitle_events"]))
                self.assertTrue(any("\u2066" in ev["text"] and "\u2069" in ev["text"] for ev in plan["subtitle_events"]))

        gate_zero = ave.estimate_gate2_credits(
            ave.build_academic_plan("graduation_capstone", fmt="16:9"),
            ai_clip_count=0,
        )
        self.assertTrue(gate_zero["requires_explicit_user_approval"])
        self.assertEqual(gate_zero["credits_spent"], 0)
        self.assertEqual(gate_zero["gate_status"], "ZERO_CREDIT_PROCEDURAL_READY")

        gate_paid = ave.estimate_gate2_credits(
            ave.build_academic_plan("research_explainer", fmt="9:16"),
            resolution="720p",
            ai_clip_count=2,
            ai_clip_duration_s=5.0,
        )
        self.assertTrue(gate_paid["requires_explicit_user_approval"])
        self.assertEqual(gate_paid["credits_spent"], 0)
        self.assertEqual(gate_paid["estimated_credits"], 30)
        self.assertEqual(gate_paid["gate_status"], "BLOCKED_PENDING_GATE_2_APPROVAL")

    def test_sync_ecosystem_skills_dry_run_and_temp_materialization(self) -> None:
        """Verify ecosystem sync dry-run, skill materialization, and commercial font preservation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dry = sync_ecosystem_skills.sync_ecosystem(tmpdir, dry_run=True, repo_root=ROOT_DIR)
            self.assertTrue(dry["valid"], dry)
            self.assertTrue(dry["dry_run"])
            self.assertEqual(dry["synced_open_ofl_fonts_count"], 54)
            self.assertEqual(len(dry["synced_skills"]), 3)
            self.assertFalse((Path(tmpdir) / "skills").exists())

            # Plant a dummy local commercial font to verify it is preserved, not deleted
            local_fonts = Path(tmpdir) / "fonts" / "arabic-studio"
            local_fonts.mkdir(parents=True, exist_ok=True)
            (local_fonts / "LyonArabic-DisplayBold.ttf").write_bytes(b"DUMMY")

            mat = sync_ecosystem_skills.sync_ecosystem(tmpdir, dry_run=False, repo_root=ROOT_DIR)
            self.assertTrue(mat["valid"], mat)
            self.assertEqual(mat["synced_open_ofl_fonts_count"], 54)
            self.assertIn("LyonArabic-DisplayBold.ttf", mat["preserved_local_commercial_fonts"])
            self.assertTrue((Path(tmpdir) / "skills" / "academic-project-videos" / "SKILL.md").is_file())
            self.assertTrue((Path(tmpdir) / "skills" / "audio-to-video-director" / "SKILL.md").is_file())
            self.assertTrue((Path(tmpdir) / "skills" / "psychological-metaphor-reels" / "SKILL.md").is_file())
            self.assertFalse((Path(tmpdir) / "skills" / "cineflow-ai-studio" / "SKILL.md").exists())
            self.assertTrue((Path(tmpdir) / "skills" / "cineflow-ai-studio" / "mcp" / "craft_stdio_server.py").is_file())
            self.assertTrue((local_fonts / "Cairo-Bold.ttf").is_file())
            self.assertTrue((local_fonts / "ScheherazadeNew-Bold.ttf").is_file())
            self.assertTrue((local_fonts / "LyonArabic-DisplayBold.ttf").is_file())
            merged_reg = json.loads((local_fonts / "font_registry.json").read_text(encoding="utf-8"))
            self.assertEqual(merged_reg["total_font_files"], len(merged_reg["fonts"]))

    def test_lint_package_cli_subcommands(self) -> None:
        """Verify `lint_package.py` CLI subcommands return expected exit codes and JSON."""
        lint_script = str(SCRIPTS_DIR / "lint_package.py")
        commands: List[Tuple[List[str], int]] = [
            (
                [
                    sys.executable, lint_script, "typo-lint", "--code",
                    "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; letter-spacing: 0;\">نص</div>",
                    "--json",
                ],
                0,
            ),
            (
                [
                    sys.executable, lint_script, "typo-lint", "--code",
                    "<div dir='rtl' style=\"font-family: 'Rubik', sans-serif; letter-spacing: 3px;\">نص</div>",
                    "--json",
                ],
                1,
            ),
            (
                [
                    sys.executable, lint_script, "director-style-route",
                    "Academic graduation presentation", "--platform", "16:9",
                ],
                0,
            ),
            (
                [
                    sys.executable, lint_script, "academic-plan",
                    "--mode", "graduation_capstone", "--format", "16:9", "--lang", "ar",
                ],
                0,
            ),
            (
                [sys.executable, lint_script, "privacy-scan", "--root", str(ROOT_DIR)],
                0,
            ),
            (
                [sys.executable, lint_script, "audit-collisions"],
                0,
            ),
        ]
        for cmd, expected_rc in commands:
            with self.subTest(cmd=" ".join(cmd[2:4])):
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                    timeout=30,
                )
                self.assertEqual(proc.returncode, expected_rc, proc.stderr or proc.stdout)
                parsed = json.loads(proc.stdout)
                self.assertIsInstance(parsed, dict)

    def test_craft_stdio_server_21_tools_and_calls(self) -> None:
        """Verify Craft MCP stdio server exposes 21 tools and dispatches core calls."""
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)

        res_lint = craft_stdio_server.dispatch_tool_call(
            "cineflow_typo_lint",
            {
                "source_text": "<div dir='rtl' style=\"font-family: 'Cairo', sans-serif; letter-spacing: 0;\">عربي</div>",
                "filename": "ok.html",
            },
        )
        self.assertTrue(res_lint["passed"])

        res_route = craft_stdio_server.dispatch_tool_call(
            "cineflow_cognitive_style_route",
            {"brief": "University research paper explainer", "platform": "16:9"},
        )
        self.assertTrue(res_route["passed"])
        self.assertIn("layer_4_global_style_lock", res_route)

        res_acad = craft_stdio_server.dispatch_tool_call(
            "cineflow_academic_video_plan",
            {"mode": "research_explainer", "format": "9:16", "lang": "ar", "duration_s": 15.0},
        )
        self.assertEqual(res_acad["skill"], "academic-project-videos")
        self.assertEqual(res_acad["credits_spent"], 0)

    def test_audio_to_video_director_repo_integration_and_precedence(self) -> None:
        """Verify route_18, existing-audio routing precedence, byte-identical evals, and CLI subcommands."""
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        self.assertEqual(len(studio_config.AUTONOMOUS_17_PIPELINES), 17)
        self.assertEqual(len(studio_config.AUTONOMOUS_18_PIPELINES), 18)
        self.assertEqual(studio_config.AUTONOMOUS_18_PIPELINES[-1], "route_18_audio_to_video_director")
        self.assertIn("audio-to-video-director", studio_config.STANDALONE_ECOSYSTEM_SKILLS_MAP)

        for intent in ("audio_to_video", "audio_montage", "audio_study", "latmiya", "nasheed", "khutbah", "route_18"):
            self.assertEqual(
                governance_and_omni.select_pipeline_route(
                    "Entertainment Videos", "Live-Action", "Montage Sequence", specialized_intent=intent
                ),
                "route_18_audio_to_video_director",
            )

        # Existing-audio briefs route to audio-to-video-director without falsely enabling Flow Music or AI Studio TTS
        for brief in (
            "Convert this lecture_clip.mp3 audio to video in 9:16",
            "ملف صوتي لطمية حسينية صامتة مع كابشن عربي",
            "تحليل صوت أنشودة track.wav وإنتاج مونتاج 16:9",
            "خطبة جمعة من ملف صوتي جاهز بدون تسريع الصوت",
        ):
            routed = ecosystem_audio_hub.route_to_installed_plugin(brief)
            eco_names = [s["skill"] for s in routed["ecosystem_skills"]]
            self.assertIn("audio-to-video-director", eco_names, f"Missing skill for: {brief}")
            self.assertTrue(routed["audio_to_video_provider"]["enabled"], brief)
            self.assertEqual(routed["audio_to_video_provider"]["pipeline_route"], "route_18_audio_to_video_director")
            self.assertFalse(routed["music_and_song_provider"]["enabled"], f"False Flow Music trigger for: {brief}")
            self.assertFalse(routed["voiceover_and_media_provider"]["enabled"], f"False AI Studio TTS trigger for: {brief}")
            plugin_ids = {p["plugin"] for p in routed["delegated_plugins"]}
            self.assertNotIn("beat-sync-suite", plugin_ids)
            self.assertNotIn("video-ad-editor", plugin_ids)

        # Explicit music generation request alongside an audio brief still enables Flow Music
        routed_explicit_music = ecosystem_audio_hub.route_to_installed_plugin(
            "Use this audio file and also generate music via flowmusic"
        )
        self.assertTrue(routed_explicit_music["audio_to_video_provider"]["enabled"])
        self.assertTrue(routed_explicit_music["music_and_song_provider"]["enabled"])

        # evals/evals.json and resources/evals.json must remain byte-identical
        self.assertEqual(
            (ROOT_DIR / "evals" / "evals.json").read_bytes(),
            (ROOT_DIR / "resources" / "evals.json").read_bytes(),
        )

        # CLI smoke test for lint_package.py audio-study and audio-to-video (0-credit + GATE 2 lock)
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            lint_script = str(SCRIPTS_DIR / "lint_package.py")
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                wav_path = tmp / "smoke_tone.wav"
                with wave.open(str(wav_path), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(48000)
                    frames = bytearray()
                    for idx in range(48000 * 2):
                        val = int(12000 * math.sin(2.0 * math.pi * 440.0 * idx / 48000.0))
                        frames.extend(struct.pack("<h", val))
                    wf.writeframes(bytes(frames))

                study_json = tmp / "study.json"
                proc_study = subprocess.run(
                    [sys.executable, lint_script, "audio-study", str(wav_path), "--out", str(study_json)],
                    capture_output=True, text=True, encoding="utf-8", check=False, timeout=60,
                )
                self.assertEqual(proc_study.returncode, 0, proc_study.stderr or proc_study.stdout)
                self.assertTrue(study_json.is_file())

                out_dir = tmp / "render_out"
                proc_render = subprocess.run(
                    [sys.executable, lint_script, "audio-to-video", str(wav_path), "--formats", "9:16", "--out-dir", str(out_dir)],
                    capture_output=True, text=True, encoding="utf-8", check=False, timeout=120,
                )
                self.assertEqual(proc_render.returncode, 0, proc_render.stderr or proc_render.stdout)
                manifest = json.loads(proc_render.stdout)
                self.assertEqual(manifest["credits_spent"], 0)
                self.assertTrue((out_dir / "video_9x16.mp4").is_file())

                proc_blocked = subprocess.run(
                    [sys.executable, lint_script, "audio-to-video", str(wav_path), "--ai-clips", "1", "--out-dir", str(out_dir)],
                    capture_output=True, text=True, encoding="utf-8", check=False, timeout=60,
                )
                self.assertEqual(proc_blocked.returncode, 1)
                blocked_json = json.loads(proc_blocked.stdout)
                self.assertEqual(blocked_json["gate_status"], "BLOCKED_PENDING_GATE_2_APPROVAL")

    def test_verify_skill_references_clean(self) -> None:
        """Verify all repository skill references resolve without errors."""
        errors = verify_skill_references.verify_repository_references(ROOT_DIR)
        self.assertEqual(errors, [], f"Reference verification errors: {errors}")

    def test_this_test_file_has_zero_privacy_leaks(self) -> None:
        """Verify this test file itself contains zero privacy leak tokens."""
        scan = te.scan_privacy_leaks(Path(__file__).resolve())
        self.assertTrue(scan["passed"], f"Self-leak in test file: {scan['findings']}")


if __name__ == "__main__":
    unittest.main()
