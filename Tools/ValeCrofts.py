"""Two Greywater farmsteads on the ValeHouseG footing, front facing +X.

H carries the harled walls and stepped skews of the dairies. I has a timber
drying loft with a projecting hoist. Both keep the old flagged threshold,
glazing and ValeFaceG layer. The loose implements cull with the joinery.
"""
from math import cos, pi, sin
from random import Random

from Keep import Carving, circle
from InnRoof import relief, truss
from ValeHouses import (ASH, BLACK, GROUND, GROUND_WINDOWS, HEARTH, IRON, LEAD,
                        MASONRY, OAK, PATINA, PITCH, QUOINS, RECESS, SALVAGE,
                        SHADE, SLATE, TAR, TRIM, WOOD, arch, casement, place,
                        rail, shop_wall, stack, stile, window, CLOUD)
from ValeTrade import axle

EAVE = GROUND + PITCH
HARL = "39_151_141_121"
HEMP = "36_146_116_82"
PEWTER = "34_102_96_83"
WHIN = "45_95_91_86"


def footing(m, rng, dairy):
    # Leave the window cuts, apron and corner courses at the established
    # heights. ValeFaceG carries the shutters, crocks, ledges and downspout.
    shop_wall(m, 6, MASONRY[6] if dairy else WHIN)
    for z, depth in ((-.269, .242), (.036, .152)):
        rail(m, depth*.61, 0, z, depth, 9.98, .174, ASH)
    for side in (-1, 1):
        for j in range(14):
            width = .386 if j%2 else .579
            rail(m, .11, side*(4.987-width*.5), -.465+j*.282,
                 .277, width, .276, rng.choice(QUOINS))
        stile(m, .134, 1.04+side*.981, 0., .174, .348, 1.83, ASH)
    relief(m, .034, .101, [(1.04-.784, 0.), (1.04+.784, 0.)] +
           [(1.04+a, 1.81+b) for a, b in arch(.784, .918, 9)], TAR)
    m.bow(.103, 1.04, 1.81, .935, 1.14, .166, ASH, 10, 6)
    for i, y in enumerate(GROUND_WINDOWS[6]):
        light = HEARTH[1] if dairy and i else CLOUD
        window(m, .049, y, .869, rng, True, i == 0, light, RECESS)
        rail(m, .154, y, .528, .162, .914 if i else 1.54, .113, TRIM)


def hay_door(m, rng):
    # Folded iron straps cross two leaves over a deep sill. A narrow
    # ventilated head keeps rain off the opening on the prevailing side.
    rail(m, .085, 0, 3.78, .13, 2.04, 2.56, TAR)
    for i in range(10):
        y = (i-4.5)*.183
        stile(m, rng.uniform(.123, .147), y, 3.82+rng.uniform(0., .021),
              .082, .173, 2.07, rng.choice(SALVAGE), .009)
    for sign in (-1, 1):
        stile(m, .229, sign, 3.67, .29, .18, 2.68, BLACK)
        for z in (4.11, 5.62):
            rail(m, .179, sign*.673, z, .06, .795, .082, IRON)
            m.turn(.209, sign*.92, z-.036, [(0., .037), (.147, .037)], PEWTER, 7)
        truss(m, .172, sign*.81, 4.22, sign*.086, 5.61, .083, OAK)
        for i in range(4):
            stile(m, .13, sign*(.115+i*.216), 5.889, .08, .064, .388, BLACK)
    rail(m, .394, 0, 3.59, .55, 2.47, .207, OAK)
    rail(m, .265, 0, 6.21, .37, 2.39, .203, BLACK)


def drying_wall(m, rng, width, end):
    rail(m, .096, 0, GROUND-.14, .163, width*2., .197, TAR)
    rail(m, .13, 0, EAVE-.328, .28, width*2., .222, BLACK)
    if end:
        hay_door(m, rng)
    else:
        casement(m, 0, 4.24, rng, 1.44, 1.39, True)
        truss(m, .137, -1., 3.7, 1., 4.015, .118)
    for side in (-1, 1):
        for post in (1.168, width-1.347, width-.116):
            stile(m, .161, side*post, GROUND, .26, .162, 2.803, OAK)
        # Salvaged louvres tilted outwards. Keep each toe free from the
        # board beneath it, in front of the dark weatherboarding.
        for j in range(9):
            z = 3.742+j*.285
            m.loft([[(u, side*y, z+v) for u, v in
                     ((.028, .28), (.088, .29), (.182, -.012), (.133, -.025))]
                    for y in (1.236, width-1.395)], rng.choice(WOOD))
        truss(m, .131, side*(width-1.28), 3.72, side*(width-.18), 6.34, .137, BLACK)


