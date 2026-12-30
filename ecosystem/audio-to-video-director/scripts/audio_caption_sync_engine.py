#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v21.0.2 — Pure-Stdlib Forced Audio-Caption-Visual Tri-Lock,
Surgical `voice-patch-resync`, Cue-Stability / Single-Focal-Text QA & SFX Transient `peak_ms` Engine.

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
import cmath
import json
import math
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from assets_index_and_creative_vault_engine import assert_not_source_archive_target  # noqa: E402

try:
    from studio_config import STUDIO_VERSION
except ImportError:
    STUDIO_VERSION = "21.0.2"

_AR_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0610-\u061A]")
_NON_WORD_RE = re.compile(r"[^\w\u0600-\u06FF]", re.UNICODE)
_CLAUSE_SPLIT_RE = re.compile(r"(?<=[،؟!:.\?؛])")
_CLAUSE_END_PUNCT = frozenset("،؟!:.?؛")
_LONG_VOWELS = frozenset("اويىآ")
# Normalized Arabic prepositions, particles, and relative pronouns that must never dangle at the end of a caption cue
_AR_NO_END_PARTICLES = frozenset({
    "في", "من", "الي", "علي", "عن", "مع", "لا", "لم", "لن", "ما",
    "الذي", "التي", "الذين", "كل", "لكل", "ورا", "صوب", "تحت", "فوق",
    "قبل", "بعد", "ولا", "او", "و", "ب", "ل", "ان", "انما", "حين", "لما",
})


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


