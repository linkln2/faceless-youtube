"""Song analysis for the music-first singing pipeline: vocal stem, vocal bursts, lyric word timing.

Pure helpers (numpy / stdlib) plus thin wrappers around Demucs and whisper.cpp (subprocesses, cached by hash).
All times are SONG time (seconds in the music file) unless a name says otherwise.

lyrics-timing.json is the manual correction file: per lyric line / word {text, start, end, source, locked}.
source is whisper | interpolated | manual. Entries with source "manual" or "locked": true survive every re-run.
"""
import difflib, hashlib, json, os, re, shutil, subprocess, unicodedata

import numpy as np

SR = 16000
WHISPER_CLI = "/opt/homebrew/bin/whisper-cli"
WHISPER_MODEL = os.path.expanduser("~/.cache/hyperframes/whisper/models/ggml-small.bin")
DEMUCS_PY = os.path.expanduser("~/.venvs/demucs/bin/python")


# --------------------------------------------------------------------------- audio helpers


def load_audio(path, sr=SR, start=0.0, dur=None):
    """Mono float32 samples via ffmpeg (any container)."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", path]
    if dur is not None:
        cmd += ["-t", f"{dur}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    out = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(out, np.float32).copy()


def file_hash(path, n=1 << 20):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        h.update(f.read(n))
        f.seek(0, 2)
        h.update(str(f.tell()).encode())
    return h.hexdigest()[:12]


def envelope_db(x, sr=SR, hop=0.01, win=0.025):
    """Frame RMS in dB, one value per `hop`."""
    h, w = int(sr * hop), int(sr * win)
    n = max(0, (len(x) - w) // h + 1)
    if n == 0:
        return np.zeros(0)
    idx = np.arange(w)[None, :] + h * np.arange(n)[:, None]
    rms = np.sqrt((x[idx] ** 2).mean(axis=1) + 1e-12)
    return 20 * np.log10(rms)


def bursts_from_env(env_db, hop=0.01, rel_db=-24.0, min_gap=0.12, min_len=0.12, t0=0.0):
    """[(start, end)] where the vocal level is within rel_db of its 99th percentile (gaps < min_gap are closed)."""
    if len(env_db) == 0:
        return []
    ref = np.percentile(env_db, 99)
    act = env_db > ref + rel_db
    segs, i, n = [], 0, len(act)
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]:
                j += 1
            segs.append([i * hop, j * hop])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [(round(t0 + a, 3), round(t0 + b, 3)) for a, b in merged if b - a >= min_len]


# --------------------------------------------------------------------------- stem and whisper (subprocess, cached)


def ensure_stem(song, start, end, outdir, stem=None, stem_start=0.0, demucs_py=DEMUCS_PY):
    """Path of a vocal stem covering [start, end] and the song time of its sample 0. Demucs result cached by
    (song hash, start, end). `stem` supplies an existing stem file (its sample 0 is song time `stem_start`)."""
    if stem:
        return stem, float(stem_start)
    key = hashlib.sha1(f"{file_hash(song)}|{start:.3f}|{end:.3f}".encode()).hexdigest()[:12]
    d = os.path.join(outdir, "stems", key)
    out = os.path.join(d, "vocals.wav")
    if not os.path.exists(out):
        os.makedirs(d, exist_ok=True)
        src = os.path.join(d, "section.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-t", f"{end - start}", "-i", song, "-vn",
                        "-ar", "44100", "-ac", "2", src], check=True)
        tmp = os.path.join(d, "demucs")
        subprocess.run([demucs_py, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-d", "mps", "-o", tmp, src],
                       check=True, capture_output=True)
        shutil.copy(os.path.join(tmp, "htdemucs", "section", "vocals.wav"), out)
        shutil.rmtree(tmp, ignore_errors=True)
        os.remove(src)
    return out, float(start)


def whisper_words(stem, outdir, prompt="", model=WHISPER_MODEL, refresh=False):
    """[(text, start, end)] in STEM time (whisper.cpp, one word per segment). Cached by stem hash / model / prompt."""
    key = hashlib.sha1(f"{file_hash(stem)}|{os.path.basename(model)}|{prompt}".encode()).hexdigest()[:12]
    os.makedirs(os.path.join(outdir, "work"), exist_ok=True)
    base = os.path.join(outdir, "work", f"whisper-{key}")
    if refresh or not os.path.exists(base + ".json"):
        wav = base + ".16k.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", stem, "-ac", "1", "-ar", "16000", wav], check=True)
        cmd = [WHISPER_CLI, "-m", model, "-l", "en", "-f", wav, "-ml", "1", "-sow", "-mc", "0", "-np", "-oj", "-of", base]
        if prompt:
            cmd += ["--prompt", prompt]
        subprocess.run(cmd, check=True, capture_output=True)
        os.remove(wav)
    data = json.load(open(base + ".json"))
    words = []
    for seg in data.get("transcription", []):
        t = seg.get("text", "").strip()
        if not t or re.fullmatch(r"[\[\(].*[\]\)]", t):
            continue
        words.append((t, seg["offsets"]["from"] / 1000.0, seg["offsets"]["to"] / 1000.0))
    return words


# --------------------------------------------------------------------------- lyrics and token matching


def norm(w):
    """Comparison form of a word: lower case, accents and punctuation removed, a few spelling folds."""
    s = unicodedata.normalize("NFKD", w.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]", "", s)
    for a, b in (("oo", "u"), ("ph", "f"), ("ck", "k"), ("ee", "i"), ("ey", "i"), ("y", "i"), ("c", "k")):
        s = s.replace(a, b)
    return s


def syllables(w):
    s = unicodedata.normalize("NFKD", w.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return max(1, len(re.findall(r"[aeiouy]+", s)))


def parse_lyrics(path):
    """[{index, text, words}] for each non-empty line; words keep the user's spelling exactly."""
    out = []
    for i, line in enumerate(open(path, encoding="utf-8").read().splitlines()):
        t = line.strip()
        if t:
            out.append({"index": i, "text": t, "words": t.split()})
    return out


