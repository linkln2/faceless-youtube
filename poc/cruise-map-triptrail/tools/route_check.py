#!/usr/bin/env python3
"""Verify itinerary sea legs stay on water.
Builds each leg exactly like poc-overrides.js (A + via + B, Catmull-Rom every 2.5 km),
samples it every ~200 m against NASA GIBS OSM_Land_Water_Map (zoom 9, ~200 m/px; water=128, land=75),
reports land hits (ignoring the first/last `--port-km` at each port), distances, and draws leg images.
Usage: route_check.py itineraries/x.json [--img outdir] [--leg N] [--port-km 2.5]"""
import json, math, sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import stitch, tile, lnglat_to_px
from PIL import ImageDraw, ImageFont


def hav(a, b):
    R = 6371.0
    la1, la2 = math.radians(a[1]), math.radians(b[1])
    dl, dp = math.radians(b[0] - a[0]), la2 - la1
    h = math.sin(dp / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def catmull(pts, per=2.5):
    """Centripetal Catmull-Rom (alpha 0.5): no overshoot with uneven waypoint spacing.
    Must match catmullRom() in poc-overrides.js."""
    if len(pts) < 3:
        return pts
    first = [2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]]
    last = [2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1]]
    P = [first] + pts + [last]
    def knot(a, b):
        k = math.cos(math.radians((a[1] + b[1]) / 2))
        return max(math.hypot((b[0] - a[0]) * k, b[1] - a[1]) ** 0.5, 1e-6)
    lerp = lambda a, b, ta, tb, t: [a[j] + (b[j] - a[j]) * ((t - ta) / (tb - ta)) for j in (0, 1)]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0.0; t1 = t0 + knot(p0, p1); t2 = t1 + knot(p1, p2); t3 = t2 + knot(p2, p3)
        n = max(2, math.ceil(hav(p1, p2) / per))
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            A1 = lerp(p0, p1, t0, t1, t); A2 = lerp(p1, p2, t1, t2, t); A3 = lerp(p2, p3, t2, t3, t)
            B1 = lerp(A1, A2, t0, t2, t); B2 = lerp(A2, A3, t1, t3, t)
            out.append(lerp(B1, B2, t1, t2, t))
    out.append(pts[-1])
    return out


def is_land(lng, lat, z=9):
    x, y = lnglat_to_px(lng, lat, z)
    im = tile('landwater', z, int(x // 256), int(y // 256))
    v = im.getpixel((int(x % 256), int(y % 256)))[0]
    return v < 100


def legs_of(it):
    s = it['stops']
    for i in range(1, len(s)):
        a, b = s[i - 1], s[i]
        pts = [[a['lng'], a['lat']]] + (b.get('via') or []) + [[b['lng'], b['lat']]]
        yield i, a, b, pts, catmull(pts)


def check(path, port_km):
    cum, hits = [0.0], []
    for i in range(1, len(path)):
        cum.append(cum[-1] + hav(path[i - 1], path[i]))
    total = cum[-1]
    for i in range(1, len(path)):
        seg = hav(path[i - 1], path[i]); n = max(1, math.ceil(seg / 0.2))
        for k in range(n):
            t = k / n
            p = [path[i - 1][0] + (path[i][0] - path[i - 1][0]) * t, path[i - 1][1] + (path[i][1] - path[i - 1][1]) * t]
            d = cum[i - 1] + seg * t
            if d < port_km or d > total - port_km:
                continue
            if is_land(*p):
                hits.append((round(d, 1), round(p[0], 3), round(p[1], 3)))
    return total, hits


def draw(name, pts, path, hits, out, pad=0.25, z=None, base='landwater', title='', bbox=None):
    xs = [p[0] for p in path]; ys = [p[1] for p in path]
    w, s, e, n = bbox or (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    if z is None:
        z = 9
        while z > 4 and (lnglat_to_px(e, s, z)[0] - lnglat_to_px(w, n, z)[0]) > 1400:
            z -= 1
    img, to_px = stitch(base, z, w, s, e, n)
    d = ImageDraw.Draw(img)
    d.line([to_px(*p) for p in path], fill=(230, 20, 20), width=3)
    for k, p in enumerate(pts[1:-1], 1):
        x, y = to_px(*p); d.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(0, 0, 255), width=2); d.text((x + 6, y - 6), str(k), fill=(0, 0, 160))
    for h in hits:
        x, y = to_px(h[1], h[2]); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 220, 0))
    # 0.5 degree graticule labels for editing waypoints
    g = 0.1 if (e - w) < 1.5 else 0.5
    lng0 = math.ceil(w / g) * g
    while lng0 < e:
        x, _ = to_px(lng0, n); d.line([(x, 0), (x, img.size[1])], fill=(200, 200, 200), width=1); d.text((x + 2, 2), f'{lng0:.1f}', fill=(0, 0, 0)); lng0 += g
    lat0 = math.ceil(s / g) * g
    while lat0 < n:
        _, y = to_px(w, lat0); d.line([(0, y), (img.size[0], y)], fill=(200, 200, 200), width=1); d.text((2, y + 2), f'{lat0:.1f}', fill=(0, 0, 0)); lat0 += g
    d.text((10, img.size[1] - 16), f'{title} z{z}', fill=(0, 0, 0))
    if img.size[0] > 900:
        img = img.resize((900, int(img.size[1] * 900 / img.size[0])))
    img.save(out, quality=85)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('itinerary'); ap.add_argument('--img'); ap.add_argument('--leg', type=int); ap.add_argument('--port-km', type=float, default=2.5)
    ap.add_argument('--z', type=int); ap.add_argument('--bbox')
    a = ap.parse_args()
    it = json.load(open(a.itinerary))
    total_all, bad = 0, 0
    for i, A, B, pts, path in legs_of(it):
        if a.leg and i != a.leg:
            continue
        total, hits = check(path, a.port_km)
        total_all += total; bad += len(hits)
        print(f'leg {i} {A["name"]} -> {B["name"]}: {total:.0f} km, {len(pts) - 2} via, land samples: {len(hits)}' + (f'  first: {hits[:6]}' if hits else ''))
        if a.img:
            os.makedirs(a.img, exist_ok=True)
            draw(f'leg{i}', pts, path, hits, os.path.join(a.img, f'leg{i}.jpg'), z=a.z, title=f'leg {i} {A["name"]}-{B["name"]}')
    print(f'TOTAL {total_all:.0f} km, land samples {bad}')
