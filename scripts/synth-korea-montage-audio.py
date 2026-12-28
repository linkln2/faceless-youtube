#!/usr/bin/env python3
"""Synthesize the local soundtrack for the 31s Korea travel montage (v004).

Outputs:
  shared/music/korea-travel-montage_31s.wav   (music bed, 100 BPM)
  shared/sfx/korea-montage-sfx-bed_31s.wav    (whooshes, breeze, city ambience)

Everything is generated procedurally with numpy - no external services.
Scene cuts (18 scenes, 1.7-1.9s each) align so most cuts land on beats:
100 BPM -> beat = 0.6 s, 1.8 s = 3 beats.
"""
import numpy as np
import wave
import os

SR = 48000
DUR = 31.0
N = int(SR * DUR)
t = np.arange(N) / SR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSIC_DIR = os.path.join(ROOT, "shared", "music")
SFX_DIR = os.path.join(ROOT, "shared", "sfx")
os.makedirs(MUSIC_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)

# cumulative cut points (start of each scene) from the verified edit list
SCENE_DURS = [1.7, 1.7, 1.8, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7,
              1.8, 1.9, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7]
CUTS = []
acc = 0.0
for d in SCENE_DURS[:-1]:
    acc += d
    CUTS.append(round(acc, 2))


def save_wav(path, stereo):
    """stereo: float array [N,2] in -1..1"""
    stereo = np.clip(stereo, -1.0, 1.0)
    data = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("wrote", path, round(os.path.getsize(path) / 1e6, 2), "MB")


def env_ad(n, attack, decay, curve=4.0):
    e = np.ones(n)
    a = int(attack * SR)
    d = int(decay * SR)
    if a > 0:
        e[:a] = np.linspace(0, 1, a)
    if d > 0 and d < n:
        e[n - d:] *= np.exp(-curve * np.linspace(0, 5, d))
    return e


def pluck(freq, dur, level=0.3, bright=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(tt / 0.3, 1)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = np.sin(ph) + 0.45 * bright * np.sin(2 * ph) + 0.18 * bright * np.sin(3 * ph)
    sig *= np.exp(-tt * 4.5)
    sig *= env_ad(n, 0.004, dur)
    return sig * level


def pad_chord(freqs, dur, level):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    sig = np.zeros(n)
    for f in freqs:
        for d in (-0.15, 0.15):
            fd = f * (1 + d / 100)
            sig += np.sin(2 * np.pi * fd * tt)
            sig += 0.35 * np.sin(2 * np.pi * fd * 2 * tt)
            sig += 0.12 * np.sin(2 * np.pi * fd * 3 * tt)
    sig /= len(freqs) * 2
    e = np.minimum(tt / 0.9, 1.0) * np.minimum((dur - tt) / 0.9, 1.0)
    e = np.clip(e, 0, 1)
    return sig * e * level


def lowpass(sig, alpha):
    out = np.empty_like(sig)
    acc = 0.0
    for i in range(len(sig)):
        acc += alpha * (sig[i] - acc)
        out[i] = acc
    return out


def lowpass_fast(sig, cutoff_hz):
    alpha = 1 - np.exp(-2 * np.pi * cutoff_hz / SR)
    return lowpass(sig, alpha)


NOTE = {}
names = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]
for octave in range(1, 7):
    for i, nm in enumerate(names):
        midi = 12 * (octave + 1) + i
        NOTE[f"{nm}{octave}"] = 440.0 * 2 ** ((midi - 69) / 12)

# ---------------------------------------------------------------- music bed
music = np.zeros((N, 2))
mono = np.zeros(N)

