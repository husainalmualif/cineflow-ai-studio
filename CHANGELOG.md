# Changelog — CineFlow AI Studio

All notable changes to `cineflow-ai-studio` are documented in this file.

## [10.0.0] — 2026-12-17
### Added & Upgraded (`Lyria 4` `48 kHz` Stateful Single-Stem Music Scoring, 4-Method Google Flow Location Consistency, Flow Agent `/` Direct Commands, `Gemini Omni 1.2` Interactions API & 6 Empirical Multi-Hop `Omni Extend` / Video-Edit Audio-Copy Laws)
- **`Lyria 4` (`lyria-4`) `48 kHz` Native Video-Scoring & Song Engine (`build_flowmusic_prompt` & `build_aistudio_workflow` in `scripts/ecosystem_audio_hub.py`, `scripts/studio_config.py`, [`references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md`](references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md))**:
  - Upgraded default music generation model to **`lyria-4`** (`48 kHz` stereo `16-bit PCM WAV` / `192 kbps CBR MP3`, `45s–307s` / `5 min` max, `$0.10/request` flat on `POST /v1beta/interactions` with `Api-Revision: 2026-05-20` & `300s` timeout), deprecating and purging `lyria-realtime-exp` (shut down Dec 15, 2026) while keeping `lyria-3.5` strictly for image-conditioned inputs.
  - Enforces explicit `"Instrumental only, no vocals."` prefix on `instrumental_bed` and `beat_montage_track` modes (since `lyria-4` generates vocals by default), documents the **3-Turn Video-Scoring Pipeline** (Turn 1 timestamped BGM -> Turn 2 stateful `previous_interaction_id` **`Single-Stem Remove/Swap`** to carve `1–3.5 kHz` voiceover midrange space -> Turn 3 `Extend / Prepend / Insert` outpainting up to `307s` + inline base64 instrumental-only audio references), and codifies live `flowmusic.app/s` `Producer settings -> Memories: OFF` and `Lyrics -> Sections` (`12` structural tags).
- **4-Method Location Consistency, Flow Agent `/` Direct Commands & Tools Catalog (`build_flow_surgical_edit_and_extend_plan` in `scripts/standalone_craft_engines.py`, [`references/18-google-flow-cinematography-physics-and-storyboard-mastery.md`](references/18-google-flow-cinematography-physics-and-storyboard-mastery.md))**:
  - Codifies the **4-Method Location Consistency System**: (1) clean subject-free uppercase `@LOCATION` asset (`@OFFICE`) in `Images`, (2) `Assets -> Location Profile` in `Storyboard Studio` / `Scenebuilder`, (3) `World Anchor` + `"Same location, same room"` + `"In a single unbroken scene, no scene cuts"`, and (4) pre-animation multi-angle room extraction via `/project/<id>/tools` (`Shot Explorer`, `Scene Explorer`, `Scout360`, `Character Persona Generator`) + `10-second lookback window` re-anchoring in `Omni Extend`.
  - Documents direct `/` slash commands (`/image`, `/video`, `/animate`) inside the `Flow Agent` bar without turning `Flow Agent` OFF, `Standard` (`Gemini Hydrogen`) vs `Deep thinking` (`Gemini Neon`) modes, 4 stage-scoped toggleable `Agent Memory` presets, and the **`3-Ingredient Slot` Math & `No-Empty-Room` Multi-Character Extend Law** (`Portrait + Create body = 2/3 slots`; never attach an empty `@LOCATION` plate once multiple characters are in frame).
- **Empirical Video-Edit Audio-Copy Law (`-54.48 dB` RMS), Split Entrance Hops, `ي` Defective Imperative Stem Lock & `Interactions API` Specs**:
  - Proved via differential waveform analysis (`RMS diff = -54.48 dB`, corroborated by `aistudio.google.com/docs/omni` `No voice editing`) that `"Describe how to edit this video…"` modifies **video pixels ONLY** and copies the input audio waveform unchanged — routing visual repairs to Video Edit (`<= 15s`) and spoken phoneme changes exclusively to `Extend` / hop regeneration.
  - Added off-screen entrance + multi-sentence split guidance (`Hop A <= 5s` + `Hop B <= 6s`), explicit regional `ي` spelling on defective Form-II imperatives (`طَفِّي / وغَطِّي`) with zero negative-phoneme priming, immediate raw `.mp4` download per hop, and local `hqdn3d + Full-Chroma Lanczos + AMD FidelityFX CAS (0.5)` `1080×1920` mastering (or `gemini-omni-1.2-flash` Interactions API `delivery: "uri"` with up to `6` ref images & `3` ref videos `<= 3s`) since Flow disables cloud `720p Upscaled` on extended clips `> 10s`.

## [9.9.0] — 2026-12-16
### Added & Upgraded (`Flow Agent Memory + Continuous Multi-Hop Omni Extend + Surgical Video-to-Video Repair` Pipeline, Arabic Stem-Vowel Imperative G2P Fix & `0.65x` Phoneme Microscope Gate)
- **Arabic Stem-Vowel Preservation & Imperative `Fatha + Shadda-Kasra` G2P Fix (`format_omni_flash_dialect_dialogue` in `scripts/arabic_helpers.py`)**:
  - Fixed root-cause phonology defect where stripping short vowels (`\u064E-\u0650`) alongside `tanween` deleted stem-internal `Fatha` on Form-II / doubled Arabic imperatives (`رَتِّب`, `وَقِّف / وَگِّف`, `طَفِّ`, `غَطِّ`, `كَمِّل`, `سَكِّر`), causing G2P to default to passive `Damma` (`رُتَب`, `وُقِف / وُگِف`, `طُفّ`) or Fusha prosthetic `أَوْقِف`.
  - Added `vocalized_stem_dialect_ar` preserving internal stem vowels + explicit imperative `Fatha + Shadda-Kasra` locks while stripping only `tanween`, `tatweel`, and word-final *I'rab* case vowels.
- **Mandatory `0.65x` Phoneme Microscope & Passive Stem-Vowel Detector (`audit_forensic_dialect_and_visual_verdict`)**:
  - Added `PHONETIC_INITIAL_STEM_VOWEL_PASSIVE_OR_HAMZA_SHIFT` and `QA_SLOW_065X_PHONEME_MICROSCOPE_SKIPPED` requiring `atempo=0.65` isolated word-slice verification before approving or extending dialogue clips.
- **`Flow Agent Memory` + Continuous Multi-Hop `Omni Extend` + Surgical Video-to-Video Repair (`build_flow_surgical_edit_and_extend_plan`, `compile_flow_director_blueprint` & [`references/18-google-flow-cinematography-physics-and-storyboard-mastery.md`](references/18-google-flow-cinematography-physics-and-storyboard-mastery.md))**:
  - Codifies live-verified `Flow Agent -> Use side panel -> Agent settings -> Memory -> + Add new (+ Add reference)` for pinning subject-free `@Location` plates (`Images` tab) + character scale invariants + dialect phonology rules, keeping `Flow Agent` ON throughout connected narrative stories, chaining unbroken multi-hop `Omni Extend` (`Base Clip 1 -> Extend Hop 2..4` past `15s -> 19s+` with `Redo Extend`), and executing Surgical Conversational Video Repair (`/edit/<clip-id>` -> `"Describe how to edit this video…"`, up to `3` stateful `V1/V2/V3` turns on `<= 15s` clips) **before** extending.

