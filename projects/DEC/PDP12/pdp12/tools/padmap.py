#!/usr/bin/env python3
"""Print gate -> pin:pad maps for devicesets in a library.  usage: padmap.py lib DEV..."""
import sys, xml.etree.ElementTree as ET
r = ET.parse(sys.argv[1]).getroot()
syms = {s.get('name'): {p.get('name'): p.get('direction') for p in s.iter('pin')} for s in r.iter('symbol')}
for ds in r.iter('deviceset'):
    if ds.get('name') not in sys.argv[2:]:
        continue
    gs = {g.get('name'): (g.get('symbol'), g.get('addlevel')) for g in ds.find('gates')}
    m = {}
    for c in ds.find('devices')[0].iter('connect'):
        m.setdefault(c.get('gate'), []).append((c.get('pin'), c.get('pad'), syms[gs[c.get('gate')][0]][c.get('pin')]))
    print(ds.get('name'))
    for g, (sym, al) in gs.items():
        if sym in ('POWER', 'T1GND'): continue
        pins = m.get(g, [])
        print(f"  {g:5s} {sym:14s} {al or '':8s} " + ' '.join(f"{pad}{'>' if d=='out' else ''}({p})" if p != pad else f"{pad}{'>' if d=='out' else ''}" for p, pad, d in pins))
