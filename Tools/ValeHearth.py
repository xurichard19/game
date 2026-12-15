"""The Wynd's cooking fire. Origin on the floor against the wall, facing -X.

The crane, fire and shelf contents share the stonework's origin. Keep the
firelight just forward of the pot, at (-.85, -.08, .42) metres.
"""
from math import cos, pi, sin, tau
from random import Random

from InnGarden import billet
from Keep import Carving, circle
from ValeCathedral import place
from ValeStreet import bond, dressed, whinstone


MORTAR = "39_84_79_68"
SOOT = "27_45_41_38"
OAK = "33_96_70_48"
IRON = "34_75_69_62"
RUST = "34_111_84_63"
RIM = "34_132_126_111"
TWINE = "36_153_128_89"
ASH = ("27_121_116_109", "27_81_74_70", SOOT)
COAL = ("51_113_26_9", "51_218_61_13", "51_255_124_32")


def stone(m, rng, bounds, bottom, top, value, bevel=.016):
    """Chipped but dry flags. The fire-facing sides darken toward the flue."""
    profile = [(bottom, .006, .006), (bottom+.012, 0., 0.),
               (top-bevel, 0., 0.), (top, bevel, bevel)]
    dressed(m, rng, bounds, profile, whinstone(rng, 27 if top < .06 else 32, value),
            lambda x, y, z: (x, y, z), cuts=2, wear=.006)


def chimney(m, rng):
    # Deep, worn flagstones catch the light well beyond the firebox.
    m.tablet(-.542, 0., -.051, 1.126, 1.958, .073, MORTAR)
    for x0, x1, pieces in ((-1.16, -.724, 5), (-.72, -.353, 4), (-.349, .014, 6)):
        for a, b in bond(rng, -1.015, 1.015, pieces, .24):
            stone(m, rng, (x0+rng.uniform(-.012, .009), x1, a+.003, b),
                  -.029, rng.uniform(.047, .054), 126 if x0 < -1. else 88, .011)

    # A heat-cracked lining inside the recess. Break the vertical joints.
    m.tablet(-.022, 0., .035, .106, 1.39, 1.44, SOOT)
    for row in range(9):
        z = .049+row*.148
        for a, b in bond(rng, -.643, .643, 3+row%2, .29):
            stone(m, rng, (-rng.uniform(.112, .14), .018, a+.004, b),
                  z, z+.145, 76-row*4, .011)
    for s in (-1, 1):
        m.tablet(-.319, s*.78, .046, .671, .292, 1.434, MORTAR)
        rise = .04
        for i, end in enumerate((.227, .453, .692, .932, 1.107, 1.273)):
            toe = -.772 if not i else rng.uniform(-.748, -.714)
            inner = .578 if i == 5 else .599
            # Deep headers key alternating courses into the wall.
            for x0, x1 in bond(rng, toe, .022, 1+i%2, .21):
                a, b = sorted((s*inner, s*rng.uniform(.947, .979)))
                stone(m, rng, (x0+.003, x1, a, b), rise, end-.004,
                      114 if i < 4 else 99)
            rise = end
        stone(m, rng, (-.811, .015, s*.751-.233, s*.751+.233), 1.267, 1.36, 124)
    stone(m, rng, (-.795, .023, -.966, .97), 1.352, 1.534, 111, .022)

    # The smoke hood leans in unevenly to meet the narrower chimney.
    # Recess the mortar a little on both cheeks and the sloping face.
    heights = (1.53, 1.745, 1.955, 2.128, 2.353, 2.529, 2.758, 3.042)
    def profile(z):
        t = max(0., min(1., (z-1.63)/.96))
        return -.748+.375*t, .916-.476*t, .049*t

    core = []
    for z in heights:
        x, half, y = profile(z)
        core.append([(u, y+v, z) for u, v in
                     ((x+.062, -half+.052), (.019, -half+.052),
                      (.019, half-.052), (x+.062, half-.052))])
    m.loft(core, MORTAR)
    for i, (lo, hi) in enumerate(zip(heights, heights[1:])):
        start = len(m.p)
        x, w, _ = profile((lo+hi)/2.)
        for a, b in bond(rng, -w, w, (5, 4, 5, 3, 4, 2, 3)[i], .27):
            stone(m, rng, (x+rng.uniform(-.014, .009), x+.197, a+.004, b),
                  lo+.002, hi, rng.randint(111, 142))
        for s in (-1, 1):
            for a, b in bond(rng, x+.20, .018, 2 if i < 3 else 1, .15):
                stone(m, rng, (a+.002, b, s*(w-.081)-.082, s*(w-.081)+.082),
                      lo+.002, hi, 118)
        for j in range(start, len(m.p)):
            u, v, z = m.p[j]
            face, width, drift = profile(z)
            m.p[j] = (u*face/x, drift+v*width/w, z)


