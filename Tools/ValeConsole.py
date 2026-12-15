"""The duty desk and noticeboard, in metres. Back at X = 0, facing -X."""
from math import cos, sin, tau
from random import Random

from Keep import Carving, circle


ENAMEL = "70_162_161_147"
TRIM = "70_107_112_108"
LAMINATE = "81_145_100_65"
EDGE = "70_85_60_44"
CHROME = "71_172_175_173"
BLACK = "72_25_26_27"
KEY = "72_50_52_55"
PAPER = "74_228_224_207"
INK = "74_64_69_71"
FADED = "74_128_128_116"
BLUE = "74_49_77_104"
RED = "74_166_56_45"
MANILA = "74_196_153_89"
YELLOW = "74_232_208_110"
TOP = .78


def plate(m, x, y, z, w, h, color, t=.001):
    """Small rectangles of print on a vertical surface. X is the front."""
    m.loft([[(d, y+u*w, z+v*h) for u, v in
             ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))] for d in (x+t, x)], color)


def turn(m, start, center, angle):
    """Give each sheet, folder and photograph its own slight tilt."""
    c, s = cos(angle), sin(angle)
    for j in range(start, len(m.p)):
        x, y, z = m.p[j]
        y, z = y-center[0], z-center[1]
        m.p[j] = (x, center[0]+y*c-z*s, center[1]+y*s+z*c)


def desk(m):
    # Painted steel pedestals with recessed plinths and a modesty panel.
    m.tablet(-.085, 0, .16, .044, 1.24, .56, ENAMEL, .005)
    m.tablet(-.335, 0, .67, .613, 1.84, .066, TRIM, .004)
    for s in (-1, 1):
        y = .702*s
        m.tablet(-.323, y, 0, .526, .398, .087, TRIM, .005)
        m.tablet(-.339, y, .081, .599, .461, .657, ENAMEL, .007)
        m.tablet(-.638, y, .109, .009, .43, .6, BLACK, .002)
        bottom = .113
        for i, height in enumerate((.283, .152, .14)):
            # The top file drawer on the right is just short of closing.
            x = -.659-(.006 if i == 2 and s > 0 else 0)
            m.tablet(x+.014, y, bottom, .028, .422, height, ENAMEL, .004)
            z = bottom+height-.069
            m.tube([(x+u, y+v, z) for u, v in ((.003, -.066), (-.026, -.066),
                    (-.028, -.06), (-.028, .06), (-.026, .066), (.003, .066))],
                   .006, CHROME, 10, axis=(0, 0, 1))
            plate(m, x-.004, y-.145, z, .086, .044, CHROME, .006)
            plate(m, x-.005, y-.145, z, .074, .031, PAPER, .002)
            for j in (0, 1):
                plate(m, x-.006, y-.151+j*.007, z+.006-j*.012, .04+j*.016, .003, INK)
            if i == 2:
                m.tube([(x, y+.154, z), (x-.007, y+.154, z)], .012, CHROME, 16, axis=(0, 1, 0))
                plate(m, x-.008, y+.154, z, .003, .013, BLACK)
            bottom += height+.007
    m.tablet(-.35, 0, .732, .7, 1.96, .041, EDGE, .005)
    m.tablet(-.35, 0, .767, .699, 1.959, TOP-.767, LAMINATE, .003)
    # Small tower beneath the desk and its vented front bezel.
    m.tablet(-.307, -.346, 0, .419, .176, .408, BLACK, .008)
    m.tablet(-.522, -.346, .008, .024, .171, .391, KEY, .004)
    for i in range(15):
        plate(m, -.535, -.346, .041+i*.011, .142, .006, BLACK, .002)
    for z in (.292, .342):
        plate(m, -.536, -.346, z, .15, .044, BLACK, .003)
    m.tube([(-.534, -.346, .217), (-.539, -.346, .217)], .014, BLACK, 16, axis=(0, 1, 0))


