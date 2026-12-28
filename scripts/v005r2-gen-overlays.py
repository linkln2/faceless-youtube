#!/usr/bin/env python3
"""Revision-2 transparent overlays: chapter titles, city titles, rumor tag. Renders from
revision-2-world-went-dark/animations-overlays (ProRes 4444 with alpha)."""
import importlib.util, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "videos", "v005-november-17-blackout", "revision-2-world-went-dark")
spec = importlib.util.spec_from_file_location("ov", os.path.join(ROOT, "scripts", "v005-gen-overlays.py"))
ov = importlib.util.module_from_spec(spec); spec.loader.exec_module(ov)
ov.PRJ = os.path.join(R, "animations-overlays"); ov.COMP = os.path.join(ov.PRJ, "compositions")


def rumor2(sid, dur):
    css, html, js, d = ov.rumor(sid, dur)
    for a, b in [("CYBERATTACK?", "THEY CAUSED IT?"), ("WAR?", "INVASION?"), ("SOLAR STORM?", "IT'S WAR?")]:
        html = html.replace(a, b)
    # new narration: the words land across the 6-7 s rumor line
    for a, b in [("},4.6);", "},1.6);"), ("},6.2);", "},3.0);"), ("},8.3);", "},4.4);"), ("},5.9);", "},2.9);"), ("},7.5);", "},4.3);"), ("},9.6);", "},5.7);")]:
        js = js.replace(a, b)
    return css, html, js, d


plan = json.load(open(os.path.join(R, "production", "plan.json")))["shots"]
rum = next(s for s in plan if s["cue"] == "L37")
rum_end = next(s for s in plan if s["cue"] == "L38")
ov.OVERLAYS = [
    ("loc-nyc", "L9", ov.loc("o1", "NEW YORK CITY", "UNITED STATES", "9:07 PM")),
    ("loc-london", "L12", ov.loc("o2", "LONDON", "UNITED KINGDOM", "2:07 AM")),
    ("loc-tokyo", "L13", ov.loc("o9", "TOKYO", "JAPAN", "11:07 AM (+1 DAY)")),
    ("loc-moscow", "L14", ov.loc("o11", "MOSCOW", "RUSSIA", "5:07 AM")),
    ("ch-02", "L8", ov.chapter("o3", 2, "THE LIGHTS GO OUT", None)),
    ("ch-03", "L18", ov.chapter("o4", 3, "NO SIGNAL", None)),
    ("ch-04", "L28", ov.chapter("o5", 4, "THE VISITORS", None)),
    ("ch-05", "L41", ov.chapter("o6", 5, "THE WAR NO ONE WANTED", None)),
    ("ch-06", "L53", ov.chapter("o7", 6, "THE WAVE", None)),
    ("ch-07", "L62", ov.chapter("o8", 7, "THE FIRST 72 HOURS", None)),
    ("ch-08", "L71", ov.chapter("o10", 8, "WHAT IS REAL", None)),
    ("rumor", "L37", rumor2("o12", round(rum_end["start"] - rum["start"] + 7.9, 2))),
]
if __name__ == "__main__":
    os.makedirs(ov.COMP, exist_ok=True)
    ov.main()
