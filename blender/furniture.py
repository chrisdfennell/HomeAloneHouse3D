"""Furniture and props. Every piece is modelled in its own frame, front towards -Y, standing on z=0."""
from kit import *

BULBS = ['bulb_r', 'bulb_y', 'bulb_b', 'bulb_g', 'bulb_w']


def legs(w, d, h, t, mat, taper=.7):
    for x in (-1, 1):
        for y in (-1, 1):
            cyl((x * (w / 2 - t), y * (d / 2 - t), h), (x * (w / 2 - t), y * (d / 2 - t), 0), t * .75, mat, 10, t * .75 * taper)


def books(x0, x1, y, z, h, d=.17):
    x = x0
    while x < x1 - .05:
        w = rnd.uniform(.022, .055)
        hh = h * rnd.uniform(.68, .95)
        if rnd.random() < .07:
            x += rnd.uniform(.05, .12)
            continue
        lean = rnd.choice([0, 0, 0, 0, 5]) if x > x0 + .1 else 0
        box((x + w / 2, y, z + hh / 2), (w * .94, d * rnd.uniform(.8, 1), hh), f'book{rnd.randrange(8)}', r=(0, lean, 0) if lean else None)
        x += w + (.02 if lean else 0)


def sofa(w=2.1, fab='fab_green', seats=3):
    box((0, .05, .2), (w - .1, .8, .2), fab)
    for i in range(seats):
        sw = (w - .4) / seats
        x = -(w - .4) / 2 + sw * (i + .5)
        puff((x, -.02, .38), (sw * 1.0, .74, .22), fab, .35)
        puff((x, .32, .66), (sw * .98, .24, .5), fab, .4, r=(-10, 0, 0))
    puff((0, .42, .5), (w, .22, .78), fab, .25)
    for s in (-1, 1):
        puff((s * (w / 2 - .1), 0, .4), (.24, .92, .5), fab, .35)
        cyl((s * (w / 2 - .1), -.44, .58), (s * (w / 2 - .1), .44, .58), .125, fab, 16)
    for x in (-1, 1):
        for y in (-.32, .38):
            cyl((x * (w / 2 - .12), y, .11), (x * (w / 2 - .12), y, 0), .035, 'darkwood', 10, .022)


def cushion(c, s, mat, r):
    puff(c, (s, s, .16), mat, .55, 16, 8, r)


def picture(w, h, mat, frame_='brass'):
    """On a wall, hanging point at origin, facing -Y."""
    t = .05
    box((0, -.012, 0), (w, .012, h), mat)
    for s in (-1, 1):
        box((s * (w / 2 + t / 2), -.018, 0), (t, .036, h + 2 * t), frame_)
        box((0, -.018, s * (h / 2 + t / 2)), (w, .036, t), frame_)


def chair(fab='fab_wine', wood='darkwood'):
    legs(.44, .44, .44, .028, wood)
    box((0, 0, .44), (.46, .46, .05), wood)
    puff((0, -.01, .485), (.43, .43, .07), fab, .4, 16, 8)
    for s in (-1, 1):
        box((s * .2, .225, .74), (.035, .035, .6), wood, r=(-6, 0, 0))
    box((0, .26, 1.0), (.44, .028, .1), wood, r=(-6, 0, 0))
    for i in range(3):
        box((-.1 + i * .1, .235, .74), (.045, .014, .48), wood, r=(-6, 0, 0))


def plate(x, y, z, r=.13, mat='porcelain'):
    lathe((x, y, z), [(0, 0), (r * .55, 0), (r * .65, .008), (r, .02), (r * .98, .024), (r * .6, .012), (0, .011)], mat, 24)


def mug(x, y, z, mat='porcelain'):
    lathe((x, y, z), [(0, 0), (.036, 0), (.04, .09), (.035, .09), (.032, .02), (0, .02)], mat, 16)
    tube([(x + .036, y, z + .07), (x + .066, y, z + .066), (x + .066, y, z + .03), (x + .037, y, z + .022)], .006, mat, 6)


def candle(x, y, z, h=.22, mat='icing'):
    lathe((x, y, z), [(.05, 0), (.052, .01), (.02, .02), (.016, .05), (.026, .06), (.026, .07), (0, .07)], 'brass', 16)
    cyl((x, y, z + .065), (x, y, z + .065 + h), .012, mat, 10)
    ball((x, y, z + .065 + h + .026), (.009, .009, .024), 'flame', 8, 6)


