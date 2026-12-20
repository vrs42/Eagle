#!/usr/bin/env python3
"""gen_m107.py - add the merged-DEV/DEC M107 to dec-m.lbr; the three-gate version becomes M107X.

usage: gen_m107.py <dec-m.lbr>      (edits in place; safe to re-run)

New symbol M107 (gate M), drawn as on PDP-12 KF12-0-IO1: the 8-input device-code AND (AD2-AK2, BD2, BE2)
drives AD1, and AD1's line is also the second input of the six gating ANDs (IOP 1/2/4 on AM2/AN2/AP2, BMB 09-11
on AA1/AB1/AC1) that feed the IOT decoder (twelve low-true outputs). The print shows that line without a contact,
so it is drawn as an internal connection (layer 94, 0.15875 mm). The independent BF2/AV2 -> BP1 gate stays a
separate gate (BP1, symbol M107-CLR) with the power gates, all copied from M107X.
"""
import sys, os, re, html, copy
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m222_symbol as M          # Sym, pin_to, dot, G, W_INT ...

G = M.G
OUTS = [('BH2', 'RES'), ('BM2', '2'), ('BJ2', '3-1'), ('BN2', '3-2'), ('BS2', '4-4'), ('BK2', '5-1'),
        ('BT2', '5-4'), ('BP2', '6-2'), ('BU2', '6-4'), ('BL2', '7-1'), ('BR2', '7-2'), ('BV2', '7-4')]
DEV_IN = ['AD2', 'AE2', 'AF2', 'AH2', 'AJ2', 'AK2', 'BD2', 'BE2']
GATE_IN = [('AM2', 'IOP1'), ('AN2', 'IOP2'), ('AP2', 'IOP4'), ('AA1', 'B09'), ('AB1', 'B10'), ('AC1', 'B11')]


def build():
    s = M.Sym('M107', 'M107 device selector: device AND (AD1) gating the IOT decoder, as drawn on KF12-0-IO1.')
    # device-code AND: 8 inputs at 2.54 pitch, body 0..5.08 straight then a half circle to the tip
    top, bot = G, -9 * G
    s.wire(0, top, 0, bot); s.wire(0, top, 2 * G, top); s.wire(0, bot, 2 * G, bot)
    s.wire(2 * G, top, 2 * G, bot, curve=-180)
    tip = (2 * G + (top - bot) / 2, (top + bot) / 2)          # (17.78, -10.16)
    for i, pad in enumerate(DEV_IN):
        M.pin_to(s, pad, (0, -i * G), 'left', 'middle')
    jx = tip[0] + G                                          # junction: AD1 out to the right, line down
    s.line([tip, (jx, tip[1])])
    s.dot(jx, tip[1])
    M.pin_to(s, 'AD1', (jx, tip[1]), 'right', direction='out')
    # six gating ANDs (narrow, 5.08 tall), pin input on top, the device line on the bottom input
    bx = jx + 2 * G
    taps = []
    ys = [-12 * G - k * 4 * G for k in range(6)]
    for yk, (pad, txt) in zip(ys, GATE_IN):
        t, b = yk + G, yk - G
        s.wire(bx, t, bx, b); s.wire(bx, t, bx + G, t); s.wire(bx, b, bx + G, b)
        s.wire(bx + G, t, bx + 2 * G, yk, curve=-90); s.wire(bx + 2 * G, yk, bx + G, b, curve=-90)
        s.line([(0, t), (bx, t)])
        M.pin_to(s, pad, (0, t), 'left', 'middle')
        s.text(bx - 0.4, t + 0.3, txt, 1.016, 'bottom-right')
        s.line([(jx, b), (bx, b)])
        taps.append(b)
    s.line([(jx, tip[1]), (jx, taps[-1])])
    for y in taps[:-1]:
        s.dot(jx, y)
    # decoder box with twelve low-true outputs
    dx0, dx1 = bx + 4 * G, bx + 10 * G
    oy = [ys[0] + 2 * G - k * 2 * G for k in range(12)]
    by1, by0 = oy[0] + 2 * G, oy[-1] - 2 * G
    for (x1, y1, x2, y2) in ((dx0, by0, dx1, by0), (dx1, by0, dx1, by1), (dx1, by1, dx0, by1), (dx0, by1, dx0, by0)):
        s.wire(x1, y1, x2, y2)
    for yk in ys:
        s.line([(bx + 2 * G, yk), (dx0, yk)])
    for y, (pad, txt) in zip(oy, OUTS):
        M.pin_to(s, pad, (dx1, y), 'right', 'short', direction='out', func='dot')
        s.text(dx1 - 0.6, y - 0.5, txt, 1.016, 'bottom-right')
    s.text((dx0 + dx1) / 2, by1 + 1.0, 'IOT DEC', 1.27, 'bottom-center')
    s.text(dx0, by0 - 3.0, '>Part', 1.778)
    s.text(dx0, by0 - 5.5, '>Value', 1.778)
    return s


def main(lbr):
    s = open(lbr).read()
    if '<deviceset name="M107X"' not in s:
        s = s.replace('<deviceset name="M107" ', '<deviceset name="M107X" ', 1)
        a = s.index('<deviceset name="M107X"')
        m = re.search(r'<description>', s[a:])
        s = s[:a + m.end()] + html.escape('Three-gate version of M107 (DEV, DEC, CLR as separate gates). ') + s[a + m.end():]
    root = ET.fromstring(s.split('\n', 2)[2] if s.startswith('<?xml') else s)
    old = [d for d in root.find('drawing/library/devicesets') if d.get('name') == 'M107X'][0]
    sym = build()
    ds = ET.Element('deviceset', name='M107', prefix=old.get('prefix'))
    ET.SubElement(ds, 'description').text = (
        'M107 device selector (quad), from its use on PDP-12 KF12-0-IO1 (no module schematic found): device-code AND '
        '(AD2-AK2, BD2, BE2) into AD1, whose line also gates IOP 1/2/4 (AM2/AN2/AP2) and BMB 09-11 (AA1/AB1/AC1) into '
        'the IOT decoder (twelve low-true outputs); drawn as one gate with that internal connection. The BF2/AV2 -> BP1 '
        'gate is separate (gate BP1). Power pins assumed standard. M107X is the three-gate form.')
    gates = ET.SubElement(ds, 'gates')
    ET.SubElement(gates, 'gate', name='M', symbol='M107', x='0', y='0')
    keep = [g for g in old.iter('gate') if g.get('symbol') in ('M107-CLR', 'POWER', 'T1GND')]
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
    s = re.sub(r'<symbol name="M107">.*?</symbol>\n?', '', s, flags=re.S)
    i = s.index('</symbols>'); s = s[:i] + ET.tostring(sym.e, encoding='unicode') + '\n' + s[i:]
    s = re.sub(r'<deviceset name="M107" .*?</deviceset>\n?', '', s, flags=re.S)
    i = s.index('</devicesets>'); s = s[:i] + ET.tostring(ds, encoding='unicode') + '\n' + s[i:]
    open(lbr, 'w').write(s)
    print(f'M107: {len(sym.pins)} pins in gate M + {len(keep)} kept gates; M107X kept')


if __name__ == '__main__':
    main(sys.argv[1])
