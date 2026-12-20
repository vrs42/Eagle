#!/usr/bin/env python3
"""Add the modules the PDP-12 KW12 real-time clock needs that dec-m.lbr lacks: M719, M217, M503, M405.

All four are PROVISIONAL parts built only from how the KW12 prints (Vol III, KW12-0-CLC/CLEA/CLEB/CLEC/CLIO/CLKA/
CLKB/CLR/CLTB) use their contacts: no module schematics were found. Each module is split into the sections the prints
use on different sheets, so a section is placed on one sheet only. Only adds.
usage: gen_kw12_lib.py dec-m.lbr
"""
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import replace_symbol  # noqa: E402
from gen_kf12_lib import box_symbol, deviceset, POWER, QPOWER  # noqa: E402

SPOWER = POWER[:2]

# ---- M719 clock channel / time base (single) ----
M719 = {
    'CH': ([('F2', 'LD CTRL 1'), ('J1', 'LD CTRL 2'), ('K2', 'STROBE EVTS'), ('J2', 'SYNC STB 1'), ('H2', 'AC EV EN'),
            ('K1', 'AC INT EN'), ('S1', 'CLR STATUS L'), ('P1', 'CLK PRESET'), ('F1', 'INPUT'), ('N1', 'EXT RATE L')],
           [('R1', 'INPUT (0)'), ('R2', 'PRE EV (0)'), ('M1', 'EVENT (0)'), ('L1', 'EN INPUT (0)'), ('V2', 'EN EV INT(1)'),
            ('L2', 'STROBE EV L'), ('U2', 'INT REQ L')], 'CLOCK CHANNEL'),
    'CNT': ([('H1', 'COUNT'), ('B1', 'PRESET L')], [('A1', 'DIV 10 (1)'), ('C1', 'TB X1 (0)')], 'DECADE'),
    'E1': ([('D1', 'IN L')], [('E1', 'OUT')], ''),
    'D2': ([('E2', 'IN')], [('D2', 'OUT L')], ''),
    'T2': ([('S2', 'A L'), ('V1', 'B L')], [('T2', 'OUT')], ''),
    'M2': ([('P2', 'A'), ('N2', 'B')], [('M2', 'OUT')], ''),
    'U1': ([('U1', 'R TO +5V')], [], ''),
    'B2': ([('B2', 'C TO GND')], [], ''),
}
# ---- M217 4-bit clock counter + buffer + bus gates (single); bit D is the low-order (clock V1) ----
M217 = {
    'A': ([('D2', 'AC')], [('B1', 'CNT (1)'), ('C1', 'CNT (0)'), ('J2', 'BUF (1)'), ('H2', 'BUF (0)'), ('K2', 'BUS L')], 'BIT A'),
    'B': ([('D1', 'AC')], [('F2', 'CNT (1)'), ('E2', 'CNT (0)'), ('K1', 'BUF (1)'), ('A1', 'BUF (0)'), ('J1', 'BUS L')], 'BIT B'),
    'C': ([('F1', 'AC')], [('P2', 'CNT (1)'), ('R2', 'CNT (0)'), ('M2', 'BUF (1)'), ('P1', 'BUF (0)'), ('L1', 'BUS L')], 'BIT C'),
    'D': ([('H1', 'AC'), ('V1', 'COUNT')], [('T2', 'CNT (1)'), ('U2', 'CNT (0)'), ('R1', 'BUF (1)'), ('S1', 'BUF (0)'),
                                             ('N1', 'BUS L')], 'BIT D'),
    'CTL': ([('V2', 'CLR CNT L'), ('L2', 'LOAD CNT'), ('N2', 'CNT TO BUF'), ('S2', 'CLR BUF L'), ('E1', 'AC TO BUF'),
             ('M1', 'BUF TO AC')], [], 'CONTROL'),
}
# ---- M503 Schmitt trigger / pulse amplifier (single) ----
M503 = {
    'ST1': ([('H2', 'IN +'), ('H1', 'IN -'), ('J2', 'THR')], [('P2', 'OUT')], 'ST'),
    'PA1': ([('S2', 'IN')], [('S1', 'OUT'), ('T2', 'OUT L')], 'PA'),
    'ST2': ([('K2', 'IN +'), ('K1', 'IN -'), ('L2', 'THR')], [('R2', 'OUT')], 'ST'),
    'PA2': ([('U2', 'IN')], [('R1', 'OUT'), ('V2', 'OUT L')], 'PA'),
    'REF': ([], [('E1', '+6.2V'), ('D1', '-6.2V')], 'REF'),
    'HQ': ([('D2', '+15V HQ'), ('E2', '-15V HQ'), ('F2', 'HQ GND')], [], 'HQ SUPPLY'),
}
# ---- M405 crystal clock (single) ----
M405 = {'CLK': ([('J2', 'GND')], [('D2', 'CLK H'), ('E2', 'CLK L')], 'CRYSTAL CLK')}

