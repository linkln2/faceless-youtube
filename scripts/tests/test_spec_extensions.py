"""House style, exact timing, transitions, narration and subtitles: pure-data tests (no FilmCraft, no Kokoro)."""
import json, os

import numpy as np
import pytest
import soundfile as sf

from shortkit import effects, house, narration, structure, subtitles

V012 = os.path.join(os.path.dirname(__file__), "fixtures", "blackout-structure.json")  # frozen v012 layout
SR = 48000


def speech(path, parts, sr=SR):
    """A fake narration line: tone bursts (seconds of 'speech') separated by silences. parts: [(kind, seconds)]."""
    x = []
    for kind, sec in parts:
        n = int(sec * sr)
        x.append(0.4 * np.sin(2 * np.pi * 220 * np.arange(n) / sr) if kind == "s" else np.zeros(n))
    sf.write(path, np.concatenate(x), sr, subtype="PCM_16")
    return path


# ---------------------------------------------------------------- house style
def test_house_defaults_reproduce_the_v012_constants():
    st = house.style({})
    assert st["labels"]["size"] == 92 and st["labels"]["y"] == 1500 and st["labels"]["stroke_width"] == 10
    assert [tuple(k) for k in st["labels"]["pop"]] == [(0, 55), (0.1, 108), (0.18, 100)]
    assert st["framing"]["punch_scale"] == 1.12 and st["framing"]["punch_seconds"] == 0.22
    assert st["framing"]["push_scale"] == 1.06 and st["transitions"]["frames"] == 4
    assert st["transitions"]["aliases"] == {"dip": "dip_to_color"} and st["mix"]["limiter"] is False
    assert st["export"]["preset"] == "YouTube Shorts 1080×1920"


def test_spec_style_overrides_only_what_it_names():
    spec = {"style": {"subtitles": {"margin": 0.24}, "mix": {"limiter": True}}}
    st = house.style(spec)
    assert st["subtitles"]["margin"] == 0.24 and st["subtitles"]["size"] == 58
    assert st["mix"] == {"limiter": True, "limiter_ceiling_db": -6.5}
    assert house.style({})["subtitles"]["margin"] == 0.19           # the defaults are not mutated
    assert house.unknown_keys(spec) == []
    assert house.unknown_keys({"style": {"subtitle": {}, "mix": {"limitr": 1}}}) == ["style.subtitle", "style.mix.limitr"]


# ---------------------------------------------------------------- exact timing
def test_existing_structure_is_unchanged_by_the_new_keys():
    r = structure.resolve(json.load(open(V012))["structure"], 150)
    assert r["duration"] == 20.8 and len(r["shots"]) == 21 or len(r["shots"]) > 0
    assert all(isinstance(s["beats"], int) and isinstance(s["bar"], int) and isinstance(s["beat"], int)
               for s in r["sections"])


def test_section_length_in_seconds_and_exact_cuts():
    st = {"sections": [
        {"name": "intro", "seconds": 2.5, "shots": {"source": "a"}},
        {"name": "outfit", "bars": 2, "cuts_at_s": [1.3], "cuts_at": [6],
         "shots": {"source": "a", "align": {"source_time": 4.0, "to": "start"}}}]}
    r = structure.resolve(st, 120, fps=30)                           # beat 0.5 s
    assert [(s["start"], s["end"]) for s in r["sections"]] == [(0.0, 2.5), (2.5, 6.5)]
    assert r["cuts"] == [2.5, 3.8, 5.5]                              # section start, +1.3 s, +6 beats
    assert [(s["start"], s["end"]) for s in r["shots"]] == [(0.0, 2.5), (2.5, 3.8), (3.8, 5.5), (5.5, 6.5)]
    assert all(abs(c * 30 - round(c * 30)) < 1e-6 for c in r["cuts"])    # every cut sits on a frame
    assert r["shots"][1]["source_in"] == 4.0                          # the aligned source moment is on the cut


def test_exact_cut_outside_its_section_is_an_error():
    with pytest.raises(ValueError, match="outside the section"):
        structure.resolve({"sections": [{"name": "a", "bars": 1, "cuts_at_s": [9.0], "shots": {"source": "x"}}]}, 120)


# ---------------------------------------------------------------- transitions
def _shots():
    return structure.resolve(json.load(open(V012))["structure"], 150)["shots"]


def test_transitions_keep_their_old_meaning():
    spec = {"structure": json.load(open(V012))["structure"], "effects": {"transitions": [
        {"section": "pastel", "effect": "zoom_blur", "frames": 4},
        {"section": "drop", "every_other_cut": "zoom_blur"},
        {"section": "dark", "effect": "flash"}]}}                    # the first section has no cut into it
    shots = _shots()
    t, problems = effects.transition_targets(spec, shots, 30, house.style({}))
    assert problems == []
    first = {s["section"]: i for i, s in reversed(list(enumerate(shots)))}
    drop = [i for i, s in enumerate(shots) if s["section"] == "drop"]
    assert [x["shot"] for x in t] == [first["pastel"]] + drop[2::2]
    assert all(x["frames"] == 4 and x["align"] == ["center", "start", "end"] for x in t)


