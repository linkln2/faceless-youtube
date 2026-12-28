# Free instrument libraries for Mind Charged (GitHub and other sources)

Research done 2026-11-24 for the 432 Hz relaxation-music project.

**How licences were checked:** wherever a GitHub repo existed, I read the licence from the GitHub API and the repo's own LICENSE or README. Secondhand summaries were not used for those.

**What every library here must allow:**
- Commercial use of the music made with it.
- Offline rendering with sfizz, our free renderer. That rules out Kontakt-only and other plugin-only libraries.

## Brass: evaluation

| Library | Licence | What it has | Will it sound natural here? | Verdict |
|---|---|---|---|---|
| **VSCO-2 Community Edition**, [sgossner/VSCO-2-CE](https://github.com/sgossner/VSCO-2-CE), `SFZ` branch (Versilian Studios) | **CC0 1.0** | Solo French horn (sustain, staccato, muted), trumpet (sustain, vibrato, harmon and straight mutes), tenor trombone (sustain, vibrato), tuba (sustain) | **The best free option.** These are real chamber recordings at a moderate distance, with soft pp samples. Horn sustains are 12–15 s, not looped, stereo 44.1 kHz/16-bit, in up to 3–4 dynamic layers. Limitations: one take per note, and sampled every 3–4 semitones only up to C4, then sparsely (D5, F5). So keep horns at or below about D♭4. | **Chosen** (horn sustain only, 86 MB) |
| Sonatina Symphonic Orchestra, [peastman/sso](https://github.com/peastman/sso) | CC Sampling Plus 1.0 | Section of 4 horns plus a solo horn, with looped sustains, legato, marcato and staccato | Older soundfont-quality samples. The section patch is convenient. | **Excluded.** Its own README says some source soundfonts are of unknown origin and licensing. That's too risky for monetised videos. |
| University of Iowa MIS: Horn ([theremin.music.uiowa.edu/MIS.html](https://theremin.music.uiowa.edu/MIS.html)) | Described as "used without restriction" (secondhand sources; confirm on the university's site) | Chromatic horn notes at pp, mf and ff | Recorded in an anechoic chamber (completely dry), mono 16-bit. Needs our own SFZ mapping and plenty of reverb. Clean, but more clinical than VSCO. | Fallback, if VSCO's horn ever falls short |
| Karoryfer War Tuba ([sfzinstruments](https://github.com/sfzinstruments/karoryfer.war-tuba)) | CC0 | Tuba | Aggressive and characterful by design | Not suitable |
| ProjectSAM The Free Orchestra | Free, commercial use allowed (vendor statement) | Section of 8 horns | Lovely, but Kontakt Player only | Can't be used in our free, scripted pipeline |
| Spitfire LABS / BBC SO Discover | Free; royalty-free recordings | Soft brass and strings | Good, but needs an account, the vendor's player app and a plugin host | Out of scope (needs separate approval) |

**Why VSCO's horn sounds most natural for this music:**
- It is a real horn recorded softly in a room.
- Its pp samples are rounded and mellow rather than brassy.
- Combined with our own slow attack (0.9 s), long release (2.2 s), a low-pass filter at 3.2 kHz and reverb, it plays the role of a soft horn trio quietly supporting the harmony.
- A "section" sound comes from three separately panned horn voices rather than a stacked ensemble patch, which keeps it intimate.

## Other instruments we could add later

All of these are CC0 unless noted.

| Family | Library | Notes for sleep / relaxation use |
|---|---|---|
| Strings (sections) | VSCO-2 CE: `ViolinEnsSusVib-Quiet`, `ViolaEnsSusVib-Quiet`, `CelloEnsSusVib-Quiet`, plus tremolo and pizzicato | The "Quiet" sustain patches are ideal for distant, soft string pads. Only 3–4 players per section, so they sound intimate rather than cinematic. |
| Strings (solo) | VSCO-2 CE solo violin and contrabass; [karoryfer-bigcat.cello](https://github.com/sfzinstruments/karoryfer-bigcat.cello); [dsmolken.double-bass](https://github.com/sfzinstruments/dsmolken.double-bass) | Solo cello could play a warm countermelody. Use sparingly. |
| Woodwinds | VSCO-2 CE flute (non-vibrato sustain), clarinet (long sustain), oboe, bassoon; [Ixox.Flute](https://github.com/sfzinstruments/Ixox.Flute) (CC BY 4.0) | Soft flute or clarinet in the low register blend beautifully with horn. |
| Sparkle / "snowfall" colours | VSCO-2 CE glockenspiel, harp, tubular bells, marimba | Use very softly. A few glockenspiel or harp notes would suit the snowy-window shots. |
| Organ / pads | VSCO-2 CE `OrganQuiet`; Karoryfer [caveman-cosmonaut](https://github.com/sfzinstruments/karoryfer.caveman-cosmonaut) (sample-based synth) | A quiet organ gives a sustained pad that is real rather than synthesised. |
| Other keys | [VCSL](https://github.com/sgossner/VCSL) (CC0, 3.9 GB): pianos, harpsichords, many folk instruments | A large grab-bag; check each instrument's quality individually. |
| Noise | **We generate it ourselves** (pink or brown noise in numpy, filtered) | Owned outright, so no licence is needed. "White noise" proper is too bright for sleep music; filtered pink or brown noise is the right choice. |
| Real ambience | **The owner's own recordings** (fireplace, rain, wind) | Already preferred, per earlier feedback. Freesound CC0 files would need a licence check per file. |
| Reverb | **Our own synthetic impulse response** (generated in `src/arrange.py`) | No licence issue. Free recorded impulse responses (for example OpenAIR) are mostly CC BY and would need credit. |

Libraries I rejected for monetised use:
- **jRhodes3d:** its samples are licensed non-commercial only.
- **Maestro Concert Grand:** all rights reserved.
- **Splendid Grand:** its public-domain claim can't be verified.
- **Sonatina:** the sample origins are unknown.

## Sources
- [VSCO-2 CE repo (CC0 LICENSE)](https://github.com/sgossner/VSCO-2-CE) · [VSCO-2 CE info page](http://vis.versilstudios.net/vsco-community.html)
- [sfzinstruments organisation (per-repo licences)](https://github.com/sfzinstruments)
- [Sonatina Symphonic Orchestra repo and README licence note](https://github.com/peastman/sso)
- [University of Iowa MIS](https://theremin.music.uiowa.edu/MIS.html) · [rekkerd.org on Iowa terms](https://rekkerd.org/musical-instrument-samples-from-the-university-of-iowa-electronic-music-studios/)
- [VCSL](https://versilian-studios.com/vcsl/) · [BPB on VSCO CE](https://bedroomproducersblog.com/2016/06/29/vsco-community-edition/)
