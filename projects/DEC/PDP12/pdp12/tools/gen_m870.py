#!/usr/bin/env python3
"""Add a PROVISIONAL M870 (KW12B/C simple clock logic) to dec-m.lbr.

Built only from how KW12-0-CLUB (Mar69 rev A p.201, Jun72 rev B p.222) draws slot F25: no module schematic was
found. One block gate; contacts named by function. H2 and F2 drive the open-collector skip and interrupt busses.
Only adds; an existing M870 deviceset is left alone.
usage: gen_m870.py dec-m.lbr
"""
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import replace_symbol  # noqa: E402
from gen_ad12_lib import single  # noqa: E402
from gen_kf12_lib import box_symbol  # noqa: E402

M870_IN = [('N2', 'IOP 4 L'), ('D2', 'IOP 2 L'), ('K2', 'PRESET L'), ('E2', 'CLOCK'), ('M2', 'IOP 4 H'),
           ('L2', 'MB 11'), ('J2', 'IOP 1 H')]
M870_OUT = [('H2', 'SKIP L'), ('F2', 'INT L')]

DESC = ('PROVISIONAL M870 simple clock control (single), built from its use on PDP-12 KW12-0-CLUB (F25, KW12B/C): '
        'no module schematic was found. As drawn: an enable flop set by IOP 4 L (N2) and cleared by IOP 2 L (D2) or '
        'PRESET L (K2); a clock flag flop that takes the enable flop on each CLOCK edge (E2, from the M401/M405 at '
        'F18) and is cleared the same way; an interrupt-enable latch loaded from IOP 4 H (M2) and MB 11 (L2); '
        'SKIP L (H2) = flag and IOP 1 H (J2); INT L (F2) = flag and interrupt enable. H2 and F2 are open collector. '
        '+5V A2, ground C2.')


def main():
    path = sys.argv[1]
    lib = open(path, encoding='utf-8').read()
    sym = box_symbol('M870-CLK', 'M870 simple clock block (provisional)', 'M870', M870_IN, M870_OUT, w=17.78,
                     sub='SIMPLE CLOCK')
    sym.items = [i.replace('direction="out"', 'direction="oc"') for i in sym.items]
    lib = replace_symbol(lib, sym)
    if '<deviceset name="M870"' in lib:
        print('M870 already present; left alone')
    else:
        lib = lib.replace('</devicesets>', single('M870', 'CLK', 'M870-CLK', M870_IN, M870_OUT, DESC, m15=False)
                          + '</devicesets>', 1)
        print('added M870')
    open(path, 'w', encoding='utf-8').write(lib)


if __name__ == '__main__':
    main()
