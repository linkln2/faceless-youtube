"""Build MIDI, render with sfizz, master to 24-bit WAV and collect QC data.

python build.py   -> midi/*.mid, renders/*.wav, qc/build.json
"""
import json

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

import piece
from common import ROOT, SR, INSTRUMENTS, bend_value, bend_to_cents, offset_cents, render
from midiio import write_midi

A4 = 432.0
TARGET_LUFS = -22.0  # common level for a fair A/B; the most dynamic version reaches -1 dBTP here
TP_CEIL = -1.0
VERSIONS = [  # (file stem, performance, instrument)
    ("piano432_A_basic_salamander", "basic", "salamander"),
    ("piano432_B_expressive_salamander", "expressive", "salamander"),
    ("piano432_C_expressive_osiris-warm", "expressive", "osiris"),
]


def true_peak_db(x):
    up = resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.max(np.abs(up)) + 1e-12)


def trim_tail(x, t_end, floor_db=-72.0):
    """Cut after the release tail falls below floor_db (50 ms frames), then a 150 ms fade."""
    frame = int(0.05 * SR)
    start = int(t_end * SR)
    mono = np.max(np.abs(x), axis=1)
    cut = len(x)
    for i in range(start, len(x) - frame, frame):
        if 20 * np.log10(mono[i:i + frame].max() + 1e-12) < floor_db:
            cut = i + frame
            break
    y = x[:cut].copy()
    fl = int(0.15 * SR)
    y[-fl:] *= np.linspace(1, 0, fl)[:, None] ** 2
    return y


def main():
    notes, changes = piece.build_score()
    perf = {"basic": piece.perform_basic(notes, changes), "expressive": piece.perform_expressive(notes, changes)}
    (ROOT / "midi").mkdir(exist_ok=True)
    (ROOT / "renders/raw").mkdir(parents=True, exist_ok=True)
    meter = pyln.Meter(SR)
    info = {"a4": A4, "offset_cents": offset_cents(A4), "versions": []}

    # notated score as a plain MIDI file (A4 = 440 reference, no bend) for inspection in any editor
    write_midi(ROOT / "midi/score_notated.mid", perf["basic"][0], perf["basic"][1], bend=0)

    for stem, pname, inst in VERSIONS:
        ev, ccs, meta = perf[pname]
        corr = -INSTRUMENTS[inst]["a4_dev_cents"]
        bend = bend_value(A4, corr)
        t_end = meta["beat_to_time"](piece.TOTAL_BEATS)
        mid = ROOT / f"midi/{stem}.mid"
        t_rel = meta["release_time"]
        write_midi(mid, ev, ccs, bend=bend, keyswitch=INSTRUMENTS[inst]["keyswitch"], end_time=t_rel + 6)
        raw = ROOT / f"renders/raw/{stem}.f32.wav"
        log = render(inst, mid, raw, ROOT / f"qc/render_{stem}.log")
        x, sr = sf.read(raw, dtype="float64")
        assert sr == SR and x.ndim == 2
        raw_peak = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
        raw_lufs = meter.integrated_loudness(x)
        y = trim_tail(x, t_rel)
        gain = TARGET_LUFS - meter.integrated_loudness(y)
        y = y * 10 ** (gain / 20)
        tp = true_peak_db(y)
        if tp > TP_CEIL:  # never limit; just lower the whole file
            y *= 10 ** ((TP_CEIL - tp) / 20)
            tp = true_peak_db(y)
        out = ROOT / f"renders/{stem}.wav"
        sf.write(out, y, SR, subtype="PCM_24")
        vel = [e[3] for e in ev]
        info["versions"].append({
            "stem": stem, "performance": pname, "instrument": inst, "bend": bend,
            "bend_cents": bend_to_cents(bend), "a4_correction_cents": corr,
            "expected_a4_hz": 440 * 2 ** ((bend_to_cents(bend) + INSTRUMENTS[inst]["a4_dev_cents"]) / 1200),
            "notes": len(ev), "vel_min": min(vel), "vel_max": max(vel), "vel_mean": float(np.mean(vel)),
            "vel_distinct": len(set(vel)), "pedal_events": sum(1 for c in ccs if c[1] == 64),
            "music_start_s": piece.LEAD_IN, "music_end_s": t_end, "file_s": len(y) / SR,
            "raw_peak_dbfs": raw_peak, "raw_lufs": raw_lufs, "gain_db": gain,
            "lufs": meter.integrated_loudness(y), "true_peak_dbtp": tp,
            "sample_peak_dbfs": 20 * np.log10(np.max(np.abs(y))),
            "clipped_samples_raw": int(np.sum(np.abs(x) >= 1.0)),
            "render_log_tail": log.strip().splitlines()[-4:],
        })
        print(f"{stem}: bend {bend} ({bend_to_cents(bend):.3f} c)  {len(y)/SR:.2f} s  "
              f"{meter.integrated_loudness(y):.1f} LUFS  TP {tp:.1f} dBTP  raw peak {raw_peak:.1f} dBFS")

    # timing facts
    tb, te = perf["basic"][2]["beat_to_time"], perf["expressive"][2]["beat_to_time"]
    tm = perf["expressive"][2]["tempo"]
    info["timing"] = {
        "bpm": piece.BPM, "bars": piece.BARS, "beats": piece.TOTAL_BEATS, "duration_s": piece.DURATION,
        "sections": [(nm, st, ln, tb(4 * st) - piece.LEAD_IN, te(4 * st) - piece.LEAD_IN) for nm, st, ln in piece.SECTIONS],
        "peak_beat": piece.PEAK_BEAT,
        "peak_basic_s": tb(piece.PEAK_BEAT) - piece.LEAD_IN, "peak_expr_s": te(piece.PEAK_BEAT) - piece.LEAD_IN,
        "end_basic_s": tb(piece.TOTAL_BEATS) - piece.LEAD_IN, "end_expr_s": te(piece.TOTAL_BEATS) - piece.LEAD_IN,
        "expr_scale": [tm["s1"], tm["s2"]],
        "expr_bpm_min": float(tm["bpm"].min()), "expr_bpm_max": float(tm["bpm"].max()),
        "expr_bpm_median": float(np.median(tm["bpm"])),
        "expr_bar_bpm": [float(np.mean(tm["bpm"][(tm["grid"] >= 4 * b) & (tm["grid"] < 4 * b + 4)])) for b in range(piece.BARS)],
    }
    (ROOT / "qc/build.json").write_text(json.dumps(info, indent=1, default=float))


if __name__ == "__main__":
    main()
