"""Tests for the music-first singing tools: song timing, correction file, alignment, storyboard."""
import json, os

import numpy as np

from shortkit import lipalign as LA, song as S, storyboard as SB

SR = S.SR


def vocal(onsets, dur, f0=200.0, length=0.18, seed=0):
    """Synthetic sung syllables: a harmonic burst with a fast attack and an exponential decay at each onset."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = np.zeros(n, np.float32)
    for t in onsets:
        a = int(t * SR)
        m = min(int(length * SR * 1.5), n - a)
        if m <= 0:
            continue
        tt = np.arange(m) / SR
        env = np.minimum(tt / 0.015, 1.0) * np.exp(-tt / (length / 2.5))
        s = sum(np.sin(2 * np.pi * f0 * h * tt) / h for h in range(1, 8))
        x[a:a + m] += (s * env * 0.3).astype(np.float32)
    return x + rng.standard_normal(n).astype(np.float32) * 0.002


# ------------------------------------------------------------------ lyric words and the correction file


def test_match_keeps_user_spelling_and_matches_misheard_tokens():
    words = ["Whine", "down,", "come", "down", "anlé", "sa,", "uh", "Féséy", "brap"]
    toks = [("Wine", 0, 1), ("don't", 1, 2), ("come", 2, 3), ("down.", 3, 4), ("Alessa.", 4, 5), ("Face", 5, 6), ("it", 6, 7), ("brap", 7, 8)]
    pairs = S.match_tokens(toks, words)
    assert pairs[0] == 0 and pairs[2] == 2 and pairs[3] == 3 and pairs[8] == 7  # Whine~Wine, come, down, brap
    assert 4 in pairs  # anlé ~ Alessa is accepted (similarity), even though it is a mishearing
    lines = S.parse_lyrics(os.path.join(os.path.dirname(__file__), "fixtures", "lyrics_sample.txt"))
    assert lines[0]["words"] == ["Whine", "down,", "come", "down", "anlé", "sa,", "uh"]  # exactly the user's spelling


def test_syllables_and_norm():
    assert S.norm("Féséy") == S.norm("fesey") and S.syllables("anlé") == 2 and S.syllables("uh") == 1


def _line(idx, words, start, src="whisper", locked=False):
    ws = [{"text": w, "start": start + i * 0.2, "end": start + i * 0.2 + 0.2, "source": src, "locked": locked} for i, w in enumerate(words)]
    return {"index": idx, "text": " ".join(words), "start": ws[0]["start"], "end": ws[-1]["end"], "source": "derived", "locked": False, "words": ws}


def test_merge_keeps_manual_and_locked_entries(tmp_path):
    old = [_line(3, ["a", "b", "c"], 1.0), _line(4, ["d", "e"], 2.0), _line(9, ["z"], 8.0)]
    old[0]["words"][1].update(start=1.31, end=1.55, source="manual")  # hand-corrected word
    old[1]["locked"] = True; old[1]["start"] = 2.5  # hand-locked line
    old[2]["words"][0]["source"] = "manual"  # manual word on a line the new run no longer returns
    new = [_line(3, ["a", "b", "c"], 1.1), _line(4, ["d", "e"], 2.1)]
    merged = S.merge_timing(new, old)
    byi = {L["index"]: L for L in merged}
    assert byi[3]["words"][1]["start"] == 1.31 and byi[3]["words"][1]["source"] == "manual"
    assert byi[3]["words"][0]["start"] == 1.1  # not manual: refreshed
    assert byi[4]["start"] == 2.5 and byi[4]["locked"]
    assert 9 in byi  # manual material outside the run is never dropped
    # round trip through JSON
    p = tmp_path / "t.json"
    json.dump({"lines": merged}, open(p, "w"))
    again = S.merge_timing(new, S.load_timing(str(p))["lines"])
    assert again == merged


def test_set_line_marks_manual_and_survives_rerun():
    bursts = [(1.0, 2.0)]
    L = _line(5, ["I", "want", "you"], 0.0)
    fixed = S.set_line(L, 1.0, 2.0, bursts)
    assert fixed["source"] == "manual" and fixed["locked"] and fixed["start"] == 1.0 and abs(fixed["end"] - 2.0) < 1e-6
    assert all(w["source"] == "manual" for w in fixed["words"]) and [w["text"] for w in fixed["words"]] == ["I", "want", "you"]
    assert S.merge_timing([_line(5, ["I", "want", "you"], 0.0)], [fixed])[0] == fixed


def test_bursts_and_lrc_srt():
    x = np.zeros(SR * 3, np.float32)
    x[SR:int(1.5 * SR)] = np.sin(2 * np.pi * 220 * np.arange(int(0.5 * SR)) / SR) * 0.5
    b = S.bursts_from_env(S.envelope_db(x), t0=10.0)
    assert len(b) == 1 and abs(b[0][0] - 11.0) < 0.05 and abs(b[0][1] - 11.5) < 0.05
    L = _line(0, ["Hello", "there"], 61.5)
    assert S.to_lrc([L]).startswith("[01:01.50]<01:01.50>Hello") and "00:01,500 -->" in S.to_srt([L], shift=60.0)


def test_line_assignment_prefers_matching_text():
    bursts = [(0.0, 1.0), (1.5, 2.5), (3.0, 4.0)]
    spans = S.assign_lines([4, 4], bursts, ["aaaa", "bbbb"], ["aaaa", "xxxx", "bbbb"])
    assert spans[0][0] == 0.0 and spans[1][0] == 3.0


# ------------------------------------------------------------------ alignment


def test_alignment_recovers_known_offset_and_speed():
    on = np.array([0.30, 0.62, 0.90, 1.30, 1.62, 2.00, 2.35, 2.70])  # song syllable onsets
    song_x = vocal(on, 3.4, f0=220)
    a, k = 0.55, 1.35  # the clip sings the same syllables 1.35x slower, starting at 0.55 s
    clip_on = a + k * (on - on[0])
    clip_x = vocal(clip_on, 5.0, f0=160, length=0.18 * k, seed=1)
    al = LA.align_phrase(song_x, clip_x, 0.0, (0.2, 3.0), (0.0, 4.8), clip_phrase=(a, a + k * (on[-1] - on[0]) + 0.3))
    lm = al["landmarks"]
    assert len(lm) >= 6
    err = [abs(c - (a + k * (t - on[0]))) for t, c, _ in lm]
    assert np.median(err) < 0.04 and max(err) < 0.12
    # 1.35x is beyond the 1.25 limit: the fit stays within it by jump-cutting forward (never backward) and says so
    shots, info = LA.split_shots(lm, 0.0, 0.0, 3.0, clip_dur=5.0)
    assert all(s["speed"] <= LA.MAX_SPEED + 1e-9 for s in shots) and "speed limit hit" in info["flags"]
    assert all(s.get("jump_s", 0) > -0.05 for s in shots)


def test_fit_recovers_exact_map_inside_limits():
    t = np.array([0.2, 0.5, 0.9, 1.3, 1.7, 2.0])
    lm = [(x, 1.0 + 1.1 * (x - 0.2), True) for x in t]  # offset 1 s, speed 1.1
    shots, info = LA.split_shots(lm, 0.0, 0.0, 2.4, clip_dur=6.0)
    assert len(shots) == 1 and abs(shots[0]["speed"] - 1.1) < 1e-6 and not info["flags"]
    assert abs(shots[0]["source_in"] - (1.0 - 1.1 * 0.2)) < 1e-6
    res = LA.residuals(lm, shots, 0.0)
    assert max(abs(r) for r in res) < 1e-3


def test_split_at_a_speed_change_and_limits():
    t = np.linspace(0.2, 3.0, 15)
    c = np.where(t < 1.6, 1.0 + 0.85 * (t - 0.2), 1.0 + 0.85 * 1.4 + 1.25 * (t - 1.6))
    lm = [(x, y, True) for x, y in zip(t, c)]
    single, _ = LA.split_shots(lm, 0.0, 0.0, 3.2, clip_dur=9.0, max_pieces=1)
    multi, info = LA.split_shots(lm, 0.0, 0.0, 3.2, clip_dur=9.0, max_pieces=3)
    r1 = LA.stats(LA.residuals(lm, single, 0.0))["rms_ms"]
    r2 = LA.stats(LA.residuals(lm, multi, 0.0))["rms_ms"]
    assert len(multi) >= 2 and r2 < r1 / 3
    assert all(LA.MIN_SPEED - 1e-6 <= s["speed"] <= LA.MAX_SPEED + 1e-6 for s in multi)
    assert all(s["end"] - s["start"] >= 0.5 - 1e-6 for s in multi)
    assert abs(multi[0]["start"] - 0.0) < 1e-9 and abs(multi[-1]["end"] - 3.2) < 1e-9
    assert all(a["end"] == b["start"] for a, b in zip(multi, multi[1:]))  # contiguous: no gaps, no overlaps


def test_speed_beyond_limit_is_flagged():
    lm = [(x, 0.5 + 1.8 * (x - 0.2), True) for x in np.linspace(0.2, 1.8, 8)]  # 1.8x: Veo far too slow
    shots, info = LA.split_shots(lm, 0.0, 0.0, 2.0, clip_dur=9.0, max_pieces=1)
    assert shots[0]["speed"] == LA.MAX_SPEED and "speed limit hit" in info["flags"]


# ------------------------------------------------------------------ storyboard


def _sb_lines():
    mk = lambda i, text, a, b: {"index": i, "text": text, "start": a, "end": b,
                                "words": [{"text": w, "start": a, "end": b} for w in text.split()]}
    return [mk(1, "I wonder if you have controlla", 15.0, 17.0), mk(2, "Coulda coulda carnival di club or a bar", 22.0, 23.0),
            mk(3, "Whine down come down", 26.0, 28.0)]


def test_storyboard_rates_gaps_and_prompt():
    cfg = {"character": "A woman.", "outfit": "Red top.", "max_syl_rate": 5.5, "sing_ratio": 1.0}
    shots = SB.build(_sb_lines(), [15.0, 28.0], 2.0, cfg)
    types = [(s["type"], s["lyric"]) for s in shots]
    assert [t for t, _ in types if t == "singing"] and any(t == "dance" and "Coulda" in l for t, l in types)  # fast line -> dance
    assert any(s["type"] == "dance" and not s["lyric"] for s in shots)  # instrumental gap -> cutaway
    sing = next(s for s in shots if s["type"] == "singing")
    p = sing["flow_prompt"]
    assert "No on-screen text, no subtitles, no captions, no watermark." in p and "starts singing at exactly 1.0 s" in p
    assert "a cappella" in p and "ONE lyric phrase" in p
    assert abs(sing["video"][0] - (sing["song"][0] - 2.0)) < 1e-9
    ends = [s["song"][1] for s in shots[:-1]]; starts = [s["song"][0] for s in shots[1:]]
    assert all(abs(a - b) < 1e-6 for a, b in zip(ends, starts))  # the shots tile the window


def test_storyboard_sing_ratio_moves_hardest_line():
    cfg = {"character": "A.", "outfit": "B.", "max_syl_rate": 9.0, "sing_ratio": 0.3}
    shots = SB.build(_sb_lines(), [15.0, 28.0], 2.0, cfg)
    sung = sum(s["duration"] for s in shots if s["type"] == "singing")
    assert sung / 13.0 <= 0.3 + 0.16  # at most one line more than the target (tiling adds the gaps)
    assert any("ratio" in s["reason"] for s in shots)
