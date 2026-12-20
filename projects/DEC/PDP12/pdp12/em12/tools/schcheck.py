#!/usr/bin/env python3
"""schcheck.py - geometric sanity checks on an Eagle 6 .sch (single library, R0/R180 instances)

 * every pinref lands on a wire end of its own segment
 * every label sits on a wire of its segment
 * no wire end of one net touches (end or interior) a wire of another net
 * no collinear overlap between wires of different nets
 * no wire end lands on a pin of a different net
"""
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

def rot(x, y, r):
    if r and r.startswith('M'):              # Eagle's MRnn: rotate, then flip left-right
        x, y = rot(x, y, r[1:])
        return -x, y
    if r in (None, 'R0'): return x, y
    if r == 'R90': return -y, x
    if r == 'R180': return -x, -y
    if r == 'R270': return y, -x
    raise ValueError(r)

def main(path):
    root = ET.parse(path).getroot()
    sch = root.find('drawing/schematic')
    syms = {}
    for lib in sch.iter('library'):
        for s in lib.iter('symbol'):
            syms[s.get('name')] = {p.get('name'): (float(p.get('x')), float(p.get('y'))) for p in s.iter('pin')}
    gate_sym = {}
    for lib in sch.iter('library'):
        for d in lib.iter('deviceset'):
            for g in d.iter('gate'):
                gate_sym[(d.get('name'), g.get('name'))] = g.get('symbol')
    part_ds = {p.get('name'): p.get('deviceset') for p in sch.iter('part')}
    pinpos = {}
    seen_pos = {}
    for sh in sch.iter('sheet'):
        for i in sh.iter('instance'):
            sym = syms[gate_sym[(part_ds[i.get('part')], i.get('gate'))]]
            x0, y0 = float(i.get('x')), float(i.get('y'))
            for pn, (px, py) in sym.items():
                dx, dy = rot(px, py, i.get('rot'))
                pt = (round(x0 + dx, 3), round(y0 + dy, 3))
                pinpos[(i.get('part'), i.get('gate'), pn)] = pt
                seen_pos.setdefault(pt, []).append(f"{i.get('part')}.{i.get('gate')}.{pn}")
    errs = [f'pins on top of each other at {pt}: {", ".join(v)}' for pt, v in seen_pos.items() if len(v) > 1]
    wires = []          # (net, a, b)
    pin_net = {}
    for net in sch.iter('net'):
        n = net.get('name')
        for seg in net.iter('segment'):
            ws = [((round(float(w.get('x1')), 3), round(float(w.get('y1')), 3)),
                   (round(float(w.get('x2')), 3), round(float(w.get('y2')), 3))) for w in seg.iter('wire')]
            ends = {p for w in ws for p in w}
            for w in ws: wires.append((n, *w))
            for pr in seg.iter('pinref'):
                k = (pr.get('part'), pr.get('gate'), pr.get('pin'))
                pin_net[pinpos[k]] = n
                if pinpos[k] not in ends:
                    errs.append(f'{n}: pin {k} at {pinpos[k]} not at a wire end')
            for lb in seg.iter('label'):
                pt = (round(float(lb.get('x')), 3), round(float(lb.get('y')), 3))
                if not any(on(pt, a, b) for a, b in ws):
                    errs.append(f'{n}: label at {pt} not on a wire')
    for i, (n1, a1, b1) in enumerate(wires):
        for n2, a2, b2 in wires[i + 1:]:
            if n1 == n2: continue
            for p in (a1, b1):
                if on(p, a2, b2): errs.append(f'{n1} touches {n2} at {p}')
            for p in (a2, b2):
                if on(p, a1, b1): errs.append(f'{n2} touches {n1} at {p}')
            if overlap(a1, b1, a2, b2): errs.append(f'{n1} overlaps {n2} along {a1}-{b1}')
        for p in (a1, b1):
            if p in pin_net and pin_net[p] != n1:
                errs.append(f'{n1} wire end on pin of {pin_net[p]} at {p}')
    # pins of unconnected gates lying on wires
    for k, p in pinpos.items():
        if p in pin_net: continue
        for n, a, b in wires:
            if on(p, a, b): errs.append(f'unconnected pin {k} lies on wire of {n}')
    errs = sorted(set(errs))
    print(f'{path}: {len(wires)} wires, {len(pin_net)} connected pins, {len(errs)} problems')
    for e in errs: print('  ' + e)
    return 1 if errs else 0

def on(p, a, b):
    if a[0] == b[0] == p[0]: return min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    if a[1] == b[1] == p[1]: return min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
    return False

def overlap(a1, b1, a2, b2):
    if a1[0] == b1[0] == a2[0] == b2[0]:
        lo, hi = max(min(a1[1], b1[1]), min(a2[1], b2[1])), min(max(a1[1], b1[1]), max(a2[1], b2[1]))
        return hi > lo
    if a1[1] == b1[1] == a2[1] == b2[1]:
        lo, hi = max(min(a1[0], b1[0]), min(a2[0], b2[0])), min(max(a1[0], b1[0]), max(a2[0], b2[0]))
        return hi > lo
    return False

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
