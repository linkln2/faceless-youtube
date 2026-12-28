"""Audio plan for one video: pure data, no FilmCraft calls, so it can be tested and reviewed before a build.

Spec (dict, usually from the video's JSON spec):
{
  "id": "v011-club-girls-vs-housewife", "duration": 24.25, "fps": 30, "platforms": ["yt", "tiktok", "ig", "fb"],
  "narration": [{"file": "videos/.../vo_N1.wav", "at": 0.05}, ...],          # ducking follows the real speech
  "music": null | {                                                           # null: no music, no beat sync
     "style": "energetic-phonk",            # or "file": "tracks/x.wav" (licence still checked if listed)
     "bpm": 120, "beats": [...], "offset": 0.0, "downbeat": 0.0,              # optional manual overrides
     "gain_db": -2, "duck_db": -7,                                            # optional, else the style's values
     "segments": [{"start": 0, "end": 7.75, "at": 0.0, "drop_s": null, "source_in": null,
                   "fade_in": 0.0, "fade_out": 0.15}]                         # default: whole video, downbeat at 0
  },
  "cuts": [0.85, 1.6, ...], "lock": [7.75, ...],                             # lock: cuts tied to narration/action
  "snap": "beat" | "half" | "bar" | null, "snap_tolerance": 0.15,             # default: the style's
  "sfx": {"enabled": true, "on_cuts": true, "gain_db": 0, "section_whoosh": true,
          "events": {"section": [...], "label": [...], "build": [...], "end": [...], "stop": [...]},
          "prefer": {"section": "snap", "end": "end-hit"}}
}
A `build` event marks where a riser must END (usually a drop). Event times equal to a cut follow that cut's snap.
"""
import os

import numpy as np

from . import beats as B, library, paths, styles, timing

ATTACK, RELEASE = 0.06, 0.25
MERGE_GAP = ATTACK + RELEASE + 0.2  # shorter pauses stay ducked: a <0.2 s swell between phrases sounds like pumping


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(paths.ROOT, p)


def speech_regions(narration, threshold_db=-40.0, smooth_s=0.12):
    """[(start, end)] in timeline seconds where the narrator is audible, from the narration files themselves."""
    import soundfile as sf
    regions = []
    for n in narration:
        x, sr = sf.read(_abs(n["file"]), always_2d=True)
        a = np.abs(x).mean(1)
        k = max(1, int(smooth_s * sr))
        e = np.convolve(a, np.ones(k) / k, "same")
        on = e > (np.abs(a).max() + 1e-12) * 10 ** (threshold_db / 20)
        if not on.any():
            continue
        idx = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
        for s, t in zip(idx[::2], idx[1::2]):
            regions.append((n["at"] + s / sr, n["at"] + t / sr))
    regions.sort()
    merged = []
    for s, e in regions:
        if merged and s - merged[-1][1] < MERGE_GAP:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return [(round(s, 3), round(e, 3)) for s, e in merged]


def duck_keys(regions, start, end, duck_db):
    """Volume keyframes [(time, dB)] for a music clip spanning [start, end): 0 dB, ducked while speech is on."""
    keys = []
    for s, e in regions:
        if e <= start or s >= end:
            continue
        a = max(start, s - ATTACK)
        keys += [(a, 0.0), (max(a, s), duck_db)]
        if e + RELEASE < end:  # speech ends inside the clip: release back to full level
            keys += [(max(s, e), duck_db), (e + RELEASE, 0.0)]
        else:  # speech runs to (or past) the clip end: stay ducked to the end
            keys += [(end, duck_db)]
    if keys and keys[0][0] > start:
        keys.insert(0, (start, 0.0))
    out = []
    for t, v in keys:  # same time twice: the later value wins; earlier times than the last key are dropped
        t = round(t, 3)
        if out and t <= out[-1][0]:
            if t == out[-1][0]:
                out[-1] = (t, v)
            continue
        out.append((t, v))
    return out


def _lanes(items):
    lanes = []
    for it in sorted(items, key=lambda i: i["place_at"]):
        for i, last in enumerate(lanes):
            if it["place_at"] >= last + 0.005:
                it["lane"] = i; lanes[i] = it["place_at"] + it["duration"]; break
        else:
            it["lane"] = len(lanes); lanes.append(it["place_at"] + it["duration"])
    return len(lanes)


