"""Place the US / Japan flag overlays on a new top video track of the v003 project (headless FilmCraft).

The shortkit spec cannot place image overlays, so this runs after `shortkit-skeleton.py` and before export:
  python3 videos/v003-new/finish-flags.py
Skips itself if the project already has a FLAG clip. Flags are drawn by make-flags.py (graphics/).
"""
import json, os, subprocess

B = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(B, "v003-japanese-women-american-men.fcproj")
G = os.path.join(B, "graphics")
TPS = 254016000000
POP = [(0.0, 55), (0.1, 108), (0.18, 100)]  # house label pop

# (file, start s, seconds, x, y) — x, y = centre in the 1080x1920 frame
PLACE = [
    ("flag-us-large.png", 0.0, 3.15, 400, 830), ("flag-jp-large.png", 0.0, 3.15, 680, 830),      # start screen
    ("flag-us-small.png", 3.22, 2.58, 540, 1285),    # SOME AMERICAN GUYS
    ("flag-us-small.png", 12.51, 1.50, 540, 1285),   # ABOUT DATING AMERICANS
    ("flag-us-small.png", 21.61, 1.41, 540, 1285),   # BEING AMERICAN
    ("flag-us-small.png", 33.43, 1.69, 540, 1370),   # SO, AMERICAN GUYS… (one line)
    ("flag-us-large.png", 37.25, 2.48, 400, 830), ("flag-jp-large.png", 37.25, 2.48, 680, 830),  # end card
]


def fc(cmd, params, ok=False):
    r = subprocess.run(["filmcraft-cli", "--compact", "--project", P, "--save", "exec", cmd, json.dumps(params)],
                       capture_output=True, text=True)
    if r.returncode:
        if ok:
            return None
        raise SystemExit(f"{cmd} failed: {r.stderr or r.stdout}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def items():
    return {r["name"]: r["item"] for r in fc("project.items", {"recursive": True})["rows"]}


seq = fc("sequence.inspect", {})
if any("FLAG" in (it.get("name") or "") for t in seq["video"] for it in t.get("items", [])):
    raise SystemExit("flags already placed")
names = items()
need = sorted({f for f, *_ in PLACE} - set(names))
if need:
    fc("file.import", {"paths": [os.path.join(G, f) for f in need]})
    names = items()
fc("sequence.addTracks", {"video": 2, "audio": 0})  # two tracks: the US and Japan flags overlap in time
n = len(fc("sequence.inspect", {})["video"])
for f, st, dur, x, y in PLACE:
    top = f"V{n}" if "-jp-" in f else f"V{n - 1}"
    c = fc("timeline.place", {"item": names[f], "track": top, "seconds": st, "insert": False,
                              "duration": {"seconds": dur}, "audio": False})["clips"][0]
    fc("effects.setParam", {"clip": c, "effect": "motion", "param": "position", "value": [x, y]})
    for t, sc in POP:
        fc("effects.setParam", {"clip": c, "effect": "motion", "param": "scale", "value": sc,
                                "time": round((st + t) * TPS), "keyframe": True}, ok=True)
    fc("clip.rename", {"clip": c, "name": f"FLAG {f[:-4]} {st:.2f}"})
    print("placed", f, st, dur, top)
