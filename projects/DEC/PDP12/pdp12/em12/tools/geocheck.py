#!/usr/bin/env python3
"""geocheck.py - Eagle ERC geometry warnings, per sheet

usage: geocheck.py <file.sch> ...

  OVERLAP   a wire of net A runs over (or ends on) the connection point of a pin that is not on net A
  JUNCTION  three or more wire ends meet, or a wire end lands inside another wire of the same net, with no junction dot
  CLOSE     a wire end that is near (under 1 grid step) a pin or wire of another net, or of its own net without touching it
  LABEL     a gate's >Part/>Value label overlapping another gate's label or body (text size estimated from the vector font)
  FRAME     a gate body, gate text or net label reaching outside the drawing frame's inner border
"""
import sys, math
import xml.etree.ElementTree as ET
from collections import defaultdict

EPS = 1e-3


def rot(x, y, r):
    r = r or 'R0'
    if r.startswith('M'):                    # Eagle's MRnn: rotate, then flip left-right
        x, y = rot(x, y, r[1:])
        return -x, y
    a = math.radians(float(r[1:] or 0))
    c, s = round(math.cos(a)), round(math.sin(a))
    return x * c - y * s, x * s + y * c


def on_seg(p, a, b):
    if abs(a[0] - b[0]) < EPS and abs(p[0] - a[0]) < EPS:
        return min(a[1], b[1]) - EPS <= p[1] <= max(a[1], b[1]) + EPS
    if abs(a[1] - b[1]) < EPS and abs(p[1] - a[1]) < EPS:
        return min(a[0], b[0]) - EPS <= p[0] <= max(a[0], b[0]) + EPS
    # general segment
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    if d < EPS:
        return math.hypot(p[0] - a[0], p[1] - a[1]) < EPS
    cross = abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / d
    t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / d / d
    return cross < EPS and -EPS <= t <= 1 + EPS


def cross(a, b, c, d):
    bx = lambda p, q: (min(p[0], q[0]) - EPS, min(p[1], q[1]) - EPS, max(p[0], q[0]) + EPS, max(p[1], q[1]) + EPS)
    x1, y1, x2, y2 = bx(a, b); u1, v1, u2, v2 = bx(c, d)
    return not (x2 < u1 or u2 < x1 or y2 < v1 or v2 < y1)


def same(p, q):
    return abs(p[0] - q[0]) < EPS and abs(p[1] - q[1]) < EPS


CHAR_W = 0.85                                     # vector font: character advance as a fraction of the text size


def text_box(x, y, size, r, n):
    """bounding box of n characters of text anchored bottom-left at (x, y), rotated by r (sheet coordinates)"""
    w, h = n * size * CHAR_W, size
    pts = [rot(cx, cy, r) for cx, cy in ((0, 0), (w, 0), (0, h), (w, h))]
    return (x + min(p[0] for p in pts), y + min(p[1] for p in pts), x + max(p[0] for p in pts), y + max(p[1] for p in pts))


def boxes_meet(a, b, slack=0.15):
    return not (a[2] - slack <= b[0] or b[2] - slack <= a[0] or a[3] - slack <= b[1] or b[3] - slack <= a[1])


def add_rot(a, b):
    mir = (b or '').startswith('M')
    a, b = (a or 'R0').lstrip('M'), (b or 'R0').lstrip('M')
    t = (int(float(a[1:] or 0)) + int(float(b[1:] or 0))) % 360
    return 'R%d' % (((180 - t) % 360) if mir else t)


