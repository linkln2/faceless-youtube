#!/usr/bin/env python3
"""v011 club-girls track: original Brazilian-phonk / funk-style beat (numpy only, no samples, no copied melody).
120 BPM, so every 1.0 s cut is on the beat. Elements: saturated 808 with pitch glide, syncopated 'tamborzao'-style kick
pattern, cowbell riff (two inharmonic square partials), claps on 2 and 4, 16th hats with rolls, sidechain pump.
Sections (tight, narration-driven cut):
           0-7.75 club (drop from frame 1, gated stutter into the 4.0 lift, tape-stop into the switch)
           7.75-20.0 silent (the housewife plays over her clips' original audio, six shots of the active footage)
           20.0-23.95 final drop: club/housewife swap, cover reveal hit at 21.0, end hit 23.95 on the last word.
The music is ducked under the narrator (VO_AT must match scripts/v011-build-short.py).
Writes videos/v011-club-girls-vs-housewife/audio/music-phonk.wav and sfx-v2.wav.
"""
import os, subprocess
import numpy as np
import soundfile as sf

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v011-club-girls-vs-housewife", "audio")
TOTAL, HOUSE, FINAL, REVEAL, END_HIT = 24.25, 7.75, 20.0, 21.0, 23.95
VO_AT = [0.05, 3.8, 7.85, 13.68, 20.05]
CUTS = [0.85, 1.6, 2.3, 3.05, 3.8, 4.5, 5.1, 6.0, 6.6, 7.2, 7.75, 10.45, 12.6, 14.2, 15.8, 18.4, 20.0, 20.5, 21.0]
POPS = [0.15, 3.1, 7.0, 7.9, 12.95, 16.5, 19.05, 20.1, 21.0, 21.75]  # labels + emphasised captions
N = int((TOTAL + 1) * SR)
rng = np.random.default_rng(31)
beat = 0.5; s16 = beat / 4
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(n, at, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(at, 1e-4)) * np.exp(-t / d)


def add(buf, x, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= len(buf) or i + len(x) <= 0 or g == 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * g * (1 - pan)
    buf[i:j, 1] += x[: j - i] * g * (1 + pan)


def b808(m, dur=.45, glide=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = hz(m) * (1 + 2.5 * np.exp(-t * 40)) * 2 ** (glide * np.minimum(1, t / dur))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, dur * .6)
    return np.tanh(x * 3.5) * .8


def punch():  # short clicky kick on top of the 808
    n = int(.12 * SR)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(60 + 240 * np.exp(-np.arange(n) / SR * 60)) / SR)) * env(n, .0005, .04)


def cowbell(m, d=.07):
    n = int(.25 * SR); t = np.arange(n) / SR; f = hz(m)
    sq = lambda ff: np.sign(np.sin(2 * np.pi * ff * t))
    x = (sq(f) + .8 * sq(f * 1.48)) * env(n, .0008, d)
    return np.convolve(x, [.5, .5], "same") * .35  # soften the square edge a little


def noise(dur, at, d, smooth=1):
    n = int(dur * SR); x = rng.standard_normal(n)
    if smooth > 1:
        x = np.convolve(x, np.ones(smooth) / smooth, "same")
    return x * env(n, at, d)
clap = lambda: (noise(.25, .001, .07, 4) + .5 * np.concatenate([np.zeros(int(.012 * SR)), noise(.238, .001, .05, 4)])) * .7
hat = lambda d=.015: np.diff(rng.standard_normal(int(.06 * SR) + 1)) * env(int(.06 * SR), .0005, d) * .5
crash = lambda: np.diff(rng.standard_normal(int(1.6 * SR) + 1)) * env(int(1.6 * SR), .002, .5) * .35

KICKS = [0, 3, 6, 10, 11, 14]          # 16th steps of the syncopated kick per bar
BASS = [(0, 33, .4, 0), (6, 33, .3, 0), (10, 36, .25, 0), (14, 31, .35, 1)]  # (step, midi, dur, glide oct)
RIFF = [(0, 69), (2, 72), (3, 69), (6, 76), (8, 74), (10, 72), (11, 69), (14, 67)]  # A minor cowbell figure
RIFF_B = [(0, 69), (2, 72), (3, 69), (6, 79), (8, 76), (10, 74), (11, 72), (12, 69), (14, 72)]

drums, bass, top = (np.zeros((N, 2)) for _ in range(3))
side = np.ones(N)