def monitor(m, rng):
    # Thick 4:3 monitor bezel, weighted base and short tilt stand.
    y = -.09
    m.turn(-.163, y, TOP, [(0, .125), (.012, .125), (.022, .108), (.025, .092)], BLACK, 32)
    m.tablet(-.147, y, TOP+.021, .073, .091, .278, KEY, .013)
    m.tablet(-.164, y, .917, .112, .393, .292, BLACK, .021)
    m.tablet(-.216, y, .88, .053, .483, .372, KEY, .009)
    m.tablet(-.234, y, .889, .016, .459, .355, BLACK, .004)
    for j in range(5):
        m.tablet(-.243, y+.118+j*.019, .893, .005, .014, .005, KEY, .001)
    plate(m, -.244, y+.205, .896, .005, .003, "75_85_149_87", .002)
    # The software window is ordinary office stationery, with blocks of
    # type, a folder tree and alternating rows visible at player distance.
    white, grey, dark = "75_188_194_182", "75_141_155_157", "75_44_52_58"
    plate(m, -.243, y, 1.07, .429, .322, "75_60_82_96", .002)
    plate(m, -.244, y, 1.078, .393, .261, white)
    plate(m, -.245, y, 1.199, .393, .021, "75_53_76_110")
    plate(m, -.246, y-.138, 1.199, .087, .005, white)
    for i in range(3):
        plate(m, -.246, y+.154+i*.016, 1.199, .013, .012, grey)
    plate(m, -.245, y, 1.177, .393, .019, grey)
    plate(m, -.245, y-.109, 1.057, .003, .22, grey)
    for i in range(12):
        z = 1.154-i*.017
        if i < 6:
            plate(m, -.246, y-.179, z, .013, .01, "75_170_135_66")
            plate(m, -.246, y-.145, z, rng.uniform(.022, .046), .004, dark)
        if i%2:
            plate(m, -.245, y+.041, z, .296, .016, grey if i != 3 else "75_102_140_176")
        for u, w in ((-.033, .127), (.09, .067), (.159, .048)):
            length = rng.uniform(.45, .97)*w
            plate(m, -.246, y+u+(length-w)/2, z, length, .004, dark, .002)
    plate(m, -.244, y, .919, .427, .018, dark)
    for i in range(5):
        plate(m, -.245, y-.201+.019*i, .919, .012, .011, grey if i else white)


def peripherals(m):
    m.tablet(-.515, -.091, TOP, .177, .48, .021, BLACK, .005)
    for row in range(6):
        x = -.443-row*.025-(.008 if row else 0)
        for i in range(18):
            if row == 5 and i in range(4, 10):
                continue
            y = -.307+i*.024+(.013 if i >= 14 else .005*(row%2))
            m.tablet(x, y, .799, .021, .021, .011, KEY, .002)
            if row and i%3:
                m.tablet(x+.004, y-.003, .81, .002, .004, .0008, FADED, .0002)
    m.tablet(-.576, -.149, .799, .021, .139, .011, KEY, .002)
    m.tablet(-.51, .311, TOP, .241, .205, .005, "72_57_63_73", .002)
    m.loft([[(-.499+u*cos(a), .316+v*sin(a), z) for a in circle(16)]
            for u, v, z in ((.052, .028, .785), (.057, .033, .796), (.051, .031, .809),
                            (.034, .023, .82), (.014, .012, .825))], BLACK)
    m.tablet(-.473, .316, .815, .018, .007, .009, KEY, .002)
    for path in (
            [(-.43, -.196), (-.39, -.2), (-.35, -.223), (-.295, -.26),
             (-.22, -.26), (-.12, -.253), (-.041, -.295), (-.001, -.296)],
            [(-.448, .316), (-.39, .316), (-.31, .303), (-.251, .223),
             (-.241, .134), (-.211, .092), (-.14, .061), (-.001, .058)]):
        m.tube([(x, y, .79 if i == 0 else .783) for i, (x, y) in enumerate(path)],
               .0024, BLACK, 8, axis=(0, 0, 1))


def form(m, rng, x, y, z, tone, angle, schedule=False):
    start = len(m.p)
    plate(m, x, y, z, .21, .297, tone, .002)
    plate(m, x-.001, y-.021, z+.116, .128, .011, BLUE)
    plate(m, x-.001, y, z+.097, .18, .003, BLUE)
    if schedule:
        for j in range(9):
            plate(m, x-.001, y, z+.074-.025*j, .182, .0016, FADED)
        for j in range(6):
            plate(m, x-.0013, y+.036*j-.09, z-.026, .0016, .2, FADED)
        for i in range(8):
            for j in range(5):
                if rng.random() < .65:
                    plate(m, x-.0015, y+.036*j-.072, z+.061-.025*i, .021, .005, INK if j else RED)
    else:
        for row in range(17):
            if row in (3, 10, 14):
                continue
            w = rng.uniform(.069 if row in (2, 9, 13, 16) else .144, .178)
            plate(m, x-.001, y-.089+w/2, z+.076-.012*row, w, .003, INK if row%3 else FADED)
    turn(m, start, (y, z), angle)


