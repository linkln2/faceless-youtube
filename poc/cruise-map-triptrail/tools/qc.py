#!/usr/bin/env python3
"""Technical QC for a rendered cruise-map MP4.
Usage: qc.py out/<name>.mp4   (expects out/<name>.telemetry.json next to it)
Writes out/qc/<name>/: qc.json, contact-sheet.jpg, ports-sheet.jpg."""
import sys, os, json, subprocess, hashlib, math, statistics
from PIL import Image, ImageDraw, ImageFont

mp4 = sys.argv[1]
name = os.path.splitext(os.path.basename(mp4))[0]
outdir = os.path.join(os.path.dirname(mp4), 'qc', name)
os.makedirs(outdir, exist_ok=True)
tele_path = os.path.join(os.path.dirname(mp4), name + '.telemetry.json')
tele = json.load(open(tele_path)) if os.path.exists(tele_path) else None
R = {}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


# 1. container / stream
info = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4]))
v = next(s for s in info['streams'] if s['codec_type'] == 'video')
R['stream'] = {k: v.get(k) for k in ('codec_name', 'profile', 'width', 'height', 'pix_fmt', 'r_frame_rate', 'avg_frame_rate', 'nb_frames', 'color_space', 'color_primaries', 'color_transfer')}
R['duration_s'] = float(info['format']['duration'])
R['bitrate_mbps'] = round(int(info['format']['bit_rate']) / 1e6, 2)

