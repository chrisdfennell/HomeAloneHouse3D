"""The pack's sink cabinet has its two bowls only painted on: cuts them out and hangs in real ones -> assets/props/kit_own_sink.glb"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import materials, bmesh
ROOT = sys.argv[sys.argv.index('--') + 1]
D = os.path.join(ROOT, 'assets', 'props')
reset()
materials.make()
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'kit_cabinet_sink.glb'))
o = bpy.data.objects['Body']
bpy.context.view_layer.update()
M, bm = o.matrix_world, bmesh.new()
bm.from_mesh(o.data)
low = [f for f in bm.faces if (M.to_3x3() @ f.normal).z > .9 and .885 < (M @ f.calc_center_median()).z < .915 and abs((M @ f.calc_center_median()).x) < .36 and -.17 < (M @ f.calc_center_median()).y < .21]
print('PROPS sink faces cut', len(low), sorted({round((M @ v.co).x, 2) for f in low for v in f.verts})[:6], sorted({round((M @ v.co).y, 2) for f in low for v in f.verts})[:6])
bmesh.ops.delete(bm, geom=low, context='FACES')
bm.to_mesh(o.data)


def ring(cx, cy, a, b, z, e=.28, n=48):
    s = lambda v: math.copysign(abs(v) ** e, v)
    return [(cx + a * s(math.cos(t)), cy + b * s(math.sin(t)), z) for t in [2 * math.pi * i / n for i in range(n)]]


with Obj('Bed'):                    # under the tiles, open where the bowls hang
    flat([(-.449, -.26), (.449, -.26), (.449, .309), (-.449, .309)], .896, .901, 'porcelain', holes=[[(x, y) for x, y, _ in ring(s * .178, .022, .156, .180, 0)] for s in (-1, 1)])
with Obj('Bowls', sharp=60):
    for sx in (-1, 1):
        cx, cy, z = sx * .178, .022, .936
        steps = [(.004, .004, -.172), (.10, .10, -.170), (.132, .150, -.160), (.146, .168, -.13), (.150, .173, -.03), (.153, .176, -.006), (.160, .183, .0), (.172, .195, -.002), (.173, .196, -.008), (.164, .186, -.012), (.158, .18, -.10), (.10, .10, -.19), (.004, .004, -.19)]
        loft([ring(cx, cy, a, b, z + dz) for a, b, dz in steps], 'porcelain')
        lathe((cx, cy, z - .171), [(0, .002), (.030, .002), (.036, .004), (.037, 0)], 'steel', 24)
export(os.path.join(D, 'kit_own_sink.glb'))
