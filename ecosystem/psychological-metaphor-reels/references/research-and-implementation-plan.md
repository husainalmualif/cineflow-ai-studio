# Research & Implementation Blueprint — Flagship Multi-Domain Arabic `9:16` Reels Studio (`v2.0.0`)

**Skill:** `psychological-metaphor-reels` (`v2.0.0`)  
**Canvas:** `1080×1920` (`9:16` Vertical), `24fps` (cinematic/story) or `30fps` (kinetic HUD/tech/economics default)  
**Target Runtime:** `45s–65s` (`4-Act` retention structure, `ASL = 1.6s–2.6s`)  
**Font Vault:** `<FONTS_DIR>` (`~/.gemini/config/fonts/arabic-studio`, `43` font files: `20` curated studio fonts + `23` static SIL OFL 1.1 fonts across `13` newly added open families)

---

## 1. Executive Upgrade Summary (`v1.0.0` → `v2.0.0`)

`v1.0.0` proved that tactile paper-noir visuals, optical-center Arabic bursts, and `Silence Drops` hold attention on dark-psychology reels, but field audits across cross-platform social feeds surfaced five structural bottlenecks:

| Dimension | `v1.0.0` Limitation | `v2.0.0` Flagship Upgrade |
|---|---|---|
| **Domain Scope** | Dark psychology / cognitive mastery only | **9 Distinct Domains** (`5` core + `4` researched expansion domains) with bespoke palettes, HUDs, music beds, and 4-Act Arabic scripts |
| **Safe Zones** | Optical center `X=540, Y=980` collided with TikTok/Reels right-hand UI (`X > 960`) and bottom metadata (`Y > 1532`) | Strict **Cross-Platform Intersection (`X ∈ [60, 960]`, `Y ∈ [252, 1532]`)**, `5%` inner text box (`X ∈ [105, 915]`), optical center **`X = 510`**, and non-overlapping 3-tier vertical zoning |
| **Typography & Vault** | `72–102px` captions; `20` fonts lacking modern geometric/tabular Arabic weights | **`104–156px` mobile-first scale** (`>= 104px` floor, `118–156px` hooks, `116–136px` burst primaries) + **`43`-file static TTF vault** (zero variable `fvar` fallback bugs in `libass`) |
| **Audio Energy & Mix** | `72–82 BPM` passive drone; basic `loudnorm` risk | **`98–138 BPM` energetic scores** + **12-SFX 48 kHz interactive toolkit** + EBU R128 calibration with explicit `alimiter=limit=0.758:level=false:asc=true` (`-14.4 LUFS ± 0.2`, `TP <= -1.5 dBTP`) |
| **Motion & Video Clips** | Static stills or paid AI motion only | **Flagship Cloud Creative Trinity (`Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1`, autonomous after `GATE 1B`)** + **Track A local clip normalizer** (`VFR→CFR`, HDR10→SDR, `Scale-to-COVER`) + **Vector Data HUD overlay compositor** |

---

## 2. Mobile `9:16` Retention Mechanics & 4-Act Cognitive Arc

Short-form vertical retention depends on resetting visual novelty every **`1.6s–2.6s`** (`ASL`) while driving a single unresolved question from Frame `0` to the closing loop:

1. **Act 1 (`0s–5s` — Pattern-Interrupt Hook + Bridge):**
   - Immediate visual/HUD shock inside `Y ∈ [276, 560]` (`132–156px` hero keyword) + `sub_impact` or `glitch_zap` at `t = 0.00s`.
   - Challenges a visceral assumption or presents a counter-intuitive number/anomaly, closing with a forward bridge before a crisp **`0.5s–0.85s` tactical drop** (replaces prolonged dead-air gaps while preserving psychological contrast).
