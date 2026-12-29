"""All material slots of the house. Photographed maps come from Poly Haven (CC0) through tools/textures.py; patterns are painted here.
tile = how many metres one picture covers."""
import json
from kit import *

N = 1024


def make():
    M = Mat
    # masonry and outside
    M('brick', tile=1.25, bump=1.2)
    M('hearthbrick', 'cfc4bc', tile=1.35, bump=1.2)
    M('stone', 'b8b0a4', tile=1.7, bump=1.2)
    M('limestone', tile=2., bump=.8)
    M('cellar', tile=2.6, bump=1.1)
    M('shingle', 'b0b6c0', tile=2.8, bump=1.3)
    M('snow', 'ffffff', tile=3., bump=.8, shader='snow')
    M('concrete', 'c4beb4', tile=3., bump=1.)
    # floors, walls, ceilings
    M('floor', 'c9b9a8', tile=1.6, bump=.8, coat=.25)
    M('floor2', tile=2.2, bump=.8, coat=.15)
    M('tiles', tile=1.2, bump=.8)
    M('bathfloor', tile=.75, bump=.8)
    M('plaster', tile=2.4, bump=.9)
    M('bathtile', rough=.22, tex=tex_tile(N), tile=.9, bump=.5)
    # the printed papers; a tint takes them from fresh to forty years old
    # wallpaper: 4000 pixels of the picture = 1 m
    M('wp_hall', tile=0.53, tall=0.66, rough=.92, bump=.3, relief='paper')
    M('wp_living', tile=0.46, tall=0.5, rough=.92, bump=.3, relief='paper')
    M('wp_kitchen', tile=0.236, tall=0.236, rough=.92, bump=.3, relief='paper')
    M('wp_parents', tile=0.4, tall=0.46, rough=.92, bump=.3, relief='paper')
    M('wp_boys', tile=0.13, tall=0.13, rough=.92, bump=.3, relief='paper')
    M('wp_brother', tile=0.27, tall=0.27, rough=.92, bump=.3, relief='paper')
    M('wp_girls_stripe', tile=0.1, tall=0.1, rough=.92, bump=.3, relief='paper')
    M('wp_girls_flower', tile=0.09, tall=0.09, rough=.92, bump=.3, relief='paper')
    M('wp_bath', tile=0.32, tall=0.259, rough=.92, bump=.3, relief='paper')
    M('toyborder', 'f3e8cf', rough=.92, fit=True)          # tools/border.py
    M('wp_den', '32503a', tile=2.2, bump=.4, relief='plaster')
    M('wp_dining', '7d2a28', tile=2.2, bump=.4, relief='plaster')
    M('wp_uphall', '2c5a4e', tile=2.2, bump=.4, relief='plaster')
    M('wp_sun', 'd5d8c4', tile=2.2, bump=.4, relief='plaster')
    M('wp_warm', 'e2cf9e', tile=2.2, bump=.4, relief='plaster')
    M('pineboards', 'b98f62', 1.35, tile=1.6, bump=.8, grain=True, share='oldwood', relief='oldwood')
    M('carpet_red', '86261f', .97, tile=.6, bump=1.2, share='plush', relief='plush')
    M('terracotta', 'b5563c', tile=1.2, bump=.8, share='tiles', relief='tiles')
    M('shutter', '16191a', .6, tile=.9, bump=.4, relief='paint')
    M('asphalt', '1b1c1f', .30, tile=2.4, bump=.35, coat=.7, relief='concrete')
    M('carwood', '7a4a28', .4, tile=1., bump=.2, relief='wood', share='wood')
    M('carred', '4a0f16', .28, .35, coat=.8)
    M('carblue', '5d6a72', .3, .35, coat=.8)
    M('carglass', '0c1114', .10, .0, coat=.6)
    M('woodcab', '7a4d2f', .5, tile=1., bump=.4, grain=True, coat=.2, share='wood', relief='wood')
    M('countergreen', '1f3b30', .25, tile=1.4, bump=.2, coat=.6, relief='paint')
    M('softbrick', '9a5a46', .9, tile=.6, bump=.6, relief='plaster')
    M('rubber', '141414', .9)
    M('taillight', '7a0d10', .2, emit='ff2010', power=.05)
    M('redlamp', 'ff3020', .4, emit='ff2a18', power=4.)
    M('lampwhite', 'f4f8ff', .4, emit='dfeaff', power=5.)
    M('rope', 'a08a62', .95, tile=.08, bump=1., relief='weave')
    # joinery
    M('trim', 'd9d3c6', .55, tile=.9, bump=.18, relief='paint', edge='trim_worn')
    M('trim_worn', 'c4bba9', .8, tile=.9, bump=.5, relief='paint')
    M('white', 'ddd8cc', .5, tile=.9, bump=.18, relief='paint', edge='trim_worn')
    M('cabinet', '5b6f78', .6, tile=.9, bump=.4, relief='paint')
    M('cabinet2', '4b5c66', .6, tile=.9, bump=.4, relief='paint')
    M('doorpaint', '54222a', .5, tile=.9, bump=.4, relief='paint')
    M('counter', 'c9c4b8', .45, tile=1.2, bump=.3, relief='limestone')
    M('trimdark', tile=.8, bump=.6, grain=True, coat=.3)
    M('stairwood', '8d6a50', tile=1.0, bump=.6, grain=True, coat=.3, share='wood', relief='wood')
    M('runner', rough=.97, tex=tex_runner(N), fit=True, bump=1.)
    M('wood', tile=1.0, bump=.6, grain=True, coat=.3, edge='wood_worn')
    M('wood_worn', 'c9b79c', tile=.6, bump=.6, relief='wood')
    M('darkwood', tile=1.1, bump=.6, grain=True, coat=.22, edge='darkwood_worn')
    M('darkwood_worn', '7a5a40', tile=.6, bump=.6, relief='darkwood')
    M('pale', tile=1., bump=.6, grain=True, edge=None)
    M('butcher', tile=1., bump=.7, grain=True, coat=.2)
    M('oldwood', tile=1.6, bump=1., grain=True)
    M('fence', tile=1., bump=1., grain=True)
    # metals: one worn, fingered surface under all of them
    M('brass', '8f7440', .55, 1., tile=.35, bump=.12, relief='metal')
    M('lampbrass', '8f7440', .55, 1., tile=.35, bump=.12, relief='metal')
    M('copper', '9a5f42', .6, 1., tile=.5, bump=.15, relief='metal')
    M('copperold', '6b756a', .9, .7, tile=.5, bump=.3, relief='metal')
    M('iron', '2b2a29', .75, .6, tile=.5, bump=.5, relief='metal')
    M('steel', '8f9396', .6, 1., tile=.35, bump=.1, relief='metal')
    M('chrome', 'c2c5c7', .22, 1., tile=.35, bump=.04, relief='metal')
    M('mirror', 'dfe6ea', 0., 1.)              # exactly 0: at .02 to .05 a lamp's highlight is so bright that the probes smear it over the room
    M('glass', 'dfe9ee', .10, 0, alpha=.10, fit=True, shader='frost')
    M('jar', 'dfe8e4', .10, 0, alpha=.22)
    M('porcelain', 'dcd8ce', .16)
    M('stoneware', '8f978f', .5, tile=.18, bump=.5, relief='limestone')
    M('black', '1a1a1b', .55, tile=.4, bump=.15, relief='metal')
    M('plastic', '232222', .75, tile=.4, bump=.2, relief='metal')
    M('screenoff', '0c100f', .12)
    M('beige', 'b7ad93', .75, tile=.5, bump=.2, relief='metal')
    M('beige2', '978d75', .75, tile=.5, bump=.2, relief='metal')
    # cloth
    for n, t in (('fab_green', .5), ('fab_gold', .5), ('fab_wine', .6), ('fab_cream', .5), ('fab_navy', .6), ('fab_red', .5), ('fab_sage', .4), ('fab_brown', .35), ('knit', .3), ('towel', .35)):
        M(n, tile=t, bump=1.)
    M('velvet_green', '1d4a2a', .9, tile=.6, bump=.8, relief='fab_wine')
    M('velvet_red', '7a1c1e', .9, tile=.6, bump=.8, relief='fab_wine')
    M('velvet_gold', 'a87b2c', .9, tile=.6, bump=.8, relief='fab_wine')
    M('fabric_den', tile=.36, tall=.3075, rough=.95, bump=.5, relief='fab_cream')
    M('sheer', 'efe8da', .95, tile=.3, bump=.6, alpha=.55, relief='fab_cream')
    M('gingham', '9c2b26', .95, tile=.3, bump=.6, relief='fab_cream')
    M('wicker', '84603a', .9, tile=.05, bump=1., relief='weave')
    M('leather', tile=.6, bump=.8)
    M('linenshade', 'e6d9bf', tile=.35, bump=.8, relief='fab_cream', shader='shade')
    M('trimtape', 'b7a27a', tile=.12, bump=1., relief='weave')
    M('globe', 'ffffff', .4, tex=(tex_globe(1024), None), fit=True, coat=.3)
    M('neon', '0c1a16', .4, emit='5fd8b0', power=1.5)
    M('speaker', '4a4236', tile=.12, bump=1.2, relief='weave')
    M('rug1', 'd8cfc4', rough=.97, fit=True, bump=1.1)
    M('rug2', 'd8d2c8', rough=.97, fit=True, bump=1.1)
    M('rug3', rough=.97, tex=(tex_rug(N, '48573f', 'b3aa8d', '6e3a40', 74, False)[0], None), fit=True, bump=1., relief='weave')
    M('fringe', 'cfc3aa', .95, tile=.06, bump=1., relief='weave')
    for i in range(1, 7):
        M(f'pic{i}', 'f2ece0', rough=.42, fit=True, bump=.8)
    for i in range(1, 5):
        M(f'draw{i}', 'f0ece2', rough=.9, fit=True)
    for i, t in enumerate((.25, .25, .74, .49, .59)):
        M(f'wrap{i}', 'efeae0', rough=.42, tile=t, bump=.25, relief='paper')
    M('gilt', '7d6232', .7, .75, tile=.25, bump=.5, relief='metal')
    for n, c in (('red', '8e3a30'), ('blue', '3d5876'), ('green', '4c6b4a'), ('yellow', 'b98f3c'), ('plain', 'c09a6c')):
        M(f'toy_{n}', c, .6, tile=.35, bump=.5, relief='wood')
    for n, c in (('red', 'b0453f'), ('green', '5f7f68'), ('blue', '56708f'), ('cream', 'fff6e4')):
        M(f'sock_{n}', c, tile=.22, bump=1.3, share='knit', relief='knit')
    for n in ('space', 'mountains', 'moon', 'dinosaur', 'rainbow', 'night', 'child_house', 'child_family', 'child_spider', 'child_snowman', 'calendar', 'packing', 'letter', 'homework', 'envelope', 'ticket'):
        M(f'note_{n}', 'f4f0e8', rough=.8, fit=True)      # tools/papers.py
    M('denim', '46597a', .95, tile=.25, bump=1.2, share='weave', relief='weave')
    M('fab_plaid', 'ffffff', .95, tile=.42, bump=1., share='fab_red', relief='weave')
    M('towel_green', '2f6a4c', .97, tile=.30, bump=1.4, share='plush', relief='towel')
    M('white_towel', 'f2eee4', .97, tile=.30, bump=1.4, share='plush', relief='towel')
    M('curtain_green', '2f6b45', .8, tile=.5, bump=.7, share='plush', relief='weave')
    M('dustsheet', 'e9e4d8', .95, tile=.5, bump=.8, share='plush', relief='weave')
    M('ribbon', 'c8b98c', .35)
    M('ribbonred', '8a2f38', .35)
    M('needles', rough=.55, tex=tex_flat(256, '1c3a24', '3d6339', 85, 40), tile=.5, bump=0, shader='leaf')
    M('needles2', rough=.6, tex=tex_flat(256, '14301f', '2b4f38', 86, 40), tile=.8, bump=0, shader='leaf')
    M('conewood', '6b4a30', .85, tile=.1, bump=.6, relief='wood')
    M('bark', tile=.5, bump=1.2, grain=True)
    M('treebark', 'b0a498', tile=.8, bump=1.2, shader='snowy', share='bark', relief='bark')
    M('books', tile=1., bump=.9)
    M('pages', 'd8cba8', .95, tex=tex_pages(512), tile=.2)
    M('paper', 'e4dcc8', .95, tile=.5, bump=.3, relief='paper')
    M('cardboard', tile=.8, bump=.4)
    M('gingerbread', '85512b', .85, tile=.2, bump=1., relief='limestone')
    M('icing', 'ece5da', .5)
    M('food', 'a8743c', .7, tile=.2, bump=.8, relief='limestone')
    M('pudding', '2e1a15', .5, tile=.2, bump=1., relief='limestone')
    M('berry', '7d1a20', .3)
    M('leaf', '38603a', .55)
    M('carrot', 'b9642a', .7)
    M('coal', tile=.4, bump=1.)
    M('ember', '601c08', .9, emit='ff5a12', power=3.)
    M('flame', 'ffc060', .9, emit='ffb347', power=6.)
    M('filament', 'ffd9a0', .4, emit='ffc27a', power=14.)
    M('lampshade', 'd9cdb4', .8, emit='ffca8a', power=1.1)
    M('litwindow', '6b5a3c', .9, emit='ffbf73', power=1.2)
    M('starlight', 'fff0b8', .6, emit='ffdf80', power=3.)
    M('needle_hole', 'dfeaff', .9, emit='bcd6ff', power=2.)
    for n, c in (('bulb_r', 'ff3a26'), ('bulb_g', '38c45a'), ('bulb_b', '3a78ff'), ('bulb_y', 'ffb23a'), ('bulb_w', 'ffdca0')):
        M(n, c, .3, emit=c, power=2.5)
    for i, c in enumerate(('5a2a2c', '34474f', '8a6c3a', '44553f', '4a3650', 'b5aa8e', '30343f', '78452e')):
        M(f'book{i}', c, .85, tile=.3, bump=.6, relief='weave')


