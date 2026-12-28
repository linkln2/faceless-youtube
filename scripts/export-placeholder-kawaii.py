#!/usr/bin/env python3
"""Placeholder kawaii-pop track until a licensed one arrives: shared/music/tracks/int-kawaii-blackout-150bpm.wav

Original numpy synthesis (no samples, no copied melody), kawaii future bass x hyperpop, 150 BPM (beat 0.4 s,
bar 1.6 s), laid out for the v012 blackout structure but usable as any 150 BPM kawaii-pop bed:
  bars 1-3   (0.0-4.8)   DARK: distorted 808, four-on-the-floor, square stabs, Am - F - G
  bars 4-5   (4.8-8.0)   PASTEL: bells and plucked arps over Fmaj7 - G7, lighter kick
  bar 6      (8.0-9.6)   build: snare roll + rising chord, cut dead at 8.8 (the edit's blackout silence)
  bars 7-11  (9.6-17.6)  DROP at 9.6: pumping supersaw chords, 808, lead + bell melody, Fmaj7 G7 Em7 Am7
  bars 12-13 (17.6-20.8) outro: chords + bells, resolves to C, rings out
No noise sources except a quiet, short clap: hats are tonal ticks (the team found noise-based sounds harsh).

Run: ~/.venvs/shortkit/bin/python scripts/export-placeholder-kawaii.py
"""
import csv, os, sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import paths, synth as S  # noqa: E402
from shortkit.library import MUSIC_FIELDS  # noqa: E402

NAME = "int-kawaii-blackout-150bpm.wav"
SR = S.SR
BEAT = 0.4; BAR = 4 * BEAT; S16 = BEAT / 4
BARS = 13
END = BARS * BAR + 1.2
N = int(END * SR)
DROP, CUT = 6 * BAR, 5 * BAR + 2 * BEAT  # 9.6, 8.8
hz = S.hz
rng = np.random.default_rng(150)

AM, F, G, EM, C = [57, 60, 64], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62], [48, 52, 55, 60]
AM7 = [57, 60, 64, 67]


def saw(f, dur, n_max=60):
    t = np.arange(int(dur * SR)) / SR
    k = np.arange(1, max(2, min(n_max, int(16000 / f))) + 1)
    return (np.sin(2 * np.pi * f * np.outer(k, t)) / k[:, None]).sum(0) * 0.6


def supersaw(notes, dur, voices=5, detune=0.011, bright=30):
    out = np.zeros((int(dur * SR), 2))
    for m in notes:
        for v in range(voices):
            d = (v - (voices - 1) / 2) / ((voices - 1) / 2)
            x = saw(hz(m + 12) * (1 + detune * d), dur, bright)
            pan = 0.6 * d
            out[:, 0] += x * (1 - pan) / voices
            out[:, 1] += x * (1 + pan) / voices
    return out


def square(f, dur, d=.12, n=9):
    t = np.arange(int(dur * SR)) / SR
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n + 1, 2)) * S.env(len(t), .002, d)


def kick(level=1.0):
    n = int(.3 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(48 + 150 * np.exp(-t * 32)) / SR) * S.env(n, .0008, .14)
    return np.tanh(body * 2.2) * .75 * level


def clap():
    return S.noise(rng, .09, .001, .03, 6) * .35 + S.tone(220, .09, (1,), .001, .04) * .35


def tick(level=1.0):  # tonal hi-hat: short inharmonic high blip
    n = int(.03 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 7200 * t) + .6 * np.sin(2 * np.pi * 10100 * t)) * np.exp(-t / .006) * .12 * level


def b808(m, dur, drive=2.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = hz(m) * (1 + 1.5 * np.exp(-t * 45))
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * S.env(n, .002, dur * .7) * drive) * .55


def pluck(m, dur=.35):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * hz(m) * t) + .4 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t / .08) * .5


