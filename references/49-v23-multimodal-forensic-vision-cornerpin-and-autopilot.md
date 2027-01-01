# Reference 49 — CineFlow `v23.0.1` Total Integration: Role-Based Studio Tool Matrix, `Wan 2.2` Quarantine, Anti-Mediocrity Gate, RULE #2 Multimodal Forensic Loop, 4-Tier Active-Speaker Vision, `GCC-PHAT`, Frame-Domain Corner-Pin, Shot Color Match, Eyeline Continuity, Native ComfyUI Neural Passes & Stage-3-Gated Autopilot

## 1. RULE #2 Automated Multimodal Vision/Audio Forensic Loop (`scripts/autopilot_pipeline.py`)

Closes post-render verification without ever judging motion from thumbnails alone:
- **Inspection Bundle (`extract_forensic_inspection_bundle`)**: Generates an $N \times M$ index contact sheet (`forensic_contact_sheet.png`), **3 full-resolution (`1080p/2K` unscaled) hero keyframes at `15% / 50% / 85%`** (`hero_15pct_fullres.png`, `hero_50pct_fullres.png`, `hero_85pct_fullres.png`), an automatic **`< 18 MB` `720p` CFR motion review proxy** whenever the master exceeds `20 MB`, a temporary QA-only **`0.65x` phoneme-microscope WAV** (`forensic_065x_phoneme_microscope.wav` while production VO remains `1.00x`), and a **`0` clipped PCM sample** check.
- **Non-Swallowed Dual-Layer Scoring (`run_multimodal_forensic_loop`)**: Runs real `Gate S1` (`audit_raw_clip_pre_vfx_optical_flow(str(mp), clip_id=shot_id)` — never silently passing on exception), `Gate M` (`face_present` & `mouth_roi_norm`), `Gate 3` ITU-R BS.1770-5 `ebur128`, and `0`-clipped PCM telemetry, fused with live **Gemini Multimodal File API** scoring across 5 axes when `GEMINI_API_KEY`/`GOOGLE_API_KEY` is configured.
- **Surgical Auto-Reroll (`auto_reroll_plan`)**: Bounded to `max_rerolls = 2` with corrective directives and automatic fallback (`adapters/flow_omni_scenebuilder.md` -> `adapters/comfy_wan_kinetic.md`).

```bash
python scripts/autopilot_pipeline.py forensic-loop --media master.mp4 --script "النص العربي المتوقع"
```

## 2. 4-Tier Active-Speaker Face/Gaze Vision & True Frequency-Domain `GCC-PHAT` (`scripts/smart_human_montage_and_live_nle.py`)

- **4-Tier Active-Speaker & Gaze Vision (`detect_faces_modern_vision`)**:
  1. `yunet_onnx`: OpenCV `FaceDetectorYN` 5-landmark frontal `gaze_score`, `gaze_direction` (`left`/`center`/`right`), and mouth-ROI temporal motion.
  2. `mediapipe`: MediaPipe 6-keypoint gaze vector + lower-face mouth motion energy.
  3. `opencv_haar_active_speaker`: Frontal + profile Haar cascades with upper-face symmetry gaze + mouth-band delta.
  4. `stdlib_ycbcr_active_speaker`: Pure-stdlib dual-hemisphere YCbCr skin chroma + active mouth-band motion clustering (100% Python 3.9 `pylint`-safe non-optional `prev_buf`).
- **True Frequency-Domain `GCC-PHAT` (`compute_gcc_phat_lag_s`, `sync_multicam_audio_waveforms(..., sync_method="gcc_phat" | "hybrid")`)**:
  Computes speech-band (`80..4000 Hz`) Phase-Transform cross-spectrum $X(\omega)Y^*(\omega)/(|X(\omega)Y^*(\omega)| + \epsilon)$ via `numpy.fft.rfft`/`irfft` (or pure-stdlib Cooley-Tukey Radix-2 FFT fallback) + 3-point parabolic sub-sample refinement for `< 2 ms` multi-mic sync accuracy even in reverberant rooms.

## 3. Frame-Domain (`in`) Optical-Flow Corner-Pin, Shot Color Match & Eyeline Continuity (`scripts/feature_film_3d_compositor_and_blender_bridge.py`)

- **Per-Frame Optical-Flow Planar Corner-Pin (`track_planar_quad_optical_flow`, `compile_planar_corner_pin_hud_filtergraph`)**:
  Tracks interior Shi-Tomasi + Sobel-filtered perimeter features via Pyramidal Lucas-Kanade (`cv2.calcOpticalFlowPyrLK`, forward-backward `< 1.75 px`) + RANSAC 8-DOF homography (or pure-stdlib 9x9 SAD fallback).
  - **FFmpeg `perspective:eval=frame` Frame-Domain Law**: FFmpeg's `vf_perspective` only exposes `W`, `H`, `in`, and `on` (**NEVER `t`**). Keyframed expressions compile strictly in input frame index **`in`** (`if(lt(in,f1),...)`), use `pad=W+4:H+4:2:2:color=black@0,scale=W:H:flags=neighbor` so the 1px outer rim stays `alpha=0` without Lanczos bleed, derive `screen_hologram` masks from `[1:v]` (`:shortest=1`), and wrap mixed Arabic/numeric HUDs in `<bdi dir="ltr">`.
