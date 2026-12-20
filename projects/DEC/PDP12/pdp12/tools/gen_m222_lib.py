#!/usr/bin/env python3
"""Replace the provisional pin-per-contact M222 in dec-m.lbr with a functional M222.

Source: so-much-stuff.com Eagle/projects/DEC/Mxxx/M222/M222B.sch (module schematic).
Two tape-register bits per module (even bit = upper on the PDP-12 LTRx prints, odd bit = lower).
Gates are drawn the way DEC draws the module on TC12-0-LTRA..LTRF and are named after their
output contact; a flop with no output contact is named RWB0. Contacts shared by both bits are
pins of the even-bit gates only; the odd-bit gates show them as contact-name text on a stub.
Internal-only connections (flop outputs into the gating, adder inputs, TB->RWB load) and the odd-bit
ends of shared contacts are drawn as text at the symbol body, with no lead, so they do not look like open inputs.

usage: gen_m222_lib.py dec-m.lbr
"""
import re
import sys

G = 2.54


def f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')


class Sym:
    def __init__(self, name, desc):
        self.name, self.desc, self.items = name, desc, []

    def wire(self, x1, y1, x2, y2, curve=None):
        c = f' curve="{f(curve)}"' if curve else ''
        self.items.append(f'<wire x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" width="0.254" layer="94"{c}/>')

    def text(self, x, y, t, size=1.27, align=None):
        a = f' align="{align}"' if align else ''
        t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        self.items.append(f'<text x="{f(x)}" y="{f(y)}" size="{f(size)}" layer="94"{a}>{t}</text>')

    def circle(self, x, y, r):
        self.items.append(f'<circle x="{f(x)}" y="{f(y)}" radius="{f(r)}" width="0.254" layer="94"/>')

    def pin(self, name, x, y, direction, rot=None, dot=False, length='short'):
        r = f' rot="{rot}"' if rot else ''
        d = ' function="dot"' if dot else ''
        self.items.append(f'<pin name="{name}" x="{f(x)}" y="{f(y)}" visible="pad" length="{length}" direction="{direction}"{d}{r}/>')

    def xml(self):
        return (f'<symbol name="{self.name}">\n<description>{self.desc}</description>\n'
                + '\n'.join(self.items) + '\n</symbol>')


def and_or(name, desc, rows, s=None, dx=0.0, prefix='', out=True):
    """rows: list of (upper, lower); each is ('pin', name) | ('text', label) | None.
    A row with lower None is a one-input gate (both inputs tied). Output pin OUT (inverted).
    With s/dx/prefix/out=False the stack is drawn into an existing symbol, shifted by dx, pins prefixed,
    and (tip_x, tip_y) of the inverted output is returned instead of a symbol."""
    own = s is None
    if own:
        s = Sym(name, desc)
    W, X = s.wire, s.text

    def wire(x1, y1, x2, y2, curve=None):
        W(x1 + dx, y1, x2 + dx, y2, curve)

    def text(x, y, t, size=1.27, align=None):
        X(x + dx, y, t, size, align)
    P_ = s.pin

    def pin(nm, x, y, d, rot=None, dot=False, length='short'):
        P_(prefix + nm, x + dx, y, d, rot, dot, length)
    mids = []
    for i, (up, lo) in enumerate(rows):
        y = -i * 3 * G          # upper input
        top, bot = y + G / 2, y - G - G / 2
        mid = y - G / 2 if lo else y
        if not lo:
            top, bot = y + G, y - G
        # AND body
        wire(-10.16, top, -10.16, bot)
        wire(-10.16, top, -7.62, top)
        wire(-10.16, bot, -7.62, bot)
        wire(-7.62, top, -7.62, bot, curve=-180)
        for (kind, val), yy in ((up, y), (lo, y - G)) if lo else ((up, y),):
            if kind == 'pin':
                pin(val, -12.7, yy, 'in')
            else:
                # internal or shared input: no lead (it is not a place to wire); text right-justified at the body
                t = val + ' (shared)' if re.fullmatch(r'[AB][A-V][12]', val) else val
                text(-10.7 - 0.86 * len(t), yy - 0.5, t, 1.016)
        wire(-7.62 + (top - bot) / 2, mid, 0, mid)
        mids.append(mid)
    ytop, ybot = mids[0], mids[-1]
    yc = round(((ytop + ybot) / 2) / G) * G
    wire(0, ytop + G, 0, ybot - G, curve=-30)                 # OR back edge
    wire(0, ytop + G, 10.16, yc, curve=-50)                   # OR front, upper
    wire(0, ybot - G, 10.16, yc, curve=50)                    # OR front, lower
    for m in mids:
        wire(0, m, 0.6, m)
    if not out:
        return 10.16 + dx, yc
    pin('OUT', 15.24, yc, 'out', rot='R180', dot=True, length='middle')
    text(2.54, ytop + 2 * G, '>Part', 1.27)
    text(2.54, ytop + G, '>Value', 1.27)
    return s


