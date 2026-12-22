# 12 — Human-Level Arabic Dialectology, Cultural Anthropology, Social Etiquette & Media/Advertising Psychology

This reference equips the agent with human-level linguistic intuition, Arab/Gulf cultural and social etiquette (`الأعراف المجتمعية`), visual wardrobe/prop accuracy, and behavioral media/advertising psychology so every script, visual prompt, and edit feels authored by a seasoned native creative director.

---

## Part 1 — Deep Arabic Dialectology & Sociolinguistic Matrix (`15` Dialects)

Never mix lexical markers from different regions inside a single character's speech (e.g., never put Egyptian `دلوقتي` or Levantine `هلق` inside a Saudi Najdi or Gulf speaker's mouth), and never translate English idioms literally (`"حرفياً هذا يغير اللعبة"` -> replace with natural native phrasing like `"هالشي يفرق معك من أول تجربة"`). All 15 official registers below are mirrored programmatically in `scripts/storytelling_and_dialect_energy.py` (`DIALECT_CREATOR_REGISTERS`).

| Dialect Code | Region | Key Phonological Shifts & Prosody | Authentic Everyday Connectors & Idioms | Anti-Cringe / Forbidden Mixes |
| :--- | :--- | :--- | :--- | :--- |
| **`SAUDI_NAJDI`** | Riyadh, Qassim, Central KSA | `ق -> گ` (`قال -> گال`), `ك -> تس/چ` in select feminine suffixes; measured, confident cadence | `وش رايكم، وش دعوة، أبشر، لا تشيل هم، توّنا، الصدق، يبي لها، حيل، من جدك` | Do not mix Hijazi `دحين / مرّة` or Kuwaiti `وايد / معود`. |
| **`SAUDI_HIJAZI`** | Jeddah, Makkah, Madinah | `ق -> گ` (or `أ` in select urban words), `ث -> ت / س`, melodic urban rhythm | `دحين، إيش رايكم، مرّة، عشان كدا، سيبك، يا سيدي، على طول، من جد، فين` | Do not mix Najdi `وش دعوة` or Eastern `چيف`. |
| **`SAUDI_SHARQAWI`** | Dammam, Khobar, Al-Ahsa, Qatif | Warm coastal cadence; shares Gulf `ج -> ي` (`ريال` for `رجال`) in traditional speech | `يا جماعة الخير، الحين، شخباركم، ما قصرت، يبيله، خوش، عساكم على القوة، مو صاحي` | Keep distinct from inland Najdi or western Hijazi. |
| **`BAHRAINI_URBAN_CREATOR`** | Bahrain (Manama, Muharraq & Urban Coastal) | Bright, warm, fast-engaging urban coastal cadence; voiced `ق -> گ`, palatalized `ج -> ي` (`يي/تيي`), crisp `Shadda` (`كلش / حار بحار`), soft `-ah` pause endings | `يا جماعة شوفوا، هني، بروحها، ترى طافكم، حار بحار، شلون، وياك، ربعك، يبيله، خوش، كلش، الكشخة، طالعوا` | Never overwrite `هني / بروحها / حار بحار` into stiff brochure MSA or non-Gulf fillers. |
| **`KUWAITI`** | Kuwait City | Expressive, fast-paced theatrical & conversational cadence; `ك -> چ` (`چذي`), `ج -> ي` (`ياي`) | `شنو هذا، شدعوة، صج، وايد، يا معود، يبه، اشلونكم، چذي، خوش شي، تو الناس، ماكو` | Do not replace `وايد` with `مرّة` or `كثير`. |
| **`QATARI`** | Doha | Dignified, warm, polished Gulf cadence; `ق -> گ`, `ج -> ي` | `شخباركم، يا الربع، الحين، ما عليك زود، يبيله، صج، كفو، لبيه، عجيب، مرتب` | Avoid non-Gulf fillers or corporate brochure narration. |
| **`EMIRATI`** | Abu Dhabi, Dubai, Sharjah (`الرمسة`) | Distinct `ج -> ي` (`مسيد، يديد، ريال`), `ك -> چ` (`چيف حالك`) | `اشحالكم، هيه، ما يقصر، غاوي، وايد غاوي، يديد، يا ريال، فالك طيب، مرحبا الساع، شو ها` | Never use `أيوة` instead of Emirati `هيه`. |
| **`OMANI`** | Muscat, Nizwa, Salalah | Clear, courteous cadence; retains `ق` or `گ` by region, distinctive `مو / تو / واجد` intonation | `كيف الحال، مو الأخبار، مو رايكم، غاوي واجد، تو، حياكم، أحسنت، زين واجد` | Respect Omani dress (`الدشداشة العمانية والكمّة أو المصر`) in visuals. |
| **`GULF_COASTAL`** | Pan-Gulf Coastal Neutral Register | Warm, broadly intelligible coastal prosody; `ق -> گ` (`گعد`), `ج -> ي` in select words | `شحالكم، شخباركم، الحين، جذي، يا خويي، عيل، خلكم وياي، شوفوا الفرق، ما عليه كلام، كلش حلو` | Never overwrite `جذي / الحين` into stiff MSA. |
| **`IRAQI`** | Baghdad, Basra | Rich Mesopotamian rhythm; `ق -> گ` (`گلب`), `ك -> چ` (`چبير`) | `شلونكم، شكو ماكو، هسه، كلش زين، آني، عاشت إيدك، تدلل، يمعود، فد شي، تخبل` | Never mix Gulf `الحين` with Iraqi `هسه`. |
| **`LEVANTINE`** | Damascus, Beirut, Amman, Jerusalem | Soft urban flow; `ق -> ء` (urban Damascus/Beirut) or `گ` (rural/Jordanian) | `شو رأيكم، هلأ، كتير، كرمال، عنجد، تكرم عينك، شوفولي، مو معقول، والله غير شكل` | Keep Syrian, Lebanese, and Jordanian nuances consistent per speaker. |
| **`EGYPTIAN`** | Cairo, Alexandria | High-wit, rhythmic, punchy delivery; `ج -> g` (hard `G`), `ق -> ء` | `إزيكم، دلوقتي، كده، أوي، مفيش، يا باشا، بص بقى، مش هتصدق، جامد أوي، استنى بس` | Never pronounce `ج` as soft `J` in Cairo dialect TTS. |
| **`YEMENI`** | Sanaa, Aden, Taiz & Urban Yemen | Warm, expressive, grounded cadence; voiced `ق -> گ` in highland registers, rich rhythmic emphasis | `كيفكم، ذحين، ما بش، قدك، يا خبير، والله رهيب، أبسر، حالي قوي، مليح، خليك معي` | Never flatten `ذحين / أبسر / ما بش` into generic MSA or mix Levantine/Egyptian slang. |
| **`SUDANESE`** | Khartoum, Omdurman & Urban Sudan | Warm, melodic, deeply engaging storytelling rhythm; voiced `ق -> گ`, expressive vowel elongation on praise words | `كيفنكم، هسي، شديد، يا زول، الليلة، مافي كلام، حاجة سمحة، سمح شديد، أسمعني، والله مبالغة` | Never mix Gulf `الحين` or Egyptian `دلوقتي` with Sudanese `هسي`. |
| **`MAGHREBI`** | Casablanca, Algiers, Tunis | Fast consonant-clustered rhythm; for pan-Arab reach use **White Darija (`الدارجة البيضاء`)** | `كيدايرين، دابا، بزاف، برشا، واش، مزيان، شوفوا دابا، على خاطر، مرحبا بيكم، واعر بزاف` | Avoid heavy local slang when targeting GCC audiences; use clear White Darija. |

