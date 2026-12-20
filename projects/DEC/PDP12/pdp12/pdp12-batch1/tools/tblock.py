import sys, subprocess, re, os
from PIL import Image
pdf, page, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
subprocess.run(['pdftoppm', '-r', '200', '-gray', '-png', '-f', str(page), '-l', str(page), pdf, f'{out}/p'], check=True)
fn = [f for f in os.listdir(out) if f.startswith('p-')][0]
im = Image.open(f'{out}/{fn}'); os.remove(f'{out}/{fn}')
W, H = im.size
if H > W:                       # portrait pages: rotate so the title block is bottom right
    im = im.rotate(90, expand=True); W, H = im.size
crop = im.crop((int(W * .68), int(H * .74), int(W * .99), int(H * .97)))
crop.save(f'{out}/tb-{page:03d}.png')
txt = subprocess.run(['tesseract', f'{out}/tb-{page:03d}.png', '-', '--psm', '6'], capture_output=True, text=True).stdout
print(txt)
