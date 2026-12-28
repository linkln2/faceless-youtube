# Can we build our own 432 Hz relaxation music generator?

Research for Mind Charged, 2026-11-24. No code written, nothing installed, no audio generated.

## Short answer

Yes. For this genre (soft solo piano, warm pads, 50–60 BPM, no drums or vocals), our own system is realistic and cheap to run, and it can reach professional quality. There is one condition: the **piano must come from a high-quality sampled or physically modelled instrument**. Synthesising it from code will not work. The earlier code-generated beds in this workspace (numpy synthesis, judged "dramatic" or "white noise") are not a fair guide to what this approach can do. They used a different, much lower quality method.

The hard part is not the sound. It is the **composition**. Algorithmic piano music tends to sound aimless: pleasant, but it never goes anywhere. Good piano samples will not fix that. Most of the design below is aimed at that problem.

**Recommendation in one line:** a hybrid system. Rules and curated material choose the notes and structure, and the owner chooses and approves the themes. A professional virtual piano (Pianoteq, tuned natively to 432 Hz) and an open-source synth play them, through an automated Python render, mix and master pipeline, mixed with the owner's own fireplace, rain and wind recordings. AI audio models are left out of the core.

---

## 1. Which approach gives the best balance?

| Approach | Sound quality | Originality / ownership | Control (432 Hz, φ, tempo) | Cost | Verdict |
|---|---|---|---|---|---|
| Pure Python synthesis (numpy oscillators) | Poor for piano; fine for simple pads | Fully ours | Total | €0 | **Pads only.** A synthesised piano always sounds artificial. Real pianos have hammer noise, string coupling, inharmonic overtones and soundboard resonance that are impractical to code from scratch. |
| MIDI + General MIDI soundfont in FluidSynth | Mediocre. Typical free soundfonts have few velocity layers, short loops and no pedal resonance | Ours, but many free soundfonts have unclear origins | Good. FluidSynth supports custom tunings | €0 | Prototype only. |
| MIDI + high-quality SFZ samples (Salamander Grand, played with sfizz) | Good. 16 velocity layers, recorded 48 kHz/24-bit. Lacks sympathetic resonance and half-pedalling | Ours; samples are CC-BY 3.0 (credit required) | Good | €0 | **Best free option.** |
| MIDI + physically modelled piano (Pianoteq) | Very good for soft piano. Models sympathetic resonance, half-pedal, una corda and hammer noise. Can be set to any concert pitch, so 432 Hz is native | Ours | Excellent | ~€139–399 one-off | **Recommended main piano.** |
| A DAW controlled by scripts (Reaper + ReaScript, Logic) | Professional | Ours | Good | Reaper ~$60 | Useful for occasional manual polish, but the pipeline doesn't need one. |
| Open-source AI audio models (MusicGen, Stable Audio, ACE-Step) | Variable. Audible artefacts on piano, smeared highs. Plays in an arbitrary tuning | Weak: purely AI output is likely not protected by copyright | Poor: you cannot reliably ask for 432 Hz, φ structure or exact tempo | Free, but needs a GPU or long CPU runs | **Not for the core** (see below). |
| **Hybrid: rule-based composition + owner approval + pro instrument rendering** | Very good | Strongest available | Total | €0–400 one-off | **Recommended.** |

### Notes on the AI models (licences checked)
- **MusicGen (Meta):** the code is MIT, but the model weights are **CC-BY-NC 4.0, so no commercial use**. Excluded.
- **Stable Audio Open / Stable Audio 3.0 Small and Medium:** open weights under the Stability AI Community License. Commercial use is allowed below US$1M annual revenue, and outputs belong to the user, according to Stability. Read the exact model-card text before any use.
- **ACE-Step:** v1 is Apache 2.0 and v1.5 is listed as MIT. Both are permissive.
- Why they still stay out of the core:
  1. You can't specify A = 432 Hz. The output would need pitch detection and retuning.
  2. They can't follow a planned φ structure.
  3. Piano is where generative audio artefacts are most audible.
  4. Copyright protection is weakest for purely AI-generated audio.
  5. YouTube's "inauthentic content" enforcement targets exactly this kind of output.

  They could be tested later as a **source of background texture**, mixed low under a human-directed piece.

