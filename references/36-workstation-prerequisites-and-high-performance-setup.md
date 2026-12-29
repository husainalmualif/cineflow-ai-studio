# دليل متطلبات التشغيل والأداء العالي — Workstation Prerequisites & High-Performance Setup (`v20.7.0`)

تم تصميم **`CineFlow AI Studio v20.7.0`** بحيث يكون **مستقلاً تماماً عن نوع العتاد (`100% Hardware-Agnostic`)**؛ إذ تعمل نواته البرمجية (`scripts/*.py` و`mcp/craft_stdio_server.py`) بالمكتبة القياسية لبايثون (`Python 3.9+ stdlib`) على أي لابتوب عادي حتى بدون كرت شاشة منفصل، بينما تتصاعد السرعة تلقائياً عند توفر كرت رسومي (`NVIDIA` / `Apple Silicon` / `Intel` / `AMD`) وتُفعَّل الطبقات الخمس التالية لتحقيق الأداء الخارق الكامل (`tier_3_super_studio_full`).

---

## مصفوفة المتطلبات ذات الطبقات الخمس (5-Tier Super-Studio Stack)

| الطبقة | الأدوات المطلوبة | المستوى | الدور داخل الاستوديو |
| :--- | :--- | :--- | :--- |
| **Tier 1 — النواة الأساسية (CLI)** | `Python 3.10–3.12+`، `FFmpeg 7+/8+/9+ (full_build)`، `Node.js 20+ LTS` (`npm`/`npx`)، `Git` | **إلزامي للتشغيل المحلي** | القص الدقيق، التحويل اللوني `HDR10 -> Rec.709`، تسريع كرت الشاشة (`NVENC`/`QSV`/`AMF`/`VideoToolbox`)، وتشغيل `Remotion` و`HyperFrames`. |
| **Tier 2 — حزمة الدقة العالية (Python)** | `pip install -r requirements-high-perf.txt` (`faster-whisper`, `opencv-python-headless`, `arabic-reshaper`, `python-bidi`, `opentimelineio`, `Pillow`, `scipy`, `jsonschema`) | **موصى به بشدة (أداء عالٍ)** | استخراج توقيت الكلمة بدقة المللي ثانية (`<= 50ms` Tri-Lock)، كشف الوجوه وتدفق الحركة، تشكيل العربي، التحقق من `.otio` ذي الـ 6 مسارات، وتحليل الـ DSP. |
| **Tier 3 — الثالوث السحابي الرائد (Cloud Creative Trinity)** | `Google Flow` (`flow.google.com`)، `Flow Music` (`flowmusic.app`)، `Google AI Studio` (`aistudio.google.com`) | **أساسي للسينما والصوت (`RULE #3`)** | توليد اللوحات `Nano Banana 3` والفيديو `Omni 1.2 Flash`/`Veo 3.1` والموسيقى `Lyria 4 48kHz` والتعليق الصوتي `Gemini 3.8 Flash TTS` مع الفحص الجنائي. |
| **Tier 4 — الموشن البرمجي وتطبيقات Rust المحلية وBlender `5.3`** | `Remotion v4.0.551` + `ArtCraft Desktop Suite` (`18` تطبيق Rust رسمي — `"Eighteen Apps. One Craft."` عبر `craft-ai-mcp --stdio`) + `Blender 5.1+/5.3+` مع إضافة `Blender Lab MCP 1.0.3+` | **ترقية الاستوديو المتكامل** | تحريك النصوص التفاعلية واستيراد `.otio` في Remotion، الحرفية الدقيقة بـ 18 تطبيق Rust، والتحريك السينمائي `2.5D Multi-Plane / Cutout Rig` والـ `3D` و`Grease Pencil v3` و`Gaussian Splats` حياً داخل Blender. |
| **Tier 5 — برامج المونتاج المكتبية المجانية (NLE Receivers)** | `DaVinci Resolve Free 18.5+` و/أو `CapCut Desktop Free` | **اختياري للتسليم المفتوح** | فتح مشاريع CineFlow المصدّرة (`timeline.otio` ذو الـ `6` مسارات أو `davinci_fcp7.xml` أو `capcut_draft/draft_content.json`) للتلوين والمكساج أو التعديل اليدوي. |

