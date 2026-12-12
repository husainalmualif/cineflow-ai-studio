# 16 — HyperFrames Velocity Seams, Programmatic 3D Worlds, GSAP, Manim & 2D Character Rigging (`v9.1.0`)

This standalone technical reference documents the deterministic motion-seam laws, frame-accurate video-to-code reconstruction rules, procedural 3D world contracts, 2D character rigging schemas, and multi-gateway AI routing natively supported by `scripts/standalone_craft_engines.py`, `scripts/post_production_engine.py`, and `scripts/tool_synthesizer.py`.

---

## 1. HyperFrames Motion Law & The 5 Velocity-Matched Seams

Audited via `python scripts/lint_package.py craft-council --specialist hyperframes_5_seams` and `python scripts/lint_package.py validate-seams <ledger.json>`.

### 1.1 The Single Seam Principle
**Cut at peak velocity, and match both vector direction and derivative sign (`d/dt`) on both sides of the cut.**
- **`#root` Opaque Canvas Guard:** `#root` MUST hold an opaque background color throughout the entire timeline; transparent gaps during wrapper transforms expose black/alpha flicker frames.
- **Wrapper-Only Motion Blur:** Apply peak Gaussian/directional blur to the scene **wrapper** at the swap frame — never to individual child glyphs:
  - **Text-scale headlines/words:** **`10 px`** peak blur (`>= 20 px` destroys letterform recognition and reads as a glitch).
  - **Full-frame cards/windows/screenshots:** **`18–20 px`** peak blur (lighter blur on large surfaces looks like a dropped frame).

### 1.2 Complete 5-Seam Parameter Catalog (`HYPERFRAMES_FIVE_SEAMS`)

| # | Seam Technique | Axis & Sign Contract | Outgoing Wrapper (`Exit`) | Incoming Wrapper (`Entry`) | Primary Editorial Use |
| :- | :--- | :--- | :--- | :--- | :--- |
| **1** | **`zoom_through`** | `Z` Forward (`d(scale)/dt > 0` both sides) | Growing `1.00 -> 1.20` (ease-in to cut) | Growing `0.75 -> 1.00` (ease-out from cut) | Drilling deeper into the same thought or UI detail. |
| **2** | **`inverse_zoom_through`** | `Z` Backward (`d(scale)/dt < 0` both sides) | Shrinking `1.00 -> 0.80` (ease-in to cut) | Shrinking `1.25 -> 1.00` (ease-out from cut) | Pulling back for a big structural reveal or payoff. |
| **3** | **`cut_the_curve`** | `X` or `Y` Translation (matched vector) | Accelerates to peak px/s at cut frame | Enters at matched peak px/s and settles | Default scene-to-scene boundary carrying film current. |
| **4** | **`waterfall_cut`** | `X` Per-Word Stagger (`8 px` text blur) | Words stagger out along flow vector | Incoming words chase along identical vector | Kinetic typography handoff between big-text beats. |
| **5** | **`rack_focus_blur_cut`** | `Z` Depth-of-Field (`10/20 px` symmetric) | Rapid defocus to peak wrapper blur | Immediate refocus from matched peak blur | Intentional DSLR focus-pull state swap on one surface. |

> **Banned Mirror Antipattern:** Never pair a shrinking exit (`1.0 -> 0.8`) with a grow-from-small entry (`0.75 -> 1.0`). That flips `d(scale)/dt` from negative to positive across the cut frame, breaking spatial continuity during the `cut + 0.5 s` seam window.
>
> **In-Scene Companions (No Seam Cut):** Use **Waterfall Entry** (`Y` staggered arrival from below for titles/lists) and **Nudge Curve** (`X/Y` smooth group slide to clear space for a new element).

### 1.3 Caption Overlay Doctrine, Oversized Cursor & Frame-Accurate Video Rebuild
- **Caption Overlay Modes:** Choose explicitly per composition between **Drop** (floating kinetic word groups), **Rail** (dedicated safe-zone lower band), or **Embed** (typography integrated inside scene cards behind foreground cutouts).
- **Oversized Cursor Choreography:** Scale macOS/pointer cursors `2.2x–3.5x`, travel along curved cubic-Bezier paths (never robotic straight lines), compress scale to `0.88x` for `3–4` frames on click with a synchronized tactile click SFX, and lead camera pan toward the target `120 ms` before arrival.
- **Frame-Accurate Video Reconstruction (`Reverse-Any-Video` Contract):**
  - Probe exact canvas dimensions, fractional frame rate (`30000/1001` stays fractional), and exact frame count (`duration = frames / fps`, never audio stream length).
  - Compute every shot start as truncated frame math: `math.floor((frame_index / fps) * 1_000_000) / 1_000_000` (rounding `83 / 30` to `2.767` lands `1` frame late; `2.766666` hits frame `83` exact).
  - Keep original audio as a single master track while rebuilding typography/UI/charts in deterministic HTML/SVG/GSAP (`window.__setFrame(f)` / `seekTo(t)`).

---

## 2. Programmatic 3D Worlds (`Three.js` & `Blender` Coarse-to-Fine Contract)

Audited via `python scripts/lint_package.py craft-council --specialist threejs_gsap_manim_rig`.

