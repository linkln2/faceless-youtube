"""numpy sound primitives, copied from the v009/v011 generator scripts (same formulas, seeded RNG).

The original generator scripts run at import time and write files, so they must not be imported; this module is the
shared, side-effect-free copy. Used by export-sfx-library.py and export-placeholder-music.py.
"""
import numpy as np

SR = 48000


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(n, at, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(at, 1e-4)) * np.exp(-t / d)


def noise(rng, dur, at, d, smooth=1):
    n = int(dur * SR); x = rng.standard_normal(n)
    if smooth > 1:
        x = np.convolve(x, np.ones(smooth) / smooth, "same")
    return x * env(n, at, d)


def tone(f, dur, harm=(1, .4), at=.004, d=.2):
    t = np.arange(int(dur * SR)) / SR
    return sum(w * np.sin(2 * np.pi * f * (i + 1) * t) for i, w in enumerate(harm)) * env(len(t), at, d)


def bell(f, dur=.5, d=.22):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 9) * np.sin(2 * np.pi * f * 3.5 * t)) * env(len(t), .001, d)


def b808(m, dur=.45, glide=0.0):  # v011 phonk 808
    n = int(dur * SR); t = np.arange(n) / SR
    f = hz(m) * (1 + 2.5 * np.exp(-t * 40)) * 2 ** (glide * np.minimum(1, t / dur))
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, dur * .6) * 3.5) * .8


def punch():  # v011 clicky kick
    n = int(.12 * SR)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(60 + 240 * np.exp(-np.arange(n) / SR * 60)) / SR)) * env(n, .0005, .04)


def cowbell(m, d=.07):  # v011 cowbell riff voice
    n = int(.25 * SR); t = np.arange(n) / SR; f = hz(m)
    sq = lambda ff: np.sign(np.sin(2 * np.pi * ff * t))
    return np.convolve((sq(f) + .8 * sq(f * 1.48)) * env(n, .0008, d), [.5, .5], "same") * .35


def clap(rng):
    return (noise(rng, .25, .001, .07, 4) + .5 * np.concatenate([np.zeros(int(.012 * SR)), noise(rng, .238, .001, .05, 4)])) * .7


def hat(rng, d=.015):
    n = int(.06 * SR)
    return np.diff(rng.standard_normal(n + 1)) * env(n, .0005, d) * .5


def crash(rng, dur=1.6, d=.5):
    n = int(dur * SR)
    return np.diff(rng.standard_normal(n + 1)) * env(n, .002, d) * .35


def sub_impact(dur=.7):  # v009/v011 SFX: sub drop on section hits
    n = int(dur * SR)
    return np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-np.arange(n) / SR * 16)) / SR) * env(n, .001, .25)


def whoosh(rng, dur=.36):  # v009 (.36 s) / v011 (.3 s) SFX: band-limited noise swell, peak in the middle
    n = int(dur * SR); w = np.cumsum(rng.standard_normal(n)); w -= np.linspace(w[0], w[-1], n)
    w = np.diff(np.concatenate([[0], w])); w /= np.abs(w).max()
    return w * np.sin(np.linspace(0, np.pi, n)) ** 2


def sweep_riser(rng, dur=1.5):  # v009 riser: noise + rising sine sweep, swells to the end
    n = int(dur * SR); t = np.arange(n) / SR; r = (t / t[-1]) ** 2
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 1500 * r) / SR) * .25
    return (np.diff(np.concatenate([[0], rng.standard_normal(n)])) * .5 + sweep) * r


def noise_riser(rng, dur=.9):  # v011 riser into the final drop
    return np.linspace(0, 1, int(dur * SR)) ** 2 * noise(rng, dur, .001, 10, 2)


def pop2(dur=.12):  # v011 caption/label pop (900 + 1350 Hz blip)
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * 900 * t) + .5 * np.sin(2 * np.pi * 1350 * t)) * env(len(t), .001, .03)


def tape_stop_tone(dur=.5):  # v009 tape-stop 'wind-down'
    n = int(dur * SR)
    return np.sin(2 * np.pi * np.cumsum(420 * np.linspace(1, .15, n)) / SR) * env(n, .005, .25)


def stereo(n):
    return np.zeros((n, 2))


def add(buf, x, t, g=1.0, pan=0.0):
    """Mix mono x into stereo buf at time t (s), with gain and pan (-1..1). Same as the generator scripts."""
    i = int(round(t * SR))
    if i >= len(buf) or i + len(x) <= 0 or g == 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * g * (1 - pan)
    buf[i:j, 1] += x[: j - i] * g * (1 + pan)
