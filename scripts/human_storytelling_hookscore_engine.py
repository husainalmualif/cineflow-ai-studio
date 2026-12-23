#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v17.0.0 — Human Storytelling, Anti-AI-Tells Linter, SUCKS & Sticky
Sentences, Invisible Threads Discovery, Gold-Marker Cold-Open Miner, Arabic HookScore,
Surgical Dead-Air EDL, Arabic Title+Thumbnail Packaging & 6-Department Handoff Engine
(`human_storytelling_hookscore_engine.py`).

100% clean-room Apache-2.0, pure Python 3.9+ standard library.
"""

from __future__ import annotations

import math
import re
import statistics
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple, Union

ENGINE_VERSION: str = "18.1.0"

_ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
_HARAKAT_TATWEEL_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u0640\u06D6-\u06ED]")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?\u061f\u061b\n]+")
_WORD_RE = re.compile(r"[\w\u0621-\u064A0-9]+")

_CORRELATIVE_CONTRAST_PATTERNS: Tuple[Any, ...] = (
    re.compile(r"ليس\s+مجرد\s+.{1,60}?\s+(?:بل|إنما|ولكن)", re.IGNORECASE),
    re.compile(r"لا\s+يقتصر\s+(?:الأمر\s+)?على\s+.{1,60}?\s+(?:بل|فحسب)", re.IGNORECASE),
    re.compile(r"\bit(?:'s|\s+is)\s+not\s+(?:just|merely|simply)\s+.{1,60}?,\s*it(?:'s|\s+is)\b", re.IGNORECASE),
    re.compile(r"\bmore\s+than\s+just\s+.{1,40}?,\s*(?:it|this)\b", re.IGNORECASE),
    re.compile(r"\bnot\s+only\s+.{1,50}?\s+but\s+also\b", re.IGNORECASE),
)

_STACCATO_NEGATION_RE = re.compile(
    r"(?:(?:بلا|بدون|لا)\s+[\u0621-\u064A]{2,20}[.!،,]?\s*){3,}|(?:(?:no|zero|without)\s+[a-z]{2,20}[.!,]?\s*){3,}",
    re.IGNORECASE,
)

_RULE_OF_THREE_RE = re.compile(
    r"(?:[\u0621-\u064A]+\s*،\s*[\u0621-\u064A]+\s*،?\s*و[\u0621-\u064A]+)|(?:\b[a-z]+,\s+[a-z]+,\s+and\s+[a-z]+\b)",
    re.IGNORECASE,
)

_HOLLOW_ABSTRACT_PATTERNS: Tuple[str, ...] = (
    "في عالم يتسارع",
    "نقلة نوعية",
    "تتجلى أهمية",
    "تجربة استثنائية متكاملة",
    "يعيد تعريف",
    "يفتح آفاقاً جديدة",
    "في قلب الحدث",
    "delve into",
    "rich tapestry",
    "a testament to",
    "game-changer",
    "realm of possibilities",
    "unleash the power",
    "elevate your",
)

_RHETORICAL_CRUTCH_PATTERNS: Tuple[str, ...] = (
    "والسؤال هنا",
    "ماذا يعني ذلك",
    "ولكن كيف",
    "الحقيقة هي أن",
    "here's the kicker",
    "here's the catch",
    "the bottom line is",
    "what does this mean",
)

_HEDGE_WORDS: Tuple[str, ...] = (
    "ربما بشكل عام",
    "إلى حد ما",
    "في نهاية المطاف",
    "arguably",
    "essentially",
    "ultimately",
    "interestingly",
    "fundamentally",
)

_ARABIC_FILLERS: Set[str] = {"يعني", "اممم", "آآآ", "اه", "طيب", "شسمه", "um", "uh", "like", "basically"}

_GREETING_FLUFF_RE = re.compile(
    r"^\s*(?:السلام عليكم|أهلاً بكم|مرحباً بكم|أهلا وسهلا|حياكم الله|hey guys|welcome back|hello everyone|in today'?s video)",
    re.IGNORECASE,
)

_SENSORY_CONCRETE_TOKENS: Tuple[str, ...] = (
    "صوت", "ريحة", "حرارة", "لمسة", "ثانية", "دقيقة", "دولار", "دينار", "ريال", "نسبة",
    "شاشة", "زجاج", "حديد", "نار", "بخار", "يدك", "عينك", "اسمع", "شوف", "جرّب",
    "seconds", "minutes", "percent", "watch", "listen", "touch", "heat", "mist", "click", "camera",
)

_SECOND_PERSON_MARKERS: Tuple[str, ...] = (
    "أنت", "انت", "لك", "عندك", "يدك", "عينك", "شوف", "جرّب", "جرب", "تخيل", "تخيّل",
    "تبي", "تبغى", "تقدر", "بتلاحظ", "you", "your", "yourself", "imagine", "watch",
)

_CURIOSITY_TRIGGERS: Tuple[str, ...] = (
    "ليش", "لماذا", "كيف", "شلون", "السر", "المفاجأة", "غلط", "خطأ", "محد", "لا أحد",
    "قبل ما", "لكن", "بس", "?", "؟", "why", "secret", "mistake", "nobody", "until", "what if",
)

_STOPWORDS: Set[str] = {
    "في", "من", "على", "إلى", "عن", "مع", "هذا", "هذه", "ذلك", "التي", "الذي", "كان", "كانت",
    "أن", "إن", "لا", "ما", "هو", "هي", "هم", "نحن", "بعد", "قبل", "كل", "بين", "أو", "ثم",
    "the", "and", "for", "that", "with", "this", "from", "have", "were", "they", "their", "about",
    "what", "when", "where", "which", "there", "been", "into", "more", "than", "just", "only", "your",
}

STUDIO_HANDOFF_CONTRACTS: Dict[Tuple[str, str], Tuple[str, ...]] = {
    ("research", "story"): ("invisible_threads", "source_citations", "audience_pain_point"),
    ("story", "art_design_sheet"): ("script_text", "hook_score", "ai_tell_score", "cold_open_clip"),
    ("art_design_sheet", "production"): ("design_sheet_locked", "style_frames_4", "palette_60_30_10"),
    ("production", "edit_sound"): ("approved_media_assets", "voiceover_48khz", "lyria4_stems_or_plan"),
    ("edit_sound", "forensic_qc"): ("master_mp4", "srt_captions", "foley_peak_map"),
    ("forensic_qc", "packaging_delivery"): ("qc_passed", "pcm_zero_clip", "title_thumbnail_pair"),
}


def _normalize_ar(text: str) -> str:
    cleaned = _HARAKAT_TATWEEL_RE.sub("", str(text or ""))
    cleaned = cleaned.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return cleaned.lower()


def _detect_lang(text: str, language: str = "auto") -> str:
    if language and language.lower() in ("ar", "en", "bilingual"):
        return language.lower()
    has_ar = bool(_ARABIC_CHAR_RE.search(text or ""))
    has_en = bool(re.search(r"[A-Za-z]{3,}", text or ""))
    if has_ar and has_en:
        return "bilingual"
    return "ar" if has_ar else "en"


def lint_ai_tells_bilingual(script_text: str, *, language: str = "auto") -> Dict[str, Any]:
    """Run 7 deterministic bilingual (AR + EN) AI-tell structural detectors and enforce Rewrite-Over-Patch at >= 45."""
    raw = str(script_text or "").strip()
    lang = _detect_lang(raw, language)
    norm_low = raw.lower()
    words = _WORD_RE.findall(raw)
    word_count = len(words)
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(raw) if len(_WORD_RE.findall(s)) >= 2]

    findings: List[Dict[str, Any]] = []
    penalty = 0

    # 1. Correlative fake contrasts
    corr_hits: List[str] = []
    for pat in _CORRELATIVE_CONTRAST_PATTERNS:
        for m in pat.finditer(raw):
            corr_hits.append(m.group(0).strip()[:64])
    if corr_hits:
        pts = min(30, 18 * len(corr_hits))
        penalty += pts
        findings.append({
            "detector": "CORRELATIVE_FAKE_CONTRAST",
            "penalty": pts,
            "count": len(corr_hits),
            "samples": corr_hits[:4],
            "fix": "State the real concrete truth directly without 'not just X, it's Y' scaffolding.",
        })

    # 2. Staccato negation triplets
    neg_hits = [m.group(0).strip()[:64] for m in _STACCATO_NEGATION_RE.finditer(raw)]
    if neg_hits:
        pts = min(22, 16 * len(neg_hits))
        penalty += pts
        findings.append({
            "detector": "STACCATO_NEGATION_TRIPLET",
            "penalty": pts,
            "count": len(neg_hits),
            "samples": neg_hits[:3],
            "fix": "Replace 'No X. No Y. No Z.' staccato punchlines with one specific observable fact.",
        })

    # 3. Rule-of-three list monotony
    tri_hits = [m.group(0).strip()[:64] for m in _RULE_OF_THREE_RE.finditer(raw)]
    if len(tri_hits) >= 2:
        pts = min(16, 8 * len(tri_hits))
        penalty += pts
        findings.append({
            "detector": "RULE_OF_THREE_OVERUSE",
            "penalty": pts,
            "count": len(tri_hits),
            "samples": tri_hits[:3],
            "fix": "Break predictable 3-item rhythmic lists; vary between single sharp details and pairs.",
        })

    # 4. Uniform cadence / low burstiness (CV < 0.35 across >= 4 sentences)
    cv_val = 1.0
    if len(sentences) >= 4:
        lengths = [len(_WORD_RE.findall(s)) for s in sentences]
        mean_len = statistics.mean(lengths)
        if mean_len > 0:
            cv_val = round(statistics.pstdev(lengths) / mean_len, 3)
            if cv_val < 0.35:
                penalty += 15
                findings.append({
                    "detector": "UNIFORM_CADENCE_LOW_BURSTINESS",
                    "penalty": 15,
                    "count": 1,
                    "samples": [f"sentence_length_cv={cv_val} (< 0.35)"],
                    "fix": "Mix 3-word punches with 14-word storytelling beats to restore natural human burstiness.",
                })

    # 5. Hollow abstract inflation
    hollow_hits = [tok for tok in _HOLLOW_ABSTRACT_PATTERNS if tok in norm_low]
    if hollow_hits:
        pts = min(28, 10 * len(hollow_hits))
        penalty += pts
        findings.append({
            "detector": "HOLLOW_ABSTRACT_MSA_INFLATION",
            "penalty": pts,
            "count": len(hollow_hits),
            "samples": hollow_hits[:5],
            "fix": "Replace abstract corporate/MSA buzzwords with tactile frame-specific nouns and actions.",
        })

    # 6. Rhetorical self-Q&A crutches
    crutch_hits = [tok for tok in _RHETORICAL_CRUTCH_PATTERNS if tok in norm_low]
    if crutch_hits:
        pts = min(16, 9 * len(crutch_hits))
        penalty += pts
        findings.append({
            "detector": "RHETORICAL_SELF_QNA_CRUTCH",
            "penalty": pts,
            "count": len(crutch_hits),
            "samples": crutch_hits[:4],
            "fix": "Cut throat-clearing rhetorical filler and jump straight to the twist or reveal.",
        })

    # 7. Em-dash & hedge spam
    em_dash_count = raw.count("—") + raw.count("--")
    hedge_hits = [h for h in _HEDGE_WORDS if h in norm_low]
    em_density = em_dash_count / max(1.0, word_count / 120.0)
    if em_density >= 3.0 or len(hedge_hits) >= 2:
        pts = 12
        penalty += pts
        findings.append({
            "detector": "EM_DASH_AND_HEDGE_SPAM",
            "penalty": pts,
            "count": em_dash_count + len(hedge_hits),
            "samples": [f"em_dashes={em_dash_count}", f"hedges={hedge_hits[:3]}"],
            "fix": "Reduce em-dash chains and delete hedging adverbs so every beat lands decisively.",
        })

    ai_tell_score = min(100, penalty)
    human_score = max(0, 100 - ai_tell_score)
    rewrite_over_patch = ai_tell_score >= 45

    return {
        "engine_version": ENGINE_VERSION,
        "language": lang,
        "word_count": word_count,
        "sentence_count": len(sentences),
        "sentence_length_cv": cv_val,
        "ai_tell_score": ai_tell_score,
        "human_authenticity_score": human_score,
        "passed": ai_tell_score < 25,
        "rewrite_over_patch": rewrite_over_patch,
        "verdict": (
            "REWRITE_FROM_SCRATCH_IN_HUMAN_VOICE"
            if rewrite_over_patch
            else ("TIGHTEN_MINOR_TELLS" if ai_tell_score >= 25 else "AUTHENTIC_HUMAN_CADENCE")
        ),
        "findings": findings,
    }


def evaluate_sucks_framework(script_text: str) -> Dict[str, Any]:
    """Score a script 0-100 across the SUCKS framework (Specific, Unique/Useful, Clear/Curious, Kept Simple, Sticky)."""
    raw = str(script_text or "").strip()
    low = raw.lower()
    words = _WORD_RE.findall(raw)
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(raw) if _WORD_RE.findall(s)]

    has_numbers = bool(re.search(r"\d+", raw))
    sensory_hits = sum(1 for tok in _SENSORY_CONCRETE_TOKENS if tok in low)
    specific_score = min(20, (8 if has_numbers else 2) + min(12, sensory_hits * 4))

    ai_lint = lint_ai_tells_bilingual(raw)
    unique_useful_score = max(0, min(20, round((ai_lint["human_authenticity_score"] / 100.0) * 20)))

    has_you = any(tok in low for tok in _SECOND_PERSON_MARKERS)
    has_curiosity = any(tok in low for tok in _CURIOSITY_TRIGGERS)
    no_greeting = not bool(_GREETING_FLUFF_RE.search(raw))
    clear_curious_score = (7 if has_you else 2) + (7 if has_curiosity else 2) + (6 if no_greeting else 0)

    avg_sent_words = (len(words) / float(max(1, len(sentences)))) if words else 0.0
    if 6.0 <= avg_sent_words <= 18.0:
        kept_simple_score = 20
    elif 4.0 <= avg_sent_words <= 24.0:
        kept_simple_score = 14
    else:
        kept_simple_score = 8

    sticky_eval = score_and_plan_sticky_sentences(raw)
    sticky_score = min(20, max(4, round(sticky_eval["sticky_score"] * 0.2)))

    total = specific_score + unique_useful_score + clear_curious_score + kept_simple_score + sticky_score
    return {
        "engine_version": ENGINE_VERSION,
        "sucks_total_score": total,
        "passed": total >= 70,
        "dimensions": {
            "S_specific": specific_score,
            "U_unique_useful": unique_useful_score,
            "C_clear_curious_conversational": clear_curious_score,
            "K_kept_simple_structured": kept_simple_score,
            "S_sticky": sticky_score,
        },
        "avg_words_per_sentence": round(avg_sent_words, 2),
    }


def score_and_plan_sticky_sentences(script_text: str) -> Dict[str, Any]:
    """Detect and plan 5 bilingual Sticky Sentence rhetorical devices for memorable reel/video lines."""
    raw = str(script_text or "").strip()
    low = raw.lower()
    words = _WORD_RE.findall(raw)
    detected_devices: List[str] = []

    if re.search(r"\d+(?:\.\d+)?\s*(?:%|x|ثانية|ثوان|دقائق|أضعاف|seconds|minutes|times)", raw, re.IGNORECASE):
        detected_devices.append("concrete_number_anchor")
    if any(tok in low for tok in ("قبل", "بعد", "بينما", "بدل", "instead of", "before", "after", "versus")):
        detected_devices.append("sensory_contrast")
    if any(tok in low for tok in ("؟", "?", "لكن", "بس", "until", "except")):
        detected_devices.append("specificity_twist")
    # Word repetition/symmetry check (chiasmus/anaphora)
    norm_words = [_normalize_ar(w) for w in words if len(w) >= 3 and _normalize_ar(w) not in _STOPWORDS]
    counts = Counter(norm_words)
    if any(cnt >= 2 for cnt in counts.values()):
        detected_devices.append("symmetry_chiasmus")
    if len(words) >= 6:
        first_letters = [w[0].lower() for w in words if w]
        if any(first_letters[i] == first_letters[i + 1] for i in range(len(first_letters) - 1)):
            detected_devices.append("rhythm_alliteration")

    all_five = [
        "symmetry_chiasmus",
        "sensory_contrast",
        "concrete_number_anchor",
        "rhythm_alliteration",
        "specificity_twist",
    ]
    missing = [d for d in all_five if d not in detected_devices]
    sticky_score = min(100, 35 + len(detected_devices) * 15)
    return {
        "engine_version": ENGINE_VERSION,
        "sticky_score": sticky_score,
        "detected_devices": detected_devices,
        "missing_devices": missing,
        "recommended_upgrade": (
            f"Inject '{missing[0]}' into the opening hook or climax payoff for higher recall."
            if missing
            else "Strong sticky phrasing across all 5 memory devices."
        ),
    }


def discover_invisible_threads(
    documents: Sequence[Union[str, Dict[str, Any]]],
    *,
    chunk_words: int = 150,
    min_sources: int = 2,
) -> Dict[str, Any]:
    """Discover non-obvious cross-source narrative threads via pure-stdlib TF-IDF cosine graph clustering."""
    chunks: List[Dict[str, Any]] = []
    step_w = max(40, int(chunk_words))
    for doc_idx, doc in enumerate(documents or [], start=1):
        if isinstance(doc, dict):
            src_id = str(doc.get("source_id") or doc.get("title") or f"source_{doc_idx}")
            text = str(doc.get("text") or doc.get("content") or "")
        else:
            src_id = f"source_{doc_idx}"
            text = str(doc or "")
        tokens = _WORD_RE.findall(text)
        if not tokens:
            continue
        stride = max(20, step_w // 2)
        for pos in range(0, len(tokens), stride):
            slice_toks = tokens[pos: pos + step_w]
            if len(slice_toks) < 5 and pos > 0:
                break
            norm_toks = [_normalize_ar(t) for t in slice_toks if len(t) >= 3 and _normalize_ar(t) not in _STOPWORDS]
            if not norm_toks:
                continue
            specificity = (
                (1.5 if any(ch.isdigit() for ch in " ".join(slice_toks)) else 0.0)
                + min(3.0, len(set(norm_toks)) / 10.0)
            )
            chunks.append({
                "chunk_id": f"{src_id}_c{len(chunks) + 1}",
                "source_id": src_id,
                "excerpt": " ".join(slice_toks[:36]),
                "tokens": norm_toks,
                "specificity_score": round(specificity, 3),
            })
            if pos + step_w >= len(tokens):
                break

    if not chunks:
        return {"engine_version": ENGINE_VERSION, "chunk_count": 0, "invisible_threads": []}

    # Pure-stdlib TF-IDF vectors
    df: Counter[str] = Counter()
    for ch in chunks:
        for tok in set(ch["tokens"]):
            df[tok] += 1
    n_chunks = float(len(chunks))
    vectors: List[Dict[str, float]] = []
    norms: List[float] = []
    for ch in chunks:
        tf = Counter(ch["tokens"])
        vec: Dict[str, float] = {}
        for tok, cnt in tf.items():
            idf = math.log((n_chunks + 1.0) / (df[tok] + 1.0)) + 1.0
            vec[tok] = (cnt / float(len(ch["tokens"]))) * idf
        mag = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors.append(vec)
        norms.append(mag)

    # Cosine similarity adjacency graph (cross-source edges boosted)
    adj: Dict[int, List[Tuple[int, float]]] = defaultdict(list)
    for i in range(len(chunks)):
        for j in range(i + 1, len(chunks)):
            shared = set(vectors[i].keys()) & set(vectors[j].keys())
            if not shared:
                continue
            dot = sum(vectors[i][t] * vectors[j][t] for t in shared)
            cos = dot / (norms[i] * norms[j])
            if cos >= 0.08:
                adj[i].append((j, cos))
                adj[j].append((i, cos))

    # Deterministic label-propagation community detection
    labels = list(range(len(chunks)))
    for _ in range(8):
        changed = False
        for node in range(len(chunks)):
            if not adj[node]:
                continue
            weights: Dict[int, float] = defaultdict(float)
            for nb, w in adj[node]:
                weights[labels[nb]] += w
            best_label = max(weights.items(), key=lambda item: (item[1], -item[0]))[0]
            if best_label != labels[node]:
                labels[node] = best_label
                changed = True
        if not changed:
            break

    communities: Dict[int, List[int]] = defaultdict(list)
    for idx, lbl in enumerate(labels):
        communities[lbl].append(idx)

    threads: List[Dict[str, Any]] = []
    for comm_nodes in communities.values():
        sources = sorted({chunks[i]["source_id"] for i in comm_nodes})
        if len(sources) < max(1, int(min_sources)):
            continue
        term_counts: Counter[str] = Counter()
        for i in comm_nodes:
            term_counts.update(set(chunks[i]["tokens"]))
        bridge_terms = [t for t, c in term_counts.most_common(6) if c >= 2][:5]
        avg_spec = sum(chunks[i]["specificity_score"] for i in comm_nodes) / float(len(comm_nodes))
        threads.append({
            "thread_rank": 0,
            "source_count": len(sources),
            "sources": sources,
            "bridge_keywords": bridge_terms,
            "novelty_strength": round(len(sources) * 25.0 + len(bridge_terms) * 8.0 + avg_spec * 6.0, 2),
            "supporting_excerpts": [
                {"source_id": chunks[i]["source_id"], "excerpt": chunks[i]["excerpt"]}
                for i in comm_nodes[:4]
            ],
        })

    threads.sort(key=lambda item: item["novelty_strength"], reverse=True)
    for r_idx, th in enumerate(threads, start=1):
        th["thread_rank"] = r_idx

    return {
        "engine_version": ENGINE_VERSION,
        "chunk_count": len(chunks),
        "thread_count": len(threads),
        "invisible_threads": threads[:8],
    }


def mine_cold_open_candidates(
    transcript_segments: Sequence[Dict[str, Any]],
    *,
    mode: str = "reel_2_5s",
) -> Dict[str, Any]:
    """Score verbatim transcript segments across 7 Gold-Marker signals to pick the sharpest cold open."""
    target_min, target_max = (2.0, 5.5) if mode == "reel_2_5s" else (18.0, 36.0)
    scored: List[Dict[str, Any]] = []
    for idx, seg in enumerate(transcript_segments or [], start=1):
        if not isinstance(seg, dict):
            continue
        text = str(seg.get("text") or seg.get("text_ar") or "").strip()
        if not text:
            continue
        st = float(seg.get("start_s", 0.0))
        en = float(seg.get("end_s", st + 3.0))
        dur = max(0.5, round(en - st, 3))
        low = text.lower()
        signals: List[str] = []
        pts = 0
        if not _GREETING_FLUFF_RE.search(text):
            signals.append("zero_greeting_throat_clearing")
            pts += 15
        if any(tok in low for tok in _CURIOSITY_TRIGGERS):
            signals.append("contradiction_or_curiosity_loop")
            pts += 18
        if any(tok in low for tok in _SENSORY_CONCRETE_TOKENS):
            signals.append("sensory_concrete_detail")
            pts += 16
        if re.search(r"\d+", text):
            signals.append("concrete_number_stake")
            pts += 14
        if any(tok in low for tok in _SECOND_PERSON_MARKERS):
            signals.append("direct_2nd_person_stake")
            pts += 12
        if any(tok in low for tok in ("فجأة", "لحظة", "انفجر", "توقف", "ضاع", "suddenly", "stopped", "mistake", "broke")):
            signals.append("mid_action_emotional_verb")
            pts += 15
        if target_min <= dur <= target_max:
            signals.append("ideal_cold_open_window")
            pts += 10
        scored.append({
            "segment_index": idx,
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": dur,
            "text": text,
            "gold_marker_score": min(100, pts),
            "matched_signals": signals,
        })

    scored.sort(key=lambda item: item["gold_marker_score"], reverse=True)
    return {
        "engine_version": ENGINE_VERSION,
        "mode": mode,
        "target_window_s": [target_min, target_max],
        "candidate_count": len(scored),
        "top_cold_open": scored[0] if scored else None,
        "ranked_candidates": scored[:5],
    }


def score_hook_bilingual(hook_text: str, *, target_format: str = "9:16") -> Dict[str, Any]:
    """Compute weakest-link bilingual HookScore (0-100) with Arabic 7-19 word / English 8-22 word brevity curves."""
    raw = str(hook_text or "").strip()
    low = raw.lower()
    lang = _detect_lang(raw, "auto")
    words = _WORD_RE.findall(raw)
    w_count = len(words)

    ideal_lo, ideal_hi = (7, 19) if lang in ("ar", "bilingual") else (8, 22)
    if ideal_lo <= w_count <= ideal_hi:
        brevity_score = 95
    elif 4 <= w_count < ideal_lo:
        brevity_score = 78
    elif ideal_hi < w_count <= ideal_hi + 8:
        brevity_score = 68
    else:
        brevity_score = 40

    curiosity_score = 92 if any(tok in low for tok in _CURIOSITY_TRIGGERS) else 50
    specificity_score = 90 if (re.search(r"\d+", raw) or any(tok in low for tok in _SENSORY_CONCRETE_TOKENS)) else 52
    stake_score = 90 if any(tok in low for tok in _SECOND_PERSON_MARKERS) else 58
    clean_open_score = 25 if _GREETING_FLUFF_RE.search(raw) else 95

    sub_scores = {
        "brevity_curve": brevity_score,
        "curiosity_gap": curiosity_score,
        "visual_specificity": specificity_score,
        "viewer_stake": stake_score,
        "zero_throat_clearing": clean_open_score,
    }
    weakest_key = min(sub_scores, key=lambda k: sub_scores[k])
    weakest_val = sub_scores[weakest_key]
    mean_val = sum(sub_scores.values()) / float(len(sub_scores))
    # Weakest-link weighted blend: 55% weakest link + 45% mean
    hook_score = int(round(0.55 * weakest_val + 0.45 * mean_val))

    return {
        "engine_version": ENGINE_VERSION,
        "language": lang,
        "target_format": target_format,
        "word_count": w_count,
        "ideal_word_range": [ideal_lo, ideal_hi],
        "hook_score": hook_score,
        "passed": hook_score >= 75,
        "weakest_link": weakest_key,
        "sub_scores": sub_scores,
    }


def audit_retention_curve(
    duration_s: float,
    beat_events: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Audit pattern-interrupt cadence and 25%/50%/75% escalating re-hooks across a video timeline."""
    dur = max(1.0, float(duration_s))
    is_short = dur <= 90.0
    max_gap_allowed = 6.0 if is_short else 20.0
    times = sorted(
        float(ev.get("time_s", 0.0))
        for ev in (beat_events or [])
        if isinstance(ev, dict) and 0.0 <= float(ev.get("time_s", -1.0)) <= dur
    )
    points = [0.0] + times + [dur]
    gaps = [round(points[i + 1] - points[i], 2) for i in range(len(points) - 1)]
    max_gap = max(gaps) if gaps else dur

    rehook_targets = [round(dur * frac, 2) for frac in (0.25, 0.50, 0.75)]
    rehooks_hit: List[Dict[str, Any]] = []
    tol = 3.5 if is_short else 8.0
    for target in rehook_targets:
        hit = any(abs(t - target) <= tol for t in times)
        rehooks_hit.append({"target_s": target, "covered": hit})

    issues: List[str] = []
    if max_gap > max_gap_allowed:
        issues.append(f"Flat retention trough detected: max gap {max_gap:.2f}s exceeds {max_gap_allowed:.1f}s limit.")
    missed = [r["target_s"] for r in rehooks_hit if not r["covered"]]
    if missed:
        issues.append(f"Missing re-hook beat near checkpoint(s): {missed}s.")

    return {
        "engine_version": ENGINE_VERSION,
        "duration_s": round(dur, 2),
        "is_short_form": is_short,
        "max_gap_s": round(max_gap, 2),
        "max_gap_allowed_s": max_gap_allowed,
        "rehook_checkpoints": rehooks_hit,
        "passed": len(issues) == 0,
        "issues": issues,
    }