## [9.8.0] — 2026-12-15
### Added & Upgraded (`Flow Agent ON + @Location + Storyboard Studio + Omni Extend` Routing Law, Cause #8 Negative-Emitter Positive-Token Trap Linter, `>= 5.0s` 6-Word Arabic Tail-Cutoff Guard & Zero-Upload Project-Library Law)
- **Google Flow `Flow Agent ON` vs. Manual Composer Routing Law (`compile_flow_director_blueprint` `is_cohesive_story`, `cineflow_director_blueprint` & [`references/18-google-flow-cinematography-physics-and-storyboard-mastery.md`](references/18-google-flow-cinematography-physics-and-storyboard-mastery.md))**:
  - Codifies the mandatory execution-mode decision matrix: cohesive narrative stories and connected multi-shot films (`is_cohesive_story=True`) **must** lock clean single-portrait `@Characters` (with bound Voice Profiles) + a clean empty `@Location` establishing plate (`Nano Banana 3`, `0 credits`, zero extra subjects), generate the unified full-story **Storyboard (`Tools -> Storyboard Studio -> Autofill Scenes -> Save Story`)**, **flip `Turn on Flow Agent` ON** (`Confirm before generating: Always`), and chain continuity via **`Omni Extend` (`3–10s`, up to `3` image references)**. Manual Composer (`Flow Agent OFF`) is reserved strictly for standalone single videos or unrelated montage B-roll (`is_cohesive_story=False`).
  - Enforces **Zero-Upload Project-Library Reuse** (inspect `Images`, `Characters`, and `Uploads` tabs before uploading from disk, and never attach multi-view character sheets containing English labels to video prompts).
- **8th Empirical Prompt Failure Cause — Negative-Emitter Positive-Token Re-Ignition Guard (`lint_flow_credit_waste_7_causes`, `lint_package.py prompt-check` & `cineflow_prompt_check`)**:
  - Catches negative hazard/emitter phrases (`zero fire`, `no flame`, `zero blue burner flame`, `without smoke`) that trigger positive-token emitter re-ignition inside post-extinguish safe shots, rewriting them automatically to purely positive `"a completely dark, cold, unlit surface"` (`8_NEGATIVE_EMITTER_POSITIVE_TOKEN_TRAP`).
- **Minimum `>= 5.0s` Arabic Dialogue Tail-Cutoff Guard (`audit_generative_shot_feasibility` / `GATE 1B`)**:
  - Flags `SHORT_CLIP_ARABIC_TAIL_CUTOFF_RISK` whenever `6 <= total_words <= 9` are packed into a `< 5.0s` clip (where a `0.4–0.6s` reaction/Foley lead-in clips the final word at the `4.0s` boundary), recommending `>= 5.0s` duration with speech starting at `<= 0.2s`.

## [9.7.0] — 2026-12-14
### Added & Upgraded (7-Cause Empirical Flow Prompt Linter `prompt-check`, FFmpeg Cut-Seam & AI Tail-Snap Auditor `seam-audit`, Natural-Pause Motion Take Cutter, Commercial TVC Fluid/Solid ASMR & MotionLock 3D White-Model Packs, Official Google Flow Help Center 26-Doc Guardrails & 18-Tool MCP)
- **7-Cause Credit-Waste & Hallucination Prompt Linter (`lint_flow_credit_waste_7_causes`, `lint_package.py prompt-check` & `cineflow_prompt_check` 17th MCP Tool)**:
  - Distilled clean-room from 163 open-source production repositories (strictly filtering out obsolete `Omni 1.1` / `Nano Banana Pro` / raw `/slash` legacy bugs): catches and surgically rewrites vague scale superlatives (`huge/massive/towering -> proportional human-height units`), literal camera gear nouns (`locked tripod camera -> locked steady framing` preventing drawn tripods), conflicting/unstopped camera drift, unlocked indoor/vehicle doors popping open, extra quoted strings burning wall text, spare tail duration `> 2.8s` causing double-repeated speech, hero character sheet bleed onto non-hero shots, and scam-filter phone numbers.
- **Deterministic FFmpeg Cut-Seam, AI Tail-Snap, Grade-Match & Ghost-Dissolve Auditor (`audit_video_cut_seams_and_tail_snaps`, `lint_package.py seam-audit` & `cineflow_cut_seam_audit` 18th MCP Tool)**:
  - Zero-dependency Python stdlib + `ffmpeg` RGB24 scanner detecting leading black frames (`luma < 14`), `2–6` frame AI tail snaps (`recommended_trim_out_s`), boundary seam `MAE` (`FRAME_LOCKED_DROP_DUP_FRAME_0 < 6.0` for `0.000s` drift stitching), shot-to-shot warm/cool `|Δ(R - B) / 255| <= 0.012` grade matching, and blocking `xfade` two-head ghost dissolves.
- **Natural Speech-Pause Motion Take Cutter & Commercial TVC / MotionLock Hybrid Packs (`plan_natural_pause_motion_takes`, `compile_tvc_and_motionlock_hybrid_pack`, `lint_package.py cut-motion-takes` & `hybrid-pack`, [`references/19-empirical-prompt-linter-seam-audit-tvc-physics-and-motionlock.md`](references/19-empirical-prompt-linter-seam-audit-tvc-physics-and-motionlock.md))**:
  - Greedy silence-midpoint speech splitter (`0` mid-phoneme cuts) + specialized prompts/rules for `fluid_asmr_tvc` (warm `#5A3E2B` contrast ground for white fluids + underwater caustics + pure dry ASMR suffix), `solid_pastry_flatlay_tvc` (`90°` `18%–22%` ingredient flat-lay + `#1E40AF` cobalt despill cutout), `motionlock_3d_whitemodel` (faceless cobalt egg-head 3D `.mp4` choreography + `2K` hero identity role separation), and `editorial_hybrid_svg_explainer` (generative emotion + deterministic native SVG/code numbers & orthogonal leader lines).
- **Official Google Flow Help Center (`26` Docs) Sync**:
  - Updated `studio_config.py` and `references/09` + `18` with official `Omni Extend` rules (`Omni Flash 1.2` exclusive, `3–10s`, up to `3` image references, blocks post-extend `insert/remove/camera` edits), `Create New Voice` (`@Voice: Name` single-speaker `Ingredients`-only law), exact `1080p` upscale schedule (`0 cr` for `1–10s`, `+1 cr/extra sec` over `10s`), `Nano Banana 3` single-turn `1+4` queued object edits & daily Ultra quotas (`600` `1K`, `300` `2K`, `50` `8K`), and Flow Music native music videos & `.fmx` `VST3/AU` DAW plugins.

## [9.6.0] — 2026-12-14
### Added & Upgraded (Master Google Flow Director Blueprint `director-blueprint`, Voice-Consistency Iron Law, Full-Video Vocal/Anatomy/180°-Axis/Lip-Sync Forensic Gate, Compound Camera Moves, Optical & Simulation Physics, Storyboard Studio 5-Step Pipeline & 16-Tool MCP)
- **Voice-Consistency Iron Law & Master Directorial Blueprint Compiler (`compile_flow_director_blueprint`, `lint_package.py director-blueprint` & `cineflow_director_blueprint` 16th MCP Tool)**:
  - Codifies the live Google Flow architectural rule that **`Video -> Frames` (`Start -> End`) hides `@Characters` and `Voices`**, hard-blocking (`ValueError`) any shot plan that places spoken dialogue inside `Frames` mode, routing 100% of speaking shots through `All Media -> Add to prompt` (`Video -> Ingredients`) with **only the active speaking `@CharacterName` chip**, and isolating `Start -> End Frames` strictly to `2.5–3.5s` **hands-only silent Foley mechanism inserts** (knob OFF + lid seal).
  - Synthesizes all **8 Advanced Google Flow Cinematography & Physics Modules** (`FLOW_COMPOUND_CAMERA_MOVES`: `Dolly Zoom/Zolly`, `Rack Focus`, `Whip Pan`, `Dutch Angle`, `Snorricam`, `Claustrophobic Push`, `Foreground Wipe`, `Speed Ramp`, `OTS / Reverse-OTS 180° Axis`, `3-Layer Parallax Slider`, `Silhouette to Reveal`; Time-Coded `[0s-3s] / [3s-9s]` choreography; HUD-safe optical physics translation `FLOW_OPTICAL_PROFILES_BORDERLESS`; Simulation Physics for water viscosity, fire face-flicker, and heavy fabric gravity; 3-Layer Audio + `1.0–1.5s` J-Cut/L-Cut bridges; and Power-User `Inpaint` Motion-Mask / Badge-Cleanup / Emergency Agent Fixes) plus the **5-Step Storyboard Studio Pipeline**.
  - Added [`references/18-google-flow-cinematography-physics-and-storyboard-mastery.md`](references/18-google-flow-cinematography-physics-and-storyboard-mastery.md).
