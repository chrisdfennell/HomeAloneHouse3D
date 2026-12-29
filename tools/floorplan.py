"""Draws shots/floorplan.png from blender/plan.py: four floors and the yard, sizes in feet."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'blender'))
from plan import *

W, H = 4200, 3420
PAPER, INK, BRICK, GLASS, STAIR, GREEN, GREY = '#f6f1e6', '#1f2a36', '#8f3d2e', '#7fb2cf', '#d8cdb8', '#6d8a5e', '#5a6470'
TINT = dict(den='#c5d3bd', living='#f0e3c4', vestibule='#ecd0cb', hall='#ecd0cb', dining='#d9a59c', sunroom='#eef0e4', breakfast='#f3e6cf', kitchen='#f3e6cf', uphall='#b9d0c8', brother='#ece2c6', brotherwing='#ece2c6', bath='#c2d0c0',
            boys='#f5f1ea', parents='#f0e3c4', parentsbath='#f5ecd2', girlsright='#f0dcdc', girlsleft='#f0dcdc', attic='#e5cda6', basement='#d6d1c8', basementback='#d6d1c8', backhall='#b9d0c8', powder='#c2d0c0', kitchenback='#f3e6cf')
im = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(im)
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/' + ('bahnschrift.ttf' if b else 'segoeui.ttf'), s)
ft = lambda m: m * 3.2808


class Plan:
    def __init__(s, x, y, k):
        s.x, s.y, s.k = x, y, k

    def p(s, x, y):
        return s.x + x * s.k, s.y - y * s.k

    def poly(s, pts, fill, line=None, w=1):
        d.polygon([s.p(*q) for q in pts], fill=fill, outline=line, width=w)

    def box(s, x0, x1, y0, y1, fill, line=None, w=3):
        a, b = s.p(x0, y1), s.p(x1, y0)
        d.rectangle([*a, *b], fill=fill, outline=line, width=w)

    def text(s, x, y, t, size=25, b=False, fill=INK, back=None):
        ls = t.split('\n')
        for i, l in enumerate(ls):
            px, py = s.p(x, y)
            f = F(size if i == 0 or not b else int(size * .8), b and i == 0)
            q = (px, py + (i - (len(ls) - 1) / 2) * size * 1.12)
            if back:
                w = d.textlength(l, font=f) / 2 + 5
                d.rectangle([q[0] - w, q[1] - size * .52, q[0] + w, q[1] + size * .6], fill=back)
            d.text(q, l, font=f, fill=fill, anchor='mm')

    def arrow(s, ax, ay, bx, by, col=BRICK, w=6):
        a, b = s.p(ax, ay), s.p(bx, by)
        d.line([a, b], fill=col, width=w)
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        d.polygon([b] + [(b[0] - 22 * math.cos(t + q), b[1] - 22 * math.sin(t + q)) for q in (-.45, .45)], fill=col)

    def steps(s, x0, x1, y0, y1, n, along='y'):
        s.box(x0, x1, y0, y1, STAIR, INK, 2)
        for i in range(1, n):
            t = i / n
            q = ((x0, y0 + (y1 - y0) * t), (x1, y0 + (y1 - y0) * t)) if along == 'y' else ((x0 + (x1 - x0) * t, y0), (x0 + (x1 - x0) * t, y1))
            d.line([s.p(*q[0]), s.p(*q[1])], fill=INK, width=2)

    def opening(s, o, x, y, vert, th):
        """Across the wall that runs through x, y."""
        h, t = o['w'] / 2, th / 2
        r = (x - t, x + t, o['at'] - h, o['at'] + h) if vert else (o['at'] - h, o['at'] + h, y - t, y + t)
        s.box(*r, GLASS if o['kind'] == 'win' else '#c08a3e' if o['kind'] == 'hatch' else PAPER)
        a, b = ((x, r[2]), (x, r[3])) if vert else ((r[0], y), (r[1], y))
        if o['kind'] == 'win':
            d.line([s.p(*a), s.p(*b)], fill='white', width=3)
        if o['kind'] == 'french':
            d.line([s.p(*a), s.p(*b)], fill=GLASS, width=7)

    def shell(s, out, ext, inner, title, sub, rooms):
        s.poly(out, BRICK)
        for r in rooms:
            s.box(*BOX[r], TINT[r])
        for (a, b, th, _, _, ops, *_) in inner:
            vert = a[0] == b[0]
            t = th / 2
            s.box(*((a[0] - t, a[0] + t, a[1], b[1]) if vert else (a[0], b[0], a[1] - t, a[1] + t)), INK)
            for o in ops:
                s.opening(o, a[0], a[1], vert, th)
        for i, (_, ops) in ext.items():
            a, b = out[i], out[(i + 1) % len(out)]
            vert = a[0] == b[0]
            n = (-(b[1] - a[1]), b[0] - a[0])
            l = math.hypot(*n)
            for o in ops:
                s.opening(o, a[0] + n[0] / l * TH / 2, a[1] + n[1] / l * TH / 2, vert, TH)
        x, y = s.p(min(q[0] for q in out), max(q[1] for q in out))
        d.text((x, y - 104), title, font=F(48, True), fill=INK)
        d.text((x, y - 48), sub, font=F(27), fill=GREY)

    def label(s, r, extra='', size=29, at=None, dim=True):
        q = next(x for x in ROOMS if x[0] == r)
        x0, x1, y0, y1 = q[3]
        s.text(*(at or ((x0 + x1) / 2, (y0 + y1) / 2)), q[1] + (f'\n{ft(x1 - x0):.1f} x {ft(y1 - y0):.1f} ft' if dim else '') + ('\n' + extra if extra else ''), size, True)


d.text((90, 46), 'House plan', font=F(66, True), fill=INK)
d.text((90, 128), 'The street is at the bottom of every plan. Inside sizes in feet. This drawing and the 3D house read the same numbers.', font=F(31), fill=GREY)
K = 84

p = Plan(1010, 1660, K)                             # ---------------- first floor
p.shell(OUT0, EXT0, IN0, 'First floor', 'Ceiling 9 ft', ['den', 'living', 'vestibule', 'hall', 'dining', 'sunroom', 'breakfast', 'kitchen', 'kitchenback', 'powder'])
p.box(6.2, 6.6, 7.99, 11.6, TINT['kitchen']), p.box(5.33, 6.5, 11.4, 11.7, TINT['kitchen'])
p.box(-HALL, HALL, 8.60, 8.80, INK), p.box(-.34, .52, 8.60, 8.80, PAPER)
p.box(6.555, 7.10, 7.28, 7.858, '#c08a3e')
p.steps(S1['x0'], S1['x1'], S1['y0'], LAND['y0'], 12)
p.box(-HALL, HALL, LAND['y0'], LAND['y1'], STAIR, INK, 2)
p.steps(S2['x0'], S2['x1'], S2['y0'] - .81, S2['y0'], 3)
p.arrow(-1.13, 4.0, -1.13, 7.8), p.arrow(-.9, 8.0, .9, 8.0), p.arrow(1.13, 7.7, 1.13, 6.7)
p.steps(S3['x0'], S3['x1'], S3['foot'], S3['top'], 13), p.arrow(2.36, 7.6, 2.36, 10.5), p.box(1.857, 2.857, 10.72, 11.54, STAIR, INK, 2)
p.box(2.857, 2.937, 7.7, 11.54, INK), p.box(2.857, 2.937, 10.78, 11.48, PAPER)
p.text(3.75, 11.1, 'basement\ndoor', 19), p.text(3.35, 9.6, 'back\nstairs', 20), p.text(7.65, 7.55, 'chute', 21)
p.label('den', 'TV in the shelves', at=(-8.38, 4.9)), p.label('living', at=(-4.14, 5.4)), p.label('hall', at=(.62, 4.5), size=27), p.text(0, .78, 'Vestibule  11.4 x 3.7', 23, True)
p.label('dining', at=(4.14, 1.2)), p.label('sunroom', at=(8.38, 4.9)), p.text(4.95, 8.5, 'Breakfast room', 27, True), p.text(8.0, 9.4, 'Kitchen', 32, True), p.text(5.35, 9.85, 'together 27 x 17.8 ft\nand 15.8 x 12.5 ft', 23), p.text(0, 9.33, 'Bathroom  11.4 x 3.5', 23, True)
p.poly([(-4.97, 8.80), (-3.45, 8.80), (-3.45, 9.41), (-4.97, 9.41)], BRICK), p.box(-4.67, -3.75, 8.62, 9.1, '#ffffff', INK), p.text(-4.21, 8.3, 'fireplace', 21)
p.box(-9.6, -7.2, 7.45, 7.858, '#7a5a40', INK), p.text(-8.38, 7.15, 'shelves, TV', 21)
p.box(-6.3, -4.8, .5, 1.6, '#3a3733', INK), p.text(-5.55, 1.05, 'piano', 22, fill='white')
p.box(3.0, 5.3, 3.2, 4.3, '#7a5a40', INK), p.text(4.15, 3.75, 'long table', 21, fill='white')
p.box(3.35, 5.0, 5.55, 5.99, '#7a5a40', INK), p.text(4.18, 5.3, 'china cabinet', 19)
p.box(7.75, 8.35, 10.4, 13.4, '#5d3428', INK), p.box(7.1, 7.75, 10.4, 11.0, '#5d3428', INK), p.text(8.05, 13.65, 'island', 22)
p.box(9.6, 10.207, 9.0, 15.3, '#5d3428', INK), p.box(5.32, 5.95, 11.6, 14.6, '#5d3428', INK)
for a, b in ((-8.9, -6.9), (-6.1, -2.3), (-1.3, 1.3), (2.3, 6.0), (6.9, 8.6)):
    d.line([p.p(a, AXIS), p.p(b, AXIS)], fill=BRICK, width=3)
p.text(-4.14, AXIS - .28, 'one line of sight through five rooms', 21, fill=BRICK)
p.text(0, -.32, 'front door', 24), p.text(6.73, 15.85, 'kitchen door', 22)

p = Plan(3030, 1660, K)                             # ---------------- second floor
p.shell(OUT1, EXT1, IN1, 'Second floor', 'Ceiling 9 ft', ['uphall', 'backhall', 'brother', 'brotherwing', 'bath', 'boys', 'parents', 'parentsbath', 'girlsright', 'girlsleft'])
p.box(-10.207, -6.549, 4.65, 7.858, '#c9c4ba'), p.text(-8.4, 6.2, 'closed roof space', 21)
p.box(-HALL, HALL, 4.10, 8.60, TINT['hall']), p.box(-.9, .9, 8.60, 8.80, GLASS)
p.box(-HALL, WELL[1], 4.12, 7.38, '#faf7f0'), p.box(-HALL, HALL, 7.38, 8.60, STAIR, INK, 2)
p.steps(S1['x0'], S1['x1'], 4.38, 7.38, 10), p.steps(.52, HALL, 6.57, 7.38, 3)
p.arrow(-1.13, 4.6, -1.13, 7.8), p.arrow(-.9, 8.0, .9, 8.0), p.arrow(1.13, 7.7, 1.13, 6.1)
p.text(-.03, 5.6, 'open to\nthe hall', 19), p.text(1.1, 5.0, 'gallery', 20), p.text(0, 9.05, 'arched window', 20)
p.box(-2.80, -1.857, 4.10, 5.15, TINT['uphall'])
p.steps(S3['x0'], S3['x1'], S3['hole'], S3['top'], 10), p.arrow(2.36, 8.4, 2.36, 10.5)
p.text(2.85, 6.6, 'Back hall', 23, True)
p.box(6.555, 7.10, 7.28, 7.858, '#c08a3e'), p.text(7.7, 7.6, 'chute', 21)
p.box(-6.429, -2.89, 4.20, 5.15, TINT['attic']), p.steps(S5['foot'], S5['top'], S5['y0'] - .05, S5['y1'], 13, 'x'), p.arrow(-5.6, 4.67, -3.3, 4.67)
p.text(-4.5, 5.5, 'steep stairs to the attic', 20)
p.text(0, 3.52, 'Upstairs hall, green, 42 x 3.8 ft', 25, True)
p.label('brother', size=25, at=(-4.14, 1.6)), p.text(-8.38, 2.9, 'his corner,\nwindows on two sides', 21), p.label('bath', size=25), p.label('boys', size=25), p.label('parents'), p.label('parentsbath', size=24, at=(8.6, 6.5)), p.label('girlsright', size=25, at=(5.16, 6.6)), p.label('girlsleft', size=26, at=(-4.14, 7.0))

q = Plan(-10, 3340, K)                              # ---------------- basement
q.poly(OUTB, '#77706a'), q.box(*BOX['basement'], TINT['basement']), q.box(*BOX['basementback'], TINT['basement']), q.box(5.33, 10.2, 11.3, 11.7, TINT['basement'])
x, y = q.p(1.657, 15.55)
d.text((x, y - 104), 'Basement', font=F(48, True), fill=INK), d.text((x, y - 48), 'Ceiling 7 ft 4 in,\nstone walls, dark beams', font=F(27), fill=GREY)
q.steps(1.857, 2.857, 7.65, 10.65, 12), q.arrow(2.36, 7.9, 2.36, 10.4), q.text(3.75, 9.3, 'up to the\nbreakfast\nroom', 20)
q.box(6.6, 7.1, 7.31, 7.8, '#c08a3e', INK, 3), q.text(7.0, 8.2, 'laundry basket under the chute', 20)
cx, cy = q.p(4.6, 5.0)
for a in range(10, 360, 45):
    d.line([(cx, cy), (cx + 185 * math.cos(math.radians(a)), cy + 185 * math.sin(math.radians(a)))], fill=INK, width=12)
d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=BRICK, outline=INK, width=5), q.text(4.6, 5.0, 'old\nfurnace', 25, fill='white')
q.box(9.45, 10.207, 6.0, 9.4, '#7a5a40', INK), q.text(8.5, 5.6, 'workbench and\nour computer', 23)
q.box(7.6, 10.0, 2.45, 3.1, '#ffffff', INK), q.text(8.8, 2.78, 'washers', 21)
q.box(8.2, 9.05, 15.35, 15.55, PAPER), q.steps(AREA['x0'], AREA['x1'], 15.55, AREA['y1'], 11), q.arrow(8.65, 15.8, 8.65, 17.8), q.text(7.2, 16.4, 'outside\nsteps', 22)

p = Plan(1530, 3300, K)                             # ---------------- attic
p.poly([(-6.629, 0), (6.629, 0), (6.629, 8.8), (-6.629, 8.8)], '#5b6068')
x, y = p.p(-6.629, 8.8)
d.text((x, y - 104), 'Attic', font=F(48, True), fill=INK), d.text((x, y - 48), 'Under the main roof; pine boards, steep ceiling', font=F(27), fill=GREY)
p.box(*ATTIC, TINT['attic'], INK, 6)
for x in DORMERS:
    p.box(x - .62, x + .62, .9, 1.70, TINT['attic'], INK, 4), p.box(x - .42, x + .42, .82, .98, GLASS)
p.box(ZIP['x'] - .7, ZIP['x'] + .7, 7.10, 7.95, TINT['attic'], INK, 4), p.box(ZIP['x'] - .5, ZIP['x'] + .5, 7.87, 8.03, GLASS)
p.arrow(ZIP['x'], 7.6, ZIP['x'] - .2, 9.6, GREEN, 9), p.text(ZIP['x'] + 2.6, 8.35, 'zip line leaves here', 25, fill='white')
p.steps(S5['hole'], S5['top'], S5['y0'], S5['y1'], 10, 'x'), p.arrow(-4.8, 4.7, -3.2, 4.7), p.text(-4.0, 5.42, 'stairs, wood railing', 21)
p.label('attic', at=(.6, 3.6)), p.box(2.3, 4.2, 6.05, 7.05, '#ffffff', INK), p.text(3.25, 6.55, 'sofa bed', 22), p.box(4.45, 5.05, 3.7, 4.9, BRICK, INK), p.text(4.0, 3.4, 'chimney, stove', 21)

k = 23.5                                            # ---------------- yard
p = Plan(2760, 2800, k)
XL, XR, YF, YB = -21, 15, -23, 37
clip = [*p.p(XL, YB), *p.p(XR, YF)]
d.text((clip[0], clip[1] - 62), 'Yard and street', font=F(48, True), fill=INK)
clip[3] = min(clip[3], H - 20)
d.rectangle(clip, fill='#e9eef1', outline=INK, width=5)
p.box(XL + .2, XR - .2, -23, -16.5, '#c3c7ca'), p.text(6, -18.0, 'street', 25)
p.box(DRIVE[0], DRIVE[1], -16.5, GARAGE[2], '#8d9196'), p.text(-14.45, 3.5, 'wet\ndriveway', 23, fill='white')
path = [(0, -1.8), (-.6, -4.0), (-3.0, -6.6), (-7.0, -8.6), (-11.3, -9.6)]
d.line([p.p(*q) for q in path], fill='#8d9196', width=34, joint='curve')
p.poly(OUT0, BRICK), p.text(-.2, 5.0, 'House\nred brick, white trim,\nblack shutters', 24, True, 'white')
p.steps(AREA['x0'], AREA['x1'], AREA['y0'], AREA['y1'], 5)
p.text(8.7, 19.2, 'basement\nsteps', 20), p.text(4.0, 16.6, 'kitchen door', 20)
g = GARAGE
p.box(g[0], g[1], g[2], g[3], BRICK, INK), p.box(g[0] + .3, g[1] - .3, g[2] + .3, g[3] - .3, '#b9b2a6')
p.box(-16.95, -15.05, 18.0, 22.9, '#a88a66', INK, 2), p.box(-13.7, -11.85, 18.0, 22.7, '#6d2b30', INK, 2)
p.box(-17.4, -14.65, g[2] - .02, g[2] + .3, PAPER), p.box(-14.05, -11.3, g[2] - .02, g[2] + .3, PAPER)
p.text(-14.35, 25.8, 'Garage 24 x 24 ft,\nwagon and sedan', 21)
for x, y, r in ((-5.6, -11.5, 2.6), (7.6, -6.5, 2.4), (12, 24, 1.9), (10.5, 33, 2.2), (-19, 30, 1.8)):
    a = p.p(x, y)
    d.ellipse([a[0] - r * k, a[1] - r * k, a[0] + r * k, a[1] + r * k], outline=GREEN, width=4)
p.text(-5.6, -11.5, 'big\ntrunk', 19)
for x, y, t in ((-10.2, -13.6, 'street lamp'), (-1.6, -19.4, '"See the lights" stands here')):
    a = p.p(x, y)
    d.ellipse([a[0] - 9, a[1] - 9, a[0] + 9, a[1] + 9], fill=BRICK), p.text(x + (.2 if y < -15 else 0), y - .95, t, 20)
tx, ty = ZIP['tree']
a = p.p(tx, ty)
d.ellipse([a[0] - 4.2 * k, a[1] - 4.2 * k, a[0] + 4.2 * k, a[1] + 4.2 * k], fill='#dbe3d5', outline=GREEN, width=5)
p.box(tx - 1.7, tx + 1.7, ty - 1.6, ty + 1.6, '#a9794c', INK), p.text(tx, ty, 'Tree\nhouse', 22, True, 'white')
p.arrow(ZIP['x'], 8.0, tx + .4, ty - 1.8, GREEN, 9)
p.text(3.2, 22.6, f'zip line, about {ft(math.hypot(ZIP["x"] - tx, ty - 9.7)):.0f} ft', 24, True), p.text(4.6, 27.2, 'rope ladder, then over the\nsnow to the kitchen door', 21)

x, y = 3345, 1880
for t, ls in (('How it fits', MOVED), ('Still a guess', OPEN + ['Ours on purpose: platformer on the den TV, computer in the basement'])):
    d.text((x, y), t, font=F(38, True), fill=INK)
    y += 56
    for l in ls:
        line, rows = '', []
        for w in l.split():
            if d.textlength(line + ' ' + w, font=F(26)) > 740:
                rows.append(line)
                line = ''
            line = (line + ' ' + w).strip()
        rows.append(line)
        d.ellipse([x + 3, y + 13, x + 13, y + 23], fill=BRICK)
        for r in rows:
            d.text((x + 28, y), r, font=F(26), fill=INK)
            y += 33
        y += 8
    y += 24
im.save(os.path.join(ROOT, 'shots', 'floorplan.png'))
