#!/usr/bin/env python3
"""End-to-end test of the shared audio pipeline on v011 'Housewife vs Club Girls', in a SCRATCH project.

  1. audio plan from scripts/specs/v011-audio-test.json: music chosen by style from shared/music/tracks.csv, beats
     detected (aubio, cached), drops aligned, ducking keyframes from the real narration, SFX from shared/sfx
  2. new FilmCraft project in --out (offline/headless CLI; refuses to overwrite), audio placed by shortkit.place_audio
  3. export the mix (WAV, -14 LUFS) and mux it with the picture of the existing v011 export into a preview MP4
  4. QA: loudness / true peak / silences of new vs original, music level under narration vs between lines,
     project reopened and inspected
The v011 project, its sequences and exports are only read. Nothing is written outside --out except the beat cache.

The preview keeps the picture of the current v011 export, so the cuts are NOT moved (snap off); the report lists
where beat snapping would move them once the picture template is rebuilt.

Run: ~/.venvs/shortkit/bin/python scripts/shortkit-v011-audio-test.py --out <empty scratch dir>
"""
import argparse, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import audio_plan, paths, place_audio, qa  # noqa: E402
from shortkit.filmcraft import FilmCraft  # noqa: E402

SPEC = os.path.join(paths.ROOT, "scripts", "specs", "v011-audio-test.json")
ORIGINAL = os.path.join(paths.VIDEOS, "v011-club-girls-vs-housewife", "exports", "housewife-vs-club-girls.mp4")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise SystemExit(f"--out must be empty: {out}")
    spec = json.load(open(SPEC))

    # ---- 1. plans: the preview (cuts fixed to the existing picture) and the beat-snapped version for the report
    preview_plan = audio_plan.plan({**spec, "snap": None})
    snapped_plan = audio_plan.plan(spec)
    json.dump(preview_plan, open(os.path.join(out, "plan-preview.json"), "w"), indent=1)
    json.dump(snapped_plan, open(os.path.join(out, "plan-beat-snapped.json"), "w"), indent=1)
    if not preview_plan["music"]:
        raise SystemExit("no music selected: " + "; ".join(preview_plan["warnings"]))

    # ---- 2. scratch FilmCraft project
    proj = os.path.join(out, "v011-audio-test.fcproj")
    fc = FilmCraft.new_project(proj, "v011-audio-test")
    fc("file.newSequence", {"name": "Audio test 9x16", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                            "video": 1, "audio": 3, "mix": "Stereo"})
    placed = place_audio.apply(fc, preview_plan, narration_track="A1", music_track="A2", sfx_first_track=4)
    pic = spec.get("picture_audio", [])
    items = dict(zip([p["file"] for p in pic], fc.import_files([os.path.join(paths.ROOT, p["file"]) for p in pic])))
    home = []
    for p in pic:  # A3: the housewife clips' original audio (part of the picture template in a real build)
        c = fc("timeline.place", {"item": items[p["file"]], "track": "A3", "time": fc.t(p["start"]), "insert": False,
                                  "video": False, "sourceIn": {"seconds": p["source_in"]},
                                  "duration": {"frame": fc.fr(p["end"]) - fc.fr(p["start"])}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": p["gain_db"]})
        home.append(c)
    for c in home[1:]:
        fc("sequence.applyAudioTransition", {"clip": c, "effect": "constant_power", "frames": 12, "edge": "in",
                                             "align": "center"}, ok=True)
    fc("timeline.setTrack", {"track": "A3", "name": "Housewife original audio"}, ok=True)
    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})  # same master chain as v011-build-vo.py
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})

    # ---- 3. export + preview
    wav = os.path.join(out, "v011-new-audio-mix.wav")
    fc.export(wav, fmt="wav", loudnessLufs=-14)
    preview = os.path.join(out, "v011-new-audio-preview.mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", ORIGINAL, "-i", wav, "-map", "0:v:0",
                    "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags",
                    "+faststart", preview], check=True)

    # ---- 4. QA
    regions = preview_plan["music"]["speech_regions"]
    seg1 = preview_plan["music"]["segments"][0]
    talk = [r for r in regions if r[0] >= seg1["start"] and r[1] <= seg1["end"]]
    gaps = [(a[1] + 0.3, b[0] - 0.06) for a, b in zip(talk, talk[1:]) if b[0] - a[1] > 0.5]
    reopened = FilmCraft(project=proj).inspect("sequence")
    tracks = {f"A{i + 1}": len(t.get("items", [])) for i, t in enumerate(reopened.get("audio", []))}
    missing = FilmCraft(project=proj).run(["exec", "media.findMissing", "{}"], save=False)
    report = {
        "music": {k: preview_plan["music"][k] for k in ("file", "licence", "gain_db", "duck_db")},
        "music_segments": [{k: s[k] for k in ("start", "end", "source_in")} | {"volume_keys": len(s["volume_keys"])}
                           for s in preview_plan["music"]["segments"]],
        "beatmap": preview_plan["beatmap"],
        "sfx_placed": len(preview_plan["sfx"]), "sfx_lanes": preview_plan["sfx_lanes"],
        "sfx_by_event": {e: sum(s["event"] == e for s in preview_plan["sfx"]) for e in
                         sorted({s["event"] for s in preview_plan["sfx"]})},
        "warnings": preview_plan["warnings"],
        "beat_snapping_if_rebuilt": [{"cut": c["orig"], "to": c["time"], "shift": c["shift"]}
                                     for c in snapped_plan["cuts"] if c["snapped"] and abs(c["shift"]) > 1e-6],
        "cuts_locked_or_outside_music": [c["orig"] for c in snapped_plan["cuts"] if not c["snapped"]],
        "new_mix": {**qa.loudness(wav), "silences_-40dB_0.3s": qa.silences(wav),
                    "duration": float(qa.probe(wav)["format"]["duration"])},
        "original_export_audio": {**qa.loudness(ORIGINAL), "silences_-40dB_0.3s": qa.silences(ORIGINAL)},
        "preview": qa.probe(preview),
        "reopened_project": {"audio_track_clip_counts": tracks, "media.findMissing": missing,
                             "filmcraft_cli_calls": fc.calls},
        "placed_clip_ids": {k: len(v) for k, v in placed.items()},
        "music_under_narration_vs_gaps_db": {
            "speech_regions_in_club_segment": talk,
            "note": "mean volume of the whole mix in each window; ducking lowers music by duck_db under speech",
            "gap_windows": [[round(a, 2), round(b, 2), qa.mean_volume(wav, a, b - a)] for a, b in gaps if b - a > 0.08]},
        "music_volume_keys": [s["volume_keys"] for s in preview_plan["music"]["segments"]],
    }
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1, default=str)
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    main()
