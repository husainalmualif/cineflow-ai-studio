# Omni-Input & Raw-Footage Human-Editor Montage Director (`v13.0.0` — `route_19_omni_footage_montage`)

Unified, pure-stdlib (`Python 3.9+` + `FFmpeg` + local Headless Edge/Chrome) showrunner that converts **any raw material** — a folder of event/street-interview/marketing/vlog/talking-head/random video clips, photos, an audio file, or a written story alone — into an edited, broadcast-mastered video at **`0` paid credits** by default, while automatically surfacing **Creative Trinity Gap-Fill Contracts** for **`https://flow.google.com/`**, **`https://www.flowmusic.app/`**, and **`https://aistudio.google.com/`**.

## 1. Six-Signal Raw-Footage Forensics & Auto-Rejection (`footage_montage_director.py`)
- **`ingest_and_analyze_raw_materials`**: Recursively scans videos (`.mp4/.mov/.mkv/.webm/.avi/.m4v`), stills (`.png/.jpg/.webp`), audio (`.wav/.mp3/.m4a/.flac`), transcripts (`.srt/.vtt/.json`), and story notes (`.txt/.md`).
- **6-Signal Quality & Hook Scoring (`0..100`):** Exposure balance (`mean_luma`), Sobel spatial sharpness, temporal motion energy, speech clarity & SNR (`silencedetect` + `16 kHz` PCM envelope), framing aspect fit, and hook salience.
- **Automatic Dead-Take Rejection:** Flags pitch-black (`YAVG < 12`), blown-out (`YAVG > 246`), blank flat frames, or accidental `< 0.45s` recordings as `rejected_dead_take`.
- **Automatic Role Classification:** Partitions usable footage into `a_roll_speech` (speakers/interviewees/vloggers with trimmed speech islands and retake removal via `detect_retakes_and_whisper_hallucinations`), `b_roll_action`, and `b_roll_atmosphere`.

## 2. Human-Editor Timeline Architecture (`6` Profiles + `auto`)
- **Profiles:** `event_recap`, `street_interview`, `marketing_promo`, `vlog_creator`, `talking_head_pro`, `story_cinema` (plus `auto` detection from scanned asset roles & brief keywords).
- **Cold-Open Viral Hook (`0–3s`):** Pulls the top-scoring climax quote or action burst to `0.0s`, paired with `HOOK_22_ARCHETYPES` and a `camera_flash` / `whip_pan_fast` transition into Act 1.
- **`A-Roll` Lip-Sync Lock + `1.08x` Punch-In Alternation:** Consecutive trimmed speech cuts from the same camera alternate `1.00x` / `1.08x` headroom-biased framing with `0`-frame overlap so jump cuts feel deliberate with zero lip-sync drift.
- **`B-Roll` L-Cut / J-Cut Cutaways Over Continuing Voice:** Composites action/detail `B-Roll` over the middle of longer spoken segments while preserving uninterrupted `A-Roll` dialogue audio.
- **3-Tier Zero-Slide Transitions on B-Roll & Story Seams:** Renders organic `flare_sweep`, `ember_burn`, and `bokeh_iris` transitions (`render_organic_luma_transition_mp4`) across non-A-Roll cuts.

## 3. 32-Bit `RGBA` Vector Stickers (`12` Archetypes) & True Glassmorphism
- `art_direction_compositor.render_rgba_stickers_batch` renders 32-bit transparent `RGBA` PNG stickers (`live_event_pill`, `street_mic_question`, `speaker_tag_dual`, `viral_hook_badge`, `idea_spotlight`, `stat_metric_counter`, `location_pin_tag`, `cta_action_pill`, `quote_highlight_mark`, `verified_check_badge`, `warning_alert_tag`, `arrow_pointer_callout`) with inline SVG vector icons, BiDi isolation, safe-zone clamping, and localized FFmpeg backdrop blur (`glass_regions`).

## 4. `48 kHz` Procedural Beat/Groove Bed & 30-SFX Broadcast Bank
- `story_lighting_sound_director.synthesize_procedural_music_groove_wav` synthesizes 6 BPM-locked `48 kHz` stereo grooves (`event_electronic_drive`, `street_hiphop_boom`, `commercial_modern_pulse`, `vlog_warm_lofi_groove`, `cinematic_tension_percussion`, `ambient_doc_pulse`) with `800Hz–3.5kHz` vocal-pocket clarity and automatic `None` shutdown under `respectful_reverence_lock=True`.
- `post_production_engine.py` expands `SUPPORTED_PROCEDURAL_SFX` to `30` zero-sample broadcast sounds (`camera_flash`, `tape_stop`, `vinyl_rewind`, `bass_hit_808`, `cinematic_braam`, `ui_sticker_pop`, `notification_chime`, `crowd_cheer_swell`, `mic_on_click`, `keyboard_type_burst`, `whip_pan_fast`, `heartbeat_double`, plus the 18 baseline SFX) and exposes `silence-cut` and `retake-audit` directly on CLI.

## 5. Automated Gap Detector & Creative Trinity Bridge (`gap_fill_trinity_bundle.json`)
- Every render emits `gap_fill_trinity_bundle.json` documenting exact missing production elements for autonomous Creative Trinity execution:
  - **Missing Visuals/B-Roll -> `https://flow.google.com/`:** `Nano Banana 3` 2K keyframe anchor + `GATE 1B`-verified `Omni 1.2 Flash` flagship video plan (autonomous execution; `GATE 2` reserved strictly for `> 15`-clip bulk sweeps).
  - **Missing Custom Score -> `https://www.flowmusic.app/`:** BPM-locked `Lyria 4` (`48 kHz`) prompt + `gemini-api music` CLI command.
  - **Missing Voiceover / Transcription / QA -> `https://aistudio.google.com/`:** Vocalized Arabic `Gemini 3.8 Flash TTS` script (`>= 0.75` diacritic floor), `Gemini Transcribe 1` SRT command, and `Forensic Video QA` rubric.

## 6. CLI & MCP Tools (`28` Tools Total)
```bash
python scripts/lint_package.py footage-scan --input-dir <raw_folder> --format 9:16
python scripts/lint_package.py omni-montage-plan --input-dir <raw_folder> --profile auto --format 9:16
python scripts/lint_package.py omni-montage-render --input-dir <raw_folder> --profile auto --format 9:16 --keyframes --export-nle --out-dir out/montage
python scripts/post_production_engine.py silence-cut raw_speaker.mp4 --mode remove --render-out out/trimmed.mp4
```
MCP tools: `cineflow_ingest_and_score_footage`, `cineflow_omni_montage_plan`, `cineflow_omni_montage_render`, `cineflow_rgba_sticker_pack`.
