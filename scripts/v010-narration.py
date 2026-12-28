#!/usr/bin/env python3
"""Kokoro narration for v010 (same voice setup as v009) (one wav per line + line timings). Run with ~/.venvs/hf-kokoro/bin/python.
Writes videos/v010-3-pets-to-not-gift/audio/vo_L{n}.wav (48 kHz mono) and audio/lines.json."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v010-3-pets-to-not-gift", "audio")
VOICE, SPEED = os.environ.get("VOICE", "af_bella"), float(os.environ.get("SPEED", "1.05"))
LINES = [  # (approved script text, text spoken by TTS) - split at the comedic beats so pauses are placed in the edit
    ("Three pets you should NEVER give a Korean girl! And number three is absolutely crazy!",
     "Three pets you should never give a Korean girl! And number three is absolutely crazy!"),
    ("Number one: a white snake!", "Number one: a white snake!"),
    ("Cute? Maybe.", "Cute? Maybe."),
    ("But imagine opening a romantic gift and finding THAT inside!", "But imagine opening a romantic gift, and finding that inside!"),
    ("Number two: an ostrich! It's taller than her, won't go for a walk, and definitely won't fit in her apartment!",
     "Number two: an ostrich! It's taller than her, won't go for a walk, and definitely won't fit in her apartment!"),
    ("And number three: a crocodile!", "And number three: a crocodile!"),
    ("Nothing says romance quite like a present that could eat your other presents!",
     "Nothing says romance quite like a present that could eat your other presents!"),
    ("So, which one is the WORST gift?", "So, which one is the worst gift?"),
    ("Tell us in the comments!", "Tell us in the comments!"),
]
k = Kokoro(os.path.join(os.path.expanduser("~/.faceless-shorts/kokoro"), "kokoro-v1.0.onnx"),
           os.path.join(os.path.expanduser("~/.faceless-shorts/kokoro"), "voices-v1.0.bin"))
os.makedirs(OUT, exist_ok=True)
info = []
for i, (text, spoken) in enumerate(LINES, 1):
    a, sr = k.create(spoken, voice=VOICE, speed=SPEED, lang="en-us")
    a = np.asarray(a, dtype=np.float32)
    nz = np.where(np.abs(a) > 0.01)[0]  # trim leading/trailing silence, keep 40 ms
    a = a[max(0, nz[0] - int(.04 * sr)): nz[-1] + int(.08 * sr)]
    tmp = os.path.join(OUT, f"_L{i}.wav"); sf.write(tmp, a, sr)
    dst = os.path.join(OUT, f"vo_L{i}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ar", "48000", "-c:a", "pcm_s24le", dst], check=True)
    os.remove(tmp)
    info.append({"line": i, "text": text, "duration": round(len(a) / sr, 3)})
    print(i, round(len(a) / sr, 2), "s")
json.dump({"voice": VOICE, "speed": SPEED, "lines": info}, open(os.path.join(OUT, "lines.json"), "w"), indent=1)
print("total speech", round(sum(x["duration"] for x in info), 2))
