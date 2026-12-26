# استوديو سينما فلو الذكي — CineFlow AI Studio 🎬 (`v18.7.0`)

**الإصدار `18.7.0`** — يضيف **محرك عالم الكولاج الورقي الحقيقي بطبقتين و`48` حركة نص عربي متّصل و`6` قواعد حركة حتمية `seek(t)` وفحص وضوح الكلام بعد المزج المزدوج (`Tactile Paper-World, 48 Whole-Layer Arabic Canvas Moves, 6 seek(t) Grammars & Post-Mix ASR QA`)** عبر المرجع **`#38`** ([`references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md`](references/38-tactile-paper-world-48-arabic-moves-and-6-motion-grammars.md)) والسجل المعياري `resources/arabic_48_text_moves_and_6_motion_grammars.json` والمحرك النقي [`scripts/tactile_collage_and_48moves_engine.py`](scripts/tactile_collage_and_48moves_engine.py): يمنع حواف `CSS polygon` المتكررة ويستبدلها بتمزيق طبقتين بضوضاء ثلاثية الأوكتاف و`420` ليفة وشمس بـ `40` شرطة وطوابع مثقبة (`destination-out`)، ويفرض **القانون الحديدي للرسم الكامل عبر `HarfBuzz` على لوحة خارجية** عبر `48` حركة رياضية عربية (`4 × 12`) مع `6` قواعد حركة حتمية (`01_kinetic_typography`, `02_bento_grid` بالإحداثيات الحقيقية، `03_paper_collage`, `04_documentary_map`, `05_glass_3d` المحصور في `5–8s` للواجهات وفق `RULE #3`, و`06_doodle_sketch` بـ `44` نقطة وغليان `7Hz`)، وأنابيب `sRGB -> BT.709` الصريحة، ودمج `audit_post_mix_asr_intelligibility` في فحص الـ `12` نقطة وأمر CLI (`tactile-motion-craft`) وتوسيع `cineflow-craft-mcp` إلى **`53` أداة MCP**.

**الإصدار `18.6.0`** — يضيف **موسوعة الأساليب البصرية والمونتاجية الـ `27` رباعية الأبعاد (`27-Style 5-Category 4D Visual & Editing Taxonomy` — `23` أسلوباً بصرياً + `4` محركات مونتاج حصرية للفيديو)** لكسر رتابة الديزاين شيت الداكن في المرحلة الثالثة (`Case B`) عبر المرجع **`#37`** ([`references/37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md`](references/37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md)) والسجل المعياري `resources/visual_and_editing_styles_27_registry.json` والمحرك النقي [`scripts/visual_styles_27_director.py`](scripts/visual_styles_27_director.py): يقفل كل أسلوب الأبعاد الأربعة معاً (**خامة الجرافيك `CSS/SVG` وتباين `WCAG AAA >= 7:1` + حركة الفيديو ومعدل الإطارات + خطوط الخزنة المدمجة `<= 2` عائلة عربية + مؤثرات الفولي `peak_ms` ونوع موسيقى `Lyria 4`**)، مع اقتراح `3` اتجاهات متباينة تلقائياً، وجدار منع التضارب (`Case A`، و`I5`، والفصل الصارم `Super 8 != VHS`، وفرض الثالوث السحابي للـ `3D` والسريالية)، وربط مباشر بـ `video_design_sheet_engine.py` وأمر CLI (`style-taxonomy-route`) وتوسيع `cineflow-craft-mcp` إلى **`52` أداة MCP**.

**الإصدار `18.5.1`** — يحدّث **جميع المصادر الخارجية والإصدارات المرجعية الحيّة (`2026-12-26`)**: ترقية حزمة مهارات **`Remotion` الرسمية المرفقة إلى `v4.0.551` (`14` مهارة تشمل `remotion-elements` و`opentimeline.md` و`markers.md` و`video-matting.md`)**، إصلاح رابط المستودع الخارجي المنتقل إلى **`majedphotos/video-ad-editor`**، تثبيت لقطة تحقق حيّة لـ `11` أداة مفتوحة المصدر في `resources/open_source_21_tools_registry.json` (`upstream_verified_snapshot`)، وتحديث وصف وموضوعات GitHub وشجرة المستودع وأعداد الخطوط (`54` خطاً مفتوحاً) بالكامل.

**الإصدار `18.5.0`** — يضيف **دليل التثبيت الشامل للأداء العالي والبيئة الخماسية (`5-Tier High-Performance Workstation Prerequisites`)** عبر المرجع التدريجي **`#36`** ([`references/36-workstation-prerequisites-and-high-performance-setup.md`](references/36-workstation-prerequisites-and-high-performance-setup.md)) وملف حزمة الدقة الاختياري `requirements-high-perf.txt` (`faster-whisper`، `opencv-python-headless`، `arabic-reshaper`، `python-bidi`، `opentimelineio`، `Pillow`، `scipy`، `jsonschema`) مع حارس منع تضارب `opencv-python-headless`، و**فاحص جاهزية محطة العمل الذكي (`probe_high_performance_workstation`)** المدمج داخل `scripts/post_production_engine.py` (`probe`) لتصنيف البيئة تلقائياً (`tier_1_stdlib_core` ➔ `tier_2_high_perf_local` ➔ `tier_3_super_studio_full`) وفحص ترميز GPU (`NVENC`/`QSV`/`AMF`/`VideoToolbox`) وتكامل **`DaVinci Resolve Free`** و**`CapCut Desktop Free`** ومجموعة **`ArtCraft` بلغة Rust (`13` تطبيقاً تشمل `AniCraft` و`FigCraft` عبر بوابة `craft-ai-mcp --stdio`)** بصفر تضارب.

