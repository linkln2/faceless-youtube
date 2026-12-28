# v024 japanese-girls-fade-away — production notes

- Project: `v024-japanese-girls-fade-away.fcproj` (FilmCraft, shortkit `spec.json`). Preview export: `exports/v024-japanese-girls-fade-away.mp4`, 1080×1920, 30 fps, H.264/AAC, 48.6 s.
- Narration: rewritten from the reference (`~/Downloads/Why Japanese Girls Fade Away When Dating Foreign Men.mp4`), `script.txt`. Kokoro `am_michael`, whole sentences, unprocessed, `audio/vo_01..10.wav`. Pronunciation: tatemae → "tah-teh-mah-eh", honne → "hohn-neh". Wording awaits owner approval.
- Captions: same as v023 (Impact, uppercase, white, thick black outline, pop-in text clips, explicit cues). Keyword cues are coloured and set to size 100: TATEMAE, HONNE, AND HONNE, COMMUNICATE CLEARLY (yellow #ffd400); MIXED SIGNALS ×2 (red #ff4d5e). Hook title: WHY JAPANESE GIRLS / FADE AWAY / FROM FOREIGN MEN. A per-cue `color`/`size` option was added to shortkit for this (tests pass).
- Red arrows: red Impact "←" labels beside the face at TATEMAE, MIXED SIGNALS, HONNE and "teasing you".
- Clips: 1→9 in scene order, 27 shots, cuts every ~1–2.5 s, all at 1× speed, wide/close framings only (no push or punch zooms). Ending reuses clip 3 (MIXED SIGNALS) and clip 1 (last 1.65 s). Clip audio is generated chatter ("Oh hey there…"), so it's muted.
- Music: owner-placed "Stylish Vlog Event Trap" by Infraction (same as v023), gain −20 dB, duck −3 dB.
- QC: 12 pass. True-peak FAIL at −0.8 dBTP (limit −0.9), which comes from the preset normalisation, as in v023. Loudness −14.1 LUFS.
