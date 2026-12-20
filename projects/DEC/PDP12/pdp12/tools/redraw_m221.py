#!/usr/bin/env python3
"""Redraw dec-m's M221 DEC-style, as on EP12-0-PRA..PRF, from the module schematic (Mxxx/M221/M221D.sch).

Per bit (even bit = upper on the prints = bit 0 of the pair) one gate draws what DEC draws wired together:
the 8-way partial-sum select (AND-OR-INVERT, output PS contact), the 6-way shift-left select (output to a
test-point contact), the 7482 adder half, and the 4-way bus select (SHIFT RIGHT, NO SHIFT, SHIFT LEFT, LSW
through its inverter) onto the register bus. Pins are named after their contacts. Contacts shared by both
bits are pins of the even-bit gate; the odd-bit gate names them as "(shared)" text. The flops (MA, PC, MB,
AC), the address match, AC = MB and carry OK gates keep their names and are redrawn.

  HD1  M221-BIT0  even bit (REG BUS out = AD1)          HV2  M221-BIT1  odd bit (REG BUS out = AV2)
  HA1  M221-MATCH address match (all inputs internal)   JS2  M221-ACEQMB   JU2  M221-CYOK
  HP2, JH2  PIN-OUT, addlevel request: the shift-left select outputs (contacts AP2, BH2; test points)

usage: redraw_m221.py dec-m.lbr
"""
import re
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from decsym import Sym, and_stack, replace_symbol, G, f  # noqa: E402

P, T = 'pin', 'text'
SRC = 'Checked against the module schematic (so-much-stuff.com .../Mxxx/M221/M221D.sch).'


def sh(pad):
    return (T, pad + ' (shared)')


def inverter(s, x_in, y, pin_name):
    """pin at x_in (pointing right) -> inverter triangle -> output at x_in + 15.24 (bubble included)."""
    s.pin(pin_name, x_in, y, 'in', length='middle')
    a = x_in + 5.08
    s.wire(a, y + 2.54, a, y - 2.54); s.wire(a, y + 2.54, a + 6.35, y); s.wire(a, y - 2.54, a + 6.35, y)
    s.circle(a + 7.112, y, 0.762)
    return a + 7.874


def bit(even):
    k = 0 if even else 1
    name = f'M221-BIT{k}'
    s = Sym(name, f'{"Even" if even else "Odd"} bit of an M221 register pair as drawn on PDP-12 EP12-0-PRA..PRF: partial-sum '
            'select, shift-left select, adder half and register-bus select, wired as inside the module. '
            + ('Holds the contacts shared by both bits. ' if even else 'Shared contacts are pins of the even-bit gate (HD1). ') + SRC)
    if even:
        sum_rows = [[(P, 'BL2'), (P, 'AN1')], [(P, 'AV1'), (P, 'AL1')], [(P, 'AK1'), (T, 'PC(1)')], [(P, 'AD2'), (P, 'AE2')],
                    [(P, 'AR1'), (T, 'MA(1)')], [(P, 'AP1'), (T, 'MB(1)')], [(P, 'AF2')], [(T, 'AC(1)'), (P, 'AJ1')]]
        aox_rows = [[(P, 'BD1'), (T, 'MB(0)'), (T, 'AC(1)')], [(P, 'AT2'), (T, 'AC(1)')], [(P, 'BH1'), (T, 'AC(0)')],
                    [(P, 'AS2'), (P, 'AR2')], [(P, 'AU1')], [(P, 'BE1'), (T, 'MB(1)'), (T, 'AC(0)')]]
        ps, tp, adder, other_adder, out = 'BT2', 'AP2', 'AH2', 'AK2', 'AD1'
    else:
        sum_rows = [[sh('BL2'), (P, 'BP1')], [sh('AV1'), (P, 'BL1')], [sh('AK1'), (T, 'PC(1)')], [sh('AD2'), (P, 'BM1')],
                    [(P, 'BM2'), (T, 'MA(1)')], [(P, 'BP2'), (T, 'MB(1)')], [(P, 'BN1')], [(T, 'AC(1)'), sh('AJ1')]]
        aox_rows = [[sh('BD1'), (T, 'MB(0)'), (T, 'AC(1)')], [sh('AT2'), (T, 'AC(1)')], [sh('BH1'), (T, 'AC(0)')],
                    [sh('AS2'), (P, 'BJ1')], [(P, 'BK1')], [sh('BE1'), (T, 'MB(1)'), (T, 'AC(0)')]]
        ps, tp, adder, other_adder, out = 'BV2', 'BH2', 'AK2', 'AH2', 'AV2'
    DXA, DXB = 81.28, 203.2
    sx, sy = and_stack(s, sum_rows)
    ax, ay = and_stack(s, aox_rows, dx=DXA)
    L, R, TOP, BOT = 106.68, 121.92, 5.08, -35.56
    # partial sum: bubble, PS contact hanging down, then over the shift-left stack into the adder
    s.circle(sx + 0.762, sy, 0.762)
    s.wire(sx + 1.524, sy, 15.24, sy)
    s.circle(15.24, sy, 0.35)
    s.wire(15.24, sy, 15.24, sy - 2.54)
    s.pin(ps, 15.24, sy - 7.62, 'out', rot='R90', length='middle')
    s.wire(15.24, sy, 15.24, 7.62); s.wire(15.24, 7.62, 101.6, 7.62); s.wire(101.6, 7.62, 101.6, -7.62); s.wire(101.6, -7.62, L, -7.62)
    s.text(17.0, 8.3, 'PARTIAL SUM', 1.016)
    # shift-left select into the adder (its output reaches contact tp, a test point)
    s.circle(ax + 0.762, ay, 0.762)
    s.wire(ax + 1.524, ay, L, ay)
    s.text(ax + 3.0, ay + 0.6, tp, 1.016)
    # adder
    s.wire(L, TOP, R, TOP); s.wire(R, TOP, R, BOT); s.wire(R, BOT, L, BOT); s.wire(L, BOT, L, TOP)
    s.text(L + 2.54, -15.24 + 2.0, 'ADD', 1.778)
    s.text(L + 0.8, -32.5, 'CARRY FROM BIT 1' if even else 'CARRY TO BIT 0', 0.8128)
    s.pin(adder, 127, -15.24, 'out', rot='R180', length='middle')
    if even:
        s.pin('AH1', 114.3, 10.16, 'out', rot='R270', dot=True, length='middle')
    else:
        s.pin('AM1', 114.3, -40.64, 'in', rot='R90', dot=True, length='middle')
    # register-bus select, LSW through its inverter
    if even:
        bus_rows = [[(P, 'AE1'), (P, 'AB1')], [(P, 'AJ2'), (T, adder)], [(P, 'AF1'), (T, other_adder)], [(P, 'AC1'), None]]
        lsw = 'AN2'
    else:
        bus_rows = [[sh('AC1'), None], [sh('AJ2'), (T, adder)], [sh('AF1'), (P, 'AL2')], [sh('AE1'), (T, other_adder)]]
        lsw = 'AM2'
    # the inverted LSW input: the stack is drawn with a placeholder text, then the inverter wired to it
    li = [i for i, r in enumerate(bus_rows) if r[1] is None][0]
    rows = [[r[0], r[1] if r[1] else (T, '')] for r in bus_rows]
    bx, by = and_stack(s, rows, dx=DXB)
    y_lsw = -li * 3 * G - G
    x_out = inverter(s, DXB - 55.88, y_lsw, lsw)
    s.wire(x_out, y_lsw, DXB - 10.16, y_lsw)
    s.pin(out, DXB + 15.24, by, 'out', rot='R180', dot=True, length='middle')
    s.text(-12.7, 12.7, '>Part'); s.text(0, 12.7, '>Value')
    return s


