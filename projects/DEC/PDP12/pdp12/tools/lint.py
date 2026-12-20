#!/usr/bin/env python3
"""lint.py - flag transcription patterns that have turned out to be misreads

usage: lint.py <dec-m.lbr> <sheet.txt>... > report

  NC-INPUT    an input contact written NC. Ranked:
                A  another input of the same gate is a $local net (tied-pair/bracket signature:
                   a bracket read as one pin shifts the labels down and leaves the last input NC)
                B  the NC contact is the last input of the gate in pin order
                C  any other NC input
  SUPPLY-NAME a net named like a supply tie (+5V ..., ... +5V) that is not VCC
  An NC input that a NOTE explains is still listed at its rank, tagged (noted): the bracket
  misreads all had NOTEs explaining them away. Items approved in Eagle (merge/approvals.tsv,
  code 202) are tagged (approved).
"""
import sys, re
import xml.etree.ElementTree as ET

def lib_dirs(path):
    r = ET.parse(path).getroot().find('drawing/library')
    sym = {s.get('name'): {p.get('name'): p.get('direction') or 'io' for p in s.iter('pin')} for s in r.find('symbols')}
    out = {}
    for d in r.find('devicesets'):
        gs = {g.get('name'): g.get('symbol') for g in d.iter('gate')}
        dev = next(d.iter('device'), None)
        if dev is None:
            continue
        m = {}
        for c in dev.iter('connect'):
            m[(c.get('gate'), c.get('pad'))] = sym[gs[c.get('gate')]].get(c.get('pin'), 'io')
            PINNAME[(d.get('name'), c.get('pad'))] = c.get('pin')
        out[d.get('name')] = m
    return out

PINNAME = {}
TOK = re.compile(r'(\w+)=("[^"]*"|\S+)')

def main(lbr, files):
    dirs = lib_dirs(lbr)
    appr = set()
    try:
        for l in open('merge/approvals.tsv'):
            v = l.rstrip('\n').split('\t')
            if len(v) > 5 and v[1] == '202':
                appr.add((v[2], v[3], v[0].split(',')[5]))
    except OSError:
        pass
    rows = []
    for f in files:
        parts, notes, gates = {}, [], []
        for l in open(f):
            if l.startswith('PART '):
                _, slot, mod = l.split()[:3]
                parts[slot] = mod
            elif l.startswith('NOTE '):
                notes.append(l)
            elif l.startswith('GATE '):
                w = l.split()
                gates.append((w[1], w[2], l))
        sheet = f.rsplit('/', 1)[-1][:-4]
        for slot, gate, l in gates:
            mod = parts.get(slot)
            d = dirs.get(mod, {})
            pins = [(k, v.strip('"')) for k, v in TOK.findall(l.split('@', 1)[1])]
            def pdir(pad):
                for (g, p), dd in d.items():
                    if p == pad:
                        return dd
                return '?'
            ins = [(k, v) for k, v in pins if pdir(k) == 'in']
            for i, (k, v) in enumerate(ins):
                if v != 'NC':
                    continue
                noted = any(slot in n and (k in n or 'NC' in n or 'no connection' in n or 'unconnected' in n or 'no signal' in n) for n in notes)
                if any(vv.startswith('$') for kk, vv in ins if kk != k):
                    rank = 'A'
                elif i == len(ins) - 1:
                    rank = 'B'
                else:
                    rank = 'C'
                tags = (' (noted)' if noted else '') + (' (approved)' if any(a[0] == sheet and a[1].startswith(slot) and a[2] in (k, PINNAME.get((mod, k))) for a in appr) else '')
                rows.append(('NC-INPUT ' + rank, sheet, f'{slot} {gate} {k}{tags}', mod, l.split('@', 1)[1].strip()[:110]))
            for k, v in pins:
                if re.search(r'(^|\s)\+5V(\s|$)', v) and v != 'VCC':
                    rows.append(('SUPPLY-NAME', sheet, f'{slot} {gate} {k}', mod, v))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    cur = None
    for r in rows:
        if r[0] != cur:
            cur = r[0]
            print(f'\n== {cur} ({sum(1 for x in rows if x[0] == cur)})')
        print(f'  {r[1]:16} {r[2]:30} {r[3]:6} {r[4]}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
