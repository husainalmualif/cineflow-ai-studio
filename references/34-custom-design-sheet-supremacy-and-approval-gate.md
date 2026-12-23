# Reference 34 — Custom Design Sheet Supremacy & Mandatory Bespoke Approval Gate (`v18.1.0`)

This manual defines the two-mode **Stage-3 Design Sheet Governance Protocol** enforced across `CineFlow AI Studio v18.1.0`, `scripts/video_design_sheet_engine.py`, `scripts/lint_package.py`, and `mcp/craft_stdio_server.py`.

---

## 1. Two-Mode Stage-3 Governance (`Attached_Sheet_Mode` vs `Bespoke_Sheet_Approval_Gate`)

Timeline editing (`4_Post_Production`) is strictly blocked until Stage 3 (`3_Living_Design_Sheet_and_Look_Dev`) resolves cleanly under one of two mutually exclusive paths:

### Case A — Client/User Attached Design Sheet (`Attached_Sheet_Mode`)
Whenever the user supplies a custom Visual Design Sheet (PDF guide, PNG style master, JSON specification, or transparent PNG overlay kit):
1. **100% Visual Token Supremacy**: Extract and strictly obey every exact hex code, linear gradient stop, layer geometry (including asymmetric corner radii such as 3 rounded corners + 1 sharp `90°` vertex), outline stroke weight, back-plate fill opacity, typography hierarchy, exact pixel coordinates (`1080×1920` / `16:9` / `4:5` / `1:1`), cover-card layout, and motion behavior.
2. **Zero Default-Studio Theme Bleed**: Completely disable default studio dark/gold/frosted-glass/glow/3D overlays or video dimming whenever the attached sheet forbids them (`no_blur`, `no_soft_shadow`, `no_glow`, `no_3d_tilt`, `no_video_dimming`).
3. **Executable Engine Binding**:
   ```bash
   python scripts/lint_package.py design-sheet \
     --project-name "Client_Campaign_Reel" \
     --custom-sheet-json path/to/custom_sheet_spec.json \
     --format 9:16 --out-dir out/00_Design_Sheet
   ```
   Returns `status: "ATTACHED_SHEET_LOCKED"`, `sheet_source_mode: "attached_custom_sheet"`, `attached_sheet_overrides_defaults: true`, and `default_studio_theme_bleed_blocked: true`.

### Case B — No Design Sheet Provided (`Bespoke_Sheet_Approval_Gate`)
Whenever a raw media folder or creative brief arrives **without** an attached Design Sheet:
1. **Zero Improvisation & Zero Silent Jumping to Stage 4**: Never invent styles ad-hoc on the timeline and never cut straight into Stage 4 without presenting the proposed visual system first.
2. **Author a Complete 9-Section Project-Tailored Design Sheet First**:
   1. `01_style_master_board` — Visual mood, exact `60-30-10` hex palette & gradient definitions.
   2. `02_layered_component_geometry_table` — Front/back layers, strokes, offsets, radii, and dynamic stretch limits.
   3. `03_lettering_hierarchy_by_position` — Exact display/body/number font families, weights, sizes, colors, and alignment rules per slot.
   4. `04_canvas_pixel_placement_map` — Exact pixel `(x, y, W, H)` coordinates inside platform safe zones + `4:5` feed crop bounds.
   5. `05_cover_card_variants` — Primary & secondary cover templates keeping faces uncovered.
   6. `06_sequential_motion_and_land_hold_rules` — Entrance duration (`0.25s–0.35s`), easing curves, sequential stack choreography, and strict Land-and-Hold stillness.
   7. `07_strict_prohibitions_negative_prompt` — Explicit visual anti-patterns banned for this project.
   8. `08_transparent_reusable_asset_kit` — Reusable transparent RGBA component blanks.
   9. `09_four_mandatory_style_frames_for_approval` — 4 real rendered Style Frames (`Hook/Title`, `Typography/Lower-Third`, `Visual Stage/Split`, `Payoff/CTA`).
3. **Pause for Explicit User Approval (`AWAITING_USER_APPROVAL`)**:
   ```bash
   # Step 1: Author bespoke sheet & pause before Stage 4
   python scripts/lint_package.py design-sheet \
     --brief "Project creative brief" --format 9:16 \
     --require-approval --render-style-frames --out-dir out/00_Design_Sheet

   # Step 2: After explicit user approval, unlock Stage 4 cleanly
   python scripts/lint_package.py pipeline-tracker \
     --project-dir out --advance-stage 4_Post_Production --approved
   ```

---

## 2. Field-Proven Deterministic Rendering Engineering Guardrails (`v18.1.0`)

To guarantee `0` typography clipping and `0` accidental single-frame flashes across rendered masters:
1. **CSS Flexbox Auto-Stretch for Arabic Banners (`css_flexbox_inline_flex_auto_stretch`)**: Never compute Arabic pill widths via synchronous JavaScript `getBoundingClientRect()` before `@font-face` fonts finish loading (which causes fallback-font under-measurement and horizontal text overflow). Use pure CSS `inline-flex` with `min-width`, `max-width`, horizontal padding, and `position: absolute` matched back-plates (`box-sizing: border-box`).
2. **Exact Integer-Frame Zero-Drift Spine (`exact_integer_frames_v_with_timescale_30000`)**: When assembling multi-clip video spines via FFmpeg segment precomps + `concat`, convert every shot duration to exact integer frames (`n_frames = round(dur_s * fps)`) summing to `round(total_dur_s * fps)`, and encode every segment with `setpts=PTS-STARTPTS`, `-frames:v <n_frames>`, and `-video_track_timescale 30000`. This eliminates cumulative GOP/keyframe rounding drift (`0.000s` drift) so every hard cut aligns to the exact declared EDL frame.
