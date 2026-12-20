#!/usr/bin/env python3
"""Replace dec-m's pin-per-contact G882 with a read amplifier and a write driver, drawn as on TC12-0-LTR.

Source: so-much-stuff.com pdp8/trunk/Eagle/projects/DEC/Gxxx/G882/G882B.sch. The module uses 13 contacts:
A2 +10V, B2 -15V, C2 GND, F2 (= GND inside, head centre tap), D2/E2 read inputs, U2/V2 read outputs,
J2/K2 write outputs to the head, R2 write enable, N2/P2 write data.

usage: fix_g882.py dec-m.lbr
"""
import re
import sys

READ = '''<symbol name="G882-READ">
<description>G882 read amplifier as drawn on PDP-12 TC12-0-LTR: head inputs D2, E2 and centre tap F2 (GND inside) at the top, outputs U2 and V2 on the sides.</description>
<wire x1="-7.62" y1="0" x2="7.62" y2="0" width="0.254" layer="94"/>
<wire x1="7.62" y1="0" x2="0" y2="-10.16" width="0.254" layer="94"/>
<wire x1="0" y1="-10.16" x2="-7.62" y2="0" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-5.08" x2="-3.81" y2="-5.08" width="0.254" layer="94"/>
<wire x1="3.81" y1="-5.08" x2="5.08" y2="-5.08" width="0.254" layer="94"/>
<text x="-2.54" y="-3.81" size="1.27" layer="94">RD</text>
<text x="-7.62" y="-13.97" size="1.27" layer="94">&gt;Part</text>
<text x="0" y="-13.97" size="1.27" layer="94">&gt;Value</text>
<pin name="D2" x="-5.08" y="5.08" visible="pad" length="middle" direction="pas" rot="R270"/>
<pin name="F2" x="0" y="5.08" visible="pad" length="middle" direction="pas" rot="R270"/>
<pin name="E2" x="5.08" y="5.08" visible="pad" length="middle" direction="pas" rot="R270"/>
<pin name="U2" x="-10.16" y="-5.08" visible="pad" length="middle" direction="out"/>
<pin name="V2" x="10.16" y="-5.08" visible="pad" length="middle" direction="out" rot="R180"/>
</symbol>'''

WRITE = '''<symbol name="G882-WRITE">
<description>G882 write driver as drawn on PDP-12 TC12-0-LTR: head outputs J2, K2 at the top; write enable R2 and write data N2, P2 (diode-gated) at the bottom.</description>
<wire x1="-7.62" y1="0" x2="7.62" y2="0" width="0.254" layer="94"/>
<wire x1="7.62" y1="0" x2="7.62" y2="-7.62" width="0.254" layer="94"/>
<wire x1="7.62" y1="-7.62" x2="-7.62" y2="-7.62" width="0.254" layer="94"/>
<wire x1="-7.62" y1="-7.62" x2="-7.62" y2="0" width="0.254" layer="94"/>
<text x="-4.445" y="-4.445" size="1.27" layer="94">WRITE</text>
<text x="-7.62" y="-16.51" size="1.27" layer="94">&gt;Part</text>
<text x="0" y="-16.51" size="1.27" layer="94">&gt;Value</text>
<pin name="J2" x="-5.08" y="5.08" visible="pad" length="middle" direction="pas" rot="R270"/>
<pin name="K2" x="5.08" y="5.08" visible="pad" length="middle" direction="pas" rot="R270"/>
<pin name="R2" x="-5.08" y="-12.7" visible="pad" length="middle" direction="in" rot="R90"/>
<pin name="N2" x="0" y="-12.7" visible="pad" length="middle" direction="in" rot="R90"/>
<pin name="P2" x="5.08" y="-12.7" visible="pad" length="middle" direction="in" rot="R90"/>
</symbol>'''


def main():
    path = sys.argv[1]
    s = open(path).read()
    old = re.search(r'<deviceset name="G882".*?</deviceset>\n?', s, re.S).group(0)
    head = re.search(r'<deviceset name="G882"[^>]*>', old).group(0)
    pkg = re.search(r'<device name="[^"]*" package="([^"]+)"', old).group(1)
    for sym in (READ, WRITE):
        name = re.search(r'<symbol name="([^"]+)"', sym).group(1)
        assert f'<symbol name="{name}">' not in s
        s = s.replace('</symbols>', sym + '\n</symbols>', 1)
    gates = [('U2', 'G882-READ', 0, 0, ''), ('J2', 'G882-WRITE', 25.4, 0, ''),
             ('A2', 'PIN', 50.8, 0, ' addlevel="request"'), ('B2', 'PIN', 50.8, -5.08, ' addlevel="request"'),
             ('C2', 'PIN', 50.8, -10.16, ' addlevel="request"')]
    conns = [('U2', p, p) for p in ('D2', 'E2', 'F2', 'U2', 'V2')] + [('J2', p, p) for p in ('J2', 'K2', 'R2', 'N2', 'P2')] + \
            [(g, 'P$2', g) for g in ('A2', 'B2', 'C2')]
    new = (head + '\n<description>G882 LINC tape read amplifier / write driver (one tape channel), drawn as on TC12-0-LTR. '
           'From the module schematic (so-much-stuff.com pdp8/trunk/Eagle/projects/DEC/Gxxx/G882/G882B.sch). Gate U2: read '
           'amplifier, head inputs D2/E2 and centre tap F2 (tied to C2, GND, inside), outputs U2 (read) and V2. Gate J2: write '
           'driver, head outputs J2/K2, write enable R2, write data N2/P2. Head pins are passive. A2 (+10V), B2 (-15V) and C2 '
           '(GND) are requested PIN gates. The module uses no other contact. Replaces the pin-per-contact G882.</description>\n'
           '<gates>\n' + '\n'.join(f'<gate name="{g}" symbol="{sy}" x="{x}" y="{y}"{a}/>' for g, sy, x, y, a in gates)
           + f'\n</gates>\n<devices>\n<device name="" package="{pkg}">\n<connects>\n'
           + '\n'.join(f'<connect gate="{g}" pin="{p}" pad="{pad}"/>' for g, p, pad in conns)
           + '\n</connects>\n<technologies>\n<technology name=""/>\n</technologies>\n</device>\n</devices>\n</deviceset>\n')
    s = s.replace(old, new)
    open(path, 'w').write(s)
    print('ok')


if __name__ == '__main__':
    main()