def drawers(w, d, h, cols, rows, mat, knob='brass', top=None, z0=.08):
    box((0, 0, z0 + (h - z0) / 2), (w, d, h - z0), mat)
    box((0, 0, h + .015), (w + .05, d + .04, .035), top or mat)
    b2(-w / 2 + .03, w / 2 - .03, -d / 2 + .05, d / 2 - .02, 0, z0, mat)
    cw, ch = (w - .06) / cols, (h - z0 - .05) / rows
    for i in range(cols):
        for j in range(rows):
            x = -w / 2 + .03 + cw * (i + .5)
            z = z0 + .025 + ch * (j + .5)
            box((x, -d / 2 - .008, z), (cw - .02, .022, ch - .02), mat)
            ball((x, -d / 2 - .035, z), .016, knob, 10, 6)


def cupboard_front(x, w, z0, z1, y, mat, knob_side=1, knob_z=None):
    box((x, y - .009, (z0 + z1) / 2), (w - .012, .02, z1 - z0 - .012), mat)
    t = .055
    for s in (-1, 1):
        box((x + s * (w / 2 - t / 2 - .006), y - .024, (z0 + z1) / 2), (t, .012, z1 - z0 - .012), mat)
        box((x, y - .024, (z0 if s < 0 else z1) - s * (t / 2 + .006)), (w - .12, .012, t), mat)
    ball((x + knob_side * (w / 2 - .035), y - .045, knob_z or (z0 + z1) / 2), .014, 'brass', 10, 6)


def lamp_table(h=.42, base='copper'):
    lathe((0, 0, 0), [(.08, 0), (.08, .02), (.03, .04), (.06, .12), (.055, .18), (.012, .24), (.012, h - .12), (0, h - .12)], base, 18)
    lathe((0, 0, h - .16), [(.15, 0), (.1, .2), (.096, .2), (.146, 0)], 'lampshade', 24)


def bow(c, s, mat):
    for k in (-1, 1):
        puff((c[0] + k * s * .55, c[1], c[2] + s * .3), (s, s * .5, s * .55), mat, .8, 10, 6, (0, k * -25, 0))
    ball((c[0], c[1], c[2] + s * .22), s * .22, mat, 8, 6)


def present(x, y, z, w, d, h, wrap, rib, rz=0):
    with at((x, y, z), rz=rz):
        box((0, 0, h / 2), (w, d, h), wrap)
        box((0, 0, h / 2), (w + .006, .03, h + .006), rib)
        box((0, 0, h / 2), (.03, d + .006, h + .006), rib)
        bow((0, 0, h), min(w, d) * .3, rib)


def along(P, step):
    """Points at even distances on a path, with their direction."""
    out, left = [], 0.
    for a, b in zip(P, P[1:]):
        d = b - a
        l = d.length
        t = left
        while t < l:
            out.append((a + d * (t / l), d / l))
            t += step
        left = t - l
    return out


def sprig(p, d, length, needle=.019, n=26, mat='needles', twig=True, thick=1.):
    """A twig of fir: a bent stem with single needles all around it."""
    side = d.cross(Vector((.3, .2, 1))).normalized()
    up = side.cross(d).normalized()
    bend = Vector((0, 0, -.18 * length))
    C = [p + d * length * t + bend * t * t for t in (0, .35, .7, 1)]
    if twig:
        tube([tuple(c) for c in C], lambda t: .0014 - .0008 * t, 'bark', 4, False)
    v, f = [], []
    for i in range(n):
        t = .06 + .94 * i / (n - 1)
        q = p + d * length * t + bend * t * t
        a = i * 2.399 + rnd.uniform(-.3, .3)
        out = side * math.cos(a) + up * math.sin(a)
        lean = .55 + .5 * t
        k = (out + d * lean).normalized() * needle * rnd.uniform(.8, 1.15) * (1 - .25 * t)
        w = k.cross(out + Vector((.1, .2, .3))).normalized() * .00085 * thick
        b = len(v)
        v += [tuple(q - w), tuple(q + w), tuple(q + k * .7 + w * .8 + Vector((0, 0, -.001))), tuple(q + k), tuple(q + k * .7 - w * .8 + Vector((0, 0, -.001)))]
        f.append((b, b + 1, b + 2, b + 3, b + 4))
    u = rnd.random()
    add(v, f, mat, [[(u + .01 * j, u * .7 + .02 * (i % 9)) for j in range(5)] for i in range(len(f))], False, closed=False)


