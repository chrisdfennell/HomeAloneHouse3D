"""The house as numbers: outlines, inside walls, openings, stairs and rooms, in metres. The builder, the light bake, the game (data/rooms.json)
and the drawing (tools/floorplan.py) all read this one file. x = to the right seen from the street, y = to the back yard, z = up; the front wall is y = 0,
the middle of the front door x = 0. Inside sizes follow American houses of the time: feet first, then metres."""
G, C0, F1 = 0., 2.75, 3.06            # first floor, its ceiling, second floor (17 risers of .18)
C1 = 5.81                             # ceiling of the second floor
A = 6.11                              # attic floor
B, BC = -2.55, -.31                   # basement floor and ceiling
GZ = -.55                             # snow in the yard
TH = .20                              # outside walls
PITCH, EAVE, EAVEW = .72, 6.35, 6.16  # roof: slope, height over the wall face, the same on the wings
HALL = 1.737                          # half the hall's width (11.4 ft)
AXIS = 2.60                           # the line of wide doors through five rooms

OUT0 = [(-6.629, 0), (6.629, 0), (6.629, .8), (10.407, .8), (10.407, 15.55), (5.12, 15.55), (5.12, 11.74), (1.657, 11.74), (1.657, 10.07), (-1.937, 10.07), (-1.937, 8.80), (-6.629, 8.80), (-6.629, 8.058), (-10.407, 8.058), (-10.407, .8), (-6.629, .8)]
OUT1 = [(-6.629, 0), (6.629, 0), (6.629, .8), (10.407, .8), (10.407, 8.058), (6.629, 8.058), (6.629, 8.80), (4.05, 8.80), (4.05, 11.74), (1.657, 11.74), (1.657, 8.80), (-6.629, 8.80), (-6.629, 8.058), (-10.407, 8.058), (-10.407, .8), (-6.629, .8)]
OUTB = [(1.657, 2.2), (10.407, 2.2), (10.407, 15.55), (5.12, 15.55), (5.12, 11.74), (1.657, 11.74)]

# main stairs: straight to the back along the left wall, a landing, then a short flight on the right that turns back toward the street
RISE = .18
S1 = dict(x0=-HALL, x1=-.52, y0=3.78, run=.30, n=13)
LAND = dict(y0=7.38, y1=8.60, z=13 * RISE)
S2 = dict(x0=.52, x1=HALL, y0=7.38, run=.27, n=4)
WELL = (-HALL, .44, 4.10, 8.60)       # hole in the second floor over the hall; beyond the short flight it is as wide as the hall
# back stairs up toward the back, basement stairs under them toward the front
S3 = dict(x0=1.857, x1=2.857, foot=7.40, top=10.72, n=15, hole=7.95)
S4 = dict(x0=1.857, x1=2.857, top=10.65, foot=7.65, n=13)
S5 = dict(y0=4.25, y1=5.15, foot=-5.67, top=-2.94, n=14, hole=-5.46)     # attic stairs, rising to the right
CHASE = (6.60, 7.10, 7.31, 7.80)      # laundry chute, inside a closet at the breakfast room's right front corner
AREA = dict(x0=8.1, x1=9.2, y0=15.55, y1=18.2)                           # outside steps to the basement
ATTIC = (-4.93, 4.93, 1.70, 7.10)
DORMERS = (-2.65, 2.65)
ZIP = dict(x=-1.9, sill=A + .55, tree=(-4.5, 31.5), deck=3.3)
GARAGE = (-18.0, -10.7, 17.0, 24.3)   # 24 x 24 ft
DRIVE = (-17.6, -11.3)


def win(at, w, z0=.75, z1=2.35, cols=3, rows=4, **k):
    return dict(at=at, w=w, z0=z0, z1=z1, kind='win', cols=cols, rows=rows, **k)


def door(at, w=.82, h=2.05, name=None, kind='door', **k):
    return dict(at=at, w=w, z0=0, z1=h, kind=kind, name=name, **k)


def french(at, w=1.6, h=2.2, name=None):
    return door(at, w, h, name, 'french')