---

## Part 2 — Cultural Anthropology, Social Etiquette & Visual Semiotics (`الأعراف المجتمعية والرمزية البصرية`)

Generative video models frequently commit cultural blunders unless explicitly constrained in the visual prompt. Enforce these **6 Cultural Authenticity Laws (`audit_cultural_and_dialect_authenticity`)**:

1. **The Arabic Coffee (`القهوة العربية / السعودية`) & Majlis Hand Etiquette Law**:
   - **Hard Cultural Rule**: The host **always holds the `Dallah` (`الدلة`) in the LEFT hand** and **presents/receives the `Finjan` (`الفنجان`) with the RIGHT hand** (`Dallah in left hand, Finjan offered with right hand`). Offering a `Finjan` or food with the left hand is a severe social faux pas in Arab/Islamic culture.
   - **Cup Fill Level**: An authentic Arabic `Finjan` is poured to **one-third full (`bottom third of the finjan`)** — filling it to the brim signals "drink and leave", whereas a small pour honors the guest with repeated fresh pours.
2. **Right-Hand Protocol (`تيامُن — أخذ وعطاء وأكل باليمين`)**:
   - All eating, drinking, shaking hands, handing over gifts/products, and greeting gestures must explicitly specify `with his/her right hand` in the English visual prompt so the video model does not default to a left-handed gesture.
