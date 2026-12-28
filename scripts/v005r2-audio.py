#!/usr/bin/env python3
"""Original score + SFX for revision 2, synthesized locally (numpy), cued from production/plan.json.
Writes revision-2-world-went-dark/audio/score.wav and sfx.wav (48 kHz stereo, start at 0).
Run with the hf-kokoro venv python (numpy + soundfile)."""
import importlib.util, json, os, subprocess
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "videos", "v005-november-17-blackout", "revision-2-world-went-dark")
spec = importlib.util.spec_from_file_location("sa", os.path.join(ROOT, "scripts", "v005-synth-audio.py"))
sa = importlib.util.module_from_spec(spec); spec.loader.exec_module(sa)
SR = sa.SR
hz, pad_voice, place, fade, noise, smooth_env = sa.hz, sa.pad_voice, sa.place, sa.fade, sa.noise, sa.smooth_env
power_down, relay, zap, pop, tick, hit, whoosh, wind = sa.power_down, sa.relay, sa.zap, sa.pop, sa.tick, sa.hit, sa.whoosh, sa.wind
rng = np.random.default_rng(1117)

plan = json.load(open(os.path.join(R, "production", "plan.json")))
nl = json.load(open(os.path.join(R, "audio", "narration_lines.json")))
shots = plan["shots"]
total = plan["duration"]
N = int(total * SR)


def at(cue, piece=None):
    for s in shots:
        if s["cue"] == cue and (piece is None or s["piece"].startswith(piece)):
            return s["start"]
    raise SystemExit(f"no shot {cue} {piece}")


ch = {c["id"]: max(0.0, c["start"] - 0.5) for c in nl["chapters"]}
city = at("L10", "v:city")
blackout = city + 1.6          # district goes dark (clip 2.6 s, in-point 1.0 s)
man = at("L10", "v:man")
alien = at("L32")
nuke = at("L46")
silo, launchers = at("L45", "v:silo"), at("L45", "v:milmiss")
quake, recede, wave, climb = at("L56", "g:r2quake"), at("L56", "g:r2recede"), at("L60"), at("L61")
rumor = at("L37")


def pluck(f, d=2.2, bright=4, decay=2.6):
    t = np.arange(int(d * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.8 for h in range(1, bright + 1)) * np.exp(-t * decay)
    return np.stack([x * 0.9, x], 1)


def tom(f=70, d=0.5):
    t = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * (f + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 7)
    return np.stack([x, x], 1)


def rumble(d, f=32, trem=0.0):
    t = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 0.3 * t)) * 0.6 + noise(d, color=1.0)[:, 0] * 0.6
    if trem:
        x *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * trem * t))
    return fade(np.stack([x, x * 0.95], 1), 0.6, 1.2)


def roar(d):  # rocket / wave roar: brown noise swell
    w = noise(d, color=1.0)
    env = np.sin(np.linspace(0, np.pi, len(w))) ** 1.5
    return w * env[:, None]


def braam(d=4.0, f=41):
    t = np.arange(int(d * SR)) / SR
    x = sum(np.sign(np.sin(2 * np.pi * f * h * 1.003 ** h * t)) / h ** 1.2 for h in (1, 2, 3)) * 0.25
    x *= np.minimum(1, t * 3) * np.exp(-np.maximum(0, t - 1.2) * 1.2)
    return np.stack([x, x], 1)


# ---------------- SCORE ----------------
music = np.zeros((N, 2))
Dm, Bb, F, C, Gm, A, Em = [50, 57, 62, 65], [46, 53, 58, 62], [41, 48, 53, 57], [48, 55, 60, 64], [43, 50, 55, 58], [45, 52, 57, 61], [40, 47, 52, 55]
SECT = [(0, blackout, [Dm, Bb, F, C], 5, 0.8), (blackout + 2.5, ch["04"], [Dm, Bb, Gm, A], 4, 0.75),
        (ch["04"], ch["05"], [Em, C, Em, Bb], 2, 0.9), (ch["05"], nuke, [Dm, Gm, Bb, A], 3, 0.95),
        (nuke + 6, ch["06"], [Dm, Bb, Dm, A], 3, 0.7), (ch["06"], ch["07"], [Gm, Dm, Bb, A], 3, 0.8),
        (ch["07"], ch["08"], [Dm, Bb, F, C], 5, 0.7), (ch["08"], total, [F, C, Dm, Bb, F], 7, 0.8)]
