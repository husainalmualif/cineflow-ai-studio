# Audio Study, Open/Custom Arcs, Font/Motion Diversity & Interactive Montage Playbook (`v2.2.0`)

## 1. Pure-Stdlib DSP Signal Pipeline (`scripts/audio_study.py`)

`audio_study.py` runs deterministically on Python `3.9+` using only the Python standard library plus `ffmpeg`/`ffprobe`:

1. **Pre-Decode Validation (`probe_audio_file`)**: Verifies existence, non-zero size, supported extension (`.wav`, `.mp3`, `.m4a`, `.flac`, `.mp4`), and `ffprobe` audio stream validity.
2. **Bounded-Memory Chunked Streaming**: Streams `1s` (`48,000` samples) chunks at `20 ms` (`50 Hz`) hop frames and downsamples `timeline_series` (`<= 3000` pts for `> 180s`).
3. **Multirate Radix-2 Cooley-Tukey FFT**: `sub_chest_35_130_hz` (`24:1` decimation), `vocal_300_3400_hz` (`4:1` decimation), `perc_4000_10000_hz` (`48 kHz` dual-window FFT).
4. **Open Duration Default & Optional Highlight Arc Selector (`select_best_audio_window`)**:
   - Without `--target-duration`, the engine renders the **full un-trimmed natural audio duration**.
   - With any explicit `--target-duration <sec>`, slides at `0.5s` step, scans `20ms` PCM RMS valleys around `[edge - 3.5s, edge + 3.5s]`, snaps cleanly at `transcript_gap` -> `silence_interval` -> `rms_valley`, and emits `edge_{start,end}_065x.wav` (`atempo=0.65`) for offline phoneme boundary QA.

---

## 2. Flexible Formats, 8 Font Profiles, Larger Safe-Zone Text & Kinetic Motion

### 4 Safe-Zone Formats (`templates/genre_presets.json`)
| Format | Dimensions | `safe_box` | `optical_center_x` | Default Hook / Caption Range |
|---|---|---|---|---|
| `9:16` | `1080×1920` | `x: 60..960, y: 252..1532` | `510` | Hook `122–188px` / Caption `114–184px` (`dense_floor: 92px`) |
| `16:9` | `1920×1080` | `x: 80..1840, y: 40..1020` | `960` | Header `56–112px` / Caption `68–132px` |
| `4:5` | `1080×1350` | `x: 60..1020, y: 100..1250` | `540` | Hook `96–156px` / Caption `88–148px` (`dense_floor: 76px`) |
| `1:1` | `1080×1080` | `x: 60..1020, y: 80..1000` | `540` | Hook `88–144px` / Caption `80–136px` (`dense_floor: 68px`) |

### 8 Diverse Arabic Font Profiles (`--font-profile`)
- `sacred_naskh` (`Scheherazade New Bold`, optical `×1.24`, OFL fallback `Amiri-Bold.ttf`)
- `kufi_monumental` (`Reem Kufi Bold` + `Noto Kufi Arabic Bold`, optical `×1.12 / ×1.00`)
- `ruqaa_calligraphy` (`Aref Ruqaa Bold` ZWJ guard + `El Messiri Bold`, optical `×1.18 / ×1.08`)
- `modern_kinetic` (`Cairo Black` + `Almarai ExtraBold`, full `چ گ پ ڤ ژ` coverage)
- `prestige_editorial` (`Lyon Arabic Display` OFL `Cairo-Bold` + `Amiri Bold`)
- `tech_broadcast` (`Changa ExtraBold` + `IBM Plex Sans Arabic Bold`)
- `viral_impact` (`TS Zunburk VF` `-ين` guard `Marhey-Bold` + `Almarai ExtraBold`)
- `contemporary_clean` (`Alexandria Black` + `Vazirmatn Bold`, full `چ گ پ ڤ ژ` coverage)

Explicit `--hook-font` and `--caption-font` overrides accept either font filename slugs or family names while honoring `open_fallback_slug` remapping and `<= 2` Arabic families.

### 6 RTL-Safe Kinetic Typography Presets (`--typography-motion`) & Motion Graphics (`--motion-graphics`)
- `cinematic_fade_rise`, `punch_pop`, `editorial_slide`, `beat_scale_pulse`, `soft_glow_reveal`, `static_clean` — all emit leading tags strictly before `{RLE}` with zero mid-line color overrides.
- `motion_graphics`: `subtle` (top accent hairline + expanding caption divider), `dynamic` (adds stepped safe-zone playback progress bar), `none`, or `auto`.
- **Probe Settlement Normalization:** `audit_ass_safe_zone_dual` and `_audit_ass_quote_safe` normalize `\move`, `\fad`, `\be`, `\fscx`, `\fscy`, and `\t` onto the settled full-opacity frame before checking glyph and vector bounding boxes against `safe_box`.

