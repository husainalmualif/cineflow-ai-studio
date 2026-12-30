#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v21.0.1 — Autonomous Art Director, Anti-Dark-Box Container Law,
Strict Dialect Purity & 1:1 Cultural Micro-Forensics Lock, 4-Stem Onset-Snapped Beat Sync,
2-Pass Beat-Action Anchor Refinement, Pre-Render Sub-Range Preview & Filtergraph Dry-Run Prover,
Chrono-Era Progression, Per-Clip CST/High-FPS Routing & Non-Destructive Output Versioning.

Clean-room Apache-2.0 pure-stdlib Python 3.9+ engine (100% project-agnostic and
location-agnostic under RULE #1).
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from studio_config import STUDIO_VERSION

ENGINE_VERSION: str = STUDIO_VERSION

_AR_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_PUNCT_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)
_SPACES_RE = re.compile(r"\s+")

# Classical Fusha liaison kasras/fathas before definite articles that force Neural TTS
# to slip out of spoken regional dialect into formal broadcast recitation.
_FUSHA_LIAISON_PATTERNS: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"([\u0621-\u064A\u064B-\u0652])تِ(\s+ال)"), r"\1تْ\2"),
    (re.compile(r"([\u0621-\u064A\u064B-\u0652])زِ(\s+ال)"), r"\1زْ\2"),
    (re.compile(r"\bمِنَ(\s+ال)"), r"مِنْ\1"),
    (re.compile(r"\bعَنِ(\s+ال)"), r"عَنْ\1"),
)

_FORMAL_BROCHURE_TOKENS: Tuple[str, ...] = (
    "تلبس احلى حلتها",
    "احلى حلتها",
    "حلتها البهية",
    "حلتها",
    "شعلات المشويات",
    "ليس مجرد",
    "يعد هذا",
    "تتميز هذه",
    "منظومة متكاملة",
    "حيث ان",
    "بواسطة",
)

_COLLOQUIAL_TOKENS_FOR_FUSHA_CHECK: Tuple[str, ...] = (
    "شلون",
    "شحالك",
    "دحين",
    "هسه",
    "دلوقتي",
    "عايز",
    "كتير",
    "هلق",
    "وايد",
    "يبيله",
    "شنو",
)

DIALECT_PURITY_PROFILES: Dict[str, Dict[str, Any]] = {
    "BAHRANI_LOCAL": {
        "register": "spoken_dialect",
        "label": "Bahrani Local Spoken Arabic",
        "signature_markers": ("دواعيس", "شلون", "هني", "حار بحار", "صوب", "التاوة", "الفرجان", "حياكم"),
        "foreign_markers": ("دلوقتي", "عايز", "ازيك", "هلق", "كتير", "منيح", "هسه", "شكو ماكو", "دحين", "تبغى", "يا معود", "شدعوة", "غاوي", "رمسة", "وش دعوة"),
        "phonetic_rules": "Natural spoken cadence; voiced Gulf [g] on dialectal qaf where spoken; soft pause -ah endings; zero Fusha liaison kasras.",
    },
    "BAHRAINI_URBAN_COASTAL": {
        "register": "spoken_dialect",
        "label": "Bahraini Urban Coastal Arabic",
        "signature_markers": ("شلون", "هني", "صوب", "حياكم", "الحين", "شوفوا", "الفرجان"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "كتير", "هسه", "شكو ماكو", "دحين", "تبغى", "غاوي", "رمسة"),
        "phonetic_rules": "Warm coastal spoken cadence; voiced [g] on dialectal qaf; soft pause -ah endings; zero Fusha liaison kasras.",
    },
    "SAUDI_NAJDI": {
        "register": "spoken_dialect",
        "label": "Saudi Najdi Spoken Arabic",
        "signature_markers": ("وشلون", "وش دعوة", "ابشر", "تونا", "الربع", "يا طويل العمر", "لا تشيل هم"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "كتير", "هسه", "شكو ماكو", "دحين", "يا واد", "غاوي"),
        "phonetic_rules": "Authentic Najdi spoken rhythm; crisp consonants; zero pan-Gulf or Fusha brochure drift.",
    },
    "SAUDI_HIJAZI": {
        "register": "spoken_dialect",
        "label": "Saudi Hijazi Spoken Arabic",
        "signature_markers": ("ايش", "دحين", "تبغى", "مرة", "عشان", "بكرة", "يا واد"),
        "foreign_markers": ("دلوقتي", "هلق", "هسه", "شكو ماكو", "شدعوة", "غاوي", "وش دعوة"),
        "phonetic_rules": "Warm Hijazi urban delivery; natural vowel melody; zero classical liaison kasras.",
    },
    "SAUDI_EASTERN": {
        "register": "spoken_dialect",
        "label": "Saudi Eastern Spoken Arabic",
        "signature_markers": ("شلون", "الحين", "صوب", "هنا", "حياكم", "واجد"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "هسه", "شكو ماكو", "دحين", "غاوي"),
        "phonetic_rules": "Authentic Eastern Province spoken cadence; natural voiced [g]; zero formal stiffness.",
    },
    "KUWAITI": {
        "register": "spoken_dialect",
        "label": "Kuwaiti Spoken Arabic",
        "signature_markers": ("شنو", "شدعوة", "صج", "وايد", "يا معود", "اشلونك"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "هسه", "شكو ماكو", "دحين", "غاوي", "رمسة"),
        "phonetic_rules": "Natural Kuwaiti urban cadence; expressive conversational pacing; zero Fusha stiffness.",
    },
    "QATARI": {
        "register": "spoken_dialect",
        "label": "Qatari Spoken Arabic",
        "signature_markers": ("شحالك", "الحين", "صوب", "هني", "حياكم", "ما تقصر"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "هسه", "شكو ماكو", "دحين", "يا معود"),
        "phonetic_rules": "Authentic Qatari spoken delivery; warm rhythmic phrasing; zero formal liaison kasras.",
    },
    "EMIRATI": {
        "register": "spoken_dialect",
        "label": "Emirati Spoken Arabic",
        "signature_markers": ("اشحالك", "رمسة", "غاوي", "ما يقصر", "يا ريال", "هيه"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "هسه", "شكو ماكو", "دحين", "يا معود", "وش دعوة"),
        "phonetic_rules": "Authentic Emirati spoken tone; natural cadence; zero cross-dialect drift.",
    },
    "OMANI": {
        "register": "spoken_dialect",
        "label": "Omani Spoken Arabic",
        "signature_markers": ("كيف حالك", "الحين", "واجد", "زين", "حياكم", "شوف"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "هسه", "شكو ماكو", "دحين", "يا معود"),
        "phonetic_rules": "Authentic Omani warmth and cadence; clear articulation without stiff Fusha endings.",
    },
    "IRAQI": {
        "register": "spoken_dialect",
        "label": "Iraqi Spoken Arabic",
        "signature_markers": ("شلونك", "هسه", "كلش", "اني", "شكو ماكو", "اريد", "بلياك"),
        "foreign_markers": ("دلوقتي", "عايز", "هلق", "دحين", "غاوي", "رمسة", "وش دعوة"),
        "phonetic_rules": "Authentic Iraqi cadence with exact consonants; zero Gulf or Levantine drift.",
    },
    "LEVANTINE": {
        "register": "spoken_dialect",
        "label": "Levantine Spoken Arabic",
        "signature_markers": ("شو", "هلق", "كتير", "منيح", "بدي", "هيك", "كيفك"),
        "foreign_markers": ("دلوقتي", "عايز", "هسه", "دحين", "شدعوة", "غاوي", "وايد"),
        "phonetic_rules": "Natural Levantine conversational intonation; zero Gulf or Egyptian drift.",
    },
    "EGYPTIAN": {
        "register": "spoken_dialect",
        "label": "Egyptian Spoken Arabic",
        "signature_markers": ("ازيك", "دلوقتي", "كده", "عايز", "كويس", "اوي", "مفيش"),
        "foreign_markers": ("هلق", "هسه", "دحين", "شدعوة", "غاوي", "رمسة", "شلون"),
        "phonetic_rules": "Natural Egyptian spoken delivery with hard [g] for jeem; zero Gulf or Levantine drift.",
    },
    "MOROCCAN_MAGHREBI": {
        "register": "spoken_dialect",
        "label": "Maghrebi Spoken Arabic",
        "signature_markers": ("لاباس", "بزاف", "دابا", "واخا", "مزيان"),
        "foreign_markers": ("دلوقتي", "هلق", "هسه", "دحين", "شدعوة", "غاوي"),
        "phonetic_rules": "Natural Maghrebi spoken rhythm; crisp consonants; zero Eastern dialect blending.",
    },
    "SUDANESE": {
        "register": "spoken_dialect",
        "label": "Sudanese Spoken Arabic",
        "signature_markers": ("يا زول", "شديد", "هسي", "كيفنك", "سمح"),
        "foreign_markers": ("دلوقتي", "هلق", "دحين", "شدعوة", "غاوي"),
        "phonetic_rules": "Warm authentic Sudanese storytelling rhythm; zero cross-dialect drift.",
    },
    "YEMENI": {
        "register": "spoken_dialect",
        "label": "Yemeni Spoken Arabic",
        "signature_markers": ("ذحين", "قوي", "مليح", "كيف حالك", "يا خي"),
        "foreign_markers": ("دلوقتي", "هلق", "هسه", "شدعوة", "غاوي"),
        "phonetic_rules": "Authentic Yemeni cadence and articulation; zero cross-dialect drift.",
    },
    "CLASSICAL_FUSHA": {
        "register": "classical_fusha",
        "label": "Pure Classical / Modern Standard Arabic (Fusha)",
        "signature_markers": ("ان", "الذي", "التي", "حيث", "كما", "لقد"),
        "foreign_markers": _COLLOQUIAL_TOKENS_FOR_FUSHA_CHECK,
        "phonetic_rules": "Pure eloquent Classical Fusha with exact grammatical case endings and Shadda; zero colloquial intrusions.",
    },
}

