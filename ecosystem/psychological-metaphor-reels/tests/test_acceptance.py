#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Black-box acceptance test suite for `psychological-metaphor-reels` v2.1.0."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, Tuple

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
REEL_ENGINE = SCRIPTS_DIR / "reel_engine.py"
AUDIT_REEL = SCRIPTS_DIR / "audit_reel.py"

sys.path.insert(0, str(SCRIPTS_DIR))
import audit_reel  # noqa: E402
import domain_catalog  # noqa: E402
import motion_layers  # noqa: E402
import safe_zone_ass  # noqa: E402

EXPECTED_DOMAINS: Tuple[str, ...] = (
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

_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_HARAKAT_RE = re.compile(r"[\u064B-\u0652\u0670]")
_USER_HOME_RE = re.compile(
    r"(?:[A-Za-z]:[/\\]+" + r"Users" + r"[/\\]+|/Users/|/home/)(?!(?:<|YOUR_|USERNAME\b))[A-Za-z0-9._-]+",
    re.IGNORECASE,
)


def _run_cli(script: Path, *args: str, timeout: int = 120) -> subprocess.CompletedProcess:
    """Execute a CLI Python script with UTF-8 output capture."""
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
        check=False,
    )


def _ffprobe_json(media_path: Path) -> Dict[str, Any]:
    """Run ffprobe on a media file and return parsed stream and format JSON."""
    proc = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(media_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=20,
        check=True,
    )
    return json.loads(proc.stdout)


class TestAcceptanceCLIPlan9Domains(unittest.TestCase):
    """Requirement 1: CLI `plan` across all 9 domains."""

    def test_cli_plan_all_nine_domains(self) -> None:
        """Verify CLI `plan` across all 9 domains for palettes, fonts, BPM, SFX, and acts."""
        palettes_seen: Dict[Tuple[str, ...], str] = {}
        supported_sfx = {
            "whoosh_fast",
            "whoosh_heavy",
            "ui_tick",
            "hud_lock",
            "pop_bright",
            "counter_tick_burst",
            "riser_tension",
            "sub_impact",
            "paper_snap",
            "shutter_click",
            "chime_reveal",
            "glitch_zap",
        }

        for domain_id in EXPECTED_DOMAINS:
            with self.subTest(domain=domain_id):
                res = _run_cli(REEL_ENGINE, "plan", "--domain", domain_id)
                self.assertEqual(res.returncode, 0, f"plan failed for {domain_id}: {res.stderr}")
                bp = json.loads(res.stdout)

                dom = bp["domain"]
                self.assertEqual(dom["id"], domain_id)
                self.assertIn("design_school", dom)
                self.assertIn("id", dom["design_school"])
                self.assertIn("family", dom["design_school"])
                self.assertIn("cognitive_style_lock", dom)
                self.assertIn("color_lock_70_20_10", dom["cognitive_style_lock"])

                # Distinct 5-color hex palette
                pal = dom["palette"]
                self.assertEqual(set(pal.keys()), {"bg", "surface", "text", "accent1", "accent2"})
                for k, hex_val in pal.items():
                    self.assertRegex(hex_val, _HEX_RE, f"{domain_id} palette.{k} invalid hex: {hex_val}")
                pal_sig = tuple(pal[k].upper() for k in ("bg", "surface", "text", "accent1", "accent2"))
                self.assertNotIn(
                    pal_sig,
                    palettes_seen,
                    f"{domain_id} duplicates palette of {palettes_seen.get(pal_sig)}",
                )
                palettes_seen[pal_sig] = domain_id

                # <= 2 Arabic font families declared and actively used
                fonts = dom["fonts"]
                declared_ar = fonts["arabic_families"]
                self.assertGreaterEqual(len(declared_ar), 1)
                self.assertLessEqual(len(declared_ar), 2)
                active_ar = {
                    fonts["hook"]["family"],
                    fonts["caption"]["family"],
                    fonts["hud"]["family"],
                }
                self.assertLessEqual(len(active_ar), 2)
                self.assertTrue(active_ar.issubset(set(declared_ar)))

                # Energetic BPM >= 98
                bpm = int(dom["music"]["bpm"])
                self.assertGreaterEqual(bpm, 98, f"{domain_id} BPM {bpm} < 98")
                self.assertLessEqual(bpm, 138, f"{domain_id} BPM {bpm} > 138")

                # Interactive SFX triggers + emitted blueprint cues
                sfx_triggers = dom["sfx_triggers"]
                self.assertGreaterEqual(len(sfx_triggers), 4)
                for cue_name in sfx_triggers.values():
                    self.assertIn(cue_name, supported_sfx)
                self.assertGreaterEqual(len(bp["sfx_cues"]), 4)
                for cue in bp["sfx_cues"]:
                    self.assertIn(cue["sfx"], supported_sfx)
                    self.assertGreaterEqual(float(cue["time_s"]), 0.0)

                # Valid 4-act script with diacritized tts_text & clean display_text bursts
                acts = dom["acts"]
                self.assertEqual(len(acts), 4)
                ratios = {item["act"]: item["diacritic_ratio"] for item in bp["act_diacritic_ratios"]}
                prev_end = -0.01
                for idx, act in enumerate(acts, start=1):
                    self.assertEqual(act["act"], idx)
                    t0, t1 = act["time_range_s"]
                    self.assertGreaterEqual(t0, prev_end)
                    self.assertGreater(t1, t0)
                    prev_end = t1

                    tts = act["tts_text"].strip()
                    self.assertTrue(tts)
                    self.assertTrue(_HARAKAT_RE.search(tts), f"{domain_id} act {idx} tts_text lacks diacritics")
                    self.assertGreaterEqual(ratios[idx], 0.85, f"{domain_id} act {idx} ratio {ratios[idx]} < 0.85")

                    bursts = act.get("display_bursts", [])
                    self.assertGreaterEqual(len(bursts), 1)
                    for b in bursts:
                        self.assertTrue(b.strip())
                        self.assertNotIn("\u2014", b)
                        self.assertNotIn("{", b)

                self.assertGreaterEqual(len(bp["subtitle_events"]), 4)
                self.assertEqual(bp["subtitle_events"][0]["zone"], "hook")


