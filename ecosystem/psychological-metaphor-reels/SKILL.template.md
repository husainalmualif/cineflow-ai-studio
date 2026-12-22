---
name: psychological-metaphor-reels
description: "Use when producing high-retention Arabic vertical 9:16 reels across 9 domains (psychology, technology, history, society, stories, economics, science_cosmos, philosophy_models, mystery_forensics) with strict cross-platform safe zones, 104-156px Arabic studio typography, Flagship Cloud Creative Trinity visuals & Lyria 4 stems (autonomous execution; bulk-sweep >15-clip guard), interactive tactile SFX, and vector data HUD compositing."
---

# Flagship Multi-Domain Arabic `9:16` Reels Studio (`v2.2.0`)

Produce cross-platform vertical **`9:16` (`1080×1920`, `30fps` kinetic / `24fps` narrative, `45s–65s`)** Arabic reels across **9 domains**, unifying **`>= 104px`** mobile-first Arabic typography (`43`-file static TTF vault in `<FONTS_DIR>` with automatic `29`-font SIL OFL 1.1 fallback remapping via `open_fallback_slug` on CI/fresh clones), **50-school / 4-layer `70/20/10` Cognitive Style Locks**, **strict cross-platform safe zones** (`X = 510`), **`Lyria 4` `48kHz` `98–138 BPM` stems + tactile SFX** (`-14.4 LUFS`), **vector data HUD overlays**, and **Flagship Cloud Creative Trinity (`Nano Banana 3` + `Omni 1.2 Flash` / `Veo 3.1`) or real `Track A` video clips** (autonomous execution; `GATE 2` reserved strictly for abnormal bulk sweeps `> 15` paid clips).

### Progressive Disclosure References
- **Research, Safe-Zone Math, Vault & Architecture:** [`references/research-and-implementation-plan.md`](references/research-and-implementation-plan.md)
- **9 Domain Playbooks & Ready-to-Use 4-Act Arabic Scripts:** [`references/domain-playbooks.md`](references/domain-playbooks.md)
- **Prompt Recipes, `Track A` Normalization, `alimiter` & `0.65x` QA:** [`references/metaphor-visual-and-audio-recipes.md`](references/metaphor-visual-and-audio-recipes.md)

---

## 1. Cross-Platform Safe Zones (`1080×1920`) & `104–156px` Typography

- **Universal Safe Box (`TikTok` ∩ `IG Reels` ∩ `IG Stories`):** `X ∈ [60, 960]`, `Y ∈ [252, 1532]` (`900 × 1280`).
- **5%-Buffered Text Box:** `X ∈ [105, 915]`, `Y ∈ [270, 1512]` (`810 × 1242`) with **optical horizontal center `X = 510`** (`MarginL=105`, `MarginR=165`, NEVER `540`).
- **Non-Overlapping Vertical Tiers:**
  - **Hook / Banner Zone:** `Y ∈ [276, 560]` (`\pos(510, 410)`) · Hero **`132–156px`** (lead-in `118–128px`)
  - **Focal Procedural HUD / Short Clip Stage:** `Y ∈ [570, 1110]` · Counters **`96–136px`**, labels **`64–88px`**
  - **Burst Captions:** `Y ∈ [1130, 1480]` (`\pos(510, 1310)`) · Primary **`116–136px`**, context **`106–116px`** (**hard floor `>= 104px`**, never silently shrunk below `104px`)
  - **Tactical Center-Drop (`#000000` shock frame only):** `Y ∈ [820, 1080]` (`\pos(510, 950)`)