2. **Act 2 (`5s–22s` — Mechanism / Evidence Build):**
   - Escalating `1.6s–2.4s` visual/HUD beats (`Y ∈ [570, 1110]`): animated counters, comparison bars, timeline scrubbers, orbital schematics, or `Track A/B` short video clips (`1.4s–2.6s`).
   - Synchronized `ui_tick`, `whoosh_fast`, `paper_snap`, and `hud_lock` cues lock viewer attention to every semantic pivot.
3. **Act 3 (`22s–42s` — Experiential Pivot & Proof):**
   - Mid-reel cognitive inversion (`riser_tension` → `0.55s–0.8s` tactical pause or center-drop frame at `Y ∈ [820, 1080]` → `chime_reveal` / `sub_impact` payoff).
   - Delivers the core mental model, historical turning point, economic law, or forensic reveal.
4. **Act 4 (`42s–55s` — Actionable Maxim & Seamless Loop):**
   - Distills the takeaway into a 2-step rule or aphorism whose final musical cadence and visual state resolve directly into Frame `0` for silent auto-replays.

---

## 3. Exact `safe_zone_specifications` Math (`1080×1920`)

Mobile feeds overlay persistent UI chrome (creator handle/caption at the bottom, like/comment/share rail on the right, search/following tabs at the top). Centering elements at `X = 540` shifts text `30px` toward the right-hand interaction rail.

### 3.1 Cross-Platform Geometry Table

| Platform / Layer | Left (`x_min`) | Right Margin (from `1080`) | Max `X` (`x_max`) | Top (`y_min`) | Bottom Margin (from `1920`) | Max `Y` (`y_max`) | Safe `W × H` |
|---|---|---|---|---|---|---|---|
| **TikTok Cross-Post Baseline (`safe_zone_specifications`)** | `60` | `120` | `960` | `252` | `388` | `1532` | `900 × 1280` |
| **Instagram Reels** | `60` | `120` | `960` | `225` | `286` | `1634` | `900 × 1409` |
| **Instagram Stories** | `60` | `60` | `1020` | `250` | `380` | `1540` | `960 × 1290` |
| **Universal Intersection Safe Box** | **`60`** | **`120`** | **`960`** | **`252`** | **`388`** | **`1532`** | **`900 × 1280`** |
| **Effective Text Box (`5%` Horizontal Inner Bleed = `45px`)** | **`105`** | **`165`** | **`915`** | **`270`** | **`408`** | **`1512`** | **`810 × 1242`** |

### 3.2 Geometric Invariants

- **Optical Safe Center:**
  $$X_{\text{center}} = \frac{60 + 960}{2} = \frac{105 + 915}{2} = \mathbf{510}$$
  All `.ass` `\pos(510, y)` directives, `MarginL=105`, `MarginR=165`, and procedural HUD coordinates center strictly on **`X = 510`**.
- **Non-Overlapping Vertical Zoning (Strictly Inside `Y ∈ [252, 1532]`):**
  1. **Hook Title / Domain Banner (`Y ∈ [276, 560]`):** Primary anchor `\pos(510, 410)`, upper clearance `>= 24px` below `y=252`.
  2. **Focal Visual / Procedural HUD & Short-Clip Stage (`Y ∈ [570, 1110]`):** `540px` vertical stage (`810 × 540` inside text-box width, `900 × 540` max safe width) with `>= 10px` vertical buffer from both Hook and Caption bands.
  3. **Burst Captions (`Y ∈ [1130, 1480]`):** Primary anchor `\pos(510, 1310)` for `1–2` stacked lines, keeping `>= 52px` clearance above `y=1532` (`>= 20px` above `1480` + outline/shadow).
  4. **Tactical Center-Drop Mode (`Y ∈ [820, 1080]`):** Used **only** on pure `#000000` / solid-void shock beats with zero competing focal HUD (`\pos(510, 950)`).

---

## 4. Typography Upgrade (`104–156px`) & 43-Font Open-License Vault

### 4.1 Mobile-First Arabic Typography Scale

