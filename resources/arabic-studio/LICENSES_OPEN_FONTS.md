# Open-License Arabic & Bilingual Studio Fonts — SIL OFL 1.1 Notices (`arabic-studio`)

This document catalogs the **SIL Open Font License 1.1 (SIL OFL 1.1)** static `.ttf` font binaries bundled in `resources/arabic-studio/` (`54` static `.ttf` files total: `29` baseline `v2.0.0/v3.0.0` OFL files + `25` curated Arabic & Latin/Hybrid static `.ttf` files added for multi-genre `v12.0.0+` production).

Every `.ttf` file has been verified via pure-Python SFNT table inspection to carry a valid `0x00010000` TrueType SFNT header, **zero `fvar` variable-font tables** (deterministic `libass`, `libfreetype`, and headless Chromium rendering), and full script coverage (`U+0627` Arabic + `U+0041` Latin on all Arabic families).

---

## 1. Curated Multi-Genre Addition (`v12.0.0+` — 13 Families / 25 Static `.ttf` Files)

### 1A. Arabic Families (8 Families / 15 Static `.ttf` Files)

| # | Family | Static `.ttf` Files | Weights | License | Upstream `OFL.txt` Source |
|---|---|---|---|---|---|
| 1 | **Scheherazade New** | `ScheherazadeNew-Regular.ttf`, `ScheherazadeNew-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/scheherazadenew/OFL.txt` |
| 2 | **Markazi Text** | `MarkaziText-Regular.ttf`, `MarkaziText-SemiBold.ttf`, `MarkaziText-Bold.ttf` | `400`, `600`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/markazitext/OFL.txt` |
| 3 | **Noto Naskh Arabic** | `NotoNaskhArabic-Regular.ttf`, `NotoNaskhArabic-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/notonaskharabic/OFL.txt` |
| 4 | **Harmattan** | `Harmattan-Regular.ttf`, `Harmattan-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/harmattan/OFL.txt` |
| 5 | **Mada** | `Mada-Regular.ttf`, `Mada-SemiBold.ttf`, `Mada-Bold.ttf` | `400`, `600`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/mada/OFL.txt` |
| 6 | **Rakkas** | `Rakkas-Regular.ttf` | `400` (Display) | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/rakkas/OFL.txt` |
| 7 | **Kufam** | `Kufam-Regular.ttf`, `Kufam-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/kufam/OFL.txt` |
| 8 | **Gulzar** | `Gulzar-Regular.ttf` | `400` (Nastaliq) | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/gulzar/OFL.txt` |

### 1B. Latin / Hybrid Technical & Editorial Families (5 Families / 10 Static `.ttf` Files)

| # | Family | Static `.ttf` Files | Weights | License | Upstream `OFL.txt` Source |
|---|---|---|---|---|---|
| 9 | **Playfair Display** | `PlayfairDisplay-Regular.ttf`, `PlayfairDisplay-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/playfairdisplay/OFL.txt` |
| 10 | **Space Grotesk** | `SpaceGrotesk-Regular.ttf`, `SpaceGrotesk-Medium.ttf`, `SpaceGrotesk-Bold.ttf` | `400`, `500`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/spacegrotesk/OFL.txt` |
| 11 | **JetBrains Mono** | `JetBrainsMono-Regular.ttf`, `JetBrainsMono-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/OFL.txt` |
| 12 | **Instrument Serif** | `InstrumentSerif-Regular.ttf` | `400` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/instrumentserif/OFL.txt` |
| 13 | **Bebas Neue** | `BebasNeue-Regular.ttf` | `400` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/bebasneue/OFL.txt` |

### 1C. Per-Family Copyright & Reserved Font Name Notices (`v12.0.0+` Additions)

1. **Scheherazade New** — Copyright (c) 1994-2026, SIL Global (`https://www.sil.org/`), with Reserved Font Names `"Scheherazade"` and `"SIL"`.
2. **Markazi Text** — Copyright 2017 The Markazi Text Project Authors (`https://github.com/BornaIz/markazitext`).
3. **Noto Naskh Arabic** — Copyright 2022 The Noto Project Authors (`https://github.com/notofonts/arabic`).
4. **Harmattan** — Copyright (c) 2007-2008 The C&MA Guinea Fulbe Team; renewed 2011-2012 George W. Nuss; Copyright (c) 2004-2025 SIL Global (`https://www.sil.org`), with Reserved Font Name `"Fouta"`.
5. **Mada** — Copyright 2015-2022 The Mada Project Authors (`https://github.com/aliftype/mada`), with Reserved Font Name `"Source"`.
6. **Rakkas** — Copyright 2016 Zeynep Akay.
7. **Kufam** — Copyright 2019 The Kufam Project Authors (`https://github.com/originaltype/kufam`).
8. **Gulzar** — Copyright 2021 The Gulzar Project Authors (`https://github.com/simoncozens/Gulzar`).
9. **Playfair Display** — Copyright 2017 The Playfair Display Project Authors (`https://github.com/clauseggers/Playfair-Display`), with Reserved Font Name `"Playfair Display"`.
10. **Space Grotesk** — Copyright 2020 The Space Grotesk Project Authors (`https://github.com/floriankarsten/space-grotesk`).
11. **JetBrains Mono** — Copyright 2020 The JetBrains Mono Project Authors (`https://github.com/JetBrains/JetBrainsMono`).
12. **Instrument Serif** — Copyright 2022 The Instrument Serif Project Authors (`https://github.com/Instrument/instrument-serif`).
13. **Bebas Neue** — Copyright © 2010 by Dharma Type.

---

## 2. Baseline Bundled Inventory (`v2.0.0 / v3.0.0` — 29 Static `.ttf` Files)