# Chord grid: Am - F - C - G, 3.875 s per chord (8 chords = 31 s)
chords = [
    ["A2", "C3", "E3"],
    ["F2", "A2", "C3"],
    ["C3", "E3", "G3"],
    ["G2", "B2", "D3"],
]
seg = DUR / 8
for i in range(8):
    s0, s1 = i * seg, (i + 1) * seg
    i0, i1 = int(s0 * SR), int(s1 * SR)
    freqs = [NOTE[x] for x in chords[i % 4]]
    # arc arrangement: quiet at open, fuller mid, gentle again at end
    arc = 0.10 + 0.035 * np.sin(np.pi * (i + 0.5) / 8)
    mono[i0:i1] += pad_chord(freqs, (i1 - i0) / SR, arc)
    # top sparkle note added after the intro
    if i >= 1:
        top = freqs[2] * 2
        tt2 = np.arange(i1 - i0) / SR
        e = np.minimum(tt2 / 0.8, 1) * np.minimum(((i1 - i0) / SR - tt2) / 0.8, 1)
        mono[i0:i1] += np.sin(2 * np.pi * top * tt2) * e * 0.025

# traditional plucks in the intro (0 - 4.8 s), sparse
day_notes = [(0.15, "A4"), (1.05, "E4"), (1.8, "G4"), (2.55, "C5"),
             (3.3, "A4"), (4.05, "E4")]
for at, nn in day_notes:
    i0 = int(at * SR)
    p = pluck(NOTE[nn], 1.6, 0.16)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]

# rhythmic section: from 4.8 s to 27.0 s
bpm = 100
beat = 60.0 / bpm  # 0.6 s
rhythm0 = 4.8
rhythm1 = 27.0
bar_notes = ["A3", "C4", "E4", "G4", "A4", "G4", "E4", "C4"]
k = 0
bt = rhythm0
while bt < rhythm1 - 0.2:
    nn = bar_notes[k % len(bar_notes)]
    i0 = int(bt * SR)
    lvl = 0.17 if k % 2 == 0 else 0.11
    p = pluck(NOTE[nn], 0.9, lvl, bright=1.2)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]
    k += 1
    bt += beat / 2

# kick + sub from 4.8 s to 27.0 s
bt = rhythm0
while bt < rhythm1 - 0.05:
    i0 = int(bt * SR)
    n = int(0.18 * SR)
    tt = np.arange(n) / SR
    kick = np.sin(2 * np.pi * (55 * np.exp(-tt * 9) + 38) * tt) * np.exp(-tt * 22)
    end = min(i0 + n, N)
    mono[i0:end] += kick[: end - i0] * 0.5
    bt += beat

# sub bass roots following the chord grid (from rhythm0)
subs = ["A1", "F1", "C2", "G1"]
for i in range(8):
    s0 = max(i * seg, rhythm0)
    if s0 >= DUR:
        continue
    s1 = (i + 1) * seg
    i0, i1 = int(s0 * SR), int(min(s1, DUR) * SR)
    tt = np.arange(i1 - i0) / SR
    f = NOTE[subs[i % 4]]
    sig = np.sin(2 * np.pi * f * tt) * np.minimum(tt / 0.15, 1) * np.minimum(((i1 - i0) / SR - tt) / 0.3, 1)
    mono[i0:i1] += sig * 0.16

# hats: offbeat ticks from rhythm0 to rhythm1
bt = rhythm0 + beat / 2
rng = np.random.default_rng(7)
while bt < rhythm1 - 0.05:
    i0 = int(bt * SR)
    n = int(0.05 * SR)
    tick = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 120)
    end = min(i0 + n, N)
    mono[i0:end] += tick[: end - i0] * 0.05
    bt += beat

# airy shimmer through the rhythmic section
shimmer = rng.standard_normal(N) * 0.02
shimmer = shimmer - lowpass_fast(shimmer, 4000)
gate = np.zeros(N)
gi0, gi1 = int(rhythm0 * SR), int(rhythm1 * SR)
gate[gi0:gi1] = (np.sin(2 * np.pi * 0.5 * t[gi0:gi1]) > 0.55).astype(float)
ramp = np.ones(N)
ramp[:gi0] = np.linspace(0, 1, gi0) ** 2
ramp[gi1:] = np.linspace(1, 0, N - gi1) ** 2
mono += shimmer * gate * ramp * 0.5

# outro sparkle plucks (27 - 30 s)
for at, nn in [(27.0, "A4"), (27.6, "G4"), (28.2, "E4"), (29.4, "A4")]:
    i0 = int(at * SR)
    p = pluck(NOTE[nn], 1.6, 0.14)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]

