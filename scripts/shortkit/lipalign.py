"""Syllable-landmark alignment of a sung clip to the song's vocal stem, and conversion to constant-speed shots.

All times in seconds. "song" times are the stem's; "clip" times are the source clip's; "video" times are timeline
times (video = song - song_offset). A time map is a list of landmarks [(song_t, clip_t)], one per matched syllable
onset. A shot is (video_start, video_end, source_in, speed): clip(v) = source_in + (v - video_start) * speed.
"""
import numpy as np

from . import song as S

HOP = 0.01
MIN_SPEED, MAX_SPEED = 0.85, 1.25


# --------------------------------------------------------------------------- features and DTW


def features(x, sr=S.SR):
    """(n, 2) frame features at HOP s: smoothed onset strength and level (0..1 over a 40 dB range) + peaks."""
    flux = S.onset_env(x, sr, HOP)
    env = S.envelope_db(x, sr, HOP, 0.032)
    n = min(len(flux), len(env))
    flux, env = flux[:n], env[:n]
    lvl = np.clip((env - np.percentile(env, 99)) / 40.0 + 1.0, 0.0, 1.0)
    k = np.hanning(7) / np.hanning(7).sum()
    f = np.stack([np.convolve(np.minimum(flux, 2.0), k, "same"), np.convolve(lvl, k, "same")], axis=1)
    return f, flux


def dtw_subsequence(A, B, w=(1.0, 0.7), start=None, end=None):
    """Align all of A (n x d) to a subsequence of B (m x d): free start / end in B, steps (1,1) (1,2) (2,1).
    Returns the path as an int array of (i, j)."""
    n, m = len(A), len(B)
    W = np.asarray(w)
    C = np.sqrt((((A[:, None, :] - B[None, :, :]) * W) ** 2).sum(axis=2))
    INF = 1e12
    D = np.full((n, m), INF)
    P = np.zeros((n, m, 2), np.int32)
    D[0, :] = C[0, :]
    if start is not None:  # allowed first / last frames of B (frame indices, inclusive)
        D[0, :start[0]] = INF
        D[0, start[1] + 1:] = INF
    for i in range(1, n):
        for j in range(m):
            best, bi, bj = INF, 0, 0
            for di, dj, pen in ((1, 1, 0.0), (1, 2, 0.03), (2, 1, 0.03), (1, 0, 0.4), (0, 1, 0.4)):
                pi, pj = i - di, j - dj
                if pi < 0 or pj < 0:
                    continue
                v = D[pi, pj] + pen + (C[i, j] if di else 0.0)
                if v < best:
                    best, bi, bj = v, pi, pj
            D[i, j], P[i, j] = best, (bi, bj)
    last = D[n - 1].copy()
    if end is not None:
        last[:end[0]] = INF
        last[end[1] + 1:] = INF
    j = int(np.argmin(last))
    i, path = n - 1, []
    while True:
        path.append((i, j))
        if i == 0:
            break
        i, j = P[i, j]
    return np.array(path[::-1])


def song_landmarks(song_peaks, clip_peaks, path, t_song0, t_clip0, snap=0.09, min_strength=0.18):
    """Map song onset peaks to clip time through the DTW path, snapping to the nearest clip peak (<= snap s).
    Returns [(song_t, clip_t, snapped)] strictly increasing in both."""
    shift = S.env_time0()
    by_i = {}
    for i, j in path:
        by_i.setdefault(int(i), []).append(int(j))
    cp = np.array([t for t, _ in clip_peaks]) if clip_peaks else np.zeros(0)
    out = []
    for t, w in song_peaks:
        if w < min_strength:
            continue
        i = int(round((t - shift - t_song0) / HOP))
        js = by_i.get(i)
        if not js:
            continue
        c = t_clip0 + shift + float(np.median(js)) * HOP
        snapped = False
        if len(cp):
            k = int(np.argmin(np.abs(cp - c)))
            if abs(cp[k] - c) <= snap:
                c, snapped = float(cp[k]), True
        out.append((t, c, snapped))
    clean = []
    for t, c, sn in out:  # keep it monotone (a sung syllable cannot go back in time)
        if clean and (c <= clean[-1][1] + 0.02 or t <= clean[-1][0] + 0.03):
            if sn and not clean[-1][2]:
                clean[-1] = (t, c, sn)
            continue
        clean.append((t, c, sn))
    return clean


