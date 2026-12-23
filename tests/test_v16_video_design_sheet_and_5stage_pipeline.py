#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v16.0.0 — Living Video Design Sheet, 5-Stage Lifecycle & Creative Trinity.

Covers:
1. Version parity (`STUDIO_VERSION == "16.0.0"`) & `37`-Tool Craft MCP (`cineflow_compile_video_design_sheet`,
   `cineflow_track_5stage_pipeline`).
2. WCAG AAA `>= 7.0:1` relative-luminance contrast math & automatic remediation on low-contrast inputs.
3. Context-to-Style 4-archetype inference & pixel-exact platform safe zones (`9:16`, `4:5`, `16:9`, `1:1`).
4. 5-Stage Production Pipeline Tracker enforcing Stage-3 Look-Dev Lock (`MUST_COMPLETE_BEFORE_TIMELINE_EDIT`).
5. End-to-end `compile_living_video_design_sheet` + 4 real PNG Style Frames + interactive RTL HTML lookbook
   + `Lyria 4` 4-way Stem-Split mixing matrix + Visual Calm bounds + Pre-Export 10-Point Forensic QC Gate.
6. JSON Schema validation against `resources/video_design_sheet_schema.json` (when `jsonschema` is installed).
7. Stage-3 auto-integration inside `footage_montage_director.compile_omni_footage_montage_plan`.
8. CLI (`design-sheet`, `pipeline-tracker`, `design-sheet-qc`) & MCP dispatch parity.
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import jsonschema
except ImportError:
    jsonschema = None

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
MCP_DIR = REPO_ROOT / "mcp"
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import craft_stdio_server  # noqa: E402
import footage_montage_director as fmd  # noqa: E402
import studio_config  # noqa: E402
import video_design_sheet_engine as vds  # noqa: E402