---

## الخطوة 1: تثبيت النواة الأساسية (`Tier 1 — Core CLIs`)

### Windows (`PowerShell`)
```powershell
# 1. تثبيت FFmpeg (النسخة الكاملة مع libharfbuzz وzscale وNVENC/QSV/AMF) وNode.js LTS وGit وPython 3.12
winget install --id Gyan.FFmpeg -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e

# 2. تفعيل تشغيل npm وnpx مباشرة في PowerShell دون قيود التوقيع
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

> **تنبيه مهم على Windows:** إذا ظهر خطأ `Python was not found; run without arguments to install from the Microsoft Store`، عطّل اختصارات المتجر في `Settings > Apps > Advanced app settings > App execution aliases` أو استدعِ المسار المباشر للبيئة الافتراضية (`<venv>\Scripts\python.exe`).

### macOS (`Homebrew`)
```bash
brew install python@3.12 ffmpeg node git
```

### Linux (`Ubuntu / Debian`)
```bash
sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip ffmpeg nodejs npm git
```

---

## الخطوة 2: تثبيت حزمة الدقة العالية لبايثون (`Tier 2 — High-Performance Python Pack`)

أنشئ بيئة افتراضية معزولة (`venv`) داخل مشروعك ثم ثبّت الحزمة دون أي تضارب:

```bash
python3 -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
# .\.venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements-high-perf.txt
# اختياري لخادم FastMCP (mcp/server.py):
pip install -r requirements.txt
pip check
```

### لماذا كل حزمة في `requirements-high-perf.txt`؟
1. **`faster-whisper>=1.0.0`:** محرك التفريغ الصوتي المحلي عالي السرعة لاستخراج `word_timestamps` العربية بدقة المللي ثانية، مما يغذي محرك القفل الثلاثي (`<= 50ms`) تلقائياً عبر `diegetic_audio_harvester.py`.
2. **`opencv-python-headless>=4.8.0`:** كشف الوجوه وتدفق الحركة (`Optical Flow`) لمنع ملامسة النصوص للوجوه وفحص الجمود البصري، **بنسخة `headless` الخالية من تعارضات مكتبات الواجهة الرسومية Qt**.
3. **`arabic-reshaper>=3.0.0` و`python-bidi>=0.4.2`:** طبقة تشكيل وعكس ثنائي الاتجاه مساندة لمحرك `Raqm/HarfBuzz` في سكربتات الرسم السريعة.
4. **`opentimelineio>=0.16.0`:** قراءة والتحقق من صلاحية ملفات `timeline.otio` ذات المسارات الستة قبل تسليمها لـ `DaVinci Resolve` أو `Remotion`.
5. **`Pillow>=10.0.0` و`scipy>=1.11.0` و`jsonschema>=4.18.0`:** لتوليد إطارات الأسلوب (`Style Frames`) وتحليل الـ DSP الصوتي والتحقق الصارم من مخططات JSON.

> **قاعدة منع التضارب الحرجة (`Conflict Guard`):** لا تثبّت `opencv-python` مع `opencv-python-headless` في نفس البيئة الافتراضية أبداً؛ اكتفِ بـ `opencv-python-headless` فقط حتى لا تتصادم ملفات حزمة `cv2`.

---

## الخطوة 3: تجهيز الثالوث السحابي (`Tier 3 — Cloud Creative Trinity`)

للحفاظ على **القاعدة الثالثة (`RULE #3: Flagship Cloud Creative Trinity First`)** ومنع البدائل الإجرائية البدائية:
1. سجّل الدخول في متصفح العمل على المنصات الثلاث:
   - `https://flow.google.com/` (`Nano Banana 3` 2K + `Omni 1.2 Flash` / `Veo 3.1`)
   - `https://www.flowmusic.app/` (`Lyria 4 48kHz` مع تقسيم المسارات الأربعة `4-Way Stem Split`)
   - `https://aistudio.google.com/` (`Gemini 3.8 Flash TTS` + الفحص الجنائي `0.65x`)