- **Upgraded Full-Video Forensic Verdict Gate (`audit_forensic_dialect_and_visual_verdict` `v9.6.0`)**:
  - Added 6 hard-blocking (`<= 3.5/10`) full-video performance & continuity detectors: `AUDIO_VOICE_IDENTITY_DRIFT_ACROSS_SHOTS` (catching cross-cut vocal timbre changes / `Frames` mode speech), `VISUAL_FROZEN_MOUTH_OR_LIP_DESYNC`, `VISUAL_PHANTOM_LIMB_OR_ANATOMY_HALLUCINATION` (catching severed 3rd arms at clip edges), `DIRECTORIAL_BROKEN_EYELINE_OR_180_AXIS` (catching accidental 4th-wall vlogger stares in front of active hazards), `DIRECTORIAL_CAUSE_EFFECT_CHRONOLOGY_BROKEN`, and `QA_FULL_VIDEO_PLAYBACK_SKIPPED` (mandating full assembled `.mp4` playback end-to-end).

## [9.5.0] — 2026-12-14
### Added & Upgraded (Zero-Flattery Forensic Verdict Gate, Gulf/Arabic Shadda & Taa-Marbuta G2P Phonology Fix, Storyboard Studio + `@Character` Voice Profiles, 4-Angle Camera System & Live Billing Correction)
- **Gulf/Arabic Computational Phonology G2P Fix (`format_omni_flash_dialect_dialogue` in `scripts/arabic_helpers.py`)**:
  - Fixed critical bug where `re.sub(r"[\u064B-\u0652\u0670]", ...)` stripped **`Shadda` (`\u0651`)**, causing Form-II imperatives (`رتّب` `rat-tib`) to collapse into Form-I stems (`رُتَب` `ru-tab`) and dental prefixes (`بتجهّزه`) to hallucinate `الـ` (`بالتجهيز`).
  - Added `_soften_non_construct_gulf_taa_marbuta` converting non-construct `ة` (`الغرفة -> الغرفه`, `جديدة؟ -> جديده؟`) to spoken `ه` while preserving Construct-State (`Idafa`) `ة` (`إدارة المشروع`), eliminating Fusha `-ti/-tu` case-ending leaks (`الغُرْفَةِ`).
  - Added automatic Gulf monophthongization cues (`/ay/ -> [eː]` in `البيت، عليه، علينا` and `/aw/ -> [oː]` in `اليوم، لو`).
- **Zero-Flattery Post-Generation Forensic Verdict Gate (`audit_forensic_dialect_and_visual_verdict`, `lint_package.py forensic-verdict` & `cineflow_forensic_verdict` MCP Tool)**:
  - Enforces word-by-word expected-vs-heard phonetic diffing plus physical frame checks (residual flame frames after lid contact, hand-prop grip, character scale drift `> 8%`, and gibberish background text), capping score `<= 5.5/10` and blocking upscale/delivery on any defect without rationalization.
- **Google Flow `Storyboard Studio` + `@Character` Voice-Profile Anchors + 4-Angle Camera System (`build_multi_angle_and_storyboard_plan`, `lint_package.py multi-angle-plan` & `cineflow_multi_angle_storyboard_plan` MCP Tool)**:
  - Codifies `0-credit` `/character` Voice-Profile binding (`Add from project` + `Select a voice` + `Customize performance`), 4-angle `Video -> Ingredients` re-shooting from `@MasterVideo` (`Wide -> Medium -> OTS Mechanism -> Close-Up Relief`), `Scenebuilder` `Cut on Action` (`1.5s–4s`) & `Master Audio Bed`, Arabic Maqam music direction (`Saba / Lami / Nahawand / Hijaz / Bayati / Rast`), and the live-verified Dec-2026 billing truth (`Describe how to edit this video…` bills **`1 credit/sec` at `360p`**, NOT `0 credits`).

## [9.4.0] — 2026-12-13
### Added & Upgraded (Pre-Flight Shot Feasibility & Prop-Physics Gate `GATE 1B`, `Nano Banana 3` `Start->End Frames`, AI Studio Forensic QA Trinity & 11-Plugin Ecosystem)
- Added `audit_generative_shot_feasibility` (`lint_package.py shot-feasibility` & `cineflow_shot_feasibility_gate`), `Nano Banana 3` default migration (`Nano Banana Pro` leaving Dec 22), AI Studio `forensic_video_qa` (`Decision 1` + `Transcribe 1` + `Robotics-ER 2`) & `genie_4_world`, and `cineflow-filmmaker-pack` 11th plugin delegation.

## [9.3.0] — 2026-12-12
### Added & Upgraded (Google Flow `https://flow.google.com/` On-Demand Video & 2K Image Generator, `flow-connector` MCP Bridge & `cineflow_google_flow_plan` MCP Tool)
- **On-Demand Google Flow Video & Image Generation Planner (`build_google_flow_generation_plan`, `lint_package.py google-flow-plan` & `cineflow_google_flow_plan` MCP Tool)**:
  - Added `build_google_flow_generation_plan` in `scripts/ecosystem_audio_hub.py` compiling borderless-sanitized `9:16` / `16:9` generation payloads for **`https://flow.google.com/`** across `flow-text-to-image`, `flow-image-to-image` (`0-credit` `Nano Banana Pro / 2 / 3` 2K visual plates), `flow-text-to-video`, `flow-frame-to-video`, `flow-ingredients-to-video`, and `flow-extend-video` (`Gemini Omni 1.2 Flash` & `Veo 3.1 Lite/Fast/Quality`).
  - Automatically emits ready-to-call **`flow-connector` MCP arguments** (`flow_status` -> `flow_generate` -> `flow_get_job`) plus authenticated browser session fallback steps and credit estimates.
  - Added **`cineflow_google_flow_plan`** as the 12th live tool in `mcp/craft_stdio_server.py` (`cineflow-craft-mcp`), completing the full **Google Creative Trinity** over MCP (`flow.google.com` + `flowmusic.app` + `aistudio.google.com`).
  - Upgraded `route_to_installed_plugin` (`route-ecosystem`) to attach `visual_generation_provider` (`https://flow.google.com/` + `flow-connector` MCP + `google-flow-studio` skill) automatically whenever a project needs bridging AI video clips, impossible transitions, or high-resolution visual plates.

