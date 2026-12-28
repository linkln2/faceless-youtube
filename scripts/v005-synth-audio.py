#!/usr/bin/env python3
"""Original score + sound design for v005, synthesized locally with numpy (no samples,
no external services, no licences needed). Both stems start at timeline 0.

Outputs (48 kHz stereo 24-bit):
  shared/music/v005-blackout-score_12m.wav   dark ambient score, follows the story arc
  shared/sfx/v005-blackout-sfx_12m.wav       power-downs, relays, pops, ticks, hits, wind

Cue times come from audio/narration_lines.json and the graphics slot times on the
FilmCraft timeline (passed as an `inspect sequence` JSON file).
Usage: python3 scripts/v005-synth-audio.py <sequence.json>
"""
import json, os, sys, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "videos", "v005-november-17-blackout")
SR = 48000
TPS = 254016000000
rng = np.random.default_rng(1117)


def hz(note):  # MIDI -> Hz
    return 440.0 * 2 ** ((note - 69) / 12)


def smooth_env(points, n):
    """points: list of (time_s, value); linear interpolation to n samples."""
    t = np.arange(n) / SR
    ts, vs = zip(*points)
    return np.interp(t, ts, vs)


def pad_voice(freq, dur, bright=6, detune=0.35):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros((len(t), 2))
    for ch, d in enumerate((-detune, detune)):
        f = freq + d
        sig = np.zeros(len(t))
        for h in range(1, bright + 1):
            sig += np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)) / (h ** 1.6)
        out[:, ch] = sig
    return out


def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def fade(sig, a, r):
    n = len(sig)
    env = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: env[:na] = np.linspace(0, 1, na) ** 2
    if nr: env[n - nr:] *= np.linspace(1, 0, nr) ** 2
    return sig * env[:, None]


def noise(dur, color=0.0):
    n = int(dur * SR)
    w = rng.standard_normal((n, 2))
    if color:  # crude brown-ish noise
        w = np.cumsum(w, axis=0)
        w -= np.linspace(w[0], w[-1], n)
        w /= np.max(np.abs(w)) + 1e-9
    return w


# ---------- SFX primitives (short, so the python-loop filters are fine) ----------
def power_down(d=3.0):
    t = np.arange(int(d * SR)) / SR
    f = 110 * np.exp(-t * 1.1) + 22
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sign(np.sin(3 * ph)) * 0.3) * np.exp(-t * 0.9)
    thump = np.sin(2 * np.pi * 48 * t) * np.exp(-t * 6)
    s = (hum * 0.6 + thump * 0.9)
    s = np.stack([s, s], 1)
    s[: int(0.12 * SR)] += noise(0.12) * np.linspace(0.5, 0, int(0.12 * SR))[:, None]
    return fade(s, 0.003, 0.4)


def relay(d=0.45, pitch=60):
    t = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * pitch * t) * np.exp(-t * 18) + 0.5 * np.sin(2 * np.pi * pitch * 2.7 * t) * np.exp(-t * 40)
    click = np.zeros_like(t); click[: int(0.004 * SR)] = rng.standard_normal(int(0.004 * SR)) * 0.8
    s = s + click
    return np.stack([s, s * 0.9], 1)


def zap(d=0.5):
    t = np.arange(int(d * SR)) / SR
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.3 * np.exp(-t * 9)
    crack = rng.standard_normal(len(t)) * np.exp(-t * 30) * 0.6
    s = buzz + crack + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12)
    return np.stack([s, s], 1)


def pop(d=0.12, f=900):
    t = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * (f + 600 * np.exp(-t * 60)) * t) * np.exp(-t * 45)
    return np.stack([s, s], 1) * 0.6


def tick(d=0.05):
    t = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160) + rng.standard_normal(len(t)) * np.exp(-t * 300) * 0.3
    return np.stack([s, s], 1) * 0.5


def hit(d=2.5, f=42):
    t = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.3 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 3)
    s += rng.standard_normal(len(t)) * np.exp(-t * 25) * 0.25
    return np.stack([s, s], 1)


def whoosh(d=1.6, rev=False):
    n = int(d * SR)
    w = noise(d, color=1.0)
    env = np.sin(np.linspace(0, np.pi, n)) ** 3
    if rev:
        env = np.linspace(0, 1, n) ** 3
    return w * env[:, None] * 0.6


def wind(d):
    w = noise(d, color=1.0)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * np.arange(len(w)) / SR + 1.3)
    return fade(w * lfo[:, None] * 0.5, 3, 3)


