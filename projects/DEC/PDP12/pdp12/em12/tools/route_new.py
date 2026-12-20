class Board:
    """Everything already drawn on the sheet, for collision tests."""
    def __init__(self, inst):
        self.wires = []                      # (net, a, b)
        self.pins = {}                       # (x,y) -> net or None
        self.bodies = []                     # (x1,y1,x2,y2)
        for g in inst:
            for x, y, pad, net in g['allpins']:
                self.pins[(x, y)] = net
            if g['body']:
                self.bodies.append(g['body'])

    def ok(self, net, segs, own_pins=()):
        own_pins = set(own_pins)
        for a, b in segs:
            # gate bodies: no segment may pass through the inside of a body
            for (x1, y1, x2, y2) in self.bodies:
                if seg_hits_box(a, b, (x1 + 0.3, y1 + 0.3, x2 - 0.3, y2 - 0.3)):
                    return False
            # pins of anything other than our own endpoints
            for pt, pn in self.pins.items():
                if pt in own_pins and pn == net:
                    continue
                if on_seg(pt, a, b):
                    return False
            for n2, c, d in self.wires:
                if n2 == net:
                    continue
                if overlap(a, b, c, d):
                    return False
                for pt in (a, b):
                    if on_seg(pt, c, d):
                        return False
                for pt in (c, d):
                    if on_seg(pt, a, b):
                        return False
        return True

    def add(self, net, segs):
        for a, b in segs:
            self.wires.append((net, a, b))


def on_seg(p, a, b, eps=1e-6):
    if abs(a[0] - b[0]) < eps and abs(p[0] - a[0]) < eps:
        return min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps
    if abs(a[1] - b[1]) < eps and abs(p[1] - a[1]) < eps:
        return min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps
    return False

def overlap(a1, b1, a2, b2):
    if a1[0] == b1[0] == a2[0] == b2[0]:
        return min(max(a1[1], b1[1]), max(a2[1], b2[1])) > max(min(a1[1], b1[1]), min(a2[1], b2[1]))
    if a1[1] == b1[1] == a2[1] == b2[1]:
        return min(max(a1[0], b1[0]), max(a2[0], b2[0])) > max(min(a1[0], b1[0]), min(a2[0], b2[0]))
    return False

def seg_hits_box(a, b, box):
    x1, y1, x2, y2 = box
    if x2 <= x1 or y2 <= y1:
        return False
    if a[0] == b[0]:
        return x1 < a[0] < x2 and max(a[1], b[1]) > y1 and min(a[1], b[1]) < y2
    if a[1] == b[1]:
        return y1 < a[1] < y2 and max(a[0], b[0]) > x1 and min(a[0], b[0]) < x2
    return False

def path(pts):
    pts = [(round(x, 3), round(y, 3)) for x, y in pts]
    out = []
    for a, b in zip(pts, pts[1:]):
        if a != b:
            out.append((a, b))
    return out


def candidates_drv(p, q):
    """routes from driver p (pointing right) to input q (pointing left), most DEC-like first."""
    px, py, qx, qy = p['x'], p['y'], q['x'], q['y']
    xms = [snap(qx - k * GRID) for k in range(1, 12) if snap(qx - k * GRID) > px + GRID / 2]
    for xm in xms:                                           # simple L / Z
        yield path([(px, py), (xm, py), (xm, qy), (qx, qy)])
    for xa in [snap(px + k * GRID) for k in range(1, 6)]:    # Z the other way
        if xa < qx - GRID / 2:
            yield path([(px, py), (xa, py), (xa, qy), (qx, qy)])
    # go round via a horizontal channel
    xas = [snap(px + k * GRID) for k in range(1, 6)]
    xms2 = [snap(qx - k * GRID) for k in range(1, 10)]
    for dy in range(1, 40):
        for sgn in (1, -1):
            for base in (qy, py):
                yk = snap(base + sgn * dy * GRID)
                for xa in xas:
                    for xm in xms2:
                        yield path([(px, py), (xa, py), (xa, yk), (xm, yk), (xm, qy), (qx, qy)])


def candidates_tie(pins, xs_hint):
    """inputs tied together with no driver on the sheet: a vertical bus left of them."""
    xmin = min(p['x'] for p in pins)
    ys = [p['y'] for p in pins]
    for k in range(2, 14):
        xb = snap(xmin - k * GRID)
        segs = [((p['x'], p['y']), (xb, p['y'])) for p in pins] + [((xb, min(ys)), (xb, max(ys)))]
        yield xb, [s for s in segs if s[0] != s[1]]


