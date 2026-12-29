"""Leafless trees that branch the way trees do: long tapering limbs with side branches all along them, thinning down to twigs."""
import math, random
import mathutils.noise
from kit import *


def trunk(line, size, seed):
    """A trunk to stand next to: roots running out into the ground and deep furrows between long plates of bark."""
    q = random.Random(seed)
    lobes = [(2 * math.pi * (i + q.uniform(-.3, .3)) / 7, q.uniform(.5, 1.2)) for i in range(7)]
    P = [Vector(p) for p in line]
    at_ = [0]
    for a, b in zip(P, P[1:]):
        at_.append(at_[-1] + (b - a).length)
    rings, s, j, n = [], 0., 0, 132
    while s < at_[-1]:
        while at_[j + 1] < s:
            j += 1
        f = (s - at_[j]) / (at_[j + 1] - at_[j])
        c, r = P[j].lerp(P[j + 1], f), size[j] + (size[j + 1] - size[j]) * f
        z = max(0, s - .6)                      # the line starts .6 under the snow
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = math.cos(a), math.sin(a)
            root = sum(k * math.exp(-((math.remainder(a - b, 2 * math.pi)) / .26) ** 2) for b, k in lobes) * r * .55 * math.exp(-z / .28)
            wide = mathutils.noise.noise((x * 1.3, y * 1.3, s * .5 + seed)) * .09 * r
            w = mathutils.noise.noise((x * 3, y * 3, s * 1.7 + seed)) * .25
            crack = abs(mathutils.noise.noise((x * r * 17 + w, y * r * 17 + w, s * 2.3 + seed)))            # narrow and deep where the noise crosses zero, stretched along the trunk
            deep = -.045 * r ** .5 * math.exp(-(crack / .10) ** 2) - .010 * abs(mathutils.noise.noise((x * r * 40, y * r * 40, s * 14)))
            ring.append(tuple(c + Vector((x, y, 0)) * (r + root + wide + deep * min(1, r / .2))))
        rings.append(ring)
        s += .035 if s < 4 else .07
    loft(rings, 'treebark', False)


def bare(h, r, seed, clear=.24, twigs=1.):
    """At the origin. h: height, r: trunk at the foot, clear: where the first limb leaves, as a part of the height; twigs: how dense."""
    q = random.Random(seed)
    UP = Vector((0, 0, 1))
    STEPS, SIDES = (22, 11, 7, 4, 2), (16, 9, 6, 4, 3)
    COUNT = (15, 10, 7 * twigs, 4.6 * twigs, 0)
    START = (clear, .16, .14, .12, 0)
    RATIO = (.62, .50, .50, .55, 0)
    WOBBLE, LIFT = (.050, .13, .19, .24, .22), (.02, .045, .035, .015, 0)

    def grow(p, d, l, r, k):
        n = STEPS[k]
        pts, rad, dirs = [p], [r], [d]
        bend = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, .4))) * WOBBLE[k]
        for i in range(n):
            if q.random() < .45:                # a knee: the leading bud died and a side one took over
                bend = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, .5))) * WOBBLE[k]
            d = (d + bend * .8 + Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))) * WOBBLE[k] * .35 + UP * LIFT[k]).normalized()
            pts.append(pts[-1] + d * l / n)
            t = (i + 1) / n
            rad.append(max(.0028, r * (1 - t) ** (.85 if k else 1.05) + .003 * t))
            dirs.append(d)
        line, size = pts, rad
        if k == 0:                              # the foot spreads into the ground
            foot = [(p + UP * z, r * (1 + .9 * math.exp(-z / .30))) for z in (-.4, 0, .1, .22, .38, .6)]
            line, size = [a for a, _ in foot] + pts[2:], [b for _, b in foot] + rad[2:]
        m = len(line) - 1
        if k == 0 and r > .4:
            trunk(line, size, seed)
        else:
            tube([tuple(x) for x in line], lambda t: size[round(t * m)], 'treebark', SIDES[k], False)
        c = COUNT[k]
        c = int(c) + (q.random() < c % 1)
        turn = q.uniform(0, 6.28)
        for i in range(c):
            t = START[k] + (.97 - START[k]) * ((i + q.uniform(-.35, .35)) / max(1, c - 1) if c > 1 else .6)
            t = max(START[k], min(.97, t))
            j = min(n - 1, int(t * n))
            f = t * n - j
            at_, dr, rr = pts[j].lerp(pts[j + 1], f), dirs[j + 1], rad[j] + (rad[j + 1] - rad[j]) * f
            turn += 2.4 + q.gauss(0, .5)
            x = dr.cross(UP)
            x = x.normalized() if x.length > .1 else Vector((1, 0, 0))
            y = dr.cross(x).normalized()
            out = x * math.cos(turn) + y * math.sin(turn)
            if k and out.z < -.3 and q.random() < .6:       # few grow down
                out.z = -out.z * .5
                out.normalize()
            a = math.radians(q.uniform(38, 68) - 18 * t * (k == 0))
            ll = l * RATIO[k] * (1.15 - .75 * t) * q.uniform(.62, 1.25)
            grow(at_, (dr * math.cos(a) + out * math.sin(a)).normalized(), ll, max(.003, min(rr * .62, r * (.36, .42, .45, .5)[k] * (1.1 - .6 * t))), k + 1)

    grow(Vector((0, 0, 0)), Vector((q.gauss(0, .03), q.gauss(0, .03), 1)).normalized(), h * .92, r, 0)
