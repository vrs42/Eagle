#!/usr/bin/env python3
"""Dump the edge-connector contacts of a module schematic and what each connects to inside.
usage: edgedump.py module.sch"""
import sys
import xml.etree.ElementTree as ET

r = ET.parse(sys.argv[1]).getroot()
parts = {p.get('name'): (p.get('deviceset'), p.get('value')) for p in r.iter('part')}
conn = [k for k, (d, v) in parts.items() if d in ('SINGLE', 'DOUBLE', 'QUAD') or (d or '').startswith('EDGE')]
print('ICs:', {k: v for k, (d, v) in parts.items() if v and not k.startswith(('C', 'R', 'V'))}, 'edge:', conn)
rows = []
for n in r.iter('net'):
    refs = [(p.get('part'), p.get('gate'), p.get('pin')) for p in n.iter('pinref')]
    ed = [g for part, g, pin in refs if part in conn]
    if ed:
        oth = [f'{part}.{pin}' for part, g, pin in refs if part not in conn and not part.startswith(('C', 'R'))]
        rows.append((sorted(ed), n.get('name'), oth))
for e, nm, o in sorted(rows):
    print(f"  {','.join(e):14s} {nm:12s} {' '.join(o)}")
