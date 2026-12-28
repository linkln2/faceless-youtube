import os, sys

import numpy as np
import pytest
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SR = 48000


def click_track(path, bpm, duration, offset=0.0, accent_every=4, accent_index=0, sr=SR, seed=0):
    """Click track: short decaying noise+tone bursts on every beat, louder (and lower) on bar starts."""
    rng = np.random.default_rng(seed)
    n = int(duration * sr)
    x = np.zeros(n)
    p = 60.0 / bpm
    k = 0
    t = offset
    while t < duration:
        a = int(t * sr)
        m = min(int(.06 * sr), n - a)
        tt = np.arange(m) / sr
        acc = (k % accent_every) == accent_index
        f = 120 if acc else 1800
        burst = (np.sin(2 * np.pi * f * tt) * (1.0 if acc else .45) + rng.standard_normal(m) * (.35 if acc else .2))
        x[a:a + m] += burst * np.exp(-tt / .015)
        k += 1
        t = offset + k * p
    x = x / np.abs(x).max() * .8
    sf.write(path, np.stack([x, x], 1), sr, subtype="PCM_16")
    return path


@pytest.fixture(autouse=True)
def isolated_beat_cache(tmp_path, monkeypatch):
    """Tests never read or write the real shared/music/.cache."""
    d = tmp_path / "default-beatcache"
    monkeypatch.setenv("SHORTKIT_BEAT_CACHE", str(d))
    return str(d)


@pytest.fixture
def tmp_cache(tmp_path):
    d = tmp_path / "beatcache"
    d.mkdir()
    return str(d)