---

## 2. 432 Hz tuning done properly

**What it means:** every note in the piece is about 1.8% lower than standard pitch. This is not a 432 Hz tone played under the music. A4 becomes 432 Hz, and every other note keeps its normal relationship to A4:

`f(note) = 432 × 2^((midi_note − 69) / 12)`

| Reference | Offset from 440 | Middle C (C4) |
|---|---|---|
| 440 Hz | 0 cents | 261.63 Hz |
| 432 Hz | −31.8 cents (about a third of a semitone) | 256.87 Hz |
| 430 Hz | −39.8 cents | 255.68 Hz |

**How each instrument gets tuned:**
- **Pianoteq:** its concert pitch ("diapason") setting can be set directly to 432 Hz in Standard and Pro. The Modartt forum reports that 430 Hz may snap back to 432 Hz on some instruments, so check 430 Hz during the trial.
- **Sampled piano (sfizz or FluidSynth):** both players re-pitch the samples by −32 cents. That is a very small shift, and nothing audible is lost.
- **Our own pads:** we compute the frequencies directly from the formula above.
- **Fallback for any stem rendered at 440 Hz:** slow it down by 432/440 (a tape-speed change). This is artefact-free, but it also slows the tempo by 1.8%, so the piece would be written 1.8% faster to compensate. Avoid time-stretching pitch-shift tools on the final mix.
- **Nature sounds** (fire, rain, wind) have no definite pitch, so they are never retuned. Their recordings stay untouched.
- **Check every render:** measure the pitch of a test note and confirm it matches the target within 1 cent.

**Measurable versus claimed effects:**
- **Measurable:** the music is slightly lower and very slightly darker. Most listeners can't tell 432 from 440 without hearing them side by side. 430 versus 432 is close to the limit of what trained ears can notice. Note that the key, the voicing and the mix affect perceived "warmth" far more than the tuning reference does.
- **Not established:** claims that 432 Hz heals, is "in harmony with the universe" or improves sleep have no solid scientific support. One small pilot study (Calamassi & Pomponi, 2019, 33 people) reported slightly lower heart rates, but it was too small and not independently repeated, so it is not evidence.
- **Publishing rule:** "Tuned to A = 432 Hz" is a true, checkable statement and fine to use. Avoid medical promises ("cures insomnia", "heals anxiety"). They are false, and YouTube's medical-misinformation policy is a monetisation and strike risk.

---

## 3. Using the golden ratio (φ) well

The golden ratio can't be heard directly. It works as a **structural guide that helps a piece develop**, which is exactly what algorithmic music lacks. Used like that, it improves the music and does not make it sound mechanical.

**Uses that work:**
- **Placing the peak:** the emotional high point (widest register, fullest pad, the one bar where the melody climbs highest) falls at about 61.8% of the piece. In an 8-minute piece that is about 4:57.
- **Nested sections:** the parts before and after the peak are divided by φ again. That gives natural points for new material and for the long fade-out. For sleep music the last ~38% should keep thinning out: fewer notes, lower register, softer playing.
- **Phrase lengths:** use Fibonacci numbers of bars (3, 5, 8, 13). A mix of 5- and 8-bar phrases avoids the even 4/8/16 squareness that makes generated music sound like a loop.
- **Harmonic rhythm:** chords last longer as the piece calms down, for example 2 → 3 → 5 bars per chord.
- **Tension and release:** plot a tension curve that rises to the φ point and then relaxes, and let it set the voicing, note density and velocity.
- **Hours-long mixes:** φ can also set where key changes and new pieces fall within a one-hour suite.