for s0, s1, chords, bright, lvl in SECT:
    t, k = s0, 0
    while t < s1 - 1:
        d = max(8.0, min(20, s1 - t + 2))
        for note in chords[k % len(chords)]:
            place(music, fade(pad_voice(hz(note), d, bright=bright) * (0.9 if note < 48 else 0.45), 3.0, 4.0), t, lvl * 0.06)
        t += 16; k += 1
tt = np.arange(N) / SR
sub = np.sin(2 * np.pi * hz(38) * tt) * 0.5 + np.sin(2 * np.pi * hz(38) * 2.003 * tt) * 0.2
sub_env = smooth_env([(0, 0), (6, 0.5), (blackout - 4, 0.9), (blackout, 1), (blackout + 0.05, 0), (blackout + 3, 0), (blackout + 9, 0.7),
                      (nuke, 0.9), (nuke + 0.05, 0), (nuke + 4, 0), (nuke + 10, 0.6), (ch["08"], 0.4), (total - 6, 0.3), (total, 0)], N)
music += np.stack([sub * sub_env] * 2, 1) * 0.10
# mystery plucks (01), heartbeat (03), eerie shimmer (04), war drums (05), emotional line (07), hopeful arp (08)
t = 3.0
while t < man - 2:
    place(music, pluck(hz([74, 77, 79, 81, 84, 86][int(rng.integers(0, 6))])), t, 0.05); t += float(rng.uniform(2.6, 4.2))
b = hit(0.6, 52) * 0.5
t = ch["03"] + 1
while t < ch["04"] - 1:
    place(music, b, t, 0.3); place(music, b, t + 0.32, 0.15); t += 1.25
t = ch["04"] + 1
while t < ch["05"] - 2:
    place(music, pluck(hz([88, 91, 95, 98][int(rng.integers(0, 4))]), 4.0, 2, 0.8), t, 0.03); t += float(rng.uniform(1.5, 3.0))
bt = 60 / 92
t = ch["05"] + 1
while t < nuke - 1:
    place(music, tom(60), t, 0.26); place(music, tom(74, 0.3), t + 1.5 * bt, 0.14); place(music, tom(52), t + 2 * bt, 0.2); t += 4 * bt
line = [62, 65, 69, 67, 65, 64, 62, 60]
t, i = ch["07"] + 2, 0
while t < ch["08"] - 2:
    place(music, pluck(hz(line[i % 8]), 3.0, 6), t, 0.045); t += 2.4; i += 1
t, i = ch["08"] + 20, 0
while t < total - 5:
    place(music, pluck(hz([65, 69, 72, 77, 72, 69][i % 6]), 1.8, 5), t, 0.045); t += 0.45; i += 1
place(music, whoosh(5.0, rev=True), blackout - 5.0, 0.35)
gate = smooth_env([(0, 1), (blackout - 0.02, 1), (blackout, 0.08), (blackout + 2.5, 0.08), (blackout + 7, 1),
                   (alien - 1.5, 1), (alien - 0.3, 0.15), (alien + 0.4, 1),
                   (nuke - 0.02, 1), (nuke, 0.05), (nuke + 4.5, 0.05), (nuke + 10, 1), (total, 1)], N)