**الإصدار `18.4.0`** — يضيف **بوابة ثبات البطاقات النصية وبؤرة التركيز الواحدة (`audit_cue_visual_stability_and_single_focus`)** داخل [`scripts/audio_caption_sync_engine.py`](scripts/audio_caption_sync_engine.py) مع امتصاص جزيرات الإطلاق الانفجاري (`merge_plosive_release_micro_islands` < `165ms`) وحارس تماسك حروف الجر العربية (`_AR_NO_END_PARTICLES`) ومنع البطاقات اليتيمة الخاطفة (`< 0.85s`) وضمان فصل إطار كامل بين البطاقات (`start_s <= t_s < end_s`) لمنع تداخل أو تكرار النصوص في نفس الثانية.

**الإصدار `18.3.0`** — يضيف **حماية الأرشيف الصوتي الأصلي غير القابلة للكتابة (`00_Source_Archive/vo_main_raw.wav` بصلاحية `0o444` وفهرس SHA-256)**، و**حماية القص غير المدمّر للصمت (`silence-cut`: `120ms` pre-roll، `150ms` post-roll، وحفظ وقفات التنفّس `< 350ms` افتراضياً)**، و**محرك الترقيع الصوتي الدقيق ومزامنة المسارات الستة (`voice-patch-resync`)** بمطابقة طيفية ثلاثية النطاق + RMS + مزج ضوضاء الغرفة + `20ms` تلاشي `qsin` متساوي القدرة بلا انكماش زمني + مطّ نبرة `rubberband` (`0.95x–1.08x`) مع ارتداد تلقائي لترحيل `Δt` عبر `.srt` و`package.json` و`6-Track .otio`، و**قياس ذروة المؤثر الصوتي الحقيقية (`measure_sfx_transient_peak_ms`)**، و**كاشف قطوع غير نقطة الصفر وقفزات أرضية الضجيج `> 8 dB` (`audit_audio_cut_and_patch_artifacts`)** المدمج في بوابة الـ `12` نقطة.

**الإصدار `18.2.0`** — يضيف **الاستوديو المتكامل متعدد الطبقات في وضعية الاستعداد الشرطي (`Adaptive Multi-Modal Standby Studio`) المُثبَت بعلم المنطق (`384` حالة مركّبة — `0` تضارب — `9` قواعد حماية `I1..I9`)** مع المرجع التدريجي **`#35`** ([`references/35-adaptive-multimodal-standby-studio-6track-otio-uiverse-and-pro-editor-dna.md`](references/35-adaptive-multimodal-standby-studio-6track-otio-uiverse-and-pro-editor-dna.md)) والمحرك النقي [`scripts/assets_index_and_creative_vault_engine.py`](scripts/assets_index_and_creative_vault_engine.py): (أ) التوجيه الموحّد عبر مسارات الإدخال الأربعة (**ملف صوتي `audio_first`**، **مجموعة فيديوهات خام `raw_footage_folder`**، **كتابة فكرة/نص `idea_or_script_first`**، **توليد فيديو بالذكاء الاصطناعي `ai_generative_cinema`**) مع نواة الثالوث السحابي (`Google AI Studio + Google Flow + Flow Music Lyria 4`)، (ب) تعامد الأبعاد مع صيغة التسليم وترقية مصدّر `.otio` إلى **`6` مسارات مفصولة لـ DaVinci Resolve (`V1_Primary_Footage`, `V2_B_Roll`, `V3_Typography_and_Icons`, `A1_Voiceover`, `A2_Music_Ducked`, `A3_SFX` مع `Gap.1`)** وفحص عتادي آمن لـ `h264_nvenc` عند `>= 320×320`، (ج) محوّل مجلدات ثنائي الاتجاه (`4-Pillar <-> Project_Assets/`) وتراتبية خطوط ثلاثية وحارس تشكيل عربي ثنائي الطبقة، (د) جدار الحماية الدلالي (`Eligibility Firewall`) لمخزن **`Uiverse.io` والمستودعات الخمسة المفتوحة (`resources/open_creative_assets_registry.json`)** ومخزن **أسس المونتيرين العرب النظيفة (`resources/arabic_pro_editor_visual_presets.json` — `6` أسس و`4` أنماط تطبيقية بصفر أسماء شخصية)** وحصر `FFT-Bandpass` الصوتي في وضع «بلا موسيقى» الاحتياطي حمايةً لـ `Lyria 4`، مع أمر CLI الجديد (`assets-index-route`) وتوسيع `cineflow-craft-mcp` إلى **`51` أداة MCP**.

**الإصدار `18.1.0`** — يضيف **سيادة الديزاين شيت المخصّص وبوابة الاعتماد المسبقة للمرحلة الثالثة (`Custom Design Sheet Supremacy & Mandatory Bespoke Stage-3 Approval Gate`)** مع المرجع التدريجي **`#34`** ([`references/34-custom-design-sheet-supremacy-and-approval-gate.md`](references/34-custom-design-sheet-supremacy-and-approval-gate.md)): (أ) **وضع الديزاين شيت المرفق (`Attached_Sheet_Mode` — `--custom-sheet-json`)** الذي يلتزم بنسبة `100%` بجميع أكواد الألوان والهندسة والمواضع والممنوعات الصارمة (`no_blur`, `no_soft_shadow`, `no_glow`, `no_3d_tilt`, `no_video_dimming`) مع حجب كامل لتسرب الثيم الافتراضي، و(ب) **بوابة الاعتماد الإلزامية عند غياب الديزاين شيت (`Bespoke_Sheet_Approval_Gate` — `--require-approval` ➔ `AWAITING_USER_APPROVAL`)** التي تُلزم الذكاء الاصطناعي بتصميم ديزاين شيت مخصّص من `9` أقسام مع `4` إطارات مرجعية والتوقف لطلب موافقة المستخدم (`--approved`) قبل الانتقال إلى مونتاج المرحلة الرابعة (`4_Post_Production`)، إلى جانب تثبيت ضوابط الريندر الميدانية (`CSS Flexbox inline-flex` لمنع قص النصوص العربية و`-frames:v` + `video_track_timescale=30000` لضمان انزياح `0.000s`).

