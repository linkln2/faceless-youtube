"""Storyboard for a music-first singing short: which lyric lines are sung to camera, which are dance cutaways,
and a ready-to-paste Google Flow (Veo) prompt per singing shot. Pure functions over lyrics-timing.json lines."""
from . import song as S

NO_TEXT = "No on-screen text, no subtitles, no captions, no watermark."
EXPRESSIONS = ["confident smile, eyes on camera", "playful smirk, one eyebrow raised", "intense and flirty, chin slightly down",
               "joyful, wide smile between words", "cheeky, biting the lip on the pause", "proud and relaxed, eyes half closed on long notes"]
HEAD_MOVES = ["small rhythmic head nod on each stressed syllable", "head tilts side to side on the beat",
              "one head turn over the shoulder then back to camera", "chin lifts on the long vowel, then drops on the beat",
              "gentle bounce of the head, hair swinging"]
GESTURES = ["one hand points at the camera on the key word", "both hands rolling at hip height to the beat",
            "hands on hips, shoulders bouncing", "one hand sweeps from chest outward", "fingers snap on the beat, other hand on the waist",
            "waist wine (slow hip circle), hands down by the thighs"]
CAMERAS = ["medium close-up, slight push-in", "close-up on the face, locked off", "medium shot, slight handheld sway",
           "waist-up, slow push-in", "close-up, slight low angle"]
KEYWORDS = {"turn": ("turns around over the shoulder", "head turns over the shoulder to camera on 'around'"),
            "whine": ("waist wine, confident", "slow hip wine, hands low"),
            "bumpa": ("playful, teasing", "hands on hips, hip bounce on 'bumpa'"),
            "control": ("teasing, knowing smile", "points at the camera on 'control'")}


def line_stats(L):
    syl = sum(S.syllables(w["text"]) for w in L["words"])
    dur = max(L["end"] - L["start"], 1e-3)
    return syl, dur, syl / dur


def plan_shots(lines, window, offset, max_rate=5.5, min_sing=0.7, max_sing=6.0, sing_ratio=0.65, min_gap=0.8):
    """Tile `window` (song time) with shots. Returns [{type, song:[a,b], line?, reason?, ...}]."""
    w0, w1 = window
    sel = [L for L in lines if L["start"] >= w0 - 0.05 and L["end"] <= w1 + 0.05]
    items = []
    for L in sel:
        syl, dur, rate = line_stats(L)
        kind, why = "singing", ""
        if dur < min_sing:
            kind, why = "dance", f"phrase only {dur:.2f} s (< {min_sing} s): too short for a sung take"
        elif rate > max_rate:
            kind, why = "dance", f"{rate:.1f} syllables/s (> {max_rate}): faster than Veo sings a line"
        elif dur > max_sing:
            kind, why = "dance", f"phrase {dur:.1f} s is longer than one clip"
        items.append({"type": kind, "line": L, "reason": why, "syl": syl, "dur": dur, "rate": rate})
    total = max(w1 - w0, 1e-3)
    sung = lambda: sum(i["dur"] for i in items if i["type"] == "singing") / total
    for i in sorted((i for i in items if i["type"] == "singing"), key=lambda i: -i["rate"]):
        if sung() <= sing_ratio:
            break
        i["type"], i["reason"] = "dance", f"sing/dance ratio {sing_ratio}: hardest line moved to a cutaway"
    shots, t = [], w0
    for k, it in enumerate(items):
        L = it["line"]
        nxt = items[k + 1]["line"]["start"] if k + 1 < len(items) else w1
        gap_before = L["start"] - t
        if gap_before >= min_gap:  # instrumental gap: dance cutaway
            shots.append({"type": "dance", "song": [round(t, 3), round(L["start"] - 0.05, 3)], "reason": f"instrumental gap {gap_before:.1f} s"})
            t = L["start"] - 0.05
        end = L["end"] + 0.05 if nxt - L["end"] >= min_gap else (L["end"] + nxt) / 2
        shots.append({"type": it["type"], "song": [round(max(t, w0), 3), round(min(end, w1), 3)], "line": L, "reason": it["reason"],
                      "syl": it["syl"], "dur": it["dur"], "rate": it["rate"]})
        t = end
    if w1 - t > 0.05:
        shots.append({"type": "dance", "song": [round(t, 3), round(w1, 3)], "reason": "end of the window"})
    return [s for s in shots if s["song"][1] - s["song"][0] > 0.05]


def _pick(lst, k):
    return lst[k % len(lst)]


def describe(shot, k):
    """expression, head move, gesture, camera for shot k (keyword overrides on the lyric)."""
    ex, hd, ge, ca = _pick(EXPRESSIONS, k), _pick(HEAD_MOVES, k), _pick(GESTURES, k), _pick(CAMERAS, k)
    text = shot.get("line", {}).get("text", "").lower()
    for kw, (e2, g2) in KEYWORDS.items():
        if kw in text:
            ex, ge = e2, g2
            if kw == "turn":
                hd = HEAD_MOVES[2]
            break
    return ex, hd, ge, ca


def flow_prompt(shot, character, outfit, lead=1.0, clip_len=8.0, setting="bright dancehall-style studio with warm coloured lights"):
    L = shot["line"]
    dur, syl, rate = shot["dur"], shot["syl"], shot["rate"]
    t_end = lead + dur
    timing = ", ".join(f"\"{w['text'].strip(',?')}\" at {lead + (w['start'] - L['start']):.2f} s" for w in L["words"])
    return (f"{character} {outfit} Vertical 9:16 video, {shot['camera']}, {setting}. "
            f"She sings exactly ONE lyric phrase, a cappella, in her own natural voice, no background music: \"{L['text']}\". "
            f"Until 1.0 s she is silent and moving gently to a beat she hears (mouth closed). She starts singing at exactly {lead:.1f} s "
            f"and the last syllable ends at {t_end:.2f} s; the phrase lasts {dur:.2f} s with {syl} syllables, a steady pace of "
            f"{rate:.1f} syllables per second (do not stretch or slow the words). Word onsets (seconds from the clip start): {timing}. "
            f"After {t_end:.2f} s she closes her mouth, holds a smile and keeps the groove until {clip_len:.0f} s. "
            f"Mouth shapes must clearly follow each syllable. Expression: {shot['expression']}. Head: {shot['head_move']}. "
            f"Gesture: {shot['gesture']}. Same face, hair and outfit throughout. {NO_TEXT}")


