#!/usr/bin/env python3
"""Original upbeat 'kawaii pop' music bed + SFX for the v007 Short (numpy, no samples). 48 kHz stereo.
Usage: python v007-synth-audio.py <total_s> --cuts t1 t2 ... --cards t1 t2 ... --hits t1 t2 ...
"""
import os, subprocess, sys
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", os.environ.get("VIDEO", "v007-japanese-girls-attractive"), "audio")
a = sys.argv[1:]
def grab(flag):
    i = a.index(flag); j = next((k for k in range(i + 1, len(a)) if a[k].startswith("--")), len(a))
    return [float(x) for x in a[i + 1:j]]
total = float(a[0]); cuts = grab("--cuts"); cards = grab("--cards"); hits = grab("--hits")
opt = lambda f: grab(f) if f in a else []
boings, dips, chimes = opt("--boing"), opt("--dip"), opt("--chime")  # snake reveal, music pause (start end), end chime
N = int((total + 1.0) * SR)
rng = np.random.default_rng(int(os.environ.get("SEED", 7)))
BPM = 122.0; beat = 60 / BPM
drop = cuts[0]


def env(n, at, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(at, 1e-4)) * np.exp(-t / d)


def tone(f, dur, harm=(1, .5, .25), at=.004, d=.25, vib=0.0):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * f * t + vib * np.sin(2 * np.pi * 5.5 * t)
    return sum(w * np.sin(ph * (i + 1)) for i, w in enumerate(harm)) * env(len(t), at, d)


def bell(f, dur=.5, d=.22):  # FM-ish glock
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3.5 * t)) * env(len(t), .001, d)


def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * g * (1 - pan)
    buf[i:j, 1] += x[: j - i] * g * (1 + pan)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick():
    n = int(.32 * SR); return np.sin(2 * np.pi * np.cumsum(48 + 120 * np.exp(-np.arange(n) / SR * 32)) / SR) * env(n, .001, .11)
clap = lambda: np.convolve(rng.standard_normal(int(.18 * SR)), np.ones(6) / 6, "same") * env(int(.18 * SR), .001, .045) * .7
hat = lambda: np.diff(rng.standard_normal(int(.05 * SR) + 1)) * env(int(.05 * SR), .0005, .011) * .5

# D  A  Bm  G  (I V vi IV), bright major
chords = [[62, 66, 69], [61, 64, 69], [62, 66, 71], [62, 67, 71]]
roots = [38, 33, 35, 31]
arp_pat = [0, 1, 2, 1, 2, 0, 1, 2]
music = np.zeros((N, 2))
t, k = 0.0, 0
while t < total:
    bar = int(t / (4 * beat)) % 4
    full = t >= drop
    ch = chords[bar]
    for s in range(2):  # 8th-note glock arpeggio, an octave up
        n = ch[arp_pat[(k * 2 + s) % 8]] + 12
        add(music, bell(hz(n)), t + s * beat / 2, .07 if full else .055, pan=.25 if s else -.25)
    add(music, hat(), t + beat / 2, .45)
    if k % 4 == 0:  # soft pad stab at bar start
        for m in ch:
            add(music, tone(hz(m), 4 * beat, (1, .3, .12), at=.04, d=1.2), t, .035)
    if full:
        add(music, kick(), t, .85)
        if k % 2 == 1:
            add(music, clap(), t, .5)
        add(music, hat(), t, .3)
        for s in (0, .5):  # bouncy octave bass
            add(music, tone(hz(roots[bar] + (12 if s else 0)), beat * .45, (1, .4), at=.003, d=.12), t + s * beat, .33)
    t += beat; k += 1
# riser + sparkle into the drop
rt = np.arange(int(1.2 * SR)) / SR
add(music, rng.standard_normal(len(rt)) * (rt / rt[-1]) ** 2 * .22, drop - 1.2)
music[int((total - 1.0) * SR):] *= np.linspace(1, 0, N - int((total - 1.0) * SR))[:, None]
for d0, d1 in zip(dips[::2], dips[1::2]):  # near-silent music for a comedic pause, 60 ms ramps
    tt_ = np.arange(N) / SR
    inside = np.clip(np.minimum((tt_ - d0) / .06, (d1 - tt_) / .06), 0, 1)
    music *= (1 - .9 * inside)[:, None]

sfx = np.zeros((N, 2))
for c in cuts:  # whoosh across each cut
    n = int(.45 * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n); w /= np.abs(w).max()
    add(sfx, w * np.sin(np.linspace(0, np.pi, n)) ** 2, c - .28, .5)
for c in cards:  # pop + rising sparkle on each title card
    add(sfx, tone(880, .14, (1, .3), at=.001, d=.035) + tone(1320, .14, (1,), at=.001, d=.03), c, .45)
    for i, m in enumerate((84, 88, 91, 96)):
        add(sfx, bell(hz(m), .35, .12), c + .05 + i * .045, .16, pan=(-.3 + .2 * i))
for c in hits:  # bright 'ding' on punch-in moments
    add(sfx, bell(hz(93), .8, .3) + .5 * bell(hz(100), .8, .25), c, .22)


for c in boings:  # playful 'boing' (pitch-wobbling spring)
    n = int(.6 * SR); tb = np.arange(n) / SR
    f = 180 + 260 * tb / tb[-1] + 60 * np.sin(2 * np.pi * 14 * tb) * np.exp(-tb * 4)
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .22), c, .55)
for c in chimes:  # gentle finishing chime
    for i, m in enumerate((84, 88, 91, 96)):
        add(sfx, bell(hz(m), 1.6, .6), c + i * .09, .2, pan=(-.3 + .2 * i))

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
print("music + sfx", total, "s; drop at", drop)
