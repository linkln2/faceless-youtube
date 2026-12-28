# v028 — The Little Mermaid's REAL Ending: production checklist

**Format:** 2:15–2:45, vertical 9:16, 1080×1920, 30 fps, English. Editor: FilmCraft via shortkit (`spec.json`), the same pipeline as v004 Yuki-Onna.

**Source:** H. C. Andersen, *Den lille Havfrue* (1837), public domain. Research: `reports/simple-stories-next-production.md`. Prompts: [image-prompts.md](image-prompts.md).

---

## 1. Who makes what

| | **You, in ChatGPT** | **Me, with our tools** |
|---|---|---|
| Characters | 6 reference images (R1–R6) | Check them for consistency before any scene is made |
| Scenes | 23 full-scene illustrations (S01–S23); 2 optional (X1–X2) | Visual audit: faces, costumes, hands, artifacts, caption zones |
| Script | — | Narration faithful to Andersen, ~320 words, in `script.md` for your approval |
| Voice | — | Kokoro `af_heart`, local and free, whole sentences, no pitch shift |
| Animation | — | Camera moves per shot (push, pull, close-up cuts), dips between acts, all in FilmCraft |
| Captions | — | Burned-in English captions from the approved script, plus `captions.srt` |
| Music | **Decision needed** (§7) | A locally generated placeholder score if you don't supply one |
| SFX | **Needed from you** (§7) | Mixing, levels and placement |
| Export and QC | — | Preview, QC report, contact sheet, then a final after your approval |
| Metadata | — | Title, description and tags. **vidIQ checks only after 20 Dec** (0 credits now). |

**What's missing right now:** all images (R1–R6, S01–S23), a music decision, and SFX files. Nothing else blocks the build.

---

## 2. Characters (6 references, made first)

| File | Character | Used in scenes |
|---|---|---|
| `r1_mermaid_tail.png` | Little Mermaid, mermaid form | S01–S12, S23 |
| `r2_mermaid_human.png` | Little Mermaid, human form | S13–S22 |
| `r3_prince.png` | Prince (always clean-shaven, navy coat) | S03–S08, S13, S14, S16–S18, S20 |
| `r4_princess.png` | Princess / temple girl (temple dress; bridal gown in S18, S20) | S07, S17, S18, S20 |
| `r5_sea_witch.png` | Sea witch (eel tail; not an octopus) | S10, S11 |
| `r6_grandmother.png` | Grandmother (twelve oysters) | S09 (X1) |

The five sisters are described in text only (S19, X1), so a sixth reference for them isn't needed.

**Why single references, not a sheet:** the Aries/Taurus sticker sheet came out at about 300 px per figure, which was too small to use. Each reference is a full-size single figure.

---

## 3. Scene list and timing plan (chronological)

The times are a plan; the final timing comes from the recorded narration, as with Yuki-Onna.

