# M178 block helper: sels = [SEL7..SEL0] (print columns left->right), data[col][row] rows top->bottom = G$6..G$1,
# outs = [G$6..G$1]
import re,xml.etree.ElementTree as ET
lib=ET.parse('/home/claude/lbrnew/dec-m.lbr').getroot()
ds=[d for d in lib.iter('deviceset') if d.get('name')=='M178'][0]
pad={}
for c in ds.iter('connect'): pad[(c.get('gate'),c.get('pin'))]=c.get('pad')
def q(s): return s if s in('GND','NC','VCC') or s.startswith('$') else f'"{s}"'
def block(slot,sels,data,outs,x0,y0,dx=1050,dy=720):
    L=[f'PART {slot} M178']
    pos={1:(0,0),2:(1,0),3:(2,0),4:(0,1),5:(1,1),6:(2,1)}
    for g in range(1,7):
        r=6-g  # row index on print
        a=[]
        if g==1:
            for k in range(8): a.append(f'{pad[("G$1",f"SEL{k}")]}={q(sels[7-k])}')
        for k in range(8): a.append(f'{pad[(f"G${g}",f"D{k}")]}={q(data[7-k][r])}')
        a.append(f'{pad[(f"G${g}","OUT")]}={q(outs[r])}')
        px,py=pos[g]
        L.append(f'GATE {slot} G${g} @{x0+px*dx},{y0+py*dy} '+' '.join(a))
    return L
