---
name: audio-to-video-director
description: "Use when starting from an existing audio file (.wav, .mp3, .m4a, .flac, .mp4 audio) to run deep FFmpeg/Python DSP audio analysis, extract 30s/60s/90s phrase-snapped highlight arcs, classify across 7 genres, compound 12 ecosystem filmmaking skills across 6 production stages and 6 editing styles, and render a studio-grade cinematic montage combining Flagship Cloud Creative Trinity plates (Nano Banana 3 + Omni 1.2 / Veo 3.1) or local Track A footage with 2x-oversampled motion, 3D LUT + optical halation, 48kHz spatial sound, and safe-zone 32-bit RGBA Arabic/RTL typography."
---

# Audio-to-Video Director (`v2.1.0`)

Start from **any existing audio file** (`.wav`, `.mp3`, `.m4a`, `.flac`, or `.mp4` audio track) to run **pure-stdlib Python 3.9+ & FFmpeg DSP analysis**, optionally extract a **phrase-snapped `30s` / `60s` / `90s` highlight arc**, classify across **7 genres**, compile a **6-stage, 6-style cinematic montage plan** compounding **12 ecosystem skills**, and render a **broadcast-ready `16:9` (`1920×1080`) or `9:16` (`1080×1920`, optical center `X = 510`) MP4** combining **Flagship Cloud Creative Trinity visuals (`Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1`)** or real `Track A` footage over an **unwarped immutable audio spine**.

### Progressive Disclosure References
- **DSP, Highlight Arc Math, 6-Stage Workflow & Playbook:** [`references/audio-study-and-genre-playbook.md`](references/audio-study-and-genre-playbook.md)
- **7-Genre, Sacred Calligraphy & 6 Editing Style Presets (`v2.0.0`):** [`templates/genre_presets.json`](templates/genre_presets.json)
- **Unified Engine CLI:** [`scripts/audio_to_video_engine.py`](scripts/audio_to_video_engine.py)
- **Studio Cinematic Montage Compositor:** [`scripts/cinematic_montage_engine.py`](scripts/cinematic_montage_engine.py)

---

## 1. Anti-Collision Positioning & 12-Skill Compounding Matrix

- **Why Distinct:** Studies raw acoustics (`35–130 Hz`, `300–3400 Hz`, `4–10 kHz`, `vocal_modulation_index`, `silencedetect`, `ebur128`), handles `0-BPM Rubato` speeches/Nai laments, preserves user audio **100% unwarped**, and starts from audio alone (or audio + local photos/B-roll).
- **12-Skill Compounding Without Duplication (`v2.0.0`):**

| Production Stage | Compounded Ecosystem Skills | Role in `audio-to-video-director` |
|---|---|---|
| **1. Pre-Production** | `cineflow-ai-studio`, `psychological-metaphor-reels`, `hussaini-production-studio` | 2s hook window, dramatic arc, `select_best_audio_window`, continuity anchors |
| **2. Visual Capture / Plates** | `google-flow-studio` (`Nano Banana 3` + `Omni 1.2` / `Veo 3.1`), `hyperframes`, `openmotion-huashu` | Flagship Cloud Creative Trinity visual plates & real `Track A` footage first; lens-separated positive prompts, `A/B-roll` ratio |
| **3. Editing & Color** | `beat-sync-suite`, `vidmoat-editing-craft`, `claude-editing-reels` | 6 editing styles, `24/30fps` CFR unification, `2x zoompan`, `xfade`, grade/grain/vignette |
| **4. Audio Engineering** | `vidmoat-editing-craft`, `beat-sync-suite`, `hussaini-production-studio` | Unwarped primary spine + opt-in `-20dB..-25dB` auto-ducked atmospheric soundscape |
| **5. Arabic Typography** | `arabic-creator-motion` | Safe-zone 32-bit RGBA & `libass` RTL/BiDi (`Scheherazade New`, `Markazi Text`, `Noto Naskh Arabic`, `Harmattan`, `Mada`, `Rakkas`, `Kufam`, `Gulzar`) |
| **6. Export & Templates** | `cineflow-ai-studio`, `academic-project-videos`, `psychological-metaphor-reels` | `H.264 High@L4.2` `yuv420p` `bt709` + reusable style/template IDs |

---

## 2. Highlight Arc Selector (`select_best_audio_window`)

