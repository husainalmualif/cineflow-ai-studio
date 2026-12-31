# 11 — Complete 22-Tool Active Creative Video, 3D, Audio, NLE & Generative AI Ecosystem Mastery

This reference provides exact, zero-error operational workflows, CLI/API automation hooks, prompt grammars, camera command tokens, and post-production interchange rules across all **22 active studio and generative tools** in the CineFlow AI Studio ecosystem (with zero unused closed proprietary apps).

---

## Category A — 3D, Native Rust Craft & Programmatic Motion Engines (`4 Tools`)

### 1. Blender `5.1+/5.3+` & Official `Blender Lab MCP 1.0.3+` (`BLENDER_EEVEE` Vulkan / `CYCLES`)
- **Headless CLI Render & Live MCP Protocol**:
  ```bash
  blender -b scene.blend -P scripts/setup_render.py -E CYCLES -o //renders/frame_#### -F OPEN_EXR_MULTILAYER -a
  ```
- **Color Management & Native `5.0+` API Law (`B1..B7`)**:
  - Set View Transform to **`AgX`** / **`ACES 2.0`** for photorealistic 3D and **16-bit half-float `OpenEXR MultiLayer`** VFX Shadow-Catcher renders, or **`Standard`** for `2.5D` NPR cutout rigs (`import_as_mesh_planes`, `SHADELESS`).
  - Use `BLENDER_EEVEE` (Vulkan) or `CYCLES`, native `5.0+` `scene.compositing_node_group`, `file_output_items`, `sequence_editor.strips`, and Slotted `Action` channelbags; **never** call `read_factory_settings()` in live MCP sessions and **never** apply transforms to `5.3` `3D Gaussian Splats (.ply/.spz)`.
- **Programmatic `bpy` Camera Rig & Dolly Automation**:
  - Parent the camera (`bpy.data.objects["Camera"]`) to an `Empty` focus target with a `TRACK_TO` constraint (`track_axis='TRACK_NEGATIVE_Z'`, `up_axis='UP_Y'`), keyframe focal length (`35mm -> 85mm`) and `dof.aperture_fstop = 1.8`, and keep production `48kHz WAV` VO at `1.00x`.

### 2. Remotion `v4.0.551` (`React Video`, `@remotion/captions`, `@remotion/transitions` & `.otio`)
- **Deterministic Arabic RTL & Caption Pipeline**:
  - Render frame-accurate HarfBuzz-shaped Arabic headlines (`direction: 'rtl'`, `letter-spacing: 0px`, `<bdi>` numeric isolation, zero pre-reshaped Presentation Forms under `AR_LIBASS_DOUBLE_RESHAPE_GUARD`), word-by-word karaoke synced within `<= 50ms` via `@remotion/captions`, and `remotion open-timeline import` directly from CineFlow 6-track `.otio` timelines.
- **Official Skills Reference**: Backed by `14` verified upstream skills inside [`references/remotion_skills_official/`](remotion_skills_official/UPSTREAM_ATTRIBUTION.md).

### 3. Adobe After Effects (`ExtendScript .jsx`, `aerender` & Expressions)
- **Headless CLI Render (`aerender`) & NLE Exporter Interchange**:
  ```bash
  aerender -project project.aep -comp "Main_9x16_Master" -RStemplate "Best Settings" -OMtemplate "Lossless with Alpha" -output out/master.mov
  ```
- **Generated `.jsx` Interchange (`scripts/nle_project_exporters.py after-effects`)**:
  - **Dynamic Self-Sizing RTL Arabic Text Pill (`sourceRectAtTime`)**:
    ```javascript
    const s = thisComp.layer("AR_Caption").sourceRectAtTime(time, false);
    const padX = 48, padY = 28;
    [s.width + padX * 2, s.height + padY * 2];
    ```
  - **Inertial Overshoot Bounce (Keyframed Entry)**:
    ```javascript
    const amp = 0.05, freq = 2.8, decay = 5.0;
    let n = 0;
    if (numKeys > 0) {
      n = nearestKey(time).index;
      if (key(n).time > time) n--;
    }
    if (n === 0) value;
    else {
      const t = time - key(n).time;
      const v = velocityAtTime(key(n).time - thisComp.frameDuration / 10);
      value + v * amp * Math.sin(freq * t * 2 * Math.PI) / Math.exp(decay * t);
    }
    ```
  - **Posterized Editorial Collage Motion (`Vox` Style)**: `posterizeTime(15); wiggle(2, 6);`

