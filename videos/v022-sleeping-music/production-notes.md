# v022 — Japanese cozy rain ambience: production notes (preview stage)

## Assets found

| File | Properties | Notes |
|---|---|---|
| `Gentle_rain_in_Japanese_room_a2064756.mp4` | H.264 High, **1280×720**, 24 fps, Rec.709, 7.917 s (190 frames); AAC 48 kHz stereo | **The only clip.** The brief expects four (32 s). No Nano Banana master image or other references in the folder |
| `528Hz Solfeggio Love Frequency Music  Healing DNA Repair  Royalty Free Meditation Music - Healing Meditation Music.mp3` | MP3 320 kbps, 48 kHz stereo, **4270.56 s = 1:11:10.56** (not exactly 4271) | Artist tag "Healing Meditation Music". −21.9 LUFS integrated, peak −7.1 dBFS, LRA 3.9 LU, no clipping. Starts at speaking level (needs a short fade-in), tapers off at the end |

## Clip inspection

- **Camera is not stationary.** The clip pushes in and pans steadily: 2.8 % zoom and about 52 px of drift over 8 s. Looping it as-is
  would jump back every 7.9 s. The seam difference is 18× a normal frame step.
- **Brightness** is steady (luma 51.3–52.5). The fireplace flicker is natural and subtle. The cat stays still; its apparent movement was camera drift.
- **Rain** is steadier and more streaky than "very light, sparse". That comes from the generation and can't be fixed in the edit.
- **Clip audio**: a constant low rain-like bed (about −46 dB) with silence padded at the very end. **Not used**, because it would
  repeat every 7 s, and the brief puts the music first.

## What was done

1. **Camera lock**: each frame was warped (perspective/homography, fitted on the room with the rainy window ignored,
   then smoothed over time) to the middle frame's position. Leftover drift is under 0.4 px. The edges the warp leaves empty
   were cropped (96.25 % of the frame kept), then the frame was scaled once with Lanczos to 1920×1080. No sharpening or grading.
2. **Loop**: the last 24 frames (1 s) are crossfaded into the first 24. The loop is 166 frames = **6.917 s**.
   The join step is 1.07 against a typical step of 0.57 and a 99th percentile of 1.02, so it sits in the normal range of motion. There is
   no visible ghosting at the crossfade midpoint, and the cat, lamp and fire match across the join.
3. **Master loop**: `exports/v022-master-loop-1080p.mp4`, H.264 High, CRF 14, 24 fps, closed GOP. It is encoded once, and every
   repetition is stream-copied.
4. **Preview**: `exports/v022-preview-1min.mp4` is the loop ×9 (62.25 s), stream-copied, over the first minute of the soundtrack
   (+4 dB static gain, 1.5 s fade-in, 2.5 s fade-out, AAC 320 kbps). 1920×1080, 24 fps, H.264 + AAC, 94.3 MB.
   No black frames, video and audio both 62.250 s, −18.3 LUFS, true peak −5.9 dBFS.

## Not done, and why

The full 1:11:10 video was **not** rendered. With one clip, the loop is 6.9 s instead of 32 s, so the same rain pattern repeats
617 times. The brief asks for four clips and, if any are missing, a preview plus a report.

Needed for the planned 32 s loop: **clips 2, 3 and 4**, generated from the same start image and camera. Ideally the camera
is told to stay locked off, since this clip drifts. The same camera lock and loop treatment applies to all four.

When ready (all four clips, or approval to use this single clip), the full export is one pass: video stream-copied, audio
encoded once, cut at the audio length (4270.56 s). Only the two files in `exports/` were written. No source file was changed.

## Open questions for the owner

- **Music licence**: the file is labelled "Royalty Free", but the source and licence aren't recorded. Please confirm the terms allow
  monetised YouTube use and whether attribution is required. The track isn't in `shared/music/tracks.csv`.
- **Loudness**: I added +4 dB of static gain (dynamics unchanged) because the track is quiet at −21.9 LUFS. Remove it if you prefer the original level.
- **Rain/fire sound**: none in the mix. The music alone fits the video. A non-repeating rain bed would need an owner-supplied long recording.

---

## Update 2026-11-22: four clips, stabilized master loop

### New clips (all 1280×720, 24 fps, 190 frames, 7.93 s)
| # | File | Finding |
|---|---|---|
| 1 | `Gentle_rain_in_Japanese_room_a2064756.mp4` | Push-in/pan drift (see above) |
| 2 | `Cat_resting_in_rainy_bedroom_11756061.mp4` | Slight drift. About 7 % brighter than clip 1 |
| 3 | `Cat_sleeping_inside_cozy_bedroom_7253dc64.mp4` | **Morph**: until about frame 120 the right wall shows shoji screens and no stove. It becomes the glass doors and stove by frame 126. Drifts by more than 100 px. Only frames 126–189 (2.6 s) are usable. Short rain-streak burst at frames 146/170 |
| 4 | `Cat_sleeping_near_fireplace_34fd14b3.mp4` | Drift. About 7 % brighter. Steam rises from the mug (subtle new motion) |

The clips are separate generations, not extensions of each other. After alignment their joins differ by 4–8 (mean abs, room area)
against a normal frame step of about 1. The geometry matches, but render details differ (cat fur, bedding), so every join needs a dissolve.

