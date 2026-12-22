# Reference 32 — RTL Motion Physics, `12` Corpus Choreographies, `22` Executable Templates, `42` Peak-Aligned Tactile Foley & Post-Render `motion_audit` / `craft_gate` (`v17.0.0`)

Implemented in [`scripts/motion_grammar_corpus_and_foley_engine.py`](../scripts/motion_grammar_corpus_and_foley_engine.py), [`scripts/arabic_helpers.py`](../scripts/arabic_helpers.py), [`scripts/kinetic_typography_director.py`](../scripts/kinetic_typography_director.py), and [`scripts/make_srt.py`](../scripts/make_srt.py), backed by [`resources/corpus_12_choreographies.json`](../resources/corpus_12_choreographies.json), [`resources/templates_22_executable.json`](../resources/templates_22_executable.json), and [`resources/tactile_foley_42_catalog.json`](../resources/tactile_foley_42_catalog.json).

## 1. Arabic RTL Motion Physics & BiDi Hardening
- **RTL Travel Polarity**: Arabic entrances move `+X -> -X` (`+48px -> 0 -> -48px`), exits run faster (`0.6x` enter duration), progress bars anchor `transform-origin: right center`, and clip wipes include vertical diacritic bleed (`inset(-0.3em 0 -0.3em {pct}%)`).
- **Land-and-Hold Discipline**: Landed headlines remain dead-still (zero idle `pulse`/`bounce` loops); reading hold floor obeys `0.6 + 0.4 * words` seconds.
- **BiDi & Encoding Safety**: `tokenize_rtl_kinetic_words()` merges adjacent Latin/numeric words into a single `<bdi dir="ltr">` unit so multi-word English phrases never invert inside RTL flex rows; `normalize_arabic_numerals()` enforces consistent numeral style; `scan_arabic_mojibake()` blocks corrupted text; `make_srt.py --rlm --utf8-bom` stabilizes RTL punctuation in Premiere Pro and `libass`.

## 2. `12` Corpus Choreographies & `22` Multi-Format Executable Templates
- Single easing family lock (`outExpo` or `outQuart`), `4`-channel micro-entrance, `8f` pre-roll / `10f` overlap same-axis handoffs, `7f` camera entry kick, deterministic handheld drift, white-protected monotonic LUT (`<= 1/255` white parity), and `4`-canvas safe-zone union (`9:16`, `16:9`, `4:5`, `1:1`).

## 3. `42`-Event Peak-Aligned Tactile Foley Auto-Binder
- Shifts every cue backward by measured acoustic `peak_ms` (`audio_start_s = max(0.0, event_time_s - peak_ms / 1000.0)`) so the transient peak strikes frame-accurately on the visual impact.
- Enforces `5` density profiles (`none`, `minimal`, `balanced`, `editorial`, `punchy`), `MIN_GAP_FRAMES = 3` priority anti-flam suppression, sliding `10s` event caps, sacred-mode filtering, and `whoosh_rtl` (`+R -> -L`) stereo panning.

## 4. Artifact-Level `motion_audit`, Post-Encode `PCM` Clip Check, `ASR` Round-Trip & `RULE #3` Gate
- **`verify_pre_microscope_asr_roundtrip`**: Normalizes Arabic and verifies `SequenceMatcher >= 0.90` before running the `0.65x` phoneme microscope.
- **`audit_post_encode_mp4_pcm`**: Decodes final MP4 audio to `s16le` PCM verifying `0` clipped samples (`|s| >= 32767`).
- **`audit_rendered_motion_and_craft`**: Audits rendered MP4 frame diffs (`still_ratio`, `max_hold_s > 2.2s`, `1-frame` flashes), `RULE #3` anti-fallback compliance (`audit_trinity_anti_fallback`), optional `Meta 6-Elements` social copy (`125c/40c/30c`), and issues a `P0/P1/P2` `craft_gate` verdict with a `SHA-256` receipt.

## 5. CLI & MCP Invocation
- CLI: `python scripts/lint_package.py foley-and-choreography --template cf_explainer_reel --choreography whole_word_arabic_kinetic`
- CLI: `python scripts/lint_package.py motion-craft-audit --video master.mp4 --plan montage_plan.json`
- MCP Tool: `cineflow_motion_audit_and_tactile_foley` (`#45`).
