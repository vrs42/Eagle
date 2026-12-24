# common grid writer for full EPM sheets: G = [(slot, gate, pins)], parts = {slot: module}
# gates are stacked down columns; a gate with many pins takes several grid rows
import math
def span(pins):
    n=pins.count('=')
    return 1 if n<=4 else 2 if n<=6 else math.ceil(n/3.5)
def write(path, sheet, title, src, G, parts, notes=(), cols=4, rows=11, x0=750, dx=1150, y0=280, dy=245):
    L=[f'# {src}','',f'SHEET {sheet} - "{title}"','SCALE 1.0','']
    for s in sorted(set(g[0] for g in G)): L.append(f'PART {s} {parts[s]}')
    L.append('')
    ymax=3050
    c=0; y=y0; out=[]
    for s,g,pins in G:
        h=span(pins)*dy
        x=x0+c*dx
        lim = 2550 if x>=3400 else ymax
        if y+h-dy>lim:
            c+=1; y=y0; x=x0+c*dx
        assert c<cols, (sheet,'too many gates')
        out.append(f'GATE {s} {g} @{x},{y+(span(pins)-1)*dy//2} {pins}')
        y+=h
    L+=out
    for n in notes: L.append(f'NOTE "{n}"')
    open(path,'w').write('\n'.join(L)+'\n')