**الإصدار `18.0.0`** — قفزة **هندسة المونتاج الخوارزمي والكولاج السينمائي متعدد الطبقات (`V1–V7`) وتتبّع العين المكاني (`Eye-Trace`) وجماليات الريترو والفحص الجنائي ذي الـ `12` نقطة**: يضيف محرّكَين نقيّين جديدين (`Apache-2.0`, pure stdlib) وسجلَّين معياريين والمرجع التدريجي **`#33`** ([`references/33-algorithmic-montage-collage-25d-eyetrace-and-forensic-12point-qa.md`](references/33-algorithmic-montage-collage-25d-eyetrace-and-forensic-12point-qa.md)): **محرك المونتاج الخوارزمي وتتبّع العين (`scripts/algorithmic_montage_and_eyetrace_engine.py`)** (محلِّل تعارضات ميرش بأوزان `51/23/10/7/5/4`، مستويات كوليشوف وآيزنشتاين الخمسة، معادلة الإيقاع خالية الانحراف `Zero-Drift Frames_Per_Beat`، فيزياء القطعات الـ `9` بإطاراتها الدقيقة، تحليل خط العين المكاني `(x,y)`، ومنحنى `400%–800%` `Cross-Cut Speed-Ramp` عبر ذروة القطع) و**محرك الكولاج `2.5D` (`V1–V7`) وجماليات الفيديو و`AI JSON Montage Spec` وبوابة الفحص الجنائي ذات الـ `12` نقطة (`scripts/collage_25d_aesthetics_and_12point_qa_engine.py`)** (الـ `5` أنماط كولاج بتركيب `FFmpeg` ومنع قضبان السواد، الفصل الصارم بين `Super 8/16mm` الفيزيائي و`VHS/Hi8` المغناطيسي، مصفوفة القرار السداسية وقواعد ندرة المواد الثلاث، ومخطط `resources/ai_montage_specification_schema.json`)، بالإضافة إلى **ترقية كاشف ومضات الإطار الواحد في `motion_grammar_corpus_and_foley_engine.py` ليصبح واعياً بالقطعات المصرّح بها في الـ EDL** (صفر إنذارات كاذبة عند القطعات المقصودة)، مع تكثيف [`SKILL.md`](SKILL.md) إلى `< 38 KB` للقراءة الفورية دون اقتطاع، وإضافة **`5` أوامر CLI جديدة** وتوسيع `cineflow-craft-mcp` إلى **`50` أداة MCP**.

**الإصدار `17.1.0`** — يوحّد **عقيدة الجودة السحابية الاحترافية أولاً (`RULE #3: Flagship Creative Quality First`)** عبر [`SKILL.md`](SKILL.md)، ومصفوفة المهارات الثلاث المدمجة (`academic-project-videos`, `audio-to-video-director`, `psychological-metaphor-reels`)، وأوصاف `MCP` (`50` أداة) و`CLI` والمراجع الحيّة، ويزيل صياغات `0-credit default` وبوابات التوقف `GATE 2` عن المشاريع الاعتيادية (مع حصر `GATE 2` في الدُفعات الضخمة التي تتجاوز `15` لقطة مدفوعة فقط)، ويضيف مزامنة تلقائية لـ `cineflow-full-manual.md` في [`scripts/sync_ecosystem_skills.py`](scripts/sync_ecosystem_skills.py) واختبار منع التراجع الآلي في [`tests/test_v17_creative_mastery_council.py`](tests/test_v17_creative_mastery_council.py).

**الإصدار `17.0.0`** — قفزة الإبداع الشامل عبر `4` محركات نقية جديدة (`Apache-2.0`, pure stdlib) و`5` سجلات معيارية و`4` مراجع تدريجية (`29–32`): **محرك الهندسة العكسية للمراجع وتعلّم بصمة المونتير ([`scripts/reference_style_and_editor_apprentice.py`](scripts/reference_style_and_editor_apprentice.py))** (`style_bible.json`، شرائط `0.1s` `4x2`، `k-means` للون `60-30-10`، جدار حماية IP، مقارنة مشاريع `FCP7/FCPXML/.prproj/OTIO/CapCut` لبناء `editor_taste_profile.json` + نقاط حفظ ذرية `stage_state.json`)، **محرك هياكل الشعارات الـ `17` والأساليب الفنية السحابية الـ `18` و`route_20_saas_app_demo` ([`scripts/logo_skeleton_and_art_styles_engine.py`](scripts/logo_skeleton_and_art_styles_engine.py))** (تنحيف `Zhang-Suen` + ترتيب `Dijkstra RTL` للخط العربي، انتقالات ألفا الشفافة `L08`، `6` نماذج `Nano Banana 3 2K`، وهرم الحقيقة الثلاثي للواجهات الحقيقية `2x SHA-256`)، **محرك السرد البشري وكاشف بصمات الذكاء الاصطناعي و`HookScore` والتغليف العربي ([`scripts/human_storytelling_hookscore_engine.py`](scripts/human_storytelling_hookscore_engine.py))** (`7` كواشف `Anti-AI-Tells` ثنائية اللغة، `SUCKS 0–100`، `5` أدوات جمل عالقة، خيوط `Invisible Threads`، منقّب `Gold-Marker Cold-Open`، قص الصمت الوسطي `Dead-Air`، مقوّم `20` نقطة للثنائي العربي، و`6` عقود تسليم أقسام)، و**محرك قواعد الحركة العربية `RTL` والـ `12` كوريوجرافيا والـ `22` قالباً والـ `42` فولي لمسي بمحاذاة الذروة `peak_ms` وتدقيق `MP4 motion_audit / PCM` ([`scripts/motion_grammar_corpus_and_foley_engine.py`](scripts/motion_grammar_corpus_and_foley_engine.py))**، مع **`8` أوامر CLI جديدة** وتوسيع `cineflow-craft-mcp` إلى **`45` أداة MCP**. راجع [`references/29-reference-style-dna-and-editor-apprentice-learning.md`](references/29-reference-style-dna-and-editor-apprentice-learning.md)، [`references/30-logo-17-skeleton-styles-18-cloud-art-styles-and-real-ui-director.md`](references/30-logo-17-skeleton-styles-18-cloud-art-styles-and-real-ui-director.md)، [`references/31-anti-ai-storytelling-invisible-threads-hookscore-and-arabic-packaging.md`](references/31-anti-ai-storytelling-invisible-threads-hookscore-and-arabic-packaging.md)، و[`references/32-rtl-motion-grammar-12-choreographies-22-templates-and-42-peak-foley.md`](references/32-rtl-motion-grammar-12-choreographies-22-templates-and-42-peak-foley.md).

