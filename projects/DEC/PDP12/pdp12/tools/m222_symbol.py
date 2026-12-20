#!/usr/bin/env python3
"""m222_symbol.py - the one-symbol M222 (and stand-alone wide AND-NOR symbols) in the dec-m style.

usage: proto_m222.py <dec-m.lbr> <out.lbr> <out.sch>
Writes a scratch library (symbols AND-NOR-2x7, AND-NOR-2x6, AND-NOR-2x8-1, M222-FULL; deviceset M222F on the
H807-2 package with the same pad mapping as dec-m's M222) and a schematic that places one M222F, for viewing.
Internal connections are drawn on layer 94 at 0.15875 mm (0.00625 in), like a pin's drawn line.
"""
import sys, copy, math
import xml.etree.ElementTree as ET

G = 2.54
W_BODY = 0.254          # gate outlines, as in AND-NOR-2-2-2-2
W_INT = 0.15875         # internal connections (0.00625 in)
CURVE_BACK = -112.618477
CURVE_FRONT = 61.928309


def f(v):
    s = f'{v:.4f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


class Sym:
    def __init__(self, name, desc):
        self.e = ET.Element('symbol', name=name)
        ET.SubElement(self.e, 'description').text = desc
        self.pins = []          # (pin name, pad)

    def wire(self, x1, y1, x2, y2, w=W_BODY, curve=None):
        a = dict(x1=f(x1), y1=f(y1), x2=f(x2), y2=f(y2), width=f(w), layer='94')
        if curve:
            a['curve'] = f(curve)
        ET.SubElement(self.e, 'wire', a)

    def line(self, pts, w=W_INT):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.wire(x1, y1, x2, y2, w)

    def dot(self, x, y):
        ET.SubElement(self.e, 'circle', x=f(x), y=f(y), radius='0.3175', width='0.635', layer='94')

    def bubble(self, x, y):
        ET.SubElement(self.e, 'circle', x=f(x), y=f(y), radius='0.635', width=f(W_BODY), layer='94')

    def text(self, x, y, s, size=1.27, align=None, rot=None):
        a = dict(x=f(x), y=f(y), size=f(size), layer='94')
        if align:
            a['align'] = align
        if rot:
            a['rot'] = rot
        ET.SubElement(self.e, 'text', a).text = s

    def pin(self, name, x, y, rot='R0', direction='in', length='middle', pad=None, func=None):
        a = dict(name=name, x=f(x), y=f(y), visible='pad', length=length, direction=direction)
        if rot != 'R0':
            a['rot'] = rot
        if func:
            a['function'] = func
        ET.SubElement(self.e, 'pin', a)
        self.pins.append((name, pad or name))

    def stub(self, x, y, label=None):
        """an internal input drawn like a pin: a 5.08 line from (x,y) to the right"""
        self.wire(x, y, x + 2 * G, y, W_INT)
        if label:
            self.text(x - 0.5, y + 0.3, label, 1.016, 'bottom-right')


PLEN = dict(short=G, middle=2 * G)
OUTV = dict(left=(-1, 0), right=(1, 0), up=(0, 1), down=(0, -1))
PROT = dict(left='R0', right='R180', up='R270', down='R90')


def pin_to(s, name, inner, side, length='short', direction='in', func=None):
    """place a pin whose inner end meets the drawing at `inner`, pointing out to `side`"""
    dx, dy = OUTV[side]
    L = PLEN[length]
    s.pin(name, inner[0] + dx * L, inner[1] + dy * L, rot=PROT[side], direction=direction, length=length, func=func)


