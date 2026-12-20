#!/usr/bin/env python3
"""Add the modules the PDP-12 AD12 A-D converter needs that dec-m.lbr lacks: A131, A214, A215, A404, A811, M7600, G783.

A131, A214, A215, A404, A811 and M7600 are PROVISIONAL block parts built only from how the AD12 prints (Vol III,
AD12-0-YAD/YADA/YADB/YADC) use their contacts: no module schematics were found. G783 is a plain two-sided cable
connector (one PIN gate per contact). Only adds; an existing deviceset of the same name is left alone.
usage: gen_ad12_lib.py dec-m.lbr
"""
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import replace_symbol  # noqa: E402
from gen_kf12_lib import box_symbol, deviceset, QPOWER, POWER  # noqa: E402

SUP = [('D2', '+15V REG'), ('E2', '-15V REG'), ('F2', 'HQ GND')]
SPOWER = POWER[:2]  # A2 +5V, C2 ground (single modules; T1 not assumed)

# ---- A131 8-channel FET multiplexer with 3-bit decode (single) ----
A131_IN = [('R2', 'CH 7'), ('S1', 'CH 6'), ('P1', 'CH 5'), ('T2', 'CH 4'), ('M1', 'CH 3'), ('L2', 'CH 2'),
           ('K1', 'CH 1'), ('N2', 'CH 0'), ('B1', 'A2 (1)'), ('F1', 'A2 (0)'), ('D1', 'A1 (1)'), ('E1', 'A1 (0)'),
           ('C1', 'A0 (1)'), ('A1', 'A0 (0)'), ('H1', 'GROUP L'), ('U1', 'RTN')] + SUP
A131_OUT = [('V2', 'NODE')]

# ---- A214 dual differential preamplifier (single) ----
A214_IN = [('J2', 'A +'), ('L2', 'A -'), ('R2', 'B +'), ('P2', 'B -'), ('D2', '+15V REG'), ('V2', '+15V REG'),
           ('E2', '-15V REG'), ('F2', 'HQ GND'), ('U2', 'HQ GND')]
A214_OUT = [('K2', 'A OUT'), ('T2', 'B OUT')]

# ---- A215 analog buffer (single): channel filter capacitors, node buffer, return follower, +/-7V references ----
A215_IN = [('R2', 'C CH 7'), ('S1', 'C CH 6'), ('P1', 'C CH 5'), ('T2', 'C CH 4'), ('M1', 'C CH 3'), ('L2', 'C CH 2'),
           ('K1', 'C CH 1'), ('N2', 'C CH 0'), ('P2', 'IN +')] + SUP
A215_OUT = [('V2', 'OUT'), ('U2', 'RTN'), ('H2', '+7V'), ('J2', '-7V')]

# ---- A404 sample and hold (quad, E row = A side, F row = B side) ----
A404_IN = [('AS2', 'IN'), ('BF2', 'HOLD L'), ('AU2', 'JMP'), ('BJ2', 'JMP'), ('AD2', '+15V REG'), ('BL2', '+15V REG'),
           ('AE2', '-15V REG'), ('BM2', '-15V REG'), ('AF2', 'HQ GND'), ('BK2', 'HQ GND'), ('AH2', 'ADJ'),
           ('AJ2', 'ADJ'), ('BH2', 'GND')]
A404_OUT = [('AV2', 'OUT')]

# ---- A811 10-bit A-D converter (quad, C row = A side, D row = B side) ----
A811_IN = [('BV2', 'ANALOG IN'), ('AH2', 'START'), ('BJ2', '+15V REG'), ('AV2', '-15V REG'), ('BN2', 'HQ GND')]
A811_OUT = [('AE2', 'BIT 2'), ('AD2', 'BIT 3'), ('AN2', 'BIT 4'), ('AM2', 'BIT 5'), ('BL2', 'BIT 6'), ('BR2', 'BIT 7'),
            ('BK2', 'BIT 8'), ('BP2', 'BIT 9'), ('BS2', 'BIT 10'), ('BT2', 'BIT 11'), ('BM2', 'DONE')]

# ---- M7600 A-D control (single) ----
M7600_IN = [('L2', 'FAST SAM (0)'), ('M2', 'TP4'), ('M1', 'INS SAM'), ('K1', 'INS SAM'), ('L1', 'TP5D'),
            ('S2', 'BUSY (0) L'), ('U1', 'FAST SAM(1) L'), ('U2', 'FAST SAM (1)'), ('T2', 'MODE 00'), ('F1', 'EXT START'),
            ('K2', 'CLK PRESET'), ('B1', 'DONE'), ('V2', 'T5 RECYCLE'), ('E1', 'TP5'), ('D1', 'AC 05 (0)'),
            ('E2', 'IO PRESET L'), ('J2', 'AC 05'), ('H2', 'LD MSC 4'), ('N1', '+3V')]
