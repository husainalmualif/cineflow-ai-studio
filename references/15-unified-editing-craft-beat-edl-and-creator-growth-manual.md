# 15 — Unified Editing Craft, Energy-Wave Beat-EDL, Audio/Caption Engineering & Creator Growth Manual (`v9.1.0`)

This standalone handbook consolidates the complete mathematical formulas, FFmpeg pipelines, specialist review rubrics, and creator growth frameworks natively implemented in `scripts/standalone_craft_engines.py`. Every capability documented here runs **100% standalone** inside `cineflow-ai-studio` without requiring external plugins or causing `SKILL.md` namespace collisions.

---

## 1. Energy-Wave Beat-EDL Planning & Dual-Layout Montages

Executed via `plan_energy_matched_beat_edl()` in `scripts/standalone_craft_engines.py` and exposed on the CLI as:

```bash
python scripts/lint_package.py plan-beat-edl --bpm 120 --duration 30 --finish-style white_flash_montage
```

### 1.1 Four-Stage Beat-Locked Montage Pipeline
1. **Beat Grid & Energy Curve (`beats_s`, `energy_wave`):**
   - Extract downbeats and snare transients or synthesize an exact tempo grid (`60.0 / bpm`).
   - Map normalized musical energy (`0.0 .. 1.0`) across a 3-act envelope:
     - **Hook Spike (`0% – 8%`):** High energy (`>= 0.85`) with immediate visual punch-in.
     - **Body Escalation (`8% – 72%`):** Rising groove (`0.42 -> 0.78`) alternating shot scales (`WIDE <-> MEDIUM / CU`).
     - **Climax Drop (`72% – 100%`):** Rapid-fire peak density (`0.84 -> 0.98`) resolving cleanly on the final bar boundary.
2. **Semantic Clip Scoring:**
   - Every candidate clip is scored per beat slot using:
     `score = 0.55 * (1 - |clip_energy - beat_energy|) + 0.30 * (quality / 10) + scale_contrast_bonus - penalties`
   - Penalties automatically suppress clips with burned-in third-party text (`-0.35`), insufficient source duration (`-0.40`), or consecutive clip repetition (`-0.65`).
3. **Editorial Controls (`beat_stride`, `lead_clip_id`, `pin_map`, `exclude_ids`):**
   - `lead_clip_id`: Locks the single strongest visual clip to `00:00` regardless of timeline order.
   - `pin_map`: Pins specific clips to exact beat indices (e.g., product reveal on beat `16`).
   - `dynamic_energy_density`: Automatically modulates `beat_stride` (`1x` stride on drops `>= 0.78`, `2x` stride on mid-groove, `3x–4x` holds on calm passages).
4. **Finishing Layouts (`finish_style`):**
   - `clean_cut`: `1080x1920` center-cropped `setsar=1,format=yuv420p` stream with optical zoom punches on high-energy beats.
   - `white_flash_montage`: Exponentially decaying 4-frame white-flash exposure pulse (`180 * exp(-14 * T)`) triggered on high-energy beat drops (`>= 0.78`).
   - `overunder_960x1080`: Dual-action vertical split stacking two `1080x960` streams (`vstack=inputs=2`) into a single `1080x1920` frame.

---

## 2. Non-Pumping Speech-Lookahead Audio Ducking

Executed via `build_speech_ducking_envelope()` (`python scripts/lint_package.py ducking-envelope`).

### 2.1 Why Keyframed Lookahead Beats Live Sidechain Compression Alone
Live compressors react *after* the first consonant hits and release prematurely during `0.3s–0.7s` speaker breaths, causing audible background-music "pumping". CineFlow's deterministic speech-envelope planner enforces four acoustic constants:
- **Pre-Syllable Ramp-Down (`150 ms`):** Music reaches full duck depth (`-12 dB` below its `-6 dB` bed, i.e., `-18 dB`) *before* the speaker's first phoneme begins.
- **Pause Bridge (`0.85 s`):** Any silence gap `< 0.85 s` between consecutive spoken phrases is bridged into a single continuous duck window — zero breath pumping.
- **Post-Word Hold (`200 ms`):** Holds the ducked floor briefly after the final syllable so room decay stays intelligible.
- **Smooth Recovery (`500 ms`):** Linear/S-curve swell back to nominal bed level during intentional B-roll showcases (`>= 0.85 s`).

