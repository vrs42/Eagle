#!/usr/bin/env python3
"""Add the modules the PDP-12 VC12 scope display needs that dec-m.lbr lacks: M711, A615, W681, M7601.

M711, A615 and M7601 are PROVISIONAL block parts built only from how the VC12 prints (Vol III, VC12-0-DSC/DSX/DSY,
VC12-C-COL) use their contacts: no module schematic was found. W681 is partial, from W681A.sch on so-much-stuff.com
(only the J2/K2/L2 -> N2 driver the VC12-N option uses). Only adds; an existing deviceset of the same name is left alone.
usage: gen_vc12_lib.py dec-m.lbr
"""
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import replace_symbol  # noqa: E402
from gen_kf12_lib import box_symbol, deviceset, QPOWER  # noqa: E402

# ---- M711 display control (quad, C row = A side, D row = B side on VC12) ----
M711_IN = [('BK2', 'IN 0 (0)'), ('BL1', 'IN 1 (0)'), ('BL2', 'IN 2 (0)'), ('BJ2', 'IN 3 (0)'), ('BH2', 'IN 4 (0)'),
           ('BK1', 'IN 5 (0)'), ('BH1', 'IN 6 (0)'), ('BF2', 'IN 7 (0)'), ('BJ1', 'IN 8 (0)'), ('BE1', 'IN 9 (0)'),
           ('BD2', 'IN 10 (0)'), ('BP1', 'IN 11 (0)'), ('AF1', 'IN 11 (1)'), ('AD2', 'CLK OPT'), ('AE2', 'CLK OPT'),
           ('AV2', 'TS5 (CLR)'), ('AT2', 'START'), ('AP2', 'TS5 (INIT)'), ('AE1', 'DIS+DSC'), ('AH1', 'EXECUTE'),
           ('AR2', 'IO PRESET'), ('BD1', 'AC 04'), ('AV1', 'LD MSC 4'), ('BM1', 'HA 9 (1)'), ('BV2', 'HA 9 (0)'),
           ('BP2', 'VA 10 (0)'), ('AJ1', 'VA 9 (0)'), ('AS1', 'V8 (1)'), ('AS2', 'V7 (1)'), ('AL2', 'INS DIS'),
           ('AL1', 'INS DSC'), ('AH2', 'LD MB5')]
M711_OUT = [('BM2', 'BUSY L'), ('BN2', 'BUSY H'), ('BN1', 'SHFT H'), ('BU1', 'INTEN H'), ('BT2', 'INTEN L'),
            ('BV1', 'Z DRIVER'), ('BS2', 'LD HORZ'), ('AK2', 'LD VERT'), ('AM2', 'LD IN'), ('AF2', 'SET IN 11'),
            ('AJ2', 'INITIALIZE'), ('AD1', 'CLR V8-11'), ('AU2', 'CLR V7'), ('BU2', 'SIZE (0)'), ('BE2', 'HA 10'),
            ('BR2', 'VA 9'), ('BF1', 'VA 10'), ('AU1', 'DSC 8 L'), ('AN2', 'DSC 7 L')]

# ---- A615 D/A converter with input register (quad, E row = A side, F row = B side) ----
A615_IN = [('BS2', 'CHAN D'), ('BT2', 'CHAN C'), ('AN2', 'D 3'), ('AP1', 'D 4'), ('AU1', 'D 5'), ('AV1', 'D 6'),
           ('AU2', 'D 7 L'), ('BE1', 'D 8 L'), ('BJ1', 'D 9 L'), ('BL1', 'D 10 L'), ('BE2', 'D 11 L'), ('BD2', 'LOAD'),
           ('AV2', 'CLR 7'), ('BK1', 'CLR 8-11'), ('AP2', 'DAC 7'), ('AR2', 'DAC 8'), ('BM2', 'A9 C'), ('BL2', 'A9 SET'),
           ('BP2', 'A9 CLR'), ('BJ2', 'A10 C'), ('BK2', 'A10 SET'), ('BH2', 'A10 CLR'),
           ('AD2', '+15V HQ'), ('AE2', '-15V HQ'), ('AF2', 'HQ GND')]  # HQ supplies: drawn as inputs (named nets)
