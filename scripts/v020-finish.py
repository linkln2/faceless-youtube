#!/usr/bin/env python3
"""v020: what the spec cannot express. Run once after shortkit-skeleton.py:  python3 scripts/v020-finish.py
Track layout: A1 narration (placed by the skeleton from the spec), A2 music, A3 street ambience.
1. Music: owner-supplied exports/music.mp3 on A2 from its first note, levelled, fade in 0.2 s / out 2 s.
2. Street sound: each V1 shot's own clip audio on A3 at 1x (the picture runs at 1.6x; the Veo audio is ambience
   without a footstep rhythm, so it is not sped up and keeps its pitch). Levelled to AMB_TARGET LUFS over the part
   used, 6-frame constant-power crossfades at cuts, fade in/out at the ends.
3. Ducking: music and ambience volume keyframes dip under every narration line (from audio/narration.json).
4. Text fades: opacity keyframes on every LABEL graphic (0 -> 100 over FADE_IN, 100 -> 0 over FADE_OUT).
Source files are only read. Each step skips itself when its track already has clips."""
import json, os, re, subprocess
B = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', 'v020-onscreen-quotes'))
P = os.path.join(B, 'v020-japanese-sayings.fcproj')
TPS = 254016000000
AMB_TARGET = -24.0
MUSIC = 'exports/music.mp3'          # owner-supplied (2026-11-21); 184 s, flat ~-11.6 LUFS, ~95 BPM, silent first 1.0 s
MUSIC_IN, MUSIC_GAIN = 1.0, -10.0    # start on the first note; ~-21.6 LUFS, just above the ambience
MUSIC_DUCK, AMB_DUCK = -9.0, -5.0    # dB under the voice
ATTACK, RELEASE = 0.15, 0.35
FADE_IN, FADE_OUT = 0.45, 0.4


def fc(cmd, params, ok=False):
    r = subprocess.run(['filmcraft-cli', '--compact', '--project', P, '--save', 'exec', cmd, json.dumps(params)],
                       capture_output=True, text=True)
    if r.returncode:
        if ok:
            return None
        raise SystemExit(f'{cmd} failed: {r.stderr or r.stdout}')
    return json.loads(r.stdout) if r.stdout.strip() else None


