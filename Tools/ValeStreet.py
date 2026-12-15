"""Stonework for Greywater Vale. Local X follows the lane, +X climbs the stair.

Dimensions are metres. Pair each module with a continuous walking surface in
Unreal so neither the joints nor the camber disturb the first-person camera.
"""
from math import sin, cos, tau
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
    """The road sheds water at the sides except in the two shallow cart ruts."""
    return -.033*min(1., abs(y)/2.58)**1.65 - .018*max(0., 1.-((abs(y)-.82)/.36)**2)**2


def sett(m, rng, x0, x1, y0, y1, project):
    # The worn upper arris and cleft face each have their own profile.
    # Tipping each stone a few degrees breaks the reflection into fragments.
    top = rng.uniform(-.009, .011)
    bevel = rng.uniform(.008, .017)
    a, b = rng.uniform(-.037,.037), rng.uniform(-.026,.026)
    mid_x, mid_y = (x0+x1)*.5, (y0+y1)*.5
    def cleft(x,y,z):
        return project(x,y,z+(x-mid_x)*a+(y-mid_y)*b)
    dressed(m, rng, (x0+.002,x1-.002,y0+.002,y1-.002),
            [(-.058,0.,0.), (top-.017,.002,.002), (top-.005,bevel*.42,bevel*.46),
             (top,bevel,bevel)], whinstone(rng,43,rng.randint(108,146)), cleft,
            cuts=int(rng.random()<.4), wear=.004)
    # Split the broad cap around a weathered crown rather than letting a
    # long diagonal dictate the normal of a whole non-planar slab.
    cap = m.faces.pop()
    material = m.materials[m.paint.pop()]
    tip = len(m.p)
    m.p.append(cleft(mid_x,mid_y,top+rng.uniform(.001,.005)))
    for i, vertex in enumerate(cap):
        m.face((cap[i-1],vertex,tip),material)


def pave(m, seed):
    rng = Random(seed)
    # One continuous dark mortar bed. End rings are identical in both variants.
    section = [(-3.2,-.18), (3.2,-.18)]
    section += [(y, camber(y)-.035) for y in (3.2,2.58,1.75,1.19,.82,.45,0.,-.45,-.82,-1.19,-1.75,-2.58,-3.2)]
    m.loft([[(x,y,z) for y,z in section] for x in (-2.,2.)], "32_48_46_39")

    def laid(x, y, z):
        # The joint line meanders a little. Shared deformation keeps adjacent
        # stones close and fades completely at the two module boundaries.
        drift = (.047*sin(2.8*y+1.8*x)+.012*sin(8.*y+x))*(1.-.25*x*x)
        cross = .069*sin(3.*x+1.8*y)*max(0., 1.-(y/2.58)**6)*(1.-.25*x*x)
        return x+drift, y+cross, z+camber(y)

    # Independently patched courses break up long transverse lines at grazing angles.
    for start, end, rows in ((-2.58,-.79,15),(-.79,.79,12),(.79,2.58,14)):
        for x0, x1 in bond(rng, -2., 2., rows, .196):
            for y0, y1 in bond(rng, start, end, rng.randint(3, 5), .241):
                sett(m,rng,x0,x1,y0,y1,laid)

    # Pools stop at local high spots, with the shore clipped by individual
    # setts. Stagger the wet hollows so neither rut runs the length of a street.
    pools = Random(seed+431)
    for side in (-1,1):
        split = side*pools.uniform(.33,.72)
        for y, width, level, start, end in (
                (.82,.425,-.023,pools.uniform(-1.98,-1.66),split-.19),
                (.82,.383,-.027,split+.34,pools.uniform(1.58,1.94)),
                (2.706,.211,-.043,-2.,2.)):
            run = []
            n = round((end-start)*6.)
            for i in range(n+1):
                x = start+(end-start)*i/n
                w = width*(.69+.13*sin(7.*x+side)+.17*cos(4.*x))
                if y < 1.:
                    w *= min(1.,.089+.51*min(i,n-i))
                c = side*y+.043*sin(3.2*x)
                run.append([(x,c+u*w,level+h) for u,h in
                            ((-1.,-.048),(1.,-.048),(1.,-.001),(.85,0.),(-.85,0.),(-1.,-.001))])
            m.loft(run,"41_43_40_36")

    # Long draining flags and a separate raised verge. These run at right
    # angles to the main bond and match across the seam when rotated 180°.
    for side in (-1, 1):
        for a, b, n, level, tone in ((2.58,2.847,7,-.016,86), (2.847,3.2,6,.045,122)):
            for x0, x1 in bond(rng, -2., 2., n, .22):
                top = level + rng.uniform(-.007, .007)
                y0, y1 = sorted((a*side, b*side))
                dressed(m, rng, (x0+.003,x1-.003,y0+.003,y1-.003),
                        [(-.068,0.,0.), (top-.023,.002,.002), (top-.007,.007,.009),
                         (top,.025,.021)], whinstone(rng,43,tone), laid, cuts=2, wear=.006)


