---
gate_id: gate_2_motion_physics
stage: "Pre-Compile Motion Routing & Post-Render Kinetic Forensic Audit (GATE 1B + Gate S1 + Gate M + F2L Guard)"
blocking: true
---

# GATE 2: PHYSICAL REALISM (GATE 1B), PRE-VFX `GATE S1`, `GATE M` SPEECH LOCK & ANTI-`minterpolate`

## 1. الغرض الهندسي
القضاء الجذري على ظاهرة "الصور المتحركة شكلياً" (`Ken Burns / Static Pan`)، وتضاعف الأسلحة الناتج عن فلتر `CPU minterpolate`، وحركة الشفاه الشبحية غير المتزامنة (`Phantom Talking`)، وقفزات `F2L` بين الزوايا المختلفة.

## 2. فحص ما قبل التوليد (Pre-Generation Routing Audit)
يرفض الموجه البرمجي (`scripts/router_cli.py validate`) جدول الـ EDL في الحالات التالية:
1. **غياب الفعل ورد الفعل الفيزيائي:** يجب أن يحتوي `motion_physics_spec.subject_action` على فعل حركي ملموس، وأن يحتوي `environment_reaction` على أثر فيزيائي مقابل في البيئة.
2. **حظر التحريك الشكلي للكاميرا (`is_static_pan_rejected: true`):** يُمنع كتابة أوامر من نوع `Slow zoom in on character standing still`.
3. **إلزامية مسار الأكشن المحلي (`Gate S Combat Enforcement`):** في مسار `08_action_scifi_vfx`، أي لقطة اشتباك أو مطاردة أو تصادم فيزيائي سريع يجب أن تُوجَّه إلى `adapters/comfy_wan_kinetic.md` (`Wan 2.2 I2V`) أو تُبنى بتحريك `3D` حقيقي في `adapters/blender_3d_stage.md`.
4. **حظر `CPU FFmpeg minterpolate` في المسارات السينمائية:** يُرفض أي استخدام لفلتر `minterpolate` في مساري `07_cinema_short_films` و`08_action_scifi_vfx`؛ التزم بمعدل **`24fps`** الأصلي أو `RIFE` العصبي.
5. **إعلان نمط الكلام (`Gate M — speech_mode`):** تُعلن كل لقطة سينمائية `speech_mode` (`offscreen_narrator` | `mos_silent_action` لحقن حارس الفم المغلق، أو `onscreen_character_dialogue` لمسارات مزامنة الشفاه الصوتية فقط).

## 3. الفحص الجنائي الفعلي بعد التوليد (Post-Render Pixel & Physics Audit)
قبل دمج أي طبقات `VFX without CG` (مطر، شرر، تحبب)، يُمرر المقطع الخام في `03_Raw_Generations_and_3D/` تلقائياً عبر `scripts/router_cli.py run-gates` لخوض الفحصين البرمجيين:
- **Stage `S1` (`audit_raw_clip_pre_vfx_optical_flow`):** فصل حركة الكاميرا العالمية (`Affine RANSAC`) عن الحركة الحقيقية غير الأفينية (`Non-Affine Residual Flow`) + رصد تمزقات الزوايا السوداء (`Mid-Clip Black-Corner Tear`).
- **Stage `M` (`audit_character_mouth_speech_lock`):** رفض حركة الفك/الشفاه الشبحية في اللقطات الصامتة أو التي يرويها معلق خارج الكادر.
  - **ملاحظة الحركة السريعة (Action Translation Guard):** عند اندفاع الشخصيات أو التفاف الكاميرا/الأمواج عبر صندوق `mouth_roi_norm` الثابت في لقطات `offscreen_narrator` / `mos_silent_action`، يُلزم إجراء مشاهدة بصرية مباشرة كاملة للمقطع عبر `read_file` للتحقق من إغلاق الفم فعلياً وتوثيق النتيجة بشفافية في سجل `gate_m_visual_qa_ledger.json` دون تعديل ملف الفحص الآلي الخام `.gate_m.json`.
- **حارس `F2L` (`audit_f2l_keyframe_spatial_continuity`):** تقييد `WanFirstLastFrameToVideo` بلقطات الكاميرا الواحدة المتصلة إضاءةً وموقعاً.
- **المراجعة البصرية (`GATE 1B`):** حفظ الكتلة والزخم، الجاذبية ونقاط التماس، استمرارية محور `180°`، وانعدام التجمّد في نهاية المقطع (`Zero Tail-Freeze`).

## 4. شرط الإغلاق البرمجي في الـ EDL
بعد اجتياز المقطع الخام للفحصين `Gate S1` و`Gate M`، يُحدَّث الحقل:
`"gates_check": { "kinetic_motion_gate_2": true }`
