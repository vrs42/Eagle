#!/usr/bin/env python3
"""nudge.py - clear label overlaps on one sheet by nudging the gates involved (greedy search).

usage: nudge.py <sheet.txt> <library.lbr> [--write] [--max N]

For every label problem bs2eagle reports (label overlaps a label / gate body / symbol line / wire, or no room),
the gates involved (the label's own gate, the gate owning the other label, the slot whose line is crossed) are tried
at small offsets (1-4 grid steps in x and y, and diagonals); a move is kept only if it lowers the sheet's problem
count without adding any build error. Repeats until nothing improves. --write rewrites the @x,y of moved GATE lines
in the sheet source (a .bak copy is kept); without it only the proposed moves are printed.
"""
import sys, os, io, re, contextlib, importlib.util, tempfile, shutil

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('bs2eagle', os.path.join(here, 'bs2eagle.py'))
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)


def evaluate(text, lib):
    fd, tmp = tempfile.mkstemp(suffix='.txt'); os.write(fd, text.encode()); os.close(fd)
    try:
        sh = B.parse(tmp)
        inst, nets, problems, warnings = B.build(sh, lib)
        B.check_nets(sh, nets, problems, warnings)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            B.make_segments(sh, nets, inst)
    finally:
        os.unlink(tmp)
    routing = [l.strip() for l in buf.getvalue().splitlines()[1:] if l.strip()]
    return problems + layout_faults(inst), routing, sh, inst


def layout_faults(inst):
    """gate bodies or pin points that collide with another gate's body, or bodies past the frame border"""
    W, H, m = 17 * B.MM * B.SCALE[0], 11 * B.MM * B.SCALE[0], 0.25 * B.MM
    out = []
    boxes = [(g['line'], b) for g in inst for b in g['bodies']]
    for i, (la, a) in enumerate(boxes):
        if a[0] < m or a[1] < m or a[2] > W - m or a[3] > H - m:
            out.append(f'body of line {la} past the frame')
        for lb, b in boxes[i + 1:]:
            if la != lb and not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]):
                out.append(f'bodies of lines {la} and {lb} overlap')
    for g in inst:
        for x, y, pad, net in g['allpins']:
            for lb, b in boxes:
                if lb != g['line'] and b[0] < x < b[2] and b[1] < y < b[3]:
                    out.append(f'pin {g["slot"]}-{pad} inside body of line {lb}')
    return out


def culprits(prob, inst):
    """line numbers of the GATE lines involved in one routing problem, most likely first: the label's own gate,
    the slot whose line it crosses, then gates near it that carry the other label's net"""
    own, near = [], []
    at = None
    m = re.search(r"at (\S+)-(\S+) overlaps", prob)
    if m:
        for g in inst:
            if g['slot'] == m.group(1) and m.group(2) in g['pins']:
                own.append(g['line'])
                at = next(((x, y) for x, y, pad, net in g['allpins'] if pad == m.group(2)), None)
    m = re.search(r"a line of (\S+)", prob)
    if m:
        own += [g['line'] for g in inst if g['slot'] == m.group(1)]
    m = re.search(r"overlaps label '([^']*)'", prob) or re.search(r"room for label (.*)$", prob)
    if m:
        for g in inst:
            pts = [(x, y) for x, y, pad, net in g['allpins'] if net == m.group(1)]
            if pts and (at is None or min(abs(x - at[0]) + abs(y - at[1]) for x, y in pts) < 30):
                near.append(g['line'])
    out = []
    for ln in own + near:
        if ln not in out:
            out.append(ln)
    return out


def moved(text, lineno, dx, dy):
    L = text.split('\n')
    s = L[lineno - 1]
    m = re.search(r'@(-?\d+),(-?\d+)', s)
    L[lineno - 1] = s[:m.start()] + f'@{int(m.group(1)) + dx},{int(m.group(2)) + dy}' + s[m.end():]
    return '\n'.join(L)


def main():
    path, lbr = sys.argv[1], sys.argv[2]
    write = '--write' in sys.argv
    maxit = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 40
    lib = B.Lib(lbr)
    sp = os.path.join(os.path.dirname(os.path.abspath(lbr)), 'supply2.lbr')
    lib.supply = B.Lib(sp) if os.path.exists(sp) else None
    text = open(path).read()
    base_err, routing, sh, inst = evaluate(text, lib)
    step = round(B.GRID / B.MM / B.SCALE[0] * B.PX_PER_IN)          # one 0.1" grid step, in page px
    print(f'{os.path.basename(path)}: {len(routing)} label problems, grid step {step} px')
    rad = lambda d: max(abs(d[0]), abs(d[1])) // step
    deltas = sorted({(dx * step, dy * step) for dx in range(-4, 5) for dy in range(-4, 5) if (dx, dy) != (0, 0)},
                    key=lambda d: abs(d[0]) + abs(d[1]))
    rings = [[d for d in deltas if rad(d) <= 2], [d for d in deltas if rad(d) > 2]]
    moves = []
    for it in range(maxit):
        if not routing:
            break
        best = None
        tried = set()
        for ring in rings:                         # first improving move: small offsets on every culprit first
            for prob in routing:
                for ln in culprits(prob, inst):
                    if (ln, id(ring)) in tried:
                        continue
                    tried.add((ln, id(ring)))
                    for dx, dy in ring:
                        t2 = moved(text, ln, dx, dy)
                        try:
                            e2, r2, _, _ = evaluate(t2, lib)
                        except Exception:
                            continue
                        if len(e2) <= len(base_err) and len(r2) < len(routing):
                            best = (len(r2), ln, dx, dy, t2); break
                    if best:
                        break
                if best:
                    break
            if best:
                break
        if best is None:
            break
        _, ln, dx, dy, text = best
        base_err, routing, sh, inst = evaluate(text, lib)
        moves.append((ln, dx, dy))
        print(f'  line {ln}: move {dx:+d},{dy:+d} px -> {len(routing)} left')
    for r in routing:
        print('  left:', r)
    if write and moves:
        shutil.copy(path, path + '.bak')
        open(path, 'w').write(text)
        print(f'  wrote {path} ({len(moves)} moves; backup .bak)')


if __name__ == '__main__':
    main()
