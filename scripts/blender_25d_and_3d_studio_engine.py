#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v20.1.0 — Official Blender 5.1+/5.3+ & Blender Lab MCP Studio Engine.

Pure-stdlib Python 3.9+ compiler and safety auditor enforcing Zero-Conflict Guardrails B1..B6:
- B1: Bans crude primitive 3D humanoid meshes while authorizing NB3 Turnaround+Expression 2.5D
      multi-plane parallax & cutout puppet armatures, 3D Exploded Layer Stacks, Grease Pencil v3,
      and legitimate 3D production (Geometry Nodes, Gaussian Splats .ply/.spz, Cycles, Motion Tracking).
- B2: Separates Standard view_transform (2.5D/NPR SHADELESS artwork) from AgX / ACES 2.0 (lit 3D).
- B3: Computes exact perspective-compensated plane scaling `scale_i = abs(y_i - cam_y) / abs(ref_y - cam_y)`.
- B4: Enforces live Blender Lab MCP safety (forbids `read_factory_settings()`, uses `BLENDER_EEVEE` 5.x,
      guards against `transform_apply` on 5.3 Gaussian Splats, documents Geometry Nodes 5.2+ RNA API).
- B5: Graceful 3-tier execution (`live_official_blender_lab_mcp` -> `headless_blender_cli_batch` ->
      `clean_room_canvas_25d_fallback`).
"""

from __future__ import annotations

import io
import json
import math
import re
import tokenize
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ENGINE_VERSION: str = "20.1.0"

_REGISTRY_PATH = (
    Path(__file__).resolve().parent.parent
    / "resources"
    / "blender_5_studio_pipelines_registry.json"
)


def load_blender_studio_registry() -> Dict[str, Any]:
    """Load the clean-room v20.1.0 Blender 5.1+/5.3+ studio pipelines registry."""
    if _REGISTRY_PATH.is_file():
        return json.loads(_REGISTRY_PATH.read_text(encoding="utf-8"))
    return {
        "engine_version": ENGINE_VERSION,
        "min_blender_version": "5.1.0",
        "recommended_blender_version": "5.3.0",
        "guardrails_b1_b6": {},
        "six_pillars": {},
        "turnaround_sheet_spec": {
            "angles": ["front_orthographic", "three_quarter_hero", "back_orthographic"],
            "expressions": ["joy", "surprise", "anger", "thinking", "laugh", "neutral"],
            "cutout_limb_slots": [],
        },
        "multiplane_default_layers": [],
    }


def _resolve_aspect_dims(aspect_ratio: str) -> Tuple[int, int]:
    ratio = str(aspect_ratio or "9:16").strip()
    if ratio == "16:9":
        return 1920, 1080
    if ratio == "1:1":
        return 1080, 1080
    if ratio == "4:5":
        return 1080, 1350
    return 1080, 1920


def _code_only_without_comments(source: str) -> str:
    """Return Python source with `#` comments and standalone docstring literals removed."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError):
        return "\n".join(line.split("#", 1)[0] for line in source.splitlines())
    out_parts: List[str] = []
    prev_tok_type = tokenize.INDENT
    for tok_type, tok_str, _, _, _ in tokens:
        if tok_type == tokenize.COMMENT:
            continue
        if tok_type == tokenize.STRING and prev_tok_type in (
            tokenize.INDENT,
            tokenize.NEWLINE,
            tokenize.NL,
            tokenize.ENCODING,
        ):
            continue
        out_parts.append(tok_str)
        if tok_type not in (tokenize.NL, tokenize.NEWLINE):
            prev_tok_type = tok_type
    return " ".join(out_parts)


