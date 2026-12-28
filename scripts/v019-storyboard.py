#!/usr/bin/env python3
"""v019: build the timed storyboard from measured narration (audio/narration.json), map telemetry and the shot plan below.
Writes videos/v019-travel/storyboard.json + storyboard.md and placeholder slates for missing media.
Usage: python3 scripts/v019-storyboard.py"""
import json, os
from PIL import Image, ImageDraw, ImageFont
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', 'v019-travel')
# manifest number -> current file name (media-ids.json); a renamed file is found again by its size
_ids = json.load(open(os.path.join(B, 'media-ids.json')))
F = {}
for k, m in _ids['media'].items():
    if not os.path.exists(os.path.join(B, m['file'])):
        hit = [f for f in os.listdir(B) if os.path.isfile(os.path.join(B, f)) and os.path.getsize(os.path.join(B, f)) == m['size']]
        if len(hit) != 1: raise SystemExit(f"#{k} {m['file']} is gone and {len(hit)} files match its size")
        m['file'] = hit[0]
    F[int(k)] = m['file']
json.dump(_ids, open(os.path.join(B, 'media-ids.json'), 'w'), indent=1, ensure_ascii=False)
narr = json.load(open(os.path.join(B, 'audio', 'v019-lines.json')))['lines']
GAP, LEAD = 0.4, 0.6
# map excerpts: (in, out) seconds in map/cruise-map-16x9.mp4
MAP = {'intro': (0.0, 4.3), 0: (4.0, 9.0), 1: (9.85, 14.15), 2: (15.0, 19.3), 3: (20.15, 25.0), 4: (28.25, 32.5),
       5: (33.4, 38.0), 6: (38.85, 42.95), 7: (43.85, 48.6), 'final': (48.6, 55.7)}
