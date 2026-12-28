import csv

import numpy as np
import pytest
import soundfile as sf

from conftest import click_track
from shortkit import audio_plan, beats as B, library


def speech(path, segments, total, sr=48000):
    x = np.zeros(int(total * sr))
    for s, e in segments:
        t = np.arange(int((e - s) * sr)) / sr
        x[int(s * sr):int(s * sr) + len(t)] = .3 * np.sin(2 * np.pi * 220 * t)
    sf.write(path, x, sr)
    return path


@pytest.fixture
def lib(tmp_path):
    (tmp_path / "tracks").mkdir()
    click_track(str(tmp_path / "tracks" / "phonk.wav"), 120, 30.0)
    p = tmp_path / "tracks.csv"
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=library.MUSIC_FIELDS)
        w.writeheader()
        w.writerow({**dict.fromkeys(library.MUSIC_FIELDS, ""), "file": "phonk.wav", "style": "energetic-phonk",
                    "licence": "t", "monetization": "yes", "platforms": "all", "drop_s": "4.0"})
    return str(p)


def test_no_music_builds_without_beat_sync():
    p = audio_plan.plan({"id": "x", "duration": 10, "music": None, "cuts": [0.93, 2.07]})
    assert p["music"] is None and p["beatmap"] is None and p["sfx"] == []
    assert [c["time"] for c in p["cuts"]] == [round(0.93 * 30) / 30, round(2.07 * 30) / 30]
    assert not any(c["snapped"] for c in p["cuts"])


def test_missing_library_track_is_a_warning_not_a_crash(tmp_path):
    p = audio_plan.plan({"id": "x", "duration": 10, "music": {"style": "comedy"}, "cuts": [1.0]},
                        csv_path=str(tmp_path / "none.csv"), sfx=[])
    assert p["music"] is None and any("music skipped" in w for w in p["warnings"])
    assert p["cuts"][0]["time"] == 1.0


@pytest.mark.skipif(not B.HAVE_AUBIO, reason="aubio not installed")
def test_full_plan(tmp_path, lib):
    vo = speech(str(tmp_path / "vo.wav"), [(0.2, 1.4), (2.6, 3.5)], 4.0)
    spec = {"id": "t", "duration": 12.0, "platforms": ["yt", "tiktok"],
            "narration": [{"file": vo, "at": 1.0}],
            "music": {"style": "energetic-phonk",
                      "segments": [{"start": 0.0, "end": 6.0, "at": 0.0}, {"start": 8.0, "end": 12.0, "at": 9.0,
                                                                            "use_track_drop": True}]},
            "cuts": [0.93, 2.1, 3.62, 6.9, 9.05, 10.4], "lock": [6.9],
            "sfx": {"events": {"section": [9.05], "build": [9.0], "end": [11.9]}}}
    p = audio_plan.plan(spec, csv_path=lib, usage_path=str(tmp_path / "u.csv"))
    assert p["beatmap"]["bpm"] == 120.0
    seg1, seg2 = p["music"]["segments"]
    assert seg1["start"] == 0.0 and abs(seg1["source_in"]) < 0.01
    assert seg2["start"] == 8.0 and abs(seg2["source_in"] - 3.0) < 1e-6   # drop (4.0 s) lands on 9.0
    t = {c["orig"]: c for c in p["cuts"]}
    assert t[0.93]["time"] == 1.0 and t[2.1]["time"] == 2.0 and t[3.62]["time"] == 3.5
    assert t[6.9]["time"] == 6.9 and not t[6.9]["snapped"]               # locked, and outside the music anyway
    assert t[9.05]["time"] == 9.0 and t[10.4]["time"] == 10.5            # snapped to the realigned 2nd segment
    # ducking: speech at 1.2-2.4 and 3.6-4.5 timeline -> keys inside segment 1 only
    keys = seg1["volume_keys"]
    assert keys[0] == (0.0, 0.0) and min(v for _, v in keys) == -7.0
    assert seg2["volume_keys"] == []
    # SFX: whoosh on each non-section cut, impact + long whoosh on the section, riser ending on the drop
    ev = [(s["event"], s["file"].split("/")[0]) for s in p["sfx"]]
    assert ("section", "impact") in ev and ("build", "riser") in ev and ev.count(("cut", "whoosh")) == 5
    riser = next(s for s in p["sfx"] if s["event"] == "build")
    assert abs(riser["place_at"] + riser["duration"] - 9.0) < 0.04   # every riser's sync point is its end
    whoosh = next(s for s in p["sfx"] if s["event"] == "cut" and s["time"] == 1.0)
    assert abs(whoosh["place_at"] - (1.0 - 0.165)) < 0.02                 # swell peak on the cut
    lanes = {}
    for s in p["sfx"]:  # no overlaps within a lane
        lanes.setdefault(s["lane"], []).append((s["place_at"], s["place_at"] + s["duration"]))
    for spans in lanes.values():
        spans.sort()
        assert all(b[0] >= a[1] for a, b in zip(spans, spans[1:]))
    assert p["sfx_lanes"] == len(lanes)


@pytest.mark.skipif(not B.HAVE_AUBIO, reason="aubio not installed")
def test_style_changes_cut_and_sfx_behaviour(tmp_path, lib):
    base = {"id": "t", "duration": 10.0, "cuts": [0.93, 2.1, 4.2], "music": {"style": "energetic-phonk"}}
    with open(lib) as f:
        txt = f.read().replace("energetic-phonk", "energetic-phonk;chill-lofi;comedy")
    with open(lib, "w") as f:
        f.write(txt)
    phonk = audio_plan.plan(base, csv_path=lib)
    lofi = audio_plan.plan({**base, "music": {"style": "chill-lofi", "bpm": 120}}, csv_path=lib)
    comedy = audio_plan.plan({**base, "music": {"style": "comedy", "bpm": 120}}, csv_path=lib)
    assert sum(s["event"] == "cut" for s in phonk["sfx"]) == 3
    assert not any(s["event"] == "cut" for s in lofi["sfx"]) and not any(s["event"] == "cut" for s in comedy["sfx"])
    assert [c["time"] for c in lofi["cuts"]] == [round(0.93 * 30) / 30, 2.0, 4.0]   # bar grid, 0.25 s tolerance
    assert lofi["music"]["gain_db"] == -6.0 and phonk["music"]["gain_db"] == -2.0


def test_duck_keys_shape():
    k = audio_plan.duck_keys([(1.0, 2.0)], 0.0, 5.0, -7.0)
    assert k == [(0.0, 0.0), (0.94, 0.0), (1.0, -7.0), (2.0, -7.0), (2.25, 0.0)]
    assert audio_plan.duck_keys([(6.0, 7.0)], 0.0, 5.0, -7.0) == []
    # speech running past the clip end stays ducked (no ramp back up under the narrator)
    assert audio_plan.duck_keys([(4.0, 9.0)], 0.0, 5.0, -7.0) == [(0.0, 0.0), (3.94, 0.0), (4.0, -7.0), (5.0, -7.0)]
    # speech already running when the clip starts: ducked from the first frame
    assert audio_plan.duck_keys([(-1.0, 2.0)], 0.0, 5.0, -7.0)[:2] == [(0.0, -7.0), (2.0, -7.0)]
