# 46 — Omni-Cinema, 3D/2D Animation, Hyper-Realism, 12-VFX Illusions, Sci-Fi, Mythological & Monumental Epic Directing (`v21.1.0`)

This reference governs **`route_21_omni_cinema_vfx_and_epic_film`**, backed deterministically by [`scripts/omni_cinema_vfx_and_genre_director.py`](../scripts/omni_cinema_vfx_and_genre_director.py), [`resources/cinema_genres_vfx_and_animation_registry.json`](../resources/cinema_genres_vfx_and_animation_registry.json), and CLI subcommand `python scripts/lint_package.py cinema-vfx-direct`, scoped to isolated Router **Profiles `02`, `07`, `08`, and `12`** while keeping `mcp/craft_stdio_server.py` frozen at **`61` MCP tools** (`0%` MCP token bloat).

---

## 1. The 8-Pillar Omni-Cinema Directing Matrix

Every film request—whether pure or hybrid (e.g., *3D Sci-Fi Epic*, *2D Mythological Anime*, *Hyper-Realistic VFX Thriller*)—is decomposed into a **Primary Pillar**, a **Resolved Visual Medium**, and **Compound Secondary Pillars**:

| # | Pillar ID | Arabic Trigger Domain | Frame & Color Physics | Core Visual & Material Laws |
|:-:|---|---|---|---|
| 1 | `3d_feature_animation` | **ثري دي** (`3D Feature & Stylized Animation`) | `24fps`, `180°` shutter, `AgX` (`Blender 5.2/5.3 EEVEE / Cycles`) | Physically based roughness contrast, warm subsurface scattering (`SSS`) on ears/noses/fingers, micro-displacement fabric weave, 12 Disney/Pixar animation principles (anticipation, squash-and-stretch volume lock, follow-through), 4-view `Nano Banana 3` `2K` turnaround sheet before `Flow Ingredients`. |
| 2 | `2d_cel_and_anime_cinema` | **تو دي / أنمي** (`2D Cel, Sakuga & Ink Cinema`) | `24fps` master multi-plane camera pan + **`12fps` ("on Twos") / `8fps`** character pose holds (**NEVER** AI-interpolate to `60fps`!) | Variable-pressure `G-Pen` / Sumi-e ink tapers, hard 2-step cel shadows (`Toon BSDF` / `Grease Pencil 3` / `ArtCraft AniCraft`), `2–3` frame hand-drawn directional smears, `1–2` frame high-contrast black-and-white **Impact Frames** on peak strikes, subtle `7Hz` hand-inked line-boil. |
| 3 | `hyper_real_live_action` | **واقعية** (`Hyper-Realistic Photoreal Live-Action`) | `24fps`, `180°` shutter (`1/48s` natural motion blur), `BT.709 / DaVinci Wide Gamut` | Asymmetric epidermal skin pores, vellus peach-fuzz rim catch, wet corneal tear-meniscus catchlights, gravity-creased lived-in fabrics, surface dust/patina, strictly motivated practical light falloff (zero unmotivated beauty-fill or waxy CGI sheen), strict 2-hand anatomy & `180°` eye-line lock. |
| 4 | `auteur_theatrical_cinema` | **سينمائية** (`Auteur Theatrical Cinema`) | `2.39:1` Anamorphic Scope (`2048×858`), `16:9` (`1920×1080`), or `9:16` (`X[90..930], Y[240..1500]`) | Chiaroscuro `8:1` negative-fill contrast, oval bokeh depth separation (expressed via visual physics—zero raw focal-mm/f-stop strings), Murch Rule of Six (`51% Emotion > 23% Story > 10% Rhythm > 7% Eye-Trace`), `85–95%` invisible `Hard / J / L` cuts, `33×33×33` `.cube` 3D LUT + 7-Node CST. |
| 5 | `vfx_illusions_and_compositing` | **خدع بصرية** (`VFX, Optical Illusions & Compositing`) | `24fps` plate + silent `3–5s` `NB3 2K Start->End Frames` VFX bridges + `32-bit RGBA` compositing | Interactive colored light-wrap from energy/fire/portals onto skin and wet ground, matched grain/black-levels/defocus across CG passes, **`<= 3` simultaneous VFX layers ceiling**, spill-free `#1E40AF` cobalt / `#FF00FF` matte extraction & `Blender Cryptomatte`. |
| 6 | `scifi_and_futuristic_worlds` | **خيال علمي** (`Science Fiction & Futuristic Worlds`) | `24fps`, `2.39:1` or `16:9`, `crimson_storm_anamorphic` / bioluminescent teal-amber | Brushed anodized titanium, micro-scratched polycarbonate visors, rain-slicked asphalt specular reflections, hard vacuum acoustics (muffled hull conduction vs zero external air sound in space), **Relational Megastructure Scale**, post-composited `32-bit RGBA` `<bdi dir="ltr">` telemetry HUDs, `Lyria 4` analog poly-synth pulse (`CS-80` brass + sub-drop). |
| 7 | `mythological_and_legendary_fantasy` | **أسطورية** (`Mythological & Legendary Fantasy`) | `24fps`, `golden_desert_epic` / `obsidian_amber_sanctuary`, `CLASSICAL_FUSHA` (`>= 0.85` Tashkeel) | Chiseled weathered basalt, oxidized verdigris bronze, hammered gold leaf, frayed raw linen (zero glossy plastic video-game armor), grounded creature mass & wing-downwash dust physics, crepuscular godrays through incense/mist, calligraphic borderless titles (`Scheherazade New` / `Reem Kufi` / `Amiri`), `Lyria 4` Maqam `Hijaz` / `Saba` / `Bayati` modal score (`Ney`, `Oud`, frame drums). |
| 8 | `monumental_epic_spectacle` | **ملحمية** (`Monumental Epic & Large-Scale Spectacle`) | `24fps`, `2.39:1` Scope (`1.85:1` IMAX / `9:16` Vertical Cinema), `-14.0 LUFS` (`<= -1.5 dBTP`) | **3-Plane Anti-Crowd-Melt Staging**, low-horizon heroic framing (`bottom 28%` horizon), sweeping crane-to-intimate close-up contrast, **4-Act Epic Halving Rhythm Ladder** culminating in a **`1.5s` Acoustic Silence Drop** right before the downbeat climax impact. |