def build_surgical_deadair_edl(
    word_timestamps: Sequence[Dict[str, Any]],
    *,
    max_pause_s: float = 0.55,
    breath_pad_s: float = 0.14,
) -> Dict[str, Any]:
    """Trim only the dead middle of pauses > max_pause_s (preserving onset/offset breaths) and flag Arabic repeats/fillers."""
    words = [dict(w) for w in (word_timestamps or []) if isinstance(w, dict)]
    words.sort(key=lambda item: float(item.get("start_s", 0.0)))
    cuts: List[Dict[str, Any]] = []
    flagged_repeats_fillers: List[Dict[str, Any]] = []
    total_saved_s = 0.0

    prev_norm = ""
    for idx, w in enumerate(words):
        txt = str(w.get("word") or w.get("text") or "").strip()
        norm = _normalize_ar(txt)
        if norm in _ARABIC_FILLERS:
            flagged_repeats_fillers.append({"index": idx, "kind": "filler", "word": txt, "start_s": w.get("start_s")})
        elif norm and norm == prev_norm:
            flagged_repeats_fillers.append({"index": idx, "kind": "stuttered_repeat", "word": txt, "start_s": w.get("start_s")})
        prev_norm = norm

        if idx + 1 < len(words):
            end_cur = float(w.get("end_s", 0.0))
            start_nxt = float(words[idx + 1].get("start_s", end_cur))
            gap = start_nxt - end_cur
            if gap > float(max_pause_s):
                trim_start = round(end_cur + float(breath_pad_s), 3)
                trim_end = round(start_nxt - float(breath_pad_s), 3)
                if trim_end > trim_start + 0.05:
                    removed = round(trim_end - trim_start, 3)
                    total_saved_s += removed
                    cuts.append({
                        "cut_type": "middle_only_deadair_trim",
                        "trim_start_s": trim_start,
                        "trim_end_s": trim_end,
                        "removed_s": removed,
                        "breath_preserved_s": round(float(breath_pad_s) * 2.0, 3),
                    })

    return {
        "engine_version": ENGINE_VERSION,
        "word_count": len(words),
        "deadair_cuts": cuts,
        "total_time_saved_s": round(total_saved_s, 3),
        "flagged_repeats_and_fillers": flagged_repeats_fillers,
    }


