"""Walls, windows, moldings, railings and roofs: the parts blender/build_house.py puts together from blender/plan.py."""
from kit import *
from plan import *
import corner

TRIM, GLASS = [], []
SLOT = dict(den='wp_den', living='wp_living', hall='wp_hall', dining='wp_dining', sunroom='wp_sun', kitchen='wp_kitchen', breakfast='wp_kitchen', powder='wp_bath', uphall='wp_uphall', backhall='wp_uphall', brother='wp_brother', bath='wp_bath',
            boys='wp_boys', parents='wp_parents', parentsbath='wp_warm', girlsright='wp_girls_flower', girlsleft='wp_girls_stripe', boards='pineboards', none='plaster', garage='brick', basement='cellar')
WAINSCOT = dict(hall=.86, dining=.80, uphall=.80, backhall=.80)
BARE = {'none', 'garage', 'basement'}          # rooms without baseboard and crown


def offset(poly, d):
    """Parallel polygon, d to the left (inside, for a counter-clockwise outline)."""
    r, n = [], len(poly)
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        u, w = (b - a).normalized(), (c - b).normalized()
        nu, nw = Vector((-u.y, u.x)), Vector((-w.y, w.x))
        r.append(tuple(b + (nu + nw) * (d / (1 + nu.dot(nw)))))
    return r


def _top():
    import kit
    return kit._stack[-1].copy()


def shutter(x0, x1, z0, z1, n=-.03):
    """Louvred, painted almost black."""
    f = .055
    for a, b, c, e in ((x0, x0 + f, z0, z1), (x1 - f, x1, z0, z1), (x0, x1, z0, z0 + .09), (x0, x1, z1 - .07, z1), (x0, x1, z0 + (z1 - z0) * .42, z0 + (z1 - z0) * .42 + .07)):
        b2(a, b, n - .018, n + .018, c, e, 'shutter')
    z = z0 + .11
    while z < z1 - .09:
        box(((x0 + x1) / 2, n, z), (x1 - x0 - 2 * f, .008, .042), 'shutter', r=(38, 0, 0))
        z += .036


def dress(o, th, ext, out_trim):
    """Frame, casing, glass and sill of one opening, in wall space (d along, n inward, z up)."""
    a, b, z0, z1, k = o['d'], o['d'] + o['w'], o['z0'], o['z1'], o['kind']
    if k in ('none', 'arch'):
        return
    cw = .05 if k == 'hatch' else .10
    if k == 'win' and o.get('bank'):
        cw = .04
    for n, s in [(th, 1)] + ([(0, -1)] if out_trim else []):
        # molded casing: flat with a raised outer edge and a bead inside
        for x0, x1 in ((a - cw, a), (b, b + cw)):
            b2(x0, x1, n, n + s * .016, z0, z1 + cw, 'trim')
        b2(a, b, n, n + s * .016, z1, z1 + cw, 'trim')
        for x0, x1 in ((a - cw - .004, a - cw + .022), (b + cw - .022, b + cw + .004)):
            b2(x0, x1, n, n + s * .026, z0, z1 + cw + .004, 'trim')
        b2(a - cw - .004, b + cw + .004, n, n + s * .026, z1 + cw - .018, z1 + cw + .004, 'trim')
        b2(a - cw - .02, b + cw + .02, n, n + s * .036, z1 + cw + .004, z1 + cw + .026, 'trim')
    t = .012
    b2(a, a + t, -.003, th + .003, z0, z1, 'trim')          # lining, so the opening never shows bare wall
    b2(b - t, b, -.003, th + .003, z0, z1, 'trim')
    b2(a, b, -.003, th + .003, z1 - t, z1, 'trim')
    if k == 'hatch':
        b2(a, b, -.003, th + .003, z0, z0 + t, 'trim')
    if k != 'win':
        return
    b2(a - cw - .03, b + cw + .03, th - .02, th + .075, z0 - .032, z0, 'trim')
    b2(a - cw, b + cw, th, th + .018, z0 - .10, z0 - .032, 'trim')
    n0, n1, f = .045, .095, .045
    for x0, x1, y0, y1 in ((a, a + f, z0, z1), (b - f, b, z0, z1), (a, b, z0, z0 + f + .02), (a, b, z1 - f, z1)):
        b2(x0, x1, n0, n1, y0, y1, 'white')
    for i in range(1, o['cols']):
        x = a + (b - a) * i / o['cols']
        w = .030 if o['cols'] == 4 and i == 2 else .011
        b2(x - w, x + w, n0 + .010, n1 - .010, z0, z1, 'white')
    for i in range(1, o['rows']):
        z = z0 + (z1 - z0) * i / o['rows']
        w = .022 if i * 2 == o['rows'] else .011
        b2(a, b, n0 + .010, n1 - .010, z - w, z + w, 'white')
    m = _top()
    GLASS.append((m, a, b, z0, z1, (n0 + n1) / 2))
    if ext:
        b2(a - .06, b + .06, -.045, .06, z0 - .075, z0, 'limestone')
        b2(a - .045, a, -.012, n0, z0, z1, 'white')
        b2(b, b + .045, -.012, n0, z0, z1, 'white')
        b2(a - .045, b + .045, -.012, n0, z1, z1 + .045, 'white')
        puff(((a + b) / 2, -.012, z0 + .004), (b - a + .08, .07, .035), 'snow', .5, 16, 6)
        if o.get('shutters'):
            for x0, x1 in ((a - .045 - .46, a - .045), (b + .045, b + .045 + .46)):
                shutter(x0, x1, z0 - .02, z1 + .03)
            if z1 < 2.5 and z0 < .3:                       # keystone block over the tall windows
                prism([((a + b) / 2 - .05, -.02, z1 + .10), ((a + b) / 2 + .05, -.02, z1 + .10), ((a + b) / 2 + .075, -.02, z1 + .30), ((a + b) / 2 - .075, -.02, z1 + .30)], (0, .05, 0), 'limestone')