def tex_tile(n):
    c, h = tex_blocks(n, 9, 6, .9, 'dfe0da', 'd3d6d0', 'b7b3a8', .004, 5, offset=.5, jitter=.3)
    return c, h


def tex_runner(n):
    """Stair carpet: oxblood field with a small lattice, borders in navy and old gold; u is the width."""
    u, v = grid(n)
    e = np.minimum(u, 1 - u)
    pile = noise(n, 200, 260, 301) * .55 + noise(n, 90, 120, 302) * .45
    c = mix(hexc('5e2126') * np.ones((n, n, 3)), hexc('6f2a2c'), noise(n, 5, 5, 303))
    a, b = (u * 6) % 1 - .5, (v * 6) % 1 - .5
    d = np.abs(a) + np.abs(b)
    c = mix(c, hexc('a88a56'), step(.022, .008, np.abs(d - .5)) * .8)
    c = mix(c, hexc('27324a'), step(.15, .13, d))
    c = mix(c, hexc('b59a63'), step(.075, .06, d))
    c = mix(c, hexc('242e45'), step(.125, .121, e))
    for w, t, h in ((.121, .006, 'b59a63'), (.030, .005, 'b59a63')):
        c = mix(c, hexc(h), step(t, t * .6, np.abs(e - w)))
    p = (v * 14) % 1 - .5
    q = np.abs((e - .075) / .055) + np.abs(p) * 1.6
    c = mix(c, hexc('8a3b35'), step(.62, .55, q))
    c = mix(c, hexc('c9b27c'), step(.26, .20, q))
    c = c * (.62 + .62 * pile)[..., None]
    return c, pile * 1.6


