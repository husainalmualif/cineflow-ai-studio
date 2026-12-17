# Depth-Composited Reels, Song2MV, Huashu Launch Films, 43-Font Arabic Studio Vault & Multi-MCP Ecosystem (`v11.0.0`)

## 1. Zero-Collision 11-Plugin Video, Motion & Academic Ecosystem (`382+` Active Skills)

`cineflow-ai-studio` (`v11.0.0`) orchestrates **11 specialized video/motion plugins** plus bundled standalone ecosystem skills (`academic-project-videos` `v1.0.0` & `psychological-metaphor-reels` `v2.1.0`) with **0 duplicate `SKILL.md` names**:

1. **`beat-sync-suite` (`8` skills):** `beat-sync-edit`, `beatsync-engine`, `song2mv` (code-drawn beat-synced music & lyric videos), `capcut-reels` (CapCut Desktop MCP draft pipeline), `ffmpeg-skill` (local Python stdlib + FFmpeg 6.1+ editor), `video-agents-atlas` (`890+` effect/workflow recipes + `662` graded video toolkits), `audio-ducking`, `caption-styling`.
2. **`arabic-creator-motion` (`11` skills):** `arabic-motion-graphics` (RTL Remotion & HTML+GSAP), `hojas-studio` (Hojas Studio 4.70 live timeline, Paper & Al-Daheeh styles, 10 motion templates, `identity.md`), `arabic-typography-fonts` (43-file Arabic studio font vault), plus 8 Arabic Content Studio skills (`arabic-brand-voice`, `arabic-content-producer`, `arabic-culture-guide`, `arabic-hooks-library`, `arabic-seo-distributor`, `content-repurposing`, `arabic-logo-designer`, `arabic-podcast-production`).
3. **`claude-editing-reels` (`22` skills):** `behind-the-person`, `orbit-reel`, `shape-shift`, `trial-reels`, `ranking-list`, `scene-switch`, `picture-stack`, `visual-notes`, `storytelling`, `explainer`, `claude-split-screen`, `tenfold-reel-edit` (3 looks + best-take picker), plus 10 `creator-*` skills.
4. **`openmotion-huashu` (`28` skills + `104` `recipe-catalog/` styles):** `huashu-motion` (launch films + energy-curve QA), `openmotion*` (9 core director skills + 8 art/remix skills + `104` on-demand visual style recipes), plus 10 `motion-skills` (`animated-infographic`, `chart-animation`, `repo-launch-video`, `talking-head-b-roll`, `lower-thirds`, etc.).
5. **`video-ad-editor` (`6` skills, upgraded):** `video-ad-editor`, `montage-video`, `motion-video`, `podcast-video`, `review-video`, `thumbnail-video`.
6. **`b-studio` (`3` skills)**, **`hyperframes` (`15` skills)**, **`video-agent-skills` (`14` skills)**, **`vidmoat-editing-craft` (`58` skills)**, **`openmontage-studio` (`86` skills)**.

---

## 2. Depth-Composited Talking-Head Reels, Song2MV & Huashu Energy Curve

Run deterministic staging plans via CLI or via the `cineflow-craft-mcp` MCP tool `cineflow_depth_reel_plan`:
```bash
python scripts/lint_package.py depth-reel-plan --mode orbit_reel_3d --duration 30 --bpm 110 --cards 5
python scripts/lint_package.py depth-reel-plan --mode song2mv_code_mv --duration 60 --bpm 120
python scripts/lint_package.py depth-reel-plan --mode huashu_launch_film --duration 45 --bpm 124
```

