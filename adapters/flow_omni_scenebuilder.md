---
adapter_id: flow_omni_scenebuilder
engine: "Google Flow (Omni 1.2, Scenebuilder, Camera & Control Tools, Image Variations)"
execution_mode: cloud
gate_dependencies: ["gate_1_clean_frame", "gate_2_motion_physics"]
---

# ADAPTER 02: GOOGLE FLOW (OMNI 1.2) — SCENEBUILDER & 4-METHOD LOCATION LOCK

## 1. الوظيفة المعمارية
قيادة المشاهد السردية المتصلة، الجولات المكانية والسياحية، اللقطات التمثيلية والحوارية، وتتابع الزوايا داخل البيئة الواحدة مع الحفاظ على استمرارية المكان والإضاءة.

## 2. بروتوكول قفل الموقع رباعي الطرق (4-Method Location Lock)
لمنع تغير معالم المكان بين لقطة وأخرى داخل المشهد الواحد، يُطبَّق هذا البروتوكول بصرامة:
1. **Method 1 — Master Plate Anchoring (Image-to-Video):** الانطلاق من اللوح المرجعي النظيف المولد عبر `Nano Banana 3` بدلاً من التوليد النصي العشوائي في كل لقطة.
2. **Method 2 — Last-Frame Chaining in Scenebuilder:** سحب الإطار الأخير السليم من اللقطة السابقة كبداية للقطة اللاحقة عند استمرار الحركة، مع إعادة الربط باللوح الأصلي كل لقطتين إلى ثلاث لقطات لتفادي تدهور التفاصيل.
3. **Method 3 — Verbatim Geography Tokens:** تثبيت كتلة وصف الهندسة المكانية واتجاه الضوء نصياً دون تغيير كلمة واحدة عبر جميع لقطات المشهد المرتبطة بنفس `location_lock_id`.
4. **Method 4 — Reverse-Angle Variation:** استخدام أداة `Image Editing & Variations` لاشتقاق الزاوية العكسية (Over-the-Shoulder / Counter-Shot) من نفس اللوح المرجعي قبل تحريكها.

## 3. فصل حركة الكاميرا عن حركة الموضوع (Camera vs. Subject Separation)
يُحظر الاكتفاء بتحريك الكاميرا على مشهد متجمد؛ يجب تعبئة مسارين منفصلين في كل أمر توليد:
- **Camera Control Vector:** تحديد حركة الحامل بدقة (`Dolly In`, `Truck Right`, `Crane Up`, `Subtle Handheld Orbit`) مع سرعة الحركة.
- **Subject Action Vector:** فعل فيزيائي واضح يؤديه العنصر داخل الكادر متفاعلًا مع محيطه (خطوات، التفاتة، حركة يد، تفاعل الضوء والظل، حركة البخار أو الأشجار).

## 4. حدود التفويض والتصعيد (Escalation Trigger)
إذا تطلبت اللقطة اشتباكاً قتالياً سريعاً، تصادماً فيزيائياً معقداً، أو تخطيطاً فراغياً دقيقاً للكاميرا، لا تُنفَّذ في هذا المحول بل تُحوَّل إلى `adapters/comfy_wan_kinetic.md` أو `adapters/blender_3d_stage.md`.