BASE = [((0, 0), (.019, 0), (.019, .128), (.0165, .134), (.0165, .140), (.012, .150), (.006, .162), (.004, .168), (0, .168)), ((.018, 0), (.034, 0), (.033, .006), (.029, .012), (.023, .016), (.018, .017))]
CROWN = ((0, 0), (.088, 0), (.088, .010), (.082, .013), (.078, .022), (.066, .036), (.050, .048), (.036, .060), (.026, .074), (.021, .088), (.021, .094), (.012, .097), (.012, .110), (0, .112))
RAILCAP = ((0, 0), (.012, .002), (.016, .010), (.030, .016), (.036, .026), (.034, .034), (.014, .040), (.010, .050), (0, .052))


def paneling(a, b, n, s, h, z0=.16, cap=True):
    """White wainscot between a and b along the wall: raised panels between stiles, a molded cap."""
    b2(a, b, n, n + s * .006, 0, h, 'trim')
    if cap:
        prism([(a, n + s * y, h - .04 + z) for y, z in RAILCAP], (b - a, 0, 0), 'trim')
    top = h - .10
    if top - z0 < .12:
        return
    k = max(1, round((b - a) / .52))
    w = (b - a) / k
    st = .045
    for z, q in ((z0, .05), (top, .062)):
        b2(a, b, n, n + s * .014, z - .01, z + q, 'trim')
    for i in range(k + 1):
        x = a + i * w
        b2(max(a, x - st), min(b, x + st), n, n + s * .014, z0, top + .02, 'trim')
    for i in range(k):
        x0, x1, c, e = a + i * w + st, a + (i + 1) * w - st, z0 + .05, top - .01
        if x1 - x0 < .08:
            continue
        for q, y in ((.0, .010), (.012, .0125), (.045, .009)):      # bead and raised field
            if q == .012:
                continue
            b2(x0 + q, x1 - q, n, n + s * y, c + q, e - q, 'trim')
        for u0, u1, v0, v1 in ((x0, x1, c, c + .011), (x0, x1, e - .011, e), (x0, x0 + .011, c, e), (x1 - .011, x1, c, e)):
            b2(u0, u1, n, n + s * .0135, v0, v1, 'trim')