def align_phrase(song_x, clip_x, song_t0, song_range, clip_range, sr=S.SR, clip_phrase=None):
    """Landmarks for one phrase. song_x/clip_x: mono samples; song_t0: song time of song_x[0]. song_range,
    clip_range: (start, end) in song / clip time (clip_range is a generous window around the clip phrase).
    Returns dict(landmarks=[(song_t, clip_t, snapped)], cost, path)."""
    a0, a1 = song_range
    b0, b1 = clip_range
    sx = song_x[max(0, int((a0 - song_t0) * sr)):int((a1 - song_t0) * sr)]
    cx = clip_x[max(0, int(b0 * sr)):int(b1 * sr)]
    fa, flux_a = features(sx, sr)
    fb, flux_b = features(cx, sr)
    st = en = None
    if clip_phrase:  # the clip's own phrase start / end (+- a few hundred ms) pins the open ends of the DTW
        cs, ce = clip_phrase
        fb0 = max(b0, 0.0)
        idx = lambda t: int(round((t - fb0) / HOP))
        st = (max(0, idx(cs - 0.15)), min(len(fb) - 1, idx(cs + 0.25)))
        en = (max(0, idx(ce - 0.35)), min(len(fb) - 1, idx(ce + 0.15)))
    path = dtw_subsequence(fa, fb, start=st, end=en)
    pa = S.pick_peaks(flux_a, HOP, thr=0.15, min_dist=0.06, t0=max(a0, song_t0))
    pb = S.pick_peaks(flux_b, HOP, thr=0.12, min_dist=0.05, t0=max(b0, 0.0))
    lm = song_landmarks(pa, pb, path, max(a0, song_t0), max(b0, 0.0))
    return {"landmarks": lm, "path": path}


# --------------------------------------------------------------------------- fitting constant-speed shots


def fit_piece(v, c, lo=MIN_SPEED, hi=MAX_SPEED):
    """Least-squares line v = alpha + beta*c (beta = 1/speed) with speed limited to [lo, hi].
    v: video times, c: clip times of the landmarks in the piece. Returns (alpha, beta, speed, clipped)."""
    v, c = np.asarray(v, float), np.asarray(c, float)
    if len(v) == 1:
        return float(v[0] - c[0]), 1.0, 1.0, False
    cm, vm = c.mean(), v.mean()
    var = ((c - cm) ** 2).sum()
    beta = ((c - cm) * (v - vm)).sum() / var if var > 1e-9 else 1.0
    sp = 1.0 / beta if beta > 1e-6 else hi
    clipped = False
    if sp < lo or sp > hi:
        sp, clipped = min(max(sp, lo), hi), True
        beta = 1.0 / sp
    return float(vm - beta * cm), float(beta), float(sp), clipped


def shot_params(alpha, beta, vstart):
    """source_in and speed of a shot starting at video time vstart for the map v = alpha + beta * c."""
    return (vstart - alpha) / beta, 1.0 / beta


def residuals(landmarks, shots, offset):
    """Per-landmark timing error in ms (video time, + = the clip's syllable shows later than the song's).
    landmarks: [(song_t, clip_t, *)], shots: [{start, end, source_in, speed}] covering the phrase."""
    out = []
    for t, c, *_ in landmarks:
        v = t - offset
        sh = next((s for s in shots if s["start"] - 1e-9 <= v < s["end"] + 1e-9), None)
        if sh is None:
            continue
        v_pred = sh["start"] + (c - sh["source_in"]) / sh["speed"]
        out.append(round((v_pred - v) * 1000.0, 1))
    return out


def stats(res):
    if not res:
        return {"n": 0}
    a = np.abs(np.asarray(res))
    return {"n": len(res), "mean_abs_ms": round(float(a.mean()), 1), "rms_ms": round(float(np.sqrt((a ** 2).mean())), 1),
            "max_abs_ms": round(float(a.max()), 1), "p90_ms": round(float(np.percentile(a, 90)), 1)}


