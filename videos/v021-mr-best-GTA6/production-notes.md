# v021 — Mr Best Robbed Me in GTA 6: production notes (rough cut 1)

| | |
|---|---|
| Project | `v021-mr-best-gta6.fcproj` (FilmCraft, 1920×1080, 30 fps) |
| Export | `exports/v021-mr-best-gta6.mp4`: 1:17.0, H.264 + AAC 48 kHz stereo, YouTube 1080p preset, normalised to −14 LUFS |
| Build | `spec.json` → shortkit plan / narrate / build / export / qc, then one extra pass that adds native clip audio and SFX (see "Audio") |
| Target | 3:00–3:25. **Not reached; see "Runtime gap".** |

## 1. Asset manifest

All 14 clips are 1280×720, 24 fps, 7.93 s, with AI-generated audio. All stills are about 1672×941 (16:9), except `eqwewq.png` (1633×775).
No source file was changed.

### Clips

| # | File | Characters | Content | Audio | Use |
|---|---|---|---|---|---|
| 1 | `scene-1.mp4` | Victim (POV) | POV hands with an open book on a bench. Grass lawn, waterfront skyline | Quiet ambience | **Used**: 0–5.4 s opening, 5.4–7.9 s outro |
| 2 | `Man_reading_book_on_bench_f4a1ca7a.mp4` | Victim (POV) | POV book on a bench by the promenade, pink buildings, flowers | Quiet ambience, a page-turn swell at 0.5 s | **Used**: full clip, opening. The location differs from the robbery lawn |
| 3 | `Character_walking_in_park_.mp4` | Mr Best | Mr Best walks into "Ocean Park" through a gate. Game HUD (portrait, $11, minimap) | Ambience | **Used**: 3.0–7.9 s (from behind). ⚠ **No cap** in this clip |
| 4 | `A_robbery_scene_7776fdb3.mp4` | Mr Best, victim POV | Points a small white toy-like prop: "Give me all you got!", then reaches for the wallet. Park lawn, bins, VICE CITY sign | Line at 0.4–1.5 s, then a bed (−28 dB) | **Used**: 0–2.2 s hook (175 % crop hides a **burned-in caption** "Give me Give me all you got!" that is on screen 0–1.9 s), 2.2–7.9 s robbery |
| 5 | `Man_trading_wallet.mp4` | Mr Best, victim POV | Chocolate bar in hand, takes the brown wallet, opens it, pockets it | Short bursts at 2.7–7.1 s (chewing or speech; not transcribed) | **Used**: full clip |
| 6 | `Police_officers_approaching.mp4` | Mr Best, victim (3rd person), both officers, cruiser | Officers run in. The dark-haired lead grabs Mr Best. Mr Best holds the chocolate and wallet | Shouts at about 2.3–3.8 s and 4.9–7 s (words not verified) | **Used**: 2.9–7.9 s hook flash-forward, 0–2.9 s police arrival |
| 7 | `Man_entering_store_with_toy_460ff281.mp4` | Mr Best variant | Convenience-store hold-up with a water gun | — | Not used: other story, different hoodie ("Mr.BEST" print), no cap |
| 8 | `Man_walking_with_money_from-911.mp4` | Mr Best variant | Leaves a "9-11" store with cash and a water gun | — | Not used: other story, inconsistent costume |
| 9 | `Man_following_woman_to rob.mp4` | Player POV, woman | POV follows a woman on the promenade, holding a pistol | — | Not used: other story, unsuitable |
| 10 | `Player_chasing_wheelchair.mp4` | Player POV, man in a wheelchair | POV chases a wheelchair user | — | Not used: other story, unsuitable |
| 11 | `chasing-old-lady.mp4` | Other man, elderly woman | Chases an old woman with a banana | — | Not used: other story, different robber |
| 12–14 | `Player_walking_along1/2/3.mp4` | Player POV | POV walks the promenade holding a banana or a white object. HUD | — | Not used: the player's sleeves don't match the bench POV, and there is no story beat for it |

### Stills

