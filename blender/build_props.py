"""Builds the movable furniture, one .glb per piece, into assets/props. Origin on the floor, front towards -Y (Godot +Z).
Skips a piece when assets/props/keep.txt lists it (a piece that came from somewhere else)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import materials
import furniture as F
from furniture import *

import corner
import clutter
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
ROOT = ARGS[0]
P = {}


def prop(f):
    P[f.__name__] = f
    return f


def rug(w, d, m):
    # a slightly wavy, bound edge; knotted fringe on the short sides
    nx, ny = 48, 32
    sheet_ = lambda u, v: ((u - .5) * w, (v - .5) * d, .0105 + .0012 * math.sin(u * 23) * math.sin(v * 17) - .007 * max(0, abs(2 * u - 1) - .985) / .015 - .007 * max(0, abs(2 * v - 1) - .98) / .02)
    v = [sheet_(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    q = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    add(v, q, m, [[((k % (nx + 1)) / nx, (k // (nx + 1)) / ny) for k in t] for t in q], True, closed=False)
    for s in (-1, 1):
        tube([(-w / 2, s * d / 2, .006), (w / 2, s * d / 2, .006)], .0055, 'fringe', 6)
        for i in range(int(d / .017)):
            y = -d / 2 + .008 + i * .017
            a, l = rnd.uniform(-.012, .012), rnd.uniform(.055, .075)
            tube([(s * (w / 2 - .004), y, .007), (s * (w / 2 + .012), y + a * .2, .006), (s * (w / 2 + l * .6), y + a, .0028), (s * (w / 2 + l), y + a * 1.7, .0022)], lambda t: .0030 - .0012 * t, 'fringe', 5)


@prop
def sofa_green():
    with Obj('Body'):
        sofa()
        cushion((-.72, -.02, .66), .4, 'fab_gold', (62, 8, 12))
        cushion((.7, .0, .66), .4, 'fab_wine', (62, -10, -16))
        # a knitted blanket over one arm
        sheet(lambda u, v: (1.0 + .16 * math.cos(math.pi * v) * -1 * 1.0, -.28 + u * .5, .58 + .14 * math.sin(math.pi * v) - (.2 if v < .02 or v > .98 else 0)), 10, 16, 'fab_cream', .5, .6)


@prop
def armchair():
    with Obj('Body'):
        sofa(.98, 'fab_wine', 1)
        cushion((0, .02, .68), .38, 'fab_green', (64, 5, 0))


@prop
def cookies():
    """What stands on the coffee table: a plate with three cookies to take, two mugs, two books."""
    with Obj('Body', bevel=.0015):
        plate(-.1, -.05, 0, .15)
        mug(.22, .1, 0, 'cabinet')
        mug(.3, -.12, 0, 'fab_green')
    for i, (x, y) in enumerate(((-.15, -.08), (-.05, -.1), (-.1, .01))):
        with Obj(f'Cookie{i}', (x, y, .02 + i * .004), raw=True):
            lathe((0, 0, 0), [(0, 0), (.04, 0), (.044, .006), (.036, .013), (0, .014)], 'food', 14)
            for k in range(5):
                ball((.022 * math.cos(k * 1.3), .022 * math.sin(k * 1.3), .013), .006, 'pudding', 6, 4)


@prop
def coffee_table():
    with Obj('Body', bevel=.008):
        lathe((0, 0, .38), [(.0, 0), (.52, 0), (.55, .02), (.55, .045), (.53, .055), (0, .055)], 'wood', 40)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            cyl((.3 * math.cos(a), .3 * math.sin(a), .39), (.42 * math.cos(a), .42 * math.sin(a), 0), .03, 'darkwood', 10, .018)
        plate(-.1, -.05, .435, .15)
        mug(.22, .1, .435, 'cabinet')
        mug(.3, -.12, .435, 'fab_green')
        for i, (a, b) in enumerate(((.12, .22), (.02, .26))):
            box((-.26 + a * .1, .24, .45 + i * .03), (.26, .19, .028), f'book{i * 2}', r=(0, 0, 8 - i * 20))
    for i, (x, y) in enumerate(((-.15, -.08), (-.05, -.1), (-.1, .01))):
        with Obj(f'Cookie{i}', (x, y, .455 + i * .004), raw=True):
            lathe((0, 0, 0), [(0, 0), (.04, 0), (.044, .006), (.036, .013), (0, .014)], 'food', 14)
            for k in range(5):
                ball((.022 * math.cos(k * 1.3), .022 * math.sin(k * 1.3), .013), .006, 'pudding', 6, 4)


def screen(w, h, c, bulge=0.):
    with Obj('Screen', raw=True):
        def fn(u, v):
            return (c[0] + (u - .5) * w, c[1] + bulge * ((2 * u - 1) ** 2 + (2 * v - 1) ** 2) / 2, c[2] + (v - .5) * h)
        nu, nv = (12, 10) if bulge else (1, 1)
        v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        add(v, f, 'screenoff', [[((q % (nu + 1)) / nu, (q // (nu + 1)) / nv) for q in t] for t in f], True, closed=False)


@prop
def television():
    with Obj('Body', bevel=.008):
        tv()
    screen(1.28, .72, (0, -.215, 1.06))


@prop
def old_computer():
    with Obj('Body', bevel=.004):
        computer()
    screen(.36, .27, (-.05, -.135, .40), .02)


@prop
def desk_old():
    with Obj('Body', bevel=.006):
        box((0, 0, .735), (1.5, .75, .04), 'wood')
        for s in (-1, 1):
            with at((s * .53, .02, 0)):
                drawers(.4, .66, .70, 1, 3, 'wood', z0=.06)
        box((0, .33, .5), (.7, .02, .4), 'wood')
        for i in range(4):
            box((.52 + rnd.uniform(-.02, .02), .1, .765 + i * .022), (.24, .19, .02), f'book{i}', r=(0, 0, rnd.uniform(-9, 9)))
        mug(.42, -.2, .755, 'fab_red')
        box((-.55, -.12, .757), (.21, .29, .004), 'paper', r=(0, 0, 14))
        box((-.5, -.1, .762), (.21, .29, .004), 'paper', r=(0, 0, -6))
        for i in range(3):
            box((-.6, .22, .762 + i * .008), (.09, .09, .004), 'black', r=(0, 0, i * 13))


@prop
def desk_chair():
    with Obj('Body'):
        for i in range(5):
            a = i * 2 * math.pi / 5
            tube([(0, 0, .12), (.26 * math.cos(a), .26 * math.sin(a), .07)], .02, 'iron', 8)
            ball((.27 * math.cos(a), .27 * math.sin(a), .032), .032, 'black', 10, 8)
        cyl((0, 0, .1), (0, 0, .42), .03, 'iron', 12)
        puff((0, 0, .46), (.46, .44, .1), 'leather', .45)
        tube(smooth_path([(0, .18, .43), (0, .28, .5), (0, .27, .74)]), .018, 'iron', 8)
        puff((0, .25, .82), (.42, .09, .34), 'leather', .45)


@prop
def floor_lamp():
    with Obj('Body'):
        lathe((0, 0, 0), [(.16, 0), (.16, .02), (.03, .05), (.014, .1), (.014, 1.4), (0, 1.4)], 'brass', 24)
        lathe((0, 0, 1.36), [(.25, 0), (.14, .32), (.136, .32), (.245, 0)], 'lampshade', 28)


@prop
def side_table():
    with Obj('Body', bevel=.005):
        lathe((0, 0, 0), [(.17, 0), (.15, .03), (.03, .07), (.05, .2), (.03, .4), (.05, .54), (0, .54)], 'darkwood', 20)
        lathe((0, 0, .54), [(0, 0), (.24, 0), (.25, .015), (.24, .03), (0, .03)], 'darkwood', 30)


@prop
def music_box():
    with Obj('Body', bevel=.004):
        box((0, 0, .05), (.22, .16, .1), 'wood')
        box((0, 0, .012), (.24, .18, .024), 'brass')
        box((0, .085, .17), (.22, .02, .16), 'wood', r=(-18, 0, 0))
        cyl((.11, 0, .05), (.15, 0, .05), .007, 'brass', 8)
        cyl((.15, 0, .05), (.15, 0, .09), .006, 'brass', 8)
    with Obj('Dancer', (0, 0, .1), raw=True):       # a small goat that turns
        cyl((0, 0, 0), (0, 0, .012), .06, 'copper', 24)
        ball((0, 0, .055), (.032, .02, .02), 'porcelain', 12, 8)
        for x in (-.018, .018):
            for y in (-.01, .01):
                cyl((x, y, .01), (x, y, .05), .004, 'porcelain', 6)
        ball((.036, 0, .078), (.014, .01, .012), 'porcelain', 10, 6)
        for s in (-1, 1):
            tube(smooth_path([(.032, s * .005, .088), (.022, s * .008, .102), (.01, s * .01, .1)]), .003, 'brass', 5)


@prop
def rug_big():
    with Obj('Body'):
        rug(3.6, 2.35, 'rug1')


@prop
def rug_blue():
    with Obj('Body'):
        rug(2.2, 1.5, 'rug2')


@prop
def rug_hall():
    with Obj('Body'):
        rug(1.2, 2.3, 'rug3')


@prop
def christmas_tree():
    with Obj('Body'):
        tree(2.5, .95)


@prop
def presents():
    with Obj('Body'):
        for a in ((-.55, -.75, 0, .42, .34, .28, 'wrap0', 'ribbonred', 12), (-.05, -.95, 0, .34, .34, .2, 'wrap1', 'ribbon', -18), (.5, -.8, 0, .3, .46, .32, 'wrap2', 'ribbon', 30), (.0, -.93, .2, .22, .2, .14, 'wrap3', 'ribbonred', 8),
                  (.88, -.3, 0, .4, .3, .22, 'wrap3', 'ribbonred', 70), (-.92, -.2, 0, .26, .3, .4, 'wrap2', 'ribbon', -40), (.9, .3, 0, .3, .3, .3, 'wrap0', 'ribbon', 20)):
            x, y, z, w, d, h, *look = a
            present(x * .72, y * .72, z * .8, w * .8, d * .8, h * .8, *look)          # inside the train's ring


@prop
def toy_train():
    """Turns around its own origin."""
    R = .95
    with Obj('Track'):
        for r in (R - .035, R + .035):
            tube([(r * math.cos(a), r * math.sin(a), .022) for a in [2 * math.pi * i / 72 for i in range(73)]], .005, 'steel', 6)
        for i in range(60):
            a = 2 * math.pi * i / 60
            box((R * math.cos(a), R * math.sin(a), .008), (.13, .025, .012), 'darkwood', r=(0, 0, math.degrees(a)))
    with Obj('Train', raw=True):
        def on(deg):
            a = math.radians(deg)
            return at((R * math.cos(a), R * math.sin(a), .03), rz=deg + 90)
        def wheels(n, l):
            for i in range(n):
                for s in (-1, 1):
                    cyl((-l / 2 + l * (i + .5) / n, s * .03, .02), (-l / 2 + l * (i + .5) / n, s * .042, .02), .02, 'brass', 12)
        with on(0):
            box((0, 0, .035), (.2, .06, .02), 'black')
            cyl((-.02, 0, .075), (.1, 0, .075), .034, 'doorpaint', 16)
            box((-.065, 0, .09), (.07, .075, .09), 'doorpaint')
            box((-.065, 0, .14), (.09, .09, .012), 'brass')
            lathe((.07, 0, .1), [(.01, 0), (.01, .03), (.018, .05), (0, .05)], 'brass', 12)
            ball((.105, 0, .08), .012, 'bulb_y', 8, 6)
            wheels(3, .17)
        for k, m in enumerate(('cabinet', 'wood', 'fab_green')):
            with on((-12 - k * 9.5) * 1.25 / R):
                box((0, 0, .035), (.16, .06, .015), 'black')
                b2(-.075, .075, -.038, .038, .045, .09, m)
                for i in range(6):
                    ball((-.055 + i * .022, .01 * (-1) ** i, .095), .016, F.BULBS[i % 5] if k != 1 else 'coal', 8, 6)
                wheels(2, .14)


@prop
def low_shelf():
    with Obj('Body', bevel=.004):
        bookshelf(1.2, 1.25, .32, 3)
        lathe((-.3, 0, 1.29), [(.06, 0), (.09, .09), (.05, .2), (.065, .24), (0, .24)], 'fab_gold', 20)
        for i in range(9):
            a = i * .7
            tube(smooth_path([(-.3, 0, 1.5), (-.3 + .05 * math.cos(a), .05 * math.sin(a), 1.65), (-.3 + .13 * math.cos(a), .13 * math.sin(a), 1.78 + .02 * (i % 3))]), .004, 'bark', 5)
            ball((-.3 + .13 * math.cos(a), .13 * math.sin(a), 1.78 + .02 * (i % 3)), .014, 'berry', 6, 5)
        with at((.25, 0, 1.29)):
            lathe((0, 0, 0), [(.09, 0), (.09, .02), (.02, .04), (.02, .06), (0, .06)], 'brass', 16)
            ball((0, 0, .15), .1, 'fab_gold', 18, 12)


@prop
def console_table():
    with Obj('Body', bevel=.005):
        box((0, 0, .78), (1.1, .34, .035), 'darkwood')
        box((0, 0, .7), (1.0, .28, .12), 'darkwood')
        for x in (-.46, .46):
            for y in (-.11, .11):
                tube(smooth_path([(x, y, .68), (x * 1.03, y * 1.1, .5), (x * .96, y * .9, .25), (x * 1.04, y * 1.15, 0)]), lambda t: .024 - .010 * t, 'darkwood', 10)
        for x in (-.25, .25):
            box((x, -.144, .7), (.44, .014, .085), 'darkwood')
            ball((x, -.16, .7), .013, 'brass', 10, 6)
        lathe((.36, 0, .797), [(0, 0), (.06, 0), (.12, .05), (.115, .05), (.05, .01), (0, .01)], 'copper', 24)
        for i in range(6):
            ball((.36 + .05 * math.cos(i), .05 * math.sin(i), .84), .026, 'carrot' if i % 2 else 'berry', 10, 8)


@prop
def telephone():
    with Obj('Body', bevel=.003):
        phone_base()
        tube(smooth_path([(-.11, .04, .02), (-.17, .05, .008), (-.2, .1, .006), (-.16, .16, .006)]), .004, 'black', 6)
    with Obj('Handset', (0, .037, .145), raw=True):
        handset()


@prop
def mirror_wall():
    with Obj('Body', bevel=.004):
        lathe((0, 0, 0), [(0, 0)], 'brass', 6) if False else None
        with at((0, 0, 0), rx=90):
            lathe((0, 0, 0), [(.32, 0), (.34, .03), (.30, .045), (.27, .02), (.27, 0)], 'brass', 40, sc=(1, 1.25))
            lathe((0, 0, .004), [(0, 0), (.275, 0), (.275, .012), (0, .012)], 'mirror', 40, sc=(1, 1.25))


@prop
def coat_stand():
    with Obj('Body'):
        box((0, -.012, 1.72), (1.1, .024, .14), 'darkwood')
        for i in range(5):
            x = -.44 + i * .22
            tube(smooth_path([(x, -.02, 1.72), (x, -.09, 1.70), (x, -.11, 1.76)]), .009, 'brass', 8)
        coat(-.4, 1.70, 'fab_navy')
        coat(.05, 1.68, 'fab_red', -.10)
        coat(.42, 1.42, 'fab_sage')
        tube(smooth_path([(-.17, -.1, 1.74), (-.2, -.13, 1.4), (-.16, -.12, 1.05)]), .035, 'fab_green', 8)


@prop
def boots():
    with Obj('Body'):
        box((0, 0, .012), (.95, .36, .024), 'black')
        for i, (m, s) in enumerate((('leather', 1), ('fab_gold', .8), ('fab_green', .7))):
            with at((-.32 + i * .32, 0, .024), scale=s):
                shoe(-.07, 0, 4, m)
                shoe(.07, .02, -6, m)


@prop
def grandfather_clock():
    with Obj('Body', bevel=.006):
        b2(-.26, .26, -.17, .17, 0, .45, 'darkwood')
        b2(-.2, .2, -.13, .15, .45, 1.5, 'darkwood')
        b2(-.14, .14, -.14, -.12, .55, 1.42, 'black')
        b2(-.26, .26, -.17, .17, 1.5, 2.02, 'darkwood')
        prism([(-.28, -.18, 2.02), (.28, -.18, 2.02), (.2, -.18, 2.12), (0, -.18, 2.24), (-.2, -.18, 2.12)], (0, .36, 0), 'darkwood')
        cyl((0, -.17, 1.76), (0, -.18, 1.76), .2, 'brass', 36)
        cyl((0, -.18, 1.76), (0, -.186, 1.76), .175, 'paper', 36)
        for i in range(12):
            a = i * math.pi / 6
            box((.15 * math.sin(a), -.188, 1.76 + .15 * math.cos(a)), (.008, .004, .026 if i % 3 else .04), 'black', r=(0, math.degrees(a), 0))
        box((-.012, -.19, 1.80), (.014, .004, .1), 'black', r=(0, -12, 0))
        box((-.004, -.193, 1.82), (.009, .004, .14), 'black', r=(0, -3, 0))
    with Obj('Pendulum', (0, -.146, 1.4), raw=True):
        box((0, 0, -.3), (.012, .006, .6), 'brass')
        cyl((0, .004, -.62), (0, -.008, -.62), .065, 'brass', 24)


@prop
def dining_table():
    with Obj('Body', bevel=.008):
        box((0, 0, .735), (2.5, 1.02, .045), 'darkwood')
        box((0, 0, .67), (2.2, .8, .09), 'darkwood')
        for s in (-1, 1):
            lathe((s * .85, 0, .06), [(.06, 0), (.1, .1), (.06, .22), (.09, .4), (.12, .58), (0, .58)], 'darkwood', 20)
            box((s * .85, 0, .05), (.12, .72, .08), 'darkwood')
        box((0, 0, .08), (1.6, .08, .08), 'darkwood')
        box((0, 0, .761), (2.0, .34, .006), 'fab_green')
        for i in range(3):
            for s in (-1, 1):
                x = -.75 + i * .75
                plate(x, s * .34, .758, .14)
                plate(x, s * .34, .772, .1, 'cabinet')
                for k, dx in enumerate((-.19, .19)):
                    box((x + dx, s * .34, .762), (.014, .18, .005), 'chrome')
                lathe((x + .13, s * .19, .758), [(.032, 0), (.03, .004), (.005, .01), (.005, .08), (.03, .11), (.034, .16), (.03, .16), (0, .1)], 'jar', 16)
        for s in (-1, 1):
            plate(s * 1.05, 0, .758, .14)
            plate(s * 1.05, 0, .772, .1, 'cabinet')
        with at((0, 0, .764)):
            pudding()
        for x in (-.36, .36):
            candle(x, 0, .764, .2)
        box((.68, 0, .775), (.3, .2, .02), 'pale')
        puff((.68, 0, .83), (.27, .15, .11), 'food', .7)
        lathe((-.68, 0, .764), [(0, 0), (.07, 0), (.12, .06), (.115, .06), (0, .02)], 'fab_wine', 20)
        for i in range(8):
            ball((-.68 + .055 * math.cos(i * .8), .055 * math.sin(i * .8), .82 + .012 * (i % 2)), .028, ['carrot', 'berry', 'leaf'][i % 3], 10, 6)


@prop
def dining_chair():
    with Obj('Body', bevel=.004):
        chair()


@prop
def sideboard():
    with Obj('Body', bevel=.006):
        drawers(1.7, .45, .9, 3, 2, 'darkwood')
        for i in range(3):
            candle(-.6 + i * .13, 0, .933, .12 + .05 * i)
        with at((.45, 0, .933)):
            gingerhouse()
        lathe((-.1, .02, .933), [(.05, 0), (.075, .08), (.03, .18), (.03, .24), (0, .24)], 'jar', 18)


@prop
def fridge():
    with Obj('Body', bevel=.03):
        box((0, .02, .92), (.72, .62, 1.76), 'cabinet2')
        box((0, -.31, 1.25), (.70, .06, 1.06), 'cabinet2')
        box((0, -.31, .40), (.70, .06, .58), 'cabinet2')
    with Obj('Bits', bevel=.003):
        for z, h in ((1.0, .3), (.6, .16)):
            tube(smooth_path([(-.29, -.34, z - h / 2), (-.29, -.39, z - h / 2 + .02), (-.29, -.39, z + h / 2 - .02), (-.29, -.34, z + h / 2)]), .012, 'chrome', 8)
        box((0, 0, .03), (.6, .5, .06), 'black')
        box((.08, -.343, 1.45), (.2, .004, .26), 'paper', r=(0, 4, 0))
        box((.2, -.343, 1.2), (.14, .004, .12), 'fab_green', r=(0, -6, 0))
        for x, z, m in ((.08, 1.56, 'berry'), (.2, 1.24, 'bulb_b')):
            ball((x, -.347, z), .014, m, 8, 6)


@prop
def kitchen_island():
    with Obj('Body', bevel=.007):
        b2(-.8, .8, -.36, .36, .08, .88, 'cabinet')
        b2(-.76, .76, -.32, .32, 0, .08, 'black')
        box((0, 0, .905), (1.72, .86, .05), 'pale')
        for i in range(3):
            cupboard_front(-.53 + i * .53, .5, .12, .84, -.36, 'cabinet', 1, .7)
    with Obj('Baking'):
        with at((-.45, .08, .93)):
            gingerhouse()
        box((.3, 0, .94), (.55, .4, .012), 'steel')
        for i in range(4):
            for j in range(3):
                star_c = (.12 + i * .12, -.12 + j * .12)
                with at((star_c[0], star_c[1], .95), rx=90, rz=i * 20):
                    star((0, 0, 0), .045, 'gingerbread', .012)
        lathe((.68, .22, .93), [(0, 0), (.05, 0), (.11, .1), (.105, .1), (.05, .01), (0, .01)], 'fab_gold', 22)
        cyl((.55, -.3, .955), (.78, -.18, .955), .025, 'wood', 12)


@prop
def bar_stool():
    with Obj('Body', bevel=.004):
        lathe((0, 0, .62), [(0, 0), (.16, 0), (.17, .02), (.16, .045), (0, .04)], 'wood', 24)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            cyl((.1 * math.cos(a), .1 * math.sin(a), .63), (.17 * math.cos(a), .17 * math.sin(a), 0), .018, 'darkwood', 8)
        tube([(.142 * math.cos(math.pi / 4 + i * math.pi / 2), .142 * math.sin(math.pi / 4 + i * math.pi / 2), .24) for i in range(5)], .011, 'darkwood', 8)


@prop
def piano():
    with Obj('Body', bevel=.006):
        b2(-.75, .75, .0, .3, 0, 1.2, 'darkwood')
        b2(-.78, .78, -.02, .32, 1.2, 1.24, 'darkwood')
        b2(-.75, .75, -.32, .02, .6, .7, 'darkwood')
        for s in (-1, 1):
            b2(s * .75 - .04, s * .75 + .04, -.32, .02, .6, .82, 'darkwood')
            box((s * .7, -.27, .3), (.07, .07, .6), 'darkwood')
        b2(-.71, .71, -.05, -.01, .82, 1.12, 'wood')
        box((0, -.06, .95), (.5, .012, .28), 'paper', r=(-10, 0, 0))
        for i in range(28):
            x = -.69 + (i + .5) * 1.38 / 28
            box((x, -.2, .71), (1.38 / 28 - .003, .2, .02), 'white')
            if i % 7 in (0, 1, 3, 4, 5) and i < 27:
                box((x + 1.38 / 56, -.165, .728), (.024, .13, .02), 'black')
        for i in (-1, 0, 1):
            box((i * .1, -.07, .06), (.04, .16, .015), 'brass')
        candle(-.6, .15, 1.24, .16)
        candle(.6, .15, 1.24, .12)


@prop
def piano_stool():
    with Obj('Body'):
        cyl((0, 0, .05), (0, 0, .46), .035, 'darkwood', 12)
        lathe((0, 0, 0), [(.18, 0), (.17, .04), (.04, .08), (0, .08)], 'darkwood', 20)
        puff((0, 0, .5), (.38, .38, .1), 'fab_red', .6)


@prop
def globe():
    with Obj('Body'):
        lathe((0, 0, 0), [(.2, 0), (.19, .04), (.04, .08), (.03, .5), (.06, .54), (0, .54)], 'darkwood', 20)
        ball((0, 0, .82), .23, 'cabinet', 28, 18)
        with at((0, 0, .82), rx=23):
            tube([(0, .25 * math.cos(a), .25 * math.sin(a)) for a in [math.pi * i / 14 - math.pi / 2 for i in range(15)]], .011, 'brass', 8)


@prop
def telescope():
    with Obj('Body'):
        for i in range(3):
            a = i * 2.094 + .5
            cyl((0, 0, 1.1), (.42 * math.cos(a), .42 * math.sin(a), 0), .018, 'wood', 8, .012)
        ball((0, 0, 1.13), .045, 'brass', 12, 8)
        cyl((0, .35, .98), (0, -.35, 1.32), .045, 'brass', 18)
        cyl((0, -.35, 1.32), (0, -.55, 1.42), .058, 'copper', 18)
        cyl((0, .35, .98), (0, .48, .917), .026, 'black', 14)


@prop
def writing_desk():
    with Obj('Body', bevel=.006):
        drawers(1.3, .6, .74, 3, 1, 'darkwood', z0=.58)
        legs(1.26, .56, .6, .05, 'darkwood')
        with at((-.45, .1, .775)):
            lamp_table()
        box((.05, -.05, .78), (.3, .21, .006), 'paper', r=(0, 0, 8))
        lathe((.35, .12, .775), [(.03, 0), (.035, .04), (.015, .05), (0, .05)], 'black', 12)
        cyl((.35, .12, .8), (.42, .16, .98), .003, 'porcelain', 5)


@prop
def boat_bed():
    """A rowing boat that is a bed."""
    L, W = 2.2, 1.06
    def hull(t, k, out=0.):
        s = math.sin(math.pi * min(1, max(0, .06 + t * .88))) ** .55
        y = L * (t - .5)
        w = W / 2 * s + out
        lift = .22 * (2 * t - 1) ** 4
        a = math.pi * k
        return (w * math.cos(a) * -1, y, .10 + lift + (.48) * (1 - math.sin(a) ** .6) - out)
    with Obj('Body'):
        sheet(lambda u, v: hull(v, u, .02), 24, 30, 'cabinet', 2, 2.4)
        sheet(lambda u, v: hull(v, u), 24, 30, 'pale', 2, 2.4)
        for k in (0, 1):
            tube([hull(i / 30, k, .01) for i in range(31)], .028, 'wood', 8)
        for t in (0, 1):
            tube(smooth_path([hull(t, 0, .01), (0, L * (t - .5) * 1.0, .80), hull(t, 1, .01)]), .026, 'wood', 8)
        for y in (-.6, .6):
            box((0, y, .06), (.7, .1, .12), 'darkwood')
        puff((0, 0, .40), (.86, 1.84, .22), 'white', .4)
        puff((0, -.28, .47), (.94, 1.3, .2), 'fab_red', .4)
        puff((0, .68, .55), (.58, .34, .14), 'fab_cream', .55)
        cyl((0, 1.1, .3), (0, 1.13, 2.15), .025, 'wood', 10)       # mast with a sail
        sheet(lambda u, v: (-.02 + (1 - v) * u * .8 - .0, 1.10 - .16 * math.sin(math.pi * u) * (1 - v), .98 + v * 1.1), 14, 14, 'fab_cream', .8, 1.1)
        for s in (-1, 1):
            tube([(s * .62, -.7, .10), (s * .56, .75, .70)], .016, 'pale', 8)
            box((s * .626, -.80, .085), (.12, .36, .016), 'pale', r=(22, 0, 0))


@prop
def toy_shelf():
    with Obj('Body', bevel=.004):
        bookshelf(1.3, .95, .34, 2, 'white', False)
        for i, m in enumerate(('fab_red', 'cabinet', 'fab_green')):
            b2(-.6 + i * .41, -.24 + i * .41, -.13, .12, .14, .4, m)
        books(-.6, .1, .02, .56, .36, .22)
        for i, m in enumerate(('doorpaint', 'cabinet', 'fab_green', 'leaf', 'carrot')):
            box((.2 + (i % 3) * .11, 0, .61 + (i // 3) * .1), (.095, .095, .095), m, r=(0, 0, i * 11))
        with at((-.35, 0, .99)):                     # a tin rocket
            lathe((0, 0, .05), [(.05, 0), (.075, .1), (.07, .22), (.02, .36), (0, .38)], 'steel', 18)
            lathe((0, 0, .27), [(.071, 0), (.02, .145), (0, .16)], 'doorpaint', 18)
            for i in range(3):
                a = i * 2.094
                prism([(.05 * math.cos(a), .05 * math.sin(a), .16), (.14 * math.cos(a), .14 * math.sin(a), 0), (.05 * math.cos(a), .05 * math.sin(a), .06)], (.012 * math.sin(a), -.012 * math.cos(a), 0), 'doorpaint')
        with at((.3, 0, .99)):                       # a bear made of odd socks
            puff((0, 0, .11), (.17, .13, .22), 'fab_brown', .8)
            ball((0, 0, .28), .08, 'fab_green', 14, 10)
            for s in (-1, 1):
                ball((s * .06, 0, .35), .028, 'fab_brown', 10, 6)
                puff((s * .1, -.03, .13), (.06, .07, .15), 'fab_gold', .8, 10, 6)
                puff((s * .05, -.1, .035), (.07, .15, .07), 'fab_gold', .8, 10, 6)
                ball((s * .028, -.075, .3), .009, 'black', 6, 5)


@prop
def reading_nest():
    with Obj('Body'):
        lathe((0, 0, 0), [(0, 0), (.85, 0), (.9, .05), (.85, .12), (0, .13)], 'fab_navy', 32)
        for i, m in enumerate(('fab_green', 'fab_gold', 'fab_red', 'fab_cream', 'fab_wine')):
            a = math.pi * (.95 + i * .27)
            cushion((.62 * math.cos(a) * -1, -.62 * math.sin(a) * 1, .34), .46, m, (70, 0, 90 + math.degrees(math.atan2(math.sin(a) * -1, -math.cos(a)))))
        box((.1, -.1, .145), (.26, .19, .025), 'book1', r=(0, 0, 24))
        box((-.12, -.2, .145), (.2, .28, .03), 'book2', r=(0, 0, -14))


@prop
def nightstand():
    with Obj('Body', bevel=.005):
        drawers(.46, .4, .56, 1, 2, 'darkwood')
        with at((0, .02, .593)):
            lamp_table(.4, 'fab_gold')
        box((.12, -.1, .605), (.13, .19, .024), 'book3', r=(0, 0, 14))


@prop
def wardrobe():
    with Obj('Body', bevel=.007):
        b2(-.7, .7, -.28, .28, .1, 2.05, 'wood')
        b2(-.66, .66, -.24, .28, 0, .1, 'wood')
        b2(-.76, .76, -.33, .28, 2.05, 2.12, 'wood')
        for s in (-1, 1):
            cupboard_front(s * .34, .66, .42, 2.0, -.28, 'wood', -s, 1.15)
            cupboard_front(s * .34, .66, .12, .40, -.28, 'wood', -s, .26)
        present(-.3, 0, 2.12, .5, .4, .2, 'wrap0', 'ribbon', 5)
        present(.32, .02, 2.12, .3, .34, .28, 'wrap2', 'ribbonred', -12)


@prop
def dresser():
    with Obj('Body', bevel=.006):
        drawers(1.1, .46, .84, 2, 3, 'wood')
        for s in (-1, 1):
            box((s * .4, .14, 1.12), (.04, .04, .5), 'wood')
        with at((0, .13, 1.3), rx=86):
            lathe((0, 0, 0), [(.3, 0), (.33, .02), (.33, .04), (.3, .05), (0, .05)], 'wood', 36, sc=(1.1, 1.2))
            lathe((0, 0, .046), [(0, 0), (.3, 0), (.3, .008), (0, .008)], 'mirror', 36, sc=(1.1, 1.2))
        for i, m in enumerate(('jar', 'copper', 'fab_wine')):
            lathe((.25 + i * .1, -.05, .873), [(.03, 0), (.035, .06), (.012, .09), (.014, .12), (0, .12)], m, 12)
        box((-.32, -.03, .885), (.24, .16, .024), 'brass')


@prop
def bathtub():
    with Obj('Body'):
        prof = [(.0, .16), (.55, .17), (.72, .26), (.8, .58), (.86, .62), (.88, .60), (.86, .575), (.83, .56), (.76, .24), (.58, .12), (0, .11)]
        lathe((0, 0, 0), prof[::-1], 'porcelain', 40, sc=(1.0, .46))
        for x in (-.5, .5):
            for y in (-.2, .2):
                tube(smooth_path([(x, y, .2), (x * 1.12, y * 1.25, .12), (x * 1.08, y * 1.2, .02)]), lambda t: .035 - .012 * t, 'brass', 8)
        tube(smooth_path([(.95, 0, 0), (.95, 0, .72), (.88, 0, .8), (.76, 0, .74)]), .018, 'brass', 10)
        ball((.95, .07, .68), .03, 'brass', 10, 6)
        ball((.95, -.07, .68), .03, 'brass', 10, 6)
        ball((-.3, .05, .47), (.06, .045, .035), 'fab_green', 12, 8)
        ball((-.34, .05, .515), .03, 'fab_green', 10, 8)
        lathe((0, 0, .44), [(0, 0), (.78, 0), (.78, .005), (0, .006)], 'mirror', 40, sc=(1, .44))


@prop
def toilet():
    with Obj('Body'):
        lathe((0, -.05, 0), [(.15, 0), (.12, .12), (.13, .2), (.2, .36), (.21, .39), (0, .39)], 'porcelain', 24, sc=(.85, 1.2))
        lathe((0, -.05, .39), [(.21, 0), (.215, .02), (.2, .04), (0, .045)], 'wood', 24, sc=(.85, 1.2))
        puff((0, .26, .58), (.42, .2, .4), 'porcelain', .25)
        puff((0, .26, .79), (.45, .23, .05), 'porcelain', .3)
        box((.15, .15, .7), (.05, .03, .02), 'brass')


@prop
def washbasin():
    with Obj('Body'):
        lathe((0, 0, 0), [(.13, 0), (.08, .1), (.07, .6), (.12, .72), (0, .72)], 'porcelain', 20)
        lathe((0, 0, .68), [(.1, 0), (.27, .12), (.3, .17), (.28, .175), (.2, .08), (0, .06)], 'porcelain', 30, sc=(1, .78))
        tube(smooth_path([(0, .19, .84), (0, .19, .98), (0, .1, .99), (0, .07, .95)]), .012, 'brass', 8)
        with at((0, .28, 1.55), rx=90):
            lathe((0, 0, 0), [(.27, 0), (.28, .025), (.24, .03), (0, .03)], 'brass', 32, sc=(1, 1.2))
            lathe((0, 0, .03), [(0, 0), (.245, 0), (.24, .006), (0, .006)], 'mirror', 32, sc=(1, 1.2))


@prop
def towel_rail():
    with Obj('Body'):
        for s in (-1, 1):
            box((s * .35, .0, .55), (.03, .03, 1.1), 'white')
            box((s * .35, .0, .015), (.04, .3, .03), 'white')
        for z in (.6, 1.05):
            cyl((-.35, 0, z), (.35, 0, z), .012, 'white', 8)
        for x, m in ((-.15, 'fab_gold'), (.17, 'fab_green')):
            for y in (-.022, .022):
                sheet(lambda u, v: (x + (u - .5) * .3, y + .006 * math.sin(u * 14), .5 + v * .57), 8, 3, m, .3, .6)


@prop
def sewing_table():
    with Obj('Body', bevel=.005):
        box((0, 0, .75), (1.7, .75, .04), 'pale')
        for s in (-1, 1):
            for y in (-.3, .3):
                box((s * .75, y, .365), (.07, .07, .73), 'pale')
        # a treadle sewing machine and wrapping paper on the go
        box((-.5, .1, .80), (.42, .2, .06), 'black')
        box((-.34, .1, .92), (.08, .1, .2), 'black')
        puff((-.5, .1, 1.03), (.44, .11, .11), 'black', .5)
        box((-.67, .1, .93), (.07, .08, .14), 'black')
        cyl((-.27, .1, .98), (-.24, .1, .98), .075, 'chrome', 20)
        box((.35, -.08, .774), (.7, .5, .004), 'wrap3', r=(0, 0, 6))
        present(.3, -.05, .776, .28, .2, .14, 'wrap3', 'ribbonred', 10)
        for i, m in enumerate(('wrap0', 'wrap1', 'wrap2')):
            cyl((-.1 + i * .0, .26 + i * .0, .80 + i * .052), (.75, .3 - i * .01, .80 + i * .052), .026, m, 12)
        for i, m in enumerate(('ribbonred', 'ribbon', 'fab_gold')):
            cyl((-.15 + i * .1, -.26, .77), (-.15 + i * .1, -.26, .81), .04, m, 16)
        box((0, -.18, .775), (.16, .02, .006), 'chrome', r=(0, 0, 30))


@prop
def box_pile():
    with Obj('Body', bevel=.004):
        for x, y, z, w, d, h, r in ((0, 0, 0, .6, .5, .42, 4), (.66, .05, 0, .5, .5, .5, -8), (.08, .02, .42, .5, .42, .34, -10), (.64, .03, .5, .42, .38, .3, 14), (.1, 0, .76, .36, .3, .26, 20)):
            with at((x - .3, y, z), rz=r):
                box((0, 0, h / 2), (w, d, h), 'cardboard')
                box((0, 0, h + .001), (.05, d + .004, .004), 'fab_cream')
                box((0, -d / 2 - .002, h - .06), (.05, .004, .12), 'fab_cream')
        ball((-.25, -.1, 1.05), .05, 'berry', 12, 8)


@prop
def rocking_goat():
    with Obj('Body', bevel=.004):
        for s in (-1, 1):
            tube(smooth_path([(-.55, s * .16, .13), (-.3, s * .16, .035), (0, s * .16, .02), (.3, s * .16, .035), (.55, s * .16, .13)]), .02, 'doorpaint', 8)
            for x in (-.28, .28):
                cyl((x * .75, s * .1, .5), (x * 1.1, s * .16, .05), .03, 'pale', 10, .02)
        for x in (-.31, .31):
            cyl((x, -.16, .06), (x, .16, .06), .015, 'doorpaint', 8)
        puff((0, 0, .56), (.72, .28, .28), 'pale', .7)
        cyl((.28, 0, .6), (.44, 0, .86), .085, 'pale', 12, .06)
        puff((.51, 0, .88), (.26, .12, .13), 'pale', .75, r=(0, 22, 0))
        for s in (-1, 1):
            tube(smooth_path([(.45, s * .035, .94), (.38, s * .07, 1.06), (.26, s * .1, 1.06), (.2, s * .12, .98)]), lambda t: .02 - .013 * t, 'darkwood', 8)
            ball((.53, s * .058, .91), .012, 'black', 8, 6)
        cyl((.55, 0, .82), (.57, 0, .70), .02, 'fab_cream', 8, .003)
        puff((-.02, 0, .70), (.3, .3, .05), 'fab_red', .5)
        cyl((-.36, 0, .62), (-.45, 0, .72), .02, 'fab_cream', 8, .01)


@prop
def dress_form():
    with Obj('Body'):
        cyl((0, 0, .1), (0, 0, .85), .018, 'darkwood', 10)
        for i in range(3):
            a = i * 2.094
            tube(smooth_path([(0, 0, .22), (.14 * math.cos(a), .14 * math.sin(a), .12), (.24 * math.cos(a), .24 * math.sin(a), 0)]), .014, 'darkwood', 8)
        lathe((0, 0, .8), [(.12, 0), (.18, .08), (.13, .28), (.18, .48), (.17, .58), (.06, .66), (.05, .74), (0, .75)], 'fab_cream', 24, sc=(1, .72))
        ball((0, 0, 1.58), .03, 'brass', 12, 8)
        tube([(.09 * math.cos(a), .075 * math.sin(a), 1.44 - .05 * math.sin(a)) for a in [6.283 * i / 16 for i in range(17)]], .012, 'fab_red', 6)


@prop
def window_bench():
    with Obj('Body', bevel=.006):
        box((0, 0, .2), (1.4, .42, .4), 'white')
        puff((0, 0, .44), (1.4, .42, .11), 'fab_gold', .3)
        cushion((-.5, .08, .66), .36, 'fab_green', (68, 0, 8))


@prop
def laundry_basket():
    with Obj('Body'):
        lathe((0, 0, 0), [(.3, 0), (.44, .5), (.46, .52), (.42, .52), (.28, .03), (0, .03)], 'fab_brown', 24, sc=(1.35, 1.0))
        for i, m in enumerate(('fab_cream', 'fab_gold', 'white', 'fab_green', 'fab_wine', 'white')):
            a = i * 1.05
            puff((.24 * math.cos(a), .16 * math.sin(a), .46 + .03 * (i % 2)), (.46, .34, .2), m, .8, 14, 8, (8, 12 * (-1) ** i, i * 40))


@prop
def washing_machine():
    with Obj('Body', bevel=.02):
        box((0, 0, .44), (.62, .58, .84), 'white')
    with Obj('Bits'):
        cyl((0, -.29, .42), (0, -.32, .42), .2, 'chrome', 32)
        cyl((0, -.32, .42), (0, -.33, .42), .155, 'black', 32)
        box((0, -.292, .79), (.58, .012, .09), 'beige')
        cyl((.2, -.295, .79), (.2, -.325, .79), .028, 'chrome', 16)
        for i in range(3):
            box((-.22 + i * .06, -.3, .79), (.035, .012, .02), 'black')
        puff((-.05, .02, .93), (.4, .34, .14), 'fab_cream', .5)
        lathe((.22, .1, .86), [(.05, 0), (.05, .2), (.03, .24), (0, .24)], 'fab_gold', 14)


@prop
def boiler_iron():
    with Obj('Body'):
        boiler()


@prop
def workbench():
    with Obj('Body', bevel=.006):
        box((0, 0, .87), (2.2, .72, .07), 'oldwood')
        for s in (-1, 1):
            for y in (-.28, .28):
                box((s * .98, y, .42), (.1, .1, .84), 'oldwood')
        box((0, .02, .22), (2.0, .6, .04), 'oldwood')
        box((0, .34, 1.45), (2.2, .025, .95), 'pale')
    with Obj('Tools', bevel=.003):
        def hang(x, z):
            cyl((x, .33, z), (x, .27, z), .006, 'steel', 6)
        for x in (-.9, -.7, -.5, -.25, .1, .4, .7, .95):
            hang(x, 1.72)
        for i, x in enumerate((-.9, -.7)):          # hammers
            cyl((x, .3, 1.36), (x, .3, 1.74), .014, 'wood', 8)
            box((x, .3, 1.72), (.12, .035, .04), 'steel')
        for x, l in ((-.5, .3), (-.42, .24), (-.34, .2)):    # drivers
            cyl((x, .3, 1.72), (x, .3, 1.60), .016, 'doorpaint', 10)
            cyl((x, .3, 1.60), (x, .3, 1.60 - l * .6), .005, 'steel', 6)
        prism([(-.15, .3, 1.5), (.35, .3, 1.62), (.35, .3, 1.68), (-.15, .3, 1.7)], (0, .006, 0), 'steel')   # saw
        puff((-.2, .3, 1.6), (.12, .03, .2), 'wood', .6, 12, 8)
        tube([(.7 + .11 * math.cos(a), .3, 1.6 + .11 * math.sin(a)) for a in [6.283 * i / 18 for i in range(40)]], .012, 'carrot', 6)
        for i in range(3):                          # spanners
            box((.92 + i * .055, .31, 1.58 + .02 * i), (.018, .01, .22 - i * .04), 'chrome')
        # vice, a half-built toy sledge, plane, jar of nails
        box((.78, -.2, .94), (.16, .2, .07), 'iron')
        box((.78, -.33, .99), (.18, .04, .12), 'iron')
        box((.78, -.22, .99), (.18, .04, .12), 'iron')
        cyl((.78, -.34, .97), (.78, -.46, .97), .012, 'steel', 8)
        cyl((.68, -.45, .97), (.88, -.45, .97), .008, 'steel', 8)
        for s in (-1, 1):
            box((-.35, -.05 + s * .1, .94), (.6, .025, .05), 'pale')
        for i in range(4):
            box((-.58 + i * .15, -.05, .975), (.09, .26, .015), 'pale' if i else 'doorpaint')
        box((.25, 0, .935), (.24, .07, .06), 'wood')
        puff((.2, 0, .985), (.09, .05, .07), 'darkwood', .7, 10, 6)
        for x in (.45, .54):
            lathe((x, .18, .905), [(.036, 0), (.036, .08), (.03, .095), (0, .095)], 'jar', 12)
            cyl((x, .18, .907), (x, .18, .95), .03, 'steel', 10)


@prop
def crates():
    with Obj('Body', bevel=.004):
        for x, y, z, r in ((0, 0, 0, 5), (.62, .04, 0, -6), (.28, 0, .42, 12)):
            with at((x - .3, y, z), rz=r):
                for i in range(4):
                    for s in (-1, 1):
                        box((0, s * .24, .05 + i * .1), (.56, .018, .085), 'oldwood')
                        box((s * .27, 0, .05 + i * .1), (.018, .48, .085), 'oldwood')
                box((0, 0, .02), (.54, .46, .02), 'oldwood')
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        box((sx * .25, sy * .22, .2), (.035, .035, .4), 'oldwood')
        for i in range(9):
            ball((-.02 + .12 * (i % 3 - 1), .12 * (i // 3 - 1), .72), .055, ['copper', 'brass', 'cabinet', 'berry'][i % 4], 12, 8)


P['television_real'] = corner.television_real
P['television_set'] = lambda: corner.television_real(False)
P['floor_lamp_real'] = corner.floor_lamp_real
P['bookcase_real'] = corner.bookcase
P['paper_basket'] = corner.paper_basket
P['painting_barn'] = lambda: corner.painting(.66, .49, 'pic4')
P['floor_toys'] = corner.floor_toys
P.update(clutter.PIECES)


def main():
    reset()
    materials.make()
    out = os.path.join(ROOT, 'assets', 'props')
    os.makedirs(out, exist_ok=True)
    keep = os.path.join(out, 'keep.txt')
    keep = set(open(keep).read().split()) if os.path.exists(keep) else set()
    only = set(ARGS[1:])
    for n, f in P.items():
        if n in keep or (only and n not in only):
            continue
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        rnd.seed(n)
        f()
        export(os.path.join(out, n + '.glb'))
    print('PROPS', len(P))


if __name__ == '__main__':
    main()