BAYS = (-5.18, -3.19, 0, 3.19, 5.18)
_bank = lambda c, z0, z1, n=4, p=.74: [win(c + (i - (n - 1) / 2) * p, .66, z0, z1, 2, 4) for i in range(n)]
_up = lambda *xs: [win(x, .98, .78, 2.35, 3, 4, shutters=True) for x in xs]
_tall = lambda *xs: [win(x, .98, .12, 2.35, 4, 5, shutters=True) for x in xs]

# outside walls: outline edge -> spans (from, to, room behind) in world coordinates along the edge, and openings
EXT0 = {
    0: ([(-6.629, -1.797, 'living'), (-1.797, 1.797, 'hall'), (1.797, 6.629, 'dining')], _tall(-5.18, -3.19) + [win(-.80, .30, .35, 2.1, 1, 4), door(0, 1.0, 2.13, 'front', 'front'), win(.80, .30, .35, 2.1, 1, 4)] + _tall(3.19, 5.18)),
    1: ([(0, .8, 'dining')], []),
    2: ([(6.629, 10.407, 'sunroom')], _bank(8.45, .45, 2.35)),
    3: ([(.8, 7.918, 'sunroom'), (7.918, 15.55, 'kitchen')], _bank(3.4, .45, 2.35) + [win(11.1, 1.1, 1.05, 2.2, 3, 3), win(13.3, 1.1, 1.05, 2.2, 3, 3)]),
    4: ([(10.407, 5.12, 'kitchen')], [win(8.67, 1.1, 1.05, 2.2, 3, 3), door(6.73, .9, 2.05, 'kitchen_back', 'halfglass')]),
    5: ([(15.55, 11.74, 'kitchen')], [win(13.9, 1.0, 1.10, 2.15, 3, 3)]),
    6: ([(5.12, 1.657, 'breakfast')], [win(3.93, 1.0, .85, 2.25, 3, 4)]),
    7: ([(11.74, 10.07, 'breakfast')], []),
    8: ([(1.657, -1.937, 'powder')], [win(-1.2, .55, 1.25, 2.05, 2, 2)]),
    9: ([(10.07, 8.80, 'powder')], []),
    10: ([(-1.937, -6.629, 'living')], [win(-2.66, .85, .5, 2.35, 2, 4), dict(at=-4.21, w=1.0, z0=0, z1=.88, kind='none'), win(-5.76, .85, .5, 2.35, 2, 4)]),
    11: ([(8.80, 8.058, 'living')], []),
    12: ([(-6.629, -10.407, 'den')], []),
    13: ([(8.058, .8, 'den')], _bank(3.7, .80, 2.35)),
    14: ([(-10.407, -6.629, 'den')], _bank(-8.45, .80, 2.35)),
    15: ([(.8, 0, 'living')], []),
}
EXT1 = {
    0: ([(-6.629, -1.797, 'brother'), (-1.797, 1.797, 'bath'), (1.797, 6.629, 'boys')], _up(*BAYS)),
    1: ([(0, .8, 'boys')], []),
    2: ([(6.629, 10.407, 'parents')], _bank(8.45, .78, 2.30)),
    3: ([(.8, 5.26, 'parents'), (5.26, 8.058, 'parentsbath')], _bank(3.0, .78, 2.30) + [win(6.7, .7, 1.1, 2.1, 2, 3)]),
    4: ([(10.407, 6.629, 'parentsbath')], []),
    5: ([(8.058, 8.80, 'girlsright')], []),
    6: ([(6.629, 4.05, 'girlsright')], [win(5.2, .98, .9, 2.3, 3, 4)]),
    7: ([(8.80, 11.74, 'backhall')], []),
    8: ([(4.05, 1.657, 'backhall')], [win(3.35, .75, .9, 2.2, 2, 4)]),
    9: ([(11.74, 8.80, 'backhall')], []),
    10: ([(-1.797, -6.629, 'girlsleft')], [win(-2.75, .85, .78, 2.3, 2, 4), win(-5.6, .85, .78, 2.3, 2, 4)]),
    11: ([(8.80, 8.058, 'girlsleft')], []),
    12: ([(-6.629, -10.407, 'none')], []),
    13: ([(8.058, 4.6, 'none'), (4.6, .8, 'brother')], _bank(2.7, .78, 2.30)),
    14: ([(-10.407, -6.629, 'brother')], _bank(-8.45, .78, 2.30)),
    15: ([(.8, 0, 'brother')], []),
}
# the wall behind the landing stands over both floors: door to the little bathroom below, arched window above
ARCH = dict(at=0, w=2.30, z0=LAND['z'] + .62, spring=4.18, top=5.33)