def board(m, rng):
    m.tablet(-.023, 0, 1.124, .046, 1.854, .861, CHROME, .007)
    m.tablet(-.044, 0, 1.143, .012, 1.817, .824, "72_145_104_70", .002)
    for j in range(180):
        plate(m, -.0507, rng.uniform(-.892, .892), rng.uniform(1.155, 1.955),
              rng.uniform(.002, .013), .002, rng.choice(("72_105_77_47", "72_177_135_93")))
    def pin(y, z, color=RED):
        m.tube([(-.054, y, z), (-.061, y, z), (-.069, y, z), (-.071, y, z)],
               [.007, .004, .007, .005], color, 10, axis=(0, 1, 0))
    for y, z, a, tone, schedule in (
            (-.771, 1.74, -.063, PAPER, False), (-.52, 1.777, .023, "74_165_185_191", True),
            (-.73, 1.352, .089, "74_211_199_161", True), (-.106, 1.701, .018, PAPER, True),
            (.179, 1.757, -.07, PAPER, False), (.745, 1.327, .038, PAPER, False),
            (.459, 1.364, .072, "74_181_192_175", True)):
        form(m, rng, -.053, y, z, tone, a, schedule)
        pin(y, z+.132, rng.choice((RED, BLUE, YELLOW)))
    # Two rows of old instant prints. Each has a soft horizon, distant hills
    # and a changing shoreline rather than a single black swatch.
    for i, (y, z) in enumerate(((-.53, 1.478), (-.39, 1.43), (-.305, 1.826),
                                (.211, 1.438), (.067, 1.41), (.333, 1.743))):
        start = len(m.p)
        plate(m, -.056, y, z, .124, .143, PAPER, .002)
        plate(m, -.057, y, z+.009, .107, .105, "74_152_161_162")
        for j, color in enumerate(("74_73_87_96", "74_38_51_53")):
            skyline = [(y+u*.013, z+rng.uniform(-.006, .043)-.031*j) for u in range(-4, 5)]
            skyline.extend(((y+.052, z-.042), (y-.052, z-.042)))
            m.loft([[(x-.001*j, u, v) for u, v in skyline] for x in (-.057, -.058)], color)
        turn(m, start, (y, z), rng.uniform(-.137, .137))
        pin(y, z+.061, BLUE if i%2 else RED)
    for y, z in ((-.36, 1.603), (-.218, 1.473), (.84, 1.624), (.306, 1.867)):
        plate(m, -.058, y, z, .083, .078, YELLOW, .004)
        for i in range(3):
            plate(m, -.059, y-.002, z+.017-i*.013, rng.uniform(.03, .059), .003, BLUE)
        pin(y, z+.028)
    form(m, rng, -.053, .617, 1.728, PAPER, .029, True)
    pin(.617, 1.86, BLUE)