### 4. ArtCraft `18`-App Native Rust Suite (`craft-ai-mcp --stdio` — `4` Meta-Tools)
- **Single Zero-Bloat Gateway (`"Eighteen Apps. One Craft."`)**:
  - Routes across all `18` native Rust apps (`PhotoCraft`, `VectorCraft`, `FilmCraft`, `LightCraft`, `PdfCraft`, `EffectCraft`, `DesignCraft`, `WordCraft`, `SoundCraft`, `DeckCraft`, `GridCraft`, `AniCraft`, `FigCraft`, `TextureCraft`, `MaterialCraft`, `CADCraft`, `StencilCraft`, `Craft Anything`) with graceful 3-tier fallback (`Open GUI -> Headless CLI -> Clean-Room SVG/Canvas/FFmpeg`).
- **Strict Mode Separation**: In cinema profiles (`07_cinema_short_films`, `08_action_scifi_vfx`), restrict routing strictly to `LightCraft`, `PhotoCraft`, `EffectCraft` (`VFX without CG`), `TextureCraft`/`MaterialCraft`, `StencilCraft`, `SoundCraft`, and `FilmCraft` (`exportOtio` only; `tts.*` banned).

---

## Category B — Open-Standard NLEs & Post-Production Interchange (`4 Tools`)

### 5. DaVinci Resolve Studio (`DaVinciResolveScript`, Color & Fairlight)
- **Fixed 7-Node Color Pipeline (`DaVinci Wide Gamut / Intermediate`)**:
  1. **Node 01 (`CST_IN`)**: Color Space Transform from Camera/Generator Input (`Rec.709` / `sRGB`) -> `DaVinci Wide Gamut` / `DaVinci Intermediate`.
  2. **Node 02 (`EXPOSURE_WB`)**: Offset exposure & Printer Lights white balance.
  3. **Node 03 (`CONTRAST_PIVOT`)**: Contrast (`1.08–1.15`) with Pivot (`0.435`).
  4. **Node 04 (`SKIN_MAGIC_MASK`)**: Qualifier / Magic Mask on speaker skin -> lock on skin-tone line, protect saturation, and apply subtle Midtone Detail (`+10`).
  5. **Node 05 (`RELIGHT_VIGNETTE`)**: Power Window soft radial gradient behind subject (`Outside` -0.35 stops).
  6. **Node 06 (`HALATION_GRAIN`)**: ResolveFX `Halation` (subtle warm edge bloom) + `Film Grain` (`35mm 250D`, `Intensity: 0.18`).
  7. **Node 07 (`CST_OUT`)**: `DaVinci Wide Gamut` / `DaVinci Intermediate` -> `Rec.709` / `Gamma 2.4` (with `Tone Mapping: DaVinci` and `Gamut Mapping: Saturation Compression`).
- **Fairlight Broadcast Audio Mastering**:
  - Dialogue Track: High-pass filter at `80 Hz` (`18 dB/oct`), De-Esser at `6.5 kHz`, Compressor (`3:1`, `-18 dB` threshold, `+3 dB` makeup).
  - Music Bus: Sidechain Compressor keyed from Dialogue Bus (`-9.5 dB` ducking, `15 ms` attack, `450 ms` release).
  - Master Bus: Loudness Meter locked to **`-14.0 LUFS` integrated** and **`-1.0 dBTP` True Peak** for web/social delivery (or `-20.0 LUFS` for `own` human voice).

### 6. Adobe Premiere Pro (`FCPXML v1.10`, `FCP7 XML` & `CMX 3600 EDL`)
- **Timeline Interchange (`scripts/nle_project_exporters.py fcpxml / fcp7-xml / edl`)**:
  - Import beat markers generated by `scripts/beat_grid.py` as sequence markers, preserve J/L-cut audio tracks, and use standards-compliant `FCPXML v1.10` or `<xmeml version="5">` interchange.

### 7. CapCut Desktop Free (`draft_content.json` Programmatic Project Generator)
- **Programmatic Draft Folder Anatomy**:
  - A CapCut project directory requires `draft_content.json` and `draft_meta_info.json`.
  - All timeline positions (`start`, `duration`) inside `draft_content.json` are stored in **microseconds (`1 second = 1,000,000 µs`)**:
    - `tracks[0]`: Main video spine (`type: "video"`).
    - `tracks[1]`: ProRes 4444 alpha overlays (`type: "video"`).
    - `tracks[2]`: RTL Arabic captions (`type: "text"`, `font_title: "Cairo"`, `check_flag: 7` for fill + stroke + background pill).
    - `tracks[3]`: Voiceover + ducked music + SFX (`type: "audio"`).

