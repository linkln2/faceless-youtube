#!/usr/bin/env python3
"""closeup.py itinerary leg w s e n out.jpg [z] — draw one leg inside a bbox on the land/water mask, with land hits."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import route_check as rc
it = json.load(open(sys.argv[1])); leg = int(sys.argv[2]); w, s, e, n = map(float, sys.argv[3:7]); out = sys.argv[7]
z = int(sys.argv[8]) if len(sys.argv) > 8 else 9
base = sys.argv[9] if len(sys.argv) > 9 else 'landwater'
for i, A, B, pts, path in rc.legs_of(it):
    if i == leg:
        _, h = rc.check(path, 0.0)
        rc.draw('', pts, path, h, out, z=z, bbox=(w, s, e, n), base=base, title=f'leg {i} {A["name"]}-{B["name"]}')
