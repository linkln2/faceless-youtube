# Music-first singing pipeline: Phase 1 result

19 November 2026. Test on an isolated copy of *Controlla*. The original `videos/v016-controlla-singing/` was only read (file times unchanged). Nothing was generated, published or paid for.

## 1. What was built

| Tool | Path | What it does |
|---|---|---|
| Song analysis | `scripts/shortkit-song.py` (+ `scripts/shortkit/song.py`) | Demucs stem (cached by file hash and range), beat grid (shortkit beats), vocal bursts, whisper.cpp text per burst, line and word timing in the **user's spelling**. Writes `song.json`, `lyrics-timing.json` (the correction file), `lyrics.lrc`, `lyrics.srt`. |
| Storyboard | `scripts/shortkit-storyboard.py` (+ `scripts/shortkit/storyboard.py`) | Sing or dance decision per line, `storyboard.json`, `shot-sheet.md`, draft `spec.draft.json`, and `new-takes.md` with Flow prompts. Reads `lyrics-timing.json` only. |
| Aligner | `scripts/shortkit-align.py` (+ `scripts/shortkit/lipalign.py`) | Syllable landmarks (stem vs clip audio), constant-speed sub-shots, written straight into `spec.json`, plus `align-report.json`. |
| Mouth proxy | `scripts/shortkit-lipproxy.py` | EXPERIMENTAL. MediaPipe mouth aperture vs vocal level. Runs in `~/.venvs/mediapipe`. |
| Tests | `scripts/tests/test_song_align.py` | 12 tests. Whole suite: **88 passed**. |

