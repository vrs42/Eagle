#!/usr/bin/env python3
"""Rewrite an EP12 PRA..PRF transcription onto the redrawn M221 gates (tools/redraw_m221.py).

Collects PAD=net from every gate line of the M221 slot, drops them, and writes the bit gates HD1/HV2, the
address match HA1, the flops and JS2/JU2. Flops, JS2 and JU2 keep their coordinates; the test-point pads AP2 and
BH2 (NC on the prints) are left off.

usage: m221_regate.py in.txt out.txt
"""
import re
import sys

BIT0 = 'BL2 AN1 AV1 AL1 AK1 AD2 AE2 AR1 AP1 AF2 AJ1 BT2 BD1 AT2 BH1 AS2 AR2 AU1 BE1 AH2 AH1 AE1 AB1 AJ2 AF1 AC1 AN2 AD1'
BIT1 = 'BP1 BL1 BM1 BM2 BP2 BN1 BV2 BJ1 BK1 AK2 AM1 AM2 AL2 AV2'
PLACE = {'HD1': (600, 470), 'HV2': (600, 1680), 'HA1': (2420, 1230)}
GATE_RE = re.compile(r'^GATE (\S+) (\S+) @(\d+),(\d+)(.*)$')
TOK = re.compile(r'(\w+)=("[^"]*"|\S+)')


def main():
    src, dst = sys.argv[1], sys.argv[2]
    lines = open(src).read().split('\n')
    slot = next(l.split()[1] for l in lines if re.match(r'^PART \S+ M221\b', l))
    pads, xy, order, out, at = {}, {}, [], [], None
    for l in lines:
        m = GATE_RE.match(l)
        if m and m.group(1) == slot:
            g = m.group(2)
            xy[g] = (int(m.group(3)), int(m.group(4)))
            order.append(g)
            toks = TOK.findall(m.group(5))
            for pad, net in toks:
                pads[pad] = net
            xy[g + '_pads'] = [p for p, _ in toks]
            if at is None:
                at = len(out)
                out.append('@M221@')
            continue
        out.append(l)
    used = set()

    def line(g, plist, x, y):
        used.update(plist)
        return f'GATE {slot} {g} @{x},{y} ' + ' '.join(f'{p}={pads.get(p, "NC")}' for p in plist)
    new = [line('HD1', BIT0.split(), *PLACE['HD1']), line('HV2', BIT1.split(), *PLACE['HV2']),
           line('HA1', ['AA1'], *PLACE['HA1'])]
    for g in ('HS1', 'JB1', 'JF1', 'HB2', 'JN2', 'JE2', 'JR2', 'JJ2', 'JU2', 'JS2'):
        new.append(line(g, xy[g + '_pads'], *xy[g]))
    left = sorted(p for p in set(pads) - used if not (p in ('AP2', 'BH2') and pads[p] == 'NC'))
    if left:
        sys.exit(f'{src}: pads not placed: {left}')
    out[at:at + 1] = new
    open(dst, 'w').write('\n'.join(out))
    print(src, slot, len(pads), 'pads')


if __name__ == '__main__':
    main()
