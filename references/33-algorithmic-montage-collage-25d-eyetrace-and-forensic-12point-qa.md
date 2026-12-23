# Algorithmic Montage Theory, Multi-Layer Collage (`V1–V7`), Spatial Eye-Trace, Visual Aesthetics & Cut-Aware 12-Point Forensic Timeline QA (`v18.0.0`)

> **Scope:** Operational engineering specification translating classical montage theory, modern platform engineering, multi-layer collage choreography (`V1–V7`), visual aesthetics, asset-scarcity adaptation, and forensic timeline verification into **frame-accurate deterministic decisions** (`scripts/algorithmic_montage_and_eyetrace_engine.py`, `scripts/collage_25d_aesthetics_and_12point_qa_engine.py`, `resources/ai_montage_specification_schema.json`, `resources/collage_and_aesthetics_presets.json`).

---

## 1. Frame-Accurate Editing Governance & Weighted Murch Rule of Six

Every editing decision converts aesthetic intent into measurable frame coordinates (`cut_frame`, `motion_vector`, `focal_point_xy`, `z_order`, `velocity_curve`, `audio_mix`).

### 1.1 Weighted Conflict Resolver (`resolve_murch_cut_conflict`)
When two editing rules conflict on a cut point, resolve quantitatively by Walter Murch's weighted hierarchy:

| Priority | Axis | Weight | Deterministic Rule |
|---:|---|---:|---|
| 1 | **Emotion** | `51%` | If the cut hits the emotional beat cleanly, minor spatial continuity shifts are accepted. |
| 2 | **Story Advancement** | `23%` | Any shot adding zero narrative or evidentiary progression is trimmed or cut (`Kill Your Darlings`). |
| 3 | **Rhythm** | `10%` | Align cut to vocal breath, internal motion peak, or musical beat grid. |
| 4 | **Eye-Trace** | `7%` | Minimize unintended Euclidean gaze jump between tail `(x, y)` of Shot `A` and head `(x, y)` of Shot `B` on rapid cuts. |
| 5 | **2D Screen Plane (`180°`)** | `5%` | Preserve axis of action and 2D compositional balance. |
| 6 | **3D Spatial Continuity** | `4%` | Real-world room geography yields first whenever higher tiers win. |

### 1.2 Three Technical Editing Paradigms
1. **Linear Editing**: Sequential tape/live-switching flow without mid-timeline ripple inserts.
2. **Non-Linear Editing (`NLE`)**: Non-destructive random-access Ripple/Roll multi-track editing (`DaVinci Resolve`, `Premiere Pro`, `Final Cut Pro`).
3. **Declarative / Programmatic Editing**: Timeline-as-code (`AI JSON Montage Specification`, `OpenTimelineIO`, `Remotion`, `FFmpeg filter_complex`) computed from word timestamps and BPM grids.

---

## 2. Soviet Semantic Collision & Eisenstein's 5 Algorithmic Levels

Meaning is synthesized in the **collision between Shot `A` and Shot `B`** rather than inside an isolated clip.

1. **Kuleshov Semantic Equation (`plan_soviet_montage_sequence(mode="kuleshov")`)**:
   - `Meaning(A -> B) = f(Context_B, Framing_A, Duration_AB) != Meaning(A) + Meaning(B)`.
   - Pair a composed neutral reaction shot `A` with a high-context detail insert `B` so the viewer's brain constructs the emotion authentically without melodrama.
2. **Level 1 — Metric Montage**: Strict frame-count progression (`96f -> 72f -> 48f -> 24f -> 12f -> 6f` at `24fps` culminating in a `120f` stillness drop). **Mandatory Guard**: whenever shot duration drops below `12` frames, lock focal crosshair at `(0.5, 0.5)` to prevent saccade fatigue.
3. **Level 2 — Rhythmic Montage**: Driven by internal optical-flow velocity inside the frame; match or deliberately counterpoint subject speed against clip length.
4. **Level 3 — Tonal Montage**: Sequences shots by measurable luminance ratio (`High-Key` vs `Low-Key`), geometric softness vs harsh angles, Kelvin color temperature, and ambient drone texture; warn on unintentional tonal clashes unless explicitly tagged `smash_cut`.
5. **Level 4 — Intellectual / Dialectical Montage**: `Thesis (diegetic shot)` + `Antithesis (non-diegetic symbolic metaphor)` = `Abstract Concept`. Strictly cap symbolic inserts at **`0.8s–2.0s`** so metaphor never degenerates into heavy-handed literalism.
6. **Level 5 — Overtonal Montage**: Simultaneous synthesis of Metric acceleration + Rhythmic motion alignment + Tonal escalation + Intellectual anchors on climax sequences.

---

## 3. Applied Modern Paradigms & Zero-Drift Beat Math

- **Continuity & Invisible Editing**: Respect `180°` axis of action, `>= 30°` camera angle + shot-size delta, Eyeline Match, and Elliptical time compression.
- **Parallel Editing vs Cross-Cutting**:
  - `Parallel`: Thematic comparison across separate spaces/times (need not meet).
  - `Cross-Cutting`: Simultaneous converging lines accelerating toward collision (`8s -> 4s -> 2s -> 1s -> 0.5s`) under a unifying rising score.
