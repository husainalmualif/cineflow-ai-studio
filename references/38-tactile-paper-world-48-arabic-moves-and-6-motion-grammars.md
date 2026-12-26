# Reference 38 — Tactile Two-Layer Paper-World Collage, 48 Whole-Layer Shaped-Arabic Canvas Moves, 6 Deterministic `seek(t)` Motion Grammars, Frame-Exact `setpts=N` Compositing & Dual-Pass Post-Mix ASR QA (`CineFlow AI Studio v18.8.1`)

## 1. Purpose & Clean-Room Architecture (`Apache-2.0`)
`CineFlow AI Studio v18.8.1` replaces flat digital CSS polygon cutouts and ad-hoc text animations with mathematically grounded tactile materiality, HarfBuzz-safe Arabic canvas motion, deterministic pure-function `seek(t)` rendering, frame-exact `setpts=N` overlay locking, zero-loop B-roll guards, explicit `sRGB -> BT.709` color piping, and Dual-Pass Post-Mix ASR Intelligibility verification.

- **Registry:** `resources/arabic_48_text_moves_and_6_motion_grammars.json`
- **Engine:** `scripts/tactile_collage_and_48moves_engine.py` (pure Python 3.9+ stdlib, zero third-party deps)
- **CLI Command:** `python scripts/lint_package.py tactile-motion-craft ...`
- **MCP Tool `#53`:** `cineflow_tactile_collage_and_48_text_moves` (in `mcp/craft_stdio_server.py`)

---

## 2. Tactile Two-Layer Fibrous Paper-World Materiality
Flat single-layer CSS `clip-path: polygon(...)` zig-zags and rectangular `box-shadow` cutouts are **banned** for paper/collage worlds:
1. **4-Octave Fibrous Paper + 420 Micro-Fibers:** Composite four value-noise spatial octaves (`7px`, `26px`, `110px`, `420px`) via `overlay` + `420` seeded quadratic Bezier fibers.
2. **Two-Layer 3-Octave Value-Noise Torn Rims:**
   `rough(x, s) = vn(x/90, s)*26 + vn(x/23, s+17)*13 + vn(x/6, s+41)*7`
   Apply independent seeds to an outer off-white fibrous rim (`#FBFAF5`/`#EDECE6`, `5–11px` outset) and inner textured colored sheet, cast real directional shadows (`drop-shadow` / canvas shadow), and tilt pieces `2°–12°` (never `0°`).
3. **Cohesive Paper-World Props & Transitions:**
   - Rotating brand-colored focal Sun with **`40` radial ticks**.
   - Spill-free `#FF00FF` matte alpha keyer (`clip((1 - clip((min(R,B)-G)/bg) - 0.06) / 0.88)`) preserving fine hair alpha + **`3.5px` 16-angle radial dilated `#EDECE6` cutout rim**.
   - Real `destination-out` circular-punched perforated postage stamps, woven geometric ribbons (`makeRibbon`), circular ink seals (`seal`), `2fps` stepped grain (`Math.floor(f/2)`), and `4` motion-blurred world transitions (`tear`, `stamps`, `ribbon`, `iris`, `7–14` temporal sub-samples).

---

## 3. Whole-Layer HarfBuzz-Shaped Arabic Canvas Law (`48` Moves = `4 × 12`)
> **Iron Law:** Draw complete connected Arabic text (with diacritics) **once** onto an offscreen canvas (`ctx.direction = "rtl"`), then slice or transform **only on integer pixel boundaries**. Per-character DOM splitting is permanently forbidden (`ARABIC_CHARACTER_SPLITTING_FORBIDDEN`).

- **`kinetic_01..12`:** Underdamped spring, gravity bounce + Gaussian `bell()` squash, pendulum, skid-shear, `43Hz` press-stamp tremor, spine unfurl, non-mirroring `2.5D` card flip, spiral, zero-G land, arced leap, plucked string, precision RTL rail glide.
- **`mask_01..12`:** Caret wipe, iris, cinema curtain, dual-harmonic wave, shutters, halftone print dots, clock sweep, 2-harmonic torn edge, **`mask_09` Highlighter Lead-and-Reveal**, ink-blots, transform handles, 3-pass calligraphic brush nib.
- **`fx_01..12`:** 5-ghost echo, **`fx_02` metallic specular sweep + 4-pt stars**, 17-slice glitch, back+front 3D orbital sparks, **`fx_05` 15-layer 3D extruded sculpt**, 3-way RGB dispersion, isolated neon contour, pixel coalesce, 108-col glass wave, 12-sample rack-focus bokeh, 32-row water reflection, 36-star dust.
- **`shape_01..12`:** Newspaper fold, `6×4` mosaic, 100-slice ribbon wave, opposing drawers, 10-pleat accordion, 7-strip airport split-flap, quote chevrons, baseline rule rise, 4-quadrant merge, magnetic snap, 6-row slice cascade, live cursor marquee.

---

