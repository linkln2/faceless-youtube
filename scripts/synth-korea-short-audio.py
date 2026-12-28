#!/usr/bin/env python3
"""Synthesize the local soundtrack for the Korea tradition-vs-nightlife Short.

Outputs:
  shared/music/korea-tradition-to-nightlife_15s.wav   (music bed)
  shared/sfx/korea-short-sfx-bed_15s.wav              (petals, whooshes, ambience)

Everything is generated procedurally with numpy - no external services.
"""
import numpy as np
import wave
import os

SR = 48000
DUR = 15.0
N = int(SR * DUR)
t = np.arange(N) / SR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSIC_DIR = os.path.join(ROOT, "shared", "music")
SFX_DIR = os.path.join(ROOT, "shared", "sfx")
os.makedirs(MUSIC_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)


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
    """attack/decay envelope, decay is exponential-ish"""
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


def pad_chord(freqs, dur, level, detune=0.15, cutoff_note=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    sig = np.zeros(n)
    for f in freqs:
        for d in (-detune, detune):
            fd = f * (1 + d / 100)
            sig += np.sin(2 * np.pi * fd * tt)
            sig += 0.35 * np.sin(2 * np.pi * fd * 2 * tt)
            sig += 0.12 * np.sin(2 * np.pi * fd * 3 * tt)
    sig /= len(freqs) * 2
    # slow swell envelope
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

# Chord pads: Am - F - C - G, 3.75 s each, starting brighter in the night half
chords = [
    (["A2", "C3", "E3"], ["A2", "C3", "E3"]),
    (["F2", "A2", "C3"], ["F2", "A2", "C3"]),
    (["C3", "E3", "G3"], ["C3", "E3", "G3"]),
    (["G2", "B2", "D3"], ["G2", "B2", "D3"]),
]
seg = DUR / 4
for i, (day, night) in enumerate(chords):
    s0, s1 = i * seg, (i + 1) * seg
    i0, i1 = int(s0 * SR), int(s1 * SR)
    # day part: soft, dark; night part: brighter with added top note
    day_f = [NOTE[x] for x in day]
    night_f = [NOTE[x] for x in night] + [NOTE[night[2]] * 2]
    half = (i0 + i1) // 2
    mono[i0:half] += pad_chord(day_f, (half - i0) / SR, 0.11, cutoff_note=0.6)
    mono[half:i1] += pad_chord(night_f, (i1 - half) / SR, 0.13)

# sparse traditional plucks over the day half (0 - 4.4 s)
day_notes = [(0.15, "A4"), (1.05, "E4"), (1.8, "G4"), (2.55, "C5"), (3.3, "A4")]
for at, nn in day_notes:
    i0 = int(at * SR)
    p = pluck(NOTE[nn], 1.6, 0.16)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]

# rhythmic plucks + beat in the night half (4.4 - 15 s)
beat0 = 4.4
bpm = 100
beat = 60.0 / bpm
bar_notes = ["A3", "C4", "E4", "G4", "A4", "G4", "E4", "C4"]
k = 0
bt = beat0
while bt < DUR - 0.2:
    nn = bar_notes[k % len(bar_notes)]
    i0 = int(bt * SR)
    lvl = 0.17 if k % 2 == 0 else 0.11
    p = pluck(NOTE[nn], 0.9, lvl, bright=1.2)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]
    k += 1
    bt += beat / 2

# kick + sub bass from 4.4 s
bt = beat0
while bt < DUR - 0.05:
    i0 = int(bt * SR)
    n = int(0.18 * SR)
    tt = np.arange(n) / SR
    kick = np.sin(2 * np.pi * (55 * np.exp(-tt * 9) + 38) * tt) * np.exp(-tt * 22)
    end = min(i0 + n, N)
    mono[i0:end] += kick[: end - i0] * 0.5
    bt += beat

# sub bass roots following the chord grid (night half)
subs = ["A1", "F1", "C2", "G1"]
for i in range(4):
    s0 = max(i * seg, beat0)
    if s0 >= DUR:
        continue
    s1 = (i + 1) * seg
    i0, i1 = int(s0 * SR), int(min(s1, DUR) * SR)
    tt = np.arange(i1 - i0) / SR
    f = NOTE[subs[i]]
    sig = np.sin(2 * np.pi * f * tt) * np.minimum(tt / 0.15, 1) * np.minimum((s1 - s0 - tt) / 0.3, 1)
    mono[i0:i1] += sig * 0.16