def audit_blender_bpy_script_safety(
    bpy_code: str,
    *,
    mode: str = "npr_25d",
) -> Dict[str, Any]:
    """Deterministically audit a Blender `bpy` script against Zero-Conflict Guardrails B1..B4."""
    text = str(bpy_code or "")
    code_only = _code_only_without_comments(text)
    low_code = code_only.lower()
    low_all = text.lower()
    violations: List[Dict[str, str]] = []
    warnings: List[str] = []

    if "read_factory_settings" in low_code:
        violations.append({
            "code": "B4_MCP_UNLOAD_HAZARD",
            "severity": "critical",
            "message": "Never call bpy.ops.wm.read_factory_settings() in live MCP sessions; it unloads the MCP add-on.",
        })

    humanoid_context = any(
        tok in low_all
        for tok in ("character", "human", "humanoid", "anime", "person", "herochar", "actor", "head", "body")
    )
    banned_prims = (
        "primitive_uv_sphere_add",
        "primitive_cylinder_add",
        "primitive_cone_add",
        "primitive_ico_sphere_add",
    )
    if humanoid_context and any(op in low_code for op in banned_prims):
        violations.append({
            "code": "B1_PRIMITIVE_HUMANOID_BAN",
            "severity": "critical",
            "message": "RULE #3 / B1 bans constructing human or anime characters from primitive spheres/cylinders/cones; use NB3 2K Turnaround + 2.5D cutout planes or real sculpted/.glb assets.",
        })

    if "blender_eevee_next" in low_code and "blender_eevee\"" not in low_code and "'blender_eevee'" not in low_code:
        violations.append({
            "code": "B4_DEPRECATED_EEVEE_ID",
            "severity": "error",
            "message": "Blender 5.0+ renamed BLENDER_EEVEE_NEXT back to BLENDER_EEVEE; guard with 5.x BLENDER_EEVEE first.",
        })

    if mode == "npr_25d":
        has_agx = bool(re.search(r"view_transform\s*=\s*['\"]AgX['\"]", code_only))
        if has_agx:
            violations.append({
                "code": "B2_NPR_COLOR_WASHOUT",
                "severity": "error",
                "message": "B2 Color Science: Use view_transform='Standard' for 2.5D SHADELESS/EMISSION artwork so highlights are not desaturated by AgX.",
            })

    splat_context = any(tok in low_all for tok in ("gaussian", ".spz", "import_spz", "3d gaussian splats", "splat"))
    if splat_context and "transform_apply" in low_code:
        violations.append({
            "code": "B4_SPLAT_APPLY_TRANSFORM_BUG",
            "severity": "error",
            "message": "Blender 5.3 caveat: Do NOT call transform_apply on 3D Gaussian Splats (.ply/.spz); it does not yet update scale/rotation/SH attributes.",
        })

    if "frame_duration" in low_code and "grease" in low_all:
        warnings.append("Blender 5.2.4+/5.3 disabled Grease Pencil Frame Duration; insert explicit blank keyframes instead.")

    return {
        "engine_version": ENGINE_VERSION,
        "mode": mode,
        "passed": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
        "warnings": warnings,
    }


def compile_turnaround_and_expression_sheet_plan(
    character_handles: Optional[List[str]] = None,
    *,
    art_style: str = "japanese_anime_cel",
    environment_brief: str = "Sunlit stone heritage pathway beside a flowing water channel and date palms",
    aspect_ratio: str = "9:16",
) -> Dict[str, Any]:
    """Compile a generic NB3 2K Turnaround + 6-Expression Sheet & RGBA Cutout Isolation blueprint."""
    reg = load_blender_studio_registry()
    handles = list(character_handles) if character_handles else ["@HeroChar_A", "@HeroChar_B"]
    spec = reg.get("turnaround_sheet_spec") or {}
    angles = list(spec.get("angles") or ["front_orthographic", "three_quarter_hero", "back_orthographic"])
    expressions = list(spec.get("expressions") or ["joy", "surprise", "anger", "thinking", "laugh", "neutral"])
    limbs = list(spec.get("cutout_limb_slots") or [])
    default_layers = list(reg.get("multiplane_default_layers") or [])

    character_sheets: List[Dict[str, Any]] = []
    for handle in handles:
        clean_handle = str(handle).strip() or "@HeroChar"
        character_sheets.append({
            "handle": clean_handle,
            "turnaround_prompt_nb3_2k": (
                f"Clean hand-painted {art_style} character turnaround reference sheet for {clean_handle}, "
                "three full-body orthographic views side by side (front view, three-quarter view, back view), "
                "consistent proportions, flat even studio lighting, clean crisp lineart, neutral solid matte background "
                "ready for alpha cutout isolation, borderless artwork with no embedded labels."
            ),
            "expression_grid_prompt_nb3_2k": (
                f"Six facial expression close-up portraits of {clean_handle} in matching {art_style} style: "
                f"{', '.join(expressions)}; identical wardrobe collar, hair silhouette, and lighting on neutral backdrop."
            ),
            "angles": angles,
            "expressions": expressions,
            "cutout_limb_slots": limbs,
            "isolation_pipeline": "PhotoCraft RGBA cutout / EffectCraft SAM2 / BiRefNet alpha export",
        })

    env_plate_prompt = (
        f"Hand-painted {art_style} layered environment keyframe ({aspect_ratio}): {environment_brief}. "
        "Clear visual depth separation between far sky, distant mountains, midground stone walls/pathway, "
        "and foreground framing foliage, soft warm golden sunlight, clean illustrated brushwork."
    )

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "art_style": art_style,
        "aspect_ratio": aspect_ratio,
        "color_science_target": "Standard (NPR 2.5D SHADELESS)",
        "character_sheets": character_sheets,
        "environment_plate_prompt_nb3_2k": env_plate_prompt,
        "recommended_z_layers": default_layers,
        "next_stage": "Import isolated RGBA PNGs into Blender 5.1+/5.3+ via compile_blender_25d_multiplane_and_cutout_rig_py().",
    }