def flop(name, desc, d=None, c=None, one=True, zero=None, top=None, d_label='TAPE BUS', c_label='CLK (shared)'):
    """DEC-style D flop box. d/c/zero/top: pin name, or None (internal stub/absent); top = extra pin."""
    s = Sym(name, desc)
    s.wire(-5.08, 7.62, 5.08, 7.62); s.wire(5.08, 7.62, 5.08, -5.08)
    s.wire(5.08, -5.08, -5.08, -5.08); s.wire(-5.08, -5.08, -5.08, 7.62)
    s.text(-4.318, 4.572, 'D'); s.text(-4.318, -3.048, 'C')
    s.text(3.556, 4.572, '1'); s.text(3.556, -3.302, '0')
    s.text(-2.54, 2.54, '>Part'); s.text(-2.54, 0, '>Value')
    if d:
        s.pin(d, -10.16, 5.08, 'in', length='middle')
    else:
        s.text(-5.6 - 0.86 * len(d_label), 4.6, d_label, 1.016)       # internal, no lead
    if c:
        s.pin(c, -10.16, -2.54, 'in', length='middle')
    else:
        s.text(-5.6 - 0.86 * len(c_label), -3.0, c_label, 1.016)       # shared clock, pin on the even-bit flop
    if one:
        s.pin('1', 10.16, 5.08, 'out', rot='R180', length='middle')
    if zero:
        s.pin('0', 10.16, -2.54, 'out', rot='R180', length='middle')
    if top:
        s.pin(top, 0, 12.7, 'in', rot='R270', length='middle')
    return s


def box(name, desc, ins, outs, label):
    s = Sym(name, desc)
    n = max(len(ins), len(outs), 2)
    h = n * G
    s.wire(-5.08, G, 5.08, G); s.wire(5.08, G, 5.08, G - h - G)
    s.wire(5.08, G - h - G, -5.08, G - h - G); s.wire(-5.08, G - h - G, -5.08, G)
    s.text(-2.54, -G * (n / 2), label, 1.778)
    s.text(-5.08, 2 * G - 0.5, '>Part'); s.text(-5.08, -h - 2 * G, '>Value')
    for i, (p, dot) in enumerate(ins):
        s.pin(p, -10.16, -i * G, 'in', dot=dot, length='middle')
    for i, (p, dot) in enumerate(outs):
        s.pin(p, 10.16, -i * G, 'out', rot='R180', dot=dot, length='middle')
    return s


