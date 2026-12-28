"""Quality checks for an exported video against its plan. Every check returns
{"name", "status": "pass" | "warn" | "fail", "detail", "measured"?, "expected"?}; the video passes when nothing fails.

Checks: plan (spec problems), stream (size / rate / codecs), duration (exact frame count), loudness, true peak,
silence (outside the planned silent sections), black frames, timeline (the saved project against the plan: every
shot on its frame, no holes in V1, labels / music / narration / transitions present), captions (lines, length,
margin, approved wording, SRT on disk), labels (safe area, glyphs FilmCraft cannot draw), layout (a caption
covering a label), freshness (export newer
than project and spec), reference (optional: same picture and sound as a known-good export), copy (AI-writing
tells in script.txt and youtube-metadata.md via the vendored SlopMonster checker; advisory, never fails).
"""
import os, re

from . import deslop, qa, subtitles


def _c(name, status, detail, **kw):
    return {"name": name, "status": status, "detail": detail, **kw}


def _overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def check_plan(plan):
    out = []
    if plan.get("problems"):
        out.append(_c("plan", "fail", "; ".join(plan["problems"])))
    else:
        out.append(_c("plan", "pass", "the spec resolves with no problems"))
    if plan.get("warnings"):
        out.append(_c("plan-warnings", "warn", "; ".join(plan["warnings"])))
    return out


def check_stream(info, plan, st):
    Q, F = st["qc"], st["frame"]
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if v is None or a is None:
        return [_c("stream", "fail", "the export has no " + ("video" if v is None else "audio") + " stream")]
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    got = {"width": v.get("width"), "height": v.get("height"), "fps": round(fps, 3), "video_codec": v.get("codec_name"),
           "audio_codec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate") or 0), "channels": a.get("channels")}
    want = {"width": F["width"], "height": F["height"], "fps": float(plan.get("fps", F["fps"])),
            "video_codec": Q["video_codec"], "audio_codec": Q["audio_codec"], "sample_rate": F["sample_rate"],
            "channels": Q["channels"]}
    bad = [f"{k} {got[k]} (expected {want[k]})" for k in want if got[k] != want[k]]
    return [_c("stream", "fail" if bad else "pass", "; ".join(bad) or
               f"{got['width']}x{got['height']} {got['fps']:g} fps {got['video_codec']} + {got['audio_codec']} "
               f"{got['sample_rate']} Hz {got['channels']} ch", measured=got, expected=want)]


def check_duration(path, info, plan, st):
    Q, fps = st["qc"], float(plan.get("fps", st["frame"]["fps"]))
    want = round(plan["duration"] * fps)
    got = qa.video_frames(path)
    tol = int(Q["duration_tolerance_frames"])
    out = []
    if got is None:
        out.append(_c("duration", "fail", "could not count the video frames"))
    else:
        ok = abs(got - want) <= tol
        out.append(_c("duration", "pass" if ok else "fail",
                      f"{got} frames ({got / fps:.3f} s); the plan is {want} frames ({plan['duration']} s)",
                      measured=got, expected=want))
    total = float(info["format"]["duration"])
    over = total - (got or want) / fps
    if over > float(Q["audio_overhang_s"]):
        out.append(_c("audio-overhang", "warn", f"the file runs {over:.3f} s past the last video frame", measured=round(over, 3)))
    return out


def check_audio(path, plan, st):
    Q = st["qc"]
    out = []
    try:
        L = qa.loudness(path)
    except Exception as e:  # no audible audio at all
        return [_c("loudness", "fail", f"could not measure loudness: {e}")]
    tgt, tol = float(Q["loudness_lufs"]), float(Q["loudness_tolerance_lu"])
    out.append(_c("loudness", "pass" if abs(L["lufs"] - tgt) <= tol else "fail",
                  f"integrated {L['lufs']:.1f} LUFS (target {tgt:g} ± {tol:g})", measured=L["lufs"], expected=tgt))
    out.append(_c("true-peak", "pass" if L["true_peak_dbtp"] <= float(Q["true_peak_max_dbtp"]) else "fail",
                  f"true peak {L['true_peak_dbtp']:.1f} dBTP (max {Q['true_peak_max_dbtp']:g})",
                  measured=L["true_peak_dbtp"], expected=float(Q["true_peak_max_dbtp"])))
    planned = [tuple(x) for x in plan.get("silent") or []]
    slack, total = float(Q["silence_slack_s"]), float(plan["duration"])
    odd = []
    for a, b in qa.silences(path, Q["silence_noise_db"], Q["silence_min_s"]):
        b = total if b is None else min(b, total)
        inside = sum(_overlap((a, b), (p[0] - slack, p[1] + slack)) for p in planned)
        if b - a - inside > float(Q["silence_min_s"]):
            odd.append((a, round(b, 3)))
    if odd:
        longest = max(b - a for a, b in odd)
        out.append(_c("silence", "fail" if longest >= float(Q["silence_fail_s"]) else "warn",
                      "silence outside the planned silent sections at " + ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in odd),
                      measured=odd, expected=planned))
    else:
        out.append(_c("silence", "pass", "no silence outside the planned silent sections", expected=planned))
    return out


