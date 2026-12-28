#!/usr/bin/env python3
"""Finishing pass for the v005 documentary timeline (FilmCraft, nondestructive):
  1. Section colour grade (Lumetri) on every footage clip (VID/IMG; graphics untouched)
  2. Location titles + chapter titles (transparent ProRes overlays) on V3
  3. Restrained transitions: dip to black at chapter breaks, a few cross-dissolves in calm passages
Re-runnable: grades are set (not stacked), overlays on V3 are replaced, transitions are attempted once per cut.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS = 254016000000
FPS = 30

# Grades (Premiere-style Lumetri scales: saturation 100 = neutral, others centred on 0)
G_NORMAL = {"temperature": 8, "contrast": 6, "saturation": 104, "vibrance": 5, "vignette_amount": -0.4}
G_BLACKOUT = {"temperature": -14, "tint": 2, "contrast": 10, "shadows": -6, "saturation": 82, "vignette_amount": -0.9}
G_HOSPITAL = {"temperature": -8, "contrast": 6, "saturation": 90, "highlights": -6, "vignette_amount": -0.6}
G_INFRA = {"temperature": -5, "contrast": 4, "saturation": 88, "vignette_amount": -0.5}
G_WARM = {"temperature": 14, "contrast": 4, "saturation": 102, "shadows": 4, "vignette_amount": -0.4}
HOSPITAL = {"04.05", "08.02", "08.06"}
INFRA = {"04.04", "05.03", "10.04"}
WARM = {"09.07", "12.01", "12.03", "12.04"}


def grade_for(slot, name):
    ch = slot[:2]
    if slot in WARM:
        return "warm", G_WARM
    if ch == "01" or slot == "02.02":
        return "normal", G_NORMAL
    if slot in HOSPITAL:
        return "hospital", G_HOSPITAL
    if slot in INFRA:
        return "infra", G_INFRA
    return "blackout", G_BLACKOUT


OVERLAY_AT = {"loc-nyc": ("slot", "02.02", 0.4), "loc-london": ("slot", "02.04", 0.3), "loc-tokyo": ("slot", "02.05", 0.3), "rumor": ("slot", "07.04", 0.0),
              "ch-03": ("slot", "03.01", 0.2), "ch-04": ("slot", "04.01", 0.0), "ch-05": ("slot", "05.02", 0.2),
              "ch-06": ("slot", "06.01", 0.0), "ch-07": ("slot", "07.01", 0.0), "ch-12": ("slot", "12.01", 0.2)}
DIP_INTO = ["03.01", "04.01", "05.01", "06.01", "07.01", "08.01", "09.01", "10.01", "11.01", "12.01"]
DISSOLVE_INTO = ["07.02", "07.06", "09.07", "12.02", "12.03", "12.04"]


def fc(cmd, params=None, raw=None, ok_fail=False):
    out = subprocess.run([CLI] + (raw or ["exec", cmd, json.dumps(params)]), capture_output=True, text=True)
    if out.returncode != 0:
        if ok_fail:
            return {"error": (out.stderr or out.stdout).strip()[-200:]}
        raise SystemExit(f"{cmd} failed: {out.stderr or out.stdout}")
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def seq():
    return fc(None, raw=["inspect", "sequence"])


def main():
    report = {"graded": {}, "overlays": [], "transitions": []}
    s = seq()
    v2 = next(t for t in s["video"] if t["name"] == "Video 2")["items"]

    # 1. colour grade
    for c in v2:
        p = c["name"].split()
        if p[0] not in ("VID", "IMG"):
            continue
        label, g = grade_for(p[1], c["name"])
        effs = [e["effect"] for e in c["effects"]]
        if "lumetri" not in effs:
            fc("effects.apply", {"clips": [c["clip"]], "effect": "lumetri"})
            effs.append("lumetri")
        idx = effs.index("lumetri")
        for k, v in g.items():
            fc("effects.setParam", {"clip": c["clip"], "effect": idx, "param": k, "value": v})
        report["graded"][label] = report["graded"].get(label, 0) + 1

    # 2. overlays on V3 (replace earlier ones)
    proj = fc(None, raw=["inspect", "project"])
    items = {c["name"]: c["item"] for c in proj["root"]["children"]}
    odir = os.path.join(VID, "assets", "overlays")
    need = [os.path.join(odir, f"{n}.mov") for n in OVERLAY_AT if f"{n}.mov" not in items]
    if need:
        r = fc("file.import", {"paths": need})
        for pth, i in zip(need, r["items"]):
            items[os.path.basename(pth)] = i
    s = seq()
    v3 = next(t for t in s["video"] if t["name"] == "Video 3")["items"]
    old = [c["clip"] for c in v3 if c["name"].startswith(("loc-", "ch-", "rumor"))]
    if old:
        fc("timeline.delete", {"clips": old})
    starts = {}
    for c in next(t for t in s["video"] if t["name"] == "Video 2")["items"]:
        p = c["name"].split()
        if len(p) > 1:
            starts.setdefault(p[1], c["start"])
    for name, (_, slot, off) in OVERLAY_AT.items():
        t = round((starts[slot] / TPS + off) * FPS)
        r = fc("timeline.place", {"item": items[f"{name}.mov"], "track": "V3", "time": t * TPS // FPS,
                                  "insert": False, "audio": False}, ok_fail=True)
        report["overlays"].append({"overlay": name, "at": round(t / FPS, 2), "result": "ok" if "error" not in (r or {}) else r["error"]})

    # 3. transitions (first clip of a slot, on its incoming edge)
    s = seq()
    v2 = next(t for t in s["video"] if t["name"] == "Video 2")["items"]
    first = {}
    for c in v2:
        p = c["name"].split()
        first.setdefault(p[1], c)
    todo = [] if os.environ.get("SKIP_TRANSITIONS") else None
    only = set(filter(None, os.environ.get("TRANSITION_SLOTS", "").split(",")))
    for slot, eff, frames in ([] if todo is not None else [(x, "dip_to_black", 16) for x in DIP_INTO]) + ([] if todo is not None else [(x, "cross_dissolve", 14) for x in DISSOLVE_INTO]):
        c = first.get(slot)
        if not c or (only and slot not in only):
            continue
        t2 = next(t for t in seq()["video"] if t["name"] == "Video 2")
        if any(abs(x.get("time", x.get("start", 0)) - c["start"]) < TPS * 0.7 for x in t2.get("transitions", [])):
            report["transitions"].append({"into": slot, "effect": eff, "align": "already present"}); continue
        res = None
        for align in ("center", "start", "end"):
            r = fc("sequence.applyVideoTransition", {"clip": c["clip"], "effect": eff, "frames": frames, "edge": "in", "align": align}, ok_fail=True)
            if r is not None and "error" not in r:
                res = align; break
        report["transitions"].append({"into": slot, "effect": eff, "align": res or "not applied (no handles)"})
    fc("file.save", {})
    os.makedirs(os.path.join(VID, "production"), exist_ok=True)
    json.dump(report, open(os.path.join(VID, "production", "finish-report.json"), "w"), indent=1)
    print(json.dumps({"graded": report["graded"], "overlays_ok": sum(o["result"] == "ok" for o in report["overlays"]),
                      "transitions": [(t["into"], t["align"]) for t in report["transitions"]]}))


if __name__ == "__main__":
    main()