- **RTL, OFL Fallback & Font Guards (`<= 2` Arabic Families / Reel + optional Latin `Guesswhat`):**
  - Pre-split explicit `\N` (`1–3` Arabic words/line, `<= 14` chars/line, max `2` lines/burst) wrapped in `RLE (\u202B) ... PDF (\u202C)`, zero mid-line color tag switching, em-dash `—` → `·` / `|`, `Aref Ruqaa` `ة` ZWJ (`\u200D`), and `TS Zunburk VF` `-ين` auto-swap to `Marhey` / `Lyon Arabic Display`.
  - **29-OFL CI Fallback Compatibility:** When local/commercial font binaries (`LyonArabic-DisplayBold.ttf`, `TSZunburkVF-Black.ttf`, etc.) are absent on disk (e.g. CI `ubuntu-24.04` or bundled `<repo>/resources/arabic-studio`), `domain_catalog.resolve_font_asset()` and `safe_zone_ass.build_ass_and_srt()` cleanly remap `fontfile`, `ass_fontname`, and `ass_bold` to `open_fallback_slug` (`Cairo-Bold.ttf`, `Marhey-Bold.ttf`, `ReemKufi-Bold.ttf`, `Tajawal-Bold.ttf`, `Amiri-Bold.ttf`) so `libass` never falls back to system Arial/DejaVu.

---

## 2. Multi-Domain Matrix (`9` Domains — `<= 2` Arabic Families + 4-Layer Style Lock)

| Domain ID | Arabic / Theme | Design School & 4-Layer Lock | Palette (`bg` / `accent1` / `accent2`) | Font Pairing (`Hook` + `Caption/HUD` + `Latin`) | Energetic Bed |
|---|---|---|---|---|---|
| `psychology` | علم النفس · Tactile Ink-Noir | `dark_mode_oled` (`kinetic` × `retention`) | `#090B10` / `#FF3B5C` / `#F5C542` | `Lalezar` + `Lyon Arabic Display` *(OFL: `Cairo Bold`)* + `Guesswhat` | Dark Kinetic Synth (`112 BPM`, `Dm`) |
| `technology` | التكنولوجيا · Cyber-Grid HUD | `glassmorphism` (`kinetic` × `retention`) | `#050914` / `#00E5FF` / `#7C3AED` | `Changa ExtraBold` + `IBM Plex Sans Arabic` + `Guesswhat` | Future Bass / Tech-House (`128 BPM`, `F#m`) |
| `history` | التاريخ · Parchment & Brass | `editorial_magazine` (`cinematic` × `kinetic`) | `#14100C` / `#D4AF37` / `#B91C1C` | `Reem Kufi Bold` + `El Messiri Bold` + `Guesswhat` | Epic Oud & Percussion (`110 BPM`, `Am`) |
| `society` | المجتمع · Kinetic Press Split | `bento_grid` (`kinetic` × `retention`) | `#0E1116` / `#FF6B35` / `#2EC4B6` | `Cairo Black` + `Tajawal` + `Guesswhat` | Urban Afro-Groove (`122 BPM`, `Gm`) |
| `stories` | القصص · Anamorphic Chiaroscuro | `paper_cutout` (`cinematic` × `mixed_media`) | `#0B090C` / `#F59E0B` / `#EF4444` | `TS Zunburk VF` *(OFL: `Marhey Bold`)* + `El Messiri Bold` + `Guesswhat` | Cinematic Hybrid (`104 BPM`, `Cm`) |
| `economics` | الاقتصاد والمال · Bullion Terminal | `swiss_style` (`kinetic` × `retention`) | `#060D0B` / `#10B981` / `#FBBF24` | `Alexandria Black` + `Vazirmatn` + `Guesswhat` | Trap-Corporate Bass (`126 BPM`, `Em`) |
| `science_cosmos` | العلوم والفضاء · Deep-Space Orbitals | `spatial_ui` (`3d_stylized` × `kinetic`) | `#040711` / `#38BDF8` / `#F472B6` | `Noto Kufi Arabic ExtraBold` + `Readex Pro` + `Guesswhat` | Cosmic Synthwave (`122 BPM`, `Am`) |
| `philosophy_models` | الفلسفة ونماذج القرار · Monolith Grid | `bauhaus_style` (`clean_minimalist` × `kinetic`) | `#101012` / `#EAB308` / `#A855F7` | `Aref Ruqaa Bold` + `Cairo` (`SemiBold/Bold/Black`) + `Guesswhat` | Driving Neoclassical (`106 BPM`, `Dm`) |
| `mystery_forensics` | الألغاز والتحقيقات · Evidence Board | `neo_brutalism` (`mixed_media` × `retention`) | `#0A0808` / `#DC2626` / `#FCD34D` | `Changa ExtraBold` + `Almarai` + `Guesswhat` | Suspense Breakbeat (`118 BPM`, `Fm`) |

