#!/usr/bin/env python3
"""v011 'Housewife vs Club Girls' - voiceover version. Adds sequence "Short 9x16 VO" to the existing v011 project.

Tight narration-driven cut, no empty seconds: club girls -> housewife A -> B -> quick club/housewife swap -> cover card.
A1 Kokoro explainer narration (af_bella 1.0, the channel narrator), 4 lines at VO_AT.
A2 original phonk/funk club track (scripts/v011-synth-phonk.py), club section + final, ducked under the narrator.
A3 the housewife clips' ORIGINAL audio (user request), under the narration.
A4 SFX. V2 labels (CLUB GIRLS / AND THE HOUSEWIFE?), V3 phrase captions aligned to the narration.
Writes housewife-vs-club-girls.srt to the video folder (not next to the MP4, so players don't double the burned captions).
"""
import importlib.util, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("v010", os.path.join(ROOT, "scripts", "v010-build-short.py"))
v010 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v010)
fc, fr, t, place_for, text, FPS = v010.fc, v010.fr, v010.t, v010.place_for, v010.text, v010.FPS

D = os.path.join(ROOT, "videos", "v011-club-girls-vs-housewife")
PROJ = os.path.join(D, "v011-club-girls-vs-housewife.fcproj")
SEQ = "Short 9x16 VO"
TOTAL = 24.25  # tight: picture ends on the last narrated word + end hit
SRC = {"C": "Two_women_performing_robotic_dance", "A": "Create_an_8-second_photorealistic_vertical",
       "B": "Woman_dancing_in_living_room", "K": "Housewife vs Club Girls - cover"}
FILL = None
BOTH, GOTH, PINK = (230, 345, 520), (300, 185, 450), (300, 510, 450)
CLUB_CAP, CLUB_LAB, HOME_CAP, HOME_LAB, COVER_CAP = 1520, 1330, 1560, 1370, 1230
SHOTS = [  # (start, end, clip, source in, framing, caption y, label y) - cuts sit on narration phrase boundaries
    (0.0, 0.85, "C", 0.0, FILL, CLUB_CAP, CLUB_LAB),
    (0.85, 1.6, "C", 0.85, BOTH, CLUB_CAP, CLUB_LAB),
    (1.6, 2.3, "C", 1.6, GOTH, CLUB_CAP, CLUB_LAB),
    (2.3, 3.05, "C", 2.3, PINK, CLUB_CAP, CLUB_LAB),
    (3.05, 3.8, "C", 3.05, FILL, CLUB_CAP, CLUB_LAB),
    (3.8, 4.5, "C", 3.8, BOTH, CLUB_CAP, CLUB_LAB),
    (4.5, 5.1, "C", 4.5, PINK, CLUB_CAP, CLUB_LAB),
    (5.1, 6.0, "C", 5.1, FILL, CLUB_CAP, CLUB_LAB),
    (6.0, 6.6, "C", 6.0, (200, 345, 450, 240), CLUB_CAP, CLUB_LAB),
    (6.6, 7.2, "C", 6.6, GOTH, CLUB_CAP, CLUB_LAB),
    (7.2, 7.75, "C", 7.2, FILL, CLUB_CAP, CLUB_LAB),
    # housewife: only the active part of each take (both slow to a stop and their audio fades out after ~6.6 s)
    (7.75, 10.45, "A", 0.0, FILL, HOME_CAP, HOME_LAB),                 # take A: wide reveal
    (10.45, 12.6, "A", 2.85, (150, 360, 640, 175), HOME_CAP, HOME_LAB),  # take A: arms up / hands in hair, slow push
    (12.6, 14.2, "B", 5.05, (230, 360, 520, 150), HOME_CAP, HOME_LAB),   # take B: hair flip, close -> wide pull-out
    (14.2, 15.8, "A", 5.0, (150, 360, 450, 185), HOME_CAP, HOME_LAB),    # take A: hair down, smiling, push in
    (15.8, 18.4, "B", 0.1, (200, 360, 520, 215), HOME_CAP, HOME_LAB),    # take B: side-to-side bounce, medium
    (18.4, 20.0, "B", 2.88, (240, 360, 400), HOME_CAP, HOME_LAB),        # take B: face close-up on 'and that smile?'
    (20.0, 20.5, "C", 7.0, BOTH, CLUB_CAP, CLUB_LAB),                 # 'so who wins?' quick swap
    (20.5, 21.0, "B", 4.5, (230, 360, 520), HOME_CAP, HOME_LAB),
    (21.0, TOTAL, "K", 0.0, "COVER", COVER_CAP, COVER_CAP),           # cover reveal on 'club girls, or the housewife?'
]
PUNCH = {0, 4, 7, 10, 11}  # FILL shots that open with a 165 -> 150 % punch (as v009 dynamic / v010 story)
TRANSITIONS = {1: "zoom_blur", 3: "cross_zoom", 4: "flash", 5: "zoom_blur", 7: "flash", 9: "cross_zoom", 11: "dip",
               12: "zoom_blur", 13: "cross_zoom", 14: "flash", 15: "zoom_blur", 16: "cross_zoom", 17: "flash", 18: "flash", 19: "dip"}
