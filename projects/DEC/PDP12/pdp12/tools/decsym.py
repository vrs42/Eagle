#!/usr/bin/env python3
"""Shared helpers for drawing DEC-style module symbols for dec-m.lbr (AND stacks into a NOR, flops, ...).

Coordinates in mm on the 2.54 grid; pins visible="pad" so the contact name shows, as on DEC's prints.
"""
import re

G = 2.54


def f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Sym:
    def __init__(self, name, desc):
        self.name, self.desc, self.items = name, desc, []

    def wire(self, x1, y1, x2, y2, curve=None):
        c = f' curve="{f(curve)}"' if curve else ''
        self.items.append(f'<wire x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" width="0.254" layer="94"{c}/>')

    def circle(self, x, y, r):
        self.items.append(f'<circle x="{f(x)}" y="{f(y)}" radius="{f(r)}" width="0.254" layer="94"/>')

    def text(self, x, y, t, size=1.27):
        self.items.append(f'<text x="{f(x)}" y="{f(y)}" size="{f(size)}" layer="94">{esc(t)}</text>')

    def pin(self, name, x, y, direction, rot=None, dot=False, length='short'):
        r = f' rot="{rot}"' if rot else ''
        d = ' function="dot"' if dot else ''
        self.items.append(f'<pin name="{name}" x="{f(x)}" y="{f(y)}" visible="pad" length="{length}" direction="{direction}"{d}{r}/>')

    def xml(self):
        return (f'<symbol name="{self.name}">\n<description>{esc(self.desc)}</description>\n'
                + '\n'.join(self.items) + '\n</symbol>')


def and_stack(s, rows, dx=0.0, dy=0.0):
    """Draw a stack of ANDs feeding a NOR (DEC style) into symbol s, origin (dx, dy) = first row's top input.
    rows: list of input lists; each input is ('pin', name) - an input contact - or ('text', label) - an input
    that is internal or whose contact is a pin of another gate (drawn as text at the body, no lead).
    Returns (tip_x, tip_y): the NOR's output point (before the bubble)."""
    mids = []
    y = dy
    for row in rows:
        n = len(row)
        top, bot = y + G / 2, y - (n - 1) * G - G / 2
        if n == 1:
            top, bot = y + G, y - G
        mid = (top + bot) / 2
        s.wire(dx - 10.16, top, dx - 10.16, bot)
        s.wire(dx - 10.16, top, dx - 7.62, top)
        s.wire(dx - 10.16, bot, dx - 7.62, bot)
        s.wire(dx - 7.62, top, dx - 7.62, bot, curve=-180)
        for k, (kind, val) in enumerate(row):
            yy = y - k * G
            if kind == 'pin':
                s.pin(val, dx - 12.7, yy, 'in')
            elif val:
                s.text(dx - 10.7 - 0.86 * len(val), yy - 0.5, val, 1.016)
        s.wire(dx - 7.62 + (top - bot) / 2, mid, dx, mid)
        mids.append(mid)
        y = bot - G - G / 2 if n > 1 else bot - G
        y = round(y / G) * G if abs(y / G - round(y / G)) < 1e-6 else y
    ytop, ybot = mids[0], mids[-1]
    yc = round(((ytop + ybot) / 2) / G) * G
    s.wire(dx, ytop + G, dx, ybot - G, curve=-30)
    s.wire(dx, ytop + G, dx + 10.16, yc, curve=-50)
    s.wire(dx, ybot - G, dx + 10.16, yc, curve=50)
    for m in mids:
        s.wire(dx, m, dx + 0.6, m)
    return dx + 10.16, yc


def replace_symbol(lib, sym):
    """Replace (or add) a symbol in the library text, keeping its position in <symbols>."""
    pat = re.compile(r'<symbol name="%s">.*?</symbol>' % re.escape(sym.name), re.S)
    if pat.search(lib):
        return pat.sub(lambda m: sym.xml(), lib, count=1)
    return lib.replace('</symbols>', sym.xml() + '\n</symbols>', 1)