def render():
    drums, bass, music, chords = (np.zeros((N, 2)) for _ in range(4))
    side = np.ones(N)

    def pump(t, depth=.7, rel=.16):
        a = int(t * SR); n = min(int(.3 * SR), N - a)
        side[a:a + n] = np.minimum(side[a:a + n], 1 - depth * np.exp(-np.arange(n) / SR / rel))

    def add(buf, x, t, g=1.0, pan=0.0):
        if x.ndim == 2:
            i = int(round(t * SR)); j = min(N, i + len(x))
            if i < N:
                buf[i:j] += x[: j - i] * g
        else:
            S.add(buf, x, t, g, pan)

    # ---- DARK: bars 1-3
    for b, ch in enumerate((AM, F, G)):
        t0 = b * BAR
        for k in range(4):
            add(drums, kick(), t0 + k * BEAT); pump(t0 + k * BEAT, .5)
        for k in (1, 3):
            add(drums, clap(), t0 + k * BEAT, .8)
        for s in range(16):
            add(drums, tick(1.0 if s % 2 else .5), t0 + s * S16, 1.0, pan=.3 if s % 2 else -.3)
        for s, ln in ((0, .35), (3, .2), (6, .3), (10, .25), (14, .2)):
            add(bass, b808(ch[0] - 24, ln, 3.5), t0 + s * S16, 1.0)
        for s in (0, 3, 6, 8, 11, 14):
            for m in ch:
                add(music, square(hz(m + 12), .12, .07), t0 + s * S16, .06, pan=-.15)
    # ---- PASTEL: bars 4-5
    for b, ch in enumerate((F, G)):
        t0 = (3 + b) * BAR
        for k in range(4):
            add(drums, kick(.7), t0 + k * BEAT); pump(t0 + k * BEAT, .35)
        for k in (1, 3):
            add(drums, clap(), t0 + k * BEAT, .55)
        for s in range(0, 16, 2):
            add(drums, tick(.8), t0 + s * S16 + S16, 1.0, pan=.25)
        arp = [ch[0] + 24, ch[1] + 24, ch[2] + 24, ch[3] + 24, ch[2] + 24, ch[1] + 24]
        for s in range(16):
            add(music, pluck(arp[s % len(arp)]), t0 + s * S16, .18, pan=.2 * np.sin(s))
        for i, m in enumerate(ch):
            add(music, S.bell(hz(m + 24), 1.4, .5), t0 + i * .03, .05, pan=-.3 + .2 * i)
        add(bass, b808(ch[0] - 24, 1.5, 1.6), t0, .8)
    # ---- BUILD: bar 6 first half (8.0-8.8), cut dead at 8.8
    t0 = 5 * BAR
    for s in range(8):
        add(drums, clap(), t0 + s * S16, .3 + .07 * s)
        add(drums, kick(.6), t0 + s * S16 * 2 if s < 4 else t0 + s * S16, .0 if s % 2 else .8)
    rise = np.zeros((int(.8 * SR), 2))
    for m in F:
        x = saw(hz(m + 12), .8, 25) * np.linspace(.2, 1, int(.8 * SR)) ** 2
        rise[:, 0] += x; rise[:, 1] += x
    add(chords, rise, t0, .16)
    # ---- DROP: bars 7-11
    prog = (F, G, EM, AM7, F)
    mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 79, 84, 83, 81, 79, 76, 79]  # 8ths over 2 bars
    stab = [0, 3, 6, 8, 10, 12, 14]  # future-bass chord rhythm (16ths)
    for b, ch in enumerate(prog):
        t0 = DROP + b * BAR
        for k in range(4):
            add(drums, kick(1.1), t0 + k * BEAT); pump(t0 + k * BEAT, .8, .14)
        for k in (1, 3):
            add(drums, clap(), t0 + k * BEAT, .9)
        for s in range(16):
            add(drums, tick(1.2 if s % 2 else .6), t0 + s * S16, 1.0, pan=.35 if s % 2 else -.35)
        bar_chord = supersaw(ch, BAR + .3)
        gate = np.zeros(len(bar_chord))
        for s in stab:
            a = int(s * S16 * SR); n = int(1.6 * S16 * SR)
            gate[a:a + n] = np.maximum(gate[a:a + n], np.exp(-np.arange(min(n, len(gate) - a)) / SR / .12))
        add(chords, bar_chord * gate[:, None], t0, .5)
        add(bass, b808(ch[0] - 24, BAR * .9, 2.8), t0, 1.0)
        add(bass, b808(ch[0] - 24, .4, 2.8), t0 + 10 * S16, .8)
        for i in range(8):
            m = mel[(b % 2) * 8 + i]
            add(music, square(hz(m), .19, .15), t0 + i * 2 * S16, .1, pan=.1)
            add(music, S.bell(hz(m + 12), .4, .14), t0 + i * 2 * S16, .07, pan=-.2)
    # ---- OUTRO: bars 12-13
    for b, ch in enumerate((F, C)):
        t0 = (11 + b) * BAR
        if b == 0:
            for k in range(4):
                add(drums, kick(.6), t0 + k * BEAT); pump(t0 + k * BEAT, .4)
            add(drums, clap(), t0 + BEAT, .5); add(drums, clap(), t0 + 3 * BEAT, .5)
        sus = supersaw(ch, BAR * (1 if b == 0 else 1.7), 5, .009, 18)
        sus *= np.minimum(1, np.linspace(0, 8, len(sus)))[:, None] * np.exp(-np.arange(len(sus)) / SR / (1.2 if b else .9))[:, None]
        add(chords, sus, t0, .35)
        for i, m in enumerate(ch):
            add(music, S.bell(hz(m + 24), 1.6, .7), t0 + i * .05, .07, pan=-.3 + .2 * i)
        add(bass, b808(ch[0] - 24, BAR * .9, 1.8), t0, .8)

    mix = drums + (bass * .9 + chords + music) * side[:, None]
    a = int(CUT * SR); b = int(DROP * SR)  # the edit mutes this gap; keep the file silent there too
    mix[a:b] = 0
    mix[a - int(.004 * SR):a] *= np.linspace(1, 0, int(.004 * SR))[:, None]
    mix = np.tanh(mix * 1.4) / np.tanh(1.4)  # gentle glue / soft clip
    mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
    return mix / (np.abs(mix).max() + 1e-12) * 10 ** (-1.0 / 20)


def main():
    out = os.path.join(paths.MUSIC_TRACKS, NAME)
    sf.write(out, render(), SR, subtype="PCM_24")
    row = {"file": NAME, "title": "Kawaii Blackout Drop 150 (placeholder)", "artist": "internal",
           "source": "internal: scripts/export-placeholder-kawaii.py", "licence": "internal-generated (original numpy synthesis, no third-party samples; owned)",
           "platforms": "all", "monetization": "yes", "attribution": "", "style": "kawaii-pop", "bpm": "150",
           "downbeat_s": "0.0", "drop_s": f"{DROP:.1f}",
           "notes": "placeholder for v012; silent 8.8-9.6 (blackout); dark 0-4.8, pastel 4.8-8.0, drop 9.6-17.6, outro to 20.8"}
    with open(paths.MUSIC_CSV, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("file") and r["file"] != NAME]
    with open(paths.MUSIC_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=MUSIC_FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(rows + [row])
    print(f"wrote {paths.rel(out)} ({END:.1f} s); {len(rows)} other tracks.csv rows kept")


if __name__ == "__main__":
    main()
