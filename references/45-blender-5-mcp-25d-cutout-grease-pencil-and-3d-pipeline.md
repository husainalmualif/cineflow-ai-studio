# Reference #45 — Blender `5.1+/5.3+` & Official `Blender Lab MCP` Executable Studio (`2.5D Multi-Plane / Cutout Armatures`, `3D Exploded Layer Stack`, `VFX Multi-Layer EXR`, `48kHz Audio/Lip-Sync`, `85mm Commercial Studio`, `6 Node Blueprints`, `MCP JSON Compiler` & `B1..B7`)

> **Version:** `CineFlow AI Studio v21.1.0` • **Engine:** [`scripts/blender_25d_and_3d_studio_engine.py`](../scripts/blender_25d_and_3d_studio_engine.py) • **Registry:** [`resources/blender_5_studio_pipelines_registry.json`](../resources/blender_5_studio_pipelines_registry.json) • **CLI `#80`:** `python scripts/lint_package.py blender-25d-studio` (`12` modes) • **Craft MCP `#61`:** `cineflow_blender_25d_and_3d_studio` (`61` tools total — zero schema bloat)

---

## 1. Zero-Conflict Formal Logic Matrix (`B1..B7`)

1. **`B1` — Harmony with `RULE #3` (Ban Crude Primitive 3D Heroes):**
   - **Hard-Banned:** Constructing human/anime characters or commercial hero products from primitive meshes (`primitive_uv_sphere_add`, `primitive_cylinder_add`, `primitive_cone_add`, `primitive_cube_add`, `primitive_monkey_add`).
   - **Authorized Studio Workflows:**
     - **A. `Nano Banana 3 2K` Turnaround (`Front / 3/4 / Back`) + `6` Expressions ➔ RGBA Cutouts ➔ `Blender 5.1+` `2.5D` Multi-Plane & Cutout Armature Rigging**.
     - **B. `3D Isometric Exploded Glass Layer Stack`** for visual breakdowns and explainers.
     - **C. `Grease Pencil v3` (`5.0–5.3`)** 2D layers in 3D space (note: `Frame Duration` was disabled in `5.2.4 / 5.3`; insert explicit blank keyframes).
     - **D. Legitimate 3D / VFX / Commercial Production:** `Link + Library Overrides` assets (`.blend`/`.glb`), Hard-Surface non-destructive modifiers (`Mirror/Solidify/Boolean/Bevel/Subsurf/Weighted Normal`), `Geometry Nodes` (`5.2+` RNA), `3D Gaussian Splats` (`.ply`/`.spz`/USD/glTF), `Mantaflow` physics, Matchmoving VFX (`Shadow Catcher + Holdout + 16-bit DWAA Multi-Layer EXR`), and `Cycles` / `EEVEE` Vulkan look-dev.
2. **`B2` — Color-Science Split (`Standard` vs `AgX` / `ACES 2.0`):**
   - **`2.5D` `SHADELESS` / `EMISSION` Anime & 2D Plates:** Lock `scene.view_settings.view_transform = "Standard"` (`interop_id = "srgb_rec709_display"`).
   - **Physically Lit `3D` `CYCLES` / `PRINCIPLED` & VFX Scenes:** Lock `view_transform = "AgX"` (`AgX - Medium High Contrast` / `AgX HDR`) or `"ACES 2.0"` (supported via `.blender_project` OpenColorIO config in `5.3`).
3. **`B3` — Perspective-Compensated Multi-Plane Frustum Math:**
   - Every Z-plane imported via `bpy.ops.image.import_as_mesh_planes(shader='SHADELESS', use_transparency=True, render_method='BLENDED', align_axis='CAM_AX')` scales by:
     `scale_factor = abs(layer_y - camera_y) / abs(ref_plane_y - camera_y)` so frame `1` (`t = 0`) aligns `1:1` with the 2D reference keyframe.