def similarity(a, b):
    na, nb = norm(a), norm(b)
    if not na or not nb:
        return 0.0
    return difflib.SequenceMatcher(None, na, nb).ratio()


def match_tokens(tokens, words, min_sim=0.5, gap=0.25):
    """Monotonic alignment of whisper tokens to lyric words.
    tokens: [(text, start, end)], words: [str] (flat lyric words in order). The lyric region is free at both ends
    (a section is a slice of the song); skipping words inside the region costs `gap`, skipping a token costs `gap`.
    Returns {word_index: token_index} for matched pairs (similarity >= min_sim)."""
    n, m = len(tokens), len(words)
    if n == 0 or m == 0:
        return {}
    sim = np.zeros((n, m))
    for i, t in enumerate(tokens):
        for j, w in enumerate(words):
            sim[i, j] = similarity(t[0], w)
    NEG = -1e9
    dp = np.full((n + 1, m + 1), NEG)
    dp[0, :] = 0.0  # free lyric start
    bt = np.zeros((n + 1, m + 1), np.int8)  # 0 start,1 match,2 skip token,3 skip word
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0 and j >= 0:
                continue
            best, how = NEG, 0
            if i > 0 and j > 0 and sim[i - 1, j - 1] >= min_sim and dp[i - 1, j - 1] > NEG / 2:
                v = dp[i - 1, j - 1] + sim[i - 1, j - 1]
                if v > best:
                    best, how = v, 1
            if i > 0 and dp[i - 1, j] > NEG / 2:
                v = dp[i - 1, j] - gap
                if v > best:
                    best, how = v, 2
            if j > 0 and dp[i, j - 1] > NEG / 2 and i > 0:
                v = dp[i, j - 1] - gap
                if v > best:
                    best, how = v, 3
            dp[i, j], bt[i, j] = best, how
    j = int(np.argmax(dp[n]))
    i, pairs = n, {}
    while i > 0:
        how = bt[i, j]
        if how == 1:
            pairs[j - 1] = i - 1
            i, j = i - 1, j - 1
        elif how == 2:
            i -= 1
        elif how == 3:
            j -= 1
        else:
            break
    return pairs



# --------------------------------------------------------------------------- onsets (shared with the aligner)


