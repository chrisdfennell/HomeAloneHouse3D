"""Copies the Poly Haven (CC0) textures the house uses into textures/, one set per material slot.
  python tools/textures.py <folder of the Poly Haven set>
Slot = the material's name in blender/materials.py. c = color, n = normal (OpenGL), arm = AO, roughness, metallic.
A target color re-dyes a neutral cloth or paint: the weave stays, the color is ours."""
import os, sys
from PIL import Image, ImageStat

SRC = os.path.join(sys.argv[1], 'textures')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'textures')
# slot: (source, size, target color or None, quarter turns)
SLOTS = {
    'brick': ('red_brick_03', 2048, None, 0), 'hearthbrick': ('brick_wall_001', 2048, None, 0), 'stone': ('rock_tile_floor', 2048, None, 0), 'limestone': ('white_plaster_02', 1024, 'b9ae9b', 0),
    'cellar': ('damaged_plaster', 2048, None, 0), 'shingle': ('roof_slates_03', 2048, None, 0), 'snow': ('snow_02', 2048, None, 0), 'concrete': ('concrete_floor_worn_001', 2048, None, 0),
    'floor': ('wood_floor', 4096, None, 0), 'parquet': ('herringbone_parquet', 2048, None, 0), 'floor2': ('laminate_floor_02', 2048, 'a27c56', 0), 'tiles': ('floor_tiles_06', 2048, None, 0), 'plaster': ('painted_plaster_wall', 2048, 'e6e0d4', 0),
    'bathfloor': ('floor_tiles_08', 1024, 'b9bcb4', 0), 'trimdark': ('dark_wood', 1024, None, 0), 'wood': ('oak_veneer_01', 2048, '80573a', 1), 'darkwood': ('wood_table_001', 2048, '5c3d2a', 1), 'pale': ('plywood', 2048, None, 0),
    'oldwood': ('dark_wooden_planks', 2048, '7d6650', 0), 'butcher': ('kitchen_wood', 1024, 'a87e55', 1), 'fence': ('wood_peeling_paint_weathered', 1024, 'cfccc4', 0),
    'fab_green': ('ribbed_corduroy', 1024, '2f5638', 0), 'fab_gold': ('scuba_suede', 1024, 'b8892f', 0), 'fab_wine': ('velour_velvet', 1024, '7a1d22', 0), 'fab_cream': ('rough_linen', 1024, 'd9ccb2', 0), 'fab_navy': ('denim_fabric', 1024, None, 0),
    'fab_red': ('wool_boucle', 1024, None, 0), 'fab_sage': ('cotton_jersey', 1024, '8a9a7c', 0), 'fab_brown': ('hessian_230', 1024, None, 0), 'knit': ('knitted_fleece', 1024, 'c9bda6', 0), 'leather': ('brown_leather', 1024, '6a4228', 0),
    'towel': ('terry_cloth', 1024, '2f5a3c', 0), 'bark': ('pine_bark', 1024, None, 0), 'cardboard': ('fine_grained_wood', 1024, 'a88457', 0), 'iron': ('rusty_metal_04', 1024, '3a3633', 0), 'coal': ('dark_brick_wall', 1024, '2a2522', 0),
    # only relief and wear; the color comes from the material
    'paint': ('beige_wall_002', 1024, 'ffffff', 0), 'metal': ('concrete_floor_worn_001', 1024, 'ffffff', 0), 'paper': ('beige_wall_001', 1024, 'ffffff', 0), 'weave': ('hessian_230', 1024, 'ffffff', 0),
}


CALM = {'darkwood': .5, 'wood': .8}      # how much of the grain's contrast stays


def dye(im, target, calm=1.):
    """Same light and dark, other color: brightness relative to its mean, times the target."""
    t = [int(target[i:i + 2], 16) for i in (0, 2, 4)]
    g = im.convert('L')
    m = max(ImageStat.Stat(g).mean[0], 1)
    return Image.merge('RGB', [g.point([min(255, int((1 + (x / m - 1) * calm) * c)) for x in range(256)]) for c in t])


def main():
    os.makedirs(OUT, exist_ok=True)
    for slot, (src, size, color, turn) in SLOTS.items():
        if sys.argv[2:] and slot not in sys.argv[2:]:
            continue
        d = os.path.join(SRC, src)
        for kind, tail in (('diffuse', 'c'), ('nor_gl', 'n'), ('arm', 'arm')):
            f = next((x for x in os.listdir(d) if f'_{kind}_' in x), None)
            if not f:
                print('missing', src, kind)
                continue
            im = Image.open(os.path.join(d, f)).convert('RGB').resize((size, size), Image.LANCZOS)
            if turn:
                im = im.rotate(90 * turn)
                if kind == 'nor_gl':        # turning the picture turns the slopes too
                    r, g, b = im.split()
                    im = Image.merge('RGB', (g.point([255 - x for x in range(256)]), r, b))
            if kind == 'diffuse' and color:
                im = dye(im, color, CALM.get(slot, 1.))
            im.save(os.path.join(OUT, f'{slot}_{tail}.jpg'), quality=93, subsampling=0)
        print(slot, src)


main()
