# Reference 41 — Acoustic Worldizing (`FFmpeg afir`) & Physical `48kHz` Foley Synthesis (`v20.0.0`)

## 1. Purpose
Freezes flat metadata-only SFX bloat and upgrades `CineFlow AI Studio` to physical spatial acoustics grounded in **Walter Murch's Worldizing**, **OpenAIR Room Impulse Responses (`RIR`)**, **ISO 9613-1 Atmospheric Air Absorption**, **Woodworth Binaural `ITD/ILD`**, and real `48kHz` stereo synthesis backing all `42` entries of `resources/tactile_foley_42_catalog.json`.

## 2. Core Engine & Registry
- **Engine:** [`scripts/acoustic_worldizing_foley_engine.py`](../scripts/acoustic_worldizing_foley_engine.py)
- **Registry:** [`resources/acoustic_rir_and_modal_presets.json`](../resources/acoustic_rir_and_modal_presets.json) (`12` spaces + `42` physical foley presets)
- **CLI:** `python scripts/lint_package.py acoustic-worldize-foley --space stone_courtyard --distance 2.2 --azimuth 25 --foley-id wax_stamp_thump`
- **Craft MCP Tool `#56`:** `cineflow_acoustic_worldize_and_foley`

## 3. Worldizing Physics & `FFmpeg afir` Graph
- **Synthetic/Measured `48kHz` Stereo RIR (`build_synthetic_rir_48khz`):** Direct pulse + `6-tap` geometric early reflections (`5–60 ms`) + HF-damped diffuse exponential tail (`rt60_s`, `hf_damping_hz`), guarded by `assert_not_source_archive_target`.
- **Spatial Propagation (`compile_worldizing_afir_and_spatial_spec`):**
  - Inverse-square attenuation (`1 / max(d_m, 0.35)`) & Direct-to-Reverberant (`D/R`) balance.
  - **ISO 9613-1** HF atmospheric absorption (`dB/m` at `1/2/4/8 kHz`).
  - **Binaural `ITD`** (`0.0–0.65 ms` Woodworth formula) + constant-power `cos/sin` **ILD** (`L² + R² = 1`).
  - **Acoustic Occlusion** (`none`, `curtain_fabric`, `glass_pane`, `wooden_door`, `concrete_wall`) lowering cutoff and boosting diffracted wet reflection.
  - Emits native multi-branch `FFmpeg afir=dry=0:wet=...:irnorm=1` filtergraphs (FFmpeg 7/8 compatible, preserving stereo buses when `input_channels=2`).

## 4. Physical `48kHz` Foley Synthesis (`42` Archetypes)
- **Modal Resonance Bank** ($\sum A_n e^{-t/\tau_n}\sin(2\pi f_n t)$ + mallet impulse): stamps, shutters, glass/UI clicks, cinema sub hits.
- **Granular Surface Friction** (resonator-filtered deterministic micro-grains): `reed_qalam_stroke`, `pen_nib_glide`, `paper_grain_settle`, `page_flip_crisp`, `cloth_whip_pass`.
- **Karplus-Strong Waveguide Delay Line:** tonal chimes, shimmer risers, mechanical sliders.
- All synthesized stems normalize strictly below `-1.5 dBFS` (`0` clipped PCM samples) and measure exact `measured_peak_ms` for `target_cut_s + 1f - peak_ms` alignment.