When live stream mixing is required without word timestamps, use the calibrated FFmpeg fallback emitted by the engine:
`[1:a]volume=-6.0dB[bgm];[bgm][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=500[ducked]`

---

## 3. Mobile & Broadcast Caption Engineering (`WCAG >= 4.5:1`)

Executed via `audit_mobile_caption_styling()` (`python scripts/lint_package.py caption-audit`).

| Parameter | Vertical `9:16` (`1080x1920`) | Landscape `16:9` (`1920x1080`) | Engineering Rationale |
| :--- | :--- | :--- | :--- |
| **Max Lines per Cue** | `2` (`1` in punchy word-pop) | `2` | A 3rd line covers the speaker's mouth/chin and exceeds saccade time. |
| **Max Characters / Line** | `32` (`68 px` sentence) / `14` (`144 px` punchy) | `42` (`52 px`) | Prevents horizontal eye-travel fatigue and edge clipping. |
| **Pixel Width Fit Formula** | `chars * factor * font_px <= 900 px` | `chars * factor * font_px <= 1728 px` | `factor = 0.44` (mixed case / Arabic), `0.55` (ALL CAPS), `0.35` (condensed). |
| **Reading Speed Ceiling** | `<= 17.0 CPS` (~170 WPM) | `<= 17.0 CPS` | Broadcast readability ceiling for sound-off mobile viewers. |
| **Cue Duration Window** | `1.0 s – 6.0 s` (`>= 0.35 s` word-pop) | `1.0 s – 6.0 s` | `< 1.0 s` flickers; `> 6.0 s` causes involuntary re-reading. |
| **Inter-Cue Gap** | `0 frames` or `>= 2 frames` (`>= 66 ms`) | `0 frames` or `>= 2 frames` | A 1-frame gap (`16–33 ms`) registers visually as a glitch flash. |
| **Platform UI Safe Zone** | Bottom `>= 420 px` (`22%`), Top `>= 230 px` (`12%`), Right `>= 180 px` | `10%` title-safe inset | Clears TikTok & Instagram Reels caption blocks, top headers, and right engagement rail. |
| **Contrast Standard** | `#F2F2F2` on `75%` dark plate or `4 px` dark stroke | `#F2F2F2` on `75%` dark plate | Guarantees WCAG `4.5:1` luminance contrast over bright/moving highlights. |

---

## 4. The Multi-Specialist Editing Craft Council

Executed via `run_specialist_craft_council()` (`python scripts/lint_package.py craft-council --specialist all`).

1. **Short-Form Strategist (`shortform_strategist`):**
   - First cut MUST land at `<= 3.0 s`; delete all opening branded logo intros.
   - Frame 1 combines a specific visual hook + specific spoken/on-screen premise (`1.5–2.5 s` shot cadence; visual change every `<= 3 s` in the first `15 s`).
   - Faces and primary graphics stay inside the centered `900x1400` safe box; text stays inside `0.12H .. 0.78H`.
2. **Long-Form Retention Editor (`retention_editor`):**
   - Two-clock architecture: **Visual Changes** inside `5 s`, every `10–20 s` during minute 1, and never `> 40 s` apart (any `> 40 s` static stretch is a retention cliff); **Pattern Interrupts** (audio sting + super + format reset) every `60–90 s` after `1:00`.
   - Specific payoff stated by `0:20`; cut filler and restatement sentences directly on word timings.
3. **Trailer Editor (`trailer_editor`):**
   - Three-act duration split: **Act 1 Setup (`35%`)** at `2.0–3.0 s` cuts -> **Act 2 Escalation (`30%`)** at `1.0–1.5 s` cuts -> **Act 3 Halving Montage (`35%`)** stepping `1.0 -> 0.5 -> 0.25 -> 0.13 s`.
   - Mandatory `1.0–2.0 s` near-silence dropout immediately before the main title impact, followed by a `~5 s` post-title **BUTTON** (memorable final beat/line after the title card).
4. **Seamless Loop Specialist (`seamless_loop`):**
   - Hard cut on position- and velocity-matched first/last frames — **never** place a fade or dissolve at the loop seam.
   - Trim audio to an exact whole number of musical bars (`bars * 4 * 60 / bpm`) with constant energy and zero fade-out.
