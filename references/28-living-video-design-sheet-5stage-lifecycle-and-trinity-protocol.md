# Reference 28 — نظام الديزاين شيت الحي (`Living Video Design Sheet`)، خارطة طريق الإنتاج الخماسية، وتكامل الثالوث الإبداعي (`CineFlow AI Studio v16.0.0`)

يمثل **الديزاين شيت للفيديو (`Video Design Sheet / Style Frame & Spec Sheet`)** الدستور البصري والسمعي والهندسي لأي مشروع مرئي احترافي قبل وضع اللقطة الأولى على خط الزمن (`Timeline`). داخل `CineFlow AI Studio v16.0.0` (عبر [`scripts/video_design_sheet_engine.py`](../scripts/video_design_sheet_engine.py)) تحوّل الديزاين شيت من وثيقة نصية جامدة إلى **نظام تنفيذي حي (`Living & Executable Design System`)** يربط **Google AI Studio + Google Flow + Google Flow Music (`Lyria 4`)** بإطارات مرجعية فعلية (`4 Style Frames`) وهندسة صوتية مفصولة الطبقات (`4-Way Stem Split`).

---

## 1. الفلسفة الهندسية: القضاء على الانجراف البصري والتحكم في الحمل المعرفي

### أ) منع الانجراف على التايم لاين (`Eliminating Timeline Drift`)
القفز المباشر من **المرحلة الثانية (استلام المادة الخام)** إلى **المرحلة الرابعة (القص على التايم لاين)** دون إغلاق **المرحلة الثالثة (`Stage 3: Look Development`)** يولّد تذبذباً في الخطوط والتباين ومنحنيات الحركة ويضاعف تكلفة التعديلات. تثبيت الهوية على **4 إطارات مرجعية ثابتة (`Style Frames`)** قبل التحريك يستهلك دقائق و`0` رصيد فيديو، ويمنع إعادة بناء التايم لاين لاحقاً.

### ب) هندسة الإدراك البشري (`Cognitive Load & Attention Control`)
1. **التدرج البؤري (`60-30-10 Focal Hierarchy`):** عين المشاهد تتعلم لاشعورياً أن لون التمييز (`10%`) يعني كلمة حاسمة أو رقماً جوهرياً أو `CTA`.
2. **الاتساق الحركي والفيزيائي (`Kinematic Consistency`):** منحنيات `Cubic-Bezier` موحدة تمنح الرسوم وزناً فيزيائياً مألوفاً لا يسرق التركيز من الكلام.
3. **الوضوح النفسي الصوتي (`Psychoacoustic Clarity`):** فصل طبقات الموسيقى وخفض الترددات المتصادمة مع الصوت البشري (`1–4 kHz`) يحمي معدل الاحتفاظ (`Retention`) حتى الثانية الأخيرة.

---

## 2. خارطة طريق الإنتاج الخماسية المتسلسلة (`5-Stage Production Lifecycle`)

| المرحلة | المالك القيادي | البوابة والمهام الإلزامية |
|---|---|---|
| **`1_Pre_Production`** | `Google_AI_Studio_Strategist` | صياغة الفكرة والجمهور (`Concept_Brief`)، سكربت موجه للمونتاج بنبضات `6–10s` وخطاف في أول `3s`، قصة مصورة وقائمة لقطات، وفحص `GATE 1B` للجدوى وصوتيات `Arabic G2P`. |
| **`2_Production`** | `Camera_Crew / Google_Flow` | ضبط الإضاءة والصوت النظيف (أو تعليق `48 kHz`)، تصوير أو توليد `A-Roll` و`B-Roll`، وتنظيم الديليز والنسخ الاحتياطي داخل مجلدات مصدر للقراءة فقط. |
| **`3_Living_Design_Sheet_and_Look_Dev`** | `AI_Agent (AI Studio + Flow + Lyria 4)` | **بوابة إلزامية: `MUST_COMPLETE_BEFORE_TIMELINE_EDIT`** — قفل `design_sheet.json`، توليد واعتماد **4 إطارات مرجعية فعلية (`Style Frames`)** ومثبتات استمرارية، وتوليد خطة `Lyria 4 BPM` مع `4-Way Stem Split`. |
| **`4_Post_Production`** | `Editor / Remotion-FFmpeg Engine` | قص الوقفات و`Rough Cut` على `Beat Grid`، مونتاج دقيق `Fine Cut` (`Hard/J/L Cuts`)، تايبوجرافي عربي مربوط بالكلمات، تحويل `CST (Log/HDR -> Rec.709)` وتلوين يحمي خط البشرة، ومكساج `Stem-Aware Spectral Ducking` + مؤثرات `+1f` + معايرة `LUFS`. |
| **`5_Forensic_QC_and_Final_Delivery`** | `Google_AI_Studio_Forensic_QA` | اجتياز **بوابة الفحص العشري الجنائي (`10-Point QC`)** ومجهر الفونيمات `0.65x`، التصدير القياسي (`ProRes 422` للأرشفة و`MP4 H.264/H.265` للويب)، واشتقاق النسخ المتعددة (`9:16` / `16:9` / `4:5` / `1:1`) + `SRT/TXT` + قائمة الشكوك الإملائية. |