def tex_globe(n):
    """A world that does not exist, on old paper; it fills the lower half of the picture."""
    u, v = grid(n)
    a = noise(n, 5, 9, 201) * .55 + noise(n, 14, 24, 202) * .3 + noise(n, 40, 70, 203) * .15
    land = step(.525, .53, a)
    coast = step(.012, .0, np.abs(a - .527))
    c = mix(hexc('8d9c8c') * np.ones((n, n, 3)), hexc('7a8f8c'), noise(n, 20, 20, 204))
    tone = mix(hexc('c4a66a') * np.ones((n, n, 3)), hexc('9a8a55'), noise(n, 9, 14, 205))
    tone = mix(tone, hexc('a8704a'), step(.55, .7, noise(n, 6, 10, 206)))
    c = mix(c, tone, land)
    c = mix(c, hexc('4a3f2c'), coast * .8)
    line = np.maximum(step(.0016, .0004, np.abs((u * 24 + .5) % 1 - .5) / 24), step(.0016, .0004, np.abs((v * 24 + .5) % 1 - .5) / 24))
    c = mix(c, hexc('4a3f2c'), line * .45)
    return c * (.82 + .3 * noise(n, 6, 6, 207))[..., None]


def tex_pages(n):
    """The edge of a stack of paper."""
    a = noise(n, 1.5, 230, 3) * .6 + noise(n, 3, 120, 4) * .4
    c = mix(hexc('a8997a') * np.ones((n, n, 3)), hexc('f0e6cd'), step(.2, .8, a))
    return c / hexc('d8cba8') * .8, a * .5


def write(root):
    os.makedirs(os.path.join(root, 'data'), exist_ok=True)
    with open(os.path.join(root, 'data', 'materials.json'), 'w', newline='\n') as f:
        f.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(m.info)}' for k, m in MATS.items()) + '\n}\n')