# shot: (kind, ref, src_in, src_out_max, weight, note)  kind: v=video, i=image, m=map, p=placeholder
SEC = [
 ('Opening', 1.2, None, [('v', 52, 0, 7.9, 1, 'Senso-ji at sunset'), ('v', 25, 0, 7.9, 1, 'cliffs and surf (Muroran)'),
   ('v', 61, 0, 7.9, 1, 'peaceful garden: pond, stepping stones, irises, tea house'), ('v', 50, 0, 7.9, 1, 'Gamcheon overview'), ('m', 'intro', 0, 0, 0, 'map overview to Tokyo label'),
   ('i', 6, 0, 0, 1.2, 'Kaminarimon in autumn')]),
 ('Tokyo', 1.8, None, [('v', 57, 0, 7.9, 1.2, 'Kaminarimon gate, crowds'), ('i', 10, 0, 0, 1, 'Nakamise street'),
   ('v', 52, 2.5, 7.9, 1.1, 'main hall and pagoda'), ('i', 9, 0, 0, 1, 'hall and pagoda, blossom'), ('v', 53, 0, 7.9, 1.1, 'Senso-ji at night'),
   ('i', 12, 0, 0, 1, 'QUOTE CARD in the pause'), ('i', 11, 0, 0, 0.8, 'night; skyline-leaving line')]),
 ('Muroran', 1.8, 0, [('v', 23, 0, 7.9, 1.2, 'drone, lighthouse and hydrangeas'), ('i', 31, 0, 0, 0.9, 'lighthouse (3:2, crop)'),
   ('v', 24, 0, 7.9, 1.2, 'lighthouse from the sea'), ('i', 40, 0, 0, 0.9, 'lighthouse, turquoise cliffs'), ('v', 25, 2.5, 7.9, 1.1, 'cliffs and surf, ocean horizon'),
   ('i', 32, 0, 0, 0.9, 'lighthouse over rugged cliffs')]),
 ('Sakata', 1.6, 1, [('v', 56, 0, 7.9, 1.3, 'Sankyo Soko warehouses, zelkova'), ('i', 38, 0, 0, 1.1, 'warehouse walkway'),
   ('v', 35, 0, 7.9, 1.4, 'maiko dancing (Somaro line)'), ('i', 36, 0, 0, 1, 'Sakata collage card (canal panel is illustrative)')]),
 ('Kanazawa', 1.8, 2, [('v', 44, 0, 7.9, 1.2, 'Kenrokuen in snow, stone lantern'), ('v', 26, 0, 7.9, 1.1, 'Kotoji-style lantern, pond (fill ~125%)'),
   ('i', 29, 0, 0, 1, 'Kanazawa collage: garden, Higashi Chaya, castle (Higashi Chaya / castle line)'),
   ('v', 2, 0, 7.9, 1.1, 'pond and stone bridge (fill ~125%)')]),
 ('Busan', 2.4, 3, [('v', 50, 0, 7.9, 1.1, 'Gamcheon hillside overview'), ('i', 19, 0, 0, 0.9, 'street scene'), ('v', 45, 0, 7.9, 1.1, 'alley murals'),
   ('i', 20, 0, 0, 0.9, 'village vista'), ('v', 54, 0, 7.9, 1, 'terrace, flowers, harbour'), ('v', 51, 3.5, 7.9, 0.8, 'Gamcheon (after the morph)'),
   ('i', 27, 0, 0, 1, 'QUOTE CARD'), ('v', 55, 0, 7.9, 1.1, 'Gamcheon sunset over the sea')]),
 ('Yatsushiro', 2.4, 4, [('v', 51, 0, 2.5, 0.6, 'garden, tea house, irises (before the morph)'), ('v', 59, 0, 4.0, 1, 'Shohinken: pond and tea house'),
   ('i', 43, 0, 0, 1, 'tea house, pond, irises'), ('i', '43:irises', 0, 0, 1, 'tea house picture, close on the Higo irises (iris line)'),
   ('v', 59, 4.0, 7.9, 1, 'Shohinken: irises in the foreground'), ('i', '43:house', 0, 0, 1, 'tea house picture, close on the tea house (silence line)')]),
 ('Kochi', 1.6, 5, [('v', 60, 0, 7.9, 1.3, 'Kochi Castle: gate, stone walls, stairway'), ('i', 39, 0, 0, 1, 'white castle on stone walls'),
   ('v', 22, 2.8, 7.9, 1.2, 'Kochi Castle (after the collage morph)'), ('i', 30, 0, 0, 1, 'four-seasons collage')]),
 ('Osaka', 1.6, 6, [('i', 33, 0, 0, 1, 'Osaka Castle Park by day'), ('v', 47, 0, 7.9, 1.3, 'park by day to Dotonbori at night (check the morph; else 0-1.5 + 2.5-7.9)'),
   ('v', 46, 0, 7.9, 1.1, 'Dotonbori canal, neon'), ('i', 13, 0, 0, 0.9, 'Dotonbori night'), ('v', 48, 0, 7.9, 1.1, 'bridge and canal, crowds'),
   ('v', 49, 0, 7.9, 1.1, 'street food, crowds'), ('i', 16, 0, 0, 0.9, 'Dotonbori collage'), ('v', 34, 3.5, 7.9, 0.8, 'Dotonbori (after the morph)')]),
 ('Return to Tokyo', 3.0, 7, [('v', 34, 0, 2.5, 0.6, 'Tokyo Bay, Rainbow Bridge (before the morph)'), ('v', 58, 0, 7.9, 1.3, 'Tokyo Bay, Rainbow Bridge, skyline (harbour sound)'),
   ('m', 'final', 0, 0, 0, 'map pull-back: whole route, 4,906 km'), ('i', 42, 0, 0, 1, 'Tokyo Harbor sunset, Rainbow Bridge'),
   ('v', 53, 0, 7.9, 1, 'Senso-ji at night (closing question)'), ('i', 9, 0, 0, 1.2, 'end frame: hall and pagoda')]),
]
by_sec = {}
for l in narr: by_sec.setdefault(l['section'], []).append(l)
t, rows, vo, warn = 0.0, [], [], []
for name, pause, leg, shots in SEC:
    s0 = t; lt = t + LEAD
    for l in by_sec[name]:
        vo.append({'file': 'audio/' + l['file'], 'start': round(lt, 2), 'end': round(lt + l['duration'], 2), 'section': name, 'text': l['text']})
        lt += l['duration'] + GAP
    s1 = lt - GAP + pause
    # fixed-length map shots; the rest share the remaining time by weight
    plan = ([('m', leg, 0, 0, 0, f'map: {SEC[[x[0] for x in SEC].index(name) - 1][0]} -> {name}')] if leg is not None else []) + shots
    fixed = sum(MAP[s[1]][1] - MAP[s[1]][0] for s in plan if s[0] == 'm')
    free = s1 - s0 - fixed
    # share time by weight; videos are capped at their clean range and the rest goes to stills/placeholders
    cap = {k: min(sh[3] - sh[2], 1e9) for k, sh in enumerate(plan) if sh[0] == 'v'}
    dur, left, open_ = {}, free, [k for k, sh in enumerate(plan) if sh[0] != 'm']
    while open_:
        ws = sum(plan[k][4] for k in open_); over = [k for k in open_ if k in cap and left * plan[k][4] / ws > cap[k]]
        if not over:
            for k in open_: dur[k] = left * plan[k][4] / ws
            break
        for k in over: dur[k] = cap[k]; left -= cap[k]; open_.remove(k)
    c = s0
    for k, (kind, ref, a, b, w, note) in enumerate(plan):
        if kind == 'm':
            src_in, src_out = MAP[ref]; d = src_out - src_in; src = 'map/cruise-map-16x9.mp4'
        else:
            d = dur[k]; src = F[int(str(ref).split(':')[0])] if kind in 'vi' else f'placeholders/{ref}.png'
            if kind != 'm' and d > 9: warn.append(f'{name}: {ref} holds {d:.1f}s (long for one shot)')
            src_in, src_out = (a, a + d) if kind in 'vp' else (None, None)
            if kind == 'v' and a + d > b + 0.01:
                warn.append(f'{name}: #{ref} needs {d:.1f}s but has {b - a:.1f}s usable')
        rows.append({'section': name, 'start': round(c, 2), 'end': round(c + d, 2), 'dur': round(d, 2), 'kind': {'v': 'video', 'i': 'image', 'm': 'map', 'p': 'PLACEHOLDER'}[kind],
                     'ref': ref if kind != 'm' else 'map', 'file': src, 'src_in': None if src_in is None else round(src_in, 2),
                     'src_out': None if src_out is None else round(src_out, 2), 'note': note})
        c += d
    t = s1