def cone(p, d, size=.055):
    """Pine cone."""
    M, _ = frame(tuple(p), tuple(p + d * .01))
    with at(m=M):
        lathe((0, 0, 0), [(.001, 0), (size * .22, size * .15), (size * .24, size * .5), (size * .12, size * .95), (0, size)], 'bark', 10)
        n = 64
        for i in range(n):
            t = i / n
            a = i * 2.399
            r0 = size * (.20 + .06 * math.sin(math.pi * t)) * (1 - t * .55)
            l = size * .24 * (math.sin(math.pi * min(1, t * .9 + .12)) ** .6) + .002
            with at((0, 0, size * (.06 + .88 * t)), rz=math.degrees(a)):
                with at((r0, 0, 0), ry=-38 + 25 * t):
                    puff((l * .4, 0, 0), (l, l * 1.0, l * .22), 'conewood', .6, 6, 4)


def garland(pts, r=.05, n=26, bulbs=True, k=8, cones=True):
    """Fir garland: twisted wire, hundreds of small twigs with real needles, a string of little lights, cones."""
    P = smooth_path(pts, k)
    s = r / .05
    for ph in (0, math.pi):
        tube([tuple(p + Vector((0, math.cos(i * 1.4 + ph), math.sin(i * 1.4 + ph))) * .004) for i, p in enumerate(P)], .0028, 'bark', 5)
    way = along(P, .0125)
    for i, (p, d) in enumerate(way):
        x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
        y = x.cross(d)
        for j in range(3):
            a = i * 2.1 + j * 2.094 + rnd.uniform(-.5, .5)
            q = (x * math.cos(a) + y * math.sin(a)) * rnd.uniform(.55, 1.) + d * rnd.uniform(.45, .9) * (1 if (i // 9) % 5 else -1)
            sprig(p, q.normalized(), rnd.uniform(.05, .085) * s, .019, 20, 'needles' if (i + j) % 4 else 'needles2', j == 0)
    if bulbs:
        last = None
        for i, (p, d) in enumerate(along(P, .085)):
            q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.7, .8))).normalized()
            a = p + q * r * 1.05
            if last is not None:
                m = (last + a) / 2 + Vector((0, 0, -.012))
                tube(smooth_path([tuple(last), tuple(m), tuple(a)], 4), .0011, 'needles2', 4, False)
            last = a
            b = a + q * .014
            cyl(tuple(a), tuple(b), .0035, 'needles2', 7)
            M, _ = frame(tuple(b), tuple(b + q))
            with at(m=M):
                lathe((0, 0, 0), [(.0026, 0), (.0042, .004), (.0044, .009), (.0030, .015), (0, .020)], BULBS[i % 5], 10)
    if cones:
        for p, d in along(P, .52)[1:]:
            q = Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), -.6)).normalized()
            x = d.cross(q).normalized()
            for e in (-1, 1):
                cone(p + q * r * .5, (q + x * .5 * e + d * .3 * e).normalized(), rnd.uniform(.045, .06))


