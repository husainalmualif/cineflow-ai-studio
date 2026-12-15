# 19 — 8-Cause Empirical Flow Prompt Linter, Cut-Seam / AI Tail-Snap Auditor, Natural-Pause Motion Takes, Commercial TVC Fluid/Solid Physics & MotionLock 3D White-Model Synthesis (`v9.8.0`)

This manual codifies the clean-room `Apache-2.0` production breakthroughs synthesized from analyzing **163 open-source AI filmmaking, Google Flow, commercial TVC, motion-locking, editorial explainer, and post-production repositories** — strictly filtering out obsolete `Omni 1.1` / `Nano Banana Pro` / raw `/slash` legacy assumptions.

---

## 1. The 8-Cause Pre-Flight Credit-Waste & Hallucination Prompt Linter (`lint_package.py prompt-check` / `cineflow_prompt_check`)

Before clicking **Generate** on `flow.google.com`, run `python scripts/lint_package.py prompt-check "<prompt>" --duration 8` to catch and surgically rewrite only the failing clauses across 8 empirical failure causes:

| # | Empirical Failure Cause | What Happens in Google Flow | Surgical Automatic Fix |
|---|---|---|---|
| **1** | **Videos Generated Before All Stills Are Checked** | Fixing 1 still later forces re-paying video credits for every connected shot | Generate all `0-credit` `Nano Banana 3` `2K` stills first and inspect side-by-side (`scale <= 8%` drift, clean edges). |
| **2** | **Vague Scale Superlatives (`huge`, `massive`, `towering`, `giant`)** | Spawns grotesque giants or warps room proportions | Rewrites to **human-body proportional units** (`"about the height of two adults"`, `"toddler-height below the stove top"`). |
| **3** | **Literal Camera Gear Nouns (`locked tripod camera`, `film crew`, `ring light`)** | Flow literally draws a physical tripod or studio light stand inside the scene | Rewrites `"locked tripod camera"` to **`"locked steady framing"`**. |
| **4** | **Conflicting (`static` + `tracking`) or Unstopped Multi-Move Drift** | Camera jitters in place or drifts past the subject at the end | Strips contradictory `"static"` token and appends **`"decelerating smoothly in the final second to hold steady on the subject"`**. |
| **5** | **Unlocked Background Doors & Cabinets** | Kitchen cabinets, oven doors, or car doors pop open unprompted mid-clip | Appends **`"All background cabinet, oven, and room doors stay 100% closed and stationary."`** |
| **6** | **Multiple Quoted Strings & Spare Tail Duration (`> 2.8s` idle tail)** | Extra quotes paint text onto walls; spare seconds cause Flow to **repeat spoken lines twice** | Keeps quotes strictly on spoken dialogue, trims clip length to `speech_s + 1.2s`, and appends **`"Speaks the quoted line once only, then closes lips naturally in calm silence."`** |
| **7** | **Hero Sheet Bleed on Non-Hero Shots & Spoken Phone Digits** | Attaching the hero's character sheet when the hero is absent leaks their hair/wardrobe onto secondary cast; phone digits trigger scam safety refusals | Detach hero sheet on non-hero shots (attach style/location plate + secondary cast ref); move phone numbers to post-production end cards. |
| **8** | **Negative Emitter / Hazard Phrases (`zero fire`, `no flame`, `zero blue burner flame`, `no smoke`)** | Positive-token attention re-ignites a fresh fire or burner flame inside post-extinguish safe shots! | Strips negative fire/flame/burner/smoke phrases and rewrites to purely positive **`"a completely dark, cold, unlit surface"`** (`8_NEGATIVE_EMITTER_POSITIVE_TOKEN_TRAP`). Also enforce **`>= 5.0s`** minimum clip duration whenever `6–9` spoken Arabic words appear so `0.4–0.6s` reaction lead-ins never clip the final word (`SHORT_CLIP_ARABIC_TAIL_CUTOFF_RISK`). |