---

## 3. التشريح الهندسي للأركان الستة في الديزاين شيت الحي

### الركن 1: الهوية البصرية، الإطارات الأربعة الإلزامية، والممنوعات البصرية
- **الإطارات المرجعية الأربعة الإلزامية (`style_frames_required`):**
  1. `01_Hook_Title_Frame_Flow_2K` (`01_hook_title_frame.png`) — الخطاف الافتتاحي.
  2. `02_Speaker_Caption_and_LowerThird_Frame_Flow_2K` (`02_typography_lower_third_frame.png`) — النصوص والتعريفات والتباين فوق اللقطة الحقيقية.
  3. `03_Split_or_Full_Visual_Explanation_Frame_Flow_2K` (`03_visual_stage_split_frame.png`) — الشرح البصري أو الشاشة المقسومة.
  4. `04_Payoff_and_CTA_EndCard_Frame_Flow_2K` (`04_payoff_cta_endcard_frame.png`) — الخاتمة والشعار والدعوة لاتخاذ إجراء.
- **قائمة الممنوعات البصرية (`PROHIBITED_VISUAL_ANTI_PATTERNS`):**
  - حظر تحريك النصوص العربية **حرفاً بحرف** (`animation_unit: "word_or_phrase_only_never_character"`).
  - حظر تقطيع العنوان العربي الواحد إلى صناديق منفصلة متفرقة (يُجمع في `1–2` سطر متماسك).
  - حظر وضع نص معلوماتي طويل فوق حركة مزدحمة دون طبقة عزل (`Scrim / Blur` أو هالة بصرية داكنة).
  - سقف **عنصرين متحركين مستقلين** كحد أقصى في اللحظة الزمنية ذاتها.

### الركن 2: المواصفات التقنية وهندسة الإشارة (`CST -> Rec.709`)

| المنصة / الاستخدام | الأبعاد | الدقة | الإطارات (`FPS`) | مساحة الألوان |
|---|---|---|---|---|
| **ريلز / تيك توك / شورتس** | `9:16` | `1080×1920` (أو `2160×3840`) | `30` / `60` | `Rec.709` |
| **يوتيوب / عروض تقديمية** | `16:9` | `3840×2160` / `1920×1080` | `24` / `30` | `Rec.709` |
| **خلاصة Meta / LinkedIn** | `4:5` / `1:1` | `1080×1350` / `1080×1080` | `30` | `Rec.709` |
| **الأرشفة والبث التلفزيوني** | `16:9` | `3840×2160` | `25` / `24` | `Rec.709` / `ProRes 422 HQ` |

- **قانون التحويل الرياضي (`CST`):** لأي مادة خام `S-Log3 / C-Log / Apple Log / HLG / HDR10` يُحظر وضع `LUT` تجميلي مباشر قبل التحويل الرياضي `CST / Tone-Mapping -> Rec.709`.

### الركن 3: لوحة الألوان `60-30-10` وحماية خط البشرة
- **`60%` Primary (`primary_60_bg`):** المساحة المهيمنة للخلفيات والحاويات الهادئة.
- **`30%` Secondary (`secondary_30_surface` + `secondary_support_accent`):** البطاقات الفرعية، الأيقونات، والحدود الدقيقة.
- **`10%` Accent (`accent_10_focal`):** حصرياً للكلمات المفتاحية، الأرقام الجوهرية، وأزرار `CTA`.
- **تباين `WCAG AAA >= 7.0:1` إلزامي** (`ensure_wcag_aaa_palette`) + تثبيت الوجوه على **خط البشرة في `Vectorscope` (`skin_tone_vectorscope_lock: true`)**.

