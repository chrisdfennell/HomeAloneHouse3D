"""Joins everything that never moves into one mesh per room (assets/static.glb) and bakes the bounced light of the rooms
named after the repo folder with Cycles into data/light/<room>.bin.gz (half floats, rgba).
  -- <repo> living,hall 2048 256        rooms, size, samples
Direct lamp light stays live in the game; the bake holds what bounces, plus everything that glows (shades, fire, tree lights, TV, night sky)."""
import sys, os, json, re, math, gzip, struct, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import plan

ARGS = sys.argv[sys.argv.index('--') + 1:]
ROOT = ARGS[0]
# hall = bake it; hall= : use the light map there is, as long as the room's mesh is still the same one; hall:1024 = in this size
ASK = [r for r in (ARGS[1] if len(ARGS) > 1 else '').split(',') if r and r != 'none']
WANT = [r.rstrip('=').split(':')[0] for r in ASK]
SIZE = int(ARGS[2]) if len(ARGS) > 2 else 2048
SAMPLES = int(ARGS[3]) if len(ARGS) > 3 else 256
OLD = json.load(open(os.path.join(ROOT, 'data', 'static.json'))) if os.path.exists(os.path.join(ROOT, 'data', 'static.json')) else {}
SIZES = {w: int(a.split(':')[1]) if ':' in a else OLD.get('lightmaps', {}).get(w, SIZE) if a.endswith('=') else SIZE for w, a in zip(WANT, ASK)}
KEYS = {}
QUICK = all(a.endswith('=') for a in ASK)
LM = .004                       # lumens to the game's light energy; House.cs uses the same
MOVING = ('Screen', 'Handset', 'Cookie', 'Train', 'Dancer', 'Pendulum', 'Shade', 'Bulb', 'Hatch', 'Door_', 'Handlebar', 'Sash', 'Switchlever')
KEEP_LIVE = ('N_Tree', 'N_Far', 'N_Lawn', 'M_Lawn', 'N_Hills', 'N_Glass', 'M_Paving', 'N_Trunk', 'N_Bigtree', 'N_Shrub', 'N_Zipline')
GLOWS = ('lampshade', 'lampbrass', 'filament', 'flame', 'bulb_r', 'bulb_g', 'bulb_b', 'bulb_y', 'bulb_w', 'starlight', 'litwindow', 'ember', 'redlamp', 'lampwhite', 'taillight')
UNLIT_PROPS = ('christmas_tree', 'toy_train')
# '_glow' throws no shadow. '_fine' is greenery: a hundred thousand needles would eat the light map, the room's probe lights them well enough.
OUTDOORS = ('N_Roof', 'N_Chimney', 'M_Chimney')      # lies against the rooms, never seen from them
MERGE = dict(vestibule='hall', kitchenback='kitchen', basementback='basement', brotherwing='brother')
ROOMS = [(MERGE.get(r['name'], r['name']), r['box']) for r in plan.game_rooms()]


def room_of(p):
    """The room a point lies in, or the nearest one when it lies inside a wall."""
    best, d = 'outside', .16
    for n, (x0, x1, h0, h1, z0, z1) in ROOMS:
        e = max(x0 - p.x, p.x - x1, h0 - p.z, p.z - h1, z0 + p.y, -p.y - z1, 0)
        if e < d:
            best, d = n, e
    return best


def kelvin(k):
    t = k / 100
    r = 1. if t <= 66 else 1.2929 * (t - 60) ** -.1332
    g = (.39008 * math.log(t) - .63184) if t <= 66 else 1.1299 * (t - 60) ** -.0755
    b = 1. if t >= 66 else 0. if t <= 19 else .54321 * math.log(t - 10) - 1.19625
    return [max(0, min(1, x)) ** 2.2 for x in (r, g, b)]


def lamp_color(k):
    """The colour a camera set to 3300 K would see, at equal brightness."""
    a, w = kelvin(k), kelvin(3300)
    c = [x / y for x, y in zip(a, w)]
    l = .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    return [.65 * x / l + .35 for x in c]           # eyes and cameras adapt part of the way