# inside walls: from, to, thickness, room on the right hand, room on the left hand, openings, sides without base (b), crown (c) or paneling (w)
IN0 = [
    ((-6.489, 1.0), (-6.489, 7.858), .12, 'living', 'den', [french(AXIS, 1.40, name='den')]),
    ((-1.797, .2), (-1.797, 4.10), .12, 'hall', 'living', [french(AXIS, 1.67, name='living')], ('Rc',)),
    ((-1.797, 4.10), (-1.797, 8.60), .12, 'hall', 'living', [], ('Rb', 'Rc', 'Rw')),
    ((1.797, .2), (1.797, 6.05), .12, 'dining', 'hall', [french(AXIS, 1.67, name='dining')]),
    ((1.797, 6.05), (1.797, 8.60), .12, 'breakfast', 'hall', [door(6.72, .92, 2.05, kind='cased')], ('Lc',)),
    ((-1.797, 1.388), (1.797, 1.388), .12, 'hall', 'hall', [door(.04, 1.90, 2.32, kind='cased')]),
    ((1.857, 6.05), (6.429, 6.05), .12, 'dining', 'breakfast', [door(2.65, .78, 2.05, 'dining_left'), door(5.70, .78, 2.05, 'dining_right')]),
    ((6.429, 7.918), (10.207, 7.918), .12, 'sunroom', 'kitchen', [dict(at=6.85, w=.42, z0=.85, z1=1.27, kind='hatch', name='chute_low')]),
    ((6.489, 1.0), (6.489, 6.05), .12, 'sunroom', 'dining', [french(AXIS, 1.47, name='sunroom')]),
    ((6.489, 6.05), (6.489, 7.918), .12, 'sunroom', 'breakfast', []),
    ((6.549, 7.25), (7.16, 7.25), .06, 'sunroom', 'none', []),
    ((7.13, 7.25), (7.13, 7.858), .06, 'sunroom', 'none', []),
    ((1.797, 8.60), (1.797, 9.97), .12, 'breakfast', 'powder', []),
]
IN1 = [
    ((-6.429, 2.90), (-1.797, 2.90), .10, 'brother', 'uphall', [door(-3.0, .80, name='brother')]),
    ((-1.797, 2.90), (1.797, 2.90), .10, 'bath', 'uphall', [door(.95, .76, name='bath')]),
    ((1.797, 2.90), (6.429, 2.90), .10, 'boys', 'uphall', [door(3.2, .80, name='boys')]),
    ((-1.797, .2), (-1.797, 2.85), .12, 'bath', 'brother', []),
    ((1.797, .2), (1.797, 2.85), .12, 'boys', 'bath', []),
    ((-6.429, 4.15), (-2.79, 4.15), .10, 'uphall', 'boards', [door(-6.02, .74, 2.0, name='attic')]),
    ((-6.429, 5.20), (-2.85, 5.20), .10, 'boards', 'girlsleft', []),
    ((-2.85, 5.20), (-1.857, 5.20), .10, 'uphall', 'girlsleft', [door(-2.36, .74, name='girls_left')]),
    ((-2.85, 4.10), (-2.85, 5.20), .08, 'uphall', 'boards', []),
    ((-1.797, 4.10), (-1.797, 5.20), .12, 'hall', 'uphall', [], ('Rb', 'Rw')),
    ((-1.797, 5.20), (-1.797, 8.60), .12, 'hall', 'girlsleft', [], ('Rb', 'Rw')),
    ((1.797, 4.10), (1.797, 8.60), .12, 'backhall', 'hall', [], ('Lb', 'Lw')),
    ((3.90, 4.15), (6.429, 4.15), .10, 'uphall', 'girlsright', []),
    ((3.85, 4.10), (3.85, 8.60), .10, 'girlsright', 'backhall', [door(5.2, .76, name='girls_right')]),
    ((-6.489, 1.0), (-6.489, 2.90), .12, 'brother', 'brother', [door(1.95, 1.2, 2.05, kind='cased')]),
    ((-6.489, 2.90), (-6.489, 5.20), .12, 'uphall', 'brother', []),
    ((-6.489, 5.20), (-6.489, 7.858), .12, 'girlsleft', 'brother', []),
    ((6.489, 1.0), (6.489, 2.90), .12, 'parents', 'boys', []),
    ((6.489, 2.90), (6.489, 4.15), .12, 'parents', 'uphall', [door(3.50, .82, name='parents')]),
    ((6.489, 4.15), (6.489, 5.26), .12, 'parents', 'girlsright', []),
    ((6.489, 5.26), (6.489, 7.858), .12, 'parentsbath', 'girlsright', []),
    ((-10.207, 4.60), (-6.549, 4.60), .10, 'brother', 'none', []),
    ((6.549, 5.26), (10.207, 5.26), .12, 'parents', 'parentsbath', [door(7.6, .76, name='parents_bath')]),
    ((6.549, 7.25), (7.16, 7.25), .06, 'parentsbath', 'none', [dict(at=6.85, w=.42, z0=.70, z1=1.14, kind='hatch', name='chute')]),
    ((7.13, 7.25), (7.13, 7.858), .06, 'parentsbath', 'none', []),
]

