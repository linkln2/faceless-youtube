"""'Winter Light' - original two-minute piano piece for the 432 Hz PoC (Mind Charged).

Hand-composed score (no randomness in the notes). Two performances are derived from it:
  basic      : strict 54 BPM, every note velocity 64, notated durations, pedal up+down on the
               same instant at every chord change.
  expressive : phrase-level dynamics, rubato, melody lead, legato, legato (syncopated) pedalling,
               rolled final chord, una corda in the coda. Tempo map is solved so that the climax
               lands at exactly T/phi and the piece ends at exactly T = 120 s.

Form (bars, 4/4, Db major, 54 BPM -> 1 bar = 4.444 s):
  Intro 3 | A 8 | B 5 | A' 8 | Coda 3   = 27 bars = 108 beats = 120.000 s
  Section lengths are Fibonacci numbers; climax (melodic high Db6, widest register, loudest) at
  108 / phi^... = 66.75 beats (bar 17, beat 3.75) = 0.618 of the piece.
  Inside A, its own local high (Ab5) falls on bar 9, its 0.618 point (A starts bar 4; 3 + 8*0.618 = 7.9).
"""
import math

import numpy as np

PHI = (1 + 5 ** 0.5) / 2
BPM = 54.0
BEAT = 60.0 / BPM
BARS = 27
TOTAL_BEATS = BARS * 4
DURATION = TOTAL_BEATS * BEAT  # 120.000 s
PEAK_BEAT = 66.75
LEAD_IN = 0.5  # s of silence before the first note (both versions)
RING_OUT = 3.5  # s the final chord rings on after the notated end (expressive version only)
SECTIONS = [("Intro", 0, 3), ("A", 3, 8), ("B", 11, 5), ("A'", 16, 8), ("Coda", 24, 3)]

# --- note names --------------------------------------------------------------------------
_PC = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def n(name):
    """'Db5' -> 73 (C4 = 60)."""
    return 12 * (int(name[-1]) + 1) + _PC[name[:-1]]


def chord(*names):
    return [n(x) for x in names]


# --- left-hand voicings (low to high) ----------------------------------------------------
V = {
    "Db":     chord("Db2", "Ab2", "Eb3", "F3", "Ab3"),      # Db add9
    "Ab/C":   chord("C2", "Ab2", "C3", "Eb3", "Ab3"),
    "Bbm9":   chord("Bb1", "F2", "C3", "Db3", "F3"),
    "Gbmaj9": chord("Gb2", "Db3", "F3", "Ab3", "Bb3"),
    "Db/F":   chord("F2", "Ab2", "Db3", "Eb3", "Ab3"),
    "Gb9":    chord("Gb2", "Db3", "Gb3", "Ab3", "Bb3"),     # Gb add9
    "Ebm9":   chord("Eb2", "Bb2", "F3", "Gb3", "Bb3"),
    "Absus":  chord("Ab2", "Eb3", "Gb3", "Ab3", "Db4"),     # Ab7sus4
    "Ab7":    chord("Ab2", "Eb3", "Gb3", "Ab3", "C4"),
    "Bbm":    chord("Bb1", "F2", "Bb2", "Db3", "F3"),
    "Fm7":    chord("F2", "C3", "Eb3", "Ab3", "C4"),
    "Db/Ab":  chord("Ab2", "Db3", "F3", "Ab3", "Db4"),
    "Gbm/Db": chord("Db2", "Db3", "Gb3", "A3", "Db4"),      # borrowed iv over tonic pedal
    "Dbfin":  chord("Db2", "Ab2", "Eb3", "Ab3"),
}

FLOW = [0, 1, 2, 3, 4, 3, 2, 1]        # eighth-note arpeggio
FLOW2 = [0, 1, 2, 3, 4, 2, 3, 1]       # variant used in B and A'
QUART = [0, 2, 3, 4]

