---
name: academic-project-videos
description: "Use when producing school presentations, university graduation/capstone project videos, academic research explainers, or STEM formula walkthroughs in 16:9 (1920x1080) or 9:16 (1080x1920) with Mayer's 6 Multimedia Learning Principles, RTL/BiDi equation isolation, <=2 Arabic font families, 13-skill zero-collision delegation, deterministic vector STEM/diagram compositing + Flagship Cloud Creative Trinity visuals/TTS/music (autonomous execution; bulk-sweep >15-clip guard), and 0.65x Arabic phoneme QA."
---

# Academic & University Project Videos Studio (`v1.1.0`)

Produce structured, pedagogically grounded **school and university project videos** in both **`16:9` (`1920×1080`, `30fps`)** and **`9:16` (`1080×1920`, `30fps`)** formats—enforcing **Mayer's 6 Multimedia Learning Principles**, deterministic vector math/diagram compositing, RTL/BiDi equation isolation, **`<= 2` Arabic font families**, **Flagship Cloud Creative Trinity integration (`Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1` + `Lyria 4` + `Gemini 3.8 Flash TTS`) with autonomous execution (`GATE 2` reserved strictly for abnormal bulk sweeps `> 15` paid clips)**, and **`0.65x` Arabic phoneme clarity QA**.

### Reference & Templates
- **Pedagogical & Geometry Specification:** [`references/mayer-multimedia-and-formats.md`](references/mayer-multimedia-and-formats.md)
- **Mode, Palette & Zone Presets:** [`templates/academic_presets.json`](templates/academic_presets.json)
- **Deterministic CLI & Procedural Renderer:** [`scripts/academic_video_engine.py`](scripts/academic_video_engine.py)

---

## 1. Four Academic Production Modes

| Mode ID | Use Case | Narrative Arc | Default Fonts (`<= 2` Arabic Families) |
|---|---|---|---|
| `school_presentation` | K-12 & high-school lessons / class projects | `setting -> challenge -> discovery -> application -> retrieval_quiz` (`4–6s` thinking interval) | `Cairo` + `Amiri` |
| `graduation_capstone` | University senior design & capstone defenses | `Hook & Problem -> System Architecture -> Implementation & Live Metrics -> Impact -> References` | `Noto Naskh Arabic` + `IBM Plex Sans Arabic` (+ `Space Grotesk` / `JetBrains Mono`) |
| `research_explainer` | Journal papers, theses & lab explainers | `Research Question -> Hypothesis & Methodology -> Empirical Findings & Charts -> Limitations & Takeaway` | `Noto Naskh Arabic` + `Markazi Text` |
| `stem_formula_walkthrough` | Math, physics, CS & engineering derivations | `Intuition -> Variables & Units -> Deterministic Derivation -> Worked Check -> Retrieval Quiz` | `Readex Pro` + `Cairo` (+ `JetBrains Mono` LTR) |

---

## 2. Dual Format Geometry Contracts (`16:9` & `9:16`)

### `16:9` Landscape Academic Stage (`1920 × 1080`, `30 fps`)
- **Top Persistent Chapter Header (`Y ∈ [40, 140]`, `X ∈ [80, 1840]`):** Chapter breadcrumb + segmented progress bar (`36–48px`).
- **Main Diagram / Chart Stage (`Y ∈ [165, 835]`, `X ∈ [80, 1840]`):** Single-stage diagram or `60/40` split (animated metric/chart left + architecture/formula card right).
- **Lower-Third Caption Strip (`Y ∈ [860, 1020]`, `X ∈ [120, 1800]`):** Synced RTL caption band (`44–64px`, `>= 4.5:1` WCAG contrast).

### `9:16` Portrait Mobile Safe-Zone Stack (`1080 × 1920`, `30 fps`)
- **Optical Horizontal Center `X = 510`**, Safe Text Box `X ∈ [105, 915]` (`MarginL=105`, `MarginR=165`).
- **Hook / Chapter Banner (`Y ∈ [276, 540]`):** `96–132px` headline.
- **Focal Chart / Diagram / Formula Card (`Y ∈ [560, 1120]`):** `X ∈ [105, 915]`.
- **Synced Study Captions (`Y ∈ [1140, 1480]`):** `>= 68px` sentence captions / `>= 104px` kinetic bursts.

---

## 3. Mayer's 6 Principles, BiDi Isolation & Typography Rules