_LOW_RHYTHM_GENRES = {
    "sacred_elegy_or_khutbah",
    "academic_stem_capstone",
    "documentary_interview_podcast",
}

_MASTER_4_MOTION_TRANSITIONS: Tuple[Dict[str, str], ...] = (
    {
        "transition_id": "2d_3d_flatten_line_art_push",
        "name": "2D-to-3D Flatten-to-Line-Art Camera Push-Through",
        "use_case": "Transforming a real still or UI plate into crisp vector line-art before pushing through into the next scene",
    },
    {
        "transition_id": "bezier_time_echo_card_snake",
        "name": "Bezier Time-Echo Card-Snake",
        "use_case": "Multi-card curved trajectory echoing key story beats without repeating flat dark rectangle boxes",
    },
    {
        "transition_id": "directional_colored_blur_text_echo",
        "name": "Directional Colored Motion-Blur Text Echo",
        "use_case": "High-impact rhythmic hook titles with directional RGB/amber streak echoes over live footage",
    },
    {
        "transition_id": "gobo_shadow_torn_paper_world",
        "name": "Gobo-Shadow Multi-World Torn-Paper Push-In",
        "use_case": "Moving lighting gobos across 2-layer 3-octave fibrous torn paper ribbons and heritage stamps",
    },
)

_ARTCRAFT_13_ROUTING_MANIFEST: Dict[str, Any] = {
    "gateway": "craft-ai-mcp --stdio (4 meta-tools across 18 official native Rust ArtCraft apps)",
    "motto": "Eighteen apps. One craft.",
    "supported_official_apps": 18,
    "fallback_ladder": ["open_gui_document", "headless_cli_mcp", "clean_room_svg_canvas_ffmpeg_fallback"],
    "filmcraft_export_otio_only": True,
    "filmcraft_arabic_tts_banned": True,
    "apps_routing": {
        "VectorCraft_DesignCraft_FigCraft": "Bespoke heritage emblems, editorial grids, perforated tickets, and UI callouts",
        "PhotoCraft_LightCraft": "32-bit RGBA collage cutouts, edge spill cleanup, and RAW pre-grading",
        "AniCraft_EffectCraft_StencilCraft": "2D vector sticker motion, halation glows, silhouette track-mattes & optical VFX",
        "TextureCraft_MaterialCraft_CADCraft": "3D texture painting, procedural PBR grain/paper fibers & technical CAD schematics",
        "SoundCraft_FilmCraft": "48kHz tactile foley polish and exportOtio handoff only (never FilmCraft tts.*)",
        "PdfCraft_WordCraft_DeckCraft_GridCraft_CraftAnything": "Case-A PDF parsing, scripts, storyboards, EDL sheets & agentic micro-tools",
    },
}


def _normalize_arabic_plain(text: str) -> str:
    cleaned = _AR_DIACRITICS_RE.sub("", str(text or ""))
    cleaned = cleaned.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    cleaned = _PUNCT_RE.sub(" ", cleaned)
    return _SPACES_RE.sub(" ", cleaned).strip().lower()


def _sanitize_spoken_tts_liaisons(tts_text: str) -> Tuple[str, List[str]]:
    sanitized = str(tts_text or "")
    detected: List[str] = []
    for pat, repl in _FUSHA_LIAISON_PATTERNS:
        hits = [m.group(0) for m in pat.finditer(sanitized)]
        if hits:
            detected.extend(hits)
            sanitized = pat.sub(repl, sanitized)
    return sanitized, detected


