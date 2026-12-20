#!/usr/bin/env python3
"""schrender.py - quick PNG/PDF preview of an Eagle 6 .sch sheet (no Eagle needed)"""
import sys, math
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Arc

PINLEN = {'point': 0, 'short': 2.54, 'middle': 5.08, 'long': 7.62, None: 7.62}
ROTD = {None: 0, 'R0': 0, 'R90': 90, 'R180': 180, 'R270': 270}

def rot(x, y, deg):
    r = math.radians(deg)
    return x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)

def arc_pts(x1, y1, x2, y2, curve, n=24):
    a = math.radians(curve)
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    r = d / 2 / math.sin(a / 2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    h = r * math.cos(a / 2)
    cx, cy = mx - h * dy / d, my + h * dx / d
    t0 = math.atan2(y1 - cy, x1 - cx)
    return [(cx + abs(r) * math.cos(t0 + a * i / n), cy + abs(r) * math.sin(t0 + a * i / n)) for i in range(n + 1)]

def text(ax, s, x, y, size, deg=0, align=None, color='k'):
    ha, va = 'left', 'bottom'
    if align == 'center': ha, va = 'center', 'center'
    if deg == 180:
        ha = 'right' if ha == 'left' else ha
        va = 'top' if va == 'bottom' else va
        deg = 0
    ax.text(x, y, s, fontsize=size * 2.6, rotation=deg, ha=ha, va=va, family='monospace', color=color)

def main(path, out):
    root = ET.parse(path).getroot()
    sch = root.find('drawing/schematic')
    syms, gsym, pads = {}, {}, {}
    for lib in sch.iter('library'):
        for s in lib.iter('symbol'): syms[s.get('name')] = s
        for d in lib.iter('deviceset'):
            for g in d.iter('gate'): gsym[(d.get('name'), g.get('name'))] = g.get('symbol')
            for c in d.iter('connect'): pads[(d.get('name'), c.get('gate'), c.get('pin'))] = c.get('pad')
    parts = {p.get('name'): p for p in sch.iter('part')}
    xs = [float(w.get('x2')) for w in sch.find('sheets/sheet/plain').iter('wire')]
    K = max(xs) / (17 * 25.4) if xs else 1.0
    fig = plt.figure(figsize=(17 * K, 11 * K), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 17 * 25.4 * K); ax.set_ylim(0, 11 * 25.4 * K)
    ax.set_aspect('equal'); ax.axis('off')
    sheet = sch.find('sheets/sheet')
    for w in sheet.find('plain').iter('wire'):
        ax.plot([float(w.get('x1')), float(w.get('x2'))], [float(w.get('y1')), float(w.get('y2'))], 'k-', lw=0.8)
    for t in sheet.find('plain').iter('text'):
        text(ax, t.text, float(t.get('x')), float(t.get('y')), float(t.get('size')), align=t.get('align'))
    for i in sheet.iter('instance'):
        p = parts[i.get('part')]; ds = p.get('deviceset')
        s = syms[gsym[(ds, i.get('gate'))]]
        ir = i.get('rot') or 'R0'
        mir = ir.startswith('M')                 # mirrored instance: flip left-right, then rotate
        x0, y0, deg = float(i.get('x')), float(i.get('y')), ROTD[ir.lstrip('M')]
        def T(x, y):                             # Eagle's MRnn: rotate, then flip left-right
            rx, ry = rot(x, y, deg)
            return (x0 - rx if mir else x0 + rx), y0 + ry
        for w in s.iter('wire'):
            x1, y1, x2, y2 = (float(w.get(k)) for k in ('x1', 'y1', 'x2', 'y2'))
            pts = arc_pts(x1, y1, x2, y2, float(w.get('curve'))) if w.get('curve') else [(x1, y1), (x2, y2)]
            pts = [T(*q) for q in pts]
            ax.plot([q[0] for q in pts], [q[1] for q in pts], 'k-', lw=1)
        for c in s.iter('circle'):
            cx, cy = T(float(c.get('x')), float(c.get('y')))
            ax.add_patch(Circle((cx, cy), float(c.get('radius')), fill=False, lw=1))
        for t in s.iter('text'):
            tx, ty = T(float(t.get('x')), float(t.get('y')))
            v = t.text
            if v.lower() == '>part' or v.lower() == '>name': v = i.get('part')
            elif v.lower() == '>value': v = p.get('value')
            elif v.startswith('>'): continue
            text(ax, v, tx, ty, float(t.get('size')))
        for pin in s.iter('pin'):
            px, py = float(pin.get('x')), float(pin.get('y'))
            pr = ROTD[pin.get('rot')]
            pd = (180 - (pr + deg)) if mir else pr + deg
            L = PINLEN[pin.get('length')]
            a = T(px, py)
            b = (a[0] + L * math.cos(math.radians(pd)), a[1] + L * math.sin(math.radians(pd)))
            if pin.get('function') == 'dot' and L:
                r = 0.9
                bx, by = b[0] - 2 * r * math.cos(math.radians(pd)), b[1] - 2 * r * math.sin(math.radians(pd))
                ax.plot([a[0], bx], [a[1], by], 'k-', lw=1)
                ax.add_patch(Circle(((bx + b[0]) / 2, (by + b[1]) / 2), r, fill=False, lw=1))
            elif L:
                ax.plot([a[0], b[0]], [a[1], b[1]], 'k-', lw=1)
            if pin.get('visible') in ('pad', 'both') and L:
                pad = pads.get((ds, i.get('gate'), pin.get('name')), '?')
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                ax.text(mx, my + 0.4, pad, fontsize=1.27 * 2.6, ha='center', va='bottom', family='monospace', color='#444')
    for net in sheet.iter('net'):
        for seg in net.iter('segment'):
            for w in seg.iter('wire'):
                ax.plot([float(w.get('x1')), float(w.get('x2'))], [float(w.get('y1')), float(w.get('y2'))], '-', color='#0a6', lw=1)
            for j in seg.iter('junction'):
                ax.add_patch(Circle((float(j.get('x')), float(j.get('y'))), 0.6, color='#0a6'))
            for lb in seg.iter('label'):
                r = lb.get('rot') or 'R0'
                x, y = float(lb.get('x')), float(lb.get('y'))
                name = net.get('name').replace('_', ' ')
                if r in ('R90', 'R270'):           # vertical: reads upward; R270 is flipped by Eagle
                    up = r == 'R90'
                    ax.text(x - 0.3 if up else x + 0.3, y + 0.6 if up else y - 0.6, name,
                            fontsize=float(lb.get('size')) * 2.6, rotation=90, family='monospace', color='#036',
                            ha='right' if up else 'left', va='bottom' if up else 'top')
                    continue
                deg = 180 if r == 'R180' else 0
                text(ax, name, x + (-0.6 if deg else 0.6), y + 0.3, float(lb.get('size')), deg, color='#036')
    fig.savefig(out)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
