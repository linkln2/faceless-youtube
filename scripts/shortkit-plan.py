#!/usr/bin/env python3
"""Plan a structured video from its spec, without touching FilmCraft: timeline, shots, music, SFX, and what is missing.

  ~/.venvs/shortkit/bin/python scripts/shortkit-plan.py "videos/<folder>/spec.json" [--out plan.json]

Steps: pick the music track for the spec's style (licence-checked), detect its tempo (cached), resolve the bar-based
structure at that tempo (or at music.nominal_bpm when no track is available yet), place the narration lines, time the
subtitles from the narration audio, resolve the transitions, build the audio plan, and check that every source clip
exists and is long enough. Read-only except --out.

PROBLEMS are faults to fix in the spec before export (--strict exits 1 when there are any); WARNINGS are notes.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import audio_plan, beats as B, effects, house, library, narration, paths, structure, styles, subtitles  # noqa: E402


def source_info(spec, base):
    out = {}
    for key, s in (spec.get("sources") or {}).items():
        f = s.get("file")
        p = os.path.join(base, f) if f else None
        info = {"file": f, "exists": bool(p and os.path.exists(p)), "still": bool(s.get("still")),
                "status": s.get("status", "")}
        if info["exists"] and not info["still"]:
            info["duration"] = B._duration_of(p) or _probe_duration(p)
        elif not info["exists"]:
            info["duration"] = s.get("expected_duration")
        out[key] = info
    return out


def _probe_duration(p):
    import subprocess
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    try:
        return float(o.stdout.strip())
    except ValueError:
        return None


def build(spec_path):
    spec = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    st = house.style(spec)
    fps = spec.get("fps", st["frame"]["fps"])
    m = spec.get("music") or {}
    notes, track, bm = [], None, None
    if spec.get("music"):
        try:
            track = library.select_track(m.get("style"), tuple(spec.get("platforms", ("yt",))), spec.get("id", ""),
                                         m.get("file"), allow_unlisted=bool(m.get("allow_unlisted")))
            bm = B.analyze(track.path, bpm=m.get("bpm"), downbeat=m.get("downbeat", track.downbeat_s),
                           bpm_range=styles.get(m["style"]).bpm_range)
        except library.LibraryError as e:
            notes.append(f"NO TRACK YET: {e}")
    bpm = bm.bpm if bm else float(m.get("nominal_bpm", 120))
    if track is not None and track.drop_s is not None and bm is not None:  # hand-entered drop -> nearest downbeat
        near = min(bm.downbeats or bm.beats, key=lambda d: abs(d - track.drop_s))
        if abs(near - track.drop_s) <= 0.12:
            track.drop_s = near
        else:
            notes.append(f"drop_s {track.drop_s} is {abs(near - track.drop_s):.2f} s from the nearest bar start")
    elif track is not None and track.drop_s is None and not m.get("restart_after_silence"):
        notes.append(f"{track.file} has no drop_s in tracks.csv: the drop will not be placed on the 'drop' section")
    sources = source_info(spec, base)
    res = structure.resolve(spec["structure"], bpm, sources, fps)
    narr = narration.resolve(spec, base, st, res["sections"], res["period"])
    plan = audio_plan.plan(structure.audio_spec(spec, res, track, narration.for_audio_plan(narr))) if track else None
    sub = subtitles.build(spec, base, st, narr, res["duration"], fps)
    transitions, t_problems = effects.transition_targets(spec, res["shots"], fps, st)
    problems = ([f"unknown house-style key {k} (see scripts/shortkit/house_style.json)" for k in house.unknown_keys(spec)]
                + narration.problems(narr, res["duration"]) + subtitles.problems(sub, narr, res["duration"]) + t_problems)
    missing = [f"{k}: {v['file'] or '(not generated yet)'} {v['status']}".strip()
               for k, v in sources.items() if not v["exists"]]
    return {"spec": paths.rel(spec_path), "tempo": {"bpm": round(bpm, 3), "from": "track" if bm else "nominal_bpm"},
            "duration": res["duration"], "sections": res["sections"], "shots": res["shots"], "cuts": res["cuts"],
            "events": res["events"], "silent": res["silent"], "drop_at": res["drop_at"], "audio_plan": plan,
            "missing_sources": missing, "warnings": notes + res["warnings"] + (plan["warnings"] if plan else []),
            "narration": narr, "subtitles": sub, "transitions": transitions, "problems": problems, "fps": fps,
            "label_lines": sum(len(v) if isinstance(v := (spec.get("labels") or {}).get(s["name"]), list) and v
                               else 1 if s["label"] else 0 for s in res["sections"]),
            "qc": spec.get("qc") or {}}


def show(r):
    print(f"{r['spec']}: {r['duration']} s at {r['tempo']['bpm']} BPM ({r['tempo']['from']})")
    print("\nSECTIONS")
    for s in r["sections"]:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f}  bar {s['bar']:>2} beat {s['beat']}  {s['beats']:>2} beats  "
              f"{s['name']:<9} {s['label'] or ''}")
    print("\nSHOTS")
    for s in r["shots"]:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f}  {s['section']:<9} {s['source']:<8} from {s['source_in']:5.2f} s  "
              f"{s['framing']}")
    print("\nEVENTS", json.dumps(r["events"]))
    print("MUSIC SILENT", r["silent"], "| DROP AT", r["drop_at"])
    p = r["audio_plan"]
    if p:
        mu = p["music"]
        print(f"\nMUSIC {mu['file'] if mu else '-'}  beatmap {p['beatmap']}")
        for s in (mu or {}).get("segments", []):
            print(f"  {s['start']:6.2f}-{s['end']:6.2f}  source from {s['source_in']:.2f} s")
        print(f"SFX {len(p['sfx'])} on {p['sfx_lanes']} lanes:")
        for s in sorted(p["sfx"], key=lambda s: s["time"]):
            print(f"  {s['time']:6.2f}  {s['event']:<8} {s['file']}")
    if r.get("narration"):
        print("\nNARRATION")
        for n in r["narration"]:
            flag = "MISSING" if not n["exists"] else "STALE" if n["stale"] else ""
            print(f"  {n['at']:6.2f}-{n['end']:6.2f}  {os.path.basename(n['file']):<12} {flag:<7} {(n['text'] or '')[:70]}")
    if r.get("subtitles"):
        sub = r["subtitles"]
        print(f"\nSUBTITLES {len(sub['cues'])} cues, mode {sub['mode']}, from {sub['source']} -> {paths.rel(sub['srt'])}")
        for c in sub["cues"]:
            print(f"  {c['start']:6.2f}-{c['end']:6.2f}  {' / '.join(c['lines'])}")
    if r.get("transitions"):
        print("\nTRANSITIONS " + ", ".join(f"{t['label']} ({t['frames']}f)" for t in r["transitions"]))
    if r["missing_sources"]:
        print("\nMISSING SOURCES"); [print("  " + m) for m in r["missing_sources"]]
    if r["warnings"]:
        print("\nWARNINGS"); [print("  " + w) for w in r["warnings"]]
    if r.get("problems"):
        print("\nPROBLEMS (fix before export)"); [print("  " + w) for w in r["problems"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true", help="print the plan as JSON instead of the readable summary")
    ap.add_argument("--strict", action="store_true", help="exit 1 when the plan has PROBLEMS")
    a = ap.parse_args()
    r = build(a.spec)
    print(json.dumps(r, indent=1, default=str, ensure_ascii=False)) if a.json else show(r)
    if a.out:
        json.dump(r, open(a.out, "w"), indent=1, default=str)
    if a.strict and r["problems"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