def bit_symbol(name, desc, b_rows, a_rows, even):
    """One register bit as DEC draws it: B-group stack (left) and A-group stack (right) into the bit's half
    of the 2-bit adder; the gating outputs (contacts BN1/AN2 or BB1/BB2, test points) are internal wires."""
    s = Sym(name, desc)
    DXA = 81.28
    bx, by = and_or(None, None, b_rows, s=s, dx=0, prefix='B_', out=False)
    ax, ay = and_or(None, None, a_rows, s=s, dx=DXA, prefix='A_', out=False)
    L, R, TOP, BOT = 106.68, 121.92, 5.08, -35.56
    for tx, ty in ((bx, by), (ax, ay)):
        s.circle(tx + 0.762, ty, 0.762)
    tpb, tpa = ('BN1', 'AN2') if even else ('BB1', 'BB2')
    # A output straight into the adder; B output over the top of the A stack
    s.wire(ax + 1.524, ay, L, ay)
    s.text(ax + 3.0, ay + 0.6, tpa, 1.016)
    s.wire(bx + 1.524, by, bx + 5.08, by)
    s.wire(bx + 5.08, by, bx + 5.08, 7.62)
    s.wire(bx + 5.08, 7.62, 101.6, 7.62)
    s.wire(101.6, 7.62, 101.6, -7.62)
    s.wire(101.6, -7.62, L, -7.62)
    s.text(bx + 2.0, by + 0.6, tpb, 1.016)
    s.wire(L, TOP, R, TOP); s.wire(R, TOP, R, BOT); s.wire(R, BOT, L, BOT); s.wire(L, BOT, L, TOP)
    s.text(L + 2.54, -15.24, 'ADD', 1.778)
    s.text(L + 0.8, -32.5, 'CARRY FROM BIT 1' if even else 'CARRY TO BIT 0', 0.8128)
    s.text(L, 8.89, '>Part', 1.27); s.text(L + 7.62, 8.89, '>Value', 1.27)
    s.pin('BUS', 127, 0, 'out', rot='R180', length='middle')
    if even:
        s.pin('CO', 127, -5.08, 'out', rot='R180', dot=True, length='middle')
    else:
        s.pin('CI', 114.3, -40.64, 'in', rot='R90', dot=True, length='middle')
    return s


P, T = 'pin', 'text'
D = 'M222 tape register (two bits) as drawn on PDP-12 TC12-0-LTRA..LTRF; from the M222 module schematic (M222B.sch).'
B0 = [((P, 'EN_INSTR'), (P, 'INSTR')), ((P, 'AC'), (P, 'EN_AC')), ((P, 'MW'), (P, 'EN_MW')),
      ((P, 'ST'), (P, 'EN_ST')), ((P, 'UN'), (P, 'EN_UN')), ((P, 'GP'), (P, 'EN_GP')), ((T, 'TB(1)'), (P, 'EN_TB'))]
A0 = [((P, 'MB'), (P, 'EN_MB')), ((P, 'ST'), (P, 'EN_ST')), ((T, 'RWB(1)'), (P, 'EN_RWB')),
      ((P, 'TBN'), (P, 'EN_TBN')), ((T, 'TMA(1)'), (P, 'EN_TMA')), ((T, 'TMA SU(1)'), (P, 'EN_TMASU')),
      ((P, 'MSC'), None), ((T, 'TAC(1)'), (P, 'EN_TAC'))]
B1 = [((P, 'AC'), (T, 'BU1')), ((P, 'MW'), (T, 'BL2')), ((P, 'ST'), (T, 'BS1')),
      ((P, 'UN'), (T, 'BF1')), ((P, 'GP'), (T, 'BL1')), ((T, 'TB(1)'), (T, 'BK1'))]
A1 = [((P, 'MB'), (P, 'EN_MB')), ((P, 'ST'), (T, 'AE2')), ((T, 'RWB(1)'), (T, 'AD2')),
      ((P, 'TBN'), (T, 'AL1')), ((T, 'TMA(1)'), (T, 'AS2')), ((T, 'TMA SU(1)'), (T, 'AP1')),
      ((P, 'MSC'), None), ((T, 'TAC(1)'), (T, 'AL2'))]
