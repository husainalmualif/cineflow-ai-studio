---
adapter_id: nano_banana_keyframes
engine: "Nano Banana 3 (Text-to-Image, Image+Text Editing, Multi-Image Composition)"
execution_mode: cloud
gate_dependencies: ["gate_1_clean_frame"]
---

# ADAPTER 01: NANO BANANA 3 — CLEAN KEYFRAMES & IDENTITY LOCK

## 1. الوظيفة المعمارية
توليد الألواح البصرية المرجعية (Master Reference Plates) وأوراق ثبات الشخصيات والمنتجات (Identity Sheets) قبل تمرير أي لقطة إلى محركات التحريك السحابية أو المحلية.

## 2. القواعد التقنية الإلزامية (Gate 1 Compliance)
1. **قاعدة اللوح النظيف (Zero-Text Clean Plate):**
   - يُمنع تضمين أي عناوين، شعارات نصية، واجهات مستخدم وهمية، أو علامات مائية داخل الصورة المولدة؛ تُترك مساحات التكوين الفارغة (Negative Space) نظيفة تماماً لإضافة النصوص العربية لاحقاً عبر محول `programmatic_motion.md`.
   - في حال الحاجة لإدراج شعار علامة تجارية حقيقي، يُدمج عبر وضع `Multi-Image Composition` من ملف الشعار الأصلي المعتمد في `02_Keyframes_and_Assets/` أو يُركّب في مرحلة المونتاج.
2. **قفل ثبات الشخصية والمنتج (4-Angle Identity Sheet):**
   - لكل شخصية رئيسية أو منتج تجاري، يُولَّد لوح مرجعي موحد يثبّت: الملامح، الخامات، درجة حرارة الإضاءة بالكلفن، ونوع العدسة قبل توليد لقطات المشاهد.
3. **توليد إطارات البداية والنهاية (First/Last Frame Pairing):**
   - للقطات التحول البصري أو الانتقال المكاني الدقيق، يُولَّد زوج متطابق الأبعاد (`SHxxx_first.png` و `SHxxx_last.png`) بنفس البذرة اللونية والعدسة لتغذية مسار التحريك بين إطارين.

## 3. قالب بناء البرومبت القياسي (Compiler Template)
يُركّب الوصف البصري للوحة وفق الترتيب التالي:
1. **Subject & Micro-Texture:** وصف دقيق للكتلة والملمس الطبيعي (مسام الجلد، نسيج القماش، بخار الطعام، انعكاس الزجاج) لكسر المظهر البلاستيكي.
2. **Spatial Depth & Foreground/Background:** تحديد عناصر المقدمة والعمق الخلفي بوضوح لتهيئة المنظور ثلاثي الأبعاد عند التحريك.
3. **Optics & Lighting Rig:** البعد البؤري للعدسة (مثل `24mm architectural`, `50mm anamorphic`, `100mm macro`) + اتجاه الإضاءة الرئيسية والجانبية (`Key, Rim, Practical lights`).
4. **Cleanliness Guardrail:** إلحاق قيد النظافة القياسي لمنع التشوهات النصية أو العناصر الدخيلة في الخلفية.

## 4. مسار الحفظ القياسي
تُحفظ المخرجات المعتمدة بعد اجتياز الفحص البصري في:
`02_Keyframes_and_Assets/keyframes/{shot_id}_clean_plate.png`