3. **Regional Gulf & Arab Wardrobe Precision (`دقة الهوية البصرية للأزياء`)**:
   - **Saudi**: Crisp white `Thobe` (`ثوب سعودي بياقة قلاب أو سادة`), red-and-white `Shemagh` (`شماغ`) or white `Ghutra` (`غترة`) held by a black double-cord `Iqal` (`عقال أسود`).
   - **Emirati**: Collarless `Kandura` (`كندورة إماراتية بدون ياقة`) with dangling tassel (`فرخة / طربوشة`) and `Ghutra` tied in `Hamdaniya / Asama` (`عصامة`) or with `Iqal`.
   - **Omani**: Collarless `Dishdasha` with asymmetrical tassel (`فراخة`) and embroidered `Kuma` (`كمّة عمانية`) or folded `Mussar` (`مصر عماني`).
   - **Coastal Gulf / Kuwaiti / Qatari**: Tailored `Thobe / Dishdasha` with classic `Ghutra` and `Iqal` (with subtle regional collar and drape differences).
4. **Intergenerational Respect (`توقير الكبير وبر الوالدين`)**:
   - Younger characters stand when an elder enters, pour coffee for the elder first, kiss the forehead/head of parents (`يقبل رأس والده/والدته`), and never sit with the soles of their shoes pointing toward another person in the Majlis (`never show shoe soles facing guests`).
5. **Modesty & Family Context (`الحشمة والذوق العام`)**:
   - Ensure wardrobe, physical interactions, and background settings respect local cultural norms (no clinking glasses in toast gestures that mimic alcohol toasts in family/GCC commercials, no inappropriate background props).
6. **Seasonal & Cultural Moment Anchors**:
   - **Ramadan (`رمضان`)**: Warm lantern/sunset `Iftar` table anticipation, spiritual calm, generosity, family gathering around dates and coffee.
   - **Eid (`العيد`)**: Crisp morning `Bakhoor` (`بخور وعود`), `Eidiya` (`العيدية`), joyful greetings (`عساكم من عواده / عيدكم مبارك`).
   - **Winter / Kashta (`موسم الشتاء والكشتة`)**: Desert dunes at twilight, glowing `Samar` firewood (`شبة النار`), wool `Farwa` or `Bisht`, steaming tea on embers.

---

## Part 3 — Business, Media, Advertising & Neuro-Cinematic Psychology (`عبقرية الإعلام والإعلان والتسويق`)