## 4. Six Deterministic Pure-Function `seek(t)` Motion Grammars & Firewall
Zero `setTimeout`, zero CSS `@keyframes`, and zero runtime `Math.random()`:
1. **`01_kinetic_typography`:** Scale contrast `>= 1:2.5`, key-word slam (`2.4 -> 1`, blur `26 -> 0`, `0.2s` shake), `6–8` alternating crowd rows, `0.9s` squeeze, **`1`-frame hard vanish cut (never fade)**, `0.4–0.6s` silent hold with blinking caret.
2. **`02_bento_grid`:** Unequal tiles (`<= 6`), `1` live micro-detail per tile; hero expands by animating **real `left/top/width/height` (`expo.inOut`), never `CSS scale()`** (`BENTO_CSS_SCALE_DISTORTION_FORBIDDEN`).
3. **`03_paper_collage`:** Two-layer seeded torn SVG/Canvas, `drop-shadow` lift (`12->46->15px`), `3D rotateY` photo flip, camera zoom-through.
4. **`04_documentary_map`:** Real `TopoJSON` polygons, `45°–55°` tilt, Great-Circle SLERP 3-stroke glow, Haversine `km` counter.
5. **`05_glass_3d` (`RULE #3` Scoped):** `RoundedBoxGeometry` + `MeshPhysicalMaterial` + `PMREMGenerator` bright/dark studio strips + `alphaTest: 0.5` opaque slab — **strictly scoped to `5–8s` UI/chart/logo moments**; never replaces flagship Cloud Creative Trinity cinema (`RULE3_GLASS_3D_CINEMA_SUBSTITUTE_FORBIDDEN`).
6. **`06_doodle_sketch`:** `44`-point imperfect overlapping marker loop (`1 + 0.045*sin(0.5i) + 0.0014i`) + **`7Hz` 3-seed `feTurbulence + feDisplacementMap` boil** + circle-to-arrow morph (`back.out(3)`). Blocked in `sacred_elegy_or_khutbah` and `academic_stem_capstone` (`I5`).

---

## 5. Parallel CDP `sRGB -> BT.709` Pipe, Frame-Exact `setpts=N` Sync & Dual-Pass Post-Mix ASR QA (`v18.8.1`)
- Launch headless Chrome (`4` parallel CDP workers) with `--force-color-profile=srgb` and pipe frames to FFmpeg with explicit `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709` and `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`.
- **Frame-Exact `settb=1/30,setpts=N` Overlay Lock (`build_frame_exact_overlay_mux_spec`):** Always normalize both the H.264 B-frame spine and intra-only RGBA overlay streams (`[0:v]settb=1/30,setpts=N[sp];[1:v]settb=1/30,setpts=N[ov];[sp][ov]overlay=0:0`) to eliminate `+1-frame` (`33.3ms`) edit-list PTS drift across graphic cuts.
- **Integer Cut-Frame Dispatch & Haze-Free `destination-out` (`audit_integer_window_boundaries_and_cutout_haze`):** Dispatch full-screen graphic windows strictly by integer EDL cut frames (`f >= start_frame && f < end_frame`), never rounded float seconds, and never apply `globalAlpha < 1.0` + full-canvas zoom directly over a `destination-out` live-video cutout.
- **Zero-Loop-Jump Short B-Roll Guard (`plan_zero_loop_broll_segment`):** Never use `-stream_loop -1` on visible B-roll clips (prevents mid-shot or 1-frame-before-cut loop-back flashes); pull `trim_start_s` earlier when source duration allows or apply gentle `setpts` slow-motion before `fps=30`.
- **Deadlock-Free Dual-Pass Post-Mix ASR (`build_safe_whisper_f32le_decode_spec` + `audit_post_mix_asr_intelligibility`):** Decode audio through `ffmpeg -ac 1 -ar 16000 -f f32le pipe:1` into `np.float32` and run `faster-whisper` with `device="cpu", compute_type="int8"` (bypassing PyAV `metadata_errors` incompatibilities and multi-instance Windows CTranslate2 CUDA hangs), passing Check `#8` (`ratio >= 0.60`, `0` masked windows).

---

## 6. CLI & MCP Tool `#53` Quickstart
```bash
# Route a tactile world & whole-layer Arabic moves
python scripts/lint_package.py tactile-motion-craft --brief "Editorial paper cutout festival reel" --grammar auto --genre cultural_event_coverage

# List all 48 moves or 6 motion grammars
python scripts/lint_package.py tactile-motion-craft --list-family all
python scripts/lint_package.py tactile-motion-craft --list-grammars

# Audit Dual-Pass Post-Mix ASR Intelligibility & print explicit BT.709 FFmpeg args
python scripts/lint_package.py tactile-motion-craft --raw-asr "ليالي السوق تجمع الفرح والطيب" --mixed-asr "ليالي السوق تجمع الفرح والطيب" --bt709-args
```
- **MCP Tool `#53` (`cineflow-craft-mcp`):** `cineflow_tactile_collage_and_48_text_moves`