# --- the score: per bar -> harmony segments and right hand ---------------------------------
# harmony: list of (beat_in_bar, voicing, pattern, step_beats, extra) ; extra 'bass8' doubles root an octave lower
# melody:  list of (beat_in_bar, dur_beats, note)
# inner:   right-hand harmony notes under the melody
# bell:    soft high single notes (colour, not melody)
BAR = [
    # Intro (bars 1-3)
    dict(h=[(0, "Db", QUART, 1, None)], bell=[(2, 2, "Ab5")]),
    dict(h=[(0, "Gbmaj9", QUART, 1, None)], bell=[(2, 2, "F5")]),
    dict(h=[(0, "Absus", QUART, 1, None), (3, "Ab7", [4], 1, None)],
         m=[(0, 2, "Eb5"), (2, 1, "Db5"), (3, 1, "C5")]),
    # A (bars 4-11)
    dict(h=[(0, "Db", FLOW, .5, None)], m=[(0, 2, "F5"), (2, 1, "Eb5"), (3, 1, "Db5")]),
    dict(h=[(0, "Ab/C", FLOW, .5, None)], m=[(0, 3, "Eb5"), (3, 1, "Ab4")]),
    dict(h=[(0, "Bbm9", FLOW, .5, None)], m=[(0, 1.5, "Db5"), (1.5, .5, "C5"), (2, 1, "Db5"), (3, 1, "F5")]),
    dict(h=[(0, "Gbmaj9", FLOW, .5, None)], m=[(0, 3, "F5"), (3, 1, "Eb5")]),
    dict(h=[(0, "Db/F", FLOW, .5, None)], m=[(0, 1.5, "Db5"), (1.5, .5, "Eb5"), (2, 1.5, "F5"), (3.5, .5, "Gb5")]),
    dict(h=[(0, "Gb9", FLOW, .5, None)], m=[(0, 2.5, "Ab5"), (2.5, .5, "Gb5"), (3, 1, "F5")]),
    dict(h=[(0, "Ebm9", FLOW, .5, None)], m=[(0, 2, "Eb5"), (2, 1, "Db5"), (3, 1, "Eb5")]),
    dict(h=[(0, "Absus", FLOW[:4], .5, None), (2, "Ab7", FLOW[:4], .5, None)], m=[(0, 2, "Db5"), (2, 2, "C5")]),
    # B (bars 12-16)
    dict(h=[(0, "Bbm", FLOW2, .5, None)], m=[(0, 1.5, "F5"), (1.5, .5, "Gb5"), (2, 1, "F5"), (3, 1, "Db5")]),
    dict(h=[(0, "Fm7", FLOW2, .5, None)], m=[(0, 1.5, "Eb5"), (1.5, .5, "F5"), (2, 2, "Ab5")]),
    dict(h=[(0, "Gbmaj9", FLOW2, .5, None)], m=[(0, 2, "Bb5"), (2, 1, "Ab5"), (3, 1, "Gb5")], inner=[(0, 2, "Db5")]),
    dict(h=[(0, "Ebm9", FLOW2, .5, None)], m=[(0, 2, "F5"), (2, 1, "Gb5"), (3, 1, "Ab5")]),
    dict(h=[(0, "Absus", FLOW2[:4], .5, None), (2, "Ab7", FLOW2[:4], .5, None)],
         m=[(0, 1.5, "Ab5"), (1.5, .5, "Bb5"), (2, 1, "Ab5"), (3, 1, "C6")]),
    # A' (bars 17-24) - climax on bar 17 beat 3.75
    dict(h=[(0, "Gbmaj9", FLOW2, .5, "bass8")], m=[(0, 2, "Bb5"), (2, .75, "Ab5"), (2.75, 1.25, "Db6")],
         inner=[(0, 2, "Db5"), (2.75, 1.25, "F5"), (2.75, 1.25, "Bb5")]),
    dict(h=[(0, "Db/F", FLOW2, .5, "bass8")], m=[(0, 2, "Ab5"), (2, 1, "F5"), (3, 1, "Eb5")], inner=[(0, 2, "Db5")]),
    dict(h=[(0, "Bbm9", FLOW, .5, None)], m=[(0, 2, "F5"), (2, 1, "Eb5"), (3, 1, "Db5")]),
    dict(h=[(0, "Gb9", FLOW, .5, None)], m=[(0, 3, "Eb5"), (3, 1, "Bb4")]),
    dict(h=[(0, "Db/Ab", FLOW, .5, None)], m=[(0, 1.5, "Db5"), (1.5, .5, "C5"), (2, 1, "Db5"), (3, 1, "Ab5")]),
    dict(h=[(0, "Ebm9", QUART, 1, None)], m=[(0, 2, "Gb5"), (2, 1, "F5"), (3, 1, "Eb5")]),
    dict(h=[(0, "Absus", QUART[:2], 1, None), (2, "Ab7", QUART[:2], 1, None)],
         m=[(0, 2, "Eb5"), (2, 1, "Db5"), (3, 1, "C5")]),
    dict(h=[(0, "Db", QUART, 1, None)], m=[(0, 4, "Db5")], bell=[(2, 2, "Ab5")]),
    # Coda (bars 25-27)
    dict(h=[(0, "Gbmaj9", [0, 3], 2, None)], m=[(0, 3, "F5"), (3, 1, "Eb5")]),
    dict(h=[(0, "Gbm/Db", [0, 3], 2, None)], m=[(0, 2, "Db5"), (2, 2, "A4")]),
    dict(h=[(0, "Dbfin", "roll", 4, None)], inner=[(0, 4, "Db4"), (0, 4, "F4")], m=[(0, 4, "Ab4")], bell=[(2, 2, "Ab5")]),
]
assert len(BAR) == BARS