def papers(m, rng):
    # Staggered folders with alternating tab positions and an open form.
    for count, x, y in ((6, -.194, -.697), (3, -.205, .735)):
        for i in range(count):
            first = len(m.p)
            plate(m, -.002, 0, .12, .331, .241, MANILA, .002)
            plate(m, -.002, .095*(-1)**i, .24, .092, .022, MANILA, .002)
            plate(m, -.015, 0, .12, .323, .234, PAPER, .013)
            plate(m, -.017, 0, .12, .33, .24, "74_211_169_99", .002)
            plate(m, -.018, -.084, .188, .113, .041, PAPER)
            plate(m, -.019, -.084, .188, .083, .005, INK)
            turn(m, first, (0, .12), rng.uniform(-.065, .065))
            for j in range(first, len(m.p)):
                d, u, v = m.p[j]
                m.p[j] = (x+v-.12, y+u, TOP+.017*i-d)
    for i, (x, y) in enumerate(((-.503, -.688), (-.479, -.54), (-.499, .737))):
        first = len(m.p)
        form(m, rng, -.002, 0, 0, PAPER, (.123, -.14, .079)[i], i == 2)
        for j in range(first, len(m.p)):
            d, u, v = m.p[j]
            m.p[j] = (x+v, y+u, TOP-d+(.003 if i == 1 else 0))
    for x, y, color in ((-.544, -.531, BLUE), (-.478, -.567, BLACK)):
        m.tube([(x+u, y+u*.32, TOP+.011) for u in (-.072, -.061, .064, .07)],
               [.001, .005, .005, .004], color, 10, axis=(0, 0, 1))
        m.tube([(x+.053, y+.017, TOP+.011), (x+.059, y+.019, TOP+.011)],
               .0055, CHROME, 10, axis=(0, 0, 1))
    # A heavy glazed mug with a rolled rim and a half-finished cup of coffee.
    x, y = -.348, .497
    m.turn(x, y, TOP, [(0, .034), (.004, .039), (.094, .043), (.097, .042),
                       (.097, .039), (.092, .038), (.011, .033)], PAPER, 32)
    m.turn(x, y, TOP+.059, [(0, .037), (.003, .037)], "70_49_28_17", 32)
    m.tube([(x, y+u, TOP+v) for u, v in ((.037, .08), (.057, .08), (.07, .071),
            (.073, .053), (.066, .035), (.054, .024), (.036, .021))], .006, PAPER, 10)


def chair(m):
    # An old five-spoke swivel chair left at a slight angle to the desk.
    start=len(m.p)
    m.turn(0,0,.07,[(0,.052),(.071,.057),(.087,.039),(.23,.038),(.24,.027)],BLACK,24)
    m.turn(0,0,.26,[(0,.021),(.14,.021)],CHROME,20)
    for t in circle(5):
        spoke=len(m.p)
        m.tube([(.027,0,.125),(.091,0,.126),(.257,0,.081),(.273,0,.073)],
               [.032,.029,.021,.022],KEY,8,axis=(0,1,0))
        m.turn(.27,0,.024,[(0,.021),(.056,.018)],BLACK,12)
        for s in (-1,1):
            m.tube([(.277,s*.009,.029),(.277,s*.025,.029)],.029,BLACK,16)
            m.tube([(.277,s*.023,.029),(.277,s*.026,.029)],.014,TRIM,12)
        m.p[spoke:]=[(x*cos(t)-y*sin(t),x*sin(t)+y*cos(t),z) for x,y,z in m.p[spoke:]]
    m.tablet(0,0,.368,.31,.28,.044,BLACK,.014)
    m.tube([(0,0,.384),(0,-.213,.353),(.02,-.253,.345)],.009,CHROME,10)
    m.tablet(.011,-.241,.332,.036,.064,.022,BLACK,.005)
    m.tube([(-.077,0,.395),(-.223,0,.389),(-.266,0,.44),(-.292,0,.739)],
           .027,KEY,10,axis=(0,1,0))
    # Rounded vinyl upholstery with a stitched welt and a pressed back.
    seat="72_53_63_65"
    for back in (False,True):
        first=len(m.p)
        def outline(f,h):
            def soft(k): return (1 if k>0 else -1)*abs(k)**.55
            return [((.141 if back else .226)*soft(cos(t))*f,.234*soft(sin(t))*f,h)
                    for t in circle(40)]
        m.loft([outline(f,h) for f,h in ((.88,0),(.98,.015),(1,.041),(.98,.069),
                                        (.92,.079),(.77,.087),(.54,.09))],seat)
        m.tube(outline(1,.041),.003,KEY,6,True,axis=(0,0,1))
        if back:
            m.p[first:]=[(-.266+h+x*.105+.64*y*y,y,.79-x+.11*h) for x,y,h in m.p[first:]]
        else:
            m.p[first:]=[(x,y,.402+h+.21*y*y) for x,y,h in m.p[first:]]
    t=-tau/20
    m.p[start:]=[(x*cos(t)-y*sin(t)-1.06,x*sin(t)+y*cos(t)+.16,z) for x,y,z in m.p[start:]]


def build():
    m = Carving()
    rng = Random(9387)
    desk(m)
    monitor(m, rng)
    peripherals(m)
    board(m, rng)
    papers(m, rng)
    chair(m)
    return {"ValeConsole": [m.finish("ValeConsole")]}