1. **Segmenting:** Break concepts into `15–30s` chapters (proportionally scaled for short demos) with `0.3–0.6s` clean transitions.
2. **Redundancy & Modality:** On-screen visual cards hold concise labels/keywords (`<= 8` words/card); explanatory prose lives in voiceover and synced captions.
3. **Spatial & Temporal Contiguity:** Place labels adjacent to nodes/bars and highlight variables synchronously with narration timestamps.
4. **Coherence & Signaling:** Strip visual clutter; enforce `>= 4.5:1` WCAG contrast, `<= 2` Arabic font families (`Noto Naskh Arabic`, `Markazi Text`, `Cairo`, `IBM Plex Sans Arabic`, `Amiri`, `Readex Pro`), and persistent chapter breadcrumbs.
5. **RTL / BiDi Equation Isolation:** Wrap formulas (`E = mc^2`, `O(n log n)`), p-values (`p < 0.05`), units (`98.4%`, `-20.0 LUFS`), and DOIs/URLs in `<bdi dir="ltr">...</bdi>` (HTML) or Unicode `LRI..PDI` (`\u2066..\u2069`) inside outer `RLE..PDF` (`\u202B..\u202C`) in ASS/SRT. Keep `letter-spacing: 0` and never split Arabic strings by character (`SplitText chars`).
6. **Deterministic STEM & RGBA Glassmorphism Rendering:** Render equations, charts, and architecture graphs via vector code (`Manim`, `Mermaid`, `D3`, `SVG`, `Canvas2D`, Chromium transparent RGBA `swiss_editorial_card` / `frosted_glass_pill`), never via image-diffusion text generation or crude opaque `libass` boxes.

---

## 4. Zero-Collision 13-Skill Delegation Matrix

`academic-project-videos` coordinates (without replacing or colliding with) 13 installed educational, visualization, and presentation skills:
- **Math & STEM Derivations:** `manim-composer`, `manimce-best-practices`
- **Architecture & Workflow Diagrams:** `beautiful-mermaid`
- **Charts, Regressions & KPI Dashboards:** `d3-viz`, `chart-animation`, `animated-infographic`
- **Story Pages & Arabic Slides:** `frametell-story-pages`, `arabic-html-presentation`, `slideshow`
- **Lesson Pacing & Code Explainers:** `course-editor`, `explainer-producer`, `explainer-video`
- **HTML-to-MP4 Composition:** `hyperframes`

---

## 5. CLI Usage, Flagship Cloud Creative Trinity & Forensic QA

```bash
# 1. Generate a validated academic storyboard plan JSON
python scripts/academic_video_engine.py plan --mode graduation_capstone --format 16:9 --lang ar --title "مشروع التخرج" --duration 24 --out "<SCRATCH>/academic_plan.json"

# 2. Render a deterministic vector/diagram 16:9 or 9:16 MP4 with Chromium RGBA Glassmorphism / Swiss Editorial cards & EBU R128 audio
python scripts/academic_video_engine.py render-demo --mode research_explainer --format 9:16 --lang ar --duration 15 --out "<SCRATCH>/academic_demo_9x16"

# 3. Optional bulk-sweep (>15 paid clips) credit estimator (GATE 2)
python scripts/academic_video_engine.py estimate-gate2 --mode graduation_capstone --format 16:9 --ai-clips 2 --resolution 720p --out "<SCRATCH>/gate2_quote.json"
```

- **Quality-First Execution (`RULE #3`):** Use vector engines (`Manim`, `Mermaid`, `D3`, `SVG`, `Chromium RGBA`) strictly for accurate STEM formulas, charts, and diagrams; execute cinematic B-roll, voiceover, and scores directly on the **Flagship Cloud Creative Trinity** (`Google Flow` + `Flow Music Lyria 4` + `Google AI Studio`) autonomously without stalling standard projects on `GATE 2` (reserve `estimate-gate2` confirmation strictly for abnormal bulk sweeps exceeding `15+` paid video clips).
- **Media QA Gates:** Verify every rendered MP4 with `ffprobe` (`h264`, `yuv420p`, `30fps`, `aac 48000 Hz stereo`), `ebur128` loudness (`-20.0 LUFS ± 1.2 LU` for spoken academic narration or `-14.0 LUFS ± 1.2 LU` for synthetic non-speech demos, `TP <= -1.5 dBTP`), full-resolution keyframe inspection (`read_file`), and **`0.65x` (`atempo=0.65`)** Arabic phoneme slicing on any generated speech track.
