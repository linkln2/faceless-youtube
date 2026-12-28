"""Shared paths, tuning constants and the sfizz render wrapper for the 432 Hz piano PoC."""
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SFIZZ = ROOT / "tools/sfizz-1.2.3/build/library/bin/sfizz_render"  # native arm64 build, patched: 32-bit float WAV
INSTRUMENTS = {
    # Salamander: keyswitch C0 (MIDI 12) selects the "Natural" sample set (the SFZ default).
    # The alternative "Retuned" set measured ~3 c flat in the middle and ~11 c flat at A2 (qc/tuning_tmp).
    # a4_dev_cents = measured A4 of the raw samples relative to 440 Hz (src/tuning_test.py, no bend);
    # it is subtracted so that A4 itself sounds at exactly 432 Hz. The rest of the keyboard keeps the
    # instrument's own (stretched) piano tuning.
    "salamander": {"sfz": ROOT / "instruments/SalamanderGrandPiano/Salamander Grand Piano V3.sfz",
                   "keyswitch": 12, "a4_dev_cents": +0.79, "label": "Salamander Grand (Yamaha C5)"},
    "osiris": {"sfz": ROOT / "instruments/Osiris_Piano/Programs/02-warm.sfz",
               "keyswitch": None, "a4_dev_cents": +4.66, "label": "Osiris Piano, warm program"},
    # VSCO-2 CE French horn sustain via our own SFZ; every sample is pitch-corrected per region
    # (src/make_horn_sfz.py), so no extra A4 correction is needed.
    "horn": {"sfz": ROOT / "instruments/custom/horn_soft.sfz",
             "keyswitch": None, "a4_dev_cents": 0.0, "label": "VSCO-2 CE French horn sustain (soft SFZ)"},
}
SR = 48000

# Tuning. Neither SFZ exposes a global fine-tune that survives the per-region `tune=` opcodes
# (Salamander sets tune on every region), so the offset is applied with MIDI pitch bend.
# Default SFZ bend range is +/-200 cents and pitch-wheel resolution is 8192 steps per 200 cents
# (0.0244 cents per step).
BEND_RANGE_CENTS = 200.0


def offset_cents(a4_hz: float) -> float:
    return 1200.0 * math.log2(a4_hz / 440.0)


def bend_value(a4_hz: float, correction_cents: float = 0.0) -> int:
    c = offset_cents(a4_hz) + correction_cents
    return int(round(c / BEND_RANGE_CENTS * 8192))


def bend_to_cents(v: int) -> float:
    return v / 8192 * BEND_RANGE_CENTS


def render(instrument: str, midi_path: Path, wav_path: Path, log_path: Path | None = None) -> str:
    sfz = INSTRUMENTS[instrument]["sfz"]
    cmd = [str(SFIZZ), "--sfz", str(sfz), "--midi", str(midi_path), "--wav", str(wav_path),
           "-s", str(SR), "-q", "3", "-p", "256", "-v", "--use-eot"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    out = res.stdout + res.stderr
    if log_path:
        log_path.write_text(out)
    if res.returncode != 0:
        raise RuntimeError(f"sfizz_render failed ({res.returncode}):\n{out[-2000:]}")
    return out
