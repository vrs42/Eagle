#!/usr/bin/env python3
"""fix_axxx.py - 2026-12-13 corrections to A131/A214/A215/A404/A615/A811 after checking the module prints
(so-much-stuff Axxx: A131B, A214B, A215A, A404A, A615B, A811E). Edits dec-m.lbr in place; safe to re-run."""
import sys, re
lbr = sys.argv[1]
s = open(lbr).read()

def sym_span(name):
    a = s.index(f'<symbol name="{name}">'); return a, s.index('</symbol>', a)

def relabel(sym, pin, new):
    """change the pin-function text that sits beside `pin` (same side, same row)"""
    global s
    a, b = sym_span(sym); t = s[a:b]
    m = re.search(rf'<pin name="{re.escape(pin)}" x="([^"]*)" y="([^"]*)"', t)
    px, py = float(m.group(1)), float(m.group(2))
    best = None
    for tm in re.finditer(r'<text x="([^"]*)" y="([^"]*)"[^>]*>([^<]*)</text>', t):
        tx, ty = float(tm.group(1)), float(tm.group(2))
        if abs(ty - (py - 0.5)) < 0.3 and (tx > px) == (px < 0 or px < 5):
            best = tm
    if best is None:
        for tm in re.finditer(r'<text x="([^"]*)" y="([^"]*)"[^>]*>([^<]*)</text>', t):
            if abs(float(tm.group(2)) - (py - 0.5)) < 0.3 and abs(float(tm.group(1)) - px) < 25:
                best = tm
    if best.group(3) == new:
        return
    t = t[:best.start(3)] + new + t[best.end(3):]
    s = s[:a] + t + s[b:]

def set_dir(sym, pin, d):
    global s
    a, b = sym_span(sym); t = s[a:b]
    t = re.sub(rf'(<pin name="{re.escape(pin)}"[^>]*direction=")[^"]*"', rf'\g<1>{d}"', t)
    s = s[:a] + t + s[b:]

def rename_pin(sym, ds, old, new):
    global s
    a, b = sym_span(sym); t = s[a:b].replace(f'<pin name="{old}"', f'<pin name="{new}"'); s = s[:a] + t + s[b:]
    a = s.index(f'<deviceset name="{ds}"'); b = s.index('</deviceset>', a)
    t = s[a:b].replace(f'pin="{old}" pad="{old}"', f'pin="{new}" pad="{new}"'); s = s[:a] + t + s[b:]

def describe(ds, new):
    global s
    a = s.index(f'<deviceset name="{ds}"'); b = s.index('</deviceset>', a)
    t = re.sub(r'<description>.*?</description>', '<description>' + new.replace('&', '&amp;').replace('<', '&lt;') + '</description>', s[a:b], count=1, flags=re.S)
    s = s[:a] + t + s[b:]

# A131 (A131-0-1 rev C): E2 is not used on the module; U1 is the common of the clamp diodes D10-D17
relabel('A131-MUX', 'E2', '-15V (NC)')
relabel('A131-MUX', 'U1', 'CLAMP')
set_dir('A131-MUX', 'U1', 'pas')
describe('A131', 'A131 multiplexer: eight FET switches (CH 0-7 on N2 K1 L2 M1 T2 P1 S1 R2) onto V2 OUTPUT, '
         'decoded from A2/A1/A0 (B1/F1, D1/E1, C1/A1 = (1)/(0)) and enabled while QUALIFY (H1) is low; U1 is the '
         'common of the gate clamp diodes. Checked against the A131-0-1 rev C print (so-much-stuff A131B). D2 +15V, '
         'F2 power ground (C4 return), A2 +5V, B2 -15V, C2/T1 ground. E2 is not connected on the module; PDP-12 '
         'backplanes carry -15V REG there.')
# A214 (A214-0-1 rev B): V2/U2 are the ends of the offset trim pots R18/R38
relabel('A214-AMP', 'V2', 'OFS REF V')
relabel('A214-AMP', 'U2', 'OFS REF U')
describe('A214', 'A214 two analog amplifiers (MC1709): A J2+/L2- to K2, B R2+/P2- to T2 (47 ohm outputs). D2 +15V, '
         'E2 -15V, F2 ground; V2/U2 are the ends of the offset trim pots R18/R38 (PDP-12: +15V REG / HQ GND); A2 +5V '
         'and B2 -15V bias the input-clamp diode string, whose midpoint C2 is grounded. Checked against the '
         'A214-0-1 rev B print (so-much-stuff A214B).')
