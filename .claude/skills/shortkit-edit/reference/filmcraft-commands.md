# FilmCraft commands in use

The shortkit commands issue all of these. Use them directly only for something the spec cannot express, and say so
in the report. `filmcraft-cli describe <id>` prints a command's exact parameters; do not list all commands.

## Calling

| Mode | Call | Notes |
| --- | --- | --- |
| Headless | `filmcraft-cli --project "<p.fcproj>" --save exec <id> '<json>'` | Opens the file, runs, saves. No app. |
| Headless, read-only | `filmcraft-cli --project "<p.fcproj>" inspect sequence` | `inspect project` for bins and media |
| Live app | `scripts/filmcraft-control.sh exec <id> '<json>'` | Needs the Bridge; never print the control token |

Times are ticks: 254016000000 per second. Frame `f` at 30 fps is `f * 254016000000 // 30`. Most commands also take
`"seconds"` or `{"frame": n}`.

## Timeline

| Command | Parameters used | For |
| --- | --- | --- |
| `file.newProject` / `file.newSequence` | `name`; `width 1080, height 1920, fps 30, sampleRate 48000, video 3, audio 3` | New project and 9:16 sequence |
| `file.import` (live) / `import <files>` (headless) | paths | Returns item ids |
| `timeline.place` | `item, track "V1"/"A2", time, insert false, sourceIn {seconds}, duration {frame}, audio false / video false` | Place a clip |
| `clip.fillFrame` | `clips [id]` | Scale to cover 1080x1920 |
| `effects.setParam` | `clip, effect "motion", param "scale"/"position", value, time, keyframe true` | Reframe, push, punch-in, label pop |
| `clip.speedDuration` | `clips, speed (percent), ripple false` | Speed ramp |
| `clip.rename` | `clip, name` | Readable timeline |
| `timeline.delete` | `clips, ripple false` | Clear before a refill |
| `sequence.addTracks` | `video n, audio n, audioAfter "A3"` | More tracks |
| `timeline.setTrack` | `track, name` | Name a track |
| `markers.add` / `markers.clearAll` | `target "program", time, name, comment, color, durationFrames` | Section markers |

## Text and captions

| Command | Parameters used | For |
| --- | --- | --- |
| `graphics.newText` | `text, position [x, y], size, seconds, track (index, 1 = V2), time` | Label or text caption |
| `graphics.set` | `clip, layer 0, props {font, font_style, size, align, position, fill_color, stroke, stroke_width, stroke_color, shadow}` | Style it |
| `captions.import` | `path (.srt), name, language` | Caption track C1 |
| `captions.setStyle` | `track "C1", font, fontStyle, size, color, background, align, anchor, margin, outline, outlineColor` | House caption style |
| `captions.deleteTrack` / `captions.list` | `track "C1"` | Replace / read captions |

Text cannot draw emoji (it renders a missing-glyph box). The heart U+2665 works and takes the fill colour.

## Transitions and audio

| Command | Parameters used | For |
| --- | --- | --- |
| `sequence.applyVideoTransition` | `clip, effect, frames, edge "in", align "center"/"start"/"end", params {color}` | Effects in use: `flash`, `zoom_blur`, `cross_zoom`, `dip_to_color` |
| `sequence.applyAudioTransition` | `clip, effect "constant_power", edge, frames, align` | Music fades |
| `clip.audioGain` | `clips, mode "set", db` | Clip level |
| `clipMixer.set` | `clip, effect "volume", param "level", value (dB), keyframe true, time` | Ducking keyframes |
| `mixer.addInsert` / `mixer.setInsert` | `strip "Mix", effect "hard_limiter"` / `slot 0, params {max: -6.5}` | Master limiter |
| `mixer.inspect` | none | Read the mixer |

A transition fails when the clips have no handle on that side: the builder tries centre, then start, then end.

## Export and frames

| Command | Parameters used | For |
| --- | --- | --- |
| `file.exportMedia` | `path, preset "YouTube Shorts 1080×1920", wait true, burnCaptions true` | The house export (-14 LUFS, H.264, 12 Mbps) |
| `file.save` | none | Save (live app) |
| `filmcraft-cli render --seconds S --out f.png --scale 0.25` | | One program frame without exporting |

The export result lists `offlineMedia`; anything there means a placeholder or missing file was rendered.