M7600_OUT = [('J1', 'LOAD IR'), ('H1', 'START GATE'), ('P1', 'START'), ('N2', 'BUSY C'), ('P2', 'BUSY (1)'),
             ('R2', 'BUSY (0)'), ('S1', 'HOLD (1)'), ('R1', 'HOLD (0)'), ('D2', 'PAUSE (1)'), ('C1', 'FAST SAM (1)'),
             ('F2', 'FAST SAM (0)'), ('A1', 'RECYCLE L')]

G783_PADS = [c + s for s in '12' for c in 'ABCDEFHJKLMNPRSTUV']


def symbols():
    s = [box_symbol('A131-MUX', 'A131 8-channel multiplexer block (provisional)', 'A131', A131_IN, A131_OUT, w=17.78,
                    sub='MULTIPLEX'),
         box_symbol('A214-AMP', 'A214 dual preamplifier block (provisional)', 'A214', A214_IN, A214_OUT, w=15.24,
                    sub='PRE-AMP'),
         box_symbol('A215-BUF', 'A215 analog buffer block (provisional)', 'A215', A215_IN, A215_OUT, w=17.78,
                    sub='ANALOG BUFF'),
         box_symbol('A404-SH', 'A404 sample and hold block (provisional)', 'A404', A404_IN, A404_OUT, w=17.78,
                    sub='SAMPLE+HOLD'),
         box_symbol('A811-ADC', 'A811 A-D converter block (provisional)', 'A811', A811_IN, A811_OUT, w=17.78,
                    sub='A-D CONV'),
         box_symbol('M7600-ADC', 'M7600 A-D control block (provisional)', 'M7600', M7600_IN, M7600_OUT, w=20.32,
                    sub='A-D CONTROL')]
    passive = {'A131-MUX': ('V2', 'D2', 'E2', 'F2'), 'A214-AMP': ('D2', 'V2', 'E2', 'F2', 'U2'),
               'A215-BUF': ('R2', 'S1', 'P1', 'T2', 'M1', 'L2', 'K1', 'N2', 'D2', 'E2', 'F2'),
               'A404-SH': ('AU2', 'BJ2', 'AH2', 'AJ2', 'AD2', 'BL2', 'AE2', 'BM2', 'AF2', 'BK2', 'BH2'),
               'A811-ADC': ('BJ2', 'AV2', 'BN2')}  # analog supply contacts are passive
    for sym in s:
        pas = passive.get(sym.name, ())
        sym.items = [i.replace('direction="in"', 'direction="pas"').replace('direction="out"', 'direction="pas"')
                     if any(f'name="{p}"' in i for p in pas) else i for i in sym.items]
        if sym.name == 'M7600-ADC':  # RECYCLE L has its pull-up at M119 L03 V1: open collector
            sym.items = [i.replace('direction="out"', 'direction="oc"') if 'name="A1"' in i else i for i in sym.items]
    return s


def single(name, gname, sym, ins, outs, desc, m15=True):
    gates = [(gname, sym, 0, 0, None), ('G$P1', 'POWER', 50, 5.08, 'request')]
    conn = [(gname, p, p) for p, _ in ins + outs] + [(g, p, pad) for g, _, p, pad in SPOWER]
    if m15:
        gates.append(('G$M1', '-15V', 40, 10.16, 'request'))
        conn.append(('G$M1', '-15V', 'B2'))
    return deviceset(name, desc, gates, conn)


def quad(name, gname, sym, ins, outs, desc, power=QPOWER):
    gates = [(gname, sym, 0, 0, None), ('G$P1', 'POWER', 50, 5.08, 'request'), ('G$P2', 'POWER', 60, 5.08, 'request'),
             ('G$T1', 'T1GND', 70, 5.08, 'request'), ('G$T2', 'T1GND', 80, 5.08, 'request')]
    used = {p for p, _ in ins + outs}
    conn = [(gname, p, p) for p, _ in ins + outs] + [(g, p, pad) for g, _, p, pad in power if pad not in used]
    return deviceset(name, desc, gates, conn).replace('package="H807"', 'package="H807-2"')


def g783():
    gates = [(p, 'PIN', -2.54 if p[1] == '1' else 7.62, 43.18 - 5.08 * 'ABCDEFHJKLMNPRSTUV'.index(p[0]), 'always')
             for p in G783_PADS]
    conn = [(p, 'P$2', p) for p in G783_PADS]
    desc = ('G783 two-sided cable connector (single): one PIN gate per contact, A1-V1 and A2-V2, named by contact. '
            'Used on PDP-12 AD12-0-YAD/YADA/YADB for the analog input cables (and offered as an alternative scope cable '
            'on VC12-0-DSX).')
    return deviceset('G783', desc, gates, conn)