# global fade in/out
fade_in = np.minimum(t / 1.2, 1)
fade_out = np.clip((DUR - t) / 1.1, 0, 1)
mono *= fade_in * fade_out

# widen: slight haas + level
music[:, 0] = mono
d = int(0.011 * SR)
music[d:, 1] = mono[:-d]
music[:, 1] *= 0.97
peak = np.abs(music).max()
music *= 10 ** (-6 / 20) / peak
save_wav(os.path.join(MUSIC_DIR, "korea-travel-montage_31s.wav"), music)

# ---------------------------------------------------------------- sfx bed
sfx = np.zeros((N, 2))
smono = np.zeros(N)
rng = np.random.default_rng(11)


def whoosh(at, dur, level=0.22, rise=True, center=900):
    i0 = int(at * SR)
    n = int(dur * SR)
    if i0 >= N:
        return
    noise = rng.standard_normal(n)
    tt = np.arange(n) / SR
    frac = tt / dur
    if rise:
        f = center * (0.35 + 1.3 * frac)
    else:
        f = center * (1.65 - 1.3 * frac)
    ph = 2 * np.pi * np.cumsum(f) / SR
    mod = np.sin(ph) * noise
    env = np.sin(np.pi * frac) ** 1.5
    out = np.zeros(N)
    end = min(i0 + n, N)
    out[i0:end] = (mod * env * level)[: end - i0]
    return out


# opening soft rise
smono += whoosh(0.0, 0.7, 0.14, rise=True, center=650)
# one whoosh leading into each scene cut, alternating direction
for j, cut in enumerate(CUTS):
    at = cut - 0.38
    if at < 0:
        continue
    lvl = 0.12 if j % 2 == 0 else 0.10
    rise = (j % 2 == 1)
    smono += whoosh(at, 0.5, lvl, rise=rise, center=1000 if j % 3 else 800)

# riser into the final scene + soft impact landing
smono += whoosh(30.15, 0.8, 0.20, rise=True, center=520)
i0 = int(29.3 * SR)
n = int(0.7 * SR)
tt = np.arange(n) / SR
boom = np.sin(2 * np.pi * (70 * np.exp(-tt * 6) + 42) * tt) * np.exp(-tt * 7)
smono[i0 : i0 + n] += boom * 0.28
sparkle = rng.standard_normal(n) * np.exp(-tt * 9)
sparkle -= lowpass_fast(sparkle, 5000)
smono[i0 : i0 + n] += sparkle * 0.05

# petal breeze 0 - 4.8 s: airy whisper + tiny chimes
n = int(4.8 * SR)
breeze = rng.standard_normal(n)
breeze = lowpass_fast(breeze, 1400) - lowpass_fast(breeze, 500)
breeze *= np.minimum(np.arange(n) / SR / 0.6, 1) * 0.05
breeze *= np.minimum((4.8 - np.arange(n) / SR) / 0.5, 1)
smono[:n] += breeze
for at, f in [(0.6, NOTE["A6"]), (1.35, NOTE["E6"]), (2.2, NOTE["C6"]), (2.9, NOTE["G5"]), (3.8, NOTE["E6"])]:
    i0 = int(at * SR)
    p = pluck(f, 1.2, 0.05, bright=0.7)
    end = min(i0 + len(p), N)
    smono[i0:end] += p[: end - i0]

# street ambience 7.0 - 27.0 s (low city rumble)
n = int(20.0 * SR)
i0 = int(7.0 * SR)
amb = rng.standard_normal(n)
amb = lowpass_fast(amb, 320)
amb += 0.4 * lowpass_fast(rng.standard_normal(n), 90)
env = np.minimum(np.arange(n) / SR / 1.5, 1) * np.minimum((20.0 - np.arange(n) / SR) / 2.0, 1)
env = np.clip(env, 0, 1)
smono[i0 : i0 + n] += amb * env * 0.08

sfx[:, 0] = smono
d = int(0.013 * SR)
sfx[d:, 1] = smono[:-d]
peak = np.abs(sfx).max()
sfx *= 10 ** (-9 / 20) / peak
save_wav(os.path.join(SFX_DIR, "korea-montage-sfx-bed_31s.wav"), sfx)

print("cuts at:", CUTS)
print("done")
