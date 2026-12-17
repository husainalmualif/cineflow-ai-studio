# الدليل الموحد: توليد الموسيقى والأغاني بـ `Lyria 4` (`Flow Music` `48kHz`)، الترسانة الكاملة لـ `Google AI Studio` (`Omni 1.2` API & `Forensic QA`)، وتنسيق حزم المهارات الـ 11 بلا تضارب (`v10.0.0`)

يمثّل هذا المرجع الدستور التنفيذي للإصدار **`v10.0.0`** من **CineFlow AI Studio** بصفته **المنسّق الأعلى (Master Showrunner & Zero-Collision Orchestrator)** الذي يدمج:
1. توليد الموسيقى التصويرية والأغاني المخصصة بتردد **`48 kHz`** عبر **`Lyria 4` (`lyria-4`)** في **[Flow Music](https://www.flowmusic.app/s)** وواجهة `v1beta/interactions` (مع تعديل المسارات المنفردة `Single-Stem Edit` لتفريغ جيب التعليق الصوتي، وإيقاف `lyria-realtime-exp` المتوقف في `15 ديسمبر 2026`).
2. الترسانة الحية الكاملة لـ **[Google AI Studio](https://aistudio.google.com/)** (`Gemini 3.8 Flash TTS` مع 40 وسم أداء صوتي، `Nano Banana 3` بخلفية شفافة `RGBA`، `Gemini Omni 1.2 Flash` حتى `4K` عبر `Interactions API` مع `6` صور مرجعية و`3` فيديوهات مرجعية `<= 3s`، **`Lyria 4`** حتى `5` دقائق `307s`، `Genie 4`، وثلاثي الفحص الجنائي للفيديو والصوت: **`Gemini Decision 1` + `Gemini Transcribe 1` + `Gemini Robotics-ER 2`**).
3. التفويض الذكي إلى **الإضافات الـ 11 المثبتة (`385` مهارة نشطة بلا أي تضارب)** مع بوابة التنبيه المسبق الإلزامية (`GATE 1B`).

---

## 1. قانون منع التضارب وتنسيق حزم المهارات الـ 7 (`Zero-Collision Plugin Orchestration`)

> **القاعدة الذهبية:** لا تنسخ محتوى أي مهارة من الإضافات المثبتة إلى داخل `cineflow-ai-studio` ولا تُبقِ مجلدات مكررة (`.agents/` أو `studio/`). يُفوِّض `cineflow-ai-studio` المهام التخصصية عبر الاسم الدقيق لكل مهارة داخل إضافتها، مع تدقيق دوري عبر `python scripts/lint_package.py audit-collisions`.

### خريطة الإضافات الـ 7 والتوجيه الدقيق

| الإضافة (`Plugin`) | المهارات المحورية (`Exact Skill Names`) | متى يفوّض `cineflow-ai-studio` إليها؟ |
| :--- | :--- | :--- |
| **`video-ad-editor`** (`6`) | `video-ad-editor`, `montage-video`, `motion-video`, `podcast-video`, `review-video`, `thumbnail-video` | ريلات وإعلانات `9:16` عربية مع قص شعر ناعم (`BiRefNet`)، كابشن عربي متزامن، مراجعات منتجات، شروحات أجهزة `3D` بالحبر (`60fps`)، بودكاست متعدد الكاميرات، وأغلفة `1:1` / ثمبنيل يوتيوب `16:9`. |
| **`b-studio`** (`3`) | `edit-studio`, `studio-chat`, `video-edit` | التحكم التفاعلي بالتايم لاين داخل برنامج **B Studio** على ويندوز/ماك، وبناء مونتاج المحتوى العربي العمودي بلا فقدان للصوت أو اللون. |
| **`beat-sync-suite`** (`4`) | `beat-sync-edit`, `beatsync-engine`, `audio-ducking`, `caption-styling` | القطع المتزامن على الإيقاع (`4-stage Python pipeline` أو محرك `BeatSync-Engine` مع `Qwen3.5-2B` وتسريع `Vulkan/NVENC`)، وتخفيت الموسيقى القياسي وتنسيق الكابشن للهواتف. |
| **`hyperframes`** (`15`) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `motion-doctrine`, `cut-the-curve`, `seam-craft`, `captions-overlay`, `oversized-cursor`, `reverse-any-video`, `style-sampling`, `remotion-to-hyperframes`, `figma`, `slideshow`, `changelog-video` | الفيديوهات البرمجية `HTML/GSAP`، قوانين الحركة والوصلات المتطابقة (`Cut-the-Curve` و`Seam Craft`)، إعادة بناء أي فيديو مرجعي (`Reverse-Any-Video`)، تحويل تصاميم `Figma`، والعروض الحية. |
| **`video-agent-skills`** (`14`) | `editing`, `short-editing`, `youtube-editing`, `clips`, `broll`, `vox`, `steal`, `studio-script`, `studio-setup`, `publish`, `short-translate`, `insta-audit`, `outliers`, `codex-images` | استنساخ أسلوب صناع المحتوى (`steal`)، أنيميشن الكولاج الوثائقي بأسلوب **Vox**، تقطيع الفيديوهات الطويلة إلى شورتس (`clips`)، مونتاج يوتيوب بمسارين، فهرسة الـ B-Roll، تحليل الحسابات واللقطات المتفجرة (`outliers`)، والنشر. |
| **`vidmoat-editing-craft`** (`58`) | `beat-sync`, `speed-ramps`, `camera-motion`, `colour-grade`, `colourist`, `sound-designer`, `seamless-loop`, `j-l-cuts`, `dead-air-cleanup`, `pacing`, `shortform-strategist`, `film-editor`, `trailer-editor`, `highlight-reel`, `retention-editor`, `podcast-editor`, `ad-director`, `ugc-creator`, `accessibility-lead`, `brand-guardian`... | استشارة المتخصصين ومعايير الصنعة السينمائية في الإيقاع، التسريع/التبطيء، التدرج اللوني، الحلقات اللانهائية، ومراجعة الاستبقاء والوصولية. |
| **`openmontage-studio`** (`86`) | `ffmpeg`, `ffmpeg-video-edit`, `openmontage-motion-graphics`, `video-download`, `video-understand`, `remotion`, `remotion-best-practices`, `threejs-*`, `gsap-*`, `manimce-best-practices`, `manim-composer`, `d3-viz`, `framer-motion`, `lottie-bodymovin`, `character-rigging`, `playwright-recording`, `seedance-2-5`, `kling-official`, `ltx2`, `minimax-h3`, `pika-h3-flex`, `grok-media`, `flux-best-practices`, `elevenlabs`, `acestep`, `lyria`, `comfyui`, `atlas-cloud`, `3d-asset-generation` | معالجة `FFmpeg` المحلية، مشاهد `Three.js` ثلاثية الأبعاد، حركات `GSAP` و`ManimCE`، ومزودو توليد الفيديو والصوت والصور عبر واجهات متعددة. |

### سجل التسميات المانعة للتصادم (`Collision Guard Map`)
- `openmontage-studio` ⟵ تم تعديل `video-edit` إلى **`ffmpeg-video-edit`** لحماية `b-studio:video-edit`.
- `openmontage-studio` ⟵ تم تعديل `motion-graphics` إلى **`openmontage-motion-graphics`** لحماية `vidmoat-editing-craft:motion-graphics`.
- `hyperframes` ⟵ يمتلك حصرياً المهارات الخمس الأساسية (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `remotion-to-hyperframes`) مع إزالة نسخها القديمة من `openmontage-studio`.

---

## 2. المسار `route_15_flowmusic_song_and_score` — توليد الموسيقى والأغاني عبر `Lyria 4` (`https://www.flowmusic.app/s` & `v1beta/interactions`)

استخدم **[Flow Music (`https://www.flowmusic.app/s`)](https://www.flowmusic.app/s)** (المدعوم افتراضياً بموديل **`Lyria 4` (`lyria-4`)** والمنتج المحادثي `Gemini ProducerAI`) أو واجهة `POST /v1beta/interactions` تلقائياً كلما احتاج العمل إلى **خلفية موسيقية أصلية `48 kHz`** أو **أغنية بكلمات مخصصة** أو **مسار إيقاعي بـ BPM محدد**.

### مصفوفة نماذج `Lyria` الرسمية (`Dec 2026 Verified`)
- **`lyria-4` (النموذج الرئيسي المعتمد)**: يخرج **`48 kHz` ستيريو `16-bit PCM WAV` أو `192 kbps CBR MP3`** بمدة **`45s` حتى `5` دقائق (`307s`)** (`$0.10 / request` على `v1beta`، `timeout = 300_000 ms`، `Api-Revision: 2026-05-20`). يدعم التعديل المحادثي متعدد الجولات (`previous_interaction_id` أو `Part.thought_signature`) لتعديل مقطع زمني محدد (`Inpainting`)، التمديد للأمام أو قبل البداية (`Extend` / `Prepend` / `Insert`)، وتعديل مسار واحد في كل جولة (`Single-Stem Isolate/Remove/Add/Swap`)، بالإضافة إلى قبول مرجع صوتي **آلي صِرْف (`Instrumental-only`, `3s–307s`)** بصيغة **inline base64** (إرسال أي صوت غنائي يعيد `400 prohibited_content`، ورفع الملفات عبر `Files API` ينتهي بعد `48h` فيكسر سلسلة الـ `55` يوماً).
- **`lyria-3.5`**: يُستخدم حصرياً عند إرفاق صور مرجعية للموسيقى (`حتى 10 صور`، `44.1 kHz`، حتى `3` دقائق) لأن `lyria-4` يرفض مدخلات الصور بـ `400 INVALID_ARGUMENT`.
- **`lyria-realtime-exp`**: **متوقف نهائياً منذ 15 ديسمبر 2026** (لا يوجد تحويل تلقائي؛ يُحظر استخدامه).

### الأوضاع الأربعة المعتمدة (`lint_package.py flowmusic-prompt`) وضوابط `flowmusic.app/s`
- **ضبط جلسة `Producer settings` في `flowmusic.app/s`**: اختر `Music model: Lyria 4`، وأوقف **`Memories: OFF`** عند بدء مشروع جديد لمنع تسرب ألحان الجلسات السابقة، واستخدم محرر **`Lyrics -> Sections`** (`0/5,000` حرف، `12` وسماً: `[Intro]`, `[Verse]`, `[Pre-Chorus]`, `[Chorus]`, `[Bridge]`, `[Outro]`, `[Hook]`, `[Break]`, `[Build Up]`, `[Drop]`, `[Solo]`, `[Instrumental]` مع `+ Sound cue` لكل قسم)، ونافذة **`Style`** لقفل السرعة (`50–200 BPM` + `Seed`)، بينما يُحدَّد المفتاح/المقام والميزان نصياً داخل وصف الأسلوب (مثل `"in D minor, 4/4 time"`).
1. **`instrumental_bed` (خلفية موسيقية آمنة تحت التعليق الصوتي — `3-Turn Carving`):**
   - **إلزامي في `lyria-4`:** كتابة **`Instrumental only, no vocals`** صراحةً (لأن `lyria-4` يولّد غناءً افتراضياً) مع إبقاء نطاق **`800 Hz – 3500 Hz` مفتوحاً (`Vocal Pocket`)**، وفي الجولة الثانية عبر `previous_interaction_id` احذف أي آلة ميلودية تزاحم المتحدث (`"Remove the lead synth across the entire song while keeping bass, pads, and drums unchanged"`).
2. **`vocal_song` (أغنية كاملة بكلمات مخصصة عربية أو متعددة اللغات):**
   - هيكلة الكلمات تحت ترويسة `Lyrics:` بوسوم الأقسام وتشكيل الكلمات العربية الحساسة، مع تجنب الأقواس `( ... )` حول الشطر الكامل إلا عند طلب صدى كورال خلفي (`Backing Ad-lib`).
3. **`beat_montage_track` (مسار إيقاعي لمونتاج الـ Velocity / Reels):**
   - فرض `Instrumental only, no vocals` + `BPM` ثابت (`115–140 BPM`) مع تصاعد أول `3` ثوانٍ ينفجر في `Bass Drop` عند `00:03` وختام حاد لربطه مع `scripts/beat_grid.py`.
4. **`remix_extend` (تعديل وتمديد وفصل مسارات عبر `ProducerAI`):**
   - استخدام `Remix (Extend / Cover / Replace)` أو تنزيل **`WAV`** و**`As stems`** (`Split stems`) أو تصدير فلاتر وآلات تركيبية بصيغة **`.fmx`** لمضيف `Flow Instrument / Flow Effect` (`VST3/AU` على macOS).

### خطوات الدمج في ما بعد الإنتاج
```bash
# 1. توليد وصف ومواصفات المسار الجاهزة للصق في https://www.flowmusic.app/
python scripts/lint_package.py flowmusic-prompt "موسيقى إعلانية فاخرة لعطر عربي" --mode instrumental_bed --bpm 110 --duration 30 --genre "cinematic arabic electronic"

# 2. بعد تحميل الملف (WAV/MP3) من flowmusic.app: استخراج شبكة النبض الحقيقية ومعايرة الجهارة
python scripts/beat_grid.py --bpm 110 --time-signature 4/4 --fps 60 --duration 30 --pattern build_up
```
- **تخفيت الموسيقى تحت الصوت البشري (`Sidechain Ducking`):** `-9.5 dB` تحت التعليق الصوتي القياسي، أو إبقاء الصوت الخام المحيطي عند `-20 dB` تحت الموسيقى في مونتاج الـ Velocity الصامت.
- **التحقق من الحقوق (`Rights Gate`):** تأكد من تفعيل باقة الحقوق التجارية داخل `flowmusic.app` قبل نشر أي حملة إعلانية مدفوعة.

---

## 3. المسار `route_16_aistudio_voiceover_and_multimodal_studio` — أدوات `https://aistudio.google.com/`

استخدم **[Google AI Studio (`https://aistudio.google.com/`)](https://aistudio.google.com/)** (عبر الواجهة التفاعلية في المتصفح أو عبر جسر إضافة `gemini-api` عند توفر `GEMINI_API_KEY`) في المهام التالية:

### أ. التعليق الصوتي الأحادي ومتعدد المتحدثين (`Speech / TTS Playground — Gemini Flash TTS`)
- **`tts_single`:** تعليق صوتي احترافي لنبرة واحدة (إعلاني، وثائقي، حماسي، خليجي، شامي، مصري، فصحى) مع تحكم كامل في الإحساس والسرعة عبر `Style Instructions`.
- **`tts_multispeaker`:** حوار متعدد الشخصيات (`Speaker 1`, `Speaker 2`, ...) بتبادل أدوار طبيعي في ملف صوتي واحد للبودكاست والسكيتشات والإعلانات الحوارية.
- **قانون التشكيل المزدوج للعربية:** عند توليد صوت عبر `aistudio.google.com`، يُطبَّق التشكيل الكامل (`diacritic_ratio >= 0.75` والهدف `1.0`) وتحويل التاء المربوطة الموقوف عليها إلى `هْ` في `tts_text`، بينما يبقى `display_text` نظيفاً للكابشن على الشاشة.
- **ماسترينغ الصوت المصدَّر (`WAV/PCM`):**
  ```bash
  ffmpeg -y -i aistudio_vo.wav -ar 48000 -ac 2 -af "highpass=f=80,loudnorm=I=-14.0:TP=-1.5:LRA=7:linear=true" vo_master_48k.wav
  ```

### ب. التحليل متعدد الوسائط وتطوير النماذج الأولية (`Multimodal & Media Tools`)
- **`multimodal_video_analysis`:** رفع اللقطات الخام أو فيديو مرجعي إلى `aistudio.google.com` (`Gemini 2.5 Pro / Flash`) لاستخراج جدول زمني دقيق للقطات، تقييم الإضاءة والحدة، تفريغ الكلام العربي، وتحديد أفضل لقطة للخطاف (`Hook`).
- **`imagen_keyframe` / `veo_prototype` / `lyria_sketch` / `script_json_studio`:** اختبار المشاهد واللقطات المرجعية والسكربتات المهيكلة بصيغة JSON قبل صرف أرصدة الإنتاج في `flow.google.com`.

```bash
# توليد خطة تعليق صوتي عربي مشكّل عبر Gemini 3.8 Flash TTS (/generate-speech)
python scripts/lint_package.py aistudio-plan tts_single "عَبيرٌ يَروي حِكايةَ الفَخامَة الأصيلَهْ." --dialect "Gulf Arabic"

# تشغيل الفحص الجنائي الثلاثي للفيديو المولّد (Robotics-ER 2 للفيزياء وإمساك اليد + Transcribe 1 للهجة + Decision 1 للحكم النهائي)
python scripts/lint_package.py aistudio-plan forensic_video_qa "تحقق من إمساك اليد للغطاء المعدني وإطفاء المؤشر ونطق الحوار العربي بلا تشابك" --media master.mp4

# فحص التوجيه الذكي لأي مشروع عبر الإضافات الـ 11 (بما فيها cineflow-filmmaker-pack) + Flow Music + AI Studio
python scripts/lint_package.py route-ecosystem "فيلم قصير ثلاثي الأبعاد بحوار عربي وفحص فيزياء اللقطات"

# تدقيق منع التضارب في جميع المهارات والإضافات المثبتة (385 مهارة بصفر تضارب)
python scripts/lint_package.py audit-collisions
```

---

## 4. التحديث الحي لأدوات `https://aistudio.google.com/` لخدمة إنتاج الفيديو (`Dec 2026 Verified`)

| الأداة / النموذج في `aistudio.google.com` | المسار / الوظيفة المباشرة في إنتاج المحتوى المرئي |
| :--- | :--- |
| **`Nano Banana 3` (`gemini-nano-banana-3`) + `Acetate`** | توليد إطارات مرجعية `1K/2K/4K/8K` مع خيار **`Background: Transparent`** لعزل الشخصيات والعناصر بشفافية `RGBA` أصلية وتفكيك الطبقات لمشاهد الموشن والـ `Frames`. |
| **`Gemini Omni 1.2 Flash` (`gemini-omni-1.2-flash`)** | عبر `Interactions API` (`POST /v1beta/interactions`): دقات **`360p / 720p / 1080p / 4k`** حتى `15s` (`delivery: "uri"` للملفات `>4MB`)، حتى **`6` صور مرجعية** (`3` لكل شخصية لشخصيتين) و**`3` فيديوهات مرجعية (`<= 3s`)**، وتمديد متسلسل بنافذة استرجاع **`10s lookback`** حتى `30s` (يُحظر استخدام الوسوم المهجورة `<FIRST_FRAME>` و`<IMAGE_REF_0>`، ولا يدعم تعديل الأصوات البشرية `No voice editing`). |
| **`Gemini 3.8 Flash TTS` (`/generate-speech`)** | أكثر من `2,000` صوت، وضع سيناريو متعدد المتحدثين (`+ Add speech block`)، **`40` وسماً صوتياً مدمجاً** (`<gasp>`, `<sigh>`, `<phew>`, `<short pause>`)، و`Voice Design / Replication` (يُوجَّه النطق العربي واللهجات عبر حقل `Style` لعدم وجود شريحة تصفية `Arabic` في القائمة). |
| **`Lyria 4` (`lyria-4`) + `gemini-api music -m lyria-4`** | جيل الموسيقى الرئيسي بتردد **`48 kHz` ستيريو `WAV/MP3`** حتى **`5` دقائق (`307s`)** مع تعديل المسارات المنفردة (`Single-Stem Remove/Swap`) والـ `Inpainting/Prepend/Extend` عبر `previous_interaction_id` (`lyria-3.5` للصور فقط؛ `lyria-realtime-exp` متوقف). |
| **`Genie 4` (`genie-4`)** | استكشاف عوالم ثلاثية الأبعاد تفاعلية بالزمن الحقيقي لاختيار زوايا الكاميرا وتخطيط حركة المشهد (`Camera Blocking`) قبل الرندر. |
| **`Gemini Robotics-ER 2 Preview`** | فحص التلامس الفيزيائي في الفيديو (هل أمسكت أصابع الشخصية بمقبض الغطاء فعلاً؟ هل انطفأت شعلة الموقد تماماً؟). |
| **`Gemini Transcribe 1` + `EchoScript`** | تفريغ صوتي بطوابع زمنية على مستوى الكلمة لكشف أي كلمة محذوفة أو انحراف للفصحى أو تشابك مقاطع صوتية. |
| **`Gemini Decision 1`** | حكم ثنائي صارم (`PASS / FAIL`) مبني على معايير الجودة قبل تسليم الفيديو النهائي للمستخدم. |