4. **`B4` — Live Official `Blender Lab MCP 1.0.3` & Blender `5.0–5.3` Removed-API Safety Laws:**
   - **NEVER call `bpy.ops.wm.read_factory_settings()`** — it unloads the MCP add-on mid-session. Clear/rebuild strictly inside dedicated `CineFlow_*` collections via `bpy.data`.
   - Use **`scene.render.engine = "BLENDER_EEVEE"`** (Vulkan default on `5.3`; `BLENDER_EEVEE_NEXT` was retired in `5.0`).
   - On `3D Gaussian Splats` (`.ply`/`.spz` in `5.3`), **NEVER call `bpy.ops.object.transform_apply`** (`Apply Transform` does not update `scale`/`rotation`/`radiance:sh_*` attributes yet).
   - **4 Fatal Blender `4.x ➔ 5.0+` API Traps Caught Automatically by `audit_blender_bpy_script_safety()`:**
     - **Compositor (`B4_BLENDER5_REMOVED_SCENE_NODETREE`):** `scene.node_tree` and `CompositorNodeComposite` were removed in `5.0` (`scene.use_nodes` is deprecated). Use `scene.render.use_compositing = True`, assign a `CompositorNodeTree` to `scene.compositing_node_group`, create a `NodeSocketColor` output via `tree.interface.new_socket(...)`, and route to `NodeGroupOutput`.
     - **File Output (`B4_BLENDER5_REMOVED_FILEOUT_SLOTS`):** `CompositorNodeOutputFile.base_path`, `.file_slots`, and `.layer_slots` were removed in `5.0`. Use `.directory`, `.file_name`, and `.file_output_items.new(socket_type, name)`.
     - **VSE Strips (`B4_BLENDER5_REMOVED_VSE_SEQUENCES`):** `SequenceEditor.sequences` was removed in `5.0`. Use `scene.sequence_editor.strips` and `strips_all`.
     - **Slotted Actions (`B4_BLENDER5_REMOVED_ACTION_FCURVES`):** `Action.fcurves` was removed in `5.0`. Resolve F-Curves via `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot).fcurves` or `action.fcurve_ensure_for_datablock(obj, data_path, index=idx)`.
   - **6 Empirical Blender `5.2 LTS / 5.3` Studio Trap Detectors (`v21.1.0`):**
     - `B2_SHADERTORGB_IN_CYCLES` (`error`): `ShaderNodeShaderToRGB` is exclusive to `BLENDER_EEVEE` and renders black in `CYCLES`.
     - `B4_BLENDER5_REMOVED_ZCOMBINE` (`error`): `CompositorNodeZcombine` was replaced by `Depth Combine` in Blender `5.0+` `CompositorNodeTree`.
     - `B4_MOTION_BLUR_SHUTTER_SECONDS_BUG` (`warning`): `motion_blur_shutter` expects frame-fraction (`0.5` = `180°`), NOT seconds (`1/48 = 0.0208` nearly disables motion blur).
     - `B4_GLARE_ZERO_THRESHOLD_HAZARD` (`warning`): Set `CompositorNodeGlare.threshold = 0.9–1.5` and link the `Image` socket (not `Glare`) to prevent black-screen glow artifacts.
     - `B4_LINEART_LEGACY_THICKNESS_SCALE` (`warning`): `4.5+/5.x` GPv3 `Line Art` uses `Line Radius` (`Line_Radius = Legacy_Thickness / 2000`).
     - `B7_PATH_GUIDING_ON_GPU_NOOP` (`warning`): Cycles `Path Guiding` (`use_guiding = True`) is CPU-only; on GPU rely on `OptiX + Light Tree + OIDN`.
   - **Dual-Version Strategy (`5.2 LTS` vs `5.3`):** Standardize long-term client pipelines on **`Blender 5.2 LTS`** (supported until July `2028`), and use **`Blender 5.3`** for Vulkan default (`+8.9%` fps), EEVEE `Material Lighting`/`Light Accumulation`, `GPv3 Carver`, `VSE Ripple`, Compositor `Effects Stack`, and `Storypencil`. Files saved in `5.0+` cannot open in `<= 4.4` (`4.5 LTS` is the sole backward bridge).
5. **`B5` — 3-Tier Graceful Execution:**
   - `Tier 1: Live Official Blender Lab MCP (Allow Online Access + mcp-1.0.3)` ➔ `Tier 2: Headless CLI (blender -b scene.blend --python script.py)` ➔ `Tier 3: Clean-Room 2.5D Canvas Fallback`.
