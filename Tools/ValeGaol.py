"""The water gate beneath Blackthorn.

Six metre bays, with a cell on either side of a groin-vaulted passage.
The origin of a cell is at the ironwork, +Y towards its air shaft.
Watch and Sluice use the room origin at the foot of the west wall.
"""
from math import cos, sin, pi, sqrt, tau
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import place, relief


BED = "54_71_74_72"
SHADOW = "54_44_46_47"
WALL = "54_109_107_102"
RIB = "54_133_127_114"
TRIM = "54_158_145_127"
SLATE = "54_79_84_85"
CHALK = "54_187_182_152"
BLOCK = (WALL, RIB, "54_120_115_104", "54_99_98_92", "54_137_134_122")
IRON = "34_65_63_58"
SCALE = "34_47_45_41"
RUST = "34_111_73_47"
EDGE = "34_102_94_79"
BRASS = "59_166_117_58"
OAK = ("33_77_53_36", "33_101_69_45", "33_88_63_43", "33_109_80_53")
RAG = "56_121_102_75"
SACK = "56_137_124_103"
STRAW = ("56_130_95_52", "56_178_142_81", "56_102_78_56")
FLAME = "51_255_179_56"
WAX = "53_204_173_122"
AIR = "57_75_119_133"
INK = "56_47_35_22"
PAPER = "56_193_162_110"
SIDES = (-1, 1)
SPRING = 3.24


def wall(m, width, bottom, top, seed, depth=.24):
    """Chipped sandstone in uneven courses backed with a continuous mortar bed."""
    rng = Random(seed)
    m.tablet(-depth*.53, 0, bottom-.03, depth, width, top-bottom+.03, BED)
    n = max(1, round((top-bottom)/.43))
    for j in range(n):
        z0 = bottom+(top-bottom)*j/n+.006
        z1 = bottom+(top-bottom)*(j+1)/n-.005
        y = -.5*width
        while y < .5*width:
            end = y+rng.uniform(.6, 1.21)
            if end > .5*width-.33:
                end = .5*width
            corners = ((y+.006, z0), (end-.006, z0), (end-.006, z1), (y+.006, z1))
            arris = [(v+sy*rng.uniform(.008, .038), z+sz*rng.uniform(.009, .037))
                     for (v, z), (sy, sz) in zip(corners, ((1,1),(-1,1),(-1,-1),(1,-1)))]
            x = rng.uniform(.025, .064)
            m.loft([[(d, v, z) for v, z in line]
                    for d, line in ((-.055, corners), (x-.021, corners), (x, arris))],
                   rng.choice(BLOCK))
            y = end


def arch(m, x, width, rise, spring, depth, thickness, n=10):
    """Radial blocks with a recessed arris, open on both sides."""
    for side in SIDES:
        for j in range(n):
            rings = []
            for t in ((j+.013)/n, (j+.987)/n):
                a, h = pointed(width, rise, t)
                b, k = pointed(width+thickness, rise+thickness, t)
                rings.append([(x+dx, side*(a+(b-a)*s), spring+h+(k-h)*s)
                              for dx, s in ((-depth+.042,0),(depth-.042,0),(depth,.18),
                                            (depth,1),(-depth,1),(-depth,.18))])
            m.loft(rings, TRIM if j == n-1 else BLOCK[(j*3+side) % len(BLOCK)])
        m.tube([(x, side*y, spring+h+.024) for y, h in
                (pointed(width, rise, k/n) for k in range(n+1))], .061, RIB, 7)


def vertical_chain(m, x, y, top, n, step=.138):
    """Oblong forge-welded links with alternating planes."""
    for j in range(n):
        z = top-step*(j+.52)
        a = .15*sin(j*1.72)+j*pi/2
        path = [(x+cos(a)*.384*step*cos(t), y+sin(a)*.384*step*cos(t),
                 z+.695*step*sin(t)) for t in circle(10)]
        m.tube(path, step*.098, RUST if j % 5 == 0 else IRON, 5, True,
               axis=(-sin(a), cos(a), 0))


