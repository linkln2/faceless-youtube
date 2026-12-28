# Handoff: v005-story "The Wish We Never Spoke"

Prepared 2026-11-23 at the end of the v027 session. Start a **fresh session** (Sonnet is fine for production; see memory `usage-cost-discipline`).

## Read first
1. `videos/v005-story/brief.md`: the owner's brief, summarised. The original paste was cut off in section 11.
2. `videos/v005-story/script-draft.txt`: the owner's draft narration, verbatim.
3. Skill `shortkit-edit` and its `reference/spec.md`.
4. Working example of the same format: `videos/v027-aries-takes-taurus-first-date/spec.json` (illustrated stills, narration-timed sections, close-up cuts). Built, exported, QC PASS.

## Current state
- The folder holds 10 owner images, `ChatGPT Image Nov 23, 2026, 11_37_xx PM-1.png` … `PM-10.png` (about 2.3–3.1 MB each; probe the sizes). The brief gives them descriptive names (sunset station, reading nook, morning train, umbrella, tanabata, bridge, bedroom message, festival reunion, riverside letter, fireworks), but the mapping is **unverified**. Inspect them before ordering.
- Nothing has been built yet: no spec, no audio, no project.
- To inspect cheaply, make one small contact sheet (≈1200 px wide, 200×300 tiles, the PIL pattern used in v027), not 10 separate image reads.

## Status 2026-11-24
Built. Project `v005-story-the-wish.fcproj`, preview `exports/the-wish-we-never-spoke.mp4` (120.1 s), QC PASS. Waiting for the owner to review the music, voice and pacing.

## Owner decisions (2026-11-23, second session)
- Images 1–10 are verified and in story order (see `scene-map.md`). Sources are 941×1672, **not** 1024×1536: the base fill is about 114.8 %.
- Music: the owner asked for a simple generated melody. `audio/music_romantic_piano.wav` is a local numpy synth (made by `audio/make_music.py`), 134 s, with act changes at 30/60/90/120 s. The owner should listen and approve it.
- Motion: camera moves only. No paid image-to-video.
- Scenes A and D: prompts are in `missing-image-prompts.md`. Received as `Sunset Station Paper Catch.png` (A) and `Moonlit Reflections at Ren’s Desk.png` (D).
- Section 11, the truncated item: the final export is `exports/the-wish-we-never-spoke.mp4`.
- Still open: ambience (rain, train, festival). None is available yet, so leave it out unless the owner supplies it.

## Ask the owner before building (original list)
1. The rest of the brief, section 11 (deliverables): it was cut off after `scene-map.md`, at a filename starting "the-wish…".
2. **Music:** the library has nothing suitable (`shared/music` has only phonk/kawaii placeholders). The owner must supply a soft piano / Japanese-style track. A candidate is `~/Downloads/Romantic Music for Love Night - Ambience Place.mp3`; check its licence with the owner. Ambience (rain, train, insects, fireworks) also has to come from the owner; `shared/sfx` has none.
3. **Real motion** (falling rain, swaying lanterns, fireworks) needs paid image-to-video, which requires explicit approval and carries a risk of face morphing. The default is camera moves only (push/pull, close-up cuts, gentle transitions).
4. **New scenes A–F:** write `missing-image-prompts.md` only for gaps the 10 images can't cover with different crops. Use the v027 prompt pattern: a setup message with exact character descriptions, then ONE image per message, portrait 1024×1536, faces in the middle 60 %, no text, and the reference image uploaded.

## Rules that apply
- Normal Shorts workflow from AGENTS.md. The v005 exception (HyperFrames, long-form) covers only `v005-november-17-blackout`, **not** this folder.
- English only. Kokoro `af_heart`, whole sentences, no pitch shift (memory `narration-voice-prefs`).
- Music level: gain −20, duck −3 (memory `music-level-shortkit`).
- Subtle SFX. No synthetic noise beds.
- Only render the latest version; no backups.
- Never publish, upload or commit.

## Lessons from v027 (shortkit with stills)
- **Sources:** `{"file": "x.png", "still": true, "size": [1024,1536], "framings": {"a": [scale, src_x, src_y, end_scale]}}`. A 1024×1536 source fills 1080×1920 at **125 %**, which shows the full height and crops 128 px from each side. A close-up at 150 % shows 720×1280 source px. Position clamps so the frame is always covered.
- **Faces near the top edge get cut at 150 %+.** Check the contact sheet. In v027, three shots needed a rescale to 125–142 %.
- **Timing workflow:**
  1. Write lines with only `"at": 0.1` on the first.
  2. Narrate.
  3. Run `plan` (prints the start/end of each line, and subtitle cues with in-line timings).
  4. Set section `seconds` to the gaps between lines, and `cuts_at_s` for close-up cuts on a word.
- **Narrate hangs on exit:** run it in the background, wait for all `audio/vo_NN.wav`, then `pkill -f shortkit-narrate.py` (memory `narrate-hangs-on-exit`).
- **SFX:** `sfx.events` of kind `section` pull from the *impact* category (crash/sub-impact), and `prefer` can't turn them into whooshes. Use per-section `"events": {"cut": ["start"]}` with `"prefer": {"cut": "short"}` for soft whooshes. For this film, probably no whooshes at all.
- **Rebuild:** `skeleton` refuses to overwrite. Delete the `.fcproj` only if no one has edited it by hand, then rebuild and run `export --overwrite`.
- **Captions:** v027 used `mode: text`, uppercase Impact. For this film, use **sentence case**, a softer font, white with occasional warm yellow, and two lines max. Check house-style keys under `style.subtitles`. QC `safe_top`/`safe_bottom` and `layout` check placement. Faces must stay clear of the bottom 25 %, so frame the stills with that in mind.
- **Transitions:** keep them minimal for this tone. Verified names: `flash`, `cross_zoom`, `zoom_blur`, `dip` (dip_to_color, `color` param). For a cinematic feel, consider a dip to black between acts only.

## Deliverables expected (from the brief)
`storyboard.md`, `script.md` (final narration), `missing-image-prompts.md`, `scene-map.md`, the truncated item, and a preview export in `exports/`.
