#!/usr/bin/env python3
"""Apply the module-schematic checks of 2026-12-07 to dec-m.lbr (see dec-m-CHANGES.txt).

usage: fix_provisional.py dec-m.lbr
"""
import re
import sys

SRC = 'so-much-stuff.com pdp8/trunk/Eagle/projects/DEC'


def sub1(s, old, new):
    assert s.count(old) == 1, old[:80]
    return s.replace(old, new)


def set_desc(s, ds, new):
    pat = re.compile(r'(<deviceset name="%s"[^>]*>\s*<description>)(.*?)(</description>)' % re.escape(ds), re.S)
    assert len(pat.findall(s)) == 1, ds
    return pat.sub(lambda m: m.group(1) + new + m.group(3), s)


def get_desc(s, ds):
    return re.search(r'<deviceset name="%s"[^>]*>\s*<description>(.*?)</description>' % re.escape(ds), s, re.S).group(1)


def add_symbol(s, xml):
    name = re.search(r'<symbol name="([^"]+)"', xml).group(1)
    assert f'<symbol name="{name}">' not in s, name
    return s.replace('</symbols>', xml + '\n</symbols>', 1)


def main():
    path = sys.argv[1]
    s = open(path).read()

    # ---- verified, description only -------------------------------------------------------
    for ds, sch in (('M212', 'Mxxx/M212/M212B.sch'), ('M221', 'Mxxx/M221/M221D.sch'), ('M169', 'Mxxx/M169/M169B.sch')):
        d = get_desc(s, ds)
        assert d.startswith('PROVISIONAL '), ds
        s = set_desc(s, ds, d[len('PROVISIONAL '):] + f' Checked against the module schematic ({SRC}/{sch}): every contact, '
                     'direction and select group matches.')
    d = get_desc(s, 'M127')
    d = d[len('PROVISIONAL '):].replace(', and pull-ups U1, V1 (SRF', ', and the pull-up V1 (SRF').replace("on each section's", "on each section's")
    s = set_desc(s, 'M127', d + f' Checked against the module schematic ({SRC}/Mxxx/M127/M127A.sch): sections match; the module has one '
                 '+3V source (V1, 750/330 ohm divider) and nothing on U1, so the U1 pull-up gate is removed.')
    s = set_desc(s, 'M901', 'M901 cable connector (flat-cable paddle board, 36 contacts). Copied from the M903 with every contact a signal pin: '
                 'the PDP-12 prints (EP12-0-IPC) draw GND and +5V on M901 contacts as ordinary pins. Checked against the module schematic '
                 f'({SRC}/Mxxx/M901/M901B.sch): every contact goes straight to a flex-cable conductor (A2, B2, U1, V1 through resistors), '
                 'so passive pins are the right model.')
    s = set_desc(s, 'G853', 'G853 (as drawn on TC12-0-LTC: K2, D2, L2). Every contact is a PIN gate named after its pad. Checked against the '
                 f'module schematic ({SRC}/Gxxx/G853/G853A.sch): a resistor network. D2 and L2 are taps of a -15V/GND divider chain '
                 '(the W520 comparator references), K2 a divider tap on the line it terminates; passive pins are the right model. '
                 'Power: A2 +10V, B2 -15V, C2 GND.')

    # ---- M127: drop the U1 pull-up (not in the module) --------------------------------------
    m = re.search(r'<deviceset name="M127".*?</deviceset>', s, re.S).group(0)
    m2 = re.sub(r'<gate name="U1" symbol="PULL-UP"[^>]*/>\n?', '', m)
    m2 = re.sub(r'<connect gate="U1" pin="P\$1" pad="U1"/>\n?', '', m2)
    assert m2 != m
    s = s.replace(m, m2)

    # ---- PIN-OUT and PWR-PROTECT-OC symbols ---------------------------------------------------
    pin = re.search(r'<symbol name="PIN">.*?</symbol>', s, re.S).group(0)
    pinout = pin.replace('<symbol name="PIN">', '<symbol name="PIN-OUT">\n<description>A PIN that is a driven output of its module.</description>') \
                .replace('length="middle" rot="R180"/>', 'length="middle" direction="out" rot="R180"/>')
    assert 'direction="out"' in pinout
    s = add_symbol(s, pinout)
    pp = re.search(r'<symbol name="PWR-PROTECT">.*?</symbol>', s, re.S).group(0)
    ppoc = pp.replace('<symbol name="PWR-PROTECT">', '<symbol name="PWR-PROTECT-OC">').replace('direction="out"', 'direction="oc"')
    ppoc = re.sub(r'<description>.*?</description>', '<description>G916 -15V protect output through a diode (wired-OR).</description>', ppoc, flags=re.S)
    if '<description>' not in ppoc:
        ppoc = ppoc.replace('<symbol name="PWR-PROTECT-OC">', '<symbol name="PWR-PROTECT-OC">\n<description>G916 -15V protect output through a diode (wired-OR).</description>')
    s = add_symbol(s, ppoc)

    # ---- G882: U2 and V2 are driven outputs ---------------------------------------------------
    m = re.search(r'<deviceset name="G882".*?</deviceset>', s, re.S).group(0)
    m2 = m
    for g in ('U2', 'V2'):
        m2 = sub1(m2, f'<gate name="{g}" symbol="PIN"', f'<gate name="{g}" symbol="PIN-OUT"')
    s = s.replace(m, m2)
    s = set_desc(s, 'G882', 'G882 LINC tape read amplifier / write driver (one tape channel). Every contact is a PIN gate named after its pad; '
                 'TC12-0-LTR uses D2/E2 head inputs, F2 head centre, U2 read output, J2/K2 head write outputs, R2 write enable, N2/P2 write data. '
                 f'Checked against the module schematic ({SRC}/Gxxx/G882/G882B.sch): U2 and V2 are transistor collector outputs (PIN-OUT), '
                 'F2 is tied to C2 (GND) inside; the rest are passive. Power: A2 +10V, B2 -15V, C2 GND.')

    # ---- G916: E2, J2 outputs and N2 capacitor; diode outputs are wired-OR ---------------------
    m = re.search(r'<deviceset name="G916".*?</deviceset>', s, re.S).group(0)
    m2 = sub1(m, '<gate name="F2" symbol="PWR-PROTECT"', '<gate name="F2" symbol="PWR-PROTECT-OC"')
    m2 = sub1(m2, '<gate name="H2" symbol="PWR-PROTECT"', '<gate name="H2" symbol="PWR-PROTECT-OC"')
    m2 = sub1(m2, '<gate name="G$1" symbol="POWER"',
              '<gate name="E2" symbol="PWR-PROTECT" x="-20.32" y="-30.48" addlevel="request"/>\n'
              '<gate name="J2" symbol="PWR-PROTECT-OC" x="-20.32" y="-40.64" addlevel="request"/>\n'
              '<gate name="N2" symbol="CAP-GND" x="15.24" y="-5.08"/>\n<gate name="G$1" symbol="POWER"')
    m2 = sub1(m2, '<connect gate="E1" pin="P" pad="E1"/>',
              '<connect gate="E1" pin="P" pad="E1"/>\n<connect gate="E2" pin="OUT" pad="E2"/>\n'
              '<connect gate="J2" pin="OUT" pad="J2"/>\n<connect gate="N2" pin="P" pad="N2"/>')
    s = s.replace(m, m2)
    d = get_desc(s, 'G916')
    s = set_desc(s, 'G916', d + f' Checked against the module print ({SRC}/Gxxx/G916/G916A.pdf): E2 and J2 outputs and the N2 capacitor '
                 'added; F2, H2, J2 are -15V detector outputs through diodes D9-D11 (wired-OR, direction oc). D2 and E2 come from the +5V detector.')

    # ---- W520: three comparators ---------------------------------------------------------------
    cmp_sym = '''<symbol name="COMPARATOR">
<description>Differential comparator (W520 section) as drawn on PDP-12 TC12-0-LTC. Output asserted (-3V) when + is more positive than -; collector output, wired-OR (oc).</description>
<wire x1="-5.08" y1="7.62" x2="-5.08" y2="-7.62" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-7.62" x2="7.62" y2="0" width="0.254" layer="94"/>
<wire x1="7.62" y1="0" x2="-5.08" y2="7.62" width="0.254" layer="94"/>
<text x="-4.318" y="4.064" size="1.778" layer="94">+</text>
<text x="-4.318" y="-5.588" size="1.778" layer="94">-</text>
<text x="0" y="8.89" size="1.27" layer="94">&gt;Part</text>
<text x="0" y="-10.16" size="1.27" layer="94">&gt;Value</text>
<pin name="INP" x="-10.16" y="5.08" visible="pad" length="middle" direction="in"/>
<pin name="INM" x="-10.16" y="-5.08" visible="pad" length="middle" direction="in"/>
<pin name="OUT" x="12.7" y="0" visible="pad" length="middle" direction="oc" rot="R180"/>
</symbol>'''
    s = add_symbol(s, cmp_sym)
    old = re.search(r'<deviceset name="W520".*?</deviceset>\n?', s, re.S).group(0)
    pkg = re.search(r'<device name="[^"]*" package="([^"]+)"', old).group(1)
    gates = [('H2', 'COMPARATOR', 0, 0), ('N2', 'COMPARATOR', 0, -25.4), ('U2', 'COMPARATOR', 0, -50.8),
             ('A2', 'PIN', 30.48, 0), ('B2', 'PIN', 30.48, -5.08), ('C2', 'PIN', 30.48, -10.16), ('V2', 'PIN', 30.48, -15.24)]
    conns = [('H2', 'INP', 'D2'), ('H2', 'INM', 'E2'), ('H2', 'OUT', 'H2'), ('N2', 'INP', 'K2'), ('N2', 'INM', 'L2'), ('N2', 'OUT', 'N2'),
             ('U2', 'INP', 'R2'), ('U2', 'INM', 'S2'), ('U2', 'OUT', 'U2'),
             ('A2', 'P$2', 'A2'), ('B2', 'P$2', 'B2'), ('C2', 'P$2', 'C2'), ('V2', 'P$2', 'V2')]
    prefix = re.search(r'<deviceset name="W520"([^>]*)>', old).group(1)
    new = (f'<deviceset name="W520"{prefix}>\n<description>W520 comparator (three differential comparators). Checked against the module '
           f'schematic ({SRC}/Wxxx/W520/W520B.sch) and drawn as on TC12-0-LTC: D2(+)/E2(-) to H2, K2(+)/L2(-) to N2, R2(+)/S2(-) to U2. '
           'Outputs are collectors to ground with a -15V pull-down clamped at -3V (wired-OR, oc). Contacts A2 (+10V), B2 (-15V), C2 (GND) and '
           'V2 (-3V clamp supply) are passive PIN gates. Replaces the provisional pin-per-contact W520.</description>\n<gates>\n'
           + '\n'.join(f'<gate name="{g}" symbol="{sy}" x="{x}" y="{y}"/>' for g, sy, x, y in gates)
           + f'\n</gates>\n<devices>\n<device name="" package="{pkg}">\n<connects>\n'
           + '\n'.join(f'<connect gate="{g}" pin="{p}" pad="{pad}"/>' for g, p, pad in conns)
           + '\n</connects>\n<technologies>\n<technology name=""/>\n</technologies>\n</device>\n</devices>\n</deviceset>\n')
    s = s.replace(old, new)
    open(path, 'w').write(s)
    print('ok')


if __name__ == '__main__':
    main()
