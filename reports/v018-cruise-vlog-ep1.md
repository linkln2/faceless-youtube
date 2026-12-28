# v018: AI Travel Vlog Ep. 1, Japan & South Korea Cruise (draft 2: new voiceover)

Date: 2026-11-20 · Folder: `videos/v018-cruis-ship/`

## Deliverables

| | |
|---|---|
| Draft MP4 | [exports/v018-cruise-vlog-ep1.mp4](../videos/v018-cruis-ship/exports/v018-cruise-vlog-ep1.mp4) (66.3 s, 1080×1920, 60 fps, H.264 + AAC, -14.0 LUFS, true peak -2.6 dBTP) |
| FilmCraft project | [v018-cruise-vlog-ep1.fcproj](../videos/v018-cruis-ship/v018-cruise-vlog-ep1.fcproj) |
| Spec | [spec.json](../videos/v018-cruis-ship/spec.json) plus [scripts/v018-add-ambience.sh](../scripts/v018-add-ambience.sh) for the audio the spec can't express |
| Captions | [v018-cruise-vlog-ep1.srt](../videos/v018-cruis-ship/v018-cruise-vlog-ep1.srt) (also burned in) |
| Contact sheet | [exports/v018-cruise-vlog-ep1.contact.jpg](../videos/v018-cruis-ship/exports/v018-cruise-vlog-ep1.contact.jpg) |
| QC data | [exports/v018-cruise-vlog-ep1.qc.json](../videos/v018-cruis-ship/exports/v018-cruise-vlog-ep1.qc.json) |

Source clips were only read; nothing in them was changed. No existing FilmCraft project, TripTrail file or map render was modified. The map was copied into the video folder as `cruise-route-map.mp4`.

## Source clips found

| Clip | Length | What happens | Audio |
|---|---|---|---|
| `Woman_boards_cruise_ship_new.mp4` (opening, replaces the earlier talking take, which is no longer in the folder) | 7.93 s, 720×1280, 24 fps | Selfie in front of the Tokyo International Cruise Terminal sign, better-looking ship behind her | Her speech from about 0.3 to 7.25 s |
| `Woman_boards_cruise_ship_bc1674da.mp4` | 7.93 s | Looks back at the camera, walks into the MSC Bellissima gangway; the camera pans to the sea at about 6.7 s | Harbour and crowd ambience, no speech |
| `Woman_walking_down_ship_corridor_098a2871.mp4` | 7.93 s | Pulls her suitcase down the cabin corridor, smiles at the camera, turns and walks on | Quiet ambience and footsteps, no speech |
| TripTrail map (`cruise-route-map.mp4`) | 51.5 s, 1080×1920, 60 fps | Full route with port labels, flags, ship name and km counter | None |

Identity looks consistent across the three clips: same face, hair, cream outfit, backpack and silver suitcase.

## Edit

| Time | Shot | Sound |
|---|---|---|
| 0.0–7.4 | Tokyo terminal selfie (new take) | Her original voice (natural lip-sync), music bed starts softly, faint sea |
| 7.3–45.3 | Cruise map, re-rendered at pace 1.6 with a 3.4 s pause in Busan and a longer finale (dissolve in) | Her narration, one natural phrase per leg |
| 45.3–52.8 | Boarding the gangway, ending on the sea view (dissolve) | Original clip ambience; "This is going to be unforgettable!" over the dissolve |
| 52.9–60.4 | Cabin corridor (dissolve) | Original clip ambience; "First stop, Muroran in Hokkaido…" voiceover |
| 60.4–68.3 | **Sunset deck** (`Woman_on_cruise_ship_speaking_last.mp4`, dissolve) | Her own voice plus the music bed underneath, which fades out over the last 2.5 s; title **NEXT STOP: MURORAN, HOKKAIDO** from 65.9 s |

## Voiceover (draft 2)

Draft 1's voiceover was rejected as robotic, choppy and processed. Causes and fixes:

| Draft 1 | Draft 2 |
|---|---|
| `af_jessica`, one of Kokoro's lowest-rated voices | **`af_heart`**, Kokoro's highest-rated voice |
| Pitch-shifted +3 semitones (artefacts) | **No pitch processing**; only a clean +5 dB level match and a gentle peak catch |
| 17 short fragments ("Kochi", "and Osaka,") | **12 whole phrases** with natural intonation |
| Map too slow for speech, so lines were chopped to fit | **Map re-rendered faster** (pace 1.6) with a pause in Busan, so phrases fit naturally |

Voice auditions (the same itinerary paragraph, unprocessed) are in `audio/auditions/`: **A** `af_heart` (used), **B** `af_bella`, **C** 60/40 blend. Switching voice means changing `narration.voice` in the spec and re-running narrate and build. Raw TTS files are kept in `audio/tts-raw/`.

Each city is named while the ship sails toward it. The name lands about 0.1 s before the city's label appears; Yatsushiro lands about 1.4 s after, while the ship is docked there. Map labels on the video timeline: Tokyo 8.1, Muroran 12.2, Sakata 15.4, Kanazawa 18.7, Busan 22.4, Yatsushiro 28.4, Kochi 32.1, Osaka 35.2, Tokyo 38.9 s.

