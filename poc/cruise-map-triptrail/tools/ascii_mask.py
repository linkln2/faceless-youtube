#!/usr/bin/env python3
"""ascii_mask.py lng lat [half_cells] [step_px] — print the z9 land/water mask around a point.
'#' land, '.' water, '@' the point. Rows labelled with lat, header gives lng every 10 columns."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import tile, lnglat_to_px
import math
lng, lat = float(sys.argv[1]), float(sys.argv[2]); R = int(sys.argv[3]) if len(sys.argv) > 3 else 20; st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
z = 9; cx, cy = lnglat_to_px(lng, lat, z)
def inv(x, y):
    n = 256 * 2 ** z
    return x / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
def land(x, y):
    return tile('landwater', z, int(x // 256), int(y // 256)).getpixel((int(x % 256), int(y % 256)))[0] < 100
hdr = ''.join(f'{inv(cx + (i) * st, cy)[0]:<10.3f}' for i in range(-R, R + 1, 10))
print(' ' * 8 + hdr)
for j in range(-R, R + 1):
    y = cy + j * st
    row = ''.join('@' if (i == 0 and j == 0) else ('#' if land(cx + i * st, y) else '.') for i in range(-R, R + 1))
    print(f'{inv(cx, y)[1]:7.3f} {row}')
