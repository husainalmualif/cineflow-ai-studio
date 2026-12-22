#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CineFlow AI Studio v15.0.0 — 15-Dialect Creator Energy & Anti-Cliché Storytelling Engine
(`storytelling_and_dialect_energy.py`).

100% Pure Python 3.9+ standard library (`Apache-2.0` clean-room implementation).
Project-agnostic and location-agnostic Arabic/bilingual creator script linter,
15-dialect regional register registry, and 4-act sensory storytelling blueprint compiler.

Core Exports:
- `ENGINE_VERSION`: Semantic version string (`"15.0.0"`).
- `DIALECT_CREATOR_REGISTERS`: Registry of 15 Arab regional dialects with phonology notes,
  energetic spoken connectors, interactive CTA templates, brochure-to-dialect swaps, and
  Gemini 3.8 Flash TTS conversational style prompts.
- `BANNED_CLICHE_PATTERNS`: 54 overused Arabic & English social-media/brochure clichés
  paired with concrete sensory replacement coaching.
- `lint_anti_cliche_and_creator_energy(...)`: Harakat-tolerant cliché & brochure detector
  with interactive creator energy scoring (`0..100`) and Arabic rewrite directives.
- `build_interactive_creator_script_blueprint(...)`: Non-cliché 4-act spoken structure
  (Curiosity/POV Interruption -> Sensory Discovery -> Live Micro-Detail & Nat-Sound Breath
  -> Interactive Comment Challenge CTA) with automatic self-lint verification.
- `main(...)`: CLI entry point supporting `lint`, `dialects`, and `blueprint`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

ENGINE_VERSION: str = "15.0.0"

_HARAKAT_AND_TATWEEL_RE = re.compile(r"[\u0610-\u061A\u0640\u064B-\u065F\u0670\u06D6-\u06ED]")
_ARABIC_LETTER_RE = re.compile(r"[\u0621-\u064A\u0671-\u06D3]")
_WHITESPACE_RE = re.compile(r"\s+")
_DIGIT_RE = re.compile(r"[0-9\u0660-\u0669]+")

CONVERSATIONAL_CONTENT_TYPES: Set[str] = {
    "event_reel",
    "street_food",
    "vlog",
    "marketing_reel",
    "social_reel",
    "short_form",
    "lifestyle_reel",
    "product_demo",
}

FORMAL_CONTENT_TYPES: Set[str] = {
    "documentary",
    "academic",
    "formal_news",
    "institutional",
}


# ---------------------------------------------------------------------------
# 1. 15-Dialect Regional Creator Register Registry
# ---------------------------------------------------------------------------

