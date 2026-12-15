"""Stonework for Greywater Vale. Local X follows the lane, +X climbs the stair.

Dimensions are metres. Pair each module with a continuous walking surface in
Unreal so neither the joints nor the camber disturb the first-person camera.
"""
from math import sin, cos
from random import Random

from Keep import Carving


def bond(rng, start, end, count, scatter):
    """Irregular lengths within a closed run, leaving both ends exact."""
    pitch = (end - start) / count
    a = start
    for i in range(1, count + 1):
        b = end if i == count else start + pitch * (i + rng.uniform(-scatter, scatter))
        yield a, b
        a = b


def whinstone(rng, finish, value):
    # Individual blocks range from cold basalt to iron-stained sandstone.
    grey = value + rng.randint(-13, 13)
    ochre = rng.randint(-4, 7)
    return f"{finish}_{grey+ochre}_{grey}_{grey-ochre-2}"


def dressed(m, rng, bounds, profile, finish, project, cuts=0, wear=.002):
    """Sweep a chipped perimeter from the bed to the dressed face.

    Each section is (depth, inset along X, inset across). Corner cuts carry
    through the entire stone. Additional cuts break the exposed arrises of
    treads and coping, especially along the leading edge.
    """
    x0, x1, y0, y1 = bounds
    chips = [rng.uniform(.011, .043) for _ in range(4)]
    chips[rng.randrange(4)] *= 1.64
    count = 8 + 4 * cuts
    damage = rng.randrange(count)
    erosion = [wear * rng.uniform(.05, 1.) for _ in range(count)]
    # Softened corners and irregular taper in the course below the top face.
    rough = [rng.uniform(.002, .026) for _ in range(count)]
    rough[damage] *= 1.7
    high = profile[-1][0]
    rings = []
    for i, (h, trim, rake) in enumerate(profile):
        a, b, c, d = x0 + trim, x1 - trim, y0 + rake, y1 - rake
        # Winding seen from above. Each pair of points spans a long edge.
        u, v, s, t = chips
        corners = [(a+u,c), (b-v,c), (b,c+v), (b,d-s),
                   (b-s,d), (a+t,d), (a,d-t), (a,c+u)]
        points = []
        for j in range(0, 8, 2):
            x, y = corners[j]
            end_x, end_y = corners[j+1]
            points.append((x, y))
            for k in range(1, cuts+1):
                f = k / (cuts+1)
                points.append((x+(end_x-x)*f, y+(end_y-y)*f))
            points.append((end_x, end_y))
        ring = []
        for j, (x, y) in enumerate(points):
            if i:
                loss = erosion[j]
                # A missing corner eats into adjacent planes. Keep the top
                # nearly level so reflected skylight reads across each flag.
                x += (.5*(a+b)-x) * rough[j]
                y += (.5*(c+d)-y) * rough[j]
                if h == high and j == damage:
                    x += (.5*(a+b)-x) * .072
                    y += (.5*(c+d)-y) * .072
                if h != high and j == damage:
                    loss *= 2.55
                ring.append(project(x, y, h - loss * (.17 if h == high else 1.)))
            else:
                ring.append(project(x, y, h))
        rings.append(ring)
    m.loft(rings, finish)


def camber(y):
    """A shallow crown sheds water into the two runs of gutter flags."""
    return -.032 * min(1., abs(y)/2.58)**1.65


def pave(m, seed):
    rng = Random(seed)
    # One continuous dark mortar bed. End rings are identical in both variants.
    section = [(-3.2,-.18), (3.2,-.18)]
    section += [(y, camber(y)-.027) for y in (3.2,2.58,1.75,.84,0.,-.84,-1.75,-2.58,-3.2)]
    m.loft([[(x,y,z) for y,z in section] for x in (-2.,2.)], "32_67_65_60")

    def laid(x, y, z):
        # The joint line meanders a little. Shared deformation keeps adjacent
        # stones close and fades completely at the two module boundaries.
        drift = .017 * sin(3.4*y + 2.8*x) * (1.-.25*x*x)
        cross = .032 * sin(5.*x+y) * max(0., 1.-(y/2.58)**6)
        return x+drift, y+cross, z+camber(y)

    for x0, x1 in bond(rng, -2., 2., 15, .126):
        for y0, y1 in bond(rng, -2.58, 2.58, rng.randint(10, 12), .289):
            top = rng.uniform(-.004, .005)
            bevel = rng.uniform(.008, .019)
            dressed(m, rng, (x0+.003,x1-.003,y0+.003,y1-.003),
                    [(-.039,0.,0.), (top-bevel,.002,.002), (top,bevel,bevel)],
                    whinstone(rng,43,125), laid)

    # Long draining flags and a separate raised verge. These run at right
    # angles to the main bond and match across the seam when rotated 180°.
    for side in (-1, 1):
        for a, b, n, level, tone in ((2.58,2.847,7,-.009,105), (2.847,3.2,6,.027,132)):
            for x0, x1 in bond(rng, -2., 2., n, .22):
                top = level + rng.uniform(-.002, .002)
                y0, y1 = sorted((a*side, b*side))
                dressed(m, rng, (x0+.003,x1-.003,y0+.003,y1-.003),
                        [(-.04,0.,0.), (top-.014,.002,.002), (top,.015,.014)],
                        whinstone(rng,43,tone), laid, cuts=1)


