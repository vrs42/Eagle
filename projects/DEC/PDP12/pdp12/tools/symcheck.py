# symcheck.py - usage: symcheck.py <lib.lbr> <symbol>: pin inner ends on their lines, connection points clear of symbol lines, stubs clear of bodies
# every pin: inner end on its own line; outer end (connection point) touching no symbol line;
# the first 7.62 mm of its stub (outward) crossing no symbol line or body box
import sys, xml.etree.ElementTree as ET
sys.path.insert(0,'/home/claude/tools')
import bs2eagle as B
r=ET.parse(sys.argv[1]).getroot(); sym=[s for s in r.iter('symbol') if s.get('name')==sys.argv[2]][0]
L={'short':2.54,'middle':5.08}
segs=[(float(w.get('x1')),float(w.get('y1')),float(w.get('x2')),float(w.get('y2'))) for w in sym.iter('wire') if not w.get('curve')]
def on(px,py,s):
    x1,y1,x2,y2=s
    if abs(x1-x2)<1e-6: return abs(px-x1)<1e-3 and min(y1,y2)-1e-3<=py<=max(y1,y2)+1e-3
    if abs(y1-y2)<1e-6: return abs(py-y1)<1e-3 and min(x1,x2)-1e-3<=px<=max(x1,x2)+1e-3
    return False
rot={'R0':(1,0),'R90':(0,1),'R180':(-1,0),'R270':(0,-1)}
bx=B.sym_boxes(sym); bad=[]
for p in sym.iter('pin'):
    dx,dy=rot[p.get('rot','R0')]; l=L[p.get('length')]
    ox,oy=float(p.get('x')),float(p.get('y')); ix,iy=ox+dx*l,oy+dy*l
    if not any(on(ix,iy,s) for s in segs): bad.append((p.get('name'),'inner end loose'))
    if any(on(ox,oy,s) for s in segs): bad.append((p.get('name'),'connection point on a symbol line'))
    a,b=(ox,oy),(ox-dx*7.62,oy-dy*7.62)
    if any(B.seg_hits_box(a,b,(q[0]-1,q[1]-1,q[2]+1,q[3]+1)) for q in bx): bad.append((p.get('name'),'stub hits a body'))
print(len(list(sym.iter('pin'))),'pins;',bad or 'all clear')