# hats: offbeat ticks
bt = beat0 + beat / 2
rng = np.random.default_rng(7)
while bt < DUR - 0.05:
    i0 = int(bt * SR)
    n = int(0.05 * SR)
    tick = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 120)
    end = min(i0 + n, N)
    mono[i0:end] += tick[: end - i0] * 0.05
    bt += beat

# airy high shimmer (light sparkle noise) through the night half
shimmer = rng.standard_normal(N) * 0.02
shimmer = shimmer - lowpass_fast(shimmer, 4000)  # keep only highs
gate = (np.sin(2 * np.pi * 0.5 * t) > 0.55).astype(float)
shimmer *= gate * np.linspace(0, 1, N) ** 2
mono += shimmer * 0.5

# global fade in/out
fade_in = np.minimum(t / 1.2, 1)
fade_out = np.clip((DUR - t) / 0.9, 0, 1)
mono *= fade_in * fade_out

# widen: slight haas + level
music[:, 0] = mono
d = int(0.011 * SR)
music[d:, 1] = mono[:-d]
music[:, 1] *= 0.97
# normalize to -6 dBFS peak
peak = np.abs(music).max()
music *= 10 ** (-6 / 20) / peak
save_wav(os.path.join(MUSIC_DIR, "korea-tradition-to-nightlife_15s.wav"), music)

# ---------------------------------------------------------------- sfx bed
sfx = np.zeros((N, 2))
smono = np.zeros(N)
rng = np.random.default_rng(11)


def whoosh(at, dur, level=0.22, rise=True, center=900):
    i0 = int(at * SR)
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    # sweep bandpass center frequency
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


# big transition whoosh 3.6-4.4, smaller ones at scene cuts
smono += whoosh(3.55, 0.95, 0.30, rise=True, center=750)
smono += whoosh(8.78, 0.5, 0.17, rise=False, center=1100)
smono += whoosh(10.78, 0.5, 0.15, rise=True, center=1100)
# riser into the finale
smono += whoosh(12.4, 0.85, 0.24, rise=True, center=520)
# soft impact at the split reveal
i0 = int(13.3 * SR)
n = int(0.7 * SR)
tt = np.arange(n) / SR
boom = np.sin(2 * np.pi * (70 * np.exp(-tt * 6) + 42) * tt) * np.exp(-tt * 7)
smono[i0 : i0 + n] += boom * 0.34
sparkle = rng.standard_normal(n) * np.exp(-tt * 9)
sparkle -= lowpass_fast(sparkle, 5000)
smono[i0 : i0 + n] += sparkle * 0.06

# petal breeze 0 - 3.6 s: airy whisper + tiny chimes
n = int(3.6 * SR)
breeze = rng.standard_normal(n)
breeze = lowpass_fast(breeze, 1400) - lowpass_fast(breeze, 500)
breeze *= np.minimum(np.arange(n) / SR / 0.6, 1) * 0.05
breeze *= np.minimum((3.6 - np.arange(n) / SR) / 0.5, 1)
smono[:n] += breeze
for at, f in [(0.6, NOTE["A6"]), (1.35, NOTE["E6"]), (2.2, NOTE["C6"]), (2.9, NOTE["G5"])]:
    i0 = int(at * SR)
    p = pluck(f, 1.2, 0.05, bright=0.7)
    end = min(i0 + len(p), N)
    smono[i0:end] += p[: end - i0]

# street ambience 4.9 - 13.0 s (low city rumble, fades with the finale)
n = int(8.1 * SR)
i0 = int(4.9 * SR)
amb = rng.standard_normal(n)
amb = lowpass_fast(amb, 320)
amb += 0.4 * lowpass_fast(rng.standard_normal(n), 90)
env = np.minimum(np.arange(n) / SR / 1.2, 1) * np.minimum((8.1 - np.arange(n) / SR) / 1.4, 1)
env = np.clip(env, 0, 1)
smono[i0 : i0 + n] += amb * env * 0.09

sfx[:, 0] = smono
d = int(0.013 * SR)
sfx[d:, 1] = smono[:-d]
peak = np.abs(sfx).max()
sfx *= 10 ** (-9 / 20) / peak
save_wav(os.path.join(SFX_DIR, "korea-short-sfx-bed_15s.wav"), sfx)
print("done")