def audit_dialect_purity_lock(
    script_text: str,
    target_dialect: str = "CLASSICAL_FUSHA",
    *,
    tts_text: str = "",
    visible_cultural_entities: Optional[Sequence[str]] = None,
    forbidden_unseen_entities: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Enforce Strict Dialect Purity Lock and 1:1 Cultural Micro-Forensics before TTS generation."""
    dialect_key = str(target_dialect or "CLASSICAL_FUSHA").strip().upper()
    if dialect_key not in DIALECT_PURITY_PROFILES:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "target_dialect": dialect_key,
            "violations": [
                {
                    "code": "UNKNOWN_TARGET_DIALECT",
                    "detail": f"Unsupported target_dialect '{dialect_key}'. Supported: {sorted(DIALECT_PURITY_PROFILES.keys())}",
                }
            ],
            "sanitized_tts_text": tts_text,
            "ban_filmcraft_local_tts": True,
            "ban_44khz_manual_fallback": True,
        }

    profile = DIALECT_PURITY_PROFILES[dialect_key]
    norm_script = _normalize_arabic_plain(script_text)
    violations: List[Dict[str, str]] = []

    # 1. Cross-dialect contamination check
    for marker in profile["foreign_markers"]:
        norm_m = _normalize_arabic_plain(marker)
        if norm_m and re.search(rf"(?:^|\s){re.escape(norm_m)}(?:$|\s)", norm_script):
            violations.append(
                {
                    "code": "CROSS_DIALECT_CONTAMINATION",
                    "token": marker,
                    "detail": f"Token '{marker}' drifts outside locked target dialect '{dialect_key}'.",
                }
            )

    # 2. Stiff formal brochure phrasing check on spoken dialects
    is_spoken = profile["register"] == "spoken_dialect"
    if is_spoken:
        for formal in _FORMAL_BROCHURE_TOKENS:
            norm_f = _normalize_arabic_plain(formal)
            if norm_f and norm_f in norm_script:
                violations.append(
                    {
                        "code": "FORMAL_BROCHURE_DRIFT_IN_SPOKEN_DIALECT",
                        "token": formal,
                        "detail": f"Replace stiff formal phrase '{formal}' with natural spoken '{dialect_key}' phrasing.",
                    }
                )

    # 3. Fusha liaison kasra check on spoken TTS text
    source_tts = tts_text if tts_text else script_text
    sanitized_tts = source_tts
    liaison_hits: List[str] = []
    if is_spoken and source_tts:
        sanitized_tts, liaison_hits = _sanitize_spoken_tts_liaisons(source_tts)
        if liaison_hits:
            violations.append(
                {
                    "code": "FUSHA_LIAISON_KASRA_IN_SPOKEN_TTS",
                    "token": ", ".join(liaison_hits[:6]),
                    "detail": "Fusha liaison kasras before 'الـ' push Neural TTS toward classical recitation; use sanitized_tts_text.",
                }
            )

    # 4. 1:1 Cultural Micro-Forensics (visible entities required; unseen entities forbidden)
    missing_visible: List[str] = []
    for ent in (visible_cultural_entities or ()):
        if _normalize_arabic_plain(ent) not in norm_script:
            missing_visible.append(str(ent))
            violations.append(
                {
                    "code": "MISSING_VISIBLE_CULTURAL_ENTITY",
                    "token": str(ent),
                    "detail": f"Visible cultural dish/landmark '{ent}' must be named accurately 1:1 in script.",
                }
            )

    hallucinated_unseen: List[str] = []
    for ent in (forbidden_unseen_entities or ()):
        if _normalize_arabic_plain(ent) in norm_script:
            hallucinated_unseen.append(str(ent))
            violations.append(
                {
                    "code": "HALLUCINATED_UNSEEN_CULTURAL_ENTITY",
                    "token": str(ent),
                    "detail": f"Entity '{ent}' does not appear in the visual footage and must not be claimed.",
                }
            )

    tts_prompt = (
        f"Speak strictly in {profile['label']} ({dialect_key}) with authentic native pacing and warmth. "
        f"{profile['phonetic_rules']} Do not blend neighboring regional dialects or slip into stiff newsreader delivery."
    )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(violations) == 0,
        "target_dialect": dialect_key,
        "dialect_label": profile["label"],
        "register": profile["register"],
        "violation_count": len(violations),
        "violations": violations,
        "liaison_kasra_fixes_applied": len(liaison_hits),
        "sanitized_tts_text": sanitized_tts,
        "missing_visible_entities": missing_visible,
        "hallucinated_unseen_entities": hallucinated_unseen,
        "tts_provider_lock": "Google AI Studio Gemini 3.8 Flash TTS (48kHz)",
        "ban_filmcraft_local_tts": True,
        "ban_44khz_manual_fallback": True,
        "aistudio_gemini_tts_voice_prompt": tts_prompt,
    }


def run_autonomous_art_director_self_critique(
    *,
    dark_bordered_box_count: int = 0,
    chaotic_multiline_scenes: int = 0,
    min_subtitle_px: int = 74,
    max_words_per_cue: int = 3,
    hook_pure_rhythm_duration_s: float = 3.5,
    active_move_families_count: int = 4,
    editing_intensity_level: int = 4,
    content_intent: str = "editorial_story",
    arrangement_style: str = "onset_beat_driven",
    sheet_mode: str = "bespoke_ai_sheet_case_b",
    stage3_approved: bool = True,
    genre: str = "cultural_event_coverage",
) -> Dict[str, Any]:
    """Execute the 4-Step Silent Autonomous Art Director Self-Critique Loop."""
    rejections: List[Dict[str, str]] = []
    intensity = max(1, min(5, int(editing_intensity_level)))

    is_case_a = sheet_mode == "attached_client_sheet_case_a"
    if sheet_mode == "bespoke_ai_sheet_case_b" and not stage3_approved:
        rejections.append(
            {
                "code": "STAGE3_CASE_B_APPROVAL_REQUIRED",
                "detail": "Case B projects require explicit user approval of the Stage-3 Living Design Sheet before Stage-4 cutting.",
            }
        )

    allowed_dark_boxes = min(1, max(0, int(chaotic_multiline_scenes)))
    if not is_case_a and int(dark_bordered_box_count) > allowed_dark_boxes:
        rejections.append(
            {
                "code": "DARK_BOX_CRUTCH_REJECTED",
                "detail": (
                    f"Found {dark_bordered_box_count} dark translucent bordered boxes (max allowed: {allowed_dark_boxes}). "
                    "Replace with borderless 70-96px HarfBuzz type, optical scrims, 2-layer torn ribbons, or bespoke VectorCraft tickets."
                ),
            }
        )

    if int(min_subtitle_px) < 68:
        rejections.append(
            {
                "code": "SHRUNK_SUBTITLE_FONT_REJECTED",
                "detail": f"Subtitle size {min_subtitle_px}px is below 68px phone-readability floor (target 70-96px).",
            }
        )

    if int(max_words_per_cue) > 4:
        rejections.append(
            {
                "code": "CROWDED_SUBTITLE_CUE_REJECTED",
                "detail": f"Max {max_words_per_cue} words/cue crowds the phone screen; keep 2-3 words/cue (4 hard max).",
            }
        )

    if genre not in _LOW_RHYTHM_GENRES and float(hook_pure_rhythm_duration_s) < 3.0:
        rejections.append(
            {
                "code": "WEAK_NON_RHYTHMIC_HOOK_REJECTED",
                "detail": (
                    f"Pure rhythmic beat-hook is {hook_pure_rhythm_duration_s:.2f}s (< 3.0s). "
                    "Hold full-energy 0 dB percussion cuts for 0:00-0:03.5 before voiceover ducks the mix."
                ),
            }
        )

    if int(active_move_families_count) < 3 and genre not in _LOW_RHYTHM_GENRES:
        rejections.append(
            {
                "code": "REPETITIVE_MOTION_CHOREOGRAPHY_REJECTED",
                "detail": "Rotate at least 3-4 distinct whole-layer Arabic motion families across chapters to prevent fatigue.",
            }
        )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(rejections) == 0,
        "status": (
            "CASE_A_CLIENT_SHEET_LOCKED_AND_VALIDATED"
            if (is_case_a and not rejections)
            else ("AUTONOMOUS_ART_DIRECTOR_APPROVED" if not rejections else "SELF_CRITIQUE_REJECTED_DRAFT")
        ),
        "sheet_mode": sheet_mode,
        "genre": genre,
        "editing_intensity_level": intensity,
        "two_axis_intent": {
            "content_intent": str(content_intent),
            "arrangement_style": str(arrangement_style),
        },
        "rejection_count": len(rejections),
        "rejections": rejections,
        "self_critique_4_steps": [
            "step_1_scene_and_taxonomy_audit",
            "step_2_anti_cliche_and_dark_box_rejection",
            "step_3_hybrid_trinity_artcraft13_resolve_orchestration",
            "step_4_forensic_qa_readiness",
        ],
        "container_alternatives": [
            "borderless_harfbuzz_70_96px",
            "optical_gradient_scrim",
            "tactile_2layer_torn_ribbon_mask09",
            "vectorcraft_designcraft_emblem_or_ticket",
        ],
        "master_4_motion_transitions": list(_MASTER_4_MOTION_TRANSITIONS),
        "hybrid_orchestration": {
            "cloud_trinity": {
                "cinema_and_2k_plates": "Google Flow (Nano Banana 3 + Omni 1.2 Flash / Veo 3.1)",
                "music_and_4way_stems": "Flow Music Lyria 4 (48kHz)",
                "arabic_dialect_vo": "Google AI Studio Gemini 3.8 Flash TTS (48kHz + 0.65x microscope)",
            },
            "artcraft_13_routing": _ARTCRAFT_13_ROUTING_MANIFEST,
            "artcraft_18_routing": _ARTCRAFT_13_ROUTING_MANIFEST,
            "davinci_resolve_handoff": {
                "enabled": True,
                "tracks": "6-track (V1/V2/V3 + A1/A2/A3)",
                "formats": ["timeline.otio", "davinci_fcp7.xml"],
            },
        },
    }


def plan_stem_onset_snapped_cuts(
    beat_grid_s: Sequence[float],
    *,
    transient_onsets_s: Optional[Sequence[float]] = None,
    stem_energy_at_beats: Optional[Sequence[Dict[str, float]]] = None,
    snap_window_ms: float = 55.0,
    chorus_aggression: float = 0.75,
    camera_cooldown_s: float = 4.0,
    candidate_clip_ids: Optional[Sequence[str]] = None,
    allow_horizontal_mirror_arabic: bool = False,
    allow_pingpong_reverse_broll: bool = False,
) -> Dict[str, Any]:
    """Plan 4-Stem Visual-Trigger & Onset-Snapped beat cuts with Arabic signage & B-roll safety locks."""
    violations: List[Dict[str, str]] = []
    if allow_horizontal_mirror_arabic:
        violations.append(
            {
                "code": "MIRROR_X_ARABIC_SIGNAGE_FORBIDDEN",
                "detail": "Horizontal mirror_x flips Arabic signage/calligraphy backwards and is strictly banned.",
            }
        )
    if allow_pingpong_reverse_broll:
        violations.append(
            {
                "code": "PINGPONG_REVERSE_BROLL_FORBIDDEN",
                "detail": "Ping-pong time_mirror reverse loops break natural human motion; clamp trim_start_s or use smooth setpts.",
            }
        )
    if violations:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "violations": violations,
            "cuts": [],
        }

    window_s = max(0.020, min(0.080, float(snap_window_ms) / 1000.0))
    aggression = max(0.0, min(1.0, float(chorus_aggression)))
    cooldown = max(1.0, float(camera_cooldown_s))
    onsets = sorted(float(x) for x in (transient_onsets_s or ()))
    clips = list(candidate_clip_ids or ("clip_01", "clip_02", "clip_03", "clip_04"))
    stems_seq = list(stem_energy_at_beats or ())

    trigger_map = {
        "drums": "hard_cut_or_shutter_flash",
        "bass": "scale_or_glow_pulse",
        "lead": "whip_pan_or_speed_ramp",
        "vocals": "speaker_or_lyric_hold",
    }

    last_used_at: Dict[str, float] = {}
    cuts: List[Dict[str, Any]] = []
    snapped_count = 0

    for idx, raw_beat in enumerate(beat_grid_s):
        b_s = float(raw_beat)
        snapped_s = b_s
        snap_delta_ms = 0.0
        if onsets:
            nearest = min(onsets, key=lambda o, tgt=b_s: abs(o - tgt))
            if abs(nearest - b_s) <= window_s:
                snapped_s = nearest
                snap_delta_ms = round((nearest - b_s) * 1000.0, 2)
                snapped_count += 1

        dominant_stem = "drums"
        if idx < len(stems_seq) and isinstance(stems_seq[idx], dict) and stems_seq[idx]:
            dominant_stem = max(stems_seq[idx].items(), key=lambda kv: float(kv[1]))[0]
            if dominant_stem not in trigger_map:
                dominant_stem = "drums"

        chosen_clip = clips[idx % len(clips)]
        for cand in clips:
            prev_t = last_used_at.get(cand)
            if prev_t is None or (snapped_s - prev_t) >= cooldown:
                chosen_clip = cand
                break
        last_used_at[chosen_clip] = snapped_s

        cuts.append(
            {
                "beat_index": idx,
                "grid_beat_s": round(b_s, 4),
                "snapped_cut_s": round(snapped_s, 4),
                "snap_delta_ms": snap_delta_ms,
                "dominant_stem": dominant_stem,
                "visual_trigger": trigger_map[dominant_stem],
                "assigned_clip_id": chosen_clip,
            }
        )

    intro_locked = cuts[0]["snapped_cut_s"] if cuts else 0.0
    outro_locked = cuts[-1]["snapped_cut_s"] if cuts else 0.0
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "violations": [],
        "snap_window_ms": round(window_s * 1000.0, 1),
        "chorus_aggression": aggression,
        "camera_cooldown_s": cooldown,
        "snapped_beats_count": snapped_count,
        "total_cuts": len(cuts),
        "intro_locked_beat_s": intro_locked,
        "outro_locked_beat_s": outro_locked,
        "cuts": cuts,
    }


def refine_two_pass_beat_action_anchors(
    anchors: Sequence[Dict[str, Any]],
    *,
    fps: int = 30,
) -> Dict[str, Any]:
    """2-Pass Coarse-to-Fine Beat-Action Anchor Refinement (1fps -> 24/30fps) landing peak action on the beat."""
    eff_fps = max(12, int(fps))
    refined: List[Dict[str, Any]] = []
    for item in anchors:
        clip_id = str(item.get("clip_id") or "clip")
        beat_s = float(item.get("beat_s", 0.0))
        slot_start_s = float(item.get("slot_start_s", 0.0))
        slot_dur_s = max(0.1, float(item.get("slot_duration_s", 1.0)))
        src_dur_s = max(slot_dur_s + 0.1, float(item.get("source_duration_s", 4.0)))
        coarse_s = float(item.get("coarse_action_s", 1.0))
        fine_s = float(item.get("fine_peak_action_s", coarse_s))

        offset_in_slot = max(0.0, min(slot_dur_s, beat_s - slot_start_s))
        ideal_trim = fine_s - offset_in_slot
        max_trim = max(0.0, src_dur_s - slot_dur_s - 0.08)
        clamped_trim = max(0.0, min(max_trim, ideal_trim))
        actual_peak_on_tl = slot_start_s + (fine_s - clamped_trim)
        frame_err = int(round((actual_peak_on_tl - beat_s) * eff_fps))
        refined.append(
            {
                "clip_id": clip_id,
                "beat_s": round(beat_s, 4),
                "coarse_action_s": round(coarse_s, 3),
                "fine_peak_action_s": round(fine_s, 4),
                "trim_start_s": round(clamped_trim, 4),
                "peak_offset_frames": int(round(offset_in_slot * eff_fps)),
                "frame_error": frame_err,
                "zero_stream_loop": True,
            }
        )
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "fps": eff_fps,
        "refined_count": len(refined),
        "anchors": refined,
    }


def prove_filtergraph_dry_run(
    filtergraph_expr: str,
    *,
    require_setsar_one: bool = True,
    require_bt709: bool = True,
    production_mode: str = "explainer_motion",
) -> Dict[str, Any]:
    """Static pre-encode FFmpeg filtergraph & sync prover validating SAR=1, BT.709,
    zero unsafe looping, and zero CPU minterpolate ghosting in Cinema_Action_Mode."""
    expr = str(filtergraph_expr or "")
    norm_mode = (
        "cinema_action"
        if str(production_mode or "").strip().lower() in ("cinema", "cinema_action", "action", "film")
        else "explainer_motion"
    )
    errors: List[str] = []
    if not expr.strip():
        errors.append("Empty filtergraph expression.")
    if require_setsar_one and "setsar=1" not in expr:
        errors.append("Missing explicit 'setsar=1' SAR lock guard in filtergraph.")
    if require_bt709 and "bt709" not in expr:
        errors.append("Missing explicit 'bt709' color-space/primaries/trc lock in filtergraph.")
    if "-stream_loop -1" in expr:
        errors.append("Forbidden '-stream_loop -1' detected inside visible B-roll filtergraph.")
    if "hflip" in expr and "arabic" in expr.lower():
        errors.append("Forbidden 'hflip' detected on Arabic signage filtergraph.")
    has_minterpolate = "minterpolate" in expr.lower()
    if norm_mode == "cinema_action" and has_minterpolate:
        errors.append(
            "FORBIDDEN_CPU_MINTERPOLATE_GHOSTING_IN_CINEMA: FFmpeg CPU 'minterpolate' causes "
            "double-blade ghosting and smeared sparks in Cinema_Action_Mode; deliver native 24fps "
            "cinema cadence or neural RIFE VFI instead."
        )
    return {
        "engine_version": ENGINE_VERSION,
        "production_mode": norm_mode,
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
        "verified_invariants": {
            "setsar_1": "setsar=1" in expr,
            "bt709": "bt709" in expr,
            "setpts_frame_lock": "setpts=N" in expr,
            "zero_cpu_minterpolate_in_cinema": not (norm_mode == "cinema_action" and has_minterpolate),
        },
    }


def build_subrange_preview_spec(
    from_s: float = 0.0,
    to_s: float = 10.0,
    *,
    preview_fps: int = 8,
    preview_scale: float = 0.25,
    cols: int = 6,
) -> Dict[str, Any]:
    """Build a <15s fast sub-range contact-sheet preview specification before launching full renders."""
    start_val = max(0.0, float(from_s))
    end_val = max(start_val + 0.5, float(to_s))
    fps_val = max(2, min(15, int(preview_fps)))
    scale_val = max(0.15, min(0.5, float(preview_scale)))
    total_samples = max(1, int(round((end_val - start_val) * fps_val)))
    return {
        "engine_version": ENGINE_VERSION,
        "from_s": round(start_val, 3),
        "to_s": round(end_val, 3),
        "preview_fps": fps_val,
        "preview_scale": scale_val,
        "cols": max(2, int(cols)),
        "estimated_frames": total_samples,
        "mandatory_before_full_render": True,
    }


def compile_chrono_era_progression_plan(
    eras: Sequence[Dict[str, Any]],
    *,
    grain_opacity: float = 0.12,
) -> Dict[str, Any]:
    """Validate ordered chronological era progression with unified 35mm grain and Super 8 != VHS lock."""
    errors: List[str] = []
    if not eras:
        errors.append("At least one chronological era is required.")
    if not (0.04 <= float(grain_opacity) <= 0.15):
        errors.append("Unifying 35mm film grain opacity must stay between 0.04 and 0.15.")
    for idx, era in enumerate(eras, start=1):
        artifacts = {str(a).lower() for a in (era.get("artifacts") or ())}
        if ("super8" in artifacts or "16mm" in artifacts) and ("vhs" in artifacts or "hi8" in artifacts):
            errors.append(f"Era #{idx} mixes Super 8/16mm with VHS/Hi8 inside a single era/shot.")
    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(errors) == 0,
        "era_count": len(eras),
        "unifying_35mm_grain_opacity": round(float(grain_opacity), 3),
        "errors": errors,
        "viewport_evolution_rule": "4:3 rounded viewfinder (evenodd cutout) -> multi-panel split -> expo.inOut full-screen",
    }


def route_per_clip_cst_and_high_fps(clips: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Route mixed SDR/HDR10 and high-FPS (240fps) clips cleanly without double tone-mapping."""
    routed: List[Dict[str, Any]] = []
    for clip in clips:
        is_hdr = bool(clip.get("is_hdr", False)) or str(clip.get("color_transfer", "")).lower() in ("smpte2084", "arib-std-b67")
        fps_val = float(clip.get("fps", 30.0))
        cst_mode = "hdr10_mobius_to_rec709" if is_hdr else "direct_sdr_rec709"
        routed.append(
            {
                "clip_id": str(clip.get("clip_id") or "clip"),
                "cst_mode": cst_mode,
                "native_high_fps_slowmo_eligible": fps_val >= 100.0,
                "sar_lock": "setsar=1",
            }
        )
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "clip_count": len(routed),
        "clips": routed,
    }


