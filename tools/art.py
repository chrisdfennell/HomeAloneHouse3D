"""Brings the finished art into textures/: wallpapers and wraps become square repeats, pictures lose their margins and get relief from their own brush strokes.
  python tools/art.py <folder with the ready art>"""
import os, shutil, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')
REPEAT = {'wrap0': ('wrap_1', 1, 1), 'wrap1': ('wrap_2', 1, 1), 'wrap2': ('wrap_3', 5, 3), 'wrap3': ('wrap_4', 3, 2), 'wrap4': ('wrap_5', 4, 3)}
# picture: (source, margins to cut: left, top, right, bottom, in thousandths)
FLAT = {'pic1': ('picture_1', 26, 30, 26, 34), 'pic2': ('picture_2', 6, 8, 6, 8), 'pic3': ('picture_3', 6, 8, 6, 8), 'pic4': ('picture_4', 6, 8, 6, 8), 'pic5': ('picture_5', 6, 8, 6, 8), 'pic6': ('picture_6', 40, 52, 44, 52),
        'draw1': ('drawing_1', 12, 20, 12, 24), 'draw2': ('drawing_2', 6, 8, 6, 24), 'draw3': ('drawing_3', 34, 50, 34, 50), 'draw4': ('drawing_4', 6, 8, 6, 8), 'rug1': ('rug_1', 8, 10, 8, 10), 'rug2': ('rug_2', 8, 12, 8, 12)}


def normal(h, k):
    dx = ImageChops.subtract(ImageChops.offset(h, 1, 0), ImageChops.offset(h, -1, 0), 1 / k, 128)
    dy = ImageChops.subtract(ImageChops.offset(h, 0, -1), ImageChops.offset(h, 0, 1), 1 / k, 128)
    return Image.merge('RGB', (dx, dy, Image.new('L', h.size, 245)))


for slot, (src, nx, ny) in REPEAT.items():
    t = Image.open(f'{SRC}/{src}.png').convert('RGB')
    im = Image.new('RGB', (t.width * nx, t.height * ny))
    for i in range(nx):
        for j in range(ny):
            im.paste(t, (i * t.width, j * t.height))
    n = 2048 if slot.startswith('wall') else 1024
    im = im.resize((n, n), Image.LANCZOS)
    if slot.startswith('wall'):                 # butt joints between the strips, and paper that has yellowed unevenly
        d = ImageDraw.Draw(im, 'RGBA')
        for i in range(2 if nx > 1 else 1):
            d.line([(i * n // 2 + 1, 0), (i * n // 2 + 1, n)], fill=(60, 50, 30, 70), width=2)
            d.line([(i * n // 2 + 3, 0), (i * n // 2 + 3, n)], fill=(255, 250, 235, 60), width=2)
    im.save(f'{OUT}/{slot}_c.jpg', quality=94, subsampling=0)
for slot in ('hall', 'living', 'kitchen', 'parents', 'boys', 'brother', 'girls_stripe', 'girls_flower', 'bath'):     # kept at full size: 4000 pixels = 1 m
    im = Image.open(f'{SRC}/paper_{slot}.png').convert('RGB')
    im = im.resize((im.width // 4 * 4, im.height // 4 * 4), Image.LANCZOS) if im.width % 4 or im.height % 4 else im
    im.save(f'{OUT}/wp_{slot}_c.jpg', quality=95, subsampling=0)
for slot, (src, l, t, r, b) in FLAT.items():
    im = Image.open(f'{SRC}/{src}.png').convert('RGB')
    w, h = im.size
    im = im.crop((w * l // 1000, h * t // 1000, w - w * r // 1000, h - h * b // 1000))
    s = 2 if slot[:3] in ('pic', 'rug') else 1
    im = im.resize((im.width * s // 4 * 4, im.height * s // 4 * 4), Image.LANCZOS)
    im.save(f'{OUT}/{slot}_c.jpg', quality=94, subsampling=0)
    g = im.convert('L')
    if slot.startswith('pic'):                  # strokes stand up from the canvas
        g = ImageChops.subtract(g, g.filter(ImageFilter.GaussianBlur(14)), 1, 128)
        weave = Image.effect_noise(g.size, 26)
        normal(Image.blend(g, weave, .25).filter(ImageFilter.GaussianBlur(.8)), 1.1).save(f'{OUT}/{slot}_n.jpg', quality=92, subsampling=0)
    if slot.startswith('rug'):                  # knots
        pile = ImageChops.add(Image.effect_noise((g.width // 3, g.height // 2), 90).resize(g.size, Image.BICUBIC), g, 2)
        normal(pile, .9).save(f'{OUT}/{slot}_n.jpg', quality=92, subsampling=0)

Image.open(f'{SRC}/fabric_den.png').convert('RGB').save(f'{OUT}/fabric_den_c.jpg', quality=94, subsampling=0)      # the den's curtains, 4000 pixels = 1 m

# a carpet that takes any color: the towel's weave without its own color
im = Image.open(os.path.join(OUT, 'towel_c.jpg')).convert('L')
m = sum(i * n for i, n in enumerate(im.histogram())) / (im.width * im.height)
im.point(lambda v: min(255, int(v * 205 / m))).convert('RGB').save(os.path.join(OUT, 'plush_c.jpg'), quality=92)
for k in ('n', 'arm'):
    p = os.path.join(OUT, f'towel_{k}.jpg')
    if os.path.exists(p):
        shutil.copy2(p, os.path.join(OUT, f'plush_{k}.jpg'))
