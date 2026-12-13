"""Standalone Apache-2.0 video editing, beat-EDL, audio/caption, growth & craft engines.

Clean-room native implementations synthesizing core algorithms, mathematical models,
and specialist review rubrics across modern agentic video production workflows so
CineFlow AI Studio operates 100% standalone on any fresh GitHub clone without
requiring external plugins or colliding SKILL.md definitions.
"""

from __future__ import annotations

import math
import re
import statistics
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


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


ARABIC_20_FONT_PAIRING_MATRIX: Dict[str, Dict[str, Any]] = {
    "viral_hook_reel": {
        "preset_id": "viral_hook_reel",
        "headline_font": "TS Zunburk VF",
        "headline_weight": 900,
        "headline_file": "TSZunburkVF-Black.ttf",
        "caption_font": "Lyon Arabic Display",
        "caption_weight": 700,
        "caption_file": "LyonArabic-DisplayBold.ttf",
        "latin_accent_font": "Guesswhat",
        "latin_accent_file": "Guesswhat-Exceptional.otf",
        "separator_glyph": "·",
        "dot_ligature_warning": "TS Zunburk VF renders 3 calligraphic dots under final -ين/-تين/-بين (e.g. البراكين); switch headline to Lyon Arabic Display Bold whenever a title word ends in -ين.",
        "use_cases": ("viral 9:16 reels", "behind-the-person titles", "1:1 reel covers", "3s hook punch"),
    },
    "national_khaleeji_heritage": {
        "preset_id": "national_khaleeji_heritage",
        "headline_font": "Tasees",
        "headline_weight": 400,
        "headline_file": "Tasees-Regular.ttf",
        "caption_font": "Lyon Arabic Display",
        "caption_weight": 700,
        "caption_file": "LyonArabic-DisplayBold.ttf",
        "emblem_font": "Arslan Wessam",
        "emblem_file": "ArslanWessam-Regular.ttf",
        "latin_accent_font": "Guesswhat",
        "latin_accent_file": "Guesswhat-Exceptional.otf",
        "separator_glyph": "·",
        "use_cases": ("Bahrain & Gulf heritage", "national celebrations", "Arabian horses & architecture"),
    },
    "paper_collage_and_aldaheeh": {
        "preset_id": "paper_collage_and_aldaheeh",
        "headline_font": "Aref Ruqaa",
        "headline_weight": 700,
        "headline_file": "ArefRuqaa-Bold.ttf",
        "caption_font": "Khalid Art",
        "caption_weight": 700,
        "caption_file": "KhalidArt-Bold.ttf",
        "quote_font": "Amiri",
        "quote_file": "Amiri-Bold.ttf",
        "requires_ruqaa_zwj_guard": True,
        "separator_glyph": "·",
        "use_cases": ("Vox paper collage", "Hojas Paper & Al-Daheeh styles", "educational explainers"),
    },
    "poetic_majlis_and_calligraphy": {
        "preset_id": "poetic_majlis_and_calligraphy",
        "headline_font": "Arslan Wessam",
        "headline_weight": 400,
        "headline_file": "ArslanWessam-Regular.ttf",
        "caption_font": "Amiri",
        "caption_weight": 700,
        "caption_file": "Amiri-Bold.ttf",
        "swash_font": "DecoType Naskh Swashes",
        "swash_file": "DecoTypeNaskh-Swashes.ttf",
        "nastaliq_font": "Urdu Typesetting",
        "nastaliq_file": "UrduTypesetting-Bold.ttf",
        "separator_glyph": "ـ",
        "use_cases": ("vocalized Arabic poetry", "majlis & spiritual storytelling", "manuscript Naskh"),
    },
    "modern_commercial_launch": {
        "preset_id": "modern_commercial_launch",
        "headline_font": "Khalid Art",
        "headline_weight": 700,
        "headline_file": "KhalidArt-Bold.ttf",
        "caption_font": "Lyon Arabic Display",
        "caption_weight": 700,
        "caption_file": "LyonArabic-DisplayBold.ttf",
        "emphasis_file": "LyonArabic-DisplayBoldSlanted.ttf",
        "latin_accent_font": "Guesswhat",
        "latin_accent_file": "Guesswhat-Exceptional.otf",
        "separator_glyph": "|",
        "use_cases": ("product reviews", "Huashu/OpenMotion launch films", "tech & e-commerce ads"),
    },
}


def select_arabic_font_pairing(
    brief_or_style: str,
    *,
    vault_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Select an optimal 2-family Arabic + 1 Latin accent pairing from the 20-font vault."""
    resolved_vault = vault_dir or (Path.home() / ".gemini" / "config" / "fonts" / "arabic-studio").as_posix()
    text = str(brief_or_style or "").strip().lower()
    if any(k in text for k in ("تراث", "بحرين", "خليجي", "وطني", "خيل", "تأسيس", "heritage", "national", "bahrain", "khaleeji")):
        key = "national_khaleeji_heritage"
    elif any(k in text for k in ("ورق", "كولاج", "الدحيح", "رقعة", "شرح", "vox", "paper", "collage", "explainer", "ruqaa")):
        key = "paper_collage_and_aldaheeh"
    elif any(k in text for k in ("شعر", "قصيدة", "مجلس", "أدب", "نسخ", "نستعليق", "حركات", "poem", "poetic", "majlis", "naskh")):
        key = "poetic_majlis_and_calligraphy"
    elif any(k in text for k in ("منتج", "إعلان", "إطلاق", "مراجعة", "تقني", "launch", "product", "commercial", "huashu", "ad")):
        key = "modern_commercial_launch"
    else:
        key = "viral_hook_reel"

    preset = dict(ARABIC_20_FONT_PAIRING_MATRIX[key])
    norm_vault = resolved_vault.rstrip("/\\").replace("\\", "/")
    headline_abs = f"{norm_vault}/{preset['headline_file']}"
    caption_abs = f"{norm_vault}/{preset['caption_file']}"
    return {
        "selected_preset": key,
        "vault_dir": norm_vault,
        "fonts_css_path": f"{norm_vault}/fonts.css",
        "font_registry_path": f"{norm_vault}/font_registry.json",
        "pairing": preset,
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
    "غط المقلة",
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
