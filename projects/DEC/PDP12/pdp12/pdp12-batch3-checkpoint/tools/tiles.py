import sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src); W, H = im.size
cols = [(0, 0.36), (0.30, 0.66), (0.60, 1.0)]; rows = [(0, 0.55), (0.45, 1.0)]
for ci, (a, b) in enumerate(cols):
    for ri, (c, d) in enumerate(rows):
        t = im.crop((int(a * W), int(c * H), int(b * W), int(d * H)))
        if t.width > 2000:
            t = t.resize((2000, int(t.height * 2000 / t.width)))
        t.save(f'{out}-z{ri}{ci}.png')
im.resize((W // 3, H // 3)).save(f'{out}-ov.png')
print(W, H)