---

## 2. The 12 Deterministic VFX & Optical Illusion Blueprints

| Code | VFX Trick | Execution Method (`Google Flow` + `Blender 5.2/5.3` + `DaVinci Resolve`) | Layers |
|---|---|---|:-:|
| `VFX_01` | **Invisible Whip-Pan & Foreground Occlusion Wipe** | End Shot A with foreground pillar/cloak filling `100%` of frame for `3f` in directional motion blur; start Shot B emerging at matched pixel velocity + peak whoosh transient. | `1` |
| `VFX_02` | **Seamless Start-to-End Material Morph (`NB3 2K`)** | Lock camera composition in `KF1` & `KF2` (`<= 8%` scale drift), swap material state (living hero -> carved obsidian statue), roll **silent `3–4s` Flow `Frames`** bridge. | `2` |
| `VFX_03` | **Frozen-Time Orbital Bullet-Time (`1000fps` Parallax)** | Hold rain droplets, sparks, and cloth mid-air while smooth `90°` dolly arc orbits hero (`4–5s` silent `Ingredients`/`Frames`) + sub-bass time-dilation drop. | `2` |
| `VFX_04` | **Dimensional Portal & Mirror World Transition** | Anchor glowing threshold casting interactive rim light on hero (`KF1`) -> step across boundary into contrasting biome (`KF2`) via silent `Frames` + luma-matte edge glow. | `3` |
| `VFX_05` | **Zero-Gravity Suspension & Debris Inertia** | Constant-velocity rotational drift without floor bounce; secondary droplets/tools float across foreground parallax planes. | `2` |
| `VFX_06` | **Forced-Perspective & Relational Titan Scale** | Never write `huge/giant/colossal`! Anchor colossal entity behind crisp foreground doorframe/shoulder silhouette with `0.2°/s` atmospheric haze separation. | `2` |
| `VFX_07` | **Spill-Free Cobalt/Magenta Matte & `Cryptomatte` Composite** | Key non-human tone (`#1E40AF` cobalt for warm skin/gold; `#FF00FF` magenta for cool props) or render `Blender 5.2/5.3` `EXR Cryptomatte` + edge color-wrap. | `3` |
| `VFX_08` | **2-Beat Architectural Fracture & Dust Shockwave** | Beat 1 (`3s` silent `Frames`): intact structure -> radial fracture + initial dust burst. Beat 2 (`4s` `Ingredients`): hero shields face as volumetric dust shockwave sweeps past lens. | `3` |
| `VFX_09` | **Locked-Plate Multi-Clone Interaction** | Static tripod world plate (`0°` pan/tilt) across Takes A/B/C in distinct screen thirds (`X: 0–35%`, `35–68%`, `68–100%`), feathered soft-mask composite + clean room-tone. | `2` |
| `VFX_10` | **Infinite Cosmic-to-Cellular Scale Zoom** | Anchor `3` concentric `NB3 2K` plates at `4x` scale intervals -> `2s` silent `Frames` bridges -> exponential `Cut-the-Curve` zoom match in Resolve/HyperFrames. | `2` |
| `VFX_11` | **Diegetic Hologram & Volumetric Light-Wrap** | Shoot actor with real cyan/amber practical bounce on fingers & eyes; composite `32-bit RGBA` HarfBuzz / `<bdi dir="ltr">` vector hologram (`Screen`/`Add` + subtle scanlines) in post. | `3` |
| `VFX_12` | **Chrono-Entropy Time-Reversal (`setpts` / Reverse Frames)** | Swap `KF2 -> KF1` in silent `Frames` (shattered shards rising back into intact crystal) or reverse high-bitrate intra-frame plate + reversed reverb swell. | `2` |

---

## 3. Iron Laws of Generative Cinema & VFX Continuity