| File | Content | Use |
|---|---|---|
| `Chocolate Offer in Vice City.png` | Mr Best holds a chocolate bar and takes the wallet (POV) | **Used**: "end of it" + sirens beats |
| `Vice City Police Chase.png` | Mr Best (wallet + chocolate), both officers running, cruiser | **Used**: escape beat. Best thumbnail base |
| `Vice City Arrest on a Tropical Street.png` | Both officers restrain Mr Best, police car | **Used**: arrest |
| `Robbery Leads to Jail.png` | Orange jumpsuit, cap, gripping bars. Baked-in text "ROBBERY CAN TAKE YOU TO JAIL" | **Used**: close-up on the face (text cropped out), then a pull-out to show the text |
| `Vice City Park Showdown.png` | Robbery POV, but with a black censor box over the prop and a burned-in subtitle | Not used (duplicate of clip 4, and has a censor box) |
| `thanks-for-robbery.png` | Robbery POV with a realistic pistol and the text "Thank you Mr.Feastables" | Not used: realistic gun, and the real brand name |
| `Banan on virtual game.png`, `Boardwalk Adventure.png`, `Vice City Boardwalk Adventure.png`, `Vice City Boardwalk Escape.png`, `Tropical Ocean Park Adventure.png`, `Mr. BEST on the Vice City Promenade.png`, `Candy Shop Chase…png`, `Mr Best's Gummy Bear Getaway.png`, `Playful Convenience Store Showdown.png`, `Vice City Wheelchair Chase.png`, `eqwewq.png`, `fewfwcsd.png`, `sadsda.png` | Other storylines (promenade POV, candy shop, store, wheelchair, old lady). Some have black censor boxes | Not used |

## 2. Timeline (as built)

| Time | Section | Picture | Label | Narration / audio |
|---|---|---|---|---|
| 0:00.0 | Hook | Robbery clip 0–2.2 s, 175 % | A FICTIONAL GTA-INSPIRED AI PARODY · "GIVE ME ALL YOU GOT!" | Mr Best's line (native audio) |
| 0:02.2 | Flash-forward | Police clip 2.9–7.9 s, slow push | — | "Yep. That's me…" · "By Mr Best." |
| 0:07.2 | Peaceful day | Promenade bench POV (white dip in) | JUST ANOTHER DAY IN VICE CITY... | "Let me rewind." · normal day · bench and book. Tape-stop SFX |
| 0:15.1 | | Lawn bench POV | — | timeshare joke |
| 0:20.5 | Approach | Mr Best walking into the park (HUD) | — | "even reading isn't safe…" · "out of nowhere…" |
| 0:25.4 | Robbery | Robbery clip 2.2–7.9 s (wide, then push) | NEW MISSION: SURVIVE THE ROBBERY | "Mr Best showed up…" |
| 0:31.1 | Wallet | Wallet clip (wide, then push) | WALLET STOLEN! (34.9) | "He wanted MY money!" · chocolate · handed over the wallet. Impact SFX |
| 0:39.0 | | Chocolate still, push | — | "the end of it" |
| 0:42.6 | Police | Chocolate still, face close-up | POLICE DISPATCHED | "something in the distance" · "Police sirens." |
| 0:46.6 | | Police clip 0–2.9 s | — | "Two officers…" + native shouts |
| 0:49.5 | Escape | Police Chase still, push | SUSPECT ATTEMPTING ESCAPE | "serious problem" · "tried to get away…" Whoosh |
| 0:56.6 | Arrest | Arrest still, push | SUSPECT APPREHENDED | "in handcuffs" |
| 1:00.6 | Jail | Jail close-up (dip to black) | MISSION PASSED! | Chime · "next stop? Vice City jail." · pause · Mr Best: "Man… this wasn't worth it." |
| 1:06.9 | Lesson | Jail pull-out, the baked-in text appears | — | "taking someone's wallet…" · "Remember: robbery can take you to jail." |
| 1:14.5 | Outro | Lawn bench POV 5.4–7.9 s | FICTIONAL AI PARODY - NOT A REAL EVENT | "Anyway... back to my book." |

## 3. Audio