# 2. timestamps: every frame exactly 1/60 s apart, none missing or repeated
pts = [float(x.strip(',')) for x in run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', mp4]).split()]
d = [round(b - a, 6) for a, b in zip(pts, pts[1:])]
fps = eval(v['r_frame_rate'])
R['frames_decoded'] = len(pts)
R['frames_expected_from_timeline'] = math.ceil(tele['totalMs'] / 1000 * tele['fps']) if tele else None
R['pts_delta_min_max'] = [min(d), max(d)]
R['pts_irregular_steps'] = sum(1 for x in d if abs(x - 1 / fps) > 0.5 / fps)

# 3. exact duplicate frames (identical decoded pictures back to back)
md5 = [l.split(',')[-1].strip() for l in run(['ffmpeg', '-v', 'error', '-i', mp4, '-map', '0:v', '-f', 'framemd5', '-']).splitlines() if l and not l.startswith('#')]
dups = [i for i in range(1, len(md5)) if md5[i] == md5[i - 1]]
R['duplicate_consecutive_frames'] = len(dups)
R['duplicate_frame_times_s'] = [round(i / fps, 3) for i in dups[:30]]

# 4. luma per frame: black / blank frames and sudden flashes
yavg = [float(l.split('=')[1]) for l in run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', 'signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-', '-f', 'null', '-']).splitlines() if 'YAVG' in l]
R['luma_min_max'] = [round(min(yavg), 1), round(max(yavg), 1)]
R['dark_frames_luma_lt_16'] = sum(1 for y in yavg if y < 16)
jumps = [abs(b - a) for a, b in zip(yavg, yavg[1:])]
R['max_luma_jump_between_frames'] = round(max(jumps), 2)

# 5. missing-tile scan: flat blocks in the map background colour, every 0.25 s
tmp = os.path.join(outdir, 'scan'); os.makedirs(tmp, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', 'fps=4,scale=540:960', os.path.join(tmp, '%05d.png'), '-y'])
bg = (10, 37, 71); flagged = []
for fn in sorted(os.listdir(tmp)):
    im = Image.open(os.path.join(tmp, fn)).convert('RGB'); px = im.load(); bad = 0
    for by in range(0, 960 - 32, 32):
        for bx in range(0, 540 - 32, 32):
            vals = [px[bx + i, by + j] for i in range(0, 32, 4) for j in range(0, 32, 4)]
            m = [sum(c[k] for c in vals) / len(vals) for k in range(3)]
            if all(abs(m[k] - bg[k]) < 3 for k in range(3)) and statistics.pstdev([c[0] + c[1] + c[2] for c in vals]) < 0.8:
                bad += 1
    if bad:
        flagged.append((fn, bad))
R['scan_frames'] = len(os.listdir(tmp))
R['frames_with_blank_tile_blocks'] = flagged[:20]
for fn in os.listdir(tmp):
    os.remove(os.path.join(tmp, fn))
os.rmdir(tmp)

# 6. motion metrics from renderer telemetry
if tele:
    T = tele['telemetry']; dt = 1 / tele['fps']
    def merc(lng, lat):
        return (lng + 180) / 360, (1 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / math.pi) / 2
    # camera speed in screen-heights per second (screen height = 960 css px at 512 * 2^zoom px per world)
    sp, zr, acc = [], [], []
    for a, b in zip(T, T[1:]):
        (xa, ya), (xb, yb) = merc(a[1], a[2]), merc(b[1], b[2])
        world_px = 512 * 2 ** a[3]
        sp.append(math.hypot(xb - xa, yb - ya) * world_px / 960 / dt)
        zr.append(abs(b[3] - a[3]) / dt)
    acc = [abs(b - a) / dt for a, b in zip(sp, sp[1:])]
    turn = [abs(((b[6] - a[6] + 540) % 360) - 180) / dt for a, b in zip(T, T[1:])]
    km = [r[7] for r in T]
    # ship position on screen (fraction of height/width) to confirm it stays framed
    R['camera'] = {
        'max_pan_screen_heights_per_s': round(max(sp), 3), 'p99_pan': round(sorted(sp)[int(len(sp) * .99)], 3),
        'max_zoom_rate_levels_per_s': round(max(zr), 3),
        'max_pan_accel_screen_heights_per_s2': round(max(acc), 2),
    }
    R['ship'] = {'max_turn_rate_deg_per_s': round(max(turn), 1), 'p99_turn_rate': round(sorted(turn)[int(len(turn) * .99)], 1)}
    R['km_counter'] = {'start': km[0], 'end': km[-1], 'monotonic': all(b >= a - 1e-6 for a, b in zip(km, km[1:])), 'route_total_km': tele['totalKm']}
    R['legs'] = tele['legs']
    R['tile_wait_timeouts'] = tele['tileTimeouts']
    order = sorted([s for s in tele['stops'] if s['labelT'] is not None], key=lambda s: s['labelT'])
    R['label_order'] = [f"{s['name']} @ {s['labelT'] / 1000:.2f}s" for s in order]

# 7. contact sheet (every 2 s) + ports sheet (each label ~0.8 s after it appears)
def sheet(times, path, cols, w=180, tag=lambda t: f'{t:.1f}s'):
    frames = []
    for t in times:
        f = os.path.join(outdir, '_f.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={w}:-2', f, '-y'])
        im = Image.open(f).convert('RGB'); ImageDraw.Draw(im).text((6, 6), tag(t), fill=(255, 255, 0)); frames.append(im)
    os.remove(f)
    rows = math.ceil(len(frames) / cols); h = frames[0].size[1]
    out = Image.new('RGB', (cols * w, rows * h))
    for i, im in enumerate(frames):
        out.paste(im, ((i % cols) * w, (i // cols) * h))
    out.save(path, quality=85)

sheet([t + 0.5 for t in range(0, int(R['duration_s']), 2)], os.path.join(outdir, 'contact-sheet.jpg'), 8)
if tele:
    pts_ = [(s['labelT'] / 1000 + 0.8, s['name']) for s in tele['stops'] if s['labelT'] is not None]
    pts_ = [p for p in pts_ if p[0] < R['duration_s']]
    sheet([p[0] for p in pts_], os.path.join(outdir, 'ports-sheet.jpg'), len(pts_), w=270)

json.dump(R, open(os.path.join(outdir, 'qc.json'), 'w'), indent=1)
print(json.dumps(R, indent=1))
