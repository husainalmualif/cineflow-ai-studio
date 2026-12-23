#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive test suite for CineFlow AI Studio v12.0.0 Universal Art Direction Engine."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
MCP_DIR = ROOT_DIR / "mcp"
for _d in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _d not in sys.path:
        sys.path.insert(0, _d)

import art_direction_compositor as adc  # noqa: E402
import craft_stdio_server  # noqa: E402
import nle_project_exporters as nle_exp  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import story_lighting_sound_director as sls  # noqa: E402
import studio_config  # noqa: E402
import sync_ecosystem_skills  # noqa: E402


class TestCineFlowV12ArtDirection(unittest.TestCase):
    def test_version_and_24_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        self.assertIn("cineflow_story_lighting_arc", names)
        self.assertIn("cineflow_theme_vfx_transition_plan", names)
        self.assertIn("cineflow_spatial_sound_design", names)

        arc = craft_stdio_server.dispatch_tool_call(
            "cineflow_story_lighting_arc",
            {"archetype": "commercial_tvc", "duration_s": 24.0, "mode": "dual_pre_and_post"},
        )
        self.assertEqual(arc["engine_version"], "18.1.0")
        self.assertEqual(arc["archetype"], "commercial_tvc")
        self.assertGreaterEqual(arc["shot_count"], 4)

        tv = craft_stdio_server.dispatch_tool_call(
            "cineflow_theme_vfx_transition_plan",
            {"theme_id": "crimson_storm_anamorphic", "cut_count": 8, "transition_tier": "auto"},
        )
        self.assertEqual(tv["theme_pack"]["theme_id"], "crimson_storm_anamorphic")
        self.assertEqual(len(tv["transitions"]), 7)

        sd = craft_stdio_server.dispatch_tool_call(
            "cineflow_spatial_sound_design",
            {"genre": "poetic_elegy_nasheed", "duration_s": 30.0, "seam_times_s": [6.0, 12.0, 18.0]},
        )
        self.assertTrue(sd["sacred_non_musical_lock"])
        self.assertTrue(sd["immutable_primary_spine"])
        self.assertIn("equalizer=f=2150", sd["vocal_pocket_eq_bus"])

    def test_all_8_archetypes_and_4_modes(self) -> None:
        self.assertEqual(len(sls.VIDEO_ARCHETYPES), 8)
        for arch in sls.VIDEO_ARCHETYPES:
            r_dual = sls.compile_story_camera_lighting_arc(archetype=arch, duration_s=32.0, mode="dual_pre_and_post")
            self.assertIn("ai_lighting_prompt_tokens", r_dual["shots"][0])
            self.assertIn("post_grade_recipe", r_dual["shots"][0])
            # Ensure Cause #8 positive-token guard (no negative "no flame / zero fire" tokens)
            for s in r_dual["shots"]:
                tok = s["ai_lighting_prompt_tokens"].lower()
                self.assertNotIn("no flame", tok)
                self.assertNotIn("zero fire", tok)

        r_pre = sls.compile_story_camera_lighting_arc(archetype="short_film_narrative", mode="pre_production_prompts_only")
        self.assertIn("ai_lighting_prompt_tokens", r_pre["shots"][0])
        self.assertNotIn("post_grade_recipe", r_pre["shots"][0])

        r_post = sls.compile_story_camera_lighting_arc(archetype="documentary_essay", mode="post_production_grading_only")
        self.assertNotIn("ai_lighting_prompt_tokens", r_post["shots"][0])
        self.assertIn("post_grade_recipe", r_post["shots"][0])

        r_man = sls.compile_story_camera_lighting_arc(archetype="tech_product_launch", mode="manual_shot_override")
        self.assertTrue(r_man["shots"][0]["override_required"])

    def test_all_8_themes_and_3d_cube_lut_generation(self) -> None:
        self.assertEqual(len(sls.DIRECTOR_THEME_PACKS), 8)
        with tempfile.TemporaryDirectory() as tmpdir:
            cube = Path(tmpdir) / "obsidian.cube"
            meta = sls.generate_theme_3d_cube_lut("obsidian_amber_sanctuary", cube, size=17, intensity=0.95)
            self.assertEqual(meta["entry_count"], 17 ** 3)
            txt = cube.read_text(encoding="utf-8").splitlines()
            self.assertTrue(any(line.startswith("LUT_3D_SIZE 17") for line in txt))
            data_lines = [l for l in txt if l and l[0].isdigit()]
            self.assertEqual(len(data_lines), 17 ** 3)
            if shutil.which("ffmpeg"):
                out_png = Path(tmpdir) / "lut_test.png"
                res = subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=#334455:s=64x64:d=0.1",
                        "-vf", f"lut3d=file='{str(cube).replace(chr(92), '/').replace(':', chr(92) + ':')}':interp=tetrahedral",
                        "-frames:v", "1", str(out_png),
                    ],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertTrue(out_png.is_file())

    def test_3tier_transitions_anti_repeat_and_no_slideshow_wipes(self) -> None:
        forbidden = {"hlslice", "hrslice", "vuslice", "vdslice", "rectcrop", "squeezeh", "squeezev", "wipeleft", "wiperight"}
        trs = sls.plan_3tier_cinematic_transitions(8, theme_id="crimson_storm_anamorphic", energies=[6, 7, 9, 6, 8, 7, 5, 4])
        self.assertEqual(len(trs), 7)
        for i, tr in enumerate(trs):
            self.assertNotIn(tr["ff_base"], forbidden)
            if i > 0:
                self.assertNotEqual(tr["transition"], trs[i - 1]["transition"])

    def test_spatial_sound_sacred_lock_and_wav_synthesis(self) -> None:
        plan = sls.plan_spatial_sound_design(
            genre="latmiya_hussainiya", duration_s=4.0, seam_times_s=[1.5, 2.8], dramatic_peaks_s=[2.2],
        )
        self.assertTrue(plan["sacred_non_musical_lock"])
        self.assertTrue(plan["zero_pitched_oscillators"])
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_p = Path(tmpdir) / "sfx_48k.wav"
            info = sls.synthesize_choreographed_sfx_track_wav(wav_p, duration_s=4.0, sound_plan=plan, sample_rate=48000)
            self.assertEqual(info["sample_rate_hz"], 48000)
            self.assertTrue(info["sacred_non_musical_lock"])
            with wave.open(str(wav_p), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getframerate(), 48000)
                self.assertEqual(wf.getnframes(), 48000 * 4)

    def test_arabic_sanitizer_hero_word_and_whole_word_states(self) -> None:
        cleaned = adc.sanitize_display_text("كلمة أولى · كلمة ثانية • كلمة ثالثة | نهاية")
        self.assertNotIn("·", cleaned)
        self.assertNotIn("•", cleaned)
        self.assertNotIn("|", cleaned)
        states = adc._build_whole_word_reveal_states("ليل طويل يضيء القلب بالأمل", 0.5, 4.5, is_climax=True)
        self.assertGreaterEqual(len(states), 3)
        self.assertEqual(states[0]["visible_word_count"], 1)
        self.assertTrue(states[-1]["is_final_state"])
        self.assertGreaterEqual(states[0]["hero_flat_idx"], 0)
        for i in range(1, len(states)):
            self.assertGreaterEqual(states[i]["start_s"], states[i - 1]["start_s"])

    def test_sync_preserves_local_extra_font_registry_entries(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = Path(tmpdir)
            fdir = cfg / "fonts" / "arabic-studio"
            fdir.mkdir(parents=True, exist_ok=True)
            # Simulate a locally licensed extra font binary + registry entry
            (fdir / "CustomLocalFont.ttf").write_bytes(b"FAKEFONT")
            src_reg_path = ROOT_DIR / "resources" / "arabic-studio" / "font_registry.json"
            src_reg = json.loads(src_reg_path.read_text(encoding="utf-8"))
            src_list = src_reg.get("fonts", src_reg) if isinstance(src_reg, dict) else src_reg
            base_count = len(src_list)
            local_reg = dict(src_reg) if isinstance(src_reg, dict) else list(src_reg)
            extra = {"slug": "custom-local-test", "family": "Custom Local Test", "file": "CustomLocalFont.ttf"}
            if isinstance(local_reg, dict) and "fonts" in local_reg:
                local_reg["fonts"] = list(src_list) + [extra]
            else:
                local_reg = list(src_list) + [extra]
            (fdir / "font_registry.json").write_text(json.dumps(local_reg, ensure_ascii=False, indent=2), encoding="utf-8")

            rep = sync_ecosystem_skills.sync_ecosystem(target_config=cfg, dry_run=False)
            self.assertTrue(rep["valid"])
            merged = json.loads((fdir / "font_registry.json").read_text(encoding="utf-8"))
            merged_list = merged.get("fonts", merged) if isinstance(merged, dict) else merged
            self.assertEqual(len(merged_list), base_count + 1)
            self.assertIn("CustomLocalFont.ttf", rep["preserved_local_commercial_fonts"])

    def test_headless_chromium_rgba_png_and_vfx_loop(self) -> None:
        if not adc.find_headless_browser():
            self.skipTest("No headless Chromium/Edge binary available in this environment.")
        theme = sls.resolve_theme_pack("obsidian_amber_sanctuary")
        with tempfile.TemporaryDirectory() as tmpdir:
            pack = adc.render_rgba_overlay_pack(
                width=640, height=360, out_dir=Path(tmpdir) / "rgba",
                cues=[{"text": "نور السماء يضيء المكان", "start_s": 0.4, "end_s": 3.0, "is_climax": True}],
                theme=theme, caption_font_family="Cairo", hook_font_family="Cairo",
                fonts_dir=ROOT_DIR / "resources" / "arabic-studio",
                lower_third_title="عنوان تجريبي", lower_third_subtitle="وصف موجز",
                progressive_word_reveal=True,
            )
            self.assertTrue(pack["available"])
            self.assertEqual(pack["box_polygon_count"], 0)
            self.assertEqual(pack["mid_glyph_clip_count"], 0)
            self.assertGreaterEqual(pack["overlay_count"], 2)
            self.assertIsNotNone(pack["lower_third"])
            chk = adc.verify_png_is_rgba(pack["overlays"][0]["png_path"])
            self.assertTrue(chk["is_rgba"])
            chk_lt = adc.verify_png_is_rgba(pack["lower_third"]["png_path"])
            self.assertTrue(chk_lt["is_rgba"])

            if shutil.which("ffmpeg"):
                vfx = adc.generate_vfx_overlay_loop_mp4(
                    Path(tmpdir) / "vfx.mp4", vfx_layer="floating_embers_and_dust",
                    width=320, height=180, fps=12, duration_s=2.0,
                )
                self.assertTrue(Path(vfx["vfx_mp4_path"]).is_file())
                self.assertGreater(Path(vfx["vfx_mp4_path"]).stat().st_size, 1024)

    def test_all_8_archetypes_x_4_modes_matrix_and_8_theme_packs(self) -> None:
        self.assertEqual(len(sls.VIDEO_ARCHETYPES), 8)
        self.assertEqual(len(sls.ARC_OPERATING_MODES), 4)
        self.assertEqual(len(sls.DIRECTOR_THEME_PACKS), 8)

        for arch in sls.VIDEO_ARCHETYPES:
            for op_mode in sls.ARC_OPERATING_MODES:
                with self.subTest(archetype=arch, mode=op_mode):
                    ov = (
                        [{"shot_scale": "CU", "lighting_setup": "rembrandt_4to1", "post_grade_recipe": {"lut_intensity": 0.92}}]
                        if op_mode == "manual_shot_override"
                        else None
                    )
                    res = sls.compile_story_camera_lighting_arc(
                        archetype=arch,
                        duration_s=24.0,
                        mode=op_mode,
                        shots_override=ov,
                    )
                    self.assertEqual(res["archetype"], arch)
                    self.assertEqual(res["operating_mode"], op_mode)
                    self.assertGreaterEqual(res["shot_count"], 2)
                    s0 = res["shots"][0]
                    if op_mode in ("dual_pre_and_post", "pre_production_prompts_only"):
                        self.assertIn("ai_lighting_prompt_tokens", s0)
                    else:
                        self.assertNotIn("ai_lighting_prompt_tokens", s0)
                    if op_mode in ("dual_pre_and_post", "post_production_grading_only") or op_mode == "manual_shot_override":
                        self.assertIn("post_grade_recipe", s0)
                    if op_mode == "manual_shot_override":
                        self.assertTrue(s0["override_required"])
                        self.assertTrue(s0["override_applied"])

        for mode_alias, expected in (
            ("none_cinematic_scrim", "boxless_feathered_scrim"),
            ("frosted_glass_card", "frosted_glass_pill"),
            ("active_word_kinetic", "active_word_pill"),
            ("swiss_card", "swiss_editorial_card"),
        ):
            self.assertEqual(adc.normalize_backing_mode(mode_alias), expected)
            self.assertEqual(sls.resolve_backing_mode(mode_alias), expected)

    def test_font_binary_slug_src_lookup_bullet_sanitizer_and_transition_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            fdir = Path(tmpdir)
            (fdir / "sub").mkdir()
            (fdir / "sub" / "SampleSlug-Bold.ttf").write_bytes(b"\x00\x01\x00\x00")
            (fdir / "DirectSrc-Regular.ttf").write_bytes(b"\x00\x01\x00\x00")
            reg = {
                "version": "3.0.0",
                "fonts": [
                    {"slug": "sample-slug-font", "family": "Sample Slug", "src": "sub/SampleSlug-Bold.ttf", "weight": 700},
                    {"slug": "DirectSrc-Regular.ttf", "family": "Direct Src", "weight": 400},
                ],
            }
            (fdir / "font_registry.json").write_text(json.dumps(reg), encoding="utf-8")

            p1 = adc._find_font_binary(fdir, "sample-slug-font")
            self.assertIsNotNone(p1)
            self.assertEqual(p1.name, "SampleSlug-Bold.ttf")

            p2 = adc._find_font_binary(fdir, "Direct Src")
            self.assertIsNotNone(p2)
            self.assertEqual(p2.name, "DirectSrc-Regular.ttf")

        self.assertEqual(adc.sanitize_metadata_subtitle("عنوان فرعي • "), "عنوان فرعي")
        self.assertEqual(adc.sanitize_metadata_subtitle("جزء أول · جزء ثاني | جزء ثالث •"), "جزء أول  •  جزء ثاني  •  جزء ثالث")
        self.assertEqual(adc.sanitize_metadata_subtitle("   •  |  "), "")

        guarded = adc.guard_caption_cues_from_transitions(
            [
                {"text": "العبارة الأولى", "start_s": 1.0, "end_s": 3.0},
                {"text": "العبارة الثانية", "start_s": 3.02, "end_s": 5.5},
            ],
            transition_seams=[{"seam_s": 3.0, "duration_s": 0.5, "tier": "tier2_glsl_luma_burn"}],
            min_clearance_s=0.15,
        )
        self.assertGreaterEqual(guarded[1]["start_s"], 3.0 + 0.15)
        self.assertLessEqual(guarded[0]["end_s"], guarded[1]["start_s"] - 0.02)

    def test_true_glassmorphism_regions_and_post_production_lufs_and_motion(self) -> None:
        # 1. Broadcast loudness -20.0 / -14.0 LUFS vs preserve_raw_gain
        for speech_genre in ("poetic_elegy_nasheed", "documentary_essay", "academic_explainer"):
            lp = ppe.compute_genre_broadcast_loudness_plan(speech_genre, measured_i_lufs=-24.0, measured_tp_dbtp=-5.0)
            self.assertEqual(lp["target_lufs"], -20.0)
            self.assertEqual(lp["true_peak_ceiling_dbtp"], -1.5)
            self.assertFalse(lp["dynamic_compressor_on_voice"])
            self.assertAlmostEqual(lp["applied_linear_gain_db"], 3.5, places=2)

        for comm_genre in ("short_form_reel", "tech_product_launch", "commercial_tvc"):
            lp = ppe.compute_genre_broadcast_loudness_plan(comm_genre, measured_i_lufs=-18.0, measured_tp_dbtp=-5.0)
            self.assertEqual(lp["target_lufs"], -14.0)
            self.assertEqual(lp["true_peak_ceiling_dbtp"], -1.0)
            self.assertAlmostEqual(lp["applied_linear_gain_db"], 4.0, places=2)

        raw_lp = ppe.compute_genre_broadcast_loudness_plan("tech_product_launch", measured_i_lufs=-18.0, preserve_raw_gain=True)
        self.assertEqual(raw_lp["applied_linear_gain_db"], 0.0)
        self.assertEqual(raw_lp["ffmpeg_audio_filter"], "anull")

        # 2. Audio-peak micro-shake & zoom bounds
        m_int = ppe.build_audio_reactive_motion_filter([1.5, 4.0], vfx_intensity="intense", width=1080, height=1920, fps=30)
        self.assertTrue(m_int["enabled"])
        self.assertLessEqual(m_int["max_zoom_fraction"], 0.025)
        self.assertLessEqual(m_int["max_shift_px"], 6.0)

        m_rev = ppe.build_audio_reactive_motion_filter([1.5, 4.0], vfx_intensity="intense", respectful_reverence_lock=True, archetype="poetic_elegy_nasheed")
        self.assertEqual(m_rev["max_shift_px"], 0.0)
        self.assertLessEqual(m_rev["max_zoom_fraction"], 0.005)

        # 3. True Glassmorphism glass_regions.json emission
        if not adc.find_headless_browser():
            self.skipTest("No headless Chromium/Edge binary available for Glassmorphism RGBA check.")
        with tempfile.TemporaryDirectory() as tmpdir:
            for bmode in ("frosted_glass_pill", "swiss_editorial_card"):
                theme = sls.resolve_theme_pack("documentary_archival_film", backing_mode=bmode)
                pack = adc.render_rgba_overlay_pack(
                    width=640,
                    height=360,
                    out_dir=Path(tmpdir) / bmode,
                    cues=[{"text": "اختبار الزجاج الضبابي ومعادلة Q = m * c", "start_s": 0.4, "end_s": 2.8}],
                    theme=theme,
                    caption_font_family="Markazi Text",
                    hook_font_family="Playfair Display",
                    fonts_dir=ROOT_DIR / "resources" / "arabic-studio",
                    backing_mode=bmode,
                    lower_third_title="العنوان التجريبي",
                    lower_third_subtitle="وصف فرعي",
                    progressive_word_reveal=False,
                )
                self.assertTrue(pack["available"])
                self.assertEqual(pack["backing_mode"], bmode)
                gr_path = Path(pack["glass_regions_path"])
                self.assertTrue(gr_path.is_file())
                regions = json.loads(gr_path.read_text(encoding="utf-8"))
                self.assertGreaterEqual(len(regions), 2)
                for reg in regions:
                    self.assertEqual(reg["x"] % 2, 0)
                    self.assertEqual(reg["y"] % 2, 0)
                    self.assertEqual(reg["w"] % 2, 0)
                    self.assertEqual(reg["h"] % 2, 0)
                    self.assertGreaterEqual(reg["x"], 0)
                    self.assertGreaterEqual(reg["y"], 0)
                    self.assertLessEqual(reg["x"] + reg["w"], 640)
                    self.assertLessEqual(reg["y"] + reg["h"], 360)

    def test_reverence_lock_non_musical_sfx_vs_full_cinema_sfx(self) -> None:
        sacred_plan = sls.plan_spatial_sound_design(
            genre="poetic_elegy_nasheed",
            duration_s=5.0,
            seam_times_s=[1.5, 3.5],
            dramatic_peaks_s=[2.5],
            respectful_reverence_lock=True,
        )
        self.assertTrue(sacred_plan["sacred_non_musical_lock"])
        self.assertTrue(sacred_plan["zero_pitched_oscillators"])
        self.assertEqual(sacred_plan["target_lufs"], -20.0)
        for c in sacred_plan["cues"]:
            self.assertIn("organic_", c["cue_type"])

        tech_plan = sls.plan_spatial_sound_design(
            genre="tech_product_launch",
            archetype="tech_product_launch",
            duration_s=5.0,
            seam_times_s=[1.5, 3.5],
            dramatic_peaks_s=[2.5],
            respectful_reverence_lock=False,
        )
        self.assertFalse(tech_plan["sacred_non_musical_lock"])
        self.assertFalse(tech_plan["zero_pitched_oscillators"])
        self.assertEqual(tech_plan["target_lufs"], -14.0)
        self.assertTrue(any("riser" in c["cue_type"] or "sub_drop" in c["cue_type"] for c in tech_plan["cues"]))

        with tempfile.TemporaryDirectory() as tmpdir:
            for label, sp in (("sacred", sacred_plan), ("tech", tech_plan)):
                wp = Path(tmpdir) / f"{label}.wav"
                info = sls.synthesize_choreographed_sfx_track_wav(wp, duration_s=5.0, sound_plan=sp, sample_rate=48000)
                self.assertTrue(wp.is_file())
                self.assertEqual(info["sample_rate_hz"], 48000)
                with wave.open(str(wp), "rb") as wf:
                    self.assertEqual(wf.getnchannels(), 2)
                    self.assertEqual(wf.getnframes(), 48000 * 5)

    def test_nle_project_exporters_v12_regression_pass(self) -> None:
        sample_pkg = {
            "project_id": "v12-regression-demo",
            "aspect_ratio": "16:9",
            "fps": 30,
            "v12_art_direction": {"theme_id": "documentary_archival_film", "overlay_engine": "rgba"},
            "blocks": [
                {
                    "block_index": 1,
                    "shots": [
                        {"shot_id": "1A", "duration_s": 4.0, "video_path": "shot1.mp4", "prompt_text": "Wide studio shot"},
                        {"shot_id": "1B", "duration_s": 5.0, "video_path": "shot2.mp4", "prompt_text": "Close editorial card"},
                    ],
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            bundles = nle_exp.export_all_nle_bundles(sample_pkg, tmpdir)
            self.assertEqual(
                set(bundles.keys()),
                {
                    "capcut", "fcpxml", "edl", "davinci_resolve", "after_effects", "blender",
                    "otio", "fcp7_xml", "capcut_cli", "antigravity_script",
                },
            )
            self.assertTrue(Path(bundles["capcut"]["draft_content_path"]).is_file())
            for k in (
                "fcpxml", "edl", "davinci_resolve", "after_effects", "blender",
                "otio", "fcp7_xml", "capcut_cli", "antigravity_script",
            ):
                p = Path(bundles[k]["path"])
                self.assertTrue(p.is_file(), f"Missing NLE export: {k}")
                self.assertGreater(p.stat().st_size, 50)


if __name__ == "__main__":
    unittest.main()