def compute_perspective_compensated_planes(
    layers: Optional[List[Dict[str, Any]]] = None,
    *,
    camera_y: float = -6.0,
    ref_plane_y: float = 0.0,
    focal_mm: float = 35.0,
    sensor_width_mm: float = 36.0,
    aspect_ratio: str = "9:16",
) -> Dict[str, Any]:
    """Compute frustum-locked scale factors so multi-plane Z-layers match the 2D artwork 1:1 at t=0."""
    reg = load_blender_studio_registry()
    raw_layers = list(layers) if layers else list(reg.get("multiplane_default_layers") or [])
    width_px, height_px = _resolve_aspect_dims(aspect_ratio)
    d_ref = abs(float(ref_plane_y) - float(camera_y))
    if d_ref <= 1e-4:
        raise ValueError("ref_plane_y must differ from camera_y.")

    # Blender vertical vs horizontal sensor fit (AUTO uses larger dimension)
    aspect_w_over_h = float(width_px) / float(height_px)
    if aspect_w_over_h >= 1.0:
        hfov_half_tan = (sensor_width_mm / 2.0) / focal_mm
        vfov_half_tan = hfov_half_tan / aspect_w_over_h
    else:
        vfov_half_tan = (sensor_width_mm / 2.0) / focal_mm
        hfov_half_tan = vfov_half_tan * aspect_w_over_h

    computed: List[Dict[str, Any]] = []
    for idx, layer in enumerate(raw_layers):
        ly = float(layer.get("y_depth", 0.0))
        dist = abs(ly - float(camera_y))
        if dist <= 0.15:
            raise ValueError(f"Layer '{layer.get('id', idx)}' is too close to or behind camera_y={camera_y}.")
        scale_factor = dist / d_ref
        frustum_w = 2.0 * dist * hfov_half_tan
        frustum_h = 2.0 * dist * vfov_half_tan
        parallax_velocity = round(1.0 / scale_factor, 4)
        computed.append({
            "id": str(layer.get("id", f"layer_{idx:02d}")),
            "label": str(layer.get("label", f"Layer {idx + 1}")),
            "image_path": str(layer.get("image_path") or ""),
            "y_depth": round(ly, 4),
            "distance_from_camera": round(dist, 4),
            "scale_factor": round(scale_factor, 6),
            "frustum_width_m": round(frustum_w, 4),
            "frustum_height_m": round(frustum_h, 4),
            "parallax_velocity_ratio": parallax_velocity,
            "tint_rgb": list(layer.get("tint_rgb") or [0.85, 0.85, 0.85]),
        })

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "camera_y": camera_y,
        "ref_plane_y": ref_plane_y,
        "focal_mm": focal_mm,
        "aspect_ratio": aspect_ratio,
        "resolution": [width_px, height_px],
        "planes": computed,
    }