def plan(spec, csv_path=None, sfx=None, usage_path=None):
    vid, total, fps = spec.get("id", ""), float(spec["duration"]), int(spec.get("fps", 30))
    warn = []
    m = spec.get("music")
    style = styles.get(m.get("style", "upbeat-dance")) if m else None
    out = {"id": vid, "duration": total, "style": style.id if style else None, "music": None, "beatmap": None,
           "cuts": [], "sfx": [], "sfx_lanes": 0, "narration": spec.get("narration", []), "warnings": warn}

    # ---- music + beat map
    tl_maps = []
    if m:
        try:
            track = library.select_track(m.get("style"), tuple(spec.get("platforms", ("yt",))), vid, m.get("file"),
                                         csv_path=csv_path, usage_path=usage_path,
                                         allow_unlisted=bool(m.get("allow_unlisted")))
        except library.LibraryError as e:
            track = None
            warn.append(f"music skipped: {e}")
        if track:
            bm = B.analyze(track.path, bpm=m.get("bpm") or None, beats=m.get("beats"),
                           offset=m.get("offset"), downbeat=m.get("downbeat", track.downbeat_s),
                           bpm_range=style.bpm_range if style else None)
            if bm is None and track.bpm:  # no aubio: fall back to the library's tempo
                bm = B.analyze(track.path, bpm=track.bpm, offset=m.get("offset"), downbeat=track.downbeat_s)
            if bm is None:
                warn.append("no beat map (aubio unavailable and no bpm given): cuts are not snapped")
            else:
                warn += bm.warnings
            duration = bm.duration if bm else B._duration_of(track.path)
            gain = float(m.get("gain_db", style.music_gain_db))
            duck = float(m.get("duck_db", style.duck_db))
            regions = speech_regions(spec.get("narration", [])) if spec.get("narration") else []
            segs = []
            for s in m.get("segments") or [{"start": 0.0, "end": total, "at": 0.0}]:
                st, en = float(s.get("start", 0.0)), float(s.get("end", total))
                drop = s.get("drop_s", track.drop_s if s.get("use_track_drop") else None)
                tl_start, src_in = timing.align_music(bm, float(s.get("at", st)), drop, s.get("source_in"), start=st)
                length = en - tl_start
                if duration and src_in + length > duration + 1e-3:
                    warn.append(f"track ends {src_in + length - duration:.2f} s before segment end {en}; segment shortened")
                    length = max(0.0, duration - src_in)
                tl_map = timing.to_timeline(bm, tl_start, src_in)
                tl_maps.append((tl_start, tl_start + length, tl_map))
                segs.append({"start": round(tl_start, 4), "end": round(tl_start + length, 4), "source_in": round(src_in, 4),
                             "fade_in": float(s.get("fade_in", 0.0)), "fade_out": float(s.get("fade_out", 0.12)),
                             "volume_keys": duck_keys(regions, tl_start, tl_start + length, duck)})
            out["music"] = {"file": track.file, "path": track.path, "listed": track.listed, "licence": track.licence,
                            "attribution": track.attribution, "gain_db": gain, "duck_db": duck, "segments": segs,
                            "speech_regions": regions}
            if bm:
                out["beatmap"] = {"bpm": round(bm.bpm, 3), "method": bm.method, "confidence": round(bm.confidence, 3),
                                  "first_beat": round(bm.beats[0], 4) if bm.beats else None,
                                  "first_downbeat": round(bm.downbeats[0], 4) if bm.downbeats else None,
                                  "beats": len(bm.beats)}

    # ---- cuts
    grid = spec.get("snap", style.snap if style else None)
    tol = float(spec.get("snap_tolerance", style.snap_tolerance if style else 0.15))
    locked = set(spec.get("lock", []))
    cuts = list(spec.get("cuts", []))
    snapped = {c: {"orig": c, "time": timing.frame(c, fps), "shift": 0.0, "snapped": False, "locked": c in locked}
               for c in cuts}
    for st, en, tm in tl_maps:  # snap only the cuts that fall where that music segment plays
        inside = [c for c in cuts if st - 1e-6 <= c < en - 1e-6]
        for r in timing.snap_cuts(inside, tm, grid, tol, locked, fps=fps):
            snapped[r["orig"]] = r
    out["cuts"] = [snapped[c] for c in cuts]
    moved = {c: snapped[c]["time"] for c in cuts}

    # ---- SFX
    sx = spec.get("sfx", {})
    if style and sx.get("enabled", True):
        picker = library.SfxPicker(sfx, vid)
        events = {k: list(v) for k, v in sx.get("events", {}).items()}
        if sx.get("on_cuts", True):
            events.setdefault("cut", [])
            events["cut"] += [c for c in cuts if c not in set(events.get("section", []))]
        prefer = sx.get("prefer", {})
        extra = float(sx.get("gain_db", 0.0))
        for kind, times in events.items():
            rule = style.sfx.get(kind)
            if not rule:
                continue
            cat, off = rule
            for t in times:
                t = moved.get(t, t)
                pref = prefer.get(kind, "long" if kind == "section" and cat == "whoosh" else
                                  ("short" if cat == "whoosh" else None))
                hits = [(cat, pref)]
                if kind == "section" and cat == "impact" and sx.get("section_whoosh", True):
                    hits.append(("whoosh", "long"))  # section cut: impact + big whoosh
                for c, p in hits:
                    s = picker.pick(c, p)
                    if s is None:
                        warn.append(f"no SFX in category {c!r} for {kind} at {t}")
                        continue
                    at = t - s.sync_s
                    if at < 0 or at >= total:
                        continue
                    dur = min(s.duration_s or 1.0, total - at)
                    out["sfx"].append({"event": kind, "time": round(t, 4), "file": s.file, "path": s.path,
                                       "place_at": round(timing.frame(at, fps), 4), "duration": round(dur, 4),
                                       "gain_db": round(s.default_gain_db + off + extra, 1)})
        out["sfx_lanes"] = _lanes(out["sfx"])
    return out