| # | File | Beat (narration idea) | ~Seconds | Camera plan |
|---|---|---|---|---|
| Hook | S14 + S15 (reused) | "In the original Little Mermaid, every step she took felt like walking on knives… and that wasn't even the worst part." | 0–5 | S15 close on the feet, cut to S14 push on her tear |
| 1 | `s01_sea_kingdom` | The youngest of six sea princesses, her red garden, the marble statue | 6 | slow push |
| 2 | `s02_rising_to_surface` | At fifteen she rises and sees a ship | 5 | push in to her face |
| 3 | `s03_prince_on_deck` | The prince's birthday; she falls in love | 6 | wide, then cut to close on the prince |
| 4 | `s04_storm_shipwreck` | The storm, the ship breaks, he falls | 5 | fast push (no shake) |
| 5 | `s05_carrying_the_prince` | She holds him above the waves all night | 6 | slow push |
| 6 | `s06_beach_by_the_temple` | She lays him by a temple and kisses his brow | 5 | push |
| 7 | `s07_temple_girl_finds_him` | A girl from the temple finds him; he thinks *she* saved him | 7 | wide, then cut to the mermaid behind the rocks |
| 8 | `s08_below_the_balcony` | Night after night she watches his palace | 5 | pull up from her to him |
| 9 | `s09_grandmother_soul` | Mermaids live 300 years and become foam; only a human's love gives a soul | 9 | two framings |
| 10 | `s10_sea_witch_lair` | Through the polyps to the witch's house of bones | 6 | push |
| 11 | `s11_the_bargain` | Her voice for legs. Every step like knives. If he marries another, she dies at dawn as foam | 10 | two framings: the witch, then her |
| — | — | *Dip to black: Act 2* | | |
| 12 | `s12_potion_on_the_steps` | She drinks it on his palace steps | 5 | push |
| 13 | `s13_the_prince_finds_her` | He finds her; she can't speak | 6 | push |
| 14 | `s14_dancing_in_pain` | She dances better than anyone; every step is knives | 6 | wide (the hook used the close framing) |
| 15 | `s15_feet_on_marble` | (insert under the knives line) | 2 | static, tight |
| 16 | `s16_like_a_dear_child` | He loves her like a dear child, but dreams of the temple girl | 8 | two framings |
| — | — | *Dip to black: Act 3* | | |
| 17 | `s17_the_princess_arrives` | The bride is the temple girl; he is overjoyed | 7 | push to the mermaid behind |
| 18 | `s18_wedding_ship_night` | The wedding night at sea; she dances, knowing it's her last | 7 | push |
| 19 | `s19_sisters_with_the_knife` | Her sisters traded their hair for a knife: kill him before sunrise and live | 9 | two framings |
| 20 | `s20_knife_over_the_prince` | She stands over him; he murmurs his bride's name | 7 | slow push, tension |
| 21 | `s21_knife_into_the_waves` | She throws the knife away; the waves glow red | 5 | push |
| — | — | *Dip to white: the dissolve* | | |
| 22 | `s22_dissolving_into_foam` | She becomes sea foam at sunrise | 7 | slow push |
| 23 | `s23_daughters_of_the_air` | She rises among the daughters of the air; final line | 10 + tail | slow pull out |

**Total ≈ 150 s (2:30).** 23 images, with S14/S15 and the two-framing shots reused, give about 30 shots.

### Adaptations to state in `script.md` (everything else follows Andersen)

- **Ages:** Andersen makes her fifteen and the prince sixteen. **The characters are drawn as young adults**, as the brief requires, and **the narration won't stress their ages**. "On her fifteenth birthday" may be said; your call.
- **S11:** Andersen's witch literally cuts out her tongue. The picture shows her voice leaving as light; the narration can say "took her tongue", which keeps the text faithful.
- **S13:** she wakes with no clothes in Andersen. The prince's coat is added for modesty.
- **S15:** the red drop is a quiet nod to Andersen's line that her feet bled.

---

## 4. Animation plan

**No cutouts, sprite sheets or separate layers are needed.** Every shot is animated from the full illustration with FilmCraft camera moves: slow push and pull, close-up cuts on a word, and dips between acts. That is the method that worked for v005 and v004, and it avoids the Aries/Taurus cutout problem.

| Type | Scenes | Method |
|---|---|---|
| Animated directly from the full scene | All 23 | Push or pull, plus a close-up cut where a scene has two framings |
| Two framings from one image | S03, S07, S09, S11, S16, S19 | Wide framing, then a close-up on a face |
| Transitions | Into S12 (Act 2), S17 (Act 3), S22 (the dissolve) | Dip to black, black, and white |
| **Optional real motion** (paid image-to-video, needs your approval) | S02 water, S04 storm, S05 waves, S14 gown, S22 foam, S23 spirits | Flow/Veo 4–6 s clips from the finished stills. Each must be checked for face morphing; v018 had mid-clip morphs. |
| Particle overlays (snow, foam, bubbles) | — | **Not available**: shortkit has no overlay track. Skip them, or use image-to-video. |

---

## 5. Caption-safe areas

The house captions sit at **margin 0.19**: two lines at size 50, at about **y 1450–1600 of the 1920-px frame**.

On a 1024×1536 source filled to 125%, that band is **about source rows 1130–1290** (74–84% of the image height). A push-in moves it up a little.

**The rules in every prompt:**
- **Bottom 30% of the image:** background only (water, sand, marble, fabric). No faces, hands or key objects.
- **Faces between 15% and 65% of the height.** Faces higher than that got cut at close framings in v027.
- **Faces and key action in the central 70% of the width.** The 9:16 frame crops about 80 px from each side, and the Shorts buttons sit at the lower right.
- **Top 10%:** background.

I check every shot on the build contact sheet. If a caption still touches a face, I reframe the shot (as with s14 and s08 in Yuki-Onna) rather than move the captions.

