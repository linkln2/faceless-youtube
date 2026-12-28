"""QC checks: pure-data checks on fake timelines, and the measuring checks on a small synthetic export (ffmpeg)."""
import json, os, shutil, subprocess

import pytest

from shortkit import contact, house, paths, qa, qc, subtitles

FFMPEG = shutil.which("ffmpeg")


def _plan(**over):
    p = {"fps": 30, "duration": 2.0, "tempo": {"bpm": 120},
         "sections": [{"name": "a", "start": 0.0, "end": 1.0, "label": "A"}, {"name": "b", "start": 1.0, "end": 2.0, "label": None}],
         "shots": [{"section": "a", "start": 0.0, "end": 1.0, "source": "x", "framing": "fill"},
                   {"section": "b", "start": 1.0, "end": 2.0, "source": "x", "framing": "wide"}],
         "silent": [], "audio_plan": None, "narration": [], "subtitles": None, "transitions": [], "label_lines": 1,
         "problems": [], "warnings": [], "qc": {}}
    p.update(over)
    return p


def _seq(clips, labels=1, frames=60, transitions=0):
    v1 = [{"startFrame": a, "endFrame": b, "name": n} for a, b, n in clips]
    return {"settings": {"width": 1080, "height": 1920}, "durationFrames": frames,
            "video": [{"items": v1, "transitions": [{}] * transitions},
                      {"items": [{"startFrame": 0, "endFrame": 30, "name": "LABEL A"}] * labels}],
            "audio": []}


def status(checks, name):
    return next(c["status"] for c in checks if c["name"] == name)


# ---------------------------------------------------------------- timeline
def test_timeline_matches_the_plan():
    checks, gaps = qc.check_timeline(_seq([(0, 30, "01 a"), (30, 60, "02 b")]), _plan(), house.style({}))
    assert status(checks, "timeline") == "pass" and gaps == []


def test_a_sped_up_clip_may_overhang_into_the_next_shot():
    checks, _ = qc.check_timeline(_seq([(0, 31, "01 a"), (30, 60, "02 b")]), _plan(), house.style({}))
    assert status(checks, "timeline") == "pass"       # the next shot overwrites the 1-frame overhang


def test_timeline_faults_are_named():
    seq = _seq([(0, 28, "01 a"), (31, 60, "02 x (TO GENERATE)")], labels=0, transitions=1)
    checks, gaps = qc.check_timeline(seq, _plan(), house.style({}))
    d = next(c["detail"] for c in checks if c["name"] == "timeline")
    assert status(checks, "timeline") == "fail" and gaps == [(28 / 30, 31 / 30)]
    for words in ("shot 2 starts on frame 31, planned 30", "V1 has holes", "0 label clips", "1 video transitions, planned 0"):
        assert words in d
    assert status(checks, "offline") == "fail"
    checks, _ = qc.check_timeline(_seq([(0, 60, "01 a")]), _plan(), house.style({}))
    assert "V1 has 1 clips, the plan has 2 shots" in checks[0]["detail"]


# ---------------------------------------------------------------- labels, captions, layout
def test_labels_outside_the_safe_area_fail_and_emoji_warn():
    st = house.style({})
    assert qc.check_labels({"labels": {"a": [{"text": "OK", "y": 1470}]}}, st)[0]["status"] == "pass"
    assert qc.check_labels({"labels": {"a": [{"text": "LOW", "y": 1850}]}}, st)[0]["status"] == "fail"
    assert qc.check_labels({"labels": {"a": [{"text": "DARK \U0001f5a4", "y": 1470}]}}, st)[0]["status"] == "warn"
    plain = {"structure": {"sections": [{"name": "a", "label": "DARK \U0001f5a4"}]}}
    assert qc.check_labels(plain, st)[0]["status"] == "warn"        # placed with the emoji stripped


def _sub(tmp_path, spec_sub, st=None):
    spec = {"id": "t", "subtitles": spec_sub}
    st = st or house.style(spec)
    return spec, st, subtitles.build(spec, str(tmp_path), st, total=2.0)


def test_captions_check_margin_wording_file(tmp_path):
    spec, st, sub = _sub(tmp_path, {"cues": [{"start": 0.1, "end": 0.9, "text": "Hello there"}]})
    plan = _plan(subtitles=sub)
    assert "has not been written" in qc.check_captions(plan, st)[0]["detail"]
    subtitles.write_srt(sub["cues"], sub["srt"])
    assert qc.check_captions(plan, st)[0]["status"] == "pass"
    open(sub["srt"], "a").write("edited by hand\n")
    assert "differs from the plan" in qc.check_captions(plan, st)[0]["detail"]
    spec, st, sub = _sub(tmp_path, {"margin": 0.05, "cues": [{"start": 0.1, "end": 0.9, "text": "Hello"}]})
    assert "kept clear for the Shorts controls" in qc.check_captions(_plan(subtitles=sub), st)[0]["detail"]
    assert qc.check_captions(_plan(), house.style({}))[0]["status"] == "pass"          # no subtitles in the spec


