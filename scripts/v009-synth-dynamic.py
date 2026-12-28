#!/usr/bin/env python3
"""Dynamic version of the v009 audio: original upbeat 'Tokyo city-pop / dance' bed + denser SFX (numpy, no samples).
118 BPM four-on-the-floor, sidechain pump, Fmaj7-G7-Em7-Am7. Hook intro -> riser -> drop at the first clue,
snare fills into section cuts, tape-stop + breakdown on "but here's the truth", riser -> second drop on "ask respectfully".
Writes audio/music-bed-dynamic.wav and audio/sfx-dynamic.wav.
"""
import os, subprocess
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v009-japanese-girls-if-she-is-single", "audio")
TOTAL = 35.6
DROP1, STOP, DROP2, END_HIT = 5.0, 25.8, 29.3, 34.6
FILLS = [12.9, 19.5]                     # snare roll during the beat before these cuts
CUTS = [2.9, 3.55, 4.25, 5.0, 9.6, 12.9, 16.0, 19.5, 24.0, 25.8, 27.6, 28.15, 28.7, 29.3, 32.5]
LABEL_POPS = [8.8, 15.9, 21.88, 30.93, 33.6]
CLUE_POPS = [5.49, 13.63, 19.78]
N = int((TOTAL + 1.0) * SR)
rng = np.random.default_rng(11)
BPM = 118.0; beat = 60 / BPM
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = np.arange(N) / SR


def env(n, at, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(at, 1e-4)) * np.exp(-t / d)


def tone(f, dur, harm=(1, .4), at=.004, d=.2):
    t = np.arange(int(dur * SR)) / SR
    return sum(w * np.sin(2 * np.pi * f * (i + 1) * t) for i, w in enumerate(harm)) * env(len(t), at, d)


def saw(f, dur, at=.003, d=.15, n=8):
    t = np.arange(int(dur * SR)) / SR
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, n)) * env(len(t), at, d)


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


def kick():
    n = int(.32 * SR); return np.sin(2 * np.pi * np.cumsum(46 + 140 * np.exp(-np.arange(n) / SR * 35)) / SR) * env(n, .001, .13)
clap = lambda: noise(.2, .001, .05, 5) * .8
snare = lambda: noise(.15, .001, .04, 3) * .6 + tone(190, .15, (1,), .001, .05) * .5
hat = lambda d=.012: np.diff(rng.standard_normal(int(.07 * SR) + 1)) * env(int(.07 * SR), .0005, d) * .5
crash = lambda: np.diff(rng.standard_normal(int(1.8 * SR) + 1)) * env(int(1.8 * SR), .002, .55) * .35


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; r = (t / t[-1]) ** 2
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 1500 * r) / SR) * .25
    return (np.diff(np.concatenate([[0], rng.standard_normal(n)])) * .5 + sweep) * r