def onset_env(x, sr=SR, hop=0.01, nfft=512, fmin=80.0, fmax=4000.0):
    """Spectral-flux onset strength, one value per `hop` s (log-compressed magnitude, positive differences),
    scaled so its 99th percentile is 1. Returns (env, frame_times_offset) where frame k is at k*hop + nfft/2/sr."""
    h = int(sr * hop)
    if len(x) < nfft + h:
        return np.zeros(0)
    n = (len(x) - nfft) // h + 1
    idx = np.arange(nfft)[None, :] + h * np.arange(n)[:, None]
    mag = np.abs(np.fft.rfft(x[idx] * np.hanning(nfft), axis=1))
    f = np.fft.rfftfreq(nfft, 1 / sr)
    mag = np.log1p(30.0 * mag[:, (f >= fmin) & (f <= fmax)] / (nfft / 4))
    flux = np.maximum(mag[1:] - mag[:-1], 0).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux = np.convolve(flux, np.hanning(5) / np.hanning(5).sum(), mode="same")
    ref = np.percentile(flux, 99) if flux.any() else 1.0
    return flux / max(ref, 1e-9)


def env_time0(nfft=512, sr=SR):
    return nfft / 2 / sr


def pick_peaks(env, hop=0.01, thr=0.12, min_dist=0.06, t0=0.0, shift=None):
    """[(time, strength)] local maxima above thr (relative to the 99th percentile) at least min_dist apart."""
    shift = env_time0() if shift is None else shift
    pk = [i for i in range(1, len(env) - 1) if env[i] >= thr and env[i] >= env[i - 1] and env[i] > env[i + 1]]
    pk.sort(key=lambda i: -env[i])
    keep = []
    for i in pk:
        if all(abs(i - j) * hop >= min_dist for j in keep):
            keep.append(i)
    return [(round(t0 + i * hop + shift, 3), float(min(env[i], 3.0))) for i in sorted(keep)]


def anchor_syllables(prior, first_of_line, peaks, bursts, sigma=0.45, c_peak=0.15, c_syl=2.5, bonus=1.0, beta=0.6):
    """Monotonic assignment of syllables to onset peaks. prior: rough start time per syllable; first_of_line: bool per
    syllable. Returns a list: peak time or None per syllable."""
    S, P = len(prior), len(peaks)
    if S == 0 or P == 0:
        return [None] * S
    tp = np.array([p[0] for p in peaks]); wp = np.array([p[1] for p in peaks])
    bstart = np.array([any(abs(t - a) < 0.07 for a, _ in bursts) for t in tp])
    D = np.full((S + 1, P + 1), 1e9); B = np.zeros((S + 1, P + 1), np.int8)
    D[0, 0] = 0
    for p in range(1, P + 1):
        D[0, p] = D[0, p - 1] + c_peak * 0.0  # leading peaks are free
        B[0, p] = 2
    for s in range(1, S + 1):
        D[s, 0] = D[s - 1, 0] + c_syl; B[s, 0] = 3
        for p in range(1, P + 1):
            d = abs(tp[p - 1] - prior[s - 1])
            m = 1e9 if d > 2.0 else min((d / sigma) ** 2, 9.0) - beta * min(wp[p - 1], 1.5)
            if first_of_line[s - 1] and bstart[p - 1]:
                m -= bonus
            c = [D[s - 1, p - 1] + m, D[s, p - 1] + c_peak, D[s - 1, p] + c_syl]
            k = int(np.argmin(c)); D[s, p] = c[k]; B[s, p] = k + 1
    # free trailing peaks
    p = int(np.argmin(D[S])); s = S
    out = [None] * S
    while s > 0 and (s > 0 or p > 0):
        b = B[s, p] if p > 0 or s > 0 else 0
        if p == 0:
            s -= 1
        elif b == 1:
            out[s - 1] = float(tp[p - 1]); s -= 1; p -= 1
        elif b == 2:
            p -= 1
        else:
            s -= 1
    return out


# --------------------------------------------------------------------------- word timing


def _burst_of(t, bursts):
    for a, b in bursts:
        if a - 0.05 <= t <= b + 0.05:
            return (a, b)
    return None


def _spread(items, lo, hi, bursts):
    """Distribute `items` (list of weights) over the active (burst) time inside [lo, hi]; [(start, end)]."""
    segs = [(max(a, lo), min(b, hi)) for a, b in bursts if min(b, hi) - max(a, lo) > 0.02]
    if sum(b - a for a, b in segs) < 0.05:
        segs = [(lo, hi)]
    total = sum(b - a for a, b in segs)
    cum = np.concatenate([[0], np.cumsum(items)]) / float(sum(items)) * total

    def at(c):  # active-time offset -> real time
        acc = 0.0
        for a, b in segs:
            if c <= acc + (b - a) + 1e-9:
                return a + (c - acc)
            acc += b - a
        return segs[-1][1]
    return [(round(at(cum[k]), 3), round(at(cum[k + 1]), 3)) for k in range(len(items))]


