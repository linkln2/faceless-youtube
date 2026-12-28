"""Beat detection for music-driven edits.

Why not use aubio's beat list directly: on the v011 120 BPM phonk bed, aubio.tempo misses the first ~3 s (warm-up)
and its 512-sample hop quantises the beat period, reporting 120.77 BPM. That drifts ~0.13 s by 20 s - too much for cuts.

Method
  1. aubio phase vocoder (hop 256): full-band spectral flux, 1-5 kHz flux and < 150 Hz flux, lightly smoothed.
  2. aubio.tempo beats (its first ~2 s are discarded: warm-up).
  3. Constant-tempo grid fit for each tempo hypothesis (aubio's estimate, onset-autocorrelation peaks, and their
     half / double / 3:2 relatives inside the style's bpm_range): BPM within +-1.5 % and every phase, scored by the
     1-5 kHz onset strength on the grid (claps/snares: the band that separates beat from half-beat), agreement of
     aubio's beats with the tempo, and a mild preference for tempi near 120. A whole-number BPM is preferred when it scores within 1.5 % of the best fit (produced music
     is almost always on an integer BPM).
  4. Downbeat: of the 4 possible bar phases, the one with the strongest low-band (< 150 Hz: kick, 808) onsets.
  5. Confidence = share of aubio's own beats (after warm-up) within 10 % of a beat of the grid or its half-beats\n     (aubio itself sometimes locks onto the off-beat; that still confirms the tempo). Below 0.5 the track probably
     changes tempo: the raw aubio beats are used instead (method "aubio-raw"), with a warning.

Overrides (from the video spec or tracks.csv) beat detection:
  beats: [t, ...]   manual beat times (s, in the track's own time) -> used as-is (method "manual")
  bpm: X            fixed tempo; phase fitted to the onsets if aubio is available, else `offset`/0 (method "bpm")
  offset: t         time of the first beat (s); with bpm gives a fully manual grid
  downbeat: t       time of any downbeat (s); re-phases the bars
Without aubio and without overrides, analyze() returns None and the caller builds without beat sync.

Results of step 1-5 are cached by file content hash in shared/music/.cache/beats/ (overrides are applied after
the cache, so changing an override never needs a re-analysis).
"""
import hashlib, json, os, warnings
from dataclasses import asdict, dataclass, field

import numpy as np

from . import paths

ANALYZER_VERSION = 8  # bump whenever analysis output changes: old cache entries are then ignored
HOP, WIN = 256, 1024
LATENCY_HOPS = 1.5  # spectral flux peaks ~1.5 hops after the attack (measured: +3..+10 ms on 6 known tracks)

try:
    import aubio  # noqa: F401
    HAVE_AUBIO = True
except ImportError:  # the builder must still work without it
    HAVE_AUBIO = False


@dataclass
class BeatMap:
    bpm: float
    beats: list                    # beat times (s), in the track's own time
    downbeats: list                # subset of beats that start a bar
    beats_per_bar: int = 4
    duration: float = 0.0
    method: str = "grid"           # grid | aubio-raw | manual | bpm
    confidence: float = 1.0
    warnings: list = field(default_factory=list)

    @property
    def period(self):
        return 60.0 / self.bpm

    def grid(self, kind="beat"):
        """Times of the requested grid: 'beat', 'half' (beats + half-beats) or 'bar' (downbeats)."""
        b = np.asarray(self.beats, float)
        if kind == "bar":
            return list(self.downbeats)
        if kind == "half":
            if len(b) < 2:
                return list(b)
            mids = (b[:-1] + b[1:]) / 2
            return sorted(list(b) + list(mids))
        return list(b)

    def shifted(self, offset):
        """Same map in timeline time when the track starts at `offset` seconds before 0 (source in) ...
        i.e. timeline = track_time - source_in + timeline_start; pass offset = timeline_start - source_in."""
        return BeatMap(self.bpm, [t + offset for t in self.beats], [t + offset for t in self.downbeats],
                       self.beats_per_bar, self.duration, self.method, self.confidence, list(self.warnings))

    def to_json(self):
        d = asdict(self)
        d["beats"] = [round(x, 4) for x in self.beats]
        d["downbeats"] = [round(x, 4) for x in self.downbeats]
        return d


# --------------------------------------------------------------------------- analysis


