#!/usr/bin/env python3
"""Insert a cover index sheet and module-locator sheets at the front of the merged PDP-12 master schematic.

The cover lists every logic sheet by its sheet number in the master, with drawing number, revision, title and the
Vol III PDF page. The module locator lists every backplane slot (sorted), its module type and the master sheet
numbers that use it. Text only (frame + text on layer 94); the logic sheets are not changed.
Also adds an EMPTY (dec-m) part for every unused slot of rows A..R x 01..40, listed on sheet 1, so the board
script places blank slots too.
usage: add_index.py master.sch out.sch dec-m.lbr source.txt ...
"""
import re
import sys
from xml.sax.saxutils import escape

import os
BACKPLANE_ROWS = os.environ.get('PDP12_ROWS', 'ABCDEFHJKLMNPR')   # the older machine: ABCDEFHJKLMN; FPP12A: ABCDEFHJKL
NSLOTS = int(os.environ.get('IDX_SLOTS', '40'))   # slots per row (FPP12A: 32)
MACHINE = os.environ.get('IDX_MACHINE', 'PDP-12')
SOURCE = os.environ.get('IDX_SOURCE', 'DEC-12-HR1B-D Maintenance Manual Vol III (Jun 72).  PG = Vol III PDF page.')
ROWS = 96          # text rows per column (ROWS-4 used, clears the title block)
TOP = 338.0         # y of the first row (mm)
STEP = 3.175        # row pitch (mm)
SIZE = 2.1          # text size (mm)


def txt(x, y, s, size=SIZE, bold=False):
    r = ' ratio="12"' if bold else ''
    return f'<text x="{x:.2f}" y="{y:.2f}" size="{size}" layer="94"{r}>{escape(s)}</text>'


def slot_key(s):
    m = re.match(r'([A-Z]+)(\d+)', s)
    return (m.group(1)[0], int(m.group(2)), m.group(1)) if m else (s, 0, s)


