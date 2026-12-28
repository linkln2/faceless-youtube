#!/usr/bin/env python3
"""Assemble "The Day the World Went Dark" (revision 2) in FilmCraft from production/plan.json.

Rebuilds the revision project's timeline: V1 matte, V2 shots (video / stills / graphics /
labelled placeholders), V3 overlays + end card, V4 FICTIONAL SCENARIO badge, A1 narration,
A4 location sound, C1 captions, chapter markers, chapter grades and chapter dips.
Score and SFX (A2/A3) are placed by v005r2-audio.py afterwards.
Run with FC_PROJECT pointing at the revision .fcproj and FC_CLI at scripts/v005-fc-headless.sh.
"""
import importlib.util, json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V5 = os.path.join(ROOT, "videos", "v005-november-17-blackout")
R = os.path.join(V5, "revision-2-world-went-dark")
spec = importlib.util.spec_from_file_location("pm", os.path.join(ROOT, "scripts", "v005-place-media.py"))
pm = importlib.util.module_from_spec(spec); spec.loader.exec_module(pm)
fc, keyframes, motion_scale, clip_info, clip_gain, MOVES = pm.fc, pm.keyframes, pm.motion_scale, pm.clip_info, pm.clip_gain, pm.MOVES
TPS, FPS = pm.TPS, pm.FPS
SB = json.load(open(os.path.join(R, "production", "storyboard.json")))
PLAN = json.load(open(os.path.join(R, "production", "plan.json")))
NL = json.load(open(os.path.join(R, "audio", "narration_lines.json")))

GRADES = {"normal": {"temperature": 8, "contrast": 6, "saturation": 104, "vibrance": 5, "vignette_amount": -0.4},
          "blackout": {"temperature": -14, "tint": 2, "contrast": 10, "shadows": -6, "saturation": 82, "vignette_amount": -0.9},
          "visitors": {"temperature": -18, "tint": 6, "contrast": 12, "shadows": -8, "saturation": 78, "vignette_amount": -1.1},
          "war": {"temperature": 6, "contrast": 14, "shadows": -10, "saturation": 80, "vignette_amount": -1.0},
          "wave": {"temperature": -20, "contrast": 10, "saturation": 85, "vignette_amount": -0.9},
          "warm": {"temperature": 14, "contrast": 4, "saturation": 102, "shadows": 4, "vignette_amount": -0.4}}
CH_GRADE = {"01": "normal", "02": "blackout", "03": "blackout", "04": "visitors", "05": "war", "06": "wave", "07": "blackout", "08": "normal"}
WARM_CUES = {"L69", "L70", "L76", "L78"}
OVERLAYS = json.load(open(os.path.join(R, "animations-overlays", "overlays.json")))


def ticks(f):
    return f * TPS // FPS


def line_cue(c):
    li = int(c.split(":")[0][1:])
    return NL["lines"][li]["chapter"]


