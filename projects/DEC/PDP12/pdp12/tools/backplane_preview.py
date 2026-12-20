#!/usr/bin/env python3
"""backplane_preview.py - draw a PNG of the module bodies the backplane script places (a check, not Eagle output).
usage: backplane_preview.py master.sch backplane.scr out.png"""
import re, sys
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw
sch, scr, out = sys.argv[1:4]
L = open(scr).read().split('\n')
S = 40; ox, oy = 4 * S, 4 * S
im = Image.new('RGB', (int(30 * S), int(50 * S)), 'white'); d = ImageDraw.Draw(im)
P = lambda x, y: (ox + x * S, oy - y * S)
pos = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in (re.match(r'MOVE (\S+) \(([-\d.]+) ([-\d.]+)\);', l) for l in L) if m}
r = ET.parse(sch).getroot(); pk = {}
for lib in r.iter('library'):
    for ds in lib.iter('deviceset'):
        for dv in ds.iter('device'):
            pk[(lib.get('name'), ds.get('name'), dv.get('name'))] = dv.get('package')
mm = 1 / 25.4
for p in r.iter('part'):
    n = p.get('name')
    if n not in pos: continue
    q = (pk.get((p.get('library'), p.get('deviceset'), p.get('device'))) or '').endswith('-2')
    x, y = pos[n]
    x0, x1 = (-66.675 * mm, 69.85 * mm) if q else (-34.925 * mm, 31.75 * mm)   # body after R90
    d.rectangle([P(x + x0, y + 6.35 * mm), P(x + x1, y - 6.35 * mm)], outline='blue' if q else 'black')
for m in (re.match(r"TEXT '([^']*)' R0 \(([-\d.]+) ([-\d.]+)\);", l) for l in L):
    if m: d.text(P(float(m.group(2)), float(m.group(3))), m.group(1), fill='red')
im.save(out)