DIALECT_CREATOR_REGISTERS: Dict[str, Dict[str, Any]] = {
    "SAUDI_NAJDI": {
        "label_ar": "اللهجة السعودية النجدية",
        "region_en": "Riyadh, Qassim & Central Saudi Arabia",
        "phonology_notes": (
            "Realize ق as voiced velar [g] (قال -> گال); keep crisp consonant gemination "
            "(Shadda) in words like توّنا and الصدق; retain confident, measured mid-pitch cadence "
            "with quick upbeat turns on reactions; soften word-final feminine endings to -ah "
            "instead of Fusha -tun/-ti."
        ),
        "energetic_connectors": [
            "وش رايكم",
            "وش السالفة",
            "يا طويل العمر",
            "الصدق",
            "توّنا",
            "لا تشيل هم",
            "يبي لها",
            "وش دعوة",
            "أبشر",
            "حيل",
            "من جدك",
            "والله يا هو",
        ],
        "interactive_cta_templates": [
            "الصدق وش تختارون بين {option_a} ولا {option_b}؟ اكتب لي تحت بالتعليقات!",
            "منشن خويك اللي لازم يشوف {topic} الحين، وقل لي كم تعطيه من ١٠؟",
            "لو كنت مكاني أي واحد تبدأ فيه؟ اكتب لي رأيك بالتعليقات وخلنا نشوف الأغلبية!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "قعدة حية تفتح النفس من أول خطوة",
            "تجربة استثنائية": "شي الصدق يفرق معك من أول لحظة",
            "مرحبا بكم في": "حياكم شوفوا وش لقينا اليوم في",
            "لا تفوتوا الفرصة": "لا تخليها تفوتك، الحق عليها قبل الزحمة",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Energetic Saudi Najdi creator voice: confident, warm, "
            "smiling conversational Riyadh cadence; pronounce ق as natural voiced [g], crisp "
            "shadda emphasis, brisk upbeat phrasing with natural micro-breaths; zero formal "
            "MSA newsreader tone and zero Fusha case endings."
        ),
    },
    "SAUDI_HIJAZI": {
        "label_ar": "اللهجة السعودية الحجازية",
        "region_en": "Jeddah, Makkah, Madinah & Western Saudi Arabia",
        "phonology_notes": (
            "Melodic, friendly urban coastal rhythm; ق often realized as voiced [g] in casual "
            "verbs (گال) and ث softens to [t/s] in everyday speech (كتير/اتنين); light playful "
            "upward inflection on curiosity hooks; relaxed natural pauses without rigid MSA endings."
        ),
        "energetic_connectors": [
            "دحين",
            "إيش رايكم",
            "يا سيدي",
            "مرّة",
            "من جد",
            "سيبك",
            "على طول",
            "عشان كدا",
            "بصراحة كدا",
            "خلينا نشوف",
            "يا واد",
            "فين",
        ],
        "interactive_cta_templates": [
            "دحين قولي بصراحة: تختار {option_a} ولا {option_b}؟ اكتب لي بالتعليقات!",
            "منشن صاحبك اللي تحس {topic} على جوه، وقولولي كم تعطوه من ١٠؟",
            "لو جيت هنا أول شي تجربه إيش حيكون؟ اكتب لي تحت وخلينا نشوف!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو حيوي مرّة يخليك ما تبغى تمشي",
            "تجربة استثنائية": "شي من جد غير وبتحس بالفرق على طول",
            "مرحبا بكم في": "يا هلا شوفوا دحين إيش اكتشفنا في",
            "لا تفوتوا الفرصة": "لا تفوتها على نفسك، جربها دحين",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Upbeat Saudi Hijazi creator voice: warm, melodic Jeddah "
            "conversational flow, lively friendly smile in the voice, expressive rising pitch "
            "on questions, brisk authentic phrasing with natural pauses; never stiff MSA."
        ),
    },
    "SAUDI_SHARQAWI": {
        "label_ar": "اللهجة السعودية الشرقاوية",
        "region_en": "Dammam, Khobar, Al-Ahsa & Eastern Saudi Arabia",
        "phonology_notes": (
            "Warm Eastern coastal cadence; voiced [g] for ق and soft Gulf palatalization "
            "(ج -> ي in traditional lexical items like ريال); relaxed hospitable pacing that "
            "accelerates enthusiastically on sensory reveals; soften final vowels naturally."
        ),
        "energetic_connectors": [
            "يا جماعة الخير",
            "الحين",
            "شخباركم",
            "يبيله",
            "خوش",
            "عساكم على القوة",
            "ما قصرت",
            "جذي",
            "يا خوي",
            "مو صاحي",
            "ترى",
            "وش لونكم",
        ],
        "interactive_cta_templates": [
            "يا جماعة الخير أي واحد تختارون: {option_a} ولا {option_b}؟ اكتب لي بالتعليقات!",
            "منشن ربعك اللي يبيلهم طلعة على {topic}، وعلمني كم تعطيه من ١٠؟",
            "لو مكانك الحين تبدأ بأي واحد؟ اكتب لي تحت وخلنا نشوف ذوقكم!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "قعدة وجوّ حي يفتح النفس من أولها",
            "تجربة استثنائية": "شي خوش ومو صاحي من أول لقمة",
            "مرحبا بكم في": "حياكم الحين شوفوا وش قدامنا في",
            "لا تفوتوا الفرصة": "ترى يبيله تجربونه قبل لا يخلص",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Energetic Eastern Saudi (Sharqawi) creator voice: warm, "
            "welcoming coastal cadence with enthusiastic pitch lifts on discoveries, authentic "
            "Gulf [g] and conversational contractions, crisp breath timing, zero stiff MSA."
        ),
    },
    "BAHRAINI_URBAN_CREATOR": {
        "label_ar": "اللهجة الخليجية الساحلية الحضرية الإبداعية",
        "region_en": "Urban Coastal Gulf Island Dialect",
        "phonology_notes": (
            "Bright, warm, fast-engaging urban Bahraini coastal cadence; authentic voiced [g] "
            "for ق, palatalized ج -> ي in classic everyday words (يي / تيي), crisp consonant "
            "gemination in كلش and حار بحار, gentle musical drop on endings (-ah instead of "
            "Fusha -ti/-tu), and energetic smiling emphasis on discovery hooks."
        ),
        "energetic_connectors": [
            "يا جماعة شوفوا",
            "هني",
            "بروحها",
            "ترى طافكم",
            "حار بحار",
            "شلون",
            "وياك",
            "ربعك",
            "يبيله",
            "خوش",
            "كلش",
            "الكشخة",
            "طالعوا",
            "ما يتطوف",
        ],
        "interactive_cta_templates": [
            "اكتب لي بالتعليقات أي واحد تختار: {option_a} ولا {option_b}؟ ومنشن ربعك!",
            "ترى طافكم هالشي كلش! منشن ربعك اللي تبيهم وياك في {topic} وقولي كم تعطيه من ١٠؟",
            "شلون شفتوا اللقطة؟ اكتب لي تحت أي واحد جاز لك أكثر ولا تنسى تمنشن ربعك!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جوّ حيّ هني ما يتطوف كلش",
            "تجربة استثنائية": "شي خوش بروحها تسوى المشوار",
            "مرحبا بكم في": "يا جماعة شوفوا هني شلون الوضع في",
            "لا تفوتوا الفرصة": "ترى طافكم لو ما لحقتوا عليه حار بحار",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — High-energy Urban Bahraini creator voice: warm, bright, "
            "authentic conversational delivery with smiling momentum, brisk natural tempo, "
            "faithful Bahraini phonology (voiced [g], crisp gemination on كلش, natural soft "
            "pauses, zero Fusha case endings or formal presenter stiffness)."
        ),
    },
    "KUWAITI": {
        "label_ar": "اللهجة الكويتية",
        "region_en": "Kuwait City & Urban Kuwait",
        "phonology_notes": (
            "Expressive, punchy, slightly theatrical conversational pace; iconic ك -> چ in "
            "words like چذي and ج -> ي in ياي; crisp energetic reactions (صج / وايد / شنو هذا) "
            "with animated pitch swings that hold short-form viewer attention."
        ),
        "energetic_connectors": [
            "شنو هذا",
            "شدعوة",
            "صج",
            "وايد",
            "يا معود",
            "يبه",
            "اشلونكم",
            "چذي",
            "تو الناس",
            "ماكو",
            "خوش شي",
            "من صجك",
        ],
        "interactive_cta_templates": [
            "صج عاد، أي واحد تختارون: {option_a} ولا {option_b}؟ اكتب لي بالتعليقات!",
            "منشن ربعك اللي يحبون {topic} وقولولي شنو أكثر شي شدكم من ١٠؟",
            "لو مكانك چذي تختار أي واحد؟ اكتب لي تحت وخلنا نشوف ردكم!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو وايد حلو وماكو مثله بالصج",
            "تجربة استثنائية": "خوش شي يبه، صج يفرق عن الباجي",
            "مرحبا بكم في": "اشلونكم! شوفوا شنو هذا اللي لقيناه في",
            "لا تفوتوا الفرصة": "شدعوة لا يطوفك، جربه الحين",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Energetic Kuwaiti creator voice: fast, expressive, "
            "playful conversational delivery with authentic Kuwaiti [ch] in چذي and bright "
            "emphasis on صج and وايد, natural laugh-in-voice warmth, zero formal newsreader stiffness."
        ),
    },
    "QATARI": {
        "label_ar": "اللهجة القطرية",
        "region_en": "Doha & Urban Qatar",
        "phonology_notes": (
            "Confident, warm, polished Doha coastal cadence; voiced [g] for ق and soft Gulf "
            "ج -> ي in everyday expressions; balanced enthusiastic energy that sounds charismatic "
            "and trustworthy without drifting into robotic corporate MSA."
        ),
        "energetic_connectors": [
            "شخباركم",
            "يا الربع",
            "ما عليك زود",
            "كفو",
            "لبيه",
            "صج",
            "الحين",
            "يبيله",
            "وايد حلو",
            "عجيب",
            "شوفوا هالشي",
            "مرتب",
        ],
        "interactive_cta_templates": [
            "يا الربع أي واحد تختارون: {option_a} ولا {option_b}؟ اكتب لي تحت بالتعليقات!",
            "منشن اللي تبيه معاك في {topic}، وقل لي كم تعطيه من ١٠؟",
            "شوفوا هالشي وقولولي صج أي واحد يستاهل التجربة أول؟ اكتب لي بالتعليقات!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو مرتب وحيوي وايد حلو من أول دقيقة",
            "تجربة استثنائية": "شغل عجيب ومرتب يفرق معك صج",
            "مرحبا بكم في": "شخباركم يا الربع! شوفوا هالشي الحين في",
            "لا تفوتوا الفرصة": "يبيله تمرون عليه قبل لا تخلص الزحمة",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Charismatic Qatari creator voice: warm, poised yet "
            "lively Doha conversational tone, natural Gulf [g], clear enthusiastic pacing, "
            "friendly micro-pauses before punchlines, zero stiff MSA brochure inflection."
        ),
    },
    "EMIRATI": {
        "label_ar": "اللهجة الإماراتية (الرمسة)",
        "region_en": "Abu Dhabi, Dubai, Sharjah & UAE",
        "phonology_notes": (
            "Distinct Emirati الرمسة phonology: ج -> ي in everyday words (يديد / مسيد / ريال), "
            "ك -> چ in چيف, authentic affirmative هيه instead of أيوة, and lively hospitable "
            "cadence with crisp upward energy on visual reveals."
        ),
        "energetic_connectors": [
            "اشحالكم",
            "هيه",
            "غاوي",
            "يا ريال",
            "فالك طيب",
            "مرحبا الساع",
            "چيف حالكم",
            "وايد غاوي",
            "يديد",
            "شو ها",
            "ما يقصر",
            "طرشلي",
        ],
        "interactive_cta_templates": [
            "اشحالكم خبروني أي واحد تختارون: {option_a} ولا {option_b}؟ اكتب لي بالتعليقات!",
            "طرشه لربيعك اللي يحب {topic} وقولولي كم تعطونه من ١٠؟",
            "شو ها الزين؟ اكتب لي تحت لو مكانك تبدأ بأي واحد، وفالك طيب!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو وايد غاوي وحيوي من أول لقطة",
            "تجربة استثنائية": "شي يديد وغاوي يفرق عن كل شي شفته",
            "مرحبا بكم في": "مرحبا الساع! تعالوا شوفوا شو ها اللي في",
            "لا تفوتوا الفرصة": "هيه لا يطوفك، مر عليه وجربه اليوم",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Energetic Emirati creator voice: vibrant, hospitable "
            "Al-Ramsa conversational cadence, authentic ج->ي (يديد/ريال) and چيف shifts, "
            "warm upbeat tempo, crisp natural breathing, zero formal MSA stiffness."
        ),
    },
    "OMANI": {
        "label_ar": "اللهجة العمانية",
        "region_en": "Muscat, Nizwa, Salalah & Oman",
        "phonology_notes": (
            "Clear, warm, courteous Omani intonation with distinctive interrogative مو and "
            "temporal تو; preserves clear consonant articulation (ق or regional [g]) with "
            "friendly, genuine storytelling energy that builds strong viewer trust."
        ),
        "energetic_connectors": [
            "مو الأخبار",
            "حياكم",
            "مو رايكم",
            "غاوي واجد",
            "واجد",
            "تو",
            "أحسنت",
            "شوفوا تو",
            "زين واجد",
            "خلونا نشوف",
            "هين",
            "كيف الحال",
        ],
        "interactive_cta_templates": [
            "مو رايكم تو؟ تختارون {option_a} ولا {option_b}؟ اكتب لي بالتعليقات!",
            "منشن ربعك اللي يحبون {topic} وقولولي كم تعطوه من ١٠؟",
            "شوفوا تو هالفرق، واكتب لي تحت أي واحد جاز لك أكثر!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو غاوي واجد ويريّح النفس من أول لحظة",
            "تجربة استثنائية": "شي زين واجد وتلاحظ فرقه تو",
            "مرحبا بكم في": "حياكم مو الأخبار! شوفوا تو اللي قدامنا في",
            "لا تفوتوا الفرصة": "لا يطوفكم، جربوه تو قبل الزحمة",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Warm, engaging Omani creator voice: genuine Muscat "
            "conversational rhythm, clear friendly articulation on مو and تو and واجد, "
            "upbeat hospitable energy with crisp pauses, zero robotic MSA narration."
        ),
    },
    "GULF_COASTAL": {
        "label_ar": "اللهجة الخليجية البيضاء الساحلية",
        "region_en": "Pan-Gulf Coastal Neutral Register",
        "phonology_notes": (
            "Broadly intelligible pan-Gulf coastal register bridging GCC audiences; natural "
            "voiced [g] for ق, soft conversational endings (-ah), crisp energetic pacing "
            "without heavy hyper-local slang barriers or stiff MSA brochure phrasing."
        ),
        "energetic_connectors": [
            "شحالكم",
            "شخباركم",
            "الحين",
            "جذي",
            "يا خويي",
            "عيل",
            "تراها",
            "خلكم وياي",
            "شوفوا الفرق",
            "يبيله تجربة",
            "ما عليه كلام",
            "كلش حلو",
        ],
        "interactive_cta_templates": [
            "الحين اكتب لي بالتعليقات أي واحد تختار: {option_a} ولا {option_b}؟",
            "منشن ربعك اللي تبيهم معاك في {topic}، وعلمني كم تعطيه من ١٠؟",
            "شوفوا الفرق وقولولي تحت: أي واحد تبدأ فيه لو جيت هنا؟",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو حيوي ما عليه كلام من أول ثانية",
            "تجربة استثنائية": "شي كلش حلو ويفرق معك من أول تجربة",
            "مرحبا بكم في": "شحالكم! خلكم وياي وشوفوا اللي يصير في",
            "لا تفوتوا الفرصة": "عيل لا تخليه يطوفك، يبيله تجربة اليوم",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Energetic pan-Gulf coastal creator voice: warm, "
            "relatable, modern GCC conversational delivery with voiced [g], lively curiosity "
            "inflection, crisp micro-breaths, zero stiff MSA presenter cadence."
        ),
    },
    "IRAQI": {
        "label_ar": "اللهجة العراقية",
        "region_en": "Baghdad, Basra & Urban Iraq",
        "phonology_notes": (
            "Rich Mesopotamian cadence with vivid expressive peaks; voiced [g] for ق (گلب), "
            "affricate [ch] for ك (چبير), signature temporal هسه and intensifiers كلش / فد شي; "
            "punchy rhythmic storytelling with charismatic street-smart warmth."
        ),
        "energetic_connectors": [
            "شكو ماكو",
            "هسه",
            "آني",
            "عاشت إيدك",
            "تدلل",
            "يمعود",
            "شلونكم",
            "كلش زين",
            "فد شي",
            "تخبل",
            "شوفوا هسه",
            "موصدگ",
        ],
        "interactive_cta_templates": [
            "يمعود اكتب لي بالتعليقات أي واحد تختار: {option_a} لو {option_b}؟",
            "منشن صاحبك اللي لازم يشوف {topic} هسه، وگلي شگد تنطيه من ١٠؟",
            "شوفوا هسه هالتفاصيل، واكتب لي جوه يا واحد عجبك أكثر!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو يخبل وحركة حية من أول خطوة",
            "تجربة استثنائية": "فد شي كلش زين وموصدگ شگد يفرق",
            "مرحبا بكم في": "شلونكم شكو ماكو! شوفوا هسه شنو لگينا في",
            "لا تفوتوا الفرصة": "يمعود لا تفوتها، جربها هسه",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Expressive Iraqi Baghdadi creator voice: warm, rhythmic, "
            "high-charisma conversational cadence with authentic [g] and [ch] sounds, punchy "
            "emphasis on هسه and فد شي, natural friendly energy, zero formal MSA stiffness."
        ),
    },
    "LEVANTINE": {
        "label_ar": "اللهجة الشامية",
        "region_en": "Damascus, Beirut, Amman & Urban Levant",
        "phonology_notes": (
            "Fluid, friendly urban Levantine flow; glottal stop [ʔ] for ق in urban Damascus/Beirut "
            "or voiced [g] in Jordanian/rural registers (keep consistent per speaker!); light "
            "nimble transitions (هلأ / عنجد / شوفولي) with upbeat, inviting intonation."
        ),
        "energetic_connectors": [
            "شو رأيكم",
            "هلأ",
            "كتير",
            "كرمال",
            "عنجد",
            "تكرم عينك",
            "شوفولي",
            "يا جماعة هلأ",
            "مو معقول",
            "كيف هيك",
            "والله غير شكل",
            "يلا نبلش",
        ],
        "interactive_cta_templates": [
            "هلأ اكتب لي بالتعليقات أي واحد بتختار: {option_a} ولا {option_b}؟",
            "منشن رفيقك اللي بحب {topic}، وقلي عنجد كم بتعطيه من ١٠؟",
            "شوفولي هالمنظر واحكولي تحت بالتعليقات: لو مكانك بتبدأ بأي واحد؟",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو حيوي والله غير شكل من أول ثانية",
            "تجربة استثنائية": "شي عنجد غير وما بينشبع منه",
            "مرحبا بكم في": "يا جماعة هلأ شوفولي شو لقينا في",
            "لا تفوتوا الفرصة": "لا تروحوها على حالكم، جربوها هلأ",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Lively urban Levantine creator voice: warm, nimble, "
            "smiling conversational delivery, consistent urban pronunciation, bright rising "
            "curiosity hooks on شوفولي and عنجد, crisp pacing, zero stiff MSA narration."
        ),
    },
    "EGYPTIAN": {
        "label_ar": "اللهجة المصرية",
        "region_en": "Cairo, Alexandria & Urban Egypt",
        "phonology_notes": (
            "High-wit, rhythmic, fast-hook Cairo delivery; MANDATORY hard voiced [g] for ج "
            "(never soft [j] in Cairo speech) and glottal stop [ʔ] for ق; punchy comedic "
            "timing on بص بقى / استنى بس / مش هتصدق with infectious smiling energy."
        ),
        "energetic_connectors": [
            "بص بقى",
            "دلوقتي",
            "كده",
            "أوي",
            "مفيش",
            "يا باشا",
            "إزيكم",
            "بصوا يا جماعة",
            "مش هتصدق",
            "جامد أوي",
            "استنى بس",
            "تخيل كده",
        ],
        "interactive_cta_templates": [
            "قولي بقى في الكومنتات هتختار أي واحد: {option_a} ولا {option_b}؟",
            "منشن صاحبك اللي لازم ييجي {topic} دلوقتي، واكتب لي تديله كام من ١٠؟",
            "بص بقى، لو مكانك هتبدأ بإيه؟ اكتب لي تحت في الكومنتات وهرد عليك!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو جامد أوي وحيوي من أول ثانية",
            "تجربة استثنائية": "حاجة تانية خالص مش هتصدق طعمها",
            "مرحبا بكم في": "بصوا يا جماعة دلوقتي إحنا فين في",
            "لا تفوتوا الفرصة": "استنى بس، إوعى تفوتك وجربها دلوقتي",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — High-energy Cairo Egyptian creator voice: witty, punchy, "
            "smiling conversational cadence; ALWAYS pronounce ج as hard Egyptian [g] and ق "
            "as glottal stop, lively rhythmic tempo with brisk pauses, zero formal MSA tone."
        ),
    },
    "YEMENI": {
        "label_ar": "اللهجة اليمنية",
        "region_en": "Sanaa, Aden, Taiz & Urban Yemen",
        "phonology_notes": (
            "Warm, expressive, grounded cadence with rich rhythmic emphasis; voiced [g] for ق "
            "in highland registers, crisp articulation of signature markers (ذحين / أبسر / ما بش / "
            "حالي قوي); heartfelt, hospitable storytelling tone with natural upbeat momentum."
        ),
        "energetic_connectors": [
            "كيفكم",
            "ذحين",
            "ما بش",
            "قدك",
            "يا خبير",
            "والله رهيب",
            "شوف ذحين",
            "ايش هذا",
            "حالي قوي",
            "مليح",
            "أبسر",
            "خليك معي",
        ],
        "interactive_cta_templates": [
            "يا خبير اكتب لي بالتعليقات أي واحد تختار: {option_a} ولا {option_b}؟",
            "منشن صاحبك اللي يعجبه {topic} ذحين، وقلي كم تعطيه من ١٠؟",
            "أبسر هالمنظر وقلي تحت بالتعليقات: لو مكانك تبدأ بأي واحد؟",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو حالي قوي يفتح النفس من أول لحظة",
            "تجربة استثنائية": "شي والله رهيب ومليح ما بش مثله",
            "مرحبا بكم في": "كيفكم يا خبير! أبسر ذحين ايش قدامنا في",
            "لا تفوتوا الفرصة": "خليك معي ولا تفوته، جربه ذحين",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Warm, lively Yemeni creator voice: heartfelt hospitable "
            "conversational rhythm, authentic articulation on ذحين and أبسر and حالي قوي, "
            "enthusiastic smiling delivery with natural pauses, zero stiff MSA narration."
        ),
    },
    "SUDANESE": {
        "label_ar": "اللهجة السودانية",
        "region_en": "Khartoum, Omdurman & Urban Sudan",
        "phonology_notes": (
            "Warm, musical, deeply engaging Khartoum storytelling cadence; voiced [g] for ق, "
            "distinctive expressive elongation on praise words (سمحة شديد / مبالغة / يا زول), "
            "relaxed yet energetic rhythmic charm that makes viewers feel like close friends."
        ),
        "energetic_connectors": [
            "كيفنكم",
            "هسي",
            "شديد",
            "يا زول",
            "الليلة",
            "مافي كلام",
            "حاجة سمحة",
            "سمح شديد",
            "أسمعني",
            "شوف يا زول",
            "والله مبالغة",
            "تعال شوف",
        ],
        "interactive_cta_templates": [
            "يا زول اكتب لي بالتعليقات أي واحد بتختار: {option_a} ولا {option_b}؟",
            "منشن صاحبك اللي بحب {topic} هسي، وقول لي بتديهو كم من ١٠؟",
            "أسمعني، لو جيت هنا الليلة بتبدأ بي أي واحد؟ اكتب لي تحت بالتعليقات!",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو سمح شديد وحركة حية مافي كلام",
            "تجربة استثنائية": "حاجة سمحة والله مبالغة من أول لحظة",
            "مرحبا بكم في": "كيفنكم يا زول! تعال شوف هسي الحصل شنو في",
            "لا تفوتوا الفرصة": "أسمعني لا يفوتك الكلام دا، جربو الليلة",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Warm, charismatic Sudanese creator voice: melodic "
            "Khartoum conversational cadence, authentic voiced [g] and heartfelt emphasis on "
            "يا زول and هسي and شديد, smiling energetic storytelling flow, zero stiff MSA."
        ),
    },
    "MAGHREBI": {
        "label_ar": "اللهجة المغاربية (الدارجة البيضاء)",
        "region_en": "Casablanca, Algiers, Tunis (White Darija Pan-Arab Register)",
        "phonology_notes": (
            "Fast, energetic rhythmic flow using clear White Darija (الدارجة البيضاء) for "
            "broad pan-Arab intelligibility; brisk consonant clusters softened slightly on "
            "key nouns so every Arab viewer catches the sensory hook; vibrant upbeat delivery."
        ),
        "energetic_connectors": [
            "كيدايرين",
            "دابا",
            "بزاف",
            "برشا",
            "واش",
            "مزيان",
            "شوفوا دابا",
            "على خاطر",
            "مرحبا بيكم",
            "واعر بزاف",
            "تبارك الله",
            "هاكدا",
        ],
        "interactive_cta_templates": [
            "واش تختاروا {option_a} ولا {option_b}؟ اكتب لي دابا في التعليقات!",
            "منشن صاحبك اللي يعجبو {topic} بزاف، وقول لي شحال تعطيه من ١٠؟",
            "شوفوا دابا هاكدا وقولولي تحت: أي واحد تبدأ بيه الأول؟",
        ],
        "forbidden_brochure_swaps": {
            "أجواء لا تفوت": "جو واعر بزاف وحركة حية من أول ثانية",
            "تجربة استثنائية": "شي مزيان بزاف تبارك الله ويفرق بالصح",
            "مرحبا بكم في": "كيدايرين! شوفوا دابا شنو لقينا في",
            "لا تفوتوا الفرصة": "ما تفوتوش هاد الشي، جربوه دابا",
        },
        "tts_style_prompt_en": (
            "Gemini 3.8 Flash TTS — Energetic White Darija (Maghrebi) creator voice: lively, "
            "warm Casablanca/Tunis/Algiers pan-Arab conversational cadence, crisp clear "
            "vowels for wide Arabic intelligibility, upbeat smiling momentum, zero stiff MSA."
        ),
    },
}