### 3.1 Eugene Schwartz's 5 Stages of Market Awareness -> Video Hook Mapping
Match the first `3.0 seconds` of every video to the audience's exact awareness stage:
1. **`Unaware` (لا يعلم بوجود المشكلة)**: Open with a **relatable human story, visceral emotion, or surprising cultural observation** — never open with a product name or price.
2. **`Problem-Aware` (يشعر بالمشكلة ولا يعرف الحل)**: Open by **naming and visualizing the exact frustration** (`pain_point` hook) in the first `1.5s`.
3. **`Solution-Aware` (يعرف الحلول العامة ولا يعرف منتجك)**: Open with a **contrarian mechanism comparison** (`contrarian` / `visual_payoff` hook) showing *why* standard options fail and how your mechanism works physically.
4. **`Product-Aware` (يعرف منتجك ومتردد)**: Open with **tangible social proof, objection busting, or a side-by-side stress test** (`authority` hook).
5. **`Most Aware` (جاهز للشراء وينتظر العرض)**: Open directly with the **hero product, limited-time offer, and frictionless CTA**.

### 3.2 Kahneman System 1 / System 2 & Visual Cognitive Ease
- **System 1 (Fast, Intuitive, Emotional — `0.0s–3.0s`)**: Processes faces, eye direction, physical motion, high-contrast color, and concrete sensory actions (`pouring espresso crema`, `slicing crisp crust`) in `< 200ms`.
- **System 2 (Slow, Analytical, Logical — `3.0s–12.0s`)**: Activates only after System 1 is hooked. Feed System 2 **one concrete number or mechanism per card** (`<= 6 words` on screen, `>= 84px` headline) while keeping visual motion alive.
- **The Concrete Noun Law**: Replace abstract marketing adjectives (`"منتج مبتكر بجودة استثنائية"`) with tangible sensory proof (`"قهوة محمصة اليوم على حطب السمر، توصلك خلال 24 ساعة"`).

### 3.3 Binet & Field Dual-Engine Advertising Law + Cialdini's 6 Triggers
- **Brand Building (`60%` Emotional Memory)**: Uses human warmth, humor, cultural belonging, and distinctive brand assets (sonic logo, signature color palette, recurring character).
- **Sales Activation (`40%` Immediate Response)**: Uses clear problem-solution demonstration, **Social Proof** (`الكل يسأل عنه`), **Authority** (`خبرة 20 سنة`), **Scarcity/Urgency** (`الكمية محدودة لهالموسم`), and **Risk Reversal** (`ضمان استرجاع كامل`).

### 3.4 2026 Social Platform Retention Engineering (`TikTok / Reels / Shorts / Snap / LinkedIn`)
- **`0.0s–1.5s` (`Scroll-Stop Gate`)**: Must combine **(a) physical camera/subject movement**, **(b) a 3–4 word high-contrast Arabic hook headline**, and **(c) an immediate spoken curiosity gap** (zero throat-clearing, zero `"السلام عليكم معكم فلان في هذا الفيديو سنتحدث عن..."`).
- **`3.0s` (`Hold Rate Gate >= 65%`)**: First visual cut or camera angle shift happens between `1.8s` and `2.8s`.
- **`50%` Midpoint (`Re-Hook Gate`)**: Introduce a pattern interrupt ("والأهم من هذا كله..." + window state shift `FULL -> CARD` or B-Roll mechanism reveal) to prevent mid-video swipe-away.
- **Final `1.5s` (`Seamless Loop Gate`)**: Match the outgoing camera framing and ambient tone to Frame 0, or end the spoken sentence so it grammatically bridges back into the first word of the hook (`100%+` replay loop).

---

## Part 4 — Anti-Cliché Sensory Storytelling & High-Energy Creator Register Law (`قانون السرد الحسّي ومكافحة الكليشيهات`)

Executable enforcement engine: `scripts/storytelling_and_dialect_energy.py` (`lint_anti_cliche_and_creator_energy`, `build_interactive_creator_script_blueprint`, `DIALECT_CREATOR_REGISTERS`, `BANNED_CLICHE_PATTERNS`).