def gutter(m, seed):
    """A pocket of spalled slate, grit and leaves tucked against a kerb."""
    from WyndGarden import blade, ivy_leaf, ray, V, Z
    rng = Random(seed)
    russet = ("30_116_58_24","30_137_88_33","30_87_63_31","30_80_50_29")
    stems = ("30_64_79_39", "30_100_107_52", "30_63_83_47")
    # Broken channel edging. Scatter tapers off beyond its ends.
    for x0,x1 in bond(rng,-.89,.89,5,.19):
        if rng.random() < .28:
            continue
        h = rng.uniform(.016,.041)
        dressed(m,rng,(x0+.004,x1-.004,rng.uniform(-.119,-.065),.107),
                [(-.058,0.,0.),(h-.022,.002,.002),(h-.008,.009,.008),(h,.023,.018)],
                whinstone(rng,43,109),lambda x,y,z:(x,y+.016*sin(x*8.),z+.011*sin(12.*x)),1,.007)
    for i in range(52):
        x = rng.triangular(-1.46,1.46,.18)
        y = rng.triangular(-.41,.113,-.098)
        r = rng.uniform(.014,.071)*(1.-abs(y))
        a = rng.random()*tau
        hull = [ray(a+k*tau/6.)*rng.uniform(.73,1.22) for k in range(6)]
        center = V((x,y,-.004))
        m.loft([[center+V((p.x,p.y*.66,0.))*r*width+Z*height for p in hull]
                for height,width in ((-.047,.7),(.002,1.),(.006+r*.53,.58))],
               whinstone(rng,43,rng.randint(72,145)))
    for i in range(27):
        x = rng.triangular(-1.37,1.37,.23)
        y = rng.uniform(-.38,-.151)
        ivy_leaf(m,rng,V((x,y,.01)),ray(rng.random()*tau)+Z*rng.uniform(-.08,.36),
                 Z,rng.uniform(.039,.106),False,russet)
    for _ in range(4):
        root = V((rng.uniform(-.97,.97),rng.uniform(-.07,.109),-.021))
        height = rng.uniform(.092,.234)
        for i in range(19):
            a = rng.random()*tau
            lean = ray(a)*height*rng.uniform(.24,.78)
            blade(m,root+lean*.46,lean*.52+Z*height*rng.uniform(.68,1.),
                  ray(a+tau*.25)*rng.uniform(.003,.009),rng.choice(stems),
                  lean*.54-Z*(lean.length*.69))
    # The wash traps splinters and broken rushes lengthwise against the kerb.
    for x0 in (-.66,.41):
        for i in range(12):
            p=V((x0+rng.uniform(-.18,.18),rng.uniform(-.28,-.113),.006))
            d=ray(rng.uniform(-.6,.6))*rng.uniform(.069,.29)
            m.tube([p-d*.5-Z*.016,p+Z*rng.uniform(.005,.029),
                    p+d*.5+Z*rng.uniform(-.012,.02)],
                   [.003,.007,.002],rng.choice(("33_90_66_39","33_132_102_67",
                                                "33_110_84_54")),4,axis=Z)
    # Shards of a broken earthenware rim, the curve visible at foot level.
    if seed==6617:
        for x,y,angle,span in ((.19,-.24,.79,.46),(.36,-.32,-.44,.32),(.58,-.21,1.7,.23)):
            sideways=ray(angle)
            along=ray(angle+tau*.25)
            rings=[]
            for i in range(6):
                a=(i*.4-1.)*span
                broken=rng.uniform(-.072,-.028)
                rings.append([V((x,y,.012))+sideways*u+along*(r*sin(a))+Z*(.17-r*cos(a)+.21*u)
                              for u,r in ((broken,.161),(.018,.161),(.024,.157),(.033,.16),
                                          (.034,.175),(.02,.177),(.016,.173),(broken,.174))])
            m.loft(rings,rng.choice(("40_131_72_47","40_104_61_42")))


