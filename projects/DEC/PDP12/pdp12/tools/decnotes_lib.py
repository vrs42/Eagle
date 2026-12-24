"""Shared by the gen-decnotes scripts: write DECNOTES/DECNOTE (the print's notes) and MARK/MARKAT (its markers)
into bs2eagle sheet sources. Rerunnable: earlier notes and markers blocks are replaced."""


def boxmark(path, t, below=None):
    for l in open(path):
        if l.startswith('BOX'):
            x1, y1, x2, y2 = map(int, l.split()[1].split(',') + l.split()[2].split(','))
            out = [('MARKAT', f'{x1 - 45},{(y1 + y2) // 2}', t)]
            if below:
                out.append(('MARKAT', f'{x1 + 30},{y2 + 70}', below))
            return out
    raise SystemExit(f'no BOX in {path}')


def apply(path, blocks, marks=()):
    keep, inmarks = [], False
    for l in open(path):                  # drop an earlier notes block and markers block (its TEXT lines too)
        if l.startswith('# DEC print markers'):
            inmarks = True
            continue
        if inmarks and l.startswith('TEXT '):
            continue
        inmarks = inmarks and l.startswith(('MARK', 'TEXT '))
        if not l.startswith(('DECNOTES', 'DECNOTE ', '# DEC print notes', 'MARK ', 'MARKAT ')):
            keep.append(l)
    while keep and not keep[-1].strip():
        keep.pop()
    if marks:
        keep.append('\n# DEC print markers\n')
        for m in marks:
            if m[0] == 'BOX':
                for kw, a, t in boxmark(path, m[2], m[3] if len(m) > 3 else None):
                    keep.append(f'{kw} {a} "{t}"\n')
            else:
                keep.append(f'{m[0]} {m[1]} "{m[2]}"\n')
    if blocks:
        keep.append('\n# DEC print notes (verbatim from the print; drawn on layer 97 Info)\n')
    for x, y, lines in blocks:
        keep.append(f'DECNOTES {x},{y}\n')
        keep += [f'DECNOTE "{t}"\n' for t in lines]
    open(path, 'w').write(''.join(keep))


