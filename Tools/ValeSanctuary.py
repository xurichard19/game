"""St Orra's nave in metres. The west sill is (0, 0, 0), east is +X.

One quadripartite vault spans the nave per eight metre bay. The arcade and
aisle share the bay origin and occupy +Y. Turn a second copy through 180°
at the far end of each bay. The pier has its own ground origin. The three
end and door pieces use the west sill as their common reference.
"""
from math import cos, sin, pi, sqrt, tau
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import place, relief, hood


JOINT = "54_57_56_59"
RECESS = "54_42_43_49"
BASALT = "54_78_81_84"
SHAFT = "54_84_88_92"
STONE = "54_109_111_112"
TRIM = "54_131_129_123"
PEARL = "54_153_147_132"
QUARRY = (STONE, "54_103_104_103", "54_118_114_105", "54_96_101_104",
          "54_105_101_96", "54_126_124_120")
GILT = "25_189_136_61"
BRONZE = "38_109_84_51"
IRON = "34_55_52_51"
LEAD = "34_37_38_46"
OAK = ("33_90_57_35", "33_98_63_40", "33_78_49_31", "33_86_58_39")
AZURE = "57_37_103_202"
COBALT = "57_35_62_159"
INK = "57_22_35_92"
SKY = "57_112_185_230"
WINE = "57_125_25_46"
RUBY = "57_191_44_53"
HONEY = "57_243_166_57"
IVORY = "57_240_221_164"
TEAL = "57_37_147_157"


def ashlar(m, face, centre, width, bottom, top, seed):
    """Coursed stone with fine shadow joints and a dark bed behind them."""
    rng = Random(seed)
    n = max(1, round((top-bottom)/.52))
    h = (top-bottom)/n
    m.tablet(face-.14, centre, bottom, .26, width, top-bottom, JOINT)
    for j in range(n):
        left, end = centre-width*.5, centre+width*.5
        while left < end:
            right = left+rng.uniform(.71, 1.47)
            if right > end-.4:
                right = end
            z = bottom+h*j
            nose = face+rng.uniform(.041, .064)
            m.tablet(nose-.055, (left+right)*.5, z+.006,
                     .11, right-left-.01, h-.012, rng.choice(QUARRY), rng.uniform(.012, .025))
            left = right


def leaf(m, x, y, z, a, h, width, mat):
    """Folded stiff-leaf carving curling out from the bell of a capital."""
    rings = []
    spine = ((0., 0., .35), (.49, .22, .77), (.83, .48, 1.),
             (1., .63, .33), (.92, .77, .12))
    for i, (rise, reach, w) in enumerate(spine):
        # Keep the diamond section normal to the stem as its tip turns down.
        lo, hi = spine[max(0, i-1)], spine[min(i+1, len(spine)-1)]
        dz, dr = hi[0]-lo[0], hi[1]-lo[1]
        scale = w*width/sqrt(dz*dz+dr*dr)
        ring = []
        for u, v in ((-.23, 0.), (.07, 1.), (.48, 0.), (.07, -1.)):
            radius = reach*h+u*scale*dz
            ring.append((x+cos(a)*radius-sin(a)*v*w*width,
                         y+sin(a)*radius+cos(a)*v*w*width,
                         z+rise*h-u*scale*dr))
        rings.append(ring)
    m.loft(rings, mat)


