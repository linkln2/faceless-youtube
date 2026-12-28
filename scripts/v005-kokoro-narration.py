#!/usr/bin/env python3
"""Local Kokoro narration for videos/v005-november-17-blackout.

Reads script.txt (approved wording), synthesizes each line separately so every
line has an exact start/end time, and writes:
  voiceover.wav            48 kHz mono 24-bit (via ffmpeg), the timing spine
  audio/narration_lines.json  per-line timing + chapter boundaries

Run with: ~/.venvs/hf-kokoro/bin/python scripts/v005-kokoro-narration.py [--voice af_heart] [--speed 0.92]
Only lines whose text changed need to be regenerated: cached per-line WAVs are
kept in audio/lines/ keyed by a hash of (voice, speed, tts text).
"""
import argparse, hashlib, json, os, re, subprocess
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.environ.get("V005_DIR") or os.path.join(ROOT, "videos", "v005-november-17-blackout")
KDIR = os.path.expanduser("~/.faceless-shorts/kokoro")

# Spoken-form substitutions. Captions keep the written script wording.
TTS_SUBS = [
    ("November 17, 2026", "November seventeenth, twenty twenty-six"),
    ("November 17", "November seventeenth"),
    ("9:07 PM", "nine oh-seven P M"),
    ("2:07", "two oh-seven"),
    ("11:07", "eleven oh-seven"),
    ("2:20 PM", "two twenty P M"),
    ("In 2003", "In two thousand three"),
    ("of 2003", "of two thousand three"),
    ("April 2025", "April twenty twenty-five"),
    ("In 1989", "In nineteen eighty-nine"),
    ("In 1962", "In nineteen sixty-two"),
    ("January 1700", "January seventeen hundred"),
    ("magnitude 9 ", "magnitude nine "),
    ("In 2015", "In twenty fifteen"),
    ("November 2023", "November twenty twenty-three"),
    ("Hydro-Québec", "Hydro Kebeck"),
    ("FEMA", "Feema"),
    ("U.S.", "you ess"),
    (" — ", ", "),
    ("—", ", "),
]

LINE_GAP = float(os.environ.get("LINE_GAP", "0.55"))     # pause between lines inside a chapter (s)
CHAPTER_GAP = float(os.environ.get("CHAPTER_GAP", "2.0"))   # pause before a new chapter (s)
LEAD_IN = float(os.environ.get("LEAD_IN", "0.6"))
TAIL = 1.5


def tts_text(s):
    for a, b in TTS_SUBS:
        s = s.replace(a, b)
    return s


def parse_script(path):
    chapters, cur = [], None
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"^\[(\d+)\s+—\s+(.+)\]$", line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2), "lines": []}
            chapters.append(cur)
        elif cur is not None:
            mb = re.match(r"^\(beat ([0-9.]+)\)$", line)
            cur["lines"].append({"beat": float(mb.group(1))} if mb else line)
    return chapters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=0.88)
    args = ap.parse_args()

    k = Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))
    chapters = parse_script(os.path.join(VID, "script.txt"))
    cache = os.path.join(VID, "audio", "lines")
    os.makedirs(cache, exist_ok=True)

    sr = 24000
    pieces = [np.zeros(int(LEAD_IN * sr), np.float32)]
    t = LEAD_IN
    out_lines, out_ch = [], []
    for ci, ch in enumerate(chapters):
        if ci > 0:
            pieces.append(np.zeros(int(CHAPTER_GAP * sr), np.float32)); t += CHAPTER_GAP
        ch_start = t
        for li, line in enumerate(ch["lines"]):
            if isinstance(line, dict):  # deliberate music beat: no narration
                pieces.append(np.zeros(int(line["beat"] * sr), np.float32)); t += line["beat"]
                continue
            if li > 0:
                pieces.append(np.zeros(int(LINE_GAP * sr), np.float32)); t += LINE_GAP
            spoken = tts_text(line)
            key = hashlib.sha1(f"{args.voice}|{args.speed}|{spoken}".encode()).hexdigest()[:16]
            fp = os.path.join(cache, f"{key}.wav")
            if os.path.exists(fp):
                audio, r = sf.read(fp, dtype="float32")
            else:
                audio, r = k.create(spoken, voice=args.voice, speed=args.speed, lang="en-us")
                sf.write(fp, audio, r)
            assert r == sr
            dur = len(audio) / sr
            out_lines.append({"chapter": ch["id"], "text": line, "start": round(t, 3), "end": round(t + dur, 3)})
            pieces.append(audio.astype(np.float32)); t += dur
        out_ch.append({"id": ch["id"], "title": ch["title"], "start": round(ch_start, 3), "end": round(t, 3)})
    pieces.append(np.zeros(int(TAIL * sr), np.float32)); t += TAIL

    full = np.concatenate(pieces)
    peak = float(np.max(np.abs(full)))
    full = full * (0.89 / peak)  # ~-1 dBFS peak; loudness set in the mix
    tmp = os.path.join(VID, "audio", "narration_24k.wav")
    sf.write(tmp, full, sr, subtype="FLOAT")
    out = os.path.join(VID, "voiceover.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ar", "48000", "-ac", "1",
                    "-c:a", "pcm_s24le", out], check=True)
    json.dump({"voice": args.voice, "speed": args.speed, "duration": round(t, 3),
               "chapters": out_ch, "lines": out_lines},
              open(os.path.join(VID, "audio", "narration_lines.json"), "w"), indent=1, ensure_ascii=False)
    print(f"duration {t/60:.2f} min, {len(out_lines)} lines -> {out}")


if __name__ == "__main__":
    main()
