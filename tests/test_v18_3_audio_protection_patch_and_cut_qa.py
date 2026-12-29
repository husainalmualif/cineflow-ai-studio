#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for CineFlow AI Studio v18.3.0:
- Non-destructive `silence-cut` margins (>=120ms pre-roll, >=150ms post-roll, <350ms breath preservation, `--aggressive`)
- Immutable `00_Source_Archive/vo_main_raw.wav` (`0o444` + SHA-256) & `assert_not_source_archive_target()` guards
- Surgical `voice_patch_resync()` (spectral/RMS match, 20ms crossfade, zero-drift overlap, 0.95x-1.08x rubberband + Ripple fallback, boundary lines, 6-track OTIO/SRT/package ripple, CLI & MCP)
- `measure_sfx_transient_peak_ms()` transient alignment accuracy
- `audit_audio_cut_and_patch_artifacts()` & `audit_12point_forensic_montage_qa()` non-zero-crossing click & >8dB noise-floor jump detectors
- Privacy leak scan (`0` leaks)
"""

from __future__ import annotations

import array
import json
import math
import os
import random
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
MCP_DIR = REPO_ROOT / "mcp"
for _p in (str(SCRIPTS_DIR), str(MCP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import assets_index_and_creative_vault_engine as aicv  # noqa: E402
import audio_caption_sync_engine as acse  # noqa: E402
import collage_25d_aesthetics_and_12point_qa_engine as cae  # noqa: E402
import craft_stdio_server  # noqa: E402
import footage_montage_director as fmd  # noqa: E402
import motion_grammar_corpus_and_foley_engine as mgf  # noqa: E402
import nle_project_exporters as nle_exp  # noqa: E402
import post_production_engine as ppe  # noqa: E402
import story_lighting_sound_director as sls  # noqa: E402
import studio_config  # noqa: E402
from typography_engine import scan_privacy_leaks  # noqa: E402


def _write_pcm_wav(
    path: Path,
    mono_or_stereo_samples: Sequence[int],
    *,
    channels: int = 2,
    sample_rate: int = 48000,
    duplicate_mono_to_stereo: bool = True,
) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = array.array("h")
    if channels == 2 and duplicate_mono_to_stereo:
        for s in mono_or_stereo_samples:
            clamped = max(-32767, min(32767, int(s)))
            pcm.append(clamped)
            pcm.append(clamped)
    else:
        for s in mono_or_stereo_samples:
            pcm.append(max(-32767, min(32767, int(s))))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return path


def _read_wav_info(path: Path) -> Tuple[int, int, float, List[int]]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    arr = array.array("h")
    arr.frombytes(raw)
    mono = list(arr[::ch]) if ch > 1 else list(arr)
    return sr, ch, nframes / float(sr), mono


def _synth_voice_segments_pcm(
    duration_s: float,
    active_windows: Sequence[Tuple[float, float]],
    *,
    sample_rate: int = 48000,
    speech_amp: int = 12000,
    noise_amp: int = 35,
    fade_s: float = 0.015,
    seed: int = 42,
) -> List[int]:
    rng = random.Random(seed)
    total = int(round(duration_s * sample_rate))
    fade_n = max(1, int(round(fade_s * sample_rate)))
    out: List[int] = [0] * total
    for i in range(total):
        t = i / float(sample_rate)
        # Subtle deterministic ambient floor (`~ -59 dBFS` at noise_amp=35)
        n_val = int(round((rng.random() * 2.0 - 1.0) * noise_amp)) if noise_amp > 0 else 0
        s_val = 0.0
        for w0, w1 in active_windows:
            if w0 <= t <= w1:
                env = 1.0
                pos_in = i - int(round(w0 * sample_rate))
                pos_out = int(round(w1 * sample_rate)) - i
                if pos_in < fade_n:
                    env = max(0.0, pos_in / float(fade_n))
                elif pos_out < fade_n:
                    env = max(0.0, pos_out / float(fade_n))
                sig = (
                    0.55 * math.sin(2.0 * math.pi * 190.0 * t)
                    + 0.30 * math.sin(2.0 * math.pi * 580.0 * t)
                    + 0.15 * math.sin(2.0 * math.pi * 1450.0 * t)
                )
                s_val = env * speech_amp * sig
                break
        out[i] = max(-32767, min(32767, int(round(n_val + s_val))))
    return out


def _unlock_readonly_tree(root: Path) -> None:
    if not root.exists():
        return
    for p in root.rglob("*"):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
        except OSError:
            pass


def _parse_srt_cues(srt_text: str) -> List[Tuple[int, float, float, str]]:
    cues: List[Tuple[int, float, float, str]] = []
    blocks = re.split(r"\r?\n\r?\n+", srt_text.strip())
    rx = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        idx = int(lines[0]) if lines[0].isdigit() else len(cues) + 1
        m = rx.search(lines[1])
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = [int(x) for x in m.groups()]
        t0 = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000.0
        t1 = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000.0
        cues.append((idx, t0, t1, "\n".join(lines[2:])))
    return cues


def _otio_track_total_frames(track: Dict[str, object]) -> float:
    total = 0.0
    for item in track.get("children", []):  # type: ignore[union-attr]
        sr = item.get("source_range") or {}
        dur = (sr.get("duration") or {}).get("value", 0.0)
        total += float(dur)
    return total


class TestV183AudioProtectionPatchAndCutQA(unittest.TestCase):
    """Black-box acceptance & regression suite for CineFlow AI Studio v18.3.0."""

    def test_version_manifest_and_mcp_parity(self) -> None:
        self.assertEqual(studio_config.STUDIO_VERSION, "21.0.0")
        self.assertEqual(aicv.ENGINE_VERSION, "21.0.0")
        self.assertEqual(mgf.ENGINE_VERSION, "21.0.0")
        self.assertEqual(cae.ENGINE_VERSION, "21.0.0")
        self.assertEqual(len(craft_stdio_server.TOOL_DEFINITIONS), 61)
        manifest = REPO_ROOT / "SKILL.md" if (REPO_ROOT / "SKILL.md").is_file() else REPO_ROOT / "GUIDE.md"
        self.assertTrue(manifest.is_file(), f"Missing root manifest: {manifest}")

    def test_silence_cut_breath_preservation_margins_and_aggressive_flag(self) -> None:
        # Silences: 0.28s breath pause at [1.50, 1.78] (<350ms), and 1.20s dead pause at [3.00, 4.20]
        silences = [(1.50, 1.78), (3.00, 4.20)]

        # 1. Default non-destructive mode clamps tight caller margins to >=120ms / >=150ms / >=350ms
        safe_plan = ppe.plan_adaptive_silence_cuts(
            silences,
            total_duration_s=5.5,
            pre_roll_s=0.02,
            post_roll_s=0.03,
            min_breath_pause_s=0.10,
            aggressive_cut=False,
        )
        self.assertGreaterEqual(safe_plan["eff_pre_roll_s"], 0.12)
        self.assertGreaterEqual(safe_plan["eff_post_roll_s"], 0.15)
        self.assertGreaterEqual(safe_plan["eff_min_breath_pause_s"], 0.35)
        self.assertGreaterEqual(safe_plan["preserved_breath_pauses_count"], 1)
        self.assertFalse(safe_plan["aggressive_cut"])
        self.assertEqual(len(safe_plan["kept_segments"]), 2)
        # First segment must span across the 0.28s breath pause and include >=150ms post-roll after 3.00s
        self.assertAlmostEqual(safe_plan["kept_segments"][0]["start_s"], 0.0, places=2)
        self.assertGreaterEqual(safe_plan["kept_segments"][0]["end_s"], 3.15)
        # Second segment must include >=120ms pre-roll before 4.20s
        self.assertLessEqual(safe_plan["kept_segments"][1]["start_s"], 4.08)
        self.assertTrue(
            any("silencedetect=noise=-32dB:d=0.35" in cmd for cmd in safe_plan["two_pass_probe_commands"]),
            safe_plan["two_pass_probe_commands"],
        )

        # 2. Explicit aggressive_cut=True honors tighter margins and cuts the 0.28s breath pause
        agg_plan = ppe.plan_adaptive_silence_cuts(
            silences,
            total_duration_s=5.5,
            pre_roll_s=0.02,
            post_roll_s=0.03,
            min_breath_pause_s=0.10,
            aggressive_cut=True,
        )
        self.assertTrue(agg_plan["aggressive_cut"])
        self.assertAlmostEqual(agg_plan["eff_pre_roll_s"], 0.02, places=3)
        self.assertAlmostEqual(agg_plan["eff_post_roll_s"], 0.03, places=3)
        self.assertAlmostEqual(agg_plan["eff_min_breath_pause_s"], 0.10, places=3)
        self.assertEqual(agg_plan["preserved_breath_pauses_count"], 0)
        self.assertEqual(len(agg_plan["kept_segments"]), 3)
        self.assertTrue(
            any("silencedetect=noise=-32dB:d=0.10" in cmd for cmd in agg_plan["two_pass_probe_commands"]),
            agg_plan["two_pass_probe_commands"],
        )

        # 3. End-to-end WAV + CLI `silence-cut` verification with real audio
        with tempfile.TemporaryDirectory(prefix="cf_sil_") as td:
            td_p = Path(td)
            # Active [0.1, 1.5], 0.22s breath [1.5, 1.72], active [1.72, 2.8], 1.1s dead gap [2.8, 3.9], active [3.9, 5.0]
            pcm = _synth_voice_segments_pcm(
                5.2,
                [(0.10, 1.50), (1.72, 2.80), (3.90, 5.00)],
                noise_amp=0,
            )
            in_wav = _write_pcm_wav(td_p / "speech.wav", pcm)
            out_safe = td_p / "trimmed_safe.wav"
            res_safe = ppe.render_silence_trimmed_clip(str(in_wav), str(out_safe))
            self.assertTrue(res_safe["rendered"])
            self.assertGreaterEqual(res_safe["plan"]["eff_pre_roll_s"], 0.12)
            self.assertGreaterEqual(res_safe["plan"]["eff_post_roll_s"], 0.15)
            self.assertGreaterEqual(res_safe["plan"]["eff_min_breath_pause_s"], 0.35)
            _, _, safe_dur, _ = _read_wav_info(out_safe)
            self.assertGreater(safe_dur, 3.95)

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "post_production_engine.py"),
                    "silence-cut",
                    str(in_wav),
                    "--aggressive",
                    "--min-breath-ms",
                    "120",
                    "--min-silence",
                    "0.12",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            cli_data = json.loads(proc.stdout)
            self.assertTrue(cli_data["plan"]["aggressive_cut"])
            self.assertAlmostEqual(cli_data["plan"]["eff_min_breath_pause_s"], 0.12, places=3)

    def test_immutable_source_archive_and_writer_guards(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cf_arch_") as td:
            proj = Path(td)
            try:
                vo_dir = proj / "02_Audio" / "Voiceover"
                vo_dir.mkdir(parents=True, exist_ok=True)
                orig_pcm = _synth_voice_segments_pcm(2.0, [(0.1, 1.8)], seed=7)
                vo_path = _write_pcm_wav(vo_dir / "vo_main.wav", orig_pcm)
                orig_bytes = vo_path.read_bytes()

                # 1. First archive creates 00_Source_Archive/vo_main_raw.wav (0o444) + SHA-256 manifest
                arch = aicv.archive_immutable_source_audio(vo_path, proj)
                arch_path = proj / "00_Source_Archive" / "vo_main_raw.wav"
                manifest_path = proj / "00_Source_Archive" / "source_archive_manifest.json"
                self.assertTrue(arch_path.is_file())
                self.assertTrue(manifest_path.is_file())
                self.assertFalse(arch.get("already_archived", False))
                self.assertTrue(arch.get("protected_readonly", True))
                self.assertEqual(arch_path.read_bytes(), orig_bytes)
                self.assertEqual(arch_path.stat().st_mode & 0o222, 0, "Archive file must be read-only (0o444)")
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                self.assertIn(arch["sha256"], json.dumps(manifest))

                # 2. Modify vo_main.wav and re-index via load_or_build_project_assets_index() -> idempotent, untouched archive
                mod_pcm = _synth_voice_segments_pcm(2.2, [(0.1, 2.0)], speech_amp=9000, seed=99)
                _write_pcm_wav(vo_path, mod_pcm)
                idx = aicv.load_or_build_project_assets_index(str(proj), entry_modality="idea_or_script_first")
                self.assertIn("source_archive_audio", idx)
                self.assertTrue(idx["source_archive_audio"]["already_archived"])
                self.assertTrue(idx["source_archive_audio"]["protected_readonly"])
                self.assertEqual(arch_path.read_bytes(), orig_bytes)

                # 3. Explicit overwrite or allow_existing=False MUST raise PermissionError
                with self.assertRaises(PermissionError):
                    aicv.archive_immutable_source_audio(vo_path, proj, overwrite=True)
                with self.assertRaises(PermissionError):
                    aicv.archive_immutable_source_audio(vo_path, proj, allow_existing=False)

                # 4. assert_not_source_archive_target & all media/audio writers refuse 00_Source_Archive/
                forbidden_targets = [
                    arch_path,
                    proj / "00_Source_Archive" / "anything.wav",
                    proj / "00_Source_Archive" / "out.mp4",
                ]
                for ft in forbidden_targets:
                    with self.assertRaises(PermissionError):
                        aicv.assert_not_source_archive_target(ft)

                with self.assertRaises(PermissionError):
                    ppe.synthesize_procedural_sfx_wav("whoosh_up", str(proj / "00_Source_Archive" / "sfx.wav"))
                with self.assertRaises(PermissionError):
                    aicv.synthesize_music_free_fft_sfx(
                        "soft_air",
                        str(proj / "00_Source_Archive" / "air.wav"),
                        music_policy="vocal_or_no_music_only",
                        real_wav_available=False,
                    )
                with self.assertRaises(PermissionError):
                    sls.synthesize_choreographed_sfx_track_wav(
                        str(proj / "00_Source_Archive" / "bus.wav"),
                        duration_s=2.0,
                        sound_plan={},
                    )
                with self.assertRaises(PermissionError):
                    ppe.render_silence_trimmed_clip(str(vo_path), str(arch_path))
                with self.assertRaises(PermissionError):
                    acse.voice_patch_resync(vo_path, vo_path, 0.2, 1.0, arch_path)
                with self.assertRaises(PermissionError):
                    fmd.render_omni_footage_montage(
                        out_dir=str(proj / "00_Source_Archive" / "vid_out"),
                        plan_override={"segments": [], "project_meta": {}},
                    )
            finally:
                _unlock_readonly_tree(proj)

    def test_voice_patch_resync_stretch_ripple_boundaries_otio_and_sfx_peak(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cf_patch_") as td:
            td_p = Path(td)
            # 3 spoken lines across 5.6s with ~-59dBFS ambient floor
            orig_dur = 5.60
            orig_pcm = _synth_voice_segments_pcm(
                orig_dur,
                [(0.15, 1.65), (1.90, 3.50), (3.80, 5.45)],
                speech_amp=12000,
                noise_amp=35,
                seed=11,
            )
            orig_vo = _write_pcm_wav(td_p / "vo_main.wav", orig_pcm)

            srt_in = td_p / "captions.srt"
            srt_in.write_text(
                "\n".join(
                    [
                        "1",
                        "00:00:00,150 --> 00:00:01,650",
                        "السطر الأول الافتتاحي",
                        "",
                        "2",
                        "00:00:01,900 --> 00:00:03,500",
                        "السطر الثاني المستهدف للتعديل",
                        "",
                        "3",
                        "00:00:03,800 --> 00:00:05,450",
                        "السطر الثالث الختامي",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            pkg_data = {
                "project": {
                    "title": "Voice Patch OTIO Test",
                    "aspect_ratio": "9:16",
                    "total_runtime_sec": orig_dur,
                    "montage": {"beat_map": {"fps": 30, "beats_s": [0.5, 2.5, 4.5]}},
                },
                "blocks": [
                    {"block_id": 1, "start_s": 0.0, "end_s": 1.80, "duration_s": 1.80, "shots": [{"dialogue_ar": "السطر الأول الافتتاحي"}]},
                    {"block_id": 2, "start_s": 1.80, "end_s": 3.60, "duration_s": 1.80, "shots": [{"dialogue_ar": "السطر الثاني المستهدف للتعديل"}]},
                    {"block_id": 3, "start_s": 3.60, "end_s": 5.60, "duration_s": 2.00, "shots": [{"dialogue_ar": "السطر الثالث الختامي"}]},
                ],
            }
            pkg_in = td_p / "package.json"
            pkg_in.write_text(json.dumps(pkg_data, ensure_ascii=False, indent=2), encoding="utf-8")
            otio_in = td_p / "timeline.otio"
            nle_exp.export_opentimelineio_otio(pkg_data, str(otio_in))

            # Case A: Patch line within 0.95x-1.08x stretch range (1.68s vs 1.60s slot -> ratio 1.05), digital-silence edges, different RMS
            patch_a_pcm = _synth_voice_segments_pcm(1.68, [(0.02, 1.66)], speech_amp=6500, noise_amp=0, seed=22)
            patch_a_wav = _write_pcm_wav(td_p / "patch_a.wav", patch_a_pcm)
            out_a_wav = td_p / "vo_patched_a.wav"
            res_a = acse.voice_patch_resync(
                orig_vo,
                patch_a_wav,
                1.90,
                3.50,
                out_a_wav,
                crossfade_ms=20.0,
                entry_modality="idea_or_script_first",
                srt_path=srt_in,
                package_json_path=pkg_in,
                otio_path=otio_in,
                out_srt_path=td_p / "captions_a.srt",
                out_package_json_path=td_p / "package_a.json",
                out_otio_path=td_p / "timeline_a.otio",
            )
            self.assertTrue(out_a_wav.is_file())
            self.assertTrue(res_a["time_stretch_applied"])
            _, _, dur_a, pcm_a = _read_wav_info(out_a_wav)
            # Zero seam shrinkage: output duration stays within <=15ms of original 5.60s
            self.assertAlmostEqual(dur_a, orig_dur, delta=0.02)
            # Patched audio has zero non-zero-crossing clicks or noise-floor jumps at the seams
            seam_qa = mgf.audit_audio_cut_and_patch_artifacts(pcm_samples=pcm_a, sample_rate=48000, cut_timestamps_s=[1.90, 3.50])
            self.assertTrue(seam_qa["passed"], seam_qa)

            # Case B: Out-of-range duration (2.30s vs 1.60s slot -> ratio 1.4375 > 1.08) triggers automatic Ripple Δt across SRT, package.json & 6-track OTIO
            patch_b_pcm = _synth_voice_segments_pcm(2.30, [(0.02, 2.28)], speech_amp=11000, noise_amp=25, seed=33)
            patch_b_wav = _write_pcm_wav(td_p / "patch_b.wav", patch_b_pcm)
            out_b_wav = td_p / "vo_patched_b.wav"
            out_b_srt = td_p / "captions_b.srt"
            out_b_pkg = td_p / "package_b.json"
            out_b_otio = td_p / "timeline_b.otio"
            res_b = acse.voice_patch_resync(
                orig_vo,
                patch_b_wav,
                1.90,
                3.50,
                out_b_wav,
                crossfade_ms=20.0,
                srt_path=srt_in,
                package_json_path=pkg_in,
                otio_path=otio_in,
                out_srt_path=out_b_srt,
                out_package_json_path=out_b_pkg,
                out_otio_path=out_b_otio,
            )
            self.assertFalse(res_b["time_stretch_applied"])
            _, _, dur_b, _ = _read_wav_info(out_b_wav)
            expected_delta = dur_b - orig_dur
            self.assertGreater(expected_delta, 0.55)
            self.assertAlmostEqual(float(res_b["delta_t_s"]), expected_delta, delta=0.01)

            # SRT downstream cue 3 shifted by delta_t_s; cue 1 unchanged
            cues_b = _parse_srt_cues(out_b_srt.read_text(encoding="utf-8"))
            self.assertEqual(len(cues_b), 3)
            self.assertAlmostEqual(cues_b[0][1], 0.15, delta=0.01)
            self.assertAlmostEqual(cues_b[2][1], 3.80 + res_b["delta_t_s"], delta=0.03)

            # package.json rippled
            pkg_b = json.loads(out_b_pkg.read_text(encoding="utf-8"))
            self.assertAlmostEqual(float(pkg_b["blocks"][2]["start_s"]), 3.60 + res_b["delta_t_s"], delta=0.03)
            self.assertAlmostEqual(float(pkg_b["blocks"][1]["duration_s"]), 1.80 + res_b["delta_t_s"], delta=0.03)

            # 6-track OTIO rippled consistently across all 6 tracks (V1..V3, A1..A3, Gap.1, Marker.2)
            otio_before = json.loads(otio_in.read_text(encoding="utf-8"))
            otio_after = json.loads(out_b_otio.read_text(encoding="utf-8"))
            tracks_before = otio_before["tracks"]["children"]
            tracks_after = otio_after["tracks"]["children"]
            self.assertEqual(len(tracks_after), 6)
            delta_frames_expected = round(res_b["delta_t_s"] * 30.0)
            v1_before = _otio_track_total_frames(tracks_before[0])
            for tb, ta in zip(tracks_before, tracks_after):
                self.assertAlmostEqual(
                    _otio_track_total_frames(ta),
                    _otio_track_total_frames(tb) + delta_frames_expected,
                    delta=2.0,
                    msg=f"Track {ta['name']} failed ripple duration alignment",
                )
            self.assertAlmostEqual(_otio_track_total_frames(tracks_after[0]), v1_before + delta_frames_expected, delta=2.0)
            # Beat_3 at 4.5s (frame 135) must shift by ~delta_frames_expected
            beat3_after = [m for m in tracks_after[0].get("markers", []) if m.get("name") == "Beat_3"]
            self.assertEqual(len(beat3_after), 1)
            self.assertAlmostEqual(
                float(beat3_after[0]["marked_range"]["start_time"]["value"]),
                135.0 + delta_frames_expected,
                delta=2.0,
            )

            # Case C: entry_modality="audio_first" disables stretch even when ratio=1.05 is in range (I4)
            res_c = acse.voice_patch_resync(
                orig_vo,
                patch_a_wav,
                1.90,
                3.50,
                td_p / "vo_patched_c.wav",
                entry_modality="audio_first",
            )
            self.assertFalse(res_c["time_stretch_applied"])

            # Case D: ffmpeg_bin lacking rubberband falls back automatically to Ripple Δt without error
            fake_ffmpeg_dir = td_p / "fake_ff"
            fake_ffmpeg_dir.mkdir(exist_ok=True)
            real_ff = shutil.which("ffmpeg") or "ffmpeg"
            # Wrap real ffmpeg on non-filters calls, or pass a shim that strips rubberband from -filters output
            if os.name == "nt":
                shim = fake_ffmpeg_dir / "ffmpeg_norb.bat"
                shim.write_text(
                    "@echo off\r\n"
                    "if \"%1\"==\"-filters\" (\r\n"
                    "  echo .. loudnorm A-^>A EBU R128\r\n"
                    "  exit /b 0\r\n"
                    ")\r\n"
                    f"\"{real_ff}\" %*\r\n",
                    encoding="utf-8",
                )
            else:
                shim = fake_ffmpeg_dir / "ffmpeg_norb.sh"
                shim.write_text(
                    "#!/bin/sh\n"
                    "if [ \"$1\" = \"-filters\" ]; then echo ' .. loudnorm A->A'; exit 0; fi\n"
                    f"exec \"{real_ff}\" \"$@\"\n",
                    encoding="utf-8",
                )
                os.chmod(shim, 0o755)
            res_d = acse.voice_patch_resync(
                orig_vo,
                patch_a_wav,
                1.90,
                3.50,
                td_p / "vo_patched_d.wav",
                ffmpeg_bin=str(shim),
            )
            self.assertFalse(res_d["time_stretch_applied"])
            self.assertTrue((td_p / "vo_patched_d.wav").is_file())

            # Case E: Boundary first-line (patch_start_s <= 0.02) and last-line (patch_end_s >= dur - 0.02)
            out_first = td_p / "vo_first.wav"
            res_first = acse.voice_patch_resync(orig_vo, patch_a_wav, 0.0, 1.65, out_first)
            self.assertTrue(out_first.is_file())
            self.assertGreater(res_first.get("actual_out_dur_s", _read_wav_info(out_first)[2]), 4.5)

            out_last = td_p / "vo_last.wav"
            res_last = acse.voice_patch_resync(orig_vo, patch_a_wav, 3.80, orig_dur, out_last)
            self.assertTrue(out_last.is_file())
            self.assertGreater(res_last.get("actual_out_dur_s", _read_wav_info(out_last)[2]), 4.5)

            # Case F: CLI (`voice-patch-resync`) and MCP (`cineflow_align_audio_captions` action="voice_patch_resync")
            cli_out_wav = td_p / "vo_cli.wav"
            proc_cli = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "audio_caption_sync_engine.py"),
                    "voice-patch-resync",
                    "--original-vo",
                    str(orig_vo),
                    "--patched-line",
                    str(patch_a_wav),
                    "--patch-start",
                    "1.90",
                    "--patch-end",
                    "3.50",
                    "--out",
                    str(cli_out_wav),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            cli_json = json.loads(proc_cli.stdout)
            self.assertTrue(cli_out_wav.is_file())
            self.assertIn("delta_t_s", cli_json)

            mcp_out_wav = td_p / "vo_mcp.wav"
            mcp_res = craft_stdio_server.dispatch_tool_call(
                "cineflow_align_audio_captions",
                {
                    "action": "voice_patch_resync",
                    "audio_path": str(orig_vo),
                    "patched_line_path": str(patch_a_wav),
                    "patch_start_s": 1.90,
                    "patch_end_s": 3.50,
                    "output_vo_path": str(mcp_out_wav),
                },
            )
            self.assertTrue(mcp_out_wav.is_file())
            self.assertIn("delta_t_s", mcp_res)

            # Case G: measure_sfx_transient_peak_ms() accurately locates transient peak at 450ms
            sr = 48000
            sfx_pcm = [0] * (sr * 1)
            peak_idx = int(0.450 * sr)
            for k in range(-120, 400):
                idx = peak_idx + k
                if 0 <= idx < len(sfx_pcm):
                    env = math.exp(-abs(k) / 80.0)
                    sfx_pcm[idx] = int(round(28000 * env * math.cos(2.0 * math.pi * 800.0 * (k / float(sr)))))
            sfx_pcm[peak_idx] = 30000
            sfx_wav = _write_pcm_wav(td_p / "whoosh_peak.wav", sfx_pcm)
            sfx_meta = acse.measure_sfx_transient_peak_ms(sfx_wav)
            self.assertAlmostEqual(float(sfx_meta["peak_ms"]), 450.0, delta=6.0)
            self.assertGreater(float(sfx_meta["peak_db"]), -3.0)
            self.assertAlmostEqual(float(sfx_meta["duration_s"]), 1.0, delta=0.02)
            if callable(sfx_meta.get("compensated_start_s")):
                comp = sfx_meta["compensated_start_s"](10.0, plus_1f_s=0.0)
                self.assertAlmostEqual(comp, 9.55, delta=0.01)

    def test_audio_cut_click_and_noise_floor_jump_qa_and_no_false_positives(self) -> None:
        sr = 48000
        compiled = cae.compile_and_validate_ai_montage_spec(
            title="Audio QA Spec",
            project_type="short_performance_ad",
            aspect_ratio="9:16",
            bpm=120.0,
            fps=30,
            duration_sec=4.0,
        )["spec"]
        # Ensure clean baseline spec has declared cut at 2.0s and zero hold issues
        diffs = [2.0] * 120
        diffs[60] = 55.0

        # 1. Clean crossfaded audio with legitimate strong transient burst at t=1.0s & uniform -60dBFS floor -> PASS (no false positive)
        clean_pcm = _synth_voice_segments_pcm(4.0, [(0.20, 1.80), (2.10, 3.70)], speech_amp=16000, noise_amp=32, fade_s=0.02, seed=5)
        # Add realistic smooth 15ms attack percussive transient at t=1.0s
        burst_center = int(1.0 * sr)
        for k in range(-360, 1200):
            idx = burst_center + k
            env = math.exp(-((k / 240.0) ** 2)) if k < 0 else math.exp(-k / 420.0)
            clean_pcm[idx] = max(-30000, min(30000, clean_pcm[idx] + int(14000 * env * math.sin(2.0 * math.pi * 180.0 * k / sr))))

        qa_clean = mgf.audit_audio_cut_and_patch_artifacts(pcm_samples=clean_pcm, sample_rate=sr, cut_timestamps_s=[2.0])
        self.assertTrue(qa_clean["passed"], qa_clean)
        self.assertEqual(qa_clean["non_zero_crossing_cuts"], [])
        self.assertEqual(qa_clean["noise_floor_jumps"], [])

        gate_clean = cae.audit_12point_forensic_montage_qa(
            compiled,
            frame_luma_diffs=diffs,
            pcm_samples=clean_pcm,
            cut_timestamps_s=[2.0],
            measured_lufs=-14.0,
            measured_dbtp=-1.2,
        )
        self.assertTrue(gate_clean["passed"], gate_clean["failed_checks"])

        # 2. Synthetic non-zero-crossing cut click at t=2.0s (abrupt +0.85 step discontinuity)
        click_pcm = list(clean_pcm)
        cut_i = int(2.0 * sr)
        for j in range(cut_i - 40, cut_i):
            click_pcm[j] = 0
        for j in range(cut_i, cut_i + 40):
            click_pcm[j] = 27800  # abrupt ~0.85 FS step with zero crossing failure
        qa_click = mgf.audit_audio_cut_and_patch_artifacts(pcm_samples=click_pcm, sample_rate=sr, cut_timestamps_s=[2.0])
        self.assertFalse(qa_click["passed"])
        self.assertGreaterEqual(len(qa_click["non_zero_crossing_cuts"]), 1)

        gate_click = cae.audit_12point_forensic_montage_qa(
            compiled,
            frame_luma_diffs=diffs,
            pcm_samples=click_pcm,
            cut_timestamps_s=[2.0],
            measured_lufs=-14.0,
            measured_dbtp=-1.2,
        )
        self.assertFalse(gate_click["passed"])
        blocker_codes = {b["code"] for b in gate_click["motion_craft_audit"]["craft_gate"]["p0_blockers"]}
        self.assertIn("AUDIO_NON_ZERO_CROSSING_CLICK", blocker_codes)
        failed_names = {c["name"] for c in gate_click["failed_checks"]}
        self.assertIn("micro_audio_crossfade_and_room_tone", failed_names)

        # 3. Synthetic > 8 dB quiet-window noise-floor jump at t=2.0s (~ -52 dBFS -> ~ -80 dBFS)
        rng = random.Random(101)
        jump_pcm = [0] * (4 * sr)
        for i in range(2 * sr):
            jump_pcm[i] = int(round((rng.random() * 2.0 - 1.0) * 110))  # ~ -54 dBFS quiet floor
        for i in range(2 * sr, 4 * sr):
            jump_pcm[i] = int(round((rng.random() * 2.0 - 1.0) * 3))    # ~ -85 dBFS digital floor (>30 dB jump!)
        qa_jump = mgf.audit_audio_cut_and_patch_artifacts(pcm_samples=jump_pcm, sample_rate=sr, cut_timestamps_s=[2.0])
        self.assertFalse(qa_jump["passed"])
        self.assertGreaterEqual(len(qa_jump["noise_floor_jumps"]), 1)

        gate_jump = cae.audit_12point_forensic_montage_qa(
            compiled,
            frame_luma_diffs=diffs,
            pcm_samples=jump_pcm,
            cut_timestamps_s=[2.0],
            measured_lufs=-14.0,
            measured_dbtp=-1.2,
        )
        self.assertFalse(gate_jump["passed"])
        jump_codes = {b["code"] for b in gate_jump["motion_craft_audit"]["craft_gate"]["p0_blockers"]}
        self.assertIn("AUDIO_NOISE_FLOOR_JUMP", jump_codes)

    def test_privacy_scan_zero_leaks(self) -> None:
        self_scan = scan_privacy_leaks(Path(__file__).resolve())
        self.assertTrue(self_scan["passed"], self_scan)
        self.assertEqual(self_scan["leak_count"], 0)
        repo_scan = scan_privacy_leaks(REPO_ROOT)
        self.assertTrue(repo_scan["passed"], repo_scan)
        self.assertEqual(repo_scan["leak_count"], 0)


if __name__ == "__main__":
    unittest.main()