def main():
    seq = json.load(open(sys.argv[1]))
    nl = json.load(open(os.path.join(VID, "audio", "narration_lines.json")))
    vo_end = nl["duration"]
    total = vo_end + 8.5
    N = int(total * SR)
    gfx = {c["name"][4:9]: c["start"] / TPS for t in seq["video"] for c in t["items"] if c["name"].startswith("GFX")}
    ch = {c["id"]: (0.0 if c["id"] == "01" else c["start"] - 0.5) for c in nl["chapters"]}
    clips = {}
    for t in seq["video"]:
        for c in t["items"]:
            clips.setdefault(" ".join(c["name"].split()[:3]), c["start"] / TPS)
    def at(prefix):
        return next(v for k, v in clips.items() if k.startswith(prefix))
    man, city = at("VID 02.03 man"), at("VID 02.03 city")
    blackout = city + 1.4  # the district in the citywide clip goes dark (measured from frame luminance)

    # ---------------- SCORE ----------------
    music = np.zeros((N, 2))
    # chord plan (MIDI roots + intervals), each held ~16 s with long crossfades
    Dm, Bb, F, C, Gm, A = [50, 57, 62, 65], [46, 53, 58, 62], [41, 48, 53, 57], [48, 55, 60, 64], [43, 50, 55, 58], [45, 52, 57, 61]
    sections = [  # (start, end, chords, brightness, level)
        (0, blackout, [Dm, Bb, F, C], 5, 0.8),
        (blackout + 2.0, ch["06"], [Dm, Bb, Gm, A], 4, 0.75),
        (ch["06"], ch["10"], [Dm, Gm, Bb, A], 3, 0.85),
        (ch["10"], ch["12"], [Dm, F, C, Bb], 5, 0.65),
        (ch["12"], total, [F, C, Dm, Bb, F], 7, 0.8),
    ]
    for s0, s1, chords, bright, lvl in sections:
        seg = 16.0
        t = s0; k = 0
        while t < s1 - 1:
            dur = min(seg + 4, s1 - t + 2)
            for note in chords[k % len(chords)]:
                v = pad_voice(hz(note), dur, bright=bright) * (0.9 if note < 48 else 0.45)
                place(music, fade(v, 3.5, 4.0), t, lvl * 0.06)
            t += seg; k += 1
    # sub drone under the whole film, dips at the blackout
    tt = np.arange(N) / SR
    sub = np.sin(2 * np.pi * hz(38) * tt) * 0.5 + np.sin(2 * np.pi * hz(38) * 2.003 * tt) * 0.2
    sub_env = smooth_env([(0, 0), (6, 0.5), (blackout - 4, 0.9), (blackout, 1.0), (blackout + 0.05, 0.0),
                          (blackout + 3, 0.0), (blackout + 9, 0.7), (ch["10"], 0.7), (ch["10"] + 4, 0.35),
                          (ch["12"], 0.35), (total - 6, 0.3), (total, 0)], N)
    music += np.stack([sub * sub_env, sub * sub_env], 1) * 0.10
    # heartbeat pulse during the first hour and the 24-hour mark (tension)
    beat = hit(0.6, 52) * 0.5
    for s0, s1 in ((ch["04"], ch["05"]), (ch["08"], ch["09"])):
        t = s0 + 1
        while t < s1 - 1:
            place(music, beat, t, 0.35); place(music, beat, t + 0.32, 0.18); t += 1.25
    # opening mystery: sparse high plucks (D minor pentatonic)
    def pluck(f, d=2.2, bright=4):
        t = np.arange(int(d * SR)) / SR
        x = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.8 for h in range(1, bright + 1)) * np.exp(-t * 2.6)
        return np.stack([x * 0.9, x], 1)
    penta = [74, 77, 79, 81, 84, 86]
    t = 3.0
    while t < man - 2:
        place(music, pluck(hz(penta[int(rng.integers(0, len(penta)))])), t, 0.05); t += float(rng.uniform(2.6, 4.2))
    # social disruption (payments & food): restrained low percussion, 84 bpm
    def tom(f=70, d=0.5):
        t = np.arange(int(d * SR)) / SR
        x = np.sin(2 * np.pi * (f + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 7)
        return np.stack([x, x], 1)
    b = 60 / 84
    t = ch["06"] + 1.0
    while t < ch["07"] - 1.5:
        place(music, tom(62), t, 0.22); place(music, tom(75, 0.3), t + 1.5 * b, 0.12); place(music, tom(55), t + 2 * b, 0.16)
        t += 4 * b
    # hospital & aviation, 24 hours: minimal, emotional piano-like line
    line = [62, 65, 69, 67, 65, 64, 62, 60]
    for s0, s1 in ((at("VID 04.05"), at("GFX 05.01")), (at("GFX 05.01") + 6, ch["06"]), (ch["08"] + 2.5, ch["09"])):
        t, i = s0, 0
        while t < s1 - 2:
            place(music, pluck(hz(line[i % len(line)]), 3.0, 6), t, 0.045); t += 2.4; i += 1
    # preparedness ending: hopeful arpeggio (F major)
    arp = [65, 69, 72, 77, 72, 69]
    t, i = ch["12"] + 2, 0
    while t < total - 5:
        place(music, pluck(hz(arp[i % len(arp)]), 1.8, 5), t, 0.05); t += 0.45; i += 1
    # pre-blackout riser and the silence drop
    rise = whoosh(5.0, rev=True)
    place(music, rise, blackout - 5.0, 0.35)
    gate = smooth_env([(0, 1), (blackout - 0.02, 1), (blackout, 0.08), (blackout + 2.5, 0.08), (blackout + 7, 1), (total, 1)], N)
    music *= gate[:, None]
    music = fade(music, 2.0, 6.0)
    # dialogue-first: duck the score ~6 dB while the narrator speaks (80 ms attack, 600 ms release)
    import soundfile as sf
    vo, vsr = sf.read(os.path.join(VID, "audio", "voiceover-processed-pause.wav"), dtype="float32")
    hop = vsr // 100
    frames = vo[: len(vo) // hop * hop].reshape(-1, hop)
    rms = np.sqrt(np.convolve((frames ** 2).mean(axis=1), np.ones(5) / 5, mode="same"))  # 10 ms hops, 50 ms smoothing
    act = (rms > 10 ** (-38 / 20)).astype(float)
    env = np.zeros_like(act); g = 0.0
    for i, a_ in enumerate(act):
        g += (a_ - g) * (0.12 if a_ > g else 0.017)
        env[i] = g
    duck = 1.0 - 0.5 * env  # -6 dB at full activity
    duck_full = np.interp(np.arange(N) / SR, np.arange(len(duck)) / 100.0, duck, right=1.0)
    music *= duck_full[:, None]

    # ---------------- SFX ----------------
    sfx = np.zeros((N, 2))
    # city ambience in the normal world: low traffic rumble, car passes, a distant horn; cut at the blackout
    amb = noise(blackout + 0.5, color=1.0) * 0.5
    amb = fade(amb, 2.0, 0.05)
    place(sfx, amb, 0.0, 0.10)
    t = 1.5
    while t < blackout - 2:
        place(sfx, whoosh(float(rng.uniform(1.2, 2.2))), t, 0.06); t += float(rng.uniform(3, 6))
    def horn(d=0.5, f=330):
        tt = np.arange(int(d * SR)) / SR
        x = (np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.3) * np.minimum(1, tt * 30) * np.minimum(1, (d - tt) * 20)
        return np.stack([x, x * 0.7], 1)
    for t in (9.0, 31.5, man - 4.0):
        place(sfx, horn(), t, 0.03)
    # the blackout: a first power-down as Manhattan dims, relays block by block, the full drop on the citywide cut
    place(sfx, power_down(2.4), man + 1.0, 0.45)
    for i, dt in enumerate([1.3, 1.9, 2.4, 2.9]):
        place(sfx, relay(pitch=52 + i * 4), man + dt, 0.45)
    for i, dt in enumerate([1.1, 1.25, 1.4]):
        place(sfx, relay(pitch=48 + i * 5), city + dt, 0.6)
    place(sfx, power_down(), blackout, 0.95)
    # soft power-down on the 9:07 map when New York's dots go out
    place(sfx, relay(pitch=45), gfx["02.01"] + 3.6, 0.35)
    # distant sirens (first ten minutes, first hour)
    def siren(d=6.0, f0=640, f1=960):
        tt = np.arange(int(d * SR)) / SR
        f = f0 + (f1 - f0) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.42 * tt))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2
        return np.stack([x * 0.6, x], 1)
    place(sfx, siren(7.0), at("IMG 03.06"), 0.035)
    place(sfx, siren(8.0, 700, 1000), at("IMG 04.04 office") + 2.0, 0.03)
    place(sfx, siren(6.0), at("IMG 04.04 s23"), 0.035)
    # flashlight clicks
    for t in (at("IMG 03.03") + 0.6, at("IMG 03.06") + 0.4, at("IMG 03.06") + 1.1):
        place(sfx, tick(0.04), t, 0.6)
    # emergency generator starting (hospitals switch to generators)
    def generator(d=6.0):
        tt = np.arange(int(d * SR)) / SR
        crank = np.sin(2 * np.pi * 8 * tt) * (tt < 1.2)
        f = 28 + 22 * np.minimum(1, np.maximum(0, tt - 1.0) / 1.5)
        hum = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.3
        x = (rng.standard_normal(len(tt)) * 0.15 * (0.5 + 0.5 * np.abs(crank)) * (tt < 1.2) + hum * (tt > 1.0))
        x *= np.minimum(1, tt * 3) * np.minimum(1, (d - tt) / 1.5)
        return np.stack([x, x], 1)
    words = json.load(open(os.path.join(VID, "captions", "words.json")))
    def word(w, after=0.0):
        return next(x["start"] for x in words if x["start"] >= after and x["w"].strip(".,—").lower() == w)
    place(sfx, generator(7.0), word("generators", 200) - 0.6, 0.30)
    # crowd murmur in stations, the airport terminal and the relief centre
    def crowd(d):
        n = noise(d, color=1.0) * 0.5 + rng.standard_normal((int(d * SR), 2)) * 0.05
        syl = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 3.7 * np.arange(len(n)) / SR + rng.uniform(0, 6)))
        return fade(n * syl[:, None], 1.5, 1.5)
    for k in ("IMG 04.03", "IMG 05.06", "IMG 09.05"):
        place(sfx, crowd(5.5), at(k), 0.09)
    # distant aircraft through the aviation chapter
    jet = noise(at("IMG 05.06") - at("GFX 05.01"), color=1.0)
    place(sfx, fade(jet, 3, 3), at("GFX 05.01"), 0.08)
    # radio static and tune-in when the family switches on the radio
    st = rng.standard_normal((int(1.6 * SR), 2)) * np.linspace(0.7, 0.05, int(1.6 * SR))[:, None] * 0.4
    radio = word("radio", ch["07"])
    place(sfx, tick(0.05), radio - 0.3, 0.8); place(sfx, st, radio - 0.25, 0.25)
    # traffic slowing at dead intersections
    for t in (at("IMG 03.04 s06") + 0.5, at("IMG 03.04 s06") + 2.8):
        place(sfx, whoosh(2.4), t, 0.07)
    for dt in [2.6, 7.8, 8.6, 9.3, 10.0, 10.6]:  # grid cascade trips
        place(sfx, zap(), gfx["02.06"] + dt, 0.45)
    for dt in [0.7, 1.3, 1.9, 2.4]:  # chat bubbles
        place(sfx, pop(f=820 + dt * 80), gfx["03.02"] + dt, 0.35)
    for dt in [6.4, 8.7]:  # food timer numbers
        place(sfx, pop(0.2, 520), gfx["06.05"] + dt, 0.3)
    for dt in [4.6, 6.2, 8.3]:  # rumor words
        place(sfx, hit(1.2, 60), gfx["07.04"] + dt, 0.45)
    for slot, dur in (("08.01", 2.2), ("09.01", 1.6)):  # elapsed-time counters
        t = gfx[slot]
        while t < gfx[slot] + dur:
            place(sfx, tick(), t, 0.4); t += 0.09
        place(sfx, hit(1.5, 70), gfx[slot] + dur, 0.35)
    place(sfx, whoosh(2.0, rev=True), gfx["10.01"] - 1.8, 0.4)
    place(sfx, hit(3.0, 40), gfx["10.01"] + 0.1, 0.6)
    place(sfx, hit(1.2, 55), gfx["11.02"] + 11.7, 0.6)  # FICTION stamp
    place(sfx, hit(1.2, 55), gfx["11.06"] + 5.6, 0.6)   # RUMOR tag
    place(sfx, hit(1.0, 65), gfx["11.01"] + 0.1, 0.4)
    for c in "03 04 05 06 07 08 09 11 12".split():      # soft chapter transitions
        place(sfx, whoosh(1.4), ch[c] - 0.5, 0.18)
    place(sfx, wind(ch["08"] - ch["07"] + 4), ch["07"], 0.12)  # first night wind
    place(sfx, wind(ch["10"] - ch["09"]), ch["09"], 0.07)
    sfx = fade(sfx, 0.0, 3.0)

    def write(path, x, peak_db):
        x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
        tmp = path + ".f32.raw"
        x.astype("<f4").tofile(tmp)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp,
                        "-c:a", "pcm_s24le", path], check=True)
        os.remove(tmp)
        print("wrote", path)

    write(os.path.join(ROOT, "shared", "music", "v005-blackout-score_12m.wav"), music, -3.0)
    write(os.path.join(ROOT, "shared", "sfx", "v005-blackout-sfx_12m.wav"), sfx, -3.0)


if __name__ == "__main__":
    main()
