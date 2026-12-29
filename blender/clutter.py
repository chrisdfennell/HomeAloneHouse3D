"""What a family of six leaves lying around, and the green vanity with a bowl one can look into."""
from kit import *
import furniture as F

NOTES = ('space', 'mountains', 'moon', 'dinosaur', 'rainbow', 'night', 'child_house', 'child_family', 'child_spider', 'child_snowman', 'calendar', 'packing', 'letter', 'homework', 'envelope', 'ticket')


def note(n, w, h, c=(0, 0, 0), rz=0, up=False, curl=.004):
    """A sheet; up: on a wall (front -Y, c = its middle), else lying (c = its middle)."""
    k = 8
    v, f, uv = [], [], []
    a, ca, sa = 0, math.cos(math.radians(rz)), math.sin(math.radians(rz))
    s0 = rnd.uniform(0, 6)
    for j in range(k + 1):
        for i in range(k + 1):
            u, t = i / k, j / k
            x, y = (u - .5) * w, (t - .5) * h
            lift = curl * (abs(2 * u - 1) ** 3 * (.6 + .5 * math.sin(s0 + 3 * t)) + abs(2 * t - 1) ** 4 * (.6 + .5 * math.cos(s0 + 2 * u))) + .0012
            X, Y = x * ca - y * sa, x * sa + y * ca
            v.append((c[0] + X, c[1] - lift, c[2] + Y) if up else (c[0] + X, c[1] + Y, c[2] + lift))
    for j in range(k):
        for i in range(k):
            f.append((j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i))
            uv.append([(p / k, q / k) for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
    add(v, f, 'note_' + n, uv, True, closed=False)


def tape(x, z, rz):
    box((x, -.0065, z), (.045, .0004, .016), 'icing', r=(0, rz, 0))


def poster(n, w=.56, h=.79):
    def make():
        with Obj('Body', sharp=180):
            note(n, w, h, (0, 0, 0), rnd.uniform(-1.4, 1.4), True, .007)
        with Obj('Tape'):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    tape(sx * w * .47, sz * h * .485, 45 * sx * sz)
    return make


def magnet(x, z, mat):
    lathe_y(x, z, mat)


def lathe_y(x, z, mat):
    with at((x, -.004, z), rx=90):
        lathe((0, 0, 0), [(.013, 0), (.013, .005), (.010, .009), (0, .010)], mat, 16)


def fridge_front():
    """On a fridge door: origin on the floor under the middle of the door's face."""
    with Obj('Body', sharp=180):
        for n, w, h, x, z, a in (('child_family', .27, .21, -.18, 1.50, 3), ('calendar', .22, .283, .20, 1.46, -1), ('child_spider', .20, .26, -.24, 1.06, -5), ('packing', .15, .24, .03, 1.02, 2), ('letter', .19, .245, .24, 1.02, -3), ('child_snowman', .19, .246, -.12, .72, 4), ('ticket', .17, .078, .22, .80, -7), ('homework', .18, .23, .14, .62, 5)):
            note(n, w, h, (x, 0, z), a, True, .007)
    with Obj('Magnets'):
        for i, (x, z) in enumerate(((-.18, 1.59), (.20, 1.585), (-.24, 1.17), (.03, 1.125), (.235, 1.125), (-.12, .825), (.21, .83), (.15, .72), (.33, 1.33), (-.05, 1.31), (.36, .55))):
            lathe_y(x, z, ('toy_red', 'toy_yellow', 'toy_green', 'toy_blue')[i % 4])


def mail():
    with Obj('Body', sharp=180):
        for i in range(6):
            note('envelope', .22, .11, (rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), .003 * i), rnd.uniform(-24, 24), False, .003)
        note('letter', .21, .27, (.17, .02, .001), -14)
    with Obj('Keys', bevel=.0005):
        tube([(-.19 + .016 * math.cos(a), .02 + .016 * math.sin(a), .003) for a in [i * .449 for i in range(15)]], .0014, 'steel', 6, False)
        for a in (20, 75, 140):
            with at((-.19, .02, .004), rz=a):
                box((.042, 0, 0), (.036, .006, .002), 'brass')
                cyl((.022, 0, -.001), (.022, 0, .001), .011, 'brass', 16)


def tickets():
    with Obj('Body', sharp=180):
        for i in range(6):
            note('ticket', .19, .087, (.012 * i, .008 * i, .002 * i), 8 + 5 * i, False, .003)
    with Obj('Passports', bevel=.0015):
        for i in range(4):
            box((-.17 + .006 * i, .01 * (i % 2), .004 + .007 * i), (.088, .125, .006), 'fab_navy' if i % 2 else 'fab_wine', r=(0, 0, 7 * i - 10))


def school():
    """Homework with books, pencils, an eraser and a ruler."""
    with Obj('Paper', sharp=180):
        note('homework', .21, .27, (0, 0, 0), 6)
        note('child_house', .27, .21, (-.24, .08, .001), -16)
        note('letter', .21, .27, (.05, .04, -.001), -9)
    with Obj('Things', bevel=.0012):
        for i, (x, y, a) in enumerate(((.02, -.06, 32), (.14, .06, -60), (-.16, -.09, 12))):
            with at((x, y, .006), rz=a, ry=90):
                m = ('toy_yellow', 'toy_red', 'toy_green')[i]
                lathe((0, 0, -.085), [(0, 0), (.0035, 0), (.0037, .012)], 'sock_red', 6)
                lathe((0, 0, -.073), [(.0038, 0), (.0038, .010)], 'brass', 10)
                lathe((0, 0, -.063), [(.0037, 0), (.0037, .125)], m, 6, False)
                lathe((0, 0, .062), [(.0037, 0), (.0010, .013), (.0002, .017)], 'pale', 6)
        box((.17, -.09, .0025), (.30, .032, .004), 'toy_plain', r=(0, 0, 14))
        box((-.05, -.13, .006), (.045, .02, .011), 'sock_cream', r=(0, 0, -20))
        for i, (m, w, d, h) in enumerate((('book1', .19, .25, .028), ('book4', .18, .24, .022), ('book6', .15, .21, .03))):
            z = sum((.028, .022, .03)[:i])
            box((.30, .10, z + h / 2 + .001), (w, d, h), m, r=(0, 0, 12 - 14 * i))


def colorpencils():
    """Pencils spilled on the floor."""
    with Obj('Body'):
        for i in range(17):
            x, y, a = rnd.gauss(0, .16), rnd.gauss(0, .13), rnd.uniform(0, 360)
            m = ('toy_yellow', 'toy_red', 'toy_green', 'toy_blue', 'sock_blue', 'fab_wine')[i % 6]
            with at((x, y, .004), rz=a, ry=90):
                l = rnd.uniform(.05, .13)
                lathe((0, 0, -.06), [(0, 0), (.0037, 0), (.0037, l)], m, 6, False)
                lathe((0, 0, -.06 + l), [(.0037, 0), (.0011, .012)], 'pale', 6)
                lathe((0, 0, -.048 + l), [(.0011, 0), (.0002, .005)], m, 6)
    with Obj('Paper', sharp=180):
        note('child_snowman', .22, .285, (.05, -.05, 0), 24)
        note('child_house', .27, .21, (-.25, .1, 0), -12)


def slippers():
    with Obj('Body'):
        for s, x, y, a in ((-1, -.09, 0, 8), (1, .10, .05, -21)):
            with at((x, y, 0), rz=a):
                puff((0, 0, .012), (.095, .26, .024), 'leather', .7, 24, 8)
                puff((0, -.055, .042), (.10, .15, .062), 'fab_wine', .7, 24, 12)
                puff((0, .035, .030), (.075, .13, .02), 'fab_cream', .8, 20, 8)


def sneakers():
    with Obj('Body'):
        for x, y, a, r in ((-.07, 0, 12, 0), (.11, .06, -34, 82)):
            with at((x, y, .04 if r else 0), rz=a, ry=r):
                puff((0, 0, .016), (.092, .275, .032), 'white', .55, 24, 8)
                puff((0, -.055, .050), (.086, .155, .064), 'fab_red', .75, 24, 12)
                puff((0, .065, .068), (.080, .135, .105), 'fab_red', .65, 24, 12)
                puff((0, .055, .118), (.054, .092, .03), 'black', .8, 18, 8)
                for i in range(4):
                    tube([(-.026, -.045 + i * .022, .078 + i * .010), (0, -.05 + i * .022, .088 + i * .010), (.026, -.040 + i * .022, .078 + i * .010)], .0032, 'white', 6)


def backpack():
    with Obj('Body'):
        with at((0, 0, .20), rx=-12):
            puff((0, 0, 0), (.33, .17, .42), 'sock_blue', .5, 32, 20)
            puff((0, -.095, -.07), (.25, .09, .20), 'fab_navy', .5, 28, 14)
            tube([(-.11, -.128, .0), (0, -.142, .012), (.11, -.128, .0)], .003, 'brass', 6)
            tube([(-.15, -.07, .10), (-.08, -.085, .17), (.08, -.085, .17), (.15, -.07, .10)], .0035, 'brass', 6)
            tube([(-.03, .05, .20), (-.03, .06, .25), (.03, .06, .25), (.03, .05, .20)], .008, 'fab_navy', 8)
            for s in (-1, 1):
                tube(smooth_path([(s * .08, .085, .17), (s * .11, .15, .08), (s * .13, .14, -.08), (s * .12, .08, -.18)]), .014, 'fab_navy', 8)


def suitcase_open():
    """Half packed: lid leaning back, folded clothes inside."""
    with Obj('Body', bevel=.006):
        W, D, H = .66, .44, .15
        for sx in (-1, 1):
            b2(sx * W / 2 - .006, sx * W / 2 + .006, -D / 2, D / 2, 0, H, 'leather')
        for sy in (-1, 1):
            b2(-W / 2, W / 2, sy * D / 2 - .006, sy * D / 2 + .006, 0, H, 'leather')
        b2(-W / 2, W / 2, -D / 2, D / 2, 0, .012, 'leather')
        with at((0, D / 2, H), rx=-105):
            b2(-W / 2, W / 2, -D, 0, .055, .067, 'leather')
            for sx in (-1, 1):
                b2(sx * W / 2 - .006, sx * W / 2 + .006, -D, 0, 0, .06, 'leather')
            b2(-W / 2, W / 2, -D - .006, -D + .006, 0, .06, 'leather')
            b2(-W / 2 + .02, W / 2 - .02, -D + .02, -.02, .045, .055, 'fab_gold')
        for sx in (-1, 1):
            box((sx * .2, -D / 2 - .008, H - .02), (.05, .012, .04), 'brass')
        tube([(-.07, -D / 2 - .008, .09), (-.06, -D / 2 - .045, .09), (.06, -D / 2 - .045, .09), (.07, -D / 2 - .008, .09)], .008, 'leather', 8)
    with Obj('Clothes'):
        for x, y, w, d, n, ms in ((-.19, .05, .23, .27, 5, ('sock_red', 'white', 'sock_green', 'fab_plaid', 'sock_cream')), (.06, .04, .22, .28, 4, ('denim', 'fab_brown', 'sock_blue', 'white')), (.23, .02, .13, .30, 3, ('towel_green', 'fab_wine', 'sock_cream'))):
            for i in range(n):
                puff((x + rnd.uniform(-.008, .008), y + rnd.uniform(-.01, .01), .034 + i * .032), (w, d, .040), ms[i], .45, 28, 10, r=(rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-4, 4)))
        for i in range(4):
            puff((-.2 + i * .1, -.16, .05 + .02 * (i % 2)), (.10, .07, .06), ('sock_red', 'sock_cream', 'sock_blue', 'sock_green')[i], .8, 16, 10)


