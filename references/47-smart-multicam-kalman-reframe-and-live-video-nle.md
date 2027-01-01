# محرك المونتاج البشري الذكي ومحرر الفيديو الحي — Smart Multicam Sync, Kalman 9:16 Reframe & Live Video Web NLE (`v22.0.0`)

> **النطاق المعزول (`Profile Isolation — Guardrail #2`):** يُفعَّل هذا المرجع في مسارات الإعلانات، التغطيات، الوثائقيات، الريلز، والفودكاست (`Profiles 01, 03, 04, 05, 06, 09, 10, 11`) ويُحجب في الأفلام السينمائية الصرفة (`Profiles 07, 08`). المحرك التنفيذي المستقل: `scripts/smart_human_montage_and_live_nle.py`.

## 1. مزامنة الكاميرات المتعددة والمخرج التلقائي (`Multicam Waveform Cross-Correlation & Auto-Director`)

يعالج المحرك جلسات البودكاست والفودكاست والمقابلات والتغطيات متعددة الكاميرات (`2..8` زوايا) دون أي مكتبات خارجية ثقيلة:

1. **استخلاص بصمة الغلاف الصوتي (`16kHz Mono PCM Envelope`):**
   - يستخرج `FFmpeg` مسار صوتي أحادي `16,000 Hz s16le` لكل زاوية كاميرا.
   - تُحسب نافذة طاقة مزدوجة (`10ms` / `100 Hz` إطار غلاف) تجمع `65%` من تدفق البدايات الموجية (`Positive Onset Spectral Flux`) مع `35%` من طاقة الجذر التربيعي `RMS`، ما يجعل القمم الحادة للتصفيق ومخارج الحروف الانفجارية (`ب / ت / ك / ق`) مرجعاً زمنياً فائق الدقة.
2. **الترابط المتقاطع المطبّع واستيفاء القطع المكافئ (`NCC + Parabolic Sub-Sample Peak`):**
   - يحسب `sync_multicam_audio_waveforms` معامل الترابط المطبّع `NCC` عبر نافذة إزاحة `±max_lag_s` (افتراضياً `±45s`) ثم يطبّق استيفاء القطع المكافئ ثلاثي النقاط للوصول إلى دقة تزامن جزئية أقل من `5ms` (`confidence` من `0.0` إلى `1.0`).
3. **قوانين القطع البشري المضادة للدوار (`Anti-Whiplash Multicam Switching`):**
   - **`min_hold_s >= 2.2s`:** يمنع القطع العشوائي السريع أثناء المقاطعات اللفظية العابرة (`أها / نعم`).
   - **`max_single_angle_s <= 9.5s`:** يكسر الرتابة البصرية بلقطة رد فعل المستمع (`Listener Reaction Cutaway` بطول `1.8s–2.4s`) أو لقطة واسعة شاملة (`Master Two-Shot`) مع الإبقاء الصارم على مسار الصوت الرئيسي الموحّد (`Master Audio Spine`) دون أي تقطيع صوتي.
   - يصدر الجدول مباشرة إلى حزمة `06_package.json` متوافقة مع المصدّرات العشرة في `scripts/nle_project_exporters.py` (`6-Track OTIO`, `DaVinci Resolve`, `CapCut Desktop`, `Blender VSE`).

## 2. إعادة التأطير الذكي `9:16` بتتبع الوجه ومرشح كالمان (`Kalman + Tripod Deadzone 9:16 Reframe`)

لتحويل لقطات `16:9` أو `4K` الأفقية إلى ريلز عمودية `9:16` دون اهتزاز رقمي مزعج أو قصّ عشوائي للمتحدث:

1. **كشف المتحدث مزدوج المسار (`Dual-Tier Subject & Face Detector`):**
   - **المسار الأول (إن توفر `OpenCV` محلياً):** `Haar Frontal-Face Cascade` لتحديد مركز الوجه وحجمه الفعلي وإعطاء هامش رأس سينمائي (`Eye-Line @ 34% from top`).
   - **المسار الثاني (القياسي المستقل `100% Pure-Stdlib`):** يستخرج `FFmpeg` مصفوفة معاينة خفيفة `160×90 RGB24` بمعدل `5 fps` ويحسب خريطة بروز بصرية تجمع **احتمالية لون البشرة الإقليدية في فضاء `YCbCr`** (`Cb ∈ [77..127], Cr ∈ [133..173]`) مع **طاقة الحركة الزمنية** وأوزان الثلث الأوسط العلوي.