def vault(m):
    # Cut the four webs back to their intersections. The two elliptical
    # profiles meet at matching heights along the diagonal stone ribs.
    sweep = [(u/3., SPRING+h) for u, h in (pointed(3, 4.63, k/16) for k in range(17))]
    for sx in SIDES:
        for sy in SIDES:
            for along in (False, True):
                rings = []
                for f, z in sweep:
                    section = []
                    for a, h in ((f-.006,0),(1.002,0),(1.002,.23),(f-.006,.23)):
                        u,v = (a,f) if along else (f,a)
                        section.append((sx*3*u, sy*5.5*v, z+h))
                    rings.append(section)
                m.loft(rings, WALL if along else BED)
            spine = [(sx*3*u, sy*5.5*u, z-.092) for u, z in sweep]
            m.tube(spine, .214, RIB, 8, axis=(-sy*5.5,sx*3,0))
            m.tube([(x,y,z-.16) for x,y,z in spine], .102, SLATE, 6,
                   axis=(-sy*5.5,sx*3,0))
    for side in SIDES:
        with place(m, 0, side*5.5, angle=side*pi/2):
            # The cell roofs spring at a lower level. Fill the tympanum above.
            line = [(u, SPRING+h) for u, h in (pointed(2.42, 2.83, i/12) for i in range(13))]
            relief(m, line + [(-u,h) for u,h in line[-2::-1]] +
                   [(-3.,SPRING),(-3.,8.06),(3.,8.06),(3.,SPRING)], (-.072,.078), BED)
            arch(m, -.141, 2.37, 2.76, SPRING, .303, .472, 9)
            # Local -X is the aisle. A narrow drip course tracks the larger vault.
            for sign in SIDES:
                m.tube([(-.16, sign*u*3, z-.136) for u, z in sweep], .174, RIB, 7)
            m.rosette(-.119, 0, 6.998, .359, 0, RIB, .183, 18)
            m.rosette(-.153, 0, 6.998, .218, 4, SLATE, .186, 20)
    for side in SIDES:
        m.tube([(-3., side*5.5*u, z-.2) for u,z in sweep], .282, RIB, 8)
        m.tube([(-3., side*5.5*u, z-.44) for u,z in sweep], .104, TRIM, 6)
    m.turn(0,0,7.08,[(0,.12),(.11,.292),(.27,.232),(.47,.53),(.55,.56),(.88,.42)],
           SLATE, 12, .137)
    m.turn(0,0,7.294,[(0,.258),(.044,.289),(.1,.282)], EDGE, 12)
    m.rosette(0,0,7.002,.159,0,IRON,.21,16)


def pier(m):
    rng = Random(122)
    m.tablet(0,0,-.074,1.56,1.56,.285,SLATE,.06)
    m.turn(0,0,.198,[(0,.785),(.144,.794),(.28,.69),(.32,.723),(.38,.703)],
           RIB, 8)
    m.turn(0,0,.51,[(0,.543),(2.55,.543)], BED, 8)
    for k in range(6):
        z = .574+.384*k
        m.turn(0,0,z,[(0,.565),(.023,.596),(.354,.597),(.374,.564)],
               rng.choice(BLOCK), 8)
    for side in SIDES:
        m.turn(.459*side,-.362,.537,[(0,.212),(.137,.206),(.192,.145),
                                     (2.134,.145),(2.23,.213),(2.374,.23)], SLATE, 8)
    m.turn(0,0,2.787,[(0,.62),(.063,.716),(.113,.714),(.157,.651),(.352,.842)],
           TRIM, 8)
    m.tablet(0,0,3.12,1.64,1.64,.198,SLATE,.043)
    m.tablet(0,0,3.299,1.51,1.51,.137,RIB,.033)
    for z in (.916,2.43):
        m.turn(0,0,z,[(0,.607),(.037,.629),(.085,.628),(.104,.61)], IRON, 8)


def candle(m, x, y, z, h, r=.044):
    m.turn(x,y,z,[(0,r*1.21),(.026,r*1.02),(h-.008,r),(h,.73*r),(h-.015,.37*r)], WAX, 9)
    for k in range(3):
        a = k*2.31
        m.turn(x+r*cos(a),y+r*sin(a),z+h*.48,[(0,.004),(.015,.009),(h*.47,.007)], WAX, 5)
    m.turn(x,y,z+h-.018,[(0,.005),(.043,.004)], SCALE, 5)
    m.loft([[(x+dx+size*cos(t),y+size*sin(t),z+h+dz) for t in circle(6)]
            for dx, size, dz in ((0,.01,.012),(0,.021,.039),(-.006,.016,.069),
                                 (.014,.002,.129))], FLAME)


def lamp(m):
    m.tablet(0,-.569,1.369,.232,.109,.639,IRON,.043)
    m.tube([(0,-.58,1.421),(0,-.762,1.459),(0,-.81,1.68),(0,-1.08,1.792)],
           [.084,.064,.051,.074], EDGE, 8)
    m.tube([(0,-.57,1.798),(0,-1.08,1.802)], .041, IRON, 8)
    with place(m, 0,-.688,1.682,pi/2):
        m.rosette(0,0,0,.084,0,BRASS,.274,12)
    m.turn(0,-1.077,1.747,[(0,.083),(.064,.096),(.106,.222),(.16,.237),
                           (.169,.212),(.136,.175)], IRON, 14)
    m.turn(0,-1.077,1.866,[(0,.221),(.013,.243),(.032,.236)], BRASS, 14)
    for x,y,h in ((.077,-1.091,.164),(-.068,-1.123,.266),(-.042,-.999,.113)):
        candle(m,x,y,1.884,h,.056)