- **Zero-Drift Beat-Sync (`compute_zero_drift_beat_frames`)**:
  - `Frames_Per_Beat = (FPS * 60) / BPM` (e.g., `120 BPM @ 30fps` = `15f` per quarter note, `60f` per 4-beat bar, `7.5f` per eighth note alternating `7f / 8f` via cumulative `round(k * fpb)` for **zero cumulative drift**).
  - **Anti-Monotony Syncopation**: Anchor establishing shot for `4 beats` -> rapid `1` or `1/2`-beat snare burst -> `0.25s` pre-drop silence -> syncopated drop impact.
- **Documentary & Interview (`Radio-First Edit`)**: Edit `A-Roll` audio cleanly first preserving `150ms–300ms` thought breaths; anchor speaker on screen for `3–5s` with Lower Third, then cover `60%–80%` with **Illustrative + Counterpoint B-Roll** (avoiding naive literal `"See-Say"` redundancy).
- **Commercial & Short-Form Vertical (`1080×1920`)**:
  - `0.0s–0.8s` `In Media Res` kinetic hook (zero black fades or silent logos).
  - Visual State Change / Pattern Interrupt every **`1.8s–3.5s`**.
  - **Golden Safe Box (`1080×1920`)**: `x: 90px–990px`, `y: 280px–1380px` (Top `>= 250px`, Bottom `>= 420–500px`, Right/UI margin `>= 140–150px`).

---

## 4. Frame-Level 9-Cut Taxonomy & Micro-Physics (`plan_frame_level_cut_taxonomy`)

1. **`hard_flow`**: `0f` video overlap, continuous light/room tone.
2. **`cut_on_action`**: Cut in first third or midpoint of physical gesture with **`+2–3f` Action Overlap Compensation** on fast Wide -> Close transitions.
3. **`jump_cut`**: Intentional tempo compression; on talking-head silence cuts apply **`Scale 100% -> 108%–114%` Punch-In** while locking **Eye-Line at `y ≈ 0.33–0.38`**.
4. **`match_cut`**: Lock graphic shape, motion vector, or sonic bridge across identical `(x, y)` focal coordinates.
5. **`smash_cut`**: High-contrast emotional/audio shock transition; cap frequency to preserve surprise.
6. **`axial_progression`**: Purposeful Wide -> Medium -> Close escalation (`>= 30°` angle delta).
7. **`cutaway_insert`**: Reaction cutaway or diegetic macro detail hiding dialogue edits.
8. **`j_cut`**: Incoming audio leads picture by **`12–36f` (`0.5s–1.5s`)**.
9. **`l_cut`**: Outgoing audio trails over incoming reaction/scene by **`12–48f` (`0.5s–2.0s`)**.
- **Universal Hard-Cut Audio Law**: Apply **`2–4f` (`60ms–130ms`) Constant-Power Micro Audio Crossfade** on dialogue/ambience seams to eliminate zero-crossing clicks.

---

## 5. Multi-Layer Collage Engineering (`V1–V7` Stack Governance)

### 5.1 Five Executable Collage Archetypes (`plan_collage_v1_v7_stack`)
1. **`grid_asymmetric_split`**: Asymmetric cells (e.g., `60% / 40%`, `8px–24px` gutters), **Staggered Entrance (`6–12f`)**, and mandatory **`Crop-to-Subject`** (`force_original_aspect_ratio=increase,crop=...`) — NEVER shrink landscape footage with black bars.
2. **`editorial_cutout_2_5d`**: Textured paper canvas `V1 (Z=+400px)`, map/document `V2 (Z=+150px)` with animated highlighter sweep, hero cutout `V3 (Z=0px)` with Z-proportional drop shadow (`25%–35%` opacity, `40–80px` softness), `6–14px` white/torn paper stroke, and subtle `Slow Push-In / Parallax Pan`.
3. **`physical_stop_motion`**: Quantize cutout motion via **`Posterize Time: 8–12fps`** inside a `24/30fps` master with **`±1.5°..±3°` Micro-Jitter Rotation** and subtle shadow shift + tactile paper/shutter foley (`-18 dB` to `-24 dB`).
4. **`mixed_media_cohesion`**: Unify live-action, 2D/3D motion, ink textures, and AI plates via a mandatory **`V7 Global Binding Adjustment Layer`** (`Unified Color Palette`, `4%–8%` film/paper grain, matched directional shadows).
5. **`abstract_kinetic_blend`**: Beat-synced optical blend modes (`Multiply/Darken` for dark ink over light stock, `Screen/Add` for light leaks over dark shots, `Overlay/Soft Light` for fabric/paper texture transfer, `Difference/Exclusion` for `2–4f` beat-impact color bursts).