*(Note on Slash Commands: Lists of `/droneshot`, `/dollyin`, `/goldenhour` are **never** understood literally by Google Flow — `CineFlow`'s macro engine expands them into ordered natural-language optical slots automatically).*

---

## 2. Deterministic Cut-Seam, AI Tail-Snap, Grade-Match & Ghost-Dissolve Auditor (`lint_package.py seam-audit` / `cineflow_cut_seam_audit`)

Generative clips frequently exhibit a **2–6 frame "tail snap"** (sudden pose jerk or morph in the final `0.2s`), a leading black frame (`luma < 14`), or warm/cool color jumps across cuts:

1. **AI Tail-Snap & Dark-First-Frame Scanner (`audit_video_cut_seams_and_tail_snaps`)**:
   - Scans scaled RGB24 frame deltas via `ffmpeg` (zero OpenCV/NumPy dependency!) and computes exact `recommended_trim_out_s` whenever trailing frames spike `> 2.8x` median clip motion.
2. **Boundary Seam Classification & `0.000s`-Drift Duplicate-Frame-0 Drop**:
   - **`MAE < 6.0` (`FRAME_LOCKED_DROP_DUP_FRAME_0`)**: Continuous last-frame->first-frame handoff — drop incoming frame `0` when stitching so there is zero 1-frame freeze stutter and `0.000s` cumulative A/V drift!
   - **`6.0 <= MAE < 12.0` (`SOFT_CONTINUOUS_MATCH`)** vs **`MAE >= 12.0` (`HARD_ANGLE_CUT`)**.
3. **Warm/Cool Shot Grade Match (`|Δ(R - B) / 255| <= 0.012`)**:
   - Measures normalized red-minus-blue balance across continuity cuts (`Grade Match Verifier` standard).
4. **Ghost-Free Transition & Rendered-Endpoint Connector Laws**:
   - **NEVER** apply `xfade` cross-dissolves across head-scale or position shifts (creates two-head ghosting!).
   - **Rendered-Endpoint Law**: When chaining Scene A to Scene B (`bridge_from_prev` / `Scroll Earth` connectors), ALWAYS extract the actual **rendered final frame** of Clip A (`ffmpeg -sseof -0.08`), never the pre-render source still!

---

## 3. Natural Speech-Pause Take Cutter (`lint_package.py cut-motion-takes`)

When slicing creator talking-head recordings or voiceover transcripts into `3–15s` `Omni 1.2 Flash` motion takes (`plan_natural_pause_motion_takes`):
- Scores every candidate word boundary inside `[min_take_s, max_take_s]` using:
  $$\text{score} = 1.0 \cdot \text{silence\_gap}_s + 0.6 \cdot \mathbb{I}_{\text{terminal\_punct}} + 0.3 \cdot \frac{\text{duration}_s}{\text{max\_take}_s}$$
- Places the cut at the **exact midpoint of the inter-word silence gap** so zero consonants or breaths are clipped!

---

## 4. 3-Layer Commercial TVC Physics (`Fluid vs Solid Isolation`), MotionLock 3D White-Models & Hybrid AI+SVG Explainers (`lint_package.py hybrid-pack`)

1. **Commercial TVC Fluid vs. Solid Isolation (`fluid_asmr_tvc` & `solid_pastry_flatlay_tvc`)**:
   - **High-Contrast Backdrop for White Fluids**: Never shoot milk, coconut cream, or white foam against pure white; enforce warm matte mocha `#5A3E2B` or sandstone `#B88B56` + side rim light, real underwater backlit caustics for tea leaves/fruit, and `Pure close-up dry ASMR foley ONLY: ..., strictly zero background music, zero voices`.
   - **90° Overhead Flat-Lay & `#1E40AF` Cobalt Chroma Cutout**: Scale hero raw ingredients to `18%–22%` of frame width in strict `90°` top-down flat-lays; shoot studio product plates on `#1E40AF` cobalt blue for outer-edge flood-fill + blue-despill cutout verified over `#0A0C0F` dark ground.
2. **MotionLock 3D Faceless Cobalt Egg-Head White-Model (`motionlock_3d_whitemodel`)**:
   - **Exclusive Role Separation**: Normalize real reference motion to `24fps` (`blackdetect` trimmed), extract a **faceless smooth cobalt egg-head 3D white-model `.mp4`** on a seamless gray sweep (preventing original face/hair/floor-grid leakage!), attach it for **100% choreography & camera orbit**, and attach a `Nano Banana 3` `2K` hero still for **100% character identity, wardrobe, and world lighting**.
3. **Editorial Semantic Hybrid AI + Vector SVG Explainers (`editorial_hybrid_svg_explainer`)**:
   - Generative video (`Omni 1.2 Flash`) handles **human emotion, situational context, and organic motion ONLY**.
   - Exact numbers, formulas (`20 - 12 - 2 - 1 = 5`), quotas, tables, and callouts with **zero-crossing orthogonal elbow leader lines** are rendered deterministically via 4-edge flood-fill cutouts + native SVG / Remotion code — never trusting video diffusion to count or typeset data!
