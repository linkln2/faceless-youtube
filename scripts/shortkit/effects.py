"""Which cut gets which video transition (pure data; the builder applies it). Spec:

  "effects": {"transitions": [
      {"section": "drop", "effect": "flash", "frames": 6},             on the cut INTO the section (as before)
      {"section": "drop", "every_other_cut": "zoom_blur"},              every second cut inside it (as before)
      {"section": "drop", "cuts": [2, 4], "effect": "cross_zoom"},      shot numbers inside the section (1 = its first)
      {"section": "drop", "cuts": "all", "effect": "flash"},            every cut inside the section
      {"shot": 12, "effect": "flash"},                                  the cut into shot 12 of the whole video
      {"at": 11.0667, "effect": "dip", "color": [1, 1, 1, 1]},          the cut at this time (must be a cut)
      {"at_frame": 332, "effect": "flash", "seconds": 0.2, "align": "start"}   frame-accurate; length in seconds
  ]}
"frames" defaults to the house value; "seconds" converts at the spec's fps. "align": "center" | "start" | "end" pins
the transition (start: it begins exactly on the cut - use it when the incoming frame must not show early, e.g. an
outfit change); without it the builder tries the house order. A target that is not a cut is a problem, not a guess.
"""


def transition_targets(spec, shots, fps, st):
    """Returns (targets, problems). target: {shot (index into shots), effect, frames, align [..], color, label}."""
    fx = (spec.get("effects") or {}).get("transitions") or []
    house = st["transitions"]
    starts = [round(sh["start"] * fps) for sh in shots]
    targets, problems = [], []
    for n, tr in enumerate(fx, 1):
        frames = int(round(float(tr["seconds"]) * fps)) if "seconds" in tr else int(tr.get("frames", house["frames"]))
        align = [tr["align"]] if isinstance(tr.get("align"), str) else list(tr.get("align") or house["align"])
        effect = tr.get("every_other_cut") or tr.get("effect")
        if not effect:
            problems.append(f"transition {n}: no effect named")
            continue
        idx = [i for i, sh in enumerate(shots) if sh["section"] == tr.get("section")] if "section" in tr else []
        if "section" in tr and not idx:
            if not any(s.get("name") == tr["section"] for s in (spec.get("structure") or {}).get("sections", [])):
                problems.append(f"transition {n}: unknown section {tr['section']!r}")
            continue
        if "every_other_cut" in tr:
            hits = [i for i in idx[2::2] if i > 0]
        elif "cuts" in tr:
            if tr["cuts"] == "all":
                hits = [i for i in idx[1:]]
            else:
                bad = [k for k in tr["cuts"] if not 1 <= int(k) <= len(idx)]
                if bad:
                    problems.append(f"transition {n}: section {tr['section']!r} has {len(idx)} shots, no shot {bad}")
                hits = [idx[int(k) - 1] for k in tr["cuts"] if 1 <= int(k) <= len(idx) and idx[int(k) - 1] > 0]
        elif "shot" in tr:
            k = int(tr["shot"])
            hits = [k - 1] if 2 <= k <= len(shots) else []
            if not hits:
                problems.append(f"transition {n}: shot {k} is not a cut (the video has {len(shots)} shots)")
        elif "at" in tr or "at_frame" in tr:
            f = int(tr["at_frame"]) if "at_frame" in tr else round(float(tr["at"]) * fps)
            hits = [i for i, s in enumerate(starts) if s == f and i > 0]
            if not hits:
                near = min(starts[1:], key=lambda s: abs(s - f)) if len(starts) > 1 else None
                problems.append(f"transition {n}: no cut at frame {f} ({f / fps:.3f} s)"
                                + (f"; the nearest cut is frame {near} ({near / fps:.3f} s)" if near is not None else ""))
        else:
            hits = [idx[0]] if idx and idx[0] > 0 else []
        for i in hits:
            targets.append({"shot": i, "effect": effect, "frames": frames, "align": align, "color": tr.get("color"),
                            "params": tr.get("params"), "label": f"{effect} @{shots[i]['start']}"})
    return targets, problems
