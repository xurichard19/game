"""The vigil over the table tomb and the paved courts of church and keep."""
from math import cos, pi, sin
from random import Random

from Keep import Carving, circle
from ValeCathedral import COPPER, GREY, IRON, LEAD, STONE, place
from ValeStreet import bond, dressed, whinstone


BRASS = "38_146_111_63"


def standard(m, x, y):
    # Octagonal feet mortised into the cover. A broad ring keeps rain off
    # the collar where the slender fluted shaft enters its socket.
    m.tablet(x, y, 1.306, .258, .258, .099, STONE)
    m.turn(x, y, 1.389, [(0, .125), (.051, .121), (.079, .09), (.158, .079),
                         (.183, .093), (.223, .074)], GREY, 8)
    m.turn(x, y, 1.578, [(0, .063), (.084, .054), (.696, .043), (.753, .072),
                         (.881, .079), (.924, .048), (1.35, .055)], IRON, 16, .19)
    for z, r in ((1.607, .071), (1.72, .055), (2.34, .081), (2.451, .09)):
        m.turn(x, y, z, [(0, r), (.012, r+.007), (.028, r)], BRASS, 10)
    m.turn(x, y, 2.881, [(0, .08), (.043, .085), (.093, .056), (.17, .073),
                         (.218, .043), (.448, .009)], COPPER, 8, .19)


def tracery(m, radius):
    # Nested ogees and two open cusps meet under a continuous eaves rail.
    m.tablet(0, 0, 2.839, .099, radius*2+.13, .106, IRON)
    m.tablet(0, 0, 2.914, .114, radius*2+.14, .021, BRASS)
    for sign in (-1, 1):
        for lift, width, finish in ((0, .033, IRON), (.063, .014, COPPER)):
            path = []
            for i in range(13):
                t = i/12
                path.append((0, sign*radius*(1-t*t), 2.348+lift+.432*(t+.13*sin(2*pi*t))))
            m.tube(path, width, finish, 7)
        m.rosette(0, sign*radius*.612, 2.764, .087, 0, IRON, .164, 16)
        m.rosette(0, sign*radius*.612, 2.764, .076, 4, BRASS, .107, 24)
    m.turn(0, 0, 2.647, [(0, .008), (.06, .036), (.083, .021),
                         (.126, .052), (.147, .016), (.204, .019)], BRASS, 8)


def roof(m):
    # Hand-folded copper in narrow sheets over the ridge beam. Standing
    # seams follow the slight kick at the eaves and wrap under the drip.
    rng = Random(491)
    folds = ((.828, 2.893), (.822, 2.944), (.701, 2.986),
             (.498, 3.155), (.125, 3.585), (.022, 3.768))
    for s in (-1, 1):
        for i in range(10):
            a = .327*(i-5)
            b = a+.327
            m.loft([[(x, s*y, h+d) for x, d in ((a, 0), (b, 0), (b, .024), (a, .024))]
                    for y, h in folds], rng.choice((COPPER, "38_81_93_85", "38_76_85_79", "38_70_88_83")))
        for j in range(-5, 6):
            m.tube([(.327*j, s*y, h+.023) for y, h in folds], .023, LEAD, 6)
    m.tube([(-1.659, 0, 3.775), (1.659, 0, 3.775)], .057, COPPER, 8, axis=(0, 1, 0))
    for end in (-1, 1):
        x = end*1.42
        m.bow(x, 0, 2.93, .626, .771, .038, IRON)
        m.rosette(x, 0, 3.164, .218, 0, IRON)
        m.rosette(x, 0, 3.164, .197, 4, BRASS, .093, 32)
        m.turn(x, 0, 3.719, [(0, .081), (.08, .096), (.118, .064), (.174, .078),
                              (.23, .037), (.48, .01)], BRASS, 8)
    # The wheel cross echoes the old markers in the neighbouring rows.
    with place(m, 0, 0, angle=pi/2):
        m.tablet(0, 0, 3.74, .062, .067, .814, IRON, .009)
        m.tablet(0, 0, 4.216, .061, .622, .065, IRON, .009)
        m.rosette(0, 0, 4.248, .218, 0, BRASS, .093, 32)
        m.rosette(0, 0, 4.248, .148, 4, COPPER, .109, 32)


def court():
    """Five by 6.4 metres. Flush courses shed water into narrow open rills."""
    m = Carving()
    rng = Random(93763)
    m.tablet(0, 0, -.173, 5., 6.4, .146, "32_57_56_50", .006)

    def flag(x, u, y, v, level, value):
        lift = rng.uniform(-.003, .004)+level
        a, b = rng.uniform(-.011, .011), rng.uniform(-.009, .009)
        def face(p, q, h):
            return p, q, h+a*(p-(x+u)*.5)+b*(q-(y+v)*.5)
        dressed(m, rng, (x+.003, u-.003, y+.003, v-.003),
                [(-.069, 0., 0.), (lift-.018, .002, .003), (lift-.009, .008, .007),
                 (lift, .019, .015)], whinstone(rng, 43, value), face, cuts=1, wear=.004)

    # Long slabs run across the traffic. A second, shorter run on a
    # different bond records an old repair along one side of the court.
    for y, v, rows in ((-2.797, -1.222, 10), (-1.222, 2.797, 8)):
        for x, u in bond(rng, -2.5, 2.5, rows, .197):
            for a, b in bond(rng, y, v, 3 if rows==10 else rng.randint(4, 6), .234):
                flag(x, u, a, b, .008, rng.randint(104, 142))
    for s in (-1, 1):
        for x, u in bond(rng, -2.5, 2.5, 9, .121):
            flag(x, u, s*2.882-.085, s*2.882+.085, .008, 153)
        for x, u in bond(rng, -2.5, 2.5, 7, .107):
            flag(x, u, s*3.0835-.1165, s*3.0835+.1165, -.007, 82)
    return m.finish("ValePaveCourt")


def build():
    m = Carving()
    for s in (-1, 1):
        for t in (-1, 1):
            standard(m, 1.42*s, .624*t)
        with place(m, 1.42*s, 0):
            tracery(m, .624)
        with place(m, 0, .624*s, angle=pi/2):
            tracery(m, 1.42)
    roof(m)
    # Alternate links lock onto WyndLantern's eye at 1.8 + 1.25*.574.
    m.tablet(0, 0, 2.902, .071, 1.321, .074, IRON)
    for i in range(6):
        with place(m, 0, 0, 2.552+i*.066, angle=(i+1)*pi/2):
            m.tube([(0, .022*cos(a), .046*sin(a)) for a in circle(12)], .008, LEAD, 5, True)
    return {"ValeReliquary": [m.finish("ValeReliquary")], "ValePaveCourt": [court()]}