# ---------------------------------------------------------------------------
# 2. 54 Overused Arabic & English Cliché Patterns + Concrete Sensory Coaching
# ---------------------------------------------------------------------------

BANNED_CLICHE_PATTERNS: Tuple[Dict[str, Any], ...] = (
    # --- Arabic Social-Media & Brochure Clichés (36) ---
    {
        "phrase": "أجواء لا تفوت",
        "variants": ("أجواء لا تُفوّت", "أجواء لا تُفوَّت"),
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "صف الجو بتفصيل حسّي مرئي ومسموع من اللقطة (مثل: ضوء الفوانيس، صوت الضحكات القريبة، وحركة الناس حول الطاولات).",
    },
    {
        "phrase": "تجربة استثنائية",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "استبدل الصفة العامة بفعل حسّي ملموس (مثل: صوت القرمشة من أول عضّة أو البخار اللي يطلع خلال ٣ ثواني).",
    },
    {
        "phrase": "تجربة لا مثيل لها",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر الميزة الفيزيائية الوحيدة التي تميّز اللقطة بعين الكاميرا بدلاً من التعميم الإعلاني.",
    },
    {
        "phrase": "تجربة فريدة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "أشر إلى التفصيل المختلف الذي يراه المشاهد فعلاً في الكادر (طريقة التقديم، حرارة الصاج، أو سرعة التفاعل).",
    },
    {
        "phrase": "تجربة لا تنسى",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اجعل المشاهد يعيش اللحظة عبر وصف حسي واحد (رائحة، صوت، ملمس، أو ردّة فعل وجه حقيقي).",
    },
    {
        "phrase": "في كل زاوية",
        "lang": "ar",
        "category": "empty_geography",
        "suggestion_ar": "حدّد زاوية واحدة ملموسة في الكادر الآن بدلاً من قول «في كل زاوية» (مثلاً: شوفوا الركن اللي عند النار).",
    },
    {
        "phrase": "ليلة مليئة بالحياة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اعرض دليل الحياة بالصوت والصورة (طابور الناس، تصفيق، إيقاع قريب، أو حركة الأيدي السريعة).",
    },
    {
        "phrase": "ليلة لا تنسى",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "استبدلها بلقطة محددة تلتصق بالذاكرة (مثل لحظة إشعال الضوء أو ضحكة الجمهور في الدقيقة الأولى).",
    },
    {
        "phrase": "نكهات عالمية",
        "lang": "ar",
        "category": "food_cliche",
        "suggestion_ar": "سمِّ مكونين حسيين حقيقيين تراهما في الطبق (مثلاً: فلفل مدخن، دبس، جبن سايح، أو خبز طالع من الفرن حار).",
    },
    {
        "phrase": "سحر المكان",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "صف مصدر الجاذبية البصري بدقة (انعكاس الضوء الدافئ على الحجر، البخار المتصاعد، أو تباين الألوان).",
    },
    {
        "phrase": "حكاية الفخامة",
        "lang": "ar",
        "category": "luxury_cliche",
        "suggestion_ar": "دع خامة اللقطة تتكلم (لمعة النحاس، صوت صب القهوة في الفنجان، أو هدوء الإضاءة الخافتة).",
    },
    {
        "phrase": "مرحبا بكم في",
        "variants": ("مرحباً بكم في",),
        "lang": "ar",
        "category": "throat_clearing",
        "suggestion_ar": "احذف التحية التقليدية فوراً وادخل بمنتصف الحركة أو بسؤال فضول مباشر في أول ثانية.",
    },
    {
        "phrase": "لا تفوتوا الفرصة",
        "lang": "ar",
        "category": "brochure_cta",
        "suggestion_ar": "استبدل النداء الإعلاني المعلّب بتحدٍّ تفاعلي أو منشن طبيعي بلهجة المتحدث.",
    },
    {
        "phrase": "وجهتك الأولى",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر سبباً عملياً واحداً يجعل الشخص يختار هذا المكان الليلة مع أصدقائه أو عائلته.",
    },
    {
        "phrase": "عالم من",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "استبدل الاستعارة المكررة برقم أو تفصيل ملموس (مثل: ٥ خيارات تُحضّر قدام عينك في دقيقتين).",
    },
    {
        "phrase": "رحلة استثنائية",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اروِ خطوتين واقعيتين في الفيديو (من لحظة الدخول إلى لحظة التذوّق أو الاكتشاف).",
    },
    {
        "phrase": "أفضل ما في",
        "lang": "ar",
        "category": "vague_superlative",
        "suggestion_ar": "بدلاً من ادعاء الأفضلية المطلقة، اعرض مقارنة سريعة أو تفصيلاً دقيقاً يثبت التميز بصرياً.",
    },
    {
        "phrase": "مزيج ساحر",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "سمِّ العنصرين المتقابلين بصراحة (مثلاً: قرمشة من برّا وطراوة ساخنة من جوّا).",
    },
    {
        "phrase": "مليئة بالذكريات",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "صف لقطة إنسانية واحدة تصنع الذكرى فعلاً (شخص يشارك طبقه، طفل يضحك، أو لقطة سريعة مع الأصحاب).",
    },
    {
        "phrase": "نأخذكم في جولة",
        "lang": "ar",
        "category": "throat_clearing",
        "suggestion_ar": "لا تُعلن عن الجولة؛ ابدأ الجولة فعلياً بحركة كاميرا وأمر بصري سريع مثل «شوفوا أول شي قابلتُه!».",
    },
    {
        "phrase": "السلام عليكم معكم",
        "lang": "ar",
        "category": "throat_clearing",
        "suggestion_ar": "في الريلز القصيرة احذف مقدمات التعريف الطويلة وافتح بلحظة ذروة بصرية أو سؤال خاطف خلال أول ثانيتين.",
    },
    {
        "phrase": "في هذا الفيديو سنتحدث",
        "lang": "ar",
        "category": "throat_clearing",
        "suggestion_ar": "تخلَّ عن أسلوب التقديم المدرسي واطرح الفجوة المعرفية أو السؤال المفاجئ مباشرة.",
    },
    {
        "phrase": "حيث يلتقي",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "صيغة كتيّبات قديمة؛ أظهر التباين بصرياً في اللقطة بلهجة طبيعية قصيرة.",
    },
    {
        "phrase": "الأصالة والمعاصرة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر التفصيل التراثي الملموس والتفصيل الحديث المرئي أمام الكاميرا بدلاً من الشعار الجاهز.",
    },
    {
        "phrase": "أجواء ساحرة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "بدّل «ساحرة» بوصف ضوء حقيقي أو صوت حي مسموع في المشهد.",
    },
    {
        "phrase": "أجواء مميزة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "وضح ما الذي يميز المكان فعلياً في جملة قصيرة ملموسة يصدقها المشاهد.",
    },
    {
        "phrase": "أوقات لا تنسى",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "استبدلها بلحظة فعلية قابلة للتخيل (مثل جلسة المساء مع الشاي الساخن وصوت السوالف).",
    },
    {
        "phrase": "بأعلى معايير الجودة",
        "lang": "ar",
        "category": "corporate_jargon",
        "suggestion_ar": "أثبت الجودة بدليل واحد يُرى في الكادر (تحضير طازج أمامك، حرارة مضبوطة، أو خامة واضحة قريبة).",
    },
    {
        "phrase": "يلبي جميع الأذواق",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "قدّم خيارين متضادين محددين واسأل المشاهد أيهما يختار لإشعال التعليقات.",
    },
    {
        "phrase": "يناسب جميع أفراد العائلة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "أظهر تفاعلاً حقيقياً بين الأجيال في اللقطة بلهجة دافئة قريبة من الناس.",
    },
    {
        "phrase": "كل ما تتمناه",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر شيئين محددين بعينهما يشدّان الانتباه بدلاً من المبالغة العامة.",
    },
    {
        "phrase": "لحظات ساحرة",
        "lang": "ar",
        "category": "brochure_hype",
        "suggestion_ar": "سمِّ اللحظة بالثانية (مثلاً: لحظة صب الصوص الساخن أو لحظة تفاعل الجمهور).",
    },
    {
        "phrase": "خيارك الأمثل",
        "lang": "ar",
        "category": "brochure_cta",
        "suggestion_ar": "اشرح متى ولماذا يناسب المشاهد بلهجة صديق ينصح صديقه، لا بأسلوب نشرة إعلانية.",
    },
    {
        "phrase": "اكتشفوا معنا",
        "lang": "ar",
        "category": "throat_clearing",
        "suggestion_ar": "ادخل مباشرة في الاكتشاف بفعل أمر حيّ بلهجة المتحدث مثل «شوفوا» أو «طالعوا».",
    },
    {
        "phrase": "لا تترددوا في",
        "lang": "ar",
        "category": "brochure_cta",
        "suggestion_ar": "بدّل الصيغة الجامدة بدعوة تفاعلية قصيرة وسؤال مباشر للمشاهد.",
    },
    {
        "phrase": "حرفيا هذا يغير اللعبة",
        "lang": "ar",
        "category": "literal_translation_cringe",
        "suggestion_ar": "تجنب الترجمة الحرفية عن الإنجليزية؛ قل بشكل طبيعي مثلاً «هالتفصيل يقلب المعادلة من أول تجربة».",
    },
    # --- English Social-Media & Brochure Clichés (18) ---
    {
        "phrase": "unforgettable experience",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "استبدل العبارة الإنجليزية المستهلكة بتفصيل حسّي واحد يراه المشاهد أو يسمعه في الكادر.",
    },
    {
        "phrase": "like never before",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "أظهر الفرق الفعلي بصرياً بدلاً من وعد إعلاني مكرر.",
    },
    {
        "phrase": "hidden gem",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر علامة حقيقية تدل على ندرته أو موقعه الدقيق بدلاً من عبارة hidden gem المكررة.",
    },
    {
        "phrase": "something for everyone",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "قارن بين خيارين محددين واسأل الجمهور أيهما يختار في التعليقات.",
    },
    {
        "phrase": "vibrant atmosphere",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "صف الصوت والضوء والحركة الملموسة في اللقطة بدلاً من وصف نظري عام.",
    },
    {
        "phrase": "culinary journey",
        "lang": "en",
        "category": "food_cliche",
        "suggestion_ar": "سمِّ الطبق وملمسه وحرارته وصوته على الصاج بدلاً من عبارة culinary journey.",
    },
    {
        "phrase": "memories that last a lifetime",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "التقط تفصيلاً إنسانياً حقيقياً من المشهد يجعل المشاهد يشعر باللحظة.",
    },
    {
        "phrase": "welcome back to my channel",
        "lang": "en",
        "category": "throat_clearing",
        "suggestion_ar": "احذف مقدمة الترحيب الطويلة وافتح مباشرة بلقطة الفضول في أول ثانية.",
    },
    {
        "phrase": "in this video we will",
        "lang": "en",
        "category": "throat_clearing",
        "suggestion_ar": "استبدل التمهيد التقريري بسؤال مباشر أو مفاجأة بصرية فورية.",
    },
    {
        "phrase": "don't miss out",
        "lang": "en",
        "category": "brochure_cta",
        "suggestion_ar": "حوّل النداء الإعلاني إلى تحدّي تعليقات أو منشن لصديق يشاركك التجربة.",
    },
    {
        "phrase": "elevate your experience",
        "lang": "en",
        "category": "corporate_jargon",
        "suggestion_ar": "اشرح التحسن الملموس بمثال مرئي أو رقم واضح بدلاً من لغة الكتيبات.",
    },
    {
        "phrase": "a feast for the senses",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر حاستين فعليتين في المشهد (مثل صوت الطشة ورائحة البهار الساخن).",
    },
    {
        "phrase": "where tradition meets modernity",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "أظهر العنصر التراثي والعنصر الحديث في اللقطة بعين الكاميرا بدل الشعار المكرر.",
    },
    {
        "phrase": "world-class flavors",
        "lang": "en",
        "category": "food_cliche",
        "suggestion_ar": "سمِّ المكونات الفعلية ودرجة التحميص أو القرمشة بدلاً من عبارة عامة.",
    },
    {
        "phrase": "magic in every corner",
        "lang": "en",
        "category": "empty_geography",
        "suggestion_ar": "ركز على تفصيل بصري واحد مدهش في الكادر الحالي.",
    },
    {
        "phrase": "your ultimate destination",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "اذكر سبباً واقعياً واحداً يجعل المشاهد يزور المكان مع أصدقائه.",
    },
    {
        "phrase": "next level experience",
        "lang": "en",
        "category": "brochure_hype",
        "suggestion_ar": "أثبت الارتقاء في المستوى بمقارنة قبل/بعد أو بتفصيل ملموس يراه المشاهد.",
    },
    {
        "phrase": "game changer",
        "lang": "en",
        "category": "literal_translation_cringe",
        "suggestion_ar": "استبدل المبالغة بوصف النتيجة الفعلية التي تغيرت في وقت أو طعم أو جودة محددة.",
    },
)