### 4.1 Why Brochure Fusha Kills Short-Form Retention
- **The `< 300ms` Banner-Blindness Trigger**: Opening an `event_reel`, `street_food`, `vlog`, or `marketing_reel` with corporate press-release Arabic (`نقدم لكم`, `يسرنا أن`, `يعد من أبرز`, `مرحباً بكم في`, `نأخذكم في جولة`, `أعزائي المشاهدين`, `في هذا الفيديو سنتحدث`) immediately activates viewer ad-avoidance in Kahneman System 1 and collapses `0.0s–3.0s` Hold Rate below `40%`.
- **Peer-to-Peer Creator Register vs. Newsreader Register**: Short-form audiences stay for a **friend sharing a live sensory discovery**, not a formal announcer reading a hotel brochure. Reserve formal MSA strictly for documentaries, academic explainers, and institutional statements; use one of the **15 regional creator registers** (`DIALECT_CREATOR_REGISTERS`) for conversational reels, food/event coverage, vlogs, and social marketing.
- **Hard Quality Gate**: Every creator script must pass `lint_anti_cliche_and_creator_energy(...)` with **`cliche_count == 0` AND `interactive_energy_score >= 65`** (target **`>= 80`** for flagship reels), combining 5 measurable signals:
  1. Direct 2nd-person viewer address (`شوفوا / تخيل / اسمعوا / يا جماعة / وياك`).
  2. Spoken curiosity question (`؟` / `?` or colloquial interrogative).
  3. Concrete sensory anchors (`>= 2` visible/audible details or real numbers).
  4. Authentic regional dialect connectors from a single consistent dialect register.
  5. Interactive viewer CTA challenge (binary choice, friend mention, or `1–10` rating prompt).

### 4.2 The `54` Banned Social-Media & Brochure Clichés (`BANNED_CLICHE_PATTERNS`)
Never ship any of these overused phrases (matched harakat-insensitively so diacritized variants like `أجواء لا تُفوّت` and `أجواء لا تُفوَّت` are caught automatically):

| Category | Banned Arabic Clichés (`36`) | Banned English Clichés (`18`) | Concrete Sensory Replacement Strategy |
| :--- | :--- | :--- | :--- |
| **Brochure Hype & Empty Adjectives** | `أجواء لا تفوت` (`أجواء لا تُفوّت` / `أجواء لا تُفوَّت`), `تجربة استثنائية`, `تجربة لا مثيل لها`, `تجربة فريدة`, `تجربة لا تنسى`, `ليلة مليئة بالحياة`, `ليلة لا تنسى`, `سحر المكان`, `وجهتك الأولى`, `عالم من`, `رحلة استثنائية`, `مزيج ساحر`, `مليئة بالذكريات`, `حيث يلتقي`, `الأصالة والمعاصرة`, `أجواء ساحرة`, `أجواء مميزة`, `أوقات لا تنسى`, `يلبي جميع الأذواق`, `يناسب جميع أفراد العائلة`, `كل ما تتمناه`, `لحظات ساحرة`, `أفضل ما في` | `unforgettable experience`, `like never before`, `hidden gem`, `something for everyone`, `vibrant atmosphere`, `memories that last a lifetime`, `a feast for the senses`, `where tradition meets modernity`, `your ultimate destination`, `next level experience` | Replace every abstract adjective with **one visible/audible physical proof from the current shot** (steam rising in `3s`, crisp crunch sound, lantern glow on stone, queue movement, real reaction laugh, or concrete number). |
| **Food, Luxury & Corporate Jargon** | `نكهات عالمية`, `حكاية الفخامة`, `بأعلى معايير الجودة`, `في كل زاوية` | `culinary journey`, `world-class flavors`, `elevate your experience`, `magic in every corner` | Name **2 literal ingredients, textures, temperatures, or craft surfaces** visible on screen (`smoky pepper`, `melted cheese`, `hot griddle sizzle`, `hand-poured copper finjan`) and point to one specific corner in frame. |
| **Throat-Clearing Openers** | `مرحبا بكم في` (`مرحباً بكم في`), `نأخذكم في جولة`, `السلام عليكم معكم`, `في هذا الفيديو سنتحدث`, `اكتشفوا معنا` | `welcome back to my channel`, `in this video we will` | Delete the greeting completely. Cut directly into mid-motion action + a `0–3s` spoken curiosity question. |
| **Stiff CTAs & Literal Translation Cringe** | `لا تفوتوا الفرصة`, `خيارك الأمثل`, `لا تترددوا في`, `حرفيا هذا يغير اللعبة` | `don't miss out`, `game changer` | End with a **natural dialect comment challenge** (`أي واحد تختار؟`, `منشن ربعك`, `كم تعطيه من ١٠؟`) and authentic Arabic phrasing instead of translated English buzzwords. |