1. **Voice-Consistency vs. VFX `Frames` Separation Law:**
   - In Google Flow (`https://flow.google.com/`), `Frames` (`Start -> End`) mode disables `@Character` voice conditioning.
   - **Rule:** Keep `100%` of visible speaking dialogue shots inside **`Flow Ingredients` / `Omni Extend`** (`flow-ingredients-to-video`). Isolate heavy VFX morphs, portals, and fractures into **`2.5–5.0s` SILENT `Frames` bridges** on `OTIO Track V2`, bridged by `J/L` dialogue pre-laps or `AI Studio Gemini 3.8 Flash TTS` off-screen narration (`Zero Audio-Frankenstein Law`).
2. **Relational Scale Law (Banning Superlative Morph Traps):**
   - Words like `huge`, `massive`, `giant`, `colossal`, or `gigantic` cause diffusion models to warp proportions mid-shot.
   - Replace every superlative with **relational human/architectural geometry + slow angular velocity (`0.2°/s`) + aerial perspective haze** via `translate_scale_and_optics_for_flow()`.
3. **3-Plane Anti-Crowd-Melt Staging (Monumental Epics):**
   - Never prompt *"thousands of soldiers fighting"* in one flat plane. Stage **Plane 1 (`0–2m`)**: `1–2` razor-sharp foreground hero/banner/ember elements; **Plane 2 (`4–15m`)**: `3–6` choreographed fighters/riders with distinct silhouettes; **Plane 3 (`100m+`)**: atmospheric smoke columns, distant spear/banner sun-glints, and low horizon relief.
4. **4-Act Epic Halving Rhythm Ladder & `1.5s` Acoustic Silence Drop:**
   - Accelerate Act 3 cut durations along `[1.4s -> 0.9s -> 0.55s -> 0.28s]`, then **cut all orchestral/synth stems to absolute silence for `1.2–1.5s`** (retaining only a single close breath, wind whisp, or heartbeat) immediately before the Act 4 downbeat climax (`+1f` sub-bass impact at `-14.0 LUFS` / `<= -1.5 dBTP`).
5. **Vertical `9:16` Cinema Safe-Zone & Modern NLE Handoff Contract:**
   - Vertical `9:16` titles/HUDs lock strictly inside **`X[90..930]`, `Y[240..1500]`** (protecting RTL Arabic text from `150px` right-edge social icons) with Anti-Dark-Box floating typography (`>= 74px`).
   - Export 6-track `.otio` (`V1..V3`, `A1..A3`) exclusively via `scripts/nle_project_exporters.py` to **`DaVinci Resolve Free/Studio`**, **`Blender 5.2/5.3 VSE/Compositor`**, **`OpenTimelineIO 6-Track`**, and **`CapCut Desktop Free`**.
6. **Optional Local `ComfyUI + Wan 2.2` Fallback #1 (`Pre-VFX Gate S1` & `Gate M`):**
   - Flagship Cloud Creative Trinity remains primary (`RULE #3`). When offline local high-motion VFX or combat generation is requested (`--wan22-fallback`), route via `scripts/comfyui_video_bridge.py` (`COMFYUI_API_URL` `http://127.0.0.1:8188`, `Wan2.2-I2V-A14B` `HighNoise`+`LowNoise` `GGUF Q4_K_M` `3-Stage High-Motion`) enforcing the **Single-Camera `F2L` Continuity Guard** (`<= 8%` drift; `3-Stage High-Motion I2V` + clean `Hard/J/L` cuts across angle jumps), **`Pre-VFX Gate S1`** (RANSAC optical-flow + mid-clip black-corner tear check, `>= 12GB VRAM`), **`Gate M`** closed-mouth speech lock, and native **`24fps`** delivery (zero `CPU minterpolate`).

---

## 4. Deterministic CLI Usage

```bash
# 1. List all 8 cinema pillars and 12 VFX optical illusion blueprints
python scripts/omni_cinema_vfx_and_genre_director.py list --category all

# 2. Compile a 6-Department Master Film Production Bible (via lint_package.py or standalone engine)
python scripts/lint_package.py cinema-vfx-direct --mode plan --brief "فيلم خيال علمي ملحمي مع بوابة زمنية" --aspect-ratio 2.39:1 --duration 48 --dialect CLASSICAL_FUSHA --out out/cinema_bible.json

# 3. Compile a GATE-1B-compliant shot-by-shot storyboard (2D Sakuga Anime, 3D Animation, Mythic, or Hyper-Real)
python scripts/lint_package.py cinema-vfx-direct --mode shots --brief "مشهد أنمي أسطوري قتال بالسيف مع فريم تصادم" --medium 2d_anime_cel --vfx-trick VFX_03_bullet_time_orbital_freeze --shots 6 --aspect-ratio 16:9 --out out/anime_shots.json

# 4. Rewrite superlative scale traps, lens strings & negative emitters into relational Flow visual physics
python scripts/omni_cinema_vfx_and_genre_director.py sanitize-cinema "Shot on 35mm f/1.4 of a huge colossal spaceship with no glowing thrusters" --pillar scifi_and_futuristic_worlds --aspect-ratio 2.39:1

# 5. Audit any compiled cinema bible or shot breakdown against the 10-Point Genius Gate
python scripts/omni_cinema_vfx_and_genre_director.py audit out/anime_shots.json
```