Small `72–88px` subtitles fatigue thumb-scrollers on 6-inch OLED screens. `v2.0.0` enforces a strict floor above `v1.0.0`'s `102px` ceiling:

| Role | Size Range (`1080×1920`) | Constraints |
|---|---|---|
| **Hook Hero Word (`1–3` words)** | **`132–156px`** | Lead-in line `118–128px`; max `2` lines inside `Y ∈ [252, 560]` |
| **Burst Caption Primary / Highlight** | **`116–136px`** | `1–3` Arabic words/line, `<= 14` chars/line, max `2` lines |
| **Burst Caption Context Line** | **`106–116px`** | **Hard floor `>= 104px`** — never silently shrink below `104px`! Split multi-word clauses instead |
| **Procedural HUD Metric Counters** | **`96–136px`** | Tabular alignment (`Vazirmatn`, `IBM Plex Sans Arabic`, `Cairo`, or `Readex Pro`) |
| **HUD Supporting Labels / Axis** | **`64–88px`** | Never tiny `24–36px` web-dashboard labels |

### 4.2 ASS Rendering & Arabic Script Integrity Rules

- **Explicit `\N` Pre-Splitting:** Because `\pos(510, y)` disables `libass` automatic `MarginL/MarginR` wrapping, `scripts/safe_zone_ass.py` pre-splits lines (`<= 14` chars, `1–3` words/line, max `2` lines) using explicit `\N`.
- **RTL Isolation & No Mid-Line Tag Switching:** Wrap every rendered line in `RLE (\u202B) ... PDF (\u202C)` and avoid inline `{ \c... }` color switches inside the same Arabic line (which breaks HarfBuzz shaping/ligatures in `libass`). Highlight keywords on separate lines or dedicated emphasis beats.
- **Font-Specific Safeguards:**
  - `Aref Ruqaa`: Apply `ة` ZWJ guard (`\u200D`) so isolated/final `ة` does not detach in `libass`/Canvas.
  - `TS Zunburk VF`: Enforce `-ين` ligature guard — automatically warn/swap to `Marhey` or `Lyon Arabic Display` when a hook/caption contains words ending in `ين` (e.g., `البراكين`, `السنين`).
  - Em-dash sanitization: Replace `—` (`U+2014`) with `·` or `|` across all Arabic display faces.
- **Max 2 Arabic Families Per Reel:** Every reel uses at most **2 Arabic families** (`Hook` = Family A; `Captions` + `HUD/Labels` share Family B across weights/styles) plus optional Latin `Guesswhat`.

### 4.3 43-Font Open-License Vault Architecture (`<FONTS_DIR>`)

The vault preserves all **20 existing studio font files** + `OFL.txt` untouched and adds **23 static `.ttf` weights** across **13 SIL OFL 1.1 families** (`43` total files):

- **Static-TTF Guarantee (Zero Variable `fvar` Bugs):** `libass` frequently collapses variable `[wght].ttf` fonts to default `400` weight. Direct static `.ttf` files are fetched for `IBM Plex Sans Arabic`, `Tajawal`, `Almarai`, and `Lalezar`, while static weight instances (`SemiBold 600`, `Bold 700`, `ExtraBold 800`, `Black 900`) are fetched for `Cairo` (`SemiBold`, `Bold`, `Black`), `Alexandria`, `Changa`, `Readex Pro`, `El Messiri`, `Reem Kufi`, `Noto Kufi Arabic`, `Vazirmatn`, and `Marhey`.
- **Pure-Python SFNT Audit:** `audit_reel.py --check-fonts` parses each `.ttf` SFNT header in pure Python (`struct`) to verify **zero `fvar` tables** on static entries and runs `ffmpeg -loglevel verbose` `libass` renders to verify `fontselect:` resolves exact target filenames with zero Arial/Tahoma fallback.

---

## 5. Multi-Domain Matrix (`9` Domains)

`v2.0.0` expands from 1 niche into **9 full production domains**:

