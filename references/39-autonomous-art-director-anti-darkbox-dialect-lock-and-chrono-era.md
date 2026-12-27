# Reference 39 — Autonomous Art Director, Anti-Dark-Box Container Law, Cloud Trinity × 13-App Rust `ArtCraft` × DaVinci Resolve, Strict Dialect Purity Lock & Onset-Stem-Anchor Precision (`v19.0.0`)

> **Clean-Room `Apache-2.0` Production Standard (`RULE #1` 100% Project-Agnostic):** All engines, lint checks, and orchestration contracts in [`scripts/autonomous_art_director_and_dialect_lock.py`](../scripts/autonomous_art_director_and_dialect_lock.py) run in pure Python `3.9+` stdlib with zero private tokens, zero user paths, and zero third-party handles.

---

## 1. Autonomous Art Director 4-Step Silent Self-Critique Loop

Inside **Stage-3 Look-Dev** and **Stage-4 Hybrid Post-Production** (while strictly honoring the `Case B` Stage-3 user approval gate and `100%` `Case A` client Design Sheet supremacy), run `run_autonomous_art_director_self_critique(...)` silently before committing any render:

1. **Step 1 — Scene, Intensity & 2-Axis Intent Audit:** Inspect footage lighting, negative space, 5-level Editing Intensity (`1 Restrained .. 5 Hyper`), 2-axis intent (`Content Intent` vs `Arrangement Style`), and 27-Style `4D` fit (supporting ordered `chrono_era_progression` bound by fine `8%–12%` `35mm` grain and per-clip `SDR`/`HDR10` CST routing).
2. **Step 2 — Anti-Cliché & Anti-Dark-Box Rejection:** Immediately reject any draft that relies on repetitive translucent dark bordered boxes (`dark_bordered_box_count > min(1, chaotic_multiline_scenes)`), undersized phone subtitles (`< 68px`), crowded cues (`> 4` words), weak non-rhythmic reel openings (`< 3.0s` pure beat-hook on high-energy reels), or monotonous single-style text motion (`< 3` move families).
3. **Step 3 — Hybrid Pipeline Orchestration:** Coordinate **Cloud Creative Trinity** (`Google Flow NB3 + Omni 1.2/Veo 3.1`, `Flow Music Lyria 4 48kHz`, `Google AI Studio Gemini 3.8 Flash TTS 48kHz`) + **13 Rust `ArtCraft` Apps** via `craft-ai-mcp --stdio` (`open_gui_document -> headless_cli_mcp -> clean_room_svg_canvas` fallback ladder; `FilmCraft` = `exportOtio` ONLY, `tts.*` banned) + **HarfBuzz Whole-Layer Arabic Canvas** + **DaVinci Resolve 6-Track `.otio` / `FCP7 XML` (`V1..V3 + A1..A3`)**.
4. **Step 4 — Forensic QA Readiness:** Enforce `12/12` Forensic Montage QA (including `setsar=1` SAR lock and `ة/ه/ى` pause-softening-aware Post-Mix ASR) + `0.65x` Phoneme Microscope + full end-to-end multimodal watch (`RULE #2`).

---

## 2. Anti-Dark-Box Container Law & 4 Master Motion Transitions

Restrict dark translucent bordered boxes strictly to `<= 1` dense multi-line info card over chaotic high-frequency backgrounds. Default instead to:
- **Borderless Floating HarfBuzz Typography (`70–96px`, `2–3` words/cue max)** with optical stroke + soft radial scrim (`>= 7:1` WCAG AAA).
- **Tactile 2-Layer 3-Octave Fibrous Torn-Paper Ribbons (`mask-09`)** and **Bespoke `VectorCraft`/`DesignCraft` Heritage Emblems & Perforated Tickets**.
- **4 Clean-Room Master Motion Transitions:**
  1. `2d_3d_flatten_line_art_push` — `2D↔3D` flatten-to-line-art camera push-through.
  2. `bezier_time_echo_card_snake` — curved Bezier time-echo card-snake trajectory.
  3. `directional_colored_blur_text_echo` — directional colored motion-blur text echo for explosive hooks.
  4. `gobo_shadow_torn_paper_world` — moving gobo light shadows across multi-world torn-paper ribbons.

