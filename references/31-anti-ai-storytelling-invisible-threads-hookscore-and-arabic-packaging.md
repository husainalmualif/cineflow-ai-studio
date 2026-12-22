# Reference 31 — Anti-AI-Tells Storytelling, `SUCKS`, Sticky Sentences, Invisible Threads, `Gold-Marker` Cold-Open, `HookScore` & Arabic Packaging (`v17.0.0`)

Implemented in [`scripts/human_storytelling_hookscore_engine.py`](../scripts/human_storytelling_hookscore_engine.py) alongside [`scripts/storytelling_and_dialect_energy.py`](../scripts/storytelling_and_dialect_energy.py).

## 1. 7-Detector Bilingual `Anti-AI-Tells` Linter & Rewrite-Over-Patch Mandate
Flags structural synthetic-prose tells across Arabic and English:
1. `CORRELATIVE_FAKE_CONTRAST` (`"ليس مجرد ... بل"`, `"It's not just X, it's Y"`).
2. `STACCATO_NEGATION_TRIPLET` (`"بلا X. بلا Y. بلا Z."` / `"No X. No Y. No Z."`).
3. `RULE_OF_THREE_OVERUSE` (predictable repeated 3-item parallel lists).
4. `UNIFORM_CADENCE_LOW_BURSTINESS` (sentence word-length `CV < 0.35` across `>= 4` sentences).
5. `HOLLOW_ABSTRACT_MSA_INFLATION` (`"في عالم يتسارع"`, `"نقلة نوعية"`, `"delve into"`, `"rich tapestry"`).
6. `RHETORICAL_SELF_QNA_CRUTCH` (`"والسؤال هنا"`, `"Here's the kicker"`).
7. `EM_DASH_AND_HEDGE_SPAM`.
- When `ai_tell_score >= 45`, `rewrite_over_patch = True` mandates a clean human-voice rewrite rather than superficial synonym swaps.

## 2. `SUCKS` (`0–100`), Sticky Sentences & `Invisible Threads`
- **`evaluate_sucks_framework`**: Scores **S**pecific, **U**nique/Useful, **C**lear/Curious/Conversational, **K**ept Simple & Structured, and **S**ticky.
- **`score_and_plan_sticky_sentences`**: Audits `5` memory devices (`symmetry_chiasmus`, `sensory_contrast`, `concrete_number_anchor`, `rhythm_alliteration`, `specificity_twist`).
- **`discover_invisible_threads`**: Chunks multi-source transcripts (`150` words), computes pure-stdlib TF-IDF cosine graphs, and extracts ranked cross-source (`>= 2` sources) narrative bridges via label-propagation clustering.

## 3. `Gold-Marker` Cold-Open, Weakest-Link `HookScore`, Retention & Surgical Dead-Air EDL
- **`mine_cold_open_candidates`**: Ranks verbatim segments across `7` Gold-Marker signals for `2–5s` reel triggers or `18–36s` documentary arcs.
- **`score_hook_bilingual`**: Weakest-link `0–100` score enforcing Arabic `7–19` word / English `8–22` word brevity curves and zero throat-clearing greetings.
- **`build_surgical_deadair_edl`**: Trims ONLY the dead middle of pauses `> 0.55s` while preserving natural `0.14s` onset/offset breaths, and flags Unicode-normalized Arabic stuttered repeats/fillers.

## 4. `20`-Point Arabic Title+Thumbnail Packaging & `6` Studio Department Handoffs
- **`score_arabic_title_thumbnail_pair`**: Enforces complementarity (zero verbatim duplication), `<= 4` thumbnail words (`168x94` phone legibility), BiDi edge-word guard, and focal trigger (`>= 16/20` pass floor).
- **`validate_studio_department_handoff`**: Validates mandatory artifacts across `research -> story -> art_design_sheet -> production -> edit_sound -> forensic_qc -> packaging_delivery`.

## 5. CLI & MCP Invocation
- CLI: `python scripts/lint_package.py human-story-audit --script script.txt --threads-dir notes/`
- CLI: `python scripts/lint_package.py retention-hook-audit --hook "..." --title "..." --thumb-text "..."`
- MCP Tools: `cineflow_human_story_ai_tells_and_threads` (`#42`), `cineflow_cold_open_hookscore_and_retention` (`#43`), `cineflow_arabic_packaging_and_rtl_motion` (`#44`).
