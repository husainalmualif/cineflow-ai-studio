# Multi-Domain Flagship Playbooks — 9 Domains (`psychological-metaphor-reels` `v2.0.0`)

Every playbook below obeys the **v2.0.0 Studio Invariants**:
- **Canvas & Safe Zones (`1080×1920`):** Optical center **`X = 510`**, text box `X ∈ [105, 915]`, Hook `Y ∈ [276, 560]`, Focal HUD/Video Stage `Y ∈ [570, 1110]`, Burst Captions `Y ∈ [1130, 1480]` (Tactical Center-Drop `#000000` only in `Y ∈ [820, 1080]`).
- **Font Cap (`<= 2` Arabic Families / Reel):** `Hook` = Arabic Family A (`132–156px`); `Captions` (`106–136px`, hard floor `>= 104px`) + `HUD` (`64–136px`) share Arabic Family B across weights/styles + optional Latin `Guesswhat`.
- **Energetic Audio:** `98–138 BPM` music bed + synchronized `48 kHz` interactive SFX (`±1 frame`) + `-14.4 LUFS` master (`TP <= -1.5 dBTP`).
- **Arabic Dual-Script Standard:** `tts_text` carries `>= 0.85` full diacritization (*Tashkeel*); `display_text` uses clean `1–3` Arabic words/line (`<= 14` chars/line, max `2` lines/burst, zero `—` em-dashes).

---

## Domain 1: علم النفس (`psychology`)

