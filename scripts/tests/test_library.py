import csv

import pytest

from shortkit import library, styles

ROW = dict.fromkeys(library.MUSIC_FIELDS, "")


def write_lib(tmp_path, rows):
    (tmp_path / "tracks").mkdir(exist_ok=True)
    for r in rows:
        (tmp_path / "tracks" / r["file"]).write_bytes(b"RIFF")
    p = tmp_path / "tracks.csv"
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=library.MUSIC_FIELDS)
        w.writeheader()
        w.writerows({**ROW, **r} for r in rows)
    return str(p)


def ok(file, style, **kw):
    return {"file": file, "style": style, "licence": "test licence", "monetization": "yes", "platforms": "all", **kw}


def test_all_five_styles_exist():
    assert set(styles.STYLES) == {"energetic-phonk", "kawaii-pop", "upbeat-dance", "comedy", "chill-lofi"}
    assert styles.get("lofi").id == "chill-lofi" and styles.get("Phonk").id == "energetic-phonk"
    with pytest.raises(KeyError):
        styles.get("metal")


def test_select_by_style(tmp_path):
    p = write_lib(tmp_path, [ok("a.wav", "kawaii-pop"), ok("b.wav", "energetic-phonk; upbeat-dance"), ok("c.wav", "chill")])
    u = str(tmp_path / "usage.csv")
    assert library.select_track("kawaii-pop", csv_path=p, usage_path=u).file == "a.wav"
    assert library.select_track("upbeat-dance", csv_path=p, usage_path=u).file == "b.wav"
    assert library.select_track("chill-lofi", csv_path=p, usage_path=u).file == "c.wav"
    with pytest.raises(library.LibraryError, match="no usable 'comedy'"):
        library.select_track("comedy", csv_path=p, usage_path=u)


def test_licence_rules(tmp_path):
    p = write_lib(tmp_path, [ok("nomoney.wav", "comedy", monetization="no"),
                             ok("ytonly.wav", "comedy", platforms="yt"),
                             ok("nolic.wav", "comedy", licence="")])
    u = str(tmp_path / "usage.csv")
    with pytest.raises(library.LibraryError) as e:
        library.select_track("comedy", platforms=("yt", "tiktok"), csv_path=p, usage_path=u)
    msg = str(e.value)
    assert "monetization" in msg and "not cleared for tiktok" in msg and "no licence" in msg
    assert library.select_track("comedy", platforms=("yt",), csv_path=p, usage_path=u).file == "ytonly.wav"
    with pytest.raises(library.LibraryError):  # explicit file still needs a valid licence row
        library.select_track(file="nomoney.wav", csv_path=p, usage_path=u)


def test_least_used_rotation(tmp_path):
    p = write_lib(tmp_path, [ok("a.wav", "comedy"), ok("b.wav", "comedy")])
    u = str(tmp_path / "usage.csv")
    first = library.select_track("comedy", video_id="v1", csv_path=p, usage_path=u)
    library.record_usage("v1", first, u)
    second = library.select_track("comedy", video_id="v1", csv_path=p, usage_path=u)
    assert second.file != first.file


def test_unlisted_file(tmp_path):
    f = tmp_path / "x.wav"; f.write_bytes(b"RIFF")
    p = write_lib(tmp_path, [])
    with pytest.raises(library.LibraryError, match="not listed"):
        library.select_track(file=str(f), csv_path=p)
    assert library.select_track(file=str(f), csv_path=p, allow_unlisted=True).listed is False


def test_sfx_picker_rotates_and_prefers_licensed():
    S = library.Sfx
    pool = [S("whoosh/int-whoosh-short-01.wav", "p1", "whoosh"), S("whoosh/int-whoosh-short-02.wav", "p2", "whoosh"),
            S("whoosh/int-whoosh-long-01.wav", "p3", "whoosh")]
    pk = library.SfxPicker(pool, "v")
    a, b, c = (pk.pick("whoosh", "short") for _ in range(3))
    assert a.file != b.file and a.file == c.file and "short" in a.file
    assert pk.pick("whoosh", "long").file.endswith("long-01.wav")
    assert pk.pick("impact") is None
    pk2 = library.SfxPicker(pool + [S("whoosh/swish-pro.wav", "p4", "whoosh")], "v")
    assert pk2.pick("whoosh").file == "whoosh/swish-pro.wav"


def test_real_sfx_library_loads():
    sfx = library.load_sfx()
    cats = {s.category for s in sfx}
    assert {"whoosh", "impact", "riser", "pop", "transition"} <= cats
    assert all(s.licence for s in sfx)
