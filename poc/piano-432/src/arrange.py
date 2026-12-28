"""Arrangements D/E/F of 'Winter Light' on top of the approved expressive Osiris Warm piano (version C).

D = piano + filtered pink noise
E = piano + soft horn trio
F = piano + horn trio + noise
plus C2 = piano with the same gentle reverb only (reference to isolate the added layers).

The piano is re-rendered from the unchanged MIDI file midi/piano432_C_expressive_osiris-warm.mid
(renders/piano432_C_* is not touched). Horns follow the piano's exact expressive tempo map.
python arrange.py -> renders/piano432_{C2,D,E,F}_*.wav, stems/F_*.wav, qc/arrange.json
"""
import json

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

import piece
from common import ROOT, SR, bend_value, bend_to_cents, render
from midiio import write_midi

A4 = 432.0
TARGET_LUFS = -22.0
TP_CEIL = -1.0
RAW = ROOT / "renders/raw"
STEMS = ROOT / "stems"

# ---------------------------------------------------------------------------------------------
# Horn trio part. Per bar (0-based): list of (voice, beat_in_bar, dur_beats, note).
# Voices: h1 top, h2 middle, h3 low. Range Eb3-Db4 (horn's mellow middle register, densely sampled,
# above the piano bass). Enters at bar 8 (second half of A); thins out after the climax.
n = piece.n
HORN = {
    7:  [("h1", 0, 4, "Ab3"), ("h3", 0, 4, "F3")],
    8:  [("h1", 0, 4, "Bb3"), ("h3", 0, 4, "Gb3")],
    9:  [("h1", 0, 4, "Bb3"), ("h3", 0, 4, "Gb3")],
    10: [("h1", 0, 2, "Db4"), ("h1", 2, 2, "C4"), ("h3", 0, 4, "Gb3")],
    11: [("h1", 0, 4, "Db4"), ("h2", 0, 4, "Bb3"), ("h3", 0, 4, "F3")],
    12: [("h1", 0, 4, "C4"), ("h2", 0, 4, "Ab3"), ("h3", 0, 4, "Eb3")],
    13: [("h1", 0, 4, "Db4"), ("h2", 0, 4, "Bb3"), ("h3", 0, 4, "F3")],
    14: [("h1", 0, 4, "Db4"), ("h2", 0, 4, "Bb3"), ("h3", 0, 4, "Gb3")],
    15: [("h1", 0, 2, "Db4"), ("h1", 2, 2, "C4"), ("h2", 0, 4, "Ab3"), ("h3", 0, 4, "Eb3")],
    16: [("h1", 0, 4, "Db4"), ("h2", 0, 4, "Bb3"), ("h3", 0, 4, "F3")],      # climax bar
    17: [("h1", 0, 4, "Db4"), ("h2", 0, 4, "Ab3"), ("h3", 0, 4, "F3")],
    18: [("h1", 0, 4, "Db4"), ("h3", 0, 4, "F3")],
    19: [("h1", 0, 4, "Bb3"), ("h3", 0, 4, "Gb3")],
    20: [("h1", 0, 4, "Ab3"), ("h3", 0, 4, "F3")],
    21: [("h1", 0, 4, "Bb3"), ("h3", 0, 4, "Gb3")],
    22: [("h3", 0, 4, "Gb3")],
    23: [("h3", 0, 4, "F3")],
    24: [("h3", 0, 4, "Bb3")],
    25: [("h3", 0, 4, "A3")],                                                # Bbb: the bittersweet turn
    26: [("h3", 0, 4, "Ab3")],                                               # resolves into the final chord
}
PAN = {"h1": 0.28, "h2": -0.05, "h3": -0.30}       # -1 left .. +1 right
MAX_TIE_BEATS = 8                                  # re-breathe after 2 bars (samples are 12-15 s long)


def horn_notes():
    """Merge same-voice, same-pitch consecutive notes into ties (max 2 bars)."""
    raw = []
    for bar, items in HORN.items():
        for v, st, d, nm in items:
            raw.append([v, 4 * bar + st, d, n(nm)])
    raw.sort(key=lambda x: (x[0], x[1]))
    merged = []
    for v, b, d, p in raw:
        last = merged[-1] if merged else None
        if last and last[0] == v and last[3] == p and abs(last[1] + last[2] - b) < 1e-9 and last[2] + d <= MAX_TIE_BEATS:
            last[2] += d
        else:
            merged.append([v, b, d, p])
    return merged


def perform_horns(t, t_rel):
    ev = {"h1": [], "h2": [], "h3": []}
    for v, b, d, p in horn_notes():
        T = piece.tension(b)
        vel = int(round(29 + 12 * T))               # 31..41: stays in the softest (pp) sample layer
        on = t(b) - 0.12                            # slow 0.9 s attack -> start a touch early
        off = t_rel if b + d >= piece.TOTAL_BEATS - 1e-9 else t(b + d) + 0.35   # overlapping hand-over
        ev[v].append((on, off, p, vel))
    return ev


