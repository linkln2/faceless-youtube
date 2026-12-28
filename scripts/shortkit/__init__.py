"""shortkit: shared, channel-independent building blocks for the FilmCraft Shorts pipeline.

Modules
  paths        workspace locations (shared music/SFX library, beat cache)
  styles       the music styles a video can ask for (energetic-phonk, kawaii-pop, ...)
  library      shared/music/tracks.csv and shared/sfx/sfx.csv: licensed-track selection, SFX lookup, usage log
  beats        beat detection (aubio) with grid fitting, cache, manual BPM / beat overrides and fallbacks
  timing       snapping cuts to beats, generating beat cuts, aligning a track's drop to a timeline moment
  audio_plan   pure-data audio plan for one video: music, ducking keyframes, snapped cuts, SFX placements
  filmcraft    thin wrapper around filmcraft-cli (live Bridge or offline --project mode)
  place_audio  writes an audio plan into a FilmCraft sequence (music, volume keyframes, SFX lanes)
  synth        numpy sound primitives shared by the SFX / placeholder exporters
  structure    bar-based sections -> seconds, cuts, shots, events (also sections in seconds and exact cuts)
  framing      reframing a source inside the 1080x1920 frame (scale, position, push)
  house        house style: one set of constants (house_style.json), overridable per spec under "style"
  narration    narration lines of a spec: approved text, generated files, where each line sits
  subtitles    subtitle cues from the approved narration wording, timed from the narration audio; SRT
  effects      which cut gets which video transition (section, shot number, exact time or frame)
  qa           measurements on an export (ffprobe, loudness, silence, black frames, SSIM, checksum)
  qc           pass / warn / fail checks of an export and its project against the plan
  contact      contact sheet: one labelled frame per shot, label and subtitle moment

Commands (scripts/): shortkit-plan.py, shortkit-narrate.py (Kokoro venv), shortkit-skeleton.py (build),
shortkit-export.py, shortkit-qc.py. The agent workflow is in .claude/skills/shortkit-edit/SKILL.md.

Nothing here imports a per-video script. Per-video scripts (v006-v011) are left untouched.
Run with ~/.venvs/shortkit/bin/python (numpy, soundfile, aubio, pytest).
"""
