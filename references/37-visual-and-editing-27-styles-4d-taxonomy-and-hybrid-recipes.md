# Reference #37 — 27-Style 4D Visual & Editing Taxonomy, Anti-Monotony Stage-3 Composer & Hybrid Recipes (`CineFlow AI Studio v18.6.0`)

## 1. Why the 4D Taxonomy Exists (`Anti-Monotony Stage-3 Case-B Law`)
Standard automated look-development often collapses into one repetitive dark-slate/gold rounded-pill UI look across unrelated videos. `CineFlow AI Studio v18.6.0` eliminates that monotony by introducing a **27-style, 5-category, 4-dimensional (`4D`) registry** (`resources/visual_and_editing_styles_27_registry.json`) and deterministic router (`scripts/visual_styles_27_director.py`), wired directly into `scripts/video_design_sheet_engine.py`, `scripts/lint_package.py` (`style-taxonomy-route`), and MCP tool **#52** (`cineflow_route_27_visual_editing_styles`).

Every routed style locks **4 dimensions simultaneously**:
1. **Graphic Materiality & Surface Texture (`dimension_1_graphic_materiality`)**: Torn cotton paper with masking tape (`collage_mixed_media`), thick black borders + zero-blur hard offset shadow + halftone dots (`pop_art` / `brutalism`), sharp `0px` geometric grids (`bauhaus` / `art_deco`), frosted optical glass (`glassmorphism`), monoline strokes (`line_art`), and mathematically verified `60-30-10` `WCAG AAA >= 7.0:1` palettes.
2. **Video Motion & FPS Cadence (`dimension_2_motion_and_fps`)**: `8–12fps` stop-motion cutouts or `12fps` Two's glowing neon scribbles over `30fps` footage, `24fps` Super 8 optical film vs `30/60fps` VHS magnetic video, `SVG pathLength` trim paths, or `60fps` spring UI motion — composed cleanly with one of the **4 video-exclusive editing engines**.
3. **Bundled Vault Arabic/Latin Typography (`dimension_3_typography_vault`)**: Every style pairs `<= 2` Arabic families strictly from `ARABIC_CAPABLE_FONTS_ALLOWLIST` (zero `Rubik`) + one `<bdi dir="ltr">` Latin/numeric font from `LATIN_HYBRID_OFL_FONTS`, restricting expressive display fonts (`Rakkas`, `Lalezar`, `Marhey`, `Aref Ruqaa`, `Gulzar`) to short `2–5` word Hero/Chapter titles while keeping rapid `<= 50ms` Tri-Lock karaoke in crisp legible faces (`Cairo`, `IBM Plex Sans Arabic`, `Readex Pro`, `Mada`, `Tajawal`).
4. **Matched `peak_ms` Foley SFX & `Lyria 4` Musical Genre (`dimension_4_audio_and_sfx`)**: Every style binds real `event_id` stems from `resources/tactile_foley_42_catalog.json` and a matched `Lyria 4 48kHz` instrumental brief (`RULE #3`).

---

## 2. Complete 5-Category × 27-Style Index

| Category (`5`) | Style IDs (`27` Total) | Primary Execution Routing |
|---|---|---|
| **`artistic_and_vintage` (`7`)** | `collage_mixed_media`, `retro`, `vintage`, `pop_art`, `bauhaus`, `art_deco`, `surrealism` | `PhotoCraft` + `VectorCraft` + `AniCraft` / `LightCraft` / **`Google Flow` (`surrealism`)** |
| **`modern_and_digital` (`7`)** | `minimalism`, `brutalism`, `cyberpunk`, `vaporwave`, `glitch_art`, `glassmorphism`, `neumorphism` | `Remotion` + `HyperFrames` + `FigCraft` + `EffectCraft` / **`Google Flow` (`cyberpunk`)** |
| **`illustration_and_dimensional` (`5`)** | `flat_design`, `3d_and_claymorphism`, `isometric`, `line_art`, `pixel_art` | `VectorCraft` + `AniCraft` / **`Google Flow NB3 + Omni 1.2` (`3d_and_claymorphism`, `isometric`)** |
| **`expressive_and_gritty` (`4`)** | `grunge`, `street_art_graffiti`, `typographic`, `psychedelic` | `VectorCraft` + `AniCraft` (`12fps` scribble) + `Remotion` / **`Google Flow` (`psychedelic`)** |
| **`video_exclusive_editing_styles` (`4`)** | `hyperlapse_timelapse`, `match_cut`, `speed_ramping`, `faceless_broll_montage` | Composed orthogonally onto any compatible visual style (`FFmpeg` + `FilmCraft` + `faster-whisper`) |

---

## 3. Formal Zero-Conflict Firewall Invariants
1. **Case-A Client Sheet Supremacy**: When `sheet_mode="attached_client_sheet_case_a"`, automatic taxonomy recommendations are disabled so client specs are obeyed `100%` with zero bleed.
2. **Strict Retro Separation (`retro != vintage`)**: `retro` (`VHS/Hi8 30/60fps` + scanlines + tape hiss) can NEVER be blended with `vintage` (`Super 8/16mm 18/24fps` + organic grain + projector whir).
3. **`RULE #3` Cloud Creative Trinity Mandate**: `3d_and_claymorphism`, `surrealism`, `cyberpunk`, `isometric`, and `psychedelic` flag `cloud_trinity_required: true` — generative 3D/worlds MUST run on `Google Flow` (`Nano Banana 3` + `Omni 1.2` / `Veo 3.1`) and scores on `Lyria 4 48kHz`, never primitive `Three.js` geometry or `math.sin` audio.
4. **`I5` Genre Eligibility**: Expressive/gritty styles (`brutalism`, `pop_art`, `glitch_art`, `street_art_graffiti`, `psychedelic`, `vaporwave`) are hard-banned in `sacred_elegy_or_khutbah`, `academic_stem_capstone`, and `narrative_cinema_drama`.
5. **Top-3 Contrasting Stage-3 Menu**: `recommend_top3_contrasting_styles()` guarantees 3 options drawn from **3 distinct categories** so users always see genuinely distinct art directions before Stage-4 cutting.

---

## 4. CLI & MCP Tool #52 Usage
```bash
# Route a brief and inspect 3 contrasting Stage-3 visual directions
python scripts/lint_package.py style-taxonomy-route --brief "High-energy outdoor craft festival coverage" --genre cultural_event_coverage --recommend-top-3

# Validate and compile a hybrid style (Collage x Street Art Scribble x Speed-Ramping) into Stage-3 Design Sheet
python scripts/lint_package.py design-sheet --brief "Outdoor youth craft showcase" --style-id collage_mixed_media --secondary-style street_art_graffiti --editing-style speed_ramping --format 9:16 --require-approval --out-dir out/00_Design_Sheet
```
- **MCP Tool #52 (`cineflow-craft-mcp`)**: `cineflow_route_27_visual_editing_styles` (`brief`, `style_id`, `secondary_style_id`, `editing_style_id`, `genre`, `sheet_mode`, `recommend_top_3`, `list_category`).