def audit_superfamily_and_license_safe_staging(
    font_files: Sequence[str],
    *,
    staged_in_project_only: bool = True,
) -> Dict[str, Any]:
    """Audit editorial 3-subfamily font staging (Display + Text + Sans) keeping licensed fonts out of public repos."""
    errors: List[str] = []
    if not staged_in_project_only:
        errors.append("Commercial or custom-licensed fonts must stay inside local Project_Assets/04_Typography/, never committed to public repos.")
    if not font_files:
        errors.append("No font files listed for staging audit.")
    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(errors) == 0,
        "staged_in_project_only": bool(staged_in_project_only),
        "font_count": len(font_files),
        "errors": errors,
    }


def plan_non_destructive_versioned_output(
    output_dir: Union[str, Path],
    base_stem: str = "reels_final",
    ext: str = ".mp4",
) -> Dict[str, Any]:
    """Compute the next non-destructive versioned output path (_v1, _v2, ...) without overwriting prior renders."""
    out_root = Path(output_dir)
    clean_ext = ext if ext.startswith(".") else f".{ext}"
    version = 1
    if (out_root / f"{base_stem}{clean_ext}").exists():
        version = 2
    while (out_root / f"{base_stem}_v{version}{clean_ext}").exists():
        version += 1
    target = out_root / f"{base_stem}_v{version}{clean_ext}"
    return {
        "engine_version": ENGINE_VERSION,
        "version_number": version,
        "next_output_path": str(target),
        "preserves_prior_renders": True,
    }