def check_black(path, plan, st, gaps=()):
    Q = st["qc"]
    spans = qa.black(path, Q["black_min_s"], Q["black_pix_th"])
    if not spans:
        return [_c("black", "pass", "no black frames")]
    holes = [s for s in spans if any(_overlap(s, g) > 0 for g in gaps)]
    where = []
    for a, b in spans:
        sec = next((s["name"] for s in plan["sections"] if s["start"] - 1e-3 <= (a + b) / 2 < s["end"]), "?")
        where.append(f"{a:.2f}-{b:.2f} s ({sec})")
    if holes:
        return [_c("black", "fail", "black frames where the timeline has no clip: " + ", ".join(where), measured=spans)]
    allowed = set(((plan.get("qc") or {}).get("allow_black")) or [])
    names = {w.split("(")[1].rstrip(")") for w in where}
    status = "pass" if names <= allowed else "warn"
    return [_c("black", status, "dark picture at " + ", ".join(where) + (
        "" if status == "pass" else ": every frame has a clip, so this is the footage itself - check the contact sheet"),
        measured=spans)]


def timeline_gaps(seq, fps):
    """[(start_s, end_s)] holes in V1 between frame 0 and the end of the sequence."""
    v1 = sorted((seq.get("video") or [{}])[0].get("items", []), key=lambda c: c["startFrame"])
    gaps, at = [], 0
    for c in v1:
        if c["startFrame"] > at:
            gaps.append((at / fps, c["startFrame"] / fps))
        at = max(at, c["endFrame"])
    if at < seq.get("durationFrames", at):
        gaps.append((at / fps, seq["durationFrames"] / fps))
    return gaps


def check_timeline(seq, plan, st):
    fps = float(plan.get("fps", st["frame"]["fps"]))
    fr = lambda t: round(t * fps)
    out, bad = [], []
    s = seq.get("settings") or {}
    if (s.get("width"), s.get("height")) != (st["frame"]["width"], st["frame"]["height"]):
        bad.append(f"sequence is {s.get('width')}x{s.get('height')}")
    video, audio = seq.get("video") or [], seq.get("audio") or []
    v1 = sorted(video[0].get("items", []), key=lambda c: c["startFrame"]) if video else []
    shots = plan["shots"]
    if len(v1) != len(shots):
        bad.append(f"V1 has {len(v1)} clips, the plan has {len(shots)} shots")
    for i, (c, sh) in enumerate(zip(v1, shots), 1):
        if c["startFrame"] != fr(sh["start"]):
            bad.append(f"shot {i} starts on frame {c['startFrame']}, planned {fr(sh['start'])}")
        nxt = v1[i]["startFrame"] if i < len(v1) else fr(plan["duration"])
        if min(c["endFrame"], nxt) != fr(sh["end"]):
            bad.append(f"shot {i} ends on frame {min(c['endFrame'], nxt)}, planned {fr(sh['end'])}")
    gaps = timeline_gaps(seq, fps)
    if gaps:
        bad.append("V1 has holes at " + ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in gaps))
    if seq.get("durationFrames") != fr(plan["duration"]):
        bad.append(f"sequence is {seq.get('durationFrames')} frames, planned {fr(plan['duration'])}")
    names = [c.get("name", "") for tr in video[1:] for c in tr.get("items", [])]
    n_labels = sum(1 for n in names if n.startswith("LABEL "))
    if n_labels != plan.get("label_lines", n_labels):
        bad.append(f"{n_labels} label clips, the spec has {plan['label_lines']} label lines")
    a_names = [c.get("name", "") for tr in audio for c in tr.get("items", [])]
    mus = [x for x in ((plan.get("audio_plan") or {}).get("music") or {}).get("segments", []) if fr(x["end"]) > fr(x["start"])]
    if sum(1 for n in a_names if n.startswith("Music ")) != len(mus):
        bad.append(f"{sum(1 for n in a_names if n.startswith('Music '))} music clips, planned {len(mus)}")
    vo = [n for n in plan.get("narration") or [] if n["exists"]]
    if sum(1 for n in a_names if n.startswith("VO ")) != len(vo):
        bad.append(f"{sum(1 for n in a_names if n.startswith('VO '))} narration clips, planned {len(vo)}")
    sfx = (plan.get("audio_plan") or {}).get("sfx") or []
    if plan.get("audio_plan") and sum(1 for n in a_names if n.startswith("SFX ")) != len(sfx):
        bad.append(f"{sum(1 for n in a_names if n.startswith('SFX '))} SFX clips, planned {len(sfx)}")
    n_tr = len(video[0].get("transitions", [])) if video else 0
    if n_tr != len(plan.get("transitions") or []):
        bad.append(f"{n_tr} video transitions, planned {len(plan.get('transitions') or [])}")
    offline = [n for n in [c.get("name", "") for c in v1] if "TO GENERATE" in n]
    out.append(_c("timeline", "fail" if bad else "pass", "; ".join(bad) or
                  f"{len(v1)} shots on their planned frames, no holes; {n_labels} labels, {len(mus)} music clips, "
                  f"{len(sfx)} SFX, {len(vo)} narration lines, {n_tr} transitions",
                  measured={"shots": len(v1), "labels": n_labels, "transitions": n_tr, "frames": seq.get("durationFrames")}))
    if offline:
        out.append(_c("offline", "fail", f"placeholder clips still in the edit: {offline}"))
    return out, gaps