class TestAcceptanceSafeZoneAllDomains(unittest.TestCase):
    """Requirement 2: All-9-domain ASS generation & pixel-bbox safe-zone compliance."""

    def test_all_nine_domains_pixel_bbox_compliance(self) -> None:
        """Verify ASS subtitle generation and pixel-bbox safe-zone audit across all 9 domains."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for domain_id in EXPECTED_DOMAINS:
                with self.subTest(domain=domain_id):
                    plan_res = _run_cli(REEL_ENGINE, "plan", "--domain", domain_id, "--duration", "20")
                    self.assertEqual(plan_res.returncode, 0, plan_res.stderr)
                    bp = json.loads(plan_res.stdout)

                    # Pick representative hook + burst captions from the domain blueprint
                    hook_ev = next(e for e in bp["subtitle_events"] if e["zone"] == "hook")
                    cap_evs = [e for e in bp["subtitle_events"] if e["zone"] == "caption"][:3]
                    sample_events = [hook_ev, *cap_evs]

                    ass_path = tmp / f"{domain_id}.ass"
                    srt_path = tmp / f"{domain_id}.srt"
                    built = safe_zone_ass.build_ass_and_srt(
                        sample_events,
                        domain_id=domain_id,
                        ass_out=ass_path,
                        srt_out=srt_path,
                    )
                    self.assertTrue(ass_path.exists())
                    self.assertGreaterEqual(built["event_count"], 2)

                    # Verify >= 118px hook / >= 104px burst sizes in generated metadata & Style lines
                    for ev in built["events"]:
                        if ev["zone"] == "hook":
                            self.assertGreaterEqual(ev["font_size_px"], 118)
                        else:
                            self.assertGreaterEqual(ev["font_size_px"], 104)

                    ass_txt = ass_path.read_text(encoding="utf-8")
                    for line in ass_txt.splitlines():
                        if line.startswith("Style:"):
                            cols = line.split(",")
                            sname = cols[0].replace("Style:", "").strip().lower()
                            fsize = float(cols[2])
                            if "hook" in sname:
                                self.assertGreaterEqual(fsize, 118.0)
                            elif "caption" in sname:
                                self.assertGreaterEqual(fsize, 104.0)
                        elif line.startswith("Dialogue:"):
                            self.assertIn("\\pos(510,", line)
                            self.assertIn(safe_zone_ass.RLE, line)
                            self.assertIn(safe_zone_ass.PDF, line)

                    # Run CLI pixel-bbox audit via audit_reel.py --ass
                    aud_res = _run_cli(AUDIT_REEL, "--ass", str(ass_path))
                    self.assertEqual(aud_res.returncode, 0, f"{domain_id} ASS audit failed: {aud_res.stdout} {aud_res.stderr}")
                    aud = json.loads(aud_res.stdout)
                    self.assertTrue(aud["passed"], f"{domain_id} failed: {aud}")
                    sz = aud["ass_safe_zone"]
                    self.assertTrue(sz["passed"], f"{domain_id} violations: {sz['violations']}")
                    self.assertGreaterEqual(sz["checked_frames"], 2)

                    for fr in sz["frames"]:
                        bb = fr["bbox"]
                        self.assertGreaterEqual(bb["x_min"], 60)
                        self.assertLessEqual(bb["x_max"], 960)
                        self.assertGreaterEqual(bb["y_min"], 252)
                        self.assertLessEqual(bb["y_max"], 1532)
                        if fr["zone"] == "hook":
                            self.assertGreaterEqual(bb["y_min"], 252)
                            self.assertLessEqual(bb["y_max"], 560)
                        elif fr["zone"] == "caption":
                            self.assertGreaterEqual(bb["y_min"], 1130)
                            self.assertLessEqual(bb["y_max"], 1532)


class TestAcceptanceGate2AndGate1B(unittest.TestCase):
    """Requirement 3: GATE 2 hard credit boundary & GATE 1B infeasible shot rejection."""

    def test_gate2_credit_boundary_and_gate1b_rejections(self) -> None:
        """Verify Gate 2 credit boundary enforcement and Gate 1B infeasible shot rejections."""
        # 1. Domain estimate halts at GATE 2 with non-zero credits
        g2_res = _run_cli(REEL_ENGINE, "estimate-gate2", "--domain", "economics", "--resolution", "720p")
        self.assertEqual(g2_res.returncode, 0, g2_res.stderr)
        g2 = json.loads(g2_res.stdout)
        self.assertEqual(g2["gate"], "GATE_2_CREDIT_APPROVAL_REQUIRED")
        self.assertTrue(g2["requires_explicit_user_approval"])
        self.assertFalse(bool(g2.get("approved", False)))
        self.assertGreater(g2["total_credits"], 0)
        self.assertIn("zero_credit_track_a_alternative", g2)

        # 2. Custom infeasible shots fail GATE 1B via CLI
        bad_shots = [
            {
                "shot_index": 1,
                "duration_s": 3.2,
                "spoken_text": "هذه تسع كلمات عربية سريعة جداً تتجاوز المعدل المسموح",
                "prop_actions": 1,
                "visual_prompt": "Clean dark studio desk",
                "mode": "dialogue",
            },
            {
                "shot_index": 2,
                "duration_s": 5.0,
                "spoken_text": "لقطة واضحة",
                "prop_actions": 3,
                "visual_prompt": "Clean dark studio desk",
                "mode": "dialogue",
            },
            {
                "shot_index": 3,
                "duration_s": 5.0,
                "spoken_text": "هواء نقي",
                "prop_actions": 1,
                "visual_prompt": "Dark calm desk with no flames and no smoke",
                "mode": "dialogue",
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            shots_file = Path(tmpdir) / "bad_shots.json"
            shots_file.write_text(json.dumps(bad_shots, ensure_ascii=False), encoding="utf-8")

            bad_res = _run_cli(
                REEL_ENGINE,
                "estimate-gate2",
                "--shots-json",
                str(shots_file),
                "--resolution",
                "360p",
            )
            self.assertEqual(bad_res.returncode, 0, bad_res.stderr)
            rep = json.loads(bad_res.stdout)

            self.assertEqual(rep["gate"], "GATE_2_CREDIT_APPROVAL_REQUIRED")
            self.assertTrue(rep["requires_explicit_user_approval"])
            self.assertFalse(rep["gate_1b_all_passed"])
            self.assertGreater(rep["total_credits"], 0)

            shot_map = {s["shot_index"]: s["gate_1b"] for s in rep["shots"]}
            # > 2.0 words/sec rejected
            self.assertFalse(shot_map[1]["passed"])
            self.assertGreater(shot_map[1]["words_per_sec"], 2.0)
            # > 2 prop actions rejected
            self.assertFalse(shot_map[2]["passed"])
            self.assertGreater(shot_map[2]["prop_actions"], 2)
            # negative-token flame hazard flagged
            self.assertTrue(
                any("negative emitter" in w.lower() or "flames" in w.lower() for w in shot_map[3]["warnings"]),
                f"Expected negative emitter warning, got: {shot_map[3]}",
            )


class TestAcceptanceTrackALocalClip(unittest.TestCase):
    """Requirement 4: Track A local short clip normalization & CLI integration."""

    def test_track_a_synthetic_clip_normalization_and_build_demo(self) -> None:
        """Verify Track A clip normalization and end-to-end `build-demo --clips` output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            raw_clip = tmp / "synthetic_720x1280.mp4"

            # Generate synthetic local clip (720x1280, 2s, 24fps)
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc2=s=720x1280:d=2:r=24",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(raw_clip),
                ],
                check=True,
                timeout=30,
            )
            self.assertTrue(raw_clip.exists())

            # 1. Direct Track A Scale-to-COVER 1080x1920 CFR 30fps normalization
            norm_cover = tmp / "norm_cover.mp4"
            motion_layers.normalize_local_clip(
                raw_clip,
                norm_cover,
                target_duration_s=1.8,
                target_fps=30,
                placement="cover",
                strip_audio=True,
            )
            info_cover = _ffprobe_json(norm_cover)
            v_cover = next(s for s in info_cover["streams"] if s["codec_type"] == "video")
            self.assertEqual(int(v_cover["width"]), 1080)
            self.assertEqual(int(v_cover["height"]), 1920)
            self.assertEqual(v_cover["r_frame_rate"], "30/1")
            self.assertEqual(v_cover["avg_frame_rate"], "30/1")

            # 2. Direct Track A focal_card 810x540 CFR 30fps normalization
            norm_card = tmp / "norm_card.mp4"
            motion_layers.normalize_local_clip(
                raw_clip,
                norm_card,
                target_duration_s=1.8,
                target_fps=30,
                placement="focal_card",
                strip_audio=True,
            )
            info_card = _ffprobe_json(norm_card)
            v_card = next(s for s in info_card["streams"] if s["codec_type"] == "video")
            self.assertEqual(int(v_card["width"]), 810)
            self.assertEqual(int(v_card["height"]), 540)
            self.assertEqual(v_card["r_frame_rate"], "30/1")

            # 3. End-to-end reel_engine.py build-demo --clips Track A integration
            out_dir = tmp / "track_a_demo"
            demo_res = _run_cli(
                REEL_ENGINE,
                "build-demo",
                "--domain",
                "technology",
                "--duration",
                "4",
                "--fps",
                "30",
                "--clips",
                str(raw_clip),
                "--out",
                str(out_dir),
                timeout=120,
            )
            self.assertEqual(demo_res.returncode, 0, f"build-demo --clips failed: {demo_res.stderr}")
            report = json.loads(demo_res.stdout)
            self.assertTrue(report["passed"], f"Track A build-demo audit failed: {report}")
            self.assertEqual(report["video"]["track"], "Track_A_Local_Clips")

            master_mp4 = Path(report["mp4_path"])
            self.assertTrue(master_mp4.exists())
            info_master = _ffprobe_json(master_mp4)
            v_master = next(s for s in info_master["streams"] if s["codec_type"] == "video")
            self.assertEqual(int(v_master["width"]), 1080)
            self.assertEqual(int(v_master["height"]), 1920)
            self.assertEqual(v_master["r_frame_rate"], "30/1")
            self.assertEqual(v_master["avg_frame_rate"], "30/1")


