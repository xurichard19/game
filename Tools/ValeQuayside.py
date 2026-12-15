"""Small repairs, trades and fishery fittings for the closes and the River Vale.

The hanging pieces use the fixing point on the masonry as their origin.
The counter sits at the sill's foot. All face outwards along local +X.
"""
from math import cos, pi, sin, tau
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
from ValeHouses import BLACK, IRON, OAK, PATINA, SALVAGE, WOOD
from ValeTrade import axle

HEMP = "36_164_134_93"
TWINE = "36_117_100_74"
TAR = "36_76_69_54"
RUST = "34_99_74_56"


def rivet(m, x, y, z, r=.023):
    m.tube([(x-.018, y, z), (x, y, z), (x+.009, y, z)],
           [r, r, .57*r], RUST, 7, axis=(0, 1, 0))


def herring(m):
    """A lifted seine drying on a bowed timber spar. The two families of
    twine meet at a common grid of knots, pulled down by a weighted footrope.
    """
    rng = Random(1761)
    for s in (-1, 1):
        y = 1.59*s
        m.tablet(.036, y, -.31, .158, .149, .458, BLACK)
        for h in (-.257, .096):
            rivet(m, .129, y, h)
        m.tube([(.063, y, -.07), (.548, y, -.07), (.616, y, -.039),
                (.637, y, .083)], .029, IRON, 7, axis=(0, 1, 0))
        m.tube([(.111, y, -.24), (.466, y, -.073)], .024, PATINA, 6, axis=(0, 1, 0))
        for i in range(4):
            axle(m, .55, y+s*(.084+.026*i), -.004,
                 [(-.014, .065), (0, .075), (.014, .062)], TWINE, 8)
    m.tube([(.55, -1.827, .004), (.557, -.71, -.044), (.536, .52, -.049),
            (.548, 1.82, .011)], [.062, .061, .059, .05], OAK, 10)

    cols, rows = 24, 17

    def knot(i, j):
        t, h = i/cols, j/rows
        # Three untensioned pockets. The loose right corner hangs lower.
        fall = .084*(1.-cos(6*pi*t))+.04*sin(2*pi*t)
        belly = sin(pi*h)
        x = .6-.186*belly+.078*sin(8*pi*t+2*h)*(.2+belly)
        y = (t-.5)*(2.99-.39*h)+.083*belly*sin(10*t)+.093*h
        z = -.135-fall-h*(1.04+.61*t+.246*sin(pi*t))
        return x, y, z

    for side in (-1, 1):
        for start in range(-rows, cols+1, 2):
            strand = [knot(i if side > 0 else cols-i, j)
                      for j in range(rows+1) for i in (j+start,) if 0 <= i <= cols]
            if len(strand) > 1:
                m.tube(strand, rng.uniform(.008, .013), rng.choice((TAR, TWINE, TWINE)), 4)
    for i in (0, cols):
        m.tube([knot(i, j) for j in range(rows+1)], .018, TWINE, 5)
    for j in (0, rows):
        m.tube([knot(i, j) for i in range(cols+1)], .023, TWINE if j else HEMP, 6)
    for i in range(0, cols+1, 8):
        x, y, z = knot(i, 0)
        top = .072-.047*sin(i*pi/cols)
        m.tube([(x, y, z-.024), (.631, y, top-.064), (.571, y, top),
                (.482, y, top-.044), (.47, y, top-.123), (x, y, z)], .017, HEMP, 6,
               axis=(0, 1, 0))
    for i in range(1, cols, 2):
        x, y, z = knot(i, 0)
        # Cork floats and dark perforated stone sinkers.
        axle(m, x, y, z, [(-.079, .042), (-.05, .067), (.053, .066), (.075, .039)],
             rng.choice(("33_178_132_82", "33_134_94_61")), 8)
        x, y, z = knot(i, rows)
        m.tube([(x, y+.051*cos(a), z-.044+.055*sin(a)) for a in circle(8)],
               .021, "32_88_87_77", 5, True)
    for i in (2, 7, 8, 19, 21, 23):
        x, y, z = knot(i, rows)
        m.tube([(x, y, z), (x, y-.017, z-.115), (x+.03, y+.024, z-rng.uniform(.16, .25))],
               [.011, .009, .004], TWINE, 4)