def pier(m):
    # A broad octagonal foot splits into a cluster of dark detached shafts.
    # The long shafts on the nave side continue into the upper vault ribs.
    m.turn(0, 0, -.06, [(0, 1.01), (.25, 1.01), (.31, .96), (.34, .91),
                         (.42, .91), (.51, .82)], BASALT, 8)
    m.turn(0, 0, .431, [(0, .82), (.056, .925), (.113, .942), (.186, .91),
                         (.215, .805), (.268, .783), (.32, .856), (.382, .84),
                         (.423, .733)], TRIM, 16, .07)
    m.turn(0, 0, .67, [(0, .59), (.21, .585), (6.89, .562), (7.14, .78)], JOINT, 16)
    for i, a in enumerate(circle(12)):
        major = i % 3 == 0
        d = .593 if major else .554
        x, y = d*cos(a), d*sin(a)
        r = .196 if major else .133
        m.turn(x, y, .715, [(0, r*1.31), (.16, r*1.29), (.23, r*1.51),
                             (.294, r*1.38), (.32, r*1.08), (.414, r)], STONE, 10)
        m.turn(x, y, 1.11, [(0, r), (6.22, .97*r)], SHAFT if major else STONE, 12)
        for level in (1.14, 3.75, 6.86, 7.206):
            m.turn(x, y, level, [(0, r), (.034, r*1.133), (.097, r*1.13), (.127, r)], TRIM, 10)
        m.turn(x, y, 7.30, [(0, r), (.245, r*1.22), (.43, r*1.61), (.49, r*1.58)], STONE, 10)
        for j in (-1, 0, 1):
            b = a+j*.79
            leaf(m, x+r*.84*cos(b), y+r*.84*sin(b), 7.36,
                 b, .395 if not j else .321, .099 if major else .077, TRIM if j else PEARL)
    m.turn(0, 0, 7.77, [(0, .96), (.077, .97), (.134, .892),
                         (.198, .99), (.319, 1.03), (.391, .97)], TRIM, 12, .047)
    for a in circle(24):
        m.turn(.94*cos(a), .94*sin(a), 7.94, [(0, .028), (.067, .074), (.166, .029)], STONE, 4)


def archivolt(m, x, spring, radius, rise, w, count, seed=71):
    """Bevelled voussoirs between the continuous rolls of a pointed arch."""
    rng = Random(seed)
    for side in (-1, 1):
        for i in range(count):
            rings = []
            for t in ((i+.013)/count, (i+.987)/count):
                ring = []
                for d, s in ((-.46, 0), (.75, 0), (1, .13),
                             (1, .87), (.75, 1.), (-.46, 1.)):
                    y, z = pointed(radius+w*s, rise+w*s, t)
                    ring.append((x+d*w*.51, side*y, spring+z))
                rings.append(ring)
            m.loft(rings, rng.choice(QUARRY))
    for d, s, r, mat in ((.34, -.038, .142, SHAFT), (.55, .08, .085, PEARL),
                         (.41, 1., .166, TRIM)):
        hood(m, x+w*d, radius+w*s, rise+w*s, spring, w*r, mat, count)


def roundel(m, x, y, z, r, mat, count=5):
    for ratio, lobes, d, width, colour in ((1., 0, 0., .116, mat),
                                            (.85, count, .027, .108, TRIM),
                                            (.24, 0, .044, .34, BRONZE)):
        m.rosette(x+d, y, z, r*ratio, lobes, colour, width, 24 if not lobes else 8*count)


def close_glass(m, start, n, back, mat):
    """Taper the hidden backs into the lead bed. Only the front needs a rim."""
    centre = len(m.p)
    m.p.append(back)
    for i in range(n):
        m.face((start+(i+1)%n, start+i, centre), mat)


def glass_flower(m, y, z, r, key):
    """A single closed disc of inset glass and lead with shared colour seams."""
    petals = (4, 5, 4, 6, 4)[key % 5]
    n = petals*4
    offset = pi/2 + (pi/4 if key%3 == 1 and petals == 4 else 0.)
    angles = [offset+t for t in circle(n)]
    rim = (AZURE, HONEY, TEAL, WINE, SKY)[key % 5]
    petal, core = ((TEAL, SKY), (AZURE, HONEY), (WINE, RUBY), (COBALT, TEAL),
                   (AZURE, SKY), (AZURE, WINE), (TEAL, IVORY))[key % 7]

    def ring(d, radius, amplitude, colours):
        start = len(m.p)
        for i, t in enumerate(angles):
            length = r*(radius + amplitude*cos(i*pi/2))
            m.p.append((d, y+length*cos(t), z+length*sin(t)))
        if not colours:
            return
        for i in range(n):
            a, b = start+i, start+(i+1)%n
            m.face((a-n, b-n, b, a), colours[i % len(colours)])

    # Build the back last to keep the concentric rings contiguous.
    start = len(m.p)
    ring(.153, 1., 0., ())
    ring(.153, .927, 0., (LEAD,))
    ring(.153, .849, 0., (rim, rim, COBALT, rim))
    ring(.153, .675, .138, (LEAD, INK, INK, LEAD))
    ring(.153, .604, .138, (LEAD,))
    ring(.153, .368, .179, (petal, AZURE, petal, petal))
    ring(.153, .213, 0., (core, petal, petal, core))
    ring(.159, .145, 0., (LEAD,))
    m.face(range(len(m.p)-n, len(m.p)), HONEY if key%3 else RUBY)
    close_glass(m, start, n, (.104, y, z), LEAD)