VO_AT = [0.05, 3.8, 7.85, 13.68, 20.05]  # back to back; must match scripts/v011-synth-phonk.py (music ducking)
W, P, Y = "#ffffff", "#ff7eb6", "#ffd23f"
CAPS = [  # (start, end, text, colour, on_screen) - on_screen 0: a label shows these words
    (0.14, 0.82, "CLUB GIRLS", P, 0), (0.82, 2.26, "VERSUS A HOUSEWIFE.", W, 1),
    (2.26, 2.95, "WHO REALLY HAS", W, 1), (2.95, 3.8, "THE BETTER MOVES?", Y, 1),
    (3.84, 5.12, "THE CLUB GIRLS:", P, 1), (5.12, 6.04, "PERFECTLY SYNCED,", W, 1),
    (6.04, 6.6, "ROBOTIC,", W, 1), (6.6, 7.75, "EVERY BEAT ON POINT.", Y, 1),
    (7.89, 9.25, "AND THE HOUSEWIFE?", Y, 0), (9.25, 9.84, "NO NEON,", W, 1),
    (9.84, 11.35, "NO CHOREOGRAPHY.", W, 1), (11.35, 12.6, "JUST HER LIVING ROOM", W, 1),
    (12.6, 13.65, "AND PURE GOOD VIBES.", P, 1),
    (13.71, 14.89, "SHE'S NOT PERFORMING", W, 1), (14.89, 15.63, "FOR ANYONE.", W, 1),
    (15.63, 16.49, "JUST DANCING", W, 1), (16.49, 17.7, "LIKE NOBODY'S WATCHING.", P, 1),
    (18.08, 19.05, "AND THAT SMILE?", W, 1), (19.05, 20.0, "UNBEATABLE.", Y, 0),
    (20.14, 21.0, "SO WHO WINS?", Y, 1), (21.05, 21.7, "CLUB GIRLS,", P, 1),
    (21.7, 22.95, "OR THE HOUSEWIFE?", Y, 1), (22.95, 24.25, "TELL US IN THE COMMENTS!", W, 1),
]
LABELS = [(0.1, 2.26, "CLUB GIRLS", P, 96), (7.85, 9.25, "AND THE HOUSEWIFE?", Y, 84), (19.05, 20.0, "UNBEATABLE!", Y, 96)]
HOME_AUDIO = [  # (start, end, clip, source in, gain dB) - housewife ORIGINAL audio as one continuous bed under the narrator
    (7.75, 14.05, "A", 0.1, -13.0), (14.05, 20.0, "B", 0.1, -13.0)]  # (not cut with the picture: no jumps in her music)


def pieces(st, en, which):  # split at shot cuts -> (start, end, y)
    out = []
    for s0, s1, _k, _s, _f, cy, ly in SHOTS:
        a, b = max(st, s0), min(en, s1)
        if fr(b) - fr(a) >= 2:
            out.append((a, b, cy if which == "cap" else ly))
    return out


