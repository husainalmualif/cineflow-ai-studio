# Prompt Recipes, Audio Mastering & FFmpeg Safe-Zone Pipelines (`psychological-metaphor-reels` `v2.0.0`)

All recipes below enforce the **v2.0.0 Cross-Platform Safe Zones** (`1080×1920`, optical center `X=510`, text box `X ∈ [105, 915]`, Hook `Y ∈ [276, 560]`, Focal Stage `Y ∈ [570, 1110]`, Captions `Y ∈ [1130, 1480]`), **zero hardcoded user paths** (use `<FONTS_DIR>`, `<SCRATCH>`, `<WORKSPACE>`), and **`GATE 2` hard credit protection**.

---

## 1. `Nano Banana 3` (`2K`, `9:16`) Safe-Zone Visual Plate Formula

Use `Nano Banana 3` at `0` video credits to generate static domain backdrops or focal illustrations that leave clean contrast pockets for `118–156px` Hook titles (`Y: 276..560`) and `106–136px` Burst captions (`Y: 1130..1480`):

```text
Vertical 9:16 full-bleed borderless editorial composition on [DOMAIN_SURFACE — e.g., dark ink-noir charcoal paper #090B10 | cyber-grid obsidian #050914 | archival sepia parchment #14100C], heavy radial edge vignette toward #050507. Place the focal visual subject strictly inside the middle band (vertical middle third) with generous uncluttered dark breathing space in the upper third (for title overlay) and lower third (for subtitles): [CONCRETE DOMAIN SUBJECT — e.g., glowing neural prism split into two halves / isometric financial bullion vault with ascending emerald light beam / archival brass astrolabe on worn parchment]. High-contrast chiaroscuro lighting, primary accent [ACCENT_1] and secondary highlight [ACCENT_2], zero letters, zero numbers, zero watermarks anywhere in the artwork.
```

---

## 2. `Omni 1.2 Flash` (`Track B` Flagship Cloud Video Clips — `GATE 1B` Quality-Verified)

Always validate `GATE 1B` shot feasibility (`scripts/reel_engine.py estimate-gate2` for continuity & bulk budgeting) before rolling video, then proceed autonomously on standard single reels without stalling on `GATE 2` (reserve explicit user approval strictly for abnormal bulk sweeps exceeding `15+` paid video clips).

### 2.1 `GATE 1B` Shot-Feasibility Rules
1. **Arabic Speech Rate:** `<= 2.0` dialect Arabic words/sec; `>= 5.0s` clip duration floor for `6–9` spoken words.
2. **Prop Action Budget:** `<= 2` distinct prop/hand actions per shot.
3. **2K Scale Consistency:** `<= 8%` character height/scale drift against anchored `Nano Banana 3` keyframes.
4. **Cause #8 Positive-Token Emitter Guard:** Describe the extinguished/unlit physical state positively (`"a completely dark, cold, unlit metal surface"`), **never** negative phrases (`"no flame / zero fire"`).

### 2.2 `GATE 2` Exact `Omni 1.2 Flash` Credit Estimator
| Resolution | `3s..10s` Rate | `11s..15s` Rate | Upscale (`<= 10s`) |
|---|---|---|---|
| **`360p`** | `1 cr/s` | `10 + 2 × (dur - 10) cr` | `0 cr` |
| **`720p`** | `3 cr/s` | `30 + 6 × (dur - 10) cr` | `0 cr` |

### 2.3 Safe-Zone-Locked `Omni 1.2 Flash` Prompt Formula (`3s–5s` Beats)
```text
In a single unbroken scene, no scene cuts: [CONTINUOUS CAMERA MOTION — slow hypnotic push-in | smooth orbital arc | subtle parallax glide] inside [DOMAIN_WORLD], keeping focal subject anchored cleanly in the central vertical band with uncluttered dark upper and lower zones. [SINGLE ACTION <= 2 PROP MOVES — e.g., emerald data filaments pulse quietly across the dark glass monolith as fine dust motes drift through a single rim light]. Smooth 30fps motion, completely unlit dark ambient margins, silent visual plate with soft low room tone only. Full-bleed borderless frame, zero on-screen text.
```

