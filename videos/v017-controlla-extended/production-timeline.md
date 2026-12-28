# v017-controlla-extended: production timeline

Spec id `v017-controlla-extended`. Song "Controlla - Tera Kòrá.mp3" from 2.12 s (downbeat) to 60.49 s. Export `exports/v017-controlla-extended.mp4`, 1751 frames = 58.367 s, 1080x1920, 30 fps. Built headless (plan --strict, skeleton, export, qc). v016, v016b, v016c untouched; all media copied.

## Section map (video time = song time - 2.12)

| Part | Video | Song |
|---|---|---|
| Intro shouts + bad songs/turn around + chorus 1 (v016c, unchanged) | 0.00-28.10 | 2.12-30.22 |
| Verse 2 dance/outfit montage (no singing shots): "Shock dem 'cause di style electric" .. "mansion ou paka malfunction" | 28.10-42.97 | 30.22-45.09 |
| Chorus 2 "I wonder if you have controlla" .. "féséy brap now" | 42.97-58.37 | 45.09-60.49 |

Song analysis (`song/`, Demucs stem + shortkit-song over 0-62 s with the full lyrics, no manual corrections): verse 2 lines 15-23 span 30.17-44.98; chorus 2 lines 24-31 span 45.13-60.39 (whisper's 45.9/60.1 guess was late). Cross-correlating the vocal stem of chorus 1 against chorus 2: sharp peak at exactly +30.000 s (waveform r 0.105, envelope r 0.81; the stem is not sample-identical, backing ad-libs differ, but the lead phrase timing is the same). So chorus 2 uses chorus 1's measured offsets shifted by +30.0 s (= exactly 900 frames; chorus 2 starts at frame 1289 = chorus 1 'wonder' frame 389 + 900). The end at 60.49 s sits just before the ad-lib burst that starts at 60.49; "now" ends 60.39. The audio therefore ends on a hard cut right after "now"; not on a grid beat (beat 124 = 60.245, beat 125 = 60.71). Not verified by ear.

## Shot list (every section is one constant-speed shot; stills have no source time)

| Section | Video start | Song start | Dur s | Source | source_in | speed | Framing |
|---|---|---|---|---|---|---|---|
| intro_a | 0.00 | 2.12 | 0.93 | dance1 | 1.4 | 1.0 | wide |
| intro_b | 0.93 | 3.05 | 0.93 | doc | 2.9 | 1.0 | wide |
| intro_c | 1.87 | 3.99 | 1.40 | dance1 | 4.3 | 1.0 | wide |
| madrass | 3.27 | 5.39 | 1.30 | hype | 0.0 | 1.0 | face |
| freezy | 4.57 | 6.69 | 0.90 | hype | 2.69 | 1.0 | face |
| gap_a | 5.47 | 7.59 | 1.00 | doc | 4.6 | 1.0 | mid |
| ladies | 6.47 | 8.59 | 0.87 | hype | 4.74 | 1.0 | face |
| gap_b | 7.33 | 9.45 | 0.93 | dance1 | 2.2 | 1.0 | mid |
| ready | 8.27 | 10.39 | 1.10 | hype | 5.78 | 1.0 | face |
| gap_c | 9.37 | 11.49 | 0.90 | doc | 0.5 | 1.0 | wide |
| badsongs | 10.27 | 12.39 | 0.70 | shirt | 0.106 | 1.8 | mid |
| turn | 10.97 | 13.09 | 2.00 | shirt | 1.77 | 1.0 | face |
| wonder | 12.97 | 15.09 | 1.87 | shirt | 4.3212 | 1.0652 | mid |
| diway | 14.83 | 16.95 | 2.03 | pinkcat | 0.6954 | 1.182 | mid |
| whine | 16.87 | 18.99 | 0.90 | nurse | 5.7881 | 1.25 | mid |
| whine_2 | 17.77 | 19.89 | 0.87 | nurse | 6.9032 | 0.85 | close |
| fesey | 18.63 | 20.75 | 0.57 | nurse2 | 0.3235 | 1.25 | mid |
| fesey_2 | 19.20 | 21.32 | 0.57 | nurse2 | 1.2535 | 1.25 | close |
| fesey_3 | 19.77 | 21.89 | 0.87 | nurse2 | 2.073 | 1.1955 | mid |
| coulda | 20.63 | 22.75 | 0.70 | hat | 0.4693 | 1.25 | wide |
| carnival | 21.33 | 23.45 | 0.63 | fill3 | 1.0 | 1.0 | mid |
| iwant | 21.97 | 24.09 | 2.20 | hat | 3.646 | 1.23 | wide |
| whine2 | 24.17 | 26.29 | 1.70 | hat | 5.885 | 1.17 | close |
| brap | 25.87 | 27.99 | 0.60 | street | 0.2169 | 1.25 | close |
| brap_2 | 26.47 | 28.59 | 0.53 | street | 1.1068 | 1.25 | mid |
| brap_3 | 27.00 | 29.12 | 0.57 | street | 2.3035 | 1.25 | close |
| brap_4 | 27.57 | 29.69 | 0.53 | street | 3.2013 | 0.9375 | mid |
| v_open | 28.10 | 30.22 | 0.50 | dance1 | 6.3 | 1.0 | wide |
| v1 | 28.60 | 30.72 | 0.93 | dance1 | 1.0 | 1.0 | mid |
| v2 | 29.53 | 31.65 | 0.47 | s1 | still | 1.0 | push |
| v3 | 30.00 | 32.12 | 0.47 | doc | 0.0 | 1.0 | wide |
| v4 | 30.47 | 32.59 | 0.47 | s2 | still | 1.0 | pull |
| v5 | 30.93 | 33.05 | 0.93 | fill2 | 0.8 | 1.0 | wide |
| v6 | 31.87 | 33.99 | 0.47 | fill4 | 1.2 | 1.0 | mid |
| v7 | 32.33 | 34.45 | 0.47 | s3 | still | 1.0 | push2 |
| v8 | 32.80 | 34.92 | 0.97 | fill5 | 0.5 | 1.0 | wide |
| v9 | 33.77 | 35.89 | 0.47 | fill3 | 3.0 | 1.0 | wide |
| v10 | 34.23 | 36.35 | 0.47 | s4 | still | 1.0 | push |
| v11 | 34.70 | 36.82 | 0.93 | doc | 3.0 | 1.0 | mid |
| v12 | 35.63 | 37.75 | 0.47 | dance1 | 5.0 | 1.0 | wide |
| v13 | 36.10 | 38.22 | 0.47 | s5 | still | 1.0 | pull |
| v14 | 36.57 | 38.69 | 0.93 | fill2 | 3.5 | 1.0 | mid |
| v15 | 37.50 | 39.62 | 0.47 | fill4 | 4.2 | 1.0 | wide |
| v16 | 37.97 | 40.09 | 0.47 | s6 | still | 1.0 | push2 |
| v17 | 38.43 | 40.55 | 0.93 | fill5 | 3.0 | 1.0 | mid |
| v18 | 39.37 | 41.49 | 0.47 | fill3 | 5.2 | 1.0 | wide |
| v19 | 39.83 | 41.95 | 0.47 | s7 | still | 1.0 | push |
| v20 | 40.30 | 42.42 | 0.97 | doc | 5.6 | 1.0 | wide |
| v21 | 41.27 | 43.39 | 0.47 | dance1 | 2.4 | 1.0 | wide |
| v22 | 41.73 | 43.85 | 0.47 | fill2 | 5.6 | 1.0 | wide |
| v_end | 42.20 | 44.32 | 0.77 | fill3 | 0.5 | 1.0 | wide |
| c2_wonder | 42.97 | 45.09 | 0.60 | clip4 | 0.5054 | 1.25 | mid |
| c2_wonder_2 | 43.57 | 45.69 | 0.60 | clip4 | 1.5168 | 1.25 | face |
| c2_wonder_3 | 44.17 | 46.29 | 0.67 | clip4 | 2.4318 | 1.25 | mid |
| c2_diway | 44.83 | 46.95 | 0.83 | fill4 | 2.0 | 1.0 | wide |
| c2_bumpa | 45.67 | 47.79 | 1.20 | nurse | 4.0 | 1.35 | close |
| c2_whine | 46.87 | 48.99 | 0.90 | nurse | 5.7881 | 1.25 | close |
| c2_whine_2 | 47.77 | 49.89 | 0.87 | nurse | 6.9032 | 0.85 | mid |
| c2_f1 | 48.63 | 50.75 | 0.60 | fill2 | 0.3 | 1.0 | wide |
| c2_f2 | 49.23 | 51.35 | 0.47 | clip3a | 2.0 | 1.0 | mid |
| c2_f3 | 49.70 | 51.82 | 0.47 | fill5 | 2.5 | 1.0 | wide |
| c2_f4 | 50.17 | 52.29 | 0.47 | dance1 | 3.2 | 1.0 | mid |
| c2_coulda | 50.63 | 52.75 | 0.70 | hat | 0.4693 | 1.25 | close |
| c2_carnival | 51.33 | 53.45 | 0.63 | clip3b | 3.0 | 1.0 | mid |
| c2_iwant | 51.97 | 54.09 | 2.20 | hat | 3.646 | 1.23 | mid |
| c2_whine2 | 54.17 | 56.29 | 1.70 | hat | 5.885 | 1.17 | wide |
| c2_brap_a | 55.87 | 57.99 | 0.87 | doc | 3.9 | 1.0 | wide |
| c2_brap_b | 56.73 | 58.85 | 0.53 | dance1 | 3.5 | 1.0 | mid |
| c2_final | 57.27 | 59.39 | 1.10 | dance1 | 6.6 | 1.0 | wide |

Chorus 1 sections are v016c's (incl. the v016 `badsongs` 0.106 x1.8 and `turn` 1.77 fixes). Chorus 2 `c2_wonder` is Clip 4 fitted by shortkit-align (12 landmarks, rms 67 ms / max 102 ms in-sample, 3 pieces at 1.25x with forward jumps 0.4-0.7 s, flag "speed limit hit": the take is 1.59x slower than the song; v016's shirt take is a 21/39 ms single shot but is used in chorus 1). `c2_bumpa` = v016 nurse 4.0 x1.35 (accepted exception), `c2_whine`/`c2_whine_2` = v016c measured nurse pieces with swapped framings, `c2_coulda`, `c2_iwant`, `c2_whine2` = v016 hat values with different framings (close / mid / wide). Clip 3 takes are used only as unsynced cutaways (`c2_f2`, `c2_carnival`). Final = dance1 freeze pose (6.6, 1.1 s). Verse 2: all beat-grid cuts (beat 0.469 s, boundaries on beats 61..90), 7 stills as 1-beat flashes with scale 150->170 % / 127->147 % push or pull (100 % = width fit, so the minimum scale to fill the frame is 142 % / 119 %), dance clips at 1.0x.