def wall(p0, p1, z, h, ops, right, left, th=TH, e0=0., e1=0., ext=False, skip=(), u0=0., ch=None, out='brick'):
    """right/left: the rooms on either side (or the outside covering); skip: 'Rb' no base, 'Rc' no crown, 'Rw' no paneling on the right side, L the same."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    x = (p1 - p0) / L
    M = Matrix(((x.x, -x.y, 0, p0.x), (x.y, x.x, 0, p0.y), (0, 0, 1, z), (0, 0, 0, 1)))
    ops = sorted(ops, key=lambda o: o['d'])
    mo, mi = (out if ext else SLOT[right]), SLOT[left]
    ko, ki = tl(mo), tl(mi)
    ch = ch or h

    def piece(a, b, z0, z1):
        if b - a < 1e-4 or z1 - z0 < 1e-4:
            return
        ia = e0 if a == 0 else a
        ib = L - e1 if b == L else b
        v = [(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1), (ia, th, z0), (ib, th, z0), (ib, th, z1), (ia, th, z1)]
        def U(i, k):
            return ((v[i][0] + u0) * k, (v[i][2] + z) * k)
        f = [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)]
        uv = [[U(i, ko) for i in f[0]], [U(i, ki) for i in f[1]]] + [[(v[i][1], v[i][2]) for i in q] for q in f[2:4]] + [[(v[i][0], v[i][1]) for i in q] for q in f[4:]]
        add(v, f, [mo, mi, 'trim', 'trim', 'trim', 'trim'], uv)
    with at(m=M):
        c = 0.
        for o in ops:
            piece(c, o['d'], 0, h)
            piece(o['d'], o['d'] + o['w'], 0, o['z0'])
            piece(o['d'], o['d'] + o['w'], o['z1'], h)
            c = o['d'] + o['w']
        piece(c, L, 0, h)
    sides = [('L', th, 1, left)] + ([] if ext else [('R', 0, -1, right)])

    def trims():
        with at(m=M):
            for o in ops:
                dress(o, th, ext, not ext and right not in ('none',))
            for tag, n, s, room in sides:
                if room in BARE:
                    continue
                lo, hi = (e0, L - e1) if tag == 'L' else (0, L)
                gap = lambda o: 0 if o['kind'] == 'none' else .10
                spans, low, c = [], [], lo
                for o in ops:
                    if o['z0'] < .2:
                        spans.append((c, o['d'] - gap(o)))
                        c = o['d'] + o['w'] + gap(o)
                    elif o['z0'] < 1.2:
                        low.append((o['d'] - .12, o['d'] + o['w'] + .12, o['z0'] - .13))
                spans.append((c, hi))
                for a, b in spans:
                    if b - a < .02:
                        continue
                    if tag + 'b' not in skip and room != 'boards':
                        for p in BASE:
                            prism([(a, n + s * y, z_) for y, z_ in p], (b - a, 0, 0), 'trim')
                    if room in WAINSCOT and tag + 'w' not in skip:
                        H, c = WAINSCOT[room], a
                        for x0, x1, zz in low:
                            if x1 <= a or x0 >= b or zz >= H:
                                continue
                            if x0 - c > .03:
                                paneling(c, x0, n, s, H)
                            if zz > .3:
                                paneling(max(a, x0), min(b, x1), n, s, zz, cap=False)
                            c = max(c, x1)
                        if b - c > .03:
                            paneling(c, b, n, s, H)
                if tag + 'c' not in skip and room != 'boards':
                    prism([(lo, n + s * y, ch - z_) for y, z_ in CROWN], (hi - lo, 0, 0), 'trim')
    TRIM.append(trims)
    return M


def outside(out, ext, z, h, ch, special=None):
    """All outside walls of one floor from the plan's outline."""
    inn = offset(out, TH)
    for i, (spans, ops) in ext.items():
        p, q = Vector(out[i]), Vector(out[(i + 1) % len(out)])
        L = (q - p).length
        d = (q - p) / L
        ax = 0 if abs(d.x) > .5 else 1
        s = d[ax]
        e0, e1 = (Vector(inn[i]) - p).dot(d), L - (Vector(inn[(i + 1) % len(out)]) - p).dot(d)
        for a, b, room in spans:
            a, b = (a - p[ax]) * s, (b - p[ax]) * s
            mine = []
            for o in ops:
                c = (o['at'] - p[ax]) * s - o['w'] / 2
                if a - 1e-3 <= c < b:
                    mine.append(dict(o, d=c - a, bank=len([1 for r in ops if abs(r['at'] - o['at']) < .8]) > 1))
            H = special(i) if special else None
            wall(p + d * a, p + d * b, z, (H or h), mine, None, room, TH, e0 if a < 1e-3 else 0, e1 if b > L - 1e-3 else 0, True, u0=a + i * 3.3, ch=min(ch, H - .30) if H else ch)


def inside(walls, z, h, height=None):
    for w in walls:
        a, b, th, right, left, ops = w[:6]
        ax = 0 if a[1] == b[1] else 1
        d = Vector((1, 0)) if ax == 0 else Vector((0, 1))
        s = Vector((d.y, -d.x)) * th / 2
        wall(Vector(a) + s, Vector(b) + s, z, h, [dict(o, d=o['at'] - o['w'] / 2 - a[ax]) for o in ops], right, left, th, skip=w[6] if len(w) > 6 else (), u0=a[ax])


