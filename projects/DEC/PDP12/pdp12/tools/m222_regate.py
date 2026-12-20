#!/usr/bin/env python3
"""Rewrite a TC12 LTRx transcription from per-contact M222 gates to the functional M222 gates.

Reads every 'GATE <slot> <pad> @x,y <pad>=<net>' line of the M222 slot, removes them and emits one
line per functional gate (pads not on the print are NC), placed in DEC's layout. Other parts' gates
below y=1800 are moved down by 150 px (and left, near the title block) to clear the odd-bit flop row.

usage: m222_regate.py in.txt out.txt
"""
import re
import sys

LAYOUT = [  # gate, x, y, pads (in symbol order)
    ('BV2', 760, 330, 'BN2 BM2 BP2 BU1 BK2 BL2 BJ2 BS1 BR1 BF1 BM1 BL1 BK1 AS1 AR2 AM2 AE2 AD2 AM1 AL1 AS2 AP1 AP2 AL2 BV2 AV2'),
    ('BV1', 3900, 280, 'BS2 BV1'),
    ('AR1', 2450, 760, 'AK1 AR1'),
    ('AT2', 2850, 960, 'AU2 AT2'),
    ('AU1', 3250, 760, 'AJ1 AU1'),
    ('AN1', 3650, 960, 'AA1 AN1 AJ2'),
    ('BP1', 4050, 760, 'BT2 BP1'),
    ('RWB0', 4450, 960, 'BE2 BF2'),
    ('BR2', 760, 1380, 'BH2 BJ1 BC1 BH1 BE1 AB2 AC1 AE1 AF2 AF1 BA1 BR2'),
    ('AH1', 2450, 1700, 'AH1'),
    ('AD1', 2850, 1900, 'AD1'),
    ('AK2', 3250, 1700, 'AK2'),
    ('AH2', 3650, 1900, 'AH2 AB1'),
    ('BD1', 4050, 1700, 'BD1'),
    ('BD2', 4450, 1900, 'AV1 BD2'),
]
TEST_POINTS = {'AN2', 'BN1', 'BB2', 'BB1'}   # gating outputs: internal to the BIT gates, placed only on request
GATE_RE = re.compile(r'^GATE (\S+) (\S+) @(\d+),(\d+)(.*)$')
TOK = re.compile(r'(\w+)=("[^"]*"|\S+)')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    shift = '--no-shift' not in sys.argv
    src, dst = args[0], args[1]
    lines = open(src).read().split('\n')
    slot = next(l.split()[1] for l in lines if re.match(r'^PART \S+ M222\b', l))
    pads, out, at = {}, [], None
    for l in lines:
        m = GATE_RE.match(l)
        if m and m.group(1) == slot:
            for pad, net in TOK.findall(m.group(5)):
                pads[pad] = net
            if at is None:
                at = len(out)
                out.append('@M222@')
            continue
        if l.startswith('# ---- M222 '):
            continue
        if shift and m and int(m.group(4)) >= 1800:
            x, y = int(m.group(3)), int(m.group(4)) + 150
            if y > 2650 and x > 3800:
                x -= 500                      # keep clear of the title block
            l = f'GATE {m.group(1)} {m.group(2)} @{x},{y}{m.group(5)}'
        out.append(l)
    used, new = set(), [f'# ---- M222 {slot} (functional gates; layout as printed) ----']
    for g, x, y, plist in LAYOUT:
        toks = []
        for p in plist.split():
            toks.append(f'{p}={pads.get(p, "NC")}')
            used.add(p)
        new.append(f'GATE {slot} {g} @{x},{y} ' + ' '.join(toks))
    left = sorted(p for p in set(pads) - used if not (p in TEST_POINTS and pads[p] == 'NC'))
    if left:
        sys.exit(f'{src}: contacts not on any gate: {left}')
    out[at:at + 1] = new
    text = '\n'.join(out)
    text = text.replace('# Uses PROVISIONAL dec-m part M222 (contacts only).', '# M222 drawn with its functional gates (dec-m M222, from the module schematic).')
    text = re.sub(r'^NOTE M222 (\S+) \(printed ([^)]*)\) holds bits (\d+) and (\d+); only its contacts are placed\.',
                  r'NOTE M222 \1 (printed \2) holds bits \3 and \4.', text, flags=re.M)
    open(dst, 'w').write(text)
    print(src, slot, 'contacts', len(pads), 'NC', len(used) - len(set(pads) & used))


if __name__ == '__main__':
    main()
