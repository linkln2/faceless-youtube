"""Local placeholder score for v004 Yuki-Onna (~131 s): soft piano + quiet string pad, no samples.

Acts follow the narration timeline: hook 0-7 s, Act 1 storm 7-53 s (cold, A minor / in-scale colour),
Act 2 love 53-76 s (warm, F-C-G), Act 3 the telling 76-95 s (sparse, uneasy), Act 4 revelation 95-116 s
(swell), ending 116-131 s (sparse, fading).
Usage: python make_music.py out.wav
"""
import sys, wave
import numpy as np

SR = 44100
BPM = 66
BEAT = 60 / BPM
BAR = 4 * BEAT          # 3.636 s
rng = np.random.default_rng(11)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def piano(m, dur, vel):
    f = hz(m)
    t = np.arange(int((dur + 3.0) * SR)) / SR
    out = np.zeros_like(t)
    for k in range(1, 8):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 12000:
            break
        amp = (1 / k ** 1.7) * (0.6 if k == 2 else 1.0)
        dec = (0.8 + 0.45 * k) * (1 + (m - 60) / 60)
        out += amp * np.exp(-dec * t) * np.sin(2 * np.pi * fk * t + rng.random())
    att = np.minimum(1, t / 0.008)
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) * 5))
    return out * att * rel * vel


def pad(notes, dur, vel):
    """Slow-attack string-like pad: detuned sines with gentle vibrato."""
    t = np.arange(int((dur + 1.5) * SR)) / SR
    out = np.zeros_like(t)
    for m in notes:
        for det in (-0.06, 0.0, 0.07):
            f = hz(m + det)
            vib = 0.003 * np.sin(2 * np.pi * 5.0 * t)
            for k, a in ((1, 1.0), (2, 0.35), (3, 0.15)):
                out += a * np.sin(2 * np.pi * f * k * t * (1 + vib) + rng.random() * 6)
    env = np.minimum(1, t / 1.6) * np.where(t < dur, 1.0, np.exp(-(t - dur) * 2.5))
    return out * env * vel / (len(notes) * 3)


CH = {
    "Am": [45, 52, 60], "Fmaj7": [41, 48, 52, 57], "Dm": [38, 45, 53], "Esus": [40, 47, 57],
    "E": [40, 47, 56], "C": [48, 55, 64], "G": [43, 50, 59], "F": [41, 48, 57], "Em": [40, 47, 55],
    "Am9": [45, 52, 59, 60], "Bb": [46, 53, 62],
}
# Right-hand phrases (beat, midi, beats). A-minor "in-scale" colour (A Bb D E F) for the cold acts.
P = {
    "rest": [],
    "ice1": [(0, 76, 2), (2, 77, 1), (3, 76, 1)],
    "ice2": [(0, 74, 1.5), (1.5, 70, .5), (2, 69, 2)],
    "ice3": [(0, 81, 3), (3, 77, 1)],
    "ice4": [(0, 76, 4)],
    "sigh": [(1, 72, 1), (2, 71, 2)],
    "warm1": [(0, 72, 1), (1, 74, 1), (2, 76, 2)],
    "warm2": [(0, 79, 1.5), (1.5, 76, .5), (2, 74, 2)],
    "warm3": [(0, 77, 1), (1, 76, 1), (2, 74, 1), (3, 72, 1)],
    "warm4": [(0, 74, 3), (3, 71, 1)],
    "tell1": [(0, 69, 2), (2, 70, 2)],
    "tell2": [(0, 69, 4)],
    "rev1": [(0, 81, 1), (1, 82, 1), (2, 81, 1), (3, 77, 1)],
    "rev2": [(0, 76, 2), (2, 74, 2)],
    "rev3": [(0, 84, 2), (2, 82, 1), (3, 81, 1)],
    "rev4": [(0, 77, 4)],
    "end1": [(0, 76, 2), (2, 72, 2)],
    "end2": [(0, 69, 4)],
}
# (chord, phrase, left hand, dynamics, pad?)
bars = []
bars += [("Am", "rest", "block", .35, True), ("Fmaj7", "ice4", "block", .38, True)]                     # hook 0-7
bars += [("Am", "ice1", "arp", .42, True), ("Dm", "ice2", "arp", .42, True), ("Bb", "ice3", "arp", .44, True),
         ("Esus", "ice4", "arp", .44, True), ("Am", "ice1", "arp", .46, True), ("Fmaj7", "ice2", "arp", .46, True),
         ("Dm", "ice3", "block", .48, True), ("E", "sigh", "block", .46, True), ("Am", "ice4", "arp", .42, True),
         ("Bb", "ice2", "arp", .42, True), ("Am", "sigh", "block", .38, True), ("Esus", "rest", "block", .34, True)]  # act 1 7-51
