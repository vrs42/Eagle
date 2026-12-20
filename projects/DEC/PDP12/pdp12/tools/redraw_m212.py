#!/usr/bin/env python3
"""Redraw dec-m's M212 DEC-style, as on EP12-0-MQR: per bit, four ANDs (EN -AC * AC0, SH RIGHT * right-shift
data, EN AC * AC1, SH LEFT * left-shift data) into an OR, into a D flop (C, 1, 0, clear from below).

Gate names, pin names and pads are unchanged. Bit order in the module: D1 F1 H2 H1 K2 K1 (bit 0..5).
Each bit gets its own symbol (M212-BIT0..M212-BIT5) so the neighbour contacts feeding its shift inputs
can be named, as DEC does. The selects, clock and clear are pins of bit 0 (gate D1); the other bits name
those contacts as "(shared)" text.

usage: redraw_m212.py dec-m.lbr
"""
import re
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import Sym, and_stack, replace_symbol, G  # noqa: E402

P, T = 'pin', 'text'
ORDER = ['D1', 'F1', 'H2', 'H1', 'K2', 'K1']


def bit(k):
    g = ORDER[k]
    first, last = k == 0, k == 5
    sh = (lambda pad: (T, pad + ' (shared)'))
    sel = [(P, 'EN_NAC'), (P, 'SR'), (P, 'EN_AC'), (P, 'SL')] if first else [sh('U2'), sh('L1'), sh('N1'), sh('P1')]
    sr = (P, 'SR_IN') if first else (T, ORDER[k - 1])
    sl = (P, 'SL_IN') if last else (T, ORDER[k + 1])
    s = Sym(f'M212-BIT{k}', f'Bit {k} of an M212 (6-bit shift register; gate {g}) as drawn on PDP-12 EP12-0-MQR: '
            'four ANDs into an OR into a D flip-flop. '
            + ('Carries the selects (U2 EN -AC, L1 SH RIGHT, N1 EN AC, P1 SH LEFT), clock C1, clear B1 and the right-shift '
               'input. ' if first else 'Selects, clock and clear are pins of bit 0 (gate D1). ')
            + ('Carries the left-shift input. ' if last else '')
            + 'Checked against the module schematic (M212B.sch).')
    tx, yc = and_stack(s, [[sel[0], (P, 'AC0')], [sel[1], sr], [sel[2], (P, 'AC1')], [sel[3], sl]])
    L, R, TOP, BOT = 20.32, 30.48, yc + 5.08, yc - 10.16
    s.wire(tx, yc, L, yc)
    s.wire(L, TOP, R, TOP); s.wire(R, TOP, R, BOT); s.wire(R, BOT, L, BOT); s.wire(L, BOT, L, TOP)
    s.text(L + 0.6, yc - 0.6, 'D'); s.text(L + 1.6, BOT + 0.8, 'C')
    s.text(R - 1.6, yc + 1.9, '1'); s.text(R - 1.6, yc - 8.2, '0')
    if first:                       # clock and clear from below, so their labels hang down clear of the gating
        s.pin('C', 22.86, yc - 15.24, 'in', rot='R90', length='middle')
        s.pin('CLR', 27.94, yc - 15.24, 'in', rot='R90', dot=True, length='middle')
    else:
        s.text(L - 2.0, BOT - 2.6, 'C1 (shared)', 1.016)
        s.circle(27.94, BOT - 0.762, 0.762)
        s.text(L - 2.0, BOT - 4.0, 'B1 (shared)', 1.016)
    s.pin('1', 35.56, yc + 2.54, 'out', rot='R180', length='middle')
    s.pin('0', 35.56, yc - 7.62, 'out', rot='R180', length='middle')
    s.text(L, TOP + 1.27 + G, '>Part')
    s.text(L, TOP + 1.27, '>Value')
    return s


def main():
    path = sys.argv[1]
    lib = open(path).read()
    for k in range(6):
        lib = replace_symbol(lib, bit(k))
    ds = re.search(r'<deviceset name="M212".*?</deviceset>', lib, re.S).group(0)
    ds2 = ds
    for k, g in enumerate(ORDER):
        ds2 = re.sub(r'<gate name="%s" symbol="M212-BIT[05]?"' % g, f'<gate name="{g}" symbol="M212-BIT{k}"', ds2)
    for k, g in enumerate(ORDER):
        assert f'<gate name="{g}" symbol="M212-BIT{k}"' in ds2, g
    lib = lib.replace(ds, ds2)
    for old in ('M212-BIT',):
        if f'symbol="{old}"' not in lib:
            lib = re.sub(r'<symbol name="%s">.*?</symbol>\n?' % old, '', lib, flags=re.S)
    open(path, 'w').write(lib)
    print('ok')


if __name__ == '__main__':
    main()