6. **`B6` — Mandatory Full-Resolution Visual Verification (`RULE #2`):** Inspect full-resolution renders before approval.
7. **`B7` — VFX Matchmoving, 3-Point CGI Realism Gate & `48kHz WAV` Rigged Lip-Sync:**
   - **Matchmoving:** Shoot CFR (`1/100s+` shutter, digital stabilization OFF), convert to PNG/OpenEXR sequences, calibrate `K1..K3` lens distortion, and achieve **`solve_error_px < 0.50px`** (`< 0.30px` cinema grade).
   - **The Golden Rule 3 CGI Giveaways & Double-`AgX` Guard:** Close (1) shadow **Black-Level Lift** match, (2) **Vector Motion Blur (`motion_blur_shutter = 0.5`) + Defocus + Fog Glow (`threshold = 0.9–1.5`) + K1–K3 Re-distort**, and (3) **Camera Sensor Film Grain (`0.03–0.06`)** on the CGI layer before `Alpha Over`. Keep filmed live-action plates in `Raw` and apply `Convert Colorspace (AgX)` strictly to the linear `3D` CGI pass so `AgX` is never applied twice.
   - **Audio & Lip-Sync Harmony (`Zero Audio-Frankenstein`):** Drive rigged `3D / 2.5D / GPv3` character `Shape Keys` / `Pose Library` visemes via `48kHz WAV` (`AUDIO_SYNC`), official Blender Extensions (`Lip Sync` `iocgpoly-lip-sync` `4.4+`, `Face Shape Key Rig` `5.2 LTS+`, `Timeline Audio Visualizer`, `Audio Oven Trigger`), external **`Premik/blender_rhubarb_lipsync_ng`** (`v1.8.1`, tested through `5.2.0 LTS` [5.3 not yet listed in upstream test table], offering language-independent **`phonetic`** recognizer for Arabic & non-English `48kHz WAV`; optional Dialog text file is English-only), or `sound_to_samples` / headless `wave` RMS fallback, enforcing **`>= 2f` lip closure on `M/B/P`** and **`1–2f` visual audio lead** without ever warping `00_Source_Archive/vo_main_raw.wav` or splicing onto live-action human video mouths. Render long Blender shots & `9:16 @ 60fps` seamless loops (`frame 1 == frame 301`, export `1..300`) to PNG/EXR image sequences to eliminate post-render A/V drift.

---

## 2. Six Wire-by-Wire Node-Tree Blueprints (`--mode node_blueprint`)

1. `gn_01_smart_scatter_with_camera_culling` — Geometry Nodes `Poisson Disk` scatter + active camera frustum culling + slope `Z > 0.75` mask + `Instance on Points` (never `Realize Instances`).
2. `gn_02_proximity_motion_graphics_reveal` — Geometry Nodes `Control_Empty` `Geometry Proximity` ➔ `Map Range` ➔ `Float Curve` overshoot ➔ `Scale/Translate Instances`.
3. `shader_01_photoreal_imperfections_and_fast_glass` — `Non-Color` grunge `ColorRamp (0.15..0.42)` + `Bump (0.03)` + `Bevel Shader (0.002m)` + `Light Path (Is Shadow Ray)` noise-free glass + physical `IOR` & `5.3 Dispersion`.
4. `shader_02_anime_npr_53_and_face_normals` — `BLENDER_EEVEE 5.3` `Material Lighting`/`Light Accumulation` + `Diffuse -> Shader to RGB -> ColorRamp Constant (0.35–0.50)` + shadow tint multiply + `Anisotropic` hair sheen + hidden ellipsoid `Data Transfer Custom Normals` (`Face_Normals` group) + `Inverted Hull (0.002–0.005m)` / `GPv3 Line Art (thickness / 2000)` + `Rigify 5°–10°` pre-bend + `Corrective Smooth` + Dual-Framerate `NLA` (`12fps Stepped Frame Step = 2` character over `24fps` camera).
5. `comp_01_vfx_cgi_live_action_integration` — Native `5.0+` `CompositorNodeTree` Golden-Rule 3-Point CGI Realism chain (`Vector Blur` + `Defocus` + `Fog Glow` + `K1..K3` + `Color Balance Lift` + `Shadow Catcher Multiply` + `Film Grain` + `Alpha Over` ➔ `NodeGroupOutput`).
6. `comp_02_chroma_keying_and_despill` — Dual `Keying_Core + Keying_Edge` matte ➔ `Color Spill` ➔ `30px` blurred 3D background `Light Wrap` (`Inverted Matte`, `0.1–0.2` Screen/Add) ➔ `Alpha Over`.

