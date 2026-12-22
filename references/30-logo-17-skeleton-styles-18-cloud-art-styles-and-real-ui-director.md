# Reference 30 — 17-Style SVG & Arabic Calligraphic Logo Skeletons, 18 Cloud Art Styles & `route_20_saas_app_demo` Real-UI Director (`v17.0.0`)

Implemented in [`scripts/logo_skeleton_and_art_styles_engine.py`](../scripts/logo_skeleton_and_art_styles_engine.py), backed by [`resources/logo_17_styles_registry.json`](../resources/logo_17_styles_registry.json) and [`resources/art_styles_18_registry.json`](../resources/art_styles_18_registry.json).

## 1. Arabic Calligraphic Skeleton Extraction (`Zhang-Suen` + `RTL Dijkstra`)
- Parses SVG `<path>`, `<line>`, `<polyline>`, `<polygon>`, `<rect>`, and `<circle>` into polylines, rasterizes onto a binary grid, runs **Zhang-Suen centerline thinning**, and orders connected components via **RTL rightmost-first (`max X -> min X`) Dijkstra traversal** with Ramer-Douglas-Peucker simplification.
- Enforces Arabic calligraphic reveal order: connected primary strokes draw right-to-left first, followed by dots (`nuqat`) and diacritics last.

## 2. 17 Logo Animation Archetypes (`L01..L17`) & 6 `Nano Banana 3` Mockups
- Covers `L01_line_draw` through `L17_living_brand_canvas` including `L02_arabic_calligraphic_handwriting` and `L08_alpha_broadcast_stinger` (`ProRes 4444` `yuva444p10le` / `VP9 yuva420p` transparent alpha commands).
- Ships `6` `Nano Banana 3` `2K` studio mockup prompt templates (`phone_green_screen_key` with `#00FF00` screen key, `streetwear_hoodie_embroidery`, `textured_business_cards`, `urban_wheatpaste_poster`, `blind_deboss_paper`, `studio_desk_notebook`).

## 3. 18 Flagship Visual & Editorial Art Styles (`Cloud Creative Trinity`)
- Maps `10` motion systems (`oled_keynote_precision`, `cartographic_expedition_map`, `archival_newspaper_cutout`, `kinetic_swiss_data_grid`, `blueprint_schematic_hud`, `warm_editorial_paper_desk`, `luxury_chiaroscuro_monolith`, `split_screen_triptych_pulse`, `glass_ui_spatial_stage`, `dual_exposure_silhouette_vessel`) and `8` editorial illustration styles (`editorial_risograph_infographic`, `linocut_woodcut_engraving`, `sumi_ink_watercolor_wash`, `isometric_architectural_cross_section`, `vintage_botanical_etching`, `chalkboard_academic_diagram`, `gouache_storybook_cinema`, `high_contrast_noir_graphic`) to `DESIGN_SCHOOLS_50` and Flagship Cloud Creative Trinity (`Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1`).

## 4. `route_20_saas_app_demo` — Real-UI Order of Truth
- **Tier 1 (Preferred):** Real `2x` DPR captures with verified `SHA-256` provenance.
- **Tier 2:** Live local HTML DOM capture.
- **Tier 3:** Explicitly labeled conceptual schematic — NEVER fake wireframe boxes pretending to be real UI.
- Enforces asymmetric `1:2` cursor arrival-to-dwell physics, `PressTarget` `0.96` tactile press scale, `PhonePro` / desktop framing, and `ACTION_ZOOM` focal framing.

## 5. CLI & MCP Invocation
- CLI: `python scripts/lint_package.py logo-animate-plan --svg brand.svg --style L02_arabic_calligraphic_handwriting --alpha --out out/logo_plan.json`
- CLI: `python scripts/lint_package.py art-style-route --brief "SaaS app launch showcase" --art-style oled_keynote_precision --out out/art_route.json`
- MCP Tools: `cineflow_logo_skeleton_and_17styles` (`#40`), `cineflow_route_18_art_styles_and_ui_demo` (`#41`).
