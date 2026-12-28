"""Write an audio plan (audio_plan.plan) into the active FilmCraft sequence.

Track layout (created if the sequence has fewer audio tracks):
  narration_track  narration lines at their `at` times (optional: pass place_narration=False if the template does it)
  music_track      one clip per music segment: clip gain = plan gain, volume keyframes = ducking, short fades
  sfx tracks       one track per SFX lane, starting at sfx_first_track
Every placed clip is named, so the timeline stays readable and editable by hand afterwards.
"""
import os

from . import paths


def _track_no(name):
    return int(str(name).lstrip("A"))


def ensure_audio_tracks(fc, needed):
    seq = fc.inspect("sequence")
    have = len(seq.get("audio", [])) if isinstance(seq, dict) else 0
    if needed > have:
        fc("sequence.addTracks", {"video": 0, "audio": needed - have, "audioAfter": f"A{have}" if have else "first"})
    return max(needed, have)


def apply(fc, plan, narration_track="A1", music_track="A2", sfx_first_track=4, place_narration=True,
          track_names=True):
    """Places everything; returns {'music': [clip ids], 'sfx': [clip ids], 'narration': [clip ids]}."""
    files = []
    if place_narration:
        files += [n["file"] if os.path.isabs(n["file"]) else os.path.join(paths.ROOT, n["file"]) for n in plan["narration"]]
    if plan.get("music"):
        files.append(plan["music"]["path"])
    files += sorted({s["path"] for s in plan["sfx"]})
    files = list(dict.fromkeys(files))
    items = dict(zip(files, fc.import_files(files))) if files else {}
    lanes = plan.get("sfx_lanes", 0)
    ensure_audio_tracks(fc, max(_track_no(music_track), _track_no(narration_track),
                                sfx_first_track + lanes - 1 if lanes else 0))
    out = {"narration": [], "music": [], "sfx": []}

    if place_narration:
        for n in plan["narration"]:
            p = n["file"] if os.path.isabs(n["file"]) else os.path.join(paths.ROOT, n["file"])
            c = fc("timeline.place", {"item": items[p], "track": narration_track, "seconds": n["at"], "insert": False,
                                      "video": False})["clips"][0]
            fc("clip.rename", {"clip": c, "name": f"VO {os.path.basename(p)}"})
            out["narration"].append(c)

    m = plan.get("music")
    if m:
        for i, s in enumerate(m["segments"]):
            frames = fc.fr(s["end"]) - fc.fr(s["start"])
            if frames <= 0:
                continue
            c = fc("timeline.place", {"item": items[m["path"]], "track": music_track, "time": fc.t(s["start"]),
                                      "insert": False, "video": False, "sourceIn": {"seconds": s["source_in"]},
                                      "duration": {"frame": frames}})["clips"][0]
            fc("clip.rename", {"clip": c, "name": f"Music {i + 1} {os.path.basename(m['file'])}"})
            fc("clip.audioGain", {"clips": [c], "mode": "set", "db": m["gain_db"]})
            for t, db in s["volume_keys"]:
                fc("clipMixer.set", {"clip": c, "effect": "volume", "param": "level", "value": db, "keyframe": True,
                                     "time": fc.t(t)})
            for edge, sec in (("in", s.get("fade_in", 0)), ("out", s.get("fade_out", 0))):
                if sec and sec > 0:
                    fc("sequence.applyAudioTransition", {"clip": c, "effect": "constant_power", "edge": edge,
                                                         "frames": max(1, fc.fr(sec)),
                                                         "align": "start" if edge == "in" else "end"}, ok=True)
            out["music"].append(c)

    for s in plan["sfx"]:
        frames = max(1, fc.fr(s["place_at"] + s["duration"]) - fc.fr(s["place_at"]))
        c = fc("timeline.place", {"item": items[s["path"]], "track": f"A{sfx_first_track + s['lane']}",
                                  "time": fc.t(s["place_at"]), "insert": False, "video": False,
                                  "duration": {"frame": frames}})["clips"][0]
        fc("clip.rename", {"clip": c, "name": f"SFX {s['event']} {os.path.basename(s['file'])}"})
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": s["gain_db"]})
        out["sfx"].append(c)

    if track_names:
        names = {narration_track: "Narration", music_track: "Music"}
        names.update({f"A{sfx_first_track + i}": f"SFX {i + 1}" for i in range(lanes)})
        for tr, name in names.items():
            if tr == narration_track and not place_narration:
                continue
            fc("timeline.setTrack", {"track": tr, "name": name}, ok=True)
    return out
