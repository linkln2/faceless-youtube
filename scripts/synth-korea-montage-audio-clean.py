#!/usr/bin/env python3
"""Clean tonal soundtrack for the 31s Korea montage (v004 rev 2).

Outputs:
  shared/music/korea-travel-montage-clean_31s.wav   (pads + plucks + kick + sub, NO noise)
  shared/sfx/korea-montage-sfx-tonal_31s.wav        (tonal swells + impact, NO noise)

All elements are sine-based - zero broadband components, so nothing reads as
white noise. 100 BPM (0.6 s beat).
"""
import numpy as np
import wave
import os

SR = 48000
DUR = 31.0
N = int(SR * DUR)
t = np.arange(N) / SR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NOTE = {}
names = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]
for octave in range(1, 7):
    for i, nm in enumerate(names):
        midi = 12 * (octave + 1) + i
        NOTE[f"{nm}{octave}"] = 440.0 * 2 ** ((midi - 69) / 12)


def save_wav(path, stereo):
    stereo = np.clip(stereo, -1.0, 1.0)
    data = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("wrote", path, round(os.path.getsize(path) / 1e6, 2), "MB")


def pluck(freq, dur, level=0.3, bright=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(tt / 0.3, 1)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = np.sin(ph) + 0.45 * bright * np.sin(2 * ph) + 0.18 * bright * np.sin(3 * ph)
    sig *= np.exp(-tt * 4.5)
    a = int(0.004 * SR)
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    return sig * e * level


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


# ---------------------------------------------------------------- music bed
mono = np.zeros(N)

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
    arc = 0.10 + 0.035 * np.sin(np.pi * (i + 0.5) / 8)
    mono[i0:i1] += pad_chord(freqs, (i1 - i0) / SR, arc)
    if i >= 1:
        top = freqs[2] * 2
        tt2 = np.arange(i1 - i0) / SR
        e = np.minimum(tt2 / 0.8, 1) * np.minimum(((i1 - i0) / SR - tt2) / 0.8, 1)
        mono[i0:i1] += np.sin(2 * np.pi * top * tt2) * e * 0.025

# intro plucks 0 - 4.8 s
for at, nn in [(0.15, "A4"), (1.05, "E4"), (1.8, "G4"), (2.55, "C5"),
               (3.3, "A4"), (4.05, "E4")]:
    i0 = int(at * SR)
    p = pluck(NOTE[nn], 1.6, 0.16)
    mono[i0:i0 + len(p)] += p[: max(0, N - i0)]

# rhythmic plucks 4.8 - 27.0 s
bpm = 100
beat = 60.0 / bpm
rhythm0, rhythm1 = 4.8, 27.0
bar_notes = ["A3", "C4", "E4", "G4", "A4", "G4", "E4", "C4"]
k = 0
bt = rhythm0
while bt < rhythm1 - 0.2:
    nn = bar_notes[k % len(bar_notes)]
    i0 = int(bt * SR)
    lvl = 0.15 if k % 2 == 0 else 0.10
    p = pluck(NOTE[nn], 0.9, lvl, bright=1.2)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]
    k += 1
    bt += beat / 2

# kick (sine sweep - tonal, no click noise)
bt = rhythm0
while bt < rhythm1 - 0.05:
    i0 = int(bt * SR)
    n = int(0.18 * SR)
    tt = np.arange(n) / SR
    kick = np.sin(2 * np.pi * (55 * np.exp(-tt * 9) + 38) * tt) * np.exp(-tt * 22)
    end = min(i0 + n, N)
    mono[i0:end] += kick[: end - i0] * 0.45
    bt += beat

# sub bass roots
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
    mono[i0:i1] += sig * 0.15

# outro plucks 27 - 30 s
for at, nn in [(27.2, "A4"), (27.9, "G4"), (28.5, "E4"), (29.6, "A4")]:
    i0 = int(at * SR)
    p = pluck(NOTE[nn], 1.6, 0.13)
    end = min(i0 + len(p), N)
    mono[i0:end] += p[: end - i0]

fade_in = np.minimum(t / 1.2, 1)
fade_out = np.clip((DUR - t) / 1.1, 0, 1)
mono *= fade_in * fade_out

music = np.zeros((N, 2))
music[:, 0] = mono
d = int(0.011 * SR)
music[d:, 1] = mono[:-d]
music[:, 1] *= 0.97
peak = np.abs(music).max()
music *= 10 ** (-6 / 20) / peak
save_wav(os.path.join(ROOT, "shared", "music", "korea-travel-montage-clean_31s.wav"), music)

# ---------------------------------------------------------------- sfx (tonal only)
smono = np.zeros(N)


def tonal_rise(at, dur, level, f0=320, f1=980):
    """Sine sweep with a soft octave partial - no noise."""
    i0 = int(at * SR)
    n = int(dur * SR)
    if i0 < 0 or i0 + n > N:
        return
    tt = np.arange(n) / SR
    frac = tt / dur
    f = f0 + (f1 - f0) * frac ** 1.4
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) + 0.3 * np.sin(2 * ph)
    env = np.sin(np.pi * frac) ** 1.2
    smono[i0:i0 + n] += sig * env * level


def boom(at, dur, level):
    i0 = int(at * SR)
    n = int(dur * SR)
    if i0 + n > N:
        return
    tt = np.arange(n) / SR
    b = np.sin(2 * np.pi * (70 * np.exp(-tt * 6) + 42) * tt) * np.exp(-tt * 7)
    smono[i0:i0 + n] += b * level


def soft_hit(at, level, f=392.0):
    """Soft tonal ping (G4-ish) at scene transitions."""
    i0 = int(at * SR)
    p = pluck(f, 1.2, level, bright=0.7)
    end = min(i0 + len(p), N)
    smono[i0:end] += p[: end - i0]


tonal_rise(0.0, 0.8, 0.10)                     # opening swell
soft_hit(5.0, 0.07, NOTE["E5"])                # tradition -> food pivot
soft_hit(17.0, 0.08, NOTE["A5"])               # Seoul reveal
tonal_rise(30.0, 0.9, 0.14, f0=340, f1=900)    # riser into the end card
boom(29.3, 0.7, 0.24)                          # closing impact

sfx = np.zeros((N, 2))
d = int(0.013 * SR)
sfx[:, 0] = smono
sfx[d:, 1] = smono[:-d]
sfx[:, 1] *= 0.97
peak = np.abs(sfx).max()
sfx *= 10 ** (-9 / 20) / peak
save_wav(os.path.join(ROOT, "shared", "sfx", "korea-montage-sfx-tonal_31s.wav"), sfx)

# verify: noise floor in silent gaps
for a, b, name in [(14.0, 15.0, "gap check"), (30.75, 31.0, "tail")]:
    seg = sfx[int(a * SR):int(b * SR)]
    print(name, round(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12), 1), "dBFS")
print("done")