def lufs(f, a, d):
    out = subprocess.run(['ffmpeg', '-nostats', '-ss', str(a), '-t', str(d), '-i', f, '-vn', '-af', 'ebur128',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[0-9.]+) LUFS', out)
    return float(m[-1]) if m else None


def item_for(name, path=None):
    rows = fc('project.items', {'recursive': True})['rows']
    it = next((r['item'] for r in rows if r['name'] == name), None)
    if it is None and path:
        fc('file.import', {'paths': [path]})
        it = next(r['item'] for r in fc('project.items', {'recursive': True})['rows'] if r['name'] == name)
    return it


def speech_regions():
    spec = json.load(open(os.path.join(B, 'spec.json')))
    dur = {v['line']: v['duration'] for v in json.load(open(os.path.join(B, 'audio', 'narration.json')))['lines'].values()}
    return [(ln['at'], ln['at'] + dur[i + 1]) for i, ln in enumerate(spec['narration']['lines'])]


def duck(clip, db):
    keys = [(0.0, 0.0)]
    for s, e in speech_regions():
        keys += [(s - ATTACK, 0.0), (s, db), (e, db), (e + RELEASE, 0.0)]
    for t, v in keys:
        fc('clipMixer.set', {'clip': clip, 'effect': 'volume', 'param': 'level', 'value': v, 'keyframe': True,
                             'time': int(max(0.0, t) * TPS)})


def add_music(seq):
    if seq['audio'][1]['items']:
        return print('A2 already has music: skipped')
    c = fc('timeline.place', {'item': item_for(os.path.basename(MUSIC), os.path.join(B, MUSIC)), 'track': 'A2',
                              'time': 0, 'insert': False, 'sourceIn': {'seconds': MUSIC_IN},
                              'duration': {'frame': seq['durationFrames']}, 'video': False, 'audio': True})['clips'][0]
    fc('clip.audioGain', {'clips': [c], 'mode': 'set', 'db': MUSIC_GAIN})
    fc('clip.rename', {'clip': c, 'name': 'MUSIC music.mp3'})
    duck(c, MUSIC_DUCK)
    fc('sequence.applyAudioTransition', {'clip': c, 'effect': 'constant_power', 'frames': 6, 'edge': 'in', 'align': 'start'}, ok=True)
    fc('sequence.applyAudioTransition', {'clip': c, 'effect': 'constant_power', 'frames': 60, 'edge': 'out', 'align': 'end'}, ok=True)
    print(f'music from {MUSIC_IN}s at {MUSIC_GAIN:+.1f} dB, ducked {MUSIC_DUCK} dB under the voice, fade out 2 s')


def add_ambience(seq):
    if len(seq['audio']) < 3:
        fc('sequence.addTracks', {'video': 0, 'audio': 1})
        seq = fc('sequence.inspect', {})
    if seq['audio'][2]['items']:
        return print('A3 already has ambience: skipped')
    files = {r['item']: r['name'] for r in fc('project.items', {'recursive': True})['rows']}
    placed = []
    for i, sh in enumerate(seq['video'][0]['items']):
        src_in = sh['sourceIn'] / TPS
        c = fc('timeline.place', {'item': sh['item'], 'track': 'A3', 'time': sh['start'], 'insert': False,
                                  'sourceIn': sh['sourceIn'], 'duration': {'frame': sh['durationFrames']},
                                  'video': False, 'audio': True})['clips'][0]
        loud = lufs(os.path.join(B, files[sh['item']]), src_in, sh['durationFrames'] / 30.0)
        gain = round(max(-12.0, min(12.0, AMB_TARGET - loud)), 1) if loud is not None else 0.0
        fc('clip.audioGain', {'clips': [c], 'mode': 'set', 'db': gain})
        fc('clip.rename', {'clip': c, 'name': f'AMB {i + 1:02} {files[sh["item"]][-12:-4]}'})
        duck(c, AMB_DUCK)
        placed.append(c)
        print(f'shot {i + 1}: {files[sh["item"]]} from {src_in:.2f}s, {loud} LUFS -> gain {gain:+.1f} dB')
    fc('sequence.applyAudioTransition', {'clip': placed[0], 'effect': 'constant_power', 'frames': 12, 'edge': 'in', 'align': 'start'}, ok=True)
    for c in placed[1:]:
        if not any(fc('sequence.applyAudioTransition', {'clip': c, 'effect': 'constant_power', 'frames': 6, 'edge': 'in',
                                                        'align': al}, ok=True) is not None for al in ('center', 'start', 'end')):
            print(f'audio crossfade not applied on clip {c}')
    fc('sequence.applyAudioTransition', {'clip': placed[-1], 'effect': 'constant_power', 'frames': 24, 'edge': 'out', 'align': 'end'}, ok=True)


def add_fades(seq):
    for tr in seq['video'][1:]:
        for g in tr['items']:
            if not g['name'].startswith('LABEL'):
                continue
            s, e = g['start'], g['end']
            for t, op in ((s, 0), (s + int(FADE_IN * TPS), 100), (e - int(FADE_OUT * TPS), 100), (e - TPS // 30, 0)):
                fc('graphics.set', {'clip': g['clip'], 'layer': 0, 'props': {'opacity': op}, 'time': t, 'keyframe': True})
            print('fade', g['name'].replace('\n', ' / '))


seq = fc('sequence.inspect', {})
fresh = not seq['audio'][2]['items'] if len(seq['audio']) > 2 else True
add_music(seq)
add_ambience(seq)
if fresh:
    add_fades(seq)
