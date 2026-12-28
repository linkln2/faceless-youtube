# Winter Light: technical QC report

Proof of concept, 2026-11-24. Original two-minute solo piano piece, tuned to A4 = 432 Hz, in three versions. All audio is rendered locally with free tools, with no paid software or services.

> **Limitation:** I can measure the audio, but I can't hear it. Every number below is a technical check. Whether the piece is beautiful, warm and moving is the owner's call, and the listening checklist at the end is for that.

## Files to listen to (`renders/`)

| # | File | Performance | Piano |
|---|---|---|---|
| A | `piano432_A_basic_salamander.wav` | Basic MIDI | Salamander Grand (Yamaha C5), Natural set |
| B | `piano432_B_expressive_salamander.wav` | Expressive, humanised | Salamander Grand |
| C | `piano432_C_expressive_osiris-warm.wav` | Expressive, humanised (same MIDI as B) | Osiris Piano, warm program |

- **Format:** all three are 48 kHz, 24-bit PCM, stereo WAV.
- **Level:** all three are set to the same loudness, −22.0 LUFS, so the comparison is about performance and tone rather than level.
- **Processing:** nothing beyond one fixed gain change per file. No EQ, reverb, compression or limiting, and no pads or ambience.

## 1. Tuning

**Method:** neither instrument file has a global fine-tune setting. Salamander sets `tune=` on every sample region, which overrides any global value. So the 432 Hz offset is applied with **MIDI pitch bend**, sent once at the start:

- **Resolution:** pitch bend covers ±200 cents in 8192 steps, so it can be set to within **0.024 cents**.
- **Exact offset:** 1200 × log₂(432/440) = **−31.7667 cents**.
- **Per-instrument correction:** the raw samples aren't exactly at A440. Salamander Natural's A4 is +0.79 cents and Osiris's is +4.66 cents. Each file's bend includes that correction, so A4 itself sounds at 432 Hz.

| | Salamander | Osiris |
|---|---|---|
| Pitch-bend value | −1334 (−32.568 cents) | −1492 (−36.426 cents) |
| **Measured A4** (isolated note) | **431.993 Hz (−0.03 cents)** | **432.003 Hz (+0.01 cents)** |
| How accurately the bend moves each note (7 test notes, 440 → 432 render) | within ±0.08 cents | within ±0.05 cents |

**Other notes keep each piano's own stretch tuning,** measured relative to 432-based equal temperament:

| Note | A2 | A3 | D♭4 | A4 | D♭5 | A5 |
|---|---|---|---|---|---|---|
| Salamander (cents) | −7.5 | +0.2 | −1.0 | 0.0 | +3.0 | +3.1 |
| Osiris (cents) | −9.9 | −3.9 | −2.0 | 0.0 | +0.3 | +2.6 |

- **Why this is correct:** real pianos are tuned flat in the bass and sharp in the treble, because piano strings are slightly inharmonic. Forcing every note onto textbook frequencies would sound worse. The target is A4 = 432 Hz, and it is met exactly.
- **Check inside the piece:** held notes measured in the finished renders match the isolated-note measurements:
  - D♭5: +3.4 cents on Salamander, −1.7 cents on Osiris.
  - E♭5: +1.9 / +1.2 cents.
- **Sample set:** Salamander's alternative "Retuned" set measured about 3 cents flat in the middle and about 11 cents flat at A2 (`tuning_salamander_retuned-set.json`). I used the default "Natural" set instead.

## 2. Structure and timing

| | |
|---|---|
| Key / metre / tempo | D♭ major, 4/4, 54 BPM (1 beat = 1.1111 s, 1 bar = 4.4444 s) |
| Form | Intro **3** · A **8** · B **5** · A′ **8** · Coda **3** bars; every section length is a Fibonacci number |
| Total | 27 bars = 108 beats = **120.000 s** of music |
| Golden-ratio climax | Beat 66.75 (bar 17, beat 3¾): the D♭6 melodic peak, at the widest register and loudest point |
| | Basic version: 74.167 s, 0.6181 of 120 s |
| | Expressive versions: **74.164 s = 120/φ** (the tempo map is solved to hit this exactly) |
| Local high point inside A | A♭5 on bar 9, at A's own 0.618 point (bar 4 + 8 × 0.618 ≈ bar 9) |
| End of music | 120.000 s in both performances |
| File length | 0.5 s lead-in + 120.0 s of music + ring-out (A: 0.45 s; B and C: 3.5 s with the pedal held, plus damper decay) → A 120.95 s, B 124.45 s, C 124.40 s |

**Where each section starts** (seconds after the first note):

| Section | Basic | Expressive |
|---|---|---|
| A | 13.333 | 13.339 |
| B | 48.889 | 48.885 |
| A′ | 71.111 | 71.024 |
| Coda | 106.667 | 105.902 |

**Expressive tempo, average per bar (BPM):** 54.0 54.7 53.3 53.8 54.6 54.6 53.3 53.8 54.6 54.6 52.9 | 53.7 54.5 54.8 54.5 53.6 | 52.5 55.6 55.9 54.7 55.3 56.2 56.2 54.4 | 55.5 54.0 45.3

