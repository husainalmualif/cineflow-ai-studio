#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Black-box acceptance & regression test suite for `audio-to-video-director`."""

from __future__ import annotations

import ast
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
ENGINE_CLI = SCRIPTS_DIR / "audio_to_video_engine.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

FORBIDDEN_DSP_IMPORTS = frozenset({
    "librosa",
    "numpy",
    "scipy",
    "pydub",
    "PIL",
    "Pillow",
    "soundfile",
    "torchaudio",
    "cv2",
    "matplotlib",
    "pytest",
})

TARGET_GENRES: Tuple[str, ...] = (
    "latmiya_hussainiya",
    "islamic_nasheed",
    "song_vocal",
    "instrumental_music",
    "lecture_khutbah",
    "podcast_dialogue",
    "spoken_word_or_general",
)

VALID_SECTION_LABELS = frozenset({
    "Intro",
    "Verse",
    "Chorus-Mustahall",
    "Climax-Faza'a",
    "Silence Drops",
    "Outro",
})

SYSTEM_FALLBACK_FONTS = frozenset({
    "arial",
    "dejavu",
    "tahoma",
    "segoe ui",
    "liberation sans",
    "times new roman",
})


def _has_ffmpeg_and_ffprobe() -> bool:
    """Return True when both ffmpeg and ffprobe executables are available."""
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def _run_cli(script: Path, *args: str, timeout: int = 180) -> subprocess.CompletedProcess:
    """Execute a Python CLI script with UTF-8 output capture."""
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
        check=False,
    )


def _ffprobe_json(media_path: Path) -> Dict[str, Any]:
    """Run ffprobe on a media file and return parsed stream and format JSON."""
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_streams",
            "-show_format",
            str(media_path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=True,
    )
    return json.loads(proc.stdout)


def _write_wav(path: Path, samples: Sequence[float], sample_rate: int = 48000) -> Path:
    """Write normalized mono float samples [-1.0, 1.0] to 16-bit PCM WAV."""
    clamped = bytearray()
    for val in samples:
        s = max(-1.0, min(1.0, float(val)))
        clamped.extend(struct.pack("<h", int(round(s * 32767.0))))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(clamped))
    return path


def _write_solid_png(path: Path, width: int = 320, height: int = 180, rgb: Tuple[int, int, int] = (24, 48, 72)) -> Path:
    """Create a valid RGB PNG image using pure stdlib zlib + struct."""
    row = bytes([0]) + (bytes(rgb) * width)
    raw = row * height

    def _chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(raw, level=6)
    png_bytes = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    path.write_bytes(png_bytes)
    return path


def _generate_latmiya_rhythmic(duration_s: float = 10.0, sr: int = 48000) -> List[float]:
    """85 Hz chest-latm pulses (100 BPM) + 440 Hz vocal lament."""
    n = int(round(duration_s * sr))
    beat_period = 60.0 / 100.0
    out: List[float] = []
    for i in range(n):
        t = i / sr
        t_beat = t % beat_period
        chest = 0.56 * math.exp(-t_beat / 0.085) * math.sin(2.0 * math.pi * 85.0 * t_beat)
        syllable_env = 0.55 + 0.45 * math.sin(2.0 * math.pi * 4.5 * t)
        vibrato = 1.0 + 0.015 * math.sin(2.0 * math.pi * 5.0 * t)
        vocal = 0.34 * syllable_env * math.sin(2.0 * math.pi * 440.0 * vibrato * t)
        out.append(chest + vocal)
    return out


def _generate_latmiya_nai_rubato(duration_s: float = 10.0, sr: int = 48000) -> List[float]:
    """0-BPM Nai vocal lament: irregular non-periodic melismatic vocal hold, minimal silence."""
    n = int(round(duration_s * sr))
    out: List[float] = []
    phase = 0.0
    for i in range(n):
        t = i / sr
        # Irrational/non-periodic slow phrase contour (no beat period in 48-190 BPM)
        swell = 0.84 + 0.12 * math.sin(2.0 * math.pi * 0.17 * t) + 0.04 * math.sin(2.0 * math.pi * 0.29 * t)
        inst_freq = 440.0 + 38.0 * math.sin(2.0 * math.pi * 0.23 * t) + 18.0 * math.sin(2.0 * math.pi * 0.41 * t)
        phase += 2.0 * math.pi * inst_freq / sr
        sig = 0.46 * swell * (0.82 * math.sin(phase) + 0.18 * math.sin(2.0 * phase))
        out.append(sig)
    return out


def _generate_islamic_nasheed(duration_s: float = 10.0, sr: int = 48000) -> List[float]:
    """140 Hz Daf pulses (92 BPM) + 520 Hz syllable-modulated vocal."""
    n = int(round(duration_s * sr))
    beat_period = 60.0 / 92.0
    out: List[float] = []
    for i in range(n):
        t = i / sr
        t_beat = t % beat_period
        daf_body = 0.34 * math.exp(-t_beat / 0.075) * math.sin(2.0 * math.pi * 140.0 * t_beat)
        daf_sub = 0.14 * math.exp(-t_beat / 0.055) * math.sin(2.0 * math.pi * 95.0 * t_beat)
        daf_rim = 0.15 * math.exp(-t_beat / 0.015) * math.sin(2.0 * math.pi * 5400.0 * t_beat)
        syllable_env = 0.5 * (1.0 - math.cos(2.0 * math.pi * 6.0 * t))
        vocal = 0.44 * syllable_env * math.sin(2.0 * math.pi * 520.0 * t)
        out.append(daf_body + daf_sub + daf_rim + vocal)
    return out


def _generate_song_vocal(duration_s: float = 10.0, sr: int = 48000) -> List[float]:
    """70 Hz kick + 6500 Hz hi-hat/snare (124 BPM) + 600 Hz syllable-modulated vocal."""
    n = int(round(duration_s * sr))
    beat_period = 60.0 / 124.0
    eighth_period = beat_period * 0.5
    out: List[float] = []
    for i in range(n):
        t = i / sr
        t_beat = t % beat_period
        t_eighth = t % eighth_period
        kick = 0.36 * math.exp(-t_beat / 0.07) * math.sin(2.0 * math.pi * 70.0 * t_beat)
        hat = 0.36 * math.exp(-t_eighth / 0.022) * math.sin(2.0 * math.pi * 6500.0 * t_eighth)
        syllable_env = 0.5 * (1.0 - math.cos(2.0 * math.pi * 6.0 * t))
        vocal = 0.42 * syllable_env * math.sin(2.0 * math.pi * 600.0 * t)
        out.append(kick + hat + vocal)
    return out


def _generate_instrumental_music(duration_s: float = 10.0, sr: int = 48000) -> List[float]:
    """90 Hz bass + 1100 Hz steady melodic synth + 6000 Hz hats (120 BPM)."""
    n = int(round(duration_s * sr))
    beat_period = 60.0 / 120.0
    eighth_period = beat_period * 0.5
    out: List[float] = []
    for i in range(n):
        t = i / sr
        t_beat = t % beat_period
        t_eighth = t % eighth_period
        bass = 0.34 * math.exp(-t_beat / 0.12) * math.sin(2.0 * math.pi * 90.0 * t_beat)
        hat = 0.42 * math.exp(-t_eighth / 0.032) * math.sin(2.0 * math.pi * 6000.0 * t_eighth)
        note_hz = 1100.0 if int(t / 2.0) % 2 == 0 else 1320.0
        synth = 0.24 * (
            0.75 * math.sin(2.0 * math.pi * note_hz * t)
            + 0.25 * math.sin(2.0 * math.pi * 2.0 * note_hz * t)
        )
        out.append(bass + hat + synth)
    return out


def _generate_lecture_khutbah(duration_s: float = 10.5, sr: int = 48000, amplitude: float = 0.14) -> List[float]:
    """0-BPM 6 Hz AM single-register speech with 2.8s islands and 0.5s breath pauses."""
    n = int(round(duration_s * sr))
    cycle = 3.3  # 2.8s active + 0.5s pause
    out: List[float] = []
    for i in range(n):
        t = i / sr
        pos = t % cycle
        if pos >= 2.8:
            out.append(0.0)
            continue
        env = 0.5 * (1.0 - math.cos(2.0 * math.pi * 6.0 * t))
        sig = amplitude * env * (
            0.80 * math.sin(2.0 * math.pi * 550.0 * t)
            + 0.20 * math.sin(2.0 * math.pi * 1100.0 * t)
        )
        out.append(sig)
    return out


def _generate_podcast_dialogue(duration_s: float = 11.6, sr: int = 48000) -> List[float]:
    """0-BPM 6 Hz AM alternating-register speaker turns every 1.2s with 0.45s pauses."""
    n = int(round(duration_s * sr))
    turn_cycle = 1.65  # 1.2s speech + 0.45s pause
    out: List[float] = []
    for i in range(n):
        t = i / sr
        turn_idx = int(t / turn_cycle)
        pos = t % turn_cycle
        if pos >= 1.2:
            out.append(0.0)
            continue
        env = 0.5 * (1.0 - math.cos(2.0 * math.pi * 6.0 * t))
        if turn_idx % 2 == 0:
            sig = 0.46 * env * math.sin(2.0 * math.pi * 450.0 * t)
        else:
            sig = 0.20 * env * (
                0.65 * math.sin(2.0 * math.pi * 1850.0 * t)
                + 0.35 * math.sin(2.0 * math.pi * 4200.0 * t)
            )
        out.append(sig)
    return out


def _generate_spoken_word_sparse(duration_s: float = 11.1, sr: int = 48000) -> List[float]:
    """0-BPM sparse dramatic speech (1.0s phrases with 0.85s silence pauses)."""
    n = int(round(duration_s * sr))
    cycle = 1.85
    out: List[float] = []
    for i in range(n):
        t = i / sr
        pos = t % cycle
        if pos >= 1.0:
            out.append(0.0)
            continue
        env = 0.5 * (1.0 - math.cos(2.0 * math.pi * 5.5 * t))
        out.append(0.36 * env * math.sin(2.0 * math.pi * 520.0 * t))
    return out


def _assert_finite_json(obj: Any) -> None:
    """Assert structure serializes cleanly without NaN or Inf values."""
    encoded = json.dumps(obj, allow_nan=False)
    self_check = json.loads(encoded)
    for fval in _walk_floats(self_check):
        assert math.isfinite(fval)


