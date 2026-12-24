#!/usr/bin/env python3
"""approve_unplaced.py - Eagle ERC approvals (114) for the input pins of gates that are not placed (module
sections the prints don't use).  Eagle anchors a 114 at the part's first instance (file order) on its
lowest-numbered sheet, offset by an amount that depends only on that instance's symbol; the offsets are learnt
from an Eagle-saved file that already holds 114 approvals.  Existing 114 approvals are kept (approvals.py re-anchors them); only missing ones are added.
usage: approve_unplaced.py <learn-from.sch> <in.sch> <out.sch> <report.txt>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from approvals import Master
def fmt(v):
    return f'{v:.6g}'   # Eagle writes 114 anchors to 6 significant digits
import xml.etree.ElementTree as ET

def anchor(M):
    gsym = {}
    for lib in M.sch.find('libraries'):
        for d in lib.iter('deviceset'):
            for g in d.iter('gate'):
                gsym[(lib.get('name'), d.get('name'), g.get('name'))] = g.get('symbol')
    first = {}
    for i, sh in enumerate(M.sheets, 1):
        for ins in sh.find('instances'):
            p = ins.get('part')
            if p not in first:
                ln, dn = M.parts[p]
                first[p] = (i, float(ins.get('x')), float(ins.get('y')), ins.get('rot') or 'R0', gsym[(ln, dn, ins.get('gate'))])
    return first

L = Master(sys.argv[1]); fl = anchor(L); off = {}; bad = 0
for a in L.sch.find('errors'):
    f = a.get('hash').split(',')
    if f[0] != '114':
        continue
    s, x, y, r, sym = fl[f[4]]
    o = (float(f[2]) - x, float(f[3]) - y)
    k = off.setdefault((sym, r), o)
    if abs(k[0] - o[0]) > 1e-3 or abs(k[1] - o[1]) > 1e-3 or int(f[1]) != s:
        bad += 1
M = Master(sys.argv[2]); fm = anchor(M)
syms = {}
for lib in M.sch.find('libraries'):
    for s in lib.iter('symbol'):
        syms[(lib.get('name'), s.get('name'))] = s
placed = {(p, g) for (_, p, g) in M.inst}
err = M.sch.find('errors')
if err is None:
    err = ET.SubElement(M.sch, 'errors')
have = {tuple(a.get('hash').split(',')[4:7]) for a in err if a.get('hash').startswith('114,')}
added, skipped = [], []
for lib in M.sch.find('libraries'):
    for d in lib.iter('deviceset'):
        parts = [p for p, (ln, dn) in M.parts.items() if (ln, dn) == (lib.get('name'), d.get('name')) and p in fm]
        for p in sorted(parts):
            for g in d.iter('gate'):
                if g.get('addlevel') in ('request', 'can') or (p, g.get('name')) in placed:
                    continue
                for pin in syms[(lib.get('name'), g.get('symbol'))].iter('pin'):
                    if pin.get('direction') != 'in':
                        continue
                    if (p, g.get('name'), pin.get('name')) in have:
                        continue
                    s, x, y, r, sym = fm[p]
                    if (sym, r) not in off:
                        skipped.append(f'{M.name[s-1]} {p} {g.get("name")}.{pin.get("name")} (anchor symbol {sym} {r} not learnt)')
                        continue
                    ox, oy = off[(sym, r)]
                    ET.SubElement(err, 'approved', hash=f'114,{s},{fmt(x+ox)},{fmt(y+oy)},{p},{g.get("name")},{pin.get("name")},,,')
                    added.append(f'{M.name[s-1]} {p} {g.get("name")}.{pin.get("name")}')
M.write(sys.argv[3])
with open(sys.argv[4], 'w') as o:
    o.write(f'# learnt {len(off)} symbol offsets from {sys.argv[1]} ({bad} approvals did not fit the rule)\n')
    o.write(f'APPROVED 114 ({len(added)})\n' + ''.join(f'  {a}\n' for a in added))
    o.write(f'\nNOT APPROVED ({len(skipped)})\n' + ''.join(f'  {a}\n' for a in skipped))
print(f'{len(off)} offsets learnt, {bad} misfits; {len(added)} approved, {len(skipped)} skipped')