def lancet(m, y, sill, r, vertical, rise, variant):
    """Leaded quarries, alternating foliated medallions and a jewelled border."""
    spring = sill+vertical
    edge = [(r, sill)]
    for i in range(9):
        u, h = pointed(r, rise, i/8)
        edge.append((u, spring+h))
    inset = edge+[(-u, h) for u, h in edge[-2::-1]]
    relief(m, [(y+u, h) for u, h in inset], (.055, .105), LEAD)
    hood(m, .176, r, rise, spring, .072, STONE, bottom=sill)
    hood(m, .161, r*.9, rise*.88, spring, .034, TRIM, bottom=sill)
    # Narrow cuts in the two columns of quarries expose the lead bed.
    panels = max(2, round(vertical/1.42))
    rows = panels*3
    step = vertical/rows
    rng = Random(variant*71+round(sill*100))
    glass = (COBALT, AZURE, "57_36_94_124", "57_18_68_138", TEAL, COBALT,
             "57_29_50_129", INK, "57_40_106_160", "57_29_93_102")

    def piece(outline, colour):
        start, n = len(m.p), len(outline)
        m.p.extend((.131, y+u, h) for u, h in outline)
        m.face(range(start, start+n), colour)
        close_glass(m, start, n, (.104, y+sum(u for u, h in outline)/n,
                                  sum(h for u, h in outline)/n), LEAD)

    for k in range(rows):
        z = sill+k*step
        d = .354*r
        for s in (-1, 1):
            u = s*d
            piece([(u, z+.026), (u*1.932, z+.5*step),
                   (u, z+step-.026), (u*.068, z+.5*step)], rng.choice(glass))
            if k:
                piece([(1.973*u, z-.431*step), (1.104*u, z), (1.973*u, z+.431*step)],
                      WINE if (k+variant)%5 == 2 else rng.choice(glass))
            jewel = (HONEY, TEAL, WINE, SKY, COBALT, RUBY, IVORY, AZURE)
            piece([(u*2.27, z+.011), (u*2.47, z+.5*step),
                   (u*2.27, z+step-.011), (u*2.075, z+.5*step)], jewel[(k+variant)%8])
        if k:
            w = .452*step
            piece([(-d*.934, z), (0, z-w), (d*.934, z), (0, z+w)], rng.choice(glass))
        if k%3 == 0:
            m.tube([(.16, y+u, z) for u in (-r, r)], .026, LEAD, 4)
            glass_flower(m, y, z+1.5*step, min(.652*r, 1.162*step), k//3+variant*3)
    for s in (-1, 1):
        piece([(s*u*r, spring+h*rise) for u, h in
               ((.038, .018), (.73, .018), (.61, .39), (.035, .83))],
              (AZURE, TEAL, INK, COBALT)[(variant+s)%4])
    glass_flower(m, y, spring+rise*.307, r*.461, variant+4)


def lights(m, sill, spring, rise, r, n, variant=0):
    # A recessed pointed window with foil tracery over a rank of lancets.
    # Positive local X faces the nave. The back wall lies at X=0.
    shape = [(r, sill)]
    for i in range(13):
        y, h = pointed(r, rise, i/12)
        shape.append((y, spring+h))
    relief(m, shape+[(-u, h) for u, h in shape[-2::-1]], (-.05, .049), RECESS)
    span = (r-.103)*2/n
    for i in range(n):
        y = (i-(n-1)*.5)*span
        apex = spring+rise*(.74-.39*abs(y)/r)
        head = .76*span
        lancet(m, y, sill, span*.5-.065, apex-sill-head, head, variant+i)
        if i:
            m.turn(.191, y-span*.5, sill, [(0, .105), (apex-sill-head, .092)], BASALT, 8)
    archivolt(m, .235, spring, r, rise, .328, 12)
    for s in (-1, 1):
        y = s*(r+.16)
        m.tablet(.117, y, sill-.18, .36, .363, spring-sill+.19, STONE)
        m.turn(.32, y, sill-.072, [(0, .135), (.24, .122), (.31, .096),
                                   (spring-sill-.22, .096), (spring-sill-.06, .153),
                                   (spring-sill+.076, .137)], TRIM, 10)
    # The larger oculus and cusped side eyes are set in the dark spandrel.
    for y, h, radius in ((0., .74, .141), (-.51, .42, .089), (.51, .42, .089)):
        v, z = y*r, spring+rise*h
        a = radius*rise
        relief(m, [(v+a*cos(t), z+a*sin(t)) for t in circle(24)], (.122, .151),
               (TEAL if variant%2 else WINE) if y else SKY)
        roundel(m, .226, v, z, a, STONE, 4)
    m.tablet(.16, 0., sill-.18, .87, 2*r+.71, .204, TRIM, .045)
    m.tablet(.12, 0., sill-.312, .69, 2*r+.48, .139, STONE, .033)


def arcade(m):
    with place(m, 4., 7., angle=-pi/2):
        # Solid spandrels above a true opening, with rolls on both faces.
        for side in (-1, 1):
            for i in range(18):
                rings = []
                for t in (i/18, (i+1)/18):
                    y, h = pointed(3.44, 5.36, t)
                    rings.append([(d, side*y, v) for d, v in
                                  ((-.413, 8.06+h), (.413, 8.06+h), (.413, 14.54), (-.413, 14.54))])
                m.loft(rings, STONE)
            m.tablet(0., side*3.715, 8., .85, .57, 6.54, STONE)
            with place(m, 0., 0., angle=0. if side==1 else pi):
                archivolt(m, .474, 8.07, 3.313, 5.22, .56, 18)
                hood(m, .361, 3.245, 5.14, 8.07, .117, SHAFT, 22)
                hood(m, .219, 3.19, 5.085, 8.07, .069, PEARL, 22)
        hood(m, 0., 3.23, 5.117, 8.07, .19, STONE, 22)
        # The triforium sits in shadow behind a projecting sill. Jointed
        # colonnettes and a continuous gallery rail catch the light below.
        m.tablet(-.179, 0., 14.48, .75, 8., 17.88, STONE)
        m.tablet(.239, 0., 14.52, .169, 7.1, 3.46, RECESS)
        for z in (14.30, 17.895):
            m.tablet(.454, 0., z, .64, 8., .205, TRIM, .042)
            m.tablet(.39, 0., z-.237, .531, 8., .24, SHAFT)
            m.tube([(.672, y, z-.085) for y in (-4., 4.)], .088, STONE)
        for i in range(6):
            y = (i-2.5)*1.079
            with place(m, .47, y):
                hood(m, .035, .533, .935, 16.49, .096, TRIM, 8)
                for s in (-1, 1):
                    with place(m, 0., s*.237):
                        hood(m, -.041, .221, .412, 16.375, .048, STONE, 7, 14.44)
                m.rosette(.019, 0., 16.962, .163, 3, TRIM, .18, 21)
            m.tablet(.494, y, 14.57, .19, .987, .46, BASALT)
            for a in (-.227, .227):
                m.rosette(.608, y+a, 14.8, .187, 4, TRIM, .176, 16)
        for i in range(7):
            m.turn(.536, (i-3)*1.079, 14.47, [(0, .161), (.112, .161), (.201, .089),
                                            (1.792, .089), (1.93, .15), (2.02, .158)], STONE, 8)
        m.tablet(.56, 0., 15., .34, 6.69, .1, TRIM)
        with place(m, .196, 0.):
            lights(m, 18.59, 23.77, 3.69, 2.85, 4, 3)
        # A shaft bundle on the nave side carries each rib to the pier.
        for y in (-3.81, 3.81):
            m.turn(.666, y, 8., [(0, .192), (12.63, .192), (12.81, .251),
                                (13.21, .327), (13.42, .321)], SHAFT, 10)
            m.turn(.754, y*.928, 8., [(0, .113), (12.841, .113), (13.28, .19)], TRIM, 8)
            for h in (14.44, 17.86, 20.56, 21.22):
                m.turn(.666, y, h, [(0, .232), (.066, .268), (.159, .243)], STONE, 8)
            roundel(m, .486, y*.67, 12.79, .632, TRIM)


def vault(m, b, spring, rise, main):
    """Eight curved masonry webs meet at the diagonal ribs of a single bay.

    Each half-web rises from a corner. Its cross section spans from the
    diagonal to the wall rib, so the four crowns make a continuous ridge.
    """
    r = .235 if main else .163
    count = 16 if main else 12
    a = 4.
    top = spring+rise

    def profile(t):
        d, h = pointed(1., 1.36, t)
        return d, spring+rise*h/1.36

    for sx in (-1, 1):
        for sy in (-1, 1):
            def point(t, u, v):
                d, z = profile(t)
                return (4.+sx*a*(1.-u*(1.-d)), sy*b*(1.-v*(1.-d)), z)

            for u, v in ((1., 0.), (0., 1.)):
                rings = []
                for i in range(count+1):
                    t = max(.0007, i/count)
                    outer = point(t, u, v)
                    inner = point(t, 1., 1.)
                    rings.append([(x, y, z+dz) for (x, y, z), dz in
                                  ((outer, 0.), (inner, 0.), (inner, .39), (outer, .39))])
                m.loft(rings, QUARRY[(2*sy+sx+int(u)) % len(QUARRY)])
            # Roll and fillet on each diagonal. A secondary pair of ribs
            # fans out to meet the bosses along the ridge of the high vault.
            for u, v in ((1., 1.), (0., 1.), (1., 0.)):
                if u == 0. and sx > 0:
                    continue  # the adjacent bay has the shared transverse rib
                axis = (a*sx*u, b*sy*v, 0.)
                across = (-axis[1], axis[0], 0.)
                path = [point(i/count, u, v) for i in range(count+1)]
                m.tube(path, r*1.28, STONE, 8, axis=across)
                m.tube([(x, y, z-r*1.07) for x, y, z in path],
                       r*.61, TRIM, 7, axis=across)
            if main:
                for u, v in ((1., .54), (.46, 1.)):
                    path = [point(i/count, u, v) for i in range(count+1)]
                    m.tube(path, r*.49, TRIM, 6, axis=(-b*sy*v, a*sx*u, 0.))
    m.tube([(x, 0., top) for x in (0., 8.)], r*.86, STONE, 8, axis=(0, 1, 0))
    m.tube([(4., y, top) for y in (-b, b)], r*.86, STONE, 8)

    def boss(x, y, size):
        m.turn(x, y, top-.62*size, [(0, .178*size), (.145*size, .319*size),
                                    (.339*size, .433*size), (.77*size, .421*size)], BASALT, 12)
        m.turn(x, y, top-.661*size, [(0, .093*size), (.076*size, .164*size),
                                    (.152*size, .112*size)], GILT, 8)
        for t in circle(8):
            m.turn(x+.34*size*cos(t), y+.34*size*sin(t), top-.591*size,
                   [(0., .057*size), (.21*size, .151*size), (.47*size, .094*size)], TRIM, 6)

    boss(4., 0., 1.04 if main else .74)
    if main:
        for s in (-1, 1):
            boss(4.+s*2.16, 0., .592)
            boss(4., s*b*.46, .583)
        m.tube([(4.+a*2.16, d*b*.46, top-.12) for a,d in
                ((1,0),(0,1),(-1,0),(0,-1))], .114, TRIM, 6, True, (0,0,1))


def nave(m):
    vault(m, 7., 21.15, 10.44, True)


def aisle(m):
    with place(m, 4., 15., angle=-pi/2):
        m.tablet(-.185, 0., -.17, .385, 8., 14.25, BASALT)
        ashlar(m, .052, 0., 8., .04, 4.13, 2471)
        lights(m, 4.23, 8.21, 3.77, 2.92, 3)
        for z, depth in ((.03, .524), (.27, .476), (3.83, .49)):
            m.tablet(.156, 0., z, depth, 8., .214, STONE, .04)
        for s in (-1, 1):
            y = s*3.714
            m.tablet(.28, y, 0., .829, .57, 8.074, STONE)
            m.turn(.58, y, 0., [(0, .31), (.4, .31), (.54, .287), (.719, .16),
                                 (7.391, .16), (7.812, .301), (8.069, .31)], TRIM, 10)
            for h in (.38, .67, 3.79, 7.39, 7.889):
                m.turn(.58, y, h, [(0., .206), (.066, .256), (.133, .235)], BASALT, 8)
    with place(m, 0., 11.):
        vault(m, 4., 8.065, 5.6, False)


def wheel(m):
    """Sixteen petal wheel, leaded borders and a central eight-point star."""
    radius = 6.3
    relief(m, [(radius*cos(t), radius*sin(t)) for t in circle(96)], (-.18, .017), INK)

    def pane(outline, colour, depth=.07):
        relief(m, outline, (depth-.024, depth), colour)

    # Individual glass pieces leave narrow gaps of blue-black leading.
    # Alternating radial and circular breaks keep a continuous iron lattice.
    for i, a in enumerate(circle(16)):
        def local(u, v):
            return (cos(a)*u-sin(a)*v, sin(a)*u+cos(a)*v)

        def tile(shape, colour, depth=.07):
            pane([local(y, z) for y, z in shape], colour, depth)

        def fillet(shape, width, mat, depth=.233):
            m.tube([(depth, *local(y, z)) for y, z in shape], width, mat, 6)

        for s in (-1, 1):
            for k in range(10):
                b = 1.075+k*.498
                c = b+.463
                d = b+.258
                tile([(b, s*.019), (d, s*.087*d), (c, s*.019)],
                     (COBALT, SKY, RUBY, HONEY, AZURE, TEAL)[(i//2+k)%6])
                tile([(b, s*.04), (d, s*.094*d), (d, s*.18*d), (b, s*.18*b)],
                     AZURE if k%3 else WINE)
                tile([(c, s*.04), (d, s*.094*d), (d, s*.18*d), (c, s*.18*c)],
                     COBALT if k%2 else RUBY)
            # The paired stems spring from the innermost ring and fork
            # into an ogee which carries the outboard cinquefoils.
            fillet([(1.06, .206*s), (1.77, .29*s), (2.52, .48*s),
                    (3.23, .561*s), (3.51, .467*s), (3.751, .29*s),
                    (4.13, .187*s), (4.61, 0.)], .085, TRIM)
            fillet([(1.33, .05*s), (1.98, .158*s), (2.43, .339*s),
                    (3.04, .363*s), (3.63, 0.)], .044, SHAFT, .17)
            fillet([(3.37, .548*s), (3.93, .451*s), (4.18, .49*s),
                    (4.84, .929*s), (5.74, 1.143*s)], .082, STONE)
            tile([(1.52, .057*s), (2.32, .281*s), (2.87, .046*s)], SKY if i%2 else RUBY, .11)
            tile([(2.57, .064*s), (2.98, .296*s), (3.417, .037*s)], HONEY, .12)
            tile([(3.55, .04*s), (3.94, .236*s), (4.35, .04*s)], RUBY if i%2 else AZURE, .11)
        for j in range(3):
            a0 = (j+.028)*tau/48-tau/32
            a1 = (j+.972)*tau/48-tau/32
            tile([(r*cos(t), r*sin(t)) for r, t in ((5.87,a0),(6.198,a0),(6.198,a1),(5.87,a1))],
                 (RUBY, HONEY, SKY)[j], .113)
        y, z = local(5.082, 0.)
        for j, t in enumerate(circle(5)):
            d = a+t
            pane([(y+r*cos(d+p), z+r*sin(d+p)) for r,p in
                  ((.125,0), (.42,-.56), (.694,0), (.42,.56))], HONEY if i%2 else SKY, .121)
        m.rosette(.233, y, z, .775, 0, TRIM, .134, 32)
        m.rosette(.266, y, z, .691, 5, STONE, .091, 40)
        m.rosette(.212, y, z, .212, 0, LEAD, .138, 12)
        # A second colour in the interstice helps the foil read at distance.
        y, z = local(4.51, .87)
        m.rosette(.207, y, z, .292, 0, TRIM, .188, 16)
        pane([(y+.249*cos(t), z+.249*sin(t)) for t in circle(12)], WINE if i%2 else AZURE, .135)
    for i, a in enumerate(circle(8)):
        pane([(r*cos(a+t), r*sin(a+t)) for r, t in
              ((.15,0.), (.52,-.36), (1.057,0.), (.52,.36))], IVORY if i%2 else HONEY, .15)
    for r, d, w, mat in ((.248,.21,.042,GILT), (1.08,.184,.132,TRIM),
                         (1.251,.287,.065,BASALT), (5.838,.175,.067,TRIM),
                         (6.21,.213,.186,BASALT), (6.396,.341,.111,TRIM),
                         (6.72,.19,.216,STONE), (6.928,.311,.074,PEARL)):
        m.rosette(d, 0., 0., r, 0, mat, w/r, 36 if r<2. else 96)
    for i, a in enumerate(circle(64)):
        rings = []
        for t in (a, a+.975*tau/64):
            rings.append([(x, r*cos(t), r*sin(t)) for x,r in
                          ((-.21,6.29), (.198,6.29), (.263,6.38),
                           (.263,6.817), (.191,6.93), (-.21,6.93))])
        m.loft(rings, QUARRY[(7*i+3)%len(QUARRY)])


def portal(m, r, height, timber, crypt=False):
    """Two arched oak leaves with strap hinges, pintles and drop rings."""
    rise = r*1.35
    spring = height-rise
    circle_radius = (r*r+rise*rise)/(2*r)
    def crown(u):
        return spring+sqrt(max(0., circle_radius**2-(circle_radius-r+abs(u))**2))

    w = .253 if crypt else .473
    # A dark reveal keeps the joint between oak and stone visible in glancing light.
    shape = [(r, 0.)]
    for i in range(17):
        u, z = pointed(r, rise, i/16)
        shape.append((u, spring+z))
    relief(m, shape+[(-u, z) for u, z in shape[-2::-1]], (timber-.17, timber-.059), RECESS)
    archivolt(m, timber+.088, spring, r, rise, w, 18)
    if not crypt:
        archivolt(m, timber+.26, spring, r+w, rise+w, w*.69, 21)
        for i in range(19):
            y, z = pointed(r+.579, rise+.579, (i+.49)/19)
            for s in (-1, 1):
                m.loft([[(timber+d, s*y+a, spring+z+b) for a,b in
                         ((0,-u), (u,0), (0,u), (-u,0))]
                        for d,u in ((.391,.086), (.535,.026))], PEARL)
    else:
        hood(m, timber+.075, r+.297, rise+.302, spring, .029, BRONZE, 19, .02)
    for s in (-1, 1):
        for j in range(2 if crypt else 4):
            d = timber+.14+.038*j
            y = s*(r+.062+.206*j)
            m.turn(d, y, .0, [(0, .146), (.159, .148), (.292, .119),
                              (.338, .138), (.412, .094), (spring-.34, .094),
                              (spring-.216, .146), (spring-.074, .162),
                              (spring, .148)], STONE if j%2 else TRIM, 10)
        m.tablet(timber-.086, s*(r+.5*w), 0., .441, w, spring-.09, BASALT)
        m.tablet(timber+.097, s*(r+.5*w), spring-.125,
                 .474, w*(1.31 if crypt else 2.71), .139, TRIM)
        # Directionally mapped oak. The shoulder and the top are relieved
        # separately so the door leaves retain the true pointed silhouette.
        count = 6 if crypt else 9
        pitch = (r-.037)/count
        for i in range(count):
            u = .014+i*pitch
            v = u+pitch-.009
            top_u, top_v = crown(u)-.011, crown(v)-.011
            rings = []
            for x, inset in ((timber-.071, 0.), (timber-.01, 0.), (timber, .01)):
                rings.append([(x, s*y, z) for y,z in
                             ((u+inset,.038), (v-inset,.038),
                              (v-inset,top_v-inset), (u+inset,top_u-inset))])
            m.loft(rings, OAK[(i+int(2*s)+i//3)%len(OAK)])
        m.tablet(timber+.027, s*.065, .05, .061, .084, crown(.11)-.07, OAK[2])

        for z in (.263, spring*.6, spring-.26):
            m.tablet(timber+.065, s*(r-.127), z-.138, .128, .168, .274, IRON)
            m.turn(timber+.12, s*(r-.073), z-.162,
                   [(0, .046), (.032, .061), (.281, .062), (.325, .043)], BRONZE, 10)
            # Wrought branches curl away from the central strap. Hammered
            # studs stand proud of both the iron and the end of each scroll.
            m.loft([[(timber+x, s*y, z+h) for x,h in
                     ((.016,-a), (.077,-a), (.077,a), (.016,a))]
                    for y,a in ((r-.044,.078), (.76*r,.072), (.26*r,.039), (.136*r,.059))], IRON)
            for side in (-1, 1):
                m.tube([(timber+.058, s*r*y, z+side*r*h) for y,h in
                        ((.74,0.), (.61,.025), (.536,.09), (.483,.163),
                         (.41,.194), (.338,.173), (.329,.131), (.37,.113))],
                       [.047,.045,.038,.034,.031,.023,.021,.035], IRON, 7)
            for t in (.172, .427, .701, .823):
                m.tube([(timber+x, s*t*r, z) for x in (.068,.098,.113)],
                       [.032,.032,.016], BRONZE, 8, axis=(0,1,0))
        # Keep handles at hand height even on the larger west door.
        y = s*.237
        d = timber+.074
        m.rosette(d, y, 1.196, .152, 6, IRON, .23, 30)
        m.tube([(timber+x, y, 1.2) for x in (.024, .085, .141, .181)],
               [.122, .103, .057, .036], BRONZE, 10, axis=(0,1,0))
        m.tube([(timber+.165+.03*cos(t), y+.107*sin(t), 1.084+.119*cos(t))
                for t in circle(22)], .021, GILT, 7, True)
    if crypt:
        roundel(m, timber+.102, 0., 2.77, .361, BRONZE, 4)
        relief(m, [(0., 2.961), (.095, 2.77), (0., 2.579), (-.095, 2.77)],
               (timber+.154, timber+.181), "52_69_167_161")


def crypt(m):
    with place(m, 44., 15., angle=-pi/2):
        portal(m, 1.12, 3.65, .502, True)


def end_wall(m):
    # Thick end walls close off the apsidal chapels at the side of the nave.
    m.tablet(.071, 0., -.148, .591, 30., 33., BASALT)
    for s in (-1, 1):
        with place(m, .38, s*11.):
            ashlar(m, 0., 0., 8., 0., 3.279, 2813)
            lights(m, 3.336, 8.1, 3.631, 2.791, 3, 2)
        # Responds collect the terminal vault ribs against the end wall.
        for j in (-1, 0, 1):
            y = s*(6.97+j*.267)
            m.turn(.576, y, 7.997, [(0., .191), (12.68, .185), (12.91, .28),
                                   (13.116, .292), (13.397, .27)], STONE, 10)
    hood(m, .577, 6.68, 10.127, 21.18, .215, STONE, 28)
    hood(m, .681, 6.44, 9.856, 21.18, .102, TRIM, 28)
    for y in (-11., 11.):
        with place(m, .573, y, 8.065):
            hood(m, 0., 3.944, 5.571, 0., .201, STONE, 20)


def blind(m, y, base, span, stem, rise):
    """Blank recess under the main window with slender paired arches."""
    with place(m, .478, y, base):
        m.tablet(-.037, 0., 0., .155, span, stem+rise+.19, JOINT)
        hood(m, .156, span*.49, rise, stem, .116, STONE, 14, .0)
        for side in (-1, 1):
            with place(m, .066, side*span*.223):
                hood(m, 0., span*.205, rise*.554, stem-.18, .067, TRIM, 12, .016)
        roundel(m, .104, 0., stem+rise*.537, .148*span, TRIM)
        m.tablet(.051, 0., -.137, .592, span+.222, .177, TRIM)


def east(m):
    with place(m, 64., 0., angle=pi):
        end_wall(m)
        ashlar(m, .378, 0., 13.93, 0., 5.527, 598)
        for i in range(-2, 3):
            blind(m, i*2.51, 5.68, 2.39, 4.425, 1.953)
        for z, extent in ((.182,.659), (5.323,.849), (12.174,.902), (12.426,.687)):
            m.tablet(.41, 0., z, extent, 14.1, .229, TRIM)
        with place(m, .464, 0., 19.7):
            wheel(m)
        roundel(m, .477, 0., 28.121, 1.136, STONE, 6)


def narthex(m):
    end_wall(m)
    for s in (-1, 1):
        ashlar(m, .374, s*4.65, 4.473, 0., 5.634, 637)
        blind(m, s*4.659, 1.624, 2.335, 3.652, 1.882)
    for z in (7.431, 7.814, 18.15):
        m.tablet(.452, 0., z, .869, 13.91, .253, TRIM)
    portal(m, 1.77, 5.95, .466)
    for i in (-1, 0, 1):
        with place(m, .374, i*4.075):
            lights(m, 8.61, 13.915, 2.87, 1.616, 2, 4+i)
    with place(m, .374, 0.):
        lights(m, 18.71, 23.363, 5.673, 4.69, 6, 1)


def build():
    models = {}
    for suffix, sculpt in (("Pier", pier), ("Arcade", arcade), ("Aisle", aisle),
                           ("Vault", nave), ("East", east), ("Narthex", narthex),
                           ("CryptDoor", crypt)):
        m = Carving()
        sculpt(m)
        name = "ValeOrra"+suffix
        models[name] = [m.finish(name)]
    return models
