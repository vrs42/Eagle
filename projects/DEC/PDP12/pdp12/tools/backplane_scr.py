#!/usr/bin/env python3
"""Write an Eagle script that places every module of the merged master on the PDP-12 backplane, as seen from the
module side (Eagle's top view).

Two frames, one above the other: the A-F frame (the EM12 logic frame, columns A B C D E F, Vol III p.96-99) on top
and the H-R frame (EP12, columns H J K L M N P R; H-N on older machines) below it, where there are no power supplies;
the frames are joined by cable modules. Each frame is left aligned. In a frame the row letters are columns, left to right; A and B of a pair are 2.75" apart (also the spacing
the double-height modules need), and pairs abut (the next pair starts one H807 body length, 2.625", after the B column).
Slots 01..40 run top to bottom at 0.5" pitch. Modules lie horizontally with the component side (1) up: the H807
package is rotated R90, so contacts run A..V from left to right; a quad (any -2 package; slot named CD37, or by one
row such as H17 = H/J17) sits with its A section in the left column of its pair (the H807-2 origin is 31.75 mm to
the right of the H807 origin of that column). Parts without a package are skipped; odd names (the TU55 connector) are parked in the empty area right of the A-F frame.
The default 160 x 100 mm board outline Eagle draws is deleted at the end.
usage: backplane_scr.py master.sch out.scr [frames]   (frames default ABCDEF,HJKLMNPR; the older machine is ABCDEF,HJKLMN)
"""
import re
import sys
import xml.etree.ElementTree as ET

FRAMES = ['ABCDEF', 'HJKLMNPR']      # top frame (EM12 logic frame, Vol III p.96), bottom frame (EP12)
COLP = 2.75          # inches from the A column to the B column of a pair
PAIRP = 2.75 + 66.675 / 25.4   # inches from one pair to the next (H807 body is 66.675 mm)
SLOTP = 0.5          # inches between slots
NSLOT = 40
FRAMEGAP = 2.0       # inches between the bottom of the A-F frame and the top of the H-R frame (measured, user)
QOFF = 31.75 / 25.4  # H807-2 origin to the right of the left column's H807 origin
ROT = 'R90'          # H807 contact A (package +y) to the left, side 1 (package +x) up


def place(letter):
    """frame index, column x of a row letter"""
    for f, cols in enumerate(FRAMES):
        if letter in cols:
            i = cols.index(letter)
            return f, i, (i // 2) * PAIRP + (i % 2) * COLP
    return None


def sloty(frame, slot):
    return -frame * (NSLOT * SLOTP + FRAMEGAP) - (slot - 1) * SLOTP


def main():
    src, out = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3:
        FRAMES[:] = sys.argv[3].split(',')
    r = ET.parse(src).getroot()
    pk = {}
    for lib in r.iter('library'):
        for ds in lib.iter('deviceset'):
            for dv in ds.iter('device'):
                pk[(lib.get('name'), ds.get('name'), dv.get('name'))] = dv.get('package')
    lines = ['GRID INCH 0.05;', 'SET CONFIRM YES;']
    odd, n = [], 0
    for p in r.iter('part'):
        if not pk.get((p.get('library'), p.get('deviceset'), p.get('device'))):
            continue
        name = p.get('name')
        m = re.fullmatch(r'([A-HJ-NPR-V])([A-HJ-NPR-V]?)(\d{2})', name)
        if not m or not place(m.group(1)):
            odd.append(name)
            continue
        frame, i, x = place(m.group(1))
        slot = int(m.group(3))
        pkg = pk[(p.get('library'), p.get('deviceset'), p.get('device'))]
        quad = pkg.endswith('-2') or bool(m.group(2))   # a quad spans its column pair, whatever its name
        if quad:
            x = (i // 2) * PAIRP + QOFF
        lines.append(f"ROTATE ={ROT} '{name}';")   # quoted: R16 etc. would otherwise read as an angle
        lines.append(f"MOVE '{name}' ({x:.4f} {sloty(frame, slot):.4f});")
        n += 1
    right = 3 * PAIRP + 1.75         # in the void right of the A-F frame (power supplies there), within the H-R width
    for i, name in enumerate(odd):                     # odd names parked to the right of the backplane
        lines.append(f"ROTATE ={ROT} '{name}';")
        lines.append(f"MOVE '{name}' ({right + (i % 2) * 2.75:.4f} {-2.0 - (i // 2) * 1.0:.4f});")
    lines.append('LAYER tDocu;')
    # column letters and frame titles on the outside edges only (above the top frame, below the bottom frame),
    # so nothing sits in the gap between the frames where the ratsnest runs
    for f, cols in enumerate(FRAMES):
        yl = sloty(f, 1) + 1.2 if f == 0 else sloty(f, NSLOT) - 1.6
        yt = yl + 0.6 if f == 0 else yl - 0.6
        for c in cols:
            lines.append(f"TEXT '{c}' R0 ({place(c)[2] - 0.1:.4f} {yl:.4f});")
        for s in (1, 10, 20, 30, 40):
            lines.append(f"TEXT '{s:02d}' R0 (-2.6 {sloty(f, s) - 0.05:.4f});")
        lines.append(f"TEXT '{('FRAME A-F (EM12)', 'FRAME H-R (EP12)')[f]}' R0 (-2.6 {yt:.4f});")
    # Eagle's "board from schematic" draws a default 160 x 100 mm outline on layer 20 (Dimension) with its lower-left
    # corner at 0,0. Delete its four wires by their midpoints, with only layer 20 visible so nothing else can be picked.
    lines += ['GRID MM;', 'DISPLAY NONE 20;', 'DELETE (80 0) (160 50) (80 100) (0 50);', 'DISPLAY LAST;', 'GRID LAST;']
    lines.append('WINDOW FIT;')
    open(out, 'w').write('\n'.join(lines) + '\n')
    print(f'{n} modules placed, {len(odd)} parked: {" ".join(odd)}')


if __name__ == '__main__':
    main()
