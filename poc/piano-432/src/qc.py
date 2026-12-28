"""Technical QC for the PoC renders -> qc/qc.json (report.md is written by hand from it)."""
import json

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, sosfilt

import piece
from build import VERSIONS
from common import ROOT, SR, INSTRUMENTS, bend_value, bend_to_cents, render
from midiio import write_midi
from tuning_test import measure_f0

A4 = 432.0
CAL_NOTES = [45, 57, 61, 69, 73, 81]


def calibrate(inst):
    """Isolated notes at the exact bend used in the piece."""
    bend = bend_value(A4, -INSTRUMENTS[inst]["a4_dev_cents"])
    tmp = ROOT / "qc/tuning_tmp"
    notes = [(i * 5.0, i * 5.0 + 4.0, p, 70) for i, p in enumerate(CAL_NOTES)]
    mid, wav = tmp / f"cal_{inst}.mid", tmp / f"cal_{inst}.wav"
    write_midi(mid, notes, bend=bend, keyswitch=INSTRUMENTS[inst]["keyswitch"], end_time=len(notes) * 5 + 1)
    render(inst, mid, wav)
    x, _ = sf.read(wav)
    x = x.mean(axis=1)
    rows = []
    for i, p in enumerate(CAL_NOTES):
        et = A4 * 2 ** ((p - 69) / 12)
        f = measure_f0(x, i * 5.0, et)
        rows.append({"midi": p, "et432": et, "measured": f, "dev_cents": 1200 * np.log2(f / et)})
    return {"bend": bend, "bend_cents": bend_to_cents(bend), "notes": rows}


def short_term_loudness(y, meter, win=3.0, hop=1.0):
    out = []
    for s in np.arange(0, len(y) / SR - win, hop):
        seg = y[int(s * SR):int((s + win) * SR)]
        L = meter.integrated_loudness(seg) if np.max(np.abs(seg)) > 1e-5 else -np.inf
        if np.isfinite(L):
            out.append(L)
    return np.array(out)


def click_scan(y, onsets):
    """Flag 2 ms frames whose >9 kHz energy jumps >24 dB above the median of the previous 100 ms,
    excluding frames within 40 ms after a note onset or pedal event (hammer/pedal noise is expected)."""
    sos = butter(4, 9000, "hp", fs=SR, output="sos")
    h = sosfilt(sos, y.mean(axis=1))
    fr = int(0.002 * SR)
    e = np.array([np.mean(h[i:i + fr] ** 2) for i in range(0, len(h) - fr, fr)]) + 1e-20
    db = 10 * np.log10(e)
    flags = []
    onsets = np.sort(np.array(onsets))
    for i in range(50, len(db)):
        ref = np.median(db[i - 50:i])
        if db[i] - ref > 24 and db[i] > -100:
            t = i * fr / SR
            k = np.searchsorted(onsets, t)
            near = (k > 0 and t - onsets[k - 1] < 0.040) or (k < len(onsets) and onsets[k] - t < 0.003)
            if not near:
                flags.append(round(t, 3))
    # merge flags closer than 20 ms
    merged = []
    for t in flags:
        if not merged or t - merged[-1] > 0.02:
            merged.append(t)
    return merged


def main():
    meter = pyln.Meter(SR)
    notes, changes = piece.build_score()
    perfs = {"basic": piece.perform_basic(notes, changes), "expressive": piece.perform_expressive(notes, changes)}
    out = {"calibration": {inst: calibrate(inst) for inst in INSTRUMENTS}, "renders": []}
    for stem, pname, inst in VERSIONS:
        ev, ccs, meta = perfs[pname]
        y, _ = sf.read(ROOT / f"renders/{stem}.wav")
        raw, _ = sf.read(ROOT / f"renders/raw/{stem}.f32.wav")
        info = sf.info(ROOT / f"renders/{stem}.wav")
        t = meta["beat_to_time"]
        # in-piece pitch: held Db5 (bar 24, beats 92-96) and Eb5 (bar 20, beats 76-79)
        held = []
        for beat, p in ((92, 73), (76, 75)):
            et = A4 * 2 ** ((p - 69) / 12)
            f = measure_f0(y.mean(axis=1), t(beat) - 0.4 + 0.05, et)
            held.append({"beat": beat, "midi": p, "et432": et, "measured": f,
                         "dev_cents": 1200 * np.log2(f / et)})
        tail = raw[int((meta["release_time"] + 4.5) * SR):]
        stl = short_term_loudness(y, meter)
        mono = y.mean(axis=1)
        spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) ** 2
        fr = np.fft.rfftfreq(len(mono), 1 / SR)
        onsets = [e[0] for e in ev] + [c[0] for c in ccs]
        out["renders"].append({
            "stem": stem, "format": f"{info.samplerate} Hz / {info.subtype} / {info.channels} ch",
            "duration_s": info.duration,
            "lufs": meter.integrated_loudness(y),
            "short_term_p10_p95": [float(np.percentile(stl, 10)), float(np.percentile(stl, 95))],
            "loudness_range_lu": float(np.percentile(stl, 95) - np.percentile(stl, 10)),
            "sample_peak_dbfs": float(20 * np.log10(np.abs(y).max())),
            "clipped_samples": int(np.sum(np.abs(raw) >= 1.0)),
            "held_note_pitch": held,
            "raw_tail_rms_dbfs": float(20 * np.log10(np.sqrt(np.mean(tail ** 2)) + 1e-12)) if len(tail) else None,
            "lead_in_rms_dbfs": float(20 * np.log10(np.sqrt(np.mean(y[:int(0.3 * SR)] ** 2)) + 1e-12)),
            "spectral_centroid_hz": float(np.sum(fr * spec) / np.sum(spec)),
            "energy_above_4k_pct": float(100 * spec[fr > 4000].sum() / spec.sum()),
            "energy_below_120_pct": float(100 * spec[fr < 120].sum() / spec.sum()),
            "suspect_clicks_s": click_scan(y, onsets),
            "dc_offset": float(np.mean(mono)),
        })
        r = out["renders"][-1]
        print(stem, r["format"], f"{r['duration_s']:.2f}s", f"{r['lufs']:.1f} LUFS", f"LRA~{r['loudness_range_lu']:.1f}",
              f"centroid {r['spectral_centroid_hz']:.0f} Hz", f">4k {r['energy_above_4k_pct']:.2f}%",
              f"tail {r['raw_tail_rms_dbfs']}", "clicks", r["suspect_clicks_s"][:10],
              "held", [round(h['dev_cents'], 2) for h in held])
    for inst, c in out["calibration"].items():
        print(inst, c["bend"], [(n["midi"], round(n["measured"], 3), round(n["dev_cents"], 2)) for n in c["notes"]])
    (ROOT / "qc/qc.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
