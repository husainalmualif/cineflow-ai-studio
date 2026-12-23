"""Standalone Apache-2.0 video editing, beat-EDL, audio/caption, growth & craft engines.

Clean-room native implementations synthesizing core algorithms, mathematical models,
and specialist review rubrics across modern agentic video production workflows so
CineFlow AI Studio operates 100% standalone on any fresh GitHub clone without
requiring external plugins or colliding SKILL.md definitions.
"""

from __future__ import annotations

import math
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
from typography_engine import resolve_design_school  # noqa: E402  # pylint: disable=wrong-import-position


HOOK_22_ARCHETYPES: Tuple[Dict[str, str], ...] = (
    {
        "id": "contrarian_myth_break",
        "label": "Contrarian Myth Break",
        "ar_template": "أكبر غلطة يسوونها بـ {topic} هي اللي الكل ينصحك فيها — والدليل {proof}.",
        "en_template": "The #1 advice everyone repeats about {topic} is costing you — here is {proof}.",
    },
    {
        "id": "specific_metric_proof",
        "label": "Specific Metric Proof",
        "ar_template": "شلون وصلنا إلى {proof} في {topic} بتعديل واحد ما أخذ 10 دقائق.",
        "en_template": "How one 10-minute change in {topic} delivered {proof}.",
    },
    {
        "id": "negative_mistake_warning",
        "label": "Negative Mistake Warning",
        "ar_template": "لا تبدأ بـ {topic} قبل ما تلغي هالثلاث خطوات فوراً.",
        "en_template": "Stop doing {topic} until you delete these three steps.",
    },
    {
        "id": "curiosity_open_loop",
        "label": "Curiosity Open Loop",
        "ar_template": "إعداد واحد مخفي في {topic} غيّر النتيجة بالكامل ({proof}).",
        "en_template": "One hidden setting inside {topic} changed everything ({proof}).",
    },
    {
        "id": "before_after_delta",
        "label": "Before vs After Delta",
        "ar_template": "قبل شهر كان {topic} يضيع وقتي — اليوم النتيجة {proof}.",
        "en_template": "30 days ago {topic} stalled every week — today it runs at {proof}.",
    },
    {
        "id": "wide_funnel_bridge",
        "label": "Wide Funnel Door & Bridge",
        "ar_template": "الكل يشتكي إن الجودة نزلت مؤخراً، بس السبب الحقيقي مرتبط بـ {topic}.",
        "en_template": "Everyone notices quality dropping lately — the real culprit sits inside {topic}.",
    },
    {
        "id": "making_of_4beat",
        "label": "4-Beat Making-Of Story",
        "ar_template": "جربت أبني {topic} من الصفر هذا الأسبوع، وهذي النتيجة بالأرقام: {proof}.",
        "en_template": "I rebuilt {topic} from scratch this week — here is the exact outcome: {proof}.",
    },
    {
        "id": "time_compressed_experiment",
        "label": "Time-Compressed Experiment",
        "ar_template": "اختبرت 50 طريقة في {topic} عشان أوفر عليك شهرين، والفايز حقق {proof}.",
        "en_template": "I tested 50 variations of {topic} so you skip two months — the winner hit {proof}.",
    },
    {
        "id": "tear_down_critique",
        "label": "Live Teardown Critique",
        "ar_template": "خلنا نفكك ليش هذا النموذج في {topic} حقق {proof} ثانية بثانية.",
        "en_template": "Let us break down frame by frame why this {topic} example hit {proof}.",
    },
    {
        "id": "price_value_anchor",
        "label": "Price vs Value Anchor",
        "ar_template": "بديل مجاني في {topic} تفوّق على أداة بـ 300 دولار وحقق {proof}.",
        "en_template": "A zero-dollar {topic} workflow beat a $300 stack and reached {proof}.",
    },
    {
        "id": "tool_stack_reveal",
        "label": "Exact Tool Stack Reveal",
        "ar_template": "الأدوات الثلاث اللي أعتمد عليها يومياً في {topic} للوصول إلى {proof}.",
        "en_template": "The exact 3-tool stack running my {topic} workflow at {proof}.",
    },
    {
        "id": "client_question_trigger",
        "label": "Real Client Question Trigger",
        "ar_template": "سألني عميل أمس عن {topic}، وكان جوابي اختصر عليه {proof}.",
        "en_template": "A client asked me yesterday about {topic} — this answer saved {proof}.",
    },
    {
        "id": "side_by_side_ab",
        "label": "Side-by-Side A/B Contrast",
        "ar_template": "الفرق بين الهاوي والمحترف في {topic} يبان في أول 3 ثوانٍ ({proof}).",
        "en_template": "Amateur vs pro {topic} shows up in the first 3 seconds ({proof}).",
    },
    {
        "id": "forbidden_shortcut",
        "label": "Unpopular Shortcut",
        "ar_template": "الطريق المختصر في {topic} اللي محد يحب يعترف إنه يشتغل ({proof}).",
        "en_template": "The shortcut in {topic} nobody admits using — backed by {proof}.",
    },
    {
        "id": "day_one_vs_year_three",
        "label": "Day 1 vs Year 3 Reset",
        "ar_template": "لو رجعت أبدأ {topic} من الصفر اليوم، بسوي هالشي واحد فقط ({proof}).",
        "en_template": "If I restarted {topic} from day zero today, I would keep only this ({proof}).",
    },
    {
        "id": "sunken_cost_confession",
        "label": "Honest Mistake Confession",
        "ar_template": "خسرت أسبوعين في {topic} بسبب تفصيل صغير، ولما صلحته وصلت لـ {proof}.",
        "en_template": "I wasted two weeks on {topic} over one detail — fixing it unlocked {proof}.",
    },
    {
        "id": "rule_of_three_checklist",
        "label": "3-Point Diagnostic Gate",
        "ar_template": "ثلاث علامات تثبت إن شغلك في {topic} جاهز يحقق {proof}.",
        "en_template": "Three checks that prove your {topic} build is ready for {proof}.",
    },
    {
        "id": "silent_visual_first_line",
        "label": "Visual-First Frame One Line",
        "ar_template": "شوف الفرق في هاللقطة من {topic} قبل ما أغير حرف واحد ({proof}).",
        "en_template": "Watch this frame of {topic} change before I touch anything else ({proof}).",
    },
    {
        "id": "industry_secret_expose",
        "label": "Behind-the-Curtain Standard",
        "ar_template": "القاعدة اللي يطبقونها المحترفين في {topic} وما تنذكر في الشروحات ({proof}).",
        "en_template": "The quiet rule top studios apply to {topic} that tutorials skip ({proof}).",
    },
    {
        "id": "live_fix_transform",
        "label": "60-Second Live Fix",
        "ar_template": "عطني 60 ثانية أصلّح لك أكبر مشكلة في {topic} لنتيجة {proof}.",
        "en_template": "Give me 60 seconds to fix the weakest link in {topic} for {proof}.",
    },
    {
        "id": "prediction_stake",
        "label": "Dated Shift Stake",
        "ar_template": "طريقة {topic} القديمة انتهت هالسنة — هذا الأسلوب الجديد اللي حقق {proof}.",
        "en_template": "The old way of doing {topic} broke this year — this replacement hit {proof}.",
    },
    {
        "id": "direct_audience_callout",
        "label": "Specific Builder Callout",
        "ar_template": "إذا تشتغل على {topic} ونتائجك واقفة، هالتعديل وحده رفعنا إلى {proof}.",
        "en_template": "If your {topic} numbers plateaued, this single cut lifted us to {proof}.",
    },
)

AI_SLOP_PHRASES_EN: Tuple[str, ...] = (
    "in today's fast-paced world",
    "delve into",
    "unlock the power",
    "game-changer",
    "let's dive in",
    "without further ado",
    "it's not just about",
    "elevate your",
    "revolutionize",
    "tapestry",
)

AI_SLOP_PHRASES_AR: Tuple[str, ...] = (
    "في عالمنا المتسارع",
    "دعونا نتعمق",
    "لا يقتصر الأمر على",
    "نقلة نوعية غير مسبوقة",
    "مفتاح النجاح يكمن",
    "في ظل التطورات الحديثة",
    "هل تساءلت يوماً",
    "بكل ما تحمله الكلمة من معنى",
)

HYPERFRAMES_FIVE_SEAMS: Dict[str, Dict[str, Any]] = {
    "zoom_through": {
        "axis": "Z_forward",
        "exit_scale": "1.00 -> 1.20",
        "entry_scale": "0.75 -> 1.00",
        "derivative_sign": "positive_both_sides",
        "wrapper_peak_blur_px": {"text": 10, "surface": 19},
        "use_case": "Progressing deeper into the same thought across a text/surface swap.",
    },
    "inverse_zoom_through": {
        "axis": "Z_backward",
        "exit_scale": "1.00 -> 0.80",
        "entry_scale": "1.25 -> 1.00",
        "derivative_sign": "negative_both_sides",
        "wrapper_peak_blur_px": {"text": 10, "surface": 19},
        "use_case": "Pulling back to reveal a bigger arrival or structural payoff beat.",
    },
    "cut_the_curve": {
        "axis": "X_or_Y_translation",
        "exit_velocity": "ease_in_to_peak_at_cut",
        "entry_velocity": "peak_at_cut_ease_out_to_rest",
        "derivative_sign": "matched_vector_direction",
        "wrapper_peak_blur_px": {"text": 10, "surface": 18},
        "use_case": "Default inter-scene boundary carrying the film's directional current.",
    },
    "waterfall_cut": {
        "axis": "X_per_word_stagger",
        "exit_velocity": "per_word_stagger_lead_out",
        "entry_velocity": "per_word_stagger_follow_in",
        "derivative_sign": "matched_horizontal_flow",
        "wrapper_peak_blur_px": {"text": 8, "surface": 14},
        "use_case": "Word-level handoff between consecutive kinetic-typography beats.",
    },
    "rack_focus_blur_cut": {
        "axis": "Z_depth_of_field",
        "exit_velocity": "defocus_to_peak_blur",
        "entry_velocity": "refocus_from_matched_peak_blur",
        "derivative_sign": "symmetric_blur_envelope",
        "wrapper_peak_blur_px": {"text": 10, "surface": 20},
        "use_case": "Intentional visible DSLR focus-pull state swap on the same surface.",
    },
}


def _default_energy_at_ratio(progress: float) -> float:
    """Compute a 3-act energy curve (hook spike -> mid build -> climax drop)."""
    clamped = max(0.0, min(1.0, progress))
    if clamped <= 0.08:
        return 0.86
    if clamped < 0.72:
        return round(0.42 + 0.36 * ((clamped - 0.08) / 0.64), 3)
    return round(0.84 + 0.14 * ((clamped - 0.72) / 0.28), 3)


def plan_energy_matched_beat_edl(
    clips: List[Dict[str, Any]],
    *,
    beats_s: Optional[List[float]] = None,
    bpm: float = 120.0,
    duration_s: float = 30.0,
    energy_wave: Optional[List[float]] = None,
    beat_stride: int = 1,
    dynamic_energy_density: bool = True,
    exclude_ids: Optional[List[str]] = None,
    lead_clip_id: Optional[str] = None,
    pin_map: Optional[Dict[int, str]] = None,
    finish_style: str = "clean_cut",
) -> Dict[str, Any]:
    """Compile an energy-matched, scale-alternating beat-locked EDL from tagged clips.

    Supports beat-stride pacing, dynamic energy-wave cut density, excluded clips,
    lead hook pinning, beat-index pins, white-flash montage transitions, and
    1080x1920 over-under 960px dual-stack FFmpeg filtergraphs.
    """
    if bpm <= 0:
        raise ValueError("bpm must be positive.")
    if duration_s <= 0:
        raise ValueError("duration_s must be positive.")
    if finish_style not in {"clean_cut", "white_flash_montage", "overunder_960x1080"}:
        raise ValueError(f"Unsupported finish_style '{finish_style}'.")

    excluded = {str(cid) for cid in (exclude_ids or [])}
    usable_clips = [c for c in clips if str(c.get("id", "")) and str(c.get("id")) not in excluded]
    if not usable_clips:
        raise ValueError("At least one non-excluded clip with an 'id' is required.")

    beat_interval = 60.0 / float(bpm)
    raw_beats = sorted(float(ts) for ts in beats_s if 0.0 <= float(ts) <= duration_s) if beats_s else []
    if not raw_beats:
        step_count = max(2, int(math.floor(duration_s / beat_interval)) + 1)
        raw_beats = [round(idx * beat_interval, 4) for idx in range(step_count)]
    if raw_beats[0] > 0.05:
        raw_beats.insert(0, 0.0)

    base_stride = max(1, int(beat_stride))
    pins = {int(k): str(val) for k, val in (pin_map or {}).items()}
    clip_lookup = {str(c["id"]): c for c in usable_clips}

    cut_indices: List[int] = []
    cursor = 0
    total_beats = len(raw_beats)
    while cursor < total_beats:
        cut_indices.append(cursor)
        progress = raw_beats[cursor] / max(duration_s, 0.001)
        beat_energy = (
            float(energy_wave[cursor])
            if energy_wave and cursor < len(energy_wave)
            else _default_energy_at_ratio(progress)
        )
        if not dynamic_energy_density:
            step = base_stride
        elif beat_energy >= 0.78:
            step = base_stride
        elif beat_energy >= 0.42:
            step = max(2, base_stride * 2)
        else:
            step = max(4, base_stride * 3)
        next_pinned = [idx for idx in pins if cursor < idx < cursor + step]
        cursor = min(next_pinned) if next_pinned else cursor + step

    edl_cuts: List[Dict[str, Any]] = []
    prev_clip_id: Optional[str] = None
    prev_scale: Optional[str] = None
    scale_switches = 0

    for cut_pos, beat_idx in enumerate(cut_indices):
        start_t = raw_beats[beat_idx]
        end_t = raw_beats[cut_indices[cut_pos + 1]] if cut_pos + 1 < len(cut_indices) else float(duration_s)
        seg_dur = round(max(0.08, end_t - start_t), 4)
        if start_t >= duration_s:
            break

        progress = start_t / max(duration_s, 0.001)
        target_energy = (
            float(energy_wave[beat_idx])
            if energy_wave and beat_idx < len(energy_wave)
            else _default_energy_at_ratio(progress)
        )

        chosen: Optional[Dict[str, Any]] = None
        if cut_pos == 0 and lead_clip_id and lead_clip_id in clip_lookup:
            chosen = clip_lookup[lead_clip_id]
        elif beat_idx in pins and pins[beat_idx] in clip_lookup:
            chosen = clip_lookup[pins[beat_idx]]

        if chosen is None:
            best_score = -999.0
            for candidate in usable_clips:
                cand_id = str(candidate["id"])
                cand_dur = float(candidate.get("duration_s", seg_dur + 1.0))
                cand_energy = float(candidate.get("energy", 0.6))
                cand_quality = float(candidate.get("quality", 7.5)) / 10.0
                cand_scale = str(candidate.get("scale", "MEDIUM")).upper()
                burned_penalty = 0.35 if candidate.get("has_burned_text") else 0.0
                repeat_penalty = 0.65 if cand_id == prev_clip_id and len(usable_clips) > 1 else 0.0
                short_penalty = 0.40 if cand_dur < seg_dur else 0.0
                scale_bonus = 0.18 if prev_scale and cand_scale != prev_scale else 0.0
                energy_fit = 1.0 - abs(cand_energy - target_energy)
                score = (energy_fit * 0.55) + (cand_quality * 0.30) + scale_bonus - burned_penalty - repeat_penalty - short_penalty
                if score > best_score:
                    best_score = score
                    chosen = candidate

        assert chosen is not None
        chosen_id = str(chosen["id"])
        chosen_scale = str(chosen.get("scale", "MEDIUM")).upper()
        if prev_scale and chosen_scale != prev_scale:
            scale_switches += 1

        transition = "hard_cut"
        if finish_style == "white_flash_montage" and target_energy >= 0.78 and cut_pos > 0:
            transition = "white_flash_4f"
        elif target_energy >= 0.80 and cut_pos > 0:
            transition = "optical_zoom_punch"

        edl_cuts.append(
            {
                "cut_index": cut_pos,
                "beat_index": beat_idx,
                "start_s": round(start_t, 4),
                "end_s": round(min(end_t, float(duration_s)), 4),
                "duration_s": seg_dur,
                "clip_id": chosen_id,
                "scale": chosen_scale,
                "motion": str(chosen.get("motion", "push_in")),
                "target_energy": round(target_energy, 3),
                "clip_energy": round(float(chosen.get("energy", 0.6)), 3),
                "transition": transition,
            }
        )
        prev_clip_id = chosen_id
        prev_scale = chosen_scale

    if finish_style == "overunder_960x1080":
        ffmpeg_filter = (
            "[0:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,setsar=1[top];"
            "[1:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,setsar=1[bot];"
            "[top][bot]vstack=inputs=2,format=yuv420p[vout]"
        )
    elif finish_style == "white_flash_montage":
        ffmpeg_filter = (
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,"
            "geq=r='min(255,r(X,Y)+180*exp(-14*T))':g='min(255,g(X,Y)+180*exp(-14*T))':b='min(255,b(X,Y)+180*exp(-14*T))'"
        )
    else:
        ffmpeg_filter = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p"

    durations = [item["duration_s"] for item in edl_cuts] or [duration_s]
    alternation_ratio = round(scale_switches / max(1, len(edl_cuts) - 1), 3) if len(edl_cuts) > 1 else 1.0

    return {
        "valid": len(edl_cuts) > 0,
        "bpm": float(bpm),
        "duration_s": float(duration_s),
        "finish_style": finish_style,
        "cut_count": len(edl_cuts),
        "avg_shot_duration_s": round(sum(durations) / len(durations), 3),
        "max_shot_duration_s": round(max(durations), 3),
        "scale_alternation_ratio": alternation_ratio,
        "ffmpeg_layout_filter": ffmpeg_filter,
        "cuts": edl_cuts,
    }


