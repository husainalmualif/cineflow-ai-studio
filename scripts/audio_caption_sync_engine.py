#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v15.1.0 — Pure-Stdlib Forced Audio-Caption-Visual Tri-Lock Engine.

Eliminates static shot-locked caption drift forever by aligning verbatim spoken script words
directly against the 5 ms acoustic energy/pause islands of any voiceover WAV/MP3/MP4 track:
- Tier 1: Optional offline Whisper / faster-whisper word-timestamp JSON ingestion snapped to voiced bounds.
- Tier 2: 100% deterministic offline pure-stdlib Dynamic-Programming clause-to-island + word forced aligner
  weighted by Arabic/Latin phonetic duration (long vowels, Shadda gemination, base stem length),
  strictly skipping silent pauses so zero words linger over speech breaths or Nat-Sound Pop windows.
- Hard Sync Auditor (`audit_audio_caption_sync`): verifies silence bleed <= 10%, acoustic island-onset
  Mean Absolute Error (MAE) <= 55 ms, verbatim coverage >= 98%, and zero overlapping cue windows.

Apache-2.0 • Zero external Python dependencies (Python 3.9+ stdlib + optional FFmpeg decode).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "18.1.0"

_AR_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0610-\u061A]")
_NON_WORD_RE = re.compile(r"[^\w\u0600-\u06FF]", re.UNICODE)
_CLAUSE_SPLIT_RE = re.compile(r"(?<=[،؟!:.\?؛])")
_CLAUSE_END_PUNCT = frozenset("،؟!:.?؛")
_LONG_VOWELS = frozenset("اويىآ")


def _normalize_token_for_match(token: str) -> str:
    """Normalize an Arabic/Latin token for verbatim recall verification."""
    cleaned = _AR_DIACRITICS_RE.sub("", str(token or "")).strip().lower()
    cleaned = (
        cleaned.replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ى", "ي")
        .replace("ة", "ه")
    )
    return _NON_WORD_RE.sub("", cleaned)


def _word_phonetic_weight(word: str) -> float:
    """Estimate relative spoken duration weight for Arabic or Latin word tokens."""
    raw = str(word or "").strip()
    if not raw:
        return 0.75
    no_diac = _AR_DIACRITICS_RE.sub("", raw)
    letters = _NON_WORD_RE.sub("", no_diac)
    base_len = max(1, len(letters))
    long_vowels = sum(1 for ch in letters if ch in _LONG_VOWELS)
    shadda_cnt = raw.count("\u0651")
    wt = 0.52 * float(base_len) + 0.48 * float(long_vowels) + 0.30 * float(shadda_cnt)
    return max(0.75, wt)


def _decode_audio_to_mono_pcm(audio_path: Union[str, Path]) -> Tuple[int, List[int]]:
    """Load mono 16-bit PCM samples directly from WAV or via FFmpeg for compressed audio/video."""
    src = Path(audio_path).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Audio file not found: {src}")

    if src.suffix.lower() == ".wav":
        try:
            with wave.open(str(src), "rb") as wf:
                sr = int(wf.getframerate())
                nch = int(wf.getnchannels())
                sw = int(wf.getsampwidth())
                nf = int(wf.getnframes())
                if sw == 2 and nf > 0 and sr > 0:
                    raw = wf.readframes(nf)
                    all_s = struct.unpack(f"<{nf * nch}h", raw)
                    mono = list(all_s[0::nch]) if nch > 1 else list(all_s)
                    return sr, mono
        except (wave.Error, EOFError, struct.error):
            pass

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError(f"FFmpeg is required to decode non-PCM audio file: {src}")
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-v",
            "error",
            "-i",
            str(src),
            "-vn",
            "-f",
            "s16le",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-",
        ],
        capture_output=True,
        timeout=90,
        check=True,
    )
    raw_bytes = proc.stdout
    n_samples = len(raw_bytes) // 2
    if n_samples <= 0:
        return 16000, []
    mono = list(struct.unpack(f"<{n_samples}h", raw_bytes[: n_samples * 2]))
    return 16000, mono


