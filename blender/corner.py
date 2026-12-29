"""The living room corner: television, floor lamp, bookcase and what lies on them, modelled for a close look."""
from kit import *
from furniture import smooth_path


def rrect(w, h, r, n=5):
    """Rounded rectangle in the x/z plane, counter-clockwise seen from the front (-y)."""
    p = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            p.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return p


def frame_loft(sections, mat, cx=0, cz=0, caps=False, smooth=True):
    """sections: (width, height, radius, y). A box with rounded corners that changes along y."""
    loft([[(cx + x, y, cz + z) for x, z in rrect(w, h, max(r, .0005))] for w, h, r, y in sections], mat, caps, smooth)


def ring_uv(sections, mat, cx=0, cz=0):
    """Like frame_loft, but the wood runs along each side: used for veneer."""
    k = tl(mat)
    rs = [[(cx + x, y, cz + z) for x, z in rrect(w, h, max(r, .0005))] for w, h, r, y in sections]
    n = len(rs[0])
    v = [p for r in rs for p in r]
    f, uv = [], []
    acc = 0
    per = [0]
    for i in range(n):
        per.append(per[-1] + (Vector(rs[0][i]) - Vector(rs[0][(i + 1) % n])).length)
    for j in range(len(rs) - 1):
        d = (Vector(rs[j][0]) - Vector(rs[j + 1][0])).length
        for i in range(n):
            i2 = (i + 1) % n
            f.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
            uv.append([(per[i] * k, acc * k), (per[i + 1] * k, acc * k), (per[i + 1] * k, (acc + d) * k), (per[i] * k, (acc + d) * k)])
        acc += d
    add(v, f, mat, uv, True, closed=False)