# ---------------------------------------------------------------------------
# 3. Formal Brochure Markers & Interactive Energy Signal Lexicons
# ---------------------------------------------------------------------------

_FORMAL_BROCHURE_MARKERS: Tuple[Tuple[str, str], ...] = (
    ("نقدم لكم", "استبدل أسلوب المذيع الرسمي «نقدم لكم» بدخول حي مباشر نحو اللقطة."),
    ("يسرنا أن", "احذف صيغة البيانات الصحفية «يسرنا أن» وتحدث كصانع محتوى يخاطب صديقه."),
    ("يسعدنا أن", "صيغة رسمية باردة للريلز؛ استبدلها بحماس فوري في أول جملة."),
    ("نرحب بكم", "احذف الترحيب البروتوكولي وادخل في تفاصيل المشهد مباشرة."),
    ("يمكنكم الآن", "بدّل «يمكنكم الآن» بأمر حواري قريب مثل «تقدر الحين» أو «جربها بنفسك»."),
    ("ندعوكم إلى", "صيغة بروشور؛ استبدلها بدعوة شخصية ومنشن للأصدقاء."),
    ("يتميز هذا", "استبدل «يتميز هذا» بعرض الميزة الحسية مباشرة بدون شرح إنشائي."),
    ("تتميز هذه", "استبدل «تتميز هذه» بلقطة حسية ووصف مباشر بلهجة قريبة."),
    ("يعد من أبرز", "أسلوب موسوعي بارد لا يناسب الريلز؛ أظهر القيمة في الكادر فوراً."),
    ("تعد من أبرز", "أسلوب تقريري جاف؛ حوّله لملاحظة عفوية حيّة من داخل المشهد."),
    ("يضم العديد من", "بدلاً من «يضم العديد من»، اذكر رقماً محدداً أو عنصرين ظاهرين في اللقطة."),
    ("تضم العديد من", "بدلاً من «تضم العديد من»، سمِّ التفاصيل الملموسة أمام العدسة."),
    ("استمتعوا ب", "صيغة إعلانية تقليدية؛ صف المتعة بالصوت أو الطعم أو المنظر بدلاً من الأمر بها."),
    ("انضموا إلينا", "اجعل الدعوة طبيعية بلهجة الجمهور وتحدّي تعليقات مباشر."),
    ("سوف نشاهد", "احذف «سوف نشاهد» وأظهر المشهد مباشرة مع تعليق حيّ."),
    ("سوف نتعرف", "أسلوب مدرسي يقتل الاحتفاظ؛ افتح بسؤال فضولي مباشر."),
    ("أعزائي المشاهدين", "أسلوب تلفزيوني قديم؛ خاطب المشاهد بصيغة قريبة مثل «يا جماعة» أو «شوفوا»."),
    ("مشاهدينا الكرام", "أسلوب نشرات أخبار؛ استبدله بمخاطبة مباشرة وودودة."),
    ("مما يمنحكم", "صيغة بروشور جامدة؛ اذكر الأثر الحسي بجملة قصيرة سريعة."),
    ("في الختام نشكركم", "احذف الختام التقريري وأنهِ الفيديو بتحدّي تعليقات أو ربط حلقي مع البداية."),
)

