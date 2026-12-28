"""Build our own soft-horn SFZ on top of the unmodified VSCO-2 CE French horn sustain samples (CC0).

- slow attack / long release envelope (no brassy onsets)
- per-sample tuning correction: every sample's pitch is measured (zero-padded FFT, harmonics 1-4)
  and cancelled with region `tune=`, so A4 = 432 Hz then comes from the global pitch bend alone.
Writes instruments/custom/horn_soft.sfz and qc/horn_sample_tuning.json.
"""
import json
import re

import numpy as np
import soundfile as sf

from common import ROOT

SRC = ROOT / "instruments/VSCO-2-CE/FHornSus.sfz"
SAMPLES = ROOT / "instruments/VSCO-2-CE/Brass/F Horn/sus"
OUT = ROOT / "instruments/custom/horn_soft.sfz"


def regions():
    txt = SRC.read_text().replace("\r", "\n")
    out = []
    for block in txt.split("<region>")[1:]:
        kv = dict(re.findall(r"(\w+)=([^\s]+)", block))
        out.append(kv)
    return out


def measure(path, key):
    x, sr = sf.read(path)
    x = x.mean(axis=1) if x.ndim > 1 else x
    seg = x[int(0.6 * sr):int(min(len(x) / sr - 0.5, 6.0) * sr)]
    f_exp = 440 * 2 ** ((key - 69) / 12)
    # zero-padded FFT; peak of each of the first 4 harmonics (+-60 c window), parabolic interpolation,
    # amplitude-weighted mean of the per-harmonic estimates (brass is harmonic, so f_k = k*f0)
    nfft = 1 << 22
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
    fr = np.fft.rfftfreq(nfft, 1 / sr)
    ests, wts = [], []
    for k in range(1, 5):
        lo, hi = k * f_exp * 2 ** (-60 / 1200), k * f_exp * 2 ** (60 / 1200)
        idx = np.where((fr > lo) & (fr < hi))[0]
        i = idx[np.argmax(spec[idx])]
        y0, y1, y2 = np.log(spec[i - 1:i + 2] + 1e-12)
        d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
        ests.append(1200 * np.log2((fr[i] + d * (fr[1] - fr[0])) / k / f_exp))
        wts.append(spec[i])
    ests, wts = np.array(ests), np.array(wts)
    return float(np.sum(ests * wts) / np.sum(wts)), float(np.ptp(ests))


def main():
    regs = regions()
    lines = ["// Soft sustained French horn for the 432 Hz PoC.",
             "// Samples: VSCO-2 Community Edition (Versilian Studios), CC0 1.0 - unmodified, referenced in place.",
             "// Per-region tune= cancels each sample's measured pitch error (cents; FFT, harmonics 1-4).",
             "<control>", "default_path=../VSCO-2-CE/Brass/F Horn/sus/",
             "<global>", "ampeg_attack=0.9", "ampeg_attack_shape=-2", "ampeg_release=2.2", "ampeg_release_shape=2",
             "ampeg_dynamic=1", "<group>"]
    report = []
    for r in regs:
        key = int(r["pitch_keycenter"])
        dev, spread = measure(SAMPLES / r["sample"], key)
        tune = 0 if dev is None else -dev
        report.append({"sample": r["sample"], "key": key, "dev_cents": dev, "spread_cents": spread,
                       "lovel": int(r["lovel"]), "hivel": int(r["hivel"]), "tune": tune})
        lines += ["<region>", f"sample={r['sample']}", f"lokey={r['lokey']} hikey={r['hikey']} pitch_keycenter={key}",
                  f"lovel={r['lovel']} hivel={r['hivel']} volume={r.get('volume', 0)} tune={tune:.2f}"]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n")
    (ROOT / "qc/horn_sample_tuning.json").write_text(json.dumps(report, indent=1))
    for x in sorted(report, key=lambda r: (r["key"], r["lovel"])):
        print(f"{x['sample']:28s} key {x['key']} vel {x['lovel']:3d}-{x['hivel']:3d}  dev {x['dev_cents'] if x['dev_cents'] is None else round(x['dev_cents'], 1)} c  spread {x['spread_cents']:.1f}")


if __name__ == "__main__":
    main()