- **Visual Theme:** Tactile Ink-Noir + Neural Telemetry
- **5-Color Hex Palette:** `bg #090B10` · `surface #131824` · `text #F8FAFC` · `accent1 #FF3B5C` · `accent2 #F5C542`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Lalezar` (`144px`, Regular Heavy)
  - Captions & HUD: `Lyon Arabic Display` (`Bold 116px` burst / `Bold Slanted 122px` emphasis / `Bold 78px` HUD labels)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Dark Kinetic Synth-Pulse · `112 BPM` · `D minor` · Structure: `0–4.5s` tense rising synth pulse → `0.65s` sub-drop → `5.2–42s` driving sub-bass + muted arpeggio → `42–52s` resolved D-minor harmonic loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `sub_impact` (Hook entry) · `t=4.40s` `riser_tension` → `t=5.00s` `sub_impact` (Act 1 drop) · `t=12.0s / 18.0s` `hud_lock` (diagnosis meter) · `t=24.0s` `ui_tick` (live pause) · `t=38.0s` `chime_reveal` (2-step rule).
- **Motion Grammar & Cut Cadence:** Slow `1.00→1.07` push-in + concentric neural pulse rings + animated Cognitive Load meter (`Y: 570..1110`); cut every **`1.8s–2.5s`**.
- **4-Act Arabic Script Template (`~50s`):**
  - **Act 1 (`0–5s` Hook):**
    - `tts_text`: `عَقْلُكَ يَخْدَعُكَ كُلَّ يَوْمٍ بِاسْمِ الرَّاحَهْ... وَهَذَا هُوَ الدَّلِيلُ.`
    - `display_text` bursts: `عَقْلُكَ يَخْدَعُكَ` | `بِاسْمِ الرَّاحَة` | `إِلَيْكَ الدَّلِيل`
  - **Act 2 (`5.7–22s` Mechanism):**
    - `tts_text`: `الدِّمَاغُ يُحَارِبُ التَّغْيِيرَ، لِأَنَّ الْمَأْلُوفَ أَقَلُّ كُلْفَةً عَصَبِيَّهْ. فَيُقْنِعُكَ أَنَّ التَّأْجِيلَ حِمَايَهْ، بَيْنَمَا هُوَ يَسْرِقُ طَاقَتَكَ بِبُطْء.`
    - `display_text` bursts: `الدِّمَاغُ يُقَاوِم` | `يَخْتَارُ الْمَأْلُوف` | `التَّأْجِيلُ حِيلَة` | `يَسْرِقُ طَاقَتَك`
  - **Act 3 (`22–40s` Pivot & Proof):**
    - `tts_text`: `تَوَقَّفْ لِلَحْظَهْ... هَلْ شَعَرْتَ بِقَلَقٍ خَفِيفٍ الآنَ؟ تِلْكَ هِيَ إِشَارَةُ الاِنْتِبَاهِ الَّتِي تَهْرُبُ مِنْهَا. اِكْسِرْهَا بِقَاعِدَةِ الدَّقِيقَتَيْنِ فَقَطْ.`
    - `display_text` bursts *(t=24s center-drop `Y:950`)*: `تَوَقَّفْ لَحْظَة` | `هَلْ شَعَرْتَ؟` | `إِشَارَةُ الاِنْتِبَاه` | `قَاعِدَةُ الدَّقِيقَتَيْن`
  - **Act 4 (`40–50s` Payoff & Loop):**
    - `tts_text`: `اِبْدَأْ بِأَصْغَرِ خُطْوَةٍ قَبْلَ أَنْ يَبْدَأَ الْعُذْرُ... لِأَنَّ:` *(loops cleanly into Frame 0)*.
    - `display_text` bursts: `اِبْدَأْ الآن` | `قَبْلَ الْعُذْر`

---

## Domain 2: التكنولوجيا (`technology`)

- **Visual Theme:** Cyber-Grid Telemetry & Glass HUD
- **5-Color Hex Palette:** `bg #050914` · `surface #0D1B2A` · `text #F1F5F9` · `accent1 #00E5FF` · `accent2 #7C3AED`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Changa ExtraBold` (`140px`)
  - Captions & HUD: `IBM Plex Sans Arabic` (`Bold 112px` burst / `SemiBold 76px` HUD labels / `Bold 124px` telemetry counters)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Future Bass / Tech-House Pulse · `128 BPM` · `F# minor` · Structure: `0–4s` crisp sidechained synth arp → `0.5s` glitch brake → `4.5–42s` punchy four-on-the-floor kick + digital bass → `42–50s` clean filter sweep loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `glitch_zap` · `t=4.20s` `whoosh_fast` · `t=8.0s–20.0s` `ui_tick` (per counter milestone) · `t=22.0s` `hud_lock` (split benchmark) · `t=36.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** Perspective coordinate grid + live latency/throughput counter + split-bar benchmark HUD (`Y: 570..1110`); cut every **`1.4s–2.0s`**.
- **4-Act Arabic Script Template (`~48s`):**
  - **Act 1 (`0–4.5s` Hook):**
    - `tts_text`: `هَاتِفُكَ يَمْلِكُ قُدْرَةً حِسَابِيَّةً تَفُوقُ مَرْكَبَةَ أَبُولُو... فَلِمَاذَا يَبْدُو بَطِيئًا؟`
    - `display_text` bursts: `أَقْوَى مِنْ أَبُولُو` | `فَلِمَاذَا يَتَبَاطَأ؟`
  - **Act 2 (`5–21s` Mechanism):**
    - `tts_text`: `الْمُشْكِلَةُ لَيْسَتْ فِي الْمُعَالِجِ، بَلْ فِي عَشَرَاتِ الْعَمَلِيَّاتِ الصَّامِتَةِ فِي الْخَلْفِيَّهْ. مَزَامَنَةٌ، تَتَبُّعٌ، وَإِشْعَارَاتٌ تَسْتَهْلِكُ الذَّاكِرَةَ قَبْلَ أَنْ تَلْمَسَ الشَّاشَهْ.`
    - `display_text` bursts: `عَمَلِيَّاتٌ صَامِتَة` | `مَزَامَنَةٌ وَتَتَبُّع` | `تَسْتَنزِفُ الذَّاكِرَة`
  - **Act 3 (`21–38s` Pivot & Proof):**
    - `tts_text`: `عِنْدَمَا تُوقِفُ التَّحْدِيثَ فِي الْخَلْفِيَّةِ لِثَلَاثِ تَطْبِيقَاتٍ فَقَطْ، تَنْخَفِضُ حَرَارَةُ الشَّرِيحَةِ وَيَتَضَاعَفُ زَمَنُ الاِسْتِجَابَةِ فَوْرًا.`
    - `display_text` bursts: `أَوْقِفِ الْخَلْفِيَّة` | `حَرَارَةٌ أَقَلّ` | `اِسْتِجَابَةٌ مُضَاعَفَة`
  - **Act 4 (`38–48s` Payoff & Loop):**
    - `tts_text`: `السُّرْعَةُ الْحَقِيقِيَّةُ تَبْدَأُ بِإِزَالَةِ الضَّجِيجِ الرَّقْمِيِّ... لِأَنَّ:`
    - `display_text` bursts: `أَزِلِ الضَّجِيج` | `تَعُودُ السُّرْعَة`

---

## Domain 3: التاريخ (`history`)

- **Visual Theme:** Archival Parchment, Brass & Wax-Seal Map
- **5-Color Hex Palette:** `bg #14100C` · `surface #241C14` · `text #FAF3E0` · `accent1 #D4AF37` · `accent2 #B91C1C`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Reem Kufi Bold` (`138px`) *(mutually exclusive quote swap: use `Amiri Bold` instead of `Reem Kufi`, never stack 3 Arabic families)*
  - Captions & HUD: `El Messiri Bold` (`114px` burst / `78px` HUD labels / `120px` year stamps)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Epic Hybrid Percussion & Oud-Strings · `110 BPM` · `A minor (Bayati)` · Structure: `0–5s` frame-drum build + bowed oud → `0.6s` breath hit → `5.6–42s` rhythmic cello ostinato + war-drum drive → `42–52s` brass/oud cadence loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `paper_snap` · `t=4.80s` `sub_impact` · `t=9.5s / 17.5s` `shutter_click` (portrait/era) · `t=24.0s` `whoosh_heavy` (era shift) · `t=40.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** Animated horizontal timeline scrubber (`Year → Year`) + parallax parchment plates + wax-seal stamp pop (`Y: 570..1110`); cut every **`1.8s–2.4s`**.
- **4-Act Arabic Script Template (`~52s`):**
  - **Act 1 (`0–5s` Hook):**
    - `tts_text`: `خَطَأٌ جُغْرَافِيٌّ وَاحِدٌ فِي خَرِيطَةٍ قَدِيمَهْ... غَيَّرَ مَسَارَ إِمْبَرَاطُورِيَّةٍ كَامِلَهْ.`
    - `display_text` bursts: `خَطَأٌ وَاحِد` | `فِي خَرِيطَة` | `غَيَّرَ التَّارِيخ`
  - **Act 2 (`5.6–23s` Mechanism):**
    - `tts_text`: `قَبْلَ قُرُونٍ، اِعْتَمَدَ الْقَادَةُ عَلَى رَسْمٍ بَحْرِيٍّ غَيْرِ دَقِيقٍ لِمَضِيقٍ ضَيِّقٍ. ظَنُّوا الْمَسَافَةَ أَسْبُوعًا، فَإِذَا بِالرِّيَاحِ تَحْبِسُ الْأُسْطُولَ شَهْرًا كَامِلًا.`
    - `display_text` bursts: `رَسْمٌ غَيْرُ دَقِيق` | `أُسْبُوعٌ فِي الظَّنّ` | `شَهْرٌ فِي الْوَاقِع`
  - **Act 3 (`23–42s` Pivot & Proof):**
    - `tts_text`: `وَلَكِنَّ الْمُؤَرِّخِينَ اِكْتَشَفُوا أَنَّ الرَّسَّامَ لَمْ يُخْطِئْ صُدْفَهْ. بَلْ أَزَاحَ خَطَّ السَّاحِلِ عَمْدًا لِحِمَايَةِ طُرُقِ التِّجَارَةِ السِّرِّيَّةِ مِنَ الْقَرَاصِنَهْ.`
    - `display_text` bursts: `لَمْ يَكُنْ صُدْفَة` | `أَزَاحَهَا عَمْدًا` | `لِحِمَايَةِ الطُّرُق`
  - **Act 4 (`42–52s` Payoff & Loop):**
    - `tts_text`: `فِيْ التَّارِيْخِ، كُلُّ خَرِيطَةٍ تَحْكِيْ مَصْلَحَةَ مَنْ رَسَمَهَا... مِثْلَ:`
    - `display_text` bursts: `الْخَرِيطَةُ قُوَّة` | `بِيَدِ رَاسِمِهَا`

---

## Domain 4: المجتمع (`society`)

- **Visual Theme:** Editorial Kinetic Press & Split-Focus
- **5-Color Hex Palette:** `bg #0E1116` · `surface #1B2230` · `text #FFFFFF` · `accent1 #FF6B35` · `accent2 #2EC4B6`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Cairo Black` (`142px`)
  - Captions & HUD: `Tajawal` (`Black 114px` burst / `Bold 76px` HUD labels / `Black 124px` stat bars)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Urban Afro-Groove / Funk Bass · `122 BPM` · `G minor` · Structure: `0–4.5s` crisp clap + bass riff → `0.5s` beat stop → `5.0–42s` tight funk groove + muted guitar → `42–50s` percussion turnaround loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `pop_bright` · `t=4.50s` `whoosh_fast` · `t=8.0s / 15.0s` `ui_tick` (poll bar race) · `t=24.0s` `paper_snap` (quote card) · `t=38.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** Percentage bar race + 2-way comparison split + social card slide-ins (`Y: 570..1110`); cut every **`1.5s–2.2s`**.
- **4-Act Arabic Script Template (`~48s`):**
  - **Act 1 (`0–4.5s` Hook):**
    - `tts_text`: `لِمَاذَا نَشْتَرِي أَشْيَاءَ لَا نَحْتَاجُهَا... لِنُبْهِرَ أَشْخَاصًا لَا نَعْرِفُهُمْ؟`
    - `display_text` bursts: `أَشْيَاءُ لَا نَحْتَاجُهَا` | `لِإِبْهَارِ الْغُرَبَاء`
  - **Act 2 (`5–21s` Mechanism):**
    - `tts_text`: `الدِّرَاسَاتُ الاِجْتِمَاعِيَّةُ تَكْشِفُ أَنَّ سَبْعِينَ بِالْمِائَةِ مِنَ الاِسْتِهْلَاكِ الْمُظْهَرِيِّ يَحْدُثُ بَعْدَ مُقَارَنَةٍ صَامِتَةٍ خِلَالَ أَقَلَّ مِنْ ثَلَاثِ دَقَائِقَ عَلَى الشَّاشَهْ.`
    - `display_text` bursts: `٧٠٪ اِسْتِهْلَاكٌ مُظْهَرِيّ` | `مُقَارَنَةٌ صَامِتَة` | `خِلَالَ ٣ دَقَائِق`
  - **Act 3 (`21–38s` Pivot & Proof):**
    - `tts_text`: `الْمُفَارَقَةُ أَنَّ النَّاسَ لَا يَحْتَرِمُونَ السِّلْعَةَ نَفْسَهَا، بَلْ يَحْتَرِمُونَ الْهُدُوءَ الَّذِي لَا يَحْتَاجُ إِلَى إِثْبَاتٍ. اِسْأَلْ نَفْسَكَ قَبْلَ الدَّفْعِ: لِمَنْ أَشْتَرِي؟`
    - `display_text` bursts: `الْمُفَارَقَةُ هُنَا` | `اَلْهُدُوءُ لَا يُثْبِت` | `لِمَنْ تَشْتَرِي؟`
  - **Act 4 (`38–48s` Payoff & Loop):**
    - `tts_text`: `الْقِيمَةُ الْحَقِيقِيَّةُ تَبْدَأُ حِينَ يَخْتَفِي الْجُمْهُورُ... وَتَتَسَاءَلُ:`
    - `display_text` bursts: `حِينَ يَغِيبُ الْجُمْهُور` | `تَظْهَرُ قِيمَتُك`

---

## Domain 5: القصص (`stories`)

- **Visual Theme:** Anamorphic Chiaroscuro & Frame-Card
- **5-Color Hex Palette:** `bg #0B090C` · `surface #1A141D` · `text #FDFBF7` · `accent1 #F59E0B` · `accent2 #EF4444`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `TS Zunburk VF` (`146px` — **auto-swaps to `Marhey Bold` (`142px`) on any `-ين` hook**)
  - Captions & HUD: `El Messiri Bold` (`114px` burst / `78px` chapter badge `01/04`)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Cinematic Trailer Hybrid · `104 BPM` · `C minor` · Structure: `0–5s` rising pizzicato + low pulse → `0.7s` dramatic breath → `5.7–42s` driving string ostinato + taiko groove → `42–54s` heroic brass resolution loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `shutter_click` · `t=4.40s` `riser_tension` · `t=5.10s` `sub_impact` · `t=24.0s` `whoosh_heavy` (chapter twist) · `t=42.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** Letterbox breathing parallax + chapter counter badge (`01/04 → 04/04`) + zoom-snap transitions (`Y: 570..1110`); cut every **`1.8s–2.8s`**.
- **4-Act Arabic Script Template (`~54s`):**
  - **Act 1 (`0–5s` Hook — safe against `-ين` ligature):**
    - `tts_text`: `تَرَكَ الرَّسَّامُ لَوْحَتَهُ مَقْلُوبَةً عَمْدًا... وَلَمْ يَكْتَشِفِ السِّرَّ أَحَدٌ إِلَّا بَعْدَ عِشْرِينَ عَامًا.` *(Note: contains `عشرين` in TTS; keep `display_text` as `٢٠ عَامًا` or swap hook to `Marhey Bold`!)*
    - `display_text` bursts: `لَوْحَةٌ مَقْلُوبَة` | `سِرٌّ لِمُدَّةِ ٢٠ عَامًا`
  - **Act 2 (`5.7–24s` Mechanism):**
    - `tts_text`: `كُلُّ زُوَّارِ الْمَعْرَضِ مَدَحُوا تَنَاسُقَ الْأَلْوَانِ، وَلَمْ يَجْرُؤْ أَحَدٌ عَلَى السُّؤَالِ عَنْ تَوْقِيعِ الزَّاوِيَةِ الْعُلْيَا. الْخَوْفُ مِنَ الظُّهُورِ بِمَظْهَرِ الْجَاهِلِ أَعْمَى الْجَمِيعَ.`
    - `display_text` bursts: `الْجَمِيعُ يَمْدَح` | `وَلَا أَحَدَ يَسْأَل` | `خَوْفُ الظُّهُورِ جَاهِلًا`
  - **Act 3 (`24–43s` Pivot & Proof):**
    - `tts_text`: `حَتَّى دَخَلَ طِفْلٌ صَغِيرٌ وَقَالَ بِبَسَاطَةٍ: الشَّجَرَةُ تَنْمُو إِلَى الْأَسْفَلِ! فِي تِلْكَ اللَّحْظَةِ سَقَطَتْ هَيْبَةُ الصَّمْتِ الْمُزَيَّفِ وَعَادَتِ اللَّوْحَةُ لِوَضْعِهَا الصَّحِيحِ.`
    - `display_text` bursts: `قَالَ الطِّفْلُ` | `الشَّجَرَةُ مَقْلُوبَة!` | `سَقَطَ الصَّمْتُ الْمُزَيَّف`
  - **Act 4 (`43–54s` Payoff & Loop):**
    - `tts_text`: `أَحْيَانًا، أَشْجَعُ جُمْلَةٍ فِي الْغُرْفَةِ هِيَ: لَا أَفْهَمُ... وَتَذَكَّرْ كَيْفَ:`
    - `display_text` bursts: `أَشْجَعُ جُمْلَة` | `أَنَّكَ لَا تَفْهَم`

---

## Domain 6: الاقتصاد والمال (`economics`) *(Researched)*

- **Visual Theme:** Precision Financial Terminal & Bullion
- **5-Color Hex Palette:** `bg #060D0B` · `surface #0E1F1A` · `text #F8FAFC` · `accent1 #10B981` · `accent2 #FBBF24`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Alexandria Black` (`142px`)
  - Captions & HUD: `Vazirmatn` (`Bold 114px` burst / `Black 128px` compounding counters / `Bold 76px` axis labels)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** High-Stakes Trap-Corporate / Driving Synth Bass · `126 BPM` · `E minor` · Structure: `0–4s` tight hi-hat + sub stab → `0.5s` freeze → `4.5–42s` crisp bass pulse + arpeggiated pluck → `42–50s` clean sub resolve loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `sub_impact` · `t=6.0s / 14.0s` `counter_tick_burst` (money roll) · `t=20.0s` `whoosh_fast` (chart spike) · `t=28.0s` `hud_lock` (ROI target) · `t=40.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** Exponential compounding curve + live `% / $` rolling counter + risk-reward gauge (`Y: 570..1110`); cut every **`1.4s–2.0s`**.
- **4-Act Arabic Script Template (`~48s`):**
  - **Act 1 (`0–4.5s` Hook):**
    - `tts_text`: `لِمَاذَا يَصْنَعُ الْمُبْتَدِئُ ثَرْوَتَهُ مِنْ خَسَارَتِهِ الْأُولَى... بَيْنَمَا يُفْلِسُ الْمُحْتَرِفُ عِنْدَ أَوَّلِ غُرُور؟`
    - `display_text` bursts: `ثَرْوَةٌ مِنَ الْخَسَارَة` | `وَإِفْلَاسٌ مِنَ الْغُرُور`
  - **Act 2 (`5–21s` Mechanism):**
    - `tts_text`: `السِّرُّ لَيْسَ فِي نِسْبَةِ الرِّبْحِ، بَلْ فِي عَدَمِ التَّنَاظُرِ. عِنْدَمَا تُحَدِّدُ خَسَارَتَكَ بِوَاحِدٍ بِالْمِائَةِ فَقَطْ وَتَتْرُكُ الرِّبْحَ يَنْمُو مُرَكَّبًا، يَعْمَلُ الزَّمَنُ لِصَالِحِكَ.`
    - `display_text` bursts: `سِرُّ عَدَمِ التَّنَاظُر` | `خَسَارَةٌ ١٪ فَقَطْ` | `نُمُوٌّ مُرَكَّب`
  - **Act 3 (`21–38s` Pivot & Proof):**
    - `tts_text`: `خَسَارَةُ خَمْسِينَ بِالْمِائَةِ تَحْتَاجُ رِبْحَ مِائَةٍ بِالْمِائَةِ لِلتَّعْوِيضِ فَقَطْ! لِذَلِكَ، حِمَايَةُ رَأْسِ الْمَالِ تَسْبِقُ مُطَارَدَةَ الْعَوَائِدِ دَائِمًا.`
    - `display_text` bursts: `خَسَارَة ٥٠٪` | `تَتَطَلَّبُ ١٠٠٪ رِبْحًا` | `اِحْمِ رَأْسَ الْمَال`
  - **Act 4 (`38–48s` Payoff & Loop):**
    - `tts_text`: `الثَّرْوَةُ لَا تُبْنَى بِضَرْبَةِ حَظٍّ... بَلْ بِتَجَنُّبِ الضَّرْبَةِ الْقَاضِيَةِ، لِأَنَّ:`
    - `display_text` bursts: `تَجَنَّبِ الضَّرْبَة` | `يَبْقَ التَّرَاكُم`

---

## Domain 7: العلوم والفضاء (`science_cosmos`) *(Researched)*

- **Visual Theme:** Deep-Space Observatory & Vector Orbitals
- **5-Color Hex Palette:** `bg #040711` · `surface #0B132B` · `text #F0F9FF` · `accent1 #38BDF8` · `accent2 #F472B6`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Noto Kufi Arabic ExtraBold` (`136px`)
  - Captions & HUD: `Readex Pro` (`Bold 112px` burst / `SemiBold 76px` HUD telemetry / `Bold 120px` scale metrics)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Uplifting Synthwave / Cosmic Arpeggio · `122 BPM` · `A minor` · Structure: `0–4.5s` wide Juno pad + arpeggio → `0.6s` vacuum drop → `5.1–42s` driving synth bass + starry pulse → `42–52s` harmonic cosmic sustain loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `whoosh_heavy` · `t=6.0s–18.0s` `ui_tick` (logarithmic zoom ticks) · `t=22.0s` `sub_impact` (supernova/gravity pivot) · `t=38.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** Concentric orbital ring rotation + logarithmic scale bar (`mm → km → light-year`) + telemetry reticle (`Y: 570..1110`); cut every **`1.6s–2.3s`**.
- **4-Act Arabic Script Template (`~50s`):**
  - **Act 1 (`0–4.5s` Hook):**
    - `tts_text`: `الشَّمْسُ الَّتِيْ تَرَاهَا الْآنَ فِيْ السَّمَاءِ... لَيْسَتْ شَمْسَ هَذِهِ اللَّحْظَهْ!`
    - `display_text` bursts: `الشَّمْسُ الْآن` | `مِنَ الْمَاضِي!`
  - **Act 2 (`5.1–22s` Mechanism):**
    - `tts_text`: `الضَّوْءُ يَقْطَعُ ثَلَاثَمِائَةِ أَلْفِ كِيلُومِتْرٍ فِي الثَّانِيَةِ، وَمَعَ ذَلِكَ يَحْتَاجُ ثَمَانِيَ دَقَائِقَ وَعِشْرِينَ ثَانِيَةً لِيَصِلَ مِنْ سَطْحِ الشَّمْسِ إِلَى عَيْنَيْكَ.`
    - `display_text` bursts: `٣٠٠,٠٠٠ كم/ث` | `٨ دَقَائِقَ وَ٢٠ ثَانِيَة` | `زَمَنُ الْوُصُول`
  - **Act 3 (`22–40s` Pivot & Proof):**
    - `tts_text`: `وَكُلَّمَا نَظَرْتَ أَبْعَدَ فِي الْفَضَاءِ، كُنْتَ تَنْظُرُ أَعْمَقَ فِي التَّارِيخِ. نَحْنُ نَرَى مَجَرَّاتٍ قَدْ تَكُونُ اِخْتَفَتْ قَبْلَ وُجُودِ الْأَرْضِ نَفْسِهَا.`
    - `display_text` bursts: `الْفَضَاءُ آلَةُ زَمَن` | `نَرَى مَاضِيَ الْكَوْن` | `نُجُومٌ قَدْ اِخْتَفَتْ`
  - **Act 4 (`40–50s` Payoff & Loop):**
    - `tts_text`: `السَّمَاءُ لَيْسَتْ مَكَانًا فَقَطْ، بَلْ أَرْشِيفُ زَمَنٍ حَيٍّ... فَتَذَكَّرْ أَنَّ:`
    - `display_text` bursts: `السَّمَاءُ أَرْشِيف` | `لِلزَّمَنِ الْحَيّ`

---

## Domain 8: الفلسفة ونماذج القرار (`philosophy_models`) *(Researched)*

- **Visual Theme:** Monolith Stone, Golden Ratio & Grid
- **5-Color Hex Palette:** `bg #101012` · `surface #1E1E24` · `text #F5F5F4` · `accent1 #EAB308` · `accent2 #A855F7`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Aref Ruqaa Bold` (`142px` — **enforce `ة` ZWJ guard `\u200D`**)
  - Captions & HUD: `Cairo` (`Bold 114px` burst / `Black 124px` matrix headers / `Bold 76px` quadrant labels)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Minimalist Driving Neoclassical · `106 BPM` · `D minor` · Structure: `0–4.5s` rhythmic marimba + staccato cello → `0.6s` pendulum stop → `5.1–42s` polyrhythmic piano + strings → `42–52s` resolved philosophical cadence.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `paper_snap` · `t=4.50s` `ui_tick` · `t=14.0s / 24.0s` `hud_lock` (2×2 matrix quadrant) · `t=40.0s` `chime_reveal`.
