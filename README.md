# استوديو سينما فلو الذكي — CineFlow AI Studio 🎬 (`v9.8.0`)

**الإصدار `9.8.0` (`Flow Agent ON + @Location + Storyboard Studio + Omni Extend Routing Law, 8-Cause Empirical Flow Credit-Waste & Negative-Emitter Prompt Linter [prompt-check], >=5.0s Arabic Dialogue Tail-Cutoff Guard [shot-feasibility], Deterministic FFmpeg Cut-Seam / AI Tail-Snap / R-B Grade-Match Auditor [seam-audit], Natural-Pause Motion Takes [cut-motion-takes], Commercial TVC Fluid/Solid ASMR & MotionLock 3D White-Model Hybrid Packs [hybrid-pack], Full-Video Forensic Gate & 18-Tool MCP Server`)** — المنسّق الأعلى والمستقل بالكامل لإنتاج الفيديوهات السينمائية والإعلانية والقصيرة، مع **بوابة التنبيه المسبق الإلزامية قبل صرف أي رصيد (`GATE 1B` — `shot-feasibility` + `prompt-check`)**، وبوابة **الحكم الجنائي الكامل للفيديو والصوت والتمثيل وفواصل القطع بلا مجاملة (`forensic-verdict` + `seam-audit`)**، وتوليد القصص والأفلام المترابطة عبر **[Google Flow](https://flow.google.com/)** (`Flow Agent ON • @Location & @Character Voice Profiles • Storyboard Studio Unified Arc • Omni Extend + 3 Reference Plates • Nano Banana 3 2K/8K 0-credit Frames • Gemini Omni 1.2 Flash • 180-Degree Axis & 3-Layer Parallax • flow-connector MCP`)، وتوليد الموسيقى والمقامات الشرقية عبر **[Flow Music](https://www.flowmusic.app/)** (`Lyria • Maqam Saba/Lami/Nahawand • Gemini ProducerAI • Music Videos • .fmx VST3/AU • Vocal/Instrumental Stems`)، وتوليد التعليق الصوتي (`Gemini 3.8 Flash TTS` مع 40 وسم أداء صوتي) والفحص الجنائي الثلاثي للفيديو والصوت (`Gemini Decision 1` + `Gemini Transcribe 1` + `Gemini Robotics-ER 2`) عبر **[Google AI Studio](https://aistudio.google.com/)**، مدعوماً بمحركات بايثون مستقلة (`Apache-2.0`) وخادم MCP مدمج بلا اعتماديات خارجية ([`mcp/craft_stdio_server.py`](mcp/craft_stdio_server.py) — **18 أداة MCP**) للتكامل المباشر مع **`flow-connector`** و **CapCut MCP** (`JmsLdrn/capcut-mcp` و `Atx-Guy/capcut-mcp-server`) و **Craft CMS MCP** (`stimmtdigital/craft-mcp`)، مع خزنة **20 خطاً عربياً وعرضياً** والتفويض الاختياري بلا تضارب عبر **11 إضافة فيديو وموشن وسينما (`381` مهارة نشطة بصفر تضارب)**.

> 📖 **الدستور الكامل والمعمارية التفصيلية:** راجع [`SKILL.md`](SKILL.md) و[`references/19-empirical-prompt-linter-seam-audit-tvc-physics-and-motionlock.md`](references/19-empirical-prompt-linter-seam-audit-tvc-physics-and-motionlock.md) و[`references/18-google-flow-cinematography-physics-and-storyboard-mastery.md`](references/18-google-flow-cinematography-physics-and-storyboard-mastery.md) و[`references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md`](references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md) و[`references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md`](references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md) و[`references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md`](references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md) و[`references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md`](references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md) و[`references/13-on-demand-tool-synthesis-and-nle-automation.md`](references/13-on-demand-tool-synthesis-and-nle-automation.md) و[`references/09-google-flow-agent-scenes-and-tools-mastery.md`](references/09-google-flow-agent-scenes-and-tools-mastery.md) و[`references/10-google-flow-cli-scripting-and-automation-mastery.md`](references/10-google-flow-cli-scripting-and-automation-mastery.md) و[`references/architecture-and-pipelines.md`](references/architecture-and-pipelines.md) و[`references/b-studio-and-video-edit-mastery.md`](references/b-studio-and-video-edit-mastery.md).

---

## 1. التثبيت السريع (Installation & Setup)

```bash
# تثبيت المهارة وتسجيل خادم MCP
bash mcp/project-setup.sh --global

# تثبيت مكتبات التشغيل والاختبار الاختيارية
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

---

## 2. التشغيل البرمجي السريع عبر سطر الأوامر (Quickstart CLI)

```bash
# 1. فحص البيئة والأدوات المتاحة (Rule Zero Probe)، بوابة التنبيه المسبق (GATE 1B) وحساب شبكة النبض (120 BPM)
python scripts/post_production_engine.py probe
python scripts/lint_package.py shot-feasibility --duration 8 --mode frames --dialogue "افصل المفتاح الرئيسي وثبت الغطاء المعدني بهدوء" --actions "turns off flame" "grips and places metal lid"
python scripts/beat_grid.py --bpm 120 --time-signature 4/4 --fps 30 --duration 15 --pattern build_up

# 2. تجميع مخطط إنتاج متكامل وتدقيقه وحساب الأرصدة وتوليد ملف الترجمة (.srt)
python scripts/cineflow_compiler.py \
  --idea "إعلان عطر شرقي فاخر في صحراء ذهبية وقت الغروب /dollyin /warmgold /ar 9:16" \
  --purpose "Commercials & TVCs" \
  --format "Live-Action" \
  --style-variant "Commercial Promo" \
  --dialogue "عبيرٌ يَروي حِكايةَ الفَخامةِ الأصيلةِ في كُلِّ لَحظة." \
  --runtime 16 \
  --output examples/generated_perfume_ad.json
python scripts/validate_package.py examples/example_03_showrunner_package.json
python scripts/estimate_cost.py examples/example_03_showrunner_package.json 10 1
python scripts/make_srt.py examples/example_03_showrunner_package.json examples/out_subtitles.srt
python scripts/lint_package.py check examples/example_03_showrunner_package.json

# 3. تصدير المشاريع القابلة للتعديل لجميع برامج المونتاج (CapCut, FCPXML, EDL, Resolve, AE, Blender)
python scripts/nle_project_exporters.py export-all examples/example_03_showrunner_package.json --output out/nle_exports

# 4. توليد المقاطع والصور (flow.google.com) والموسيقى (flowmusic.app) والتعليق الصوتي (aistudio.google.com) والمحركات المستقلة (v9.3.0)
python scripts/lint_package.py google-flow-plan "FPV camera soaring through ancient sandstone arches into an illuminated modern skyline" --mode flow-text-to-video --model omni-flash --aspect-ratio 9:16 --duration 5
python scripts/lint_package.py flowmusic-prompt "موسيقى إعلانية فاخرة لعطر عربي" --mode instrumental_bed --bpm 120 --duration 30
python scripts/lint_package.py aistudio-plan tts_single "عَبيرٌ يَروي حِكايةَ الفَخامَة الأصيلَهْ." --dialect "Gulf Arabic"
python scripts/lint_package.py plan-beat-edl --bpm 120 --duration 24 --finish-style white_flash_montage
python scripts/lint_package.py ducking-envelope --music-db -6 --duck-db -12 --pause-bridge 0.85
python scripts/lint_package.py caption-audit --aspect-ratio 9:16 --font-px 68 --bottom-margin 430
python scripts/lint_package.py hooks-outliers "إنتاج الفيديو بالذكاء الاصطناعي" --proof "3.4x watch-time" --lang ar
python scripts/lint_package.py craft-council --specialist all --duration 48 --bpm 120
python scripts/lint_package.py font-pairing "ريل تراثي عربي عن الخيل والعمارة الأصيلة"
python scripts/lint_package.py depth-reel-plan --mode orbit_reel_3d --duration 30 --bpm 110 --cards 5
python scripts/lint_package.py route-ecosystem "ريل 9:16 إيقاعي مع موسيقى أصلية وتعليق صوتي"
python scripts/lint_package.py audit-collisions

# 5. صناعة أدوات المونتاج الفورية عند عدم توفر البرامج (Browser NLE Studio / FFmpeg / 48kHz SFX / Manim / HyperFrames)
python scripts/on_demand_tool_synthesizer.py synthesize browser_nle_studio --output-dir out/browser_nle --package examples/example_03_showrunner_package.json
python scripts/on_demand_tool_synthesizer.py synthesize procedural_sfx_pack --output-dir out/sfx

# 6. تشغيل فحص المراجع والاختبارات الآلية الشاملة
python scripts/verify_skill_references.py
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 3. هيكل ملفات المستودع (Repository Structure)

```text
cineflow-ai-studio/
├── SKILL.md                                     # الدستور الرئيسي للمهارة (name: cineflow-ai-studio — v9.1.0)
├── README.md                                    # المدخل السريع للتثبيت والاستخدام
├── CHANGELOG.md                                 # سجل تغييرات الإصدارات
├── LICENSE                                      # رخصة Apache-2.0
├── pyproject.toml                               # إعدادات المشروع الموحدة
├── templates/
│   ├── package.template.json                    # قالب حزمة الإنتاج القياسي (06_package.json)
│   └── flow_agent_project_init.template.json    # قالب تهيئة وكيل Google Flow بصيغة JSON
├── mcp/
│   ├── server.py                                # خادم FastMCP بـ 8 أدوات لتوليد وتعديل الفيديو عبر Gemini Omni 1.2
│   ├── requirements.txt                         # متطلبات خادم FastMCP
│   └── project-setup.sh                         # سكربت تثبيت المهارة وتسجيل الخادم
├── scripts/
│   ├── studio_config.py                         # المصدر الموحد للثوابت وسجل النماذج والـ 16 مساراً وخريطة الإضافات الـ 7
│   ├── standalone_craft_engines.py              # محركات v9.1.0 المستقلة: Beat-EDL، خفض الموسيقى الاستباقي، فحص الكابشن، 22 خطافاً وOutliers، ومجلس الحرفة ووصلات HyperFrames/3D/Rigging
│   ├── ecosystem_audio_hub.py                   # محرك Flow Music (flowmusic.app) وGoogle AI Studio (aistudio.google.com) ومنسّق منع التضارب
│   ├── arabic_helpers.py                        # اللهجات الـ 12، الكشيدة خلف الرأس (headGap)، ترقيع الرقعة (ZWJ)، وباني أوامر Omni 1.2
│   ├── governance_and_omni.py                   # الحوكمة، باني حمولات Omni الحفظية، ومطهر أوامر Google Flow
│   ├── cineflow_compiler.py                     # المترجم الرئيسي لمخططات الإنتاج (JSON Blueprint Compiler)
│   ├── beat_grid.py                             # حاسبة شبكة النبض الموسيقي وخريطة القطع والـ Speed Ramps
│   ├── post_production_engine.py                # محرك ما بعد الإنتاج: فحص الميديا، قص الصمت ثلاثي الأوضاع، SFX 48kHz، والمعايرة المزدوجة (-20/-14 LUFS)
│   ├── nle_project_exporters.py                 # مصدّر التايم لاين لبرامج CapCut وPremiere/FCPXML وEDL وDaVinci Resolve وAfter Effects وBlender
│   ├── on_demand_tool_synthesizer.py            # مصنع أدوات المونتاج الفوري، التايم لاين غير التدميري، فاحص أمان AST، وبوابة وصلات HyperFrames
│   ├── multi_agent_orchestrator.py              # منسق الوكلاء السبعة والـ 13 دوراً + مدقق الصوتيات الإذاعية
│   ├── validate_package.py                      # مدقق الحزم القياسي
│   ├── estimate_cost.py                         # حاسبة الأرصدة قبل GATE 2
│   ├── make_srt.py                              # مولد ملفات الترجمة العربية (.srt)
│   ├── lint_package.py                          # واجهة سطر الأوامر الموحدة: check / sanitize / storyboard / tool-payload / cultural-audit / export-nle / synthesize-tool / validate-seams / preflight-audit / flowmusic-prompt / aistudio-plan / route-ecosystem / audit-collisions
│   ├── verify_skill_references.py               # مدقق الروابط والمراجع الديناميكي للـ CI
│   ├── sync_remotion_skills.py                  # أداة تحديث وتوثيق مراجع Remotion الرسمية
│   └── Compile-CineFlowBlueprint.ps1            # غلاف PowerShell
├── references/
│   ├── 16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md # دليل وصلات HyperFrames الخمس وعوالم Three.js وGSAP وManim وتحريك الشخصيات 2D
│   ├── 15-unified-editing-craft-beat-edl-and-creator-growth-manual.md # دليل Beat-EDL وخفض الصوت وهندسة الكابشن ومجلس المراجعة التخصصي ونمو صناع المحتوى
│   ├── 14-flowmusic-aistudio-and-unified-plugin-orchestration.md # دليل Flow Music وGoogle AI Studio وتنسيق الإضافات الـ 7 بلا تضارب
│   ├── 13-on-demand-tool-synthesis-and-nle-automation.md # دليل مصنع الأدوات الفوري ومصدرات NLE وبوابة HyperFrames ومحركات الصوت واللون
│   ├── 01-team-and-roles.md .. 12-human-cultural-dialects-and-media-psychology.md
│   ├── architecture-and-pipelines.md .. taxonomy.md
│   └── remotion_skills_official/                # مكتبة قواعد Remotion v4.0.539 المرجعية الرسمية (مع UPSTREAM_ATTRIBUTION.md)
├── resources/ & evals/ & examples/              # مخططات JSON Schema وحالات التقييم والأمثلة القياسية
└── tests/
    ├── test_cineflow_compiler.py
    ├── test_montage.py
    ├── test_omni_agent.py
    ├── test_lint_package.py
    └── test_post_and_tool_factory.py            # اختبارات محركات v8.0.0 ومصدرات NLE ومصنع الأدوات الفوري
```

---

## 4. نسب المصادر الخارجية والترخيص (External Attribution & License)

- **مكتبة قواعد Remotion الرسمية ([`references/remotion_skills_official/`](references/remotion_skills_official/UPSTREAM_ATTRIBUTION.md)):** منسوخة من [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion/tree/v4.0.539/packages/skills/skills/remotion) (`v4.0.539`).
- **إلهامات المعايير الحرفية المفتوحة (`Clean-Room Apache-2.0 Synthesis`):** جميع محركات [`scripts/standalone_craft_engines.py`](scripts/standalone_craft_engines.py) والمراجع [`15`](references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md) و[`16`](references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md) مكتوبة بالكامل كشيفرة أصلية نظيفة (`Apache-2.0`) مع تقدير المفاهيم المجتمعية المفتوحة من `heygen-com/hyperframes` (`Apache-2.0`) و`vidmoat/skills` (`Apache-2.0 / CC-BY-4.0`) و`ziadabdelkarim/beat-synced-edit` (`MIT`) و`majedalzaabi/video-ad-editor` (`MIT`) و`melvynx/video-agent-skills` (`MIT`).
- **ترخيص المستودع:** مرخص بموجب رخصة [**Apache License 2.0**](LICENSE).
