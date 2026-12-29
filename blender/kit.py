"""Small modelling kit used by the build scripts: textures, materials, primitives, export.
Everything is generated here; nothing is loaded from disk. Units are metres, Z is up."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import tessellate_polygon

rnd = random.Random(1224)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


# ---------------------------------------------------------------- textures
def hexc(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def lin(h):
    c = hexc(h)
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


def noise(n, fx, fy, seed):
    """Tileable noise, 0..1, with about fx by fy blobs over the tile."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    k = np.fft.fftfreq(n) * n
    ky, kx = np.meshgrid(k, k, indexing='ij')
    f *= np.exp(-((kx / fx) ** 2 + (ky / fy) ** 2))
    f[0, 0] = 0
    a = np.real(np.fft.ifft2(f))
    return np.clip(a / (a.std() * 5) + 0.5, 0, 1)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def grid(n):
    p = (np.arange(n) + 0.5) / n
    v, u = np.meshgrid(p, p, indexing='ij')
    return u, v


def tex_blocks(n, rows, cols, size, ca, cb, mortar, gap, seed, offset=0.5, ramp=0.0, jitter=0.35, uneven=0.0):
    """Bricks, shingles, stones or tiles: returns colour and height."""
    r = np.random.default_rng(seed)
    u, v = grid(n)
    row = np.floor(v * rows).astype(int) % rows
    fv = v * rows - np.floor(v * rows)
    shift = (row % 2) * offset if not uneven else r.random(rows)[row]
    edges = np.sort(np.clip((np.arange(cols) + r.uniform(-uneven, uneven, (rows, cols))) / cols, 0, 1), axis=1)
    x = (u + shift / cols) % 1.0
    col = np.zeros((n, n), int) - 1
    lo = np.zeros((n, n))
    hi = np.ones((n, n))
    for c in range(cols):
        e = edges[row, c]
        m = x >= e
        col = np.where(m, c, col)
        lo = np.where(m, e, lo)
        nxt = edges[row, c + 1] if c + 1 < cols else edges[row, 0] + 1
        hi = np.where(m, nxt, hi)
    first = col < 0
    lo = np.where(first, edges[row, cols - 1] - 1, lo)
    hi = np.where(first, edges[row, 0], hi)
    col = np.where(first, cols - 1, col)
    du = np.minimum(x - lo, hi - x) * size
    dv = np.minimum(fv, 1 - fv) / rows * size
    wob = (noise(n, 40, 40, seed + 1) - 0.5) * gap * 0.9
    d = np.minimum(du, dv) + wob
    mask = step(gap * 0.4, gap * 1.0, d)
    rr = r.random((rows, cols))[row, col]
    fine = noise(n, 60, 60, seed + 2)
    body = mix(hexc(ca) * np.ones((n, n, 3)), hexc(cb), np.clip(rr * jitter * 2 + (fine - .5) * .5, 0, 1))
    body *= (0.86 + 0.28 * noise(n, 9, 9, seed + 3))[..., None]
    c = mix(hexc(mortar) * (0.85 + 0.3 * fine)[..., None], body, mask)
    h = mask * (0.75 + 0.25 * rr) + fine * 0.18 + ramp * (1 - fv) * mask
    return c, h


def tex_planks(n, rows, size, ca, cb, seed, gap=0.0025, joints=1):
    r = np.random.default_rng(seed)
    u, v = grid(n)
    row = np.floor(v * rows).astype(int) % rows
    fv = v * rows - np.floor(v * rows)
    ix = np.arange(n)[None, :].repeat(n, 0)
    iy = np.arange(n)[:, None].repeat(n, 1)
    j = r.random(rows)[row]
    x = (u + j) % 1.0
    half = np.floor(x * joints).astype(int)
    fx = x * joints - half
    tone = r.random((rows, joints))[row, half]
    off = (r.random(rows) * n).astype(int)[row] + half * 97
    g = 0.6 * noise(n, 3, 70, seed + 1) + 0.4 * noise(n, 5, 150, seed + 2)
    g = g[iy, (ix + off) % n]
    c = mix(hexc(ca) * np.ones((n, n, 3)), hexc(cb), np.clip(g * 0.9 + (tone - .5) * .55, 0, 1))
    d = np.minimum(np.minimum(fv, 1 - fv) / rows, np.minimum(fx, 1 - fx) / joints if joints else 9) * size
    m = step(0.0, gap, d)
    c = c * (0.35 + 0.65 * m)[..., None]
    return c, m * 0.8 + g * 0.25