OC = {('M217', p) for p in ('K2', 'J1', 'L1', 'N1')}
PAS = {('M719', 'U1'), ('M719', 'B2'), ('M503', 'D2'), ('M503', 'E2'), ('M503', 'F2')}


def symname(dev, g):
    return f'{dev}-{g}'


def symbols():
    out = []
    for dev, secs in (('M719', M719), ('M217', M217), ('M503', M503), ('M405', M405)):
        for g, (ins, outs, sub) in secs.items():
            w = 15.24 if len(ins) + len(outs) > 3 else 10.16
            if dev == 'M719' and g == 'CH':
                w = 20.32
            s = box_symbol(symname(dev, g), f'{dev} section {g} (provisional)', dev, ins, outs, w=w, sub=sub)
            s.items = [i.replace('direction="out"', 'direction="oc"') if any((dev, p) in OC and f'name="{p}"' in i
                                                                              for p, _ in outs) else i for i in s.items]
            s.items = [i.replace('direction="in"', 'direction="pas"') if any((dev, p) in PAS and f'name="{p}"' in i
                                                                             for p, _ in ins) else i for i in s.items]
            out.append(s)
    return out


def build(dev, secs, desc):
    gates, conn = [], []
    x = 0
    for g, (ins, outs, _) in secs.items():
        gates.append((g, symname(dev, g), x, 0, 'request'))
        conn += [(g, p, p) for p, _ in ins + outs]
        x += 30
    gates.append(('G$P1', 'POWER', x, 5.08, 'request'))
    conn += [('G$P1', p, pad) for _, _, p, pad in SPOWER]
    return deviceset(dev, desc, gates, conn)


DESC = {
    'M719': ('PROVISIONAL M719 KW12 clock module (single), built from its use on PDP-12 KW12 prints at F20, F21 and F22: '
             'no module schematic was found. Sections: CH, one clock input channel (input, pre-event, event, enable and '
             'interrupt-enable flops and the gating drawn on KW12-0-CLEA/CLEB/CLEC); CNT, a decade counter (KW12-0-CLTB: '
             'count H1, preset B1, divide-by-10 output A1, C1 tap); E1 and D2 amplifiers (D1 to E1, E2 to D2); T2 and M2 '
             'two-input gates (S2/V1 to T2, P2/N2 to M2; drawn as NAND/NOR by DeMorgan on different sheets); U1 a resistor '
             'to +5V and B2 a capacitor to ground (one-shot timing). +5V A2, ground C2.'),
    'M217': ('PROVISIONAL M217 4-bit clock counter (single), built from its use on PDP-12 KW12-0-CLKA/CLKB (E03, E04, E07): '
             'no module schematic was found. Four bits A-D, each a counter flop CNT (1)/(0), a buffer flop BUF (1)/(0) '
             'loaded from CNT, a load gate from AC and an open-collector bus gate (BUS L); the counter ripples D to A '
             'internally, bit D clocked by V1. Shared control CLR CNT L V2, LOAD CNT L2, CNT TO BUF N2, CLR BUF L S2, '
             'AC TO BUF E1, BUF TO AC M1. +5V A2, ground C2.'),
    'M503': ('PROVISIONAL M503 Schmitt trigger / pulse amplifier (single), built from its use on PDP-12 KW12-0-CLEA/CLEB/'
             'CLEC/CLR (F23, F24): no module schematic was found. Two Schmitt triggers (H2/H1/J2 to P2, K2/K1/L2 to R2), '
             'two pulse amplifiers (S2 to S1/T2, U2 to R1/V2), +6.2V/-6.2V threshold references (E1/D1), HQ supplies '
             'D2 +15V HQ, E2 -15V HQ, F2 HQ GND. +5V A2, ground C2.'),
    'M405': ('PROVISIONAL M405 crystal clock (single), from its use on PDP-12 KW12-0-CLTB (F18, 400 kHz): D2 clock H, '
             'E2 clock L, J2 grounded. +5V A2, ground C2.'),
}


def main():
    path = sys.argv[1]
    lib = open(path, encoding='utf-8').read()
    for sym in symbols():
        lib = replace_symbol(lib, sym)
    for dev, secs in (('M719', M719), ('M217', M217), ('M503', M503), ('M405', M405)):
        if f'<deviceset name="{dev}"' in lib:
            print(dev, 'already present; left alone')
            continue
        lib = lib.replace('</devicesets>', build(dev, secs, DESC[dev]) + '</devicesets>', 1)
        print('added', dev)
    open(path, 'w', encoding='utf-8').write(lib)


if __name__ == '__main__':
    main()
