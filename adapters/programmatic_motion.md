---
adapter_id: programmatic_motion
engine: "Remotion v4 (React Video) + Manim (Data & Analytical Motion) + Scoped 18-App ArtCraft"
execution_mode: local_cpu_gpu
gate_dependencies: ["gate_4_safezones_captions"]
---

# ADAPTER 05: REMOTION, MANIM & SCOPED ARTCRAFT — ARABIC TYPOGRAPHY, CAPTIONS & DATA MOTION

## 1. الوظيفة المعمارية وعزل تطبيقات `ArtCraft` الـ `18` حسب المسار
التوليد البرمجي الحاد للنصوص العربية، الترجمة التفاعلية كلمة بكلمة، بطاقات الأسعار ونداء اتخاذ الإجراء (`CTA`)، تقسيم الشاشة للفودكاست، والخرائط والرسوم البيانية للوثائقيات والأفلام المؤسسية.
- **عزل تطبيقات `ArtCraft` حسب المسار (Strict Mode Scoping):**
  - في مساري السينما والأكشن (`07_cinema_short_films` و`08_action_scifi_vfx`): يُحظر تماماً استخدام `DeckCraft`، `FigCraft`، `DesignCraft`، `CADCraft`، وحزم الشرح المتفجرة أو الكاريوكي الضخم فوق القتال؛ يُقتصر في السينما على تطبيقات الإنهاء السينمائي فقط (`LightCraft`، `PhotoCraft`، `EffectCraft VFX without CG`، `TextureCraft`/`MaterialCraft`، `StencilCraft`، `SoundCraft`، و`FilmCraft exportOtio`).
  - في مسارات الشرح والإعلانات والسوشيال والفودكاست والوثائقي (`01`, `03`, `04`, `05`, `06`, `09`, `10`, `11`): تُفوَّض تطبيقات `VectorCraft`، `DesignCraft`، `FigCraft`، `AniCraft`، `DeckCraft`، و`CADCraft` وفق `blocked_modules` لكل مسار.

## 2. ضوابط الهندسة البصرية والخط العربي (Arabic Typography & `AR_LIBASS_DOUBLE_RESHAPE_GUARD`)
1. **سلامة الرسم والاتجاه:** فرض `direction: 'rtl'` و`unicodeBidi: 'embed'` مع `letter-spacing: 0px` وخطوط عربية معتمدة عالية الوضوح، وتطبيق **`AR_LIBASS_DOUBLE_RESHAPE_GUARD`** (حظر أشكال العرض المسبقة `\uFB50-\uFDFF` و`\uFE70-\uFEFF` داخل نصوص `Remotion`/`libass`/`.ass` لمنع ازدواج التشكيل وتقطع الحروف).
2. **التباين والنظافة البصرية:** تصميم نظيف عالي التباين (`>= 7:1`) بدون تكرار الصناديق الداكنة المؤطرة، مع اعتماد النصوص العائمة أو التظليل البصري الناعم (`Optical Scrim`).
3. **التزامن اللفظي الدقيق:** في مسارات السوشيال ميديا والفودكاست (`10_social_reels_sketches` و`11_vodcast_edutainment`)، تُربط الكلمات بملف الطوابع الزمنية (`word_timestamps.json`) مع قص الوقفات الصامتة تلقائياً.

## 3. حدود مناطق الأمان للمنصات (Tightened Gate 4 Safe-Zone Coordinates)
- **الكادر العمودي `9:16` (`1080x1920` — Instagram Reels / TikTok / Shorts):**
  - الهامش الأفقي الآمن: `X` بين `90px` و`930px` (يحمي شريط أيقونات التفاعل اليمنى في TikTok/Reels بعرض `150px`).
  - الهامش الرأسي الآمن: `Y` بين `240px` و`1500px` (لتفادي اسم الحساب في الأعلى ووصف الفيديو وشريط التمرير في الأسفل).
- **الكادر الأفقي `16:9` (`1920x1080` و`3840x2160`):**
  - الإحداثيات الآمنة: `X` بين `160px` و`1760px`، و`Y` بين `90px` و`940px` (`Title Safe`).

## 4. قاعدة توزيع المهام بين Remotion و Manim
- **Remotion:** العناوين الإعلانية، الكابشن التفاعلي، تقسيم الشاشات، بطاقات الهوية البصرية، وانتقالات الكادر البرمجية.
- **Manim:** الخطوط الزمنية التاريخية، مسارات الخرائط، المعادلات، والمخططات الهيكلية والمالية (تُصدَّر بقناة شفافية `Alpha` لدمجها فوق اللقطات السينمائية).
