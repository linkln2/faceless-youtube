#!/usr/bin/env python3
"""v019: speak every narration line of videos/v019-travel/script.txt with Kokoro af_heart (local, unprocessed).
Writes videos/v019-travel/audio/vo_NN.wav (48 kHz) + narration.json (section, text, spoken, duration).
Usage: ~/.venvs/hf-kokoro/bin/python scripts/v019-narrate.py [--force]"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', 'v019-travel')
SPOKEN = {'1893': 'eighteen ninety-three', 'Senso-ji': 'Sensoji'}   # number/hyphen readings only; wording unchanged
lines, sec = [], None
for raw in open(os.path.join(base, 'script.txt')):
    s = raw.strip()
    if s.startswith('# ---'): break
    if not s or s.startswith('# '): continue
    if s.startswith('## '): sec = s[3:]; continue
    lines.append({'section': sec, 'text': s})
outdir = os.path.join(base, 'audio'); os.makedirs(outdir, exist_ok=True)
side_p = os.path.join(outdir, 'v019-lines.json')
old = {l['file']: l for l in json.load(open(side_p))['lines']} if os.path.exists(side_p) else {}
from kokoro_onnx import Kokoro
d = os.path.expanduser('~/.cache/kokoro') if os.path.isdir(os.path.expanduser('~/.cache/kokoro')) else None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortkit import house
cfg = house.style({})['narration']
K = Kokoro(os.path.join(os.path.expanduser(cfg['model_dir']), 'kokoro-v1.0.onnx'), os.path.join(os.path.expanduser(cfg['model_dir']), 'voices-v1.0.bin'))
for i, l in enumerate(lines, 1):
    l['file'] = f'vo_{i:02d}.wav'
    sp = l['text']
    for k, v in SPOKEN.items(): sp = sp.replace(k, v)
    l['spoken'] = sp
    dst = os.path.join(outdir, l['file'])
    if os.path.exists(dst) and '--force' not in sys.argv and old.get(l['file'], {}).get('spoken') == sp:
        l['duration'] = old[l['file']]['duration']; continue
    a, sr = K.create(sp, voice='af_heart', speed=1.0, lang='en-us')
    a = np.asarray(a, dtype=np.float32); nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - int(0.05 * sr)): nz[-1] + int(0.25 * sr)]
    sf.write(dst + '.tmp.wav', a, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst + '.tmp.wav', '-ar', '48000', '-c:a', 'pcm_s24le', dst], check=True)
    os.remove(dst + '.tmp.wav'); l['duration'] = round(len(a) / sr, 3)
    print(l['file'], l['duration'], l['section'])
json.dump({'voice': 'af_heart', 'speed': 1.0, 'lines': lines}, open(side_p, 'w'), indent=1, ensure_ascii=False)
tot = sum(l['duration'] for l in lines); print('lines', len(lines), 'total speech s', round(tot, 1))
