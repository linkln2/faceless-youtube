# spec.json reference

Every key except `id`, `sources` and `structure` is optional. Unknown keys are ignored, so check spelling against this
page; unknown keys under `style` are reported as PROBLEMS.

```jsonc
{
  "id": "v013-example",                 // project and export file names
  "title": "Example", "fps": 30, "platforms": ["yt", "tiktok", "ig", "fb"],

  "sources": {                          // files in the video folder
    "danceA": {"file": "clip.mp4", "size": [720, 1280],
               "framings": {"wide": "fill",              // fill the frame
                            "close": [300, 185, 450],     // [scale %, source x, source y] at the frame centre
                            "push": [230, 200, 520, 300]}},// 4th value: end scale (push in / pull out)
    "cover":  {"file": "cover.png", "still": true, "size": [941, 1672]},
    "later":  {"file": null, "expected_duration": 8.0, "optional": true}   // placeholder until it exists
  },

  "music": {"style": "kawaii-pop",      // energetic-phonk | kawaii-pop | upbeat-dance | comedy | chill-lofi
            "nominal_bpm": 150,         // used until a track is chosen
            "file": "videos/<folder>/track.mp3", "allow_unlisted": true,  // or a licensed track from shared/music
            "downbeat": 0.188, "gain_db": -3.0, "restart_after_silence": true},

  "structure": {"beats_per_bar": 4, "sections": [
    {"name": "dark", "bars": 3, "cut_every": 2, "label": "DARK KAWAII",
     "shots": {"source": "danceA", "source_in": 1.0, "framings": ["wide", "close", "push"],
               "speed_ramp": {"shots": 2, "speed": 1.6, "from": "end"}, "wrap_to": 1.0}},
    {"name": "blackout", "beats": 2, "music": "silent",
     "events": {"stop": ["start"], "build": ["end"]},      // SFX: kind -> "start" | "end" | beats
     "shots": {"source": "doorway", "framing": "wide", "align": {"source_time": 3.0, "to": "start"}}},
    {"name": "outfit", "seconds": 4.2,                     // length in seconds instead of bars / beats
     "cuts_at_s": [2.4], "cuts_at": [6],                   // exact cuts: seconds / beats from the section start
     "shots": {"source": "danceA", "align": {"source_time": 5.1, "to": "start"}}},
    {"name": "drop", "bars": 4, "cut_every": 2, "drop": true, "events": {"section": ["start"]},
     "shots": {"source": "danceA", "source_in": 4.5, "framings": ["wide", "close"]}}
  ]},

  "labels": {"dark": [{"text": "♥ DARK KAWAII ♥", "fill": "#ff2e88", "stroke": "#14000a", "y": 1470, "size": 96,
                       "delay_beats": 1, "seconds": 1.6}]}, // styled lines; no emoji (FilmCraft cannot draw them)

  "effects": {"punch": ["dark", "drop"],                    // punch-in on the section's first shot
    "transitions": [
      {"section": "drop", "effect": "flash", "frames": 6},          // on the cut into the section
      {"section": "drop", "every_other_cut": "zoom_blur"},
      {"section": "drop", "cuts": [2, 4], "effect": "cross_zoom"},  // shot numbers inside the section, or "all"
      {"shot": 12, "effect": "flash"},                              // shot number in the whole video
      {"at": 11.0667, "effect": "dip", "color": [1, 1, 1, 1]},      // must be a cut, else a PROBLEM
      {"at_frame": 332, "effect": "flash", "seconds": 0.2, "align": "start"}]},

  "narration": {"voice": "af_bella", "speed": 1.0, "lines": [
      {"text": "Approved wording.", "at": 0.3},                     // seconds
      {"text": "Who wins?", "spoken": "Who wins??", "section": "vote", "beats": 1, "offset": 0.1},
      {"text": "Tell us in the comments!"}]},                       // no time: follows the previous line
  // older form still works: "narration": [{"file": "videos/<folder>/audio/vo_N1.wav", "at": 0.05}]

  "subtitles": true,                    // or {"mode": "track" | "text" | "srt" | "off", "margin": 0.24,
                                        //     "cues": [{"start": 0.1, "end": 0.9, "text": "..."}], "file": "x.srt"}
  "sfx": {"on_cuts": false, "section_whoosh": false, "prefer": {"stop": "click", "section": "sub-impact-01"}},
  "style": {"mix": {"limiter": true}, "subtitles": {"size": 60}},  // house-style overrides for this video
  "export": {"file": "example.mp4"},    // default <id>.mp4
  "qc": {"allow_black": ["blackout"]}   // sections where a dark picture is intended
}
```

## Things worth knowing

- **Time base.** Sections are in bars and beats of the chosen track; seconds follow its detected tempo. Every cut is
  rounded to a frame. Use `seconds`, `cuts_at_s` and `at_frame` when a moment in the footage decides the cut (an
  outfit change, a pose hit); `align` puts a source moment exactly on the section start or end.
- **Transition on an outfit change.** `"align": "start"` begins the transition on the cut, so the incoming outfit is
  never shown early. Without `align` the builder tries centre, then start, then end.
- **Captions.** `text` is the approved wording and is what the captions show; `spoken` only changes what the voice
  reads. Cue timings are measured from the narration audio, so narrate before the final plan.
- **Subtitle modes.** `track`: FilmCraft caption track, burned in by the export. `text`: styled text clips with a
  pop-in (use when captions must sit away from the bottom margin). `srt`: file only.
- **House style.** Fonts, sizes, margins, label animation, transition length, limiter, export preset, QC limits:
  `scripts/shortkit/house_style.json`. The limiter is off by default; turn it on per video under `style.mix`.
- **Files written.** `<id>.fcproj`, `<id>.srt`, `audio/vo_NN.wav`, `audio/narration.json`, `exports/<name>.mp4`,
  `.export.json`, `.qc.json`, `.contact.jpg`. Source media are only read.