bars += [("F", "warm1", "arp8", .5, False), ("C", "warm2", "arp8", .52, False), ("G", "warm3", "arp8", .54, False),
         ("Am", "warm4", "arp8", .54, False), ("F", "warm1", "arp8", .56, False), ("C", "warm2", "arp8", .56, False),
         ("G", "warm4", "arp", .5, False)]                                                                  # act 2 51-76
bars += [("Am", "tell1", "block", .4, True), ("Dm", "tell2", "block", .4, True), ("Bb", "rest", "block", .4, True),
         ("Esus", "tell2", "block", .42, True), ("E", "rest", "block", .44, True)]                           # act 3 76-95
bars += [("Am", "rev1", "arp8", .6, True), ("Fmaj7", "rev2", "arp8", .62, True), ("Dm", "rev3", "arp8", .66, True),
         ("Bb", "rev4", "arp8", .64, True), ("Am", "rev2", "arp", .56, True), ("Esus", "rev4", "block", .5, True)]  # act 4 95-116
bars += [("Am9", "end1", "arp", .4, True), ("Fmaj7", "end2", "arp", .36, True), ("Am", "rest", "block", .32, True),
         ("Am", "rest", "block", .3, True)]                                                                # ending 116-131

total = len(bars) * BAR + 1.0
L = np.zeros(int(total * SR))
R = np.zeros_like(L)


def place(sig, start, pan):
    i = int(start * SR)
    n = min(len(sig), len(L) - i)
    L[i:i + n] += sig[:n] * (1 - pan) ** .5
    R[i:i + n] += sig[:n] * pan ** .5


for bi, (ch, ph, lh, dyn, use_pad) in enumerate(bars):
    t0 = bi * BAR
    notes = CH[ch]
    if lh == "arp":
        seq = (notes + [notes[1] + 12])[:4]
        for j, m in enumerate(seq):
            place(piano(m, BEAT * 1.8, dyn * .3), t0 + j * BEAT, .42)
    elif lh == "arp8":
        seq = [notes[0], notes[1], notes[2], notes[1] + 12, notes[2], notes[1], notes[2], notes[1]]
        for j, m in enumerate(seq):
            place(piano(m, BEAT, dyn * (.3 if j == 0 else .22)), t0 + j * BEAT / 2, .42)
    else:
        for j, m in enumerate(notes):
            place(piano(m, BAR * .95, dyn * .28), t0 + j * 0.03, .42)
    if use_pad:
        place(pad([n + 12 for n in notes[:3]], BAR, dyn * .9), t0, .55)
    for b, m, d in P[ph]:
        place(piano(m, d * BEAT * 1.05, dyn * .55), t0 + b * BEAT + abs(rng.normal(0, .008)), .6)

ir_len = int(2.8 * SR)
tt = np.arange(ir_len) / SR
env = np.exp(-tt * 2.4)
irL = rng.standard_normal(ir_len) * env
irR = rng.standard_normal(ir_len) * env
irL[:int(.02 * SR)] = 0
irR[:int(.026 * SR)] = 0
N = 1 << (len(L) + ir_len - 1).bit_length()
wetL = np.fft.irfft(np.fft.rfft(L, N) * np.fft.rfft(irL, N), N)[:len(L)]
wetR = np.fft.irfft(np.fft.rfft(R, N) * np.fft.rfft(irR, N), N)[:len(R)]
wetL *= np.abs(L).max() / (np.abs(wetL).max() + 1e-9) * .42
wetR *= np.abs(R).max() / (np.abs(wetR).max() + 1e-9) * .42
L, R = L + wetL, R + wetR

fi = int(0.3 * SR)
L[:fi] *= np.linspace(0, 1, fi); R[:fi] *= np.linspace(0, 1, fi)
fo = int(3.0 * SR)
L[-fo:] *= np.linspace(1, 0, fo); R[-fo:] *= np.linspace(1, 0, fo)
g = 10 ** (-1 / 20) / max(np.abs(L).max(), np.abs(R).max())
pcm = (np.clip(np.stack([L * g, R * g], 1), -1, 1) * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"{len(bars)} bars, {total:.1f}s; acts at 0/{2*BAR:.1f}/{14*BAR:.1f}/{21*BAR:.1f}/{26*BAR:.1f}/{32*BAR:.1f}s")
