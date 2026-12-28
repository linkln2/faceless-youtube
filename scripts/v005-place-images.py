#!/usr/bin/env python3
"""Swap v005 placeholders (V2 'PH xx.yy' text clips) for real images, with a slow
Ken Burns move. Re-runnable: slots already holding media are skipped.

Mapping is SLOT -> filename in assets/ai-images/ (copies of the user's 17.11.26 images).
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
IMG = os.path.join(VID, "assets", "ai-images")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS = 254016000000

SLOTS = {
    "01.01": "city-blackout.jpeg",
    "01.05": "Blackout.png",
    "02.02": "city-blackout.jpeg",
    "02.03": "Blackout.png",
    "02.07": "dark-streets.png",
    "03.01": "phones-no-power-no-signal.png",
    "03.04": "traffic-disruption.jpeg",
    "03.05": "life-no-electricity.jpeg",
    "03.06": "dark-streets.png",
    "04.01": "phones-no-power-no-signal.png",
    "04.04": "office-tower-airtraffic.png",
    "04.05": "hospital.png",
    "05.03": "office-tower-airtraffic.png",
    "05.06": "airport.png",
    "06.04": "supermarket.png",
    "07.01": "Blackout.png",
    "07.05": "no-electricity.png",
    "07.06": "life-no-electricity.jpeg",
    "08.02": "hospital.png",
    "08.05": "phones-no-power-no-signal.png",
    "09.02": "supermarket.png",
    "09.03": "gas-station.png",
    "10.04": "office-tower-airtraffic.png",
    "12.02": "no-electricity.png",
}

# Alternate moves so repeated images look different: (scale_from, scale_to, dx, dy) in % / px
MOVES = [(100, 110, 0, 0), (110, 100, 0, 0), (106, 106, -50, 0), (106, 106, 50, 0),
         (104, 112, 0, -20), (112, 104, 30, 0)]


def fc(cmd, params=None, raw=None):
    args = [CLI] + (raw if raw else ["exec", cmd, json.dumps(params)])
    out = subprocess.run(args, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"{cmd} failed: {out.stderr or out.stdout}")
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def main():
    proj = fc(None, raw=["inspect", "project"])
    items = {c["name"]: c["item"] for c in proj["root"]["children"]}
    need = sorted(set(SLOTS.values()) - set(items))
    if need:
        r = fc("file.import", {"paths": [os.path.join(IMG, n) for n in need]})
        for n, i in zip(need, r["items"]):
            items[n] = i

    seq = fc(None, raw=["inspect", "sequence"])
    v2 = next(t for t in seq["video"] if t["name"] == "Video 2")
    ph = {c["name"][3:8]: c for c in v2["items"] if c["name"].startswith("PH ")}
    done = 0
    for k, (slot, fname) in enumerate(sorted(SLOTS.items())):
        c = ph.get(slot)
        if not c:
            continue  # already replaced
        start, end = c["start"], c["end"]
        fc("timeline.delete", {"clips": [c["clip"]]})
        r = fc("timeline.place", {"item": items[fname], "track": "V2", "time": start, "insert": False,
                                  "duration": end - start})
        clip = r["clips"][0]
        fc("clip.rename", {"clip": clip, "name": f"IMG {slot} {fname}"})
        fc("clip.fillFrame", {"clips": [clip]})
        # read the fill scale FilmCraft chose, then animate around it
        s = fc(None, raw=["inspect", "sequence"])
        cl = next(i for t in s["video"] for i in t["items"] if i["clip"] == clip)
        mot = next(e for e in cl["effects"] if e["effect"] == "motion")["params"]
        base = float(mot["scale"]["value"].split("(")[1].rstrip(")"))
        s0, s1, dx, dy = MOVES[k % len(MOVES)]
        a, b = start + TPS // 30, end - TPS // 30
        for t, sc in ((a, s0), (b, s1)):
            fc("effects.setParam", {"clip": clip, "effect": "motion", "param": "scale",
                                    "value": round(base * sc / 100, 3), "time": t, "keyframe": True})
        if dx or dy:
            for t, sign in ((a, -1), (b, 1)):
                fc("effects.setParam", {"clip": clip, "effect": "motion", "param": "position",
                                        "value": [960 + sign * dx, 540 + sign * dy], "time": t, "keyframe": True})
        done += 1
    fc("file.save", {})
    print(f"placed {done} images")


if __name__ == "__main__":
    main()