def returns(m, rng, dairy):
    m.tablet(-4.5, 0, GROUND-.055, 9., 9.98, PITCH+.055,
             HARL if dairy else "33_68_53_41", .039)
    for x, y, angle in ((0, 0, 0), (-9., 0, pi),
                        (-4.5, -4.99, -pi/2), (-4.5, 4.99, pi/2)):
        start = len(m.p)
        half = 4.483 if y else 4.974
        if x:
            for u in ((-2.42, 2.08) if y else (-3.11, -.14, 2.96)):
                casement(m, u, .88, rng, 1.54, .92)
                for side in (-1, 1):
                    stile(m, .139, u+side*.546, .78, .165, .133, 1.73, SHADE)
                    rail(m, .156, u+side*.372, .493, .194, .19, .231, ASH)
                if y:
                    rail(m, .057, u, -1.037, .109, .885, .478, TAR)
                    rail(m, .108, u, -.564, .16, 1.08, .109, ASH)
                    for j in range(-2, 3):
                        stile(m, .082, u+j*.165, -1.038, .055, .03, .481, IRON, .004)
        if dairy:
            rail(m, .136, 0, GROUND-.113, .229, 2.*half, .174, ASH)
            for u in ((-2.18, 2.41) if y else (-2.81, .379, 3.267)):
                casement(m, u, 4.246, rng, 1.543, 1.097)
                rail(m, .174, u, 5.835, .214, 1.612, .127, rng.choice(QUOINS))
            for sign in (-1, 1):
                for i in range(9):
                    width = .377 if i%2 else .536
                    rail(m, .064, sign*(half-width*.5), GROUND+.029+i*.34,
                         .178, width, .331, rng.choice(QUOINS))
        else:
            drying_wall(m, rng, half, bool(y))
        place(m, start, x, y, angle)


def skew(m, rng, rise, dairy):
    # Local X faces out of the gable. Along the ridge, red clay pots
    # and overlapped lead flashing break up the skyline.
    crest = EAVE+rise
    if dairy:
        for side in (-1, 1):
            for j in range(7):
                height = crest-j*rise/7+.149
                y = side*(j+.5)*4.58/7
                rail(m, .15, y, height-.991, .405, .652, .975, WHIN)
                rail(m, .195, y, height-.043, .511, .717, .118, rng.choice(QUOINS), .026)
                if j in (1, 3, 5):
                    rail(m, .181, y, height-.38, .088, .423, .117, SHADE)
        # Pigeon holes with individual landing ledges in the limewashed head.
        for j in range(3):
            for i in range(4-j):
                y, z = (i-(3-j)*.5)*.538, EAVE+.493+j*.49
                relief(m, .022, .044, [(y+a, z+b) for a, b in
                       ((-.127, 0.), (.127, 0.), (.127, .193), (0., .274), (-.127, .193))], TAR)
                rail(m, .261, y, z-.08, .33, .364, .08, ASH)
    else:
        rail(m, .133, 0, EAVE-.129, .213, 9.08, .213, OAK)
        for sign in (-1, 1):
            truss(m, .161, 0., crest-.181, sign*4.54, EAVE-.068, .22, BLACK)
            truss(m, .158, sign*3.698, EAVE, sign*.592, EAVE+1.036, .148, OAK)
            stile(m, .143, sign*1.747, EAVE, .226, .139, rise*.586, BLACK)
            truss(m, .215, 0., crest+.142, sign*4.881, EAVE-.113, .139, LEAD)
        stile(m, .148, 0, EAVE, .191, .179, rise-.054, OAK)
        rail(m, .279, 0, EAVE+1.19, .41, 4.316, .131, OAK)


