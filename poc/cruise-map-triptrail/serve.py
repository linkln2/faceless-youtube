#!/usr/bin/env python3
"""Local server for the cruise-map renderer (stdlib + Pillow). Binds to 127.0.0.1 only.
GET  /...                      static files from this folder
GET  /tiles/nasa/{z}/{x}/{y}.jpg  composited imagery tile (see composite())
GET  /stats                    JSON: tiles served, upstream failures
POST /upload?name=x.mp4        save into ./out/
POST /log                      append to out/render.log"""
import os, sys, io, json, threading, http.server, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'out')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.makedirs(OUT, exist_ok=True)

from PIL import Image, ImageFilter, ImageEnhance, ImageChops  # noqa: E402
import tiles  # noqa: E402

COMP_CACHE = os.path.join(tiles.CACHE, 'composite-v2')
POOL = ThreadPoolExecutor(12)
STATS = {'served': 0, 'built': 0, 'fallback_flat': 0}
LOCK = threading.Lock()
FLAT = 142                       # ASTER hillshade value of flat ground (88 = no data / water)
DARK = [255 if v >= FLAT else max(0, 255 - int(2.4 * (FLAT - v))) for v in range(256)]
LIGHT = [0 if v <= FLAT else min(255, int(1.5 * (v - FLAT))) for v in range(256)]


def composite(z, x, y):
    """NASA-only imagery, safe for commercial use with credit (v2, no Landsat striping):
    colour = Blue Marble shaded relief + bathymetry (500 m, cloud-free, seamless);
    land detail = ASTER GDEM 30 m hillshade (multiply/screen around flat ground), only on land
    (OpenStreetMap land/water mask, feathered)."""
    p = os.path.join(COMP_CACHE, str(z), str(x), f'{y}.jpg')
    if os.path.exists(p):
        return open(p, 'rb').read()
    f_bm = POOL.submit(tiles.tile_any, 'bluemarble', z, x, y)
    f_hs = POOL.submit(tiles.tile_any, 'hillshade', z, x, y)
    f_mk = POOL.submit(tiles.tile_any, 'landwater', z, x, y, Image.BILINEAR)
    bm, hs, mk = f_bm.result(), f_hs.result(), f_mk.result()
    if bm is None:
        bm = Image.new('RGB', (256, 256), (8, 30, 62))
    if z >= 8:
        bm = bm.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    if hs is None or mk is None:
        with LOCK:
            STATS['fallback_flat'] += 1
        out = bm
    else:
        L = hs.convert('L')
        dark = Image.merge('RGB', [L.point(DARK)] * 3)
        light = Image.merge('RGB', [L.point(LIGHT)] * 3)
        relief = ImageChops.screen(ImageChops.multiply(bm, dark), light)
        land = mk.convert('L').point(lambda v: 255 if v < 100 else 0)
        land = land.filter(ImageFilter.GaussianBlur(0.8 if z <= 9 else 0.4 * 2 ** (z - 9)))
        out = Image.composite(relief, bm, land)
    buf = io.BytesIO()
    out.save(buf, 'JPEG', quality=90)
    data = buf.getvalue()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + f'.{threading.get_ident()}.tmp'
    open(tmp, 'wb').write(data)
    os.replace(tmp, p)
    with LOCK:
        STATS['built'] += 1
    return data


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path.startswith('/tiles/nasa/'):
            try:
                z, x, y = (int(v) for v in u.path[len('/tiles/nasa/'):].rsplit('.', 1)[0].split('/'))
                data = composite(z, x, y)
            except Exception as e:
                self.send_error(500, str(e)); return
            with LOCK:
                STATS['served'] += 1
            self.send_response(200)
            self.send_header('Content-Type', 'image/jpeg')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'max-age=86400')
            self.end_headers()
            self.wfile.write(data)
            return
        if u.path == '/stats':
            body = json.dumps({**STATS, 'upstream_failures': len(tiles.FAILS), 'failures': tiles.FAILS[:20]}).encode()
            self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(body)
            return
        return super().do_GET()

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if u.path == '/upload':
            name = os.path.basename(urllib.parse.parse_qs(u.query).get('name', ['cruise-map.mp4'])[0])
            with open(os.path.join(OUT, name), 'wb') as f:
                f.write(body)
        elif u.path == '/log':
            line = body.decode('utf-8', 'replace')
            print(line, flush=True)
            with open(os.path.join(OUT, 'render.log'), 'a') as f:
                f.write(line + '\n')
        self.send_response(204)
        self.end_headers()


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8742
    http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