class TestV16LivingDesignSheetAnd5StagePipeline(unittest.TestCase):
    """End-to-end verification of CineFlow AI Studio v16.0.0."""

    def test_version_and_37_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        self.assertEqual(vds.ENGINE_VERSION, "18.1.0")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_compile_video_design_sheet", names)
        self.assertIn("cineflow_track_5stage_pipeline", names)

    def test_wcag_aaa_contrast_math_and_auto_remediation(self) -> None:
        self.assertGreaterEqual(vds.compute_wcag_contrast_ratio("#FFFFFF", "#0B0F19"), 18.0)
        self.assertLess(vds.compute_wcag_contrast_ratio("#777777", "#888888"), 2.0)

        remediated = vds.ensure_wcag_aaa_palette(
            primary_bg="#64748B",
            secondary_surface="#94A3B8",
            accent_focal="#EAB308",
            primary_text="#E2E8F0",
            min_ratio=7.0,
        )
        self.assertTrue(remediated["wcag_aaa_passed"])
        self.assertTrue(remediated["auto_adjusted"])
        self.assertGreaterEqual(remediated["contrast_ratio_primary"], 7.0)
        self.assertGreaterEqual(remediated["contrast_ratio_secondary"], 7.0)

    def test_4_archetype_inference_and_4_platform_safe_zones(self) -> None:
        self.assertEqual(
            vds.infer_archetype_from_context(brief="تقرير مالي ومؤسسي لشركة استشارات قانونية"),
            "formal_editorial",
        )
        self.assertEqual(
            vds.infer_archetype_from_context(brief="عرض تسويقي حماسي لإطلاق منتج ومهرجان ليلي"),
            "high_energy_commercial",
        )
        self.assertEqual(
            vds.infer_archetype_from_context(brief="فيلم وثائقي سينمائي هادئ عن التراث والقصص التاريخية"),
            "calm_cinematic",
        )
        self.assertEqual(
            vds.infer_archetype_from_context(brief="شرح خطوات درس تعليمي وتدريبي لمشروع تخرج جامعي"),
            "structured_explainer",
        )

        expected_safe = {
            "9:16": (240, 420, 150, 90),
            "4:5": (150, 210, 120, 120),
            "1:1": (110, 160, 110, 110),
            "16:9": (90, 140, 160, 160),
        }
        for fmt, (t_c, b_c, r_c, l_c) in expected_safe.items():
            res = vds.compile_living_video_design_sheet(target_format=fmt, out_dir=None, render_style_frames=False)
            sz = res["design_sheet"]["safe_zones_px"]
            self.assertEqual((sz["top_clearance"], sz["bottom_clearance"], sz["right_clearance"], sz["left_clearance"]), (t_c, b_c, r_c, l_c))
            self.assertTrue(sz["protect_face_bounding_box"])

    def test_stage_3_mandatory_gate_blocks_timeline_until_locked(self) -> None:
        trk = vds.build_5stage_pipeline_tracker(project_name="GateTest", design_sheet_locked=False)
        blocked = vds.advance_5stage_pipeline_tracker(trk, "4_Post_Production", strict=False)
        self.assertFalse(blocked["passed_gate"])
        self.assertTrue(blocked["gate_blocked"])
        self.assertEqual(blocked["status"], "BLOCKED_BY_STAGE_3_GATE")

        with self.assertRaises(ValueError):
            vds.advance_5stage_pipeline_tracker(trk, "4_Post_Production", strict=True)

        unlocked = vds.advance_5stage_pipeline_tracker(
            trk,
            "4_Post_Production",
            design_sheet_locked=True,
            strict=True,
        )
        self.assertTrue(unlocked["passed_gate"])
        self.assertFalse(unlocked["gate_blocked"])
        self.assertEqual(unlocked["current_stage"], "4_Post_Production")

    def test_full_compilation_4_png_style_frames_board_and_10_point_qc(self) -> None:
        schema = json.loads((REPO_ROOT / "resources" / "video_design_sheet_schema.json").read_text(encoding="utf-8"))
        tpl = json.loads((REPO_ROOT / "templates" / "video_design_sheet.template.json").read_text(encoding="utf-8"))
        if jsonschema is not None:
            jsonschema.validate(instance=tpl, schema=schema)

        with tempfile.TemporaryDirectory(prefix="cineflow_v16_ds_") as tmp:
            out_dir = Path(tmp) / "00_Design_Sheet"
            script = (
                "أهلاً بكم في دليل الإنتاج الاحترافي. "
                "مقارنة واضحة بين المونتاج العشوائي ونظام الديزاين شيت بنمو 3x في الاحتفاظ. "
                "خطوة أولى تثبيت الهوية اللونية ثم توليد 4 إطارات مرجعية في Google Flow. "
                "تحذير مهم: تجنب تقطيع العنوان العربي. "
                "ابدأ الآن بتطبيق نظام CineFlow Studio."
            )
            res = vds.compile_living_video_design_sheet(
                project_name="Living_Sheet_Test",
                brief="شرح خطوات إنتاج فيديو احترافي بتقنية الديزاين شيت",
                script_text=script,
                target_format="9:16",
                archetype="auto",
                duration_s=36.0,
                out_dir=out_dir,
                render_style_frames=True,
            )

            self.assertEqual(res["status"], "STAGE_3_LOCKED")
            ds = res["design_sheet"]
            if jsonschema is not None:
                jsonschema.validate(instance=ds, schema=schema)

            # Verify Lyria 4 4-Way Stem Split mixing matrix
            stems = ds["creative_trinity_orchestration"]["sonic_identity_engine"]["stem_split_mixing_dbfs"]
            self.assertEqual(stems["vocals_stem_during_speech"], "MUTED")
            self.assertLessEqual(stems["keys_synths_stem_during_speech"], -26)
            self.assertEqual(stems["drums_stem_during_speech"], -20)
            self.assertEqual(stems["bass_stem_during_speech"], -21)

            # Verify Visual Calm & Action Choreography
            choreo = ds["action_choreography"]
            self.assertTrue(choreo["visual_calm_compliant"])
            self.assertLessEqual(choreo["graphic_time_share_ratio"], 0.68)

            # Verify Spelling Doubt Ledger extracted Latin/numeric tokens without blocking
            self.assertGreaterEqual(len(ds["doubt_ledger"]), 1)

            # Verify all files & 4 valid PNG Style Frames
            self.assertTrue((out_dir / "design_sheet.json").is_file())
            self.assertTrue((out_dir / "production_pipeline_tracker.json").is_file())
            self.assertTrue((out_dir / "trinity_handoff_bundle.json").is_file())
            self.assertTrue((out_dir / "design_sheet_board.html").is_file())

            sf_res = res["style_frames"]
            self.assertEqual(sf_res["frame_count"], 4)
            for frame_info in sf_res["frames"]:
                fp = Path(frame_info["path"])
                self.assertTrue(fp.is_file())
                raw = fp.read_bytes()
                self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
                w_ihdr, h_ihdr = struct.unpack(">II", raw[16:24])
                self.assertEqual((w_ihdr, h_ihdr), (540, 960))

            # Verify 10-Point Forensic QC Gate passed 10/10
            qc = res["qc_10_point_gate"]
            self.assertTrue(qc["passed"])
            self.assertEqual(qc["passed_count"], 10)
            self.assertEqual(qc["score_10"], 10.0)

    def test_stage_3_auto_integrated_in_montage_plan(self) -> None:
        plan = fmd.compile_omni_footage_montage_plan(
            story_text="قصة نجاح إبداعية تبدأ بخطوة واضحة وتتحول إلى مشروع ملهم بنسبة 200%.",
            profile="story_cinema",
            target_format="16:9",
        )
        self.assertIn("living_design_sheet", plan)
        self.assertIn("production_pipeline_tracker", plan)
        self.assertTrue(plan["production_pipeline_tracker"]["design_sheet_locked"])
        self.assertEqual(plan["living_design_sheet"]["technical_specs"]["aspect_ratio"], "16:9")

    def test_cli_and_mcp_parity(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cineflow_v16_cli_") as tmp:
            ds_dir = Path(tmp) / "ds_out"
            mcp_ds = craft_stdio_server.dispatch_tool_call(
                "cineflow_compile_video_design_sheet",
                {
                    "project_name": "MCP_DesignSheet",
                    "brief": "عرض تسويقي سريع لمنتج تقني",
                    "target_format": "9:16",
                    "out_dir": str(ds_dir),
                    "render_style_frames": True,
                },
            )
            self.assertEqual(mcp_ds["status"], "STAGE_3_LOCKED")
            self.assertTrue(mcp_ds["qc_10_point_gate"]["passed"])

            mcp_trk = craft_stdio_server.dispatch_tool_call(
                "cineflow_track_5stage_pipeline",
                {
                    "tracker": mcp_ds["pipeline_tracker"],
                    "advance_stage": "4_Post_Production",
                    "design_sheet_locked": True,
                },
            )
            self.assertTrue(mcp_trk["passed_gate"])

            mcp_qc = craft_stdio_server.dispatch_tool_call(
                "cineflow_track_5stage_pipeline",
                {
                    "audit_design_sheet": mcp_ds["design_sheet"],
                    "style_frames_dir": str(ds_dir / "style_frames"),
                    "measured_lufs": -14.2,
                    "measured_dbtp": -1.2,
                },
            )
            self.assertTrue(mcp_qc["passed"])
            self.assertEqual(mcp_qc["passed_count"], 10)

            # CLI subcommands: design-sheet, pipeline-tracker, design-sheet-qc
            cli_dir = Path(tmp) / "cli_ds"
            p1 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "lint_package.py"),
                    "design-sheet",
                    "--brief",
                    "تقرير أعمال ومال احترافي",
                    "--format",
                    "16:9",
                    "--render-style-frames",
                    "--out-dir",
                    str(cli_dir),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
                check=True,
            )
            parsed1 = json.loads(p1.stdout)
            self.assertEqual(parsed1["status"], "STAGE_3_LOCKED")

            p2 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "lint_package.py"),
                    "pipeline-tracker",
                    "--tracker-json",
                    str(cli_dir / "production_pipeline_tracker.json"),
                    "--advance-stage",
                    "4_Post_Production",
                    "--lock-design-sheet",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
                check=True,
            )
            parsed2 = json.loads(p2.stdout)
            self.assertTrue(parsed2["passed_gate"])

            p3 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "lint_package.py"),
                    "design-sheet-qc",
                    "--design-sheet",
                    str(cli_dir / "design_sheet.json"),
                    "--style-frames-dir",
                    str(cli_dir / "style_frames"),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
                check=True,
            )
            parsed3 = json.loads(p3.stdout)
            self.assertTrue(parsed3["passed"])
            self.assertEqual(parsed3["passed_count"], 10)


if __name__ == "__main__":
    unittest.main()
