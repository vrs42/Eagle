#!/usr/bin/env python3
"""approvals.py - carry Eagle ERC approvals (<errors><approved hash=.../>) between master builds

usage:
  approvals.py extract <eagle-saved.sch> <approvals.tsv>
      Read the approvals Eagle saved, and record for each one what it points at:
      sheet name, part, gate, instance position. Replaces approvals.tsv: every master
      built with apply carries all approvals, so the Eagle-saved file is the full set
      (an approval removed in Eagle stays removed).
  approvals.py apply <master.sch> <approvals.tsv> <out.sch> [report.txt]
      Re-anchor every approval on the new master: the sheet is found by name, the
      instance by part+gate. If the instance moved, the coordinate moves by the same
      amount; the sheet number is rewritten. Approvals whose sheet, part or gate is gone
      are dropped (reported). Approvals whose condition no longer holds are dropped too
      (reported as resolved), so Eagle's list stays clean.

The "hash" is plain text: code,sheet,x,y,name,name2,...  Codes seen so far:
  101 unconnected pin (any direction; partgate,pin)
  106 only one pin on net   (net, at a pin)        114 unconnected pin of an unplaced gate (part,gate,pin)
  202 unconnected input pin (partgate,pin)         206 multiple drivers (net, one entry per driver pin)
  209 only input pins on net (net, one per pin)
"""
import sys, os, re, math
import xml.etree.ElementTree as ET
from collections import defaultdict

FIELDS = ['hash', 'code', 'sheet', 'part', 'gate', 'pin', 'net', 'ix', 'iy']


def rot(x, y, r):
    m = r.startswith('M')
    r = r.lstrip('MS') or 'R0'
    a = float(r[1:]) if r[1:] else 0.0
    if m:
        x = -x
    c, s = round(math.cos(math.radians(a))), round(math.sin(math.radians(a)))
    return x * c - y * s, x * s + y * c


class Master:
    def __init__(self, path):
        self.tree = ET.parse(path)
        sch = self.tree.getroot().find('drawing/schematic')
        self.sch = sch
        syms, gsym, gpins = {}, {}, {}
        for lib in sch.find('libraries'):
            for s in lib.iter('symbol'):
                syms[(lib.get('name'), s.get('name'))] = s
            for d in lib.iter('deviceset'):
                for g in d.iter('gate'):
                    gsym[(lib.get('name'), d.get('name'), g.get('name'))] = g.get('symbol')
        self.parts = {p.get('name'): (p.get('library'), p.get('deviceset')) for p in sch.find('parts')}
        self.sheets = list(sch.find('sheets'))
        self.name = []                       # sheet index (1-based) -> short name
        self.inst = {}                       # (sheet, part, gate) -> (x, y)
        self.pinat = {}                      # (sheet, x, y) -> [(part, gate, pin)]
        self.pinpos = {}                     # (sheet, part, gate, pin) -> (x, y)
        self.netof = {}                      # (sheet, part, gate, pin) -> net
        self.netpins = defaultdict(list)     # net -> [(sheet, part, gate, pin)]
        self.pindir = {}                     # (part, gate, pin) -> direction
        for i, sh in enumerate(self.sheets, 1):
            d = sh.find('description')
            t = (d.text if d is not None else '') or f'sheet{i}'
            m = re.search(r'\(([A-Z0-9]+-[A-Z0-9]+-[A-Z0-9]+) rev', t)
            self.name.append(m.group(1) if m else t.strip())
            for n in sh.find('nets'):
                for pr in n.iter('pinref'):
                    k = (i, pr.get('part'), pr.get('gate'), pr.get('pin'))
                    self.netof[k] = n.get('name')
                    self.netpins[n.get('name')].append(k)
            for ins in sh.find('instances'):
                p, g = ins.get('part'), ins.get('gate')
                x, y = float(ins.get('x')), float(ins.get('y'))
                self.inst[(i, p, g)] = (x, y)
                ln, dn = self.parts[p]
                sym = syms.get((ln, gsym.get((ln, dn, g))))
                if sym is None:
                    continue
                for pn in sym.iter('pin'):
                    dx, dy = rot(float(pn.get('x')), float(pn.get('y')), ins.get('rot') or 'R0')
                    pos = (round(x + dx, 3), round(y + dy, 3))
                    self.pinpos[(i, p, g, pn.get('name'))] = pos
                    self.pinat.setdefault((i,) + pos, []).append((p, g, pn.get('name')))
                    self.pindir[(p, g, pn.get('name'))] = pn.get('direction') or 'io'
        self.byname = {n: i for i, n in enumerate(self.name, 1)}

    def write(self, path):
        body = ET.tostring(self.tree.getroot(), encoding='unicode')
        open(path, 'w', encoding='utf-8').write('<?xml version="1.0" encoding="utf-8"?>\n'
                                                '<!DOCTYPE eagle SYSTEM "eagle.dtd">\n' + body + '\n')