def tread(m, seed):
    rng = Random(seed)
    # A full-depth bed closes light leaks between treads, with a setback
    # at the nose where the slate oversails the riser.
    bed = [(-.21,-.3), (.21,-.3), (.21,-.041), (-.195,-.041),
           (-.195,-.162), (-.21,-.174)]
    m.loft([[(x, y, z) for x,z in bed] for y in (-2.,2.)], "43_64_61_56")
    # Water has rounded the forward lip. The most worn dip is just off
    # centre, where the stair passes beside the parapet.
    def worn(x, y, z):
        hollow = max(0., 1.-((y+.29)/1.24)**2)
        wear = (.018+.006*cos(y*5.)) * hollow * (.64-x)
        drift = (.12*x*sin(8.*y)+.039*z) * (1.-.25*y*y)
        nose = max(0.,-x*5.)*max(0.,1.+z/.11)
        return x+(.013+.008*sin(y*9.))*nose, y+drift, z - wear * max(0., 1.+z/.22)

    for y0, y1 in bond(rng, -2., 2., 5 if seed % 2 else 6, .24):
        top = rng.uniform(-.005, .006)
        lip = rng.uniform(.008,.018)
        dressed(m, rng, (-.21,.21,y0+.002,y1-.002),
                [(-.296,.014,.004), (-.229,.006,.003), (-.12,0.,0.),
                 (top-.023,0.,.001), (top-.008,.004,.005),
                 (top,lip+.008,lip)],
                whinstone(rng,43,132), worn, cuts=2, wear=.003)


def wynd_steps(m, seed):
    """Seven courses of broad slate treads. Origin at foot of flight."""
    rng = Random(seed)
    for i in range(7):
        a,b = i*4./7., (i+1)*4./7.
        z = (i+.84)*.16
        # The dark substrate follows the whole riser. Flag joints in the
        # projecting nose never expose the brighter stone on the next step.
        m.tablet((a+b)*.5+.009,0.,z-.38,b-a+.004,6.49,.298,"43_64_65_62",.006)
        m.tablet(a+.061,0.,z-.274,.104,6.50,.231,"43_84_82_77",.005)
        offset, phase = rng.uniform(-.63,.51),rng.random()*tau
        def worn(x, y, h):
            fall = .012*(b-x)
            foot = max(0.,1.-((y-offset)/1.68)**2)
            hollow = foot*(.008+.018*(b-x))*(1.+.33*sin(7.5*y+phase))
            lip = .018*sin(7.*y+phase)+.016*cos(3.4*y)
            return x+(b-x)*lip, y, z+h-fall-hollow+camber(y)*.62

        # Stagger complete and split flags across the flight. Softly rounded
        # overhangs catch a fine continuous highlight on a foggy morning.
        for y0,y1 in bond(rng,-3.25,3.25,rng.randint(4,7),.244):
            top = rng.uniform(-.004,.006)
            radius = rng.uniform(.009,.018)
            dressed(m,rng,(a-.026,b+.013,y0+.002,y1-.002),
                    [(-.167,.035,.003),(-.107,.013,.002),(-.088,.002,.001),
                     (top-.019,0.,0.),(top-.005,radius*.26,.003),(top,radius,.011)],
                    whinstone(rng,43,rng.randint(110,142)),worn,cuts=3,wear=.004)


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
                            ("ValeGutterA", gutter, 6617), ("ValeGutterB", gutter, 312),
                            ("ValeWyndSteps", wynd_steps, 43957),
                            ("ValeTreadA", tread, 3081), ("ValeTreadB", tread, 7862),
                            ("ValeWall", parapet, False), ("ValeWallHigh", parapet, True)):
        m = Carving()
        make(m, arg)
        result[name] = [m.finish(name)]
    return result
