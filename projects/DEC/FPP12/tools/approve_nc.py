#!/usr/bin/env python3
"""approve_nc.py - add Eagle ERC approvals (202, unconnected input) for input pins the bs2eagle source
marks NC (deliberately bare on the print).  usage: approve_nc.py <in.sch> <out.sch> <report.txt> src.txt...
Pins left bare without an NC in the source are listed, not approved."""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from approvals import Master, fmt
import xml.etree.ElementTree as ET
inp, out, rep, srcs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
nc = set()                                   # (part, gate, pad)
for f in srcs:
    for line in open(f):
        m = re.match(r'GATE (\S+) (\S+) @\S+ (.*)', line)
        if m:
            for pad in re.findall(r'(\w+)=NC\b', m.group(3)):
                nc.add((m.group(1), m.group(2), pad))
M = Master(inp)
pad = {}                                     # (part, gate, pin) -> pad
for lib in M.sch.find('libraries'):
    for d in lib.iter('deviceset'):
        for dev in d.iter('device'):
            for c in dev.iter('connect'):
                pad[(lib.get('name'), d.get('name'), c.get('gate'), c.get('pin'))] = c.get('pad')
err = M.sch.find('errors')
if err is None:
    err = ET.SubElement(M.sch, 'errors')
have = {a.get('hash') for a in err}
have_at = {(f[1], f[2], f[3], f[5]) for f in (a.get('hash').split(',') for a in err) if f[0] == '202'}
added, bare = [], []
for (s, p, g, pin), (x, y) in sorted(M.pinpos.items()):
    if M.pindir.get((p, g, pin)) != 'in' or (s, p, g, pin) in M.netof:
        continue
    ln, dn = M.parts[p]
    pd = pad.get((ln, dn, g, pin))
    if (p, g, pd) in nc or (p, g, pin) in nc:
        h = f'202,{s},{fmt(x)},{fmt(y)},{p}{g},{pin},,,,'
        if h not in have and (str(s), fmt(x), fmt(y), pin) not in have_at:   # Eagle drops the gate name on some parts
            ET.SubElement(err, 'approved', hash=h); added.append(f'{M.name[s-1]} {p} {g}.{pin} ({pd})')
    else:
        bare.append(f'{M.name[s-1]} {p} {g}.{pin} ({pd})')
M.write(out)
with open(rep, 'w') as o:
    o.write(f'APPROVED (NC in source) ({len(added)})\n' + ''.join(f'  {a}\n' for a in added))
    o.write(f'\nBARE WITHOUT NC IN SOURCE ({len(bare)})\n' + ''.join(f'  {a}\n' for a in bare))
print(len(added), 'approved;', len(bare), 'bare without NC')