def score_arabic_title_thumbnail_pair(title_text: str, thumbnail_text: str) -> Dict[str, Any]:
    """20-point Arabic Title + Thumbnail packaging scorer enforcing complementarity, <= 4 words & 168x94 phone test."""
    title = str(title_text or "").strip()
    thumb = str(thumbnail_text or "").strip()
    title_words = [_normalize_ar(w) for w in _WORD_RE.findall(title) if len(w) >= 2]
    thumb_words = [_normalize_ar(w) for w in _WORD_RE.findall(thumb) if len(w) >= 2]
    thumb_raw_words = [w for w in thumb.split() if w]

    # 1. Complementarity (0-5): thumbnail must not copy title verbatim
    overlap = (len(set(title_words) & set(thumb_words)) / float(max(1, len(set(thumb_words))))) if thumb_words else 1.0
    comp_score = 5 if overlap <= 0.25 else (3 if overlap <= 0.55 else 0)

    # 2. Thumbnail brevity & 168x94 mobile phone test (0-5)
    thumb_len = len(thumb_raw_words)
    if 1 <= thumb_len <= 3 and len(thumb) <= 22:
        phone_score = 5
    elif thumb_len == 4 and len(thumb) <= 28:
        phone_score = 4
    else:
        phone_score = 1

    # 3. Title curiosity / promise within 55 chars (0-4)
    title_score = (2 if 15 <= len(title) <= 62 else 1) + (
        2 if any(tok in title.lower() for tok in _CURIOSITY_TRIGGERS) or bool(re.search(r"\d+", title)) else 0
    )

    # 4. BiDi edge-word safety (0-3): avoid trailing/leading mixed Latin punctuation collision on RTL thumbnail
    has_ar = bool(_ARABIC_CHAR_RE.search(thumb))
    bidi_risk = bool(has_ar and thumb_raw_words and re.match(r"^[A-Za-z0-9!?.,]+$", thumb_raw_words[-1]) and len(thumb_raw_words) > 1)
    bidi_score = 1 if bidi_risk else 3

    # 5. Concrete focal hook / number / contrast trigger (0-3)
    focal_score = 3 if (re.search(r"\d+", thumb) or any(tok in thumb.lower() for tok in ("سر", "خطأ", "صدمة", "أقوى", "قبل", "بعد", "truth", "wrong"))) else 2

    total = comp_score + phone_score + title_score + bidi_score + focal_score
    return {
        "engine_version": ENGINE_VERSION,
        "total_score_20": total,
        "passed": total >= 16,
        "phone_test_168x94_passed": phone_score >= 4,
        "title_thumbnail_overlap_ratio": round(overlap, 3),
        "thumbnail_word_count": thumb_len,
        "bidi_edge_warning": bidi_risk,
        "breakdown": {
            "complementarity_5": comp_score,
            "phone_168x94_brevity_5": phone_score,
            "title_curiosity_4": title_score,
            "bidi_edge_safety_3": bidi_score,
            "focal_trigger_3": focal_score,
        },
    }


