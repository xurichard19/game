"""St Orra's nave in metres. The west sill is (0, 0, 0), east is +X.

One barrel spans each 10 m bay except at the crossing (40–60 m). The arcade and
aisle share the bay origin and occupy +Y. Turn a second copy through 180°
at the far end of each bay. The pier has its own ground origin. The three
end and door pieces use the west sill as their common reference.
"""
from math import cos, sin, pi, sqrt, tau
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import place, relief, hood


JOINT = "54_114_100_82"
RECESS = "54_80_73_65"
BASALT = "58_129_109_89"
SHAFT = "58_161_147_129"
VEIN = "58_192_175_152"
STONE = "54_202_192_173"
TRIM = "54_218_207_184"
PEARL = "54_237_227_201"
QUARRY = (STONE, "54_193_183_161", "54_218_204_182", "54_184_172_158",
          "54_211_198_181", "54_202_191_165")
GILT = "59_186_139_68"
BRONZE = "59_114_88_57"
IRON = "34_55_52_51"
LEAD = "34_37_38_46"
OAK = ("33_90_57_35", "33_98_63_40", "33_78_49_31", "33_86_58_39")
AZURE = "57_54_87_129"
COBALT = "57_48_66_103"
INK = "57_31_41_67"
SKY = "57_116_142_161"
WINE = "57_99_47_39"
RUBY = "57_140_69_46"
HONEY = "57_182_141_77"
IVORY = "57_199_185_148"
TEAL = "57_51_107_108"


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
    """A cruciform marble-faced pier behind the giant order of pilasters."""
    m.tablet(0., 0., -.07, 2.86, 2.86, .486, PEARL, .079)
    m.tablet(0., 0., .392, 2.738, 2.77, .347, VEIN, .064)
    m.tablet(0., 0., .701, 2.834, 2.844, .186, TRIM, .043)
    m.tablet(0., 0., .85, 2.422, 2.42, 8.762, STONE, .049)
    for i in range(4):
        with place(m, 0., 0., angle=i*pi/2):
            m.tablet(1.206, 0., 1.177, .108, 1.779, 7.634, VEIN, .041)
            m.tablet(1.271, 0., 1.425, .059, 1.448, 7.115, SHAFT)
            for s in (-1, 1):
                m.tablet(1.308, .68*s, 1.498, .05, .054, 6.98, GILT)
                m.turn(1.186, .962*s, .827,
                       [(0, .221), (.213, .229), (.289, .249), (.361, .18),
                        (.409, .169), (7.87, .165), (7.912, .194),
                        (8.05, .228), (8.153, .247)], TRIM, 12)
            for h in (1.489, 8.452):
                m.tablet(1.307, 0., h, .05, 1.384, .063, GILT)
    for z, r, h, mat in ((8.96, 1.382, .243, TRIM), (9.19, 1.342, .262, VEIN),
                         (9.433, 1.492, .182, PEARL), (9.596, 1.53, .127, TRIM)):
        m.tablet(0., 0., z, 2*r, 2*r, h, mat, .043)


