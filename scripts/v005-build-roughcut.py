#!/usr/bin/env python3
"""Lay out the v005 16:9 rough cut in the live FilmCraft app (via the bridge).

Assumes november-17-blackout.fcproj is open with sequence "v005 Documentary 16x9",
voiceover.wav already on A1 at 0, and the 18 pack graphics imported.

Tracks:  V1 dark matte background (whole film)
         V2 labelled PLACEHOLDER text per storyboard shot (replace with footage)
         V3 pack cards (title, chapter cards, disclaimer, fact-check, end screen)
         V4 "FICTIONAL SIMULATION" badge, chapters 02-09
         C1 captions from captions/v005-16x9.srt
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS = 254016000000  # ticks per second
FPS = 30
END_CARD = 8.0


def fc(cmd, params):
    out = subprocess.run([CLI, "exec", cmd, json.dumps(params)], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"{cmd} failed: {out.stderr or out.stdout}")
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return out.stdout


def items_by_name():
    p = json.loads(subprocess.run([CLI, "inspect", "project"], capture_output=True, text=True).stdout)
    return {c["name"]: c["item"] for c in p["root"]["children"]}


# storyboard shot index -> planned asset (see generation-list.md)
ASSET = {
    "01": ["v20", "i01", "i02", "GFX", "i05", "GFX"],
    "02": ["GFX", "v01", "v01", "i03 / i04", "v16", "GFX", "i05"],
    "03": ["v03", "GFX", "v04", "v05", "i06 / i07", "v06 / i08"],
    "04": ["GFX", "v07", "i09", "v08", "v09 / i10"],
    "05": ["GFX", "v10", "i11", "i12", "v11", "i13"],
    "06": ["v12", "i14", "i15 / i16", "v13", "GFX", "i17"],
    "07": ["i18", "v14", "GFX", "GFX", "i19", "v15"],
    "08": ["GFX", "i20", "i21", "GFX", "i22", "i23"],
    "09": ["GFX", "i24", "v17", "i25", "v18 / i26", "v19", "v02"],
    "10": ["GFX", "GFX", "NASA SDO (needs approval)", "i28 / i29", "GFX", "i27"],
    "11": ["GFX", "GFX", "SCREEN: FCC notice", "GFX", "SCREEN: UK campaign", "GFX"],
    "12": ["i32", "i30", "i31", "v02", "GFX"],
}


def clear_tracks():
    seq = json.loads(subprocess.run([CLI, "inspect", "sequence"], capture_output=True, text=True).stdout)
    ids = [i["clip"] for t in seq["video"] for i in t["items"]]
    if ids:
        fc("timeline.delete", {"clips": ids})
    for m in seq.get("markers", []):
        fc("markers.delete", {"target": "program", "marker": m["id"]})


def main():
    clear_tracks()
    nl = json.load(open(os.path.join(VID, "audio", "narration_lines.json")))
    sb = json.load(open(os.path.join(VID, "storyboard.json")))
    total_vo = nl["duration"]
    chs = nl["chapters"]
    # real chapter windows tile the narration
    win = {}
    for i, c in enumerate(chs):
        s = 0.0 if i == 0 else c["start"] - 0.5
        e = chs[i + 1]["start"] - 0.5 if i + 1 < len(chs) else total_vo
        win[c["id"]] = (s, e)
    film_end = total_vo + END_CARD
    it = items_by_name()

    # V1 background matte for the whole film
    matte = it.get("Color Matte") or fc("file.newColorMatte", {"color": "#0b1220", "seconds": film_end})["item"]
    fc("timeline.place", {"item": matte, "track": "V1", "seconds": 0, "insert": False,
                          "duration": {"seconds": film_end}})

    # V2 placeholders, each snapped to the narration line its storyboard 'vo' cue names
    n = 0
    for ch in sb["chapters"]:
        rs, re_ = win[ch["id"]]
        chl = [l for l in nl["lines"] if l["chapter"] == ch["id"]]
        starts = []
        for si, shot in enumerate(ch["shots"]):
            q = shot["vo"].split("...")[0].strip()
            ln = next(l for l in chl if q in l["text"])
            t = rs if si == 0 else ln["start"] - 0.25
            if starts and t <= starts[-1] + 1.0:  # two shots on one line: give the later one a beat
                t = starts[-1] + max(1.5, (ln["end"] - starts[-1]) / 2)
            starts.append(t)
        for si, shot in enumerate(ch["shots"]):
            f0 = round(starts[si] * FPS)
            f1 = round((starts[si + 1] if si + 1 < len(starts) else re_) * FPS)
            dur = (f1 - f0) / FPS
            code = ASSET[ch["id"]][si]
            label = f"PLACEHOLDER  ·  {code}  ·  {shot['type'].upper()}\n{shot['visual']}"
            r = fc("graphics.newText", {"text": label, "position": [260, 640], "box": [1400, 260],
                                         "size": 34, "seconds": dur, "track": 1,
                                         "time": f0 * TPS // FPS})
            fc("graphics.set", {"clip": r["clip"], "layer": 0,
                                "props": {"font": "Inter", "font_style": "Regular", "size": 34,
                                          "align": "center", "fill_color": "#8aa0b8"}})
            fc("clip.rename", {"clip": r["clip"], "name": f"PH {ch['id']}.{si+1:02d} {code}"})
            n += 1

    # V3 cards
    v3 = []  # placed (start_frame, end_frame), kept non-overlapping

    def card(name, t, d):
        f0, f1 = round(t * FPS), round((t + d) * FPS)
        for a, b in v3:
            if f0 < b and f1 > a:  # overlap: start after the earlier card
                f0 = b
        if f1 - f0 < FPS:
            print("skip card", name); return
        v3.append((f0, f1))
        fc("timeline.place", {"item": it[name], "track": "V3", "time": f0 * TPS // FPS, "insert": False,
                              "duration": {"frame": f1 - f0}})

    L = nl["lines"]
    def line_start(prefix):
        return next(l["start"] for l in L if l["text"].startswith(prefix))

    # static pack card retired (replaced by animated graphics): card("title_primary.png", 0.0, 6.0)
    sim_line = line_start("To answer it, we're going to run a simulation.")
    # static pack card retired (replaced by animated graphics): card("fiction_disclaimer.png", sim_line - 0.2, 5.0)
    # static chapter cards retired (animated chapter titles are overlays)
    # static pack card retired (replaced by animated graphics): card("factcheck_rumor.png", line_start("The theory points to a Simpsons episode"), 6.0)
    # static pack card retired (replaced by animated graphics): card("factcheck_eas.png", line_start("The date comes from somewhere else."), 7.0)
    # static pack card retired (replaced by animated graphics): card("72_hours.png", line_start("The answer is less dramatic"), 5.0)
    card("end_screen.png", total_vo - 0.5, END_CARD + 0.5)

    # V4 simulation badge: from chapter 02 to the start of chapter 10
    s0, s1 = win["02"][0], win["10"][0]
    r = fc("graphics.newText", {"text": "FICTIONAL SIMULATION", "position": [1440, 90], "size": 26,
                                 "seconds": (round(s1 * FPS) - round(s0 * FPS)) / FPS, "track": 3,
                                 "time": round(s0 * FPS) * TPS // FPS})
    fc("graphics.set", {"clip": r["clip"], "layer": 0,
                        "props": {"font": "Inter", "font_style": "Bold", "size": 26, "tracking": 120,
                                  "fill_color": "#f2b544"}})
    fc("clip.rename", {"clip": r["clip"], "name": "SIMULATION badge"})

    # chapter markers
    for c in chs:
        fc("markers.addChapter", {"time": round(win[c["id"]][0] * FPS) * TPS // FPS, "name": c["title"]})

    print(f"placed {n} placeholders, film length {film_end:.2f}s")


if __name__ == "__main__":
    main()