def cutout(m, x, y, z, radius, material):
    """Small overlaid iron boss, facing +X."""
    m.tube([(x+d,y,z) for d in (0.,.012,.026)],[radius,radius,.57*radius],
           material,6,axis=(0,1,0))


def ironwork(m, opened):
    # The grille descends into the stone jambs. Keep a true walk-through
    # opening at the centre for the two cells with unlatched doors.
    with place(m,0,0,angle=-pi/2):
        for s in SIDES:
            for k in range(6):
                y = s*(1.012+.242*k)
                r = (2.37**2+2.76**2)/4.74
                h = SPRING+sqrt(max(0.,r*r-(y+r-2.37)**2))+.124
                m.turn(0,y,-.038,[(0,.038),(.22,.038),(.281,.032),(h,.032)], IRON, 7)
                for z in (.262,2.545):
                    m.turn(0,y,z,[(0,.051),(.064,.058),(.116,.051)],RUST,7)
            for z in (.093,.893,2.372):
                m.tablet(0,1.711*s,z,.123,1.525,.102,SCALE)
                for j in range(5):
                    cutout(m,.057,s*(1.017+j*.249),z+.049,.025,EDGE)
            m.tablet(0,1.003*s,-.08,.147,.137,2.88,IRON)
        for k in range(-4,5):
            y = k*.225
            m.turn(0,y,2.631,[(0,.038),(3.43-.48*y*y,.035)],IRON,7)
        for z in (2.569,2.767,3.921):
            m.tablet(0,0,z,.116,4.73,.083,IRON)
        for i in range(-7,8):
            m.rosette(.005,i*.289,2.699,.085,0,RUST,.204,10)
        # Door pivot on the right-hand jamb, folded back into the cell.
        for z in (.395,1.888):
            m.turn(-.053,.909,z,[(0,.072),(.233,.069)],EDGE,8)
        with place(m,-.053,.909,angle=-pi*.515 if opened else 0.):
            for k in range(9):
                y = -k*.223
                m.turn(0,y,.059,[(0,.038),(.385,.037),(.451,.054),(.516,.038),
                                 (2.43,.038)], IRON, 7)
            for z in (.107,.48,1.179,1.956,2.336):
                m.tablet(0,-.891,z,.139,1.859,.119,IRON)
                for i in range(5):
                    cutout(m,.063,-i*.445,z+.063,.028,RUST)
            m.tablet(.064,-1.603,.909,.115,.426,.47,SCALE,.036)
            m.tablet(.132,-1.603,.957,.038,.352,.36,RUST)
            m.rosette(.156,-1.60,1.145,.086,0,EDGE,.239,14)
            m.tube([(.14,-1.6,1.164),(.167,-1.6,1.164)],.032,SHADOW,9,axis=(0,1,0))
            m.tablet(.163,-1.599,1.077,.012,.027,.077,SHADOW)
            m.tablet(.107,-1.128,1.082,.158,.051,.139,EDGE)
            m.rosette(.192,-1.128,1.045,.106,0,RUST,.169,15)


def blanket(m, x, y, z, w, length, mat, sag, seed):
    """Sackcloth with folded corners, hanging clear of the cot edge."""
    rng = Random(seed)
    rings = []
    for k in range(22):
        v = (k/21-.5)*length
        bias = rng.uniform(-.012,.014)
        row = []
        for j in range(16):
            u = (j/15-.5)*w
            edge = max(0., abs(u)-.465)
            x0 = x+u+(.69*edge if u<0. else -.69*edge)
            y0 = y+v+.033*sin(7*u)+.022*sin(17*u+3*v)
            fold = (.024*sin(27*u+sin(4*v))+.016*sin(11*u+12*v)+.012*sin(15*v)+bias)
            row.append((x0,y0,z+fold-edge*sag))
        rings.append(row + [(a,b,c-.023) for a,b,c in reversed(row)])
    m.loft(rings,mat)