_SECOND_PERSON_MARKERS: Tuple[str, ...] = (
    "يا جماعة",
    "يا شباب",
    "يا الربع",
    "يا خوي",
    "يا خويي",
    "يا زول",
    "يا باشا",
    "يا سيدي",
    "يا خبير",
    "يا معود",
    "يا ريال",
    "يا طويل العمر",
    "شوفوا",
    "شوف",
    "شوفولي",
    "طالعوا",
    "بصوا",
    "بص",
    "أبسر",
    "اسمعوا",
    "اسمع",
    "تسمعون",
    "تخيلوا",
    "تخيل",
    "تخيلي",
    "وياك",
    "معك",
    "معاك",
    "ربعك",
    "خويك",
    "صاحبك",
    "رفيقك",
    "جربتوا",
    "جربت",
    "تصدقون",
    "تصدق",
    "تختارون",
    "تختار",
    "تتوقعون",
    "تتوقع",
    "قولولي",
    "قولي",
    "قلي",
    "اكتب لي",
    "اكتبوا لي",
    "أقولكم",
    "علمني",
    "علموني",
    "احكولي",
    "watch",
    "look",
    "imagine",
    "hear that",
    "you",
    "your",
)

_CURIOSITY_INTERROGATIVES: Tuple[str, ...] = (
    "تدرون",
    "تعرفون",
    "تتوقعون",
    "تخمنون",
    "تسمعون",
    "شفتوا",
    "جربتوا",
    "شلون",
    "وش",
    "شنو",
    "إيش",
    "ايش",
    "شو",
    "ليش",
    "وين",
    "فين",
    "إزاي",
    "كيف",
    "كم",
    "شحال",
    "شگد",
    "واش",
    "مو",
    "أي واحد",
    "اي واحد",
    "أيهما",
    "guess",
    "why",
    "which one",
    "did you notice",
    "can you hear",
)

_SENSORY_CONCRETE_MARKERS: Tuple[str, ...] = (
    "بخار",
    "دخان",
    "صوت",
    "طشة",
    "قرمشة",
    "مقرمش",
    "ريحة",
    "ريحته",
    "حار",
    "ساخن",
    "بارد",
    "ذائب",
    "سايح",
    "نار",
    "فحم",
    "جمر",
    "زيت",
    "مقلاة",
    "صاج",
    "فرن",
    "خبز",
    "قهوة",
    "فنجان",
    "دلة",
    "شاي",
    "كرك",
    "بهار",
    "فلفل",
    "ليمون",
    "زعفران",
    "هيل",
    "عسل",
    "دبس",
    "جبن",
    "صوص",
    "ضوء",
    "نور",
    "لمبات",
    "فوانيس",
    "زحمة",
    "طابور",
    "صف",
    "ضحكة",
    "ضحكات",
    "تصفيق",
    "إيقاع",
    "طبل",
    "خطوة",
    "لقطة",
    "كادر",
    "عدسة",
    "لون",
    "أحمر",
    "ذهبي",
    "أزرق",
    "ثواني",
    "ثانية",
    "دقائق",
    "دقيقة",
    "ساعة",
    "درجة",
    "متر",
    "ملمس",
    "لمعة",
    "شرارة",
    "حركة",
    "تفاعل",
    "طعم",
    "لقمة",
    "رشفة",
    "steam",
    "sizzle",
    "crunch",
    "crispy",
    "smoke",
    "glow",
    "sparks",
    "aroma",
    "crowd",
    "pour",
    "slice",
    "texture",
    "seconds",
    "minutes",
)

_VIEWER_CTA_CHALLENGE_MARKERS: Tuple[str, ...] = (
    "منشن",
    "اكتب لي",
    "اكتبوا لي",
    "اكتب بالتعليقات",
    "بالتعليقات",
    "في التعليقات",
    "في الكومنتات",
    "بالكومنت",
    "في الكومنت",
    "أي واحد",
    "اي واحد",
    "أيهما",
    "تختار",
    "تختارون",
    "بتختار",
    "هتختار",
    "تفضلون",
    "لو مكانك",
    "صوّت",
    "كم تعطي",
    "كم تعطيه",
    "كم تعطوه",
    "كم تعطونه",
    "كم بتعطيه",
    "كام من",
    "شحال تعطيه",
    "شگد تنطيه",
    "تديله كام",
    "بتديهو كم",
    "من ١٠",
    "من 10",
    "طرشه",
    "أرسله",
    "دزه",
    "شارك",
    "قولولي تحت",
    "علمني",
    "علموني",
    "احكولي",
    "خبروني",
    "comment",
    "tag a friend",
    "which one",
    "rate it",
    "drop a",
)

_THROAT_CLEARING_OPENERS: Tuple[str, ...] = (
    "السلام عليكم",
    "مرحبا بكم",
    "أهلا بكم أعزائي",
    "في هذا الفيديو",
    "اليوم سنتحدث",
    "نأخذكم في جولة",
    "أعزائي المشاهدين",
    "مشاهدينا الكرام",
    "welcome back to",
    "in this video",
    "hello everyone today",
)


# ---------------------------------------------------------------------------
# 4. Internal Normalization & Matching Helpers
# ---------------------------------------------------------------------------

def _normalize_for_match(text: str) -> str:
    """Strip Arabic harakat/tatweel, unify Alef/Ta-Marbuta/Ya variants, and lowercase."""
    cleaned = _HARAKAT_AND_TATWEEL_RE.sub("", str(text or ""))
    cleaned = (
        cleaned.replace("\u0622", "\u0627")
        .replace("\u0623", "\u0627")
        .replace("\u0625", "\u0627")
        .replace("\u0671", "\u0627")
        .replace("\u0649", "\u064A")
        .replace("\u0629", "\u0647")
    )
    cleaned = _WHITESPACE_RE.sub(" ", cleaned).strip().lower()
    return cleaned