- **Motion Grammar & Cut Cadence:** 2×2 Decision Matrix quadrant highlighter + balance pendulum HUD + golden-ratio arcs (`Y: 570..1110`); cut every **`1.7s–2.5s`**.
- **4-Act Arabic Script Template (`~52s`):**
  - **Act 1 (`0–4.5s` Hook):**
    - `tts_text`: `كَيْفَ تَتَّخِذُ قَرَارًا صَعْبًا فِي ثَلَاثِينَ ثَانِيَةً... دُونَ نَدَمٍ بَعْدَ سَنَوَات؟`
    - `display_text` bursts: `قَرَارٌ صَعْب` | `فِي ٣٠ ثَانِيَة` | `بِلَا نَدَم`
  - **Act 2 (`5.1–23s` Mechanism):**
    - `tts_text`: `قَسِّمْ كُلَّ قَرَارٍ إِلَى مَحْوَرَيْنِ: هَلْ هُوَ قَابِلٌ لِلْعَكْسِ أَمْ نِهَائِيٌّ؟ مُعْظَمُ النَّاسِ يَشُلُّهُمُ التَّرَدُّدُ لِأَنَّهُمْ يُعَامِلُونَ الْأَبْوَابَ الدَّوَّارَةَ كَأَبْوَابٍ ذَاتِ اِتِّجَاهٍ وَاحِد.`
    - `display_text` bursts: `مَصْفُوفَةُ الْقَرَار` | `بَابٌ دَوَّار` | `أَمْ بَابٌ نِهَائِيّ؟`
  - **Act 3 (`23–41s` Pivot & Proof):**
    - `tts_text`: `الْبَابُ الدَّوَّارُ يُحْسَمُ بِسُرْعَةٍ لِأَنَّ تَكْلِفَةَ التَّأْخِيرِ أَعْلَى مِنْ تَكْلِفَةِ التَّصْحِيحِ. أَمَّا الْبَابُ النِّهَائِيُّ فَهُوَ وَحْدَهُ الَّذِي يَسْتَحِقُّ السُّكُونَ وَالتَّفْكِيرَ الْعَمِيق.`
    - `display_text` bursts: `الدَّوَّارُ بِسُرْعَة` | `النِّهَائِيُّ بِتَأَنٍّ` | `لَا تَخْلِطْ بَيْنَهُمَا`
  - **Act 4 (`41–52s` Payoff & Loop):**
    - `tts_text`: `الحِكْمَةُ لَيْسَتْ فِي الْبُطْءِ دَائِمًا، بَلْ فِي مَعْرِفَةِ أَيِّ بَابٍ تَفْتَحُ... فَتَسْأَلَ:`
    - `display_text` bursts: `أَيُّ بَابٍ هَذَا؟` | `قَبْلَ أَنْ تَتَرَدَّد`

