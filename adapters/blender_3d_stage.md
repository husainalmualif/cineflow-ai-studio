---
adapter_id: blender_3d_stage
engine: "Blender 5.1+/5.3+ & Official Blender Lab MCP 1.0.3+ (BLENDER_EEVEE Vulkan / CYCLES, 2.5D/3D, AgX/Standard & 48kHz WAV Lip Sync)"
execution_mode: local_gpu
gate_dependencies: ["gate_0_cost_hardware", "gate_2_motion_physics"]
---

# ADAPTER 04: BLENDER 5.1+/5.3+ 3D STAGE — SPATIAL BLOCKING, 2.5D/3D CGI & FRAME-EXACT AUDIO SYNC

## 1. الوظيفة المعمارية وحواجز Blender `5.1+/5.3+` (`B1..B7`)
تخطيط حركة الكاميرا في الفراغ ثلاثي الأبعاد، محاكاة المنتجات الفيزيائية الدقيقة (`Tabletop CGI`)، بناء حوامل القص `2.5D` متعددة المستويات (`import_as_mesh_planes` + `view_transform='Standard'`)، رندر الأصول ثلاثية الأبعاد و`Geometry Nodes` و`Gaussian Splats (.ply/.spz بدون Apply Transform)` و`VFX Shadow Catcher + 16-bit Multi-Layer EXR` (`view_transform='AgX'` / `ACES 2.0`)، وتوجيه مشاهد الأكشن قبل إكسائها عبر `Wan 2.2`.
- **قاعدة المحرك وواجهة 5.0+ الأصلية واستراتيجية `5.2 LTS / 5.3`:** اعتمد **`Blender 5.2 LTS`** (مدعوم حتى يوليو `2028`) لمشاريع العملاء الطويلة، و**`Blender 5.3`** لميزات `Vulkan` الافتراضية (`+8.9%` إطارات)، و`Material Lighting`، و`GPv3 Carver`، و`VSE Ripple`، ومكدس `Effects Stack`. استخدم `BLENDER_EEVEE` (Vulkan) أو `CYCLES` حصراً مع واجهات `compositing_node_group` و`file_output_items` و`sequence_editor.strips` و`Slotted Action channelbags`، مع **حظر `read_factory_settings()`** في جلسات `Blender Lab MCP` الحية.
- **حماية الأخطاء القاتلة الستة (`v21.1.0`) وتظليل الأنمي (`Blueprint #6`):** لا تستخدم `ShaderNodeShaderToRGB` داخل `CYCLES` (حصري لـ `BLENDER_EEVEE` + `Material Lighting` + تصحيح ظلال الوجه عبر `Data Transfer Custom Normals` وتحريك `NLA` مزدوج `12fps` فوق كاميرا `24fps`)، اضبط `motion_blur_shutter = 0.5` (`180°` كسر إطار وليس بالثواني)، وتجنّب `CompositorNodeZcombine` وعتبة `Glare = 0.0` وسُمك `Line Art` القديم (`Line_Radius = Legacy_Thickness / 2000`) و`Path Guiding` على `GPU`، وحافظ على الفيديو الخلفي بمساحة `Raw` مع تطبيق `Convert Colorspace (AgX)` على طبقة `3D` الخطية فقط لمنع تطبيق `AgX` مرتين.
- **النمذجة الصلبة والفيزياء و`MNEE`:** اتّبع ترتيب المعدّلات (`Ctrl+A Scale` بأسطوانات `64` ضلعاً ➔ `Mirror` ➔ `Boolean Exact` ➔ `Array/Solidify` ➔ `Bevel` ➔ `Weighted Normal` بالأسفل دائماً)، وشروط `Cycles MNEE` الأربعة (`Transmission = 16` + `Light Linking` + `5.2 Thin Wall` + `5.3 Dispersion`)، وثلاثية منع انفجار الفيزياء (`Mantaflow > 1 voxel`، تكبير القماش `5×–10×` وخبز `Alembic .abc`، و`Cell Fracture Convex Hull` بهامش `0.0002m`).
- **عزل وضع السينما (`Cinema_Action_Mode`):** يُحظر استخدام ألواح الصور المسطحة الثابتة (`Flat Single-Plane Photo Cards`) أو حزم الشرح المتفجرة (`3D Exploded Layer Stacks`) في مساري `07_cinema_short_films` و`08_action_scifi_vfx`؛ تُنفّذ اللقطات ثلاثية الأبعاد السينمائية بتحريك هيكلي وفيزيائي حقيقي (`Rigged / Physics / Matchmoved 3D`).

## 2. بروتوكول مزامنة التايملاين والصوت الصارم (Frame-Exact `1.00x` WAV Protocol)
لمنع أي انزياح زمني بين الصوت والصورة مع الحفاظ التام على طبيعة الصوت البشري (`1.00x` بدون مطّ أو تغيير سرعة الصوت):
1. **قفل معدل الإطارات أولاً:** يُثبَّت معدل الإطارات (`24` أو `25` أو `30` أو `60 FPS`) في إعدادات المشهد قبل استيراد أي ملف صوتي أو وضع أي مفتاح حركة (`Keyframe`).
2. **الصيغة الصوتية المعتمدة:** يُستورد الصوت حصراً بصيغة `WAV` غير مضغوطة بتردد `48kHz` مع تفعيل إظهار الموجة الصوتية (`Display Waveform`)، وتفعيل خياري `AV-sync` و`Audio Scrubbing` في التايملاين.
3. **مزامنة المسارات المتعددة:** عند وجود حوار ومؤثرات وموسيقى متداخلة، تُطابق العلامات الزمنية على `48kHz` مع الحفاظ على الصوت البشري غير ممدود.
4. **معالجة الانزياح بعد الرندر (Video-PTS Alignment Only):** إذا رُصد أي فرق زمني طفيف بعد التصدير، يُعالج عبر ضبط طوابع إطارات الفيديو (`setpts` / trim handle) فقط دون مطّ أو ضغط مسار الصوت البشري (`VO stays 1.00x`).

## 3. التحريك الصوتي الإجرائي ومزامنة الشفاه (Procedural Audio & Lip Sync)
- **تحريك العناصر والبيئة بالصوت:** استخدام `Sound to Samples` لتحويل الترددات الصوتية (ضربات الإيقاع أو الانفجارات) إلى منحنيات تقود `Shape Keys` أو الإضاءة أو الكاميرا مع تهذيب المنحنى عبر معدّل `Envelope`.
- **مزامنة شفاه الشخصيات (`Gate M` Compliant):** ربط ملف الحوار المعزول (`Clean Vocal 48kHz WAV`) بمفاتيح الوجه (`Shape Keys` / `Pose Library` وإضافات مزامنة الشفاه المتوافقة مثل `Premik/blender_rhubarb_lipsync_ng` `v1.8.1` بنمط `phonetic` المستقل عن اللغة للعربية والمختبر حتى `5.2.0 LTS`) عند تفعيل `speech_mode: "onscreen_character_dialogue"` فقط.

## 4. مخرجات الجسر الهجين
يُصدّر المشهد إما كرندر نهائي (`CYCLES / BLENDER_EEVEE` عبر `Blender 5.1+/5.3+`) لمشاريع المنتجات والعقارات والمؤثرات (`16-bit EXR` / `ProRes 4444`)، أو كتمريرات توجيهية (`Clean Viewport / Depth / Normal`) لتغذية `adapters/comfy_wan_kinetic.md`.