def split_rooms(ob, buckets, manifest):
    """Applies modifiers and hands every face to the room it looks into."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(ob.matrix_world)
    manifest['hidden'].append(ob.name)
    cut_slabs(me)
    groups = {}
    for p in me.polygons:
        glow = '_glow' if me.materials and me.materials[p.material_index].name in GLOWS else '_fine' if 'Garland' in ob.name else ''
        groups.setdefault(('outside' if ob.name.startswith(OUTDOORS) or (me.materials and me.materials[p.material_index].name == 'shingle') else room_of(p.center + p.normal * .05)) + glow, []).append(p.index)
    for room, faces in groups.items():
        part = bpy.data.objects.new('part', sub_mesh(me, faces))
        bpy.context.scene.collection.objects.link(part)
        buckets.setdefault(room, []).append(part)


def cut_slabs(me):
    """Floors and ceilings reach through several rooms: cut them where the rooms end."""
    if not any(p.area > 1.5 and abs(p.normal.z) > .95 for p in me.polygons):
        return
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    for axis in (0, 1):
        for at in sorted({round(v, 3) for n, r in ROOMS for v in (r[:2] if axis == 0 else (-r[4], -r[5]))}):
            big = [f for f in b.faces if abs(f.normal.z) > .95 and f.calc_area() > .3 and min(v.co[axis] for v in f.verts) < at - .01 and max(v.co[axis] for v in f.verts) > at + .01]
            if big:
                geom = list({e for f in big for e in f.edges}) + list({v for f in big for v in f.verts}) + big
                no = Vector((1, 0, 0)) if axis == 0 else Vector((0, 1, 0))
                bmesh.ops.bisect_plane(b, geom=geom, dist=1e-5, plane_co=no * at, plane_no=no)
    b.to_mesh(me)
    b.free()


def smooth(light, pos, nor, levels=(1, 2, 4), reach=.16):
    """Takes the grain out of a light map. Only texels close by in the room and facing the same way are mixed, so nothing smears round a corner."""
    full = (np.abs(nor).sum(-1) > .1).astype(np.float32)
    n = nor * 2 - 1
    out = light.copy()
    for step in levels:
        tot, wsum = np.zeros_like(out), np.zeros(full.shape, np.float32)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                m = lambda a: np.roll(a, (dy * step, dx * step), (0, 1))
                w = (6, 4, 1)[abs(dx)] * (6, 4, 1)[abs(dy)] * m(full)
                w = w * np.exp(-((m(pos) - pos) ** 2).sum(-1) / (2 * reach * reach)) * ((m(n) * n).sum(-1) > .9)
                tot += m(out) * w[..., None]
                wsum += w
        ok = (wsum > 0) & (full > 0)
        out[ok] = tot[ok] / wsum[ok][:, None]
    return out


def sub_mesh(me, faces):
    if len(faces) == len(me.polygons):
        return me.copy()
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    keep = set(faces)
    b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.index not in keep], context='FACES')
    m = bpy.data.meshes.new('part')
    for x in me.materials:
        m.materials.append(x)
    b.to_mesh(m)
    b.free()
    return m


def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o


def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences       # for this run only, never saved
    for t in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI'):
        try:
            p.compute_device_type = t
            p.get_devices()
            ds = [d for d in p.devices if d.type == t]
            if ds:
                for d in p.devices:
                    d.use = d.type == t and 'Graphics' not in d.name
                bpy.context.scene.cycles.device = 'GPU'
                print('BAKE on', [d.name for d in p.devices if d.use])
                return
        except Exception as e:
            pass
    print('BAKE on the processor')


def main():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'blender', 'out', 'house.blend'))
    sc = bpy.context.scene
    manifest, buckets = {'hidden': [], 'lightmaps': {}}, {}
    shadow_only = []
    for o in list(sc.objects):
        if o.type != 'MESH':
            continue
        if o.name[:2] in ('X_', 'R_'):
            bpy.data.objects.remove(o)
        elif o.name.startswith(KEEP_LIVE) or o.name.startswith(MOVING):
            shadow_only.append(o)
        else:
            split_rooms(o, buckets, manifest)
            bpy.data.objects.remove(o)
    # furniture
    cache = {}
    for p in json.load(open(os.path.join(ROOT, 'data', 'props.json')))['props']:
        f = os.path.join(ROOT, 'assets', 'props', p['name'] + '.glb')
        if not os.path.exists(f) or QUICK and p['name'][:3] in ('ph_', 'kit'):          # the pack's pieces only throw shadows here
            continue
        if p['name'] not in cache:
            old = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=f)
            new = [o for o in bpy.data.objects if o not in old]
            bpy.context.view_layer.update()
            cache[p['name']] = []
            for o in new:
                if o.type == 'MESH' and 'colonly' not in o.name:
                    for i, m in enumerate(o.data.materials):        # use the house's own slot of that name
                        n = re.sub(r'\.\d{3}$', '', m.name)
                        if n in bpy.data.materials:
                            o.data.materials[i] = bpy.data.materials[n]
                    cache[p['name']].append((o.name, o.data, o.matrix_world.copy()))
            for o in new:
                bpy.data.objects.remove(o)
        x, y, z = p['pos']
        from mathutils import Matrix
        M = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(p.get('rot', 0)), 4, 'Z') @ Matrix.Rotation(math.radians(p.get('rx', 0)), 4, 'X') @ Matrix.Diagonal((*((s_[0], s_[2], s_[1]) if isinstance(s_ := p.get('s', 1), list) else (s_,) * 3), 1))
        for n, me, w in cache[p['name']]:
            o = bpy.data.objects.new('p', me.copy())
            o.data.transform(M @ w)
            sc.collection.objects.link(o)
            base = re.sub(r'^[A-Z]_', '', n)
            if p['name'] in UNLIT_PROPS or p['name'][:3] in ('ph_', 'kit') or base.startswith(MOVING):
                shadow_only.append(o)
            else:
                room = room_of(Vector((x, -z, y + .3)))
                me = o.data
                for g in (False, True):
                    faces = [q.index for q in me.polygons if (me.materials[q.material_index].name in GLOWS) == g]
                    if faces:
                        part = bpy.data.objects.new('p', sub_mesh(me, faces))
                        sc.collection.objects.link(part)
                        buckets.setdefault(room + ('_glow' if g else ''), []).append(part)
                bpy.data.objects.remove(o)
    rooms = {r: join(obs, 'Static_' + r) for r, obs in buckets.items()}
    print('STATIC', {r: len(o.data.polygons) for r, o in rooms.items()}, round(time.time() - t0), 's')
    # second UV set for the rooms that get baked light
    for r in WANT:
        o = rooms[r]
        o.data.uv_layers.active = o.data.uv_layers[0]
        l = o.data.uv_layers.new(name='Light')
        o.data.uv_layers.active = l
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=.00005, use_sharp_edge_from_normals=False)
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=1.6 / SIZES[r], area_weight=0, correct_aspect=False, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        o.data.uv_layers.active = o.data.uv_layers[0]
        o.data.uv_layers[0].active_render = True
        co, uv = np.empty(len(o.data.vertices) * 3, np.float32), np.empty(len(o.data.loops) * 2, np.float32)
        o.data.vertices.foreach_get('co', co)
        o.data.uv_layers['Light'].data.foreach_get('uv', uv)          # not through l: that pointer is dead after edit mode
        KEYS[r] = '%d-%08x' % (SIZES[r], zlib.crc32(np.round(uv, 4).tobytes(), zlib.crc32(np.round(co, 3).tobytes())))
        print('UNWRAP', r, KEYS[r], round(time.time() - t0), 's')
    # export before baking touches the materials
    bpy.ops.object.select_all(action='DESELECT')
    for o in rooms.values():
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, 'assets', 'static.glb'), export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_normals=True, export_texcoords=True, export_image_format='NONE', export_animations=False)
    todo = [r for r, a in zip(WANT, ASK) if not (a.endswith('=') and OLD.get("keys", {}).get(r, KEYS[r]) == KEYS[r])]
    manifest['lightmaps'].update({r: SIZES[r] for r in WANT})
    print('BAKE needed for', todo or 'nothing')
    if todo and QUICK:
        raise SystemExit('ask for these without the = : ' + ','.join(todo))
    if todo:
        bake(rooms, manifest, t0, todo)
    old = os.path.join(ROOT, 'data', 'static.json')
    if os.path.exists(old):                             # keep the light of rooms baked earlier
        for k, v in json.load(open(old))['lightmaps'].items():
            manifest['lightmaps'].setdefault(k, v)
    manifest['keys'] = KEYS
    manifest['lightmaps'] = {k: v for k, v in manifest['lightmaps'].items() if k in WANT}
    json.dump(manifest, open(old, 'w', newline='\n'), indent=1)
    print('BAKE done', round(time.time() - t0), 's')


def bake(rooms, manifest, t0, todo):
    sc = bpy.context.scene
    lights = []
    for l in json.load(open(os.path.join(ROOT, 'data', 'lamps.json')))['lamps']:
        d = bpy.data.lights.new(l['name'], 'POINT')
        d.energy = l['lm'] * LM * 4 * math.pi ** 2
        d.color = tuple((int(l['color'][i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) if 'color' in l else lamp_color(l['k'])
        d.shadow_soft_size = max(l['size'], .02)
        o = bpy.data.objects.new(l['name'], d)
        x, y, z = l['pos']
        o.location = (x, -z, y)
        sc.collection.objects.link(o)
        o['baked'] = l.get('baked', False)
        lights.append(o)
    s = bpy.data.lights.new('moon', 'SUN')
    s.energy, s.color, s.angle = .10, (.45, .62, 1), .01
    m = bpy.data.objects.new('moon', s)
    m.rotation_euler = (math.radians(52), 0, math.radians(-30))
    sc.collection.objects.link(m)
    lights.append(m)
    w = bpy.data.worlds.new('night')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .022, .055, 1)
    for r, o in rooms.items():
        if r.endswith('_glow'):
            o.visible_shadow = False
    for o in sc.objects:
        if 'Bulb' in o.name:
            o.visible_shadow = False
    for o in sc.objects:                                  # window panes would only add noise
        if o.name.startswith('N_Glass'):
            o.hide_render = True
    # what the shade really gives off, and the picture on the tube
    glow = {'linenshade': ((1., .72, .44), 8.), 'screenoff': ((.25, .38, .62), .9), 'filament': ((1, .7, .4), 0.), 'lampshade': ((1., .7, .42), 2.2), 'flame': ((1, .55, .2), 5.)}
    for n, (c, e) in glow.items():
        if n in bpy.data.materials:
            p = next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
            p.inputs['Emission Color'].default_value = (*c, 1)
            p.inputs['Emission Strength'].default_value = e
    sc.render.engine = 'CYCLES'
    gpu()
    c = sc.cycles
    c.samples, c.use_denoising, c.sample_clamp_indirect, c.sample_clamp_direct = SAMPLES, False, 4, 8                 # its own denoiser does nothing in a bake, see smooth()
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.caustics_reflective, c.caustics_refractive = 8, 6, 2, False, False
    sc.render.bake.margin, sc.render.bake.margin_type = 6, 'EXTEND'
    sc.render.bake.use_clear = True
    os.makedirs(os.path.join(ROOT, 'data', 'light'), exist_ok=True)
    for r in todo:
        SIZE = SIZES[r]
        o = rooms[r]
        im = bpy.data.images.new('light_' + r, SIZE, SIZE, alpha=False, float_buffer=True)
        for m in o.data.materials:
            nt = m.node_tree
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = im
            n.select = True
            nt.nodes.active = n
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        o.data.uv_layers.active = o.data.uv_layers['Light']
        o.data.uv_layers[0].active_render = True
        tot = np.zeros((SIZE, SIZE, 4), np.float32)
        for what, lamps_on in ((({'INDIRECT'}), True), (({'DIRECT'}), False)):
            for l in lights:
                l.hide_render = not lamps_on and not l.get('baked', False)
            bpy.ops.object.bake(type='DIFFUSE', pass_filter=what, uv_layer='Light', margin=6, use_clear=True)
            px = np.empty(SIZE * SIZE * 4, np.float32)
            im.pixels.foreach_get(px)
            tot += np.nan_to_num(px, nan=0, posinf=0, neginf=0).reshape(SIZE, SIZE, 4)
            print('BAKE', r, what, round(time.time() - t0), 's', 'mean', px.reshape(-1, 4)[:, :3].mean())
        for l in lights:
            l.hide_render = False
        guide = []
        c.samples = 1
        sc.render.bake.normal_space = 'OBJECT'
        for what in ('POSITION', 'NORMAL'):
            bpy.ops.object.bake(type=what, uv_layer='Light', margin=6, use_clear=True)
            px = np.empty(SIZE * SIZE * 4, np.float32)
            im.pixels.foreach_get(px)
            guide.append(px.reshape(SIZE, SIZE, 4)[..., :3])
        c.samples = SAMPLES
        print('BAKE guide', guide[0].min((0, 1)), guide[0].max((0, 1)), guide[1].min(), guide[1].max())
        def grain(a):
            g, f = a[..., :3].mean(-1), np.abs(guide[1]).sum(-1) > .1
            return round(float(np.median(np.abs(g[1:] - g[:-1])[f[1:] & f[:-1]]) / np.median(g[f])), 4)
        before = grain(tot)
        tot[..., :3] = smooth(tot[..., :3], *guide)
        print('BAKE', r, 'grain', before, '->', grain(tot), round(time.time() - t0), 's')
        tot = np.flipud(tot)
        tot[..., 3] = 1
        with gzip.open(os.path.join(ROOT, 'data', 'light', r + '.bin.gz'), 'wb', 5) as f:
            f.write(struct.pack('<II', SIZE, SIZE) + np.clip(tot, 0, 6e4).astype(np.float16).tobytes())
        manifest['lightmaps'][r] = SIZE
        for m in o.data.materials:
            m.node_tree.nodes.remove(m.node_tree.nodes.active)


main()