def _rate_cost(n_syl, dur, r0=4.5):
    rate = max(n_syl, 0.5) / max(dur, 0.05)
    return float(np.log(rate / r0) ** 2 + max(0.0, rate - 11.0) + max(0.0, 2.0 - rate))


def _ntext(words):
    return "".join(norm(w) for w in words)


def assign_lines(syl, bursts, line_text=None, burst_text=None, r0=4.5, skip=1.0, lead_skip=0.5, multi=0.1, share=0.7, w_rate=1.0, w_text=3.0):
    """Monotonic assignment of lyric lines to vocal bursts (dynamic programming).
    syl: syllables per line; bursts: [(a, b)]; line_text: normalised text per line; burst_text: normalised
    whisper text per burst (whisper run on each burst alone, so its timing drift does not matter).
    A line covers 1-4 consecutive bursts, or several lines share one burst; bursts may be skipped (ad-libs); the
    first / last bursts of the section are free. Cost: text mismatch + log syllable-rate deviation from r0 syl/s.
    Returns [(start, end, first_burst, last_burst)] per line (song time)."""
    m, n = len(syl), len(bursts)
    d = [b - a for a, b in bursts]
    INF = 1e9
    D = np.full((m + 1, n + 1), INF)
    D[0, :] = [lead_skip * q for q in range(n + 1)]
    bp = {}

    def tc(lt, bt):
        if line_text is None or burst_text is None or not bt:
            return 0.5 * w_text * 0.5
        return w_text * (1.0 - difflib.SequenceMatcher(None, lt, bt).ratio())

    for j in range(1, n + 1):
        for i in range(0, m + 1):
            if D[i, j - 1] + skip < D[i, j]:
                D[i, j], bp[(i, j)] = D[i, j - 1] + skip, ("skip", i, j - 1)
        for i in range(1, m + 1):
            for j0 in range(max(1, j - 3), j + 1):  # line i covers bursts j0..j
                bt = "".join(burst_text[j0 - 1:j]) if burst_text else ""
                c = (D[i - 1, j0 - 1] + w_rate * _rate_cost(syl[i - 1], sum(d[j0 - 1:j])) + multi * (j - j0)
                     + tc(line_text[i - 1] if line_text else "", bt))
                if c < D[i, j]:
                    D[i, j], bp[(i, j)] = c, ("cover", i - 1, j0 - 1, j0)
            for i0 in range(max(1, i - 3), i):  # lines i0..i share burst j
                tot = sum(syl[i0 - 1:i])
                lt = "".join(line_text[i0 - 1:i]) if line_text else ""
                c = (D[i0 - 1, j - 1] + w_rate * _rate_cost(tot, d[j - 1]) + share * (i - i0)
                     + tc(lt, burst_text[j - 1] if burst_text else ""))
                if c < D[i, j]:
                    D[i, j], bp[(i, j)] = c, ("share", i0 - 1, j - 1, i0)
    j = int(np.argmin([D[m, q] + 0.4 * (n - q) for q in range(n + 1)]))
    i, spans = m, [None] * m
    while i > 0:
        k = bp[(i, j)]
        if k[0] == "skip":
            j = k[2]
        elif k[0] == "cover":
            spans[i - 1] = (bursts[k[3] - 1][0], bursts[j - 1][1], k[3] - 1, j - 1)
            i, j = k[1], k[2]
        else:
            i0, jb = k[3], j
            a0, b0 = bursts[jb - 1]
            tot = sum(syl[i0 - 1:i])
            acc = 0
            for q in range(i0, i + 1):
                spans[q - 1] = (a0 + (b0 - a0) * acc / tot, a0 + (b0 - a0) * (acc + syl[q - 1]) / tot, jb - 1, jb - 1)
                acc += syl[q - 1]
            i, j = k[1], k[2]
    return spans