def main():
    files = sorted(os.listdir(D))
    clips = {k: os.path.join(D, next(f for f in files if f.startswith(v) and f.endswith((".mp4", ".png")))) for k, v in SRC.items()}
    vo = [os.path.join(D, "audio", f"vo_N{i}.wav") for i in range(1, 6)]
    mus, sfx = os.path.join(D, "audio", "music-phonk.wav"), os.path.join(D, "audio", "sfx-v2.wav")
    fc("file.open", {"path": PROJ}, ok=True)
    fc("file.newSequence", {"name": SEQ, "width": 1080, "height": 1920, "fps": 30, "sampleRate": 48000,
                            "video": 3, "audio": 4, "mix": "Stereo"})
    paths = list(clips.values()) + vo + [mus, sfx]
    items = dict(zip(paths, fc("file.import", {"paths": paths})["items"]))

    v1 = []
    for i, (st, en, k, sin, frm, _cy, _ly) in enumerate(SHOTS):
        p = {"item": items[clips[k]], "track": "V1", "time": t(st), "insert": False, "audio": False,
             "duration": {"frame": fr(en) - fr(st)}}
        if k != "K":
            p["sourceIn"] = {"seconds": sin}
        vid = fc("timeline.place", p)["clips"][0]
        fc("clip.rename", {"clip": vid, "name": f"Shot {i + 1} {k}"})
        fc("clip.fillFrame", {"clips": [vid]})
        if frm == "COVER":
            for tt, s in ((st, 135.0), (st + 0.22, 115.0), (en - 1 / FPS, 121.0)):  # punch-in reveal, then slow push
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
    for i, eff in TRANSITIONS.items():
        name, prm = ("dip_to_color", {"params": {"color": [1.0, 1.0, 1.0, 1.0]}}) if eff == "dip" else (eff, {})
        done = any(fc("sequence.applyVideoTransition", {"clip": v1[i], "effect": name, "frames": 4, "edge": "in", "align": al, **prm},
                      ok=True) is not None for al in ("center", "start", "end"))
        print("transition into shot", i + 1, eff, "ok" if done else "skipped")

    for path, at in zip(vo, VO_AT):  # A1 narrator
        fc("timeline.place", {"item": items[path], "track": "A1", "seconds": at, "insert": False, "video": False})
    for n, tr, db in ((mus, "A2", -2.0), (sfx, "A4", -6.0)):
        c = fc("timeline.place", {"item": items[n], "track": tr, "seconds": 0, "insert": False, "video": False,
                                  "duration": {"frame": fr(TOTAL)}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
    home = []
    for st, en, k, sin, db in HOME_AUDIO:  # A3 housewife original audio
        c = fc("timeline.place", {"item": items[clips[k]], "track": "A3", "time": t(st), "insert": False, "video": False,
                                  "sourceIn": {"seconds": sin}, "duration": {"frame": fr(en) - fr(st)}})["clips"][0]
        fc("clip.audioGain", {"clips": [c], "mode": "set", "db": db})
        home.append(c)
    for c in home[1:]:
        fc("sequence.applyAudioTransition", {"clip": c, "effect": "constant_power", "frames": 12, "edge": "in", "align": "center"}, ok=True)
    fc("sequence.applyAudioTransition", {"clip": home[-1], "effect": "constant_power", "frames": 6, "edge": "out", "align": "end"}, ok=True)
    for tr, name in (("A1", "Narration"), ("A2", "Club music"), ("A3", "Housewife original audio"), ("A4", "SFX")):
        fc("timeline.setTrack", {"track": tr, "name": name})

    for st, en, txt, col, size in LABELS:
        for j, (a, b, y) in enumerate(pieces(st, en, "lab")):
            text(a, b, txt, col, y, size, 1, f"LABEL {txt}", v010.LABEL_POP if j == 0 else ())
    srt = []
    for i, (st, en, txt, col, show) in enumerate(CAPS):
        nxt = CAPS[i + 1][0] if i + 1 < len(CAPS) else TOTAL
        en2 = min(en + 0.12, nxt - 1 / FPS, TOTAL)
        if show:
            for j, (a, b, y) in enumerate(pieces(st, en2, "cap")):
                text(a, b, txt, col, y, v010.CAP_SIZE, 2, f"CAP {txt}", v010.CAP_POP if j == 0 else ())
        srt.append((st, en2, txt))

    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    with open(os.path.join(D, "housewife-vs-club-girls.srt"), "w") as f:
        f.write("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{x}\n" for i, (a, b, x) in enumerate(srt, 1)))

    fc("mixer.addInsert", {"strip": "Mix", "effect": "hard_limiter"})
    fc("mixer.setInsert", {"strip": "Mix", "slot": 0, "params": {"max": -6.5}})
    fc("file.save", {})
    print("built", SEQ, TOTAL, "s")


if __name__ == "__main__":
    main()
