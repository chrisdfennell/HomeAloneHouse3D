"""Paints the books of the house: 32 bindings with invented titles, on one 4096 sheet (8 x 4 cells of 512 x 1024).
In each cell the left quarter is the spine, the rest is the cover. Writes textures/books_{c,n,arm}.jpg.  python tools/books.py"""
import os, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

R = random.Random(31)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')
W, H, S = 512, 1024, 128
FONTS = ['georgia.ttf', 'georgiab.ttf', 'times.ttf', 'timesbd.ttf', 'pala.ttf', 'palab.ttf', 'constan.ttf', 'cambriab.ttf', 'GARA.TTF', 'arialbd.ttf', 'bahnschrift.ttf', 'framd.ttf']
FONTS = [os.path.join('C:/Windows/Fonts', f) for f in FONTS if os.path.exists(os.path.join('C:/Windows/Fonts', f))]
TITLES = [('The Weather Cupboard', 'I. Maddern'), ('A Field Guide to Fog', 'P. Orrin Lake'), ('Nine Letters from Harrow Point', 'E. Sallow'), ('Small Engines', 'R. T. Boddy'), ('The Orchard Accounts', 'M. Tennick'), ('Birds of the Inner Marsh', 'C. Adeyo'),
          ('How to Mend Almost Anything', 'J. & L. Pruitt'), ('Lanterns', 'Oda Vestrheim'), ('The Clockmaker\'s Winter', 'H. Bellwether'), ('Bread and Patience', 'Nell Arkwood'), ('North by Tuesday', 'G. Farraday Lunt'), ('The Third Tide', 'Ines Calloway'),
          ('Knots, Splices and Rigging', 'Capt. W. Dunmere'), ('Collected Poems', 'A. Thorn'), ('The House at Low Hill', 'S. Merriweather'), ('An Atlas of Rivers', 'Vol. II'), ('Moss', 'T. Eikeland'), ('The Night Ferry', 'D. Rennick'),
          ('Principles of Kite Flight', 'O. Sandoval'), ('Mushrooms, Safe and Otherwise', 'B. Quill'), ('A Winter of Letters', 'F. Holloway'), ('The Beekeeper\'s Year', 'R. Amsel'), ('Stars Without a Telescope', 'L. Corwin'), ('Old Houses', 'P. Garrity'),
          ('The Salt Road', 'Y. Benamar'), ('Garden Soils', 'Dept. of Dirt'), ('Quiet Machines', 'K. Isogai'), ('Songs for a Cold Kitchen', 'M. Loew'), ('The Paper Harbor', 'J. Whitlock'), ('Encyclopedia', 'A to Bo'), ('Encyclopedia', 'Br to Da'), ('Encyclopedia', 'De to Fy')]