def stocking(c, wool='sock_red', cuff='sock_cream', h=.36, turn=0.):
    """Knitted stocking hanging from its loop at c, flat side to the wall behind (-x), toe towards -y. Filled, creased at the ankle."""
    x, y, z = c
    # centre (y, z), direction, half width, half depth
    S = [(0, 0, -90, .060, .020), (0, -.05, -90, .061, .024), (.001, -.11, -90, .060, .029), (.002, -.17, -91, .058, .030), (.003, -.215, -96, .057, .031), (-.001, -.252, -110, .061, .034),
         (-.014, -.285, -130, .066, .037), (-.040, -.306, -152, .063, .038), (-.072, -.315, -168, .055, .037), (-.106, -.319, -176, .050, .034), (-.136, -.320, -182, .043, .029), (-.158, -.318, -186, .031, .020), (-.169, -.317, -188, .012, .008)]
    n = 40
    rings = []
    fine = []
    for i in range(len(S) - 1):
        for j in range(5):
            t = j / 5
            t = t * t * (3 - 2 * t) if False else t
            fine.append([a + (b - a) * t for a, b in zip(S[i], S[i + 1])])
    fine.append(S[-1])
    for i, (cy, cz, ang, w, d) in enumerate(fine):
        a = math.radians(ang)
        px, pz = -math.sin(a), math.cos(a)              # across the sock, in the y/z plane
        ring = []
        for k in range(n):
            q = 2 * math.pi * k / n
            cc, ss = math.cos(q), math.sin(q)
            e = .75
            u, v = math.copysign(abs(cc) ** e, cc), math.copysign(abs(ss) ** e, ss)
            crease = .0022 * math.sin(i * 1.15 + 2.2 * u) * math.exp(-((i - 24) / 9) ** 2) + .0012 * math.sin(i * .5 + k * .8)
            bulge = 1 + .10 * math.sin(i * .55 + u * 3)
            ring.append((x + d * v * bulge + crease, y + cy + px * w * u + crease, z + cz + pz * w * u))
        rings.append(ring)
    heel, toe = (24, 36), 50
    def part(a, b, m):
        loft(rings[a:b + 1], m, b >= len(rings) - 1)
    part(0, heel[0], wool)
    part(heel[0], heel[1], cuff)
    part(heel[1], toe, wool)
    part(toe, len(rings) - 1, cuff)
    # folded cuff
    prof = [(.004, -.004), (.0075, .006), (.0095, .016), (.0098, -.0), (.0100, -.030), (.0104, -.060), (.0094, -.078), (.0060, -.082), (.0015, -.076)]
    cr = []
    for o, dz in prof[2:]:
        ring = []
        for k in range(n):
            q = 2 * math.pi * k / n
            cc, ss = math.cos(q), math.sin(q)
            wob = .0012 * math.sin(k * 1.3 + dz * 90)
            ring.append((x + (.022 + o + wob) * math.copysign(abs(ss) ** .75, ss), y + (.060 + o + wob) * math.copysign(abs(cc) ** .75, cc), z + dz))
        cr.append(ring)
    loft(cr, cuff, False)
    loft([[(x + (.012) * math.sin(2 * math.pi * k / n), y + .05 * math.cos(2 * math.pi * k / n), z + .010) for k in range(n)], cr[0]], 'coal', False)
    # loop, and what sticks out on top
    tube(smooth_path([(x, y + .05, z - .01), (x, y + .052, z + .03), (x, y + .044, z + .05), (x, y + .036, z + .03), (x, y + .04, z - .01)], 5), .0028, wool, 6)
    P = smooth_path([(x, y - .02, z - .05), (x + .004, y - .025, z + .045), (x + .008, y - .034, z + .066), (x + .010, y - .052, z + .066), (x + .011, y - .058, z + .050)], 6)
    tube(P, .0052, 'wrap1', 10)


def wreath(r=.26):
    pts = [(r * math.cos(a), 0, r * math.sin(a)) for a in [2 * math.pi * i / 14 for i in range(15)]]
    garland(pts, .055, 30, True, 3)
    bow((0, -.07, -r - .03), .13, 'ribbonred')