json.dump({'fps': 30, 'size': [1920, 1080], 'duration': round(t, 2), 'narration': vo, 'shots': rows, 'warnings': warn},
          open(os.path.join(B, 'storyboard.json'), 'w'), indent=1, ensure_ascii=False)
# placeholder slates
fnt = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 56)
for r in rows:
    if r['kind'] == 'PLACEHOLDER':
        im = Image.new('RGB', (1920, 1080), (40, 40, 48)); d = ImageDraw.Draw(im)
        d.rectangle([40, 40, 1879, 1039], outline=(230, 60, 60), width=8)
        d.multiline_text((960, 540), r['ref'] + '\n' + r['note'].replace(': ', ':\n', 1), font=fnt, fill=(240, 240, 240), anchor='mm', align='center', spacing=20)
        im.save(os.path.join(B, 'placeholders', r['ref'] + '.png'))
mm = lambda x: f'{int(x // 60)}:{x % 60:04.1f}'
md = [f'# v019 storyboard (generated by scripts/v019-storyboard.py; do not edit by hand)', '',
      f'1920×1080 · 30 fps · **{mm(t)}** total · narration: 41 lines, Kokoro af_heart, measured · map: `map/cruise-map-16x9.mp4`', '']
if warn: md += ['**Warnings:** ' + '; '.join(warn), '']
for name, *_ in SEC:
    sv = [v for v in vo if v['section'] == name]; ss = [r for r in rows if r['section'] == name]
    md += [f'## {name} ({mm(ss[0]["start"])}–{mm(ss[-1]["end"])})', '', '**Narration**', '']
    md += [f'- {mm(v["start"])} `{v["file"][6:]}` {v["text"]}' for v in sv]
    md += ['', '| Time | Dur | Type | Asset | Source in–out | Note |', '|---|---|---|---|---|---|']
    for r in ss:
        a = '#%s `%s`' % (r['ref'], r['file']) if r['kind'] in ('video', 'image') else ('`%s`' % r['file'] if r['kind'] == 'map' else '**%s**' % r['ref'])
        io = '' if r['src_in'] is None else f'{r["src_in"]:.1f}–{r["src_out"]:.1f}s'
        md.append(f'| {mm(r["start"])} | {r["dur"]:.1f}s | {r["kind"]} | {a} | {io} | {r["note"]} |')
    md.append('')
open(os.path.join(B, 'storyboard.md'), 'w').write('\n'.join(md))
print('duration', mm(t), 'shots', len(rows), 'warnings', warn)