- Extracts **`30s`**, **`60s`**, or **`90s`** peak dramatic arcs from longer tracks (`--target-duration <sec>` / `select-window`), snapping edges cleanly at `transcript_gap` -> `silence_interval` -> targeted **`20ms` PCM RMS valleys** (`0` mid-word or mid-syllable cutoffs).
- **Short-Track Rule:** When `duration_s <= target_duration_s + 0.5`, clamps cleanly to the full track (`short_track_clamped = true`) without looping, silence padding, or `atempo` stretching.
- **Forensic `0.65x` Edge Audit:** `slice_edge_phoneme_audit_065x` emits `edge_start_065x.wav` and `edge_end_065x.wav` (`atempo=0.65`) for offline syllable verification.

---

## 3. 7 Genres, Sacred Calligraphy (`Scheherazade New`) & 6 Editing Styles

| Genre ID | Default Editing Style | Visual Lock / Motif | Arabic Fonts (`<= 2` Families) |
|---|---|---|---|
| `latmiya_hussainiya` | `narrative_cinematic` (`24fps` Nai) / `short_form_retention` | Karbalaei chiaroscuro, **`respectful_reverence_lock: true`**, `allow_instrument_imagery: false` | **`Scheherazade New`** (`Scheherazade_Bold.ttf`, OFL fallback: `Amiri-Bold.ttf`) + `Noto Kufi Arabic` |
| `islamic_nasheed` | `narrative_cinematic` / `short_form_retention` | Geometric arabesque, `Aref Ruqaa` `ة` ZWJ guard | `Aref Ruqaa` + `El Messiri` |
| `song_vocal` | `amv_vfx_beat_sync` | Beat-grid velocity cuts & lyric bursts | `Lyon Arabic Display` *(OFL: `Cairo`)* + `Cairo` |
| `instrumental_music` | `amv_vfx_beat_sync` | Zero-word default + **50 Design Schools** | `Alexandria` + `IBM Plex Sans Arabic` |
| `lecture_khutbah` | `educational_talking_head` | Chapter cards + linear-gain-only (`-20.0 LUFS`) | `Cairo` + `IBM Plex Sans Arabic` |
| `podcast_dialogue` | `documentary_interview` | Speaker-turn indicators + `X=510` quotes | `Markazi Text` + `Cairo` |
| `spoken_word_or_general` | `short_form_retention` / `narrative_cinematic` | Editorial storytelling & phrase holds | `El Messiri` + `Harmattan` |

- **6 Editing Styles (`--editing-style`):** `short_form_retention`, `commercial_promo`, `narrative_cinematic` (`24fps`), `educational_talking_head`, `documentary_interview`, `amv_vfx_beat_sync`.
- **8 Universal Director Archetypes (`--archetype` & `--director-mode`):** `short_film_narrative`, `poetic_elegy_nasheed`, `commercial_tvc`, `short_form_reel`, `documentary_essay`, `academic_explainer`, `podcast_talking_head`, `tech_product_launch` across 4 operating modes (`dual_pre_and_post`, `pre_production_prompts_only`, `post_production_grading_only`, `manual_shot_override`).
- **Safe Zones:** `9:16` (`optical_center_x = 510`, Hook `Y ∈ [276, 560]`, Captions `Y ∈ [1130, 1480]`, `104–156px`); `16:9` (Header `Y ∈ [40, 140]`, Lower-Third `Y ∈ [860, 1020]`, `48–68px`).
- **Safe Font-Vault Sync (`sync_ecosystem_skills.py`):** Additively syncs all `54` bundled `SIL OFL 1.1` fonts (`Scheherazade New`, `Markazi Text`, `Noto Naskh Arabic`, `Harmattan`, `Mada`, `Rakkas`, `Kufam`, `Gulzar`, `Playfair Display`, `Space Grotesk`, `JetBrains Mono`, `Instrument Serif`, `Bebas Neue` + `29` baseline OFL cuts) while preserving all existing local font files (`47+` vaults), merging `font_registry.json` (`total_font_files == len(fonts)`), and preserving local `@font-face` rules in `fonts.css`.

---

## 4. Cinematic Montage Engine & CLI (`scripts/audio_to_video_engine.py`)

