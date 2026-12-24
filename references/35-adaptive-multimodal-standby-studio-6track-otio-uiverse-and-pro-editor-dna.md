# Reference #35 — Adaptive Multi-Modal Standby Studio (`I1..I9`), Bidirectional `Project_Assets/` + `6-Track OTIO`, `h264_nvenc` Probe, `Uiverse` / Open Motion Vault & Clean-Room Pro-Editor Visual DNA (`v18.2.0`)

## 1. Formal Logic Zero-Conflict Architecture (`9 Invariants I1..I9`)

Every tool, repository, visual archetype, UI widget, audio processor, and specialized domain skill in `CineFlow AI Studio v18.2.0` rests on **Standby** and activates conditionally only when its formal predicates match the active project's **Entry Modality**, **Genre**, **Design-Sheet Mode**, and **Delivery Target**:

| Invariant | Logical Law (`Zero Counterproductive Side Effects`) |
|---|---|
| **`I1` Orthogonal Aspect × Delivery** | `Aspect ∈ {9:16, 16:9, 4:5, 1:1, 21:9}` is strictly decoupled from `Delivery ∈ {render_master_mp4, 6track_otio_nle_handoff, dual_mp4_plus_10nle}`. `16:9` never blocks MP4 rendering (`academic-project-videos`, `audio-to-video-director`, `Google Flow` cinema), and `9:16` never blocks `6-Track DaVinci Resolve .otio` or `10-NLE` handoff. |
| **`I2` Bidirectional Workspace & Cloud Sink** | `load_or_build_project_assets_index` accepts both `4-Pillar` (`01_Audio`, `02_Typography`, `03_Visuals`, `04_Color_and_Brand`) and `Project_Assets/` (`01_Footage`, `02_Audio/{Voiceover,Music,SFX}`, `03_Graphics/{Branding,Overlays,Icons}`, `04_Typography`, `05_Scripts_Data`, `06_Output`), keeps external raw folders read-only (`RULE #5`), and treats empty `01_Footage/` as a Cloud Trinity / Vector staging sink for `audio_first`, `idea_or_script_first`, and `ai_generative_cinema`. |
| **`I3` 3-Tier Conditional Font Precedence** | Tier 1: strict lock when `Case A` (`Attached_Sheet_Mode`) or user-populated `04_Typography/*.ttf\|*.otf` exists. Tier 2: automatic genre-semiotics selection (`<= 2` Arabic families) from the `68`-Font Studio Vault when empty. Tier 3: `29`-font SIL OFL 1.1 CI fallback + two-layer Arabic shaping guard (`HarfBuzz 32-bit RGBA` primary; `arabic_reshaper`/`python-bidi` or stdlib Unicode Contextual Presentation Forms fallback). |
| **`I4` Modality-Gated Audio & `Lyria 4` Priority** | `audio_first` locks the user's audio spine `100%` unwarped with zero competing music and `respectful_reverence_lock` on sacred genres. Musical productions default to `Flow Music Lyria 4 (48kHz, 4-Way Stem Split)` + real `48kHz` `peak_ms` studio foley WAVs + `Nat-Sound Pop`. `FFT-Bandpass` noise SFX (`soft_air`, `muted_impact`, `tactile_tick`) is strictly quarantined to explicit `vocal_or_no_music_only` offline/CI fallback when real WAV foley is absent — NEVER replacing `Lyria 4` (`RULE #3`, `RULE #8`). NLE `dBFS` track faders (`VO -4`, `Music -20`, `SFX -8`) map cleanly to `ITU-R BS.1770-5` masters (`-14.0 LUFS / <= -1.5 dBTP` vs `-20.0 LUFS / <= -1.0 dBTP`, `0` PCM clips). |
| **`I5` Standby Aesthetic Eligibility Firewall** | `Case A` custom sheets enforce `0%` external theme bleed. Pricing overlays are banned outside explicit commercial price entities. `Uiverse` UI motion widgets activate only for `tech_saas_real_ui_launch` and eligible modern `commercial_product_tvc` (hard-banned in sacred, narrative drama, academic STEM, documentary). Clean-room `#مونتير` `0.7s` light-paper chapter resets and anamorphic flare sweeps activate only in eligible social/event/commercial/knowledge reels and are hard-banned in sacred, narrative drama, academic STEM, and `Case A`. |
| **`I6` Adaptive Pacing vs Lip-Sync & Comprehension** | `1.5s–3.0s` beat-snapped cuts apply strictly to non-lip-sync B-roll/sizzle windows. `Google Flow` `3s–15s` lip-sync performances (`Zero Audio-Frankenstein`), `3s–5s` interview anchors, `0-BPM` elegies, and `5s–15s` STEM derivations obey `Murch Emotion 51%` and semantic completeness. |
| **`I7` Hero Display vs Speech Tri-Lock Exclusion** | Giant `118–158px` Hero Display lockups (`1` focal point, `Land-and-Hold`) occupy hook/breath/chapter/end-card windows only; active speech windows enforce lower-pocket (`Y: 72%–79%`) `<= 50ms` verbatim Tri-Lock captions with zero center collision. |
| **`I8` Universal Stage-3 Gate & Autonomous Trinity** | `Case A` locks client sheet `100%`; `Case B` across all 4 modalities authors bespoke `00_Design_Sheet` + `4` Style Frames and pauses for approval before Stage-4 render, then executes Cloud Creative Trinity autonomously (`GATE 2` reserved strictly for `> 15` paid video clips). |
| **`I9` 5-Layer Standby Studio & Safe NVENC Probe** | Every routed project binds Intake, Cloud Creative Trinity (`AI Studio + Flow + Flow Music`), Domain Skill/Vaults, Post/Hardware (`h264_nvenc` probed at `>= 320×320` with `libx264` fallback + `6-Track OTIO`), and Stage-5 Forensic QA (`0.65x`, `< 20 MB` proxy, `12-point QA`, `privacy-scan`). |