def build():
    sup = ' Analog supplies: D2 +15V REG, E2 -15V REG, F2 HQ GND; A2 +5V, B2 -15V, C2 ground.'
    return [
        ('A131', lambda: single('A131', 'MUX', 'A131-MUX', A131_IN, A131_OUT,
            'PROVISIONAL A131 8-channel FET multiplexer (single), built from its use on PDP-12 AD12-0-YAD (D33) and '
            'AD12-0-YADA/YADB (D32, D31, D30): no module schematic was found. Inputs CH 0-7 (N2 K1 L2 M1 T2 P1 S1 R2) '
            'switch onto NODE (V2, wired between modules, passive) when GROUP L (H1) is low and the channel address '
            'matches A2 (B1/F1, IR 11), A1 (D1/E1, IR 10), A0 (C1/A1, IR 09); U1 is the return (YAD MPX RTN H) for the '
            'switch drivers.' + sup)),
        ('A214', lambda: single('A214', 'AMP', 'A214-AMP', A214_IN, A214_OUT,
            'PROVISIONAL A214 dual differential preamplifier (single), built from its use on PDP-12 AD12-0-YADA/YADB '
            '(E26-E33, F26-F29): no module schematic was found. Amp A J2+/L2- to K2, amp B R2+/P2- to T2. Supplies as '
            'drawn: D2/V2 +15V REG, E2 -15V REG, F2/U2 HQ GND; A2 +10V or +5V (VCC here), B2 -15V, C2 ground.')),
        ('A215', lambda: single('A215', 'BUF', 'A215-BUF', A215_IN, A215_OUT,
            'PROVISIONAL A215 analog buffer (single), built from its use on PDP-12 AD12-0-YAD (D34): no module schematic '
            'was found. A filter capacitor to ground on each channel contact (R2 S1 P1 T2 M1 L2 K1 N2, passive), the '
            'multiplexer node buffer P2+ to V2, the return follower U2 (YAD MPX RTN H), and +7V (H2) / -7V (J2) '
            'references for the parameter pots.' + sup)),
        ('A404', lambda: quad('A404', 'SH', 'A404-SH', A404_IN, A404_OUT,
            'PROVISIONAL A404 sample and hold (quad), built from its use on PDP-12 AD12-0-YAD (E/F34): no module '
            'schematic was found. Contacts on the E row are the A side, on the F row the B side. IN (ES2) to OUT (EV2), '
            'held while HOLD L (FF2) is low; EU2-FJ2 jumpered on the backplane; EH2/EJ2 adjustment; FH2 grounded. '
            'Supplies ED2/FL2 +15V REG, EE2/FM2 -15V REG, EF2/FK2 HQ GND. Later EM12s use an A405.')),
        ('A811', lambda: quad('A811', 'ADC', 'A811-ADC', A811_IN, A811_OUT,
            'PROVISIONAL A811 10-bit A-D converter (quad), built from its use on PDP-12 AD12-0-YAD (C/D35): no module '
            'schematic was found. Contacts on the C row are the A side, on the D row the B side. ANALOG IN (DV2), START '
            '(CH2), DONE (DM2), bits 2-11 (2^9..2^0) on CE2 CD2 CN2 CM2 DL2 DR2 DK2 DP2 DS2 DT2. Supplies DJ2 +15V '
            'REG, CV2 -15V REG, DN2 HQ GND, CA2 +5V.', power=[q for q in QPOWER if q[3] != 'AV2'])),
        ('M7600', lambda: single('M7600', 'CTL', 'M7600-ADC', M7600_IN, M7600_OUT,
            'PROVISIONAL M7600 A-D control (single), built from its use on PDP-12 AD12-0-YADC (C36): no module '
            'schematic was found (older AD12s use an M760). One block: LOAD A-D IR strobe (J1), 5 us delay and 1 us '
            'pulser to YADC START (P1), A-D BUSY, HOLD, A-D PAUSE and FAST SAM flops, A-D RECYCLE L (A1, open '
            'collector, pull-up at M119 L03 V1). +5V A2, ground C2.', m15=False)),
        ('G783', g783),
    ]


def main():
    path = sys.argv[1]
    lib = open(path, encoding='utf-8').read()
    for sym in symbols():
        lib = replace_symbol(lib, sym)
    for name, fn in build():
        if f'<deviceset name="{name}"' in lib:
            print(name, 'already present; left alone')
            continue
        lib = lib.replace('</devicesets>', fn() + '</devicesets>', 1)
        print('added', name)
    open(path, 'w', encoding='utf-8').write(lib)


if __name__ == '__main__':
    main()