def build_score():
    """Returns notes [(beat, dur, pitch, role, bar)] and harmony-change beats."""
    notes, changes = [], []
    for b, bar in enumerate(BAR):
        base = 4 * b
        segs = bar["h"]
        for i, (st, vname, pat, step, extra) in enumerate(segs):
            end = segs[i + 1][0] if i + 1 < len(segs) else 4
            changes.append(base + st)
            voicing = V[vname]
            if pat == "roll":
                for p in voicing:
                    notes.append((base + st, end - st, p, "roll", b))
                continue
            k, t = 0, st
            while t < end - 1e-9:
                idx = pat[k % len(pat)]
                d = min(end - t, max(step * 2, 1.0))
                role = "bass" if idx == 0 else "acc"
                notes.append((base + t, d, voicing[idx], role, b))
                if extra == "bass8" and t == st:
                    notes.append((base + t, end - st, voicing[0] - 12, "bass", b))
                t += step
                k += 1
        for st, d, nm in bar.get("m", []):
            notes.append((base + st, d, n(nm), "mel", b))
        for st, d, nm in bar.get("inner", []):
            notes.append((base + st, d, n(nm), "inner", b))
        for st, d, nm in bar.get("bell", []):
            notes.append((base + st, d, n(nm), "bell", b))
    notes.sort(key=lambda x: (x[0], x[2]))
    return notes, sorted(set(changes))


# --- performance: basic ------------------------------------------------------------------
def perform_basic(notes, changes):
    t = lambda beat: LEAD_IN + beat * BEAT
    ev = [(t(b), t(b + d), p, 64) for b, d, p, role, bar in notes]
    ccs = []
    for c in changes:
        ccs.append((t(c), 64, 0))
        ccs.append((t(c), 64, 127))
    ccs.append((t(TOTAL_BEATS), 64, 0))
    return ev, ccs, {"beat_to_time": t, "release_time": t(TOTAL_BEATS)}


# --- performance: expressive -------------------------------------------------------------
PHRASES = [(0, 12, .10), (12, 16, .08), (28, 16, .14), (44, 20, .05), (64, 16, .08), (80, 16, .14), (96, 12, 0)]
TENSION = [(0, .20), (12, .30), (32, .46), (44, .36), (56, .58), (64, .80), (66.75, 1.0), (72, .74),
           (84, .55), (96, .34), (104, .20), (108, .12)]