2. اختيارياً عند استخدام خادم `mcp/server.py` عبر API: ضع مفتاحك في متغير البيئة `GEMINI_API_KEY` (لا تضع أي مفتاح API داخل الملفات المرفوعة للمستودع أبداً).

---

## الخطوة 4: ربط `Remotion v4.0.551` ومجموعة `ArtCraft` بلغة Rust (`Tier 4`)

### أ. محرك الموشن `Remotion v4.0.551`
```bash
npm install remotion@4.0.551 @remotion/cli@4.0.551 @remotion/captions@4.0.551 \
  @remotion/transitions@4.0.551 @remotion/layout-utils@4.0.551 @remotion/media@4.0.551 mediabunny
```
- لاستيراد التايم لاين من CineFlow: `npx remotion open-timeline import out/timeline.otio --dry-run`.
- للنصوص العربية داخل Chromium: حرّك على مستوى **الكلمة الكاملة (`whole-word`)** وتجنّب تقسيم الحروف بـ `U+200D` مع خطوط `Cairo` و`Amiri`.

### ب. مجموعة `ArtCraft Desktop Suite` (`18` تطبيق Rust رسمي — `"Eighteen Apps. One Craft."` عبر بوابة MCP واحدة)
1. ثبّت `ArtCraft Launcher` من `https://getartcraft.com/` ثم ثبّت التطبيقات الموصى بها حسب حاجة مشاريعك (وإذا لم يكن أي تطبيق مثبّتاً محلياً يسقط المحرك بسلاسة إلى `Clean-Room SVG / Canvas / FFmpeg Fallback`):
   - **الإبداع البصري والفيكتور والواجهات والـ 2D:** `PhotoCraft`، `VectorCraft`، `AniCraft` (تحريك 2D)، `FigCraft` (بطاقات UI)، `LightCraft` (صور RAW)، `DesignCraft`، `PdfCraft`.
   - **الخامات والملمس والهندسة والأقنعة والـ Micro-Tools (الـ 5 المضافة في `v19.2.0`):** `TextureCraft` (رسم خامات 3D)، `MaterialCraft` (خامات PBR وإلياف ورق/تحبب)، `CADCraft` (مخططات هندسية 2D/3D)، `StencilCraft` (أقنعة فيكتور لانتقالات `Track Matte`)، و`Craft Anything` (توليد أدوات دقيقة مخصصة).
   - **الصوت والمونتاج والبيانات:** `SoundCraft`، `FilmCraft`، `EffectCraft`، `DeckCraft`، `WordCraft`، `GridCraft`.
2. **تفعيل بوابة `MCP connections` في `ArtCraft Launcher v0.21.2+`:**
   أنشئ الملف `flags.toml` في مجلد إعدادات ArtCraft المحلي لنظامك:
   - Windows: `%LOCALAPPDATA%\ArtCraft\flags.toml`
   - macOS: `~/Library/Application Support/ArtCraft/flags.toml`
   - Linux: `~/.config/ArtCraft/flags.toml`
   بالمحتوى التالي بالضبط:
   ```toml
   [flags]
   AI-MCP = true
   ```
   ثم أعد تشغيل `ArtCraft Launcher` وفعّل الخيار يدوياً من:
   `Settings > MCP connections > Allow MCP connections to Craft apps`.
3. **قاعدة البوابة الواحدة (`Zero Schema Bloat`):** اربط خادم MCP واحد فقط (`craft-ai-mcp --stdio`) والذي يكشف `4` أدوات ميتا (`craft_list_apps`, `craft_find_tools`, `craft_describe_tool`, `craft_call_tool`) بدلاً من تحميل مئات الأدوات دفعة واحدة.
4. **ملاحظة التحديث بعد تثبيت تطبيقات جديدة:** يقرأ `craft-ai-mcp` ملف `apps.json` مرة واحدة عند بدء التشغيل؛ بعد تثبيت أي تطبيق جديد مثل `AniCraft` أو `FigCraft`، اضغط **Refresh / Reload** لخادم `artcraft` داخل عميل MCP لتحديث القائمة فوراً.
5. **حواجز منع التضارب مع `CineFlow`:**
   - لا توجّه توليد السينما أو الموسيقى الأصلية إلى `ArtCraft Studio` أو `LoopCraft`؛ أبقِ الثالوث السحابي (`Google Flow` + `Lyria 4`) أساسياً.
   - يمنع استخدام `FilmCraft tts.*` للتعليق العربي؛ استخدم `AI Studio Gemini 3.8 Flash TTS` مع الفحص الجنائي `0.65x`.
   - `FilmCraft` يدعم `exportOtio` فقط (بدون `importOtio`)، ويُزال عنصر `Custom_Transition` قبل تمرير مخرجه إلى `Remotion`.