def _walk_floats(obj: Any) -> Iterable[float]:
    """Yield every float inside nested dicts/lists."""
    if isinstance(obj, float):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_floats(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_floats(item)


class TestPureStdlibAndCompliance(unittest.TestCase):
    """Requirement 1: Pure stdlib Python 3.9+ compliance and import hygiene."""

    def test_zero_third_party_dsp_imports_and_py39_syntax(self) -> None:
        """All scripts and tests use pure stdlib + Python 3.9-compatible AST."""
        py_files = sorted((SKILL_ROOT / "scripts").glob("*.py")) + sorted((SKILL_ROOT / "tests").glob("*.py"))
        self.assertGreaterEqual(len(py_files), 5)

        for py_path in py_files:
            src = py_path.read_text(encoding="utf-8")
            tree = ast.parse(src, filename=str(py_path))
            self.assertIn("from __future__ import annotations", src, f"{py_path.name} missing future annotations")

            for node in ast.walk(tree):
                if hasattr(ast, "Match") and isinstance(node, getattr(ast, "Match")):
                    self.fail(f"{py_path.name} uses Python 3.10+ match/case syntax")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top_pkg = alias.name.split(".")[0]
                        self.assertNotIn(
                            top_pkg,
                            FORBIDDEN_DSP_IMPORTS,
                            f"{py_path.name} imports forbidden third-party package {top_pkg!r}",
                        )
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        top_pkg = node.module.split(".")[0]
                        self.assertNotIn(
                            top_pkg,
                            FORBIDDEN_DSP_IMPORTS,
                            f"{py_path.name} imports from forbidden package {top_pkg!r}",
                        )
                    if py_path.parent.name == "scripts" and node.level > 0:
                        self.fail(f"{py_path.name} uses relative import (level={node.level}); sibling imports required")

    def test_skill_artifacts_exist_and_no_local_user_paths(self) -> None:
        """Required files exist and pass privacy leak scan with leak_count == 0."""
        self.assertTrue((SKILL_ROOT / "SKILL.template.md").is_file() or (SKILL_ROOT / "SKILL.md").is_file())
        self.assertTrue((SKILL_ROOT / "references" / "audio-study-and-genre-playbook.md").is_file())
        self.assertTrue((SKILL_ROOT / "templates" / "genre_presets.json").is_file())
        presets = json.loads((SKILL_ROOT / "templates" / "genre_presets.json").read_text(encoding="utf-8"))
        self.assertIsInstance(presets, dict)
        for genre in TARGET_GENRES:
            self.assertIn(genre, json.dumps(presets), f"genre_presets.json missing {genre}")

        repo_scripts = SKILL_ROOT.parent.parent / "scripts"
        if (repo_scripts / "typography_engine.py").is_file():
            if str(repo_scripts) not in sys.path:
                sys.path.insert(0, str(repo_scripts))
            import typography_engine  # pylint: disable=import-outside-toplevel

            leak_res = typography_engine.scan_privacy_leaks(SKILL_ROOT)
            self.assertTrue(leak_res["passed"], f"Privacy leaks found: {leak_res['findings']}")
            self.assertEqual(leak_res["leak_count"], 0, f"Expected 0 leaks: {leak_res['findings']}")
        else:
            user_path_re = re.compile(
                r"(?:[A-Za-z]:[/\\]+Users[/\\]+|/Users/|/home/)(?!(?:<|YOUR_|USERNAME\b))[A-Za-z0-9._-]+",
                re.IGNORECASE,
            )
            for p in SKILL_ROOT.rglob("*"):
                if p.is_file() and p.suffix.lower() in {".py", ".md", ".json"}:
                    self.assertIsNone(user_path_re.search(p.read_text(encoding="utf-8")), f"Leak in {p}")


class TestAudioStudyAndGenreFixtures(unittest.TestCase):
    """Requirements R1 & R2: Deterministic 7-genre study, classification, and multi-format decode."""

    def setUp(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe are required for audio study tests")
        import audio_study  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.genre_director = genre_director

    def test_all_seven_genres_classified_from_synthetic_audio(self) -> None:
        """Each synthetic genre fixture studies and classifies accurately."""
        fixtures: List[Tuple[str, List[float], bool]] = [
            ("latmiya_hussainiya", _generate_latmiya_rhythmic(), False),
            ("islamic_nasheed", _generate_islamic_nasheed(), False),
            ("song_vocal", _generate_song_vocal(), False),
            ("instrumental_music", _generate_instrumental_music(), False),
            ("lecture_khutbah", _generate_lecture_khutbah(), True),
            ("podcast_dialogue", _generate_podcast_dialogue(), True),
            ("spoken_word_or_general", _generate_spoken_word_sparse(), True),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for expected_genre, samples, expect_rubato in fixtures:
                with self.subTest(genre=expected_genre):
                    wav_path = _write_wav(tmp / f"{expected_genre}.wav", samples)
                    report = self.audio_study.study_audio_file(str(wav_path))
                    _assert_finite_json(report)

                    self.assertEqual(report["source"]["sample_rate_hz"], 48000)
                    self.assertGreater(report["source"]["duration_s"], 9.0)
                    self.assertEqual(report["rhythm"]["is_rubato"], expect_rubato)
                    if not expect_rubato:
                        self.assertGreaterEqual(report["rhythm"]["bpm"], 48.0)
                        self.assertLessEqual(report["rhythm"]["bpm"], 190.0)
                        self.assertGreater(len(report["rhythm"]["beats_s"]), 4)
                    else:
                        self.assertEqual(report["rhythm"]["bpm"], 0.0)

                    self.assertGreaterEqual(len(report["sections"]), 1)
                    for sec in report["sections"]:
                        self.assertIn(sec["label"], VALID_SECTION_LABELS)

                    clf = self.genre_director.classify_audio_genre(report)
                    self.assertEqual(
                        clf["genre"],
                        expected_genre,
                        f"Expected {expected_genre}, got {clf['genre']} (scores={clf.get('scores')})",
                    )

                    if expected_genre == "instrumental_music":
                        self.assertLess(report["sub_bands"]["vocal_300_3400_hz"]["modulation_index"], 0.25)
                    if expected_genre == "podcast_dialogue":
                        self.assertGreaterEqual(report["speech_analysis"]["turn_switch_density"], 0.18)

    def test_latmiya_zero_bpm_nai_and_reverence_lock(self) -> None:
        """0-BPM Nai lament classifies as latmiya_hussainiya and enforces reverence lock."""
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_path = _write_wav(Path(tmpdir) / "nai_lament.wav", _generate_latmiya_nai_rubato())
            report = self.audio_study.study_audio_file(str(wav_path))
            self.assertTrue(report["rhythm"]["is_rubato"])
            self.assertEqual(report["rhythm"]["bpm"], 0.0)

            clf = self.genre_director.classify_audio_genre(report)
            self.assertEqual(clf["genre"], "latmiya_hussainiya", f"Nai got {clf}")

            for fmt in ("16:9", "9:16"):
                plan = self.genre_director.direct_montage_plan(report, clf, fmt=fmt)
                vis_dir = plan["visual_directives"]
                self.assertTrue(vis_dir["respectful_reverence_lock"])
                self.assertFalse(vis_dir["allow_instrument_imagery"])
                plan_text = json.dumps(plan).lower()
                for forbidden_tok in ("disco", "party", "guitar", "dj turntable", "sax"):
                    self.assertNotIn(forbidden_tok, plan_text)

    def test_multi_format_decode_wav_mp3_m4a_flac_mp4(self) -> None:
        """Audio study decodes .wav, .mp3, .m4a, .flac, and .mp4 (audio-bearing) cleanly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_path = _write_wav(tmp / "base.wav", _generate_song_vocal(duration_s=5.0))
            targets: List[Tuple[str, Path, List[str]]] = [
                ("wav", wav_path, []),
                ("mp3", tmp / "base.mp3", ["-c:a", "libmp3lame", "-b:a", "128k"]),
                ("m4a", tmp / "base.m4a", ["-c:a", "aac", "-b:a", "128k"]),
                ("flac", tmp / "base.flac", ["-c:a", "flac"]),
            ]
            for ext, out_p, codec_args in targets[1:]:
                proc = subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-i", str(wav_path), *codec_args, str(out_p)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                if proc.returncode != 0:
                    self.skipTest(f"ffmpeg encoder unavailable for {ext}: {proc.stderr}")

            mp4_path = tmp / "with_audio.mp4"
            proc_mp4 = subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=black:s=320x240:r=30:d=5.0",
                    "-i",
                    str(wav_path),
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-shortest",
                    str(mp4_path),
                ],
                capture_output=True,
                text=True,
                timeout=30,
                check=True,
            )
            self.assertEqual(proc_mp4.returncode, 0)
            targets.append(("mp4", mp4_path, []))

            for fmt_label, media_p, _ in targets:
                with self.subTest(container=fmt_label):
                    report = self.audio_study.study_audio_file(str(media_p))
                    self.assertEqual(report["source"]["sample_rate_hz"], 48000)
                    self.assertAlmostEqual(report["source"]["duration_s"], 5.0, delta=0.25)

    def test_spoken_word_fallback_and_genre_override(self) -> None:
        """Low-score or silent report falls back to spoken_word_or_general; explicit hint overrides."""
        silent_samples = [0.0] * (48000 * 4)
        report = self.audio_study.analyze_pcm_samples(silent_samples, sample_rate=48000)
        clf = self.genre_director.classify_audio_genre(report, genre_hint="auto")
        self.assertEqual(clf["genre"], "spoken_word_or_general")

        override = self.genre_director.classify_audio_genre(report, genre_hint="islamic_nasheed")
        self.assertEqual(override["genre"], "islamic_nasheed")
        self.assertEqual(override["confidence"], 1.0)
        self.assertEqual(override["classification_source"], "user_override")

    def test_instrumental_selects_design_school_and_long_audio_downsamples(self) -> None:
        """Instrumental plan integrates 50 Design Schools; >180s timeline_series downsamples <= 3000 pts."""
        samples_185s = _generate_instrumental_music(duration_s=185.0)
        report = self.audio_study.analyze_pcm_samples(samples_185s, sample_rate=48000)
        self.assertLessEqual(len(report["timeline_series"]["times_s"]), 3000)
        self.assertGreater(len(report["timeline_series"]["times_s"]), 100)

        clf = self.genre_director.classify_audio_genre(report)
        self.assertEqual(clf["genre"], "instrumental_music")
        plan = self.genre_director.direct_montage_plan(report, clf, fmt="16:9")
        self.assertIn("design_school", plan)
        self.assertIn("id", plan["design_school"])


class TestAdversarialAndBoundaryCases(unittest.TestCase):
    """Adversarial inputs, edge durations, silence finite JSON, transcripts, and BiDi wrapping."""

    def setUp(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe are required")
        import audio_study  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.genre_director = genre_director

    def test_mp4_with_zero_audio_streams_raises_value_error(self) -> None:
        """Silent video-only .mp4 raises a descriptive ValueError before decoding."""
        with tempfile.TemporaryDirectory() as tmpdir:
            no_audio_mp4 = Path(tmpdir) / "video_only.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=navy:s=320x240:r=30:d=2.0",
                    "-an",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(no_audio_mp4),
                ],
                capture_output=True,
                timeout=30,
                check=True,
            )
            with self.assertRaises(ValueError):
                self.audio_study.study_audio_file(str(no_audio_mp4))

    def test_missing_or_zero_byte_file_raises_value_error(self) -> None:
        """Missing or 0-byte audio files fail fast with ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_wav = Path(tmpdir) / "empty.wav"
            empty_wav.write_bytes(b"")
            with self.assertRaises(ValueError):
                self.audio_study.study_audio_file(str(empty_wav))
            with self.assertRaises(ValueError):
                self.audio_study.study_audio_file(str(Path(tmpdir) / "missing.wav"))

    def test_short_audio_under_1_5s_safe_rubato_and_single_intro(self) -> None:
        """Sub-1.5s audio returns safe is_rubato=True, bpm=0.0, single Intro section."""
        with tempfile.TemporaryDirectory() as tmpdir:
            short_wav = _write_wav(Path(tmpdir) / "short.wav", _generate_song_vocal(duration_s=0.6))
            report = self.audio_study.study_audio_file(str(short_wav))
            _assert_finite_json(report)
            self.assertTrue(report["rhythm"]["is_rubato"])
            self.assertEqual(report["rhythm"]["bpm"], 0.0)
            self.assertEqual(report["rhythm"]["tempo_confidence"], 0.0)
            self.assertEqual(len(report["sections"]), 1)
            self.assertEqual(report["sections"][0]["label"], "Intro")

    def test_pure_silence_finite_json_and_is_silent(self) -> None:
        """Pure silence marks loudness.is_silent=True and emits strictly finite JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            silent_wav = _write_wav(Path(tmpdir) / "silence.wav", [0.0] * (48000 * 4))
            report = self.audio_study.study_audio_file(str(silent_wav))
            _assert_finite_json(report)
            self.assertTrue(report["loudness"]["is_silent"])
            for fval in _walk_floats(report):
                self.assertTrue(math.isfinite(fval))

    def test_transcript_ingestion_srt_lrc_txt_bom_crlf_html_multits(self) -> None:
        """Transcript parser handles UTF-8 BOM, CRLF, HTML tags, multi-timestamp LRC, and TXT."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_path = _write_wav(tmp / "voice.wav", _generate_lecture_khutbah(duration_s=10.5))

            srt_content = (
                "\ufeff1\r\n00:00:00,200 --> 00:00:02,600\r\n<i>الوعي يبدأ</i> بالسؤال\r\n\r\n"
                "2\r\n00:00:03,400 --> 00:00:06,000\r\n<font color=\"#fff\">الخطوة الثانية</font> واضحة\r\n"
            )
            srt_p = tmp / "sub.srt"
            srt_p.write_bytes(srt_content.encode("utf-8"))
            rep_srt = self.audio_study.study_audio_file(str(wav_path), transcript_path=str(srt_p))
            self.assertEqual(rep_srt["transcript"]["source_type"], "srt")
            self.assertEqual(len(rep_srt["transcript"]["cues"]), 2)
            self.assertNotIn("<i>", rep_srt["transcript"]["cues"][0]["text"])
            self.assertNotIn("<font", rep_srt["transcript"]["cues"][1]["text"])

            lrc_content = (
                "\ufeff[ti:Sample Title]\r\n[ar:Artist]\r\n[al:Album]\r\n[by:Author]\r\n[offset:0]\r\n"
                "[00:01.00][00:05.00]<b>لازمة</b> مكررة\r\n"
                "[00:08.00]خاتمة\r\n"
            )
            lrc_p = tmp / "lyrics.lrc"
            lrc_p.write_bytes(lrc_content.encode("utf-8"))
            rep_lrc = self.audio_study.study_audio_file(str(wav_path), transcript_path=str(lrc_p))
            self.assertEqual(rep_lrc["transcript"]["source_type"], "lrc")
            cues = rep_lrc["transcript"]["cues"]
            self.assertEqual(len(cues), 3)
            self.assertAlmostEqual(cues[0]["start_s"], 1.0, delta=0.05)
            self.assertAlmostEqual(cues[1]["start_s"], 5.0, delta=0.05)
            self.assertAlmostEqual(cues[2]["start_s"], 8.0, delta=0.05)
            for cue in cues:
                self.assertNotIn("Sample Title", cue["text"])
                self.assertNotIn("<b>", cue["text"])

            txt_p = tmp / "notes.txt"
            txt_p.write_bytes("\ufeffالفقرة الأولى للتوضيح\r\nالفقرة الثانية للنتيجة\r\n".encode("utf-8"))
            rep_txt = self.audio_study.study_audio_file(str(wav_path), transcript_path=str(txt_p))
            self.assertEqual(rep_txt["transcript"]["source_type"], "txt")
            self.assertGreaterEqual(len(rep_txt["transcript"]["cues"]), 2)

    def test_long_latin_wrapping_and_arabic_rtl_bidi_markers(self) -> None:
        """Long unbreakable Latin/numeric strings wrap without crashing; Arabic includes BiDi markers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_path = _write_wav(tmp / "speech.wav", _generate_lecture_khutbah(duration_s=8.0))
            srt_p = tmp / "mixed.srt"
            srt_p.write_text(
                "1\n00:00:00,200 --> 00:00:03,500\n"
                "نتيجة التجربة 98.5% عبر https://example.org/superlongunbreakableidentifierstring1234567890 — واضح\n",
                encoding="utf-8",
            )
            report = self.audio_study.study_audio_file(str(wav_path), transcript_path=str(srt_p))
            clf = self.genre_director.classify_audio_genre(report, genre_hint="lecture_khutbah")
            plan = self.genre_director.direct_montage_plan(report, clf, fmt="9:16")

            ass_p = tmp / "out.ass"
            self.genre_director.build_director_ass_and_srt(plan, ass_out=str(ass_p))
            ass_text = ass_p.read_text(encoding="utf-8")
            self.assertIn("\u202B", ass_text)
            self.assertIn("\u2066", ass_text)
            self.assertNotIn("—", ass_text)


class TestEndToEndRenderingGatesAndCLI(unittest.TestCase):
    """Requirements R3 & R4: 0-credit, Track A, lecture linear gain, GATE 1B/2 locks, and CLI."""

    def setUp(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe are required for render & audit tests")

    def _assert_rendered_mp4_valid(
        self,
        mp4_path: Path,
        source_dur_s: float,
        expected_w: int,
        expected_h: int,
    ) -> None:
        probe = _ffprobe_json(mp4_path)
        streams = probe.get("streams", [])
        v_streams = [s for s in streams if s.get("codec_type") == "video"]
        a_streams = [s for s in streams if s.get("codec_type") == "audio"]
        self.assertEqual(len(v_streams), 1, f"Expected 1 video stream in {mp4_path}")
        self.assertEqual(len(a_streams), 1, f"Expected 1 audio stream in {mp4_path}")

        vs = v_streams[0]
        as_ = a_streams[0]
        self.assertEqual(vs.get("codec_name"), "h264")
        self.assertEqual(vs.get("pix_fmt"), "yuv420p")
        self.assertEqual(int(vs.get("width", 0)), expected_w)
        self.assertEqual(int(vs.get("height", 0)), expected_h)
        self.assertEqual(as_.get("codec_name"), "aac")
        self.assertEqual(int(as_.get("sample_rate", 0)), 48000)

        v_dur = float(vs.get("duration") or probe["format"]["duration"])
        a_dur = float(as_.get("duration") or probe["format"]["duration"])
        self.assertLessEqual(abs(v_dur - source_dur_s), 0.1, f"Video duration {v_dur} != source {source_dur_s}")
        self.assertLessEqual(abs(a_dur - source_dur_s), 0.1, f"Audio duration {a_dur} != source {source_dur_s}")

    def test_e2e_zero_credit_render_16_9_and_9_16_with_rtl_captions(self) -> None:
        """Render 16:9 and 9:16 MP4s at 0 credits with SRT captions, verifying fonts and durations."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "nasheed.wav", _generate_islamic_nasheed(duration_s=5.0))
            srt_p = tmp / "verses.srt"
            srt_p.write_text(
                "1\n00:00:00,200 --> 00:00:02,400\nنور الهداية في القلوب\n\n"
                "2\n00:00:02,600 --> 00:00:04,800\nذكرٌ يضيء الدروب 2026\n",
                encoding="utf-8",
            )
            out_dir = tmp / "out"
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "islamic_nasheed",
                "--transcript",
                str(srt_p),
                "--formats",
                "16:9",
                "9:16",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res.returncode, 0, f"render failed:\n{res.stderr}\n{res.stdout}")
            payload = json.loads(res.stdout)
            self.assertEqual(payload["credits_spent"], 0)

            renders = payload["renders"]
            self.assertIn("16:9", renders)
            self.assertIn("9:16", renders)

            for fmt, (w, h) in (("16:9", (1920, 1080)), ("9:16", (1080, 1920))):
                r_info = renders[fmt]
                mp4_p = Path(r_info["mp4_path"])
                self.assertTrue(mp4_p.is_file())
                self._assert_rendered_mp4_valid(mp4_p, 5.0, w, h)

                audit = r_info["audit"]
                self.assertTrue(audit["passed"], f"{fmt} audit failed: {audit}")
                fontselect_log = json.dumps(audit.get("fontselect", {})).lower()
                for bad_font in SYSTEM_FALLBACK_FONTS:
                    self.assertNotIn(bad_font, fontselect_log, f"System font fallback detected: {bad_font}")

    def test_e2e_instrumental_zero_word_skips_fontselect(self) -> None:
        """Zero-word instrumental render completes and records skipped_no_text_events."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "inst.wav", _generate_instrumental_music(duration_s=4.5))
            out_dir = tmp / "out"
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "instrumental_music",
                "--formats",
                "16:9",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res.returncode, 0, f"instrumental render failed: {res.stderr}")
            payload = json.loads(res.stdout)
            self.assertEqual(payload["credits_spent"], 0)
            audit = payload["renders"]["16:9"]["audit"]
            self.assertTrue(audit["passed"])
            self.assertEqual(audit.get("fontselect_checked"), "skipped_no_text_events")

    def test_e2e_track_a_local_still_and_short_video_loop(self) -> None:
        """Track A combines a synthetic .png still (-loop 1) and short 1.5s .mp4 (-stream_loop -1)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "song.wav", _generate_song_vocal(duration_s=6.0))
            png_p = _write_solid_png(tmp / "still.png", width=640, height=360, rgb=(30, 80, 120))
            short_clip = tmp / "clip_1_5s.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc=size=640x360:rate=30:duration=1.5",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(short_clip),
                ],
                capture_output=True,
                timeout=30,
                check=True,
            )

            out_dir = tmp / "track_a_out"
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "song_vocal",
                "--media-clips",
                str(png_p),
                str(short_clip),
                "--formats",
                "9:16",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res.returncode, 0, f"Track A render failed:\n{res.stderr}\n{res.stdout}")
            payload = json.loads(res.stdout)
            self.assertEqual(payload["credits_spent"], 0)
            mp4_p = Path(payload["renders"]["9:16"]["mp4_path"])
            self.assertTrue(mp4_p.is_file())
            self._assert_rendered_mp4_valid(mp4_p, 6.0, 1080, 1920)

    def test_lecture_linear_voice_gain_vs_preserve_raw_gain(self) -> None:
        """Lecture normalization uses strictly linear gain (zero compression); --preserve-raw-gain keeps raw level."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "khutbah.wav", _generate_lecture_khutbah(duration_s=6.6, amplitude=0.10))

            res_norm = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "lecture_khutbah",
                "--formats",
                "16:9",
                "--out-dir",
                str(tmp / "norm"),
            )
            self.assertEqual(res_norm.returncode, 0, res_norm.stderr)
            p_norm = json.loads(res_norm.stdout)
            r_norm = p_norm["renders"]["16:9"]
            self.assertFalse(r_norm["audio_spine"].get("dynamic_compression_applied", False))
            self.assertGreater(r_norm["audio_spine"].get("linear_gain_db", 0.0), 0.5)

            res_raw = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "lecture_khutbah",
                "--preserve-raw-gain",
                "--formats",
                "16:9",
                "--out-dir",
                str(tmp / "raw"),
            )
            self.assertEqual(res_raw.returncode, 0, res_raw.stderr)
            p_raw = json.loads(res_raw.stdout)
            r_raw = p_raw["renders"]["16:9"]
            self.assertAlmostEqual(r_raw["audio_spine"].get("linear_gain_db", 0.0), 0.0, delta=0.05)

    def test_gate1b_and_gate2_enforcement_on_render_and_estimate(self) -> None:
        """Paid AI clips block without GATE 2 approval, fail on bad GATE 1B prompt, and spend 0 credits."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "sample.wav", _generate_song_vocal(duration_s=5.0))

            # 1. estimate-gate2 always spends 0 credits
            est_res = _run_cli(
                ENGINE_CLI,
                "estimate-gate2",
                str(wav_p),
                "--ai-clips",
                "2",
                "--resolution",
                "720p",
            )
            self.assertEqual(est_res.returncode, 0, est_res.stderr)
            est_json = json.loads(est_res.stdout)
            self.assertEqual(est_json["credits_spent"], 0)
            self.assertGreater(est_json["estimated_credits"], 0)
            self.assertEqual(est_json["gate_status"], "BLOCKED_PENDING_GATE_2_APPROVAL")

            # 2. render --ai-clips 2 without --gate-2-approved must block with non-zero exit & 0 credits spent
            blocked = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--ai-clips",
                "2",
                "--out-dir",
                str(tmp / "blocked_out"),
            )
            self.assertNotEqual(blocked.returncode, 0)
            blocked_json = json.loads(blocked.stdout)
            self.assertEqual(blocked_json["credits_spent"], 0)
            self.assertEqual(blocked_json["gate_status"], "BLOCKED_PENDING_GATE_2_APPROVAL")

            # 3. Passing --gate-2-approved with an invalid GATE 1B prompt must fail GATE 1B!
            bad_prompt_res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--ai-clips",
                "2",
                "--gate-2-approved",
                "--ai-prompt",
                "locked tripod camera filming a huge giant city with static camera panning fast",
                "--out-dir",
                str(tmp / "bad_prompt_out"),
            )
            self.assertNotEqual(bad_prompt_res.returncode, 0)
            bad_json = json.loads(bad_prompt_res.stdout)
            self.assertEqual(bad_json["credits_spent"], 0)
            self.assertEqual(bad_json["gate_status"], "BLOCKED_GATE_1B_FAILED")

    def test_gate1b_valid_false_and_latmiya_reverence_lock_prompt_block(self) -> None:
        """Mocked valid=False (no 'passed' key) and Latmiya instrument prompts both block at GATE 1B."""
        import audio_study  # pylint: disable=import-outside-toplevel
        import audio_to_video_engine  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            song_wav = _write_wav(tmp / "song.wav", _generate_song_vocal(duration_s=5.0))
            study_rep = audio_study.study_audio_file(str(song_wav))
            clf = genre_director.classify_audio_genre(study_rep, genre_hint="song_vocal")
            plan = genre_director.direct_montage_plan(study_rep, clf, fmt="9:16")

            fake_fail = {"valid": False, "issues": ["test_failure"]}
            with mock.patch.object(genre_director, "audit_generative_shot_feasibility", return_value=fake_fail):
                est = genre_director.estimate_gate2_ai_clips(
                    plan,
                    ai_clips=2,
                    resolution="720p",
                    gate_1b_approved=True,
                    gate_2_approved=True,
                )
                self.assertEqual(est["gate_status"], "BLOCKED_GATE_1B_FAILED")
                self.assertFalse(est["allowed"])
                self.assertEqual(est["credits_spent"], 0)

                blocked_render = audio_to_video_engine.run_render(
                    song_wav,
                    genre="song_vocal",
                    ai_clips=2,
                    resolution="720p",
                    gate_1b_approved=True,
                    gate_2_approved=True,
                    out_dir=tmp / "mock_blocked_out",
                )
                self.assertEqual(blocked_render["status"], "blocked")
                self.assertEqual(blocked_render["gate_status"], "BLOCKED_GATE_1B_FAILED")
                self.assertEqual(blocked_render["credits_spent"], 0)

            lat_wav = _write_wav(tmp / "latmiya.wav", _generate_latmiya_rhythmic(duration_s=5.0))
            rev_res = _run_cli(
                ENGINE_CLI,
                "render",
                str(lat_wav),
                "--genre",
                "latmiya_hussainiya",
                "--ai-clips",
                "2",
                "--gate-1b-approved",
                "--gate-2-approved",
                "--ai-prompt",
                "Medium wide shot of an electric guitar stage in balanced studio lighting",
                "--out-dir",
                str(tmp / "lat_rev_blocked"),
            )
            self.assertNotEqual(rev_res.returncode, 0)
            rev_json = json.loads(rev_res.stdout)
            self.assertEqual(rev_json["credits_spent"], 0)
            self.assertEqual(rev_json["gate_status"], "BLOCKED_GATE_1B_FAILED")

    def test_single_quote_and_bracket_path_escaping_regression(self) -> None:
        """9:16 render and audit succeed cleanly when paths contain single quotes and brackets."""
        with tempfile.TemporaryDirectory() as tmpdir:
            special_dir = Path(tmpdir) / "dir with 'quote' and [brackets]"
            special_dir.mkdir(parents=True, exist_ok=True)
            wav_p = _write_wav(special_dir / "track's [sample].wav", _generate_islamic_nasheed(duration_s=4.2))
            srt_p = special_dir / "sub's [ar].srt"
            srt_p.write_text(
                "1\n00:00:00,200 --> 00:00:03,800\nنور الهداية 2026\n",
                encoding="utf-8",
            )
            out_dir = special_dir / "out '9x16' [test]"
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "islamic_nasheed",
                "--transcript",
                str(srt_p),
                "--formats",
                "9:16",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res.returncode, 0, f"Special-path render failed:\n{res.stderr}\n{res.stdout}")
            payload = json.loads(res.stdout)
            self.assertTrue(payload["all_audits_passed"], payload)
            self.assertEqual(payload["credits_spent"], 0)
            mp4_p = Path(payload["renders"]["9:16"]["mp4_path"])
            self.assertTrue(mp4_p.is_file())
            self._assert_rendered_mp4_valid(mp4_p, 4.2, 1080, 1920)

    def test_cli_study_plan_and_audit_smoke(self) -> None:
        """Smoke check CLI study, plan, and audit subcommands."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "smoke.wav", _generate_latmiya_rhythmic(duration_s=5.0))
            study_out = tmp / "study.json"
            plan_out = tmp / "plan.json"
            render_dir = tmp / "render"
            audit_out = tmp / "audit.json"

            s_res = _run_cli(ENGINE_CLI, "study", str(wav_p), "--out", str(study_out))
            self.assertEqual(s_res.returncode, 0, s_res.stderr)
            self.assertTrue(study_out.is_file())

            p_res = _run_cli(ENGINE_CLI, "plan", str(wav_p), "--formats", "16:9", "9:16", "--out", str(plan_out))
            self.assertEqual(p_res.returncode, 0, p_res.stderr)
            self.assertTrue(plan_out.is_file())

            r_res = _run_cli(ENGINE_CLI, "render", str(wav_p), "--formats", "16:9", "--out-dir", str(render_dir))
            self.assertEqual(r_res.returncode, 0, r_res.stderr)
            mp4_p = json.loads(r_res.stdout)["renders"]["16:9"]["mp4_path"]

            a_res = _run_cli(ENGINE_CLI, "audit", str(mp4_p), "--source-audio", str(wav_p), "--out", str(audit_out))
            self.assertEqual(a_res.returncode, 0, a_res.stderr)
            self.assertTrue(audit_out.is_file())
            self.assertTrue(json.loads(audit_out.read_text(encoding="utf-8"))["passed"])


def _has_sfnt_table(font_path: Path, tag_name: str) -> bool:
    """Return True when an SFNT TTF/OTF binary contains the given 4-byte table tag."""
    data = font_path.read_bytes()
    if len(data) < 12:
        return False
    _, num_tables = struct.unpack(">IH", data[:6])
    for idx in range(num_tables):
        off = 12 + idx * 16
        if off + 16 > len(data):
            break
        if data[off : off + 4].decode("latin1", errors="replace") == tag_name:
            return True
    return False


def _generate_phrased_climax_latmiya(duration_s: float = 124.0, sr: int = 48000) -> List[float]:
    """Build a multi-minute synthetic Latmiya waveform with 3.6s phrases, 0.4s breath pauses, and climax arc."""
    phrase_s = 4.0
    voiced_s = 3.6
    n_phrase = int(round(phrase_s * sr))
    n_voiced = int(round(voiced_s * sr))
    beat_period = 60.0 / 96.0
    base_phrase: List[float] = []
    for i in range(n_phrase):
        if i >= n_voiced:
            base_phrase.append(0.0)
            continue
        t = i / sr
        edge_env = 1.0
        if t < 0.04:
            edge_env = t / 0.04
        elif t > voiced_s - 0.04:
            edge_env = max(0.0, (voiced_s - t) / 0.04)
        t_beat = t % beat_period
        chest = 0.50 * math.exp(-t_beat / 0.08) * math.sin(2.0 * math.pi * 85.0 * t_beat)
        syllable = 0.55 + 0.45 * math.sin(2.0 * math.pi * 4.2 * t)
        vocal = 0.36 * syllable * math.sin(2.0 * math.pi * 430.0 * t)
        base_phrase.append(edge_env * (chest + vocal))

    total_phrases = max(1, int(math.ceil(duration_s / phrase_s)))
    out: List[float] = []
    for p_idx in range(total_phrases):
        t_mid = (p_idx + 0.5) * phrase_s
        if 60.0 <= t_mid <= 96.0:
            gain = 1.0
        elif 24.0 <= t_mid < 60.0:
            gain = 0.58
        else:
            gain = 0.24
        out.extend(s * gain for s in base_phrase)
    target_n = int(round(duration_s * sr))
    return out[:target_n]


def _generate_continuous_melismatic_audio(duration_s: float = 45.0, sr: int = 48000) -> List[float]:
    """Continuous 45s vocal-band signal with zero -32dB silence, only periodic 150ms RMS valleys."""
    n = int(round(duration_s * sr))
    cycle = 3.0
    out: List[float] = []
    for i in range(n):
        t = i / sr
        pos = t % cycle
        amp = 0.11 if 2.75 <= pos <= 2.90 else 0.46
        syllable = 0.72 + 0.28 * math.sin(2.0 * math.pi * 3.8 * t)
        sig = amp * syllable * (0.8 * math.sin(2.0 * math.pi * 460.0 * t) + 0.2 * math.sin(2.0 * math.pi * 920.0 * t))
        out.append(sig)
    return out


class TestV2SchemaStylesAndFontVault(unittest.TestCase):
    """v2.0.0 black-box tests for 6 editing styles, 6-stage workflow, Scheherazade vault & fallback."""

    def setUp(self) -> None:
        import audio_study  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.genre_director = genre_director

    def test_v2_presets_all_six_editing_styles_six_stage_workflow_and_reverence_lock(self) -> None:
        """Verify 6 VALID_EDITING_STYLES, 6-stage schema, 12-skill compounding, and positive-only reverence lock."""
        presets = self.genre_director.load_genre_presets()
        self.assertEqual(presets.get("schema_version"), "2.0.0")
        self.assertEqual(presets.get("version"), "2.0.0")

        expected_styles = (
            "short_form_retention",
            "commercial_promo",
            "narrative_cinematic",
            "educational_talking_head",
            "documentary_interview",
            "amv_vfx_beat_sync",
        )
        self.assertEqual(tuple(self.genre_director.VALID_EDITING_STYLES), expected_styles)
        self.assertEqual(set((presets.get("editing_styles") or {}).keys()), set(expected_styles))

        six_defs = presets.get("six_stage_defaults") or {}
        self.assertEqual(len(six_defs.get("ecosystem_skills_compounded") or []), 12)
        sacred = presets.get("sacred_calligraphy_presets") or {}
        self.assertEqual(sacred["latmiya_hussainiya"]["headline_fontfile"], "Scheherazade_Bold.ttf")
        self.assertEqual(sacred["latmiya_hussainiya"]["open_fallback_fontfile"], "Amiri-Bold.ttf")

        self.assertEqual(self.genre_director.resolve_editing_style("latmiya_hussainiya", True, "9:16"), "narrative_cinematic")
        self.assertEqual(self.genre_director.resolve_editing_style("latmiya_hussainiya", False, "9:16"), "short_form_retention")
        self.assertEqual(self.genre_director.resolve_editing_style("latmiya_hussainiya", False, "16:9"), "amv_vfx_beat_sync")
        self.assertEqual(self.genre_director.resolve_editing_style("lecture_khutbah", True, "16:9"), "educational_talking_head")
        self.assertEqual(self.genre_director.resolve_editing_style("podcast_dialogue", True, "9:16"), "documentary_interview")
        with self.assertRaises(ValueError):
            self.genre_director.resolve_editing_style("latmiya_hussainiya", True, "9:16", editing_style="invalid_style")

        report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=10.0), sample_rate=48000)
        clf = self.genre_director.classify_audio_genre(report, genre_hint="latmiya_hussainiya")

        forbidden_tokens = ("disco", "party", "guitar", "dj turntable", "sax", "piano", "violin", "drum")
        for style_id in expected_styles:
            for fmt in ("9:16", "16:9"):
                with self.subTest(editing_style=style_id, fmt=fmt):
                    plan = self.genre_director.direct_montage_plan(
                        report,
                        clf,
                        fmt=fmt,
                        editing_style=style_id,
                        soundscape=True,
                        ducking_db=-22.5,
                    )
                    self.assertEqual(plan["schema_version"], "2.0.0")
                    self.assertEqual(plan["editing_style"], style_id)
                    self.assertEqual(plan["fps"], 24 if style_id == "narrative_cinematic" else 30)
                    self.assertTrue(plan["respectful_reverence_lock"])
                    self.assertFalse(plan["allow_instrument_imagery"])

                    wf = plan.get("six_stage_workflow") or {}
                    for stage_key in (
                        "stage_1_preproduction",
                        "stage_2_visual_capture_or_generation",
                        "stage_3_editing_and_color",
                        "stage_4_audio_engineering",
                        "stage_5_arabic_typography",
                        "stage_6_export_and_templates",
                    ):
                        self.assertIn(stage_key, wf)

                    self.assertLessEqual(wf["stage_1_preproduction"]["hook_window_s"][1], 2.0)
                    self.assertEqual(wf["stage_2_visual_capture_or_generation"]["credit_mode"], "0_credit_default")
                    for pp in wf["stage_2_visual_capture_or_generation"]["plate_prompts"]:
                        self.assertEqual(pp["credits"], 0)
                    self.assertTrue(wf["stage_4_audio_engineering"]["immutable_spine"])
                    amb = wf["stage_4_audio_engineering"]["soundscape_ambience"]
                    self.assertTrue(amb["enabled"])
                    self.assertGreaterEqual(amb["ducking_db"], -25.0)
                    self.assertLessEqual(amb["ducking_db"], -20.0)

                    plan_blob = json.dumps(plan).lower()
                    for tok in forbidden_tokens:
                        self.assertNotIn(tok, plan_blob)

    def test_scheherazade_font_resolution_and_29_ofl_ci_fallback(self) -> None:
        """Scheherazade_Bold.ttf remaps to Amiri-Bold.ttf on 29-OFL vault and resolves natively on 47-font vault."""
        repo_vault = SKILL_ROOT.parent.parent / "resources" / "arabic-studio"
        live_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()

        # 1. Verify 29-OFL CI vault remapping (real repo vault if present + isolated temp 29-OFL-style vault)
        if repo_vault.is_dir():
            res_bold = self.genre_director.resolve_font_asset("Scheherazade_Bold.ttf", fonts_dir=repo_vault)
            self.assertTrue(res_bold["remapped"])
            self.assertEqual(res_bold["fontfile"], "Amiri-Bold.ttf")
            self.assertEqual(res_bold["ass_fontname"], "Amiri")
            self.assertEqual(res_bold["ass_bold"], -1)

            res_reg = self.genre_director.resolve_font_asset("Scheherazade_Regular.ttf", fonts_dir=repo_vault)
            self.assertTrue(res_reg["remapped"])
            self.assertEqual(res_reg["fontfile"], "Amiri-Regular.ttf")
            self.assertEqual(res_reg["ass_bold"], 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            sim_29 = Path(tmpdir) / "sim_29_ofl"
            sim_29.mkdir(parents=True, exist_ok=True)
            src_amiri_dir = repo_vault if repo_vault.is_dir() else live_vault
            if (src_amiri_dir / "Amiri-Bold.ttf").is_file() and (src_amiri_dir / "Amiri-Regular.ttf").is_file():
                shutil.copy2(src_amiri_dir / "Amiri-Bold.ttf", sim_29 / "Amiri-Bold.ttf")
                shutil.copy2(src_amiri_dir / "Amiri-Regular.ttf", sim_29 / "Amiri-Regular.ttf")
                (sim_29 / "font_registry.json").write_text(
                    json.dumps({"version": "3.0.0", "fonts": []}),
                    encoding="utf-8",
                )
            fb_res = self.genre_director.resolve_font_asset("Scheherazade_Bold.ttf", fonts_dir=sim_29)
            self.assertTrue(fb_res["remapped"])
            self.assertEqual(fb_res["fontfile"], "Amiri-Bold.ttf")
            self.assertEqual(fb_res["ass_fontname"], "Amiri")
            self.assertEqual(fb_res["ass_bold"], -1)

        # 2. Verify live >=60-font vault (and simulated Scheherazade vault) resolves natively without remapping
        if (live_vault / "Scheherazade_Bold.ttf").is_file():
            reg_live = self.genre_director.load_font_registry(live_vault)
            self.assertGreaterEqual(reg_live["disk_font_count"], 60)

            for wt in ("Regular", "Medium", "SemiBold", "Bold"):
                ttf_p = live_vault / f"Scheherazade_{wt}.ttf"
                self.assertTrue(ttf_p.is_file(), f"Missing {ttf_p.name}")
                self.assertFalse(_has_sfnt_table(ttf_p, "fvar"), f"Unexpected variable fvar table in {ttf_p.name}")

            live_bold = self.genre_director.resolve_font_asset("Scheherazade_Bold.ttf", fonts_dir=live_vault)
            self.assertFalse(live_bold["remapped"])
            self.assertEqual(live_bold["fontfile"], "Scheherazade_Bold.ttf")
            self.assertEqual(live_bold["ass_fontname"], "Scheherazade New")
            self.assertEqual(live_bold["ass_bold"], -1)

            with tempfile.TemporaryDirectory() as tmpdir:
                sim_47 = Path(tmpdir) / "sim_scheherazade"
                sim_47.mkdir(parents=True, exist_ok=True)
                for fn in ("Scheherazade_Bold.ttf", "Scheherazade_Regular.ttf", "NotoKufiArabic-Bold.ttf"):
                    if (live_vault / fn).is_file():
                        shutil.copy2(live_vault / fn, sim_47 / fn)
                sim_res = self.genre_director.resolve_font_asset("Scheherazade_Bold.ttf", fonts_dir=sim_47)
                self.assertFalse(sim_res["remapped"])
                self.assertEqual(sim_res["ass_fontname"], "Scheherazade New")
                self.assertEqual(sim_res["ass_bold"], -1)

            if _has_ffmpeg_and_ffprobe():
                report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=6.0), sample_rate=48000)
                report["transcript"] = {
                    "source_type": "srt",
                    "cues": [
                        {"index": 1, "start_s": 0.4, "end_s": 2.8, "text": "السَّلَامُ عَلَيْكَ يَا أَبَا عَبْدِ اللَّهِ"},
                        {"index": 2, "start_s": 3.2, "end_s": 5.6, "text": "لَبَّيْكَ نِدَاءَ الْقَلْبِ الصَّادِقِ فِي كُلِّ زَمَانٍ"},
                    ],
                    "full_text": "السَّلَامُ عَلَيْكَ يَا أَبَا عَبْدِ اللَّهِ",
                    "keywords": [],
                }
                clf = self.genre_director.classify_audio_genre(report, genre_hint="latmiya_hussainiya")
                with tempfile.TemporaryDirectory() as tmpdir:
                    for fmt in ("9:16", "16:9"):
                        plan = self.genre_director.direct_montage_plan(
                            report,
                            clf,
                            fmt=fmt,
                            fonts_dir=live_vault,
                            title_or_brief="نِدَاءُ الْعَاشِقِينَ الصَّادِقِ",
                        )
                        ass_p = Path(tmpdir) / f"sacred_{fmt.replace(':', 'x')}.ass"
                        self.genre_director.build_director_ass_and_srt(plan, ass_out=ass_p, fonts_dir=live_vault)
                        audit = self.genre_director.audit_ass_safe_zone_dual(ass_p, fmt=fmt, fonts_dir=live_vault)
                        self.assertTrue(audit["passed"], f"Scheherazade {fmt} safe-zone audit failed: {audit}")
                        fs_txt = " ".join(audit.get("fontselect") or []).lower()
                        self.assertIn("scheherazade", fs_txt)
                        for bad in SYSTEM_FALLBACK_FONTS:
                            self.assertNotIn(bad, fs_txt)


class TestHighlightArcSelector(unittest.TestCase):
    """v2.0.0 black-box tests for `select_best_audio_window`, report slicing, and 0.65x edge audit."""

    def setUp(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe are required for highlight window tests")
        import audio_study  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study

    def test_select_best_audio_window_30s_60s_90s_slice_and_065x_edge_audit(self) -> None:
        """Multi-minute audio yields 30s/60s/90s phrase-snapped windows, sliced reports, and 0.65x edge WAVs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "long_latmiya.wav", _generate_phrased_climax_latmiya(duration_s=124.0))
            srt_lines: List[str] = []
            for idx in range(31):
                st = idx * 4.0 + 0.05
                en = idx * 4.0 + 3.60
                srt_lines.append(
                    f"{idx + 1}\n00:{int(st // 60):02d}:{st % 60:06.3f}".replace(".", ",")
                    + f" --> 00:{int(en // 60):02d}:{en % 60:06.3f}".replace(".", ",")
                    + f"\nالفقرة {idx + 1}\n"
                )
            srt_p = tmp / "phrases.srt"
            srt_p.write_text("\n".join(srt_lines), encoding="utf-8")

            report = self.audio_study.study_audio_file(str(wav_p), transcript_path=str(srt_p))

            for target in (30.0, 60.0, 90.0):
                with self.subTest(target_duration_s=target):
                    ext_wav = tmp / f"win_{int(target)}.wav" if target == 30.0 else None
                    win = self.audio_study.select_best_audio_window(
                        report,
                        target,
                        audio_path=wav_p,
                        extract_out_path=ext_wav,
                    )
                    max_drift = min(4.0, target * 0.15)
                    self.assertFalse(win["short_track_clamped"])
                    self.assertFalse(win["full_track_used"])
                    self.assertGreaterEqual(win["start_s"], 0.0)
                    self.assertLess(win["start_s"], win["end_s"])
                    self.assertLessEqual(win["end_s"], win["source_duration_s"] + 1e-4)
                    self.assertLessEqual(abs(win["actual_duration_s"] - target), max_drift)
                    self.assertGreater(win["arc_score"], 0.0)
                    self.assertTrue(win["start_snap_method"])
                    self.assertTrue(win["end_snap_method"])

                    sliced = self.audio_study.slice_study_report_to_window(report, win["start_s"], win["end_s"])
                    expected_dur = round(win["end_s"] - win["start_s"], 4)
                    self.assertAlmostEqual(sliced["source"]["duration_s"], expected_dur, delta=0.01)
                    self.assertEqual(
                        sliced["source"]["window_slice"],
                        {"start_s": round(win["start_s"], 4), "end_s": round(win["end_s"], 4)},
                    )
                    for cue in sliced["transcript"]["cues"]:
                        self.assertGreaterEqual(cue["start_s"], 0.0)
                        self.assertLessEqual(cue["end_s"], expected_dur + 0.02)
                    for ts in sliced["timeline_series"]["times_s"]:
                        self.assertGreaterEqual(ts, 0.0)
                        self.assertLessEqual(ts, expected_dur + 0.02)

            # Verify extracted 30s WAV and 0.65x edge phoneme audit WAVs via ffprobe
            win30_wav = tmp / "win_30.wav"
            self.assertTrue(win30_wav.is_file())
            p30 = _ffprobe_json(win30_wav)
            a30 = [s for s in p30["streams"] if s.get("codec_type") == "audio"][0]
            self.assertEqual(int(a30["sample_rate"]), 48000)
            self.assertEqual(int(a30["channels"]), 2)
            d30 = float(a30["duration"])

            edge_audit = self.audio_study.slice_edge_phoneme_audit_065x(win30_wav, tmp / "audit_065x")
            self.assertEqual(edge_audit["tempo"], 0.65)
            start_065 = Path(edge_audit["edge_start_065x_wav"])
            end_065 = Path(edge_audit["edge_end_065x_wav"])
            self.assertTrue(start_065.is_file())
            self.assertTrue(end_065.is_file())
            expected_edge_dur = min(3.0, d30) / 0.65
            for ew in (start_065, end_065):
                pe = _ffprobe_json(ew)
                de = float(pe["format"]["duration"])
                self.assertAlmostEqual(de, expected_edge_dur, delta=0.15)

    def test_select_best_audio_window_20ms_rms_valley_fallback(self) -> None:
        """Continuous audio without -32dB silences or transcripts snaps via 20ms PCM RMS valleys."""
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_p = _write_wav(Path(tmpdir) / "continuous.wav", _generate_continuous_melismatic_audio(duration_s=45.0))
            report = self.audio_study.study_audio_file(str(wav_p))
            win = self.audio_study.select_best_audio_window(report, 15.0, audio_path=wav_p)
            self.assertFalse(win["short_track_clamped"])
            self.assertLessEqual(abs(win["actual_duration_s"] - 15.0), min(4.0, 15.0 * 0.15))
            self.assertIn("rms_valley", win["boundary_snap_method"])

    def test_short_track_clamping_validation_and_select_window_cli(self) -> None:
        """35s track clamps cleanly against 60s/90s targets without looping; CLI select-window succeeds."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "short_35s.wav", _generate_phrased_climax_latmiya(duration_s=35.0))
            report = self.audio_study.study_audio_file(str(wav_p))

            with self.assertRaises(ValueError):
                self.audio_study.select_best_audio_window(report, 0.0)
            with self.assertRaises(ValueError):
                self.audio_study.select_best_audio_window(report, -10.0)

            for target in (60.0, 90.0):
                win = self.audio_study.select_best_audio_window(report, target, audio_path=wav_p)
                self.assertTrue(win["short_track_clamped"])
                self.assertTrue(win["full_track_used"])
                self.assertEqual(win["start_s"], 0.0)
                self.assertAlmostEqual(win["end_s"], 35.0, delta=0.1)
                self.assertAlmostEqual(win["actual_duration_s"], win["source_duration_s"], delta=0.01)
                self.assertEqual(win["boundary_snap_method"], "full_track_shorter_than_target")

            out_json = tmp / "cli_win.json"
            ext_wav = tmp / "cli_win.wav"
            audit_dir = tmp / "cli_065x"
            cli_res = _run_cli(
                ENGINE_CLI,
                "select-window",
                str(wav_p),
                "--target-duration",
                "15",
                "--extract-out",
                str(ext_wav),
                "--audit-065x-dir",
                str(audit_dir),
                "--out",
                str(out_json),
            )
            self.assertEqual(cli_res.returncode, 0, cli_res.stderr)
            payload = json.loads(cli_res.stdout)
            self.assertTrue(out_json.is_file())
            self.assertTrue(ext_wav.is_file())
            self.assertTrue((audit_dir / "edge_start_065x.wav").is_file())
            self.assertTrue((audit_dir / "edge_end_065x.wav").is_file())
            self.assertLessEqual(abs(payload["actual_duration_s"] - 15.0), min(4.0, 15.0 * 0.15))


class TestV2CinematicRenderingAndCLI(unittest.TestCase):
    """v2.0.0 black-box tests for cinematic_montage_engine default path, soundscape, CFR, and wireframe fallback."""

    def setUp(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe are required for v2.0.0 render tests")

    def test_default_render_cinematic_highlight_24fps_soundscape_and_audit_manifest(self) -> None:
        """Default render routes to cinematic_montage_engine, extracts highlight_window.wav, applies -22.5dB soundscape, and audits via manifest."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "long_14s.wav", _generate_phrased_climax_latmiya(duration_s=14.0))
            srt_p = tmp / "ar.srt"
            srt_p.write_text(
                "1\n00:00:00,200 --> 00:00:03,400\nنداء الحق في الأفق\n\n"
                "2\n00:00:04,200 --> 00:00:07,400\nنور الصبر واليقين\n\n"
                "3\n00:00:08,200 --> 00:00:11,400\nثبات الروح في المحن\n",
                encoding="utf-8",
            )
            out_dir = tmp / "render_v2"
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "latmiya_hussainiya",
                "--editing-style",
                "narrative_cinematic",
                "--target-duration",
                "6.0",
                "--transcript",
                str(srt_p),
                "--formats",
                "9:16",
                "--no-html-plates",
                "--soundscape",
                "--ducking-db",
                "-22.5",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res.returncode, 0, f"v2 render failed:\n{res.stderr}\n{res.stdout}")
            payload = json.loads(res.stdout)
            self.assertEqual(payload["schema_version"], "2.0.0")
            self.assertEqual(payload["credits_spent"], 0)
            self.assertTrue(payload["all_audits_passed"], payload)

            hw_wav = out_dir / "highlight_window.wav"
            self.assertTrue(hw_wav.is_file())
            self.assertEqual(Path(payload["effective_audio_path"]).resolve(), hw_wav.resolve())
            self.assertIsNotNone(payload["highlight_window"])

            r9 = payload["renders"]["9:16"]
            self.assertTrue(r9["render_mode"].startswith("cinematic_montage"))
            self.assertEqual(r9["editing_style"], "narrative_cinematic")
            self.assertEqual(r9["fps"], 24)
            self.assertTrue(r9["audio_spine"]["soundscape_enabled"])
            self.assertEqual(r9["audio_spine"]["ducking_db"], -22.5)
            self.assertTrue(r9["audio_spine"]["immutable_spine"])
            self.assertFalse(r9["audio_spine"]["dynamic_compression_applied"])
            self.assertFalse(r9["audio_spine"]["tempo_warp_applied"])

            mp4_p = Path(r9["mp4_path"])
            probe = _ffprobe_json(mp4_p)
            vs = [s for s in probe["streams"] if s.get("codec_type") == "video"][0]
            as_ = [s for s in probe["streams"] if s.get("codec_type") == "audio"][0]
            self.assertEqual(vs.get("r_frame_rate"), "24/1")
            self.assertEqual(vs.get("avg_frame_rate"), "24/1")
            self.assertEqual(int(vs.get("width", 0)), 1080)
            self.assertEqual(int(vs.get("height", 0)), 1920)
            self.assertEqual(as_.get("codec_name"), "aac")
            self.assertEqual(int(as_.get("sample_rate", 0)), 48000)

            hw_dur = float(payload["highlight_window"]["actual_duration_s"])
            v_dur = float(vs.get("duration") or probe["format"]["duration"])
            self.assertLessEqual(abs(v_dur - hw_dur), 0.1)

            # Standalone audit --manifest resolves effective_audio_path cleanly
            manifest_p = out_dir / "render_manifest.json"
            self.assertTrue(manifest_p.is_file())
            a_res = _run_cli(ENGINE_CLI, "audit", str(mp4_p), "--manifest", str(manifest_p))
            self.assertEqual(a_res.returncode, 0, a_res.stderr)
            self.assertTrue(json.loads(a_res.stdout)["passed"])

            # Invalid ducking-db outside [-25.0, -20.0] fails cleanly
            bad_duck = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--soundscape",
                "--ducking-db",
                "-12.0",
                "--no-html-plates",
                "--out-dir",
                str(tmp / "bad_duck"),
            )
            self.assertNotEqual(bad_duck.returncode, 0)

            # --preserve-raw-gain forces soundscape disabled even if --soundscape is passed
            raw_res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--target-duration",
                "5.0",
                "--preserve-raw-gain",
                "--soundscape",
                "--no-html-plates",
                "--formats",
                "16:9",
                "--out-dir",
                str(tmp / "raw_no_soundscape"),
            )
            self.assertEqual(raw_res.returncode, 0, raw_res.stderr)
            raw_payload = json.loads(raw_res.stdout)
            self.assertFalse(raw_payload["renders"]["16:9"]["audio_spine"]["soundscape_enabled"])

    def test_plates_dir_priority_and_30fps_cfr_style(self) -> None:
        """--plates-dir resolves Priority 1 plates with 30fps CFR short_form_retention style."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "nasheed.wav", _generate_islamic_nasheed(duration_s=4.0))
            plates_d = tmp / "plates"
            plates_d.mkdir(parents=True, exist_ok=True)
            _write_solid_png(plates_d / "plate_a.png", width=640, height=360, rgb=(16, 42, 36))
            _write_solid_png(plates_d / "plate_b.png", width=640, height=360, rgb=(30, 62, 54))

            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "islamic_nasheed",
                "--editing-style",
                "short_form_retention",
                "--plates-dir",
                str(plates_d),
                "--formats",
                "16:9",
                "--out-dir",
                str(tmp / "plates_out"),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["credits_spent"], 0)
            self.assertTrue(payload["all_audits_passed"])
            r16 = payload["renders"]["16:9"]
            self.assertEqual(r16["render_mode"], "cinematic_montage_track_a")
            self.assertEqual(r16["video_render"]["plate_priority"], "priority_1_local_media")
            self.assertEqual(r16["fps"], 30)
            probe = _ffprobe_json(Path(r16["mp4_path"]))
            vs = [s for s in probe["streams"] if s.get("codec_type") == "video"][0]
            self.assertEqual(vs.get("r_frame_rate"), "30/1")

    def test_fallback_wireframe_only_routes_to_procedural_renderer(self) -> None:
        """--fallback-wireframe-only routes strictly to procedural_renderer diagnostic mode."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "diag.wav", _generate_song_vocal(duration_s=4.0))
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre",
                "song_vocal",
                "--formats",
                "16:9",
                "--fallback-wireframe-only",
                "--out-dir",
                str(tmp / "wireframe_out"),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["credits_spent"], 0)
            self.assertTrue(payload["all_audits_passed"])
            r16 = payload["renders"]["16:9"]
            self.assertEqual(r16["render_mode"], "fallback_wireframe_diagnostic")
            probe = _ffprobe_json(Path(r16["mp4_path"]))
            vs = [s for s in probe["streams"] if s.get("codec_type") == "video"][0]
            self.assertEqual(int(vs.get("width", 0)), 1920)
            self.assertEqual(int(vs.get("height", 0)), 1080)


