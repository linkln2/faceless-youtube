"""Tile helpers (stdlib + Pillow): fetch/cache NASA GIBS EPSG:3857 tiles and stitch regions."""
import math, os, io, urllib.request
from PIL import Image

CACHE = os.environ.get('TILE_CACHE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', '.tilecache'))
GIBS = 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{layer}/default/{tms}/{z}/{y}/{x}.{ext}'
LAYERS = {
    'landwater': ('OSM_Land_Water_Map', 'GoogleMapsCompatible_Level9', 'png', 9),
    'coast': ('Coastlines_15m', 'GoogleMapsCompatible_Level13', 'png', 13),
    'bluemarble': ('BlueMarble_ShadedRelief_Bathymetry', 'GoogleMapsCompatible_Level8', 'jpeg', 8),
    'hillshade': ('ASTER_GDEM_Greyscale_Shaded_Relief', 'GoogleMapsCompatible_Level12', 'jpeg', 12),
    'landsat': ('Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual', 'GoogleMapsCompatible_Level12', 'jpeg', 12),
}


def lnglat_to_px(lng, lat, z):
    n = 256 * 2 ** z
    x = (lng + 180) / 360 * n
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
    return x, y


FAILS = []


def fetch(name, z, x, y):
    """Cached GIBS tile as RGB Image, or None when the service has no tile / errors."""
    layer, tms, ext, _ = LAYERS[name]
    p = os.path.join(CACHE, name, str(z), str(x), f'{y}.{ext}')
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        req = urllib.request.Request(GIBS.format(layer=layer, tms=tms, z=z, x=x, y=y, ext=ext), headers={'User-Agent': 'route-check/1.0'})
        data = b''
        for attempt in range(3):
            try:
                data = urllib.request.urlopen(req, timeout=60).read(); break
            except Exception as e:
                if attempt == 2:
                    FAILS.append((name, z, x, y, str(e)))
        if not data:
            return None          # not cached, so a later request retries
        tmp = p + f'.{os.getpid()}.{id(data)}.tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, p)
    try:
        return Image.open(p).convert('RGB')
    except Exception:
        return None


def tile(name, z, x, y):
    return fetch(name, z, x, y) or Image.new('RGB', (256, 256), (255, 0, 255))


def tile_any(name, z, x, y, resample=Image.BICUBIC):
    """Tile at any zoom: above the layer's max level, upsample the matching part of the ancestor tile."""
    maxz = LAYERS[name][3]
    if z <= maxz:
        return fetch(name, z, x, y)
    d = z - maxz
    anc = fetch(name, maxz, x >> d, y >> d)
    if anc is None:
        return None
    size = 256 >> d
    ox, oy = (x - ((x >> d) << d)) * size, (y - ((y >> d) << d)) * size
    return anc.crop((ox, oy, ox + size, oy + size)).resize((256, 256), resample)


def stitch(name, z, west, south, east, north):
    x0, y0 = lnglat_to_px(west, north, z)
    x1, y1 = lnglat_to_px(east, south, z)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(tile(name, z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    ox, oy = tx0 * 256, ty0 * 256
    img = img.crop((int(x0 - ox), int(y0 - oy), int(x1 - ox), int(y1 - oy)))
    to_px = lambda lng, lat: tuple(a - b for a, b in zip(lnglat_to_px(lng, lat, z), (x0, y0)))
    return img, to_px