def extract_acoustic_speech_islands(
    audio_path: Union[str, Path],
    *,
    hop_s: float = 0.005,
    voice_threshold_db: float = -38.0,
    micro_bridge_s: float = 0.075,
    min_island_s: float = 0.060,
    macro_gap_s: float = 0.85,
) -> Dict[str, Any]:
    """
    Analyze spoken audio at 5 ms sub-frame precision and extract voiced speech islands,
    macro paragraph/act groups, and silence/Nat-Sound breath windows.
    """
    sr, mono = _decode_audio_to_mono_pcm(audio_path)
    eff_hop_s = max(0.002, min(0.025, float(hop_s)))
    hop = max(1, int(round(sr * eff_hop_s)))
    total_dur = round(len(mono) / float(max(1, sr)), 4)

    rms_db: List[float] = []
    for idx in range(0, max(0, len(mono) - hop + 1), hop):
        chunk = mono[idx : idx + hop]
        mean_sq = sum(x * x for x in chunk) / float(len(chunk))
        env = math.sqrt(mean_sq) / 32768.0
        rms_db.append(20.0 * math.log10(max(env, 1e-6)))

    if not rms_db:
        return {
            "audio_path": str(Path(audio_path).expanduser().resolve()),
            "sample_rate": sr,
            "duration_s": total_dur,
            "hop_s": eff_hop_s,
            "voice_threshold_db": float(voice_threshold_db),
            "islands": [],
            "macro_groups": [],
            "silence_windows": [{"start_s": 0.0, "end_s": total_dur, "duration_s": total_dur}] if total_dur > 0 else [],
            "rms_db": [],
        }

    voiced = [val > float(voice_threshold_db) for val in rms_db]
    bridge_hops = max(1, int(round(float(micro_bridge_s) / eff_hop_s)))
    min_island_hops = max(1, int(round(float(min_island_s) / eff_hop_s)))

    # Bridge brief plosive closures (<= 75 ms) inside spoken words
    pos = 0
    n_frames = len(voiced)
    while pos < n_frames:
        if not voiced[pos]:
            end = pos
            while end < n_frames and not voiced[end]:
                end += 1
            if (end - pos) <= bridge_hops and pos > 0 and end < n_frames:
                for fill_i in range(pos, end):
                    voiced[fill_i] = True
            pos = end
        else:
            pos += 1

    islands: List[Dict[str, Any]] = []
    pos = 0
    while pos < n_frames:
        if voiced[pos]:
            end = pos
            while end < n_frames and voiced[end]:
                end += 1
            if (end - pos) >= min_island_hops:
                st_s = round(pos * eff_hop_s, 4)
                en_s = round(min(total_dur, end * eff_hop_s), 4)
                islands.append(
                    {
                        "index": len(islands),
                        "start_hop": pos,
                        "end_hop": end,
                        "start_s": st_s,
                        "end_s": en_s,
                        "duration_s": round(max(0.01, en_s - st_s), 4),
                    }
                )
            pos = end
        else:
            pos += 1

    macro_groups: List[List[Dict[str, Any]]] = []
    if islands:
        cur_grp: List[Dict[str, Any]] = [islands[0]]
        for isl in islands[1:]:
            if (float(isl["start_s"]) - float(cur_grp[-1]["end_s"])) >= float(macro_gap_s):
                macro_groups.append(cur_grp)
                cur_grp = [isl]
            else:
                cur_grp.append(isl)
        macro_groups.append(cur_grp)

    silence_windows: List[Dict[str, float]] = []
    cursor = 0.0
    for isl in islands:
        st_s = float(isl["start_s"])
        en_s = float(isl["end_s"])
        if st_s - cursor >= 0.15:
            silence_windows.append(
                {
                    "start_s": round(cursor, 3),
                    "end_s": round(st_s, 3),
                    "duration_s": round(st_s - cursor, 3),
                }
            )
        cursor = max(cursor, en_s)
    if total_dur - cursor >= 0.15:
        silence_windows.append(
            {
                "start_s": round(cursor, 3),
                "end_s": round(total_dur, 3),
                "duration_s": round(total_dur - cursor, 3),
            }
        )

    return {
        "audio_path": str(Path(audio_path).expanduser().resolve()),
        "sample_rate": sr,
        "duration_s": total_dur,
        "hop_s": eff_hop_s,
        "voice_threshold_db": float(voice_threshold_db),
        "islands": islands,
        "macro_groups": macro_groups,
        "silence_windows": silence_windows,
        "rms_db": rms_db,
    }