- **Range:** the median is 54.6 BPM. The fastest moment is 56.3 BPM (mid-phrase). The slowest is 39.4 BPM (the final chord's broadening).
- **Rubato is deliberately small.** The phrases speed up slightly in the middle and slow at their ends, with longer slowdowns at section ends.
- **Keeping the φ point and the end exact:** the timing stretch before and after the climax is solved separately (×1.0149 and ×0.9871), blended smoothly between bars 15 and 20. That puts both points exactly where they should be without an audible tempo jump.

## 3. Performance data (identical score: 259 notes)

| | Basic (A) | Expressive (B, C) |
|---|---|---|
| Velocities | All 64 | 24–82, mean 41, 47 distinct values |
| Dynamics | Flat | Follows the tension curve to the climax, plus a rise and fall within each phrase; the melody plays about 15 louder than the accompaniment |
| Timing | Exact grid | Melody about 10 ms ahead of the accompaniment; small timing drift (σ 5–7 ms) that wanders gradually rather than jittering; small delay on the peak note; rolled final chord (55 ms per note) |
| Legato | Notated lengths | Each melody note overlaps the next by 35 ms |
| Sustain pedal | Up and down at the same instant on each of 31 chord changes | Lifted just after each new chord sounds (15–70 ms), pressed again by 210 ms; ramped controller values; slow release at the end |
| Ending | Keys and pedal released at 120 s | Final chord rings 3.5 s longer, then a gradual pedal release |

## 4. Levels and cleanliness

| | A | B | C |
|---|---|---|---|
| Integrated loudness | −22.0 LUFS | −22.0 LUFS | −22.0 LUFS |
| Loudness spread (short-term, 10th–95th percentile) | 4.7 LU | 14.5 LU | 9.5 LU |
| True peak | −4.3 dBTP | −1.1 dBTP | −2.7 dBTP |
| Clipping (in the 32-bit float render) | 0 samples | 0 | 0 |
| Silence after the release | −104 dBFS | −102 dBFS | digital silence |
| Spectral centroid (lower = darker tone) | 288 Hz | 302 Hz | **149 Hz** |
| Clicks or glitches | none | none\* | none\* |

\* The automatic scan flagged one spot in each file:

- **B:** 74.73 s is the hammer attack of the climax chord.
- **C:** 0.54 s is the first note sounding out of silence.

Neither is a rendering fault, but please listen at those two moments.

**Loudness per section (LUFS):**

| Version | Intro | A | B | A′ | Coda |
|---|---|---|---|---|---|
| A | −24.6 | −21.6 | −21.5 | −22.0 | −24.1 |
| B | −29.8 | −24.7 | −22.0 | −19.6 | −27.7 |
| C | −27.8 | −23.2 | −21.2 | −20.0 | −26.7 |

The expressive versions have a real dynamic shape that builds to the climax and then relaxes. The basic version is nearly flat.

## 5. Problems found and how they were handled

1. **The prebuilt `sfizz_render` only writes 16-bit WAV, and it is an Intel build.**
   - Fix: built sfizz 1.2.3 (BSD-2) natively for Apple Silicon inside `tools/`, with two small patches:
     - 32-bit float output instead of 16-bit.
     - Removed a 32-bit-ARM compiler flag that the arm64 compiler rejects.
   - The build also needed one compiler warning relaxed for the newer Clang.
   - The original files are kept as `*.orig`.
2. **When the pedal is used, sfizz's "render until silence" mode never stopped.** The first attempt ran for 10 minutes and produced a 2 GB file.
   - Fix: render to the MIDI end-of-track marker (`--use-eot`), placed 6 s after the final release.
   - Checked: the remaining tail is at −102 dBFS or quieter, so no note is left hanging.
3. **Osiris's soft pedal (una corda) made the coda about 17 dB quieter** (−44 LUFS).
   - Fix: removed from this test; neither version uses the soft pedal.
   - To use it later, the coda would need higher velocities on Osiris to compensate.
4. **sfizz can't play a true half-pedal on Salamander.** The pedal there is either down or up.
   - Osiris does model half-pedalling (its release time follows the pedal position), so the gradual pedal moves only make a difference on C.
   - This is the main reason Salamander may still sound slightly "sampled" in pedalled passages.
5. **The two instruments respond differently to how hard a key is struck.** The same soft-to-loud velocity range gives about a 25 dB spread on Salamander and about 16 dB on Osiris. That is why B sounds more dynamic than C. Neither instrument has a jump between its loudness layers.
6. **Osiris has only 2 recorded loudness layers** (Salamander has 16). It compensates with filtering, but it has less tonal variety from soft to loud.

## 6. Listening checklist for the owner

Use good headphones, then a phone speaker, at a calm, moderate volume.

1. **A vs B:** does B sound like a person playing? Is the extra expression natural, or does it draw attention to itself?
2. **B vs C:** which piano is warmer and closer to premium relaxation piano? C is much darker (149 Hz vs 302 Hz). It may sound cosy, or it may sound muffled.
3. **The climax (about 1:14):** does it feel like a gentle emotional lift? Is it too strong for sleep music?
4. **Pedal changes:** are they clean, or do you hear blur, gaps or pedal noise? Salamander includes recorded pedal noise.
5. **Composition:** is the melody memorable and the harmony warm? Is there anything you would change (key, tempo, melody, length)?
6. **Ending:** does the final chord fade naturally?

## Licences and attribution

| Component | Licence | Commercial use of our music |
|---|---|---|
| Salamander Grand Piano V3 (Alexander Holm) | CC BY 3.0 (LICENSE file in its repo) | Yes. Attribution required: "Salamander Grand Piano by Alexander Holm, CC BY 3.0" |
| Osiris Piano (Versilian Studios & Karoryfer Samples) | CC0 1.0 | Yes, no attribution needed |
| sfizz 1.2.3 | BSD-2-Clause | Licence covers the software only |
| mido, pretty_midi, pyloudnorm | MIT | — |
| librosa | ISC | — |
| numpy, scipy, soundfile, cmake | BSD-style | — |

- **Composition:** "Winter Light" is an original piece hand-written for this PoC (`src/piece.py`). No existing melodies or MIDI files were used.
- **What's random:** only the humanisation timing and velocity noise (seed 17). The notes themselves are fully written out.