- **Cross-Engine Shot-to-Shot Color & Exposure Continuity Matcher (`compute_shot_color_match_filter`)**:
  Measures boundary RGB mean/std and 5th-percentile black floor across heterogeneous `Google Flow`, `ComfyUI Wan 2.2`, and `Blender 5.3 AgX` shots and compiles linear-safe `RGB (gbrp)` `lutrgb` gain/black-point trims -> `BT.709`.
- **Eyeline Reciprocity & Cut-on-Action Continuity Auditor (`audit_eyeline_and_action_match_continuity`)**:
  Verifies shot-reverse-shot horizontal gaze reciprocity (`left` <-> `right`) across same-scene dialogue cuts and directional motion continuity (`motion_vector_x`) + `2..3f` overlap on `action_match_cut`.

## 4. Verified Native ComfyUI Neural VFX & Camera Control (`scripts/comfyui_video_bridge.py`)

- **`compile-depth` (`build_depth_anything_video_workflow`)**: Auto-tiers by VRAM (`vram_gb < 16` -> `video_depth_anything_vits_fp16.safetensors` [`6.8 GB FP16`], `16..23 GB` -> `vitb`, `>= 24 GB` -> `vitl` [`23.6 GB FP16`]), supporting `VideoDepthAnythingPreprocessor` & `DepthAnything_V2`.
- **`compile-matte` (`build_birefnet_sam2_matte_workflow`)**: Hair-strand accurate `BiRefNet` / `SAM2` + `VITMatteDetailRefine` matting for behind-subject Arabic typography.
- **`compile-lipsync` (`build_latentsync_s2v_lipsync_workflow`)**: Verified native ComfyUI `Wan 2.2 S2V` graph (`CLIPLoader` + `AudioEncoderLoader` [`wav2vec2_large_english_fp16.safetensors`] + `AudioEncoderEncode` + **`WanSoundImageToVideo`** + `KSampler` + **`VAEDecodeTiled`**) or `LatentSyncNode` (`latentsync_15`) governed by `Gate M`.
- **`compile-camera-ctrl` (`build_wan22_camera_control_workflow`)**: Verified native **`WanCameraImageToVideo`** + `WanCameraEmbedding` 3D camera-pose controlled I2V (`dolly_in`, `dolly_out`, `pan_left`, `pan_right`, `tilt_up`, `tilt_down`, `orbit_arc`).

## 5. Stage-3-Gated Showrunner Autopilot (`scripts/autopilot_pipeline.py` & `router_cli.py autopilot`)

Orchestrates all 5 stages with atomic `autopilot_checkpoint.json` resume, project-agnostic `"CLASSICAL_FUSHA"` default (`RULE #1`), mandatory `Case B` Stage-3 approval pause (`PAUSED_AWAITING_STAGE3_APPROVAL` until `--stage3-approved` or `--case-a-sheet`, `RULE #5`), and strict `06_Final_Masters/` purity (opt-in `--render-previz-animatic` writes strictly inside `05_Proxies_and_Timelines/previz_animatic/`, `RULE #3`).

```bash
python scripts/autopilot_pipeline.py run --brief "فيلم خيال علمي سينمائي عن مسبار فضائي" --aspect-ratio 2.39:1 --duration 18 --out ./projects
# After reviewing Stage-3 Design Sheet & 4 Style Frames:
python scripts/autopilot_pipeline.py run --brief "فيلم خيال علمي سينمائي عن مسبار فضائي" --aspect-ratio 2.39:1 --duration 18 --stage3-approved --out ./projects
```

## 6. `v23.0.1` Programmatic `Wan 2.2` Emergency-Only Quarantine & 4-Question Anti-Mediocrity Gate

- **Programmatic `Wan 2.2` Quarantine (`scripts/comfyui_video_bridge.py`):**
  - Local `ComfyUI Wan 2.2` generation (`generate_wan22_clip` / `comfyui_video_bridge.py generate`) is HARD-LOCKED behind `validate_wan22_unlock_reason(unlock_reason)` and required CLI flag `--unlock-reason` accepting ONLY:
    1. `flow_policy_blocked_after_3_retries`
    2. `cloud_unreachable_confirmed`
    3. `explicit_user_request`
  - Omitting or passing an unapproved reason raises `PermissionError("WAN22_QUARANTINE_LOCKED: ...")` before uploading frames or contacting ComfyUI. Ordinary photos, architecture, water, and unobstructed cinema scenes MUST run on **`Google Flow`** (`Nano Banana 3 2K` + `Omni 1.2 Flash` / `Veo 3.1`) first so humans, cloth, water, and light move coherently in one unified living shot.
- **Director's 4-Question Anti-Mediocrity Self-Disqualification Gate (`scripts/collage_25d_aesthetics_and_12point_qa_engine.py`):**
  - `audit_anti_mediocrity_disqualification_gate(...)` enforces automatic disqualification (`AUTOMATIC_FAIL_DISQUALIFIED`) on any render with (1) frozen humans/vehicles in a static plate (`> 1.5s`), (2) flat 2D sticker masks or NumPy/OpenCV color-spill overlays, (3) unjustified emergency fallbacks replacing flagship `Google Flow` / `ArtCraft` / `Blender 5.3` / `DaVinci Resolve` tools, or (4) recycled unrelated-mood music or crushed dynamics (`LRA < 5.5 LU`).
