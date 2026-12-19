#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated QA Auditor for `psychological-metaphor-reels` v2.1.0:
- `--leak-scan`: Zero-leak privacy scanner across skill, font-skill, and companion files.
- `--check-fonts`: Pure-Python SFNT `fvar`-free check + FFmpeg `libass` `fontselect:` resolution check.
- `--check-rtl`: Pure-RTL shaping & ASS/HTML/CSS typography audit (`letter-spacing: 0`, no char-split, `dir="rtl"`, RLE/PDF, line limits).
- `--verify-mp4 <path>`: FFprobe stream check + EBU R128 (`-14.4 LUFS +-0.2`, `TP <= -1.5 dBTP`) + ASS safe-zone bbox check.
- `--slice-065x <wav> --out-065x <dir>`: Speech-turn detector & `atempo=0.65` phoneme microscope slicer.
"""

from __future__ import annotations

import argparse
import array
import getpass
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_catalog import (  # noqa: E402
    DOMAINS,
    SKILL_ROOT,
    get_domain,
    load_font_registry,
    resolve_fonts_dir,
)
from safe_zone_ass import (  # noqa: E402
    PDF,
    RLE,
    audit_ass_safe_zone,
    build_ass_and_srt,
    ff_filter_escape,
)
from sfx_and_audio_master import _measure_ebur128  # noqa: E402

# Dynamic regexes avoiding literal user paths in this source file
_WIN_USER_PATH_RE = re.compile(r"[A-Za-z]:[/\\]+Users[/\\]+(?!(?:<|YOUR_|USERNAME\b))[A-Za-z0-9._-]+", re.IGNORECASE)
_MAC_USER_PATH_RE = re.compile(r"/Users/(?!(?:<|your_|username\b))[A-Za-z0-9._-]+", re.IGNORECASE)
_HOME_LINUX_PATH_RE = re.compile(r"/home/(?!(?:<|your_|username\b))[A-Za-z0-9._-]+", re.IGNORECASE)
_SCAN_EXTS = {".py", ".md", ".json", ".txt", ".yaml", ".yml", ".ps1", ".css", ".html"}
_GENERIC_CI_SYSTEM_USERS = {
    "runner", "root", "ubuntu", "admin", "administrator", "docker", "github",
    "actions", "nobody", "vscode", "user", "default", "system", "circleci", "travis",
}

_AR_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
_AR_CONNECT_CHAR_RE = re.compile(r"[\u0621-\u064A]")
_HARAKAT_STRIP_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u200C\u200D\u202B\u202C\u2066-\u2069]")
_MIDLINE_COLOR_RE = re.compile(r"\{\\[^}]*(?:\\c|\\1c|\\2c|\\3c|\\4c)[^}]*\}")
_LETTER_SPACING_RE = re.compile(r"letter-spacing\s*:\s*([^;}\n]+)", re.IGNORECASE)
_WORD_BREAK_ALL_RE = re.compile(r"(?:word-break\s*:\s*break-all|overflow-wrap\s*:\s*anywhere)", re.IGNORECASE)
_LIGATURE_OFF_RE = re.compile(
    r"(?:font-variant-ligatures\s*:\s*none|font-feature-settings\s*:[^;}\n]*[\"'](?:calt|liga|rlig|init|medi|fina)[\"']\s*0)",
    re.IGNORECASE,
)
_TEXT_TRANSFORM_RE = re.compile(r"text-transform\s*:\s*(?:uppercase|capitalize)", re.IGNORECASE)
_BIDI_OVERRIDE_RE = re.compile(r"unicode-bidi\s*:\s*(?:bidi-override|isolate-override)", re.IGNORECASE)
_VERTICAL_WRITING_RE = re.compile(r"writing-mode\s*:\s*vertical-", re.IGNORECASE)
_CHAR_SPLIT_RE = re.compile(r"(?:\.split\(\s*['\"]['\"]\s*\)|SplitText\b[^;\n]*chars)", re.IGNORECASE)
_LINE_HEIGHT_RE = re.compile(r"line-height\s*:\s*([0-9]+(?:\.[0-9]+)?)(px|rem|em|%)?", re.IGNORECASE)


def _default_leak_scan_targets() -> List[Path]:
    """Resolve skill and companion cineflow targets whether run from ~/.gemini/config/skills or repo ecosystem/."""
    targets: List[Path] = [SKILL_ROOT]
    parent_name = SKILL_ROOT.parent.name
    if parent_name == "ecosystem":
        repo_root = SKILL_ROOT.parent.parent
        targets.extend([
            repo_root / "SKILL.md",
            repo_root / "references" / "17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md",
            repo_root / "references" / "20-typography-design-schools-and-academic-videos.md",
        ])
    else:
        config_root = SKILL_ROOT.parent.parent
        targets.extend([
            config_root / "plugins" / "arabic-creator-motion" / "skills" / "arabic-typography-fonts" / "SKILL.md",
            config_root / "skills" / "cineflow-ai-studio" / "SKILL.md",
            config_root
            / "skills"
            / "cineflow-ai-studio"
            / "references"
            / "17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md",
            config_root
            / "skills"
            / "cineflow-ai-studio"
            / "references"
            / "20-typography-design-schools-and-academic-videos.md",
        ])
    # Deduplicate preserving order while returning existing files/dirs only
    seen: set = set()
    existing: List[Path] = []
    for t in targets:
        rp = t.resolve()
        if rp not in seen and rp.exists():
            seen.add(rp)
            existing.append(rp)
    return existing


def run_leak_scan(paths: Optional[Sequence[Union[str, Path]]] = None) -> Dict[str, Any]:
    """Scan reusable skill files for hardcoded local home paths or OS username leaks."""
    targets = [Path(p) for p in paths] if paths else _default_leak_scan_targets()
    current_user = getpass.getuser().strip()
    user_re = (
        re.compile(rf"(?<![A-Za-z0-9_]){re.escape(current_user)}(?![A-Za-z0-9_])", re.IGNORECASE)
        if len(current_user) >= 3 and current_user.lower() not in _GENERIC_CI_SYSTEM_USERS
        else None
    )

    files_to_scan: List[Path] = []
    for t in targets:
        if t.is_file():
            files_to_scan.append(t)
        elif t.is_dir():
            for p in sorted(t.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts and p.suffix.lower() in _SCAN_EXTS:
                    files_to_scan.append(p)

    findings: List[Dict[str, Any]] = []
    for fp in files_to_scan:
        try:
            content = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, line in enumerate(content.splitlines(), start=1):
            for label, rx in (
                ("windows_user_path", _WIN_USER_PATH_RE),
                ("macos_user_path", _MAC_USER_PATH_RE),
                ("linux_home_path", _HOME_LINUX_PATH_RE),
            ):
                m = rx.search(line)
                if m:
                    findings.append({
                        "file": str(fp),
                        "line": lineno,
                        "type": label,
                        "snippet": m.group(0),
                    })
            if user_re is not None:
                m_u = user_re.search(line)
                if m_u:
                    findings.append({
                        "file": str(fp),
                        "line": lineno,
                        "type": "local_os_username",
                        "snippet": m_u.group(0),
                    })

    return {
        "passed": len(findings) == 0,
        "scanned_files": len(files_to_scan),
        "finding_count": len(findings),
        "findings": findings,
    }


def _font_supports_arabic(font_path: Path, font_entry: Dict[str, Any]) -> bool:
    """Inspect SFNT `cmap` (format 4/12) for Arabic script coverage (`U+0627`/`U+0628`)."""
    try:
        data = font_path.read_bytes()
        if len(data) < 12:
            return False
        _, num_tables = struct.unpack(">IH", data[:6])
        cmap_info: Optional[Tuple[int, int]] = None
        for idx in range(num_tables):
            off = 12 + idx * 16
            if off + 16 > len(data):
                break
            tag = data[off : off + 4].decode("latin1", errors="replace")
            if tag == "cmap":
                _, t_off, t_len = struct.unpack(">III", data[off + 4 : off + 16])
                cmap_info = (t_off, t_len)
                break
        if cmap_info is not None:
            c_off, c_len = cmap_info
            c_end = min(len(data), c_off + c_len)
            if c_off + 4 <= c_end:
                _, n_sub = struct.unpack(">HH", data[c_off : c_off + 4])
                for i in range(n_sub):
                    rec = c_off + 4 + i * 8
                    if rec + 8 > c_end:
                        break
                    _, _, sub_off = struct.unpack(">HHI", data[rec : rec + 8])
                    pos = c_off + sub_off
                    if pos + 2 > c_end:
                        continue
                    fmt = struct.unpack(">H", data[pos : pos + 2])[0]
                    if fmt == 4 and pos + 14 <= c_end:
                        seg_cnt_x2 = struct.unpack(">H", data[pos + 6 : pos + 8])[0]
                        seg_cnt = seg_cnt_x2 // 2
                        ends_off = pos + 14
                        starts_off = ends_off + seg_cnt * 2 + 2
                        if starts_off + seg_cnt * 2 <= c_end:
                            ends = struct.unpack(f">{seg_cnt}H", data[ends_off : ends_off + seg_cnt * 2])
                            starts = struct.unpack(f">{seg_cnt}H", data[starts_off : starts_off + seg_cnt * 2])
                            for s_cp, e_cp in zip(starts, ends):
                                if s_cp <= 0x0627 <= e_cp or s_cp <= 0x0628 <= e_cp:
                                    return True
                    elif fmt == 12 and pos + 16 <= c_end:
                        n_grp = struct.unpack(">I", data[pos + 12 : pos + 16])[0]
                        for g in range(n_grp):
                            g_off = pos + 16 + g * 12
                            if g_off + 12 > c_end:
                                break
                            s_cp, e_cp, _ = struct.unpack(">III", data[g_off : g_off + 12])
                            if s_cp <= 0x0627 <= e_cp or s_cp <= 0x0628 <= e_cp:
                                return True
                return False
    except OSError:
        pass
    cat = str(font_entry.get("category") or "").lower()
    return not cat.startswith("latin_")


def check_font_vault(fonts_dir: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """
    Verify all vault fonts are static (zero SFNT `fvar` table) and resolve cleanly in FFmpeg `libass`.
    Probes Arabic-capable fonts with Arabic text and Latin-only OFL fonts with Latin text.
    """
    vdir = resolve_fonts_dir(fonts_dir)
    if not vdir.exists():
        return {"passed": False, "error": f"Fonts directory does not exist: {vdir}"}

    reg = load_font_registry(vdir)
    fonts = reg["fonts"]
    if not fonts:
        return {"passed": False, "error": f"No .ttf/.otf font files found in {vdir}"}

    fvar_failures: List[str] = []
    style_lines: List[str] = []
    event_lines: List[str] = []
    expected_styles: List[Tuple[str, str, str]] = []
    unique_style_keys: set = set()

    for idx, f in enumerate(fonts):
        sfnt = f["sfnt"]
        if sfnt["has_fvar"]:
            fvar_failures.append(f"{f['slug']} contains variable 'fvar' table (must be static .ttf/.otf).")
        # Pick exact DirectWrite Fontname & Bold/Italic flags matching SFNT name IDs 1 & 2
        fam1 = sfnt["family_name_1"] or f.get("family", "")
        sub2 = (sfnt["subfamily_name_2"] or "").lower()
        bold_flag = -1 if sub2 in ("bold", "gras", "عريض", "عريض مائل") else 0
        italic_flag = -1 if sub2 in ("italic", "slanted", "مائل", "عريض مائل") else 0
        sname = f"F{idx}"
        unique_style_keys.add((fam1.lower(), bold_flag, italic_flag))
        style_lines.append(
            f"Style: {sname},{fam1},104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,{bold_flag},{italic_flag},0,0,100,100,0,0,1,4,0,5,105,165,0,1"
        )
        disk_p = Path(str(f.get("disk_path") or (vdir / f["slug"])))
        sample_txt = "تجربة" if _font_supports_arabic(disk_p, f) else "Abc 123"
        event_lines.append(f"Dialogue: 0,0:00:00.00,0:00:00.50,{sname},,0,0,0,,{{\\pos(510,410)}}{sample_txt}")
        expected_styles.append((f["slug"], fam1, sfnt["postscript_name_6"]))

    ass_txt = "\n".join([
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        *style_lines,
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *event_lines,
        "",
    ])

    fallback_hits: List[str] = []
    fontselect_logs: List[str] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        ass_file = Path(tmpdir) / "vault_probe.ass"
        ass_file.write_text(ass_txt, encoding="utf-8")
        vf = f"ass=filename='{ff_filter_escape(ass_file)}':fontsdir='{ff_filter_escape(vdir)}'"
        proc = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "verbose",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=1080x1920:d=0.2",
                "-vf",
                vf,
                "-frames:v",
                "1",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
        fontselect_logs = [ln.strip() for ln in proc.stderr.splitlines() if "fontselect:" in ln]
        for ln in fontselect_logs:
            if any(fb in ln for fb in ("-> Arial", "-> Tahoma", "-> DejaVu", "-> Segoe")):
                fallback_hits.append(ln)

    return {
        "passed": (len(fvar_failures) == 0 and len(fallback_hits) == 0 and len(fontselect_logs) >= len(unique_style_keys)),
        "fonts_dir": str(vdir),
        "registry_version": reg["registry_version"],
        "registry_count": reg["registry_count"],
        "disk_font_count": reg["disk_font_count"],
        "unique_ass_style_count": len(unique_style_keys),
        "fvar_failures": fvar_failures,
        "fallback_hits": fallback_hits,
        "fontselect_resolved_count": len(fontselect_logs),
        "fontselect_sample": fontselect_logs[:10],
    }


def verify_mp4(
    mp4_path: Union[str, Path],
    *,
    ass_path: Optional[Union[str, Path]] = None,
    fonts_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Verify MP4 geometry/codecs, EBU R128 loudness (-14.4 LUFS +-0.2, TP <= -1.5), and ASS safe zones."""
    mp4 = Path(mp4_path).resolve()
    if not mp4.exists():
        raise FileNotFoundError(f"MP4 file not found: {mp4}")

    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(mp4)],
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )
    info = json.loads(probe.stdout)
    v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)

    issues: List[str] = []
    if not v_stream:
        issues.append("Missing video stream.")
    else:
        if int(v_stream.get("width", 0)) != 1080 or int(v_stream.get("height", 0)) != 1920:
            issues.append(f"Resolution {v_stream.get('width')}x{v_stream.get('height')} != 1080x1920.")
        if str(v_stream.get("codec_name", "")).lower() != "h264":
            issues.append(f"Video codec {v_stream.get('codec_name')} != h264.")

    if not a_stream:
        issues.append("Missing audio stream.")
    else:
        if int(a_stream.get("sample_rate", 0)) != 48000:
            issues.append(f"Audio sample rate {a_stream.get('sample_rate')} != 48000.")
        if int(a_stream.get("channels", 0)) != 2:
            issues.append(f"Audio channels {a_stream.get('channels')} != 2.")

    ebur = _measure_ebur128(mp4)
    if abs(ebur["integrated_lufs"] - (-14.4)) > 0.2:
        issues.append(f"Integrated loudness {ebur['integrated_lufs']:.2f} LUFS outside -14.4 +-0.2 LUFS.")
    if ebur["true_peak_dbtp"] > -1.5:
        issues.append(f"True Peak {ebur['true_peak_dbtp']:.2f} dBTP > -1.5 dBTP ceiling.")

    ass_report: Optional[Dict[str, Any]] = None
    resolved_ass: Optional[Path] = None
    if ass_path is not None:
        resolved_ass = Path(ass_path).resolve()
    elif (mp4.parent / "captions.ass").exists():
        resolved_ass = (mp4.parent / "captions.ass").resolve()

    if resolved_ass is not None and resolved_ass.exists():
        ass_report = audit_ass_safe_zone(resolved_ass, fonts_dir=fonts_dir)
        if not ass_report["passed"]:
            issues.extend(ass_report["violations"])

    return {
        "passed": len(issues) == 0,
        "mp4_path": str(mp4),
        "video": {
            "codec": v_stream.get("codec_name") if v_stream else None,
            "width": v_stream.get("width") if v_stream else None,
            "height": v_stream.get("height") if v_stream else None,
            "pix_fmt": v_stream.get("pix_fmt") if v_stream else None,
        },
        "audio": {
            "codec": a_stream.get("codec_name") if a_stream else None,
            "sample_rate": a_stream.get("sample_rate") if a_stream else None,
            "channels": a_stream.get("channels") if a_stream else None,
        },
        "ebur128": ebur,
        "ass_safe_zone": ass_report,
        "issues": issues,
    }


