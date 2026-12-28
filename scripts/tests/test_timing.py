from shortkit import timing
from shortkit.beats import BeatMap

BM = BeatMap(120, [i * 0.5 for i in range(40)], [i * 2.0 for i in range(10)])


def test_snap_within_tolerance_and_frame_accurate():
    r = timing.snap_cuts([0.93, 1.6, 3.05], BM, "beat", tolerance=0.15)
    assert [x["time"] for x in r] == [1.0, 1.5, 3.0]
    assert all(x["snapped"] for x in r)


def test_far_cuts_and_locked_cuts_stay():
    r = timing.snap_cuts([1.25, 2.9], BM, "beat", tolerance=0.1, locked={2.9})
    assert r[0]["time"] == round(1.25 * 30) / 30 and not r[0]["snapped"]   # 0.25 from either beat
    assert r[1]["time"] == round(2.9 * 30) / 30 and r[1]["locked"]


def test_collision_is_undone():
    r = timing.snap_cuts([0.9, 1.1], BM, "beat", tolerance=0.15, min_gap=0.3)
    times = sorted(x["time"] for x in r)
    assert times[1] - times[0] >= 0.1 and sum(x["snapped"] for x in r) == 1


def test_no_music_means_no_change():
    r = timing.snap_cuts([0.93, 1.61], None, "beat")
    assert [x["time"] for x in r] == [round(0.93 * 30) / 30, round(1.61 * 30) / 30]
    assert timing.snap_cuts([0.93], BM, None)[0]["snapped"] is False
    assert timing.beat_cuts(0, 4, None) == []


def test_bar_and_half_grids():
    assert timing.snap_cuts([2.2], BM, "bar", tolerance=0.25)[0]["time"] == 2.0
    assert timing.snap_cuts([1.3], BM, "half", tolerance=0.1)[0]["time"] == timing.frame(1.25)  # 1.25 is not a frame


def test_beat_cuts_every_n():
    assert timing.beat_cuts(1.0, 4.0, BM, every=2) == [1.0, 2.0, 3.0]


def test_align_music():
    assert timing.align_music(BM, at=0.0, drop_s=8.0) == (0.0, 8.0)        # drop on frame 1
    assert timing.align_music(BM, at=20.0, drop_s=8.0, start=0.0) == (12.0, 0.0)  # not enough lead-in: start later
    assert timing.align_music(BM, at=21.0, drop_s=40.0, start=20.0) == (20.0, 39.0)  # 1 s of build before the drop
    assert timing.align_music(BM, at=5.0, source_in=3.3, start=5.0) == (5.0, 3.3)
    assert timing.align_music(None, at=0.0) == (0.0, 0.0)