| Start (s) | End (s) | Line |
|---|---|---|
| 0.00 | 7.30 | *(her own dialogue, original clip audio)* |
| 9.70 | 13.51 | Starting in Tokyo, we're sailing north to Muroran, in Hokkaido, |
| 14.43 | 15.85 | then heading to Sakata, |
| 17.84 | 19.21 | and beautiful Kanazawa. |
| 20.66 | 23.72 | Next, we're crossing the sea to Busan, in South Korea! |
| 23.80 | 27.64 | I can't wait to explore the city and try some amazing Korean food. *(ship docked in Busan)* |
| 27.72 | 30.78 | Then it's back to Japan, with stops in Yatsushiro, |
| 31.15 | 32.38 | then on to Kochi, |
| 34.65 | 35.49 | and Osaka, |
| 37.20 | 39.27 | before we finally return to Tokyo. |
| 39.60 | 43.78 | Nine port calls, two countries, and so many new places to discover. *(final overview)* |
| 44.00 | 45.79 | This is going to be unforgettable! |
| 56.90 | 60.61 | First stop, Muroran in Hokkaido! I can't wait to show you around. |

Wording changes from the proposed script, made for natural phrasing: "with stops in Yatsushiro, Kochi and Osaka" became "…with stops in Yatsushiro, / then on to Kochi, / and Osaka,"; the two ending sentences are one line. The caption line limit was raised from 22 to 24 characters for this video so "I can't wait to explore" fits on one line.

## Audio

- **Her voice:** original clip audio (an extracted copy is used on the timeline).
- **Music:** *'Eternal Love'* by Twisterium (royalty-free; file provided by the owner). It replaces the generated bed, which sounded dramatic rather than romantic. It runs from the start at -12 dB, ducks -6 dB under speech, builds naturally toward the sunset ending and fades out over the last 2.5 s.
- **Sea:** ~~synthesised wave bed~~ removed at the owner's request (it read as white noise).
- **Sunset clip noise:** the clip's own wind and sea hiss is reduced in the copy used on the timeline (noise reduction + gentle gate between her phrases); her speech is unchanged.
- **Seagulls:** `Seagulls Sound Effect - Sound Effect Direct.mp3` (provided by the owner) under the Tokyo opening and the sunset deck, lowered to -12 dB, soft fades. Check the licence and credit terms of Sound Effect Direct before publishing.
- **Ambience:** the boarding clip's own sound; the corridor clip's sound was removed (it carried white noise) (`scripts/v018-add-ambience.sh`).
- **Measured in the export:** her dialogue -13.6 LUFS; narration -11.8 to -12.3; music-only gaps about -22.5.

## QC

`shortkit-qc`: **PASS** (12 OK, 1 harmless warning: the generated track has no "drop" marker, and this edit doesn't use one).

| Check | Result |
|---|---|
| Every source clip exists | ✅ 3 character clips + map; no placeholders, no offline media |
| Stream | ✅ 1080×1920, 60 fps, H.264 + AAC 48 kHz, 3,642 frames = 60.7 s as planned |
| Loudness / peak | ✅ -14.0 LUFS, -2.6 dBTP (master limiter at -7.5 dB) |
| Black frames / silence | ✅ none |
| Captions | ✅ 21 cues, at most 2 lines × 24 characters; never overlap the title |
| Narration overlap or duplication | ✅ none; each line used once, in order |
| Destination order | ✅ Tokyo, Muroran, Sakata, Kanazawa, Busan, Yatsushiro, Kochi, Osaka, Tokyo, on the map and in the voiceover |
| Dialogue cuts | ✅ her line ends at 6.9 s; the cut and dissolve come at 7.3 s |
| FilmCraft | ✅ project builds and exports headlessly with the house preset |

On the contact sheet: faces are in frame, captions and title are readable, and each caption appears over its matching map port. The end title was shrunk after the first pass because it was clipped at the edges.

## Missing clips and problems needing new generation

1. ~~**Sunset-deck scene: missing.**~~ Added: `Woman_on_cruise_ship_speaking_last.mp4` is now the final scene. There is no sunset-deck video, so the "Follow me, and let's see where this trip will end!" ending isn't in the edit. The episode ends in the corridor with a voiceover and the NEXT STOP title. When the clip exists, it can be added as a 5th section (its placeholder is already in the spec).
2. **Voice match:** the narration is a local TTS voice (`af_heart`), not her own Google Flow voice, so the change from her opening line to the narration is audible. Only narration generated in Google Flow with her voice, or an approved voice-cloning tool, would remove it.
3. **Her opening words are unverified.** FilmCraft's speech-to-text isn't in this build, so I couldn't confirm that she says exactly "Oh my gosh, this is a dream come true!…". Her line has no caption for that reason. Confirm the wording and it can be captioned.
4. **Boarding clip morph (fixed):** the source clip warps at about 6.0 s (gangway and crowd morph into the ship's hull and the sea, and she vanishes mid-step). The shot now ends at 5.5 s, before the morph, so everything after it is 2 s earlier. To get the sea view back, regenerate that clip.
5. **Frame rate:** the character clips are 24 fps on a 60 fps timeline, which gives a slight cadence repeat on those shots. The map plays at its native 60 fps.
5. **Map render:** the map used here is `poc/cruise-map-triptrail/out/japan-korea-cruise-pace1.6.mp4` (38.6 s; `PACE=1.6 ./render.sh japan-korea-cruise`). The itinerary now includes the Busan pause and the longer finale.

## Description credits

> Music: "Eternal Love" by Twisterium (check Twisterium's licence for the exact credit wording).
> Map imagery: NASA Blue Marble; terrain: NASA/METI ASTER GDEM; via NASA GIBS. Coastline mask © OpenStreetMap contributors. Route animation built with TripTrail (MIT).