def fender(m):
    """A knotted fender hung from a forged eye. Six right- and six
    left-handed turns wrap the dark core, their radii alternating at crossings.
    """
    m.tablet(.045, 0, -.178, .162, .201, .41, IRON)
    for z in (-.14, .19):
        rivet(m, .133, 0, z, .031)
    m.tube([(.167+.102*cos(a), 0, .091*sin(a)) for a in circle(16)],
           .027, RUST, 7, True, (0, 1, 0))
    m.tube([(.261+.042*cos(a), .072*cos(a), -.151+.203*sin(a)) for a in circle(18)],
           .03, TWINE, 8, True)
    x = .265
    m.turn(x, 0, -1.235, [(0, .055), (.132, .144), (.726, .143), (.9, .061)], TAR, 11)
    rng = Random(830)
    for s in (-1, 1):
        for j, a in enumerate(circle(6)):
            path = []
            tracer = []
            for i in range(33):
                t = i/32
                angle = a+s*pi*t
                r = .085+.071*min(1., 5*t, 5*(1-t))+.019*s*cos(6*pi*t)
                r += .006*sin(7*a+19*t)+.004*cos(26*t)
                y = r*sin(angle)
                z = -.35-.882*t
                path.append((x+r*cos(angle), y, z))
                # One fine yarn pulled proud of the plait. Fray the lower
                # turns where the boat chafes against the landing.
                h = tau*6*t+a
                u, v = (r+.043*cos(h)), .035*sin(h)
                tracer.append((x+u*cos(angle)-v*sin(angle), u*sin(angle)+v*cos(angle), z))
                if t > .53 and rng.random() < .205:
                    xx, yy, zz = path[-1]
                    m.tube([(xx, yy, zz), (xx+.07*cos(angle), yy+.07*sin(angle), zz-.026),
                            (xx+.08*cos(angle), yy+.09*sin(angle), zz-rng.uniform(.04, .117))],
                           [.007, .004, .002], TWINE, 4)
            m.tube(path, .044, ("36_87_71_51", "36_124_101_75", "36_112_92_65")[j%3], 6)
            m.tube(tracer, .008, TAR if j%2 else TWINE, 4)
    for h in (-.27, -1.218):
        for i in range(3):
            m.tube([(x+.111*cos(a), .111*sin(a), h-i*.034) for a in circle(13)],
                   .021, TWINE, 6, True, (0, 0, 1))
    for a in circle(9):
        m.tube([(x+.073*cos(a), .073*sin(a), -1.251),
                (x+.084*cos(a), .084*sin(a), -1.338),
                (x+.124*cos(a), .124*sin(a), -1.403+.037*sin(5*a))],
               [.031, .024, .012], TWINE, 5)


def shutters(m):
    """Repair on an exposed gable. Origin at one side casement's sill.
    Each leaf has its own opening angle, nail heads and strap hinges.
    """
    rng = Random(1459)
    for s in (-1, 1):
        y = s*.553
        m.tablet(.109, y, -.068, .205, .13, 1.59, BLACK)
        m.tablet(.121, y, 1.016, .25, .141, .478, WOOD[1])
        m.tube([(.195, y, 1.091), (.677, y, 1.417)], .057, OAK, 6, axis=(0, 1, 0))
        for z in (.131, 1.058):
            m.turn(.225, y, z, [(0, .035), (.146, .035), (.163, .052), (.173, .044)], RUST, 8)
        with place(m, .228, y, 0, -s*(.358 if s > 0 else 1.083)):
            for j in range(4):
                u = s*(.065+.113*j)
                m.tablet(.014, u, rng.uniform(-.018, .018), .066, .109,
                         rng.uniform(1.294, 1.354), rng.choice(SALVAGE), .01)
            for z in (.179, 1.109):
                m.tablet(.056, .219*s, z, .03, .442, .069, IRON, .008)
                for u in (.071, .362):
                    rivet(m, .081, s*u, z+.034, .016)
            m.tube([(-.034, s*.057, .209), (-.034, s*.407, 1.133)], .049, OAK, 5)
    m.tablet(.43, 0, 1.385, .631, 1.47, .092, OAK)
    # Wet slate offcuts bed over a shallow pitch, with a projecting drip edge.
    for j in range(4):
        d = .679-.211*j
        for i in range(6):
            u = -.709+.283*i
            x = d+rng.uniform(-.018, .018)
            z = 1.479+.092*j
            m.loft([[(x+p, u+t, z+h-.389*p) for p, h in
                     ((-.16, 0), (.14, 0), (.148, .021), (.135, .048), (-.16, .039))]
                    for t in (-.139, .139)], rng.choice(("46_80_85_89", "46_69_71_79")))