**الإصدار `16.0.0`** — يضيف **محرك الديزاين شيت الحي والتفاعلي وبوابة الإنتاج الخماسية (`Living Video Design Sheet & 5-Stage Lifecycle Engine` — [`scripts/video_design_sheet_engine.py`](scripts/video_design_sheet_engine.py))**: تفعيل تلقائي لبروتوكول المخرج الفني الذاتي بـ `7` خطوات عند استلام مقاطع خام أو فكرة بلا ديزاين شيت، قفل إلزامي للمرحلة الثالثة (`MUST_COMPLETE_BEFORE_TIMELINE_EDIT`) قبل المونتاج، توليد **`design_sheet.json` (`v3.0`) + `4` إطارات مرجعية فعلية (`PNG Style Frames`) + لوحة عرض تفاعلية `design_sheet_board.html` + متتبع المراحل الخمس**، فحص برمجي لتوازن الألوان `60-30-10` وتباين **`WCAG AAA >= 7.0:1`** وقفل خط البشرة والهوامش الآمنة بالبيكسل (`9:16` / `4:5` / `16:9` / `1:1`) ومنحنيات `Cubic-Bezier` وضوابط الهدوء البصري، تنسيق الثالوث الإبداعي (`Google AI Studio + Google Flow Nano Banana 3 + Google Flow Music Lyria 4 4-Way Stem Split`)، وبوابة الفحص العشري الجنائي قبل التصدير (`10-Point QC Gate`) مع `3` أوامر CLI (`design-sheet` / `pipeline-tracker` / `design-sheet-qc`) وتوسيع `cineflow-craft-mcp` إلى **`37` أداة MCP**. راجع [`references/28-living-video-design-sheet-5stage-lifecycle-and-trinity-protocol.md`](references/28-living-video-design-sheet-5stage-lifecycle-and-trinity-protocol.md).

**الإصدار `15.1.0`** — يضيف **محرك القفل الثلاثي الإجباري بين الصوت والنص والصورة (`Forced Audio-Caption-Visual Tri-Lock Engine` — [`scripts/audio_caption_sync_engine.py`](scripts/audio_caption_sync_engine.py))**: مواءمة صوتية برمجية دقيقة على مستوى الكلمة بدقة `5ms` (`<= 50ms` متوسط خطأ بدء العبارة، `0%` بقاء نصوص فوق فترات الصمت أو `Nat-Sound Pop`، و`100%` تطابق حرفي مع النص المنطوق)، مع **كشف وتلوين الكلمة المنطوقة لحظياً (`active_word_idx` + `word_timestamps` Karaoke Pop)** داخل `art_direction_compositor.py` والتشغيل التلقائي داخل `footage_montage_director.py` وأمر `audio-caption-sync` والأداة الـ **`35`** في `cineflow-craft-mcp`.

**الإصدار `15.0.0`** — يضيف **علم التايبوجرافي الحركي للفيديو (`Kinetic Video Typography Science` + `No Center-Slab Law`)**، **محرك طاقة اللهجات الـ `15` ومكافحة الكليشيهات (`54` عبارة دعائية مكررة محظورة)**، **محرك حصاد الصوت الواقعي الفريد لكل لقطة (`Per-Clip Diegetic Audio Micro-Harvester` + `Nat-Sound Pop` + جسر `Whisper/faster-whisper` المحلي)**، **الترسانة الكاملة للـ `21` أداة (`22` مدخلاً) المجانية ومفتوحة المصدر لتحرير الفيديو في Antigravity** (`Orkas-VideoStudio`, `antigravity-studio`, `craft-flow`, `ai-antigravity-video-skill`, `video-use/video-edit-skill`, `HyperFrames`, `Remotion`, `explainer-video`, `Lemo Opuscar`, `CoAnimator`, `OpenFilm`, `ChatCut`, `multicam-video-preprocessing`, `capcut-cli`, `VectCutAPI/capcut-mcp`, `Premiere Pro MCP`, `DaVinci Resolve Free`, `CapCut Desktop Free`, `FFmpeg/FFprobe`, `faster-whisper`, `OpenTimelineIO`, `yt-dlp`)، **وترقية مصدّر المشاريع من `6 -> 10` صيغ قياسية** (إضافة `.otio` و`FCP7 XML xmeml` و`capcut_cli_spec.json` و`antigravity_script.json`) و**`34` أداة MCP**. راجع [`references/26-kinetic-video-typography-semiotics-and-motion-science.md`](references/26-kinetic-video-typography-semiotics-and-motion-science.md) و[`references/27-antigravity-open-source-video-editing-and-mcp-arsenal.md`](references/27-antigravity-open-source-video-editing-and-mcp-arsenal.md).

