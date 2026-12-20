#!/usr/bin/env python3
"""Compare a dec-m deviceset with a module schematic (so-much-stuff Eagle .sch).

For each edge contact of the module: what it connects to inside (driven by an IC output, IC inputs
only, passive parts, power), and for each pad of the dec-m deviceset: its gate/pin/direction.
Reports: contacts the module uses that the deviceset lacks, deviceset pads the module leaves open,
direction mismatches (dec-m 'in' on a driven contact, dec-m 'out' on an undriven one), and groups of
contacts that are the same node inside the module.

usage: modcheck.py module.sch dec-m.lbr DEVICESET [connector-part-name]
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict


def load_module(path, conn=None):
    r = ET.parse(path).getroot()
    # pin directions from the embedded libraries
    pdir = {}
    for lib in r.iter('library'):
        ln = lib.get('name')
        syms = {s.get('name'): {p.get('name'): p.get('direction', 'io') for p in s.iter('pin')} for s in lib.iter('symbol')}
        for ds in lib.iter('deviceset'):
            for g in ds.iter('gate'):
                for pn, d in syms.get(g.get('symbol'), {}).items():
                    pdir[(ln, ds.get('name'), g.get('name'), pn)] = d
    parts = {p.get('name'): (p.get('library'), p.get('deviceset'), p.get('value')) for p in r.iter('part')}
    if conn is None:
        cands = [n for n, (l, d, v) in parts.items() if d in ('DOUBLE', 'SINGLE', 'QUAD') or 'EDGE' in (d or '')]
        conn = cands[0] if cands else None
    nets = {}
    for n in r.iter('net'):
        refs = [(p.get('part'), p.get('gate'), p.get('pin')) for p in n.iter('pinref')]
        nets[n.get('name')] = refs
    contact = defaultdict(list)   # contact -> net names
    for nn, refs in nets.items():
        for part, gate, pin in refs:
            if part == conn:
                contact[gate].append(nn)
    info = {}
    for c, nns in contact.items():
        drv, ins, pas, pwr = [], [], [], []
        for nn in nns:
            for part, gate, pin in nets[nn]:
                if part == conn:
                    continue
                lib, ds, val = parts.get(part, (None, None, None))
                d = pdir.get((lib, ds, gate, pin), '?')
                tag = f'{part}.{gate}.{pin}'
                if d in ('out', 'oc', 'hiz'):
                    drv.append(tag)
                elif d == 'in':
                    ins.append(tag)
                elif d == 'sup' or (ds or '').startswith(('+', '-')) or ds in ('GND', 'VCC'):
                    pwr.append(tag)
                else:
                    pas.append(tag + f'({d})')
        info[c] = dict(nets=nns, drv=drv, ins=ins, pas=pas, pwr=pwr)
    # contacts sharing a node
    same = defaultdict(list)
    for c, i in info.items():
        for nn in i['nets']:
            same[nn].append(c)
    groups = [sorted(v) for v in same.values() if len(v) > 1]
    return conn, info, groups


def load_deviceset(lbr, name):
    s = open(lbr).read()
    m = re.search(r'<deviceset name="%s".*?</deviceset>' % re.escape(name), s, re.S)
    if not m:
        sys.exit(f'no deviceset {name}')
    ds = m.group(0)
    gsym = dict(re.findall(r'<gate name="([^"]+)" symbol="([^"]+)"', ds))
    syms = {}
    for sn in set(gsym.values()):
        sm = re.search(r'<symbol name="%s">(.*?)</symbol>' % re.escape(sn), s, re.S)
        syms[sn] = {a: b for a, b in re.findall(r'<pin name="([^"]+)"[^>]*?direction="([^"]+)"', sm.group(1))} if sm else {}
        if sm:
            for a in re.findall(r'<pin name="([^"]+)"', sm.group(1)):
                syms[sn].setdefault(a, 'io')
    pads = {}
    for g, p, pads_ in re.findall(r'<connect gate="([^"]+)" pin="([^"]+)" pad="([^"]+)"', ds):
        for pad in pads_.split():
            pads[pad] = (g, p, syms.get(gsym.get(g), {}).get(p, '?'))
    desc = re.search(r'<description>(.*?)</description>', ds, re.S)
    return pads, desc.group(1) if desc else ''


def main():
    sch, lbr, name = sys.argv[1:4]
    conn = sys.argv[4] if len(sys.argv) > 4 else None
    conn, info, groups = load_module(sch, conn)
    pads, desc = load_deviceset(lbr, name)
    print(f'== {name} vs {sch} (connector {conn})')
    print(f'module contacts used: {len(info)}; deviceset pads: {len(pads)}')
    for c in sorted(set(info) | set(pads)):
        i = info.get(c)
        p = pads.get(c)
        if i:
            kind = 'PWR' if i['pwr'] and not (i['drv'] or i['ins']) else 'OUT' if i['drv'] else 'IN' if i['ins'] else 'PAS' if i['pas'] else 'NC'
        else:
            kind = '-'
        flag = ''
        if p and not i:
            flag = '  <-- dec-m pad not connected in module'
        elif i and not p and kind not in ('PWR', 'NC'):
            flag = '  <-- module contact missing from dec-m'
        elif p and i:
            d = p[2]
            if kind == 'OUT' and d == 'in':
                flag = '  <-- dec-m input, module drives it'
            elif kind == 'IN' and d in ('out', 'oc'):
                flag = '  <-- dec-m output, module only loads it'
        pd = f'{p[0]}.{p[1]}({p[2]})' if p else ''
        det = ''
        if i:
            det = ' '.join(i['drv'][:3]) + (' | in ' + ' '.join(i['ins'][:4]) if i['ins'] else '') + (' | pas ' + ' '.join(i['pas'][:3]) if i['pas'] else '')
        print(f'{c:4s} {kind:4s} {pd:28s} {",".join(i["nets"]) if i else "":18.18s} {det[:90]}{flag}')
    print('contacts tied together inside:', ' '.join('/'.join(g) for g in groups) or 'none')


if __name__ == '__main__':
    main()
