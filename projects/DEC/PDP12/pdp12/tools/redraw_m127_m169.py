#!/usr/bin/env python3
"""Redraw dec-m's M127 and M169 symbols DEC-style (AND stacks into a NOR), as on EP12-0-SRF and EP12-0-PMA.

Gate names, pin names and pads are unchanged, so transcriptions need no edit. M169's K1 and V2 sections
(whose enables are pins of A1 and M1) get their own symbols so the shared contacts can be named.

usage: redraw_m127_m169.py dec-m.lbr
"""
import re
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import Sym, and_stack, replace_symbol, G  # noqa: E402

P, T = 'pin', 'text'


def m127():
    s = Sym('M127-SECT', 'One section of an M127 as drawn on PDP-12 EP12-0-SRF: (A1*B1)+(A2*B2)+(A3*B3)+(A4*B4*C4), '
            'inverted (AND-OR-INVERT). Checked against the module schematic (M127A.sch).')
    tx, ty = and_stack(s, [[(P, 'A1'), (P, 'B1')], [(P, 'A2'), (P, 'B2')], [(P, 'A3'), (P, 'B3')],
                           [(P, 'A4'), (P, 'B4'), (P, 'C4')]])
    s.pin('OUT', tx + 5.08, ty, 'out', rot='R180', dot=True, length='middle')
    s.text(2.54, 2.54 + G, '>Part')
    s.text(2.54, 2.54, '>Value')
    return s


def m169(name, en):
    """en: the four enable entries (pins or shared-contact texts)."""
    shared = en[0][0] == T
    s = Sym(name, 'One section of an M169 as drawn on PDP-12 EP12-0-PMA/PMB: four 2-input ANDs (EN n * D n) into a NOR, '
            'then an OR with low-true inputs together with X (low-true, from above): OUT = (sum of EN*D) + not X. '
            + ('Enables are shared with another section (pins of gate A1 or M1); their contacts are named at the ANDs. '
               if shared else '') + 'Checked against the module schematic (M169B.sch).')
    rows = [[en[k], (P, f'D{k + 1}')] for k in range(4)]
    tx, yc = and_stack(s, rows)
    # NOR bubble, then into the OR's lower input (bubbled); X from above into its upper input (bubbled)
    s.circle(tx + 0.762, yc, 0.762)
    s.wire(tx + 1.524, yc, 16.256, yc)
    s.circle(17.018, yc, 0.762)
    s.pin('X', 15.24, yc + 12.7, 'in', rot='R270', length='middle')
    s.wire(15.24, yc + 7.62, 15.24, yc + 5.08)
    s.wire(15.24, yc + 5.08, 16.256, yc + 5.08)
    s.circle(17.018, yc + 5.08, 0.762)
    s.wire(17.78, yc + 6.35, 17.78, yc - 1.27, curve=-30)
    s.wire(17.78, yc + 6.35, 25.4, yc + 2.54, curve=-50)
    s.wire(17.78, yc - 1.27, 25.4, yc + 2.54, curve=50)
    s.pin('OUT', 30.48, yc + 2.54, 'out', rot='R180', length='middle')
    s.text(2.54, 2.54 + G, '>Part')
    s.text(2.54, 2.54, '>Value')
    return s


def main():
    path = sys.argv[1]
    lib = open(path).read()
    syms = [m127(),
            m169('M169-SECT-EN', [(P, 'EN1'), (P, 'EN2'), (P, 'EN3'), (P, 'EN4')]),
            m169('M169-SECT-K', [(T, 'C1 (shared)'), (T, 'D2 (shared)'), (T, 'E2 (shared)'), (T, 'F2 (shared)')]),
            m169('M169-SECT-V', [(T, 'R2 (shared)'), (T, 'P2 (shared)'), (T, 'N2 (shared)'), (T, 'M2 (shared)')])]
    for s in syms:
        lib = replace_symbol(lib, s)
    ds = re.search(r'<deviceset name="M169".*?</deviceset>', lib, re.S).group(0)
    ds2 = ds.replace('<gate name="K1" symbol="M169-SECT"', '<gate name="K1" symbol="M169-SECT-K"') \
            .replace('<gate name="V2" symbol="M169-SECT"', '<gate name="V2" symbol="M169-SECT-V"')
    assert ds2.count('M169-SECT-K') == 1 and ds2.count('M169-SECT-V') == 1
    lib = lib.replace(ds, ds2)
    if 'symbol="M169-SECT"' not in lib:
        lib = re.sub(r'<symbol name="M169-SECT">.*?</symbol>\n?', '', lib, flags=re.S)
    open(path, 'w').write(lib)
    print('ok')


if __name__ == '__main__':
    main()