def build_speech_ducking_envelope(
    speech_segments: List[Dict[str, float]],
    *,
    music_base_db: float = -6.0,
    duck_depth_db: float = -12.0,
    ramp_down_s: float = 0.15,
    post_hold_s: float = 0.20,
    ramp_up_s: float = 0.50,
    pause_bridge_s: float = 0.85,
) -> Dict[str, Any]:
    """Build a non-pumping speech-lookahead music ducking envelope & FFmpeg expression.

    Merges adjacent speech phrases separated by less than `pause_bridge_s` (0.85s default)
    so music never pumps up and down during natural speaker breaths.
    """
    cleaned: List[Tuple[float, float]] = []
    for seg in speech_segments:
        start_t = float(seg.get("start_s", 0.0))
        end_t = float(seg.get("end_s", start_t))
        if end_t > start_t:
            cleaned.append((start_t, end_t))
    cleaned.sort(key=lambda pair: pair[0])

    merged: List[Tuple[float, float]] = []
    for start_t, end_t in cleaned:
        if merged and (start_t - merged[-1][1]) < pause_bridge_s:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end_t))
        else:
            merged.append((start_t, end_t))

    ducked_db = round(music_base_db + duck_depth_db, 2)
    full_lin = round(10.0 ** (music_base_db / 20.0), 4)
    duck_lin = round(10.0 ** (ducked_db / 20.0), 4)

    windows: List[Dict[str, float]] = []
    expr_terms: List[str] = []
    for start_t, end_t in merged:
        r_start = round(max(0.0, start_t - ramp_down_s), 3)
        d_start = round(start_t, 3)
        d_end = round(end_t + post_hold_s, 3)
        r_end = round(d_end + ramp_up_s, 3)
        windows.append(
            {
                "ramp_down_start_s": r_start,
                "duck_full_start_s": d_start,
                "duck_hold_end_s": d_end,
                "recovery_end_s": r_end,
            }
        )
        down_span = max(0.02, round(d_start - r_start, 3))
        up_span = max(0.05, round(r_end - d_end, 3))
        term = (
            f"if(between(t,{r_start},{d_start}),{full_lin}-({full_lin - duck_lin})*(t-{r_start})/{down_span},"
            f"if(between(t,{d_start},{d_end}),{duck_lin},"
            f"if(between(t,{d_end},{r_end}),{duck_lin}+({full_lin - duck_lin})*(t-{d_end})/{up_span},__NEXT__)))"
        )
        expr_terms.append(term)

    volume_expr = str(full_lin)
    for term in reversed(expr_terms):
        volume_expr = term.replace("__NEXT__", volume_expr)

    return {
        "music_base_db": music_base_db,
        "ducked_floor_db": ducked_db,
        "pause_bridge_s": pause_bridge_s,
        "raw_segment_count": len(cleaned),
        "merged_window_count": len(windows),
        "bridged_breath_pauses": max(0, len(cleaned) - len(windows)),
        "windows": windows,
        "ffmpeg_keyframed_volume_filter": f"volume='{volume_expr}':eval=frame",
        "ffmpeg_sidechain_fallback": (
            "[1:a]volume="
            f"{music_base_db}dB[bgm];[bgm][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=500[ducked]"
        ),
    }


def audit_mobile_caption_styling(
    cues: List[Dict[str, Any]],
    *,
    aspect_ratio: str = "9:16",
    font_px: int = 68,
    caption_mode: str = "sentence",
    y_bottom_margin_px: int = 430,
) -> Dict[str, Any]:
    """Validate caption cues against mobile/broadcast safe-width, CPS, duration & UI safe zones."""
    is_vertical = aspect_ratio == "9:16"
    safe_width_px = 900 if is_vertical else 1728
    max_cpl = 14 if caption_mode == "punchy_shortform" else (32 if is_vertical else 42)
    min_dur_s = 0.35 if caption_mode == "punchy_shortform" else 1.0
    max_dur_s = 3.0 if caption_mode == "punchy_shortform" else 6.0

    issues: List[str] = []
    if is_vertical and y_bottom_margin_px < 420:
        issues.append(
            f"y_bottom_margin_px={y_bottom_margin_px} is inside TikTok/Reels bottom UI (< 420px / 22% of 1920px)."
        )

    audited_cues: List[Dict[str, Any]] = []
    prev_end: Optional[float] = None

    for idx, cue in enumerate(cues):
        text = str(cue.get("text", "")).strip()
        start_t = float(cue.get("start_s", 0.0))
        end_t = float(cue.get("end_s", start_t + 1.5))
        dur = round(max(0.001, end_t - start_t), 3)
        lines = [line.strip() for line in text.splitlines() if line.strip()] or [text]
        longest_chars = max((len(line) for line in lines), default=0)
        has_cased = any(ch.isupper() or ch.islower() for ch in text)
        is_all_caps = has_cased and not any(ch.islower() for ch in text)
        glyph_factor = 0.55 if is_all_caps else 0.44
        est_width_px = round(longest_chars * glyph_factor * font_px, 1)
        clean_chars = len(text.replace("\n", " "))
        cps = round(clean_chars / dur, 2)

        cue_warnings: List[str] = []
        if len(lines) > 2:
            cue_warnings.append(f"cue[{idx}] has {len(lines)} lines (max 2).")
        if longest_chars > max_cpl:
            cue_warnings.append(f"cue[{idx}] line length {longest_chars} exceeds max_cpl={max_cpl}.")
        if est_width_px > safe_width_px:
            cue_warnings.append(f"cue[{idx}] estimated width {est_width_px}px overflows safe_width={safe_width_px}px.")
        if cps > 17.0 and caption_mode != "punchy_shortform":
            cue_warnings.append(f"cue[{idx}] reading speed {cps} CPS exceeds 17.0 CPS broadcast ceiling.")
        if dur < min_dur_s or dur > max_dur_s:
            cue_warnings.append(f"cue[{idx}] duration {dur}s outside [{min_dur_s}s, {max_dur_s}s].")
        if prev_end is not None:
            gap = round(start_t - prev_end, 4)
            if 0.001 < gap < 0.065:
                cue_warnings.append(f"cue[{idx}] 1-frame flicker gap ({gap}s) after previous cue; snap to 0 or >=2 frames.")

        issues.extend(cue_warnings)
        audited_cues.append(
            {
                "index": idx,
                "start_s": start_t,
                "end_s": end_t,
                "duration_s": dur,
                "lines": len(lines),
                "longest_line_chars": longest_chars,
                "estimated_width_px": est_width_px,
                "cps": cps,
                "valid": len(cue_warnings) == 0,
            }
        )
        prev_end = end_t

    margin_v = y_bottom_margin_px if is_vertical else 72
    ffmpeg_ass_burn = (
        "ffmpeg -y -i input.mp4 -vf "
        f"\"subtitles=captions.srt:force_style='FontName=Cairo Bold,FontSize={font_px},"
        "PrimaryColour=&H00F2F2F2,BackColour=&HC0000000,BorderStyle=4,Outline=0,Shadow=0,"
        f"Alignment=2,MarginV={margin_v}'\" -c:a copy captioned_out.mp4"
    )

    return {
        "valid": len(issues) == 0,
        "aspect_ratio": aspect_ratio,
        "caption_mode": caption_mode,
        "safe_width_px": safe_width_px,
        "font_px": font_px,
        "y_bottom_margin_px": y_bottom_margin_px,
        "cue_count": len(audited_cues),
        "issues": issues,
        "cues": audited_cues,
        "ffmpeg_burn_in_recipe": ffmpeg_ass_burn,
    }


def humanize_script_check(script_text: str) -> Dict[str, Any]:
    """Audit Arabic/English short-form scripts for AI-slop clichés & cadence bloat."""
    raw = str(script_text or "").strip()
    lowered = raw.lower()
    flagged: List[str] = []
    for phrase in AI_SLOP_PHRASES_EN:
        if phrase in lowered:
            flagged.append(phrase)
    for phrase in AI_SLOP_PHRASES_AR:
        if phrase in raw:
            flagged.append(phrase)

    sentences = [seg.strip() for seg in re.split(r"[.!؟?\n]+", raw) if seg.strip()]
    long_sentences = [seg for seg in sentences if len(seg.split()) > 22]
    penalty = (len(flagged) * 16) + (len(long_sentences) * 8)
    human_score = max(0, 100 - penalty)

    return {
        "valid": len(flagged) == 0 and len(long_sentences) == 0,
        "human_score": human_score,
        "flagged_ai_cliches": flagged,
        "overlong_sentence_count": len(long_sentences),
        "word_count": len(raw.split()),
        "estimated_spoken_duration_s": round(len(raw.split()) / 2.4, 1),
    }


def generate_viral_hooks_and_outliers_plan(
    topic: str,
    *,
    proof_metric: str = "3.4x watch-time lift",
    language: str = "ar",
    script_draft: Optional[str] = None,
    reels_metrics: Optional[List[Dict[str, Any]]] = None,
    outlier_threshold_x: float = 3.0,
) -> Dict[str, Any]:
    """Generate 22-archetype viral hooks, anti-AI humanizer report & 3x-median outlier remakes."""
    clean_topic = str(topic or "").strip()
    if not clean_topic:
        raise ValueError("topic must not be empty.")

    is_ar = str(language or "ar").lower().startswith("ar")
    template_key = "ar_template" if is_ar else "en_template"
    hooks = [
        {
            "rank": idx + 1,
            "formula_id": item["id"],
            "formula_label": item["label"],
            "hook_text": item[template_key].format(topic=clean_topic, proof=proof_metric),
        }
        for idx, item in enumerate(HOOK_22_ARCHETYPES)
    ]

    humanizer = humanize_script_check(script_draft or hooks[0]["hook_text"])

    outlier_report: Dict[str, Any] = {
        "status": "not_provided",
        "median_views": 0.0,
        "outliers": [],
        "remake_angles": [],
    }
    if reels_metrics is not None:
        organic_window = []
        for reel in reels_metrics:
            age_days = int(reel.get("age_days", 30))
            caption = str(reel.get("caption", "")).lower()
            sponsored = bool(reel.get("is_sponsored")) or any(
                tag in caption for tag in ("#ad", "paid partnership", "#sponsored")
            )
            if 7 <= age_days <= 180 and not sponsored:
                organic_window.append(reel)

        if len(organic_window) < 10:
            outlier_report = {
                "status": "sample_too_small",
                "eligible_organic_reels": len(organic_window),
                "minimum_required": 10,
                "median_views": 0.0,
                "outliers": [],
                "remake_angles": [],
            }
        else:
            sorted_views = sorted(float(r.get("views", 0)) for r in organic_window)
            mid = len(sorted_views) // 2
            median_val = sorted_views[mid] if len(sorted_views) % 2 == 1 else sorted_views[mid]
            median_safe = max(1.0, float(statistics.median(sorted_views)))
            ranked = []
            for reel in organic_window:
                views_val = float(reel.get("views", 0))
                ratio = round(views_val / median_safe, 2)
                if ratio >= outlier_threshold_x:
                    ranked.append(
                        {
                            "id": str(reel.get("id", "reel")),
                            "views": int(views_val),
                            "x_median": ratio,
                            "hook_line": str(reel.get("hook_line", clean_topic)),
                            "duration_s": float(reel.get("duration_s", 35.0)),
                        }
                    )
            ranked.sort(key=lambda item: item["x_median"], reverse=True)
            remakes = [
                {
                    "remake_slot": slot + 1,
                    "source_outlier_id": ranked[slot % len(ranked)]["id"],
                    "source_x_median": ranked[slot % len(ranked)]["x_median"],
                    "adaptation_mode": mode_label,
                    "opening_hook": hooks[slot]["hook_text"],
                }
                for slot, mode_label in enumerate(
                    (
                        "Same structural hook + creator's own week proof",
                        "Wide funnel door -> niche pearl pivot",
                        "4-beat making-of experiment with real numbers",
                        "Contrarian myth reversal + side-by-side frame",
                        "60-second teardown + Vox paper-collage B-roll",
                    )
                )
            ] if ranked else []
            outlier_report = {
                "status": "ok",
                "eligible_organic_reels": len(organic_window),
                "upper_middle_views": median_val,
                "median_views": round(median_safe, 1),
                "threshold_x": outlier_threshold_x,
                "outliers": ranked,
                "remake_angles": remakes,
            }

    return {
        "topic": clean_topic,
        "language": "ar" if is_ar else "en",
        "top_3_hooks": hooks[:3],
        "all_22_hooks": hooks,
        "humanizer_audit": humanizer,
        "outlier_analysis": outlier_report,
        "creator_style_template": {
            "cuts_per_minute": 28,
            "avg_shot_s": 2.1,
            "punch_in_scale": 1.08,
            "caption_band_y_pct": 0.72,
            "broll_overlay_ratio": 0.45,
            "vox_halftone_collage_ready": True,
        },
    }


def run_specialist_craft_council(
    project_spec: Dict[str, Any],
    *,
    specialist: str = "all",
) -> Dict[str, Any]:
    """Run the multi-specialist editing craft council, HyperFrames seam law & 3D/rig blueprints."""
    valid_specialists = {
        "all",
        "shortform_strategist",
        "retention_editor",
        "trailer_editor",
        "seamless_loop",
        "podcast_and_review",
        "arabic_visual_polish",
        "hyperframes_5_seams",
        "threejs_gsap_manim_rig",
    }
    if specialist not in valid_specialists:
        raise ValueError(f"Unknown specialist '{specialist}'. Choose from {sorted(valid_specialists)}.")

    duration_s = float(project_spec.get("duration_s", 45.0))
    first_cut_s = float(project_spec.get("first_cut_s", 1.8))
    avg_shot_s = float(project_spec.get("avg_shot_s", 2.1))
    max_static_gap_s = float(project_spec.get("max_static_gap_s", 14.0))
    bpm = float(project_spec.get("bpm", 120.0))
    seam_name = str(project_spec.get("hyperframes_seam", "cut_the_curve"))
    world_tier = str(project_spec.get("world_tier", "production"))

    reviews: Dict[str, Dict[str, Any]] = {}

    if specialist in {"all", "shortform_strategist"}:
        sf_warnings: List[str] = []
        if first_cut_s > 3.0:
            sf_warnings.append(f"First cut at {first_cut_s}s exceeds 3.0s hook survival gate.")
        if project_spec.get("has_branded_intro", False):
            sf_warnings.append("Delete branded intro animation; open on visual hook + specific line on frame 1.")
        if avg_shot_s > 3.0:
            sf_warnings.append(f"Average shot {avg_shot_s}s is slower than 1.5-2.5s short-form cadence.")
        reviews["shortform_strategist"] = {
            "passed": len(sf_warnings) == 0,
            "safe_boxes_1080x1920": {
                "text_y_band_px": [230, 1498],
                "face_center_box_px": [90, 260, 990, 1660],
                "right_rail_clear_px": 180,
            },
            "warnings": sf_warnings,
        }

    if specialist in {"all", "retention_editor"}:
        ret_warnings: List[str] = []
        if max_static_gap_s > 40.0:
            ret_warnings.append(f"Visual cliff detected: {max_static_gap_s}s stretch without visual change (> 40s max).")
        payoff_s = float(project_spec.get("payoff_stated_by_s", 16.0))
        if duration_s >= 90.0 and payoff_s > 20.0:
            ret_warnings.append(f"Premise payoff stated at {payoff_s}s; front-load by 0:20.")
        interrupt_timestamps = [round(ts, 1) for ts in range(75, int(duration_s), 75)] if duration_s > 75 else []
        reviews["retention_editor"] = {
            "passed": len(ret_warnings) == 0,
            "pattern_interrupt_schedule_s": interrupt_timestamps,
            "warnings": ret_warnings,
        }

    if specialist in {"all", "trailer_editor"}:
        act1_end = round(duration_s * 0.35, 2)
        act2_end = round(duration_s * 0.65, 2)
        button_start = round(max(act2_end + 2.0, duration_s - 5.0), 2)
        reviews["trailer_editor"] = {
            "passed": True,
            "act_boundaries_s": {
                "act1_setup": [0.0, act1_end],
                "act2_escalation": [act1_end, act2_end],
                "act3_halving_build": [act2_end, round(button_start - 2.0, 2)],
                "pre_title_silence_drop_s": [round(button_start - 2.0, 2), button_start],
                "post_title_button_s": [button_start, duration_s],
            },
            "halving_cut_ladder_s": [2.4, 1.4, 1.0, 0.5, 0.25, 0.13],
        }

    if specialist in {"all", "seamless_loop"}:
        bar_duration_s = (60.0 / max(1.0, bpm)) * 4.0
        nearest_bars = max(1, round(duration_s / bar_duration_s))
        exact_bar_duration_s = round(nearest_bars * bar_duration_s, 4)
        bar_delta = abs(duration_s - exact_bar_duration_s)
        loop_warnings: List[str] = []
        if bar_delta > 0.04:
            loop_warnings.append(
                f"duration_s={duration_s} is not a whole 4/4 bar multiple at {bpm} BPM (snap to {exact_bar_duration_s}s)."
            )
        if project_spec.get("has_seam_fade", False):
            loop_warnings.append("Remove fade at loop boundary; fades announce the seam.")
        reviews["seamless_loop"] = {
            "passed": len(loop_warnings) == 0,
            "recommended_whole_bar_duration_s": exact_bar_duration_s,
            "whole_bar_count": nearest_bars,
            "warnings": loop_warnings,
        }

    if specialist in {"all", "podcast_and_review"}:
        reviews["podcast_and_review"] = {
            "passed": True,
            "multicam_rules": {
                "mandatory_written_hook_card": True,
                "j_l_cut_reaction_lead_s": 0.35,
                "target_loudness_lufs": -16.0,
            },
            "product_review_rules": {
                "align_cuts_to_speech_energy_onset": True,
                "never_invent_price_or_discount_code": True,
                "pre_render_contact_sheet_stills": 14,
            },
        }

    if specialist in {"all", "arabic_visual_polish"}:
        cover_words = int(project_spec.get("cover_word_count", 4))
        ar_warnings = []
        if cover_words > 5:
            ar_warnings.append(f"Reel cover has {cover_words} words; keep <= 5 words inside centered 1:1 square.")
        reviews["arabic_visual_polish"] = {
            "passed": len(ar_warnings) == 0,
            "birefnet_soft_hair_cutout": {
                "alpha_feather_px": 1.5,
                "room_spill_desat_edge_px": 3,
                "behind_head_kashida_depth": True,
            },
            "exploded_3d_layer_callout": {"z_layer_gap_px": 64, "callout_stroke_px": 2, "fps": 60},
            "reel_cover_spec": {"center_square_ratio": "1:1", "default_cream_bg": "#F0EEE6", "max_words": 5},
            "warnings": ar_warnings,
        }

    if specialist in {"all", "hyperframes_5_seams"}:
        chosen_seam = HYPERFRAMES_FIVE_SEAMS.get(seam_name, HYPERFRAMES_FIVE_SEAMS["cut_the_curve"])
        reviews["hyperframes_5_seams"] = {
            "passed": seam_name in HYPERFRAMES_FIVE_SEAMS,
            "selected_seam": seam_name if seam_name in HYPERFRAMES_FIVE_SEAMS else "cut_the_curve",
            "seam_contract": chosen_seam,
            "all_5_seams": HYPERFRAMES_FIVE_SEAMS,
            "root_opaque_guard": "#root must carry opaque background color; never leave transparent gaps across cuts.",
            "reverse_video_frame_time_formula": "math.floor((frame_index / fps) * 1_000_000) / 1_000_000",
        }

    if specialist in {"all", "threejs_gsap_manim_rig"}:
        glb_count = int(project_spec.get("glb_asset_count", 8))
        rig_warnings: List[str] = []
        if world_tier == "production" and glb_count < 8:
            rig_warnings.append(
                f"production 3D world tier requires >= 8 licensed GLB models across 4 categories (got {glb_count})."
            )
        reviews["threejs_gsap_manim_rig"] = {
            "passed": len(rig_warnings) == 0,
            "threejs_world_contract": {
                "tier": world_tier,
                "min_glb_palette": 8,
                "semantic_categories": ["terrain_landmark", "architecture", "foliage", "props"],
                "pbr_terrain_layers": 3,
            },
            "character_rig_2d_contract": {
                "explicit_integer_layers": True,
                "artwork_space_pivots": True,
                "joint_angle_clamps_deg": {"head": [-25, 25], "limb": [-110, 110]},
                "qa_gate": "Playwright frame capture + ffprobe stream/duration verification",
            },
            "manim_3b1b_contract": {
                "phases": ["concept_aha_moment", "misconception_contrast", "visual_morph_proof"],
            },
            "warnings": rig_warnings,
        }

    all_passed = all(section.get("passed", True) for section in reviews.values())
    return {
        "valid": all_passed,
        "specialist_scope": specialist,
        "reviews": reviews,
    }


