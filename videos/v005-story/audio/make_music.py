"""Synthesize a simple, soft romantic piano piece (~2 min, four acts) to a WAV.
Usage: python melody.py out.wav
"""
import sys, wave
import numpy as np

SR = 44100
BPM = 72
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(7)


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def piano(m, dur, vel):
    """Soft additive piano-ish tone with hammer attack and per-harmonic decay."""
    f = midi_hz(m)
    length = dur + 2.5
    t = np.arange(int(length * SR)) / SR
    out = np.zeros_like(t)
    for k in range(1, 8):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000:
            break
        amp = (1 / k ** 1.6) * (0.6 if k == 2 else 1.0)
        dec = (0.9 + 0.5 * k) * (1 + (m - 60) / 60)
        out += amp * np.exp(-dec * t) * np.sin(2 * np.pi * fk * t + rng.random())
    att = np.minimum(1, t / 0.006)
    # damper: release after note duration
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) * 6))
    return out * att * rel * vel


# Chord voicings (left hand, midi)
CH = {
    "C": [48, 55, 64], "Am": [45, 52, 60], "F": [41, 48, 57], "G": [43, 50, 59],
    "Em": [40, 47, 55], "Dm": [38, 45, 53], "Cadd9": [48, 55, 62, 64],
    "Fmaj7": [41, 48, 52, 57], "G/B": [47, 50, 55],
}

# Right-hand phrases: list of (beat, midi, beats)
P = {
    "intro": [],
    "a1": [(0, 76, 1.5), (1.5, 74, .5), (2, 72, 2)],
    "a2": [(0, 72, 1), (1, 74, 1), (2, 76, 1), (3, 79, 1)],
    "a3": [(0, 77, 1.5), (1.5, 76, .5), (2, 72, 1), (3, 69, 1)],
    "a4": [(0, 74, 3), (3, 71, 1)],
    "b1": [(0, 79, 1), (1, 81, .5), (1.5, 79, .5), (2, 76, 1), (3, 74, 1)],
    "b2": [(0, 76, 1.5), (1.5, 79, .5), (2, 81, 2)],
    "b3": [(0, 81, 1), (1, 79, 1), (2, 76, .5), (2.5, 74, .5), (3, 72, 1)],
    "b4": [(0, 74, 2), (2, 76, 2)],
    "c1": [(0, 72, 2), (2, 71, 1), (3, 69, 1)],
    "c2": [(0, 69, 3)],
    "c3": [(0, 65, 1), (1, 69, 1), (2, 72, 2)],
    "c4": [(0, 71, 2), (2, 67, 2)],
    "d1": [(0, 84, 1.5), (1.5, 83, .5), (2, 81, 1), (3, 79, 1)],
    "d2": [(0, 79, 1), (1, 81, 1), (2, 83, 1), (3, 86, 1)],
    "d3": [(0, 84, 3), (3, 79, 1)],
    "d4": [(0, 81, 1.5), (1.5, 79, .5), (2, 76, 2)],
    "end": [(0, 76, 1), (1, 79, 1), (2, 84, 2)],
    "end2": [(0, 88, 4)],
}

# (chord, phrase, left-hand style, dynamics)
bars = []
# Act 1: Meeting (gentle, sparse)
bars += [("Cadd9", "intro", "arp", .45), ("Am", "intro", "arp", .45)]
bars += [("C", "a1", "arp", .5), ("Am", "a2", "arp", .5), ("F", "a3", "arp", .5), ("G", "a4", "arp", .5)]
bars += [("C", "a1", "arp", .52), ("Am", "a2", "arp", .52), ("Fmaj7", "c4", "arp", .5)]
# Act 2: Growing affection (warmer, more motion)
bars += [("F", "b1", "arp8", .58), ("G", "b2", "arp8", .6), ("Em", "b3", "arp8", .6), ("Am", "b4", "arp8", .6)]
bars += [("F", "b1", "arp8", .62), ("G", "b2", "arp8", .62), ("G", "a4", "arp", .52)]
# Act 3: Separation (minor, sparse, quiet)
bars += [("Am", "c1", "block", .5), ("F", "c2", "block", .48), ("Dm", "c3", "block", .48), ("Em", "c4", "block", .48)]
bars += [("Am", "c2", "block", .46), ("F", "intro", "block", .46), ("Dm", "c3", "block", .46), ("G", "intro", "arp", .48)]
# Act 4: Reunion (full, higher, hopeful)
bars += [("F", "d1", "arp8", .62), ("G", "d2", "arp8", .66), ("C", "d3", "arp8", .68), ("Am", "d4", "arp8", .66)]
bars += [("F", "d1", "arp8", .7), ("G", "d2", "arp8", .7), ("Em", "d4", "arp8", .66), ("Am", "b4", "arp8", .62), ("Fmaj7", "a3", "arp", .58)]
# Outro
bars += [("G/B", "a4", "arp", .5), ("Cadd9", "end", "arp", .48), ("Cadd9", "end2", "block", .55)]

