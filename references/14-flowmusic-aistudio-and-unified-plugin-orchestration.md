# الدليل الموحد: توليد الموسيقى والأغاني (`Flow Music`)، الترسانة الكاملة لـ `Google AI Studio` وفحص الجودة الجنائي (`Forensic QA`)، وتنسيق حزم المهارات الـ 11 بلا تضارب (`v9.4.0`)

يمثّل هذا المرجع الدستور التنفيذي للإصدار **`v9.4.0`** من **CineFlow AI Studio** بصفته **المنسّق الأعلى (Master Showrunner & Zero-Collision Orchestrator)** الذي يدمج:
1. توليد الموسيقى والأغاني المخصصة عبر **[Flow Music](https://www.flowmusic.app/)** عند الحاجة إلى خلفية موسيقية أو أغنية أصلية.
2. الترسانة الحية الكاملة لـ **[Google AI Studio](https://aistudio.google.com/)** (`Gemini 3.8 Flash TTS` مع 40 وسم أداء صوتي، `Nano Banana 3` بخلفية شفافة `RGBA`، `Gemini Omni 1.2 Flash` حتى `4K`، `Lyria 3.5`، `Genie 4`، وثلاثي الفحص الجنائي للفيديو والصوت: **`Gemini Decision 1` + `Gemini Transcribe 1` + `Gemini Robotics-ER 2`**).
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

## 2. المسار `route_15_flowmusic_song_and_score` — توليد الموسيقى والأغاني عبر `https://www.flowmusic.app/`

استخدم **[Flow Music (`https://www.flowmusic.app/`)](https://www.flowmusic.app/)** (مختبرات جوجل — مدعوم بنماذج `Google Lyria` والمنتج المحادثي `Gemini ProducerAI`) تلقائياً كلما احتاج العمل إلى **خلفية موسيقية أصلية** أو **أغنية/شيلة/جنجل بكلمات مخصصة** أو **مسار إيقاعي بـ BPM محدد**.

### الأوضاع الأربعة المعتمدة (`lint_package.py flowmusic-prompt`)
1. **`instrumental_bed` (خلفية موسيقية آمنة تحت التعليق الصوتي):**
   - موسيقى بدون غناء مع إبقاء نطاق الترددات المتوسطة **`800 Hz – 3500 Hz` مفتوحاً (`Vocal Pocket`)** حتى يبرز التعليق الصوتي العربي بوضوح دون تداخل.
2. **`vocal_song` (أغنية كاملة بكلمات مخصصة عربية أو إنجليزية):**
   - هيكلة الكلمات بوسوم واضحة `[Intro]`, `[Verse 1]`, `[Pre-Chorus]`, `[Chorus]`, `[Bridge]`, `[Outro]` وتحديد النبرة الصوتية والآلات والـ `BPM` والمقام/المفتاح الموسيقي.
3. **`beat_montage_track` (مسار إيقاعي لمونتاج الـ Velocity / Reels):**
   - ضبط `BPM` ثابت (`115–140 BPM`) مع تصاعد أول `3` ثوانٍ ينفجر في `Bass Drop` عند `00:03`، واستراحة قصيرة قبل الذروة، وختام حاد على نبضة قوية لسهولة الربط مع `scripts/beat_grid.py`.
4. **`remix_extend` (تعديل وتمديد حواري عبر `Gemini ProducerAI`):**
   - تعديل المسار بالمحادثة داخل `flowmusic.app` (تبديل آلة بعود أو بيانو، تقوية الـ `Sub-Bass`، تمديد المقطع، أو فصل المسارات **`Vocal / Instrumental Stems`**).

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
| **`Gemini Omni 1.2 Flash` (`gemini-omni-1.2-flash`)** | يتيح في AI Studio دقات **`360p / 720p / 1080p / 4K`** مباشرة حتى `15s` (`24fps`) عبر `Text/Image/Reference/Edit/Extend Video`. |
| **`Gemini 3.8 Flash TTS` (`/generate-speech`)** | أكثر من `2,000` صوت، وضع سيناريو متعدد المتحدثين (`+ Add speech block`)، **`40` وسماً صوتياً مدمجاً** (`<gasp>`, `<sigh>`, `<phew>`, `<short pause>`)، و`Voice Design / Replication` (يُوجَّه النطق العربي واللهجات عبر حقل `Style` لعدم وجود شريحة تصفية `Arabic` في القائمة). |
| **`Lyria 3.5` (`/new_music`) + `Score your video with Lyria`** | توزيع موسيقي بالمقاطع (`Intro/Verse/Drop/Outro`) وتأليف موسيقى تصويرية متزامنة مباشرة مع الفيديو المرفوع. |
| **`Genie 4` (`genie-4`)** | استكشاف عوالم ثلاثية الأبعاد تفاعلية بالزمن الحقيقي لاختيار زوايا الكاميرا وتخطيط حركة المشهد (`Camera Blocking`) قبل الرندر. |
| **`Gemini Robotics-ER 2 Preview`** | فحص التلامس الفيزيائي في الفيديو (هل أمسكت أصابع الشخصية بمقبض الغطاء فعلاً؟ هل انطفأت شعلة الموقد تماماً؟). |
| **`Gemini Transcribe 1` + `EchoScript`** | تفريغ صوتي بطوابع زمنية على مستوى الكلمة لكشف أي كلمة محذوفة أو انحراف للفصحى أو تشابك مقاطع صوتية. |
| **`Gemini Decision 1`** | حكم ثنائي صارم (`PASS / FAIL`) مبني على معايير الجودة قبل تسليم الفيديو النهائي للمستخدم. |