def tree(h=2.35, r=.95, lights=130):
    """Christmas tree: trunk, tiers of drooping branches, baubles, a chain of lights, a bent star."""
    cyl((0, 0, 0), (0, 0, h * .9), .05, 'bark', 10, .015)
    lathe((0, 0, 0), [(.24, 0), (.27, .26), (.25, .26), (.23, .1), (0, .1)], 'copper', 24)
    tiers = 13
    for t in range(tiers):
        f = t / (tiers - 1)
        z = .42 + (h - .55) * f
        R = r * (1 - f) ** .85 + .07
        n = int(8 + 14 * (1 - f))
        for i in range(n):
            a = 2 * math.pi * (i + (t % 2) * .5) / n + rnd.uniform(-.1, .1)
            L = R * rnd.uniform(.88, 1.06)
            ca, sa = math.cos(a), math.sin(a)
            wid = .10 + .12 * (1 - f)
            rows = []
            for k in range(6):
                q = k / 5
                x = L * q
                dz = .10 * (1 - f) * math.sin(q * 2.2) - .20 * q * q * (1 - f * .5)
                w = wid * (1 - q) ** .6 * (.75 + .35 * (k % 2)) + .004
                rows.append((x, w, z + dz))
            v, fc, uv = [], [], []
            for x, w, zz in rows:
                for s, dd in ((-1, -.045), (0, .02), (1, -.045)):
                    v.append((ca * x - sa * w * s, sa * x + ca * w * s, zz + dd))
            for k in range(5):
                for s in range(2):
                    q = (k * 3 + s, k * 3 + s + 1, k * 3 + s + 4, k * 3 + s + 3)
                    fc.append(q)
                    uv.append([(v[j][0] * 2 + v[j][2], v[j][1] * 2) for j in q])
            add(v, fc, 'needles', uv, False, closed=False)
    for i in range(lights):
        f = i / lights
        a = f * 2 * math.pi * 8
        R = (r * (1 - f) ** .85 + .07) * .93
        ball((R * math.cos(a), R * math.sin(a), .34 + (h - .5) * f), .018, BULBS[i % 5], 6, 5)
    for i in range(46):
        f = rnd.random() ** 1.3 * .92
        a = rnd.uniform(0, 6.28)
        R = (r * (1 - f) ** .85 + .05) * .9
        p = (R * math.cos(a), R * math.sin(a), .28 + (h - .55) * f)
        m = rnd.choice(['copper', 'brass', 'chrome', 'fab_wine', 'cabinet'])
        ball(p, rnd.uniform(.03, .048), m, 12, 8)
        cyl((p[0], p[1], p[2] + .03), (p[0], p[1], p[2] + .06), .008, 'brass', 6)
    with at((.02, 0, h + .02), ry=9):
        star((0, 0, 0), .15, 'starlight', .04)


def pine(h=6., r=1.6, tiers=7, snow=True, seed=1):
    q = random.Random(seed)
    cyl((0, 0, -.3), (0, 0, h * .8), h * .025, 'bark', 8, .03)
    for t in range(tiers):
        f = t / tiers
        z = h * .13 + h * .87 * f
        R = r * (1 - f) ** .9
        H = h * .87 / tiers * 1.75
        seg = 18
        for mat, up, sc in ((('needles2', 0, 1),) + ((('snow', .035 * h / 6, .86),) if snow else ())):
            v = [(0, 0, z + H + up)]
            for ring, (rr, zz) in enumerate(((.5, .5), (1., .0))):
                for i in range(seg):
                    a = 2 * math.pi * i / seg + t
                    jag = (1.12 if i % 2 else .82) if ring else 1.
                    w = q.uniform(.93, 1.07)
                    droop = -.10 * R if ring and i % 2 else 0
                    v.append((math.cos(a) * R * rr * jag * w * sc, math.sin(a) * R * rr * jag * w * sc, z + H * zz + droop * sc + up * (1.6 if ring == 0 else 1)))
            fc = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)] + [(1 + i, 1 + seg + i, 1 + seg + (i + 1) % seg, 1 + (i + 1) % seg) for i in range(seg)]
            add(v, fc, mat, [[(v[j][0], v[j][1] + v[j][2]) for j in g] for g in fc], False, closed=False)


def tv():
    """Big old set in its own walnut cabinet with ears; screen 1.28 x 0.72, centre at z=1.06."""
    box((0, .02, .24), (1.7, .5, .36), 'darkwood')
    legs(1.7, .5, .08, .04, 'brass')
    for s in (-1, 1):
        cupboard_front(s * .42, .8, .09, .40, -.23, 'wood', -s)
    # cabinet around the screen
    b2(-.80, -.64, -.25, .27, .46, 1.56, 'wood')
    b2(.64, .86, -.25, .27, .46, 1.56, 'wood')
    b2(-.64, .64, -.25, .27, 1.42, 1.56, 'wood')
    b2(-.64, .64, -.25, .27, .46, .70, 'wood')
    b2(-.64, .64, .1, .27, .7, 1.42, 'black')
    for a, b, c, d in ((-.665, .665, .67, .715), (-.665, .665, 1.405, 1.45), (-.665, -.62, .67, 1.45), (.62, .665, .67, 1.45)):
        b2(a, b, -.268, -.2, c, d, 'black')
    for i in range(9):
        b2(-.55, .3, -.254, -.24, .50 + i * .017, .508 + i * .017, 'black')
    for x, z, r in ((.75, 1.30, .045), (.75, 1.16, .045), (.75, 1.03, .022), (.75, .96, .022)):
        cyl((x, -.25, z), (x, -.285, z), r, 'brass', 18)
        box((x, -.29, z), (.008, .012, r * 1.7), 'black')
    ball((.55, -.255, .56), .012, 'bulb_r', 8, 6)
    ball((0, .0, 1.56), (.07, .07, .04), 'black')
    for s in (-1, 1):
        cyl((0, 0, 1.58), (s * .34, .02, 2.05), .006, 'chrome', 6)
        ball((s * .34, .02, 2.05), .012, 'chrome', 8, 6)