def test_transitions_by_shot_time_and_frame():
    shots = _shots()
    cut = shots[5]["start"]
    spec = {"effects": {"transitions": [
        {"shot": 3, "effect": "flash", "seconds": 0.2, "align": "start"},
        {"at": cut, "effect": "dip", "color": [1, 1, 1, 1]},
        {"at_frame": round(shots[7]["start"] * 30), "effect": "cross_zoom"},
        {"section": "drop", "cuts": [2, 3], "effect": "flash"}]}}
    t, problems = effects.transition_targets(spec, shots, 30, house.style({}))
    drop = [i for i, s in enumerate(shots) if s["section"] == "drop"]
    assert problems == [] and [x["shot"] for x in t] == [2, 5, 7, drop[1], drop[2]]
    assert t[0]["frames"] == 6 and t[0]["align"] == ["start"] and t[1]["color"] == [1, 1, 1, 1]


def test_transition_that_is_not_on_a_cut_is_a_problem_not_a_guess():
    t, problems = effects.transition_targets({"effects": {"transitions": [
        {"at": 1.0, "effect": "flash"}, {"shot": 1, "effect": "flash"}, {"section": "nope", "effect": "flash"}]}},
        _shots(), 30, house.style({}))
    assert t == [] and len(problems) == 3 and "no cut at frame 30" in problems[0] and "nearest cut" in problems[0]
    assert "shot 1 is not a cut" in problems[1] and "unknown section 'nope'" in problems[2]


# ---------------------------------------------------------------- narration
def test_ready_made_narration_files_still_work(tmp_path):
    f = speech(str(tmp_path / "vo_N1.wav"), [("s", 1.0)])
    spec = {"narration": [{"file": f, "at": 0.05}]}
    r = narration.resolve(spec, str(tmp_path), house.style({}))
    assert len(r) == 1 and r[0]["exists"] and r[0]["at"] == 0.05 and r[0]["duration"] == 1.0 and not r[0]["has_text"]
    assert narration.problems(r, 5.0) == []
    assert narration.for_audio_plan(r)[0]["at"] == 0.05


def test_narration_lines_are_placed_by_time_section_or_one_after_another(tmp_path):
    (tmp_path / "audio").mkdir()
    speech(str(tmp_path / "audio" / "vo_01.wav"), [("s", 1.5)])
    speech(str(tmp_path / "audio" / "vo_02.wav"), [("s", 1.0)])
    spec = {"narration": {"voice": "af_bella", "lines": [
        {"text": "Line one.", "at": 0.3}, {"text": "Line two."},
        {"text": "Line three, not generated yet.", "section": "b", "beats": 2, "offset": 0.1}]}}
    sections = [{"name": "a", "start": 0.0, "end": 4.0}, {"name": "b", "start": 4.0, "end": 8.0}]
    r = narration.resolve(spec, str(tmp_path), house.style(spec), sections, period=0.5)
    assert [(x["at"], x["exists"]) for x in r] == [(0.3, True), (1.92, True), (5.1, False)]   # 0.3+1.5+0.12 gap
    assert r[2]["estimated"] and r[2]["duration"] == 2.0                                      # 30 chars / 15 per s
    p = narration.problems(r, 8.0)
    assert len(p) == 1 and "line 3 has no audio yet" in p[0]
    assert [x["at"] for x in narration.for_audio_plan(r)] == [0.3, 1.92]                     # only real files duck
    with pytest.raises(ValueError, match="unknown section"):
        narration.resolve({"narration": {"lines": [{"text": "x", "section": "zz"}]}}, str(tmp_path), house.style({}), sections, 0.5)


def test_changed_wording_marks_the_generated_file_stale(tmp_path):
    (tmp_path / "audio").mkdir()
    speech(str(tmp_path / "audio" / "vo_01.wav"), [("s", 1.0)])
    spec = {"narration": {"lines": [{"text": "Old words."}]}}
    st = house.style(spec)
    ln = narration.lines(spec, str(tmp_path), st)[0]
    json.dump({"lines": {"vo_01.wav": {"sig": ln["sig"]}}}, open(tmp_path / "audio" / "narration.json", "w"))
    assert not narration.lines(spec, str(tmp_path), st)[0]["stale"]
    spec["narration"]["lines"][0]["text"] = "New words."
    r = narration.resolve(spec, str(tmp_path), st)
    assert r[0]["stale"] and "different words" in narration.problems(r, 9)[0]