def slice_speech_065x(
    wav_path: Union[str, Path],
    out_dir: Union[str, Path],
    *,
    min_silence_ms: int = 220,
    min_turn_ms: int = 240,
    pad_ms: int = 80,
    rms_threshold: float = 0.015,
) -> Dict[str, Any]:
    """
    Detect active speech turns in `wav_path`, slice each turn, and export `atempo=0.65` WAVs
    for mandatory 0.65x phoneme microscope forensic verification.
    """
    src = Path(wav_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Audio file for 0.65x slicing not found: {src}")
    dest = Path(out_dir).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        mono_48k = Path(tmpdir) / "mono_48k.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(src),
                "-ar",
                "48000",
                "-ac",
                "1",
                "-c:a",
                "pcm_s16le",
                str(mono_48k),
            ],
            check=True,
            timeout=60,
        )
        with wave.open(str(mono_48k), "rb") as wf:
            sr = wf.getframerate()
            pcm_bytes = wf.readframes(wf.getnframes())

        samples = array.array("h")
        samples.frombytes(pcm_bytes)
        total_n = len(samples)
        win_n = int(0.020 * sr)  # 20ms frame
        scale = 1.0 / 32768.0

        active_frames: List[bool] = []
        for s0 in range(0, total_n, win_n):
            s1 = min(total_n, s0 + win_n)
            sq = 0.0
            for idx in range(s0, s1):
                v = samples[idx] * scale
                sq += v * v
            rms = math.sqrt(sq / max(1, s1 - s0))
            active_frames.append(rms >= rms_threshold)

        # Bridge short internal pauses (< min_silence_ms)
        min_sil_frames = max(1, int(round(min_silence_ms / 20.0)))
        min_turn_frames = max(1, int(round(min_turn_ms / 20.0)))
        pad_frames = max(0, int(round(pad_ms / 20.0)))

        raw_spans: List[Tuple[int, int]] = []
        in_seg = False
        seg_start = 0
        sil_run = 0
        for f_idx, is_act in enumerate(active_frames):
            if is_act:
                if not in_seg:
                    in_seg = True
                    seg_start = f_idx
                sil_run = 0
            else:
                if in_seg:
                    sil_run += 1
                    if sil_run >= min_sil_frames:
                        raw_spans.append((seg_start, f_idx - sil_run + 1))
                        in_seg = False
                        sil_run = 0
        if in_seg:
            raw_spans.append((seg_start, len(active_frames)))

        turns: List[Dict[str, Any]] = []
        for f0, f1 in raw_spans:
            if (f1 - f0) < min_turn_frames:
                continue
            p0 = max(0, f0 - pad_frames)
            p1 = min(len(active_frames), f1 + pad_frames)
            s0 = p0 * win_n
            s1 = min(total_n, p1 * win_n)
            t_idx = len(turns) + 1
            raw_turn = dest / f"turn_{t_idx:02d}_100x.wav"
            slow_turn = dest / f"turn_{t_idx:02d}_065x.wav"

            out_wf: Any = wave.open(str(raw_turn), "wb")
            with out_wf:
                out_wf.setnchannels(1)
                out_wf.setsampwidth(2)
                out_wf.setframerate(sr)
                out_wf.writeframes(samples[s0:s1].tobytes())

            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(raw_turn),
                    "-af",
                    "atempo=0.65",
                    "-ar",
                    str(sr),
                    "-ac",
                    "1",
                    "-c:a",
                    "pcm_s16le",
                    str(slow_turn),
                ],
                check=True,
                timeout=30,
            )
            turns.append({
                "turn": t_idx,
                "start_s": round(s0 / sr, 3),
                "end_s": round(s1 / sr, 3),
                "duration_s": round((s1 - s0) / sr, 3),
                "wav_100x": str(raw_turn),
                "wav_065x": str(slow_turn),
            })

    manifest_path = dest / "phoneme_065x_manifest.json"
    report = {
        "source_wav": str(src),
        "out_dir": str(dest),
        "tempo": 0.65,
        "turn_count": len(turns),
        "turns": turns,
    }
    manifest_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def _try_import_typography_engine() -> Optional[Any]:
    """Optional import of `cineflow-ai-studio/scripts/typography_engine.py` when present."""
    candidates = [
        SKILL_ROOT.parent.parent / "scripts",
        SKILL_ROOT.parent / "cineflow-ai-studio" / "scripts",
    ]
    for sdir in candidates:
        te_path = sdir / "typography_engine.py"
        if te_path.is_file():
            if str(sdir) not in sys.path:
                sys.path.insert(0, str(sdir))
            try:
                import typography_engine  # type: ignore  # pylint: disable=import-outside-toplevel
                return typography_engine
            except (ImportError, OSError, SyntaxError, ValueError, RuntimeError):
                return None
    return None


