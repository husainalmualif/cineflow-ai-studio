#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests capturing empirical Stage-3 boundary & safe-zone bugs."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import audit_reel  # noqa: E402
import domain_catalog  # noqa: E402
import safe_zone_ass  # noqa: E402


class TestSafeZoneRegressions(unittest.TestCase):
    """Regression suite for Stage-3 ASS safe-zone calibration and token bounds."""

    def test_hook_2line_156px_vertical_headroom_stays_inside_252_560(self) -> None:
        """
        SPEC allows 132-156px hook titles inside Y:[252, 560] and requires font-aware
        vertical headroom calibration. Alexandria Black (economics) & Reem Kufi Bold (history)
        overflowed Y=[245, 533] and Y=[280, 568] when anchored at hardcoded y=412.
        """
        text = "مُتَقَدِّمَةٌ حَقًّا مُذْهِلَةٌ جِدًّا"
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for dom_id in ("economics", "history", "psychology", "technology"):
                with self.subTest(domain=dom_id):
                    ass_p = tmp / f"hook_156_{dom_id}.ass"
                    safe_zone_ass.build_ass_and_srt(
                        [{"text": text, "start_s": 0.0, "end_s": 2.0, "zone": "hook", "font_size_px": 156}],
                        domain_id=dom_id,
                        ass_out=ass_p,
                    )
                    audit = safe_zone_ass.audit_ass_safe_zone(ass_p, max_samples=10)
                    self.assertTrue(
                        audit["passed"],
                        f"2-line 156px hook failed safe-zone pixel audit for {dom_id}: {audit['violations']}",
                    )

    def test_tactical_center_drop_136px_stays_inside_820_1080(self) -> None:
        """
        Tactical center-drop captions at 136px (within SPEC 116-136px highlight range)
        must calibrate or split to 1-line bursts rather than overflowing Y:[820, 1080].
        """
        text = "قُوَّةٌ خَارِقَةٌ تَغْيِيرٌ جَذْرِيٌّ"
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for dom_id in ("psychology", "technology", "society", "science_cosmos", "mystery_forensics"):
                with self.subTest(domain=dom_id):
                    ass_p = tmp / f"tactical_136_{dom_id}.ass"
                    safe_zone_ass.build_ass_and_srt(
                        [
                            {
                                "text": text,
                                "start_s": 0.0,
                                "end_s": 2.0,
                                "zone": "tactical_center_drop",
                                "font_size_px": 136,
                            }
                        ],
                        domain_id=dom_id,
                        ass_out=ass_p,
                    )
                    audit = safe_zone_ass.audit_ass_safe_zone(ass_p, max_samples=10)
                    self.assertTrue(
                        audit["passed"],
                        f"tactical_center_drop 136px failed safe-zone pixel audit for {dom_id}: {audit['violations']}",
                    )

    def test_normal_arabic_hook_words_not_falsely_rejected(self) -> None:
        """
        Common 10-13 char Arabic words ('المستثمرين', 'الاستراتيجيات') render at 218-569px
        in libass (well inside 810px) and must not raise ValueError at default hook sizes.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for dom_id in domain_catalog.DOMAIN_IDS:
                for word in ("المستثمرين", "الاستراتيجيات"):
                    with self.subTest(domain=dom_id, word=word):
                        ass_p = tmp / f"word_{dom_id}.ass"
                        safe_zone_ass.build_ass_and_srt(
                            [{"text": word, "start_s": 0.0, "end_s": 1.5, "zone": "hook"}],
                            domain_id=dom_id,
                            ass_out=ass_p,
                        )
                        audit = safe_zone_ass.audit_ass_safe_zone(ass_p, max_samples=5)
                        self.assertTrue(audit["passed"], f"{dom_id} {word!r} failed bbox: {audit['violations']}")

    def test_wide_latin_token_stories_hook_never_escapes_safe_box(self) -> None:
        """
        An 8-char wide Latin token 'WWWWWWWW' at 146px must either be rejected by
        partition_burst_text/build_ass_and_srt OR stay strictly within X:[60, 960] without fallback.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            ass_p = Path(tmpdir) / "wide_latin.ass"
            try:
                safe_zone_ass.build_ass_and_srt(
                    [{"text": "WWWWWWWW", "start_s": 0.0, "end_s": 1.5, "zone": "hook"}],
                    domain_id="stories",
                    ass_out=ass_p,
                )
            except ValueError:
                return
            audit = safe_zone_ass.audit_ass_safe_zone(ass_p, max_samples=5)
            self.assertTrue(audit["passed"], f"Wide Latin token escaped safe box: {audit['violations']}")

    def test_regressions_file_has_zero_privacy_leaks(self) -> None:
        """Verify this regression test file contains zero privacy leak tokens."""
        res = audit_reel.run_leak_scan([Path(__file__).resolve()])
        self.assertTrue(res["passed"], f"Leak scan failed: {res['findings']}")


if __name__ == "__main__":
    unittest.main()
