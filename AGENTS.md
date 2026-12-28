# Video production instructions

## Scope

This workspace produces editable YouTube Shorts in FilmCraft or the installed official CapCut desktop app. Use FilmCraft and its `filmcraft-cli` MCP/CLI interfaces, or CapCut's native desktop interface, for editing and rendering. Use the editor requested by the user; if none is specified, preserve the editor and project format already used by that video. Do not introduce HyperFrames, HTML/GSAP compositions, Blender, VideoOS, a custom renderer, or another editing platform.

The publishing language is English. Titles, captions, scripts, and generated or selected voiceover must be English unless the user explicitly requests another language for a specific video. Never mix languages between voiceover and on-screen text.

Preserve all user media. Never overwrite or transcode source files in `assets/`. Do not download substitute footage. Do not use paid services without explicit approval. Do not commit, push, publish, or upload.

## Stable environment

- FilmCraft app: `/Applications/FilmCraft.app`, version 0.20.1 when this workspace was initialized.
- CLI: `/Users/georgeyovchev/.local/bin/filmcraft-cli`, version 0.20.1 when initialized.
- Preferred control: MCP Bridge at `127.0.0.1:9876` through `scripts/filmcraft-mcp-bridge.sh`.
- CapCut: use only the installed official desktop app and its native project format. Do not install plug-ins, extensions, templates, or paid assets without explicit approval.
- Authentication is session-scoped. Never print, document, log, or commit `FILMCRAFT_CONTROL_TOKEN`. The launcher stores it in a private runtime directory outside this repository.
- If the MCP tool is unavailable after configuration changes, restart Codex. Never claim the Bridge works until a command against the live app succeeds.

Do not rediscover the whole environment for each video. Check versions only when commands fail or the installed version changes. Use `filmcraft-cli commands`, `describe <command>`, and the official FilmCraft agent/control documentation only for commands whose behavior is uncertain.

## Per-video workflow

1. Read only that video's `brief.txt`, `script.txt`, media inventory, and shared/brand assets relevant to the brief.
2. Probe media with FilmCraft `probe` or `ffprobe`. Review representative frames and the portions needed for the narration; do not exhaustively extract every frame.
3. If `voiceover.wav` exists, make it the timing spine. Keep the approved script wording in captions and align it to the actual recording. FilmCraft's local `sequence.transcribe` and `transcript.createCaptions`, or CapCut's local caption tools, may supply timings; correct the text to the approved script.
4. Create/open one native project for the chosen editor: one `.fcproj` inside the video folder for FilmCraft, or one CapCut desktop project associated with that video. Use a 1080×1920, 9:16 Rec.709 sequence, normally 30 fps unless the sources or brief require another rate. Keep CapCut drafts and supporting files clearly associated with the video's folder and do not overwrite source media.
5. Import sources from `assets/`, `voiceover.wav`, approved files from `brand/`, `shared/music/`, and `shared/sfx/`. Respect explicit numeric ordering. It is not necessary to use every asset.
6. Place and trim nondestructively. Typical 35–60 second edits may use roughly 25–40 shots, but narration and visual clarity control pacing.
7. Reframe each source carefully. In FilmCraft, use `clip.fillFrame`/Motion controls only after checking the result. In CapCut, use the equivalent native Transform, Crop, and keyframe controls. Keep faces and important objects visible. Add restrained position/scale keyframes for zoom, pan, and punch-in. Use only effects and transitions verified to exist in the chosen installed editor.
8. Add captions with high contrast, outline, no more than two lines when practical, and enough lower margin to avoid Shorts controls. Do not promise word-by-word karaoke animation unless the chosen installed editor is first verified to support the intended method.
9. Add music, SFX, and watermark only from provided or pre-approved sources. Keep narration intelligible and avoid clipping.
10. Save the native project, render a preview for inspection, then export to `exports/` using FilmCraft's built-in `YouTube Shorts 1080×1920` preset or equivalent CapCut settings.
11. Inspect the exported MP4 with `ffprobe` and representative frames. Reopen the saved project in the chosen editor and confirm media is online and timeline edits persist.

If footage, voiceover, logo, music, or approval is missing, state exactly what is missing. Do not fabricate media.

## Exception: `videos/v005-november-17-blackout/` only

Approved by the user on 2026-11-16. Applies to this one video folder and does not change the default Shorts workflow above.

- Main deliverable: a ~12-minute long-form documentary, 1920×1080, 16:9, 30 fps, Rec.709. Also a 45–60 s 9:16 promotional Short cut from the same verified narration.
- HyperFrames/GSAP may be used to render motion graphics (maps, timers, timelines, title cards) as MP4/PNG files placed in that video's `assets/`. FilmCraft remains the editor for the final edit and the export.
- Local TTS (Kokoro) may generate the narration. Paid AI video generation, subscriptions or credit use still need separate explicit approval.
- Everything else in this file still applies: preserve user media, publish nothing, and approved script wording controls the captions.

## Corrections

For revisions, reopen and modify the existing native FilmCraft or CapCut project; do not rebuild the edit or switch editors unless the user requests it. Keep filenames stable unless the user requests versions.