ARABIC_43_FONT_PAIRING_MATRIX: Dict[str, Dict[str, Any]] = {
    "viral_hook_reel": {
        "preset_id": "viral_hook_reel",
        "headline_font": "TS Zunburk VF",
        "headline_weight": 900,
        "headline_file": "TSZunburkVF-Black.ttf",
        "open_fallback_headline_font": "Marhey",
        "open_fallback_headline_file": "Marhey-Bold.ttf",
        "caption_font": "Lyon Arabic Display",
        "caption_weight": 700,
        "caption_file": "LyonArabic-DisplayBold.ttf",
        "open_fallback_caption_font": "Cairo",
        "open_fallback_caption_file": "Cairo-Bold.ttf",
        "latin_accent_font": "Guesswhat",
        "latin_accent_file": "Guesswhat-Exceptional.otf",
        "open_fallback_latin_file": "Cairo-Bold.ttf",
        "design_school": "neo_brutalism",
        "separator_glyph": "·",
        "dot_ligature_warning": "TS Zunburk VF renders 3 calligraphic dots under final -ين/-تين/-بين (e.g. البراكين); switch headline to Lyon Arabic Display Bold (or Cairo Bold OFL) whenever a title word ends in -ين.",
        "use_cases": ("viral 9:16 reels", "behind-the-person titles", "1:1 reel covers", "3s hook punch"),
    },
    "national_khaleeji_heritage": {
        "preset_id": "national_khaleeji_heritage",
        "headline_font": "Tasees",
        "headline_weight": 400,
        "headline_file": "Tasees-Regular.ttf",
        "open_fallback_headline_font": "Reem Kufi",
        "open_fallback_headline_file": "ReemKufi-Bold.ttf",
        "caption_font": "Lyon Arabic Display",
        "caption_weight": 700,
        "caption_file": "LyonArabic-DisplayBold.ttf",
        "open_fallback_caption_font": "Cairo",
        "open_fallback_caption_file": "Cairo-Bold.ttf",
        "emblem_font": "Arslan Wessam",
        "emblem_file": "ArslanWessam-Regular.ttf",
        "latin_accent_font": "Guesswhat",
        "latin_accent_file": "Guesswhat-Exceptional.otf",
        "open_fallback_latin_file": "Cairo-Bold.ttf",
        "design_school": "art_deco",
        "separator_glyph": "·",
        "use_cases": ("Arabian & Gulf heritage", "cultural documentaries", "equestrian & classic architecture"),
    },
    "paper_collage_and_aldaheeh": {
        "preset_id": "paper_collage_and_aldaheeh",
        "headline_font": "Aref Ruqaa",
        "headline_weight": 700,
        "headline_file": "ArefRuqaa-Bold.ttf",
        "open_fallback_headline_font": "Aref Ruqaa",
        "open_fallback_headline_file": "ArefRuqaa-Bold.ttf",
        "caption_font": "Khalid Art",
        "caption_weight": 700,
        "caption_file": "KhalidArt-Bold.ttf",
        "open_fallback_caption_font": "Tajawal",
        "open_fallback_caption_file": "Tajawal-Bold.ttf",
        "quote_font": "Amiri",
        "quote_file": "Amiri-Bold.ttf",
        "design_school": "paper_cutout",
        "requires_ruqaa_zwj_guard": True,
        "separator_glyph": "·",
        "use_cases": ("Vox paper collage", "Hojas Paper & Al-Daheeh styles", "educational explainers"),
    },
    "poetic_majlis_and_calligraphy": {
        "preset_id": "poetic_majlis_and_calligraphy",
        "headline_font": "Arslan Wessam",
        "headline_weight": 400,
        "headline_file": "ArslanWessam-Regular.ttf",
        "open_fallback_headline_font": "Amiri",
        "open_fallback_headline_file": "Amiri-Bold.ttf",
        "caption_font": "Amiri",
        "caption_weight": 700,
        "caption_file": "Amiri-Bold.ttf",
        "open_fallback_caption_font": "Amiri",
        "open_fallback_caption_file": "Amiri-Bold.ttf",
        "swash_font": "DecoType Naskh Swashes",
        "swash_file": "DecoTypeNaskh-Swashes.ttf",
        "nastaliq_font": "Urdu Typesetting",
        "nastaliq_file": "UrduTypesetting-Bold.ttf",
        "design_school": "art_nouveau",
        "separator_glyph": "ـ",
        "use_cases": ("vocalized Arabic poetry", "majlis & spiritual storytelling", "manuscript Naskh"),
    },
    "modern_commercial_launch": {
        "preset_id": "modern_commercial_launch",
        "headline_font": "Khalid Art",
        "headline_weight": 700,
        "headline_file": "KhalidArt-Bold.ttf",
        "open_fallback_headline_font": "Tajawal",
        "open_fallback_headline_file": "Tajawal-Bold.ttf",
        "caption_font": "Lyon Arabic Display",
        "caption_weight": 700,
        "caption_file": "LyonArabic-DisplayBold.ttf",
        "open_fallback_caption_font": "Cairo",
        "open_fallback_caption_file": "Cairo-Bold.ttf",
        "emphasis_file": "LyonArabic-DisplayBoldSlanted.ttf",
        "latin_accent_font": "Guesswhat",
        "latin_accent_file": "Guesswhat-Exceptional.otf",
        "open_fallback_latin_file": "Cairo-Bold.ttf",
        "design_school": "kinetic_typography",
        "separator_glyph": "|",
        "use_cases": ("product reviews", "Huashu/OpenMotion launch films", "tech & e-commerce ads"),
    },
    "academic_whiteboard_16x9": {
        "preset_id": "academic_whiteboard_16x9",
        "headline_font": "Cairo",
        "headline_weight": 700,
        "headline_file": "Cairo-Bold.ttf",
        "open_fallback_headline_font": "Cairo",
        "open_fallback_headline_file": "Cairo-Bold.ttf",
        "caption_font": "Amiri",
        "caption_weight": 700,
        "caption_file": "Amiri-Bold.ttf",
        "open_fallback_caption_font": "Amiri",
        "open_fallback_caption_file": "Amiri-Bold.ttf",
        "latin_accent_font": "Cairo",
        "latin_accent_file": "Cairo-SemiBold.ttf",
        "open_fallback_latin_file": "Cairo-SemiBold.ttf",
        "design_school": "hand_drawn_doodle",
        "separator_glyph": "·",
        "use_cases": ("16:9 school presentations", "whiteboard lessons", "warm editorial explainers"),
    },
    "academic_research_dark_hud": {
        "preset_id": "academic_research_dark_hud",
        "headline_font": "Cairo",
        "headline_weight": 700,
        "headline_file": "Cairo-Bold.ttf",
        "open_fallback_headline_font": "Cairo",
        "open_fallback_headline_file": "Cairo-Bold.ttf",
        "caption_font": "IBM Plex Sans Arabic",
        "caption_weight": 700,
        "caption_file": "IBMPlexSansArabic-Bold.ttf",
        "open_fallback_caption_font": "IBM Plex Sans Arabic",
        "open_fallback_caption_file": "IBMPlexSansArabic-Bold.ttf",
        "latin_accent_font": "IBM Plex Sans Arabic",
        "latin_accent_file": "IBMPlexSansArabic-SemiBold.ttf",
        "open_fallback_latin_file": "IBMPlexSansArabic-SemiBold.ttf",
        "design_school": "swiss_style",
        "separator_glyph": "·",
        "use_cases": ("16:9 graduation capstone", "university research explainers", "architecture & metric HUDs"),
    },
    "academic_vertical_explainer_9x16": {
        "preset_id": "academic_vertical_explainer_9x16",
        "headline_font": "Readex Pro",
        "headline_weight": 700,
        "headline_file": "ReadexPro-Bold.ttf",
        "open_fallback_headline_font": "Readex Pro",
        "open_fallback_headline_file": "ReadexPro-Bold.ttf",
        "caption_font": "Cairo",
        "caption_weight": 700,
        "caption_file": "Cairo-Bold.ttf",
        "open_fallback_caption_font": "Cairo",
        "open_fallback_caption_file": "Cairo-Bold.ttf",
        "latin_accent_font": "Readex Pro",
        "latin_accent_file": "ReadexPro-SemiBold.ttf",
        "open_fallback_latin_file": "ReadexPro-SemiBold.ttf",
        "design_school": "bento_grid",
        "separator_glyph": "·",
        "use_cases": ("9:16 vertical academic reels", "STEM formula walkthroughs", "mobile study cards"),
    },
}

# Backward-compatible symbol alias preserved for existing callers
ARABIC_20_FONT_PAIRING_MATRIX: Dict[str, Dict[str, Any]] = ARABIC_43_FONT_PAIRING_MATRIX


def _resolve_arabic_studio_vault(vault_dir: Optional[str] = None) -> str:
    """Resolve the Arabic Studio font vault without hardcoded OS user paths."""
    if vault_dir and str(vault_dir).strip():
        return str(vault_dir).strip()
    env_dir = os.environ.get("ARABIC_STUDIO_FONTS_DIR", "").strip()
    if env_dir:
        return env_dir
    home_vault = Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio"
    if home_vault.is_dir():
        return home_vault.as_posix()
    repo_vault = Path(__file__).resolve().parent.parent / "resources" / "arabic-studio"
    if repo_vault.is_dir():
        return repo_vault.as_posix()
    return home_vault.as_posix()


def select_arabic_font_pairing(
    brief_or_style: str,
    *,
    vault_dir: Optional[str] = None,
    design_school: Optional[str] = None,
) -> Dict[str, Any]:
    """Select an optimal <=2-family Arabic + 1 Latin accent pairing from the 43-font (29 OFL + 14 optional local) vault."""
    resolved_vault = _resolve_arabic_studio_vault(vault_dir)
    text = str(brief_or_style or "").strip().lower()
    school_obj = resolve_design_school(design_school)

    if any(k in text for k in ("9:16", "stem", "formula", "معادلة", "خوارزمية", "vertical explainer")) and any(
        k in text for k in ("academic", "school", "university", "stem", "formula", "شرح", "معادلة", "علمي", "درس")
    ):
        key = "academic_vertical_explainer_9x16"
    elif any(k in text for k in ("graduation", "capstone", "thesis", "research", "paper", "تخرج", "جامع", "ورقة بحث", "بحث علمي", "hud")):
        key = "academic_research_dark_hud"
    elif any(k in text for k in ("school", "whiteboard", "classroom", "academic", "درس", "مدرس", "سبورة", "تعليمي", "مشروع طالب")):
        key = "academic_whiteboard_16x9"
    elif any(k in text for k in ("تراث", "عربي", "خليجي", "وطني", "خيل", "تأسيس", "عمارة", "heritage", "national", "arabian", "khaleeji")):
        key = "national_khaleeji_heritage"
    elif any(k in text for k in ("ورق", "كولاج", "الدحيح", "رقعة", "شرح", "vox", "paper", "collage", "explainer", "ruqaa")):
        key = "paper_collage_and_aldaheeh"
    elif any(k in text for k in ("شعر", "قصيدة", "مجلس", "أدب", "نسخ", "نستعليق", "حركات", "poem", "poetic", "majlis", "naskh")):
        key = "poetic_majlis_and_calligraphy"
    elif any(k in text for k in ("منتج", "إعلان", "إطلاق", "مراجعة", "تقني", "launch", "product", "commercial", "huashu", "ad")):
        key = "modern_commercial_launch"
    else:
        key = "viral_hook_reel"

    preset = dict(ARABIC_43_FONT_PAIRING_MATRIX[key])
    effective_school = school_obj or resolve_design_school(preset.get("design_school"))
    if school_obj is not None:
        school_pair = school_obj.get("arabic_font_pairing", {})
        preset["design_school"] = school_obj["id"]
        preset["school_recommended_headline"] = school_pair.get("headline", preset["headline_font"])
        preset["school_recommended_body"] = school_pair.get("body", preset["caption_font"])

    norm_vault = resolved_vault.rstrip("/\\").replace("\\", "/")
    vault_path = Path(resolved_vault)
    h_file = preset["headline_file"]
    c_file = preset["caption_file"]
    h_fb = preset.get("open_fallback_headline_file", h_file)
    c_fb = preset.get("open_fallback_caption_file", c_file)
    used_fallback = False
    if vault_path.is_dir():
        if not (vault_path / h_file).is_file() and (vault_path / h_fb).is_file():
            h_file = h_fb
            used_fallback = True
        if not (vault_path / c_file).is_file() and (vault_path / c_fb).is_file():
            c_file = c_fb
            used_fallback = True

    headline_abs = f"{norm_vault}/{h_file}"
    caption_abs = f"{norm_vault}/{c_file}"
    return {
        "selected_preset": key,
        "vault_dir": norm_vault,
        "fonts_css_path": f"{norm_vault}/fonts.css",
        "font_registry_path": f"{norm_vault}/font_registry.json",
        "vault_stats": {
            "total_fonts": 43,
            "open_ofl_fonts": 29,
            "local_optional_fonts": 14,
        },
        "pairing": preset,
        "open_fallback": {
            "used_fallback_on_disk": used_fallback,
            "headline_file": h_fb,
            "caption_file": c_fb,
            "headline_font": preset.get("open_fallback_headline_font", preset["headline_font"]),
            "caption_font": preset.get("open_fallback_caption_font", preset["caption_font"]),
        },
        "design_school": (
            {
                "id": effective_school["id"],
                "name_en": effective_school["name_en"],
                "name_ar": effective_school["name_ar"],
                "family": effective_school["family"],
                "palette_hints": effective_school["palette_hints"],
                "arabic_font_pairing": effective_school["arabic_font_pairing"],
            }
            if effective_school
            else None
        ),
        "ffmpeg_headline_fontfile": headline_abs.replace(":", "\\:"),
        "ffmpeg_caption_fontfile": caption_abs.replace(":", "\\:"),
        "canvas_rtl_rules": {
            "ctx_direction": "rtl",
            "highlight_word_gap_formula": "Math.round(fontSize * 0.27)",
            "preload_await": "await Promise.all([...document.fonts].map(f => f.load()))",
            "max_arabic_families_per_video": 2,
        },
    }


