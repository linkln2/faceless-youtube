#!/usr/bin/env python3
"""Build the v006 Short ("3 Stress Relief Habits of Japanese Girls") in the open FilmCraft project.

V1 clips (trimmed, filled to 1080x1920, push-in / punch keyframes, flash/zoom transitions)
V2 title + habit cards (pop-in), C1 short punchy captions from the clips' own voices,
A1 clip voices (levelled), A2 music bed (ducked), A3 SFX.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "videos", "v006-japanese-stress-relief-pt2")
NV = os.path.join(D, "new-video")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS, FPS = 254016000000, 30

CLIPS = [  # file, source in, duration, clip-audio gain dB (None = mute)
    ("Woman_dancing 1.mp4", 0.0, 4.5, -17.0),                    # opener: keep its own music, turned down
    ("Woman_dancing 2.mp4", 0.3, 3.0, None),                     # added 2026-11-17
    ("Woman_dancing_in_modern_room_d756c001.mp4", 0.5, 2.0, None),
    ("Woman_dancing_in_bookstore_736a62d4.mp4", 0.0, 6.0, 1.2),
    ("Woman_smiling_in_cafe_e7d33a86.mp4", 0.2, 6.0, 3.2),
    ("Woman_shopping_in_Tokyo_mall_7919cece.mp4", 0.3, 5.7, 1.9),
    (None, 0.7, 7.0, 6.5),  # fried chicken (filename has a special character; resolved below)
]
VO = ("intro-vo.wav", 0.4, 3.0)  # file in audio/, start, gain dB
SHIFT = 2.0  # everything after the intro moved 2 s later than v1
_v1 = [
    (8.79, 9.42, "LOTS OF"), (9.42, 10.25, "JAPANESE GIRLS"), (10.25, 10.91, "SPEND HOURS"), (10.91, 11.9, "IN BOOKSTORES"),
    (13.66, 14.35, "NUMBER TWO"), (14.97, 15.54, "A COZY CAFÉ"), (15.54, 16.73, "IS THEIR FAVORITE"), (16.73, 17.6, "ESCAPE"),
    (18.37, 19.37, "YAY!"),
    (19.73, 20.05, "SOMETIMES"), (20.05, 21.24, "A LITTLE SHOPPING"), (21.24, 22.88, "A CUTE OUTFIT"),
    (22.88, 23.95, "AND TIME FOR YOURSELF"), (23.95, 25.1, "ARE ALL YOU NEED"),
    (25.43, 26.85, "FOR THEM"), (27.38, 28.13, "IT'S NOT"), (28.67, 30.27, "LONELINESS"), (31.01, 32.1, "IT'S SELF-CARE"),
]
CAPTIONS = [(0.42, 1.34, "EVER WONDERED"), (1.34, 2.58, "HOW JAPANESE GIRLS"), (2.58, 3.35, "DE-STRESS?"),
            (3.35, 4.13, "HERE ARE THREE HABITS"), (4.13, 5.2, "YOU DIDN'T KNOW ABOUT!")] + \
           [(a + SHIFT, b + SHIFT, x) for a, b, x in _v1]
TEXTS = [  # (start, dur, text, y, size, color)
    (0.15, 4.25, "3 STRESS RELIEF HABITS", 360, 70, "#ffffff"),
    (0.45, 3.95, "OF JAPANESE GIRLS", 450, 70, "#ffd23f"),
    (5.3, 4.1, "YOU DIDN'T KNOW", 400, 84, "#ffd23f"),
    (9.6, 2.6, "#1 BOOKSTORES", 400, 90, "#ffd23f"),
    (15.6, 2.6, "#2 CAFÉ ESCAPE", 400, 90, "#ffd23f"),
    (21.6, 2.6, "#3 TIME FOR YOURSELF", 400, 78, "#ffd23f"),
]
TRANSITIONS = ((1, "zoom_blur"), (2, "zoom_blur"), (3, "flash"), (4, "flash"), (5, "flash"), (6, "flash"))
CAPTION_SIZE, CAPTION_OUTLINE = 58, 6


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


def t(sec):
    return round(sec * FPS) * TPS // FPS


def clip(cid):
    s = fc(None, raw=["inspect", "sequence"])
    return next(i for tr in s["video"] + s["audio"] for i in tr["items"] if i["clip"] == cid)


def scale_of(cid):
    m = next(e for e in clip(cid)["effects"] if e["effect"] == "motion")["params"]
    return float(m["scale"]["value"].split("(")[1].rstrip(")"))


def main():
    chick = next(f for f in os.listdir(NV) if f.startswith("Woman_eating_fried_chicken"))
    CLIPS[-1] = (chick,) + CLIPS[-1][1:]
    seq = fc("file.newSequence", {"name": "Short v2 9x16", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                                  "video": 3, "audio": 4, "mix": "Stereo"})["sequence"]
    paths = [os.path.join(NV, c[0]) for c in CLIPS] + [os.path.join(D, "audio", n) for n in ("music-bed-v3.wav", "sfx-v3.wav", VO[0])]
    items = dict(zip(paths, fc("file.import", {"paths": paths})["items"]))

    start = 0.0
    v1 = []
    for i, (f, sin, dur, gain) in enumerate(CLIPS):
        r = fc("timeline.place", {"item": items[os.path.join(NV, f)], "track": "V1", "audioTrack": "A1", "time": t(start),
                                  "insert": False, "audio": gain is not None, "sourceIn": {"seconds": sin},
                                  "duration": {"frame": round(dur * FPS)}})
        vid = r["clips"][0]
        aid = r["clips"][1] if gain is not None and len(r["clips"]) > 1 else None
        fc("clip.rename", {"clip": vid, "name": f"Shot {i + 1}"})
        fc("clip.fillFrame", {"clips": [vid]})
        base = scale_of(vid)
        # quick punch-in at the cut, then a steady push for energy
        for tt, sc in ((start, 1.10), (start + 0.25, 1.0), (start + dur - 0.05, 1.08)):
            fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": round(base * sc, 3),
                                    "time": t(tt), "keyframe": True})
        if aid:
            fc("clip.audioGain", {"clips": [aid], "mode": "set", "db": gain})
        v1.append(vid)
        start += dur
    total = start

    # transitions: zoom-blur between the two dances, white flash into each habit
    for i, eff in TRANSITIONS:
        done = False
        for align in ("center", "start", "end"):
            if fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": eff, "frames": 8, "edge": "in", "align": align}, ok=True) is not None:
                done = True; break
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    # titles / habit cards with a pop
    for k, (st, dur, text, y, size, color) in enumerate(TEXTS):
        r = fc("graphics.newText", {"text": text, "position": [540, y], "size": size, "seconds": dur, "track": 1 + (k % 2), "time": t(st)})
        g = r["clip"]
        fc("graphics.set", {"clip": g, "layer": 0, "props": {"font": "Inter", "font_style": "Black", "size": size, "align": "center",
                                                               "fill_color": color, "stroke": True, "stroke_width": 10,
                                                               "position": [540, y], "shadow": True}})
        fc("clip.rename", {"clip": g, "name": f"TXT {text}"})
        for tt, sc in ((st, 40), (st + 0.12, 112), (st + 0.22, 100)):
            fc("effects.setParam", {"clip": g, "effect": "motion", "param": "scale", "value": sc, "time": t(tt), "keyframe": True})

    # captions
    srt = os.path.join(D, "captions-short-v2.srt")
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(srt, "w") as f:
        for i, (a, b, txt) in enumerate(CAPTIONS, 1):
            nxt = CAPTIONS[i][0] if i < len(CAPTIONS) else total
            f.write(f"{i}\n{ts(a)} --> {ts(min(b + 0.25, nxt - 0.03))}\n{txt}\n\n")
    fc("captions.import", {"path": srt, "name": "English", "language": "en"})
    fc("captions.setStyle", {"track": "C1", "font": "Inter", "fontStyle": "Black", "size": CAPTION_SIZE, "color": "#ffffff", "background": False,
                             "align": "center", "anchor": "bottom", "margin": 0.26, "outline": CAPTION_OUTLINE, "outlineColor": "#000000"})

    # music + sfx
    m = fc("timeline.place", {"item": items[os.path.join(D, "audio", "music-bed-v3.wav")], "track": "A2", "seconds": 0, "insert": False,
                              "video": False, "duration": {"frame": round(total * FPS)}})["clips"][0]
    s = fc("timeline.place", {"item": items[os.path.join(D, "audio", "sfx-v3.wav")], "track": "A3", "seconds": 0, "insert": False,
                              "video": False, "duration": {"frame": round(total * FPS)}})["clips"][0]
    fc("clip.audioGain", {"clips": [m], "mode": "set", "db": -6})
    fc("clip.audioGain", {"clips": [s], "mode": "set", "db": -6})
    fc("timeline.setTrack", {"track": "A1", "name": "Voices"})
    fc("timeline.setTrack", {"track": "A2", "name": "Music"})
    fc("timeline.setTrack", {"track": "A3", "name": "SFX"})
    fc("timeline.setTrack", {"track": "A4", "name": "Voiceover"})
    v = fc("timeline.place", {"item": items[os.path.join(D, "audio", VO[0])], "track": "A4", "time": t(VO[1]), "insert": False, "video": False})["clips"][0]
    fc("clip.audioGain", {"clips": [v], "mode": "set", "db": VO[2]})
    fc("file.save", {})
    print("built", round(total, 2), "s, sequence", seq)


if __name__ == "__main__":
    main()