def _compile_phrase_pattern(phrase: str, *, allow_arabic_proclitic: bool = False) -> re.Pattern:
    """Compile a boundary-aware regex pattern on normalized text."""
    norm = _normalize_for_match(phrase)
    escaped = re.escape(norm)
    is_arabic = bool(_ARABIC_LETTER_RE.search(norm))
    prefix = r"[وفبلك]?" if (allow_arabic_proclitic and is_arabic and len(norm) >= 3) else ""
    return re.compile(rf"(?<!\w){prefix}{escaped}(?!\w)")


def _build_connector_frequency_index() -> Dict[str, int]:
    """Count how many dialects share each normalized connector for distinctiveness weighting."""
    freq: Dict[str, int] = {}
    for register in DIALECT_CREATOR_REGISTERS.values():
        seen_in_dialect: Set[str] = set()
        for connector in register["energetic_connectors"]:
            norm = _normalize_for_match(connector)
            if norm and norm not in seen_in_dialect:
                seen_in_dialect.add(norm)
                freq[norm] = freq.get(norm, 0) + 1
    return freq


_CONNECTOR_FREQUENCY: Dict[str, int] = _build_connector_frequency_index()


def _detect_regional_dialect(normalized_text: str) -> Tuple[str, List[str], int]:
    """Detect the best-matching dialect across all 15 registers using weighted scoring."""
    best_code = ""
    best_matches: List[str] = []
    best_weight = 0

    for code, register in DIALECT_CREATOR_REGISTERS.items():
        matched: List[str] = []
        weight = 0
        for connector in register["energetic_connectors"]:
            norm_conn = _normalize_for_match(connector)
            if not norm_conn:
                continue
            allow_prefix = len(norm_conn) >= 3 and " " not in norm_conn
            pattern = _compile_phrase_pattern(
                connector,
                allow_arabic_proclitic=allow_prefix,
            )
            if pattern.search(normalized_text):
                matched.append(connector)
                if " " in norm_conn:
                    weight += 4
                elif _CONNECTOR_FREQUENCY.get(norm_conn, 1) == 1:
                    weight += 3
                else:
                    weight += 1
        if weight > best_weight or (weight == best_weight and len(matched) > len(best_matches)):
            best_code = code
            best_matches = matched
            best_weight = weight

    return best_code, best_matches, best_weight


def _collect_matched_markers(
    normalized_text: str,
    markers: Sequence[str],
    *,
    allow_arabic_proclitic: bool = False,
) -> List[str]:
    """Return unique markers matched in normalized text."""
    hits: List[str] = []
    seen: Set[str] = set()
    for marker in markers:
        norm = _normalize_for_match(marker)
        if not norm or norm in seen:
            continue
        pattern = _compile_phrase_pattern(marker, allow_arabic_proclitic=allow_arabic_proclitic)
        if pattern.search(normalized_text):
            seen.add(norm)
            hits.append(marker)
    return hits


def _validate_dialect_code(dialect: str, *, allow_auto: bool = False) -> str:
    """Normalize and validate dialect key against the 15 official registers."""
    code = str(dialect or "").strip().upper()
    if allow_auto and code in ("", "AUTO"):
        return "AUTO"
    if code not in DIALECT_CREATOR_REGISTERS:
        valid_codes = ", ".join(sorted(DIALECT_CREATOR_REGISTERS.keys()))
        extra = " or AUTO" if allow_auto else ""
        raise ValueError(f"Unsupported dialect '{dialect}'. Expected one of: {valid_codes}{extra}.")
    return code


def _default_fallback_tts_prompt(is_arabic: bool) -> str:
    """Return a project-agnostic conversational TTS style prompt when no dialect is locked."""
    if is_arabic:
        return (
            "Gemini 3.8 Flash TTS — Energetic modern Arabic creator voice: warm, "
            "conversational, smiling delivery with brisk pacing, crisp micro-breaths, "
            "and natural colloquial cadence; avoid stiff MSA newsreader intonation."
        )
    return (
        "Gemini 3.8 Flash TTS — Energetic modern creator voice: warm, brisk, "
        "conversational delivery with expressive curiosity hooks and natural breath pauses; "
        "zero corporate brochure voiceover stiffness."
    )


# ---------------------------------------------------------------------------
# 5. Anti-Cliché & Creator Energy Linter
# ---------------------------------------------------------------------------

