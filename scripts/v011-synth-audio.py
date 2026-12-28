#!/usr/bin/env python3
"""v011 'Housewife vs Club Girls' soundtrack + SFX. Original, numpy only, no samples, 48 kHz stereo.
120 BPM (cuts land on the 0.5 s beat grid), Am - F - C - G.
0-8 s     CLUB: full neon groove from the first frame (sub impact, four-on-the-floor, sidechained saw stabs, octave bass)
8-16 s    HOUSE: cozy half-time bounce (e-piano, rim, shaker, walking bass) - same key, so the switch is a mood change
16-19 s   FINAL: riser -> drop, club groove + housewife e-piano together under the comparison card, end hit 19.0, ring-out to 19.5
Writes videos/v011-club-girls-vs-housewife/audio/music-bed.wav and sfx.wav.
"""
import os, subprocess
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v011-club-girls-vs-housewife", "audio")
TOTAL = 19.5
HOUSE, FINAL, END_HIT = 8.0, 16.0, 19.0
BATTLE = FINAL  # no separate battle section in the sequential cut
CUTS = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.5, 10.5, 12.5, 14.0, 16.0]
POPS = [0.05, 8.05]       # label pops
N = int((TOTAL + 1.0) * SR)
rng = np.random.default_rng(23)
BPM = 120.0; beat = 60 / BPM
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(n, at, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(at, 1e-4)) * np.exp(-t / d)


def tone(f, dur, harm=(1, .4), at=.004, d=.2):
    t = np.arange(int(dur * SR)) / SR
    return sum(w * np.sin(2 * np.pi * f * (i + 1) * t) for i, w in enumerate(harm)) * env(len(t), at, d)


def saw(f, dur, at=.003, d=.15, n=8, det=0.0):
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n))
    if det:
        x = x + sum(np.sin(2 * np.pi * f * (1 + det) * k * t) / k for k in range(1, n))
    return x * env(len(t), at, d)


def epiano(f, dur, d=.5):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t)) + .25 * np.sin(4 * np.pi * f * t)) * env(len(t), .005, d)


def bell(f, dur=.5, d=.22):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3.5 * t)) * env(len(t), .001, d)


def noise(dur, at, d, smooth=1):
    n = int(dur * SR); x = rng.standard_normal(n)
    if smooth > 1:
        x = np.convolve(x, np.ones(smooth) / smooth, "same")
    return x * env(n, at, d)


def add(buf, x, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= len(buf) or i + len(x) <= 0 or g == 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * g * (1 - pan)
    buf[i:j, 1] += x[: j - i] * g * (1 + pan)


def kick(soft=False):
    n = int(.32 * SR)
    return np.sin(2 * np.pi * np.cumsum(46 + (90 if soft else 150) * np.exp(-np.arange(n) / SR * 35)) / SR) * env(n, .001, .1 if soft else .14)
clap = lambda: noise(.2, .001, .05, 5) * .8
snare = lambda: noise(.15, .001, .04, 3) * .6 + tone(190, .15, (1,), .001, .05) * .5
hat = lambda d=.012: np.diff(rng.standard_normal(int(.07 * SR) + 1)) * env(int(.07 * SR), .0005, d) * .5
crash = lambda: np.diff(rng.standard_normal(int(1.8 * SR) + 1)) * env(int(1.8 * SR), .002, .55) * .35
rim = lambda: tone(1700, .05, (1, .3), at=.0005, d=.012) + rng.standard_normal(int(.05 * SR)) * env(int(.05 * SR), .0005, .006) * .4
shaker = lambda: np.diff(rng.standard_normal(int(.06 * SR) + 1)) * env(int(.06 * SR), .01, .018) * .35


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; r = (t / t[-1]) ** 2
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 1500 * r) / SR) * .25
    return (np.diff(np.concatenate([[0], rng.standard_normal(n)])) * .5 + sweep) * r


chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]  # Am7 Fmaj7 Cmaj7 G7
roots = [45, 41, 48, 43]
hook = [81, 79, 76, 79, 81, 84, 83, 79]
club, house, pumped = (np.zeros((N, 2)) for _ in range(3))
side = np.ones(N)


def duck(t):
    a = int(t * SR); n = min(int(.25 * SR), N - a)
    side[a:a + n] = np.minimum(side[a:a + n], 1 - .7 * np.exp(-np.arange(n) / SR / .07))


