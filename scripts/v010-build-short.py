#!/usr/bin/env python3
"""Build the v010 Short "3 Pets NEVER to Gift to a Korean Girl!" (Asian Girls Style) in a new FilmCraft project.

Same pipeline and caption style as v009. V1 the four Flow clips at 1x (embedded Veo speech muted on every clip),
A1 voiceover-final.wav (Kokoro af_bella 1.0, the v009 narrator), A2 original music bed, A3 SFX.
V2 key-phrase labels (each replaces the caption with the same words), V3 word-synced caption chunks.
Text sits in a per-shot zone that avoids faces and animals. Writes 3-pets-never-gift-korean-girl.srt to the video folder.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "videos", "v010-3-pets-to-not-gift")
PROJ = os.path.join(D, "v010-3-pets-to-not-gift.fcproj")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS, FPS = 254016000000, 30
TOTAL = 32.6
SRC = {"V": "Woman_reacting_to_unusual_pets", "S": "Woman_reacting_to_pet_snake",
       "O": "Woman_holding_ostrich_on_leash", "C": "Woman_crouching_beside_crocodile"}
FILL = None
LOW_COVER, LOW_SNAKE, TOP = 1560, 1500, 150  # text zones: cover hoodie, below the snake box, above heads (park scenes)
SHOTS = [  # (start, end, clip, source in, framing (scale, src x, src y[, end scale]) or FILL, text y)
    (0.0, 3.7, "V", 0.0, FILL, LOW_COVER),                # animated cover hook (headline is legible, no overlay needed)
    (3.7, 5.0, "C", 0.2, FILL, TOP),                      # tease: 'number three is absolutely crazy'
    (5.0, 9.3, "S", 0.0, FILL, LOW_SNAKE),                # #1 white snake: hands up
    (9.3, 10.6, "S", 4.2, FILL, LOW_SNAKE),
    (10.6, 13.1, "S", 1.3, (170, 385, 470), 1560),        # '...and finding THAT inside!' closer: her face + the snake
    (13.1, 17.0, "O", 0.1, FILL, TOP),                    # #2 ostrich: size difference
    (17.0, 18.6, "O", 4.0, (215, 260, 520), 1500),        # 'won't go for a walk' close on her
    (18.6, 20.6, "O", 5.6, (150, 360, 640, 162), TOP),    # 'won't fit in her apartment'
    (20.6, 23.4, "C", 1.3, FILL, TOP),                    # #3 crocodile
    (23.4, 25.2, "C", 4.1, (150, 360, 640, 162), TOP),    # slow push, face + croc stay in frame
    (25.2, 27.2, "C", 5.9, FILL, TOP),                    # 'eat your other presents'
    (27.2, 29.9, "V", 3.8, FILL, LOW_COVER),              # back to the cover: 'which one is the worst?'
    (29.9, 32.6, "S", 5.2, FILL, LOW_SNAKE),              # she laughs: comments CTA + brand
]
TRANSITIONS = {1: "zoom_blur", 2: "flash", 5: "cross_zoom", 8: "flash", 11: "zoom_blur", 12: "flash"}
W, P, Y = "#ffffff", "#ff7eb6", "#ffd23f"
CAPS = [  # (start, end, text, colour, on_screen) - on_screen 0: a label shows these words, SRT only
    (0.2, 1.38, "THREE PETS YOU SHOULD", W, 1), (1.38, 1.76, "NEVER", Y, 1), (1.76, 2.9, "GIVE A KOREAN GIRL!", W, 1),
    (2.9, 3.78, "AND NUMBER THREE", W, 1), (3.78, 4.95, "IS ABSOLUTELY CRAZY!", P, 1),
    (5.23, 6.15, "NUMBER ONE:", Y, 1), (6.2, 7.0, "A WHITE SNAKE!", W, 0),
    (7.38, 7.85, "CUTE?", P, 1), (7.85, 8.6, "MAYBE.", W, 1),
    (9.04, 9.84, "BUT IMAGINE", W, 1), (9.84, 11.42, "OPENING A ROMANTIC GIFT", W, 1), (11.42, 12.11, "AND FINDING", W, 1),
    (12.11, 13.0, "THAT INSIDE!", Y, 1),
    (13.44, 14.58, "NUMBER TWO:", Y, 1), (14.62, 15.6, "AN OSTRICH!", W, 0), (15.64, 16.75, "IT'S TALLER THAN HER,", W, 1),
    (16.77, 17.84, "WON'T GO FOR A WALK,", W, 1), (17.84, 18.75, "AND DEFINITELY", W, 1), (18.75, 19.27, "WON'T FIT", P, 1),
    (19.27, 20.2, "IN HER APARTMENT!", W, 1),
    (20.84, 21.86, "AND NUMBER THREE:", Y, 1), (21.9, 22.65, "A CROCODILE!", W, 0),
    (23.14, 24.04, "NOTHING SAYS", W, 1), (24.04, 24.77, "ROMANCE", P, 1), (24.77, 25.61, "QUITE LIKE A PRESENT", W, 1),
    (25.61, 26.26, "THAT COULD EAT", Y, 1), (26.26, 27.15, "YOUR OTHER PRESENTS!", W, 1),
    (27.64, 28.03, "SO,", W, 1), (28.07, 29.4, "WHICH ONE IS THE WORST GIFT?", W, 0),
    (30.13, 31.3, "TELL US IN THE COMMENTS!", W, 1),
]
LABELS = [  # (start, end, text, colour, size) - emphasised phrases from the brief
    (6.2, 7.3, "WHITE SNAKE!", P, 84),
    (14.62, 15.6, "AN OSTRICH?!", Y, 84),
    (21.9, 23.1, "A CROCODILE?!", Y, 84),
    (28.07, 29.9, "WHICH IS WORST?", P, 84),
    (31.35, 32.6, "ASIAN GIRLS STYLE", P, 64),
]
CAP_SIZE, CAP_MAX_W = 62, 960
LABEL_POP = ((0, 55), (0.1, 108), (0.18, 100))
CAP_POP = ((0, 88), (0.07, 104), (0.13, 100))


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


def place_for(scale, px, py):
    k = scale / 100
    hx, hy = (720 * k - 1080) / 2, (1280 * k - 1920) / 2
    x, y = 540 - (px - 360) * k, 960 - (py - 640) * k
    return [round(min(540 + hx, max(540 - hx, x)), 1), round(min(960 + hy, max(960 - hy, y)), 1)]


def size_for(txt, size):
    return min(size, int(CAP_MAX_W / (0.62 * len(txt))))


def text(st, en, txt, color, y, size, track, name, pop):
    size = size_for(txt, size)
    g = fc("graphics.newText", {"text": txt, "position": [540, y], "size": size, "seconds": (fr(en) - fr(st)) / FPS,
                                "track": track, "time": t(st)})["clip"]
    fc("graphics.set", {"clip": g, "layer": 0, "props": {"font": "Inter", "font_style": "Black", "size": size, "align": "center",
                                                           "fill_color": color, "stroke": True, "stroke_width": 9,
                                                           "position": [540, y], "shadow": True}})
    fc("clip.rename", {"clip": g, "name": name})
    for tt, sc in pop:
        fc("effects.setParam", {"clip": g, "effect": "motion", "param": "scale", "value": sc, "time": t(st + tt), "keyframe": True})


def pieces(st, en):  # split [st, en) at shot cuts -> (start, end, that shot's text y)
    out = []
    for s0, s1, *_, y in SHOTS:
        a, b = max(st, s0), min(en, s1)
        if fr(b) - fr(a) >= 2:
            out.append((a, b, y))
    return out


def main():
    files = sorted(os.listdir(D))
    clips = {k: os.path.join(D, next(f for f in files if f.startswith(v) and f.endswith(".mp4"))) for k, v in SRC.items()}
    aud = [os.path.join(D, "voiceover-final.wav")] + [os.path.join(D, "audio", n) for n in ("music-bed.wav", "sfx.wav")]
    if not os.path.exists(PROJ):
        fc("file.newProject", {"name": "v010-3-pets-to-not-gift"})
        fc("file.saveAs", {"path": PROJ})
    fc("file.newSequence", {"name": "Short 9x16", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                            "video": 3, "audio": 3, "mix": "Stereo"})
    paths = list(clips.values()) + aud
    items = dict(zip(paths, fc("file.import", {"paths": paths})["items"]))

    v1 = []
    for i, (st, en, k, sin, frm, _y) in enumerate(SHOTS):
        vid = fc("timeline.place", {"item": items[clips[k]], "track": "V1", "time": t(st), "insert": False, "audio": False,
                                    "sourceIn": {"seconds": sin}, "duration": {"frame": fr(en) - fr(st)}})["clips"][0]
        fc("clip.rename", {"clip": vid, "name": f"Shot {i + 1} {k}"})
        fc("clip.fillFrame", {"clips": [vid]})
        if frm:
            s0, px, py, *s1 = frm
            keys = [(None, s0)] if not s1 else [(st, s0), (en - 1 / FPS, s1[0])]
            for tt, s in keys:
                kf = {"time": t(tt), "keyframe": True} if tt is not None else {}
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": s, **kf})
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "position", "value": place_for(s, px, py), **kf})
        v1.append(vid)
    for i, eff in TRANSITIONS.items():
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": eff, "frames": 6, "edge": "in", "align": al},
                      ok=True) is not None for al in ("center", "start", "end"))
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    for n, tr, db in ((aud[0], "A1", 0.0), (aud[1], "A2", -12.0), (aud[2], "A3", -9.0)):
        c = fc("timeline.place", {"item": items[n], "track": tr, "seconds": 0, "insert": False, "video": False,
                                  "duration": {"frame": fr(TOTAL)}})["clips"][0]
        if db:
            fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    for tr, name in (("A1", "Narration"), ("A2", "Music"), ("A3", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})

    for st, en, txt, col, size in LABELS:
        for j, (a, b, y) in enumerate(pieces(st, en)):
            text(a, b, txt, col, y, size, 1, f"LABEL {txt}", LABEL_POP if j == 0 else ())
    srt = []
    for i, (st, en, txt, col, show) in enumerate(CAPS):
        nxt = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL
        en2 = min(en + 0.15, nxt - 1 / FPS, TOTAL)
        if show:
            for j, (a, b, y) in enumerate(pieces(st, en2)):
                text(a, b, txt, col, y, CAP_SIZE, 2, f"CAP {txt}", CAP_POP if j == 0 else ())
        srt.append((st, en2, txt))

    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(os.path.join(D, "3-pets-never-gift-korean-girl.srt"), "w") as f:
        f.write("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(srt, 1)))

    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})  # export loudness-normalises after the mix
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})
    print("built", TOTAL, "s")


if __name__ == "__main__":
    main()