### الركن 4: التايبوجرافي العربي، الحاويات الثلاث، والهوامش الآمنة بالبيكسل

| الصيغة والدقة | علوي `Top` | سفلي `Bottom` | أيمن `Right` | أيسر `Left` | الصندوق الآمن النشط |
|---|---:|---:|---:|---:|---|
| **`9:16` (`1080×1920`)** | `240px` | `420px` | `150px` | `90px` | `840×1260` + معاينة شبكة `4:5` ضمن `Y: 420..1500` |
| **`4:5` (`1080×1350`)** | `150px` | `210px` | `120px` | `120px` | `840×990` |
| **`1:1` (`1080×1080`)** | `110px` | `160px` | `110px` | `110px` | `860×810` |
| **`16:9` (`1920×1080`)** | `90px` | `140px` | `160px` | `160px` | `1600×850` |

- خطوط عربية شاشية عالية المقروئية (`IBM Plex Sans Arabic`, `Cairo`, `Readex Pro`, `Almarai`) بارتفاع سطر **`1.35–1.5`**، وحماية كاملة لمربع الوجه والعينين (`protect_face_bounding_box: true`) مع `No Center-Slab Law`.

### الركن 5: قواعد الحركة، التزامن بالكلمة والنبضة، وضوابط الهدوء البصري
- إيقاع القطع: **`1.5–3s`** للريلز والإعلانات (`Jump-Cut Zoom 1.0x <-> 1.12x`)، **`3–5s`** للتعليمي، **`5–8s`** للوثائقي والسينمائي.
- منع الحركة الخطية (`Linear`) للجرافيك: استخدام **`cubic-bezier(0.22, 1, 0.36, 1)`** / **`cubic-bezier(0.25, 1, 0.5, 1)`** للدخول السلس، و**`cubic-bezier(0.34, 1.35, 0.64, 1)`** للارتداد النابض المحسوب.
- **التزامن (`word_timestamp_anchor` + `BPM Beat Grid`):** ربط الرسوم بلحظة نطق الكلمة المفتاحية وربط `B-Roll` بالنبضة الموسيقية.
- **ضوابط الهدوء البصري (`visual_calm_limits`):** لا رسوم كاملة قبل `1.5s`، فاصل راحة للوجه `>= 2.0s` بين الرسوم، حد أقصى `5` مشاهد جرافيكية لكل `30s`، ونسبة تغطية `<= 68%` مع تناوب الأوضاع الثلاثة (`Speaker Full-Frame <-> Split-Screen Stage <-> Full-Screen Visual Payoff`).

### الركن 6: الهندسة الصوتية الدولية (`ITU-R BS.1770-5 / EBU R128`)

| المسار / المعيار | المستوى المستهدف | الضوابط الهندسية |
|---|---|---|
| **الماستر الرقمي (Social / Web)** | `-14 LUFS` إلى `-16 LUFS` | حضور قوي دون خفض قسري من المنصة |
| **البث التلفزيوني (Broadcast TV)** | `-23 LUFS` (`EBU R128`) | معيار البث الإذاعي والتلفزيوني القياسي |
| **سقف القمة الحقيقية (`True Peak`)** | `<= -1.0 dBTP` | يمنع التشوه الرقمي عند ضغط `AAC` |
| **التعليق والحوار (`VO / Dialogue`)** | `-6 dB` إلى `-12 dB` | مرشح `HPF 80Hz` + ضاغط ديناميكي متوازن |
| **المؤثرات المبررة (`Motivated SFX`)** | `-12 dB` إلى `-18 dB` | لكل مؤثر سبب مرئي وذروته عند **`+1 frame`** بعد الحركة |
| **الموسيقى أثناء الكلام (`BGM Ducking`)** | `-22 dB` إلى `-28 dB` | استجابة `40ms` وعودة `500ms`، وترتفع إلى `-14 dB` في الفواصل |

---

## 4. تكامل الثالوث الإبداعي (`Google AI Studio + Google Flow + Google Flow Music / Lyria 4`)

