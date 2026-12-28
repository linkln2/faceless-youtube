#!/usr/bin/env python3
"""Export the internally generated SFX (from the v009 / v011 generator formulas) as single one-shot WAVs
into shared/sfx/<category>/int-*.wav, and register them in shared/sfx/sfx.csv.

These are placeholders until licensed SFX are collected. The original generator scripts are not modified or imported.
Only files named int-*.wav and only rows written by this exporter (generator column) are replaced; any other rows and
files in shared/sfx are kept as they are.

Levels: every one-shot is peak-normalised to -3 dBFS (no clipping, 24-bit). Relative loudness between sounds is handled
by default_gain_db, taken from the v011 mix (impact 0.9, whoosh 0.28/0.45, pop 0.35 relative gains), so the builder
reproduces the v011 balance when placing them.

Run: ~/.venvs/shortkit/bin/python scripts/export-sfx-library.py
"""
import csv, os, sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import paths, synth as S  # noqa: E402
from shortkit.library import SFX_FIELDS  # noqa: E402

GEN = "scripts/export-sfx-library.py"
LICENCE = "internal-generated (original numpy synthesis, no third-party samples; owned)"
PEAK_DB = -3.0


def mono_to_stereo(x):
    return np.stack([x, x], 1)


def build():
    """(category, name, signal, sync_s, default_gain_db, origin, notes)."""
    out = []
    for i, seed in enumerate((101, 102, 103), 1):
        x = S.whoosh(np.random.default_rng(seed), .30)
        out.append(("whoosh", f"int-whoosh-short-{i:02}", x, .165, -16.0, "v011-synth-phonk.py whoosh (.30 s)",
                    "on every cut; sync = swell peak"))
    for i, seed in enumerate((201, 202), 1):
        x = S.whoosh(np.random.default_rng(seed), .36)
        out.append(("whoosh", f"int-whoosh-long-{i:02}", x, .195, -14.0, "v009-synth-dynamic.py whoosh (.36 s)",
                    "section cuts, bigger moves; sync = swell peak"))
    out.append(("impact", "int-sub-impact-01", S.sub_impact(), 0.0, -6.0, "v009/v011 sub impact",
                "section hits, reveals"))
    rng = np.random.default_rng(301)
    snap = S.sub_impact(); snap[: int(.15 * S.SR)] += S.noise(rng, .15, .0005, .025, 3) * .35 / .9
    out.append(("impact", "int-sub-impact-snap-01", snap, 0.0, -6.0, "v009-synth-dynamic.py sub impact + noise snap",
                "hook / drop hits"))
    rng = np.random.default_rng(302)
    hit = np.zeros(int(1.6 * S.SR))
    for x, g in ((S.b808(33, 1.0, -.5), .7), (S.punch(), .8), (S.crash(rng), .45)):
        hit[: len(x)] += x * g
    out.append(("impact", "int-end-hit-808-01", hit, 0.0, -6.0, "v011-synth-phonk.py end hit (808 + punch + crash)",
                "final word / end card"))
    out.append(("impact", "int-crash-01", S.crash(np.random.default_rng(303)), 0.0, -12.0, "v011-synth-phonk.py crash",
                "cymbal on a downbeat / drop"))
    out.append(("riser", "int-noise-riser-0.9s", S.noise_riser(np.random.default_rng(401), .9), .9, -12.0,
                "v011-synth-phonk.py noise riser", "into a drop; sync = end of the riser"))
    out.append(("riser", "int-sweep-riser-1.5s", S.sweep_riser(np.random.default_rng(402), 1.5), 1.5, -12.0,
                "v009-synth-dynamic.py riser", "longer build; sync = end of the riser"))
    out.append(("pop", "int-pop-blip-01", S.pop2(), 0.0, -14.0, "v011-synth-phonk.py pop", "labels, caption pops"))
    spark = np.zeros(int(.42 * S.SR))
    p = S.tone(900, .12, (1, .3), at=.001, d=.03) + S.tone(1350, .12, (1,), at=.001, d=.025)
    spark[: len(p)] += p * .42
    for i, m in enumerate((88, 91, 96)):
        b = S.bell(S.hz(m), .3, .1); a = int((.04 + i * .04) * S.SR); spark[a:a + len(b)] += b * .12
    out.append(("pop", "int-pop-sparkle-01", spark, 0.0, -14.0, "v009-synth-dynamic.py pop + sparkle",
                "clues, key phrases (cute styles)"))
    chime = np.zeros(int(1.95 * S.SR))
    for i, m in enumerate((84, 88, 91, 96)):
        b = S.bell(S.hz(m), 1.6, .6); a = int(i * .09 * S.SR); chime[a:a + len(b)] += b * .18
    out.append(("pop", "int-chime-outro-01", chime, 0.0, -14.0, "v009-synth-dynamic.py closing chime",
                "outro / CTA"))
    out.append(("transition", "int-tape-stop-01", S.tape_stop_tone(), 0.0, -14.0, "v009-synth-dynamic.py tape-stop tone",
                "starts at the stop moment"))
    out.append(("transition", "int-elec-click-01", elec_click(np.random.default_rng(501)), 0.0, -8.0,
                "breaker clunk: sub thump + switch click + mains buzz cut short",
                "lights-out / blackout moment; sync = the click"))
    for dur in (0.4, 0.8):
        out.append(("riser", f"int-reverse-riser-{dur}s", reverse_riser(np.random.default_rng(600 + int(dur * 10)), dur), dur,
                    -10.0, "time-reversed cymbal + noise swell", "into a drop out of silence; sync = end of the swell"))
        out.append(("riser", f"int-reverse-chime-{dur}s", reverse_chime(dur), dur, -10.0,
                    "time-reversed bell chord (tonal, no noise)", "kawaii drop out of silence; sync = end of the swell"))
    return out