def dishes():
    """Breakfast things piled up beside the sink."""
    with Obj('Body'):
        for i in range(5):
            F.plate(rnd.uniform(-.006, .006), rnd.uniform(-.006, .006), i * .013, .13 if i < 3 else .10)
        with at((.02, 0, .068), rz=30):
            lathe((0, 0, 0), [(0, 0), (.035, 0), (.045, .01), (.075, .055), (.071, .056), (.042, .014), (0, .012)], 'porcelain', 28)
        F.mug(.21, .04, 0), F.mug(.29, -.05, 0, 'fab_green'), F.mug(.22, -.12, 0, 'cabinet')
        for i in range(4):
            with at((-.21, -.10 + i * .035, .003), rz=80 + i * 9):
                box((0, 0, 0), (.13, .007, .0018), 'steel')
                puff((.085, 0, .001), (.05, .022, .004), 'steel', .9, 12, 6)
        lathe((-.20, .12, 0), [(0, 0), (.032, 0), (.035, .11), (.0335, .11), (.031, .006), (0, .006)], 'jar', 24)


def vanity():
    """Green counter with a white porcelain bowl, 1.24 x .56 m, back to +Y."""
    W, D, H = 1.24, .56, .83
    a, b, oy = .235, .170, -.02
    ring = [(a * math.cos(t), oy + b * math.sin(t)) for t in [2 * math.pi * i / 48 for i in range(48)]]
    with Obj('Body', bevel=.004):
        b2(-W / 2 + .02, W / 2 - .02, -D / 2 + .04, D / 2, .10, H - .20, 'trimdark')
        for x0, x1 in ((-W / 2 + .02, -W / 2 + .06), (W / 2 - .06, W / 2 - .02)):
            b2(x0, x1, -D / 2 + .04, D / 2, H - .20, H - .035, 'trimdark')
        b2(-W / 2 + .02, W / 2 - .02, -D / 2 + .04, -D / 2 + .06, H - .20, H - .035, 'trimdark')
        b2(-W / 2 + .06, W / 2 - .06, -D / 2 + .10, D / 2, 0, .10, 'trimdark')
        for i in range(4):
            x = -W / 2 + .04 + (W - .08) / 4 * (i + .5)
            box((x, -D / 2 + .032, .40), ((W - .08) / 4 - .012, .02, .54), 'trimdark')
            box((x, -D / 2 + .024, .40), ((W - .08) / 4 - .11, .012, .43), 'trimdark')
            ball((x + (.09 if i % 2 == 0 else -.09), -D / 2 + .012, .60), .012, 'brass', 14, 10)
        b2(-W / 2, W / 2, D / 2 - .02, D / 2, H, H + .10, 'countergreen')
    with Obj('Top'):
        flat([(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)], H - .035, H, 'countergreen', holes=[ring])
    with Obj('Bowl', sharp=60):
        lathe((0, oy, H - .15), [(0, .001), (.018, .001), (.09, .008), (.160, .040), (.212, .095), (.228, .148), (.236, .156), (.252, .157), (.258, .152), (.250, .146), (.22, .06), (.10, -.02), (0, -.03)], 'porcelain', 56, True, (1, b / a))
        lathe((0, oy, H - .152), [(0, .004), (.017, .004), (.021, .006), (.022, .003)], 'brass', 20)
    with Obj('Taps', bevel=.001):
        tube(smooth_path([(0, D / 2 - .075, H), (0, D / 2 - .075, H + .10), (0, D / 2 - .12, H + .135), (0, D / 2 - .19, H + .115), (0, D / 2 - .20, H + .09)]), .011, 'brass', 14)
        lathe((0, D / 2 - .075, H), [(.026, 0), (.026, .006), (.016, .014), (.013, .02)], 'brass', 20)
        for s in (-1, 1):
            lathe((s * .10, D / 2 - .075, H), [(.024, 0), (.024, .006), (.012, .014), (.011, .045), (0, .046)], 'brass', 20)
            for q in (0, 90):
                with at((s * .10, D / 2 - .075, H + .05), rz=q + 20):
                    cyl((-.032, 0, 0), (.032, 0, 0), .006, 'brass', 10)
                    ball((-.032, 0, 0), .009, 'brass', 10, 8), ball((.032, 0, 0), .009, 'brass', 10, 8)
    with Obj('Things'):
        for i, m in enumerate(('towel_green', 'white_towel', 'towel_green')):
            puff((.46, .02, H + .028 + i * .045), (.27 - .01 * i, .36, .055), m, .42, 32, 12, r=(0, 0, 3 - 3 * i))
        puff((-.36, .10, H + .014), (.085, .055, .028), 'fab_cream', .7, 20, 10)
        lathe((-.50, .14, H), [(0, 0), (.032, 0), (.036, .095), (.033, .095), (.029, .006), (0, .006)], 'jar', 24)
        for i in range(3):
            with at((-.50, .14, H + .01), rx=8 * (i - 1), ry=9 - 8 * i):
                box((0, 0, .09), (.009, .005, .17), ('toy_red', 'toy_blue', 'toy_green')[i])
                box((0, -.006, .165), (.010, .010, .026), 'white')


PIECES = dict(fridge_front=fridge_front, mail=mail, tickets=tickets, school=school, colorpencils=colorpencils, slippers=slippers, sneakers=sneakers, backpack=backpack, suitcase_open=suitcase_open, dishes=dishes, vanity=vanity)
for _n in NOTES[:6]:
    PIECES['poster_' + _n] = poster(_n)
for _n in NOTES[6:10]:
    PIECES[_n] = poster(_n, *((.36, .28) if _n in ('child_house', 'child_family') else (.28, .36)))
