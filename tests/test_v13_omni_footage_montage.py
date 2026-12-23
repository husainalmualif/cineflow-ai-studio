#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive test suite for CineFlow AI Studio v13.0.0 Human-Editor Omni-Input & Raw-Footage Montage Director."""

from __future__ import annotations

import array
import json
import math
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
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import art_direction_compositor as art_comp  # noqa: E402
import craft_stdio_server  # noqa: E402
import ecosystem_audio_hub as eco_hub  # noqa: E402
import footage_montage_director as fmd  # noqa: E402
import governance_and_omni as gov  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import story_lighting_sound_director as sls  # noqa: E402
import studio_config  # noqa: E402


def _make_speech_with_silence_wav(path: Path, *, sr: int = 48000) -> Path:
    """Create a 4.2s stereo WAV with active speech-like tone [0.1..1.4s], silence [1.4..2.7s], active [2.7..4.0s]."""
    total = int(4.2 * sr)
    pcm = array.array("h")
    for i in range(total):
        t = i / float(sr)
        if (0.10 <= t <= 1.40) or (2.70 <= t <= 4.05):
            # Modulated formant-like vowel signal around 220/660/1200 Hz
            mod = 0.65 + 0.35 * math.sin(2.0 * math.pi * 4.5 * t)
            v = mod * (
                0.45 * math.sin(2.0 * math.pi * 210.0 * t)
                + 0.25 * math.sin(2.0 * math.pi * 630.0 * t)
                + 0.12 * math.sin(2.0 * math.pi * 1240.0 * t)
            )
            val = int(max(-1.0, min(1.0, v)) * 18000)
        else:
            val = 0
        pcm.append(val)
        pcm.append(val)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return path