## [9.2.0] — 2026-12-12
### Added & Upgraded (Zero-Dependency CineFlow Craft MCP Server, CapCut & Craft CMS MCP Interoperability, 3D Depth Reels, Song2MV, Huashu Launch Films, 10-Plugin Ecosystem & 20-Font Arabic Studio Vault)
- **Bundled Zero-Dependency Stdio MCP Server (`mcp/craft_stdio_server.py` — `cineflow-craft-mcp`) & Multi-MCP Ecosystem**:
  - Added `mcp/craft_stdio_server.py` (100% Python 3.9+ stdlib JSON-RPC 2.0 MCP server) exposing **11 live MCP tools**: `cineflow_route_ecosystem`, `cineflow_plan_beat_edl`, `cineflow_ducking_envelope`, `cineflow_font_pairing`, `cineflow_depth_reel_plan`, `cineflow_flowmusic_prompt`, `cineflow_aistudio_plan`, `cineflow_craft_council`, `cineflow_hooks_and_captions`, `cineflow_export_capcut_draft`, and `cineflow_audit_collisions`.
  - Documented and integrated zero-collision multi-MCP setup (`EXTERNAL_MCP_SERVERS_ECOSYSTEM` in `scripts/studio_config.py` and `references/17-depth-reels-song2mv-huashu-and-arabic-20-font-vault.md`) pairing `cineflow_export_capcut_draft` directly with **`capcut-drafts`** (`JmsLdrn/capcut-mcp`, 17 local CapCut Desktop draft tools), **`capcut-pro-api`** (`Atx-Guy/capcut-mcp-server`, 11 `VectCutAPI` HTTP tools), and **`craft-cms`** (`stimmtdigital/craft-mcp`, Craft CMS 5.12+ Streamable HTTP publishing/asset tools).
- **20-Font Arabic Studio Typography Pairing Engine (`select_arabic_font_pairing` & `lint_package.py font-pairing`)**:
  - Added `ARABIC_20_FONT_PAIRING_MATRIX` and `select_arabic_font_pairing` supporting 5 deterministic Arabic + Latin pairings (`viral_hook_reel` [`TS Zunburk VF` + `Lyon Arabic Display`], `national_khaleeji_heritage` [`Tasees` + `Lyon Arabic Display` + `Arslan Wessam`], `paper_collage_and_aldaheeh` [`Aref Ruqaa` + `Khalid Art` + `Amiri`], `poetic_majlis_and_calligraphy` [`Arslan Wessam` + `Amiri` + `DecoType Naskh Swashes` / `Urdu Typesetting`], and `modern_commercial_launch` [`Khalid Art` + `Lyon Arabic Display` + `Guesswhat`]) with `@font-face` CSS, escaped FFmpeg `fontfile=` paths, and Canvas 2D RTL `wordGap` rules.
- **Depth-Composited Reels, Song2MV & Huashu Launch Film Planner (`plan_depth_composited_reel_or_mv` & `lint_package.py depth-reel-plan`)**:
  - Added mathematical staging planners for `orbit_reel_3d` (3D card ring split across `z < 0` behind speaker cutout and `z >= 0` across lower chest band), `behind_the_person`, `shape_shift_match_cut`, `trial_reels_3x` (3 Instagram Trial Reel hook variants), `ranking_list_tier` (`S-to-F`), `song2mv_code_mv` (5-stage lyric/beat code-drawn MV pipeline), and `huashu_launch_film` (anti-slide energy-per-second curve).
- **10-Plugin Zero-Collision Orchestration (`251` Video/Motion Skills)**:
  - Expanded `INSTALLED_PLUGIN_ECOSYSTEM_MAP` and `route_to_installed_plugin` across `arabic-creator-motion` (`11`), `claude-editing-reels` (`22`), `openmotion-huashu` (`28` + `104` style recipes), and expanded `beat-sync-suite` (`8` skills including `song2mv`, `capcut-reels`, `ffmpeg-skill`, `video-agents-atlas`).

## [9.1.0] — 2026-12-12
### Added & Upgraded (100% Standalone Editing Craft, Energy-Wave Beat-EDL, Speech-Ducking, Mobile Captions, 22-Hook/Outlier Growth & HyperFrames/3D/Rigging Synthesis)
- **Native Standalone Craft & Growth Engines (`scripts/standalone_craft_engines.py` — Clean-Room `Apache-2.0`)**:
  - Added `plan_energy_matched_beat_edl` (`lint_package.py plan-beat-edl`): 4-stage energy-wave beat-EDL planner supporting dynamic beat-stride density, scale alternation (`WIDE <-> MEDIUM / CU`), `lead_clip_id`, beat-index `pin_map`, `exclude_ids`, `white_flash_montage` 4-frame decay filters, and `overunder_960x1080` dual-action vertical stack filtergraphs.
  - Added `build_speech_ducking_envelope` (`lint_package.py ducking-envelope`): deterministic speech-lookahead music ducking (`150 ms` pre-syllable ramp-down, `0.85 s` breath-pause bridge eliminating music pumping, `200 ms` post-word hold, `500 ms` recovery) plus calibrated FFmpeg `sidechaincompress` fallback.
  - Added `audit_mobile_caption_styling` (`lint_package.py caption-audit`): validates vertical `9:16` and landscape `16:9` captions against glyph-width fit (`chars * factor * font_px <= safe_width_px`), `<= 17.0 CPS`, `<= 2` lines, 1-frame flicker gap guards, TikTok/Reels `420 px` (`22%`) UI safe zones, and WCAG `4.5:1` FFmpeg ASS burn-in generation.
  - Added `generate_viral_hooks_and_outliers_plan` & `humanize_script_check` (`lint_package.py hooks-outliers`): 22 proven short-form hook archetypes in Arabic and English, anti-AI-cliché humanizer scoring, `>= 3.0x account median` organic outlier detection (`7..180` day window, `>= 10` sample guard, sponsored filter) with 5 remake angles, and creator style-cloning templates (including Vox halftone paper-collage support).
  - Added `run_specialist_craft_council` (`lint_package.py craft-council`): deterministic multi-specialist review & blueprint engine across `shortform_strategist`, `retention_editor`, `trailer_editor` (3-act halving ladder + silence drop + post-title button), `seamless_loop` (whole-bar untapered audio check), `podcast_and_review`, `arabic_visual_polish` (BiRefNet soft hair cutout, 3D exploded layer callouts, `1:1` `#F0EEE6` reel covers), `hyperframes_5_seams` (all 5 velocity-matched seams + `#root` opaque guard + truncated frame-math reconstruction), and `threejs_gsap_manim_rig` (8-GLB production 3D world gate, 2D SVG/Canvas joint-clamped character rigs, and 3b1b Manim storyboards).
- **Comprehensive Standalone Reference Handbooks & Dual-Mode Ecosystem Router (`references/15-*.md`, `references/16-*.md`, `scripts/ecosystem_audio_hub.py`)**:
  - Added `references/15-unified-editing-craft-beat-edl-and-creator-growth-manual.md` and `references/16-hyperframes-seams-3d-worlds-gsap-and-character-rigging.md` so any fresh GitHub clone operates 100% standalone while maintaining zero `SKILL.md` name collisions with optional local plugins.
  - Upgraded `route_to_installed_plugin` (`route-ecosystem`) to return `standalone_native_engines` (built-in CLI commands + local manuals) alongside optional `delegated_plugins`.

## [9.0.0] — 2026-12-11
### Added & Upgraded (Flow Music Soundtrack/Song Producer, Google AI Studio TTS & Multimodal Hub, & Zero-Collision 7-Plugin Orchestrator)
- **Original Music & Song Generation via `https://www.flowmusic.app/` (`scripts/ecosystem_audio_hub.py` & `route_15_flowmusic_song_and_score`)**:
  - Added `build_flowmusic_prompt` (`lint_package.py flowmusic-prompt`) targeting Google Labs **Flow Music** (`Lyria` + conversational `Gemini ProducerAI`) across 4 production modes: `instrumental_bed` (dialogue-safe `800–3500 Hz` vocal pocket), `vocal_song` (custom Arabic/English `[Verse]/[Chorus]/[Drop]/[Outro]` lyrics), `beat_montage_track` (BPM-locked hook riser + 00:03 drop + hard downbeat outro), and `remix_extend`.
  - Outputs conversational ProducerAI refinement recipes, Vocal/Instrumental stem-separation recommendations, commercial rights reminder, `beat_grid.py` handoff, and `48 kHz` `-14.0 / -20.0 LUFS` FFmpeg normalization commands.