def check_captions(plan, st):
    sub = plan.get("subtitles")
    if not sub:
        return [_c("captions", "pass", "the spec has no subtitles")]
    Q, S = st["qc"], sub["style"]
    bad = list(subtitles.problems(sub, plan.get("narration") or (), plan["duration"]))
    H = st["frame"]["height"]
    if sub["mode"] == "track" and float(S["margin"]) < float(Q["safe_bottom"]):
        bad.append(f"caption margin {S['margin']} is inside the bottom {Q['safe_bottom']} kept clear for the Shorts controls")
    if sub["mode"] == "text" and int(S["y"]) > H * (1 - float(Q["safe_bottom"])):
        bad.append(f"caption baseline y={S['y']} is inside the bottom {Q['safe_bottom']} kept clear for the Shorts controls")
    if not os.path.exists(sub["srt"]):
        bad.append(f"{os.path.basename(sub['srt'])} has not been written (build first)")
    else:
        with open(sub["srt"], encoding="utf-8") as fh:
            if fh.read() != subtitles.to_srt(sub["cues"]):
                bad.append(f"{os.path.basename(sub['srt'])} differs from the plan (rebuild)")
    return [_c("captions", "fail" if bad else "pass", "; ".join(bad) or
               f"{len(sub['cues'])} cues, at most {S['max_lines']} lines of {S['max_chars_per_line']} characters, "
               f"approved wording, mode {sub['mode']}", measured={"cues": len(sub["cues"]), "mode": sub["mode"]})]


def check_labels(spec, st):
    Q, H, L = st["qc"], st["frame"]["height"], st["labels"]
    lo, hi = H * float(Q["safe_top"]), H * (1 - float(Q["safe_bottom"]))
    bad, warn = [], []
    for sec, lines in (spec.get("labels") or {}).items():
        if not isinstance(lines, list):
            continue
        for ln in lines:
            y = int(ln.get("y", L["y"]))
            if not lo <= y <= hi:
                bad.append(f"label {ln['text']!r} at y={y} is outside the safe area ({lo:.0f}-{hi:.0f})")
            if re.search(r"[\U00010000-\U0010ffff]", ln["text"]):
                warn.append(f"label {ln['text']!r} has an emoji FilmCraft text cannot draw")
    for sec in (spec.get("structure") or {}).get("sections", []):  # plain labels are placed with emoji stripped
        if sec.get("label") and sec["name"] not in (spec.get("labels") or {}) and not sec["label"].isascii():
            warn.append(f"section {sec['name']!r} label is placed without its emoji (add a styled line under \"labels\")")
    if bad:
        return [_c("labels", "fail", "; ".join(bad + warn))]
    return [_c("labels", "warn" if warn else "pass", "; ".join(warn) or "labels are inside the safe area")]