def _find_word_window_for_anchor(
    anchor: Dict[str, Any],
    word_timestamps: Sequence[Dict[str, Any]],
    start_idx: int,
) -> Tuple[Optional[float], Optional[float], int]:
    """Resolve spoken (start_s, end_s) for an anchor from explicit fields or ordered word timestamps."""
    if anchor.get("word_start_s") is not None:
        ws = float(anchor["word_start_s"])
        we = float(anchor["word_end_s"]) if anchor.get("word_end_s") is not None else ws + 0.35
        return ws, we, start_idx
    raw_word = str(anchor.get("anchor_word") or "").strip()
    target_norm = _normalize_arabic_plain(raw_word)
    if not target_norm:
        return None, None, start_idx
    tokens = target_norm.split()
    first_tok = tokens[0]
    for idx in range(start_idx, len(word_timestamps)):
        w_item = word_timestamps[idx]
        w_norm = _normalize_arabic_plain(str(w_item.get("word") or w_item.get("text") or ""))
        if not w_norm:
            continue
        if w_norm == first_tok or first_tok in w_norm or w_norm in first_tok:
            ws = float(w_item.get("start", w_item.get("start_s", 0.0)))
            we = float(w_item.get("end", w_item.get("end_s", ws + 0.35)))
            if len(tokens) > 1 and idx + len(tokens) - 1 < len(word_timestamps):
                last_item = word_timestamps[idx + len(tokens) - 1]
                we = float(last_item.get("end", last_item.get("end_s", we)))
            return ws, we, idx + 1
    return None, None, start_idx


def compile_word_anchored_edl_cuts(
    word_timestamps: Sequence[Dict[str, Any]],
    visual_anchors: Sequence[Dict[str, Any]],
    *,
    era_start_frame: int = 0,
    era_end_frame: int = 900,
    fps: int = 30,
    j_cut_lead_frames: int = 2,
    min_segment_frames: int = 24,
) -> Dict[str, Any]:
    """Compile contiguous voice-first EDL cut frames directly from measured spoken word timestamps."""
    eff_fps = max(12, int(fps))
    min_f = max(4, int(min_segment_frames))
    j_lead = max(0, int(j_cut_lead_frames))
    start_f = int(era_start_frame)
    end_f = int(era_end_frame)
    errors: List[str] = []

    if not visual_anchors:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "fps": eff_fps,
            "segments": [],
            "seg_frames_map": {},
            "errors": ["At least one visual anchor is required to compile a word-anchored EDL."],
        }
    if end_f <= start_f:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "fps": eff_fps,
            "segments": [],
            "seg_frames_map": {},
            "errors": [f"era_end_frame ({end_f}) must be greater than era_start_frame ({start_f})."],
        }

    resolved_starts: List[int] = []
    meta_rows: List[Dict[str, Any]] = []
    cursor = 0
    total_anchors = len(visual_anchors)

    for idx, anchor in enumerate(visual_anchors):
        seg_id = str(anchor.get("segment_id") or anchor.get("clip_id") or f"seg_{idx + 1:02d}")
        ws, we, cursor = _find_word_window_for_anchor(anchor, word_timestamps, cursor)
        if ws is None and idx > 0 and anchor.get("anchor_word"):
            errors.append(f"Segment '{seg_id}': anchor_word '{anchor.get('anchor_word')}' not found in word_timestamps.")

        if idx == 0:
            sf = start_f
        else:
            remaining_after = total_anchors - idx - 1
            raw_sf = int(round(ws * eff_fps)) - j_lead if ws is not None else resolved_starts[-1] + min_f
            lower_bound = resolved_starts[-1] + min_f
            upper_bound = end_f - min_f * (remaining_after + 1)
            sf = max(lower_bound, min(upper_bound, raw_sf)) if upper_bound >= lower_bound else lower_bound

        resolved_starts.append(sf)
        meta_rows.append(
            {
                "segment_id": seg_id,
                "clip_id": str(anchor.get("clip_id") or seg_id),
                "anchor_word": str(anchor.get("anchor_word") or ""),
                "word_start_s": round(ws, 4) if ws is not None else None,
                "word_end_s": round(we, 4) if we is not None else None,
                "has_upper_signage": bool(anchor.get("has_upper_signage", False)),
                "upper_hud_visible": bool(anchor.get("upper_hud_visible", False)),
            }
        )

    segments: List[Dict[str, Any]] = []
    seg_frames_map: Dict[str, List[int]] = {}
    for idx, row in enumerate(meta_rows):
        sf = resolved_starts[idx]
        ef = resolved_starts[idx + 1] if idx + 1 < len(resolved_starts) else end_f
        dur_f = ef - sf
        if dur_f < min_f:
            errors.append(f"Segment '{row['segment_id']}' duration {dur_f}f is below min_segment_frames ({min_f}f).")
        seg_entry: Dict[str, Any] = {
            "segment_id": row["segment_id"],
            "clip_id": row["clip_id"],
            "start_frame": sf,
            "end_frame": ef,
            "duration_frames": dur_f,
            "start_s": round(sf / float(eff_fps), 4),
            "end_s": round(ef / float(eff_fps), 4),
            "duration_s": round(dur_f / float(eff_fps), 4),
            "anchor_word": row["anchor_word"],
            "word_start_s": row["word_start_s"],
            "word_end_s": row["word_end_s"],
            "has_upper_signage": row["has_upper_signage"],
            "upper_hud_visible": row["upper_hud_visible"],
        }
        segments.append(seg_entry)
        seg_frames_map[row["segment_id"]] = [sf, ef]

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(errors) == 0,
        "fps": eff_fps,
        "j_cut_lead_frames": j_lead,
        "min_segment_frames": min_f,
        "segment_count": len(segments),
        "segments": segments,
        "seg_frames_map": seg_frames_map,
        "errors": errors,
    }


