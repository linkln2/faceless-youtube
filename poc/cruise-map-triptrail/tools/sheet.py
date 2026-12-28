#!/usr/bin/env python3
"""sheet.py out.jpg cols width img1 img2 ... — tile images into one sheet."""
import sys
from PIL import Image
out, cols, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = [Image.open(p) for p in sys.argv[4:]]
ims = [im.resize((W, int(im.size[1] * W / im.size[0]))) for im in ims]
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
H = [max(i.size[1] for i in r) for r in rows]
sheet = Image.new('RGB', (W * cols, sum(H)), 'white')
y = 0
for r, h in zip(rows, H):
    for k, im in enumerate(r): sheet.paste(im, (k * W, y))
    y += h
sheet.save(out, quality=85)