def pilaster(m, x, y):
    """Half of a paired fluted order, from the marble plinth to the entablature."""
    m.tablet(x-.147, y, .033, .732, 1.206, 22.724, VEIN, .051)
    for h, w, d, t, mat in ((0., 1.348, .861, .331, TRIM), (.314, 1.213, .751, 1.431, VEIN),
                             (1.711, 1.306, .843, .194, PEARL), (1.889, 1.05, .73, .207, TRIM),
                             (2.061, 1.145, .796, .167, TRIM), (2.209, 1., .673, 19.19, STONE),
                             (21.33, 1.055, .773, .153, TRIM), (21.47, 1.102, .738, .935, VEIN),
                             (22.387, 1.26, .877, .287, PEARL)):
        m.tablet(x, y, h, d, w, t, mat, .04)
    for i in range(-3, 4):
        m.turn(x+.349, y+i*.133, 2.295,
               [(0., .033), (.134, .049), (18.791, .049), (18.969, .026)], TRIM, 8)
    for s in (-1, 1):
        m.rosette(x+.493, y+s*.454, 22.249, .192, 0, TRIM, .37, 16)
        m.rosette(x+.549, y+s*.454, 22.249, .095, 0, GILT, .335, 12)
    for j in range(-3, 4):
        leaf(m, x+.319, y+j*.172, 21.507, j*.219,
             .75 if j%2 else .563, .126, PEARL if j%2 else TRIM)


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
    glass = ("57_171_176_169", "57_169_162_147", "57_166_173_176", "57_159_169_174",
             "57_179_179_158", "57_155_163_164", "57_144_156_164", "57_172_179_171")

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
                      HONEY if (k+variant)%8 == 2 else rng.choice(glass))
            jewel = (HONEY, SKY, IVORY, SKY, HONEY, SKY, IVORY, AZURE)
            piece([(u*2.27, z+.011), (u*2.47, z+.5*step),
                   (u*2.27, z+step-.011), (u*2.075, z+.5*step)], jewel[(k+variant)%8])
        if k:
            w = .452*step
            piece([(-d*.934, z), (0, z-w), (d*.934, z), (0, z+w)], rng.choice(glass))
        if k%3 == 0:
            m.tube([(.16, y+u, z) for u in (-r, r)], .026, LEAD, 4)
            glass_flower(m, y, z+1.5*step, min(.365*r, .726*step), k//3+variant*3)
    for s in (-1, 1):
        piece([(s*u*r, spring+h*rise) for u, h in
               ((.038, .018), (.73, .018), (.61, .39), (.035, .83))],
              rng.choice(glass))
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
        relief(m, [(v+a*cos(t), z+a*sin(t)) for t in circle(24)], (.122, .151), HONEY if y else IVORY)
        roundel(m, .226, v, z, a, STONE, 4)
    m.tablet(.16, 0., sill-.18, .87, 2*r+.71, .204, TRIM, .045)
    m.tablet(.12, 0., sill-.312, .69, 2*r+.48, .139, STONE, .033)


def cornice(m, z, width, face):
    for h, d, t, mat in ((0.,.236,.249,TRIM),(.216,.429,.218,PEARL),
                         (.396,.254,.632,VEIN),(.452,.276,.054,GILT),
                         (.932,.276,.043,GILT),(1.006,.421,.159,TRIM),
                         (1.129,.602,.233,STONE),(1.339,.774,.212,PEARL),
                         (1.522,.659,.158,TRIM)):
        m.tablet(face+d*.5-.081, 0., z+h, d+.18, width, t, mat, .036)
    n = round(width/.379)
    for i in range(n):
        m.tablet(face+.397, width*((i+.5)/n-.5), z+1.004,
                 .389, .197, .278, TRIM, .03)


def arcade(m):
    with place(m, 5., 9.5, angle=-pi/2):
        for s in (-1, 1):
            for i in range(16):
                rings = []
                for t in (i/16, (i+1)/16):
                    y, h = pointed(3.692, 3.692, t)
                    rings.append([(d, s*y, v) for d, v in
                                  ((-.822, 9.7+h), (.822, 9.7+h),
                                   (.822, 14.61), (-.822, 14.61))])
                m.loft(rings, STONE)
            m.tablet(0., s*4.334, 9.68, 1.82, 1.333, 4.95, STONE)
            with place(m, 0., 0., angle=0. if s==1 else pi):
                archivolt(m, .845, 9.709, 3.515, 3.515, .672, 16)
                hood(m, .689, 3.431, 3.431, 9.71, .143, TRIM, 19)
                hood(m, .432, 3.372, 3.372, 9.71, .077, GILT, 19)
        hood(m, 0., 3.428, 3.428, 9.71, .238, VEIN, 20)
        m.tablet(-.189, 0., 14.523, 1.015, 10., 20.55, STONE)
        m.tablet(.302, 0., 14.341, .836, 10., 2.072, VEIN)
        for h, d in ((14.169, .78), (14.414, .638), (16.129, .589)):
            m.tablet(.669, 0., h, d, 10., .251, TRIM, .027)
        for i in range(-2, 3):
            with place(m, .81, i*1.322):
                hood(m, 0., .564, .622, 15.272, .085, TRIM, 10, 14.726)
                roundel(m, -.025, 0., 15.325, .312, TRIM, 4)
        with place(m, .329, 0.):
            lights(m, 16.79, 20.037, 2.425, 3.146, 4, 3)
        for s in (-1, 1):
            pilaster(m, 1.182, 4.291*s)
        cornice(m, 22.631, 10., .881)
        m.tablet(.624, 0., 24.167, 1.278, 10., .389, VEIN)


def side_vault(m):
    """Four groins spring from the responds to meet the nave arcade."""
    def profile(t):
        d, h = pointed(1., 1., t)
        return d, 9.7+4.75*h

    for sx in (-1, 1):
        for sy in (-1, 1):
            def point(t, u, v):
                d, z = profile(t)
                return (5.+sx*5.*(1.-u*(1.-d)), sy*4.75*(1.-v*(1.-d)), z)

            for u, v in ((1., 0.), (0., 1.)):
                rings = []
                for i in range(15):
                    t = max(.001, i/14)
                    outer = point(t, u, v)
                    inner = point(t, 1., 1.)
                    rings.append([(x, y, z+dz) for (x, y, z), dz in
                                  ((outer, 0.), (inner, 0.), (inner, .39), (outer, .39))])
                m.loft(rings, QUARRY[(2*sy+sx+int(u)) % len(QUARRY)])
            for u, v in ((1., 1.), (0., 1.), (1., 0.)):
                if u == 0. and sx > 0:
                    continue
                across = (-4.75*sy*v, 5.*sx*u, 0.)
                path = [point(i/14, u, v) for i in range(15)]
                m.tube(path, .211, STONE, 8, axis=across)
                m.tube([(x, y, z-.208) for x, y, z in path], .087, TRIM, 7, axis=across)
    m.turn(5., 0., 13.929, [(0., .178), (.089, .244), (.264, .381), (.583, .559)], GILT, 16, .25)


def dado(m, centre, width):
    ashlar(m, .052, centre, width, .04, 4.137, 2471)
    n = max(1, round(width/2.))
    for i in range(n):
        y = centre+width*((i+.5)/n-.5)
        m.tablet(.143, y, .621, .101, width/n-.124, 3.082, VEIN, .031)
        m.tablet(.204, y, .743, .062, width/n-.33, 2.841, SHAFT)
    for z, depth in ((.03, .524), (.27, .476), (3.83, .49)):
        m.tablet(.156, centre, z, depth, width, .214, STONE, .04)


def aisle(m):
    with place(m, 5., 19., angle=-pi/2):
        m.tablet(-.185, 0., -.17, .385, 10., 15.27, STONE)
        dado(m, 0., 10.)
        lights(m, 4.39, 9.28, 3.815, 3.63, 4)
        for s in (-1, 1):
            y = s*4.583
            m.tablet(.28, y, 0., .829, .818, 9.704, VEIN)
            m.turn(.58, y, 0., [(0, .387), (.436, .383), (.568, .399), (.739, .228),
                                 (8.941, .228), (9.23, .366), (9.72, .381)], TRIM, 12)
            for h in (.38, .67, 3.79, 8.921, 9.487):
                m.turn(.58, y, h, [(0., .284), (.066, .318), (.185, .312)], VEIN, 12)
    with place(m, 0., 14.25):
        side_vault(m)


def coffer(m, project, size, ornament):
    """Deep recessed panels. Project each nested edge onto its own vault."""
    for start, end, mat in ((0., .098, PEARL), (.092, .169, GILT),
                            (.155, .264, TRIM), (.247, .313, VEIN)):
        rings = []
        for u, v in ((-1,-1), (1,-1), (1,1), (-1,1)):
            rings.append([project(u*(1.-d), v*(1.-d), h*size)
                          for d,h in ((start,-.07), (start,.105-start*.22),
                                      (end,.075-end*.324), (end,-.078))])
        m.loft(rings, mat, True)
    if ornament:
        petals = 8 if ornament == 2 else 6
        rings = []
        for depth, radius, fold in ((-.049,.236,.11), (.046,.374,.5),
                                    (.123,.311,.54), (.174,.087,.06)):
            rings.append([project(radius*cos(t)*(1.-fold*(i%2)),
                                  radius*sin(t)*(1.-fold*(i%2)), depth*size)
                          for i,t in enumerate(circle(petals*2))])
        m.loft(rings, GILT)


def nave(m):
    def shell(x, t, drop):
        return (x, (9.5-drop)*cos(t), 24.5+(9.5-drop)*sin(t))

    def band(x, width, top, bottom, mat):
        rings = []
        for i in range(55):
            rings.append([shell(x+du*width, i*pi/54, v)
                          for du,v in ((-.5,top),(.5,top),(.5,bottom),
                                       (.414,bottom+.048),(-.414,bottom+.048),(-.5,bottom))])
        m.loft(rings, mat)
    band(5., 10., -.576, -.136, STONE)
    for x in (0., 10.):
        # Half arches on both ends preserve the junction with the crossing.
        s = 1 if not x else -1
        band(x+.184*s, .368, -.247, .489, TRIM)
        band(x+.231*s, .093, .454, .572, GILT)
        band(x+.414*s, .147, -.201, .281, PEARL)
    for i in range(3):
        centre = 2.+i*3.
        for j in range(9):
            angle = (j+.5)*pi/9

            def tile(u, v, d):
                return shell(centre+1.513*u, angle+pi/18*v, d+.019)

            coffer(m, tile, 2.882, 2 if i==1 else 1)


def dome(m):
    """Spherical pendentives rise from a 20 by 19 metre crossing to a drum."""
    from math import acos, atan2

    diagonal = sqrt(10.**2+9.5**2)
    bottom = 24.5+sqrt(diagonal**2-9.15**2)

    def polar(t, r, z):
        return (10.+r*cos(t), r*sin(t), z)

    def mould(profile, mat, count=80):
        m.loft([[polar(t, r, z) for r,z in profile] for t in circle(count)], mat, True)

    def belt(r, z, h, mat):
        mould([(r+.77,z), (r+.066,z), (r,z+h*.289),
               (r,z+h*.791), (r+.046,z+h), (r+.77,z+h)], mat)

    for sx in (-1,1):
        for sy in (-1,1):
            corner = atan2(9.5, 10.)
            for lo, hi in ((0., corner), (corner, pi/2)):
                for i in range(10):
                    rings = []
                    for j in range(13):
                        edge = []
                        for k in (i, i+1):
                            a = lo+(hi-lo)*k/10
                            t = atan2(sy*sin(a), sx*cos(a))
                            limit = min(10./max(.001,cos(a)),9.5/max(.001,sin(a)))
                            start = acos(min(limit/diagonal, 1.))
                            phi = start+(acos(9.15/diagonal)-start)*j/12
                            edge.append(polar(t, diagonal*cos(phi), 24.5+diagonal*sin(phi)))
                        rings.append(edge+[(x,y,z+.373) for x,y,z in reversed(edge)])
                    m.loft(rings, STONE)
            # Incised vault ribs sweep from each spring to the base of the drum.
            for offset in (0., -.064, .064):
                t = atan2(sy*9.5, sx*10.)+offset
                limit = min(10./abs(cos(t)), 9.5/abs(sin(t)))
                a = acos(min(limit/diagonal, 1.))
                path = [polar(t, diagonal*cos(p), 24.5+diagonal*sin(p))
                        for p in (a+(acos(9.15/diagonal)-a)*j/15 for j in range(16))]
                m.tube(path, .107 if offset else .217, GILT if offset else TRIM,
                       8, axis=(-sin(t),cos(t),0.))

    for s in (-1,1):
        with place(m, 10.+s*10., 0., 24.5):
            hood(m, -s*.171, 9.41, 9.41, 0., .318, TRIM, 28)
            hood(m, -s*.48, 9.41, 9.41, 0., .072, GILT, 28)
        with place(m, 10., s*9.5, 24.5, angle=pi/2):
            hood(m, -s*.32, 9.893, 9.893, 0., .336, TRIM, 28)
    belt(8.703, bottom-.481, .426, TRIM)
    belt(8.628, bottom-.204, .117, GILT)
    belt(8.552, bottom-.141, .384, PEARL)

    # A solid spandrel separates the spring of the cap from the glazed drum.
    # The panes sit between radial masonry piers rather than in front of a wall.
    for i,t in enumerate(circle(16)):
        x, y, z = polar(t, 8.806, bottom+.012)
        with place(m, x, y, z, t+pi):
            m.tablet(-.278, 1.671, -.115, 1.11, 1.216, 3.997, STONE, .077)
            m.tablet(-.522, 0., 2.792, .943, 3.647, 1.326, STONE)
            m.tablet(-.475, 0., 1.977, .854, 2.681, 1.148, STONE)
            for s in (-1,1):
                m.turn(.193, s*1.352, .127, [(0,.273),(.22,.252),(.316,.168),
                                              (3.152,.168),(3.38,.297),(3.67,.318)], TRIM, 10)
            relief(m, [(1.111,.114)]+[(1.111*cos(p),2.07+1.111*sin(p))
                   for p in (pi*j/14 for j in range(15))]+[(-1.111,.114)],
                   (-.411,.053), "57_223_214_187" if i%2 else "57_195_210_214")
            hood(m, .244, 1.107, 1.107, 2.07, .138, TRIM, 14, .128)
            for u in (-.721, -.357, 0., .357, .721):
                m.tube([(.111,u,v) for v in (.11, 2.07+sqrt(1.216-u*u))], .028, LEAD, 4)
            for h in (.721,1.378,2.037,2.662):
                m.tube([(.111,u,h) for u in (-1.089,1.089)], .027, LEAD, 4)
    belt(8.369, 38.267, .352, TRIM)
    belt(8.286, 38.378, .093, GILT)

    def cap(t, p, drop):
        return polar(t, (8.529-drop)*cos(p),38.495+(8.625-drop)*sin(p))

    angle = 1.396
    m.loft([[cap(t, p, d) for d in (-.012,-.51) for p in
             ([(angle*j/24) for j in range(25)] if d==-.012 else
              [(angle*j/24) for j in range(24,-1,-1)])] for t in circle(80)], STONE, True)
    for i,t in enumerate(circle(16)):
        m.tube([cap(t+pi/16, angle*j/24, .059) for j in range(25)], .168,
               PEARL, 8, axis=(-sin(t+pi/16),cos(t+pi/16),0.))
        for j in range(5):
            def cell(u, v, d):
                return cap(t+.959*u*pi/16, angle*(j+.5+.499*v)/5, d)
            coffer(m, cell, 2.11-.193*j, 1 if j<4 else 0)
    belt(1.283, 46.681, .531, TRIM)
    belt(1.199, 46.709, .191, GILT)
    m.turn(10., 0., 47.137, [(0.,1.467),(.511,1.07)], "57_246_224_167", 32)
    for t in circle(16):
        m.tube([polar(t,r,47.12) for r in (.167,1.251)], .036, GILT, 5, axis=(0,0,1))
    m.turn(10., 0., 46.938, [(0.,.154),(.217,.287)], GILT, 12)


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
    with place(m, 55., 19., angle=-pi/2):
        portal(m, 1.12, 3.65, .502, True)


def end_wall(m):
    m.tablet(.071, 0., -.148, .591, 38., 35.297, STONE)
    for s in (-1, 1):
        with place(m, .38, s*14.25):
            dado(m, 0., 9.49)
            lights(m, 4.39, 9.28, 3.815, 3.63, 4, 2)
            hood(m, .4, 4.664, 4.664, 9.7, .25, TRIM, 20)
        pilaster(m, 1.087, s*8.829)
    hood(m, .618, 9.15, 9.15, 24.5, .371, TRIM, 32)
    hood(m, .927, 8.994, 8.994, 24.5, .106, GILT, 32)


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
    with place(m, 80., 0., angle=pi):
        end_wall(m)
        ashlar(m, .378, 0., 17.5, 0., 5.527, 598)
        for i in range(-2, 3):
            blind(m, i*3.123, 5.68, 2.885, 3.91, 1.934)
        cornice(m, 11.381, 17.524, .353)
        with place(m, .464, 0., 20.7, scale=1.092):
            wheel(m)
        roundel(m, .477, 0., 30.111, 1.216, GILT, 6)


def narthex(m):
    end_wall(m)
    for s in (-1, 1):
        ashlar(m, .374, s*5.411, 6.026, 0., 5.634, 637)
        blind(m, s*5.28, 1.624, 3.693, 3.652, 1.882)
    for z in (7.431, 7.814, 18.15):
        m.tablet(.452, 0., z, .869, 17.51, .253, TRIM)
    portal(m, 1.77, 5.95, .466)
    for i in (-1, 0, 1):
        with place(m, .374, i*5.156):
            lights(m, 8.61, 13.915, 2.87, 2.106, 2, 4+i)
    with place(m, .374, 0.):
        lights(m, 18.71, 24.357, 6.019, 5.97, 6, 1)


def build():
    models = {}
    for suffix, sculpt in (("Pier", pier), ("Arcade", arcade), ("Aisle", aisle),
                           ("Vault", nave), ("Dome", dome), ("East", east), ("Narthex", narthex),
                           ("CryptDoor", crypt)):
        m = Carving()
        sculpt(m)
        name = "ValeOrra"+suffix
        models[name] = [m.finish(name)]
    return models
