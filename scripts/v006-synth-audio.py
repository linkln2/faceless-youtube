#!/usr/bin/env python3
"""Original music bed + SFX for the v006 Short (numpy, no samples). 48 kHz stereo.
Cut times are passed as arguments so the drop and whooshes land on the edit.
Usage: python v006-synth-audio.py <total_s> <cut1> <cut2> ... --cards <t1> <t2> ...
"""
import os, subprocess, sys
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v006-japanese-stress-relief-pt2", "audio")
args = sys.argv[1:]
ci = args.index("--cards")
total = float(args[0]); cuts = [float(x) for x in args[1:ci]]; cards = [float(x) for x in args[ci + 1:]]
N = int((total + 1.0) * SR)
rng = np.random.default_rng(6)
BPM = 105.0; beat = 60 / BPM
drop = cuts[0]


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def tone(f, dur, harm=(1, 0.5, 0.25), a=0.005, d=0.25):
    t = np.arange(int(dur * SR)) / SR
    x = sum(w * np.sin(2 * np.pi * f * (i + 1) * t) for i, w in enumerate(harm))
    return x * env(len(t), a, d)


def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * g * (1 - pan)
    buf[i:j, 1] += x[: j - i] * g * (1 + pan)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
kick = lambda: np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-np.arange(int(.35 * SR)) / SR * 30)) / SR) * env(int(.35 * SR), .001, .12)
clap = lambda: rng.standard_normal(int(.2 * SR)) * env(int(.2 * SR), .001, .05) * 0.6
hat = lambda: np.diff(rng.standard_normal(int(.05 * SR) + 1)) * env(int(.05 * SR), .0005, .012) * 0.5

music = np.zeros((N, 2))
chords = [[65, 69, 72], [60, 64, 67], [62, 65, 69], [58, 62, 65]]  # F  C  Dm  Bb
roots = [41, 36, 38, 34]
t, k = 0.0, 0
while t < total:
    bar = int(t / (4 * beat)) % 4
    full = t >= drop
    if k % 2 == 0 or full:  # plucky chord stabs on the offbeats
        for m in chords[bar]:
            add(music, tone(hz(m), .4, (1, .4, .2), d=.18), t + beat / 2, 0.05 if not full else 0.06, pan=rng.uniform(-.3, .3))
    add(music, hat(), t, 0.5); add(music, hat(), t + beat / 2, 0.35)
    if full:
        add(music, kick(), t, 0.9)
        if k % 2 == 1:
            add(music, clap(), t, 0.55)
        add(music, tone(hz(roots[bar]), beat * .9, (1, .3), a=.005, d=.3), t, 0.35)
    t += beat; k += 1
# riser into the drop
rt = np.arange(int(1.5 * SR)) / SR
riser = rng.standard_normal(len(rt)) * (rt / rt[-1]) ** 2 * 0.25
add(music, riser, drop - 1.5, 1.0)
# duck under the spoken clips (after the second cut) by ~9 dB, with short ramps
tt = np.arange(N) / SR
segs = [tuple(float(v) for v in x.split("-")) for x in os.environ.get("DUCK", f"{cuts[1]}-{total + 1}").split(",")]
g = np.ones(N)
for a0, b0 in segs:  # -9 dB under speech, 0.2 s ramps
    inside = np.clip(np.minimum((tt - (a0 - 0.2)) / 0.2, ((b0 + 0.2) - tt) / 0.2), 0, 1)
    g = np.minimum(g, 1 - inside * 0.645)
music *= g[:, None]
music[int((total - 1.2) * SR):] *= np.linspace(1, 0, N - int((total - 1.2) * SR))[:, None]

sfx = np.zeros((N, 2))
for c in cuts:  # whoosh across each cut
    n = int(.5 * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n); w /= np.abs(w).max()
    add(sfx, w * np.sin(np.linspace(0, np.pi, n)) ** 2, c - 0.3, 0.5)
for c in cards:  # pop on each habit card
    add(sfx, tone(900, .15, (1, .3), a=.001, d=.04) + tone(1350, .15, (1,), a=.001, d=.03), c, 0.4)


def write(name, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak / 20)
    tmp = os.path.join(OUT, name + ".f32")
    x.astype("<f4").tofile(tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                    "-c:a", "pcm_s24le", os.path.join(OUT, name + ".wav")], check=True)
    os.remove(tmp)


os.makedirs(OUT, exist_ok=True)
write("music-bed", music, -3.0)
write("sfx", sfx, -3.0)
print("music + sfx", total, "s; drop at", drop)