def make_segments(sh, nets, inst):
    board = Board(inst)
    out = OrderedDict((n, []) for n in nets)
    problems = []
    plan = []
    # 1. fixed things first: stubs + labels for every use by name
    for net, pins in nets.items():
        named = not net.startswith('$')
        groups = [set(map(tuple, g)) for g in sh['wired'].get(net, [])] if named \
            else [{(p['slot'], p['pad']) for p in pins}]
        ingroup = set().union(*groups) if groups else set()
        for p in pins:
            if (p['slot'], p['pad']) in ingroup:
                continue
            d = -1 if p['dir'] == 'in' else 1
            e = (snap(p['x'] + d * 3 * GRID), p['y'])
            w = [((p['x'], p['y']), e)]
            board.add(net, w)
            out[net].append(dict(pins=[p], wires=w, labels=[(e[0], e[1], 'R180' if d < 0 else 'R0')]))
        for grp in groups:
            tree = [p for p in pins if (p['slot'], p['pad']) in grp]
            if tree:
                plan.append((net, named, tree))
    # 2. wired groups, short ones first
    def span(item):
        t = item[2]
        return (max(p['x'] for p in t) - min(p['x'] for p in t)) + (max(p['y'] for p in t) - min(p['y'] for p in t))
    for net, named, tree in sorted(plan, key=span):
        own = [(p['x'], p['y']) for p in tree]
        drv = [p for p in tree if p['dir'] != 'in']
        wires = []
        lab = None
        if drv:
            root = drv[0]
            done = {}
            for q in tree:
                if q is root:
                    continue
                k = (q['slot'], q['gate'])
                if k in done:
                    xm, y1 = done[k]
                    w = path([(q['x'], q['y']), (xm, q['y']), (xm, y1)])
                    if board.ok(net, w, own):
                        wires += w; board.add(net, w); continue
                for w in candidates_drv(root, q):
                    if board.ok(net, w, own):
                        break
                else:
                    problems.append(f'could not route {net} to {q["slot"]}-{q["pad"]}')
                    continue
                wires += w; board.add(net, w)
                done[k] = (w[-1][0][0], q['y'])
            if named:
                x0, y0 = root['x'], root['y']
                own_x = [a[0] for a, b in wires if a[0] == b[0] and a[0] > x0 and min(a[1], b[1]) <= y0 <= max(a[1], b[1])]
                opts = [path([(x0, y0), (snap(max([x0 + 3 * GRID] + [x + 2 * GRID for x in own_x])), y0)])]
                verts = [(a, b) for a, b in wires if a[0] == b[0]]
                for (a, b) in verts:                              # hang off a trunk, up or down
                    for sgn in (1, -1):
                        top = (a[0], max(a[1], b[1]) if sgn > 0 else min(a[1], b[1]))
                        for h in (3, 4, 5, 6):
                            yk = snap(top[1] + sgn * h * GRID)
                            opts.append(path([top, (top[0], yk), (snap(top[0] + 4 * GRID), yk)]))
                for sgn in (1, -1):                               # rise/drop right after the driver
                    for h in (3, 4, 5, 6, 8):
                        xa = snap(x0 + 2 * GRID)
                        yk = snap(y0 + sgn * h * GRID)
                        opts.append(path([(x0, y0), (xa, y0), (xa, yk), (snap(xa + 4 * GRID), yk)]))
                for w in opts:
                    if board.ok(net, w, own):
                        wires += w; board.add(net, w); lab = (w[-1][1][0], w[-1][1][1], 'R0'); break
                else:
                    problems.append(f'no room for label {net}')
        else:                                                    # tied inputs, signal from elsewhere
            for xb, w in candidates_tie(tree, None):
                if board.ok(net, w, own):
                    break
            else:
                problems.append(f'could not tie {net}')
                continue
            wires += w; board.add(net, w)
            if named:
                ys = sorted(p['y'] for p in tree)
                opts = []
                for y in [tree[0]['y']] + ys:
                    opts.append(path([(xb, y), (snap(xb - 4 * GRID), y)]))
                for h in (2, 3, 4):
                    opts.append(path([(xb, ys[-1]), (xb, snap(ys[-1] + h * GRID)), (snap(xb - 4 * GRID), snap(ys[-1] + h * GRID))]))
                    opts.append(path([(xb, ys[0]), (xb, snap(ys[0] - h * GRID)), (snap(xb - 4 * GRID), snap(ys[0] - h * GRID))]))
                for w in opts:
                    if board.ok(net, w, own):
                        wires += w; board.add(net, w); lab = (w[-1][1][0], w[-1][1][1], 'R180'); break
                else:
                    problems.append(f'no room for label {net}')
        out[net].append(dict(pins=tree, wires=wires, labels=[lab] if lab else []))
    if problems:
        print('ROUTING PROBLEMS:\n  ' + '\n  '.join(problems))
    return out