def tex_wood(n, ca, cb, seed):
    g = 0.55 * noise(n, 2.2, 38, seed) + 0.45 * noise(n, 4, 130, seed + 1)
    return mix(hexc(ca) * np.ones((n, n, 3)), hexc(cb), step(.2, .85, g)), g * .3


def tex_flat(n, ca, cb, seed, f=30):
    g = .5 * noise(n, f, f, seed) + .5 * noise(n, f * 4, f * 4, seed + 1)
    return mix(hexc(ca) * np.ones((n, n, 3)), hexc(cb), g), g


def tex_weave(n, ca, cb, seed, threads=64):
    u, v = grid(n)
    a = np.sin(u * threads * 2 * np.pi)
    b = np.sin(v * threads * 2 * np.pi)
    h = .5 + .25 * np.where(a * b > 0, a, b)
    g = np.clip(.5 * h + .5 * noise(n, 20, 20, seed), 0, 1)
    return mix(hexc(ca) * np.ones((n, n, 3)), hexc(cb), g), h


def spots(n, cells, stagger=True):
    """Polar coordinates around the nearest point of a staggered lattice."""
    u, v = grid(n)
    best = np.full((n, n), 9.0)
    ang = np.zeros((n, n))
    idx = np.zeros((n, n), int)
    pts = [((i + (.5 if stagger and j % 2 else 0) + .25) / cells, (j + .5) / cells) for j in range(cells) for i in range(cells)]
    for k, (px, py) in enumerate(pts):
        dx = (u - px + .5) % 1 - .5
        dy = (v - py + .5) % 1 - .5
        d = np.hypot(dx, dy) * cells
        m = d < best
        best = np.where(m, d, best)
        ang = np.where(m, np.arctan2(dy, dx), ang)
        idx = np.where(m, k, idx)
    return best, ang, idx


def tex_paper(n, kind, ca, cb, cc, seed):
    """Wallpapers and wrapping papers. Own motifs."""
    u, v = grid(n)
    g = noise(n, 60, 60, seed)
    c = hexc(ca) * (0.93 + .14 * g)[..., None]
    if kind == 'stripe':          # broad stripe, thin companion line
        s = np.abs(((u * 4) % 1) - .5)
        c = mix(c, hexc(cb), step(.27, .255, s))
        c = mix(c, hexc(cc), step(.012, .004, np.abs(s - .33)))
    elif kind == 'fern':
        d, a, k = spots(n, 4)
        x, y = d * np.cos(a), d * np.sin(a)
        stem = step(.02, .008, np.abs(x)) * (np.abs(y) < .38)
        leaf = np.zeros_like(x)
        for i in range(7):
            yy = -.3 + i * .1
            w = .22 - abs(i - 2.5) * .03
            for s in (-1, 1):
                px, py = s * x, y - yy - s * x * .55
                leaf = np.maximum(leaf, step(1.05, .9, np.hypot((px - w / 2) / (w / 2), py / .03)))
        c = mix(c, hexc(cb), np.maximum(stem, leaf))
        c = mix(c, hexc(cc), step(.03, .015, np.hypot(x, y - .42)))
    elif kind == 'star':
        d, a, k = spots(n, 4)
        r1 = .17 * (.62 + .38 * np.cos(5 * (a - np.pi / 2)))
        c = mix(c, hexc(cb), step(r1 + .015, r1, d) * (k % 3 != 0))
        c = mix(c, hexc(cc), step(.045, .03, d) * (k % 3 == 0))
    elif kind == 'cone':          # stacked scales, a pine cone seen by a tired decorator
        d, a, k = spots(n, 3)
        x, y = d * np.cos(a), d * np.sin(a)
        body = step(1.02, .96, np.hypot(x / .17, (y + .02) / .26))
        sc = np.sin((y * 30)) * np.cos((x * 34) + np.floor(y * 30 / np.pi) * np.pi)
        c = mix(c, hexc(cb), body * (.45 + .55 * step(-.2, .4, sc)))
        nd = np.zeros_like(x)
        for t in (-.9, -.45, .0, .45, .9):
            px = x * math.cos(t) + (y - .24) * math.sin(-t)
            py = x * math.sin(t) + (y - .24) * math.cos(t)
            nd = np.maximum(nd, step(.014, .005, np.abs(px)) * (py > 0) * (py < .19))
        c = mix(c, hexc(cc), nd)
    elif kind == 'dots':
        d, a, k = spots(n, 5)
        c = mix(c, hexc(cb), step(.2, .18, d))
    elif kind == 'diag':
        s = ((u + v) * 4) % 1
        c = mix(c, hexc(cb), step(.02, .0, np.abs(s - .5) - .2))
        c = mix(c, hexc(cc), step(.02, .0, np.abs(s - .5) - .06))
    elif kind == 'flake':
        d, a, k = spots(n, 3)
        arm = np.abs(np.sin(3 * a)) * d
        f = step(.022, .01, arm) * (d < .3)
        f = np.maximum(f, step(.02, .008, np.abs(d - .16)) * (np.abs(np.sin(3 * a)) < .5))
        c = mix(c, hexc(cb), f)
    return np.clip(c, 0, 1), g * .15