2. **مرشح كالمان ثنائي الحالة ومنطقة الثبات الميتة (`1D Constant-Velocity Kalman + Deadzone Hysteresis`):**
   - يقدّر متجه الحالة $[x_k, v_k]^T$ مع ضوضاء عملية منخفضة `Q` وضوضاء قياس `R` لامتصاص الرعشة اللحظية.
   - **منطقة الثبات (`Tripod Virtual Deadzone = 4.5%`):** تظل الكاميرا الافتراضية ثابتة تماماً كأنها على حامل ثلاثي ما لم يتجاوز انحراف المتحدث `4.5%` من عرض الكادر، وعندها تتحرك بانسيابية مخمّدة.
   - **القفز الفوري عند القطع البصري (`Instant Scene-Cut Snap`):** يرصد الفروق اللونية المفاجئة بين اللقطات (`Luma Scene Cut > 0.24`) فيصفّر ذاكرة كالمان فوراً كي لا تنزلق الكاميرا عبر قطع حاد!
   - يبسّط المسار عبر خوارزمية `Ramer-Douglas-Peucker` إلى `<= 14` نقطة مفتاحية خطية داخل تعبير `FFmpeg crop` واحد نظيف وسريع.

## 3. محرر الفيديو الحي في المتصفح وإخراج المسرح المربوط بالكلمات (`Live HTML5 Video Web NLE & Word-Anchored Stage`)

يردم `build_live_video_web_nle_studio` الفجوة بين المونتاج الآلي واللمسة البشرية النهائية عبر تطبيق ويب تفاعلي حقيقي يعمل مباشرة على ملف الفيديو الأصلي:

1. **إخراج المسرح المربوط بالكلمات وقوانين الهدوء البصري (`Word-Anchored Stage Choreography & Calm Limits`):**
   - يربط التحولات البصرية (`FULL_SPEAKER` ➔ `SPLIT_STAGE 55/45` ➔ `FULL_STAGE`) بالكلمة المنطوقة الدقيقة (`anchor_word` + `timestamp_s`) بدلاً من المؤقتات العمياء.
   - يفرض **قوانين الهدوء (`Calm Limits`):** أقصى كثافة تحريك نصي/بصري متزامن لا تتجاوز عنصرين في اللحظة الواحدة، وزمن تنفّس بصري `>= 1.6s` بين تغييرات المسرح المتتالية.
2. **قدرات المحرر التفاعلي الحي (`Live Browser NLE Capabilities`):**
   - تشغيل فعلي لعنصر `<video>` مع رسم موجة الصوت الحقيقية عبر `WebAudio API` فوق تايم لاين متعدد المسارات (`V1 Video/Stage`, `V2 Kinetic Arabic Captions`, `A1 Master Audio`).
   - أدوات القصّ الحي (`Blade Split [B]`), تقليص البداية والنهاية (`In/Out Trim Handles`), حذف الوقفات الصامتة بضغطة واحدة، تعديل الكلمات الساخنة العربية (`Hot-Word Highlight`) مع معاينة منطقة الأمان `9:16 X[90..930] Y[240..1500]`, والتراجع الكامل (`Undo/Redo Stack`).
   - حفظ التعديلات مباشرة إلى `edl_live_edited.json` عبر خادم محلي خفيف (`serve_live_video_nle_http` على المنفذ المحلي) أو تصديرها فوراً إلى `FFmpeg` و`DaVinci Resolve .otio`.

## 4. أوامر التشغيل المباشرة (`CLI`)

```bash
# 1. مزامنة عدة كاميرات وبناء جدول مونتاج تلقائي + حزمة NLE
python scripts/lint_package.py smart-montage --action multicam --inputs cam_host.mp4 cam_guest.mp4 cam_wide.mp4 --out-dir out/multicam_edit

# 2. تتبع الوجه وإعادة التأطير الذكي 9:16 بمرشح كالمان ومنطقة الثبات
python scripts/lint_package.py smart-montage --action smart-reframe --inputs interview_16x9.mp4 --out-dir out/reframe_9x16

# 3. بناء محرر الفيديو الحي التفاعلي مع إخراج المسرح المربوط بالكلمات
python scripts/lint_package.py smart-montage --action live-nle --inputs episode_raw.mp4 --transcript-json cues.json --out-dir out/live_web_nle
```