### Processing
1. All four clips were locked to **one camera position** (clip 1, frame 95): homography fitted on the room, rainy window ignored,
   smoothed with a quadratic fit per clip. Brightness was matched to clip 1 with a uniform gain (clip 2 ×0.898, clip 3 ×0.982, clip 4 ×0.901).
   A common crop (92.5 % of the frame) was scaled once with Lanczos to 1920×1080. Written to `stabilized/c1–c4-stab.mov` (ProRes 422 HQ).
   Report: `stabilized/stab-report.json`.
2. **Order** 1 → 2 → 4 → 3 → 1. It has the lowest total join difference (23.6, against 25.5 for 1→2→3→4).
3. **FilmCraft project** `v022-cozy-rain-ambience.fcproj`, sequence "Master loop (stabilized)", 1920×1080, 24 fps:
   clip 1 (src 95–171) → clip 2 → clip 4 → clip 3 → clip 1 (src 12–94). Native cross dissolves: 36 f, 36 f, 24 f, 24 f.
   The loop point falls between frames 94 and 95 of clip 1, so it is continuous by construction.
   **Loop = 502 frames = 20.917 s**, not 32 s, because only 2.6 s of clip 3 can be used.

### Loop QC (`exports/v022-master-loop-stabilized-prores.mov`)
- Frame step: mean 1.02, p99 1.34. Loop seam 0.98. Dissolves max 1.16 / 1.43 / 1.30, and 2.32 in the 4→3 dissolve,
  where clip 3's own rain-streak burst is halved by the dissolve.
- Brightness per second is 41.7–42.6 luma across the whole loop, with no swells at the dissolves.
- Preview `exports/v022-preview-stabilized-3loops.mp4`: 62.75 s, loop ×3 stream-copied, music with +4 dB and fades.
  The loop joins measure 0.90 (below the mean step). No black frames, −18.3 LUFS, true peak −5.9 dBFS.

### Exports (all kept)
- `exports/v022-master-loop-stabilized-prores.mov`: FilmCraft export, the editing master
- `exports/v022-master-loop-stabilized-1080p.mp4`: H.264 CRF 14, closed GOP, the unit for the long concat
- `exports/v022-preview-stabilized-3loops.mp4`
- The earlier one-clip exports are unchanged.

### References for Google Flow
`references/clip1-original-first-frame.png`, `references/clip1-original-last-frame.png` (1280×720 PNG).

### Full-length render (not done; waiting for approval)
205 loops stream-copied (4287.9 s), cut at the audio length **4270.56 s**. Music encoded once (AAC 320 kbps), with an optional
+4 dB gain and a 1.5 s fade-in. No other change to the original audio file. Takes a few minutes and produces about 6.2 GB.

## Update 2026-11-22 (2): original clip sounds + music

The owner asked for both the clips' own sounds and the music. Replaces the earlier "music only" decision.

- **Clip sounds**: steady rain/room beds (clip 1 −40.6, clip 2 −36.1, clip 3 −40.4, clip 4 −38.8 LUFS). There are no silent tails,
  and they contain natural fire/rain crackles.
- **FilmCraft** (`v022-cozy-rain-ambience.fcproj`, master loop sequence, A1): each segment carries its own original clip's audio,
  frame-aligned with the picture (clip 3 from original frame 138). The gain levels every clip to −38 LUFS (+2.6 / −1.9 / +2.4 / +0.8 dB).
  Constant-power audio crossfades match the video dissolves (36/36/24/24 f). Saved.
- **Loop sound**: `exports/v022-master-loop-clip-audio.wav` (FilmCraft export, 20.917 s, −38.1 LUFS). The sample jump at the
  repeat point is 0.003, so no click. The level across the joins is even, with no dips.
- **Mix**: music +4 dB, plus the clip-sound loop +4 dB (about −34 LUFS, roughly 16 LU under the music), repeated without a gap. Lowered from +10 dB after the owner said the rain was a bit too much.
- **Preview**: `exports/v022-preview-stabilized-3loops-music-rain.mp4` (62.75 s). −17.9 LUFS, peak −3.8 dBFS, no clicks
  at the loop joins. The earlier music-only previews are kept.
- **Full-length plan**: the same mix over 4270.56 s. Video is 205 loops stream-copied; audio is the music plus the clip-sound loop repeated, encoded once to AAC.

## Final render 2026-11-22

`exports/v022-cozy-rain-ambience-1h11m.mp4`: **6,197,046,276 bytes (6.2 GB / 5.77 GiB)**, MP4, H.264 High 1920×1080 24 fps
(102,493 frames, 4270.542 s), AAC LC 320 kbps 48 kHz stereo (4270.560 s). **Container duration 4270.560 s = 1:11:10.56.**

- Video: 204 stream-copied master loops plus an 85-frame tail encoded with identical x264 settings (stream copy alone overshot by
  2.5 frames). The last frame starts before the audio ends. 4270.56 s is not a whole frame at 24 fps (102,493.44).
- Audio: music +4 dB with a 1.5 s fade-in. Clip-sound loop +4 dB, faded out over the last 3 s. Overall 1 s fade-out at the end
  (the music is already near silent there). −17.8 LUFS integrated, LRA 3.8 LU, true peak −2.5 dBFS.
- QC: no black frames, no silence over 1 s, clean decode to the end, frame steps normal in the last 8.5 s.
  Start, middle and end frames all show the same locked camera, lamp, stove, cat and rain.
- Render time: 61 s (video stream copy; audio encoded once).