## Effects and labels

Transitions (8): flash 5f into verse (28.10), zoom_blur 28.60, cross_zoom 32.80, zoom_blur 36.57, cross_zoom 40.30, white dip ending on the cut into chorus 2 (42.97, `align: end`, so it completes before the first vocal at 43.01), flash 4f at 48.63 (song 50.75, between vocal lines), zoom_blur 55.87 (song 57.99). None on a lip-synced word start. Punch-ins: madrass, ladies, ready, diway, c2_bumpa, c2_iwant. Labels: "CONTROLLA" at c2_wonder (+2.2 beats), "FÉSÉY BRAP!" at c2_brap_a, y 1470. No captions, no SFX, music only.

## QC

QC PASS, 11 pass, 0 warn, 0 fail: 1080x1920, 30 fps, h264 + aac 48 kHz, 1751 frames, -14.0 LUFS, true peak -3.3 dBTP, no black, no silence. Export audio cross-correlated with the song from 2.12 s at 3 s, 30 s and 50 s: best lag 0.0 s, r 0.999 / 0.958 / 0.9998. Contact sheet read once (36 tiles), plus a 10-frame strip after fixing the stills (first build showed black bars under the stills because 110 % scale did not fill the frame; fixed, rebuilt, re-exported, QC re-run).

## Not verified

- Not watched in motion: lip-sync of chorus 2 shots, speed/jump-cut look of Clip 4 pieces, the transitions and label animation. Label text and the "É" glyph were not seen on a frame.
- Clip 4 frame at the "face" framing crops the hat's top edge (seen in one frame).
- Residuals are in-sample landmark residuals, not an independent measure.
- Verse 2 dance source times were picked blind (clips only checked via the contact sheet tiles); dance clips repeat the same outfits as chorus 1.
- Project not reopened in the FilmCraft app (headless only). Pytest not run (no script touched).