chords = [[53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62], [57, 60, 64, 67]]  # Fmaj7 G7 Em7 Am7
roots = [41, 43, 40, 45]
arp = [0, 2, 1, 3, 2, 1, 3, 2]
hook = [76, 79, 81, 79, 76, 74, 72, 74]  # pluck line, 8ths per bar
full, light, pumped = (np.zeros((N, 2)) for _ in range(3))
side = np.ones(N)
b0 = DROP1 - beat * np.ceil(DROP1 / beat)  # beat grid lands exactly on the first drop
k = 0
while b0 + k * beat < TOTAL + 1:
    t = b0 + k * beat; k += 1
    if t < 0:
        continue
    i = int(round((t - DROP1) / beat)); bar = (i // 4) % 4; bib = i % 4
    ch = chords[bar]
    intro = t < DROP1
    # ---- intro: plucked arp + half-time kick + hats (hook energy without the full drop)
    for s in range(2):
        tt = t + s * beat / 2
        n = ch[arp[(bib * 2 + s) % 8]] + 12
        add(light if intro else pumped, saw(hz(n), .25, d=.09, n=5), tt, .05, pan=-.2 if s else .2)
    if intro:
        if bib in (0, 2):
            add(light, kick(), t, .55)
        add(light, hat(), t + beat / 2, .35)
        continue
    # ---- full groove
    add(full, kick(), t, .9)
    side[int(t * SR): int(t * SR) + int(.25 * SR)] = np.minimum(side[int(t * SR): int(t * SR) + int(.25 * SR)],
                                                              1 - .65 * np.exp(-np.arange(min(int(.25 * SR), N - int(t * SR))) / SR / .07))
    if bib in (1, 3):
        add(full, clap(), t, .55)
    add(full, hat(.03), t + beat / 2, .55, pan=.25)  # open off-beat hat
    for s in range(4):
        add(full, hat(), t + s * beat / 4, .18 if s % 2 else .1, pan=-.3)
    if bib in (0, 2):  # e-piano stabs, pumped
        for m in ch:
            add(pumped, epiano(hz(m), .9, .35), t + (0 if bib == 0 else beat / 2), .06)
    for s in (0, .5):  # off-beat octave bass
        add(pumped, saw(hz(roots[bar] + (12 if s else 0)), beat * .45, d=.11, n=6), t + s * beat, .2)
    add(pumped, bell(hz(hook[(bib * 2) % 8] + 12), .4, .16), t, .05, pan=.3)
    add(pumped, bell(hz(hook[(bib * 2 + 1) % 8] + 12), .4, .16), t + beat / 2, .04, pan=.3)
    for c in FILLS:  # 16th snare roll in the last beat before the cut
        if c - beat - .01 <= t < c - .01:
            for s in range(4):
                add(full, snare(), t + s * beat / 4, .25 + .12 * s)
groove = full + pumped * side[:, None]
music = light * 1.7  # intro lifted for hook energy
# ---- tape stop at STOP, groove silent until DROP2
a, n_ts = int(STOP * SR), int(.45 * SR)
rate = np.linspace(1, 0, n_ts) ** 1.3
pos = a + np.cumsum(rate)
for ch_ in range(2):
    groove[a:a + n_ts, ch_] = np.interp(pos, np.arange(N), groove[:, ch_]) * np.linspace(1, .3, n_ts)
groove[a + n_ts:int(DROP2 * SR)] = 0
music += groove
# ---- breakdown pad + riser into DROP2, risers into DROP1
for i, m in enumerate(chords[0] + [chords[0][0] + 12]):
    add(music, epiano(hz(m), DROP2 - STOP, 1.2), STOP + .45, .045)
add(music, riser(1.5), DROP1 - 1.5, .35)
add(music, riser(1.5), DROP2 - 1.5, .35)
for c in (DROP1, DROP2):
    add(music, crash(), c, .5)
# ---- ending: final stab + crash, then ring out
music[int(END_HIT * SR):] *= np.exp(-(T[int(END_HIT * SR):] - END_HIT) / .25)[:, None]
for m in chords[3] + [roots[3]]:
    add(music, epiano(hz(m), 1.2, .5), END_HIT, .07)
add(music, crash(), END_HIT, .4)
music[: int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))[:, None]
e = int(TOTAL * SR); music[e - int(.3 * SR):e] *= np.linspace(1, 0, int(.3 * SR))[:, None]; music[e:] = 0

sfx = np.zeros((N, 2))
for c in (0.1, DROP1, DROP2):  # sub impact on the hook and both drops
    n = int(.7 * SR)
    add(sfx, np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-np.arange(n) / SR * 16)) / SR) * env(n, .001, .25), c, .9)
    add(sfx, noise(.15, .0005, .025, 3), c, .35)
for c in CUTS:  # whoosh across every cut
    n = int(.36 * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n)
    w = np.diff(np.concatenate([[0], w])); w /= np.abs(w).max()
    add(sfx, w * np.sin(np.linspace(0, np.pi, n)) ** 2, c - .2, .32, pan=rng.uniform(-.3, .3))
for c in CLUE_POPS + LABEL_POPS:  # pop + sparkle on clues and key phrases
    add(sfx, tone(900, .12, (1, .3), at=.001, d=.03) + tone(1350, .12, (1,), at=.001, d=.025), c, .42)
    for i, m in enumerate((88, 91, 96)):
        add(sfx, bell(hz(m), .3, .1), c + .04 + i * .04, .12, pan=-.2 + .2 * i)
n = int(.5 * SR)  # tape-stop 'wind-down' under the break
add(sfx, np.sin(2 * np.pi * np.cumsum(420 * np.linspace(1, .15, n)) / SR) * env(n, .005, .25), STOP, .25)
for i, m in enumerate((84, 88, 91, 96)):  # closing chime
    add(sfx, bell(hz(m), 1.6, .6), 33.5 + i * .09, .18, pan=-.3 + .2 * i)


def write(name, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak / 20)
    tmp = os.path.join(OUT, name + ".f32")
    x.astype("<f4").tofile(tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                    "-t", str(TOTAL), "-c:a", "pcm_s24le", os.path.join(OUT, name + ".wav")], check=True)
    os.remove(tmp)


write("music-bed-dynamic", music, -3.0)
write("sfx-dynamic", sfx, -3.0)
print("dynamic music + sfx", TOTAL, "s")
