"""Builds the house, garage, tree house and yard from blender/plan.py. Run: pwsh tools/blender.ps1 build_house
Object names tell the game what they are: M_ solid mesh, B_ solid box, N_ no collision, X_ invisible wall, R_ invisible ramp, Door_<name>, Mark_, Room_, L_, Path_."""
import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell import *
import materials
import furniture as F
from trees import bare

ROOT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rnd = random.Random(24)
W2 = HALL


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ================================================================ walls and floors
HOLE_CHUTE = rect(6.58, 7.08, 7.30, 7.80)
HOLE_BASE = rect(1.86, 2.856, 7.56, 10.65)
HOLE_BACK = rect(1.86, 2.856, S3['hole'], S3['top'])
HOLE_WELL = [(-W2, WELL[2]), (WELL[1], WELL[2]), (WELL[1], 6.57), (W2, 6.57), (W2, 8.60), (-W2, 8.60)]
HOLE_ATTIC = rect(S5['hole'], S5['top'], S5['y0'], S5['y1'])


def repaper():
    """The hall's paper runs around the corners without a jump: left wall, back wall, right wall. Heights count from the floor of the hall."""
    import kit
    o = kit.O
    if 'wp_hall' not in o.mats:
        return
    want, k = o.mats.index('wp_hall'), tl('wp_hall')
    for i, f in enumerate(o.f):
        if o.m[i] != want:
            continue
        p = [Vector(o.v[j]) for j in f]
        n = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
        if abs(n.z) > .7:
            continue
        u = (lambda q: q.y) if n.x > .7 else (lambda q: 2 * 8.60 + 2 * W2 - q.y) if n.x < -.7 else (lambda q: 8.60 + W2 + q.x) if n.y < 0 else (lambda q: -q.x)
        o.uv[i] = [(u(q) * k, q.z * k) for q in p]


def structure():
    with Obj('Walls', col='M', sharp=20):
        outside(OUTB, EXTB, B, BC - B + .02, 99, None)
        outside(OUT0, EXT0, G, F1, C0, lambda i: 2.45 if i in (8, 9) else None)
        outside(OUT1, EXT1, F1, 6.04 - F1, C1 - F1)
        inside(IN0, G, C0)
        inside(IN1, F1, C1 - F1)
        back_wall()
        b2(1.657, 1.737, 8.8, 10.07, 2.45, F1, 'brick')
        for x in (S3['x1'],):                         # side of the closed back stairs, with the basement door
            repaper()
            wall((x + .08, 7.65), (x + .08, 11.54), 0, C0, [door(11.13 - 7.65, .74, 2.0, 'basement') | dict(d=11.13 - 7.65 - .37)], 'breakfast', 'boards', .08)
    with Obj('Slabs', col='M', sharp=20):
        flat(offset(OUT0, .1), BC, -.02, 'plaster', holes=[HOLE_CHUTE, HOLE_BASE])
        flat(offset(OUT1, .1), C0, F1 - .02, 'plaster', holes=[HOLE_WELL, HOLE_BACK, HOLE_CHUTE])
        flat([(4.0, 8.7), (6.5, 8.7), (6.5, 7.95), (10.3, 7.95), (10.3, 15.45), (5.2, 15.45), (5.2, 11.64), (4.0, 11.64)], C0, C0 + .15, 'plaster')
        flat(rect(-1.85, 1.75, 8.7, 9.97), LOW, LOW + .08, 'plaster')
        flat(offset(OUT1, .1), C1, A - .02, 'plaster', holes=[HOLE_ATTIC])
        flat(offset(OUTB, .1), B - .2, B, 'concrete')
        T = -.02
        for r, m, h in ((rect(-10.3, -6.489, .9, 7.95), 'floor', []), (rect(-6.489, -1.797, .1, 8.7), 'floor', []), (rect(-1.797, 1.797, .1, 8.7), 'floor', []), (rect(1.797, 6.489, .1, 6.05), 'floor', []), (rect(6.489, 10.3, .9, 7.918), 'terracotta', [HOLE_CHUTE]),
                        (rect(1.797, 6.489, 6.05, 11.64), 'terracotta', [HOLE_BASE]), (rect(6.489, 10.3, 7.918, 15.45), 'tiles', []), (rect(5.22, 6.489, 11.64, 15.45), 'tiles', []), (rect(-1.85, 1.797, 8.7, 9.97), 'bathfloor', [])):
            flat(r, T, 0, m, holes=h)
        U = F1 - .02
        for r, m, h in ((rect(-10.3, -6.489, .9, 7.95), 'floor2', []), (rect(-6.489, -1.797, .1, 2.90), 'floor2', []), (rect(-1.797, 1.797, .1, 2.90), 'bathfloor', []), (rect(1.797, 6.489, .1, 2.90), 'floor2', []), (rect(6.489, 10.3, .9, 5.26), 'floor2', []), (rect(6.489, 10.3, 5.26, 7.95), 'bathfloor', [HOLE_CHUTE]),
                        (rect(-6.489, 6.489, 2.90, 4.10), 'carpet_red', []), (rect(-6.489, -W2, 4.10, 8.7), 'floor2', []), (rect(WELL[1], W2, 4.10, 6.57), 'carpet_red', []), (rect(W2, 3.85, 4.10, 11.64), 'floor2', [HOLE_BACK]), (rect(3.85, 6.489, 4.10, 8.7), 'floor2', [])):
            flat(r, U, F1, m, holes=h)
        flat(rect(-5.9, 5.9, .75, 8.55), A - .02, A, 'pale', holes=[HOLE_ATTIC])
    with Obj('Wells', bevel=.003):
        # the wallpaper runs on past the edge of the floor, so the stairwell is one tall wall
        q = .004
        b2(-W2, -W2 + q, 4.10, 8.60, C0 - .004, F1 + .004, 'wp_hall')
        b2(W2 - q, W2, 6.57, 8.60, C0 - .004, F1 + .004, 'wp_hall')
        repaper()
        # boards along the edges of the opening
        for a in ((-W2, WELL[1], 4.10, 4.125, 1), (WELL[1] - .025, WELL[1], 4.10, 6.57, 0), (WELL[1], W2, 6.57, 6.595, 1)):
            b2(a[0], a[1], a[2], a[3], C0 - .01, F1 - .03, 'trim')
            g = .022
            b2(a[0] - (g if not a[4] else 0), a[1] + (0 if not a[4] else 0), a[2], a[3] + (g if a[4] else 0), F1 - .03, F1 + .002, 'stairwood')
            b2(a[0], a[1], a[2], a[3] + (.012 if a[4] else 0), C0 - .012, C0 + .03, 'trim')
        for a in ((2.856, 2.88, S3['hole'], S3['top']), (1.86, 2.88, S3['hole'] - .024, S3['hole'])):
            b2(*a, C0 - .01, F1 + .002, 'trim')
        for a in ((S5['hole'], S5['top'], S5['y0'] - .02, S5['y0']), (S5['hole'], S5['top'], S5['y1'], S5['y1'] + .02), (S5['hole'] - .02, S5['hole'], S5['y0'] - .02, S5['y1'] + .02)):
            b2(*a, C1 - .01, A + .002, 'pale')


def back_wall():
    """Behind the landing: door to the little bathroom below, the tall arched window above."""
    x0 = 1.797
    wall((x0, 8.8), (-x0, 8.8), 0, 2.45, [door(0, .74, 1.98, 'powder') | dict(d=x0 - .09 - .37)], 'powder', 'hall', TH, skip=('Lc', 'Lw', 'Rc'))
    r, zs = ARCH['w'] / 2, ARCH['spring']
    arch = [(-r, ARCH['z0']), (r, ARCH['z0'])] + [(r * math.cos(a), zs + r * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]]
    poly = [(-x0, 2.45), (x0, 2.45), (x0, 6.04), (-x0, 6.04)]
    for y, d, m in ((8.60, .1, 'wp_hall'), (8.70, .1, 'brick')):
        prism([(x, y, z) for x, z in poly], (0, d, 0), m, holes=[[(x, y, z) for x, z in arch]])

    def window():
        def band(r0, r1, y0, y1, mat):
            """Molding that follows the opening."""
            o = lambda q: [(-q, ARCH['z0'])] + [(q * math.cos(math.pi - a), zs + q * math.sin(math.pi - a)) for a in [math.pi * i / 32 for i in range(33)]] + [(q, ARCH['z0'])]
            A_, B_ = o(r0), o(r1)
            v, f = [], []
            for (a, b), (c, d) in zip(A_, B_):
                v += [(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)]
            for i in range(len(A_) - 1):
                for k in range(4):
                    f.append((i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k))
            n = len(v)
            f += [(3, 2, 1, 0), (n - 4, n - 3, n - 2, n - 1)]
            add(v, f, mat, [[(v[i][0], v[i][2]) for i in q] for q in f])
        band(r - .02, r + .11, 8.572, 8.602, 'trim')
        band(r + .085, r + .125, 8.556, 8.602, 'trim')
        band(r - .02, r + .0, 8.59, 8.82, 'white')
        band(r - .02, r + .07, 8.79, 8.83, 'white')
        band(r - .07, r - .015, 8.66, 8.73, 'white')
        b2(-r - .16, r + .16, 8.52, 8.62, ARCH['z0'] - .035, ARCH['z0'], 'trim')
        b2(-r - .10, r + .10, 8.575, 8.60, ARCH['z0'] - .11, ARCH['z0'] - .035, 'trim')
        b2(-r - .06, r + .06, 8.7, 8.86, ARCH['z0'] - .07, ARCH['z0'], 'limestone')
        b2(-r, r, 8.655, 8.735, zs - .035, zs + .035, 'white')
        b2(-r, r, 8.66, 8.73, ARCH['z0'], ARCH['z0'] + .07, 'white')
        for x in (-.46, .46):
            b2(x - .035, x + .035, 8.655, 8.735, ARCH['z0'], zs, 'white')
        for a, b, k in ((-r + .06, -.495, 2), (-.425, .425, 3), (.495, r - .06, 2)):
            for i in range(1, k):
                x = a + (b - a) * i / k
                b2(x - .011, x + .011, 8.675, 8.715, ARCH['z0'], zs, 'white')
            for i in range(1, 4):
                z = ARCH['z0'] + (zs - ARCH['z0']) * i / 4
                b2(a, b, 8.675, 8.715, z - .011, z + .011, 'white')
        for i in range(1, 8):                        # the fan
            a = math.pi * i / 8
            cyl((.30 * math.cos(a), 8.695, zs + .30 * math.sin(a)), ((r - .05) * math.cos(a), 8.695, zs + (r - .05) * math.sin(a)), .012, 'white', 8)
        for q in (.30, .72):
            tube([(q * math.cos(math.pi * i / 24), 8.695, zs + q * math.sin(math.pi * i / 24)) for i in range(25)], .013, 'white', 8)
    TRIM.append(window)
    GLASS.append((Matrix(), arch))


# ================================================================ stairs
def flight(name, w, n, rise, run, open_side=True, runner=True, tread='stairwood', under='trim', wallside=True):
    """Stairs that climb toward +y from the origin; the wall is at x = 0, the open side at x = w."""
    H = n * rise
    L = (n - 1) * run
    prof = [(0, 0)]
    for i in range(n - 1):
        prof += [(i * run, (i + 1) * rise), ((i + 1) * run, (i + 1) * rise)]
    prof += [(L, H - .03), (L, H - .30), (.30 / rise * run - run * .2, 0)]
    prism([(0, y, z) for y, z in prof], (w, 0, 0), under)
    o = .028 if open_side else 0
    for i in range(n):
        y, z = i * run, (i + 1) * rise
        r = .017
        nose = [(y - .030 + r - r * math.sin(math.pi * k / 8), z - .009 + r * math.cos(math.pi * k / 8)) for k in range(9)]
        d = run if i < n - 1 else .06
        if i == n - 1:
            nose = [(a, b - .0085) for a, b in nose]
        zt = nose[0][1]
        prism([(0, py, pz) for py, pz in [(y + d - .001, zt)] + nose + [(y + d - .001, zt - .034)]], (w + o, 0, 0), tread)
        if open_side and i < n - 1:
            cyl((w + o, y - .012, z - .009), (w + o, y + d - .002, z - .009), r, tread, 12)
        if under == 'trim':
            prism([(.001, y + .001, z - .026), (.001, y - .016, z - .026), (.001, y - .012, z - .036), (.001, y - .004, z - .044), (.001, y + .001, z - .046)], (w - .002, 0, 0), 'trim')


