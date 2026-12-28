#!/usr/bin/env python3
"""v010 story cut: one voice track = storyteller lines (Kokoro af_bella) + the clips' own voices, each piece levelled to -16 LUFS.
Writes videos/v010-3-pets-to-not-gift/voiceover-final.wav (48 kHz mono 24-bit). Source clips are only read."""
import os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "videos", "v010-3-pets-to-not-gift")
TOTAL = 43.6
clip = lambda p: os.path.join(D, next(f for f in sorted(os.listdir(D)) if f.startswith(p) and f.endswith(".mp4")))
N = lambda i: os.path.join(D, "audio", f"story_N{i}.wav")
PIECES = [  # (file, source in, source out or None, timeline start)
    (clip("Woman_reacting_to_unusual_pets"), 0.0, 6.8, 0.0),     # cover voice: hook
    (N(1), 0, None, 7.05),
    (clip("Woman_reacting_to_pet_snake"), 2.31, 7.9, 11.6),      # from 'Number one' (skips its repeated intro)
    (N(2), 0, None, 17.45),
    (clip("Woman_holding_ostrich_on_leash"), 0.0, 7.2, 22.0),
    (N(3), 0, None, 29.45),
    (clip("Woman_crouching_beside_crocodile"), 0.0, 4.45, 32.2),  # '...a unique gift,'
    (clip("Woman_crouching_beside_crocodile"), 5.42, 7.75, 36.75),  # 'but where exactly...' (mumbled 'but shined' removed)
    (N(4), 0, None, 39.35),
]
TARGET = -16.0


def lufs(f, a, b):
    o = subprocess.run(["ffmpeg", "-nostats", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])


args, flt = [], ""
for i, (f, a, b, t) in enumerate(PIECES):
    g = TARGET - lufs(f, a, b)
    args += ["-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f]
    flt += f"[{i}:a]aformat=sample_rates=48000:channel_layouts=mono,volume={g:.2f}dB,afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse,adelay={round(t * 1000)}[p{i}];"
    print(os.path.basename(f)[:34], a, b, "->", t, f"gain {g:+.1f} dB")
flt += "".join(f"[p{i}]" for i in range(len(PIECES))) + f"amix=inputs={len(PIECES)}:normalize=0,alimiter=limit=0.89:level=false,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", flt, "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s24le",
                os.path.join(D, "voiceover-final.wav")], check=True)
print("voiceover-final.wav", TOTAL, "s")