def tread(m, seed):
    rng = Random(seed)
    # A full-depth bed closes light leaks between treads, with a setback
    # at the nose where the slate oversails the riser.
    bed = [(-.21,-.3), (.21,-.3), (.21,-.041), (-.187,-.041),
           (-.187,-.162), (-.21,-.174)]
    m.loft([[(x, y, z) for x,z in bed] for y in (-2.,2.)], "32_69_69_65")
    # Water has rounded the forward lip. The most worn dip is just off
    # centre, where the stair passes beside the parapet.
    def worn(x, y, z):
        hollow = max(0., 1.-((y+.29)/1.24)**2)
        wear = (.006+.002*cos(y*5.)) * hollow * (.64-x)
        drift = (.12*x*sin(8.*y)+.039*z) * (1.-.25*y*y)
        return x, y+drift, z - wear * max(0., 1.+z/.22)

    for y0, y1 in bond(rng, -2., 2., 5 if seed % 2 else 6, .24):
        top = rng.uniform(-.0015, .002)
        lip = rng.uniform(.008,.018)
        dressed(m, rng, (-.21,.21,y0+.002,y1-.002),
                [(-.296,.014,.004), (-.229,.006,.003), (-.12,0.,0.),
                 (top-.023,0.,.001), (top-.008,.004,.005),
                 (top,lip+.008,lip)],
                whinstone(rng,43,132), worn, cuts=2, wear=.003)


def parapet(m, high):
    rng = Random(4107 if high else 1471)
    base = -14. if high else -2.4
    # Below the individually cut blocks, continue the same type of courses
    # in the shader down the cliff face, without modelling buried joints.
    m.tablet(0.,0.,base,4.,.425,.765-base,"45_93_93_89",.003)
    for side in (-1, 1):
        def outward(x, z, depth):
            shift = .014 * sin(x*3.+z*5.37) * (.7-z)
            return x, side*depth, z + shift

        for z0, z1 in bond(rng, -.93, .745, 7, .145):
            for a, b in bond(rng, -2., 2., rng.randint(5,7), .275):
                face = rng.uniform(.232, .258)
                arris = rng.uniform(.009, .017)
                dressed(m, rng, (a+.003,b-.003,z0+.003,z1-.003),
                        [(.193,0.,0.), (face-arris,.002,.001), (face,arris,arris)],
                        whinstone(rng,32,109), outward, wear=.003)

    def coping(x, y, z):
        return x, y, z - .011 * (y/.29)**2

    for x0, x1 in bond(rng, -2., 2., 6, .21):
        h = rng.uniform(.91, .92)
        dressed(m, rng, (x0+.003,x1-.003,-.29,.29),
                [(.738,.006,.033), (.757,.002,.028), (.784,.001,0.),
                 (h-.027,0.,0.), (h-.008,.006,.009), (h,.018,.028)],
                whinstone(rng,43,119), coping, cuts=2, wear=.003)
    # Fit the chipped cap to its surveyed envelope for interchangeable corners.
    limits = [max(sign*y for x,y,z in m.p) for sign in (-1, 1)]
    lift = .92 - max(z for x,y,z in m.p)
    m.p[:] = [(x, y*.29/limits[y>0.], z+lift if z>.73 else z) for x,y,z in m.p]


def build():
    result = {}
    for name, make, arg in (("ValePaveA", pave, 9157), ("ValePaveB", pave, 6239),
                            ("ValeTreadA", tread, 3081), ("ValeTreadB", tread, 7862),
                            ("ValeWall", parapet, False), ("ValeWallHigh", parapet, True)):
        m = Carving()
        make(m, arg)
        result[name] = [m.finish(name)]
    return result
