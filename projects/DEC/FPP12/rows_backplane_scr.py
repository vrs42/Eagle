#!/usr/bin/env python3
"""Write an Eagle script that places every module of a merged master on a backplane built from H911-style panels
with the modules on edge in horizontal rows (PDP-8/I, FPP12A style), as seen from the module side (Eagle's top view).

Layout (FPP12A wired assembly D-AD-7008732, PDF pp. 112-113, which is drawn from the wiring side):
  - panels of four rows, stacked top to bottom: A-D, E-J, K-N (override with the third argument);
  - in a panel the rows run top to bottom; rows pair up (A/B, C/D, ...) and a quad spans a pair, A section in the
    upper row; A to B of a pair is 2.75" (the double-height module spacing), and each pair is centred in its own 3U
    (5.25") of rack height, so pairs are 5.25" apart and the panels follow one another with no extra gap;
  - slots 01..32 at 0.5" pitch; the print (wiring side) has slot 01 on the left, so from the module side slot 01 is on
    the right; contacts run A..V top to bottom (A2/C2 at the top of each row on the print).
This is backplane_scr.py's PDP-12 geometry turned a quarter turn: there the H807 is R90 with contact A to the left;
here it is R0 with contact A up, and a quad's H807-2 origin is 31.75 mm below its upper row's H807 origin.
Pass "wiring" as the fourth argument for the wiring-side view instead (slot 01 on the left, parts mirrored).
usage: rows_backplane_scr.py master.sch out.scr [panels] [module|wiring]   (panels default ABCD,EFHJ,KLMN)
"""
import re
import sys
import xml.etree.ElementTree as ET

PANELS = ['ABCD', 'EFHJ', 'KLMN']
ROWP = 2.75                     # inches from the upper to the lower row of a pair
RACKU3 = 3 * 1.75               # each pair of rows is centred in 3U of rack height (owner, 2026-12-22)
BODYTOP, BODYBOT = 34.925 / 25.4, 31.75 / 25.4      # H807 body above / below its origin
PAIRMID = (BODYBOT + ROWP - BODYTOP) / 2            # upper-row origin above the centre of the pair's bodies
SLOTP = 0.5
NSLOT = 32
QOFF = 31.75 / 25.4             # H807-2 origin below the upper row's H807 origin


def rowy(letter):
    """panel, index in panel, y of the H807 origin for a row letter: each pair of rows is centred in its own 3U
    (5.25") of rack height, pairs one after another from the top of the first panel"""
    g = 0
    for p, rows in enumerate(PANELS):
        if letter in rows:
            i = rows.index(letter)
            g += i // 2
            centre = -(g + 0.5) * RACKU3
            return p, i, centre + PAIRMID - (i % 2) * ROWP
        g += len(rows) // 2
    return None


def main():
    src, out = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3]:
        PANELS[:] = sys.argv[3].split(',')
    wiring = len(sys.argv) > 4 and sys.argv[4] == 'wiring'
    rot = 'MR0' if wiring else 'R0'

    def slotx(slot):
        return (slot - 1) * SLOTP if wiring else (NSLOT - slot) * SLOTP

    r = ET.parse(src).getroot()
    pk = {}
    for lib in r.iter('library'):
        for ds in lib.iter('deviceset'):
            for dv in ds.iter('device'):
                pk[(lib.get('name'), ds.get('name'), dv.get('name'))] = dv.get('package')
    lines = ['GRID INCH 0.05;', 'SET CONFIRM YES;']
    odd, n = [], 0
    for p in r.iter('part'):
        pkg = pk.get((p.get('library'), p.get('deviceset'), p.get('device')))
        if not pkg:
            continue
        name = p.get('name')
        m = re.fullmatch(r'([A-HJ-NPR-V])([A-HJ-NPR-V]?)(\d{2})', name)
        if not m or not rowy(m.group(1)) or not 1 <= int(m.group(3)) <= NSLOT:
            odd.append(name)
            continue
        panel, i, y = rowy(m.group(1))
        if pkg.endswith('-2') or m.group(2):          # a quad sits with its A section in the upper row of the pair
            y = rowy(PANELS[panel][i - i % 2])[2] - QOFF
        x = slotx(int(m.group(3)))
        lines.append(f"ROTATE ={rot} '{name}';")      # quoted: R16 etc. would otherwise read as an angle
        lines.append(f"MOVE '{name}' ({x:.4f} {y:.4f});")
        n += 1
    for k, name in enumerate(odd):                    # anything else parked right of the panels
        lines.append(f"ROTATE ={rot} '{name}';")
        lines.append(f"MOVE '{name}' ({NSLOT * SLOTP + 2 + (k % 4) * 0.5:.4f} {-(k // 4) * 3.0:.4f});")
    lines.append('LAYER tDocu;')
    # row letters on both ends of each row; slot numbers above each panel (outside the ratsnest between rows)
    left, right = -1.0, NSLOT * SLOTP + 0.4
    for p, rows in enumerate(PANELS):
        for c in rows:
            y = rowy(c)[2] - 0.6
            lines.append(f"TEXT '{c}' R0 ({left:.4f} {y:.4f});")
            lines.append(f"TEXT '{c}' R0 ({right:.4f} {y:.4f});")
        yt = rowy(rows[0])[2] + BODYTOP + 0.05     # just above the top row's module bodies
        for s in (1, 8, 16, 24, 32):
            lines.append(f"TEXT '{s:02d}' R0 ({slotx(s) - 0.1:.4f} {yt:.4f});")
    side = 'WIRING SIDE' if wiring else 'MODULE SIDE'
    lines.append(f"TEXT 'VIEWED FROM {side}' R0 ({left:.4f} {rowy(PANELS[0][0])[2] + 2.0:.4f});")
    # delete the default 160 x 100 mm outline Eagle draws on layer 20 (Dimension), by its wires' midpoints
    lines += ['GRID MM;', 'DISPLAY NONE 20;', 'DELETE (80 0) (160 50) (80 100) (0 50);', 'DISPLAY LAST;', 'GRID LAST;']
    lines.append('WINDOW FIT;')
    open(out, 'w').write('\n'.join(lines) + '\n')
    print(f'{n} modules placed, {len(odd)} parked: {" ".join(odd)}')


if __name__ == '__main__':
    main()
