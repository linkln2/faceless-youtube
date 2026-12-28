import csv, json, os

import pytest

from conftest import click_track
from shortkit import audio_plan, beats as B, library, paths, structure

V012 = os.path.join(os.path.dirname(__file__), "fixtures", "blackout-structure.json")  # frozen v012 layout


def v012_spec():
    if not os.path.exists(V012):
        pytest.skip("v012 spec not present")
    return json.load(open(V012))


def test_v012_timeline_at_150_bpm():
    r = structure.resolve(v012_spec()["structure"], 150)
    secs = {s["name"]: (s["start"], s["end"]) for s in r["sections"]}
    assert secs == {"dark": (0.0, 4.8), "pastel": (4.8, 8.0), "together": (8.0, 8.8), "blackout": (8.8, 9.6),
                    "drop": (9.6, 17.6), "vote": (17.6, 20.8)}
    assert r["duration"] == 20.8 and r["drop_at"] == 9.6 and r["silent"] == [(8.8, 9.6)]
    assert 8.8 not in r["cuts"] and 9.6 in r["cuts"] and 0.0 not in r["cuts"]   # blackout continues the picture
    door = next(s for s in r["shots"] if s["source"] == "doorway")
    assert door["start"] == 8.0 and door["end"] == 9.6 and abs(door["source_in"] - 2.2) < 1e-9  # lights out at 8.8
    assert r["events"]["stop"] == [8.8] and r["events"]["build"] == [9.6] and r["events"]["section"] == [9.6]
    assert all(abs((c / 0.4) - round(c / 0.4)) < 1e-6 for c in r["cuts"])       # every cut on a beat
    last_drop = [s for s in r["shots"] if s["section"] == "drop"][-1]
    assert last_drop["source"] == "danceA"                                       # take B is 7.93 s: last shot swaps


def test_too_short_source_is_reported():
    st = {"sections": [{"name": "a", "bars": 3, "shots": {"source": "x"}}]}
    r = structure.resolve(st, 120, {"x": {"duration": 5.0}})
    assert any("needs 6.00 s, clip is 5.00 s" in w for w in r["warnings"])


def test_music_segments_share_one_alignment():
    r = structure.resolve(v012_spec()["structure"], 150)
    segs = structure.music_segments(r, track_drop_s=25.6)
    assert [(s["start"], s["end"]) for s in segs] == [(0.0, 8.8), (9.6, 20.8)]
    assert all(s["at"] == 9.6 and s["drop_s"] == 25.6 for s in segs)
    assert [(s["start"], s["end"]) for s in structure.music_segments(r)] == [(0.0, 8.8), (9.6, 20.8)]


@pytest.mark.skipif(not B.HAVE_AUBIO, reason="aubio not installed")
def test_v012_full_audio_plan_with_a_148_bpm_track(tmp_path):
    (tmp_path / "tracks").mkdir()
    click_track(str(tmp_path / "tracks" / "kawaii.wav"), 148, 60.0)
    lib = tmp_path / "tracks.csv"
    drop = 16 * 4 * 60 / 148  # bar 17
    with open(lib, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=library.MUSIC_FIELDS)
        w.writeheader()
        w.writerow({**dict.fromkeys(library.MUSIC_FIELDS, ""), "file": "kawaii.wav", "style": "kawaii-pop",
                    "licence": "t", "monetization": "yes", "platforms": "all", "drop_s": f"{drop:.3f}"})
    spec = v012_spec()
    track = library.select_track("kawaii-pop", ("yt", "tiktok", "ig", "fb"), "v012", csv_path=str(lib))
    bm = B.analyze(track.path, bpm_range=(110, 160))
    assert abs(bm.bpm - 148) < 0.05
    r = structure.resolve(spec["structure"], bm.bpm)
    p = 60 / 148
    assert abs(r["drop_at"] - round(24 * p * 30) / 30) < 1e-3 and abs(r["duration"] - round(52 * p * 30) / 30) < 1e-3
    plan = audio_plan.plan(structure.audio_spec(spec, r, track), csv_path=str(lib), usage_path=str(tmp_path / "u.csv"))
    seg1, seg2 = plan["music"]["segments"]
    assert seg1["end"] == r["silent"][0][0] and seg2["start"] == r["silent"][0][1]           # silence in the gap
    assert abs(seg2["source_in"] - drop) < 1e-3                                              # drop on the drop section
    assert abs((seg1["source_in"] + (seg2["start"] - seg1["start"])) - seg2["source_in"]) < 1e-3  # same alignment
    a, b = r["silent"][0]
    inside = [s for s in plan["sfx"] if s["place_at"] < b - 1e-6 and s["place_at"] + s["duration"] > a + 1e-6]
    assert sorted(s["event"] for s in inside) == ["build", "stop"]                           # only click + riser
    click = next(s for s in plan["sfx"] if s["event"] == "stop")
    riser = next(s for s in plan["sfx"] if s["event"] == "build")
    assert "elec-click" in click["file"] and abs(click["place_at"] - a) < 0.034
    assert spec["sfx"]["prefer"]["build"] in riser["file"] and abs(riser["place_at"] + 0.4 - b) < 0.034
    assert not any(s["event"] == "section" and "whoosh" in s["file"] for s in plan["sfx"])    # section_whoosh off
    assert sum(s["event"] == "label" for s in plan["sfx"]) == 3


def test_restart_after_silence_for_short_loops():
    r = structure.resolve(v012_spec()["structure"], 130)
    segs = structure.music_segments(r, restart_s=0.188)
    a, b = r["silent"][0]
    assert [(s["start"], s["end"]) for s in segs] == [(0.0, a), (b, r["duration"])]
    assert all(s["drop_s"] == 0.188 and s["at"] == s["start"] for s in segs)  # bar 1 of the loop on each segment start
    from shortkit import timing
    assert [timing.align_music(None, s["at"], s["drop_s"], start=s["start"]) for s in segs] == [(0.0, 0.188), (b, 0.188)]


def test_speed_ramp_and_wrap():
    st = {"sections": [{"name": "a", "bars": 2, "cut_every": 2, "shots": {
        "source": "x", "source_in": 4.0, "speed_ramp": {"shots": 2, "speed": 1.5, "from": "start"}, "wrap_to": 1.0}}]}
    r = structure.resolve(st, 120, {"x": {"duration": 7.0}})
    sh = r["shots"]
    assert [s["speed"] for s in sh] == [1.5, 1.5, 1.0, 1.0]
    assert [s["source_in"] for s in sh] == [4.0, 5.5, 1.0, 2.0]   # 1.5 s of source per sped-up shot, then wraps
    assert r["warnings"] == []
    end = structure.resolve({"sections": [{"name": "b", "bars": 1, "cut_every": 2, "shots": {
        "source": "x", "speed_ramp": {"shots": 1, "speed": 2, "from": "end"}}}]}, 120)
    assert [s["speed"] for s in end["shots"]] == [1.0, 2.0]