---

## Domain 9: الألغاز والتحقيقات (`mystery_forensics`) *(Researched)*

- **Visual Theme:** Evidence Board, Red-Thread Pin & Spotlight
- **5-Color Hex Palette:** `bg #0A0808` · `surface #191314` · `text #F9FAFB` · `accent1 #DC2626` · `accent2 #FCD34D`
- **Font Pairing (`2` Arabic + `1` Latin):**
  - Hook: `Changa ExtraBold` (`140px`)
  - Captions & HUD: `Almarai` (`ExtraBold 114px` burst / `Bold 76px` dossier logs / `ExtraBold 120px` case stamps)
  - Latin Badge: `Guesswhat` (`64px`)
- **Energetic Music Spec:** Dark Investigation Suspense · `118 BPM` · `F minor` · Structure: `0–4.5s` sonar ping + muted breakbeat → `0.65s` spotlight blackout → `5.2–42s` pulsing bassline + tense strings → `42–52s` cold verdict chord loop.
- **Interactive SFX Cue Map:**
  - `t=0.00s` `shutter_click` · `t=4.40s` `riser_tension` · `t=5.00s` `sub_impact` · `t=13.0s / 21.0s` `hud_lock` (clue pin) · `t=39.0s` `sub_impact` (verdict).
- **Motion Grammar & Cut Cadence:** Evidence dossier stamp + animated red-thread vector connector + timestamped log ticker (`Y: 570..1110`); cut every **`1.4s–2.1s`**.
- **4-Act Arabic Script Template (`~50s`):**
  - **Act 1 (`0–4.5s` Hook):**
    - `tts_text`: `غُرْفَةٌ مُغْلَقَةٌ مِنَ الدَّاخِلِ... وَسَاعَةٌ تَوَقَّفَتْ قَبْلَ الْحَادِثِ بِسَاعَتَيْنِ. أَيْنَ الثَّغْرَةُ فِي الرِّوَايَهْ؟`
    - `display_text` bursts: `غُرْفَةٌ مُغْلَقَة` | `تَوَقُّفُ السَّاعَة` | `أَيْنَ الثَّغْرَة؟`
  - **Act 2 (`5.2–23s` Mechanism):**
    - `tts_text`: `فِي مِلَفَّاتِ التَّحْقِيقِ، أَكْثَرُ الْأَدِلَّةِ إِثَارَةً لِلشَّكِّ هُوَ الدَّلِيلُ الْمُرَتَّبُ أَكْثَرَ مِنَ اللَّازِمِ. السَّاعَةُ الْمَكْسُورَةُ عِنْدَ الرَّابِعَةِ كَانَتْ تَضْلِيلًا زَمَنِيًّا لِإِخْفَاءِ التَّوْقِيتِ الْحَقِيقِيّ.`
    - `display_text` bursts: `دَلِيلٌ مُرَتَّبٌ جِدًّا` | `السَّاعَةُ تَضْلِيل` | `لِإِخْفَاءِ التَّوْقِيت`
  - **Act 3 (`23–40s` Pivot & Proof):**
    - `tts_text`: `مَا لَمْ يَنْتَبِهْ لَهُ الْمُزَوِّرُ هُوَ أَنَّ بَرِيقَ الزُّجَاجِ سَقَطَ فَوْقَ الْغُبَارِ لَا تَحْتَهُ، وَبُصْمَةُ الْقُفْلِ كَانَتْ مَمْسُوحَةً مِنْ جِهَةِ الدَّاخِلِ فَقَطْ.`
    - `display_text` bursts: `الزُّجَاجُ فَوْقَ الْغُبَار` | `مَسْحُ الْقُفْلِ دَاخِلِيّ` | `اِنْكَشَفَ التَّزْوِير`
  - **Act 4 (`40–50s` Payoff & Loop):**
    - `tts_text`: `فِي كُلِّ لُغْزٍ، الْحَقِيقَةُ تَخْتَبِئُ فِي التَّفْصِيلِ الَّذِي لَمْ يُخَطِّطْ لَهُ أَحَدٌ... مِثْلَ:`
    - `display_text` bursts: `الْحَقِيقَةُ بِالتَّفْصِيل` | `غَيْرِ الْمُخَطَّط`
