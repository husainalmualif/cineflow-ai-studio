# محرك الأفلام الطويلة، استمرارية الـ 180 درجة، التركيب العمقي `2.5D` وجسر `Blender 5.3 Matchmove` (`v22.0.0`)

> **النطاق المعزول (`Profile Isolation — Guardrail #2`):** يُفعَّل هذا المرجع حصرياً في مسارات السينما الروائية، الأكشن والخيال العلمي، استعراض المنتجات ثلاثي الأبعاد، والوثائقيات السينمائية/الملحمية (`Profiles 02, 07, 08, 09, 12`) ويُحجب في الريلز والإعلانات السريعة لمنع تلوث السياق. المحرك التنفيذي المستقل: `scripts/feature_film_3d_compositor_and_blender_bridge.py`.

## 1. محلل السيناريو السينمائي المفتوح ثنائي اللغة (`Unlimited Bilingual Fountain Screenplay Engine`)

يكسر المحرك سقف الـ `16` لقطة التقليدي ليدعم الأفلام القصيرة، الحلقات الدرامية (`45` دقيقة)، والأفلام الروائية الطويلة (`100+` مشهد ومئات اللقطات):

1. **تحليل صيغة `Fountain` بالعربية والإنجليزية (`parse_fountain_screenplay`):**
   - يدعم ترويسات المشاهد القياسية: `INT.` / `EXT.` / `INT./EXT.` / `I/E.` والترويسات العربية: `داخلي -` / `خارجي -` / `داخلي/خارجي -` / `مشهد 1:`، وتقسيم الفصول `# ACT I` / `# الفصل الأول`.
   - يفكك كتل الشخصيات، الإرشادات الأدائية بين قوسين (`Parentheticals`)، الحوارات المنطوقة، فقرات الحركة البصرية، والانتقالات الدرامية، مع ربط كل موقع تلقائياً بمرساة `@LOC_<SET>` متوافقة مع نظام `4-Method Location Lock` في `Google Flow`.
   - يولّد تغطية كاميرا سينمائية متعددة اللقطات لكل مشهد (`Establishing Wide` ➔ `OTS Dialogue A/B` ➔ `Kinetic Medium / CU`) مع توجيه تلقائي بين `flow_omni_scenebuilder` (لمشاهد الحوار المتزامن مع الشفاه `Gate M`) و`comfy_wan_kinetic` / `Blender 5.3` (لمشاهد الحركة الصامتة والمعارك).

## 2. رسم الاستمرارية الدرامية، معادلة خط الـ 180 درجة، وجدول الإنتاج (`Scene Graph, 180° Axis Solver & Stripboard`)

1. **آلة حالة الاستمرارية عبر الفيلم (`build_feature_continuity_scene_graph`):**
   - تتعقب لكل شخصية عبر أيام القصة (`story_day`): قفل الأزياء (`@Character_DayXX_Wardrobe_Lock`)، الأدوات المحمولة (`held_props` مثل سيف، فانوس، مفتاح، مخطوطة)، والحالة الفيزيائية (`rain_soaked`, `dust_weathered`, `wounded`) مع رصد القفزات الضوئية غير المبررة في المشاهد المستمرة (`CONTINUITY_TIME_OF_DAY_JUMP`).
2. **الحلّال الرياضي لخط العمل `180°` وقاعدة الـ `30°` (`audit_180_degree_axis_and_eyeline`):**
   - يحسب متجه خط العمل $\vec{L} = B - A$ بين الشخصيتين وإشارة الضرب الاتجاهي لموقع الكاميرا أو زاوية السمت (`camera_azimuth_deg`).
   - يرصد فوراً أي انقلاب في اتجاه النظر (`CONTINUITY_180_AXIS_CROSS`) إذا انتقلت الكاميرا من الجهة الموجبة (`+1`) إلى السالبة (`-1`) عبر قطع مباشر دون **لقطة جسر محايدة** (`neutral_on_axis`, `overhead_birds_eye`, `continuous_orbital_move`, `cutaway_insert`).
   - يفرض **قاعدة الـ 30 درجة (`CONTINUITY_30_DEGREE_JUMP_CUT`):** يمنع القطع المباشر بين لقطتين لنفس الشخصية بفرق زاوية `< 30°` وتغيّر عدسة `< 25%`.
3. **لوحة الإنتاج المجمّعة والأنيماتيك (`compile_feature_stripboard_and_animatic`):**
   - تجمّع المشاهد المتفرقة التي تشترك في نفس الموقع والإضاءة (`location_anchor + int_ext + time_of_day`) في جدول تصوير موحّد (`Production Stripboard`) لتقليل تبديل المواقع، وتصدر ملف `02_shotlist_edl.json` و`06_package.json` جاهزين للتصدير الفوري إلى `DaVinci Resolve` و`OpenTimelineIO 6-Track`.

