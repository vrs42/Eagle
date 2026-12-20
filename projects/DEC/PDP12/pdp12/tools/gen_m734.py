#!/usr/bin/env python3
"""gen_m734.py - add the one-gate M734 to dec-m.lbr; the five-gate version becomes M734X.

usage: gen_m734.py <dec-m.lbr>      (edits in place; safe to re-run)

New symbol M734 (gate M), following the M734 data sheet and PDP-12 KF12-0-IO1: the code-select AND (AD2-AK2)
gates IOP 1/2/4 (AM2/AN2/AP2) into the three strobes AA1/AB1/AC1, and each strobe's line is drawn on into the
top of its word block (A, B, C), as the print draws PA1/PB1/PC1. The three word blocks share one line into the
open-collector bus drivers BA1-BN1 (low-true). Internal connections are layer 94, 0.15875 mm. The AL2 +3 V
source and the power gates stay separate, copied from M734X.
"""
import sys, os, re, html, copy
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m222_symbol as M

G = M.G
CODE_IN = ['AD2', 'AE2', 'AF2', 'AH2', 'AJ2', 'AK2']
IOP = [('AM2', 'IOP1', 'AA1', 'A'), ('AN2', 'IOP2', 'AB1', 'B'), ('AP2', 'IOP4', 'AC1', 'C')]
WORDS = {'A': ['AF1', 'AH1', 'AJ1', 'AK1', 'AL1', 'AM1', 'AN1', 'AP1', 'AR1', 'AS1', 'AU1', 'AV1'],
         'B': ['AD1', 'AE1', 'AR2', 'AS2', 'AT2', 'AU2', 'AV2', 'BD2', 'BE2', 'BF2', 'BU1', 'BV1'],
         'C': ['BH2', 'BJ2', 'BK2', 'BL2', 'BM2', 'BN2', 'BP2', 'BR2', 'BS2', 'BT2', 'BU2', 'BV2']}
BUS = ['BA1', 'BB1', 'BC1', 'BD1', 'BE1', 'BF1', 'BH1', 'BJ1', 'BK1', 'BL1', 'BM1', 'BN1']
NAME = 'M734'


def box(s, x0, y0, x1, y1):
    for (a, b, c, d) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        s.wire(a, b, c, d)


def build():
    s = M.Sym(NAME, 'M734 I/O bus input multiplexer: device selector strobes into words A/B/C, one bus driver.')
    # code-select AND: 6 inputs, body G .. -7G, tip at (6G, -3G)
    top, bot = G, -7 * G
    s.wire(0, top, 0, bot); s.wire(0, top, 2 * G, top); s.wire(0, bot, 2 * G, bot)
    s.wire(2 * G, top, 2 * G, bot, curve=-180)
    tip = (6 * G, -3 * G)
    for i, pad in enumerate(CODE_IN):
        M.pin_to(s, pad, (0, -i * G), 'left', 'middle')
    s.text(0.6, -3 * G, 'CODE', 1.016, 'center-left')
    jx = tip[0] + G
    s.line([tip, (jx, tip[1])])
    bx = jx + 2 * G
    ys = [-10 * G - k * 4 * G for k in range(3)]
    # word blocks
    W, pitch = 4 * G, 44 * G
    wtop = ys[-1] - 5 * G
    wbot = wtop - 13 * G
    xs = {'A': 14 * G, 'B': 14 * G + pitch, 'C': 14 * G + 2 * pitch}
    ybus = wbot - 2 * G
    for yk, (pad, txt, opad, w) in zip(ys, IOP):
        t, b = yk + G, yk - G
        s.wire(bx, t, bx, b); s.wire(bx, t, bx + G, t); s.wire(bx, b, bx + G, b)
        s.wire(bx + G, t, bx + 2 * G, yk, curve=-90); s.wire(bx + 2 * G, yk, bx + G, b, curve=-90)
        s.line([(0, t), (bx, t)])
        M.pin_to(s, pad, (0, t), 'left', 'middle')
        s.text(bx - 0.4, t + 0.3, txt, 1.016, 'bottom-right')
        s.line([(jx, b), (bx, b)])
        # strobe: out of the AND, a junction with the pin, then on into the top of the word block
        cx = xs[w] + W / 2
        s.line([(bx + 2 * G, yk), (cx, yk), (cx, wtop)])
        s.dot(cx, yk)
        M.pin_to(s, opad, (cx, yk), 'right', 'short', direction='out')
    s.line([(jx, tip[1]), (jx, ys[-1] - G)])
    for yk in ys[:-1]:
        s.dot(jx, yk - G)
    for w, pads in WORDS.items():
        x0 = xs[w]
        box(s, x0, wtop, x0 + W, wbot)
        for i, pad in enumerate(pads):
            y = wtop - (i + 1) * G
            M.pin_to(s, pad, (x0, y), 'left', 'short')
            s.text(x0 + 0.5, y, str(i), 1.016, 'center-left')
        s.text(x0 + W / 2 + 0.9, (wtop + wbot) / 2, 'WORD ' + w, 1.016, 'center')
        s.line([(x0 + W / 2, wbot), (x0 + W / 2, ybus)])
        if w != 'A':
            s.dot(x0 + W / 2, ybus)
    # bus drivers: open collector, low true
    dx0 = xs['C'] + W + 6 * G
    box(s, dx0, wtop, dx0 + W, wbot)
    s.line([(xs['A'] + W / 2, ybus), (dx0 + W / 2, ybus), (dx0 + W / 2, wbot)])
    for i, pad in enumerate(BUS):
        y = wtop - (i + 1) * G
        M.pin_to(s, pad, (dx0 + W, y), 'right', 'short', direction='oc', func='dot')
        s.text(dx0 + W - 0.5, y, str(i), 1.016, 'center-right')
    s.text(dx0 + W / 2 - 0.9, (wtop + wbot) / 2, 'I/O BUS', 1.016, 'center')
    s.text(xs['A'] + W + 4 * G, ys[0] + 3 * G, '>Part', 1.778)
    s.text(xs['A'] + W + 4 * G, ys[0] + 0.5 * G, '>Value', 1.778)
    return s


