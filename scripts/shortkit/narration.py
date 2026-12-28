"""Narration lines of a spec: approved wording, generated files, and where each line sits on the timeline.

Spec forms (both keep working):
  "narration": [{"file": "videos/<folder>/audio/vo_N1.wav", "at": 0.05}, ...]     ready-made files (as v011)
  "narration": {"voice": "af_bella", "speed": 1.0, "lines": [
      {"text": "Club girls versus a housewife.", "at": 0.05},                     approved wording = caption wording
      {"text": "Who wins?", "spoken": "Who wins??", "section": "vote", "beats": 1},  spoken: TTS respelling only
      {"text": "Tell us in the comments!"}                                        no time: follows the previous line
  ]}
A line's file defaults to <video>/audio/vo_<nn>.wav; "file" overrides it (relative to the video folder, or to the
workspace when it starts with "videos/"). Generate missing files with scripts/shortkit-narrate.py (Kokoro, local).

lines()    text + file per line, no timings (needs no tempo; used by the narrate command)
resolve()  adds at / duration / end; a line with no file yet gets an estimated duration and estimated=True
"""
import hashlib, json, os

from . import paths

SIDECAR = "narration.json"


def _cfg(spec, st):
    n = spec.get("narration")
    over = {k: v for k, v in n.items() if k != "lines"} if isinstance(n, dict) else {}
    return {**st["narration"], **over}


def _raw_lines(spec):
    n = spec.get("narration") or []
    return list(n.get("lines") or []) if isinstance(n, dict) else list(n)


def _path(base, f):
    if os.path.isabs(f):
        return f
    in_video = os.path.join(base, f)
    return in_video if os.path.exists(in_video) or not f.startswith("videos" + os.sep) else os.path.join(paths.ROOT, f)


def signature(spoken, voice, speed, lang):
    return hashlib.sha256(json.dumps([spoken, voice, float(speed), lang]).encode()).hexdigest()[:16]


def read_sidecar(folder):
    p = os.path.join(folder, SIDECAR)
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"lines": {}}


def _duration(path):
    import soundfile as sf
    try:
        return round(sf.info(path).duration, 4)
    except Exception:
        return None


def lines(spec, base, st):
    """[{index, text, spoken, file, exists, voice, speed, lang, sig, stale, has_text}] in spec order."""
    cfg = _cfg(spec, st)
    folder = os.path.join(base, cfg["folder"])
    side = read_sidecar(folder)["lines"]
    out = []
    for i, ln in enumerate(_raw_lines(spec), 1):
        text = ln.get("text")
        spoken = ln.get("spoken") or text
        voice, speed, lang = ln.get("voice", cfg["voice"]), float(ln.get("speed", cfg["speed"])), ln.get("lang", cfg["lang"])
        f = _path(base, ln["file"]) if ln.get("file") else os.path.join(folder, f"vo_{i:02}.wav")
        sig = signature(spoken, voice, speed, lang) if spoken else None
        rec = side.get(os.path.basename(f)) or {}
        out.append({"index": i, "text": text, "spoken": spoken, "file": f, "exists": os.path.exists(f),
                    "voice": voice, "speed": speed, "lang": lang, "sig": sig, "has_text": bool(text),
                    # stale: the file was generated from other words / another voice than the spec asks for now
                    "stale": bool(sig and os.path.exists(f) and rec.get("sig") not in (None, sig)),
                    "_raw": ln})
    return out


def resolve(spec, base, st, sections=None, period=None):
    """lines() plus at / duration / end / estimated for each line. sections: structure.resolve()['sections']."""
    cfg = _cfg(spec, st)
    by_name = {s["name"]: s for s in (sections or [])}
    out, prev_end = [], None
    for ln in lines(spec, base, st):
        raw = ln.pop("_raw")
        dur = _duration(ln["file"]) if ln["exists"] else None
        ln["estimated"] = dur is None
        if dur is None:
            dur = round(len(ln["spoken"] or "") / float(cfg["estimate_chars_per_s"]) / max(0.1, ln["speed"]), 2)
        if isinstance(raw.get("at"), (int, float)):
            at = float(raw["at"])
        elif raw.get("section") is not None:
            if raw["section"] not in by_name:
                raise ValueError(f"narration line {ln['index']}: unknown section {raw['section']!r}")
            at = by_name[raw["section"]]["start"] + float(raw.get("beats", 0)) * float(period or 0) + float(raw.get("offset", 0))
        else:
            at = float(cfg.get("first_at", 0.05)) if prev_end is None else prev_end + float(raw.get("gap", cfg["gap_s"]))
        ln.update(at=round(at, 4), duration=dur, end=round(at + dur, 4))
        prev_end = ln["end"]
        out.append(ln)
    return out


def problems(resolved, total=None):
    """Human-readable faults: missing / stale files, overlapping lines, speech past the end of the video."""
    out = []
    for ln in resolved:
        if not ln["exists"]:
            out.append(f"narration line {ln['index']} has no audio yet ({os.path.basename(ln['file'])}): run shortkit-narrate")
        elif ln["stale"]:
            out.append(f"narration line {ln['index']} audio was generated from different words or voice: re-run shortkit-narrate")
    for a, b in zip(resolved, resolved[1:]):
        if b["at"] < a["end"] - 1e-3:
            out.append(f"narration line {b['index']} starts at {b['at']} s, before line {a['index']} ends ({a['end']} s)")
    if total is not None:
        for ln in resolved:
            if ln["end"] > total + 1e-3:
                out.append(f"narration line {ln['index']} ends at {ln['end']} s, after the video ({total} s)")
    return out


def for_audio_plan(resolved):
    """The audio_plan 'narration' list: only lines whose audio exists (ducking is measured from the files)."""
    return [{"file": paths.rel(ln["file"]), "at": ln["at"]} for ln in resolved if ln["exists"]]