def split_shots(landmarks, offset, v0, v1, clip_dur=None, fps=30, max_pieces=4, min_len=0.5, lam=2500.0,
                back_pen=4000.0, speed_pen=300.0):
    """Cover [v0, v1] (video time, frame multiples) with 1..max_pieces constant-speed shots minimising the squared
    landmark error (ms^2). A split costs `lam`; a backwards jump of the source at a cut costs `back_pen` per 100 ms;
    speed outside 1 costs `speed_pen` per (speed-1)^2 * landmarks. Returns (shots, info) with each shot
    {start, end, source_in, speed, n_landmarks, clipped}."""
    lm = [(t - offset, c) for t, c, *_ in landmarks if v0 - 0.25 <= t - offset <= v1 + 0.25]
    n = len(lm)
    fr = lambda t: round(round(t * fps) / fps, 6)
    if n == 0:
        return [{"start": v0, "end": v1, "source_in": 0.0, "speed": 1.0, "n_landmarks": 0, "clipped": False}], {"flag": "no landmarks"}
    v = np.array([p[0] for p in lm]); c = np.array([p[1] for p in lm])
    # cut candidates between landmark i-1 and i: frame nearest the midpoint
    cut = [fr((v[i - 1] + v[i]) / 2) for i in range(1, n)]

    def piece(i, j):  # landmarks i..j-1 (python slice), time span [bs, be]
        bs = v0 if i == 0 else cut[i - 1]
        be = v1 if j == n else cut[j - 1]
        return bs, be

    def cost_piece(i, j):
        bs, be = piece(i, j)
        if be - bs < min_len - 1e-9 and not (i == 0 and j == n):
            return None
        al, be_, sp, clipped = fit_piece(v[i:j], c[i:j])
        pred = al + be_ * c[i:j]
        e = (pred - v[i:j]) * 1000.0
        cst = float((e ** 2).sum()) + speed_pen * (sp - 1.0) ** 2 * (j - i)
        src_in, spd = shot_params(al, be_, bs)
        return cst, dict(start=bs, end=be, source_in=src_in, speed=spd, n_landmarks=j - i, clipped=clipped)

    INF = 1e18
    best = {}  # (j, k) -> (cost, prev_i, info)
    for k in range(1, max_pieces + 1):
        for j in range(1, n + 1):
            for i in range(0, j):
                r = cost_piece(i, j)
                if r is None:
                    continue
                cst, info = r
                if k == 1:
                    if i == 0:
                        cur = (cst, None, info)
                    else:
                        continue
                else:
                    prev = best.get((i, k - 1))
                    if prev is None:
                        continue
                    pinfo = prev[2]
                    pend = pinfo["source_in"] + (pinfo["end"] - pinfo["start"]) * pinfo["speed"]
                    jump = info["source_in"] - pend  # clip seconds skipped at the cut (negative = replay)
                    pen = lam + (back_pen * max(0.0, -jump - 0.04) / 0.1)
                    cur = (prev[0] + cst + pen, i, info)
                if (j, k) not in best or cur[0] < best[(j, k)][0]:
                    best[(j, k)] = cur
    cands = [(best[(n, k)][0], k) for k in range(1, max_pieces + 1) if (n, k) in best]
    if not cands:
        al, be_, sp, cl = fit_piece(v, c)
        s0, spd = shot_params(al, be_, v0)
        return [{"start": v0, "end": v1, "source_in": s0, "speed": spd, "n_landmarks": n, "clipped": cl}], {"flag": "no feasible split"}
    _, kbest = min(cands)
    # backtrack: store chain by re-walking (i, k) states
    shots, j, k = [], n, kbest
    while k >= 1:
        cst, i, info = best[(j, k)]
        shots.append(info)
        j, k = (i, k - 1) if k > 1 else (0, 0)
    shots.reverse()
    for a, b in zip(shots, shots[1:]):
        b["jump_s"] = round(b["source_in"] - (a["source_in"] + (a["end"] - a["start"]) * a["speed"]), 3)
    flags = []
    if clip_dur is not None:
        for s in shots:
            if s["source_in"] < -1e-6 or s["source_in"] + (s["end"] - s["start"]) * s["speed"] > clip_dur + 1e-3:
                flags.append("outside the clip")
    flags += ["speed limit hit" for s in shots if s["clipped"]]
    flags += ["backward jump" for s in shots if s.get("jump_s", 0) < -0.05]
    return shots, {"flags": sorted(set(flags))}
