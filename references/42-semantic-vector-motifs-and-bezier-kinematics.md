# Reference 42 — Semantic Vector Motifs & Cubic Bezier Kinematics (`v20.0.0`)

## 1. Purpose
Replaces static baked PNG UI pills with script-driven, resolution-independent animated vector symbolism: parameterized `<svg>`, **RoughJS-style** multi-pass sketchy strokes, **Arabic `qalam`** oblique-nib calligraphic ribbons, RTL `stroke-dashoffset` draw-on kinematics, topological `1:1` cubic Bezier path morphing, and **Bodymovin / Lottie v5 JSON** export.

## 2. Core Engine & Registry
- **Engine:** [`scripts/semantic_vector_motif_engine.py`](../scripts/semantic_vector_motif_engine.py)
- **Registry:** [`resources/semantic_vector_motifs_registry.json`](../resources/semantic_vector_motifs_registry.json) (`16` universal concepts with matched 8-anchor topological rings)
- **CLI:** `python scripts/lint_package.py semantic-vector-motif --concept tension --to-concept harmony --style qalam_calligraphic`
- **Craft MCP Tool `#57`:** `cineflow_semantic_vector_motif`

## 3. Executable Capabilities
1. **Script-to-Motif Semantic Resolver (`resolve_script_to_vector_motifs`):** Extracts concepts (`time`, `growth`, `tension`, `network`, `balance`, `threshold`, `memory`, `lens`, `route`, `transformation`, `harmony`, `spark`, `anchor`, `horizon`, `echo`, `convergence`) from Arabic or English narration text.
2. **Three Vector Materiality Modes (`generate_semantic_svg_motif`):**
   - `clean_editorial`: smooth Catmull-Rom cubic Bezier paths with RTL `stroke-dasharray`/`stroke-dashoffset` draw-on metadata.
   - `rough_sketch`: deterministic 2-pass bowed sketchy strokes matching tactile paper-world collages.
   - `qalam_calligraphic`: variable-width oblique nib polygon ribbons (`qalam_nib_angle_deg`) paired with RTL draw-on spine.
3. **Topological Bezier Morph & Lottie v5 (`compile_bezier_morph_and_lottie`):** Interpolates matched 8-anchor cubic Bezier rings (`t = 0.0 -> 0.5 -> 1.0`) and outputs valid Bodymovin `v5.9.0` JSON (`layers[*].shapes[*].ks`) ready for Remotion, web canvas, or `AniCraft`/`VectorCraft` handoff.