---

## 3. Flagship Studio Audio, Cloud Visuals & Vector HUD Compositing

1. **Flagship `Lyria 4` `48kHz` Stems + Interactive Tactile SFX (`scripts/sfx_and_audio_master.py`):**
   - Score real productions with **`Flow Music Lyria 4`** (`48 kHz` 4-way stem split: mute vocals, duck keys under speech) paired with peak-aligned tactile SFX placed within `±1 frame` (`<= 33ms`) and mixed with `amix=normalize=0` (reserve procedural groove synth strictly for offline CI tests).
   - Optional `--vo` branch carves `1.5–3.5 kHz` (`-3.0 dB`) + `-9.5 dB` speech ducking; instrumental mode skips ducking cleanly.
   - **Mandatory FFmpeg 9.0.2 Limit Guard:** `alimiter=limit=0.758:level=false:attack=3:release=50:asc=true` → **`-14.4 LUFS (±0.2 LU)`**, **`TP <= -1.5 dBTP`**, **`LRA 2.0–4.5 LU`**.
2. **Flagship Cloud Visuals (`Google Flow`) + Vector Data HUD Compositing (`scripts/motion_layers.py`):**
   - **Primary Studio Track (`Google Flow` + `Track A` Footage):** Execute cinematic scenes directly on **`Nano Banana 3` 2K + `Omni 1.2 Flash` / `Veo 3.1`** (passing `GATE 1B` phonetic/continuity verification first, then proceeding autonomously on standard single reels without stalling on `GATE 2`; reserve `estimate-gate2` confirmation strictly for abnormal bulk sweeps exceeding `15+` paid video clips) or normalize real local `Track A` clips (`VFR→CFR`, HDR10→SDR `tonemap=hable`, `Scale-to-COVER`, `0.38` dark scrim).
   - **Programmatic Overlay Track (`motion_layers.py`):** Reserve vector HUDs (`Y ∈ [570, 1110]`), counters, and kinetic typography strictly for graphic overlays composited over real or flagship AI footage (never as a primitive substitute for cinema/3D).

---

## 4. Studio CLI & Automated Forensic QA (`scripts/reel_engine.py`, `scripts/audit_reel.py`)

```bash
# 1. Generate a 9-domain production plan JSON
python scripts/reel_engine.py plan --domain economics --out "<SCRATCH>/plan_economics.json"

# 2. Validate GATE 1B + optional bulk-sweep (>15 paid clips) credit estimate
python scripts/reel_engine.py estimate-gate2 --domain psychology --resolution 720p --out "<SCRATCH>/gate2_quote.json"

# 3. Build an offline verification demo reel with HUD & safe-zone overlays (optional --vo, --clips, --debug-safe-zone)
python scripts/reel_engine.py build-demo --domain technology --duration 24 --out "<SCRATCH>/demo_tech"

# 4. Run full studio QA: leak scan, SFNT/libass check, RTL shaping check, pixel safe-zone + LUFS audit, 0.65x phoneme slicer
python scripts/audit_reel.py --leak-scan --check-fonts --check-rtl
python scripts/audit_reel.py --verify-mp4 "<SCRATCH>/demo_tech/demo_master_1080p.mp4" --slice-065x "<SCRATCH>/vo_48k.wav" --out-065x "<SCRATCH>/phoneme_065x"
```

- **4-Step Arabic QA Rule:** Never approve from thumbnails or `1.0x` playback alone — inspect full-resolution rendered frames (`X ∈ [60, 960]`, `Y ∈ [252, 1532]`), verify `ebur128` (`-14.4 LUFS`, `TP <= -1.5 dBTP`), and audit Arabic speech turns at **`0.65x`** (`atempo=0.65`) for stem vowels, `Shadda`, *makhraj*, and zero clipped syllables.
