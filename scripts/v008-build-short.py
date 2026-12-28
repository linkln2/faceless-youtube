#!/usr/bin/env python3
"""Build the v008 Short "Top 3 Gifts Japanese Girls Would Love!" (Asian Girls Style) in a new FilmCraft project.

V1 the four Flow clips (embedded audio muted: it speaks an older script), static close-up framings, no speed change.
A1 Kokoro narration lines (audio/vo_L*.wav), A2 original music bed, A3 SFX.
V2 section labels + brand signature, V3 word-synced caption chunks (graphics so each can avoid faces / gift contents
and key words can be pink / yellow). C1 holds the same captions for an SRT sidecar (not burned).
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "videos", "v008-japanese-girls-favorite-gifts")
NV = os.path.join(D, "new-video")
PROJ = os.path.join(D, "v008-japanese-girls-favorite-gifts.fcproj")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS, FPS = 254016000000, 30
TOTAL = 31.4
SRC = {"B": "0.", "A": "1.", "C": "2.", "D": "3."}  # A ruby, B sakura bob, C bunny box, D white snake
FILL = None  # use clip.fillFrame (scale 150, centred)
SHOTS = [  # (timeline start, end, clip, source in, framing (scale, x, y) or FILL)
    (0.0, 1.6, "A", 6.4, FILL),                # hook: ruby gift
    (1.6, 3.9, "B", 4.5, FILL),                # hook: sakura box + lucky cat
    (3.9, 5.2, "D", 5.0, (180, 440, 768)),     # hook: snake glimpse on 'totally unexpected'
    (5.2, 11.8, "A", 0.0, FILL),               # #1 ruby jewelry
    (11.8, 18.2, "B", 0.0, FILL),              # #2 sakura box (receives + opens)
    (18.2, 19.95, "D", 0.0, (240, 770, 1536)), # #3 comedic pause: tight on her face, box hidden
    (19.95, 24.3, "D", 1.75, FILL),            # reveal
    (24.3, 26.05, "C", 0.3, FILL),             # 'which one would you choose?'
    (26.05, 26.42, "A", 3.0, FILL),            # recap 1
    (26.42, 26.75, "B", 6.0, FILL),            # recap 2
    (26.75, 27.45, "D", 5.5, FILL),            # recap 3
    (27.45, 31.4, "C", 3.95, FILL),            # smile + wave, brand signature
]
TRANSITIONS = {1: ("flash", {}), 2: ("zoom_blur", {}), 3: ("flash", {}), 4: ("dip_to_color", {"color": [1.0, 0.72, 0.84, 1.0]}),
               7: ("cross_zoom", {}), 11: ("flash", {})}
VO = [("vo_L1.wav", 0.15, 0, None), ("vo_L2.wav", 5.3, 0, None), ("vo_L3.wav", 11.95, 0, None),
      ("vo_L4.wav", 18.4, 0.0, 0.95), ("vo_L4.wav", 19.95, 1.0, None), ("vo_L5.wav", 24.7, 0, None)]
W, P, Y = "#ffffff", "#ff7eb6", "#ffd23f"
# Free zones per shot (measured on frames): y for a label and for a caption, between/below face and gift
ZONES = [(650, 1640), (1100, 1580), (1400, 1580), (650, 1640), (1100, 1580), (1400, 1540), (1600, 1600),
         (740, 1640), (650, 1640), (1340, 1580), (1600, 1600), (740, 1640)]
CAPS = [  # (start, end, text, colour) — narration chunks; lines a label already shows are left out (no duplicates)
    (3.05, 3.85, "AND THE LAST ONE", W), (3.85, 5.1, "IS TOTALLY UNEXPECTED!", Y),
    (6.26, 7.15, "DELICATE JEWELRY!", P), (7.62, 8.6, "A RUBY NECKLACE", P),
    (8.6, 9.4, "AND MATCHING RING", W, 700), (9.4, 10.38, "CAN MAKE A GIFT", W, 700), (10.38, 11.45, "FEEL TRULY SPECIAL.", Y, 700),
    (13.07, 13.75, "A CUTE SAKURA", P), (13.75, 14.67, "GIFT BOX", W),
    (14.92, 16.19, "FILLED WITH LUCKY CHARMS", W), (16.19, 16.9, "AND THOUGHTFUL", W), (16.9, 17.85, "LITTLE SURPRISES!", P),
    (18.4, 19.4, "AND NUMBER THREE…", W), (21.15, 21.85, "OKAY…", W),
    (21.9, 22.6, "MAYBE ONLY IF", W), (22.6, 23.8, "SHE'S A REPTILE LOVER!", P),
    (27.55, 28.3, "TELL US BELOW", W), (28.3, 29.15, "AND FOLLOW", W),
]
LABELS = [  # (start, end, text, colour, size) — section captions from the brief
    (0.1, 2.95, "3 GIFTS SHE MIGHT LOVE", P, 66),
    (5.3, 9.0, "1. RUBY JEWELRY", P, 76),
    (11.95, 15.0, "2. SAKURA SURPRISE", P, 72),
    (19.95, 21.1, "3. A WHITE SNAKE?!", Y, 76),
    (24.6, 27.5, "WHICH ONE?  1 / 2 / 3", W, 66),
    (29.15, 31.4, "ASIAN GIRLS STYLE", P, 62),
]
CAP_SIZE = 62


def fc(cmd, p=None, raw=None, ok=False):
    o = subprocess.run([CLI] + (raw or ["exec", cmd, json.dumps(p)]), capture_output=True, text=True)
    if o.returncode:
        if ok:
            return None
        raise SystemExit(f"{cmd}: {o.stderr or o.stdout}")
    try:
        return json.loads(o.stdout)
    except json.JSONDecodeError:
        return None


def fr(sec):
    return round(sec * FPS)


def t(sec):
    return fr(sec) * TPS // FPS


def text(st, en, txt, color, y, size, track, name, pop=True):
    g = fc("graphics.newText", {"text": txt, "position": [540, y], "size": size, "seconds": (fr(en) - fr(st)) / FPS,
                                "track": track, "time": t(st)})["clip"]
    fc("graphics.set", {"clip": g, "layer": 0, "props": {"font": "Inter", "font_style": "Black", "size": size, "align": "center",
                                                           "fill_color": color, "stroke": True, "stroke_width": 9,
                                                           "position": [540, y], "shadow": True}})
    fc("clip.rename", {"clip": g, "name": name})
    if pop:
        for tt, sc in ((st, 60), (st + 0.1, 108), (st + 0.18, 100)):
            fc("effects.setParam", {"clip": g, "effect": "motion", "param": "scale", "value": sc, "time": t(tt), "keyframe": True})
    return g


def main():
    files = sorted(os.listdir(NV))
    clips = {k: os.path.join(NV, next(f for f in files if f.startswith(v + " "))) for k, v in SRC.items()}
    aud = [os.path.join(D, "audio", n) for n in ("vo_L1.wav", "vo_L2.wav", "vo_L3.wav", "vo_L4.wav", "vo_L5.wav", "music-bed.wav", "sfx.wav")]
    if not os.path.exists(PROJ):
        fc("file.newProject", {"name": "v008-japanese-girls-favorite-gifts"})
        fc("file.saveAs", {"path": PROJ})
    fc("file.newSequence", {"name": "Short 9x16", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                            "video": 3, "audio": 3, "mix": "Stereo"})
    paths = list(clips.values()) + aud
    items = dict(zip(paths, fc("file.import", {"paths": paths})["items"]))

    v1 = []
    for i, (st, en, k, sin, frm) in enumerate(SHOTS):
        r = fc("timeline.place", {"item": items[clips[k]], "track": "V1", "time": t(st), "insert": False, "audio": False,
                                  "sourceIn": {"seconds": sin}, "duration": {"frame": fr(en) - fr(st)}})
        vid = r["clips"][0]
        fc("clip.rename", {"clip": vid, "name": f"Shot {i + 1} {k}"})
        fc("clip.fillFrame", {"clips": [vid]})
        if frm:
            s, x, y = frm
            fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": s})
            fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "position", "value": [x, y]})
        v1.append(vid)
    for i, (eff, prm) in TRANSITIONS.items():
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": eff, "frames": 8, "edge": "in", "align": al,
                                                        **({"params": prm} if prm else {})}, ok=True) is not None
                   for al in ("center", "start", "end"))
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    for n, st, sin, dur in VO:
        p = {"item": items[os.path.join(D, "audio", n)], "track": "A1", "time": t(st), "insert": False, "video": False}
        if sin:
            p["sourceIn"] = {"seconds": sin}
        if dur:
            p["duration"] = {"frame": fr(dur)}
        fc("timeline.place", p)
    for n, tr, db in (("music-bed.wav", "A2", -11.0), ("sfx.wav", "A3", -8.0)):
        c = fc("timeline.place", {"item": items[os.path.join(D, "audio", n)], "track": tr, "seconds": 0, "insert": False,
                                  "video": False, "duration": {"frame": fr(TOTAL)}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    for tr, name in (("A1", "Narration"), ("A2", "Music"), ("A3", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})

    def pieces(st, en, which):  # split [st, en) at shot cuts -> (start, end, y)
        out = []
        for (s0, s1, *_), z in zip(SHOTS, ZONES):
            a, b = max(st, s0), min(en, s1)
            if fr(b) - fr(a) >= 2:
                out.append((a, b, z[which]))
        return out
    for st, en, txt, col, size in LABELS:
        for j, (a, b, y) in enumerate(pieces(st, en, 0)):
            text(a, b, txt, col, y, size, 1, f"LABEL {txt}", pop=j == 0)
    srt = []
    for i, (st, en, txt, col, *yo) in enumerate(CAPS):  # optional y override (ruby box drifts lower after 8.5 s)
        nxt = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL
        en2 = min(en + 0.2, nxt - 1 / FPS, TOTAL)
        for a, b, y in pieces(st, en2, 1):
            text(a, b, txt, col, yo[0] if yo else y, CAP_SIZE, 2, f"CAP {txt}", pop=False)
        srt.append((st, en2, txt))
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    srt = sorted(srt + [(a, b, x) for a, b, x, *_ in LABELS])
    path = os.path.join(D, "captions-short.srt")
    with open(path, "w") as f:
        f.write("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(srt, 1)))

    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})
    print("built", TOTAL, "s")


if __name__ == "__main__":
    main()