def flop(name, c, one, zero):
    s = Sym(name, 'M221 register flop as drawn on PDP-12 EP12-0-PRA..PRF: D from the register bus (inside the module), '
            + ('clock C (shared by both bits), ' if c else 'clock on the even-bit flop, ') + 'outputs 1/0 as used. ' + SRC)
    s.wire(-5.08, 7.62, 5.08, 7.62); s.wire(5.08, 7.62, 5.08, -5.08); s.wire(5.08, -5.08, -5.08, -5.08); s.wire(-5.08, -5.08, -5.08, 7.62)
    s.text(-4.318, 4.572, 'D'); s.text(-4.318, -3.048, 'C'); s.text(3.556, 4.572, '1'); s.text(3.556, -3.302, '0')
    s.text(-2.54, 2.54, '>Part'); s.text(-2.54, 0, '>Value')
    s.text(-5.6 - 0.86 * 7, 4.6, 'REG BUS', 1.016)
    if c:
        s.pin('C', -10.16, -2.54, 'in', length='middle')
    else:
        s.text(-5.6 - 0.86 * 12, -3.0, 'CLK (shared)', 1.016)
    if one:
        s.pin('1', 10.16, 5.08, 'out', rot='R180', length='middle')
    if zero:
        s.pin('0', 10.16, -2.54, 'out', rot='R180', length='middle')
    return s


def internal_aoi(name, desc, rows):
    s = Sym(name, desc + ' ' + SRC)
    tx, ty = and_stack(s, [[(T, a), (T, b)] for a, b in rows])
    s.pin('OUT', tx + 5.08, ty, 'out', rot='R180', dot=True, length='middle')
    s.text(2.54, 2.54 + G, '>Part'); s.text(2.54, 2.54, '>Value')
    return s


