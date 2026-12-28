#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression suite for CineFlow AI Studio v20.1.0:
Official Blender 5.1+/5.3+ & Blender Lab MCP Studio Integration
(2.5D Multi-Plane Parallax & Cutout Armatures, 3D Exploded Glass Layer Stack,
Turnaround+Expression Sheet Compiler, 6-Pillar Router, B1..B6 Safety Auditor,
Workstation Probe, CLI #80 & Craft MCP #61).
"""

from __future__ import annotations

import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import blender_25d_and_3d_studio_engine as bl_eng  # noqa: E402  # pylint: disable=wrong-import-position
import craft_stdio_server  # noqa: E402  # pylint: disable=wrong-import-position
import nle_project_exporters as nle_exp  # noqa: E402  # pylint: disable=wrong-import-position
import post_production_engine as post_eng  # noqa: E402  # pylint: disable=wrong-import-position
import studio_config  # noqa: E402  # pylint: disable=wrong-import-position


class TestV201Blender25DAnd3DStudio(unittest.TestCase):
    """Verify v20.1.0 Blender 5.1+/5.3+ engine, guardrails B1..B6, CLI #80, and Craft MCP #61."""

    def test_version_and_registry_integrity(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "20.1.0")
        self.assertEqual(bl_eng.ENGINE_VERSION, "20.1.0")
        reg = bl_eng.load_blender_studio_registry()
        self.assertEqual(reg["min_blender_version"], "5.1.0")
        self.assertEqual(len(reg["six_pillars"]), 6)
        self.assertEqual(len(reg["turnaround_sheet_spec"]["angles"]), 3)
        self.assertEqual(len(reg["turnaround_sheet_spec"]["expressions"]), 6)

    def test_guardrails_b1_b4_safety_auditor(self) -> None:
        # 1. Catch live MCP read_factory_settings hazard (B4)
        bad_reset = bl_eng.audit_blender_bpy_script_safety("import bpy\nbpy.ops.wm.read_factory_settings()")
        self.assertFalse(bad_reset["passed"])
        self.assertIn("B4_MCP_UNLOAD_HAZARD", {v["code"] for v in bad_reset["violations"]})

        # 2. Catch primitive 3D humanoid mannequin (B1 / RULE #3)
        bad_human = bl_eng.audit_blender_bpy_script_safety(
            "import bpy\n# anime character head\nbpy.ops.mesh.primitive_uv_sphere_add()"
        )
        self.assertFalse(bad_human["passed"])
        self.assertIn("B1_PRIMITIVE_HUMANOID_BAN", {v["code"] for v in bad_human["violations"]})

        # 3. Catch AgX desaturation washout on NPR 2.5D SHADELESS scenes (B2)
        bad_agx = bl_eng.audit_blender_bpy_script_safety(
            "scene.view_settings.view_transform = 'AgX'",
            mode="npr_25d",
        )
        self.assertFalse(bad_agx["passed"])
        self.assertIn("B2_NPR_COLOR_WASHOUT", {v["code"] for v in bad_agx["violations"]})

        # 4. Catch Blender 5.3 Gaussian Splat Apply Transform bug (B4)
        bad_splat = bl_eng.audit_blender_bpy_script_safety(
            "# Import 3D Gaussian Splats .spz\nbpy.ops.object.transform_apply(scale=True)",
            mode="lit_3d",
        )
        self.assertFalse(bad_splat["passed"])
        self.assertIn("B4_SPLAT_APPLY_TRANSFORM_BUG", {v["code"] for v in bad_splat["violations"]})

    def test_perspective_compensated_frustum_math(self) -> None:
        res = bl_eng.compute_perspective_compensated_planes(aspect_ratio="9:16", camera_y=-6.0, ref_plane_y=0.0)
        self.assertTrue(res["valid"])
        by_id = {p["id"]: p for p in res["planes"]}
        self.assertAlmostEqual(by_id["characters_hero"]["scale_factor"], 1.0, places=5)
        self.assertGreater(by_id["sky_far"]["scale_factor"], 2.0)
        self.assertLess(by_id["foliage_fg"]["scale_factor"], 1.0)
        self.assertGreater(by_id["foliage_fg"]["parallax_velocity_ratio"], 1.0)

    def test_turnaround_and_25d_rig_and_exploded_stack_compilers(self) -> None:
        tp = bl_eng.compile_turnaround_and_expression_sheet_plan(["@HeroChar_A", "@HeroChar_B"])
        self.assertTrue(tp["valid"])
        self.assertEqual(len(tp["character_sheets"]), 2)
        self.assertEqual(len(tp["character_sheets"][0]["expressions"]), 6)

        rig = bl_eng.compile_blender_25d_multiplane_and_cutout_rig_py(duration_s=5.0, fps=30, aspect_ratio="9:16")
        self.assertTrue(rig["valid"])
        self.assertTrue(rig["safety_audit"]["passed"])
        ast.parse(rig["bpy_script"])
        self.assertIn("BLENDER_EEVEE", rig["bpy_script"])
        self.assertIn('view_transform = "Standard"', rig["bpy_script"])
        self.assertNotIn("read_factory_settings", rig["bpy_script"])

        stack = bl_eng.compile_exploded_3d_layer_stack_py(duration_s=4.0, fps=30, aspect_ratio="9:16")
        self.assertTrue(stack["valid"])
        self.assertTrue(stack["safety_audit"]["passed"])
        ast.parse(stack["bpy_script"])
        self.assertEqual(stack["layer_count"], 6)

    def test_6pillar_router_workstation_probe_and_exporter(self) -> None:
        r_anime = bl_eng.route_blender_6pillar_studio_workflow("2.5D anime multi-plane parallax and cutout rig")
        self.assertEqual(r_anime["selected_pillar"], "animation_25d_rigify_gp3")
        self.assertEqual(r_anime["recommended_view_transform"], "Standard")

        r_splat = bl_eng.route_blender_6pillar_studio_workflow("Import Gaussian Splat .spz scan with ACES lighting")
        self.assertEqual(r_splat["selected_pillar"], "modeling_geonodes_splats")
        self.assertEqual(r_splat["recommended_view_transform"], "ACES 2.0")

        probe = post_eng.probe_high_performance_workstation()
        self.assertIn("blender_3d_25d_studio", probe)
        self.assertIn("official_mcp_addon_installed", probe["blender_3d_25d_studio"])

        with tempfile.TemporaryDirectory() as td:
            out_py = Path(td) / "cam_rig.py"
            exp = nle_exp.export_blender_camera_rig_py(
                {"title": "NPRDemo", "npr_25d_mode": True, "blocks": [{"duration_s": 4.0}]},
                str(out_py),
            )
            self.assertEqual(exp["frames"], 120)
            src = out_py.read_text(encoding="utf-8")
            ast.parse(src)
            self.assertIn("BLENDER_EEVEE", src)
            self.assertIn("'Standard'", src)

    def test_cli_80_and_craft_mcp_61(self) -> None:
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_blender_25d_and_3d_studio", names)

        mcp_res = craft_stdio_server.dispatch_tool_call(
            "cineflow_blender_25d_and_3d_studio",
            {"mode": "exploded_stack", "aspect_ratio": "9:16", "duration_s": 4.0},
        )
        self.assertTrue(mcp_res["valid"])

        proc = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "lint_package.py"), "blender-25d-studio", "--mode", "route_6pillar", "--brief", "Grease Pencil v3 2D storyboard"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        cli_out = json.loads(proc.stdout)
        self.assertTrue(cli_out["valid"])
        self.assertEqual(cli_out["selected_pillar"], "animation_25d_rigify_gp3")


if __name__ == "__main__":
    unittest.main()