def tex_check(n, ca, cb, seed, k=2):
    u, v = grid(n)
    m = (np.floor(u * k) + np.floor(v * k)) % 2
    fu, fv = (u * k) % 1, (v * k) % 1
    d = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    e = step(.004, .014, d)
    g = noise(n, 6, 6, seed)
    c = mix(hexc(ca) * np.ones((n, n, 3)), hexc(cb), m) * (.88 + .22 * g)[..., None] * (.55 + .45 * e)[..., None]
    return c, e


def tex_rug(n, ca, cb, cc, seed, medal=True):
    """One rug, uv 0..1 over the whole rug."""
    u, v = grid(n)
    e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    q = np.round(np.abs(u - .5) * 40) / 40 + np.round(np.abs(v - .5) * 40) / 40
    c = hexc(ca) * np.ones((n, n, 3))
    c = mix(c, hexc(cb), ((np.floor(q * 20) % 4) == 0) * (e > .12) * 1.0)
    if medal:
        c = mix(c, hexc(cc), (q < .2) * 1.0)
        c = mix(c, hexc(ca), (q < .12) * 1.0)
        c = mix(c, hexc(cb), (q < .06) * 1.0)
    c = mix(c, hexc(cb), (e < .11) * 1.0)
    z = np.abs(((u + v) * 20) % 1 - .5)
    c = mix(c, hexc(cc), (e < .09) * (e > .04) * (z < .22) * 1.0)
    c = mix(c, hexc(ca), (e < .02) * 1.0)
    w, h = tex_weave(n, '000000', 'ffffff', seed, 96)
    return np.clip(c * (.8 + .3 * w), 0, 1), h


def tex_painting(n, seed):
    """A small landscape: sky, sun or moon, ranges of hills."""
    r = np.random.default_rng(seed)
    u, v = grid(n)
    pal = [('27374f', 'e8a56b', 'f6e3b4'), ('31556b', 'cfe0dc', 'fff4d6'), ('3a2a4d', 'd88a86', 'ffe2b0')][seed % 3]
    c = mix(hexc(pal[1]) * np.ones((n, n, 3)), hexc(pal[0]), np.clip(v * 1.3 - .3, 0, 1))
    c = mix(c, hexc(pal[2]), step(.075, .06, np.hypot(u - r.uniform(.25, .75), v - .68)))
    for i in range(5):
        y = .6 - i * .11
        ph = r.random(4) * 7
        line = y + .05 * np.sin(u * (4 + i) + ph[0]) + .03 * np.sin(u * 11 + ph[1]) + .012 * np.sin(u * 27 + ph[2])
        tone = hexc(pal[0]) * (1 - i * .16) + hexc(['5b7d6a', '7a8a5a', '8a6a4a'][seed % 3]) * i * .13
        c = mix(c, np.clip(tone, 0, 1), step(.004, -.004, v - line))
    c *= (.85 + .3 * noise(n, 25, 60, seed))[..., None]
    return np.clip(c, 0, 1), noise(n, 30, 90, seed)