def pallet(m, opened):
    rng = Random(6280 if opened else 7722)
    with place(m,-2.02,4.2):
        for sign in SIDES:
            for end in SIDES:
                m.tablet(sign*.465,end*1.085,-.042,.111,.107,.459,OAK[2])
            m.tablet(sign*.486,0,.182,.14,2.313,.179,OAK[1])
        for j in range(13):
            m.tablet(0,(j-6)*.172,.297,1.043,.158,.051,rng.choice(OAK),.008)
        m.tablet(0,0,.331,1.04,2.181,.138,RAG,.046)
        blanket(m,0,0,.491,1.137,2.18,SACK,.78,159)
        blanket(m,.061,-.24,.566,1.34,1.46,RAG if opened else "56_91_67_51",1.43,127)
        m.tablet(0,.834,.481,.662,.417,.151,SACK,.056)
        # Straw caught below the bed frame and scattered across the flags.
        for j in range(145 if opened else 56):
            x = .536+rng.uniform(-.56,.93)
            y = rng.uniform(-1.5,1.5)
            z = rng.uniform(.013,.041)+.035*max(0.,1.-abs(x-.47)*3.)
            a = rng.random()*tau
            b = rng.uniform(.042,.226)
            m.tube([(x-b*cos(a),y-b*sin(a),z),(x,y,z+rng.uniform(.004,.019)),
                    (x+b*cos(a+.22),y+b*sin(a+.22),z-.009)],
                   [.003,.007,.002],rng.choice(STRAW),3,axis=(0,0,1))
    with place(m,-2.16,2.35,angle=.36):
        m.turn(0,0,.013,[(0,.134),(.066,.17),(.305,.197),(.316,.167),(.075,.143)],
               OAK[2], 11)
        for z in (.092,.26):
            r = .164+z*.109
            m.turn(0,0,z,[(0,r),(.027,r+.003)],IRON,11)
        m.tube([(0,.21*cos(i*pi/10),.285+.202*sin(i*pi/10)) for i in range(11)],
               .009,SCALE,5)
        m.turn(.296,.277,.019,[(0,.066),(.085,.138),(.091,.127),(.026,.075)], RUST, 12)
    # Eye plates set into mortar with links hanging at the end of the cot.
    m.tablet(-2.651,4.391,1.51,.088,.272,.329,IRON)
    m.rosette(-2.536,4.391,1.634,.138,0,RUST,.184,14)
    vertical_chain(m,-2.48,4.391,1.521,8,.119)
    if opened:
        m.tablet(-2.709,3.303,1.239,.146,1.291,.437,SLATE,.029)
        for k in range(4):
            for j in range(4):
                y = 2.746+k*.31+j*.044
                m.tube([(-2.636,y,1.359),(-2.636,y+.038,1.566+rng.random()*.027)],
                       [.008,.002],CHALK,4)
            m.tube([(-2.637,2.731+k*.31,1.56),(-2.637,2.96+k*.31,1.39)],
                   [.006,.003],CHALK,4)


def call_bell(m):
    """The bell over the stair lintel has a pull cord cleated to the jamb."""
    for sign in SIDES:
        m.tablet(.337,.477*sign,5.323,.783,.164,.163,OAK[0])
        m.tablet(.525,.477*sign,5.307,.111,.181,.193,IRON)
        m.tube([(.188,.477*sign,5.017),(.563,.477*sign,5.371)],.055,OAK[1],6)
    m.tube([(.613,-.69,5.435),(.613,.936,5.435)],.054,IRON,8)
    m.tablet(.616,0,5.352,.189,.681,.177,OAK[1])
    for sign in SIDES:
        m.tablet(.613,.106*sign,5.269,.221,.067,.279,IRON)
    m.turn(.614,0,4.794,[(0,.326),(.028,.366),(.052,.36),(.076,.31),(.14,.252),
                         (.303,.197),(.411,.18),(.477,.123),(.507,.053),(.423,.037),
                         (.386,.154),(.228,.184),(.118,.228),(.043,.298)],BRASS,21)
    m.turn(.614,0,4.932,[(0,.257),(.029,.251)],"59_72_93_84",21)
    m.turn(.614,0,4.693,[(0,.021),(.055,.062),(.098,.069),(.161,.024),(.556,.023)],EDGE,10)
    m.rosette(.602,.849,5.421,.106,0,EDGE,.195,13)
    m.tube([(.601,.921,5.342),(.617,1.426,5.081),(.641,2.079,4.963),
            (.638,2.102,3.858),(.667,2.067,1.651)],.018,RAG,6)
    m.tablet(.478,2.077,1.746,.383,.071,.072,OAK[1])
    m.turn(.669,2.067,1.539,[(0,.026),(.081,.051),(.131,.031),(.179,.043)],RAG,9)


