"""Draws what hangs and lies around on paper: posters, children's drawings, the calendar, lists, mail. textures/note_*_c.jpg   python tools/papers.py"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')
r = random.Random(7)
hand = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoepr.ttf', s)
ink = lambda s: ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', s)


def save(im, n, worn=.06):
    im = im.convert('RGB')
    im = Image.blend(im, Image.effect_noise(im.size, 40).convert('RGB'), worn)
    im.resize((im.width // 4 * 4, im.height // 4 * 4)).save(f'{OUT}/note_{n}_c.jpg', quality=92, subsampling=0)


def grad(w, h, stops):
    im = Image.new('RGB', (1, h))
    for y in range(h):
        t = y / (h - 1) * (len(stops) - 1)
        i = min(len(stops) - 2, int(t))
        im.putpixel((0, y), tuple(int(a + (b - a) * (t - i)) for a, b in zip(stops[i], stops[i + 1])))
    return im.resize((w, h))


def planet(im, cx, cy, R, base, light=(-.6, -.5)):
    g = Image.new('L', (R * 2, R * 2))
    p = g.load()
    bands = [r.uniform(-1, 1) for _ in range(40)]
    col = Image.new('RGB', g.size)
    q = col.load()
    for y in range(2 * R):
        for x in range(2 * R):
            a, b = (x - R) / R, (y - R) / R
            d = a * a + b * b
            if d < 1:
                z = math.sqrt(1 - d)
                l = max(0, a * light[0] + b * light[1] + z * .62)
                k = bands[int((b + .06 * math.sin(a * 5 + b * 9) + 1) * 19) % 40] * 16
                q[x, y] = tuple(max(0, min(255, int((c + k) * (l ** .8) * 1.1))) for c in base)
                p[x, y] = min(255, int((1 - d) * 40 * R / 20))
    im.paste(col, (cx - R, cy - R), g)


# ---- posters
W, H = 768, 1088
im = grad(W, H, [(6, 8, 22), (14, 18, 48), (30, 22, 54)])
d = ImageDraw.Draw(im)
for _ in range(1500):
    x, y, b = r.randrange(W), r.randrange(H), int(255 * r.random() ** 3)
    d.point((x, y), (b, b, min(255, b + 20)))
planet(im, 470, 420, 260, (205, 150, 100)); planet(im, 170, 800, 90, (150, 160, 178)); planet(im, 640, 900, 46, (190, 90, 60))
d.arc((90, 330, 850, 520), 158, 382, (222, 196, 150), 9); d.arc((60, 316, 880, 534), 160, 380, (180, 150, 120), 5)
d.text((W / 2, 1010), 'THE OUTER PLANETS', (232, 226, 206), ink(50), 'mm')
save(im, 'space')

im = grad(W, H, [(34, 40, 84), (150, 74, 100), (236, 140, 84), (250, 206, 130)])
d = ImageDraw.Draw(im)
d.ellipse((290, 420, 480, 610), (255, 236, 184))
for k, c in enumerate(((112, 74, 110), (74, 52, 88), (44, 38, 66), (22, 24, 42))):
    y = 560 + k * 120
    pts, h = [(0, H)], y
    for x in range(0, W + 12, 12):
        h += r.gauss(0, 13) + (y - h) * .06
        pts.append((x, h))
    d.polygon(pts + [(W, H)], c)
for _ in range(46):
    x, y, s = r.randrange(W), r.randint(930, 1080), r.randint(60, 150)
    d.polygon([(x, y - s), (x - s * .2, y), (x + s * .2, y)], (10, 14, 22))
save(im, 'mountains')

im = Image.new('RGB', (W, H), (16, 20, 34))
d = ImageDraw.Draw(im)
for i in range(12):
    cx, cy, R = 144 + (i % 3) * 240, 210 + (i // 3) * 225, 84
    d.ellipse((cx - R, cy - R, cx + R, cy + R), (34, 38, 54))
    t = i / 12 * 2 * math.pi
    for y in range(-R, R):
        w = math.sqrt(R * R - y * y)
        a, b = (w * math.cos(t), w) if t < math.pi else (-w, -w * math.cos(t))
        if b > a:
            d.line((cx + a, cy + y, cx + b, cy + y), (222, 216, 196))
d.text((W / 2, 74), 'PHASES OF THE MOON', (222, 216, 196), ink(48), 'mm')
save(im, 'moon')

im = Image.new('RGB', (W, H), (226, 214, 186))
d = ImageDraw.Draw(im)
S = (92, 76, 54)
def bone(a, b, w): d.line((*a, *b), S, w); [d.ellipse((x - w * .8, y - w * .8, x + w * .8, y + w * .8), S) for x, y in (a, b)]
sp = [(90 + i * 24, 560 - 190 * math.sin(i / 25 * math.pi) ** 1.6 + (i > 18) * (18 - i) * 12) for i in range(26)]
for a, b in zip(sp, sp[1:]): bone(a, b, 9)
for i in range(9, 17):
    x, y = sp[i]; d.arc((x - 34, y - 8, x + 34, y + 190 - abs(i - 13) * 16), 270, 80, S, 8)
hx, hy = sp[-1]; d.polygon([(hx - 10, hy - 30), (hx + 74, hy - 26), (hx + 92, hy + 8), (hx + 20, hy + 20)], S); d.polygon([(hx + 6, hy + 28), (hx + 80, hy + 20), (hx + 74, hy + 38), (hx + 10, hy + 46)], S); d.ellipse((hx + 16, hy - 16, hx + 34, hy + 2), (226, 214, 186))
for x0 in (300, 350): bone((x0, 420), (x0 + 50, 560), 17); bone((x0 + 50, 560), (x0 - 10, 690), 13); bone((x0 - 10, 690), (x0 + 60, 716), 9)
bone((500, 440), (540, 510), 9); bone((540, 510), (580, 490), 7)
d.text((W / 2, 180), 'AGE OF DINOSAURS', S, ink(56), 'mm'); d.line((110, 230, 660, 230), S, 4)
for i in range(6): d.line((130, 830 + i * 34, 130 + r.randint(330, 510), 830 + i * 34), (150, 134, 108), 5)
save(im, 'dinosaur')

im = grad(W, H, [(246, 190, 196), (250, 224, 200), (252, 244, 214)])
d = ImageDraw.Draw(im)
for i, c in enumerate(((198, 70, 78), (232, 140, 80), (238, 202, 104), (106, 160, 120), (92, 128, 176))):
    d.arc((90 + i * 34, 330 + i * 34, 678 - i * 34, 918 - i * 34), 180, 360, c, 35)
for x, y in ((110, 660), (590, 660)):
    for k in range(9): a = r.uniform(0, 6.28); R = r.randint(34, 58); d.ellipse((x + 50 * math.cos(a) - R + 30, y + 24 * math.sin(a) - R, x + 50 * math.cos(a) + R + 30, y + 24 * math.sin(a) + R), (255, 253, 248))
save(im, 'rainbow')

im = Image.new('RGB', (W, H), (28, 24, 40))
d = ImageDraw.Draw(im)
for i in range(20):
    y = 640 + (i / 19) ** 2.2 * 450; d.line((0, y, W, y), (214, 78, 130), 3)
for i in range(-14, 15): d.line((W / 2 + i * 26, 640, W / 2 + i * 150, H), (214, 78, 130), 3)
sun = grad(400, 400, [(252, 214, 110), (240, 110, 110), (190, 60, 140)]); m = Image.new('L', (400, 400)); md = ImageDraw.Draw(m); md.ellipse((0, 0, 399, 399), 255)
for i in range(7): md.rectangle((0, 210 + i * 28, 400, 214 + i * 30), 0)
im.paste(sun, (184, 250), m); d.rectangle((0, 636, W, 642), (250, 150, 180))
d.text((W / 2, 130), 'NIGHT DRIVE', (246, 214, 224), ink(76), 'mm')
save(im, 'night')


# ---- crayon
def crayon(d, pts, c, w=7):
    for _ in range(3):
        d.line([(x + r.gauss(0, 1.6), y + r.gauss(0, 1.6)) for x, y in pts], tuple(min(255, max(0, v + r.randint(-14, 14))) for v in c), w, 'curve')
def scribble(d, x0, y0, x1, y1, c, w=6, step=7):
    p, y, s = [], y0, 0
    while y < y1: p.append((x0 + r.gauss(0, 5) if s else x1 + r.gauss(0, 5), y)); y += step + r.gauss(0, 1.5); s ^= 1
    d.line(p, c, w, 'curve')
RED, GRN, BLU, YEL, BRN, BLK, ORG = (196, 50, 44), (52, 130, 70), (60, 100, 176), (236, 190, 60), (120, 80, 48), (50, 46, 48), (230, 126, 50)
ring = lambda x, y, R, a=0, b=6.4, sq=1: [(x + R * math.cos(t / 12 * (b - a) + a), y + R * sq * math.sin(t / 12 * (b - a) + a)) for t in range(13)]
def sheet(w=700, h=540, c=(246, 242, 230)): im = Image.new('RGB', (w, h), c); return im, ImageDraw.Draw(im)
im, d = sheet()
scribble(d, 20, 440, 680, 520, GRN); scribble(d, 230, 250, 470, 430, RED, 7, 8); crayon(d, [(210, 250), (350, 130), (490, 250), (210, 250)], BRN); crayon(d, [(230, 250), (230, 440), (470, 440), (470, 250)], BLK)
crayon(d, [(325, 440), (325, 350), (375, 350), (375, 440)], BLU); crayon(d, ring(600, 90, 44), YEL, 12); scribble(d, 572, 62, 628, 118, YEL)
for x in (260, 420): crayon(d, [(x, 290), (x + 36, 290), (x + 36, 326), (x, 326), (x, 290)], YEL)
crayon(d, [(110, 440), (110, 300)], BRN, 14); scribble(d, 60, 190, 165, 310, GRN)
save(im, 'child_house')
im, d = sheet()
for x, s, c in ((110, 1.2, BLU), (220, 1.1, RED), (320, .8, GRN), (405, .75, ORG), (485, .6, YEL), (565, .5, BLU)):
    y = 440 - 260 * s; crayon(d, ring(x, y, 30 * s), BLK, 5); crayon(d, [(x, y + 30 * s), (x, y + 130 * s)], c, 10); crayon(d, [(x - 44 * s, y + 90 * s), (x, y + 56 * s), (x + 44 * s, y + 90 * s)], c, 8); crayon(d, [(x - 32 * s, 440), (x, y + 130 * s), (x + 32 * s, 440)], BLK, 6)
    crayon(d, ring(x, y + 4, 14 * s, .4, 2.7), RED, 4)
scribble(d, 20, 455, 680, 500, GRN); save(im, 'child_family')
im, d = sheet(540, 700)
crayon(d, [(270, 0), (270, 250)], BLK, 4); scribble(d, 215, 250, 325, 360, BLK, 9, 6)
for s in (-1, 1):
    for i in range(4): crayon(d, [(270 + s * 50, 280 + i * 18), (270 + s * 130, 230 + i * 52), (270 + s * 190, 310 + i * 66)], BLK, 7)
for s in (-1, 1): crayon(d, ring(270 + s * 22, 285, 11), RED, 5)
d.text((270, 620), 'MY SPIDER', RED, hand(64), 'mm'); save(im, 'child_spider')
im, d = sheet(540, 700, (206, 222, 236))
for y, R in ((520, 120), (330, 86), (195, 58)): crayon(d, ring(270, y, R), (250, 250, 250), 16); scribble(d, 270 - R * .7, y - R * .7, 270 + R * .7, y + R * .7, (250, 250, 250), 10, 9)
crayon(d, [(205, 146), (335, 146)], BLK, 14); scribble(d, 230, 80, 310, 146, BLK, 9); crayon(d, [(272, 200), (330, 212)], ORG, 12)
for s in (-1, 1): crayon(d, ring(270 + s * 20, 182, 4), BLK, 7); crayon(d, [(270 + s * 80, 320), (270 + s * 180, 250)], BRN, 8)
for _ in range(60): x, y = r.randrange(540), r.randrange(700); d.ellipse((x, y, x + 7, y + 7), (252, 252, 252))
save(im, 'child_snowman')


# ---- paper with writing
def lines(d, x, y, w, n, step, c, thick=3):
    for i in range(n):
        q = x
        while q < x + w * r.uniform(.6, 1):
            l = r.randint(14, 52); d.line([(q + k, y + i * step + r.gauss(0, 2.2)) for k in range(0, l, 5)], c, thick); q += l + 10
im, d = sheet(700, 900, (250, 248, 240))
d.rectangle((0, 0, 700, 150), (160, 40, 40)); d.text((350, 76), 'DECEMBER', (250, 244, 230), ink(76), 'mm')
for i in range(8): d.line((14 + i * 96, 220, 14 + i * 96, 880), (120, 116, 108), 2)
for i in range(6): d.line((14, 220 + i * 132, 686, 220 + i * 132), (120, 116, 108), 2)
for i, c in enumerate('SMTWTFS'): d.text((62 + i * 96, 186), c, (70, 66, 60), ink(34), 'mm')
for n in range(1, 32):
    k = n + 5; x, y = 14 + k % 7 * 96, 220 + k // 7 * 132 if k < 35 else 220 + 4 * 132; d.text((x + 10, y + (6 if k < 35 else 70)), str(n), (60, 56, 52), ink(28))
    if n < 21: d.line((x + 14, y + 40, x + 82, y + 118), (190, 50, 44), 4)
    if n in (21, 25): d.ellipse((x + 2, y + 2, x + 92, y + 126), None, (190, 50, 44), 6)
d.text((542, 712), 'TRIP!', (190, 50, 44), hand(34), 'mm'); save(im, 'calendar')
im, d = sheet(440, 700, (252, 240, 168)); d.text((220, 60), 'PACK', (40, 50, 110), hand(62), 'mm')
for i, t in enumerate(('passports!', 'tickets', 'camera + film', 'sweaters', 'swimsuits', 'toothbrushes', 'gifts', 'stop the mail', 'lights: timer', 'count the kids')):
    d.text((60, 110 + i * 56), t, (40, 50, 110), hand(34)); d.rectangle((26, 126 + i * 56, 46, 146 + i * 56), None, (40, 50, 110), 3)
    if i in (1, 2, 3, 5, 6): d.line((24, 138 + i * 56, 34, 148 + i * 56, 54, 118 + i * 56), (180, 40, 40), 5)
save(im, 'packing')
im, d = sheet(700, 900, (250, 248, 242)); d.text((60, 60), 'Holiday Concert', (50, 70, 50), ink(54)); lines(d, 60, 170, 580, 15, 40, (90, 90, 96), 4); d.rectangle((440, 760, 640, 850), None, (150, 50, 50), 6); save(im, 'letter')
im, d = sheet(700, 900, (250, 249, 244))
for i in range(26): d.line((0, 90 + i * 31, 700, 90 + i * 31), (170, 190, 220), 2)
d.line((90, 0, 90, 900), (220, 130, 130), 3)
for i in range(11): a, b = r.randint(12, 99), r.randint(12, 99); d.text((110, 92 + i * 62), f'{a} x {b} = {a * b + (i == 4) * 10}', (60, 60, 80), hand(36)); d.text((560, 92 + i * 62), 'x' if i == 4 else '✓' if False else 'ok', (196, 50, 44), hand(32))
save(im, 'homework')
im, d = sheet(720, 360, (236, 230, 214)); d.rectangle((604, 26, 694, 126), (150, 66, 60)); d.rectangle((614, 36, 684, 116), (222, 190, 150)); lines(d, 280, 170, 260, 3, 44, (60, 60, 100), 5); lines(d, 30, 40, 150, 3, 24, (90, 90, 100), 3)
for i in range(5): d.line([(400 + k, 40 + i * 14 + 5 * math.sin(k / 12)) for k in range(0, 180, 4)], (110, 104, 100), 3)
save(im, 'envelope')
im, d = sheet(720, 330, (238, 236, 222)); d.rectangle((0, 0, 720, 70), (52, 104, 84)); d.text((30, 34), 'BOARDING PASS', (240, 238, 226), ink(38), 'lm'); d.text((40, 130), 'GATE  14     SEAT  9 A', (50, 50, 54), ink(40)); lines(d, 40, 220, 300, 2, 36, (90, 90, 96), 4)
for i in range(60): d.rectangle((420 + i * 4, 210, 420 + i * 4 + r.choice((1, 2, 3)), 300), (40, 40, 44))
d.line((560, 74, 560, 330), (150, 150, 146), 3); save(im, 'ticket')