syms = [
    bit_symbol('M222-BIT0', D + ' Even (more significant) bit: B-group and A-group AND-OR-INVERT source selects (pins B_*, A_*; '
               'they hold the enables shared by both bits) into the adder; BUS = register tape bus, CO = carry out of the pair.', B0, A0, True),
    bit_symbol('M222-BIT1', D + ' Odd bit: B-group and A-group source selects (shared enables are pins of the even bit) into the '
               'adder; CI = carry in of the pair; BUS = register tape bus.', B1, A1, False),
    flop('M222-FF-C1', D + ' D flop, D = tape bus (internal), clock shared by both bits.', c='C'),
    flop('M222-FF-C10', D + ' D flop with 0 output, D = tape bus (internal), clock shared by both bits.', c='C', zero=True),
    flop('M222-FF-1', D + ' D flop, D = tape bus (internal), clock on the even-bit flop.'),
    flop('M222-FF-10', D + ' D flop with 0 output, D = tape bus (internal), clock on the even-bit flop.', zero=True),
    flop('M222-RWB0', D + ' RWB shift flop, even bit: D = odd-bit RWB (internal); shift clock and TB load (preset/clear from TB) shared by both bits.',
         c='SHIFT', one=False, top='LOAD', d_label='RWB ODD'),
    flop('M222-RWB1', D + ' RWB shift flop, odd bit: serial input D; preset/clear from TB under LOAD (internal).', d='D', c_label='SHIFT (shared)'),
    box('M222-RWBOUT', D + ' RWB serial output: even-bit RWB (internal) gated by PHASE.', [('PHASE', False)], [('OUT', False)], 'RWB'),
]

# gate, symbol, x, y, {pin: pad}
gates = [
    ('BV2', 'M222-BIT0', 0, 0, dict(B_EN_INSTR='BN2', B_INSTR='BM2', B_AC='BP2', B_EN_AC='BU1', B_MW='BK2', B_EN_MW='BL2',
                                    B_ST='BJ2', B_EN_ST='BS1', B_UN='BR1', B_EN_UN='BF1', B_GP='BM1', B_EN_GP='BL1', B_EN_TB='BK1',
                                    A_MB='AS1', A_EN_MB='AR2', A_ST='AM2', A_EN_ST='AE2', A_EN_RWB='AD2', A_TBN='AM1', A_EN_TBN='AL1',
                                    A_EN_TMA='AS2', A_EN_TMASU='AP1', A_MSC='AP2', A_EN_TAC='AL2', BUS='BV2', CO='AV2')),
    ('BR2', 'M222-BIT1', 0, -55.88, dict(B_AC='BH2', B_MW='BJ1', B_ST='BC1', B_UN='BH1', B_GP='BE1',
                                         A_MB='AB2', A_EN_MB='AC1', A_ST='AE1', A_TBN='AF2', A_MSC='AF1', CI='BA1', BUS='BR2')),
    ('AR1', 'M222-FF-C1', 0, -111.76, {'C': 'AK1', '1': 'AR1'}),
    ('AT2', 'M222-FF-C1', 25.4, -111.76, {'C': 'AU2', '1': 'AT2'}),
    ('AU1', 'M222-FF-C1', 50.8, -111.76, {'C': 'AJ1', '1': 'AU1'}),
    ('AN1', 'M222-FF-C10', 76.2, -111.76, {'C': 'AA1', '1': 'AN1', '0': 'AJ2'}),
    ('BP1', 'M222-FF-C1', 101.6, -111.76, {'C': 'BT2', '1': 'BP1'}),
    ('RWB0', 'M222-RWB0', 127, -111.76, {'SHIFT': 'BE2', 'LOAD': 'BF2'}),
    ('AH1', 'M222-FF-1', 0, -137.16, {'1': 'AH1'}),
    ('AD1', 'M222-FF-1', 25.4, -137.16, {'1': 'AD1'}),
    ('AK2', 'M222-FF-1', 50.8, -137.16, {'1': 'AK2'}),
    ('AH2', 'M222-FF-10', 76.2, -137.16, {'1': 'AH2', '0': 'AB1'}),
    ('BD1', 'M222-FF-1', 101.6, -137.16, {'1': 'BD1'}),
    ('BD2', 'M222-RWB1', 127, -137.16, {'D': 'AV1', '1': 'BD2'}),
    ('BV1', 'M222-RWBOUT', 162.56, -111.76, dict(PHASE='BS2', OUT='BV1')),
    ('BU2', 'PULL-UP', 190.5, -30.48, {'P$1': 'BU2'}),
    # gating outputs: contacts used as test points; internal to the BIT symbols, available on request
    ('AN2', 'PIN-OUT', 190.5, 0, {'P$2': 'AN2'}, 'request'),
    ('BN1', 'PIN-OUT', 190.5, -5.08, {'P$2': 'BN1'}, 'request'),
    ('BB2', 'PIN-OUT', 190.5, -10.16, {'P$2': 'BB2'}, 'request'),
    ('BB1', 'PIN-OUT', 190.5, -15.24, {'P$2': 'BB1'}, 'request'),
]
power = [('G$P1', 'POWER', {'GND': 'AC2', 'VCC': 'AA2'}), ('G$P2', 'POWER', {'GND': 'BC2', 'VCC': 'BA2'}),
         ('G$T1', 'T1GND', {'GND': 'AT1'}), ('G$T2', 'T1GND', {'GND': 'BT1'})]


