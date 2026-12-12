# Baran: rain-driven mystic Persian pop production kit

Everything here uses free tools only: FFmpeg, Python, free AI generators and stock DAW effects. The main rule throughout is that **the voice leads**.

---

## 0. Listen first (in this order)

| File | What to listen for |
|---|---|
| `audio/preview_1_rain_intro_into_verse.mp3` | Rain and thunder intro, the filtered beat opening up, the drone, santur and ney call, then verse 1 with the **new verse-1 take** |
| `audio/preview_2_build_and_chorus1.mp3` | The 2-bar build (riser, high-pass sweep, daf roll, half-beat drop-out), the impact, then the **new chorus take** |
| `audio/preview_3_extended_verse_build_final_chorus.mp3` | The verse-2 line that needed 8 extra bars, the bigger build, and the final chorus with doubles and daf |
| `audio/Baran_rough_assembly_-14LUFS_320k.mp3` | The whole rough assembly (4:10) |

**What this rough assembly is:** your three new takes, cleaned and tuned, placed on the instrumental from your first mix. I split that mix into vocal and instrumental with a separation model, and that instrumental stands in for the new AI backing in section 3. The Persian layers, rain, builds and master are added on top.

---

## 1. What I found in your files (this decides the workflow)

| | Finding | What I did |
|---|---|---|
| Song | **G# minor with a Dorian colour** (A#m ↔ G#m loop), **117.45 BPM**, 1 bar = 2.043 s | Any new backing must be **G# minor, 117–118 BPM** |
| Chorus take (`کوراس بالای باران ضبط دوم`) | Sung **0.85–0.95 semitone sharp**, steady | Each phrase shifted down with formants preserved (Rubber Band) |
| Verse-1 take (`باران ورث اول ضبط دوم`) | Starts in tune and **drifts 0.45 semitone sharp** by the last line | Per-phrase correction from +0.15 to −0.45 |
| Verse-2 take (`ورث دوم باران ضبط سوم`) | Drifts from **0.45 to 0.85 semitone sharp** | Per-phrase correction from −0.45 to −0.85 |
| All takes | Recorded **without the beat** (upward drift is typical); **mains hum at 100/200 Hz**; **stereo phone mic**, with channels 6–10 samples apart, so summing to mono sounds dull and phasey | Used the left channel only, notched 100/200/300 Hz, and gated the noise floor |
| Timing | The takes follow the song's phrasing at the same tempo. Verse 1 fits the old verse exactly. **Verse 2 has one more line** than the old verse 2 | Each phrase placed where the matching original line was sung. **Inserted 8 bars** before the final chorus for the extra line |
| Lyrics vs takes | Chorus = «باران / عاشقانه می‌زنی امشب / از منم عاشق‌تری امشب / مثل این دیوانه بی‌تاب ×2». Verse-1 take has 7 phrases; verse-2 take has 6 (the last is a 2.8 s fragment) | `verse2_p06` (the fragment) is **left out** because it would run into the final chorus. Try it as an ad-lib in the intro or bridge |

