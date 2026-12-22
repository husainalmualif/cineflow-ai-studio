# Audio-to-Video Director (`audio-to-video-director` `v1.0.0`) & Pure-Stdlib FFmpeg/Python DSP Engine (`route_18`)

## 1. Overview & Anti-Collision Positioning

`audio-to-video-director` (`route_18_audio_to_video_director`) starts from **any existing audio file** (`.wav`, `.mp3`, `.m4a`, `.flac`, or `.mp4` audio track) to run **pure-stdlib Python 3.9+ + FFmpeg/FFprobe DSP analysis**, classify across **7 distinct genres**, build a dual-geometry **`16:9` (`1920×1080`)** and **`9:16` (`1080×1920`, `X = 510` optical center)** montage direction plan, and render an **unwarped-audio synchronized MP4** combining **Flagship Cloud Creative Trinity plates (`Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1`)** or real `Track A` media.

- **Bundled Repo Mirror:** [`ecosystem/audio-to-video-director/SKILL.template.md`](../ecosystem/audio-to-video-director/SKILL.template.md) and [`ecosystem/audio-to-video-director/scripts/audio_to_video_engine.py`](../ecosystem/audio-to-video-director/scripts/audio_to_video_engine.py) (materialized to `~/.gemini/config/skills/audio-to-video-director/SKILL.md` via [`scripts/sync_ecosystem_skills.py`](../scripts/sync_ecosystem_skills.py) with zero skill-name collisions).
- **Explicit Existing-Audio Precedence (`scripts/ecosystem_audio_hub.py`):** Briefs containing `.wav`/`.mp3`/`.m4a`/`.flac` or phrases like `"audio to video"`, `"from this audio"`, `"ملف صوتي"`, `"صوت إلى فيديو"`, `"تحليل صوت"`, `"لطمية"`, `"أنشودة"`, `"خطبة"`, `"تواشيح"`, `"نعي"` route directly to `audio-to-video-director` (`route_18_audio_to_video_director`) without falsely enabling `flowmusic.app` music generation or overriding with `song2mv`/`podcast-video` unless explicitly requested.

---

## 2. R1 — Deep Audio Study Engine (`audio_study.py`)

- **Zero Third-Party DSP Dependencies:** Uses only Python 3.9+ standard library (`math`, `array`, `struct`, `statistics`, `re`, `json`, `subprocess`) + `ffmpeg` / `ffprobe` (zero `librosa`, `numpy`, `scipy`, `pydub`, `Pillow`, or `soundfile`).
- **Pre-Decode Validation (`probe_audio_file`):** Runs `ffprobe -v error -show_streams -show_format -of json` before decoding; raises `ValueError` on missing, 0-byte, corrupt, or `audio_streams == 0` inputs.
- **Bounded-Memory Streaming:** Streams `1s` (`48,000`-sample) mono `s16le` PCM chunks from `ffmpeg -vn -ac 1 -ar 48000 -f s16le pipe:1` and downsamples `timeline_series` uniformly with peak-preserving stride to `<= 3000` points for `> 180s` recordings.
- **Multirate Radix-2 Cooley-Tukey FFT (`20ms` hop, `50 Hz` frame rate):**
  1. `sub_chest_35_130_hz`: `24:1` boxcar decimation (`2000 Hz`, `256`-pt FFT, bins `5..17`).
  2. `vocal_300_3400_hz`: `4:1` boxcar decimation (`12000 Hz`, `256`-pt FFT, bins `6..73`) + `vocal_modulation_index` (`4–12 Hz` syllabic AM + `spectral_flatness_mid`) separating syllabic speech/vocals from sustained mid-range instruments.
  3. `perc_4000_10000_hz`: `48000 Hz`, `256`-pt FFT, bins `21..53`.
- **Rhythm vs `0-BPM Rubato`:** Octave-checked onset autocorrelation (`48–190 BPM`, `4/4` or `3/4`) vs `is_rubato = True` (`bpm = 0.0`) for speeches, lectures, podcasts, `0-BPM` Nai laments, `< 1.5s` clips, and silent inputs (`is_silent = True`).
- **Speech Islands, Turn-Switch Density & Loudness:** FFmpeg `silencedetect` (`-32 dB`, `0.35s`) + per-island `centroid_proxy` & `turn_switch_density` (`|Δcentroid_norm| >= 0.18` or `|Δrms_db| >= 4.5`), `ebur128=peak=true`, and `.srt`/`.lrc`/`.txt` ingestion (BOM, CRLF, HTML stripping, multi-timestamp LRC expansion).

---

## 3. R2 — 7-Genre Classification & Dual-Geometry Director (`genre_director.py`)

