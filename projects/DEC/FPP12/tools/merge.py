#!/usr/bin/env python3
"""merge.py - merge per-drawing Eagle schematics into one multi-sheet schematic

usage: merge.py <out.sch> <report.txt> <sheet.sch> ...

 * libraries: union of the embedded library subsets (same-named items must be identical)
 * parts: union by name (one module per slot; module types must agree)
 * one Eagle sheet per input drawing, in the order given
 * unnamed nets (N$...) are renamed per sheet so they cannot join across sheets
 * a gate may be placed only once in Eagle: when a gate appears on several sheets, the placement that
   uses the gate's output pin is kept (else the first); other placements are removed and each of their
   pins is checked against the kept placement's net for that pin (a mismatch is reported: two names for one pin)
 * named nets connect across sheets by name, as Eagle does
"""
import sys, copy, re
import xml.etree.ElementTree as ET
from collections import defaultdict, OrderedDict


def canon_xml(e):
    """compare library items without whitespace between elements"""
    e = copy.deepcopy(e)
    for x in e.iter():
        x.tail = None
        x.text = (x.text or '').strip() or None
    return ET.tostring(e)


def main(out, rep, files):
    report = []
    trees = [ET.parse(f) for f in files]
    base = copy.deepcopy(trees[0])
    root = base.getroot()
    sch = root.find('drawing/schematic')

    # ---- libraries
    libs = OrderedDict()                      # name -> {kind: {itemname: elem}}
    lib_attr = {}
    clashes = []
    for f, t in zip(files, trees):
        for lib in t.getroot().iter('library'):
            ln = lib.get('name'); lib_attr[ln] = lib
            L = libs.setdefault(ln, {'packages': OrderedDict(), 'symbols': OrderedDict(), 'devicesets': OrderedDict()})
            for kind, tag in (('packages', 'package'), ('symbols', 'symbol'), ('devicesets', 'deviceset')):
                sec = lib.find(kind)
                if sec is None:
                    continue
                for it in sec.findall(tag):
                    n = it.get('name')
                    if n in L[kind] and canon_xml(L[kind][n]) != canon_xml(it):
                        clashes.append(f'{ln}:{tag} {n} differs in {f}')
                    L[kind].setdefault(n, it)
    libsec = sch.find('libraries')
    for c in list(libsec):
        libsec.remove(c)
    for ln, L in libs.items():
        lib = ET.SubElement(libsec, 'library', dict(lib_attr[ln].attrib))
        d = lib_attr[ln].find('description')
        if d is not None:
            lib.append(copy.deepcopy(d))
        for kind, tag in (('packages', 'package'), ('symbols', 'symbol'), ('devicesets', 'deviceset')):
            sec = ET.SubElement(lib, kind)
            for it in L[kind].values():
                sec.append(copy.deepcopy(it))
    report.append(f'LIBRARY ITEM CLASHES ({len(clashes)})')
    report += ['  ' + c for c in clashes]

    # ---- parts
    parts = OrderedDict()
    pclash = []
    for f, t in zip(files, trees):
        for p in t.getroot().find('drawing/schematic/parts'):
            n = p.get('name')
            key = (p.get('library'), p.get('deviceset'), p.get('device'))
            if n in parts and parts[n][0] != key:
                pclash.append(f'{n}: {parts[n][0][1]} on {parts[n][1]} vs {key[1]} on {f}')
            parts.setdefault(n, (key, f, p))
    psec = sch.find('parts')
    for c in list(psec):
        psec.remove(c)
    for n, (_, _, p) in parts.items():
        psec.append(copy.deepcopy(p))
    report.append(f'\nPART TYPE CLASHES ({len(pclash)})')
    report += ['  ' + c for c in pclash]

    # output pins per (deviceset, gate) from the merged library
    outdir = {}
    for ln, L in libs.items():
        syms = L['symbols']
        for dn, ds in L['devicesets'].items():
            for g in ds.iter('gate'):
                sym = syms.get(g.get('symbol'))
                if sym is None:
                    continue
                outdir[(dn, g.get('name'))] = {pn.get('name') for pn in sym.iter('pin')
                                               if (pn.get('direction') or 'io') in ('out', 'oc', 'hiz')}

    # ---- instances: choose the placement to keep for each (part, gate)
    sheets = []                                # (file, sheet elem copy)
    for f, t in zip(files, trees):
        for sh in t.getroot().find('drawing/schematic/sheets'):
            sheets.append((f, copy.deepcopy(sh)))
    placed = defaultdict(list)                 # (part, gate) -> [sheet index]
    pins_used = defaultdict(set)               # (sheet index, part, gate) -> pins with a pinref
    pin_net = {}                               # (sheet index, part, gate, pin) -> net name
    for i, (f, sh) in enumerate(sheets):
        for inst in sh.find('instances'):
            placed[(inst.get('part'), inst.get('gate'))].append(i)
        for net in sh.find('nets'):
            nm = net.get('name')
            if nm.startswith('N$'):
                nm = f'N${i + 1}_{nm[2:]}'
                net.set('name', nm)
            for pr in net.iter('pinref'):
                k = (i, pr.get('part'), pr.get('gate'))
                pins_used[k].add(pr.get('pin'))
                pin_net[(i, pr.get('part'), pr.get('gate'), pr.get('pin'))] = nm
    dropped = []
    keep = {}
    for (part, gate), idx in placed.items():
        if len(idx) == 1:
            keep[(part, gate)] = idx[0]
            continue
        ds = parts[part][0][1]
        outs = outdir.get((ds, gate), set())
        drivers = [i for i in idx if pins_used[(i, part, gate)] & outs]
        k = drivers[0] if drivers else idx[0]
        keep[(part, gate)] = k
        if len(drivers) > 1:
            report.append(f'  !! {part} {gate}: output used on {", ".join(sheets[i][0] for i in drivers)}')
        for i in idx:
            if i != k:
                dropped.append((part, gate, i, k))

    conflicts = []
    for part, gate, i, k in dropped:
        sh = sheets[i][1]
        for inst in list(sh.find('instances')):
            if inst.get('part') == part and inst.get('gate') == gate:
                sh.find('instances').remove(inst)
        for pin in sorted(pins_used[(i, part, gate)]):
            a = pin_net.get((i, part, gate, pin))
            b = pin_net.get((k, part, gate, pin))
            status = 'same net' if a == b else ('NOT CONNECTED on the kept sheet' if b is None else 'DIFFERENT NET')
            if a != b:
                conflicts.append(f'{part} {gate}.{pin}: {sheets[i][0]} has {a!r}, kept placement on {sheets[k][0]} has {b!r} ({status})')
        # remove pinrefs to the dropped placement; the stub wire and label stay and join by name
        for net in sh.find('nets'):
            for seg in net.findall('segment'):
                for pr in seg.findall('pinref'):
                    if pr.get('part') == part and pr.get('gate') == gate:
                        seg.remove(pr)
    report.append(f'\nGATES PLACED ON MORE THAN ONE SHEET ({len(dropped)}) - extra placements removed')
    for part, gate, i, k in dropped:
        report.append(f'  {part} {gate}: kept on {sheets[k][0]}, removed from {sheets[i][0]}')
    report.append(f'\nPINS WITH TWO DIFFERENT NETS AFTER MERGING ({len(conflicts)})')
    report += ['  ' + c for c in conflicts]

    # ---- one pin, one net across the whole merged design (named nets join by name)
    sh_sec = sch.find('sheets')
    for c in list(sh_sec):
        sh_sec.remove(c)
    for f, sh in sheets:
        sh_sec.append(sh)
    netpins = defaultdict(set)
    for i, (f, sh) in enumerate(sheets):
        for net in sh.find('nets'):
            for pr in net.iter('pinref'):
                netpins[net.get('name')].add((pr.get('part'), pr.get('gate'), pr.get('pin')))
    pinnets = defaultdict(set)
    for n, ps in netpins.items():
        for p in ps:
            pinnets[p].add(n)
    multi = {p: n for p, n in pinnets.items() if len(n) > 1}
    report.append(f'\nPINS ON MORE THAN ONE NET IN THE MERGED FILE ({len(multi)})')
    for p, n in sorted(multi.items()):
        report.append(f'  {p[0]} {p[1]}.{p[2]}: ' + ', '.join(sorted(n)))

    report.insert(0, f'# merge of {len(files)} sheets: {len(parts)} parts, '
                     f'{sum(len(sh.find("instances")) for _, sh in sheets)} gate placements, '
                     f'{len({n for n in netpins if not n.startswith("N$")})} named nets\n')
    base.write(out, encoding='utf-8', xml_declaration=True)
    # ElementTree drops the DOCTYPE: put it back
    txt = open(out, encoding='utf-8').read()
    txt = txt.replace("<?xml version='1.0' encoding='utf-8'?>", '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">', 1)
    open(out, 'w', encoding='utf-8').write(txt)
    open(rep, 'w').write('\n'.join(report) + '\n')
    print('\n'.join(report[:1]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