def carpet(w, n, rise, run, margin=.17, lead=0., tail=.05):
    """Runner over every nose and into every corner."""
    x0, x1, t = margin, w - margin, .010
    path = [(-.030 - t - lead, .012 if lead == 0 else .012)] if lead else [(-.012, .012)]
    for i in range(n):
        y, z = i * run, (i + 1) * rise
        e = 0 if i < n - 1 else .0085
        path += [(y - t, z - rise + (.024 if i else .02)), (y - t - .001, z - rise * .55), (y - t - .002, z - .060), (y - .024, z - .040)]
        path += [(y - .013 - (.017 + t) * math.sin(a), z - e - .009 - (.017 + t) * math.cos(a)) for a in [math.pi * k / 7 for k in range(1, 8)]]
        if i < n - 1:
            path += [(y + .06, z + .008 + t), (y + run * .5, z + .0075 + t), (y + run - .045, z + .008 + t), (y + run - .016, z + .012 + t)]
        else:
            path += [(y + tail, z + t)]
    ln = [0]
    for p, q in zip(path, path[1:]):
        ln.append(ln[-1] + math.dist(p, q))
    nx = 12
    X = lambda u, k: x0 + (x1 - x0) * u + .0016 * math.sin(k * .9) * (abs(2 * u - 1) > .9)
    v = [(X(i / nx, k), py - (0 if 0 < i < nx else -.004), pz - (0 if 0 < i < nx else .006)) for k, (py, pz) in enumerate(path) for i in range(nx + 1)]
    q = [(k * (nx + 1) + i, k * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i + 1, (k + 1) * (nx + 1) + i) for k in range(len(path) - 1) for i in range(nx)]
    add(v, q, 'runner', [[((j % (nx + 1)) / nx, ln[j // (nx + 1)] / (x1 - x0)) for j in p] for p in q], True, closed=False)


def rods(w, n, rise, run, margin=.17):
    x0, x1 = margin, w - margin
    for i in range(n - 1):
        y, z = (i + 1) * run - .020, (i + 1) * rise + .034
        cyl((x0 - .035, y, z), (x1 + .035, y, z), .0058, 'brass', 12)
        for s in (-1, 1):
            xe = (x0 - .035) if s < 0 else (x1 + .035)
            with at((xe, y, z), ry=90 * s):
                lathe((0, 0, 0), [(.0058, 0), (.0095, .003), (.0095, .006), (.006, .010), (.0095, .017), (.0085, .024), (0, .029)], 'brass', 14)
            box((xe - s * .020, y + .004, z - .013), (.013, .010, .026), 'brass')
            box((xe - s * .020, y + .017, z), (.013, .005, .030), 'brass')


def raked(L0, L1, z, H=.86, s=1, k=None):
    """Paneling along a slope on a wall at x = 0 (local), facing +x: z(y) = floor line."""
    n = k or max(1, round((L1 - L0) / .52))
    P = lambda y, h, d: (d, y, z(y) + h)
    def strip(a, b, h0, h1, d):
        prism([P(a, h0, 0), P(b, h0, 0), P(b, h1, 0), P(a, h1, 0)], (d, 0, 0), 'trim')
    strip(L0, L1, 0, H, .006)
    strip(L0, L1, 0, .20, .016)
    if z(L1) != z(L0):
        strip(L0, L1, -.20, .02, .012)
    strip(L0, L1, H - .10, H - .038, .014)
    sweep([(x * s, y) for x, y in RAILCAP] if False else [(-.002, -.04), (.012, -.038), (.016, -.03), (.030, -.024), (.036, -.014), (.034, -.006), (.014, 0), (-.002, 0)], [P(L0, H, 0), P(L1, H, 0)][::-1 if s > 0 else 1], 'trim')
    w = (L1 - L0) / n
    st = .045
    for i in range(n + 1):
        y = L0 + i * w
        strip(max(L0, y - st), min(L1, y + st), .18, H - .08, .014)
    for i in range(n):
        a, b = L0 + i * w + st, L0 + (i + 1) * w - st
        strip(a + .045, b - .045, .255, H - .155, .0095)
        for u0, u1, h0, h1 in ((a, b, .20, .211), (a, b, H - .111, H - .10), (a, a + .011, .20, H - .10), (b - .011, b, .20, H - .10)):
            strip(u0, u1, h0, h1, .0135)


def stairs():
    a, l, b = S1, LAND, S2
    w1, w2 = a['x1'] - a['x0'], b['x1'] - b['x0']
    m1, m2 = at((a['x0'], a['y0'], 0)), at((b['x1'], b['y0'], l['z']), rz=180)
    lz = l['z']
    with Obj('Stairs', sharp=30):
        with m1:
            flight('up', w1, a['n'], RISE, a['run'])
        with m2:
            flight('turn', w2, b['n'], RISE, b['run'])
        for i, e in ((0, .46), (1, .20)):               # the first two steps swing out into the hall
            y, zt, r = a['y0'] + i * a['run'], (i + 1) * RISE, .165
            c = Vector((a['x1'] + e - .13, y + r - .03))
            end = [(c.x + r * math.sin(t), c.y - r * math.cos(t)) for t in [math.pi * j / 20 for j in range(21)]]
            x0 = a['x1'] - .02
            flat([(x0, y - .03)] + end + [(x0, c.y + r)], zt - .0265, zt + .0082, 'stairwood')
            q = .022
            end = [(c.x + (r - q) * math.sin(t), c.y - (r - q) * math.cos(t)) for t in [math.pi * j / 20 for j in range(21)]]
            flat([(x0, y - .03 + q)] + end + [(x0, c.y + r - q)], 0, zt - .026, 'trim')
        b2(-W2, W2, l['y0'] + .001, l['y1'], lz - .22, lz - .03, 'plaster')
        b2(-W2, W2, l['y0'] + .001, l['y1'], lz - .03, lz, 'stairwood')
        b2(a['x1'], b['x0'], l['y0'] - .02, l['y0'] + .002, lz - .24, lz - .02, 'trim')
        b2(a['x1'], b['x0'], l['y0'] - .035, l['y0'] + .01, lz - .026, lz + .0005, 'stairwood')
    with Obj('Runner', sharp=70):
        with m1:
            carpet(w1, a['n'], RISE, a['run'], tail=.02)
        with m2:
            carpet(w2, b['n'], RISE, b['run'], tail=.10)
        k = 1 / (w1 - .34)
        for x0, x1, y0, y1 in ((-W2 + .17, W2 - .17, l['y0'] + .012, l['y1'] - .16),):
            v = [(x0, y0, lz + .010), (x1, y0, lz + .010), (x1, y1, lz + .010), (x0, y1, lz + .010)]
            quad(v, 'runner', [(p[1] * k, p[0] * k) for p in v])
            for p, q in ((v[0], v[1]), (v[1], v[2]), (v[2], v[3]), (v[3], v[0])):
                quad([(p[0], p[1], lz), (q[0], q[1], lz), q, p], 'runner', [(0, 0), (.1, 0), (.1, .02), (0, .02)])
    with Obj('Stairrods', sharp=50):
        with m1:
            rods(w1, a['n'], RISE, a['run'])
        with m2:
            rods(w2, b['n'], RISE, b['run'])
    with Obj('Stair_spandrel', col='M', bevel=.002, sharp=30):
        # paneled side under the main flight, closed back to the wall
        x = a['x1'] - .012
        top = lambda y: min((y - a['y0']) / a['run'] * RISE, lz) - .02
        prism([(x - .05, a['y0'] + .16, 0), (x - .05, l['y1'], 0), (x - .05, l['y1'], lz - .03), (x - .05, l['y0'], lz - .03), (x - .05, a['y0'] + .16, .06)], (.05, 0, 0), 'trim')
        b2(x, x + .012, a['y0'] + .02, l['y1'], 0, .16, 'trim')
        for i in range(8):
            y0 = a['y0'] + .62 + i * .52
            y1 = min(y0 + .44, l['y1'] - .06)
            if y1 - y0 < .1:
                continue
            for q, d in ((0, .008), (.05, .014)):
                za, zb = top(y0 + q) - .14 - q, top(y1 - q) - .14 - q
                if za > .30 + q:
                    prism([(x, y0 + q, .22 + q), (x, y1 - q, .22 + q), (x, y1 - q, zb), (x, y0 + q, za)], (d, 0, 0), 'trim')
    with Obj('Wainscot_stairs', bevel=.0015, sharp=30):
        line = lambda y: (y - a['y0'] + a['run']) / a['run'] * RISE
        with at((-W2, 0, 0)):
            b2(0, .006, 4.10 - .32, 4.11, 0, .1, 'trim')
            raked(a['y0'] - .30, l['y0'], line, .84)
            raked(l['y0'], l['y1'], lambda y: lz, .84)
        with at((W2, 0, 0), rz=180):
            raked(-l['y1'], -l['y0'], lambda y: lz, .84)
            raked(-l['y0'], -6.57, lambda y: lz + (y + l['y0'] + b['run']) / b['run'] * RISE, .84)
            raked(-6.57, -4.10, lambda y: F1, .80)
        with at((0, l['y1'], 0), rz=-90):
            raked(-W2, W2, lambda y: lz, .55, k=7)
    with Obj('Banister', sharp=40):
        x = a['x1'] - .05
        z = lambda y: (y - a['y0'] + a['run']) / a['run'] * RISE
        r = .90
        for i in range(1, a['n'] - 1):                   # two balusters on every tread
            for f in (.24, .74):
                y = a['y0'] + (i + f) * a['run']
                baluster(x, y, (i + 1) * RISE + .006, z(y) + r - .02)
        # the handrail levels out over the first step and ends in a curl
        c, R0 = Vector((x + .19, a['y0'] + .12)), .19
        zc = RISE + .93
        ya = a['y0'] + .62
        path = [(x, l['y0'] - .02, z(l['y0'] - .02) + r + .015), (x, ya, z(ya) + r + .015), (x, a['y0'] + .44, z(a['y0'] + .44) + r + .012), (x, a['y0'] + .28, zc + .03), (x, c.y + .02, zc)]
        for j in range(1, 40):
            t = j / 39 * 2.35 * math.pi
            R = R0 * (1 - .74 * j / 39)
            path.append((c.x - R * math.cos(t), c.y - R * math.sin(t), zc))
        sweep(RAIL, path, 'darkwood')
        lathe((c.x, c.y, zc - .035), corner.round_prof([(.050, 0), (.056, .012), (.056, .055), (.040, .070), (0, .074)]), 'darkwood', 28)
        for j in range(7):
            t = .25 + j * .80
            R = R0 * (1 - .74 * t / (2.35 * math.pi))
            baluster(c.x - R * math.cos(t), c.y - R * math.sin(t), RISE + .006, zc - .03)
        lathe((c.x, c.y, RISE), corner.round_prof([(.05, 0), (.055, .02), (.036, .05), (.030, .10), (.040, .35), (.030, .62), (.027, .80), (.036, .84), (.036, .90)]), 'darkwood', 26)
        newel(x, l['y0'] - .02, lz - .24, 1.40)
        x2 = b['x0'] + .05
        z2 = lambda y: lz + (b['y0'] - y + b['run']) / b['run'] * RISE
        for i in range(b['n'] - 1):
            for f in (.24, .74):
                y = b['y0'] - (i + f) * b['run']
                baluster(x2, y, lz + (i + 1) * RISE + .006, z2(y) + r - .02)
        newel(x2, l['y0'] - .02, lz - .24, 1.40)
        newel(x2, 6.53, F1, 1.12)
        sweep(RAIL, [(x2, l['y0'] - .05, z2(l['y0'] - .05) + r + .015), (x2, 6.56, z2(6.62) + r + .015)], 'darkwood')
        rails([(x + .05, l['y0'] + .03, lz), (x2 - .05, l['y0'] + .03, lz)], .90)
        rails([(x2, 6.50, F1), (x2, 4.05, F1)], .92)
        newel(x2, 4.05, F1, 1.12)
        rails([(x2 - .05, 4.05, F1), (-W2, 4.05, F1)], .92)
        # around the back stairs
        rails([(2.92, S3['hole'] - .04, F1), (2.92, S3['top'], F1)], .92, .12)
        rails([(2.88, S3['hole'] - .05, F1), (1.86, S3['hole'] - .05, F1)], .92, .12)
        newel(2.92, S3['hole'] - .05, F1, 1.1)
        newel(2.92, S3['top'] + .03, F1, 1.1)
    with Obj('Backstairs', sharp=30):
        with at((S3['x0'], S3['foot'], 0)):
            flight('back', 1.0, S3['n'], F1 / S3['n'], (S3['top'] - S3['foot']) / (S3['n'] - 1), False)
        with at((S4['x0'], S4['foot'], B)):
            flight('down', 1.0, S4['n'], -B / S4['n'], (S4['top'] - S4['foot']) / (S4['n'] - 1), False, tread='oldwood', under='oldwood')
        with at((S5['foot'], S5['y1'], F1)), at(rz=-90):
            flight('attic', S5['y1'] - S5['y0'], S5['n'], (A - F1) / S5['n'], (S5['top'] - S5['foot']) / (S5['n'] - 1), False, tread='pale', under='pale')
        for zz, y0, y1, H in ((lambda y: (y - S4['foot']) * .85 + B + .2, S4['foot'], 10.2, .9),):
            tube([(2.83, y0, zz(y0) + H), (2.83, y1, zz(y1) + H)], .022, 'oldwood', 10)
            for y in (y0 + .04, y0 + 1.0, y0 + 2.0):
                cyl((2.83, y, zz(y) - .1), (2.83, y, zz(y) + H), .02, 'oldwood', 8)
        # attic rail, plain wood
        for p, q in (((S5['hole'], S5['y0'] - .06), (S5['top'], S5['y0'] - .06)), ((S5['hole'], S5['y1'] + .06), (S5['top'], S5['y1'] + .06)), ((S5['hole'] - .03, S5['y0'] - .06), (S5['hole'] - .03, S5['y1'] + .06))):
            p, q = Vector((*p, A)), Vector((*q, A))
            n = max(1, round((q - p).length / .5))
            for i in range(n + 1):
                c = p.lerp(q, i / n)
                box((c.x, c.y, A + .45), (.06, .06, .9), 'pale')
            for h in (.45, .92):
                b2(min(p.x, q.x) - .02, max(p.x, q.x) + .02, min(p.y, q.y) - .03, max(p.y, q.y) + .03, A + h - .03, A + h + .02, 'pale')

    def ramp(name, w, n, rise, run, m):
        with Obj(name, col='R'), m:
            L, H = (n - 1) * run, n * rise
            prism([(0, -run, 0), (0, L, H), (0, L + .02, H), (0, L + .02, H - .24), (0, L, H - .26), (0, -run * .2, -.02)], (w, 0, 0), 'black')
    ramp('Up', w1, a['n'], RISE, a['run'], at((a['x0'], a['y0'], 0)))
    ramp('Turn', w2, b['n'], RISE, b['run'], at((b['x1'], b['y0'], lz), rz=180))
    ramp('Back', 1.0, S3['n'], F1 / S3['n'], (S3['top'] - S3['foot']) / (S3['n'] - 1), at((S3['x0'], S3['foot'], 0)))
    ramp('Down', 1.0, S4['n'], -B / S4['n'], (S4['top'] - S4['foot']) / (S4['n'] - 1), at((S4['x0'], S4['foot'], B)))
    ramp('Attic', S5['y1'] - S5['y0'], S5['n'], (A - F1) / S5['n'], (S5['top'] - S5['foot']) / (S5['n'] - 1), at((S5['foot'], S5['y1'], F1), rz=-90))
    with Obj('Landing', col='X'):
        b2(-W2, W2, l['y0'], l['y1'], lz - .22, lz, 'black')
    with Obj('Stairfoot', col='X'):
        b2(a['x1'] - .06, a['x1'] + .48, a['y0'] - .04, a['y0'] + .31, 0, 1.0, 'black')
    x = a['x1'] - .03
    for nm, pts, t in (('Side1', [(a['y0'] - .16, 0), (l['y0'], 0), (l['y0'], lz + 1), (a['y0'] - .16, 1.1)], x), ('Side2', [(6.5, F1 - .3), (l['y0'], lz - .2), (l['y0'], lz + 1), (6.5, F1 + 1)], b['x0'] + .03)):
        with Obj(nm, col='X'):
            prism([(t - .025, y, z) for y, z in pts], (.05, 0, 0), 'black')
    for i, c in enumerate(((a['x1'] - .05, b['x0'] + .05, l['y0'], l['y0'] + .05, lz, lz + 1), (.545, .595, 4.0, 6.53, F1, F1 + 1), (-W2, .59, 4.02, 4.08, F1, F1 + 1), (2.89, 2.95, S3['hole'] - .08, S3['top'] + .05, F1, F1 + 1), (1.86, 2.95, S3['hole'] - .08, S3['hole'] - .02, F1, F1 + 1),
                           (S5['hole'] - .06, S5['top'], S5['y0'] - .09, S5['y0'] - .03, A, A + 1), (S5['hole'] - .06, S5['top'], S5['y1'] + .03, S5['y1'] + .09, A, A + 1), (S5['hole'] - .06, S5['hole'], S5['y0'] - .09, S5['y1'] + .09, A, A + 1), (2.80, 2.86, 7.70, 9.9, B, B + 1.2))):
        with Obj(f'Rail{i}', col='X'):
            b2(*c, 'black')
    with Obj('Downside', col='X'):
        prism([(2.80, 8.2, B), (2.80, 10.65, B), (2.80, 10.65, -.3), (2.80, 9.6, -.3), (2.80, 8.2, B + 1.3)], (.06, 0, 0), 'black')


# ================================================================ doors
def leaf(name, x, y, z, rz, w, h, mat='white', kind='door'):
    with Obj('Door_' + name, (x, y, z), rz, raw=True, bevel=.003):
        T = .020
        a, b, st = .012, w - .012, .105
        glass = kind in ('french', 'halfglass')
        for x0, x1, z0, z1 in ((a, a + st, .01, h - .012), (b - st, b, .01, h - .012), (a + st, b - st, .01, .22), (a + st, b - st, h - .012 - st, h - .012)):
            b2(x0, x1, -T, T, z0, z1, mat)
        if kind == 'plank':
            for i in range(5):
                q = (b - a) / 5
                b2(a + i * q + .002, a + (i + 1) * q - .002, -T - .004, T + .004, .01, h - .012, mat)
            for zz in (.3, h - .45):
                b2(a + .04, b - .04, -.04, .04, zz, zz + .13, mat)
        elif glass:
            lo = .22 if kind == 'french' else .98
            if kind == 'halfglass':
                b2(a + st, b - st, -.008, .008, .2, .9, mat)
                b2(a + st, b - st, -T, T, .88, .98, mat)
                b2(a + st + .05, b - st - .05, -.016, .016, .28, .82, mat)
            c, r = (2, 5) if kind == 'french' else (3, 3)
            hi = h - .012 - st
            for i in range(1, c):
                xx = a + st + (b - a - 2 * st) * i / c
                b2(xx - .011, xx + .011, -T, T, lo, hi, mat)
            for i in range(1, r):
                zz = lo + (hi - lo) * i / r
                b2(a + st, b - st, -T, T, zz - .011, zz + .011, mat)
            b2(a + st, b - st, -.003, .003, lo, hi, 'glass')
        else:                                             # six panels
            m = w / 2
            b2(m - .045, m + .045, -T, T, .22, h - .1, mat)
            rows = ((.22, .82), (.98, 1.60), (1.70, h - .117)) if h > 1.9 else ((.22, .82), (.98, h - .117))
            for r0, r1 in zip(rows, rows[1:]):
                b2(a + st, b - st, -T, T, r0[1], r1[0], mat)
            for z0, z1 in rows:
                for x0, x1 in ((a + st, m - .045), (m + .045, b - st)):
                    b2(x0, x1, -.007, .007, z0, z1, mat)
                    b2(x0 + .035, x1 - .035, -.016, .016, z0 + .035, z1 - .035, mat)
        if kind == 'french':
            for s in (-1, 1):
                box((b - st / 2, s * .024, 1.0), (.035, .006, .16), 'brass')
                cyl((b - st / 2, s * .02, 1.0), (b - st / 2, s * .055, 1.0), .008, 'brass', 10)
                box((b - st / 2 - .045, s * .058, 1.0), (.11, .012, .018), 'brass')
        else:
            for s in (-1, 1):
                with at((b - .06, s * T, 1.0), rx=-90 * s):
                    lathe((0, 0, 0), [(.032, 0), (.032, .003), (.026, .006), (.011, .008), (.010, .030), (.024, .038), (.029, .048), (.028, .058), (.018, .066), (0, .068)], 'brass', 22)
        for zz in (.25, h / 2, h - .25):
            cyl((a - .002, -T - .004, zz - .045), (a - .002, -T - .004, zz + .045), .006, 'brass', 8)
        if kind == 'front':
            box((w / 2, .022, .90), (.26, .008, .055), 'brass')


def doors():
    def hang(o, p, d, z, th):
        """p: the wall's line at coordinate 0 along d."""
        rz = math.degrees(math.atan2(d.y, d.x))
        name = o['name']
        if not name or o['kind'] in ('cased', 'hatch', 'win'):
            return
        c = o['at']
        if o['kind'] == 'french':                         # open, folded back against the wall
            w = o['w'] / 2
            if name in ('living', 'dining'):
                return
            for s, (e, turn) in enumerate((( -w, 180), (w, 0))):
                q = p + d * (c + e) + Vector((-d.y, d.x)) * (th / 2 + .055) * (-1 if name in ('den', 'sunroom') else 1)
                with Obj(f'French_{name}{s}', (q.x, q.y, z), rz + turn, bevel=.002):
                    french_leaf(w, o['z1'])
            return
        q = p + d * (c - o['w'] / 2)
        leaf(name, q.x, q.y, z, rz, o['w'], o['z1'], {'front': 'white', 'attic': 'pale'}.get(name, 'white'), o['kind'])
    for walls, z in ((IN0, G), (IN1, F1)):
        for w in walls:
            a, b, th, _, _, ops = w[:6]
            ax = 0 if a[1] == b[1] else 1
            d = Vector((1, 0)) if ax == 0 else Vector((0, 1))
            base = Vector((0, a[1])) if ax == 0 else Vector((a[0], 0))
            for o in ops:
                hang(o, base, d, z, th)
    leaf('front', .5, .12, 0, 180, 1.0, 2.13, 'white', 'front')
    leaf('kitchen_back', 6.73 - .45, 15.44, 0, 0, .9, 2.05, 'white', 'halfglass')
    leaf('basement_out', 8.65 - .45, 15.44, B, 0, .9, 1.98, 'oldwood', 'plank')
    leaf('powder', .09 - .37, 8.70, 0, 0, .74, 1.98)
    leaf('basement', 2.897, 11.13 - .37, 0, 90, .74, 2.0)


def french_leaf(w, h):
    T, a, b, st = .020, .004, w - .004, .095
    for x0, x1, z0, z1 in ((a, a + st, .012, h - .012), (b - st, b, .012, h - .012), (a + st, b - st, .012, .24), (a + st, b - st, h - .11, h - .012)):
        b2(x0, x1, -T, T, z0, z1, 'white')
    for i in range(1, 2):
        x = (a + b) / 2
        b2(x - .011, x + .011, -T, T, .24, h - .11, 'white')
    for i in range(1, 5):
        z = .24 + (h - .35) * i / 5
        b2(a + st, b - st, -T, T, z - .011, z + .011, 'white')
    b2(a + st, b - st, -.003, .003, .24, h - .11, 'glass')
    for s in (-1, 1):
        box((b - st / 2, s * .023, 1.0), (.035, .006, .16), 'brass')
        box((b - st / 2 - .04, s * .05, 1.0), (.10, .012, .016), 'brass')


# ================================================================ roof and attic
iz = lambda d: EAVE - .20 + PITCH * d            # underside of the roof, d = distance from the wall face
oz = lambda d: EAVE + PITCH * d


DORMER_WINDOWS = []


def dormer(xc, hw, front, zc, w, z0, z1, cols, rows, zipline=False):
    """Little gabled house on the roof, with its alcove in the attic."""
    flip = Matrix() if front else Matrix(((1, 0, 0, 0), (0, -1, 0, 8.8), (0, 0, 1, 0), (0, 0, 0, 1)))
    Y = lambda y: y if front else 8.8 - y
    yf, yk, K = (.80, 1.70, iz(1.70)) if front else (.35, 1.70, iz(1.70))
    yt = (zc - EAVE + .20) / PITCH
    mid = (xc, Y(1.4), A + 1)
    for s in (-1, 1):
        x = xc + s * hw
        face([(x, Y(yf + .1), A), (x, Y(yk), A), (x, Y(yk), K), (x, Y(yt), zc), (x, Y(yf + .1), zc)], 'pineboards', mid)
        yo = (zc + .12 - EAVE) / PITCH
        prism([(x + s * .015, Y(yf), oz(yf) - .25), (x + s * .015, Y(yf), zc + .12), (x + s * .015, Y(yo), zc + .12)], (s * .10, 0, 0), 'shingle')
    face([(xc - hw, Y(yf + .1), zc), (xc + hw, Y(yf + .1), zc), (xc + hw, Y(yt), zc), (xc - hw, Y(yt), zc)], 'pineboards', mid)
    a, b = xc - hw - .115, xc + hw + .115
    p0, p1 = ((a, Y(yf)), (b, Y(yf))) if front else ((b, Y(yf)), (a, Y(yf)))
    wall(p0, p1, A - .05, zc + .14 - A + .05, [dict(d=(b - a - w) / 2, w=w, z0=z0 + .05, z1=z1 + .05, kind='cased' if zipline else 'win', cols=cols, rows=rows)], None, 'boards', .10, ext=True, out='white')
    # gable
    ze, h, e = zc + .10, .62 * (hw + .30), hw + .30
    back = (ze + h - EAVE) / PITCH + .1
    tri = lambda y, e_, z_, h_: [(xc - e_, Y(y), z_), (xc + e_, Y(y), z_), (xc, Y(y), z_ + h_)]
    n = 1 if front else -1
    prism(tri(yf - .02, e - .06, ze, h - .05), (0, n * .12, 0), 'white')
    for s in (-1, 1):
        q = [(xc + s * (e + .04), Y(yf - .22), ze - .02), (xc, Y(yf - .22), ze + h), (xc, Y(back - .02), ze + h), (xc + s * (e + .04), Y((ze - EAVE) / PITCH + .04), ze - .02)]      # ends on the big roof, not inside the attic
        prism(q if s * n > 0 else q[::-1], (0, 0, .07), 'shingle')
        prism([(xc + s * (e + .02), Y(yf - .24), ze - .06), (xc, Y(yf - .24), ze + h - .05), (xc, Y(yf - .24), ze + h + .045), (xc + s * (e + .06), Y(yf - .24), ze + .02)], (0, n * .05, 0), 'white')
    b2(xc - e + .02, xc + e - .02, min(Y(yf - .2), Y(yf)), max(Y(yf - .2), Y(yf)), ze - .05, ze, 'white')


def roof():
    E, zE = .45, EAVE - .45 * PITCH
    yo = lambda z: (z - EAVE) / PITCH
    holes = dict(F=[rect(x - .52, x + .52, .92, yo(8.16)) for x in DORMERS], B=[rect(ZIP['x'] - .72, ZIP['x'] + .72, 8.8 - yo(8.26), 8.8 - .47)])
    with Obj('Roof', sharp=20):
        hip(-6.629 - E, 6.629 + E, -E, 8.8 + E, zE, 'shingle', holes)
        for s in (-1, 1):
            with at((s * 8.6, (.8 + 8.058) / 2, 0), rz=90):
                hip(-3.629 - E, 3.629 + E, -1.807 - E, 1.807 + E, zE, 'shingle', P=.30)
        with at((2.8535, 9.7, 0), rz=90):
            hip(-2.6, 2.04 + E, -1.1965 - E, 1.1965 + E, zE, 'shingle', P=.5, sides='FBR')
        with at((7.7635, 11.6, 0), rz=90):              # over the kitchen
            hip(-7.0, 3.95 + .35, -2.6435 - .35, 2.6435 + .35, 2.96, 'shingle', P=.34, sides='FBR',
                parts=[[(1, 1.1345, -1), (0, 8.058 - 11.6, 1)], [(1, 1.1345, 1), (0, 8.80 - 11.6, 1)]])
        flat([(4.0, 8.75), (5.3, 8.75), (5.3, 12.05), (4.0, 12.05)], 2.94, 3.05, 'shingle')
        prism([(-2.0, 10.35, 2.44), (1.72, 10.35, 2.44), (1.72, 8.8, 2.84), (-2.0, 8.8, 2.84)], (0, 0, .07), 'shingle')
        # eaves
        ribbon_ring(OUT1, E, 0, zE - .045, zE - .01, 'white')
        ribbon_ring(OUT1, E + .02, -E + .02, zE - .11, zE + .045, 'white')
        ribbon_ring(OUT1, E + .055, -E, zE + .005, zE + .05, 'white')
        ribbon_ring(OUT1, .035, 0, zE - .32, zE - .04, 'white')
        ribbon_ring(OUT1, .07, 0, zE - .34, zE - .30, 'white')
        q = offset(OUT1, -.16)
        for i in range(len(q)):
            a, b = Vector(q[i]), Vector(q[(i + 1) % len(q)])
            n = max(1, round((b - a).length / .235))
            r = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
            for j in range(n):
                c = a.lerp(b, (j + .5) / n)
                box((c.x, c.y, zE - .10), (.105, .22, .11), 'white', r=(0, 0, r))
        for x0, x1, y in ((5.12, 10.407, 15.55),):
            b2(x0 - .35, x1 + .35, y + .30, y + .36, 2.86, 2.98, 'white')
        for x in (4.78, 10.74):
            b2(x - .03, x + .03, 12.0 if x < 6 else 8.06, 15.9, 2.86, 2.98, 'white')
        flat([(4.0, 8.75), (6.5, 8.75), (6.5, 8.1), (10.74, 8.1), (10.74, 15.88), (4.79, 15.88), (4.79, 12.05), (4.0, 12.05)], 2.90, 2.925, 'white')
    with Obj('Atticshell', col='M', sharp=20):
        K, x, y0, y1, Zc = iz(1.70), 4.929, 1.70, 7.10, 8.45
        d = (Zc - iz(0)) / PITCH
        c = (0, 4.4, A + 1.2)
        up = lambda px, py: (px, py, iz(min(py, 8.8 - py, 6.629 - abs(px))))
        nf, nb = .50, .70
        zf, zb = 8.10, 8.20
        yf_, yb_ = (zf - iz(0)) / PITCH, 8.8 - (zb - iz(0)) / PITCH
        l, r = DORMERS
        z = ZIP['x']
        face([(-x, y0, A)] + [p for q in (l, r) for p in ((q - nf, y0, A), (q - nf, y0, K), (q + nf, y0, K), (q + nf, y0, A))] + [(x, y0, A), (x, y0, K + .0), (-x, y0, K)] if False else [(-x, y0, A), (l - nf, y0, A), (l - nf, y0, K), (-x, y0, K)], 'pineboards', c)
        face([(l + nf, y0, A), (r - nf, y0, A), (r - nf, y0, K), (l + nf, y0, K)], 'pineboards', c)
        face([(r + nf, y0, A), (x, y0, A), (x, y0, K), (r + nf, y0, K)], 'pineboards', c)
        face([(-x, y1, A), (z - nb, y1, A), (z - nb, y1, K), (-x, y1, K)], 'pineboards', c)
        face([(z + nb, y1, A), (x, y1, A), (x, y1, K), (z + nb, y1, K)], 'pineboards', c)
        for s in (-1, 1):
            face([(s * x, y0, A), (s * x, y1, A), (s * x, y1, K), (s * x, y0, K)], 'pineboards', c)
            face([up(s * x, y0), up(s * x, y1), (s * (6.629 - d), 8.8 - d, Zc), (s * (6.629 - d), d, Zc)], 'pineboards', c, u=(0, 1, 0))
        X = 6.629 - d
        face([up(-x, y0), up(l - nf, y0), up(l - nf, yf_), up(l + nf, yf_), up(l + nf, y0), up(r - nf, y0), up(r - nf, yf_), up(r + nf, yf_), up(r + nf, y0), up(x, y0), (X, d, Zc), (-X, d, Zc)], 'pineboards', c, u=(1, 0, 0))
        face([up(-x, y1), up(z - nb, y1), up(z - nb, yb_), up(z + nb, yb_), up(z + nb, y1), up(x, y1), (X, 8.8 - d, Zc), (-X, 8.8 - d, Zc)], 'pineboards', c, u=(1, 0, 0))
        face([(-X, d, Zc), (X, d, Zc), (X, 8.8 - d, Zc), (-X, 8.8 - d, Zc)], 'pineboards', c, u=(1, 0, 0))
        for q in DORMERS:
            dormer(q, nf, True, zf, .80, .88, 1.86, 3, 4)
            DORMER_WINDOWS.append((q - .40, q + .40, A + .88, A + 1.86))
        dormer(z, nb, False, zb, 1.0, .60, 1.95, 2, 3, True)
        prism([(4.38, 3.7, A), (5.0, 3.7, A), (5.0, 3.7, iz(6.629 - 5.0) + .04), (4.38, 3.7, iz(6.629 - 4.38) + .04)], (0, 1.2, 0), 'hearthbrick')
    with Obj('Chimney', bevel=.012):
        for x0, x1, y0, y1, zb_, zt in ((-4.97, -3.45, 8.62, 9.41, -.9, 6.6), (-4.65, -3.77, 8.70, 9.36, 6.6, 10.5), (4.2, 5.0, 3.8, 4.7, 7.4, 10.3)):
            if x0 > 0:                                  # starts between the attic's ceiling and the slates, both slope here
                foot = lambda x: iz(6.629 - x) + .05
                prism([(x0, y0, foot(x0)), (x1, y0, foot(x1)), (x1, y0, zt), (x0, y0, zt)], (0, y1 - y0, 0), 'brick')
            elif zt < 7:                                # hollow where the hearth is
                hx0, hx1, hy, hz = -4.74, -3.68, 9.19, .905
                b2(x0, x1, 8.801, y1, zb_, -.03, 'brick')
                b2(x0, hx0, 8.801, y1, -.03, hz, 'brick')
                b2(hx1, x1, 8.801, y1, -.03, hz, 'brick')
                b2(hx0, hx1, hy, y1, -.03, hz, 'brick')
                b2(x0, x1, 8.801, y1, hz, zt, 'brick')
            else:
                b2(x0, x1, y0, y1, zb_, zt, 'brick')
            if zt > 7:
                b2(x0 - .07, x1 + .07, y0 - .07, y1 + .07, zt - .34, zt - .22, 'brick')
                b2(x0 - .09, x1 + .09, y0 - .09, y1 + .09, zt, zt + .12, 'limestone')
                for k in (-.2, .2):
                    lathe(((x0 + x1) / 2 + k, (y0 + y1) / 2, zt + .12), [(.13, 0), (.11, .1), (.10, .42), (.12, .46), (.12, .5), (.08, .5), (.08, .2), (0, .2)], 'copper', 16)
        prism([(-4.97, 8.801, 6.6), (-3.45, 8.801, 6.6), (-3.77, 8.801, 6.95), (-4.65, 8.801, 6.95)], (0, .6, 0), 'limestone')
    mark('Mark_Smoke', (-4.2, 9.03, 11.2))
    z = ZIP['x']
    for s, nm in ((-1, 'L'), (1, 'R')):                   # the back window opens like two doors
        with Obj(f'Sash{nm}', (z - s * .5, 8.40, A + .60), 0 if s < 0 else 180, raw=True, bevel=.002):
            pass
    for nm, x, rz in (('SashL', z - .5, 0), ('SashR', z + .5, 180)):
        bpy.data.objects.remove(bpy.data.objects[nm])
        with Obj(nm, (x, 8.40, A + .60), rz, raw=True, bevel=.002):
            H = 1.34
            for x0, x1, z0, z1 in ((.004, .055, .005, H), (.445, .496, .005, H), (.055, .445, .005, .07), (.055, .445, H - .055, H)):
                b2(x0, x1, -.018, .018, z0, z1, 'white')
            b2(.24, .26, -.014, .014, .07, H - .05, 'white')
            for i in (1, 2):
                b2(.055, .445, -.014, .014, .07 + i * .405 - .01, .07 + i * .405 + .01, 'white')
            b2(.055, .445, -.003, .003, .07, H - .05, 'glass')
    with Obj('Zipsill', col='X'):
        b2(z - .5, z + .5, 8.36, 8.44, A + .5, A + 2.1, 'black')


# ================================================================ fixed things inside
def hall_dressing():
    """What hangs and lies in the front hall for good."""
    a, l, b = S1, LAND, S2
    line = lambda y: (y - a['y0'] + a['run']) / a['run'] * RISE
    with Obj('Stair_pictures', sharp=25):
        for y, up, w, p, m in ((4.00, 1.62, .40, 'pic3', 'gilt'), (4.50, 1.60, .30, 'pic1', 'darkwood'), (5.02, 1.60, .42, 'pic6', 'gilt'), (5.54, 1.66, .28, 'pic2', 'darkwood'), (6.04, 1.62, .38, 'pic5', 'gilt'), (6.55, 1.68, .30, 'pic4', 'darkwood'), (7.06, 1.62, .40, 'pic2', 'gilt')):
            with at((-W2, y, max(line(y), .02) + up), rz=90), at(ry=.5 if w > .35 else -.4):
                corner.framed(w, w / 1.35, p, m, .04)
    with Obj('Hall_runner', sharp=60):
        x0, x1, y0, y1, t = .42, 1.12, 3.05, 7.6, .008
        k = 1 / (x1 - x0)
        quad([(x0, y0, t), (x1, y0, t), (x1, y1, t), (x0, y1, t)], 'runner', [(0, y0 * k), (1, y0 * k), (1, y1 * k), (0, y1 * k)])
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            quad([(*p, 0), (*q, 0), (*q, t), (*p, t)], 'runner', [(0, 0), (.1, 0), (.1, .02), (0, .02)])
    with Obj('Garland_stairs'):
        x = a['x1'] - .05 + .035
        r = lambda y: line(y) + .915
        n = 5
        P = []
        for i in range(n * 2 + 1):
            y = a['y0'] + .62 + (l['y0'] - .16 - a['y0'] - .62) * i / (n * 2)
            P.append((x + (.03 if i % 2 else .0), y, r(y) + (-.17 if i % 2 else .02)))
        F.garland(P, .05, 30, True, 6)
        x2 = b['x0'] + .05 - .03
        Q = [(x2 - (.03 if i % 2 else 0), 6.45 - i * .29, F1 + .945 - (.16 if i % 2 else 0)) for i in range(9)]
        F.garland(Q, .05, 30, True, 6)
        R = [(a['x1'] + .02 + i * .25, l['y0'] - .0, LAND['z'] + .92 - (.13 if i % 2 else 0)) for i in range(5)]
        F.garland(R, .045, 30, True, 6)
        for p, rz in [(P[i], 90) for i in range(0, n * 2 + 1, 2)] + [(Q[i], -90) for i in range(0, 9, 2)]:
            with at(p, rz=rz):
                ribbon_bow((0, -.055, .0), .085)


def ribbon_bow(c, s):
    """A tied bow of velvet ribbon: two loops, two tails, a knot; faces -y."""
    cx, cy, cz = c
    def band(pts, w):
        P = smooth_path(pts, 6)
        v, f = [], []
        for p in P:
            v += [(p.x, p.y - w * 0, p.z - w / 2), (p.x, p.y, p.z + w / 2)]
        for i in range(len(P) - 1):
            f += [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), (2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i)]
        add(v, f, 'ribbonred', [[(v[j][0] * 8, v[j][2] * 8) for j in q] for q in f], True, closed=False)
    for k in (-1, 1):
        band([(cx, cy, cz), (cx + k * s * .55, cy - s * .30, cz + s * .30), (cx + k * s * 1.05, cy - s * .12, cz + s * .16), (cx + k * s * .60, cy + s * .10, cz - s * .02), (cx, cy + .004, cz)], s * .42)
        P = smooth_path([(cx + k * .004, cy - .004, cz), (cx + k * s * .30, cy - s * .10, cz - s * .55), (cx + k * s * .42, cy - s * .04, cz - s * 1.35)], 6)
        v, f = [], []
        for i, p in enumerate(P):
            w = s * (.14 + .14 * i / len(P))
            v += [(p.x - w, p.y, p.z + k * w * .3), (p.x + w, p.y, p.z - k * w * .3)]
        for i in range(len(P) - 1):
            f += [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2), (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)]
        add(v, f, 'ribbonred', [[(v[j][0] * 8, v[j][2] * 8) for j in q] for q in f], True, closed=False)
    puff((cx, cy - s * .06, cz), (s * .34, s * .26, s * .40), 'ribbonred', .7, 12, 8)


def fireplace():
    xc, y = -4.21, 8.60
    with Obj('Fireplace', col='M', bevel=.005):
        for s in (-1, 1):
            x0, x1 = sorted((xc + s * .56, xc + s * .86))
            b2(x0, x1, y - .16, y, 0, 1.14, 'trim')
            b2(x0 + .05, x1 - .05, y - .172, y - .15, .20, 1.02, 'trim')
            b2(x0 - .015, x1 + .015, y - .18, y, 0, .16, 'trim')
            b2(*sorted((xc + s * .46, xc + s * .565)), y - .12, y, 0, .87, 'hearthbrick')
        b2(xc - .565, xc + .565, y - .12, y, .765, .87, 'hearthbrick')
        b2(xc - .86, xc + .86, y - .16, y, .87, 1.14, 'trim')
        b2(xc - .48, xc + .48, y - .172, y - .15, .92, 1.08, 'trim')
        for k in range(26):
            b2(xc - .85 + k * .066, xc - .85 + k * .066 + .036, y - .20, y - .14, 1.10, 1.14, 'trim')
        b2(xc - .93, xc + .93, y - .235, y, 1.14, 1.175, 'trim')
        b2(xc - .97, xc + .97, y - .27, y, 1.175, 1.215, 'trim')
        b2(xc - .95, xc + .95, y - .55, y + .0, 0, .035, 'hearthbrick')
        for a in ((xc - .52, xc - .46, y, y + .55), (xc + .46, xc + .52, y, y + .55), (xc - .5, xc + .5, y + .5, y + .58)):
            b2(*a, 0, .9, 'coal')
        b2(xc - .5, xc + .5, y, y + .56, .83, .9, 'coal')
        b2(xc - .5, xc + .5, y, y + .56, -.02, .03, 'hearthbrick')
    with Obj('Fire_logs'):
        for dy, z, r in ((.18, .14, .055), (.36, .14, .06), (.27, .23, .05)):
            cyl((xc - .27, y + dy, z), (xc + .27, y + dy + .03, z + .02), r, 'bark', 12)
        for i in range(24):
            ball((xc + rnd.uniform(-.3, .3), y + rnd.uniform(.12, .42), .05 + rnd.uniform(0, .025)), rnd.uniform(.02, .04), 'ember' if i % 3 else 'coal', 6, 5)
        for s in (-1, 1):
            tube(smooth_path([(xc + s * .3, y + .06, .04), (xc + s * .3, y + .06, .3), (xc + s * .3, y + .02, .36)]), .012, 'brass', 8)
            ball((xc + s * .3, y + .02, .38), .03, 'brass', 12, 8)
    with Obj('Mantel'):
        F.garland([(xc - 1.02, y - .2, .95), (xc - .97, y - .17, 1.24), (xc - .45, y - .13, 1.25), (xc, y - .15, 1.25), (xc + .45, y - .13, 1.25), (xc + .97, y - .17, 1.24), (xc + 1.02, y - .2, .95)], .05, 30, True, 6)
    mark('Mark_Fire', (xc, y + .24, .12))


def cabinets():
    with Obj('Laundry_chute', bevel=.002):
        x0, x1, y0, y1 = CHASE
        for a in ((x0, x0 + .01, y0, y1), (x1 - .01, x1, y0, y1), (x0, x1, y0, y0 + .01), (x0, x1, y1 - .01, y1)):
            b2(*a, B + 1.55, F1 + .62, 'steel')
        b2(x0 - .02, x1 + .02, y0 - .02, y1 + .02, B + 1.50, B + 1.56, 'steel')
        for z in (BC, -.05):
            b2(x0 - .03, x1 + .03, y0 - .03, y1 + .03, z - .01, z + .03, 'steel')
    with Obj('Hatch', (6.85, 7.20, F1 + 1.14), raw=True, bevel=.002):
        b2(-.20, .20, -.02, .02, -.43, 0, 'white')
        b2(-.15, .15, -.03, .0, -.38, -.05, 'white')
        ball((0, -.045, -.36), .018, 'brass', 12, 8)
    with Obj('Hatch_low', bevel=.002):
        b2(6.65, 7.05, 7.96, 8.0, .86, 1.26, 'white')
        ball((6.85, 8.02, .95), .018, 'brass', 12, 8)
    cx, cy = (CHASE[0] + CHASE[1]) / 2, (CHASE[2] + CHASE[3]) / 2
    path = smooth_path([(6.85, 6.95, F1 + 1.0), (6.85, 7.3, F1 + .92), (cx, cy, F1 + .45), (cx, cy, 1.2), (cx, cy, -1.0), (cx, cy - .05, B + 1.2), (cx, cy - .3, B + .72)], 5)
    for i, p in enumerate(path):
        mark(f'Path_{i:02d}', tuple(p))
    mark('Mark_ChuteIn', (7.25, 6.4, F1))
    mark('Mark_ChuteOut', (6.85, 6.55, B))


def toy_border():
    """The strip of toys under the ceiling of the boys' room."""
    x0, x1, y0, y1, z0, z1, e, u = 1.857, 6.429, .2, 2.85, F1 + 2.44, F1 + 2.60, .003, 0
    c = [(x0 + e, y0 + e), (x0 + e, y1 - e), (x1 - e, y1 - e), (x1 - e, y0 + e), (x0 + e, y0 + e)]
    with Obj('Toyborder', raw=True):
        for a, b in zip(c, c[1:]):
            v = u + math.dist(a, b) / 1.2
            quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'toyborder', ((u, 0), (v, 0), (v, 1), (u, 1)))
            u = v


def breakfast_beams():
    with Obj('Breakfastbeams', bevel=.006):
        for y in (6.95, 8.05, 9.65, 10.75):
            b2(1.857 if y < 7.6 or y > 11 else 2.95, 6.429, y - .07, y + .07, C0 - .15, C0 + .01, 'oldwood')


def basement():
    with Obj('Beams', bevel=.004):
        for y in (3.4, 5.0, 6.6, 8.2, 9.8, 11.2):
            b2(1.86 if not 7.6 < y < 10.7 else 2.9, 10.2, y - .08, y + .08, BC - .20, BC + .01, 'oldwood')
        for y in (12.6, 14.0):
            b2(5.33, 10.2, y - .08, y + .08, BC - .20, BC + .01, 'oldwood')
    for i, (x, y) in enumerate(((5.0, 7.4), (8.3, 7.4), (7.6, 11.6))):
        with Obj(f'Post{i}', (x, y, B), col='B'):
            b2(-.08, .08, -.08, .08, 0, BC - B - .2, 'oldwood')
    with Obj('Ducts', sharp=50):            # the furnace's arms, along the ceiling into every wall
        fx, fy, zc = 4.75, 5.05, BC - .26
        for ex, ey, rr in ((2.1, 6.6, .13), (2.0, 4.1, .11), (3.2, 2.6, .12), (6.3, 2.6, .12), (7.9, 3.9, .14), (8.2, 6.2, .13), (4.9, 8.6, .12)):
            dx, dy = ex - fx, ey - fy
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            line = smooth_path([(fx + ux * .30, fy + uy * .30, zc - .52), (fx + ux * .50, fy + uy * .50, zc - .26), (fx + ux * .85, fy + uy * .85, zc - .06), (fx + dx * .6 - uy * .12, fy + dy * .6 + ux * .12, zc), (ex, ey, zc), (ex + ux * .12, ey + uy * .12, zc + .10), (ex + ux * .16, ey + uy * .16, BC + .02)], 6)
            tube(line, rr, 'iron', 20)
            for t in (.30, .52, .74):
                j = int(t * (len(line) - 1))
                a, b = Vector(line[j]), Vector(line[j + 1])
                c = (b - a).normalized() * .025
                cyl(tuple(a - c), tuple(a + c), rr + .008, 'iron', 20)
    mark('L_furnace', (4.75, 6.1, B + .5))


def lamps():
    def bowl(x, y, z, drop, r):
        cyl((x, y, z), (x, y, z - .025), .07, 'lampbrass', 24)
        cyl((x, y, z), (x, y, z - drop), .008, 'lampbrass', 8)
        lathe((x, y, z - drop - .1), corner.round_prof([(0, 0), (r * .6, .01), (r, .08), (r * .97, .1), (.03, .11), (0, .11)]), 'lampshade', 36)
        lathe((x, y, z - drop - .02), [(r * 1.02, 0), (r * 1.02, .015), (.03, .05), (0, .05)], 'lampbrass', 32)
    def arms(x, y, z, drop, r):
        cyl((x, y, z), (x, y, z - .025), .07, 'lampbrass', 24)
        cyl((x, y, z), (x, y, z - drop), .008, 'lampbrass', 8)
        for i in range(8):
            a = i * math.pi / 4
            X, Y = x + r * 1.5 * math.cos(a), y + r * 1.5 * math.sin(a)
            tube(smooth_path([(x, y, z - drop), (x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), z - drop - .16), (X, Y, z - drop - .04)]), .009, 'lampbrass', 10)
            lathe((X, Y, z - drop - .04), [(.045, 0), (.02, .015), (.014, .02), (.014, .11), (0, .11)], 'icing', 14)
            ball((X, Y, z - drop + .10), (.014, .014, .032), 'lampshade', 10, 8)
        ball((x, y, z - drop - .02), .06, 'lampbrass', 16, 12)
    with Obj('Lamps'):
        for x, y, z, d, r in ((.6, 3.0, C0, .10, .19), (0, .77, C0, .06, .15), (0, 6.2, C1, .55, .20), (-5.2, 3.5, C1, .1, .16), (4.6, 3.5, C1, .1, .16), (3.3, 9.6, C1, .1, .15), (8.4, 4.4, C0, .1, .2), (8.1, 8.9, C0, .1, .2), (7.2, 14.2, C0, .1, .2), (0, 9.33, 2.36, .02, .13),
                              (-4.1, 1.5, C1, .1, .2), (-8.4, 2.8, C1, .1, .2), (.3, 1.6, C1, .1, .17), (4.1, 1.5, C1, .1, .2), (8.4, 3.1, C1, .1, .2), (8.4, 6.6, C1, .1, .17), (5.16, 6.4, C1, .1, .18), (-4.1, 6.9, C1, .1, .2), (0, 4.4, 8.45, .15, .2), (-8.4, 3.6, C0, .1, .2)):
            bowl(x, y, z, d, r)
        arms(4.14, 3.75, C0, .72, .32)
        for x, y in ((3.6, 8.9), (8.9, 4.4), (7.6, 13.2)):
            cyl((x, y, BC), (x, y, BC - .30), .006, 'black', 6)
            cyl((x, y, BC - .38), (x, y, BC - .30), .022, 'black', 16, .016)
            tube([(x + .022, y, BC - .35), (x + .03, y, BC - .40), (x + .03, y, BC - .62)], .0012, 'brass', 4)
            ball((x + .03, y, BC - .63), .006, 'brass', 8, 6)
            lathe((x, y, BC - .47), [(0, 0), (.018, .004), (.029, .02), (.031, .034), (.024, .058), (.014, .078), (.013, .092), (0, .092)], 'lampshade', 20)


# ================================================================ outside
def porch():
    ring = [(1.05 * math.cos(a), 1.05 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]]
    zs = 2.34
    with Obj('Porch', col='M', bevel=.008):
        b2(-2.6, 2.6, -1.75, 0, -.9, -.02, 'brick', 'limestone')
        b2(-2.68, 2.68, -1.83, -1.70, -.10, -.02, 'limestone')
        for s in (-1, 1):                                   # low brick walls beside the steps
            b2(*sorted((s * .98, s * 2.6)), -1.75, -1.53, -.02, .34, 'brick')
            b2(*sorted((s * 2.38, s * 2.6)), -1.53, 0, -.02, .34, 'brick')
            b2(*sorted((s * .94, s * 2.66)), -1.80, -1.48, .34, .41, 'limestone')
            b2(*sorted((s * 2.33, s * 2.66)), -1.48, 0, .34, .41, 'limestone')
        b2(6.0, 7.5, 15.55, 16.75, -.9, -.02, 'limestone')
        b2(-.55, .55, -.02, .24, -.12, -.003, 'limestone')     # sills under the outside doors
        b2(6.25, 7.25, 15.30, 15.58, -.12, -.003, 'limestone')
    with Obj('Porchsteps', bevel=.008):
        for y0, y1, zt in ((-2.08, -1.75, -.15), (-3.35, -2.08, -.285), (-3.68, -3.35, -.417)):        # two short flights with a landing between them
            b2(-1.06, 1.06, y0, y1, -.9, zt, 'limestone')
        for i in range(2):
            b2(6.1, 7.4, 16.75 + i * .35, 17.10 + i * .35, -.9, -.2 - i * .18, 'limestone')
    with Obj('Front1', col='R'):
        prism([(-1.0, -1.75, -.02), (-1.0, -2.42, -.285), (-1.0, -2.42, -.9), (-1.0, -1.75, -.9)], (2.0, 0, 0), 'black')
    with Obj('Front2', col='R'):
        prism([(-1.0, -2.40, -.285), (-1.0, -3.35, -.285), (-1.0, -4.02, GZ - .005), (-1.0, -4.02, -.9), (-1.0, -2.40, -.9)], (2.0, 0, 0), 'black')
    with Obj('Front_rails', sharp=50):                       # black iron up both sides to the hood
        for s in (-1, 1):
            X = s * 1.0
            line = [(X, -3.62, GZ + .98), (X, -3.32, -.285 + .92), (X, -2.12, -.285 + .92), (X, -1.70, -.02 + .92), (X, -1.42, -.02 + .92)]
            tube([(X, -3.80, GZ + .84), (X, -3.78, GZ + .93)] + line, .019, 'iron', 10)
            tube([(p[0], p[1], p[2] - .74) for p in line], .009, 'iron', 8)
            for a, b in zip(line, line[1:]):
                a, b = Vector(a), Vector(b)
                m = max(1, round(abs(b.y - a.y) / .115))
                for i in range(m):
                    p = a.lerp(b, (i + .5) / m)
                    cyl((X, p.y, p.z - .74), (X, p.y, p.z), .0065, 'iron', 6)
            for y, zf, zt in ((-3.62, GZ, GZ + .98), (-2.12, -.285, -.285 + .92), (-1.70, -.02, .90)):
                cyl((X, y, zf - .05), (X, y, zt), .014, 'iron', 8)
    for s in (-1, 1):
        with Obj(f'FrontrailX{s}', col='X'):
            b2(s * 1.02 - .02, s * 1.02 + .02, -3.7, -1.42, -.9, .9, 'black')
    for nm, x0, x1, y, s in (('Kitchen', 6.1, 7.4, 16.75, 1),):
        with Obj(nm, col='R'):
            prism([(x0, y, -.02), (x0, y + s * 1.05, GZ - .02), (x0, y + s * 1.05, -.8), (x0, y, -.8)], (x1 - x0, 0, 0), 'black')
    for s in (-1, 1):
        with Obj(f'Column{s}', (s * .97, -1.05, -.02), col='N', sharp=50):
            b2(-.12, .12, -.12, .12, 0, .10, 'white')
            lathe((0, 0, .10), corner.round_prof([(.115, 0), (.118, .02), (.10, .05), (.088, .07), (.092, .8), (.078, 1.98), (.082, 2.0), (.095, 2.02), (.10, 2.05), (.10, 2.08)]), 'white', 28)
            b2(-.12, .12, -.12, .12, 2.18, 2.26, 'white')
        with Obj(f'ColumnX{s}', col='X'):
            b2(s * .97 - .1, s * .97 + .1, -1.15, -.95, 0, 2.2, 'black')
        with Obj(f'Pilaster{s}'):
            b2(s * .97 - .11, s * .97 + .11, -.05, 0, 0, 2.24, 'white')
            b2(*sorted((s * .5, s * 1.08)), -.04, 0, 2.13, 2.24, 'white')
    with Obj('Hood', sharp=40):
        for s in (-1, 1):
            b2(*sorted((s * .82, s * 1.14)), -1.22, 0, zs - .10, zs, 'white')
        o = [(x * 1.12, z * 1.12) for x, z in ring]
        i_ = [(x * .84, z * .84) for x, z in ring]
        prism([(x, -1.24, zs + z) for x, z in o] + [(x, -1.24, zs + z) for x, z in reversed(i_)], (0, .10, 0), 'white')
        prism([(x * 1.04, -1.27, zs + z * 1.04) for x, z in o] + [(x * 1.0, -1.27, zs + z * 1.0) for x, z in reversed(o)], (0, .06, 0), 'white')
        prism([(x, -1.15, zs + z) for x, z in o] + [(x * .97, -1.15, zs + z * .97) for x, z in reversed(o)], (0, 1.15, 0), 'shingle')
        n = len(i_)                                          # the lit vault
        v = [(x, y, zs + z) for y in (-1.15, 0) for x, z in i_]
        f = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]
        add(v, f, 'white', [[(p % n * .1, p // n) for p in q] for q in f], True, closed=False)
        prism([(x, -.03, zs + z) for x, z in i_], (0, .03, 0), 'white')
        b2(-1.0, 1.0, -.08, 0, zs - .10, zs, 'white')
        lathe((0, -.55, zs + .28), [(0, 0), (.075, .0), (.105, .22), (.10, .24), (0, .24)], 'lampshade', 6, False)
        lathe((0, -.55, zs + .50), [(.125, 0), (.10, .03), (.03, .11), (0, .12)], 'iron', 6, False)
        lathe((0, -.55, zs + .25), [(0, 0), (.05, .0), (.09, .03), (0, .03)], 'iron', 6, False)
        cyl((0, -.55, zs + .62), (0, -.55, zs + .88), .008, 'iron', 8)
    mark('L_porch_front', (0, -.55, zs + .38))
    with Obj('Trimbands', sharp=20):
        ribbon_ring(OUT0, .05, 0, -.95, -.05, 'stone')
        for x in (-6.60, 6.60):
            tube([(x, -.09, 5.9), (x, -.09, GZ)], .045, 'white', 14)


def garage():
    x0, x1, y0, y1 = GARAGE
    xc, z, H = (x0 + x1) / 2, GZ + .02, 2.62
    w, h, p = 2.74, 2.13, .55
    c = (w + p) / 2
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ops = {0: [dict(at=xc - c, w=w, z0=0, z1=h, kind='none'), dict(at=xc + c, w=w, z0=0, z1=h, kind='none')], 1: [door(19.0, .9, 2.0, 'garage')], 2: [], 3: []}
    spans = {0: (x0, x1), 1: (y0, y1), 2: (x1, x0), 3: (y1, y0)}
    pk = lambda e: H + (e + 3.65) * .5
    with Obj('Garage', col='M', sharp=20):
        outside(out, {i: ([(*spans[i], 'garage')], ops[i]) for i in range(4)}, z, H, H)
        for y, d in ((y0, .2), (y1 - .2, .2)):
            prism([(x0, y, z + H), (x1, y, z + H), (xc, y, z + pk(0))], (0, d, 0), 'brick')
        b2(x0, x1, y0, y1, GZ - .3, z, 'concrete')
        b2(x0 + .2, x1 - .2, y0 + .2, y1 - .2, z + H - .05, z + H, 'plaster')
    with Obj('Garage_trim', bevel=.004, sharp=30):
        for s in (-1, 1):
            e = 4.05
            q = [(xc, z + pk(0) + .03), (xc + s * e, z + pk(-e) + .03), (xc + s * e, z + pk(-e) + .13), (xc, z + pk(0) + .13)]
            prism([(a, y0 - .3, b) for a, b in q], (0, y1 - y0 + .6, 0), 'shingle')
            for y in (y0 - .34, y1 + .28):
                prism([(a, y, b - .06 if k in (0, 1) else b + .02) for k, (a, b) in enumerate(q)], (0, .06, 0), 'white')
            prism([(xc, y0 - .3, z + pk(0) - .01), (xc + s * e, y0 - .3, z + pk(-e) - .01), (xc + s * e, y0 - .3, z + pk(-e) + .025), (xc, y0 - .3, z + pk(0) + .025)], (0, .3, 0), 'white')
            a = xc + s * c
            for q in (a - w / 2, a + w / 2 - .06):
                b2(q, q + .06, y0 - .02, y0 + .14, z, z + h, 'white')
            b2(a - w / 2, a + w / 2, y0 - .02, y0 + .14, z + h - .07, z + h, 'white')
            n = 38
            for i in range(n):                                # soldier course
                u = a - w / 2 - .1 + (w + .2) * (i + .5) / n
                if abs(u - a) > .14:
                    box((u, y0 - .004, z + h + .12), ((w + .2) / n - .010, .03, .215), 'softbrick')
            prism([(a - .10, y0 - .05, z + h), (a + .10, y0 - .05, z + h), (a + .15, y0 - .05, z + h + .34), (a - .15, y0 - .05, z + h + .34)], (0, .12, 0), 'limestone')
            b2(a - w / 2 + .05, a + w / 2 - .05, y0 + .35, y0 + 2.45, z + h + .02, z + h + .07, 'white')      # door, up under the ceiling
            for q in (a - w / 2 + .03, a + w / 2 - .06):
                b2(q, q + .03, y0 + .15, y0 + 2.6, z + h - .03, z + h, 'steel')
        cy, cz = y0, z + H + .85
        with at((xc, cy - .001, cz), rx=90):
            lathe((0, 0, 0), [(.42, 0), (.42, .05), (.34, .05), (.34, .02), (0, .02)], 'limestone', 40)
            lathe((0, 0, 0), [(.09, .02), (.09, .05), (0, .05)], 'limestone', 24)
            for i in range(6):
                box((.21 * math.cos(i * math.pi / 3 + .52), .21 * math.sin(i * math.pi / 3 + .52), .03), (.28, .045, .03), 'limestone', r=(0, 0, i * 60 + 30))
            lathe((0, 0, 0), [(.335, .021), (0, .021)], 'black', 32)
        for s in (-1, 1):
            b2(xc - .09, xc + .09, y0 - .05, y0 + .05, cz + s * .50 - .09, cz + s * .50 + .09, 'limestone')
        ball((xc + c, y0 + .05, z + h - .12), .035, 'redlamp', 12, 8)


def treehouse():
    tx, ty = ZIP['tree']
    z = GZ + ZIP['deck']
    with Obj('Bigtree', (tx, ty + 2.1, GZ - .3), sharp=60):
        bare(12.5, .44, 5, .50)
    with Obj('BigtreeX', col='X'):
        b2(tx - .4, tx + .4, ty + 1.75, ty + 2.5, -1, 8, 'black')
    with Obj('Treedeck', col='M', bevel=.004):
        n = 14
        for i in range(n):
            y = ty - 1.6 + 3.3 * i / n
            b2(tx - 1.7, tx + 1.7, y + .006, y + 3.3 / n - .006, z - .035, z + rnd.uniform(-.003, .003), 'oldwood')
        b2(tx - 1.7, tx + 1.7, ty - 1.6, ty + 1.7, z - .06, z - .036, 'oldwood')
        for y in (ty - 1.45, ty + .1, ty + 1.5):
            b2(tx - 1.75, tx + 1.75, y - .06, y + .06, z - .22, z - .05, 'oldwood')
        for x in (tx - 1.55, tx + 1.55):
            b2(x - .06, x + .06, ty - 1.6, ty + 1.7, z - .38, z - .22, 'oldwood')
            cyl((x, ty - 1.45, GZ - .4), (x, ty - 1.45, z - .3), .10, 'bark', 12)
            cyl((x * .4 + tx * .6, ty + 1.95, z - 1.8), (x, ty + .7, z - .3), .07, 'bark', 10)
        # the hut: boards, a door hole and a window to the house
        x0, x1, y0, y1, h = tx - 1.5, tx + 1.5, ty + .0, ty + 1.6, 1.95
        def boards(a, b, skip=()):
            a, b = Vector(a), Vector(b)
            L = (b - a).length
            m = round(L / .16)
            for i in range(m):
                c = a.lerp(b, (i + .5) / m)
                u = (i + .5) / m * L
                lo, hi = 0, h + rnd.uniform(-.05, .08)
                segs = [(lo, hi)]
                for s0, s1, k0, k1 in skip:
                    if s0 < u < s1:
                        segs = [(p, q) for p, q in ((0, k0), (k1, hi)) if q - p > .05]
                for p, q in segs:
                    box((c.x, c.y, z + (p + q) / 2), (.145, .025, q - p) if abs(b.x - a.x) > .1 else (.025, .145, q - p), 'oldwood')
        boards((x0, y0), (x1, y0), ((.35, 1.15, 0, 1.78), (1.75, 2.6, .95, 1.55)))
        boards((x0, y0), (x0, y1), ((.45, 1.1, .95, 1.5),))
        boards((x1, y0), (x1, y1), ((.45, 1.1, .95, 1.5),))
        boards((x0, y1), (x1, y1))
        prism([(x0 - .25, y0 - .3, z + 1.98), (x0 - .25, y1 + .15, z + 1.86), (x0 - .25, y1 + .15, z + 1.93), (x0 - .25, y0 - .3, z + 2.06)], (x1 - x0 + .5, 0, 0), 'oldwood')
        puff((tx, (y0 + y1) / 2, z + 2.05), (x1 - x0 + .5, y1 - y0 + .4, .2), 'snow', .4)
    gap = (tx - 1.35, tx - .60)                             # where the ladder hangs, front left
    with Obj('Netting', sharp=60):
        posts = [(tx - 1.65, ty - 1.55), (gap[1], ty - 1.55), (tx + .55, ty - 1.55), (tx + 1.65, ty - 1.55), (tx + 1.65, ty - .05), (tx - 1.65, ty - .05)]
        for x, y in posts:
            cyl((x, y, z - .2), (x, y, z + 1.0), .035, 'bark', 8)
        for a, b in ((posts[1], posts[2]), (posts[2], posts[3]), (posts[3], posts[4]), (posts[5], posts[0])):
            a, b = Vector(a), Vector(b)
            if a.y == b.y and a.x < tx + .5 and False:
                continue
            for zz in (.08, .95):
                cyl((*a, z + zz), (*b, z + zz), .012, 'rope', 6)
            L = (b - a).length
            m = round(L / .12)
            for i in range(-7, m):
                for s in (0, 1):
                    p0, p1 = i / m, (i + 7) / m
                    c0, c1 = max(p0, 0), min(p1, 1)
                    if c1 <= c0:
                        continue
                    h0, h1 = .08 + .87 * (c0 - p0) / (p1 - p0), .08 + .87 * (c1 - p0) / (p1 - p0)
                    if s:
                        h0, h1 = 1.03 - h0, 1.03 - h1
                    q0, q1 = a.lerp(b, c0), a.lerp(b, c1)
                    cyl((q0.x, q0.y, z + h0), (q1.x, q1.y, z + h1), .0045, 'rope', 4)
        # rope ladder
        for x in (gap[0] + .12, gap[1] - .15):
            tube([(x, ty - 1.66, z + .9), (x, ty - 1.72, z), (x, ty - 1.80, GZ + .15)], .014, 'rope', 8)
        for i in range(10):
            y = ty - 1.79 + .07 * i / 10
            cyl((gap[0] + .09, y, GZ + .4 + i * .31), (gap[1] - .12, y, GZ + .4 + i * .31), .02, 'bark', 8)
        lathe((tx + .9, ty - .16, z + 1.45), [(.07, 0), (.08, .02), (.06, .18), (.075, .2), (.02, .25), (0, .25)], 'lampshade', 14)
        cyl((tx + .9, ty - .16, z + 1.7), (tx + .9, ty - .02, z + 1.82), .008, 'iron', 6)
        tube([(tx + .9, ty - .16, z + 1.72), (tx + .9, ty - .02, z + 1.86)], .008, 'iron', 6)
    mark('L_treehouse', (tx + .9, ty - .3, z + 1.5))
    for i, c in enumerate(((gap[1] - .02, tx + .35, ty - 1.62, ty - 1.52), (tx + .35, tx + 1.7, ty - 1.62, ty - 1.52), (tx + 1.62, tx + 1.72, ty - 1.6, ty + .05), (tx - 1.72, tx - 1.62, ty - 1.6, ty + .05), (tx - 1.7, gap[1], ty - 1.66, ty - 1.58))):
        with Obj(f'Net{i}', col='X'):
            b2(*c, z, z + 1.05, 'black')
    # the line
    a, b = Vector((ZIP['x'], 8.36, A + 2.32)), Vector((tx + .1, ty - .1, z + 2.35))
    P = [a.lerp(b, i / 24) - Vector((0, 0, .55 * math.sin(math.pi * i / 24))) for i in range(25)]
    with Obj('Zipline'):
        tube(P, .010, 'rope', 6)
        cyl((tx + .1, ty - .1, z + 1.9), (tx + .1, ty - .1, z + 2.55), .05, 'bark', 10)
        cyl((ZIP['x'], 8.30, A + 2.32), (ZIP['x'], 8.62, A + 2.32), .03, 'iron', 10)
    with Obj('Handlebar', tuple(P[1]), raw=True):              # an old bicycle handlebar over the rope
        tube(smooth_path([(-.30, 0, -.20), (-.27, 0, -.20), (-.16, 0, -.19), (-.06, 0, -.10), (0, 0, -.045), (.06, 0, -.10), (.16, 0, -.19), (.27, 0, -.20), (.30, 0, -.20)], 5), .012, 'chrome', 12)
        for s in (-1, 1):
            cyl((s * .20, 0, -.20), (s * .31, 0, -.20), .017, 'rubber', 14)
        for y in (-.05, .05):
            with at((0, y, -.004), ry=90):
                lathe((0, 0, -.012), [(.02, 0), (.026, .002), (.018, .012), (.026, .022), (.02, .024)], 'steel', 18)
        b2(-.016, -.012, -.08, .08, -.06, .03, 'steel'), b2(.012, .016, -.08, .08, -.06, .03, 'steel')
    for i, p in enumerate(P):
        mark(f'Zip_{i:02d}', tuple(p))
    mark('Mark_ZipStart', (ZIP['x'], 7.7, A))
    mark('Mark_ZipEnd', (tx + .1, ty - .75, z))
    mark('Mark_LadderTop', ((gap[0] + gap[1]) / 2, ty - 1.15, z))
    mark('Mark_LadderFoot', ((gap[0] + gap[1]) / 2, ty - 2.45, GZ))


WALK = [(0, -4.5), (-.5, -5.4), (-2.8, -7.2), (-6.6, -8.8), (-11.6, -9.6)]


def way(p, pts):
    d = 99
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        vx, vy = bx - ax, by - ay
        t = max(0, min(1, ((p[0] - ax) * vx + (p[1] - ay) * vy) / (vx * vx + vy * vy)))
        d = min(d, math.hypot(p[0] - ax - vx * t, p[1] - ay - vy * t))
    return d


def smoothstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


WALK_S = [(p.x, p.y) for p in smooth_path([(x, y, 0) for x, y in WALK], 6)]


def height(x, y):
    """Snow. Paved ways are dug free; trodden ones only sink in."""
    lump = .07 * math.sin(x * .43 + 1.3) * math.cos(y * .37) + .045 * math.sin(x * 1.1 + y * .8) + .02 * math.sin(x * 2.3 - y * 1.9)
    z = GZ + .14 + lump
    drive = max(DRIVE[0] - x, x - DRIVE[1], y - GARAGE[2], 0) if y < GARAGE[2] + 1 else 9
    walk = way((x, y), WALK_S) - .62
    street = max(0, y + 16.5)
    d = min(drive, walk, street)
    bank = .20 * math.exp(-((min(drive, street) - .75) / .4) ** 2) + .10 * math.exp(-((walk - .5) / .28) ** 2)
    if walk < .3 or drive < .2 and y < -8 or street < .3:
        bank *= .2
    trod = min(way((x, y), [(6.75, 17.2), (6.4, 19.2), (-3.0, 25.5), (-5.4, 28.8)]), way((x, y), [(6.4, 19.2), (-9.0, 19.0), (-10.6, 19.0)]), way((x, y), [(6.4, 19.2), (8.7, 19.0)]))
    z += bank
    z -= .10 * (1 - smoothstep(.35, .8, trod))
    z = GZ - .07 + (z - GZ + .07) * smoothstep(-.02, .32, d)
    if x < GARAGE[1] + .3 and x > GARAGE[0] - .3 and y > GARAGE[2] - .2 and y < GARAGE[3] + .3:
        z = min(z, GZ - .05)
    r = max(0, math.hypot(x * .8, y - 6) - 42)
    if y < -23.5:
        z += .1 * smoothstep(-23.5, -25, -y * -1)
    return z + r * .10


def inside_poly(p, poly):
    c = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i - 1], poly[i]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
            c = not c
    return c


YARD = (-21, 15, -23.4, 37)


def garden():
    def land(name, x0, x1, y0, y1, s, skip, col):
        nx, ny = round((x1 - x0) / s), round((y1 - y0) / s)
        k = tl('snow')
        with Obj(name, col=col, sharp=80):
            idx, v, f, uv = {}, [], [], []
            def vi(i, j):
                if (i, j) not in idx:
                    x, y = x0 + i * s, y0 + j * s
                    idx[i, j] = len(v)
                    v.append((x, y, height(x, y)))
                return idx[i, j]
            for i in range(nx):
                for j in range(ny):
                    if skip(x0 + (i + .5) * s, y0 + (j + .5) * s):
                        continue
                    q = (vi(i, j), vi(i + 1, j), vi(i + 1, j + 1), vi(i, j + 1))
                    f.append(q)
                    uv.append([(v[a][0] * k, v[a][1] * k) for a in q])
            add(v, f, 'snow', uv, True, closed=False)
    pit = lambda x, y: AREA['x0'] - .15 < x < AREA['x1'] + .15 and 15.4 < y < AREA['y1'] + .1
    X0, X1, Y0, Y1 = YARD
    land('Lawn', X0, X1, Y0, Y1, .3, lambda x, y: inside_poly((x, y), OUT0) or pit(x, y), 'M')
    land('Hills', -91, 90, -93.4, 97, 2., lambda x, y: X0 + .5 < x < X1 - .5 and Y0 + 1 < y < Y1 - .5, 'N')
    with Obj('Paving', col='M', sharp=60):
        b2(DRIVE[0], DRIVE[1], -16.6, GARAGE[2], GZ - .2, GZ, 'asphalt')
        b2(-60, 60, -23.4, -16.5, GZ - .2, GZ - .015, 'asphalt')
        L, R, u = [], [], [0]
        for i, p in enumerate(WALK_S):
            a, b = Vector(WALK_S[max(i - 1, 0)]), Vector(WALK_S[min(i + 1, len(WALK_S) - 1)])
            n = (b - a).normalized()
            n = Vector((-n.y, n.x)) * .62
            L.append((p[0] + n.x, p[1] + n.y, GZ + .004)), R.append((p[0] - n.x, p[1] - n.y, GZ + .004))
            u.append(u[-1] + (b - a).length / 2)
        for i in range(len(L) - 1):
            v = [R[i + 1], R[i], L[i], L[i + 1]]
            quad(v if (Vector(v[1]) - Vector(v[0])).cross(Vector(v[2]) - Vector(v[0])).z > 0 else v[::-1], 'asphalt', [(p[0] * .4, p[1] * .4) for p in v])
        b2(-1.0, 1.0, -4.7, -3.6, GZ - .1, GZ + .003, 'asphalt')
    with Obj('Snowskirt', sharp=80):
        a = offset(OUT0, -.42)
        q = offset(OUT0, .05)
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            mid = (Vector(a[i]) + Vector(a[j])) / 2
            if pit(*mid) or i in (0, 4):
                continue
            quad([(*a[i], GZ + .0), (*a[j], GZ + .0), (*q[j], GZ + .26), (*q[i], GZ + .26)], 'snow', [(0, 0), (3, 0), (3, .3), (0, .3)])
        for x0, x1 in ((-6.7, -2.65), (2.65, 6.7)):
            quad([(x0, -.42, GZ), (x1, -.42, GZ), (x1, .05, GZ + .26), (x0, .05, GZ + .26)], 'snow', [(0, 0), (1, 0), (1, .2), (0, .2)])
        for x0, x1 in ((5.0, 5.98), (7.52, 7.98), (9.3, 10.5)):
            quad([(x1, 15.97, GZ), (x0, 15.97, GZ), (x0, 15.5, GZ + .26), (x1, 15.5, GZ + .26)], 'snow', [(0, 0), (1, 0), (1, .2), (0, .2)])
    # outside steps down to the basement
    e = AREA
    with Obj('Areaway', col='M', bevel=.006):
        for x0, x1 in ((e['x0'] - .2, e['x0']), (e['x1'], e['x1'] + .2)):
            b2(x0, x1, 15.55, e['y1'], B - .2, GZ + .30, 'concrete')
        b2(e['x0'], e['x1'], 15.5, 16.4, B - .2, B, 'concrete')
        b2(e['x0'] - .2, e['x1'] + .2, e['y1'], e['y1'] + .2, B, GZ + .03, 'concrete')
        for i in range(1, 10):
            b2(e['x0'], e['x1'], 16.3 + i * .19, e['y1'], B, B + i * .2, 'concrete')
    with Obj('Area', col='R'):
        prism([(e['x0'], 16.17, B), (e['x0'], e['y1'] - .03, GZ + .04), (e['x0'], e['y1'] + .10, GZ + .04), (e['x0'], e['y1'] + .20, GZ + .02), (e['x0'], e['y1'] + .20, B - .2), (e['x0'], 16.17, B - .2)], (e['x1'] - e['x0'], 0, 0), 'black')
    for i, c in enumerate(((e['x0'] - .15, e['x0'] - .05, 15.5, e['y1']), (e['x1'] + .05, e['x1'] + .15, 15.5, e['y1']))):
        with Obj(f'Arearail{i}', bevel=.003):
            for y in (15.7, 16.9, 18.1):
                b2(c[0] + .03, c[0] + .07, y - .02, y + .02, GZ + .3, GZ + 1.2, 'iron')
            b2(c[0] + .02, c[0] + .08, 15.6, 18.2, GZ + 1.16, GZ + 1.20, 'iron')
        with Obj(f'AreaX{i}', col='X'):
            b2(*c, B, GZ + 1.3, 'black')
    # bushes in front of the house; the lights come later
    sh = []
    for i in range(3):
        with Obj(f'Bush{i}', (0, 0, -50), sharp=60) as o:
            bush(.55, .8, i + 40)
        sh.append(o.ob)
    r = random.Random(4)
    spots = [(-1.75 - .95 * i, -1.0 - .15 * (i % 2)) for i in range(1, 6)] + [(1.75 + .95 * i, -1.0 - .15 * (i % 2)) for i in range(1, 6)] + [(-6.9 - .9 * i, .05) for i in range(1, 4)] + [(6.9 + .9 * i, .05) for i in range(1, 4)] + [(-10.95, 1.4 + 1.1 * i) for i in range(6)] + [(GARAGE[0] - .7, 17.6 + i * 1.3) for i in range(5)]
    for i, (x, y) in enumerate(spots):
        k = r.uniform(.8, 1.25)
        copy(sh[i % 3], f'N_Shrub{i}', (x, y, height(x, y) - .06), r.uniform(0, 360), k)
        if i < 22:
            BUSHES.append((x, y, height(x, y) - .06, .55 * k, .8 * k))
    X0, X1, Y0, Y1 = -20.4, 14.4, -22.9, 36.4
    for n, c in (('B0', (X0, X1, Y0 - .5, Y0)), ('B1', (X0 - .5, X0, Y0, Y1)), ('B2', (X1, X1 + .5, Y0, Y1)), ('B3', (X0, X1, Y1, Y1 + .5))):
        with Obj(n, col='X'):
            b2(*c, -2, 7, 'black')
    # woods
    shapes = []
    for i, (h, rr) in enumerate(((11, .19), (13.5, .25), (9, .14))):
        with Obj(f'Bare{i}', (0, 0, -50), sharp=60) as o:
            bare(h, rr, 11 + i, .2, .8)
        shapes.append(o.ob)
    firs = []                               # the evergreens are pack models: data/trees.json, planted by House.cs
    def plant(k, name, x, y, turn, size):
        if k < 3:
            copy(shapes[k], name, (x, y, height(x, y) - .1), turn, size)
        else:
            firs.append([k - 3, round(x, 2), round(height(x, y) - .12, 2), round(-y, 2), round(turn), round(size, 2)])
    with Obj('Trunk_front', (-5.6, -11.5, GZ - .2), sharp=60):
        bare(16, .46, 8, .30)
    with Obj('Tree_right', (7.6, -6.5, GZ - .1), sharp=60):
        bare(6.2, .10, 3, .16, .8)
    near = [(-5.6, -11.5, .6), (7.6, -6.5, .2)]
    for i, (x, y, k) in enumerate(((12, 24, 1), (10.5, 33, 0), (-19.3, 30, 3), (13, 14, 4), (3, 34.6, 2), (-12, 34, 1), (13, 2, 3), (-19.6, 6, 0), (-19.8, -8, 2), (12.5, -11, 1))):
        plant(k, f'N_Tree{i}', x, y, r.uniform(0, 360), r.uniform(.9, 1.1))
        near.append((x, y, .25))
    for i, (x, y, w) in enumerate(near):
        with Obj(f'Trunk{i}', (x, y, GZ), col='X'):
            b2(-w * .8, w * .8, -w * .8, w * .8, -.5, 4, 'black')
    k = 0
    while k < 150:
        x, y = r.uniform(-60, 58), r.uniform(-58, 75)
        if X0 - .6 < x < X1 + .8 and -25 < y < 38 or -25 < y < -15 or (abs(x) < 34 and -36 < y < -24):
            continue
        plant(r.choice((0, 0, 1, 1, 2, 3, 4, 4, 5)), f'N_Far{k}', x, y, r.uniform(0, 360), r.uniform(.8, 1.35))
        k += 1
    json.dump(firs, open(os.path.join(ROOT, 'data', 'trees.json'), 'w'))
    with Obj('Neighbours', sharp=20):
        for x, y, rz, w in ((-24, -33, 12, 11), (3, -36, -5, 13), (27, -33, -14, 10), (31, 4, 90, 11)):
            z = GZ
            with at((x, y, z), rz=rz + 180 if y < -20 else rz + 180):
                b2(-w / 2, w / 2, -3, 3, -1, 5.4, 'brick')
                prism([(-w / 2 - .4, -3.5, 5.3), (-w / 2 - .4, 0, 8), (-w / 2 - .4, 3.5, 5.3)], (w + .8, 0, 0), 'snow')
                for i in range(5):
                    for zz in (1.0, 3.6):
                        if (i + int(zz) + int(w)) % 3:
                            X = -w / 2 + w * (i + .5) / 5
                            b2(X - .5, X + .5, -3.04, -3.0, zz, zz + 1.3, 'litwindow')
                            b2(X - .03, X + .03, -3.07, -3.03, zz, zz + 1.3, 'white')
    with Obj('Lamppost', (-10.2, -13.6, GZ - .1)):
        lathe((0, 0, 0), [(.16, 0), (.16, .15), (.08, .3), (.055, .9), (.045, 3.3), (.07, 3.35), (.10, 3.40), (0, 3.40)], 'iron', 18)
        lathe((0, 0, 3.40), corner.round_prof([(.09, 0), (.18, .10), (.20, .22), (.15, .36), (.05, .44), (0, .45)]), 'lampwhite', 24)
        lathe((0, 0, 3.82), [(.09, 0), (.05, .05), (.02, .12), (0, .13)], 'iron', 14)
    with Obj('LamppostX', col='X'):
        b2(-10.3, -10.1, -13.7, -13.5, -1, 3, 'black')
    mark('L_street_0', (-10.2, -13.6, GZ + 3.5))


def bush(r, h, seed):
    """Clipped round evergreen with snow on its shoulders."""
    q = noise(64, 9, 9, seed)
    def shell(r, z0, z1, mat, k, lo=0.):
        rings = []
        for i in range(11):
            t = lo + (1 - lo) * i / 10
            a = t * math.pi * .5
            R, Z = r * math.cos(a) ** .7 if t < 1 else .02, z0 + (z1 - z0) * math.sin(a)
            rings.append([(R * (1 + k * (q[(j * 3) % 64, i * 5 % 64] - .5)) * math.cos(j * 6.2832 / 26), R * (1 + k * (q[(j * 3) % 64, i * 5 % 64] - .5)) * math.sin(j * 6.2832 / 26), Z * (1 + .12 * (q[(j * 5) % 64, (i * 7) % 64] - .5))) for j in range(26)])
        loft(rings, mat)
    shell(r, 0, h, 'needles2', .30)
    pick = random.Random(seed)
    for _ in range(430):                            # twigs all over, so the edge is ragged and not a smooth drum
        u, v = pick.uniform(0, 6.2832), pick.uniform(.02, 1.35)
        n = Vector((math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v)))
        k = r * math.cos(v) ** .7 * pick.uniform(.94, 1.03)
        F.sprig(Vector((k * math.cos(u), k * math.sin(u), h * math.sin(v) * .98)), (n + Vector((pick.uniform(-.5, .5), pick.uniform(-.5, .5), pick.uniform(-.1, .6)))).normalized(), pick.uniform(.07, .13), .034, 16, 'needles2' if pick.random() < .7 else 'needles', False, 5.)
    shell(r * 1.0, .02, h * 1.07, 'snow', .42, .52)


def cloth(x0, x1, zt, zb, mat, folds, deep, y=-.075, scallop=0., flare=0.):
    """A hanging in folds, seen from both sides: x along the wall, the room is at -y. zb may be cut in scallops."""
    n, m = max(12, round(folds * 8)), 7
    k = tl(mat)
    c = (x0 + x1) / 2
    rows, uv = [], []
    for j in range(m + 1):
        t = j / m
        row, q, s = [], [], 0.
        for i in range(n + 1):
            u = i / n
            x = c + (x0 + (x1 - x0) * u - c) * (1 + flare * t)
            low = zb + scallop * (abs(math.sin(u * math.pi * max(1, round((x1 - x0) / .42)))) - 1) * -1
            z = zt + (low - zt) * t
            a = u * folds * 2 * math.pi
            yy = y - deep * (.55 + .45 * t) * (math.sin(a) + .28 * math.sin(a * 2.3 + 1.1)) * .5
            row.append((x, yy, z))
            q.append((u * (x1 - x0) * 1.7 * k, (z - zb) * k))
        rows.append(row)
        uv.append(q)
    for back in (0, 1):
        v = [(x, yy + back * .004, z) for r in rows for x, yy, z in r]
        f, U = [], []
        w = n + 1
        for j in range(m):
            for i in range(n):
                p = (j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1)
                p = p[::-1] if back else p
                f.append(p)
                U.append([uv[a // w][a % w] for a in p])
        add(v, f, mat, U, True, closed=False)


def curtain(x, y, rz, w, z0, z1, floor, mat, sheer=False, short=False, val=None, side=.40, drop=.34):
    """Rod, two side pieces, a valance and, where the street shall not look in, sheers. (x, y): middle of the window on the inside face of the wall."""
    top = min(2.62, z1 + .20)
    low = z0 - .12 if short else .03
    h = w / 2
    with at((x, y, floor), rz=rz):
        cyl((-h - .30, -.130, top - .03), (h + .30, -.130, top - .03), .013, 'brass', 10)
        for s in (-1, 1):
            ball((s * (h + .31), -.130, top - .03), .026, 'brass', 12, 8)
            b2(s * (h + .22) - .008, s * (h + .22) + .008, -.130, 0, top - .04, top - .02, 'brass')
            if side:
                a, b = sorted((s * (h + .24), s * (h + .24 - side)))
                cloth(a, b, top - .01, low, mat, max(3, round(side / .085)), .07, -.130, 0, .06)
        if sheer:
            cloth(-h + .02, h - .02, top - .03, z0 + .01 if short else max(z0 - .02, .04), 'sheer', max(6, round(w / .10)), .035, -.045)
        if val is not False:
            cloth(-h - .27, h + .27, top + .03, top - drop, val or mat, max(8, round((w + .5) / .09)), .035, -.180, .07)


def curtains():
    # room: windows (center, width, sill, head), wall by wall
    F_, K, L_, R_ = 180, 0, 90, -90
    with Obj('Curtains_living', sharp=70):
        for x in (-5.18, -3.19):
            curtain(x, .20, F_, .98, .12, 2.35, 0, 'velvet_green', True)
        for x in (-2.66, -5.76):
            curtain(x, 8.60, K, .85, .5, 2.35, 0, 'velvet_green', side=.24)
    with Obj('Curtains_den', sharp=70):
        curtain(-8.45, 1.0, F_, 2.9, .80, 2.35, 0, 'fabric_den', side=.5)
        curtain(-10.207, 3.7, L_, 2.9, .80, 2.35, 0, 'fabric_den', side=.5)
    with Obj('Curtains_dining', sharp=70):
        for x in (3.19, 5.18):
            curtain(x, .20, F_, .98, .12, 2.35, 0, 'velvet_green', True)
    with Obj('Curtains_sunroom', sharp=70):
        curtain(8.45, 1.0, F_, 2.9, .45, 2.35, 0, 'fab_cream', side=0, drop=.26)
        curtain(10.207, 3.4, R_, 2.9, .45, 2.35, 0, 'fab_cream', side=0, drop=.26)
    with Obj('Curtains_kitchen', sharp=70):
        for y in (11.1, 13.3):
            curtain(10.207, y, R_, 1.1, 1.05, 2.2, 0, 'gingham', side=0, drop=.28)
        curtain(8.67, 15.35, K, 1.1, 1.05, 2.2, 0, 'gingham', side=0, drop=.28)
        curtain(5.32, 13.9, L_, 1.0, 1.10, 2.15, 0, 'gingham', side=0, drop=.28)
        curtain(3.93, 11.54, K, 1.0, .85, 2.25, 0, 'gingham', side=.2, short=True, drop=.28)
    with Obj('Curtains_upstairs', sharp=70):
        for x in (-5.18, -3.19):
            curtain(x, .20, F_, .98, .78, 2.35, F1, 'velvet_green', short=True, side=.30, drop=.26)
        for x in (3.19, 5.18):
            curtain(x, .20, F_, .98, .78, 2.35, F1, 'fab_red', short=True, side=.30, drop=.26)
        curtain(0, .20, F_, .98, .78, 2.35, F1, 'sheer', side=.42, short=True, drop=.26, val='fab_sage')
        curtain(-8.45, 1.0, F_, 2.9, .78, 2.30, F1, 'velvet_green', side=0, drop=.26)
        curtain(-10.207, 2.7, L_, 2.9, .78, 2.30, F1, 'velvet_green', side=0, drop=.26)
        curtain(8.45, 1.0, F_, 2.9, .78, 2.30, F1, 'velvet_green', True, side=.36, drop=.30)
        curtain(10.207, 3.0, R_, 2.9, .78, 2.30, F1, 'velvet_green', True, side=.36, drop=.30)
        curtain(10.207, 6.7, R_, .7, 1.1, 2.1, F1, 'fab_gold', side=0, drop=.26)
        for x in (-2.75, -5.6):
            curtain(x, 8.60, K, .85, .78, 2.3, F1, 'fab_cream', short=True, side=.26, drop=.26)
        curtain(5.2, 8.60, K, .98, .9, 2.3, F1, 'fab_wine', short=True, side=.28, drop=.26)
        curtain(3.35, 11.54, K, .75, .9, 2.2, F1, 'fab_sage', short=True, side=.2, drop=.26)


BUSHES = []


def christmas_lights():
    """Every bulb on the front of the house: where it hangs and when it comes on (0..1 along the house). The game draws them (data/bulbs.json); here are only the wires."""
    r = random.Random(12)
    runs, F_, W_ = [], -.105, .8 - .105
    def box_(a, b, z0, z1, y, m=.07):
        return [(a - m, y, z0 - m + .02), (a - m, y, z1 + m), (b + m, y, z1 + m), (b + m, y, z0 - m + .02), (a - m, y, z0 - m + .02)]
    for ext, base in ((EXT0, 0), (EXT1, F1)):
        for w in ext[0][1]:
            if w['kind'] == 'win' and w['w'] > .5:
                runs.append(box_(w['at'] - w['w'] / 2, w['at'] + w['w'] / 2, base + w['z0'], base + w['z1'], F_))
        for e in (2, 14):
            bank = sorted((w['at'] - w['w'] / 2, w['at'] + w['w'] / 2, w) for w in ext[e][1])
            z0, z1 = base + bank[0][2]['z0'], base + bank[0][2]['z1']
            runs.append(box_(bank[0][0], bank[-1][1], z0, z1, W_))
            for (_, b, _), (a, _, _) in zip(bank, bank[1:]):
                runs.append([((a + b) / 2, W_, z1 + .05), ((a + b) / 2, W_, z0 - .03)])
    for a, b, z0, z1 in DORMER_WINDOWS:
        runs.append(box_(a, b, z0, z1, .80 - .10))
    E, z = .52, EAVE - .45 * PITCH - .02
    runs.append([(-10.407 - E, 7.9, z), (-10.407 - E, .8 - E, z), (-6.629 - E, .8 - E, z), (-6.629 - E, -E, z), (6.629 + E, -E, z), (6.629 + E, .8 - E, z), (10.407 + E, .8 - E, z), (10.407 + E, 7.9, z)])
    for x, y, zb, R, H in BUSHES:                  # wound around the bushes, closer together toward the top
        t0, n = r.uniform(0, 6.28), 6
        p = []
        for i in range(n * 16 + 1):
            t = i / (n * 16)
            a = .10 + 1.38 * t
            k = R * math.cos(a) ** .7 * 1.10 + .03
            p.append((x + k * math.cos(t0 + t * n * 6.2832), y + k * math.sin(t0 + t * n * 6.2832), zb + H * 1.09 * math.sin(a) + .02 + r.uniform(-.03, .03)))
        runs.append(p)
    bulbs = []
    for run in runs:
        left = 0.
        for a, b in zip(run, run[1:]):
            a, b = Vector(a), Vector(b)
            L = (b - a).length
            while left < L:
                q = a.lerp(b, left / L)
                bulbs.append((q.x + r.uniform(-.008, .008), q.y - r.uniform(0, .012), q.z + r.uniform(-.012, .012)))
                left += .152                       # six inches
            left -= L
    with Obj('Lightwire'):
        for run in runs:
            tube(run, .0035, 'black', 4, False)
    # up the little bare tree on the right
    tree = bpy.data.objects['N_Tree_right']
    got = []
    vs = [Matrix.Translation(tree.location) @ v.co for v in tree.data.vertices if v.co.z > .7]
    r.shuffle(vs)
    for v in vs:
        if len(got) < 260 and all((v - g).length > .15 for g in got):
            got.append(v)
    bulbs += [(v.x, v.y - .01, v.z) for v in got]
    out = []
    for x, y, z_ in bulbs:
        out += [round(x, 3), round(z_, 3), round(-y, 3), round(max(0, min(1, (x + 11) / 22)) * .94 + r.uniform(0, .06), 3)]
    json.dump(out, open(os.path.join(ROOT, 'data', 'bulbs.json'), 'w'))
    print('HOUSE', len(bulbs), 'bulbs outside')


def light_switch():
    """The one that turns the front of the house on, inside next to the front door."""
    x, z = 1.32, 1.22
    with Obj('Switchplate', bevel=.002):
        b2(x - .036, x + .036, .20, .207, z - .058, z + .058, 'brass')
        b2(x - .008, x + .008, .205, .211, z - .017, z + .017, 'black')
        for s in (-1, 1):
            cyl((x, .206, z + s * .042), (x, .2085, z + s * .042), .0045, 'iron', 10)
    with Obj('Switchlever', (x, .207, z), raw=True, bevel=.001):
        prism([(-.005, 0, -.006), (.005, 0, -.006), (.005, 0, .006), (-.005, 0, .006)], (0, .024, .010), 'white')


def places():
    mark('Mark_Start', (-.6, -6.2, GZ))
    mark('Mark_Door', (0, -1.0, 0))
    mark('Mark_Street', (*STAND['street'][:2], GZ))
    for n, p in STAND.items():
        mark('Room_' + n, p)


def main():
    reset()
    materials.make()
    structure()
    stairs()
    roof()
    garage()
    with Obj('Trim', bevel=.0022, sharp=40):
        for t in TRIM:
            t()
    with Obj('Glass'):
        for g in GLASS:
            if len(g) == 2:
                prism([(x, 8.692, z) for x, z in g[1]], (0, .006, 0), 'glass')
                continue
            m, a, b, z0, z1, n = g
            with at(m=m):
                b2(a, b, n - .003, n + .003, z0, z1, 'glass')
    for i, g in enumerate(GLASS):             # nobody jumps out of a window
        with Obj(f'Pane{i}', col='X'):
            if len(g) == 2:
                xs, zs = [x for x, z in g[1]], [z for x, z in g[1]]
                b2(min(xs), max(xs), 8.665, 8.725, min(zs), max(zs), 'black')
            else:
                m, a, b, z0, z1, n = g
                with at(m=m):
                    b2(a, b, n - .03, n + .03, z0, z1, 'black')
    doors()
    x1 = GARAGE[1]
    leaf('garage', x1 - .11, 19.0 - .45, GZ + .02, 90, .9, 2.0, 'white', 'halfglass')
    hall_dressing()
    fireplace()
    cabinets()
    breakfast_beams()
    toy_border()
    basement()
    lamps()
    porch()
    treehouse()
    garden()
    christmas_lights()
    light_switch()
    curtains()
    places()
    for o in list(bpy.data.objects):
        if o.name[:6] in ('N_Pine', 'N_Bare', 'N_Bush'):
            bpy.data.objects.remove(o)
    os.makedirs(os.path.join(ROOT, 'blender', 'out'), exist_ok=True)
    export(os.path.join(ROOT, 'assets', 'house.glb'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'out', 'house.blend'), compress=True)
    materials.write(ROOT)
    json.dump(dict(rooms=game_rooms()), open(os.path.join(ROOT, 'data', 'rooms.json'), 'w'), indent=1)
    print('HOUSE', len(bpy.data.objects), 'objects', sum(len(m.polygons) for m in bpy.data.meshes), 'polygons')


if __name__ == '__main__':
    main()