def tension(beat):
    xs, ys = zip(*TENSION)
    return float(np.interp(beat, xs, ys))


def tempo_factor(beat):
    """Local tempo multiplier (>1 = faster) before global normalisation."""
    f = 1.0
    for st, ln, rit in PHRASES:
        if st <= beat < st + ln:
            x = (beat - st) / ln
            f *= 1 + 0.03 * math.sin(math.pi * x)            # gentle forward motion mid-phrase
            r = (beat - (st + ln - 1.5)) / 1.5               # ritardando over the last 1.5 beats
            if r > 0:
                f *= 1 - rit * r * r
    if 66.0 <= beat < 66.75:
        f *= 0.90                                            # lean into the climax note
    if 66.75 <= beat < 68.0:
        f *= 0.95                                            # let it bloom
    if beat >= 100:
        f *= 1 - 0.28 * ((beat - 100) / 8) ** 1.5            # final broadening
    return f


def solve_tempo_map(step=1 / 32):
    """beat -> seconds with scale s(b) = s1..s2 (smoothstep between bars 15 and 20), solved so that
    T(PEAK_BEAT) = DURATION/phi and T(TOTAL_BEATS) = DURATION exactly."""
    grid = np.arange(0, TOTAL_BEATS + step / 2, step)
    mids = grid[:-1] + step / 2
    dur = np.array([BEAT * step / tempo_factor(b) for b in mids])
    x = np.clip((mids - 56) / (80 - 56), 0, 1)
    w2 = x * x * (3 - 2 * x)
    w1 = 1 - w2
    A = np.concatenate([[0], np.cumsum(dur * w1)])
    B = np.concatenate([[0], np.cumsum(dur * w2)])
    ip = lambda arr, b: float(np.interp(b, grid, arr))
    M = np.array([[ip(A, PEAK_BEAT), ip(B, PEAK_BEAT)], [ip(A, TOTAL_BEATS), ip(B, TOTAL_BEATS)]])
    s1, s2 = np.linalg.solve(M, [DURATION / PHI, DURATION])
    T = s1 * A + s2 * B
    local_bpm = np.array([60 * step / (d * (s1 * a + s2 * c)) for d, a, c in zip(dur, w1, w2)])
    return (lambda b: LEAD_IN + float(np.interp(b, grid, T))), {"s1": s1, "s2": s2, "grid": mids,
                                                                "bpm": local_bpm}


def ar1(nvals, sigma, rho, rng):
    out, v = [], 0.0
    for _ in range(nvals):
        v = rho * v + math.sqrt(1 - rho * rho) * rng.normal(0, sigma)
        out.append(v)
    return out


