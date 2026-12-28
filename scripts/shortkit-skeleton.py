#!/usr/bin/env python3
"""Build or refresh a FilmCraft edit for a structured spec (see shortkit/structure.py).

  new:      ~/.venvs/shortkit/bin/python scripts/shortkit-skeleton.py "<spec.json>" [--project <path.fcproj>]
            creates the project (refuses to overwrite) and fills it
  refresh:  ~/.venvs/shortkit/bin/python scripts/shortkit-skeleton.py "<spec.json>" --update
            in the project OPEN IN THE LIVE APP (Bridge): clears every clip and rebuilds them from the spec
            (sequence, markers and the project's bins stay)

Contents
  V1  every planned shot with its framing (spec sources.<key>.framings); offline placeholder for a missing source
  V2  labels (spec "labels": styled lines per section, pop-in animation; plain text otherwise)
  effects (spec "effects"): punch-in on a section's first shot, video transitions (shortkit/effects.py: per section,
      every other cut, a shot number, or an exact time / frame)
  A1  narration (spec "narration": shortkit/narration.py; generate the files first with shortkit-narrate.py)
  A2  music (style -> licensed track from shared/music/tracks.csv, beat-aligned, silent sections muted, ducked
      under the narration)
  A4+ SFX lanes from the audio plan (spec "sfx")
  C1 or a video track: subtitles (spec "subtitles": shortkit/subtitles.py), and <video>/<id>.srt
  Mix limiter when the house style / spec "style" asks for one; markers for every section
Constants (fonts, sizes, margins, transition length, limiter) come from shortkit/house_style.json; a spec overrides
them under "style". Prints a JSON build report (shots, effects, narration, subtitles, cli_calls, problems).
"""
import argparse, importlib.util, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import audio_plan, framing, house, narration, place_audio, structure, subtitles  # noqa: E402
from shortkit.filmcraft import FilmCraft  # noqa: E402

_spec = importlib.util.spec_from_file_location("plan_cli", os.path.join(os.path.dirname(__file__), "shortkit-plan.py"))
plan_cli = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(plan_cli)  # shared CLI helper, not a video script

COLOURS = ["#ff7eb6", "#c9a0ff", "#ffd23f", "#222222", "#37e6ff", "#a7f432", "#ff9a3c"]


def resolve_framing(spec, sh):
    src = spec["sources"][sh["source"]]
    f = (src.get("framings") or {}).get(sh["framing"], sh["framing"])
    return f if isinstance(f, list) or f in ("fill", "push") else "fill"


def place_shots(fc, r, spec, items, placeholder=(), st=None):
    st = st or house.style(spec)
    clips = []
    for i, sh in enumerate(r["shots"]):
        src = spec["sources"][sh["source"]]
        frames = fc.fr(sh["end"]) - fc.fr(sh["start"])
        speed = float(sh.get("speed", 1.0))
        if abs(speed - 1.0) > 1e-6:  # FilmCraft keeps the source range and shortens the clip: place k x the frames,
            frames = math.ceil(frames * speed - 1e-6)  # (rounded up: the next shot overwrites a 1-frame overhang)
        p = {"item": items[sh["source"]], "track": "V1", "time": fc.t(sh["start"]), "insert": False, "audio": False,
             "duration": {"frame": frames}}
        if not src.get("still"):
            p["sourceIn"] = {"seconds": sh["source_in"]}
        c = fc("timeline.place", p)["clips"][0]
        if abs(speed - 1.0) > 1e-6:
            fc("clip.speedDuration", {"clips": [c], "speed": round(speed * 100, 3), "ripple": False})
        tag = f" x{speed:g}" if abs(speed - 1.0) > 1e-6 else ""
        fc("clip.rename", {"clip": c, "name": f"{i + 1:02} {sh['section']} {sh['source']} {sh['framing']}{tag}"})
        clips.append(c)
        if sh["source"] not in placeholder:
            w, h = src.get("size", st["framing"]["default_source_size"])
            framing.apply(fc, c, resolve_framing(spec, sh), sh["start"], sh["end"], w, h, still=bool(src.get("still")),
                          push_scale=st["framing"]["push_scale"])
    return clips