def counter(m):
    """The herb seller's counter. A torn oxblood valance above the pair of
    leaded lights and a shallow draining shelf, bolted to the lower jambs.
    """
    rng = Random(8411)
    for s in (-1, 1):
        y = s*1.046
        m.tablet(.237, y, .018, .28, .119, .727, OAK)
        m.tablet(.183, y, 2.306, .326, .104, .811, BLACK)
        for z in (.289, 2.495):
            a, b = (.801, .71) if z < 1 else (1.322, 2.932)
            m.tube([(.298, y, z), (a, y, b)], .061, OAK, 7, axis=(0, 1, 0))
            rivet(m, .394, y, z+.04)
        m.tube([(.182, y, 3.085), (1.402, y, 2.917)], .062, OAK, 7, axis=(0, 1, 0))
        m.tablet(.573, y, .593, .76, .114, .12, BLACK)
    for i in range(4):
        m.tablet(.377+.186*i, 0, .709, .181, 2.355, .069, WOOD[i], .008)
    m.tablet(.987, 0, .71, .051, 2.409, .125, BLACK)
    m.tube([(1.384, -1.31, 2.93), (1.384, 1.31, 2.93)], .054, OAK, 9)
    for j, col in enumerate(("44_87_54_42", "44_103_65_46", "44_87_58_46", "44_94_58_44")):
        ribs = []
        for i in range(27):
            u = (j+i/26)*.601-1.202
            drop = .115*max(0, 1-u*u)
            crease = .046*sin(u*24)+.031*sin(42*u)
            end = 2.692-drop+.51*crease-.048*cos(8*u)+.008*sin(107*u)
            cloth = [(.141, 3.189), (.624, 3.117-drop+.3*crease), (1.191, 3.015-drop*.6+.4*crease),
                     (1.4, 3.013), (1.478, 2.932), (1.473+.52*crease, .57*end+1.252),
                     (1.465+crease, end)]
            lining = [(x-(.019 if k > 3 else 0), z-(.017 if k < 5 else 0))
                      for k, (x, z) in enumerate(cloth)]
            ribs.append([(x, u, z) for x, z in cloth+lining[::-1]])
        m.loft(ribs, col)
        for h in (.019, .048):
            m.tube([(r[6][0]+.006, r[6][1], r[6][2]+h) for r in ribs], .007, TWINE, 5, axis=(0, 0, 1))
        for rib in rng.sample(ribs, 14):
            x, y, z = rib[6]
            m.tube([(x, y, z+.007), (x-.006, y-.006, z-.016),
                    (x+.008, y+.004, z-rng.uniform(.025, .073))], [.005, .004, .002], col, 4)
    # Glazed pots of different sizes, with raised feet, lips and slip bands.
    for i, (x, u, k) in enumerate(((.669, -.84, .81), (.702, -.537, .53), (.578, .672, 1.07),
                                    (.793, .326, .63), (.86, -.218, .49))):
        with place(m, x, u, .778, scale=k):
            m.turn(0, 0, 0, [(0, .134), (.031, .152), (.055, .138), (.127, .179),
                   (.244, .196), (.347, .157), (.374, .109), (.447, .112), (.457, .138),
                   (.483, .138), (.492, .114), (.482, .089), (.42, .087), (.405, .055)],
                   ("35_82_88_62", "40_135_88_61", "35_66_77_71")[i%3], 22)
            for z, r in ((.216, .197), (.269, .19), (.286, .183)):
                m.turn(0, 0, z, [(0, r), (.009, r)], "35_143_109_68", 22)
            if i in (0, 2):
                with place(m, 0, 0, angle=.37 if i else -.6):
                    m.tube([(x, 0, z) for x, z in ((.098,.401), (.178,.447), (.246,.434),
                            (.289,.383), (.276,.315), (.248,.247), (.173,.189))],
                           .024, "35_72_72_47", 8, axis=(0, 1, 0))
            m.turn(0, 0, .422, [(0, .099), (.103, .119), (.119, .102)], WOOD[0], 10)
    m.tube([(.712, -.836, 2.579), (.706, 0, 2.547), (.721, .836, 2.579)], .019, IRON, 7)
    for s in (-1, 1):
        m.tube([(.713, s*.79, 2.572), (.715, s*.79, 3.041)], .019, IRON, 6)
    for u in (-.667, -.498, -.226, .324, .608):
        z = rng.uniform(2.19, 2.393)
        m.tube([(.721, u, 2.574), (.729, u, z-.041)], .009, TWINE, 5)
        m.tube([(.72+.029*cos(a),u,2.561+.029*sin(a)) for a in circle(9)], .008, TWINE, 4,
               True, (0, 1, 0))
        for a in circle(8):
            r, h = rng.uniform(.043, .106), rng.uniform(.237, .421)
            def stem(t):
                return .726+r*t*cos(a), u+r*t*sin(a), z-h*t
            m.tube([stem(t) for t in (-.23, 0, .48, 1.)], [.006,.007,.004,.002], TWINE, 4)
            for t in (.16,.38,.58,.81):
                x, y, p = stem(t)
                angle = a+t*8
                length = rng.uniform(.073, .154)
                leaf = rng.choice(("30_92_102_57", "30_87_94_51", "30_154_133_83", "30_110_109_77"))
                m.loft([[(x+length*(l*cos(angle)-d*sin(angle)), y+length*(l*sin(angle)+d*cos(angle)),
                          p-length*fall+height) for d, height in ((-w,0), (0,.006), (w,0), (0,-.004))]
                        for l, fall, w in ((0,0,.011), (.38,.34,.139), (.48,1.09,.018))], leaf)
        m.turn(.729, u, z, [(0, .03), (.028, .035)], TWINE, 8)