def gate(s, bx, cy, ands, nor=True):
    """wide AND-NOR in the AND-NOR-2-2-2-2 style: AND bodies 5.08 tall on a 10.16 pitch (a 5.08 gap),
    left edge at bx. ands: list (top first) of input counts (1 or 2). The OR sits on the middle pair of
    AND outputs (off centre when the count is odd). Returns ([[input points] per AND], output point)."""
    n = len(ands)
    ys = [cy + ((n - 1) / 2 - k) * 4 * G for k in range(n)]
    ins = []
    for yk, k in zip(ys, ands):
        top, bot = yk + G, yk - G
        s.wire(bx, top, bx, bot)
        s.wire(bx, top, bx + G, top)
        s.wire(bx, bot, bx + G, bot)
        s.wire(bx + G, top, bx + 2 * G, yk, curve=-90)
        s.wire(bx + 2 * G, yk, bx + G, bot, curve=-90)
        ins.append([(bx, top), (bx, bot)] if k == 2 else [(bx, yk)])
    for y1, y2 in zip(ys, ys[1:]):
        s.wire(bx + 2 * G, y1, bx + 2 * G, y2, curve=CURVE_BACK)
    m = n // 2
    ya, yb = ys[m - 1], ys[m]
    oc = (ya + yb) / 2
    s.wire(bx + 2 * G, ya, bx + 5 * G, ya)
    s.wire(bx + 2 * G, yb, bx + 5 * G, yb)
    s.wire(bx + 5 * G, ya, bx + 8 * G, oc, curve=-CURVE_FRONT)
    s.wire(bx + 5 * G, yb, bx + 8 * G, oc, curve=CURVE_FRONT)
    tip = bx + 8 * G
    if nor:
        s.bubble(tip + 0.635, oc)
        tip += 1.27
    return ins, (tip, oc)


def pair(s, bx, gates, shared_top, shared_bot):
    """a column of AND-NOR gates (top first) sharing some inputs. gates: list of (cy, ands) where ands is a
    list of input-spec lists: ('pin', pad) | ('int', key) | ('sh', pad). Shared inputs run on vertical lines
    left of the AND bodies, from a pin above the column (shared_top) or below it (shared_bot), staggered.
    Private pins end at xp, with an internal lead to the gate (crossing the verticals).
    Returns per gate ({int key: point}, output point), plus geometry."""
    shared = shared_top + shared_bot
    xv = {nm: bx - G * (1 + i) for i, nm in enumerate(shared)}
    xp = bx - G * (len(shared) + 1)
    res, taps = [], {nm: [] for nm in shared}
    tops, bots = [], []
    for cy, ands in gates:
        ins, out = gate(s, bx, cy, [len(a) for a in ands])
        ints = {}
        for spec, pts in zip(ands, ins):
            for (kind, v), pt in zip(spec, pts):
                if kind == 'pin':
                    s.line([(xp, pt[1]), pt])
                    pin_to(s, v, (xp, pt[1]), 'left', 'middle')
                elif kind == 'int':
                    s.line([(xp, pt[1]), pt])
                    ints[v] = (xp, pt[1])
                else:
                    s.line([(xv[v], pt[1]), pt])
                    taps[v].append(pt[1])
            tops.append(max(p[1] for p in pts)); bots.append(min(p[1] for p in pts))
        res.append((ints, out))
    return res, dict(xv=xv, xp=xp, taps=taps, top=max(tops) + G, bot=min(bots) - G)


def shared_pins(s, geo, shared_top, shared_bot, ytop, ybot):
    """pins for the shared verticals: short pins pointing left, in the private-pin column, on rows above
    the column (from ytop up) or below it (from ybot down). The vertical nearest the gates takes the outermost
    row, so the row leads never cross another vertical."""
    xv, taps, xp = geo['xv'], geo['taps'], geo['xp']
    for k, nm in enumerate(sorted(shared_top, key=lambda n: xv[n])):        # far left on the lowest row
        y = ytop + G * k
        s.line([(xp - G, y), (xv[nm], y), (xv[nm], min(taps[nm]))])
        for t in taps[nm]:
            if t != min(taps[nm]):
                s.dot(xv[nm], t)
        pin_to(s, nm, (xp - G, y), 'left')
    for k, nm in enumerate(sorted(shared_bot, key=lambda n: xv[n])):        # far left on the highest row
        y = ybot - G * k
        s.line([(xp - G, y), (xv[nm], y), (xv[nm], max(taps[nm]))])
        for t in taps[nm]:
            if t != max(taps[nm]):
                s.dot(xv[nm], t)
        pin_to(s, nm, (xp - G, y), 'left')


