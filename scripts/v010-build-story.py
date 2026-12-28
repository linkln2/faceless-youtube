#!/usr/bin/env python3
"""v010 story cut: sequence "Short 9x16 story" in the existing v010 project (the narrator-only "Short 9x16" stays as is).

Storyteller (Kokoro af_bella) sets up each scene, then the clip's own voice delivers it (voiceover-final.wav on A1,
built by v010-story-voice.py; the video clips themselves are placed without audio).
Cuts on phrase boundaries, close-ups (face / animal / bow), punch-in on wide cuts, varied short transitions.
Caption timing is aligned to measured speech segments of each voice piece.
"""
import importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("base", os.path.join(HERE, "v010-build-short.py"))
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
fc, fr, t, place_for, text = B.fc, B.fr, B.t, B.place_for, B.text
D, FPS = B.D, B.FPS
TOTAL = 43.6
W, P, Y = B.W, B.P, B.Y
LOWC, LOWS, TOP = 1560, 1500, 150
# framings: (scale, source x, source y[, end scale])
COVER_FACE = (240, 170, 780)  # tight on her face, below the headline
SNAKE_BOX, SNAKE_FACE_HANDS, SNAKE_FACE = (190, 520, 760), (170, 385, 470), (210, 200, 240)
OST_FACE, OST_BOW, OST_HEAD = (215, 260, 380), (190, 470, 560), (220, 460, 300)
CROC_FACE, PUSH = (180, 210, 330), (150, 360, 640, 163)
FILL = None
SHOTS = [  # (start, end, clip, source in, framing, text y)
    (0.0, 4.1, "V", 0.0, FILL, LOWC),            # cover voice: 'Three pets you should never gift a Korean girl, and trust me'
    (4.1, 5.0, "V", 4.1, COVER_FACE, LOWC),      # 'number three'
    (5.0, 6.8, "C", 0.2, FILL, TOP),             # 'is absolutely crazy!' teaser
    (6.8, 8.9, "S", 5.6, FILL, LOWS),            # story: 'It all started with a romantic café date...'
    (8.9, 11.6, "S", 0.0, SNAKE_BOX, LOWC),      # '...and a gift box that moved.'
    (11.6, 14.0, "S", 2.7, FILL, LOWS),          # snake voice: 'Number one, a white snake! Cute?'
    (14.0, 15.4, "S", 5.1, SNAKE_FACE, LOWS),    # 'Maybe. Romantic?'
    (15.4, 17.2, "S", 0.6, SNAKE_FACE_HANDS, LOWC),  # 'Absolutely not.' (hands up)
    (17.2, 19.4, "O", 0.5, OST_FACE, LOWS),      # story: 'Meanwhile, another boyfriend'
    (19.4, 21.0, "O", 2.7, OST_BOW, TOP),        # 'decided bigger was better.'
    (21.0, 22.0, "O", 4.3, OST_HEAD, TOP),       # 'Much bigger.'
    (22.0, 24.6, "O", 0.0, FILL, TOP),           # ostrich voice: 'Number two, an ostrich!'
    (24.6, 26.0, "O", 2.6, PUSH, TOP),           # "It's taller than her,"
    (26.0, 27.2, "O", 4.0, OST_FACE, LOWS),      # "won't go for a walk,"
    (27.2, 29.2, "O", 5.2, PUSH, TOP),           # "and definitely won't fit in her apartment!"
    (29.2, 32.2, "C", 4.0, PUSH, TOP),           # story: 'And the last guy? He went completely wild.'
    (32.2, 34.6, "C", 0.0, FILL, TOP),           # croc voice: 'And number three, a crocodile!'
    (34.6, 36.65, "C", 2.4, CROC_FACE, TOP),     # "Sure, it's a unique gift,"
    (36.65, 39.1, "C", 5.32, PUSH, TOP),         # 'but where exactly is she supposed to keep it?' (mumble cut hidden by the reframe)
    (39.1, 39.9, "S", 6.9, SNAKE_FACE, LOWS),    # story: 'So, which one is the worst gift?' recap
    (39.9, 40.7, "O", 6.0, OST_FACE, LOWS),
    (40.7, 41.5, "C", 7.0, CROC_FACE, TOP),
    (41.5, 43.6, "V", 0.5, FILL, LOWC),          # 'Tell us in the comments!' + brand
]
TRANSITIONS = {2: "zoom_blur", 3: "flash", 5: "cross_zoom", 8: "flash", 11: "zoom_blur", 15: "dip", 16: "flash",
               19: "zoom_blur", 20: "flash", 21: "flash", 22: "cross_zoom"}