New installs: `~/.venvs/mediapipe` (mediapipe 1.2.3, opencv-python-headless, numpy, soundfile) and `shared/models/face_landmarker.task` (MediaPipe's official model, 3.7 MB). Nothing else.

Usage (from the workspace root):

```
~/.venvs/shortkit/bin/python scripts/shortkit-song.py <song.mp3> <lyrics.txt> --start 0 --end 34 --out <dir> [--lines 0:14] [--set 9=19.00:20.72]
~/.venvs/shortkit/bin/python scripts/shortkit-storyboard.py <config.json> --out <dir> [--align-report <align-report.json>]
~/.venvs/shortkit/bin/python scripts/shortkit-align.py <spec.json> --config <align.json> [--dry-run]
~/.venvs/mediapipe/bin/python scripts/shortkit-lipproxy.py <video.mp4> --report align-report.json --stem <vocals.wav> --t0 <video s of file start>
```

**Correction file.** In `lyrics-timing.json`, edit a word or line and set `"source": "manual"` (or `"locked": true`), or use `--set LINE=START:END`. A re-run refreshes everything else and keeps those entries (tested, round trip included). Downstream tools never transcribe again. The aligner keeps the untouched spec as `spec.before-align.json` and always starts from it, so re-running is repeatable.

## 2. Test folder

`videos/v016b-controlla-align-test/` (copied clips, song, lyrics). Spec id `v016b-controlla-align-test`. Only the four singing sections in song 15-24.1 s were rewritten. The rewrite aborts if any other cut would move; the duration stays 843 frames.

- Build, export and QC were run headless with the standard commands. **QC PASS, 11 pass, 0 warn, 0 fail** (1080x1920, 30 fps, 28.100 s, -14.0 LUFS, true peak -2.7 dBTP).
- Comparison files in `compare/`: `A-segment-song15-24.mp4` (original export, video 12.98-21.98 s), `B-segment-song15-24.mp4` (new export, same segment), `A-vs-B-side-by-side.mp4` (A left, B right, song audio). **The owner should watch this one.**
- Other outputs: `song/` (all song files), `align.json`, `align-report.json`, `storyboard/`, `compare/lipproxy-A.json`, `compare/lipproxy-B.json`.

## 3. How well did each piece work

**Lyric timing (automatic).** Demucs and the burst detector are solid (27 bursts found, matching the earlier hand list). whisper.cpp's own word times were **not usable** on this song: they drift by 0.3-2 s, so I used whisper only for text. The line-to-burst assignment (syllable-rate model plus per-burst whisper text) placed lines 0-8 correctly with no help. **Lines 9-14 (the second half of the chorus) were wrong automatically and I corrected them with `--set`** from the known burst list. So the correction file is needed, not optional. Word starts inside a line are syllable-count estimates snapped to onset peaks; good to roughly 50-100 ms, not syllable-accurate. The earlier automatic result is kept in `song/lyrics-timing.auto.json`.

**Aligner check against my earlier hand measurement.** On "I want to see you control bumpa" (not rewritten, used only as a check) the landmarks match the earlier hand-measured onsets to within about 50 ms for the first eight syllables (for example 24.55 -> 3.96 vs 3.94, 25.31 -> 4.97 vs 4.94). The last syllables differ by more (26.05 -> 5.72 vs 5.89-6.16). A synthetic test also recovers a known offset and a 1.35x slowdown to within 40 ms median.

## 4. A (original) vs B (aligned): per-shot landmark residual

Residual = timing error in ms, in video time, between the song's syllable onset and where the shot puts the clip's matching syllable. **B's numbers are measured on the same landmarks the fit used (in-sample), so they say "fit is consistent", not "looks better".** A's numbers are the original shot parameters on the same landmarks.

| Shot (song line) | Landmarks | A rms / max (ms) | B rms / max (ms) | B pieces (source_in x speed) | Flags |
|---|---|---|---|---|---|
| wonder: I wonder if you have controlla | 8 | 62 / 98 | 21 / 39 | 1 shot, 4.32 x 1.07 (A: 4.26 x 1.20) | none |
| bumpa: control bumpa, uh | 4 | 149 / 213 | 39 / 59 | 2 shots, 4.36 x 0.85, 4.83 x 1.00 | backward jump (-94 ms), speed limit |
| whine: Whine down, come down anlé sa | 10 | 278 / 324 | 17 / 40 | 2 shots, 5.79 x 1.25, 6.90 x 0.85 | speed limit |
| coulda: Coulda, coulda | 3 | 65 / 85 | 31 / 43 | 1 shot, 0.47 x 1.25 | speed limit |

Only `wonder` is a clean result. The other three need either a speed outside 0.85-1.25 or have too few landmarks (4 and 3), so their small B residuals mean little. In `whine` B changes speed from 1.25 to 0.85 at 17.77 s, which will look like a visible speed change. The `bumpa` landmarks are probably unreliable (clip faster than song, 0.74).

## 5. MediaPipe proxy (EXPERIMENTAL, not a lip-sync accuracy)

Mouth aperture per frame vs the stem's loudness, best lag within +-300 ms (+ = mouth after audio) and Pearson r. Spans are only 13-45 frames.

| Shot | A lag / r | B lag / r | r at zero lag A / B |
|---|---|---|---|
| wonder | -30 ms / 0.32 | -260 ms / 0.33 | 0.19 / 0.09 |
| bumpa | 0 / 0.46 | 0 / 0.49 | 0.46 / 0.49 |
| whine | -200 ms / 0.33 | -20 ms / 0.23 | 0.12 / 0.22 |
| coulda | +190 ms / 0.80 | -180 ms / 0.66 | -0.33 / -0.56 |

**Reading:** the proxy is noisy and does not show a clear improvement in B. Correlations are low (0.1-0.5 at zero lag) and the best lags jump around by 200 ms or more, which is mostly the small number of frames. I cannot claim B is better synced from this. Face detection worked in every frame. The numbers are only useful for a larger comparison.

## 6. Honest remaining problems

- B has **not been judged by eye**. Only the owner can say whether it looks better; use the side-by-side file.
- In-sample residuals only. No independent measure of improvement exists yet (the proxy is inconclusive).
- Veo's slow singing is the limit: where the fit needs more than 1.25x, the tool either breaks the shot into forward jump cuts or flags it. It cannot make an unusable take usable.
- The automatic lyric line timing needed manual correction for 6 of 15 lines here. Word starts inside lines are estimates.
- Landmarks come from audio onsets, so they depend on Veo's a cappella track being clean. Clips with Veo burned-in captions still need the framings that exclude them (the framings are not changed by the tool).
- Not tested: opening the saved test project in the FilmCraft app (headless only, as instructed).

## 7. Lines that need new Flow takes

Existing clips cannot reach acceptable sync for these lines (speed limit hit or fewer than 3 reliable landmarks). Full ready-to-paste prompts, with exact word times, are in `videos/v016b-controlla-align-test/storyboard/new-takes.md`. Nothing was generated.

| Line | Song time | Why |
|---|---|---|
| 8 "Di way you does control bumpa, uh" | 17.01-18.79 s (1.78 s, 9 syllables, 5.1/s) | Veo's take is about 1.8x too slow; only 4 landmarks matched |
| 9 "Whine down, come down anlé sa, uh" | 19.00-20.72 s (1.72 s, 10 syllables, 5.8/s) | Needs 1.25x then 0.85x; clip lacks "sa, uh" |
| 11 "Coulda, coulda carnival di club or a bar, uh" | 22.77-24.04 s (1.27 s, 13 syllables, 10.2/s) | Far faster than Veo can sing. Recommend two takes: "Coulda, coulda" (22.77-23.4 s) and "carnival di club or a bar, uh", or keep it as a dance cutaway |

Each prompt asks for one phrase, a cappella, silent until 1.0 s, singing starting at exactly 1.0 s with the end time and syllable pace, and ends with "No on-screen text, no subtitles, no captions, no watermark." The storyboard also marks lines above 5.5 syllables per second as dance cutaways by default (adjustable: `max_syl_rate`).

## 8. Recommended next phase

1. Watch the A|B file and tell me whether B is better on "wonder" and whether the speed changes in B are acceptable.
2. Generate the three new takes above (Flow, with the supplied prompts) and run `shortkit-align.py` on them; takes made to the exact timing should need speed close to 1.0 and one shot each.
3. Improve the weakest link: automatic line timing for the second half of the chorus (use per-burst text with a stricter model, or accept a 2-minute manual check of `lyrics-timing.json` per song).
4. Only after that, consider a real lip-sync model for lines where a take is close but not exact. The MediaPipe proxy needs longer spans (whole video) before it means anything.
