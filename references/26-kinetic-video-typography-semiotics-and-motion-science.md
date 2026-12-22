# 26 — Kinetic Video Typography Semiotics, Anti-Slab Safe Pockets & HyperFrames Motion Science (`v15.0.0`)

> **العنوان العربي:** علم سيميائية التايبوغرافي الحركي للفيديو، الجيوب البصرية الآمنة (قانون منع اللوح المركزي)، وفيزياء الحركة عبر `HyperFrames` ومحرّك `art_direction_compositor.py`.

This standalone engineering reference establishes the scientific, optical, calligraphic, and motion-physics laws implemented by [`scripts/kinetic_typography_director.py`](../scripts/kinetic_typography_director.py) and rendered in 32-bit `RGBA` by [`scripts/art_direction_compositor.py`](../scripts/art_direction_compositor.py). Every law is 100% project-agnostic, W3C ALREQ compliant, and verified for mobile `9:16` Reels/Shorts/TikTok as well as `16:9` widescreen cinema and broadcast deliverables.

---

## 1. Eye-Tracking & Vertical `9:16` Safe Pockets — The **No Center-Slab Law** (قانون منع اللوح المركزي)

### 1.1 Visual Gaze Physics on Vertical Mobile Feeds
Eye-tracking studies on short-form vertical video (`1080×1920`, `9:16`) show that viewers lock their primary foveal gaze inside the **central optical window (`Y ∈ [35%, 65%]`)** — the exact region where faces, eyes, hand gestures, product hero silhouettes, and culinary steam live.

Parking a persistent opaque or frosted rectangular caption slab (`frosted_glass_pill` / `swiss_editorial_card`) at `Y = 50%–55%` causes **Center-Slab Occlusion (`CENTER_SLAB_OCCLUSION`)**:
- It physically severs subject faces and foreground action in half.
- It visually lowers perceived production value to an auto-captioned slideshow template.
- It creates cognitive friction as the viewer's eyes bounce repeatedly between obscured visual storytelling and rigid container chrome.

### 1.2 Exact Safe-Pocket Coordinate Geometry (`9:16` vs. `16:9`)

| Vertical Zone | `9:16` (`1080×1920`) Ratio & Pixels | `16:9` (`1920×1080`) Ratio & Pixels | Operational Purpose (الغرض التحريري) |
| :--- | :--- | :--- | :--- |
| **Top Platform Dead Zone** | `0.00–0.13` (`0–250 px`) | `0.00–0.08` (`0–86 px`) | Avoid — occupied by status bars, live pills, and navigation tabs. |
| **Micro HUD Callout Band** | `center_y_ratio = 0.18` (`346 px`) | `center_y_ratio = 0.14` (`151 px`) | Tier 3 (`micro_hud_callout`): 1–3 word metric/context pattern interrupts at ~35% & ~68%. |
| **Protected Subject Window** | `0.35–0.65` (`672–1248 px`) | `0.26–0.64` (`281–691 px`) | **NO BODY SLABS ALLOWED.** Reserved strictly for `0.0–2.2s` explosive `hook_burst` (`Y = 0.44` / `0.46`) or brief chapter cards. |
| **Interactive CTA Pocket** | `center_y_ratio = 0.70` (`1344 px`) | `center_y_ratio = 0.74` (`799 px`) | Tier 4 (`interactive_cta_card`): closing payoff & call-to-action above platform captions. |
| **Lower Safe Caption Pocket** | **`center_y_ratio = 0.74` (`1421 px`)** | **`center_y_ratio = 0.78` (`842 px`)** | **Tier 2 (`lower_pocket_caption`)**: default body narration lane using boxless `lower_pocket_halo` or `kinetic_word_pop`. |
| **Bottom Platform Chrome Dead Zone** | `0.82–1.00` (`1574–1920 px`) | `0.88–1.00` (`950–1080 px`) | Avoid — covered by TikTok/Reels/Shorts descriptions, audio marquee, and scrub bars. |
| **Right Engagement Rail (`9:16`)** | `X ∈ [0.86, 1.00]` (`929–1080 px`) | `X ∈ [0.94, 1.00]` | Keep `maxSafeW <= 84%` on `9:16` so like/comment/share buttons never clip trailing Arabic glyphs. |

