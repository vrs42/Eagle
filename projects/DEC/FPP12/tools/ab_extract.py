#!/usr/bin/env python3
"""ab_extract.py - make the FPP12A -AB (no EPM) sheet sources from the full -AE sources.

usage: python3 -I tools/ab_extract.py SRCLIST-AE OUTDIR > OUTDIR/../srclist-AB.txt

A slot is fitted on an -AB when it is in rows A-J, or is one of the row K/L slots the module utilization
drawing (FPP12-A-01 sheet 5, PDF p.106) shows without the EPM delta (AB_KL below; rows M and N are all EPM).
Each sheet keeps its layout; gates (and PART lines, MARK markers) in EPM slots are left out. A sheet left with no
gates at all is dropped (the whole-EPM drawings), except the notes-only MU sheet. BOX/TEXT/NOTE/DECNOTE lines stay.

Configuration differences on an -AB, applied as net substitutions per sheet (CONFIG below):
  DBC2 note 2 / MU note: backplane wire L04 R1 - K06 E1, deleted when the EPM is added. Both pins are in EPM slots,
  so on an -AB the wire just joins F07 N1 (DBL BRK REQ ACTIV L, whose driver K06 is not fitted) to
  ARS1 FB TO TBL L (owner's Q32 check, 2026-12-23).
"""
import os
import re
import sys

AB_KL = {'K05', 'K08', 'K10', 'K14', 'K18', 'K20', 'K21', 'K23', 'K26', 'L03', 'L15'}

CONFIG = {   # sheet name: [(net as in the -AE source, net on an -AB, NOTE text)]
    'FPP12-A-DBC2-1B': [('DBL BRK REQ ACTIV L', 'ARS1 FB TO TBL L',
                         '-AB: the backplane wire K06 E1 - L04 R1 (DBC2 note 2; deleted when the EPM is added) '
                         'joins F07 N1 to ARS1 FB TO TBL L; K06 and L04 are not fitted, so F07 N1 is drawn on '
                         'ARS1 FB TO TBL L.')],
}


def fitted(slot):
    return slot[0] in 'ABCDEFHJ' or slot in AB_KL


def extract(src, outdir):
    lines = open(src).read().split('\n')
    sheet = next(re.match(r'SHEET\s+(\S+)', l).group(1) for l in lines if l.startswith('SHEET'))
    out, gates, dropped = [], 0, set()
    for l in lines:
        w = l.split()
        if w and w[0] in ('PART', 'GATE', 'MARK') and len(w) > 1 and not fitted(w[1]):
            dropped.add(w[1])
            continue
        if w and w[0] == 'GATE':
            gates += 1
        out.append(l)
    if gates == 0 and not any(l.startswith('DECNOTES') for l in out):
        return sheet, None, dropped
    # a local net ($name) left with one pin (its other end was on an EPM gate) is an open pin on an -AB: NC
    cnt = {}
    for l in out:
        if l.startswith('GATE'):
            for m in re.findall(r'=(\$\S+)', l):
                cnt[m] = cnt.get(m, 0) + 1
    lone = {k for k, v in cnt.items() if v == 1}
    if lone:
        out = [re.sub(r'=(\$\S+)', lambda m: '=NC' if m.group(1) in lone else m.group(0), l)
               if l.startswith('GATE') else l for l in out]
        out.append('NOTE -AB: pins left open because their other end is on a gate in an EPM slot (drawn NC): '
                   + ' '.join(sorted(lone)))
    for old, new, note in CONFIG.get(sheet, ()):
        out = [l.replace(f'"{old}"', f'"{new}"') if l.startswith('GATE') else l for l in out]
        out.append(f'NOTE {note}')
    head = [f'# -AB extract (made by tools/ab_extract.py from {src}; do not edit, edit the -AE source).']
    if dropped:
        head.append('# Not fitted on an -AB (EPM slots), left out: ' + ' '.join(sorted(dropped)))
    dst = os.path.join(outdir, os.path.basename(src))
    open(dst, 'w').write('\n'.join(head + out))
    return sheet, dst, dropped


if __name__ == '__main__':
    srclist, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        if f.endswith('.txt'):
            os.remove(os.path.join(outdir, f))
    for src in open(srclist).read().split():
        sheet, dst, dropped = extract(src, outdir)
        if dst:
            print(dst)
        else:
            print(f'dropped (all EPM): {sheet}', file=sys.stderr)
