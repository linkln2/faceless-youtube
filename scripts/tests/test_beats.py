import os

import numpy as np
import pytest

from conftest import click_track
from shortkit import beats as B

needs_aubio = pytest.mark.skipif(not B.HAVE_AUBIO, reason="aubio not installed")


def nearest_err(grid, truth):
    g = np.asarray(grid)
    return max(np.abs(g - t).min() for t in truth)


@needs_aubio
@pytest.mark.parametrize("bpm,offset", [(120, 0.0), (128, 0.23), (100, 0.41), (140, 0.1), (87, 0.05)])
def test_grid_matches_click_track(tmp_path, tmp_cache, bpm, offset):
    f = click_track(str(tmp_path / f"c{bpm}.wav"), bpm, 24.0, offset)
    bm = B.analyze(f, cache_dir=tmp_cache)
    assert bm.method == "grid"
    assert abs(bm.bpm - bpm) < 0.05
    truth = [offset + i * 60 / bpm for i in range(int((24 - offset) * bpm / 60))]
    assert nearest_err(bm.beats, truth) < 0.010          # every beat within 10 ms, including the aubio warm-up
    assert bm.beats[0] < 60 / bpm + 1e-6                   # the grid starts at the first beat, not after warm-up
    inside = [b for b in bm.beats if b <= truth[-1] + 0.01]
    assert len(inside) == len(truth)                        # one grid beat per real beat, no drift to the end


@needs_aubio
def test_downbeat_follows_accent(tmp_path, tmp_cache):
    f = click_track(str(tmp_path / "acc.wav"), 120, 20.0, 0.0, accent_index=1)  # bars start on the 2nd click
    bm = B.analyze(f, cache_dir=tmp_cache)
    assert abs(bm.downbeats[0] - 0.5) < 0.01
    assert all(abs((d - 0.5) % 2.0) < 0.01 or abs((d - 0.5) % 2.0 - 2.0) < 0.01 for d in bm.downbeats)


@needs_aubio
def test_cache_hit_and_refresh(tmp_path, tmp_cache):
    f = click_track(str(tmp_path / "c.wav"), 120, 10.0)
    a = B.analyze_cached(f, cache_dir=tmp_cache)
    b = B.analyze_cached(f, cache_dir=tmp_cache)
    assert a["cached"] is False and b["cached"] is True
    assert a["bpm"] == b["bpm"] and len(os.listdir(tmp_cache)) == 1
    c = B.analyze_cached(f, cache_dir=tmp_cache, refresh=True)
    assert c["cached"] is False
    click_track(f, 100, 10.0)  # same path, new content -> new cache entry
    d = B.analyze_cached(f, cache_dir=tmp_cache)
    assert d["cached"] is False and abs(d["bpm"] - 100) < 0.05 and len(os.listdir(tmp_cache)) == 2


def test_manual_beats_override(tmp_path):
    f = click_track(str(tmp_path / "c.wav"), 120, 6.0)
    bm = B.analyze(f, beats=[0.1, 0.6, 1.1, 1.6, 2.1, 2.6, 3.1, 3.6], downbeat=0.6)
    assert bm.method == "manual" and abs(bm.bpm - 120) < 1e-6
    assert bm.downbeats == [0.6, 2.6]


def test_bpm_and_offset_override_is_fully_manual(tmp_path, tmp_cache):
    f = click_track(str(tmp_path / "c.wav"), 120, 6.0)
    bm = B.analyze(f, bpm=150, offset=0.2, cache_dir=tmp_cache)
    assert bm.method == "bpm" and bm.bpm == 150
    assert abs(bm.beats[0] - 0.2) < 1e-9 and abs(bm.beats[1] - 0.6) < 1e-9


@needs_aubio
def test_bpm_override_fits_phase(tmp_path, tmp_cache):
    f = click_track(str(tmp_path / "c.wav"), 120, 12.0, offset=0.3)
    bm = B.analyze(f, bpm=120, cache_dir=tmp_cache)
    assert bm.method == "bpm" and abs(bm.beats[0] - 0.3) < 0.01


def test_fallback_without_aubio(tmp_path, monkeypatch):
    f = click_track(str(tmp_path / "c.wav"), 120, 6.0)
    monkeypatch.setattr(B, "HAVE_AUBIO", False)
    with pytest.warns(UserWarning, match="aubio not installed"):
        assert B.analyze(f) is None                       # nothing to go on: caller builds without beat sync
    bm = B.analyze(f, bpm=120)                            # library/spec tempo still gives a grid
    assert bm.method == "bpm" and bm.beats[:3] == [0.0, 0.5, 1.0]


def test_missing_file_with_overrides_only():
    bm = B.analyze("/nonexistent.wav", beats=[1.0, 1.5, 2.0])
    assert bm.method == "manual" and bm.beats == [1.0, 1.5, 2.0]


def test_octave_correction():
    assert B._fix_octave(70.0, (110, 160)) == 140.0
    assert B._fix_octave(240.0, (110, 160)) == 120.0
    assert B._fix_octave(120.0, (110, 160)) == 120.0
    assert B._fix_octave(120.0, None) == 120.0


def test_grid_helpers():
    bm = B.BeatMap(120, [0.0, 0.5, 1.0, 1.5, 2.0], [0.0, 2.0])
    assert bm.grid("half") == [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]
    assert bm.grid("bar") == [0.0, 2.0]
    assert bm.shifted(3.0).beats[0] == 3.0
