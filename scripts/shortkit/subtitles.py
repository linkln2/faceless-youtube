"""Subtitle cues for a spec: wording from the APPROVED narration text, timing from the narration audio.

Spec:
  "subtitles": true                                    cues from the narration, house style
  "subtitles": {"mode": "track" | "text" | "srt" | "off",   track: FilmCraft caption track C1, burned in on export
                                                        text: styled text clips on a video track (pop-in animation)
                                                        srt: only write <video>/<id>.srt
                "cues": [{"start": 0.1, "end": 0.9, "text": "CLUB GIRLS"}, ...],   explicit cues (seconds), or
                                                        (text mode: a cue may add "color": "#ffd400", "size": 96)
                "file": "captions.srt",                                             a ready SRT in the video folder
                "margin": 0.24, "size": 60, ...}       any house "subtitles" key, for this video only
Absent or false: no subtitles (existing specs are unchanged).

Timing from narration: each line is split into cues that fit the house limit (max_lines x max_chars_per_line); the
line's measured duration is shared out by letters, then every inner boundary moves to the nearest real pause in the
audio when one is close. Cues never overlap and never outlast the video.
"""
import os, re

MODES = ("track", "text", "srt", "off")


def config(spec, st):
    s = spec.get("subtitles")
    if not s:
        return None
    cfg = dict(st["subtitles"])
    if isinstance(s, dict):
        cfg.update({k: v for k, v in s.items() if not k.startswith("_")})
    if cfg["mode"] not in MODES:
        raise ValueError(f"subtitles.mode {cfg['mode']!r}: choose one of {', '.join(MODES)}")
    return None if cfg["mode"] == "off" else cfg