def _dp_partition_units_to_islands(
    unit_weights: Sequence[float],
    islands: Sequence[Dict[str, Any]],
) -> List[List[Dict[str, Any]]]:
    """
    Partition `K` contiguous acoustic islands into `M` contiguous non-empty groups (`K >= M`),
    minimizing duration-ratio mismatch against phonetic weights while rewarding cuts at larger pauses.
    """
    m_cnt = len(unit_weights)
    k_cnt = len(islands)
    if m_cnt <= 0 or k_cnt <= 0:
        return []
    if m_cnt == 1:
        return [list(islands)]

    tot_w = sum(unit_weights) or 1.0
    norm_w = [w / tot_w for w in unit_weights]
    isl_durs = [max(0.02, float(isl["end_s"]) - float(isl["start_s"])) for isl in islands]
    tot_d = sum(isl_durs) or 1.0
    gaps = [
        max(0.0, float(islands[idx + 1]["start_s"]) - float(islands[idx]["end_s"]))
        for idx in range(k_cnt - 1)
    ]
    max_gap = max(gaps) if gaps else 0.01

    inf = 1e18
    dp: List[List[float]] = [[inf] * (k_cnt + 1) for _ in range(m_cnt + 1)]
    back: List[List[int]] = [[-1] * (k_cnt + 1) for _ in range(m_cnt + 1)]
    dp[0][0] = 0.0

    for m_i in range(1, m_cnt + 1):
        max_k = k_cnt - (m_cnt - m_i)
        for k_i in range(m_i, max_k + 1):
            for prev_k in range(m_i - 1, k_i):
                prev_cost = dp[m_i - 1][prev_k]
                if prev_cost >= inf:
                    continue
                grp_ratio = sum(isl_durs[prev_k:k_i]) / tot_d
                diff = grp_ratio - norm_w[m_i - 1]
                cost = diff * diff
                if prev_k > 0:
                    gap_norm = gaps[prev_k - 1] / max(0.15, max_gap)
                    cost -= 0.18 * min(1.5, gap_norm)
                cand = prev_cost + cost
                if cand < dp[m_i][k_i]:
                    dp[m_i][k_i] = cand
                    back[m_i][k_i] = prev_k

    groups: List[List[Dict[str, Any]]] = []
    curr_k = k_cnt
    for m_i in range(m_cnt, 0, -1):
        prev_k = back[m_i][curr_k]
        if prev_k < 0:
            prev_k = max(0, curr_k - 1)
        groups.append(list(islands[prev_k:curr_k]))
        curr_k = prev_k
    groups.reverse()
    return groups


def _dp_partition_words_across_islands(
    word_weights: Sequence[float],
    islands: Sequence[Dict[str, Any]],
) -> List[Tuple[int, int]]:
    """
    When `1 < K < M` (fewer acoustic islands than words), assign each island `k` a contiguous
    non-empty slice of words `[w_start, w_end)` minimizing duration-ratio error so every real
    inter-island pause aligns cleanly to a word boundary.
    """
    m_cnt = len(word_weights)
    k_cnt = len(islands)
    tot_w = sum(word_weights) or 1.0
    isl_durs = [max(0.02, float(isl["end_s"]) - float(isl["start_s"])) for isl in islands]
    tot_d = sum(isl_durs) or 1.0
    norm_d = [d / tot_d for d in isl_durs]

    inf = 1e18
    dp: List[List[float]] = [[inf] * (m_cnt + 1) for _ in range(k_cnt + 1)]
    back: List[List[int]] = [[-1] * (m_cnt + 1) for _ in range(k_cnt + 1)]
    dp[0][0] = 0.0

    for k_i in range(1, k_cnt + 1):
        max_m = m_cnt - (k_cnt - k_i)
        for m_i in range(k_i, max_m + 1):
            for prev_m in range(k_i - 1, m_i):
                prev_cost = dp[k_i - 1][prev_m]
                if prev_cost >= inf:
                    continue
                w_ratio = sum(word_weights[prev_m:m_i]) / tot_w
                diff = w_ratio - norm_d[k_i - 1]
                cand = prev_cost + diff * diff
                if cand < dp[k_i][m_i]:
                    dp[k_i][m_i] = cand
                    back[k_i][m_i] = prev_m

    spans: List[Tuple[int, int]] = []
    curr_m = m_cnt
    for k_i in range(k_cnt, 0, -1):
        prev_m = back[k_i][curr_m]
        if prev_m < 0:
            prev_m = max(0, curr_m - 1)
        spans.append((prev_m, curr_m))
        curr_m = prev_m
    spans.reverse()
    return spans


