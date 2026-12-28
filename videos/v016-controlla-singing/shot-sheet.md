# v016 — Controlla (Tera Kòrá): singing shot sheet

## Song and timing

- **Song:** `Controlla - Tera Kòrá.mp3` (320 kbps, 1:47.9).
- **Reference video:** `reference-controlla-30s.mp4` (originally in Downloads) uses the song from **1.55 s to 31.6 s**. This was found by matching its audio against the song (correlation 0.985).
- **Final video:** song 1.55 s to about 29.9 s, ending on "féséy brap **now**". That is about **28.3 s** in 4 clips.
- **Lyric timings:** measured with whisper.cpp, then corrected to your lyrics. Chorus times are measured. The intro (0–15 s) is shouts over the beat, which Whisper could not hear, so clips 1 and 2 are still provisional.

| Clip | Song time | Lyrics | Status |
|---|---|---|---|
| 1 | 1.5 – ~8.1 | Madrass / Freezy deh / Ladies / Yuh ready? (split to confirm) | **Provisional**: needs the vocal stem to time it |
| 2 | ~8.1 – 14.7 | Bad songs / Turn around gyal / Turn around | **Provisional** |
| 3 | 14.7 – 22.7 | I wonder if you have controlla … Féséy brap on di anaconda | **Ready** |
| 4 | 21.9 – 29.9 | Coulda, coulda carnival … féséy brap now | **Ready** |

## Rules for every clip

- **Add this line to every prompt:** `No on-screen text, no subtitles, no captions, no watermark.` The first clip 1 take had Veo-made captions burned in.
- **Generate on flow.google.com.** The first clip 2 take came from veo3ai.io and carries its watermark.
- **Same start frame for every clip.** Use the first frame of clip 1, and always describe the outfit the same way: "light-blue satin cami crop top with thin straps and matching light-blue satin trousers". The first takes drifted to a green outfit with a hat, and to a button-up shirt.

- Use the same face image and the same start frame, for identity.
- Close-up or chest-up, 9:16, facing the camera, head within about ±30°.
- No hands in front of her mouth.
- Static camera.
- **Download the clip with its audio.** I use Veo's singing to measure the timing, and it is muted in the final video.
- If Flow rejects a line (for example "bumpa"), tell me. Don't swap in other words: her mouth has to make those exact sounds.

## Clip 3: ready to paste

```
Use the reference images for her exact face, hair and outfit. Photorealistic vertical 9:16 close-up, chest-up, of the same young adult East Asian woman with dark shoulder-length layered hair and bangs, light-blue satin cropped top, in her cozy living room with warm lamp light. Static camera, no cuts.

She sings directly to the camera with confident, playful energy in a fast Jamaican dancehall flow, clearly mouthing every syllable with natural lip, jaw and teeth movement, small head bobs on the beat, expressive eyebrows, a few shoulder pops, hair moving naturally. Hands stay below her chin.

Audio: only her singing voice, a cappella, no music, no other sounds.

Timing: she starts singing at 0.3 seconds and finishes by 7.6 seconds, at this pace:
0.3–2.3 s: "I wonder if you have controlla, uh"
2.3–3.8 s: "Di way you does control bumpa, uh"
3.8–5.7 s: "Whine down, come down anlé sa, uh"  (anlé sa = ahn-LAY sah)
5.7–7.5 s: "Féséy brap on di anaconda"  (féséy = fay-SAY)
Then she holds a confident smile.
```

## Clip 4: ready to paste

Use the same prompt as clip 3, but replace the Timing block with this:

```
Timing: she starts singing at 0.3 seconds and keeps going to the very end, at this pace:
0.3–2.7 s: "Coulda, coulda carnival di club or a bar, uh"
2.7–4.2 s: "I want to see you control bumpa, uh"
4.2–6.5 s: "Whine down, come down anlé sa, uh"  (anlé sa = ahn-LAY sah)
6.5–7.9 s: "Féséy brap, uh, féséy brap now!"  (féséy = fay-SAY), ending on a confident playful look
```

## Clips 1 and 2: shouts placed on the bars

The song is 128 BPM, so one bar is 1.875 s. Downbeats fall at 2.12, 4.0, 5.87, 7.75, 9.62, 11.5, 13.37 and 15.25 s. The exact moment of each shout is not measured (that needs the vocal stem). Each shout is aligned separately in FilmCraft, so Veo only needs to be close.

Use the same opening paragraph as clip 3, then:

**Clip 1** (song 1.5–9.5 s):
```
She is hyping up the start of a dancehall song, performing directly to the camera with confident, playful energy. She shouts four short hype calls, each one clearly mouthed with big, natural lip and jaw movement, and between them she grooves: head bobs on the beat, a shoulder pop, a cheeky smile, eyebrows raised, hair moving naturally. Hands stay below her chin.
Audio: only her voice, a cappella, no music, no other sounds. Short pauses between the calls.
Timing:
0.6 s: "Madrass!"  (mah-DRASS)
2.5 s: "Freezy deh!"  (FREE-zee deh)
4.4 s: "Ladies!"
6.2 s: "Yuh ready?"  (yuh REH-dee), with a teasing look and raised eyebrows
Then she holds a confident smile, nodding to the beat until the end.
```

**Clip 2** (song 9.5–17.5 s; it overlaps clip 3 on the first chorus line):
```
She keeps hyping the song, performing directly to the camera with bold, teasing energy. Three short calls, each clearly mouthed with big natural lip and jaw movement, grooving between them: head bobs on the beat, a playful head tilt, a little spin of her finger as she says "turn around", a cheeky smile. Then she starts singing the first line in a fast Jamaican dancehall flow. Hands stay below her chin.
Audio: only her voice, a cappella, no music, no other sounds.
Timing:
0.4 s: "Bad songs!"
2.0–3.0 s: "Turn around, gyal!"  (gyal = GYAHL)
3.9–4.6 s: "Turn around!"
5.5–7.5 s: she sings "I wonder if you have controlla, uh"
Then a confident look to the camera.
```

## Dance cutaways (no singing)

These are for transitions, beat cuts, and to cover the fastest lyrics. Generate one or both. Audio isn't needed: it is muted.

**Dance A: full-body wild dance** (8 s)
```
Use the reference images for her exact face, hair and outfit. Photorealistic vertical 9:16 full-body shot of the same young adult East Asian woman with dark shoulder-length layered hair and bangs, light-blue satin cropped top and matching satin trousers, in her cozy living room with warm lamp light. Static camera at chest height, no cuts, her whole body in frame from head to feet.

She dances wildly and joyfully to a fast dancehall beat (128 BPM), every move hitting the beat: big bouncing steps, sharp shoulder pops, fast hip rolls, a quick spin, hair whipping around, arms up, then a playful freeze pose facing the camera with a confident smile. Energetic but natural, realistic body physics and hair motion, 1x speed. Mouth closed or smiling, not singing.

Audio: none needed. No text, no logos.
```

**Dance B: medium shot with hair flips** (8 s)
```
Same character, outfit and living room as the reference images. Photorealistic vertical 9:16 medium shot, waist-up, static camera, no cuts.

She dances to a fast dancehall beat (128 BPM) with high energy: rapid head bangs and hair flips, hair whipping across the frame, sharp shoulder shimmies, a fast turn away and back to the camera, then a cheeky wink and a confident smile on the final beat. Realistic hair physics, natural motion, 1x speed. Mouth closed or smiling, not singing.

Audio: none needed. No text, no logos.
```