class TestV21FlexibleStudio(unittest.TestCase):
    """v2.1.0 black-box tests for open/custom durations, 4:5/1:1, font diversity, kinetic motion, sync fixes & hybrid video+still."""

    def setUp(self) -> None:
        import audio_study  # pylint: disable=import-outside-toplevel
        import cinematic_montage_engine  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel
        import procedural_renderer  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.cinematic = cinematic_montage_engine
        self.genre_director = genre_director
        self.procedural = procedural_renderer

    def test_font_profiles_optical_scale_and_kinetic_motion_safe_zones(self) -> None:
        """5 diverse Arabic font profiles, larger optical-scale text, kinetic tags & motion graphics pass safe-zone audits."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        live_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()
        fonts_dir = live_vault if (live_vault / "Scheherazade_Bold.ttf").is_file() else None

        report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=8.0), sample_rate=48000)
        report["transcript"] = {
            "source_type": "srt",
            "cues": [
                {"index": 1, "start_s": 0.6, "end_s": 4.2, "text": "كُلُّ فَرْدٍ فِيهِمُ · قِصَّةٌ لَا تُفْهَمُ"},
                {"index": 2, "start_s": 4.5, "end_s": 7.6, "text": "وَرَجَائِي كَرْبَلَا خُذْ عُمْرِي"},
            ],
            "full_text": "كُلُّ فَرْدٍ فِيهِمُ قِصَّةٌ لَا تُفْهَمُ",
            "keywords": [],
        }
        clf = self.genre_director.classify_audio_genre(report, genre_hint="latmiya_hussainiya")

        combos = [
            ("sacred_naskh", "cinematic_fade_rise", "subtle", "9:16"),
            ("kufi_monumental", "beat_scale_pulse", "dynamic", "9:16"),
            ("ruqaa_calligraphy", "soft_glow_reveal", "subtle", "16:9"),
            ("modern_kinetic", "punch_pop", "dynamic", "4:5"),
            ("tech_broadcast", "editorial_slide", "subtle", "1:1"),
        ]
        seen_families = set()
        with tempfile.TemporaryDirectory() as tmpdir:
            for prof, t_mot, mg_mode, fmt in combos:
                with self.subTest(font_profile=prof, typography_motion=t_mot, motion_graphics=mg_mode, fmt=fmt):
                    plan = self.genre_director.direct_montage_plan(
                        report,
                        clf,
                        fmt=fmt,
                        fonts_dir=fonts_dir,
                        title_or_brief="عُنْوَانُ الرِّسَالَةِ",
                        font_profile=prof,
                        typography_motion=t_mot,
                        motion_graphics=mg_mode,
                        text_scale=1.05,
                    )
                    self.assertEqual(plan["font_profile"], prof)
                    self.assertEqual(plan["typography_motion"], t_mot)
                    self.assertEqual(plan["motion_graphics"], mg_mode)
                    seen_families.add(plan["fonts"]["caption"]["family"])
                    ass_p = Path(tmpdir) / f"{prof}_{fmt.replace(':', 'x')}.ass"
                    res = self.genre_director.build_director_ass_and_srt(plan, ass_out=ass_p, fonts_dir=fonts_dir)
                    self.assertGreaterEqual(res["event_count"], 2)
                    # Assert hemistich pair stayed on 1 unified card (2 lines on narrow portrait, 1 or 2 on wide)
                    hem_ev = [e for e in res["events"] if e["zone"] == "caption"][0]
                    if fmt == "9:16":
                        self.assertEqual(len(hem_ev["lines"]), 2)
                    else:
                        self.assertIn(len(hem_ev["lines"]), (1, 2))
                    audit = self.genre_director.audit_ass_safe_zone_dual(ass_p, fmt=fmt, fonts_dir=fonts_dir)
                    self.assertTrue(audit["passed"], f"Audit failed for {(prof, t_mot, mg_mode, fmt)}: {audit}")
                    fs_txt = " ".join(audit.get("fontselect") or []).lower()
                    for bad in SYSTEM_FALLBACK_FONTS:
                        self.assertNotIn(bad, fs_txt)
        self.assertGreaterEqual(len(seen_families), 4)

    def test_balanced_wrap_proportional_timing_and_sync_audit(self) -> None:
        """Eliminate orphan 1-word bursts, weight burst durations proportionally, and detect/align early lead."""
        # 1. Balanced 2-line wrapping avoids orphan trailing burst
        bursts = self.genre_director.partition_safe_lines(
            "أَنَا مَنْ لِي إِذَا بَاعَدْتَنِي يَا سَيِّدِي",
            120,
            max_width_px=860,
            max_words_per_line=5,
            max_chars_per_line=26,
            max_lines=2,
        )
        self.assertEqual(len(bursts), 1, f"Expected single balanced 2-line card, got {bursts}")
        self.assertEqual(len(bursts[0]), 2)

        # 2. Proportional burst timing (forced multi-burst via long Latin sentence)
        report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=12.0), sample_rate=48000)
        report["speech_analysis"]["speech_islands"] = [{"start_s": 2.4, "end_s": 11.2, "duration_s": 8.8}]
        report["transcript"] = {
            "source_type": "srt",
            "cues": [
                {"index": 1, "start_s": 0.2, "end_s": 4.2, "text": "السطر الأول"},
                {"index": 2, "start_s": 4.5, "end_s": 9.0, "text": "السطر الثاني طويل جدا ومفصل وممتد لإثبات التوزيع النسبي للكلمات"},
            ],
            "full_text": "السطر الأول",
            "keywords": [],
        }
        clf = self.genre_director.classify_audio_genre(report, genre_hint="spoken_word_or_general")
        plan_early = self.genre_director.direct_montage_plan(report, clf, fmt="9:16")
        self.assertFalse(plan_early["subtitle_sync_audit"]["passed"])
        self.assertGreater(plan_early["subtitle_sync_audit"]["early_lead_s"], 1.5)

        plan_aligned = self.genre_director.direct_montage_plan(
            report, clf, fmt="9:16", auto_align_subtitles=True
        )
        self.assertTrue(plan_aligned["subtitle_sync_audit"]["passed"])
        self.assertGreater(plan_aligned["subtitle_sync_audit"]["applied_auto_shift_s"], 1.5)

        # Verify positive offset shifts cue starts
        plan_off = self.genre_director.direct_montage_plan(
            report, clf, fmt="9:16", subtitle_offset_ms=1000.0
        )
        first_cap = [e for e in plan_off["subtitle_events"] if e["zone"] == "caption"][0]
        self.assertAlmostEqual(first_cap["start_s"], 1.2, delta=0.05)

    def test_hybrid_video_clip_plus_still_open_duration_and_custom_duration(self) -> None:
        """Mix real MP4 video clip + still plate (hybrid_mode=True, non-repeating seek) across open & custom 4:5/1:1."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "audio_10s.wav", _generate_islamic_nasheed(duration_s=10.0))
            still_p = _write_solid_png(tmp / "still.png", width=640, height=640, rgb=(24, 38, 32))
            vid_p = tmp / "broll.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=640x640:rate=30:duration=8",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(vid_p),
                ],
                check=True,
                timeout=60,
            )

            # Verify non-repeating seek step math
            self.assertEqual(self.cinematic._compute_video_clip_seek_s(8.0, 2.5, 0), 0.0)
            self.assertAlmostEqual(self.cinematic._compute_video_clip_seek_s(8.0, 2.5, 1), 2.5, delta=0.01)
            self.assertAlmostEqual(self.cinematic._compute_video_clip_seek_s(8.0, 2.5, 2), 5.0, delta=0.01)

            # Open full natural duration (no --target-duration) with hybrid video+still in 4:5 & 1:1
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre", "islamic_nasheed",
                "--video-clips", str(vid_p),
                "--media-clips", str(still_p),
                "--font-profile", "ruqaa_calligraphy",
                "--typography-motion", "punch_pop",
                "--motion-graphics", "dynamic",
                "--formats", "4:5", "1:1",
                "--out-dir", str(tmp / "hybrid_out"),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertTrue(payload["all_audits_passed"], payload)
            self.assertIsNone(payload["highlight_window"])
            self.assertEqual(payload["credits_spent"], 0)
            for fmt, exp_wh in (("4:5", (1080, 1350)), ("1:1", (1080, 1080))):
                r_info = payload["renders"][fmt]
                self.assertTrue(r_info["media_mix"]["hybrid_mode"])
                self.assertEqual(r_info["media_mix"]["video_clip_count"], 1)
                self.assertEqual(r_info["media_mix"]["still_count"], 1)
                vs = r_info["audit"]["video_stream"]
                self.assertEqual((vs["width"], vs["height"]), exp_wh)
                self.assertEqual(vs["pix_fmt"], "yuv420p")
                self.assertAlmostEqual(vs["duration_s"], 10.0, delta=0.1)


    def test_extended_arabic_gaf_tcheh_glyph_guard_and_full_text_event_audit(self) -> None:
        """Tajawal-Bold lacks چ/گ; glyph guard auto-swaps to full-coverage font and audits 100% of text events."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        live_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()
        if not (live_vault / "Tajawal-Bold.ttf").is_file():
            self.skipTest("local Tajawal-Bold.ttf required to verify extended glyph swap")
        report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=12.0), sample_rate=48000)
        report["transcript"] = {
            "source_type": "srt",
            "cues": [
                {"index": 1, "start_s": 0.4, "end_s": 3.0, "text": "وِيَّاكْ خِذْنِي مُو بِچَيْتْ"},
                {"index": 2, "start_s": 3.2, "end_s": 6.0, "text": "وَگَلْبِي مِثْلِ الجَمُرْ"},
                {"index": 3, "start_s": 6.2, "end_s": 9.0, "text": "مِنْ تِنْلِفُظْ كِلْمَةْ وَدَاعْ"},
            ],
            "full_text": "وِيَّاكْ خِذْنِي مُو بِچَيْتْ وَگَلْبِي",
            "keywords": [],
        }
        clf = self.genre_director.classify_audio_genre(report, genre_hint="latmiya_hussainiya")
        plan = self.genre_director.direct_montage_plan(
            report,
            clf,
            fmt="9:16",
            fonts_dir=live_vault,
            font_profile="modern_kinetic",
            caption_font="Tajawal-Bold.ttf",
            typography_motion="punch_pop",
            motion_graphics="dynamic",
        )
        # Must have auto-swapped away from Tajawal-Bold.ttf to a font covering both چ and گ
        self.assertNotIn("tajawal", plan["fonts"]["caption"]["fontfile"].lower())
        self.assertTrue(plan["subtitle_sync_audit"]["glyph_warnings"])
        with tempfile.TemporaryDirectory() as tmpdir:
            ass_p = Path(tmpdir) / "glyph_guard.ass"
            res = self.genre_director.build_director_ass_and_srt(plan, ass_out=ass_p, fonts_dir=live_vault)
            self.assertEqual(res["event_count"], 3)
            audit = self.genre_director.audit_ass_safe_zone_dual(ass_p, fmt="9:16", fonts_dir=live_vault)
            self.assertTrue(audit["passed"], f"Extended glyph guard audit failed: {audit}")
            # Confirm ALL 3 text events were audited despite many MotionAccent vector bars
            cap_frames = [f for f in audit["frames"] if f["style"] != "MotionAccent"]
            self.assertEqual(len(cap_frames), 3)
            fs_txt = " ".join(audit.get("fontselect") or []).lower()
            for bad in SYSTEM_FALLBACK_FONTS:
                self.assertNotIn(bad, fs_txt)


class TestV22InteractiveDirectorStudio(unittest.TestCase):
    """v2.2.0 tests for sacred modesty guardrails, strict native aspect match, rubato peaks & varied xfade + SFX sweeteners."""

    def setUp(self) -> None:
        import audio_study  # pylint: disable=import-outside-toplevel
        import cinematic_montage_engine  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel
        import procedural_renderer  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.cinematic = cinematic_montage_engine
        self.genre_director = genre_director
        self.procedural = procedural_renderer

    def test_sacred_modesty_and_cultural_guardrails_block_and_anchor(self) -> None:
        """Sacred guardrail blocks unveiled female / flowing hair / instrument tokens and anchors Arab casting."""
        bad_en = self.genre_director.enforce_sacred_and_cultural_guardrails(
            "Silhouettes of women with long flowing hair blowing in desert wind",
            genre="latmiya_hussainiya",
            reverence=True,
        )
        self.assertFalse(bad_en["passed"])
        self.assertTrue(bad_en["violations"])

        bad_ar = self.genre_director.enforce_sacred_and_cultural_guardrails(
            "مشهد لامرأة بدون حجاب وشعر مكشوف في الصحراء",
            genre="latmiya_hussainiya",
            reverence=True,
        )
        self.assertFalse(bad_ar["passed"])
        self.assertTrue(bad_ar["violations"])

        good = self.genre_director.enforce_sacred_and_cultural_guardrails(
            "Back view silhouette of an Arab knight beside a red banner at dusk",
            genre="latmiya_hussainiya",
            reverence=True,
        )
        self.assertTrue(good["passed"])
        self.assertTrue(good["casting_anchor_applied"])
        self.assertIn("middle eastern arab", good["prompt"].lower())

        # GATE 1B integration blocks unveiled female prompt via CLI
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_p = _write_wav(Path(tmpdir) / "lat.wav", _generate_latmiya_rhythmic(duration_s=5.0))
            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre", "latmiya_hussainiya",
                "--ai-clips", "1",
                "--gate-1b-approved",
                "--gate-2-approved",
                "--ai-prompt", "Painterly anime scene of women with flowing hair standing on a ridge",
                "--out-dir", str(Path(tmpdir) / "blocked"),
            )
            self.assertNotEqual(res.returncode, 0)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["gate_status"], "BLOCKED_GATE_1B_FAILED")
            self.assertEqual(payload["credits_spent"], 0)

    def test_strict_aspect_match_and_native_9x16_16x9_routing(self) -> None:
        """probe_media_clip reads dimensions; --strict-aspect-match rejects 9:16 in 16:9 and routes native pools cleanly."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "aud.wav", _generate_islamic_nasheed(duration_s=6.0))
            p_clip = tmp / "portrait.mp4"
            l_clip = tmp / "landscape.mp4"
            for clip_p, size_str in ((p_clip, "360x640"), (l_clip, "640x360")):
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", f"testsrc2=size={size_str}:rate=24:duration=4",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(clip_p),
                    ],
                    check=True,
                    timeout=60,
                )
            pm = self.procedural.probe_media_clip(p_clip)
            lm = self.procedural.probe_media_clip(l_clip)
            self.assertEqual((pm["width"], pm["height"]), (360, 640))
            self.assertEqual((lm["width"], lm["height"]), (640, 360))
            self.assertLess(pm["aspect_ratio"], 0.65)
            self.assertGreater(lm["aspect_ratio"], 1.5)

            # Wrong portrait clip passed strictly to 16:9 MUST fail with non-zero exit
            bad = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre", "islamic_nasheed",
                "--video-clips", str(p_clip),
                "--formats", "16:9",
                "--strict-aspect-match",
                "--out-dir", str(tmp / "bad_ar"),
            )
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("strict aspect-match violation", bad.stderr.lower())

            # Native pools routed separately to 9:16 and 16:9 MUST pass with 0 cross-aspect crops
            good = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre", "islamic_nasheed",
                "--video-clips-9x16", str(p_clip),
                "--video-clips-16x9", str(l_clip),
                "--formats", "9:16", "16:9",
                "--strict-aspect-match",
                "--out-dir", str(tmp / "good_ar"),
            )
            self.assertEqual(good.returncode, 0, good.stderr)
            data = json.loads(good.stdout)
            self.assertTrue(data["all_audits_passed"], data)
            for fmt in ("9:16", "16:9"):
                vr = data["renders"][fmt]["video_render"]
                self.assertEqual(vr["cross_aspect_crop_count"], 0)

    def test_rubato_dramatic_peaks_lyric_locked_cuts_and_varied_xfade(self) -> None:
        """Rubato audio emits dramatic_peaks/onset_peaks_s; lyric cues drive varied xfade transitions & dynamic motion."""
        # Build 16s rubato track with 3 distinct sub-bass thunder impacts at 3.5s, 7.5s, 11.5s
        sr = 48000
        samples = _generate_latmiya_nai_rubato(duration_s=16.0, sr=sr)
        for t_hit in (3.5, 7.5, 11.5):
            i0 = int(t_hit * sr)
            for j in range(int(0.45 * sr)):
                if i0 + j < len(samples):
                    tj = j / float(sr)
                    samples[i0 + j] += 0.55 * math.exp(-tj * 7.0) * math.sin(2.0 * math.pi * 68.0 * tj)
                    samples[i0 + j] = max(-0.98, min(0.98, samples[i0 + j]))

        rep = self.audio_study.analyze_pcm_samples(samples, sample_rate=sr)
        self.assertGreaterEqual(len(rep.get("dramatic_peaks") or []), 2)
        self.assertGreaterEqual(len((rep.get("rhythm") or {}).get("onset_peaks_s") or []), 2)
        rep["transcript"] = {
            "source_type": "srt",
            "cues": [
                {"index": 1, "start_s": 0.2, "end_s": 3.4, "text": "السطر الأول"},
                {"index": 2, "start_s": 3.5, "end_s": 7.4, "text": "السطر الثاني"},
                {"index": 3, "start_s": 7.5, "end_s": 11.4, "text": "السطر الثالث"},
                {"index": 4, "start_s": 11.5, "end_s": 15.6, "text": "السطر الرابع"},
            ],
            "full_text": "السطر الأول الثاني الثالث الرابع",
            "keywords": [],
        }
        clf = self.genre_director.classify_audio_genre(rep, genre_hint="latmiya_hussainiya")
        plan = self.genre_director.direct_montage_plan(rep, clf, fmt="9:16", motion_graphics="dynamic")
        cuts = plan["cuts"]
        self.assertGreaterEqual(len(cuts), 4)
        distinct_tx = {c.get("transition_type") for c in cuts[:-1] if c.get("transition_type") not in (None, "none")}
        self.assertGreaterEqual(len(distinct_tx), 2, f"Expected varied transitions, got {cuts}")
        distinct_mot = {c.get("camera_motion") for c in cuts}
        self.assertGreaterEqual(len(distinct_mot), 2, f"Expected varied camera motion, got {cuts}")

    def test_sfx_sweeteners_soundscape_and_video_camera_motion_render(self) -> None:
        """Render video clips with dynamic camera motion, variable xfade, --sfx-sweeteners & --soundscape cleanly."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "voice.wav", _generate_islamic_nasheed(duration_s=10.0))
            clips = []
            for idx, col in enumerate(("blue", "red", "green")):
                cp = tmp / f"clip_{idx}.mp4"
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", f"color=c={col}:s=360x640:rate=24:duration=5",
                        "-vf", "drawgrid=w=40:h=40:t=2:c=white@0.3",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(cp),
                    ],
                    check=True,
                    timeout=60,
                )
                clips.append(str(cp))

            res = _run_cli(
                ENGINE_CLI,
                "render",
                str(wav_p),
                "--genre", "islamic_nasheed",
                "--video-clips-9x16", *clips,
                "--formats", "9:16",
                "--strict-aspect-match",
                "--soundscape",
                "--sfx-sweeteners",
                "--motion-graphics", "dynamic",
                "--out-dir", str(tmp / "sfx_out"),
            )
            self.assertEqual(res.returncode, 0, f"{res.stderr}\n{res.stdout}")
            data = json.loads(res.stdout)
            self.assertTrue(data["all_audits_passed"], data)
            r9 = data["renders"]["9:16"]
            self.assertTrue(r9["audio_spine"]["sfx_sweeteners_enabled"])
            self.assertTrue(r9["audio_spine"]["soundscape_enabled"])
            self.assertGreaterEqual(r9["audio_spine"]["sfx_cue_count"], 1)
            self.assertGreaterEqual(len(r9["video_render"]["distinct_transitions"]), 2)
            self.assertEqual(r9["video_render"]["cross_aspect_crop_count"], 0)

    def test_hemistich_no_dangling_middot_and_16x9_optical_scale(self) -> None:
        """9:16 hemistichs stay unified with zero dangling '·' token, and 16:9 sacred_naskh applies 1.24x optical scale."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        live_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()
        fonts_dir = live_vault if (live_vault / "Scheherazade_Bold.ttf").is_file() else None

        bursts = self.genre_director.partition_safe_lines(
            "سِكِتْنَا يَا خُويَه وْجَرْحَكْ · يْسُولِفْ وِأَسْمَعَه",
            142,
            max_width_px=860,
            max_words_per_line=5,
            max_chars_per_line=26,
            max_lines=2,
            font_floor_px=114,
        )
        self.assertEqual(len(bursts), 1, f"Expected unified 2-line hemistich card, got {bursts}")
        self.assertEqual(len(bursts[0]), 2)
        for ln in bursts[0]:
            self.assertNotIn("·", ln)

        report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=8.0), sample_rate=48000)
        report["transcript"] = {
            "source_type": "srt",
            "cues": [
                {"index": 1, "start_s": 0.5, "end_s": 4.0, "text": "سِكِتْنَا يَا خُويَه وْجَرْحَكْ · يْسُولِفْ وِأَسْمَعَه"},
                {"index": 2, "start_s": 4.2, "end_s": 7.6, "text": "چِلْمَةْ وَدَاعَكْ مُو سَهِلْ · مِنْ تِنْلِفُظْ"},
            ],
            "full_text": "سِكِتْنَا يَا خُويَه",
            "keywords": [],
        }
        clf = self.genre_director.classify_audio_genre(report, genre_hint="latmiya_hussainiya")
        plan_16 = self.genre_director.direct_montage_plan(
            report,
            clf,
            fmt="16:9",
            fonts_dir=fonts_dir,
            font_profile="sacred_naskh",
            typography_motion="cinematic_fade_rise",
            motion_graphics="dynamic",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            ass_p = Path(tmpdir) / "naskh_16x9.ass"
            res = self.genre_director.build_director_ass_and_srt(plan_16, ass_out=ass_p, fonts_dir=fonts_dir)
            ass_txt = ass_p.read_text(encoding="utf-8")
            m_style = re.search(r"^Style: Caption,[^,]+,(\d+),", ass_txt, flags=re.MULTILINE)
            self.assertIsNotNone(m_style, ass_txt)
            self.assertGreaterEqual(int(m_style.group(1)), 110)
            audit = self.genre_director.audit_ass_safe_zone_dual(ass_p, fmt="16:9", fonts_dir=fonts_dir)
            self.assertTrue(audit["passed"], audit)
            self.assertEqual(audit["violations"], [])


class TestV23TransitionsWordSyncAndOverlays(unittest.TestCase):
    """v2.3.0: Zero-loop time-fit/boomerang, pro transitions, RTL word-reveal, Text Box & Lower Third."""

    def setUp(self) -> None:
        import audio_study  # pylint: disable=import-outside-toplevel
        import cinematic_montage_engine  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.genre_director = genre_director
        self.cinematic = cinematic_montage_engine

    def test_zero_stream_loop_time_fit_and_boomerang_segments(self) -> None:
        """Short video clips stretch smoothly (ratio<=1.85) or boomerang (ratio>1.85) with loop_wrap_count==0."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            wav_p = _write_wav(tmp / "aud.wav", _generate_islamic_nasheed(duration_s=10.0))
            # 1. 7.0s clip stretched smoothly over 10.0s segment (ratio ~1.45 <= 1.85)
            c_med = tmp / "clip_7s.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=24:duration=7",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(c_med),
                ],
                check=True,
                timeout=60,
            )
            rep = self.audio_study.study_audio_file(wav_p)
            clf = self.genre_director.classify_audio_genre(rep, genre_hint="islamic_nasheed")
            plan = self.genre_director.direct_montage_plan(rep, clf, fmt="9:16")
            plan["cuts"] = [{
                "cut_index": 1, "start_s": 0.0, "end_s": 10.0, "duration_s": 10.0,
                "energy_level": 5, "camera_motion": "slow_push_in", "transition_type": "none", "transition_s": 0.0,
            }]
            out_1 = tmp / "stretched.mp4"
            res_1 = self.cinematic.render_cinematic_montage(plan, rep, out_1, video_clips=[c_med], fps=24)
            self.assertEqual(res_1["loop_wrap_count"], 0)
            self.assertEqual(len(res_1["time_fit_stretched_segments"]), 1)
            self.assertEqual(len(res_1["boomerang_segments"]), 0)

            # 2. 2.0s clip over 10.0s segment (ratio > 1.85 -> seamless ping-pong boomerang)
            c_short = tmp / "clip_2s.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=24:duration=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(c_short),
                ],
                check=True,
                timeout=60,
            )
            out_2 = tmp / "boomerang.mp4"
            res_2 = self.cinematic.render_cinematic_montage(plan, rep, out_2, video_clips=[c_short], fps=24)
            self.assertEqual(res_2["loop_wrap_count"], 0)
            self.assertEqual(len(res_2["boomerang_segments"]), 1)

    def test_pro_transitions_word_reveal_text_box_and_lower_third_safe_zones(self) -> None:
        """Verify anti-repeat pro xfade transitions, RTL \\clip word reveal, Text Box & Lower Third safe zones."""
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        live_vault = (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").resolve()
        fonts_dir = live_vault if (live_vault / "Scheherazade_Bold.ttf").is_file() else None

        report = self.audio_study.analyze_pcm_samples(_generate_latmiya_nai_rubato(duration_s=24.0), sample_rate=48000)
        report["transcript"] = {
            "source_type": "srt",
            "cues": [
                {"index": 1, "start_s": 0.4, "end_s": 5.2, "text": "الْعِبَارَةُ الْأُولَى · وَالْمَشْهَدُ الْأَوَّلُ"},
                {"index": 2, "start_s": 5.4, "end_s": 10.2, "text": "الْمَشْهَدُ الثَّانِي يَبْدَأُ هُنَا"},
                {"index": 3, "start_s": 10.4, "end_s": 15.2, "text": "الْمَشْهَدُ الثَّالِثُ بِإِيقَاعٍ هَادِئٍ"},
                {"index": 4, "start_s": 15.4, "end_s": 19.6, "text": "ذُرْوَةُ الْمَشْهَدِ الرَّابِعِ"},
                {"index": 5, "start_s": 19.8, "end_s": 23.6, "text": "خَاتِمَةُ الْعَمَلِ"},
            ],
            "full_text": "نص تجريبي عام",
            "keywords": [],
        }
        clf = self.genre_director.classify_audio_genre(report, genre_hint="latmiya_hussainiya")

        with tempfile.TemporaryDirectory() as tmpdir:
            for fmt, tb_style, prof in (
                ("9:16", "sanctuary_filigree", "sacred_naskh"),
                ("16:9", "dramatic_ribbon", "kufi_monumental"),
                ("9:16", "kinetic_brackets", "modern_kinetic"),
            ):
                with self.subTest(fmt=fmt, text_box=tb_style):
                    plan = self.genre_director.direct_montage_plan(
                        report,
                        clf,
                        fmt=fmt,
                        fonts_dir=fonts_dir,
                        font_profile=prof,
                        typography_motion="vocal_word_reveal",
                        motion_graphics="dynamic",
                        text_box=tb_style,
                        lower_third="on",
                        lower_third_title="عنوان تعريفي تجريبي",
                        lower_third_subtitle="وصف موجز للمونتاج",
                    )
                    tx_list = [c["transition_type"] for c in plan["cuts"][:-1]]
                    self.assertGreaterEqual(len(set(tx_list)), 4, f"Expected anti-repeat pro transitions, got {tx_list}")
                    ass_p = Path(tmpdir) / f"v23_{fmt.replace(':', 'x')}_{tb_style}.ass"
                    self.genre_director.build_director_ass_and_srt(plan, ass_out=ass_p, fonts_dir=fonts_dir)
                    ass_txt = ass_p.read_text(encoding="utf-8")
                    self.assertIn("\\clip(", ass_txt)
                    self.assertIn("LowerThirdTitle", ass_txt)
                    self.assertIn("LowerThirdSub", ass_txt)
                    # Check no nested unclosed clip/midline color tags inside text lines
                    audit = self.genre_director.audit_ass_safe_zone_dual(ass_p, fmt=fmt, fonts_dir=fonts_dir)
                    self.assertTrue(audit["passed"], audit)
                    self.assertEqual(audit["violations"], [])


class TestV12MultiGenreAndZeroSlideContracts(unittest.TestCase):
    """v12.0+ Zero-slide 3-tier seams, >18-cut Tier-2 retention, clamped Glassmorphism, and -20/-14 LUFS."""

    def setUp(self) -> None:
        import audio_study  # pylint: disable=import-outside-toplevel
        import cinematic_montage_engine  # pylint: disable=import-outside-toplevel
        import genre_director  # pylint: disable=import-outside-toplevel

        self.audio_study = audio_study
        self.genre_director = genre_director
        self.cinematic = cinematic_montage_engine

    def test_zero_xfade_slides_and_commercial_promo_palette(self) -> None:
        forbidden_slides = {
            "hlslice", "hrslice", "vuslice", "vdslice", "smoothleft", "smoothright",
            "smoothup", "smoothdown", "coverright", "coverleft", "revealright", "revealleft",
            "hlwind", "hrwind", "diagtl", "diagtr", "diagbr", "diagbl",
            "horzopen", "vertopen", "wipeleft", "wiperight", "rectcrop", "squeezeh", "squeezev",
        }
        self.assertEqual(set(self.cinematic.ALLOWED_XFADE_TYPES) & forbidden_slides, set())

        presets = self.genre_director.load_genre_presets()
        ed_styles = presets.get("editing_styles") or {}
        for style_id, cfg in ed_styles.items():
            pal = set(cfg.get("transition_palette") or [])
            self.assertEqual(pal & forbidden_slides, set(), f"Residual slide in {style_id}: {pal & forbidden_slides}")
        comm_pal = list((ed_styles.get("commercial_promo") or {}).get("transition_palette") or [])
        self.assertGreaterEqual(len(set(comm_pal)), 4, f"Expected >= 4 unique commercial_promo transitions, got {comm_pal}")

        rep = self.audio_study.analyze_pcm_samples(_generate_islamic_nasheed(duration_s=24.0), sample_rate=48000)
        clf = self.genre_director.classify_audio_genre(rep, genre_hint="song_vocal")
        plan = self.genre_director.direct_montage_plan(
            rep, clf, fmt="16:9", editing_style="commercial_promo", archetype="commercial_tvc",
        )
        tx_names = [c["transition_type"] for c in plan["cuts"][:-1]]
        self.assertEqual(set(tx_names) & forbidden_slides, set())
        self.assertGreaterEqual(len(set(tx_names)), 4)

    def test_over_18_cuts_tier2_handling_and_tier1_speed_ramp_parity(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            fps = 24
            tf = 6
            seg_frames_each = 16
            # 1. Tier-1 speed-ramp exact frame & duration parity
            in_seg = tmp / "seg_src.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", f"testsrc2=size=160x90:rate={fps}:duration=1",
                    "-frames:v", str(tf), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(in_seg),
                ],
                check=True, timeout=60,
            )
            ramp_out = tmp / "seg_ramp.mp4"
            self.cinematic._apply_tier1_speed_ramp_and_blur(
                in_seg, ramp_out, width=160, height=90, fps=fps, frames=tf,
                is_tail=True, speed_peak=2.1, blur_dir="horizontal", blur_sigma_x=18.0, blur_sigma_y=2.0,
            )
            probe_ramp = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                 "-show_entries", "stream=nb_read_frames,r_frame_rate", "-of", "json", str(ramp_out)],
                text=True, timeout=30,
            ))
            self.assertEqual(int(probe_ramp["streams"][0]["nb_read_frames"]), tf)

            # 2. >18 cuts (20 segments) with Tier-2 luma_ember_burn & luma_bokeh_iris seams
            base_a = tmp / "base_a.mp4"
            base_b = tmp / "base_b.mp4"
            for p_col, p_out in (("navy", base_a), ("maroon", base_b)):
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                        "-i", f"color=c={p_col}:s=160x90:rate={fps}:duration=1",
                        "-frames:v", str(seg_frames_each), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(p_out),
                    ],
                    check=True, timeout=60,
                )
            n_segs = 20
            seg_paths = [base_a if i % 2 == 0 else base_b for i in range(n_segs)]
            seg_frames = [seg_frames_each] * n_segs
            trans_frames = [tf] * (n_segs - 1)
            trans_specs = [
                (
                    {"transition": "ember_light_burn", "tier": "tier2_glsl_luma_burn", "ff_base": "luma_ember_burn", "matte_kind": "ember_burn"}
                    if i % 2 == 0
                    else {"transition": "dreamy_bokeh_dissolve", "tier": "tier2_glsl_luma_burn", "ff_base": "luma_bokeh_iris", "matte_kind": "bokeh_iris"}
                )
                for i in range(n_segs - 1)
            ]
            joined = tmp / "joined_20.mp4"
            join_work = tmp / "join_work"
            join_work.mkdir(parents=True, exist_ok=True)
            out_frames = self.cinematic._tree_join_3tier_segments(
                seg_paths, seg_frames, trans_frames, trans_specs,
                width=160, height=90, target_fps=fps, xfade_type="dissolve",
                tmp_dir=join_work, out_mp4=joined,
            )
            expected_frames = sum(seg_frames) - sum(trans_frames)
            self.assertEqual(out_frames, expected_frames)
            probe_j = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                 "-show_entries", "stream=nb_read_frames", "-of", "json", str(joined)],
                text=True, timeout=30,
            ))
            self.assertEqual(int(probe_j["streams"][0]["nb_read_frames"]), expected_frames)

    def test_ffmpeg_clamped_glassmorphism_blur_and_broadcast_lufs_targets(self) -> None:
        if not _has_ffmpeg_and_ffprobe():
            self.skipTest("ffmpeg and ffprobe required")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            fps = 24
            dur_s = 2.0
            total_frames = int(fps * dur_s)
            src_vid = tmp / "src.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", f"testsrc2=size=320x180:rate={fps}:duration={dur_s}",
                    "-frames:v", str(total_frames), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(src_vid),
                ],
                check=True, timeout=60,
            )
            glass_out = tmp / "glass.mp4"
            applied = self.cinematic._apply_glassmorphism_backdrop_blur(
                src_vid, glass_out,
                [{"x": -11, "y": 141, "w": 401, "h": 95, "radius": 18, "blur_sigma": 14.0, "start_s": 0.2, "end_s": 1.6}],
                width=320, height=180, fps=fps, total_frames=total_frames, duration_s=dur_s,
                tmp_dir=tmp / "glass_tmp",
            )
            self.assertTrue(applied)
            self.assertTrue(glass_out.is_file())

            wav_p = _write_wav(tmp / "aud.wav", _generate_islamic_nasheed(duration_s=dur_s))
            rep = self.audio_study.study_audio_file(wav_p)
            clf = self.genre_director.classify_audio_genre(rep, genre_hint="latmiya_hussainiya")
            plan_sacred = self.genre_director.direct_montage_plan(rep, clf, fmt="9:16", archetype="poetic_elegy_nasheed")
            res_sacred = self.cinematic.mux_cinematic_audio_spine(
                glass_out, wav_p, tmp / "out_sacred.mp4", study_report=rep, plan=plan_sacred, preserve_raw_gain=False,
            )
            self.assertEqual(res_sacred["target_lufs"], -20.0)
            self.assertEqual(res_sacred["true_peak_ceiling_dbtp"], -1.5)

            clf_tech = self.genre_director.classify_audio_genre(rep, genre_hint="song_vocal")
            plan_tech = self.genre_director.direct_montage_plan(rep, clf_tech, fmt="16:9", archetype="tech_product_launch")
            res_tech = self.cinematic.mux_cinematic_audio_spine(
                glass_out, wav_p, tmp / "out_tech.mp4", study_report=rep, plan=plan_tech, preserve_raw_gain=False,
            )
            self.assertEqual(res_tech["target_lufs"], -14.0)
            self.assertEqual(res_tech["true_peak_ceiling_dbtp"], -1.0)

            res_raw = self.cinematic.mux_cinematic_audio_spine(
                glass_out, wav_p, tmp / "out_raw.mp4", study_report=rep, plan=plan_tech, preserve_raw_gain=True,
            )
            self.assertTrue(res_raw["preserve_raw_gain"])
            self.assertEqual(res_raw["linear_gain_db"], 0.0)
            self.assertIsNone(res_raw["target_lufs"])


if __name__ == "__main__":
    unittest.main()
