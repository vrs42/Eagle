#!/usr/bin/env python3
"""batchcheck.py - cross-sheet checks over a set of transcriptions

usage: batchcheck.py <library.lbr> <sheet.txt> ...

 * every slot holds the same module type on every sheet
 * no module pin is used on two sheets (or twice on one)
 * no gate is drawn on two sheets
 * every signal is driven on exactly one sheet (paralleled gates / pull-ups excepted)
 * signals used but driven nowhere in the set: listed, with near-miss names that ARE driven
"""
import sys, os, importlib.util, difflib, re
from collections import defaultdict

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('bs2eagle', os.path.join(here, 'bs2eagle.py'))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)


def main(lbr, files):
    lib = b.Lib(lbr)
    slot_type = defaultdict(set)          # slot -> {(module, sheet)}
    pin_use = defaultdict(list)           # (slot, pad) -> [(sheet, net)]
    gate_use = defaultdict(list)          # (slot, gate) -> [sheet]
    drivers = defaultdict(list)           # net -> [(sheet, slot, pad, dir)]
    users = defaultdict(set)              # net -> {sheet}
    sheets = []
    for f in files:
        b.SCALE[0] = 1.0
        sh = b.parse(f)
        name = sh['drawing']; sheets.append(name)
        inst, nets, problems, warnings = b.build(sh, lib)
        for slot, mod in sh['parts'].items():
            slot_type[slot].add((mod, name))
        for g in sh['gates']:
            gate_use[(g['slot'], g['gate'])].append(name)
            for pad, net in g['pins'].items():
                pin_use[(g['slot'], pad)].append((name, net))
        for net, pins in nets.items():
            if net.startswith('$') or net in b.SUPPLY:
                continue
            for p in pins:
                if p['dir'] in ('out', 'oc', 'hiz', 'pas'):
                    drivers[net].append((name, p['slot'], p['pad'], p['dir']))
                else:
                    users[net].add(name)
    out = []
    out.append(f'# batch check over {len(sheets)} sheets: {" ".join(sheets)}\n')

    bad = {s: v for s, v in slot_type.items() if len({m for m, _ in v}) > 1}
    out.append(f'SLOT TYPE CONFLICTS ({len(bad)})')
    for s, v in sorted(bad.items()):
        out.append(f'  {s}: ' + ', '.join(f'{m} on {n}' for m, n in sorted(v)))

    dup_pins = {k: v for k, v in pin_use.items() if len(v) > 1 and len({net for _, net in v}) > 1}
    out.append(f'\nPINS USED FOR DIFFERENT SIGNALS ({len(dup_pins)})')
    for (slot, pad), v in sorted(dup_pins.items()):
        out.append(f'  {slot}-{pad}: ' + '; '.join(f'{n} as {net!r}' for n, net in v))

    pullup_like = {k for k, v in pin_use.items() if all(n.startswith('+3V') for _, n in v)}
    dup_gates = {k: v for k, v in gate_use.items() if len(v) > 1 and
                 not any((k[0], pad) in pullup_like for pad in [k[1]])}
    out.append(f'\nGATES DRAWN MORE THAN ONCE ({len(dup_gates)})')
    for (slot, gate), v in sorted(dup_gates.items()):
        out.append(f'  {slot} {gate}: ' + ', '.join(v))

    multi = {}
    for net, d in drivers.items():
        real = [x for x in d if x[3] != 'pas']
        sheets_driving = {x[0] for x in real}
        if len(sheets_driving) > 1:
            multi[net] = real
    out.append(f'\nSIGNALS DRIVEN ON MORE THAN ONE SHEET ({len(multi)})')
    for net, d in sorted(multi.items()):
        out.append(f'  {net!r}: ' + ', '.join(f'{s} {sl}-{pd}' for s, sl, pd, _ in d))

    driven = set(drivers)
    undriven = sorted(n for n in users if n not in driven)
    out.append(f'\nSIGNALS USED BUT NOT DRIVEN IN THIS SET ({len(undriven)})')
    out.append('  (expected for signals from sheets not yet done; a "~" suggests a near-miss spelling)')
    by_prefix = defaultdict(list)
    for n in undriven:
        by_prefix[n.lstrip('-+').split(' ')[0]].append(n)
    for pre in sorted(by_prefix):
        for n in by_prefix[pre]:
            near = difflib.get_close_matches(n, list(driven), n=2, cutoff=0.88)
            tag = ('   ~ ' + ' | '.join(near)) if near else ''
            out.append(f'  {n:40} used on {", ".join(sorted(users[n]))}{tag}')

    unused = sorted(n for n in driven if n not in users)
    out.append(f'\nSIGNALS DRIVEN BUT NOT USED IN THIS SET ({len(unused)})')
    out.append('  (normal for outputs going to sheets not yet done)')
    for n in unused:
        out.append(f'  {n}  ({", ".join(sorted({x[0] for x in drivers[n]}))})')
    print('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