music *= gate[:, None]
music = fade(music, 2.0, 6.0)
vo, vsr = sf.read(os.path.join(R, "audio", "voiceover-processed.wav"), dtype="float32")
hop = vsr // 100
fr = vo[: len(vo) // hop * hop].reshape(-1, hop)
rms = np.sqrt(np.convolve((fr ** 2).mean(axis=1), np.ones(5) / 5, mode="same"))
act = (rms > 10 ** (-38 / 20)).astype(float)
env, g = np.zeros_like(act), 0.0
for i_, a_ in enumerate(act):
    g += (a_ - g) * (0.12 if a_ > g else 0.017); env[i_] = g
music *= np.interp(np.arange(N) / SR, np.arange(len(env)) / 100.0, 1.0 - 0.5 * env, right=1.0)[:, None]

# ---------------- SFX ----------------
sfx = np.zeros((N, 2))
amb = fade(noise(man + 1.0, color=1.0) * 0.5, 2.0, 0.05); place(sfx, amb, 0.0, 0.08)
place(sfx, power_down(2.4), man + 1.0, 0.45)
for i_, dt in enumerate([1.3, 1.9, 2.4, 2.9]):
    place(sfx, relay(pitch=52 + i_ * 4), man + dt, 0.45)
for i_, dt in enumerate([1.3, 1.45, 1.6]):
    place(sfx, relay(pitch=48 + i_ * 5), city + dt, 0.6)
place(sfx, power_down(), blackout, 0.95)
g11 = at("L11")
for dt in [2.6, 7.8, 8.6, 9.3, 10.0, 10.6]:
    place(sfx, zap(), g11 + dt, 0.4)
place(sfx, sa.tick(0.04), at("L18") + 0.5, 0.6)
place(sfx, braam(5.0), alien - 0.2, 0.75)
place(sfx, rumble(8.0, 28), alien, 0.25)
for dt in (1.6, 3.0, 4.4):
    place(sfx, hit(1.2, 60), rumor + dt, 0.45)
place(sfx, roar(5.0), silo + 0.5, 0.30); place(sfx, roar(5.0), launchers + 0.3, 0.30)
place(sfx, hit(4.0, 34), nuke + 0.2, 1.0); place(sfx, rumble(7.0, 26), nuke + 0.4, 0.6)
tt = np.arange(int(5 * SR)) / SR
ring = np.sin(2 * np.pi * 3800 * tt) * np.exp(-tt * 0.7) * 0.05
place(sfx, np.stack([ring, ring], 1), nuke + 1.0, 1.0)
place(sfx, rumble(5.5, 22, trem=7.0), quake, 0.7)
place(sfx, whoosh(4.0, rev=True), recede + 1.0, 0.25)
place(sfx, roar(8.0), wave, 0.75); place(sfx, rumble(8.0, 30), wave + 0.5, 0.4)
place(sfx, wind(max(6.0, climb - quake + 8)), quake, 0.08)
t72 = at("L62")
t = t72
while t < t72 + 1.4:
    place(sfx, tick(), t, 0.4); t += 0.09
place(sfx, hit(1.5, 70), t72 + 1.4, 0.35)
st = rng.standard_normal((int(1.6 * SR), 2)) * np.linspace(0.7, 0.05, int(1.6 * SR))[:, None] * 0.4
place(sfx, st, at("L33") + 0.6, 0.2)
for c in ("02", "03", "04", "05", "06", "07", "08"):
    place(sfx, whoosh(1.4), ch[c], 0.18)
sfx = fade(sfx, 0.0, 3.0)


def write(path, x, peak_db):
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    sf.write(path + ".tmp.wav", x.astype(np.float32), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path + ".tmp.wav", "-c:a", "pcm_s24le", path], check=True)
    os.remove(path + ".tmp.wav")


write(os.path.join(R, "audio", "score.wav"), music, -3.0)
write(os.path.join(R, "audio", "sfx.wav"), sfx, -3.0)
print("score + sfx", round(total, 1), "s; blackout", round(blackout, 2), "alien", alien, "nuke", nuke)