---

## 3. Audio-Synced Subtitles (Preventing Early Text Lead)

1. **Hemistich-Preserving & Balanced Wrapping (`partition_safe_lines`):** Splits `·`-separated hemistichs onto 2 unified lines and balances multi-word wraps to eliminate stranded 1-word trailing bursts.
2. **Spoken-Weight Proportional Burst Timing:** Weights multi-burst durations by `max(4, char_count + 2 * word_count)` with `0.65s` minimum readability floor and exact end-lock on the final burst.
3. **Sync Controls (`--subtitle-offset-ms`, `--auto-align-subtitles`):** Shifts captions cleanly within `[0, duration_s]` and emits `subtitle_sync_audit` (`early_lead_s`, `first_speech_s`, `first_caption_s`, `silence_overlap_cues`, `warnings`).

---

## 4. Hybrid Video Clips + Stills Montage (`scripts/cinematic_montage_engine.py`)

- **3-Priority Plate Resolver:**
  1. Local media (`--video-clips`, `--media-clips`, `--plates-dir`). Mixing video clips + stills activates **`hybrid_mode=True`**, interleaving real motion video on energetic/alternating cuts and still plates on reflective cuts.
  2. Auto-enabled Headless HTML5/SVG/Canvas2D plates (`> 20 KB` verified, `15s` timeout, `--no-html-plates` opt-out).
  3. Offline/CI FFmpeg chiaroscuro cinema plates (`geq`, `gblur`, `noise`, `vignette`).
- **Non-Repeating Video Clip Seek (`_compute_video_clip_seek_s`):** Tracks reuse count per video clip path and advances input-side `-ss <offset>` by `seg_dur` so longer B-roll clips never replay `0.0s`.
- **Zero-Jitter `2x` `zoompan` for Stills + Broadcast Range Lock:** `scale=2*W:2*H:in_range=pc:out_range=tv -> zoompan -> scale=W:H:out_range=tv -> yuv420p` (`bt709`), clamped `xfade` tree-batching, cohesive style grade/grain/vignette, and zero sharp-edged `drawbox` rectangles.
- **6 Editing Styles (`VALID_EDITING_STYLES`):** `short_form_retention` (`30fps`), `commercial_promo` (`30fps`), `narrative_cinematic` (`24fps`), `educational_talking_head` (`30fps`), `documentary_interview` (`30fps`), `amv_vfx_beat_sync` (`30fps`).
- **Diagnostic Demotion:** `procedural_renderer.py` pixel-bar frames remain strictly gated behind `--fallback-wireframe-only`.

---

## 5. Interactive Studio Upgrades (`v2.2.0`)

- **Native Aspect-Ratio Pools & Strict Enforcement:** `--video-clips-9x16`, `--video-clips-16x9`, `--plates-dir-9x16`, `--plates-dir-16x9`, and `--strict-aspect-match` prevent portrait-to-landscape cropping (`probe_media_clip` records `width`, `height`, `aspect_ratio`).
- **Anti-Repetition & Lyric/Peak Cut Locking:** `dramatic_peaks` and `onset_peaks_s` drive cuts on both rhythmic and rubato audio; sequential 1-to-1 clip mapping keeps `max_asset_reuse_count == 1` whenever `len(clips) >= len(cuts)`.
- **Dynamic Video-Clip Camera Motion & Variable `xfade` Transitions:** Video segments apply oversampled `1.06–1.08x` frame-expression pan/push/pull/beat crop motion, energy-reactive luminance swell, and per-boundary `xfade` transitions (`dissolve`, `fadeblack`, `smoothleft`, `smoothright`, `circleopen`, `horzopen`, or hard cut `none`).
- **Contextual Non-Musical SFX Sweeteners (`--sfx-sweeteners`):** `48 kHz` stereo air whooshes and restrained low sub-bass resonance (skipping thuds when source peak RMS `>= -8.0 dBFS`) mixed via sidechain ducking under the immutable primary spine.
- **Sacred Modesty & Cultural Guardrails:** `enforce_sacred_and_cultural_guardrails()` blocks unveiled female imagery, holy facial depiction, and instruments on devotional genres while anchoring historical Arab casting.