def _make_synthetic_video(
    out_mp4: Path,
    *,
    src_filter: str,
    duration_s: float = 3.2,
    audio_wav: Path | None = None,
) -> Path:
    ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
    cmd = [ffmpeg_bin, "-y", "-v", "error", "-f", "lavfi", "-i", src_filter]
    if audio_wav is not None:
        cmd.extend(["-i", str(audio_wav), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-ar", "48000", "-ac", "2"])
    else:
        cmd.extend(["-an"])
    cmd.extend([
        "-t", f"{duration_s:.2f}",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ])
    subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True)
    return out_mp4


class TestV13OmniFootageMontage(unittest.TestCase):
    """Verify v13.0.0 30-SFX, silence-cut CLI, procedural grooves, RGBA stickers, raw-footage montage & 28 MCP tools."""

    def test_version_routing_and_28_mcp_tools(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "18.1.0")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 50)
        names = {t["name"] for t in craft_stdio_server.TOOL_DEFINITIONS}
        for req in (
            "cineflow_ingest_and_score_footage",
            "cineflow_omni_montage_plan",
            "cineflow_omni_montage_render",
            "cineflow_rgba_sticker_pack",
        ):
            self.assertIn(req, names)

        route = gov.select_pipeline_route(
            "Event Videos", "Live-Action", "Commercial Promo", specialized_intent="street_interview",
        )
        self.assertEqual(route, "route_19_omni_footage_montage")
        routed = eco_hub.route_to_installed_plugin("أريد مونتاج متكامل لمقابلة شارع مع ستيكرات ومقاطع فيديو")
        native_ids = {e["engine_id"] for e in routed.get("standalone_native_engines", [])}
        self.assertIn("footage_montage_director", native_ids)

    def test_30_procedural_sfx_and_silence_retake_cli(self) -> None:
        self.assertEqual(len(ppe.SUPPORTED_PROCEDURAL_SFX), 30)
        new_12 = (
            "camera_flash", "tape_stop", "vinyl_rewind", "bass_hit_808",
            "cinematic_braam", "ui_sticker_pop", "notification_chime", "crowd_cheer_swell",
            "mic_on_click", "keyboard_type_burst", "whip_pan_fast", "heartbeat_double",
        )
        with tempfile.TemporaryDirectory(prefix="cineflow_v13_sfx_") as tmp:
            tmp_p = Path(tmp)
            for sfx_kind in new_12:
                out_wav = tmp_p / f"{sfx_kind}.wav"
                meta = ppe.synthesize_procedural_sfx_wav(sfx_kind, str(out_wav), duration_s=0.28)
                self.assertTrue(out_wav.is_file())
                self.assertGreater(out_wav.stat().st_size, 1000)
                self.assertEqual(meta["sample_rate"], 48000)

            # Test silence-cut CLI + render_silence_trimmed_clip
            wav_sil = _make_speech_with_silence_wav(tmp_p / "speaker_with_gap.wav")
            clip_in = _make_synthetic_video(
                tmp_p / "speaker_gap.mp4",
                src_filter="testsrc2=s=320x568:r=30:d=4.2",
                duration_s=4.2,
                audio_wav=wav_sil,
            )
            trimmed_out = tmp_p / "speaker_trimmed.mp4"
            trim_res = ppe.render_silence_trimmed_clip(str(clip_in), str(trimmed_out), mode="remove")
            self.assertTrue(trim_res["rendered"])
            self.assertTrue(trimmed_out.is_file())
            self.assertGreater(trim_res["plan"]["saved_seconds"], 0.4)

            # Test retake-audit CLI on SRT
            srt_p = tmp_p / "retakes.srt"
            srt_p.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\nأهلاً بكم في تغطية المعرض التقني اليوم\n\n"
                "2\n00:00:02,200 --> 00:00:04,500\nأهلاً بكم في تغطية المعرض التقني اليوم مباشرة\n\n"
                "3\n00:00:04,800 --> 00:00:07,000\nدعونا نستعرض أهم الابتكارات الجديدة\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "post_production_engine.py"), "retake-audit", str(srt_p)],
                capture_output=True, text=True, encoding="utf-8", timeout=30, check=True,
            )
            ra_data = json.loads(proc.stdout)
            self.assertGreaterEqual(len(ra_data["retakes_detected"]), 1)

    def test_procedural_music_groove_and_sacred_lock(self) -> None:
        self.assertEqual(len(sls.PROCEDURAL_GROOVE_STYLES), 6)
        with tempfile.TemporaryDirectory(prefix="cineflow_v13_groove_") as tmp:
            tmp_p = Path(tmp)
            # Sacred reverence lock MUST strictly return None (zero music)
            locked = sls.synthesize_procedural_music_groove_wav(
                tmp_p / "locked.wav", duration_s=5.0, groove_style="event_electronic_drive", respectful_reverence_lock=True,
            )
            self.assertIsNone(locked)
            self.assertFalse((tmp_p / "locked.wav").exists())

            for style_key in ("event_electronic_drive", "street_hiphop_boom", "vlog_warm_lofi_groove"):
                wav_p = tmp_p / f"{style_key}.wav"
                res = sls.synthesize_procedural_music_groove_wav(wav_p, duration_s=4.5, groove_style=style_key)
                self.assertIsNotNone(res)
                assert res is not None
                self.assertTrue(wav_p.is_file())
                self.assertEqual(res["sample_rate_hz"], 48000)
                self.assertEqual(res["credits_spent"], 0)
                self.assertGreater(len(res["beat_times_s"]), 4)

    def test_rgba_vector_stickers_batch(self) -> None:
        self.assertEqual(len(art_comp.STICKER_ARCHETYPES), 12)
        with tempfile.TemporaryDirectory(prefix="cineflow_v13_stk_") as tmp:
            tmp_p = Path(tmp)
            events = [
                {"kind": "live_event_pill", "label": "تغطية خاصة • LIVE", "start_s": 0.2, "end_s": 2.5},
                {"kind": "street_mic_question", "label": "سؤال الشارع", "subtitle": "ما رأيك؟", "start_s": 2.6, "end_s": 5.0},
                {"kind": "stat_metric_counter", "label": "+340%", "subtitle": "نمو التفاعل", "start_s": 5.1, "end_s": 7.2},
                {"kind": "cta_action_pill", "label": "احفظ المقطع للمزيد", "start_s": 7.3, "end_s": 9.5},
            ]
            res = art_comp.render_rgba_stickers_batch(
                events, tmp_p / "stickers", width=1080, height=1920, fonts_dir=ROOT_DIR / "resources" / "arabic-studio",
            )
            self.assertTrue(res["available"])
            self.assertEqual(res["count"], 4)
            for stk in res["stickers"]:
                self.assertTrue(Path(stk["png_path"]).is_file())
                meta = art_comp.verify_png_is_rgba(stk["png_path"])
                self.assertTrue(meta["is_rgba"])
                self.assertEqual(meta["color_type"], 6)
                # Ensure even FFmpeg glass rect coords
                self.assertEqual(stk["rect"]["w"] % 2, 0)
                self.assertEqual(stk["rect"]["h"] % 2, 0)

    def test_ingest_score_reject_dead_and_end_to_end_renders(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cineflow_v13_e2e_") as tmp:
            tmp_p = Path(tmp)
            raw_dir = tmp_p / "raw_footage"
            raw_dir.mkdir()

            # 1. A-Roll speaker clip with silence gap
            wav_sp = _make_speech_with_silence_wav(tmp_p / "sp1.wav")
            _make_synthetic_video(
                raw_dir / "speaker_01.mp4",
                src_filter="testsrc2=s=360x640:r=30:d=4.2",
                duration_s=4.2,
                audio_wav=wav_sp,
            )
            # 2. High-motion B-Roll clip (no audio)
            _make_synthetic_video(
                raw_dir / "broll_city.mp4",
                src_filter="mandelbrot=s=640x360:r=30",
                duration_s=3.0,
                audio_wav=None,
            )
            # 3. Pitch-black garbage clip -> MUST be auto-rejected!
            _make_synthetic_video(
                raw_dir / "dead_black.mp4",
                src_filter="color=c=black:s=360x640:r=30:d=1.2",
                duration_s=1.2,
                audio_wav=None,
            )
            # 4. Transcript sidecar with retake
            (raw_dir / "speaker_01.srt").write_text(
                "1\n00:00:00,100 --> 00:00:01,400\nتجربة التصوير في الشارع مذهلة\n\n"
                "2\n00:00:02,700 --> 00:00:04,000\nالمونتاج السريع يصنع فرقاً كبيراً\n",
                encoding="utf-8",
            )

            scan = fmd.ingest_and_analyze_raw_materials(
                input_dir=raw_dir, brief="مقابلة شارع عن الإبداع البصري", target_format="9:16",
            )
            self.assertEqual(scan["counts"]["a_roll_speech"], 1)
            self.assertEqual(scan["counts"]["b_roll_visuals"], 1)
            self.assertEqual(scan["counts"]["rejected_dead_takes"], 1)
            self.assertEqual(scan["rejected_takes"][0]["id"], "dead_black")

            plan = fmd.compile_omni_footage_montage_plan(
                input_dir=raw_dir, profile="street_interview", target_format="9:16",
                brief="مقابلة شارع عن الإبداع البصري", scan_override=scan,
            )
            self.assertEqual(plan["pipeline_route"], "route_19_omni_footage_montage")
            self.assertTrue(plan["editorial_concept"]["cold_open_enabled"])
            self.assertEqual(plan["credits_spent"], 0)
            # Check jump-cut punch-in 1.08x appears on consecutive same-source A-Roll segments
            aroll_segs = [s for s in plan["edl_segments"] if s["role"] == "a_roll_speech"]
            self.assertGreaterEqual(len(aroll_segs), 2)
            self.assertTrue(any(abs(float(s["zoom_factor"]) - 1.08) < 0.01 for s in aroll_segs))
            # Check Creative Trinity gap bundle includes Flow / FlowMusic / AI Studio contracts
            gaps = plan["creative_trinity_gaps"]
            self.assertTrue(gaps["zero_credit_playable_now"])
            self.assertEqual(gaps["credits_spent"], 0)
            self.assertIsNotNone(gaps["flowmusic_custom_score"])
            self.assertEqual(gaps["flowmusic_custom_score"]["model_id"], "lyria-4")
            self.assertIn("forensic_video_qa", gaps["aistudio_voice_and_qa"])

            # End-to-end render of Scenario A (A-Roll + B-Roll folder -> 9:16 MP4 + SRT + NLE)
            out_a = tmp_p / "render_interview"
            res_a = fmd.render_omni_footage_montage(
                out_dir=out_a, plan_override=plan, export_nle=True, extract_keyframes=True, vfx_intensity="none",
            )
            self.assertEqual(res_a["status"], "PASS")
            self.assertTrue(Path(res_a["master_mp4"]).is_file())
            self.assertTrue(Path(res_a["captions_srt"]).is_file())
            self.assertTrue(Path(res_a["gap_fill_trinity_bundle_json"]).is_file())
            self.assertLessEqual(res_a["video_audio_drift_s"], 0.08)
            self.assertEqual(res_a["probe"]["width"], 1080)
            self.assertEqual(res_a["probe"]["height"], 1920)
            self.assertEqual(res_a["rejected_dead_takes"], 1)
            self.assertEqual(res_a["credits_spent"], 0)
            self.assertIsNotNone(res_a["nle_exports"])

            # End-to-end render of Scenario B (Story-Text-Only, ZERO media files -> 16:9 cinema master + TTS/Flow/FlowMusic gaps)
            out_b = tmp_p / "render_story"
            res_b = fmd.render_omni_footage_montage(
                out_dir=out_b,
                profile="story_cinema",
                target_format="16:9",
                target_duration_s=10.0,
                story_text="في ليلة هادئة تبدأ الفكرة البسيطة. ثم تتحول بالعمل المستمر إلى إنجاز حقيقي. الإبداع لا ينتظر الكمال بل يبدأ بأول خطوة.",
                brief="قصة قصيرة ملهمة عن الإبداع",
                vfx_intensity="none",
            )
            self.assertEqual(res_b["status"], "PASS")
            self.assertEqual(res_b["probe"]["width"], 1920)
            self.assertEqual(res_b["probe"]["height"], 1080)
            self.assertLessEqual(res_b["video_audio_drift_s"], 0.08)
            trinity_b = json.loads(Path(res_b["gap_fill_trinity_bundle_json"]).read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(trinity_b["google_flow_broll_and_hooks"]), 1)
            self.assertIn("voiceover_tts", trinity_b["aistudio_voice_and_qa"])
            self.assertGreaterEqual(trinity_b["aistudio_voice_and_qa"]["voiceover_tts"]["arabic_diacritic_ratio"], 0.75)

            # Verify MCP JSON-RPC dispatch for the 4 new tools
            mcp_scan = craft_stdio_server.dispatch_tool_call(
                "cineflow_ingest_and_score_footage", {"input_dir": str(raw_dir), "target_format": "9:16"},
            )
            self.assertEqual(mcp_scan["counts"]["rejected_dead_takes"], 1)
            mcp_plan = craft_stdio_server.dispatch_tool_call(
                "cineflow_omni_montage_plan",
                {"story_text": "فكرة تسويقية ذكية لمنتج تقني جديد.", "profile": "marketing_promo", "target_format": "9:16"},
            )
            self.assertEqual(mcp_plan["profile"], "marketing_promo")
            mcp_stk = craft_stdio_server.dispatch_tool_call(
                "cineflow_rgba_sticker_pack",
                {
                    "sticker_events": [{"kind": "idea_spotlight", "label": "فكرة ذكية", "start_s": 0.2, "end_s": 2.0}],
                    "out_dir": str(tmp_p / "mcp_stk"),
                    "target_format": "9:16",
                },
            )
            self.assertEqual(mcp_stk["count"], 1)

    def test_auteur_cut_ratio_overlap_sync_and_tts_tashkeel_guard(self) -> None:
        self.assertTrue((ROOT_DIR / "references" / "24-auteur-time-perception-murch-400-tools-and-300-templates.md").is_file())
        b_roll_clips = [
            {
                "valid": True,
                "id": f"clip_{i:02d}",
                "path": f"/synthetic/clip_{i:02d}.mp4",
                "media_kind": "video",
                "role": "b_roll_action",
                "width": 1080,
                "height": 1920,
                "fps": 30.0,
                "duration_s": 5.0,
                "has_video": True,
                "has_audio": False,
                "needs_hdr_to_sdr": True,
                "quality_score": 85.0 + (i % 4),
                "hook_score": 80.0 + (i % 5),
                "kept_speech_segments": [],
                "sub_shots": [],
            }
            for i in range(1, 17)
        ]
        scan_override = {
            "engine_version": studio_config.STUDIO_VERSION,
            "target_format": "9:16",
            "input_modality": "silent_footage_or_photos",
            "brief": "جولة طبيعية صباحية في الهواء الطلق",
            "story_text": "",
            "counts": {
                "total_videos": len(b_roll_clips),
                "a_roll_speech": 0,
                "b_roll_visuals": len(b_roll_clips),
                "images": 0,
                "audios": 0,
                "rejected_dead_takes": 0,
                "transcript_cues_clean": 0,
                "retakes_removed": 0,
            },
            "a_roll_clips": [],
            "b_roll_clips": b_roll_clips,
            "audio_assets": [],
            "rejected_takes": [],
            "top_hook_candidates": [],
            "clean_transcript": [],
            "per_clip_transcripts": {},
            "retake_audit": {"retakes_detected": [], "hallucinations_detected": [], "dropped_indices": [], "clean_sentences": []},
        }
        plan = fmd.compile_omni_footage_montage_plan(
            profile="vlog_creator",
            target_format="9:16",
            target_duration_s=34.0,
            brief="جولة طبيعية صباحية في الهواء الطلق",
            scan_override=scan_override,
        )
        segs = plan["edl_segments"]
        self.assertGreaterEqual(len(segs), 12)
        seams = [s["transition_out"] for s in segs[:-1]]
        clean_ratio = sum(1 for t in seams if t == "hard_cut") / float(len(seams))
        self.assertGreaterEqual(clean_ratio, 0.75)
        self.assertIn("tier1_whip", seams)

        # Verify exact post-overlap frame sum matches plan duration_s & captions stay inside total runtime
        fps = int(plan["fps"])
        t_def = max(6, min(14, int(round(0.38 * fps))))
        seg_f = [max(1, int(round(float(s["duration_s"]) * fps))) for s in segs]
        ov_sum = sum(
            0 if segs[i]["transition_out"] in ("hard_cut", "camera_flash", "none")
            else min(t_def, seg_f[i] // 3, seg_f[i + 1] // 3)
            for i in range(len(segs) - 1)
        )
        expected_dur = (sum(seg_f) - ov_sum) / float(fps)
        self.assertLessEqual(abs(plan["duration_s"] - expected_dur), 0.01)
        for ev in plan["subtitle_events"]:
            self.assertLessEqual(float(ev["end_s"]), float(plan["duration_s"]) + 0.001)

        # Verify grammatical Tashkeel governance guard on unvocalized Arabic TTS
        tts_wf = plan["creative_trinity_gaps"]["aistudio_voice_and_qa"]["voiceover_tts"]
        self.assertTrue(tts_wf["requires_grammatical_tashkeel_review"])
        self.assertTrue(plan["editorial_concept"]["requires_grammatical_tashkeel_review"])
        self.assertIsNotNone(tts_wf["tashkeel_governance_note"])

        # Verify author-supplied grammatical Arabic Tashkeel is preserved intact without Fatha stuffing
        from arabic_helpers import auto_vocalize_arabic_for_tts  # pylint: disable=import-outside-toplevel

        grammatical_sample = "أَجْوَاءٌ لَا تُفَوَّتُ فِي مَدِينَةِ الْفُنُونْ! أَجْنِحَةٌ مُضِيئَةٌ، وَحَلَوِيَّاتٌ مُبْتَكَرَة."
        voc_out = auto_vocalize_arabic_for_tts(grammatical_sample)
        self.assertNotIn("أَجَوَاَءٌ", voc_out)
        self.assertNotIn("فَيْ", voc_out)
        self.assertIn("أَجْوَاءٌ", voc_out)
        self.assertIn("مَدِينَةِ الْفُنُونْ!", voc_out)
        self.assertIn("مُضِيئَهْ،", voc_out)
        self.assertIn("مُبْتَكَرَهْ.", voc_out)
        gram_wf = eco_hub.build_aistudio_workflow("tts_single", voc_out, language="ar", dialect="Gulf Arabic")
        self.assertGreaterEqual(gram_wf["arabic_diacritic_ratio"], 0.75)
        self.assertIsNone(gram_wf["vocalization_warning"])


if __name__ == "__main__":
    unittest.main()