### Studio Modeling, Cycles MNEE Caustics & Physics Anti-Explosion Recipes (`studio_modeling_physics_and_caustics_rules`)
- **Hard-Surface Non-Destructive Stack:** `Ctrl+A Scale` (`64`-segment cylinders) ➔ `Mirror` ➔ `Boolean (EXACT)` ➔ `Array/Solidify` ➔ `Bevel (0.002–0.01m, 2–3 segs, 30°, Clamp Overlap)` ➔ `Weighted Normal (Face Area + Keep Sharp)` always at bottom + `Smooth by Angle` + `5.3 LoopTools/Quad-Sphere`.
- **Sculpt Hierarchy:** Separate Blocking ➔ `Voxel Remesh (<= 1.5× steps; avoid Dyntopo on riggable meshes)` ➔ Quad Retopology ➔ `Multiresolution (1M–40M)` + Bake.
- **Cycles `MNEE` Caustics (4 Switches):** Enable Caustics on Light, Refractive Mesh, Receiving Surface, and `Shade Smooth`; set `Transmission = 16`, isolate highlights with `Light Linking`, use `5.2 Thin Wall` for single-sheet glass and `5.3 Dispersion` for crystal.
- **Physics Anti-Explosion Trio:** `Mantaflow` (`emitter > 1 voxel`, `64–128 -> 256–512`, `Adaptive Domain`, `Modular OpenVDB`); `Cloth` (`5×–10×` scale during sim ➔ bake `Alembic .abc` ➔ rescale `1.0×`); `Cell Fracture` (`Convex Hull`, `margin = 0.0002m`, activate `Dynamic` `1f` pre-impact).

---

## 3. All 12 CLI `#80` & Craft MCP `#61` Modes

```bash
# 2.5D Multi-Plane, Cutout Armature, Turnaround & Exploded Stack
python scripts/lint_package.py blender-25d-studio --mode turnaround_plan --aspect-ratio 9:16
python scripts/lint_package.py blender-25d-studio --mode 25d_rig --aspect-ratio 9:16 --duration 5 --out-py out/scene_25d.py
python scripts/lint_package.py blender-25d-studio --mode exploded_stack --aspect-ratio 9:16 --out-py out/exploded_stack.py

# Executable Blender 5.1+/5.3+ Commercial, VFX, Audio, Hygiene, MCP JSON & Node Blueprints (v21.1.0)
python scripts/lint_package.py blender-25d-studio --mode batch_product --aspect-ratio 9:16 --out-py out/batch_sku.py
python scripts/lint_package.py blender-25d-studio --mode vfx_exr_compositor --solve-error-px 0.25 --out-py out/vfx_exr_5x.py
python scripts/lint_package.py blender-25d-studio --mode audio_reactive_sync --fps 30 --out-py out/audio_sync_5x.py
python scripts/lint_package.py blender-25d-studio --mode turntable_85mm_studio --focal-mm 85 --aspect-ratio 9:16 --out-py out/turntable.py
python scripts/lint_package.py blender-25d-studio --mode studio_hygiene --out-py out/hygiene_5x.py
python scripts/lint_package.py blender-25d-studio --mode mcp_scene_spec --out-py out/mcp_scene.py
python scripts/lint_package.py blender-25d-studio --mode node_blueprint --blueprint-id comp_01_vfx_cgi_live_action_integration
python scripts/lint_package.py blender-25d-studio --mode route_6pillar --brief "VFX Shadow Catcher Multi-Layer EXR and 3D Gaussian Splat .spz"
python scripts/lint_package.py blender-25d-studio --mode safety_audit --script-file out/vfx_exr_5x.py --solve-error-px 0.25
```
