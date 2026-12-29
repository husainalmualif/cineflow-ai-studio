#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v18.1.0 — Custom Design Sheet Supremacy & Mandatory Approval Gate."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
MCP_DIR = REPO_ROOT / "mcp"
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import craft_stdio_server  # noqa: E402
import lint_package  # noqa: E402
import studio_config  # noqa: E402
import video_design_sheet_engine as vds  # noqa: E402


class TestV181CustomDesignSheetAndApprovalGate(unittest.TestCase):
    """Verify Case A (Attached Sheet Supremacy), Case B (Bespoke Approval Gate), CLI/MCP parity & privacy."""

    def test_version_and_reference_34_present(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "20.4.0")
        self.assertEqual(vds.ENGINE_VERSION, "20.4.0")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        ref34 = REPO_ROOT / "references" / "34-custom-design-sheet-supremacy-and-approval-gate.md"
        self.assertTrue(ref34.is_file())
        manifest_path = REPO_ROOT / "SKILL.md" if (REPO_ROOT / "SKILL.md").is_file() else REPO_ROOT / "GUIDE.md"
        self.assertTrue(manifest_path.is_file(), f"Missing root manifest: {manifest_path}")
        skill_bytes = manifest_path.stat().st_size
        self.assertLess(skill_bytes, 38 * 1024)

    def test_case_a_attached_custom_sheet_supremacy_and_zero_theme_bleed(self) -> None:
        custom_spec = {
            "aspect_ratio": "9:16",
            "visual_mood": "Clean flat two-layer pastel editorial banners over bright uncluttered video",
            "colors": {
                "primary_60_bg": "#D9CAC6",
                "secondary_30_surface": "#D6E2E5",
                "accent_10_focal": "#593A3A",
                "primary_text": "#414140",
            },
            "typography": {
                "headline_font": "Changa",
                "body_font": "Changa",
                "headline_size_px": 49,
                "body_size_px": 44,
            },
            "container_type": "flat_two_layer_asymmetric_corner",
            "border_radius_px": 54,
            "prohibitions": [
                "no_blur",
                "no_soft_shadow",
                "no_glow",
                "no_3d_tilt",
                "no_video_dimming",
            ],
        }
        res = vds.compile_custom_or_bespoke_design_sheet(
            project_name="Client_Attached_Sheet_Demo",
            custom_sheet_spec=custom_spec,
            render_style_frames=False,
        )
        self.assertEqual(res["status"], "ATTACHED_SHEET_LOCKED")
        self.assertEqual(res["sheet_source_mode"], "attached_custom_sheet")
        self.assertFalse(res["awaiting_user_approval"])
        self.assertTrue(res["pipeline_tracker"]["design_sheet_locked"])

        ds = res["design_sheet"]
        gov = ds["custom_sheet_governance"]
        self.assertTrue(gov["attached_sheet_overrides_defaults"])
        self.assertTrue(gov["default_studio_theme_bleed_blocked"])
        self.assertTrue(gov["enforced_prohibitions"]["no_blur"])
        self.assertTrue(gov["enforced_prohibitions"]["no_soft_shadow"])
        self.assertTrue(gov["enforced_prohibitions"]["no_glow"])
        self.assertTrue(gov["enforced_prohibitions"]["no_3d_tilt"])
        self.assertTrue(gov["enforced_prohibitions"]["no_video_dimming"])

        # Exact client hex colors preserved verbatim & zero backdrop blur applied
        self.assertEqual(ds["color_architecture"]["primary_60_bg"], "#D9CAC6")
        self.assertEqual(ds["color_architecture"]["secondary_30_surface"], "#D6E2E5")
        self.assertEqual(ds["color_architecture"]["accent_10_focal"], "#593A3A")
        self.assertEqual(ds["arabic_typography"]["container_style"]["backdrop_blur_px"], 0)
        self.assertEqual(
            gov["render_engineering_guardrails"]["arabic_banner_layout_engine"],
            "css_flexbox_inline_flex_auto_stretch",
        )
        self.assertEqual(
            gov["render_engineering_guardrails"]["zero_drift_concat_policy"],
            "exact_integer_frames_v_with_timescale_30000",
        )

    def test_case_b_bespoke_sheet_pauses_at_approval_gate_before_stage_4(self) -> None:
        res_pending = vds.compile_custom_or_bespoke_design_sheet(
            project_name="No_Sheet_Provided_Project",
            brief="تغطية إعلامية لفعالية ثقافية مجتمعية",
            target_format="9:16",
            render_style_frames=False,
        )
        self.assertEqual(res_pending["status"], "AWAITING_USER_APPROVAL")
        self.assertEqual(res_pending["sheet_source_mode"], "ai_bespoke_pending_approval")
        self.assertTrue(res_pending["awaiting_user_approval"])
        self.assertFalse(res_pending["pipeline_tracker"]["design_sheet_locked"])
        self.assertEqual(
            len(res_pending["design_sheet"]["custom_sheet_governance"]["approval_gate"]["bespoke_sheet_sections_required"]),
            9,
        )

        # Attempting to enter Stage 4 before approval MUST be strictly blocked!
        blocked = vds.advance_5stage_pipeline_tracker(
            res_pending["pipeline_tracker"],
            "4_Post_Production",
            strict=False,
        )
        self.assertFalse(blocked["passed_gate"])
        self.assertTrue(blocked["gate_blocked"])
        self.assertEqual(blocked["status"], "BLOCKED_BY_STAGE_3_GATE")

        # Even trying to force lock without explicit user approval while awaiting approval stays blocked
        still_blocked = vds.advance_5stage_pipeline_tracker(
            res_pending["pipeline_tracker"],
            "4_Post_Production",
            design_sheet_locked=True,
            strict=False,
        )
        self.assertFalse(still_blocked["passed_gate"])

        # Explicit user approval unlocks Stage 4 cleanly
        approved = vds.advance_5stage_pipeline_tracker(
            res_pending["pipeline_tracker"],
            "4_Post_Production",
            approved_by_user=True,
            strict=True,
        )
        self.assertTrue(approved["passed_gate"])
        self.assertFalse(approved["gate_blocked"])
        self.assertEqual(approved["sheet_source_mode"], "ai_bespoke_approved")
        self.assertEqual(approved["current_stage"], "4_Post_Production")

    def test_cli_and_mcp_parity_for_v18_1_approval_gate(self) -> None:
        mcp_pending = craft_stdio_server.dispatch_tool_call(
            "cineflow_compile_video_design_sheet",
            {
                "project_name": "MCP_Approval_Test",
                "brief": "عرض إبداعي لمنتج جديد",
                "target_format": "9:16",
                "require_user_approval": True,
                "render_style_frames": False,
            },
        )
        self.assertEqual(mcp_pending["status"], "AWAITING_USER_APPROVAL")
        self.assertTrue(mcp_pending["awaiting_user_approval"])

        mcp_blocked = craft_stdio_server.dispatch_tool_call(
            "cineflow_track_5stage_pipeline",
            {
                "tracker": mcp_pending["pipeline_tracker"],
                "advance_stage": "4_Post_Production",
            },
        )
        self.assertFalse(mcp_blocked["passed_gate"])

        mcp_approved = craft_stdio_server.dispatch_tool_call(
            "cineflow_track_5stage_pipeline",
            {
                "tracker": mcp_pending["pipeline_tracker"],
                "advance_stage": "4_Post_Production",
                "approved_by_user": True,
            },
        )
        self.assertTrue(mcp_approved["passed_gate"])

        with tempfile.TemporaryDirectory(prefix="cineflow_v181_cli_") as tmp:
            custom_json = Path(tmp) / "custom_sheet.json"
            custom_json.write_text(
                json.dumps(
                    {
                        "aspect_ratio": "9:16",
                        "colors": {
                            "primary_60_bg": "#D9CAC6",
                            "secondary_30_surface": "#D6E2E5",
                            "accent_10_focal": "#593A3A",
                            "primary_text": "#414140",
                        },
                        "prohibitions": ["no_blur", "no_video_dimming"],
                    }
                ),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "lint_package.py"),
                    "design-sheet",
                    "--custom-sheet-json",
                    str(custom_json),
                    "--format",
                    "9:16",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
                check=True,
            )
            parsed = json.loads(proc.stdout)
            self.assertEqual(parsed["status"], "ATTACHED_SHEET_LOCKED")
            self.assertEqual(parsed["sheet_source_mode"], "attached_custom_sheet")

    def test_privacy_leak_scan_zero_leaks(self) -> None:
        scan = lint_package.scan_privacy_leaks(REPO_ROOT)
        self.assertTrue(scan["passed"], f"Privacy leaks found: {scan.get('leaks')}")


if __name__ == "__main__":
    unittest.main()
