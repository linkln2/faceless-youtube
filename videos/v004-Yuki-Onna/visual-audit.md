# Yuki-Onna — Visual audit

**Date:** 2026-11-24.

**What I checked:** all 19 delivered images, plus close crops of hands and fine detail (s05, s06, s09, s12, s15, s17). Contact sheets: `contact-sheet-a.jpg` (s01–s11) and `contact-sheet-b.jpg` (s12–s20).

**Copies:** the originals in `yuki_onna_scenes_01_10_named/` and `yuki_onna_scenes_11_20/` are untouched. Working copies are in `assets/scenes/`.

## Inventory

| File | Size | Content | Use in the film |
|---|---|---|---|
| s01_first_encounter_in_snow | 1024×1536 | Man and the snow woman outdoors under the moon, in a blizzard | Act 1: she vanishes into the storm |
| s02_snow_hut_silent_warning | 1024×1536 | Inside the hut, she leans toward the kneeling man; the old man lies behind | Act 1: she turns to Minokichi |
| s03_spring_reunion_under_cherry_blossoms | 1024×1536 | Man meets a woman with a parasol, spring blossoms | Act 2: meeting O-Yuki (see issue 3) |
| **s04** | — | **Missing** (as stated in the pack) | Not needed; see `missing-image-prompts.md` |
| s05_family_with_newborn | 1024×1536 | Family with a toddler and a newborn in a sunny room | Act 2: children |
| s06_winter_hearth_conversation | 1024×1536 | Man talking by the hearth; she listens; children asleep | Act 3: the confession |
| s07_supernatural_revelation | 1024×1536 | She transforms in a whirl of ice; he falls back | Act 4: the reveal |
| s08_farewell_over_sleeping_children | 1024×1536 | She bends over the sleeping children, hand on heart | Act 4: spared for the children |
| s09_farewell_in_snowstorm | 1024×1536 | He reaches toward her as she fades into the storm | Act 4: she disappears |
| s10_family_watches_distant_spirit_at_dawn | 1024×1536 | Father and two children watch a distant spirit at dawn | Ending |
| s11_return_to_village | 941×1672 | Man carrying firewood into a snowy village at dusk | Act 2: years pass |
| s12_welcome_home | 941×1672 | She welcomes him home at the door | Act 2: she becomes his wife |
| s13_yuki_sewing | 941×1672 | Close shot of O-Yuki sewing by lamplight | Hook, and Act 3 (Hearn: she was sewing when he told her) |
| s14_family_happiness | 941×1672 | Family laughing by the fire | Act 2: happiness, "she never aged" |
| s15_confrontation | 941×1672 | Close two-shot: she is in tears, he gestures; children asleep behind | Act 3: her reaction |
| s16_snow_hut_memory | 941×1672 | Snow woman breathes over the old man; Minokichi seen from behind | Act 1: Mosaku's death |
| s17_secret_promise | 941×1672 | She makes a "shh" gesture to the man | Act 1: the promise |
| s18_yuki_snow_portrait | 941×1672 | Spirit towering behind the man in the snow | Hook: "the creature" |
| s19_lonely_dawn | 941×1672 | Man alone in the snow at dawn by the hut | Act 1: morning after |
| s20_night_storm | 941×1672 | Man with a staff in a mountain blizzard; village lights below | Act 1: the storm |

## Issues, by importance

### Interrupts the story (fix in the edit)

1. **No image of the two woodcutters together.** The old companion, Mosaku, appears only lying down (s02, s16). The narration introduces him over s20, a solo shot. This is workable, but an image of the two men sheltering would make his death land harder. It is listed as optional prompt B in `missing-image-prompts.md`.
2. **s01 shows her outdoors with him.** In Hearn, the encounter happens inside the hut. s01 is used only after the encounter, for "she drifted out into the storm", where an outdoor shot fits.

### Noticeable but acceptable

3. **The meeting is in spring (s03).** Hearn has Minokichi overtake O-Yuki "one evening in winter" on the road home. The narration avoids naming the season, and the jump from winter (s11) to blossoms (s03) reads as "years passed". **Adaptation:** a spring meeting. Regenerating it in winter would be more faithful but is not necessary.
4. **Man's look in s12.** He suddenly has stubble and a beard and looks about ten years older, with a heavier fur-and-straw cape. It sits in the "years later" section, so it reads as ageing, but it is the least consistent face. It is shown briefly, at a medium distance.
5. **Two art styles.** Pack 2 (s11–s20) is more detailed and painterly, with sharper faces. Pack 1 is softer and more luminous. The characters stay recognisable: topknot, straw mino cape and dark indigo clothes for him; long black hair, white kimono and white flower/snowflake ornament for her. Sequences are grouped so that most adjacent shots come from the same pack.
6. **Children.** There are always two: a toddler girl and a newborn in s05; a boy and a girl in s10 and s14; two sleepers in s06, s08 and s15. That is consistent between scenes. Hearn says O-Yuki bore **ten** children, so the narration says "children" without a number.
7. **The wife wears spirit-white in s05 and s06.** This hints at her identity early. It works as a quiet clue, and pack 2's wife (s12–s15) wears a white kimono with blue snowflakes, the same idea.

### Cosmetic (no action)

8. **Hands checked** at full resolution in s05 (chin rest, baby), s06 (open palm), s09 (two reaching hands), s15 (gesture), s17 (finger to lips) and s12. No extra fingers or fused joints were found.
9. **No text, watermarks or duplicated figures** were found. Hair ornaments differ slightly (snowflake pin vs white flower), which is acceptable.
10. **Sizes.** Pack 1 is 1024×1536 (2:3): a fill at 125% crops 128 px from each side. Pack 2 is 941×1672 (about 9:16): a fill at 114.8% crops very little.

## Caption-safe areas

Faces sit in the upper 20–60% of the frame in every image. Captions go in the bottom safe band (house setting `margin` 0.19, roughly y 1450–1560), which is clear of faces in all chosen framings. The parts below the faces are snow, cloth or floor. Close-up framings are checked on the build contact sheet so that faces stay above the caption band.