def plan_depth_composited_reel_or_mv(
    mode: str = "orbit_reel_3d",
    *,
    duration_s: float = 30.0,
    bpm: float = 120.0,
    card_count: int = 5,
) -> Dict[str, Any]:
    """Compile mathematical staging contracts for Depth Reels, Song2MV & Huashu Launch Films."""
    supported = {
        "orbit_reel_3d",
        "behind_the_person",
        "shape_shift_match_cut",
        "trial_reels_3x",
        "ranking_list_tier",
        "song2mv_code_mv",
        "huashu_launch_film",
    }
    norm_mode = str(mode).strip().lower()
    if norm_mode not in supported:
        raise ValueError(f"Unsupported mode '{mode}'. Choose from {sorted(supported)}.")
    if duration_s <= 0 or bpm <= 0:
        raise ValueError("duration_s and bpm must be positive.")

    beat_s = 60.0 / bpm
    plan: Dict[str, Any] = {
        "mode": norm_mode,
        "duration_s": round(duration_s, 3),
        "bpm": round(bpm, 2),
        "beat_interval_s": round(beat_s, 4),
    }

    if norm_mode == "orbit_reel_3d":
        cards = []
        for idx in range(max(3, card_count)):
            phase_rad = round((2.0 * math.pi * idx) / max(3, card_count), 4)
            cards.append(
                {
                    "card_index": idx,
                    "initial_phase_rad": phase_rad,
                    "z_depth_rule": "z < 0 renders in back_layer (behind speaker cutout); z >= 0 renders in front_layer (Y >= 820 chest band)",
                }
            )
        plan["orbit_3d_ring"] = {
            "radius_x_px": 410,
            "radius_z_px": 280,
            "tilt_deg": 11.5,
            "angular_speed_rad_per_s": round((2.0 * math.pi) / max(6.0, 8.0 * beat_s), 4),
            "layer_order": ["0_bg_plate", "1_orbit_back_z_neg", "2_speaker_birefnet_cutout", "3_orbit_front_z_pos", "4_captions"],
            "cards": cards,
        }
    elif norm_mode == "behind_the_person":
        plan["depth_title_stack"] = {
            "layer_order": ["0_bg_plate", "1_giant_arabic_hook_text", "2_speaker_birefnet_cutout", "3_foreground_word_captions"],
            "recommended_font": "TS Zunburk VF (900, 170-230px)",
            "title_y_band_px": [340, 760],
            "cutout_edge_contract": {"alpha_feather_px": 1.5, "spill_desat_px": 3},
        }
    elif norm_mode == "shape_shift_match_cut":
        plan["geometric_anchor_lock"] = {
            "anchor_center_px": [540, 560],
            "anchor_radius_px": 250,
            "cut_cadence_s": round(beat_s, 3),
            "speaker_zone_y_px": [1020, 1920],
        }
    elif norm_mode == "trial_reels_3x":
        plan["trial_variants"] = [
            {"variant": "A_bold_behind_head", "hook_style": "Giant TS Zunburk VF title behind cutout + hard 0.3s zoom punch"},
            {"variant": "B_split_visual_stage", "hook_style": "Upper 960px animated visual proof + lower 960px framed speaker"},
            {"variant": "C_editorial_karaoke", "hook_style": "Full-bleed 4K speaker + Lyon Arabic gold keyword karaoke pill"},
        ]
    elif norm_mode == "ranking_list_tier":
        plan["tier_board"] = {
            "tiers": ["S", "A", "B", "C", "F"],
            "board_box_px": [64, 240, 1016, 980],
            "speaker_box_px": [180, 1040, 900, 1920],
        }
    elif norm_mode == "song2mv_code_mv":
        plan["song2mv_pipeline"] = {
            "stages": [
                "1_ear_check_click_track_clips",
                "2_lyric_key_word_event_map",
                "3_concept_stills_and_character_turn_sheet",
                "4_gallery_1x1_and_touch_fit_tiles",
                "5_dual_render_16x9_and_9x16_objective_check",
            ],
            "top_failure_guards": {
                "framing_face_crop_pct": 54,
                "prop_clothing_continuity_pct": 46,
                "pose_hand_anatomy_pct": 44,
            },
        }
    else:  # huashu_launch_film
        plan["huashu_energy_curve"] = {
            "hook_window_s": [0.0, min(3.0, round(duration_s * 0.12, 2))],
            "burst_window_s": [min(3.0, round(duration_s * 0.12, 2)), round(duration_s * 0.48, 2)],
            "deliberate_stop_breath_s": [round(duration_s * 0.48, 2), round(duration_s * 0.56, 2)],
            "climax_peak_s": [round(duration_s * 0.56, 2), round(duration_s * 0.88, 2)],
            "resolved_landing_s": [round(duration_s * 0.88, 2), round(duration_s, 2)],
            "three_bar_tests": [
                "1_cover_the_logo_is_it_uniquely_this_product",
                "2_energy_per_second_has_hook_burst_stop_peak_landing",
                "3_zero_static_slide_stretches_every_beat_has_own_scale_and_move",
            ],
        }
    return plan


_PROP_STATE_CHANGE_PATTERNS: Tuple[str, ...] = (
    "turn off",
    "turns off",
    "switch off",
    "switches off",
    "extinguish",
    "smother",
    "clicks off",
    "flame off",
    "places lid",
    "place lid",
    "covers pan",
    "cover pan",
    "metal lid",
    "picks up",
    "pick up",
    "catches",
    "catch ",
    "grips",
    "grip ",
    "pours",
    "pour ",
    "يطفئ",
    "طف النار",
    "طفي النار",
    "تطفئ",
    "يغطي",
    "يغلق الغطاء",
    "غطاء",
    "يمسك",
    "يلتقط",
    "يصب",
)

_WORD_TOKEN_RE = re.compile(r"[\w\u0600-\u06FF]+", re.UNICODE)


def _count_spoken_words(text: str) -> int:
    """Count real spoken Arabic/Latin word tokens (ignoring pure punctuation)."""
    return len(_WORD_TOKEN_RE.findall(str(text or "")))


def audit_generative_shot_feasibility(
    duration_s: float,
    dialogue_turns: List[Dict[str, Any]],
    physical_actions: Optional[List[str]] = None,
    *,
    mode: str = "ingredients",
    max_wps: float = 2.0,
    max_actions_per_shot: int = 2,
) -> Dict[str, Any]:
    """Hard Pre-Flight Shot Feasibility & Prop-Physics Gate (`GATE 1B`).

    Prevents single-shot dialogue cramming, dropped clauses, floating props, unextinguished
    flames, and post-hoc audio splicing BEFORE spending a single Google Flow credit:
    1. Enforces `<= max_wps` (`2.0` words/sec default) inside every speaker's `[start_s, end_s]` window.
    2. Enforces `<= max_actions_per_shot` (`2` physical prop actions/shot default).
    3. Flags prop hand-grips and emitter state transitions (e.g. turning off a gas flame, gripping
       and placing a metal lid) unless locked by `0-credit` `Nano Banana 3` Start + End `frames`.
    4. Emits an explicit Arabic user warning + `Scenebuilder` multi-shot decomposition plan.
    """
    if duration_s <= 0:
        raise ValueError("duration_s must be positive.")
    norm_mode = str(mode or "ingredients").strip().lower()
    actions = [str(a).strip() for a in (physical_actions or []) if str(a).strip()]

    turn_reports: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []
    total_words = 0
    total_min_natural_s = 0.0

    for idx, turn in enumerate(dialogue_turns or [], start=1):
        speaker = str(turn.get("speaker") or f"Speaker {idx}").strip()
        text = str(turn.get("text") or "").strip()
        words = _count_spoken_words(text)
        start_s = float(turn.get("start_s", 0.0))
        end_s = float(turn.get("end_s", duration_s))
        window_s = max(0.5, round(end_s - start_s, 3))
        wps = round(words / window_s, 2) if words > 0 else 0.0
        min_natural_s = round((words / max_wps) + (0.4 if words > 0 else 0.0), 2)
        over_by_s = round(max(0.0, min_natural_s - window_s), 2)

        total_words += words
        total_min_natural_s += min_natural_s

        turn_ok = wps <= max_wps
        turn_reports.append(
            {
                "turn_index": idx,
                "speaker": speaker,
                "word_count": words,
                "window_s": window_s,
                "words_per_sec": wps,
                "max_allowed_wps": max_wps,
                "min_natural_duration_s": min_natural_s,
                "over_by_sec": over_by_s,
                "passed": turn_ok,
            }
        )
        if not turn_ok:
            violations.append(
                {
                    "code": "WPS_SPEAKING_WINDOW_OVERLOAD",
                    "speaker": speaker,
                    "message": (
                        f"{speaker} has {words} words inside a {window_s}s window ({wps} w/s > {max_wps} w/s max); "
                        f"needs at least {min_natural_s}s (+{over_by_s}s) to avoid dropped lines or tangled speech."
                    ),
                }
            )

    overall_wps = round(total_words / duration_s, 2)
    if overall_wps > max_wps and not any(v["code"] == "WPS_SPEAKING_WINDOW_OVERLOAD" for v in violations):
        violations.append(
            {
                "code": "SHOT_TOTAL_WPS_OVERLOAD",
                "message": (
                    f"Shot packs {total_words} spoken words into {duration_s}s ({overall_wps} w/s > {max_wps} w/s max)."
                ),
            }
        )

    if 6 <= total_words <= 9 and duration_s < 5.0:
        violations.append(
            {
                "code": "SHORT_CLIP_ARABIC_TAIL_CUTOFF_RISK",
                "message": (
                    f"Shot places {total_words} spoken words inside {duration_s}s (< 5.0s floor); "
                    "a 0.4-0.6s reaction/Foley lead-in clips the final word. Set duration >= 5.0s and start speech <= 0.2s."
                ),
            }
        )

    if len(actions) > max_actions_per_shot:
        violations.append(
            {
                "code": "PROP_ACTION_OVERLOAD",
                "message": (
                    f"Shot requests {len(actions)} sequential physical actions (> {max_actions_per_shot} max reliable per shot); "
                    "intermediate hand grips or state changes will be skipped or float."
                ),
            }
        )

    state_change_hits = [
        act
        for act in actions
        if any(pat in act.lower() for pat in _PROP_STATE_CHANGE_PATTERNS)
    ]
    requires_frames_lock = bool(state_change_hits) and (norm_mode != "frames" or len(actions) > max_actions_per_shot)
    if requires_frames_lock:
        violations.append(
            {
                "code": "PROP_PHYSICS_REQUIRES_NANO_BANANA_3_FRAMES",
                "matched_actions": state_change_hits,
                "message": (
                    "Physical prop grip / emitter state transition detected "
                    f"({', '.join(state_change_hits[:3])}) without an isolated <=2-action `frames` (Start -> End) lock. "
                    "Generate 0-credit Nano Banana 3 Start & End keyframes first to verify fingers grip the prop and "
                    "flames/lights change state, then animate via Google Flow `Frames (Start + End)`."
                ),
            }
        )

    recommended_total_s = max(
        int(math.ceil(duration_s)),
        5 if 6 <= total_words <= 9 else 0,
        int(math.ceil(total_min_natural_s + max(0, len(actions) - 1) * 1.0)),
    )
    recommended_shots = max(
        1 if not violations else 2,
        int(math.ceil(len(actions) / max(1, max_actions_per_shot))) if actions else 1,
        int(math.ceil(recommended_total_s / 8.0)) if requires_frames_lock else int(math.ceil(recommended_total_s / 15.0)),
    )

    is_valid = len(violations) == 0
    if is_valid:
        ar_warning = None
        strategy = "single_shot_ready"
    elif recommended_total_s <= 15 and len(actions) <= max_actions_per_shot and not requires_frames_lock:
        strategy = f"extend_single_shot_to_{recommended_total_s}s_with_user_approval"
        ar_warning = (
            f"⚠️ تنبيه مسبق قبل التوليد وصرف الرصيد (GATE 1B): النص يحتوي على {total_words} كلمة "
            f"تحتاج على الأقل {round(total_min_natural_s, 1)} ثانية لإلقاء طبيعي غير مُسرّع أو متشابك، بينما المدة الحالية {duration_s} ثانية فقط. "
            f"يُنصح بتمديد اللقطة إلى {recommended_total_s} ثانية أو تقليص جملة فرعية بموافقتك قبل بدء التوليد."
        )
    else:
        strategy = f"split_into_{recommended_shots}_scenebuilder_shots_with_nano_banana_3_start_end_frames"
        ar_warning = (
            f"⚠️ تنبيه مسبق إلزامي قبل التوليد وصرف الرصيد (GATE 1B): المشهد يجمع {total_words} كلمة حوارية "
            f"مع {len(actions)} حركات فيزيائية متتابعة داخل {duration_s} ثانية واحدة (الحد الموثوق: <= {max_wps} كلمة/ثانية و<= {max_actions_per_shot} حركتين لكل لقطة). "
            f"توليد هذا المشهد في لقطة واحدة سيؤدي إلى حذف جمل أو تشابك الكلمات أو عدم إطفاء النار/عدم إمساك الغطاء باليد. "
            f"الحل الاحترافي الموصى به قبل صرف أي رصيد: تقسيم المشهد في `Scenebuilder` إلى {recommended_shots} لقطات متتالية (إجمالي ~{recommended_total_s} ثانية) "
            f"مع توليد إطارات بداية ونهاية مجانية (`0 credits`) عبر `Nano Banana 3` لقفل إمساك اليد وإطفاء الشعلة 100% وتثبيت نفس الصوت من تبويب `Voices`."
        )

    return {
        "valid": is_valid,
        "gate": "GATE_1B_PRE_FLIGHT_FEASIBILITY",
        "verdict": "PASS_READY_TO_GENERATE" if is_valid else "BLOCK_WARN_USER_BEFORE_CREDITS",
        "must_warn_user_before_credits": not is_valid,
        "duration_s": duration_s,
        "mode": norm_mode,
        "total_words": total_words,
        "overall_wps": overall_wps,
        "action_count": len(actions),
        "state_change_actions": state_change_hits,
        "frames_drops_character_voice_profiles": bool(norm_mode == "frames" and total_words > 0),
        "frames_voice_lock_advisory": (
            "CRITICAL FLOW UI LAW (v9.6.0): Google Flow `Video -> Frames` (Start -> End) hides `@Characters` and `Voices`! "
            "Never put spoken dialogue inside a `Frames` shot in a multi-shot film (it causes sudden alien voice shifts and frozen-mouth desync). "
            "Keep `Frames` strictly as a tight 2.5-3.5s HANDS-ONLY silent Foley insert (knob click + lid clank), and keep ALL spoken lines in "
            "`Video -> Ingredients` (`All Media -> Add to prompt` + `@CharacterName` bound to its Voice Profile)."
            if (norm_mode == "frames" and total_words > 0)
            else None
        ),
        "turns": turn_reports,
        "violations": violations,
        "recommended_strategy": strategy,
        "recommended_total_duration_s": recommended_total_s,
        "recommended_scenebuilder_shots": recommended_shots,
        "arabic_user_warning": ar_warning,
        "zero_audio_frankenstein_law": (
            "STRICTLY FORBIDDEN: Never splice speech from a second take or apply atempo speed-warping "
            "over a visible speaking character's mouth, and never silently omit user dialogue lines."
        ),
        "post_gen_forensic_qa_checklist": [
            "1. Inspect full-resolution (720p/1080p) Start/Mid/End frames (never 320px thumbnails) + verify hand-prop grip & flame/emitter state via Gemini Robotics-ER 2.",
            "2. Listen to the entire audio track start-to-finish + run Gemini Transcribe 1 word-level dialect & entangled-syllable check.",
            "3. Run Gemini Decision 1 binary PASS/FAIL rubric check against every user prompt requirement before delivery.",
        ],
    }


def _normalize_phonetic_token(val: str) -> str:
    """Normalize a Latin/Arabic phonetic token for strict anti-flattery comparison."""
    cleaned = re.sub(r"\([^)]*\)", "", str(val or "")).strip().lower()
    cleaned = cleaned.replace("ː", ":").replace("'", "").replace("ˈ", "")
    return re.sub(r"[\s\-]+", "-", cleaned).strip("-")