- **5 Core Domains:** `psychology` (**علم النفس**), `technology` (**التكنولوجيا**), `history` (**التاريخ**), `society` (**المجتمع**), `stories` (**القصص**).
- **4 Researched Expansion Domains:**
  1. `economics` (**الاقتصاد والمال**): High-retention compounding math, wealth psychology, asymmetric risk visuals (`Alexandria Black` + `Vazirmatn`, `122–132 BPM`).
  2. `science_cosmos` (**العلوم والفضاء**): Orbital mechanics, logarithmic scale sweeps, physics laws (`Noto Kufi Arabic ExtraBold` + `Readex Pro`, `118–128 BPM`).
  3. `philosophy_models` (**الفلسفة ونماذج القرار**): 2×2 mental models, cognitive biases, Stoic/decision matrices (`Aref Ruqaa Bold` + `Cairo`, `102–114 BPM`).
  4. `mystery_forensics` (**الألغاز والتحقيقات**): Cold-case timelines, dossier evidence cards, red-thread deduction (`Changa ExtraBold` + `Almarai`, `112–124 BPM`).

*(Full palettes, font sizes, music specs, SFX maps, HUD blueprints, and 4-Act Arabic scripts for all 9 domains are documented in [`domain-playbooks.md`](domain-playbooks.md).)*

---

## 6. Energetic Audio (`98–138 BPM`), 12-SFX Engine & `-14.4 LUFS` Mastering

1. **Energetic Musical Shift:** Every domain replaces passive `72–82 BPM` drones with `98–138 BPM` kinetic rhythms (synth-pulse, tech-house, epic frame-drum, afro-groove, trap-corporate, synthwave, neoclassical staccato, investigative breakbeat), using short **`0.5s–0.85s` tactical drops** strictly at Act transitions.
2. **12 Synchronized Interactive SFX (`sfx_and_audio_master.py` — 48 kHz Stereo Pure-Stdlib PCM):**
   - `whoosh_fast` (`0.28s`), `whoosh_heavy` (`0.48s`), `ui_tick` (`0.06s`), `hud_lock` (`0.18s`), `pop_bright` (`0.12s`), `counter_tick_burst` (`0.60s`), `riser_tension` (`1.10s`), `sub_impact` (`1.15s`), `paper_snap` (`0.14s`), `shutter_click` (`0.10s`), `chime_reveal` (`0.45s`), `glitch_zap` (`0.18s`).
   - Placed at `±1 frame` (`<= 33ms`) of HUD/caption/cut cues; mixed via PCM summing or FFmpeg `amix=normalize=0:dropout_transition=0` to prevent `1/N` level attenuation.
3. **Optional `--vo` Ducking & Mandatory `alimiter` Guard:**
   - When `--vo` is supplied: carve `1.5–3.5 kHz` (`-3.0 dB` EQ notch) on the music bed and apply `-9.5 dB` sidechain/interval ducking under active speech. When omitted (procedural/instrumental demo), skip speech ducking cleanly.
   - **FFmpeg 9.0.2 `alimiter` Law:** Always set `level=false`:
     ```text
     alimiter=limit=0.758:level=false:attack=3:release=50:asc=true
     ```
     (`alimiter` defaults `level=true`, which otherwise injects `+2.41 dB` auto-gain and violates True Peak limits). Verify final `.mp4` via `ebur128=peak=true`: **`-14.4 LUFS (±0.2 LU)`**, **`True Peak <= -1.5 dBTP`**, **`LRA 2.0–4.5 LU`**.

---

## 7. Hybrid Visual Engine: Flagship Cloud Clips + Vector HUD Compositing (`RULE #3`)

### 7.1 Vector Data HUD Overlay Engine (`motion_layers.py`)