---

## 6. Technical requirements

| Item | Requirement |
|---|---|
| Image size | **1024×1536 PNG**, ChatGPT's native portrait size. **All images the same size**: Yuki-Onna mixed 1024×1536 and 941×1672, which forced two framing systems. |
| Edits to images | None: no upscaling, cropping, converting or compressing |
| Folders | `videos/v028-little-mermaid-real-ending/assets/characters/` (R1–R6) and `…/assets/scenes/` (S01–S23, X1–X2) |
| Filenames | Exactly as in `image-prompts.md`. If one fails, **keep its slot name** and tell me; don't renumber. |
| Video output | 1080×1920, 30 fps, H.264 + AAC 48 kHz, −14 LUFS. Preview at `exports/little-mermaid-preview.mp4`; final only after your approval. |
| Project | `v028-little-mermaid.fcproj` built from `spec.json` |

---

## 7. Audio

| Item | Who | Status / what I need |
|---|---|---|
| Narration | **Me**: Kokoro `af_heart`, about 0.95 speed, whole sentences | Ready once you approve `script.md` |
| Music | **Your decision.** Option A: you supply a licensed track (soft piano and strings, melancholic and sea-like, at least 2:40, with a licence note). Option B: I generate a placeholder score like Yuki-Onna's, adapted to the four acts. | Placeholder by default |
| SFX | **Needed from you**, licensed (e.g. Pixabay, or Epidemic if you subscribe): gentle waves, underwater ambience, storm and thunder, a ship creaking, a splash, ballroom murmur, wind at sea, a soft magical shimmer (transformation and dissolve), and seagulls (optional). WAV or MP3, any length. | `shared/sfx` has none of these, and synthetic noise beds were rejected in v018, so I won't fake them |
| Mix | **Me**: music about 9 dB under the voice (gain −20 / duck −3, as you asked in v023), SFX about −12 dB and subtle, limiter on, −14 LUFS | — |

---

## 8. What we can reuse

| Reuse | Don't reuse |
|---|---|
| The shortkit pipeline (plan, narrate, build, export, QC) and the v004 `spec.json` structure | Any Yuki-Onna or Aries/Taurus images, characters or music |
| The caption style (Avenir Next Demi Bold 50, white with dark outline, sentence case) and dips-only transitions | The v027 chibi doodle style and the cutout/sticker approach |
| The `make_music.py` approach for a placeholder score, rewritten for this story | The `shared/music` phonk, kawaii and Korea tracks: wrong mood |
| The ChatGPT workflow (Message 0, one image per message, references attached), improved here | `shared/sfx` whooshes and pops: wrong tone |
| QC checks and the contact-sheet review | — |

---

## 9. Lessons from earlier image packs, and how this pack prevents them

| Problem before | Prevention now |
|---|---|
| Aries/Taurus sticker sheet too small (~300 px per figure) | Single-figure references; full scenes only |
| Chibi style unsuitable for emotional stories | Message 0 fixes realistic adult proportions |
| Yuki-Onna: two packs in different sizes and levels of detail | One chat, one size (1024×1536), with a drift check every 8 images |
| Yuki-Onna s12: the man suddenly had a beard | "ALWAYS clean-shaven", fixed costumes, references re-attached for every scene |
| Yuki-Onna s03: wrong season | Every prompt states the time of day and light |
| Yuki-Onna s04 missing, numbering broken | Fixed slot names; failed images reported, not skipped |
| Faces cut at close framings; captions over the children's faces | Faces in the 15–65% band, bottom 30% kept empty, central 70% of the width |
| ChatGPT grids and collages | "ONE single illustration" in every message, plus a stock reply for corrections |

---

## 10. Run order

1. ☐ You: R1–R6 in ChatGPT, then send them to me (or drop them in `assets/characters/`). **Check point.**
2. ☐ Me: approve the references, or ask for redos.
3. ☐ Me: write `script.md` (Andersen-faithful, ~320 words). **You approve the wording.**
4. ☐ You: S01–S23 in order, saved to `assets/scenes/`.
5. ☐ You: decide on music (A or B) and send SFX.
6. ☐ Me: visual audit (`visual-audit.md`) and a list of redos, if any.
7. ☐ Me: narration, spec, build, preview export, QC, contact-sheet check.
8. ☐ You: review the preview. Then I make the final export and the metadata. **No publishing by me.**