# A215 (A215-0-1 rev A): the channel filter capacitors return to J2 (-7V), not ground
describe('A215', 'A215 analog buffer: LM302 follower P2 (via 10K) to V2, Q1/Q2 follower to U2 (PDP-12 YAD MPX RTN H), '
         '+6.2V reference H2 and -7V reference J2; eight 1 uF channel filter capacitors from R2 S1 P1 T2 M1 L2 K1 N2 '
         'to the -7V line (J2). D2 +15V, E2 -15V, F2 ground. Checked against the A215-0-1 rev A print (so-much-stuff A215A).')
# A404 (A404-0-1 rev A): offset network on BL/BM/BK/BJ, injected through AU; BH2 not used on the module
relabel('A404-SH', 'AU2', 'OFS IN')
relabel('A404-SH', 'BJ2', 'OFFSET')
relabel('A404-SH', 'BL2', 'OFS +V')
relabel('A404-SH', 'BM2', 'OFS -V')
relabel('A404-SH', 'BK2', 'OFS RTN')
relabel('A404-SH', 'BH2', 'GND (NC)')
describe('A404', 'A404 sample and hold (quad; A side = E row, B side = F row on PDP-12): ANALOG INPUT AS2 to OUTPUT AV2, '
         'tracking while TRACK CONTROL (POSITIVE) BF2 is high (PDP-12 YADC HOLD (1)L). Offset network: BL2 +V and '
         'BM2 -V through R59/R62, BK2 return, wiper BJ2, injected at the summing node through AU2 (PDP-12 jumpers '
         'BJ2-AU2). AH2/AJ2 reach the output amplifier inputs (unused on PDP-12). AD2 +15V, AE2 -15V, AF2 analog ground, '
         'AC2 digital ground. Not placed (unused on PDP-12): AT2 optional input resistor, BD2 TRACK CONTROL (NEGATIVE), '
         'BN2. BH2 is not connected on the module (grounded on the PDP-12 backplane). Checked against the A404-0-1 '
         'rev A print (so-much-stuff A404A).')
# A615 (A615-0-1 rev C): pinout confirmed, no change
describe('A615', 'A615 D/A converter (quad; A side = E row, B side = F row on PDP-12): a CHAN flop (D BS2, clock BT2, '
         'outputs BU2/BV2) and a 9-bit register (bits 3-11 on AN2 AP1 AU1 AV1 AU2 BE1 BJ1 BL1 BE2, loaded by LOAD BD2; '
         'bits 7-11 low-true; clear 7 AV2, clear 8-11 BK1); bits 7 and 8 reach the ladder through DAC 7 (AP2) / DAC 8 '
         '(AR2), jumpered to their 0 outputs (AT2, BF1) or driven externally (1 outputs AS2, BH1); toggle flops A9 '
         '(clock BM2, set BL2, clear BP2, outputs BR2/BN2) and A10 (clock BJ2, set BK2, clear BH2, 0 output BF2) are '
         'summed too. OUTPUT AJ2, through 100 ohm AH2. AD2 +15V REG, AE2 -15V, AF2 ground, AB2 ladder bias. '
         'Checked against the A615-0-1 rev C print (so-much-stuff A615B): no change needed.')
# A811 (A811-0-1 rev F): +15V is BU2 (DU2 on PDP-12), not BJ2
if '<pin name="BJ2"' in s[slice(*sym_span('A811-ADC'))]:
    rename_pin('A811-ADC', 'A811', 'BJ2', 'BU2')
describe('A811', 'A811 10-bit A-D converter (quad; A side = C row, B side = D row on PDP-12): ANALOG INPUT BV2, START '
         'PULSE AH2, A-D DONE PULSE BM2, bits 2^9..2^0 on AE2 AD2 AN2 AM2 BL2 BR2 BK2 BP2 BS2 BT2. BU2 +15V, AV2 -15V, '
         'BN2 analog ground, AA2 +5V, AC2 digital ground. Not placed: AF2 (ladder reference rail with C22; not wired '
         'on PDP-12). Checked against the A811-0-1 rev F print (so-much-stuff A811E).')
open(lbr, 'w').write(s)
print('ok')