def lint_rtl_code(source_text: str, *, filename: str = "snippet.html") -> Dict[str, Any]:
    """Lint HTML/CSS/JS snippet for Arabic RTL shaping & typography safety."""
    te = _try_import_typography_engine()
    if te is not None and hasattr(te, "lint_arabic_typography_code"):
        rep = te.lint_arabic_typography_code(source_text, filename=filename)
        norm_issues: List[Dict[str, Any]] = []
        for iss in rep.get("issues", []):
            item = dict(iss)
            rid = item.get("rule_id") or item.get("rule") or ""
            item["rule_id"] = rid
            item["rule"] = rid
            norm_issues.append(item)
        rep["issues"] = norm_issues
        return rep

    has_ar_ctx = bool(
        _AR_CHAR_RE.search(source_text)
        or re.search(r'dir\s*=\s*["\']rtl["\']|lang\s*=\s*["\']ar["\']', source_text, re.IGNORECASE)
    )
    if not has_ar_ctx:
        return {"passed": True, "arabic_context": False, "issue_count": 0, "issues": [], "filename": filename}

    issues: List[Dict[str, str]] = []

    def _push(rule_id: str, detail: str) -> None:
        issues.append({"rule_id": rule_id, "rule": rule_id, "detail": detail})

    for m in _LETTER_SPACING_RE.finditer(source_text):
        val = m.group(1).strip().lower()
        if val not in ("0", "0px", "0em", "0rem", "normal", "inherit", "initial"):
            _push("AR_LETTER_SPACING_NONZERO", f"letter-spacing: {val} breaks cursive Arabic joins.")
    if _WORD_BREAK_ALL_RE.search(source_text):
        _push("AR_WORD_BREAK_ALL", "word-break: break-all / overflow-wrap: anywhere breaks Arabic ligatures.")
    if _LIGATURE_OFF_RE.search(source_text):
        _push("AR_LIGATURE_DISABLED", "Disabling ligatures/OpenType features corrupts Arabic shaping.")
    for m in _LINE_HEIGHT_RE.finditer(source_text):
        num = float(m.group(1))
        unit = (m.group(2) or "").lower()
        if unit in ("", "em", "rem") and num < 1.35:
            _push("AR_TIGHT_LINE_HEIGHT", f"line-height {num}{unit} < 1.35 clips Arabic harakat/descenders.")
    if _TEXT_TRANSFORM_RE.search(source_text):
        _push("AR_TEXT_TRANSFORM_CASE", "text-transform uppercase/capitalize can interfere with mixed BiDi runs.")
    if _BIDI_OVERRIDE_RE.search(source_text):
        _push("AR_BIDI_OVERRIDE", "unicode-bidi override reverses visual Arabic character order.")
    if _VERTICAL_WRITING_RE.search(source_text):
        _push("AR_VERTICAL_WRITING_MODE", "vertical writing-mode breaks cursive Arabic shaping.")
    if re.search(r"[\u0621-\u064A]\u200C[\u0621-\u064A]", source_text):
        _push("AR_STRAY_ZWNJ", "Stray ZWNJ (U+200C) inside Arabic cursive run.")
    if _CHAR_SPLIT_RE.search(source_text):
        _push("AR_CHAR_SPLIT_ANIMATION", "Per-character .split('') or SplitText chars breaks Arabic cursive ligatures.")
    if "<" in source_text and _AR_CHAR_RE.search(source_text) and not re.search(r'dir\s*=\s*["\']rtl["\']', source_text, re.IGNORECASE):
        _push("AR_MISSING_RTL_DIR", "HTML/JSX Arabic block is missing explicit dir=\"rtl\".")

    return {
        "passed": len(issues) == 0,
        "arabic_context": True,
        "issue_count": len(issues),
        "issues": issues,
        "filename": filename,
    }


