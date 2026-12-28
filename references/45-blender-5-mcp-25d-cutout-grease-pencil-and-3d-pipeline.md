# Reference #45 — Blender `5.1+/5.3+` & Official `Blender Lab MCP` Studio (`2.5D Multi-Plane / Cutout Armatures`, `3D Exploded Layer Stack`, `Grease Pencil v3`, `Geometry Nodes / Gaussian Splats`, `AgX` vs `Standard`)

> **Version:** `CineFlow AI Studio v20.1.0` • **Engine:** [`scripts/blender_25d_and_3d_studio_engine.py`](../scripts/blender_25d_and_3d_studio_engine.py) • **Registry:** [`resources/blender_5_studio_pipelines_registry.json`](../resources/blender_5_studio_pipelines_registry.json) • **CLI `#80`:** `python scripts/lint_package.py blender-25d-studio` • **Craft MCP `#61`:** `cineflow_blender_25d_and_3d_studio`

---

## 1. Zero-Conflict Formal Logic Matrix (`B1..B6`)

1. **`B1` — Harmony with `RULE #3` (Ban Primitive 3D Humanoids):**
   - **Hard-Banned:** Assembling human or anime characters from crude primitive 3D meshes (`primitive_uv_sphere_add`, `primitive_cylinder_add`, `primitive_cone_add`, `primitive_cube_add`).
   - **Authorized Studio Workflows:**
     - **A. `Nano Banana 3 2K` Turnaround (`Front / 3/4 / Back`) + `6` Expressions ➔ RGBA Layer/Limb Isolation (`PhotoCraft` / `SAM2` / `BiRefNet`) ➔ `Blender 5.1+` `2.5D` Multi-Plane & Cutout Armature Rigging** (zero video-generation credit burn, `100%` character identity lock across episodes).
     - **B. `3D Isometric Exploded Glass Layer Stack`**: Programmatic floating translucent Z-cards with glowing rim frames and dark blueprint grids for visual breakdowns and explainers.
     - **C. `Grease Pencil v3` (`5.0–5.3`)**: 2D hand-drawn layers in 3D camera space with Layer Tree, Armature deform modifiers, Motion Blur (`5.0+`), Fill holes (`5.1+`), and Carver boolean tool (`5.3`). Note: `Frame Duration` was disabled in `5.2.4 / 5.3`.
     - **D. Legitimate 3D Production**: Real `.glb`/`.fbx`/sculpted rigs (`Rigify`), Hard-Surface product modeling, `Geometry Nodes`, `3D Gaussian Splatting` (`.ply`/`.spz`), `Mantaflow` physics, `Motion Tracking`, and Node `Compositor`.
2. **`B2` — Color-Science Split (`Standard` vs `AgX` / `ACES 2.0`):**
   - **`2.5D` `SHADELESS` / `EMISSION` Anime & 2D Plates:** Lock `scene.view_settings.view_transform = "Standard"` so 2D illustrations preserve exact `1:1` chroma and white highlights without `AgX` highlight desaturation.
   - **Physically Lit `3D` `CYCLES` / `PRINCIPLED` Scenes:** Lock `view_transform = "AgX"` (`16.5` stops) or `"ACES 2.0"` (neutral mid-tone contrast for Resolve cinema handoff), with Blender `5.3` `Image.colorspace_settings.interop_id` (`srgb_rec709_display` / `data`).
3. **`B3` — Perspective-Compensated Multi-Plane Frustum Math:**
   - Every Z-plane imported via `bpy.ops.image.import_as_mesh_planes(shader='SHADELESS', use_transparency=True, render_method='BLENDED', align_axis='CAM_AX')` is scaled by:
     `scale_factor = abs(layer_y - camera_y) / abs(ref_plane_y - camera_y)`
   - At frame `1` (`t = 0`), every depth plane aligns **`1:1`** with the original 2D keyframe; when the 3D camera executes a dolly push-in or lateral arc, true depth parallax emerges automatically (`parallax_velocity = 1 / scale_factor`).
4. **`B4` — Live Official `Blender Lab MCP 1.0.3` Safety Laws (`5.1+/5.3+`):**
   - **NEVER call `bpy.ops.wm.read_factory_settings()`** — it unloads the MCP add-on mid-session. Clear/rebuild strictly inside dedicated `CineFlow_*` collections via `bpy.data`.
   - Use **`scene.render.engine = "BLENDER_EEVEE"`** (Vulkan default on `5.3`; `BLENDER_EEVEE_NEXT` was retired in `5.0`).
   - On `Geometry Nodes` (`5.2+`), address inputs via RNA (`modifier.properties.inputs.<id>.value`).
   - On `3D Gaussian Splats` (`.ply`/`.spz` in `5.3`), **NEVER call `bpy.ops.object.transform_apply`** (does not update `scale`/`rotation`/`SH` attributes yet).
   - Visually inspect rendered frames at full resolution (`RULE #2`) before approving.
5. **`B5` — 3-Tier Graceful Execution & Workstation Doctor:**
   - `Tier 1: Live Official Blender Lab MCP (Blender 5.1+ with Edit > Preferences > System > Network > Allow Online Access + mcp-1.0.3.zip)` ➔ `Tier 2: Headless CLI (blender -b -P script.py)` ➔ `Tier 3: Clean-Room 2.5D Canvas Fallback`.

---

## 2. Quick CLI & Craft MCP Invocation

```bash
# 1. Compile Turnaround + 6-Expression NB3 2K Plan
python scripts/lint_package.py blender-25d-studio --mode turnaround_plan --aspect-ratio 9:16

# 2. Generate Perspective-Compensated 2.5D Multi-Plane + Cutout Armature bpy Script
python scripts/lint_package.py blender-25d-studio --mode 25d_rig --aspect-ratio 9:16 --duration 5 --out-py out/scene_25d.py

# 3. Generate 3D Isometric Exploded Glass Layer Stack bpy Script
python scripts/lint_package.py blender-25d-studio --mode exploded_stack --aspect-ratio 9:16 --out-py out/exploded_stack.py

# 4. Route Any 3D/2.5D Brief Across All 6 Blender 5.3 Pillars
python scripts/lint_package.py blender-25d-studio --mode route_6pillar --brief "Import Gaussian Splat .spz and track camera for 3D product VFX"
```
