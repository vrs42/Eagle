#!/usr/bin/env python3
"""bs2eagle.py - turn a transcribed DEC block-schematic sheet into an Eagle 6.6 .sch

usage: bs2eagle.py <sheet.txt> <library.lbr> <outdir>

Writes <outdir>/<drawing>.sch, <drawing>.net.txt, <drawing>.parts.txt, <drawing>.check.txt
"""
import sys, re, os, copy, math
import xml.etree.ElementTree as ET
from collections import defaultdict, OrderedDict

MM = 25.4
SUPPLY_LIB = 'supply2'
PIN_LEN = {'point': 0, 'short': 2.54, 'middle': 5.08, 'long': 7.62}
SUPPLY_ORDER = ['VCC', 'GND', '-6V', '-15V', '-30V']
SUPPLY = {'GND'}
LABEL_SIZE = 1.778

def label_box(x, y, rot, text):
    w = len(text) * LABEL_SIZE * 0.85 + 0.6
    if rot == 'R180':                      # Eagle hangs 180-degree label text below the wire
        return (x - w, y - LABEL_SIZE - 0.4, x - 0.3, y - 0.1)
    if rot == 'R90':                       # vertical, reading upward, glyphs left of the wire
        return (x - LABEL_SIZE - 0.4, y + 0.3, x - 0.1, y + w)
    if rot == 'R270':                      # Eagle flips it to read upward, hanging right of the wire
        return (x + 0.1, y - w, x + LABEL_SIZE + 0.4, y - 0.3)
    return (x + 0.3, y + 0.1, x + w, y + LABEL_SIZE + 0.4)
GRID = 2.54            # 0.1 in
PX_PER_IN = 300.0      # 300 dpi scan of the 11x17 reduction: symbols in dec-m match this scale
SHEET_H_PX = 3300

def snap(v):
    return round(v / GRID) * GRID

SCALE = [1.0]          # per-sheet layout scale (SCALE keyword); >1 spreads DEC's layout out

def px2mm(x, y):
    k = SCALE[0]
    return snap(x / PX_PER_IN * MM * k), snap((SHEET_H_PX - y) / PX_PER_IN * MM * k)

def eagle_name(net):
    """Eagle net names may not contain blanks."""
    if net.startswith('$'):
        return 'N' + net
    return net.replace(' ', '_')

# ---------------------------------------------------------------- parsing
def canon(name):
    """one spelling per signal: DEC's spacing varies from sheet to sheet"""
    if name in ('NC',) or name.startswith('$'):
        return name
    n = re.sub(r'\s+', ' ', name.strip())
    n = re.sub(r'\s*([+*])\s*', r'\1', n)
    n = re.sub(r'\(\s+', '(', n)
    n = re.sub(r'\s+\)', ')', n)
    n = re.sub(r'\)\s+([HL])$', r')\1', n)
    m = NEG.match(n)                       # "-X H" is the same wire as "X L" (and "-X L" as "X H"): one name per wire
    if m:
        new = m.group(1) + {'H': 'L', 'L': 'H'}[m.group(2)]
        RENAMED.append((n, new))
        n = new
    m = FLOP.match(n)                      # DEC flop outputs: "X (1)L" is the same wire as "X (0)H" (and "X (0)L" as "X (1)H")
    if m:
        new = m.group(1) + {'1': '0', '0': '1'}[m.group(2)] + ')H'
        RENAMED.append((n, new))
        n = new
    return n

NEG = re.compile(r'^-(\S.*[ )])([HL])$')
FLOP = re.compile(r'^(\S.*\()([01])\)L$')
RENAMED = []                               # (printed, used) - drained by parse()

TOK = re.compile(r'(\w+)=("([^"]*)"|\S+)')

