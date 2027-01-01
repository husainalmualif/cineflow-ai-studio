#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression suite for CineFlow AI Studio v23.0.0:
Official Blender 5.1+/5.3+ & Blender Lab MCP Executable Studio Integration
(2.5D Multi-Plane Parallax & Cutout Armatures, 3D Exploded Glass Layer Stack,
Turnaround+Expression Sheet Compiler, Batch Commercial Product Renderer,
VFX Shadow Catcher + 16-bit Multi-Layer EXR 5.0+ CompositorNodeTree,
48kHz WAV VSE Strips + Slotted Action Audio-Reactive Baker, 85mm 3-Point Turntable,
VRAM Hygiene with 5.3 Gaussian Splat Immunity, Declarative MCP JSON Compiler,
5 Wire-by-Wire Node Blueprints, 6-Pillar Router, B1..B7 Safety Auditor,
Workstation Probe, CLI #80 & Craft MCP #61 Frozen at 61 Tools).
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
    """Verify v23.0.0 Blender 5.1+/5.3+ engine, guardrails B1..B7, 5 Node Blueprints, CLI #80 & Craft MCP #61."""

    def test_version_and_registry_integrity(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "23.0.0")
        self.assertEqual(bl_eng.ENGINE_VERSION, "23.0.0")
        reg = bl_eng.load_blender_studio_registry()
        self.assertEqual(reg["min_blender_version"], "5.1.0")
        self.assertEqual(len(reg["six_pillars"]), 6)
        self.assertEqual(len(reg["turnaround_sheet_spec"]["angles"]), 3)
        self.assertEqual(len(reg["turnaround_sheet_spec"]["expressions"]), 6)
        self.assertEqual(len(reg["node_tree_blueprints"]), 6)
        self.assertGreaterEqual(len(reg["verified_audio_lipsync_extensions"]), 7)
        ext_slugs = {e["slug"] for e in reg["verified_audio_lipsync_extensions"]}
        self.assertIn("Premik/blender_rhubarb_lipsync_ng", ext_slugs)
        rules = reg.get("studio_modeling_physics_and_caustics_rules") or {}
        self.assertIn("version_strategy_52lts_vs_53", rules)
        self.assertIn("hard_surface_modifier_order", rules)
        self.assertIn("cycles_mnee_caustics_4switches", rules)
        self.assertIn("physics_anti_explosion_trio", rules)
        self.assertIn("vfx_double_agx_guard", rules)
        self.assertIn("social_seamless_loop_9x16", rules)

    def test_guardrails_b1_b7_safety_auditor(self) -> None:
        # 1. Catch live MCP read_factory_settings hazard (B4)
        bad_reset = bl_eng.audit_blender_bpy_script_safety("import bpy\nbpy.ops.wm.read_factory_settings()")
        self.assertFalse(bad_reset["passed"])
        self.assertIn("B4_MCP_UNLOAD_HAZARD", {v["code"] for v in bad_reset["violations"]})

        # 2. Catch primitive 3D humanoid / commercial monkey hero substitute (B1 / RULE #3)
        bad_human = bl_eng.audit_blender_bpy_script_safety(
            "import bpy\n# anime character head\nbpy.ops.mesh.primitive_uv_sphere_add()"
        )
        self.assertFalse(bad_human["passed"])
        self.assertIn("B1_PRIMITIVE_HUMANOID_BAN", {v["code"] for v in bad_human["violations"]})

        bad_monkey = bl_eng.audit_blender_bpy_script_safety(
            "import bpy\nHERO_OBJECT_NAME = 'Hero_Product'\nbpy.ops.mesh.primitive_monkey_add()",
            mode="lit_3d",
        )
        self.assertFalse(bad_monkey["passed"])
        self.assertIn("B1_PRIMITIVE_HUMANOID_BAN", {v["code"] for v in bad_monkey["violations"]})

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

        # 5. Catch all 4 Blender 5.0+ removed 4.x APIs (B4_BLENDER5_REMOVED_*)
        bad_comp = bl_eng.audit_blender_bpy_script_safety(
            "tree = scene.node_tree\ntree.nodes.new('CompositorNodeComposite')",
            mode="lit_3d",
        )
        self.assertFalse(bad_comp["passed"])
        self.assertIn("B4_BLENDER5_REMOVED_SCENE_NODETREE", {v["code"] for v in bad_comp["violations"]})

        bad_fileout = bl_eng.audit_blender_bpy_script_safety(
            "file_out.base_path = '/tmp'\nfile_out.file_slots.new('Image')",
            mode="lit_3d",
        )
        self.assertFalse(bad_fileout["passed"])
        self.assertIn("B4_BLENDER5_REMOVED_FILEOUT_SLOTS", {v["code"] for v in bad_fileout["violations"]})

        bad_vse = bl_eng.audit_blender_bpy_script_safety(
            "scene.sequence_editor.sequences.new_sound('S', 'a.wav', 1, 1)",
            mode="lit_3d",
        )
        self.assertFalse(bad_vse["passed"])
        self.assertIn("B4_BLENDER5_REMOVED_VSE_SEQUENCES", {v["code"] for v in bad_vse["violations"]})

        bad_fcurves = bl_eng.audit_blender_bpy_script_safety(
            "for fc in obj.animation_data.action.fcurves:\n    pass",
            mode="lit_3d",
        )
        self.assertFalse(bad_fcurves["passed"])
        self.assertIn("B4_BLENDER5_REMOVED_ACTION_FCURVES", {v["code"] for v in bad_fcurves["violations"]})

        # 6. Catch VFX Camera Solve Error >= 0.50px (B7)
        bad_solve = bl_eng.audit_blender_bpy_script_safety("import bpy", mode="lit_3d", solve_error_px=0.62)
        self.assertFalse(bad_solve["passed"])
        self.assertIn("B7_VFX_SOLVE_ERROR_EXCEEDED", {v["code"] for v in bad_solve["violations"]})

        good_solve = bl_eng.audit_blender_bpy_script_safety("import bpy", mode="lit_3d", solve_error_px=0.28)
        self.assertTrue(good_solve["passed"])

        # 7. Six Empirical Blender 5.2 LTS / 5.3 Studio Trap Detectors (v23.0.0)
        bad_s2rgb = bl_eng.audit_blender_bpy_script_safety(
            "scene.render.engine = 'CYCLES'\nnt.nodes.new('ShaderNodeShaderToRGB')",
            mode="lit_3d",
        )
        self.assertFalse(bad_s2rgb["passed"])
        self.assertIn("B2_SHADERTORGB_IN_CYCLES", {v["code"] for v in bad_s2rgb["violations"]})

        bad_zcomb = bl_eng.audit_blender_bpy_script_safety(
            "tree.nodes.new('CompositorNodeZcombine')",
            mode="lit_3d",
        )
        self.assertFalse(bad_zcomb["passed"])
        self.assertIn("B4_BLENDER5_REMOVED_ZCOMBINE", {v["code"] for v in bad_zcomb["violations"]})

        warn_shutter_dec = bl_eng.audit_blender_bpy_script_safety(
            "scene.render.motion_blur_shutter = 0.0208",
            mode="lit_3d",
        )
        self.assertTrue(warn_shutter_dec["passed"])
        self.assertTrue(any("B4_MOTION_BLUR_SHUTTER_SECONDS_BUG" in w for w in warn_shutter_dec["warnings"]))

        warn_shutter_frac = bl_eng.audit_blender_bpy_script_safety(
            "scene.render.motion_blur_shutter = 1/48",
            mode="lit_3d",
        )
        self.assertTrue(any("B4_MOTION_BLUR_SHUTTER_SECONDS_BUG" in w for w in warn_shutter_frac["warnings"]))

        ok_shutter = bl_eng.audit_blender_bpy_script_safety(
            "scene.render.motion_blur_shutter = 0.5",
            mode="lit_3d",
        )
        self.assertFalse(any("B4_MOTION_BLUR_SHUTTER_SECONDS_BUG" in w for w in ok_shutter["warnings"]))

        warn_glare = bl_eng.audit_blender_bpy_script_safety(
            "g = tree.nodes.new('CompositorNodeGlare')\ng.threshold = 0.0",
            mode="lit_3d",
        )
        self.assertTrue(any("B4_GLARE_ZERO_THRESHOLD_HAZARD" in w for w in warn_glare["warnings"]))

        warn_lineart = bl_eng.audit_blender_bpy_script_safety(
            "# GPv3 LineArt outline\nmod.thickness = 25",
            mode="npr_25d",
        )
        self.assertTrue(any("B4_LINEART_LEGACY_THICKNESS_SCALE" in w for w in warn_lineart["warnings"]))

        warn_guiding = bl_eng.audit_blender_bpy_script_safety(
            "scene.cycles.device = 'GPU'\nscene.cycles.use_guiding = True",
            mode="lit_3d",
        )
        self.assertTrue(any("B7_PATH_GUIDING_ON_GPU_NOOP" in w for w in warn_guiding["warnings"]))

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

    def test_v20_2_six_executable_bpy_compilers_and_five_node_blueprints(self) -> None:
        # 1. Batch Commercial Product Renderer
        batch = bl_eng.compile_batch_commercial_product_renderer_py(aspect_ratios=["9:16", "16:9", "1:1"])
        self.assertTrue(batch["valid"])
        self.assertTrue(batch["safety_audit"]["passed"])
        ast.parse(batch["bpy_script"])
        self.assertIn("srgb_rec709_display", batch["bpy_script"])
        self.assertIn("AgX - Medium High Contrast", batch["bpy_script"])

        # 2. VFX Shadow Catcher + 16-bit Multi-Layer EXR + Blender 5.0+ CompositorNodeTree
        vfx = bl_eng.compile_vfx_shadow_catcher_multilayer_exr_py(solve_error_px=0.25)
        self.assertTrue(vfx["valid"])
        self.assertTrue(vfx["safety_audit"]["passed"])
        ast.parse(vfx["bpy_script"])
        self.assertIn("scene.compositing_node_group", vfx["bpy_script"])
        self.assertIn("NodeGroupOutput", vfx["bpy_script"])
        self.assertIn("file_output_items", vfx["bpy_script"])
        self.assertIn("is_shadow_catcher", vfx["bpy_script"])
        self.assertNotIn("CompositorNodeComposite", vfx["bpy_script"])

        # 3. 48kHz WAV VSE Strips + Slotted Action Audio-Reactive Baker
        aud = bl_eng.compile_audio_sync_48khz_and_reactive_fcurve_py(fps=30)
        self.assertTrue(aud["valid"])
        self.assertTrue(aud["safety_audit"]["passed"])
        ast.parse(aud["bpy_script"])
        self.assertIn("sequence_editor.strips.new_sound", aud["bpy_script"])
        self.assertIn("action_get_channelbag_for_slot", aud["bpy_script"])
        self.assertEqual(aud["lipsync_rules"]["mbp_closure_min_frames"], 2)

        # 4. 85mm 3-Point Commercial Turntable Studio (zero primitive monkey)
        turn = bl_eng.compile_commercial_85mm_turntable_studio_py(focal_mm=85.0, aspect_ratio="9:16")
        self.assertTrue(turn["valid"])
        self.assertTrue(turn["safety_audit"]["passed"])
        ast.parse(turn["bpy_script"])
        self.assertEqual(turn["lens_psychology"], "85-135mm_luxury_telephoto_isolation")
        self.assertIn("action_get_channelbag_for_slot", turn["bpy_script"])
        self.assertNotIn("primitive_monkey_add", turn["bpy_script"])

        # 5. Studio Hygiene, VRAM & 5.3 Gaussian Splat Immunity
        hyg = bl_eng.compile_studio_hygiene_vram_and_headless_cli_py()
        self.assertTrue(hyg["valid"])
        self.assertTrue(hyg["safety_audit"]["passed"])
        ast.parse(hyg["bpy_script"])
        self.assertIn("orphans_purge", hyg["bpy_script"])
        self.assertIn("POINTCLOUD", hyg["bpy_script"])
        self.assertIn("atempo=", hyg["emergency_external_drift_ffmpeg_cmd"])

        # 6. Declarative MCP JSON Scene Spec Compiler
        mcp_scene = bl_eng.compile_mcp_json_scene_spec_to_bpy()
        self.assertTrue(mcp_scene["valid"])
        self.assertTrue(mcp_scene["safety_audit"]["passed"])
        ast.parse(mcp_scene["bpy_script"])
        self.assertIn("scene.compositing_node_group", mcp_scene["bpy_script"])
        self.assertIn("file_output_items", mcp_scene["bpy_script"])
        self.assertTrue(mcp_scene["export_timeline_otio"])

        # 7. Six Wire-by-Wire Node-Tree Blueprints (including Anime NPR 5.3 Blueprint #6)
        all_bps = bl_eng.get_blender_node_tree_blueprint("all")
        self.assertTrue(all_bps["valid"])
        self.assertEqual(all_bps["blueprint_count"], 6)
        comp_bp = bl_eng.get_blender_node_tree_blueprint("comp_01_vfx_cgi_live_action_integration")
        self.assertTrue(comp_bp["valid"])
        self.assertIn("NodeGroupOutput", " ".join(comp_bp["blueprint"]["node_flow"]))
        anime_bp = bl_eng.get_blender_node_tree_blueprint("shader_02_anime_npr_53_and_face_normals")
        self.assertTrue(anime_bp["valid"])
        self.assertIn("ShaderNodeShaderToRGB", " ".join(anime_bp["blueprint"]["node_flow"]))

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

    def test_cli_80_and_craft_mcp_61_frozen_zero_bloat(self) -> None:
        # Tool count stays frozen at 61 (zero MCP token bloat) across all 12 Blender modes
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_blender_25d_and_3d_studio", names)

        for mode_name in (
            "exploded_stack",
            "batch_product",
            "vfx_exr_compositor",
            "audio_reactive_sync",
            "turntable_85mm_studio",
            "studio_hygiene",
            "mcp_scene_spec",
            "node_blueprint",
        ):
            mcp_res = craft_stdio_server.dispatch_tool_call(
                "cineflow_blender_25d_and_3d_studio",
                {"mode": mode_name, "aspect_ratio": "9:16", "duration_s": 4.0},
            )
            self.assertTrue(mcp_res["valid"], f"MCP mode failed: {mode_name}")

        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "lint_package.py"),
                "blender-25d-studio",
                "--mode",
                "vfx_exr_compositor",
                "--solve-error-px",
                "0.25",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        cli_out = json.loads(proc.stdout)
        self.assertTrue(cli_out["valid"])
        self.assertIn("scene.compositing_node_group", cli_out["bpy_script"])


if __name__ == "__main__":
    unittest.main()