### 1.3 Automated Anti-Slab Audit Gate (`audit_typography_anti_slab`)
Before rendering any final timeline, run `kinetic_typography_director.py audit` to block three high-frequency failure modes:
1. **`CENTER_SLAB_OCCLUSION` (`-40 pts`):** Body cues (non-hook, non-chapter) using `frosted_glass_pill` or `swiss_editorial_card` inside `0.35 <= y <= 0.65` on `9:16`.
2. **`MONOTONOUS_SINGLE_TEMPLATE` (`-25 pts`):** `>= 6` consecutive cues sharing identical backing mode and vertical coordinate with zero distinct opening `hook_burst` or closing `interactive_cta_card` / `micro_hud_callout`.
3. **`FONT_MOOD_MISMATCH` (`-25 pts`):** Neutral corporate `Cairo` (or generic system sans) assigned as `hook_font` on expressive `festive_street_energetic` or `editorial_luxury_heritage` productions.

---

## 2. Arabic Calligraphic & Emotional Semiotics Mapped to the 68-Entry Vault (سيميائية الخط العربي العاطفية)

Typography communicates emotional genre within **50 milliseconds** — before the viewer consciously reads the first syllable. Pairing a festive street culinary reel with neutral corporate `Cairo` creates immediate semiotic dissonance; conversely, pairing a formal investigative documentary with bouncy brush display undermines journalistic credibility.

### 2.1 Four Calligraphic Lineages in the 68-Entry Arabic Studio Vault (`resources/arabic-studio/font_registry.json`)

| Calligraphic Pillar (المدرسة الخطية) | Emotional Semiotics | Representative Vault Families (68 Entries / 40 Families) | Optimal Video Domain |
| :--- | :--- | :--- | :--- |
| **Display / Rounded / Poster Ruqah** | Joyful, kinetic, loud, tactile, approachable, viral energy | `Marhey`, `Rakkas`, `Lalezar`, `Baloo Bhaijaan 2`, `Changa`, `TS Zunburk VF`, `Khalid Art bold` | Festivals, street food, night markets, creator challenges, viral hooks |
| **Neo-Kufi & Geometric Sans** | Engineered, architectural, crisp, contemporary, high-tech | `Alexandria`, `Kufam`, `Cairo`, `IBM Plex Sans Arabic`, `Readex Pro`, `Tajawal`, `Mada`, `Vazirmatn`, `Almarai`, `Noto Kufi Arabic`, `Reem Kufi` | SaaS launches, tech explainers, commercial specs, modern interfaces |
| **Ruqaa & Nastaliq Calligraphic** | Handwritten intimacy, poetic elegance, sculpted luxury, heritage | `Aref Ruqaa`, `Gulzar`, `(A) Arslan Wessam A`, `Urdu Typesetting`, `Tasees Regular` | Luxury branding, poetry/elegy, heritage storytelling, artisan cinema |
| **Classical & Editorial Naskh** | Authoritative, trustworthy, deeply legible with full diacritics (`Tashkeel`) | `El Messiri`, `Amiri`, `Scheherazade New`, `Noto Naskh Arabic`, `Harmattan`, `Markazi Text`, `Lyon Arabic`, `DecoType Naskh` family | Documentaries, academic lectures, journalism, literary narration |

### 2.2 The 5 Operational Semiotic Tracks (`ARABIC_TYPE_SEMIOTICS_MATRIX`)

| Track ID | Arabic Label | Hook Display Fonts (`HOOK_FONT`) | Body Caption Fonts (`CAP_FONT`) | Default Body Mode | Hook Mode (`0–2.2s`) | `HERO_SCALE` |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **`festive_street_energetic`** | الاحتفالي والشارع الحيوي | `Marhey`, `Rakkas`, `Lalezar`, `Baloo Bhaijaan 2` | `Tajawal`, `Readex Pro`, `Changa` | `lower_pocket_halo` | `festival_display_burst` | `1.28` |
| **`modern_tech_commercial`** | التقني والتجاري العصري | `Alexandria`, `Kufam`, `Cairo` | `IBM Plex Sans Arabic`, `Tajawal`, `Mada` | `kinetic_word_pop` | `festival_display_burst` | `1.22` |
| **`editorial_luxury_heritage`** | الفخامة والتراث والشاعرية | `Aref Ruqaa`, `Gulzar`, `El Messiri` | `Scheherazade New`, `Amiri`, `Harmattan` | `boxless_feathered_scrim` | `boxless_feathered_scrim` | `1.30` |
| **`documentary_trusted`** | الوثائقي والأكاديمي الموثوق | `El Messiri`, `Amiri`, `Noto Kufi Arabic` | `Noto Naskh Arabic`, `Harmattan`, `IBM Plex Sans Arabic` | `swiss_editorial_card` | `swiss_editorial_card` | `1.18` |
| **`youth_pop_vlog`** | الشبابي ومقابلات الشارع | `Rakkas`, `Changa`, `Lemonada`, `Marhey` | `Tajawal`, `Readex Pro`, `Cairo` | `kinetic_word_pop` | `festival_display_burst` | `1.26` |