- **Voiceover TTS & Multimodal Media Studio via `https://aistudio.google.com/` (`scripts/ecosystem_audio_hub.py` & `route_16_aistudio_voiceover_and_multimodal_studio`)**:
  - Added `build_aistudio_workflow` (`lint_package.py aistudio-plan`) covering `tts_single`, `tts_multispeaker` (**Gemini Flash TTS** Speech Playground with automatic Arabic diacritic ratio audit, pause-final `ة -> هْ` softening, clean `display_text` vs vocalized `tts_text` split, and `-14.0 LUFS` WAV mastering), `multimodal_video_analysis`, `imagen_keyframe`, `veo_prototype`, `lyria_sketch`, and `script_json_studio`.
- **Zero-Collision Multi-Plugin Orchestration Across All 7 Installed Plugins (`scripts/ecosystem_audio_hub.py`, `scripts/studio_config.py`, `references/14-flowmusic-aistudio-and-unified-plugin-orchestration.md`)**:
  - Added `route_to_installed_plugin` (`lint_package.py route-ecosystem`) delegating cleanly without skill duplication to `video-ad-editor` (`6`), `b-studio` (`3`), `beat-sync-suite` (`4`), `hyperframes` (`15`), `video-agent-skills` (`14`), `vidmoat-editing-craft` (`58`), and `openmontage-studio` (`86`), documenting the non-colliding rename guards (`ffmpeg-video-edit`, `openmontage-motion-graphics`).
  - Added `audit_skill_ecosystem_collisions` (`lint_package.py audit-collisions`) and removed stale `.agents/` and `studio/` duplicate folders at repository root so zero active skill collisions remain across all global skills and plugins.
- **Expanded Schema, Evals, HDR10 Tone-Mapping Guidance & Automated Test Coverage**:
  - Added `route_15_flowmusic_song_and_score` and `route_16_aistudio_voiceover_and_multimodal_studio` to `AUTONOMOUS_16_PIPELINES`, `select_pipeline_route`, `resources/blueprint_schema.json`, synchronized `resources/evals.json` & `evals/evals.json`, and `tests/test_post_and_tool_factory.py`.

## [8.1.0] — 2026-11-12
### Added & Upgraded (Precision Post-Production QA Gates, BiDi/Thumbnail/29MB Science & Omni 1.2 Native Partitioning)
- **Executable B Studio `21–25` & Rule 87 Post-Production Gates (`scripts/post_production_engine.py` & `scripts/lint_package.py`)**:
  - Added `run_bstudio_preflight_and_post_audit` (`lint_package.py preflight-audit`) enforcing:
    1. **`24_cut_align`**: Snaps graphic window ends `e` to hard source cuts `t_cut` when `0.02s < t_cut - e <= 0.30s` to eliminate double-cut flashes.
    2. **`22_preflight`**: Rejects overlapping camera moves (`t1 < t0 + d0`) and periodic-stripe strobe pans (`v_peak > 120 px/frame`).
    3. **`23_gaze_check`**: Blocks `NONE -> FULL` presenter returns while speaker gaze is lowered on notes (`t_return < gaze_up_s`).
    4. **`25_flash_check`**: Rejects Remotion CSS `backgroundImage: url(...)` flashes and single-frame luma spikes `> 45`.
    5. **`21_color_check` & `Rule 87`**: Verifies `bt709/tv` zero-loss thresholds (`|ΔY| <= 0.6`, `|ΔU|,|ΔV| <= 0.4`, `|ΔR - ΔB| <= 0.8`) and bitrate floor (`output_bitrate >= source_bitrate / 3`).
  - Added `analyze_pts_dropped_frame_gaps` + live `ffprobe` packet PTS gap counting (`delta > 0.07s`) with optical-flow `minterpolate` repair command generation.
  - Upgraded `detect_retakes_and_whisper_hallucinations` (`02a_whisper_check.py`) to flag untranscribed acoustic speech islands (`>= 1.2s` active RMS with zero Whisper words) and emit isolated `--condition_on_previous_text False` repair commands.
- **Arabic BiDi Range Isolator, Mobile Cover `12%` Validator & `< 29 MB` Bitrate Calculator (`scripts/arabic_helpers.py` & `scripts/post_production_engine.py`)**:
  - Added idempotent `isolate_bidi_number_ranges` (`\u2066...\u2069` LRI/PDI) so RTL Arabic number ranges (`25–30`, `٢٥–٣٠`) never visually flip into `30–25`.
  - Added `validate_cover_thumbnail_and_delivery_size` enforcing `12%` mobile thumbnail readability (`title >= 170px`, `subtext >= 110px`, `logo >= 200px`, `1080×1080` safe square `Y: 420..1500`, `chin >= 30px`), YouTube 3-concept `3840×2160` + `1280×720 < 2 MB` contract, and Two-Pass H.264 target bitrate calculation for `< 29 MB` (`FIT=1`) review files.
- **Gemini Omni 1.2 Native Partitioning, `DecisionLog` Governance & Schema/Doc Unification (`scripts/governance_and_omni.py`, `scripts/studio_config.py`, `resources/blueprint_schema.json`)**:
  - Upgraded `partition_runtime_into_allowed_blocks` with `omni_1_2_native=True` (`3..15s` `1-second` increments so `15s -> [15]` without odd-second rounding) and updated provider ID to `gemini_omni_flash_1_2`.
  - Added append-only `DecisionLog` keyed by `(category, subject)` (`locked` -> `revised`) with `validate_composition_runtime_choice` (`remotion` vs. `hyperframes`), `PROVIDER_REFRESH_2026_10_23` (`ElevenLabs v4`, `FLUX 3`, `Vidu Q4`, `Grok Imagine 1.5`, `BMTS-Lite`), and `HYPERFRAMES_9_OFFICIAL_SKILLS`.
  - Added `route_13_product_review_reel` and `route_14_isometric_machine_explainer` to `resources/blueprint_schema.json` and unified all 14 autonomous pipelines across `references/architecture-and-pipelines.md`, `references/programmatic_editing_and_motion_guide.md`, and `references/multi-agent-orchestrator.md`, while restoring full `[6.0.0]–[7.0.0]` release notes below.

## [8.0.0] — 2026-11-11
### Added & Upgraded (Comprehensive Video Production Agent, Google Flow Omni 1.2 Unification, Multi-NLE Exporters & On-Demand Tool Factory)
- **Executable Post-Production & Zero-Loss Signal Engine (`scripts/post_production_engine.py`)**:
  - Added Rule Zero capability & source media fingerprinter (`probe_environment_and_media`: `SHA-256`, HDR `HLG/PQ`, mobile rotation `90°/270°`, `bt601`/`pc` full-range stream checks).
  - Added 3-mode adaptive silence cutter (`plan_adaptive_silence_cuts`: `remove`, `speed_up` with chained `atempo` filters for `> 2.0x`, `mark`; container-safe `-c:v copy` detection commands and `120ms/150ms` Arabic breath/consonant padding).
  - Added `120 Hz` HPF waveform word-onset snapper (`snap_word_timestamps_to_waveform` with `-20ms` visual pre-lead) and duplicate retake + Whisper hallucination loop detector (`detect_retakes_and_whisper_hallucinations`).
  - Added zero-sample `48 kHz` procedural broadcast WAV synthesizer (`synthesize_procedural_sfx_wav`: `18` sounds including `< 3 kHz` warm `whoosh_up/down`, Shepard `riser`, Doppler `swoosh_pass`, and `phone_top_pluck` `420–3200 Hz` mobile beat translation with automatic acoustic `_lead_s` calculation).
  - Enforced the **Dual Loudness & Zero-Loss Voice/Color Law**: `-20.0 LUFS` linear fixed-gain (`<= -1.0 dBTP`, zero dynamic compressor pumping) for real human voice (`own`) verified via waveform subtraction (`corr >= 0.999`, `|ΔRMS| < 0.15 dB`), `-14.0 LUFS` lookahead-limited linear loudnorm (`<= -1.5 dBTP`) for synthetic/commercial mixes, `bt709/tv` `yuv444p` intermediates, and Scale-to-COVER beat-locked FFmpeg filtergraph generation.