# ---------------------------------------------------------------------------------------------
def lufs(x, meter):
    return meter.integrated_loudness(x)


def true_peak_db(x):
    return 20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-12)


def biquad_peak(f0, gain_db, q):
    """RBJ peaking EQ as an SOS row."""
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    alpha = np.sin(w) / (2 * q)
    b = np.array([1 + alpha * A, -2 * np.cos(w), 1 - alpha * A])
    a = np.array([1 + alpha / A, -2 * np.cos(w), 1 - alpha / A])
    return np.concatenate([b / a[0], a / a[0]])[None, :]


def filt(x, sos):
    return sosfilt(sos, x, axis=0)


def make_ir(seconds=3.2, rt60_low=2.4, rt60_high=0.9, predelay=0.028, seed=3):
    """Our own synthetic stereo hall IR: decorrelated noise, frequency-dependent exponential decay
    (dark tail), sparse early reflections. Generated here, so no third-party licence applies."""
    rng = np.random.default_rng(seed)
    N = int(seconds * SR)
    tt = np.arange(N) / SR
    bands = [(20, 300, rt60_low), (300, 1200, rt60_low * 0.85), (1200, 4000, (rt60_low + rt60_high) / 2),
             (4000, 12000, rt60_high)]
    ir = np.zeros((N, 2))
    for lo, hi, rt in bands:
        sos = butter(4, [lo, hi], "bandpass", fs=SR, output="sos")
        noise = sosfilt(sos, rng.normal(size=(N, 2)), axis=0)
        ir += noise * np.exp(-6.91 * tt / rt)[:, None]
    ir *= np.clip(tt / 0.03, 0, 1)[:, None] ** 2                    # soft onset of the diffuse tail
    for delay, g, side in ((0.011, 0.5, 0), (0.017, 0.45, 1), (0.023, 0.35, 0), (0.031, 0.3, 1)):
        ir[int(delay * SR), side] += g * np.abs(ir).max()
    pd = int(predelay * SR)
    ir = np.concatenate([np.zeros((pd, 2)), ir])[:N]
    ir /= np.sqrt(np.sum(ir ** 2) / 2)                              # unit energy per channel
    return ir


def reverb(x, ir, wet):
    y = np.stack([fftconvolve(x[:, 0], ir[:, 0])[:len(x)], fftconvolve(x[:, 1], ir[:, 1])[:len(x)]], axis=1)
    return x + wet * y


def pan_stereo(x, pos):
    """Balance-pan a stereo signal (equal power)."""
    a = (pos + 1) * np.pi / 4
    return np.stack([x[:, 0] * np.cos(a) * np.sqrt(2), x[:, 1] * np.sin(a) * np.sqrt(2)], axis=1)


def pink_noise(N, seed=11, corr=0.45):
    """Stereo pink (1/f) noise by spectral shaping; L/R partially correlated for a soft, wide image."""
    rng = np.random.default_rng(seed)
    f = np.fft.rfftfreq(N, 1 / SR)
    shape = np.where(f > 0, 1 / np.sqrt(np.maximum(f, 1.0)), 0)
    chans = []
    for _ in range(3):
        spec = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * shape
        chans.append(np.fft.irfft(spec, N))
    common, l, r = chans
    x = np.stack([np.sqrt(corr) * common + np.sqrt(1 - corr) * l, np.sqrt(corr) * common + np.sqrt(1 - corr) * r], axis=1)
    return x / np.sqrt(np.mean(x ** 2))


def smooth_env(times, values, length):
    tt = np.arange(length) / SR
    return np.interp(tt, times, values)


