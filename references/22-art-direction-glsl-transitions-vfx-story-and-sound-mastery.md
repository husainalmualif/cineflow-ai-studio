# 22 — Art Direction, 3D LUTs, 3-Tier Transitions, RGBA Kinetic Typography, Visible VFX & 48kHz Spatial Sound Mastery (`v12.0.0`)

This manual documents the clean-room `Apache-2.0` pure-stdlib architectures integrated into **`cineflow-ai-studio v12.0.0`** to bridge pre-production dramaturgy with cinema-grade visual compositing, lighting, transitions, Arabic RTL typography, VFX, and spatial sound design at **`0` credits** by default.

---

## 1. Open-Source GitHub Architectures Synthesized (Clean-Room Design Patterns)

| Domain | Upstream Design Inspirations Studied | Clean-Room Implementation in `cineflow-ai-studio v12.0.0` |
|---|---|---|
| **Storytelling, Cinematography & Lighting** | `smixs/visual-skills`, `cinema-dna-21x9x3`, Walter Murch *Rule of Six* | `story_lighting_sound_director.py`: 8 universal archetypes (`VIDEO_ARCHETYPES`), 4-act dramatic curve, 180-degree axis lock, visual motif callbacks, 8 lighting ratios (`chiaroscuro_8to1` .. `swiss_daylight`) |
| **Deterministic Color Grading & 3D LUTs** | `kajisho5/color-grading-skill`, FFmpeg `lut3d` / `haldclut` | `generate_theme_3d_cube_lut(...)`: pure-stdlib `33×33×33` Adobe/Resolve/FFmpeg `.cube` generator with filmic S-curve, shadow toe crush, highlight shoulder roll-off, 3-way split-toning, and warm skin-tone protection |
| **Shader & Velocity Transitions** | `gl-transitions/gl-transitions`, `mifi/editly` | 3-Tier Transition Catalog (`tier1_velocity_lens`, `tier2_glsl_luma_burn`, `tier3_continuity_optical`) + procedural multi-octave FBM Organic Luma-Matte & glowing ember/flare rim compositor (`render_organic_luma_transition_mp4`) |
| **Programmatic Arabic Typography, True Glassmorphism & Lower Thirds** | `remotion-dev/remotion`, `motion-canvas/motion-canvas`, `sudadom/arabic-motion-graphics-skill` | `art_direction_compositor.py`: single-pass batched Headless Chromium HTML5/Canvas2D 32-bit transparent `RGBA` PNG exporter (`data:font/ttf;base64` embedding, zero `libass \p1` boxes, zero sliced letters, `Hero Word` gold hierarchy, True Glassmorphism `glass_regions.json` underlying video blur, `swiss_editorial_card`, `<bdi dir="ltr">` equation isolation) |
| **Audio-Reactive VFX & Spatial Sound** | `cyamba/yamba-music-visuals`, `boraoksuzoglu/audio-reactive-video-generator` | Fast pure-stdlib rawvideo->FFmpeg foreground VFX loops (`floating_embers_and_dust`, `storm_embers_and_mist`, `parallax_rain_and_mist`, `desert_dust_and_flare`, `anamorphic_light_leaks`, `geometric_hud_shimmer`), peak-reactive bloom pulse, & `48 kHz` 3-layer Spatial Sound Designer with `1–3.5 kHz` vocal-presence pocket EQ |

---

## 2. Universal 8 Video Archetypes & 4 Operating Modes

`scripts/story_lighting_sound_director.py` supports all 8 video genres:
1. `short_film_narrative`
2. `poetic_elegy_nasheed` *(enables `sacred_non_musical_lock` automatically)*
3. `commercial_tvc`
4. `short_form_reel`
5. `documentary_essay`
6. `academic_explainer`
7. `podcast_talking_head`
8. `tech_product_launch`

**4 Operating Modes (`--mode`):**
- `dual_pre_and_post` *(default)*: emits both positive borderless AI lighting prompt tokens AND post-production LUT/halation/vignette recipes per shot.
- `pre_production_prompts_only`: storyboard & generative prompts only.
- `post_production_grading_only`: relighting & `.cube` grading recipes for existing footage only.
- `manual_shot_override`: explicit shot-list scaffold for custom human direction.

---

## 3. Eight Unified Director Theme Packs (`DIRECTOR_THEME_PACKS`)

Each theme links color grade (`.cube` LUT), highlight halation/bloom, foreground VFX layer, RGBA caption backing style, and hero-word accent color into a single cohesive identity:

| Theme ID | VFX Layer | Backing Mode | Hero Accent | Best Fit |
|---|---|---|---|---|
| `obsidian_amber_sanctuary` | `floating_embers_and_dust` | `boxless_feathered_scrim` | `#F3C669` | Solemn drama, sanctuaries, elegies |
| `crimson_storm_anamorphic` | `storm_embers_and_mist` | `boxless_feathered_scrim` | `#F5B952` | Epic storm drama, painterly anime, high-tension arcs |
| `silver_rain_melancholy` | `parallax_rain_and_mist` | `boxless_feathered_scrim` | `#E8C88B` | Nocturnal rain, twilight contemplation |
| `golden_desert_epic` | `desert_dust_and_flare` | `boxless_feathered_scrim` | `#F7CE68` | Desert journeys, heritage cinema |
| `commercial_luxury_specular` | `anamorphic_light_leaks` | `boxless_feathered_scrim` | `#F2C97D` | Luxury TVCs & product showcases |
| `documentary_archival_film` | `fine_dust_and_grain` | `frosted_glass_pill` | `#E5B869` | Documentaries, interviews, archival stories |
| `academic_swiss_clarity` | `geometric_hud_shimmer` | `frosted_glass_pill` | `#60A5FA` | STEM, graduation capstones, Swiss explainers |
| `kinetic_reel_neon_punch` | `anamorphic_light_leaks` | `active_word_pill` | `#FBBF24` | Fast-paced retention Reels & Shorts |