def computer():
    """Beige machine; screen .36 x .27 centred at (-.05,-.17,.40)."""
    box((-.05, .04, .06), (.5, .42, .12), 'beige')
    box((.08, -.175, .075), (.16, .012, .035), 'beige2')
    box((.08, -.183, .075), (.12, .006, .006), 'black')
    box((-.22, -.176, .06), (.05, .008, .015), 'black')
    box((-.05, .02, .145), (.24, .24, .05), 'beige2')
    x, z = -.05, .40
    for a, b, c, d in ((x - .25, x - .18, .17, .63), (x + .18, x + .25, .17, .63), (x - .18, x + .18, .535, .63), (x - .18, x + .18, .17, .265)):
        b2(a, b, -.2, -.02, c, d, 'beige')
    with at((x, -.02, z)):
        loft([[(-.25, 0, -.23), (.25, 0, -.23), (.25, 0, .23), (-.25, 0, .23)], [(-.25, .06, -.22), (.25, .06, -.22), (.25, .06, .22), (-.25, .06, .22)], [(-.15, .3, -.13), (.15, .3, -.13), (.15, .3, .15), (-.15, .3, .15)]], 'beige', True, False)
    for i in range(7):
        b2(x - .1, x + .1, .06 + i * .03, .072 + i * .03, .615 - i * .012, .63 - i * .012, 'beige2')
    b2(x - .19, x + .19, -.10, -.09, .26, .54, 'black')
    ball((x + .21, -.203, .2), .007, 'bulb_g', 8, 6)
    ball((x + .15, -.203, .2), .010, 'beige2', 8, 6)
    with at((-.05, -.38, 0), rx=4):
        box((0, 0, .018), (.46, .17, .03), 'beige')
        for r in range(4):
            for i in range(13):
                box((-.198 + i * .033, .052 - r * .035, .038), (.027, .028, .014), 'white' if (i + r) % 5 else 'beige2')
        box((0, -.09 + .012, .038), (.2, .02, .012), 'white')
    tube(smooth_path([(-.28, .1, .03), (-.4, .2, .02), (-.45, .3, 0)]), .006, 'black', 6)


def phone_base():
    loft([[(-.12, -.1, 0), (.12, -.1, 0), (.12, .09, 0), (-.12, .09, 0)], [(-.11, -.085, .035), (.11, -.085, .035), (.11, .085, .05), (-.11, .085, .05)], [(-.07, .0, .095), (.07, .0, .095), (.07, .07, .1), (-.07, .07, .1)]], 'fab_green', True, False)
    with at((0, -.045, .062), rx=36):
        cyl((0, 0, 0), (0, 0, .012), .058, 'brass', 24)
        cyl((0, 0, .012), (0, 0, .015), .022, 'paper', 16)
        for i in range(10):
            a = math.radians(-50 + i * 30)
            cyl((.041 * math.cos(a), .041 * math.sin(a), .011), (.041 * math.cos(a), .041 * math.sin(a), .0135), .0085, 'black', 10)
    for s in (-1, 1):
        for y in (.012, .062):
            box((s * .055, y, .11), (.012, .012, .03), 'brass')


def handset():
    """Origin in the middle of the grip."""
    tube(smooth_path([(-.095, 0, -.012), (-.07, 0, .012), (0, 0, .02), (.07, 0, .012), (.095, 0, -.012)]), .014, 'fab_green', 10)
    for s in (-1, 1):
        lathe((s * .095, 0, -.034), [(.024, 0), (.03, .008), (.026, .03), (0, .034)], 'fab_green', 16)


