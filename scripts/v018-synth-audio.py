#!/usr/bin/env python3
"""v018 cruise vlog: original background audio, numpy synthesis only (no samples, no downloads; owned).
Writes into videos/v018-cruis-ship/audio/:
  music-romantic-72bpm.wav  soft romantic bed: warm pad, gentle piano arpeggios, sparse melody, room reverb (~90 s)
  sea-waves-bed.wav         barely-there sea: slow swells of low surf + faint foam hiss, stereo (~90 s)
Run: ~/.venvs/shortkit/bin/python scripts/v018-synth-audio.py"""
import os
import numpy as np
import soundfile as sf

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', 'v018-cruis-ship', 'audio')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(18)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def adsr(n, a, d, s, r):
    e = np.ones(n) * s
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    e[:A] = np.linspace(0, 1, A, endpoint=False)
    e[A:A + D] = np.linspace(1, s, D, endpoint=False)[:max(0, min(D, n - A))]
    if R:
        e[-R:] *= np.linspace(1, 0, R)
    return e


def piano(m, dur, vel=1.0):
    """soft felt-piano-ish tone: few decaying partials, slight inharmonic shimmer"""
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.zeros(n)
    for k, (amp, dec) in enumerate([(1, 1.6), (.45, 1.1), (.22, .8), (.1, .55), (.05, .4)], 1):
        x += amp * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t / dec)
    att = np.minimum(1, t / .012)
    return x * att * vel * adsr(n, .001, .05, 1, .25)


def pad(ms, dur):
    """warm pad chord: detuned sines + soft 2nd/3rd harmonics, slow swell"""
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        f = hz(m)
        for det in (-.0035, 0, .0035):
            ph = rng.uniform(0, 2 * np.pi)
            x += np.sin(2 * np.pi * f * (1 + det) * t + ph) + .18 * np.sin(4 * np.pi * f * (1 + det) * t) + .05 * np.sin(6 * np.pi * f * t)
    lfo = 1 + .08 * np.sin(2 * np.pi * .18 * t)
    return x * lfo * adsr(n, 1.2, .5, .85, 1.4) / (3 * len(ms))