def cell(m, opened=False, entrance=False):
    # Half the depth of the common wall belongs to each neighbouring bay.
    for s in SIDES:
        with place(m,s*2.77,3.34,angle=pi if s>0 else 0):
            wall(m,6.48,-.06,3.53,341+s,.236)
            m.tablet(.044,0,.124,.142,6.414,.203,SLATE,.043)
            m.tablet(.027,0,3.018,.191,6.423,.175,RIB,.025)
        for j in range(11):
            rings = []
            for t in (j/11,(j+1)/11):
                u, z = pointed(2.77,3.07,t)
                v, k = pointed(2.975,3.267,t)
                rings.append([(s*a,y,SPRING+b) for a,y,b in
                              ((u,.03,z),(u,6.56,z),(v,6.56,k),(v,.03,k))])
            m.loft(rings,BLOCK[j%5])
    with place(m,0,3.44,angle=pi/2):
        arch(m,0,2.563,2.961,SPRING,.18,.31,8)
    with place(m,0,6.417,angle=-pi/2):
        if entrance:
            # Unbarred egress to the ascending flight.
            for s in SIDES:
                with place(m,0,s*2.407):
                    wall(m,1.183,-.045,4.641,115+s)
                m.tablet(.093,s*2.053,-.034,.48,.486,4.775,SLATE,.049)
                m.tablet(.182,s*2.06,4.343,.471,.624,.262,TRIM)
            wall(m,6.,4.588,6.57,171)
            m.tablet(.091,0,4.596,.438,4.77,.464,RIB,.054)
            call_bell(m)
        else:
            wall(m,6.,-.071,6.57,343)
            m.tablet(.101,0,2.912,.126,1.357,1.259,SHADOW)
            m.tablet(.172,0,3.018,.031,1.139,.998,AIR)
            for s in SIDES:
                m.tablet(.196,.728*s,2.937,.382,.258,1.302,SLATE,.037)
            for z in (2.814,4.083):
                m.tablet(.201,0,z,.463,1.864,.248,RIB,.037)
            for i in range(-3,4):
                m.turn(.305,i*.176,2.973,[(0,.034),(1.165,.033)],IRON,7)
            m.tablet(.334,0,3.453,.047,1.31,.075,SCALE)
    if not entrance:
        ironwork(m,opened)
        pallet(m,opened)


def books(m, x, y, z, length, height, rng):
    """Leather docket books stored on edge. Raised cords run across each spine."""
    offset = -.5*length
    while offset < length*.5-.05:
        thickness = min(length*.5-offset,rng.uniform(.055,.102))
        h = height*rng.uniform(.78,1.11)
        spine = rng.choice(("56_89_38_28","56_61_55_39","56_75_52_31"))
        with place(m,x+rng.uniform(-.024,.034),y+offset+thickness*.5,z):
            m.tablet(-.13,0,0,.265,thickness-.003,h,spine,.008)
            m.tablet(-.141,0,h-.02,.212,.79*thickness,.022,PAPER,.004)
            for f in (.138,.73,.845):
                m.tablet(.001,0,h*f,.016,thickness-.004,.014,BRASS,.003)
        offset += thickness


def keys(m, n, rng):
    """A wrought key ring and ward keys hanging by their bows."""
    m.rosette(0,0,0,.117,0,EDGE,.088,18)
    for i in range(n):
        t = (i-(n-1)*.5)*.572
        with place(m,0,.117*sin(t),-.117*cos(t),angle=.91+.371*i):
            h = rng.uniform(.144,.238)
            metal = rng.choice((BRASS,EDGE,RUST))
            m.rosette(0,0,-.031,.038,0,metal,.228,12)
            m.turn(0,0,-h-.065,[(0,.012),(.026,.012),(.039,.015),(.052,.013),
                                 (.063,.009),(h-.034,.009),(h-.021,.017),(h,.013)],metal,8)
            m.tablet(0,.024,-h-.055,.012,.046,.034,metal,.003)
            for dz in (.0,.024):
                m.tablet(0,.052,dz-h-.055,.012,.022,.01,metal,.002)


def crock(m, x, y, z, scale, mat):
    with place(m,x,y,z,scale=scale):
        m.turn(0,0,0,[(0,.11),(.039,.124),(.126,.161),(.244,.178),(.307,.149),
                      (.379,.091),(.43,.085),(.45,.107),(.472,.101),(.473,.079),
                      (.429,.068),(.39,.062),(.329,.109)],mat,15)
        m.turn(0,0,.315,[(0,.102),(.033,.092)],SHADOW,14)
        m.tube([(.149,0,.191),(.236,0,.209),(.261,0,.318),(.233,0,.394),
                (.104,0,.369),(.091,0,.355)],.022,mat,7,axis=(0,1,0))