CLOTH = ['5a3a34', '3c4a44', '2f3b4c', '6d5a3c', '4a3f4c', '7a6a52', '38443a', '6a3f2e', '8b8069', '2b2d33', '5d6a6c', '74352f']
JACKET = ['d8cfbb', 'c7c2b4', '8fa0a0', 'b9a27c', 'e3ddd0', '9a5b45', '49606b', 'c9b48a']


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def noise(w, h, cell, sigma=60):
    n = Image.effect_noise((max(2, w // cell), max(2, h // cell)), sigma)
    return n.resize((w, h), Image.BICUBIC)


def shade(im, n, k):
    """Multiply by a grey noise image; k = strength."""
    n = n.point([int(255 * min(1, max(0, 1 + (x - 128) / 128 * k)) * .5 + 0) for x in range(256)])
    return ImageChops.multiply(im, Image.merge('RGB', [n] * 3)).point([min(255, x * 2) for x in range(256)] * 3)


def fit(d, text, font, width, height):
    size = height
    while size > 9:
        f = ImageFont.truetype(font, size)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= width:
            return f, b
        size -= 2
    return f, b


def book(i):
    kind = 'set' if i >= 29 else ('leather' if i % 7 == 3 else 'jacket' if i % 5 in (1, 4) else 'cloth')
    title, author = TITLES[i]
    font = FONTS[(i * 5) % len(FONTS)] if kind != 'set' else FONTS[1]
    base = rgb('452a22' if kind == 'set' else R.choice(JACKET) if kind == 'jacket' else R.choice(['4a2b1e', '3a2a24', '5b2e22']) if kind == 'leather' else CLOTH[i % len(CLOTH)])
    lum = sum(base) / 3
    ink = rgb('b89b5e') if kind in ('set', 'leather') or lum < 105 else rgb(R.choice(['2c2a28', '4b2320', '24333d']))
    im = Image.new('RGB', (W, H), base)
    bump = Image.new('L', (W, H), 128)
    rough = Image.new('L', (W, H), {'cloth': 215, 'leather': 135, 'set': 125, 'jacket': 105}[kind])
    d, b = ImageDraw.Draw(im), ImageDraw.Draw(bump)
    if kind == 'jacket' and i % 2:                    # a printed band
        y = R.randint(120, 520)
        band = rgb(R.choice(CLOTH))
        d.rectangle([0, y, W, y + R.randint(90, 260)], fill=band)
    # spine lettering
    if kind in ('leather', 'set'):
        for y in (110, 300, 700, 900):
            b.rounded_rectangle([0, y, S, y + 26], 8, fill=205)
            d.line([(4, y - 7), (S - 4, y - 7)], fill=ink, width=2)
            d.line([(4, y + 33), (S - 4, y + 33)], fill=ink, width=2)
        d.rectangle([8, 330, S - 8, 520], fill=tuple(int(c * .55) for c in base))
        words, y = title.split(), 345
        for w in words[:4]:
            f, bb = fit(d, w, font, S - 26, 30)
            d.text((S / 2, y), w, font=f, fill=ink, anchor='ma')
            y += 42
        f, bb = fit(d, author, font, S - 26, 24)
        d.text((S / 2, 740), author, font=f, fill=ink, anchor='ma')
    else:
        strip = Image.new('L', (H - 300, S), 0)
        sd = ImageDraw.Draw(strip)
        f, bb = fit(sd, title, font, H - 330, R.randint(38, 62))
        sd.text(((H - 300) / 2, S / 2), title, font=f, fill=255, anchor='mm')
        strip = strip.rotate(-90, expand=True)
        im.paste(ink, (0, 70), strip)
        f, bb = fit(d, author.split()[-1], font, S - 24, 26)
        d.text((S / 2, 880), author.split()[-1], font=f, fill=ink, anchor='mm')
        for y in (44, 48, 960) if kind == 'cloth' else ():
            d.line([(0, y), (S, y)], fill=ink, width=2)
        if R.random() < .6:                          # a little publisher's mark, ours
            x, y = S / 2, 930
            d.polygon([(x, y - 11), (x + 8, y), (x, y + 13), (x - 8, y)], outline=ink)
    # cover: a frame, or a title
    if kind != 'jacket':
        d.rectangle([S + 40, 50, W - 34, H - 50], outline=tuple(int(c * .75) for c in base), width=3)
        b.rectangle([S + 40, 50, W - 34, H - 50], outline=90, width=4)
    else:
        words, y = title.split(), 230
        for w in words:
            f, bb = fit(d, w, font, W - S - 90, 74)
            d.text((S + (W - S) / 2, y), w, font=f, fill=ink, anchor='ma')
            y += 84
        f, bb = fit(d, author, font, W - S - 120, 34)
        d.text((S + (W - S) / 2, 860), author, font=f, fill=ink, anchor='ma')
    b.rectangle([S - 3, 0, S + 14, H], fill=70)          # the hinge groove
    im = Image.composite(im, im.filter(ImageFilter.GaussianBlur(1.4)), noise(W, H, 3, 90))        # ink that has rubbed off a little
    # weave or grain
    fine = noise(W, H, 2, 70) if kind in ('cloth', 'leather', 'set') else noise(W, H, 40, 40)
    im = shade(im, fine, .16 if kind != 'jacket' else .05)
    im = shade(im, noise(W, H, 90, 45), .10)
    bump = ImageChops.add(bump, fine.filter(ImageFilter.GaussianBlur(.6)), 2, 0) if kind != 'jacket' else bump
    # wear: head, tail and hinge rubbed pale
    m = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(m)
    for box, k in (([0, 0, W, 10], 210), ([0, H - 12, W, H], 230), ([0, 0, 5, H], 150), ([S - 6, 0, S + 2, H], 170), ([W - 7, 0, W, H], 190)):
        md.rectangle(box, fill=k)
    m = m.filter(ImageFilter.GaussianBlur(5))
    m = ImageChops.multiply(m, noise(W, H, 4, 90)).point([min(200, max(0, (x - 74) * 3)) for x in range(256)])
    pale = tuple(int(c * .45 + 190 * .55) for c in base) if kind != 'jacket' else rgb('efe9dc')
    im.paste(pale, (0, 0), m)
    # faded spine and a thumbed, slightly dirty fore edge
    fade = Image.new('L', (W, H), 0)
    ImageDraw.Draw(fade).rectangle([0, 0, S, H], fill=R.randint(14, 46))
    im = Image.composite(Image.new('RGB', (W, H), rgb('b3a68c')), im, fade)
    rough = ImageChops.add(rough, noise(W, H, 24, 50), 1, -128)
    return im, bump, rough


def main():
    c = Image.new('RGB', (W * 8, H * 4))
    bump = Image.new('L', c.size, 128)
    rough = Image.new('L', c.size, 200)
    for i in range(32):
        a, b, r = book(i)
        at = (i % 8 * W, i // 8 * H)
        c.paste(a, at), bump.paste(b, at), rough.paste(r, at)
    c.save(os.path.join(OUT, 'books_c.jpg'), quality=93, subsampling=0)
    k = 1.4
    dx = ImageChops.subtract(ImageChops.offset(bump, 1, 0), ImageChops.offset(bump, -1, 0), 1 / k, 128)
    dy = ImageChops.subtract(ImageChops.offset(bump, 0, -1), ImageChops.offset(bump, 0, 1), 1 / k, 128)
    Image.merge('RGB', (dx, dy, Image.new('L', c.size, 245))).save(os.path.join(OUT, 'books_n.jpg'), quality=92, subsampling=0)
    Image.merge('RGB', (Image.new('L', c.size, 255), rough, Image.new('L', c.size, 0))).save(os.path.join(OUT, 'books_arm.jpg'), quality=90)


main()
