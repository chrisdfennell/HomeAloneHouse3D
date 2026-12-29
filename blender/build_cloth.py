"""Everything soft that has to fall by itself: quilts on the beds, clothes left lying about, towels, the shower curtain, dust sheets.
Blender's cloth falls onto the real piece and is kept where it comes to rest. Run: pwsh tools/blender.ps1 build_cloth [-More name,name]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import materials
from mathutils import noise

ARGS = sys.argv[sys.argv.index('--') + 1:]
ROOT = ARGS[0]
PROPS = os.path.join(ROOT, 'assets', 'props')
P = {}


def prop(f):
    P[f.__name__] = f
    return f


def solid(ob, gap=.006, rough=12.):
    m = ob.modifiers.new('c', 'COLLISION')
    ob.collision.thickness_outer = gap
    ob.collision.cloth_friction = rough
    return ob


def block(c, s, rz=0, gap=.006):
    x, y, z = (a / 2 for a in s)
    me = bpy.data.meshes.new('block')
    me.from_pydata([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = bpy.data.objects.new('block', me)
    o.location, o.rotation_euler = c, (0, 0, math.radians(rz))
    bpy.context.scene.collection.objects.link(o)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = min(s) * .3, 3
    return solid(o, gap)


def piece(name, turn=0):
    """A finished piece as the thing it falls on (front towards -Y, as exported)."""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PROPS, name + '.glb'))
    for o in set(bpy.data.objects) - old:
        if o.type == 'MESH' and 'ollision' not in o.name:
            solid(o, .008)


def drape(name, mat, inside, x0, x1, y0, y1, z, step=.028, frames=70, stiff=6., mass=.35, thick=.006, shape=None, pin=None, lump=.012, seed=1, loft_=0, push=0, uvturn=False):
    """A flat cut of cloth (inside(x, y): its outline) held at z, dropped, and turned into the object `name`. loft_: filled like a quilt."""
    r = random.Random(seed)
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step))
    idx, v, f, flat_ = {}, [], [], []
    def vi(i, j):
        if (i, j) not in idx:
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            idx[i, j] = len(v)
            flat_.append((x, y))
            q = Vector((x, y, z + lump * (noise.noise((x * 3.1 + seed, y * 3.1, seed)) + .5 * noise.noise((x * 8, y * 8 + seed, 2)))))
            v.append(shape(q) if shape else q)
        return idx[i, j]
    for i in range(nx):
        for j in range(ny):
            if inside is None or inside(x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny):
                f.append((vi(i, j), vi(i + 1, j), vi(i + 1, j + 1), vi(i, j + 1)))
    me = bpy.data.meshes.new('cloth')
    me.from_pydata([tuple(q) for q in v], [], f)
    o = bpy.data.objects.new('cloth', me)
    bpy.context.scene.collection.objects.link(o)
    c = o.modifiers.new('cloth', 'CLOTH')
    s = c.settings
    s.quality, s.mass, s.air_damping = 8, mass, 2.
    s.tension_stiffness = s.compression_stiffness = 18
    s.shear_stiffness, s.bending_stiffness = 6, stiff
    k = c.collision_settings
    k.use_collision, k.distance_min, k.collision_quality, k.friction = True, .006, 4, 12
    k.use_self_collision, k.self_distance_min = True, .006
    if pin:
        g = o.vertex_groups.new(name='pin')
        g.add([i for i, q in enumerate(flat_) if pin(*q)], 1, 'ADD')
        s.vertex_group_mass = 'pin'
    c.point_cache.frame_end = frames
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    for n in range(1, frames + 1):
        sc.frame_set(n)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    got = [tuple(q.co) for q in e.data.vertices]
    bpy.data.objects.remove(o)
    k = tl(mat)
    uv = [[((flat_[i][1], flat_[i][0]) if uvturn else flat_[i]) for i in g] for g in f]
    uv = [[(a * k, b * k) for a, b in g] for g in uv]
    with Obj(name, sharp=180) as ob:
        add(got, f, mat, uv, True, closed=False)
    m = ob.ob.modifiers.new('s', 'SOLIDIFY')
    m.thickness, m.offset = thick, 1
    if loft_:
        m.offset = 1
    b = ob.ob.modifiers.new('u', 'SUBSURF')
    b.levels = b.render_levels = 1
    print('CLOTH', name, len(f), 'z', round(min(q[2] for q in got), 3), round(max(q[2] for q in got), 3))
    return ob.ob


def clear():
    for o in list(bpy.data.objects):
        if o.modifiers.get('c'):
            bpy.data.objects.remove(o)


def quilt(name, mat, w, y0, y1, top, side, foot, over=None, seed=1, fold=0.):
    """w: mattress, y0 (foot) to y1 (toward the pillows); hangs down at both sides and the foot."""
    X = w / 2 + side
    cut = lambda x, y: not (abs(x) > w / 2 - .01 and y < y0 + .02)
    return drape(name, mat, cut, -X, X, y0 - foot, y1, top + .10, .03, 90, 5., .45, .020, seed=seed, lump=.09, shape=lambda q: Vector((q.x * .94, y1 + (q.y - y1) * .95, q.z)))


# ------------------------------------------------------------------ beds
@prop
def bed_double():
    with Obj('Body', bevel=.006):
        box((0, 0, .26), (1.62, 2.0, .16), 'darkwood')
        for sx in (-1, 1):
            for y, h in ((1.02, 1.24), (-1.0, .72)):
                box((sx * .84, y, h / 2), (.09, .09, h), 'darkwood')
                ball((sx * .84, y, h + .04), .055, 'brass', 14, 10)
        box((0, 1.02, .68), (1.62, .05, .72), 'darkwood')
        box((0, 1.02, 1.05), (1.62, .07, .06), 'darkwood')
        box((0, -1.0, .40), (1.62, .05, .34), 'darkwood')
        box((0, -1.0, .58), (1.62, .07, .05), 'darkwood')
    with Obj('Bedding'):
        puff((0, 0, .44), (1.56, 1.92, .24), 'white', .3)
    for i, s in enumerate((-1, 1)):
        with Obj(f'Pillow{i}', (s * .39, .70, .60), rz=s * 4 + 3, sharp=180) as q:
            puff((0, 0, 0), (.66, .44, .17), 'white', .62, 44, 24, r=(14, 0, 0))
        for v in q.ob.data.vertices:            # dented by a head, creased at the corners
            n = noise.noise((v.co.x * 5 + i * 7, v.co.y * 5, 1))
            v.co.z += .022 * n - .03 * math.exp(-((v.co.x / .16) ** 2 + (v.co.y / .12) ** 2)) * (v.co.z > 0)
    block((0, -.02, .43), (1.56, 1.88, .26))
    for s in (-1, 1):
        block((s * .39, .72, .60), (.62, .40, .10))
    quilt('Quilt', 'fab_sage', 1.60, -.93, .52, .56, .34, .0, seed=3)
    clear()
    block((0, -.10, .46), (1.62, 1.70, .27))
    drape('Throw', 'fab_wine', None, -.15, .95, -.85, .25, .72, .03, 70, 4., .3, .012, seed=8, lump=.10, shape=lambda q: Vector((q.x * .80 + .02 * math.sin(q.y * 13), q.y * .72 - .25, q.z + .05 * math.sin(q.x * 9 + q.y * 4) + .05)))


@prop
def quilt_four():
    block((0, 0, .54), (1.62, 2.06, .28))
    quilt('Quilt', 'fab_wine', 1.64, -1.0, .50, .685, .42, .26, seed=5)


@prop
def quilt_dark():
    block((0, 0, .44), (.98, 1.92, .28))
    quilt('Quilt', 'fab_green', .98, -.93, .46, .585, .26, .0, seed=6)


@prop
def quilt_bunk():
    """For one bed of the bunk: origin on the mattress."""
    block((0, 0, -.10), (.80, 1.9, .2))
    drape('Quilt', 'fab_red', None, -.40, .44, -.90, .42, .10, .03, 70, 7., .4, .018, seed=9, lump=.10, shape=lambda q: Vector((q.x * .93, q.y * .95, q.z)))


@prop
def quilt_bunk_green():
    block((0, 0, -.10), (.80, 1.9, .2))
    drape('Quilt', 'fab_green', None, -.42, .42, -.90, .50, .10, .03, 70, 7., .4, .018, seed=12, lump=.12, shape=lambda q: Vector((q.x * .92, q.y * .90 - .05, q.z)))


# ------------------------------------------------------------------ clothes
def sweater(x, y):
    """Front view, 60 cm wide in the body, arms spread."""
    return abs(x) < .25 and -.32 < y < .30 and not (y > .24 and abs(x) < .08) or abs(x) < .68 and .30 - .10 * abs(x) - .17 < y - .02 * 0 < .30 - .10 * abs(x)


def trousers(x, y):
    return abs(x) < .19 and .22 < y < .50 or -.50 < y <= .22 and .02 < abs(x) < .19


GROUND = lambda: block((0, 0, -.1), (4, 4, .2))


def crumple(k, s):
    return lambda q: Vector((q.x * k + .04 * math.sin(q.y * 11 + s), q.y * k + .04 * math.sin(q.x * 9 + s), q.z + .07 * math.sin(q.x * 8 + s) * math.cos(q.y * 7 + s)))


@prop
def sweater_floor():
    GROUND()
    drape('Body', 'sock_red' if 'sock_red' in MATS else 'fab_red', sweater, -.70, .70, -.34, .32, .16, .02, 70, 1.5, .3, .009, seed=2, shape=crumple(.74, 1))


@prop
def sweater_green_floor():
    GROUND()
    drape('Body', 'sock_green' if 'sock_green' in MATS else 'fab_green', sweater, -.70, .70, -.34, .32, .18, .02, 70, 1.5, .3, .009, seed=4, shape=crumple(.62, 3))


@prop
def jeans_floor():
    GROUND()
    drape('Body', 'denim', trousers, -.20, .20, -.52, .52, .16, .02, 70, 3., .4, .008, seed=5, shape=crumple(.80, 2), uvturn=True)


@prop
def shirt_chair():
    """Thrown over the back of a chair; origin where the back stands on the floor, back .42 wide, .95 high."""
    block((0, 0, .47), (.42, .035, .94))
    drape('Body', 'fab_plaid', sweater, -.70, .70, -.34, .32, .98, .02, 90, 1.2, .25, .006, seed=6, shape=lambda q: Vector((q.x * .55 if abs(q.x) < .25 else math.copysign(.137 + (abs(q.x) - .25) * .5, q.x), q.y * .9 + .03, q.z + .02)))


@prop
def coat_heap():
    """A coat thrown down on a bed or a bench, origin on the surface."""
    GROUND()
    drape('Body', 'fab_brown', lambda x, y: abs(x) < .32 and -.55 < y < .40 or abs(x) < .72 and .18 < y < .38, -.74, .74, -.56, .42, .24, .024, 80, 5., .5, .014, seed=7, shape=crumple(.66, 5))


@prop
def towel_floor():
    GROUND()
    drape('Body', 'towel_green', None, -.30, .30, -.55, .55, .20, .022, 70, 2., .35, .010, seed=8, shape=crumple(.60, 4))


# ------------------------------------------------------------------ bathrooms
@prop
def towels_hung():
    """A brass rail with two towels, back to the wall at y = 0 (front -Y); origin 1.0 m under the rail."""
    with Obj('Rail', bevel=.001):
        cyl((-.36, -.075, 1.0), (.36, -.075, 1.0), .0085, 'brass', 14)
        for s in (-1, 1):
            cyl((s * .34, 0, 1.0), (s * .34, -.075, 1.0), .007, 'brass', 10)
            lathe((s * .36, -.075, 1.0), [(0, -.012), (.012, -.008), (.012, .008), (0, .012)], 'brass', 14)
            box((s * .34, -.004, 1.0), (.045, .008, .045), 'brass')
    block((0, -.075, 1.0), (.80, .018, .018), gap=.004)
    block((0, .10, .7), (2, .19, 1.4), gap=.004)
    for i, (x, w, m, d) in enumerate(((-.165, .30, 'towel_green', .60), (.17, .26, 'white_towel', .46))):
        drape(f'Towel{i}', m, None, x - w / 2, x + w / 2, -d, d - .12, 1.03, .018, 80, 2.5, .4, .009, seed=20 + i, lump=.012,
              shape=lambda q, x=x: Vector((x + (q.x - x) * .95 + .006 * math.sin(q.y * 9), -.075 + math.copysign(min(abs(q.y), .020), q.y), 1.018 - max(0, abs(q.y) - .02))))


@prop
def curtain_bath():
    """1.74 m wide rail, curtain drawn over the left two thirds; origin on the floor under the rail, front -Y."""
    R = 1.98
    with Obj('Rail', bevel=.001):
        cyl((-.87, 0, R), (.87, 0, R), .012, 'brass', 16)
        for s in (-1, 1):
            cyl((s * .87, 0, R), (s * .862, 0, R), .032, 'brass', 20)
    W, w = 1.95, 1.08
    r = random.Random(4)
    hooks = 11
    at_ = [-.80 + w * (i + r.uniform(-.28, .28) * (0 < i < hooks - 1)) / (hooks - 1) for i in range(hooks)]
    def shape(q):
        u = (q.x + W / 2) / W * (hooks - 1)
        i = min(hooks - 2, int(u))
        t = u - i
        deep = .055 * (1 + .5 * math.sin(i * 2.1))
        drop = R - .05 - q.y
        return Vector((at_[i] + (at_[i + 1] - at_[i]) * t, (deep * max(0, math.sin(math.pi * t)) ** 1.3) * (1 if i % 2 else -1) * min(1, .5 + q.y), R - .05 - q.y - .022 * math.sin(math.pi * t) * (q.y < .3)))
    pins = lambda x, y: y < .01 and abs(((x + W / 2) / W * (hooks - 1)) % 1 - .5) > .40
    drape('Curtain', 'curtain_green', None, -W / 2, W / 2, 0, 1.80, 0, .026, 90, 1.2, .3, .003, seed=31, shape=shape, pin=pins, lump=0, uvturn=True)
    with Obj('Rings'):
        for x in at_:
            tube([(x, .016 * math.cos(a), R - .012 + .022 * math.sin(a)) for a in [6.283 * i / 14 for i in range(15)]], .0018, 'brass', 6, False)


# ------------------------------------------------------------------ attic: dust sheets
@prop
def sheet_armchair():
    piece('kit_wing_chair')
    GROUND()
    drape('Sheet', 'dustsheet', None, -1.15, 1.15, -1.2, 1.1, 1.24, .036, 110, 2.5, .3, .005, seed=41, lump=.03)


@prop
def sheet_table():
    block((0, 0, .73), (1.3, .8, .06))
    for x in (-.55, .55):
        for y in (-.3, .3):
            block((x, y, .35), (.07, .07, .70))
    block((.2, .05, .95), (.34, .28, .34), 20)
    GROUND()
    drape('Sheet', 'dustsheet', None, -1.35, 1.35, -1.05, 1.05, 1.24, .036, 110, 2.5, .3, .005, seed=43, lump=.03)


@prop
def sheet_mirror():
    """A tall mirror under a sheet, leaning back a little."""
    block((0, 0, .85), (.72, .10, 1.7))
    GROUND()
    drape('Sheet', 'dustsheet', None, -.75, .75, -1.7, 1.7, 1.78, .036, 120, 2.5, .3, .005, seed=44, lump=.03, shape=lambda q: Vector((q.x, q.y * .5, q.z - .5 * max(0, abs(q.y) - .1))))


def main():
    reset()
    materials.make()
    only = set(','.join(ARGS[1:]).split(',')) - {''}
    for n, f in P.items():
        if only and n not in only:
            continue
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        rnd.seed(n)
        f()
        clear()
        export(os.path.join(PROPS, n + '.glb'))
        print('PROPS', n, flush=True)


main()