def register(m):
    """An account of the prisoners. The leaves curl up over the binding."""
    leather = "56_82_34_25"
    rng = Random(858)
    m.tablet(0,0,0,.416,.563,.029,leather)
    for s in SIDES:
        for k in range(4):
            l = .009*k+.027
            edge = rng.uniform(.248,.269)
            rings = []
            for i in range(10):
                t = i/9
                h = l+.016*sin(t*pi)+.034*t
                rings.append([(x,s*t*edge,h+d) for x,d in
                              ((-.191,0.),(.191,0.),(.191,.009),(-.191,.009))])
            m.loft(rings,PAPER)
        for row in range(13):
            x = (row-6.5)*.024
            for lo,hi in ((.12,rng.uniform(.28,.68)),(.812,.913)):
                if rng.random() < .115:
                    continue
                points = []
                for i in range(8):
                    t = lo+(hi-lo)*i/7
                    h = .064+.016*sin(t*pi)+.034*t
                    points.append((x+rng.uniform(-.004,.004),s*t*edge,h))
                m.tube(points,.002,INK,3,axis=(0,0,1))
    m.tablet(0,.004,.062,.448,.019,.004,"56_99_22_13",.001)
    m.tube([(.188,.004,.064),(.239,.004,.055),(.268,.009,.012)],.009,"56_99_22_13",5,
           axis=(0,1,0))


def desk(m):
    # Two trestles, a foot rail and a three-board writing surface.
    for s in SIDES:
        y = s*1.282
        m.tablet(0,y,.016,1.152,.166,.115,OAK[0])
        for j in SIDES:
            m.loft([[(x+j*a,y+b,z) for a,b in ((.09,.074),(.09,-.074),(-.09,-.074),(-.09,.074))]
                    for x,z in ((j*.416,.087),(j*.278,.873))],OAK[2])
        m.tablet(0,y,.779,1.164,.184,.131,OAK[1])
    m.tablet(0,0,.296,.176,3.18,.158,OAK[3])
    for j in range(5):
        m.tablet((j-2)*.244,0,.891,.241,3.427,.096,OAK[j%4],.011)
        for s in SIDES:
            m.turn((j-2)*.244,1.28*s,.978,[(0,.019),(.012,.018)],IRON,6)
    for x,y,z in ((.34,-.78,1.34),(.28,1.64,1.43)):
        m.turn(x,y,.986,[(0,.124),(.023,.136),(.042,.14),(.05,.124),(.052,.056),
                         (.106,.031),(.124,.059),(.148,.042)],BRASS,12)
        candle(m,x,y,1.133,z-1.163,.046)
    with place(m,.159,-.042,.99,angle=.172):
        register(m)
    # Thick-lipped ink well, pale split quill and loose pages nearby.
    m.turn(.23,.365,.989,[(0,.056),(.029,.069),(.061,.062),(.072,.044),(.096,.034),
                          (.104,.042),(.12,.04),(.12,.025),(.104,.021)],EDGE,10)
    m.tube([(.23,.365,1.06),(.24,.399,1.204),(.291,.452,1.398)],
           [.004,.005,.002],PAPER,6)
    m.loft([[(x,y-d,z),(x+.007,y,z),(x,y+d,z),(x-.004,y,z)]
            for x,y,z,d in ((.247,.417,1.248,.002),(.266,.43,1.303,.024),
                            (.281,.449,1.377,.012),(.293,.452,1.405,.002))],PAPER)
    for i in range(4):
        with place(m,-.183,.694,.99+i*.004,angle=i*.106):
            m.tablet(0,0,0,.318,.257,.004,PAPER,.001)
    for i in range(3):
        with place(m,-.3,-1.136,.987+.106*i,angle=-.19*sin(i+.21)):
            m.tablet(0,0,0,.399,.273,.11,"56_80_34_18",.013)
            m.tablet(-.011,0,.02,.376,.282,.069,PAPER,.004)
    with place(m,.016,1.162,.989,angle=1.024):
        crock(m,0,0,0,.69,SLATE)
    m.turn(.346,1.03,.987,[(0,.049),(.098,.057),(.114,.073),(.141,.07),
                          (.142,.061),(.1,.051),(.044,.044)],RUST,12)
    # Three-legged stool with a hand-smoothed seat.
    m.turn(-1.01,.179,.517,[(0,.286),(.058,.301),(.073,.277)],OAK[1],16)
    for a in circle(3):
        m.tube([(-1.01+r*cos(a),.179+r*sin(a),h) for r,h in
                ((.307,.009),(.296,.041),(.281,.093),(.219,.317),(.189,.362),(.16,.561))],
               [.037,.048,.044,.034,.056,.038],OAK[0],9)