def audit_forensic_dialect_and_visual_verdict(
    word_ledger: List[Dict[str, Any]],
    visual_checks: Optional[Dict[str, Any]] = None,
    *,
    max_scale_drift_pct: float = 8.0,
) -> Dict[str, Any]:
    """Zero-Flattery Post-Generation Phonetic, Vocal-Timbre, Anatomy & Acting Logic Verdict Gate (`v9.6.0`).

    Eliminates sunk-cost rationalization ('9.8/10 minor nuance') AND isolated-frame blindness by enforcing:
    1. Binary word-by-word spoken-vs-expected dialect phonetic diff.
    2. Cross-shot `@Character` vocal-timbre consistency (blocking un-anchored `Frames` alien voice shifts!).
    3. Active lip-sync verification (blocking frozen closed-smile mouths under disembodied dialogue!).
    4. Full-frame anatomical limb integrity (blocking phantom 3rd arms entering from frame edges!).
    5. 180-degree eye-line, dramatic urgency & cause-effect chronology (blocking 4th-wall vlogger stares
       in front of active hazards, or speaking 'turn off the fire' after the fire already vanished!).
    6. Mandatory end-to-end playback of the assembled `.mp4` (never passing QA from 4 static stills alone!).
    """
    vis = dict(visual_checks or {})
    defects: List[Dict[str, Any]] = []
    word_results: List[Dict[str, Any]] = []
    catastrophic_performance_failure = False

    for idx, entry in enumerate(word_ledger or [], start=1):
        target = str(entry.get("target_word") or f"word_{idx}").strip()
        exp_raw = str(entry.get("expected_phonetics") or "").strip()
        heard_raw = str(entry.get("heard_phonetics") or "").strip()
        exp_norm = _normalize_phonetic_token(exp_raw)
        heard_norm = _normalize_phonetic_token(heard_raw)

        word_ok = bool(exp_norm and heard_norm and exp_norm == heard_norm)
        defect_code: Optional[str] = None

        if not heard_norm or "dropped" in heard_norm or "missing" in heard_norm:
            word_ok = False
            defect_code = "PHONETIC_DROPPED_OR_CUTOFF_WORD"
        elif not word_ok:
            has_fusha_case = bool(re.search(r"(?:(?:-ti|-tu|-ta|ti|tu)(?:\s*\(|$)|[ةت][ُِ])", heard_raw.lower()))
            exp_fusha_case = bool(re.search(r"(?:(?:-ti|-tu|-ta|ti|tu)(?:\s*\(|$))", exp_raw.lower()))
            has_extra_al = any(tok in heard_norm for tok in ("bil-", "bal-")) or ("بالت" in heard_raw) or ("ال" in heard_raw)
            exp_has_al = any(tok in exp_norm for tok in ("bil-", "bal-")) or target.startswith("ال")
            unexpected_al = has_extra_al and not exp_has_al
            syllable_jump = abs(len(heard_norm.split("-")) - len(exp_norm.split("-"))) >= 1 and len(heard_norm) >= len(exp_norm) + 2
            gem_clusters = ("gg", "ff", "tt", "bb", "yy", "ww", "ss", "mm", "nn")
            exp_compact = exp_norm.replace("-", "")
            heard_compact = heard_norm.replace("-", "")
            has_gemination = any(dbl in exp_compact for dbl in gem_clusters)
            lost_gemination = any(dbl in exp_compact and dbl not in heard_compact for dbl in gem_clusters)
            shadda_shortened = lost_gemination or ("-" in exp_norm and len(exp_norm) > len(heard_norm)) or ("ّ" in target and not has_gemination)
            exp_init_a = bool(re.match(r"^[wtrkgsfghmnbd]+a", exp_norm))
            has_prosthetic_aw = heard_norm.startswith(("aw-", "awq", "awg"))
            heard_passive_u = bool(re.match(r"^[wtrkgsfghmnbd]+u", heard_norm))
            stem_vowel_passive_shift = has_prosthetic_aw or (exp_init_a and heard_passive_u and not lost_gemination)

            if has_fusha_case and not exp_fusha_case:
                defect_code = "PHONETIC_FUSHA_TAA_MARBUTA_CASE_ENDING"
            elif unexpected_al or syllable_jump:
                defect_code = "PHONETIC_HALLUCINATED_ARTICLE_OR_SYLLABLE"
            elif stem_vowel_passive_shift:
                defect_code = "PHONETIC_INITIAL_STEM_VOWEL_PASSIVE_OR_HAMZA_SHIFT"
            elif shadda_shortened:
                defect_code = "PHONETIC_LOST_SHADDA_OR_VOWEL_STEM"
            else:
                defect_code = "PHONETIC_ARTICULATION_MISMATCH"

        word_results.append(
            {
                "index": idx,
                "target_word": target,
                "expected_phonetics": exp_raw,
                "heard_phonetics": heard_raw,
                "passed": word_ok,
                "defect_code": defect_code,
            }
        )
        if not word_ok and defect_code:
            defects.append(
                {
                    "code": defect_code,
                    "target_word": target,
                    "message": (
                        f"Word '{target}' expected '{exp_raw}' but audio articulated '{heard_raw}'. "
                        "Do NOT rationalize as a minor nuance; fix spelling/shadda/taa-marbuta and re-synthesize."
                    ),
                }
            )

    if vis.get("emitter_extinguished_at_contact") is False or int(vis.get("residual_flame_frames_after_cover", 0) or 0) > 0:
        rem_f = int(vis.get("residual_flame_frames_after_cover", 1) or 1)
        defects.append(
            {
                "code": "VISUAL_RESIDUAL_EMITTER_AFTER_COVER",
                "message": (
                    f"Flame/emitter stayed lit for {rem_f} frame(s) after knob/lid action. "
                    "Split knob-off into an OTS/CU Cut-on-Action shot or enforce dark burner before lid contact."
                ),
            }
        )
    if vis.get("hand_prop_grip_locked") is False:
        defects.append(
            {
                "code": "VISUAL_FLOATING_OR_DETACHED_PROP",
                "message": "Prop floated or detached from character fingers; lock via Nano Banana 3 Start->End Frames or CU hand shot.",
            }
        )
    scale_drift = float(vis.get("character_scale_drift_pct", 0.0) or 0.0)
    if scale_drift > max_scale_drift_pct:
        defects.append(
            {
                "code": "VISUAL_CHARACTER_SCALE_DRIFT",
                "message": f"Character height/scale drifted by {scale_drift:.1f}% (> {max_scale_drift_pct:.1f}% max) across keyframes/cuts.",
            }
        )
    if bool(vis.get("in_frame_gibberish_text", False)):
        defects.append(
            {
                "code": "VISUAL_IN_FRAME_GIBBERISH_TEXT",
                "message": "Hallucinated pseudo-text/badge lettering detected in background; clean plate in Nano Banana 3 or Inpaint before animating.",
            }
        )

    if vis.get("slow_065x_phoneme_microscope_verified") is False:
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "QA_SLOW_065X_PHONEME_MICROSCOPE_SKIPPED",
                "message": (
                    "Dialect speech was audited only at 1.0x sentence speed without 0.65x isolated word-slice inspection "
                    "(which masks passive Damma shifts like wu-gif/tuff vs wag-gif/taff). Slice and audit at atempo=0.65."
                ),
            }
        )

    # v9.6.0 Full-Video Vocal Continuity, Anatomy & Dramatic Acting Logic Locks
    if vis.get("voice_identity_consistent_across_shots") is False or bool(vis.get("dialogue_spoken_in_frames_mode", False)):
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "AUDIO_VOICE_IDENTITY_DRIFT_ACROSS_SHOTS",
                "message": (
                    "Character voice timbre changed across cuts (e.g. mixing `Video -> Frames` un-anchored voices with "
                    "`@Character` Voice Profiles). Route ALL spoken dialogue via `All Media -> Add to prompt` (`Ingredients`) "
                    "with `@CharacterName` attached, and keep `Frames (Start->End)` strictly for silent Foley mechanism inserts."
                ),
            }
        )
    if vis.get("lip_sync_active_on_visible_speaker") is False:
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "VISUAL_FROZEN_MOUTH_OR_LIP_DESYNC",
                "message": (
                    "Visible speaking character has a frozen mouth / static smile while disembodied dialogue plays. "
                    "Re-generate in `Ingredients` with `@CharacterName` + close/medium framing or cut to a hands-only Foley insert."
                ),
            }
        )
    if vis.get("anatomical_limb_integrity_all_frames") is False or int(vis.get("phantom_limbs_count", 0) or 0) > 0:
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "VISUAL_PHANTOM_LIMB_OR_ANATOMY_HALLUCINATION",
                "message": (
                    "Phantom extra arm/hand or anatomical morphing detected across clip frames (check first/last 1.0s of every cut!). "
                    "Assign explicit tasks to both left and right hands in the prompt or trim/Inpaint the defective frames."
                ),
            }
        )
    if vis.get("eyeline_and_180_axis_preserved") is False or bool(vis.get("unintended_fourth_wall_stare", False)):
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "DIRECTORIAL_BROKEN_EYELINE_OR_180_AXIS",
                "message": (
                    "Broken dramatic staging / 180-degree eye-line violation (e.g. character turning back on an active hazard "
                    "to stare casually into the camera lens like a presenter instead of maintaining eye contact with scene partner)."
                ),
            }
        )
    if vis.get("action_dialogue_chronology_matched") is False:
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "DIRECTORIAL_CAUSE_EFFECT_CHRONOLOGY_BROKEN",
                "message": (
                    "Physical state change happened out of logical order with dialogue (e.g. fire already out before character says "
                    "'turn off the fire'). Synchronize physical hand action directly with or immediately upon the spoken command."
                ),
            }
        )
    if vis.get("full_mp4_watched_end_to_end") is False:
        catastrophic_performance_failure = True
        defects.append(
            {
                "code": "QA_FULL_VIDEO_PLAYBACK_SKIPPED",
                "message": "QA inspected static stills/WAVs without watching the assembled `.mp4` end-to-end; watch full `.mp4` before scoring.",
            }
        )

    is_valid = len(defects) == 0
    raw_score = 10.0 - (len(defects) * 1.6)
    max_fail_cap = 3.5 if catastrophic_performance_failure else 5.5
    score_10 = round(max(1.0, min(max_fail_cap, raw_score) if not is_valid else 10.0), 2)

    return {
        "valid": is_valid,
        "gate": "FORENSIC_ZERO_FLATTERY_VERDICT",
        "verdict": "PASS_VERIFIED_FOR_DELIVERY" if is_valid else "FAIL_BLOCK_DELIVERY_AND_UPSCALE",
        "score_out_of_10": score_10,
        "defect_count": len(defects),
        "defects": defects,
        "word_audit": word_results,
        "anti_flattery_mandate": (
            "ZERO SUGARCOATING (v9.6.0): Any Fusha case ending (-ti/-tu), hallucinated article (بالتطفيه), "
            "lost shadda, cross-shot voice timbre drift, phantom 3rd limb, frozen mouth, broken 180° eyeline/4th-wall stare, "
            "or reversed cause-effect chronology caps score <= 3.5-5.5 and hard-blocks delivery."
        ),
    }


_MAQAM_PROFILES: Dict[str, Dict[str, str]] = {
    "saba": {
        "name": "Maqam Saba",
        "mood": "Deeply poignant, yearning microtonal phrasing",
        "instruments": "Solo Ney flute, warm cello drone, subtle oud tremolo, restrained frame drum",
    },
    "lami": {
        "name": "Maqam Lami",
        "mood": "Solemn Mesopotamian/Gulf dignity, heartfelt nostalgia",
        "instruments": "Expressive oud solo, low orchestral strings, soft qanun harmonics",
    },
    "nahawand": {
        "name": "Maqam Nahawand",
        "mood": "Cinematic minor-key warmth, narrative storytelling arc from tension to relief",
        "instruments": "Warm pizzicato & arco strings, gentle Gulf oud arpeggios, soft brush percussion",
    },
    "hijaz": {
        "name": "Maqam Hijaz",
        "mood": "Dramatic iconic Arabian tension and awe",
        "instruments": "Oud lead, cinematic sub-bass pulse, crisp riq/frame drum accents",
    },
    "bayati": {
        "name": "Maqam Bayati",
        "mood": "Authentic warm folk & family hospitality",
        "instruments": "Acoustic oud, ney breath accents, gentle Gulf mirwas rhythm",
    },
    "rast": {
        "name": "Maqam Rast",
        "mood": "Regal, proud, uplifting resolution",
        "instruments": "Full Arabic takht strings, qanun, oud, dignified percussion",
    },
}


def build_multi_angle_and_storyboard_plan(
    project_title: str,
    characters: List[Dict[str, str]],
    *,
    location_handle: str = "@MainLocation",
    prop_handles: Optional[List[str]] = None,
    total_duration_s: int = 16,
    maqam: str = "Nahawand",
    dialect: str = "Gulf Arabic",
) -> Dict[str, Any]:
    """Compile a Google Flow Storyboard Studio + @Character Voice-Profile + Multi-Angle Camera Blueprint (`v9.5.0`).

    Integrates:
    1. `Characters` (`/character` -> `Add from project` + `Select a voice` + `Customize performance` -> `@CharacterName`).
    2. `Storyboard Studio` (`/tools` -> `Script` -> `Assets` -> `Storyboard` JSON structure).
    3. `Multi-Angle Camera System` (`Video -> Ingredients`: attach `@MasterVideo` + `@CharacterName` + `@LocationName`
       across `Wide Establishing -> Medium Tension -> Over-the-Shoulder (OTS) Solution -> Close-Up (CU) Relief`).
    4. `Scenebuilder` `Cut on Action` (`1.5s–4s` tight trims), `Master Audio Bed` (muting cutaway ambience),
       `Save frame` continuity, and live-verified Dec-2026 credit truths (`1 cr/s` 360p conversational edit).
    5. `Audio & Maqam Engineering` (`[Voice Tone & Delivery] + [Accent/Language] + [Exact Spoken Dialogue] + [Acoustic Environment]`).
    """
    if not project_title or not str(project_title).strip():
        raise ValueError("project_title must be non-empty.")
    loc = location_handle if str(location_handle).startswith("@") else f"@{location_handle}"
    props = [p if str(p).startswith("@") else f"@{p}" for p in (prop_handles or ["@HeroProp"])]
    chars = list(
        characters
        or [{"handle": "@LeadCharacter", "voice_profile": "Alnilam (Warm Gulf Arabic)", "visual_lock": "Locked lead character"}]
    )
    primary_char = chars[0]["handle"]
    secondary_char = chars[1]["handle"] if len(chars) > 1 else primary_char

    dur = max(8, int(total_duration_s))
    d1 = max(2, round(dur * 0.22))
    d2 = max(2, round(dur * 0.22))
    d3 = max(3, round(dur * 0.28))
    d4 = max(3, dur - d1 - d2 - d3)

    maq_meta = _MAQAM_PROFILES.get(str(maqam).strip().lower(), _MAQAM_PROFILES["nahawand"])

    multi_angle_shots = [
        {
            "shot_number": 1,
            "duration_s": d1,
            "angle": "Wide Shot (Establishing)",
            "flow_mode": "Video -> Ingredients (@Character + @Location + Nano Banana 3 Establishing Plate)",
            "prompt": (
                f"Wide-angle full body shot inside {loc} showing {secondary_char} with {props[0]}, preserving exact "
                "outfit, furniture, and natural warm indoor lighting. Establish Master Ambient Bed. Full-bleed borderless frame."
            ),
            "scenebuilder_rule": "Keep Master Ambient Bed active; cut mid-action as hand initiates movement.",
        },
        {
            "shot_number": 2,
            "duration_s": d2,
            "angle": "Medium Two-Shot (Tension & Interception)",
            "flow_mode": "Video -> Ingredients (Attach @MasterVideo + @Characters with bound Voice Profiles)",
            "prompt": (
                f"Medium shot matching exact lighting, color grading, and optical depth from @MasterVideo inside {loc}: "
                f"{primary_char} intercepts {props[-1]} from {secondary_char} with natural conversational {dialect} lip-sync "
                "and warm indoor room acoustics. Full-bleed borderless frame."
            ),
            "scenebuilder_rule": "Cut on Action as character turns toward mechanism/stove; mute secondary room noise if clashing.",
        },
        {
            "shot_number": 3,
            "duration_s": d3,
            "angle": "Over-the-Shoulder / Tight Mechanism Shot (OTS Solution Reveal)",
            "flow_mode": "Video -> Frames (Nano Banana 3 Start->End Physics Lock) or Ingredients (@MasterVideo + @Prop)",
            "prompt": (
                f"Over-the-shoulder camera angle from behind {primary_char} inside {loc} focusing cleanly on {props[0]} "
                f"and {props[1] if len(props) > 1 else props[0]}: hand turns mechanism 100% off first, then places cover "
                "flush with crisp metallic Foley, maintaining identical environment and colors. Full-bleed borderless frame."
            ),
            "scenebuilder_rule": "Isolating the mechanism in OTS/CU eliminates awkward full-body shuffling and guarantees 100% dark emitter state.",
        },
        {
            "shot_number": 4,
            "duration_s": d4,
            "angle": "Close-Up (CU Emotional Relief & Resolution)",
            "flow_mode": "Video -> Ingredients (Attach @MasterVideo + @Characters with bound Voice Profiles)",
            "prompt": (
                f"Close-up shot of {secondary_char} and {primary_char}'s faces from @MasterVideo inside {loc}, focusing on "
                "amazed emotional relief and warm smile, shallow depth of field, keeping exact same lighting and background. "
                "Full-bleed borderless frame."
            ),
            "scenebuilder_rule": "Hold steady 1.0s after final dialogue syllable for clean musical resolution.",
        },
    ]

    return {
        "project_title": str(project_title).strip(),
        "total_duration_s": dur,
        "live_verified_billing": {
            "nano_banana_3_keyframes_credits": 0,
            "character_sheet_from_project_upload_credits": 0,
            "omni_1_2_flash_360p_credits_per_sec": 1,
            "conversational_edit_360p_credits_per_sec": 1,
            "upscale_720p_standard_credits": 2,
            "upscale_720p_ultra_observed_credits": 0,
            "billing_warning": "Live Flow `/edit/<clip-id>` conversational edits bill 1 credit/sec at 360p (NOT 0 credits)!",
        },
        "character_voice_anchors": [
            {
                "handle": c["handle"],
                "voice_profile": c.get("voice_profile", "Alnilam"),
                "visual_lock": c.get("visual_lock", ""),
                "flow_setup": (
                    "Left Sidebar -> Characters -> Add from project (0 cr) -> Select a voice -> "
                    "Sample dialogue Preview + Customize performance -> Add to character. Invoke via @Handle in Video -> Ingredients."
                ),
            }
            for c in chars
        ],
        "storyboard_studio_json": {
            "tool_path": "Left Sidebar -> Tools -> Prompting -> Storyboard Studio",
            "style_preset": "3D Animation",
            "location": loc,
            "props": props,
            "characters": chars,
            "rule": "Keep permanent visual traits inside Character/Location cards; keep animation prompts strictly focused on action, expression, dialogue, and camera angle.",
        },
        "multi_angle_shots": multi_angle_shots,
        "audio_and_maqam_direction": {
            "dialogue_prompt_formula": "[Voice Tone & Delivery] + [Accent/Language + G2P Brackets] + [Exact Spoken Dialogue in Quotes] + [Acoustic Environment]",
            "maqam": maq_meta["name"],
            "music_prompt": (
                f"Instrumental score in Arabic {maq_meta['name']} ({maq_meta['mood']}), 68-76 BPM, featuring "
                f"{maq_meta['instruments']}. Spacious 800Hz-3.5kHz vocal pocket for clear {dialect} dialogue, "
                f"gradual resolution over the final 3 seconds ({dur}s total)."
            ),
            "master_audio_bed_rule": "Keep primary ambient room tone from Shot 1 Master Bed; mute conflicting ambient hiss on cutaway clips in Scenebuilder.",
        },
    }