k = 0
while k * beat < TOTAL:
    t = k * beat; bar = (k // 4) % 4; bib = k % 4; k += 1
    ch = chords[bar]
    sec = "club" if t < HOUSE else "house" if t < BATTLE else "club" if t < END_HIT else "end"
    if sec == "end":
        continue
    if sec == "club":  # ---- neon club groove
        add(club, kick(), t, .95); duck(t)
        if bib in (1, 3):
            add(club, clap(), t, .55)
        add(club, hat(.03), t + beat / 2, .55, pan=.25)
        for s in range(4):
            add(club, hat(), t + s * beat / 4, .18 if s % 2 else .1, pan=-.3)
        for s in range(2):  # rolling 8th saw bass, octave bounce
            add(pumped, saw(hz(roots[bar] + (12 if s else 0)), beat * .42, d=.09, n=7), t + s * beat / 2, .2)
        if bib in (0, 2):  # detuned saw chord stabs
            for m in ch:
                add(pumped, saw(hz(m + 12), .3, d=.12, n=6, det=.006), t + (0 if bib == 0 else beat * .75), .035, pan=-.15)
        add(pumped, bell(hz(hook[(bib * 2) % 8]), .35, .14), t, .05, pan=.3)
        add(pumped, bell(hz(hook[(bib * 2 + 1) % 8]), .35, .14), t + beat / 2, .04, pan=.3)
        if t >= FINAL and bib in (0, 2):  # final: the housewife e-piano rides on top
            for m in ch:
                add(house, epiano(hz(m), .8, .4), t + beat / 2, .045, pan=.2)
    else:  # ---- cozy half-time bounce
        if bib in (0, 2):
            add(house, kick(True), t, .6)
            for m in ch:
                add(house, epiano(hz(m), 1.2, .6), t + (0 if bib == 0 else beat / 2), .07, pan=-.15)
        if bib in (1, 3):
            add(house, rim(), t, .4, pan=.2)
        for s in range(2):
            add(house, shaker(), t + s * beat / 2, .5 if s else .3, pan=.35)
            add(house, tone(hz(roots[bar] + (0, 7, 12, 7)[(bib * 2 + s) % 4]), beat * .45, (1, .35, .1), d=.15), t + s * beat / 2, .26)
        add(house, bell(hz(hook[(bib * 2) % 8] + 12), .5, .2), t, .035, pan=.3)
    for c in (HOUSE, FINAL):  # snare roll into each section
        if c - beat - .01 <= t < c - .01:
            for s in range(4):
                add(club, snare(), t + s * beat / 4, .22 + .12 * s)
music = club + house + pumped * side[:, None]
# filter-sweep style dip into the housewife: quick low-passed fade of the club groove over the last half beat
a = int((HOUSE - .25) * SR); b = int(HOUSE * SR)
music[a:b] *= np.linspace(1, .35, b - a)[:, None]
add(music, riser(1.0), BATTLE - 1.0, .3)
for c in (0.0, FINAL):
    add(music, crash(), c, .5)
e = int(END_HIT * SR)
music[e:] *= np.exp(-(np.arange(N - e) / SR) / .2)[:, None]
for m in chords[0] + [roots[0]]:
    add(music, saw(hz(m + 12), 1.0, d=.35, n=6, det=.006), END_HIT, .05)
add(music, kick(), END_HIT, .9); add(music, crash(), END_HIT, .45)
music[: int(.005 * SR)] *= np.linspace(0, 1, int(.005 * SR))[:, None]
e = int(TOTAL * SR); music[e - int(.25 * SR):e] *= np.linspace(1, 0, int(.25 * SR))[:, None]; music[e:] = 0

sfx = np.zeros((N, 2))
for c in (0.0, HOUSE, FINAL, END_HIT):  # sub impacts on the section hits
    n = int(.7 * SR)
    add(sfx, np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-np.arange(n) / SR * 16)) / SR) * env(n, .001, .25), c, .9)
    add(sfx, noise(.15, .0005, .025, 3), c, .35)
for c in CUTS:  # whoosh across every cut
    n = int(.32 * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n)
    w = np.diff(np.concatenate([[0], w])); w /= np.abs(w).max()
    add(sfx, w * np.sin(np.linspace(0, np.pi, n)) ** 2, c - .18, .3 if c not in (HOUSE, FINAL) else .45,
        pan=rng.uniform(-.3, .3))
n = int(.45 * SR)  # 'rewind' zip into the housewife switch
add(sfx, np.sin(2 * np.pi * np.cumsum(1800 * np.linspace(1, .1, n) ** 2) / SR) * env(n, .01, .2), HOUSE - .4, .2)
for c in POPS:  # pop + sparkle on the labels
    add(sfx, tone(900, .12, (1, .3), at=.001, d=.03) + tone(1350, .12, (1,), at=.001, d=.025), c, .42)
    for i, m in enumerate((88, 91, 96)):
        add(sfx, bell(hz(m), .3, .1), c + .04 + i * .04, .12, pan=-.2 + .2 * i)


def write(name, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak / 20)
    tmp = os.path.join(OUT, name + ".f32")
    x.astype("<f4").tofile(tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                    "-t", str(TOTAL), "-c:a", "pcm_s24le", os.path.join(OUT, name + ".wav")], check=True)
    os.remove(tmp)


os.makedirs(OUT, exist_ok=True)
write("music-bed", music, -3.0)
write("sfx", sfx, -3.0)
print("music + sfx", TOTAL, "s")