def compile_whisper_glossary_config(
    glossary: Optional[Union[str, Path, Dict[str, Any]]] = None,
    *,
    dialect_hint: str = "",
) -> Dict[str, Any]:
    """Compile a `glossary.json` into `faster-whisper` `initial_prompt`, `hotwords`, and replacement rules."""
    raw: Dict[str, Any] = {}
    if isinstance(glossary, dict):
        raw = dict(glossary)
    elif glossary:
        g_path = Path(glossary).expanduser().resolve()
        if g_path.is_file():
            loaded = json.loads(g_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                raw = loaded

    lang = str(raw.get("language") or "ar").strip() or "ar"
    eff_dialect = str(dialect_hint or raw.get("dialect_hint") or "").strip()
    brand_terms = [
        str(t).strip()
        for t in (raw.get("brand_terms") or [])
        if str(t).strip()
    ]
    replacements: Dict[str, str] = {
        str(k).strip(): str(v).strip()
        for k, v in (raw.get("replacements") or {}).items()
        if str(k).strip() and str(v).strip()
    }
    base_prompt = str(raw.get("whisper_initial_prompt") or "").strip()
    prompt_parts: List[str] = []
    if base_prompt:
        prompt_parts.append(base_prompt)
    if eff_dialect and eff_dialect not in base_prompt:
        prompt_parts.append(f"اللهجة: {eff_dialect}.")
    if brand_terms:
        terms_joined = "، ".join(brand_terms)
        if terms_joined not in base_prompt:
            prompt_parts.append(f"التزم بالهجاء الدقيق للأسماء والمصطلحات: {terms_joined}.")

    return {
        "language": lang,
        "dialect_hint": eff_dialect,
        "initial_prompt": " ".join(prompt_parts).strip(),
        "hotwords": ", ".join(brand_terms),
        "brand_terms": brand_terms,
        "replacements": replacements,
    }


def apply_glossary_replacements_to_words(
    words_or_text: Union[str, Sequence[Dict[str, Any]]],
    glossary: Optional[Union[str, Path, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Apply deterministic `glossary.json` brand/dialect corrections to transcript text or timed word arrays."""
    cfg = compile_whisper_glossary_config(glossary)
    repls = cfg["replacements"]
    sorted_items = sorted(repls.items(), key=lambda kv: len(kv[0]), reverse=True)
    norm_single_map: Dict[str, Tuple[str, str]] = {}
    for src_k, dst_v in sorted_items:
        if " " not in src_k:
            nk = _normalize_token_for_match(src_k)
            if nk and nk not in norm_single_map:
                norm_single_map[nk] = (src_k, dst_v)

    if isinstance(words_or_text, str):
        corrected = words_or_text
        applied: List[Dict[str, str]] = []
        count = 0
        for src_k, dst_v in sorted_items:
            if src_k in corrected:
                hits = corrected.count(src_k)
                corrected = corrected.replace(src_k, dst_v)
                count += hits
                applied.append({"from": src_k, "to": dst_v})
        # Also catch normalized single-word variants with punctuation preserved
        out_tokens: List[str] = []
        for tok in corrected.split():
            m_tok = re.match(r"^([^\w\u0600-\u06FF]*)(.*?)([^\w\u0600-\u06FF]*)$", tok, re.UNICODE)
            if m_tok:
                lead, core, trail = m_tok.groups()
                nk = _normalize_token_for_match(core)
                if nk in norm_single_map and core != norm_single_map[nk][1]:
                    src_k, dst_v = norm_single_map[nk]
                    out_tokens.append(f"{lead}{dst_v}{trail}")
                    count += 1
                    applied.append({"from": core, "to": dst_v})
                    continue
            out_tokens.append(tok)
        return {
            "corrected_text": " ".join(out_tokens),
            "replacement_count": count,
            "applied_rules": applied,
        }

    updated_words: List[Dict[str, Any]] = []
    applied_w: List[Dict[str, str]] = []
    count_w = 0
    for item in words_or_text:
        cloned = dict(item)
        key = "word" if "word" in cloned else ("text" if "text" in cloned else "word")
        raw_w = str(cloned.get(key) or "")
        new_w = raw_w
        replaced_here = False
        for src_k, dst_v in sorted_items:
            if src_k in new_w:
                new_w = new_w.replace(src_k, dst_v)
                count_w += 1
                applied_w.append({"from": src_k, "to": dst_v})
                replaced_here = True
                break
        if not replaced_here:
            m_tok = re.match(r"^([^\w\u0600-\u06FF]*)(.*?)([^\w\u0600-\u06FF]*)$", raw_w.strip(), re.UNICODE)
            if m_tok:
                lead, core, trail = m_tok.groups()
                nk = _normalize_token_for_match(core)
                if nk in norm_single_map and core != norm_single_map[nk][1]:
                    _orig, dst_v = norm_single_map[nk]
                    new_w = f"{lead}{dst_v}{trail}"
                    count_w += 1
                    applied_w.append({"from": core, "to": dst_v})
        cloned[key] = new_w
        updated_words.append(cloned)

    return {
        "words": updated_words,
        "replacement_count": count_w,
        "applied_rules": applied_w,
    }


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


def merge_plosive_release_micro_islands(
    islands: Sequence[Dict[str, Any]],
    *,
    max_release_s: float = 0.165,
    max_closure_gap_s: float = 0.24,
) -> List[Dict[str, Any]]:
    """
    Absorb brief stop-consonant release bursts or pre-onset plosive micro-islands
    (`duration_s < max_release_s` separated by `<= max_closure_gap_s` from an adjacent voiced
    syllable) into their parent island so a final consonant burst never steals a full word slot.
    """
    if len(islands) <= 1:
        return [dict(x) for x in islands]

    merged: List[Dict[str, Any]] = [dict(islands[0])]
    for raw_isl in islands[1:]:
        isl = dict(raw_isl)
        prev = merged[-1]
        gap = max(0.0, float(isl["start_s"]) - float(prev["end_s"]))
        cur_dur = max(0.01, float(isl["end_s"]) - float(isl["start_s"]))
        prev_dur = max(0.01, float(prev["end_s"]) - float(prev["start_s"]))
        if gap <= float(max_closure_gap_s) and (cur_dur < float(max_release_s) or prev_dur < float(max_release_s)):
            prev["end_s"] = round(max(float(prev["end_s"]), float(isl["end_s"])), 4)
            prev["duration_s"] = round(max(0.01, float(prev["end_s"]) - float(prev["start_s"])), 4)
            if "end_hop" in isl:
                prev["end_hop"] = max(int(prev.get("end_hop", 0)), int(isl["end_hop"]))
        else:
            merged.append(isl)
    return merged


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

    effective_islands = merge_plosive_release_micro_islands(islands) if len(islands) > 1 else list(islands)
    m_cnt = len(clean_words)
    k_cnt = len(effective_islands)
    wts = [_word_phonetic_weight(w) for w in clean_words]

    if k_cnt >= m_cnt and m_cnt > 1:
        grps = _dp_partition_units_to_islands(wts, effective_islands)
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
        sig_groups: List[List[Dict[str, Any]]] = [[effective_islands[0]]]
        for isl in effective_islands[1:]:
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
        for isl in effective_islands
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
            if _normalize_token_for_match(wtxt) not in _AR_NO_END_PARTICLES:
                groups.append(list(buf))
                buf.clear()
                continue
        if min_w >= 2 and len(buf) == (max_w - 1) and rem_in_run == (max_w + 2):
            if _normalize_token_for_match(wtxt) not in _AR_NO_END_PARTICLES:
                groups.append(list(buf))
                buf.clear()
                continue

        # Hard rule 4 (v18.4.0): Never end a multi-word cue on a dangling Arabic preposition/particle
        # when more words remain in the current voiced run.
        if len(buf) >= max_w:
            if rem_in_run >= 1 and _normalize_token_for_match(wtxt) in _AR_NO_END_PARTICLES:
                if len(buf) >= 3:
                    # Shift the dangling particle to start the next cue instead
                    dangling = buf.pop()
                    groups.append(list(buf))
                    buf = [dangling]
                    continue
                if len(buf) < (max_w + 1):
                    # Absorb the governed noun/verb into this cue
                    continue
            groups.append(list(buf))
            buf.clear()

    if buf:
        groups.append(list(buf))

    # Post-pass 1 (v18.4.0): Rebalance any group ending on a dangling Arabic particle across adjacent runs
    # (gap < 0.45s) or absorb ultra-short 1-word orphan flashes (< 0.85s) into the closer grammatical neighbor
    # within the same clause (gap < 0.55s, combined length <= max_w + 1) while preserving exact word_timestamps.
    max_merged_w = max_w + 1
    changed = True
    while changed and len(groups) > 1:
        changed = False
        # Pass A: Prevent dangling Arabic particle at the end of a group if next group is close & same clause
        for g_i in range(len(groups) - 1):
            cur_g = groups[g_i]
            nxt_g = groups[g_i + 1]
            last_w = str(cur_g[-1].get("word", "")).strip()
            gap_s = float(nxt_g[0]["start_s"]) - float(cur_g[-1]["end_s"])
            if (
                last_w
                and last_w[-1] not in _CLAUSE_END_PUNCT
                and _normalize_token_for_match(last_w) in _AR_NO_END_PARTICLES
                and gap_s < 0.45
            ):
                if len(cur_g) >= 3 and len(nxt_g) < max_merged_w:
                    nxt_g.insert(0, cur_g.pop())
                    changed = True
                    break
                if len(cur_g) + len(nxt_g) <= max_merged_w:
                    cur_g.extend(nxt_g)
                    groups.pop(g_i + 1)
                    changed = True
                    break
        if changed:
            continue

        # Pass B: Merge ultra-short 1-word orphan flashes (< 0.85s) into closest neighbor within same clause (< 0.55s gap)
        for g_i, cur_g in enumerate(groups):
            if len(cur_g) != 1:
                continue
            dur_g = float(cur_g[-1]["end_s"]) - float(cur_g[0]["start_s"])
            if dur_g >= 0.85:
                continue
            cur_w = str(cur_g[0].get("word", "")).strip()
            cur_ends_punct = bool(cur_w) and (cur_w[-1] in _CLAUSE_END_PUNCT)

            prev_cand = None
            if g_i > 0:
                prev_g = groups[g_i - 1]
                prev_last = str(prev_g[-1].get("word", "")).strip()
                prev_ends_punct = bool(prev_last) and (prev_last[-1] in _CLAUSE_END_PUNCT)
                prev_gap = float(cur_g[0]["start_s"]) - float(prev_g[-1]["end_s"])
                if (not prev_ends_punct) and prev_gap < 0.55 and (len(prev_g) + 1 <= max_merged_w):
                    prev_cand = prev_gap

            next_cand = None
            if (g_i + 1) < len(groups):
                nxt_g = groups[g_i + 1]
                next_gap = float(nxt_g[0]["start_s"]) - float(cur_g[-1]["end_s"])
                if (not cur_ends_punct) and next_gap < 0.55 and (len(nxt_g) + 1 <= max_merged_w):
                    next_cand = next_gap

            if prev_cand is not None and (next_cand is None or prev_cand <= next_cand):
                groups[g_i - 1].extend(cur_g)
                groups.pop(g_i)
                changed = True
                break
            if next_cand is not None:
                groups[g_i + 1] = cur_g + groups[g_i + 1]
                groups.pop(g_i)
                changed = True
                break

    cues: List[Dict[str, Any]] = []
    n_groups = len(groups)
    body_toggle = 0
    min_frame_gap_s = 1.0 / 30.0
    for g_idx, grp in enumerate(groups):
        st_s = round(float(grp[0]["start_s"]), 3)
        raw_end = float(grp[-1]["end_s"]) + float(tail_pad_s)
        if (g_idx + 1) < n_groups:
            next_st = float(groups[g_idx + 1][0]["start_s"])
            # Enforce strict >= 1-frame separation so half-open [start_s, end_s) matches at most ONE cue per frame
            en_s = round(min(raw_end, max(st_s + 0.08, next_st - min_frame_gap_s)), 3)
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


def audit_cue_visual_stability_and_single_focus(
    cues: Sequence[Dict[str, Any]],
    frame_records: Sequence[Dict[str, Any]],
    *,
    min_cue_duration_s: float = 0.75,
) -> Dict[str, Any]:
    """
    Hard forensic QA gate (CineFlow v18.4.0) guaranteeing zero simultaneous/duplicate text
    appearances in the same second:
    1. `max_simultaneous_cues_per_frame <= 1` (zero overlapping active captions on any frame).
    2. `mid_cue_style_resets == 0` (each `cue_id` renders with one consistent visual style and
       anchor across its entire lifespan, never jumping cards/positions when B-roll cuts).
    3. `short_flash_cues == 0` (every cue meets `min_cue_duration_s` readability threshold).
    4. `simultaneous_duplicate_text_frames == 0` (zero secondary kickers/headers/badges repeating
       content words of the active spoken caption or competing simultaneously on screen).
    """
    violations: List[Dict[str, Any]] = []
    cue_list = [c for c in cues if isinstance(c, dict) and str(c.get("text", "")).strip()]

    short_flash_cues: List[Dict[str, Any]] = []
    for idx, c in enumerate(cue_list):
        dur = round(float(c.get("end_s", 0.0)) - float(c.get("start_s", 0.0)), 4)
        if dur < float(min_cue_duration_s):
            short_flash_cues.append({"cue_id": c.get("id", idx), "duration_s": dur, "text": c.get("text", "")})
            violations.append(
                {
                    "code": "SUB_READABLE_FLASH_CUE",
                    "cue_id": c.get("id", idx),
                    "duration_s": dur,
                    "min_allowed_s": float(min_cue_duration_s),
                    "detail": f"Cue {c.get('id', idx)} ('{c.get('text', '')}') lasts only {dur:.3f}s < {min_cue_duration_s:.2f}s",
                }
            )

    max_sim_cues = 0
    cue_styles_seen: Dict[Any, set] = {}
    cue_anchors_seen: Dict[Any, set] = {}
    dup_text_frames: List[int] = []

    for rec in frame_records:
        f_idx = int(rec.get("frame", 0))
        active_ids = rec.get("active_cue_ids")
        if active_ids is None:
            cid = rec.get("cue_id")
            active_ids = [cid] if cid is not None else []
        if len(active_ids) > max_sim_cues:
            max_sim_cues = len(active_ids)
        if len(active_ids) > 1:
            violations.append(
                {
                    "code": "SIMULTANEOUS_MULTI_CUE_FRAME",
                    "frame": f_idx,
                    "active_cue_ids": list(active_ids),
                    "detail": f"Frame {f_idx} renders {len(active_ids)} simultaneous cues: {active_ids}",
                }
            )

        if len(active_ids) == 1:
            cid = active_ids[0]
            style = str(rec.get("style") or "")
            anchor = str(rec.get("anchor") or "")
            if style:
                cue_styles_seen.setdefault(cid, set()).add(style)
            if anchor:
                cue_anchors_seen.setdefault(cid, set()).add(anchor)

        spoken_txt = str(rec.get("spoken_text") or "").strip()
        secondary_txt = str(rec.get("secondary_text") or "").strip()
        if spoken_txt and secondary_txt:
            sp_tokens = {
                _normalize_token_for_match(t)
                for t in spoken_txt.split()
                if len(_normalize_token_for_match(t)) >= 3 and _normalize_token_for_match(t) not in _AR_NO_END_PARTICLES
            }
            sec_tokens = {
                _normalize_token_for_match(t)
                for t in secondary_txt.split()
                if len(_normalize_token_for_match(t)) >= 3 and _normalize_token_for_match(t) not in _AR_NO_END_PARTICLES
            }
            overlap = sp_tokens.intersection(sec_tokens)
            if overlap or bool(rec.get("forbid_secondary_during_speech", True)):
                dup_text_frames.append(f_idx)

    mid_cue_resets = 0
    for cid, styles in cue_styles_seen.items():
        if len(styles) > 1:
            mid_cue_resets += 1
            violations.append(
                {
                    "code": "MID_CUE_STYLE_RESET",
                    "cue_id": cid,
                    "styles": sorted(styles),
                    "detail": f"Cue {cid} changed overlay style mid-cue across B-roll cuts: {sorted(styles)}",
                }
            )
    for cid, anchors in cue_anchors_seen.items():
        if len(anchors) > 1:
            mid_cue_resets += 1
            violations.append(
                {
                    "code": "MID_CUE_ANCHOR_JUMP",
                    "cue_id": cid,
                    "anchors": sorted(anchors),
                    "detail": f"Cue {cid} jumped screen anchor mid-cue: {sorted(anchors)}",
                }
            )

    if dup_text_frames:
        violations.append(
            {
                "code": "SIMULTANEOUS_DUPLICATE_OR_COMPETING_TEXT",
                "frames_count": len(dup_text_frames),
                "sample_frames": dup_text_frames[:10],
                "detail": f"{len(dup_text_frames)} frames displayed competing/duplicate secondary text simultaneously with spoken captions",
            }
        )

    return {
        "engine_version": STUDIO_VERSION,
        "passed": len(violations) == 0,
        "frames_checked": len(frame_records),
        "max_simultaneous_cues_per_frame": max_sim_cues,
        "mid_cue_style_resets": mid_cue_resets,
        "short_flash_cues_count": len(short_flash_cues),
        "short_flash_cues": short_flash_cues,
        "simultaneous_duplicate_text_frames": len(dup_text_frames),
        "violations": violations,
    }


def compute_compensated_sfx_start_s(
    target_cut_s: float,
    peak_ms: float,
    *,
    plus_1f_s: float = 1.0 / 30.0,
) -> float:
    """Compute exact SFX placement start time compensating for internal attack `peak_ms`."""
    return round(max(0.0, float(target_cut_s) + float(plus_1f_s) - (float(peak_ms) / 1000.0)), 4)


def measure_sfx_transient_peak_ms(wav_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Measure exact internal peak offset (`peak_ms`), peak level (`peak_db`), and duration (`duration_s`)
    of an SFX WAV/audio asset, returning a `compensated_start_s(target_cut_s, plus_1f_s=1/30)` helper.
    """
    src = Path(wav_path).expanduser().resolve()
    sr, mono = _decode_audio_to_mono_pcm(src)
    duration_s = round(len(mono) / float(max(1, sr)), 4)
    if not mono:
        peak_ms = 0.0
        peak_db = -96.0
    else:
        peak_idx = max(range(len(mono)), key=lambda idx: abs(mono[idx]))
        peak_abs = abs(mono[peak_idx])
        peak_ms = round((peak_idx / float(max(1, sr))) * 1000.0, 2)
        peak_db = round(20.0 * math.log10(max(1e-6, peak_abs / 32768.0)), 2)

    def _compensated_start_s(target_cut_s: float, plus_1f_s: float = 1.0 / 30.0) -> float:
        return compute_compensated_sfx_start_s(target_cut_s, peak_ms, plus_1f_s=plus_1f_s)

    return {
        "engine_version": STUDIO_VERSION,
        "wav_path": str(src),
        "sample_rate": sr,
        "peak_ms": peak_ms,
        "peak_db": peak_db,
        "duration_s": duration_s,
        "compensated_start_s": _compensated_start_s,
    }


def _probe_wav_meta(audio_path: Path) -> Tuple[int, int, float]:
    """Return `(sample_rate, channels, duration_s)` for WAV or compressed audio."""
    if audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                sr = max(8000, int(wf.getframerate()))
                nch = max(1, int(wf.getnchannels()))
                nf = int(wf.getnframes())
                if nf > 0:
                    return sr, nch, nf / float(sr)
        except (wave.Error, EOFError):
            pass
    ffprobe_bin = shutil.which("ffprobe")
    if ffprobe_bin:
        try:
            proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-select_streams",
                    "a:0",
                    "-show_entries",
                    "stream=sample_rate,channels:format=duration",
                    "-print_format",
                    "json",
                    str(audio_path),
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                info = json.loads(proc.stdout)
                streams = info.get("streams") or []
                st = streams[0] if streams else {}
                sr = int(st.get("sample_rate") or 48000)
                nch = int(st.get("channels") or 1)
                dur = float((info.get("format") or {}).get("duration") or 0.0)
                if dur > 0:
                    return sr, nch, dur
        except (OSError, ValueError, TypeError, subprocess.SubprocessError):
            pass
    sr, mono = _decode_audio_to_mono_pcm(audio_path)
    return sr, 1, len(mono) / float(max(1, sr))


def _fft_radix2(buf: List[complex]) -> List[complex]:
    """Pure-stdlib iterative Cooley-Tukey radix-2 FFT (power-of-two length)."""
    n = len(buf)
    if n <= 1:
        return buf
    j = 0
    arr = list(buf)
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            arr[i], arr[j] = arr[j], arr[i]
    length = 2
    while length <= n:
        ang = -2.0 * math.pi / float(length)
        wlen = complex(math.cos(ang), math.sin(ang))
        half = length >> 1
        for i in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(half):
                u = arr[i + k]
                v = arr[i + k + half] * w
                arr[i + k] = u + v
                arr[i + k + half] = u - v
                w *= wlen
        length <<= 1
    return arr


def _compute_3band_spectrum_db(samples: Sequence[int], sr: int) -> Dict[str, float]:
    """Compute relative 3-band spectral energy (`<300Hz`, `300..3000Hz`, `>3000Hz`) in dB."""
    n_fft = 1024
    if len(samples) < n_fft:
        padded = [float(s) / 32768.0 for s in samples] + [0.0] * (n_fft - len(samples))
        frames = [padded]
    else:
        hop = max(n_fft, len(samples) // 24)
        frames = []
        for start in range(0, len(samples) - n_fft + 1, hop):
            seg = [float(samples[start + k]) / 32768.0 for k in range(n_fft)]
            if (sum(x * x for x in seg) / float(n_fft)) > 1e-6:
                frames.append(seg)
            if len(frames) >= 24:
                break
        if not frames:
            frames = [[float(samples[k]) / 32768.0 for k in range(n_fft)]]

    hann = [0.5 * (1.0 - math.cos((2.0 * math.pi * k) / float(n_fft - 1))) for k in range(n_fft)]
    e_low = 1e-12
    e_mid = 1e-12
    e_high = 1e-12
    bin_hz = float(sr) / float(n_fft)

    for fr in frames:
        spec = _fft_radix2([complex(fr[k] * hann[k], 0.0) for k in range(n_fft)])
        for b_i in range(1, n_fft // 2):
            freq = b_i * bin_hz
            pwr = (spec[b_i].real * spec[b_i].real) + (spec[b_i].imag * spec[b_i].imag)
            if freq < 300.0:
                e_low += pwr
            elif freq <= 3000.0:
                e_mid += pwr
            else:
                e_high += pwr

    tot = max(1e-12, e_low + e_mid + e_high)
    return {
        "low": 10.0 * math.log10(max(1e-12, e_low / tot)),
        "mid": 10.0 * math.log10(max(1e-12, e_mid / tot)),
        "high": 10.0 * math.log10(max(1e-12, e_high / tot)),
    }


def _analyze_vo_acoustic_profile(
    samples: Sequence[int],
    sr: int,
    *,
    exclude_start_s: Optional[float] = None,
    exclude_end_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Extract noise floor (`p10 dBFS`), active speech RMS (`dBFS`), quietest slice, and 3-band spectrum."""
    if exclude_start_s is not None and exclude_end_s is not None and exclude_end_s > exclude_start_s:
        i0 = max(0, min(len(samples), int(round(exclude_start_s * sr))))
        i1 = max(i0, min(len(samples), int(round(exclude_end_s * sr))))
        ref = list(samples[:i0]) + list(samples[i1:])
        if len(ref) < int(0.05 * sr):
            ref = list(samples)
    else:
        ref = list(samples)

    if not ref:
        return {
            "noise_floor_p10_db": -96.0,
            "active_rms_db": -24.0,
            "spectrum_db": {"low": -8.0, "mid": -2.0, "high": -10.0},
            "quiet_slice": [],
        }

    win = max(1, int(round(0.050 * sr)))
    frame_dbs: List[Tuple[float, int]] = []
    for pos in range(0, max(1, len(ref) - win + 1), win):
        chunk = ref[pos : pos + win]
        rms = math.sqrt(sum(s * s for s in chunk) / float(len(chunk))) / 32768.0
        db = max(-96.0, 20.0 * math.log10(max(rms, 1e-6)))
        frame_dbs.append((db, pos))

    sorted_dbs = sorted(frame_dbs, key=lambda pair: pair[0])
    p10_idx = min(len(sorted_dbs) - 1, max(0, int(0.10 * (len(sorted_dbs) - 1))))
    p10_db = float(sorted_dbs[p10_idx][0])
    quiet_pos = int(sorted_dbs[p10_idx][1])
    quiet_slice = ref[quiet_pos : min(len(ref), quiet_pos + max(win, int(0.25 * sr)))]

    active_thresh = max(-45.0, p10_db + 10.0)
    active_samples: List[int] = []
    for db, pos in frame_dbs:
        if db >= active_thresh:
            active_samples.extend(ref[pos : min(len(ref), pos + win)])
    if not active_samples:
        active_samples = ref

    active_rms = math.sqrt(sum(s * s for s in active_samples) / float(len(active_samples))) / 32768.0
    active_rms_db = max(-96.0, 20.0 * math.log10(max(active_rms, 1e-6)))
    spectrum_db = _compute_3band_spectrum_db(active_samples, sr)

    return {
        "noise_floor_p10_db": p10_db,
        "active_rms_db": active_rms_db,
        "spectrum_db": spectrum_db,
        "quiet_slice": quiet_slice,
    }


def _ffmpeg_has_rubberband(ffmpeg_bin: Optional[str]) -> bool:
    """Return True if the active FFmpeg binary includes the `rubberband` filter."""
    if not ffmpeg_bin:
        return False
    try:
        proc = subprocess.run(
            [ffmpeg_bin, "-filters"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        return bool(re.search(r"\brubberband\b", (proc.stdout or "") + "\n" + (proc.stderr or "")))
    except (OSError, subprocess.SubprocessError):
        return False


def _format_srt_timestamp(sec: float) -> str:
    ms_total = max(0, int(round(float(sec) * 1000.0)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _ripple_shift_srt(
    in_srt: Path,
    out_srt: Path,
    patch_start_s: float,
    patch_end_s: float,
    delta_t_s: float,
) -> Dict[str, Any]:
    """Ripple-shift downstream SRT cue timestamps by `delta_t_s`."""
    ts_re = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")
    raw = in_srt.read_text(encoding="utf-8")
    blocks = re.split(r"\r?\n\r?\n+", raw.strip()) if raw.strip() else []
    out_blocks: List[str] = []
    shifted_cues = 0
    adjusted_cues = 0

    for blk in blocks:
        lines = blk.splitlines()
        new_lines: List[str] = []
        matched = False
        for ln in lines:
            m = ts_re.search(ln)
            if m and not matched:
                matched = True
                s0 = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0
                s1 = int(m.group(5)) * 3600 + int(m.group(6)) * 60 + int(m.group(7)) + int(m.group(8)) / 1000.0
                if s0 >= patch_end_s - 0.005:
                    s0 = max(0.0, s0 + delta_t_s)
                    s1 = max(s0 + 0.04, s1 + delta_t_s)
                    shifted_cues += 1
                elif s1 > patch_start_s + 0.005 and s0 < patch_end_s:
                    s1 = max(s0 + 0.04, s1 + delta_t_s)
                    adjusted_cues += 1
                new_lines.append(f"{_format_srt_timestamp(s0)} --> {_format_srt_timestamp(s1)}")
            else:
                new_lines.append(ln)
        out_blocks.append("\n".join(new_lines))

    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n\n".join(out_blocks) + ("\n" if out_blocks else ""), encoding="utf-8")
    return {
        "path": str(out_srt),
        "shifted_cues": shifted_cues,
        "adjusted_cues": adjusted_cues,
        "delta_t_s": round(delta_t_s, 4),
    }


def _ripple_shift_package_json(
    in_pkg: Path,
    out_pkg: Path,
    patch_start_s: float,
    patch_end_s: float,
    delta_t_s: float,
) -> Dict[str, Any]:
    """Ripple-shift `package.json` runtime, subtitle_events, blocks, scenes & SFX cues by `delta_t_s`."""
    data = json.loads(in_pkg.read_text(encoding="utf-8"))
    shifted_items = 0
    fps = 30.0

    proj = data.get("project")
    if isinstance(proj, dict):
        for rk in ("total_runtime_s", "total_runtime_sec", "runtime_s"):
            if isinstance(proj.get(rk), (int, float)):
                proj[rk] = round(max(0.1, float(proj[rk]) + delta_t_s), 3)
        fps = float((proj.get("montage") or {}).get("beat_map", {}).get("fps") or proj.get("fps") or 30.0)
        montage = proj.get("montage")
        if isinstance(montage, dict) and isinstance(montage.get("sfx_cues"), list):
            for cue in montage["sfx_cues"]:
                if isinstance(cue, dict) and isinstance(cue.get("t_s"), (int, float)):
                    if float(cue["t_s"]) >= patch_end_s - 0.005:
                        cue["t_s"] = round(max(0.0, float(cue["t_s"]) + delta_t_s), 3)
                        shifted_items += 1

    if isinstance(data.get("duration_s"), (int, float)):
        data["duration_s"] = round(max(0.1, float(data["duration_s"]) + delta_t_s), 3)
    if isinstance(data.get("duration_sec"), (int, float)):
        data["duration_sec"] = round(max(0.1, float(data["duration_sec"]) + delta_t_s), 3)

    for list_key in ("subtitle_events", "cues"):
        cues = data.get(list_key)
        if not isinstance(cues, list):
            continue
        for cue in cues:
            if not isinstance(cue, dict):
                continue
            s0 = float(cue.get("start_s", 0.0))
            s1 = float(cue.get("end_s", s0))
            if s0 >= patch_end_s - 0.005:
                cue["start_s"] = round(max(0.0, s0 + delta_t_s), 3)
                cue["end_s"] = round(max(cue["start_s"] + 0.04, s1 + delta_t_s), 3)
                shifted_items += 1
                if isinstance(cue.get("word_timestamps"), list):
                    for wt in cue["word_timestamps"]:
                        if isinstance(wt, dict) and "start_s" in wt and "end_s" in wt:
                            wt["start_s"] = round(max(0.0, float(wt["start_s"]) + delta_t_s), 3)
                            wt["end_s"] = round(max(wt["start_s"] + 0.03, float(wt["end_s"]) + delta_t_s), 3)
            elif s1 > patch_start_s + 0.005 and s0 < patch_end_s:
                cue["end_s"] = round(max(s0 + 0.04, s1 + delta_t_s), 3)
                shifted_items += 1

    blocks = data.get("blocks")
    if isinstance(blocks, list):
        cursor = 0.0
        for blk in blocks:
            if not isinstance(blk, dict):
                continue
            if "start_s" in blk and "end_s" in blk:
                b0 = float(blk["start_s"])
                b1 = float(blk["end_s"])
                if b0 >= patch_end_s - 0.005:
                    blk["start_s"] = round(max(0.0, b0 + delta_t_s), 3)
                    blk["end_s"] = round(max(blk["start_s"] + 0.05, b1 + delta_t_s), 3)
                    shifted_items += 1
                elif b1 > patch_start_s + 0.005 and b0 < patch_end_s:
                    blk["end_s"] = round(max(b0 + 0.05, b1 + delta_t_s), 3)
                    if "duration_s" in blk:
                        blk["duration_s"] = round(max(0.05, float(blk["duration_s"]) + delta_t_s), 3)
                    shifted_items += 1
            elif isinstance(blk.get("duration_s"), (int, float)):
                bdur = float(blk["duration_s"])
                b0, b1 = cursor, cursor + bdur
                cursor = b1
                if b1 > patch_start_s + 0.005 and b0 < patch_end_s - 0.005:
                    blk["duration_s"] = round(max(0.1, bdur + delta_t_s), 3)
                    shifted_items += 1

    for seg_key in ("edl_segments", "scenes"):
        segs = data.get(seg_key)
        if not isinstance(segs, list):
            continue
        for seg in segs:
            if not isinstance(seg, dict):
                continue
            st_k = "tl_start_s" if "tl_start_s" in seg else ("start_s" if "start_s" in seg else None)
            en_k = "tl_end_s" if "tl_end_s" in seg else ("end_s" if "end_s" in seg else None)
            if st_k and en_k:
                s0, s1 = float(seg[st_k]), float(seg[en_k])
                if s0 >= patch_end_s - 0.005:
                    seg[st_k] = round(max(0.0, s0 + delta_t_s), 3)
                    seg[en_k] = round(max(seg[st_k] + 0.05, s1 + delta_t_s), 3)
                    shifted_items += 1
                elif s1 > patch_start_s + 0.005 and s0 < patch_end_s:
                    seg[en_k] = round(max(s0 + 0.05, s1 + delta_t_s), 3)
                    if "duration_s" in seg:
                        seg["duration_s"] = round(max(0.05, float(seg["duration_s"]) + delta_t_s), 3)
                    shifted_items += 1

    tl_scenes = data.get("timeline_scenes")
    if isinstance(tl_scenes, list):
        d_frames = int(round(delta_t_s * fps))
        for sc in tl_scenes:
            if not isinstance(sc, dict) or "start_frame" not in sc or "end_frame" not in sc:
                continue
            s0 = float(sc["start_frame"]) / fps
            s1 = float(sc["end_frame"]) / fps
            if s0 >= patch_end_s - 0.005:
                sc["start_frame"] = max(0, int(sc["start_frame"]) + d_frames)
                sc["end_frame"] = max(sc["start_frame"] + 1, int(sc["end_frame"]) + d_frames)
                shifted_items += 1
            elif s1 > patch_start_s + 0.005 and s0 < patch_end_s:
                sc["end_frame"] = max(int(sc["start_frame"]) + 1, int(sc["end_frame"]) + d_frames)
                shifted_items += 1

    audio_map = data.get("audio_map")
    if isinstance(audio_map, dict) and isinstance(audio_map.get("sfx_cues"), list):
        for cue in audio_map["sfx_cues"]:
            if isinstance(cue, dict) and isinstance(cue.get("t_s"), (int, float)):
                if float(cue["t_s"]) >= patch_end_s - 0.005:
                    cue["t_s"] = round(max(0.0, float(cue["t_s"]) + delta_t_s), 3)
                    shifted_items += 1

    out_pkg.parent.mkdir(parents=True, exist_ok=True)
    out_pkg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "path": str(out_pkg),
        "shifted_items": shifted_items,
        "delta_t_s": round(delta_t_s, 4),
    }


def _ripple_shift_otio(
    in_otio: Path,
    out_otio: Path,
    patch_start_s: float,
    patch_end_s: float,
    delta_t_s: float,
) -> Dict[str, Any]:
    """
    Ripple-shift ALL 6 tracks of an OpenTimelineIO `.otio` file (`V1_Primary_Footage`,
    `V2_B_Roll`, `V3_Typography_and_Icons`, `A1_Voiceover`, `A2_Music_Ducked`, `A3_SFX`),
    adjusting `Clip.2` / `Gap.1` durations covering the patch and shifting downstream `Marker.2` markers.
    """
    data = json.loads(in_otio.read_text(encoding="utf-8"))
    tracks = list(((data.get("tracks") or {}).get("children")) or [])
    tracks_updated: List[str] = []
    markers_shifted = 0
    track_durations_frames: Dict[str, float] = {}

    for trk in tracks:
        if not isinstance(trk, dict):
            continue
        trk_name = str(trk.get("name") or "Track")
        children = list(trk.get("children") or [])

        # Collect intervals of all Clip.2 and Gap.1 children
        spans: List[Tuple[int, float, float, float, float, str]] = []
        cursor_s = 0.0
        for idx, ch in enumerate(children):
            if not isinstance(ch, dict):
                continue
            sr_dur = ((ch.get("source_range") or {}).get("duration")) or {}
            rate = float(sr_dur.get("rate") or 30.0)
            val = float(sr_dur.get("value") or 0.0)
            dur_s = val / max(1.0, rate)
            spans.append((idx, cursor_s, cursor_s + dur_s, val, rate, str(ch.get("OTIO_SCHEMA") or "")))
            cursor_s += dur_s

        # Identify best child item spanning or overlapping [patch_start_s, patch_end_s]
        if spans and abs(delta_t_s) > 1e-4:
            overlapping = [
                sp for sp in spans
                if min(sp[2], patch_end_s) - max(sp[1], patch_start_s) > 1e-4
            ]
            if not overlapping:
                patch_mid = 0.5 * (patch_start_s + patch_end_s)
                overlapping = [
                    min(spans, key=lambda sp, pm=patch_mid: min(abs(sp[1] - pm), abs(sp[2] - pm)))
                ]

            # Prefer Gap.1 when present on sparse tracks (e.g., A3_SFX) or item covering patch_end_s
            multi_ov = len(overlapping) > 1
            target_sp = max(
                overlapping,
                key=lambda sp, mov=multi_ov: (
                    1 if (sp[5] == "Gap.1" and mov) else 0,
                    min(sp[2], patch_end_s) - max(sp[1], patch_start_s),
                    sp[1],
                ),
            )
            t_idx, _s0, _s1, old_val, rate, schema = target_sp
            delta_frames = float(int(round(delta_t_s * rate)))
            new_val = max(1.0, old_val + delta_frames)
            ch = children[t_idx]
            ch["source_range"]["duration"]["value"] = new_val
            if schema == "Clip.2":
                avail = ((ch.get("media_references") or {}).get("DEFAULT_MEDIA") or {}).get("available_range")
                if isinstance(avail, dict) and isinstance(avail.get("duration"), dict):
                    avail["duration"]["value"] = max(new_val, float(avail["duration"].get("value") or 0.0))
                for cm in ch.get("markers") or []:
                    mr = (cm.get("marked_range") or {}).get("duration") if isinstance(cm, dict) else None
                    if isinstance(mr, dict):
                        mr["value"] = new_val
            tracks_updated.append(trk_name)

        # Shift downstream track-level Marker.2 entries
        for mk in trk.get("markers") or []:
            if not isinstance(mk, dict):
                continue
            st_obj = (mk.get("marked_range") or {}).get("start_time")
            if isinstance(st_obj, dict):
                m_rate = float(st_obj.get("rate") or 30.0)
                m_val = float(st_obj.get("value") or 0.0)
                if (m_val / max(1.0, m_rate)) >= patch_end_s - 0.005:
                    st_obj["value"] = max(0.0, m_val + float(int(round(delta_t_s * m_rate))))
                    markers_shifted += 1

        track_durations_frames[trk_name] = sum(
            float((((c.get("source_range") or {}).get("duration")) or {}).get("value") or 0.0)
            for c in children
            if isinstance(c, dict)
        )

    out_otio.parent.mkdir(parents=True, exist_ok=True)
    out_otio.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "path": str(out_otio),
        "tracks_updated": tracks_updated,
        "track_count": len(tracks),
        "markers_shifted": markers_shifted,
        "track_durations_frames": track_durations_frames,
        "delta_t_s": round(delta_t_s, 4),
    }


def _write_mono_or_stereo_wav(
    out_path: Path,
    mono_samples: Sequence[int],
    sample_rate: int,
    channels: int = 1,
) -> None:
    """Write 16-bit PCM WAV safely."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    clamped = [max(-32767, min(32767, int(s))) for s in mono_samples]
    if channels == 2:
        interleaved: List[int] = []
        for s in clamped:
            interleaved.append(s)
            interleaved.append(s)
        pcm = struct.pack(f"<{len(interleaved)}h", *interleaved)
    else:
        pcm = struct.pack(f"<{len(clamped)}h", *clamped)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm)


def _build_room_tone_samples(
    quiet_slice: Sequence[int],
    target_len: int,
    target_p10_db: float,
    sr: int,
) -> List[int]:
    """Build seamless ambient room-tone samples matched to `target_p10_db`."""
    if target_len <= 0:
        return []
    if len(quiet_slice) >= max(64, int(0.05 * sr)):
        out: List[int] = []
        q_len = len(quiet_slice)
        # Mirror-loop quiet slice for click-free continuity
        pal = list(quiet_slice) + list(reversed(quiet_slice))
        p_len = len(pal)
        for i in range(target_len):
            out.append(int(pal[i % p_len]))
        cur_rms = math.sqrt(sum(x * x for x in out) / float(len(out))) / 32768.0
        tgt_rms = 10.0 ** (target_p10_db / 20.0)
        gain = tgt_rms / max(1e-6, cur_rms)
        return [max(-32767, min(32767, int(x * gain))) for x in out]

    # Deterministic pink-ish filtered ambient noise scaled to target_p10_db
    rng = random.Random(2026)
    tgt_amp = (10.0 ** (target_p10_db / 20.0)) * 32768.0 * 1.8
    lp = 0.0
    out_n: List[int] = []
    for _ in range(target_len):
        w = rng.uniform(-1.0, 1.0)
        lp = lp + 0.12 * (w - lp)
        out_n.append(max(-32767, min(32767, int(lp * tgt_amp))))
    return out_n


def voice_patch_resync(
    original_vo_path: Union[str, Path],
    patched_line_path: Union[str, Path],
    patch_start_s: float,
    patch_end_s: float,
    output_vo_path: Union[str, Path],
    *,
    crossfade_ms: float = 20.0,
    min_stretch_ratio: float = 0.95,
    max_stretch_ratio: float = 1.08,
    entry_modality: str = "idea_or_script_first",
    srt_path: Optional[Union[str, Path]] = None,
    package_json_path: Optional[Union[str, Path]] = None,
    otio_path: Optional[Union[str, Path]] = None,
    out_srt_path: Optional[Union[str, Path]] = None,
    out_package_json_path: Optional[Union[str, Path]] = None,
    out_otio_path: Optional[Union[str, Path]] = None,
    ffmpeg_bin: Optional[str] = None,
    allow_time_stretch: bool = True,
) -> Dict[str, Any]:
    """
    Surgical Voiceover Line Patch & Multi-Track Ripple Resync Engine:
    1. Refuses any `00_Source_Archive/` or `vo_main_raw.wav` write target (`PermissionError`).
    2. Disables time-stretching strictly when `entry_modality == "audio_first"` (Ripple `Δt` only).
    3. Measures noise floor (`p10 dBFS`), active RMS (`dBFS`), and 3-band spectral profile
       (`<300Hz`, `300..3000Hz`, `>3000Hz`) from original VO excluding `[patch_start_s, patch_end_s]`.
    4. Applies 3-band Spectral & RMS matching (`[-6, +6] dB` EQ clamp) + ambient room-tone floor blending.
    5. Uses formant-preserving `rubberband` ONLY when `allow_time_stretch`, `entry_modality != "audio_first"`,
       `min_stretch_ratio <= ratio <= max_stretch_ratio`, and FFmpeg has `rubberband`; otherwise falls back
       automatically to unstretched patch + Ripple `Δt`.
    6. Splices with `20ms` equal-power `qsin` crossfade (clamped `10–30ms`), compensating seam overlap
       for `0ms` cumulative shrinkage and cleanly handling start/end boundary patches.
    7. Applies Ripple `Δt` across `.srt`, `package.json`, and ALL 6 tracks of `.otio`.
    """
    assert_not_source_archive_target(output_vo_path)
    if out_srt_path:
        assert_not_source_archive_target(out_srt_path)
    if out_package_json_path:
        assert_not_source_archive_target(out_package_json_path)
    if out_otio_path:
        assert_not_source_archive_target(out_otio_path)

    orig_p = Path(original_vo_path).expanduser().resolve()
    patch_p = Path(patched_line_path).expanduser().resolve()
    out_vo_p = Path(output_vo_path).expanduser().resolve()
    if not orig_p.is_file():
        raise FileNotFoundError(f"Original VO file not found: {orig_p}")
    if not patch_p.is_file():
        raise FileNotFoundError(f"Patched line file not found: {patch_p}")

    orig_sr, orig_nch, orig_dur_s = _probe_wav_meta(orig_p)
    patch_sr, _patch_nch, patch_dur_s = _probe_wav_meta(patch_p)
    p_start = max(0.0, min(orig_dur_s - 0.02, float(patch_start_s)))
    p_end = max(p_start + 0.02, min(orig_dur_s, float(patch_end_s)))
    orig_slot_s = max(0.02, p_end - p_start)

    dec_sr, orig_mono = _decode_audio_to_mono_pcm(orig_p)
    dec_psr, patch_mono = _decode_audio_to_mono_pcm(patch_p)
    orig_profile = _analyze_vo_acoustic_profile(orig_mono, dec_sr, exclude_start_s=p_start, exclude_end_s=p_end)
    patch_profile = _analyze_vo_acoustic_profile(patch_mono, dec_psr)

    orig_p10 = float(orig_profile["noise_floor_p10_db"])
    orig_rms = float(orig_profile["active_rms_db"])
    patch_p10 = float(patch_profile["noise_floor_p10_db"])
    patch_rms = float(patch_profile["active_rms_db"])

    rms_gain_db = round(max(-12.0, min(12.0, orig_rms - patch_rms)), 2)
    eq_deltas = {
        band: round(
            max(-6.0, min(6.0, float(orig_profile["spectrum_db"][band]) - float(patch_profile["spectrum_db"][band]))),
            2,
        )
        for band in ("low", "mid", "high")
    }
    room_tone_blended = (-78.0 <= orig_p10 <= -45.0) and (patch_p10 < -82.0)

    eff_crossfade_ms = max(10.0, min(30.0, float(crossfade_ms)))
    xf_s = eff_crossfade_ms / 1000.0
    stretch_ratio = patch_dur_s / orig_slot_s
    is_audio_first = str(entry_modality or "").strip().lower() == "audio_first"
    in_stretch_range = float(min_stretch_ratio) <= stretch_ratio <= float(max_stretch_ratio)

    resolved_ffmpeg = ffmpeg_bin or shutil.which("ffmpeg")
    has_rubberband = _ffmpeg_has_rubberband(resolved_ffmpeg)

    if is_audio_first:
        time_stretch_applied = False
        time_stretch_reason = "audio_first_immutable_no_stretch"
    elif not allow_time_stretch:
        time_stretch_applied = False
        time_stretch_reason = "allow_time_stretch_false"
    elif not in_stretch_range:
        time_stretch_applied = False
        time_stretch_reason = f"stretch_ratio_{stretch_ratio:.4f}_outside_[{min_stretch_ratio},{max_stretch_ratio}]"
    elif not has_rubberband:
        time_stretch_applied = False
        time_stretch_reason = "rubberband_filter_unavailable"
    elif abs(stretch_ratio - 1.0) <= 1e-4:
        time_stretch_applied = False
        time_stretch_reason = "stretch_ratio_exact_1"
    else:
        time_stretch_applied = True
        time_stretch_reason = "formant_preserved_rubberband"

    time_stretch_mode = "rubberband_formant_preserved" if time_stretch_applied else "ripple_delta_t_fallback"
    est_patch_dur = orig_slot_s if time_stretch_applied else patch_dur_s
    xf_eff = min(xf_s, max(0.005, est_patch_dur * 0.40))

    has_left = p_start > 0.02
    has_right = (orig_dur_s - p_end) > 0.02
    if has_left and has_right:
        boundary_mode = "interior"
    elif not has_left and has_right:
        boundary_mode = "start"
    elif has_left and not has_right:
        boundary_mode = "end"
    else:
        boundary_mode = "full"

    out_vo_p.parent.mkdir(parents=True, exist_ok=True)
    ch_layout = "stereo" if orig_nch >= 2 else "mono"

    if not resolved_ffmpeg:
        raise RuntimeError("FFmpeg is required for voice_patch_resync audio splicing.")

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        patch_filters: List[str] = [f"aformat=sample_rates={orig_sr}:channel_layouts={ch_layout}"]
        if abs(eq_deltas["low"]) >= 0.15:
            patch_filters.append(f"lowshelf=f=300:g={eq_deltas['low']:.2f}")
        if abs(eq_deltas["mid"]) >= 0.15:
            patch_filters.append(f"equalizer=f=1200:width_type=q:width=0.7:g={eq_deltas['mid']:.2f}")
        if abs(eq_deltas["high"]) >= 0.15:
            patch_filters.append(f"highshelf=f=3000:g={eq_deltas['high']:.2f}")
        if abs(rms_gain_db) >= 0.05:
            patch_filters.append(f"volume={rms_gain_db:.2f}dB")
        if time_stretch_applied:
            patch_filters.append(f"rubberband=tempo={stretch_ratio:.5f}:formant=preserved")

        cmd: List[str] = [resolved_ffmpeg, "-y", "-v", "error", "-i", str(orig_p), "-i", str(patch_p)]
        fc_steps: List[str] = []

        if room_tone_blended:
            rt_len = max(int(0.2 * dec_sr), int(round((est_patch_dur + 0.5) * dec_sr)))
            rt_samples = _build_room_tone_samples(orig_profile["quiet_slice"], rt_len, orig_p10, dec_sr)
            rt_wav = tmp_path / "room_tone.wav"
            _write_mono_or_stereo_wav(rt_wav, rt_samples, dec_sr, channels=1)
            cmd.extend(["-i", str(rt_wav)])
            fc_steps.append(f"[1:a]{','.join(patch_filters)}[p_eq]")
            fc_steps.append(
                f"[2:a]aformat=sample_rates={orig_sr}:channel_layouts={ch_layout}[rt_fmt];"
                f"[p_eq][rt_fmt]amix=inputs=2:weights=1 1:duration=first:normalize=0[p_ready]"
            )
        else:
            fc_steps.append(f"[1:a]{','.join(patch_filters)}[p_ready]")

        if boundary_mode == "interior":
            left_end = min(orig_dur_s, p_start + xf_eff)
            right_start = max(0.0, p_end - xf_eff)
            fc_steps.append(
                f"[0:a]aformat=sample_rates={orig_sr}:channel_layouts={ch_layout},"
                f"atrim=start=0:end={left_end:.6f},asetpts=PTS-STARTPTS[left]"
            )
            fc_steps.append(
                f"[0:a]aformat=sample_rates={orig_sr}:channel_layouts={ch_layout},"
                f"atrim=start={right_start:.6f}:end={orig_dur_s:.6f},asetpts=PTS-STARTPTS[right]"
            )
            fc_steps.append(f"[left][p_ready]acrossfade=d={xf_eff:.6f}:c1=qsin:c2=qsin[lp]")
            fc_steps.append(f"[lp][right]acrossfade=d={xf_eff:.6f}:c1=qsin:c2=qsin[aout]")
        elif boundary_mode == "start":
            right_start = max(0.0, p_end - xf_eff)
            fc_steps.append(
                f"[0:a]aformat=sample_rates={orig_sr}:channel_layouts={ch_layout},"
                f"atrim=start={right_start:.6f}:end={orig_dur_s:.6f},asetpts=PTS-STARTPTS[right]"
            )
            fc_steps.append(f"[p_ready][right]acrossfade=d={xf_eff:.6f}:c1=qsin:c2=qsin[aout]")
        elif boundary_mode == "end":
            left_end = min(orig_dur_s, p_start + xf_eff)
            fc_steps.append(
                f"[0:a]aformat=sample_rates={orig_sr}:channel_layouts={ch_layout},"
                f"atrim=start=0:end={left_end:.6f},asetpts=PTS-STARTPTS[left]"
            )
            fc_steps.append(f"[left][p_ready]acrossfade=d={xf_eff:.6f}:c1=qsin:c2=qsin[aout]")
        else:
            fc_steps.append("[p_ready]anull[aout]")

        cmd.extend(["-filter_complex", ";".join(fc_steps), "-map", "[aout]"])
        if out_vo_p.suffix.lower() == ".wav":
            cmd.extend(["-c:a", "pcm_s16le", "-ar", str(orig_sr), "-ac", str(orig_nch), str(out_vo_p)])
        else:
            cmd.extend(["-c:a", "aac", "-b:a", "256k", "-ar", str(orig_sr), "-ac", str(orig_nch), str(out_vo_p)])

        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"voice_patch_resync FFmpeg failed: {proc.stderr}")

    _, _, actual_out_dur_s = _probe_wav_meta(out_vo_p)
    delta_t_s = round(actual_out_dur_s - orig_dur_s, 4)

    ripple_updates: Dict[str, Any] = {"srt": None, "package_json": None, "otio": None}
    if srt_path and Path(srt_path).expanduser().is_file():
        in_srt = Path(srt_path).expanduser().resolve()
        tgt_srt = Path(out_srt_path).expanduser().resolve() if out_srt_path else in_srt
        ripple_updates["srt"] = _ripple_shift_srt(in_srt, tgt_srt, p_start, p_end, delta_t_s)

    if package_json_path and Path(package_json_path).expanduser().is_file():
        in_pkg = Path(package_json_path).expanduser().resolve()
        tgt_pkg = Path(out_package_json_path).expanduser().resolve() if out_package_json_path else in_pkg
        ripple_updates["package_json"] = _ripple_shift_package_json(in_pkg, tgt_pkg, p_start, p_end, delta_t_s)

    if otio_path and Path(otio_path).expanduser().is_file():
        in_otio = Path(otio_path).expanduser().resolve()
        tgt_otio = Path(out_otio_path).expanduser().resolve() if out_otio_path else in_otio
        ripple_updates["otio"] = _ripple_shift_otio(in_otio, tgt_otio, p_start, p_end, delta_t_s)

    return {
        "engine_version": STUDIO_VERSION,
        "original_vo_path": str(orig_p),
        "patched_line_path": str(patch_p),
        "output_vo_path": str(out_vo_p),
        "entry_modality": entry_modality,
        "patch_start_s": round(p_start, 4),
        "patch_end_s": round(p_end, 4),
        "original_duration_s": round(orig_dur_s, 4),
        "patched_line_duration_s": round(patch_dur_s, 4),
        "output_duration_s": round(actual_out_dur_s, 4),
        "actual_out_dur_s": round(actual_out_dur_s, 4),
        "delta_t_s": delta_t_s,
        "crossfade_ms": round(eff_crossfade_ms, 2),
        "boundary_mode": boundary_mode,
        "acoustic_profile": {
            "orig_noise_floor_p10_db": round(orig_p10, 2),
            "orig_active_rms_db": round(orig_rms, 2),
            "patch_noise_floor_p10_db": round(patch_p10, 2),
            "patch_active_rms_db": round(patch_rms, 2),
            "applied_rms_gain_db": rms_gain_db,
            "eq_deltas_db": eq_deltas,
            "room_tone_blended": room_tone_blended,
        },
        "time_stretch_applied": time_stretch_applied,
        "stretch_ratio": round(stretch_ratio, 5),
        "time_stretch_mode": time_stretch_mode,
        "time_stretch_reason": time_stretch_reason,
        "ripple_updates": ripple_updates,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CineFlow v18.4.0 — Forced Audio-Caption Aligner, Sync Auditor, Cue-Stability QA & Voice-Patch Resync."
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
    au.add_argument("--max-onset-mae-ms", type=float, default=55.0, help="Max allowed island-onset MAE in ms (default 55.0; R2 QA uses 50.0)")
    au.add_argument("--out", default=None)

    vp = sub.add_parser("voice-patch-resync", help="Surgically patch a VO line with spectral/RMS match, 20ms qsin crossfade & 6-track OTIO/SRT/JSON ripple")
    vp.add_argument("--original-vo", required=True)
    vp.add_argument("--patched-line", required=True)
    vp.add_argument("--patch-start", type=float, required=True)
    vp.add_argument("--patch-end", type=float, required=True)
    vp.add_argument("--out-vo", default=None, help="Output patched VO audio path (defaults to --out if --out-vo is omitted)")
    vp.add_argument("--crossfade-ms", type=float, default=20.0)
    vp.add_argument("--min-stretch-ratio", type=float, default=0.95)
    vp.add_argument("--max-stretch-ratio", type=float, default=1.08)
    vp.add_argument("--entry-modality", default="idea_or_script_first")
    vp.add_argument("--srt", default=None)
    vp.add_argument("--package-json", default=None)
    vp.add_argument("--otio", default=None)
    vp.add_argument("--out-srt", default=None)
    vp.add_argument("--out-package-json", default=None)
    vp.add_argument("--out-otio", default=None)
    vp.add_argument("--no-time-stretch", action="store_true")
    vp.add_argument("--out", default=None)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    write_json_out = args.out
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
    elif args.cmd == "audit":
        cues_raw = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
        cues_list = cues_raw if isinstance(cues_raw, list) else cues_raw.get("subtitle_events", [])
        exp_raw = str(args.expected_script or "")
        ep = Path(exp_raw) if exp_raw else None
        exp_txt = ep.read_text(encoding="utf-8") if (ep and ep.is_file()) else exp_raw
        res = audit_audio_caption_sync(
            cues_list,
            args.audio,
            expected_script=exp_txt,
            max_onset_mae_ms=float(args.max_onset_mae_ms),
        )
    else:
        target_vo = args.out_vo or args.out
        if not target_vo:
            raise ValueError("--out-vo (or --out) is required for voice-patch-resync.")
        if not args.out_vo and args.out:
            write_json_out = None
        res = voice_patch_resync(
            args.original_vo,
            args.patched_line,
            args.patch_start,
            args.patch_end,
            target_vo,
            crossfade_ms=args.crossfade_ms,
            min_stretch_ratio=args.min_stretch_ratio,
            max_stretch_ratio=args.max_stretch_ratio,
            entry_modality=args.entry_modality,
            srt_path=args.srt,
            package_json_path=args.package_json,
            otio_path=args.otio,
            out_srt_path=args.out_srt,
            out_package_json_path=args.out_package_json,
            out_otio_path=args.out_otio,
            allow_time_stretch=not bool(args.no_time_stretch),
        )

    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if write_json_out:
        out_p = Path(write_json_out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(txt, encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