### ج. محرك `Blender 5.1+/5.3+` وإضافة `Blender Lab MCP 1.0.3+` (للـ `2.5D Multi-Plane` والـ `3D` والـ `Grease Pencil v3`)
1. ثبّت **Blender `5.1+` / `5.3+`** من `https://www.blender.org/download/` ثم ثبّت الإضافة الرسمية **Blender Lab MCP (`1.0.3+`)** من `https://www.blender.org/lab/mcp-server/` عبر `Edit > Preferences > Get Extensions > ⌄ > Install from Disk...` (لا تستخدم حزم `blender-mcp` غير الرسمية على PyPI).
2. فعّل إذن الشبكة داخل Blender من `Edit > Preferences > System > Network > Allow Online Access`، ثم فعّل الإضافة وخيار **`Auto Start`** وتأكد من ظهور الحالة **`✓ Server is running`**.
3. **حواجز أمان وتوافق `Blender 5.x` (`B1..B6` — راجع [`Reference 45`](45-blender-5-mcp-25d-cutout-grease-pencil-and-3d-pipeline.md)):**
   - **ممنوع استدعاء `bpy.ops.wm.read_factory_settings()`** في جلسة MCP الحية لأن ذلك يوقف إضافة MCP فوراً؛ امسح كائنات المشهد عبر `bpy.data.objects.remove(...)` بدلاً منه.
   - استخدم المحرك الصحيح **`"BLENDER_EEVEE"`** (المبني على Vulkan في `5.3`) أو **`"CYCLES"`** — ولا تستخدم الاسم القديم الملغى `"BLENDER_EEVEE_NEXT"`.
   - اضبط إدارة الألوان على **`"Standard"`** لمشاهد `2.5D / NPR / Anime` (`SHADELESS`) للحفاظ على سطوع الرسوم دون بهتان `AgX`، واستخدم **`"AgX"`** أو **`"ACES 2.0"`** لمشاهد `3D` المضاءة.
   - لا تنفّذ `Apply Transform` (`object.transform_apply`) على كائنات **`3D Gaussian Splats`** (`.ply`/`.spz`) في `Blender 5.3`، ولا تعتمد على `Frame Duration` المعطّل في `Grease Pencil v3` (`5.2.4/5.3`).

### د. محرك الفيديو السينمائي المحلي `ComfyUI Portable + Wan 2.2 A14B` (`Fallback #1` التلقائي — `12GB+ VRAM`)
يعمل هذا المحرك كمسار بديل محلي حر (`Fallback #1`) داخل `Cinema_Action_Mode` فور حظر فلاتر `Google Flow` لأي لقطة قتال سيوف أو أكشن، أو عند طلب التوليد المحلي الحر عبر جسر بايثون مباشر (`scripts/comfyui_video_bridge.py` + `templates/wan22_i2v_f2l_api.template.json` بصفر خوادم أو أدوات MCP إضافية — مع بقاء سقف `61` أداة MCP ثابتاً):

1. **تثبيت الإضافات الثلاث باستخدام بايثون ComfyUI المدمج حصراً (`python_embeded/python.exe` — وليس بايثون النظام لحماية `PyTorch CUDA cu130`):**
   ```bash
   cd <ComfyUI_Portable>/ComfyUI/custom_nodes
   git clone https://github.com/city96/ComfyUI-GGUF.git
   git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git
   git clone https://github.com/ltdrdata/ComfyUI-Manager.git
   # ثبّت المتطلبات بـ python_embeded مع تجميد نسخة PyTorch CUDA الحالية:
   <ComfyUI_Portable>/python_embeded/python.exe -m pip install -r ComfyUI-GGUF/requirements.txt
   <ComfyUI_Portable>/python_embeded/python.exe -m pip install -r ComfyUI-VideoHelperSuite/requirements.txt
   <ComfyUI_Portable>/python_embeded/python.exe -m pip install -r ComfyUI-Manager/requirements.txt
   ```