def mantel(m, rng):
    # Waney edge of a salvaged oak lintel. Two old stave hoops hold its
    # split ends together. The top remains flat under the crockery.
    rim = [(-.967, 1.489), (-.951, 1.457), (-.642, 1.457), (-.625, 1.469),
           (-.625, 1.606), (-.644, 1.621), (-.951, 1.621), (-.969, 1.607)]
    beam = []
    for j in range(16):
        y = -1.051+j*.14
        beam.append([(x+rng.uniform(-.005, .005), y+.019*sin(21*z),
                      z if z > 1.60 else z+rng.uniform(-.008, .009)) for x, z in rim])
    m.loft(beam, OAK)
    for side in (-1, 1):
        y = side*.826
        m.loft([[(x+d, y+e, z+h) for (x, z), d, h in
                 zip(rim, (-.012, -.012, .012, .012, .012, .012, -.012, -.012),
                     (-.008, -.008, -.008, -.008, .008, .008, .008, .008))]
                for e in (-.026, .026)], IRON)
        m.tube([(-.953, y, 1.538), (-.989, y, 1.538), (-.996, y, 1.538)],
               [.017, .018, .013], RUST, 8, axis=(0, 0, 1))
        for offset in (-.872, -.778):
            m.tube([(offset, y, 1.584), (offset, y, 1.634)], .012, RUST)


def crane(m):
    # Swinging trammel, bearing sockets, forged brace and linked S hook.
    x = -.538
    for z in (.643, 1.084):
        m.tablet(x, .581, z-.041, .154, .055, .083, RUST, .006)
        m.tube([(x, .576, z), (x, .512, z)], .025, IRON)
        m.turn(x, .513, z, [(-.034, .035), (-.029, .044), (.026, .044), (.033, .037)], IRON)
        for s in (-1, 1):
            m.tube([(x+.051*s, .561, z), (x+.051*s, .544, z)], .013, RIM)
    m.turn(x, .513, .572, [(0., .02), (.012, .032), (.047, .028),
                            (.053, .02), (.631, .02), (.644, .029), (.654, .019)], IRON)
    m.tube([(x, .513, 1.134), (x, -.132, 1.134), (x, -.153, 1.148), (x, -.15, 1.169)],
           [.025, .016, .019, .01], IRON, 8)
    m.tube([(x, .513, .765), (x, .419, .911), (x, .252, 1.077), (x, .111, 1.134)],
           [.018, .012, .012, .019], IRON, 6)
    y = -.064
    # Bail lies in the YZ plane. Its hook curls around it in XZ.
    m.tube([(x, y+.026*cos(a), 1.094+.068*sin(a)) for a in circle(20)],
           .008, RUST, 7, True)
    path = [(-.023, 1.045), (-.019, 1.062), (0., 1.068), (.021, 1.058),
            (.024, 1.036), (-.03, .954), (-.032, .929), (-.019, .914),
            (.011, .912), (.032, .931), (.032, .958)]
    m.tube([(x+d, y, z) for d, z in path], .009, IRON, 8, axis=(0, 1, 0))


