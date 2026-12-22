# Antigravity 21-Item (22-Tool) Free & Open-Source Video Editing Arsenal, MCP Bridges & 10-Format NLE Interchange Architecture (v15.0.0)

> **النطاق (Scope):** المرجع المعماري الكامل (عربي + إنجليزي) في **CineFlow AI Studio v15.0.0** لدمج وتوجيه جميع أدوات المونتاج المجانية ومفتوحة المصدر المتوافقة مع بيئة **Antigravity** — **5 فئات و22 أداة كاملة بدون أي حذف** — مع منظومة التصدير الحتمية بـ **10 صيغ قياسية** (`scripts/nle_project_exporters.py`) ومحرك التوجيه المحلي (`scripts/open_source_video_tools_hub.py`) وسجل البيانات المعتمد (`resources/open_source_21_tools_registry.json`).

---

## 1. الفلسفة المعمارية: الإنتاج المحلي المجاني أولاً (Local-First, Zero-Lock-In Architecture)

يعتمد **CineFlow AI Studio v15.0.0** مبدأً هندسياً حاسماً: **تخليص خط الإنتاج بالكامل من الاحتكار المدفوع (Vendor Lock-In)** عبر ربط الـ Blueprint الموحد (`06_package.json`) بمكتبة مفتوحة المصدر متكاملة:
1. **توجيه ذكي تلقائي (`open_source_video_tools_hub.py route`)**: يحلل أي وصف مشروع بالعربية أو الإنجليزية ويختار أنسب حزمة من الأدوات الـ 22 المجانية مع أوامر التصدير الجاهزة.
2. **معايير تبادل خطوط زمنية عالمية (10 Exporters)**: تصدير فوري ومباشر إلى `OpenTimelineIO (.otio)` و`FCP7 XML (<xmeml version="5">)` و`FCPXML v1.10` و`CapCut Draft` و`capcut-cli` و`ai-antigravity-video-skill` لفتح المشاريع مجاناً داخل **DaVinci Resolve Free** أو **CapCut Desktop Free** أو محركات الكود المحلية.
3. **التايبوجرافي والموشن البياني والدمج المحلي (`Local Programmatic Typography, Data Motion & Post-Production Compositing`)**: تنفيذ التايبوجرافي الحركي وموشن البيانات والدمج فوق لقطات حقيقية أو مولّدة بالثالوث السحابي عبر `HyperFrames` / `Remotion` / `explainer-video` / `Lemo Opuscar` / `CoAnimator`، والصوت والترجمة عبر `FFmpeg` / `faster-whisper`، وتحليل الإيقاع المرجعي عبر `yt-dlp` + `FFprobe` (مكمِّلاً للسينما السحابية وموسيقى `Lyria 4` وفق `RULE #3`).

---

## 2. الفهرس الكامل للأدوات الـ 22 المجانية ومفتوحة المصدر (5 فئات — Zero Omissions)

### الفئة 1: استوديوهات المونتاج الشاملة وحزم المهارات المتكاملة (`integrated_agent_studios` — 5 أدوات)

