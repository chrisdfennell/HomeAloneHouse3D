"""What of a piece of furniture is solid: a few boxes per piece, measured from the model itself -> data/solids.json.
A sofa gets a low seat and a high back, a round table no corners, and a table stays open underneath.
    blender --background --factory-startup --python blender/solids.py -- <repo>"""
import bpy, json, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = sys.argv[sys.argv.index('--') + 1]
CELL, SAME, OPEN = .06, .07, .54       # grid, heights that count as one, and how high it must be under something to stay open
props = json.load(open(os.path.join(ROOT, 'data', 'props.json')))['props']
names = sorted({p['name'] for p in props if p['col'] == 'box'})
out = {}
for name in names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f = os.path.join(ROOT, 'assets', 'props', name + '.glb')
    if not os.path.exists(f):
        continue
    bpy.ops.import_scene.gltf(filepath=f)
    bpy.context.view_layer.update()
    V, F = [], []
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'col' in o.name.lower() and ('only' in o.name.lower() or o.name.startswith('Collision')):
            continue
        n = len(V)
        V += [o.matrix_world @ v.co for v in o.data.vertices]
        F += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    if not F:
        continue
    lo, hi = [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]
    tree = BVHTree.FromPolygons(V, F)
    nx, ny = max(1, round((hi[0] - lo[0]) / CELL)), max(1, round((hi[1] - lo[1]) / CELL))
    cx, cy = (hi[0] - lo[0]) / nx, (hi[1] - lo[1]) / ny
    cell = {}
    for i in range(nx):
        for j in range(ny):
            tops, unders = [], []
            for ox, oy in ((.5, .5), (.15, .15), (.85, .85), (.15, .85), (.85, .15)):
                x, y = lo[0] + (i + ox) * cx, lo[1] + (j + oy) * cy
                a = tree.ray_cast(Vector((x, y, hi[2] + 1)), Vector((0, 0, -1)))[0]
                if a is None:
                    continue
                tops.append(a.z)
                unders.append(tree.ray_cast(Vector((x, y, lo[2] - 1)), Vector((0, 0, 1)))[0].z)
            if len(tops) < 2:
                continue
            u = min(unders)
            cell[i, j] = (max(tops), u if u > OPEN else min(0, lo[2]))
    boxes = []
    while cell:
        (i, j), (t, u) = max(cell.items(), key=lambda c: (round(c[1][0], 2), -c[0][0], -c[0][1]))
        ok = lambda a, b: (a, b) in cell and t - SAME <= cell[a, b][0] and abs(cell[a, b][1] - u) < SAME
        best = None
        for sx in (1, -1):                     # the biggest rectangle that starts here
            w = 0
            while ok(i + sx * w, j):
                w += 1
            for ww in range(w, 0, -1):
                up = down = 0
                while all(ok(i + sx * k, j + up + 1) for k in range(ww)):
                    up += 1
                while all(ok(i + sx * k, j - down - 1) for k in range(ww)):
                    down += 1
                if best is None or ww * (up + down + 1) > best[0]:
                    best = (ww * (up + down + 1), min(i, i + sx * (ww - 1)), ww, j - down, up + down + 1)
        _, a, w, b, h = best
        for x in range(a, a + w):
            for y in range(b, b + h):
                del cell[x, y]
        x0, x1, y0, y1 = lo[0] + a * cx, lo[0] + (a + w) * cx, lo[1] + b * cy, lo[1] + (b + h) * cy
        boxes.append([round(v, 3) for v in ((x0 + x1) / 2, (t + u) / 2, -(y0 + y1) / 2, x1 - x0, max(.02, t - u), y1 - y0)])
    out[name] = boxes
json.dump(out, open(os.path.join(ROOT, 'data', 'solids.json'), 'w', newline='\n'), separators=(',', ':'))
print('PROPS solids', len(out), 'pieces', sum(map(len, out.values())), 'boxes; most:', sorted(((len(b), n) for n, b in out.items()), reverse=True)[:8])