def image(name, arr, data=False):
    n = arr.shape[0]
    im = bpy.data.images.new(name, n, arr.shape[1], alpha=False)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    px = np.ones((n, arr.shape[1], 4), np.float32)
    px[..., :3] = np.clip(arr, 0, 1)
    im.pixels.foreach_set(px.ravel())
    im.update()
    im.pack()
    return im


def normal_map(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    z = np.ones_like(h)
    l = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / l, -dy / l, z / l], -1) * .5 + .5


# ---------------------------------------------------------------- materials
MATS = {}


TEXDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')


class Mat:
    """One material slot. Its pictures live in textures/<slot>_c|_n|_arm.jpg, shared by Blender (for baking light) and the game,
    which reads everything below from data/materials.json. relief = slot whose normal and wear are borrowed."""
    def __init__(s, name, color='ffffff', rough=1., metal=0., tex=None, tile=1., bump=1., emit=None, power=1., alpha=1., grain=False, fit=False, tall=None, relief=None, share=None, coat=0., edge=None, **more):
        s.name, s.tile, s.grain, s.fit, s.edge = name, tile, grain, fit, edge
        m = s.m = bpy.data.materials.new(name)
        m.use_nodes = m.use_fake_user = True
        nt = m.node_tree
        p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value = lin(color)
        p.inputs['Roughness'].default_value = min(rough, 1)
        p.inputs['Metallic'].default_value = metal
        os.makedirs(TEXDIR, exist_ok=True)
        if tex:                                   # painted here with numpy, saved next to the photographed ones
            c, h = tex
            save_png(os.path.join(TEXDIR, name + '_c.png'), c)
            if h is not None and not relief:
                save_png(os.path.join(TEXDIR, name + '_n.png'), normal_map(h, 1.))
        find = lambda slot, t: next((f'{slot}_{t}.{x}' for x in ('jpg', 'png') if os.path.exists(os.path.join(TEXDIR, f'{slot}_{t}.{x}'))), None)
        maps = dict(c=find(share or name, 'c'), n=find(name, 'n') or find(relief or name, 'n'), arm=find(relief or name, 'arm') or find(share or name, 'arm'))
        s.info = dict(color=color, rough=rough, metal=metal, bump=bump, coat=coat, alpha=alpha, emit=emit, power=power, tile=tile, **(dict(tall=round(tile / tall, 5)) if tall else {}), **{k: v for k, v in maps.items() if v}, **more)
        if maps['c']:
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(os.path.join(TEXDIR, maps['c']), check_existing=True)
            if tall:                              # pictures that are not square
                mp = nt.nodes.new('ShaderNodeMapping')
                mp.inputs['Scale'].default_value = (1, tile / tall, 1)
                nt.links.new(nt.nodes.new('ShaderNodeUVMap').outputs[0], mp.inputs[0])
                nt.links.new(mp.outputs[0], t.inputs[0])
            mx = nt.nodes.new('ShaderNodeMix')
            mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
            mx.inputs[0].default_value = 1
            mx.inputs[7].default_value = lin(color)
            nt.links.new(t.outputs[0], mx.inputs[6])
            nt.links.new(mx.outputs[2], p.inputs['Base Color'])
        if emit:
            p.inputs['Emission Color'].default_value = lin(emit)
            p.inputs['Emission Strength'].default_value = power
        if alpha < 1:
            p.inputs['Alpha'].default_value = alpha
        MATS[name] = s


def save_png(path, arr):
    im = bpy.data.images.new('tmp', arr.shape[1], arr.shape[0], alpha=False)
    px = np.ones((arr.shape[0], arr.shape[1], 4), np.float32)
    px[..., :3] = np.clip(arr, 0, 1)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    bpy.data.images.remove(im)


# ---------------------------------------------------------------- geometry
O = None          # the object being modelled
_stack = [Matrix()]


class at:
    """Local frame for the primitives inside the block (degrees)."""
    def __init__(s, loc=(0, 0, 0), rz=0, rx=0, ry=0, scale=1, m=None):
        s.m = m if m is not None else Matrix.Translation(loc) @ Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix().to_4x4() @ Matrix.Scale(scale, 4)

    def __enter__(s):
        _stack.append(_stack[-1] @ s.m)

    def __exit__(s, *a):
        _stack.pop()


