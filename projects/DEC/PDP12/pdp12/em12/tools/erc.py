#!/usr/bin/env python3
"""erc.py - Eagle-style electrical checks on a (merged) schematic, as a text report

usage: erc.py <file.sch> [report.txt]

Nets are joined by name across sheets, as Eagle does. Implicit power pins (direction pwr) are ignored.
Categories (Eagle's wording where it has one):
  MULTIPLE DRIVERS     net with two or more out/hiz pins (oc pins may share a net; oc + out is reported too)
  ONLY INPUT PINS      net with input pins but no driver (out, oc, hiz, io, pas, sup)
  UNCONNECTED INPUTS   input pin of a placed gate that is on no net
  ONLY ONE PIN         net with exactly one pin
  INVOKED-ELSEWHERE    a "+3V <slot><pin> H" net whose pull-up gate is placed on no sheet
"""
import sys, re
import xml.etree.ElementTree as ET
from collections import defaultdict


def main(path, out=None):
    r = ET.parse(path).getroot()
    sch = r.find('drawing/schematic')
    syms, dsets = {}, {}
    for lib in sch.find('libraries'):
        ln = lib.get('name')
        for s in lib.iter('symbol'):
            syms[(ln, s.get('name'))] = s
        for d in lib.iter('deviceset'):
            dsets[(ln, d.get('name'))] = d
    parts = {p.get('name'): (p.get('library'), p.get('deviceset')) for p in sch.find('parts')}

    def gate_pins(part, gate):
        ln, dn = parts[part]
        d = dsets[(ln, dn)]
        g = next(x for x in d.iter('gate') if x.get('name') == gate)
        return {p.get('name'): (p.get('direction') or 'io') for p in syms[(ln, g.get('symbol'))].iter('pin')}

    sheets = list(sch.find('sheets'))
    placed = {}                                   # (part, gate) -> sheet no
    net_pins = defaultdict(set)                   # net -> {(part, gate, pin, dir, sheet)}
    pin_on_net = set()
    for i, sh in enumerate(sheets, 1):
        for inst in sh.find('instances'):
            placed[(inst.get('part'), inst.get('gate'))] = i
        for net in sh.find('nets'):
            for pr in net.iter('pinref'):
                k = (pr.get('part'), pr.get('gate'), pr.get('pin'))
                d = gate_pins(k[0], k[1])[k[2]]
                net_pins[net.get('name')].add(k + (d, i))
                pin_on_net.add(k)

    rep = []
    drv_dirs = {'out', 'hiz'}
    multi = []
    only_in = []
    one = []
    for n, ps in sorted(net_pins.items()):
        dirs = [p[3] for p in ps]
        outs = [p for p in ps if p[3] in drv_dirs]
        ocs = [p for p in ps if p[3] == 'oc']
        if len(outs) > 1 or (outs and ocs):
            multi.append((n, outs + ocs))
        if not any(d in ('out', 'oc', 'hiz', 'io', 'pas', 'sup') for d in dirs) and any(d == 'in' for d in dirs):
            only_in.append((n, ps))
        if len(ps) == 1:
            one.append((n, ps))
    unconn = []
    for (part, gate), sh in sorted(placed.items()):
        if part not in parts:
            continue
        for pin, d in gate_pins(part, gate).items():
            if d == 'in' and (part, gate, pin) not in pin_on_net:
                unconn.append((part, gate, pin, sh))
    pullups = []
    for n in net_pins:
        m = re.match(r'^\+3V_([A-Z]\d\d)([A-Z]\d)_H$', n)
        if m:
            slot, pin = m.groups()
            if not any(p == slot and g == pin for p, g in placed):
                pullups.append((n, slot, pin, parts.get(slot, (None, '?'))[1]))

    def sname(i):
        return sheets[i - 1].find('plain').find("text[@layer='94']").text if False else f'sheet {i}'
    rep.append(f'# erc of {path}: {len(sheets)} sheets, {len(net_pins)} nets, {len(placed)} placed gates\n')
    rep.append(f'MULTIPLE DRIVERS ({len(multi)})')
    for n, ps in multi:
        rep.append(f'  {n}: ' + ', '.join(f'{p[0]}.{p[2]}({p[3]},s{p[4]})' for p in sorted(ps)))
    rep.append(f'\nONLY INPUT PINS ({len(only_in)})')
    for n, ps in only_in:
        rep.append(f'  {n}: ' + ', '.join(f'{p[0]}.{p[2]}(s{p[4]})' for p in sorted(ps))[:160])
    rep.append(f'\nUNCONNECTED INPUTS ({len(unconn)})')
    for part, gate, pin, sh in unconn:
        rep.append(f'  {part} {gate}.{pin} (s{sh})')
    rep.append(f'\nPULL-UP NETS WHOSE PULL-UP GATE IS NOT PLACED ({len(pullups)})')
    for n, slot, pin, mod in sorted(pullups):
        rep.append(f'  {n}: {slot} is {mod}')
    rep.append(f'\nONLY ONE PIN ({len(one)})')
    for n, ps in one:
        p = next(iter(ps))
        rep.append(f'  {n}: {p[0]}.{p[2]}({p[3]},s{p[4]})')
    txt = '\n'.join(rep) + '\n'
    if out:
        open(out, 'w').write(txt)
    print('\n'.join(l for l in rep if not l.startswith('  ')))


if __name__ == '__main__':
    main(*sys.argv[1:])
