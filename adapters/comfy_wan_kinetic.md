---
adapter_id: comfy_wan_kinetic
engine: "Local ComfyUI + Wan 2.2 I2V A14B (GGUF Q4_K_M / 3-Stage High-Motion) + scripts/comfyui_video_bridge.py"
execution_mode: local_gpu
hardware_target: "Universal Local GPU Auto-Scaler (12GB+ VRAM recommended / Dynamic RAM Offload)"
gate_dependencies: ["gate_0_cost_hardware", "gate_1_clean_frame", "gate_2_motion_physics"]
---

# ADAPTER 03: LOCAL COMFYUI + WAN 2.2 I2V — KINETIC MOTION, 3-STAGE HIGH-MOTION & COMBAT ENGINE

## 1. الوظيفة المعمارية والجسر البرمجي المباشر
التنفيذ المحلي عالي الكثافة للقطات الأكشن، القتال السينمائي، الملاحم، والفيزياء المعقدة (السوائل، الغبار، الشرار، القماش، التسارع الجسدي) عبر الجسر البرمجي [`scripts/comfyui_video_bridge.py`](../scripts/comfyui_video_bridge.py) وقالب [`templates/wan22_i2v_f2l_api.template.json`](../templates/wan22_i2v_f2l_api.template.json) بامتثال كامل لبوابة **`Gate S1` (Pre-VFX Optical-Flow + Black-Corner Tear)** وبوابة **`Gate M` (Character Speech Lock)**.

## 2. إدارة الذاكرة والأداء (Universal 12GB+ GPU Profile)
لضمان استقرار نموذج `Wan 2.2 I2V A14B` على بطاقات `12GB+ VRAM` دون طفح الذاكرة:
- **تحميل النموذج والتسريع:** استخدام `UnetLoaderGGUF` لأوزان `High-Noise` و`Low-Noise` (`Q4_K_M`) مع لورا `4-Step Lightning` وتفريغ مشفر النصوص (`UMT5-XXL`) إلى ذاكرة النظام (`RAM`) فور تشفير البرومبت.
- **سلسلة الحركة العالية ثلاثية المراحل (`3-Stage High-Motion`):** استخدام `shift=8.0` و`cfg_high=3.0` للحفاظ على الزخم القتالي ومنع بطء الحركة المصطنع، مع التزام معدل **`24fps`** السينمائي الأصلي وحظر فلتر `CPU FFmpeg minterpolate` تماماً.
- **فك التشفير والتصدير:** إلزامية `VAEDecodeTiled` وعقدة `VHS_VideoCombine` لحفظ المخرجات الخام في `03_Raw_Generations_and_3D/` وتمريرها فوراً لبوابة `Gate S1` و`Gate M` قبل أي طبقات `VFX without CG`.

## 3. حارس استمرارية `F2L` وقفل الكلام `Gate M`
- **حارس `F2L` للقطة الكاميرا الواحدة (`audit_f2l_keyframe_spatial_continuity`):** يُمنع استخدام `WanFirstLastFrameToVideo` للقفز بين زاويتين أو مشهدين مختلفين؛ يُقيَّد `F2L` بالحركة المتصلة ضمن نفس الكاميرا والإضاءة وعدد الشخصيات، بينما تُنفّذ تغييرات الزوايا بلقطات `3-Stage High-Motion I2V` مستقلة يربطها قطع مونتاج نظيف (`Hard/J/L Cut`).
- **قفل الكلام ومكافحة حركة الشفاه الشبحية (`Gate M`):** كل لقطة تُعلن `speech_mode` (`offscreen_narrator` أو `mos_silent_action` لحقن حارس الفم المغلق تلقائياً، أو `onscreen_character_dialogue` لمسارات مزامنة الشفاه الصوتية فقط).

## 4. هندسة البرومبت الحركي ثلاثي الطبقات (Gate S Kinetic Structure)
يجب أن يتضمن وصف التوليد لـ `Wan 2.2` الطبقات الفيزيائية الثلاث:
1. **Primary Kinetic Force (الفعل الميكانيكي الرئيسي):** مسار الجسم، مركز الثقل، والسرعة اللحظية.
2. **Secondary Environment Physics (رد الفعل الفيزيائي للمحيط):** تطاير الشرار أو الغبار عند التماس، حركة القماش والشعر بالقصور الذاتي، وتغير الظلال.
3. **Reactive Camera Rig (استجابة الكاميرا للحركة):** كاميرا تتبع مندفعة (`Dynamic Whip-Track`, `Low-Angle Action Push`, `Impact Micro-Shake` عند لحظة الارتطام فقط).

## 5. التكامل الهجين مع Blender (3D-Guided I2V)
في مشاهد القتال متعددة الشخصيات أو الزوايا المستحيلة، يستقبل هذا المحول تمريرة التخطيط المبدئي (`Blocking Frame / Depth Pass`) من `adapters/blender_3d_stage.md` كمرجع حركة وإضاءة لضمان دقة التشريح والمسافات.