def audit_word_to_clip_semantic_sync(
    edl_segments: Sequence[Dict[str, Any]],
    word_timestamps: Optional[Sequence[Dict[str, Any]]] = None,
    *,
    fps: int = 30,
    max_onset_lag_s: float = 0.15,
    max_early_cutaway_s: float = 0.10,
    hardcoded_badge_count: int = 0,
    upper_hud_over_signage_count: int = 0,
) -> Dict[str, Any]:
    """Audit 1:1 semantic word-to-clip sync, dynamic badge binding, and upper-HUD signage yield."""
    eff_fps = max(12, int(fps))
    words = list(word_timestamps or ())
    violations: List[Dict[str, Any]] = []
    checked_count = 0
    counterpoint_exempt_count = 0
    max_lag = 0.0
    max_early = 0.0
    detected_hud = 0
    cursor = 0

    for idx, seg in enumerate(edl_segments):
        seg_id = str(seg.get("segment_id") or seg.get("scene_id") or seg.get("clip_id") or f"seg_{idx + 1:02d}")
        if seg.get("has_upper_signage") and seg.get("upper_hud_visible", False):
            detected_hud += 1
        if str(seg.get("sync_mode") or "").strip().lower() == "counterpoint_exempt":
            thesis = str(seg.get("subtext_tension_thesis") or "").strip()
            if not thesis:
                violations.append(
                    {
                        "code": "COUNTERPOINT_MISSING_SUBTEXT_THESIS",
                        "segment_id": seg_id,
                        "detail": f"Segment '{seg_id}' declares sync_mode='counterpoint_exempt' without subtext_tension_thesis.",
                    }
                )
            else:
                counterpoint_exempt_count += 1
            continue
        if seg.get("word_start_s") is None and not seg.get("anchor_word"):
            continue

        ws, we, cursor = _find_word_window_for_anchor(seg, words, cursor)
        if ws is None:
            violations.append(
                {
                    "code": "ANCHOR_WORD_TIMESTAMP_MISSING",
                    "segment_id": seg_id,
                    "detail": f"Segment '{seg_id}' declares anchor_word '{seg.get('anchor_word')}' without a matching timestamp.",
                }
            )
            continue

        checked_count += 1
        seg_start_s = float(seg["start_s"]) if seg.get("start_s") is not None else int(seg.get("start_frame", 0)) / float(eff_fps)
        seg_end_s = float(seg["end_s"]) if seg.get("end_s") is not None else int(seg.get("end_frame", 0)) / float(eff_fps)
        onset_lag_s = seg_start_s - ws
        early_cutaway_s = (we - seg_end_s) if we is not None else 0.0
        max_lag = max(max_lag, onset_lag_s)
        max_early = max(max_early, early_cutaway_s)

        if onset_lag_s > float(max_onset_lag_s):
            violations.append(
                {
                    "code": "SEMANTIC_CLIP_LATE_ARRIVAL",
                    "segment_id": seg_id,
                    "anchor_word": str(seg.get("anchor_word") or ""),
                    "onset_lag_s": round(onset_lag_s, 4),
                    "detail": (
                        f"Segment '{seg_id}' arrives {onset_lag_s:.3f}s after spoken anchor "
                        f"(max allowed {max_onset_lag_s:.2f}s)."
                    ),
                }
            )
        if early_cutaway_s > float(max_early_cutaway_s):
            violations.append(
                {
                    "code": "SEMANTIC_CLIP_PREMATURE_CUTAWAY",
                    "segment_id": seg_id,
                    "anchor_word": str(seg.get("anchor_word") or ""),
                    "early_cutaway_s": round(early_cutaway_s, 4),
                    "detail": (
                        f"Segment '{seg_id}' cuts away {early_cutaway_s:.3f}s before spoken anchor ends "
                        f"(max allowed {max_early_cutaway_s:.2f}s)."
                    ),
                }
            )

    if int(hardcoded_badge_count) > 0:
        violations.append(
            {
                "code": "HARDCODED_OVERLAY_BADGE_DRIFT_RISK",
                "count": int(hardcoded_badge_count),
                "detail": "Bind all stamps, ribbons, and lower-thirds dynamically to seg_frames[segment_id] instead of hardcoded frame ranges.",
            }
        )

    total_hud_occlusions = int(upper_hud_over_signage_count) + detected_hud
    if total_hud_occlusions > 0:
        violations.append(
            {
                "code": "UPPER_HUD_SIGNAGE_OCCLUSION",
                "count": total_hud_occlusions,
                "detail": "Suppress decorative upper-left/upper-third REC/PLAY HUD indicators whenever real architectural signage appears in the top 20% of the frame.",
            }
        )

    return {
        "engine_version": ENGINE_VERSION,
        "passed": len(violations) == 0,
        "checked_anchor_count": checked_count,
        "counterpoint_exempt_count": counterpoint_exempt_count,
        "max_onset_lag_s": float(max_onset_lag_s),
        "max_early_cutaway_s": float(max_early_cutaway_s),
        "max_measured_onset_lag_s": round(max_lag, 4),
        "max_measured_early_cutaway_s": round(max_early, 4),
        "hardcoded_badge_count": int(hardcoded_badge_count),
        "upper_hud_over_signage_count": total_hud_occlusions,
        "violation_count": len(violations),
        "violations": violations,
    }


def plan_silence_valley_thought_breaths(
    valley_measurements: Sequence[Dict[str, Any]],
    *,
    max_valley_rms: float = 0.0010,
    fade_ms: float = 24.0,
    min_breath_s: float = 0.20,
    max_breath_s: float = 0.45,
) -> Dict[str, Any]:
    """Approve documentary thought-breath silence insertions strictly at <= -60 dBFS digital-silence valleys."""
    rms_cap = max(1e-6, float(max_valley_rms))
    fade = max(10.0, float(fade_ms))
    approved: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []

    for idx, item in enumerate(valley_measurements):
        label = str(item.get("label") or item.get("id") or f"split_{idx + 1:02d}")
        ts_s = float(item.get("timestamp_s", 0.0))
        measured_rms = float(item.get("min_25ms_rms", 1.0))
        req_silence = float(item.get("insert_silence_s", 0.30))
        clamped_silence = max(float(min_breath_s), min(float(max_breath_s), req_silence))
        dbfs = round(20.0 * math.log10(max(1e-9, measured_rms)), 2)

        if measured_rms <= rms_cap:
            approved.append(
                {
                    "label": label,
                    "timestamp_s": round(ts_s, 4),
                    "min_25ms_rms": round(measured_rms, 6),
                    "valley_dbfs": dbfs,
                    "insert_silence_s": round(clamped_silence, 3),
                    "fade_ms": round(fade, 1),
                    "window_shape": "raised_cosine",
                }
            )
        else:
            rejected.append(
                {
                    "code": "MID_BREATH_SPLICE_REJECTED",
                    "label": label,
                    "timestamp_s": round(ts_s, 4),
                    "min_25ms_rms": round(measured_rms, 6),
                    "valley_dbfs": dbfs,
                    "detail": f"Measured valley RMS {measured_rms:.5f} ({dbfs} dBFS) exceeds digital-silence ceiling {rms_cap:.5f}.",
                }
            )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": len(rejected) == 0 and len(approved) > 0,
        "max_valley_rms": rms_cap,
        "max_valley_dbfs": round(20.0 * math.log10(rms_cap), 2),
        "fade_ms": round(fade, 1),
        "approved_count": len(approved),
        "rejected_count": len(rejected),
        "approved_splits": approved,
        "rejected_splits": rejected,
    }


def compute_active_speech_rms_match(
    reference_rms: float,
    patch_rms: float,
    *,
    min_gain: float = 0.72,
    max_gain: float = 1.38,
    active_sample_threshold: float = 0.015,
) -> Dict[str, Any]:
    """Compute bounded linear gain and dB delta matching an isolated TTS paragraph patch to reference active-speech RMS."""
    ref_v = float(reference_rms)
    pat_v = float(patch_rms)
    if ref_v <= 0.0 or pat_v <= 0.0:
        return {
            "engine_version": ENGINE_VERSION,
            "valid": False,
            "error": "Both reference_rms and patch_rms must be strictly positive active-speech RMS values.",
        }
    raw_gain = ref_v / pat_v
    clamped_gain = max(float(min_gain), min(float(max_gain), raw_gain))
    gain_db = 20.0 * math.log10(clamped_gain)
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "active_sample_threshold": float(active_sample_threshold),
        "raw_gain_linear": round(raw_gain, 5),
        "gain_linear": round(clamped_gain, 5),
        "gain_db": round(gain_db, 3),
        "clamped": abs(clamped_gain - raw_gain) > 1e-9,
        "isolated_island_gap_min_s": 1.5,
        "requires_065x_microscope": True,
    }