def parse(path):
    sh = dict(parts=OrderedDict(), gates=[], wired={}, notes=[], wiredand=set(), renames=[])
    SCALE[0] = 1.0                             # a sheet without a SCALE line is 1.0, whatever was parsed before
    for ln, raw in enumerate(open(path), 1):
        del RENAMED[:]
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        kw, _, rest = line.partition(' ')
        if kw == 'SHEET':
            m = re.match(r'(\S+)\s+(\S+)\s+"([^"]*)"', rest)
            sh['drawing'], sh['rev'], sh['title'] = m.groups()
        elif kw == 'PART':
            f_ = rest.split()                  # PART slot MODULE [VALUE]: a stand-in with the same pinout, e.g. G624 shown as G625
            slot, mod = f_[0], f_[1]
            sh['parts'][slot] = mod
            if len(f_) > 2:
                sh.setdefault('values', {})[slot] = f_[2]
        elif kw == 'GATE':
            m = re.match(r'(\S+)\s+(\S+)\s+@(\d+),(\d+)(?:\s+(M?R(?:0|90|180|270)))?\s+(.*)', rest)
            slot, gate, x, y, grot, pins = m.groups()
            pm = OrderedDict()
            for t in TOK.finditer(pins):
                pm[t.group(1)] = canon(t.group(3) if t.group(3) is not None else t.group(2))
            sh['gates'].append(dict(slot=slot, gate=gate, x=int(x), y=int(y), pins=pm, line=ln, rot=grot))
        elif kw == 'WIRED':
            m = re.match(r'"([^"]*)"\s*:\s*(.*)', rest)
            sh['wired'].setdefault(canon(m.group(1)), []).append([tuple(p.split('.')) for p in m.group(2).split()])
        elif kw == 'WIREDAND':                     # open-collector outputs wired together on this net
            sh['wiredand'].add(canon(rest.strip().strip('"')))
        elif kw == 'SCALE':
            SCALE[0] = float(rest)
        elif kw == 'NOTE':
            sh['notes'].append(rest)
        elif kw == 'BOX':                          # BOX x1,y1 x2,y2 : dashed-style outline (e.g. an empty/terminator slot)
            m = re.match(r'(\d+),(\d+)\s+(\d+),(\d+)', rest)
            sh.setdefault('boxes', []).append(tuple(int(v) for v in m.groups()))
        elif kw == 'DECNOTES':                     # DECNOTES x,y : top left of the print's own notes block
            m = re.match(r'(\d+),(\d+)', rest)
            sh.setdefault('decnotes', []).append([int(m.group(1)), int(m.group(2)), []])
        elif kw == 'DECNOTE':                      # DECNOTE "line" : one line of the print's notes, verbatim
            if not sh.get('decnotes'):
                raise SystemExit(f'{path}:{ln}: DECNOTE before DECNOTES x,y')
            sh['decnotes'][-1][2].append(re.match(r'"(.*)"\s*$', rest).group(1))
        elif kw == 'SUPPLYAT':                     # SUPPLYAT k X,Y : supply symbol k (1 = first) at Eagle X,Y mm
            m = re.match(r'(\d+)\s+([-\d.]+),([-\d.]+)', rest)
            sh.setdefault('supplyat', {})[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
        elif kw == 'MARKAT':                       # MARKAT x,y "text" : a note marker at a fixed spot (layer 97)
            m = re.match(r'(\d+),(\d+)\s+"(.*)"\s*$', rest)
            sh.setdefault('markats', []).append((int(m.group(1)), int(m.group(2)), m.group(3)))
        elif kw == 'MARK':                         # MARK slot pad "text" : a note marker next to a pin
            m = re.match(r'(\S+)\s+(\S+)\s+"(.*)"\s*$', rest)
            sh.setdefault('marks', []).append((m.group(1), m.group(2), m.group(3), ln))
        elif kw == 'TEXT':                         # TEXT x,y "string" : free text on the sheet
            m = re.match(r'(\d+),(\d+)\s+"([^"]*)"', rest)
            sh.setdefault('texts', []).append((int(m.group(1)), int(m.group(2)), m.group(3)))
        else:
            raise SystemExit(f'{path}:{ln}: unknown keyword {kw}')
        for a, b_ in RENAMED:
            if (a, b_) not in [(x, y) for _, x, y in sh['renames']]:
                sh['renames'].append((ln, a, b_))
    return sh

DECNOTE_PITCH = 3.0                                # mm between lines of a DECNOTES block

PINLEN = {'point': 0, 'short': 2.54, 'middle': 5.08, 'long': 7.62, None: 7.62}


def pin_lines(libs, parts, sheet):
    """the pin lines of every instance on the sheet, as segments in sheet coordinates"""
    syms, gsym = {}, {}
    for lib in libs.iter('library'):
        for sy in lib.iter('symbol'):
            syms[(lib.get('name'), sy.get('name'))] = sy
        for d in lib.iter('deviceset'):
            for g in d.iter('gate'):
                gsym[(lib.get('name'), d.get('name'), g.get('name'))] = (lib.get('name'), g.get('symbol'))
    pp = {p.get('name'): p for p in parts.iter('part')}
    rd = {None: 0, 'R0': 0, 'R90': 90, 'R180': 180, 'R270': 270}
    out = []
    for i in sheet.iter('instance'):
        p = pp.get(i.get('part'))
        k = p is not None and gsym.get((p.get('library'), p.get('deviceset'), i.get('gate')))
        sy = k and syms.get(k)
        if sy is None or sy is False:
            continue
        ir = i.get('rot') or 'R0'
        mir = ir.startswith('M')
        deg = rd.get(ir.lstrip('M'), 0)
        x0, y0 = float(i.get('x')), float(i.get('y'))
        c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        for pin in sy.iter('pin'):
            L = PINLEN.get(pin.get('length'), 7.62)
            if not L:
                continue
            px, py = float(pin.get('x')), float(pin.get('y'))
            rx, ry = px * c - py * sn, px * sn + py * c
            a = ((x0 - rx) if mir else (x0 + rx), y0 + ry)
            pr = rd.get(pin.get('rot'), 0)
            pdg = (180 - (pr + deg)) if mir else pr + deg
            b = (a[0] + L * math.cos(math.radians(pdg)), a[1] + L * math.sin(math.radians(pdg)))
            out.append((a, b))
    return out


def place_decnotes(sh, ptext, W, H, m, netwires=(), netlabels=()):
    """The print's own notes (DECNOTES/DECNOTE), on layer 97 (Info) so they can be hidden. Each block goes at the
    position the source gives (the print's position) if that is clear of gates, wires, labels, pins and the title
    block; otherwise at the nearest clear position, searched on a 0.1 in grid."""
    board = sh.get('_board')
    taken = []                                            # boxes of blocks already placed, texts, dashed boxes
    for x, y, t in sh.get('texts', []):
        a, b = px2mm(x, y)
        taken.append((a, b - 0.5, a + 0.8 * 1.778 * len(t), b + 2.3))
    for x1, y1, x2, y2 in sh.get('boxes', []):
        (a, b), (c, d) = px2mm(x1, y1), px2mm(x2, y2)
        taken.append((min(a, c), min(b, d), max(a, c), max(b, d)))
    nsup = len(sh.get('_supplies', ())) or 4
    if sh.get('supplyat'):                                # supplies placed by hand: keep clear of each one
        for ix, iy in sh['supplyat'].values():
            taken.append((ix - 0.3 * MM, iy - 0.3 * MM, ix + 0.6 * MM, iy + 0.5 * MM))
    else:
        taken.append((0, 0, m + (0.6 + 0.5 * nsup) * MM, m + 0.8 * MM))   # the row of supply symbols, lower left
    def free(box):
        if any(not (box[2] <= t[0] or t[2] <= box[0] or box[3] <= t[1] or t[3] <= box[1]) for t in taken):
            return False
        if any(seg_hits_box(a, b, box) for a, b in netwires):
            return False
        if any(box[0] - 25 < x < box[2] and box[1] - 1 < y < box[3] + 3 for x, y in netlabels):
            return False                                  # a label's text runs to the right of its point
        return board.label_ok(None, box) if board else True
    for x, y, t in sh.get('markats', []):
        a, b = px2mm(x, y)
        ptext(t, a, b, 1.778, layer='97')
        taken.append((a - 0.3, b - 0.3, a + len(t) * 0.8 * 1.778 + 0.6, b + 2.4))
    for slot, pad, t, ln in sh.get('marks', []):          # note markers, as near their pin as is clear
        where = [(x, y) for g in sh.get('_inst', []) if g['slot'] == slot for x, y, pd, net in g['allpins'] if pd == pad]
        if not where:
            print(f"warning: line {ln}: MARK {slot} {pad}: no such pin drawn on {sh['drawing']}")
            continue
        x0, y0 = where[0]
        w, h = len(t) * 0.8 * 1.778 + 0.6, 2.4
        best = None
        for r in range(1, 40):
            ring = [(i, j) for i in range(-r, r + 1) for j in range(-r, r + 1) if max(abs(i), abs(j)) == r]
            for i, j in sorted(ring, key=lambda q: (abs(q[0]) + abs(q[1]), -q[1], q[0])):
                ax, ay = x0 + i * 1.27, y0 + j * 1.27
                box = (ax - 0.3, ay - 0.3, ax + w, ay + h)
                if box[0] > m and box[1] > m and box[2] < W - m and box[3] < H - m and free(box):
                    best = (ax, ay, box); break
            if best:
                break
        if not best:
            print(f"warning: line {ln}: no clear place for MARK {slot} {pad}")
            best = (x0 + 1.27, y0 + 1.27, None)
        ax, ay, box = best
        if box:
            taken.append(box)
        ptext(t, ax, ay, 1.778, layer='97')
    for x, y, lines in sh.get('decnotes', []):
        w = max(len(t) for t in lines) * 0.8 * 1.778 + 1.0
        h = len(lines) * DECNOTE_PITCH + 1.0
        px, py = px2mm(x, y)                              # wanted top left
        best = None
        for r in range(0, 400):                           # rings of 0.1 in around the wanted spot
            ring = [(i, j) for i in range(-r, r + 1) for j in range(-r, r + 1) if max(abs(i), abs(j)) == r]
            for i, j in sorted(ring, key=lambda q: abs(q[0]) + abs(q[1])):
                ax, ay = px + i * GRID, py + j * GRID
                box = (ax - 0.5, ay - h, ax + w, ay + 0.5)
                if box[0] > m and box[1] > m and box[2] < W - m and box[3] < H - m and free(box):
                    best = (ax, ay, box); break
            if best:
                break
        if not best:
            print(f"warning: no clear place for a DECNOTES block on {sh['drawing']}; drawn at the print position")
            best = (px, py, (px - 0.5, py - h, px + w, py + 0.5))
        ax, ay, box = best
        taken.append(box)
        for k, t in enumerate(lines):
            ptext(t, ax, ay - 2.0 - k * DECNOTE_PITCH, 1.778, layer='97', font='fixed')   # fixed: tables keep their columns


# ---------------------------------------------------------------- library
class Lib:
    def __init__(self, path):
        self.tree = ET.parse(path)
        self.root = self.tree.getroot()
        self.lib = self.root.find('.//library')
        self.ds = {d.get('name'): d for d in self.lib.iter('deviceset')}
        self.sym = {s.get('name'): s for s in self.lib.iter('symbol')}

    def gate_info(self, module, gate):
        """-> (symbol name, {pad: (pin, direction, x, y, rot)}) or None"""
        d = self.ds.get(module)
        if d is None:
            return None
        g = next((g for g in d.iter('gate') if g.get('name') == gate), None)
        if g is None:
            return None
        sym = self.sym[g.get('symbol')]
        pins = {p.get('name'): p for p in sym.iter('pin')}
        dev = d.find('.//device')
        out = {}
        for c in dev.iter('connect'):
            if c.get('gate') != gate:
                continue
            p = pins[c.get('pin')]
            for pad in c.get('pad').split():
                out[pad] = (p.get('name'), p.get('direction') or 'io',
                            float(p.get('x')), float(p.get('y')), p.get('rot') or 'R0')
        return g.get('symbol'), out

    def all_pads(self, module):
        d = self.ds[module]
        dev = d.find('.//device')
        res = {}
        for c in dev.iter('connect'):
            for pad in c.get('pad').split():
                res[pad] = c.get('gate')
        return res


def arc_points(x1, y1, x2, y2, curve, n=12):
    import math
    a = math.radians(curve)
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    r = d / 2 / math.sin(a / 2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    h = r * math.cos(a / 2)
    cx, cy = mx - h * dy / d, my + h * dx / d
    t0 = math.atan2(y1 - cy, x1 - cx)
    return [(cx + abs(r) * math.cos(t0 + a * i / n), cy + abs(r) * math.sin(t0 + a * i / n)) for i in range(n + 1)]

def sym_boxes(sym):
    """bounding box of each connected group of lines/arcs/circles in a symbol (pins excluded)"""
    items = []
    for w in sym.iter('wire'):
        x1, y1, x2, y2 = (float(w.get(k)) for k in ('x1', 'y1', 'x2', 'y2'))
        pts = arc_points(x1, y1, x2, y2, float(w.get('curve'))) if w.get('curve') else [(x1, y1), (x2, y2)]
        items.append(((round(x1, 2), round(y1, 2)), (round(x2, 2), round(y2, 2)), pts))
    for c in sym.iter('circle'):
        x, y, r = float(c.get('x')), float(c.get('y')), float(c.get('radius'))
        items.append(((x, y), (x, y), [(x - r, y - r), (x + r, y + r)]))
    parent = list(range(len(items)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    ends = {}
    for i, (a, b, _) in enumerate(items):
        for e in (a, b):
            if e in ends:
                parent[find(i)] = find(ends[e])
            else:
                ends[e] = i
    groups = {}
    for i, it in enumerate(items):
        groups.setdefault(find(i), []).extend(it[2])
    boxes = [(min(p[0] for p in g), min(p[1] for p in g), max(p[0] for p in g), max(p[1] for p in g))
             for g in groups.values()]
    # a group that encloses one of the symbol's own pin connection points is a module frame drawn round
    # the gates (G221, G228, G021 ...), not a body: wires must be able to leave those pins
    pins = [(float(p.get('x')), float(p.get('y'))) for p in sym.iter('pin')]
    return [b for b in boxes
            if not any(b[0] + 0.01 < x < b[2] - 0.01 and b[1] + 0.01 < y < b[3] - 0.01 for x, y in pins)]

# ---------------------------------------------------------------- build
def build(sh, lib):
    problems, warnings = [], []
    pin_use = defaultdict(list)               # (slot,pad) -> lines
    nets = OrderedDict()                       # net -> list of (slot,gate,pad,dir,abs x,y)
    inst = []
    for g in sh['gates']:
        mod = sh['parts'].get(g['slot'])
        if mod is None:
            problems.append(f"line {g['line']}: slot {g['slot']} has no PART line"); continue
        info = lib.gate_info(mod, g['gate'])
        if info is None:
            problems.append(f"line {g['line']}: {mod} has no gate {g['gate']} in library"); continue
        symname, padmap = info
        if g.get('rot'):                        # rotated placement: turn every pin and its direction
            mir = g['rot'].startswith('M')            # Eagle's MRnn: rotate by nn, then mirror left-right
            a = int(g['rot'].lstrip('M')[1:])
            def _r(x, y, a=a, mir=mir):
                x, y = {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[a]
                return (-x, y) if mir else (x, y)
            def _rr(r, a=a, mir=mir):
                t = (int((r or 'R0').lstrip('M')[1:] or 0) + a) % 360
                return 'R%d' % (((180 - t) % 360) if mir else t)
            padmap = {pad: (pn, d, *_r(px, py), _rr(r)) for pad, (pn, d, px, py, r) in padmap.items()}
        x0, y0 = px2mm(g['x'], g['y'])
        g.update(mod=mod, sym=symname, ex=x0, ey=y0)
        g['allpins'] = [(round(x0 + px, 3), round(y0 + py, 3), pad, g['pins'].get(pad))
                        for pad, (pname, direc, px, py, rot) in padmap.items()]
        bx = sym_boxes(lib.sym[symname])
        if g.get('rot'):
            bx = [(min(c[0] for c in cs), min(c[1] for c in cs), max(c[0] for c in cs), max(c[1] for c in cs))
                  for cs in ([_r(b[0], b[1]), _r(b[2], b[3])] for b in bx)]
        g['bodies'] = [(x0 + b[0], y0 + b[1], x0 + b[2], y0 + b[3]) for b in bx]
        g['symlines'] = []                                 # every drawn line of the symbol, for label checks
        for w in lib.sym[symname].iter('wire'):
            x1, y1, x2, y2 = (float(w.get(k)) for k in ('x1', 'y1', 'x2', 'y2'))
            pts = arc_points(x1, y1, x2, y2, float(w.get('curve'))) if w.get('curve') else [(x1, y1), (x2, y2)]
            if g.get('rot'):
                pts = [_r(*q) for q in pts]
            pts = [(x0 + q[0], y0 + q[1]) for q in pts]
            g['symlines'] += list(zip(pts, pts[1:]))
        plen = {pn.get('name'): PIN_LEN.get(pn.get('length') or 'long', 7.62) for pn in lib.sym[symname].iter('pin')}
        g['pinlines'] = []                                 # pin line from its connection point to the body
        for pad, (pname, direc, px, py, rot) in padmap.items():
            L = plen.get(pname, 0)
            if not L:
                continue
            ang = math.radians(float((rot or 'R0').lstrip('M')[1:] or 0))
            ax, ay = round(x0 + px, 3), round(y0 + py, 3)
            g['pinlines'].append(((ax, ay), (round(ax + L * round(math.cos(ang)), 3), round(ay + L * round(math.sin(ang)), 3)),
                                  g['pins'].get(pad)))
        inst.append(g)
        for pad, net in g['pins'].items():
            if pad not in padmap:
                problems.append(f"line {g['line']}: pin {pad} is not on gate {mod} {g['gate']} "
                                f"(gate has {' '.join(sorted(padmap))})"); continue
            pin_use[(g['slot'], pad)].append(g['line'])
            if net == 'NC':
                continue
            pname, direc, px, py, rot = padmap[pad]
            nets.setdefault(net, []).append(dict(slot=g['slot'], gate=g['gate'], pad=pad, rot=rot,
                                                 pin=pname, dir=direc, x=round(x0 + px, 3), y=round(y0 + py, 3)))
        for pad, (pname, direc, *_r) in padmap.items():
            if pad not in g['pins'] and direc == 'in':
                warnings.append(f"{g['slot']} {mod} gate {g['gate']}: input {pad} not listed")
            if g['pins'].get(pad) == 'NC' and direc == 'in':
                warnings.append(f"{g['slot']} {mod} gate {g['gate']}: input {pad} unconnected (NC on print)")
    for (slot, pad), lines in pin_use.items():
        if len(lines) > 1:
            problems.append(f"{slot} pin {pad} used more than once (lines {lines})")
    # gate duplicates
    seen = defaultdict(list)
    for g in inst:
        seen[(g['slot'], g['gate'])].append(g['line'])
    for k, v in seen.items():
        if len(v) > 1:
            problems.append(f"{k[0]} gate {k[1]} placed twice (lines {v})")
    return inst, nets, problems, warnings

def parallel_ok(sh, drv):
    """several outputs on one net are fine when they are identical gates with identical inputs"""
    gates = {(g['slot'], g['gate']): g for g in sh['gates']}
    sigs = []
    for p in drv:
        g = gates[(p['slot'], p['gate'])]
        ins = sorted(n for pad, n in g['pins'].items() if pad != p['pad'])
        sigs.append((g.get('mod'), g['sym'] if 'sym' in g else None, tuple(ins)))
    return len(set(sigs)) == 1


def check_nets(sh, nets, problems, warnings):
    report = dict(inputs=[], outputs=[], internal=[])
    for net, pins in nets.items():
        drv = [p for p in pins if p['dir'] in ('out', 'oc', 'hiz')]
        oc = all(p['dir'] == 'oc' for p in drv) or net in sh['wiredand']
        if net in sh['wiredand']:
            warnings.append(f"net {net!r}: wired-AND of {len(drv)} outputs "
                            f"({', '.join(p['slot']+'-'+p['pad'] for p in drv)})")
        loads = [p for p in pins if p['dir'] == 'in']
        if len(drv) > 1 and not oc and parallel_ok(sh, drv):
            warnings.append(f"net {net!r}: {len(drv)} paralleled gates drive it "
                            f"({', '.join(p['slot']+'-'+p['pad'] for p in drv)}) - same type, same inputs")
        elif len(drv) > 1 and not oc:
            problems.append(f"net {net!r}: {len(drv)} drivers "
                            f"({', '.join(p['slot']+'-'+p['pad'] for p in drv)})")
        analog = any(p['dir'] in ('io', 'pas') for p in pins)   # resistor boards, cables, drivers with undirected pins
        if net.startswith('$') and analog:
            report['internal'].append(net)
        elif net.startswith('$'):
            if len(drv) != 1 and not (oc and drv):
                problems.append(f"local net {net}: needs exactly one driver, has {len(drv)}")
            if not loads:
                problems.append(f"local net {net}: drives nothing")
            report['internal'].append(net)
        elif net in SUPPLY:
            pass
        elif not drv and not any(p['dir'] == 'pas' for p in pins):
            report['inputs'].append(net)
        else:
            report['outputs'].append(net)
            if loads:
                report['internal'].append(net)
        if not net.startswith('$') and net not in SUPPLY and not re.search(r'[ )](H|L)$', net):
            warnings.append(f"net {net!r}: name does not end in H or L")
    for net, groups in sh['wired'].items():
        have = {(p['slot'], p['pad']) for p in nets.get(net, [])}
        for m in (x for g in groups for x in g):
            if m not in have:
                problems.append(f"WIRED {net!r}: {m[0]}.{m[1]} is not on that net")
    return report

# ---------------------------------------------------------------- routing
class Board:
    """Everything already drawn on the sheet, for collision tests."""
    def __init__(self, inst):
        self.wires = []                      # (net, a, b)
        self.pins = {}                       # (x,y) -> net or None
        self.bodies = []                     # (x1,y1,x2,y2)
        self.labels = []                     # (net, box)
        self.pinlines = []                   # (a, b, net): pin line from connection point to body
        self.symlines = []                   # (a, b, slot): every line drawn inside a symbol
        for g in inst:
            for x, y, pad, net in g['allpins']:
                self.pins[(x, y)] = net
            self.bodies += g['bodies']
            self.pinlines += g.get('pinlines', [])
            self.symlines += [(a, b, g['slot']) for a, b in g.get('symlines', [])]
        W, H, m = 17 * MM * SCALE[0], 11 * MM * SCALE[0], 0.25 * MM
        self.inside = (m, m, W - m, H - m)                     # inner border of the frame
        self.keepout = [(W - m - 4.7 * MM, m, W - m, m + 1.4 * MM)]   # title block

    strict = True

    def ok(self, net, segs, own_pins=()):
        own_pins = set(own_pins)
        for a, b in segs:
            # gate bodies: no segment may pass through the inside of a body
            for (x1, y1, x2, y2) in self.bodies:
                if seg_hits_box(a, b, (x1 - 1.0, y1 - 1.0, x2 + 1.0, y2 + 1.0)) and \
                        not any(on_seg(pp, a, b) for pp in own_pins if x1 - 3 <= pp[0] <= x2 + 3):
                    return False
                if seg_hits_box(a, b, (x1 + 0.3, y1 + 0.3, x2 - 0.3, y2 - 0.3)):
                    return False
            # pin lines of other nets: a wire may neither cross nor run along them (Eagle: "net overlaps pin")
            for pa, pb, pn in self.pinlines:
                if pn == net and (pa in (a, b)):
                    continue
                if seg_cross(a, b, pa, pb) and not (pn == net and pa in own_pins):
                    return False
            # pins of anything other than our own endpoints
            for pt, pn in self.pins.items():
                if pt in own_pins and pn == net and pt in (a, b):
                    continue
                if on_seg(pt, a, b):
                    return False
            if self.strict:
                for n2, lb in self.labels:
                    if n2 != net and seg_hits_box(a, b, lb):
                        return False
            for n2, c, d in self.wires:
                if n2 == net:
                    continue
                if overlap(a, b, c, d):
                    return False
                for pt in (a, b):
                    if on_seg(pt, c, d):
                        return False
                for pt in (c, d):
                    if on_seg(pt, a, b):
                        return False
        return True

    def label_ok(self, net, box, own_segs=()):
        x1, y1, x2, y2 = box
        self.why = None
        fx1, fy1, fx2, fy2 = self.inside
        if x1 < fx1 or y1 < fy1 or x2 > fx2 or y2 > fy2:
            self.why = 'the frame border'; return False
        for k in self.keepout:
            if not (x2 <= k[0] or k[2] <= x1 or y2 <= k[1] or k[3] <= y1):
                self.why = 'the title block'; return False
        for a, b, slot in self.symlines:
            if seg_in_box(a, b, box):
                self.why = f'a line of {slot}'; return False
        for b in self.bodies:
            if not (x2 <= b[0] or b[2] <= x1 or y2 <= b[1] or b[3] <= y1):
                self.why = 'a gate body'; return False
        for n2, lb in self.labels:
            if not (x2 <= lb[0] or lb[2] <= x1 or y2 <= lb[1] or lb[3] <= y1):
                self.why = f'label {n2!r}'; return False
        for n2, a, b in self.wires:
            if (a, b) in own_segs:
                continue
            if seg_hits_box(a, b, box):
                self.why = f'wire of {n2!r}'; return False
        for pt in self.pins:
            if x1 < pt[0] < x2 and y1 < pt[1] < y2:
                self.why = f'pin at {pt}'; return False
        return True

    def add_label(self, net, box):
        self.labels.append((net, box))

    def add(self, net, segs):
        for a, b in segs:
            self.wires.append((net, a, b))


def seg_in_box(a, b, box):
    """any-angle segment a-b passes through the open inside of box (Liang-Barsky clip)"""
    x1, y1, x2, y2 = box
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p_, q_ in ((-dx, a[0] - x1), (dx, x2 - a[0]), (-dy, a[1] - y1), (dy, y2 - a[1])):
        if abs(p_) < 1e-12:
            if q_ <= 0:
                return False
            continue
        r = q_ / p_
        if p_ < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 >= t1:
            return False
    return True


def seg_cross(a, b, c, d, eps=1e-6):
    """axis-aligned segments a-b and c-d share any point"""
    def box(p, q):
        return min(p[0], q[0]) - eps, min(p[1], q[1]) - eps, max(p[0], q[0]) + eps, max(p[1], q[1]) + eps
    x1, y1, x2, y2 = box(a, b)
    u1, v1, u2, v2 = box(c, d)
    return not (x2 < u1 or u2 < x1 or y2 < v1 or v2 < y1)


def on_seg(p, a, b, eps=1e-6):
    if abs(a[0] - b[0]) < eps and abs(p[0] - a[0]) < eps:
        return min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps
    if abs(a[1] - b[1]) < eps and abs(p[1] - a[1]) < eps:
        return min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps
    return False

def overlap(a1, b1, a2, b2):
    if a1[0] == b1[0] == a2[0] == b2[0]:
        return min(max(a1[1], b1[1]), max(a2[1], b2[1])) > max(min(a1[1], b1[1]), min(a2[1], b2[1]))
    if a1[1] == b1[1] == a2[1] == b2[1]:
        return min(max(a1[0], b1[0]), max(a2[0], b2[0])) > max(min(a1[0], b1[0]), min(a2[0], b2[0]))
    return False

def seg_hits_box(a, b, box):
    x1, y1, x2, y2 = box
    if x2 <= x1 or y2 <= y1:
        return False
    if a[0] == b[0]:
        return x1 < a[0] < x2 and max(a[1], b[1]) > y1 and min(a[1], b[1]) < y2
    if a[1] == b[1]:
        return y1 < a[1] < y2 and max(a[0], b[0]) > x1 and min(a[0], b[0]) < x2
    return False

def path(pts):
    pts = [(round(x, 3), round(y, 3)) for x, y in pts]
    out = []
    for a, b in zip(pts, pts[1:]):
        if a != b:
            out.append((a, b))
    return out


def candidates_drv(p, q):
    """routes from driver p (pointing right) to input q (pointing left), most DEC-like first."""
    px, py, qx, qy = p['x'], p['y'], q['x'], q['y']
    xms = [snap(qx - k * GRID) for k in range(1, 12) if snap(qx - k * GRID) > px + GRID / 2]
    for xm in xms:                                           # simple L / Z
        yield path([(px, py), (xm, py), (xm, qy), (qx, qy)])
    for xa in [snap(px + k * GRID) for k in range(1, 6)]:    # Z the other way
        if xa < qx - GRID / 2:
            yield path([(px, py), (xa, py), (xa, qy), (qx, qy)])
    # go round via a horizontal channel
    xas = [snap(px + k * GRID) for k in range(1, 6)]
    xms2 = [snap(qx - k * GRID) for k in range(1, 10)]
    for dy in range(1, 40):
        for sgn in (1, -1):
            for base in (qy, py):
                yk = snap(base + sgn * dy * GRID)
                for xa in xas:
                    for xm in xms2:
                        yield path([(px, py), (xa, py), (xa, yk), (xm, yk), (xm, qy), (qx, qy)])


def outward(p):
    """unit step pointing away from the body at pin p (its pin line runs from the connection point along rot)"""
    a = int((p.get('rot') or 'R0').lstrip('M')[1:] or 0)
    return {0: (-1, 0), 90: (0, -1), 180: (1, 0), 270: (0, 1)}[a % 360]


def candidates_vert(p, q):
    """p and q both leave their bodies vertically, facing each other (outputs up into a connector bar's contacts):
    a vertical Z through a horizontal channel between them, nearest the far pin first"""
    dp, dq = outward(p), outward(q)
    if dp[0] or dq[0] or dp[1] == dq[1]:
        return
    lo, hi = sorted((p['y'], q['y']))
    n = int(round((hi - lo) / GRID))
    for k in range(1, n):
        ym = snap(q['y'] - dq[1] * -k * GRID) if False else snap(q['y'] + dq[1] * k * GRID)
        if lo < ym < hi:
            yield path([(p['x'], p['y']), (p['x'], ym), (q['x'], ym), (q['x'], q['y'])])


def candidates_tie(pins, xs_hint):
    """inputs tied together with no driver on the sheet: a vertical bus left of them."""
    xmin = min(p['x'] for p in pins)
    ys = [p['y'] for p in pins]
    for k in range(2, 14):
        xb = snap(xmin - k * GRID)
        segs = [((p['x'], p['y']), (xb, p['y'])) for p in pins] + [((xb, min(ys)), (xb, max(ys)))]
        yield xb, [s for s in segs if s[0] != s[1]]


def first_ok(board, net, cands, own):
    """first candidate that keeps clear of everything; failing that, one that only crosses label text"""
    for strict in (True, False):
        board.strict = strict
        for w in cands:
            if board.ok(net, w, own):
                board.strict = True
                return w
    board.strict = True
    return None


def make_segments(sh, nets, inst):
    board = Board(inst)
    out = OrderedDict((n, []) for n in nets)
    problems = []
    plan = []
    # gate texts (slot / module) are obstacles for labels too - covered by the body boxes
    # 1. fixed things first: stubs + labels for every use by name
    for net, pins in nets.items():
        named = not net.startswith('$')
        groups = [set(map(tuple, g)) for g in sh['wired'].get(net, [])] if named \
            else [{(p['slot'], p['pad']) for p in pins}]
        ingroup = set().union(*groups) if groups else set()
        for p in pins:
            if (p['slot'], p['pad']) in ingroup:
                continue
            d = -1 if p['dir'] == 'in' else 1
            rot = 'R180' if d < 0 else 'R0'
            if p['dir'] in ('pas', 'io') and p.get('rot') in ('R0', 'R180'):   # passive/io pins: by their side
                d = -1 if p['rot'] == 'R0' else 1
                rot = 'R180' if d < 0 else 'R0'
            vert = p['dir'] in ('out', 'in', 'sup', 'pwr') and p.get('rot') in ('R90', 'R270')   # delay taps, connector contacts, supply pins
            if p['dir'] in ('sup', 'pwr') and p.get('rot', 'R0') in ('R0', 'R180'):   # supply pins: by their side
                d = -1 if p.get('rot', 'R0') == 'R0' else 1
                rot = 'R180' if d < 0 else 'R0'
            if vert:                       # R270 pin: body below, stub goes up; R90: stub goes down
                d = 1 if p['rot'] == 'R270' else -1
                rot = 'R90' if d > 0 else 'R270'
            def stub_end(n):
                if vert:
                    return (p['x'], round(snap(p['y'] + d * n * GRID), 3))
                return (round(snap(p['x'] + d * n * GRID), 3), p['y'])
            for n in (3, 2, 4, 5, 6, 1):
                e = stub_end(n)
                w = [((p['x'], p['y']), e)]
                box = label_box(e[0], e[1], rot, net)
                if board.ok(net, w, [(p['x'], p['y'])]) and board.label_ok(net, box, w):
                    break
            else:
                e = stub_end(3); w = [((p['x'], p['y']), e)]
                box = label_box(e[0], e[1], rot, net)
                board.label_ok(net, box, w)
                problems.append(f'label {net!r} at {p["slot"]}-{p["pad"]} overlaps {board.why}')
            board.add(net, w); board.add_label(net, box)
            out[net].append(dict(pins=[p], wires=w, labels=[(e[0], e[1], rot)]))
        for grp in groups:
            tree = [p for p in pins if (p['slot'], p['pad']) in grp]
            if tree:
                plan.append((net, named, tree))
    # 2. wired groups, short ones first
    def span(item):
        t = item[2]
        return (max(p['x'] for p in t) - min(p['x'] for p in t)) + (max(p['y'] for p in t) - min(p['y'] for p in t))
    for net, named, tree in sorted(plan, key=span):
        own = [(p['x'], p['y']) for p in tree]
        drv = [p for p in tree if p['dir'] != 'in']
        wires = []
        lab = None
        if drv:
            root = drv[0]
            done = {}
            for q in tree:
                if q is root:
                    continue
                k = (q['slot'], q['gate'])
                if k in done:
                    xm, y1 = done[k]
                    w = path([(q['x'], q['y']), (xm, q['y']), (xm, y1)])
                    if board.ok(net, w, own):
                        wires += w; board.add(net, w); continue
                w = first_ok(board, net, list(candidates_vert(root, q)) + list(candidates_drv(root, q)), own)
                if w is None:
                    problems.append(f'could not route {net} to {q["slot"]}-{q["pad"]}')
                    continue
                wires += w; board.add(net, w)
                done[k] = (w[-1][0][0], q['y'])
            if named:
                x0, y0 = root['x'], root['y']
                own_x = [a[0] for a, b in wires if a[0] == b[0] and a[0] > x0 and min(a[1], b[1]) <= y0 <= max(a[1], b[1])]
                opts = [path([(x0, y0), (snap(max([x0 + 3 * GRID] + [x + 2 * GRID for x in own_x])), y0)])]
                verts = [(a, b) for a, b in wires if a[0] == b[0]]
                for (a, b) in verts:                              # hang off a trunk, up or down
                    for sgn in (1, -1):
                        top = (a[0], max(a[1], b[1]) if sgn > 0 else min(a[1], b[1]))
                        for h in (3, 4, 5, 6):
                            yk = snap(top[1] + sgn * h * GRID)
                            opts.append(path([top, (top[0], yk), (snap(top[0] + 4 * GRID), yk)]))
                for sgn in (1, -1):                               # rise/drop right after the driver
                    for h in (3, 4, 5, 6, 8):
                        xa = snap(x0 + 2 * GRID)
                        yk = snap(y0 + sgn * h * GRID)
                        opts.append(path([(x0, y0), (xa, y0), (xa, yk), (snap(xa + 4 * GRID), yk)]))
                lab = None
                for strict in (True, False):
                    board.strict = strict
                    for w in opts:
                        box = label_box(w[-1][1][0], w[-1][1][1], 'R0', net)
                        if board.ok(net, w, own) and board.label_ok(net, box, w):
                            wires += w; board.add(net, w); board.add_label(net, box)
                            lab = (w[-1][1][0], w[-1][1][1], 'R0'); break
                    if lab:
                        break
                board.strict = True
                if not lab:
                    problems.append(f'no room for label {net}')
        else:                                                    # tied inputs, signal from elsewhere
            ties = list(candidates_tie(tree, None))
            w = first_ok(board, net, [t[1] for t in ties], own)
            if w is None:
                problems.append(f'could not tie {net}')
                continue
            xb = next(t[0] for t in ties if t[1] is w)
            wires += w; board.add(net, w)
            if named:
                ys = sorted(p['y'] for p in tree)
                opts = []
                for y in [tree[0]['y']] + ys:
                    opts.append(path([(xb, y), (snap(xb - 4 * GRID), y)]))
                for h in (2, 3, 4, 5, 6, 8, 10, 12):
                    opts.append(path([(xb, ys[-1]), (xb, snap(ys[-1] + h * GRID)), (snap(xb - 4 * GRID), snap(ys[-1] + h * GRID))]))
                    opts.append(path([(xb, ys[0]), (xb, snap(ys[0] - h * GRID)), (snap(xb - 4 * GRID), snap(ys[0] - h * GRID))]))
                lab = None
                for strict in (True, False):
                    board.strict = strict
                    for w in opts:
                        box = label_box(w[-1][1][0], w[-1][1][1], 'R180', net)
                        if board.ok(net, w, own) and board.label_ok(net, box, w):
                            wires += w; board.add(net, w); board.add_label(net, box)
                            lab = (w[-1][1][0], w[-1][1][1], 'R180'); break
                    if lab:
                        break
                board.strict = True
                if not lab:
                    problems.append(f'no room for label {net}')
        out[net].append(dict(pins=tree, wires=wires, labels=[lab] if lab else []))
    if problems:
        print('ROUTING PROBLEMS:\n  ' + '\n  '.join(problems))
    sh['_board'] = board                       # write_sch places the print's notes clear of everything drawn
    sh['_inst'] = inst
    return out


def untangle(wires, terminals):
    """drop wires that close a loop (shortest wires and wires between terminals are kept first),
    then prune dangling ends that reach no terminal (pin or label point)"""
    def k(pt):
        return (round(pt[0], 3), round(pt[1], 3))
    term = {k(t) for t in terminals}
    order = sorted(wires, key=lambda w: (math.hypot(w[1][0] - w[0][0], w[1][1] - w[0][1]),
                                         -((k(w[0]) in term) + (k(w[1]) in term))))
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    kept = []
    for w in order:
        a, b = find(k(w[0])), find(k(w[1]))
        if a == b:
            continue                                  # closes a loop
        parent[a] = b
        kept.append(w)
    changed = True
    while changed:
        changed = False
        deg = defaultdict(int)
        for w in kept:
            deg[k(w[0])] += 1; deg[k(w[1])] += 1
        for w in list(kept):
            for e in (w[0], w[1]):
                if deg[k(e)] == 1 and k(e) not in term:
                    kept.remove(w); changed = True
                    break
    return kept

def merge_wires(wires, cut_at=()):
    """merge overlapping collinear pieces of one net, split at every branch point"""
    hs, vs = {}, {}
    for a, b in wires:
        if a[1] == b[1]:
            hs.setdefault(a[1], []).append(sorted((a[0], b[0])))
        elif a[0] == b[0]:
            vs.setdefault(a[0], []).append(sorted((a[1], b[1])))
    def merge(iv):
        iv.sort(); out = []
        for lo, hi in iv:
            if out and lo <= out[-1][1] + 1e-6:
                out[-1][1] = max(out[-1][1], hi)
            else:
                out.append([lo, hi])
        return out
    H = [(y, lo, hi) for y, iv in hs.items() for lo, hi in merge(iv)]
    V = [(x, lo, hi) for x, iv in vs.items() for lo, hi in merge(iv)]
    pts = set((round(x, 3), round(y, 3)) for x, y in cut_at)
    for y, lo, hi in H: pts |= {(lo, y), (hi, y)}
    for x, lo, hi in V: pts |= {(x, lo), (x, hi)}
    for y, lo, hi in H:
        for x, vlo, vhi in V:
            if lo - 1e-6 <= x <= hi + 1e-6 and vlo - 1e-6 <= y <= vhi + 1e-6:
                pts.add((x, y))
    out = []
    for y, lo, hi in H:
        cuts = sorted({lo, hi} | {p[0] for p in pts if abs(p[1] - y) < 1e-6 and lo < p[0] < hi})
        out += [((round(c1, 3), y), (round(c2, 3), y)) for c1, c2 in zip(cuts, cuts[1:])]
    for x, lo, hi in V:
        cuts = sorted({lo, hi} | {p[1] for p in pts if abs(p[0] - x) < 1e-6 and lo < p[1] < hi})
        out += [((x, round(c1, 3)), (x, round(c2, 3))) for c1, c2 in zip(cuts, cuts[1:])]
    return out

def junctions(wires, pins=()):
    deg = defaultdict(int)
    for a, b in wires:
        deg[a] += 1; deg[b] += 1
    pts = list(deg)
    for pt in pts:
        for a, b in wires:
            if pt in (a, b):
                continue
            if a[0] == b[0] == pt[0] and min(a[1], b[1]) < pt[1] < max(a[1], b[1]):
                deg[pt] += 2
            elif a[1] == b[1] == pt[1] and min(a[0], b[0]) < pt[0] < max(a[0], b[0]):
                deg[pt] += 2
    pinset = {(round(p[0], 3), round(p[1], 3)) for p in pins}
    for pt in deg:
        if (round(pt[0], 3), round(pt[1], 3)) in pinset:
            deg[pt] += 1                              # a pin with two wires leaving it is a T too
    return [pt for pt, d in deg.items() if d >= 3]

def join_touching(sl):
    """segments of one net whose wires share an end point (two stubs meeting at one label point)
    are one segment: Eagle reports separate segments that touch as close-but-unconnected"""
    def ends(s):
        return {(round(x, 3), round(y, 3)) for w in s['wires'] for (x, y) in w}
    sl = list(sl)
    changed = True
    while changed:
        changed = False
        for i in range(len(sl)):
            for j in range(i + 1, len(sl)):
                if ends(sl[i]) & ends(sl[j]):
                    a, b = sl[i], sl[j]
                    a['pins'] = a['pins'] + b['pins']
                    a['wires'] = a['wires'] + b['wires']
                    seen = {(round(l[0], 3), round(l[1], 3)) for l in a['labels']}
                    a['labels'] = a['labels'] + [l for l in b['labels'] if (round(l[0], 3), round(l[1], 3)) not in seen]
                    a['joined'] = True
                    del sl[j]
                    changed = True
                    break
            if changed:
                break
    return sl

# ---------------------------------------------------------------- XML
def f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')

def write_sch(sh, lib, inst, segs, path):
    src = lib.root
    eagle = ET.Element('eagle', version='6.6.0')
    drawing = ET.SubElement(eagle, 'drawing')
    drawing.append(copy.deepcopy(src.find('drawing/settings')))
    ET.SubElement(drawing, 'grid', distance='0.1', unitdist='inch', unit='inch', style='lines',
                  multiple='1', display='no', altdistance='0.01', altunitdist='inch', altunit='inch')
    drawing.append(copy.deepcopy(src.find('drawing/layers')))
    sch = ET.SubElement(drawing, 'schematic', xreflabel='%F%N/%S.%C%R', xrefpart='/%S.%C%R')
    ET.SubElement(sch, 'description').text = f"{sh['drawing']} rev {sh['rev']} {sh['title']}"
    libs = ET.SubElement(sch, 'libraries')
    # trimmed copy of the library: only the devicesets used
    used = sorted(set(sh['parts'].values()))
    L = ET.SubElement(libs, 'library', name='dec-m')
    syms_needed, pk_needed = set(), set()
    for m in used:
        d = lib.ds[m]
        for g in d.iter('gate'):
            syms_needed.add(g.get('symbol'))
        for dv in d.iter('device'):
            if dv.get('package'):
                pk_needed.add(dv.get('package'))
    pk = ET.SubElement(L, 'packages')
    for p in lib.lib.iter('package'):
        if p.get('name') in pk_needed:
            pk.append(copy.deepcopy(p))
    sy = ET.SubElement(L, 'symbols')
    for s in lib.lib.iter('symbol'):
        if s.get('name') in syms_needed:
            sy.append(copy.deepcopy(s))
    dss = ET.SubElement(L, 'devicesets')
    for m in used:
        dss.append(copy.deepcopy(lib.ds[m]))
    # power: every power-pin name of every placed module needs a supply symbol on this sheet
    pwr = []
    for m in used:
        for g in lib.ds[m].iter('gate'):
            for pn in lib.sym[g.get('symbol')].iter('pin'):
                if pn.get('direction') == 'pwr' and pn.get('name') not in pwr:
                    pwr.append(pn.get('name'))
    # a contact the print ties to a supply by name (e.g. +5V drawn as VCC on a cable connector) needs the symbol too
    for g in sh['gates']:
        for v in g['pins'].values():
            if v in SUPPLY_ORDER and v not in pwr:
                pwr.append(v)
    pwr.sort(key=lambda n: (SUPPLY_ORDER.index(n) if n in SUPPLY_ORDER else 99, n))
    # supply symbols: from supply2 where it has the name, else from dec-m (e.g. -30V)
    sup_src = []                                       # (power name, library name, deviceset elem, gate name, pin elem)
    sup2 = getattr(lib, 'supply', None)
    S2 = None
    for n in pwr:
        if sup2 is not None and n in sup2.ds:
            src, srcname = sup2, SUPPLY_LIB
        elif n in lib.ds:
            src, srcname = lib, 'dec-m'
        else:
            raise SystemExit(f'no supply symbol for power net {n!r} in supply2 or dec-m')
        d = src.ds[n]
        g = next(d.iter('gate'))
        sym_ = src.sym[g.get('symbol')]
        pin = next(pn for pn in sym_.iter('pin') if pn.get('direction') == 'sup')
        sup_src.append((n, srcname, d, g.get('name'), pin))
        if srcname == SUPPLY_LIB:
            if S2 is None:
                S2 = ET.SubElement(libs, 'library', name=SUPPLY_LIB)
                if sup2.lib.find('description') is not None:
                    S2.append(copy.deepcopy(sup2.lib.find('description')))
                ET.SubElement(S2, 'packages'); ET.SubElement(S2, 'symbols'); ET.SubElement(S2, 'devicesets')
            S2.find('symbols').append(copy.deepcopy(sym_))
            S2.find('devicesets').append(copy.deepcopy(d))
        else:
            if sym_.get('name') not in {x.get('name') for x in sy}:
                sy.append(copy.deepcopy(sym_))
            if n not in {x.get('name') for x in dss}:
                dss.append(copy.deepcopy(d))
    ET.SubElement(sch, 'attributes'); ET.SubElement(sch, 'variantdefs')
    cl = ET.SubElement(sch, 'classes')
    ET.SubElement(cl, 'class', number='0', name='default', width='0', drill='0')
    parts = ET.SubElement(sch, 'parts')
    for slot, mod in sh['parts'].items():
        ET.SubElement(parts, 'part', name=slot, library='dec-m', deviceset=mod, device='', value=sh.get('values', {}).get(slot, mod))
    code = re.sub(r'[^A-Z0-9]', '', sh['drawing'].split('-')[-1].upper())
    supplies = [(f'SUPPLY_{code}_{k + 1}',) + t for k, t in enumerate(sup_src)]
    sh['_supplies'] = supplies
    for pn_, n, ln, d, gname, pin in supplies:
        ET.SubElement(parts, 'part', name=pn_, library=ln, deviceset=n, device='', value=n)
    sheets = ET.SubElement(sch, 'sheets')
    sheet = ET.SubElement(sheets, 'sheet')
    # sheet description: the drawing's three-letter suffix first, so sheets are easy to tell apart in a merged schematic
    parts = sh['drawing'].split('-')
    tag = parts.pop()
    while parts and re.fullmatch(r'\d+[A-Z]?|[A-Z]', tag):
        tag = parts.pop() + '-' + tag              # e.g. MMSW-1A rather than 1A
    ET.SubElement(sheet, 'description').text = f"{tag} {sh['title']} ({sh['drawing']} rev {sh['rev']})"
    plain = ET.SubElement(sheet, 'plain')
    W, H = 17 * MM * SCALE[0], 11 * MM * SCALE[0]
    def pline(x1, y1, x2, y2, w=0.4064, layer='94'):
        ET.SubElement(plain, 'wire', x1=f(x1), y1=f(y1), x2=f(x2), y2=f(y2), width=f(w), layer=layer)
    def ptext(t, x, y, size=2.54, layer='94', align=None, font=None):
        e = ET.SubElement(plain, 'text', x=f(x), y=f(y), size=f(size), layer=layer)
        if align: e.set('align', align)
        if font: e.set('font', font)
        e.text = t
    m = 0.25 * MM
    for a, b in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
        pline(*a, *b, w=0.8)
    for a, b in [((m, m), (W - m, m)), ((W - m, m), (W - m, H - m)), ((W - m, H - m), (m, H - m)), ((m, H - m), (m, m))]:
        pline(*a, *b)
    for i in range(8):                      # zones 8..1 across, D..A down
        x = m + (W - 2 * m) * i / 8
        if i: pline(x, 0, x, m); pline(x, H - m, x, H)
        ptext(str(8 - i), x + (W - 2 * m) / 16, H - m / 2, 3.81, align='center')
        ptext(str(8 - i), x + (W - 2 * m) / 16, m / 2, 3.81, align='center')
    for i in range(4):
        y = m + (H - 2 * m) * i / 4
        if i: pline(0, y, m, y); pline(W - m, y, W, y)
        ptext('ABCD'[i], m / 2, y + (H - 2 * m) / 8, 3.81, align='center')
        ptext('ABCD'[i], W - m / 2, y + (H - 2 * m) / 8, 3.81, align='center')
    tx, ty = W - m - 4.6 * MM, m + 0.25 * MM
    ptext(sh['title'], tx, ty + 0.9 * MM, 2.54)
    ptext(f"D-BS-{sh['drawing']}  REV {sh['rev']}", tx, ty + 0.55 * MM, 2.54)
    ptext('Transcribed from ' + os.environ.get('BS_SOURCE', 'DEC-12-HR1B-D Vol III (Jun 72)'), tx, ty + 0.2 * MM, 1.778)
    for x1, y1, x2, y2 in sh.get('boxes', []):
        (a, b), (c, d) = px2mm(x1, y1), px2mm(x2, y2)
        for p_, q_ in [((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))]:
            ET.SubElement(plain, 'wire', x1=f(p_[0]), y1=f(p_[1]), x2=f(q_[0]), y2=f(q_[1]), width=f(0.254), layer='94', style='shortdash')
    for x, y, t in sh.get('texts', []):
        a, b = px2mm(x, y)
        ptext(t, a, b, 1.778)
    insts = ET.SubElement(sheet, 'instances')
    for g in inst:
        ie = ET.SubElement(insts, 'instance', part=g['slot'], gate=g['gate'], x=f(g['ex']), y=f(g['ey']))
        if g.get('rot'):
            ie.set('rot', g['rot'])
    sup_xy = {}
    for k, (pn_, n, ln, d, gname, pin) in enumerate(supplies):   # a row of supply symbols in the lower left corner
        px, py = float(pin.get('x')), float(pin.get('y'))
        X = snap(m + 0.35 * MM + k * 0.5 * MM)
        up = py < 0                                    # symbol above its pin (VCC style): stub goes down
        Y = snap(m + 0.35 * MM) if not up else snap(m + 0.55 * MM)
        if k + 1 in sh.get('supplyat', {}):            # placed by hand in Eagle and carried back (SUPPLYAT)
            ix, iy = sh['supplyat'][k + 1]
            X, Y = ix + px, iy + py
        sup_xy[pn_] = (X, Y, -2.54 if up else 2.54)
        ET.SubElement(insts, 'instance', part=pn_, gate=gname, x=f(X - px), y=f(Y - py))
    ET.SubElement(sheet, 'busses')
    nets_el = ET.SubElement(sheet, 'nets')
    sup_net = {}
    for pn_, n, ln, d, gname, pin in supplies:        # supply pins define the power nets the implicit pins join
        ne = sup_net[n] = ET.SubElement(nets_el, 'net', name=n, **{'class': '0'})
        se = ET.SubElement(ne, 'segment')
        ET.SubElement(se, 'pinref', part=pn_, gate=gname, pin=pin.get('name'))
        x, y, dy = sup_xy[pn_]
        ET.SubElement(se, 'wire', x1=f(x), y1=f(y), x2=f(x), y2=f(y + dy), width='0.1524', layer='91')
    for net in list(segs):
        segs[net] = join_touching(segs[net])
    for net, sl in segs.items():
        ne = sup_net.get(eagle_name(net))              # a sheet net named like a supply joins the supply's net
        if ne is None:
            ne = ET.SubElement(nets_el, 'net', name=eagle_name(net), **{'class': '0'})
        for s in sl:
            s['wires'] = merge_wires(s['wires'], [(p['x'], p['y']) for p in s['pins']])
            n0 = len(s['wires'])
            s['wires'] = untangle(s['wires'], [(p['x'], p['y']) for p in s['pins']] + [(l[0], l[1]) for l in s['labels']])
            if not s['wires'] and n0:
                raise SystemExit(f'untangle removed every wire of a segment of {net}')
            se = ET.SubElement(ne, 'segment')
            for p in s['pins']:
                ET.SubElement(se, 'pinref', part=p['slot'], gate=p['gate'], pin=p['pin'])
            for (a, b) in s['wires']:
                ET.SubElement(se, 'wire', x1=f(a[0]), y1=f(a[1]), x2=f(b[0]), y2=f(b[1]),
                              width='0.1524', layer='91')
            for pt in junctions(s['wires'], [(p['x'], p['y']) for p in s['pins']]):
                ET.SubElement(se, 'junction', x=f(pt[0]), y=f(pt[1]))
            for lab in s['labels']:
                x, y, rot = lab
                # label must sit on a wire: keep it where it is if it already lies on one
                # (two stubs joined through a label point), else put it on the nearest stub end
                on = any((abs(a[0] - b[0]) < 1e-6 and abs(a[0] - x) < 1e-6 and min(a[1], b[1]) - 1e-6 <= y <= max(a[1], b[1]) + 1e-6) or
                         (abs(a[1] - b[1]) < 1e-6 and abs(a[1] - y) < 1e-6 and min(a[0], b[0]) - 1e-6 <= x <= max(a[0], b[0]) + 1e-6)
                         for a, b in s['wires']) and s.get('joined')
                if on:
                    e = ET.SubElement(se, 'label', x=f(x), y=f(y), size=f(LABEL_SIZE), layer='95')
                    if rot != 'R0':
                        e.set('rot', rot)
                    continue
                wx = min((w for w in s['wires']), key=lambda w: min(abs(w[1][0] - x) + abs(w[1][1] - y),
                                                                     abs(w[0][0] - x) + abs(w[0][1] - y)))
                end = wx[1] if abs(wx[1][0] - x) + abs(wx[1][1] - y) <= abs(wx[0][0] - x) + abs(wx[0][1] - y) else wx[0]
                e = ET.SubElement(se, 'label', x=f(end[0]), y=f(end[1]), size=f(LABEL_SIZE), layer='95')
                if rot != 'R0':
                    e.set('rot', rot)
    netwires = [((float(w.get('x1')), float(w.get('y1'))), (float(w.get('x2')), float(w.get('y2'))))
                for w in nets_el.iter('wire')]
    netlabels = [(float(l.get('x')), float(l.get('y'))) for l in nets_el.iter('label')]
    netwires += pin_lines(libs, sch.find('parts'), sheet)          # long pins reach well outside a gate's body
    place_decnotes(sh, ptext, W, H, m, netwires, netlabels)    # last, so it sees every wire and label written
    ET.indent(eagle)
    with open(path, 'w') as fh:
        fh.write('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">\n')
        fh.write(ET.tostring(eagle, encoding='unicode'))
        fh.write('\n')

# ---------------------------------------------------------------- reports
def main():
    sheet_txt, lbr, outdir = sys.argv[1:4]
    sh = parse(sheet_txt)
    lib = Lib(lbr)
    sp = os.path.join(os.path.dirname(os.path.abspath(lbr)), 'supply2.lbr')
    lib.supply = Lib(sp) if os.path.exists(sp) else None
    inst, nets, problems, warnings = build(sh, lib)
    rep = check_nets(sh, nets, problems, warnings)
    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, sh['drawing'])

    with open(base + '.net.txt', 'w') as fh:
        fh.write(f"# netlist for {sh['drawing']} rev {sh['rev']} {sh['title']}\n")
        fh.write("# net : slot-pin(direction) ...\n")
        for net in sorted(nets, key=lambda n: (n.startswith('$'), n)):
            fh.write(f"{net} : " + ' '.join(f"{p['slot']}-{p['pad']}({p['dir']})" for p in nets[net]) + '\n')

    with open(base + '.parts.txt', 'w') as fh:
        fh.write(f"# parts list for {sh['drawing']}\n# slot module  gates used  |  spare gates\n")
        for slot, mod in sh['parts'].items():
            usedg = [g['gate'] for g in inst if g['slot'] == slot]
            allg = [g.get('name') for g in lib.ds[mod].iter('gate')
                    if lib.gate_info(mod, g.get('name'))[1] and
                    any(d == 'out' for (_, d, *_r) in lib.gate_info(mod, g.get('name'))[1].values())]
            spare = [g for g in allg if g not in usedg]
            fh.write(f"{slot:4} {mod:6} {' '.join(usedg):30} | {' '.join(spare)}\n")

    with open(base + '.check.txt', 'w') as fh:
        fh.write(f"# check report for {sh['drawing']} rev {sh['rev']}\n")
        fh.write(f"gates: {len(inst)}   parts: {len(sh['parts'])}   nets: {len(nets)}\n\n")
        fh.write(f"ERRORS ({len(problems)})\n" + ''.join(f"  {p}\n" for p in problems) + '\n')
        fh.write(f"WARNINGS ({len(warnings)})\n" + ''.join(f"  {w}\n" for w in warnings) + '\n')
        fh.write(f"RENAMED (-X H -> X L, -X L -> X H, X (1)L -> X (0)H, X (0)L -> X (1)H) ({len(sh['renames'])})\n" + ''.join(f"  line {l}: {a!r} -> {b!r}\n" for l, a, b in sh['renames']) + '\n')
        fh.write(f"NOTES FROM TRANSCRIPTION ({len(sh['notes'])})\n" + ''.join(f"  {n}\n" for n in sh['notes']) + '\n')
        fh.write(f"SIGNALS COMING FROM OTHER SHEETS ({len(rep['inputs'])})\n" + ''.join(f"  {n}\n" for n in sorted(rep['inputs'])) + '\n')
        fh.write(f"SIGNALS GENERATED HERE ({len(rep['outputs'])})\n" + ''.join(f"  {n}\n" for n in sorted(rep['outputs'])) + '\n')

    segs = make_segments(sh, nets, inst)
    write_sch(sh, lib, inst, segs, base + '.sch')
    print(open(base + '.check.txt').read())

if __name__ == '__main__':
    main()