- **3D Orbit Reel (`orbit_reel_3d`):** Cards travel along `(x = cx + Rx*sin(θ), z = Rz*cos(θ))`; cards with `z < 0` composite **behind** the BiRefNet speaker cutout (`z_layer = 1`), while cards with `z >= 0` composite **in front** across the lower chest band (`Y >= 820`, `z_layer = 3`).
- **Behind-the-Person (`behind_the_person`):** Giant `170–230px` `'TS Zunburk VF'` (`900`) headline placed at `Y: 340..760` behind the `1.5px`-feathered speaker mask (`3px` spill desaturation).
- **Trial Reels 3x (`trial_reels_3x`):** Render 3 visually distinct opening 3-second hook styles from the same master audio cut to test retention on Instagram Trial Reels.
- **Song2MV (`song2mv_code_mv`):** Ear-check click-track clips ➔ lyric key-word visual event map ➔ `1:1` character/prop gallery & touch-fit tiles ➔ dual `16:9` & `9:16` verification guarding against the top 3 empirical defect classes (`54%` face-edge framing, `46%` prop/time continuity, `44%` hand/pose anatomy).
- **Huashu Anti-Slide Law (`huashu_launch_film`):** Every film must pass 3 tests: (1) cover the logo — is it uniquely this product? (2) energy-per-second curve (`<=3s` hook ➔ burst ➔ 1 deliberate stop ➔ peak ➔ resolved landing), (3) zero static slide stretches.

---

## 3. Unified 43-File Arabic Studio Typography Vault (`~/.gemini/config/fonts/arabic-studio`)

Query optimal pairings via CLI or via `cineflow_font_pairing` in `cineflow-craft-mcp`:
```bash
python scripts/lint_package.py font-pairing "ريل تراثي عربي عن الخيل والعمارة الأصيلة"
```

- **Vault Scope (`43` Static Font Files — `29` Bundled `SIL OFL 1.1` + `14` Optional Local Licensed):** Preserves all `14` local display/calligraphic fonts (`TS Zunburk VF`, `Lyon Arabic Display`, `Tasees`, `Khalid Art`, `Arslan Wessam`, `DecoType Naskh` 5 cuts, `Urdu Typesetting` 2 cuts, `Guesswhat`) with explicit `open_fallback_slug` mappings (`font_registry.json` `v3.0.0`) and bundles **`29` static SIL OFL 1.1 `.ttf` files** across `15` open Arabic families (`Cairo` `SemiBold/Bold/Black`, `IBM Plex Sans Arabic`, `Alexandria`, `Tajawal`, `Almarai`, `Changa`, `Readex Pro`, `Lalezar`, `El Messiri`, `Reem Kufi`, `Noto Kufi Arabic`, `Vazirmatn`, `Marhey`, `Aref Ruqaa`, `Amiri`) inside `resources/arabic-studio/` with zero variable `fvar` tables for deterministic `libass` weight resolution.
- **8 `cineflow-ai-studio` Pairings (`ARABIC_43_FONT_PAIRING_MATRIX`):** `viral_hook_reel` (`TS Zunburk VF` + `Lyon Arabic Display`, OFL fallback `Marhey` + `Cairo`), `national_khaleeji_heritage` (`Tasees` + `Lyon Arabic Display` + `Arslan Wessam`, OFL fallback `Reem Kufi` + `Cairo`), `paper_collage_and_aldaheeh` (`Aref Ruqaa` + `Khalid Art` + `Amiri`), `poetic_majlis_and_calligraphy` (`Arslan Wessam` + `Amiri`), `modern_commercial_launch` (`Khalid Art` + `Lyon Arabic Display` + `Guesswhat`), plus 3 academic presets (`academic_whiteboard_16x9`, `academic_research_dark_hud`, `academic_vertical_explainer_9x16`).
- **Flagship 9-Domain Safe-Zone Reels (`psychological-metaphor-reels` `v2.1.0`):** For 9-domain vertical `9:16` reels (`psychology`, `technology`, `history`, `society`, `stories`, `economics`, `science_cosmos`, `philosophy_models`, `mystery_forensics`), route to [`ecosystem/psychological-metaphor-reels/SKILL.template.md`](../ecosystem/psychological-metaphor-reels/SKILL.template.md) (installed at `~/.gemini/config/skills/psychological-metaphor-reels/`) (`X=510` optical safe center inside `900×1280` TikTok/IG intersection, `810px` text box, `104–156px` scale, `98–138 BPM` audio + 12 SFX at `-14.4 LUFS`, 0-credit procedural HUDs, automatic `open_fallback_slug` remapping on CI, and `GATE 2`-locked short clips).
- **Golden Rendering Rules:** Always await `Promise.all([...document.fonts].map(f => f.load()))` before frame `0`; enforce `wordGap = Math.round(fontSize * 0.27)` on two-color RTL spans (or use explicit `\N` + `RLE...PDF` without mid-line color tag switching in `libass`); prefer `·` or `|` over `—` (`U+2014`) in display Arabic fonts; guard `Aref Ruqaa` `ة` with ZWJ and swap `TS Zunburk VF` on `-ين` words to `Marhey` or `Lyon Arabic Display`; never mix more than `2` Arabic families in one video.