def watch(m):
    rng = Random(79)
    wall(m,11.24,-.08,8.28,621)
    for s in SIDES:
        m.tablet(.122,4.31*s,-.14,.41,.67,5.78,SLATE,.062)
        m.tablet(.168,4.31*s,3.12,.522,.849,.234,RIB)
        with place(m,.491,s*2.884):
            for j in SIDES:
                m.tablet(0,j*1.057,-.02,.548,.094,2.959,OAK[0])
            for k in range(6):
                h = .115+k*.534
                m.tablet(.041,0,h,.617,2.186,.083,OAK[2])
                if k==5:
                    continue
                if k in (2,3):
                    books(m,.217,.421*s,h+.083,1.06,.359,rng)
                if k in (1,2):
                    for j in range(2):
                        with place(m,.001,-s*(.377+j*.395),h+.083,angle=j*2.1):
                            crock(m,0,0,0,.766+j*.128,rng.choice((RUST,WALL,SLATE)))
                if k==0 or k==4:
                    for j in range(2):
                        m.tablet(-.024,j-1.+.496,h+.082,.457,.903,.353,OAK[j+2])
                        m.tablet(-.023,j-.504,h+.405,.481,.914,.079,OAK[1])
                        for p in SIDES:
                            m.tablet(.213,j-.504+p*.349,h+.076,.032,.079,.404,IRON)
                        m.tablet(.223,j-.504,h+.246,.037,.144,.168,RUST)
    for k in range(13):
        m.tablet(.159,(k-6)*.216,.847,.154,.21,1.96,rng.choice(OAK))
    for z in (1.582,2.522):
        m.tablet(.225,0,z,.162,2.922,.114,OAK[0])
        for j in range(7):
            y = (j-3)*.411
            m.tube([(.297,y,z+.066),(.457,y,z+.073),(.48,y,z+.132)],.024,IRON,7,axis=(0,1,0))
            if rng.random() < .79:
                with place(m,.409,y,z-.015,angle=sin(31*y)*.26):
                    keys(m,rng.randint(2,5),rng)
    with place(m,3.3,-.85):
        desk(m)
    # Daylight shaft through the ruined base of a circular air grate.
    m.rosette(.176,0,5.413,1.232,0,SLATE,.174,30)
    m.rosette(.321,0,5.413,1.127,0,RIB,.082,30)
    relief(m,[(1.062*cos(a),5.413+1.062*sin(a)) for a in circle(32)],(.073,.121),AIR)
    for j in range(-4,5):
        d = j*.228
        h = sqrt(1.112-d*d)
        m.turn(.239,d,5.413-h,[(0,.046),(2*h,.04)],IRON,7)
        m.tube([(.202,-h,5.413+d),(.202,h,5.413+d)],.037,SCALE,7)


def windlass(m):
    # One of the winding drums. A wheel turns the timber barrel through
    # an axle let into two oak cheeks. The hanging chain clears the wall.
    m.tablet(.352,0,-1.595,.314,.417,3.796,OAK[0])
    for z in (-1.26,.947):
        m.tablet(.348,0,z,.39,.481,.158,IRON)
    m.tube([(.34,0,0),(.521,0,0),(1.113,0,0),(1.264,0,0)],
           [.139,.145,.131,.117],OAK[1],12,axis=(0,0,1))
    for x in (.514,.827):
        m.rosette(x,0,0,.292,0,EDGE,.33,14)
        for t in circle(6):
            m.tube([(x,0,0),(x,.262*cos(t),.262*sin(t))],.052,IRON,6)
    for x in (.619,.671,.724):
        m.rosette(x,0,0,.246,0,RUST,.133,15)
    for t in circle(8):
        m.tube([(1.167,r*cos(t),r*sin(t)) for r in (.059,.314,.755,.814,.996,1.034)],
               [.092,.048,.057,.039,.053,.024],OAK[1],8)
        cutout(m,1.239,.737*cos(t),.737*sin(t),.036,EDGE)
    m.rosette(1.167,0,0,.748,0,OAK[0],.108,32)
    m.rosette(1.164,0,0,.817,0,EDGE,.029,32)
    m.rosette(1.251,0,0,.137,0,RUST,.229,16)
    vertical_chain(m,.671,.251,0,9,.171)
    vertical_chain(m,.671,-.251,4.782,28,.171)


def basket(m, links):
    """Riveted iron hampers on lifting chains above the catch drain."""
    m.turn(0,0,6.42,[(0,.131),(.119,.21),(.421,.247),(.592,.213)],SCALE,10)
    m.rosette(0,0,6.364,.131,0,EDGE,.16,14)
    vertical_chain(m,0,0,6.277,links,.163)
    pivot = 6.26-links*.163
    base = pivot-2.029
    m.rosette(0,0,pivot-.061,.124,0,RUST,.171,16)
    for a in circle(4):
        m.tube([(r*cos(a),r*sin(a),pivot-z) for r,z in
                ((.063,.132),(.297,.421),(.617,.756),(.628,.966))],.027,IRON,6,axis=(0,0,1))
    for i,a in enumerate(circle(16)):
        m.tube([(r*cos(a),r*sin(a),base+z) for r,z in
                ((.437,.024),(.481,.163),(.624,1.131),(.624,1.312))],.027,
               RUST if i%5==0 else IRON,6,axis=(-sin(a),cos(a),0))
    for z,r in ((.073,.484),(.356,.529),(.958,.619),(1.239,.647)):
        m.turn(0,0,base+z,[(0,r),(.074,r),(.074,r-.045),(0,r-.045)],EDGE,16)
    m.turn(0,0,base,[(0,.454),(.08,.489)],SCALE,16)
    for j in range(4):
        m.turn(.087*j-.13,.181*cos(7*j),base+.091,
               [(0,.155),(.141,.194),(.214-.018*j,.096)],BLOCK[j],6)