def melodic_phrases(notes):
    """Group melody notes into phrases separated by a long note (>=2 beats) end or bar-pair."""
    mel = [x for x in notes if x[3] == "mel"]
    groups, cur = [], []
    for x in mel:
        cur.append(x)
        if x[1] >= 2 or (x[0] + x[1]) % 8 == 0:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def perform_expressive(notes, changes, seed=17):
    rng = np.random.default_rng(seed)
    t, tm = solve_tempo_map()
    # velocity shaping for melody: phrase arc + tension curve
    arc = {}
    for g in melodic_phrases(notes):
        k = len(g)
        for i, x in enumerate(g):
            pos = (i + 0.5) / k
            a = 5 * math.sin(math.pi * min(1, pos * 1.15))      # rise to ~60 % of the phrase
            if i == k - 1 and k > 1:
                a -= 5                                          # soft phrase ending
            arc[(x[0], x[2])] = a
    mel_noise = iter(ar1(len(notes), 2.2, 0.5, rng))
    acc_noise = iter(ar1(len(notes), 2.0, 0.5, rng))
    tim_noise_m = iter(ar1(len(notes), 0.005, 0.7, rng))
    tim_noise_a = iter(ar1(len(notes), 0.007, 0.7, rng))

    mel_sorted = sorted([x for x in notes if x[3] == "mel"])
    next_mel = {mel_sorted[i][0]: mel_sorted[i + 1][0] for i in range(len(mel_sorted) - 1)}

    ev = []
    for b, d, p, role, bar in notes:
        T = tension(b)
        base = 30 + 44 * T                                     # melody dynamic: ~39 .. 74
        on = t(b)
        off = t(b + d)
        if role == "mel":
            v = base + arc.get((b, p), 0) + next(mel_noise)
            if abs(b - PEAK_BEAT) < 1e-6:
                v += 4
            on += -0.010 + next(tim_noise_m)                   # melody leads the hand by ~10 ms
            nb = next_mel.get(b)
            if nb is not None and abs(nb - (b + d)) < 1e-6:
                off = t(nb) + 0.035                            # finger legato overlap
            if abs(b - PEAK_BEAT) < 1e-6:
                on += 0.03                                     # tiny agogic delay on the peak note
        elif role == "inner":
            v = base - 13 + next(acc_noise)
            on += 0.012 + next(tim_noise_a) * 0.5
        elif role == "bell":
            v = base - 9 + next(acc_noise)
            on += next(tim_noise_m)
        elif role == "roll":
            v = base - 4 + next(acc_noise)
        else:  # bass / acc
            beat_in_bar = b % 4
            v = base - 15 + next(acc_noise)
            if role == "bass":
                v += 5
            if p == max(V_by_pitch_bar(bar)):
                v -= 3                                         # top of the arpeggio a touch lighter
            if abs(beat_in_bar - round(beat_in_bar)) > 1e-6:
                v -= 2                                         # off-beat eighths lighter
            on += next(tim_noise_a)
        ev.append([on, off, p, int(np.clip(round(v), 24, 96)), role, b])

    # rolled final chord (bottom to top), right hand after left hand
    final = [e for e in ev if e[4] in ("roll", "inner") and e[5] == 104] + \
            [e for e in ev if e[4] == "mel" and e[5] == 104]
    final.sort(key=lambda e: e[2])
    t0 = t(104)
    for i, e in enumerate(final):
        e[0] = t0 + 0.055 * i
    # the notated music ends at T_end = 120 s; the final bar's chord is allowed to ring on under the
    # pedal for RING_OUT seconds and is then released (dampers), as a pianist would at a quiet ending.
    t_end = t(TOTAL_BEATS)
    t_rel = t_end + RING_OUT
    for e in ev:
        e[1] = t_rel if e[5] >= 104 else min(max(e[1], e[0] + 0.05), t_end)

    # legato ("syncopated") pedalling: lift just after the new harmony sounds, re-press ~0.15 s later
    ccs = [(LEAD_IN - 0.12, 64, 127)]
    for c in changes:
        if c == 0:
            continue
        tc = t(c)
        ccs += [(tc + 0.015, 64, 90), (tc + 0.04, 64, 40), (tc + 0.07, 64, 0),
                (tc + 0.14, 64, 50), (tc + 0.175, 64, 100), (tc + 0.21, 64, 127)]
    # slow pedal release after the ring-out (dampers settle gradually)
    ccs += [(t_rel - 0.4, 64, 100), (t_rel - 0.2, 64, 60), (t_rel, 64, 0)]
    # No una corda (CC67): Osiris's soft-pedal samples measured ~17 dB quieter (coda fell to -44 LUFS)
    # and Salamander has no soft-pedal samples, so it is left out of this comparison.
    ccs.sort(key=lambda c: c[0])
    out = [(e[0], e[1], e[2], e[3]) for e in ev]
    return out, ccs, {"beat_to_time": t, "release_time": t_rel, "tempo": tm,
                      "roles": [(e[4], e[5]) for e in ev]}


_bar_cache = {}


def V_by_pitch_bar(bar):
    if bar not in _bar_cache:
        _bar_cache[bar] = [V[s[1]][i] for s in BAR[bar]["h"] for i in
                           (range(len(V[s[1]])) if s[2] == "roll" else s[2])]
    return _bar_cache[bar]