def roof(m, rng, dairy):
    rise = 4.18 if dairy else 3.416
    ridge = EAVE+rise
    m.loft([[(x, y, z) for x, z in ((-9., EAVE-.046), (0., EAVE-.046), (-4.5, ridge))]
            for y in (-4.99, 4.99)], HARL if dairy else "39_115_107_90")
    for sign in (-1, 1):
        k = len(m.p)
        skew(m, rng, rise, dairy)
        place(m, k, -4.5, sign*4.99, sign*pi/2)
        if dairy or sign > 0:
            stack(m, -4.5, sign*(4.412 if dairy else 3.11), EAVE,
                  rise+(1.028 if sign < 0 else .716), 2 if sign < 0 else 1, WHIN)
        # Two complete planes remain behind the chipped bottom slates.
        # Keep the front downpipe in ValeFaceG tucked beneath the gutter.
        end = 4.879 if dairy else 5.21
        def slope(run, height):
            return -4.5+sign*run, ridge-rise*run/4.5+height
        m.loft([[(x, y, z) for x, z in (slope(0., -.09), slope(4.808, -.09),
                                       slope(4.808, .064), slope(0., .064))]
                for y in (-end, end)], SLATE if dairy else "46_61_62_61")
        for row in range(2):
            for j in range(31-row):
                base = 4.829-.242*row+rng.uniform(-.023, .034)
                m.loft([[(x, y, z) for x, z in (slope(base, .019), slope(base, .122),
                            slope(base-.295, .072), slope(base-.295, .019))]
                        for y in (end*(2.*(j+s)/(31-row)-1.) for s in (.011, .988))],
                       rng.choice(("27_61_65_73", "27_76_75_76", "27_55_62_69")))
        lip, level = slope(4.836, -.033)
        m.tube([(lip, y, level) for y in (-end, end)], .096, PATINA, 8)
        for j in range(13):
            y = -4.67+.779*j
            m.loft([[(lip+sign*x, yy, level+z) for x, z in
                     ((-.53, -.287), (-.14, -.237), (.049, -.073), (-.53, .116))]
                    for yy in (y-.061, y+.061)], rng.choice(WOOD))
    m.tube([(-4.5, y, ridge+.063) for y in (-5.09, 5.09)], .117, LEAD, 8)


def house(m, dairy):
    rng = Random(9021 if dairy else 373)
    footing(m, rng, dairy)
    returns(m, rng, dairy)
    roof(m, rng, dairy)
    if dairy:
        # Project a small boarded porch above the original doorway.
        # The slab reaches into the wall. No freestanding posts in the step.
        for sign in (-1, 1):
            y = 1.04+sign*1.067
            rail(m, 1.148, y, 2.651, 1.24, .154, .161, OAK)
            brace(m, y, .069, 2.211, .893, 2.711, .132)
            truss(m, 1.143, y, 2.816, 1.04, 3.576, .14, OAK)
            m.loft([[(x, 1.04+sign*u, h) for u, h in
                     ((0., 3.552), (1.302, 2.594), (1.302, 2.748), (0., 3.697))]
                    for x in (-.061, 1.22)], SLATE)
        rail(m, 1.157, 1.04, 2.779, .191, 2.115, .157, BLACK)
        stile(m, 1.149, 1.04, 2.88, .172, .161, .671, OAK)
    else:
        # A framed beam oversails one gable and the pulley hangs just clear
        # of its end. Only the wheel and rope vanish with the fine fittings.
        k = len(m.p)
        rail(m, 1.521, 0, 6.533, 1.814, .237, .235, OAK)
        for s in (-1, 1):
            truss(m, .314, s*1.113, 6.384, 0., 7.171, .146, BLACK)
        brace(m, 0, .133, 7.435, 1.142, 6.729, .122)
        place(m, k, -4.5, 4.99, pi/2)


def brace(m, y, x, z, u, v, width):
    k = len(m.p)
    truss(m, width*.5, -x, z, -u, v, width)
    place(m, k, 0., y, pi/2)


