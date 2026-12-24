#!/usr/bin/env python3
"""make_n.py - make the FPP12 (non-A) sheet sources for the drawings the FPP12 set shares with the FPP12A set.

usage: python3 -I tools/make_n.py fpp/a/epm/srclist-AE.txt fpp/n/src > fpp/n/srclist-common.txt

The 58 BS pages the two sets share are the same drawings (fpp/FPP12-vs-FPP12A.txt): only the title block differs.
So each FPP12A source for one of them is copied with the drawing renamed FPP12-A-x -> FPP12-0-x, the rev taken from
the FPP12 title block (fpp/PAGES-FPP12.tsv) and the source line pointing at the FPP12 PDF page. The FPP12A pages
add the EPM to these drawings (fpp/FPP12-vs-FPP12A.txt), so: gates in rows K-N and the K05 M906 box are left out
(the FPP12 has rows A-J only), and fpp/n/n-edits.txt puts back what the FPP12 print shows instead. Not copied: the EPM drawings and
the FPP12A MU notes sheet. These sources are generated: fix the FPP12A ones.
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def fitted(slot):                 # the FPP12 backplane has rows A-J only (MU FPP12-0-02); every K/L gate on the
    return slot[0] in 'ABCDEFHJ'  # FPP12A pages is an EPM addition, and so is the K05 M906 box


def load_edits(f):
    """fpp/n/n-edits.txt: [SHEET] sections of  '- regex' (delete matching lines), 's/regex/repl/' (substitute on
    every line), '+ line' (append a line)."""
    ed, cur = {}, None
    for l in open(f).read().split('\n'):
        if l.startswith('#') or not l.strip():
            continue
        m = re.match(r'\[(\S+)\]', l)
        if m:
            cur = ed.setdefault(m.group(1), [])
        elif l.startswith('- '):
            cur.append(('del', re.compile(l[2:])))
        elif l.startswith('+ '):
            cur.append(('add', l[2:]))
        elif l.startswith('s/'):
            a, b = re.match(r's/(.*)/(.*)/$', l).groups()
            cur.append(('sub', (re.compile(a), b)))
        else:
            raise SystemExit(f'n-edits: bad line {l!r}')
    return ed


def drop_slot_boxes(lines):
    """remove BOXes labelled for a slot that is not fitted (e.g. the K05 M906 box) and the TEXTs inside them"""
    boxes = [tuple(map(int, re.findall(r'\d+', l))) for l in lines if l.startswith('BOX')]
    texts = [(l, tuple(map(int, re.match(r'TEXT (\d+),(\d+)', l).groups()))) for l in lines if l.startswith('TEXT')]
    gone = set()
    for b in boxes:
        inside = [l for l, (x, y) in texts if b[0] <= x <= b[2] and b[1] <= y <= b[3]]
        if any(re.match(r'TEXT \S+ "([A-N]\d\d) ', l) and not fitted(re.match(r'TEXT \S+ "(\S+)', l).group(1))
               for l in inside):
            gone.add(b)
            gone.update(inside)
    return [l for l in lines if not ((l.startswith('BOX') and tuple(map(int, re.findall(r'\d+', l))) in gone)
                                     or l in gone)]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pages(f):
    d = {}
    for r in csv.reader(open(f), delimiter='\t'):
        if len(r) > 2 and r[1][:3] in ('BS ', 'IC '):
            k = (re.sub(r'FPP12-[0A]-', '', r[1][3:]).split()[0], r[2])
            d[k] = (int(r[0]), r[3] if len(r) > 3 else '')
    return d


N = pages(os.path.join(ROOT, 'fpp/PAGES-FPP12.tsv'))
A = pages(os.path.join(ROOT, 'fpp/PAGES-FPP12A.tsv'))
A2N = {A[k][0]: N[k] for k in A if k in N}          # FPP12A page -> (FPP12 page, rev)
# MLSW/MMSW: FPP12A sheet 1 (chart) and 2 (buffers) are the FPP12's sheets 1 and 6 of 6; FPP12 sheets 2-5 draw the
# M178s gate by gate (no extra nets; not transcribed).
A2N.update({A[('MLSW', '1/2')][0]: N[('MLSW', '1/6')], A[('MLSW', '2/2')][0]: N[('MLSW', '6/6')],
            A[('MMSW', '1/2')][0]: N[('MMSW', '1/6')], A[('MMSW', '2/2')][0]: N[('MMSW', '6/6')]})

if __name__ == '__main__':
    srclist, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    EDITS = load_edits(os.path.join(ROOT, 'fpp/n/n-edits.txt'))
    for f in os.listdir(outdir):
        if f.endswith('.txt'):
            os.remove(os.path.join(outdir, f))
    for src in open(srclist).read().split():
        if '/epm/' in src or re.search(r'-MU\b', src):
            continue
        t = open(src).read()
        m = re.search(r'PDF page (\d+)', t)
        if not m or int(m.group(1)) not in A2N:
            print(f'no FPP12 page for {src}', file=sys.stderr)
            continue
        npage, rev = A2N[int(m.group(1))]
        out = []
        for l in t.split('\n'):
            w = l.split()
            if w and w[0] in ('PART', 'GATE', 'MARK') and len(w) > 1 and not fitted(w[1]):
                continue
            if l.startswith('SHEET'):
                l = re.sub(r'^SHEET\s+FPP12-A-(\S+)\s+\S+', lambda q: f'SHEET FPP12-0-{q.group(1)} {rev or "-"}', l)
            elif l.startswith('#'):
                l = re.sub(r'FPP12A_schem_Sep73( \(FPP12-A print set, Sep 73\))?', 'FPP12_schem_Sep73', l)
                l = re.sub(r'PDF page \d+', f'PDF page {npage}', l).replace('FPP12-A-', 'FPP12-0-')
                l = re.sub(r', rev [A-Z-]\b', '', l)
            out.append(l)
        out = drop_slot_boxes(out)
        name = re.search(r'^SHEET\s+(\S+)', '\n'.join(out), re.M).group(1)
        for op, a in EDITS.pop(name, []):
            if op == 'del':
                out = [l for l in out if not a.search(l)]
            elif op == 'sub':
                out = [a[0].sub(a[1], l) for l in out]
            else:
                out.append(a)
        head = [f'# FPP12 copy of {src} (made by tools/make_n.py; same drawing on both print sets, edit the FPP12A '
                'source).']
        dst = os.path.join(outdir, os.path.basename(src).replace('FPP12-A-', 'FPP12-0-'))
        open(dst, 'w').write('\n'.join(head + out))
        print(dst)
    for k in EDITS:
        print(f'n-edits: no sheet {k}', file=sys.stderr)