### 2.3 Hard Arabic Typographic Integrity Guardrails
- **Maximum 2 Arabic Families per Video:** Combine exactly `1` expressive `HOOK_FONT` (used on hooks, climaxes, and hero words) + `1` ultra-legible `CAP_FONT` (used on companion narration words), plus optional `Space Grotesk` / `JetBrains Mono` strictly inside `<bdi dir="ltr">` tags for equations and Latin metrics.
- **Zero Letter-Spacing & Zero Character Splitting:** Always lock `letter-spacing: 0` and `font-feature-settings: "liga" 1, "calt" 1`. Never animate Arabic by splitting text into per-character DOM spans (destroys cursive `init/medi/fina` joining); animate strictly at whole-word or clip-mask level.
- **Optical x-Height & `Aref Ruqaa` Guard:** Naskh/Ruqaa faces (`Scheherazade New`, `Gulzar`, `Amiri`, `Aref Ruqaa`, `Harmattan`) carry smaller optical x-heights than geometric faces — `art_direction_compositor.py` automatically boosts them by `1.12x–1.18x`, and single-weight display faces (`Rakkas`, `Lalezar`, `Gulzar`) are embedded at both native weight `400` and `700` so Chromium Canvas2D never silently falls back to system fonts.

---

## 3. Optical Legibility Without Heavy Slabs & Mobile Dot (`Nuqta`) Survival (الوضوح البصري بلا صناديق ثقيلة)

### 3.1 Three Native Boxless & Micro-Accent Backing Modes (`art_direction_compositor.py`)

1. **`lower_pocket_halo` (الهالة السفلية الناعمة):**
   - `glass_rect = null` — zero box edges, zero frame borders.
   - Paints a wide, full-bleed feathered lower floor gradient (`rgba(6,8,14,0.0)` → `0.32` → `0.44` → `0.0`) that dissolves imperceptibly into footage shadows.
   - Wraps every glyph in a **rounded outer charcoal contour** (`ctx.lineJoin = "round"`, `ctx.lineCap = "round"`, `ctx.miterLimit = 2`, `lineWidth = max(6, round(fontPx * 0.16))`, `strokeStyle = "rgba(8,10,16,0.94)"`) painted *behind* the fill, followed by a clean drop shadow (`shadowBlur = 14`, `offsetY = 4`) and warm luminous gold gradient on `wm.isHero`.
2. **`festival_display_burst` (انفجار العنوان الاحتفالي):**
   - `glass_rect = null` — anchors at `Y = 0.44` (`9:16`) / `0.46` (`16:9`) strictly when `is_hook` or `is_climax`, and drops cleanly to `Y = 0.74` / `0.78` on regular cues.
   - Combines a soft radial warm accent glow (`amber` + `coral` halo), heavy rounded charcoal contour (`lineWidth = max(8, round(fontPx * 0.18))`), `HOOK_FONT` hero scaling, and a vibrant slightly angled (`-1.26°`) golden-coral accent underline bar cleanly below the text block.
3. **`kinetic_word_pop` (كبسولة الكلمة النشطة الحركية):**
   - `glass_rect = null` — eliminates full-sentence boxes completely.
   - Applies a clean rounded optical stroke (`lineWidth = max(5, round(fontPx * 0.13))`) to all companion words while wrapping **strictly the single active or hero word** in a crisp rounded accent capsule (`border-radius: 18px`, `2.2px` accent border, warm translucent fill).

