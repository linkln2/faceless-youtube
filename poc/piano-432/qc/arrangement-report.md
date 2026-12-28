# Winter Light: arrangements D, E and F (technical report)

2026-11-24. These arrangements build on the approved expressive Osiris Warm version (C). I can measure these files but not hear them. The musical judgement is the owner's.

## Files

| File (`renders/`) | Contents |
|---|---|
| `piano432_C2_osiris_reverb-only.wav` | **Reference:** piano C with the same gentle reverb used in D/E/F, nothing else added. Compare D, E and F against this to hear what each layer adds. |
| `piano432_D_osiris_soft-noise.wav` | Piano + filtered pink noise |
| `piano432_E_osiris_warm-brass.wav` | Piano + soft French horn trio |
| `piano432_F_osiris_brass-noise.wav` | Piano + horns + noise |
| `stems/F_piano.wav`, `F_brass.wav`, `F_noise.wav` | The three stems of F at their exact mix level. They add up exactly to F. D is piano + noise stems, and E is piano + brass stems, each re-levelled to −22 LUFS. |

- **Format:** all files are 48 kHz / 24-bit / stereo, 126.6 s long.
- **Level:** every mix is at exactly −22.0 LUFS, the same level as A, B and C.
- **Peaks:** true peak is at most −3.1 dBTP, and nothing clips.
- **Approved files untouched:** `renders/piano432_{A,B,C}_*` were not modified.

## What was done

**Piano (unchanged):**
- Re-rendered from the untouched MIDI file `midi/piano432_C_expressive_osiris-warm.mid`. It is identical to the approved C file (correlation 1.000000 before gain).
- The only processing is a 32 Hz high-pass filter and gentle reverb: a 16% send into our own hall impulse response (2.4 s decay in the lows, 0.9 s in the highs, 28 ms pre-delay).

**Horns (new part, 37 notes):**
- **Instrument:** VSCO-2 CE French horn sustain (CC0), through our own SFZ `instruments/custom/horn_soft.sfz`. The samples themselves are unmodified.
- **Gentle envelope:**
  - Attack: 0.9 s with a curved shape, so no hard brass onsets.
  - Release: 2.2 s.
  - Each note starts 0.12 s before the beat and overlaps the next chord by 0.35 s, so chord changes hand over smoothly.
  - Velocities stay between 31 and 41, the softest (pp) sample layer.
- **Voicing:** a trio in the horn's mellow middle register, E♭3–D♭4, kept above the piano's bass.
  - **Silent for bars 1–7:** the intro and first half of A are piano alone.
  - **Enters in bar 8** with two voices, grows to three in B, is fullest at the golden-ratio climax (bar 17), then thins out.
  - **Coda:** a single horn plays the chromatic line B♭ → A (B♭♭) → A♭, the bittersweet turn, into the final chord.
  - **Repeated notes are tied** for up to 2 bars, then gently re-attacked, because the samples are 12–15 s long.
- **Timing:** the horns follow the piano's exact expressive tempo map, so the climax is still at 74.164 s (120/φ) and the music still ends at 120.000 s.
- **Dynamics:** an overall volume curve follows the piece's tension curve: 0 dB at the climax, about −6 dB at the start of their entry and in the coda.
- **EQ:**
  - High-pass at 120 Hz.
  - Low-pass at 3.2 kHz.
  - −2.5 dB around 300 Hz, so the low-mids stay clear for the piano.
- **Stereo:** the three voices are panned +0.28, −0.05 and −0.30, and get 42% reverb, so they sit behind the piano.

**Noise:**
- Our own generated pink (1/f) noise, so no licence applies.
- **Band-limited** to 70 Hz – 1.6 kHz (24 dB/octave on both sides), so there is no hiss.
- **Stereo:** a partly correlated pair, so the noise is wide but soft.
- **Level:** drifts slowly by ±1 dB every 20 s, fades in over 8 s and out over the last 6 s.
- **No reverb** on the noise.