## 3. التركيب البصري العمقي `2.5D Z-Depth + Light-Wrap` والتثبيت المستوي رباعي النقاط (`Planar Corner-Pin`)

1. **الاحتجاب العمقي مع التفاف الضوء الحافي (`compile_zdepth_occlusion_and_lightwrap_filtergraph`):**
   - يدمج الطبقات البصرية أو الثلاثية الأبعاد أو النصوص السينمائية **خلف** الممثلين في المقدمة باستعمال خريطة العمق `Z-Depth` عبر `FFmpeg maskedmerge`.
   - يولّد حلقة **التفاف ضوئي بصري (`Optical Edge Light-Wrap`)** تستخلص حافة العنصر الأمامي وتشتت إضاءة الخلفية برقة حول الحواف كي ينصهر العنصر المركّب عضوياً في إضاءة اللقطة، مع قفل صارم للزمن والألوان (`settb=1/fps,setpts=N/(fps*TB),setsar=1`, `BT.709`, وسقف `<= 3` طبقات VFX متزامنة).
2. **التثبيت المنظوري رباعي الزوايا (`compile_planar_corner_pin_hud_filtergraph`):**
   - يتحقق رياضياً من تحدّب المضلع الرباعي (`Convex Quad Area & Winding Check`) لرفض أي زوايا متقاطعة قبل التشغيل، ثم يبني مصفوفة `FFmpeg perspective` (`sense=destination:interpolation=cubic`) لتثبيت الشاشات والواجهات الهولوغرافية واللافتات العربية مع عزل الأرقام والرموز اللاتينية تلقائياً بوسم `<bdi dir="ltr">`.

## 4. جسر تتبع الكاميرا ثلاثي الأبعاد `Blender 5.2 LTS / 5.3` وتمرير `16-bit DWAA OpenEXR`

يبني `compile_blender53_matchmove_and_exr_bridge` سكربت `bpy` نظيفاً ومفحوصاً آلياً ضد جميع قواعد **`B1..B7`**:
- **دقة التتبع السينمائية:** يشترط خطأ حل كاميرا **`solve_error_px < 0.30px`** ومصراع ضبابية حركة سينمائي `180°` (`scene.render.motion_blur_shutter = 0.5`).
- **واجهة `Blender 5.0–5.3` الأصيلة حصراً:** يربط منحنيات الكاميرا المحلولة عبر `Slotted Action channelbags` (`anim_utils.action_get_channelbag_for_slot`)، ويستورد أصول `.glb/.usd/.abc` ومشاهد **`5.3` Gaussian Splats (`.ply`/`.spz`)** مع حصانة كاملة من `transform_apply`، ويفعّل أرضية `is_shadow_catcher = True`.
- **تمرير `16-bit Half-Float DWAA Multi-Layer OpenEXR` + `Cryptomatte`:** يبني شجرة التركيب عبر `scene.compositing_node_group` + `NodeGroupOutput` + `file_output_items` (`Combined`, `Depth`, `Mist`, `Vector`, `Shadow Catcher`, `CryptoObject00`) مع وثيقة تسليم خطية لـ `OTIO Track V2` تمنع تطبيق `AgX` مرتين (`Zero Double-AgX Trap`).

## 5. أوامر التشغيل المباشرة (`CLI`)

```bash
# 1. تحليل سيناريو Fountain طويل وبناء رسم الاستمرارية ولوحة Stripboard وملف EDL
python scripts/lint_package.py feature-cinema-3d --action fountain --script-file screenplay.fountain --aspect-ratio 2.39:1 --out-edl out/02_shotlist_edl.json

# 2. توليد فلتر الاحتجاب العمقي 2.5D Z-Depth مع التفاف الضوء Light-Wrap
python scripts/lint_package.py feature-cinema-3d --action zdepth-vfx --aspect-ratio 2.39:1 --fps 24 --depth-threshold 148

# 3. تثبيت واجهة أو شاشة منظورية رباعية النقاط مع عزل <bdi dir="ltr">
python scripts/lint_package.py feature-cinema-3d --action planar-pin --corners-json "{\"top_left\":[420,180],\"top_right\":[980,210],\"bottom_left\":[405,540],\"bottom_right\":[995,520]}" --hud-text "القطاع B7 - سرعة 240 km/h"

# 4. توليد جسر Blender 5.3 Matchmove + Shadow Catcher + 16-bit DWAA Multi-Layer EXR
python scripts/lint_package.py blender-25d-studio --mode matchmove_exr_bridge --aspect-ratio 2.39:1 --solve-error-px 0.22
```
