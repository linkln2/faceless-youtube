#!/usr/bin/env python3
"""Syllable-level time alignment of sung clips to the song, written straight into a shortkit spec.

  ~/.venvs/shortkit/bin/python scripts/shortkit-align.py "<spec.json>" --config <align.json> [--dry-run]

For every singing shot named in the config: the clip's own a cappella audio is compared with the song's vocal stem
(onset-strength + level DTW), several syllable landmarks are matched, and the shot is split into constant-speed
sub-shots (speed 0.85-1.25, >= 0.5 s each, no backward jumps) that put those landmarks on the song's syllables.
The spec is rewritten (singing sections only; every other section is left byte for byte). The first run saves the
untouched spec as <spec>.before-align.json; later runs always start from that file, so re-running is idempotent.
Also writes align-report.json next to the spec (landmarks, before/after residual in ms, flags, new-take list).

align.json:
  {"song_json": "song/song.json", "timing": "song/lyrics-timing.json", "offset": 2.12,   (offset: song time at video 0;
   default spec music.downbeat)  "window": [15.0, 24.1],  (optional: ignore shots outside, song time)
   "shots": [{"section": "wonder", "line": 7, "clip_window": [3.8, 7.2], "framings": ["mid", "face"],
              "audio": "song/clipstems/x.wav"}, ...]}  ("audio": optional vocal stem of the clip, for takes with background sound)
`line` is the lyrics.txt line index in lyrics-timing.json (corrected times). Shots whose residual stays large or
whose speed would leave 0.85-1.25 are listed under "needs_new_take".
"""
import argparse, json, os, shutil, sys
from decimal import Decimal

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import beats as beatmod, lipalign as LA, song as S, structure  # noqa: E402