def asr_bursts(x, bursts, t0, outdir, prompt="", model=WHISPER_MODEL, pad=0.15, workers=4):
    """whisper.cpp on each vocal burst alone (stem samples x start at song time t0). Returns the text per burst.
    Cached per (stem hash is implied by the clip content) in <outdir>/work/burst-*.txt."""
    import concurrent.futures as cf
    import soundfile as sf
    d = os.path.join(outdir, "work", "bursts")
    os.makedirs(d, exist_ok=True)

    def one(k):
        a, b = bursts[k]
        i0, i1 = max(0, int((a - pad - t0) * SR)), min(len(x), int((b + pad - t0) * SR))
        seg = x[i0:i1]
        key = hashlib.sha1(seg.tobytes() + f"{os.path.basename(model)}|{prompt}".encode()).hexdigest()[:14]
        txt = os.path.join(d, key + ".txt")
        if not os.path.exists(txt):
            wav = os.path.join(d, key + ".wav")
            sf.write(wav, np.concatenate([np.zeros(SR // 2, np.float32), seg, np.zeros(SR // 2, np.float32)]), SR)
            cmd = [WHISPER_CLI, "-m", model, "-l", "en", "-f", wav, "-mc", "0", "-np", "-nt", "-otxt", "-of", os.path.join(d, key)]
            if prompt:
                cmd += ["--prompt", prompt]
            subprocess.run(cmd, check=True, capture_output=True)
            os.remove(wav)
        t = open(txt, encoding="utf-8").read().strip()
        return "" if re.fullmatch(r"[\[\(\*].*[\]\)\*]", t) else re.sub(r"[\[\(\*][^\]\)\*]*[\]\)\*]", "", t)

    with cf.ThreadPoolExecutor(workers) as ex:
        return list(ex.map(one, range(len(bursts))))


def _snap_split(spans, peaks, lyric_syl, tol=0.12):
    """Lines that share a burst were split by syllable count: move that boundary to the nearest onset peak."""
    tp = [p[0] for p in peaks]
    out = [list(s) for s in spans]
    for k in range(len(out) - 1):
        a, b = out[k], out[k + 1]
        if abs(a[1] - b[0]) < 1e-6 and a[3] == b[2]:
            near = [t for t in tp if abs(t - a[1]) <= tol and a[0] + 0.15 < t < b[1] - 0.15]
            if near:
                t = min(near, key=lambda t: abs(t - a[1]))
                a[1] = b[0] = round(t, 3)
    return out


def place_words(words, a, b, bursts, peaks=None):
    """Words of one line inside [a, b]: spread over the vocal-active time by syllables, first syllables snapped to
    the stem's onset peaks. Returns [(text, start, end)]."""
    act = [(x, y) for x, y in bursts if y > a and x < b]
    wsyl = [syllables(w) for w in words]
    prior_t = _spread(wsyl, a, b, act)
    starts = [p[0] for p in prior_t]
    if peaks:
        pk = [p for p in peaks if a - 0.05 <= p[0] <= b + 0.05]
        sprior, first, owner = [], [], []
        for k, (w, (ws, we)) in enumerate(zip(words, prior_t)):
            for q in range(wsyl[k]):
                sprior.append(ws + (we - ws) * q / wsyl[k]); first.append(k == 0 and q == 0); owner.append((k, q))
        got = anchor_syllables(sprior, first, pk, bursts, sigma=0.2)
        for (k, q), g in zip(owner, got):
            if q == 0 and g is not None:
                starts[k] = g
    starts[0] = a
    for k in range(1, len(starts)):
        starts[k] = max(starts[k], starts[k - 1] + 0.03)
    out = []
    for k, w in enumerate(words):
        e = starts[k + 1] if k + 1 < len(starts) else b
        out.append((w, round(starts[k], 3), round(max(e, starts[k] + 0.05), 3)))
    return out


def set_line(L, a, b, bursts, peaks=None):
    """Hand correction of one line: put it at [a, b], re-place its words, mark it manual (survives re-runs)."""
    ws = [{"text": w, "start": s, "end": e, "source": "manual", "locked": True}
          for w, s, e in place_words(L["words"] if "words" in L and isinstance(L["words"][0], str)
                                     else [w["text"] for w in L["words"]], a, b, bursts, peaks)]
    return dict(L, start=ws[0]["start"], end=ws[-1]["end"], source="manual", locked=True, words=ws)


def time_words(lyric_lines, tokens, bursts, t0=0.0, min_sim=0.5, peaks=None, lines=None, burst_texts=None):
    """Timing for lyric lines. Whisper (tokens) supplies which lines the section contains (unless `lines` = (first,
    last) list indices is given) and a rough prior; the vocal bursts and onset peaks of the stem supply the times.
    Returns [{index, text, start, end, source, locked, words:[{text,start,end,source,locked}]}] (song time)."""
    flat = [(li, wi, w) for li, L in enumerate(lyric_lines) for wi, w in enumerate(L["words"])]
    toks = [(t, a + t0, b + t0) for t, a, b in tokens]
    pairs = match_tokens(toks, [w for _, _, w in flat], min_sim)
    tok_of = {}  # lyric word flat index -> whisper start time
    for j, ti in pairs.items():
        tok_of[j] = toks[ti][1]
    if lines is None:
        hit = sorted({flat[j][0] for j in pairs})
        if not hit:
            return []
        lines = (hit[0], hit[-1])
    idx = list(range(lines[0], lines[1] + 1))
    syl = [sum(syllables(w) for w in lyric_lines[i]["words"]) for i in idx]
    inside = [(k, (a, b)) for k, (a, b) in enumerate(bursts) if b > t0]
    bt = [_ntext(burst_texts[k].split()) for k, _ in inside] if burst_texts else None
    lt = [_ntext(lyric_lines[i]["words"]) for i in idx]
    inside = [ab for _, ab in inside]
    spans = assign_lines(syl, inside, lt, bt)
    if any(s is None for s in spans):
        return []
    spans = _snap_split(spans, peaks or [], syl) if peaks else [list(s) for s in spans]
    out = []
    for i, sp in zip(idx, spans):
        L = lyric_lines[i]
        a, b = sp[0], sp[1]
        placed = place_words(L["words"], a, b, inside, peaks)
        flat_ids = [k for k, f in enumerate(flat) if f[0] == i]
        ws = []
        for k, (w, st, en) in enumerate(placed):
            heard = flat_ids[k] in tok_of and abs(tok_of[flat_ids[k]] - st) <= 0.6
            ws.append({"text": w, "start": st, "end": en, "source": "whisper" if heard else "interpolated", "locked": False})
        out.append({"index": L["index"], "text": L["text"], "start": ws[0]["start"], "end": ws[-1]["end"],
                    "source": "derived", "locked": False, "words": ws})
    return out


def merge_timing(new_lines, old_lines):
    """Re-run merge: manual / locked entries of the existing correction file win; everything else is refreshed."""
    old = {L["index"]: L for L in (old_lines or [])}
    out, seen = [], set()
    for L in new_lines:
        o = old.get(L["index"])
        seen.add(L["index"])
        if o is None or o.get("text") != L["text"]:
            out.append(L)
            continue
        if o.get("locked") or o.get("source") == "manual":
            out.append(o)
            continue
        ows = o.get("words", [])
        for k, w in enumerate(L["words"]):
            if k < len(ows) and ows[k]["text"] == w["text"] and (ows[k].get("locked") or ows[k].get("source") == "manual"):
                L["words"][k] = ows[k]
        L["start"], L["end"] = L["words"][0]["start"], L["words"][-1]["end"]
        out.append(L)
    for idx, o in old.items():  # manual material outside this run's lines is never dropped
        if idx not in seen and (o.get("locked") or o.get("source") == "manual"
                                or any(w.get("locked") or w.get("source") == "manual" for w in o.get("words", []))):
            out.append(o)
    return sorted(out, key=lambda L: L["index"])


# --------------------------------------------------------------------------- subtitles and lyrics files


def _lrc_t(t, d=2):
    t = max(0.0, t)
    return f"{int(t // 60):02d}:{t % 60:0{3 + d}.{d}f}"


def to_lrc(lines, shift=0.0):
    out = []
    for L in lines:
        words = "".join(f"<{_lrc_t(w['start'] - shift)}>{w['text']} " for w in L["words"]).strip()
        out.append(f"[{_lrc_t(L['start'] - shift)}]{words}")
    return "\n".join(out) + "\n"


def _srt_t(t):
    t = max(0.0, t)
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def to_srt(lines, shift=0.0):
    out = []
    for i, L in enumerate(lines, 1):
        out.append(f"{i}\n{_srt_t(L['start'] - shift)} --> {_srt_t(L['end'] - shift)}\n{L['text']}\n")
    return "\n".join(out)


def load_timing(folder_or_file):
    """Corrected lyric timing (lines) for downstream tools: reads lyrics-timing.json, never re-transcribes."""
    p = folder_or_file if folder_or_file.endswith(".json") else os.path.join(folder_or_file, "lyrics-timing.json")
    return json.load(open(p))