def main():
    meter = pyln.Meter(SR)
    RAW.mkdir(parents=True, exist_ok=True)
    STEMS.mkdir(exist_ok=True)
    notes, changes = piece.build_score()
    _, _, meta = piece.perform_expressive(notes, changes)
    t, t_rel = meta["beat_to_time"], meta["release_time"]

    # 1. piano: unchanged MIDI of version C, rendered to float
    pmid = ROOT / "midi/piano432_C_expressive_osiris-warm.mid"
    render("osiris", pmid, RAW / "C_piano.f32.wav", ROOT / "qc/render_arr_piano.log")
    piano, _ = sf.read(RAW / "C_piano.f32.wav", dtype="float64")

    # 2. horns: one render per voice (for ensemble panning), same tempo map, A4 = 432 via pitch bend
    hev = perform_horns(t, t_rel)
    bend = bend_value(A4, 0.0)
    horn_voices = {}
    for v, ev in hev.items():
        mid = ROOT / f"midi/horn_{v}.mid"
        write_midi(mid, ev, [], bend=bend, end_time=t_rel + 6)
        render("horn", mid, RAW / f"horn_{v}.f32.wav", ROOT / f"qc/render_horn_{v}.log")
        x, _ = sf.read(RAW / f"horn_{v}.f32.wav", dtype="float64")
        horn_voices[v] = x

    L = int((t_rel + 2.6) * SR)                       # common length: release + damper/reverb tail
    fit = lambda x: np.pad(x, ((0, max(0, L - len(x))), (0, 0)))[:L]
    piano = fit(piano)
    horns = sum(pan_stereo(fit(x), PAN[v]) for v, x in horn_voices.items())

    # 3. EQ
    piano = filt(piano, butter(2, 32, "highpass", fs=SR, output="sos"))
    horn_sos = np.vstack([butter(2, 120, "highpass", fs=SR, output="sos"),
                          butter(2, 3200, "lowpass", fs=SR, output="sos"),
                          biquad_peak(300, -2.5, 0.9)])              # keep the low-mids clear for the piano
    horns = filt(horns, horn_sos)

    # brass dynamic envelope following the tension curve (0 dB at the climax, about -6 dB in the coda)
    grid = np.arange(0, piece.TOTAL_BEATS + 0.25, 0.25)
    env_t = [t(b) for b in grid] + [t_rel + 3]
    env_db = [8.0 * (piece.tension(b) - 1.0) for b in grid] + [8.0 * (piece.tension(piece.TOTAL_BEATS) - 1.0)]
    horns *= 10 ** (smooth_env(env_t, env_db, L) / 20)[:, None]

    # 4. reverb (own IR): gentle on the piano, more on the horns so they sit behind it
    ir = make_ir()
    piano_w = reverb(piano, ir, wet=0.16)
    horns_w = reverb(horns, ir, wet=0.42)

    # 5. noise: pink, band-limited 70 Hz - 1.6 kHz (24 dB/oct), slow +-1 dB drift, faded in/out
    noise = pink_noise(L)
    noise = filt(noise, np.vstack([butter(4, 70, "highpass", fs=SR, output="sos"),
                                   butter(4, 1600, "lowpass", fs=SR, output="sos")]))
    rng = np.random.default_rng(5)
    drift_t = np.arange(0, L / SR + 20, 20.0)
    drift = smooth_env(drift_t, rng.uniform(-1, 1, len(drift_t)), L)
    fade = np.clip(np.arange(L) / SR / 8.0, 0, 1) * np.clip((L / SR - np.arange(L) / SR) / 6.0, 0, 1)
    noise *= (10 ** (drift / 20) * np.sin(fade * np.pi / 2) ** 2)[:, None]

    # 6. stem levels relative to the piano (integrated loudness)
    Lp = lufs(piano_w, meter)
    horns_w *= 10 ** ((Lp - 11.0 - lufs(horns_w, meter)) / 20)    # horns 11 LU under the piano overall
    noise *= 10 ** ((Lp - 30.0 - lufs(noise, meter)) / 20)         # noise 30 LU under: near the threshold

    mixes = {
        "C2_osiris_reverb-only": {"piano": piano_w},
        "D_osiris_soft-noise": {"piano": piano_w, "noise": noise},
        "E_osiris_warm-brass": {"piano": piano_w, "brass": horns_w},
        "F_osiris_brass-noise": {"piano": piano_w, "brass": horns_w, "noise": noise},
    }
    gains = {}
    for name, parts in mixes.items():
        g = TARGET_LUFS - lufs(sum(parts.values()), meter)
        gains[name] = g
    # one common rule: if any mix would exceed the true-peak ceiling at TARGET_LUFS, lower all equally
    over = max(true_peak_db(sum(p.values()) * 10 ** (gains[k] / 20)) for k, p in mixes.items()) - TP_CEIL
    shift = min(0.0, -over)
    info = {"bend": bend, "bend_cents": bend_to_cents(bend), "level_shift_db": shift, "mixes": [],
            "piano_lufs_raw": Lp, "horn_notes": len(horn_notes())}
    for name, parts in mixes.items():
        g = 10 ** ((gains[name] + shift) / 20)
        mix = sum(parts.values()) * g
        out = ROOT / f"renders/piano432_{name}.wav"
        sf.write(out, mix, SR, subtype="PCM_24")
        stem_l = {k: lufs(v * g, meter) if np.max(np.abs(v)) > 0 else None for k, v in parts.items()}
        info["mixes"].append({"name": name, "lufs": lufs(mix, meter), "true_peak": true_peak_db(mix),
                              "duration_s": len(mix) / SR, "stem_lufs": stem_l})
        if name.startswith("F_"):
            for k, v in parts.items():
                sf.write(STEMS / f"F_{k}.wav", v * g, SR, subtype="PCM_24")
        print(name, f"{lufs(mix, meter):.1f} LUFS  TP {true_peak_db(mix):.1f}", {k: round(x, 1) for k, x in stem_l.items()})
    (ROOT / "qc/arrange.json").write_text(json.dumps(info, indent=1, default=float))


if __name__ == "__main__":
    main()
