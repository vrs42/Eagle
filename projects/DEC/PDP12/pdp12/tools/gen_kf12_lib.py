#!/usr/bin/env python3
"""Add the modules KF12 (PDP-12 API) needs that dec-m.lbr lacks: M205 and M238.

Built from the module schematics on so-much-stuff.com (pdp8/trunk/Eagle/projects/DEC/Mxxx/M205/M205A.sch,
.../M238/M238D.sch). Only adds; an existing deviceset of the same name is left alone.
usage: gen_kf12_lib.py dec-m.lbr
"""
import re
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import Sym, f, replace_symbol  # noqa: E402


def m238_symbol():
    s = Sym('M238-CNT', 'One 74193 4-bit up/down counter of an M238, drawn as on PDP-12 KF12-0-CON/PTRS: '
                        'data D..A and load/clear on the left, carry/borrow out on top, count up/down below, Q outputs right.')
    w, h = 17.78, 25.4
    s.wire(0, 0, w, 0); s.wire(w, 0, w, -h); s.wire(w, -h, 0, -h); s.wire(0, -h, 0, 0)
    for i, n in enumerate('DCBA'):
        y = -5.08 - i * 2.54
        s.pin(n, -2.54, y, 'in')
        s.text(0.6, y - 0.5, n, 1.016)
        s.pin('Q' + n, w + 2.54, y, 'out', rot='R180')
        s.text(w - 3.4, y - 0.5, 'Q' + n, 1.016)
    s.pin('LD', -2.54, -17.78, 'in', dot=True); s.text(0.6, -18.28, 'LD', 1.016)
    s.pin('CLR', -2.54, -20.32, 'in'); s.text(0.6, -20.82, 'CLR', 1.016)
    s.pin('CO', 5.08, 2.54, 'out', rot='R270', dot=True); s.text(4.2, -2.0, 'CO', 1.016)
    s.pin('BO', 12.7, 2.54, 'out', rot='R270', dot=True); s.text(11.8, -2.0, 'BO', 1.016)
    s.pin('UP', 5.08, -h - 2.54, 'in', rot='R90'); s.text(4.2, -h + 1.0, 'UP', 1.016)
    s.pin('DN', 12.7, -h - 2.54, 'in', rot='R90'); s.text(11.8, -h + 1.0, 'DN', 1.016)
    s.text(3.0, -15.0, '4 BIT UP/DOWN', 1.016)
    s.items.append('<text x="6.35" y="-10.16" size="1.27" layer="94">&gt;Part</text>')
    s.items.append('<text x="6.35" y="-12.7" size="1.27" layer="94">&gt;Value</text>')
    return s


def deviceset(name, desc, gates, connects):
    g = '\n'.join(f'<gate name="{n}" symbol="{sym}" x="{f(x)}" y="{f(y)}"' + (f' addlevel="{al}"' if al else '') + '/>'
                  for n, sym, x, y, al in gates)
    c = '\n'.join(f'<connect gate="{gn}" pin="{p}" pad="{pad}"/>' for gn, p, pad in connects)
    pads = [pad for _, _, pad in connects]
    assert len(pads) == len(set(pads)), (name, 'pad used twice')
    return (f'<deviceset name="{name}" prefix="{name}_">\n<description>{desc}</description>\n<gates>\n{g}\n</gates>\n'
            f'<devices>\n<device name="" package="H807">\n<connects>\n{c}\n</connects>\n<technologies>\n'
            f'<technology name=""/>\n</technologies>\n</device>\n</devices>\n</deviceset>\n')


POWER = [('G$P1', 'POWER', 'VCC', 'A2'), ('G$P1', 'POWER', 'GND', 'C2'), ('G$T1', 'T1GND', 'GND', 'T1')]


