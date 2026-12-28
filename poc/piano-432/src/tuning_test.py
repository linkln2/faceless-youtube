"""Render isolated test notes at A4=440 (no bend) and A4=432 (pitch bend) and measure fundamentals.

Usage: python tuning_test.py [salamander|osiris ...]   -> writes qc/tuning_<inst>.json
"""
import json
import sys

import numpy as np
import soundfile as sf

from common import ROOT, SR, INSTRUMENTS, bend_value, bend_to_cents, offset_cents, render
from midiio import write_midi

TEST_NOTES = [45, 57, 61, 65, 69, 73, 81]  # A2 A3 Db4 F4 A4 Db5 A5
NOTE_LEN, GAP = 4.0, 1.0
QC = ROOT / "qc"
TMP = QC / "tuning_tmp"


def measure_f0(x, t0, expected):
    a, b = int((t0 + 0.4) * SR), int((t0 + 3.4) * SR)
    seg = x[a:b] * np.hanning(b - a)
    n = 1 << 22  # heavy zero padding -> 0.011 Hz bins
    spec = np.abs(np.fft.rfft(seg, n))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    lo, hi = expected * 2 ** (-80 / 1200), expected * 2 ** (80 / 1200)
    idx = np.where((freqs > lo) & (freqs < hi))[0]
    k = idx[np.argmax(spec[idx])]
    y0, y1, y2 = np.log(spec[k - 1:k + 2] + 1e-12)
    d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    return float(freqs[k] + d * (freqs[1] - freqs[0]))


def run(inst, a4=432.0):
    TMP.mkdir(parents=True, exist_ok=True)
    notes = [(i * (NOTE_LEN + GAP), i * (NOTE_LEN + GAP) + NOTE_LEN, p, 70) for i, p in enumerate(TEST_NOTES)]
    end = len(TEST_NOTES) * (NOTE_LEN + GAP) + 1
    ks = INSTRUMENTS[inst]["keyswitch"]
    out = {"instrument": inst, "target_a4": a4, "target_offset_cents": offset_cents(a4),
           "bend_value": bend_value(a4), "bend_cents": bend_to_cents(bend_value(a4)), "notes": []}
    audio = {}
    for label, bend in (("440", 0), ("432", bend_value(a4))):
        mid, wav = TMP / f"{inst}_{label}.mid", TMP / f"{inst}_{label}.wav"
        write_midi(mid, notes, bend=bend, keyswitch=ks, end_time=end)
        render(inst, mid, wav, TMP / f"{inst}_{label}.log")
        x, sr = sf.read(wav)
        assert sr == SR
        audio[label] = x.mean(axis=1) if x.ndim > 1 else x
    for i, p in enumerate(TEST_NOTES):
        t0 = i * (NOTE_LEN + GAP)
        et440 = 440 * 2 ** ((p - 69) / 12)
        f440 = measure_f0(audio["440"], t0, et440)
        f432 = measure_f0(audio["432"], t0, et440 * a4 / 440)
        out["notes"].append({
            "midi": p, "et_440": et440, "et_target": et440 * a4 / 440,
            "measured_no_bend": f440, "sample_dev_cents": 1200 * np.log2(f440 / et440),
            "measured_bend": f432, "abs_dev_cents": 1200 * np.log2(f432 / (et440 * a4 / 440)),
            "shift_cents": 1200 * np.log2(f432 / f440),
            "shift_error_cents": 1200 * np.log2(f432 / f440) - offset_cents(a4),
        })
    (QC / f"tuning_{inst}.json").write_text(json.dumps(out, indent=1))
    print(f"\n{inst}: bend {out['bend_value']} = {out['bend_cents']:.4f} c (target {out['target_offset_cents']:.4f} c)")
    print(" note  ET@432   measured   abs dev c  sample dev@440 c  shift err c")
    for n in out["notes"]:
        print(f" {n['midi']:4d} {n['et_target']:8.3f} {n['measured_bend']:9.3f} {n['abs_dev_cents']:+9.2f} "
              f"{n['sample_dev_cents']:+14.2f} {n['shift_error_cents']:+11.3f}")
    return out


if __name__ == "__main__":
    for inst in sys.argv[1:] or ["salamander", "osiris"]:
        run(inst)