def book(w, h, d, cell, paper=False):
    """One book standing on z=0, spine towards -y, centred on x. cell = binding on the books sheet."""
    cu, cv = (cell % 8) / 8, 1 - (cell // 8 + 1) / 4
    U = lambda u, v: (cu + u / 8, cv + v / 4)
    b = .0028 if not paper else .0006        # thickness of the boards
    n = 6
    hw = w / 2
    # the binding, as one strip: back cover, rounded spine, front cover (outside), then its inside
    bulge = min(.006, w * .16) if not paper else .0008
    prof = [(-hw, d), (-hw, d * .5), (-hw, .010), (-hw + .0012, .006), (-hw, .002)]
    jacket = cell % 5 in (1, 4) and cell % 7 != 3 and cell < 29
    us = [(.95, .93), (.93, .92), (.92, .91), (.91, .90)] if jacket else [(1., .62), (.62, .28), (.28, .265), (.265, .25)]
    for i in range(1, n):
        a = math.pi * i / n
        prof.append((-hw * math.cos(a), .002 - bulge * math.sin(a)))
    us += [(.25 * i / n, .25 * (i + 1) / n) for i in range(n)]
    prof += [(hw, .002), (hw - .0012, .006), (hw, .010), (hw, d * .5), (hw, d)]
    us += [(.25, .265), (.265, .28), (.28, .62), (.62, 1.)]
    m = len(prof)
    v = [(x, y, 0) for x, y in prof] + [(x, y, h) for x, y in prof]
    f, uv = [], []
    for i in range(m - 1):
        u0, u1 = us[i]
        f.append((i, i + 1, i + 1 + m, i + m))
        uv.append([U(u0, 0), U(u1, 0), U(u1, 1), U(u0, 1)])
    add(v, f, 'books', uv, True, closed=False)
    # thickness of the boards, seen from above and in front
    for s in (-1, 1):
        x0, x1 = s * hw, s * (hw - b)
        t = [(x0, 0, 0), (x1, 0, 0), (x1, d, 0), (x0, d, 0), (x0, 0, h), (x1, 0, h), (x1, d, h), (x0, d, h)]
        q = [(4, 5, 6, 7), (0, 1, 2, 3), (3, 2, 6, 7), (1, 2, 6, 5)]
        add(t, q, 'books', [[U(.5, .5), U(.51, .5), U(.51, .6), U(.5, .6)]] * 4, False, closed=False)
    # spine top: the hollow back
    top = [(x, y, z) for z in (.0005, h - .0005) for x, y in prof[4:4 + n + 1]]
    for k in (0, n + 1):
        add([top[k + i] for i in range(n + 1)], [tuple(range(n + 1))], 'books', [[U(.12, .5)] * (n + 1)], False, closed=False)
    # the block of pages, its top a little hollow
    in_ = .0035 if not paper else 0.
    y0, y1 = .003, d - in_ * 1.3
    px = hw - b
    z0, z1 = in_, h - in_
    P = [(-px, y0, z0), (px, y0, z0), (px, y1, z0), (-px, y1, z0), (-px, y0, z1), (px, y0, z1), (px, y1, z1), (-px, y1, z1)]
    k = 1 / .2
    add(P, [(4, 5, 6, 7), (2, 3, 7, 6), (3, 2, 1, 0)], 'pages',
        [[(P[i][1] * k, P[i][0] * k * 3.1) for i in (4, 5, 6, 7)], [(P[i][2] * k, P[i][0] * k * 3.1) for i in (2, 3, 7, 6)], [(P[i][1] * k, P[i][0] * k * 3.1) for i in (3, 2, 1, 0)]], False, closed=False)
    if not paper:
        for z in (z1 + .0008, z0 - .0008):                                  # head and tail band
            tube([(-px * .9, y0 - .001, z), (px * .9, y0 - .001, z)], .0014, 'fab_red' if cell % 3 else 'fab_cream', 5)


def round_prof(p):
    return [(max(q[0], 0), q[2]) for q in smooth_path([(a, 0, b) for a, b in p], 6)]


def globe(r, nu=64, nv=32):
    v = [(r * math.sin(math.pi * j / nv) * math.cos(2 * math.pi * i / nu), r * math.sin(math.pi * j / nv) * math.sin(2 * math.pi * i / nu), -r * math.cos(math.pi * j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    q = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    add(v, q, 'globe', [[((k % (nu + 1)) / nu, (k // (nu + 1)) / nv) for k in t] for t in q], True, closed=False)


SETS = [29, 30, 31]


def shelf_of_books(x0, x1, z, height, depth, y_front, seed, stop=None):
    """Fills a shelf the way a family does: runs of upright books, some leaning, a flat pile, gaps."""
    r = random.Random(seed)
    x = x0 + .004
    deck = []

    def deal():
        if not deck:
            deck.extend(range(29))
            r.shuffle(deck)
        return deck.pop()
    end = stop or x1
    run = 0
    while x < end - .02:
        if r.random() < .035 and end - x > .28:                 # a flat pile, with something short on top
            hsum = 0
            pw = r.uniform(.19, .23)
            for i in range(r.randint(2, 4)):
                t, l = r.uniform(.018, .042), pw * r.uniform(.86, 1.0)
                if hsum + t > height * .7:
                    break
                with at((x + pw / 2 + r.uniform(-.008, .008), y_front + r.uniform(0, .012), z + hsum), rz=r.uniform(-3, 3)):
                    with at((l / 2, 0, t / 2), ry=-90):
                        book(t, l, r.uniform(.13, .16), deal())
                hsum += t + .0006
            x += pw + .012
            continue
        cell = deal()
        if r.random() < .05 and end - x > .16:                  # the encyclopedia, together
            for c in SETS:
                with at((x + .021, y_front + .004, z)):
                    book(.041, min(.262, height - .02), .19, c)
                x += .0418
            continue
        paper = r.random() < .22
        w = r.uniform(.012, .026) if paper else r.uniform(.018, .046)
        h = min(height - .014, r.uniform(.175, .195) if paper else r.choice([r.uniform(.195, .225), r.uniform(.215, .25), r.uniform(.235, .285)]))
        d = h * r.uniform(.62, .70)
        d = min(d, depth - .02)
        push = r.choice([0, 0, 0, .004, .010, .022, r.uniform(0, .03)])
        lean = 0
        if run <= 0 and r.random() < .10 and x > x0 + .1:
            lean = r.uniform(4, 11)                             # leans on its neighbour to the left
        if lean:
            s = math.sin(math.radians(lean))
            with at((x + w / 2 + h * s, y_front + push, z + math.sin(math.radians(lean)) * 0), ry=0):
                with at((-w / 2 * 0, 0, 0), ry=-lean):
                    book(w, h, d, cell, paper)
            x += w / math.cos(math.radians(lean)) + h * s + .002
            run = 4
        else:
            with at((x + w / 2, y_front + push, z), rz=r.uniform(-.8, .8)):
                book(w, h, d, cell, paper)
            x += w + r.uniform(.0004, .0022)
            run -= 1
        if r.random() < .03:
            x += r.uniform(.03, .07)


def bookcase():
    """Low walnut bookcase: 1.2 wide, three shelves, face frame, plinth, real backboards."""
    W, H, D, t = 1.2, 1.24, .32, .022
    rows = 3
    with Obj('Body', bevel=.0022):
        for s in (-1, 1):
            box((s * (W / 2 - t / 2), 0, H / 2), (t, D, H), 'darkwood')
        for s in (-1, 1):
            box((s * (W / 2 - .02), -D / 2 - .004, H / 2 + .03), (.044, .02, H - .06), 'darkwood')
        box((0, -D / 2 - .004, H - .03), (W, .021, .06), 'darkwood')
        for i in range(8):
            w = (W - 2 * t) / 8
            box((-W / 2 + t + w * (i + .5), D / 2 - .006, H / 2), (w - .0015, .009, H - .02), 'darkwood')
        box((0, -.008, H + .012), (W + .05, D + .05, .024), 'darkwood')
        box((0, -.004, H - .006), (W + .025, D + .025, .014), 'darkwood')
        box((0, -D / 2 + .004, .045), (W, .02, .09), 'darkwood')
        box((0, -D / 2 - .012, .012), (W + .02, .02, .024), 'darkwood')
        ph = (H - .06 - .1) / rows
        for i in range(rows):
            box((0, .0, .1 + ph * i - .011), (W - 2 * t - .001, D - .012, .022), 'darkwood')
    ph = (H - .06 - .1) / rows
    with Obj('Books', sharp=50):
        for i in range(rows):
            shelf_of_books(-W / 2 + .045, W / 2 - .045, .1 + ph * i, ph - .024, D, -D / 2 + .02 + .012 * (i % 2), 40 + i * 7, stop=W / 2 - .30 if i == 0 else W / 2 - .05)
    top = H + .024
    with Obj('Top'):
        # stoneware vase with rose hips
        lathe((-.36, .02, top), round_prof([(.0, 0), (.046, 0), (.05, .004), (.062, .03), (.074, .075), (.073, .11), (.058, .15), (.036, .178), (.029, .20), (.031, .222), (.038, .235), (.035, .236), (.028, .222), (.025, .2), (.03, .18), (0, .16)]), 'stoneware', 64)
        r = random.Random(5)
        for i in range(11):
            a, l = i * 2.4 + r.uniform(-.3, .3), r.uniform(.24, .42)
            o = r.uniform(.09, .24)
            P = smooth_path([(-.36, .02, top + .12), (-.36 + .02 * math.cos(a), .02 + .02 * math.sin(a), top + .24), (-.36 + o * .5 * math.cos(a), .02 + o * .5 * math.sin(a), top + .24 + l * .55), (-.36 + o * math.cos(a + .2), .02 + o * math.sin(a + .2), top + .24 + l * .8)], 7)
            tube(P, lambda t: .0022 - .0014 * t, 'bark', 6)
            for k in range(r.randint(4, 8)):
                p = P[r.randint(len(P) // 2, len(P) - 1)]
                q = p + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.1, 1))).normalized() * r.uniform(.014, .03)
                tube([tuple(p), tuple(q)], .0006, 'bark', 4)
                ball(tuple(q), (.0052, .0052, .0066), 'berry', 10, 7)
                cyl(tuple(q + Vector((0, 0, .005))), tuple(q + Vector((0, 0, .0085))), .0016, 'bark', 5, .0004)
        # a pile of two books, reading glasses on them, a brass bell
        z = top
        for i, (w, l, d, c, a) in enumerate(((.036, .235, .165, 5, 84), (.024, .20, .14, 22, 97))):
            with at((.03 + i * .01, -.02, z), rz=a):
                with at((l / 2, 0, w / 2), ry=-90):
                    book(w, l, d, c)
            z += w + .0006
        with at((.04, -.095, z), rz=22):
            for s in (-1, 1):
                pts = [(s * .034 + .024 * math.cos(a), .0, .020 + .019 * math.sin(a)) for a in [2 * math.pi * i / 22 for i in range(23)]]
                tube(pts, .0013, 'brass', 6)
                tube(smooth_path([(s * .058, 0, .025), (s * .061, .05, .024), (s * .058, .115, .014), (s * .056, .135, .002)]), .0011, 'brass', 6)
            tube(smooth_path([(-.011, 0, .024), (0, -.002, .029), (.011, 0, .024)]), .0012, 'brass', 6)
    with Obj('Globe'):
        c = (.42, .0, top)
        lathe(c, [(0, 0), (.066, 0), (.068, .004), (.064, .010), (.03, .016), (.012, .026), (.009, .05), (.012, .058), (0, .06)], 'darkwood', 36)
        with at((c[0], c[1], c[2] + .185), rx=0, ry=23):
            globe(.105)
            arc = [(-.116 * math.cos(a), 0, .116 * math.sin(a)) for a in [math.pi * i / 24 - math.pi / 2 for i in range(25)]]
            for dy in (-.004, .004):
                tube([(x, dy, z) for x, y, z in arc], .0016, 'brass', 6)
            tube(arc, .003, 'brass', 6)
            cyl((0, 0, .1), (0, 0, .122), .003, 'brass', 10)
            cyl((0, 0, -.122), (0, 0, -.1), .003, 'brass', 10)
        cyl((c[0], c[1], c[2] + .05), (c[0] + .0, c[1], c[2] + .072), .006, 'brass', 12)


def television_real(stand=True):
    """Large set of the early nineties: walnut veneer, dark bezel, bulging tube, one strip of controls."""
    sw, sh = .98, .55                   # picture
    cw, ch, cd = 1.36, .74, .46         # cabinet
    z0 = .47
    cz = z0 + ch / 2
    px = -.135                          # the tube sits left, controls right
    if stand:
        with Obj('Stand', bevel=.002):
            b2(-.74, .74, -.24, .24, .40, .428, 'darkwood')
            b2(-.74, .74, -.24, .24, .10, .124, 'darkwood')
            for x in (-.73, -.245, .245, .73):
                b2(x - .011, x + .011, -.235, .235, .124, .40, 'darkwood')
            b2(-.73, .73, .225, .236, .124, .40, 'darkwood')
            for s in (-1, 1):
                for y in (-.19, .19):
                    cyl((s * .66, y, .10), (s * .68, y * 1.05, 0), .021, 'darkwood', 18, .013)
                    cyl((s * .679, y * 1.048, .012), (s * .68, y * 1.05, 0), .0145, 'brass', 18, .0135)
            # one door left, tapes in the middle, open on the right
            b2(-.715, -.26, -.236, -.218, .128, .396, 'darkwood')
        with Obj('Standthings', bevel=.0008):
            lathe((-.29, -.242, .262), [(0, 0)], 'brass', 8) if False else None
            with at((-.292, -.236, .262), rx=90):
                lathe((0, 0, 0), [(.004, 0), (.004, .012), (.011, .016), (.012, .021), (.008, .025), (0, .026)], 'brass', 20)
            r = random.Random(3)
            x = -.225
            for i in range(17):                 # video tapes
                w = .0255
                if x > .19:
                    break
                with at((x + w / 2, r.uniform(-.004, .006), .124), rz=r.uniform(-.7, .7)):
                    b2(-w / 2 + .0006, w / 2 - .0006, -.205, -.085, 0, .188, ['book0', 'book6', 'paper', 'book1', 'book2', 'black', 'book3'][r.randrange(7)])
                    b2(-w / 2 + .004, w / 2 - .004, -.2062, -.2045, .03, .155, 'paper')
                    for k in range(r.randint(2, 4)):
                        b2(-w / 2 + .0085 + k * .0028, -w / 2 + .0095 + k * .0028, -.2066, -.206, .05 + r.uniform(0, .02), .10 + r.uniform(0, .04), 'coal')
                x += w
            # player on the right
            b2(.262, .712, -.21, .16, .132, .228, 'plastic')
            b2(.275, .50, -.2125, -.209, .172, .212, 'black')
            for i in range(5):
                b2(.53 + i * .032, .555 + i * .032, -.2135, -.209, .18, .188, 'steel')
            for i, k in enumerate((1, 1, 0, 1)):
                b2(.545 + i * .018, .547 + i * .018, -.2128, -.209, .199, .211, 'neon')
            for x in (.29, .68):
                cyl((x, -.18, .124), (x, -.18, .133), .012, 'black', 14)
            for z, m, a in ((.229, 'black', 2), (.2555, 'book1', -5)):
                with at((.44, -.06, z), rz=a):
                    b2(-.10, .10, -.06, .06, 0, .0255, m)
                    b2(-.09, .09, -.0606, -.059, .004, .0215, 'paper')
                    b2(-.07, .02, -.0610, -.060, .010, .0135, 'coal')
    with Obj('Cabinet', sharp=28):
        r = .020
        ring_uv([(cw - .05, ch - .05, r, cd / 2), (cw - .008, ch - .008, r, cd / 2 - .02), (cw, ch, r, cd / 2 - .04), (cw, ch, r, -cd / 2 + .008), (cw - .004, ch - .004, r, -cd / 2 + .002), (cw - .012, ch - .012, r * .8, -cd / 2),
                 (cw - .036, ch - .036, r * .5, -cd / 2), (cw - .040, ch - .040, r * .5, -cd / 2 + .002), (cw - .042, ch - .042, r * .5, -cd / 2 + .02)], 'wood', 0, cz)
        # back shell with vents
        frame_loft([(cw - .05, ch - .05, .02, cd / 2), (cw - .25, ch - .16, .05, cd / 2 + .03)], 'plastic', 0, cz, True)
        # front board: a plate with the hole for the tube
        hole = [(px + x, -cd / 2 + .018, cz + .012 + z) for x, z in rrect(sw + .088, sh + .088, .045)]
        prism([(-cw / 2 + .018, -cd / 2 + .018, z0 + .018), (cw / 2 - .018, -cd / 2 + .018, z0 + .018), (cw / 2 - .018, -cd / 2 + .018, z0 + ch - .018), (-cw / 2 + .018, -cd / 2 + .018, z0 + ch - .018)], (0, .012, 0), 'plastic', holes=[hole])
        # bezel, stepping back to the glass
        frame_loft([(sw + .100, sh + .100, .050, -cd / 2 + .019), (sw + .098, sh + .098, .050, -cd / 2 + .008), (sw + .090, sh + .090, .047, -cd / 2 + .003), (sw + .078, sh + .078, .042, -cd / 2 + .003), (sw + .070, sh + .070, .040, -cd / 2 + .008),
                    (sw + .018, sh + .018, .034, -cd / 2 + .040), (sw + .006, sh + .006, .032, -cd / 2 + .044), (sw + .002, sh + .002, .030, -cd / 2 + .060)], 'plastic', px, cz + .012)
    X = px + sw / 2 + .05 + .105
    f = -cd / 2 + .018
    with Obj('Controls', sharp=40):
        # control strip
        with at((X, f, cz + .012)):
            frame_loft([(.150, .640, .010, .001), (.150, .640, .010, -.0035), (.146, .636, .008, -.005)], 'black', 0, 0, True)
            # loudspeaker behind cloth
            frame_loft([(.132, .245, .008, -.005), (.132, .245, .008, -.010), (.128, .241, .007, -.012), (.120, .233, .005, -.012), (.118, .231, .004, -.008)], 'plastic', 0, -.180)
            sheet(lambda u, v: ((u - .5) * .119, -.0085 - .0022 * math.sin(math.pi * u) * math.sin(math.pi * v), -.180 + (v - .5) * .232), 10, 16, 'speaker', .119, .232)
            for i in range(30):
                b2(-.058, .058, -.0128, -.0112, -.180 - .113 + i * .0078, -.180 - .113 + i * .0078 + .0022, 'plastic')
            for z, rr in ((.232, .036), (.118, .036)):
                with at((0, -.005, z), rx=90):
                    lathe((0, 0, 0), [(rr * 1.18, 0), (rr * 1.18, .0014), (0, .0015)], 'steel', 48)
                    # knurled knob
                    n = 72
                    rings = []
                    for q, zz, kn in ((1., .0015, 0), (1., .003, 1), (.985, .017, 1), (.95, .0195, 0), (.90, .0205, 0), (.86, .0195, 0)):
                        rings.append([(rr * (q - (.022 if kn and i % 2 else 0)) * math.cos(2 * math.pi * i / n), rr * (q - (.022 if kn and i % 2 else 0)) * math.sin(2 * math.pi * i / n), zz) for i in range(n)])
                    loft(rings, 'black', False)
                    lathe((0, 0, .0185), [(rr * .87, 0), (rr * .8, .0012), (0, .0016)], 'steel', 48)
                    with at((0, 0, .0205), rz=35 if z > .2 else -60):
                        b2(-.0011, .0011, rr * .25, rr * .78, -.0006, .0006, 'paper')
                for i in range(13):               # printed scale
                    a = math.radians(225 - i * 22.5)
                    rad = rr * 1.36
                    c = (rad * math.cos(a), -.0053, z + rad * math.sin(a))
                    box(c, (.0012, .0006, .005 if i % 3 else .008), 'paper', r=(0, 90 - math.degrees(a), 0))
                    if z > .2 and i < 12 and i % 2 == 0:
                        text(str(2 + i), (rr * 1.64 * math.cos(a), -.0053, z + rr * 1.64 * math.sin(a)), .0095, 'paper', .0001)
            for i, z in enumerate((.040, .018, -.004, -.026)):      # sliders
                box((.008, -.0052, z), (.082, .0012, .0028), 'coal')
                box((-.018 + i * .016 % .05, -.009, z), (.007, .008, .012), 'steel')
                box((-.056, -.0053, z), (.014, .0005, .0018), 'paper')
            with at((.036, -.005, -.324 + .016), rx=90):
                lathe((0, 0, 0), [(.0085, 0), (.0085, .004), (.0075, .0052), (0, .0054)], 'steel', 28)
            with at((-.036, -.005, -.308), rx=90):
                lathe((0, 0, 0), [(.0025, 0), (.0024, .0012), (0, .0018)], 'bulb_r', 12)
            text('CONTRAST', (.008, -.0052, .0505), .0052, 'paper', .0001) if False else None
        # a small maker's plate without a maker: a five-pointed star
        with at((px, -cd / 2 + .0055, z0 + .040)):
            star((0, 0, 0), .010, 'brass', .002)
    top = z0 + ch
    with Obj('Tvtop'):
        # rabbit ears on a crocheted mat
        n = 72
        rg = [[((q + (.006 * math.sin(i * math.pi / 3) if q > .1 else 0)) * math.cos(2 * math.pi * i / n) + .1, (q + (.006 * math.sin(i * math.pi / 3) if q > .1 else 0)) * math.sin(2 * math.pi * i / n) * .8, top + .0012 + .0008 * math.sin(i * 1.3) * (q > .05)) for i in range(n)] for q in (.135, .1, .06, .02, .001)]
        loft(rg, 'fab_cream', False)
        lathe((.1, 0, top + .002), [(0, 0), (.055, 0), (.057, .006), (.05, .02), (.03, .032), (.012, .037), (0, .038)], 'plastic', 36, sc=(1.1, .9))
        for s, l, a in ((-1, .50, 38), (1, .56, 31)):
            d = Vector((s * math.sin(math.radians(a)), .08, math.cos(math.radians(a))))
            p = Vector((.1 + s * .016, 0, top + .034))
            ball(tuple(p), .0065, 'black', 12, 8)
            for i, (a0, a1, rr) in enumerate(((0, .4, .0028), (.4, .72, .0021), (.72, 1., .0015))):
                cyl(tuple(p + d * l * a0), tuple(p + d * l * a1), rr, 'chrome', 10)
            ball(tuple(p + d * l), .0036, 'chrome', 10, 8)
        # a framed snapshot and a remote control
        with at((-.44, -.03, top), rz=14):
            with at((0, 0, .002), rx=-12):
                for a in ((-.064, .064, 0, .014), (-.064, .064, .15, .164)):
                    b2(a[0], a[1], -.006, .006, a[2], a[3], 'brass')
                for x in (-.057, .057):
                    b2(x - .007, x + .007, -.006, .006, .012, .152, 'brass')
                box((0, .001, .082), (.102, .004, .14), 'pic3')
            with at((0, .062, .0), rx=20):
                b2(-.018, .018, -.0015, .0015, 0, .11, 'black')
        with at((.44, -.12, top), rz=-24):
            puff((0, 0, .010), (.052, .175, .019), 'plastic', .3, 24, 10)
            for i in range(3):
                for j in range(6):
                    lathe((-.014 + i * .014, -.062 + j * .017, .0188), [(.0042, 0), (.0040, .0014), (0, .0018)], ['steel', 'steel', 'berry'][0 if i or j < 5 else 2], 12)
    with Obj('Cord'):
        tube(smooth_path([(.50, .24, .60), (.58, .262, .40), (.62, .27, .18), (.72, .262, .03), (.92, .268, .012), (1.10, .27, .06), (1.14, .274, .26)], 10), .0032, 'black', 8)
    with Obj('Screen', raw=True):
        nu, nv = 24, 16
        def fn(u, v):
            a, b = 2 * u - 1, 2 * v - 1
            return (px + a * (sw / 2 + .004), -cd / 2 + .030 + .026 * (a * a * .62 + b * b * .38), cz + .012 + b * (sh / 2 + .004))
        v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        q = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        add(v, q, 'screenoff', [[((k % (nu + 1)) / nu, (k // (nu + 1)) / nv) for k in t] for t in q], True, closed=False)


def floor_lamp_real():
    """Turned walnut standard lamp, linen drum shade on a wire carrier. The bulb hangs at z = 1.42."""
    with Obj('Lampstand', sharp=50):
        lathe((0, 0, 0), [(0, 0), (.145, 0), (.150, .006), (.148, .014), (.128, .024), (.120, .034), (.06, .044), (.040, .058), (.030, .080), (.036, .090), (.036, .098), (.024, .110), (.019, .15), (.018, .40), (.021, .62), (.030, .66), (.033, .675), (.030, .69), (.021, .70),
                          (.018, .74), (.017, 1.02), (.019, 1.14), (.027, 1.16), (.029, 1.17), (.024, 1.184), (.013, 1.19), (0, 1.19)], 'darkwood', 40)
        lathe((0, 0, 1.19), [(.013, 0), (.013, .012), (.007, .016), (.007, .10), (.017, .105), (.0175, .15), (.015, .155), (0, .155)], 'brass', 28)
        cyl((.0175, 0, 1.31), (.040, 0, 1.31), .0022, 'brass', 8)
        ball((.041, 0, 1.31), .0045, 'brass', 10, 8)
        # wire carrier
        for z, rr in ((1.262, .222), (1.532, .150)):
            tube([(rr * math.cos(a), rr * math.sin(a), z) for a in [2 * math.pi * i / 48 for i in range(49)]], .0016, 'brass', 6)
        for i in range(3):
            a = i * 2 * math.pi / 3 + .3
            tube([(0, 0, 1.345), (.05 * math.cos(a), .05 * math.sin(a), 1.35), (.150 * math.cos(a), .150 * math.sin(a), 1.532)], .0014, 'brass', 6)
    with Obj('Bulb'):
        lathe((0, 0, 1.345), [(.013, 0), (.0135, .012), (.018, .03), (.029, .055), (.031, .075), (.026, .094), (.014, .106), (0, .109)], 'filament', 24)
    with Obj('Shade', sharp=60):
        n = 96
        def rr(t):
            return .226 + (.153 - .226) * t
        H0, H1 = 1.255, 1.540
        # faint pleats of hand-stretched cloth between the seams
        for d in (0, -.0012):
            rg = [[((rr(t) + d + .0010 * math.sin(i * math.pi / 8) * math.sin(math.pi * t)) * math.cos(2 * math.pi * i / n), (rr(t) + d + .0010 * math.sin(i * math.pi / 8) * math.sin(math.pi * t)) * math.sin(2 * math.pi * i / n), H0 + (H1 - H0) * t) for i in range(n)] for t in [k / 10 for k in range(11)]]
            loft(rg, 'linenshade', False, ulen=1.4)
    with Obj('Shadetrim', sharp=60):
        n = 96
        for z0, z1, r0, r1 in ((1.250, 1.266, .2285, .2245), (1.529, 1.544, .1570, .1535)):
            loft([[((q) * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for i in range(n)] for q, z in ((r0 - .003, z0), (r0 + .0006, z0), (r1 + .0006, z1), (r1 - .003, z1))], 'trimtape', False)
        for a in (.9, .9 + math.pi):
            tube([((.2272 + (.1540 - .2272) * t) * math.cos(a), (.2272 + (.1540 - .2272) * t) * math.sin(a), 1.262 + .27 * t) for t in [k / 8 for k in range(9)]], .0011, 'trimtape', 5)
    with Obj('Lampcord'):
        tube(smooth_path([(.0, .10, .012), (.02, .20, .0045), (-.05, .27, .0045), (.06, .295, .02), (.10, .305, .20), (.10, .305, .30)], 10), .0028, 'fab_brown', 8)


def paper_basket():
    """Wicker basket with rolls of wrapping paper left over from the afternoon."""
    n = 44
    with Obj('Basket', sharp=60):
        def rad(z):
            return .135 + .05 * math.sin(min(z / .34, 1) * math.pi * .62)
        rows = 40
        for j in range(rows):
            z = .012 + j * .0081
            pts = [((rad(z) + .0034 * (1 if (i + j) % 2 else -1)) * math.cos(math.pi * 2 * i / n), (rad(z) + .0034 * (1 if (i + j) % 2 else -1)) * math.sin(math.pi * 2 * i / n), z + .0012 * math.sin(i * 1.7 + j)) for i in range(n + 1)]
            tube(smooth_path(pts, 3), .0041, 'wicker', 5, False)
        for i in range(n):
            a = 2 * math.pi * i / n
            tube([(rad(z) * math.cos(a), rad(z) * math.sin(a), z) for z in (.004, .08, .16, .24, .335)], .0026, 'wicker', 5)
        for d in range(2):
            pts = [((rad(.335) + .007 * math.cos(k * .9 + d * math.pi)) * math.cos(k * 2 * math.pi / 90), (rad(.335) + .007 * math.cos(k * .9 + d * math.pi)) * math.sin(k * 2 * math.pi / 90), .338 + .007 * math.sin(k * .9 + d * math.pi)) for k in range(91)]
            tube(pts, .0068, 'wicker', 6, False)
        cyl((0, 0, .004), (0, 0, .010), .132, 'wicker', 28)
    r = random.Random(12)
    with Obj('Rolls', sharp=50):
        for x, y, tx, ty, h, m in ((-.05, .03, -.10, .05, .66, 'wrap0'), (.045, .05, .08, .09, .70, 'wrap3'), (.0, -.045, .03, -.10, .60, 'wrap2'), (-.07, -.05, -.16, -.02, .58, 'wrap4')):
            p, q = Vector((x, y, .015)), Vector((x + tx, y + ty, h))
            M, l = frame(tuple(p), tuple(q))
            with at(m=M):
                rr = r.uniform(.021, .027)
                lathe((0, 0, 0), [(rr, 0), (rr, l), (rr - .0015, l + .0004), (rr - .003, l - .001), (rr - .005, l), (rr - .0065, l - .0012), (.015, l), (.0145, l - .25)], m, 32)
                b2(rr - .0006, rr + .0008, -.002, .012, .002, l - .002, m)


def framed(w, h, mat, frame_='darkwood', t=.062):
    """Framed canvas, back to the wall (y = 0, facing -y)."""
    k = t / .062
    ring_uv([(w + 2 * t, h + 2 * t, .0004, -.002), (w + 2 * t, h + 2 * t, .0004, -.022), (w + 2 * t - .010 * k, h + 2 * t - .010 * k, .0004, -.030), (w + 2 * t - .030 * k, h + 2 * t - .030 * k, .0004, -.034), (w + 2 * t - .052 * k, h + 2 * t - .052 * k, .0004, -.029),
             (w + 2 * t - .070 * k, h + 2 * t - .070 * k, .0004, -.021), (w + .034, h + .034, .0004, -.019)], frame_)
    ring_uv([(w + .034, h + .034, .0004, -.019), (w + .026, h + .026, .0004, -.024), (w + .012, h + .012, .0004, -.023), (w - .004, h - .004, .0004, -.016), (w - .006, h - .006, .0004, -.010)], 'gilt')
    v = [(-w / 2, -.012, -h / 2), (w / 2, -.012, -h / 2), (w / 2, -.012, h / 2), (-w / 2, -.012, h / 2)]
    add(v, [(0, 1, 2, 3)], mat, [[(0, 0), (1, 0), (1, 1), (0, 1)]], False, closed=False)


def painting(w, h, mat):
    with at((0, 0, 0), ry=.7):                  # a finger's breadth from straight
        with Obj('Frame', sharp=25):
            framed(w, h, mat)


def pencil(p, rz, col):
    with at(p, rz=rz):
        with at((0, 0, .0036), ry=90):
            lathe((0, 0, 0), [(.0036, 0), (.0036, .132)], col, 6, False)
            lathe((0, 0, .132), [(.0036, 0), (.0011, .015)], 'toy_plain', 12)
            lathe((0, 0, .147), [(.0011, 0), (.0002, .005)], 'coal', 8)


def floor_toys():
    """What was dropped when supper was called: building bricks, a drawing, pencils."""
    r = random.Random(8)
    C = ['toy_red', 'toy_blue', 'toy_green', 'toy_yellow', 'toy_plain']
    with Obj('Bricks', bevel=.0016):
        def brick(x, y, z, rz, s, c):
            with at((x, y, z + s[2] / 2), rz=rz):
                box((0, 0, 0), s, c)
        L, S = (.09, .045, .03), (.045, .045, .03)
        for x, y, z, a, s, c in ((0, 0, 0, 8, L, 0), (.094, .013, 0, 8, L, 3), (.046, .007, .03, 9, L, 1), (.12, .016, .03, 6, S, 4), (.075, .012, .06, 24, S, 2), (-.12, -.06, 0, 63, L, 4), (-.02, -.13, 0, -28, L, 2), (.16, -.10, 0, 40, S, 0), (.24, -.02, 0, 77, L, 1), (.09, -.19, 0, 12, S, 3), (-.17, .07, 0, 30, S, 1), (.27, .11, 0, -15, L, 4)):
            brick(x, y, z, a, s, C[c])
        with at((.17, -.175, 0), rz=35):                    # a roof brick
            prism([(-.045, -.022, 0), (-.045, .022, 0), (-.045, 0, .022)], (.09, 0, 0), 'toy_red')
        with at((-.06, -.215, .0225), rz=-50):
            cyl((-.045, 0, 0), (.045, 0, 0), .0225, 'toy_yellow', 28)
    with Obj('Drawing'):
        with at((-.47, .03, 0), rz=-14):
            def f(u, v):
                lift = .018 * max(0, u + v - 1.55) ** 1.5 * 2.2 + .0016 * math.sin(u * 7) * math.sin(v * 5) + .0022
                return ((u - .5) * .297, (v - .5) * .21, lift)
            n = 14
            v = [f(i / n, j / n) for j in range(n + 1) for i in range(n + 1)]
            q = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
            add(v, q, 'draw1', [[((k % (n + 1)) / n, (k // (n + 1)) / n) for k in t] for t in q], True, closed=False)
    with Obj('Pencils', sharp=40):
        pencil((-.46, -.03, .0042), 24, 'toy_green')
        pencil((-.30, -.09, 0), -37, 'toy_red')
        pencil((-.33, .12, 0), 71, 'toy_blue')
        pencil((-.62, -.10, 0), 8, 'toy_yellow')
