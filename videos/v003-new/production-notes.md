# v003-new japanese-women-american-men — production notes

- Project: `v003-japanese-women-american-men.fcproj` (FilmCraft).
- Rebuild order:
  1. `shortkit-plan`
  2. `shortkit-skeleton`
  3. `python3 videos/v003-new/finish-flags.py` (flag overlays on V6/V7; shortkit can't place images)
  4. `shortkit-export`
  5. `shortkit-qc`

  `--update` / a skeleton rebuild removes the flags, so run `finish-flags.py` again after it.
- Preview: `exports/japanese-women-american-men-preview.mp4`, 39.77 s. The final export (`japanese-women-american-men-final.mp4`) waits for approval.
- Characters: 10 drawn with a fixed seed from 41 eligible characters across the library. The method and files are in `exports/scene-map.md`.
- Narration: Kokoro `am_michael` 1.1×. The brief's script, trimmed slightly to fit 35–40 s:
  - dropped "automatically", "and sometimes", "much" and "just like anywhere else"
  - merged "So here's my question… American guys" into "So, American guys…"
- Music: owner-placed "Stylish Vlog Event Trap" (Infraction), the same as v023–v026. The only evidence of its licence is the filename "[Copyright Free Music]", so it's unverified. It isn't in `shared/music/tracks.csv`.
- QC: PASS (13 pass, 1 warn: no drop point marked for the track). −14.1 LUFS, true peak −0.9 dBTP.