def lint_ass_rtl_text(ass_text: str, *, label: str = "captions.ass", require_ruqaa_zwj: bool = False) -> Dict[str, Any]:
    """Audit ASS script content for RTL wrapping, line length, typography floor, and shaping invariants."""
    issues: List[str] = []
    style_fonts: Dict[str, str] = {}
    dialogue_count = 0

    for line in ass_text.splitlines():
        if line.startswith("Style:"):
            cols = line.split(",")
            if len(cols) >= 3:
                sname = cols[0].replace("Style:", "").strip()
                style_fonts[sname] = cols[1].strip()
                fs = float(cols[2])
                if "hook" in sname.lower() and fs < 118.0:
                    issues.append(f"{label}: Style {sname} size {fs}px < 118px hook floor.")
                elif "caption" in sname.lower() and fs < 104.0:
                    issues.append(f"{label}: Style {sname} size {fs}px < 104px burst floor.")
        elif line.startswith("Dialogue:"):
            parts = line.split(",", 9)
            if len(parts) < 10:
                continue
            dialogue_count += 1
            sname = parts[3].strip()
            body = parts[9]
            stripped_lead = re.sub(r"^\{[^}]*\}", "", body)
            if _MIDLINE_COLOR_RE.search(stripped_lead):
                issues.append(f"{label}: Mid-line ASS color tag breaks Arabic shaping in {body!r}")
            if "\u2014" in stripped_lead or "—" in stripped_lead:
                issues.append(f"{label}: Em-dash found in ASS event: {stripped_lead!r}")
            if re.search(r"[\u0621-\u064A]\u200C[\u0621-\u064A]", stripped_lead):
                issues.append(f"{label}: Stray ZWNJ inside Arabic run: {stripped_lead!r}")
            if _AR_CHAR_RE.search(stripped_lead):
                if RLE not in stripped_lead or PDF not in stripped_lead:
                    issues.append(f"{label}: Arabic ASS line missing RLE/PDF BiDi wrapping: {stripped_lead!r}")
                sub_lines = stripped_lead.split("\\N")
                if len(sub_lines) > 2:
                    issues.append(f"{label}: Event has {len(sub_lines)} lines (>2 max): {stripped_lead!r}")
                for sl in sub_lines:
                    base_only = _HARAKAT_STRIP_RE.sub("", sl).strip()
                    if len(base_only) > 16:
                        issues.append(f"{label}: Line exceeds safe base char limit ({len(base_only)} > 16): {base_only!r}")
                    if len([w for w in base_only.split() if w.strip()]) > 3:
                        issues.append(f"{label}: Line exceeds 3 words: {base_only!r}")
                fam_used = style_fonts.get(sname, "")
                if require_ruqaa_zwj or "ruqaa" in fam_used.lower():
                    harakat_keep_zwj = re.sub(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]", "", stripped_lead)
                    if re.search(r"[\u0628\u062A\u062B\u062C\u062D\u062E\u0633-\u063A\u0641-\u0647\u064A]ة", harakat_keep_zwj):
                        issues.append(f"{label}: Aref Ruqaa missing ZWJ before 'ة' in {stripped_lead!r}")

    return {
        "passed": len(issues) == 0,
        "label": label,
        "dialogue_count": dialogue_count,
        "issue_count": len(issues),
        "issues": issues,
    }