def compile_blender_25d_multiplane_and_cutout_rig_py(
    title: str = "CineFlow_25D_Scene",
    *,
    layers: Optional[List[Dict[str, Any]]] = None,
    characters: Optional[List[Dict[str, Any]]] = None,
    duration_s: float = 5.0,
    fps: int = 30,
    aspect_ratio: str = "9:16",
    output_render_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a live-MCP & headless-CLI safe Blender 5.1+/5.3+ 2.5D multi-plane & cutout armature script."""
    plane_plan = compute_perspective_compensated_planes(layers, aspect_ratio=aspect_ratio)
    width_px, height_px = plane_plan["resolution"]
    total_frames = max(12, int(round(max(1.0, float(duration_s)) * max(12, int(fps)))))
    chars = list(characters) if characters else [
        {"handle": "HeroChar_A", "x_offset": -0.45, "y_depth": 0.0, "scale": 1.0},
        {"handle": "HeroChar_B", "x_offset": 0.52, "y_depth": 0.08, "scale": 0.86},
    ]
    collection_name = "CineFlow_25D_Studio"
    planes_json = json.dumps(plane_plan["planes"], ensure_ascii=False)
    chars_json = json.dumps(chars, ensure_ascii=False)
    out_path_literal = json.dumps(str(output_render_path or ""), ensure_ascii=False)

    bpy_code = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v{ENGINE_VERSION} — Blender 5.1+/5.3+ 2.5D Multi-Plane & Cutout Armature Rig.
Scene: {title!r} ({width_px}x{height_px} @ {fps}fps, {total_frames} frames)
Guardrails: B1 (no primitive 3D humanoids), B2 (Standard NPR transform), B3 (frustum scale lock),
            B4 (non-destructive live MCP collection cleanup, uses BLENDER_EEVEE 5.x).
"""

import math
import os
import bpy  # type: ignore

COLLECTION_NAME = {collection_name!r}
PLANES_SPEC = {planes_json}
CHARACTERS_SPEC = {chars_json}
WIDTH_PX = {width_px}
HEIGHT_PX = {height_px}
FPS = {fps}
TOTAL_FRAMES = {total_frames}
OUTPUT_RENDER_PATH = {out_path_literal}

scene = bpy.context.scene

# Non-destructive cleanup strictly inside our dedicated collection (B4: never reset factory settings)
if COLLECTION_NAME in bpy.data.collections:
    old_col = bpy.data.collections[COLLECTION_NAME]
    for obj in list(old_col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(old_col)

col = bpy.data.collections.new(COLLECTION_NAME)
scene.collection.children.link(col)

# Configure Blender 5.x EEVEE Vulkan + NPR Standard color management (B2/B4)
available_engines = {{item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}}
if "BLENDER_EEVEE" in available_engines:
    scene.render.engine = "BLENDER_EEVEE"
else:
    scene.render.engine = "CYCLES"

scene.render.resolution_x = WIDTH_PX
scene.render.resolution_y = HEIGHT_PX
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

def _make_shadeless_material(mat_name, rgba_or_rgb, img_path=""):
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_n = nt.nodes.new("ShaderNodeMixShader")
    trans_n = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit_n = nt.nodes.new("ShaderNodeEmission")
    emit_n.inputs["Strength"].default_value = 1.0
    nt.links.new(trans_n.outputs["BSDF"], mix_n.inputs[1])
    nt.links.new(emit_n.outputs["Emission"], mix_n.inputs[2])
    nt.links.new(mix_n.outputs["Shader"], out_n.inputs["Surface"])
    if img_path and os.path.isfile(img_path):
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(img_path, check_existing=True)
        if hasattr(img.colorspace_settings, "interop_id"):
            try:
                img.colorspace_settings.interop_id = "srgb_rec709_display"
            except Exception:
                pass
        tex_n.image = img
        nt.links.new(tex_n.outputs["Color"], emit_n.inputs["Color"])
        nt.links.new(tex_n.outputs["Alpha"], mix_n.inputs["Fac"])
    else:
        r, g, b = rgba_or_rgb[0], rgba_or_rgb[1], rgba_or_rgb[2]
        emit_n.inputs["Color"].default_value = (r, g, b, 1.0)
        mix_n.inputs["Fac"].default_value = 0.88
    return mat

def _create_vertical_plane(name, width_m, height_m, loc_xyz, mat):
    hw, hh = width_m * 0.5, height_m * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    verts = [(-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh)]
    faces = [(0, 1, 2, 3)]
    mesh.from_pydata(verts, [], faces)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop_idx, uv in enumerate(uvs):
        uv_layer.data[loop_idx].uv = uv
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc_xyz
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

# 1. Perspective-Compensated Multi-Plane Environment Layers (B3)
created_planes = []
for p_spec in PLANES_SPEC:
    img_path = p_spec.get("image_path") or ""
    mat = _make_shadeless_material(f"CF_Mat_{{p_spec['id']}}", p_spec.get("tint_rgb", [0.8, 0.8, 0.8]), img_path)
    plane_obj = _create_vertical_plane(
        f"CF_Plane_{{p_spec['id']}}",
        float(p_spec["frustum_width_m"]),
        float(p_spec["frustum_height_m"]),
        (0.0, float(p_spec["y_depth"]), 0.0),
        mat,
    )
    if p_spec["id"] == "foliage_fg":
        # Gentle breeze sway on foreground palms
        for fr in (1, TOTAL_FRAMES // 2, TOTAL_FRAMES):
            angle = 0.035 if fr == TOTAL_FRAMES // 2 else -0.02
            plane_obj.rotation_euler = (0.0, angle, 0.0)
            plane_obj.keyframe_insert(data_path="rotation_euler", frame=fr)
    created_planes.append(plane_obj.name)

# 2. 2.5D Cutout Puppet Armatures (Articulated Bones for Isolated 2D Limbs)
created_rigs = []
for idx, ch in enumerate(CHARACTERS_SPEC):
    handle = str(ch.get("handle", f"HeroChar_{{idx}}")).replace("@", "")
    arm_data = bpy.data.armatures.new(f"CF_Arm_{{handle}}")
    arm_obj = bpy.data.objects.new(f"CF_Rig_{{handle}}", arm_data)
    arm_obj.location = (float(ch.get("x_offset", 0.0)), float(ch.get("y_depth", 0.0)), -1.1)
    s_val = float(ch.get("scale", 1.0))
    arm_obj.scale = (s_val, s_val, s_val)
    col.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    b_root = eb.new("root"); b_root.head = (0.0, 0.0, 0.0); b_root.tail = (0.0, 0.0, 0.25)
    b_torso = eb.new("torso"); b_torso.head = (0.0, 0.0, 0.45); b_torso.tail = (0.0, 0.0, 1.25); b_torso.parent = b_root
    b_head = eb.new("head"); b_head.head = (0.0, -0.02, 1.28); b_head.tail = (0.0, -0.02, 1.68); b_head.parent = b_torso
    b_arm_l = eb.new("arm_L"); b_arm_l.head = (-0.28, -0.01, 1.18); b_arm_l.tail = (-0.36, -0.01, 0.62); b_arm_l.parent = b_torso
    b_arm_r = eb.new("arm_R"); b_arm_r.head = (0.28, 0.01, 1.18); b_arm_r.tail = (0.36, 0.01, 0.62); b_arm_r.parent = b_torso
    b_leg_l = eb.new("leg_L"); b_leg_l.head = (-0.12, 0.02, 0.45); b_leg_l.tail = (-0.14, 0.02, 0.0); b_leg_l.parent = b_root
    b_leg_r = eb.new("leg_R"); b_leg_r.head = (0.12, 0.02, 0.45); b_leg_r.tail = (0.14, 0.02, 0.0); b_leg_r.parent = b_root
    bpy.ops.object.mode_set(mode="POSE")

    for step in range(0, 7):
        fr = 1 + int(round((TOTAL_FRAMES - 1) * (step / 6.0)))
        phase = step * math.pi * 0.5 + idx * 0.65
        pb_torso = arm_obj.pose.bones["torso"]
        pb_torso.rotation_mode = "XYZ"
        pb_torso.location = (0.0, 0.0, 0.03 * math.sin(phase * 2.0))
        pb_torso.rotation_euler = (0.0, 0.025 * math.sin(phase), 0.0)
        pb_torso.keyframe_insert(data_path="location", frame=fr)
        pb_torso.keyframe_insert(data_path="rotation_euler", frame=fr)

        pb_head = arm_obj.pose.bones["head"]
        pb_head.rotation_mode = "XYZ"
        pb_head.rotation_euler = (0.0, -0.04 * math.sin(phase), 0.0)
        pb_head.keyframe_insert(data_path="rotation_euler", frame=fr)

        for bname, sign in (("arm_L", 1.0), ("arm_R", -1.0)):
            pba = arm_obj.pose.bones[bname]
            pba.rotation_mode = "XYZ"
            pba.rotation_euler = (0.0, sign * 0.14 * math.sin(phase), 0.0)
            pba.keyframe_insert(data_path="rotation_euler", frame=fr)
    bpy.ops.object.mode_set(mode="OBJECT")
    created_rigs.append(arm_obj.name)

# 3. 3D Parallax Camera Dolly (t=0 matches 2D reference framing 1:1)
cam_data = bpy.data.cameras.new("CF_25D_Camera")
cam_data.lens = 35.0
cam_obj = bpy.data.objects.new("CF_25D_Camera", cam_data)
col.objects.link(cam_obj)
scene.camera = cam_obj
cam_obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
cam_obj.location = (0.0, -6.0, 0.0)
cam_obj.keyframe_insert(data_path="location", frame=1)
cam_obj.location = (0.18, -4.75, 0.08)
cam_obj.keyframe_insert(data_path="location", frame=TOTAL_FRAMES)

if OUTPUT_RENDER_PATH:
    scene.frame_set(max(1, TOTAL_FRAMES // 2))
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = OUTPUT_RENDER_PATH
    bpy.ops.render.render(write_still=True)

result = {{
    "status": "ok",
    "collection": COLLECTION_NAME,
    "engine": scene.render.engine,
    "view_transform": scene.view_settings.view_transform,
    "planes": created_planes,
    "rigs": created_rigs,
    "frames": TOTAL_FRAMES,
}}
'''
    audit = audit_blender_bpy_script_safety(bpy_code, mode="npr_25d")
    return {
        "engine_version": ENGINE_VERSION,
        "valid": bool(audit["passed"]),
        "title": title,
        "resolution": [width_px, height_px],
        "fps": fps,
        "total_frames": total_frames,
        "plane_plan": plane_plan,
        "safety_audit": audit,
        "bpy_script": bpy_code,
    }


def compile_exploded_3d_layer_stack_py(
    title: str = "CineFlow_Exploded_Stack",
    *,
    layer_labels: Optional[List[str]] = None,
    duration_s: float = 4.0,
    fps: int = 30,
    aspect_ratio: str = "9:16",
    output_render_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a standalone Blender 5.1+/5.3+ 3D Isometric Exploded Glass Layer Stack bpy script."""
    width_px, height_px = _resolve_aspect_dims(aspect_ratio)
    total_frames = max(12, int(round(max(1.0, float(duration_s)) * max(12, int(fps)))))
    labels = list(layer_labels) if layer_labels else [
        "01_Sky_Atmosphere",
        "02_Mountains_Horizon",
        "03_Architecture_Path",
        "04_HeroChar_A_Rig",
        "05_HeroChar_B_Rig",
        "06_Foreground_Foliage",
    ]
    collection_name = "CineFlow_Exploded_Stack"
    labels_json = json.dumps(labels, ensure_ascii=False)
    out_path_literal = json.dumps(str(output_render_path or ""), ensure_ascii=False)

    bpy_code = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CineFlow AI Studio v{ENGINE_VERSION} — Blender 5.1+/5.3+ 3D Isometric Exploded Glass Layer Stack.
Scene: {title!r} ({width_px}x{height_px} @ {fps}fps, {total_frames} frames)
"""

import math
import bpy  # type: ignore

COLLECTION_NAME = {collection_name!r}
LAYER_LABELS = {labels_json}
WIDTH_PX = {width_px}
HEIGHT_PX = {height_px}
FPS = {fps}
TOTAL_FRAMES = {total_frames}
OUTPUT_RENDER_PATH = {out_path_literal}

scene = bpy.context.scene

# Non-destructive collection setup (B4: preserves active MCP add-on session)
if COLLECTION_NAME in bpy.data.collections:
    old_col = bpy.data.collections[COLLECTION_NAME]
    for obj in list(old_col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(old_col)

# Hide default starter Cube during render without destroying user scene objects
if "Cube" in bpy.data.objects:
    bpy.data.objects["Cube"].hide_render = True
    bpy.data.objects["Cube"].hide_viewport = True

col = bpy.data.collections.new(COLLECTION_NAME)
scene.collection.children.link(col)

available_engines = {{item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}}
scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in available_engines else "CYCLES"
scene.render.resolution_x = WIDTH_PX
scene.render.resolution_y = HEIGHT_PX
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

# Deep Blueprint Teal World Background
world = scene.world or bpy.data.worlds.new("CF_Exploded_World")
scene.world = world
world.use_nodes = True
bg_node = world.node_tree.nodes.get("Background")
if bg_node:
    bg_node.inputs[0].default_value = (0.018, 0.055, 0.085, 1.0)
    bg_node.inputs[1].default_value = 1.0

PALETTE = [
    (0.95, 0.64, 0.24),
    (0.76, 0.56, 0.36),
    (0.84, 0.68, 0.45),
    (0.94, 0.94, 0.96),
    (0.24, 0.78, 0.72),
    (0.22, 0.62, 0.36),
]

def _make_glass_card_mat(mat_name, rgb):
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_n = nt.nodes.new("ShaderNodeMixShader")
    trans_n = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit_n = nt.nodes.new("ShaderNodeEmission")
    emit_n.inputs["Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    emit_n.inputs["Strength"].default_value = 1.15
    mix_n.inputs["Fac"].default_value = 0.42
    nt.links.new(trans_n.outputs["BSDF"], mix_n.inputs[1])
    nt.links.new(emit_n.outputs["Emission"], mix_n.inputs[2])
    nt.links.new(mix_n.outputs["Shader"], out_n.inputs["Surface"])
    return mat

def _make_rim_mat(mat_name, rgb):
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    emit_n = nt.nodes.new("ShaderNodeEmission")
    emit_n.inputs["Color"].default_value = (min(1.0, rgb[0] + 0.2), min(1.0, rgb[1] + 0.2), min(1.0, rgb[2] + 0.2), 1.0)
    emit_n.inputs["Strength"].default_value = 2.4
    nt.links.new(emit_n.outputs["Emission"], out_n.inputs["Surface"])
    return mat

def _build_framed_card(name, w_m, h_m, rgb):
    hw, hh = w_m * 0.5, h_m * 0.5
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata([(-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh)], [], [(0, 1, 2, 3)])
    mesh.update()
    card = bpy.data.objects.new(name, mesh)
    card.data.materials.append(_make_glass_card_mat(name + "_GlassMat", rgb))
    col.objects.link(card)

    # Luminous border wireframe rim (4 thin strips)
    t = 0.032
    rim_mesh = bpy.data.meshes.new(name + "_RimMesh")
    r_verts = [
        (-hw - t, -0.005, -hh - t), (hw + t, -0.005, -hh - t), (hw + t, -0.005, -hh), (-hw - t, -0.005, -hh),
        (-hw - t, -0.005, hh), (hw + t, -0.005, hh), (hw + t, -0.005, hh + t), (-hw - t, -0.005, hh + t),
        (-hw - t, -0.005, -hh), (-hw, -0.005, -hh), (-hw, -0.005, hh), (-hw - t, -0.005, hh),
        (hw, -0.005, -hh), (hw + t, -0.005, -hh), (hw + t, -0.005, hh), (hw, -0.005, hh),
    ]
    r_faces = [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11), (12, 13, 14, 15)]
    rim_mesh.from_pydata(r_verts, [], r_faces)
    rim_mesh.update()
    rim_obj = bpy.data.objects.new(name + "_Rim", rim_mesh)
    rim_obj.data.materials.append(_make_rim_mat(name + "_RimMat", rgb))
    rim_obj.parent = card
    col.objects.link(rim_obj)
    return card

# Build blueprint floor grid lines for visual scale
grid_mesh = bpy.data.meshes.new("CF_BlueprintGrid")
g_verts = []
g_edges = []
for idx, coord in enumerate(range(-6, 7)):
    base = len(g_verts)
    g_verts.extend([(coord * 0.9, -6.0, -2.5), (coord * 0.9, 6.0, -2.5)])
    g_edges.append((base, base + 1))
    base2 = len(g_verts)
    g_verts.extend([(-5.4, coord * 0.9, -2.5), (5.4, coord * 0.9, -2.5)])
    g_edges.append((base2, base2 + 1))
grid_mesh.from_pydata(g_verts, g_edges, [])
grid_obj = bpy.data.objects.new("CF_BlueprintGrid", grid_mesh)
col.objects.link(grid_obj)

created_cards = []
n_cards = len(LAYER_LABELS)
mid_idx = (n_cards - 1) * 0.5
for idx, lbl in enumerate(LAYER_LABELS):
    rgb = PALETTE[idx % len(PALETTE)]
    card = _build_framed_card(f"CF_Stack_{{idx:02d}}_{{lbl}}", 2.1, 3.4, rgb)
    # Frame 1: tight stack; Frame 24+: exploded isometric depth spread
    y_collapsed = (idx - mid_idx) * 0.08
    y_exploded = (idx - mid_idx) * 0.72
    x_exploded = (idx - mid_idx) * 0.34
    z_exploded = (idx - mid_idx) * 0.14
    card.location = (0.0, y_collapsed, 0.35)
    card.keyframe_insert(data_path="location", frame=1)
    card.location = (x_exploded, y_exploded, 0.35 + z_exploded)
    card.keyframe_insert(data_path="location", frame=min(TOTAL_FRAMES, 24))
    card.keyframe_insert(data_path="location", frame=TOTAL_FRAMES)
    created_cards.append(card.name)

# 3-Quarter Isometric Camera looking cleanly at exploded stack
target = bpy.data.objects.new("CF_Stack_Target", None)
target.location = (0.0, 0.0, 0.35)
col.objects.link(target)

cam_data = bpy.data.cameras.new("CF_Stack_Camera")
cam_data.lens = 38.0
cam_obj = bpy.data.objects.new("CF_Stack_Camera", cam_data)
col.objects.link(cam_obj)
scene.camera = cam_obj
track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

cam_obj.location = (-7.6, -10.8, 3.4)
cam_obj.keyframe_insert(data_path="location", frame=1)
cam_obj.location = (-6.8, -9.8, 3.0)
cam_obj.keyframe_insert(data_path="location", frame=TOTAL_FRAMES)

if OUTPUT_RENDER_PATH:
    scene.frame_set(min(TOTAL_FRAMES, 24))
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = OUTPUT_RENDER_PATH
    bpy.ops.render.render(write_still=True)

result = {{
    "status": "ok",
    "collection": COLLECTION_NAME,
    "engine": scene.render.engine,
    "view_transform": scene.view_settings.view_transform,
    "cards": created_cards,
    "rendered_to": OUTPUT_RENDER_PATH,
}}
'''
    audit = audit_blender_bpy_script_safety(bpy_code, mode="npr_25d")
    return {
        "engine_version": ENGINE_VERSION,
        "valid": bool(audit["passed"]),
        "title": title,
        "resolution": [width_px, height_px],
        "fps": fps,
        "total_frames": total_frames,
        "layer_count": len(labels),
        "safety_audit": audit,
        "bpy_script": bpy_code,
    }


def route_blender_6pillar_studio_workflow(
    brief: str,
    *,
    prefer_live_mcp: bool = True,
) -> Dict[str, Any]:
    """Route a creative/technical brief across all 6 Blender 5.1+/5.3+ studio pillars under B1..B6."""
    reg = load_blender_studio_registry()
    pillars = reg.get("six_pillars") or {}
    low = str(brief or "").lower()

    best_id = "animation_25d_rigify_gp3"
    best_score = -1
    matched_keywords: List[str] = []

    for pid, pinfo in pillars.items():
        kws = [str(k).lower() for k in (pinfo.get("keywords") or [])]
        hits = [k for k in kws if k in low]
        if len(hits) > best_score:
            best_score = len(hits)
            best_id = pid
            matched_keywords = hits

    selected = pillars.get(best_id) or {}
    is_aces = "aces" in low
    is_splat = any(k in low for k in ("gaussian", ".spz", ".ply", "splat"))
    is_25d = best_id == "animation_25d_rigify_gp3" or any(
        k in low for k in ("2.5d", "anime", "cutout", "multi-plane", "exploded", "أنمي", "طبقات")
    )

    view_transform = "Standard" if is_25d else ("ACES 2.0" if is_aces else str(selected.get("default_view_transform", "AgX")))
    render_engine = str(selected.get("default_engine", "BLENDER_EEVEE"))
    execution_tier = "live_official_blender_lab_mcp" if prefer_live_mcp else "headless_blender_cli_batch"

    active_guards = [
        "B1: Never model human/anime characters from primitive spheres/cylinders; use NB3 2K Turnaround + 2.5D cutout planes or real sculpted/.glb rigs.",
        f"B2: Lock view_transform='{view_transform}' with render.engine='{render_engine}'.",
        "B4: Never call bpy.ops.wm.read_factory_settings() in live MCP sessions.",
    ]
    if is_splat:
        active_guards.append("B4_SPLAT: Do NOT run Apply Transform on Blender 5.3 Gaussian Splats (.ply/.spz).")

    return {
        "engine_version": ENGINE_VERSION,
        "valid": True,
        "brief": brief,
        "selected_pillar": best_id,
        "pillar_title_ar": selected.get("title_ar", ""),
        "matched_keywords": matched_keywords,
        "recommended_render_engine": render_engine,
        "recommended_view_transform": view_transform,
        "execution_tier": execution_tier,
        "fallback_chain": [
            "live_official_blender_lab_mcp",
            "headless_blender_cli_batch",
            "clean_room_canvas_25d_fallback",
        ],
        "active_guardrails": active_guards,
        "pillar_notes": selected.get("notes", ""),
    }
