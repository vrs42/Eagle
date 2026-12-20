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
  NO OUTPUT USED       a placed gate none of whose outputs (out/oc/hiz) reaches a pin outside the gate:
                       either the gate should not be placed, or a load was missed. Gates accepted in
                       merge/unused-ok.txt ("PART GATE  reason", # comments) are counted, not listed.
Items approved in Eagle (<errors><approved> in the file, see approvals.py) are counted but not listed:
  206 -> multiple drivers, 209 -> only input pins, 202 -> unconnected input, 106 -> only one pin.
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
    appr = defaultdict(set)                       # code -> {net} or {(sheet, partgate, pin)}
    err = sch.find('errors')
    for a in (err if err is not None else []):
        f = a.get('hash').split(',')
        if f[0] == '202':
            appr['202'].add((int(f[1]), f[4], f[5]))
        else:
            appr[f[0]].add(f[4])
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
            def hit(p, g):
                if p == slot and g == pin:
                    return True
                # two-slot parts (AB22): gate BU2 is slot B22, pin U2
                return (re.match(r'^[A-Z]{2}\d\d$', p) is not None and slot[0] in p[:2]
                        and p[2:] == slot[1:] and g == slot[0] + pin)
            if not any(hit(p, g) for p, g in placed):
                pullups.append((n, slot, pin, parts.get(slot, (None, '?'))[1]))

    na = {}
    multi, na['206'] = [x for x in multi if x[0] not in appr['206']], len(multi)
    only_in, na['209'] = [x for x in only_in if x[0] not in appr['209']], len(only_in)
    one, na['106'] = [x for x in one if x[0] not in appr['106']], len(one)
    unconn, na['202'] = [x for x in unconn if (x[3], x[0] + x[1], x[2]) not in appr['202'] and (x[3], x[0], x[2]) not in appr['202']], len(unconn)

    pinnet = {}
    for n, ps in net_pins.items():
        for p in ps:
            pinnet[p[:3]] = n
    okf = __import__('os').path.join(__import__('os').path.dirname(path) or '.', 'unused-ok.txt')
    ok = {}
    try:
        for l in open(okf):
            l = l.split('#', 1)[0].strip()
            if l:
                w = l.split(None, 2)
                ok[(w[0], w[1])] = w[2] if len(w) > 2 else ''
    except OSError:
        pass
    unused, n_ok = [], 0
    for (part, gate), sh in sorted(placed.items()):
        if part not in parts:
            continue
        outs = [p for p, d in gate_pins(part, gate).items() if d in ('out', 'oc', 'hiz')]
        if not outs:
            continue
        if any(pinnet.get((part, gate, o)) and any(q[:2] != (part, gate) for q in net_pins[pinnet[(part, gate, o)]]) for o in outs):
            continue
        if (part, gate) in ok:
            n_ok += 1
            continue
        unused.append((part, gate, sh, ', '.join(f'{o}={pinnet.get((part, gate, o)) or "open"}' for o in outs)))

    def ap(code, lst):
        return f' ({na[code] - len(lst)} more approved)' if na[code] != len(lst) else ''

    def sname(i):
        return sheets[i - 1].find('plain').find("text[@layer='94']").text if False else f'sheet {i}'
    rep.append(f'# erc of {path}: {len(sheets)} sheets, {len(net_pins)} nets, {len(placed)} placed gates\n')
    rep.append(f'MULTIPLE DRIVERS ({len(multi)})' + ap('206', multi))
    for n, ps in multi:
        rep.append(f'  {n}: ' + ', '.join(f'{p[0]}.{p[2]}({p[3]},s{p[4]})' for p in sorted(ps)))
    rep.append(f'\nONLY INPUT PINS ({len(only_in)})' + ap('209', only_in))
    for n, ps in only_in:
        rep.append(f'  {n}: ' + ', '.join(f'{p[0]}.{p[2]}(s{p[4]})' for p in sorted(ps))[:160])
    rep.append(f'\nUNCONNECTED INPUTS ({len(unconn)})' + ap('202', unconn))
    for part, gate, pin, sh in unconn:
        rep.append(f'  {part} {gate}.{pin} (s{sh})')
    rep.append(f'\nPULL-UP NETS WHOSE PULL-UP GATE IS NOT PLACED ({len(pullups)})')
    for n, slot, pin, mod in sorted(pullups):
        rep.append(f'  {n}: {slot} is {mod}')
    rep.append(f'\nONLY ONE PIN ({len(one)})' + ap('106', one))
    for n, ps in one:
        p = next(iter(ps))
        rep.append(f'  {n}: {p[0]}.{p[2]}({p[3]},s{p[4]})')
    rep.append(f'\nNO OUTPUT USED ({len(unused)})' + (f' ({n_ok} more accepted in unused-ok.txt)' if n_ok else ''))
    for part, gate, sh, o in unused:
        rep.append(f'  {part} {gate} ({parts[part][1]}, s{sh}): {o}'[:170])
    txt = '\n'.join(rep) + '\n'
    if out:
        open(out, 'w').write(txt)
    print('\n'.join(l for l in rep if not l.startswith('  ')))


if __name__ == '__main__':
    main(*sys.argv[1:])
