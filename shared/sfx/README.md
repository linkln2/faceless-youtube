# Shared SFX library

One short sound per file, sorted by type. The builder places them on cuts and labels.

- `whoosh/`: on cuts and fast moves
- `impact/`: section hits, end hit
- `riser/`: build-ups into a drop or reveal
- `pop/`: label and caption pops
- `transition/`: flash, tape stop, stutter, glitch
- `misc/`: anything else

Format: WAV at 48 kHz, trimmed so the sound starts at 0 s (no leading silence), no clipping.
List each file in `sfx.csv`:

| column | meaning |
| --- | --- |
| file | path inside `shared/sfx/`, e.g. `whoosh/swish-01.wav` |
| category | whoosh, impact, riser, pop, transition, misc |
| sync_s | the moment in the file that should land on the cut or event (whoosh peak, riser end; 0 = start) |
| duration_s | length in seconds |
| default_gain_db | clip gain the builder uses before the style's offset |
| source, licence | where it came from and under what licence |
| generator | the script that made it (internal sounds only) |
| notes | anything else |

`int-*` files are internally generated placeholders from `scripts/export-sfx-library.py` (the v009/v011 sound formulas).
Re-running that script rewrites only its own files and rows. Licensed files in a category are preferred over `int-*` ones.

The full-length `*-sfx-*` WAVs in this folder are mixes made for specific videos (v004, v005) and aren't part of the library.
