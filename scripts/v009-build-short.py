#!/usr/bin/env python3
"""Build the v009 Short "How to Tell If a Japanese Girl Is Single" (Asian Girls Style) in a new FilmCraft project.

V1 the four Flow clips at normal 1x speed (embedded audio muted: it speaks other wording), FILL or static/pushed close-ups.
A1 Kokoro narration (audio/vo_L*.wav), A2 original city-pop bed, A3 sparse SFX.
V2 key-phrase labels + brand signature, V3 word-synced caption chunks (graphics, placed below faces).
Writes japanese-girl-single-signs.srt (full narration) to the video folder, NOT next to the MP4 (avoids doubled captions).
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "videos", "v009-japanese-girls-if-she-is-single")
PROJ = os.path.join(D, "v009-japanese-girls-if-she-is-single.fcproj")
CLI = os.environ.get("FC_CLI") or os.path.join(ROOT, "scripts", "filmcraft-control.sh")
TPS, FPS = 254016000000, 30
TOTAL = 35.6
SRC = {"R": "Woman_drinking_cocktail_on_rooftop", "S": "Woman_waiting_at_subway_station",
       "B": "Woman_drinking_bubble_tea", "M": "Woman_greeting_person_at_restaurant"}
FILL = None
# framing: (scale, source x, source y[, end scale]) puts that source point at frame centre (clamped so the image covers)
SHOTS = [  # (start, end, clip, source in, framing)
    (0.0, 2.9, "R", 0.0, (150, 260, 330, 166)),   # hook: rooftop sip, slow push to her face
    (2.9, 3.55, "S", 2.4, FILL),                   # 'three clues' glimpses
    (3.55, 4.25, "B", 1.2, FILL),
    (4.25, 5.0, "M", 2.0, FILL),
    (5.0, 9.6, "S", 0.0, FILL),                    # clue 1: phone, glance, polite smile
    (9.6, 12.9, "S", 4.6, (168, 330, 760)),        # she turns and walks to the train
    (12.9, 16.0, "B", 0.2, FILL),                  # clue 2: Shibuya, eye contact
    (16.0, 19.5, "B", 3.3, (178, 330, 520)),       # wave, closer
    (19.5, 24.0, "M", 0.4, FILL),                  # clue 3: ramen, gestures to the seat
    (24.0, 25.8, "M", 4.9, (182, 440, 440)),       # 'wants to get closer'
    (25.8, 27.6, "R", 2.9, (170, 260, 360)),       # 'but here's the truth'
    (27.6, 28.15, "S", 1.0, FILL),                 # 'none of these' recap
    (28.15, 28.7, "B", 5.2, FILL),
    (28.7, 29.3, "M", 1.2, FILL),
    (29.3, 32.5, "R", 4.7, (150, 360, 640, 160)),  # 'ask respectfully'
    (32.5, 35.6, "B", 2.9, (172, 320, 440)),       # wave goodbye + brand
]
TRANSITIONS = {4: "flash", 6: "zoom_blur", 8: "flash", 10: "cross_zoom", 15: "flash"}
VO = [("vo_L1.wav", 0.15), ("vo_L2.wav", 5.4), ("vo_L3.wav", 13.5), ("vo_L4.wav", 19.7),
      ("vo_L5.wav", 26.2), ("vo_L6.wav", 29.75), ("vo_L7.wav", 32.6)]
W, P, Y = "#ffffff", "#ff7eb6", "#ffd23f"
LABEL_Y, CAP_Y = 980, 1250  # below every face, above the Shorts controls (checked on frames)
# ramen shots: keep text off the bowl (FILL: bowl at y 1050-1200 right; close-up: bowl from y 1235)
ZONES = {3: (880, 1400), 8: (880, 1400), 9: (870, 1130), 13: (880, 1400)}
CAPS = [  # (start, end, text, colour, on_screen) - on_screen False: a label shows these words, so SRT only
    (0.19, 0.95, "EVER WONDERED", W, 1), (0.95, 2.3, "IF A JAPANESE GIRL", W, 1), (2.3, 3.07, "IS SINGLE?", Y, 1),
    (3.07, 3.9, "HERE ARE THREE CLUES", W, 1), (3.9, 4.9, "WORTH KNOWING!", P, 1),
    (5.49, 6.0, "FIRST,", Y, 1), (6.0, 6.9, "DON'T MISTAKE", W, 1), (6.9, 7.89, "A FRIENDLY SMILE", P, 1),
    (7.89, 8.76, "FOR FLIRTING.", W, 1), (8.76, 9.7, "IN JAPAN,", W, 1), (9.7, 10.62, "POLITENESS", Y, 1),
    (10.62, 11.5, "DOESN'T AUTOMATICALLY", W, 1), (11.5, 12.75, "MEAN SHE'S INTERESTED.", W, 1),
    (13.63, 14.2, "SECOND,", Y, 1), (14.22, 15.0, "NOTICE WHETHER SHE", W, 1), (15.0, 15.84, "GENUINELY WANTS", P, 1),
    (15.84, 17.1, "TO KNOW YOU BETTER.", W, 1), (17.12, 17.86, "DOES SHE KEEP", W, 1),
    (17.86, 18.95, "THE CONVERSATION GOING?", W, 1),
    (19.78, 20.35, "THIRD,", Y, 1), (20.35, 21.1, "DOES SHE SUGGEST", W, 1), (21.1, 21.86, "MEETING UP,", W, 1),
    (21.88, 23.2, "JUST THE TWO OF YOU?", P, 0), (23.22, 24.17, "THAT COULD BE A SIGN", W, 1),
    (24.17, 25.5, "SHE WANTS TO GET CLOSER!", P, 1),
    (26.23, 27.62, "BUT HERE'S THE TRUTH:", Y, 1), (27.66, 28.23, "NONE OF THESE", W, 1),
    (28.23, 29.2, "PROVE SHE'S SINGLE.", P, 1),
    (29.79, 30.91, "THE BEST WAY TO KNOW?", W, 1), (30.93, 32.0, "ASK RESPECTFULLY!", Y, 0),
    (32.7, 33.6, "FOLLOW FOR MORE.", W, 1),
]
LABELS = [  # (start, end, text, colour, size)
    (0.1, 2.25, "IS SHE SINGLE?", Y, 92),
    (8.8, 12.85, os.environ.get("NEQ", "FRIENDLY ≠ FLIRTING"), P, 68),
    (15.9, 19.4, "GENUINE INTEREST", P, 74),
    (21.88, 25.7, "JUST THE TWO OF YOU?", P, 66),
    (30.93, 32.5, "ASK RESPECTFULLY", Y, 74),
    (33.6, 35.6, "ASIAN GIRLS STYLE", P, 64),
]
CAP_SIZE, CAP_MAX_W = 62, 960
DYN = os.environ.get("VARIANT") == "dynamic"  # dynamic cut: denser music/SFX, a transition and punch-in on every cut
SEQ = "Short 9x16 dynamic" if DYN else "Short 9x16"
MUSIC, SFX, MUSIC_DB, SFX_DB = (("music-bed-dynamic.wav", "sfx-dynamic.wav", -12.0, -8.0) if DYN else
                                ("music-bed.wav", "sfx.wav", -12.0, -9.0))
if DYN:
    TRANSITIONS = {1: "zoom_blur", 2: "flash", 3: "zoom_blur", 4: "flash", 5: "zoom_blur", 6: "zoom_blur", 7: "flash",
                   8: "flash", 9: "zoom_blur", 10: "cross_zoom", 11: "zoom_blur", 12: "flash", 13: "zoom_blur", 14: "flash",
                   15: "flash"}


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
    """Motion position putting source point (px, py) of a 720x1280 clip at frame centre, clamped to keep the frame covered."""
    k = scale / 100
    hx, hy = (720 * k - 1080) / 2, (1280 * k - 1920) / 2
    x = 540 - (px - 360) * k
    y = 960 - (py - 640) * k
    return [round(min(540 + hx, max(540 - hx, x)), 1), round(min(960 + hy, max(960 - hy, y)), 1)]


def size_for(txt, size):  # shrink long lines so they stay inside the title-safe width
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
    return g


LABEL_POP = ((0, 55), (0.1, 108), (0.18, 100))
CAP_POP = ((0, 88), (0.07, 104), (0.13, 100))  # restrained


def main():
    files = sorted(os.listdir(D))
    clips = {k: os.path.join(D, next(f for f in files if f.startswith(v) and f.endswith(".mp4"))) for k, v in SRC.items()}
    aud = [os.path.join(D, "audio", n) for n, _ in VO] + [os.path.join(D, "audio", n) for n in (MUSIC, SFX)]
    if not os.path.exists(PROJ):
        fc("file.newProject", {"name": "v009-japanese-girls-if-she-is-single"})
        fc("file.saveAs", {"path": PROJ})
    fc("file.newSequence", {"name": SEQ, "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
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
            s0, px, py, *s1 = frm
            keys = [(None, s0)] if not s1 else [(st, s0), (en - 1 / FPS, s1[0])]
            for tt, s in keys:
                kf = {"time": t(tt), "keyframe": True} if tt is not None else {}
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": s, **kf})
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "position", "value": place_for(s, px, py), **kf})
        if DYN and not (frm and len(frm) == 4):  # punch-in on the cut: 110 % -> 100 % over 0.2 s
            s = frm[0] if frm else 150
            for tt, sc in ((st, s * 1.1), (st + 0.2, s)):
                fc("effects.setParam", {"clip": vid, "effect": "motion", "param": "scale", "value": round(sc, 2),
                                        "time": t(tt), "keyframe": True})
        v1.append(vid)
    for i, eff in TRANSITIONS.items():
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": eff, "frames": 4 if DYN else 6, "edge": "in", "align": al},
                      ok=True) is not None for al in ("center", "start", "end"))
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    for n, st in VO:
        fc("timeline.place", {"item": items[os.path.join(D, "audio", n)], "track": "A1", "time": t(st), "insert": False, "video": False})
    for n, tr, db in ((MUSIC, "A2", MUSIC_DB), (SFX, "A3", SFX_DB)):
        c = fc("timeline.place", {"item": items[os.path.join(D, "audio", n)], "track": tr, "seconds": 0, "insert": False,
                                  "video": False, "duration": {"frame": fr(TOTAL)}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    for tr, name in (("A1", "Narration"), ("A2", "Music"), ("A3", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})

    def pieces(st, en, which):  # split [st, en) at shot cuts -> (start, end, y in that shot's zone)
        out = []
        for i, (s0, s1, *_) in enumerate(SHOTS):
            a, b = max(st, s0), min(en, s1)
            if fr(b) - fr(a) >= 2:
                out.append((a, b, ZONES.get(i, (LABEL_Y, CAP_Y))[which]))
        return out
    for st, en, txt, col, size in LABELS:
        for j, (a, b, y) in enumerate(pieces(st, en, 0)):
            text(a, b, txt, col, y, size, 1, f"LABEL {txt}", LABEL_POP if j == 0 else ())
    srt = []
    for i, (st, en, txt, col, show) in enumerate(CAPS):
        nxt = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL
        en2 = min(en + 0.15, nxt - 1 / FPS, TOTAL)
        if show:
            for j, (a, b, y) in enumerate(pieces(st, en2, 1)):
                text(a, b, txt, col, y, CAP_SIZE, 2, f"CAP {txt}", CAP_POP if j == 0 else ())
        srt.append((st, en2, txt))

    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(os.path.join(D, "japanese-girl-single-signs.srt"), "w") as f:
        f.write("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(srt, 1)))

    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})  # export loudness-normalises after the mix
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})
    print("built", TOTAL, "s")


if __name__ == "__main__":
    main()