total = len(bars) * BAR + 0.4
L = np.zeros(int(total * SR))
R = np.zeros_like(L)


def place(m, start, dur, vel, pan):
    s = piano(m, dur, vel)
    i = int(start * SR)
    n = min(len(s), len(L) - i)
    L[i:i + n] += s[:n] * (1 - pan) ** .5
    R[i:i + n] += s[:n] * (pan) ** .5


for bi, (ch, ph, lh, dyn) in enumerate(bars):
    t0 = bi * BAR
    notes = CH[ch]
    if lh == "arp":
        seq = (notes + [notes[1] + 12])[:4]
        for j, m in enumerate(seq):
            place(m, t0 + j * BEAT, BEAT * 1.8, dyn * .32, .4)
    elif lh == "arp8":
        seq = [notes[0], notes[1], notes[2], notes[1] + 12, notes[2], notes[1], notes[2], notes[1]]
        for j, m in enumerate(seq):
            place(m, t0 + j * BEAT / 2, BEAT, dyn * (.32 if j == 0 else .24), .4)
    elif lh == "block":
        for j, m in enumerate(notes):
            place(m, t0 + j * 0.03, BAR * .95, dyn * .3, .4)
        place(notes[1] + 12, t0 + 2 * BEAT, BEAT * 1.8, dyn * .22, .45)
        place(notes[2], t0 + 3 * BEAT, BEAT * 1.8, dyn * .2, .45)
    for b, m, d in P[ph]:
        jit = rng.normal(0, .008)
        place(m, t0 + b * BEAT + abs(jit), d * BEAT * 1.05, dyn * .55, .6)

# Simple reverb: convolve with a short exponentially decaying stereo IR
ir_len = int(2.2 * SR)
tt = np.arange(ir_len) / SR
env = np.exp(-tt * 3.0)
irL = rng.standard_normal(ir_len) * env
irR = rng.standard_normal(ir_len) * env
irL[:int(.02 * SR)] = 0
irR[:int(.025 * SR)] = 0
n = len(L) + ir_len
N = 1 << (n - 1).bit_length()
wetL = np.fft.irfft(np.fft.rfft(L, N) * np.fft.rfft(irL, N), N)[:len(L)]
wetR = np.fft.irfft(np.fft.rfft(R, N) * np.fft.rfft(irR, N), N)[:len(R)]
wetL *= np.abs(L).max() / (np.abs(wetL).max() + 1e-9) * .35
wetR *= np.abs(R).max() / (np.abs(wetR).max() + 1e-9) * .35
L, R = L + wetL, R + wetR

# Fade in/out, normalise to -1 dBFS peak
fade_in = int(0.2 * SR)
L[:fade_in] *= np.linspace(0, 1, fade_in)
R[:fade_in] *= np.linspace(0, 1, fade_in)
fo = int(1.2 * SR)
L[-fo:] *= np.linspace(1, 0, fo)
R[-fo:] *= np.linspace(1, 0, fo)
peak = max(np.abs(L).max(), np.abs(R).max())
g = 10 ** (-1 / 20) / peak
st = np.stack([L * g, R * g], 1)
pcm = (np.clip(st, -1, 1) * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"{len(bars)} bars, {total:.1f}s, act boundaries at "
      f"{9*BAR:.1f}/{16*BAR:.1f}/{24*BAR:.1f}/{33*BAR:.1f}s")
