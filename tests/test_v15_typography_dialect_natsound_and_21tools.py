#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive verification suite for CineFlow AI Studio v15.0.0:
- Kinetic Video Typography Science (No Center-Slab Law, Arabic Type Semiotics, HyperFrames CSS,
  lower_pocket_halo / festival_display_burst / kinetic_word_pop RGBA compositor)
- 15-Dialect Creator Energy & Anti-Cliché Storytelling (54 banned clichés, BAHRAINI_URBAN_CREATOR)
- Per-Clip Diegetic Audio Micro-Harvester (4-bucket classifier, Nat-Sound Pop WAV, offline Whisper)
- Complete 21-Tool (22 Entries) Free/Open-Source Antigravity Arsenal & 10-Format NLE Exporters
  (OTIO, FCP7 XML xmeml, capcut-cli spec.json, antigravity_script.json)
- 4 New CLI Subcommands & 34-Tool Craft MCP Parity
"""

from __future__ import annotations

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
from xml.etree import ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "mcp"))

import art_direction_compositor as art_comp  # noqa: E402
import craft_stdio_server  # noqa: E402
import diegetic_audio_harvester as dah  # noqa: E402
import kinetic_typography_director as ktd  # noqa: E402
import nle_project_exporters as nle_exp  # noqa: E402
import open_source_video_tools_hub as ost_hub  # noqa: E402
import storytelling_and_dialect_energy as sde  # noqa: E402
import studio_config  # noqa: E402


def _make_synthetic_clip_with_audio(out_mp4: Path, *, mode: str, duration_s: float = 2.0) -> None:
    """Create a lightweight synthetic MP4 with deterministic audio profile for harvester tests."""
    sr = 16000
    n_samples = int(sr * duration_s)
    wav_path = out_mp4.with_suffix(".wav")
    frames = bytearray()
    for i in range(n_samples):
        t = i / sr
        if mode == "foley_sizzle":
            # Crisp bursty sizzle / ambient impulse texture (high ZCR, low harmonic flatness)
            val = 0.22 * math.sin(2.0 * math.pi * (1800.0 + 700.0 * math.sin(17.0 * t)) * t)
            if (i % 7) == 0:
                val *= 1.6
        elif mode == "speech_burst":
            # Syllabic 4 Hz modulated midrange vocal formant
            env = max(0.0, math.sin(2.0 * math.pi * 2.5 * t))
            val = 0.45 * env * (
                0.6 * math.sin(2.0 * math.pi * 220.0 * t)
                + 0.4 * math.sin(2.0 * math.pi * 660.0 * t)
            )
        elif mode == "wind_rumble":
            # Heavy low-frequency sub-100 Hz rumble
            val = 0.65 * math.sin(2.0 * math.pi * 45.0 * t)
        else:
            # Loud sustained compressed harmonic PA music chord
            val = 0.58 * (
                0.4 * math.sin(2.0 * math.pi * 110.0 * t)
                + 0.35 * math.sin(2.0 * math.pi * 220.0 * t)
                + 0.25 * math.sin(2.0 * math.pi * 330.0 * t)
            )
        sample = max(-32767, min(32767, int(val * 32767)))
        frames.extend(struct.pack("<h", sample))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return
    cmd = [
        ffmpeg_bin, "-y",
        "-f", "lavfi", "-i", f"color=c=#1b1b24:s=320x180:r=24:d={duration_s}",
        "-i", str(wav_path),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
        "-c:a", "aac", "-b:a", "96k", "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, capture_output=True, text=True, timeout=45, check=True)
    wav_path.unlink(missing_ok=True)


class TestV15TypographyDialectNatsoundAnd21Tools(unittest.TestCase):
    """End-to-end verification suite for CineFlow AI Studio v15.0.0."""

    def test_kinetic_typography_semiotics_anti_slab_and_compositor_modes(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        self.assertEqual(len(ktd.ARABIC_TYPE_SEMIOTICS_MATRIX), 5)
        for mode in ("lower_pocket_halo", "festival_display_burst", "kinetic_word_pop"):
            self.assertIn(mode, art_comp.CANONICAL_BACKING_MODES)

        plan = ktd.plan_kinetic_video_typography(
            "مهرجان ليلي حماسي لأكل الشارع والمشويات",
            genre="auto",
            target_format="9:16",
            shot_count=12,
            hook_text="يا جماعة شوفوا!",
        )
        self.assertEqual(plan["genre"], "festive_street_energetic")
        self.assertLessEqual(plan["fonts"]["max_arabic_families"], 2)
        self.assertEqual(plan["backing_mode"], "lower_pocket_halo")
        self.assertGreaterEqual(plan["body_center_y_ratio"], 0.70)
        self.assertLessEqual(plan["body_center_y_ratio"], 0.80)
        self.assertIn("hyperframes_css_preset", plan)
        self.assertIn("@keyframes", plan["hyperframes_css_preset"])

        # Center-slab occlusion audit must FAIL the old v14 center gray box on shots 2..12
        bad_cues = [
            {"id": i, "start_s": i * 2.0, "end_s": (i + 1) * 2.0, "text": f"لقطة {i}", "center_y_ratio": 0.54}
            for i in range(6)
        ]
        bad_audit = ktd.audit_typography_anti_slab(
            bad_cues,
            backing_mode="frosted_glass_pill",
            aspect_ratio="9:16",
            caption_font="Cairo",
            hook_font="Cairo",
            genre="festive_street_energetic",
        )
        self.assertFalse(bad_audit["passed"])
        self.assertGreaterEqual(len(bad_audit["violations"]), 2)

        # New v15 lower_pocket_halo + expressive hook passes cleanly
        good_cues = [
            {"id": 0, "start_s": 0.0, "end_s": 2.0, "text": "يا جماعة شوفوا!", "is_hook": True, "center_y_ratio": 0.44, "backing_mode": "festival_display_burst"},
            {"id": 1, "start_s": 2.0, "end_s": 4.2, "text": "شوي حار بحار", "center_y_ratio": 0.74, "backing_mode": "lower_pocket_halo"},
            {"id": 2, "start_s": 4.2, "end_s": 6.5, "text": "أي ركن بتبدي؟", "center_y_ratio": 0.74, "backing_mode": "kinetic_word_pop"},
        ]
        good_audit = ktd.audit_typography_anti_slab(
            good_cues,
            backing_mode="lower_pocket_halo",
            aspect_ratio="9:16",
            caption_font="Tajawal",
            hook_font="Marhey",
            genre="festive_street_energetic",
        )
        self.assertTrue(good_audit["passed"], msg=f"Unexpected anti-slab violations: {good_audit}")

    def test_15_dialect_creator_energy_and_anti_cliche_lint(self) -> None:
        self.assertEqual(len(sde.DIALECT_CREATOR_REGISTERS), 15)
        self.assertIn("BAHRAINI_URBAN_CREATOR", sde.DIALECT_CREATOR_REGISTERS)
        self.assertIn("YEMENI", sde.DIALECT_CREATOR_REGISTERS)
        self.assertIn("SUDANESE", sde.DIALECT_CREATOR_REGISTERS)
        self.assertGreaterEqual(len(sde.BANNED_CLICHE_PATTERNS), 45)

        # Stiff brochure script must FAIL with multiple clichés detected
        brochure = "أجواء لا تفوّت في هذا المهرجان! مرحباً بكم في تجربة استثنائية حيث تجتمع النكهات في كل زاوية، لا تفوتوا الفرصة."
        bad = sde.lint_anti_cliche_and_creator_energy(brochure, dialect="BAHRAINI_URBAN_CREATOR", content_type="event_reel")
        self.assertFalse(bad["passed"])
        self.assertGreaterEqual(bad["cliche_count"], 3)
        self.assertLess(bad["interactive_energy_score"], 60)

        # Enthusiastic authentic interactive Bahraini creator script must PASS with 0 clichés
        authentic = (
            "يا جماعة شوفوا الجو هني الليلة! من أول ما تدش، ريحة الشوي الحار بحار تصك بالراس، "
            "والقدر الفضي يفوح بخاره! ترى طافكم النودلز على الصاج بروحها بدينار واحد، "
            "قولي بالتعليقات أي ركن بتبدي فيه ومنشن ربعك وياك!"
        )
        good = sde.lint_anti_cliche_and_creator_energy(authentic, dialect="BAHRAINI_URBAN_CREATOR", content_type="event_reel")
        self.assertTrue(good["passed"], msg=f"Authentic script failed lint: {good}")
        self.assertEqual(good["cliche_count"], 0)
        self.assertGreaterEqual(good["interactive_energy_score"], 80)

        bp = sde.build_interactive_creator_script_blueprint(
            "ليلة أكل الشارع والحرف",
            dialect="BAHRAINI_URBAN_CREATOR",
            sensory_anchors=["طشطشة الصاج", "بخار القدر الفضي", "سعر ١ دينار"],
            duration_s=34.0,
        )
        self.assertEqual(bp["dialect"], "BAHRAINI_URBAN_CREATOR")
        self.assertGreaterEqual(len(bp["acts"]), 4)
        self.assertIn("tts_style_prompt_en", bp)

    def test_diegetic_audio_harvester_and_whisper_probe(self) -> None:
        self.assertTrue(
            {"clean_speech_or_call", "clean_foley_nat_sound", "pa_music_bleed", "wind_or_handling_noise"}.issubset(
                set(dah.DIEGETIC_AUDIO_BUCKETS)
            )
        )
        whisper_info = dah.probe_and_load_offline_whisper()
        self.assertIn("offline_available", whisper_info)
        self.assertIn("recommended_backend", whisper_info)

        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg unavailable in test environment")

        with tempfile.TemporaryDirectory(prefix="cineflow_v15_audio_") as tmp:
            td = Path(tmp)
            c1 = td / "clip_01_foley.mp4"
            c2 = td / "clip_02_pa.mp4"
            c3 = td / "clip_03_speech.mp4"
            _make_synthetic_clip_with_audio(c1, mode="foley_sizzle")
            _make_synthetic_clip_with_audio(c2, mode="pa_music")
            _make_synthetic_clip_with_audio(c3, mode="speech_burst")

            report = dah.harvest_folder_diegetic_audio(td, max_workers=2, sample_s=2.0)
            self.assertEqual(report["total_clips"], 3)
            self.assertEqual(len(report["clips"]), 3)
            for c in report["clips"]:
                self.assertIn(c["bucket"], dah.DIEGETIC_AUDIO_BUCKETS)

            edl = [
                {"source_path": str(c1), "trim_start_s": 0.0, "duration_s": 1.8, "timeline_start_s": 0.0, "timeline_end_s": 1.8},
                {"source_path": str(c2), "trim_start_s": 0.0, "duration_s": 1.8, "timeline_start_s": 1.8, "timeline_end_s": 3.6},
                {"source_path": str(c3), "trim_start_s": 0.0, "duration_s": 1.8, "timeline_start_s": 3.6, "timeline_end_s": 5.4},
            ]
            out_wav = td / "natsound_bed.wav"
            bed_res = dah.render_diegetic_natsound_bed_wav(
                edl,
                report,
                out_wav,
                total_duration_s=5.4,
                speech_windows=[{"start_s": 0.2, "end_s": 1.8}, {"start_s": 3.4, "end_s": 5.0}],
            )
            self.assertTrue(out_wav.is_file())
            self.assertGreater(out_wav.stat().st_size, 44_000)
            self.assertEqual(bed_res["sample_rate"], 48000)

    def test_21_open_source_tools_registry_and_10_nle_exporters(self) -> None:
        val = ost_hub.validate_open_source_tools_registry()
        self.assertTrue(val["valid"], msg=f"Open-source tools registry errors: {val}")
        self.assertEqual(val["total_tools"], 22)
        self.assertEqual(val["categories_count"], 5)

        routed = ost_hub.route_open_source_video_tools(
            "export timeline to DaVinci Resolve Free and CapCut Desktop with local Whisper captions and HyperFrames HTML motion",
            limit=10,
        )
        self.assertGreaterEqual(len(routed["recommended_tools"]), 4)

        yt = ost_hub.build_ytdlp_reference_analysis_plan("https://example.com/ref-reel", out_dir="out/ref_study")
        self.assertTrue(yt["valid"])
        self.assertGreaterEqual(len(yt["pipeline_steps"]), 4)
        self.assertIn("yt-dlp", json.dumps(yt["pipeline_steps"], ensure_ascii=False))

        sample_pkg = {
            "meta": {"title": "CineFlow v15 10-Exporter Proof", "aspect_ratio": "9:16", "fps": 30},
            "execution_blocks": [
                {
                    "block_index": 1,
                    "shots": [
                        {"shot_id": "S01", "duration_s": 3.0, "video_path": "clip01.mp4", "prompt_text": "Night market hook"},
                        {"shot_id": "S02", "duration_s": 3.5, "video_path": "clip02.mp4", "prompt_text": "Sizzling grill closeup"},
                    ],
                }
            ],
            "subtitles": [
                {"start_s": 0.1, "end_s": 2.6, "text": "يا جماعة شوفوا الجو!"},
                {"start_s": 3.1, "end_s": 6.2, "text": "الشوي حار بحار!"},
            ],
        }
        with tempfile.TemporaryDirectory(prefix="cineflow_v15_nle_") as tmp:
            bundles = nle_exp.export_all_nle_bundles(sample_pkg, tmp)
            expected_10 = {
                "capcut", "fcpxml", "edl", "davinci_resolve", "after_effects", "blender",
                "otio", "fcp7_xml", "capcut_cli", "antigravity_script",
            }
            self.assertEqual(set(bundles.keys()), expected_10)

            # Verify valid OTIO JSON schema
            otio_data = json.loads(Path(bundles["otio"]["path"]).read_text(encoding="utf-8"))
            self.assertEqual(otio_data["OTIO_SCHEMA"], "Timeline.1")
            self.assertGreaterEqual(len(otio_data["tracks"]["children"]), 2)

            # Verify valid FCP7 xmeml XML
            fcp7_root = ET.fromstring(Path(bundles["fcp7_xml"]["path"]).read_text(encoding="utf-8"))
            self.assertEqual(fcp7_root.tag, "xmeml")
            self.assertIsNotNone(fcp7_root.find(".//sequence"))

            # Verify capcut_cli_spec.json and antigravity_script.json
            cc_spec = json.loads(Path(bundles["capcut_cli"]["path"]).read_text(encoding="utf-8"))
            self.assertIn("clips", cc_spec)
            ag_script = json.loads(Path(bundles["antigravity_script"]["path"]).read_text(encoding="utf-8"))
            self.assertIn("scenes", ag_script)

    def test_34_mcp_tools_and_v15_cli_subcommands(self) -> None:
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        for req in (
            "cineflow_kinetic_typography_plan",
            "cineflow_anti_cliche_and_dialect_energy",
            "cineflow_harvest_diegetic_audio",
            "cineflow_route_21_opensource_tools",
        ):
            self.assertIn(req, names)

        r1 = craft_stdio_server.dispatch_tool_call(
            "cineflow_kinetic_typography_plan",
            {"brief": "مهرجان أكل الشارع والليالي الشعبية", "target_format": "9:16"},
        )
        self.assertEqual(r1["backing_mode"], "lower_pocket_halo")

        r2 = craft_stdio_server.dispatch_tool_call(
            "cineflow_anti_cliche_and_dialect_energy",
            {"script_text": "أجواء لا تفوّت وتجربة استثنائية!", "dialect": "BAHRAINI_URBAN_CREATOR"},
        )
        self.assertFalse(r2["passed"])

        r3 = craft_stdio_server.dispatch_tool_call(
            "cineflow_harvest_diegetic_audio",
            {"whisper_probe": True},
        )
        self.assertIn("offline_available", r3)

        r4 = craft_stdio_server.dispatch_tool_call(
            "cineflow_route_21_opensource_tools",
            {"validate_registry": True},
        )
        self.assertTrue(r4["valid"])
        self.assertEqual(r4["total_tools"], 22)

        # Smoke test CLI commands via subprocess
        for cli_args in (
            ["typo-mood-route", "مهرجان ليلي حماسي", "--format", "9:16"],
            ["anti-cliche-lint", "يا جماعة شوفوا هني شلون الشوي حار بحار! أي ركن بتبدي؟", "--dialect", "BAHRAINI_URBAN_CREATOR"],
            ["harvest-nat-sound", "--whisper-probe"],
            ["open-tools-route", "--validate"],
        ):
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "scripts" / "lint_package.py"), *cli_args],
                capture_output=True,
                text=True,
                timeout=30,
                check=True,
            )
            parsed = json.loads(proc.stdout)
            self.assertIsInstance(parsed, dict)


if __name__ == "__main__":
    unittest.main()