def flop(s, x, y, name, clk=True):
    """flop box, lower-left corner at (x, y): 10.16 x 12.7. Returns D, C, 1, 0, set (top), clear (bottom) points."""
    s.wire(x, y, x + 4 * G, y)
    s.wire(x + 4 * G, y, x + 4 * G, y + 5 * G)
    s.wire(x + 4 * G, y + 5 * G, x, y + 5 * G)
    s.wire(x, y + 5 * G, x, y)
    s.text(x + 0.762, y + 8.98, 'D')
    s.text(x + 0.762, y + 0.6, 'C')
    s.text(x + 8.6, y + 8.98, '1')
    s.text(x + 8.6, y + 0.6, '0')
    s.text(x + 2 * G, y + 2.9, name, 1.016, 'center')
    return dict(D=(x, y + 4 * G), C=(x, y + G), Q=(x + 4 * G, y + 4 * G), QN=(x + 4 * G, y + G),
                S=(x + 2 * G, y + 5 * G), R=(x + 2 * G, y))


def nand2(s, x, y, nor=True):
    """small 2-input AND (bubble optional), inputs at (x, y+-G), output point returned"""
    s.wire(x, y + 2 * G, x, y - 2 * G)
    s.wire(x, y + 2 * G, x + G, y + 2 * G)
    s.wire(x, y - 2 * G, x + G, y - 2 * G)
    s.wire(x + G, y + 2 * G, x + 3 * G, y, curve=-90)
    s.wire(x + 3 * G, y, x + G, y - 2 * G, curve=-90)
    if nor:
        s.bubble(x + 3 * G + 0.635, y)
        return (x + 3 * G + 1.27, y)
    return (x + 3 * G, y)


def inverter(s, x, y):
    s.wire(x, y + G * 1.5, x, y - G * 1.5)
    s.wire(x, y + G * 1.5, x + 3 * G, y)
    s.wire(x, y - G * 1.5, x + 3 * G, y)
    s.bubble(x + 3 * G + 0.635, y)
    return (x + 3 * G + 1.27, y)