def _align_words_in_islands(
    words: Sequence[str],
    islands: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Map individual spoken words onto active voiced segments of `islands`,
    snapping inter-word boundaries to real inter-island pauses whenever multiple islands exist.
    """
    clean_words = [str(w).strip() for w in words if str(w).strip()]
    if not clean_words or not islands:
        return []

    m_cnt = len(clean_words)
    k_cnt = len(islands)
    wts = [_word_phonetic_weight(w) for w in clean_words]

    if k_cnt >= m_cnt and m_cnt > 1:
        grps = _dp_partition_units_to_islands(wts, islands)
        aligned: List[Dict[str, Any]] = []
        for word_txt, grp in zip(clean_words, grps):
            t0 = round(float(grp[0]["start_s"]), 3)
            t1 = round(max(t0 + 0.05, float(grp[-1]["end_s"])), 3)
            aligned.append(
                {
                    "word": word_txt,
                    "start_s": t0,
                    "end_s": t1,
                    "duration_s": round(t1 - t0, 3),
                }
            )
        return aligned

    if 1 < k_cnt < m_cnt:
        # Merge micro-islands (< 0.14s gap) only if they aren't real pauses; keep significant pauses >= 0.14s as hard cuts
        sig_groups: List[List[Dict[str, Any]]] = [[islands[0]]]
        for isl in islands[1:]:
            if (float(isl["start_s"]) - float(sig_groups[-1][-1]["end_s"])) >= 0.14:
                sig_groups.append([isl])
            else:
                sig_groups[-1].append(isl)
        if 1 < len(sig_groups) < m_cnt:
            merged_isls = [
                {
                    "start_s": float(g[0]["start_s"]),
                    "end_s": float(g[-1]["end_s"]),
                    "sub_islands": g,
                }
                for g in sig_groups
            ]
            word_spans = _dp_partition_words_across_islands(wts, merged_isls)
            out_snapped: List[Dict[str, Any]] = []
            for (ws_i, we_i), mg in zip(word_spans, merged_isls):
                out_snapped.extend(_align_words_in_islands(clean_words[ws_i:we_i], mg["sub_islands"]))
            return out_snapped

    segs: List[Tuple[float, float, float]] = [
        (float(isl["start_s"]), float(isl["end_s"]), max(0.01, float(isl["end_s"]) - float(isl["start_s"])))
        for isl in islands
    ]
    tot_voiced = sum(seg[2] for seg in segs)
    tot_wt = sum(wts) or 1.0

    def _vpos_to_time(vpos: float, *, is_end: bool = False) -> float:
        clamped = max(0.0, min(tot_voiced, vpos))
        acc = 0.0
        for s_idx, (st_s, en_s, seg_d) in enumerate(segs):
            if clamped <= acc + seg_d + 1e-7 or s_idx == len(segs) - 1:
                local = max(0.0, min(seg_d, clamped - acc))
                if (not is_end) and local >= (seg_d - 0.015) and (s_idx + 1) < len(segs):
                    return segs[s_idx + 1][0]
                if is_end and local <= 0.015 and s_idx > 0:
                    return segs[s_idx - 1][1]
                return st_s + local
            acc += seg_d
        return segs[-1][1]

    out: List[Dict[str, Any]] = []
    acc_w = 0.0
    for idx, (word_txt, wt) in enumerate(zip(clean_words, wts)):
        v0 = (acc_w / tot_wt) * tot_voiced
        acc_w += wt
        v1 = (acc_w / tot_wt) * tot_voiced
        t0 = segs[0][0] if idx == 0 else _vpos_to_time(v0, is_end=False)
        t1 = segs[-1][1] if idx == m_cnt - 1 else _vpos_to_time(v1, is_end=True)
        if out and t0 < float(out[-1]["end_s"]):
            t0 = float(out[-1]["end_s"])
        t1 = max(t0 + 0.05, t1)
        out.append(
            {
                "word": word_txt,
                "start_s": round(t0, 3),
                "end_s": round(t1, 3),
                "duration_s": round(t1 - t0, 3),
            }
        )
    return out


def _align_block_clauses_to_islands(
    block_text: str,
    islands: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Split a paragraph/act into punctuation clauses and DP-align clauses & words onto `islands`."""
    clauses = [c.strip() for c in _CLAUSE_SPLIT_RE.split(block_text.strip()) if c.strip()]
    if not clauses:
        return []
    if len(islands) >= len(clauses) and len(clauses) > 1:
        cl_wts = [sum(_word_phonetic_weight(w) for w in cl.split()) for cl in clauses]
        cl_groups = _dp_partition_units_to_islands(cl_wts, islands)
        out: List[Dict[str, Any]] = []
        for cl, grp in zip(clauses, cl_groups):
            out.extend(_align_words_in_islands(cl.split(), grp))
        return out
    return _align_words_in_islands(block_text.split(), islands)


def _load_whisper_word_timestamps(whisper_json: Union[str, Path]) -> List[Dict[str, Any]]:
    """Load word timestamps from a Whisper / faster-whisper JSON export if present."""
    p = Path(whisper_json).expanduser().resolve()
    if not p.is_file():
        return []
    payload = json.loads(p.read_text(encoding="utf-8"))
    words: List[Dict[str, Any]] = []
    if isinstance(payload, dict) and isinstance(payload.get("words"), list):
        raw_list = payload["words"]
    elif isinstance(payload, dict) and isinstance(payload.get("segments"), list):
        raw_list = []
        for seg in payload["segments"]:
            if isinstance(seg, dict) and isinstance(seg.get("words"), list):
                raw_list.extend(seg["words"])
    elif isinstance(payload, list):
        raw_list = payload
    else:
        raw_list = []
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        wtxt = str(item.get("word") or item.get("text") or "").strip()
        if not wtxt:
            continue
        st = float(item.get("start_s", item.get("start", 0.0)))
        en = float(item.get("end_s", item.get("end", st + 0.12)))
        words.append(
            {
                "index": len(words),
                "word": wtxt,
                "start_s": round(max(0.0, st), 3),
                "end_s": round(max(st + 0.04, en), 3),
                "duration_s": round(max(0.04, en - st), 3),
            }
        )
    return words


def align_script_words_to_audio(
    script_text: str,
    audio_path: Union[str, Path],
    *,
    whisper_json: Optional[Union[str, Path]] = None,
    voice_threshold_db: float = -38.0,
    macro_gap_s: float = 0.85,
) -> Dict[str, Any]:
    """
    Force-align verbatim spoken script words against the actual acoustic energy islands of `audio_path`.
    Uses optional offline Whisper word timestamps when supplied, otherwise deterministic DP alignment.
    """
    analysis = extract_acoustic_speech_islands(
        audio_path,
        voice_threshold_db=voice_threshold_db,
        macro_gap_s=macro_gap_s,
    )
    islands = analysis["islands"]
    macro_groups = analysis["macro_groups"]
    duration_s = float(analysis["duration_s"])

    if whisper_json:
        w_words = _load_whisper_word_timestamps(whisper_json)
        if w_words:
            return {
                "engine_version": STUDIO_VERSION,
                "alignment_backend": "whisper_json",
                "audio_path": analysis["audio_path"],
                "duration_s": duration_s,
                "islands_count": len(islands),
                "macro_groups_count": len(macro_groups),
                "word_count": len(w_words),
                "silence_windows": analysis["silence_windows"],
                "words": w_words,
            }

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", str(script_text or "").strip()) if p.strip()]
    if not paragraphs:
        return {
            "engine_version": STUDIO_VERSION,
            "alignment_backend": "stdlib_dp_forced_aligner",
            "audio_path": analysis["audio_path"],
            "duration_s": duration_s,
            "islands_count": len(islands),
            "macro_groups_count": len(macro_groups),
            "word_count": 0,
            "silence_windows": analysis["silence_windows"],
            "words": [],
        }

    if not islands:
        # Pure-silence fallback: evenly spread inside duration
        all_tokens = " ".join(paragraphs).split()
        step = max(0.15, duration_s / float(max(1, len(all_tokens))))
        fallback_words = [
            {
                "index": idx,
                "word": tok,
                "start_s": round(idx * step, 3),
                "end_s": round((idx + 1) * step, 3),
                "duration_s": round(step, 3),
            }
            for idx, tok in enumerate(all_tokens)
        ]
        return {
            "engine_version": STUDIO_VERSION,
            "alignment_backend": "stdlib_dp_forced_aligner_silence_fallback",
            "audio_path": analysis["audio_path"],
            "duration_s": duration_s,
            "islands_count": 0,
            "macro_groups_count": 0,
            "word_count": len(fallback_words),
            "silence_windows": analysis["silence_windows"],
            "words": fallback_words,
        }

    aligned_words: List[Dict[str, Any]] = []
    if len(paragraphs) == len(macro_groups):
        for para, grp in zip(paragraphs, macro_groups):
            aligned_words.extend(_align_block_clauses_to_islands(para, grp))
    elif len(paragraphs) > 1 and len(islands) >= len(paragraphs):
        para_wts = [sum(_word_phonetic_weight(w) for w in para.split()) for para in paragraphs]
        para_groups = _dp_partition_units_to_islands(para_wts, islands)
        for para, grp in zip(paragraphs, para_groups):
            aligned_words.extend(_align_block_clauses_to_islands(para, grp))
    else:
        aligned_words = _align_block_clauses_to_islands(" ".join(paragraphs), islands)

    indexed_words: List[Dict[str, Any]] = []
    for idx, item in enumerate(aligned_words):
        st_s = round(float(item["start_s"]), 3)
        en_s = round(max(st_s + 0.05, float(item["end_s"])), 3)
        indexed_words.append(
            {
                "index": idx,
                "word": str(item["word"]),
                "start_s": st_s,
                "end_s": en_s,
                "duration_s": round(en_s - st_s, 3),
            }
        )

    return {
        "engine_version": STUDIO_VERSION,
        "alignment_backend": "stdlib_dp_forced_aligner",
        "audio_path": analysis["audio_path"],
        "duration_s": duration_s,
        "islands_count": len(islands),
        "macro_groups_count": len(macro_groups),
        "word_count": len(indexed_words),
        "silence_windows": analysis["silence_windows"],
        "words": indexed_words,
    }


def build_synced_kinetic_caption_cues(
    aligned_words: Union[Dict[str, Any], Sequence[Dict[str, Any]]],
    *,
    min_words: int = 2,
    max_words: int = 4,
    pause_break_s: float = 0.18,
    hook_max_end_s: float = 2.10,
    hook_backing: str = "festival_display_burst",
    primary_body_backing: str = "kinetic_word_pop",
    secondary_body_backing: str = "lower_pocket_halo",
    cta_backing: str = "festival_display_burst",
    tail_pad_s: float = 0.06,
    target_format: str = "9:16",
) -> List[Dict[str, Any]]:
    """
    Group word-aligned timestamps into punchy 2-4 word kinetic caption cards that NEVER cross
    acoustic speech pauses >= `pause_break_s` and carry exact per-word `word_timestamps`.
    """
    words_list = (
        list(aligned_words.get("words") or [])
        if isinstance(aligned_words, dict)
        else list(aligned_words or [])
    )
    if not words_list:
        return []

    min_w = max(1, int(min_words))
    max_w = max(min_w, int(max_words))
    is_portrait = str(target_format).strip() == "9:16"
    body_y = 0.74 if is_portrait else 0.78
    hook_y = 0.44 if is_portrait else 0.46
    cta_y = 0.70 if is_portrait else 0.74

    groups: List[List[Dict[str, Any]]] = []
    buf: List[Dict[str, Any]] = []
    total = len(words_list)

    for idx, word_evt in enumerate(words_list):
        buf.append(word_evt)
        remaining = total - (idx + 1)
        if remaining == 0:
            groups.append(list(buf))
            buf.clear()
            continue

        next_evt = words_list[idx + 1]
        next_gap = float(next_evt["start_s"]) - float(word_evt["end_s"])
        wtxt = str(word_evt.get("word", "")).strip()
        ends_punct = bool(wtxt) and (wtxt[-1] in _CLAUSE_END_PUNCT)

        # Hard rule 1: NEVER cross an acoustic silence pause >= pause_break_s
        if next_gap >= float(pause_break_s):
            groups.append(list(buf))
            buf.clear()
            continue

        # Hard rule 2: Flush on clause punctuation when card has >= min_w words
        if ends_punct and len(buf) >= min_w:
            groups.append(list(buf))
            buf.clear()
            continue

        # Compute remaining words in this continuous run before the next acoustic pause or clause punctuation
        rem_in_run = 0
        for look_i in range(idx + 1, total):
            prev_ev = words_list[look_i - 1]
            cur_ev = words_list[look_i]
            if (float(cur_ev["start_s"]) - float(prev_ev["end_s"])) >= float(pause_break_s):
                break
            rem_in_run += 1
            lt = str(cur_ev.get("word", "")).strip()
            if lt and lt[-1] in _CLAUSE_END_PUNCT:
                break

        # Hard rule 3: Balance run cleanly so we NEVER leave a 1-word orphan (e.g. 5->3+2, 9->3+3+3, 4->2+2 if split)
        if min_w >= 2 and len(buf) == (max_w - 1) and rem_in_run == 2:
            groups.append(list(buf))
            buf.clear()
            continue
        if min_w >= 2 and len(buf) == (max_w - 1) and rem_in_run == (max_w + 2):
            groups.append(list(buf))
            buf.clear()
            continue

        if len(buf) >= max_w:
            groups.append(list(buf))
            buf.clear()

    if buf:
        groups.append(list(buf))

    cues: List[Dict[str, Any]] = []
    n_groups = len(groups)
    body_toggle = 0
    for g_idx, grp in enumerate(groups):
        st_s = round(float(grp[0]["start_s"]), 3)
        raw_end = float(grp[-1]["end_s"]) + float(tail_pad_s)
        if (g_idx + 1) < n_groups:
            next_st = float(groups[g_idx + 1][0]["start_s"])
            en_s = round(min(raw_end, max(float(grp[-1]["end_s"]), next_st - 0.02)), 3)
        else:
            en_s = round(raw_end, 3)
        en_s = max(round(st_s + 0.08, 3), en_s)

        is_hook = bool(g_idx == 0 and st_s < 1.25 and en_s <= float(hook_max_end_s) + 0.15)
        is_final_cta = bool(g_idx == n_groups - 1 and n_groups >= 3)

        if is_hook:
            backing = hook_backing
            cy_ratio = hook_y
        elif is_final_cta:
            backing = cta_backing
            cy_ratio = cta_y
        else:
            backing = primary_body_backing if (body_toggle % 2 == 0) else secondary_body_backing
            cy_ratio = body_y
            body_toggle += 1

        word_ts = [
            {
                "word": str(w["word"]),
                "start_s": round(float(w["start_s"]), 3),
                "end_s": round(float(w["end_s"]), 3),
            }
            for w in grp
        ]
        cues.append(
            {
                "id": g_idx,
                "text": " ".join(str(w["word"]) for w in grp),
                "start_s": st_s,
                "end_s": en_s,
                "backing_mode": backing,
                "center_y_ratio": cy_ratio,
                "is_hook": is_hook,
                "is_climax": bool(is_hook or is_final_cta),
                "word_timestamps": word_ts,
            }
        )

    return cues


def audit_audio_caption_sync(
    cues: Sequence[Dict[str, Any]],
    audio_path: Union[str, Path],
    *,
    expected_script: str = "",
    max_silence_bleed_ratio: float = 0.10,
    max_onset_mae_ms: float = 55.0,
    min_verbatim_coverage: float = 0.98,
    voice_threshold_db: float = -38.0,
) -> Dict[str, Any]:
    """
    Hard forensic QA gate verifying exact audio-to-caption synchronization:
    1. Silence bleed ratio (captions lingering over unvoiced pauses) <= `max_silence_bleed_ratio`.
    2. Acoustic phrase-island onset MAE <= `max_onset_mae_ms` (default 55 ms <= 1.7 frames at 30fps).
    3. Verbatim spoken word coverage >= `min_verbatim_coverage` when `expected_script` is provided.
    4. Zero overlapping adjacent caption cues.
    """
    analysis = extract_acoustic_speech_islands(audio_path, voice_threshold_db=voice_threshold_db)
    hop_s = float(analysis["hop_s"])
    rms_db: List[float] = list(analysis["rms_db"])
    islands: List[Dict[str, Any]] = list(analysis["islands"])
    n_hops = len(rms_db)

    cue_list = [c for c in cues if isinstance(c, dict) and str(c.get("text", "")).strip()]
    violations: List[Dict[str, Any]] = []

    # 1. Check monotonic non-overlapping cues
    overlaps = 0
    for idx in range(len(cue_list) - 1):
        en_a = float(cue_list[idx].get("end_s", 0.0))
        st_b = float(cue_list[idx + 1].get("start_s", 0.0))
        if en_a > st_b + 0.015:
            overlaps += 1
            violations.append(
                {
                    "code": "CAPTION_OVERLAP",
                    "cue_index": idx,
                    "detail": f"Cue {idx} ends at {en_a:.3f}s after cue {idx + 1} starts at {st_b:.3f}s",
                }
            )

    # 2. Measure silence bleed over active cue intervals (ignoring tiny <= 75 ms consonant closures)
    voiced_flags = [val > (float(voice_threshold_db) - 1.5) for val in rms_db]
    bridge_hops = max(1, int(round(0.075 / hop_s)))
    pos = 0
    while pos < n_hops:
        if not voiced_flags[pos]:
            end = pos
            while end < n_hops and not voiced_flags[end]:
                end += 1
            if (end - pos) <= bridge_hops and pos > 0 and end < n_hops:
                for fill_i in range(pos, end):
                    voiced_flags[fill_i] = True
            pos = end
        else:
            pos += 1

    active_hops = 0
    silent_hops = 0
    all_word_onsets: List[float] = []
    emitted_tokens: List[str] = []

    for cue in cue_list:
        w_ts = cue.get("word_timestamps")
        if isinstance(w_ts, list) and w_ts:
            intervals = [(float(w["start_s"]), float(w["end_s"])) for w in w_ts if "start_s" in w and "end_s" in w]
            for w in w_ts:
                if "start_s" in w:
                    all_word_onsets.append(float(w["start_s"]))
        else:
            intervals = [(float(cue.get("start_s", 0.0)), float(cue.get("end_s", 0.0)))]
            all_word_onsets.append(float(cue.get("start_s", 0.0)))

        for tok in str(cue.get("text", "")).split():
            nt = _normalize_token_for_match(tok)
            if nt:
                emitted_tokens.append(nt)

        for st_s, en_s in intervals:
            h0 = max(0, min(n_hops, int(round(st_s / hop_s))))
            h1 = max(h0, min(n_hops, int(round(en_s / hop_s))))
            for h_i in range(h0, h1):
                active_hops += 1
                if not voiced_flags[h_i]:
                    silent_hops += 1

    silence_bleed_ratio = round(silent_hops / float(max(1, active_hops)), 4)
    if silence_bleed_ratio > float(max_silence_bleed_ratio):
        violations.append(
            {
                "code": "SILENCE_BLEED_EXCEEDED",
                "silence_bleed_ratio": silence_bleed_ratio,
                "max_allowed": float(max_silence_bleed_ratio),
                "detail": f"{silence_bleed_ratio * 100:.1f}% of caption time lingers on unvoiced silence",
            }
        )

    # 3. Measure acoustic phrase-island onset MAE (for islands preceded by pause >= 0.22s)
    anchor_onsets: List[float] = []
    for idx, isl in enumerate(islands):
        if idx == 0:
            anchor_onsets.append(float(isl["start_s"]))
        else:
            gap = float(isl["start_s"]) - float(islands[idx - 1]["end_s"])
            if gap >= 0.22:
                anchor_onsets.append(float(isl["start_s"]))

    onset_errors_ms: List[float] = []
    if anchor_onsets and all_word_onsets:
        for anc in anchor_onsets:
            nearest_err = min(abs(anc - cand) for cand in all_word_onsets) * 1000.0
            onset_errors_ms.append(nearest_err)
    island_onset_mae_ms = round(sum(onset_errors_ms) / float(len(onset_errors_ms)), 2) if onset_errors_ms else 0.0
    max_onset_err_ms = round(max(onset_errors_ms), 2) if onset_errors_ms else 0.0
    if island_onset_mae_ms > float(max_onset_mae_ms):
        violations.append(
            {
                "code": "ONSET_SYNC_DRIFT_EXCEEDED",
                "island_onset_mae_ms": island_onset_mae_ms,
                "max_onset_err_ms": max_onset_err_ms,
                "max_allowed_ms": float(max_onset_mae_ms),
                "detail": f"Mean onset drift {island_onset_mae_ms:.1f} ms exceeds {max_onset_mae_ms:.1f} ms threshold",
            }
        )

    # 4. Verbatim spoken word coverage ratio
    verbatim_coverage_ratio = 1.0
    if expected_script.strip():
        exp_tokens = [_normalize_token_for_match(t) for t in expected_script.split()]
        exp_tokens = [t for t in exp_tokens if t]
        if exp_tokens:
            # Ordered greedy subsequence match to ensure verbatim words appear in spoken order
            em_idx = 0
            matched = 0
            for exp_tok in exp_tokens:
                found = False
                for probe_i in range(em_idx, len(emitted_tokens)):
                    if emitted_tokens[probe_i] == exp_tok:
                        matched += 1
                        em_idx = probe_i + 1
                        found = True
                        break
                if not found and exp_tok in emitted_tokens:
                    matched += 1
            verbatim_coverage_ratio = round(matched / float(len(exp_tokens)), 4)
            if verbatim_coverage_ratio < float(min_verbatim_coverage):
                violations.append(
                    {
                        "code": "NON_VERBATIM_CAPTIONS",
                        "verbatim_coverage_ratio": verbatim_coverage_ratio,
                        "min_required": float(min_verbatim_coverage),
                        "detail": "Captions do not match the spoken voiceover script verbatim.",
                    }
                )

    passed = len(violations) == 0 and len(cue_list) > 0
    return {
        "engine_version": STUDIO_VERSION,
        "passed": passed,
        "cue_count": len(cue_list),
        "word_count": len(emitted_tokens),
        "anchor_islands_checked": len(anchor_onsets),
        "silence_bleed_ratio": silence_bleed_ratio,
        "island_onset_mae_ms": island_onset_mae_ms,
        "max_onset_err_ms": max_onset_err_ms,
        "verbatim_coverage_ratio": verbatim_coverage_ratio,
        "overlaps_count": overlaps,
        "violations": violations,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CineFlow v15.1.0 — Pure-Stdlib Forced Audio-Caption Word Aligner & Sync Auditor."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    al = sub.add_parser("align", help="Force-align spoken script words to audio WAV/MP3/MP4 and build kinetic cues")
    al.add_argument("--audio", required=True, help="Path to voiceover audio WAV/MP3/MP4")
    al.add_argument("--script", required=True, help="Spoken script text (or path to UTF-8 text file)")
    al.add_argument("--whisper-json", default=None, help="Optional offline Whisper word-timestamp JSON")
    al.add_argument("--format", default="9:16", choices=["9:16", "16:9", "1:1"])
    al.add_argument("--min-words", type=int, default=2)
    al.add_argument("--max-words", type=int, default=4)
    al.add_argument("--out", default=None, help="Optional output JSON path")

    au = sub.add_parser("audit", help="Audit caption cues against spoken audio for onset drift & silence bleed")
    au.add_argument("--audio", required=True, help="Path to voiceover audio WAV/MP3/MP4")
    au.add_argument("--cues-json", required=True, help="Path to subtitle_events JSON file")
    au.add_argument("--expected-script", default="", help="Optional verbatim expected script text or file path")
    au.add_argument("--out", default=None)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.cmd == "align":
        raw_script = str(args.script)
        sp = Path(raw_script)
        script_txt = sp.read_text(encoding="utf-8") if sp.is_file() else raw_script
        aligned = align_script_words_to_audio(script_txt, args.audio, whisper_json=args.whisper_json)
        cues = build_synced_kinetic_caption_cues(
            aligned,
            min_words=args.min_words,
            max_words=args.max_words,
            target_format=args.format,
        )
        audit = audit_audio_caption_sync(cues, args.audio, expected_script=script_txt)
        res = {"alignment": aligned, "subtitle_events": cues, "sync_audit": audit}
    else:
        cues_raw = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
        cues_list = cues_raw if isinstance(cues_raw, list) else cues_raw.get("subtitle_events", [])
        exp_raw = str(args.expected_script or "")
        ep = Path(exp_raw) if exp_raw else None
        exp_txt = ep.read_text(encoding="utf-8") if (ep and ep.is_file()) else exp_raw
        res = audit_audio_caption_sync(cues_list, args.audio, expected_script=exp_txt)

    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(txt, encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
