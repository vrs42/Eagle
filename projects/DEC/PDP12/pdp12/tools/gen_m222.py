#!/usr/bin/env python3
"""gen_m222.py - add the one-symbol M222 to dec-m.lbr; the multi-gate version becomes M222X.

usage: gen_m222.py <dec-m.lbr>      (edits in place; run again to regenerate the symbol)

- Renames deviceset M222 (the separate-gate version) to M222X, once. Its symbols and gates are unchanged.
- Adds/replaces symbol M222 (tools/m222_symbol.py: the whole module, internal connections on layer 94 at
  0.15875 mm) and deviceset M222: gate M (all 65 signal contacts) plus the BU2 pull-up and power gates
  copied from M222X, on the same H807-2 package.
The file is edited as text so everything else in the library stays byte-for-byte as it was.
"""
import sys, os, re, html, copy
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m222_symbol as M

DESC_NEW = ('M222 tape register module (double height, two bits): TMA SET UP, TMA, TBN, TAC, TB and RWB flops, '
            'two AND-NOR source selects per bit, the 2-bit adder onto the register tape bus, RWB shift with TB load, '
            'RWB OUT phase gating. Drawn as one symbol with its internal connections, laid out as on PDP-12 '
            'TC12-0-LTRA..LTRF; from the module schematic M222B.sch (so-much-stuff.com .../Eagle/projects/DEC/Mxxx/M222). '
            'Shared inputs run on verticals from pins above/below each gate pair. M222X is the same module as separate gates.')


def main(lbr):
    s = open(lbr).read()
    if '<deviceset name="M222X"' not in s:
        s = s.replace('<deviceset name="M222" ', '<deviceset name="M222X" ', 1)
        a = s.index('<deviceset name="M222X"')
        m = re.search(r'<description>', s[a:])
        s = s[:a + m.end()] + html.escape('Separate-gate version of M222 (one gate per output contact). ') + s[a + m.end():]
    # the old deviceset, for its gates/connects/package
    root = ET.fromstring(s.split('\n', 2)[2] if s.startswith('<?xml') else s)
    lib = root.find('drawing/library')
    old = [d for d in lib.find('devicesets') if d.get('name') == 'M222X'][0]
    sym = M.build_m222()
    sym.e.set('name', 'M222')
    # deviceset
    ds = ET.Element('deviceset', name='M222', prefix=old.get('prefix'))
    ET.SubElement(ds, 'description').text = DESC_NEW
    gates = ET.SubElement(ds, 'gates')
    ET.SubElement(gates, 'gate', name='M', symbol='M222', x='0', y='0')
    keep = [g for g in old.iter('gate') if g.get('symbol') in ('POWER', 'PULL-UP', 'T1GND')]
    for g in keep:
        gates.append(copy.deepcopy(g))
    olddev = next(old.iter('device'))
    devs = ET.SubElement(ds, 'devices')
    dev = ET.SubElement(devs, 'device', name=olddev.get('name'), package=olddev.get('package'))
    cons = ET.SubElement(dev, 'connects')
    for name, pad in sym.pins:
        ET.SubElement(cons, 'connect', gate='M', pin=name, pad=pad)
    kn = {g.get('name') for g in keep}
    for c in olddev.iter('connect'):
        if c.get('gate') in kn:
            cons.append(copy.deepcopy(c))
    dev.append(copy.deepcopy(olddev.find('technologies')))
    # every old signal pad must be on the new symbol, and nothing else
    oldpads = {c.get('pad') for c in olddev.iter('connect') if c.get('gate') not in kn}
    newpads = {p for _, p in sym.pins}
    if oldpads != newpads:
        sys.exit(f'pad mismatch: only old {sorted(oldpads - newpads)}, only new {sorted(newpads - oldpads)}')
    symtxt = ET.tostring(sym.e, encoding='unicode')
    dstxt = ET.tostring(ds, encoding='unicode')
    # replace or insert the symbol
    s = re.sub(r'<symbol name="M222">.*?</symbol>\n?', '', s, flags=re.S)
    i = s.index('</symbols>')
    s = s[:i] + symtxt + '\n' + s[i:]
    s = re.sub(r'<deviceset name="M222" .*?</deviceset>\n?', '', s, flags=re.S)
    i = s.index('</devicesets>')
    s = s[:i] + dstxt + '\n' + s[i:]
    open(lbr, 'w').write(s)
    print(f'M222: {len(sym.pins)} signal pins + {len(keep)} kept gates; M222X kept')


if __name__ == '__main__':
    main(sys.argv[1])