def check(path):
    r = ET.parse(path).getroot()
    sch = r.find('drawing/schematic')
    syms, dsets = {}, {}
    for lib in sch.find('libraries'):
        for s in lib.iter('symbol'):
            syms[(lib.get('name'), s.get('name'))] = s
        for d in lib.iter('deviceset'):
            dsets[(lib.get('name'), d.get('name'))] = d
    parts = {p.get('name'): (p.get('library'), p.get('deviceset')) for p in sch.find('parts')}
    out = []
    for si, sh in enumerate(sch.find('sheets'), 1):
        pins = {}                                  # (part, gate, pin) -> point
        plines = []                                # (a, b, key): pin line from connection point to body
        for inst in sh.find('instances'):
            ln, dn = parts[inst.get('part')]
            g = next(x for x in dsets[(ln, dn)].iter('gate') if x.get('name') == inst.get('gate'))
            for p in syms[(ln, g.get('symbol'))].iter('pin'):
                if (p.get('direction') or 'io') == 'pwr':
                    continue
                dx, dy = rot(float(p.get('x')), float(p.get('y')), inst.get('rot'))
                key = (inst.get('part'), inst.get('gate'), p.get('name'))
                pins[key] = (float(inst.get('x')) + dx, float(inst.get('y')) + dy)
                L = {'point': 0, 'short': 2.54, 'middle': 5.08, 'long': 7.62}.get(p.get('length') or 'long', 7.62)
                ang = math.radians(float((p.get('rot') or 'R0').lstrip('M')[1:] or 0))
                ex, ey = rot(float(p.get('x')) + L * round(math.cos(ang)), float(p.get('y')) + L * round(math.sin(ang)), inst.get('rot'))
                if L:
                    plines.append((pins[key], (float(inst.get('x')) + ex, float(inst.get('y')) + ey), key))
        # gate labels and bodies, for LABEL
        labels, bodies = [], []                    # (instance key, text, box) / (instance key, box)
        pvals = {p.get('name'): p.get('value') or p.get('deviceset') for p in sch.find('parts')}
        for inst in sh.find('instances'):
            ln, dn = parts[inst.get('part')]
            g = next(x for x in dsets[(ln, dn)].iter('gate') if x.get('name') == inst.get('gate'))
            sym = syms[(ln, g.get('symbol'))]
            ix, iy, ir = float(inst.get('x')), float(inst.get('y')), inst.get('rot')
            ikey = (inst.get('part'), inst.get('gate'))
            smashed = {a.get('name'): a for a in inst.findall('attribute')}
            xs, ys = [], []
            for w in sym.findall('wire'):
                for px, py in ((w.get('x1'), w.get('y1')), (w.get('x2'), w.get('y2'))):
                    dx, dy = rot(float(px), float(py), ir)
                    xs.append(ix + dx); ys.append(iy + dy)
            for t in sym.findall('text'):
                txt = (t.text or '').strip()
                size = float(t.get('size'))
                kind = {'>PART': 'NAME', '>NAME': 'NAME', '>VALUE': 'VALUE'}.get(txt.upper())
                if kind and kind in smashed:
                    a = smashed[kind]
                    box = text_box(float(a.get('x')), float(a.get('y')), float(a.get('size') or size), a.get('rot'),
                                   len(inst.get('part') if kind == 'NAME' else pvals[inst.get('part')]))
                else:
                    dx, dy = rot(float(t.get('x')), float(t.get('y')), ir)
                    n = len(inst.get('part')) if kind == 'NAME' else len(pvals[inst.get('part')]) if kind else len(txt)
                    box = text_box(ix + dx, iy + dy, size, add_rot(t.get('rot'), ir), n)
                if kind:
                    labels.append((ikey, txt, box))
                else:
                    xs += [box[0], box[2]]; ys += [box[1], box[3]]
            if xs:
                bodies.append((ikey, (min(xs), min(ys), max(xs), max(ys))))
        for i_, (k, txt, box) in enumerate(labels):
            for k2, txt2, box2 in labels[i_ + 1:]:
                if k2 != k and boxes_meet(box, box2):
                    out.append((si, 'LABEL', '-', f'{k[0]} {k[1]} {txt} overlaps {k2[0]} {k2[1]} {txt2}'))
            for k2, box2 in bodies:
                if k2 != k and boxes_meet(box, box2):
                    out.append((si, 'LABEL', '-', f'{k[0]} {k[1]} {txt} overlaps the body of {k2[0]} {k2[1]}'))
        # FRAME: the inner border is the second-outermost long line on each side
        pl = sh.find('plain')
        hs, vs = [], []
        for w in (pl.iter('wire') if pl is not None else []):
            x1, y1, x2, y2 = (float(w.get(k)) for k in ('x1', 'y1', 'x2', 'y2'))
            if y1 == y2 and abs(x2 - x1) > 200: hs.append(y1)
            if x1 == x2 and abs(y2 - y1) > 150: vs.append(x1)
        hs, vs = sorted(set(hs)), sorted(set(vs))
        if len(hs) >= 4 and len(vs) >= 4:
            fx0, fx1, fy0, fy1 = vs[1], vs[-2], hs[1], hs[-2]
            def outside(b):
                return b[0] < fx0 - 0.1 or b[2] > fx1 + 0.1 or b[1] < fy0 - 0.1 or b[3] > fy1 + 0.1
            for k, txt, box in labels:
                if outside(box):
                    out.append((si, 'FRAME', '-', f'{k[0]} {k[1]} {txt} reaches outside the frame'))
            for k, box in bodies:
                if outside(box):
                    out.append((si, 'FRAME', '-', f'{k[0]} {k[1]} body reaches outside the frame'))
            for net in sh.find('nets'):
                for lb in net.iter('label'):
                    size = float(lb.get('size') or 1.778)
                    box = text_box(float(lb.get('x')), float(lb.get('y')), size, lb.get('rot'), len(net.get('name')))
                    if outside(box):
                        out.append((si, 'FRAME', net.get('name'), f'label at ({lb.get("x")}, {lb.get("y")}) reaches outside the frame'))
        wires = []                                 # (net, a, b)
        netpins = defaultdict(set)
        junc = defaultdict(list)
        for net in sh.find('nets'):
            n = net.get('name')
            for seg in net.findall('segment'):
                for pr in seg.findall('pinref'):
                    netpins[n].add((pr.get('part'), pr.get('gate'), pr.get('pin')))
                for w in seg.findall('wire'):
                    wires.append((n, (float(w.get('x1')), float(w.get('y1'))), (float(w.get('x2')), float(w.get('y2')))))
                for j in seg.findall('junction'):
                    junc[n].append((float(j.get('x')), float(j.get('y'))))
        # OVERLAP
        seen = set()
        for k, pt in pins.items():
            for n, a, b in wires:
                if k in netpins[n]:
                    continue
                if on_seg(pt, a, b) and (n, k) not in seen:
                    seen.add((n, k))
                    out.append((si, 'OVERLAP', n, f'{k[0]} {k[1]}.{k[2]} at ({pt[0]:.2f},{pt[1]:.2f})'))
        # PINS: a pin's connection point on another gate's pin line, or two pin lines overlapping (Eagle: "pins overlap")
        for i_, (pa, pb, k) in enumerate(plines):
            for pc, pd, k2 in plines[i_ + 1:]:
                if k[:2] == k2[:2]:
                    continue
                if on_seg(pc, pa, pb) or on_seg(pa, pc, pd) or (cross(pa, pb, pc, pd) and
                        ((abs(pa[0] - pb[0]) < EPS) == (abs(pc[0] - pd[0]) < EPS))):
                    out.append((si, 'PINS', '-', f'{k[0]} {k[1]}.{k[2]} and {k2[0]} {k2[1]}.{k2[2]}'))
        # PINLINE: a wire crossing or running along the line of a pin that is not on its net
        for n, a, b in wires:
            for pa, pb, k in plines:
                if k in netpins[n]:
                    continue
                if cross(a, b, pa, pb):
                    out.append((si, 'PINLINE', n, f'crosses {k[0]} {k[1]}.{k[2]}'))
        # JUNCTION
        by_net = defaultdict(list)
        for n, a, b in wires:
            by_net[n].append((a, b))
        for n, ws in by_net.items():
            ends = [e for w in ws for e in w]
            pts = []
            for e in ends:
                if not any(same(e, q) for q in pts):
                    pts.append(e)
            for e in pts:
                cnt = sum(1 for q in ends if same(q, e))
                inside = [w for w in ws if on_seg(e, *w) and not same(e, w[0]) and not same(e, w[1])]
                pin_here = any(same(e, pins[k]) for k in netpins[n] if k in pins)
                need = cnt + (2 * len(inside)) + (1 if pin_here else 0) >= 3
                if need and not any(same(e, j) for j in junc[n]):
                    out.append((si, 'JUNCTION', n, f'at ({e[0]:.2f},{e[1]:.2f}) ends={cnt} inside={len(inside)} pin={pin_here}'))
        # CLOSE
        for n, a, b in wires:
            for e in (a, b):
                ends_here = sum(1 for _, p, q in wires if same(p, e) or same(q, e))
                if ends_here > 1 or any(same(e, pins[k]) for k in netpins[n] if k in pins):
                    continue
                for k, pt in pins.items():
                    d = math.hypot(pt[0] - e[0], pt[1] - e[1])
                    if EPS < d < 2.5:
                        out.append((si, 'CLOSE', n, f'end ({e[0]:.2f},{e[1]:.2f}) is {d:.2f} mm from {k[0]} {k[1]}.{k[2]}'))
                for n2, p, q in wires:
                    if (p, q) == (a, b):
                        continue
                    if on_seg(e, p, q):
                        continue
                    for o in (p, q):
                        d = math.hypot(o[0] - e[0], o[1] - e[1])
                        if EPS < d < 1.0:
                            out.append((si, 'CLOSE', n, f'end ({e[0]:.2f},{e[1]:.2f}) is {d:.2f} mm from a wire end of {n2}'))
    return out


if __name__ == '__main__':
    tot = defaultdict(int)
    for f in sys.argv[1:]:
        for si, kind, n, what in check(f):
            tot[kind] += 1
            print(f'{f.split("/")[-1]} s{si} {kind:8s} {n}: {what}')
    print(dict(tot))