A615_OUT = [('AJ2', 'OUTPUT'), ('AH2', 'OUT (R)'), ('BU2', 'CHAN 1'), ('BV2', 'CHAN 0'), ('AS2', 'B7 1'), ('AT2', 'B7 0'),
            ('BH1', 'B8 1'), ('BF1', 'B8 0'), ('BR2', 'A9 1'), ('BN2', 'A9 0'), ('BF2', 'A10 0')]

# ---- M7601 colour scope control (VC12-C, single) ----
M7601_IN = [('A1', 'E1-8/9'), ('D1', '+3V'), ('R1', 'AC 09'), ('P2', 'AC 08'), ('N1', 'LD MSC 4'), ('P1', 'IO PRESET'),
            ('D2', 'E3-9'), ('R2', 'EQ 06'), ('K1', 'EQ 07'), ('M1', 'DSC BUSY L'), ('F1', 'TP5'), ('S1', 'E6-1'),
            ('U2', 'E6-3'), ('V2', 'E6-4'), ('U1', 'DRV IN')]
M7601_OUT = [('E1', 'RED (0)'), ('C1', 'E2 (0)'), ('J1', 'SKL I SENSE'), ('L1', 'DSC BUSY H'), ('H1', 'BUSY+TP5'),
             ('H2', 'E6 (1)'), ('V1', 'RED DELAY'), ('B1', 'RED L')]

SPOWER = [('G$P1', 'POWER', 'VCC', 'A2'), ('G$P1', 'POWER', 'GND', 'C2'), ('G$T1', 'T1GND', 'GND', 'T1')]


def symbols():
    s = [box_symbol('M711-DSC', 'M711 display control block (provisional)', 'M711 DSC', M711_IN, M711_OUT, w=22.86,
                    sub='DISPLAY CONTROL'),
         box_symbol('A615-DA', 'A615 12-bit register + D/A block (provisional)', 'A615', A615_IN, A615_OUT, w=20.32,
                    sub='D/A CONVERTER'),
         box_symbol('M7601-COL', 'M7601 colour control block (provisional)', 'M7601', M7601_IN, M7601_OUT, w=20.32,
                    sub='COLOR CONTROL'),
         box_symbol('W681-DRV', 'W681 driver: three low-true inputs to one output', 'W681', [('J2', ''), ('K2', ''), ('L2', '')],
                    [('N2', '')], in_dot=True, out_dot=True, w=10.16)]
    for sym in s:  # supply / clamped contacts are passive
        pas = {'A615-DA': ('AD2', 'AE2', 'AF2'), 'M711-DSC': ('AD2', 'AE2')}.get(sym.name, ())
        sym.items = [i.replace('direction="in"', 'direction="pas"') if any(f'name="{p}"' in i for p in pas) else i
                     for i in sym.items]
        if sym.name == 'M7601-COL':  # E4 drives the SKL I SENSE L bus, open collector
            sym.items = [i.replace('direction="out"', 'direction="oc"') if 'name="J1"' in i else i for i in sym.items]
    return s


def m711():
    gates = [('DSC', 'M711-DSC', 0, 0, None), ('G$P1', 'POWER', 50, 5.08, 'request'), ('G$P2', 'POWER', 60, 5.08, 'request'),
             ('G$T1', 'T1GND', 70, 5.08, 'request'), ('G$T2', 'T1GND', 80, 5.08, 'request')]
    conn = [('DSC', p, p) for p, _ in M711_IN + M711_OUT] + [(g, p, pad) for g, _, p, pad in QPOWER]
    desc = ('PROVISIONAL M711 VC12 display control (quad), built from its use on PDP-12 VC12-0-DSC (C/D37): no module schematic '
            'was found. One block: DSI IN 00-11 (0) shift-complete detect, CLK 1/CLK 2 shift clock (DSC SHFT), DSC ACTIVE/BUSY, '
            'intensify, load strobes (LD IN/HORZ/VERT, SET IN 11), DSC SIZE, HA/VA 9-10 steering, VA7/VA8 and INITIALIZE. '
            'Power pins assumed standard (AA2/BA2 +5V, AC2/BC2/AT1/BT1 ground).')
    return deviceset('M711', desc, gates, conn).replace('package="H807"', 'package="H807-2"')


