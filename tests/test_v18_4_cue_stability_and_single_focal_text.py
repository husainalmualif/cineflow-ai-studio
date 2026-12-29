#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v18.4.0:
- Plosive-release micro-island absorption (`merge_plosive_release_micro_islands`) preventing
  trailing stop-consonant bursts (`< 165ms`) from stealing an entire spoken word slot.
- Arabic grammatical cohesion (`_AR_NO_END_PARTICLES`) & anti-orphan cue rebalancer preventing
  dangling prepositions and sub-second (`< 0.85s`) 1-word flash cues.
- Strict >= 1-frame inter-cue separation (`start_s <= t_s < end_s`) guaranteeing at most 1 active
  cue per frame.
- `audit_cue_visual_stability_and_single_focus()` catching mid-cue style/anchor resets across
  B-roll cuts, simultaneous multi-cue overlaps, sub-readable flash cues, and competing/duplicate
  secondary headers during spoken captions.
- Automated privacy leak check (`0` private project tokens or local user paths).
"""

from __future__ import annotations

import math
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audio_caption_sync_engine as acs  # noqa: E402
import studio_config  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402


def _write_voiced_wav(out_wav: Path, intervals: List[Tuple[float, float]], total_dur_s: float) -> None:
    sr = 16000
    n = int(round(sr * total_dur_s))
    samples = [0] * n
    for st, en in intervals:
        i0 = max(0, int(round(st * sr)))
        i1 = min(n, int(round(en * sr)))
        for i in range(i0, i1):
            t = i / float(sr)
            val = 0.45 * math.sin(2.0 * math.pi * 230.0 * t) + 0.25 * math.sin(2.0 * math.pi * 640.0 * t)
            samples[i] = max(-32767, min(32767, int(val * 32767)))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{n}h", *samples))


class TestV184CueStabilityAndSingleFocus(unittest.TestCase):
    """Regression suite for CineFlow AI Studio v18.4.0 cue stability and single-focal-text QA."""

    def test_version_and_plosive_release_absorption(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "20.4.0")
        # Simulate a long voiced clause followed by a 200ms stop closure and an 80ms final [d] release burst
        islands = [
            {"index": 0, "start_s": 0.10, "end_s": 1.80, "duration_s": 1.70},
            {"index": 1, "start_s": 2.00, "end_s": 2.08, "duration_s": 0.08},
        ]
        merged = acs.merge_plosive_release_micro_islands(islands)
        self.assertEqual(len(merged), 1)
        self.assertAlmostEqual(merged[0]["start_s"], 0.10, places=3)
        self.assertAlmostEqual(merged[0]["end_s"], 2.08, places=3)

        # Ensure words align across the full merged syllable instead of starving the last word to 80ms
        words = acs._align_words_in_islands(["كل", "صباح", "من", "جديد"], islands)
        self.assertEqual(len(words), 4)
        self.assertGreaterEqual(words[-1]["duration_s"], 0.35)

    def test_arabic_dangling_preposition_and_orphan_prevention(self) -> None:
        # 5-word continuous run where word 4 is a preposition ("من") before word 5 ("جديد")
        # and a short 0.35s 1-word fragment separated by a 0.28s breath.
        with tempfile.TemporaryDirectory(prefix="cineflow_v18_4_ar_") as tmp:
            wav_p = Path(tmp) / "clause.wav"
            _write_voiced_wav(wav_p, [(0.15, 2.35), (2.60, 2.95), (3.18, 4.40)], total_dur_s=4.7)
            script = "يختاره كل صباح من جديد، الى ملاذ يطفئ ضجيج العالم."
            aligned = acs.align_script_words_to_audio(script, wav_p)
            cues = acs.build_synced_kinetic_caption_cues(aligned, min_words=2, max_words=4, target_format="9:16")

            self.assertGreaterEqual(len(cues), 2)
            # No cue may end on a dangling preposition ("من" or "الى")
            for c in cues:
                last_tok = acs._normalize_token_for_match(c["text"].split()[-1])
                self.assertNotIn(last_tok, {"من", "الي", "في", "علي"}, msg=f"Dangling preposition in cue: {c}")
                # No sub-0.80s 1-word orphan flash
                if len(c["text"].split()) == 1:
                    self.assertGreaterEqual(c["end_s"] - c["start_s"], 0.85, msg=f"Short orphan cue: {c}")

            # Strict >= 1-frame clearance between adjacent cues (zero double-cue frames)
            for idx in range(len(cues) - 1):
                self.assertLessEqual(cues[idx]["end_s"], cues[idx + 1]["start_s"] - 0.030)

    def test_cue_visual_stability_and_single_focal_text_audit(self) -> None:
        cues = [
            {"id": 0, "text": "خطوة أولى واضحة", "start_s": 0.20, "end_s": 1.60},
            {"id": 1, "text": "إيقاع متوازن ونقي", "start_s": 1.70, "end_s": 3.10},
        ]
        clean_frames = [
            {"frame": 10, "cue_id": 0, "style": "boxless_halo", "anchor": "center_540", "spoken_text": "خطوة أولى واضحة", "secondary_text": ""},
            {"frame": 25, "cue_id": 0, "style": "boxless_halo", "anchor": "center_540", "spoken_text": "خطوة أولى واضحة", "secondary_text": ""},
            {"frame": 60, "cue_id": 1, "style": "accent_pill", "anchor": "center_540", "spoken_text": "إيقاع متوازن ونقي", "secondary_text": ""},
        ]
        ok = acs.audit_cue_visual_stability_and_single_focus(cues, clean_frames)
        self.assertTrue(ok["passed"], msg=f"Clean frames unexpectedly failed: {ok}")
        self.assertEqual(ok["mid_cue_style_resets"], 0)
        self.assertEqual(ok["simultaneous_duplicate_text_frames"], 0)

        # Mid-cue style reset + competing duplicate secondary header MUST FAIL
        bad_frames = [
            {"frame": 10, "cue_id": 0, "style": "split_badge", "anchor": "right_930", "spoken_text": "خطوة أولى واضحة", "secondary_text": "خطوة سريعة"},
            {"frame": 25, "cue_id": 0, "style": "accent_pill", "anchor": "center_540", "spoken_text": "خطوة أولى واضحة", "secondary_text": ""},
            {"frame": 30, "active_cue_ids": [0, 1], "style": "accent_pill", "anchor": "center_540", "spoken_text": "خطوة أولى", "secondary_text": ""},
        ]
        bad = acs.audit_cue_visual_stability_and_single_focus(cues, bad_frames)
        self.assertFalse(bad["passed"])
        codes = {v["code"] for v in bad["violations"]}
        self.assertIn("MID_CUE_STYLE_RESET", codes)
        self.assertIn("MID_CUE_ANCHOR_JUMP", codes)
        self.assertIn("SIMULTANEOUS_MULTI_CUE_FRAME", codes)
        self.assertIn("SIMULTANEOUS_DUPLICATE_OR_COMPETING_TEXT", codes)

    def test_v18_4_zero_privacy_leaks(self) -> None:
        scan = scan_privacy_leaks(SCRIPTS_DIR / "audio_caption_sync_engine.py")
        self.assertTrue(scan.get("clean", scan.get("passed", False)), msg=f"Privacy leak detected: {scan}")


if __name__ == "__main__":
    unittest.main()