### 5.2 Four Strict Collage Timeline Laws
1. **Standard Z-Order Stack**: `V1 Base Canvas` -> `V2 Secondary Context` -> `V3–V4 Hero Cutouts/Splits` -> `V5 Graphic Accents/Connectors` -> `V6 Typography/Captions` -> `V7 Global Texture & Grade`.
2. **Staggered Entrance & Purposeful Exit**: Stagger sibling panels by `6–12f`; exit completed panels immediately.
3. **Single Focal Contrast Rule**: Only ONE layer carries peak sharpness/saturation per beat; dim background/secondary layers `20%–40%` or soften with `Gaussian Blur 4px–10px`.
4. **Single Audio Anchor Rule**: Never mix simultaneous raw audio tracks across split panels; anchor to one sovereign voice/music track with `-18..-24 dB` tactile accents.

---

## 6. Visual Design Aesthetics, Strict Retro Separation & Speed/Parallax Physics

- **Kinetic Typography (`1.8x–3.0x` Sentence Hierarchy)**: Keep functional Arabic particles at `1.0x Regular/Medium` while scaling key meaning words `1.8x–3.0x ExtraBold/Black` (`letter-spacing: 0`, `line-height: 1.35–1.55`, `Per-Word` / RTL mask wipe, `Cubic-Bezier(0.16, 1, 0.3, 1)` or `Spring(damping 16–22, stiffness 180–260)`).
- **Minimalist & Editorial**: `45%–65%` Negative Space, `3.5s–7.0s` ASL, duotone neutral + 1 calm accent, zero harsh whooshes.
- **UI / Screen-Centric (`Vox-Style`)**: Reconstruct clean enlarged UI cards (never cramped raw screen grabs), tilt in 3D (`RotateX 6°–12°, RotateY -8°..-15°`) with shallow edge DOF, curved Bezier cursor path, and `scale(0.94)` `3f` button press.
- **Strict Analog Retro Non-Mixing Law**:
  - **`Super 8 / 16mm Film`**: `4:3` rounded gate/sprocket, organic silver grain, warm red-orange `Halation`, film burn/light leak, `18/24fps`, projector whir.
  - **`VHS / Hi8 Camcorder`**: `4:3` straight edge + bottom tracking noise, interlaced scanlines, horizontal chroma blur, vertical `RGB/YUV` chromatic aberration, `29.97/60i`, pixel `OSD` timestamp, tape hiss `< 8–10 kHz`.
  - **NEVER mix `Super 8/16mm` and `VHS/Hi8` artifacts in the same profile!**
- **Rotoscoping / Scribble (`12fps On Two's`)**: Animate hand-drawn neon/scribble accents on `2`s (`12fps`), strictly capped at `0.4s–1.5s` energy bursts.
- **Cross-Cut Peak-Velocity Speed Ramping (`build_crosscut_peak_velocity_ramp_filter`)**: Ramp `50%–100% -> 400%–800%` across the **last `6–10f` of Shot `A` and first `6–10f` of Shot `B`** with directional motion blur so the cut hides at peak velocity and settles back on the `Beat Drop`.
- **3D Camera & Parallax Projection**: Separate static art into `3–5` Z-layers with mandatory `Clean Plate Inpainting`, proportional Z-scale restoration, atmospheric dust, and shallow camera DOF.

---

## 7. Five-Track Audio Mix, Asset-Scarcity Compensation, `AI JSON Montage Spec` & 12-Point Forensic QA

- **5-Track Audio Stack**: `A1 Dialogue/VO` (`-12..-6 dBFS`, HPF `80–100 Hz`), `A2 Room Tone/Ambience`, `A3 Foley/SFX`, `A4 Music Stems` (`-22..-28 dBFS` / `1–4 kHz` dynamic ducking under speech, `-12..-8 dBFS` in breaks), and **`A5 Dramatic Silence Punctuation` (`0.3s–1.0s` full drop before decisive lines)** mastered to `-14 LUFS / <= -1.0 dBTP` (social) or `-23..-24 LUFS` (broadcast).
- **Asset-Scarcity Adaptation (`select_paradigm_and_scarcity_compensation`)**:
  - `Audio/Script Only` -> `40% Kinetic Typography + 35% Clean UI/Diagrams + 25% Editorial Collage / 3D Parallax`.
  - `Static Photos Only` -> Ban static holds; convert into `2.5D Parallax + Staggered Editorial Collage + Texture Binding`.
  - `Single Static Talking Head` -> Silence cut + `100% <-> 108–114%` eye-line punch-in + `1/3`-screen PiP/Split Collage cards.
- **Standardized `AI JSON Montage Specification`**: Compiled and validated against [`resources/ai_montage_specification_schema.json`](../resources/ai_montage_specification_schema.json).
- **Cut-Aware 12-Point Forensic QA Gate (`audit_12point_forensic_montage_qa`)**: Audits all 12 criteria (orphan `< 4f` / `1–2f` gap flash distinguished from declared EDL hard cuts, AI head/tail freeze trim, Eye-Trace `< 1.5s`, RTL & Golden Safe Box, Collage crop & single focus, zero-drift beat/speed-ramp, `2–4f` micro audio crossfade & Room Tone, `10–14 dB` dialogue dominance, `180°/30°` intentionality, tonal/`V7` cohesion, `0–0.5s` `In Media Res` hook & unclipped reverb tail, and delivery spec lock).