def main():
    path = sys.argv[1]
    lib = open(path).read()
    syms = [bit(True), bit(False),
            flop('M221-FF-C10', True, True, True), flop('M221-FF-C0', True, False, True),
            flop('M221-FF-10', False, True, True), flop('M221-FF-0', False, False, True),
            internal_aoi('M221-MATCH', 'M221 address match as drawn on PDP-12 EP12-0-PRA..PRF: MA against the LSW (console '
                         'switch) bits of both bits; the LSW contacts are pins of the bit gates (AN2 on HD1, AM2 on HV2).',
                         [('LSW1 inv', 'MA1(1)'), ('MA0(0)', 'LSW0'), ('LSW1', 'MA1(0)'), ('MA0(1)', 'LSW0 inv')]),
            internal_aoi('M221-ACEQMB', 'M221 AC = MB over both bits (output low when equal), as drawn on EP12-0-PRA..PRF.',
                         [('AC0(0)', 'MB0(1)'), ('MB1(1)', 'AC1(0)'), ('AC0(1)', 'MB0(0)'), ('AC1(1)', 'MB1(0)')]),
            internal_aoi('M221-CYOK', 'M221 carry OK over both bits, as drawn on EP12-0-PRA..PRF (PS = partial sum, low true).',
                         [('AC0(0)', 'PS0'), ('PS1', 'AC1(0)'), ('AC0(1)', 'PS0 inv'), ('AC1(1)', 'PS1 inv')])]
    for s in syms:
        lib = replace_symbol(lib, s)
    old = re.search(r'<deviceset name="M221".*?</deviceset>', lib, re.S).group(0)
    gates_old = dict(re.findall(r'<gate name="([^"]+)" (symbol="[^"]+" x="[^"]+" y="[^"]+"[^/]*)/>', old))
    conns_old = re.findall(r'<connect gate="([^"]+)" pin="([^"]+)" pad="([^"]+)"/>', old)
    keep = ['HS1', 'JB1', 'JF1', 'HB2', 'JN2', 'JE2', 'JR2', 'JJ2', 'G$P1', 'G$P2', 'G$T1', 'G$T2']
    pinpads = {}
    for g in syms[:2]:
        for pn in re.findall(r'<pin name="([^"]+)"', g.xml()):
            pinpads.setdefault(g.name, []).append(pn)
    gates = ([('HD1', 'symbol="M221-BIT0" x="0" y="0"'), ('HV2', 'symbol="M221-BIT1" x="0" y="-76.2"')]
             + [(g, gates_old[g]) for g in keep]
             + [('HA1', 'symbol="M221-MATCH" x="254" y="0"'), ('JS2', 'symbol="M221-ACEQMB" x="254" y="-40.64"'),
                ('JU2', 'symbol="M221-CYOK" x="254" y="-81.28"'),
                ('HP2', 'symbol="PIN-OUT" x="290" y="0" addlevel="request"'), ('JH2', 'symbol="PIN-OUT" x="290" y="-5.08" addlevel="request"')])
    conns = [(g, p, p) for g in ('HD1',) for p in pinpads['M221-BIT0']] + [(g, p, p) for g in ('HV2',) for p in pinpads['M221-BIT1']]
    conns += [c for c in conns_old if c[0] in keep]
    conns += [('HA1', 'OUT', 'AA1'), ('JS2', 'OUT', 'BS2'), ('JU2', 'OUT', 'BU2'), ('HP2', 'P$2', 'AP2'), ('JH2', 'P$2', 'BH2')]
    pads = [c[2] for c in conns]
    assert len(pads) == len(set(pads)), sorted(p for p in pads if pads.count(p) > 1)
    old_pads = sorted(set(c[2] for c in conns_old))
    assert sorted(set(pads)) == old_pads, (set(old_pads) ^ set(pads))
    head = re.search(r'<deviceset name="M221"[^>]*>\s*<description>.*?</description>', old, re.S).group(0)
    head = re.sub(r'<description>.*?</description>', '<description>' + (
        'M221 register pair (two bits: partial-sum and shift-left selects, adder, register-bus select, MA/PC/MB/AC flops, '
        'address match, AC = MB, carry OK), drawn as on PDP-12 EP12-0-PRA..PRF. ' + SRC + ' Gates HD1/HV2 are the two bits; '
        'HP2/JH2 (shift-left select outputs, test points) are requested gates.').replace('&', '&amp;') + '</description>', head, flags=re.S)
    pkg = re.search(r'<device name="[^"]*" package="([^"]+)"', old).group(1)
    new = (head + '\n<gates>\n' + '\n'.join(f'<gate name="{g}" {a}/>' for g, a in gates)
           + f'\n</gates>\n<devices>\n<device name="" package="{pkg}">\n<connects>\n'
           + '\n'.join(f'<connect gate="{g}" pin="{p}" pad="{d}"/>' for g, p, d in conns)
           + '\n</connects>\n<technologies>\n<technology name=""/>\n</technologies>\n</device>\n</devices>\n</deviceset>')
    lib = lib.replace(old, new)
    for o in ('M221-SUM0', 'M221-SUM1', 'M221-AOX0', 'M221-AOX1', 'M221-ADD0', 'M221-ADD1', 'M221-BUS0', 'M221-BUS1', 'M221-OUT'):
        if f'symbol="{o}"' not in lib:
            lib = re.sub(r'<symbol name="%s">.*?</symbol>\n?' % o, '', lib, flags=re.S)
    open(path, 'w').write(lib)
    print('ok', len(pads), 'pads')


if __name__ == '__main__':
    main()