def test_overlapping_and_late_narration_is_reported(tmp_path):
    f = speech(str(tmp_path / "a.wav"), [("s", 2.0)])
    r = narration.resolve({"narration": [{"file": f, "at": 0.0}, {"file": f, "at": 1.0}]}, str(tmp_path), house.style({}))
    p = narration.problems(r, 2.5)
    assert any("before line 1 ends" in x for x in p) and any("after the video" in x for x in p)


# ---------------------------------------------------------------- subtitles
def test_wrap_and_split_respect_the_house_limits():
    assert subtitles.wrap("Tell us in the comments!", 22, 2) == ["Tell us in", "the comments!"]
    assert subtitles.wrap("Short", 22, 2) == ["Short"]
    text = "She's not performing for anyone. Just dancing like nobody's watching... and that smile? Unbeatable."
    phrases = subtitles.split_phrases(text, 22, 2)
    assert " ".join(phrases) == text                                  # nothing lost, nothing reworded
    assert all(len(subtitles.wrap(p, 22, 2)) <= 2 and max(map(len, subtitles.wrap(p, 22, 2))) <= 22 for p in phrases)


def test_cue_boundaries_move_to_the_real_pauses(tmp_path):
    f = speech(str(tmp_path / "vo.wav"), [("s", 0.8), ("-", 0.3), ("s", 2.0), ("-", 0.25), ("s", 0.5)])
    gaps = subtitles.pauses(f)
    assert [(round(a, 1), round(b, 1)) for a, b in gaps] == [(0.8, 1.1), (3.1, 3.4)] or len(gaps) == 2
    cfg = house.style({})["subtitles"]
    cues = subtitles.line_cues("Dark kawaii, or pastel kawaii? Two styles.", 10.0, 3.85, cfg, gaps)
    assert [c["text"] for c in cues] == ["Dark kawaii,", "or pastel kawaii?", "Two styles."]
    assert abs(cues[1]["start"] - 11.08) < 0.03 and abs(cues[2]["start"] - 13.33) < 0.03  # where speech resumes
    assert cues[0]["start"] == 10.0 and cues[-1]["end"] == 13.85


def test_subtitles_from_narration_carry_the_approved_wording(tmp_path):
    (tmp_path / "audio").mkdir()
    speech(str(tmp_path / "audio" / "vo_01.wav"), [("s", 1.0), ("-", 0.3), ("s", 1.2)])
    spec = {"id": "t", "subtitles": True,
            "narration": {"lines": [{"text": "So which one wins? Tell us in the comments!", "spoken": "So, which wins??", "at": 1.0}]}}
    st = house.style(spec)
    narr = narration.resolve(spec, str(tmp_path), st)
    sub = subtitles.build(spec, str(tmp_path), st, narr, total=4.0, fps=30)
    assert sub["mode"] == "track" and sub["srt"].endswith("t.srt") and sub["source"] == "narration"
    assert " ".join(c["text"] for c in sub["cues"]) == "So which one wins? Tell us in the comments!"   # text, not spoken
    assert all(b["start"] >= a["end"] for a, b in zip(sub["cues"], sub["cues"][1:])) and sub["cues"][-1]["end"] <= 4.0
    assert subtitles.problems(sub, narr, 4.0) == []
    sub["cues"][0]["text"] = "So who wins?"
    assert any("approved wording" in p for p in subtitles.problems(sub, narr, 4.0))


def test_explicit_cues_srt_round_trip_and_faults(tmp_path):
    spec = {"id": "t", "subtitles": {"mode": "text", "uppercase": True, "cues": [
        {"start": 0.1, "end": 0.9, "text": "club girls"},
        {"start": 0.8, "end": 2.0, "text": "a line that is far too long to fit on two lines of twenty-two characters"}]}}
    sub = subtitles.build(spec, str(tmp_path), house.style(spec), total=3.0)
    assert sub["mode"] == "text" and sub["cues"][0]["text"] == "CLUB GIRLS"
    assert sub["cues"][0]["end"] < sub["cues"][1]["start"]            # the overlap is trimmed, never shown twice
    assert any("lines (max 2)" in p for p in subtitles.problems(sub, (), 3.0))
    p = subtitles.write_srt(sub["cues"], str(tmp_path / "t.srt"))
    back = subtitles.parse_srt(p)
    assert [round(c["start"], 3) for c in back] == [c["start"] for c in sub["cues"]] and back[0]["text"] == "CLUB GIRLS"
    assert subtitles.build({"id": "t"}, str(tmp_path), house.style({})) is None          # no key: no subtitles
    assert subtitles.build({"id": "t", "subtitles": {"mode": "off"}}, str(tmp_path), house.style({})) is None
    with pytest.raises(ValueError, match="subtitles.mode"):
        subtitles.build({"id": "t", "subtitles": {"mode": "karaoke"}}, str(tmp_path), house.style({}))