def boiler():
    lathe((0, 0, .12), [(.5, 0), (.52, .04), (.52, 1.3), (.42, 1.46), (.15, 1.52), (0, 1.52)], 'iron', 28)
    for z in (.25, .75, 1.3):
        lathe((0, 0, z), [(.525, -.02), (.54, -.015), (.54, .015), (.525, .02)], 'copper', 28)
    for i in range(3):
        a = 2.09 * i + .5
        box((.36 * math.cos(a), .36 * math.sin(a), .06), (.1, .1, .14), 'iron')
    b2(-.2, .2, -.60, -.42, .32, .66, 'iron')
    for i in range(5):
        b2(-.15, .15, -.612, -.598, .37 + i * .052, .393 + i * .052, 'ember')
    lathe((.0, -.52, 1.05), [(0, 0)], 'brass', 6) if False else None
    cyl((0, -.5, 1.02), (0, -.56, 1.02), .08, 'brass', 24)
    cyl((0, -.56, 1.02), (0, -.566, 1.02), .07, 'paper', 24)
    box((.012, -.57, 1.035), (.006, .005, .055), 'berry', r=(0, 30, 0))
    tube(smooth_path([(0, 0, 1.6), (0, 0, 2.1), (.1, .1, 2.35), (.6, .5, 2.42)], 5), .13, 'steel', 14)


def bookshelf(w, h, d=.32, rows=5, mat='darkwood', fill=True):
    t = .03
    for s in (-1, 1):
        box((s * (w / 2 - t / 2), 0, h / 2), (t, d, h), mat)
    box((0, d / 2 - .01, h / 2), (w - .02, .015, h - .02), mat)
    box((0, 0, h + .02), (w + .06, d + .04, .045), mat)
    b2(-w / 2, w / 2, -d / 2 + .01, d / 2, 0, .1, mat)
    ph = (h - .1) / rows
    for i in range(rows):
        z = .1 + ph * i
        box((0, 0, z + t / 2), (w - 2 * t, d - .01, t), mat)
        if fill:
            books(-w / 2 + t + .01, w / 2 - t - .01, .02, z + t, ph - t - .02, d * .7)


def pudding(z=0):
    plate(0, 0, z, .2)
    ball((0, 0, z + .11), (.13, .13, .11), 'pudding', 20, 12)
    lathe((0, 0, z + .13), [(.128, 0), (.13, .015), (.09, .075), (.04, .1), (0, .105)], 'icing', 20)
    for a in (0, 2, 4):
        ball((.02 * math.cos(a), .02 * math.sin(a), z + .24), .013, 'berry', 8, 6)
    box((.05, 0, z + .24), (.09, .035, .006), 'leaf', r=(0, 12, 0))
    box((-.05, .01, z + .24), (.09, .035, .006), 'leaf', r=(0, -12, 20))


def gingerhouse():
    box((0, 0, .01), (.5, .4, .02), 'pale')
    prism([(-.14, -.1, .02), (.14, -.1, .02), (.14, -.1, .17), (0, -.1, .3), (-.14, -.1, .17)], (0, .2, 0), 'gingerbread')
    for s in (-1, 1):
        box((s * .088, 0, .245), (.22, .27, .014), 'gingerbread', r=(0, s * 43, 0))
        box((s * .09, 0, .256), (.21, .27, .012), 'icing', r=(0, s * 43, 0))
        for i in range(4):
            ball((s * .09, -.1 + i * .065, .262), .012, BULBS[i % 4], 8, 6)
        box((s * .08, -.104, .11), (.05, .008, .05), 'icing')
    box((0, -.104, .07), (.06, .008, .1), 'pudding')
    box((.09, .05, .31), (.045, .045, .11), 'gingerbread')
    for x, y in ((-.2, -.13), (.2, -.1), (.19, .12)):
        lathe((x, y, .02), [(.045, 0), (.0, .13)], 'leaf', 8)


def shoe(x, y, rz, mat):
    with at((x, y, 0), rz=rz):
        puff((0, -.04, .045), (.1, .27, .09), mat, .6, 12, 8)
        lathe((0, .05, .05), [(.05, 0), (.052, .2), (.045, .2), (0, .1)], mat, 14)


def coat(x, z, mat, y=-.09):
    loft([[(x + rx * math.cos(a), y + ry * math.sin(a), z + dz) for a in [6.283 * i / 14 for i in range(14)]] for rx, ry, dz in ((.17, .07, -.95), (.16, .065, -.6), (.15, .06, -.25), (.13, .05, -.1), (.04, .03, 0))], mat)
    for s in (-1, 1):
        tube(smooth_path([(x + s * .12, y, z - .13), (x + s * .19, y - .01, z - .35), (x + s * .18, y - .02, z - .66)]), .042, mat, 10)