def build_m222():
    s = Sym('M222-FULL', 'M222 tape register (two bits), drawn as one symbol in the layout of PDP-12 TC12-0-LTRA. '
            'Internal connections on layer 94 at 0.15875 mm (0.00625 in), from the module schematic M222B.sch.')
    order = ['TMASU', 'TMA', 'TBN', 'TAC', 'TB']
    clocks = dict(TMASU='AK1', TMA='AU2', TBN='AJ1', TAC='AA1', TB='BT2')
    shB_top, shB_bot = ['BU1', 'BL2', 'BS1'], ['BF1', 'BL1', 'BK1']
    shA_top, shA_bot = ['AE2', 'AL1', 'AD2'], ['AS2', 'AP1', 'AL2']
    bits = [
        dict(n='00', cyA=-50.8, cyB=-50.8 + 2 * G,
             B=[[('pin', 'BN2'), ('pin', 'BM2')], [('pin', 'BP2'), ('sh', 'BU1')], [('pin', 'BK2'), ('sh', 'BL2')],
                [('pin', 'BJ2'), ('sh', 'BS1')], [('pin', 'BR1'), ('sh', 'BF1')], [('pin', 'BM1'), ('sh', 'BL1')],
                [('sh', 'BK1'), ('int', 'TB')]],
             outB='BN1', outA='AN2', bus='BV2', q=dict(TMASU='AR1', TMA='AT2', TBN='AU1', TAC='AN1', TB='BP1'),
             qn=dict(TAC='AJ2')),
        dict(n='01', cyA=-152.4, cyB=-152.4,
             B=[[('pin', 'BH2'), ('sh', 'BU1')], [('pin', 'BJ1'), ('sh', 'BL2')], [('pin', 'BC1'), ('sh', 'BS1')],
                [('pin', 'BH1'), ('sh', 'BF1')], [('pin', 'BE1'), ('sh', 'BL1')], [('sh', 'BK1'), ('int', 'TB')]],
             outB='BB1', outA='BB2', bus='BR2', q=dict(TMASU='AH1', TMA='AD1', TBN='AK2', TAC='AH2', TB='BD1'),
             qn=dict(TAC='AB1')),
    ]
    for b, (p1, p2) in zip(bits, ((('AS1', 'AR2')), ('AB2', 'AC1'))):
        b['A'] = [[('pin', p1), ('pin', p2)], [('pin', 'AM2' if b['n'] == '00' else 'AE1'), ('sh', 'AE2')],
                  [('pin', 'AM1' if b['n'] == '00' else 'AF2'), ('sh', 'AL1')], [('pin', 'AP2' if b['n'] == '00' else 'AF1')],
                  [('sh', 'AD2'), ('int', 'RWB')], [('sh', 'AS2'), ('int', 'TMA')], [('sh', 'AP1'), ('int', 'TMASU')],
                  [('sh', 'AL2'), ('int', 'TAC')]]
    bxB, bxA = 30.48, 119.38
    resB, geoB = pair(s, bxB, [(b['cyB'], b['B']) for b in bits], shB_top, shB_bot)
    resA, geoA = pair(s, bxA, [(b['cyA'], b['A']) for b in bits], shA_top, shA_bot)
    xpA, xpB = geoA['xp'], geoB['xp']
    lane_order = ['TAC', 'TMASU', 'TMA', 'RWB', 'TB']           # top to bottom
    chx = dict(TAC=xpA - G, TMASU=xpA - 2 * G, TMA=xpA - 3 * G, RWB=xpA - 4 * G, TB=xpB - G)
    ax = bxA + 20 * G                                  # clear of group A, room for BA1's label
    adder, fl = {}, {}
    for i, b in enumerate(bits):
        (intsB, outB), (intsA, outA) = resB[i], resA[i]
        b['ints'] = dict(intsA, **intsB)
        cyA = b['cyA']
        gbot = min(cyA - 38.1, b['cyB'] - (len(b['B']) - 1) * 2 * G - G)
        b['lanes'] = {k: gbot - 2 * G - j * G for j, k in enumerate(lane_order)}
        # group B output: over the top of group A (above its shared pins) to the adder
        laneB = (geoA['top'] + G * (len(shA_top) + 2)) if i == 0 else (cyA + 38.1 + 2 * G)
        vx = outB[0] + 1.5 * G                                   # corner on the 2.54 grid
        s.line([outB, (vx, outB[1]), (vx, laneB), (ax, laneB), (ax, cyA + 4 * G), (ax + 2 * G, cyA + 4 * G)])
        s.dot(vx, outB[1])
        pin_to(s, b['outB'], (vx, outB[1]), 'right', direction='out')
        tx = math.ceil(outA[0] / G) * G + G                     # just past the gate, on the grid
        s.line([outA, (ax + 2 * G, outA[1])])
        s.dot(tx, outA[1])
        s.line([(tx, outA[1]), (tx, outA[1] - 5 * G)])
        pin_to(s, b['outA'], (tx, outA[1] - 5 * G), 'right', direction='out')
        bx0, by0, bx1, by1 = ax + 2 * G, cyA - 2 * G, ax + 7 * G, cyA + 6 * G
        for (x1, y1, x2, y2) in ((bx0, by0, bx1, by0), (bx1, by0, bx1, by1), (bx1, by1, bx0, by1), (bx0, by1, bx0, by0)):
            s.wire(x1, y1, x2, y2)
        s.text((bx0 + bx1) / 2, cyA + 2 * G, 'Σ', 1.778, 'center')
        s.text(bx1 - 0.5, by1 - 1.6, 'CO', 1.016, 'bottom-right')
        s.text(bx1 - 0.5, by0 + 0.5, 'CI', 1.016, 'bottom-right')
        adder[b['n']] = dict(co=(bx1 - G, by1), ci=(bx1 - G, by0))
        busy = cyA + 2 * G
        s.line([(bx1, busy), (bx1 + 2 * G, busy)])
        inv_out = inverter(s, bx1 + 2 * G, busy)
        busx = round((inv_out[0] + 2 * G) / G) * G
        s.line([inv_out, (busx, busy)])
        s.dot(busx, busy)
        pin_to(s, b['bus'], (busx, busy), 'right', direction='out')
        FX0, FDX = busx + 18 * G, 25 * G                  # room for the bit-01 bus label before the first clock line
        fy = cyA - 9 * G
        tap_y = fy + 7 * G
        s.line([(busx, busy), (busx, tap_y), (FX0 + 4 * FDX + 6 * G - G, tap_y)])
        b['fy'], b['FX0'] = fy, FX0
        for j, k in enumerate(order):
            fx = FX0 + j * FDX + (6 * G if j >= 4 else 0)
            p = flop(s, fx, fy, {'TMASU': 'TMA SU'}.get(k, k))
            fl[(b['n'], k)] = p
            s.line([(fx - G, tap_y), (fx - G, p['D'][1]), p['D']])
            if j < len(order) - 1:
                s.dot(fx - G, tap_y)
            s.line([p['C'], (fx - 2 * G, p['C'][1])])
            q = p['Q']
            rx, ry = q[0] + G, q[1] + 5 * G                      # riser above Q, pin to the right
            s.line([q, (rx, q[1]), (rx, ry)])
            pin_to(s, b['q'][k], (rx, ry), 'right', direction='out')
            if k in b['qn']:
                qn = p['QN']
                s.line([qn, (qn[0] + 2 * G, qn[1])])
                pin_to(s, b['qn'][k], (qn[0] + 2 * G, qn[1]), 'right', direction='out')
            if k != 'TBN':
                jx = q[0] + G
                s.dot(jx, q[1])
                ly = b['lanes'][k]
                tx, ty = b['ints'][k]
                s.line([(jx, q[1]), (jx, ly), (chx[k], ly), (chx[k], ty), (tx, ty)])
    FX0 = bits[0]['FX0']
    clk_x = {k: FX0 + j * 25 * G + (6 * G if j >= 4 else 0) - 2 * G for j, k in enumerate(order)}
    ybot = min(bits[1]['lanes'].values()) - 2 * G
    shared_pins(s, geoB, shB_top, shB_bot, geoB['top'] + G, ybot)
    shared_pins(s, geoA, shA_top, shA_bot, geoA['top'] + G, ybot)
    ycl = min(bits[1]['lanes'].values()) - 2 * G                 # first clock row, below the bit-01 lanes
    clk_y = {k: ycl - j * G for j, k in enumerate(order + ['LOAD', 'SHIFT'])}
    ylo = min(clk_y.values())
    for k in order:
        x = clk_x[k]
        s.line([(x, fl[('00', k)]['C'][1]), (x, clk_y[k])])
        s.dot(x, fl[('01', k)]['C'][1])
        pin_to(s, clocks[k], (x, clk_y[k]), 'left')
    co0, ci0, co1, ci1 = adder['00']['co'], adder['00']['ci'], adder['01']['co'], adder['01']['ci']
    s.line([co1, ci0])
    s.line([ci1, (ci1[0], ci1[1] - 5 * G)])
    pin_to(s, 'BA1', (ci1[0], ci1[1] - 5 * G), 'left')
    s.line([co0, (co0[0], co0[1] + G)])
    pin_to(s, 'AV2', (co0[0], co0[1] + G), 'right', direction='out')
    # RWB: flop per bit, jam-loaded from TB through two NANDs (set/clear), clocked by SHIFT, D = next bit
    rwb_x = FX0 + 5 * 25 * G + 24 * G
    rw = {}
    for b in bits:
        fy = b['fy']
        p = flop(s, rwb_x, fy, 'RWB')
        rw[b['n']] = p
        tb = fl[(b['n'], 'TB')]
        sn = nand2(s, rwb_x - 6 * G, fy + 7 * G)            # TB input branches off TB's riser
        cn = nand2(s, rwb_x - 6 * G, fy - 4 * G)
        s.line([sn, (p['S'][0], sn[1]), p['S']])
        s.line([cn, (p['R'][0], cn[1]), p['R']])
        tq, tqn = tb['Q'], tb['QN']
        s.line([(tq[0] + G, fy + 8 * G), (rwb_x - 6 * G, fy + 8 * G)])
        s.dot(tq[0] + G, fy + 8 * G)
        s.line([tqn, (tqn[0] + 3 * G, tqn[1]), (tqn[0] + 3 * G, fy - 3 * G), (rwb_x - 6 * G, fy - 3 * G)])
        b['load'] = [(rwb_x - 6 * G, fy + 6 * G), (rwb_x - 6 * G, fy - 5 * G)]
        b['shift'] = p['C']
        # RWB 1 back to its AND in group A
        q = p['Q']
        jx = q[0] + G
        ly = b['lanes']['RWB']
        tx, ty = b['ints']['RWB']
        s.line([q, (jx, q[1]), (jx, ly), (chx['RWB'], ly), (chx['RWB'], ty), (tx, ty)])
        s.dot(jx, q[1])
    lx, sx = rwb_x - 8 * G, rwb_x - 2 * G
    l00, l01 = bits[0]['load'], bits[1]['load']
    s.line([l00[0], (lx, l00[0][1]), (lx, clk_y['LOAD'])])
    for pnt in (l00[1], l01[0], l01[1]):
        s.line([pnt, (lx, pnt[1])])
        s.dot(lx, pnt[1])
    pin_to(s, 'BF2', (lx, clk_y['LOAD']), 'left')
    sh00, sh01 = bits[0]['shift'], bits[1]['shift']
    s.line([sh00, (sx, sh00[1]), (sx, clk_y['SHIFT'])])
    s.line([sh01, (sx, sh01[1])])
    s.dot(sx, sh01[1])
    pin_to(s, 'BE2', (sx, clk_y['SHIFT']), 'left')
    d01, q01, d00 = rw['01']['D'], rw['01']['Q'], rw['00']['D']
    avx = rwb_x - 10 * G                                    # left of the LOAD line, room for the label
    s.line([(avx, d01[1]), d01])
    pin_to(s, 'AV1', (avx, d01[1]), 'left')
    rx2 = q01[0] + 2 * G                                   # clear of RWB 00's feedback drop at x+G
    s.line([(q01[0] + G, q01[1]), (rx2, q01[1])])
    s.dot(rx2, q01[1])
    pin_to(s, 'BD2', (rx2, q01[1]), 'right', direction='out')
    s.line([(rx2, q01[1]), (rx2, d00[1] - 13 * G), (d00[0] - G, d00[1] - 13 * G), (d00[0] - G, d00[1]), d00])
    # RWB OUT (BV1): AND-NOR of (RWB 00 1, PHASE) and (RWB 00 0, PHASE inverted); PHASE on BS2
    q00, qn00 = rw['00']['Q'], rw['00']['QN']
    obx, oy = rwb_x + 12 * G, bits[0]['fy'] + 20 * G
    ins, outO = gate(s, obx, oy, [2, 2])
    (iq, iph), (iqn, iphn) = ins
    s.line([(q00[0] + G, q00[1]), (q00[0] + 3 * G, q00[1]), (q00[0] + 3 * G, iq[1]), iq])
    s.line([qn00, (qn00[0] + 4 * G, qn00[1]), (qn00[0] + 4 * G, iqn[1]), iqn])
    px, py = obx - 9 * G, oy + 8 * G
    pin_to(s, 'BS2', (px, py), 'left')
    s.line([(px, py), (px + 2 * G, py)])
    iv = inverter(s, px + 2 * G, py)
    s.dot(px + G, py)
    s.line([(px + G, py), (px + G, iph[1]), iph])
    s.line([iv, (iv[0] + G, iv[1]), (iv[0] + G, iphn[1]), (obx - G, iphn[1]), iphn])
    bvx = math.ceil(outO[0] / G) * G + G                    # onto the 2.54 grid
    s.line([outO, (bvx, outO[1])])
    pin_to(s, 'BV1', (bvx, outO[1]), 'right', direction='out')
    vx_, vy_ = FX0 + 2 * 25 * G, bits[0]['cyA'] + 12 * G           # above bit 00's flops, below the RWB OUT gate
    s.text(vx_, vy_, '>Part', 1.778)
    s.text(vx_, vy_ - 3, '>Value', 1.778)
    return s