def add(buf, x, at, g=1.0, pan=0.0):
    i = int(at * SR); j = min(len(buf), i + len(x)); x = x[:j - i]
    buf[i:j, 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414
    buf[i:j, 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414


def reverb(buf, secs=2.6, mix=.32):
    n = int(secs * SR); t = np.arange(n) / SR
    out = np.zeros_like(buf)
    for c in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 6.9 / secs)
        ir = np.real(np.fft.irfft(np.fft.rfft(ir) * (1 / (1 + (np.fft.rfftfreq(n, 1 / SR) / 5000) ** 2))))  # darker tail
        ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
        L = 1 << int(np.ceil(np.log2(len(buf) + n)))
        wet = np.fft.irfft(np.fft.rfft(buf[:, c], L) * np.fft.rfft(ir, L), L)[:len(buf)]
        out[:, c] = buf[:, c] * (1 - mix) + wet * mix
    return out


def music(total=92.0, bpm=72):
    beat = 60 / bpm; bar = 4 * beat
    buf = np.zeros((int(total * SR) + SR * 4, 2))
    # D major: Dmaj9 - Bm7 - Gmaj7 - A6sus -> A ; voiced around the middle register
    prog = [([50, 57, 61, 64, 66], 38), ([47, 54, 57, 62, 66], 35), ([43, 50, 54, 59, 62], 31), ([45, 52, 57, 59, 61], 33)]
    arps = [[62, 66, 69, 73, 76, 73, 69, 66], [59, 62, 66, 69, 74, 69, 66, 62], [55, 59, 62, 66, 71, 66, 62, 59], [57, 61, 64, 69, 73, 69, 64, 61]]
    melody = {  # (bar index within 8-bar phrase, beat): midi  -- simple, singable line
        (0, 0): 78, (0, 2.5): 76, (1, 0): 74, (1, 2): 73, (2, 0): 71, (2, 1.5): 74, (2, 3): 76,
        (3, 0): 73, (4, 0): 78, (4, 2): 81, (5, 0): 78, (5, 2.5): 76, (6, 0): 74, (6, 2): 76, (7, 0): 73, (7, 2): 69}
    nbars = int(total / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        chord, root = prog[b % 4]
        add(buf, pad(chord, bar + 1.2), t0, .55)
        add(buf, np.sin(2 * np.pi * hz(root - 12) * np.arange(int(bar * SR)) / SR) * adsr(int(bar * SR), .3, .4, .7, .8), t0, .16)
        if b >= 2:                                 # arpeggio enters after the opening swell
            for k, m in enumerate(arps[b % 4]):
                v = .26 * (.85 + .3 * rng.random()) * (1.0 if k % 2 == 0 else .75)
                add(buf, piano(m, 1.8, v), t0 + k * beat / 2 + rng.normal(0, .006), 1.0, pan=-.25 + .5 * (k % 2))
        if 6 <= b < nbars - 3:                     # sparse melody over the middle
            for (pb, pbeat), m in melody.items():
                if pb == (b - 6) % 8:
                    add(buf, piano(m, 2.6, .34), t0 + pbeat * beat + rng.normal(0, .008), 1.0, pan=.1)
    buf = reverb(buf[:int(total * SR)])
    fade_in, fade_out = int(3.5 * SR), int(5 * SR)
    buf[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    buf[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    return buf


def shaped_noise(n, lo, hi, tilt=-1.0):
    """noise with a band-pass and spectral tilt (FFT shaping)"""
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    g = (f / 1000.0) ** (tilt / 2) / (1 + (lo / f) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, n)


def sea(total=92.0):
    n = int(total * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    # swell envelope: overlapping waves every 5-9 s, each a slow rise and longer wash-out
    for c in range(2):
        env = np.zeros(n); at = rng.uniform(0, 2)
        while at < total:
            rise, fall = rng.uniform(1.5, 2.6), rng.uniform(3.5, 5.5)
            i = int(at * SR); seg = np.concatenate([np.sin(np.linspace(0, np.pi / 2, int(rise * SR))) ** 2,
                                                    np.exp(-np.linspace(0, 4, int(fall * SR)))]) * rng.uniform(.6, 1)
            j = min(n, i + len(seg)); env[i:j] += seg[:j - i]; at += rng.uniform(5, 9)
        env = .25 + env
        low = shaped_noise(n, 60, 900, tilt=-1.2)                      # low surf rumble
        foam = shaped_noise(n, 1800, 7000, tilt=-.5)                   # foam hiss, follows the swell a bit later
        env_late = np.roll(env, int(.6 * SR))
        x = low / np.std(low) * env + .35 * foam / np.std(foam) * env_late ** 1.5
        out[:, c] = x
    out *= 10 ** (-24 / 20) / np.sqrt((out ** 2).mean())                # RMS -24 dBFS
    f = int(4 * SR); out[:f] *= np.linspace(0, 1, f)[:, None]; out[-f:] *= np.linspace(1, 0, f)[:, None]
    return out


def norm(x, rms_db, peak_db=-3.0):
    x = x * 10 ** (rms_db / 20) / np.sqrt((x ** 2).mean())
    pk = np.abs(x).max()
    return x * min(1, 10 ** (peak_db / 20) / pk)


m = norm(music(), -20.0)
sf.write(os.path.join(OUT, 'music-romantic-72bpm.wav'), m.astype(np.float32), SR, subtype='PCM_24')
s = norm(sea(), -24.0, -9.0)
sf.write(os.path.join(OUT, 'sea-waves-bed.wav'), s.astype(np.float32), SR, subtype='PCM_24')
print('wrote', OUT, 'music %.1fs sea %.1fs' % (len(m) / SR, len(s) / SR))