class Obj:
    """col: M mesh collision, B box collision, N none, X invisible collider only, R invisible ramp."""
    def __init__(s, name, loc=(0, 0, 0), rz=0, col='N', bevel=0., raw=False, sharp=35, parent=None):
        s.name = name if raw else f'{col}_{name}'
        s.loc, s.rz, s.bevel, s.sharp, s.parent = loc, rz, bevel, sharp, parent
        s.v, s.f, s.m, s.uv, s.sm, s.mats = [], [], [], [], [], []

    def __enter__(s):
        global O
        s.prev, O = O, s
        s.saved = _stack[:]
        _stack[:] = [Matrix()]
        return s

    def __exit__(s, et, *a):
        global O
        O = s.prev
        _stack[:] = s.saved
        if et:
            return
        me = bpy.data.meshes.new(s.name)
        me.from_pydata(s.v, [], s.f)
        for n in s.mats:
            me.materials.append(MATS[n].m)
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', s.sm)
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', [x for f in s.uv for p in f for x in p])
        me.update()
        if any(s.sm):
            me.set_sharp_from_angle(angle=math.radians(s.sharp))
        s.ob = ob = bpy.data.objects.new(s.name, me)
        ob.location = s.loc
        ob.rotation_euler = (0, 0, math.radians(s.rz))
        if s.parent:
            ob.parent = s.parent
        bpy.context.scene.collection.objects.link(ob)
        if s.bevel:
            b = ob.modifiers.new('b', 'BEVEL')
            b.width, b.segments, b.limit_method, b.angle_limit = s.bevel, 2, 'ANGLE', math.radians(50)
            b.harden_normals = False
            worn = [MATS[n].edge for n in s.mats if MATS[n].edge]
            if worn:
                me.materials.append(MATS[worn[0]].m)
                b.material = len(me.materials) - 1
            for i in range(len(me.polygons)):
                me.polygons[i].use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(s.sharp))


def copy(ob, name, loc, rz=0, scale=1):
    o = bpy.data.objects.new(name, ob.data)
    o.location, o.rotation_euler = loc, (0, 0, math.radians(rz))
    o.scale = (scale,) * 3 if not isinstance(scale, tuple) else scale
    for m in ob.modifiers:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method, b.angle_limit = m.width, m.segments, m.limit_method, m.angle_limit
    bpy.context.scene.collection.objects.link(o)
    return o


def mark(name, loc, rz=0):
    e = bpy.data.objects.new(name, None)
    e.location, e.rotation_euler = loc, (0, 0, math.radians(rz))
    bpy.context.scene.collection.objects.link(e)
    return e


def add(v, f, mat, uv, smooth=False, closed=True):
    if closed:
        vol = 0
        for q in f:
            a = Vector(v[q[0]])
            for i in range(1, len(q) - 1):
                vol += a.dot(Vector(v[q[i]]).cross(Vector(v[q[i + 1]])))
        if vol < 0:
            f = [tuple(reversed(q)) for q in f]
            uv = [list(reversed(q)) for q in uv]
    M = _stack[-1]
    n = len(O.v)
    O.v += [tuple(M @ Vector(p)) for p in v]
    O.f += [tuple(i + n for i in q) for q in f]
    ms = mat if isinstance(mat, list) else [mat] * len(f)
    for k in ms:
        if k not in O.mats:
            O.mats.append(k)
        O.m.append(O.mats.index(k))
    O.uv += uv
    O.sm += [smooth] * len(f)


def tl(mat):
    return 1 / MATS[mat].tile


BOX = [((0, 3, 2, 1), 0, 1), ((4, 5, 6, 7), 0, 1), ((0, 1, 5, 4), 0, 2), ((2, 3, 7, 6), 0, 2), ((1, 2, 6, 5), 1, 2), ((3, 0, 4, 7), 1, 2)]


def box(c, s, mat, r=None, top=None):
    """Centre and size; r = rotation (degrees); top = other material for the top face."""
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    v = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    M = MATS[mat]
    ou, ov = (rnd.random(), rnd.random()) if M.grain else (0, 0)
    uv = []
    for q, a, b in BOX:
        if M.fit:
            lo = [min(v[i][k] for i in q) for k in range(3)]
            uv.append([((v[i][a] - lo[a]) / s[a], (v[i][b] - lo[b]) / s[b]) for i in q])
            continue
        k = 1 / M.tile
        if M.grain and s[b] > s[a]:
            a, b = b, a
        base = (0, 0, 0) if M.grain else c
        uv.append([((v[i][a] + base[a]) * k + ou, (v[i][b] + base[b]) * k + ov) for i in q])
    mats = [mat, top or mat, mat, mat, mat, mat]
    with at(c, rx=r[0] if r else 0, ry=r[1] if r else 0, rz=r[2] if r else 0):
        add(v, [q for q, _, _ in BOX], mats, uv)


