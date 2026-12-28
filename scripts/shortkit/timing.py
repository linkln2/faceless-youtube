"""Cut timing against a beat map (all times in timeline seconds).

snap_cuts     move each cut to the nearest grid point if it is within `tolerance`; locked cuts never move;
              a snap that would put two cuts closer than `min_gap` is undone (the cut keeps its own time)
beat_cuts     cuts on every Nth beat inside a range (montage sections)
align_music   where to start a track so its drop (or a downbeat) lands on a timeline moment
"""
import numpy as np


def frame(t, fps=30):
    return round(t * fps) / fps


def snap_cuts(cuts, beatmap, grid="beat", tolerance=0.15, locked=(), min_gap=0.3, fps=30):
    """Returns [{'orig', 'time', 'shift', 'snapped', 'locked'}] in the input order.
    With no beat map or grid=None every cut is returned unchanged (builds without music still work)."""
    out = [{"orig": c, "time": frame(c, fps), "shift": 0.0, "snapped": False, "locked": c in locked} for c in cuts]
    if beatmap is None or not grid or not cuts:
        return out
    g = np.asarray(beatmap.grid(grid), float)
    if not len(g):
        return out
    for o in out:
        if o["locked"]:
            continue
        j = int(np.abs(g - o["orig"]).argmin())
        if abs(g[j] - o["orig"]) <= tolerance:
            t = frame(float(g[j]), fps)
            o.update(time=t, shift=round(t - o["orig"], 4), snapped=True)
    order = sorted(range(len(out)), key=lambda i: out[i]["time"])
    for a, b in zip(order, order[1:]):  # undo snaps that collide
        if out[b]["time"] - out[a]["time"] < min_gap - 1e-9:
            for i in (b, a):
                if out[i]["snapped"]:
                    out[i].update(time=frame(out[i]["orig"], fps), shift=0.0, snapped=False)
                    break
    return out


def beat_cuts(start, end, beatmap, every=1, grid="beat", fps=30):
    """Cut times on every `every`-th grid point in [start, end), starting with the first grid point >= start."""
    if beatmap is None:
        return []
    g = [t for t in beatmap.grid(grid) if start - 1e-9 <= t < end - 1e-9]
    return [frame(t, fps) for t in g[::max(1, int(every))]]


def align_music(beatmap, at, drop_s=None, source_in=None, prefer="downbeat", start=0.0):
    """Where to place a track (in a music segment beginning at timeline `start`) so a musical moment lands on `at`.

    - source_in given: the clip starts at `start` with that source in (manual override).
    - drop_s given (track time of the drop/hook): the drop lands exactly on `at`.
    - otherwise: the first downbeat (prefer='downbeat') or beat lands on `at`.
    Returns (timeline_start, source_in): place the clip at timeline_start, trimmed to start at source_in.
    The track's own earlier material plays between `start` and `at` when there is enough of it; otherwise the clip
    starts later than `start`.
    """
    if source_in is not None:
        return round(start, 4), round(float(source_in), 4)
    if drop_s is not None:
        moment = float(drop_s)
    elif beatmap is not None and (beatmap.downbeats if prefer == "downbeat" else beatmap.beats):
        moment = float((beatmap.downbeats if prefer == "downbeat" else beatmap.beats)[0])
    else:
        moment = 0.0
    s = moment - (at - start)  # source time playing at timeline `start`
    return (round(start, 4), round(s, 4)) if s >= 0 else (round(start - s, 4), 0.0)


def to_timeline(beatmap, timeline_start, source_in):
    """BeatMap expressed in timeline time for a clip placed at timeline_start with the given source in."""
    return None if beatmap is None else beatmap.shifted(timeline_start - source_in)