---

## 4. Multi-MCP Server Ecosystem (`mcp/craft_stdio_server.py` + CapCut Drafts + CapCut Pro API + Craft CMS)

`cineflow-ai-studio` (`v11.0.0`) ships **two bundled MCP servers** and integrates cleanly without server-key collisions alongside **CapCut** and **Craft CMS** MCP servers in `~/.gemini/config/mcp_config.json`:

| MCP Server Key | Source / Entrypoint | Transport | Tools & Purpose |
|---|---|---|---|
| `cineflow-craft-mcp` | [`mcp/craft_stdio_server.py`](../mcp/craft_stdio_server.py) (100% Python stdlib) | `stdio` | **21 tools:** `cineflow_route_ecosystem`, `cineflow_plan_beat_edl`, `cineflow_ducking_envelope`, `cineflow_font_pairing`, `cineflow_depth_reel_plan`, `cineflow_google_flow_plan`, `cineflow_flowmusic_prompt`, `cineflow_aistudio_plan`, `cineflow_craft_council`, `cineflow_hooks_and_captions`, `cineflow_export_capcut_draft`, `cineflow_audit_collisions`, `cineflow_shot_feasibility_gate`, `cineflow_forensic_verdict`, `cineflow_multi_angle_storyboard_plan`, `cineflow_director_blueprint`, `cineflow_prompt_check`, `cineflow_cut_seam_audit`, `cineflow_typo_lint`, `cineflow_cognitive_style_route`, `cineflow_academic_video_plan` |
| `cineflow-omni-agent` | [`mcp/server.py`](../mcp/server.py) (`FastMCP` + `google-genai`) | `stdio` | **8 tools:** Stateful Gemini Omni 1.2 Flash video generation, multi-turn editing, animation, interpolation & YouTube upload |
| `capcut-drafts` | `https://github.com/JmsLdrn/capcut-mcp` (`src/server.js`) | `stdio` | **17 tools:** Direct local CapCut Desktop draft manipulation (`capcut_list_drafts`, `capcut_read_timeline`, `capcut_clone_draft`, `capcut_add_video/image/audio/text`, `capcut_split/trim/move_segment`, `capcut_validate`, `capcut_save`) — pairs directly with `cineflow_export_capcut_draft` |
| `capcut-pro-api` | `https://github.com/Atx-Guy/capcut-mcp-server` (`dist/index.js`) | `stdio` / HTTP | **11 tools:** TypeScript MCP interface to `VectCutAPI` (`CAPCUT_API_URL=http://localhost:9001`) for keyframes, effects, stickers & automated subtitles |
| `craft-cms` *(optional)* | `https://github.com/stimmtdigital/craft-mcp` (`composer require stimmt/craft-mcp`) | Streamable HTTP / PHP `stdio` | Craft CMS 5.12+ web content, asset delivery & validated publishing (`"url": "https://<craft-host>/mcp"`) |
