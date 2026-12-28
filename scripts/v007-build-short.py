#!/usr/bin/env python3
"""Build the v007 Short ("3 Things That Make Japanese Girls So Attractive") in a new FilmCraft project.

V1 the six numbered Flow clips with their ORIGINAL voiceover (A1), trimmed to the speech,
filled to 1080x1920 with punch-in / push / emphasis-zoom keyframes and zoom-blur / flash cuts.
V2/V3 hook title + numbered cards (pop-in), C1 small captions (approved script wording),
A2 original synthesized music bed, A3 SFX (whooshes, pops, dings).
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "videos", "v007-japanese-girls-attractive")
NV = os.path.join(D, "new-video")
PROJ = os.path.join(D, "v007-japanese-girls-attractive.fcproj")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS, FPS = 254016000000, 30

# prefix of numbered file, source in, duration, clip-audio gain dB, extra zoom (crop) factor
CLIPS = [
    ("0.", 0.0, 4.6, 0.0, 1.0),
    ("1.", 0.4, 6.4, 0.0, 1.0),
    ("1.1.", 0.2, 4.7, 0.0, 1.0),
    ("2.", 1.2, 6.7, 3.5, 1.0),   # quieter clip, levelled up
    ("3.", 0.3, 5.3, 1.0, 1.0),
    ("4.", 0.0, 7.5, 0.0, 1.3),   # 1.3x crops the '16' / '1x' marks in the top corners
]
CAPS = [  # per clip: (source start, source end, text) — wording from the approved script
    [],  # hook: the on-screen title already shows these exact words
    [(0.6, 2.97, "NUMBER ONE: THEIR FASHION"), (3.37, 4.6, "EVERY OUTFIT LOOKS LIKE"), (4.6, 5.45, "IT CAME STRAIGHT"),
     (5.45, 6.42, "OUT OF A MAGAZINE")],
    [(0.33, 0.87, "LAYERED,"), (1.27, 1.95, "ELEGANT,"), (1.95, 3.4, "AND PERFECTLY MATCHED"), (3.4, 4.48, "TO THEIR PERSONALITY")],
    [(1.56, 2.45, "NUMBER TWO:"), (2.5, 3.9, "THEIR FOOD REACTIONS"), (4.1, 6.45, "ONE BITE, EYES CLOSED,"), (6.6, 7.45, "HEAD TILT…")],
    [(0.62, 1.9, "…AND THAT PURE JOY"), (1.9, 3.0, "INSTANTLY MELTS"), (3.0, 3.9, "YOUR HEART")],
    [(0.0, 0.92, "AND LASTLY:"), (0.92, 3.06, "THEY'RE AMAZING LISTENERS"), (3.06, 5.0, "WHO ALWAYS CHEER YOU ON"),
     (5.4, 7.07, "FOLLOW FOR MORE!")],
]
TEXTS = [  # (start, dur, text, y, size, color, graphics track 1=V2 2=V3 3=V4)
    (0.1, 4.45, "3 THINGS THAT MAKE", 1170, 72, "#ffffff", 1),
    (0.35, 4.2, "JAPANESE GIRLS", 1265, 82, "#ff6fae", 2),
    (0.6, 3.95, "SO ATTRACTIVE", 1360, 72, "#ffd23f", 3),
    (4.8, 2.8, "#1 FASHION", 1180, 92, "#ffd23f", 1),
    (16.05, 2.8, "#2 FOOD REACTIONS", 1150, 80, "#ffd23f", 1),
    (27.75, 2.8, "#3 GREAT LISTENERS", 1200, 78, "#ffd23f", 1),
]
EMPHASIS = [10.1, 21.4, 25.5, 33.15]  # extra punch-in on 'magazine', 'head tilt', 'heart', 'follow'
TRANSITIONS = ((1, "flash"), (2, "zoom_blur"), (3, "flash"), (4, "zoom_blur"), (5, "flash"))
CAPTION_SIZE, CAPTION_OUTLINE = 52, 6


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
    files = sorted(os.listdir(NV))
    paths = [os.path.join(NV, next(f for f in files if f.startswith(c[0] + " "))) for c in CLIPS]
    if not os.path.exists(PROJ):
        fc("file.newProject", {"name": "v007-japanese-girls-attractive"})
        fc("file.saveAs", {"path": PROJ})
    fc("file.newSequence", {"name": "Short 9x16", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                            "video": 4, "audio": 3, "mix": "Stereo"})
    aud = [os.path.join(D, "audio", n) for n in ("music-bed.wav", "sfx.wav")]
    items = dict(zip(paths + aud, fc("file.import", {"paths": paths + aud})["items"]))

    start, v1, caps = 0.0, [], []
    for i, ((_, sin, dur, gain, crop), p) in enumerate(zip(CLIPS, paths)):
        r = fc("timeline.place", {"item": items[p], "track": "V1", "audioTrack": "A1", "time": t(start), "insert": False,
                                  "sourceIn": {"seconds": sin}, "duration": {"frame": round(dur * FPS)}})
        vid, aid = r["clips"][0], (r["clips"][1] if len(r["clips"]) > 1 else None)
        fc("clip.rename", {"clip": vid, "name": f"Shot {i + 1}"})
        fc("clip.fillFrame", {"clips": [vid]})
        base = scale_of(vid) * crop
        keys = [(start, 1.12), (start + 0.25, 1.0), (start + dur - 0.05, 1.07)]
        for e in EMPHASIS:  # quick emphasis punch inside this shot
            if start + 0.4 < e < start + dur - 0.4:
                s_at = 1.0 + 0.07 * (e - start) / dur
                keys += [(e - 0.04, s_at), (e + 0.08, s_at + 0.08), (e + 0.6, s_at + 0.06)]
        for tt, sc in sorted(keys):
            fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": round(base * sc, 3),
                                    "time": t(tt), "keyframe": True})
        if aid and gain:
            fc("clip.audioGain", {"clips": [aid], "mode": "set", "db": gain})
        caps += [(start + a - sin, start + b - sin, x) for a, b, x in CAPS[i]]
        v1.append(vid)
        start += dur
    total = start

    for i, eff in TRANSITIONS:
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": eff, "frames": 8, "edge": "in", "align": al},
                      ok=True) is not None for al in ("center", "start", "end"))
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    finish(total, items)


def finish(total, items, text_from=0):
    for st, dur, text, y, size, color, trk in TEXTS[text_from:]:
        g = fc("graphics.newText", {"text": text, "position": [540, y], "size": size, "seconds": dur,
                                    "track": trk, "time": t(st)})["clip"]
        fc("graphics.set", {"clip": g, "layer": 0, "props": {"font": "Inter", "font_style": "Black", "size": size, "align": "center",
                                                               "fill_color": color, "stroke": True, "stroke_width": 10,
                                                               "position": [540, y], "shadow": True}})
        fc("clip.rename", {"clip": g, "name": f"TXT {text}"})
        for tt, sc in ((st, 40), (st + 0.12, 112), (st + 0.22, 100)):
            fc("effects.setParam", {"clip": g, "effect": "motion", "param": "scale", "value": sc, "time": t(tt), "keyframe": True})

    caps, st0 = [], 0.0
    for (_, sin, dur, _g, _c), cl in zip(CLIPS, CAPS):
        caps += [(st0 + a - sin, st0 + b - sin, x) for a, b, x in cl]
        st0 += dur
    srt = os.path.join(D, "captions-short.srt")
    def ts(x):
        ms = int(round(max(0, x) * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(srt, "w") as f:
        for i, (a, b, txt) in enumerate(caps, 1):
            nxt = caps[i][0] if i < len(caps) else total
            f.write(f"{i}\n{ts(a)} --> {ts(min(b + 0.25, nxt - 0.03, total))}\n{txt}\n\n")
    fc("captions.import", {"path": srt, "name": "English", "language": "en"})
    fc("captions.setStyle", {"track": "C1", "font": "Inter", "fontStyle": "Black", "size": CAPTION_SIZE, "color": "#ffffff",
                             "background": False, "align": "center", "anchor": "bottom", "margin": 0.19,
                             "outline": CAPTION_OUTLINE, "outlineColor": "#000000"})

    for n, tr, db in (("music-bed.wav", "A2", -9.0), ("sfx.wav", "A3", -8.0)):
        c = fc("timeline.place", {"item": items[os.path.join(D, "audio", n)], "track": tr, "seconds": 0, "insert": False,
                                  "video": False, "duration": {"frame": round(total * FPS)}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    for tr, name in (("A1", "Voices"), ("A2", "Music"), ("A3", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})
    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})  # export loudness-normalises after the mix
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})
    print("built", round(total, 2), "s")


if __name__ == "__main__":
    main()