def check_rtl_shaping(
    paths: Optional[Sequence[Union[str, Path]]] = None,
    *,
    fonts_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Run RTL & Arabic shaping checks across supplied `.ass`/`.html`/`.css`/`.js` paths,
    or across all 9 domains' synthesized ASS scripts when no paths are supplied.
    """
    reports: List[Dict[str, Any]] = []
    if paths:
        for p in paths:
            fp = Path(p)
            if not fp.exists():
                reports.append({"passed": False, "label": str(fp), "issues": [f"File not found: {fp}"]})
                continue
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if fp.suffix.lower() == ".ass":
                reports.append(lint_ass_rtl_text(txt, label=str(fp)))
            else:
                reports.append(lint_rtl_code(txt, filename=str(fp)))
    else:
        for did in DOMAINS:
            dom = get_domain(did)
            events: List[Dict[str, Any]] = []
            t_cur = 0.0
            for act in dom["acts"]:
                for idx, burst in enumerate(act.get("display_bursts", [])):
                    zone = "hook" if (act["act"] == 1 and idx == 0) else "caption"
                    events.append({
                        "text": burst,
                        "start_s": round(t_cur, 2),
                        "end_s": round(t_cur + 1.5, 2),
                        "zone": zone,
                    })
                    t_cur += 1.6
            built = build_ass_and_srt(events, domain_id=did, fonts_dir=fonts_dir)
            reports.append(lint_ass_rtl_text(built["ass_text"], label=f"domain:{did}"))

    all_passed = all(bool(r.get("passed")) for r in reports)
    return {
        "passed": all_passed,
        "checked_count": len(reports),
        "reports": reports,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for automated QA checks on psychological-metaphor-reels."""
    parser = argparse.ArgumentParser(description="Psychological-Metaphor Reels v2.1 Automated QA Auditor")
    parser.add_argument("--leak-scan", action="store_true", help="Scan skill and companion files for path/user leaks")
    parser.add_argument("--check-fonts", action="store_true", help="Verify static SFNT fonts and libass fontselect")
    parser.add_argument("--check-rtl", nargs="*", default=None, help="Verify Arabic RTL shaping & ASS/HTML/CSS rules (optional file list)")
    parser.add_argument("--fonts-dir", default=None, help="Optional override for Arabic studio font vault")
    parser.add_argument("--verify-mp4", default=None, help="Verify MP4 specs, EBU R128 loudness, and paired ASS safe zone")
    parser.add_argument("--ass", default=None, help="Optional explicit ASS path for safe-zone pixel audit")
    parser.add_argument("--slice-065x", default=None, help="Source Arabic WAV to slice into 0.65x phoneme turns")
    parser.add_argument("--out-065x", default=None, help="Output directory for 0.65x phoneme turn WAVs")
    args = parser.parse_args(argv)

    if not any([args.leak_scan, args.check_fonts, args.check_rtl is not None, args.verify_mp4, args.ass, args.slice_065x]):
        parser.print_help()
        return 1

    results: Dict[str, Any] = {}
    overall_ok = True

    if args.leak_scan:
        r = run_leak_scan()
        results["leak_scan"] = r
        overall_ok = overall_ok and bool(r["passed"])

    if args.check_fonts:
        r = check_font_vault(args.fonts_dir)
        results["font_vault"] = r
        overall_ok = overall_ok and bool(r["passed"])

    if args.check_rtl is not None:
        r = check_rtl_shaping(args.check_rtl or None, fonts_dir=args.fonts_dir)
        results["rtl_shaping"] = r
        overall_ok = overall_ok and bool(r["passed"])

    if args.verify_mp4:
        r = verify_mp4(args.verify_mp4, ass_path=args.ass, fonts_dir=args.fonts_dir)
        results["verify_mp4"] = r
        overall_ok = overall_ok and bool(r["passed"])
    elif args.ass:
        r = audit_ass_safe_zone(args.ass, fonts_dir=args.fonts_dir)
        results["ass_safe_zone"] = r
        overall_ok = overall_ok and bool(r["passed"])

    if args.slice_065x:
        out_dir = args.out_065x or str(Path(args.slice_065x).resolve().parent / "phoneme_065x")
        r = slice_speech_065x(args.slice_065x, out_dir)
        results["slice_065x"] = r

    results["passed"] = overall_ok
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if overall_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