def _file_hash(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _smooth_norm(x):
    k = np.exp(-0.5 * (np.arange(-4, 5) / 1.5) ** 2); k /= k.sum()  # ~8 ms gaussian at hop 256 / 48 kHz
    x = np.convolve(np.asarray(x, float), k, "same")
    return x / (x.max() + 1e-12)


def _read_odf(path, low_hz=150.0, mid_hz=(1000.0, 5000.0)):
    """Per-hop onset strengths and aubio's raw beat times.
    odf  full-band spectral flux (tempo candidates)
    mid  1-5 kHz flux: claps, snares, pluck attacks. Used for the beat phase: on the workspace's generated tracks it is
         the only band that always favours the real beat over the half-beat (hats sit on off-beats above 5 kHz,
         phonk kicks / 808s are syncopated below 150 Hz, and the full mix picked the half-beat on 3 of 6 tracks)
    low  < 150 Hz flux: kick / 808 / bass, for the downbeat
    """
    import aubio
    src = aubio.source(path, 0, HOP)
    sr = src.samplerate
    pv, sd = aubio.pvoc(WIN, HOP), aubio.specdesc("specflux", WIN)
    tempo = aubio.tempo("default", WIN, HOP, sr)
    kl = max(2, int(low_hz * WIN / sr) + 1)
    m0, m1 = int(mid_hz[0] * WIN / sr), int(mid_hz[1] * WIN / sr) + 1
    odf, low, mid, raw, n, prev = [], [], [], [], 0, None
    while True:
        s, r = src()
        spec = pv(s)
        odf.append(float(sd(spec)[0]))
        mag = np.array(spec.norm)
        d = np.maximum(0, mag - prev) if prev is not None else np.zeros_like(mag)
        low.append(float(d[:kl].sum())); mid.append(float(d[m0:m1].sum()))
        prev = mag
        if tempo(s):
            raw.append(float(tempo.get_last_s()))
        n += r
        if r < HOP:
            break
    return _smooth_norm(odf), _smooth_norm(mid), _smooth_norm(low), raw, sr, n / sr


def _fix_octave(bpm, bpm_range):
    if not bpm_range:
        return bpm
    lo, hi = bpm_range
    for f in (1, 2, 0.5, 1.5, 2 / 3, 4, 0.25):
        if lo <= bpm * f <= hi:
            return bpm * f
    return bpm


def _score_grid(odf, fps, period, phases, duration):
    """Mean onset strength on the grid for every phase (vectorised)."""
    k = np.arange(int(duration / period) + 2)
    t = phases[:, None] + k[None, :] * period
    valid = t < duration - 1e-6
    v = np.interp(t * fps, np.arange(len(odf)), odf, right=0.0)
    return (v * valid).sum(1) / np.maximum(valid.sum(1), 1)


def _circ_phase(times, p):
    a = 2 * np.pi * (np.asarray(times) % p) / p
    return float((np.angle(np.exp(1j * a).mean()) % (2 * np.pi)) / (2 * np.pi) * p)


def _fit(odf, fps, duration, bpm0, step=0.01, span=0.03):
    """Best (bpm, phase, score) near bpm0: every BPM within +-span (and the whole numbers in that range) x every
    phase, scored by mean onset strength on the grid. A whole-number BPM wins when within 1.5 % of the best score."""
    best = (-1.0, bpm0, 0.0)
    cands = np.arange(bpm0 * (1 - span), bpm0 * (1 + span), step)
    integers = np.arange(np.ceil(bpm0 * (1 - span)), np.floor(bpm0 * (1 + span)) + 1)
    top = None
    for bpm in np.concatenate([cands, integers]):
        p = 60.0 / bpm
        phases = np.arange(0, p, 1.0 / fps)
        sc = _score_grid(odf, fps, p, phases, duration)
        i = int(sc.argmax())
        cand = (float(sc[i]), float(bpm), float(phases[i]))
        if cand[0] > best[0]:
            best = cand
        if abs(bpm - round(bpm)) < 1e-6 and (top is None or cand[0] > top[0]):
            top = cand
    if top and top[0] >= best[0] * 0.985:
        best = top
    s, bpm, ph = best  # sub-hop phase refinement around the winner
    p = 60.0 / bpm
    fine = np.arange(ph - 1.0 / fps, ph + 1.0 / fps, 0.0005)
    sc = _score_grid(odf, fps, p, fine % p, duration)
    return float(bpm), float(fine[int(sc.argmax())] % p), float(sc.max())


def _tempo_candidates(odf, fps, raw_late, bpm_range):
    """Tempo hypotheses: aubio's median inter-beat interval and onset-autocorrelation peaks, with their half / double /
    3:2 relatives, limited to bpm_range (or 60-200)."""
    lo, hi = bpm_range or (60.0, 200.0)
    base = []
    if len(raw_late) >= 4:
        base.append(60.0 / float(np.median(np.diff(raw_late))))
    x = odf - odf.mean()
    ac = np.correlate(x, x, "full")[len(x) - 1:]
    l0, l1 = int(fps * 60 / 240), min(len(ac) - 1, int(fps * 60 / 40))
    if l1 > l0 + 2:
        seg = ac[l0:l1]
        peaks = [i for i in range(1, len(seg) - 1) if seg[i] >= seg[i - 1] and seg[i] >= seg[i + 1] and seg[i] > 0]
        for i in sorted(peaks, key=lambda i: -seg[i])[:3]:
            base.append(60.0 * fps / (l0 + i))
    out = []
    for b in base:
        for f in (1, 2, 0.5, 1.5, 2 / 3):
            c = b * f
            if lo <= c <= hi and all(abs(c - o) / o > 0.01 for o in out):
                out.append(c)
    return out or [_fix_octave(base[0], bpm_range) if base else 120.0]


def _prior(bpm):  # mild preference for tempi near 120 (resolves 60 vs 120 when both fit equally)
    return float(np.exp(-0.5 * (np.log2(bpm / 120.0) / 1.0) ** 2))


def _grid(bpm, offset, duration):
    p = 60.0 / bpm
    offset = offset % p
    n = int((duration - offset) / p) + 1
    return [offset + i * p for i in range(max(n, 0)) if offset + i * p <= duration + 1e-9]


def _pick_downbeat(beats, strength, fps, per_bar=4):
    """Bar phase (0..per_bar-1) whose beats carry the most low-band onset energy (kick / 808 on the one)."""
    if len(beats) < per_bar * 2:
        return 0, 0.0
    v = np.interp(np.asarray(beats) * fps, np.arange(len(strength)), strength)
    sums = [v[i::per_bar].mean() for i in range(per_bar)]
    i = int(np.argmax(sums))
    rest = sorted(sums)[-2]
    return i, float((sums[i] - rest) / (sums[i] + 1e-9))


def _match(grid, times, tol=None):
    """Share of `times` within tol of the grid (default: 10 % of the beat period, at least 40 ms)."""
    if not len(times):
        return 0.0
    g = np.asarray(grid)
    if tol is None:
        tol = max(0.04, 0.1 * float(np.median(np.diff(g)))) if len(g) > 1 else 0.05
    return float(np.mean([np.abs(g - t).min() <= tol for t in times]))


def _raw_analysis(path, bpm_range=None):
    odf, mid, low, raw, sr, duration = _read_odf(path)
    fps = sr / HOP
    warn = []
    late = [t for t in raw if t > 2.0]  # aubio warm-up: its first beats are late or missing
    if len(late) < 8:
        warn.append("few beats from aubio; tempo and phase fitted from onsets only")
    phase_odf = mid if mid.max() > 0 else odf
    best = None
    for c in _tempo_candidates(odf, fps, late, bpm_range):
        bpm, offset, score = _fit(phase_odf, fps, duration, c, span=0.015)
        g = _grid(bpm, offset, duration)
        p = 60.0 / bpm
        halves = sorted(g + [x + p / 2 for x in g])
        agree = _match(halves, late) if len(late) >= 8 else 1.0  # same tempo, either phase
        rank = score * _prior(bpm) * (0.25 + agree)
        if best is None or rank > best[0]:
            best = (rank, bpm, offset, score, agree, _match(g, late) if late else 0.0)
    _, bpm, offset, score, conf, phase_agree = best
    offset -= LATENCY_HOPS * HOP / sr
    offset = 0.0 if -0.02 < offset < 0 else offset % (60.0 / bpm)  # a beat right at 0 stays at 0 (no wrap)
    beats = _grid(bpm, offset, duration)
    period = 60.0 / bpm
    if len(late) < 8:
        conf = 0.5 if score > 0.05 else 0.0
    method = "grid"
    if len(late) >= 8 and conf < 0.5:
        warn.append(f"beat grid matches only {conf:.0%} of detected beats: tempo may vary; using raw aubio beats")
        method = "aubio-raw"
        back = list(np.arange(late[0] - period, -1e-9, -period))[::-1]  # extrapolate the warm-up backwards
        beats = [float(x) for x in back] + late
    db_i, db_conf = _pick_downbeat(beats, low if low.max() > 0 else odf, fps)
    return {"version": ANALYZER_VERSION, "bpm": bpm, "offset": offset, "beats": beats, "downbeat_index": db_i,
            "downbeat_confidence": db_conf, "duration": duration, "method": method, "confidence": conf,
            "aubio_phase_agreement": phase_agree, "grid_score": score, "warnings": warn}


def _cache_path(digest, bpm_range, cache_dir):
    key = f"{digest}-v{ANALYZER_VERSION}" + (f"-{bpm_range[0]}-{bpm_range[1]}" if bpm_range else "")
    return os.path.join(cache_dir, key + ".json")


def analyze_cached(path, bpm_range=None, cache_dir=None, refresh=False):
    """Raw analysis dict for `path`, from the cache when the same file content was analysed before."""
    cache_dir = cache_dir or os.environ.get("SHORTKIT_BEAT_CACHE") or paths.BEAT_CACHE
    digest = _file_hash(path)
    cp = _cache_path(digest, tuple(bpm_range) if bpm_range else None, cache_dir)
    if not refresh and os.path.exists(cp):
        with open(cp) as f:
            d = json.load(f)
        d["cached"] = True
        return d
    d = _raw_analysis(path, bpm_range)
    os.makedirs(cache_dir, exist_ok=True)
    with open(cp, "w") as f:
        json.dump({**d, "file": paths.rel(path), "sha1": digest}, f, indent=1)
    d["cached"] = False
    return d


def _duration_of(path):
    try:
        import soundfile as sf
        return float(sf.info(path).duration)
    except Exception:  # noqa: BLE001 - any reader failure: unknown duration
        return 0.0


def _rephase(beats, downbeat, per_bar):
    if downbeat is None or not beats:
        return None
    b = np.asarray(beats)
    i = int(np.abs(b - downbeat).argmin())
    return i % per_bar


def analyze(path, bpm=None, beats=None, offset=None, downbeat=None, bpm_range=None, beats_per_bar=4,
            cache_dir=None, refresh=False):
    """BeatMap for a music file, applying manual overrides. Returns None when nothing can be determined
    (no aubio and no overrides); callers then build without beat sync."""
    warn = []
    duration = _duration_of(path) if path and os.path.exists(path) else 0.0
    if beats:  # fully manual
        b = sorted(float(x) for x in beats)
        tempo = 60.0 / float(np.median(np.diff(b))) if len(b) > 1 else float(bpm or 120.0)
        i = _rephase(b, downbeat, beats_per_bar) or 0
        return BeatMap(float(bpm or tempo), b, b[i::beats_per_bar], beats_per_bar, duration or b[-1], "manual", 1.0, warn)
    raw = None
    if HAVE_AUBIO and path and os.path.exists(path):
        try:
            raw = analyze_cached(path, bpm_range, cache_dir, refresh)
        except Exception as e:  # noqa: BLE001 - unreadable file etc.: fall back to overrides
            warn.append(f"beat analysis failed ({e}); falling back")
    elif not HAVE_AUBIO:
        warn.append("aubio not installed; beat detection unavailable")
    if bpm:  # fixed tempo; phase from override, else from the onsets, else 0
        bpm = float(bpm)
        if offset is None and raw:
            p = 60.0 / bpm
            ph = raw["offset"] if abs(raw["bpm"] - bpm) < 0.01 else None
            if ph is None:  # phase for the requested tempo: circular mean of the detected grid modulo the period
                ph = _circ_phase(raw["beats"], p)
            offset = ph
        b = _grid(bpm, float(offset or 0.0), duration or (raw or {}).get("duration", 0.0))
        i = _rephase(b, downbeat, beats_per_bar)
        if i is None:
            i = (raw or {}).get("downbeat_index", 0) if raw and abs(raw["bpm"] - bpm) < 0.01 else 0
        return BeatMap(bpm, b, b[i::beats_per_bar], beats_per_bar, duration, "bpm", 1.0, warn)
    if not raw:
        for w in warn:
            warnings.warn(w)
        return None
    b = [float(x) for x in raw["beats"]]
    if offset is not None and raw["method"] == "grid":
        b = _grid(raw["bpm"], float(offset), raw["duration"])
    i = _rephase(b, downbeat, beats_per_bar)
    if i is None:
        i = raw["downbeat_index"]
        if raw.get("downbeat_confidence", 0) < 0.05:
            warn.append("downbeat is a guess (weak accent pattern); set `downbeat` to be sure")
    return BeatMap(float(raw["bpm"]), b, b[i::beats_per_bar], beats_per_bar, raw["duration"], raw["method"],
                   float(raw["confidence"]), warn + list(raw.get("warnings", [])))