def main(lbr):
    s = open(lbr).read()
    if f'<deviceset name="{NAME}X"' not in s:
        s = s.replace(f'<deviceset name="{NAME}" ', f'<deviceset name="{NAME}X" ', 1)
        a = s.index(f'<deviceset name="{NAME}X"')
        m = re.search(r'<description>', s[a:])
        s = s[:a + m.end()] + html.escape('Five-gate version of M734 (selector, words A/B/C, bus as separate gates). ') + s[a + m.end():]
    root = ET.fromstring(s.split('\n', 2)[2] if s.startswith('<?xml') else s)
    old = [d for d in root.find('drawing/library/devicesets') if d.get('name') == NAME + 'X'][0]
    sym = build()
    ds = ET.Element('deviceset', name=NAME, prefix=old.get('prefix'))
    ET.SubElement(ds, 'description').text = (
        'M734 I/O bus input multiplexer (quad), from the M734 data sheet and its use on PDP-12 KF12-0-IO1: the '
        'code-select AND (AD2-AK2) gates IOP 1/2/4 (AM2/AN2/AP2) into the strobes AA1/AB1/AC1, each drawn on into its '
        'word block (A: AF1-AV1, B: AD1-BV1, C: BH2-BV2); a high data input pulls the matching open-collector bus '
        'output BA1-BN1 low during its strobe. AL2 is a +3 V source for unused inputs (separate gate). '
        'M734X is the five-gate form.')
    gates = ET.SubElement(ds, 'gates')
    ET.SubElement(gates, 'gate', name='M', symbol=NAME, x='0', y='0')
    keep = [g for g in old.iter('gate') if g.get('symbol') in ('PULL-UP', 'POWER', 'T1GND')]
    for g in keep:
        gates.append(copy.deepcopy(g))
    od = next(old.iter('device'))
    dev = ET.SubElement(ET.SubElement(ds, 'devices'), 'device', name=od.get('name'), package=od.get('package'))
    cons = ET.SubElement(dev, 'connects')
    for name, pad in sym.pins:
        ET.SubElement(cons, 'connect', gate='M', pin=name, pad=pad)
    kn = {g.get('name') for g in keep}
    for c in od.iter('connect'):
        if c.get('gate') in kn:
            cons.append(copy.deepcopy(c))
    dev.append(copy.deepcopy(od.find('technologies')))
    oldp = {c.get('pad') for c in od.iter('connect') if c.get('gate') not in kn}
    newp = {p for _, p in sym.pins}
    if oldp != newp:
        sys.exit(f'pad mismatch: only old {sorted(oldp - newp)}, only new {sorted(newp - oldp)}')
    s = re.sub(rf'<symbol name="{NAME}">.*?</symbol>\n?', '', s, flags=re.S)
    i = s.index('</symbols>'); s = s[:i] + ET.tostring(sym.e, encoding='unicode') + '\n' + s[i:]
    s = re.sub(rf'<deviceset name="{NAME}" .*?</deviceset>\n?', '', s, flags=re.S)
    i = s.index('</devicesets>'); s = s[:i] + ET.tostring(ds, encoding='unicode') + '\n' + s[i:]
    open(lbr, 'w').write(s)
    print(f'{NAME}: {len(sym.pins)} pins in gate M + {len(keep)} kept gates; {NAME}X kept')


if __name__ == '__main__':
    main(sys.argv[1])
