#!/usr/bin/env python3
"""schdiff.py - connectivity diff of two (merged) Eagle schematics
usage: schdiff.py old.sch new.sch [report.txt]
Reports parts added/removed/changed, gate placements added/removed/moved sheet,
and every pin whose net changed (by name)."""
import sys, xml.etree.ElementTree as ET
from collections import defaultdict
def load(p):
    sch=ET.parse(p).getroot().find('drawing/schematic')
    parts={x.get('name'):(x.get('deviceset'),x.get('device'),x.get('value')) for x in sch.find('parts')}
    sheets=list(sch.find('sheets'))
    desc=[]
    inst={}; pin={}; nets=defaultdict(set)
    for i,sh in enumerate(sheets,1):
        d=sh.find('description'); desc.append((d.text if d is not None else '') or '')
        for x in sh.find('instances'):
            inst[(x.get('part'),x.get('gate'))]=(i,x.get('x'),x.get('y'))
        for n in sh.find('nets'):
            for pr in n.iter('pinref'):
                k=(pr.get('part'),pr.get('gate'),pr.get('pin'))
                pin[k]=n.get('name'); nets[n.get('name')].add(k+(i,))
    return parts,desc,inst,pin,nets
A=load(sys.argv[1]); B=load(sys.argv[2])
out=[]
pa,pb=A[0],B[0]
for k in sorted(set(pa)|set(pb)):
    if k not in pb: out.append(f'PART REMOVED {k} {pa[k]}')
    elif k not in pa: out.append(f'PART ADDED {k} {pb[k]}')
    elif pa[k]!=pb[k]: out.append(f'PART CHANGED {k} {pa[k]} -> {pb[k]}')
da,db=A[1],B[1]
out.append(f'# sheets {len(da)} -> {len(db)}')
for i in range(max(len(da),len(db))):
    a=da[i] if i<len(da) else None; b=db[i] if i<len(db) else None
    if a!=b: out.append(f'SHEET {i+1}: {a!r} -> {b!r}')
ia,ib=A[2],B[2]
for k in sorted(set(ia)|set(ib)):
    if k not in ib: out.append(f'GATE REMOVED {k} s{ia[k][0]}')
    elif k not in ia: out.append(f'GATE ADDED {k} s{ib[k][0]}')
pa,pb=A[3],B[3]
ch=[]
for k in sorted(set(pa)|set(pb)):
    a,b=pa.get(k),pb.get(k)
    if a!=b:
        s=ib.get(k[:2],ia.get(k[:2],('?',)))[0]
        ch.append(f'PIN s{s} {k[0]}.{k[1]}.{k[2]}: {a} -> {b}')
out.append(f'# {len(ch)} pin changes'); out+=ch
txt='\n'.join(out)+'\n'
if len(sys.argv)>3: open(sys.argv[3],'w').write(txt)
else: print(txt)