---

## 3. `Lyria 4` (`lyria-4`, `48 kHz WAV`) Energetic `98–138 BPM` Recipes

`v2.0.0` shifts away from `72–82 BPM` passive ambient drones toward **`98–138 BPM`** rhythmic momentum with brief **`0.5s–0.85s` tactical drops** at Act boundaries (`Producer settings -> Memories: OFF`, `Instrumental only, no vocals`, `800Hz–3.5kHz` midrange carved clean for voiceover).

### 3.1 Master Template (`98–138 BPM`)
```text
Instrumental only, no vocals, no lead melody soloists. [DOMAIN_GENRE — e.g., Driving dark kinetic synth-pulse | Future bass tech-house | Epic hybrid oud and frame-drum percussion | Urban afro-groove funk bass | High-stakes trap-corporate bass | Uplifting cosmic synthwave | Minimalist staccato neoclassical | Dark investigative breakbeat] at [BPM: 98-138] BPM in [KEY]. Punchy low-end sub-pulse, crisp rhythmic percussion, tactile texture, and open 800Hz-3.5kHz midrange pocket carved clear for baritone Arabic narration.
[0:00 - 0:04.5] Intro: Immediate energetic pulse building hook tension.
[0:04.5 - 0:05.2] Tactical Drop: Sudden tight 0.65s mute/breath with single deep sub-bass hit.
[0:05.2 - 0:42] Drive: Locked rhythmic groove with escalating percussive layers per 8-bar phrase.
[0:42 - 0:52] Outro: Clean harmonic turnaround resolving back onto Beat 1 for seamless loop.
```

### 3.2 Domain Presets Quick Reference
| Domain | Genre | BPM | Key |
|---|---|---|---|
| `psychology` | Dark Kinetic Synth-Pulse | `112` | `D minor` |
| `technology` | Future Bass / Tech-House Pulse | `128` | `F# minor` |
| `history` | Epic Hybrid Percussion & Oud-Strings | `110` | `A minor (Bayati)` |
| `society` | Urban Afro-Groove / Funk Bass | `122` | `G minor` |
| `stories` | Cinematic Trailer Hybrid | `104` | `C minor` |
| `economics` | High-Stakes Trap-Corporate / Driving Bass | `126` | `E minor` |
| `science_cosmos` | Uplifting Synthwave / Cosmic Arpeggio | `122` | `A minor` |
| `philosophy_models` | Minimalist Driving Neoclassical | `106` | `D minor` |
| `mystery_forensics` | Dark Investigation Suspense Breakbeat | `118` | `F minor` |

---

## 4. `Track A` Local Video Clip Normalization + Contrast Scrim

Normalize phone/stock `Track A` short clips (`1.4s–2.6s` ASL) to **`1080×1920`, CFR `30fps`, `bt709` SDR**, stripping or ducking `-20 dB` raw audio and adding a `0.38` dark contrast scrim so `>= 104px` Arabic typography reads cleanly:

```bash
# Convert VFR / 10-bit HDR10/HLG clip -> 1080x1920 CFR 30fps BT.709 SDR + dark contrast scrim
ffmpeg -y -i raw_clip.mp4 -t 2.2 -an \
  -vf "fps=30,zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,drawbox=x=0:y=0:w=1080:h=1920:color=black@0.38:t=fill" \
  -r 30 -fps_mode cfr -c:v libx264 -crf 17 -pix_fmt yuv420p normalized_clip_30fps.mp4
```

*(For SDR-only inputs, omit `zscale`/`tonemap=hable` and keep `fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.06:saturation=0.92,drawbox=x=0:y=0:w=1080:h=1920:color=black@0.38:t=fill,format=yuv420p`.)*

---

## 5. Safe-Zone `.ass` + `alimiter=level=false` `-14.4 LUFS` Master Pipeline

