# v011 — Housewife vs Club Girls

## Current version: voiceover, tight cut

This is the retention cut. It has no empty seconds:

- The five narration lines play back to back, at most 0.13 s apart.
- The picture ends on the last word, followed by an end hit.
- A silence detector at −40 dB finds no silent stretch of 0.3 s or longer.

**Export:** `exports/housewife-vs-club-girls.mp4`

| Property | Value |
| --- | --- |
| Resolution | 1080×1920 |
| Frame rate | 30 fps |
| Duration | 24.25 s |
| Loudness | −14.0 LUFS |
| Peak | −1.7 dBFS |
| Black frames | 0 |

- **Project:** `v011-club-girls-vs-housewife.fcproj`, sequence "Short 9x16 VO". It was rebuilt in place.
- **Build:** `scripts/v011-build-vo.py`
- **Captions:** `housewife-vs-club-girls.srt`
- **Narration:** `audio/vo_N1..5.wav`, from Kokoro af_bella at 1.0 via `scripts/v011-narration.py`. The lines start at 0.05, 3.8, 7.85, 13.68 and 20.05 s.
- **Club music and SFX:** `scripts/v011-synth-phonk.py` writes `audio/music-phonk.wav` and `audio/sfx-v2.wav`. The music is an original phonk/funk-style beat, ducked by 7 dB under the narration.
- **Housewife audio:** the clips' original audio, at −13 dB under the narration, from 7.75 to 20.0 s. It plays as one continuous bed rather than cut with the picture: take A from 0.1 s, then take B from 0.1 s, joined by a 12-frame crossfade at 14.05 s.
- **Clip endings avoided:** both housewife takes slow almost to a stop, and their audio fades out, after about 6.6 s. None of that footage is used.
- **Effects:** the same set as the v009 dynamic and v010 story cuts:
  - Cuts on narration phrases: 0.5–0.9 s for the club girls, 1.6–2.7 s for the housewife.
  - Punch-ins from 165 % to 150 % on wide shots.
  - Zoom-blur, cross-zoom and flash transitions, with white dips into the housewife and into the cover.
  - A label pop and a caption pop.
  - A whoosh on every cut, and impacts on section hits.
  - A stutter at 3.75 s and a tape-stop into the switch.
  - A riser into the final drop.

| Time | Picture | Narration |
| --- | --- | --- |
| 0–3.8 | Club girls, cutting wide → both → cyber-goth girl → pastel-pink girl → wide. Label **CLUB GIRLS**. | "Club girls versus a housewife. Who really has the better moves?" |
| 3.8–7.75 | Club girls, cutting both → pastel-pink girl → wide → push in on faces → cyber-goth girl → wide | "The club girls: perfectly synced, robotic, every beat on point." |
| 7.75–10.45 | Housewife, take A from 0 s: wide reveal after a white dip. Label **AND THE HOUSEWIFE?** | "And the housewife? No neon," |
| 10.45–12.6 | Take A from 2.85 s: arms up and hands in hair, push 150→175 % | "no choreography. Just her living room" |
| 12.6–14.2 | Take B from 5.05 s: hair flip, pulling out from 230 % to 150 % | "and pure good vibes. She's not" |
| 14.2–15.8 | Take A from 5.0 s: hair down and smiling, push 150→185 % | "performing for anyone. Just" |
| 15.8–18.4 | Take B from 0.1 s: side-to-side bounce, push 200→215 % | "dancing like nobody's watching… and" |
| 18.4–20.0 | Take B from 2.88 s: face close-up. Label **UNBEATABLE!** | "that smile? Unbeatable." |
| 20.0–21.0 | Quick swap with a flash on each cut: club girls, then housewife | "So who wins?" |
| 21.0–24.25 | The cover card, revealed with a white dip and a 135 % → 115 % punch-in, then a push to 121 %. End hit at 23.95. | "Club girls, or the housewife? Tell us in the comments!" |

## Previous version: music only (kept)

- **Export:** `exports/housewife-vs-club-girls-music-only.mp4`, 19.5 s
- **Sequence:** "Short 9x16", built by `scripts/v011-build-short.py`
- **Audio:** `audio/music-bed.wav` and `audio/sfx.wav`, from `scripts/v011-synth-audio.py`

## Footage vs. brief

- The housewife clips show a blue hoodie, yellow top and teal shorts, not the gray-and-pink tracksuit on the cover.
- The club clip is set in a white room with blue curtains, not a neon club.
- No clip shows the split screen, so the cover image is used for the final comparison.
