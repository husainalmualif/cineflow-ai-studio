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

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import assets_index_and_creative_vault_engine as aicv  # noqa: E402
import audio_caption_sync_engine as acs  # noqa: E402
import open_source_video_tools_hub as oshub  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import studio_config  # noqa: E402
import typography_engine as typo_eng  # noqa: E402
import verify_skill_references as vsr  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402


class TestV185PrerequisitesAndWorkstationProbe(unittest.TestCase):
    """Verify v18.5.0 prerequisites profile, workstation doctor, 13-app ArtCraft registry & zero leaks."""

    def test_version_and_repository_references_parity(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "21.0.2")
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

    def test_v20_4_universal_hw_scaler_setup_wizard_mcp_linker_and_upstream_doctor(self) -> None:
        u_dry = ppe.build_universal_hardware_encode_args(probe_live=False)
        self.assertEqual(u_dry["encoder"], "libx264")
        self.assertEqual(u_dry["vendor_tier"], "universal_cpu_libx264")
        self.assertFalse(u_dry["hardware_accelerated"])
        self.assertIn("bt709", u_dry["ffmpeg_video_args"])

        u_live = ppe.build_universal_hardware_encode_args(probe_live=True)
        self.assertIn(
            u_live["encoder"],
            {"h264_nvenc", "h264_videotoolbox", "h264_qsv", "h264_amf", "libx264"},
        )
        self.assertIn("bt709", u_live["ffmpeg_video_args"])

        wt = ppe.detect_whisper_compute_tier()
        self.assertIn(wt["recommended_device"], {"cuda", "cpu"})
        self.assertIn(wt["compute_type"], {"float16", "int8"})
        self.assertTrue(wt["install_cuda_dlls_only_if_nvidia"])

        hs = ppe.verify_craft_mcp_jsonrpc_handshake()
        self.assertTrue(hs["passed"], f"MCP JSON-RPC handshake failed: {hs}")
        self.assertEqual(hs["tool_count"], 61)
        self.assertEqual(hs["server_version"], "21.0.2")

        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / "mcp_config.json"
            cfg.write_text(
                json.dumps({"mcpServers": {"existing-server": {"command": "echo", "args": ["ok"]}}}),
                encoding="utf-8",
            )
            reg_res = ppe.register_antigravity_mcp_servers(
                config_path=str(cfg),
                register_artcraft_gateway=False,
                dry_run=False,
            )
            self.assertTrue(reg_res["written"])
            saved = json.loads(cfg.read_text(encoding="utf-8"))
            self.assertIn("existing-server", saved["mcpServers"])
            self.assertIn("cineflow-craft-mcp", saved["mcpServers"])

            wiz = ppe.build_guided_setup_wizard(
                verify_mcp_live=True,
                register_global_mcp=False,
                config_path=str(cfg),
                probe_gpu_live=False,
            )
            self.assertEqual(wiz["wizard_version"], "21.0.2")
            self.assertEqual(wiz["total_stations"], 6)
            self.assertEqual(len(wiz["stations"]), 6)
            self.assertIsInstance(wiz["ready_to_produce"], bool)

        drift = ppe.audit_upstream_tool_drift(check_pypi_live=False)
        self.assertEqual(drift["studio_version"], "21.0.2")
        self.assertTrue(drift["offline_deterministic_default"])
        for shield in (
            "open_standards_shield",
            "dynamic_runtime_discovery_shield",
            "centralized_registry_shield",
        ):
            self.assertTrue(drift["resilience_shields"][shield]["active"])

        for installer_rel in ("mcp/Install-CineFlowStudio.ps1", "mcp/project-setup.sh"):
            inst_path = REPO_ROOT / installer_rel
            self.assertTrue(inst_path.is_file(), f"Missing {installer_rel}")
            leak = scan_privacy_leaks(inst_path)
            self.assertTrue(leak["passed"], f"Privacy leak in {installer_rel}: {leak.get('findings', [])[:3]}")
            inst_txt = inst_path.read_text(encoding="utf-8")
            self.assertIn("21.0.2", inst_txt)
            self.assertIn("18", inst_txt)
            self.assertIn("61", inst_txt)
            self.assertNotIn("18.8.1", inst_txt)
            self.assertNotIn("53 tools", inst_txt)

    def test_v20_5_workspace_shield_glossary_libass_guard_safezone_qa_and_uv_probe(self) -> None:
        # 1. Workspace .geminiignore / .gitignore shield & starter glossary.json
        with tempfile.TemporaryDirectory() as td:
            idx = aicv.load_or_build_project_assets_index(td, create_dirs=True)
            self.assertEqual(idx["resolved_layout"], "project_assets_v2")
            gi = Path(td) / ".geminiignore"
            giti = Path(td) / ".gitignore"
            gl = Path(td) / "05_Scripts_Data" / "glossary.json"
            self.assertTrue(gi.is_file())
            self.assertTrue(giti.is_file())
            self.assertTrue(gl.is_file())
            gi_txt = gi.read_text(encoding="utf-8")
            self.assertIn("00_Source_Archive/", gi_txt)
            self.assertIn("06_Cache/", gi_txt)
            self.assertTrue(scan_privacy_leaks(gi)["passed"])
            self.assertTrue(scan_privacy_leaks(gl)["passed"])

            # 2. Whisper glossary.json priming & deterministic timed-word replacements
            custom_glossary = {
                "language": "ar",
                "dialect_hint": "لهجة خليجية طبيعية",
                "brand_terms": ["سينما فلو", "دافنشي ريزولف"],
                "replacements": {"سينيما فلو": "سينما فلو", "دافينشي": "دافنشي"},
            }
            cfg = acs.compile_whisper_glossary_config(custom_glossary)
            self.assertIn("سينما فلو", cfg["initial_prompt"])
            self.assertIn("دافنشي ريزولف", cfg["hotwords"])
            rep_w = acs.apply_glossary_replacements_to_words(
                [
                    {"word": "مرحبا", "start_s": 0.0, "end_s": 0.4},
                    {"word": "دافينشي،", "start_s": 0.45, "end_s": 0.9},
                ],
                custom_glossary,
            )
            self.assertEqual(rep_w["replacement_count"], 1)
            self.assertEqual(rep_w["words"][1]["word"], "دافنشي،")
            self.assertEqual(rep_w["words"][1]["start_s"], 0.45)

            # 3. libass / .ass double-reshaping ban (Presentation Forms-B detection)
            shaped = aicv.shape_arabic_zero_disconnect("سينما فلو")
            self.assertEqual(shaped["libass_ass_raw_utf8"], "سينما فلو")
            good_ass = "[Events]\nDialogue: 0,0:00:00.00,0:00:02.00,Default,,0,0,0,,سينما فلو\n"
            bad_ass = f"[Events]\nDialogue: 0,0:00:00.00,0:00:02.00,Default,,0,0,0,,{shaped['drawtext_visual_fallback']}\n"
            self.assertTrue(aicv.audit_libass_raw_logical_arabic_guard(good_ass, filename="ok.ass")["passed"])
            bad_guard = aicv.audit_libass_raw_logical_arabic_guard(bad_ass, filename="bad.ass")
            self.assertFalse(bad_guard["passed"])
            self.assertEqual(bad_guard["issue_code"], "AR_LIBASS_PRE_RESHAPED_PRESENTATION_FORMS")
            lint_bad = typo_eng.lint_arabic_typography_code(bad_ass, filename="bad.ass", context="video")
            self.assertFalse(lint_bad["passed"])
            self.assertIn("AR_LIBASS_PRE_RESHAPED_PRESENTATION_FORMS", [i["rule_id"] for i in lint_bad["issues"]])
            self.assertTrue(typo_eng.lint_arabic_typography_code(good_ass, filename="ok.ass", context="video")["passed"])

            # 4. Safe-Zone Visual QA Contact Sheet & 00_Source_Archive protection
            try:
                from PIL import Image as _pil_img  # type: ignore

                f_dir = Path(td) / "frames"
                f_dir.mkdir()
                for n in range(1, 5):
                    _pil_img.new("RGB", (180, 320), (30 * n, 50, 90)).save(f_dir / f"f{n}.png")
                out_qa = Path(td) / "06_Cache" / "QA_Frames" / "qa_safezones.png"
                qa_res = ppe.render_visual_qa_contact_sheet_with_safezones(
                    f_dir, out_qa, aspect_ratio="9:16", grid_cols=2, max_frames=4, cell_width=180
                )
                self.assertTrue(qa_res["rendered"])
                self.assertTrue(out_qa.is_file())
                self.assertEqual(qa_res["frame_count"], 4)
                with self.assertRaises(PermissionError):
                    ppe.render_visual_qa_contact_sheet_with_safezones(
                        f_dir, Path(td) / "00_Source_Archive" / "bad.png"
                    )
            except ImportError:
                pass

        # 5. Optional uv sidecar discovery & archived stable-ts warning
        hpr = ppe.probe_high_performance_workstation()
        self.assertIn("uv_and_sidecar_isolation_v20_5", hpr)
        uv_info = hpr["uv_and_sidecar_isolation_v20_5"]
        self.assertTrue(uv_info["optional_sidecars_only"])
        self.assertTrue(any("stable-ts" in pkg for pkg in uv_info["archived_avoid_packages"]))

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