def test_a_caption_covering_a_label_fails(tmp_path):
    spec, st, sub = _sub(tmp_path, {"cues": [{"start": 0.1, "end": 0.9, "text": "Hello there"}]})
    spec["labels"] = {"a": [{"text": "TITLE", "y": 1500, "size": 96}]}
    assert qc.check_layout(spec, _plan(subtitles=sub), st)[0]["status"] == "fail"
    spec["labels"] = {"a": [{"text": "TITLE", "y": 700, "size": 96}]}                  # moved clear of the captions
    assert qc.check_layout(spec, _plan(subtitles=sub), st)[0]["status"] == "pass"
    spec["labels"] = {"a": [{"text": "TITLE", "y": 1500, "size": 96, "seconds": 0.05}]}  # gone before the caption
    spec2, st2, late = _sub(tmp_path, {"cues": [{"start": 1.2, "end": 1.9, "text": "Hello there"}]})
    assert qc.check_layout(spec, _plan(subtitles=late), st)[0]["status"] == "pass"
    assert qc.check_layout({}, _plan(), st) == []                                      # no subtitles: nothing to check


def test_plan_problems_fail_qc():
    assert qc.check_plan(_plan(problems=["narration line 1 has no audio yet"]))[0]["status"] == "fail"
    out = qc.check_plan(_plan(warnings=["drop_s missing"]))
    assert [c["status"] for c in out] == ["pass", "warn"]
    assert qc.summarise(out) == {"pass": True, "counts": {"pass": 1, "warn": 1, "fail": 0}}


# ---------------------------------------------------------------- contact sheet, job paths
def test_contact_sheet_shows_every_shot_then_labels_then_subtitles():
    plan = _plan(subtitles={"cues": [{"start": 0.2, "end": 0.6, "text": "x"}, {"start": 1.2, "end": 1.6, "text": "y"}]})
    t = contact.tiles(plan)
    assert [x["kind"] for x in sorted(t, key=lambda x: x["tile"])].count("shot") == 2
    assert {x["kind"] for x in t} == {"shot", "label", "subtitle"} and [x["tile"] for x in t] == [1, 2, 3, 4, 5]
    assert [x["time"] for x in t] == sorted(x["time"] for x in t)
    assert len(contact.tiles(plan, max_tiles=3)) == 3


def test_job_paths(tmp_path):
    spec = {"id": "v099-test"}
    j = paths.job(str(tmp_path / "spec.json"), spec, house.style(spec))
    assert j["project"].endswith("v099-test.fcproj") and j["export"].endswith(os.path.join("exports", "v099-test.mp4"))
    assert j["qc_report"].endswith("v099-test.qc.json") and j["contact_sheet"].endswith("v099-test.contact.jpg")
    j = paths.job(str(tmp_path / "spec.json"), {"id": "v099-test", "export": {"file": "final.mp4"}}, house.style({}))
    assert j["export"].endswith(os.path.join("exports", "final.mp4")) and j["export_report"].endswith("final.export.json")


# ---------------------------------------------------------------- measuring checks on a real file
@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    """2 s, 1080x1920 30 fps H.264 + AAC: colour bars with a tone, black + silent from 1.0 to 1.6 s."""
    if not FFMPEG:
        pytest.skip("ffmpeg not installed")
    out = str(tmp_path_factory.mktemp("qc") / "clip.mp4")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=2",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2", "-filter_complex",
                    "[0:v]drawbox=t=fill:color=black:enable='between(t,1.0,1.6)'[v];"
                    "[1:a]volume=enable='between(t,1.0,1.6)':volume=0,aformat=channel_layouts=stereo[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", out], check=True)
    return out


def test_stream_and_duration_checks(clip):
    st, info = house.style({}), qa.probe(clip)
    assert qc.check_stream(info, _plan(), st)[0]["status"] == "pass"
    assert "fps 30.0 (expected 25.0)" in qc.check_stream(info, _plan(fps=25), st)[0]["detail"]
    assert qa.video_frames(clip) == 60
    assert status(qc.check_duration(clip, info, _plan(), st), "duration") == "pass"
    assert status(qc.check_duration(clip, info, _plan(duration=2.5), st), "duration") == "fail"


def test_silence_and_black_are_judged_against_the_plan(clip):
    st = house.style({})
    unplanned = qc.check_audio(clip, _plan(), st)
    assert status(unplanned, "silence") == "warn" and status(unplanned, "loudness") == "fail"   # a bare tone is not -14
    assert status(qc.check_audio(clip, _plan(silent=[(1.0, 1.6)]), st), "silence") == "pass"
    b = qc.check_black(clip, _plan(), st)[0]
    assert b["status"] == "warn" and "(b)" in b["detail"]                              # dark footage, section named
    assert qc.check_black(clip, _plan(qc={"allow_black": ["b"]}), st)[0]["status"] == "pass"
    assert qc.check_black(clip, _plan(), st, gaps=[(1.0, 1.5)])[0]["status"] == "fail"  # a hole in the timeline


def test_reference_and_contact_sheet(clip, tmp_path):
    st = house.style({})
    assert qc.check_reference(clip, clip, st)[0]["measured"]["identical"] is True
    other = str(tmp_path / "other.mp4")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", clip, "-vf", "negate", "-c:a", "copy", other], check=True)
    assert qc.check_reference(other, clip, st)[0]["status"] == "fail"
    sheet = contact.make(clip, _plan(), str(tmp_path / "sheet.jpg"), columns=3, tile_width=108)
    assert os.path.getsize(sheet["path"]) > 1000 and sheet["rows"] == 1 and len(sheet["tiles"]) == 3
    assert json.dumps(sheet)                                                           # JSON-serialisable legend