---

## 3. 4-Stem Onset-Snapped Beat Sync, 2-Pass Beat-Action Anchors & Pre-Render Provers

1. **4-Stem Visual-Trigger & Onset-Snapped Beat Sync (`plan_stem_onset_snapped_cuts`):**
   - Snap grid beats within `20–80ms` (`snap_window_ms`) to real audio transient onsets, scale density via `chorus_aggression` (`0..1`), prevent repeat clips via `camera_cooldown_s` (`3–10s`), lock intro/outro to musical beats, and map `Lyria 4` 4-way stems directly to visual triggers (`drums` -> hard cut / flash, `bass` -> scale/glow pulse, `lead` -> whip-pan / speed-ramp, `vocals` -> speaker/lyric hold).
   - **Hard Safety Bans:** Never apply `mirror_x` horizontal flipping on footage with Arabic text/signage (`MIRROR_X_ARABIC_SIGNAGE_FORBIDDEN`), and never apply `time_mirror` ping-pong reverse looping on human B-roll (`PINGPONG_REVERSE_BROLL_FORBIDDEN`).
2. **2-Pass Coarse-to-Fine Beat-Action Anchor Refinement (`refine_two_pass_beat_action_anchors`):**
   - Discover candidate action at `1fps`, refine peak action frame at `24/30fps`, and compute `trim_start_s` clamped safely inside clip duration so the peak physical action lands on the exact musical beat frame (`±0f`, zero `-stream_loop -1`).
3. **Pre-Render Speed & Safety Gates:**
   - **Mandatory `< 15s` Sub-Range Contact-Sheet Preview (`build_subrange_preview_spec`):** Inspect modified `3–10s` motion windows at `8fps / 0.25x` *before* launching multi-minute full renders.
   - **Dry-Run Filtergraph & Sync Prover (`prove_filtergraph_dry_run`):** Validate `setsar=1`, explicit `bt709` tags, `setpts=N` frame lock, and zero `-stream_loop -1` prior to encoding.
   - **Non-Destructive Versioned Masters (`plan_non_destructive_versioned_output`):** Emit `_v1.mp4`, `_v2.mp4`, etc. so prior masters remain intact for A/B review.

---

## 4. Strict Dialect Purity Lock & `1:1` Cultural Micro-Forensics (`audit_dialect_purity_lock`)

Lock `100%` of vocabulary, idioms, cadence, and phonetic Tashkeel solely to the requested Arabic dialect or `CLASSICAL_FUSHA` across all `16` supported dialect/register profiles:
- Zero pan-Gulf or cross-dialect lexical mixing.
- Zero stiff formal brochure idioms in spoken dialect scripts.
- Automatically detect and strip Classical Fusha liaison kasras (`تِ الْـ`, `مِنَ الْـ`) in spoken dialect TTS scripts (`sanitized_tts_text`) so `Google AI Studio Gemini 3.8 Flash TTS (48kHz)` maintains authentic native dialect delivery (strictly banning `FilmCraft` local `tts.*` and manual `44.1kHz` downgrades).
- Inspect full-resolution hero frames to verify `1:1` naming of every visible cultural dish, craft, and landmark (`visible_cultural_entities` vs `forbidden_unseen_entities`).

---

## 5. CLI & Craft MCP Tool `#54`

```bash
python scripts/lint_package.py art-director-audit \
  --dialect BAHRANI_LOCAL \
  --script "النص المنطوق الطبيعي هنا" \
  --dark-boxes 0 --min-font-px 76 --hook-beat-s 3.5
```

- **Craft MCP Tool `#54`:** `cineflow_autonomous_art_director_and_dialect_lock` in [`mcp/craft_stdio_server.py`](../mcp/craft_stdio_server.py).