5. **Multicam Podcast & Product Review Specialist (`podcast_and_review`):**
   - **Podcast (`16:9` full episode & `9:16` vertical clips):** Every vertical clip opens on a written hook card; switch cameras with `0.35 s` J/L-cut reaction leads; verify every edit seam; master dialogue to `-16 LUFS` (long-form) or `-14 LUFS` (Reels).
   - **Tracked Product Review (`9:16`):** Align cuts and callout cards to **speech-energy onsets** (not raw ASR padding), track physical hardware/product movement smoothly, render a `12–17` frame contact sheet before full render, and strictly verify prices/dates/codes without inventing figures.
6. **Arabic Talking-Head Visual Polish (`arabic_visual_polish`):**
   - **Soft Hair Cutout & Spill Cleanup:** BiRefNet-grade alpha matting (`1.5 px` soft hair feather + `3 px` edge room-spill desaturation) enables clean behind-head Arabic Kashida typography and 3D depth layering.
   - **Exploded 3D Layer Callouts (`تفكيك الطبقات`) & Ink Machine Explainers:** Separate UI/hardware into `64 px` Z-spaced planes at `60fps` with `2 px` leader callouts, or draw mechanical internals from primary-source physics before animating flow arrows.
   - **Profile-Grid `9:16` Reel Cover & YouTube Thumbnails:** Keep all title words (`<= 5` words, `<= 2` lines) and badges inside the centered `1:1` square over a high-contrast warm cream (`#F0EEE6`) or theme surface so the Instagram profile grid never crops a single letter; verify legibility at `12%` phone-thumbnail width.

---

## 5. Creator Growth Engine: 22 Hook Archetypes, Anti-AI Humanizer & `3x Median` Outliers

Executed via `generate_viral_hooks_and_outliers_plan()` (`python scripts/lint_package.py hooks-outliers`).

### 5.1 22 Proven Short-Form Hook Formulas (`HOOK_22_ARCHETYPES`)
Every script hook is generated in the creator's recording language (`ar` or `en`) across 22 distinct structural formulas — including *Contrarian Myth Break*, *Specific Metric Proof*, *Negative Mistake Warning*, *Curiosity Open Loop*, *Before/After Delta*, *Wide Funnel Door & Bridge* (wide relatable tension -> bridge -> pivot -> niche pearl -> soft ask), and *4-Beat Making-Of* (setting -> action -> real numbers result -> moral at the end).

### 5.2 Anti-AI Humanizer Gate
Scans scripts in Arabic and English for synthetic LLM filler (`"في عالمنا المتسارع"`, `"نقلة نوعية غير مسبوقة"`, `"لا يقتصر الأمر على"`, `"in today's fast-paced world"`, `"delve into"`, `"unlock the power"`) and sentences exceeding `22` spoken words, returning a `0..100` `human_score` and spoken runtime estimate (`words / 2.4` seconds).

### 5.3 `3x Account Median` Outlier Math & Creator Style Cloning
1. **Why Median Beats Raw Views:** `50,000` views is noise on a `2M` account and viral on a `5K` account. Collect organic (non-sponsored) reels aged `7..180` days; require `>= 10` reels (otherwise mark `sample_too_small`).
2. **Outlier Score:** `x_median = reel_views / account_median_views`. Reels scoring `>= 3.0x` are structural outliers proven beyond follower loyalty; the engine ranks them and synthesizes `5` adapted remake angles.
3. **Creator Style Fingerprint & Searchable B-Roll Taxonomy:** Measures `cuts_per_minute`, `avg_shot_s`, `punch_in_scale`, `caption_band_y_pct`, `broll_overlay_ratio`, and optional **Vox halftone paper-collage** photo layer animation (`6–15 s` cutouts on textured paper plates), paired with a one-line-per-clip grep-ready B-roll catalog (`orientation`, `duration`, `location`, `is_self`, `tags`).

---

## 6. Clean-Room Licensing & Attribution Note

All Python implementations in `scripts/standalone_craft_engines.py` and technical documentation in this manual are clean-room original works distributed under `Apache-2.0`. Conceptual and workflow inspirations acknowledge permissive open-source community contributions including `vidmoat/skills` (`Apache-2.0` / `CC-BY-4.0`), `ziadabdelkarim/beat-synced-edit` (`MIT`), `majedalzaabi/video-ad-editor` (`MIT`), and `melvynx/video-agent-skills` (`MIT`).