def a615():
    gates = [('DA', 'A615-DA', 0, 0, None), ('G$M1', '-15V', 40, 10.16, 'request'),
             ('G$P1', 'POWER', 50, 5.08, 'request'), ('G$P2', 'POWER', 60, 5.08, 'request'),
             ('G$T1', 'T1GND', 70, 5.08, 'request'), ('G$T2', 'T1GND', 80, 5.08, 'request')]
    conn = [('DA', p, p) for p, _ in A615_IN + A615_OUT] + [('G$M1', '-15V', 'AB2')] + [(g, p, pad) for g, _, p, pad in QPOWER]
    desc = ('PROVISIONAL A615 D/A converter (quad), built from its use on PDP-12 VC12-0-DSX (E/F37) and VC12-0-DSY (E/F36): '
            'no module schematic was found. A CHAN flop and a 9-bit input register (bits 3-11, loaded by LOAD; bits 7-11 have '
            'low-true D inputs, clear inputs for bit 7 and bits 8-11; bits 7 and 8 reach the ladder through DAC 7/DAC 8, '
            'jumpered to the 0 outputs or driven externally), and two toggle flops A9/A10 with set/clear, all summed into the '
            'analogue OUTPUT (AJ2) and, through a resistor, AH2. HQ supplies on AD2/AE2/AF2; -15V on AB2; +5V on AA2/BA2.')
    return deviceset('A615', desc, gates, conn).replace('package="H807"', 'package="H807-2"')


def m7601():
    gates = [('COL', 'M7601-COL', 0, 0, None), ('G$M1', '-15V', 40, 10.16, 'request'),
             ('G$P1', 'POWER', 50, 5.08, 'request'), ('G$T1', 'T1GND', 60, 5.08, 'request')]
    conn = [('COL', p, p) for p, _ in M7601_IN + M7601_OUT] + [('G$M1', '-15V', 'B2')] + [(g, p, pad) for g, _, p, pad in SPOWER]
    desc = ('PROVISIONAL M7601 colour scope control (VC12-C option), a chip-level card drawn on PDP-12 VC12-C-COL (D36). '
            'One block of its contacts: red/green colour flop E5 (loaded from AC 08/09 by RCL LD MSC 4), two one-shots E2/E6 '
            '(colour-change and red delay), SKL I SENSE (INS N EQ 06/07), COL BUSY gating and a discrete driver U1 -> B1 '
            '(COL RED L). +5V A2, -15V B2, ground C2/T1.')
    return deviceset('M7601', desc, gates, conn)


def w681():
    gates = [('N2', 'W681-DRV', 0, 0, None), ('G$M1', '-15V', 20, 10.16, 'request'), ('G$P1', 'POWER', 30, 5.08, 'request')]
    conn = [('N2', p, p) for p in ('J2', 'K2', 'L2', 'N2')] + [('G$M1', '-15V', 'B2')] + [(g, p, pad) for g, _, p, pad in SPOWER[:2]]
    desc = ('PARTIAL W681 discrete driver (single). Only the section the PDP-12 VC12-N option uses (VC12-0-DSC, M03): '
            'low-true inputs J2/K2/L2 (diodes D2/D3/D1) to output N2. From W681A.sch on so-much-stuff.com; its other '
            'sections are not drawn. A2 is +10V on VC12 (VCC here), B2 -15V, C2 ground.')
    return deviceset('W681', desc, gates, conn)


def main():
    path = sys.argv[1]
    lib = open(path, encoding='utf-8').read()
    for sym in symbols():
        lib = replace_symbol(lib, sym)
    for name, build in (('M711', m711), ('A615', a615), ('M7601', m7601), ('W681', w681)):
        if f'<deviceset name="{name}"' in lib:
            print(name, 'already present; left alone')
            continue
        lib = lib.replace('</devicesets>', build() + '</devicesets>', 1)
        print('added', name)
    open(path, 'w', encoding='utf-8').write(lib)


if __name__ == '__main__':
    main()