class TestAcceptancePrivacyAndFontVault(unittest.TestCase):
    """Requirement 5: Privacy leak scan, 29-OFL/43-font vault verification, and RTL audit."""

    def test_audit_reel_leak_scan_and_check_fonts_cli(self) -> None:
        """Verify `audit_reel.py` CLI passes leak scan, font vault, and RTL shaping checks."""
        res = _run_cli(AUDIT_REEL, "--leak-scan", "--check-fonts", "--check-rtl")
        self.assertEqual(res.returncode, 0, f"audit_reel failed: {res.stdout} {res.stderr}")
        payload = json.loads(res.stdout)
        self.assertTrue(payload["passed"])
        self.assertTrue(payload["leak_scan"]["passed"])
        self.assertEqual(payload["leak_scan"]["finding_count"], 0)
        self.assertTrue(payload["rtl_shaping"]["passed"])
        self.assertTrue(payload["font_vault"]["passed"])
        self.assertEqual(payload["font_vault"]["fvar_failures"], [])
        self.assertEqual(payload["font_vault"]["fallback_hits"], [])
        fonts_dir = Path(payload["font_vault"]["fonts_dir"])
        has_commercial = (fonts_dir / "LyonArabic-DisplayBold.ttf").is_file()
        expected_min = 43 if has_commercial else 29
        self.assertGreaterEqual(payload["font_vault"]["disk_font_count"], expected_min)

    def test_open_ofl_29_fallback_remapping_without_commercial_fonts(self) -> None:
        """Verify OFL fallback font remapping and ASS safe-zone compliance without commercial fonts."""
        src_vault = domain_catalog.resolve_fonts_dir()
        if not src_vault.is_dir():
            self.skipTest("Arabic studio fonts directory not present")
        non_ofl = set(domain_catalog.OPEN_FALLBACK_SPECS.keys())
        ofl_files = [p for p in src_vault.glob("*.ttf") if p.name not in non_ofl]
        if len(ofl_files) < 29:
            self.skipTest("Expected at least 29 OFL .ttf files for fallback simulation")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ofl_dir = tmp / "ofl_29_only"
            ofl_dir.mkdir(parents=True, exist_ok=True)
            for fp in ofl_files:
                shutil.copy2(fp, ofl_dir / fp.name)
            reg_src = src_vault / "font_registry.json"
            if reg_src.is_file():
                shutil.copy2(reg_src, ofl_dir / "font_registry.json")

            # Verify open_fallback_slug remapping in domain_catalog and safe_zone_ass
            reg = domain_catalog.load_font_registry(ofl_dir)
            self.assertGreaterEqual(reg["disk_font_count"], 29)
            remapped_lyon = domain_catalog.resolve_font_asset(
                {"family": "Lyon Arabic Display", "ass_fontname": "Lyon Arabic Display Bold", "ass_bold": 0, "fontfile": "LyonArabic-DisplayBold.ttf"},
                registry=reg,
            )
            self.assertTrue(remapped_lyon["remapped"])
            self.assertEqual(remapped_lyon["fontfile"], "Cairo-Bold.ttf")
            self.assertEqual(remapped_lyon["family"], "Cairo")

            for dom_id in ("psychology", "stories"):
                ass_p = tmp / f"ofl_{dom_id}.ass"
                built = safe_zone_ass.build_ass_and_srt(
                    [
                        {"text": "عَقْلُكَ يَخْدَعُكَ", "start_s": 0.0, "end_s": 1.8, "zone": "hook"},
                        {"text": "أَسْرَارُ الْبَرَاكِين", "start_s": 1.8, "end_s": 3.6, "zone": "caption"},
                    ],
                    domain_id=dom_id,
                    fonts_dir=ofl_dir,
                    ass_out=ass_p,
                )
                self.assertTrue(any("remapped to OFL fallback" in w for w in built["warnings"]))
                aud = safe_zone_ass.audit_ass_safe_zone(ass_p, fonts_dir=ofl_dir)
                self.assertTrue(aud["passed"], f"OFL fallback ASS audit failed for {dom_id}: {aud['violations']}")

            # Verify CLI --check-fonts against 29-OFL-only subset
            cli_res = _run_cli(AUDIT_REEL, "--check-fonts", "--fonts-dir", str(ofl_dir))
            self.assertEqual(cli_res.returncode, 0, cli_res.stderr)
            cli_payload = json.loads(cli_res.stdout)
            self.assertTrue(cli_payload["passed"])
            self.assertEqual(cli_payload["font_vault"]["fallback_hits"], [])
            self.assertGreaterEqual(cli_payload["font_vault"]["disk_font_count"], 29)

    def test_acceptance_suite_has_zero_hardcoded_user_paths(self) -> None:
        """Verify this acceptance test file contains no hardcoded user home paths or leaks."""
        self_path = Path(__file__).resolve()
        self_text = self_path.read_text(encoding="utf-8")
        self.assertIsNone(_USER_HOME_RE.search(self_text))
        scan = audit_reel.run_leak_scan([self_path])
        self.assertTrue(scan["passed"], f"Self leak scan findings: {scan['findings']}")


if __name__ == "__main__":
    unittest.main()