| Genre ID | Acoustic Signature | Visual & Typography Rules |
|---|---|---|
| `latmiya_hussainiya` | Chest-latm `35–130 Hz` (`54–140 BPM`) OR `0-BPM` Nai vocal lament | Karbalaei chiaroscuro (`#080708`), `Amiri` + `Noto Kufi Arabic`, **`respectful_reverence_lock: true`**, `allow_instrument_imagery: false` |
| `islamic_nasheed` | Warm `60–122 BPM` Daf pulse + syllabic vocal (`mod >= 0.25`) | Luminous geometric arabesque, `Aref Ruqaa` (`ة` ZWJ guard) + `El Messiri` |
| `song_vocal` | Full-band vocal + `perc_4000_10000_hz` transients + beat grid | Beat-grid velocity cuts & lyric bursts (`Cairo` / `Lyon Arabic Display` fallback) |
| `instrumental_music` | Rhythmic tempo with `vocal_modulation_index < 0.25` | Zero-word kinetic stage + **50 Design Schools** (`typography_engine.resolve_design_school`) |
| `lecture_khutbah` | `0-BPM` single-speaker islands (`mean_island >= 2.2s`, low `turn_switch_density`) | Chapter cards, `IBM Plex Sans Arabic` + `Cairo`, linear-only voice gain (`-16.0 / -14.4 LUFS`) |
| `podcast_dialogue` | `0-BPM` alternating-register turns (`turn_switch_density >= 0.18`) | Speaker turn badge + `X = 510` quote cards (`Cairo` + `Tajawal`) |
| `spoken_word_or_general` | Sparse dramatic speech or deterministic fallback (`max < 0.42` / silent) | Editorial waveform & phrase holds (`El Messiri` + `Cairo`) |

- **`9:16` (`1080×1920`, `30fps`):** `optical_center_x = 510`, `MarginL = 105`, `MarginR = 165` (`X ∈ [105, 915]`), Hook `Y ∈ [276, 560]`, Stage `Y ∈ [570, 1110]`, Captions `Y ∈ [1130, 1480]` (`104–156px` bursts, `>= 68px` speech captions).
- **`16:9` (`1920×1080`, `30fps`):** Header `Y ∈ [40, 140]` (`36–48px`), Stage `Y ∈ [165, 835]`, Lower-Third Captions `Y ∈ [860, 1020]` (`48–68px`).
- **Font Vault & RTL Safety:** Resolves `ARABIC_STUDIO_FONTS_DIR` -> `~/.gemini/config/fonts/arabic-studio` -> `resources/arabic-studio/` (`v3.0.0`, `29` `SIL OFL 1.1` fonts + `open_fallback_slug` remapping), wrapping ASS/SRT lines with `RLE..PDF` and `LRI..PDI` without breaking cursive Arabic words.
- **Quality Continuity (`GATE 1B`) & Bulk-Only `GATE 2` Guard:** Run `lint_flow_credit_waste_7_causes` + `audit_generative_shot_feasibility` before generating flagship `Google Flow` clips and proceed autonomously on standard projects; reserve explicit `GATE 2` user confirmation (`--gate-1b-approved --gate-2-approved` for CLI `--ai-clips > 0`) strictly for abnormal bulk sweeps exceeding `15+` paid clips.

---

## 4. R3 — `Track A` Cutter, Offline Diagnostic Compositor & Immutable Audio Spine (`procedural_renderer.py`)

- **Dirty-Rect RGB24 Procedural Canvas:** Pre-bakes static genre/Design-School background plates once per render and updates only dirty bounding rectangles per frame before piping `rgb24` to `ffmpeg` (`libx264 -profile:v high -level:v 4.2 -pix_fmt yuv420p -color_primaries bt709`).
- **`Track A` Local Media Mode (`--media-clips`):** Normalizes arbitrary images and variable-framerate/HDR10/HLG videos via `zscale + tonemap=hable` + `Scale-to-COVER` + exact frame-count trimming (`|video_dur - source_audio_dur| <= 0.1s`).
- **Immutable Audio Spine:** NEVER applies `atempo` time-stretching, pitch-shifting, or dynamic compression (`loudnorm`/`acompressor`) to the input audio. For `lecture_khutbah` (when `--preserve-raw-gain` is not set), applies strictly fixed linear gain (`volume=<delta>dB` clamped so `true_peak <= -1.0 dBTP`).
- **Forensic Audit:** Runs stream-level `ffprobe`, `ebur128`, `libass` `fontselect:` + dual-geometry pixel-bbox verification (`skipped_no_text_events` on zero-word mode), keyframe extraction, and `atempo=0.65` phoneme checks when auditing Arabic speech.

```bash
# Integrated CLI Quickstart (via scripts/lint_package.py)
python scripts/lint_package.py audio-study path/to/audio.mp3 --out out/study.json
python scripts/lint_package.py audio-to-video path/to/audio.mp3 --formats 16:9 9:16 --out-dir out/a2v_render
python scripts/lint_package.py route-ecosystem "Convert this audio_track.mp3 audio to video in 9:16"
```