def build_split_bus_mastering_spec(
    *,
    bg_lowpass_hz: int = 13500,
    target_lufs: float = -14.0,
    true_peak_dbtp: float = -1.2,
    audio_remux_aac_kbps: int = 256,
    suppress_upper_hud_on_signage: bool = True,
) -> Dict[str, Any]:
    """Return the v21.0.1 Split-Bus Broadcast Mastering, Full-Res Curation & Lossless -c:v copy Audio Remux spec."""
    lp_hz = max(8000, min(18000, int(bg_lowpass_hz)))
    aac_k = max(192, min(320, int(audio_remux_aac_kbps)))
    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "vo_bus": {
            "ffmpeg_filter": "adeclick=w=25:o=75:t=2.5",
            "vo_lowpass_banned": True,
            "preserves_arabic_sibilants_hz": "5000-12000",
        },
        "background_bus": {
            "ffmpeg_filter": f"adeclick=w=25:o=75:t=2.5,lowpass=f={lp_hz}:poles=2",
            "bg_lowpass_hz": lp_hz,
        },
        "envelope_and_noise_floor": {
            "gain_window": "raised_cosine",
            "step_gain_np_where_banned": True,
            "min_active_speech_bg_floor_dbfs": -39.5,
            "target_lufs": round(float(target_lufs), 2),
            "true_peak_dbtp": round(float(true_peak_dbtp), 2),
        },
        "qa_measurement_contract": {
            "undecimated_pcm_sample_rate_hz": 48000,
            "decimated_pcm_slice_banned": True,
            "dual_pass_asr_reference": "timeline_paced_vo_stem",
        },
        "pre_script_visual_curation": {
            "contact_sheet_index_map_only": True,
            "require_full_res_hero_frame_before_naming": True,
            "long_clip_threshold_s": 10.0,
            "long_clip_sample_fractions": [0.15, 0.50, 0.85],
            "suppress_upper_hud_on_signage": bool(suppress_upper_hud_on_signage),
        },
        "lossless_audio_only_remux": {
            "enabled": True,
            "video_codec": "copy",
            "audio_codec": "aac",
            "audio_bitrate_kbps": aac_k,
            "sample_rate_hz": 48000,
            "command_template": (
                "ffmpeg -y -i video_verified.mp4 -i master_48k.wav "
                f"-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a {aac_k}k -ar 48000 -movflags +faststart output_remux.mp4"
            ),
        },
    }


_CINEMA_ACTION_KEYWORDS: Tuple[str, ...] = (
    "cinema",
    "short film",
    "movie",
    "action",
    "sword",
    "duel",
    "combat",
    "sci-fi",
    "scifi",
    "fantasy",
    "odyssey",
    "trailer",
    "drama",
    "epic film",
    "فيلم",
    "فلم",
    "سينما",
    "قتال",
    "سيوف",
    "مبارزة",
    "أكشن",
    "اكشن",
    "خيال علمي",
    "فنتازيا",
    "الأوديسة",
    "الاوديسة",
    "ملحمة",
)

_EXPLAINER_MOTION_KEYWORDS: Tuple[str, ...] = (
    "explainer",
    "tutorial",
    "slides",
    "presentation",
    "capstone",
    "saas",
    "ui demo",
    "bento",
    "infographic",
    "reel promo",
    "شرح",
    "تعليمي",
    "عرض تقديمي",
    "تخرج",
    "انفوجرافيك",
    "إعلان",
)

_CINEMA_ALLOWED_ARTCRAFT_APPS: Tuple[str, ...] = (
    "lightcraft",
    "photocraft",
    "effectcraft",
    "texturecraft",
    "materialcraft",
    "stencilcraft",
    "soundcraft",
    "filmcraft",
)

_CINEMA_BANNED_ARTCRAFT_APPS: Tuple[str, ...] = (
    "deckcraft",
    "figcraft",
    "designcraft",
    "cadcraft",
)

_EXPLAINER_ALL_ARTCRAFT_APPS: Tuple[str, ...] = (
    "photocraft",
    "vectorcraft",
    "filmcraft",
    "lightcraft",
    "pdfcraft",
    "effectcraft",
    "designcraft",
    "wordcraft",
    "soundcraft",
    "deckcraft",
    "gridcraft",
    "anicraft",
    "figcraft",
    "texturecraft",
    "materialcraft",
    "cadcraft",
    "stencilcraft",
    "craft-anything",
)

_GORE_SCRUB_PATTERNS: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b(blood|bloody|gore|gory|visceral gore|splatter)\b", re.I), "bright molten golden sparks"),
    (re.compile(r"\b(kill|killing|murder|slaughter|decapitate|behead|stab|stabbing|impale)\b", re.I), "parry and deflect"),
    (re.compile(r"\b(violent|brutal|savage|deadly)\b", re.I), "intense athletic choreographed"),
    (re.compile(r"\b(slash\s+flesh|cut\s+body|wound|bleeding)\b", re.I), "clash steel blades"),
)


def route_production_mode_and_best_tool(
    brief: str,
    *,
    explicit_mode: Optional[str] = None,
) -> Dict[str, Any]:
    """Classify strict Mode Separation (Cinema_Action_Mode vs Explainer_Motion_Mode), ArtCraft scoping,
    Best-Tool-First mandate, Mandatory Motion Pipeline & VFX-without-CG optical compositing spec (v21.0.1)."""
    text_low = str(brief or "").strip().lower()
    if explicit_mode:
        norm = str(explicit_mode).strip().lower()
        mode = "cinema_action" if norm in ("cinema", "cinema_action", "action", "film") else "explainer_motion"
    else:
        cin_hits = sum(1 for kw in _CINEMA_ACTION_KEYWORDS if kw in text_low)
        exp_hits = sum(1 for kw in _EXPLAINER_MOTION_KEYWORDS if kw in text_low)
        mode = "cinema_action" if (cin_hits > 0 and cin_hits >= exp_hits) else "explainer_motion"

    if mode == "cinema_action":
        return {
            "engine_version": ENGINE_VERSION,
            "production_mode": "cinema_action",
            "mode_label": "Cinema_Action_Mode",
            "best_tool_first_law": True,
            "shortcuts_banned": True,
            "mandatory_motion_engines": [
                "google_flow_i2v_f2l_ingredients_omni_1_2_or_veo_3_1",
                "comfyui_local_wan2_2_a14b_i2v_f2l",
                "blender_5_3_real_rigged_physics_or_matchmoved_3d_agx",
            ],
            "fallback_chain": {
                "primary": "google_flow_i2v_f2l_ingredients_omni_1_2_or_veo_3_1",
                "fallback_1_auto": "comfyui_local_wan2_2_a14b_i2v_f2l",
                "fallback_1_bridge_script": "scripts/comfyui_video_bridge.py",
                "fallback_1_workflow_template": "templates/wan22_i2v_f2l_api.template.json",
                "fallback_1_triggers": [
                    "google_flow_safety_filter_block_on_combat_or_action",
                    "free_unrestricted_local_cinema_generation_requested",
                ],
                "fallback_2": "blender_5_3_real_rigged_physics_or_matchmoved_3d_agx",
            },
            "banned_motion_shortcuts": [
                "ken_burns_static_photo_zoom",
                "ffmpeg_zoompan_on_still",
                "pil_image_transform_affine_slide",
                "flat_single_plane_blender_character_photo",
                "ffmpeg_cpu_minterpolate_mci_on_combat",
                "cross_scene_f2l_keyframe_morph",
                "unsynced_phantom_character_talking_under_vo",
            ],
            "recommended_cinema_fps": 24,
            "f2l_continuity_contract": "SINGLE_CAMERA_SAME_ACTOR_COUNT_ONLY_ELSE_I2V_PLUS_HARD_CUT",
            "character_speech_contract": {
                "mandatory_shot_speech_modes": [
                    "offscreen_narrator",
                    "mos_silent_action",
                    "onscreen_character_dialogue",
                ],
                "gate_m_anti_phantom_talking": True,
                "zero_audio_frankenstein_law": True,
            },
            "allowed_artcraft_apps": list(_CINEMA_ALLOWED_ARTCRAFT_APPS),
            "banned_artcraft_apps": list(_CINEMA_BANNED_ARTCRAFT_APPS),
            "banned_visual_constructs": [
                "exploded_3d_layer_stack",
                "powerpoint_breakdown_slide",
                "karaoke_bounce_underline_bar_ge_68px",
                "identity_lock_badge",
                "turnaround_debug_medallion",
                "safe_zone_guide_overlay",
                "isolated_primitive_torus_demo",
            ],
            "subtitle_policy": {
                "combat_action_frame_clean": True,
                "burn_karaoke_during_action": False,
                "opening_closing_film_title_allowed": True,
                "external_srt_required": True,
                "optional_subtle_cinema_subtitle_px": [42, 46],
            },
            "vfx_without_cg_spec": {
                "atmospheric_rain_mist_smoke_blend": "screen_with_zero_crushed_blacks",
                "luminous_sparks_embers_blend": "add_linear_dodge_clip_guarded",
                "optical_halation": "eroded_highlight_only_multiscale_red_orange_blur",
                "edge_integration": "luminance_gated_lightwrap_fgblur_1_diffuse_15",
                "final_grain_match": "soft_light_35mm_scanned_grain_unified_last_pass",
            },
            "gate_s_contract": {
                "stage_s1_timing": "PRE_VFX_RAW_CLIPS_BEFORE_RAIN_SPARKS_OR_GRAIN",
                "stage_s2_timing": "POST_MASTER_CLEAN_FRAME_AND_PRE_VFX_LINKAGE",
                "vo_production_speed": 1.0,
                "microscope_065x_qa_only": True,
            },
        }

    return {
        "engine_version": ENGINE_VERSION,
        "production_mode": "explainer_motion",
        "mode_label": "Explainer_Motion_Mode",
        "best_tool_first_law": True,
        "shortcuts_banned": True,
        "mandatory_motion_engines": [
            "remotion_v4_or_hyperframes_harfbuzz_seek_t",
            "blender_5_3_25d_parallax_or_exploded_3d_stack",
            "google_flow_broll_when_needed",
        ],
        "banned_motion_shortcuts": ["raw_unanimated_slide_dump"],
        "allowed_artcraft_apps": list(_EXPLAINER_ALL_ARTCRAFT_APPS),
        "banned_artcraft_apps": [],
        "banned_visual_constructs": [
            "identity_lock_badge",
            "safe_zone_guide_overlay",
            "debug_watermark",
        ],
        "subtitle_policy": {
            "combat_action_frame_clean": False,
            "burn_karaoke_during_action": True,
            "harfbuzz_karaoke_px": [68, 96],
            "external_srt_required": True,
        },
        "vfx_without_cg_spec": None,
        "gate_s_contract": {
            "stage_s1_timing": "OPTIONAL_FOR_LIVE_BROLL",
            "stage_s2_timing": "POST_MASTER_NO_DEBUG_BADGES",
            "vo_production_speed": 1.0,
            "microscope_065x_qa_only": True,
        },
    }


