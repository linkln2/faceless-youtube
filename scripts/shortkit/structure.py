"""Bar-based video structure -> seconds, cuts, shots, SFX events and music segments.

A video spec can describe its timeline musically instead of in seconds:

  "structure": {
    "beats_per_bar": 4,
    "sections": [
      {"name": "dark", "bars": 3, "cut_every": 2, "label": "DARK KAWAII",
       "shots": {"source": "danceA", "source_in": 0.0, "framings": ["left-wide", "left-close"]}},
      {"name": "together", "beats": 2, "shots": {"source": "doorway", "align": {"source_time": 3.0, "to": "end"}}},
      {"name": "blackout", "beats": 2, "music": "silent", "continues": true,
       "events": {"stop": ["start"], "build": ["end"]}},
      {"name": "drop", "bars": 5, "drop": true, "events": {"section": ["start"]}, ...},
      ...
    ]
  }

Section length: bars and/or beats. Every section start is a cut unless "continues": true (the picture carries on).
cut_every N: extra cuts every N beats inside the section. "music": "silent" removes the music there (the track keeps
its alignment either side, so it resumes exactly where it would have been). "drop": true marks where the track's
drop_s must land. events: kind -> ["start" | "end" | beats from the section start].
Shots: each shot between two cuts takes the section's source, a framing from `framings` (cycled), and a source time
that runs continuously from `source_in` (or from `align`: source_time lands on the section's start/end).
`last` overrides the final shot of a section (e.g. another source when a clip is too short).
Speed: "speed": k for every shot of the section, "speed_ramp": {"shots": n, "speed": k, "from": "start"|"end"} for the
first / last n shots; sped-up shots use k x their length of source. "wrap_to": t loops the source back to t when the
footage would run out.

Exact timing (optional): "seconds": x gives a section a length in seconds instead of bars / beats (narration-led
sections); "cuts_at": [beats] and "cuts_at_s": [seconds] add cuts at exact offsets from the section start, e.g. on the
frame where an outfit changes ("cuts_at_s": [2.4] with shots.align putting that source moment on the cut).

resolve() needs only a tempo: the selected track's detected BPM, or the spec's nominal_bpm when no track is chosen yet.
"""


def _len_beats(sec, bpb, period=None):
    nb = sec.get("bars", 0) * bpb + sec.get("beats", 0)
    if sec.get("seconds") is not None:  # a length in seconds, kept as (fractional) beats so the timeline stays one clock
        nb = nb + float(sec["seconds"]) / period
    return nb


def _whole(x):
    return int(round(x)) if abs(x - round(x)) < 1e-9 else round(x, 4)


