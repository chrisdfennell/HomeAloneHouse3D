"""Draws the toy border of the boys' room: textures/toyborder_c.jpg, 1.2 m wide and .16 m high.   python tools/border.py"""
import math, os
from PIL import Image, ImageDraw, ImageFilter
W, H, K = 3072, 410, 2
im = Image.new('RGB', (W * K, H * K), '#f3e8cf')
d = ImageDraw.Draw(im)
RED, GREEN, GOLD, BLUE, BROWN, INK = '#a8322a', '#2f6b45', '#d2a040', '#4c6f8f', '#8a5a34', '#3b2c22'
s = lambda *v: [x * K for x in v]
def disc(x, y, r, c, o=INK): d.ellipse(s(x - r, y - r, x + r, y + r), fill=c, outline=o, width=5 * K)
def rect(x0, y0, x1, y1, c, r=8): d.rounded_rectangle(s(x0, y0, x1, y1), r * K, fill=c, outline=INK, width=5 * K)
def poly(p, c): d.polygon([(x * K, y * K) for x, y in p], fill=c); d.line([(x * K, y * K) for x, y in p + p[:1]], fill=INK, width=5 * K, joint='curve')
for y, h, c in ((0, 26, GREEN), (34, 7, RED), (H - 26, 26, GREEN), (H - 41, 7, RED)):
    d.rectangle(s(0, y, W, y + h), fill=c)
B = H - 62                                  # the ground the toys stand on
def engine(x):
    rect(x, B - 150, x + 90, B - 30, RED); rect(x + 18, B - 132, x + 72, B - 86, '#f3e8cf'); rect(x + 86, B - 105, x + 215, B - 30, GREEN)
    rect(x + 165, B - 165, x + 192, B - 103, INK); rect(x - 12, B - 166, x + 102, B - 146, GOLD)
    for i, r in ((30, 32), (110, 26), (180, 26)): disc(x + i, B - r, r, GOLD)
def car(x, c, load):
    rect(x, B - 92, x + 150, B - 30, c)
    for i, l in enumerate(load): disc(x + 36 + i * 40, B - 108, 24, l)
    rect(x, B - 92, x + 150, B - 30, c); d.line(s(x - 24, B - 45, x, B - 45), fill=INK, width=8 * K)
    for i in (36, 114): disc(x + i, B - 24, 24, GOLD)
def drum(x):
    rect(x, B - 130, x + 160, B, RED, 14)
    for i in range(4): d.line(s(x + i * 40, B - 110, x + i * 40 + 20, B - 20), fill=GOLD, width=6 * K); d.line(s(x + i * 40 + 20, B - 20, x + i * 40 + 40, B - 110), fill=GOLD, width=6 * K)
    rect(x - 8, B - 140, x + 168, B - 112, GOLD); rect(x - 8, B - 26, x + 168, B, GOLD)
def bear(x):
    for dx in (-38, 38): disc(x + dx, B - 222, 20, BROWN)
    for dx in (-50, 50): disc(x + dx, B - 26, 28, BROWN); disc(x + dx, B - 104, 24, BROWN)
    disc(x, B - 78, 62, BROWN); disc(x, B - 178, 54, BROWN); disc(x, B - 162, 22, '#cfa878')
    for dx in (-20, 20): disc(x + dx, B - 194, 5, INK)
    disc(x, B - 170, 7, INK); poly([(x - 34, B - 136), (x, B - 124), (x + 34, B - 136), (x + 34, B - 108), (x, B - 124), (x - 34, B - 108)], RED)
def boat(x):
    poly([(x, B - 60), (x + 210, B - 60), (x + 170, B), (x + 40, B)], BLUE); d.line(s(x + 105, B - 60, x + 105, B - 240), fill=INK, width=9 * K)
    poly([(x + 114, B - 232), (x + 114, B - 76), (x + 195, B - 76)], '#fbf5e6'); poly([(x + 96, B - 205), (x + 96, B - 76), (x + 28, B - 76)], RED)
def blocks(x):
    for dx, dy, c in ((0, 0, GREEN), (92, 0, GOLD), (44, 88, RED)):
        rect(x + dx, B - 88 - dy, x + dx + 88, B - dy, c); disc(x + dx + 44, B - 44 - dy, 20, '#f3e8cf')
def ball(x):
    disc(x, B - 66, 66, GOLD); d.pieslice(s(x - 63, B - 129, x + 63, B - 3), -30, 60, fill=RED); d.pieslice(s(x - 63, B - 129, x + 63, B - 3), 150, 240, fill=GREEN); disc(x, B - 66, 14, '#f3e8cf')
x = 60
engine(x); car(x + 245, BLUE, (RED, GOLD, GREEN)); car(x + 420, RED, (GREEN, RED, GOLD))
drum(780); bear(1110); blocks(1290); boat(1570); ball(1900)
car(2100, GREEN, (GOLD, BLUE, RED)); drum(2350); bear(2670); ball(2880)
im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))
paper = Image.effect_noise((W, H), 14).convert('RGB')
Image.blend(im, paper, .07).resize((W, H // 4 * 4)).save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures', 'toyborder_c.jpg'), quality=94, subsampling=0)
