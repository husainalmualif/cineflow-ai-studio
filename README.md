<div align="center">

![CineFlow AI Studio v21.1.0](assets/cineflow_hero_banner.png)

# استوديو سينما فلو الذكي — CineFlow AI Studio 🎬 (`v21.1.0`)

[![Release](https://img.shields.io/badge/Release-v21.1.0-E63950?style=for-the-badge)](https://github.com/husainalmualif/cineflow-ai-studio/releases/tag/v21.1.0)
[![CI](https://img.shields.io/github/actions/workflow/status/husainalmualif/cineflow-ai-studio/ci.yml?branch=main&style=for-the-badge&label=CI%20Tests)](https://github.com/husainalmualif/cineflow-ai-studio/actions)
[![License](https://img.shields.io/badge/License-Apache--2.0-10B981?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.11%20%7C%203.12-3B82F6?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![5-Layer Router](https://img.shields.io/badge/5--Layer%20Router-12%20Profiles-0284C7?style=for-the-badge)](#-محرك-السينما-المحلي-comfyui--wan-22-a14b-gguf-والموجّه-المعياري-خماسي-الطبقات)
[![Omni-Cinema VFX](https://img.shields.io/badge/Omni--Cinema-8%20Pillars%20%2B%2012%20VFX-DC2626?style=for-the-badge)](references/46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md)
[![ComfyUI Wan 2.2](https://img.shields.io/badge/ComfyUI-Wan%202.2%20A14B%20GGUF-0EA5E9?style=for-the-badge)](#-محرك-السينما-المحلي-comfyui--wan-22-a14b-gguf-والموجّه-المعياري-خماسي-الطبقات)
[![ArtCraft](https://img.shields.io/badge/Rust%20ArtCraft-18%20Apps-DEA584?style=for-the-badge&logo=rust&logoColor=black)](#-2-تطبيقات-rust-المحلية-الـ-18-artcraft--blender-53--remotion--davinci-resolve)
[![Blender](https://img.shields.io/badge/Blender%205.3-2.5D%20%26%20Lab%20MCP-EA7600?style=for-the-badge&logo=blender&logoColor=white)](references/45-blender-5-mcp-25d-cutout-grease-pencil-and-3d-pipeline.md)
[![Craft MCP](https://img.shields.io/badge/Craft%20MCP-61%20Tools-A855F7?style=for-the-badge)](mcp/craft_stdio_server.py)
[![4D Styles](https://img.shields.io/badge/Visual%20Styles-27%20(4D%20Lock)-F59E0B?style=for-the-badge)](#-4-دليل-الأساليب-الـ-27-والعناصر-الإبداعية-الكاملة)
[![Gate J](https://img.shields.io/badge/Auteur%20%26%20Gate%20J-v21.1.0-0F766E?style=for-the-badge)](references/44-transhuman-bisociation-genie4-choreography-and-jury-gate.md)

**الإصدار `21.1.0`** — المنسّق الأعلى والمؤلف والمخرج السينمائي المستقل (`Auteur Screenwriter & Autonomous Showrunner`) — **يقدّم في `v21.1.0` محرك «الإخراج السينمائي الشامل ذي الـ 8 ركائز والـ 12 خدعة بصرية» (`8-Pillar Omni-Cinema & 12-VFX Director`: `scripts/omni_cinema_vfx_and_genre_director.py`، وسجل `resources/cinema_genres_vfx_and_animation_registry.json`، والمرجع `references/46-omni-cinema-3d-2d-hyperreal-vfx-scifi-mythic-and-epic-directing.md` لأفلام `3D`، الأنمي `2D Sakuga` بـ `12fps` فوق حركة `24fps`، الواقعية الفائقة، السينما الروائية، `VFX_01..VFX_12`، الخيال العلمي، الأسطورية، والملحمية بسلّم التنصيف الرباعي وسقوط الصمت `1.5s`، المعزول تلقائياً لصالح المسارات `Profiles 02 / 07 / 08 / 12`) فوق معمارية «محرك التوجيه المعياري خماسي الطبقات» (`5-Layer Modular Router Engine`) بـ `12` مساراً إنتاجياً معزولاً (`profiles/01..12` + `config/routing_matrix.yaml`)، وعزل سياق تلقائي للمراجع `references/01..46` وقت التشغيل، و`6` محوّلات أدوات (`adapters/01..06`)، وحزم سينمائية ولغوية قابلة للقفل بدون تسريب خصوصية (`packs/dialects/natural_arabic_dialects_and_gulf.md`)، و`3` عقود مخططات قياسية (`schemas/01..03`)، ومولّد بروكسي `720p All-Intra (-g 1)` (`scripts/router_cli.py`)، و`5` بوابات جودة متتابعة (`Gate 0..4`) مربوطة فعلياً بـ `Gate S1` (التدفق البصري وتمزّق الزوايا السوداء) و`Gate M` (قفل الكلام والشفاه) وحظر `CPU minterpolate` وماسترنغ `Split-Bus` وتصدير التايملاين حصراً عبر `scripts/nle_project_exporters.py` (`OpenTimelineIO 6-Track`, `DaVinci Resolve Free/Studio`, `CapCut Desktop Free`, `Blender VSE`)** — فوق كامل ترسانة `ComfyUI + Wan 2.2 A14B` (`3-Stage High-Motion` + حارس `F2L`) و`Blender 5.1+/5.3+` (`12` وضعاً + `Blender Lab MCP`) والتجسيد الصوتي (`FFmpeg afir`) والموتيفات الدلالية وبوابة `Gate J >= 7.5/10` والثالوث السحابي الرائد و`18` تطبيق Rust محلي (`ArtCraft`) و`100` انتقال × `4` محاور و`27` أسلوباً رباعي الأبعاد و`61` أداة MCP مجمدة بلا تضخم.

[🎬 المعاينات الحية المتحركة (10 عروض)](#-معرض-المعاينات-الحية-المتحركة--live-animated-v2102-showcase) • [🎥 Wan 2.2 والموجّه الـ 12](#-محرك-السينما-المحلي-comfyui--wan-22-a14b-gguf-والموجّه-المعياري-خماسي-الطبقات) • [🏆 لماذا يتفوق هندسياً؟](#-لماذا-يتفوق-cineflow-هندسياً-التوافق-المجاني-وفلسفة-الاحتواء) • [🚀 التثبيت والتفعيل الفوري](#-1-التثبيت-وخطوات-التفعيل-الفوري-للأداء-العالي) • [🦀 ArtCraft الـ 18 وBlender 5.3](#-2-تطبيقات-rust-المحلية-الـ-18-artcraft--blender-53--remotion--davinci-resolve) • [🧭 طريقة الاستخدام بالصور](#-3-طريقة-الاستخدام-بالصور-خطوة-بخطوة) • [🎨 الأساليب الـ 27 والعناصر](#-4-دليل-الأساليب-الـ-27-والعناصر-الإبداعية-الكاملة) • [🏗️ معمارية المراحل الـ 5](#-5-معمارية-المراحل-الخمس-وبوابة-الفحص-الجنائي-1212) • [⚡ أوامر CLI و MCP](#-6-التشغيل-السريع-عبر-cli-وإعداد-mcp) • [📁 هيكل المستودع](#-7-هيكل-ملفات-المستودع-v2102)

</div>

---

## 🎬 معرض المعاينات الحية المتحركة — Live Animated `v21.1.0` Showcase

معاينات حقيقية خفيفة بصيغة **`Animated WebP`** (`2.28 MB` إجمالاً لجميع الـ `10` عروض • `0` بايت إضافي في ميزانية التوكنز) تستعرض أبرز قدرات **`CineFlow AI Studio v21.1.0`** بدءاً من محرك السينما المحلي **`ComfyUI Portable + Wan 2.2 I2V A14B GGUF`** والموجّه المعياري خماسي الطبقات (`12` مساراً معزولاً)، مروراً بالأساليب الـ `27` والتايبوجرافي العربي (`HarfBuzz`) والانتقالات الـ `100×4` والتجسيد الصوتي **`afir`** وبوابة تحكيم المهرجانات **`Gate J`**:

| 1. محرك السينما والقتال المحلي `ComfyUI + Wan 2.2 A14B GGUF` (`v21.1.0`) | 2. الموجّه المعياري خماسي الطبقات `12 Profiles + Gates 0..4` (`v21.1.0`) |
| :---: | :---: |
| ![محرك السينما المحلي ComfyUI Wan 2.2 A14B ثلاثي المراحل وبوابات S1 وM](assets/previews/09_v21_comfyui_wan22_3stage_gate_s1_m.webp) | ![الموجه المعياري خماسي الطبقات 12 مسارا وبوابات 0..4 وتصدير OTIO](assets/previews/10_v21_5layer_12profile_router_and_gates.webp) |
| توليد حركة سينمائية وقتال `3-Stage` + حارس `F2L` للكاميرا الواحدة + فحص تدفق بصري `Gate S1` + قفل شفاه `Gate M` + `24fps` أصلي وفولي `48kHz`. | تصنيف تلقائي لمسار واحد من `12` + عزل المراجع والمحظورات + بوابات `Gate 0..4` + بروكسي `720p -g 1` + تصدير `6-Track OTIO` لـ `DaVinci Resolve Free`. |

| 3. الكولاج الورقي الليفي (`collage_mixed_media`) | 4. تحوّل الأساليب الـ 27 (`Retro ➔ Cyberpunk ➔ Minimal`) |
| :---: | :---: |
| ![الكولاج الورقي بطبقتين وظلال حقيقية](assets/previews/01_style_paper_collage_torn.webp) | ![تحوّل الأساليب رباعية الأبعاد الـ 27](assets/previews/02_style_morph_27_taxonomy.webp) |
| حواف ورقية ليفية بطبقتين + طابع مثقّب + شمس دوّارة `40` تدريجة + `2fps` تحبّب سينمائي. | مقارنة حيّة لـ `3` عوالم متباينة (`4:3 VHS`، `Cyberpunk Neon`، `Minimalism 55%`) بانتقال مائل. |

| 5. 48 حركة نص عربي (`HarfBuzz`) + قفل `<= 50ms` | 6. محرك الانتقالات الـ `100` × `4` محاور |
| :---: | :---: |
| ![حركات النص العربي المتصل وكاريوكي القفل الثلاثي](assets/previews/03_arabic_harfbuzz_trilock.webp) | ![محرك الـ 100 انتقال رباعي المحاور](assets/previews/04_transitions_100x4_engine.webp) |
| دخول `RTL` متّصل بدون تقطيع حروف + كاريوكي متزامن بالمللي ثانية مع موجة صوت `48kHz`. | `Whip Pan + RGB Split`، `Iris Circle Expand` بارتداد مرن، و`Paper Tear` ليفي مائل. |

| 7. تقسيم الشاشة المتزامن (`0px Lag` + `back.out`) | 8. قواعد `seek(t)`: شبكة `Bento` + رسم `7Hz` حيّ |
| :---: | :---: |
| ![تقسيم الشاشة الثلاثي المتزامن بلا انزلاق](assets/previews/05_split_screen_0px_lag.webp) | ![شبكة بينتو الإحداثية وغليان الطباشير 7Hz](assets/previews/06_bento_and_7hz_sketch.webp) |
| دخول متدرج `RTL` لـ `3` إطارات عبر مسار واحد مشترك (`split_trajectories.json`) وبعمق `0.35x`. | توسّع إحداثي حقيقي بدون تشويه `scale()` + حلقة وسهم طباشيري يغلي حياً بـ `7Hz` (`3` بذور). |

| 9. موتيفات `Qalam` الخطية وتحوّل `Bezier` (`v20.0.0`) | 10. التجسيد الصوتي `afir` وبوابة التحكيم `Gate J` (`v20.0.0`) |
| :---: | :---: |
| ![موتيفات خط القلم وتحول بيزييه الدلالي](assets/previews/07_v20_qalam_bezier_morph.webp) | ![التجسيد الصوتي الفيزيائي ورادار تحكيم Gate J](assets/previews/08_v20_worldizing_and_gate_j.webp) |
| رسم خطي بسنّ القلم المائل `RTL` وتحوّل سلس لـ `8` نقاط `Cubic Bezier` مع تصدير `SVG / Lottie v5`. | انعكاسات `6-Tap RIR` وتوزيع `ITD/ILD` ستيريو + رادار تحكيم المهرجانات **`Gate J >= 7.5/10`**. |

---

## 🎥 محرك السينما المحلي `ComfyUI + Wan 2.2 A14B GGUF` والموجّه المعياري خماسي الطبقات

<div align="center">

![محرك السينما المحلي ComfyUI + Wan 2.2 A14B والموجّه المعياري خماسي الطبقات](assets/cineflow_comfyui_wan22_and_5layer_router.png)

</div>

يجمع **`CineFlow AI Studio v21.1.0`** بين **التوليد السحابي الرائد** و**السينما المحلية الحرّة عالية الحركة** عبر جسر بايثون مباشر (`scripts/comfyui_video_bridge.py` + `templates/wan22_i2v_f2l_api.template.json` — **صفر خوادم MCP إضافية** حفاظاً على سقف الـ `61` أداة)، محكوماً بـ **الموجّه المعياري خماسي الطبقات (`12` مساراً معزولاً)**:

- **سلسلة الحركة الثلاثية (`3-Stage High-Motion` على `12GB+ VRAM`):** تفريغ مشفّر النصوص `UMT5-XXL` إلى ذاكرة الـ RAM مع `VAEDecodeTiled`، وتنفيذ ثلاث مراحل حقيقية (`Pass 1 Base cfg=3.5` ➔ `Pass 2 High-Noise LoRA 0.75` ➔ `Pass 3 Low-Noise LoRA 1.0`, `shift=8.0`) بدلاً من القفز السريع الذي يجمّد القتال أو يشوّه الحركة.
- **حارس استمرارية الكاميرا الواحدة لـ `F2L` (`audit-f2l`):** يمنع تشويه الانتقال بين زاويتين أو مشهدين مختلفين عبر `WanFirstLastFrameToVideo`؛ ويحوّل الانتقالات بين الزوايا تلقائياً إلى `I2V` عالي الحركة لكل زاوية مع قص سينمائي نظيف (`Hard/J/L Cut`).
- **بوابات الفحص الجنائي قبل الدمج (`Gate S1` + `Gate M` + `24fps` أصلي):**
  - **`Gate S1`:** يعمل على لقطة الفيديو **الخام قبل دمج المطر أو الشرر** لقياس التدفق البصري غير الأفيني (`RANSAC Optical Flow`) وكشف تمزّق الزوايا السوداء المفاجئ في منتصف اللقطة.
  - **`Gate M`:** يُلزم كل لقطة سينمائية بوضع كلام صريح (`offscreen_narrator` أو `mos_silent_action` لحقن قفل الفم المغلق ومنع «الكلام الشبحي» غير المتزامن، أو `onscreen_character_dialogue` لمحركات مزامنة الشفاه الحقيقية فقط).
  - **حظر `CPU minterpolate` + فولي قتال `48kHz`:** التسليم بمعدل **`24fps` سينمائي أصلي** دون تداخل إطارات ضبابي، مع مزامنة فولي الاصطدام بالمللي ثانية مع ذروة الحركة البصرية في اللقطة.
- **العزل التام عبر `12` مساراً (`profiles/01..12`):** يختار `scripts/router_cli.py` (`classify`) مساراً واحداً فقط ويُغلق المحظورات تلقائياً (فلا تتسرّب بطاقات الشرح أو شارات الديزاين شيت إلى `08_action_scifi_vfx`)، مع توليد بروكسي `720p -g 1` وتصدير مفتوح إلى **`DaVinci Resolve Free (.otio)`** و`CapCut` و`Blender VSE`.

```bash
# 1. فحص جاهزية خادم ComfyUI المحلي (127.0.0.1:8188) وتوافر نماذج Wan 2.2 A14B GGUF
python scripts/comfyui_video_bridge.py check

# 2. التحقق من استمرارية الكاميرا الواحدة قبل توليد F2L (أو التبديل التلقائي لـ I2V)
python scripts/comfyui_video_bridge.py audit-f2l --start-image start_2k.png --end-image end_2k.png

# 3. توليد لقطة سينما/أكشن محلية عالية الحركة (3-Stage) + فحص Gate S1 وGate M تلقائياً
python scripts/comfyui_video_bridge.py generate --start-image clean_plate_2k.png --high-motion --speech-mode offscreen_narrator --prompt "Choreographed fantasy swordsmanship parry on wet stone deck, molten golden sparks, rain mist, dynamic handheld dolly, closed mouth clenched jaw, no blood/gore" --project-dir out/cinema_scene

# 4. تصنيف المشروع ضمن أحد المسارات الـ 12 وتوليد بروكسي 720p All-Intra (-g 1) وتشغيل بوابات Gate 0..4
python scripts/router_cli.py classify --prompt "فيلم أكشن قتال سيوف ملحمي 16:9"
python scripts/router_cli.py proxies --input-dir out/cinema_scene/03_Flow_Rushes --output-dir out/cinema_scene/03_Proxies
python scripts/router_cli.py run-gates --workspace out/cinema_scene
```

---

## 🏆 لماذا يتفوق CineFlow هندسياً؟ (التوافق المجاني وفلسفة الاحتواء)

### 1. يعمل 100% على DaVinci Resolve Free المجاني (بدون ترخيص Studio المدفوع $295)
تعتمد معظم مهارات الأتمتة التقليدية على واجهة التحكم البرمجية الحية (`External Python Scripting API`)، وهي ميزة أغلقتها شركة **Blackmagic Design** في النسخة المجانية وحصرتها في نسخة **Studio المدفوعة ($295)**؛ مما يؤدي إلى تعطلها لدى أغلب المستخدمين.

يتجاوز **CineFlow AI Studio** هذا القيد جذرياً عبر الاعتماد على **معايير الصناعة السينمائية المفتوحة** المعتمدة رسمياً:
* **تصدير تايم لاين احترافي من 6 مسارات:** بصيغة `OpenTimelineIO (.otio)` القياسية مع دعم الانتقالات الحقيقية (`Transition.1`).
* **توافق مزدوج شامل:** تصدير فوري لصيغ `FCP7 XML` وملفات تدريج الألوان `.cube 3D LUT`.
* **استيراد رسمي ومباشر:** يفتح المشروع بكامل مساراته وانتقالاته في **DaVinci Resolve Free** عبر القائمة الرسمية `File > Import > Timeline` دون أي حواجز برمجية أو تكاليف إضافية.

### 2. فلسفة «الاحتواء والتنسيق» (Orchestration) لا التنافس
لا يعيد **CineFlow** اختراع العجلة، بل يعمل كـ **مخرج ومنسّق أعلى (Showrunner)** يحتوي أفضل محركات التنفيذ مفتوحة المصدر (`HyperFrames`، `Remotion v4`، و`FFmpeg`) ويوظفها كأدوات تنفيذية خاضعة لسيادة الديزاين شيت (`Stage 3`)، ومحكومة ببوابات الفحص الجنائي الـ 12 وبوابة تحكيم المهرجانات (**Gate J**).

---

## 🚀 1. التثبيت وخطوات التفعيل الفوري للأداء العالي

> 📖 **الدليل التفصيلي الكامل لجميع أنظمة التشغيل (Windows / macOS / Linux):** راجع [`references/36-workstation-prerequisites-and-high-performance-setup.md`](references/36-workstation-prerequisites-and-high-performance-setup.md).

تعمل نواة الاستوديو (`scripts/*.py` و`mcp/craft_stdio_server.py`) بالمكتبة القياسية لبايثون (`Python 3.9+`) بلا اعتماديات إلزامية، **ولتشغيل المهارة بالأداء الخارق الكامل (`tier_3_super_studio_full`) فور تنزيلها، اتّبع الخطوات الأربع بالترتيب:**

<div align="center">

![مجموعة تطبيقات Rust المحلية الـ 18 وطبقات الاستوديو الخمس](assets/cineflow_18rust_and_5tier_stack.png)

</div>

### الخطوة (أ): تثبيت المهارة وتفعيل خوادم MCP تلقائياً

- **على Windows PowerShell:**
```powershell
# 1. استنساخ المستودع
git clone https://github.com/husainalmualif/cineflow-ai-studio.git
cd cineflow-ai-studio

# 2. السماح بتشغيل npm و npx مباشرة في PowerShell دون قيود التوقيع
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 3. تثبيت المهارة عالمياً + الخطوط الـ 54 مفتوحة المصدر + حزمة الدقة العالية + فحص الجاهزية التلقائي
.\mcp\Install-CineFlowStudio.ps1 -Global -InstallHighPerf
```

- **على macOS / Linux (`Bash`):**
```bash
git clone https://github.com/husainalmualif/cineflow-ai-studio.git
cd cineflow-ai-studio

# تثبيت المهارة والـ 54 خطاً ومهارات النظام البيئي + طباعة قائمة التفعيل وفحص الجاهزية
bash mcp/project-setup.sh --global
```

### الخطوة (ب): تثبيت حزمة الدقة العالية لبايثون (`requirements-high-perf.txt`)

```bash
pip install -r requirements-high-perf.txt
```

| الحزمة | الدور داخل `CineFlow AI Studio` | تحذير منع التضارب |
| :--- | :--- | :--- |
| **`faster-whisper>=1.0.0`** | استخراج توقيت الكلمة العربية بالمللي ثانية (`<= 50ms` Tri-Lock) وفحص وضوح الكلام بعد الدمج (`Post-Mix ASR` عبر أنبوب `16kHz f32le` على `CPU int8`). | آمنة على Windows/macOS/Linux بدون تعليق `PyAV/CUDA`. |
| **`opencv-python-headless>=4.8.0`** | كشف الوجوه، مناطق الأمان، وتدفق الحركة (`Optical Flow`) لمنع حجب الوجوه أو الجمود البصري. | **ممنوع تثبيت `opencv-python` مع `opencv-python-headless` في نفس البيئة.** |
| **`arabic-reshaper>=3.0.0`** | تشكيل وربط الحروف العربية كطبقة مساندة لمحرك `HarfBuzz/Raqm`. | لا تستخدمها لتقسيم النص حرفاً بحرف. |
| **`python-bidi>=0.4.2`** | ضبط الاتجاه الثنائي (`RTL/LTR`) وعزل الأرقام والمصطلحات الإنجليزية. | تحمي الأقواس والعلامات والترقيم. |
| **`opentimelineio>=0.16.0`** + `Pillow` + `scipy` + `jsonschema` | بناء وفحص ملفات **`6-Track timeline.otio`**، توليد إطارات الأسلوب (`Style Frames`)، تحليل `DSP`، والتحقق من مخططات `JSON`. | متوافقة بالكامل مع Python `3.9–3.12+`. |

---

## 🦀 2. تطبيقات Rust المحلية الـ 18 (`ArtCraft`) + `Blender 5.3` + `Remotion` + `DaVinci Resolve`

لتحقيق أقصى سرعة ومعالجة محلية احترافية **بجانب الثالوث السحابي الرائد** (`Google Flow` + `Lyria 4` + `Google AI Studio`):

### أ. جميع تطبيقات **`ArtCraft`** الرسمية الـ `18` (عبر بوابة MCP واحدة `craft-ai-mcp --stdio`)

| # | التطبيق (`App ID`) | الاستخدام المخصّص داخل `CineFlow AI Studio` |
| :-: | :--- | :--- |
| 1 | **`PhotoCraft` (`photocraft`)** | تعديل الصور، تفريغ العناصر، تجهيز طبقات الكولاج الممزق والـ PNG الشفافة. |
| 2 | **`VectorCraft` (`vectorcraft`)** | تصميم الشعارات، الأيقونات، الأقواس والشارات الفيكتورية الحادة. |
| 3 | **`FilmCraft` (`filmcraft`)** | مونتاج محلي سريع وتصدير `exportOtio` فقط (تجنّب `tts.*` العربي واستخدم `AI Studio`). |
| 4 | **`LightCraft` (`lightcraft`)** | تطوير صور `RAW` وتوحيد التباين والتدرج اللوني قبل إدخالها للفيديو. |
| 5 | **`PdfCraft` (`pdfcraft`)** | قراءة وفحص ملفات الديزاين شيت المرفقة من العميل (`Case A PDF`). |
| 6 | **`EffectCraft` (`effectcraft`)** | مؤثرات `VFX`، خامات `VHS`، توهج `Halation` ودمج بصري محلي. |
| 7 | **`DesignCraft` (`designcraft`)** | تنضيد لوحات الديزاين شيت، الإطارات التحريرية، وبوسترات الغلاف. |
| 8 | **`WordCraft` (`wordcraft`)** | تحرير السكربتات الطويلة ومراجعة الصياغة وسجلات النطق اللهجي. |
| 9 | **`SoundCraft` (`soundcraft`)** | تنظيف الصوت، موازنة الـ EQ، وتجهيز المؤثرات الصوتية اللمسية `48kHz`. |
| 10 | **`DeckCraft` (`deckcraft`)** | بناء عروض المشروع، الستوريبورد، وعروض التخرج الأكاديمية (`16:9`). |
| 11 | **`GridCraft` (`gridcraft`)** | جداول التوقيت (`EDL`)، قوائم اللقطات، وتحليل ميزانية الأرصدة. |
| 12 | **`AniCraft` (`anicraft`)** | تحريك الفيكتور ثنائي الأبعاد `2D` والستيكرات والشخصيات المبسّطة. |
| 13 | **`FigCraft` (`figcraft`)** | تصميم بطاقات الواجهات (`UI/HUD`) وشاشات `Bento` والنماذج التفاعلية. |
| 14 | **`TextureCraft` (`texturecraft`)** | رسم خامات ثلاثية الأبعاد (`3D Texture Painting`) للعناصر والعناوين المجسمة. |
| 15 | **`MaterialCraft` (`materialcraft`)** | بناء خامات `PBR` إجرائية (ألياف الورق الممزق، التحبب، المعدن، القماش). |
| 16 | **`CADCraft` (`cadcraft`)** | رسومات ومخططات هندسية دقيقة `2D/3D` لشروحات المشاريع والـ STEM. |
| 17 | **`StencilCraft` (`stencilcraft`)** | تصميم أقنعة `Silhouette / Stencil` الفيكتورية لانتقالات `Track Matte`. |
| 18 | **`Craft Anything` (`craftanything`)** | بناء أدوات دقيقة مخصصة (`Micro-Tools`) عند الطلب لأتمتة مهام خاصة. |

#### خطوات تفعيل ربط **`ArtCraft v0.21.2+`** بصفر تضخم أدوات:
1. ثبّت `ArtCraft Launcher` من [`https://getartcraft.com/`](https://getartcraft.com/) ثم ثبّت التطبيقات الـ `18` (أو ما تحتاجه لمشروعك؛ وأي تطبيق غير مثبّت محلياً يسقط بسلاسة إلى `Clean-Room SVG/Canvas/FFmpeg Fallback`).
2. أنشئ ملف **`flags.toml`** في مسار إعدادات نظامك:
   - **Windows:** `%LOCALAPPDATA%\ArtCraft\flags.toml`
   - **macOS:** `~/Library/Application Support/ArtCraft/flags.toml`
   - **Linux:** `~/.config/ArtCraft/flags.toml`
   وضع فيه:
   ```toml
   [flags]
   AI-MCP = true
   ```
3. أعد تشغيل `ArtCraft Launcher` وفعّل الخيار يدوياً من: **`Settings > MCP connections > Allow MCP connections to Craft apps`**.
4. اربط خادم MCP **واحد فقط** (`craft-ai-mcp --stdio`) الذي يكشف `4` أدوات ميتا (`craft_list_apps`, `craft_find_tools`, `craft_describe_tool`, `craft_call_tool`).
5. **مهم بعد تثبيت أي تطبيق جديد (مثل `AniCraft` أو `FigCraft`):** اضغط **Refresh / Reload** لخادم `artcraft` داخل قائمة MCP Servers في عميلك لأن قائمة التطبيقات تُقرأ عند بدء التشغيل.

### ب. **`Blender 5.1+/5.3+` + `Blender Lab MCP`** و **`Remotion v4.0.551`** و **`DaVinci Resolve Free`** و **`CapCut Desktop Free`**
- **`Blender 5.1+/5.3+` + `Blender Lab MCP 1.0.3+` ([`Reference 45`](references/45-blender-5-mcp-25d-cutout-grease-pencil-and-3d-pipeline.md)):**
  - خط إنتاج **`2.5D` Multi-Plane Parallax & Cutout Puppet Rigging** (`Nano Banana 3 2K` Turnaround + `6` تعابير وجه ➔ تفريغ `RGBA` في `PhotoCraft` ➔ استيراد `bpy.ops.image.import_as_mesh_planes` بوضع `SHADELESS` وتعويض منظور تلقائي `scale(z)=d(z)/d_ref` مع إدارة ألوان `Standard` للـ NPR أو `AgX / ACES 2.0` للـ `3D`) + `Isometric Exploded Glass Stack` + `Grease Pencil v3` + `Geometry Nodes` + `5.3 3D Gaussian Splats (.ply/.spz)` + `VSE .otio`.
  - التفعيل: ثبّت Blender من [`blender.org`](https://www.blender.org/download/) والإضافة الرسمية [`Blender Lab MCP`](https://www.blender.org/lab/mcp-server/)، فعّل `Edit > Preferences > System > Network > Allow Online Access` و`Auto Start` وتأكد من ظهور `✓ Server is running` (مع حظر `read_factory_settings()` و`Apply Transform` على الـ Splats).
- **`Remotion v4.0.551` (موثّق بـ `14` مهارة رسمية داخل `references/remotion_skills_official/`):**
  ```bash
  npm install remotion@4.0.551 @remotion/cli@4.0.551 @remotion/captions@4.0.551 @remotion/transitions@4.0.551 @remotion/layout-utils@4.0.551 @remotion/media@4.0.551 mediabunny
  ```
- **`ComfyUI Portable + Wan 2.2 A14B` (`Fallback #1` المحلي للسينما والقتال — `12GB+ VRAM`، راجع القسم `4-د` في [`Reference 36`](references/36-workstation-prerequisites-and-high-performance-setup.md)):**
  - جسر بايثون مباشر (`scripts/comfyui_video_bridge.py` + `templates/wan22_i2v_f2l_api.template.json` بصفر خوادم MCP إضافية) يرفع إطارات البداية/النهاية، يفعّل سلسلة الحركة الثلاثية (`--high-motion`: Base `cfg=3.5` ➔ High-LoRA `0.75` ➔ Low-LoRA `1.0`, `shift=8.0`)، يفرض **حارس استمرارية الكاميرا الواحدة لـ `F2L`** (`audit-f2l`) و**بوابة `Gate M` لمنع الكلام الشبحي وحماية مزامنة الشفاه** (`--speech-mode`)، ثم يُخضع كل لقطة خام تلقائياً لبوابة **`Gate S1` + كاشف تمزّق الزوايا السوداء** قبل دخول `FilmCraft` / `DaVinci Resolve` بمعدل **`24fps` أصلي** (مع حظر `CPU minterpolate` المسبّب للشبحية) ومكساج فولي `48kHz` متزامن مع ذروة الاصطدام البصري.
- **`DaVinci Resolve Free 18.5+`:** يستقبل ملف `timeline.otio` ذي المسارات الستة (`V1/V2/V3 + A1/A2/A3`) أو `davinci_fcp7.xml` عبر `File > Import > Timeline`.
- **`CapCut Desktop Free`:** يستقبل `capcut_draft/draft_content.json` بالميكروثانية (فعّل خادم `capcut-drafts` وأبقِ `capcut-pro-api` معطّلاً ما لم يعمل `VectCutAPI` على المنفذ `9001`).

### ج. معالج التهيئة التفاعلي وفاحص التحديثات ولوحة مناطق الأمان (`v21.1.0`)
```bash
python scripts/post_production_engine.py setup-wizard --register-global-mcp  # تهيئة 6 محطات + ربط MCP العام + فحص حي للـ 61 أداة
python scripts/post_production_engine.py upstream-doctor                     # فحص الإصدارات ودروع الحماية الثلاثة (اختياري: --check-pypi-live)
python scripts/post_production_engine.py qa-sheet out/master.mp4 --output 06_Cache/QA_Frames/qa_safezones.png --aspect-ratio 9:16
python scripts/post_production_engine.py probe                               # الهدف: tier_3_super_studio_full (أو عمل كامل على أي جهاز CPU/GPU)
python scripts/verify_skill_references.py                                    # التحقق من الروابط والصور والخصوصية
python scripts/lint_package.py audit-collisions                              # التأكد من 0 تضارب مهارات
python scripts/lint_package.py privacy-scan                                  # التأكد من 0 تسريب خصوصية أو مسارات محلية
```

---

## 🧭 3. طريقة الاستخدام بالصور خطوة بخطوة

<div align="center">

![طريقة الاستخدام الاحترافية في 3 خطوات](assets/cineflow_how_to_use_3steps.png)

</div>

يتكيّف الاستوديو تلقائياً مع **4 مسارات إدخال رئيسية** بدون تضارب (محمية بقواعد المنطق التسع `I1..I9`):

1. **مجلد مقاطع فيديو خام (`Raw Footage Folder`):** أرفق مسار المجلد `@[path/to/raw_clips]` ➔ يفحص المقاطع **للقراءة فقط** بـ `6` إشارات فيزيائية، يقترح **`3` عوالم بصرية متباينة** + **`4` إطارات مرجعية (`Stage 3`)**، وينتظر موافقتك (`Proceed`) قبل قص إطار واحد.
2. **ملف صوتي جاهز (`Audio-to-Video`):** `python scripts/lint_package.py audio-to-video input.wav --formats 16:9 9:16` ➔ يحافظ على الصوت الأصلي **دون أي تعديل `100%`** ويصنّف العمل ضمن `7` أنماط.
3. **فكرة أو سكربت (`Idea / Script -> AI Cinema`):** `python scripts/cineflow_compiler.py --idea "..." --purpose "Commercials & TVCs" --runtime 16` ➔ يبني خطة الإنتاج السحابية عبر الثالوث الرائد.
4. **ديزاين شيت مرفق (`Case A — Custom Sheet Supremacy`):** مرّر `--custom-sheet-json` أو أرفق ملف PDF/PNG لعلامتك فيلتزم الاستوديو بنسبة **`100%`** بألوانك وخطوطك وممنوعاتك.

---

## 🎨 4. دليل الأساليب الـ 27 والعناصر الإبداعية الكاملة

<div align="center">

![خريطة القدرات والأساليب الـ 27 والعناصر الإبداعية الكاملة](assets/cineflow_27styles_and_elements_map.png)

</div>

<div align="center">

![معرض العوالم البصرية الـ 27 وأربعة اتجاهات متباينة](assets/cineflow_4worlds_style_gallery.png)

</div>

### أ. موسوعة الأساليب البصرية والمونتاجية الـ `27` رباعية الأبعاد (`5` فئات)

يُقفل كل أسلوب الأبعاد الأربعة معاً (**خامة الجرافيك وتباين `WCAG AAA >= 7:1` + حركة الفيديو ومعدل الإطارات + خطان عربيان كحد أقصى من الخزنة المدمجة + مؤثرات الفولي `peak_ms` وموسيقى `Lyria 4`**):

<details>
<summary><strong>1. الأساليب الفنية والتاريخية — Artistic & Vintage (7 أساليب)</strong></summary>

| ID | الأسلوب | خامة الجرافيك وحركة الفيديو | الخطوط العربية المدمجة | الصوت وSFX |
| :--- | :--- | :--- | :--- | :--- |
| `collage_mixed_media` | **الكولاج والميديا المختلطة** | قصاصات ورق ممزق بطبقتين + `Stop-Motion 8–12fps` | `Rakkas` + `Cairo` | تمزيق ورق، تقليب صفحات، Lo-Fi جاز |
| `retro` | **الريترو (VHS)** | ألوان السبعينيات/الثمانينيات + فلاتر `VHS / Hi8` (`!= Super 8`) | `Kufam` + `Cairo` | إدخال شريط VHS، `Tape Hiss`، Synthwave |
| `vintage` | **الفينتاج (Super 8)** | ورق متآكل + `Super 8 / 16mm` و`Film Burn` (`!= VHS`) | `Amiri` + `Markazi Text` | بروجيكتور فيلم، فينيل، بيانو كلاسيكي |
| `pop_art` | **البوب آرت** | حدود سميكة + نقاط شبكية + تقسيم قصص مصورة | `Lalezar` + `Marhey` | `Whoosh`, `Pop`, `Zap` وإيقاعات مرحة |
| `bauhaus` | **الباوهاوس** | أشكال هندسية وألوان أولية بتناغم رياضي | `Noto Kufi Arabic` + `Tajawal` | نقرات ميكانيكية نظيفة وإلكترونيك هادئ |
| `art_deco` | **الآرت ديكو** | زوايا حادة + ذهب وأسود فاخر + كشف متناظر | `El Messiri` + `Readex Pro` | رنين معدني ناعم وجاز كلاسيكي راقي |
| `surrealism` | **السريالية** | مشاهد حالمة + `Morphing` *(يتطلب الثالوث السحابي)* | `Aref Ruqaa` + `Scheherazade New` | `Ambient Pads` وصدى عميق |

</details>

<details>
<summary><strong>2. الأساليب العصرية والرقمية — Modern & Digital (7 أساليب)</strong></summary>

| ID | الأسلوب | خامة الجرافيك وحركة الفيديو | الخطوط العربية المدمجة | الصوت وSFX |
| :--- | :--- | :--- | :--- | :--- |
| `minimalism` | **المينيماليزم** | مساحات فارغة واسعة `45–65%` + انتقالات ناعمة جداً | `IBM Plex Sans Arabic` + `Tajawal` | نقرات خافتة وبيانو `Ambient` |
| `brutalism` | **البروتاليزم** | حدود سوداء ثقيلة + نصوص ضخمة + مونتاج سريع خام | `Cairo` (`Black`) + `Alexandria` | نقر ميكانيكي قاسٍ وBass قوي |
| `cyberpunk` | **السايبربانك** | ليلي مظلم + نيون حاد وهولوغرام *(الثالوث السحابي)* | `Changa` + `Kufam` | طنين كهربائي، ليزر، Dark Synthwave |
| `vaporwave` | **الفيبربانك / الفيبر ويف** | باستيل وردي/تركواز + شبكة ثلاثية الأبعاد + VHS ناعم | `Readex Pro` + `Cairo` | رنات تشغيل قديمة و`Slowed + Reverb` |
| `glitch_art` | **الجليتش** | انزياح لوني `RGB Split` وتقطعات رقمية سريعة | `Alexandria` + `Changa` | تشويش رقمي و`Audio Stutter` |
| `glassmorphism` | **الجلاسمورفيزم** | بطاقات زجاجية مصنفرة + تغبيش خلفية حقيقي | `IBM Plex Sans Arabic` + `Readex Pro` | رنين زجاجي ناعم وموسيقى هادئة |
| `neumorphism` | **النيومورفيزم** | أزرار بارزة/غائرة بظلال ناعمة ملموسة | `Almarai` + `Mada` *(بدون `Rubik`)* | نقرات مطاطية ناعمة (`Soft Pop/Click`) |

</details>

<details>
<summary><strong>3. أساليب الرسوم والأبعاد — Illustration & Dimensional (5 أساليب)</strong></summary>

| ID | الأسلوب | خامة الجرافيك وحركة الفيديو | الخطوط العربية المدمجة | الصوت وSFX |
| :--- | :--- | :--- | :--- | :--- |
| `flat_design` | **الفلات ديزاين** | رسوم `2D` مسطحة نظيفة لشرح الأفكار والبيانات | `Cairo` + `Tajawal` | `Pop`, `Swoosh`, `Ding` وUpbeat |
| `3d_and_claymorphism` | **ثلاثي الأبعاد والصلصال** | مجسمات مضاءة أو صلصال *(يتطلب الثالوث السحابي)* | `Marhey` + `Readex Pro` | `Squish`, `Bounce`, `Deep Swoosh` |
| `isometric` | **الآيزومترك** | بناء عوالم بزاوية ثابتة `30°` *(الثالوث السحابي)* | `IBM Plex Sans Arabic` + `Noto Kufi Arabic` | نقرات بناء وتركيب ميكانيكية |
| `line_art` | **الخط الواحد** | خطوط مستمرة + كشف `Trim Paths / Stroke Reveal` | `Harmattan` + `Amiri` | صوت قلم على ورق وأكوستيك هادئ |
| `pixel_art` | **البكسل آرت** | رسوم مربعات `8-Bit / 16-Bit` وإطارات متقطعة | `Vazirmatn` + `Kufam` | مؤثرات ألعاب كلاسيكية و`Chiptune` |

</details>

<details>
<summary><strong>4. الأساليب التعبيرية والحرة — Expressive & Gritty (4 أساليب)</strong></summary>

| ID | الأسلوب | خامة الجرافيك وحركة الفيديو | الخطوط العربية المدمجة | الصوت وSFX |
| :--- | :--- | :--- | :--- | :--- |
| `grunge` | **الجرانج** | خدوش وبقع خشنة + قطع حاد وإضاءة وميضية | `Lalezar` + `Changa` | ضربات ثقيلة واحتكاك معدني |
| `street_art_graffiti` | **فن الشارع والجرافيتي** | بخاخات طلاء ورسومات `Scribble` متوهجة `7Hz` | `Rakkas` + `Alexandria` | رج ورش البخاخ و`Hip-Hop / Trap` |
| `typographic` | **التايبوغرافيك** | النص بطل الشاشة بتباين `1:2.5` وكوريوكي حركي | `Alexandria` + `IBM Plex Sans Arabic` | `Fast Swooshes`, `Pops`, `Bass Drops` |
| `psychedelic` | **السايكديلك** | خطوط متموجة وتكرار مرآتي *(الثالوث السحابي)* | `Gulzar` + `Marhey` | `Phaser/Flanger` وإلكترونيك تجريبي |

</details>

<details>
<summary><strong>5. أساليب المونتاج الحصرية للفيديو — Video-Exclusive Editing Styles (4 محركات قابلة للدمج)</strong></summary>

| ID | الأسلوب المونتاجي | الفيزياء الزمنية داخل الاستوديو |
| :--- | :--- | :--- |
| `hyperlapse_timelapse` | **الهايبرلابس والتايم لابس** | تسريع الزمن مع تتبّع حركة الكاميرا و`Fast Wind Whooshes`. |
| `match_cut` | **القطع المتطابق** | ربط لقطتين بتطابق الشكل/الحركة/اللون مع `Audio Match Cut`. |
| `speed_ramping` | **تغيير السرعة المفاجئ** | منحنى سرعة `400%–800%` (`6–10f`) عبر ذروة القطع مع `Tape Stop` + `Riser` + `Bass Hit`. |
| `faceless_broll_montage` | **مونتاج اللقطات المتتابعة بلا متحدث** | تعليق صوتي رئيسي + لقطات متتابعة + كاريوكي `<= 50ms` ومؤثرات فولي لكل لقطة. |

</details>

### ب. خزنة العناصر والمحركات الجاهزة للاستدعاء الفوري

| الفئة | العدد | الوصف والملف المرجعي |
| :--- | :---: | :--- |
| **حركات النص العربي المتّصل (`Whole-Layer`)** | **`48`** | `4 × 12` (`kinetic`, `mask`, `fx`, `shape`) عبر `HarfBuzz` على لوحة خارجية بدون تقطيع حروف — [`Reference 38`](references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md). |
| **قواعد الحركة الحتمية `seek(t)`** | **`6`** | `kinetic_typography`, `bento_grid`, `paper_collage`, `documentary_map`, `glass_3d` (`5–8s` واجهات), `doodle_sketch` (`44` نقطة + `7Hz` boil). |
| **موسوعة الأدوات والقوالب** | **`400 / 300`** | `100` صندوق نصي + `100` فلتر VFX + `100` مؤثر صوتي/إيقاعي + `100` انتقالة + `300` قالب — [`Reference 25`](references/25-400-tools-encyclopedia-and-300-template-catalog.md). |
| **ستيكرات وشارات `32-bit RGBA`** | **`12`** | شارات زجاجية مصنفرة (`live_event_pill`, `speaker_tag_dual`, `stat_metric_counter`, `cta_action_pill`...) — [`Reference 23`](references/23-omni-footage-montage-stickers-rhythm-and-trinity-gap-director.md). |
| **مؤثرات الفولي اللمسية (`peak_ms`)** | **`42`** | مؤثرات بمحاذاة الذروة الفيزيائية `target_cut_s + 1f - peak_ms` — `resources/tactile_foley_42_catalog.json`. |
| **خزنة الخطوط العربية واللاتينية** | **`68` (`54 OFL`)** | `54` خطاً مفتوح المصدر (`SIL OFL 1.1`) مرفقاً داخل `resources/arabic-studio/` + `14` خطاً محلياً اختيارياً. |
| **اللهجات العربية ومكافحة الكليشيهات** | **`15` / `54`** | `15` لهجة عربية + حظر `54` عبارة كليشيه مكررة + `7` كواشف `Anti-AI-Tells`. |
| **هياكل الشعارات والأساليب الفنية السحابية** | **`17` / `18`** | `Zhang-Suen` + `Dijkstra RTL` للشعار العربي + `18` أسلوباً فنياً لـ `Nano Banana 3 2K`. |
| **أدوات مفتوحة ومخازن أصول `Uiverse`** | **`22` / `5`** | سجل `22` أداة فيديو مفتوحة المصدر + مخازن `Uiverse.io` و`5` مستودعات (محمية بجدار `I5`). |
| **موسوعة الانتقالات × 4 محاور ومهارات المونتير** | **`100 / 85`** | `100` انتقال (`8,000+` تنويعة عبر `59` `xfade` + `14` `gl-transitions` + `Remotion` + `OTIO Transition.1`) + `85` مهارة مونتير (`7` مجالات × `3` محاور) — [`Reference 40`](references/40-100-transitions-4axis-combinatorics-85-craft-skills-and-splitscreen.md). |
| **التجسيد الصوتي `Worldizing` والموتيفات والدراما والخيال الجانبي** | **`4` محركات + `Gate J`** | `FFmpeg afir` RIR (`12` فضاءً + `42` فولي فيزيائي `48kHz`)، `16` موتيفاً متجهاً (`SVG/Qalam/Lottie`)، `Kishōtenketsu` وطباق شيون، `Bisociation/PO` + `Genie 4`، وبوابة تحكيم المهرجانات **`Gate J`** — [`References 41..44`](references/44-transhuman-bisociation-genie4-choreography-and-jury-gate.md). |
| **استوديو `Blender 5.3` للـ `2.5D` والـ `3D` (`B1..B6`)** | **`6` ركائز** | `2.5D Multi-Plane Parallax` + `Cutout Puppet Rig` (`Turnaround` + `6` تعابير) + `Exploded Glass 3D Stack` + `Grease Pencil v3` + `Geometry Nodes` + `Gaussian Splats` + `VSE .otio` — [`Reference 45`](references/45-blender-5-mcp-25d-cutout-grease-pencil-and-3d-pipeline.md). |
| **مصدّرات الـ `NLE` وأدوات `Craft MCP`** | **`10` / `61`** | `6-Track .otio` (`Transition.1`), `FCP7 XML`, `FCPXML`, `EDL`, `CapCut`, `Resolve`, `AE`, `Blender 5.x`, `capcut-cli`, `antigravity_script.json` + **`61` أداة MCP**. |

---

## 🏗️ 5. معمارية المراحل الخمس وبوابة الفحص الجنائي `12/12`

<div align="center">

![معمارية الإنتاج الخماسية وبوابة الفحص الجنائي 12/12](assets/cineflow_5stage_architecture.png)

</div>

**الحراس الأربعة المضافة في `v18.8.x` (مُثبَتة عملياً بنتيجة `12/12 PASS`):**
1. **`build_frame_exact_overlay_mux_spec`:** قفل المسارين بـ `[0:v]settb=1/30,setpts=N[sp];[1:v]settb=1/30,setpts=N[ov];[sp][ov]overlay=0:0` لمنع إزاحة إطار واحد (`33.3ms`).
2. **`plan_zero_loop_broll_segment`:** حظر `-stream_loop -1` على لقطات `B-Roll` المرئية؛ تعديل `trim_start_s` أو تطبيق `setpts` ناعم تلقائياً.
3. **`audit_integer_window_boundaries_and_cutout_haze`:** فصل النوافذ على أرقام الإطارات الصحيحة ومنع `globalAlpha < 1` + زوم فوق فتحات `destination-out`.
4. **`build_safe_whisper_f32le_decode_spec`:** تفريغ `16kHz f32le` إلى `np.float32` على `faster-whisper` (`CPU int8`) لتفادي أخطاء `PyAV/CUDA`.

---

## ⚡ 6. التشغيل السريع عبر CLI وإعداد MCP (`61` أداة)

```json
{
  "mcpServers": {
    "cineflow-craft-mcp": {
      "command": "python",
      "args": ["<path-to-repo>/mcp/craft_stdio_server.py"]
    }
  }
}
```

```bash
# محرك التوجيه المعياري خماسي الطبقات (v21.1.0 — تصنيف، تهيئة 01..06، تدقيق، بروكسي -g 1، وبوابات 0..4)
python scripts/router_cli.py classify --prompt "فيلم أكشن قتال سيوف ملحمي 16:9"
python scripts/router_cli.py init --id demo_action_01 --title "Action Demo" --profile 08_action_scifi_vfx --out out/projects
python scripts/router_cli.py validate --edl out/projects/demo_action_01/01_Brief_and_Script/02_shotlist_edl.json
python scripts/router_cli.py run-gates --workspace out/projects/demo_action_01
python scripts/nle_project_exporters.py export-all out/projects/demo_action_01/01_Brief_and_Script/02_shotlist_edl.json --output out/nle_exports

# فحص الجاهزية الخماسية، جدوى اللقطة، و3 أساليب متباينة من الـ 27
python scripts/post_production_engine.py probe
python scripts/lint_package.py style-taxonomy-route --brief "Editorial cultural showcase" --genre cultural_event_coverage --recommend-top-3
python scripts/lint_package.py tactile-motion-craft --brief "Paper cutout reel" --grammar 03_paper_collage --bt709-args
python scripts/lint_package.py blender-25d-studio --mode 25d_rig --aspect-ratio 9:16

# تجميع مخطط إنتاج + تدقيق + تصدير 10 صيغ NLE
python scripts/cineflow_compiler.py --idea "إعلان عطر شرقي فاخر /dollyin /warmgold /ar 9:16" --purpose "Commercials & TVCs" --runtime 16 --output examples/generated_perfume_ad.json
python scripts/validate_package.py examples/example_03_showrunner_package.json
python scripts/nle_project_exporters.py export-all examples/example_03_showrunner_package.json --output out/nle_exports

# الفحص الكامل للمراجع، الخصوصية، التضارب، والاختبارات
python scripts/verify_skill_references.py
python scripts/lint_package.py privacy-scan
python scripts/lint_package.py audit-collisions
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 📁 7. هيكل ملفات المستودع (`v21.1.0`)

```text
cineflow-ai-studio/
├── SKILL.md                                     # الدستور الرئيسي للمهارة (v21.1.0)
├── README.md                                    # الواجهة المرئية ودليل التثبيت والـ 18 تطبيق Rust وBlender 5.3 ومحركات v21.1.0
├── CHANGELOG.md                                 # سجل تغييرات الإصدارات الكامل
├── LICENSE                                      # رخصة Apache-2.0
├── pyproject.toml                               # إعدادات المشروع الموحدة (v21.1.0)
├── requirements-high-perf.txt                   # حزمة الدقة العالية (faster-whisper, opencv-headless, arabic-reshaper, bidi, otio)
├── assets/                                      # 7 لوحات عالية الدقة + 10 معاينات حركية Animated WebP
│   ├── cineflow_hero_banner.png
│   ├── cineflow_comfyui_wan22_and_5layer_router.png
│   ├── cineflow_18rust_and_5tier_stack.png
│   ├── cineflow_how_to_use_3steps.png
│   ├── cineflow_27styles_and_elements_map.png
│   ├── cineflow_4worlds_style_gallery.png
│   ├── cineflow_5stage_architecture.png
│   └── previews/                                # 10 معاينات حركية Animated WebP (Wan 2.2، الموجّه الـ 12، الأساليب، HarfBuzz، الانتقالات، v20.0)
├── config/                                      # مصفوفة التوجيه المعزولة للـ 12 مساراً ومحدد قدرات الأدوات
├── profiles/                                    # 12 مساراً إنتاجياً معزولاً (01..12: إعلانات، منتجات، سينما، أكشن، وثائقي، ريلز...)
├── adapters/                                    # 6 محوّلات تنفيذية (Nano Banana 3، Flow Omni 1.2، Wan 2.2، Blender 5.3، Remotion/Manim، Lyria 4)
├── packs/                                       # حزم السينما والعدسات والانتقالات واللهجات القابلة للقفل والهوية البصرية
├── gates/                                       # 5 بوابات جودة متتابعة (Gate 0..4 مربوطة بـ Gate S1/M وSplit-Bus وlibass)
├── schemas/                                     # 3 عقود JSON Schema (01_project_brief، 02_shotlist_edl، 03_post_master)
├── mcp/
│   ├── project-setup.sh                         # مثبّت macOS / Linux + فحص الجاهزية الفوري
│   ├── Install-CineFlowStudio.ps1               # مثبّت Windows PowerShell + فحص ArtCraft flags.toml
│   ├── craft_stdio_server.py                    # خادم Craft MCP المدمج (61 أداة حتمية)
│   └── server.py                                # خادم FastMCP لـ Gemini Omni 1.2
├── scripts/                                     # جميع المحركات النقية (Apache-2.0, Python 3.9+ stdlib)
├── references/                                  # المراجع التدريجية 01..45 + 14 مهارة Remotion v4.0.551
├── resources/                                   # خزنة 54 خطاً مفتوحاً + السجلات المعيارية JSON Schema
├── ecosystem/                                   # 3 مهارات مدمجة (academic, audio-to-video, metaphor-reels)
├── templates/ examples/ evals/ tests/           # القوالب والأمثلة و300+ اختباراً آلياً
```

---

## 📜 8. سجل تطوّر الإصدارات (`v11.0.0 ➔ v21.1.0`) & نسب المصادر والترخيص

<details>
<summary><strong>اضغط لعرض سجل الإصدارات التفصيلي (v11.0.0 ➔ v21.1.0)</strong></summary>

- **`v21.1.0`:** إضافة **بوابة تحديد الصلاحيات ووضع القيادة الحرة/الالتزام الصارم** (`SKILL.md` القسم `1.1.3`)، و**6 مدققات أمان آلية** لأخطاء استوديو **`Blender 5.2 LTS / 5.3`** القاتلة (`B2_SHADERTORGB_IN_CYCLES`, `B4_BLENDER5_REMOVED_ZCOMBINE`, `B4_MOTION_BLUR_SHUTTER_SECONDS_BUG`, `B4_GLARE_ZERO_THRESHOLD_HAZARD`, `B4_LINEART_LEGACY_THICKNESS_SCALE`, `B7_PATH_GUIDING_ON_GPU_NOOP`)، و**المخطط السادس** لتظليل الأنمي **`shader_02_anime_npr_53_and_face_normals`** (`EEVEE 5.3 Material Lighting` + `Data Transfer Custom Normals` + تحريك `NLA` المزدوج `12fps/24fps`)، وتسجيل **`Premik/blender_rhubarb_lipsync_ng`** (`v1.8.1`, نمط `phonetic` للعربية على `48kHz WAV`)، ووصفات النمذجة الصلبة والفيزياء و`Cycles MNEE`، مع إصلاح فلتر **`FFmpeg 7/8 afir`** وحفظ الستيريو (`input_channels=2`) وحارس الحركة السريعة **`Action Translation Guard`** في `Gate M` وتجميد Craft MCP عند `61` أداة.
- **`v21.0.2`:** تحديث شامل للواجهة البصرية على GitHub (`cineflow-ai-studio` + الملف التعريفي للحساب `husainalmualif/husainalmualif`) مع لوحة معمارية مخصصة عالية الدقة لمحرك السينما المحلي **`ComfyUI Portable + Wan 2.2 I2V A14B GGUF`** والموجّه المعياري خماسي الطبقات (`assets/cineflow_comfyui_wan22_and_5layer_router.png`)، وإضافة عرضين حركيين جديدين بصيغة `Animated WebP` (`09` و`10` في الصف الأول من المعرض) مع تحديث كامل اللوحات من `v20.1.0` إلى `v21.0.2` وتحديث وصف المستودع والملف التعريفي.
- **`v21.0.1`:** تطهير كامل للمستودع والقاموس المرجعي (`ECOSYSTEM_22_TOOLS_REGISTRY` والمراجع `08` و`11` و`model-registry.md`) من كافة الأدوات المغلقة غير المستخدمة (`Cinema 4D`، `Apple Motion`، `Wondershare Filmora`، `HeyGen Avatar`، `Synthesia`، `MagicLight.AI`، `Veed.io`، و`OpusClip`) واستبدالها بالمحركات الثمانية الفعلية العاملة في الاستوديو (`Remotion v4.0.551`، `ArtCraft 18-App Suite`، `OpenTimelineIO 6-Track & DaVinci Resolve Free`، `Google AI Studio TTS`، `Lyria 4 48kHz`، `Faster-Whisper Tri-Lock`، `Acoustic Worldizing afir`، و`ComfyUI Wan 2.2 A14B`).
- **`v21.0.0`:** دمج هجين بدون فقدان لـ **محرك التوجيه المعياري خماسي الطبقات (`5-Layer Modular Router`)**: `12` مساراً إنتاجياً معزولاً (`profiles/01..12` + `config/routing_matrix.yaml`)، عزل سياق وقت التشغيل للمراجع `references/01..45`، `6` محوّلات (`adapters/01..06` محدّثة لـ `Blender 5.1+/5.3+` و`Wan 2.2` و`18-App ArtCraft`)، حزمة لهجات عربية وخليجية قابلة للقفل بدون تسريب خصوصية (`packs/dialects/natural_arabic_dialects_and_gulf.md`)، `3` عقود مخططات (`schemas/01..03` بدون `Filmora` ومربوطة بـ `scripts/nle_project_exporters.py`)، هيكل مشروع مرقّم `01..06` مع `.geminiignore` ومولّد بروكسي `720p -g 1` (`scripts/router_cli.py`)، و`5` بوابات (`gates/0..4`) مربوطة بـ `Gate S1/M` و`Split-Bus` وحارس `AR_LIBASS_DOUBLE_RESHAPE_GUARD` مع تجميد Craft MCP عند `61` أداة.
- **`v20.7.0`:** جسر `ComfyUI Portable + Wan 2.2 A14B (I2V/F2L)` مع سلسلة `3-Stage High-Motion` وحارس استمرارية الكاميرا الواحدة `F2L`، وحظر `CPU FFmpeg minterpolate`، وبوابة `Gate M` لقفل الشفاه ومنع الكلام الشبحي، ومزامنة فولي القتال `48kHz` على ذروة الاصطدام البصري وكاشف تمزّق الزوايا السوداء في `Gate S1`.
- **`v20.5.0`:** درع `.geminiignore`/`.gitignore` التلقائي لحماية نافذة السياق والأسرار داخل مجلدات المشاريع، محرك قاموس `glossary.json` (`initial_prompt`/`hotwords` لـ `faster-whisper` + استبدال إملائي حتمي مع الحفاظ على توقيت الكلمات)، حارس منع التشكيل المزدوج في ملفات `libass`/`.ass` (`AR_LIBASS_PRE_RESHAPED_PRESENTATION_FORMS` داخل `typo-lint` و`shape_arabic_zero_disconnect`)، لوحة الفحص البصري المدمجة بشبكة مناطق الأمان الشفافة `9:16/16:9` (`qa-sheet`)، واكتشاف بيئات `uv` (`v0.14.0`) و`pedalboard` (`v0.9.26`) و`ChatCut Desktop` مع التحذير من أرشفة `stable-ts`.
- **`v20.4.0`:** محوّل العتاد الشامل (`build_universal_hardware_encode_args`: `NVIDIA NVENC` ➔ `Apple VideoToolbox` ➔ `Intel QuickSync` ➔ `AMD AMF` ➔ `CPU libx264` + `detect_whisper_compute_tier`: `CUDA float16` ➔ `CPU int8`)، معالج التهيئة التفاعلي ذو المحطات الست (`setup-wizard --register-global-mcp`) مع ربط تلقائي غير متلف لـ `~/.gemini/config/mcp_config.json` وفحص حي عبر JSON-RPC للـ `61` أداة (`verify_craft_mcp_jsonrpc_handshake`)، فاحص التحديثات الخارجية (`upstream-doctor`) مع دروع الاستقرار الثلاثة، وترقية مثبّتَي `mcp/Install-CineFlowStudio.ps1` و`mcp/project-setup.sh` إلى `v20.4.0` (`18` تطبيق ArtCraft، `Blender 5.3`، `61` أداة، وتجاوز فخ `WindowsApps\python.exe`).
- **`v20.3.0`:** خط التسريع التوربيني (`4×–5×` Zero-Quality-Loss Parallel Turbo Pipeline)، قانون `Zero-Retry blob:` والتحويل التلقائي لـ `External Browser`، `h264_nvenc` (`>= 320×320`)، تقسيم `seek(t)` على `4` عمال + `blender -b`، تحميل `cublas`/`cudnn` على Windows، وبوابة `0.2s` لفحص الألفا والفراغ الأسود.
- **`v20.2.0` / `v20.1.0`:** استوديو **`Blender 5.1+/5.3+` وإضافة `Blender Lab MCP 1.0.3+` الرسمية** بـ `12` وضعاً (`2.5D` Multi-Plane + `Cutout Puppet Rig`، `6` مولّدات `bpy 5.x` إنتاجية، `5` مخططات عُقد، وحراس الأمان `B1..B7` الكاشفين لـ `4` واجهات `4.x` ملغاة مع تجميد Craft MCP عند `61` أداة).

- **`v20.0.0`:** تجميد تضخم القوائم وإضافة **4 محركات تنفيذية + بوابة `Gate J`**: (1) `acoustic_worldizing_foley_engine.py` (`FFmpeg afir` RIR لـ `12` فضاءً + `ISO 9613-1` + `ITD/ILD` + توليف فولي فيزيائي `48kHz` عبر Modal/Granular/Karplus-Strong لجميع أحداث الـ `42`)، (2) `semantic_vector_motif_engine.py` (موتيفات متجهة دلالية `SVG`/`RoughJS`/`Qalam`/Bezier Morph/`Lottie v5`)، (3) `auteur_dramaturgy_engine.py` (`Kishōtenketsu` + طباق شيون `counterpoint_exempt` + الفجوة الدرامية + `Leitmotif` المتطور + سيكولوجية العدسة)، (4) `transhuman_imagination_and_jury_engine.py` (`Koestler Bisociation` + `De Bono PO` + حظر أول 3 كليشيهات + `Genie 4 -> NB3 2K -> Omni 1.2` + بوابة تحكيم المهرجانات والقشعريرة **`Gate J >= 7.5/10`**)، مع المراجع `41..44` وأدوات Craft MCP **`#56–#60`**.

- **`v19.2.0`:** محرك الـ `100` انتقال × `4` محاور (`8,000+` تنويعة عبر `59` فلتر FFmpeg `xfade`/`maskedmerge`/`displace` و`14` شيدر `gl-transitions` و`Remotion v4` و`OTIO Transition.1` + حاكم نسبة البهارات `80%` قص نظيف وحل Handles غير المتماثل `>= 4f`)، مدقّق تقسيم الشاشة المتزامن (`0px lag` + `z_index` `evenodd`)، مدقّق الإيقاع السباعي ومساحة التنفس البصري (`<= 2.0s` سكون)، التوزيع الصوتي الفراغي الثابت الطاقة (`Constant-Power Stereo Panning` + SFX من `3` طبقات + `De-Esser` للمايكروفون فقط)، تدقيق لحامات ترقيع النطق الطيفي (`<= 1100 Hz` و`<= 3.5 dB` مع مقارنة `0.65x`)، مصفوفة مهارات المونتير المحترف الـ `85`، مصفوفة التصدير `VBR 2-Pass` و`YouTube 4K VP9/AV1` (`-use_editlist 0`)، معمارية `"Eighteen Apps. One Craft."` لـ `18` تطبيق Rust رسمي (`+TextureCraft, MaterialCraft, CADCraft, StencilCraft, Craft Anything`)، وأداة Craft MCP **`#55`** (`cineflow_100_transitions_and_85_craft_matrix`).

- **`v19.1.0`:** بناء التايم لاين من الصوت أولاً (`compile_word_anchored_edl_cuts` + `audit_word_to_clip_semantic_sync` داخل البند `#6` من بوابة `12-Point QA` + ربط الشارات ديناميكياً بـ `seg_frames_map` وإخفاء `HUD` فوق اللافتات العلوية)، إلزام فحص الإطارات بالدقة الكاملة `1080p/4K` (`15%/50%/85%` للقطات `>10s`) قبل تسمية أي عنصر في السكربت، فواصل تنفس وديان الصمت الرقمي `<= -60 dBFS` ومطابقة `active-speech RMS` للفقرات المعزولة، الماستر ثنائي المسار (`Split-Bus Mastering`: `adeclick` فقط للـ `VO` لحماية مخارج `س/ت/ص` و`13.5kHz lowpass` للخلفية فقط + نوافذ `raised-cosine` + دمج صوتي `-c:v copy` `256k` AAC)، وتكافؤ اللواصق اللهجية العربية في فحص `Post-Mix ASR`.
- **`v19.0.0`:** قاعدة المدير الفني المستقل الدائمة (`Section 1.3` + `Reference 39` + `scripts/autonomous_art_director_and_dialect_lock.py` + أداة MCP `#54`): حلقة النقد الذاتي الرباعية، قانون منع الصناديق الداكنة (`Anti-Dark-Box`)، قفل نقاء اللهجة (`16` لهجة وفصحى + إزالة كسرات الوصل الفصيحة + التدقيق الثقافي `1:1`)، تزامن الستيمز الـ `4` مع الضربات الحقيقية (`20–80ms` + `camera_cooldown_s` وحظر `mirror_x` العربي والـ `ping-pong`)، تثبيت ذروة الفعل بتمريرتين (`1fps ➔ 30fps`)، بوابة المعاينة السريعة `< 15s` ومدقّق الفلترجراف المسبق (`setsar=1`, `bt709`)، الترقيم غير المتلف `_v1/_v2`، وتطبيع هاء الوقف العربي (`ة/ه/ى`) في فحص وضوح الكلام بعد الدمج.

- **`v18.8.1`:** مثبّت `mcp/Install-CineFlowStudio.ps1` + ترقية `mcp/project-setup.sh` + مخطط `13` تطبيق Rust `ArtCraft` + خريطة `27` أسلوباً وعناصرها الكاملة على واجهة GitHub.
- **`v18.8.0`:** حراس الإنتاج الأربعة (`settb=1/30,setpts=N`، حارس `zero-loop` للـ B-Roll، تدقيق حدود الإطارات الصحيحة ومنع ضباب `destination-out`، أنبوب `16kHz f32le` لـ `faster-whisper`) + واجهة الصور التوضيحية.
- **`v18.7.0`:** عالم الورق الممزق بطبقتين + `48` حركة نص عربي متّصل عبر `HarfBuzz` + `6` قواعد حركة `seek(t)` + `Dual-Pass Post-Mix ASR QA` + أداة MCP `#53`.
- **`v18.6.0`:** موسوعة الأساليب البصرية والمونتاجية الـ `27` رباعية الأبعاد + جدار منع التضارب + أداة MCP `#52`.
- **`v18.5.1` / `v18.5.0`:** ترقية مهارات `Remotion` إلى `v4.0.551` + دليل التثبيت الخماسي و`requirements-high-perf.txt` وفاحص جاهزية المحطة (`Workstation Doctor`).
- **`v18.4.0`–`v18.0.0`:** ثبات البطاقات النصية، الأرشيف الصوتي المحمي `0o444`، `voice-patch-resync`، الاستوديو المتكامل `I1..I9`، سيادة الديزاين شيت `Case A/B`، المونتاج الخوارزمي `V1–V7`، وبوابة الفحص الـ `12` نقطة.
- **`v17.1.0`–`v11.0.0`:** عقيدة الجودة السحابية `RULE #3`، الهندسة العكسية للمراجع، هياكل الشعارات الـ `17`، الديزاين شيت الحي `v16`، القفل الثلاثي `<= 50ms`، موسوعة `400/300`، `route_19`، `8` ثيمات + `3D LUT`، `academic-project-videos` و`audio-to-video-director`.

</details>

- **مكتبة قواعد `Remotion` الرسمية ([`references/remotion_skills_official/`](references/remotion_skills_official/UPSTREAM_ATTRIBUTION.md)):** من [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion/tree/v4.0.551/packages/skills/skills) (**`v4.0.551`**).
- **الإلهامات المعمارية النظيفة (`Clean-Room Apache-2.0`):** جميع محركات `v21.1.0` مكتوبة من الصفر برخصة `Apache-2.0` مع تقدير المفاهيم المفتوحة (`MIT`) والنظريات الكلاسيكية في التجسيد الصوتي والدراما والخيال الجانبي وهندسة `2.5D/3D`.
- **الإصدارات الخارجية الموثّقة حيّاً (`2026-12-29`):** `Blender` (`v5.3`) • `Blender Lab MCP` (`v1.0.3`) • `remotion` (`v4.0.551`) • `storytold/craft-launcher` (`ArtCraft v0.21.3` — `18` تطبيق Rust رسمي) • `uv` (`v0.14.0`) • `pedalboard` (`v0.9.26`) • `ChatCut Desktop` (`chatcut_desktop` MCP) • `hyperframes` (`v0.10.72`) • `faster-whisper` (`v1.2.1`) • `OpenTimelineIO` (`v0.18.1`) • `yt-dlp` (`2026.12.12`) • `Orkas-VideoStudio` (`v2026.12.24`) • `craft-flow` (`v0.5.8`) • `openfilm` (`v0.5.8`) • `capcut-cli` (`v0.39.3`) • `antigravity-studio` (`v0.3.3`).
- **الترخيص:** مرخص بالكامل بموجب رخصة [**Apache License 2.0**](LICENSE).