---

## 2. Four Entry Modalities × Creative Trinity Adaptation Matrix

| Entry Modality | Audio Spine | Visual & Creative Trinity Role | Primary Standby Skills & Vaults |
|---|---|---|---|
| `audio_first` | Immutable `100%` unwarped user audio (`30/60/90s` valley-snapped + `0.65x` edge check) | `Google Flow` (`Nano Banana 3` + `Omni 1.2 / Veo 3.1`) or `Track A` plates; `Lyria 4` parked on disabled standby | `audio-to-video-director` (`7` genres, `Scheherazade New`, reverence lock) |
| `raw_footage_folder` | Per-clip diegetic `Nat-Sound Pop` + `AI Studio 48kHz TTS` + `Lyria 4` `4-Way Stem Split` + real `48kHz` foley | Read-only local raw clips + symbolic gap-fill & `Nano Banana 3` Style Frames via `Google Flow` | `route_19_omni_footage_montage`, `Tri-Lock <= 50ms`, `#مونتير` / `Uiverse` / `Case A` (firewall-gated) |
| `idea_or_script_first` | `Anti-AI` / `HookScore >= 16/20` script + full Tashkeel `AI Studio 48kHz TTS` (`0.65x`) + `Lyria 4` | `Nano Banana 3` 2K + `Google Flow Omni 1.2 / Veo 3.1` + vector `Manim`/`D3`/`HyperFrames` for STEM/data only | Auto-routes to `academic-project-videos`, `psychological-metaphor-reels`, `route_20_saas_app_demo`, or `route_1` |
| `ai_generative_cinema` | Native `@Character` multi-speaker lip-sync & `Mondo Sónico` (`Zero Audio-Frankenstein`) + `Lyria 4` | `Flow Agent ON` + `4-Method Location Lock` + `GATE 1B` + `360p` draft -> `0.65x` QA -> `Omni Extend` -> `1080p/4K` + `Scenebuilder` | `route_1_generative_cinema` (`3s–15s` lip-sync holds; UI/paper-reset hard-banned) |

---

## 3. Clean-Room Registries, `6-Track OTIO`, CLI & `51`-Tool MCP

- **Engine:** [`scripts/assets_index_and_creative_vault_engine.py`](../scripts/assets_index_and_creative_vault_engine.py)
- **Open Creative Assets Registry (`MIT` / `Apache-2.0` / `CC0`):** [`resources/open_creative_assets_registry.json`](../resources/open_creative_assets_registry.json)
- **Clean-Room Arabic Pro-Editor Visual Presets (`6` Foundations + `4` Archetypes):** [`resources/arabic_pro_editor_visual_presets.json`](../resources/arabic_pro_editor_visual_presets.json)
- **6-Track DaVinci Resolve `.otio` Exporter:** [`scripts/nle_project_exporters.py`](../scripts/nle_project_exporters.py) (`V1_Primary_Footage`, `V2_B_Roll`, `V3_Typography_and_Icons`, `A1_Voiceover`, `A2_Music_Ducked`, `A3_SFX` with `Gap.1` alignment and `beats_sec` markers).
- **CLI:** `python scripts/lint_package.py assets-index-route --modality raw_footage_folder --genre cultural_event_coverage --sheet-mode bespoke_ai_sheet_case_b --delivery dual_mp4_plus_10nle`
- **MCP Tool `#51`:** `cineflow_assets_index_and_creative_vault` in [`mcp/craft_stdio_server.py`](../mcp/craft_stdio_server.py).