# ---------------------------------------------------------------- moldings and railings
def sweep(prof, pts, mat, caps=True, up=None):
    """Pushes a molding (points: across, up) along a path; the grain follows it."""
    P = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        x = d.cross(up or Vector((0, 0, 1))).normalized()
        y = x.cross(d).normalized()
        k = 1.
        if 0 < i < len(P) - 1:                                   # keep the width at corners
            k = 1 / max(.5, math.cos((P[i] - P[i - 1]).angle(P[i + 1] - P[i]) / 2))
        rings.append([tuple(p + x * u * k + y * v) for u, v in prof])
    loft(rings, mat, caps)


RAIL = [(-.017, -.030), (.017, -.030), (.019, -.022), (.018, -.014), (.022, -.008), (.029, -.004), (.032, .004), (.0325, .012), (.030, .021), (.024, .028), (.015, .0325), (.005, .0345), (-.005, .0345), (-.015, .0325), (-.024, .028), (-.030, .021), (-.0325, .012), (-.032, .004), (-.029, -.004), (-.022, -.008), (-.018, -.014), (-.019, -.022)]


def baluster(x, y, z, top, mat='trim'):
    """Square foot and head with a turned middle."""
    q = .0225
    def block(a, b):
        lathe((x, y, a), [(q - .003, 0), (q, .003), (q, b - a - .003), (q - .003, b - a)], mat, 4, False, rot0=math.pi / 4)
    h = top - z
    block(z, z + .11)
    block(top - .15, top)
    l = h - .26
    shape = [(.0125, 0), (.0155, .008), (.0155, .014), (.0105, .022), (.0100, .034), (.0135, .052), (.0190, .092), (.0205, .125), (.0185, .165), (.0135, .225), (.0100, .262), (.0095, .270)]
    up = [(.0135, .280), (.0140, .288), (.0100, .298), (.0098, .33), (.0115, l * .72), (.0128, l - .050), (.0100, l - .036), (.0150, l - .026), (.0155, l - .016), (.0115, l - .008), (.0125, l)]
    lathe((x, y, z + .11), corner.round_prof(shape)[::2] + corner.round_prof(up)[::2], mat, 18)


def rails(pts, z_off=.92, every=.108, mat='trim', rail='darkwood'):
    """Balusters under a rail that follows pts (at floor height)."""
    P = [Vector(p) for p in pts]
    for a, b in zip(P, P[1:]):
        n = max(1, round((b - a).length / every))
        for i in range(n):
            p = a.lerp(b, (i + .5) / n)
            baluster(p.x, p.y, p.z, p.z + z_off, mat)
        sweep(RAIL, [tuple(p + Vector((0, 0, z_off + .025))) for p in (a, b)], rail)


def newel(x, y, z, h=1.12, mat='darkwood'):
    """Post: molded foot, square blocks, turned waist, stepped cap and a turned ball."""
    q = .058
    def block(a, b):
        lathe((x, y, z + a), [(q - .006, 0), (q, .006), (q, b - a - .006), (q - .006, b - a)], mat, 4, False, rot0=math.pi / 4)
    lathe((x, y, z), [(q + .018, 0), (q + .018, .07), (q + .012, .08), (q + .005, .09), (q, .10)], mat, 4, False, rot0=math.pi / 4)
    block(.10, .30)
    block(h - .26, h)
    l = h - .56
    lathe((x, y, z + .30), corner.round_prof([(.032, 0), (.040, .010), (.040, .020), (.029, .030), (.027, .045), (.036, l * .28), (.042, l * .5), (.036, l * .7), (.026, l - .055), (.025, l - .042), (.037, l - .028), (.040, l - .014), (.034, l)]), mat, 28)
    lathe((x, y, z + h), [(q + .003, 0), (q + .014, .008), (q + .015, .017), (q + .007, .024), (.036, .030)], mat, 4, False, rot0=math.pi / 4)
    lathe((x, y, z + h + .028), corner.round_prof([(.028, 0), (.030, .006), (.020, .013), (.018, .020), (.033, .034), (.042, .055), (.042, .073), (.033, .092), (.014, .106), (0, .110)]), mat, 28)


def plane(loop, mat, holes=(), u=None, flip=False):
    """Flat polygon anywhere in space with holes; u = direction of the texture's rows."""
    loops = [[Vector(p) for p in loop]] + [[Vector(p) for p in h] for h in holes]
    pts = [p for l in loops for p in l]
    n = Vector()
    for i in range(len(loops[0])):
        n += loops[0][i].cross(loops[0][(i + 1) % len(loops[0])])
    n.normalize()
    if flip:
        n = -n
    ux = Vector(u).normalized() if u else (Vector((1, 0, 0)) if abs(n.x) < .9 else Vector((0, 1, 0)))
    vy = n.cross(ux).normalized()
    k = tl(mat)
    f = []
    for t in tessellate_polygon(loops):
        if (pts[t[1]] - pts[t[0]]).cross(pts[t[2]] - pts[t[0]]).dot(n) < 0:
            t = tuple(reversed(t))
        f.append(tuple(t))
    add([tuple(p) for p in pts], f, mat, [[(pts[i].dot(ux) * k, pts[i].dot(vy) * k) for i in q] for q in f], False, closed=False)