| # | المعرّف (`id`) | الأداة والرابط | الترخيص | محلي 100% | الجسر داخل CineFlow | الاستخدام الأمثل (AR / EN) |
|---:|---|---|---|---|---|---|
| **1** | `orkas_videostudio` | **[Orkas-VideoStudio](https://github.com/Orkas-AI/Orkas-VideoStudio)** | `open_source_free` | نعم | `nle_project_exporters.py (otio / fcpxml / antigravity-script)` | استوديو مونتاج متكامل مفتوح المصدر عبر الوكلاء لتركيب المشاهد والخط الزمني والترجمات محلياً. / Open-source agentic studio for multi-track scene assembly and local rendering. |
| **2** | `antigravity_studio_qualixar` | **[antigravity-studio (qualixar)](https://github.com/qualixar/antigravity-studio)** | `open_source_free` | هجين | `multi_agent_orchestrator.py` + `ecosystem_audio_hub.py` | منسّق إنتاج متعدد الأدوات بإشراف بشري يربط Antigravity بخدمات التوليد مع تتبع حالة وتشفير محلي وبوابات اعتماد. / Multi-tool human-in-the-loop production orchestrator with local state hashing and fail-closed gates. |
| **3** | `craft_flow` | **[craft-flow](https://github.com/ZSeven-W/craft-flow)** | `open_source_free` | هجين | `ecosystem_audio_hub.py` + `on_demand_tool_synthesizer.py` | استوديو إبداعي يجمع تحرير الطبقات والرسوم المتجهة SVG محلياً مع مسارات Google Flow وتنظيم الأصول. / Combines local SVG/layer editing with credit-aware Google Flow visual asset workflows. |
| **4** | `ai_antigravity_video_skill` | **[ai-antigravity-video-skill](https://github.com/monu564100/ai-antigravity-video-skill)** | `open_source_free` | نعم | `nle_project_exporters.py antigravity-script` -> `antigravity_script.json` | يحوّل `script.json` مباشرة إلى فيديو كامل محلياً عبر `Kokoro TTS` + `Whisper` + `SFX` + `FFmpeg` بتكلفة صفر. / End-to-end local `script.json` -> Kokoro TTS + Whisper captions + SFX + FFmpeg composer. |
| **5** | `video_use_and_video_edit_skill` | **[video-use & video-edit-skill](https://github.com/tenfoldmarc/video-edit-skill)** | `open_source_free` | نعم | `post_production_engine.py` + `footage_montage_director.py` | حزم Python + FFmpeg لمونتاج ريلز المتحدث (Talking-Head): حذف الصمت وإزالة اللقطات المعادة وترجمات 9:16 تلقائياً. / Automated Python + FFmpeg talking-head reel assembly with silence cuts and kinetic captions. |

---

### الفئة 2: محركات الرندر والموشن جرافيك بالكود 100% محلياً (`local_code_motion_engines` — 5 أدوات)

| # | المعرّف (`id`) | الأداة والرابط | الترخيص | محلي 100% | الجسر داخل CineFlow | الاستخدام الأمثل (AR / EN) |
|---:|---|---|---|---|---|---|
| **6** | `hyperframes` | **[HyperFrames](https://hyperframes.net/)** | `open_source_free` | نعم | `on_demand_tool_synthesizer.py (hyperframes_atelier_bundle)` | محرك موشن جرافيك حتمي عبر HTML/CSS/GSAP وانتقالات Shader بدقة 60fps وتصدير Alpha overlays مجاناً. / Deterministic HTML/CSS/GSAP video engine with vector-law seam validation and 60fps alpha overlays. |
| **7** | `remotion` | **[Remotion](https://www.remotion.dev/)** | `open_source_free` | نعم | `references/remotion-v4-mastery.md` + `typography_engine.py` | بناء الفيديوهات البرمجية وقوالب البيانات والترجمات العربية RTL المتحركة باستخدام React/TypeScript محلياً. / Programmatic React/TypeScript video engine for data-driven templates and word-level RTL captions. |
| **8** | `explainer_video_doorlessai` | **[explainer-video (doorlessai)](https://github.com/doorlessai/explainer-video)** | `open_source_free` | نعم | `typography_engine.py` + `art_direction_compositor.py` | إنتاج الفيديوهات الشارحة والعلمية بأسلوب Vox وKurzgesagt و3Blue1Brown عبر Three.js وCanvas بتكلفة 0$. / Zero-credit Vox/Kurzgesagt/3Blue1Brown educational explainers built locally with Three.js + Canvas. |
| **9** | `lemo_opuscar` | **[Lemo Opuscar](https://lemomo-ai.github.io/lemo-opuscar/)** | `open_source_free` | نعم | `on_demand_tool_synthesizer.py` + `nle_project_exporters.py otio` | محرك مفتوح المصدر لتأليف القصص البصرية والأنيميشن بالكود والرندر المحلي بدون اعتماد سحابي. / Open-source local-first code-driven motion storytelling and composition engine. |
| **10** | `coanimator_coa_cli` | **[CoAnimator (coa-cli)](https://coanimator.com/)** | `free_tier_available` | نعم | `on_demand_tool_synthesizer.py` + `post_production_engine.py` | استوديو تحريك عبر سطر الأوامر (`coa render`) يمكّن الوكيل من تعديل مفاتيح الحركة والخط الزمني ورندر المشهد محلياً. / CLI-driven animation studio (`coa-cli`) letting agents edit timelines and render locally. |

---

### الفئة 3: أدوات الربط وتصدير الخط الزمني لبرامج المونتاج (`timeline_bridges_and_nle_mcp` — 6 أدوات)

| # | المعرّف (`id`) | الأداة والرابط | الترخيص | محلي 100% | الجسر داخل CineFlow | الاستخدام الأمثل (AR / EN) |
|---:|---|---|---|---|---|---|
| **11** | `openfilm` | **[OpenFilm](https://github.com/openfilm/openfilm)** | `open_source_free` | نعم | `nle_project_exporters.py (otio / fcpxml / edl)` | إدارة خطوط الأفلام الزمنية المفتوحة وتبادلها بين الوكلاء وبرامج المونتاج الاحترافية بسلاسة. / Open-source filmmaking timeline pipeline bridging AI storyboards with NLE conform. |
| **12** | `chatcut` | **[ChatCut](https://chatcut.io/)** | `free_tier_available` | هجين | `nle_project_exporters.py (fcpxml / fcp7-xml / edl)` | مونتاج القص الأولي عبر المحادثة والنص (Text-Based Rough Cut) مع تصدير مباشر لـ Resolve وPremiere. / Conversational & transcript-based rough-cut editor exporting FCPXML/XML to desktop NLEs. |
| **13** | `multicam_video_preprocessing` | **[multicam-video-preprocessing](https://github.com/sylphlin/multicam-video-preprocessing)** | `open_source_free` | نعم | `nle_project_exporters.py fcp7-xml` -> `davinci_fcp7.xml` | مزامنة الكاميرات المتعددة صوتياً وتوحيد الجهورية وتصدير FCP7 XML جاهز للاستيراد في DaVinci Resolve. / Acoustic multi-camera alignment, loudness normalization, and FCP7 XML export for Resolve. |
| **14** | `capcut_cli` | **[capcut-cli](https://github.com/renezander030/capcut-cli)** | `open_source_free` | نعم | `nle_project_exporters.py capcut-cli` -> `capcut_cli_spec.json` | بناء مشاريع CapCut Desktop برمجياً من ملف توصيف JSON منظم يولّده CineFlow بسطر أمر واحد. / Programmatic CapCut Desktop project builder driven by declarative JSON specs. |
| **15** | `vectcutapi_capcut_mcp` | **[VectCutAPI / capcut-mcp](https://www.capcut.com/features/codex-cli-mcp)** | `open_source_free` | نعم | `nle_project_exporters.py (capcut / capcut-cli)` + `craft_stdio_server.py` | خادم MCP للتحكم البرمجي المباشر في مسودات CapCut وإدراج اللقطات والنصوص العربية والمؤثرات. / Direct MCP server bridge allowing coding agents to construct CapCut drafts live. |
| **16** | `premiere_pro_mcp_antigravity` | **[Premiere Pro MCP for Antigravity](https://github.com/okaybhargav/Premiere-Pro-MCP-for-Antigravity)** | `open_source_free` | نعم | `nle_project_exporters.py (fcpxml / fcp7-xml / edl)` | خادم MCP مخصص لربط Antigravity مباشرة بـ Adobe Premiere Pro لتنفيذ القص والترتيب والماركرز آلياً. / Native MCP bridge connecting Antigravity to Adobe Premiere Pro timelines and markers. |

---

### الفئة 4: برامج المونتاج المكتبية المجانية المستقبِلة للمشاريع (`free_desktop_nles` — أداتان)

| # | المعرّف (`id`) | الأداة والرابط | الترخيص | محلي 100% | الجسر داخل CineFlow | الاستخدام الأمثل (AR / EN) |
|---:|---|---|---|---|---|---|
| **17** | `davinci_resolve_free` | **[DaVinci Resolve (Free Edition)](https://www.blackmagicdesign.com/products/davinciresolve)** | `free_desktop` | نعم | `nle_project_exporters.py (otio / fcp7-xml / fcpxml / edl / resolve)` | يستقبل مشاريع `.otio` و`FCP7 XML` و`FCPXML` مجاناً لتلوين DaVinci Wide Gamut ومكساج Fairlight وتصدير 4K. / Free desktop NLE natively importing CineFlow OTIO, FCP7 XML, FCPXML, and EDL projects. |
| **18** | `capcut_desktop_free` | **[CapCut Desktop (Free Edition)](https://www.capcut.com/tools/desktop-video-editor)** | `free_desktop` | نعم | `nle_project_exporters.py (capcut / capcut-cli)` | يستقبل مسودات `draft_content.json` بالميكروثانية مع نصوص عربية RTL ومسارات ProRes 4444 للريلز مجاناً. / Free desktop NLE directly opening CineFlow microsecond `draft_content.json` projects. |

---

### الفئة 5: أدوات المعالجة الأساسية والصوت والترجمة CLI مجانية (`core_free_cli_and_standards` — 4 أدوات)

| # | المعرّف (`id`) | الأداة والرابط | الترخيص | محلي 100% | الجسر داخل CineFlow | الاستخدام الأمثل (AR / EN) |
|---:|---|---|---|---|---|---|
| **19** | `ffmpeg_ffprobe` | **[FFmpeg / FFprobe](https://ffmpeg.org/)** | `open_source_free` | نعم | `post_production_engine.py` + `art_direction_compositor.py` | المحرك المجاني الأساسي للقص والتحجيم (Scale-to-COVER) وتطبيق LUTs وموازنة الصوت (-14/-20 LUFS) وكشف القطع. / Core open-source CLI for transcoding, Scale-to-COVER, 3D LUTs, linear loudnorm, and scene detection. |
| **20** | `whisper_faster_whisper` | **[Whisper / faster-whisper](https://github.com/SYSTRAN/faster-whisper)** | `open_source_free` | نعم | `post_production_engine.py` + `make_srt.py` | تفريغ صوتي محلي سريع بتوقيت الكلمة الواحدة (Word Timestamps) للترجمة العربية وحذف اللقطات المعادة. / Fast local multilingual ASR delivering word-level timestamps for RTL captions and retake pruning. |
| **21** | `opentimelineio_otio` | **[OpenTimelineIO (otio)](https://opentimeline.io/)** | `open_source_free` | نعم | `nle_project_exporters.py otio` -> `timeline.otio` | معيار Academy Software Foundation المفتوح (`Timeline.1` JSON) لنقل الخطوط الزمنية والماركرز لـ DaVinci Resolve Free. / Open ASWF JSON timeline standard (`Timeline.1`) natively supported by DaVinci Resolve Free. |
| **22** | `yt_dlp` | **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** | `open_source_free` | نعم | `open_source_video_tools_hub.py ytdlp-plan` + `beat_grid.py` | جلب الفيديوهات المرجعية لتحليل إيقاع القطع والـ BPM وتوقيت النصوص وتحويلها لقوالب CineFlow أصلية. / Reference video fetcher feeding FFprobe + scene-cut + BPM reverse-engineering into reusable templates. |

---

## 3. مصفوفة التصدير الـ 10 الحتمية (`scripts/nle_project_exporters.py`)

يدعم محرك `scripts/nle_project_exporters.py` في **v15.0.0** التصدير النقي بمكتبة Python القياسية فقط (Pure Stdlib — صفر مكتبات خارجية) إلى **10 صيغ قياسية** دفعةً واحدة (`export-all`) أو منفردة:

| # | مفتاح `export_all` | أمر CLI (`target`) | الملف الناتج | المعيار / البنية | البرامج والأدوات المستقبِلة |
|---:|---|---|---|---|---|
| **1** | `capcut` | `capcut` | `capcut_draft/draft_content.json` + `draft_meta_info.json` | CapCut Microsecond JSON (`1s = 1,000,000 µs`, RTL Cairo, Alpha overlays) | **CapCut Desktop Free**, `VectCutAPI / capcut-mcp` |
| **2** | `fcpxml` | `fcpxml` | `premiere_fcp_resolve.fcpxml` | Apple `FCPXML v1.10` + Beat Markers + RTL Titles | **DaVinci Resolve Free**, Premiere Pro, Final Cut Pro, `OpenFilm`, `ChatCut` |
| **3** | `edl` | `edl` | `timeline.edl` | `CMX 3600 EDL` (SMPTE NDF Timecodes + Anchor Notes) | Universal NLE Conform, Resolve, Premiere, `OpenFilm` |
| **4** | `davinci_resolve` | `resolve` | `davinci_resolve_setup.py` | `DaVinciResolveScript` Python API (7-Node DWG + Beat/RTL Markers) | DaVinci Resolve (Free/Studio Python Console) |
| **5** | `after_effects` | `after-effects` | `after_effects_comp.jsx` | Adobe ExtendScript `.jsx` (`sourceRectAtTime` RTL Pills) | Adobe After Effects |
| **6** | `blender` | `blender` | `blender_camera_rig.py` | Blender 4.x/5.x `bpy` (`AgX` + `TRACK_TO` Camera Dolly) | Blender 4.x/5.x, 3D Explainer Pipelines |
| **7** | **`otio`** *(جديد v15)* | **`otio`** | **`timeline.otio`** | **OpenTimelineIO `OTIO_SCHEMA: "Timeline.1"` JSON** (`Video` + `Audio` `Track.1`, `Clip.2`, `ExternalReference.1`, `Marker.2` RTL) | **DaVinci Resolve Free**, `OpenTimelineIO`, `OpenFilm`, `Orkas-VideoStudio` |
| **8** | **`fcp7_xml`** *(جديد v15)* | **`fcp7-xml`** | **`davinci_fcp7.xml`** | **Final Cut Pro 7 XML `<xmeml version="5">`** (Video + Audio 48kHz + RTL Markers) | **DaVinci Resolve Free**, `multicam-video-preprocessing`, Premiere Pro, `ChatCut` |
| **9** | **`capcut_cli`** *(جديد v15)* | **`capcut-cli`** | **`capcut_cli_spec.json`** | **`capcut-cli` (`renezander030`) Declarative JSON** (`canvas`, `fps`, `tracks`, `clips`, `text_overlays`, `audio_tracks`) | **`capcut-cli`**, **CapCut Desktop Free**, `VectCutAPI / capcut-mcp` |
| **10** | **`antigravity_script`** *(جديد v15)* | **`antigravity-script`** | **`antigravity_script.json`** | **`ai-antigravity-video-skill` (`monu564100`) `script.json`** (`tts_engine` Kokoro, `whisper_captions`, `scenes[]` + SFX) | **`ai-antigravity-video-skill`**, `faster-whisper`, `FFmpeg`, `Orkas-VideoStudio` |

---

## 4. مسارات التوجيه العملية داخل CineFlow AI Studio v15.0.0

### المسار أ: CineFlow -> OpenTimelineIO / FCP7 XML -> DaVinci Resolve Free (تلوين ومكساج مجاني 100%)
1. صدّر الخط الزمني القياسي:
   ```bash
   python scripts/nle_project_exporters.py otio 06_package.json --output out/timeline.otio
   python scripts/nle_project_exporters.py fcp7-xml 06_package.json --output out/davinci_fcp7.xml
   ```
2. افتح **DaVinci Resolve (Free Edition)** ثم اختر: `File -> Import -> Timeline...` وحدد `out/timeline.otio` (أو `out/davinci_fcp7.xml` لمشاريع الكاميرات المتعددة القادمة من `multicam-video-preprocessing`).
3. ستظهر مسارات `V1_Video` و`A1_Voiceover` مع جميع ماركرات النصوص العربية (`YELLOW`) ونقاط الإيقاع (`CYAN`) جاهزة للتلوين ومكساج Fairlight (`-14 LUFS`).

### المسار ب: CineFlow -> CapCut Desktop Free (`draft_content.json` + `capcut-cli` + `VectCutAPI MCP`)
1. للفتح الفوري في CapCut Desktop Free:
   ```bash
   python scripts/nle_project_exporters.py capcut 06_package.json --output out/capcut_draft
   ```
2. أو للبناء الآلي عبر `capcut-cli` (`renezander030/capcut-cli`) وخوادم `VectCutAPI / capcut-mcp`:
   ```bash
   python scripts/nle_project_exporters.py capcut-cli 06_package.json --output out/capcut_cli_spec.json
   ```

### المسار ج: التايبوجرافي الحركي وموشن البيانات والواجهات بالكود (`Programmatic Motion & Compositing`)
- **مشاهد GSAP السريعة وبطاقات 60fps:** استخدم **HyperFrames** (`npx hyperframes render`) مع فحص `validate_hyperframes_vector_seams`.
- **الفيديوهات البرمجية المعتمدة على البيانات والترجمة العربية RTL:** استخدم **Remotion** (`npx remotion render`).
- **الفيديوهات التعليمية بأسلوب Vox / Kurzgesagt / 3Blue1Brown:** استخدم **explainer-video (doorlessai)** مع Three.js وCanvas، أو **Lemo Opuscar** / **CoAnimator (`coa-cli`)**.

### المسار د: التوليد والتركيب الذاتي للوكلاء (`Orkas-VideoStudio` / `ai-antigravity-video-skill` / `OpenFilm`)
1. صدّر ملف السكربت المتوافق مع `ai-antigravity-video-skill`:
   ```bash
   python scripts/nle_project_exporters.py antigravity-script 06_package.json --output out/antigravity_script.json
   ```
2. شغّل مسار `Kokoro TTS` + `faster-whisper` (`--word_timestamps True --condition_on_previous_text False`) + `SFX` + `FFmpeg` محلياً بدون أي رسوم API، أو مرّر `timeline.otio` إلى **Orkas-VideoStudio** أو **OpenFilm**.

### المسار هـ: تحليل الفيديوهات المرجعية عبر `yt-dlp` + `FFprobe` + `FFmpeg Scene Cut` + `Whisper`
لتفكيك إيقاع القطع (Cut Cadence) ومعدل الـ BPM وتوقيت الخطاف (`0–3s`) وبناء قالب CineFlow أصلي 100% دون نسخ أي مادة محمية:
```bash
python scripts/open_source_video_tools_hub.py ytdlp-plan https://example.com/watch?v=demo --out-dir out/ref_study
```
تنتج الخطة 6 خطوات حتمية وآمنة:
1. `yt-dlp --dump-single-json`: فحص البيانات الوصفية والفصول قبل التحميل.
2. `yt-dlp` (`<= 1080p MP4`): جلب نسخة دراسة مرجعية محدودة الحجم.
3. `ffprobe`: استخراج الـ FPS والأبعاد والفضاء اللوني وتردد الصوت.
4. `ffmpeg select='gt(scene,0.32)',showinfo`: استخراج توقيت كل قطعة وحساب متوسط طول اللقطة (ASL).
5. `ffmpeg 48kHz WAV` + `faster-whisper` + `scripts/beat_grid.py`: قياس سرعة الإلقاء وتزامن النبضات الموسيقية.
6. `ffmpeg tile=5x4`: توليد Contact Sheet لتحليل التكوين ومواقع Safe Zone للنصوص العربية.

---

## 5. أوامر التحقق والتوجيه السريع (CLI Quick Reference)

```bash
# 1. التحقق من اكتمال السجل (5 فئات / 22 أداة — Zero Omissions)
python scripts/open_source_video_tools_hub.py validate

# 2. توجيه مشروع عربي أو إنجليزي إلى أفضل حزمة أدوات مجانية + مصدّرات CineFlow
python scripts/open_source_video_tools_hub.py route "مونتاج ريلز متحدث مع كابشن عربي وتصدير إلى DaVinci Resolve Free و CapCut"
python scripts/open_source_video_tools_hub.py route "Vox style Three.js explainer 100% local" --local-only --limit 5

# 3. توليد خطة تحليل مرجعي آمنة عبر yt-dlp + ffprobe + scene-cut detection
python scripts/open_source_video_tools_hub.py ytdlp-plan https://example.com/watch?v=reference --out-dir out/ref_study

# 4. تصدير جميع الصيغ الـ 10 دفعةً واحدة من أي 06_package.json
python scripts/nle_project_exporters.py export-all 06_package.json --output out/nle_bundle_10
```