2. **نماذج `Wan 2.2 I2V A14B` الستة (`GGUF Q4_K_M` المخصّصة لـ `12GB+ VRAM`):**
   - `ComfyUI/models/diffusion_models/`: `Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf` و`Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf`
   - `ComfyUI/models/text_encoders/`: `umt5_xxl_fp8_e4m3fn_scaled.safetensors`
   - `ComfyUI/models/vae/`: `wan_2.1_vae.safetensors`
   - `ComfyUI/models/loras/`: `wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors` و`wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors`
3. **قواعد التشغيل السينمائي الصارمة (`v20.7.0`):**
   - **سلسلة الحركة العالية ثلاثية المراحل (`--high-motion`):** Pass 1 خبير الضوضاء العالية الخام بلا LoRA (`cfg=3.5`, `0->1`) ➔ Pass 2 مع `High-LoRA 0.75` (`1->3`) ➔ Pass 3 مع `Low-LoRA 1.0` (`3->6`) و`shift=8.0` لكسر تجمّد الأطراف في لقطات القتال.
   - **حارس استمرارية الكاميرا الواحدة لـ `F2L` (`audit-f2l`):** يُقصر `WanFirstLastFrameToVideo` على حركة متصلة داخل نفس الزاوية ونفس عدد الممثلين؛ أما عند تبدّل زاوية الكاميرا أو المشهد فيرفض الحارس الدمج المشوّه ويلزمك بـ `I2V` مستقل لكل زاوية + قص نظيف (`Hard/J/L Cut`).
   - **بوابة النطق وحركة الشفاه (`Gate M`) والسرعة السينمائية (`24fps`):** حدّد `--speech-mode` (`offscreen_narrator` / `mos_silent_action` لحقن حارس الفم المغلق تلقائياً، أو `onscreen_character_dialogue` لمحركات مزامنة الشفاه الحقيقية)، وحافظ على **`24fps` أصلي** مع **حظر `FFmpeg CPU minterpolate (mci)`** المسبّب لشبحية السيوف.
   - **فحص الجاهزية المباشر:**
     ```bash
     python scripts/comfyui_video_bridge.py probe
     python scripts/comfyui_video_bridge.py audit-f2l --start-image kf_a.png --end-image kf_b.png
     ```

---

## الخطوة 5: برامج المونتاج المكتبية المجانية (`Tier 5 — Free Desktop NLEs`)

1. **`DaVinci Resolve Free 18.5+`** (`https://www.blackmagicdesign.com/products/davinciresolve`):
   - يستقبل ملف `timeline.otio` ذي المسارات الستة (`V1_Primary_Footage`, `V2_B_Roll`, `V3_Typography_and_Icons`, `A1_Voiceover`, `A2_Music_Ducked`, `A3_SFX`) عبر `File > Import > Timeline` أو ملف `davinci_fcp7.xml` للتلوين في `Color` والمكساج في `Fairlight`.
2. **`CapCut Desktop Free`** (`https://www.capcut.com/tools/desktop-video-editor`):
   - يستقبل مجلد المسودة `capcut_draft/draft_content.json` المولّد بالميكروثانية عبر `scripts/nle_project_exporters.py capcut`.
   - في إعدادات MCP، فعّل `capcut-drafts` فقط وأبقِ `capcut-pro-api` معطّلاً (`"disabled": true`) ما لم تكن تشغّل خادم `VectCutAPI` محلياً على المنفذ `9001`.

---

## الخطوة 6: التكيّف الشامل مع العتاد (`v20.7.0 Universal Hardware Auto-Scaler`)، بيئات `uv` الجانبية الاختيارية، ولوحة الفحص البصري بمناطق الأمان (`qa-sheet`)

