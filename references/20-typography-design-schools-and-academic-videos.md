# Arabic & Bilingual Typography Linter, 50 Design Schools, 4-Layer Cognitive Director & Academic Project Videos (`v11.0.0`)

## 1. Structured Typography & Creative Skill-Upgrade Plan

`cineflow-ai-studio` (`v11.0.0`) integrates deterministic Arabic/RTL shaping rules, kinetic typography engineering, **50 visual design schools**, a **4-layer Cognitive Director** (`70/20/10` Global Style Lock + Hard Conflict Matrix), the **43-font Arabic Studio Vault** (`29` bundled `SIL OFL 1.1` `.ttf` fonts + `14` optional local licensed fonts with `open_fallback_slug` mapping), and the new **`academic-project-videos`** ecosystem skill (`16:9` & `9:16`).

### 1.1 Core Typography & Motion Engineering Rules (`scripts/typography_engine.py`)
1. **12-Rule Shaping-Aware Arabic/RTL Linter (`lint_arabic_typography_code` / `lint_package.py typo-lint`):**
   - Gated automatically on script/context presence (`[\u0600-\u06FF]`, `dir="rtl"`, `lang="ar"`, `:lang(ar)`); pure-Latin files pass cleanly without false positives.
   - Enforces: `AR_LETTER_SPACING_NONZERO` (`letter-spacing: 0`, zero Tailwind `tracking-*`), `AR_WORD_BREAK_ALL` (forbids `word-break: break-all` / `overflow-wrap: anywhere`), `AR_LIGATURE_DISABLED` (keeps `calt/liga/rlig/init/medi/fina` enabled), `AR_TIGHT_LINE_HEIGHT` (`>= 1.5` web / `>= 1.35` video), `AR_SMALL_FONT_SIZE` (`>= 16px` web / `>= 44px` video), `AR_TEXT_TRANSFORM_CASE`, `AR_BIDI_OVERRIDE` (forbids `unicode-bidi: *-override` / `<bdo>`), `AR_VERTICAL_WRITING_MODE`, `AR_STRAY_ZWNJ` (flags literal `U+200C` inside cursive runs), `AR_CHAR_SPLIT_ANIMATION` (forbids `.split('')` / `SplitText chars` without ZWJ/clip-masking), `AR_LATIN_ONLY_FONT_STACK` (requires an Arabic-capable allowlist family and excludes `Rubik` which lacks Arabic glyphs), and `AR_MISSING_RTL_DIR`.
2. **BiDi Equation, Metric & Range Isolation (`scripts/arabic_helpers.py`):**
   - Wrap Latin equations (`Q = m * c * dT`, `E = mc^2`), `p`-values (`p < 0.05`), units (`96.4%`, `14.2 ms`, `-14.0 LUFS`), URLs/DOIs, and `@handles` in `<bdi dir="ltr">...</bdi>` (HTML) or Unicode `LRI..PDI` (`\u2066..\u2069`) inside outer `RLE..PDF` (`\u202B..\u202C`) in ASS/SRT so RTL layout never reverses mathematical operators or numeric ranges.
   - Validate Kashida (`U+0640`) placement via `validate_kashida_string` so tatweels are inserted strictly after forward-connecting letters and never inside frozen/sacred tokens (`الله`, `لا`).
3. **6 Arabic-Safe Kinetic Reveal Recipes & 10 Canonical Motion Moves:**
   - Recipes: `mask_line_rise`, `rtl_word_by_word`, `clip_path_rtl_wipe`, `blur_focus_pull`, `kashida_connector_stretch`, and `typewriter_clip_mask` (all using `cubic-bezier(0.16, 1, 0.3, 1)`, `<= 800ms` total reveal, `aria-label` + `aria-hidden="true"` fragments, and `@media (prefers-reduced-motion: reduce)` fallbacks).
   - 10 Canonical Motion Moves: `Rise`, `Pop` (`back.out(2.5)`), `Count-up`, `Checklist tick`, `Typewriter` (clip-mask), `Slide-in`, `Blur-in`, `Punch-in 1.15x`, `Reframe`, and `Bar fill`.
   - Acoustic foley discipline: prohibit harsh whoosh SFX on gentle UI cards and preserve a `60ms` clean hero-hit breath pocket on impact beats.

---

## 2. Web Standards & Pedagogical Research Citations

