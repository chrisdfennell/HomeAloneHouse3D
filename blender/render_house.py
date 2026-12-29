"""Looks at the house in Blender: renders blender/out/<view>.png from house.blend and the props layout.
  -- <repo> [view ...]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:]
ROOT = ARGS[0]
VIEWS = {  # eye, target
    'outside': ((7, -14, 2.4), (-1.5, 0, 4.2)), 'front': ((0, -20, 2.2), (0, 0, 4.5)), 'back': ((-9, 21, 4.5), (0, 8, 2.5)),
    'hall': ((-1.2, .7, 1.65), (.9, 7, 1.5)), 'living': ((-2.4, .8, 1.7), (-7, 4.6, .9)), 'living2': ((-2.5, 5.4, 1.7), (-8, .2, 1)), 'dining': ((2.4, .7, 1.7), (6.5, 3.6, .7)), 'kitchen': ((3.2, 4.9, 1.7), (6.8, 9, .9)),
    'library': ((-2.5, 6.5, 1.7), (-7, 9, 1)), 'landing': ((-1.2, 1.9, 4.75), (.3, 9, 4.1)), 'kid': ((-2.5, 5.4, 4.8), (-7.5, .5, 3.9)), 'bedroom': ((2.5, .8, 4.8), (6.8, 5, 3.8)),
    'bathroom': ((-2.5, 6.5, 4.8), (-6.8, 9, 3.6)), 'boxroom': ((2.5, 9.2, 4.8), (7, 6, 3.7)), 'cellar': ((-.6, 1.0, -1.2), (-7, 6, -2.1)), 'cellar2': ((-7.2, .8, -1.2), (-2, 9, -2.2)),
}


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'blender', 'out', 'house.blend'))
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.name[:2] in ('X_', 'R_'):
            o.hide_render = True
    lay = os.path.join(ROOT, 'data', 'props.json')
    if os.path.exists(lay):
        for p in json.load(open(lay))['props']:
            f = os.path.join(ROOT, 'assets', 'props', p['name'] + '.glb')
            if not os.path.exists(f):
                continue
            old = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=f)
            e = bpy.data.objects.new('p', None)
            sc.collection.objects.link(e)
            for o in set(bpy.data.objects) - old - {e}:
                if o.parent is None:
                    o.parent = e
            x, y, z = p['pos']
            e.location, e.rotation_euler = (x, -z, y), (0, 0, math.radians(p.get('rot', 0)))
    for o in list(sc.objects):
        if o.name.startswith('L_'):
            k = o.name.split('_')[1]
            l = bpy.data.lights.new(o.name, 'POINT')
            l.energy = {'ceil': 110, 'fire': 60, 'bulb': 70, 'porch': 60, 'gate': 30, 'street': 160, 'star': 60, 'tree': 60}.get(k, 50)
            l.color = (1, .72, .42)
            l.shadow_soft_size = .15
            b = bpy.data.objects.new(o.name + '_l', l)
            b.location = o.matrix_world.translation
            sc.collection.objects.link(b)
    s = bpy.data.lights.new('moon', 'SUN')
    s.energy, s.color = .35, (.55, .7, 1)
    b = bpy.data.objects.new('moon', s)
    b.rotation_euler = (math.radians(48), 0, math.radians(35))
    sc.collection.objects.link(b)
    w = bpy.data.worlds.new('night')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .025, .07, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 24
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = 1.0
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    c = bpy.data.cameras.new('c')
    c.lens = 20
    c.clip_start = .05
    cam = bpy.data.objects.new('c', c)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for n in (','.join(ARGS[1:]).split(',') if ARGS[1:] else VIEWS):
        e, t = VIEWS[n]
        cam.location = e
        cam.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(ROOT, 'blender', 'out', n + '.png')
        bpy.ops.render.render(write_still=True)
        print('RENDER', n)


main()