def validate_studio_department_handoff(
    from_dept: str,
    to_dept: str,
    artifact_payload: Dict[str, Any],
) -> Dict[str, Any]:
    """Validate mandatory contract keys across the 6 CineFlow Studio department handoffs."""
    key = (str(from_dept or "").strip().lower(), str(to_dept or "").strip().lower())
    required = STUDIO_HANDOFF_CONTRACTS.get(key)
    if required is None:
        return {
            "passed": False,
            "from_dept": key[0],
            "to_dept": key[1],
            "missing_fields": [],
            "error": f"Unknown department handoff pair {key[0]} -> {key[1]}. Valid pairs: {list(STUDIO_HANDOFF_CONTRACTS.keys())}",
        }
    payload = artifact_payload if isinstance(artifact_payload, dict) else {}
    missing = [field for field in required if not payload.get(field)]
    return {
        "engine_version": ENGINE_VERSION,
        "passed": len(missing) == 0,
        "from_dept": key[0],
        "to_dept": key[1],
        "required_fields": list(required),
        "missing_fields": missing,
    }


__all__ = [
    "ENGINE_VERSION",
    "STUDIO_HANDOFF_CONTRACTS",
    "lint_ai_tells_bilingual",
    "evaluate_sucks_framework",
    "score_and_plan_sticky_sentences",
    "discover_invisible_threads",
    "mine_cold_open_candidates",
    "score_hook_bilingual",
    "audit_retention_curve",
    "build_surgical_deadair_edl",
    "score_arabic_title_thumbnail_pair",
    "validate_studio_department_handoff",
]