def dairy_tools(m, rng):
    # Rain hood above the shelf, with unequal hand-cut slate courses.
    for y in (-4.099, -1.292):
        stile(m, .24, y, 2.184, .189, .163, 1.084, BLACK)
        rail(m, 1.093, y, 2.962, 1.038, .141, .169, OAK)
        brace(m, y, .179, 2.311, .933, 3.035, .102)
        for z in (2.301, 2.811):
            m.tube([(.237, y, z), (.268, y, z)], .033, IRON, 7, axis=(0, 1, 0))
    rail(m, .986, -2.697, 3.023, .134, 3.12, .114, BLACK)
    for i in range(3):
        count = 11+i%2
        for j in range(count):
            a = .695-.344*i
            h = rng.uniform(.0, .019)
            m.loft([[(a+t, y, 3.462+h-(a+t)*.328+v) for t, v in
                     ((-.05, 0.), (.411, 0.), (.411, .054), (-.05, .029))]
                    for y in (-4.335+(j+s)*3.262/count for s in (.012, .991))],
                   rng.choice(("27_55_57_66", "27_67_64_67", "27_71_72_76")))
    # Dasher churn. The oak staves taper inwards and have individual tops
    # under three metal hoops. The removable lid clears the split stave.
    x, y = .482, -.896
    for a in circle(16):
        height = rng.uniform(.836, .852)
        m.loft([[(x+r*cos(a+t), y+r*sin(a+t), z) for r, z in
                 ((.217, -.043), (.251, -.043), (.226, .62), (.188, height),
                  (.157, height), (.193, .62))]
                for t in (.012, .382)], rng.choice(WOOD))
    for z, r in ((.108, .255), (.586, .238), (.746, .216)):
        m.loft([[(x+v*cos(a), y+v*sin(a), z+u) for v, u in
                 ((r-.023, 0.), (r, 0.), (r-.003, .045), (r-.026, .045))]
                for a in circle(16)], IRON, True)
    m.turn(x, y, .809, [(0., .18), (.052, .21), (.087, .205), (.09, .132),
                        (.114, .123)], OAK, 16)
    m.turn(x, y, .89, [(0., .041), (.37, .033), (.451, .042),
                       (.506, .042), (.527, .035)], SALVAGE[3], 10)
    # Only the dairy leaves butter crocks upside down on the draining board.
    for x,y,r,clay in ((.529,-3.476,.134,"40_132_84_56"),(.478,-3.103,.164,"40_93_73_58"),
                       (.551,-2.559,.139,"40_143_92_66")):
        m.turn(x,y,.775,[(0,r),(.027,r),(.039,r*.86),(.152,r*1.13),
               (.194,r*1.07),(.242,r*.74),(.256,r*.73)],clay,12)
    # Spouted jug and loop handle.
    x, y, z = .487, -1.874, .774
    m.turn(x, y, z, [(0., .107), (.019, .119), (.116, .149), (.202, .139),
                     (.261, .079), (.317, .075), (.339, .094), (.364, .091),
                     (.357, .069), (.266, .051)], "40_110_78_48", 14)
    m.tube([(x, y+u, z+v) for u, v in ((.062, .302), (.156, .309), (.196, .282),
            (.209, .232), (.175, .161), (.131, .132))], .021, "40_101_69_41", 7)


def wool_tools(m, rng):
    # A sheave between two iron cheeks, with the free end made fast to
    # the hatch post. Keep the rope above the washing lines on the gables.
    k = len(m.p)
    for s in (-1, 1):
        stile(m, 1.463, s*.108, 6.099, .142, .052, .638, IRON)
    axle(m, 1.391, 0., 6.231, [(-.158, .052), (.158, .052)], PEWTER, 10)
    axle(m, 1.391, 0., 6.231, [(-.083, .189), (-.055, .199), (-.017, .174),
                               (.017, .174), (.055, .199), (.083, .189)], OAK, 16)
    m.tube([(.217, -.91, 5.171), (.635, -.648, 5.52),
            (1.201, 0., 6.231)] +
           [(1.391-.19*cos(i*pi/8), 0., 6.231+.19*sin(i*pi/8)) for i in range(1, 9)] +
           [(1.581, 0., 5.346)], .019, HEMP, 6, axis=(0, 1, 0))
    m.tube([(1.581+.057*cos(a), 0., 5.293+.057*sin(a)) for a in circle(11)],
           .013, IRON, 5, True, axis=(0, 1, 0))
    place(m, k, -4.5, 4.99, pi/2)

    # Dyed hanks at different lengths over the draining board. A twist
    # at the foot of each hank and two ties keep the strands gathered.
    for y in (-4.114, -1.185):
        stile(m, .223, y, 2.112, .196, .141, .909, TAR)
        rail(m, .72, y, 2.773, .641, .107, .112, OAK)
        brace(m, y, .138, 2.327, .599, 2.795, .087)
    m.tube([(.551, y, 2.86) for y in (-4.326, -1.007)], .06, WOOD[0], 9)
    for y, colour in ((-3.861, "36_161_129_92"), (-3.542, "36_118_54_37"),
                      (-3.273, "36_99_51_39"), (-1.817, "36_80_93_96"),
                      (-1.545, "36_174_157_128")):
        h = rng.uniform(.77, 1.188)
        for j in range(3):
            offset = .046*(j-1)
            shift = rng.uniform(-.056, .059)
            path = []
            for a in circle(12):
                t = (1.-cos(a))*.5
                x = .551+.109*sin(a)/(.38+abs(sin(a)))
                path.append((x+shift*t, y+offset+.038*sin(4.*a), 2.961-h*t))
            m.tube(path, .031, colour, 5, True, axis=(0, 1, 0))
        for t in (.27, .81):
            m.tube([(.551+.112*cos(a), y+.091*sin(a), 2.961-h*t)
                    for a in circle(10)], .014, HEMP, 5, True, axis=(0, 0, 1))
    # Turned bobbins. The yarn builds up towards the middle of a full spindle.
    for x,y,h,r,dye in ((.42,-3.08,.239,.09,"36_96_50_38"),(.598,-2.906,.189,.078,"36_168_137_102"),
                        (.47,-2.017,.266,.091,"36_80_93_96"),(.426,-1.746,.223,.059,None)):
        m.turn(x,y,.775,[(0.,r),(.023,r),(.029,.032),(h-.029,.032),
                         (h-.023,r),(h,r),(h+.009,.031)],OAK,9)
        if dye:
            m.turn(x,y,.775,[(.028,.59*r),(.046,.82*r),(.55*h,.98*r),
                             (h-.049,.79*r),(h-.028,.6*r)],dye,10)
    # Coiled rope on a small table-height stool.
    x, y = .477, -.919
    for a in circle(3):
        m.tube([(x+r*cos(a), y+r*sin(a), z) for r, z in ((.224, -.029), (.134, .53))],
               [.031, .041], OAK, 7)
    m.turn(x, y, .49, [(0., .216), (.015, .232), (.069, .233), (.083, .21)], WOOD[0], 12)
    coils = []
    for j in range(81):
        a = j*pi/8
        r = .162+.009*sin(1.2*a)
        coils.append((x+r*cos(a), y+r*sin(a), .592+.0024*j+.008*cos(3*a)))
    m.tube(coils, .023, HEMP, 5, axis=(0, 0, 1))