def kettle(m):
    # Three feet let the pot stand on the coals when lifted off the crane.
    x, y, z = -.538, -.064, .414
    belly = [(0., .094), (.008, .122), (.029, .154), (.072, .188),
             (.124, .206), (.171, .208), (.202, .2), (.244, .181),
             (.258, .183), (.265, .19), (.276, .19), (.28, .183),
             (.28, .173), (.274, .17), (.249, .17), (.192, .188),
             (.117, .188), (.081, .162), (.037, .117), (.032, .066)]
    m.turn(x, y, z, belly, IRON, 40)
    for h, radius in ((.135, .207), (.152, .208), (.268, .189)):
        m.tube([(x+radius*cos(a), y+radius*sin(a), z+h) for a in circle(40)],
               .004, RIM, 6, True, (0, 0, 1))
    m.turn(x, y, z+.199, [(0., .184), (.004, .184)], "35_73_52_30", 36)
    for a in circle(3):
        m.tube([(x-r*cos(a), y+r*sin(a), z+h)
                for r, h in ((.135, .041), (.153, 0.), (.171, -.06), (.171, -.066))],
               [.032, .02, .013, .019], IRON, 9)
    for s in (-1, 1):
        ear = y+s*.202
        m.tablet(x, ear, z+.182, .044, .046, .056, IRON, .009)
        m.tube([(x+.034*cos(a), ear, z+.248+.047*sin(a)) for a in circle(18)],
               .013, RUST, 8, True, (0, 1, 0))
        m.tube([(x, y+s*r, z+h) for r, h in
                ((.171, .244), (.175, .27), (.197, .273), (.226, .267), (.235, .281))],
               .008, RIM, 7)
    m.tube([(x, y+.235*cos(i*pi/24), z+.281+.234*sin(i*pi/24)) for i in range(25)],
           .008, RIM, 7)


def coals(m, rng):
    # Scatter angular clinker across a low bank of ash, brightest under
    # the pot. A few slivers of char have tumbled onto the apron.
    for i in range(185):
        a = rng.uniform(0., tau)
        d = rng.random()**.5
        x, y = -.543+.298*d*cos(a), -.037+.454*d*sin(a)
        r = rng.uniform(.021, .068)
        fuel = rng.random() < .87-d*.76
        mat = rng.choice(COAL if fuel else ASH)
        if i < 24:
            x, y = rng.uniform(-1.09, -.811), rng.uniform(-.537, .54)
            r, mat = r*.39, rng.choice(ASH)
        m.loft([[(x+scale*r*cos(t), y+scale*r*.69*sin(t),
                  .041+r*h*rng.uniform(.83, 1.16)) for t in circle(6)]
                for h, scale in ((0., .84), (.49, 1.), (.84, .51))], mat)
        if mat in COAL:
            # Cold ash crust across the top, still glowing along the edges.
            cap = m.faces.pop()
            m.paint.pop()
            m.face(cap, SOOT)

    # Burning through the bark exposes thin seams of hot heartwood.
    # Stagger the ends of the lower logs and lay a third across them.
    for x, y, z, angle, length in ((-.684, -.049, .137, -.13, .734),
                                    (-.409, .022, .123, .17, .771),
                                    (-.566, -.073, .235, 1.02, .556)):
        with place(m, x, y, z, angle):
            m.tube([(0., -length/2+.007, 0.), (0., length/2-.002, 0.)], .052, COAL[1], 10)
            for side in (-1, 1):
                end = side*length/2
                m.tube([(0., end-side*.019, 0.), (0., end, 0.), (0., end+side*.011, 0.)],
                       [.038, .039, .03], SOOT, 9)
            for a in circle(9):
                for lo, hi in bond(rng, -length/2, length/2, rng.randint(3, 6), .31):
                    radius = rng.uniform(.058, .074)
                    m.loft([[(r*cos(t), d, r*sin(t)) for r, t in
                             ((.04, a), (radius, a), (radius, a+.642), (.04, a+.642))]
                            for d in (lo+.005, hi)],
                           rng.choice(("33_42_34_29", "33_62_52_45", SOOT)))
    # Low, tapering wisps at the broken ends of the logs.
    for i in range(13):
        y = (-1 if i%2 else 1)*rng.uniform(.17, .30)
        x = (-.684+.13*y if i%3 else -.409-.17*y)+rng.uniform(-.039, .039)
        h = rng.uniform(.116, .253)
        r = rng.uniform(.014, .041)
        skew = rng.uniform(-.048, .048)
        m.loft([[(x+u+r*size*cos(a), y+skew*t+r*.65*size*sin(a), .13+h*t)
                 for a in circle(6)] for t, u, size in
                ((0., 0., .54), (.24, -.009, 1.), (.57, .013, .59),
                 (.82, -.001, .21), (1., .005, .05))], rng.choice(COAL[1:]))