def b2(x0, x1, y0, y1, z0, z1, mat, top=None):
    box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, top=top)


def loft(rings, mat, caps=True, smooth=True, closed_ring=True, ulen=None):
    n = len(rings[0])
    v = [p for r in rings for p in r]
    f, uv = [], []
    k = tl(mat)
    acc = 0
    per = ulen or max(sum((Vector(r[i]) - Vector(r[(i + 1) % n])).length for i in range(n)) for r in (rings if len(rings) < 60 else rings[::9])) or 1
    for j in range(len(rings) - 1):
        h = (Vector(rings[j + 1][0]) - Vector(rings[j][0])).length
        for i in range(n if closed_ring else n - 1):
            i2 = (i + 1) % n
            f.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
            u0, u1 = per * i / n * k, per * (i + 1) / n * k
            q = [(u0, acc * k), (u1, acc * k), (u1, (acc + h) * k), (u0, (acc + h) * k)]
            uv.append([(b, a) for a, b in q] if MATS[mat].grain else q)          # grain runs along a rail, not around it
        acc += h
    if caps:
        for b, rev in ((0, True), ((len(rings) - 1) * n, False)):
            q = tuple(range(b, b + n))
            f.append(tuple(reversed(q)) if rev else q)
            uv.append([(v[i][0] * k, v[i][1] * k) for i in f[-1]])
    add(v, f, mat, uv, smooth, closed=caps)


def lathe(c, prof, mat, seg=20, smooth=True, sc=(1, 1), rot0=0.):
    rings = [[(c[0] + max(r, .0004) * sc[0] * math.cos(rot0 + 2 * math.pi * i / seg), c[1] + max(r, .0004) * sc[1] * math.sin(rot0 + 2 * math.pi * i / seg), c[2] + z) for i in range(seg)] for r, z in prof]
    loft(rings, mat, True, smooth)


def frame(p0, p1):
    d = (Vector(p1) - Vector(p0))
    q = d.to_track_quat('Z', 'Y') if d.length else Euler((0, 0, 0)).to_quaternion()
    return Matrix.Translation(p0) @ q.to_matrix().to_4x4(), d.length


def cyl(p0, p1, r, mat, seg=14, r1=None):
    M, l = frame(p0, p1)
    with at(m=M):
        lathe((0, 0, 0), [(r, 0), (r if r1 is None else r1, l)], mat, seg)


def ball(c, r, mat, seg=14, n=8):
    rx, ry, rz = r if isinstance(r, tuple) else (r, r, r)
    lathe(c, [(math.sin(math.pi * i / n), -rz * math.cos(math.pi * i / n)) for i in range(n + 1)], mat, seg, sc=(rx, ry))


def puff(c, s, mat, e=.4, seg=20, n=12, r=None):
    """Cushion: a rounded box."""
    def sp(x, p):
        return math.copysign(abs(x) ** p, x)
    rings = []
    for j in range(n + 1):
        b = -math.pi / 2 + math.pi * j / n
        cb, sb = sp(math.cos(b), e), sp(math.sin(b), e)
        rings.append([(s[0] / 2 * max(cb, .001) * sp(math.cos(a), e), s[1] / 2 * max(cb, .001) * sp(math.sin(a), e), s[2] / 2 * sb) for a in [2 * math.pi * i / seg for i in range(seg)]])
    with at(c, rx=r[0] if r else 0, ry=r[1] if r else 0, rz=r[2] if r else 0):
        loft(rings, mat)


def smooth_path(pts, k=6):
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for j in range(k):
            t = j / k
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def tube(pts, r, mat, seg=8, caps=True):
    P = [Vector(p) for p in pts]
    rings = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if abs(d.dot(up)) > .97:
            up = Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 1, 0))
        x = d.cross(up).normalized()
        y = x.cross(d).normalized()
        up = y
        rr = r(i / (len(P) - 1)) if callable(r) else r
        rings.append([tuple(p + (x * math.cos(a) + y * math.sin(a)) * rr) for a in [2 * math.pi * k / seg for k in range(seg)]])
    loft(rings, mat, caps)