FLOW_COMPOUND_CAMERA_MOVES: Dict[str, str] = {
    "dolly_zoom_zolly": (
        "Dramatic dolly zoom counter-zoom effect on the character's face, background subtly stretching in perspective "
        "while the subject remains anchored in frame to convey sudden psychological shock"
    ),
    "rack_focus": (
        "Shallow depth of field starting razor-sharp on the foreground hazard, executing a smooth rack focus pull "
        "onto the character's urgent eyes in the midground"
    ),
    "whip_pan": (
        "Dynamic fast whip pan with natural directional motion blur snapping cleanly onto the reacting listener"
    ),
    "dutch_angle": (
        "Subtle canted Dutch tilt framing conveying immediate danger and urgency while pushing gently forward"
    ),
    "snorricam": (
        "Body-locked chest-mount perspective keeping the panicked face centered while the surrounding room shifts dynamically"
    ),
    "claustrophobic_push": (
        "Relentless, smooth slow dolly-in toward the character's eyes as surrounding walls visually close in with rising tension"
    ),
    "disorienting_roll": (
        "Gentle clockwise optical roll while drifting slightly backward to convey stunned disbelief"
    ),
    "voyeuristic_framing": (
        "Framed past a softly blurred foreground doorway edge with a slow, steady lateral slider glide right"
    ),
    "foreground_wipe": (
        "Smooth lateral tracking glide passing behind a dark foreground pillar that wipes seamlessly into the next angle"
    ),
    "speed_ramp": (
        "Fast push-in toward the critical prop interaction ramping smoothly into crisp slow-motion at the exact moment of contact"
    ),
    "ots_180_axis": (
        "Over-the-shoulder medium close-up from behind Character A on screen-right looking down-left toward Character B on screen-left, "
        "strictly preserving the 180-degree conversation axis and background geography"
    ),
    "reverse_ots_180_axis": (
        "Reverse over-the-shoulder angle from behind Character B on screen-left looking up-right toward Character A on screen-right, "
        "strictly preserving the 180-degree eye-line axis and identical motivated lighting direction"
    ),
    "three_layer_parallax_slider": (
        "Smooth Steadicam lateral slider glide with three distinct depth planes: softly blurred foreground counter edge passing swiftly, "
        "razor-sharp midground subject, and warm distant cabinetry shifting slowly in the background"
    ),
    "silhouette_to_reveal": (
        "Slow 90-degree smooth orbital arc starting from a warm backlit silhouette and revealing the character's expressive face in key light"
    ),
}

FLOW_OPTICAL_PROFILES_BORDERLESS: Dict[str, str] = {
    "drama_anamorphic_warm": (
        "Cinema prime optics with creamy oval background bokeh, subtle horizontal warm amber bloom, rich skin/fur micro-contrast, "
        "natural motion cadence, full-bleed borderless frame filling 100% of the canvas edge-to-edge"
    ),
    "crisp_action_macro": (
        "Ultra-crisp high-speed cinema optics with sharp particle and fluid clarity, zero unwanted blur on hands and props, "
        "high dynamic range, full-bleed borderless frame filling 100% of the canvas edge-to-edge"
    ),
    "shallow_portrait_isolation": (
        "Intimate portrait optics with ultra-shallow depth of field isolating the eyes in crystal focus against a softly melted background, "
        "full-bleed borderless frame filling 100% of the canvas edge-to-edge"
    ),
    "deep_spatial_establishing": (
        "Wide spatial cinema optics with deep environmental clarity keeping foreground props and background architecture crisp, "
        "full-bleed borderless frame filling 100% of the canvas edge-to-edge"
    ),
}

FLOW_POWER_USER_AGENT_FIXES: Dict[str, str] = {
    "inpaint_motion_mask": "Keep completely static and locked in place, zero morphing, maintain exact surface texture and lighting.",
    "inpaint_badge_cleanup": "Clean unbranded brushed surface texture matching surrounding material and warm lighting, zero lettering.",
    "emergency_glassy_eyes_fix": "Add natural micro-saccades to the eyes, realistic wet cornea reflections of the key light, and subtle blinking every 4 seconds.",
    "emergency_sliding_feet_fix": "Ground the character's feet firmly onto the floor with clear weight transfer and realistic contact shadows.",
    "emergency_head_turn_lock": "Lock facial bone structure and identity strictly to the starting frame during the head turn; preserve exact nose, muzzle, and proportions.",
    "agent_reframe_dolly_in": "Keep the exact same character performance, voice, lighting, and environment, but replace the static camera with a slow, smooth Steadicam dolly-in.",
    "agent_color_match": "Match the color grading, shadow density, and highlight warmth of this shot strictly to the reference Master Shot.",
}


def compile_flow_director_blueprint(
    project_title: str,
    characters: List[Dict[str, str]],
    shots_spec: Optional[List[Dict[str, Any]]] = None,
    *,
    location_lock: str = "Sunlit artisan horology workshop: precision brass mechanism & calibration bench anchored on screen-left, warm oak drafting counter anchored on screen-right",
    lighting_lock: str = "Motivated warm directional key light from screen-left skylight + soft overhead workshop fill light with cool subtle rim separation",
    aspect_ratio: str = "9:16",
    camera_profile: str = "drama_anamorphic_warm",
    dialect: str = "Gulf Arabic",
    is_cohesive_story: bool = True,
) -> Dict[str, Any]:
    """Compile a Master Google Flow Directorial JSON Blueprint (`v9.8.0`).

    Synthesizes:
    1. Storyboard Studio (`Tools -> Storyboard Studio -> Script -> Assets Autofill -> Storyboard Autofill -> Save Story`)
       + `All Media -> Add to prompt` + `@CharacterName` Voice-Lock Rule (100% prohibiting dialogue inside `Frames` mode!).
    2. Production Bible (`Character DNA Seeds` + `Location Spatial Geography Lock` + `180-Degree Axis Rule`).
    3. Compound Camera Moves, Time-Coded Choreography (`[0s-3s] / [3s-6s]`), 3-Layer Parallax, and Optical Physics
       automatically translated into HUD-safe borderless Flow prompts (zero burned lens numbers or film borders!).
    4. Performance & Anatomy Locks (explicit eye-contact target preventing 4th-wall vlogger stares, micro-expressions,
       explicit 2-hand task assignment preventing phantom 3rd limbs, and strict cause-and-effect action chronology).
    5. Simulation Physics (emitter lighting, liquid viscosity, heavy fabric gravity), 3-Layer Audio (`Room Tone + Foley + Score`
       with `1.5s J-Cut` audio leads), and Power-User Inpaint / Emergency Agent Fix commands.
    """
    if not project_title or not str(project_title).strip():
        raise ValueError("project_title must be non-empty.")

    optics_desc = FLOW_OPTICAL_PROFILES_BORDERLESS.get(
        camera_profile, FLOW_OPTICAL_PROFILES_BORDERLESS["drama_anamorphic_warm"]
    )
    cast = list(
        characters
        or [
            {
                "handle": "@LeadMentor",
                "voice_profile": "Alnilam",
                "dna_seed": "Seasoned master craftsman in tailored dark navy workshop coat over crisp linen shirt, silver precision loupe on collar",
            },
            {
                "handle": "@JuniorApprentice",
                "voice_profile": "Puck",
                "dna_seed": "Focused young apprentice in olive canvas work jacket and rolled sleeves inside the artisan studio",
            },
        ]
    )
    c_mentor = cast[0]["handle"]
    c_apprentice = cast[1]["handle"] if len(cast) > 1 else cast[0]["handle"]

    default_shots: List[Dict[str, Any]] = [
        {
            "shot_id": "01_Hook_Tension_Master",
            "duration_s": 5,
            "flow_execution_mode": f"All Media -> Add to prompt (Video -> Ingredients) + {c_apprentice} ONLY",
            "spoken_dialogue_allowed": True,
            "active_speaker": c_apprentice,
            "camera_move_key": "claustrophobic_push",
            "time_coded_choreography": [
                {"window": "0s-2s", "camera": "Medium-wide 3/4 workshop shot (calibration bench screen-left, apprentice center-left); slow urgent dolly-in"},
                {"window": "2s-4s", "camera": "Subtle rack focus from spinning brass pressure gauge on screen-left to apprentice's alert eyes and hands holding cooling flask"},
            ],
            "eyeline_and_180_axis": f"{c_apprentice} watches the over-spinning brass mechanism on screen-left, then glances urgently up-right calling for {c_mentor} (ZERO camera-lens stare).",
            "two_hand_anatomy_lock": f"Both of {c_apprentice}'s hands hold the single glass flask steadily at chest level; strict two-arm anatomy.",
            "simulation_physics": "Warm amber indicator glow from left workbench reflecting subtly on glass flask; liquid inside swirling with realistic fluid viscosity.",
            "dialogue_ar": "أستاذ! الضغط ارتفع فجأة، أصبّ سائل التبريد الحين؟",
            "audio_3_layers": {
                "room_tone": "Warm indoor workshop room tone",
                "foley_sfx": "Rapid mechanical gear whirr and subtle glass resonance",
                "score_and_j_cut": "Tense low pizzicato pulse; Cut-on-Action at 3.4s BEFORE hand tilts flask",
            },
        },
        {
            "shot_id": "02_OTS_Intercept_180Axis",
            "duration_s": 9,
            "flow_execution_mode": f"All Media -> Add to prompt (Video -> Ingredients) + @MasterVideo + {c_mentor} ONLY",
            "spoken_dialogue_allowed": True,
            "active_speaker": c_mentor,
            "camera_move_key": "ots_180_axis",
            "time_coded_choreography": [
                {"window": "0s-3s", "camera": "Medium two-shot keeping workbench on far screen-left; smooth Steadicam lateral glide right with 3-layer parallax"},
                {"window": "3s-9s", "camera": "Gentle push-in onto Over-the-Shoulder 180-degree angle looking past Apprentice's shoulder (lower-left foreground) up at Mentor's calm authoritative face (screen-right)"},
            ],
            "eyeline_and_180_axis": (
                f"{c_mentor} (screen-right) looks DIRECTLY DOWN-LEFT into {c_apprentice}'s eyes (lower-left) with calm focus, "
                "glancing briefly toward the left bench — NEVER turning to address the camera lens."
            ),
            "two_hand_anatomy_lock": (
                f"{c_mentor}'s right hand gently takes the glass flask from {c_apprentice} and sets it on the right oak counter at 0.8s, "
                "while his left hand gestures calmly palm-out toward the bench. Strict 2-arm anatomy per character; ZERO disembodied 3rd arms."
            ),
            "simulation_physics": "Tailored navy wool coat drapes with realistic fabric weight; warm directional light models facial contours cleanly.",
            "dialogue_ar": "انتبه! السائل البارد يكسر المعدن الساخن فوراً. افصل الصمّام أول، وثبّت الغطا المعدني بهدوء.",
            "audio_3_layers": {
                "room_tone": "Continuous Master Workshop Room Tone",
                "foley_sfx": "Crisp glass flask set-down click on oak counter at 0.6s BEFORE first word, subtle coat fabric rustle",
                "score_and_j_cut": "1.0s J-Cut metallic latch-reach Foley leading into Shot 03",
            },
        },
        {
            "shot_id": "03_Mentor_Command_LeadIn",
            "duration_s": 5,
            "flow_execution_mode": f"All Media -> Add to prompt (Video -> Ingredients) + @MasterVideo + {c_mentor} ONLY",
            "spoken_dialogue_allowed": True,
            "active_speaker": c_mentor,
            "camera_move_key": "three_layer_parallax_slider",
            "time_coded_choreography": [
                {"window": "0s-4s", "camera": "Medium profile/3-4 action shot as Mentor steps to the screen-left bench, camera gliding smoothly left in Steadicam lock"},
            ],
            "eyeline_and_180_axis": f"{c_mentor}'s eyes lock onto the front release valve and protective dome on screen-left as {c_apprentice} watches attentively from lower-right.",
            "two_hand_anatomy_lock": f"{c_mentor}'s left hand reaches onto the front brass valve knob while his right hand lifts the brushed steel cover by its top handle.",
            "simulation_physics": "Spinning mechanism still active until the exact cut-on-action into the macro mechanism insert.",
            "dialogue_ar": "رتّب الخطوه بهدوء... افصل المفتاح وثبّت الغطا.",
            "audio_3_layers": {
                "room_tone": "Continuous Master Workshop Room Tone, dry close-mic vocal clarity",
                "foley_sfx": "Firm step on wooden floor, fingers gripping brushed steel handle",
                "score_and_j_cut": "L-Cut Mentor's final word or crisp Foley cut-on-action directly into Shot 04 macro insert",
            },
        },
        {
            "shot_id": "04_Macro_Mechanism_Silent_Frames_Lock",
            "duration_s": 3,
            "flow_execution_mode": "Video -> Frames (Nano Banana 3 2K Start -> End Physics Lock — HANDS-ONLY SILENT FOLEY INSERT, ZERO SPOKEN DIALOGUE!)",
            "spoken_dialogue_allowed": False,
            "active_speaker": None,
            "camera_move_key": "rack_focus",
            "time_coded_choreography": [
                {"window": "0s-1.2s", "camera": "Tight macro close-up on front brass valve: Mentor's left hand twists valve knob to OFF; amber indicator extinguishes 100%"},
                {"window": "1.2s-3.0s", "camera": "Smooth tilt-up rack focus to cylinder housing as Mentor's right hand lowers the brushed steel cover flush onto the rim"},
            ],
            "eyeline_and_180_axis": "Tight hands-and-mechanism framing (no faces visible -> 100% immune to `Frames` mode voice-drift and frozen-mouth desync!).",
            "two_hand_anatomy_lock": "Left hand fingers firmly turn front brass knob; right hand fingers wrap cleanly around top steel handle. Zero floating prop.",
            "simulation_physics": "Amber indicator extinguishes at 1.0s; steel cover seats flush onto rim with a faint wisp of steam; 0 residual emitter frames.",
            "dialogue_ar": "",
            "audio_3_layers": {
                "room_tone": "Continuous Master Workshop Room Tone (mute raw `Frames` vocal hiss)",
                "foley_sfx": "Sharp mechanical valve click OFF -> gear whirr stops -> solid metallic cover clank sealing rim",
                "score_and_j_cut": "Sudden dramatic silence drop as cover seals, leading into warm Nahawand oud resolution in Shot 05",
            },
        },
        {
            "shot_id": "05_CU_Relief_Payoff",
            "duration_s": 4,
            "flow_execution_mode": f"All Media -> Add to prompt (Video -> Ingredients) + @MasterVideo + {c_apprentice} ONLY",
            "spoken_dialogue_allowed": True,
            "active_speaker": c_apprentice,
            "camera_move_key": "reverse_ots_180_axis",
            "time_coded_choreography": [
                {"window": "0s-4s", "camera": f"Intimate reverse medium close-up past sealed steel cover on lower-left toward {c_apprentice} looking up-right in relief at {c_mentor} nodding warmly"},
            ],
            "eyeline_and_180_axis": f"{c_apprentice} glances at the sealed housing (screen-left) then looks UP-RIGHT at {c_mentor} with relieved eyes and natural blinking.",
            "two_hand_anatomy_lock": f"{c_apprentice}'s hands relax naturally at his sides as his shoulders drop in relief; flask rests untouched on right oak counter.",
            "simulation_physics": "Calm warm daylight across studio (zero warning glow remaining), faint wisp of vapor dissipating softly on left.",
            "dialogue_ar": "واضح... بهالبساطه!",
            "audio_3_layers": {
                "room_tone": "Quiet calm studio room tone",
                "foley_sfx": "Soft relieved exhale breath before spoken payoff",
                "score_and_j_cut": "Gentle warm Maqam Nahawand oud chord resolving softly over final 1.2s hold",
            },
        },
    ]

    raw_shots = list(shots_spec or default_shots)
    compiled_shots: List[Dict[str, Any]] = []
    d_low = str(dialect or "").lower()
    ar_dialect_tag = "باللهجة الخليجية"
    if "msa" in d_low or "fusha" in d_low or "فصحى" in d_low:
        ar_dialect_tag = "بالعربية الفصحى"
    elif "egypt" in d_low or "مصر" in d_low:
        ar_dialect_tag = "باللهجة المصرية"
    elif "levant" in d_low or "sham" in d_low or "شام" in d_low:
        ar_dialect_tag = "باللهجة الشامية"
    elif "iraq" in d_low or "عراق" in d_low:
        ar_dialect_tag = "باللهجة العراقية"

    for idx, sh in enumerate(raw_shots, start=1):
        move_key = str(sh.get("camera_move_key", "three_layer_parallax_slider"))
        move_phrase = FLOW_COMPOUND_CAMERA_MOVES.get(move_key, move_key)
        tc_blocks = sh.get("time_coded_choreography") or []
        tc_str = " ".join(f"[{b['window']}]: {b['camera']}." for b in tc_blocks if isinstance(b, dict) and "window" in b and "camera" in b)
        dlg = str(sh.get("dialogue_ar") or "").strip()
        exec_mode = str(sh.get("flow_execution_mode") or "")
        if "frames" in exec_mode.lower() and dlg:
            raise ValueError(
                f"Shot '{sh.get('shot_id', idx)}' violates v9.6.0 Voice-Consistency Iron Law: "
                "NEVER put spoken dialogue inside a `Video -> Frames` shot (it drops `@Character` Voice Profiles)!"
            )

        speaker = sh.get("active_speaker") or ""
        dialogue_clause = (
            f" After 0.6s of natural reaction/Foley lead-in, {speaker} speaks in authentic conversational {dialect} with "
            f"expressive natural lip-sync, subtle micro-expressions, and dry close-mic vocal clarity — يتحدث {ar_dialect_tag}: \"{dlg}\""
            if dlg
            else " Pure physical action and crisp Foley soundscape ONLY — zero spoken words or vocalization."
        )
        safe_prompt = (
            f"{tc_str} {move_phrase}. Spatial & Eyeline Lock: {sh.get('eyeline_and_180_axis', '')} "
            f"Anatomy & Hand-Task Lock: {sh.get('two_hand_anatomy_lock', '')} "
            f"Physics & Lighting: {sh.get('simulation_physics', '')} {lighting_lock}. "
            f"Integrity Locks: Maintain strict facial geometry, wet cornea eye reflections, natural blinking, "
            f"zero background warping, solid architecture. {optics_desc}.{dialogue_clause}"
        ).strip()

        compiled_shots.append(
            {
                "shot_number": idx,
                "shot_id": sh.get("shot_id", f"Shot_{idx:02d}"),
                "duration_s": int(sh.get("duration_s", 4)),
                "flow_execution_mode": exec_mode,
                "spoken_dialogue_allowed": bool(sh.get("spoken_dialogue_allowed", bool(dlg))),
                "active_speaker_chip_only": speaker,
                "camera_move_key": move_key,
                "time_coded_choreography": tc_blocks,
                "eyeline_and_180_axis": sh.get("eyeline_and_180_axis", ""),
                "two_hand_anatomy_lock": sh.get("two_hand_anatomy_lock", ""),
                "simulation_physics": sh.get("simulation_physics", ""),
                "dialogue_ar": dlg,
                "audio_3_layers": sh.get("audio_3_layers", {}),
                "flow_safe_borderless_prompt": safe_prompt,
            }
        )

    total_s = sum(s["duration_s"] for s in compiled_shots)
    return {
        "engine_version": "18.1.0",
        "workflow_mode": (
            "Flow_Agent_Memory_Surgical_Repair_And_Continuous_Extend_Pipeline"
            if is_cohesive_story
            else "Manual_Composer_Standalone_Montage_Pipeline"
        ),
        "project_title": str(project_title).strip(),
        "aspect_ratio": aspect_ratio,
        "total_duration_s": total_s,
        "flow_agent_and_extend_orchestration": {
            "is_cohesive_story": bool(is_cohesive_story),
            "turn_on_flow_agent": bool(is_cohesive_story),
            "composer_toggle_ui": (
                "KEEP `Flow Agent` ON throughout the entire session (`Use side panel` -> `Agent settings -> Confirm before generating: Always`)"
                if is_cohesive_story
                else "Keep `Flow Agent` OFF (use direct Manual Composer for single clips or unrelated montage B-roll)"
            ),
            "agent_memory_pinning": (
                "Flow has no separate `Locations` tab: store subject-free `@Location` plates in `Images` and pin them permanently "
                "inside `Flow Agent -> Agent settings -> Memory -> + Add new` (`Use memory: ON` + `+ Add reference`) alongside "
                "character scale ratios and stem-vowel dialect rules (`support.google.com/flow/answer/17093911`)."
            ),
            "location_anchor_requirement": (
                "Generate/lock a clean empty `@Location` establishing plate in `Images` (Nano Banana 3, 0 credits, zero characters in frame) "
                "alongside clean single-portrait `@Characters` with bound Voice Profiles."
            ),
            "storyboard_reference_requirement": (
                "Generate a unified 1-click full-story visual `Storyboard` inside Flow Agent (`Develop a storyboard` / Nano Banana 3, 0 credits) "
                "so Flow Agent holds the complete visual arc before spending 1 video credit."
                if is_cohesive_story
                else "Optional for standalone single shots."
            ),
            "omni_extend_continuity_rule": (
                "Build ONE unbroken multi-hop `Omni Extend` chain (`Base Clip 1 -> Surgical Repair if needed -> Extend Hop 2 -> Extend Hop 3 -> Extend Hop 4`, "
                "3-10s per hop at 1 cr/s 360p, up to 3 `@Location/@Character/@Voice` refs per hop, extendable past 15s -> 19s+ with `Redo Extend`) "
                "eliminating hard-cut teleportation jumps."
                if is_cohesive_story
                else "Direct single-clip generation at 360p x1."
            ),
            "surgical_repair_before_extend_law": (
                "Audit every `<= 15s` base/hop clip at `0.65x` audio speed first; fix any single mispronounced word/lip-sync window or residual "
                "emitter/prop defect surgically via `/edit/<clip-id>` -> `Describe how to edit this video…` (up to 3 stateful V1/V2/V3 History turns) "
                "or `Redo Extend` BEFORE chaining the next `Extend` hop."
            ),
            "co_pilot_security_handoff_rule": (
                "If `reCAPTCHA` (`BOT_CHECK_DETECTED`) blocks automated submission, NEVER turn `Flow Agent` OFF or downgrade to primitive clip-by-clip "
                "manual stitching; pre-load 100% of the Flow Agent / Extend / Surgical Edit setup on screen and request 1 human click from the user."
            ),
        },
        "voice_consistency_iron_law": (
            "100% MANDATORY: Never generate spoken dialogue in `Video -> Frames` (which strips `@Character` Voice Profiles). "
            "Animate every speaking shot via `All Media -> Add to prompt` (`Video -> Ingredients`) attaching ONLY the active "
            "speaking `@CharacterName` chip, and isolate `Start -> End Frames` strictly to 2.5-3.5s hands-only silent Foley mechanism inserts!"
        ),
        "storyboard_studio_5_tutorial_pipeline": [
            "1. Pre-Plan Externally / Script Tab: Open `Tools -> Prompting -> Storyboard Studio`, pick `3D Animation` (or custom style), and paste the complete structured script (0 credits).",
            "2. Assets Tab (`Consistency Anchors`): Run `Autofill Characters`, `Autofill Locations`, and `Autofill Props` (or upload locked portraits), refining until 100% consistent, then click `Save story` (`...` menu -> JSON backup ready).",
            "3. Characters Voice Lock: Open `Characters` (`/character` -> `Add from project` 0 cr -> `Select a voice` -> preview & `Add to character`) so each character owns one immutable Voice Profile across the entire film.",
            "4. Storyboard Tab -> Animate from `All Media`: Click `Autofill scene` to verify every panel visually at 0 video credits; then open `All Media`, select the approved frame, click `Add to prompt` (`Ingredients` mode), tag `@CharacterName` on the speaker's dialogue, and generate `x1` at `360p` (`Confirm before generating: Always`).",
            "5. Scenebuilder Rhythmic Assembly & Smart Upscale: Trim Hook Shot 1 to 2.5-3.5s (`Cut on Action`), apply 1.0-1.5s J-Cut/L-Cut audio bridges over continuous Master Room Tone, watch the full assembled `.mp4` end-to-end via `forensic-verdict`, and upscale ONLY the final verified cuts.",
        ],
        "production_bible": {
            "characters": cast,
            "location_blueprint_lock": location_lock,
            "lighting_and_color_lock": lighting_lock,
            "spatial_180_degree_map": {
                "screen_left": "Precision calibration bench & brass mechanism housing",
                "center_left": f"{c_apprentice} (standing at workbench, looking up-right at {c_mentor})",
                "screen_right": f"{c_mentor} (standing right-of-center, looking down-left at {c_apprentice} / across-left at workbench; oak counter on far right)",
            },
            "optical_profile": camera_profile,
            "optical_borderless_translation": optics_desc,
        },
        "sequence_execution": compiled_shots,
        "power_user_fixes_and_inpaint_commands": FLOW_POWER_USER_AGENT_FIXES,
    }