**Recording tip that will matter more than any plugin:** next time, sing *with the beat in headphones*. The drift disappears, the timing locks, and none of the correction above is needed. Keep the phone 20–30 cm away and slightly off-axis, and switch off fridge/fan/AC (that's the 100 Hz hum).

---

## 2. Arrangement blueprint: "rain-soaked build & drop" plus a mystic Persian colour

Tempo **117.45 BPM, G# minor (Dorian)**. Persian colour comes from **Shur-style inflection**: a quick turn up to a *koron* second (about ¾ tone above the tonic, G#→"A-koron"→G#) on cadences. Use it only in ornaments on G#-minor chords. A held koron note would clash with the A#m chord. Homayoun has a major third, which fights this minor loop, so use only its *gesture* (a falling phrase onto the tonic with a sob-like ornament), not its scale.

### 2a. The ideal arrangement (for the new AI backing, ~126 bars ≈ 4:17)

| # | Section | Bars | Energy 1–10 | Backing: what plays | Vocal space rule | Persian / rain accent |
|---|---|---|---|---|---|---|
| 1 | **Intro: rain hook** | 8 | 3 → 5 | Rain bed + one thunder roll. Beat **low-passed** (≈350 Hz) opening up over 8 bars. Bowed G# drone (open fifth). Soft santur tremolo | No vocal, or one distant «باران…» from the chorus take with long hall reverb | **Ney call** with tekiyeh grace notes; santur arpeggio on A#m → G#m |
| 2 | **Verse 1** | 24 | 5 | Kick + bass + light percussion (shaker/clap on 2 and 4), short synth/guitar plucks **panned wide**. Nothing sustained in the 1–4 kHz centre | Voice dry-ish (short plate). Music bus ducks ~3 dB in 1–5 kHz while singing | Rain stays at −25 LU. Santur answers **only in gaps** between lines |
| 3 | **Pre-chorus / build** | 2–4 | 6 → 9 | High-pass sweep on the beat (20 → 600 Hz), noise riser, **daf/snare roll 8ths → 16ths → 32nds**, reverse cymbal. **Mute everything for the last half-beat** | Last verse line can sit over the build. Never put a riser *loud* under words | Daf roll = Persian "tension percussion" |
| 4 | **Chorus 1** | 12 (+pickup) | 8 | Full groove: four-on-the-floor kick, Latin-pop percussion, bass octaves, wide synth chords, sub impact on bar 1 | **Vocal +2 to +3 LU above the backing.** Chords voiced *above or below* the vocal range (vocal sits A3–F#4) | Ney/santur off, or tiny answers after «امشب» |
| 5 | **Post-chorus "rain drop"** | 8 | 9 | The **drop**: groove plus a hooky ney/santur riff (instrumental hook), bigger rain swell, daf | No lead vocal: the hook *is* the drop | Ney hook in G# Dorian with the Shur turn on the final G# |
| 6 | **Verse 2** | 24 | 5–6 | Like verse 1 plus one new element (counter-pluck or tombak-style loop) to keep momentum | Same as verse 1 | Santur answers in gaps |
| 7 | **Build 2** | 4 | 6 → 10 | Longer, bigger build than build 1 | — | Daf roll + riser |
| 8 | **Chorus 2** | 12 | 8.5 | Full | Vocal +2.5 LU | — |
| 9 | **Bridge / breakdown** | 8 | 3 → 6 | Beat drops to pads, rain and drone. Filtered kick returns in bars 5–8 | Soft, ethereal vocal (chorus take with long hall at −1 LU), or a spoken/whispered line | Ney *taqsim*-style free phrase. This is the "mystic" peak |
| 10 | **Build 3** | 2 | 7 → 10 | Short riser, drop-out | — | — |
| 11 | **Final chorus** | 16 | 10 | Everything, kick +1 dB, wider synths, **daf groove** | **Double-tracked vocal** (doubles −10 dB, hard L/R). Lead still +2.5 LU | Daf with jingles throughout |
| 12 | **Outro** | 8 | 6 → 2 | Groove filters away. Rain, drone, ney closing phrase, last thunder | Last «باران» echo | Ney ends on a long G# with the Shur turn |

### 2b. How the rough assembly maps to that (times in the rough assembly)

| Time | Section | Notes |
|---|---|---|
| 0:00–0:09 | Rain hook intro | Filtered beat opening, thunder, drone, santur, ney call |
| 0:09–0:59 | Verse 1 | New verse-1 take, 7 lines (the last one in 3 pieces) |
| 0:55–0:59 | Build 1 | Riser, high-pass sweep, daf roll, half-beat drop-out, impact |
| 0:59–1:24 | Chorus 1 | New chorus take |
| 1:24–1:51 | Soft chorus | Same chorus take, ethereal hall. Ney answers in the gaps |
| 1:51–2:04 | Rain drop | Ney hook, rain swell, santur, drone (no vocal) |
| 2:04–2:53 | Verse 2 (+8 inserted bars) | New verse-2 take. The long last line sits in the inserted bars |
| 2:45–2:53 | Build 2 | Bigger build into the final chorus |
| 2:53–3:18 | Final chorus | Doubles, daf, beat +1 dB |
| 3:18–3:45 | Soft chorus 2 | Ethereal vocal, light daf |
| 3:45–4:10 | Outro | Ney closing phrase, rain, thunder, fade |

---

## 3. Free workflow, step by step

### Step 1: Generate the backing (free AI generator, e.g. Suno or Udio free tiers)
1. Generate an **instrumental** (enable "Instrumental"). Paste the **style prompt** (section 4) and the **structure prompt** (section 4) into the lyrics/structure box.
2. Make 4–8 versions. Download the best 2–3 as WAV (or the highest quality offered).
3. **Check each one** before you invest time in it:
   `python3 scripts/check_backing.py candidate1.wav candidate2.wav`
   Keep only tracks that report **tempo ≈ 117.5** and **key = G# minor (OK)**. If one is great but in another key, transpose the *backing* (not the voice): in Audacity use Effect › Pitch and Tempo › Change Pitch, or
   `ffmpeg -i in.wav -af "rubberband=pitch=2^(N/12)" out.wav`, with N = the number of semitones the checker prints.
4. If the generator gives stems, download them. If not, split drums/bass/other with **Ultimate Vocal Remover 5** (free desktop app) or `audio-separator` (free Python). Stems let you carve space for the voice.
5. **Licence check:** free tiers often do **not** allow commercial release. Read the current terms before you publish, and never upload someone else's song as a reference.

### Step 2: Clean and tune the vocals (already done; here's how to redo it)
- With Python: `python3 scripts/prep_vocals.py prepped chorus=chorus.m4a verse1=v1.m4a verse2=v2.m4a`
  This picks the clean channel, removes hum and noise, splits the take into phrases, measures and fixes tuning per phrase, and writes `phrases.json`.
- FFmpeg only: `./scripts/clean_vocal.sh "chorus.m4a" chorus_clean.wav -0.9` (the last number is the pitch fix in semitones; use −0.9 for the chorus, about −0.15 for verse 1 and about −0.6 for verse 2).
- The tuned phrases are already in `audio/tuned_vocal_phrases/`.

### Step 3: Assemble in a free DAW (Audacity, BandLab Studio in the browser, or Waveform Free)
1. Set the project to **117.45 BPM**. Import the backing on track 1.
2. Drop each phrase from `audio/tuned_vocal_phrases/` at the position in **`vocal_cue_sheet.csv`**. Its columns give "beats after section start", so find each section's first downbeat in your new backing and count from there. Nudge by ear so the first stressed syllable lands on the beat.
3. Put the chorus phrases on **every chorus** (same timing each time). In the final chorus, duplicate the lead onto two extra tracks, pan them hard L/R at −10 dB, and shift one 18 ms and the other 26 ms later. That's an instant double.

### Step 4: Make the vocal shine (stock effects only)
Apply in this order on the **lead vocal track**:

| # | Effect | Setting |
|---|---|---|
| 1 | High-pass | 80–90 Hz, 12 dB/oct |
| 2 | EQ (cut) | −2 dB at 250 Hz (Q 1.0, mud), −1 dB at 500 Hz (Q 1.2, boxiness) |
| 3 | EQ (boost) | **+3 dB at 3 kHz** (Q 0.8, presence), **+4–5 dB high shelf at 8 kHz** (air; your phone takes are dark) |
| 4 | De-esser | 5–9 kHz, 3–5 dB of reduction on «س/ش» sounds only |
| 5 | Compressor A | 3.5:1, attack 5 ms, release 90 ms, about 4–6 dB of gain reduction |
| 6 | Compressor B (peaks) | 6:1, attack 1 ms, release 40 ms, only 1–3 dB on loud words |
| 7 | Sends | **Plate** reverb 1.2–1.6 s, pre-delay **64 ms** (1/32 note), send −14 dB. **Delay** 1/4 = **511 ms** (L) and dotted 1/8 = **383 ms** (R), filtered 500 Hz–4.5 kHz, send −20 dB. Turn delay throws up only on line endings |
| 8 | Soft choruses / bridge | Swap the plate for a **hall** (3–4 s), send −6 dB. That's the ethereal sound, used only where the beat is sparse |

**Carving room (the most important part):**
- **Music bus sidechain:** duck the backing **2–4 dB only in 1–5 kHz** while the vocal plays. In a DAW, use multiband or dynamic EQ with the vocal as sidechain. In FFmpeg, `vocal_over_beat.sh` does a broadband version.
- **Static pocket:** −1.5 dB at 2.8 kHz on the backing (or on pads and synth chords only).
- Pan plucks, santur and guitars **wide** (±40–70%). Keep the centre for **kick, bass, snare and voice only**.
- Keep sustained pads **below 250 Hz or above 6 kHz** during verses, so nothing holds notes in the voice's range.
- **Level target:** vocal **+2 to +3 LU above the backing** in verses and choruses (that's what the rough assembly uses), and about +0.5 LU in soft or ethereal sections. In your first mix the vocal sat 1–9 LU *below* the beat, which is why it felt buried.

### Step 5: Low end, width, loudness (clean first master)

| Target | Value | How |
|---|---|---|
| Low end | Below 60 Hz around 15–25% of energy (your first mix: **43–52%**, boomy). Tame the **50 Hz** resonance −3 to −4.5 dB (Q 1.6) | EQ on the backing or master; `check_backing.py` shows the numbers |
| Kick vs bass | Sidechain the bass to the kick, 2–3 dB, fast release | Stock compressor with sidechain |
| Mono below 150 Hz | Bass, kick, sub and impacts in mono | `master_ffmpeg.sh` and `master_chain.py` do this |
| Width | L/R correlation 0.4–0.75. Vocal mono-centre; doubles, santur, pads and rain wide | — |
| Loudness | **−14 LUFS** integrated for Spotify/YouTube/Apple, true peak **≤ −1 dBTP**. A louder version for Instagram/Telegram can go to **−11 LUFS** | `./scripts/master_ffmpeg.sh premaster.wav master.wav -14` or `python3 scripts/master_chain.py -14 master.wav premaster.wav` |
| Dynamics | LRA 4–7 LU. Don't squash the soft chorus or bridge to the level of the final chorus | — |

---

## 4. Ready-to-use AI prompts

### 4a. Style prompt (paste into the "Style" / description field)
**Short version** (for fields with a character limit):
```
Persian pop, dance-pop, 117 BPM, G# minor, four-on-the-floor kick, Latin percussion, rain ambience, santur, ney flute, bowed strings drone, daf frame drum, big builds and euphoric drops, instrumental
```

**Full version:**
```
Instrumental modern Persian pop / Latin-tinged dance-pop at 117 BPM in G# minor (Dorian colour, chords alternating A#m and G#m).
Driving four-on-the-floor kick, tight claps on 2 and 4, shakers and congas with a reggaeton-pop bounce, punchy octave bass.
Rain-soaked atmosphere: real rain ambience and distant thunder in the intro, bridge and outro.
Mystic Persian colour: santur tremolo and arpeggios, breathy ney flute phrases with Persian ornaments, bowed string drone on G#, daf frame drum with jingles building tension.
High-energy build-ups with noise risers, snare/daf rolls and a half-beat silence before each drop; euphoric, wide drops.
Leave the centre midrange open for a lead vocal: no lead melody during verses and choruses, no choir, no vocals.
Clean, modern, radio-ready mix, tight low end.
```

### 4b. Structure prompt (paste into the lyrics box with Instrumental on; meta-tags only)
```
[Intro: rain and thunder, filtered beat slowly opening, santur and ney call, 8 bars]
[Verse: sparse groove, kick bass shaker, wide plucks, no lead melody, 24 bars]
[Build: rising noise, high-pass sweep, daf roll speeding up, stop before drop]
[Chorus: full groove, wide synth chords, big kick, no lead melody, 12 bars]
[Drop: ney and santur hook, rain swell, daf, euphoric, 8 bars]
[Verse: groove plus counter pluck, no lead melody, 24 bars]
[Build: longer and bigger, daf roll, stop before drop]
[Chorus: full groove, 12 bars]
[Bridge: beat drops out, rain, string drone, santur, solo ney improvisation, 8 bars]
[Build: short riser]
[Final Chorus: biggest, daf groove, wider, 16 bars]
[Outro: groove filters away, rain, ney closing phrase on the tonic, thunder, 8 bars]
[End]
```

### 4c. Extra layers to generate separately (optional; mix under your backing)
- **Mystic loop:** `Instrumental 8-bar loop, 117 BPM, G# minor, santur tremolo and breathy ney flute with Persian ornaments over a soft bowed string drone on G#, gentle rain ambience, no drums, no vocals`
- **Rain bed:** `Ambient field recording of steady rain on a window with distant thunder, no music` (or use the rain stem in `audio/stems/rain_thunder.wav`)
- **Build FX:** `8-bar EDM build-up at 117 BPM: white-noise riser, accelerating snare and frame-drum roll, reverse cymbal, ends in silence, no melody`

### 4d. Tips for better generations
- Don't put artist or song names in prompts. Generators block them, and the result should be your own. Describe the *feel* instead: driving dance-pop, Latin percussion, rain, builds and drops.
- If the generator offers "extend" or "replace section", fix only the weak part. Keep the tempo and key identical.
- Generate at 117–118 BPM. If you get 116 or 119, time-stretch the backing in Audacity (Change Tempo) rather than the vocal.

---

## 5. Scripts in `scripts/`

| Script | What it does | Command |
|---|---|---|
| `prep_vocals.py` | Clean channel pick, hum notches, noise gate, phrase split, **per-phrase tuning** (formants preserved), `phrases.json` | `python3 prep_vocals.py prepped chorus=c.m4a verse1=v1.m4a verse2=v2.m4a` |
| `clean_vocal.sh` | FFmpeg-only version of the vocal chain (+ optional pitch fix) | `./clean_vocal.sh in.m4a out.wav -0.9` |
| `check_backing.py` | Accept or reject AI backings: tempo, key, LUFS, low end, vocal-band clutter, stereo | `python3 check_backing.py a.wav b.wav` |
| `persian_layers.py` | Renders ney (with Shur koron turn), santur, daf and G# drone on a song's beat grid | see the header in the file |
| `build_rough_assembly.py` | The full rough assembly: vocal placement, 8-bar extension, intro filter, builds, rain and thunder, ducking, loudness-based levels, stems | run in the work folder (see the header) |
| `vocal_over_beat.sh` | FFmpeg-only quick mix: vocal on top, beat sidechain-ducked, short reverb | `./vocal_over_beat.sh beat.wav vocal.wav out.wav 59.0 0` |
| `master_ffmpeg.sh` | FFmpeg-only master: tone, mono lows, 2-pass loudnorm, limiter, report | `./master_ffmpeg.sh premaster.wav master.wav -14` |
| `master_chain.py` | Python master: mid/side EQ, glue compression, oversampled limiter iterated to exact LUFS and ≤ −1 dBTP | `python3 master_chain.py -14 master.wav premaster.wav` |

Install everything: `pip install numpy scipy soundfile librosa pyloudnorm pedalboard pretty_midi pyfluidsynth` plus FFmpeg (with rubberband) and, for the Persian layers, `fluidsynth` and `fluid-soundfont-gm`.

**Stems** in `audio/stems/` (vocal, beat, ney, santur, daf, drone, rain_thunder, fx_builds) all start at 0:00, so you can import them into any DAW and rebalance.

---

## 6. Honest limits and next steps
- **I can't listen.** Placement, tuning and balance were set by measurement (melody matching against your original vocal, loudness targets). Check by ear: if a line feels early or late, nudge it in the DAW using the cue sheet.
- **Tuning** corrects the centre of each phrase, not individual notes. Notes that were off *within* a phrase stay as sung. For note-by-note correction, use a free pitch-correction plugin (e.g. MAutoPitch or Graillon's free edition) at a slow retune speed.
- The **backing** in the rough assembly comes from splitting your old mix, so faint traces of the old vocal may remain. A fresh AI backing (section 3) removes that problem.
- The ney, santur, drone and daf are **sampled or synthesised stand-ins**. For release, a real ney, santur or daf player recording these lines will sound far better.
- **Best next step:** generate 4–8 backings with the prompts above, run `check_backing.py`, then drop the tuned phrases on the winner using the cue sheet. Or send me the winning backing and I'll do the assembly and master on it.