def prism(poly, vec, mat, cap=None, holes=()):
    """Extrude a flat polygon (3D points) along vec."""
    loops = [[Vector(p) for p in poly]] + [[Vector(p) for p in h] for h in holes]
    vec = Vector(vec)
    flat = [p for l in loops for p in l]
    n = len(flat)
    v = [tuple(p) for p in flat] + [tuple(p + vec) for p in flat]
    f, uv, ms = [], [], []
    k = tl(mat)
    base = 0
    cen = sum(loops[0], Vector()) / len(loops[0])
    nrm = Vector()
    for i in range(len(loops[0])):
        nrm += loops[0][i].cross(loops[0][(i + 1) % len(loops[0])])
    flip = nrm.dot(vec) < 0
    for li, l in enumerate(loops):
        acc = 0
        m = len(l)
        area = Vector()
        for i in range(m):
            area += l[i].cross(l[(i + 1) % m])
        fl = (area.dot(vec) < 0) != (li > 0)
        for i in range(m):
            i2 = (i + 1) % m
            e = (l[i2] - l[i]).length
            q = (base + i, base + i2, base + i2 + n, base + i + n)
            L = vec.length
            t = [(0, acc * k), (0, (acc + e) * k), (L * k, (acc + e) * k), (L * k, acc * k)]
            f.append(tuple(reversed(q)) if fl else q)
            uv.append(list(reversed(t)) if fl else t)
            ms.append(mat)
            acc += e
        base += m
    cap = cap or mat
    ck = tl(cap)
    ax = max(range(3), key=lambda i: abs(vec[i]))
    a, b = [(1, 2), (0, 2), (0, 1)][ax]
    for tri in tessellate_polygon(loops):
        t = [flat[i] for i in tri]
        nn = (t[1] - t[0]).cross(t[2] - t[0])
        if nn.dot(vec) < 0:
            tri = tuple(reversed(tri))
        for off, rev in ((0, True), (n, False)):
            q = tuple(i + off for i in (tuple(reversed(tri)) if rev else tri))
            f.append(q)
            uv.append([(v[i][a] * ck, v[i][b] * ck) for i in q])
            ms.append(cap)
    add(v, f, ms, uv, False, closed=False)


def flat(poly, z0, z1, mat, cap=None, holes=()):
    prism([(x, y, z0) for x, y in poly], (0, 0, z1 - z0), mat, cap, [[(x, y, z0) for x, y in h] for h in holes])


def sheet(fn, nu, nv, mat, su=1., sv=1., smooth=True):
    """fn(u,v) -> point; su, sv = size in metres for the texture."""
    v = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    k = tl(mat)
    f, uv = [], []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            f.append((a, a + 1, a + nu + 2, a + nu + 1))
            uv.append([(x * su * k, y * sv * k) for x, y in ((i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv))])
    add(v, f, mat, uv, smooth, closed=False)


def quad(p, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    add(p, [(0, 1, 2, 3)], mat, [list(uv)], False, closed=False)


def star(c, r, mat, depth=.03, pts=5, inner=.45):
    p = []
    for i in range(pts * 2):
        a = math.pi / 2 + math.pi * i / pts
        q = r if i % 2 == 0 else r * inner
        p.append((c[0] + q * math.cos(a), c[1] - depth / 2, c[2] + q * math.sin(a)))
    prism(p, (0, depth, 0), mat)


def text(s, c, size, mat, depth=.004, rz=0, rx=90):
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth, 'CENTER', 'CENTER'
    ob = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = [tuple(x.co) for x in me.vertices]
    f = [tuple(p.vertices) for p in me.polygons]
    with at(c, rz=rz, rx=rx):
        add(v, f, mat, [[(0, 0)] * len(q) for q in f], False, closed=False)
    bpy.data.objects.remove(ob)


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_apply=True, export_yup=True, export_cameras=False,
                              export_lights=False, export_animations=False, export_texcoords=True, export_normals=True, export_tangents=False, export_image_format='NONE', export_extras=False)