**الإصدار `14.0.0`** — يضيف **موسوعة الـ `400` أداة البرمجية ومنظومة الـ `300` قالب (`400-Tool Programmatic Encyclopedia & 300-Template Studio OS`)** + **عقيدة هندسة الزمن والإدراك السينمائي**: سجل `JSON` معياري شامل (`resources/400_tools_and_300_templates_registry.json`) ومرجع موسوعي كامل (`references/25-400-tools-encyclopedia-and-300-template-catalog.md`) يوثق جميع العناصر الـ **`400`** فردياً (`100` صندوق نصي + `100` فلتر VFX + `100` مؤثر إيقاعي وسمعي + `100` انتقالة إيقاعية مع قائمة أفضل `15` انتقالة للريلز والإعلانات التجارية)، ومنظومة منصات وحزمة الـ **`300` قالب** (`90/75/55/45/35`)، ومحرك [`scripts/arsenal_400_catalog.py`](scripts/arsenal_400_catalog.py) للاستعلام وتجميع وصفات الطبقات الثلاث (`3-Layer VFX Stack`) وتوليد مخطط زمني إيقاعي لمشهد `15` ثانية (`80%+` قطع مباشر نظيف) وتهيئة مجلدات الركائز الأربع لأي مشروع جديد عبر `CLI` و**`30` أداة MCP**. راجع [`references/24-auteur-time-perception-murch-400-tools-and-300-templates.md`](references/24-auteur-time-perception-murch-400-tools-and-300-templates.md) و[`references/25-400-tools-encyclopedia-and-300-template-catalog.md`](references/25-400-tools-encyclopedia-and-300-template-catalog.md).

**الإصدار `13.0.0`** — يضيف **المخرج والمونتير الشامل متعدد المدخلات (`Human-Editor Omni-Input & Raw-Footage Montage Director` — `route_19_omni_footage_montage`)**: فحص وتقييم مجلدات اللقطات الخام بـ **6 إشارات فيزيائية** (`ingest_and_analyze_raw_materials` لفرز أفضل اللقطات، رفض اللقطات الميتة/السوداء تلقائياً، تصنيف `A-Roll` مقابل `B-Roll`، وقص الصمت والتكرار عبر `silence-cut` و`retake-audit`)، **محرك مونتاج بشري حقيقي لـ 6 أنماط إنتاج (`event_recap`, `street_interview`, `marketing_promo`, `vlog_creator`, `talking_head_pro`, `story_cinema` + `auto`)** يصنع **هوكاً افتتاحياً خاطفاً (`Cold-Open Hook`)** ويحافظ على تزامن الشفاه مع زوم خفي `1.08x` ولقطات تغطية `B-Roll` فوق صوت المتحدث (`L/J-Cut`) وانتقالات 3-Tier بلا شرائح، **منظومة 12 ستيكراً وشارة فيكتور `32-bit RGBA`** (`live_event_pill`, `street_mic_question`, `speaker_tag_dual`, `stat_metric_counter`, `cta_action_pill`...) بتمويه زجاجي حقيقي، **مولّد إيقاعات وخلفية موسيقية `48 kHz` (`0` رصيد مع خفض استباقي تحت الكلام وقفل احترام ديني) وبنك `30` مؤثراً صوتياً**، **وكاشف نواقص تلقائي (`gap_fill_trinity_bundle.json`)** يجهّز عقود التوليد مباشرةً لـ `flow.google.com` و`flowmusic.app` و`aistudio.google.com` بـ **`28` أداة MCP**. راجع [`references/23-omni-footage-montage-stickers-rhythm-and-trinity-gap-director.md`](references/23-omni-footage-montage-stickers-rhythm-and-trinity-gap-director.md) و[`scripts/footage_montage_director.py`](scripts/footage_montage_director.py).

**الإصدار `12.0.0`** — يضيف منظومة **الإخراج الفني الشامل (`Universal Art Direction Studio`)**: محرك السرد والكاميرا والإضاءة (`8` أنماط فيديو × `4` أوضاع تشغيل)، **8 حزم ثيم إخراجية موحّدة** مع مولّد **`3D .cube LUT` (`33³`)** وتوهّج **`Halation/Bloom`** وطبقات **`VFX` مرئية متفاعلة مع الصوت** (جمر/غبار/مطر/تسربات ضوء/شبكة HUD)، **انتقالات سينمائية ثلاثية المستويات بلا شرائح (`Zero-Slide`)** (سرعة `setpts` وعدسة + حرق عضوي `FBM Luma Matte / bokeh_iris` + تلاشي/قطع مطابق للحركة و`J/L-Cut`)، **محرك تايبوجرافي عربي `32-bit RGBA` عبر المتصفح المحلي** (`Hero Word` ذهبي + كشف كلمات كاملة بدون قص أحرف وبدون صناديق `libass \p1` + `Lower Third` تلفزيوني نظيف + **زجاج مصنفر حقيقي `frosted_glass_pill`** يموّه بكسلات الفيديو خلف البطاقة + `swiss_editorial_card`)، **خزنة خطوط موسّعة (`54` خط `SIL OFL 1.1` مرفقاً عبر `28` عائلة عربية ولاتينية + `14` خطاً محلياً اختيارياً = `68` مدخلاً)**، **مصمّم صوت مكاني `48 kHz` ثلاثي الطبقات** مع معايرة **`-20.0 LUFS`** للكلام والأعمال الدينية/الأكاديمية و**`-14.0 LUFS`** للإعلانات والريلز و**`1–3.5 kHz` Vocal-Presence Pocket EQ** وقفل غير موسيقي تلقائي للأعمال الدينية، وخادم **`cineflow-craft-mcp` بـ `24` أداة MCP**. راجع [`references/22-art-direction-glsl-transitions-vfx-story-and-sound-mastery.md`](references/22-art-direction-glsl-transitions-vfx-story-and-sound-mastery.md).