def fmt(v):
    s = f'{v:.4f}'.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def extract(src, tsv):
    M = Master(src)
    rows = {}
    err = M.sch.find('errors')
    new = miss = 0
    for a in (err if err is not None else []):
        h = a.get('hash')
        f = h.split(',')
        code, s, x, y = f[0], int(f[1]), round(float(f[2]), 3), round(float(f[3]), 3)
        part = gate = pin = net = ''
        if code == '114':                       # part, gate, pin of an unplaced gate; anchor = nearest instance of the part
            part, gate, pin = f[4], f[5], f[6]
            cands = [(k, v) for k, v in M.inst.items() if k[0] == s and k[1] == part]
            if not cands:
                miss += 1
                continue
            (_, _, ag), (ix, iy) = min(cands, key=lambda kv: (kv[1][0] - x) ** 2 + (kv[1][1] - y) ** 2)
            agate = ag
        else:
            hit = M.pinat.get((s, x, y), [])
            if code in ('101', '202'):          # f[4] is part+gate run together, f[5] the pin
                hit = [h_ for h_ in hit if f[4] in (h_[0] + h_[1], h_[0]) and h_[2] == f[5]] or hit
            else:
                net = f[4]
                hit = [h_ for h_ in hit if M.netof.get((s,) + h_) == net] or hit
            if not hit:
                miss += 1
                print('cannot anchor', h, file=sys.stderr)
                continue
            part, agate, pin = hit[0]
            gate = agate
            ix, iy = M.inst[(s, part, agate)]
        r = dict(hash=h, code=code, sheet=M.name[s - 1], part=part, gate=gate, pin=pin, net=net,
                 ix=fmt(ix), iy=fmt(iy))
        r['agate'] = agate
        if h not in rows:
            new += 1
        rows[h] = r
    with open(tsv, 'w') as o:
        o.write('# Eagle ERC approvals, anchored for approvals.py apply\n#' + '\t'.join(FIELDS) + '\tanchor-gate\n')
        for h in sorted(rows, key=lambda k: (rows[k]['sheet'], rows[k]['code'], k)):
            r = rows[h]
            o.write('\t'.join(r.get(k, '') for k in FIELDS) + '\t' + r.get('agate', r['gate']) + '\n')
    print(f'{len(rows)} approvals in {tsv} ({new} new, {miss} could not be anchored)')


def still_holds(M, code, s, part, gate, pin, net):
    """does the condition behind the approval still exist on the new master?"""
    if code == '114':
        return (s, part, gate) not in M.inst          # gate still unplaced
    k = (s, part, gate, pin)
    if code in ('101', '202'):
        return k in M.pinpos and k not in M.netof
    if code in ('106', '206', '209'):
        if M.netof.get(k) != net:
            return False
        ps = M.netpins[net]
        if code == '106':
            return len(ps) == 1
        dirs = [M.pindir.get(p[1:]) for p in ps]
        if code == '206':
            return sum(d in ('out', 'hiz') for d in dirs) > 1
        if code == '209':
            return all(d == 'in' for d in dirs)
    return True


def apply(master, tsv, out, rep=None):
    M = Master(master)
    lines = []
    keep, moved, gone, solved = [], [], [], []
    for l in open(tsv):
        if l.startswith('#') or not l.strip():
            continue
        v = l.rstrip('\n').split('\t')
        r = dict(zip(FIELDS + ['agate'], v))
        f = r['hash'].split(',')
        s = M.byname.get(r['sheet'])
        anchor = (s, r['part'], r['agate'] or r['gate'])
        if s is None or anchor not in M.inst:
            gone.append(r)
            continue
        if not still_holds(M, r['code'], s, r['part'], r['gate'], r['pin'], r['net']):
            solved.append(r)
            continue
        nx, ny = M.inst[anchor]
        dx, dy = nx - float(r['ix']), ny - float(r['iy'])
        f[1] = str(s)
        if abs(dx) > 1e-6 or abs(dy) > 1e-6:
            f[2], f[3] = fmt(float(f[2]) + dx), fmt(float(f[3]) + dy)
            moved.append(r)
        h = ','.join(f)
        if h not in keep:
            keep.append(h)
    err = M.sch.find('errors')
    if err is None:
        err = ET.SubElement(M.sch, 'errors')
    for a in list(err):
        err.remove(a)
    for h in keep:
        ET.SubElement(err, 'approved', hash=h)
    M.write(out)
    txt = [f'# approvals applied to {out}: {len(keep)} kept ({len(moved)} re-anchored), '
           f'{len(solved)} dropped as resolved, {len(gone)} dropped (sheet/part/gate gone)']
    for t, L in (('RESOLVED (no longer an ERC item)', solved), ('RE-ANCHORED (moved)', moved), ('GONE', gone)):
        txt.append(f'\n{t} ({len(L)})')
        for r in L:
            txt.append(f"  {r['code']} {r['sheet']} {r['part']}.{r['gate']}.{r['pin']} {r['net']}")
    t = '\n'.join(txt) + '\n'
    if rep:
        open(rep, 'w').write(t)
    print(txt[0])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'extract' and len(a) == 3:
        extract(a[1], a[2])
    elif a and a[0] == 'apply' and len(a) in (4, 5):
        apply(*a[1:])
    else:
        sys.exit(__doc__)