def check_layout(spec, plan, st):
    """Captions and labels must not share the same part of the frame at the same time."""
    sub = plan.get("subtitles")
    if not sub or sub["mode"] == "srt" or not sub["cues"]:
        return []
    S, L, H = sub["style"], st["labels"], st["frame"]["height"]
    period = 60.0 / plan["tempo"]["bpm"]
    last = plan["sections"][-1]["name"] if plan["sections"] else None
    boxes = []  # (start, end, top, bottom, text) of every label line
    for sec in plan["sections"]:
        lines = (spec.get("labels") or {}).get(sec["name"])
        if not isinstance(lines, list) or not lines:
            lines = [{"text": sec["label"]}] if sec.get("label") else []
        for ln in lines:
            a = sec["start"] + float(ln.get("delay_beats", 0)) * period
            dur = float(ln.get("seconds", min(L["max_seconds"], sec["end"] - a) if sec["name"] != last else sec["end"] - a))
            size, y = int(ln.get("size", L["size"])), int(ln.get("y", L["y"]))
            boxes.append((a, a + dur, y - size, y + 0.25 * size, ln["text"]))
    hits = []
    for i, c in enumerate(sub["cues"], 1):
        n, size = len(c["lines"]), float(c.get("size", S["size"]))
        if sub["mode"] == "track":
            foot = H * (1 - float(S["margin"])) if S["anchor"] == "bottom" else None
            if foot is None:
                continue
            top, bottom = foot - n * size * 1.25, foot
        else:
            top, bottom = float(S["y"]) - (n - 1) * size * 1.18 - size, float(S["y"]) + 0.25 * size
        for a, b, lt, lb, text in boxes:
            if _overlap((c["start"], c["end"]), (a, b)) > 0.05 and _overlap((top, bottom), (lt, lb)) > 0:
                hits.append(f"cue {i} {c['text']!r} covers label {text!r} at {max(a, c['start']):.2f} s")
    if hits:
        return [_c("layout", "fail", "; ".join(hits) + ": move the label (y), the captions (subtitles.margin) or the line's time")]
    return [_c("layout", "pass", "captions and labels never share the same area")]


def check_freshness(path, project, spec_path):
    t = os.path.getmtime(path)
    old = [os.path.basename(p) for p in (project, spec_path) if p and os.path.exists(p) and os.path.getmtime(p) > t + 1]
    return [_c("freshness", "warn" if old else "pass",
               f"the export is older than {', '.join(old)}: export again" if old else "the export is newer than the project and spec")]


def check_reference(path, reference, st):
    same = qa.sha256(path) == qa.sha256(reference)
    if same:
        return [_c("reference", "pass", "byte-identical to the reference export", measured={"identical": True, "ssim": 1.0})]
    s = qa.ssim(path, reference)
    a, b = qa.loudness(path), qa.loudness(reference)
    fa, fb = qa.video_frames(path), qa.video_frames(reference)
    ok = s is not None and s >= float(st["qc"].get("reference_ssim_min", 0.97)) and fa == fb and abs(a["lufs"] - b["lufs"]) <= 1.0
    return [_c("reference", "pass" if ok else "fail",
               f"SSIM {s if s is None else round(s, 4)} against the reference, {fa} vs {fb} frames, "
               f"{a['lufs']:.1f} vs {b['lufs']:.1f} LUFS",
               measured={"identical": False, "ssim": s, "frames": fa, "lufs": a["lufs"]},
               expected={"frames": fb, "lufs": b["lufs"]})]


def summarise(checks):
    counts = {k: sum(1 for c in checks if c["status"] == k) for k in ("pass", "warn", "fail")}
    return {"pass": counts["fail"] == 0, "counts": counts}


COPY_FILES = ("script.txt", "youtube-metadata.md")


def check_copy(video_dir):
    """AI-writing tells in the video's script and metadata. Warn only: the checker is regex, so travel words
    ("journey") and pronunciation guides ("SEN-soh-jee") also match - a person decides what to rewrite."""
    out = []
    for name in COPY_FILES:
        path = os.path.join(video_dir, name)
        if not os.path.exists(path):
            continue
        raw = deslop.read_utf8(path)
        text = deslop.markdown_prose(raw) if name.endswith(".md") else deslop.normalise(raw)
        if not text.split():
            out.append(_c("copy", "warn", f"{name} is empty"))
            continue
        hits = deslop.audit(text)
        failed = [k for k, v in hits.items() if v]
        found = "; ".join(f"{k}: " + ", ".join(str(i[0] if isinstance(i, tuple) else i) for i in hits[k][:4])
                          for k in failed)
        out.append(_c("copy", "warn" if failed else "pass",
                      f"{name} {5 - len(failed)}/5" + (f" - {found}" if failed else " - no AI-writing tells"),
                      measured={"file": name, "score": 5 - len(failed)}))
    return out
