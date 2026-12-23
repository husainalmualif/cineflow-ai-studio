#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v15.1.0 — Forced Audio-Caption-Visual Tri-Lock Sync:
- Pure-stdlib 5 ms acoustic speech island extraction (`extract_acoustic_speech_islands`)
- Dynamic-programming clause/word forced alignment (`align_script_words_to_audio`)
- Zero-silence-bleed kinetic caption builder (`build_synced_kinetic_caption_cues`)
- Hard forensic sync auditor (`audit_audio_caption_sync`) catching static misaligned cues
- Exact acoustic `word_timestamps` + `active_word_idx` reveal states in `art_direction_compositor`
- CLI `audio-caption-sync` & 35th MCP tool `cineflow_align_audio_captions`
"""

from __future__ import annotations

import json
import math
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from typing import List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "mcp"))

import art_direction_compositor as art_comp  # noqa: E402
import audio_caption_sync_engine as acs  # noqa: E402
import craft_stdio_server  # noqa: E402
import studio_config  # noqa: E402


def _write_synthetic_speech_wav(out_wav: Path, voiced_intervals: List[Tuple[float, float]], total_dur_s: float = 8.0) -> None:
    """Synthesize a clean 16 kHz mono WAV with known voiced speech bursts and pure silent pauses."""
    sr = 16000
    n_samples = int(round(sr * total_dur_s))
    buf = [0] * n_samples
    for st_s, en_s in voiced_intervals:
        i0 = max(0, int(round(st_s * sr)))
        i1 = min(n_samples, int(round(en_s * sr)))
        for idx in range(i0, i1):
            t = idx / float(sr)
            sig = 0.45 * math.sin(2.0 * math.pi * 240.0 * t) + 0.25 * math.sin(2.0 * math.pi * 680.0 * t)
            buf[idx] = max(-32767, min(32767, int(sig * 32767)))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{n_samples}h", *buf))


class TestV151AudioCaptionTriLock(unittest.TestCase):
    """End-to-end verification of v15.1.0 Forced Audio-Caption-Visual Tri-Lock sync."""

    def test_forced_alignment_and_sync_audit_pass_vs_fail(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        script = "يا جماعه شوفوا الجوّ!\n\nماكينة الفشار تشتغل، وعطور وبوثات جميلة!\n\nبخار الجدر الفضّي ونودلز حار!"
        # 3 distinct macro acts with exact 1.4s and 1.2s silent pauses, plus 0.5s internal clause pause
        intervals = [
            (0.20, 1.40),   # Act 1
            (2.80, 3.70),   # Act 2 clause 1
            (4.20, 5.30),   # Act 2 clause 2
            (6.50, 7.80),   # Act 3
        ]
        with tempfile.TemporaryDirectory(prefix="cineflow_v15_1_sync_") as tmp:
            wav_p = Path(tmp) / "synthetic_vo.wav"
            _write_synthetic_speech_wav(wav_p, intervals, total_dur_s=8.2)

            info = acs.extract_acoustic_speech_islands(wav_p)
            self.assertEqual(len(info["islands"]), 4)
            self.assertEqual(len(info["macro_groups"]), 3)

            aligned = acs.align_script_words_to_audio(script, wav_p)
            self.assertEqual(aligned["word_count"], len(script.split()))

            cues = acs.build_synced_kinetic_caption_cues(aligned, target_format="9:16")
            self.assertGreaterEqual(len(cues), 4)
            for c in cues:
                self.assertTrue(c.get("word_timestamps"))

            # Exact aligned cues MUST PASS with <= 30ms MAE and <= 5% silence bleed
            good_audit = acs.audit_audio_caption_sync(cues, wav_p, expected_script=script)
            self.assertTrue(good_audit["passed"], msg=f"Synced cues failed audit: {good_audit}")
            self.assertLessEqual(good_audit["silence_bleed_ratio"], 0.05)
            self.assertLessEqual(good_audit["island_onset_mae_ms"], 30.0)
            self.assertEqual(good_audit["verbatim_coverage_ratio"], 1.0)
            self.assertEqual(good_audit["overlaps_count"], 0)

            # Old misaligned static shot-locked paraphrased cues MUST FAIL decisively
            bad_static_cues = [
                {"text": "أجواء جميلة في المهرجان", "start_s": 0.0, "end_s": 2.6},
                {"text": "جولة تسوق رائعة", "start_s": 2.6, "end_s": 5.5},
                {"text": "أشهى الأطعمة والحلويات", "start_s": 5.5, "end_s": 8.0},
            ]
            bad_audit = acs.audit_audio_caption_sync(bad_static_cues, wav_p, expected_script=script)
            self.assertFalse(bad_audit["passed"])
            codes = {v["code"] for v in bad_audit["violations"]}
            self.assertIn("SILENCE_BLEED_EXCEEDED", codes)
            self.assertIn("ONSET_SYNC_DRIFT_EXCEEDED", codes)
            self.assertIn("NON_VERBATIM_CAPTIONS", codes)

    def test_compositor_exact_word_timestamps_and_seam_guard_preservation(self) -> None:
        wt = [
            {"word": "ماكينة", "start_s": 6.70, "end_s": 7.21},
            {"word": "الفشار", "start_s": 7.21, "end_s": 7.73},
            {"word": "تشتغل،", "start_s": 7.73, "end_s": 8.12},
        ]
        states = art_comp._build_whole_word_reveal_states(
            "ماكينة الفشار تشتغل،",
            6.70,
            8.18,
            word_timestamps=wt,
        )
        self.assertEqual(len(states), 3)
        self.assertAlmostEqual(states[0]["start_s"], 6.70, places=2)
        self.assertEqual(states[0]["active_word_idx"], 0)
        self.assertAlmostEqual(states[1]["start_s"], 7.21, places=2)
        self.assertEqual(states[1]["active_word_idx"], 1)
        self.assertAlmostEqual(states[2]["start_s"], 7.73, places=2)
        self.assertEqual(states[2]["active_word_idx"], 2)
        self.assertAlmostEqual(states[2]["end_s"], 8.18, places=2)

        # Transition seam guard MUST NOT shift cues carrying exact acoustic word_timestamps
        guarded = art_comp.guard_caption_cues_from_transitions(
            [{"text": "ماكينة الفشار تشتغل،", "start_s": 6.70, "end_s": 8.18, "word_timestamps": wt}],
            transition_seams=[6.72],
        )
        self.assertAlmostEqual(guarded[0]["start_s"], 6.70, places=3)

    def test_35_mcp_tool_and_cli_audio_caption_sync(self) -> None:
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_align_audio_captions", names)

        with tempfile.TemporaryDirectory(prefix="cineflow_v15_1_cli_") as tmp:
            wav_p = Path(tmp) / "cli_vo.wav"
            _write_synthetic_speech_wav(wav_p, [(0.15, 1.35), (2.20, 3.40)], total_dur_s=3.8)
            script = "شوف الجو الحلو!\n\nأكل حار بحار!"

            mcp_res = craft_stdio_server.dispatch_tool_call(
                "cineflow_align_audio_captions",
                {"audio_path": str(wav_p), "script_text": script, "target_format": "9:16"},
            )
            self.assertTrue(mcp_res["sync_audit"]["passed"])
            self.assertEqual(mcp_res["alignment"]["word_count"], 6)

            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "lint_package.py"),
                    "audio-caption-sync",
                    "--audio",
                    str(wav_p),
                    "--script",
                    script,
                ],
                capture_output=True,
                text=True,
                timeout=30,
                check=True,
            )
            parsed = json.loads(proc.stdout)
            self.assertTrue(parsed["sync_audit"]["passed"])


if __name__ == "__main__":
    unittest.main()