def bar(t0, lift=False, last=False):
    for st in KICKS:
        add(drums, punch(), t0 + st * s16, .7)
        a = int((t0 + st * s16) * SR); n = min(int(.18 * SR), N - a)
        side[a:a + n] = np.minimum(side[a:a + n], 1 - .55 * np.exp(-np.arange(n) / SR / .06))
    for st, m, d, g in BASS:
        add(bass, b808(m, d, g), t0 + st * s16, .55)
    for st in (4, 12):
        add(drums, clap(), t0 + st * s16, .55)
    for st in range(16):
        add(drums, hat(.02 if st % 4 == 2 else .01), t0 + st * s16, .22 if st % 2 else .12, pan=.3)
    if last:  # hat roll into the next section
        for k in range(8):
            add(drums, hat(.008), t0 + 3 * beat + k * s16 / 2, .2 + .03 * k, pan=-.2)
    for st, m in (RIFF_B if lift else RIFF):
        add(top, cowbell(m), t0 + st * s16, .5, pan=-.15)
        if lift:
            add(top, cowbell(m + 12, .05), t0 + st * s16, .22, pan=.25)


for b in range(4):  # club: bars at 0, 2, 4, 6
    bar(b * 2.0, lift=b >= 2, last=b in (1, 3))
for b in range(2):  # final: two bars from FINAL (cut off by the end hit)
    bar(FINAL + b * 2.0, lift=True, last=b == 1)
music = drums + (bass + top) * side[:, None]
# gated stutter in the last half beat before the 4.0 lift: repeat the first 1/16 of the beat
a = int(3.75 * SR); seg = music[a:a + int(s16 / 2 * SR)].copy()
for k in range(4):
    j = a + k * len(seg); music[j:j + len(seg)] = seg * (1 - .15 * k)
# tape stop into the housewife (7.6 -> 8.0)
a, n = int((HOUSE - .4) * SR), int(.4 * SR)
pos = a + np.cumsum(np.linspace(1, 0, n) ** 1.5)
for c in range(2):
    music[a:a + n, c] = np.interp(pos, np.arange(N), music[:, c]) * np.linspace(1, .2, n)
music[a + n:int(FINAL * SR)] = 0
# end hit at 20.5: everything rings out, one big 808 + crash
e = int(END_HIT * SR); music[e:] = 0
add(music, b808(33, 1.0, -.5), END_HIT, .7); add(music, punch(), END_HIT, .8); add(music, crash(), END_HIT, .45)
for c in (0.0, 4.0, FINAL, REVEAL):
    add(music, crash(), c, .45)
add(music, np.linspace(0, 1, int(.9 * SR)) ** 2 * noise(.9, .001, 10, 2), FINAL - .9, .3)  # noise riser into the final drop  # noise riser into the final drop

# duck under the narrator: -7 dB while speaking, 60 ms attack / 250 ms release
vo = np.zeros(N)
for i, at in enumerate(VO_AT, 1):
    x, sr = sf.read(os.path.join(OUT, f"vo_N{i}.wav"))
    x = np.abs(x if x.ndim == 1 else x.mean(1)); a = int(at * SR)
    vo[a:a + len(x)] = np.maximum(vo[a:a + len(x)], x[: N - a])
k = np.ones(int(.12 * SR)) / int(.12 * SR)
talk = np.convolve(vo, k, "same") > .01
g = np.where(talk, 10 ** (-7 / 20), 1.0)
for i in range(1, N):  # one-pole smoothing (attack faster than release)
    c = .9996 if g[i] > g[i - 1] else .9965
    g[i] = c * g[i - 1] + (1 - c) * g[i]
music *= g[:, None]
music[: int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]
e = int(TOTAL * SR); music[e - int(.2 * SR):e] *= np.linspace(1, 0, int(.2 * SR))[:, None]; music[e:] = 0

sfx = np.zeros((N, 2))
for c in (0.0, HOUSE, FINAL, REVEAL, END_HIT):
    n = int(.7 * SR)
    add(sfx, np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-np.arange(n) / SR * 16)) / SR) * env(n, .001, .25), c, .9)
for c in CUTS:
    n = int(.3 * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n)
    w = np.diff(np.concatenate([[0], w])); w /= np.abs(w).max()
    add(sfx, w * np.sin(np.linspace(0, np.pi, n)) ** 2, c - .16, .28 if c not in (HOUSE, FINAL, REVEAL) else .45, pan=rng.uniform(-.3, .3))
for c in POPS:
    t = np.arange(int(.12 * SR)) / SR
    add(sfx, (np.sin(2 * np.pi * 900 * t) + .5 * np.sin(2 * np.pi * 1350 * t)) * env(len(t), .001, .03), c, .35)


def write(name, x, peak):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak / 20)
    tmp = os.path.join(OUT, name + ".f32"); x.astype("<f4").tofile(tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                    "-t", str(TOTAL), "-c:a", "pcm_s24le", os.path.join(OUT, name + ".wav")], check=True)
    os.remove(tmp)


write("music-phonk", music, -3.0)
write("sfx-v2", sfx, -3.0)
print("phonk + sfx", TOTAL, "s")