- **Multi-NLE Final Timeline & Desktop Motion Exporters (`scripts/nle_project_exporters.py`)**:
  - Added frame-accurate project exporters from `06_package.json` for **CapCut Desktop** (`draft_content.json` + `draft_meta_info.json` in microseconds with semantic word anchors `"S1:كلمة-0.1"` and ProRes 4444 overlay tracks), **Premiere Pro / Final Cut Pro / DaVinci Resolve (`FCPXML v1.10`)**, **Universal `CMX 3600 EDL`**, **DaVinci Resolve Studio (`DaVinciResolveScript` with 7-Node DaVinci Wide Gamut CST protecting the `123°` skin I-line + Fairlight `-9.5 dB` ducking)**, **Adobe After Effects (`.jsx` ExtendScript)**, and **Blender 4.x/5.x (`bpy` `AgX` `TRACK_TO` camera rigs)**.
- **On-Demand Montage & Editing Tool Synthesizer (`scripts/on_demand_tool_synthesizer.py` & `references/13-on-demand-tool-synthesis-and-nle-automation.md`)**:
  - Built 5 instant fallback tool generators (`browser_nle_studio` single-file HTML5 Canvas + WebAudio non-destructive timeline editor, `standalone_ffmpeg_cutter`, `procedural_sfx_pack`, `manim_scientific_scene` with 25-module / 15-builtin `AST Security Gate`, and `hyperframes_atelier_bundle` with opaque `#root` White-Flash Guard, `*.motion.json`, and Vector-Law `ledger.json`).
  - Added `NonDestructiveTimeline` (`Source-Time Anchoring` with undoable `blade`, `roll_spine`, `slip`, `detach_voice` J/L-cut, and `4-Window FULL/CARD/SIDE/NONE`), `AssetCache` (`SHA-256` + `events.jsonl`), and `build_billing_recovery_state` (`retry_safe=False` & free `GET` `resume_video_uri` recovery).
- **Google Flow (`flow.google.com`) & HyperFrames Harmonization (`scripts/studio_config.py`, `scripts/arabic_helpers.py`, `scripts/governance_and_omni.py`, `scripts/lint_package.py`)**:
  - Purged remaining `Omni 1.1` legacy durations/references and replaced rebate-triggering film-stock/camera slash macros (`/kodak2383`, `/35mmfilm`, `/arri`) with borderless optical descriptions.
  - Upgraded HyperFrames pre-render gate from deprecated `npx hyperframes validate` to `npx hyperframes check --json --snapshots --caption-zone` + `validate_hyperframes_vector_seams`.
  - Added `route_13_product_review_reel` and `route_14_isometric_machine_explainer`, `patch_ruqaa_taa_marbuta_zwj` (`\u200D` for `Aref Ruqaa`), and `compute_behind_head_kashida_gap` (`headGap`).

## [7.0.0] — 2026-11-06
### Added & Upgraded (Pure Gemini Omni 1.2 Flash Native Edition — `google-flow-director v3.0.0`)
- **Gemini Omni 1.2 Flash Native Architecture (`scripts/studio_config.py`, `scripts/governance_and_omni.py`, `scripts/arabic_helpers.py`, `SKILL.md`, `references/09-google-flow-agent-scenes-and-tools-mastery.md`)**:
  - Upgraded default Google Flow and Interactions API model to **`Gemini Omni 1.2 Flash`** (`flow.google.com` UI: `Omni 1.2 Flash`, internal RPC codename: `macaron_cookie`, Gemini API ID: `gemini-omni-1.2-flash`, Vertex AI slug: `omni-1-2-flash`, released `2026-11-05` at **`$0.07/second` for `720p`** — **30% lower** than Omni 1.1).
  - **Purged 3 Obsolete Legacy Rules (`purged_legacy_rules`)**:
    1. Purged *Single-Speaker Shot Lock / Gender-Morphing Workaround* — replaced by native **Multi-Speaker Conditioning** routing distinct `1-second` voice references to `4+` characters in a single `15s` clip with expressive lip-sync and zero identity/gender drift.
    2. Purged *Avoid Multi-Angle Front-and-Back References in One Shot* — replaced by native **Multi-Modal Reference Adherence** combining model photos, front-and-back garment/product shots, `3-second` motion reference clips, and `1-second` voice cues across `360°` turns and match cuts.
    3. Purged *Mandatory Full Clip Re-Generation on Background/Lighting/Aspect Changes* — replaced by **`0-credit` Multi-Turn Conversational Editing & Motion Transfer** (`macaron_cookie_edit` / `macaron_cookie_edit_360p`) across full `15s` clips.
  - **Integrated the 6 Core Pillars (`core_pillars_v3`) & 3 Native Prompt Templates (`prompt_templates_v3` / `compile_omni_1_2_native_prompt`)**:
    - **Pillar 1**: `360p/720p` Fast Draft (`1 credit/s` at `360p` for `3..10s`, `3 credits/s` at `720p`) ➔ `0-credit` Multi-Turn Conversational Edit & Motion Transfer ➔ `0-credit` `1080p` / `50-credit` `4K` Master Upscale.
    - **Pillar 2**: Native **`3s` to `15s` in `1-second` increments** (`ALLOWED_CLIP_DURATIONS = (3..15)`, `MAX_SINGLE_SHOT_SECONDS = 15`, `Length` slider on `flow.google.com` for `t2v/i2v/r2v`, `3..10s` for `Frames` First-to-Last Keyframe Interpolation & `Extend`).
    - **Pillar 3**: Multi-Modal Reference Adherence (Front/Back Images + `3s` Motion Clips + `1s` Voice Cues).
    - **Pillar 4**: Native Multi-Speaker Conditioning & Direct Arabic Dialect Prefix Law (`يتحدث باللهجة الخليجية: "<النص>"` or target regional dialect directly before quoted dialogue).
    - **Pillar 5**: Unbroken Cinematic Camera Control (continuous FPV drone flythroughs guided by architectural reference photos, unbroken crash zoom-outs, and `360°` orbits).
    - **Pillar 6**: Clean `Scenebuilder` Timeline Assembly (approved `1080p/4K` upscaled masters only, `Shot 1 -> Shot N`) + Full-Bleed Borderless Frame Sanitizer (stripping `Kodak Vision3 500T` / film-stock rebate tokens).
- **Updated Schemas & Templates (`resources/blueprint_schema.json`, `resources/flow_pipeline_schema.json`, `templates/flow_agent_project_init.template.json`)**:
  - Expanded `allowed_clip_seconds` to `[3..15]` and `flow_pipeline_schema.json` `duration` enum to `["3s".."15s"]` with `"Omni 1.2 Flash"` as default model.

