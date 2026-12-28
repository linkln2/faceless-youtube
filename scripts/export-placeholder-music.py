#!/usr/bin/env python3
"""Placeholder library track until licensed music arrives: shared/music/tracks/int-phonk-groove-120bpm.wav.

The v011 phonk groove (scripts/v011-synth-phonk.py formulas: saturated 808 with glide, syncopated kick, cowbell riff,
claps on 2 and 4, 16th hats, sidechain pump) rendered as a plain 64 s track: no ducking, no video-specific stops.
120 BPM, 32 bars, downbeat at 0.0 s:
  bars 1-4    intro (hats, claps, cowbell, no kick/808)
  bars 5-12   drop 1 at 8.0 s
  bars 13-16  lift (riff B, octave cowbells)
  bars 17-20  breakdown (cowbell + hats), noise riser into
  bars 21-32  drop 2 at 40.0 s, lift from bar 25, end hit at 64.0 s
Registered in shared/music/tracks.csv as style energetic-phonk (internal, owned). Replace with real tracks when ready.

Run: ~/.venvs/shortkit/bin/python scripts/export-placeholder-music.py
"""
import csv, os, sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import paths, synth as S  # noqa: E402
from shortkit.library import MUSIC_FIELDS  # noqa: E402

NAME = "int-phonk-groove-120bpm.wav"
BEAT, BARS = 0.5, 32
S16 = BEAT / 4
TOTAL = BARS * 4 * BEAT
END = TOTAL + 1.6
N = int(END * S.SR)
KICKS = [0, 3, 6, 10, 11, 14]
BASS = [(0, 33, .4, 0), (6, 33, .3, 0), (10, 36, .25, 0), (14, 31, .35, 1)]
RIFF = [(0, 69), (2, 72), (3, 69), (6, 76), (8, 74), (10, 72), (11, 69), (14, 67)]
RIFF_B = [(0, 69), (2, 72), (3, 69), (6, 79), (8, 76), (10, 74), (11, 72), (12, 69), (14, 72)]


def render():
    rng = np.random.default_rng(31)
    drums, bass, top = S.stereo(N), S.stereo(N), S.stereo(N)
    side = np.ones(N)

    def bar(t0, full=True, lift=False, roll=False, claps=True):
        if full:
            for st in KICKS:
                S.add(drums, S.punch(), t0 + st * S16, .7)
                a = int((t0 + st * S16) * S.SR); n = min(int(.18 * S.SR), N - a)
                side[a:a + n] = np.minimum(side[a:a + n], 1 - .55 * np.exp(-np.arange(n) / S.SR / .06))
            for st, m, d, g in BASS:
                S.add(bass, S.b808(m, d, g), t0 + st * S16, .55)
        if claps:
            for st in (4, 12):
                S.add(drums, S.clap(rng), t0 + st * S16, .55)
        for st in range(16):
            S.add(drums, S.hat(rng, .02 if st % 4 == 2 else .01), t0 + st * S16, .22 if st % 2 else .12, pan=.3)
        if roll:
            for k in range(8):
                S.add(drums, S.hat(rng, .008), t0 + 3 * BEAT + k * S16 / 2, .2 + .03 * k, pan=-.2)
        for st, m in (RIFF_B if lift else RIFF):
            S.add(top, S.cowbell(m), t0 + st * S16, .5, pan=-.15)
            if lift:
                S.add(top, S.cowbell(m + 12, .05), t0 + st * S16, .22, pan=.25)

    for b in range(BARS):
        t0 = b * 2.0
        if b < 4:
            bar(t0, full=False, roll=b == 3)
        elif b < 12:
            bar(t0, roll=b in (7, 11))
        elif b < 16:
            bar(t0, lift=True, roll=b == 15)
        elif b < 20:
            bar(t0, full=False, claps=b >= 18, roll=b == 19)
        else:
            bar(t0, lift=b >= 24, roll=b in (23, 27, 31))
    music = drums + (bass + top) * side[:, None]
    for c in (8.0, 40.0):
        S.add(music, S.crash(rng), c, .45)
        S.add(music, S.noise_riser(rng, 1.5), c - 1.5, .3)
    e = int(TOTAL * S.SR); music[e:] = 0
    S.add(music, S.b808(33, 1.0, -.5), TOTAL, .7); S.add(music, S.punch(), TOTAL, .8); S.add(music, S.crash(rng), TOTAL, .45)
    music[: int(.004 * S.SR)] *= np.linspace(0, 1, int(.004 * S.SR))[:, None]
    music[-int(.05 * S.SR):] *= np.linspace(1, 0, int(.05 * S.SR))[:, None]
    return music / (np.abs(music).max() + 1e-12) * 10 ** (-1.0 / 20)


def main():
    os.makedirs(paths.MUSIC_TRACKS, exist_ok=True)
    out = os.path.join(paths.MUSIC_TRACKS, NAME)
    sf.write(out, render(), S.SR, subtype="PCM_24")
    row = {"file": NAME, "title": "Phonk groove 120 (placeholder)", "artist": "internal",
           "source": "internal: scripts/export-placeholder-music.py (v011-synth-phonk.py formulas)",
           "licence": "internal-generated (original numpy synthesis, no third-party samples; owned)",
           "platforms": "all", "monetization": "yes", "attribution": "", "style": "energetic-phonk",
           "bpm": "120", "downbeat_s": "0.0", "drop_s": "8.0",
           "notes": "placeholder; second drop 40.0 s; breakdown 32-40 s; end hit 64.0 s"}
    rows = []
    if os.path.exists(paths.MUSIC_CSV):
        with open(paths.MUSIC_CSV, newline="") as fh:
            rows = [r for r in csv.DictReader(fh) if r.get("file") and r["file"] != NAME]
    with open(paths.MUSIC_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=MUSIC_FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(rows + [row])
    print(f"wrote {paths.rel(out)} ({END:.1f} s) and its tracks.csv row; {len(rows)} other rows kept")


if __name__ == "__main__":
    main()