def main():
    master, out, lbr, srcs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    doc = open(master, encoding='utf-8').read()

    # sheet order as merged: description "TITLE (NAME rev R)"
    descs = re.findall(r'<sheet>\s*<description>([^<]*)</description>', doc)
    order = []
    for d in descs:
        m = re.search(r'\((\S+) rev ([^)]*)\)\s*$', d)
        order.append(m.group(1) if m else d)

    info = {}  # sheet name -> dict(rev,title,page,parts)
    for f in srcs:
        t = open(f, encoding='utf-8').read()
        m = re.search(r'^SHEET (\S+) (\S+) "([^"]*)"', t, re.M)
        if not m:
            continue
        pg = re.search(r'PDF page (\d+)', t)
        parts = re.findall(r'^PART (\S+) (\S+)', t, re.M)
        info[m.group(1)] = dict(rev=m.group(2), title=m.group(3), page=pg.group(1) if pg else '', parts=parts)

    # module locator data
    slots = {}
    for i, name in enumerate(order):
        for slot, mod in info.get(name, {}).get('parts', []):
            e = slots.setdefault(slot, [set(), []])
            e[0].add(mod)
            e[1].append(i)

    # frame: the first sheet's <plain> without its three title-block texts
    plain = min(re.findall(r'<sheet>\s*<description>[^<]*</description>\s*<plain>(.*?)</plain>', doc, re.S),
                key=lambda p: p.count('<wire'))       # the barest frame, so no sheet's drawn boxes come along
    frame = [l for l in re.findall(r'<(?:wire|text)[^>]*?(?:/>|>[^<]*</text>)', plain)]
    frame = [l for l in frame if not (l.startswith('<text') and re.search(r'size="(2\.54|1\.778)"', l))]
    W = max(float(v) for v in re.findall(r'x[12]="([-0-9.]+)"', plain))
    H = max(float(v) for v in re.findall(r'y[12]="([-0-9.]+)"', plain))
    top = H - 17.6
    nrows = ROWS - 8 if H > 340 else int((top - 4 - 45) / STEP)      # small (17x11) frame: stay above the title block
    ncol = 3 if W > 500 else 3
    cw = 180 if W > 500 else 138
    per = nrows * ncol
    nloc = -(-len(slots) // per)              # locator sheets
    first = 2 + nloc                          # master sheet number of the first logic sheet

    def sheet(desc, items, title, num):
        tb = [txt(W - 120.65, 35.56, title, 2.54), txt(W - 120.65, 26.67, f'{MACHINE} MASTER  SHEET {num}', 2.54),
              txt(438.15, 17.78, 'Generated from the transcription sources', 1.778)]
        return ('<sheet>\n<description>' + escape(desc) + '</description>\n<plain>\n' + '\n'.join(frame + items + tb) +
                '\n</plain>\n<instances>\n</instances>\n<busses>\n</busses>\n<nets>\n</nets>\n</sheet>\n')

    # ---- cover ----
    it = [txt(12, top + 6, f'{MACHINE} LOGIC  —  SHEET INDEX', 4.0, True),
          txt(12, top + 1.5, f'Sheets 2-{first - 1}: module locator.  Sheets {first}-{first + len(order) - 1}: logic, '
                         f'transcribed from {SOURCE}', 2.2)]
    colx = [(12, 24, 72, 84, 248), (285, 297, 345, 357, 521)] if W > 500 else [(12, 22, 62, 72, 200), (220, 230, 270, 280, 408)]
    rows = nrows
    tmax = 58 if W > 500 else 50
    for k, name in enumerate(order):
        c, r = divmod(k, rows)
        x = colx[c]
        y = top - 6 - r * STEP
        if r == 0:
            for xx, h in zip(x, ('SHEET', 'DRAWING', 'REV', 'TITLE', 'PG')):
                it.append(txt(xx, y + STEP, h, SIZE, True))
        d = info.get(name, {})
        it += [txt(x[0], y, str(first + k)), txt(x[1], y, name), txt(x[2], y, d.get('rev', '')),
               txt(x[3], y, d.get('title', '')[:tmax]), txt(x[4], y, d.get('page', ''))]
    sheets = [sheet('SHEET INDEX (cover)', it, 'SHEET INDEX', 1)]

    # ---- module locator ----
    keys = sorted(slots, key=slot_key)
    for p in range(nloc):
        chunk = keys[p * per:(p + 1) * per]
        it = [txt(12, top + 6, f'{MACHINE} LOGIC  —  MODULE LOCATOR  ({p + 1} of {nloc})', 4.0, True),
              txt(12, top + 1.5, 'Slot, module and the master sheet numbers that place it (see the index on sheet 1). '
                             'Quad modules are listed by their two-row slot name (e.g. CD37 = C37 + D37).', 2.2)]
        for k, s in enumerate(chunk):
            c, r = divmod(k, nrows)
            x0 = 12 + c * cw
            y = top - 6 - r * STEP
            if r == 0:
                it += [txt(x0, y + STEP, 'SLOT', SIZE, True), txt(x0 + 16, y + STEP, 'MODULE', SIZE, True),
                       txt(x0 + 38, y + STEP, 'SHEETS', SIZE, True)]
            mods, idx = slots[s]
            nums = ' '.join(str(first + i) for i in sorted(set(idx)))
            it += [txt(x0, y, s), txt(x0 + 16, y, '/'.join(sorted(mods))), txt(x0 + 38, y, nums)]
        sheets.append(sheet(f'MODULE LOCATOR {p + 1} of {nloc}', it, 'MODULE LOCATOR', 2 + p))

    # ---- empty slots: EMPTY parts on sheet 1 ----
    used = set()
    rows = BACKPLANE_ROWS
    pkg = {}
    for lm in re.finditer(r'<library name="([^"]+)">(.*?)</library>', doc, re.S):
        for dm in re.finditer(r'<deviceset name="([^"]+)".*?</deviceset>', lm.group(2), re.S):
            for dv in re.finditer(r'<device name="([^"]*)" package="([^"]+)"', dm.group(0)):
                pkg[(lm.group(1), dm.group(1), dv.group(1))] = dv.group(2)
    for pm in re.finditer(r'<part name="([A-Z]{1,2}\d{2})" library="([^"]+)" deviceset="([^"]+)" device="([^"]*)"', doc):
        m = re.fullmatch(r'([A-Z])([A-Z]?)(\d{2})', pm.group(1))
        if m.group(1) not in rows:
            continue
        i = rows.index(m.group(1))
        quad = m.group(2) or pkg.get((pm.group(2), pm.group(3), pm.group(4)), '').endswith('-2')
        for r in (rows[i - i % 2] + rows[i - i % 2 + 1]) if quad else m.group(1):
            used.add((r, int(m.group(3))))
    empty = [f'{r}{n:02d}' for r in BACKPLANE_ROWS for n in range(1, NSLOTS + 1) if (r, n) not in used]
    lib = open(lbr, encoding='utf-8').read()
    ds = re.search(r'<deviceset name="EMPTY".*?</deviceset>', lib, re.S).group(0)
    ds = re.sub(r'<device name="(?!")[^"]*".*?</device>\s*', '', ds, flags=re.S)   # keep only the H807 device ("")
    if '<deviceset name="EMPTY"' not in doc:
        doc = re.sub(r'(<library name="dec-m">.*?<devicesets>)', lambda m: m.group(1) + '\n' + ds, doc, count=1, flags=re.S)
    decm = re.search(r'<library name="dec-m">.*?</library>', doc, re.S).group(0)
    for sn in sorted(set(re.findall(r'symbol="([^"]+)"', ds))):      # PART, POWER, -15V ...: copy any the merge lacks
        if f'<symbol name="{sn}">' not in decm:
            sym = re.search(r'<symbol name="%s">.*?</symbol>' % re.escape(sn), lib, re.S).group(0)
            doc = re.sub(r'(<library name="dec-m">.*?<symbols>)', lambda m: m.group(1) + '\n' + sym, doc, count=1, flags=re.S)
    doc = doc.replace('</parts>', ''.join(f'<part name="{e}" library="dec-m" deviceset="EMPTY" device="" value="EMPTY"/>\n'
                                           for e in empty) + '</parts>', 1)
    ex, ey = (285, 200) if W > 500 else (220, top - 4 - (max(0, len(order) - nrows) + 3) * STEP)
    inst = [txt(ex, ey, f'EMPTY SLOTS ({len(empty)}): blank H807 positions, for the board layout', SIZE, True)]
    for k, e in enumerate(empty):
        inst.append(f'<instance part="{e}" gate="G$3" x="{ex + (k % 10) * 19:.2f}" y="{ey - 6 - (k // 10) * 5.08:.2f}"/>')
    # supply symbols on sheet 1, so the EMPTY parts' implicit VCC/GND/-15V pins join those nets
    sx, sy = (292.0, 158.0) if W > 500 else (ex + 7, ey - 6 - (len(empty) // 10 + 3) * 5.08)
    sup = [('SUPPLY_IDX_1', 'VCC', 'G$1', 'VCC', -2.54, -5.08),
           ('SUPPLY_IDX_2', 'GND', 'GND', 'GND', 2.54, 5.08),
           ('SUPPLY_IDX_3', '-15V', 'G$1', '-15V', 2.54, 5.08)]
    nets = []
    for e in sup:                         # a supply the merged sheets never used (FPP12A: -15V): copy it from supply2.lbr
        if f'deviceset name="{e[1]}"' not in doc:
            sl = open(os.path.join(os.path.dirname(os.path.abspath(lbr)), 'supply2.lbr')).read()
            sym = re.search(r'<symbol name="%s">.*?</symbol>' % re.escape(e[1]), sl, re.S).group(0)
            dset = re.search(r'<deviceset name="%s".*?</deviceset>' % re.escape(e[1]), sl, re.S).group(0)
            doc = re.sub(r'(<library name="supply2">.*?<symbols>)', lambda m: m.group(1) + '\n' + sym, doc, count=1, flags=re.S)
            doc = re.sub(r'(<library name="supply2">.*?<devicesets>)', lambda m: m.group(1) + '\n' + dset, doc, count=1, flags=re.S)
    for k, (pn, ds, g, pin, d1, d2) in enumerate(sup):
        x, y = sx + k * 7.62, sy
        doc = doc.replace('</parts>', f'<part name="{pn}" library="supply2" deviceset="{ds}" device="" value="{ds}"/>\n</parts>', 1)
        inst.append(f'<instance part="{pn}" gate="{g}" x="{x:.2f}" y="{y:.2f}"/>')
        nets.append(f'<net name="{pin}" class="0">\n<segment>\n<pinref part="{pn}" gate="{g}" pin="{pin}"/>\n'
                    f'<wire x1="{x:.2f}" y1="{y + d1:.2f}" x2="{x:.2f}" y2="{y + d2:.2f}" width="0.1524" layer="91"/>\n'
                    '</segment>\n</net>')
    sheets[0] = sheets[0].replace('<nets>\n', '<nets>\n' + '\n'.join(nets) + '\n', 1)
    inst.append(txt(sx - 3, sy + 12, 'SUPPLIES FOR EMPTY SLOTS', SIZE, True))
    pl = [i for i in inst if i.startswith('<text')]
    ins = [i for i in inst if i.startswith('<instance')]
    sheets[0] = sheets[0].replace('</plain>', '\n'.join(pl) + '\n</plain>', 1).replace('<instances>\n', '<instances>\n' + '\n'.join(ins) + '\n', 1)

    doc = doc.replace('<sheets>', '<sheets>\n' + ''.join(sheets), 1)
    open(out, 'w', encoding='utf-8').write(doc)
    print(f'{len(order)} logic sheets (from {first}), {len(slots)} slots on {nloc} locator sheet(s), {len(empty)} empty slots')


if __name__ == '__main__':
    main()
