#!/usr/bin/env python3
"""Storyboard + Flow prompts for a music-first singing short, from the corrected lyric timing.

  ~/.venvs/shortkit/bin/python scripts/shortkit-storyboard.py <storyboard-config.json> --out <dir>
        [--only-lines 8,9,11]            only these lyric lines in new-takes.md
        [--align-report align-report.json]   lines the aligner flagged "needs_new_take" go to new-takes.md

Config (JSON): {"timing": "song/lyrics-timing.json", "window": [15.0, 30.2] (song s), "song_offset": 2.12,
  "character": "<identity block>", "outfit": "<outfit block>", "sing_ratio": 0.65, "max_syl_rate": 5.5,
  "min_sing_s": 0.7, "max_sing_s": 6.0, "lead_s": 1.0, "clip_s": 8.0, "dance_sources": [{"key","file","framings"}],
  "dance_moves": [...], "music": {...spec music block...}, "spec_id": "..."}
Writes storyboard.json, shot-sheet.md, spec.draft.json (shortkit spec; singing takes are placeholders) and, when
asked, new-takes.md. Reads lyrics-timing.json only: never transcribes. Nothing is generated.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import song as S, storyboard as SB  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config"); ap.add_argument("--out", required=True)
    ap.add_argument("--only-lines"); ap.add_argument("--align-report")
    a = ap.parse_args(argv)
    cfg = json.load(open(a.config))
    base = os.path.dirname(os.path.abspath(a.config))
    tp = cfg["timing"] if os.path.isabs(cfg["timing"]) else os.path.join(base, cfg["timing"])
    lines = S.load_timing(tp)["lines"]
    off = float(cfg.get("song_offset", 0.0))
    shots = SB.build(lines, cfg["window"], off, cfg)
    os.makedirs(a.out, exist_ok=True)
    json.dump({"window": cfg["window"], "song_offset": off, "shots": shots}, open(os.path.join(a.out, "storyboard.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(a.out, "shot-sheet.md"), "w").write(SB.shot_sheet(shots, cfg))
    json.dump(SB.draft_spec(shots, cfg, cfg.get("spec_id", "draft-singing")), open(os.path.join(a.out, "spec.draft.json"), "w"), indent=2, ensure_ascii=False)
    want = set()
    if a.only_lines:
        want |= {int(x) for x in a.only_lines.split(",")}
    if a.align_report:
        want |= {r["line"] for r in json.load(open(a.align_report))["shots"] if r["needs_new_take"]}
    if want:
        # lines that the storyboard turned into dance cutaways still get a prompt here (the aligner asked for a take)
        extra = []
        for L in lines:
            if L["index"] in want:
                sh = next((s for s in shots if s.get("line_index") == L["index"] and s["type"] == "singing"), None)
                if sh is None:
                    syl, dur, rate = SB.line_stats(L)
                    s = {"line": L, "syl": syl, "dur": dur, "rate": rate}
                    ex, hd, ge, ca = SB.describe(s, len(extra))
                    sh = {"id": f"line{L['index']}", "lyric": L["text"], "song": [L["start"], L["end"]], "phrase": [L["start"], L["end"]],
                          "line_index": L["index"], "syllables": syl, "syllables_per_s": round(rate, 2), "expression": ex, "head_move": hd, "gesture": ge,
                          "camera": ca, "duration": dur, "reason": "",
                          "video": [round(L["start"] - off, 2), round(L["end"] - off, 2)]}
                    sh["flow_prompt"] = SB.flow_prompt({**s, **sh}, cfg["character"], cfg["outfit"], cfg.get("lead_s", 1.0), cfg.get("clip_s", 8.0),
                                                       cfg.get("setting", "bright dancehall-style studio with warm coloured lights"))
                extra.append(sh)
        md = ["# New takes to generate in Google Flow (nothing has been generated)\n"]
        for s in extra:
            md += [f"## Line {s.get('line_index', '')} - {s['lyric']}", f"- Song {s['phrase'][0]:.2f}-{s['phrase'][1]:.2f} s ({s['phrase'][1] - s['phrase'][0]:.2f} s, "
                   f"{s['syllables']} syllables, {s['syllables_per_s']} syl/s); video {s['video'][0]:.2f}-{s['video'][1]:.2f} s",
                   "", "```", s["flow_prompt"], "```", ""]
        open(os.path.join(a.out, "new-takes.md"), "w").write("\n".join(md))
    print(f"{len(shots)} shots: {sum(1 for s in shots if s['type'] == 'singing')} singing, "
          f"{sum(1 for s in shots if s['type'] == 'dance')} dance -> {a.out}")
    return shots


if __name__ == "__main__":
    main()