### 2.1 Explicit Fidelity Tiers
Never present a primitive blockout as a finished production environment:
1. **`blockout` Tier:** Procedural `BufferGeometry` primitives, vertex colors, camera frustum & layout validation for rapid spatial iteration.
2. **`production` Tier (Hero Deliverables):**
   - Persistent 3D scene graph (establish global terrain heightfield first, then refine regional biomes without breaking world coordinates).
   - Minimum **8 licensed GLTF/GLB models** distributed across **4 semantic categories** (`terrain_landmark`, `architecture`, `foliage`, `props`) — zero primitive landmark fallbacks.
   - **3 PBR terrain material layers** (albedo/normal/roughness splatting with sRGB + anisotropy), HDR IBL + shadow-mapped key light, semantic scatter exclusion zones along water/paths, and 3 mandatory camera review gates (`global_overview`, `regional_mid`, `walk_level_repetition_check`).

---

## 3. Data-Driven 2D Character Rigging, GSAP Timelines & Manim 3b1b Storyboards

### 3.1 2D SVG / Canvas Character Rig Contract (`character_rig_2d_contract`)
Keep animation runtime code generic and express every character as a declarative rig package:
- **Explicit Integer Layer Stack:** Assign explicit integer `layer` values (`torso: 10`, `head: 30`, `arm_front: 40`) — never rely on raw SVG DOM source order.
- **Artwork-Space Joint Pivots & Angle Clamps:** Define `(pivot_x, pivot_y)` in native viewBox coordinates with hard biomechanical rotation clamps (`head: [-25°, +25°]`, `limb: [-110°, +110°]`) so procedural tweens never dislocate joints.
- **Reusable Pose & Expression States:** Separate mouth visemes / eye blinks from skeletal limb transforms so lip-sync runs orthogonal to body acting.
- **Automated Rig QA:** Capture deterministic frame strips via headless browser (`Playwright`) and verify output container streams, frame count, and alpha integrity via `ffprobe` before compositing.

### 3.2 Deterministic GSAP & Canvas Choreography
- Build master sequences with `gsap.timeline({ paused: true })` driven purely by frame clock `tl.seek(frame / fps)` for zero frame-drop rendering (`60fps`, `transform: translate3d / scale` only — avoid layout-thrashing `top/left/width`).
- Use `gsap.utils.clamp`, `mapRange`, and `snap` for audio-reactive `music-to-video` spectrum visualizers and `website-to-video` headless viewport showcases.

### 3.3 Manim (`ManimCE` / `ManimGL`) 3Blue1Brown Scientific Storyboarding
Synthesized on-demand via `python scripts/lint_package.py synthesize-tool manim_scientific_scene --output-dir out/manim`:
1. **Concept & Aha-Moment Discovery:** Open on the concrete visual puzzle or counterintuitive paradox before introducing symbolic notation.
2. **Misconception Contrast:** Visually show why the naive intuition fails, then morph (`TransformMatchingTex` / `ReplacementTransform`) into the true geometric invariance.
3. **Color-Coded Variable Continuity:** Bind each mathematical term to one consistent hex color across equations, axes, and D3/Mermaid diagrams throughout the entire lesson.

---

## 4. Cost-Transparent Multi-Gateway AI Media Matrix

When external cloud generation is requested beyond `cineflow-ai-studio`'s primary Google ecosystem, announce the exact host, model ID, duration, and estimated cost before execution (`GATE 2` governance — zero silent host/model fallback):

| Modality | Primary CineFlow Native Route | Extended Multi-Gateway Equivalents |
| :--- | :--- | :--- |
| **Generative Video & Editing** | **Google Flow (`gemini-omni-1.2-flash` / Veo 3.1)** | `Seedance 2.5` (4–30s), `Seedance 2.0` (multi-shot audio-video), `Kling 3.0`, `LTX-2.3 22B`, `MiniMax H3` (2K ref), `Pika H3 Flex`, local `ComfyUI` |
| **Commercial Music & Songs** | **Flow Music (`https://www.flowmusic.app/`)** | `ElevenLabs Music API`, `ACE-Step 1.5` (local/API stems), `Gemini Lyria` (`google_music`) |
| **Voiceover, Dialogue & STT** | **Google AI Studio (`https://aistudio.google.com/` Flash TTS)** | `ElevenLabs v4 Dialogue` (`<= 2000` chars/turn) & `Scribe v2`, `Azure Neural Speech`, `Fish Audio S1/S2`, `Qwen-TTS` |
| **Keyframes, Textures & 3D** | **Google Flow / AI Studio (`gemini-nano-banana-2.1` / Imagen)** | `BFL FLUX.1/2` (hex-palette I2I/T2I), `Atlas Cloud` / `fal.ai` + `Blender` GLB asset pipelines |

---

## 5. Clean-Room Licensing & Attribution Note

All code, schemas, and prose in `cineflow-ai-studio` are clean-room `Apache-2.0` implementations. Velocity-seam nomenclature and HTML-to-video composition patterns acknowledge `heygen-com/hyperframes` (`Apache-2.0`); 2D character rigging and Manim educational storyboarding patterns acknowledge permissive MIT/Apache community conventions.