# rooms: id, label, floor, box (x0, x1, y0, y1), size asked for (feet)
ROOMS = [
    ('den', 'Den', 0, (-10.207, -6.549, 1.0, 7.858), (12, 22.5)),
    ('living', 'Living room', 0, (-6.429, -1.857, .2, 8.60), (15, 27.5)),
    ('vestibule', 'Vestibule', 0, (-HALL, HALL, .2, 1.328), (11.4, 3.7)),
    ('hall', 'Front hall', 0, (-HALL, HALL, 1.448, 8.60), (11.4, 23.5)),
    ('dining', 'Dining room', 0, (1.857, 6.429, .2, 5.99), (15, 19)),
    ('sunroom', 'Sunroom', 0, (6.549, 10.207, 1.0, 7.858), (12, 22.5)),
    ('breakfast', 'Breakfast room', 0, (1.857, 6.429, 6.11, 11.54), None),
    ('kitchen', 'Kitchen', 0, (6.429, 10.207, 7.978, 15.35), None),
    ('kitchenback', '', 0, (5.32, 6.429, 11.54, 15.35), None),
    ('powder', 'Bathroom', 0, (-HALL, HALL, 8.80, 9.87), (11.2, 3.5)),
    ('uphall', 'Upstairs hall', 1, (-6.429, 6.429, 2.95, 4.10), None),
    ('backhall', 'Back hall', 1, (1.857, 3.80, 4.10, 11.54), None),
    ('brother', "Older brother's room", 1, (-6.429, -1.857, .2, 2.85), None),
    ('brotherwing', '', 1, (-10.207, -6.549, 1.0, 4.55), None),
    ('bath', 'Hall bathroom', 1, (-HALL, HALL, .2, 2.85), None),
    ('boys', "Younger boys' room", 1, (1.857, 6.429, .2, 2.85), None),
    ('parents', "Parents' room", 1, (6.549, 10.207, 1.0, 5.20), None),
    ('parentsbath', "Parents' bathroom", 1, (6.549, 10.207, 5.32, 7.858), None),
    ('girlsright', "Girls' room", 1, (3.90, 6.429, 4.20, 8.60), None),
    ('girlsleft', "Second girls' room", 1, (-6.429, -1.857, 5.25, 8.60), None),
    ('attic', 'Attic bedroom', 2, ATTIC, (30, 18)),
    ('basement', 'Basement', -1, (1.857, 10.207, 2.4, 11.54), None),
    ('basementback', '', -1, (5.32, 10.207, 11.54, 15.35), None),
]
BOX = {r[0]: r[3] for r in ROOMS}
MOVED = [
    'First floor inside: every room as planned. With brick walls 8 in thick the whole front comes to 68.3 ft (67.2)',
    'Stairs: 13 risers to the landing, 4 more toward the street, 7.1 in each',
    'Back stairs climb toward the back wall, as planned; the basement door is at their back end and the basement stairs run under them',
    'Upstairs, a small back hall over the breakfast room joins the back stairs to the green hall',
    'Laundry chute: closet at the breakfast room\'s right front corner, hatch in the parents\' bathroom above it',
    "Older brother's room runs on into the left wing: his corner windows",
    'Attic 32.3 x 17.7 ft (30 x 18), so that its stairs come up inside it',
]
OPEN = ['Upstairs room depths: the front rooms are 8.7 ft deep, so that you can see the front door from the landing',
        'Which way the back stairs climb', 'Distance to the tree house (75 ft drawn)', "Where the lamp and the big trunk stand in the front yard: taken from the night picture"]