1. **W3C Arabic Layout Requirements (`alreq`) & CSS Logical Properties (`css-logical-1`):**
   - Cursive Arabic joining (`init`/`medi`/`fina`/`isol`) relies on continuous shaping buffers; non-zero `letter-spacing`, per-character DOM splits (`<span>` per letter without `U+200D` ZWJ), or `word-break: break-all` breaks glyph shaping.
   - Use CSS logical layout properties (`margin-inline-start`, `padding-inline-end`, `text-align: start`) and `<bdi dir="ltr">` isolation for embedded STEM expressions and numerals (`UAX #9` Unicode Bidirectional Algorithm).
2. **W3C WCAG 2.2 AA Accessibility & Motion Safety:**
   - Maintain luminance contrast ratios **`>= 4.5:1`** for normal text and **`>= 3.0:1`** for large display text (`>= 24px` or `>= 18.67px` bold), verified deterministically by `check_wcag_contrast(fg_hex, bg_hex, is_large_text=...)`.
   - Always emit `@media (prefers-reduced-motion: reduce)` overrides for web/HTML5 motion decks.
3. **Richard Mayer's Cognitive Theory of Multimedia Learning (6 Operational Principles):**
   - **Segmenting:** Break lessons and technical explainers into `15–30s` chapters (proportionally scaled for demos) with `0.3–0.6s` clean transitions.
   - **Redundancy & Modality:** Keep on-screen stage cards concise (`<= 8` words/card); deliver full explanatory sentences via voiceover and synced captions rather than verbatim text walls.
   - **Spatial & Temporal Contiguity:** Anchor labels directly adjacent to diagram/chart nodes and highlight active elements synchronously with narration.
   - **Coherence & Signaling:** Strip decorative clutter, restrict each video to `<= 2` Arabic font families, and maintain persistent chapter breadcrumbs.

---

## 3. 50 Design Schools & 4-Layer Cognitive Video Director

### 3.1 The 50 Visual Design Schools Across 7 Families (`DESIGN_SCHOOLS_50`)
Every school in `scripts/typography_engine.py` defines bilingual naming (`name_en`, `name_ar`), curated 3-color `palette_hints`, `arabic_font_pairing` (including `open_fallback_headline` and `open_fallback_body`), and compatible/incompatible video styles:
1. **`depth_texture_3d` (01–09):** `skeuomorphism`, `glassmorphism`, `neumorphism`, `claymorphism`, `spatial_ui`, `isometric_design`, `low_poly`, `paper_cutout`, `liquid_chrometype`.
2. **`grids_minimalism_systems` (10–18):** `flat_design`, `material_design`, `fluent_design`, `bento_grid`, `swiss_style`, `minimalism`, `bauhaus_style`, `modular_design`, `monochromatic`.
3. **`brutalist_edgy_chaotic` (19–25):** `raw_brutalism`, `neo_brutalism`, `anti_design`, `acid_graphics`, `maximalism`, `glitch_art`, `grunge_style`.
4. **`retro_vintage_nostalgia` (26–36):** `y2k_aesthetic`, `frutiger_aero`, `vaporwave`, `synthwave_outrun`, `memphis_design`, `psychedelic`, `mid_century_modern`, `art_deco`, `art_nouveau`, `pixel_art`, `risograph_halftone`.
5. **`futuristic_scifi_punks` (37–40):** `cyberpunk`, `solarpunk`, `steampunk`, `hud_fui`.
6. **`lighting_atmospheric` (41–44):** `aurora_ui`, `dark_mode_oled`, `duotone`, `holographic_iridescent`.
7. **`editorial_kinetic_illustrative` (45–50):** `kinetic_typography`, `scrollytelling`, `editorial_magazine`, `corporate_memphis`, `hand_drawn_doodle`, `surrealism_dada_collage`.

