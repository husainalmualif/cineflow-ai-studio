#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v18.5.0:
- 5-Tier High-Performance Workstation Prerequisites (`requirements-high-perf.txt` & Reference #36)
  with strict `opencv-python-headless` conflict guard (no co-installed bare `opencv-python`).
- `probe_environment_and_media()` / `probe_high_performance_workstation()` returning structured
  `high_performance_readiness` (`tier_1_stdlib_core` | `tier_2_high_perf_local` | `tier_3_super_studio_full`).
- 13-App Native Rust `ArtCraft` Suite metadata (`anicraft`, `figcraft`, `wordcraft`, `gridcraft`
  added without disturbing the 22 open-source registry entries).
- Version parity across `studio_config`, `pyproject.toml`, `README.md`, `CHANGELOG.md`, `SKILL.md`,
  zero broken/orphan links, and zero `RULE #1` privacy/user-path leaks.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import open_source_video_tools_hub as oshub  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import studio_config  # noqa: E402
import verify_skill_references as vsr  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402


class TestV185PrerequisitesAndWorkstationProbe(unittest.TestCase):
    """Verify v18.5.0 prerequisites profile, workstation doctor, 13-app ArtCraft registry & zero leaks."""

    def test_version_and_repository_references_parity(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "20.3.0")
        errors = vsr.verify_repository_references(REPO_ROOT)
        self.assertEqual(errors, [], f"Reference verification errors: {errors}")

    def test_upstream_external_sources_and_remotion_4_0_551_sync(self) -> None:
        rem_dir = REPO_ROOT / "references" / "remotion_skills_official"
        attr_text = (rem_dir / "UPSTREAM_ATTRIBUTION.md").read_text(encoding="utf-8")
        self.assertIn("v4.0.551", attr_text)
        skill_dirs = sorted(d.name for d in rem_dir.iterdir() if d.is_dir())
        self.assertEqual(len(skill_dirs), 14, f"Expected 14 Remotion skills, got {skill_dirs}")
        for required in (
            "remotion-elements/SKILL.md",
            "remotion-render/opentimeline.md",
            "remotion-studio/markers.md",
            "remotion-markup/video-matting.md",
        ):
            self.assertTrue((rem_dir / required).is_file(), f"Missing {required}")

        for rel in (
            "README.md",
            "SKILL.md",
            "scripts/studio_config.py",
            "scripts/sync_remotion_skills.py",
            "references/remotion-v4-mastery.md",
            "references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md",
        ):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("4.0.539", txt, f"Stale Remotion 4.0.539 reference in {rel}")
            self.assertNotIn("majedalzaabi", txt, f"Moved 404 repo handle in {rel}")

        reg = oshub.load_open_source_tools_registry()
        snap = reg.get("upstream_verified_snapshot") or {}
        self.assertEqual(snap.get("remotion"), "v4.0.551")
        self.assertEqual(snap.get("video_ad_editor_canonical_repo"), "majedphotos/video-ad-editor")

    def test_requirements_high_perf_manifest_and_opencv_conflict_guard(self) -> None:
        req_file = REPO_ROOT / "requirements-high-perf.txt"
        self.assertTrue(req_file.is_file(), f"Missing {req_file}")
        lines = [
            ln.strip()
            for ln in req_file.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        pkg_names = [re.split(r"[<>=!~;\s]", ln, maxsplit=1)[0].strip().lower() for ln in lines]
        for expected in (
            "faster-whisper",
            "opencv-python-headless",
            "arabic-reshaper",
            "python-bidi",
            "opentimelineio",
            "pillow",
            "scipy",
            "jsonschema",
        ):
            self.assertIn(expected, pkg_names, f"Missing {expected} in requirements-high-perf.txt")
        self.assertNotIn(
            "opencv-python",
            pkg_names,
            "Bare opencv-python must not be co-listed with opencv-python-headless (cv2 conflict).",
        )

    def test_probe_environment_includes_high_performance_readiness(self) -> None:
        probe = ppe.probe_environment_and_media()
        self.assertIn("available_tools", probe)
        self.assertIn("high_performance_readiness", probe)

        hpr = probe["high_performance_readiness"]
        self.assertIn(
            hpr["readiness_tier"],
            {"tier_1_stdlib_core", "tier_2_high_perf_local", "tier_3_super_studio_full"},
        )
        for key in (
            "core_clis",
            "python_accelerators",
            "hardware_video_encoders",
            "desktop_nles",
            "native_rust_artcraft_suite",
            "missing_recommendations",
        ):
            self.assertIn(key, hpr)

        for accel in (
            "faster_whisper",
            "opencv_headless",
            "arabic_reshaper",
            "python_bidi",
            "opentimelineio",
            "pillow",
            "scipy",
            "jsonschema",
        ):
            self.assertIn(accel, hpr["python_accelerators"])
            self.assertIsInstance(hpr["python_accelerators"][accel], bool)

        self.assertIn("davinci_resolve", hpr["desktop_nles"])
        self.assertIn("capcut_desktop", hpr["desktop_nles"])
        self.assertEqual(hpr["native_rust_artcraft_suite"]["supported_total"], 18)
        self.assertEqual(
            hpr["setup_guide"],
            "references/36-workstation-prerequisites-and-high-performance-setup.md",
        )

    def test_13_app_artcraft_registry_and_zero_collision_with_22_os_tools(self) -> None:
        reg = oshub.load_open_source_tools_registry()
        val = oshub.validate_open_source_tools_registry(reg)
        self.assertTrue(val["valid"], f"Registry validation errors: {val.get('errors')}")
        self.assertEqual(val["total_tools"], 22)

        suite = oshub.get_native_desktop_craft_suite(reg)
        app_ids = {app["id"] for app in suite.get("apps", [])}
        self.assertEqual(len(app_ids), 18, f"Expected 18 Craft apps, found {sorted(app_ids)}")
        for required_app in (
            "anicraft",
            "figcraft",
            "vectorcraft",
            "lightcraft",
            "wordcraft",
            "gridcraft",
            "texturecraft",
            "materialcraft",
            "cadcraft",
            "stencilcraft",
            "craftanything",
        ):
            self.assertIn(required_app, app_ids)
        self.assertIn("flags.toml", suite.get("launcher_toggle_required", ""))

        matched = oshub.match_native_desktop_companions("تحريك أيقونات 2d anicraft وبطاقات figcraft", reg)
        matched_ids = [m["id"] for m in matched]
        self.assertIn("anicraft", matched_ids)
        self.assertIn("figcraft", matched_ids)

    def test_v20_3_turbo_pipeline_nvenc_sharding_void_gate_and_external_browser(self) -> None:
        handoff = ppe.build_external_browser_download_handoff(
            "https://www.flowmusic.app/song/demo-id",
            platform="flowmusic",
            expected_ext=".wav",
            auto_open=False,
        )
        self.assertEqual(handoff["webview_max_blob_attempts"], 1)
        self.assertEqual(handoff["expected_extension"], ".wav")
        self.assertIn("https://www.flowmusic.app/song/demo-id", handoff["external_browser_launch_command"])

        nv_dry = ppe.build_nvenc_hardware_encode_args(probe_live=False)
        self.assertEqual(nv_dry["encoder"], "libx264")
        self.assertIn("bt709", nv_dry["ffmpeg_video_args"])

        nv_live = ppe.build_nvenc_hardware_encode_args(probe_live=True)
        self.assertIn(nv_live["encoder"], {"h264_nvenc", "libx264"})
        self.assertIn("bt709", nv_live["ffmpeg_video_args"])

        plan = ppe.plan_sharded_seek_t_workers(1182, workers=4, fps=30)
        self.assertEqual(plan["worker_count"], 4)
        self.assertEqual(sum(s["frame_count"] for s in plan["shards"]), 1182)
        for idx in range(len(plan["shards"]) - 1):
            self.assertEqual(plan["shards"][idx]["end_frame_exclusive"], plan["shards"][idx + 1]["start_frame"])

        try:
            import tempfile
            from PIL import Image as _pil_img  # type: ignore

            with tempfile.TemporaryDirectory() as td:
                bad_p = Path(td) / "black_void.png"
                good_p = Path(td) / "bright_plate.png"
                _pil_img.new("RGB", (64, 64), (0, 0, 0)).save(bad_p)
                _pil_img.new("RGB", (64, 64), (120, 90, 60)).save(good_p)
                bad_res = ppe.audit_pre_mux_alpha_and_black_void([str(bad_p)])
                good_res = ppe.audit_pre_mux_alpha_and_black_void([str(good_p)])
                self.assertFalse(bad_res["passed"])
                self.assertTrue(good_res["passed"])
        except ImportError:
            pass

    def test_v18_5_docs_and_manifest_zero_privacy_leaks(self) -> None:
        ref_doc = REPO_ROOT / "references" / "36-workstation-prerequisites-and-high-performance-setup.md"
        self.assertTrue(ref_doc.is_file())
        for target in (
            REPO_ROOT / "README.md",
            REPO_ROOT / "SKILL.md",
            REPO_ROOT / "CHANGELOG.md",
            REPO_ROOT / "pyproject.toml",
            REPO_ROOT / "requirements-high-perf.txt",
            REPO_ROOT / "scripts" / "post_production_engine.py",
            REPO_ROOT / "resources" / "open_source_21_tools_registry.json",
            ref_doc,
        ):
            res = scan_privacy_leaks(target)
            self.assertTrue(
                res["passed"],
                f"Privacy leak in {target.name}: {res.get('findings', [])[:3]}",
            )


if __name__ == "__main__":
    unittest.main()
