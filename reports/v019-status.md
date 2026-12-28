# v019 status: map, script, voiceover, storyboard (2026-11-20)

## Done
| Deliverable | File | Notes |
|---|---|---|
| Master brief | `videos/v019-travel/brief.txt` | Owner's brief, verbatim |
| Owner's working script | `videos/v019-travel/script-owner-original.txt` | Verbatim |
| Final narration | `videos/v019-travel/script.txt` | Facts verified, trimmed to fit about 5 min; change log at the bottom |
| Voiceover | `videos/v019-travel/audio/vo_01…41.wav` | Kokoro `af_heart`, whole sentences, unprocessed; 275 s of speech |
| Landscape map | `videos/v019-travel/map/cruise-map-16x9.mp4` | 1920×1080, 30 fps, 55.7 s, Rec.709; all 9 stops in order |
| Storyboard | `videos/v019-travel/storyboard.md` (+ `.json`) | 5:12.6, 67 shots, map excerpts of 4–5 s between chapters |
| Placeholders | `videos/v019-travel/placeholders/P-*.png` | Labelled slates for the 7 missing clips |

### Map QC
- **Frames:** 3,342 frames at 60 fps in the master. No duplicate, black or blank-tile frames, and no timestamp gaps.
- **Tiles and camera:** every map tile loaded (0 timeouts). The camera pans at most 0.5 screen-heights per second.
- **Overlays:** the kilometre counter runs from 0 to 4,906 km and never goes backwards. Port labels and flags are placed for landscape.
- **Disclaimers:** the ship name is replaced by "Illustrative route". There is a small credit in the bottom-right corner: NASA Blue Marble · NASA/METI ASTER GDEM via NASA GIBS · © OpenStreetMap contributors.
- **FilmCraft:** imports the map cleanly as a "1920x1080 30" sequence.

## Fact checks (with script changes)
- **Somaro:** an Edo-era restaurant, registered as a Tangible Cultural Property in 1996, where maiko dance today. The narration now says "registered cultural property". [japantravel](https://en.japantravel.com/yamagata/the-maiko-of-somaro-teahouse/29632)
- **Sankyo Soko:** 1893 is confirmed. The warehouses became a National Historic Site in 2021. [Wikipedia](https://en.wikipedia.org/wiki/Sankyo_Warehouses)
- **Shohinken:** Higo irises bloom from late May to mid-June, peaking in early June. The narration now says "late May and early June". [japantravel](https://en.japantravel.com/kumamoto/irises-at-shohinken/20802), [Kinasse Yatsushiro](https://www.kinasse-yatsushiro.jp/myoken/en/articles/view/40)
- **Kochi Castle:** both the keep and the main palace survive, but they date from the 1729–1753 rebuild after a fire. The narration now says "rebuilt in the seventeen hundreds… a rare combination". [Wikipedia](https://en.wikipedia.com/wiki/Kochi_Castle), [GLTJP](https://www.gltjp.com/en/article/item/20366/)
- **Senso-ji:** the narration now says "five-story pagoda" instead of "historic pagoda", because the current pagoda is a 1973 rebuild.
- **Kenrokuen** (one of Japan's three great gardens) and **Gamcheon** (Korean War refugee origins, later art projects) are well-established facts; no changes.
- **Route distance:** "about four thousand nine hundred kilometers" is spoken only as "our illustrative route". No ship or cruise line is named.

## Music (superseded below)
The YouTube Audio Library can only be browsed inside YouTube Studio while signed in, so I could not check tracks or their licences from here. Two options:
1. **You pick (recommended, quickest):** in YouTube Studio, go to Audio Library and set:
   - Genre: Cinematic
   - Mood: Inspirational or Happy
   - Duration: over 3:00
   - Attribution: "not required"

   Download one or two tracks into `videos/v019-travel/`. I'll then check the licence text and fit the music to the chapters.
2. **I browse it for you** in your signed-in Chrome using Claude in Chrome. This only reads the page, but it costs more of your usage.

## Media coverage
- **No placeholders remain.** On 2026-11-21 the owner confirmed that all media is in the folder.
- **Kanazawa:** the Higashi Chaya / castle line uses the Kanazawa collage (#29).
- **Yatsushiro:** uses the garden opening of #51, the new Shohinken video (#59, as two shots) and three framings of the tea-house picture (#43): the whole garden, the irises and the tea house.

## Since then
- **FilmCraft project:** `videos/v019-travel/v019-japan-korea-cruise.fcproj`
  - 1920×1080 at 30 fps, 67 shots, 41 narration lines, 103 captions, no placeholders.
  - Built from `spec.json`, which `scripts/v019-spec.py` generates from the storyboard.
- **Title, description, chapters, thumbnail plan and 3 Shorts:** `videos/v019-travel/youtube-metadata.md`.
- **Not done yet:**
  - Music, plus clip ambience (for example the Tokyo harbour sound)
  - Final export
  - Final QC report

## Final export (2026-11-21)
- **File:** `videos/v019-travel/exports/v019-japan-korea-cruise.mp4` (1920×1080, 30 fps, 5:12.6, 20 Mbps, AAC 48 kHz stereo).
- **QC:** PASS. 12 checks pass, with 1 warning about the music's beat grid, which doesn't matter because nothing is cut to the beat. Loudness -13.0 LUFS, true peak -1.2 dBTP, no black frames, no silent gaps, all 67 shots on their planned frames.
- **Music:** "Fragments" by AERHEAD (BreakingCopyright), supplied by the owner. Gain -8 dB, ducking another 7 dB under the voice, 1 s fade in, 3 s fade out.
  - **Licence:** BreakingCopyright's terms say its music is free on YouTube with credit, and other commercial use needs a licence. Confirm on breakingcopyright.com/faq before monetising.
- **Clip sound:** 11 clips: Muroran surf (#23, #24, #25), Gamcheon streets (#45, #54), Dotonbori crowds (#46, #48, #49, the #34 tail) and the Tokyo harbour (#58). Each is levelled to about -30 LUFS, roughly 15 dB under the narration.
  - **Left out:** near-silent clips (likely hiss) and steady tonal ones (likely generated music).
- **Motion fixes:**
  - **Clips:** frame blending on every clip, so the 24 fps sources play smoothly on the 30 fps timeline.
  - **Sequence:** set to maximum render quality.
  - **Stills:** static; the slow push-ins shimmered.
- **Rebuild order:**
  1. `python3 scripts/v019-storyboard.py && python3 scripts/v019-spec.py`
  2. shortkit plan, then build
  3. `filmcraft-cli --project <fcproj> --save run scripts/v019-finish.jsonl`
  4. `python3 scripts/v019-add-ambience.py`
  5. shortkit export, then QC
