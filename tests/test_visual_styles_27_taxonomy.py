#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for CineFlow AI Studio v19.2.0 — 27-Style 5-Category 4D Visual & Editing Taxonomy,
Anti-Monotony Stage-3 Design Sheet Composer, Formal Zero-Conflict Firewall, CLI & 52-Tool MCP."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
MCP_DIR = ROOT / "mcp"
for _p in (str(SCRIPTS), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import craft_stdio_server  # noqa: E402
import studio_config  # noqa: E402
import typography_engine as te  # noqa: E402
import video_design_sheet_engine as vds  # noqa: E402
import visual_styles_27_director as vs27  # noqa: E402


class TestVisualStyles27TaxonomyV1860(unittest.TestCase):
    """Verify all 27 styles, 5 categories, WCAG AAA >=7:1, Vault fonts, firewall, CLI & MCP #52."""

    def test_version_reference_37_and_52_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "21.0.1")
        self.assertEqual(vs27.ENGINE_VERSION, "21.0.1")
        self.assertEqual(vds.ENGINE_VERSION, "21.0.1")
        self.assertTrue((ROOT / "references" / "37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md").is_file())
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_route_27_visual_editing_styles", names)

    def test_registry_completeness_wcag_vault_fonts_and_foley(self) -> None:
        reg = vs27.load_visual_and_editing_styles_27_registry()
        self.assertEqual(reg["total_categories"], 5)
        self.assertEqual(reg["total_styles"], 27)
        all_styles = vs27.list_all_27_styles()
        self.assertEqual(len(all_styles), 27)
        ids = {s["id"] for s in all_styles}
        self.assertEqual(len(ids), 27)

        foley_reg = json.loads((ROOT / "resources" / "tactile_foley_42_catalog.json").read_text(encoding="utf-8"))
        valid_foley_ids = {e["event_id"] for e in foley_reg["events"]}
        allowlist = {f.strip().lower() for f in te.ARABIC_CAPABLE_FONTS_ALLOWLIST}
        latin_allow = set(te.LATIN_HYBRID_OFL_FONTS)

        for entry in all_styles:
            lock = entry["4d_lock"]
            pal = lock["graphic_materiality"]["palette_60_30_10"]
            c1 = vs27.contrast_ratio_hex(pal["primary_text"], pal["primary_60"])
            c2 = vs27.contrast_ratio_hex(pal["primary_text"], pal["secondary_30"])
            self.assertGreaterEqual(c1, 7.0, f"{entry['id']} primary contrast {c1} < 7.0")
            self.assertGreaterEqual(c2, 7.0, f"{entry['id']} secondary contrast {c2} < 7.0")

            typo = lock["typography_vault"]
            hl = typo["arabic_headline"].strip().lower()
            bd = typo["arabic_body"].strip().lower()
            self.assertIn(hl, allowlist, f"{entry['id']} headline font '{hl}' not in Vault allowlist")
            self.assertIn(bd, allowlist, f"{entry['id']} body font '{bd}' not in Vault allowlist")
            self.assertNotEqual(hl, "rubik")
            self.assertNotEqual(bd, "rubik")
            self.assertIn(typo["latin_bdi"], latin_allow, f"{entry['id']} latin_bdi not in LATIN_HYBRID_OFL_FONTS")

            for fid in lock["audio_and_sfx_lock"]["foley_event_ids"]:
                self.assertIn(fid, valid_foley_ids, f"{entry['id']} unknown foley event '{fid}'")

        # Rule #3: 3D/Surrealism/Cyberpunk/Isometric/Psychedelic require Cloud Creative Trinity
        for cloud_sid in ("3d_and_claymorphism", "surrealism", "cyberpunk", "isometric", "psychedelic"):
            self.assertTrue(vs27.get_style_entry(cloud_sid)["4d_lock"]["execution_routing"]["cloud_trinity_required"])

    def test_zero_conflict_firewall_invariants(self) -> None:
        # 1. Super 8 vintage != VHS retro
        c_retro_vintage = vs27.validate_style_hybrid_compatibility("retro", secondary_style_id="vintage")
        self.assertFalse(c_retro_vintage["valid"])
        codes = {c["code"] for c in c_retro_vintage["conflicts"]}
        self.assertIn("RETRO_VHS_VS_SUPER8_VINTAGE_BAN", codes)

        # 2. Minimalism != Brutalism
        c_min_brut = vs27.validate_style_hybrid_compatibility("minimalism", secondary_style_id="brutalism")
        self.assertFalse(c_min_brut["valid"])

        # 3. I5 genre ban: pop_art / brutalism / glitch_art banned in sacred & academic
        for bad_s in ("pop_art", "brutalism", "glitch_art", "street_art_graffiti"):
            for sacred_g in ("sacred_elegy_or_khutbah", "academic_stem_capstone"):
                chk = vs27.validate_style_hybrid_compatibility(bad_s, genre=sacred_g)
                self.assertFalse(chk["valid"], f"{bad_s} should be blocked in {sacred_g}")

        # 4. Case A Client Sheet Supremacy disables auto style override
        c_case_a = vs27.route_visual_and_editing_style(
            "festival",
            style_id="collage_mixed_media",
            sheet_mode="attached_client_sheet_case_a",
        )
        self.assertTrue(c_case_a["valid"])
        self.assertEqual(c_case_a["status"], "CASE_A_CLIENT_SHEET_SUPREMACY")
        self.assertIsNone(c_case_a["resolved_4d_blueprint"])

        # 5. Valid hybrid: collage_mixed_media + street_art_graffiti + speed_ramping
        c_good = vs27.route_visual_and_editing_style(
            "Outdoor youth craft festival coverage",
            style_id="collage_mixed_media",
            secondary_style_id="street_art_graffiti",
            editing_style_id="speed_ramping",
            genre="cultural_event_coverage",
        )
        self.assertTrue(c_good["valid"])
        self.assertEqual(c_good["status"], "4D_STYLE_LOCKED")
        bp = c_good["resolved_4d_blueprint"]
        self.assertEqual(bp["dimension_3_typography_vault"]["arabic_headline"], "Rakkas")
        self.assertEqual(bp["video_editing_engine"]["id"], "speed_ramping")

    def test_top3_contrasting_styles_cover_three_distinct_categories(self) -> None:
        top3 = vs27.recommend_top3_contrasting_styles(
            "Outdoor youth craft festival coverage",
            genre="cultural_event_coverage",
        )
        self.assertEqual(len(top3["recommendations"]), 3)
        self.assertEqual(top3["distinct_categories_count"], 3)

    def test_design_sheet_integration_cli_and_mcp_52(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cf_v186_ds_") as td:
            res = vds.compile_living_video_design_sheet(
                project_name="Test_4D_Collage_Sheet",
                brief="Outdoor craft market highlight",
                target_format="9:16",
                style_id="collage_mixed_media",
                secondary_style_id="street_art_graffiti",
                editing_style_id="speed_ramping",
                genre="cultural_event_coverage",
                require_user_approval=True,
                out_dir=td,
                render_style_frames=True,
            )
            self.assertEqual(res["status"], "AWAITING_USER_APPROVAL")
            self.assertTrue(res["qc_10_point_gate"]["passed"])
            ds = res["design_sheet"]
            self.assertEqual(ds["arabic_typography"]["headline_font"], "Rakkas")
            self.assertEqual(ds["arabic_typography"]["body_caption_font"], "Cairo")
            self.assertTrue(ds["visual_and_editing_4d_style_lock"]["explicit_style_applied"])

        # CLI style-taxonomy-route
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "lint_package.py"),
                "style-taxonomy-route",
                "--brief",
                "Outdoor craft market showcase",
                "--style-id",
                "bauhaus",
                "--editing-style",
                "match_cut",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        cli_out = json.loads(proc.stdout)
        self.assertTrue(cli_out["valid"])
        self.assertEqual(cli_out["resolved_4d_blueprint"]["visual_style"]["id"], "bauhaus")

        # MCP Tool #52 dispatch
        mcp_out = craft_stdio_server.dispatch_tool_call(
            "cineflow_route_27_visual_editing_styles",
            {"brief": "Youth craft festival", "recommend_top_3": True, "genre": "cultural_event_coverage"},
        )
        self.assertEqual(len(mcp_out["recommendations"]), 3)
        self.assertEqual(mcp_out["distinct_categories_count"], 3)


if __name__ == "__main__":
    unittest.main()
