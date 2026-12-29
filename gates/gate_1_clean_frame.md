---
gate_id: gate_1_clean_frame
stage: "Pre-Animation Keyframe Inspection"
blocking: true
applies_to_adapters:
  - "adapters/nano_banana_keyframes.md"
  - "adapters/flow_omni_scenebuilder.md"
  - "adapters/comfy_wan_kinetic.md"
---

# GATE 1: CLEAN REFERENCE PLATE & IDENTITY INTEGRITY

## 1. الغرض الهندسي
منع تمرير أي لوح بصري مرجعي (`Keyframe Plate`) يحتوي على تشوهات نصية أو بصرية إلى محركات توليد الفيديو؛ لأن محركات التحريك تضخّم أخطاء الصورة التأسيسية وتحوّلها إلى عناصر عائمة تشوّه اللقطة.

## 2. قائمة الفحص الإلزامية قبل التحريك (Pre-I2V Checklist)
تُرفض اللوحة المرجعية ويُعاد توليدها فوراً في `Nano Banana 3` إذا رُصد أي عنصر مما يلي:
1. **حظر النصوص المولدة عشوائياً (Zero Gibberish Text):**
   - وجود حروف عربية مقطعة أو معكوسة أو طلاسم إنجليزية على اللافتات، العبوات، الجدران، أو الشاشات داخل الكادر.
   - وجود شريط ترجمة وهمي (`Fake Subtitles`) أو واجهات كاميرا (`Viewfinder REC UI`) أو علامات مائية في زوايا الصورة.
2. **السلامة التشريحية والهندسية (Anatomical & Structural Sanity):**
   - تشوه الأصابع والأطراف، أو عدم تطابق ملامح الوجه والملابس مع ورقة ثبات الشخصية (`Identity Sheet`).
   - انحناء الخطوط المعمارية الرأسية في مسارات العقارات والعمارة (`06_real_estate_architecture`).
   - ظهور ملمس شمعي بلاستيكي على الوجوه أو الأطعمة في مسارات المنتجات والتغطيات (`02_product_showcase_cgi` و`04_tourism_hospitality`).
3. **حجز المساحة السلبية للجرافيك (Negative Space Reservation):**
   - إذا كانت اللقطة تتضمن نصاً عربياً برمجياً في حقل `programmatic_overlay.arabic_text`، يجب أن يحتوي الكادر على منطقة تكوين هادئة تسمح بتركيب النص عبر `Remotion` دون تغطية وجه الشخصية أو المنتج الرئيسي.

## 3. شرط الإغلاق البرمجي في الـ EDL
لا تُعتمد اللقطة للانتقال إلى المرحلة التالية إلا بعد فحص اللوح المحفوظ في `02_Keyframes_and_Assets/keyframes/{shot_id}_clean_plate.png` وتعيين الحقل:
`"gates_check": { "clean_frame_gate_1": true }`
