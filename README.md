<div align="center">

![CineFlow AI Studio v18.8.0](assets/cineflow_hero_banner.png)

# استوديو سينما فلو الذكي — CineFlow AI Studio 🎬 (`v18.8.0`)

[![Release](https://img.shields.io/badge/Release-v18.8.0-E63950?style=for-the-badge)](https://github.com/husainalmualif/cineflow-ai-studio/releases/tag/v18.8.0)
[![CI](https://img.shields.io/github/actions/workflow/status/husainalmualif/cineflow-ai-studio/ci.yml?branch=main&style=for-the-badge&label=CI%20Tests)](https://github.com/husainalmualif/cineflow-ai-studio/actions)
[![License](https://img.shields.io/badge/License-Apache--2.0-10B981?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.11%20%7C%203.12-3B82F6?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Craft MCP](https://img.shields.io/badge/Craft%20MCP-53%20Tools-A855F7?style=for-the-badge)](mcp/craft_stdio_server.py)
[![4D Styles](https://img.shields.io/badge/Visual%20Styles-27%20(4D%20Lock)-F59E0B?style=for-the-badge)](references/37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md)
[![Arabic Moves](https://img.shields.io/badge/Arabic%20Moves-48%20Whole--Layer-0F766E?style=for-the-badge)](references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md)

**الإصدار `18.8.0`** — المنسّق الأعلى والمستقل بالكامل لإخراج ومونتاج وهندسة صوت الفيديوهات السينمائية والإعلانية والريلز والمشاريع الأكاديمية (`9:16` / `16:9` / `4:5` / `1:1`) بدمج **الثالوث السحابي الرائد** (`Google Flow NB3 + Omni 1.2 / Veo 3.1` • `Flow Music Lyria 4 48kHz` • `Google AI Studio Gemini 3.8 TTS & QA`) مع **`27` أسلوباً بصرياً رباعي الأبعاد**، و**`48` حركة نص عربي متّصل عبر HarfBuzz**، و**`6` قواعد حركة حتمية `seek(t)`**، وقفل إطارات **`settb=1/30,setpts=N`**، ومصدّر **`10` صيغ NLE**، وبوابة الفحص الجنائي **`12/12`**.

[🚀 التثبيت السريع](#-1-التثبيت-السريع-ومتطلبات-الأداء-العالي) • [🧭 طريقة الاستخدام بالصور](#-2-طريقة-الاستخدام-بالصور-خطوة-بخطوة) • [🎨 معرض الأساليب الـ 27](#-3-معرض-العوالم-البصرية-والأساليب-الـ-27) • [🏗️ معمارية المراحل الـ 5](#-4-معمارية-المراحل-الخمس-وبوابة-الفحص-الجنائي-1212) • [⚡ أوامر CLI و MCP](#-5-التشغيل-السريع-عبر-cli-وإعداد-mcp) • [📁 هيكل المستودع](#-6-هيكل-ملفات-المستودع-v1880)

</div>

---

## ✨ أبرز ما يضيفه الإصدار `v18.8.0` (مُثبَت عملياً بنتيجة `12/12 PASS`)

| الحارس الهندسي الجديد | المشكلة التي يعالجها نهائياً | الدالة والمرجع |
| :--- | :--- | :--- |
| **1. قفل تزامن الإطارات `settb=1/30,setpts=N`** | يمنع إزاحة `+1 frame` (`33.3ms`) الناتجة عن B-frames في مسار `H.264` مقابل طبقات الشفافية `RGBA` عند حدود القطع. | `build_frame_exact_overlay_mux_spec` في [`scripts/tactile_collage_and_48moves_engine.py`](scripts/tactile_collage_and_48moves_engine.py) |
| **2. حارس اللقطات القصيرة بلا قفزة تكرار** | يحظر `-stream_loop -1` على لقطات B-Roll المرئية؛ يُعدّل نقطة البداية تلقائياً أو يطبّق `setpts` ناعم بدون قفزة للإطار `0`. | `plan_zero_loop_broll_segment` في [`scripts/tactile_collage_and_48moves_engine.py`](scripts/tactile_collage_and_48moves_engine.py) |
| **3. فصل حدود النوافذ بأرقام الإطارات الصحيحة ومنع ضباب `destination-out`** | يمنع تسرب ومضة إطار واحد بسبب تقريب الثواني العشرية، ويمنع تطبيق `globalAlpha < 1` مع زوم مباشر فوق فتحات الفيديو الحية. | `audit_integer_window_boundaries_and_cutout_haze` في [`scripts/tactile_collage_and_48moves_engine.py`](scripts/tactile_collage_and_48moves_engine.py) |
| **4. أنبوب `16kHz f32le` الآمن لـ `faster-whisper` (`CPU int8`)** | يتفادى تعارض `PyAV metadata_errors` وتعليق `CTranslate2 CUDA` على ويندوز أثناء فحص وضوح الكلام بعد الدمج `Post-Mix ASR`. | `build_safe_whisper_f32le_decode_spec` + [`references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md`](references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md) |

---

## 🚀 1. التثبيت السريع ومتطلبات الأداء العالي

> 📖 **الدليل التفصيلي الكامل لجميع أنظمة التشغيل (Windows / macOS / Linux):** راجع [`references/36-workstation-prerequisites-and-high-performance-setup.md`](references/36-workstation-prerequisites-and-high-performance-setup.md).

تعمل نواة الاستوديو (`scripts/*.py` و`mcp/craft_stdio_server.py`) بالمكتبة القياسية لبايثون (`Python 3.9+`) بلا اعتماديات إلزامية، **وللانتقال إلى مستوى الأداء الفائق الكامل (`tier_3_super_studio_full`) ثبّت الطبقات الخمس التالية:**

| الطبقة | الأدوات والحزم الموصى بها | الغرض الأساسي |
| :--- | :--- | :--- |
| **1. النواة الأساسية (إلزامي)** | `Python 3.10–3.12+` • `FFmpeg (full_build)` • `Node.js 20+ LTS` (`npm`/`npx`) • `Git` • `Google Chrome / Chromium` | الرندر الدقيق، تسريع GPU (`NVENC`/`QSV`/`AMF`/`VideoToolbox`)، تحويل `HDR10 -> Rec.709`، ورندر Canvas 2D الحتمي عبر CDP (`--force-color-profile=srgb`). |
| **2. حزمة الدقة لبايثون** | `pip install -r requirements-high-perf.txt` (`faster-whisper`, `opencv-python-headless`, `arabic-reshaper`, `python-bidi`, `opentimelineio`, `Pillow`, `scipy`, `jsonschema`) | توقيت الكلمة العربية بالمللي ثانية (`<= 50ms` Tri-Lock)، كشف الوجوه ومناطق الأمان، التشكيل العربي، والتحقق من `.otio` ذي الـ `6` مسارات. *(لا تثبّت `opencv-python` مع `opencv-python-headless` لتفادي التضارب).* |
| **3. الثالوث السحابي الرائد (`RULE #3`)** | حسابات فعّالة على [`flow.google.com`](https://flow.google.com/) (`Nano Banana 3` + `Omni 1.2`/`Veo 3.1`) + [`flowmusic.app`](https://www.flowmusic.app/) (`Lyria 4 48kHz`) + [`aistudio.google.com`](https://aistudio.google.com/) (`Gemini 3.8 Flash TTS` & QA) | إنتاج المشاهد السينمائية ثلاثية الأبعاد، الموسيقى المفصولة `4-Way Stems` بتردد `48kHz`، والتعليق الصوتي باللهجات العربية دون بدائل بدائية. |
| **4. الموشن وتطبيقات Rust المحلية** | `Remotion v4.0.551` + مجموعة `ArtCraft` (`13` تطبيق Rust عبر `craft-ai-mcp --stdio`: `PhotoCraft`, `VectorCraft`, `AniCraft`, `FigCraft`, `LightCraft`, `SoundCraft`, `PdfCraft`, `DesignCraft`, `DeckCraft`, `WordCraft`, `GridCraft`, `FilmCraft`, `EffectCraft`) | معالجة الصور والفيكتور وتحريك الـ 2D والواجهات محلياً بسرعة Rust؛ على `ArtCraft v0.21.2+` فعّل `[flags] AI-MCP = true` في `flags.toml` ثم فعّل `Settings > MCP connections`. |
| **5. برامج المونتاج المجانية (اختياري)** | `DaVinci Resolve Free 18.5+` (ملفات `6-Track .otio` و`FCP7 XML`) و/أو `CapCut Desktop Free` (`draft_content.json`) | فتح خطوط CineFlow الزمنية الجاهزة للتلوين أو التعديل اليدوي الفوري في أي وقت. |

```bash
# 1. استنساخ المستودع وتثبيت المهارة والخطوط الـ 54 مفتوحة المصدر وتسجيل MCP
git clone https://github.com/husainalmualif/cineflow-ai-studio.git
cd cineflow-ai-studio
bash mcp/project-setup.sh --global

# 2. تثبيت حزمة الدقة العالية لبايثون (داخل بيئة venv نظيفة)
pip install -r requirements-high-perf.txt
pip install -r requirements.txt

# 3. على Windows PowerShell فقط: السماح بتشغيل npm/npx مباشرة
# Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 4. فحص جاهزية محطة العمل والتأكد من صفر تضارب وصفر تسريب
python scripts/post_production_engine.py probe
python scripts/verify_skill_references.py
python scripts/lint_package.py audit-collisions
python scripts/lint_package.py privacy-scan
```

---

## 🧭 2. طريقة الاستخدام بالصور خطوة بخطوة

<div align="center">

![طريقة الاستخدام الاحترافية في 3 خطوات](assets/cineflow_how_to_use_3steps.png)

</div>

يتكيّف الاستوديو تلقائياً مع **4 مسارات إدخال رئيسية** بدون تضارب (محمية بقواعد المنطق التسع `I1..I9`):

### المسار 1 — مجلد مقاطع فيديو خام (`Raw Footage Folder`)
أرفق مسار مجلد المقاطع مباشرة في محادثتك مع الوكيل (مثلاً `@[path/to/raw_clips]`):
1. يفحص الوكيل المقاطع خاماً (**للقراءة فقط — لا يعدّل ملفاتك الأصلية أبداً**) ويحلّل `6` إشارات فيزيائية (الإضاءة، الحركة، الحدة، `HDR10`، وجود الوجوه، والصوت الواقعي).
2. يقترح **`3` اتجاهات بصرية متباينة** من موسوعة الـ `27` أسلوباً، ويرسم **`4` إطارات مرجعية حقيقية (`Stage 3`)** ويتوقف لطلب موافقتك (`Proceed`) قبل قص إطار واحد.
3. بعد موافقتك، يُنجز التعليق الصوتي (`0.65x` Phoneme Audit)، ومكساج `Lyria 4` (`-14 LUFS`)، والكاريوكي المتزامن (`<= 50ms`)، ويسلّمك `reels_final.mp4` + `draft_preview.mp4` + `10` صيغ NLE.

### المسار 2 — تحويل ملف صوتي جاهز إلى فيديو (`Audio-to-Video`)
```bash
python scripts/lint_package.py audio-study out/input_audio.wav --out out/audio_study.json
python scripts/lint_package.py audio-to-video out/input_audio.wav --formats 16:9 9:16 --out-dir out/a2v_render
```
يحافظ على ملف الصوت الأصلي **غير معدّل بنسبة `100%`**، ويصنّف العمل تلقائياً ضمن `7` أنماط، ويبني مونتاجاً بصرياً متزامناً مع الجمل اللحنية ونبضات الإيقاع.

### المسار 3 — من فكرة أو سكربت إلى إنتاج سحابي كامل (`Idea / Script to AI Cinema`)
```bash
python scripts/cineflow_compiler.py \
  --idea "إعلان عطر شرقي فاخر في صحراء ذهبية وقت الغروب /dollyin /warmgold /ar 9:16" \
  --purpose "Commercials & TVCs" \
  --format "Live-Action" \
  --style-variant "Commercial Promo" \
  --dialogue "عبيرٌ يَروي حِكايةَ الفَخامةِ الأصيلةِ في كُلِّ لَحظة." \
  --runtime 16 \
  --output examples/generated_perfume_ad.json
```

### المسار 4 — الالتزام الصارم بديزاين شيت مرفق (`Case A — Custom Sheet Supremacy`)
أرفق ملف الديزاين شيت الخاص بعلامتك (`PDF / PNG / JSON`) أو مرّره عبر `--custom-sheet-json` فيلتزم الاستوديو بنسبة **`100%`** بألوانك وخطوطك وممنوعاتك دون أي تسرب للثيم الافتراضي.

---

## 🎨 3. معرض العوالم البصرية والأساليب الـ 27

<div align="center">

![معرض العوالم البصرية الـ 27 وأربعة اتجاهات متباينة](assets/cineflow_4worlds_style_gallery.png)

</div>

لكسر رتابة التصاميم الداكنة المتكررة، يوفر الاستوديو **موسوعة من `27` أسلوباً رباعي الأبعاد** ([`references/37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md`](references/37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md)) + **عالم الكولاج الورقي الحقيقي و`48` حركة عربية متّصلة و`6` قواعد حركة `seek(t)`** ([`references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md`](references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md)):
- **قفل الأبعاد الأربعة (`4D Lock`):** خامة الجرافيك (`WCAG AAA >= 7:1`) + إيقاع الحركة ومعدل الإطارات + خطان عربيان كحد أقصى من الخزنة المدمجة (`54` خط `SIL OFL 1.1`) + مؤثرات فولي `peak_ms` ونوع موسيقى `Lyria 4`.
- **حماية الهوية الدينية والأكاديمية (`I5 Firewall`):** تمنع تلقائياً المؤثرات الصاخبة أو الرسوم الكرتونية أو بطاقات الأسعار في المحتوى الديني والأكاديمي والوثائقي، وتفصل بصرامة بين `Super 8/16mm` و`VHS/Hi8`.

---

## 🏗️ 4. معمارية المراحل الخمس وبوابة الفحص الجنائي `12/12`

<div align="center">

![معمارية الإنتاج الخماسية وبوابة الفحص الجنائي 12/12](assets/cineflow_5stage_architecture.png)

</div>

لا يُعتمد أي فيديو نهائي قبل اجتياز **كافة البوابات الجنائية**:
1. **حماية الأرشيف الأصلي:** نسخ التعليق الصوتي الخام فوراً إلى `00_Source_Archive/vo_main_raw.wav` بصلاحية قراءة فقط (`0o444`) وبصمة `SHA-256`.
2. **مجهر الفونيمات `0.65x` (`atempo=0.65`):** الاستماع الكامل لكل جملة عربية للتحقق من الحركات الأولى، الشدّة، المخارج (`[g]/[q]/[k]`)، تليين الوقف، وصفر مقاطع مبتورة.
3. **فحص وضوح الكلام بعد الدمج (`Dual-Pass Post-Mix ASR`):** مقارنة النص الخام مع تفريغ الفيديو النهائي الممزوج (`ratio >= 0.60`, `0` نوافذ مطموسة بالموسيقى أو المؤثرات).
4. **بوابة الـ `12` نقطة الجنائية:** صفر إطارات يتيمة (`< 4f`)، صفر ومضات إطار واحد، تزامن إطارات `settb=1/30,setpts=N`، وسوم `bt709` الصريحة، `-14.0 LUFS` / `<= -1.0 dBTP`، وصفر عينات `PCM Clipping`.

---

## ⚡ 5. التشغيل السريع عبر CLI وإعداد خادم MCP (`53` أداة)

### ربط خادم `cineflow-craft-mcp` (Antigravity / Claude / Cursor)
يعمل [`mcp/craft_stdio_server.py`](mcp/craft_stdio_server.py) بالمكتبة القياسية لبايثون فقط (`0` اعتماديات خارجية) ويوفر **`53` أداة حتمية**:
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

### أبرز أوامر سطر الأوامر (`Quickstart CLI`)
```bash
# 1. فحص جاهزية محطة العمل + بوابة جدوى اللقطة (GATE 1B) + شبكة الإيقاع
python scripts/post_production_engine.py probe
python scripts/lint_package.py shot-feasibility --duration 8 --mode frames --dialogue "افصل المفتاح الرئيسي وثبت الغطاء المعدني بهدوء" --actions "turns off flame" "grips and places metal lid"
python scripts/beat_grid.py --bpm 120 --time-signature 4/4 --fps 30 --duration 15 --pattern build_up

# 2. اختيار 3 أساليب متباينة (27-Style 4D) وتوجيه عالم الورق والـ 48 حركة عربية
python scripts/lint_package.py style-taxonomy-route --brief "Editorial cultural showcase reel" --genre cultural_event_coverage --recommend-top-3
python scripts/lint_package.py tactile-motion-craft --brief "Paper cutout showcase" --grammar 03_paper_collage --bt709-args

# 3. تجميع مخطط إنتاج وتدقيقه وحساب الأرصدة وتصدير 10 صيغ NLE
python scripts/validate_package.py examples/example_03_showrunner_package.json
python scripts/estimate_cost.py examples/example_03_showrunner_package.json 10 1
python scripts/make_srt.py examples/example_03_showrunner_package.json examples/out_subtitles.srt
python scripts/lint_package.py check examples/example_03_showrunner_package.json
python scripts/nle_project_exporters.py export-all examples/example_03_showrunner_package.json --output out/nle_exports

# 4. التوجيه عبر الثالوث السحابي (Google Flow / Lyria 4 / AI Studio) ومجلس الحرفة
python scripts/lint_package.py google-flow-plan "FPV camera soaring through ancient sandstone arches into an illuminated modern skyline" --mode flow-text-to-video --model omni-flash --aspect-ratio 9:16 --duration 5
python scripts/lint_package.py flowmusic-prompt "موسيقى إعلانية فاخرة لعطر عربي" --mode instrumental_bed --bpm 120 --duration 30
python scripts/lint_package.py aistudio-plan tts_single "عَبيرٌ يَروي حِكايةَ الفَخامَة الأصيلَهْ." --dialect "Gulf Arabic"
python scripts/lint_package.py plan-beat-edl --bpm 120 --duration 24 --finish-style white_flash_montage
python scripts/lint_package.py font-pairing "ريل تراثي عربي عن العمارة الأصيلة"
python scripts/lint_package.py route-ecosystem "ريل 9:16 إيقاعي مع موسيقى أصلية وتعليق صوتي"

# 5. التحقق الكامل من المراجع والاختبارات والخصوصية قبل أي إصدار
python scripts/verify_skill_references.py
python scripts/lint_package.py privacy-scan
python scripts/lint_package.py audit-collisions
python -m unittest discover -s tests -p "test_*.py" -v
python -m unittest discover -s ecosystem/audio-to-video-director/tests -p "test_*.py" -v
```

---

## 📁 6. هيكل ملفات المستودع (`v18.8.0`)

```text
cineflow-ai-studio/
├── SKILL.md                                     # الدستور الرئيسي للمهارة (name: cineflow-ai-studio — v18.8.0)
├── README.md                                    # الواجهة المرئية ودليل الاستخدام والتثبيت الشامل
├── CHANGELOG.md                                 # سجل تغييرات الإصدارات الكامل
├── LICENSE                                      # رخصة Apache-2.0
├── pyproject.toml                               # إعدادات المشروع الموحدة (v18.8.0 + optional-dependencies)
├── requirements-high-perf.txt                   # حزمة الدقة العالية (faster-whisper, opencv-headless, arabic-reshaper, bidi, otio)
├── assets/                                      # الصور التوضيحية ومعرض العوالم البصرية ومعمارية المراحل الـ 5
│   ├── cineflow_hero_banner.png
│   ├── cineflow_how_to_use_3steps.png
│   ├── cineflow_4worlds_style_gallery.png
│   └── cineflow_5stage_architecture.png
├── templates/
│   ├── package.template.json                    # قالب حزمة الإنتاج القياسي (06_package.json)
│   └── flow_agent_project_init.template.json    # قالب تهيئة وكيل Google Flow بصيغة JSON
├── ecosystem/
│   ├── academic-project-videos/                 # مهارة فيديوهات المشاريع المدرسية والجامعية والأبحاث (16:9 و 9:16 — v1.1.0)
│   ├── audio-to-video-director/                 # مهارة تحويل الملفات الصوتية إلى فيديو بتحليل DSP وتصنيف 7 أنماط (v2.1.0)
│   └── psychological-metaphor-reels/            # مهارة ريلات الاستعارات الـ 9 الآمنة (v2.2.0)
├── mcp/
│   ├── server.py                                # خادم FastMCP بـ 8 أدوات لتوليد وتعديل الفيديو عبر Gemini Omni 1.2
│   ├── craft_stdio_server.py                    # خادم Craft MCP المدمج (53 أداة حتمية بدون اعتماديات خارجية)
│   ├── requirements.txt                         # متطلبات خادم FastMCP
│   └── project-setup.sh                         # سكربت تثبيت المهارة والـ 54 خطاً مفتوحاً ومهارات النظام البيئي وتسجيل الخادم
├── scripts/
│   ├── studio_config.py                         # المصدر الموحد للثوابت وسجل النماذج والـ 20 مساراً وخريطة الإضافات (v18.8.0)
│   ├── tactile_collage_and_48moves_engine.py    # عالم الورق الممزق، 48 حركة عربية، 6 قواعد seek(t)، قفل setpts=N وحارس B-Roll
│   ├── visual_styles_27_director.py             # موجّه موسوعة الأساليب الـ 27 رباعية الأبعاد واقتراح 3 اتجاهات متباينة ومنع التضارب
│   ├── typography_engine.py                     # مدقق التايبوغرافي العربي (12 قاعدة)، الـ 50 مدرسة تصميم، والمخرج المعرفي وفاحص الخصوصية
│   ├── sync_ecosystem_skills.py                 # مزامن مهارات النظام البيئي، نواة الاستوديو، والـ 54 خطاً مفتوح المصدر (SIL OFL 1.1)
│   ├── post_production_engine.py                # محرك ما بعد الإنتاج، فاحص الجاهزية الخماسي (Workstation Doctor)، قص الصمت الآمن، وSFX 48kHz
│   ├── audio_caption_sync_engine.py             # محرك القفل الثلاثي (<= 50ms)، ثبات البطاقات، voice-patch-resync و6-Track OTIO ripple
│   ├── assets_index_and_creative_vault_engine.py # الاستوديو المتكامل متعدد الطبقات (I1..I9)، أرشيف 00_Source_Archive المحمي، ومخازن Uiverse النظيفة
│   ├── video_design_sheet_engine.py             # سيادة الديزاين شيت المخصص وبوابة الاعتماد للمرحلة الثالثة (4 Style Frames)
│   ├── algorithmic_montage_and_eyetrace_engine.py # نظرية ميرش وآيزنشتاين وحساب الإطارات بلا انحراف وتتبع العين المكاني
│   ├── collage_25d_aesthetics_and_12point_qa_engine.py # الكولاج متعدد الطبقات (V1–V7)، الجماليات الصارمة، وبوابة الفحص الـ 12 نقطة
│   ├── open_source_video_tools_hub.py           # موجّه الـ 22 أداة مفتوحة المصدر + مجموعة ArtCraft بلغة Rust (13 تطبيقاً)
│   ├── nle_project_exporters.py                 # مصدّر التايم لاين لـ 10 صيغ (6-Track OTIO, FCP7 XML, FCPXML, EDL, CapCut, Resolve, AE, Blender)
│   ├── standalone_craft_engines.py              # محركات Beat-EDL وخفض الموسيقى الاستباقي وفحص الكابشن و22 خطافاً ومجلس الحرفة
│   ├── ecosystem_audio_hub.py                   # محرك Flow Music (Lyria 4 48kHz) وGoogle AI Studio وتنسيق الإضافات بلا تضارب
│   ├── arabic_helpers.py                        # اللهجات الـ 15، الكشيدة خلف الرأس (headGap)، ترقيع الرقعة (ZWJ)، عزل BiDi وباني أوامر Omni 1.2
│   ├── verify_skill_references.py               # مدقق الروابط والصور والمراجع والخصوصية وتطابق الإصدارات للـ CI
│   ├── sync_remotion_skills.py                  # أداة تحديث ومزامنة 14 مهارة Remotion الرسمية (v4.0.551)
│   └── lint_package.py                          # واجهة سطر الأوامر الموحدة لجميع محركات الاستوديو
├── references/
│   ├── 38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md # عالم الورق، 48 حركة، 6 قواعد، قفل setpts=N وPost-Mix ASR
│   ├── 37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md # موسوعة الأساليب الـ 27 رباعية الأبعاد والوصفات الهجينة
│   ├── 36-workstation-prerequisites-and-high-performance-setup.md # دليل متطلبات الأداء العالي (5 طبقات + 13 تطبيق Rust + DaVinci/CapCut)
│   ├── 35-adaptive-multimodal-standby-studio-6track-otio-uiverse-and-pro-editor-dna.md # دليل I1..I9 و6-Track OTIO ومخازن Uiverse
│   ├── 34-custom-design-sheet-supremacy-and-approval-gate.md # دليل سيادة الديزاين شيت المخصص وبوابة المرحلة الثالثة
│   ├── 33-algorithmic-montage-collage-25d-eyetrace-and-forensic-12point-qa.md # دليل المونتاج الخوارزمي والكولاج V1–V7 وبوابة الـ 12 نقطة
│   ├── 01-team-and-roles.md .. 32-rtl-motion-grammar-12-choreographies-22-templates-and-42-peak-foley.md
│   └── remotion_skills_official/                # مكتبة 14 مهارة Remotion v4.0.551 المرجعية الرسمية (مع UPSTREAM_ATTRIBUTION.md)
├── resources/
│   ├── arabic-studio/                           # 54 خطاً عربياً ولاتينياً مفتوح المصدر (SIL OFL 1.1) + font_registry.json (68 مدخلاً) + fonts.css
│   └── *.json & evals/ & examples/              # مخططات JSON Schema وسجل 48 حركة و27 أسلوباً و22 أداة + 13 تطبيق ArtCraft
└── tests/
    ├── test_cineflow_compiler.py .. test_v18_5_prerequisites_and_workstation_probe.py
    ├── test_visual_styles_27_taxonomy.py        # اختبارات الأساليب الـ 27 رباعية الأبعاد وجدار منع التضارب وأداة MCP #52
    └── test_tactile_collage_and_48moves.py      # اختبارات عالم الورق والـ 48 حركة وقفل setpts=N وحارس B-Roll وPost-Mix ASR وأداة MCP #53
```

---

## 📜 7. سجل تطوّر الإصدارات التفصيلي (`v11.0.0 ➔ v18.8.0`)

<details>
<summary><strong>اضغط لعرض التفاصيل الهندسية الكاملة لجميع الإصدارات من v11.0.0 حتى v18.8.0</strong></summary>

<br/>

- **الإصدار `18.8.0`:** يضيف حراس الإنتاج الحقيقي الأربعة (`settb=1/30,setpts=N`، حارس اللقطات القصيرة `plan_zero_loop_broll_segment`، تدقيق حدود الإطارات الصحيحة ومنع ضباب `destination-out`، وأنبوب `16kHz f32le` لـ `faster-whisper` `CPU int8`) + `4` صور توضيحية مرئية في `assets/` + توسيع `verify_skill_references.py` لتدقيق `assets/`.
- **الإصدار `18.7.0`:** يضيف عالم الكولاج الورقي بطبقتين (`3-octave value noise` + `420` ليفة + طوابع مثقبة `destination-out` + شمس بـ `40` شرطة)، و`48` حركة نص عربي متّصل عبر HarfBuzz، و`6` قواعد حركة حتمية `seek(t)`، و`Dual-Pass Post-Mix ASR Intelligibility QA` في الفحص `#8`، وأمر `tactile-motion-craft` وأداة MCP `#53`.
- **الإصدار `18.6.0`:** يضيف موسوعة الأساليب البصرية والمونتاجية الـ `27` رباعية الأبعاد (`23` أسلوباً بصرياً + `4` محركات مونتاج فيديو)، واقتراح `3` اتجاهات متباينة تلقائياً، وجدار منع التضارب، وأمر `style-taxonomy-route` وأداة MCP `#52`.
- **الإصدار `18.5.1`:** ترقية حزمة مهارات `Remotion` المرفقة إلى `v4.0.551` (`14` مهارة رسمية) وتثبيت لقطة تحقق حيّة لـ `11` أداة مفتوحة المصدر في `resources/open_source_21_tools_registry.json`.
- **الإصدار `18.5.0`:** دليل التثبيت للأداء العالي (`5-Tier`) و`requirements-high-perf.txt` وفاحص جاهزية محطة العمل الذكي (`probe_high_performance_workstation`) وتكامل `ArtCraft` (`13` تطبيق Rust) و`DaVinci Resolve Free` و`CapCut`.
- **الإصدار `18.4.0`:** بوابة ثبات البطاقات النصية وبؤرة التركيز الواحدة (`audit_cue_visual_stability_and_single_focus`) وامتصاص الجزيرات الانفجارية (`< 165ms`) وحارس تماسك حروف الجر العربية.
- **الإصدار `18.3.0`:** أرشيف الصوت الأصلي المحمي (`00_Source_Archive/vo_main_raw.wav` `0o444` + `SHA-256`)، وقص الصمت غير المدمّر، ومحرك `voice-patch-resync` بمزامنة `6-Track .otio`، وقياس ذروة المؤثرات `peak_ms`، وكاشف قطوع غير نقطة الصفر.
- **الإصدار `18.2.0`:** الاستوديو المتكامل متعدد الطبقات في وضعية الاستعداد (`I1..I9` — `384` حالة بلا تضارب)، وتصدير `6-Track OTIO` لـ DaVinci Resolve، وجدار حماية `Uiverse.io` ومخازن المونتيرين العرب النظيفة.
- **الإصدار `18.1.0`:** سيادة الديزاين شيت المخصص (`Case A`) وبوابة الاعتماد الإلزامية (`Case B` — `AWAITING_USER_APPROVAL`) قبل قص المرحلة الرابعة.
- **الإصدار `18.0.0`:** نظرية ميرش وآيزنشتاين الخمس، معادلة الإيقاع خالية الانحراف، تتبع العين المكاني، الكولاج `V1–V7`، الفصل الصارم `Super 8 != VHS`، وبوابة الفحص الجنائي الـ `12` نقطة الواعية بالقطعات.
- **الإصدار `17.1.0`:** ترسيخ عقيدة الجودة السحابية الاحترافية أولاً (`RULE #3: Flagship Creative Quality First`) عبر المهارة الأم ومهارات النظام البيئي الثلاث.
- **الإصدار `17.0.0`:** الهندسة العكسية للمراجع وتعلّم بصمة المونتير (`style_bible.json`), هياكل الشعارات الـ `17`، الأساليب الفنية الـ `18`، السرد البشري وكاشف بصمات AI، وقواعد الحركة العربية والـ `42` فولي لمسي.
- **الإصدار `16.0.0`:** محرك الديزاين شيت الحي (`design_sheet.json` + `4` Style Frames + `design_sheet_board.html`) وبوابة الإنتاج الخماسية وتوازن `60-30-10` و`WCAG AAA >= 7:1`.
- **الإصدار `15.1.0`:** محرك القفل الثلاثي الإجباري بين الصوت والنص والصورة (`<= 50ms` Tri-Lock + Karaoke Word Pop).
- **الإصدار `15.0.0`:** علم التايبوجرافي الحركي (`No Center-Slab Law`)، طاقة اللهجات الـ `15`، حصاد الصوت الواقعي `Nat-Sound Pop`، الترسانة المفتوحة (`22` أداة)، ومصدّر الـ `10` صيغ NLE.
- **الإصدار `14.0.0`:** موسوعة الـ `400` أداة ومنظومة الـ `300` قالب ([`references/25-400-tools-encyclopedia-and-300-template-catalog.md`](references/25-400-tools-encyclopedia-and-300-template-catalog.md)).
- **الإصدار `13.0.0`:** المخرج الشامل متعدد المدخلات (`route_19_omni_footage_montage`) بفرز `6` إشارات فيزيائية و`12` ستيكر `32-bit RGBA` وبنك `30` SFX.
- **الإصدار `12.0.0`:** الإخراج الفني الشامل (`8` ثيمات + `3D .cube LUT` + انتقالات بلا شرائح + تايبوجرافي `32-bit RGBA` + صوت مكاني `48kHz`).
- **الإصدار `11.0.0`:** مدقق التايبوغرافي العربي (`12` قاعدة)، `50` مدرسة تصميم، المشاريع الأكاديمية (`academic-project-videos`)، مخرج الصوت إلى فيديو (`audio-to-video-director`)، `Google Flow v3.9.0`، و`Lyria 4 48kHz`.

</details>

---

## 📜 8. نسب المصادر الخارجية والإصدارات المرجعية والترخيص (Attribution & License)

- **الدستور الكامل والمعمارية المرجعية:** راجع [`SKILL.md`](SKILL.md) ومكتبة المراجع التدريجية في `references/` (`01` حتى `38` + [`references/architecture-and-pipelines.md`](references/architecture-and-pipelines.md) + [`references/b-studio-and-video-edit-mastery.md`](references/b-studio-and-video-edit-mastery.md)).
- **مكتبة قواعد `Remotion` الرسمية ([`references/remotion_skills_official/`](references/remotion_skills_official/UPSTREAM_ATTRIBUTION.md)):** منسوخة ومحدّثة من [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion/tree/v4.0.551/packages/skills/skills) (**`v4.0.551`** — `14` مهارة رسمية تشمل `remotion-elements` و`opentimeline.md` و`markers.md` و`video-matting.md`).
- **لقطة الإصدارات الخارجية الموثّقة حيّاً (`2026-12-26` — مسجّلة في `resources/open_source_21_tools_registry.json`):** `remotion-dev/remotion` (`v4.0.551`) • `storytold/craft-launcher` (`ArtCraft` `v0.21.3` — `13` تطبيق Rust) • `heygen-com/hyperframes` (`v0.10.72`) • `SYSTRAN/faster-whisper` (`v1.2.1`) • `AcademySoftwareFoundation/OpenTimelineIO` (`v0.18.1`) • `yt-dlp/yt-dlp` (`2026.12.12`) • `Orkas-AI/Orkas-VideoStudio` (`v2026.12.24`) • `ZSeven-W/craft-flow` (`v0.5.8`) • `openfilm/openfilm` (`v0.5.8`) • `renezander030/capcut-cli` (`v0.39.3`) • `qualixar/antigravity-studio` (`v0.3.3`).
- **إلهامات المعايير الحرفية المفتوحة (`Clean-Room Apache-2.0 Synthesis`):** جميع المحركات مكتوبة بالكامل كشيفرة أصلية نظيفة (`Apache-2.0`) مع تقدير المفاهيم المجتمعية المفتوحة من `heygen-com/hyperframes` (`Apache-2.0`) و`vidmoat/skills` (`Apache-2.0 / CC-BY-4.0`) و`ZiadAbdelkarim/beat-synced-edit` (`MIT`) و`majedphotos/video-ad-editor` (`MIT`) و`Melvynx/video-agent-skills` (`MIT`) و`nexu-io/motion-anything` (`v0.1.0`, `Apache-2.0`) و`sudadom/arabic-motion-graphics-skill` (`MIT`) و`SultanAlfaifi/mashhad-video` (`v1.2.0`, `MIT`) و`Uiverse.io` (`MIT`).
- **ترخيص المستودع:** مرخص بموجب رخصة [**Apache License 2.0**](LICENSE).