def wrap(text, max_chars, max_lines):
    """Balanced line breaks; returns a list of lines (may exceed max_lines when the text is simply too long)."""
    words = text.split()
    if len(text) <= max_chars or len(words) < 2:
        return [text]
    best = None
    n = max(2, -(-len(text) // max_chars))  # lines needed
    if n == 2:  # try every break, keep the most even
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            score = (max(len(a), len(b)) > max_chars, abs(len(a) - len(b)))
            if best is None or score < best[0]:
                best = (score, [a, b])
        return best[1]
    out, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur]


def split_phrases(text, max_chars, max_lines):
    """Split a line of narration into caption-sized phrases: at punctuation first, then at word boundaries."""
    limit = max_chars * max_lines
    parts = [p.strip() for p in re.split(r"(?<=[.!?…:;,])\s+", text.strip()) if p.strip()]
    merged = []
    for p in parts:  # glue very short fragments ("So," "No,") to their neighbour while it still fits
        if merged and len(merged[-1]) + 1 + len(p) <= limit and (len(merged[-1]) < 10 or len(p) < 6):
            merged[-1] = f"{merged[-1]} {p}"
        else:
            merged.append(p)
    out = []
    for p in merged:
        while len(p) > limit or len(wrap(p, max_chars, max_lines)) > max_lines:
            words, cut = p.split(), None
            target = min(limit, len(p) // 2 + max_chars // 2)
            n = 0
            for i, w in enumerate(words[:-1]):
                n += len(w) + 1
                if n > target:
                    break
                cut = i + 1
            cut = cut or 1
            out.append(" ".join(words[:cut])); p = " ".join(words[cut:])
        out.append(p)
    return out


def _weight(phrase):
    return max(1, len(re.sub(r"[^\w]", "", phrase))) + 3 * len(re.findall(r"[.!?…:;,]", phrase))


def pauses(path, min_s=0.09, threshold_db=-38.0, smooth_s=0.03):
    """[(start, end)] seconds of the silent gaps INSIDE a narration file (leading / trailing silence is ignored)."""
    import numpy as np
    import soundfile as sf
    x, sr = sf.read(path, always_2d=True)
    a = np.abs(x).mean(1)
    if not a.size or a.max() <= 0:
        return []
    k = max(1, int(smooth_s * sr))
    e = np.convolve(a, np.ones(k) / k, "same")
    on = e > a.max() * 10 ** (threshold_db / 20)
    idx = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    voiced = list(zip(idx[::2], idx[1::2]))
    return [(round(float(b) / sr, 4), round(float(c) / sr, 4))
            for (_, b), (c, _) in zip(voiced, voiced[1:]) if (c - b) / sr >= min_s]


def line_cues(text, at, duration, cfg, gaps=()):
    """Cues for one narration line placed at `at` lasting `duration`; gaps = pauses() of its audio (file seconds)."""
    phrases = split_phrases(text, int(cfg["max_chars_per_line"]), int(cfg["max_lines"]))
    w = [_weight(p) for p in phrases]
    total, acc, bounds = float(sum(w)), 0.0, [0.0]
    for x in w[:-1]:
        acc += x
        bounds.append(duration * acc / total)
    bounds.append(duration)
    free = [((a + b) / 2, b) for a, b in gaps]  # (pause middle, where speech resumes), in time order
    reach = max(0.6, 0.4 * duration / len(phrases))
    for i in range(1, len(bounds) - 1):  # move each inner boundary to the nearest later pause within reach
        near = [g for g in free if abs(g[0] - bounds[i]) <= reach]
        if near:
            g = min(near, key=lambda g: abs(g[0] - bounds[i]))
            free = free[free.index(g) + 1:]  # boundaries keep their order: earlier pauses are used up
            bounds[i] = g[1] - 0.02
    bounds = [max(0.0, min(duration, b)) for b in bounds]
    for i in range(1, len(bounds)):
        bounds[i] = max(bounds[i], bounds[i - 1] + 0.05)
    return [{"start": round(at + a, 3), "end": round(at + b, 3), "text": p}
            for p, a, b in zip(phrases, bounds, bounds[1:])]


def _finish(cues, total, cfg, fps):
    """Tail / minimum length, no overlaps, inside the video; upper-case and wrap per the style."""
    cues = sorted(cues, key=lambda c: c["start"])
    out = []
    for i, c in enumerate(cues):
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else total
        end = min(max(c["end"] + float(cfg["tail_s"]), c["start"] + float(cfg["min_seconds"])), nxt - 1.0 / fps, total)
        text = c["text"].upper() if cfg.get("uppercase") else c["text"]
        out.append({"start": round(max(0.0, c["start"]), 3), "end": round(max(end, c["start"] + 1.0 / fps), 3),
                    "text": text, "lines": wrap(text, int(cfg["max_chars_per_line"]), int(cfg["max_lines"])),
                    **({"line": c["line"]} if "line" in c else {}),
                    **{k: c[k] for k in ("color", "size") if k in c}})
    return out


def build(spec, base, st, narration=(), total=None, fps=30):
    """Returns {'mode', 'cues': [...], 'srt': path, 'style': cfg, 'source'} or None when the spec has no subtitles."""
    cfg = config(spec, st)
    if cfg is None:
        return None
    s = spec["subtitles"] if isinstance(spec["subtitles"], dict) else {}
    if s.get("cues"):
        cues, source = [dict(c) for c in s["cues"]], "cues"
    elif s.get("file"):
        cues, source = parse_srt(os.path.join(base, s["file"])), "file"
    else:
        cues, source = [], "narration"
        for ln in narration:
            if not ln.get("has_text"):
                continue
            gaps = pauses(ln["file"]) if ln["exists"] else ()
            cues += [{**c, "line": ln["index"]} for c in line_cues(ln["text"], ln["at"], ln["duration"], cfg, gaps)]
    total = float(total) if total is not None else (max((c["end"] for c in cues), default=0.0) + 1.0)
    return {"mode": cfg["mode"], "source": source, "style": cfg, "cues": _finish(cues, total, cfg, fps),
            "srt": os.path.join(base, s.get("srt") or (spec.get("id", "captions") + ".srt"))}


def problems(sub, narration=(), total=None):
    """Faults a person would otherwise catch by eye: too many lines, lines too long, overlaps, changed wording."""
    if not sub:
        return []
    cfg, out = sub["style"], []
    for i, c in enumerate(sub["cues"], 1):
        if len(c["lines"]) > int(cfg["max_lines"]):
            out.append(f"cue {i} needs {len(c['lines'])} lines (max {cfg['max_lines']}): {c['text']!r}")
        long = [ln for ln in c["lines"] if len(ln) > int(cfg["max_chars_per_line"])]
        if long:
            out.append(f"cue {i} line longer than {cfg['max_chars_per_line']} characters: {long[0]!r}")
        if total is not None and c["end"] > total + 1e-3:
            out.append(f"cue {i} ends at {c['end']} s, after the video ({total} s)")
        if c["end"] - c["start"] < 0.2:
            out.append(f"cue {i} is on screen for only {c['end'] - c['start']:.2f} s: {c['text']!r}")
    for i, (a, b) in enumerate(zip(sub["cues"], sub["cues"][1:]), 1):
        if b["start"] < a["end"] - 1e-3:
            out.append(f"cue {i + 1} starts before cue {i} ends")
    if sub["source"] == "narration":  # captions must carry the approved wording, word for word
        norm = lambda t: re.sub(r"\s+", " ", t).strip().upper()
        for ln in narration:
            if not ln.get("has_text"):
                continue
            got = " ".join(c["text"] for c in sub["cues"] if c.get("line") == ln["index"])
            if norm(got) != norm(ln["text"]):
                out.append(f"captions for narration line {ln['index']} do not match the approved wording")
    return out


def _ts(x):
    ms = int(round(max(0.0, x) * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def to_srt(cues):
    return "\n".join(f"{i}\n{_ts(c['start'])} --> {_ts(c['end'])}\n" + "\n".join(c.get("lines") or [c["text"]]) + "\n"
                     for i, c in enumerate(cues, 1))


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(to_srt(cues))
    return path


def parse_srt(path):
    def sec(t):
        h, m, rest = t.strip().split(":")
        s, ms = rest.replace(".", ",").split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
    cues = []
    with open(path, encoding="utf-8-sig") as fh:
        for block in re.split(r"\n\s*\n", fh.read().strip()):
            rows = [r for r in block.splitlines() if r.strip()]
            i = next((k for k, r in enumerate(rows) if "-->" in r), None)
            if i is None:
                continue
            a, b = rows[i].split("-->")
            cues.append({"start": sec(a), "end": sec(b.split()[0]), "text": " ".join(r.strip() for r in rows[i + 1:])})
    return cues