POOR_RMS_MS = 100.0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--config", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    folder = os.path.dirname(os.path.abspath(a.spec))
    cfg = json.load(open(a.config))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(folder, p)
    backup = a.spec[:-5] + ".before-align.json"
    if not os.path.exists(backup):
        shutil.copy(a.spec, backup)
    spec = json.load(open(backup))
    sj = json.load(open(rel(cfg["song_json"])))
    timing = S.load_timing(rel(cfg["timing"]))
    lines = {L["index"]: L for L in timing["lines"]}
    offset = float(cfg.get("offset", spec["music"]["downbeat"]))
    bm = beatmod.analyze(spec["music"]["file"] if os.path.exists(spec["music"]["file"]) else rel(os.path.basename(spec["music"]["file"])))
    bpm = bm.bpm if bm else float(spec["music"]["nominal_bpm"])
    res = structure.resolve(spec["structure"], bpm, fps=spec.get("fps", 30))
    by_sec = {}
    for sh in res["shots"]:
        by_sec.setdefault(sh["section"], []).append(sh)

    stem = S.load_audio(sj["stem"])
    stem_t0 = float(sj.get("stem_start", 0.0))
    clips = {}
    report, new_secs = [], {}
    for sc in cfg["shots"]:
        name = sc["section"]
        shs = by_sec[name]
        assert len(shs) == 1, f"{name}: one shot per section expected"
        sh = shs[0]
        line = lines[int(sc["line"])]
        lo, hi = (cfg.get("window") or [-1e9, 1e9])
        if not (lo - 1e-6 <= sh["start"] + offset and sh["end"] + offset <= hi + 1.0):
            continue
        src_key = sh["source"]
        src = spec["sources"][src_key]
        akey = sc.get("audio") or src["file"]  # optional: a cleaned (Demucs vocal) copy of the clip's audio
        if akey not in clips:
            clips[akey] = S.load_audio(rel(akey))
        cx = clips[akey]
        cdur = len(cx) / S.SR
        ws = line["words"]
        w0, w1 = sc.get("words") or [0, len(ws) - 1]  # word range of the line this shot sings
        p0, p1 = ws[w0]["start"], ws[w1]["end"]
        ph = (p0 - 0.1, p1 + 0.1)
        cp = sc.get("clip_phrase")  # approximate start / end of that phrase in the clip
        win = sc.get("clip_window") or ([max(0.0, cp[0] - 0.4), min(cdur, cp[1] + 0.5)] if cp else [0.0, cdur])
        al = LA.align_phrase(stem, cx, stem_t0, ph, win, clip_phrase=cp)
        lm = [m for m in al["landmarks"] if p0 - 0.05 <= m[0] <= p1 + 0.05]
        line = dict(line, start=p0, end=p1)
        before_shot = [{"start": sh["start"], "end": sh["end"], "source_in": sh["source_in"], "speed": sh["speed"]}]
        pieces, info = LA.split_shots(lm, offset, sh["start"], sh["end"], clip_dur=cdur, fps=spec.get("fps", 30))
        pieces_s = [{k: p[k] for k in ("start", "end", "source_in", "speed")} for p in pieces]
        r_before = LA.residuals(lm, before_shot, offset)
        r_after = LA.residuals(lm, pieces_s, offset)
        sb, sa = LA.stats(r_before), LA.stats(r_after)
        ratio = None
        if len(lm) >= 2 and lm[-1][0] > lm[0][0]:
            ratio = round((lm[-1][1] - lm[0][1]) / (lm[-1][0] - lm[0][0]), 2)
        flags = list(info.get("flags", [])) + ([info["flag"]] if info.get("flag") else [])
        if len(lm) < 3:
            flags.append("fewer than 3 landmarks")
        if sa.get("rms_ms", 0) > POOR_RMS_MS:
            flags.append(f"residual rms {sa['rms_ms']} ms after fit")
        framings = sc.get("framings") or [sh["framing"]]
        if len(pieces) > 1 and len(framings) < 2:
            flags.append("same framing across a jump cut")
        # sections: boundaries are frames; the last piece keeps the original section length exactly
        orig = next(s for s in spec["structure"]["sections"] if s["name"] == name)
        total = Decimal(str(orig["seconds"]))
        secs, used = [], Decimal(0)
        for k, p in enumerate(pieces):
            last = k == len(pieces) - 1
            d = total - used if last else Decimal(str(round(p["end"] - p["start"], 6))).quantize(Decimal("0.0001"))
            used += d
            fr = framings[k % len(framings)]
            secs.append({"name": name if k == 0 else f"{name}_{k + 1}", "seconds": float(d),
                         "shots": {"source": src_key, "source_in": round(p["source_in"], 4), "framing": fr,
                                   "speed": round(p["speed"], 4)}})
        new_secs[name] = secs
        report.append({"section": name, "line": int(sc["line"]), "text": line["text"], "song": [line["start"], line["end"]],
                       "video": [sh["start"], sh["end"]], "source": src_key, "clip_ratio": ratio,
                       "landmarks": [[round(t, 3), round(c, 3), bool(s)] for t, c, s in lm],
                       "before": {"source_in": sh["source_in"], "speed": sh["speed"], **sb, "residual_ms": r_before},
                       "after": {**sa, "residual_ms": r_after},
                       "pieces": [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()} for p in pieces],
                       "flags": flags, "needs_new_take": bool(flags and any(
                           f.startswith(("residual", "speed limit", "fewer", "backward", "outside", "no ")) for f in flags))})
    out = json.loads(json.dumps(spec))
    secs_out = []
    for s in out["structure"]["sections"]:
        secs_out.extend(new_secs.get(s["name"], [s]))
    out["structure"]["sections"] = secs_out
    # the build must not move any other cut: compare resolved cuts of untouched sections
    r0 = structure.resolve(spec["structure"], bpm, fps=spec.get("fps", 30))
    r1 = structure.resolve(out["structure"], bpm, fps=spec.get("fps", 30))
    keep = {s["name"] for s in spec["structure"]["sections"]} - set(new_secs)
    moved = [s["name"] for s in r0["sections"] if s["name"] in keep and
             next(t for t in r1["sections"] if t["name"] == s["name"])["start"] != s["start"]]
    if moved or abs(r0["duration"] - r1["duration"]) > 1e-6:
        sys.exit(f"ABORT: the rewrite would move other sections: {moved} / duration {r0['duration']} -> {r1['duration']}")
    rep = {"offset": offset, "bpm": bpm, "shots": report,
           "needs_new_take": [r["section"] for r in report if r["needs_new_take"]]}
    if not a.dry_run:
        json.dump(out, open(a.spec, "w"), indent=2, ensure_ascii=False)
        json.dump(rep, open(os.path.join(folder, "align-report.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{'section':10} {'line':>4} {'lm':>3} {'ratio':>5} {'before rms/max':>15} {'after rms/max':>14}  pieces (source_in x speed)  flags")
    for r in report:
        pcs = " | ".join(f"{p['start']:.2f}-{p['end']:.2f} @{p['source_in']:.2f}x{p['speed']:.2f}" for p in r["pieces"])
        print(f"{r['section']:10} {r['line']:>4} {len(r['landmarks']):>3} {str(r['clip_ratio']):>5} "
              f"{r['before'].get('rms_ms')}/{r['before'].get('max_abs_ms'):>6} {r['after'].get('rms_ms')}/{r['after'].get('max_abs_ms'):>6}  {pcs}  {r['flags']}")
    return rep


if __name__ == "__main__":
    main()
