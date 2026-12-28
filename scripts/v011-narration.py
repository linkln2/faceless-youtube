#!/usr/bin/env python3
"""Kokoro explainer lines for v011 (channel narrator: af_bella 1.0, same processing as v009). Run with ~/.venvs/hf-kokoro/bin/python.
Writes videos/v011-club-girls-vs-housewife/audio/vo_L{n}.wav (48 kHz mono) and audio/lines.json."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "videos", "v011-club-girls-vs-housewife", "audio")
VOICE, SPEED = os.environ.get("VOICE", "af_bella"), float(os.environ.get("SPEED", "1.0"))
LINES = [  # explainer narration: hook + club girls, the switch, housewife, comparison CTA
    ("Club girls versus a housewife. Who really has the better moves?",
     "Club girls versus a housewife. Who really has the better moves?"),
    ("The club girls: perfectly synced, robotic, every beat on point.",
     "The club girls: perfectly synced, robotic, every beat on point."),
    ("And the housewife? No neon, no choreography. Just her living room and pure good vibes.",
     "And the housewife? No neon, no choreography. Just her living room, and pure good vibes."),
    ("She's not performing for anyone. Just dancing like nobody's watching... and that smile? Unbeatable.",
     "She's not performing for anyone. Just dancing like nobody's watching... and that smile? Unbeatable."),
    ("So who wins? Club girls, or the housewife? Tell us in the comments!",
     "So who wins? Club girls, or the housewife? Tell us in the comments!"),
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
    tmp = os.path.join(OUT, f"_N{i}.wav"); sf.write(tmp, a, sr)
    dst = os.path.join(OUT, f"vo_N{i}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ar", "48000", "-c:a", "pcm_s24le", dst], check=True)
    os.remove(tmp)
    info.append({"line": i, "text": text, "duration": round(len(a) / sr, 3)})
    print(i, round(len(a) / sr, 2), "s")
json.dump({"voice": VOICE, "speed": SPEED, "lines": info}, open(os.path.join(OUT, "vo-lines.json"), "w"), indent=1)
print("total speech", round(sum(x["duration"] for x in info), 2))