لا يشترط **`CineFlow AI Studio v20.7.0`** بطاقة رسومية بعينها؛ إذ تفحص الدالة `build_universal_hardware_encode_args()` و`detect_whisper_compute_tier()` جهازك تلقائياً وتختار أسرع مسار مدعوم مع الحفاظ على **نفس الجودة `100%` (`BT.709`، `0.65x`، `12/12` QA، `Gate J`)**:

| نوع الجهاز / الكرت | ترميز الفيديو التلقائي (`FFmpeg BT.709`) | التفريغ الصوتي (`faster-whisper`) | ملاحظات التثبيت |
| :--- | :--- | :--- | :--- |
| **NVIDIA GPU** (`GTX 1050` ➔ `RTX 50xx`) | `h264_nvenc` (تُفحص حياً عند `320×320`) | `CUDA float16` (`< 1` ثانية) | على Windows ثبّت اختيارياً `pip install nvidia-cublas-cu12 nvidia-cudnn-cu12`. |
| **Apple Silicon Mac** (`M1`–`M4`) | `h264_videotoolbox` | `CPU int8` | يعمل فورياً بلا أي مكتبات CUDA. |
| **Intel Integrated / Arc** | `h264_qsv` (QuickSync) | `CPU int8` | يعمل تلقائياً في اللابتوبات المكتبية. |
| **AMD Radeon GPU** | `h264_amf` | `CPU int8` | تسريع عتادي فوري مع سقوط سلس لـ `libx264`. |
| **لابتوب بمعالج فقط (بدون كرت منفصل)** | `libx264` (سقوط تلقائي بلا أخطاء) | `CPU int8` | الثالوث السحابي يعمل على خوادم Google، والأدوات المحلية تسقط لـ `SVG/Canvas/FFmpeg`. |

لتقليص زمن إنتاج فيديو `< 60` ثانية من `~45` دقيقة إلى **`~7–11` دقيقة بنفس الجودة `100%`** وتفادي حظر تنزيلات `blob:` داخل المتصفح المدمج:

1. **تسريع `faster-whisper` على كرت NVIDIA CUDA (`< 1` ثانية بدل المعالج):**
   ```powershell
   pip install nvidia-cublas-cu12 nvidia-cudnn-cu12
   ```
   يقوم `post_production_engine.enable_windows_nvidia_cuda_dlls()` بتحميل مكتبات `cublas`/`cudnn` تلقائياً عند التشغيل مع سقوط سلس إلى `CPU int8` في الأجهزة غير المزودة بكرت NVIDIA.
2. **ترميز `h264_nvenc` على كرت الشاشة + تقسيم `seek(t)` على `4` عمال + `Blender 5.3 -b` المتوازي:**
   - اختبر خطة التسريع وجاهزية الكرت عبر:
     ```bash
     python scripts/post_production_engine.py turbo-plan --frames 1200 --workers 4
     ```
   - استعمل **Blender Lab MCP** الحي لمعاينة كادر واحد (`Stage 3`)، وشغّل تصيير اللقطات المتحركة في الخلفية بالتوازي عبر `blender -b scene.blend --python script.py`.
3. **قانون `Zero-Retry blob:` والتحويل التلقائي لـ `External Browser` (`flow-connector` / `gemini-api` CLI):**
   - في `Flow Music` و`AI Studio`: محاولة تنزيل واحدة فقط داخل المتصفح المدمج (`Webview`)؛ وعند انقطاع `blob:` يُفتح رابط المقطع المولَّد تلقائياً في **المتصفح الخارجي (`Chrome`)** مع التقاط تلقائي من مجلد `Downloads`.
   - لتفعيل التنزيل المباشر من `Google Flow` عبر متصفحك الخارجي: أبقِ تبويب `flow.google.com` مفتوحاً في Chrome مع امتداد `Flow Auto` (`flow-connector` MCP).
   - **مسار `gemini-api` CLI الاختياري المباشر للقرص (Windows PowerShell):**
     ```powershell
     iwr -useb https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.ps1 | iex
     ```
     يتيح توليد `gemini-3.8-flash-tts` و`lyria-4` و`gemini-nano-banana-3` و`gemini-omni-1.2-flash` مباشرة على القرص بلا متصفح عند توفر مفتاح API.