def main():
    seq = fc(None, raw=["inspect", "sequence"])
    # ---- clear the old v005 edit from this copy ----
    clear = [c["clip"] for t in seq["video"] for c in t["items"]] + \
            [c["clip"] for t in seq["audio"] if t["name"] in ("Narration", "Location sound") for c in t["items"]]
    if clear:
        fc("timeline.delete", {"clips": clear})
    for m in seq.get("markers", []):
        fc("markers.delete", {"target": "program", "marker": m["id"]})
    for _ in range(3):  # remove caption tracks copied from v005
        try:
            fc("captions.deleteTrack", {"track": "C1"})
        except RuntimeError:
            break
    if len(seq["video"]) < 4:
        fc("sequence.addTracks", {"video": 4 - len(seq["video"]), "audio": 0})

    proj = fc(None, raw=["inspect", "project"])
    items = {c["name"]: c["item"] for c in proj["root"]["children"]}
    need = []
    for f in os.listdir(os.path.join(R, "assets", "motion-graphics")):
        need.append(os.path.join(R, "assets", "motion-graphics", f))
    for f in os.listdir(os.path.join(R, "assets", "overlays")):
        need.append(os.path.join(R, "assets", "overlays", f))
    need.append(os.path.join(R, "audio", "voiceover-processed.wav"))
    for f in pm.V.values():
        need.append(os.path.join(V5, "assets", "ai-video", f))
    for f in pm.I.values():
        need.append(os.path.normpath(os.path.join(V5, "assets", "ai-images", f)))
    # revision files share basenames with v005 files (gfx_*.mp4, overlays) -> key by full path
    path_items = {}
    imp = fc("file.import", {"paths": need})
    for pth, i in zip(need, imp["items"]):
        path_items[pth] = i

    total = PLAN["duration"]
    # ---- V1 background, A1 narration ----
    matte = fc("file.newColorMatte", {"color": "#0b1220", "seconds": total})["item"]
    fc("timeline.place", {"item": matte, "track": "V1", "seconds": 0, "insert": False, "duration": {"seconds": total}})
    fc("timeline.place", {"item": path_items[os.path.join(R, "audio", "voiceover-processed.wav")], "track": "A1", "seconds": 0,
                          "insert": False, "video": False})
    if not any(t["name"] == "Location sound" for t in fc(None, raw=["inspect", "sequence"])["audio"]):
        fc("sequence.addTracks", {"video": 0, "audio": 1})
        fc("timeline.setTrack", {"track": "A4", "name": "Location sound"})

    # ---- V2 shots ----
    k = 0
    report = []
    for s in PLAN["shots"]:
        a, b = s["start_f"], s["end_f"]
        dur = (b - a) / FPS
        p = s["piece"].split("@")[0].split(":")
        kind, key, opts = p[0], p[1], p[2:]
        flag = [o for o in opts if o == "rev"]
        src_in = next((float(o[3:]) for o in opts if o.startswith("in=")), 0.0)
        ch = line_cue(s["cue"])
        label = f"{s['cue']}"
        if kind == "ph":
            r = fc("graphics.newText", {"text": f"PLACEHOLDER  ·  MISSING FOOTAGE\n{SB['placeholders'][key]}", "position": [260, 470],
                                         "box": [1400, 220], "size": 40, "seconds": dur, "track": 1, "time": ticks(a)})
            fc("graphics.set", {"clip": r["clip"], "layer": 0, "props": {"font": "Inter", "font_style": "Bold", "size": 40,
                                                                         "align": "center", "fill_color": "#f2b544"}})
            fc("clip.rename", {"clip": r["clip"], "name": f"PH {label} {key}"})
            report.append((s["start"], dur, f"PLACEHOLDER {key}"))
            continue
        if kind == "g":
            r = fc("timeline.place", {"item": path_items[os.path.join(R, "assets", "motion-graphics", f"{key}.mp4")], "track": "V2",
                                      "time": ticks(a), "insert": False, "audio": False, "duration": {"frame": b - a},
                                      "sourceIn": {"seconds": src_in}})
            fc("clip.rename", {"clip": r["clips"][0], "name": f"GFX {label} {key}"})
            continue
        grade = "warm" if s["cue"].split(":")[0] in WARM_CUES else CH_GRADE[ch]
        if kind == "v":
            name = os.path.join(V5, "assets", "ai-video", pm.V[key])
            avail = 7.93 - src_in
            speed = 100.0 if dur <= avail else max(70.0, 100.0 * (avail - 0.05) / dur)
            gain = None if flag else clip_gain(key)
            r = fc("timeline.place", {"item": path_items[name], "track": "V2", "time": ticks(a), "insert": False,
                                      "audio": gain is not None, "audioTrack": "A4",
                                      "duration": {"frame": min(b - a, int(avail * FPS))}, "sourceIn": {"seconds": src_in}})
            cid = r["clips"][0]
            aid = r["clips"][1] if gain is not None and len(r["clips"]) > 1 else None
            if speed != 100 or flag:
                fc("clip.speedDuration", {"clips": [cid] + ([aid] if aid else []), "speed": round(speed, 2),
                                          "reverse": bool(flag), "ripple": False, "maintainPitch": True})
            c = clip_info(cid)
            end_f = round(c["end"] * FPS / TPS)
            if end_f > b:
                fc("timeline.trim", {"clip": cid, "edge": "out", "mode": "regular", "deltaFrames": b - end_f, "linked": True})
            fc("clip.rename", {"clip": cid, "name": f"VID {label} {key}{' rev' if flag else ''}"})
            if aid:
                fc("clip.rename", {"clip": aid, "name": f"SND {label} {key}"})
                fc("clip.audioGain", {"clips": [aid], "mode": "set", "db": gain})
            fc("clip.fillFrame", {"clips": [cid]})
            base = motion_scale(clip_info(cid))
            frame = next((o[6:] for o in opts if o.startswith("frame=")), None)
            if frame:
                z, dy = (float(x) for x in frame.split("/"))
                fc("effects.setParam", {"clip": cid, "effect": "motion", "param": "position", "value": [960, 540 + dy]})
                keyframes(cid, base * z, ticks(a) + ticks(1), ticks(b) - ticks(1), (100, 103, 0, 0))
            else:
                keyframes(cid, base, ticks(a) + ticks(1), ticks(b) - ticks(1), (100, 104, 0, 0))
        else:
            name = os.path.normpath(os.path.join(V5, "assets", "ai-images", pm.I[key]))
            r = fc("timeline.place", {"item": path_items[name], "track": "V2", "time": ticks(a), "insert": False, "duration": {"frame": b - a}})
            cid = r["clips"][0]
            fc("clip.rename", {"clip": cid, "name": f"IMG {label} {key}"})
            fc("clip.fillFrame", {"clips": [cid]})
            base = motion_scale(clip_info(cid))
            keyframes(cid, base, ticks(a) + ticks(1), ticks(b) - ticks(1), MOVES[k % len(MOVES)])
            k += 1
        fc("effects.apply", {"clips": [cid], "effect": "lumetri"})
        idx = [e["effect"] for e in clip_info(cid)["effects"]].index("lumetri")
        for pk, pv in GRADES[grade].items():
            fc("effects.setParam", {"clip": cid, "effect": idx, "param": pk, "value": pv})

    # ---- V3 overlays + end card, V4 badge, markers ----
    cue_t = {}
    for s in PLAN["shots"]:
        cue_t.setdefault(s["cue"].split(":")[0], s["start"])
    for o in OVERLAYS:
        t = cue_t[o["anchor"]] + (0.3 if o["name"].startswith("loc-") else 0.0)
        fc("timeline.place", {"item": path_items[os.path.join(R, "assets", "overlays", o["name"] + ".mov")], "track": "V3",
                              "time": ticks(round(t * FPS)), "insert": False, "audio": False})
    end_png = next(c["item"] for c in proj["root"]["children"] if c["name"] == "end_screen.png")
    vo_end = NL["duration"]
    fc("timeline.place", {"item": end_png, "track": "V3", "time": ticks(round((vo_end - 0.3) * FPS)), "insert": False,
                          "duration": {"frame": round((total - vo_end + 0.3) * FPS)}})
    s0, s1 = cue_t["L8"], cue_t["L71"]
    r = fc("graphics.newText", {"text": "FICTIONAL SCENARIO", "position": [1440, 90], "size": 26,
                                 "seconds": round(s1 - s0, 3), "track": 3, "time": ticks(round(s0 * FPS))})
    fc("graphics.set", {"clip": r["clip"], "layer": 0, "props": {"font": "Inter", "font_style": "Bold", "size": 26, "tracking": 120, "fill_color": "#f2b544"}})
    fc("clip.rename", {"clip": r["clip"], "name": "FICTIONAL SCENARIO badge"})
    for c in NL["chapters"]:
        fc("markers.addChapter", {"time": ticks(round(max(0, c["start"] - 0.5) * FPS)), "name": c["title"]})

    # ---- captions ----
    fc("captions.import", {"path": os.path.join(R, "captions", "v005-16x9.srt"), "name": "English", "language": "en"})
    fc("captions.setStyle", {"track": "C1", "font": "Inter", "fontStyle": "Bold", "size": 46, "color": "#ffffff", "background": False,
                             "align": "center", "anchor": "bottom", "margin": 0.07, "outline": 4, "outlineColor": "#000000"})

    # ---- chapter dips (first shot of each chapter 02-08) ----
    seq = fc(None, raw=["inspect", "sequence"])
    v2 = next(t for t in seq["video"] if t["name"] == "Video 2")["items"]
    for cue in ("L8", "L18", "L28", "L41", "L53", "L62", "L71"):
        c = next((x for x in v2 if x["name"].split()[1] == cue), None)
        if c:
            try:
                fc("sequence.applyVideoTransition", {"clip": c["clip"], "effect": "dip_to_black", "frames": 16, "edge": "in", "align": "center"})
            except RuntimeError as e:
                print("dip not applied at", cue, str(e)[:80])
    # fades on location sound
    seq = fc(None, raw=["inspect", "sequence"])
    for t in seq["audio"]:
        if t["name"] == "Location sound":
            for c in t["items"]:
                for e in ("in", "out"):
                    try:
                        fc("sequence.applyAudioTransition", {"clip": c["clip"], "effect": "constant_power", "frames": 8, "edge": e, "align": "center"})
                    except RuntimeError:
                        pass
    fc("file.save", {})
    print("assembled", len(PLAN["shots"]), "shots; placeholders:", [x[2] for x in report])


if __name__ == "__main__":
    main()