EXTB = {
    0: ([(1.657, 10.407, 'basement')], []), 1: ([(2.2, 15.55, 'basement')], []), 2: ([(10.407, 5.12, 'basement')], [door(8.65, .9, 1.98, 'basement_out', 'plank')]),
    3: ([(15.55, 11.74, 'basement')], []), 4: ([(5.12, 1.657, 'basement')], []), 5: ([(11.74, 2.2, 'basement')], []),
}
# where somebody stands in each room (the self test walks to all of them)
LOW = 2.36                               # ceiling of the small bathroom, under the landing's flat roof
STAND = dict(den=(-7.0, 5.9, G), living=(-3.0, 3.1, 0), vestibule=(0, .8, G), hall=(.7, 4.6, G), dining=(2.5, 4.9, G), sunroom=(7.3, 2.8, 0), breakfast=(4.6, 7.4, G), kitchen=(9.0, 12.6, G), powder=(.1, 9.4, G),
             landing=(0, 8.0, LAND['z']), uphall=(1.1, 3.5, F1), backhall=(3.35, 7.0, F1), brother=(-3.0, 1.7, F1), brotherwing=(-8.3, 2.8, F1), bath=(.6, 1.9, F1), boys=(3.2, 1.8, F1), parents=(7.4, 3.2, F1), parentsbath=(7.6, 6.2, F1),
             girlsright=(4.8, 6.0, F1), girlsleft=(-2.7, 6.0, F1), attic=(0, 4.2, A), basement=(4.2, 9.6, B), basementback=(7.4, 13.2, B),
             garden=(-.5, -5.4, GZ), street=(-1.6, -19.4, GZ), driveway=(-14.4, 2.0, GZ), garage=(-14.35, 18.0, GZ), backyard=(2.5, 19, GZ), steps=(8.65, 16.0, B))
# colour and strength of the light that bounces around in a room that has no baked light yet
BOUNCE = dict(den=('c9cfa8', .30), living=('ffd29a', .36), hall=('ffc9a4', .38), vestibule=('ffc9a4', .38), dining=('ffb08c', .30), sunroom=('dfe4d8', .30), breakfast=('ffe0b4', .40), kitchen=('ffe0b4', .42), kitchenback=('ffe0b4', .42), powder=('f4ead8', .36),
              uphall=('d4dcb8', .34), backhall=('d4dcb8', .32), attic=('ffcf98', .32), basement=('c9a27c', .20), basementback=('c9a27c', .20), garage=('b8b4b0', .10))


def game_rooms():
    """Rooms as boxes in the game's coordinates (x, height, minus y)."""
    r = []
    for n, label, fl, (x0, x1, y0, y1), _ in ROOMS:
        z0, z1 = {0: (G, C0), 1: (F1, C1), 2: (A, 8.5), -1: (B, BC)}[fl]
        if n == 'powder':
            z1 = LOW
        if n == 'hall':                              # the stairwell first: it is two floors high
            r.append(dict(name=n, label='Stairwell', floor=0, box=[x0, x1, G, C1, -y1, -WELL[2]], color='ffc9a4', energy=.38))
        c, e = BOUNCE.get(n, ('ffd2a4', .36))
        r.append(dict(name=n, label=label.replace('\n', ' '), floor=fl, box=[x0, x1, z0, z1, -y1, -y0], color=c, energy=e))
        if fl == 2:                                  # its ceiling: height at the wall face, slope, depth and half width of the roof
            r[-1]['slopes'] = [EAVE - .20, PITCH, 8.80, 6.629]
    g = GARAGE
    r.append(dict(name='garage', label='Garage', floor=0, box=[g[0] + .2, g[1] - .2, GZ, 2.2, -g[3] + .2, -g[2] - .2], color='b8b4b0', energy=.1))
    return r