---

## 4. 3-Tier Cinematic Transitions & Anti-Slideshow Law

Legacy slideshow wipes (`hlslice`, `hrslice`, `vuslice`, `vdslice`, `rectcrop`, `squeezeh`, `wipeleft`, `coverleft`) are removed from automatic selection and replaced by:
- **Tier 1 (`tier1_velocity_lens`):** `whip_pan_blur`, `crash_zoom_through`, `chromatic_flash_punch`, `rack_focus_bloom` (symmetric `setpts` velocity speed-ramp preserving exact frame count + directional `gblur`/`avgblur` + localized `chromashift` + cosine flash pulse across seam frames).
- **Tier 2 (`tier2_glsl_luma_burn`):** `ember_light_burn`, `organic_luma_wash`, `anamorphic_flare_wipe`, `dreamy_bokeh_dissolve` (procedural multi-octave FBM & `bokeh_iris` luma-matte composited via `alphamerge` + glowing amber/gold rim screen-blend, batched cleanly across any cut count).
- **Tier 3 (`tier3_continuity_optical`):** `velvet_optical_dissolve`, `match_action_cut`, `j_cut_lead`, `l_cut_trail` (luminance/exposure seam match + audio pre-lap/post-lap overlap).

---

## 5. 32-bit `RGBA` Arabic Kinetic Typography, True Glassmorphism & Curated 54-OFL Font Vault

- **Zero `libass (\p1)` rectangle boxes** and **zero mid-letter `\clip` slicing** in default `--overlay-engine rgba`.
- Base64 `@font-face` embedding guarantees deterministic Arabic & Latin rendering across headless Edge/Chrome using the **54 SIL OFL 1.1 static `.ttf` binaries** (`28` families in `resources/arabic-studio/`): `Scheherazade New`, `Markazi Text`, `Noto Naskh Arabic`, `Harmattan`, `Mada`, `Rakkas`, `Kufam`, `Gulzar`, `Playfair Display`, `Space Grotesk`, `JetBrains Mono`, `Instrument Serif`, `Bebas Neue` alongside `Cairo`, `Amiri`, `Aref Ruqaa`, `IBM Plex Sans Arabic`, `Alexandria`, `Tajawal`, `Almarai`, `Changa`, `Readex Pro`, `Lalezar`, `El Messiri`, `Reem Kufi`, `Noto Kufi Arabic`, `Vazirmatn`, `Marhey`.
- **True Glassmorphism (`frosted_glass_pill` / `swiss_editorial_card`):** Chromium emits transparent RGBA rim/specular/text PNGs plus `glass_regions.json`; FFmpeg applies clamped, even-dimension `enable='between(t,s,e)'`-gated localized `gblur` directly on the underlying video pixels before compositing the transparent RGBA plate.
- Final full-line RTL coordinates are measured **before** progressive whole-word reveal states so words never shift horizontally and cursive ligatures never break; `guard_caption_cues_from_transitions` shifts cues by `+0.15s` clear of transition burn peaks.
- Broadcast RTL Lower Third renders a directional feathered gradient scrim, luminous right accent stem + diamond ornament, sanitized subtitle typography (zero dangling `•`), and automatic caption elevation when timestamps overlap.

---

## 6. 48kHz 3-Layer Spatial Sound Designer & Broadcast Loudness (`-20 / -14 LUFS`)

1. **Immutable Primary Vocal Spine & Linear Loudness Mastering:** zero `atempo` warping, zero dynamic compression. Human vocal/speech/religious/academic genres target **`-20.0 LUFS` (`<= -1.5 dBTP`)**; commercial/fast reel/tech/music genres target **`-14.0 LUFS` (`<= -1.0 dBTP`)** (`--preserve-raw-gain` opt-out available).
2. **Transition-Synced Spatial Cues:** pre-cut air riser (`-0.35s`) -> peak at `cut + 1 frame` -> spatial tail decay (`0.38–0.48s`). Under `sacred_non_musical_lock`, synthesizes **100% non-musical filtered organic air/wind/breath noise** (zero pitched oscillators or drums).
3. **`1–3.5 kHz` Vocal-Presence Pocket EQ (Background Bus Only):**
   `equalizer=f=2150:t=q:w=1.15:g=-4.5,equalizer=f=3200:t=q:w=1.4:g=-3.0`

---

## 7. CLI & MCP Quick Reference (`v12.0.0`, 24 MCP Tools)

```bash
python scripts/lint_package.py story-lighting-arc --archetype poetic_elegy_nasheed --duration 48 --mode dual_pre_and_post
python scripts/lint_package.py theme-vfx-plan --theme crimson_storm_anamorphic --cuts 8 --transition-tier auto
python scripts/lint_package.py spatial-sound-plan --genre poetic_elegy_nasheed --duration 48 --seams 6 12 18 24 30 36 42
python scripts/lint_package.py export-theme-lut --theme obsidian_amber_sanctuary --size 33 --out out/theme.cube
python scripts/lint_package.py audio-to-video input.mp3 --formats 9:16 16:9 --archetype documentary_essay --director-mode dual_pre_and_post --video-theme auto --vfx-intensity cinematic --transition-tier auto --overlay-engine rgba --out-dir out/v12_render
```

New MCP tools in `mcp/craft_stdio_server.py` (`21 -> 24`):
- `cineflow_story_lighting_arc`
- `cineflow_theme_vfx_transition_plan`
- `cineflow_spatial_sound_design`
