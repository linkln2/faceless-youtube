#!/usr/bin/env python3
"""Original light 'Tokyo city-pop' music bed + sparse SFX for v009 (numpy, no samples, 48 kHz stereo).
Fmaj7 - G7 - Em7 - Am7 (the classic J-pop 'royal road' turn), 100 BPM, electric-piano chords, soft groove, walking bass.
Usage: python v009-synth-audio.py <total_s> --impact t --swish t ... --pop t ... --chime t
"""
import os, subprocess, sys
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v009-japanese-girls-if-she-is-single", "audio")
a = sys.argv[1:]
def grab(flag):
    if flag not in a:
        return []
    i = a.index(flag); j = next((k for k in range(i + 1, len(a)) if a[k].startswith("--")), len(a))
    return [float(x) for x in a[i + 1:j]]
total = float(a[0])
impacts, swishes, pops, chimes = grab("--impact"), grab("--swish"), grab("--pop"), grab("--chime")
N = int((total + 1.0) * SR)
rng = np.random.default_rng(9)
BPM = 100.0; beat = 60 / BPM
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(n, at, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(at, 1e-4)) * np.exp(-t / d)


def epiano(f, dur, d=.9):  # soft FM electric piano
    t = np.arange(int(dur * SR)) / SR
    mod = 1.6 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t)
    return (np.sin(2 * np.pi * f * t + mod) + .25 * np.sin(4 * np.pi * f * t)) * env(len(t), .006, d) * (1 + .15 * np.sin(2 * np.pi * 4.5 * t))


def bell(f, dur=.5, d=.22):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3.5 * t)) * env(len(t), .001, d)


def tone(f, dur, harm=(1, .4), at=.004, d=.2):
    t = np.arange(int(dur * SR)) / SR
    return sum(w * np.sin(2 * np.pi * f * (i + 1) * t) for i, w in enumerate(harm)) * env(len(t), at, d)


def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * g * (1 - pan)
    buf[i:j, 1] += x[: j - i] * g * (1 + pan)


def kick():
    n = int(.3 * SR); return np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-np.arange(n) / SR * 30)) / SR) * env(n, .001, .1)
rim = lambda: tone(1700, .05, (1, .3), at=.0005, d=.012) + rng.standard_normal(int(.05 * SR)) * env(int(.05 * SR), .0005, .006) * .4
shaker = lambda: np.diff(rng.standard_normal(int(.06 * SR) + 1)) * env(int(.06 * SR), .01, .018) * .35

chords = [[53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62], [57, 60, 64, 67]]  # Fmaj7 G7 Em7 Am7
roots = [41, 43, 40, 45]
bassline = [0, 0, 7, 12, 10, 7, 5, 7]  # 8th-note groove offsets
melody = [72, None, 76, 74, None, 72, 71, None, 74, None, 76, 79, None, 76, 74, 72]  # light top line, 8ths per 2 bars
music = np.zeros((N, 2))
t, k = 0.0, 0
while t < total:
    bar = int(t / (4 * beat)) % 4
    ch, beat_in_bar = chords[bar], k % 4
    if beat_in_bar in (0, 2):  # syncopated e-piano comping: on 1 and the 'and' of 2
        for m in ch:
            add(music, epiano(hz(m), 1.4, .7), t + (0 if beat_in_bar == 0 else beat / 2), .07, pan=-.15)
    add(music, kick(), t, .6 if beat_in_bar in (0, 2) else 0)
    if beat_in_bar in (1, 3):
        add(music, rim(), t, .35, pan=.2)
    for s in range(2):
        add(music, shaker(), t + s * beat / 2, .5 if s else .3, pan=.35)
        off = bassline[(k * 2 + s) % 8]
        add(music, tone(hz(roots[bar] + off), beat * .45, (1, .35, .1), at=.004, d=.16), t + s * beat / 2, .28)
        m = melody[(k * 2 + s) % 16]
        if m and t > 1.5:
            add(music, bell(hz(m + 12), .6, .2), t + s * beat / 2, .045, pan=.3)
    t += beat; k += 1
music[: int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))[:, None]
fade = int(1.4 * SR); e = int(total * SR)
music[e - fade:e] *= np.linspace(1, 0, fade)[:, None]; music[e:] = 0

sfx = np.zeros((N, 2))
for c in impacts:  # short hook impact: sub thump + bright tick
    n = int(.6 * SR)
    add(sfx, np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-np.arange(n) / SR * 18)) / SR) * env(n, .001, .2), c, .9)
    add(sfx, np.convolve(rng.standard_normal(int(.12 * SR)), np.ones(4) / 4, "same") * env(int(.12 * SR), .0005, .02), c, .4)
for c in swishes:  # gentle swish centred on the cut
    n = int(.4 * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n); w /= np.abs(w).max()
    w = np.diff(np.concatenate([[0], w]))  # brighter, airy
    add(sfx, w / np.abs(w).max() * np.sin(np.linspace(0, np.pi, n)) ** 2, c - .22, .3)
for c in pops:  # light pop for each clue / key phrase
    add(sfx, tone(900, .12, (1, .3), at=.001, d=.03) + tone(1350, .12, (1,), at=.001, d=.025), c, .4)
for c in chimes:  # soft closing chime
    for i, m in enumerate((84, 88, 91, 96)):
        add(sfx, bell(hz(m), 1.6, .6), c + i * .09, .18, pan=(-.3 + .2 * i))


def write(name, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak / 20)
    tmp = os.path.join(OUT, name + ".f32")
    x.astype("<f4").tofile(tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                    "-t", str(total), "-c:a", "pcm_s24le", os.path.join(OUT, name + ".wav")], check=True)
    os.remove(tmp)


os.makedirs(OUT, exist_ok=True)
write("music-bed", music, -3.0)
write("sfx", sfx, -3.0)
print("music + sfx", total, "s")