PUNCH = {0, 2, 3, 5, 11, 16, 22}  # wide shots that open with a 110 % -> 100 % punch
CAPS = [  # (start, end, text, colour, on_screen)
    (0.3, 0.88, "THREE PETS", W, 1), (0.91, 1.44, "YOU SHOULD", W, 1), (1.47, 2.47, "NEVER GIFT", Y, 1),
    (2.51, 3.5, "A KOREAN GIRL!", P, 1), (3.54, 4.1, "AND TRUST ME,", W, 1), (4.1, 5.0, "NUMBER THREE", Y, 1),
    (5.0, 6.0, "IS ABSOLUTELY", W, 1), (6.0, 6.8, "CRAZY!", P, 1),
    (7.08, 8.45, "IT ALL STARTED WITH", W, 1), (8.45, 9.8, "A ROMANTIC CAFÉ DATE…", W, 1),
    (9.83, 10.65, "AND A GIFT BOX", W, 1), (10.65, 11.3, "THAT MOVED.", P, 1),
    (11.67, 12.3, "NUMBER ONE:", Y, 1), (12.5, 13.3, "A WHITE SNAKE!", W, 0),
    (13.76, 14.3, "CUTE?", P, 1), (14.5, 15.1, "MAYBE.", W, 1), (15.27, 15.95, "ROMANTIC?", P, 1),
    (16.15, 17.0, "ABSOLUTELY NOT.", Y, 1),
    (17.49, 18.3, "MEANWHILE,", W, 1), (18.34, 19.4, "ANOTHER BOYFRIEND", W, 1), (19.42, 20.05, "DECIDED BIGGER", W, 1),
    (20.05, 20.6, "WAS BETTER.", W, 1), (21.09, 21.8, "MUCH BIGGER.", Y, 1),
    (22.11, 22.95, "NUMBER TWO:", Y, 1), (23.29, 24.6, "AN OSTRICH!", W, 0), (24.82, 25.8, "IT'S TALLER THAN HER,", W, 1),
    (26.01, 27.1, "WON'T GO FOR A WALK,", W, 1), (27.28, 28.2, "AND DEFINITELY", W, 1),
    (28.25, 29.2, "WON'T FIT IN HER APARTMENT!", P, 1),
    (29.49, 30.4, "AND THE LAST GUY?", W, 1), (30.66, 31.1, "HE WENT", W, 1), (31.12, 32.0, "COMPLETELY WILD!", P, 1),
    (32.32, 33.4, "AND NUMBER THREE:", Y, 1), (33.52, 34.6, "A CROCODILE!", W, 0),
    (34.94, 36.4, "SURE, IT'S A UNIQUE GIFT,", W, 1), (36.91, 37.6, "BUT WHERE EXACTLY", W, 1),
    (37.6, 38.3, "IS SHE SUPPOSED", W, 1), (38.3, 39.0, "TO KEEP IT?", Y, 1),
    (39.39, 39.62, "SO,", W, 1), (39.62, 41.0, "WHICH ONE IS THE WORST GIFT?", W, 0),
    (41.44, 42.5, "TELL US IN THE COMMENTS!", W, 1),
]
LABELS = [
    (12.5, 13.65, "WHITE SNAKE!", P, 84),
    (23.29, 24.6, "AN OSTRICH?!", Y, 84),
    (33.52, 34.9, "A CROCODILE?!", Y, 84),
    (39.62, 41.4, "WHICH IS WORST?", P, 84),
    (42.6, 43.6, "ASIAN GIRLS STYLE", P, 64),
]


def pieces(st, en):
    out = []
    for s0, s1, *_, y in SHOTS:
        a, b = max(st, s0), min(en, s1)
        if fr(b) - fr(a) >= 2:
            out.append((a, b, y))
    return out


def main():
    files = sorted(os.listdir(D))
    clips = {k: os.path.join(D, next(f for f in files if f.startswith(v) and f.endswith(".mp4"))) for k, v in B.SRC.items()}
    aud = [os.path.join(D, "voiceover-final.wav")] + [os.path.join(D, "audio", n) for n in ("music-bed-story.wav", "sfx-story.wav")]
    fc("file.newSequence", {"name": "Short 9x16 story", "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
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
        if i in PUNCH and not frm:
            for tt, sc in ((st, 165), (st + 0.22, 150)):
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": sc, "time": t(tt), "keyframe": True})
        v1.append(vid)
    for i, eff in TRANSITIONS.items():
        name, prm = ("dip_to_color", {"params": {"color": [1.0, 1.0, 1.0, 1.0]}}) if eff == "dip" else (eff, {})
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": name, "frames": 6, "edge": "in", "align": al, **prm},
                      ok=True) is not None for al in ("center", "start", "end"))
        print("transition into shot", i + 1, name, "ok" if done else "skipped")

    for n, tr, db in ((aud[0], "A1", 0.0), (aud[1], "A2", -13.0), (aud[2], "A3", -9.0)):
        c = fc("timeline.place", {"item": items[n], "track": tr, "seconds": 0, "insert": False, "video": False,
                                  "duration": {"frame": fr(TOTAL)}})["clips"][0]
        if db:
            fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    for tr, name in (("A1", "Voices"), ("A2", "Music"), ("A3", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})

    for st, en, txt, col, size in LABELS:
        for j, (a, b, y) in enumerate(pieces(st, en)):
            text(a, b, txt, col, y, size, 1, f"LABEL {txt}", B.LABEL_POP if j == 0 else ())
    srt = []
    for i, (st, en, txt, col, show) in enumerate(CAPS):
        nxt = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL
        en2 = min(en + 0.15, nxt - 1 / FPS, TOTAL)
        if show:
            for j, (a, b, y) in enumerate(pieces(st, en2)):
                text(a, b, txt, col, y, B.CAP_SIZE, 2, f"CAP {txt}", B.CAP_POP if j == 0 else ())
        srt.append((st, en2, txt))

    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(os.path.join(D, "3-pets-never-gift-korean-girl.srt"), "w") as f:
        f.write("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(srt, 1)))

    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})
    print("built story cut", TOTAL, "s")


if __name__ == "__main__":
    main()