def build_andnor(n_and, ones=()):
    s = Sym(f'AND-NOR-2x{n_and}' + ('-1' if ones else ''), f'{n_and}-wide AND-NOR (2-input ANDs'
            + (', one single-input' if ones else '') + '), in the style of AND-NOR-2-2-2-2. Prototype.')
    ins, out = gate(s, -4 * G, 0, [1 if k in ones else 2 for k in range(n_and)], nor=False)
    for k, pts in enumerate(ins):
        for pt, ab in zip(pts, 'AB'):
            pin_to(s, f'IN{k + 1}{ab}', pt, 'left', 'middle')
    pin_to(s, 'OUT', out, 'right', 'middle', direction='oc', func='dot')
    s.text(0, -(n_and * 2 * G) - 2, '>Part', 1.778)
    s.text(0, -(n_and * 2 * G) - 4.5, '>Value', 1.778)
    return s

def main(declib, outlbr, outsch):
    dm = ET.parse(declib).getroot()
    pk = [p for p in dm.find('drawing/library/packages') if p.get('name') == 'H807-2'][0]
    base = dm.find('drawing/library/devicesets')
    m222 = [d for d in base if d.get('name') == 'M222'][0]
    syms = [build_andnor(7), build_andnor(6), build_andnor(8, ones=(3,)), build_m222()]
    full = syms[-1]
    lib = ET.Element('library', name='m222-proto')
    ET.SubElement(lib, 'description').text = 'Prototype M222 symbols (scratch)'
    pks = ET.SubElement(lib, 'packages'); pks.append(copy.deepcopy(pk))
    se = ET.SubElement(lib, 'symbols')
    for s in syms:
        se.append(s.e)
    for sname in ('POWER', 'PULL-UP', 'T1GND'):
        se.append(copy.deepcopy([x for x in dm.find('drawing/library/symbols') if x.get('name') == sname][0]))
    dss = ET.SubElement(lib, 'devicesets')
    ds = ET.SubElement(dss, 'deviceset', name='M222F', prefix='M')
    ET.SubElement(ds, 'description').text = 'M222 tape register, one-symbol prototype (pads as dec-m M222).'
    gates = ET.SubElement(ds, 'gates')
    ET.SubElement(gates, 'gate', name='M', symbol='M222-FULL', x='0', y='0')
    for g in m222.iter('gate'):
        if g.get('symbol') in ('POWER', 'PULL-UP', 'T1GND'):
            gates.append(copy.deepcopy(g))
    devs = ET.SubElement(ds, 'devices')
    dev = ET.SubElement(devs, 'device', name='', package='H807-2')
    cons = ET.SubElement(dev, 'connects')
    used = set()
    for name, pad in full.pins:
        ET.SubElement(cons, 'connect', gate='M', pin=name, pad=pad)
        used.add(pad)
    for c in next(m222.iter('device')).iter('connect'):
        if c.get('gate') in [g.get('name') for g in m222.iter('gate') if g.get('symbol') in ('POWER', 'PULL-UP', 'T1GND')]:
            cons.append(copy.deepcopy(c))
            used.add(c.get('pad'))
    ET.SubElement(dev, 'technologies').append(ET.Element('technology', name=''))
    allpads = {p.get('name') for p in pk.iter('pad')} | {p.get('name') for p in pk.iter('smd')}
    print('pins on M222-FULL:', len(full.pins), ' pads unused:', sorted(allpads - used))
    hdr = '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">\n'
    layers = copy.deepcopy(dm.find('drawing/layers'))
    def doc(inner):
        e = ET.Element('eagle', version='6.6.0'); d = ET.SubElement(e, 'drawing')
        ET.SubElement(d, 'settings').append(ET.Element('setting', alwaysvectorfont='no'))
        ET.SubElement(d, 'grid', distance='0.1', unitdist='inch', unit='inch', style='lines', multiple='1',
                      display='no', altdistance='0.01', altunitdist='inch', altunit='inch')
        d.append(copy.deepcopy(layers)); d.append(inner); return e
    open(outlbr, 'w').write(hdr + ET.tostring(doc(lib), encoding='unicode'))
    sch = ET.Element('schematic')
    ET.SubElement(sch, 'libraries').append(copy.deepcopy(lib))
    ET.SubElement(sch, 'attributes'); ET.SubElement(sch, 'variantdefs'); ET.SubElement(sch, 'classes').append(
        ET.Element('class', number='0', name='default', width='0', drill='0'))
    parts = ET.SubElement(sch, 'parts')
    ET.SubElement(parts, 'part', name='AB17', library='m222-proto', deviceset='M222F', device='', value='M222')
    sheets = ET.SubElement(sch, 'sheets'); sh = ET.SubElement(sheets, 'sheet')
    ET.SubElement(sh, 'plain'); inst = ET.SubElement(sh, 'instances')
    IX, IY = 50.8, 330.2
    ET.SubElement(inst, 'instance', part='AB17', gate='M', x=f(IX), y=f(IY))
    ET.SubElement(sh, 'busses'); nets_e = ET.SubElement(sh, 'nets')
    # D-size frame so the renderer scales the page; every pin gets its LTRA net: a stub and a label
    pl = sh.find('plain')
    for x1, y1, x2, y2 in ((0, 0, 863.6, 0), (863.6, 0, 863.6, 558.8), (863.6, 558.8, 0, 558.8), (0, 558.8, 0, 0)):
        ET.SubElement(pl, 'wire', x1=f(x1), y1=f(y1), x2=f(x2), y2=f(y2), width='0.254', layer='94')
    import json, os
    names = json.load(open('/tmp/ab17nets.json')) if os.path.exists('/tmp/ab17nets.json') else {}
    L = dict(short=G, middle=2 * G)
    OUT = {'R0': (-1, 0), 'R180': (1, 0), 'R90': (0, -1), 'R270': (0, 1)}
    for pe in full.e.iter('pin'):
        nm = pe.get('name')
        net = names.get(nm, nm)
        if nm in ('BN1', 'AN2', 'BB1', 'BB2'):
            net = 'LTRA TEST POINT ' + nm + ' H'
        if net in ('NC', 'GND'):
            continue
        dx, dy = OUT[pe.get('rot', 'R0')]
        x0, y0 = IX + float(pe.get('x')), IY + float(pe.get('y'))
        x1, y1 = x0 + dx * 2 * G, y0 + dy * 2 * G
        nn = net.replace(' ', '_')
        n = next((e for e in nets_e if e.get('name') == nn), None)
        if n is None:
            n = ET.SubElement(nets_e, 'net', name=nn, **{'class': '0'})
        sg = ET.SubElement(n, 'segment')
        ET.SubElement(sg, 'pinref', part='AB17', gate='M', pin=nm)
        ET.SubElement(sg, 'wire', x1=f(x0), y1=f(y0), x2=f(x1), y2=f(y1), width='0.1524', layer='91')
        rot = {(-1, 0): 'R180', (1, 0): 'R0', (0, -1): 'R270', (0, 1): 'R90'}[(dx, dy)]
        ET.SubElement(sg, 'label', x=f(x1), y=f(y1), size='1.778', layer='95', rot=rot)
    open(outsch, 'w').write(hdr + ET.tostring(doc(sch), encoding='unicode'))
    # stand-alone gates: symbol-only devicesets, placed side by side
    lib2 = copy.deepcopy(lib)
    d2 = lib2.find('devicesets')
    for sname in ('AND-NOR-2x7', 'AND-NOR-2x6', 'AND-NOR-2x8-1'):
        ds = ET.SubElement(d2, 'deviceset', name=sname, prefix='G')
        ET.SubElement(ET.SubElement(ds, 'gates'), 'gate', name='G', symbol=sname, x='0', y='0')
        dv = ET.SubElement(ET.SubElement(ds, 'devices'), 'device', name='')
        ET.SubElement(dv, 'technologies').append(ET.Element('technology', name=''))
    sch2 = copy.deepcopy(sch)
    sch2.find('libraries').clear(); sch2.find('libraries').append(lib2)
    pr = sch2.find('parts'); pr.clear()
    ins = sch2.find('sheets/sheet/instances'); ins.clear()
    sch2.find('sheets/sheet/nets').clear()
    for i, sname in enumerate(('AND-NOR-2x7', 'AND-NOR-2x6', 'AND-NOR-2x8-1')):
        ET.SubElement(pr, 'part', name=f'G{i+1}', library='m222-proto', deviceset=sname, device='', value=sname)
        ET.SubElement(ins, 'instance', part=f'G{i+1}', gate='G', x=f(60 + 90 * i), y='140')
    open(outsch.replace('.sch', '-gates.sch'), 'w').write(hdr + ET.tostring(doc(sch2), encoding='unicode'))


if __name__ == '__main__':
    main(*sys.argv[1:4])
