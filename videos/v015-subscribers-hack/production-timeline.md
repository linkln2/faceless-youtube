# v015 — Get More Subscribers

Asian Girls Style · YouTube Short · **7.867 s (236 frames)** · 1080×1920 · 30 fps · H.264 / AAC 48 kHz stereo

## Files

- **Export:** `exports/v015-get-more-subscribers.mp4`. Exported from the live FilmCraft app with the "YouTube Shorts 1080×1920" preset.
- **Project:** `v015-get-more-subscribers.fcproj`, sequence "Get More Subscribers 9x16".
- **Spec:** `spec.json`.
- **Voice:** `audio/original-voice.wav`. This is Video 1's own audio, unchanged except for two things: it is trimmed to 7.867 s (the speech ends at 7.76 s) and has a 40 ms fade-out at the very end. There is no TTS and no time compression.
- **Captions:** `v015-get-more-subscribers.srt`.
- **QC:** `exports/v015-get-more-subscribers.qc.json` and `exports/v015-get-more-subscribers.contact.jpg`.

## Why the Short is 7.9 s, not 12–13 s

Video 1 is 7.93 s long and the speech fills 0.0–7.76 s. Reaching 12–13 s would mean padding with filler or slowing the speech down, which the brief rules out. The Short ends 0.1 s after the last word.

## Sources

| Clip | What it is | Used for |
|---|---|---|
| `1. start here - more subscribers  Woman_speaking_to_camera.mp4` | Video 1: talks to camera while the camera pushes in from full body to a face close-up | Hook; the close-up on "Don't believe me?"; the whole audio track |
| `Woman_dancing_in_living_room_d7da360c.mp4` | Video 2: arm flexes, a spin, hands at her face while smiling | "use this sound… 100 new subscribers" |
| `Woman_dancing_in_living_room_f8fadb26.mp4` | Video 3: hands on hips facing camera, sways | "Try it yourself." |

## Word timings and edit

Word timings come from whisper.cpp (`small.en`, run locally). The text matches the script exactly, with "a hundred" shown as "100".

| Time | Words | Picture | On screen |
|---|---|---|---|
| 0.00–1.93 | "If you're a small content creator," | Video 1 at 0.0–1.93, lip-synced, framed tighter with a slow pull-out | Caption "IF YOU'RE A", then the yellow label **SMALL CONTENT CREATOR?** |
| 1.93–3.80 | "use this sound to gain at least" | Video 2 at 0.2 s: arm flexes, mid shot (whoosh on the cut) | Captions "USE THIS SOUND" and "TO GAIN AT LEAST" |
| 3.80–4.63 | "100" | Video 2 at 5.9 s: hands at her face, smiling, face framing with a punch-in. A music downbeat lands on this cut. | **100** pops in yellow, with **NEW SUBSCRIBERS** below it and a sparkle accent |
| 4.63–5.67 | "new subscribers." | Video 2 at 3.7 s: spin, wide | (label continues) |
| 5.67–6.73 | "Don't believe me?" | Video 1 at 5.67 s: close-up, lip-synced, with a punch-in | Caption "DON'T BELIEVE ME?" |
| 6.73–7.87 | "Try it yourself." | Video 3 at 0.9 s: facing camera, slow push-in (whoosh on the cut) | Pink label **TRY IT YOURSELF! ♥** |

- **Captions:** each word appears either as a caption or as a highlighted label, never both, so no text is duplicated. Everything sits below her chin and inside the safe area.
- **Music:** the supplied KATSEYE "Gnarly" clip, offset so a downbeat lands on the "100" cut and ducked under the voice.
- **SFX:** two soft whooshes and one sparkle accent.

## QC

PASS: 12 checks pass, 0 warn, 0 fail.

| Check | Result |
|---|---|
| Loudness | −14.0 LUFS integrated |
| True peak | −2.2 dBTP |
| Duration | 236 frames, matching the plan |
| Black frames | none |
| Silence | none |
| Caption layout | no overlap with labels |

## Notes

- **Music licence:** the KATSEYE track is commercial and label-owned, and its licence is unknown. Expect a Content ID claim or muting on YouTube; on TikTok and Reels, add the official sound in-app.
- **Rocket emoji:** FilmCraft text cannot draw 🚀, so the "100" label uses colour and the scale-pop instead. The ♥ symbol is supported and is used.
- **Noise reduction:** none was applied. The background noise in the clip's pauses is about −45 dB and isn't audible under the music.