### 3.2 Mobile Video Compression & Arabic Dot (`Nuqta` / النقاط) Survival Law
Social platforms re-encode uploads to **4:2:0 chroma-subsampled H.264/HEVC** at `2–6 Mbps`. Arabic relies heavily on closely spaced diacritical dots (`ب ت ث ن ي ق ف`) that blur together if rendered carelessly:
- **Never use default sharp `miter` joins on strokes:** Miter joins shoot jagged spikes out of `س`, `ش`, `ك`, and `لا` vertices and swallow nearby dots. Always enforce `lineJoin = "round"` + `miterLimit = 2` (Canvas2D) and `paint-order: stroke fill` (CSS).
- **Preserve Open Counters & Dot Separation:** On `1080p` mobile video, keep body captions `>= 64 px` (`>= 74 px` preferred on `9:16`) with generous `line-height: 1.48` so descenders (`ر و ي م`) never collide with the next line's upper dots (`ت ث ق`).
- **Avoid Pure Saturated Red/Blue Text on Dark Footage:** Under 4:2:0 subsampling, chroma resolution is quartered horizontally and vertically. Anchor letterform legibility in **high luminance contrast (`L* >= 92` warm ivory/white fill over `L* <= 8` dark charcoal contour)** and reserve saturated hues (`#FFB830`, `#FF5E5B`, `#38BDF8`) for hero accents and luminous glows where luminance stays high.

---

## 4. Kinetic Motion Physics & 4-Tier Timeline Rhythm (فيزياء الحركة وإيقاع التايبوغرافي)

### 4.1 Perceptual Motion Laws
- **Ease-Out Deceleration (`cubic-bezier(0.16, 1, 0.3, 1)`):** Words burst into the frame with immediate velocity and glide smoothly to rest over `220–320 ms`, mirroring natural human eye saccade deceleration. Avoid linear easing (feels robotic) or excessive spring overshoot on multi-word Arabic lines (hinders reading speed).
- **Cognitive Chunking (`2–4` Words per Card):** Respect Inverse Cognitive Load (`160–190 WPM`, `12–15 Arabic chars/s`). Short 2–4 word chunks let viewers absorb text peripherally in `< 450 ms` while staying immersed in the footage.
- **`1.8x–2.2x` Hero Word Visual Contrast:** Combine scale contrast (`HERO_SCALE = 1.22–1.30`), semiotic font switching (`HOOK_FONT` on hero words vs. `CAP_FONT` on companions), and warm luminance accenting so the viewer's eye locks immediately onto the emotional anchor word without scanning linearly.

### 4.2 Four-Tier Typographic Rhythm Architecture (Anti-Monotony System)

| Tier | Timeline Slot | Vertical Anchor (`9:16`) | Backing Mode | Font Role | Function |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **1. `hook_burst`** | `0.0–2.2s` (Shot 0) | `0.44` (Center Burst) | `festival_display_burst` (or track `hook_mode`) | `HOOK_FONT` | Stops the scroll in under 1.5s, then exits cleanly to clear the subject. |
| **2. `lower_pocket_caption`** | Main narrative beats | `0.74` (Lower Safe Pocket) | `lower_pocket_halo` / `kinetic_word_pop` / `boxless_feathered_scrim` | `CAP_FONT` + `HOOK_FONT` hero word | Sustains effortless reading without touching faces or action. |
| **3. `micro_hud_callout`** | Mid-reel re-hooks (~35% & ~68%) | `0.18` (Top Safe Band) | `kinetic_word_pop` / `swiss_editorial_card` | `CAP_FONT` (compact 1–3 words) | Resets visual attention and surfaces quick stats, prices, or chapter tags. |
| **4. `interactive_cta_card`** | Closing beat (Final shot) | `0.70` (Above UI Chrome) | `festival_display_burst` / track default | `HOOK_FONT` | Delivers memorable payoff and viewer interaction prompt. |

---

## 5. Executable Workflows (`HyperFrames` + `kinetic_typography_director.py` + `art_direction_compositor.py`)

