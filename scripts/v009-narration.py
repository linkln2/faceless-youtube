#!/usr/bin/env python3
"""Kokoro narration for v009 (one wav per line + line timings). Run with ~/.venvs/hf-kokoro/bin/python.
Writes videos/v009-japanese-girls-if-she-is-single/audio/vo_L{n}.wav (48 kHz mono) and audio/lines.json."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v009-japanese-girls-if-she-is-single", "audio")
VOICE, SPEED = os.environ.get("VOICE", "af_bella"), float(os.environ.get("SPEED", "1.05"))
LINES = [  # (approved script text, text spoken by TTS)
    ("Ever wondered if a Japanese girl is single? Here are three clues worth knowing!",
     "Ever wondered if a Japanese girl is single? Here are three clues worth knowing!"),
    ("First, don't mistake a friendly smile for flirting. In Japan, politeness doesn't automatically mean she's interested.",
     "First, don't mistake a friendly smile for flirting. In Japan, politeness doesn't automatically mean she's interested."),
    ("Second, notice whether she genuinely wants to know you better. Does she keep the conversation going?",
     "Second, notice whether she genuinely wants to know you better. Does she keep the conversation going?"),
    ("Third, does she suggest meeting up, just the two of you? That could be a sign she wants to get closer!",
     "Third, does she suggest meeting up, just the two of you? That could be a sign she wants to get closer!"),
    ("But here's the truth: none of these prove she's single.", "But here's the truth... none of these prove she's single."),
    ("The best way to know? Ask respectfully!", "The best way to know? Ask respectfully!"),
    ("Follow for more.", "Follow for more!"),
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