- **A1 narration**: 24 Kokoro lines. The narrator is `am_michael` (American male). The jail line uses `am_onyx`, a generic voice, not a clone.
- **A2 music**: **empty, no music.** `shared/music` has only a phonk and a kawaii placeholder track.
- **A3 native clip audio**: 11 clips, aligned to the picture. Dialogue at +2 dB, under narration −7 to −9 dB.
- **A4/A5 SFX**: from the internal `shared/sfx` library only: tape-stop, reverse chime, three label pops,
  two sub impacts, long whoosh, outro chime, short whoosh. All at −12 to −20 dB.
- The spec format can't place source audio, so A3–A5 were added after the build by a one-off pass using
  `timeline.place` (`video:false`, matching `sourceIn` and duration), `clip.rename`, `clip.audioGain`,
  `sequence.addTracks` and `import`.

## 4. QC (exported file)

`exports/v021-mr-best-gta6.qc.json`: **11 pass, 1 fail**

- ok: plan, timeline (17 shots on frame), captions (35 cues, ≤2 lines, approved wording), labels in safe area,
  no label/caption overlap, stream 1920×1080 30 fps h264/aac 48 kHz 2 ch, duration 77.000 s, loudness −14.1 LUFS,
  true peak −1.9 dBTP, no black frames, fresh.
- **FAIL silence**: 9 gaps of 0.3–1.3 s (38.9, 41.8, 46.3, 54.2, 56.2, 59.4, 63.9, 66.3, 73.9 s). All fall on still-image
  sections, where there is no clip audio and no music. A music bed fixes this.
- Visual check (contact sheet + full frames): faces are in frame on every shot, the burned-in caption in the robbery clip is
  hidden, labels are centred, and captions are readable. Costumes match except the cap in the walking shot.

## 5. Runtime gap: why 1:17 and not 3:00

Every on-story clip and still is used once, at 1×, with no repeats. That gives 77 s. Reaching 3:00 under the brief's own rules
(no slow motion, no repeated scenes, no long static images, no invented events) needs about **100 s more on-story footage**.
These shots would close the gap, in priority order:

1. **Escape**: Mr Best turns and runs, and the officers chase him across the park (3rd person, 2–3 clips). At the moment this is one still.
2. **Arrest**: handcuffing close-up with a cuff click, Mr Best's reaction, the cruiser lights (2–3 clips). At the moment this is one still.
3. **Jail**: Mr Best at the bars saying "Man... this wasn't worth it." (lip-sync clip), and the cell door closing. At the moment this is one still.
4. **Wallet and chocolate comedy**: chocolate bite close-up, wrapper, the victim's hands shaking (1–2 clips).
5. **Police arrival**: wide shot of the cruiser pulling up, a dispatcher radio insert, the lead officer shouting "POLICE! DROP THE WALLET!" (1–2 clips).
6. **Opening**: wider establishing shots of the lawn park where the robbery happens, so the location matches the robbery (1–2 clips).

## 6. Missing or unverified, needs the owner

- **Music**: none suitable and licensed is available. Add a track to `shared/music/tracks.csv`. Calm opening, tension from
  the robbery through the police, triumphant at the arrest.
- **SFX not in the library**: birds, page turn, footsteps, wrapper, chewing, police radio, sirens, handcuffs, jail door.
  The edit says "Police sirens" without a siren sound.
- **Clip dialogue not transcribed**: the installed FilmCraft has no speech-to-text, and no other model is installed. The police and
  wallet clips have speech-like bursts that are not captioned. Please listen to 0:31–0:39 and 0:46–0:50. If an
  officer says "Police! Drop the wallet!", it can be added as an on-screen line.
- **Missing from the brief's graphics**: the fictional minimap and the animated wanted stars. Only the text mission cards are in.
- **Continuity**: Mr Best has no cap in the walking shot (0:20–0:25). The two bench shots are in different locations.
- **Likeness and brand risk**: the costume uses a logo close to the real creator's. Please review before publishing (see `youtube-metadata.md`).
- **Not checked in the live app**: the project was built and checked headless (media online, export has no offline media). The live
  FilmCraft app has the v020 project open, and that was left alone.

## 7. Tooling change

`scripts/shortkit-export.py` + `scripts/shortkit/house_style.json` have a new optional `export.loudness_lufs` key (default `null`,
so other videos don't change). It passes `loudnessLufs` to FilmCraft for presets that don't normalise, like the landscape
YouTube preset. All shortkit tests pass (88 tests).
