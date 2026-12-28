#!/usr/bin/env python3
"""Build the v011 Short "Housewife vs Club Girls" in a new FilmCraft project.

The clips play one after another, club girls first (user request). All clip audio is muted, because it is generated
music that the brief says to replace.
  0-8 s    club girls (Two_women_performing_robotic_dance), continuous 1x source time, reframed every beat
  8-12.5   housewife take A (Create_an_8-second...) 0-4.5 s
  12.5-16  housewife take B (Woman_dancing_in_living_room) 4.5-8 s, matched-action cut on the hands-in-hair move
  16-19.5  provided cover (exact split composition + original headline), slow push
A1 original music bed (120 BPM, cuts on the beat), A2 SFX. V2 labels: CLUB GIRLS / HOUSEWIFE.
"""
import importlib.util, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("v010", os.path.join(ROOT, "scripts", "v010-build-short.py"))
v010 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v010)
fc, fr, t, place_for, text, TPS, FPS = v010.fc, v010.fr, v010.t, v010.place_for, v010.text, v010.TPS, v010.FPS

D = os.path.join(ROOT, "videos", "v011-club-girls-vs-housewife")
PROJ = os.path.join(D, "v011-club-girls-vs-housewife.fcproj")
TOTAL = 19.5
SRC = {"C": "Two_women_performing_robotic_dance", "A": "Create_an_8-second_photorealistic_vertical",
       "B": "Woman_dancing_in_living_room", "K": "Housewife vs Club Girls - cover"}
FILL = None
BOTH, GOTH, PINK = (230, 345, 520), (300, 185, 450), (300, 510, 450)  # club framings (scale, src x, src y)
SHOTS = [  # (start, end, clip, source in, framing (scale, src x, src y[, end scale]) or FILL)
    (0.0, 1.0, "C", 0.0, FILL),                    # wide, punch on the first frame
    (1.0, 2.0, "C", 1.0, BOTH),
    (2.0, 3.0, "C", 2.0, GOTH),                     # cyber-goth girl close
    (3.0, 4.0, "C", 3.0, PINK),                     # pastel-pink girl close
    (4.0, 5.0, "C", 4.0, FILL),
    (5.0, 6.0, "C", 5.0, BOTH),
    (6.0, 7.0, "C", 6.0, (200, 345, 450, 240)),     # push in on both faces
    (7.0, 8.0, "C", 6.9, FILL),
    (8.0, 9.5, "A", 0.0, FILL),                     # housewife reveal
    (9.5, 10.5, "A", 1.5, (220, 360, 560)),
    (10.5, 12.5, "A", 2.5, (150, 360, 640, 175)),   # arms up, slow push
    (12.5, 14.0, "B", 4.5, (230, 360, 520)),        # take B: hair-flip close
    (14.0, 16.0, "B", 6.0, FILL),
    (16.0, TOTAL, "K", 0.0, "COVER"),
]
PUNCH = {0, 4, 7, 8, 12}  # shots that open with a 165 -> 150 % punch (FILL shots only)
TRANSITIONS = {2: ("zoom_blur", {}), 4: ("flash", {}), 8: ("flash", {}), 11: ("zoom_blur", {}), 13: ("flash", {})}
LABELS = [(0.05, 2.0, "CLUB GIRLS", "#ff7eb6", 96, 1520), (8.05, 9.5, "HOUSEWIFE", "#ffd23f", 96, 1560)]


def main():
    files = sorted(os.listdir(D))
    clips = {k: os.path.join(D, next(f for f in files if f.startswith(v) and f.endswith((".mp4", ".png")))) for k, v in SRC.items()}
    aud = [os.path.join(D, "audio", n) for n in ("music-bed.wav", "sfx.wav")]
    if not os.path.exists(PROJ):
        fc("file.closeProject", {"force": False}, ok=True)
        fc("file.newProject", {"name": "v011-club-girls-vs-housewife"})
        fc("file.saveAs", {"path": PROJ})
    else:
        fc("file.open", {"path": PROJ})
    fc("file.newSequence", {"name": "Short 9x16", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                            "video": 3, "audio": 2, "mix": "Stereo"})
    paths = list(clips.values()) + aud
    items = dict(zip(paths, fc("file.import", {"paths": paths})["items"]))

    v1 = []
    for i, (st, en, k, sin, frm) in enumerate(SHOTS):
        p = {"item": items[clips[k]], "track": "V1", "time": t(st), "insert": False, "audio": False,
             "duration": {"frame": fr(en) - fr(st)}}
        if k != "K":
            p["sourceIn"] = {"seconds": sin}
        vid = fc("timeline.place", p)["clips"][0]
        fc("clip.rename", {"clip": vid, "name": f"Shot {i + 1} {k}"})
        fc("clip.fillFrame", {"clips": [vid]})
        if frm == "COVER":  # still: fill (1920/1672 = 114.8 %) -> slow push to 122 %
            for tt, s in ((st, 115.0), (en - 1 / FPS, 122.0)):
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": s, "time": t(tt), "keyframe": True})
        elif frm:
            s0, px, py, *s1 = frm
            keys = [(None, s0)] if not s1 else [(st, s0), (en - 1 / FPS, s1[0])]
            for tt, s in keys:
                kf = {"time": t(tt), "keyframe": True} if tt is not None else {}
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": s, **kf})
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "position", "value": place_for(s, px, py), **kf})
        elif i in PUNCH:
            for tt, s in ((st, 165), (st + 0.22, 150)):
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": s, "time": t(tt), "keyframe": True})
        v1.append(vid)
    for i, (eff, prm) in TRANSITIONS.items():
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": eff, "frames": 4, "edge": "in", "align": al, **prm},
                      ok=True) is not None for al in ("center", "start", "end"))
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    for n, tr, db in ((aud[0], "A1", -4.0), (aud[1], "A2", -6.0)):
        c = fc("timeline.place", {"item": items[n], "track": tr, "seconds": 0, "insert": False, "video": False,
                                  "duration": {"frame": fr(TOTAL)}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    for tr, name in (("A1", "Music"), ("A2", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})

    for st, en, txt, col, size, y in LABELS:
        text(st, en, txt, col, y, size, 1, f"LABEL {txt}", v010.LABEL_POP)

    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -9.5}})
    fc("file.save", {})
    print("built", TOTAL, "s")


if __name__ == "__main__":
    main()