### 4.3 Concrete Sensory Micro-Observations & The 4-Act Creator Blueprint (`1:1` Frame Lock)
Bind every spoken sentence **`1:1` to what is literally visible or audible in the active video clip** (never narrate invisible hype over unrelated B-roll):
1. **Act 1 (`0.0s–3.0s`) — Curiosity / POV Interruption**: Open on the highest-energy physical transient (sizzle, pour, step-in, reveal) paired with a short spoken curiosity hook and zero throat-clearing.
2. **Act 2 (`3.0s–46%`) — Sensory Discovery**: Deliver `>= 2` concrete micro-observations (texture, heat, sound, color contrast, or specific timing/quantity) in the speaker's authentic regional dialect at `12–15 Arabic chars/s` (`~2.2–2.4 words/s`).
3. **Act 3 (`46%–80%`) — Live Micro-Detail & Nat-Sound Breath**: Insert a deliberate **`1.0s–1.5s` Nat-Sound Breath Window** where voiceover pauses completely and real diegetic sound (griddle sizzle, cup clink, crowd applause, laughter) lifts `+4 dB`, followed by a midpoint `50%` re-hook highlighting a subtle close-up detail viewers almost missed.
4. **Act 4 (`80%–100%`) — Interactive Comment Challenge CTA & Loop Bridge**: Close with an authentic dialect question (`Option A vs. Option B`, friend mention, or `1–10` score) whose final camera motion and cadence loop seamlessly back into Frame 0.

### 4.4 Pairing `Gemini 3.8 Flash TTS` Energetic Prosody with `0.65x` Dialect Phoneme QA
- **Voice Style Prompting (`Gemini 3.8 Flash TTS`)**: Always pass the register's `tts_style_prompt_en` from `DIALECT_CREATOR_REGISTERS` alongside clean morphological/dialect-accurate Arabic phrasing (never blind heuristic all-Fatha vocalization). Specify: warm smiling momentum, brisk conversational cadence, natural micro-breaths before punchlines, faithful regional consonant *makhraj*, and **zero formal Fusha case endings (`-un / -in / -ti / -tu`)**.
- **Mandatory `0.65x` Phoneme Microscope Gate**: Before mixing or upscaling, render a slowed verification clip (`ffmpeg -i voice.wav -af "atempo=0.65" voice_065x.wav`) and audit every critical dialect word for:
  1. **Initial stem vowel accuracy**: Natural `Fatha [a]` vs. unintended passive `Damma [u]` or Fusha prosthetic `أَ [aw-]`.
  2. **Consonant gemination (`Shadda`)**: Crisp doubled consonants in authentic dialect intensifiers (`كلش`, `توّنا`, `مرّة`, `عنجد`, `شديد`).
  3. **Exact regional consonant *makhraj***: Hard `[g]` for Cairo `ج`, voiced `[g]` for Gulf/Najdi/Bahraini/Iraqi/Yemeni/Sudanese `ق`, palatal `ج -> ي` or affricate `ك -> چ` only where authentic to the locked dialect.
  4. **Word-final pause softening**: Conversational `-ah` / quiet consonant release rather than stiff broadcast `-ti / -tu`.
  5. **Zero clipped syllables**: Confirm clean word edges entering and exiting the Act 3 Nat-Sound Breath window and final loop seam.