_SCALE_SUPERLATIVES_RE = re.compile(
    r"\b(huge|massive|towering|giant|enormous|colossal|gigantic)\b",
    flags=re.IGNORECASE,
)
_TRIPOD_EQUIP_RE = re.compile(
    r"\b(locked\s+tripod(?:\s+camera)?|tripod\s+camera|on\s+a\s+tripod|film\s+crew|camera\s+crew|studio\s+rig|ring\s+light)\b",
    flags=re.IGNORECASE,
)
_DOOR_CABINET_ENV_RE = re.compile(
    r"\b(kitchen|cabinet|cabinets|oven|fridge|refrigerator|wardrobe|closet|car|truck|van|sedan|suv|hallway)\b",
    flags=re.IGNORECASE,
)
_PHONE_SCAM_RE = re.compile(
    r"(?:\bcall\s+this\s+number\b|\bdial\s+\d|\+\d{2,3}[\s\-]?\d{6,}|\b\d{3}[\s\-]\d{3,4}[\s\-]\d{3,4}\b)",
    flags=re.IGNORECASE,
)
_NEGATIVE_EMITTER_TRAP_RE = re.compile(
    r"\b(?:zero|no|without)\s+(?:[a-z]+\s+){0,2}(?:fire|flames?|burner(?:\s+flames?)?|smoke)\b",
    flags=re.IGNORECASE,
)


def lint_flow_credit_waste_7_causes(
    prompt: str,
    *,
    duration_s: float = 8.0,
    spoken_words_count: Optional[int] = None,
    has_reference_still: bool = True,
    hero_appears_in_shot: bool = True,
    hero_sheet_attached: bool = False,
) -> Dict[str, Any]:
    """Audit and surgically rewrite a Google Flow / Omni 1.2 Flash prompt against 7 empirical credit-wasting traps (`v9.7.0`).

    Distilled clean-room from 163 production repositories (filtering out obsolete Omni 1.1 / Nano Banana Pro rules):
    1. STILLS_NOT_VERIFIED_FIRST: Video requested before side-by-side 0-credit Nano Banana 3 stills are verified.
    2. UNANCHORED_SCALE_SUPERLATIVE: 'huge/massive/towering/giant' -> rewritten to human-body height proportions.
    3. LITERAL_TRIPOD_OR_CREW_DRAW_TRAP: 'locked tripod camera / film crew / ring light' -> draws literal gear in frame!
    4. CONFLICTING_OR_UNSTOPPED_CAMERA_MOVES: 'static' + 'tracking/pan/dolly' or multi-chained moves with no deceleration stop.
    5. UNANCHORED_DOORS_AND_CABINETS_POP_OPEN: Indoor/vehicle scenes without explicit closed-door lock pop open mid-take.
    6. EXCESS_TAIL_SPEECH_REPEAT_OR_MULTI_QUOTE_TRAP: >1 quoted string draws wall text; >2.5s spare tail repeats speech twice.
    7. HERO_REF_BLEED_OR_SCAM_PHONE_FILTER_TRAP: Attaching hero sheet to non-hero shot leaks outfit/hair; phone digits trigger refusal.
    """
    raw = str(prompt or "").strip()
    if not raw:
        raise ValueError("prompt must be non-empty.")

    rewritten = raw
    issues: List[Dict[str, str]] = []

    # Cause 1: Stills before video
    if not has_reference_still:
        issues.append(
            {
                "cause_id": "1_STILLS_NOT_VERIFIED_FIRST",
                "trigger": "has_reference_still=False",
                "fix": "Generate 0-credit Nano Banana 3 2K keyframes for all cuts first and inspect side-by-side before spending video credits.",
            }
        )

    # Cause 2: Unanchored scale superlatives ('huge', 'massive', 'towering')
    m_scale = _SCALE_SUPERLATIVES_RE.search(rewritten)
    if m_scale:
        bad_word = m_scale.group(0)
        rewritten = _SCALE_SUPERLATIVES_RE.sub("tall (about the height of two adults)", rewritten)
        issues.append(
            {
                "cause_id": "2_UNANCHORED_SCALE_SUPERLATIVE",
                "trigger": bad_word,
                "fix": "Replaced vague superlative with human-body proportional scale ('about the height of two adults') to prevent giant morphs.",
            }
        )

    # Cause 3: Literal tripod / crew equipment trap
    m_tripod = _TRIPOD_EQUIP_RE.search(rewritten)
    if m_tripod:
        bad_eq = m_tripod.group(0)
        rewritten = _TRIPOD_EQUIP_RE.sub("locked steady framing", rewritten)
        issues.append(
            {
                "cause_id": "3_LITERAL_TRIPOD_OR_CREW_DRAW_TRAP",
                "trigger": bad_eq,
                "fix": "Rewrote equipment noun to 'locked steady framing' so Google Flow never renders a literal tripod or rig inside the scene.",
            }
        )

    # Cause 4: Conflicting or unstopped camera moves
    low = rewritten.lower()
    has_static = bool(re.search(r"\b(static\s+camera|locked\s+steady\s+framing|fixed\s+angle)\b", low))
    move_hits = re.findall(r"\b(dolly|orbit|pan|tilt|tracking|crane|whip\s+pan|push[\s\-]in|pull[\s\-]out)\b", low)
    if has_static and move_hits:
        rewritten = re.sub(r"\bstatic\s+camera\b", "smooth Steadicam camera", rewritten, flags=re.IGNORECASE)
        issues.append(
            {
                "cause_id": "4_CONFLICTING_STATIC_AND_MOVING_CAMERA",
                "trigger": f"static + {move_hits[0]}",
                "fix": "Removed contradictory 'static camera' token alongside active camera movement to prevent in-place jitter.",
            }
        )
    elif len(set(move_hits)) >= 3 and "decelerat" not in low and "[0s-" not in low:
        rewritten = rewritten.rstrip(".") + ", decelerating smoothly in the final second to hold steady on the subject."
        issues.append(
            {
                "cause_id": "4_UNSTOPPED_MULTI_MOVE_CAMERA_DRIFT",
                "trigger": ", ".join(sorted(set(move_hits))),
                "fix": "Added explicit final-second smooth deceleration hold (or use time-coded [0s-4s]/[4s-8s] windows).",
            }
        )

    # Cause 5: Unanchored doors/cabinets popping open
    if _DOOR_CABINET_ENV_RE.search(rewritten) and "closed and stationary" not in rewritten.lower() and "open" not in rewritten.lower():
        rewritten = rewritten.rstrip(".") + ". All background cabinet, oven, and room doors stay 100% closed and stationary."
        issues.append(
            {
                "cause_id": "5_UNANCHORED_DOORS_AND_CABINETS_POP_OPEN",
                "trigger": "indoor/vehicle doors unlocked",
                "fix": "Appended explicit closed-and-stationary door lock to prevent background cabinets/doors popping open.",
            }
        )

    # Cause 6: Multiple quoted strings (burned on-screen text) & spare tail speech repetition
    quotes = re.findall(r"[\"“«]([^\"”»]{2,})[\"”»]", rewritten)
    if len(quotes) > 1 and "shot 1" not in rewritten.lower() and "at 0" not in rewritten.lower():
        issues.append(
            {
                "cause_id": "6_MULTIPLE_QUOTED_STRINGS_TEXT_BURN_TRAP",
                "trigger": f"{len(quotes)} quoted strings",
                "fix": "Keep ONLY spoken dialogue inside quotation marks; extra quoted labels may be painted as literal text on walls.",
            }
        )

    inferred_words = spoken_words_count
    if inferred_words is None and quotes:
        inferred_words = sum(len(q.split()) for q in quotes)
    rec_dur = float(duration_s)
    if inferred_words and inferred_words > 0:
        est_speech_s = round(inferred_words / 2.0, 2)
        rec_dur = max(3.0, min(15.0, round(est_speech_s + 1.2, 1)))
        if (duration_s - est_speech_s) > 2.8 and "once only" not in rewritten.lower():
            rewritten = rewritten.rstrip(".") + " Speaks the quoted line once only, then closes lips naturally in calm silence."
            issues.append(
                {
                    "cause_id": "6_EXCESS_TAIL_SPEECH_REPEAT_TRAP",
                    "trigger": f"duration={duration_s}s vs ~{est_speech_s}s speech",
                    "fix": f"Added 'speaks once only, then closes lips' guard and recommend trimming duration to ~{rec_dur}s so Flow never repeats the last words.",
                }
            )

    # Cause 7: Hero reference sheet bleed onto non-hero shots & phone-number safety refusal
    if hero_sheet_attached and not hero_appears_in_shot:
        issues.append(
            {
                "cause_id": "7_NON_HERO_REFERENCE_BLEED_TRAP",
                "trigger": "hero_sheet_attached=True on non-hero shot",
                "fix": "Detach the hero character sheet when the hero is off-screen (it leaks the hero's hair/outfit onto secondary cast); attach a style/location frame + secondary character's own ref instead.",
            }
        )
    if _PHONE_SCAM_RE.search(rewritten):
        issues.append(
            {
                "cause_id": "7_POLICY_PHONE_NUMBER_REFUSAL_TRAP",
                "trigger": "phone digits / 'call this number'",
                "fix": "Remove spoken phone digits from generative speech prompts (triggers scam safety refusal); display contact info on a post-production end card.",
            }
        )

    # Cause 8: Negative emitter / hazard phrase ("ZERO fire", "zero blue burner flame", "no smoke") positive-token trap
    m_neg_emit = _NEGATIVE_EMITTER_TRAP_RE.search(rewritten)
    if m_neg_emit:
        bad_emit = m_neg_emit.group(0)
        rewritten = _NEGATIVE_EMITTER_TRAP_RE.sub("a completely dark, cold, unlit surface", rewritten)
        issues.append(
            {
                "cause_id": "8_NEGATIVE_EMITTER_POSITIVE_TOKEN_TRAP",
                "trigger": bad_emit,
                "fix": (
                    "Removed negative fire/flame/burner/smoke words ('zero fire / no flame') which trigger positive-token "
                    "re-ignition in video diffusion; replaced with purely positive 'a completely dark, cold, unlit surface'."
                ),
            }
        )

    return {
        "valid": len(issues) == 0,
        "engine_version": "18.1.0",
        "defect_count": len(issues),
        "issues": issues,
        "original_prompt": raw,
        "surgically_rewritten_prompt": rewritten,
        "recommended_duration_s": rec_dur,
    }