def place_labels(fc, r, spec, st=None):
    L = (st or house.style(spec))["labels"]
    styles = spec.get("labels") or {}
    for s in r["sections"]:
        lines = styles.get(s["name"])
        if not lines and s["label"]:
            lines = [{"text": s["label"].encode("ascii", "ignore").decode().strip()}]
        for li, ln in enumerate(lines or []):
            st = s["start"] + float(ln.get("delay_beats", 0)) * 60.0 / r["tempo"]["bpm"]
            dur = float(ln.get("seconds", min(L["max_seconds"], s["end"] - st)
                                   if s["name"] != r["sections"][-1]["name"] else s["end"] - st))
            size, y, x = int(ln.get("size", L["size"])), int(ln.get("y", L["y"])), int(ln.get("x", L["x"]))
            g = fc("graphics.newText", {"text": ln["text"], "position": [x, y], "size": size, "seconds": dur,
                                        "track": 1 + li, "time": fc.t(st)})["clip"]  # one track per line
            fc("graphics.set", {"clip": g, "layer": 0, "props": {
                "font": L["font"], "font_style": L["font_style"], "size": size, "align": "center", "position": [x, y],
                "fill_color": ln.get("fill", L["fill"]), "stroke": True,
                "stroke_width": int(ln.get("stroke_width", L["stroke_width"])),
                "stroke_color": ln.get("stroke", L["stroke"]), "shadow": bool(L["shadow"])}}, ok=True)
            fc("clip.rename", {"clip": g, "name": f"LABEL {ln['text']}"})
            for t, sc in L["pop"]:
                fc("effects.setParam", {"clip": g, "effect": "motion", "param": "scale", "value": sc,
                                        "time": fc.t(st + t), "keyframe": True}, ok=True)


def _transition(fc, clip, tr, T):
    name = T["aliases"].get(tr["effect"], tr["effect"])
    params = {**(tr.get("params") or {}), **({"color": tr["color"]} if tr.get("color") else {})}
    extra = {"params": params} if params else {}
    return any(fc("sequence.applyVideoTransition", {"clip": clip, "effect": name, "frames": tr["frames"], "edge": "in",
                                                    "align": al, **extra}, ok=True) is not None
               for al in tr["align"])


def apply_effects(fc, r, spec, clips, st=None):
    st = st or house.style(spec)
    F = st["framing"]
    fx = spec.get("effects") or {}
    shots = r["shots"]
    first = {}
    for i, sh in enumerate(shots):
        first.setdefault(sh["section"], i)
    done = []
    for name in fx.get("punch", []):  # punch-in on the section's first shot (static framings only)
        i = first.get(name)
        if i is None:
            continue
        sh = shots[i]
        src = spec["sources"][sh["source"]]
        f = resolve_framing(spec, sh)
        w, h = src.get("size", F["default_source_size"])
        if isinstance(f, list) and len(f) == 4:
            continue  # already a push
        base = framing.fill_scale(w, h) if not isinstance(f, list) else f[0]
        for t, sc in ((sh["start"], base * F["punch_scale"]), (sh["start"] + F["punch_seconds"], base)):
            fc("effects.setParam", {"clip": clips[i], "effect": "motion", "param": "scale", "value": round(sc, 2),
                                    "time": fc.t(t), "keyframe": True}, ok=True)
        done.append(f"punch {name}")
    skipped = []
    for tr in r["transitions"]:  # resolved by shortkit/effects.py, in spec order
        (done if _transition(fc, clips[tr["shot"]], tr, st["transitions"]) else skipped).append(tr["label"])
    return done, skipped


