#!/usr/bin/env python3
"""slotdiff.py - compare the older machine's slot table (old/slots-raw.txt) with the current master's modules.
usage: slotdiff.py old/slots-raw.txt merge/PDP12-master.sch > old/slot-diff.txt"""
import re, sys, collections
import xml.etree.ElementTree as ET

ROWS = 'ABCDEFHJKLMN'
old = {}
for l in open(sys.argv[1]):
    if l.startswith('#') or not l.strip():
        continue
    t = l.split()
    for i, m in enumerate(t[1:], 1):
        old[(t[0], i)] = None if m == '-' else m
r = ET.parse(sys.argv[2]).getroot()
new, sheets = {}, collections.defaultdict(set)
for p in r.iter('part'):
    m = re.fullmatch(r'([A-HJ-NPR-V])([A-HJ-NPR-V]?)(\d{2})', p.get('name'))
    if not m:
        continue
    ds = p.get('deviceset')
    if ds.endswith('X') and re.match(r'[MGWA]\d', ds):
        ds = ds[:-1]
    if ds != 'EMPTY':                     # empty-slot placeholders from the locator
        new[(m.group(1), int(m.group(3)))] = ds
for s in r.iter('sheet'):
    t = s.find('description')
    for inst in s.iter('instance'):
        m = re.fullmatch(r'([A-HJ-NPR-V])([A-HJ-NPR-V]?)(\d{2})', inst.get('part'))
        if m and t is not None:
            sheets[(m.group(1), int(m.group(3)))].add((t.text or '').split()[0] if t.text else '')
cat = collections.defaultdict(list)
for row in ROWS:
    for s in range(1, 41):
        o, n = old.get((row, s)), new.get((row, s))
        k = f'{row}{s:02d}'
        if o is None and n is None:
            continue
        if o is None:
            cat['only new'].append(f'{k} {n}')
        elif n is None:
            cat['only old'].append(f'{k} {o}')
        elif o.rstrip('?') == n:
            cat['same' + (' (old cell uncertain)' if o.endswith('?') else '')].append(f'{k} {n}')
        else:
            cat['different'].append(f'{k} old {o} new {n}')
extra = sorted(k for k in new if k[0] in 'PR')
print('Older (Mar69) vs current (Jun72) slot table, rows A-F and H-N.')
for c in ('same', 'same (old cell uncertain)', 'different', 'only old', 'only new'):
    print(f'\n## {c}: {len(cat[c])}')
    for x in cat[c]:
        print('  ' + x)
print(f'\n## current rows P/R (no older equivalent): {len(extra)} modules')