def drying_bay(m):
    """Slatted drying cupboard over the rear casement, sill at the origin."""
    rng = Random(39812)
    for s in (-1,1):
        y=s*.692
        stile(m,.203,y,-.76,.241,.135,2.78,OAK)
        # Two diagonal timber knees housed in the ends of the joists.
        m.loft([[(x,y+offset,z) for x,z in ((.115,-.87),(.95,-.22),
                                            (.78,-.22),(.115,-.69))]
                for offset in (-.053,.053)],BLACK)
        rail(m,1.09,y,-.289,1.17,.162,.16,OAK)
        stile(m,1.01,y,-.126,.133,.152,1.842,BLACK)
        for j in range(5):
            x=.325+j*.144
            stile(m,x,y,-.09,.135,.061,1.91-.266*x,rng.choice(WOOD))
        # A forged holdfast and the wooden peg below it.
        rail(m,1.03,y,.08,.055,.175,.21,IRON)
        m.tube([(.989,y,.153),(1.059,y,.153)],.029,BLACK,7,axis=(0,1,0))
    rail(m,1.051,0,-.16,.98,1.65,.112,WOOD[1])
    rail(m,1.06,0,1.57,.22,1.65,.135,OAK)
    for j in range(9):
        y=(j-4)*.139
        stile(m,1.014,y,-.103,.069,.132,.646+rng.uniform(-.012,.022),rng.choice(SALVAGE))
    rail(m,1.057,0,.425,.11,1.54,.129,OAK)
    for j in range(8):
        z=.623+.124*j
        m.loft([[(.91,y,z+.092),(1.04,y,z),(1.04,y,z-.035),(.91,y,z+.059)]
                for y in (-.647,.647)],rng.choice(WOOD))
    stile(m,1.073,0,.49,.093,.077,1.149,BLACK)
    # Slate courses overlap, with a half-slate at alternating verges.
    for j in range(5):
        count=6+j%2
        x=.221*j
        for i in range(count):
            y=-.916+1.832*i/count
            z=2.009-.327*x+rng.uniform(-.008,.007)
            m.loft([[(x-.042,b,z),(x+.29,b,z-.093),
                     (x+.29,b,z-.144),(x-.042,b,z-.037)]
                    for b in (y,y+1.832/count-.006)],"27_83_86_86")
    rail(m,.181,0,1.968,.21,1.92,.101,LEAD)


def build():
    result = {}
    for name, dairy in (("ValeHouseH", True), ("ValeHouseI", False),
                        ("ValeFaceDairy", True), ("ValeFaceFleece", False)):
        m = Carving()
        if name.startswith("ValeHouse"):
            house(m, dairy)
        elif dairy:
            dairy_tools(m, Random(7301))
        else:
            wool_tools(m, Random(5613))
        # Match the old settlement of the lintels in ValeFaceG.
        m.p[:] = [(x-.004*z, y, z-.002*y) for x, y, z in m.p]
        result[name] = [m.finish(name)]
    bay=Carving()
    drying_bay(bay)
    result["ValeFaceLouvre"]=[bay.finish("ValeFaceLouvre")]
    return result
