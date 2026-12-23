#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive verification suite for CineFlow AI Studio v14.0.0:
400-Tool Programmatic Encyclopedia (100 Text Boxes, 100 VFX, 100 Beat-Sync FX, 100 Transitions),
300-Template Studio OS, 4-Pillar Workspace Scaffolder, 15s Beat Blueprint, CLI & 30-Tool MCP.
"""

from __future__ import annotations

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

import arsenal_400_catalog as arsenal  # noqa: E402
import craft_stdio_server  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import studio_config  # noqa: E402


class TestV14Arsenal400AndTemplates300(unittest.TestCase):
    """Verify exact 400 tools + 300 templates JSON standard, Reference 25, engine, CLI & 30 MCP tools."""

    def test_registry_400_tools_300_templates_and_reference_25_completeness(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        self.assertTrue(arsenal.REGISTRY_PATH.is_file())
        self.assertTrue(arsenal.DEFAULT_REF25_PATH.is_file())

        report = arsenal.validate_arsenal_registry()
        self.assertTrue(report["valid"], msg=f"Registry validation errors: {report['errors']}")
        self.assertEqual(report["total_tools"], 400)
        self.assertEqual(report["unique_ids"], 400)
        self.assertEqual(report["domain_counts"], {
            "text_boxes": 100,
            "vfx_filters": 100,
            "beat_sync_fx": 100,
            "transitions": 100,
        })
        self.assertEqual(report["external_platforms_count"], 6)
        self.assertEqual(report["daily_templates_sum"], 300)
        self.assertEqual(report["top_15_count"], 15)

        # Verify every single one of the 400 unique IDs is documented inside Reference 25 Markdown
        reg = arsenal.load_arsenal_registry()
        ref_md = arsenal.DEFAULT_REF25_PATH.read_text(encoding="utf-8")
        missing_in_md = []
        for _, key in arsenal.DOMAIN_KEYS:
            for item in reg[key]:
                if item["id"] not in ref_md:
                    missing_in_md.append(item["id"])
        self.assertEqual(missing_in_md, [], msg=f"IDs missing in Reference 25: {missing_in_md[:10]}")

    def test_query_400_arsenal_and_3_layer_bundle(self) -> None:
        res_tr = arsenal.query_400_arsenal(domain="transitions", stage="beat_climax", limit=15)
        self.assertGreater(res_tr["total_matches"], 5)
        self.assertLessEqual(len(res_tr["results"]), 15)
        bundle = res_tr["recommended_3_layer_bundle"]
        self.assertIsNotNone(bundle["layer_1_base_motion"])
        self.assertIsNotNone(bundle["layer_2_optics_light"])
        self.assertIsNotNone(bundle["layer_3_spectral_detail"])
        self.assertIsNotNone(bundle["recommended_text_box"])
        self.assertIsNotNone(bundle["recommended_transition"])
        self.assertIn("cubic-bezier", bundle["speed_graph_bezier"])

        res_top15 = arsenal.query_400_arsenal(top_15_only=True, limit=15)
        self.assertEqual(len(res_top15["results"]), 15)
        self.assertTrue(res_top15["results"][0]["transition_id"].startswith("tr_100"))

        res_kw = arsenal.query_400_arsenal(domain="text_boxes", keyword="Glassmorphism", limit=5)
        self.assertGreaterEqual(res_kw["total_matches"], 1)

    def test_15s_beat_timeline_blueprint_and_4_pillar_scaffolder(self) -> None:
        bp = arsenal.build_15s_beat_timeline_blueprint(genre="reels_promo", bpm=124, duration_s=15.0, aspect_ratio="9:16")
        self.assertEqual(bp["engine_version"], "18.1.0")
        self.assertEqual(bp["credits_spent"], 0)
        self.assertGreaterEqual(bp["clean_cut_ratio"], 0.75)
        self.assertTrue(bp["clean_cut_law_passed"])
        self.assertLessEqual(bp["max_concurrent_vfx_layers"], 3)
        self.assertGreaterEqual(len(bp["shots"]), 8)
        self.assertTrue(any(s["pre_peak_silence_gap_frames"] >= 4 for s in bp["shots"]))
        for cue in bp["sfx_cues"]:
            self.assertIn(cue["sfx"], ppe.SUPPORTED_PROCEDURAL_SFX)

        with tempfile.TemporaryDirectory(prefix="cineflow_v14_ws_") as tmp:
            ws_dir = Path(tmp) / "new_project"
            sc = arsenal.scaffold_four_pillar_workspace(ws_dir, project_name="demo_reel", genre="commercial_tvc", bpm=120)
            self.assertTrue(sc["created"])
            self.assertTrue(Path(sc["manifest_path"]).is_file())
            for req in ("01_Audio", "02_Typography", "03_Visuals", "04_Color_and_Brand", "05_Exports"):
                self.assertTrue((ws_dir / req).is_dir())
            manifest = json.loads(Path(sc["manifest_path"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["project_name"], "demo_reel")
            self.assertGreaterEqual(len(manifest["starter_15s_blueprint"]["shots"]), 8)

    def test_cli_subcommands_and_30_mcp_tools(self) -> None:
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_query_400_arsenal", names)
        self.assertIn("cineflow_build_15s_beat_blueprint_and_folders", names)

        # MCP JSON-RPC dispatch
        q_mcp = craft_stdio_server.dispatch_tool_call(
            "cineflow_query_400_arsenal", {"domain": "vfx_filters", "stack_slot": "layer_2_optics_light", "limit": 5},
        )
        self.assertEqual(len(q_mcp["results"]), 5)

        with tempfile.TemporaryDirectory(prefix="cineflow_v14_cli_") as tmp:
            ws_mcp = Path(tmp) / "mcp_ws"
            bp_mcp = craft_stdio_server.dispatch_tool_call(
                "cineflow_build_15s_beat_blueprint_and_folders",
                {"genre": "explainer_vox", "bpm": 100, "duration_s": 15.0, "scaffold_out_dir": str(ws_mcp)},
            )
            self.assertTrue(bp_mcp["clean_cut_law_passed"])
            self.assertTrue((ws_mcp / "workspace_manifest.json").is_file())

            # CLI smoke tests via lint_package.py
            for cli_args in (
                ["arsenal-query", "--domain", "transitions", "--top-15"],
                ["arsenal-15s-blueprint", "--genre", "reels_promo", "--bpm", "120"],
                ["scaffold-workspace", "--out-dir", str(Path(tmp) / "cli_ws"), "--genre", "vlog_travel"],
            ):
                proc = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "lint_package.py"), *cli_args],
                    capture_output=True, text=True, encoding="utf-8", timeout=30, check=True,
                )
                parsed = json.loads(proc.stdout)
                self.assertIsInstance(parsed, dict)


if __name__ == "__main__":
    unittest.main()