def main():
    path = sys.argv[1]
    lib = open(path).read()
    lib = re.sub(r'<deviceset name="M222".*?</deviceset>\n?', '', lib, flags=re.S)
    for old in ('M222-AOX0', 'M222-AOX1', 'M222-BOX0', 'M222-BOX1', 'M222-ADD0', 'M222-ADD1'):
        lib = re.sub(r'<symbol name="%s">.*?</symbol>\n?' % old, '', lib, flags=re.S)
    for s in syms:
        lib = re.sub(r'<symbol name="%s">.*?</symbol>\n?' % re.escape(s.name), '', lib, flags=re.S)
    sx = '\n'.join(s.xml() for s in syms) + '\n'
    lib = lib.replace('</symbols>', sx + '</symbols>', 1)
    g = [f'<gate name="{t[0]}" symbol="{t[1]}" x="{f(t[2])}" y="{f(t[3])}"' + (f' addlevel="{t[5]}"' if len(t) > 5 else '') + '/>' for t in gates]
    g += [f'<gate name="{n}" symbol="{sym}" x="{f(200 + 10 * i)}" y="20" addlevel="request"/>' for i, (n, sym, _) in enumerate(power)]
    c = [f'<connect gate="{n}" pin="{p}" pad="{pad}"/>' for n, _, _, _, m, *_ in gates for p, pad in m.items()]
    c += [f'<connect gate="{n}" pin="{p}" pad="{pad}"/>' for n, _, m in power for p, pad in m.items()]
    used = [pad for _, _, _, _, m, *_ in gates for pad in m.values()] + [pad for _, _, m in power for pad in m.values()]
    assert len(used) == len(set(used)), 'pad used twice'
    ds = ('<deviceset name="M222" prefix="M222_">\n<description>M222 tape register module (double height, two bits: TMA SET UP, TMA, TBN, TAC, TB, RWB '
          'flops, two AND-OR source selects per bit, 2-bit adder onto the register tape bus, RWB shift with TB load). From the M222 module schematic '
          '(so-much-stuff.com .../Eagle/projects/DEC/Mxxx/M222/M222B.sch), drawn as on PDP-12 TC12-0-LTRA..LTRF. Gates are named after their output '
          'contact (RWB0 has none); contacts shared by both bits are on the even-bit gates. BU2 is a +3V pull-up. All 72 contacts are used.</description>\n'
          '<gates>\n' + '\n'.join(g) + '\n</gates>\n<devices>\n<device name="" package="H807-2">\n<connects>\n'
          + '\n'.join(c) + '\n</connects>\n<technologies>\n<technology name=""/>\n</technologies>\n</device>\n</devices>\n</deviceset>\n')
    lib = lib.replace('</devicesets>', ds + '</devicesets>', 1)
    open(path, 'w').write(lib)
    allpads = [a + b + n for a in 'AB' for b in 'ABCDEFHJKLMNPRSTUV' for n in '12']
    print('pads used', len(used), 'unused', ' '.join(p for p in allpads if p not in used))


if __name__ == '__main__':
    main()