| # | Family | Static `.ttf` Files | Weights | License | Upstream `OFL.txt` Source |
|---|---|---|---|---|---|
| 1 | **Cairo** | `Cairo-SemiBold.ttf`, `Cairo-Bold.ttf`, `Cairo-Black.ttf` | `600`, `700`, `900` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/cairo/OFL.txt` |
| 2 | **IBM Plex Sans Arabic** | `IBMPlexSansArabic-SemiBold.ttf`, `IBMPlexSansArabic-Bold.ttf` | `600`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/ibmplexsansarabic/OFL.txt` |
| 3 | **Alexandria** | `Alexandria-Bold.ttf`, `Alexandria-Black.ttf` | `700`, `900` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/alexandria/OFL.txt` |
| 4 | **Tajawal** | `Tajawal-Bold.ttf`, `Tajawal-Black.ttf` | `700`, `900` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/tajawal/OFL.txt` |
| 5 | **Almarai** | `Almarai-Bold.ttf`, `Almarai-ExtraBold.ttf` | `700`, `800` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/almarai/OFL.txt` |
| 6 | **Changa** | `Changa-Bold.ttf`, `Changa-ExtraBold.ttf` | `700`, `800` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/changa/OFL.txt` |
| 7 | **Readex Pro** | `ReadexPro-SemiBold.ttf`, `ReadexPro-Bold.ttf` | `600`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/readexpro/OFL.txt` |
| 8 | **Lalezar** | `Lalezar-Regular.ttf` | `400` (Heavy Display) | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/lalezar/OFL.txt` |
| 9 | **El Messiri** | `ElMessiri-Bold.ttf` | `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/elmessiri/OFL.txt` |
| 10 | **Reem Kufi** | `ReemKufi-Bold.ttf` | `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/reemkufi/OFL.txt` |
| 11 | **Noto Kufi Arabic** | `NotoKufiArabic-Bold.ttf`, `NotoKufiArabic-ExtraBold.ttf` | `700`, `800` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/notokufiarabic/OFL.txt` |
| 12 | **Vazirmatn** | `Vazirmatn-Bold.ttf`, `Vazirmatn-Black.ttf` | `700`, `900` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/vazirmatn/OFL.txt` |
| 13 | **Marhey** | `Marhey-Bold.ttf` | `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/marhey/OFL.txt` |
| 14 | **Amiri** | `Amiri-Regular.ttf`, `Amiri-Bold.ttf`, `Amiri-Slanted.ttf`, `Amiri-BoldSlanted.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/amiri/OFL.txt` |
| 15 | **Aref Ruqaa** | `ArefRuqaa-Regular.ttf`, `ArefRuqaa-Bold.ttf` | `400`, `700` | SIL OFL 1.1 | `https://github.com/google/fonts/raw/main/ofl/arefruqaa/OFL.txt` |

### Baseline Copyright & Reserved Font Name Notices (`v2.0.0`)

1. **Cairo** — Copyright 2009 The Cairo Project Authors (`https://github.com/Gue3bara/Cairo`).
2. **IBM Plex Sans Arabic** — Copyright © 2017 IBM Corp. with Reserved Font Name `"Plex"`.
3. **Alexandria** — Copyright 2022 The Alexandria Project Authors (`https://github.com/Gue3bara/Alexandria`).
4. **Tajawal** — Copyright 2018 Boutros International (`http://www.boutrosfonts.com`).
5. **Almarai** — Copyright 2019 The Almarai Project Authors (`https://github.com/JuergenWillrodt/Almarai`).
6. **Changa** — Copyright 2018 The Changa Project Authors (`https://github.com/googlefonts/changa-vf`).
7. **Readex Pro** — Copyright 2018 The Readex Pro Project Authors (`https://github.com/ThomasJockin/readexpro`), with Reserved Font Name `"RevReading Lexend"`.
8. **Lalezar** — Copyright 2015 The Lalezar Project Authors (`https://github.com/BornaIz/Lalezar`).
9. **El Messiri** — Copyright 2015 The El Messiri Project Authors (`https://github.com/Gue3bara/El-Messiri`).
10. **Reem Kufi** — Copyright 2015-2022 The Reem Kufi Project Authors (`https://github.com/aliftype/reem-kufi`), with Reserved Font Name `"Josefin Sans"`.
11. **Noto Kufi Arabic** — Copyright 2022 The Noto Project Authors (`https://github.com/notofonts/arabic`).
12. **Vazirmatn** — Copyright 2015 The Vazirmatn Project Authors (`https://github.com/rastikerdar/vazirmatn`).
13. **Marhey** — Copyright 2022 The Marhey Project Authors (`https://github.com/namelatype/Marhey`).
14. **Amiri** — Copyright (c) 2010-2022 Khaled Hosny (`https://github.com/aliftype/amiri`), with Reserved Font Name `"Amiri"`.
15. **Aref Ruqaa** — Copyright 2016 The Aref Ruqaa Project Authors (`https://github.com/aliftype/aref-ruqaa`), with Reserved Font Name `"Aref Ruqaa"`.

---

## 3. SIL Open Font License Version 1.1 (Full Terms Reference)

All 28 open font families (`54` static `.ttf` files) above are governed by the **SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007** (`OFL.txt` in this directory and `http://scripts.sil.org/OFL`):
- Freely usable, embeddable, and redistributable in rendered video/graphics and bundled software without per-seat royalties.
- Font files themselves may not be sold standalone and must retain their copyright/OFL notices when redistributed.
- Any modified derivative font must not use Reserved Font Names (`Scheherazade`, `SIL`, `Fouta`, `Source`, `Playfair Display`, `Plex`, `RevReading Lexend`, `Josefin Sans`, `Amiri`, `Aref Ruqaa`, or family-specific RFNs) without explicit written permission.