def build_flow_surgical_edit_and_extend_plan(
    clip_duration_s: float,
    *,
    defect_kind: str = "spoken_word_pronunciation",
    window_start_s: float = 1.5,
    window_end_s: float = 2.8,
    target_fix_instruction: str = 'Update ONLY the mispronounced word to open-Fatha imperative "وَقِّف!" [wag-gif!] with matching lip-sync',
    extend_hops_s: Optional[List[int]] = None,
    resolution: str = "360p",
) -> Dict[str, Any]:
    """Compile a Google Flow `/edit/<clip-id>` Surgical Video-to-Video Repair + Multi-Hop Continuous `Omni Extend` Plan (`v11.0.0`)."""
    valid_defects = {"spoken_word_pronunciation", "residual_emitter_or_prop", "character_scale_or_pose"}
    if defect_kind not in valid_defects:
        raise ValueError(f"Unknown defect_kind '{defect_kind}'. Choose from {sorted(valid_defects)}.")
    dur = float(clip_duration_s)
    if dur <= 0:
        raise ValueError("clip_duration_s must be positive.")

    can_surgical_edit_directly = dur <= 15.0
    per_sec_360 = 1 if dur <= 10.0 else 2
    edit_credits = (
        int(round(min(dur, 10.0) * 1 + max(0.0, dur - 10.0) * (2 if resolution == "360p" else 6)))
        if can_surgical_edit_directly
        else 0
    )
    if resolution == "720p" and can_surgical_edit_directly:
        edit_credits = int(round(min(dur, 10.0) * 3 + max(0.0, dur - 10.0) * 6))

    hops = [max(3, min(10, int(h))) for h in (extend_hops_s or [])]
    hop_rate = 1 if resolution == "360p" else 3
    extend_credits = sum(h * hop_rate for h in hops)

    surgical_prompt = (
        f"Keep the exact same {dur:.1f}-second video camera framing, environment architecture, lighting, character proportions, "
        f"and surrounding motion 100% intact across the entire clip. Between {window_start_s:.1f}s and {window_end_s:.1f}s ONLY: "
        f"{target_fix_instruction.strip()}. Preserve identical vocal timbre, natural room acoustics, and seamless lip-sync."
    )

    is_audio_defect = defect_kind == "spoken_word_pronunciation"
    audio_routing_note = (
        "EMPIRICAL VIDEO-EDIT AUDIO-COPY LAW (v10.0.0): Flow's `Describe how to edit this video…` modifies video pixels ONLY and copies the input audio track unchanged (-54.48 dB RMS; API `No voice editing`). For `spoken_word_pronunciation` fixes, regenerate/extend via `Extend` (`Redo Extend` or split 4-6s hop) rather than Video-to-Video Edit; use `Describe how to edit this video…` strictly for visual repairs (`residual_emitter_or_prop`, `character_scale_or_pose`)."
    )

    return {
        "engine_version": "10.0.0",
        "can_surgical_edit_directly": can_surgical_edit_directly,
        "video_edit_copies_original_audio_track": True,
        "requires_extend_regeneration_for_audio": is_audio_defect,
        "audio_vs_visual_routing_note": audio_routing_note,
        "extend_lookback_window_s": 10,
        "cloud_720p_upscale_max_extend_s": 10,
        "four_method_location_lock": [
            "1_clean_uppercase_location_asset (@OFFICE in Images, zero subjects)",
            "2_storyboard_or_scenebuilder_location_profile (Assets architectural & lighting lock)",
            "3_world_anchor_and_same_location_unbroken_scene_clause",
            "4_multi_angle_tools (Shot Explorer / Scene Explorer / Scout360) + 10s-lookback Extend",
        ],
        "recommended_repair_action": (
            "Open `/edit/<clip-id>` -> paste `surgical_edit_prompt` into `Describe how to edit this video…` (attach `@Character` / `@Voice` via `+`), "
            "verify V2 at `0.65x` audio speed in `History`, THEN run `Extend` hops."
            if can_surgical_edit_directly
            else "Clip exceeds 15.0s conversational edit cap: open `/edit/<clip-id>` and click `Redo Extend` on the defective trailing hop (or repair the <=15s base clip before extending)."
        ),
        "defect_kind": defect_kind,
        "surgical_edit_prompt": surgical_prompt,
        "estimated_surgical_edit_credits": edit_credits,
        "per_sec_base_rate_note": f"{per_sec_360} cr/s tier check ({resolution})",
        "extend_hops_s": hops,
        "estimated_extend_chain_credits": extend_credits,
        "total_estimated_credits": edit_credits + extend_credits,
        "order_of_operations_law": "ALWAYS execute Surgical Conversational Repair (`<= 15s`, up to 3 turns) BEFORE chaining downstream `Omni Extend` hops.",
    }


def _probe_mp4_rgb_stats_ffmpeg(clip_path: str, max_frames: int = 240) -> Dict[str, Any]:
    """Sample scaled 32x32 RGB24 frames from a video clip via stdlib + ffmpeg (zero numpy/cv2 required)."""
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        clip_path,
        "-vf",
        "scale=32:32",
        "-frames:v",
        str(max_frames),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    buf = subprocess.check_output(cmd)
    frame_sz = 32 * 32 * 3
    n_frames = len(buf) // frame_sz
    lumas: List[float] = []
    mean_rgbs: List[Tuple[float, float, float]] = []
    deltas: List[float] = []
    prev_slice: Optional[bytes] = None
    px_count = 32 * 32
    for idx in range(n_frames):
        sl = buf[idx * frame_sz : (idx + 1) * frame_sz]
        r_sum = sum(sl[0::3])
        g_sum = sum(sl[1::3])
        b_sum = sum(sl[2::3])
        mr, mg, mb = r_sum / px_count, g_sum / px_count, b_sum / px_count
        mean_rgbs.append((mr, mg, mb))
        lumas.append(0.2126 * mr + 0.7152 * mg + 0.0722 * mb)
        if prev_slice is not None:
            deltas.append(sum(abs(a - b) for a, b in zip(prev_slice, sl)) / frame_sz)
        prev_slice = sl
    return {"frame_count": n_frames, "lumas": lumas, "mean_rgbs": mean_rgbs, "deltas": deltas}


def audit_video_cut_seams_and_tail_snaps(
    clip_paths: Optional[List[str]] = None,
    *,
    frame_luma_series: Optional[List[List[float]]] = None,
    frame_delta_series: Optional[List[List[float]]] = None,
    boundary_rgb_pairs: Optional[List[Tuple[Tuple[float, float, float], Tuple[float, float, float]]]] = None,
    uses_cross_dissolve_on_faces: bool = False,
    fps: float = 24.0,
    max_rb_warm_cool_delta_norm: float = 0.012,
) -> Dict[str, Any]:
    """Deterministic Cut-Seam, AI Tail-Snap, Dark-Frame, Color-Match & Ghost-Dissolve Auditor (`v9.7.0`).

    Synthesizes clean-room QA math from `flow-film-director v1.5`, `motionlock v0.4`, `scroll-earth`, and `davinci-resolve-mcp`:
    - Detects `dark_first_frame` (< 14.0 luma) & 2-6 frame AI tail-snaps (`recommended_trim_out_frames`).
    - Classifies boundary seams (`FRAME_LOCKED_DROP_DUP_FRAME_0` MAE < 6, `SOFT_MATCH` < 12, `HARD_CUT` >= 12).
    - Audits warm/cool shot matching via normalized `|Δ(R - B) / 255| <= 0.012` on matched continuity cuts.
    - Hard-blocks `xfade` cross-dissolves across head/face shifts (`GHOST_TWO_HEAD_XFADE_DISSOLVE`).
    """
    safe_fps = max(1.0, float(fps))
    clip_reports: List[Dict[str, Any]] = []
    seam_reports: List[Dict[str, Any]] = []
    violations: List[str] = []

    extracted_stats: List[Dict[str, Any]] = []
    if clip_paths:
        for cp in clip_paths:
            extracted_stats.append(_probe_mp4_rgb_stats_ffmpeg(cp))
    else:
        l_list = list(frame_luma_series or [])
        d_list = list(frame_delta_series or [])
        n_clips = max(len(l_list), len(d_list))
        for i in range(n_clips):
            lum = l_list[i] if i < len(l_list) else [60.0] * 24
            dlt = d_list[i] if i < len(d_list) else [abs(lum[j] - lum[j - 1]) for j in range(1, len(lum))]
            extracted_stats.append({"frame_count": len(lum), "lumas": lum, "mean_rgbs": [], "deltas": dlt})

    for idx, st in enumerate(extracted_stats, start=1):
        lumas = st["lumas"]
        deltas = st["deltas"]
        dark_first = bool(lumas and lumas[0] < 14.0)
        if dark_first:
            violations.append(f"Clip {idx}: DARK_FIRST_FRAME (luma={lumas[0]:.1f} < 14.0); trim leading black frame.")

        tail_snap_frames = 0
        if len(deltas) >= 10:
            body_deltas = deltas[:-6] or deltas
            med_delta = max(0.8, float(statistics.median(body_deltas)))
            tail_window = deltas[-6:]
            for rev_offset, val in enumerate(tail_window):
                if val > max(9.0, med_delta * 2.8):
                    tail_snap_frames = len(tail_window) - rev_offset
                    break
        if tail_snap_frames > 0:
            violations.append(
                f"Clip {idx}: AI_TAIL_SNAP detected in final {tail_snap_frames} frame(s); "
                f"trim {round(tail_snap_frames / safe_fps, 3)}s off tail before stitching."
            )
        clip_reports.append(
            {
                "clip_index": idx,
                "frame_count": st["frame_count"],
                "dark_first_frame": dark_first,
                "tail_snap_frames": tail_snap_frames,
                "recommended_trim_out_s": round(tail_snap_frames / safe_fps, 3),
            }
        )

    pairs: List[Tuple[Tuple[float, float, float], Tuple[float, float, float]]] = list(boundary_rgb_pairs or [])
    if not pairs and len(extracted_stats) >= 2:
        for i in range(len(extracted_stats) - 1):
            a_rgbs = extracted_stats[i]["mean_rgbs"]
            b_rgbs = extracted_stats[i + 1]["mean_rgbs"]
            if a_rgbs and b_rgbs:
                pairs.append((a_rgbs[-1], b_rgbs[0]))

    for s_idx, (out_rgb, in_rgb) in enumerate(pairs, start=1):
        mae = round((abs(out_rgb[0] - in_rgb[0]) + abs(out_rgb[1] - in_rgb[1]) + abs(out_rgb[2] - in_rgb[2])) / 3.0, 2)
        rb_out = (out_rgb[0] - out_rgb[2]) / 255.0
        rb_in = (in_rgb[0] - in_rgb[2]) / 255.0
        rb_delta = round(abs(rb_out - rb_in), 4)
        if mae < 6.0:
            seam_kind = "FRAME_LOCKED_DROP_DUP_FRAME_0"
        elif mae < 12.0:
            seam_kind = "SOFT_CONTINUOUS_MATCH"
        else:
            seam_kind = "HARD_ANGLE_CUT"

        color_matched = rb_delta <= max_rb_warm_cool_delta_norm
        if seam_kind != "HARD_ANGLE_CUT" and not color_matched:
            violations.append(
                f"Seam {s_idx}->{s_idx + 1}: WARM_COOL_GRADE_DRIFT (|Δ(R-B)|={rb_delta} > {max_rb_warm_cool_delta_norm})."
            )
        seam_reports.append(
            {
                "seam_index": s_idx,
                "boundary_mae_rgb": mae,
                "classification": seam_kind,
                "drop_incoming_frame_0": mae < 6.0,
                "warm_cool_rb_delta_norm": rb_delta,
                "grade_match_within_tolerance": color_matched,
            }
        )

    if uses_cross_dissolve_on_faces:
        violations.append(
            "GHOST_TWO_HEAD_XFADE_DISSOLVE: Never use `xfade` cross-dissolves across head-scale/position shifts; use hard cut-on-action or rendered last-frame lock."
        )

    return {
        "valid": len(violations) == 0,
        "engine_version": "9.7.0",
        "fps": safe_fps,
        "clips": clip_reports,
        "seams": seam_reports,
        "violations": violations,
        "rendered_endpoint_connector_rule": (
            "Always extract connector/Start frames from the ACTUAL rendered clip (`ffmpeg -sseof -0.08`), never from pre-render source stills."
        ),
    }


def plan_natural_pause_motion_takes(
    words: List[Dict[str, Any]],
    *,
    max_take_s: float = 10.0,
    min_take_s: float = 2.0,
    pad_s: float = 0.06,
) -> Dict[str, Any]:
    """Slice word-timestamped speech into natural-pause Google Flow Omni 1.2 Flash takes without mid-phoneme cuts (`v9.7.0`)."""
    if not words:
        raise ValueError("words list must not be empty.")
    max_d = max(3.0, min(15.0, float(max_take_s)))
    min_d = max(1.0, min(max_d - 0.5, float(min_take_s)))

    takes: List[Dict[str, Any]] = []
    n = len(words)
    cursor = 0
    while cursor < n:
        t_start = float(words[cursor]["start"])
        if cursor == 0:
            t_start = max(0.0, t_start - pad_s)

        best_idx = cursor
        best_score = -1e9
        j = cursor
        while j < n and (float(words[j]["end"]) - t_start) <= max_d:
            w_end = float(words[j]["end"])
            dur = w_end - t_start
            if j == n - 1:
                best_idx = j
                best_score = 1e6
                break
            next_start = float(words[j + 1]["start"])
            gap = max(0.0, next_start - w_end)
            w_txt = str(words[j].get("word", "")).strip()
            punct_bonus = 0.6 if w_txt.endswith((".", "!", "?", "؟", "،", ";")) else 0.0
            score = (gap * 1.0) + punct_bonus + ((dur / max_d) * 0.3)
            if dur >= min_d and score >= best_score:
                best_score = score
                best_idx = j
            elif best_score < -1e8:
                best_idx = j
            j += 1

        w_last_end = float(words[best_idx]["end"])
        if best_idx < n - 1:
            next_s = float(words[best_idx + 1]["start"])
            cut_end = round((w_last_end + next_s) / 2.0, 3)
        else:
            cut_end = round(w_last_end + pad_s, 3)

        chunk_text = " ".join(str(words[k].get("word", "")).strip() for k in range(cursor, best_idx + 1)).strip()
        takes.append(
            {
                "take_index": len(takes) + 1,
                "start_s": round(t_start, 3),
                "end_s": cut_end,
                "duration_s": round(max(0.1, cut_end - t_start), 3),
                "word_count": (best_idx - cursor + 1),
                "text": chunk_text,
            }
        )
        if best_idx < n - 1:
            # Anchor next take start at exact silence midpoint for 0.000s drift
            words[best_idx + 1] = dict(words[best_idx + 1], start=cut_end)
        cursor = best_idx + 1

    return {
        "engine_version": "9.7.0",
        "max_take_s": max_d,
        "take_count": len(takes),
        "takes": takes,
    }


def compile_tvc_and_motionlock_hybrid_pack(
    pack_mode: str = "fluid_asmr_tvc",
    *,
    subject: str = "Artisanal iced coffee splash",
    duration_s: int = 5,
    aspect_ratio: str = "9:16",
) -> Dict[str, Any]:
    """Compile specialized Commercial TVC (Fluid/Solid ASMR), MotionLock 3D White-Model, or Hybrid AI+SVG Explainer packs (`v9.7.0`)."""
    valid_modes = {
        "fluid_asmr_tvc",
        "solid_pastry_flatlay_tvc",
        "motionlock_3d_whitemodel",
        "editorial_hybrid_svg_explainer",
    }
    if pack_mode not in valid_modes:
        raise ValueError(f"Unknown pack_mode '{pack_mode}'. Choose from {sorted(valid_modes)}.")

    dur = max(3, min(15, int(duration_s)))
    subj = str(subject or "Hero subject").strip()

    if pack_mode == "fluid_asmr_tvc":
        prompt = (
            f"High-speed underwater and macro slow-motion capture ({aspect_ratio} full-bleed borderless frame, top 26% clean negative space "
            f"over high-contrast warm matte mocha #5A3E2B backdrop — never white-on-white): {subj} surging smoothly under real gravity "
            "with sculptural crystal-clear droplets, natural sunlight caustics, and side rim lighting highlighting silky surface sheen. "
            "Single continuous physical fluid motion, zero hands, zero plastic sheen. "
            "Pure close-up dry ASMR foley ONLY: crisp liquid plunge and silky micro-bubbles, strictly zero background music, zero voices."
        )
        rules = [
            "Never pair white milk/cream/coconut fluids against a pure white backdrop; lock warm mocha #5A3E2B or sandstone #B88B56.",
            "Shoot 5s in Omni 1.2 Flash (`count: 1`) and extract the cleanest 2.0s golden motion window via 12-frame contact sheet.",
        ]
    elif pack_mode == "solid_pastry_flatlay_tvc":
        prompt = (
            f"Strict 90-degree overhead flat-lay commercial stage ({aspect_ratio} full-bleed borderless frame): authentic hero raw ingredients "
            f"for {subj} scaled to 18%-22% of frame width across textured natural surface, crisp natural side key light, subtle warm steam "
            "rising gently from the hero pastry locked to the Nano Banana 3 2K start frame. "
            "Pure close-up dry ASMR foley ONLY: delicate flaky crust crackle and soft warm steam, strictly zero background music, zero voices."
        )
        rules = [
            "Shoot studio product plates against pure cobalt #1E40AF chroma for outer-edge flood-fill + blue-despill cutout verified on #0A0C0F dark plate.",
            "Lock complex pastry/bakery geometry with a Nano Banana 3 2K Start Frame (`i2v`) so folds/layers never morph.",
        ]
    elif pack_mode == "motionlock_3d_whitemodel":
        prompt = (
            "Use the attached muted 3D cobalt faceless egg-head white-model MP4 strictly for exact full-body choreography, foot-contact "
            "grounding, timing, and smooth centered camera follow. Completely remove and replace the faceless cobalt mannequin, gray studio "
            f"sweep, and floor markers with {subj} matching the attached Nano Banana 3 2K hero character plate, preserving exact wardrobe "
            "physics, natural lighting, full-bleed borderless frame, and authentic environmental Foley audio."
        )
        rules = [
            "Exclusive Role Separation: Muted 3D faceless egg-head MP4 owns 100% of motion & camera trajectory; 2K hero still owns 100% of face, fabric, and world.",
            "Normalize source reference action to clean 24fps H.264 MP4 (`blackdetect` trimmed) before SMPL/GVHMR white-model extraction.",
        ]
    else:
        prompt = (
            f"Editorial magazine semantic illustration vignette ({aspect_ratio} clean text-free background plate via Nano Banana 3 2K): "
            f"{subj} depicting the human situation and causal metaphor clearly with generous margin clearance for native SVG/code callouts."
        )
        rules = [
            "Generative video/images handle human emotion, metaphor, and organic motion ONLY; NEVER ask video diffusion to count quotas, formulas, or tables.",
            "Composite exact numbers, formulas, and non-crossing orthogonal elbow leader lines via 4-edge flood-fill cutout + deterministic native SVG/Remotion code.",
        ]

    return {
        "engine_version": "9.7.0",
        "pack_mode": pack_mode,
        "duration_s": dur,
        "aspect_ratio": aspect_ratio,
        "flow_prompt": prompt,
        "craft_rules": rules,
    }