---

## الخطوة 7: معالج التهيئة التفاعلي ذو المحطات الست (`setup-wizard`) وفاحص تحديثات الأدوات (`upstream-doctor`)

يقود الوكيل أي مستخدم جديد خطوة بخطوة قبل البدء بالإنتاج عبر **معالج المحطات الست** (فحص النواة وتجاوز فخ `WindowsApps` لبايثون ➔ التكيّف مع العتاد وحزمة بايثون ➔ ربط `mcp_config.json` تلقائياً وفحص استجابة الـ `61` أداة عبر JSON-RPC حياً ➔ فحص `ArtCraft` الـ `18` و`Blender 5.3` ➔ جاهزية الثالوث السحابي والـ `NLE` ➔ **شهادة الجاهزية الخضراء**):

```bash
# 1. تشغيل معالج التهيئة التفاعلي + تسجيل cineflow-craft-mcp (& artcraft) عالمياً + فحص حي للـ 61 أداة
python scripts/post_production_engine.py setup-wizard --register-global-mcp

# 2. فحص استقرار التحديثات الخارجية (3 دروع حماية: Open Standards / Dynamic Discovery / Registry Freshness)
python scripts/post_production_engine.py upstream-doctor
# اختياري لفحص أحدث إصدارات حزم بايثون من PyPI مباشرة:
python scripts/post_production_engine.py upstream-doctor --check-pypi-live

# 3. توليد لوحة فحص بصري 3×3 بشبكة مناطق الأمان الشفافة (9:16 Reels/TikTok/Shorts أو 16:9)
python scripts/post_production_engine.py qa-sheet out/master.mp4 --output 06_Cache/QA_Frames/qa_safezones.png --aspect-ratio 9:16

# 4. فحص الجاهزية الخماسية، جسر ComfyUI Wan 2.2 المحلي، وعدم وجود تضارب أو تسريب خصوصية
python scripts/post_production_engine.py probe
python scripts/comfyui_video_bridge.py probe
python scripts/verify_skill_references.py
python scripts/lint_package.py audit-collisions
python scripts/lint_package.py privacy-scan

# 5. تشغيل حزمة الاختبارات الآلية الشاملة
python -m pytest tests -q
```

### ملاحظة متقدمة (`v20.7.0`): عزل بيئات الـ ML الاختيارية عبر `uv` وحماية نافذة السياق
- **درع `.geminiignore` و`.gitignore` + قاموس `glossary.json`:** يُولَّدان تلقائياً داخل كل مشروع جديد عبر `load_or_build_project_assets_index(..., create_dirs=True)` و`scaffold-workspace` لحجب مجلدات الفيديو الضخمة عن الوكيل وتغذية `faster-whisper` بأسماء الأعلام واللهجة (`initial_prompt`/`hotwords`).
- **حارس `libass` / `.ass`:** يمنع `typo-lint` تلقائياً تمرير حروف `Presentation Forms-B` (`arabic_reshaper`/`python-bidi`) إلى ملفات `.ass`/`.srt` لأن `libass` يشكل العربي بـ `HarfBuzz/FriBidi` تلقائياً.
- **بيئات `uv` الجانبية الاختيارية (`uv v0.14.0+`):** للمستخدمين المتقدمين الذين يحتاجون حزماً ثقيلة إضافية مثل `pedalboard` (`v0.9.26+`) أو `demucs`، اعزلها في `.venv-audio` مستقل عبر `uv` دون تلويث بيئة النواة، **وتجنّب حزمة `stable-ts` (مؤرشفة رسمياً بتاريخ `2026-05-30`) وحزمة `opencv-python` غير `headless` وخوادم MCP المكررة (`server-filesystem`/`mcp-server-sqlite`/`mcp-server-fetch`)**.
- **تطبيق `ChatCut Desktop` الاختياري:** يدعم خادم `chatcut_desktop` المحلي وتصدير `1080p` مجاني؛ نفّذ دائماً `lint_package.py audit-collisions` بعد تثبيته للتأكد من عدم تضارب مهاراته في `~/.agents/skills`.