### 5.1 CLI Quickstart (Route, Audit & HyperFrames Preset Export)
```bash
# 1. Auto-route an Arabic or English brief to its semiotic track + 4-tier schedule + HyperFrames CSS
python scripts/kinetic_typography_director.py route "مهرجان طعام الشارع والبازار الليلي" --format 9:16 --shots 12 --hook "أقوى نكهة في الشارع"

# 2. Audit an existing timeline JSON against CENTER_SLAB_OCCLUSION, MONOTONOUS_SINGLE_TEMPLATE & FONT_MOOD_MISMATCH
python scripts/kinetic_typography_director.py audit --cues-json out/cues.json --backing-mode frosted_glass_pill --aspect-ratio 9:16 --caption-font Cairo --hook-font Cairo --genre festive_street_energetic

# 3. Export a standalone W3C-safe HyperFrames HTML/CSS kinetic caption snippet directly
python scripts/kinetic_typography_director.py hyperframes-preset --genre festive_street_energetic --format 9:16 --raw > out/kinetic_captions.html
```

### 5.2 Python Pipeline: Connecting `kinetic_typography_director.py` → `art_direction_compositor.py`
```python
from pathlib import Path
import art_direction_compositor as adc
import kinetic_typography_director as ktd

# Step 1: Compile semiotic typography plan (auto-routes genre & enforces No Center-Slab Law)
plan = ktd.plan_kinetic_video_typography(
    "تغطية مهرجان طعام الشارع والبازار الليلي بحماس",
    target_format="9:16",
    shot_count=8,
    hook_text="أقوى نكهة في الشارع",
)

# Step 2: Build per-cue timeline honoring 4-tier rhythm overrides
cues = [
    {
        "text": "أقوى نكهة في الشارع",
        "start_s": 0.0,
        "end_s": 2.1,
        "is_hook": True,
        "is_climax": True,
        "backing_mode": plan["hook_mode"],             # "festival_display_burst"
        "center_y_ratio": plan["hook_center_y_ratio"], # 0.44 (0-2.2s hook window)
    },
    {
        "text": "روائح التوابل تملأ الأجواء",
        "start_s": 2.2,
        "end_s": 4.8,
        "is_hook": False,
        "backing_mode": plan["backing_mode"],          # "lower_pocket_halo"
        "center_y_ratio": plan["body_center_y_ratio"], # 0.74 (lower safe pocket)
    },
]

# Step 3: Gate-check with Anti-Slab Auditor before rendering
audit = ktd.audit_typography_anti_slab(
    cues,
    backing_mode=plan["backing_mode"],
    aspect_ratio="9:16",
    caption_font=plan["fonts"]["body_font"],
    hook_font=plan["fonts"]["hook_font"],
    genre=plan["genre"],
)
assert audit["passed"], audit["violations"]

# Step 4: Render 32-bit transparent RGBA PNG overlays with base64-embedded HOOK_FONT + CAP_FONT
pack = adc.render_rgba_overlay_pack(
    width=1080,
    height=1920,
    out_dir=Path("out/rgba_kinetic"),
    cues=cues,
    theme={
        "backing_mode": plan["backing_mode"],
        "hero_scale": plan["hero_scale"],
        "hero_accent_hex": plan["palette"]["hero_accent"],
        "hero_top_hex": plan["palette"]["hero_top"],
        "companion_hex": plan["palette"]["primary_text"],
    },
    caption_font_family=plan["fonts"]["body_font"],
    hook_font_family=plan["fonts"]["hook_font"],
    fonts_dir=Path("resources/arabic-studio"),
    backing_mode=plan["backing_mode"],
    progressive_word_reveal=True,
)
```

### 5.3 HyperFrames CSS Invariants Checklist
When rendering HTML/CSS directly inside `HyperFrames` or headless Chromium:
- Set `direction: rtl; unicode-bidi: isolate; letter-spacing: 0; font-feature-settings: "liga" 1, "calt" 1;` on the stage container.
- Always pair `-webkit-text-stroke` with `paint-order: stroke fill;` so the outer dark contour expands *outward* rather than eroding thin Arabic inner counters.
- Animate via GPU-composited `transform: translate3d(...) scale(...)` and `opacity` using `cubic-bezier(0.16, 1, 0.3, 1)` on whole-word `<span class="cf-word">` elements — never layout-thrashing `top`/`margin` or character-split spans.
- Include `@media (prefers-reduced-motion: reduce)` so accessibility tools receive static clean frames.