### 8. OpenTimelineIO 6-Track (`.otio`) & DaVinci Resolve Free `18.5+`
- **Zero-License Open-Standard Delivery (`scripts/nle_project_exporters.py export-all`)**:
  - Emits standards-compliant `Timeline.1` (`timeline.otio`) with 6 isolated tracks (`V1_Primary_Footage`, `V2_B_Roll`, `V3_Typography_and_Icons`, `A1_Voiceover`, `A2_Music_Ducked`, `A3_SFX`), `Gap.1` spacing, `Transition.1` nodes, and `davinci_fcp7.xml` importing directly into **DaVinci Resolve Free** (`File > Import > Timeline`) from either `06_package.json` or `v21.1.0` `02_shotlist_edl.json`.

---

## Category C — Flagship Voice, Scoring, Audio-Caption Tri-Lock & Acoustic DSP (`4 Tools`)

### 9. Google AI Studio (`Gemini 3.8 Flash TTS`, `Genie 4` & Forensic QA Trinity)
- **Dialect-Locked Arabic Neural TTS & `0.65x` Microscope**:
  - Lock `100%` of vocabulary and Tashkeel to the project's target dialect (`packs/dialects/natural_arabic_dialects_and_gulf.md` or `classical_arabic_msa.md`) via `audit_dialect_purity_lock`.
  - Audit every spoken turn via a temporary `0.65x` QA microscope (`vo_065x_microscope.mp3`) while keeping production VO at natural **`1.00x`** unwarped speed, and run full-MP4 forensic visual QA.

### 10. Google Flow Music (`Lyria 4 48kHz` & 4-Way Stem Split)
- **Bespoke 48kHz Instrumental Scoring (`adapters/lyria_audio_scoring.md`)**:
  - Generate instrumental stems aligned to target `BPM` (`50–200 BPM`) with `Memories: OFF`, carve the `1–4 kHz` vocal pocket via `4-Way Stem Split` (mute `Vocals`, duck `Keys` `-28 dB`), and feed `scripts/beat_grid.py`.

### 11. Faster-Whisper + HarfBuzz Audio-Caption Tri-Lock (`<= 50ms`)
- **Word-Anchored EDL, `glossary.json` & Split-Bus Mastering**:
  - Decode audio via `16kHz f32le` FFmpeg pipe into `CUDA float16` / `CPU int8` `faster-whisper` primed with `glossary.json` (`initial_prompt` / `hotwords`) for `<= 50ms` verbatim Arabic word timestamps, `silence-cut` (`>= 120ms` pre / `>= 150ms` post), and Split-Bus Mastering (`adeclick`-only VO preserving `5–12kHz` Arabic sibilants; `adeclick + 13.5kHz LPF` on BG).

### 12. Acoustic Worldizing (`FFmpeg afir` RIR) & `48kHz` Physical Foley
- **Spatial Audio Realism (`scripts/acoustic_worldizing_foley_engine.py`)**:
  - Seat dry VO/SFX inside `12` physical spaces via `FFmpeg afir` RIR convolution (`6-tap` early reflections, `ISO 9613-1` air absorption, Woodworth `ITD/ILD`) and synthesize `48kHz` stereo Modal, Granular, and Karplus-Strong physical foley locked to `t_impact + 1f - peak_ms`.

---

## Category D — Frontier Cloud & Local Generative Video Engines (`10 Tools`)

### 13. ComfyUI Portable + `Wan 2.2 I2V A14B (GGUF)` (`Fallback #1` Local Cinema Engine)
- **3-Stage High-Motion Sampling, `F2L` Continuity Guard & `Gate M` (`scripts/comfyui_video_bridge.py`)**:
  - Runs local `Wan 2.2 I2V A14B` (`Q4_K_M` + `4-Step Lightning` LoRA + `VAEDecodeTiled` + `UMT5-XXL` RAM offload) with `--high-motion` (`shift=8.0`, Pass 1 un-damped Base `cfg=3.5` ➔ High-LoRA `0.75` ➔ Low-LoRA `1.0`), enforcing single-camera `F2L` spatial continuity (`audit_f2l_keyframe_spatial_continuity`), `Gate M` speech-lock (`--speech-mode`), native `24fps` (zero CPU `minterpolate`), and Pre-VFX `Gate S1` optical-flow + black-corner tear QA.