Pure-Python per-pixel loops over `1080×1920` (`6.22 MB/frame`) are too slow for 30fps iteration. `motion_layers.py` uses **two fast paths**:
1. **Dirty-Rectangle / Scanline `memoryview` Compositing:** Pre-renders the static `1080×1920` domain backdrop (`plate_base` with subtle grid/vignette) once, then copies `plate_base` and updates **only active focal bounding rectangles** inside `Y ∈ [570, 1110], X ∈ [105, 915]` per frame before piping raw RGB frames directly to `ffmpeg` (`< 15s` render for a `20–30s` `30fps` demo reel).
2. **Headless Chrome + FFmpeg C-Speed Filters (Optional High-Detail Plates):** Renders crisp HTML/SVG cards via headless Chrome (`chrome.exe`) and animates them with `zoompan`, `overlay`, `drawbox`, `vignette`, and `noise`.

### 7.2 Short Video Clips (`Track A` vs. `Track B`)

- **Track A (Local Video Clips / `Nano Banana 3` 2K Stills):**
  - Local user video clips normalized via FFmpeg: `-r 30` / `-fps_mode cfr` (`VFR → CFR`), 10-bit HDR10/HLG `zscale + tonemap=hable` → `bt709` SDR, original audio stripped or ducked `-20 dB`, `Scale-to-COVER` (`1080×1920` or focal stage `Y ∈ [570, 1110]`), beat-trimmed to `1.4s–2.6s` ASL, plus a `0.35–0.45` dark contrast scrim behind text zones.
- **Track B (Optional Paid AI Short Clips — `Omni 1.2 Flash` via `google-flow-studio`):**
  - **Autonomous Standard Execution & Bulk-Only `GATE 2` Guard:** Proceed directly on `Google Flow` after passing `GATE 1B` for standard reels; reserve explicit `GATE 2` confirmation strictly for abnormal bulk sweeps exceeding `15+` paid video clips.
  - `scripts/reel_engine.py estimate-gate2` first validates **`GATE 1B` Shot Feasibility** (`<= 2.0` dialect Arabic words/sec, `>= 5.0s` floor for `6–9` words, `<= 2` prop actions/shot, positive-token emitter guard) and prints the exact **`Omni 1.2 Flash`** credit quote:
    - `360p`: `1 cr/s` (`3..10s`), `+2 cr/extra s` (`11..15s`)
    - `720p`: `3 cr/s` (`3..10s`), `+6 cr/extra s` (`11..15s`)
    - `0 cr` upscale for `<= 10s` clips

---

## 8. End-to-End Automated QA & Forensic Verification (`audit_reel.py`)

1. **Zero-Leak Privacy Audit (`--leak-scan`):** Scans all reusable skill docs, scripts, templates, and tests for hardcoded user home paths, usernames, or private project names.
2. **Font Vault & `libass` Resolution Audit (`--check-fonts`):** Asserts `43` files present, zero `fvar` tables on static `.ttf`s, and exact `fontselect:` resolution in `ffmpeg`.
3. **Pixel-Rendered ASS Safe-Zone Audit:** Renders ASS subtitle frames via `ffmpeg -vf ass=...:fontsdir=... -f rawvideo -pix_fmt gray` and scans non-zero glyph pixels in pure Python to prove `X ∈ [60, 960]` (text box `X ∈ [105, 915]`), `Y ∈ [252, 1532]`, hook `Y ∈ [252, 560]`, captions `Y ∈ [1130, 1532]`, and zero zone overlap.
4. **Broadcast Audio Audit (`--verify-mp4`):** Verifies `-14.4 LUFS (±0.2)`, `TP <= -1.5 dBTP`, `1080×1920`, `bt709`, and `AAC 48 kHz`.
5. **Mandatory `0.65x` Phoneme Microscope (`--slice-065x`):** Slices spoken Arabic audio turns at `atempo=0.65` for forensic inspection of initial stem vowels (`Fatha` vs `Damma`), `Shadda` gemination, *makhraj* accuracy, pause-final softening, and zero cut-off syllables.
