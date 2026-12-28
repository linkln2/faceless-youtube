#!/usr/bin/env python3
"""Song analysis for a music-first singing video: beat grid, vocal bursts, lyric word timing.

  ~/.venvs/shortkit/bin/python scripts/shortkit-song.py <song.mp3> <lyrics.txt> --start 0 --end 34 --out <dir>
        [--stem <vocals.wav> --stem-start 0]   reuse an existing vocal stem (its sample 0 = song time stem-start)
        [--refresh-whisper] [--model <ggml.bin>] [--prompt-chars 900]

Writes into <dir>: song.json (beats, downbeats, bursts, phrases, words), lyrics-timing.json (THE MANUAL CORRECTION
FILE), lyrics.lrc, lyrics.srt; stems/<key>/vocals.wav (Demucs, cached) and work/ (whisper cache).
Edit lyrics-timing.json by hand: set a word's start/end and "source": "manual" (or "locked": true on a word or a
line). Re-running refreshes everything else and keeps those entries. Downstream tools (shortkit-storyboard.py,
shortkit-align.py) read lyrics-timing.json and never transcribe again. All times are song time.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import beats as beatmod, song  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("song"); ap.add_argument("lyrics")
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stem"); ap.add_argument("--stem-start", type=float, default=0.0)
    ap.add_argument("--model", default=song.WHISPER_MODEL)
    ap.add_argument("--prompt-chars", type=int, default=900)
    ap.add_argument("--refresh-whisper", action="store_true")
    ap.add_argument("--set", action="append", default=[], metavar="LINE=START:END",
                    help="hand-correct a lyric line (index in lyrics.txt): its words are re-placed and the line is marked manual")
    ap.add_argument("--lines", help="first:last lyric line index in the section (default: whisper decides)")
    ap.add_argument("--rel-db", type=float, default=-24.0, help="burst threshold relative to the vocal peak")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)

    stem, stem_t0 = song.ensure_stem(a.song, a.start, a.end, a.out, a.stem, a.stem_start)
    x = song.load_audio(stem, start=max(0.0, a.start - stem_t0), dur=a.end - a.start)
    t0 = max(a.start, stem_t0)
    env = song.envelope_db(x)
    bursts = song.bursts_from_env(env, rel_db=a.rel_db, min_gap=0.1, t0=t0)

    lyr = song.parse_lyrics(a.lyrics)
    lyr_by_idx = {L["index"]: L for L in lyr}
    prompt = ", ".join(L["text"] for L in lyr)[:a.prompt_chars]
    # whisper sees exactly the section audio (stem cropped to the section)
    import soundfile as sf
    crop = os.path.join(a.out, "work", "section-stem.wav")
    os.makedirs(os.path.dirname(crop), exist_ok=True)
    sf.write(crop, x, song.SR)
    toks = song.whisper_words(crop, a.out, prompt, a.model, a.refresh_whisper)
    peaks = song.pick_peaks(song.onset_env(x), t0=t0)
    btx = song.asr_bursts(x, bursts, t0, a.out, "", a.model)
    fresh = song.time_words(lyr, toks, bursts, t0=t0, peaks=peaks,
                           burst_texts=btx, lines=tuple(int(v) for v in a.lines.split(':')) if a.lines else None)

    tpath = os.path.join(a.out, "lyrics-timing.json")
    old = json.load(open(tpath)) if os.path.exists(tpath) else None
    lines = song.merge_timing(fresh, (old or {}).get("lines"))
    for spec in a.set:
        k, rng = spec.split("=")
        s0, e0 = (float(v) for v in rng.split(":"))
        pos = next((i for i, L in enumerate(lines) if L["index"] == int(k)), None)
        base = lines[pos] if pos is not None else {"index": int(k), "text": lyr_by_idx[int(k)]["text"],
                                                   "words": lyr_by_idx[int(k)]["words"]}
        new = song.set_line(base, s0, e0, bursts, peaks)
        if pos is None:
            lines.append(new)
        else:
            lines[pos] = new
    lines.sort(key=lambda L: L["index"])
    timing = {"version": 1, "song": os.path.basename(a.song), "section": [a.start, a.end],
              "note": "Edit start/end and set source to 'manual' (or locked: true). Re-runs keep those entries.",
              "lines": lines}
    json.dump(timing, open(tpath, "w"), indent=1, ensure_ascii=False)

    bm = beatmod.analyze(a.song)
    inside = lambda t: a.start - 1e-6 <= t <= a.end + 1e-6
    words = [dict(w, line=L["index"]) for L in lines for w in L["words"]]
    sj = {"version": 1, "song": os.path.abspath(a.song), "section": [a.start, a.end], "stem": os.path.abspath(stem),
          "stem_start": stem_t0, "bpm": bm.bpm if bm else None,
          "beats": [round(t, 3) for t in (bm.beats if bm else []) if inside(t)],
          "downbeats": [round(t, 3) for t in (bm.downbeats if bm else []) if inside(t)],
          "bursts": [list(b) for b in bursts], "burst_text": btx,
          "phrases": [{"line": L["index"], "text": L["text"], "start": L["start"], "end": L["end"]} for L in lines],
          "words": words, "whisper_tokens": [[t, round(s + t0, 3), round(e + t0, 3)] for t, s, e in toks]}
    json.dump(sj, open(os.path.join(a.out, "song.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(a.out, "lyrics.lrc"), "w", encoding="utf-8").write(song.to_lrc(lines))
    open(os.path.join(a.out, "lyrics.srt"), "w", encoding="utf-8").write(song.to_srt(lines))
    n_w = sum(1 for w in words if w["source"] == "whisper")
    print(f"bpm {sj['bpm']}  bursts {len(bursts)}  lines {len(lines)}  words {len(words)} "
          f"(whisper {n_w}, interpolated {sum(1 for w in words if w['source'] == 'interpolated')}, "
          f"manual {sum(1 for w in words if w['source'] == 'manual')})")
    return sj


if __name__ == "__main__":
    main()