1. **`Google AI Studio` (`https://aistudio.google.com/welcome`):** مهندس الـ `JSON` والـ `Shot List`، بوابة جدوى اللقطات `GATE 1B` وتدقيق صوتيات اللهجات العربية الخليجية أو الإقليمية، التعليق الصوتي المرجعي `48 kHz`، وبوابة الفحص الجنائي العشري في المرحلة الخامسة.
2. **`Google Flow` (`https://flow.google.com/`):** توليد الإطارات المرجعية الـ `4` الفعلية (`Nano Banana 3 2K` بصفر رصيد فيديو)، مع **قانون الفصل الذهبي**:
   - **`Video -> Ingredients (@Character)`**: للقطات الحوارية والمتكررة مع ربط البصمة الصوتية (`<= 8%` انحراف حجم).
   - **`Video -> Frames (Start -> End)`**: لتثبيت معمارية الخلفية، انتقالات `Match Cut`، واللقطات التفصيلية الصامتة.
3. **`Google Flow Music` (`Lyria 4`, `48 kHz`):** توليد **`Upfront Song Plan`** بـ `BPM` مضبوط، وتنفيذ **`4-Way Stem Split`** للمكساج الطيفي الذكي:
   - `Vocals`: **`MUTED`** أثناء الكلام،
   - `Keys / Synths (1–4 kHz)`: **`-28 dB`** لإفراغ حيز الصوت البشري،
   - `Drums`: **`-20 dB`** و`Bass`: **`-21 dB`** للحفاظ على النبض الإيقاعي،
   - `Full Stems` في فواصل `B-Roll`: **`-14 dB`** + تعديل موضعي لآخر **`3.5s`** لقفلة الشعار (`Brand Sting Inpainting`).

---

## 5. بروتوكول المخرج الذاتي (`Zero-Spec 7-Step Reverse-Design Engine`)

عند استلام مقاطع خام أو فكرة مشروع **دون ديزاين شيت مرفق**:
1. **الفحص الجنائي الخام (`Media Probe + ASR + LUFS + Face/Chin`)**.
2. **مصفوفة استنتاج الطابع (`4 Archetypes`):** `formal_editorial` (`95–105 BPM`, `2.5–4s`) | `high_energy_commercial` (`118–126 BPM`, `1.5–2.5s`) | `calm_cinematic` (`70–84 BPM`, `5–8s`) | `structured_explainer` (`88–96 BPM`, `3–5s`).
3. **تركيب الديزاين شيت الحي (`design_sheet.json` + `4 Style Frames` + `design_sheet_board.html` + `trinity_handoff_bundle.json`)**.
4. **كوريوجرافيا بصرية مربوطة بالأفعال (`Action-Driven Visual Choreography`)**.
5. **سياسة الحسم الذاتي (`Zero-Friction Decision Policy`)** مع تسجيل أي أسماء أعلام غير مؤكدة في `doubt_ledger`.
6. **بوابة الفحص العشري قبل التصدير (`audit_design_sheet_10_point_qc`)**.
7. **حزمة التسليم:** `MP4` + `design_sheet.json` + `4 Style Frames` + `production_pipeline_tracker.json` + `SRT/TXT` + `doubt_ledger`.

---

## 6. أوامر التشغيل الفوري (`CLI & MCP`)

```bash
# 1. توليد الديزاين شيت الحي + الإطارات الأربعة + لوحة HTML + متتبع المراحل الخمس
python scripts/lint_package.py design-sheet --brief "شرح خطوات إطلاق منتج تقني في 45 ثانية" --format 9:16 --archetype auto --render-style-frames --out-dir out/00_Design_Sheet

# 2. التحقق من بوابة المرحلة الثالثة وترقية متتبع المراحل الخمس
python scripts/lint_package.py pipeline-tracker --tracker-json out/00_Design_Sheet/production_pipeline_tracker.json --advance-stage 4_Post_Production --lock-design-sheet

# 3. تشغيل بوابة الفحص العشري الجنائي قبل التصدير
python scripts/lint_package.py design-sheet-qc --design-sheet out/00_Design_Sheet/design_sheet.json --style-frames-dir out/00_Design_Sheet/style_frames
```

- **أدوات MCP المدمجة في `mcp/craft_stdio_server.py`:** `#36` `cineflow_compile_video_design_sheet` و`#37` `cineflow_track_5stage_pipeline`.
- **المخطط القياسي والقوالب:** [`resources/video_design_sheet_schema.json`](../resources/video_design_sheet_schema.json)، [`templates/video_design_sheet.template.json`](../templates/video_design_sheet.template.json)، [`templates/production_pipeline_tracker.template.json`](../templates/production_pipeline_tracker.template.json).
