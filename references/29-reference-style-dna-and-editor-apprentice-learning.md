# Reference 29 — Reference Style Reverse-Engineering (`style_bible.json`), Editor-Apprentice Taste Learning & Atomic Stage Checkpoints (`v17.0.0`)

Implemented in [`scripts/reference_style_and_editor_apprentice.py`](../scripts/reference_style_and_editor_apprentice.py) and integrated with [`scripts/video_design_sheet_engine.py`](../scripts/video_design_sheet_engine.py) (`v3.1`), [`scripts/lint_package.py`](../scripts/lint_package.py), and [`mcp/craft_stdio_server.py`](../mcp/craft_stdio_server.py).

## 1. Motion-From-Reference Telemetry & `style_bible.json`
- **Scene Cadence & `0.1s` `4x2` Motion Strips**: Measures cut timestamps (`cuts_per_min`, `median_shot_s`), `30ms >9dB` audio onset density, and generates `fps=10,scale=320:-1,tile=4x2` motion-strip specs around key seams.
- **Border-Classified `k`-Means (`k=4`) Palette Extraction**: Classifies dominant colors into `60%` Primary background, `30%` Secondary surface, and `10%` focal Accent with WCAG AAA (`>= 7.0:1`) text contrast checks.
- **6-Event Motion Vocabulary**: `entrance_slide_rtl`, `hold_reading_dwell`, `emphasis_focal_shift`, `spatial_camera_glide`, `handoff_same_axis`, `clean_hard_cut_reset`.
- **Mandatory IP Do-Not-Copy Firewall**: Abstracts pacing, luminance contrast, and motion grammar into `reference_style_dna` for Stage-3 Living Video Design Sheet injection while strictly forbidding cloning reference logos, watermarks, faces, verbatim copy, or proprietary audio.

## 2. Editor-Apprentice Taste Learning (`editor_taste_profile.json`)
- **Multi-NLE Handoff Diffing**: Parses `FCP7 XML (xmeml)`, `FCPXML`, `.prproj` gzip XML, `.otio`, CapCut `draft_content.json`, or clip-list JSONs.
- **Ripple-Immune Source-Time Deltas**: Computes median head/tail trim deltas, A-roll punch-in scale preference (`1.06x..1.14x`), J/L-cut audio lead bridges, and clean hard-cut ratio (`>= 80%`).
- **Targeted Apprentice Questions (`<= 5`)**: Emits concise `"why?"` questions to turn implicit human editing polish into persistent rules across future sessions.

## 3. Atomic Stage Checkpoints (`stage_state.json`)
- `save_atomic_stage_checkpoint(...)` writes `stage_state.json` via temp-file atomic replacement and strictly blocks Stage-4+ checkpoints until `design_sheet_locked=True`.

## 4. CLI & MCP Invocation
- CLI: `python scripts/lint_package.py reverse-style --video ref.mp4 --format 9:16 --out out/style_bible.json`
- CLI: `python scripts/lint_package.py learn-editor-style --mode diff-handoff --ours draft.xml --final final.xml --profile out/editor_taste_profile.json`
- MCP Tools: `cineflow_reverse_engineer_reference_style` (`#38`), `cineflow_learn_editor_style` (`#39`).