**Uses to avoid:**
- **Fibonacci rhythms on the beat** (for example 1-1-2-3-5 note-length patterns as foreground rhythm). They draw attention and work against relaxation. Keep them inaudible, or use them only to space out rare pad swells.
- **Intervals tuned to φ** (multiplying frequencies by 1.618). They are dissonant: they fit no scale and clash with the harmonic series. φ belongs in the time structure, not in pitch.

**Marketing:** "Composed using golden-ratio proportions" is true if we do it. Don't claim that the ratio itself has effects on the listener.

---

## 4. Making the piano sound human

Robotic MIDI comes from **uniform velocity, quantised timing and on/off pedal**, more than from the samples themselves. All of that can be fixed in code.

1. **Velocity:** shape each phrase as an arc that rises toward the middle and falls at the cadence. Play the melody 10–20 velocity steps louder than the accompaniment. Add small random variation (±3–6). For sleep music keep velocities soft, roughly 25–70.
2. **Timing:**
   - No hard quantisation. Use small, correlated drift (±10–25 ms), not independent random jitter.
   - In chords, the melody note leads by 5–15 ms. Roll big chords now and then.
3. **Rubato:**
   - Tempo breathes ±2–4% over the course of a phrase.
   - Slow down (ritardando) at phrase ends and much more at section ends.
   - Leave a small pause (fermata) before the peak.
4. **Pedal:**
   - Use "legato pedalling": lift and re-press slightly after each chord change, never all at once.
   - Use half-pedal (MIDI CC64 values 40–90), which Pianoteq models.
   - Soft pedal (una corda) for the quietest sections.
   - Pedal mistakes are the main reason sampled piano sounds fake.
5. **Musical phrasing:** melodies move mostly by step, use a few chosen leaps and answer each other (question and answer). Leave space between phrases: silence is part of relaxing piano music.
6. **Harmony:** use hand-curated progressions in warm keys (D♭, E♭, F, A♭ major and their relative minors). Use proper voice leading, chord voicings with added 9ths and suspended notes, and pedal points. No random chord sequences.
7. **Avoiding repetition:**
   - A motif returns but changed: a different octave, a new ending, rhythmic augmentation (longer note values) or a new chord underneath.
   - The generator never repeats a phrase literally within a piece.
   - Automated similarity checks flag near-duplicate phrases.
8. **Room sound:**
   - Gentle close-mic tone and a medium room or hall reverb.
   - Pre-delay of about 20–40 ms, a decay of 2.5–4 s, and the reverb's high frequencies rolled off.
   - Use convolution impulse responses from licensed sources, or Pianoteq's built-in room.
9. **Felt-piano tone:** the soft "felt piano" sound typical of sleep music is ideal here. Pianoteq can be made softer and darker with its hammer-hardness settings.

**Piano options and their licences:**