def sluice(m):
    # The grate sits a full metre behind its voussoirs. Narrow blue slits
    # throw the silhouette of the two winding wheels against the masonry.
    with place(m,39.,2.78,angle=.462):
        basket(m,9)
    with place(m,45.,-2.78,angle=-.22):
        basket(m,4)
    with place(m,48.,0.,angle=pi):
        wall(m,11.24,-.08,8.292,127)
        radius, spring, rise = 2.491, 2.827, 3.599
        R = (radius*radius+rise*rise)/(2*radius)
        profile = [(u,spring+v) for u,v in (pointed(radius,rise,i/19) for i in range(20))]
        relief(m,profile+[(-u,h) for u,h in profile[-2::-1]]+
               [(-radius,0.),(radius,0.)],(.113,.18),"57_69_116_137")
        for j in range(-10,11):
            y = j*.234
            height = spring+sqrt(max(0.,R*R-(abs(y)+R-radius)**2))
            m.turn(.417,y,-.037,[(0,.057),(.379,.052),(.511,.073),(.61,.061),
                                 (height+.134,.059)],SCALE,8)
        for h,w in ((.346,2.46),(1.313,2.46),(2.431,2.46),(3.69,2.39),
                    (4.81,1.89),(5.717,1.042)):
            m.tablet(.479,0,h,.157,w*2,.112,IRON)
            for j in range(-int(w/.468),int(w/.468)+1):
                cutout(m,.554,j*.468,h+.048,.041,RUST)
        for s in SIDES:
            for j in range(6):
                h = -.082+j*.49
                m.tablet(.606,s*2.914,h,1.229,.992,.486,BLOCK[j%5],.047)
            m.tablet(.601,s*2.918,2.668,1.356,1.203,.249,TRIM,.052)
            with place(m,0,s*4.067,1.647):
                windlass(m)
            m.tablet(.354,s*4.067,3.756,.316,.413,2.897,OAK[0])
            m.tablet(.443,s*3.963,6.174,.991,.861,.393,OAK[1],.043)
            m.tube([(.214,s*4.067,5.322),(.826,s*4.067,6.267)],.099,OAK[2],8)
            m.rosette(.928,s*3.963,6.381,.238,0,IRON,.21,21)
            cutout(m,.925,s*3.963,6.382,.073,RUST)
            m.tube([(.641,s*3.612,6.548),(.641,s*3.612,6.838),
                    (.641,s*2.936,7.272),(.641,s*.326,7.535)],.056,IRON,7)
        arch(m,.621,2.425,3.587,2.819,.548,.625,13)
        arch(m,1.13,3.016,4.145,2.819,.158,.37,14)
        m.tablet(1.279,0,6.448,.39,.844,.987,SLATE,.141)
        m.tube([(.038,0,7.521),(.719,0,7.521)],.132,EDGE,8,axis=(0,0,1))
        m.tube([(.654,-.376,7.531),(.654,.376,7.531)],.063,IRON,7)
        m.rosette(1.501,0,6.926,.326,0,RUST,.117,18)
        m.rosette(1.536,0,6.926,.259,6,BRASS,.126,24)
        m.tablet(.993,0,-.06,1.973,5.663,.348,SLATE,.066)
        for j in range(-7,8):
            m.tablet(1.699,.362*j,.233,.714,.353,.143,BLOCK[j%5],.04)
        # The catch drain lies just proud of the paved floor.
        m.tablet(2.482,0,-.04,.818,5.75,.065,SHADOW)
        for j in range(-22,23):
            m.tablet(2.481,j*.127,.02,.818,.046,.045,IRON,.012)
        for s in SIDES:
            m.tablet(2.481+s*.398,0,.017,.079,5.82,.072,RUST)


def build():
    kit = {}
    for part, author in (("Vault",vault),("Pier",pier),("Lamp",lamp),
                         ("Cell",cell),("Open",lambda m: cell(m,opened=True)),
                         ("Entry",lambda m: cell(m,entrance=True)),
                         ("Watch",watch),("Sluice",sluice)):
        mesh = Carving()
        author(mesh)
        name = "ValeGaol"+part
        kit[name] = [mesh.finish(name)]
    return kit