### 3.2 4-Layer Cognitive Director (`route_4layer_cognitive_director` / `director-style-route`)
1. **Layer 1 — Intent-to-Style Router:** Maps brief + platform + goal across the 8 machine-readable video styles (`cinematic_film_look`, `motion_graphics_kinetic_typography`, `documentary_handheld_vlog`, `3d_animation_stylized_art`, `clean_minimalist`, `high_paced_retention_edit`, `mixed_media`, `retro_vhs_vintage`) + 1 design school.
2. **Layer 2 — Prompt Token Engine:** Emits positive camera/lighting/texture tokens and merged `negative_constraints`.
3. **Layer 3 — Quantified Editing Parameters:** Locks `fps`, `shot_duration_sec`, `pattern_interrupt_sec`, `easing_curve`, and `audio_directives` (`-14.0 / -14.4 LUFS`).
4. **Layer 4 — `70/20/10` Global Style Lock, Hard Conflict Matrix & 5-Check Self-QA Rubric:**
   - **Blend Ratio:** `70% base_visual + 20% editing_pacing + 10% design_school_accent`.
   - **Hard Conflict Matrix (`HARD_CONFLICT_VIOLATION`):** Automatically blocks contradictory combinations such as `cinematic_film_look x high_paced_retention_edit`, `clean_minimalist x acid_graphics`, `retro_vhs_vintage x glassmorphism/spatial_ui`, or `documentary_handheld_vlog x art_deco`.
   - **5-Check Self-QA Rubric:** `time_budget`, `visual_continuity`, `negative_leak`, `audio_visual_sync`, `execution_readiness`.

---

## 4. Academic & University Project Videos (`academic-project-videos` & `route_17_academic_project_video`)

### 4.1 Four Pedagogical Modes & Dual Format Geometry (`16:9` & `9:16`)
- **Modes:** `school_presentation` (with `4–6s` retrieval quiz thinking interval), `graduation_capstone` (Hook & Problem -> System Architecture -> Implementation & Live Metrics -> Impact -> References), `research_explainer`, and `stem_formula_walkthrough` (deterministic code/vector formulas — never AI-hallucinated math text).
- **`16:9` (`1920×1080`, `30 fps`):** Persistent Top Chapter Header (`Y ∈ [40, 140]`), Main Diagram/Chart/Split Stage (`Y ∈ [165, 835]`), Lower-Third RTL Caption Strip (`Y ∈ [860, 1020]`).
- **`9:16` (`1080×1920`, `30 fps`):** Optical Center `X = 510` (`X ∈ [105, 915]`), Hook Banner (`Y ∈ [276, 540]`), Focal Diagram/Formula Card (`Y ∈ [560, 1120]`), Synced Study Captions (`Y ∈ [1140, 1480]`, `>= 68px` sentence / `>= 104px` bursts).
- **Bundled Repo Mirror:** [`ecosystem/academic-project-videos/SKILL.template.md`](../ecosystem/academic-project-videos/SKILL.template.md) and [`ecosystem/academic-project-videos/scripts/academic_video_engine.py`](../ecosystem/academic-project-videos/scripts/academic_video_engine.py) (materialized to `~/.gemini/config/skills/academic-project-videos/SKILL.md` via `scripts/sync_ecosystem_skills.py` for zero skill-name collisions).

### 4.2 Zero-Collision 13-Skill Delegation & Quality-First Cloud Creative Trinity Guardrails
- **13 Delegated Skills:** `manim-composer`, `manimce-best-practices` (STEM math), `beautiful-mermaid` (architecture diagrams), `d3-viz`, `chart-animation`, `animated-infographic` (charts & KPIs), `frametell-story-pages`, `arabic-html-presentation`, `slideshow` (story pages & slides), `course-editor`, `explainer-producer`, `explainer-video` (lesson pacing & scripts), and `hyperframes` (HTML-to-MP4 rendering).
- **Quality-First & QA Contract (`RULE #3`):** Use deterministic vector engines (`Manim`, `Mermaid`, `D3`, `Chromium RGBA`) strictly for accurate STEM formulas, charts, and diagrams, while executing cinematic visuals, voiceover, and music directly on the **Flagship Cloud Creative Trinity** (`Google Flow`, `Flow Music Lyria 4`, `Google AI Studio`) autonomously without stalling standard projects on `GATE 2` (reserve `estimate-gate2` confirmation strictly for abnormal bulk sweeps exceeding `15+` paid video clips). Every rendered `.mp4` is audited with `ffprobe`, `ebur128` (`-14.0 / -14.4 LUFS`, `TP <= -1.5 dBTP`), full-resolution keyframe inspection, and `0.65x` (`atempo=0.65`) Arabic phoneme verification.

```bash
# CLI & MCP Quickstart (v11.0.0)
python scripts/lint_package.py typo-lint --file path/to/scene.html --context video --json
python scripts/lint_package.py director-style-route "مشروع تخرج ذكاء اصطناعي 16:9" --platform 16:9 --school swiss_style
python scripts/lint_package.py academic-plan --mode graduation_capstone --format 16:9 --lang ar --out out/academic_plan.json
python scripts/lint_package.py privacy-scan
python scripts/lint_package.py sync-ecosystem --dry-run
```