### 14. Google Veo (`Veo 3.1` Lite / Fast / Quality)
- **Allowed Durations & Modes (`FLOW_SURFACE_MODE_DURATIONS`)**:
  - `veo-3.1-lite` & `veo-3.1-fast`: `4s, 6s, 8s` (`text-to-video`, `first-frame`, `first-last-frame`) and `8s` (`references-to-video`, up to 3 ingredients).
  - `veo-3.1-quality`: `8s` (`text-to-video`, `first-frame`, `first-last-frame`) — highest photorealistic texture and physics.
  - `Extend`: Routes through `veo-3.1-lite` (`+8s` on Flow, `+7s` on Gemini API).

### 15. Google Flow (`flow.google.com` + `Gemini Omni 1.2 Flash` + `Nano Banana 3`)
- **Multimodal Production Rules (`4-Method Location Lock` & `Scenebuilder`)**:
  - `Gemini Omni 1.2 Flash` (`gemini-omni-1.2-flash`): **`3s` to `15s` in `1-second` increments** on Flow (`3..15s` slider for `t2v/i2v/r2v`, `3..10s` for `Frames` First-to-Last Interpolation & `Extend`), combining front-and-back garment/product plates + `3s` motion reference clips + `1s` voice cues across multi-speaker scenes.
  - Generate `2K` zero-text reference plates and 4-angle identity sheets in `Nano Banana 3` before I2V, keep `Flow Agent` ON, and run `GATE 1B` feasibility checks prior to video generation.

### 16. Runway (`Gen-4` / `Gen-4 Turbo` / `Act-One` / `Frames`)
- **Gen-4 Prompt Grammar (Motion-Delta Only & No Negative Prompts)**:
  - Describe **only the motion delta** (`[Camera Framing & Movement] + [Subject Physical Action] + [Environmental Motion]`) and omit negative clauses (`no blur, no distortion`) to avoid positive token bleed.
  - **`Act-One`**: Transfer human facial micro-expressions onto a target portrait keeping both within `<= 30°` off-axis rotation.

### 17. Kling AI (`Kling 2.0 / 2.1 / 3.0 Master`)
- **`Elements` Multi-Subject Consistency & 6-Axis Camera Control**:
  - Upload up to **4 cropped subject/object cutouts** (`@CharA`, `@ProductB`, `@PropC`, `@EnvD`) and configure 6-axis camera sliders or **Motion Brush** + **Static Mask**.

### 18. Hailuo AI / MiniMax (`I2V-01-Director` / `T2V-01-Director` / `S2V-01`)
- **Mandatory Bracketed Camera Command Grammar (`[Command]`)**:
  - Place up to 2–3 compatible commands inside square brackets (`[Push in, Pan right]`, `[Truck left, Tilt up]`, `[Tracking shot]`, `[Static shot]`) at the start of the shot description, and use `S2V-01` for single-photo face identity lock.

### 19. Wan (`Wan 2.1 / 2.6 / 3.0` & `VACE` All-in-One Video Creation & Editing)
- **`VACE` Video Condition Unit (`VCU`) & First-Last-Frame (`FLF2V`)**:
  - `V = [T, F_c, M_c, I_r]` unifying text prompt, context frames, binary spatiotemporal mask, and reference cutouts across `R2V`, `V2V`, masked inpainting, and `FLF2V` (`start_frame.png` + `end_frame.png`).

### 20. Dreamina (`Jimeng AI` — `Seedream 3.0` & `Seedance 2.0 / 2.5`)
- **Native Bilingual Keyframes & Micro-Acting**:
  - `Seedream 3.0` renders editorial keyframes; `Seedance 2.0 / 2.5` animates nuanced micro-expressions and specular fluid physics.

### 21. Seedance (`Seedance 2.0 / 2.5` Multimodal `@` Tag & Multi-Shot Engine)
- **Multimodal `@Image1..@Image9` / `@Video1..@Video3` / `@Audio1..@Audio3` (`<= 12` Files Total) + Multi-Shot Syntax**:
  - Script **2 to 4 sequential cuts** inside a single generation anchored to `@Image`, `@Video`, and `@Audio` references.

### 22. Higgsfield AI Studio (`Cinema Studio 4.0` / `Soul 2.0` / `DoP I2V-01` & MCP)
- **Two-Stage `Soul` -> `DoP` Workflow + Inline `#` Camera Hashtag Stacking**:
  - Lock character identity using **`Soul ID`** and animate via **`Higgsfield DoP`** cinema-rig presets (`Crash Zoom In`, `Bullet Time`, `SnorriCam`, `RoboArm`, `FPV Drone`, `Whip Pan`, `Arc Left/Right`, `Super Dolly`) stacking up to 2 inline `#` hashtags.