def resolve(structure, bpm, sources=None, fps=30):
    """Returns {'duration', 'period', 'sections', 'cuts', 'shots', 'events', 'silent', 'drop_at', 'warnings'}."""
    bpb = int(structure.get("beats_per_bar", 4))
    period = 60.0 / float(bpm)
    sources = sources or {}
    fr = lambda t: round(round(t * fps) / fps, 4)
    t_beats, out_secs, cuts, shots, events, silent, warn = 0, [], [], [], {}, [], []
    drop_at = None
    for sec in structure["sections"]:
        nb = _len_beats(sec, bpb, period)
        if nb <= 0:
            raise ValueError(f"section {sec.get('name')!r} has no length")
        st, en = t_beats * period, (t_beats + nb) * period
        name = sec.get("name", f"s{len(out_secs) + 1}")
        out_secs.append({"name": name, "start": fr(st), "end": fr(en), "beats": nb,
                         "bar": int(t_beats // bpb) + 1, "beat": _whole(t_beats % bpb + 1), "label": sec.get("label")})
        sec_cuts = [] if (sec.get("continues") or t_beats == 0) else [st]
        if sec.get("cut_every"):
            k, i = int(sec["cut_every"]), 1
            while i * k < nb - 1e-9:
                sec_cuts.append(st + i * k * period)
                i += 1
        extra = [st + float(b) * period for b in sec.get("cuts_at", [])] + [st + float(x) for x in sec.get("cuts_at_s", [])]
        if extra:  # exact cuts inside the section (frame-accurate: every cut is rounded to a frame below)
            bad = [round(c - st, 4) for c in extra if not st + 1e-9 < c < en - 1e-9]
            if bad:
                raise ValueError(f"section {sec.get('name')!r}: cuts_at {bad} s are outside the section (0-{en - st:.3f} s)")
            head = sec_cuts[:1] if sec_cuts and abs(sec_cuts[0] - st) < 1e-9 else []
            rest = sorted({round(c, 6) for c in sec_cuts[len(head):] + extra})
            sec_cuts = head + rest
        cuts += [fr(c) for c in sec_cuts]
        for kind, where in (sec.get("events") or {}).items():
            for w in where:
                t = st if w == "start" else en if w == "end" else st + float(w) * period
                events.setdefault(kind, []).append(fr(t))
        if sec.get("label"):
            events.setdefault("label", []).append(fr(st))
        if sec.get("music") == "silent":
            silent.append((fr(st), fr(en)))
        if sec.get("drop"):
            drop_at = fr(st)
        sh = sec.get("shots")
        if sh:
            bounds = [st] + [c for c in sec_cuts if c > st + 1e-9] + [en]
            src = sh["source"]
            if "align" in sh:
                anchor = st if sh["align"].get("to", "start") == "start" else en
                src_in = float(sh["align"]["source_time"]) - (anchor - st)
            else:
                src_in = float(sh.get("source_in", 0.0))
            framings = sh.get("framings") or [sh.get("framing", "fill")]
            n_shots, ramp = len(bounds) - 1, sh.get("speed_ramp")
            ramped = set()
            if ramp:
                k = int(ramp.get("shots", 1))
                ramped = set(range(n_shots - k, n_shots) if ramp.get("from", "start") == "end" else range(k))
            clock, dur_src = src_in, sources.get(src, {}).get("duration")
            for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
                sp = float(ramp["speed"]) if i in ramped else float(sh.get("speed", 1.0))
                need = (b - a) * sp
                if dur_src and sh.get("wrap_to") is not None and clock + need > dur_src + 1e-3:
                    clock = float(sh["wrap_to"])  # footage would run out: loop back into the clip
                shot = {"section": name, "start": fr(a), "end": fr(b), "source": src, "source_in": round(clock, 4),
                        "framing": framings[i % len(framings)], "speed": sp}
                if i == n_shots - 1 and sh.get("last"):
                    shot.update(sh["last"])
                shots.append(shot)
                clock += need
        elif not sec.get("continues"):
            warn.append(f"section {name!r} has no shots")
        if sec.get("continues") and shots:  # the previous shot carries on through this section
            shots[-1]["end"] = fr(en)
        t_beats += nb
    for s in shots:
        d = sources.get(s["source"], {}).get("duration")
        need = s["source_in"] + (s["end"] - s["start"]) * s.get("speed", 1.0)
        if sources.get(s["source"], {}).get("still"):
            continue
        if s["source_in"] < -1e-6:
            warn.append(f"{s['section']}: {s['source']} would start at {s['source_in']:.2f} s (before the clip)")
        if d is not None and need > d + 1e-3:
            warn.append(f"{s['section']} {s['start']}-{s['end']} s: {s['source']} needs {need:.2f} s, clip is {d:.2f} s")
    return {"duration": fr(t_beats * period), "period": period, "bpm": float(bpm), "sections": out_secs,
            "cuts": sorted(set(cuts)), "shots": shots, "events": events, "silent": silent, "drop_at": drop_at,
            "warnings": warn}


def music_segments(resolved, track_drop_s=None, fade_out=0.0, restart_s=None):
    """Music segments around the silent sections. By default every segment shares one alignment, so the track resumes
    after a silence exactly where it would have been: the drop (track_drop_s) on the 'drop' section, else the track's
    first downbeat on 0. With restart_s (track time of bar 1), the track starts there and RESTARTS from it after every
    silence - for short loops without a drop of their own (the restart becomes the drop)."""
    total, silent = resolved["duration"], resolved["silent"]
    edges, t = [], 0.0
    for a, b in silent:
        if a > t:
            edges.append((t, a))
        t = b
    if t < total:
        edges.append((t, total))
    segs = []
    for a, b in edges:
        s = {"start": a, "end": b, "fade_out": fade_out if b < total else 0.12}
        if restart_s is not None:
            s.update(at=a, drop_s=float(restart_s))
        elif track_drop_s is not None and resolved["drop_at"] is not None:
            s.update(at=resolved["drop_at"], drop_s=float(track_drop_s))
        else:
            s.update(at=0.0)
        segs.append(s)
    return segs


def audio_spec(spec, resolved, track=None, narration=None):
    """The audio_plan spec for a structured video (music, cuts and SFX events from the structure).
    narration: resolved [{"file", "at"}] lines (shortkit.narration.for_audio_plan); default: the spec's own list."""
    m = dict(spec.get("music") or {})
    drop_s = m.get("drop_s", track.drop_s if track is not None else None)
    restart = None
    if m.get("restart_after_silence"):
        restart = m.get("downbeat", track.downbeat_s if track is not None else None) or 0.0
    m["segments"] = music_segments(resolved, drop_s, float(m.get("blackout_fade", 0.0)), restart)
    if track is not None:
        m["file"] = track.file if track.listed else track.path
        m.setdefault("allow_unlisted", not track.listed)
    for k in ("nominal_bpm", "blackout_fade", "restart_after_silence", "licence_note"):
        m.pop(k, None)
    sfx = dict(spec.get("sfx") or {})
    ev = {k: list(v) for k, v in resolved["events"].items()}
    for k, v in (sfx.get("events") or {}).items():
        ev.setdefault(k, []).extend(v)
    sfx["events"] = ev
    return {"id": spec.get("id", ""), "duration": resolved["duration"], "fps": spec.get("fps", 30),
            "platforms": spec.get("platforms", ["yt"]),
            "narration": narration if narration is not None else spec.get("narration", []),
            "music": m if spec.get("music") else None, "cuts": resolved["cuts"], "lock": resolved["cuts"],
            "snap": None, "sfx": sfx}