def m205():
    # flop: (gate = its 1 output contact, R, C, D, S, 1, 0)
    fl = [('E1', 'A1', 'B1', 'C1', 'D1', 'E1', 'F1'), ('J2', 'D2', 'E2', 'F2', 'H2', 'J2', 'K2'),
          ('M1', 'H1', 'J1', 'K1', 'L1', 'M1', 'N1'), ('R2', 'L2', 'M2', 'N2', 'P2', 'R2', 'S2'),
          ('U2', 'P1', 'R1', 'S1', 'T2', 'U2', 'V2')]
    gates, conn = [], []
    for i, (gn, r, c, d, s_, one, zero) in enumerate(fl):
        gates.append((gn, 'D-FLOP', (i % 3) * 30.48, -(i // 3) * 25.4, None))
        conn += [(gn, 'R', r), (gn, 'C', c), (gn, 'D', d), (gn, 'S', s_), (gn, '1', one), (gn, '0', zero)]
    gates += [('U1', 'PULL-UP', 91.44, 0, 'request'), ('V1', 'PULL-UP', 101.6, 0, 'request'),
              ('G$P1', 'POWER', 60.96, -25.4, 'request'), ('G$T1', 'T1GND', 71.12, -25.4, 'request')]
    conn += [('U1', 'P$1', 'U1'), ('V1', 'P$1', 'V1')] + [(g, p, pad) for g, _, p, pad in POWER]
    desc = ('M205 five D flip-flops (7474), each with direct set S and clear R (both low true). Gates are named after the 1 '
            'output contact. U1 and V1 are +3V pull-ups. From the module schematic (so-much-stuff.com '
            'pdp8/trunk/Eagle/projects/DEC/Mxxx/M205/M205A.sch); used on PDP-12 KF12-0-CON.')
    return deviceset('M205', desc, gates, conn)


def m238():
    # counter: gate = its QD contact; D C B A LD CLR UP DN CO BO QD QC QB QA
    cn = [('F2', dict(D='D2', C='E2', B='K1', A='J1', LD='D1', CLR='H1', UP='J2', DN='K2', CO='E1', BO='F1',
                      QD='F2', QC='H2', QB='L1', QA='L2')),
          ('P2', dict(D='M2', C='N2', B='U1', A='S1', LD='M1', CLR='R1', UP='S2', DN='U2', CO='N1', BO='P1',
                      QD='P2', QC='R2', QB='V1', QA='V2'))]
    gates = [('F2', 'M238-CNT', 0, 0, None), ('P2', 'M238-CNT', 40.64, 0, None),
             ('G$P1', 'POWER', 81.28, 5.08, 'request'), ('G$T1', 'T1GND', 91.44, 5.08, 'request')]
    conn = [(g, p, pad) for g, m in cn for p, pad in m.items()] + [(g, p, pad) for g, _, p, pad in POWER]
    desc = ('M238 two 4-bit synchronous up/down counters (74193). LD (load, low true) loads D..A; CLR (high) clears; UP and DN '
            'count on their rising edge; CO/BO are the low-true carry and borrow outputs. Gates are named after the QD output '
            'contact. From the module schematic (so-much-stuff.com pdp8/trunk/Eagle/projects/DEC/Mxxx/M238/M238D.sch); '
            'used on PDP-12 KF12-0-CON and PTRS.')
    return deviceset('M238', desc, gates, conn)


def box_symbol(name, desc, title, ins, outs, out_dir='out', out_dot=False, in_dot=False, w=15.24, sub=None):
    """A labelled box: ins on the left, outs on the right (each (pin, label)), DEC-print style."""
    s = Sym(name, desc)
    n = max(len(ins), len(outs))
    h = (n + 1) * 2.54 + (2.54 if sub else 0)
    s.wire(0, 0, w, 0); s.wire(w, 0, w, -h); s.wire(w, -h, 0, -h); s.wire(0, -h, 0, 0)
    for i, (p, lab) in enumerate(ins):
        y = -2.54 * (i + 1)
        s.pin(p, -2.54, y, 'in', dot=in_dot)
        if lab:
            s.text(0.6, y - 0.5, lab, 1.016)
    for i, (p, lab) in enumerate(outs):
        y = -2.54 * (i + 1)
        s.pin(p, w + 2.54, y, 'oc' if (name == 'M704-PCL' and p in ('BE2', 'BF2')) else out_dir, rot='R180', dot=out_dot)
        if lab:
            s.text(w - 0.6 - 0.86 * len(lab), y - 0.5, lab, 1.016)
    s.text(w / 2 - 0.5 * len(title), 1.0, title, 1.27)
    if sub:
        s.text(w / 2 - 0.45 * len(sub), -h + 1.0, sub, 1.016)
    s.items.append(f'<text x="{f(w / 2 - 2.5)}" y="{f(-h - 2.0)}" size="1.27" layer="94">&gt;Part</text>')
    s.items.append(f'<text x="{f(w / 2 - 2.5)}" y="{f(-h - 4.0)}" size="1.27" layer="94">&gt;Value</text>')
    return s


def and_symbol(name, desc, pins, out):
    """Multi-input AND (no bubble), DEC style, inputs on the left 2.54 apart, output right."""
    s = Sym(name, desc)
    n = len(pins)
    top, bot = 2.54, -n * 2.54
    mid = round((top + bot) / 2 / 2.54) * 2.54
    s.wire(0, top, 0, bot); s.wire(0, top, 5.08, top); s.wire(0, bot, 5.08, bot)
    s.wire(5.08, top, 5.08, bot, curve=-180)
    for i, p in enumerate(pins):
        s.pin(p, -2.54, -2.54 * i, 'in')
    r = (top - bot) / 2
    s.pin(out, 5.08 + r + 2.54, mid, 'out', rot='R180')
    s.items.append(f'<text x="0.6" y="{f(bot - 2.0)}" size="1.27" layer="94">&gt;Part</text>')
    s.items.append(f'<text x="0.6" y="{f(bot - 4.0)}" size="1.27" layer="94">&gt;Value</text>')
    return s


def neg_or_symbol(name, desc):
    """Two-input OR with bubbled inputs and a bubbled output, as KF12-0-IO1 draws the M107 clear-bus gate."""
    s = Sym(name, desc)
    s.wire(0, 3.81, 0, -3.81, curve=-60)
    s.wire(0, 3.81, 7.62, 0, curve=-50)
    s.wire(0, -3.81, 7.62, 0, curve=50)
    s.circle(-0.6, 2.54, 0.635); s.circle(-0.6, -2.54, 0.635); s.circle(8.255, 0, 0.635)
    s.pin('IN1', -3.81, 2.54, 'in'); s.pin('IN2', -3.81, -2.54, 'in')
    s.pin('OUT', 11.43, 0, 'oc', rot='R180')
    s.items.append('<text x="0" y="-6.35" size="1.27" layer="94">&gt;Part</text>')
    s.items.append('<text x="0" y="-8.35" size="1.27" layer="94">&gt;Value</text>')
    return s


M734_WORDS = {'A': ['AF1', 'AH1', 'AJ1', 'AK1', 'AL1', 'AM1', 'AN1', 'AP1', 'AR1', 'AS1', 'AU1', 'AV1'],
              'B': ['AD1', 'AE1', 'AR2', 'AS2', 'AT2', 'AU2', 'AV2', 'BD2', 'BE2', 'BF2', 'BU1', 'BV1'],
              'C': ['BH2', 'BJ2', 'BK2', 'BL2', 'BM2', 'BN2', 'BP2', 'BR2', 'BS2', 'BT2', 'BU2', 'BV2']}
M734_BUS = ['BA1', 'BB1', 'BC1', 'BD1', 'BE1', 'BF1', 'BH1', 'BJ1', 'BK1', 'BL1', 'BM1', 'BN1']
QPOWER = [('G$P1', 'POWER', 'VCC', 'AA2'), ('G$P1', 'POWER', 'GND', 'AC2'), ('G$P2', 'POWER', 'VCC', 'BA2'),
          ('G$P2', 'POWER', 'GND', 'BC2'), ('G$T1', 'T1GND', 'GND', 'AT1'), ('G$T2', 'T1GND', 'GND', 'BT1')]


def m734_symbols():
    syms = [box_symbol('M734-SEL', 'M734 device selector: six code select inputs ANDed, gating IOP1/2/4 into IOT1/2/4.',
                       'M734', [(p, 'SEL') for p in ('AD2', 'AE2', 'AF2', 'AH2', 'AJ2', 'AK2')] +
                       [('AM2', 'IOP1'), ('AN2', 'IOP2'), ('AP2', 'IOP4')],
                       [('AA1', 'IOT1'), ('AB1', 'IOT2'), ('AC1', 'IOT4')], w=15.24, sub='DEV SEL')]
    for wd in 'ABC':
        syms.append(box_symbol(f'M734-WORD{wd}', f'M734 input word {wd}: twelve data inputs 0-11, strobed onto the bus by IOT'
                               f'{ {"A": 1, "B": 2, "C": 4}[wd]}.', f'WORD {wd}',
                               [(p, str(i)) for i, p in enumerate(M734_WORDS[wd])], [], w=12.7, sub='M734'))
    syms.append(box_symbol('M734-BUS', 'M734 I/O bus drivers: twelve open-collector outputs 0-11 (low true).', 'I/O BUS',
                           [], [(p, str(i)) for i, p in enumerate(M734_BUS)], out_dir='oc', out_dot=True, w=10.16, sub='M734'))
    return syms


def m734():
    gates = [('AA1', 'M734-SEL', 0, 0, None), ('WA', 'M734-WORDA', 35.56, 0, None), ('WB', 'M734-WORDB', 55.88, 0, None),
             ('WC', 'M734-WORDC', 76.2, 0, None), ('BA1', 'M734-BUS', 99.06, 0, None), ('AL2', 'PULL-UP', 121.92, 0, 'request'),
             ('G$P1', 'POWER', 130, 5.08, 'request'), ('G$P2', 'POWER', 140, 5.08, 'request'),
             ('G$T1', 'T1GND', 150, 5.08, 'request'), ('G$T2', 'T1GND', 160, 5.08, 'request')]
    conn = [('AA1', p, p) for p in ('AD2', 'AE2', 'AF2', 'AH2', 'AJ2', 'AK2', 'AM2', 'AN2', 'AP2', 'AA1', 'AB1', 'AC1')]
    conn += [('W' + wd, p, p) for wd, ps in M734_WORDS.items() for p in ps]
    conn += [('BA1', p, p) for p in M734_BUS] + [('AL2', 'P$1', 'AL2')] + [(g, p, pad) for g, _, p, pad in QPOWER]
    desc = ('M734 I/O bus input multiplexer (quad): device selector (code selects AD2-AK2, IOP1/2/4 on AM2/AN2/AP2, IOT1/2/4 '
            'out on AA1/AB1/AC1) strobing one of three 12-bit words (A, B, C) onto twelve open-collector bus outputs BA1-BN1. '
            'AL2 is a +3V source for unused inputs. From the M734 data sheet (so-much-stuff.com .../Mxxx/M734/M734-ds.pdf). '
            'On PDP-12 the P row is the A side, the R row the B side (KF12-0-IO1, P/R13).')
    return deviceset('M734', desc, gates, conn).replace('package="H807"', 'package="H807-2"')


M107_OUTS = [('BH2', 'RES'), ('BM2', '2'), ('BJ2', '3-1'), ('BN2', '3-2'), ('BS2', '4-4'), ('BK2', '5-1'), ('BT2', '5-4'),
             ('BP2', '6-2'), ('BU2', '6-4'), ('BL2', '7-1'), ('BR2', '7-2'), ('BV2', '7-4')]


def m107_symbols():
    dev = and_symbol('M107-DEV', 'M107 device code gate: eight inputs ANDed (AND output, high true).',
                     ['AD2', 'AE2', 'AF2', 'AH2', 'AJ2', 'AK2', 'BD2', 'BE2'], 'AD1')
    dec = box_symbol('M107-DEC', 'M107 IOT decoder: IOP1/2/4 and BMB 09-11 (gated by the device code) into twelve low-true IOT '
                     'pulses, labelled with the decode KF12-0-IO1 shows.', 'M107',
                     [('AM2', 'IOP1'), ('AN2', 'IOP2'), ('AP2', 'IOP4'), ('AA1', 'B09'), ('AB1', 'B10'), ('AC1', 'B11')],
                     M107_OUTS, out_dot=True, w=15.24, sub='IOT DEC')
    clr = neg_or_symbol('M107-CLR', 'M107 two-input gate (bubbled inputs, bubbled open-collector output), as drawn on KF12-0-IO1.')
    return [dev, dec, clr]


def m107():
    gates = [('AD1', 'M107-DEV', 0, 0, None), ('BH2', 'M107-DEC', 30.48, 0, None), ('BP1', 'M107-CLR', 66.04, 0, None),
             ('G$P1', 'POWER', 90, 5.08, 'request'), ('G$P2', 'POWER', 100, 5.08, 'request'),
             ('G$T1', 'T1GND', 110, 5.08, 'request'), ('G$T2', 'T1GND', 120, 5.08, 'request')]
    conn = [('AD1', p, p) for p in ('AD2', 'AE2', 'AF2', 'AH2', 'AJ2', 'AK2', 'BD2', 'BE2', 'AD1')]
    conn += [('BH2', p, p) for p in ('AM2', 'AN2', 'AP2', 'AA1', 'AB1', 'AC1')] + [('BH2', p, p) for p, _ in M107_OUTS]
    conn += [('BP1', 'IN1', 'BF2'), ('BP1', 'IN2', 'AV2'), ('BP1', 'OUT', 'BP1')] + [(g, p, pad) for g, _, p, pad in QPOWER]
    desc = ('PROVISIONAL M107 device selector (quad), built from its use on PDP-12 KF12-0-IO1 (P/R12): no module schematic or '
            'data sheet was found. Device code AND (AD2-AK2, BD2, BE2 into AD1), IOT decoder (IOP1/2/4 on AM2/AN2/AP2, BMB 09-11 '
            'on AA1/AB1/AC1, twelve low-true outputs), and a two-input gate BF2/AV2 into BP1. Power pins assumed standard '
            '(AA2/BA2 +5V, AC2/BC2/AT1/BT1 ground).')
    return deviceset('M107', desc, gates, conn).replace('package="H807"', 'package="H807-2"')


def m192_symbol():
    s = Sym('M192-ENC', 'One 8-line to 3-line priority encoder of an M192 (74148 type), drawn as on PDP-12 KF12-0-PA1: '
                        'inputs 0-7 low true (7 highest), outputs GS and A2-A0 low true, E IN (enable, low true) below, '
                        'E OUT (low when all inputs are high) above.')
    w, h = 15.24, 22.86
    s.wire(0, 0, w, 0); s.wire(w, 0, w, -h); s.wire(w, -h, 0, -h); s.wire(0, -h, 0, 0)
    for i in range(8):
        y = -2.54 * (i + 1)
        s.pin(f'I{i}', -2.54, y, 'in', dot=True)
        s.text(0.6, y - 0.5, str(i), 1.016)
    for i, (p, lab) in enumerate((('GS', 'GS'), ('A2', 'A2'), ('A1', 'A1'), ('A0', 'A0'))):
        y = -2.54 * (i + 1)
        s.pin(p, w + 2.54, y, 'out', rot='R180', dot=True)
        s.text(w - 3.0, y - 0.5, lab, 1.016)
    s.pin('EOUT', 7.62, 2.54, 'out', rot='R270', dot=True); s.text(5.2, -2.0, 'E OUT', 1.016)
    s.pin('EIN', 7.62, -h - 2.54, 'in', rot='R90', dot=True); s.text(5.6, -h + 1.0, 'E IN', 1.016)
    s.text(4.5, -13.5, '*', 1.27)
    s.items.append(f'<text x="5.08" y="-15.24" size="1.27" layer="94">&gt;Part</text>')
    s.items.append(f'<text x="5.08" y="-17.78" size="1.27" layer="94">&gt;Value</text>')
    return s


def m192():
    enc = [('H1', ['E2', 'D1', 'E1', 'F1', 'K1', 'L1', 'L2', 'K2'], dict(GS='H1', A2='H2', A1='F2', A0='D2', EOUT='J1', EIN='J2')),
           ('R1', ['N2', 'M1', 'N1', 'P1', 'U1', 'V1', 'V2', 'U2'], dict(GS='R1', A2='R2', A1='P2', A0='M2', EOUT='S1', EIN='S2'))]
    gates = [('H1', 'M192-ENC', 0, 0, None), ('R1', 'M192-ENC', 35.56, 0, None),
             ('G$P1', 'POWER', 71.12, 5.08, 'request'), ('G$T1', 'T1GND', 81.28, 5.08, 'request')]
    conn = []
    for g, ins, outs in enc:
        conn += [(g, f'I{i}', p) for i, p in enumerate(ins)] + [(g, k, v) for k, v in outs.items()]
    conn += [(g, p, pad) for g, _, p, pad in POWER]
    desc = ('PROVISIONAL M192 dual 8-line to 3-line priority encoder (74148 type), built from its use on PDP-12 KF12-0-PA1 '
            '(P39): no module schematic or data sheet was found. Encoder H1: inputs 0-7 on E2 D1 E1 F1 K1 L1 L2 K2, GS H1, '
            'A2 H2, A1 F2, A0 D2, E OUT J1, E IN J2. Encoder R1: inputs N2 M1 N1 P1 U1 V1 V2 U2, GS R1, A2 R2, A1 P2, A0 M2, '
            'E OUT S1, E IN S2. Print note: E OUT is low when all inputs are high; with E IN high all outputs are high. '
            'Power assumed standard (A2 +5V, C2/T1 ground).')
    return deviceset('M192', desc, gates, conn)


def jk_symbol(name, shared=None):
    """J-K flip-flop like D-FLOP: J, C, K left; 1, 0 right; clear R below (or a '(shared)' note)."""
    s = Sym(name, 'J-K flip-flop of an M207X: J, clock C, K; outputs 1 and 0; direct clear R (low true).'
            + (f' The clear is shared: contact {shared} is a pin of another gate.' if shared else ''))
    s.wire(-5.08, 7.62, 5.08, 7.62); s.wire(5.08, 7.62, 5.08, -7.62); s.wire(5.08, -7.62, -5.08, -7.62); s.wire(-5.08, -7.62, -5.08, 7.62)
    for lab, y in (('J', 4.572), ('C', -0.508), ('K', -5.588)):
        s.text(-4.318, y, lab, 1.27)
    s.text(3.556, 4.572, '1', 1.27); s.text(3.556, -5.588, '0', 1.27)
    s.pin('J', -10.16, 5.08, 'in', length='middle'); s.pin('C', -10.16, 0, 'in', length='middle')
    s.pin('K', -10.16, -5.08, 'in', length='middle')
    s.pin('1', 10.16, 5.08, 'out', rot='R180', length='middle'); s.pin('0', 10.16, -5.08, 'out', rot='R180', length='middle')
    if shared:
        s.text(-3.0, -9.5, f'{shared} (shared)', 1.016)
    else:
        s.text(-0.508, -6.604, 'R', 1.27)
        s.pin('R', 0, -10.16, 'in', rot='R90', dot=True)
    s.items.append('<text x="-2.54" y="2.54" size="1.27" layer="94">&gt;Part</text>')
    s.items.append('<text x="-2.54" y="0" size="1.27" layer="94">&gt;Value</text>')
    return s


def m207x():
    # flop: (gate=Q contact, J, K, C, Q, !Q, clear or None)
    fl = [('E1', 'D1', 'C1', 'B1', 'E1', 'F1', 'A1'), ('H2', 'F2', 'E2', 'D2', 'H2', 'J2', None),
          ('L1', 'K1', 'J1', 'H1', 'L1', 'M1', None), ('P2', 'N2', 'M2', 'L2', 'P2', 'R2', 'K2'),
          ('S1', 'R1', 'P1', 'N1', 'S1', 'U1', None), ('V2', 'U2', 'T2', 'S2', 'V2', 'V1', None)]
    gates, conn = [], []
    for i, (g, j, k, c, q, nq, clr) in enumerate(fl):
        sym = 'JK-FLOP' if clr else ('JK-FLOP-A1' if i < 3 else 'JK-FLOP-K2')
        gates.append((g, sym, (i // 3) * 35.56, -(i % 3) * 25.4, None))
        conn += [(g, 'J', j), (g, 'K', k), (g, 'C', c), (g, '1', q), (g, '0', nq)] + ([(g, 'R', clr)] if clr else [])
    gates += [('G$P1', 'POWER', 71.12, 5.08, 'request'), ('G$T1', 'T1GND', 81.28, 5.08, 'request')]
    conn += [(g, p, pad) for g, _, p, pad in POWER]
    desc = ('M207 six J-K flip-flops (7473), one gate per flop like M206X (use instead of the single-gate M207). '
            'Gates are named after the 1 output contact. A1 clears E1, H2 and L1 (H2 and L1 through on-board jumpers '
            'J1/J2); K2 clears P2, S1 and V2. Clears are pins of gates E1 and P2 only. From the module schematic '
            '(so-much-stuff.com pdp8/trunk/Eagle/projects/DEC/Mxxx/M207/M207.sch); used on PDP-12 KF12-0-CON and MUX (R34).')
    return deviceset('M207X', desc, gates, conn)


M704_IN = [('AF2', 'MB03(1)'), ('AH2', 'MB04(0)'), ('AE2', 'MB05(1)'), ('AD2', 'MB06(0)'), ('AS2', 'MB07(1)'), ('BU1', 'MB07(0)'),
           ('AK2', 'MB08(1)'), ('BV1', 'MB08(0)'), ('BH2', 'IOP1'), ('BL2', 'IOP1(0)'), ('BP2', 'IOP2'), ('BM2', 'IOP2(0)'),
           ('BT2', 'IOP4'), ('BN2', 'INIT')]
M704_OUT = [('AM2', 'PLTR IOT'), ('AU2', '50 INST'), ('AJ2', 'PEN R'), ('AL2', 'PEN L'), ('AN2', 'DRUM UP'), ('AR2', 'DRUM DN'),
            ('AT2', 'PEN UP'), ('AV2', 'PEN DN'), ('AP2', 'FAST DONE'), ('BD2', 'SLOW DONE'), ('BS2', 'FLAG(0)'),
            ('BJ2', '2.5MS'), ('BK2', '35MS'), ('BE2', 'SKIP'), ('BF2', 'INT')]


def m704_symbol():
    return box_symbol('M704-PCL', 'M704 plotter control as one block (quad): device decode (MB 03-08, IOP 1/2/4), six pen/drum '
                      'flip-flops with output drivers, plotter flag, 2.5 ms and 35 ms delays, open-collector skip and interrupt.',
                      'M704', M704_IN, M704_OUT, w=25.4, sub='PLOTTER CONTROL')


def m704():
    gates = [('AJ2', 'M704-PCL', 0, 0, None), ('G$P1', 'POWER', 45.72, 5.08, 'request'), ('G$P2', 'POWER', 55.88, 5.08, 'request'),
             ('G$T1', 'T1GND', 66.04, 5.08, 'request'), ('G$T2', 'T1GND', 76.2, 5.08, 'request')]
    conn = [('AJ2', p, p) for p, _ in M704_IN + M704_OUT] + [(g, p, pad) for g, _, p, pad in QPOWER]
    desc = ('M704 plotter control (quad), drawn as one labelled block. Contacts and functions from the module print '
            '(so-much-stuff.com pdp8/trunk/Eagle/projects/DEC/Mxxx/M704/M704B.pdf, D-CS-M704-0-1 rev E) and PDP-12 '
            'XY12-0-PCL (M05/N05: row M is the A side, row N the B side). SKIP (BE2) and INT (BF2) are open collector. '
            'AB2/BB2 -15V not modelled.')
    d = deviceset('M704', desc, gates, conn).replace('package="H807"', 'package="H807-2"')
    return d.replace('<connect gate="AJ2" pin="BE2" pad="BE2"/>', '<connect gate="AJ2" pin="BE2" pad="BE2"/>')


M905_SIDE2 = ['D2', 'E2', 'F2', 'H2', 'J2', 'K2', 'L2', 'M2', 'N2', 'P2', 'R2', 'S2', 'T2', 'U2', 'V2']


def m905_side2(lib):
    """Add requested CABLE-PIN gates for M905 side-2 contacts D2-V2 (used on KF12-0-PA1, R16)."""
    m = re.search(r'<deviceset name="M905".*?</deviceset>', lib, re.S)
    d = m.group(0)
    if '<gate name="D2"' in d:
        return lib, False
    g = ''.join(f'<gate name="{p}" symbol="CABLE-PIN" x="10.16" y="{f(-2.54 * i)}" addlevel="request"/>\n'
                for i, p in enumerate(M905_SIDE2))
    c = ''.join(f'<connect gate="{p}" pin="P" pad="{p}"/>\n' for p in M905_SIDE2)
    d2 = d.replace('</gates>', g + '</gates>', 1).replace('</connects>', c + '</connects>', 1)
    d2 = d2.replace('Side 2 and power not modelled.',
                    'Side-2 contacts D2-V2 added as requested gates (KF12-0-PA1, R16, where each side-1/side-2 pair is '
                    'jumpered: A1-B1, C1-D1, ... U2-V2). Power not modelled.')
    return lib.replace(d, d2, 1), True


def main():
    path = sys.argv[1]
    lib = open(path, encoding='utf-8').read()
    lib, added = m905_side2(lib)
    if added:
        print('M905: side-2 gates D2-V2 added (request)')
    for sym in [m238_symbol(), m192_symbol(), jk_symbol('JK-FLOP'), jk_symbol('JK-FLOP-A1', 'A1'), jk_symbol('JK-FLOP-K2', 'K2')] + m734_symbols() + m107_symbols():
        lib = replace_symbol(lib, sym)
    for name, build in (('M205', m205), ('M238', m238), ('M734', m734), ('M107', m107), ('M192', m192), ('M207X', m207x)):
        if f'<deviceset name="{name}"' in lib:
            print(name, 'already present; left alone')
            continue
        lib = lib.replace('</devicesets>', build() + '</devicesets>', 1)
        print('added', name)
    open(path, 'w', encoding='utf-8').write(lib)


if __name__ == '__main__':
    main()