## [6.6.0] — 2026-11-03
### Added (22-Tool Creative & Generative Video Ecosystem + Human-Level Cultural, Dialect & Media Psychology Mastery)
- **Complete 22-Tool Creative & AI Video Ecosystem (`references/11-22-tool-video-ecosystem-and-nle-mastery.md` & `ECOSYSTEM_22_TOOLS_REGISTRY`)**:
  - Added actionable CLI/API hooks, prompt grammars, camera command tokens, and post-production interchange rules for all **22 tools**:
    - **3D & Motion Graphics (`4`)**: `Blender` (`bpy` headless CLI, AgX/ACEScg, Geometry Nodes), `Cinema 4D` (`c4d` Python SDK, MoGraph Fields Spring, Redshift Cryptomatte AOVs, Cineware), `Adobe After Effects` (`aerender`, JS Expressions `sourceRectAtTime` RTL pills, `.mogrt`), `Apple Motion` (`.motn` Behaviors, FCP Rig publishing).
    - **Professional NLEs (`4`)**: `DaVinci Resolve Studio` (`DaVinciResolveScript`, 7-Node DaVinci Wide Gamut CST pipeline, Magic Mask skin protection, Fairlight `-14.0 LUFS`), `Adobe Premiere Pro` (`FCPXML`/`EDL` beat markers, Essential Sound ducking), `CapCut` (`draft_content.json` microsecond generator), `Wondershare Filmora` (`.wfp`, Silence Detection `-32dB`, AI Audio Stretch).
    - **AI Avatar, Long-Form Storyboard & Cloud Repurposing (`5`)**: `HeyGen` (`Avatar IV` API v2 + vocalized Arabic visemes), `Synthesia` (`Express-2 Avatars`), `MagicLight.AI` (5-stage Character Bible Asset Store + Nano Storyboard 30–50m long-form workflow), `Veed.io` (`Eye Contact` + `Clean Audio`), `OpusClip` (`ClipAnything` virality scoring + `9:16` active-speaker face-tracking).
    - **Frontier Generative Video Models (`9`)**: `Google Veo 3.1`, `Google Flow` (`Omni 1.1 Flash` + `Nano Banana Pro`), `Runway Gen-4` (`Act-One`), `Kling AI 2.1/3.0` (`Elements` + 6-axis Camera Control), `Hailuo AI / MiniMax` (`I2V-01-Director` bracketed camera commands `[Push in, Pan right]` + `S2V-01`), `Wan 2.1/3.0` (`VACE` + `FLF2V`), `Dreamina` (`Seedream 3.0`), `Seedance 2.0` (`@Image1`/`@Video1`/`@Audio1` multi-shot syntax), and `Higgsfield AI Studio` (`Soul ID` + `DoP` presets `SnorriCam`, `Crash Zoom`, `Bullet Time`).
- **Human-Level Arabic Dialectology, Cultural Etiquette & Media Psychology (`references/12-human-cultural-dialects-and-media-psychology.md`)**:
  - Documented the **12-Dialect Sociolinguistic Matrix**, **6 Cultural & Majlis Etiquette Laws** (`Dallah` in left hand, `Finjan` offered with right hand filled one-third, regional `Thobe/Kandura/Dishdasha/Shemagh/Ghutra/Kuma` precision, intergenerational respect), and **Behavioral Media/Advertising Psychology** (Schwartz's 5 awareness stages, Kahneman System 1/2 cognitive ease, Cialdini's triggers, Binet & Field dual-engine law, and 2026 short-form retention gates).
- **Programmable Compilers & CLI Subcommands (`scripts/arabic_helpers.py` & `scripts/lint_package.py`)**:
  - Added `compile_multi_platform_tool_payload` (`lint_package.py tool-payload`) and `audit_cultural_and_dialect_authenticity` (`lint_package.py cultural-audit`), and unified model registry verification dates (`2026-11-03`) across `studio_config.py`, `references/model-registry.md`, and `references/08-model-registry-and-benchmarks.md`.

## [6.5.1] — 2026-11-03
### Added
- **`scripts/lint_package.py`**: CLI for the governance functions that had no entry point (`audit_sfx_governor`, `validate_window_schedule_and_face_guard`, `lint_flow_continuity_and_platform_profile`, `sanitize_flow_video_prompt`, `generate_contract_storyboard_prompt`) with `check` / `sanitize` / `storyboard` sub-commands; wired into SKILL.md Section 4, README and CI.
- `tests/test_lint_package.py` (12 tests): linter behaviour, CLI exit codes, hard JSON-schema validation of blueprint examples, `flow_pipeline_schema.json` validity, template structure.
- `examples/flow_pipeline.example.json`: a schema-valid Flow pipeline sample.
### Changed
- CI runs on a Python `3.9 / 3.11 / 3.12` matrix (MCP dependencies are installed only on Python >= 3.11) and now also runs `--verify-plan` and the new linter.
- `jsonschema` is a hard dev dependency; the schema test no longer skips silently when it is missing.

## [6.5.0] — 2026-11-03
### Added (Google Flow CLI, Scripting `v1.6.0`, Omni Flash UGC & Browser Automation Mastery)
- **Unified Reference & Declarative Pipeline Schema (`references/10-google-flow-cli-scripting-and-automation-mastery.md` & `resources/flow_pipeline_schema.json`)**:
  - Synthesized `google-flow-scripting-skill` (`v1.6.0`), `google-flow-cli`, `google-flow-api` (`omni-flash-video` & `ugc-product-video`), and `Google-Flow-Automation`:
    1. **Surface × Model × Mode × Duration Matrix (`FLOW_SURFACE_MODE_DURATIONS`)** across `flow` and `gemini-api` (`veo-3.1-lite`, `veo-3.1-fast`, `veo-3.1-quality`, `omni-flash`).
    2. **8-Point Continuity & Mechanical Script Linter**: forbids backward references (`"from segment 1"`, `"the same trader"`, `"as before"`, `"still wet"`), token-bleed numbers/hex codes/bracketed set names (`3500K`, `#FFAA00`, `(Market Lane)`), and non-canonical or bare `@PascalCase` handles.
    3. **Contract-Compliant Storyboard Contact-Sheet Generator**: maps `4s -> 2x1`, `6s/8s -> 3x1`, `10s -> 2x2`, opens copy-paste prompt with `GENERATE THE STORYBOARD IMAGE NOW.`, and separates Operator Notes and Approval Checklist.
    4. **Zero-Bot-Flag Chrome CDP (`port 9222`), 5-Stage Agent State Machine & Angular CDK/ProseMirror Selector Map**: documents `aisandbox-root > flow-project-shell`, `.cdk-overlay-pane` mediaType-first switching, `Escape` backdrop dismissal, virtualized `flow-video-tile` hover-to-mount, signed CDN URLs, and declarative `flow.json` chained-keyframe pipelines.
    5. **Exact Credit Table & 6-Step Checkpointed UGC Product Video Pipeline (`ugc_state.json`)**: documents `Omni 1.1 Flash` (`4s=7/4`, `6s=10/5`, `8s=12/6`, `10s=15/7`, `edit=20/10` at `720p/360p`), free `1080p` upscales, `0-credit` `Nano Banana` reference sheets, shared `startImage = endImage` unified anchor stills for seamless loop cuts, and React native prototype value/file setters + `Policy Error` vs `Server Busy` queue classification.
- **Programmable Validators & Generators (`scripts/governance_and_omni.py` & `scripts/cineflow_compiler.py`)**:
  - Added `lint_flow_continuity_and_platform_profile` and `generate_contract_storyboard_prompt` with full unit test coverage in `tests/test_montage.py`.