def build(lines, window, offset, cfg):
    shots = plan_shots(lines, window, offset, cfg.get("max_syl_rate", 5.5), cfg.get("min_sing_s", 0.7),
                       cfg.get("max_sing_s", 6.0), cfg.get("sing_ratio", 0.65), cfg.get("min_gap_s", 0.8))
    out, ns = [], 0
    for k, s in enumerate(shots, 1):
        e = {"id": f"s{k:02d}", "type": s["type"], "song": s["song"], "video": [round(s["song"][0] - offset, 3), round(s["song"][1] - offset, 3)],
             "duration": round(s["song"][1] - s["song"][0], 3), "reason": s.get("reason", "")}
        if s["type"] == "singing":
            ex, hd, ge, ca = describe(s, ns)
            ns += 1
            e.update(lyric=s["line"]["text"], line_index=s["line"]["index"], syllables=s["syl"], phrase=[s["line"]["start"], s["line"]["end"]],
                     syllables_per_s=round(s["rate"], 2), expression=ex, head_move=hd, gesture=ge, camera=ca)
            e["flow_prompt"] = flow_prompt({**e, "line": s["line"], "syl": s["syl"], "dur": s["dur"], "rate": s["rate"]}, cfg["character"], cfg["outfit"], cfg.get("lead_s", 1.0),
                                           cfg.get("clip_s", 8.0), cfg.get("setting", "bright dancehall-style studio with warm coloured lights"))
        else:
            e.update(lyric=s["line"]["text"] if "line" in s else "", expression="n/a", head_move="n/a",
                     gesture=_pick(cfg.get("dance_moves", ["full-body dance, hip bounce"]), k), camera="full body, wide")
        out.append(e)
    return out


def shot_sheet(shots, cfg):
    n_s = [s for s in shots if s["type"] == "singing"]
    t_s = sum(s["duration"] for s in n_s)
    t = sum(s["duration"] for s in shots)
    md = [f"# Shot sheet\n", f"Song window {cfg['window'][0]}-{cfg['window'][1]} s, video time = song time - {cfg.get('song_offset', 0)} s. "
          f"{len(shots)} shots, {len(n_s)} singing ({t_s:.1f} s of {t:.1f} s = {100 * t_s / t:.0f} %).\n",
          "| # | video s | song s | type | lyric | syl/s | reason |", "|---|---|---|---|---|---|---|"]
    for s in shots:
        md.append(f"| {s['id']} | {s['video'][0]:.2f}-{s['video'][1]:.2f} | {s['song'][0]:.2f}-{s['song'][1]:.2f} | {s['type']} | "
                  f"{s['lyric']} | {s.get('syllables_per_s', '')} | {s['reason']} |")
    md.append("")
    for s in n_s:
        md += [f"## {s['id']} - {s['lyric']}", f"- Song {s['song'][0]:.2f}-{s['song'][1]:.2f} s (phrase {s['phrase'][0]:.2f}-{s['phrase'][1]:.2f}), "
               f"{s['syllables']} syllables, {s['syllables_per_s']}/s",
               f"- Expression: {s['expression']}", f"- Head: {s['head_move']}", f"- Gesture: {s['gesture']}", f"- Camera: {s['camera']}",
               "- Flow prompt (paste as is):", "", "```", s["flow_prompt"], "```", ""]
    return "\n".join(md)


def draft_spec(shots, cfg, spec_id):
    sources, secs, d = {}, [], 0
    for k, dm in enumerate(cfg.get("dance_sources", [])):
        sources[dm["key"]] = {"file": dm["file"], "size": dm.get("size", [720, 1280]), "framings": dm.get("framings", {"wide": "fill"})}
    keys = [d["key"] for d in cfg.get("dance_sources", [])]
    nd = 0
    for s in shots:
        if s["type"] == "singing":
            key = f"take_{s['id']}"
            sources[key] = {"file": None, "expected_duration": cfg.get("clip_s", 8.0), "optional": True,
                            "notes": f"Flow take for: {s['lyric']} (sing 1.0 s -> {1.0 + s['phrase'][1] - s['phrase'][0]:.2f} s)"}
            lead = s["phrase"][0] - s["song"][0]
            secs.append({"name": s["id"], "seconds": round(s["duration"], 3),
                         "shots": {"source": key, "source_in": round(cfg.get("lead_s", 1.0) - lead, 3), "framing": "fill"}})
        elif keys:
            key = keys[nd % len(keys)]
            secs.append({"name": s["id"], "seconds": round(s["duration"], 3),
                         "shots": {"source": key, "source_in": round(0.5 + 0.9 * (nd % 5), 2), "framing": "wide"}})
            nd += 1
    spec = {"id": spec_id, "title": spec_id, "fps": 30, "platforms": ["yt", "tiktok", "ig"], "sources": sources,
            "structure": {"beats_per_bar": 4, "sections": secs}, "narration": [], "subtitles": False,
            "sfx": {"on_cuts": False, "section_whoosh": False}}
    if cfg.get("music"):
        spec["music"] = cfg["music"]
    return spec