def clip(poly, planes):
    """What is left of a convex polygon behind the planes (axis, limit, keep): keep = 1 keeps what lies beyond the limit, -1 what lies before it."""
    for ax, lim, keep in planes:
        out = []
        for i, p in enumerate(poly):
            q = poly[(i + 1) % len(poly)]
            a, b = (p[ax] - lim) * keep, (q[ax] - lim) * keep
            if a >= 0:
                out.append(p)
            if a * b < 0:
                t = a / (a - b)
                out.append(tuple(p[k] + (q[k] - p[k]) * t for k in range(3)))
        poly = out
        if len(poly) < 3:
            return None
    return poly


def hip(x0, x1, y0, y1, z, mat, holes=None, flip=False, sides='FBLR', P=PITCH, parts=None):
    """Hipped roof over a rectangle that is longer in x. holes: side -> polygons in the plane, given as (x, y)."""
    holes = holes or {}
    h = (y1 - y0) / 2
    ym, zr = (y0 + y1) / 2, z + h * P
    a, b = (x0 + h, ym, zr), (x1 - h, ym, zr)
    look = lambda px, py: (px, py, zr + (-50 if flip else 50))

    def face(loop, m, at, u=None, whole=globals()['face']):          # parts: only what lies in one of these regions, for a roof that runs up against walls
        for r in parts or [()]:
            q = clip(loop, r)
            if q:
                whole(q, m, at, u=u)
    for side in sides:
        if side in 'LR':
            q = [(x0, y1, z), (x0, y0, z), a] if side == 'L' else [(x1, y0, z), (x1, y1, z), b]
            face(q, mat, look(q[2][0], ym), u=(0, 1, 0))
            continue
        lift = lambda px, py: (px, py, z + P * ((py - y0) if side == 'F' else (y1 - py)))
        edge = lambda py: ((py - y0) if side == 'F' else (y1 - py))
        cuts = holes.get(side, [])                        # all holes of one side start and end at the same height
        lo, hi = (min(edge(p[1]) for q in cuts for p in q), max(edge(p[1]) for q in cuts for p in q)) if cuts else (0, 0)
        Y = lambda e: y0 + e if side == 'F' else y1 - e
        bands = [(0, lo, []), (lo, hi, sorted((min(p[0] for p in q), max(p[0] for p in q)) for q in cuts)), (hi, h, [])] if cuts else [(0, h, [])]
        for e0, e1, gaps in bands:
            l0, l1, r0, r1 = x0 + e0, x0 + e1, x1 - e0, x1 - e1
            for g0, g1 in gaps + [(None, None)]:
                m0, m1 = (g0, g0) if g0 is not None else (r0, r1)
                face([lift(l0, Y(e0)), lift(m0, Y(e0)), lift(m1, Y(e1)), lift(l1, Y(e1))], mat, look((l0 + m0) / 2, Y(e0)), u=(1, 0, 0))
                l0 = l1 = g1


def face(loop, mat, look, holes=(), u=None):
    """Flat polygon that shows its face to the point look."""
    P = [Vector(p) for p in loop]
    n = sum((P[i].cross(P[(i + 1) % len(P)]) for i in range(len(P))), Vector())
    plane(loop, mat, holes, u, (Vector(look) - P[0]).dot(n) < 0)


def ribbon_ring(out, d_out, d_in, z0, z1, mat, skip=()):
    """Band around an outline, from d_out outside the wall to d_in inside it."""
    a, b = offset(out, -d_out), offset(out, d_in)
    n = len(a)
    k = tl(mat)
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        v = [(*a[i], z0), (*a[j], z0), (*b[j], z0), (*b[i], z0), (*a[i], z1), (*a[j], z1), (*b[j], z1), (*b[i], z1)]
        L, w = (Vector(a[i]) - Vector(a[j])).length, d_out + d_in
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)]
        uv = [[(0, 0), (0, w * k), (L * k, w * k), (L * k, 0)], [(0, 0), (L * k, 0), (L * k, w * k), (0, w * k)], [(0, z0 * k), (L * k, z0 * k), (L * k, z1 * k), (0, z1 * k)], [(0, z0 * k), (L * k, z0 * k), (L * k, z1 * k), (0, z1 * k)]]
        add(v, f, mat, uv, closed=False)