## [6.4.0] — 2026-11-02
### Added (Google Flow Complete Ecosystem Mastery, Native Dialect Law & Anti-Hallucination Prompt Sanitizer)
- **Google Flow Agent, Voices/Characters/Avatars, Scene Builder & `Mondo Sónico` (`references/09-google-flow-agent-scenes-and-tools-mastery.md` & `templates/flow_agent_project_init.template.json`)**:
  - Added the structured **JSON Project Initialization Brief** (`flow_agent_init` v2.0) for `Flow Agent` (`Agent instructions` + `Agent settings`), locking `@Character` tags, `@Voice` profiles, dialect phonetic lexicons (`باجر -> Baa-gir` with hard `G`, `تقول / دقايق / عقب / قبل` with hard Gulf `G`), and `Scenes` (`Add to scene`, `+ New scene`, `Add clip`, `Extend Veo 3.1 - Lite`) + `Mondo Sónico` multi-track sound design.
  - Updated `references/02-flow-rules.md` and `references/07-field-tested-production-lessons.md` with the **Omni 1.1 Flash Native Dialect Law** (natural dialect orthography + English phonetic brackets without textbook MSA tanween), **Visual-Audio Conditioning Wardrobe Lock** (preventing South-Asian/foreign accent drift), and **Anti-Lens-HUD / Anti-Text-Hallucination Laws**.
- **Programmable Helpers & Sanitizer (`scripts/arabic_helpers.py` & `scripts/governance_and_omni.py`)**:
  - Added `format_omni_flash_dialect_dialogue` to strip textbook MSA tanween/harakat for `Omni 1.1 Flash` native multimodal speech and generate English phonetic brackets.
  - Added `sanitize_flow_video_prompt` to strip numeric lens specs (`85mm f/1.8 Anamorphic`), replace negative text phrases (`no text`, `no subtitles`) with positive optical framing, replace handwritten paper note props, and flatten multi-line prompts into single-line strings for Google Flow's Slate.js editor.

## [6.3.0] — 2026-11-02
### Added (B Studio `v1.0.10` & Video-Edit `v1.1` Mastery Integration)
- **Reference Constitution (`references/b-studio-and-video-edit-mastery.md`)**:
  - Documented the **Zero-Loss Voice & Color Preservation Pipeline** (`48kHz` 24-bit stereo `pcm_s24le` `voice.wav` separate from `16kHz` Whisper `a.wav`, `corr >= 0.999`, `|gain| < 0.15 dB`, `yuv444p` `bt709/tv` intermediate, silent PNG Remotion render, `|ΔY| <= 0.6`, `|ΔR - ΔB| <= 0.8`).
  - Documented **Balanced Two-Line Word-Reveal Captions** (Rule 76 `even(ws, n)` balanced word partitioning with `visibility: 'hidden'` pre-spoken layout lock and `CAPMOVE` collision avoidance).
  - Documented the **4 Window States (`FULL`, `CARD`, `SIDE`, `NONE`)** for `9:16` (`1080×1920`) and `16:9` (`1920×1080`), hair-safe ceiling `fullFloor = face_top_y - 158`, and `baked_faces` guard.
  - Documented the **10 Visual Metaphor Mechanisms** (`odometer`, `dotGrid`, `donutSplit`, `flipCard`, `stackBlocks`, `growBars`, `iconStrip`, `windingPath`, `rings`, `gauge`), the **Vox Paper-Collage Kit** (`15fps` `step(t)` posterized time, `PushPin`, `Yarn`/`yarnPath`, `HandStamp`, `Highlight` with `isolation: 'isolate'`), **Gaze-Raise Cuts**, **Source-Cut Alignment**, and **Interactive NLE Operations (`rollSpine`, `slideSpine`, `slip`, `cutWords`, `capPauses`, `detachVoice`, 5+1 Inspiration Session & Clip Dissection)**.
- **Programmable Validators & Helpers**:
  - Added `split_caption_cards_balanced` in `scripts/arabic_helpers.py`.
  - Added `audit_sfx_governor` and `validate_window_schedule_and_face_guard` in `scripts/governance_and_omni.py` (re-exported in `scripts/cineflow_compiler.py`) with full unit test coverage in `tests/test_montage.py`.

## [6.2.0] — 2026-11-02
### Fixed & Improved (Repository Audit & Code Review Hardening)
- **Modularized Compiler & Pylint Cleanliness**:
  - Split `scripts/cineflow_compiler.py` (previously 1,764 lines) into three focused modules under the 1,000-line limit:
    - `scripts/arabic_helpers.py` (Arabic dialect detection, safe Kashida/Tatweel, lip-sync splitting, ZWJ letter splitter, video-first layout validator).
    - `scripts/governance_and_omni.py` (delivery promise validator, scene variation & anti-slideshow auditor, Gemini Omni Flash stateful payload builder).
    - `scripts/cineflow_compiler.py` (core blueprint compiler and CLI).
  - Fixed missing `Optional, Set` typing imports and `text_ratio` naming in `cineflow_compiler.py` / `governance_and_omni.py`.
  - Removed unused variables/imports in `scripts/beat_grid.py` (`tol_s`, loop cell variable binding), `scripts/make_srt.py` (`Dict`), and `tests/test_cineflow_compiler.py` (`pytest`).
  - Updated empty list assertions (`not errs`) in `tests/test_montage.py`.
- **Unified Naming & Centralized Model Registry**:
  - Unified skill name (`cineflow-ai-studio`) and MCP server name (`cineflow-omni-agent`) in `mcp/project-setup.sh`.
  - Centralized `MODEL_REGISTRY`, `MODEL_REGISTRY_LAST_VERIFIED = "2026-11-02"`, and `OMNI_FLASH_MODEL_DEFAULT` in `scripts/studio_config.py`, read directly by `mcp/server.py` and `mcp/project-setup.sh`.
- **MCP Server Security & Lazy Initialization (`mcp/server.py`)**:
  - Replaced `pickle.load` / `token.pickle` in `upload_to_youtube` with safe JSON serialization (`token.json` via `Credentials.from_authorized_user_file` and `creds.to_json()`).
  - Replaced import-time `genai.Client()` initialization with lazy `_get_client()` initialization that raises a clear error if `GEMINI_API_KEY` / `GOOGLE_API_KEY` is missing.
  - Added `.gitignore` to protect `client_secrets.json`, `token.*`, `.mcp.json`, `.env`, and `*gemini.key`.
- **CI Coverage & Dynamic Reference Verification**:
  - Added `pyproject.toml`, `requirements-dev.txt`, and `scripts/verify_skill_references.py` (automatically checks every file referenced in `SKILL.md` and `README.md` and ensures `evals/evals.json` and `resources/evals.json` stay in sync).
  - Added `mcp/server.py` and `tests/test_omni_agent.py` to `.github/workflows/ci.yml` (`pylint` and `pytest`).
- **Documentation & Attribution**:
  - Streamlined `README.md` as a concise entry point and moved deep architectural documentation to `references/architecture-and-pipelines.md`.
  - Added sample generated files (`examples/generated_perfume_ad.json`, `examples/multi_agent_plan.json`, `examples/script_source.json`) so every command in `README.md` runs out of the box.
  - Documented external source, version (`v4.0.539`), and license attribution for `references/remotion_skills_official/` and added `scripts/sync_remotion_skills.py`.

## [6.1.0] — 2026-11-02
### Added
- Integrated official **Remotion v4.0.539** rules (`references/remotion-v4-mastery.md` and `references/remotion_skills_official/`), including Arabic ZWJ per-letter animation (`split_arabic_letters_zwj`) and video-first layout validation (`validate_video_first_layout`).
- Integrated **Gemini Omni Flash Stateful Interactions API** (`references/gemini-interactions-api.md`, `mcp/server.py`, `mcp/project-setup.sh`, `tests/test_omni_agent.py`).

## [6.0.0] — 2026-11-01
### Added
- Initial unified release combining CineFlow AI Studio, Rhythmic Beat-Locked Montage (`scripts/beat_grid.py`), 7-Agent Orchestrator (`scripts/multi_agent_orchestrator.py`), Showrunner validators (`scripts/validate_package.py`, `scripts/estimate_cost.py`, `scripts/make_srt.py`), and 4 golden examples.
