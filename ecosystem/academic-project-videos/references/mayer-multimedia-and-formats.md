# Mayer's Multimedia Learning Principles & Academic Format Contracts

## 1. Mayer's 6 Multimedia Learning Principles (Enforced by `academic_video_engine.py`)

1. **Segmenting Principle:** Break complex academic material into bite-sized chapters (`15–30s` each for full talks, proportionally scaled for short trailers) separated by clean `0.3–0.6s` transitions and a retrieval pause when quizzing.
2. **Redundancy & Modality Principles:** Keep on-screen stage cards concise (`<= 8` words per visual card/bullet). Put explanatory prose into spoken narration and synced lower-third/caption bands rather than walls of text.
3. **Spatial Contiguity Principle:** Position labels, units, and variable definitions directly adjacent to the corresponding diagram node, chart bar, or equation term.
4. **Temporal Contiguity Principle:** Synchronize visual highlights (`active_chapter` bar fills, step badges, formula focus) to the exact timestamps of the spoken explanation.
5. **Coherence Principle:** Strip decorative noise and competing animations; enforce WCAG 2.2 AA contrast (`>= 4.5:1` body, `>= 3.0:1` large display) and restrict typography to `<= 2` Arabic font families (`Cairo`, `IBM Plex Sans Arabic`, `Amiri`, `Readex Pro`).
6. **Signaling Principle:** Maintain a persistent chapter breadcrumb bar, explicit numbered steps, and directional cues so learners always know where they are in the argument.

---

## 2. Dual Format Geometry Contracts

### A. `16:9` Landscape Academic Stage (`1920 × 1080`, `30 fps`)
- **Top Persistent Chapter Header (`Y ∈ [40, 140]`, `X ∈ [80, 1840]`):** Displays course/project title, active chapter breadcrumb, and segmented progress bar (`36–48px`).
- **Main Diagram / Chart Stage (`Y ∈ [165, 835]`, `X ∈ [80, 1840]`):** Supports full-width deterministic math/architecture diagrams or a `60/40` split (`[80, 1140]` animated metric/chart panel + `[1170, 1840]` architecture/formula card).
- **Lower-Third Caption Strip (`Y ∈ [860, 1020]`, `X ∈ [120, 1800]`):** High-contrast pill housing synced RTL captions (`44–64px`) with strict `25px+` vertical isolation below the stage zone.

### B. `9:16` Portrait Mobile Safe-Zone Stack (`1080 × 1920`, `30 fps`)
- **Cross-Platform Safe Box:** `X ∈ [60, 960]`, `Y ∈ [252, 1532]`; 5%-buffered text box `X ∈ [105, 915]` (`max_width = 810`), **optical horizontal center `X = 510`** (`MarginL = 105`, `MarginR = 165`).
- **Hook / Chapter Banner (`Y ∈ [276, 540]`):** High-impact title (`96–132px`).
- **Focal Chart / Diagram / Formula Card (`Y ∈ [560, 1120]`):** Animated benchmarks, vector equations, or node flows (`X ∈ [105, 915]`).
- **Synced Study Captions (`Y ∈ [1140, 1480]`):** Readable sentence captions (`>= 68px`) or short kinetic bursts (`>= 104px`).

---

## 3. Deterministic STEM, RTL & BiDi Isolation Rules

- **Never Hallucinate Formulas:** Equations, units, and code blocks must be rendered deterministically via code/vector paths (`Manim`, `SVG`, `Canvas2D`, `libass`), never via image-diffusion text prompts.
- **BiDi Equation & Citation Isolation:** Wrap all Latin equations (`E = mc^2`, `O(n log n)`), p-values (`p < 0.05`), units (`98.4%`, `14.2 LUFS`, `12.5 ms`), and URLs/DOIs inside:
  - HTML/CSS: `<bdi dir="ltr">...</bdi>`
  - ASS/SRT subtitles: Unicode Directional Isolates `LRI (\u2066) ... PDI (\u2069)` inside outer `RLE (\u202B) ... PDF (\u202C)` line framing.
- **Arabic Shaping Safety:** Keep `letter-spacing: 0`, `line-height >= 1.5`, `dir="rtl"`, zero `SplitText chars` / `.split('')`, and replace em-dashes (`—`) with `·`.
- **Retrieval Quiz Pause:** For `school_presentation` and `stem_formula_walkthrough`, include a final retrieval question followed by a `4.0–6.0s` silent thinking interval before revealing the answer.

---

## 4. Zero-Collision 13-Skill Delegation Matrix

| Needs | Delegated Skills |
|---|---|
| Mathematical derivations & physics vectors | `manim-composer`, `manimce-best-practices` |
| System architecture, sequence & ERDs | `beautiful-mermaid` |
| Scientific charts, regressions & KPIs | `d3-viz`, `chart-animation`, `animated-infographic` |
| Pedagogical storyboards & Arabic HTML decks | `frametell-story-pages`, `arabic-html-presentation`, `slideshow` |
| Lesson structure, zoom callouts & pacing | `course-editor`, `explainer-producer`, `explainer-video` |
| Deterministic HTML-to-MP4 rendering | `hyperframes` |

---

## 5. Quality-First Cloud Creative Trinity (`RULE #3`) & Media QA

- **Deterministic Vector STEM + Cloud Trinity:** Use vector engines (`Manim`, `Mermaid`, `D3`, `Chromium RGBA`, `FFmpeg`) for mathematically exact equations, charts, and compositing, while executing cinematic visuals, voiceover, and music directly on the **Flagship Cloud Creative Trinity** (`Google Flow` + `Lyria 4` + `Google AI Studio`).
- **Bulk-Only `GATE 2` Guard:** Proceed autonomously on standard single-project productions after passing `GATE 1B`; reserve explicit `estimate-gate2` user confirmation strictly for abnormal bulk sweeps exceeding `15+` paid video clips.
- **Mandatory Media QA:**
  1. `ffprobe` stream check (`h264`, `yuv420p`, `30 fps`, exact `1920x1080` or `1080x1920`, `aac 48000 Hz stereo`).
  2. EBU R128 loudness check (`-14.0` to `-14.4 LUFS ± 0.5 LU`, `TP <= -1.5 dBTP`).
  3. Full-resolution keyframe inspection (`read_file`) confirming zero text clipping, zero zone overlap, and proper BiDi isolation.
  4. **`0.65x` Phoneme Microscope (`atempo=0.65`):** Audit any generated Arabic speech turn at `0.65x` speed for stem vowels, `Shadda`, *makhraj*, and zero clipped syllables.