### 5.1 Safe-Zone `.ass` Header & Rules (`PlayResX: 1080`, `PlayResY: 1920`)
- **Optical Safe Center:** `\pos(510, y)` (`MarginL=105`, `MarginR=165`, `Alignment=5`).
- **Zones:** Hook `\pos(510, 410)` (`Y ∈ [276, 560]`, `132–156px`); Burst Captions `\pos(510, 1310)` (`Y ∈ [1130, 1480]`, `106–136px`, hard floor `>= 104px`); Tactical Center-Drop `\pos(510, 950)` (`Y ∈ [820, 1080]`, black-void frames only).
- **RTL Integrity:** Pre-split explicit `\N` (`1–3` Arabic words/line, `<= 14` chars/line, max `2` lines), wrap every line in `RLE (\u202B) ... PDF (\u202C)`, zero mid-line color tag switches, `Aref Ruqaa` `ة` ZWJ (`\u200D`), `TS Zunburk VF` `-ين` guard, and `—` → `·` / `|`.

### 5.2 Mastering Command (VO-Present Mode vs. Instrumental/Procedural Mode)

**Mandatory FFmpeg 9.0.2 `alimiter` Flag:** Always pass **`level=false`** (`alimiter=limit=0.758:level=false:attack=3:release=50:asc=true`). Without `level=false`, FFmpeg's `alimiter` injects `+2.41 dB` auto-gain and breaks `-1.5 dBTP` compliance!

```bash
# VO-Present Mode: 1.5-3.5kHz -3dB voice pocket + -9.5dB ducking + amix=normalize=0 + exact gain + alimiter(level=false)
# (Calculate exact linear_gain from Pass-1 `ebur128=peak=true` to hit -14.4 LUFS before alimiter)
ffmpeg -y -i visual_plate_30fps.mp4 -i vo_48k.wav -i bgm_sfx_mix_48k.wav \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920:flags=lanczos,vignette=angle=PI/3.6,\
    ass=safe_zone_captions.ass:fontsdir=<FONTS_DIR>,format=yuv420p[vout];\
    [1:a]aresample=48000,highpass=f=75,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=180[vo];\
    [2:a]aresample=48000,equalizer=f=2400:width_type=o:width=1.2:g=-3.0[bgm_eq];\
    [bgm_eq][vo]sidechaincompress=threshold=0.02:ratio=4.5:attack=15:release=220:makeup=1[bgm_ducked];\
    [vo][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,\
    volume=<LINEAR_GAIN_TO_-14.4_LUFS>,\
    alimiter=limit=0.758:level=false:attack=3:release=50:asc=true[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -profile:v high -level:v 4.2 -crf 17 -preset slow \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 master_reel_1080p.mp4
```

*(In **Instrumental / Procedural Demo Mode** with no `--vo`, drop `[1:a]`, `[bgm_eq]`, and `sidechaincompress`; feed `[bgm_sfx_mix_48k]` directly into `volume=<LINEAR_GAIN_TO_-14.4_LUFS>,alimiter=limit=0.758:level=false:attack=3:release=50:asc=true`.)*

---

## 6. `0.65x` Phoneme Microscope & Automated QA CLI

```bash
# 1. Verify audio loudness (-14.4 LUFS +/- 0.2, TP <= -1.5 dBTP)
ffmpeg -hide_banner -i master_reel_1080p.mp4 -af ebur128=peak=true -f null -

# 2. Slice Arabic voiceover turns at 0.65x speed (atempo=0.65) for forensic phoneme check
ffmpeg -y -i vo_48k.wav -ss 0.0 -t 5.5 -af "atempo=0.65" -ar 48000 "<SCRATCH>/turn1_065x.wav"

# 3. Run automated studio QA (leak scan, 43-font vault check, MP4 pixel safe-zone + LUFS, 0.65x slicer)
python scripts/audit_reel.py --leak-scan --check-fonts
python scripts/audit_reel.py --verify-mp4 "<SCRATCH>/master_reel_1080p.mp4" --slice-065x "<SCRATCH>/vo_48k.wav" --out-065x "<SCRATCH>/phoneme_065x"
```
