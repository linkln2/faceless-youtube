#!/usr/bin/env python3
"""Generate the narration audio a spec asks for (Kokoro TTS, local; no network, no paid service).

  ~/.venvs/hf-kokoro/bin/python scripts/shortkit-narrate.py "<spec.json>" [--force] [--dry-run]

For every narration line with "text": speaks "spoken" (or the text) with the line's / spec's / house voice and
speed, trims the silence, and writes <video>/audio/vo_<nn>.wav (48 kHz) plus audio/narration.json, which records
what each file was generated from. A line is regenerated only when its words, voice or speed changed (or --force).
Files this command did not create are never overwritten. Captions always use "text", the approved wording.
"""
import argparse, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import house, narration, paths  # noqa: E402


def synth(kokoro, text, voice, speed, lang, lead_s, tail_s, dst):
    import numpy as np
    import soundfile as sf
    a, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    a = np.asarray(a, dtype=np.float32)
    nz = np.where(np.abs(a) > 0.01)[0]  # trim leading / trailing silence, keep a short lead and tail
    if len(nz):
        a = a[max(0, nz[0] - int(lead_s * sr)): nz[-1] + int(tail_s * sr)]
    tmp = dst + ".tmp.wav"
    sf.write(tmp, a, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ar", "48000", "-c:a", "pcm_s24le", dst], check=True)
    os.remove(tmp)
    return round(len(a) / sr, 3)


def narrate(spec_path, force=False, dry_run=False):
    spec_path = os.path.abspath(spec_path)
    spec = json.load(open(spec_path))
    base = os.path.dirname(spec_path)
    st = house.style(spec)
    cfg = st["narration"]
    folder = os.path.join(base, (spec["narration"].get("folder") if isinstance(spec.get("narration"), dict) else None)
                          or cfg["folder"])
    side = narration.read_sidecar(folder)
    out, kokoro = {"generated": [], "kept": [], "skipped": []}, None
    for ln in narration.lines(spec, base, st):
        name = os.path.basename(ln["file"])
        if not ln["has_text"]:
            out["skipped"].append({"line": ln["index"], "file": name, "why": "ready-made file, no text to speak"})
            continue
        ours = name in side["lines"]
        if ln["exists"] and not ours:
            out["skipped"].append({"line": ln["index"], "file": name, "why": "exists and was not generated here: kept"})
            continue
        if ln["exists"] and not force and side["lines"][name].get("sig") == ln["sig"]:
            out["kept"].append({"line": ln["index"], "file": name, "duration": side["lines"][name].get("duration")})
            continue
        if dry_run:
            out["generated"].append({"line": ln["index"], "file": name, "dry_run": True})
            continue
        if kokoro is None:
            from kokoro_onnx import Kokoro
            d = os.path.expanduser(cfg["model_dir"])
            kokoro = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
            os.makedirs(folder, exist_ok=True)
        dur = synth(kokoro, ln["spoken"], ln["voice"], ln["speed"], ln["lang"], cfg["lead_s"], cfg["tail_s"], ln["file"])
        side["lines"][name] = {"line": ln["index"], "text": ln["text"], "spoken": ln["spoken"], "voice": ln["voice"],
                               "speed": ln["speed"], "lang": ln["lang"], "sig": ln["sig"], "duration": dur}
        out["generated"].append({"line": ln["index"], "file": name, "duration": dur})
    if out["generated"] and not dry_run:
        with open(os.path.join(folder, narration.SIDECAR), "w") as fh:
            json.dump(side, fh, indent=1, ensure_ascii=False)
    out["folder"] = paths.rel(folder)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--force", action="store_true", help="regenerate every line this command created")
    ap.add_argument("--dry-run", action="store_true", help="say what would be generated, write nothing")
    a = ap.parse_args()
    print(json.dumps(narrate(a.spec, a.force, a.dry_run), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