def place_subtitles(fc, r, st, replace=False):
    """Write the SRT, then put the cues in the edit: caption track C1 (burned in on export) or styled text clips."""
    sub = r.get("subtitles")
    if not sub:
        return None
    subtitles.write_srt(sub["cues"], sub["srt"])
    S, out = sub["style"], {"mode": sub["mode"], "cues": len(sub["cues"]), "srt": sub["srt"]}
    if sub["mode"] == "track" and sub["cues"]:
        if replace:
            fc("captions.deleteTrack", {"track": "C1"}, ok=True)
        fc("captions.import", {"path": sub["srt"], "name": S["name"], "language": S["language"]})
        fc("captions.setStyle", {"track": "C1", "font": S["font"], "fontStyle": S["font_style"], "size": S["size"],
                                 "color": S["color"], "background": bool(S["background"]), "align": S["align"],
                                 "anchor": S["anchor"], "margin": S["margin"], "outline": S["outline"],
                                 "outlineColor": S["outline_color"]})
    elif sub["mode"] == "text" and sub["cues"]:
        labels = (r.get("_spec") or {}).get("labels") or {}
        track = 1 + max([len(v) for k, v in labels.items() if isinstance(v, list)] + [1])  # above every label line
        have = len(fc.inspect("sequence").get("video", []))
        if track + 1 > have:
            fc("sequence.addTracks", {"video": track + 1 - have, "audio": 0})
        for c in sub["cues"]:
            n, size = len(c["lines"]), int(c.get("size", S["size"]))
            y = int(S["y"]) - int((n - 1) * size * 1.18)  # a second line grows upwards: the block's foot stays put
            g = fc("graphics.newText", {"text": "\n".join(c["lines"]), "position": [540, y], "size": size,
                                        "seconds": c["end"] - c["start"], "track": track, "time": fc.t(c["start"])})["clip"]
            fc("graphics.set", {"clip": g, "layer": 0, "props": {
                "font": S["font"], "font_style": S["font_style"], "size": size, "align": "center", "position": [540, y],
                "fill_color": c.get("color", S["color"]), "stroke": True, "stroke_width": int(S["stroke_width"]),
                "stroke_color": S["outline_color"], "shadow": True}}, ok=True)
            fc("clip.rename", {"clip": g, "name": f"CAP {c['text']}"})
            for t, sc in S["pop"]:
                fc("effects.setParam", {"clip": g, "effect": "motion", "param": "scale", "value": sc,
                                        "time": fc.t(c["start"] + t), "keyframe": True}, ok=True)
        out["track"] = f"V{track + 1}"
    return out


def apply_mix(fc, st):
    """Master limiter on the Mix strip (house mix.limiter); added once, its ceiling always set."""
    M = st["mix"]
    if not M.get("limiter"):
        return None
    mix = fc("mixer.inspect", {}, ok=True) or {}
    if "hard_limiter" not in json.dumps(mix):
        fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": float(M["limiter_ceiling_db"])}})
    return {"limiter_ceiling_db": float(M["limiter_ceiling_db"])}


def _walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)


def fill(fc, spec, base, r, items, placeholder=(), markers=True, replace=False):
    st = house.style(spec)
    framing.set_frame(st["frame"]["width"], st["frame"]["height"])
    r["_spec"] = spec
    clips = place_shots(fc, r, spec, items, placeholder, st)
    if markers:
        for j, s in enumerate(r["sections"]):
            fc("markers.add", {"target": "program", "time": fc.t(s["start"]), "name": s["name"].upper(),
                               "comment": f"bar {s['bar']} beat {s['beat']}, {s['beats']} beats",
                               "color": COLOURS[j % len(COLOURS)], "durationFrames": fc.fr(s["end"]) - fc.fr(s["start"])})
    place_labels(fc, r, spec, st)
    fx, fx_skipped = apply_effects(fc, r, spec, clips, st)
    plan = r["audio_plan"]
    if plan is None:  # no track yet: the style still drives the SFX
        aspec = structure.audio_spec(spec, structure.resolve(spec["structure"], r["tempo"]["bpm"]),
                                     narration=narration.for_audio_plan(r.get("narration") or []))
        mstyle = (spec.get("music") or {}).get("style")
        plan = audio_plan.plan({**aspec, "music": {"style": mstyle, "file": "__no_track_yet__"} if mstyle else None})
    placed = place_audio.apply(fc, plan, narration_track=st["narration"]["track"], music_track="A2", sfx_first_track=4,
                               place_narration=bool(plan.get("narration")))
    if placed["narration"] and float(st["narration"]["gain_db"]):
        fc("clip.audioGain", {"clips": placed["narration"], "mode": "set", "db": float(st["narration"]["gain_db"])})
    subs = place_subtitles(fc, r, st, replace)
    mix = apply_mix(fc, st)
    fc("file.save", {})
    r.pop("_spec", None)
    problems = list(r.get("problems") or []) + [f"transition not applied: {x}" for x in fx_skipped]
    return {"shots": len(clips), "effects": fx, "music": (plan.get("music") or {}).get("file"),
            "music_segments": [(s["start"], s["end"], s["source_in"]) for s in (plan.get("music") or {}).get("segments", [])],
            "sfx": sorted({f"{s['event']}:{os.path.basename(s['file'])}" for s in plan["sfx"]}),
            "narration": len(placed["narration"]), "subtitles": subs, "mix": mix, "duration": r["duration"],
            "placeholders": sorted(placeholder), "cli_calls": fc.calls, "problems": problems,
            "warnings": r["warnings"]}