def lint_anti_cliche_and_creator_energy(
    script_text: str,
    *,
    dialect: str = "AUTO",
    content_type: str = "event_reel",
) -> Dict[str, Any]:
    """Audit a spoken creator script for banned clichés, brochure stiffness, and viewer energy.

    Strips Arabic harakat for robust cliché matching while preserving the original script text.
    Passes strictly when `len(cliche_hits) == 0` AND `interactive_energy_score >= 65`.
    """
    requested_dialect = _validate_dialect_code(dialect, allow_auto=True)
    content_type_norm = str(content_type or "event_reel").strip().lower() or "event_reel"
    raw_text = str(script_text or "").strip()
    norm_text = _normalize_for_match(raw_text)
    is_arabic = bool(_ARABIC_LETTER_RE.search(norm_text))

    if not raw_text:
        fallback_prompt = (
            DIALECT_CREATOR_REGISTERS[requested_dialect]["tts_style_prompt_en"]
            if requested_dialect != "AUTO"
            else _default_fallback_tts_prompt(True)
        )
        return {
            "engine_version": ENGINE_VERSION,
            "passed": False,
            "interactive_energy_score": 0,
            "detected_dialect": requested_dialect if requested_dialect != "AUTO" else "UNKNOWN",
            "requested_dialect": requested_dialect,
            "content_type": content_type_norm,
            "cliche_count": 0,
            "cliche_hits": [],
            "formal_brochure_warnings": ["النص فارغ؛ اكتب مسودة منطوقة حسّية لا تقل عن جملتين."],
            "interactive_signals": {
                "direct_second_person_address": {"detected": False, "matches": []},
                "curiosity_question": {"detected": False, "count": 0, "matches": []},
                "sensory_concrete_anchors": {"detected": False, "matches": []},
                "regional_dialect_markers": {"detected": False, "dialect": "UNKNOWN", "matches": []},
                "viewer_cta_challenge": {"detected": False, "matches": []},
                "strong_opening_hook": {"detected": False, "reason": "empty_script"},
            },
            "tts_style_prompt_en": fallback_prompt,
            "rewrite_directives_ar": [
                "ابدأ بسؤال فضول مباشر أو لقطة حسية خلال أول ٣ ثوانٍ دون مقدمات ترحيبية."
            ],
        }

    # 1. Detect banned clichés (harakat-stripped, deduplicated by canonical phrase)
    cliche_hits: List[Dict[str, str]] = []
    seen_cliches: Set[str] = set()
    for entry in BANNED_CLICHE_PATTERNS:
        canonical = str(entry["phrase"])
        norm_key = _normalize_for_match(canonical)
        if norm_key in seen_cliches:
            continue
        pattern = _compile_phrase_pattern(canonical, allow_arabic_proclitic=True)
        if pattern.search(norm_text):
            seen_cliches.add(norm_key)
            cliche_hits.append(
                {
                    "phrase": canonical,
                    "category": str(entry["category"]),
                    "suggestion_ar": str(entry["suggestion_ar"]),
                }
            )

    # 2. Detect formal brochure / stiff newsreader markers
    formal_hits: List[Tuple[str, str]] = []
    for marker, advice in _FORMAL_BROCHURE_MARKERS:
        pattern = _compile_phrase_pattern(marker, allow_arabic_proclitic=True)
        if pattern.search(norm_text):
            formal_hits.append((marker, advice))

    is_conversational_genre = content_type_norm not in FORMAL_CONTENT_TYPES
    formal_brochure_warnings: List[str] = [
        f"صيغة بروشور رسمية («{marker}»): {advice}" for marker, advice in formal_hits
    ]

    # 3. Resolve dialect and regional dialect markers
    auto_dialect, auto_matches, _ = _detect_regional_dialect(norm_text)
    if requested_dialect == "AUTO":
        if auto_dialect:
            detected_dialect = auto_dialect
            dialect_matches = auto_matches
        elif formal_hits and is_arabic:
            detected_dialect = "MSA_FORMAL"
            dialect_matches = []
        elif is_arabic:
            detected_dialect = "PAN_ARAB_NEUTRAL"
            dialect_matches = []
        else:
            detected_dialect = "ENGLISH_CREATOR"
            dialect_matches = []
    else:
        detected_dialect = requested_dialect
        target_connectors = DIALECT_CREATOR_REGISTERS[requested_dialect]["energetic_connectors"]
        dialect_matches = _collect_matched_markers(
            norm_text,
            target_connectors,
            allow_arabic_proclitic=True,
        )

    # 4. Detect interactive creator energy signals
    second_person_hits = _collect_matched_markers(
        norm_text,
        _SECOND_PERSON_MARKERS,
        allow_arabic_proclitic=True,
    )
    question_mark_count = raw_text.count("?") + raw_text.count("؟")
    interrogative_hits = _collect_matched_markers(
        norm_text,
        _CURIOSITY_INTERROGATIVES,
        allow_arabic_proclitic=False,
    )
    has_curiosity_question = (question_mark_count > 0) or (len(interrogative_hits) > 0)

    sensory_hits = _collect_matched_markers(
        norm_text,
        _SENSORY_CONCRETE_MARKERS,
        allow_arabic_proclitic=True,
    )
    number_hits = _DIGIT_RE.findall(raw_text)
    all_sensory_anchors: List[str] = list(sensory_hits)
    for num in number_hits:
        token = f"رقم:{num}"
        if token not in all_sensory_anchors:
            all_sensory_anchors.append(token)

    cta_hits = _collect_matched_markers(
        norm_text,
        _VIEWER_CTA_CHALLENGE_MARKERS,
        allow_arabic_proclitic=True,
    )

    opening_slice = _normalize_for_match(raw_text[:90])
    has_throat_clearing = any(
        _compile_phrase_pattern(opener, allow_arabic_proclitic=False).search(opening_slice)
        for opener in _THROAT_CLEARING_OPENERS
    )
    opening_has_energy = (
        ("!" in raw_text[:90])
        or ("؟" in raw_text[:90])
        or ("?" in raw_text[:90])
        or bool(second_person_hits)
        or bool(dialect_matches)
    )
    strong_opening = (not has_throat_clearing) and opening_has_energy

    # 5. Compute interactive_energy_score (0..100)
    score = 0
    if second_person_hits:
        score += 18
    if has_curiosity_question:
        score += 16
    if len(all_sensory_anchors) >= 2:
        score += 22
    elif len(all_sensory_anchors) == 1:
        score += 12

    if len(dialect_matches) >= 2:
        score += 20
    elif len(dialect_matches) == 1:
        score += 12
    elif not is_arabic and second_person_hits and not formal_hits:
        score += 14

    if cta_hits:
        score += 16
    if strong_opening:
        score += 8

    # Apply penalties
    score -= 18 * len(cliche_hits)
    if formal_hits:
        if is_conversational_genre:
            score -= min(35, 10 * len(formal_hits))
        else:
            score -= min(10, 3 * len(formal_hits))

    word_count = len(raw_text.split())
    if word_count < 6:
        score -= 20

    interactive_energy_score = max(0, min(100, int(score)))
    passed = (len(cliche_hits) == 0) and (interactive_energy_score >= 65)

    # 6. Resolve Gemini 3.8 Flash TTS style prompt
    if detected_dialect in DIALECT_CREATOR_REGISTERS:
        tts_style_prompt_en = str(DIALECT_CREATOR_REGISTERS[detected_dialect]["tts_style_prompt_en"])
    else:
        tts_style_prompt_en = _default_fallback_tts_prompt(is_arabic)

    # 7. Assemble concrete Arabic rewrite directives
    rewrite_directives_ar: List[str] = []
    for hit in cliche_hits:
        rewrite_directives_ar.append(
            f"احذف الكليشيه «{hit['phrase']}»: {hit['suggestion_ar']}"
        )
    if formal_hits and is_conversational_genre:
        swap_hint = ""
        if detected_dialect in DIALECT_CREATOR_REGISTERS:
            swaps = DIALECT_CREATOR_REGISTERS[detected_dialect]["forbidden_brochure_swaps"]
            sample_pair = next(iter(swaps.items()))
            swap_hint = f" مثال للتحويل: بدّل «{sample_pair[0]}» إلى «{sample_pair[1]}»."
        rewrite_directives_ar.append(
            f"تخلَّ عن نبرة البروشور الرسمي في محتوى ({content_type_norm}) وتحدث بلهجة حيّة قريبة.{swap_hint}"
        )
    if not strong_opening:
        rewrite_directives_ar.append(
            "عدّل أول ٣ ثوانٍ: احذف الترحيب التمهيدي وافتح بمقاطعة بصرية أو سؤال فضولي خاطف."
        )
    if not second_person_hits:
        rewrite_directives_ar.append(
            "أضف مخاطبة مباشرة للمشاهد بصيغة المخاطب (مثل: شوفوا، تخيل، اسمع الصوت، يا جماعة)."
        )
    if not has_curiosity_question:
        rewrite_directives_ar.append(
            "أضف سؤال فضول واحد على الأقل (بـ «؟») يفتح فجوة تشويق تمنع التمرير."
        )
    if len(all_sensory_anchors) < 2:
        rewrite_directives_ar.append(
            "اربط النص بتفصيلين حسيين ملموسين من الكادر (صوت، بخار، ملمس، ضوء، أو رقم حقيقي مثل ٣ ثوانٍ)."
        )
    if is_arabic and not dialect_matches:
        target_hint = (
            f"استخدم روابط طبيعية من لهجة {DIALECT_CREATOR_REGISTERS[detected_dialect]['label_ar']} "
            f"({', '.join(DIALECT_CREATOR_REGISTERS[detected_dialect]['energetic_connectors'][:4])})."
            if detected_dialect in DIALECT_CREATOR_REGISTERS
            else "أضف روابط كلامية حية من لهجة الجمهور المستهدف بدلاً من الجمل الخبرية الجافة."
        )
        rewrite_directives_ar.append(target_hint)
    if not cta_hits:
        rewrite_directives_ar.append(
            "أنهِ النص بتحدّي تعليقات تفاعلي (منشن صديق، اختيار بين خيارين، أو تقييم من ١٠)."
        )
    if passed and not rewrite_directives_ar:
        rewrite_directives_ar.append(
            "النص نظيف من الكليشيهات وعالي الطاقة التفاعلية — جاهز لتوليد الصوت عبر Gemini 3.8 Flash TTS وفحص النطق بسرعة 0.65x."
        )

    interactive_signals: Dict[str, Any] = {
        "direct_second_person_address": {
            "detected": bool(second_person_hits),
            "matches": second_person_hits,
        },
        "curiosity_question": {
            "detected": has_curiosity_question,
            "count": question_mark_count,
            "matches": interrogative_hits,
        },
        "sensory_concrete_anchors": {
            "detected": bool(all_sensory_anchors),
            "matches": all_sensory_anchors,
        },
        "regional_dialect_markers": {
            "detected": bool(dialect_matches),
            "dialect": detected_dialect,
            "matches": dialect_matches,
        },
        "viewer_cta_challenge": {
            "detected": bool(cta_hits),
            "matches": cta_hits,
        },
        "strong_opening_hook": {
            "detected": strong_opening,
            "throat_clearing_detected": has_throat_clearing,
        },
    }

    return {
        "engine_version": ENGINE_VERSION,
        "passed": passed,
        "interactive_energy_score": interactive_energy_score,
        "detected_dialect": detected_dialect,
        "requested_dialect": requested_dialect,
        "content_type": content_type_norm,
        "cliche_count": len(cliche_hits),
        "cliche_hits": cliche_hits,
        "formal_brochure_warnings": formal_brochure_warnings,
        "interactive_signals": interactive_signals,
        "tts_style_prompt_en": tts_style_prompt_en,
        "rewrite_directives_ar": rewrite_directives_ar,
    }


# ---------------------------------------------------------------------------
# 6. 4-Act Non-Cliché Interactive Creator Script Blueprint Builder
# ---------------------------------------------------------------------------