**الإصدار `11.0.0` (`Arabic/RTL Typography Linter [12 Rules], 50 Design Schools & 4-Layer Cognitive Director [70/20/10 Lock], Academic & University Project Videos [academic-project-videos 16:9 & 9:16, route_17], Audio-to-Video Director [audio-to-video-director v1.0.0, route_18 — FFmpeg/Python DSP & 7-Genre 0-Credit Render], psychological-metaphor-reels v2.1.0, 43-Font Arabic Studio Vault [29 SIL OFL 1.1 + 14 Optional Local], Google Flow v3.9.0 [4-Method Location Lock + Flow Agent / Commands + Split Entrance Hops + Zero Negative-Phoneme Priming], Lyria 4 [48kHz 307s], & 21-Tool Craft MCP`)** — المنسّق الأعلى والمستقل بالكامل لإنتاج الفيديوهات السينمائية والإعلانية والتعليمية والجامعية والقصيرة وتحويل الملفات الصوتية إلى فيديو، مع **بوابة التنبيه المسبق الإلزامية قبل صرف أي رصيد (`GATE 1B` — `shot-feasibility` + `prompt-check`)**، والتشغيل الافتراضي **بصفر رصيد (`0 credits`)** للتخطيط والتحقق والريندر الإجرائي، وبوابة **الحكم الجنائي الكامل للفيديو والميكروسكوب الصوتي (`0.65x`) وفواصل القطع بلا مجاملة (`forensic-verdict` + `seam-audit`)**، وتوليد القصص والأفلام المترابطة عبر **[Google Flow](https://flow.google.com/)** (`v3.9.0` • `4-Method Location Lock • Flow Agent /image /video /animate • Shot Explorer / Scene Explorer / Scout360 • Continuous Multi-Hop Omni Extend • @Location & @Character Voice Profiles • Nano Banana 3 2K/8K 0-credit Frames • Gemini Omni 1.2 Flash • flow-connector MCP`)، وتوليد الموسيقى التصويرية والأغاني بتردد **`48 kHz`** عبر **[Flow Music (`Lyria 4`)](https://www.flowmusic.app/s)** (`lyria-4 48kHz WAV up to 307s • Single-Stem Midrange Carving • Maqam Saba/Lami/Nahawand • Gemini ProducerAI`), وتوليد التعليق الصوتي (`Gemini 3.8 Flash TTS` مع 40 وسم أداء صوتي) والفحص الجنائي الثلاثي للفيديو والصوت (`Gemini Decision 1` + `Gemini Transcribe 1` + `Gemini Robotics-ER 2`) عبر **[Google AI Studio](https://aistudio.google.com/)**، مدعوماً بمحركات بايثون مستقلة (`Apache-2.0`) وخادم MCP مدمج بلا اعتماديات خارجية ([`mcp/craft_stdio_server.py`](mcp/craft_stdio_server.py) — **21 أداة MCP**) للتكامل المباشر مع **`flow-connector`** و **CapCut MCP** (`JmsLdrn/capcut-mcp` و `Atx-Guy/capcut-mcp-server`) و **Craft CMS MCP** (`stimmtdigital/craft-mcp`)، مع خزنة **43 خطاً عربياً وعرضياً (`29` SIL OFL 1.1 مرفقة + `14` خطاً محلياً اختيارياً مع بدائل مفتوحة)** والتفويض الاختياري بلا تضارب عبر **11 إضافة فيديو وموشن وسينما + مهارات `academic-project-videos` و`audio-to-video-director` و`psychological-metaphor-reels` (`383+` مهارة نشطة بصفر تضارب)**.

> 📖 **الدستور الكامل والمعمارية التفصيلية:** راجع [`SKILL.md`](SKILL.md) و[`references/21-audio-to-video-director-and-dsp-engine.md`](references/21-audio-to-video-director-and-dsp-engine.md) و[`references/20-typography-design-schools-and-academic-videos.md`](references/20-typography-design-schools-and-academic-videos.md) و[`references/19-empirical-prompt-linter-seam-audit-tvc-physics-and-motionlock.md`](references/19-empirical-prompt-linter-seam-audit-tvc-physics-and-motionlock.md) و[`references/18-google-flow-cinematography-physics-and-storyboard-mastery.md`](references/18-google-flow-cinematography-physics-and-storyboard-mastery.md) و[`references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md`](references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md) و[`references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md`](references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md) و[`references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md`](references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md) و[`references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md`](references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md) و[`references/13-on-demand-tool-synthesis-and-nle-automation.md`](references/13-on-demand-tool-synthesis-and-nle-automation.md) و[`references/09-google-flow-agent-scenes-and-tools-mastery.md`](references/09-google-flow-agent-scenes-and-tools-mastery.md) و[`references/10-google-flow-cli-scripting-and-automation-mastery.md`](references/10-google-flow-cli-scripting-and-automation-mastery.md) و[`references/architecture-and-pipelines.md`](references/architecture-and-pipelines.md) و[`references/b-studio-and-video-edit-mastery.md`](references/b-studio-and-video-edit-mastery.md).

---

## 1. التثبيت السريع ومتطلبات الأداء العالي (Installation & High-Performance Prerequisites)

> 📖 **الدليل التفصيلي الكامل لجميع أنظمة التشغيل (Windows / macOS / Linux):** راجع [`references/36-workstation-prerequisites-and-high-performance-setup.md`](references/36-workstation-prerequisites-and-high-performance-setup.md).

تعمل نواة المهارة (`scripts/*.py` و`mcp/craft_stdio_server.py`) بالمكتبة القياسية لبايثون (`Python 3.9+`) بدون اعتماديات إلزامية، **ولتحقيق الأداء العالي الكامل (`tier_3_super_studio_full`) لأي مستخدم يقوم بتنزيل المهارة، ثبّت الطبقات الخمس التالية:**

| الطبقة | الأدوات والحزم المطلوبة | الغرض الأساسي |
| :--- | :--- | :--- |
| **1. النواة الأساسية (إلزامي)** | `Python 3.10–3.12+` • `FFmpeg (full_build)` • `Node.js 20+ LTS` (`npm`/`npx`) • `Git` | الريندر الدقيق، تسريع GPU (`NVENC`/`QSV`/`AMF`/`VideoToolbox`)، `HDR10 -> Rec.709`، وتشغيل `Remotion` و`HyperFrames`. |
| **2. حزمة الدقة لبايثون (أداء عالٍ)** | `pip install -r requirements-high-perf.txt` (`faster-whisper`, `opencv-python-headless`, `arabic-reshaper`, `python-bidi`, `opentimelineio`, `Pillow`, `scipy`, `jsonschema`) | توقيت الكلمة العربية بالمللي ثانية (`<= 50ms` Tri-Lock)، كشف الوجوه ومناطق الأمان، تشكيل العربي، والتحقق من `.otio` ذي الـ 6 مسارات. *(لا تثبّت `opencv-python` مع `opencv-python-headless` لتجنب التضارب).* |
| **3. الثالوث السحابي (`RULE #3`)** | حسابات فعالة على `flow.google.com` (`Nano Banana 3` + `Omni 1.2`/`Veo 3.1`) + `flowmusic.app` (`Lyria 4 48kHz`) + `aistudio.google.com` (`Gemini 3.8 Flash TTS`) | توليد السينما والموسيقى والتعليق الصوتي الاحترافي دون بدائل إجرائية بدائية. |
| **4. الموشن وتطبيقات Rust المحلية** | `Remotion v4.0.551` + مجموعة `ArtCraft` (`13` تطبيق Rust عبر بوابة `craft-ai-mcp --stdio`: `PhotoCraft`, `VectorCraft`, `AniCraft`, `FigCraft`, `LightCraft`, `SoundCraft`, `PdfCraft`, `DesignCraft`, `DeckCraft`, `WordCraft`, `GridCraft`, `FilmCraft`, `EffectCraft`) | معالجة الصور والفيكتور وتحريك الـ 2D والـ UI والـ RAW محلياً بسرعة Rust؛ على `ArtCraft v0.21.2+` فعّل `[flags] AI-MCP = true` في `ArtCraft/flags.toml` ثم فعّل `Settings > MCP connections > Allow MCP connections to Craft apps`. |
| **5. برامج المونتاج المجانية (اختياري)** | `DaVinci Resolve Free 18.5+` (للمشاريع الطويلة `.otio`/`FCP7 XML`) و/أو `CapCut Desktop Free` (للريلز `draft_content.json`) | استقبال خطوط CineFlow الزمنية المفتوحة للتلوين والمكساج أو التعديل اليدوي. |

```bash
# 1. تثبيت المهارة وتسجيل خادم MCP
bash mcp/project-setup.sh --global

# 2. تثبيت حزمة الدقة العالية لبايثون (داخل بيئة venv نظيفة)
pip install -r requirements-high-perf.txt

# 3. تثبيت مكتبات خادم FastMCP والاختبار الاختيارية
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 4. على Windows PowerShell فقط: السماح بتشغيل npm/npx مباشرة
# Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 5. فحص جاهزية محطة العمل والتأكد من صفر تضارب (الهدف: tier_3_super_studio_full)
python scripts/post_production_engine.py probe
python scripts/verify_skill_references.py
python scripts/lint_package.py audit-collisions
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

# 6. فحص التايبوغرافي العربي، المخرج المعرفي ذو الـ 4 طبقات، المشاريع الأكاديمية، مخرج الصوت إلى فيديو وفحص الخصوصية (v11.0.0)
python scripts/lint_package.py typo-lint --code '<div dir="rtl" style="font-family: Cairo; letter-spacing: 0;">مرحبا</div>' --context video --json
python scripts/lint_package.py director-style-route "مشروع تخرج ذكاء اصطناعي 16:9" --platform 16:9 --school swiss_style
python scripts/lint_package.py academic-plan --mode graduation_capstone --format 16:9 --lang ar
python scripts/lint_package.py audio-study out/input_audio.wav --out out/audio_study.json
python scripts/lint_package.py audio-to-video out/input_audio.wav --formats 16:9 9:16 --out-dir out/a2v_render
python scripts/lint_package.py privacy-scan
python scripts/lint_package.py sync-ecosystem --dry-run

# 7. تشغيل فحص المراجع والاختبارات الآلية الشاملة
python scripts/verify_skill_references.py
python -m unittest discover -s tests -p "test_*.py" -v
python -m unittest discover -s ecosystem/audio-to-video-director/tests -p "test_*.py" -v
```

---

## 3. هيكل ملفات المستودع (Repository Structure)

```text
cineflow-ai-studio/
├── SKILL.md                                     # الدستور الرئيسي للمهارة (name: cineflow-ai-studio — v18.6.0)
├── README.md                                    # المدخل السريع للتثبيت ومتطلبات الأداء العالي والمصادر الخارجية
├── CHANGELOG.md                                 # سجل تغييرات الإصدارات
├── LICENSE                                      # رخصة Apache-2.0
├── pyproject.toml                               # إعدادات المشروع الموحدة (v18.6.0 + optional-dependencies)
├── requirements-high-perf.txt                   # حزمة الدقة العالية (faster-whisper, opencv-headless, arabic-reshaper, bidi, otio)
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
│   ├── studio_config.py                         # المصدر الموحد للثوابت وسجل النماذج والـ 20 مساراً وخريطة الإضافات (v18.6.0)
│   ├── visual_styles_27_director.py             # موجّه موسوعة الأساليب الـ 27 رباعية الأبعاد واقتراح 3 اتجاهات متباينة ومنع التضارب
│   ├── typography_engine.py                     # مدقق التايبوغرافي العربي (12 قاعدة)، الـ 50 مدرسة تصميم، والمخرج المعرفي (4 طبقات + 70/20/10) وفاحص الخصوصية
│   ├── sync_ecosystem_skills.py                 # مزامن مهارات النظام البيئي، نواة الاستوديو، والـ 54 خطاً مفتوح المصدر (SIL OFL 1.1)
│   ├── post_production_engine.py                # محرك ما بعد الإنتاج، فاحص الجاهزية الخماسي (Workstation Doctor)، قص الصمت الآمن، SFX 48kHz، والمعايرة المزدوجة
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
│   ├── verify_skill_references.py               # مدقق الروابط والمراجع والخصوصية وتطابق الإصدارات للـ CI
│   ├── sync_remotion_skills.py                  # أداة تحديث ومزامنة 14 مهارة Remotion الرسمية (v4.0.551)
│   └── lint_package.py                          # واجهة سطر الأوامر الموحدة لجميع محركات الاستوديو
├── references/
│   ├── 37-visual-and-editing-27-styles-4d-taxonomy-and-hybrid-recipes.md # موسوعة الأساليب الـ 27 رباعية الأبعاد والوصفات الهجينة
│   ├── 36-workstation-prerequisites-and-high-performance-setup.md # دليل متطلبات الأداء العالي (5 طبقات + 13 تطبيق Rust + DaVinci/CapCut)
│   ├── 35-adaptive-multimodal-standby-studio-6track-otio-uiverse-and-pro-editor-dna.md # دليل I1..I9 و6-Track OTIO ومخازن Uiverse
│   ├── 34-custom-design-sheet-supremacy-and-approval-gate.md # دليل سيادة الديزاين شيت المخصص وبوابة المرحلة الثالثة
│   ├── 33-algorithmic-montage-collage-25d-eyetrace-and-forensic-12point-qa.md # دليل المونتاج الخوارزمي والكولاج V1–V7 وبوابة الـ 12 نقطة
│   ├── 01-team-and-roles.md .. 32-rtl-motion-grammar-12-choreographies-22-templates-and-42-peak-foley.md
│   ├── architecture-and-pipelines.md .. taxonomy.md
│   └── remotion_skills_official/                # مكتبة 14 مهارة Remotion v4.0.551 المرجعية الرسمية (مع UPSTREAM_ATTRIBUTION.md)
├── resources/
│   ├── arabic-studio/                           # 54 خطاً عربياً ولاتينياً مفتوح المصدر (SIL OFL 1.1) + font_registry.json (68 مدخلاً) + fonts.css
│   └── *.json & evals/ & examples/              # مخططات JSON Schema وسجل 22 أداة + 13 تطبيق ArtCraft وحالات التقييم
└── tests/
    ├── test_cineflow_compiler.py .. test_v18_4_cue_stability_and_single_focal_text.py
    ├── test_v18_5_prerequisites_and_workstation_probe.py # اختبارات متطلبات v18.5.1، فاحص الجاهزية، ومزامنة Remotion v4.0.551
    └── test_visual_styles_27_taxonomy.py        # اختبارات الأساليب الـ 27 رباعية الأبعاد، جدار منع التضارب، وأداة MCP رقم 52
```

---

## 4. نسب المصادر الخارجية والإصدارات المرجعية والترخيص (External Attribution, Upstream Versions & License)

- **مكتبة قواعد `Remotion` الرسمية ([`references/remotion_skills_official/`](references/remotion_skills_official/UPSTREAM_ATTRIBUTION.md)):** منسوخة ومحدّثة من [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion/tree/v4.0.551/packages/skills/skills) (**`v4.0.551`** — `14` مهارة رسمية تشمل `remotion-elements` و`opentimeline.md` و`markers.md` و`video-matting.md`).
- **لقطة الإصدارات الخارجية الموثّقة حيّاً (`2026-12-26` — مسجّلة في `resources/open_source_21_tools_registry.json`):** `remotion-dev/remotion` (`v4.0.551`) • `storytold/craft-launcher` (`ArtCraft` `v0.21.3` — `13` تطبيق Rust) • `heygen-com/hyperframes` (`v0.10.72`) • `SYSTRAN/faster-whisper` (`v1.2.1`) • `AcademySoftwareFoundation/OpenTimelineIO` (`v0.18.1`) • `yt-dlp/yt-dlp` (`2026.12.12`) • `Orkas-AI/Orkas-VideoStudio` (`v2026.12.24`) • `ZSeven-W/craft-flow` (`v0.5.8`) • `openfilm/openfilm` (`v0.5.8`) • `renezander030/capcut-cli` (`v0.39.3`) • `qualixar/antigravity-studio` (`v0.3.3`).
- **إلهامات المعايير الحرفية المفتوحة (`Clean-Room Apache-2.0 Synthesis`):** جميع محركات [`scripts/standalone_craft_engines.py`](scripts/standalone_craft_engines.py) والمراجع [`15`](references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md) و[`16`](references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md) مكتوبة بالكامل كشيفرة أصلية نظيفة (`Apache-2.0`) مع تقدير المفاهيم المجتمعية المفتوحة من `heygen-com/hyperframes` (`Apache-2.0`) و`vidmoat/skills` (`Apache-2.0 / CC-BY-4.0`) و`ZiadAbdelkarim/beat-synced-edit` (`MIT`) و`majedphotos/video-ad-editor` (`MIT`) و`Melvynx/video-agent-skills` (`MIT`) و`nexu-io/motion-anything` (`v0.1.0`, `Apache-2.0`) و`sudadom/arabic-motion-graphics-skill` (`MIT`) و`SultanAlfaifi/mashhad-video` (`v1.2.0`, `MIT`) و`Uiverse.io` (`MIT`).
- **ترخيص المستودع:** مرخص بموجب رخصة [**Apache License 2.0**](LICENSE).