**Mix levels and loudness matching:**
- **Set relative to the piano:** horns 11 LU under it overall, noise 30 LU under.
- **Loudness match:** each mix is then normalised to −22 LUFS, so E and F have the piano about 0.2 dB lower than D.

## Measurements

**Tuning (A4 = 432 Hz):**
- **How it's applied:** the horns use the same pitch bend as the piano (−1301 = −31.763 cents). Every horn sample also has its own measured pitch error cancelled; the original samples were off by −5.7 to +5.2 cents.
- **Horn check:** isolated horn notes rendered at the piece's settings measure:

| Note | E♭3 | F3 | G♭3 | A♭3 | A3 | B♭3 | C4 | D♭4 |
|---|---|---|---|---|---|---|---|---|
| Deviation from 432-based equal temperament (cents) | −0.38 | −0.29 | −0.21 | −0.53 | −0.34 | −0.20 | −0.38 | −0.01 |

- **Piano:** as before, A4 measures 432.003 Hz.
- **No 432 Hz tone anywhere:** the noise has no pitch, and there is no sine wave or drone.

**Loudness of each layer per section (F stems, LUFS):**

| Section | Piano | Horns | Noise |
|---|---|---|---|
| Intro | −27.4 | — (silent) | −52.3 |
| A | −23.4 | −38.3 (enters at bar 8) | −51.6 |
| B | −21.4 | −32.6 | −52.4 |
| A′ (climax) | −20.2 | −30.7 | −52.5 |
| Coda | −26.6 | −40.2 | −52.1 |

- **Horns:** 10–15 LU under the piano at all times, a supporting role.
- **Noise:** a median 28.6 LU under the piano in 3-second windows. The closest it gets is 13.7 LU, at 119.5 s, while the final chord decays, by which point the noise is already fading out. It should register as "air", not as an audible hiss.

**Frequency balance (share of total energy):**

| | <150 Hz | 150–400 Hz | 400 Hz–2 kHz | >4 kHz | Spectral centroid |
|---|---|---|---|---|---|
| C2 reference | 55.2 % | 41.4 % | 3.4 % | ≈0 % | 153 Hz |
| D | 55.2 % | 41.4 % | 3.5 % | ≈0 % | 153 Hz |
| E | 53.0 % | 41.2 % | 5.8 % | ≈0 % | 163 Hz |
| F | 53.0 % | 41.2 % | 5.8 % | ≈0 % | 163 Hz |

- **No added mud:** the horns add warmth in the 400 Hz–2 kHz range and no energy in the low-mids.
- **No harsh highs:** none of the mixes gains any energy above 4 kHz.

**Other checks:**
- Stereo width (side vs mid) is −4.4 dB in every mix, which is moderate.
- The click scan found nothing in any mix.
- Tails fade to −103 to −111 dBFS.

## Things to listen for

1. **E and F: horn level.** At 10–15 LU under, the horns may feel too hidden in places, especially in A. If you want them more present, 3 dB louder is a one-line change.
2. **E and F: horn tone.** Does it sound like a warm horn or like a synth pad? Do you hear any breath or onset noise?
3. **D: is the noise noticeable?** It's designed to be felt more than heard, mostly in the quiet intro and the final fade. Earlier feedback rejected a "white noise" bed, so please judge it carefully, ideally against C2.
4. **Climax (about 1:14):** with horns, does it still feel like a gentle lift and not an orchestral swell?
5. **Coda:** does the horn's B♭–A–A♭ line add emotion or distract?

## Licences

| Component | Licence | Commercial use |
|---|---|---|
| Osiris Piano | CC0 | Yes, no credit needed |
| VSCO-2 CE French horn | CC0 | Yes, no credit needed |
| Pink noise, reverb impulse response, horn part | Created here | Ours |

**Credits:** none are needed for D, E or F. Salamander, the only library that needs a credit, isn't used in them.