def reverse_chime(dur):
    """A bright bell chord (C major add 9) played backwards: swells into the drop, no noise at all."""
    n = int(dur * S.SR)
    x = np.zeros(int(1.2 * S.SR))
    for i, m in enumerate((84, 88, 91, 86, 96)):
        b = S.bell(S.hz(m), 1.2, .5)
        x[: len(b)] += b * (.25 if i < 4 else .15)
    x = x[::-1][-n:]
    x[-int(.004 * S.SR):] *= np.linspace(1, 0, int(.004 * S.SR))
    return x


def elec_click(rng):
    """Lights-out 'clunk': a dull sub thump, a sharp switch click on top, and a 50 Hz mains buzz that dies in ~90 ms."""
    n = int(.25 * S.SR); t = np.arange(n) / S.SR
    thump = np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 60)) / S.SR) * S.env(n, .0005, .03)
    click = np.diff(np.concatenate([[0], rng.standard_normal(n)])) * S.env(n, .0001, .002) * .9
    buzz = np.sign(np.sin(2 * np.pi * 50 * t)) * np.sin(2 * np.pi * 100 * t) * S.env(n, .002, .03) * .25
    return thump + click + buzz


def reverse_riser(rng, dur):
    """Reverse cymbal: a crash tail played backwards plus a rising noise swell, peaking at the very end (sync = dur)."""
    n = int(dur * S.SR)
    rev = S.crash(rng, dur, dur * .45)[::-1][:n]
    swell = np.linspace(0, 1, n) ** 3 * S.noise(rng, dur, .001, 10, 3)
    x = rev + .6 * swell
    x[-int(.004 * S.SR):] *= np.linspace(1, 0, int(.004 * S.SR))  # cut cleanly at the drop
    return x


def fade(x, ms=3):
    """Short fade-out so no file ends on a non-zero sample (no click). Attacks are kept exactly as generated."""
    n = min(len(x), int(ms / 1000 * S.SR))
    x = x.copy(); x[len(x) - n:] *= np.linspace(1, 0, n)
    return x


def main():
    rows = []
    for cat, name, x, sync, gain, origin, notes in build():
        x = fade(np.asarray(x, float))
        x = x / (np.abs(x).max() + 1e-12) * 10 ** (PEAK_DB / 20)
        d = os.path.join(paths.SFX_DIR, cat); os.makedirs(d, exist_ok=True)
        f = os.path.join(d, name + ".wav")
        sf.write(f, mono_to_stereo(x), S.SR, subtype="PCM_24")
        rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        rows.append({"file": f"{cat}/{name}.wav", "category": cat, "sync_s": f"{sync:.3f}",
                     "duration_s": f"{len(x) / S.SR:.3f}", "default_gain_db": f"{gain:.1f}",
                     "source": f"internal ({origin})", "licence": LICENCE, "generator": GEN,
                     "notes": f"placeholder; peak {PEAK_DB:.0f} dBFS, RMS {rms:.1f} dBFS; {notes}"})
    keep = []
    if os.path.exists(paths.SFX_CSV):
        with open(paths.SFX_CSV, newline="") as fh:
            keep = [r for r in csv.DictReader(fh) if r.get("generator") != GEN and r.get("file")]
    with open(paths.SFX_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=SFX_FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(keep + rows)
    for r in rows:
        print(f"{r['file']:42} {r['duration_s']:>6} s  sync {r['sync_s']}  gain {r['default_gain_db']:>6} dB")
    print(f"{len(rows)} internal SFX written; {len(keep)} other rows kept in {paths.rel(paths.SFX_CSV)}")


if __name__ == "__main__":
    main()