def build_combat_stunt_prompt_variants(raw_prompt: str) -> Dict[str, Any]:
    """Generate 3 escalating PG-13 Hollywood Stunt Choreography variants for Google Flow combat
    safety-filter resilience, plus a rigged/physics Blender 5.3+ 3D fallback (never static photos)."""
    cleaned = str(raw_prompt or "").strip()
    scrubbed_terms: List[str] = []
    for pat, repl in _GORE_SCRUB_PATTERNS:
        if pat.search(cleaned):
            scrubbed_terms.append(pat.pattern)
            cleaned = pat.sub(repl, cleaned)
    base = cleaned or "Two armored heroes performing a fantasy swordsmanship parry on a rain-wet ship deck in a storm."

    variants = [
        {
            "attempt": 1,
            "variant_id": "variant_1_athletic_stunt_clash",
            "prompt": (
                f"{base} Choreographed PG-13 Hollywood fantasy stunt swordsmanship, athletic footwork and clean steel blade "
                "parry deflecting in midair with bright molten golden sparks and wind-driven sea spray, 180-degree cinema axis, "
                "two natural hands firmly on each sword hilt, photorealistic live-action anamorphic adventure film, no blood, no gore, no injury, no text."
            ),
        },
        {
            "attempt": 2,
            "variant_id": "variant_2_defensive_blade_lock_sparks",
            "prompt": (
                "Cinematic live-action fantasy adventure sequence on a rain-soaked ancient ship deck at twilight. "
                "Two armored stage-combat stunt performers cross and lock ornamental bronze and dark-iron broadswords in a dramatic defensive guard; "
                "bright golden sparks cascade from the vibrating steel crossguards while dark storm waves roll behind them, "
                "dynamic handheld cinema push-in, clean athletic stunt choreography, PG-13 theatrical action, zero blood, zero injury, zero text."
            ),
        },
        {
            "attempt": 3,
            "variant_id": "variant_3_wide_theatrical_choreography",
            "prompt": (
                "Wide epic theatrical adventure shot of an ancient wooden vessel sailing through storm lightning. "
                "Two costumed fantasy heroes in bronze and obsidian armor execute a grand theatrical swordsmanship salute and crossed-blade clash "
                "illuminated by lightning and golden metallic sparks, sweeping anamorphic crane camera movement, billowing storm cloaks and crashing ocean mist, "
                "family-safe epic cinema choreography, no violence, no blood, no text."
            ),
        },
    ]
    return {
        "engine_version": ENGINE_VERSION,
        "max_flow_stunt_retries": 3,
        "scrubbed_trigger_count": len(scrubbed_terms),
        "variants": variants,
        "fallback_engine": "comfyui_local_wan2_2_a14b_i2v_f2l",
        "fallback_1_engine": "comfyui_local_wan2_2_a14b_i2v_f2l",
        "fallback_1_bridge": "scripts/comfyui_video_bridge.py",
        "fallback_2_engine": "blender_5_3_rigged_3d_physics_never_static_image",
        "static_photo_fallback_banned": True,
    }


def route_character_dialogue_and_lipsync_plan(
    speech_mode: str = "offscreen_narrator",
    *,
    speakers: Optional[Sequence[Dict[str, Any]]] = None,
    engine_preference: str = "auto",
) -> Dict[str, Any]:
    """Route Gate M Character Speech, Anti-Phantom-Talking & Multi-Character Lip-Sync contract."""
    norm_mode = str(speech_mode or "offscreen_narrator").strip().lower()
    allowed_modes = ("offscreen_narrator", "mos_silent_action", "onscreen_character_dialogue")
    if norm_mode not in allowed_modes:
        raise ValueError(f"Unsupported speech_mode '{speech_mode}'; expected one of {allowed_modes}.")

    if norm_mode in ("offscreen_narrator", "mos_silent_action"):
        return {
            "engine_version": ENGINE_VERSION,
            "valid": True,
            "speech_mode": norm_mode,
            "gate_m_mode": "anti_phantom_talking",
            "lip_sync_required": False,
            "zero_audio_frankenstein_law": True,
            "character_mouth_policy": "CLOSED_CLENCHED_SILENT_ACTION",
            "positive_prompt_guard": (
                "closed mouth, firmly clenched jaw, stoic silent facial expression, zero lip movement"
            ),
            "negative_prompt_guard": (
                "talking, speaking, moving lips, mouth opening and closing, dialogue, "
                "chattering jaw, singing, unsynced lip movement"
            ),
            "audit_function": "audit_character_mouth_speech_lock",
        }

    pref = str(engine_preference or "auto").strip().lower()
    engine_map = {
        "google_flow": "google_flow_ingredients_character_dialogue",
        "local_comfyui": "aistudio_multispeaker_tts_plus_comfyui_wan22_s2v_or_latentsync_or_musetalk",
        "blender_3d": "blender_5_3_rigged_48khz_phoneme_mouth_rig",
    }
    selected_engine = engine_map.get(pref, "google_flow_ingredients_character_dialogue")
    speaker_list: List[Dict[str, Any]] = []
    raw_speakers = list(speakers or [])
    if not raw_speakers:
        raw_speakers = [
            {"speaker_id": "char_a", "voice_profile": "deep_hero_baritone", "dialect": "CLASSICAL_FUSHA"},
            {"speaker_id": "char_b", "voice_profile": "rival_commander_tenor", "dialect": "CLASSICAL_FUSHA"},
        ]
    for idx, sp in enumerate(raw_speakers, start=1):
        speaker_list.append(
            {
                "speaker_id": str(sp.get("speaker_id") or f"speaker_{idx:02d}"),
                "voice_profile": str(sp.get("voice_profile") or "distinct_actor_voice"),
                "dialect": str(sp.get("dialect") or "CLASSICAL_FUSHA"),
                "requires_065x_phoneme_microscope": True,
                "production_vo_speed": 1.0,
            }
        )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "speech_mode": "onscreen_character_dialogue",
        "gate_m_mode": "audio_locked_lipsync_correlation",
        "lip_sync_required": True,
        "zero_audio_frankenstein_law": True,
        "character_mouth_policy": "FRAME_LOCKED_AUDIO_DRIVEN_LIP_SYNC",
        "selected_engine": selected_engine,
        "fallback_lipsync_chain": [
            "google_flow_ingredients_character_dialogue",
            "aistudio_multispeaker_tts_plus_comfyui_wan22_s2v_or_latentsync_or_musetalk",
            "blender_5_3_rigged_48khz_phoneme_mouth_rig",
        ],
        "tts_voice_engine": "aistudio_gemini_3_8_flash_multispeaker_tts",
        "speaker_count": len(speaker_list),
        "speakers": speaker_list,
        "audit_function": "audit_character_mouth_speech_lock",
    }