def pulley_line(m):
    """Paired pulley blocks on two facing beam ends, ten metres apart.
    The folded hems use the same loose-thread wind pass as the dyer's yard.
    """
    def sweep(y):
        return -.326*(1.-(y/4.69)**2)

    for s in (-1, 1):
        # Cheeks run back through the masonry so a slightly oblique tie
        # still has solid bearing at both ends.
        m.tablet(0, 5*s, -.159, .297, .28, .442, BLACK)
        m.tablet(0, 4.865*s, -.119, .237, .056, .384, RUST)
        for u in (-.078, .078):
            m.tablet(u, 4.805*s, -.067, .05, .432, .129, IRON, .009)
        for h in (-.058, .199):
            m.tube([(0, 4.857*s, h), (0, 4.792*s, h)], .035, IRON, 7)
        m.tube([(-.136, 4.69*s, 0), (.136, 4.69*s, 0)], .031, PATINA, 7, axis=(0, 1, 0))
        m.loft([[(x, 4.69*s+r*cos(a), r*sin(a)) for a in circle(14)]
                for x, r in ((-.054,.118),(-.031,.118),(-.021,.087),
                             (.021,.087),(.031,.118),(.054,.118))], WOOD[3])
        m.tube([(0, s*(4.69+.107*sin(a*pi/10)), .107*cos(a*pi/10))
                for a in range(11)], .018, TWINE, 6)
    for h, tension in ((.107, .47), (-.107, 1.)):
        m.tube([(0, y, h+tension*sweep(y)) for i in range(-23,24) for y in (4.69*i/23,)],
               .018, TWINE, 6)

    linen = "50_168_149_119"
    rust = "50_126_55_40"
    teal = "50_66_86_82"
    flax = "50_151_117_76"
    for k, (lo, hi, length, cloth, trim) in enumerate((
            (-3.88, -3.17, .84, teal, flax), (-2.97, -1.45, 1.229, rust, flax),
            (-.66, .247, .73, linen, rust), (1.783, 3.15, .971, flax, teal),
            (3.4, 3.94, .76, rust, linen))):
        rows = []
        n = int(14*(hi-lo))
        for j in range(n+1):
            t = j/n
            y = lo+(hi-lo)*t
            top = sweep(y)-.107
            drop = length*(.911+.112*sin(pi*t)+.073*t*cos(k*17))+.029*sin(16*t)
            section = [(-.083, -.272), (-.049, -.054), (-.033, .021),
                       (0., .036), (.04, .016)]
            for v in (.08, .25, .49, .702, .86, .89, .937, .967, 1.):
                twist = sin(24*t+v*2+k)+.48*sin(38*t-4*v)
                lean = (.12*sin(pi*v)+.091*v)*sin(pi*t)+.087*v*cos(3*k)
                section.append((.041+lean+twist*(.012+.052*v), -drop*v-.022*v*twist))
            inner = [(x+(.011 if i < 3 else -.011), z-(.012 if 1 < i < 5 else 0))
                     for i, (x, z) in enumerate(section)]
            rows.append([(x, y+.019*z*sin(11*t+k), top+z)
                         for x, z in section+inner[::-1]])
        begin = len(m.faces)
        m.loft(rows, cloth)
        if trim not in m.materials:
            m.materials.append(trim)
        size = len(rows[0])
        for i in range(n):
            for j in (9, 11, size-11, size-13):
                m.paint[begin+i*size+j] = m.materials.index(trim)
        for y in (lo+.066, hi-.066):
            for s in (-1, 1):
                m.tablet(s*.044, y, sweep(y)-.204, .028, .036, .168, OAK, .006)
            m.tablet(0, y, sweep(y)-.071, .109, .038, .035, WOOD[3], .005)


def build():
    result = {}
    for label, make in (("Herring", herring), ("Mooring", fender), ("Return", shutters),
                        ("Shambles", counter), ("PulleyLine", pulley_line)):
        name = "ValeFace"+label
        m = Carving()
        make(m)
        result[name] = [m.finish(name)]
    return result
