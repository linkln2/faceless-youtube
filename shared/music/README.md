# Shared music library

Put full tracks in `tracks/` and add one row per track to `tracks.csv`.
A track that isn't in `tracks.csv` won't be used.

## Files
- Format: WAV (48 kHz, 16- or 24-bit) is best. MP3 at 320 kbps is OK.
- Full-length tracks are better than short edits, because the builder picks the section.
- Name: `artist-title.wav`, lowercase, hyphens, no spaces.
  Keep the name once a track has been used in a video.

## tracks.csv columns
| column | meaning |
| --- | --- |
| file | file name inside `tracks/` |
| title, artist | as given by the source |
| source | where it came from (site or library and URL) |
| licence | licence name or ID, and where the licence text or receipt is |
| platforms | where use is allowed: `yt;tiktok;ig;fb`, or `all` |
| monetization | yes / no / unsure |
| attribution | text that must go in the description, or blank |
| style | one or more of `energetic-phonk`, `kawaii-pop`, `upbeat-dance`, `comedy`, `chill-lofi`, separated by `;` |
| bpm | optional; detected automatically (aubio). Set it to fix a wrong detection |
| downbeat_s | optional; time of any bar start, if the detected bar start is wrong |
| drop_s | optional; time in seconds of the main drop or hook, so templates can land it on a key moment |
| notes | sections to avoid, vocals, etc. |

Rules: no track without a licence that allows monetized use on the platforms it's published to.
Platforms' own in-app sound libraries (TikTok and Instagram) have their own rules for business accounts.

## Old files
The `*_15s`, `*_31s` and `*_12m` WAVs in this folder are code-generated mixes made for specific
videos (v003, v004, v005). They stay for those projects and aren't part of the library.

## How the builder uses it
A video asks for a style (for example `"music": {"style": "kawaii-pop"}`). The builder takes the least-used track
of that style whose licence row says monetization `yes` and covers the video's platforms, detects its beats
(cached in `.cache/beats/`), and snaps the cuts to them. A video can also name a file directly or give
`bpm`, `beats`, `offset` or `downbeat` by hand. `usage.csv` records which video used which track.

`int-*` files in `tracks/` are internally generated placeholders (owned, no samples). Licensed tracks of
the same style are preferred over them once added.
