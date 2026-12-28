"""Beat detection on the workspace's own generated tracks, whose tempo is known from their generator scripts.
Read-only: the tracks are analysed, never modified. Skipped when a file or aubio is missing."""
import os

import pytest

from shortkit import beats as B, paths

KNOWN = [  # (file, bpm and beat phase from the generator script, first downbeat if known)
    ("shared/music/tracks/int-phonk-groove-120bpm.wav", 120, 0.0, 0.0),
    ("videos/v011-club-girls-vs-housewife/audio/music-bed.wav", 120, 0.0, None),
    ("videos/v009-japanese-girls-if-she-is-single/audio/music-bed.wav", 100, 0.0, None),
    # v009-synth-dynamic.py: b0 = DROP1 - beat * ceil(DROP1 / beat), i.e. the drop at 5.0 s is on a beat
    ("videos/v009-japanese-girls-if-she-is-single/audio/music-bed-dynamic.wav", 118, 5.0 % (60 / 118), None),
    ("videos/v007-japanese-girls-attractive/audio/music-bed.wav", 122, 0.0, None),
    ("shared/music/korea-travel-montage-clean_31s.wav", 100, 4.8 % 0.6, None),  # rhythm starts at 4.8 s
]


@pytest.mark.skipif(not B.HAVE_AUBIO, reason="aubio not installed")
@pytest.mark.parametrize("rel,bpm,phase,downbeat", KNOWN, ids=[os.path.basename(k[0]) for k in KNOWN])
def test_known_tempo_and_phase(rel, bpm, phase, downbeat, tmp_cache):
    path = os.path.join(paths.ROOT, rel)
    if not os.path.exists(path):
        pytest.skip(f"{rel} not present")
    bm = B.analyze(path, cache_dir=tmp_cache)
    assert abs(bm.bpm - bpm) < 0.05, f"{rel}: detected {bm.bpm}"
    assert bm.confidence >= 0.8
    p = 60.0 / bpm
    err = (bm.beats[0] - phase) % p
    err = min(err, p - err)
    assert err < 0.015, f"{rel}: beat phase {bm.beats[0] % p:.3f} s, expected {phase % p:.3f} s"
    if downbeat is not None:
        assert abs(bm.downbeats[0] - downbeat) < 0.02
