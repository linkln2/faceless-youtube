#!/usr/bin/env python3
"""v019: natural clip sound that the spec cannot express (shortkit places video without source audio).
Places each chosen clip's own audio under its shot on a new audio track, levelled to about -30 LUFS
(~15 dB under narration), 0.4 s fades. Source files are only read. Run after shortkit-skeleton.py
and scripts/v019-finish.jsonl:  python3 scripts/v019-add-ambience.py
Chosen: scenes whose sound is the environment (surf, streets, crowds, harbour). Skipped: near-silent clips
(likely hiss) and steady tonal clips (likely generated music that would clash with the track)."""
import json, os, re, subprocess
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', 'v019-travel'); B = os.path.abspath(B)
P = os.path.join(B, 'v019-japan-korea-cruise.fcproj')
KEEP = {23, 24, 25, 45, 54, 46, 48, 49, 34, 58}
TARGET = -30.0
TPS = 254016000000
def fc(cmd, params):
    r = subprocess.run(['filmcraft-cli', '--compact', '--project', P, '--save', 'exec', cmd, json.dumps(params)], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'{cmd} failed: {r.stderr or r.stdout}')
    return json.loads(r.stdout) if r.stdout.strip() else None
def lufs(f, a, b):
    out = subprocess.run(['ffmpeg', '-nostats', '-ss', str(a), '-t', str(b - a), '-i', f, '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[0-9.]+) LUFS', out); return float(m[-1]) if m else None
sb = json.load(open(os.path.join(B, 'storyboard.json')))
rows = fc('project.items', {'recursive': True})['rows']
item = {r['name']: r['item'] for r in rows}
fc('sequence.addTracks', {'video': 0, 'audio': 1})
placed = []
for r in sb['shots']:
    if r['kind'] != 'video' or r['ref'] not in KEEP: continue
    if r['ref'] == 34 and r['src_in'] < 3: continue          # Tokyo Bay head of a Dotonbori clip: its sound is city crowd
    f = r['file']; it = item[f]
    a, b = r['src_in'], r['src_out']; dur = r['end'] - r['start']
    lv = lufs(os.path.join(B, f), a, b)
    gain = max(-24.0, min(6.0, TARGET - lv)) if lv is not None else -12.0
    res = fc('timeline.place', {'item': it, 'track': 'A4', 'time': round(r['start'] * TPS), 'insert': False, 'video': False,
                                'sourceIn': {'seconds': a}, 'duration': {'frame': int(round(dur * 30))}})
    c = res['clips'][0]
    fc('clip.audioGain', {'clips': [c], 'mode': 'set', 'db': round(gain, 1)})
    for edge, al in (('in', 'start'), ('out', 'end')):
        fc('sequence.applyAudioTransition', {'clip': c, 'effect': 'constant_power', 'edge': edge, 'frames': 12, 'align': al})
    fc('clip.rename', {'clip': c, 'name': f'ambience #{r["ref"]} (clip sound)'})
    placed.append((r['ref'], round(r['start'], 2), round(lv or 0, 1), round(gain, 1)))
print(json.dumps({'placed': placed}, indent=0))
