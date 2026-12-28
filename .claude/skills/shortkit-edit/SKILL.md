---
name: shortkit-edit
description: Build, revise, export and check a spec-driven YouTube Short in this workspace with FilmCraft, using the shortkit commands (plan, narrate, build, export, qc). Use for any edit that has, or should get, a videos/<folder>/spec.json. Not for generating images or clips.
---

# Editing a Short from a spec

One data file per video (`videos/<folder>/spec.json`), five fixed commands. Do not write a per-video script, and
do not type FFmpeg or FilmCraft commands for anything these commands cover. Generation (Flow, images, motion
transfer) is a separate step: this skill starts when the clips are in the video folder.

Rules that always apply (see `AGENTS.md`): never change or re-encode source media; never publish or upload; captions
carry the approved wording; one agent session per video.

## Commands

Run from the workspace root. Quote the spec path (folders contain spaces and emoji).

| Step | Command | Result |
| --- | --- | --- |
| 1 plan | `~/.venvs/shortkit/bin/python scripts/shortkit-plan.py "<spec>" --strict` | Timeline, shots, music, narration, subtitles; exits 1 on PROBLEMS |
| 2 narrate | `~/.venvs/hf-kokoro/bin/python scripts/shortkit-narrate.py "<spec>"` | Only when the spec has narration text; writes `audio/vo_NN.wav` |
| 3 build | `~/.venvs/shortkit/bin/python scripts/shortkit-skeleton.py "<spec>"` | Creates `<id>.fcproj` (headless; refuses to overwrite) and prints a build report |
| 4 export | `~/.venvs/shortkit/bin/python scripts/shortkit-export.py "<spec>"` | `exports/<id>.mp4` with the house preset, plus `<id>.export.json` |
| 5 qc | `~/.venvs/shortkit/bin/python scripts/shortkit-qc.py "<spec>"` | `exports/<id>.qc.json`, `<id>.contact.jpg`; exits 1 on FAIL |

Headless commands (3, 4, 5) work on the saved project file and need no app. Do not start, restart or kill FilmCraft
for them.

## Workflow

1. Read the video's `brief.txt` / `script.txt` and list its clips. Write or edit `spec.json`
   (format: [reference/spec.md](reference/spec.md)). Framings, shot order and wording are the judgement calls;
   everything else comes from the house style (`scripts/shortkit/house_style.json`). Override a house value only
   under the spec's `"style"` key, and only when this video needs it.
2. Plan. Fix every PROBLEM in the spec and plan again. WARNINGS are notes: read them, keep going.
3. If the plan lists narration as MISSING or STALE, narrate, then plan again (cue timings come from the audio).
4. Build. `"problems": []` in the report is required. `placeholders` lists sources that do not exist yet.
5. Export, then QC. Read the QC summary first.
6. Open the contact sheet (one image, one numbered tile per shot plus label and subtitle moments). Check what QC
   cannot: faces and hands in frame, crops, label and caption placement, the right clip in each shot.
7. To fix something, edit the spec and repeat from step 2. Stop after three rounds and report what is still wrong.
8. Report: export path, QC result with every WARN, what you saw on the contact sheet, and what needs the owner's eye.

## Revisions

- **Rebuild from the spec:** build into a scratch file with `--project <new.fcproj>`, export with
  `--project <new.fcproj> --out <file>`, compare, then ask before replacing the project the owner works in.
- **Project open in the live app:** `shortkit-skeleton.py "<spec>" --update` clears every clip and refills the open
  sequence from the spec (needs the Bridge), then `shortkit-export.py "<spec>" --bridge --overwrite`.
  Hand edits made in the app are lost by `--update`: ask first if the owner has edited by hand.
- `shortkit-export.py` needs `--overwrite` to replace an existing export. Keep file names stable.

## When something fails

| Symptom | Do this |
| --- | --- |
| `refusing to overwrite <id>.fcproj` | The project exists. Use `--project` for a scratch build or `--update` for the live app. |
| `transition not applied` in the build report | The effect name is wrong or the cut has no room: check [reference/filmcraft-commands.md](reference/filmcraft-commands.md). |
| QC `timeline` fails | The project does not match the spec (edited by hand, or built from an older spec). Rebuild. |
| QC `layout` fails | A caption covers a label: move the label `y`, change `subtitles.margin`, or move the line. |
| QC `copy` warns | AI-writing tells in `script.txt` / `youtube-metadata.md` (vendored SlopMonster checker; check alone: `python3 scripts/shortkit/deslop.py --text "$(cat <file>)"`). Advisory: list the hits for the owner, rewrite only with approval (approved wording controls captions). Travel words and pronunciation hyphens are expected false hits. |
| QC `black` warns | Every frame has a clip, so it is the footage. Look at that tile; add `"qc": {"allow_black": ["<section>"]}` if intended. |
| QC `loudness` / `true-peak` fails | Export with the house preset (it normalises to -14 LUFS); do not hand-tune gains to chase the number. |
| Bridge errors with `--update` / `--bridge` | `scripts/start-filmcraft-bridge.sh`, once. If it still fails, switch to the headless commands. |
| The spec cannot express the edit | Say so. Use single FilmCraft commands from the reference only for that part, and list them in the report. |

## Tests

`~/.venvs/shortkit/bin/python -m pytest scripts/tests -q` (about 30 s; includes a v012 rebuild that must match the
shipped export byte for byte). Run it after changing anything under `scripts/shortkit*`.