def create(spec_path, proj=None):
    spec = json.load(open(spec_path))
    base = os.path.dirname(spec_path)
    proj = proj or os.path.join(base, spec["id"] + ".fcproj")
    r = plan_cli.build(spec_path)
    fc = FilmCraft.new_project(proj, spec["id"])
    F = house.style(spec)["frame"]
    fc.fps = spec.get("fps", F["fps"])
    fc("file.newSequence", {"name": spec.get("title", spec["id"]) + (" 9x16" if F["height"] > F["width"] else " 16x9"), "width": F["width"], "height": F["height"],
                            "fps": fc.fps, "sampleRate": F["sample_rate"], "video": 3, "audio": 3, "mix": "Stereo"})
    items, placeholder = {}, []
    real = [(k, os.path.join(base, s["file"])) for k, s in spec["sources"].items()
            if s.get("file") and os.path.exists(os.path.join(base, s["file"]))]
    if real:
        items.update(dict(zip([k for k, _ in real], fc.import_files([p for _, p in real]))))
    for k, s in spec["sources"].items():
        if k not in items and any(sh["source"] == k for sh in r["shots"]):
            items[k] = fc("file.newOfflineFile", {"name": f"{k} (TO GENERATE)", "fileName": f"{k}.mp4", "video": True,
                                                  "audio": False, "width": 1080, "height": 1920, "fps": 24,
                                                  "seconds": float(s.get("expected_duration") or 8.0)})["item"]
            placeholder.append(k)
    return {"project": proj, **fill(fc, spec, base, r, items, placeholder)}


def update(spec_path):
    """Clear every clip in the live app's open sequence and rebuild it from the spec."""
    spec = json.load(open(spec_path))
    base = os.path.dirname(spec_path)
    r = plan_cli.build(spec_path)
    fc = FilmCraft(bridge=True)
    fc.fps = spec.get("fps", 30)
    seq = fc.inspect("sequence")
    old = [it["clip"] for tr in seq.get("video", []) + seq.get("audio", []) for it in tr.get("items", [])]
    if old:
        fc("timeline.delete", {"clips": old, "ripple": False})
    names = {n.get("name"): n["item"] for n in _walk(fc.inspect("project")) if "item" in n and n.get("name")}
    items, need = {}, []
    for k, s in spec["sources"].items():
        if s.get("file") and os.path.exists(os.path.join(base, s["file"])):
            (items.__setitem__(k, names[s["file"]]) if s["file"] in names else need.append(k))
    if need:
        items.update(dict(zip(need, fc.import_files([os.path.join(base, spec["sources"][k]["file"]) for k in need]))))
    missing = sorted({sh["source"] for sh in r["shots"]} - set(items))
    if missing:
        raise SystemExit(f"sources not available yet: {missing}")
    if seq.get("markers"):  # section times change with the track's tempo: replace the markers too
        fc("markers.clearAll", {"target": "program"})
    return {"cleared": len(old), **fill(fc, spec, base, r, items, markers=True, replace=True)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--project")
    ap.add_argument("--update", action="store_true", help="rebuild the project open in the live app from the spec")
    a = ap.parse_args()
    spec_path = os.path.abspath(a.spec)
    print(json.dumps(update(spec_path) if a.update else create(spec_path, a.project), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
