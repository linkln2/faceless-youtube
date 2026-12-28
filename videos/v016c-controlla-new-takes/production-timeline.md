# v016c-controlla-new-takes: production timeline

Copy of `v016b-controlla-align-test` (spec id `v016c-controlla-new-takes`), song 2.12-30.22 s = 28.1 s, 843 frames. Headless build only (plan --strict, skeleton, export, qc). Nothing published. v016 and v016b untouched.

## Takes used per line (song time, video = song - 2.12)

| Line | Song | Take / source | Source in x speed per piece | Landmark residual rms/max, ms |
|---|---|---|---|---|
| 7 "I wonder if you have controlla" | 15.15-16.90 | UNCHANGED v016b: `2.bad-songs2.mp4` (shirt) | 4.32 x 1.07 | before 21/39 (8 lm); Clip 4 would be 57/93 in 3 jump-cut pieces (clip is 2x slower than song) so not used |
| 8 "Di way you does control bumpa, uh" | 17.01-18.79 | Clip 1 "better" (pink cat hoodie), section `diway`, video 14.83-16.87 | 0.695 x 1.18 (one shot, no jumps) | before: no synced shot for the first half (dance cover), nurse on words 4-6 only 39/59 (4 lm). After: 28/58 on all 12 lm; 35/58 on the 7 lm of words 4-8 |
| 9 "Whine down, come down anlé sa" | 19.00-20.72 | UNCHANGED v016b nurse (no new take for this line) | 5.79 x 1.25, 6.90 x 0.85 | 17/40 (flag: speed limit) |
| 10 "Féséy brap on di anaconda" | 20.88-22.53 | Clip 2 "best" (red nurse cap), sections `fesey`, `fesey_2`, `fesey_3`, video 18.63-20.63 | 0.32 x 1.25, 1.25 x 1.25, 2.07 x 1.20 (forward jumps of 0.22 s and 0.11 s, alternating mid/close framing) | before: dance cover, no sync. After: 60/103 on 10 lm. Take is 1.5x slower than the song and decelerates, so a single shot would not fit |
| 11 "Coulda, coulda carnival..." | 22.77-24.04 | `coulda` UNCHANGED (hat, 0.47 x 1.25, 31/43, 3 lm); `carnival` now `dance-fill-3.mp4` (green top/shorts, matches the green hat) instead of the doc dance clip | fill 1.0 x 1.0 | Clip 3 takes (-1, -2-best, -3) are 3.1x-5.6x slower than the song (7.9 s..3.9 s for 1.27 s of song). At speed 1.25 their rms is 380-710 ms. Not used. |
| 12, 13 | 24.16-28.17 | UNCHANGED v016b (hat) | | |
| 14 "Féséy brap, uh, féséy brap now" | 28.38-30.18 | Clip 5 (black NY cap, street at night), sections `brap`..`brap_4`, video 25.87-28.10 | 0.22 x 1.25, 1.11 x 1.25, 2.30 x 1.25, 3.20 x 0.9375 (forward jumps 0.14, 0.53, 0.19 s) | before: dance cover. After: 56/114 on 10 lm (take is 1.65x slower and the second half 2x slower) |

Before 15 s: identical to v016b except the owner feedback: `badsongs` source_in 0.106 speed 1.8, `turn` source_in 1.77.

Residuals are in-sample (the fit and the check use the same landmarks), measured from the clips' Demucs vocal stems (`song/clipstems/`), because the raw Veo audio carries background music that confused the alignment. "Before" for lines 8, 10, 14 was a dance cover with no lip-sync, so there is nothing to compare except words 4-8 of line 8.

## Clip findings (visual check, one strip per clip)

- Faces consistent (same woman) in every clip; outfits all differ: Clip 1 better = pink cat-ears hoodie, Clip 1 = lime hat + blue satin, Clip 2 = red nurse cap, Clip 3 = leopard catsuit + cat ears, Clip 4 = lime hat + lime top, Clip 5 = black NY cap, gold chains, night street (OSAKA signage in the background at source y ~120-230). dance-fill-2 leopard catsuit, -3 green crop top and shorts, -4 pink cat onesie, -5 black streetwear.
- Burned-in text: only `Clip 2 ...-reggaeton.mp4` (non-best) shows captions "Féséy" and "on di anaconda" at source y ~1220-1250. The "best" file has none. Not used. No other clip showed captions or watermarks in the sampled frames.
- Singing windows (vocal stem): Clip 1 better 0.46-2.94, Clip 1 0.12-3.10, Clip 2 best 0.03-2.93, Clip 2 0.46-4.72, Clip 3-1 0.8-7.9, 3-2 0.6-5.6, 3-3 0.03-4.0, Clip 4 0.11-3.55, Clip 5 0.24-4.14. All Veo takes are 1.4x-5.6x slower than the song line; the prompt timing (start at 1.0 s, pace) was not followed.
- Clip 4 (wonder): free-fit speed 1.64, clamped 1.25 rms 168; with jump cuts 57/93, worse than v016b's 21/39. Clip 1 (non-better): 2 pieces at 1.25, rms 19, but the owner's "better" gives one shot at 1.18, so "better" was chosen (also lower rms/shot count).
- 7 PNG stills (outfit/look references: pink cat, red nurse, lime hat, leopard, blue satin, hip-hop streetwear, etc.) not used.

## QC (final export `exports/v016c-controlla-new-takes.mp4`)

QC PASS, 11 pass, 0 warn, 0 fail. 1080x1920, 30 fps, 843 frames (28.100 s), -14.0 LUFS, true peak -2.7 dBTP. Pytest: 88 passed.
Build fix: a shot's length snaps to whole source frames (24 fps clips), so `brap_4` speed was set to 0.9375 (12 source frames in 16 timeline frames); at 0.9324 the export was 844 frames and QC failed. `OSAKA` sign removed from the Clip 5 crops by raising the framing centres (checked on the top 260 px of 4 frames).

## Comparison files (`compare/`)

`A-segment-song15-30.mp4` (original v016 export, video 12.88-28.10 s), `B-segment-song15-30.mp4` (this export, same span), `A-vs-B-side-by-side.mp4` (A left, B right, song audio from A). `lipproxy-A.json`, `lipproxy-B.json` (EXPERIMENTAL).
MediaPipe proxy (best lag ms / r; r at zero lag), spans of the three new shots:

| Shot | A | B |
|---|---|---|
| diway | -40 / 0.30; 0.24 | -260 / 0.38; -0.11 |
| fesey | -300 / 0.42; 0.15 (26 of 51 frames had a face) | +110 / 0.28; 0.02 |
| brap | -80 / 0.06; -0.09 | +240 / 0.27; -0.21 |

The proxy does not show B better synced (zero-lag correlations are no higher); it is noisy and not a lip-sync measure.

## Remaining issues

- Not judged by eye; the owner must watch the side-by-side. Landmark residuals are in-sample.
- Lines 10 and 14 need jump cuts (forward, 0.1-0.5 s) because the takes are 1.5-2x slower than the song; the 0.53 s jump in `brap_3` is the most visible.
- Outfit/background changes in the new takes (pink cat, nurse, street) differ from the surrounding hat/blue-satin shots; the Clip 5 street look is a different setting.
- Line 11 still has no lip-synced take (Clip 3 is 3-5x too slow); `coulda` stays on the old hat clip.
- Not opened in the FilmCraft app (headless only).