| Instrument | Licence | Status |
|---|---|---|
| **Pianoteq 8/9** (Modartt): Standard ~€269, Pro ~$399, Stage ~€139 | Commercial product | **Before buying,** read the end-user licence for commercial use of recordings (my searches didn't find it) and check whether Stage allows a custom concert pitch. There is a free trial with some keys disabled, enough to judge the tone. |
| **Salamander Grand Piano** (Yamaha C5, Alexander Holm) | CC-BY 3.0, commercial use allowed | Credit needed, for example in the video description. Free. The "Accurate Salamander" remaster has better tuning and evenness. |
| **Spitfire LABS Soft Piano** | Royalty-free recordings, per Spitfire's support page | **Status uncertain:** LABS appears to have moved into Splice's free INSTRUMENT plugin in late 2025, so the current terms need checking. Also, hosting it from a script may be awkward. |
| Free Pianobook and Decent Sampler pianos | Varies by instrument | Check each licence individually. Use only those whose licence explicitly allows commercial recordings. |

**Pads and textures:** render them with **Surge XT** (open-source synth; music made with it belongs to us) or our own additive synthesis. Pads are where code synthesis *does* work: slow chords, filtered warm waveforms, slight detuning, slow movement. Owner feedback already rules out noise beds and harsh textures.

---

## 5. Producing 1–3 hours of music

**Recommended: a "suite" of distinct pieces joined by crossfades. No loops.**

- **Building block:** one generated piece is 5–10 minutes long and has its own key, theme and φ structure. A one-hour video is about 8–10 such pieces. A three-hour video is about 20–30 pieces, or one hour of distinct pieces followed by a long, sparse, darker "deep sleep" section that is still generated new.
- **Transitions:** 10–20 s crossfades. Pieces next to each other are in closely related keys, so the change sounds natural, and during the crossfade a shared pad chord or held bass note links the two pieces.
- **Arc over the hour:** the first 15–20 minutes are the most melodic, because that is when people are still listening and judging. After that, note density, register and brightness drop slowly.
- **Avoid:**
  - Repeating one 3-minute track 20–60 times. Listeners notice it, and it is the clearest example of "repetitive" content under YouTube's policy.
  - A single endless generative stream with no structure. That is technically easy, but it is aimless and hard to quality-check.

**What "not low-quality mass production" means in practice:**
- Each video gets its own pieces.
- The owner listens to and approves the themes.
- Each video's visuals and soundscape differ.
- Publishing pace is set by quality, not by how fast the pipeline can produce.

Enforcement of YouTube's July 2025 inauthentic-content rules targets "template with little to no variation" channels. A generator that produces endless similar hours is exactly the risk.

---

## 6. Production, mixing and mastering

| Item | Recommendation |
|---|---|
| Sample rate / bit depth | **48 kHz, 24-bit WAV** for all rendering and the master (video standard, matches this workspace). Mix internally in 32-bit float. |
| Stereo | Piano as natural stereo (moderate width), pads wide, mono-compatible below ~150 Hz. |
| Frequency balance | High-pass ~30 Hz. Gently cut 2–5 kHz (the region that fatigues ears). Gentle high-shelf cut of a few dB above ~8 kHz. No sharp transients. |
| Dynamics | Very gentle compression (ratio 1.5:1 at most, slow attack). Keep the natural dynamics; no limiting that squashes the sound. |
| Loudness | The integrated target is about **−18 LUFS** for sleep music. YouTube turns loud tracks down to about −14 LUFS but doesn't turn quiet ones up, so quieter is fine. |
| Peaks | True peak **≤ −1.5 dBTP**, so YouTube's AAC/Opus encoding doesn't clip. |
| Transitions | Equal-power crossfades. Check for clicks at every boundary. No sudden loudness changes; keep momentary loudness under about 4 LU above the average. |
| Nature sounds | Use the **owner's own recordings** (fire, rain, wind), per owner feedback. Loop them seamlessly with long crossfades and slow level drift, so the loop isn't audible. Keep them about 6–12 dB below the music and cut low-mids where they mask the piano. Fire crackle transients may need light softening. |
| Automated checks | Loudness (EBU R128), true peak, spectral balance against a reference, click and DC-offset detection, pitch check (432 Hz within 1 cent), and a duplicate-phrase report. |
| Listening | The owner listens on headphones and on a phone speaker before anything is published. |

Tools: `pedalboard` (Spotify's Python library: hosts VST3/AU plugins and effects, renders offline), `pyloudnorm` (loudness), and `ffmpeg` (already installed). `DawDreamer` is an alternative plugin host built for automated rendering.

---

## 7. Copyright and commercial use

- **Is generated music automatically protected? No.**
  - US Copyright Office (AI report Part 2, January 2025): protection requires enough human expressive control, decided case by case. Using AI or algorithms as a tool doesn't prevent protection, but output a machine decides on its own is not protected.
  - EU law likewise requires "the author's own intellectual creation".
  - The UK is an exception: it has a "computer-generated works" provision, currently under government review.
- **Consequences:**
  - Monetising unprotected music on YouTube is still allowed. What we lose is the ability to stop others from copying it.
  - The more the owner decides (themes, chord choices, edits, which pieces are approved), the stronger the case for owning the music.
  - The strongest form of contribution is the owner playing or writing short motifs, even on a cheap MIDI keyboard, which the system then develops.
- **Keep evidence of our creative contribution.** Store all of this with dates and file hashes in the workspace:
  - The generator's rule sets and curated progressions.
  - The owner's motif sketches and approval notes.
  - The rejected takes and the reason for each rejection.
  - The final MIDI files and the render settings.
- **Licences:** every sound source needs a licence row in `shared/music/tracks.csv`, as the existing library already requires.
  - Pianoteq: confirm the end-user licence.
  - Salamander: CC-BY 3.0; add a credit line.
  - Surge XT: open source; music made with it is ours.
  - Nature sounds: the owner's own recordings.
  - Don't use soundfonts of unclear origin.
- **Content ID:** don't register these tracks with Content ID through a distributor at first. Ambient music in common keys produces false matches with other people's videos, and disputes can hurt the channel. Reconsider once the catalogue is established.
- **Accidental similarity:** chord progressions are not protected, but melodies are. Generated melodies built from step-wise motifs carry low risk. Still, the owner should flag anything that sounds familiar.
- **YouTube's AI disclosure:** music made by rules is not "realistic altered or synthetic content" in the sense of YouTube's disclosure label. If AI audio models are ever used for textures, check the current disclosure rules again.

---

## 8. Quality compared with AI music services (Suno, Udio, etc.)

- **Sound quality:** a well-performed MIDI piece rendered through Pianoteq will be **cleaner than AI-generated audio** for solo piano and pads. AI audio still has noticeable codec haze, smeared reverb tails and unstable piano tone. Sampled piano with poor pedalling is the main way we could fall short of them, so pedalling gets special attention.
- **Musicality:** AI services are better at producing a convincing melody on the first try. Our rule-based composer will start out "pleasant but generic" and improves only through the curated material and the owner's feedback. That is the honest gap. It needs real iteration, and the owner's listening judgement throughout.
- **Control and cost:** we come out far ahead on both. We get exact 432/430/440 Hz tuning, exact tempo, φ structure, no subscription, no per-track fees and no licence ambiguity.

---

## 9. Computing needs and costs

- **Hardware:** the existing Mac is enough. No GPU is needed (except for the optional AI-model experiments).
- **Render speed:** Pianoteq and sfizz render much faster than real time when run offline, so rendering 3 hours of music should take minutes, not hours. Measure this in the prototype.
- **Disk:** 48 kHz/24-bit stereo uses about **1.04 GB per hour**, so a 3-hour master is about 3.1 GB, plus stems.
- **Money:**
  - **€0** with the fully free stack (Salamander, Surge XT, Python).
  - **About €139–399 one-off** for Pianoteq, depending on the edition.
  - No ongoing costs.
  - Optional: a MIDI keyboard (€60–120) if the owner wants to contribute motifs by playing.
- **Ongoing work:** the owner's listening and approval time per video, roughly 30–60 minutes per hour of music.

---

## 10. Proposed system architecture

```
             owner: themes, approval, feedback
                          │
  ┌───────────────────────▼────────────────────────┐
  │ 1. PLAN  piece.json: key, mode, length, φ map, │
  │    tension curve, tuning (432/430/440), seed   │
  ├────────────────────────────────────────────────┤
  │ 2. COMPOSE  (Python)                           │
  │    curated progression library + voice-leading │
  │    motif library (owner/approved) → variation  │
  │    phrase builder (3/5/8/13 bars), cadences    │
  │    anti-repetition check  → score (MIDI)       │
  ├────────────────────────────────────────────────┤
  │ 3. PERFORM  humaniser: velocity arcs, rubato,  │
  │    chord spread, pedal (CC64 half-pedal, CC67) │
  │    → performance MIDI per instrument           │
  ├────────────────────────────────────────────────┤
  │ 4. RENDER  pedalboard/DawDreamer host:         │
  │    Pianoteq (diapason 432) or sfizz+Salamander │
  │    Surge XT / own synthesis pads (432-based)   │
  │    → 48k/32f stems                             │
  ├────────────────────────────────────────────────┤
  │ 5. MIX  EQ, reverb, owner nature recordings,   │
  │    stem levels, suite crossfades               │
  ├────────────────────────────────────────────────┤
  │ 6. MASTER + QC  −18 LUFS, ≤−1.5 dBTP, pitch    │
  │    check, click/spectrum report → 24-bit WAV   │
  ├────────────────────────────────────────────────┤
  │ 7. ARCHIVE  MIDI, json, rules version, hashes, │
  │    approval notes → evidence; tracks.csv row   │
  └────────────────────────────────────────────────┘
                          │
            shared/music/tracks/ → FilmCraft edit
```

This would live as a separate tool next to `scripts/shortkit`, in its own virtual environment. Its finished masters go into `shared/music/tracks/` with a licence row, so the existing video workflow uses them like any other track.

---

## 11. What makes this music beautiful and relaxing

- **Fewer notes:** sparse music with long notes relaxes; busy music doesn't. Density is the most important setting.
- **One clear idea per piece:** a single memorable motif that returns, changed, is better than many unrelated ideas.
- **Register:** keep the melody in the middle range (C4–C6) and avoid sharp high notes. The bass is soft and spacious.
- **Harmony:** major keys with a slight bittersweet colour (vi, IV, an added 9th, an occasional borrowed iv). Long held bass notes. Cadences that resolve gently, not with a final-sounding "the end".
- **The silence after each phrase** is treated as part of the music.
- **Warmth:** felt-piano tone, darker hammers, reverb with rolled-off highs, and pads that enter slowly and stay in the background.
- **Fit to the scene:** winter cabin, sleeping cat, fireplace. That suggests D♭ or A♭ major and about 54 BPM, with music that sounds intimate rather than grand. A few high, soft notes now and then can suggest snowfall.
- **The owner listens to everything.** Nothing is published on the strength of the automated checks alone. Earlier owner feedback (code music judged "dramatic", noise beds rejected) shows that taste is the deciding factor.

---

## 12. Prototype plan (once this is approved)

| Phase | Output | The owner decides |
|---|---|---|
| **0. Setup** | Separate virtual environment. pedalboard, pyloudnorm, mido/pretty_midi, sfizz, Salamander; Pianoteq trial. **Needs approval before installing.** | Approve the installs. Decide whether to trial Pianoteq. |
| **1. Sound test** | One hand-written 2-minute piece of 8–16 bars, rendered as: Salamander vs Pianoteq × 432 vs 440 Hz × plain MIDI vs humanised. | Which piano is good enough? Can you hear 432 vs 440? Is the humanised take convincing? |
| **2. One complete piece** | One 6–8-minute generated piece (D♭, 54 BPM, φ structure, pad layer) mixed with the owner's fireplace and wind recordings, mastered to −18 LUFS, plus a QC report. | Is it beautiful? Is it aimless anywhere? Is the pad warm or harsh? |
| **3. Variety test** | Three to four more pieces from different seeds and themes, plus a phrase-similarity report. | Do they sound distinct, or like one track with different seeds? |
| **4. One-hour suite** | About 8–10 pieces with crossfades and the calming hour-long arc, ready for the winter cabin video. | Final approval before any video uses it. |

Phases 1–2 decide the project. If the humanised Pianoteq test in Phase 1 doesn't convince the owner, stop there and reconsider. The options would then be the owner playing motifs on a MIDI keyboard, or licensing human-made tracks. More engineering would not fix it.

---

## Final answer: how I would build it

I would treat it as **a skilled virtual performer playing material we control**, not as an "AI composer".

1. **Composition from curated material plus rules.** A library of good progressions and motifs, built with the owner and expanded over time, that a φ-structured planner varies and develops. Never random notes.
2. **The humanising step** gets the most engineering effort: phrase-shaped dynamics, rubato, correlated timing drift and realistic half-pedalling.
3. **One excellent piano**, Pianoteq tuned natively to 432 Hz (licence confirmed before purchase), with Salamander as the free fallback. Pads from our own synthesis or Surge XT, so their pitch reference is exact and we own them outright.
4. **Automated rendering, mastering and QC** (48 kHz/24-bit, −18 LUFS, true peak ≤ −1.5 dBTP, pitch check), mixed with the owner's own nature recordings.
5. **The owner as the creative authority:** approving themes and every final piece, with records kept. That improves both the music and the copyright position.
6. **Hours made from distinct pieces joined by crossfades**, never from loops, and published at a pace set by quality rather than pipeline speed.

Expected cost: €0 to about €400 once, then nothing ongoing. Biggest risk: compositions that sound generic. Phases 1–2 test that cheaply before we build anything large.

### Still to verify before building
- The Pianoteq licence terms for commercial recordings, and whether the Stage edition allows a custom concert pitch.
- The current Spitfire LABS / Splice INSTRUMENT terms, if we want Soft Piano.
- Exact licence text on the model card, if any AI texture model is tried later.

## Sources
- [Salamander Grand Piano, SFZ Instruments (CC-BY 3.0)](https://sfzinstruments.github.io/pianos/salamander) · [GitHub](https://github.com/sfzinstruments/SalamanderGrandPiano) · [Accurate Salamander](https://www.ir.isas.jaxa.jp/~cyamauch/AccurateSalamander/)
- [MusicGen weights licence discussion (CC-BY-NC 4.0)](https://huggingface.co/spaces/facebook/MusicGen/discussions/8)
- [Stable Audio 3.0, Stability AI](https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models) · [Music Business Worldwide on output ownership](https://musicbusinessworldwide.com/stability-ai-launches-new-audio-models-that-can-generate-6-minute-music-tracks) · [Stability licensing explainer](https://stability.ai/explainers/stable-audio-vs-competitors-licensing-export-rights-and-self-hosting-compared)
- [ACE-Step v1 model card (Apache 2.0)](https://huggingface.co/ACE-Step/ACE-Step-v1-3.5B) · [ACE-Step 1.5 base](https://huggingface.co/ACE-Step/acestep-v15-base/blob/main/README.md)
- [Pianoteq concert-pitch values, Modartt forum](https://forum.modartt.com/viewtopic.php?id=8530) · [430 Hz issue](https://forum.modartt.com/viewtopic.php?id=7845) · [Pianoteq 8 Standard pricing](https://www.greenmusicians.com/en/virtual-synth-keyboard-organ-software/modartt/9981-modartt-pianoteq-8-standard-3701701205288.html)
- [Spitfire: royalty-free recordings](https://support.spitfireaudio.com/en/articles/11815239-are-spitfire-audio-sample-libraries-royalty-free-and-can-i-use-them-on-commercial-recordings) · [LABS → Splice INSTRUMENT](https://www.musicradar.com/music-tech/for-the-first-time-were-moving-beyond-samples-splice-unveils-free-plugin-and-virtual-instrument-platform-with-hundreds-of-free-presets)
- [US Copyright Office, AI report Part 2](https://copyright.gov/newsnet/2025/1060.html) · [LoC blog summary](https://blogs.loc.gov/copyright/2025/02/inside-the-copyright-offices-report-copyright-and-artificial-intelligence-part-2-copyrightability/)
- [YouTube channel monetisation policies](https://support.google.com/youtube/answer/1311392) · [TubeFilter on the July 2025 update](https://www.tubefilter.com/2025/07/03/youtube-crackdown-repetitive-non-original-content/amp/)
- Calamassi D., Pomponi G.P. (2019), "Music tuned to 440 Hz versus 432 Hz and the health effects: a double-blind cross-over pilot study", *Explore* 15(4). Cited from memory, not re-checked in this session.