Default `render` routes to **`cinematic_montage_engine.py`** (Flagship Cloud Trinity & `Track A` compositing spine):
1. **Priority 1 (`--media-clips` / `--plates-dir`, Studio Production Default):** Flagship `Google Flow` (`Nano Banana 3` 2K stills + `Omni 1.2 Flash` / `Veo 3.1` video clips) or real local `Track A` footage/photos.
2. **Priority 2 (Editorial Typography & Graphic Backdrops):** Local headless HTML/SVG/Canvas typography/graphic layers (`> 20 KB` verified, `15s` timeout, `--no-html-plates` opt-out) — strictly for graphic/title/data scenes, never as a cheap substitute for real cinema or 3D.
3. **Priority 3 (Offline/CI Diagnostic Fallback Only):** FFmpeg `geq` chiaroscuro radial lighting, `gblur` bloom, organic `noise` texture strictly for offline CI verification.
- **Source Unification & Finishing:** HDR10/HLG -> BT.709 `hable`, single-frame `2x`-oversampled zero-jitter `zoompan` (`scale=2*W:2*H -> zoompan -> scale=W:H`), 3-tier zero-slide transitions, cohesive `.cube` LUT/halation/grain/vignette/scrim, and 32-bit RGBA Chromium Canvas2D Arabic burn-in (default, with explicit `--overlay-engine ass` fallback).
- **Diagnostic Wireframe Demotion:** `procedural_renderer.py` pixel-bars are strictly demoted to **`--fallback-wireframe-only`** for CI diagnostics only—never use as a production deliverable.

```bash
# 1. Extract a 60s phrase-snapped highlight window + 0.65x edge phoneme audit WAVs
python scripts/audio_to_video_engine.py select-window "<AUDIO_PATH>" --target-duration 60 --extract-out "<SCRATCH>/win60.wav" --audit-065x-dir "<SCRATCH>/audit_065x"

# 2. Plan 9:16 & 16:9 6-stage cinematic montage
python scripts/audio_to_video_engine.py plan "<AUDIO_PATH>" --target-duration 60 --editing-style narrative_cinematic --formats 9:16 16:9 --out "<SCRATCH>/plan.json"

# 3. Render studio cinematic montage (Priority 1 Flagship Cloud / Track A media + 2x motion + 32-bit RGBA Arabic + True Glassmorphism + 48kHz spatial sound)
python scripts/audio_to_video_engine.py render "<AUDIO_PATH>" --target-duration 60 --archetype poetic_elegy_nasheed --director-mode dual_pre_and_post --formats 9:16 16:9 --overlay-engine rgba --soundscape --ducking-db -22 --keyframes --out-dir "<SCRATCH>/out"

# 4. Forensic post-render audit via manifest (resolves effective_audio_path automatically)
python scripts/audio_to_video_engine.py audit "<SCRATCH>/out/video_9x16.mp4" --manifest "<SCRATCH>/out/render_manifest.json"
```

- **Quality Continuity (`GATE 1B`) & Bulk-Only `GATE 2` Guard (`RULE #3`):** Validate `GATE 1B` visual/phonetic continuity before rolling flagship `Google Flow` clips and proceed autonomously on standard projects; reserve explicit `GATE 2` user confirmation (`--gate-1b-approved --gate-2-approved` when invoking CLI `--ai-clips > 0`) strictly for abnormal bulk sweeps exceeding `15+` paid video clips.
- **CineFlow `v12.0.0` Universal Art Direction Pipeline:** Default `render` supports `--archetype <id>` (`8` genres), `--director-mode <mode>`, `--shots-override <json>`, `--video-theme <id|auto>` (`8` unified theme packs with `33³` 3D `.cube` LUT + optical halation + `signalstats` shot exposure/WB unification), `--vfx-intensity {none,subtle,cinematic,intense}` (visible foreground embers/dust/rain/HUD + audio-peak micro-shake/zoom pulse), `--transition-tier {auto,tier1,tier2,tier3}` (Zero-Slide Velocity/Lens, Organic FBM/`bokeh_iris` Luma Burn, Continuity/J-L-Cuts), and `--overlay-engine {rgba,ass}` (default `rgba`: 32-bit transparent Chromium Canvas2D Arabic typography with `Hero Word` gold hierarchy, whole-word reveal, True Glassmorphism `frosted_glass_pill`, `swiss_editorial_card`, zero `libass \p1` boxes, and Broadcast RTL Lower Third).
- **Safe Font-Vault Sync (`sync_ecosystem_skills.py`):** Additively merges `font_registry.json` (`total_font_files = len(fonts)`) and `fonts.css` while preserving all existing local font binaries (`47+` vaults) intact.