def build_interactive_creator_script_blueprint(
    topic: str,
    *,
    dialect: str = "GULF_COASTAL",
    sensory_anchors: Optional[Sequence[str]] = None,
    duration_s: float = 35.0,
) -> Dict[str, Any]:
    """Compile a 4-act non-cliché sensory creator script blueprint for any of the 15 dialects.

    Structure:
      - Act 1 (0.0s–3.0s): Curiosity / POV Interruption (scroll-stop hook, zero throat-clearing)
      - Act 2 (3.0s–~45%): Sensory Discovery (concrete visible texture/sound/number anchor)
      - Act 3 (~45%–~80%): Live Micro-Detail & Nat-Sound Breath (1.2s diegetic sound drop + re-hook)
      - Act 4 (~80%–100%): Interactive Comment Challenge CTA (dialect challenge + seamless loop)
    """
    dialect_code = _validate_dialect_code(dialect, allow_auto=False)
    register = DIALECT_CREATOR_REGISTERS[dialect_code]
    clean_topic = str(topic or "").strip() or "هذا المكان"
    total_duration = round(max(12.0, float(duration_s)), 2)

    cleaned_anchors = [str(item).strip() for item in (sensory_anchors or []) if str(item).strip()]
    default_anchors = [
        "صوت الحركة المباشر والبخار في الكادر",
        "ملمس القرمشة ولمعة الإضاءة الدافئة",
        "ضحكات الناس ولحظة التقديم الساخنة",
    ]
    while len(cleaned_anchors) < 3:
        cleaned_anchors.append(default_anchors[len(cleaned_anchors)])

    anchor_1, anchor_2, anchor_3 = cleaned_anchors[0], cleaned_anchors[1], cleaned_anchors[2]
    connectors: List[str] = list(register["energetic_connectors"])
    hook_conn = connectors[0]
    discovery_conn = connectors[1] if len(connectors) > 1 else connectors[0]
    detail_conn = connectors[2] if len(connectors) > 2 else connectors[0]
    accent_conn = connectors[3] if len(connectors) > 3 else connectors[0]

    # Compute act boundaries cleanly proportional to total duration
    act1_end = min(3.0, round(total_duration * 0.12, 2))
    act2_end = round(total_duration * 0.46, 2)
    act3_end = round(total_duration * 0.80, 2)
    nat_breath_dur = round(min(1.5, max(0.9, total_duration * 0.038)), 2)
    nat_breath_start = round(act2_end + 0.4, 2)
    nat_breath_end = round(min(act3_end - 1.0, nat_breath_start + nat_breath_dur), 2)

    cta_template = str(register["interactive_cta_templates"][0])
    cta_line = cta_template.format(
        option_a="الخيار الأول",
        option_b="الخيار الثاني",
        topic=clean_topic,
    )

    act1_spoken = f"{hook_conn}! تسمعون صوت اللحظة عند {clean_topic} خلال ٣ ثواني بس؟"
    act2_spoken = (
        f"شوفوا {discovery_conn} كيف {anchor_1} يملي الكادر قدام عينك، "
        f"و{anchor_2} يخلي اللقطة حية من أول نظرة!"
    )
    act3_spoken = (
        f"[تنفّس صوت طبيعي {nat_breath_dur:.1f} ثانية] "
        f"اسمعوا {detail_conn} — {accent_conn}، {anchor_3} بزاوية قريبة تعطيك الإحساس الحقيقي بدون أي تجميل!"
    )
    act4_spoken = f"{cta_line} (اربط آخر كلمة بسلاسة مع أول لقطة للعودة التلقائية)."

    speaking_wps = 2.3
    acts: List[Dict[str, Any]] = [
        {
            "act_number": 1,
            "act_id": "curiosity_pov_interruption",
            "title_en": "Curiosity / POV Interruption",
            "title_ar": "مقاطعة الفضول ولقطة المنظور الأول",
            "start_s": 0.0,
            "end_s": act1_end,
            "duration_s": act1_end,
            "word_budget_ar": max(5, int(round(act1_end * speaking_wps))),
            "visual_direction": (
                "Open mid-motion on the strongest concrete sensory action in frame "
                "(hands pouring, steam rising, or rapid POV step-in). Zero static establishing slate."
            ),
            "audio_and_nat_sound_cue": (
                "Sharp diegetic transient on Frame 0 (sizzle/clink/crowd cheer) + immediate spoken hook."
            ),
            "spoken_template_ar": act1_spoken,
            "coaching_rules_ar": [
                "ممنوع التحية الطويلة أو التعريف بالاسم في أول ٣ ثوانٍ.",
                "اربط أول جملة بما يُرى فعلياً في الإطار ١٠٠٪ (قاعدة ١:١).",
            ],
        },
        {
            "act_number": 2,
            "act_id": "sensory_discovery",
            "title_en": "Sensory Discovery",
            "title_ar": "الاكتشاف الحسّي الملموس",
            "start_s": act1_end,
            "end_s": act2_end,
            "duration_s": round(act2_end - act1_end, 2),
            "word_budget_ar": max(10, int(round((act2_end - act1_end) * speaking_wps))),
            "visual_direction": (
                f"Cut on movement at {act1_end:.1f}s into close-up macro/medium shots showing "
                f"'{anchor_1}' and '{anchor_2}'. Keep 80%+ clean hard/J/L cuts."
            ),
            "audio_and_nat_sound_cue": (
                "4–6f pre-lip J-Cut audio lead into the discovery beat; sidechain music bed -10 dB under VO."
            ),
            "spoken_template_ar": act2_spoken,
            "coaching_rules_ar": [
                "استخدم أسماء ملموسة وأرقاماً حقيقية بدلاً من الصفات العامة المستهلكة.",
                "حافظ على وتيرة ١٢–١٥ حرفاً عربياً بالثانية لراحة الاستيعاب.",
            ],
        },
        {
            "act_number": 3,
            "act_id": "live_micro_detail_and_nat_sound_breath",
            "title_en": "Live Micro-Detail & Nat-Sound Breath",
            "title_ar": "التفصيل المجهري الحي وتنفّس الصوت الطبيعي",
            "start_s": act2_end,
            "end_s": act3_end,
            "duration_s": round(act3_end - act2_end, 2),
            "word_budget_ar": max(
                8,
                int(round(max(2.0, (act3_end - act2_end) - nat_breath_dur) * speaking_wps)),
            ),
            "visual_direction": (
                f"Midpoint 50% re-hook pattern interrupt: tight detail insert of '{anchor_3}' "
                "or human micro-reaction face shot while VO drops out briefly."
            ),
            "audio_and_nat_sound_cue": (
                f"Nat-Sound Breath Window ({nat_breath_start:.2f}s–{nat_breath_end:.2f}s): pause VO "
                "completely so real ambient sizzle/laughter/footsteps surge +4 dB, then re-enter crisp."
            ),
            "spoken_template_ar": act3_spoken,
            "coaching_rules_ar": [
                "اترك فراغاً مقصوداً للصوت الطبيعي (١.٠–١.٥ ثانية) لكسر رتابة التعليق المستمر.",
                "اجعل إعادة الشدّ في منتصف الفيديو مبنية على تفصيل صغير لم يلاحظه المشاهد أولاً.",
            ],
        },
        {
            "act_number": 4,
            "act_id": "interactive_comment_challenge_cta",
            "title_en": "Interactive Comment Challenge CTA",
            "title_ar": "خاتمة تحدّي التعليقات والربط الحلقي",
            "start_s": act3_end,
            "end_s": total_duration,
            "duration_s": round(total_duration - act3_end, 2),
            "word_budget_ar": max(6, int(round((total_duration - act3_end) * speaking_wps))),
            "visual_direction": (
                "Hero payoff reveal or split-choice visual cue + match-frame motion bridge back to "
                "Frame 0 for seamless 100%+ replay looping."
            ),
            "audio_and_nat_sound_cue": (
                "Upbeat smiling cadence on question inflection; clean tail reverb so audio loops naturally."
            ),
            "spoken_template_ar": act4_spoken,
            "coaching_rules_ar": [
                "اختم بسؤال ثنائي الاختيار أو منشن طبيعي بلهجة الجمهور لا بنداء إعلاني جامد.",
                "تأكد من تطابق آخر حركة كاميرا مع أول إطار لتشجيع إعادة المشاهدة.",
            ],
        },
    ]

    assembled_sample_script_ar = " ".join(
        [
            act1_spoken,
            act2_spoken,
            act3_spoken.replace(f"[تنفّس صوت طبيعي {nat_breath_dur:.1f} ثانية] ", ""),
            cta_line,
        ]
    )
    self_lint_report = lint_anti_cliche_and_creator_energy(
        assembled_sample_script_ar,
        dialect=dialect_code,
        content_type="event_reel",
    )

    return {
        "engine_version": ENGINE_VERSION,
        "topic": clean_topic,
        "dialect": dialect_code,
        "dialect_label_ar": register["label_ar"],
        "region_en": register["region_en"],
        "duration_s": total_duration,
        "sensory_anchors": [anchor_1, anchor_2, anchor_3],
        "nat_sound_breath_windows": [
            {
                "start_s": nat_breath_start,
                "end_s": nat_breath_end,
                "duration_s": round(nat_breath_end - nat_breath_start, 2),
                "purpose": "Diegetic natural sound breath to reset listener ear and boost realism.",
            }
        ],
        "acts": acts,
        "assembled_sample_script_ar": assembled_sample_script_ar,
        "self_lint_report": self_lint_report,
        "tts_style_prompt_en": register["tts_style_prompt_en"],
        "phoneme_qa_065x_checklist": [
            f"Verify dialect phonology at 0.65x speed (atempo=0.65): {register['phonology_notes']}",
            "Check initial stem vowels (Fatha [a] vs unintended passive Damma [u] or Fusha prosthetic أَ).",
            "Confirm crisp Shadda consonant gemination and zero clipped final syllables before export.",
        ],
    }


# ---------------------------------------------------------------------------
# 7. CLI Entry Point (`lint`, `dialects`, `blueprint`)
# ---------------------------------------------------------------------------

def _configure_utf8_stdout() -> None:
    """Ensure UTF-8 output on Windows consoles so Arabic JSON prints cleanly."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def _cmd_lint(args: argparse.Namespace) -> int:
    """Handle `lint` subcommand."""
    text = str(args.text or "")
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    report = lint_anti_cliche_and_creator_energy(
        text,
        dialect=args.dialect,
        content_type=args.content_type,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


def _cmd_dialects(args: argparse.Namespace) -> int:
    """Handle `dialects` subcommand."""
    if args.dialect:
        code = _validate_dialect_code(args.dialect, allow_auto=False)
        payload: Dict[str, Any] = {
            "engine_version": ENGINE_VERSION,
            "dialect": code,
            "register": DIALECT_CREATOR_REGISTERS[code],
        }
    elif args.summary:
        payload = {
            "engine_version": ENGINE_VERSION,
            "count": len(DIALECT_CREATOR_REGISTERS),
            "dialects": [
                {
                    "code": code,
                    "label_ar": reg["label_ar"],
                    "region_en": reg["region_en"],
                    "sample_connectors": reg["energetic_connectors"][:5],
                }
                for code, reg in DIALECT_CREATOR_REGISTERS.items()
            ],
        }
    else:
        payload = {
            "engine_version": ENGINE_VERSION,
            "count": len(DIALECT_CREATOR_REGISTERS),
            "dialects": DIALECT_CREATOR_REGISTERS,
        }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def _cmd_blueprint(args: argparse.Namespace) -> int:
    """Handle `blueprint` subcommand."""
    anchors: List[str] = []
    for raw in args.sensory_anchors or []:
        for piece in str(raw).split(","):
            cleaned = piece.strip()
            if cleaned:
                anchors.append(cleaned)
    blueprint = build_interactive_creator_script_blueprint(
        args.topic,
        dialect=args.dialect,
        sensory_anchors=anchors or None,
        duration_s=args.duration,
    )
    print(json.dumps(blueprint, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build argument parser for CLI subcommands (`lint`, `dialects`, `blueprint`)."""
    parser = argparse.ArgumentParser(
        prog="storytelling_and_dialect_energy.py",
        description=(
            "CineFlow AI Studio v15.0.0 — 15-Dialect Creator Energy & "
            "Anti-Cliché Sensory Storytelling Engine."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    lint_p = subparsers.add_parser(
        "lint",
        help="Lint a spoken script for banned clichés, brochure stiffness, and creator energy.",
    )
    lint_group = lint_p.add_mutually_exclusive_group(required=True)
    lint_group.add_argument("-t", "--text", help="Inline spoken script text to lint.")
    lint_group.add_argument("-f", "--file", help="Path to UTF-8 text file containing script.")
    lint_p.add_argument(
        "-d",
        "--dialect",
        default="AUTO",
        help="Target dialect code (15 dialects) or AUTO (default: AUTO).",
    )
    lint_p.add_argument(
        "-c",
        "--content-type",
        default="event_reel",
        help="Content genre (e.g., event_reel, street_food, vlog, marketing_reel, documentary).",
    )
    lint_p.set_defaults(func=_cmd_lint)

    dialects_p = subparsers.add_parser(
        "dialects",
        help="List all 15 Arab regional dialect creator registers or inspect one register.",
    )
    dialects_p.add_argument(
        "-d",
        "--dialect",
        default="",
        help="Optional single dialect code to inspect.",
    )
    dialects_p.add_argument(
        "--summary",
        action="store_true",
        help="Output compact 15-dialect overview.",
    )
    dialects_p.set_defaults(func=_cmd_dialects)

    bp_p = subparsers.add_parser(
        "blueprint",
        help="Build a 4-act non-cliché sensory creator script blueprint.",
    )
    bp_p.add_argument("-t", "--topic", required=True, help="Video topic or subject.")
    bp_p.add_argument(
        "-d",
        "--dialect",
        default="GULF_COASTAL",
        help="One of the 15 official dialect codes (default: GULF_COASTAL).",
    )
    bp_p.add_argument(
        "-a",
        "--sensory-anchors",
        action="append",
        default=[],
        help="Concrete sensory anchors (comma-separated or passed multiple times).",
    )
    bp_p.add_argument(
        "--duration",
        type=float,
        default=35.0,
        help="Target total duration in seconds (default: 35.0).",
    )
    bp_p.set_defaults(func=_cmd_blueprint)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Execute CLI subcommands and return exit code."""
    _configure_utf8_stdout()
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