def kindling(m, rng):
    # Small reserve of split rounds at the dry end, bark and rings intact.
    with place(m, .066, -1.17, .042, pi):
        for x in (.297, .575):
            m.tablet(x, 0., -.05, .054, .404, .05, OAK, .007)
            for s in (-1, 1):
                m.tablet(x, s*.188, -.037, .051, .033, .474, OAK, .007)
        for row in range(3):
            for col in range(2 if row != 1 else 1):
                y = (col-.5)*.182 if row != 1 else 0.
                for i in range(3):
                    start = i*tau/3+.731*row+.38*col
                    arc = [(.096*cos(start+j*.346), .096*sin(start+j*.346))
                           for j in range(7)]
                    billet(m, rng, y, .092+row*.161, arc)

    # Long spring tongs lean against the opposite jamb.
    with place(m, -.869, .907, .037, -.145):
        for s in (-1, 1):
            m.tube([(u, s*v, h) for u, v, h in
                    ((0., .069, .012), (.02, .091, .106), (.088, .021, .599),
                     (.119, .018, .682), (.13, .036, .751))],
                   [.016, .009, .009, .01, .008], IRON, 7)
            m.tube([(.13+.005*sin(a), s*(.036+.029*cos(a)), .785+.036*sin(a))
                    for a in circle(16)], .007, RUST, 7, True)
        m.tube([(.068, 0., .598), (.108, 0., .598)], .026, IRON, 8, axis=(0, 0, 1))


def shelf(m, rng):
    # Smoke-browned earthenware, an old rushlight saucer and spent tallow.
    with place(m, -.848, -.587, 1.62, -.27):
        jug = "35_123_77_48"
        m.turn(0., 0., 0., [(0., .073), (.012, .082), (.025, .079), (.081, .102),
                            (.139, .106), (.19, .086), (.211, .064), (.223, .051),
                            (.288, .048), (.302, .057), (.312, .054), (.313, .043),
                            (.304, .04), (.236, .042), (.187, .06)], jug, 28)
        m.tube([(0., y, z) for y, z in
                ((.045, .278), (.096, .289), (.144, .261), (.146, .213), (.099, .144))],
               [.021, .014, .013, .012, .022], jug, 9)
        for z in (.122, .132, .142):
            m.tube([(.105*cos(a), .105*sin(a), z) for a in circle(28)],
                   .003, "35_171_123_76", 5, True, (0, 0, 1))
    with place(m, -.868, .365, 1.621):
        m.turn(0., 0., 0., [(0., .064), (.009, .078), (.038, .107), (.043, .105),
                            (.043, .099), (.017, .074)], "40_143_99_69", 21)
        for x, y, h in ((-.019, .024, .123), (.027, -.029, .062)):
            wax = "40_198_171_119"
            m.turn(x, y, .016, [(0., .04), (.007, .034), (.014, .026), (h, .024),
                               (h+.003, .021), (h-.005, .008)], wax)
            m.tube([(x, y, h), (x-.004, y, h+.026)], .0028, SOOT)
            for a in circle(6):
                m.tube([(x+.024*cos(a), y+.024*sin(a), z)
                        for z in (h+.015, rng.uniform(.026, h))], [.005, .003], wax)

    # A hand-tied rowan cross on a bent nail. Unequal arms and frayed
    # bindings distinguish it from the carved stone at St Orra's.
    with place(m, -.665, .086, 2.04, .065):
        m.tube([(.156, 0., .139), (-.032, 0., .139), (-.036, 0., .15)],
               .007, IRON, axis=(0, 1, 0))
        m.tube([(-.014, -.062, .028), (-.019, 0., .146), (-.014, .055, .028)],
               .0035, TWINE)
        m.tube([(0., .014, -.16), (0., -.004, .036), (.005, .008, .127)],
               [.009, .011, .008], OAK, 7)
        m.tube([(-.014, -.12, .026), (-.014, -.006, .034), (-.015, .102, .036)],
               [.007, .011, .008], OAK, 7)
        for t in (-1, 1):
            for d in (-.006, 0., .006):
                m.tube([(-.007+.023*cos(a), .024*sin(a),
                         .031+t*.023*sin(a)+d) for a in circle(12)],
                       .003, "36_129_48_31", 5, True, (0, 1, -t))


def build():
    rng = Random(53576)
    shell, fittings = Carving(), Carving()
    chimney(shell, rng)
    mantel(shell, rng)
    crane(fittings)
    kettle(fittings)
    coals(fittings, rng)
    kindling(fittings, rng)
    shelf(fittings, rng)
    return {"ValeHearth": [shell.finish("Sooted stone breast and beam")],
            "ValeHearthDress": [fittings.finish("Pot hook and last of the peats")]}
