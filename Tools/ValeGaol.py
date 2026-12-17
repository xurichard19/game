"""The water gate beneath Blackthorn.

Six metre bays, with a cell on either side of a groin-vaulted passage.
The origin of a cell is at the ironwork, +Y towards its air shaft.
Watch and Sluice use the room origin at the foot of the west wall.
"""
from math import cos, sin, pi, sqrt, tau, exp
from random import Random

from Keep import Carving, circle, pointed
from KeepCloth import settle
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
RUST = "34_130_77_42"
EDGE = "34_102_94_79"
BRASS = "59_166_117_58"
OAK = ("33_77_53_36", "33_101_69_45", "33_88_63_43", "33_109_80_53")
RAG = "56_127_97_64"
SACK = "56_158_138_103"
STRAW = ("70_148_105_53", "70_192_152_85", "70_101_79_48")
FLAME = "51_255_179_56"
WAX = "53_204_173_122"
AIR = "57_93_118_127"
INK = "63_61_37_18"
PAPER = "63_211_177_118"
LEATHER = ("64_98_33_21","64_70_57_39","64_96_60_30","64_62_36_25")
GLAZE = ("62_119_64_31","62_66_91_74","62_115_96_61","62_65_51_39")
CLAY = "62_158_101_55"
WATER = "69_34_58_51"
SEAL = "64_148_34_15"
SIDES = (-1, 1)
SPRING = 3.24
SOOT = "54_43_40_37"
OXIDE = "54_89_52_32"
SILT = "54_78_68_49"
ROAN = "56_105_48_34"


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
            # The low courses and the outer corners have lost the most
            # material. Cut two facets across a spall, leaving a sound bed.
            x = rng.uniform(.025,.063)
            cut = rng.randrange(4) if rng.random() < (.51 if z0<1. else .24) else -1
            back, shoulder, arris = [], [], []
            for i,(v,z,sy,sz) in enumerate(((y+.005,z0,1,1),(end-.005,z0,-1,1),
                                           (end-.005,z1,-1,-1),(y+.005,z1,1,-1))):
                a,b = rng.uniform(.006,.028),rng.uniform(.006,.031)
                marks = [(0.,0.)]
                if i == cut:
                    marks = [(0.,rng.uniform(.047,.107)),(rng.uniform(.078,.149),0.)]
                    if i%2:
                        marks.reverse()
                for dy,dz in marks:
                    back.append((-.057,v+dy*sy*.22,z+dz*sz*.22))
                    shoulder.append((x-.026,v+dy*sy*.56,z+dz*sz*.56))
                    arris.append((x+rng.uniform(-.009,.008),v+(a+dy)*sy,z+(b+dz)*sz))
            m.loft([back,shoulder,arris],rng.choice(BLOCK))
            y = end


def fall(m, x, y, length, width, count, rng, dyes=BLOCK):
    """Loose chips and flakes washed out of the mortar around the piers."""
    for i in range(count):
        r = .014+.102*rng.random()**2
        a,b = x+rng.uniform(-length,length),y+rng.uniform(-width,width)
        flat = rng.uniform(.29,.82)
        outline = [(r*cos(t)*rng.uniform(.72,1.34),r*sin(t)*rng.uniform(.68,1.21))
                   for t in circle(rng.randint(4,6))]
        m.loft([[(a+u*k,b+v*k*flat,h+.17*u-.13*v) for u,v in outline]
                for k,h in ((.76,-.014),(1.,.013),(.59,.014+r*.36))],rng.choice(dyes))


def rushes(m,x,y,length,width,count,rng):
    # A rush has a folded triangular section and one or two broken nodes.
    # Settle the ends against the flags even where they bunch up in the middle.
    for i in range(count):
        a,b = x+length*rng.uniform(-1.,1.), y+width*rng.uniform(-1.,1.)
        t = rng.uniform(-.95,.95) if i%3 else rng.uniform(0.,tau)
        r = rng.uniform(.087,.274)
        h = rng.uniform(.019,.066)
        m.tube([(a-r*cos(t),b-r*sin(t),.008),(a,b,h),
                (a+r*cos(t+.23),b+r*sin(t+.23),.009)],
               [.002,.007,.0025],rng.choice(STRAW),3,axis=(0,0,1))


def wet_patch(m,x,y,z,w,d,rng,mat=WATER):
    # Flat puddle with a meniscus breaking up along the edge.
    edge = [(cos(t)*w*rng.uniform(.84,1.13),sin(t)*d*rng.uniform(.87,1.11))
            for t in circle(22)]
    # Recess spills into the lowest courses. At the rim some flags stand
    # proud of the surface and break up the outline of the water.
    if mat == WATER:
        z -= .006
    m.loft([[(x+a*k,y+b*k,z+h) for a,b in edge]
            for k,h in ((.86,-.017),(1.,.001),(.947,.006))],mat)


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


def masonry(m, y, span, bottom, top, seed):
    """Freestanding rubble core faced in dressed stone on both sides."""
    for side in SIDES:
        with place(m,.256*side,y,angle=pi if side<0 else 0):
            wall(m,span,bottom,top,seed+side,.265)


def portal(m, span, radius, spring, rise, height, seed):
    """Paired jambs and stone haunches, with horizontal beds up to the vault."""
    rng=Random(seed)
    arch(m,0,radius,rise,spring,.397,.337,12)
    side_start=radius+.181
    for s in SIDES:
        masonry(m,s*(span*.5+side_start)*.5,span*.5-side_start,-.036,spring,seed+s*10)
        for j in range(7):
            z=j*spring/7
            m.tablet(0,(radius+.191)*s,z,.772+rng.uniform(-.032,.025),
                     .387,spring/7-.008,rng.choice(BLOCK),.027)
        for z,h in ((-.035,.181),(spring-.148,.157)):
            m.tablet(0,(radius+.209)*s,z,.894,.472,h,SLATE,.032)
        for x in (-.371,.371):
            m.turn(x,s*(radius+.132),.114,
                   [(0,.093),(.144,.107),(.167,.072),(spring-.364,.068),
                    (spring-.322,.095),(spring-.231,.099)],TRIM,8)
        # The backing follows the curve, recessed inside the ring stones.
        m.tablet(0,s*(span*.5+side_start)*.5,spring-.04,
                 .493,span*.5-side_start+.022,rise+.4,BED,.008)
        for j in range(12):
            ends=[]
            for k in (j,j+1):
                y,z=pointed(side_start,rise+.181,k/12)
                ends.append([(x,y*s,v) for x,v in ((-.248,spring+z),(.248,spring+z),
                                                    (.248,spring+rise+.367),(-.248,spring+rise+.367))])
            m.loft(ends,BED)
        # Clip each course against the extrados, allowing a narrow overlap
        # behind the moulding. The two faces of each quoin dress the same core.
        r=radius+.221
        h=rise+.221
        curve=(r*r+h*h)/(2*r)
        def start(v):
            return max(.007,r-curve+sqrt(max(0.,curve*curve-v*v)))
        count=round(h/.394)
        for j in range(count):
            low=j*h/count
            high=(j+1)*h/count
            a,b=start(low),start(high)
            end=span*.5
            while end>a+.01:
                base=end-rng.uniform(.627,1.14)
                lo,hi=(a,b) if base-a<.36 else (base,base)
                profile=[(s*(lo+.006),spring+low+.006),(s*(end-.006),spring+low+.006),
                         (s*(end-.006),spring+high-.006),(s*(hi+.006),spring+high-.006)]
                inner=[(u+s*dy,v+dz) for (u,v),dy,dz in
                       zip(profile,(.024,-.023,-.029,.023),(.024,.018,-.019,-.023))]
                depth=rng.uniform(.283,.324)
                m.loft([[(x,u,v) for u,v in face] for x,face in
                        ((-depth,inner),(.022-depth,profile),(depth-.022,profile),(depth,inner))],
                       rng.choice(BLOCK))
                end=lo
    masonry(m,0,span,spring+rise+.221,height,seed*2)
    for x in (-.397,.397):
        m.bow(x,0,spring,radius+.242,rise+.242,.054,SLATE,16)
    for i in range(7):
        m.tablet(0,(i-3)*radius*2/7,-.056,.85,radius*2/7-.011,.063,
                 rng.choice((WALL,RIB,SLATE)),.013)


def vertical_chain(m, x, y, top, n, step=.138):
    """Oblong forge-welded links with alternating planes."""
    for j in range(n):
        z = top-step*(j+.52)
        a = .15*sin(j*1.72)+j*pi/2
        path = [(x+cos(a)*.384*step*cos(t), y+sin(a)*.384*step*cos(t),
                 z+.695*step*sin(t)) for t in circle(10)]
        m.tube(path, step*.098, RUST if j % 5 == 0 else IRON, 5, True,
               axis=(-sin(a), cos(a), 0))


def weep(m,x,y,z,distance,mat,rng,count=5):
    """A crust under an iron fitting on a face looking in +X."""
    for j in range(count):
        u=y+rng.uniform(-.103,.103)
        h=distance*rng.uniform(.26,1.)
        path=[(x+.002*sin(t*8),u+.008*sin(t*6+j)+.011*t,z-h*t)
              for t in (0.,.19,.48,.72,.91,1.)]
        width=rng.uniform(.007,.021)
        m.tube(path,[width*k for k in (.76,1.,.48,.63,.22,.055)],mat,5)


def sherds(m,x,y,seed,mat):
    """A broken glazed bowl. Pieces still show the fired clay at the rim."""
    rng=Random(seed)
    for i in range(9):
        with place(m,x+rng.uniform(-.235,.224),y+rng.uniform(-.193,.2),angle=rng.uniform(0,tau)):
            size=rng.uniform(.041,.088)
            span=rng.uniform(.42,1.28)
            m.loft([[(r*cos(a),r*sin(a),h) for r,h in
                     ((.021,.001),(.053,.007),(size+.031,.028+.004*sin(a*4)),
                      (size+.028,.038+.004*sin(a*4)),(.047,.016),(.02,.01))]
                    for a in (0.,span*.47,span)],mat)
            m.tube([(r,0.,h) for r,h in ((.022,.01),(.046,.015),(size+.028,.038))],
                   .0037,CLAY,4,axis=(0,1,0))
    wet_patch(m,x,y,.003,.322,.147,rng)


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
        # Fractures follow the exposed facet edges down the foot.
        corners = [rng.uniform(-.029,.007) for _ in range(8)]
        m.loft([[((r+corners[j])*cos(a), (r+corners[j])*sin(a),
                  z+dz+rng.uniform(-.004,.004)) for j,a in enumerate(circle(8))]
                for dz,r in ((0,.558),(.028,.602),(.349,.602),(.373,.563))],
               rng.choice(BLOCK))
    for side in SIDES:
        m.turn(.459*side,-.362,.537,[(0,.212),(.137,.206),(.192,.145),
                                     (2.134,.145),(2.23,.213),(2.374,.23)], SLATE, 8)
    m.turn(0,0,2.787,[(0,.62),(.063,.716),(.113,.714),(.157,.651),(.352,.842)],
           TRIM, 8)
    m.tablet(0,0,3.12,1.64,1.64,.198,SLATE,.043)
    m.tablet(0,0,3.299,1.51,1.51,.137,RIB,.033)
    for z in (.916,2.43):
        m.turn(0,0,z,[(0,.607),(.037,.629),(.085,.628),(.104,.61)], IRON, 8)
        m.tablet(0,-.616,z-.023,.219,.048,.151,RUST,.014)
        for s in SIDES:
            m.tube([(.062*s,-.637,z+.052),(.062*s,-.66,z+.052)],.023,EDGE,6)
    for j in range(-2,3):
        x = j*.258
        m.loft([[(x+w,y,z) for w,y in ((-r,-d),(r,-d),(r,-d+.237),(-r,-d+.237))]
                for r,d,z in ((.103,.802,3.144),(.108,.768,3.043),(.046,.588,2.902))],RIB)
    fall(m,-.412,-.83,.61,.196,13,rng)
    fall(m,.732,-.264,.24,.561,11,rng)
    # A split at the lower bed caught with an iron dog. This face is
    # sheltered from the lamps, so its joints have kept their chalk.
    for side in SIDES:
        with place(m,0,0,angle=pi/8 if side<0 else 9*pi/8):
            m.tablet(.555,0,1.234,.037,.244,.044,RUST,.006)
            for s in SIDES:
                m.tablet(.548,s*.113,1.203,.065,.046,.105,SCALE,.007)
                cutout(m,.578,s*.113,1.251,.014,EDGE)
            m.tube([(.557,.047,.986),(.558,.058,1.111),(.558,.019,1.177),
                    (.556,.043,1.286),(.557,.029,1.339)], [.004,.008,.009,.006,.002],SOOT,4)


def candle(m, x, y, z, h, r=.044):
    # Dip-wax candles have a sunken top, ragged rim and a few long drips.
    rng = Random(int(h*3812))
    m.loft([[(x+cos(t)*r*radius,y+sin(t)*r*radius,
              z+v+amp*(sin(3*t+6*h)+.44*sin(5*t))) for t in circle(13)]
            for v,radius,amp in ((0,1.34,0),(.014,1.18,.003),(.027,1.,.004),
                                  (h-.022,.97,.007),(h,.9,.012),(h-.018,.49,.004),
                                  (h-.021,.31,0))],WAX)
    for k in range(5):
        a = k*2.31
        drop = rng.uniform(.11,.79)*h
        m.tube([(x+size*r*cos(a+t),y+size*r*sin(a+t),z+h-d)
                for t,d,size in ((0,drop,.995),(.05,drop-.007,1.05),(.08,drop*.59,.97),
                                 (.04,.027,.92),(0,.014,.84))],
               [.004,.008,.007,.01,.009],WAX,5,axis=(0,1,0))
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
    for s in SIDES:
        for z in (1.429,1.946):
            m.tube([(.062*s,-.609,z),(.062*s,-.652,z)],.021,EDGE,7)
    for i in range(4):
        angle = .594+i*.641
        m.tube([(.232*cos(angle),-1.077-.232*sin(angle),1.912-j*drop)
                for j,drop in enumerate((0.,.025,.038,.034+.012*sin(i*2)))],
               [.014,.013,.007,.004],WAX,6)
    for x,y,h in ((.077,-1.091,.164),(-.068,-1.123,.266),(-.042,-.999,.113)):
        candle(m,x,y,1.884,h,.056)
    # The oldest overflow has gone grey. New drops sit over it, following
    # the underside of the dish to a few suspended, tapering fingers.
    for j in range(8):
        a=1.151+.204*j
        path=[(r*cos(a),-1.077-r*sin(a),h) for r,h in
              ((.159,1.909),(.229,1.912),(.241,1.894),(.237,1.866),
               (.216,1.827),(.199,1.796-.069*sin(j*2)**2))]
        m.tube(path,[.016,.024,.023,.018,.009,.005],WAX if j%3 else "53_153_131_91",6,
               axis=(sin(a),cos(a),0))
    rng=Random(484)
    for i in range(23):
        x,y=rng.uniform(-.233,.186),rng.uniform(-1.432,-1.123)
        r=.005+.034*rng.random()**3
        m.turn(x,y,-.008,[(0.,r),(.014,r*1.24),(.017+r*.16,r*.611)],
               "53_146_123_88",7)


def cutout(m, x, y, z, radius, material):
    """Small overlaid iron boss, facing +X."""
    m.tube([(x+d,y,z) for d in (0.,.012,.026)],[radius,radius,.57*radius],
           material,6,axis=(0,1,0))


def stave(m, x, y, bottom, top, width, rng):
    """Uneven forged section, swaged square with the corners knocked off."""
    twist = rng.uniform(-.09,.09)
    warp = rng.uniform(-.025,.021)
    path = []
    for j in range(5):
        t = j*.25
        a = twist+sin(t*pi)*rng.uniform(-.19,.19)
        r = width*rng.uniform(.92,1.06)
        path.append([(x+r*(u*cos(a)-v*sin(a))+warp*sin(t*pi),
                      y+r*(v*cos(a)+u*sin(a))+warp*sin(t*t*pi),
                      bottom+(top-bottom)*t)
                     for u,v in ((1,.69),(.69,1),(-.69,1),(-1,.69),(-1,-.69),
                                 (-.69,-1),(.69,-1),(1,-.69))])
    m.loft(path,rng.choice((IRON,SCALE,IRON,"34_85_63_48")))


def ferrule(m, x, y, z, r, mat):
    m.turn(x,y,z,[(0,r*.8),(.011,r),(.068,r*.92),(.14,r),(.147,r*.81)],mat,7)


def ironwork(m, opened):
    # Public holding pens are visible from the watch. The deep cells are
    # enclosed, with a smaller grilled light above an iron-bound oak door.
    rng = Random(554 if opened else 223)
    with place(m,0,0,angle=-pi/2):
        if opened:
            half,spring,rise=2.37,SPRING,2.76
            r=(half*half+rise*rise)/(2*half)
            for s in SIDES:
                masonry(m,s*1.731,1.464,-.032,.851,31+s)
                m.tablet(0,s*1.731,.821,.709,1.468,.128,SLATE,.022)
                for k in range(6):
                    y = s*(1.012+.242*k)
                    h = spring+sqrt(max(0.,r*r-(abs(y)+r-half)**2))+.124
                    stave(m,0,y,.874,h,.031,rng)
                    ferrule(m,0,y,.921,.053,RUST)
                for z in (1.016,2.372):
                    m.tablet(0,1.711*s,z,.123,1.525,.102,SCALE,.009)
                    for j in range(5):
                        cutout(m,.057,s*(1.017+j*.249),z+.049,.025,EDGE)
                m.tablet(0,1.003*s,-.08,.147,.137,2.88,IRON,.008)
                m.tablet(0,1.021*s,-.03,.198,.185,.214,RUST)
                for d in (.931,2.376):
                    m.tablet(0,1.026*s,d,.182,.191,.116,EDGE,.008)
                    cutout(m,.089,1.026*s,d+.054,.031,RUST)
                    cutout(m,-.112,1.026*s,d+.054,.031,RUST)
            for z in (2.569,2.767,3.921):
                m.tablet(0,0,z,.116,4.824,.083,IRON,.008)
            for i in range(-7,8):
                m.rosette(.005,i*.289,2.699,.077,0,RUST,.178,10)
        else:
            half,spring,rise=.966,2.501,1.251
            r=(half*half+rise*rise)/(2*half)
            portal(m,4.941,half,spring,rise,6.231,178)
            m.tablet(0,0,2.453,.177,2.048,.189,OAK[0],.013)
            m.tablet(0,0,3.018,.099,1.877,.084,IRON,.009)
            for i in range(11):
                m.tablet(-.091,.171*(i-5),.116,.067,.166,1.12,rng.choice(OAK),.005)
            m.tablet(.054,-.954,1.099,.14,.165,.192,RUST,.017)
        for k in range(-4,5):
            y = k*.225
            h = spring+sqrt(max(0.,r*r-(abs(y)+r-half)**2))+.154
            stave(m,0,y,2.574,h,.034,rng)
        # Door pivot on the right-hand jamb, folded back into the cell.
        for z in (.395,1.888):
            m.turn(-.053,.909,z-.048,[(0,.051),(.043,.079),(.106,.079),(.111,.068),
                                      (.226,.068),(.232,.079),(.306,.079),(.326,.051)],EDGE,10)
            m.tablet(-.049,.979,z,.161,.192,.055,RUST,.011)
        with place(m,-.053,.909,angle=-pi*.515 if opened else 0.):
            for k in range(9):
                y = -k*.223
                stave(m,0,y,.081,2.423,.035,rng)
                ferrule(m,0,y,.397,.052,EDGE if k%2 else RUST)
            for z in (.107,.48,1.179,1.956,2.336):
                m.tablet(0,-.891,z,.139,1.859,.119,IRON,.009)
                for i in range(5):
                    cutout(m,.063,-i*.445,z+.063,.028,RUST)
                    if opened:
                        cutout(m,-.087,-i*.445,z+.063,.021,EDGE)
            if opened:
                # Keep the lock body continuous on the side seen from the cot.
                m.tablet(-.077,-1.579,.974,.097,.395,.416,IRON,.032)
                for v in (-1.734,-1.424):
                    for h in (1.045,1.325):
                        cutout(m,-.146,v,h,.027,RUST)
            m.tablet(.064,-1.603,.909,.115,.426,.47,SCALE,.036)
            m.tablet(.132,-1.603,.957,.038,.352,.36,RUST)
            m.rosette(.156,-1.60,1.145,.086,0,EDGE,.239,14)
            m.tube([(.14,-1.6,1.164),(.167,-1.6,1.164)],.032,SHADOW,9,axis=(0,1,0))
            m.tablet(.163,-1.599,1.077,.012,.027,.077,SHADOW)
            m.tablet(.107,-1.128,1.082,.158,.051,.139,EDGE)
            m.rosette(.192,-1.128,1.045,.106,0,RUST,.169,15)
            if not opened:
                m.tablet(.149,-1.818,1.151,.071,.448,.079,EDGE,.008)
                m.tablet(.173,-1.809,1.061,.022,.094,.249,IRON)
                cutout(m,.184,-1.802,1.096,.021,BRASS)


def ward(m):
    """Crosswall separating the locked wards from the service cross-passage.

    The leaves swing out of the thoroughfare into the two secure ends.
    Slot windows let a porter see the next landing without opening the gate.
    """
    rng=Random(92315)
    portal(m,5.,1.554,2.473,2.006,8.13,859)
    radius=(1.554**2+2.006**2)/(2*1.554)
    for i in range(-7,8):
        y=i*.197
        top=2.473+sqrt(radius*radius-(abs(y)+radius-1.554)**2)
        stave(m,0,y,2.398,top+.064,.026,rng)
        ferrule(m,0,y,2.518,.047,RUST)
    m.tablet(0,0,2.332,.202,3.293,.181,OAK[0],.02)
    for side in SIDES:
        m.tablet(.106*side,0,2.351,.033,3.294,.095,IRON,.01)
        for y in range(-6,7):
            with place(m,.111*side,.241*y,2.402,angle=pi if side<0 else 0):
                cutout(m,0,0,0,.021,EDGE)
    for z,d in ((2.708,3.066),(3.518,2.586)):
        m.tablet(0,0,z,.105,d,.083,SCALE,.007)
    # Lookouts are deeply recessed through the load-bearing shoulders.
    for s in SIDES:
        centre=3.494*s
        masonry(m,4*s,3.,-.045,1.159,356+s)
        masonry(m,4*s,3.,2.147,8.13,285+s)
        masonry(m,2.793*s,.586,1.159,2.147,223+s)
        masonry(m,4.697*s,1.606,1.159,2.147,323+s)
        for j in SIDES:
            m.tablet(0,centre+.461*j,1.138,.724,.181,1.068,SLATE,.023)
        for z in (1.037,2.119):
            m.tablet(0,centre,z,.829,1.408,.192,RIB,.027)
        for j in range(-2,3):
            stave(m,.025,centre+.146*j,1.176,2.171,.026,rng)
        m.tablet(.023,centre,1.649,.093,.769,.067,IRON,.007)
        # The foot courses turn against the door jambs, stopping at the piers.
        m.tablet(0,s*3.526,-.029,.711,3.4,.298,SLATE,.034)
        m.tablet(0,s*3.517,.253,.783,3.411,.095,RIB,.022)
        for d in SIDES:
            with place(m,0,0,angle=pi if d<0 else 0):
                weep(m,.311,centre-.24,1.043,.67,OXIDE,rng,4)
                weep(m,.319,centre+.134,1.044,.384,SILT,rng,3)
                fall(m,.465,s*3.641,.144,.707,22,rng)
        # Hinges are built into the outer stone and line up with the straps.
        with place(m,.414,1.546*s):
            for i in range(8):
                m.tablet(.115+i*.191,0,.064+rng.uniform(-.019,.009),
                         .186,.108,2.247,rng.choice(OAK),.011)
            for z in (.259,1.211,2.004):
                m.tablet(.782,.085*s,z,1.556,.085,.188,OAK[1],.016)
                m.tablet(-.036,.113*s,z,.219,.247,.14,IRON)
                m.turn(.015,0,z-.061,[(0,.077),(.074,.09),(.279,.09),(.335,.065)],SCALE,9)
                for side in SIDES:
                    offset=.129 if side==s else .061
                    m.tablet(.703,side*offset,z+.054,1.446,.033,.086,IRON,.006)
                    for j in range(7):
                        x=.13+.194*j
                        m.tube([(x,side*(offset+d),z+.093) for d in (.006,.026,.038)],
                               [.022,.026,.012],EDGE,7)
                    with place(m,1.394,side*offset,z+.096,angle=side*pi/2):
                        m.rosette(0,0,0,.102,4,SCALE,.335,16)
            m.tablet(1.4,-.076*s,.913,.238,.071,.261,IRON,.017)
            with place(m,1.39,-.115*s,1.033,angle=-s*pi/2):
                cutout(m,0,0,0,.042,EDGE)
                m.rosette(.036,0,-.085,.09,0,RUST,.147,19)
        rushes(m,.537,s*1.934,.533,.144,21,rng)
    # Broad scuffed path below the leaves. Thin silty lines settle in the arcs.
    for s in SIDES:
        for r in (1.271,1.324,1.445):
            a=rng.uniform(.033,.435)
            path=[(.414+r*sin(a+k*.054),s*(1.546-r*cos(a+k*.054)),.007)
                  for k in range(18)]
            m.tube(path,.0038,SILT,4,axis=(0,0,1))


def blanket(m, mat, full):
    """A wool cover wrapping over the ticking and bunching at the foot."""
    cloth, lining, contact, pins = [],[],[],[]
    along,across,bend,hang = (38,23,7,6) if full else (15,10,4,3)
    for k in range(along+1):
        t = k/along
        v = -1.018+1.506*t
        top,back,floor,held = [],[],[],[]

        def vertex(u, side=0, a=0., f=0.):
            # The centre rests above the 0.52 m high sack. Folds add
            # height rather than cutting troughs through the stuffing.
            y = v+.024*sin(6*u+v)-t**3*(.083+.139*u+.031*sin(8*u))
            crest = .071*exp(-((v+.216*u-.227-.043*sin(7*u))/.095)**2)
            fold = .034*exp(-((u+.145+.13*sin(v*3.3))/.099)**2)
            fold += .025*exp(-((v-.282*u+.581)/.141)**2)
            fold += .006*(1.+sin(16*u+.83*sin(11*v)))
            surface = .529+crest+fold
            # Follow a smooth quarter circle over each timber rail.
            # Below the rail long gravity folds replace the top wrinkles.
            wave = .021*sin(14*v+side+.54*f)+.012*sin(26*v+1.07*f)
            drop = .116+.068*sin(4*v+.91*side)+.034*sin(9*v)+.069*side
            drop = max(.054,drop)
            x = u+side*(.143*sin(a)+wave*sin(a)**2*(.46+.71*f))
            y += f*(.021*sin(5*v)+.039*u)
            z = surface-.141*(1.-cos(a))-drop*f
            top.append((x,y,z))
            back.append((-side*.011*sin(a),-.011*cos(a)))
            # The lofted wool bears on the ticking, then falls freely
            # below its rounded edge. Pin the wrap at the timber rail.
            floor.append(.528-.141*(1.-cos(a)) if f==0 else .072)
            held.append(not side and abs(u)>.462)

        for i in range(hang,0,-1):
            vertex(-.463,-1,pi/2,i/hang)
        for i in range(bend,0,-1):
            vertex(-.463,-1,pi*.5*i/bend)
        for i in range(across+1):
            vertex(.463*(2*i/across-1.))
        for i in range(1,bend+1):
            vertex(.463,1,pi*.5*i/bend)
        for i in range(1,hang+1):
            vertex(.463,1,pi/2,i/hang)
        cloth.append(top)
        lining.append(back)
        contact.append(floor)
        pins.append(held)
    wool=settle(cloth,pins,floor=contact,slack=.022,drop=.034)
    rings=[]
    for row,offsets in zip(wool,lining):
        back=[(x+dx,y,z+dz) for (x,y,z),(dx,dz) in zip(row,offsets)]
        rings.append(row+back[::-1])
    m.loft(rings,mat)
    if full:
        seam=[row[-1] for row in wool]
        border=[row[-2] for row in wool]
        m.tube(seam,.007,"56_93_62_44",5)
        m.tube(border,.004,"56_145_125_96",5)
        m.tube(wool[-1],.006,"56_99_66_44",5,axis=(0,1,0))
        # A different bolt of wool was used to darn the split. Follow each
        # existing fold and bring the stitches over the perimeter.
        def stitch(i,j,h):
            x,y,z=rings[i][j+hang+bend]
            return x,y,z+h
        for i in range(9,16):
            m.loft([[stitch(row,j,0.) for j in range(12,20)]+[stitch(row,j,.005) for j in range(19,11,-1)]
                    for row in (i,i+1)],"56_107_81_49")
        for i in (9,16):
            for j in range(12,19):
                m.tube([stitch(i,j,.007),stitch(i,j+1,.008)],.0026,SACK,4,axis=(0,0,1))
        for j in (12,19):
            for i in range(9,16,2):
                m.tube([stitch(i,j,.009),stitch(i+1,j,.009)],.0026,SACK,4)
        for i,(x,y,z) in enumerate(seam):
            if i%4==1 or z<.107:continue
            m.tube([(x,y,z),(x+.009,y-.007,z-.026),(x+.013,y+.014*sin(i),z-.048-.027*cos(i))],
                   [.0038,.003,.0012],RAG,4)


def ticking(m,x,y,z,w,d,h,mat,seed,full):
    """Unevenly stuffed sack, pulled tight at the corners."""
    rng = Random(seed)
    edge = []
    for a in circle(30 if full else 14):
        u,v = cos(a),sin(a)
        edge.append((w*.5*u/abs(u or 1.)**.62,d*.5*v/abs(v or 1.)**.62,
                     .5+rng.uniform(-.071,.09)))
    m.loft([[(x+u*r,y+v*r,z+h*(t+offset*(jitter-.5))) for u,v,jitter in edge]
            for r,t,offset in ((.88,0.,0.),(.98,.163,.6),(1.,.44,.91),
                               (.966,.723,1.03),(.79,.928,.56),(.47,1.,.32))],mat)
    if full:
        m.tube([(x+u,y+v,z+h*jitter) for u,v,jitter in edge],
               .007,"56_97_81_56",5,True,axis=(0,0,1))


def slop_pail(m):
    # Hand split staves, showing individual rims and a heavy swinging bail.
    rng = Random(242)
    m.turn(0,0,.002,[(0,.134),(.037,.135)],OAK[0],12)
    for j in range(12):
        h = .31+rng.uniform(-.013,.008)
        m.loft([[(r*cos(t),r*sin(t),z) for r,z in
                 ((.139,0.),(.183,h-.01),(.179,h),(.157,h),(.113,0.))]
                for t in ((j+.012)*tau/12,(j+.987)*tau/12)],rng.choice(OAK))
    for z in (.048,.22):
        r = .138+z*.145
        m.turn(0,0,z,[(0,r+.002),(.005,r+.006),(.034,r+.011),(.04,r+.004),
                       (.036,r-.008),(.006,r-.013)],IRON,12)
    for s in SIDES:
        m.tablet(0,s*.171,.162,.084,.046,.14,RUST)
        m.tube([(0,s*d,.26) for d in (.14,.193,.21)], [.022,.026,.014], EDGE,7)
    m.tube([(.167*sin(i*pi/16),.202*cos(i*pi/16),.261-.088*sin(i*pi/16))
            for i in range(17)],.011,SCALE,7,axis=(0,0,1))
    m.turn(0,0,.105,[(0,.132),(.007,.133)],WATER,14)


def scraps(m):
    # A cloth on a peg and remnants from the last meal.
    m.tube([(-2.731,5.71,1.85),(-2.544,5.71,1.88),(-2.501,5.71,1.917)],
           [.031,.026,.029],OAK[1],8,axis=(0,0,1))
    folds = []
    for i in range(8):
        t = i/7.
        row = []
        for j in range(13):
            u = j/12-.5
            a = -2.555+.043*sin(25*u-2*t)+.071*t*t
            b = 5.71+u*(.04+.528*t**.61)+.039*sin(t*pi)
            c = 1.917-t*(1.173+.046*cos(16*u)-.344*u)
            row.append((a,b,c))
        folds.append(row)
    rag=settle(folds,[[i==0]*len(row) for i,row in enumerate(folds)],
               slack=.024,drop=.057,wind=(.19,.25,0))
    m.loft([row+[(a-.013,b,c) for a,b,c in reversed(row)] for row in rag],"56_96_81_64")
    with place(m,-1.833,2.184,-.009,angle=.64):
        m.turn(0,0,.003,[(0,.077),(.033,.097),(.082,.135),(.091,.123),(.038,.07)],GLAZE[2],18)
        m.turn(0,0,.034,[(0,.072),(.004,.073)],"65_114_68_29",13)
        m.tube([(.01,-.044,.054),(.084,-.074,.09),(.234,-.096,.016)],
               [.033,.011,.014],OAK[1],6,axis=(0,1,0))
    rng = Random(438)
    fall(m,-1.585,2.576,.23,.24,11,rng,("65_145_99_54","65_184_137_73"))
    crock(m,-2.392,2.871,-.006,.544,GLAZE[0])
    wet_patch(m,-1.923,2.115,.001,.143,.059,rng)
    wet_patch(m,-1.839,2.019,.001,.047,.023,rng)
    # A single soft shoe left under the pallet. Its open heel and missing
    # lace make it read differently from one of the guard's high boots.
    with place(m,-1.207,3.498,.002,-.67):
        outline=[(.121*cos(a),.048*(1+.29*cos(a))*sin(a)) for a in circle(18)]
        m.loft([[(x*f,y*f,h+.009*cos(a)) for a,(x,y) in zip(circle(18),outline)]
               for f,h in ((.932,.002),(1.,.014),(.981,.027))],LEATHER[3])
        m.loft([[(x*k+d,y*k,z+high*x) for x,y in outline]
               for k,d,z,high in ((.962,0,.022,0),(.966,0,.056,-.134),(.57,-.046,.104,-.27),
                                  (.492,-.046,.102,-.27),(.572,-.043,.039,0))],LEATHER[2])
        m.tube([(-.009,.026,.089),(.037,.06,.025),(.023,.139,.01),(-.059,.163,.007),
                (-.102,.124,.008)],.0046,RAG,5,axis=(1,0,0))
    fall(m,-1.331,3.22,.204,.162,15,rng,(SILT,SOOT))


def token(m,opened):
    # A strip tied around an iron bar. The two ends have torn at different
    # heights. Warp threads continue below the last intact row.
    x=-1.496 if opened else 1.738
    z=.966 if opened else 2.411
    dye=ROAN if opened else "56_122_109_83"
    for d in (-.033,.002,.033):
        m.tube([(x+.079*cos(t),.089*sin(t),z+d+.013*sin(2*t)) for t in circle(13)],
               .018,dye,5,True,axis=(0,0,1))
    for sign in SIDES:
        strips=[]
        for i in range(11):
            t=i/10
            face=[]
            for j in range(7):
                u=j/6-.5
                v=x+sign*(.101*t+.061*sin(6*t))+.101*u
                y=-.094-.041*t+.021*sin(t*9+7*u)
                h=z-.004-t*(.508+.131*sign+.024*cos(11*u)+.06*u)
                face.append((v,y,h))
            strips.append(face+[(a,b+.008,c) for a,b,c in face[::-1]])
        m.loft(strips,dye)
        for i,(a,b,c) in enumerate(face):
            m.tube([(a,b,c),(a+.009,b,c-.016),(a-.003,b+.013,c-.045+.023*sin(i))],
                   [.004,.003,.001],SACK,4)


def pallet(m, opened):
    rng = Random(6280 if opened else 7722)
    with place(m,-2.02,4.2):
        for sign in SIDES:
            for end in SIDES:
                m.tablet(sign*.465,end*1.085,-.042,.111,.107,.459,OAK[2])
            m.tablet(sign*.486,0,.182,.14,2.313,.179,OAK[1])
        for j in range(13):
            m.tablet(0,(j-6)*.172,.297,1.043,.158,.051,rng.choice(OAK),.008)
        ticking(m,0,0,.341,1.079,2.17,.173,SACK,813,opened)
        blanket(m,RAG if opened else "56_91_67_51",opened)
        with place(m,-.031,.749,angle=.156):
            ticking(m,0,0,.463,.694,.479,.221,SACK,53,opened)
        # Straw caught below the bed frame and scattered across the flags.
        rushes(m,.404,-.239,.462,1.073,122 if opened else 43,rng)
        rushes(m,.874,-.264,.661,1.5,58 if opened else 19,rng)
    with place(m,-2.16,2.35,-.007,angle=.36):
        if opened:
            slop_pail(m)
        else:
            m.turn(0,0,.005,[(0,.14),(.293,.185),(.29,.159),(.073,.118)],OAK[1],11)
            for h,r in ((.051,.149),(.221,.178)):
                m.turn(0,0,h,[(0,r),(.024,r+.004)],IRON,11)
    # Eye plates set into mortar with links hanging at the end of the cot.
    m.tablet(-2.693,4.391,1.51,.194,.272,.329,IRON)
    m.rosette(-2.536,4.391,1.634,.138,0,RUST,.184,14)
    m.tube([(-2.618,4.391,1.71),(-2.513,4.391,1.71)],.046,EDGE,8,axis=(0,1,0))
    if opened:
        vertical_chain(m,-2.48,4.391,1.521,8,.119)
    fall(m,2.363,5.219,.27,.83,17,rng)
    if opened:
        scraps(m)
        fall(m,-.514,6.133,1.563,.177,23,rng)
        fall(m,2.222,1.12,.358,.765,13,rng)
        wet_patch(m,.767,5.996,.003,.963,.232,rng)
        rushes(m,-1.253,.106,.472,.36,29,rng)
        m.tablet(-2.709,3.303,1.239,.146,1.291,.437,SLATE,.029)
        for k in range(4):
            for j in range(4):
                y = 2.746+k*.31+j*.044
                m.tube([(-2.636,y,1.359),(-2.636,y+.038,1.566+rng.random()*.027)],
                       [.008,.002],CHALK,4)
            m.tube([(-2.634,2.731+k*.31,1.56),(-2.634,2.96+k*.31,1.39)],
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
    if entrance:
        # Rust and stone washed out of the stair abutments onto the landing.
        rng = Random(322)
        for s in SIDES:
            fall(m,2.405*s,4.962,.226,.916,27,rng)
            wet_patch(m,2.238*s,3.533,.002,.353,.768,rng)
            fall(m,2.373*s,1.071,.268,.761,18,rng)
            rushes(m,s*2.322,2.5,.26,1.87,21,rng)
            with place(m,s*2.707,2.713,angle=pi if s>0 else 0):
                m.tablet(.005,0,1.36,.088,.506,.073,RUST,.007)
                for v in (-.209,.209):
                    m.tablet(.013,v,1.286,.092,.074,.234,IRON,.012)
                    cutout(m,.058,v,1.393,.017,EDGE)
                weep(m,.008,-.164,1.287,.417,OXIDE,rng)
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
            for j in range(8):
                m.tablet(.112,(j-3.5)*.698,-.041,.273,.687,.261,
                         SLATE if j%3 else BED,.038)
            for i in range(-3,4):
                m.turn(.305,i*.176,2.973,[(0,.034),(1.165,.033)],IRON,7)
                if i%2==0:weep(m,.429,i*.176,3.057,.23,OXIDE,Random(277+i),3)
            m.tablet(.334,0,3.453,.047,1.31,.075,SCALE)
    if not entrance:
        ironwork(m,opened)
        pallet(m,opened)
        token(m,opened)
        rng=Random(861+int(opened))
        for s in SIDES:
            fall(m,1.793*s,.19,.631,.207,11,rng,(SILT,OXIDE,SOOT))
            rushes(m,1.756*s,-.048,.511,.174,16,rng)
        if opened:
            sherds(m,1.714,3.51,148,GLAZE[1])
            wet_patch(m,1.084,3.714,.002,.451,.188,rng)


def books(m, x, y, z, length, height, rng):
    """Leather docket books stored on edge. Raised cords run across each spine."""
    offset = -.5*length
    while offset < length*.5-.05:
        thickness = min(length*.5-offset,rng.uniform(.055,.102))
        h = height*rng.uniform(.78,1.11)
        spine = rng.choice(LEATHER)
        with place(m,x+rng.uniform(-.036,.034),y+offset+thickness*.5,z,
                   angle=rng.uniform(-.045,.045)):
            m.tablet(-.13,0,0,.265,thickness-.003,h,spine,.008)
            m.tablet(-.141,0,h-.02,.212,.79*thickness,.022,PAPER,.004)
            for f in (.138,.73):
                m.tablet(.001,0,h*f,.015,thickness-.004,.009,BRASS,.002)
            if rng.random()<.55:
                m.tablet(.005,0,h*.504,.005,thickness*.71,.066,PAPER,.001)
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
        # Socket foot, wheel-thrown ridges and a lip pinched opposite the handle.
        m.turn(0,0,0,[(0,.108),(.012,.119),(.019,.116),(.029,.11),(.049,.127),
                      (.108,.154),(.169,.174)],CLAY,17)
        throat = ((.13,.163),(.157,.177),(.182,.179),(.201,.183),(.234,.18),
                  (.268,.17),(.292,.16),(.306,.156),(.31,.151),(.327,.137),
                  (.357,.103),(.377,.09),(.407,.081),(.433,.083),(.441,.091),
                  (.458,.1),(.473,.094),(.475,.078),(.462,.072),(.428,.071),
                  (.381,.078),(.319,.127),(.264,.153),(.171,.152))
        m.loft([[(r*cos(a)-.041*max(0.,-cos(a))**10*max(0.,(h-.412)/.06),
                  r*sin(a)+.002*sin(a*5+h*3),h+.002*sin(3*a)) for a in circle(17)]
                for h,r in throat],mat)
        m.turn(0,0,.168,[(0,.169),(.005,.177)],"62_47_32_19",16)
        m.turn(0,0,.313,[(0,.148),(.01,.141),(.01,.135),(0,.14)],CLAY,17)
        m.tube([(.146,0,.181),(.204,0,.206),(.252,0,.274),(.263,0,.346),(.241,0,.397),
                (.2,0,.408),(.159,0,.401),(.116,0,.382),(.078,0,.369)],
               [.04,.027,.022,.024,.026,.024,.025,.029,.037],mat,8,axis=(0,1,0))


def register(m):
    """An account of the prisoners. The leaves curl up over the binding."""
    leather = LEATHER[0]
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
        for row in range(14):
            x = (row-6.5)*.022
            for lo,hi in ((.12,rng.uniform(.26,.36)),(.421,rng.uniform(.57,.73)),(.812,.913)):
                if rng.random() < .115:
                    continue
                points = []
                for i in range(10):
                    t = lo+(hi-lo)*i/9
                    h = .06408+.016*sin(t*pi)+.034*t
                    points.append((x+rng.uniform(-.004,.005),s*t*edge,h))
                m.tube(points,.00124,INK if row!=0 else SEAL,3,axis=(0,0,1))
    m.tablet(0,.004,.062,.417,.015,.004,"56_99_22_13",.001)
    m.tube([(.188,.004,.064),(.209,.004,.055),(.246,.009,.012)],.007,"56_99_22_13",5,
           axis=(0,1,0))


def docket(m, mat):
    """Leather-bound volume lying flat, with a blind-tooled frame."""
    for h in (0.,.094):
        m.tablet(0,0,h,.394,.28,.012,mat,.004)
        for s in SIDES:
            m.tablet(.148*s,0,h+.011,.006,.223,.0016,BRASS,.0005)
            m.tablet(0,.109*s,h+.011,.298,.005,.0016,BRASS,.0005)
    for k in range(3):
        m.tablet(-.004+k*.001,.002,.013+.026*k,.358,.251,.026,
                 PAPER if k%2 else "63_171_137_89",.003)
    m.tablet(.173,0,.006,.051,.279,.092,mat,.019)
    for j in (-.099,-.068,.068,.099):
        m.tablet(.179,j,.006,.044,.014,.098,BRASS,.006)
    m.tablet(.198,0,.023,.003,.091,.054,LEATHER[3],.001)
    for z in (.031,.066):
        m.tablet(.201,0,z,.003,.079,.003,BRASS,.001)


def scrolls(m, count, seed):
    rng = Random(seed)
    for i in range(count):
        y = (i-(count-1)*.5)*.102
        for j in range(1+int(i<count-1)):
            with place(m,0,y+.051*j,.052+.087*j,angle=rng.uniform(-.035,.024)):
                length = rng.uniform(.151,.218)
                dye = rng.choice((PAPER,"63_191_154_99","63_174_148_101"))
                m.tube([(-length,0,0),(length,0,0)],.049,dye,11,axis=(0,1,0))
                m.tube([(length,0,0),(length+.001,0,0)],.024,INK,10,axis=(0,1,0))
                m.rosette(length,0,0,.037,0,dye,.193,13)
                m.tube([(-.026,0,0),(-.006,0,0)],.051,SEAL,10,axis=(0,1,0))


def warrant(m):
    """Folded correspondence curling apart beneath a pool of sealing wax."""
    for i in range(4):
        with place(m,.009*i,0,i*.0029,angle=.052*i):
            m.tablet(0,0,0,.327,.247,.0026,PAPER,.0008)
    corners = ((-.151,-.116,.001),(-.151,.116,.004),(-.111,.119,.009),
               (.047,.013,.022),(.042,-.022,.024),(-.091,-.122,.014))
    m.loft([[(x,y,z+h) for x,y,z in corners] for h in (.011,.014)],"63_184_141_86")
    for sign in SIDES:
        m.tube([(0,0,.038),(.081,sign*.021,.017),(.151,sign*.053,.015),
                (.192,sign*.076,.007)],.009,SEAL,5,axis=(0,0,1))
    m.turn(.013,0,.027,[(0,.036),(.008,.038),(.015,.034),(.015,.029),(.01,.026)],SEAL,13)
    m.turn(.012,0,.038,[(0,.014),(.002,.017)],"64_108_26_15",8,.46)


def quill(m):
    m.tube([(.23,.365,1.061),(.241,.408,1.188),(.285,.48,1.382),(.32,.51,1.437)],
           [.003,.004,.002,.0007],PAPER,7)
    # The two vanes are interrupted where the outer barbs have split apart.
    for sign in SIDES:
        rings = []
        for i in range(23):
            t = i/22
            x = .247+.031*t+.042*t*t
            y = .421+.089*t
            z = 1.221+.215*t
            width = sign*(.001+.033*sin(pi*t**.81))*(.24 if (i+sign)%8==0 else 1.)
            rings.append([(x+.007*u,y+width*u,z+.008*u+d)
                          for u,d in ((0.,0.),(1.,0.),(.99,.0011),(0.,.002))])
        m.loft(rings,PAPER if sign>0 else "63_174_148_118")


def writing_surface(m):
    """Warped oak strips with splintered ends and shallow knocks on the front."""
    rng = Random(229)
    for j in range(5):
        x = (j-2)*.244
        length = 1.704+rng.uniform(-.008,.011)
        spans = []
        for n in range(34):
            bevel = n in (0,33)
            y = (-length if not n else length) if bevel else -.993*length+1.986*length*(n-1)/31.
            high = .987+(.002*sin(y*3+j))-(.012 if bevel else 0.)
            lo = .891+(.012 if bevel else 0.)
            w = .119-(.011 if bevel else 0.)
            chip = rng.uniform(.014,.029) if j==4 and n in (2,12,23,27,28) else rng.uniform(.003,.008)
            spans.append([(x+u,y,z) for u,z in
                          ((-w,lo+.006),(-w+.009,lo),(w-.009,lo),(w,lo+.007),
                           (w,high-chip),(w-chip,high),(-w+.005,high),(-w,high-.005))])
        m.loft(spans,OAK[j%4])
        for s in SIDES:
            m.turn(x,1.28*s,.978,[(0,.013),(.012,.012),(.014,.009)],IRON,7)


def desk(m):
    # The cross rails receive the through-tenons of the stretcher.
    for s in SIDES:
        y = s*1.282
        m.tablet(0,y,.016,1.152,.166,.115,OAK[0])
        m.tablet(0,y,.272,.903,.134,.203,OAK[1],.022)
        m.tablet(0,y+s*.164,.211,.081,.061,.324,OAK[0],.013)
        for j in SIDES:
            m.loft([[(j*x+a*r,y+b*r,z) for a,b in
                     ((.087,.06),(.087,-.06),(.073,-.074),(-.073,-.074),
                      (-.087,-.06),(-.087,.06),(-.073,.074),(.073,.074))]
                    for x,z,r in ((.416,.087,1.),(.392,.223,1.),(.38,.229,.904),
                                  (.329,.642,.898),(.321,.668,1.),(.278,.873,1.))],OAK[2])
            m.tablet(.401*j,y,.069,.221,.186,.074,IRON,.008)
            m.tablet(.328*j,y,.649,.201,.168,.071,IRON,.008)
            m.tube([(.316*j,y+s*.098,.703),(.316*j,y-s*.098,.703)],.023,OAK[1],8)
        m.tablet(0,y,.779,1.164,.184,.131,OAK[1])
        m.tube([(0,y,.404),(0,y-s*.438,.822)],.085,OAK[2],6,axis=(1,0,0))
    m.tablet(0,0,.296,.176,3.18,.158,OAK[3])
    for side in SIDES:
        m.tablet(.342*side,0,.76,.103,2.621,.156,OAK[0],.013)
        m.tablet(.382*side,0,.777,.054,2.622,.023,OAK[1],.006)
    writing_surface(m)
    rng = Random(1518)
    for x,y,z in ((.34,-.78,1.34),(.28,1.534,1.43)):
        m.turn(x,y,.985,[(0,.105),(.014,.111),(.026,.107),(.034,.077),(.039,.071),
                         (.054,.061),(.061,.031),(.087,.025),(.101,.044),(.12,.032),
                         (.128,.093),(.149,.105),(.152,.097),(.14,.072)],BRASS,21)
        m.turn(x,y,1.117,[(0,.039),(.028,.048),(.033,.044),(.038,.049)],EDGE,16)
        candle(m,x,y,1.147,z-1.16,.031)
        wet_patch(m,x+.057,y-.084,.991,.045,.027,rng,WAX)
        for j in range(5):
            m.turn(x+rng.uniform(-.158,.123),y-rng.uniform(.062,.168),.987,
                   [(0,.009),(.004,.011),(.008,.005)],WAX,8)
    with place(m,.159,-.042,.99,angle=.172):
        register(m)
    # Thick-lipped ink well, pale split quill and loose pages nearby.
    m.turn(.23,.365,.989,[(0,.056),(.029,.069),(.061,.062),(.072,.044),(.096,.034),
                          (.104,.042),(.12,.04),(.12,.025),(.104,.021)],EDGE,10)
    quill(m)
    with place(m,.161,.723,.989,angle=-.365):
        warrant(m)
    with place(m,-.314,.36,.989,angle=-.21):
        scrolls(m,4,435)
    for i in range(3):
        with place(m,-.176,-1.137,.988+.106*i,angle=-.27*sin(i*2.19+.21)):
            docket(m,LEATHER[i])
    with place(m,-.113,1.157,.988,angle=1.024):
        crock(m,0,0,0,.797,GLAZE[1])
    m.turn(.346,1.108,.988,[(0,.049),(.017,.056),(.021,.048),(.098,.057),
                            (.114,.068),(.126,.066),(.141,.07),(.142,.061),
                            (.1,.051),(.044,.044)],GLAZE[0],18)
    m.turn(.346,1.108,1.088,[(0,.05),(.004,.053)],WATER,18)
    # Small fee coins, worn rims, a stain from the ink and a detached lid.
    for i,(x,y) in enumerate(((.192,-.538),(.235,-.498),(.281,-.514),(.302,-.432),(.42,-.512))):
        m.turn(x,y,.986,[(0,.02),(.005,.021),(.008,.019),(.008,.016),(.006,.015)],
               EDGE if i%2 else BRASS,12)
    for x,y,r in ((.214,.45,.014),(.127,.394,.019),(.18,.426,.006),(.115,.323,.006)):
        m.turn(x,y,.985,[(0,r),(.004,r*.87)],INK,9)
    m.turn(.372,.46,.987,[(0,.051),(.014,.052),(.018,.035),(.026,.019),(.048,.014)],
           BRASS,14)
    # Strokes left by the clerk testing his nib on the front rail. A little
    # ink has pooled in the joint and followed the undercut of the edge.
    for j in range(11):
        y=.328+j*.014
        w=rng.uniform(.024,.067)
        m.tube([(.471,y,.989),(.478+w*.53,y+.006,.99),(.478+w,y+.014,.989)],
               [.001,.003,.0016],INK,4,axis=(0,0,1))
    for y,h in ((.313,.064),(.335,.033),(.349,.044)):
        m.tube([(.514,y,.988),(.582,y,.987),(.603,y,.973),(.606,y,.976-h)],
               [.004,.011,.008,.002],INK,5,axis=(0,1,0))
    for j in range(24):
        x=.386+rng.uniform(-.111,.11)
        y=-.873+rng.uniform(-.094,.036)
        r=rng.uniform(.003,.011)
        m.turn(x,y,.983,[(0.,r),(.009,r*.77)],WAX if j%5 else SEAL,6)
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
                m.tablet(.234,j*1.057,-.032,.159,.123,3.019,OAK[1])
                m.tablet(.25,j*1.057,.033,.19,.174,.119,IRON)
                m.tablet(.25,j*1.057,2.736,.164,.138,.164,IRON)
                cutout(m,.332,j*1.057,2.806,.026,EDGE)
                cutout(m,.344,j*1.057,.096,.026,RUST)
            for j in range(-3,4):
                m.tablet(-.296,j*.299,.05,.053,.293,2.798,rng.choice(OAK))
            for k in range(6):
                h = .115+k*.534
                m.tablet(.041,0,h,.617,2.186,.083,OAK[2])
                m.tablet(.302,0,h-.039,.063,2.05,.052,OAK[3],.009)
                if k==5:
                    continue
                if k in (2,3):
                    books(m,.217,.421*s,h+.083,1.06,.359,rng)
                if k==3:
                    with place(m,.037,-s*.583,h+.083):
                        scrolls(m,6,37+s)
                if k in (1,2):
                    for j in range(2):
                        with place(m,.001,-s*(.377+j*.395),h+.083,angle=j*2.1):
                            crock(m,0,0,0,rng.uniform(.51,.873),rng.choice(GLAZE))
                if k==1:
                    for j in range(2 if s<0 else 3):
                        with place(m,.074,s*.471,h+.083+.106*j,angle=.083*sin(33*j+s)):
                            docket(m,rng.choice(LEATHER))
                if k==0 or k==4:
                    for j in range(2):
                        if k==4 and s<0 and j==0:
                            with place(m,.086,-.512,h+.083,angle=.04):
                                scrolls(m,7,1122)
                            continue
                        m.tablet(-.024,j-1.+.496,h+.082,.457,.903,.353,OAK[j+2])
                        m.tablet(-.023,j-.504,h+.405,.481,.914,.079,OAK[1])
                        for p in SIDES:
                            m.tablet(.213,j-.504+p*.349,h+.076,.032,.079,.404,IRON)
                            cutout(m,.231,j-.504+p*.349,h+.376,.021,RUST)
                        m.tablet(.223,j-.504,h+.246,.037,.144,.168,RUST)
                        m.rosette(.278,j-.504,h+.273,.061,0,EDGE,.173,13)
                        m.tube([(.234,j-.504,h+.337),(.287,j-.504,h+.337)],
                               .017,BRASS,6,axis=(0,1,0))
        fall(m,.862,s*3.134,.269,.891,19,rng)
    for k in range(13):
        m.tablet(.159,(k-6)*.216,.847,.154,.21,1.96+rng.uniform(-.014,.008),rng.choice(OAK))
    for z in (.854,2.756):
        m.tablet(.221,0,z,.177,2.953,.103,OAK[0])
    for s in SIDES:
        m.tablet(.224,s*1.433,.853,.165,.131,2.019,OAK[1])
        cutout(m,.303,s*1.433,1.133,.033,EDGE)
        cutout(m,.303,s*1.433,2.357,.033,EDGE)
    for z in (1.582,2.522):
        m.tablet(.225,0,z,.162,2.922,.114,OAK[0])
        for j in range(7):
            y = (j-3)*.411
            m.tube([(.297,y,z+.066),(.457,y,z+.073),(.48,y,z+.132)],.024,IRON,7,axis=(0,1,0))
            m.tablet(.241,y,z-.548,.017,.172,.096,PAPER,.005)
            cutout(m,.245,y,z-.47,.008,RUST)
            for k in range(j%4+1):
                m.tablet(.252,y+.025*(k-.5*(j%4)),z-.531,.005,.005,.036,INK,.001)
            if rng.random() < .731:
                with place(m,.409,y,z-.015,angle=sin(31*y)*.26):
                    keys(m,rng.randint(2,5),rng)
    with place(m,3.3,-.85):
        desk(m)
    for x,y,a in ((3.93,-1.37,.43),(3.51,-1.12,-.94),(4.,-1.17,-.27),(2.49,.553,-.799)):
        with place(m,x,y,.005,angle=a):
            m.tablet(0,0,.001,.288,.209,.003,PAPER,.001)
            m.loft([[(u,v,h+d) for u,v,h in
                     ((-.143,.074,.004),(-.143,.106,.042),(-.031,.106,.004))]
                    for d in (0.,.002)],PAPER)
    fall(m,3.72,-1.968,.27,.422,16,rng)
    rushes(m,1.289,-3.87,.422,.421,38,rng)
    sherds(m,1.525,2.712,938,GLAZE[2])
    # The missing key on the lower rail lies among loose straw by the
    # stool. The ring and wards rest flat on the paving.
    with place(m,2.79,.924,.01,.52):
        m.tube([(.072*cos(t),.072*sin(t),0.) for t in circle(15)],.007,BRASS,6,True,axis=(0,0,1))
        for j in range(3):
            with place(m,0,0,.004*j,1.37*j):
                m.tube([(.086+.028*cos(t),.028*sin(t),.001) for t in circle(10)],
                       .006,EDGE,5,True,axis=(0,0,1))
                m.tube([(.113,0,0),(.262,0,0)],.008,EDGE,7,axis=(0,0,1))
                m.tablet(.233,.017,-.005,.034,.037,.01,RUST,.002)
    rushes(m,2.748,.917,.299,.211,18,rng)
    # Silt caught under the grilles beside the guard station.
    for x,s in ((5,-1),(7,1),(4,1)):
        wet_patch(m,x,s*4.491,.002,rng.uniform(.392,.807),rng.uniform(.188,.417),rng)
        fall(m,x,s*4.646,.71,.438,rng.randint(8,21),rng)
        rushes(m,x-.824,s*4.965,.522,.246,13,rng)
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


def culvert(m, radius, spring, rise):
    """Three more stone arches beyond the grate. Shorten each bay in perspective."""
    profile = [(u,spring+v) for u,v in (pointed(radius,rise,i/16) for i in range(17))]
    head = profile+[(-u,h) for u,h in profile[-2::-1]]
    # Full-depth shoulders and a spandrel over the waterway.
    for s in SIDES:
        with place(m,0,s*(radius+5.62)*.5):
            wall(m,5.62-radius,-.081,8.291,128+s)
    relief(m,head+[(-radius,8.26),(radius,8.26)],(-.19,.012),BED)
    section = [(radius,.028)]+head+[(-radius,.028)]
    stations = ((.366,1.),(-.513,.961),(-1.643,.756),(-2.512,.603),(-3.22,.489))
    for i,((x,a),(y,b)) in enumerate(zip(stations,stations[1:])):
        for j,((u,z),(v,h)) in enumerate(zip(section,section[1:])):
            m.loft([[(d,scale*q,k*scale+(1.-scale)*.198+e)
                     for q,k,e in ((u,z,0),(v,h,0),(v*1.042,h,.122),(u*1.042,z,.122))]
                    for d,scale in ((x+.013,a),(y-.013,b))],SLATE if j%5 else WALL)
        with place(m,y,0,.198*(1.-b),scale=b):
            arch(m,0,2.204,3.394,spring,.207,.415,8)
            for s in SIDES:
                for k in range(6):
                    m.tablet(0,s*2.347,.024+.471*k,.431,.34,.477,BLOCK[(i+k)%5],.033)
                m.tablet(0,s*2.333,2.658,.577,.499,.173,TRIM,.024)
    # A second, more distant grate breaks up the view out to cold daylight.
    m.tablet(-3.376,0,.011,.099,2.85,3.631,"57_113_149_165")
    for i in range(-3,4):
        m.turn(-3.169,i*.271,.033,[(0,.033),(3.06,.031)],SCALE,7)
    m.tablet(-3.16,0,1.26,.093,2.36,.092,SCALE)
    m.tablet(-1.497,0,-.083,4.13,5.28,.196,WATER)
    # Black silt and mineral shelves follow the waterline down the chase.
    rng = Random(61)
    for s in SIDES:
        for i in range(19):
            x = rng.uniform(-2.873,.117)
            y = s*(2.17+.355*x+rng.uniform(-.285,.151))
            h,r = rng.uniform(.074,.191),rng.uniform(.053,.183)
            m.turn(x,y,.076,[(0,r),(.55*h,.97*r),(h,.411*r)],rng.choice((SLATE,BED)),6)


def rope(m, x, y, seed):
    """A slack length of hemp used on the winch, coiled on the pavement."""
    rng = Random(seed)
    path = []
    for j in range(106):
        t = j*tau/23
        r = .379-.00192*j+.007*sin(t*4)
        h = .022+.00043*j+rng.uniform(-.001,.001)
        path.append((x+cos(t)*r,y+sin(t)*r*.867,h))
    m.tube(path,.022,"56_121_90_54",7,axis=(0,0,1))
    m.tube([(x+.336,y+.069,.022),(x+.446,y-.004,.017),
            (x+.751,y-.136,.024),(x+.885,y-.013,.025),(x+.914,y+.071,.02)],
           .022,"56_121_90_54",7,axis=(0,0,1))


def sluice(m):
    # The grate sits a full metre behind its voussoirs. Narrow blue slits
    # throw the silhouette of the two winding wheels against the masonry.
    with place(m,39.,2.78,angle=.462):
        basket(m,9)
    with place(m,45.,-2.78,angle=-.22):
        basket(m,4)
    with place(m,48.,0.,angle=pi):
        radius, spring, rise = 2.491, 2.827, 3.599
        R = (radius*radius+rise*rise)/(2*radius)
        culvert(m,radius,spring,rise)
        rng = Random(1644)
        for j in range(-10,11):
            y = j*.234
            height = spring+sqrt(max(0.,R*R-(abs(y)+R-radius)**2))
            stave(m,.417,y,-.029,height+.108,.055,rng)
            ferrule(m,.417,y,.451,.089,RUST)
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
        m.tablet(2.482,0,-.04,.818,5.75,.056,WATER)
        for j in range(-22,23):
            m.tablet(2.481,j*.127,.02,.818,.046,.045,IRON,.012)
        for s in SIDES:
            m.tablet(2.481+s*.398,0,.017,.079,5.82,.072,RUST)
            fall(m,1.676,s*3.448,.586,.418,38,rng)
            rushes(m,2.939,s*2.531,.229,.491,37,rng)
            wet_patch(m,3.54,s*2.361,.001,.846,.361,rng)
            wet_patch(m,3.031,s*.932,.002,.322,.617,rng)
            # Water has sorted the chaff against the iron. Two lengths of
            # cord and a splintered stave lie across the bars.
            rushes(m,2.427,s*1.973,.235,.49,48,rng)
            fall(m,2.764,1.96*s,.171,.642,28,rng,(SILT,SOOT,OXIDE))
            m.tube([(2.319+.122*cos(i*.43),s*(1.22+.075*i),.067+.012*sin(i*.96))
                    for i in range(18)],.012,RAG,5,axis=(0,0,1))
            with place(m,2.611,s*1.856,.061,s*.481):
                m.tablet(0,0,0,.073,.69,.029,OAK[0],.005)
                for i in range(5):
                    x=(i-2)*.014
                    m.tube([(x,.341,.015),(x+.011,rng.uniform(.372,.531),.013)],
                           [.008,.001],OAK[i%4],4)
        rope(m,1.418,-4.239,84)
        with place(m,1.117,3.954,-.007,angle=.16):
            slop_pail(m)
        for x,s in ((4.,1),(8.,-1),(9.42,1)):
            wet_patch(m,x,s*4.568,.002,.727,.311,rng)
            fall(m,x,s*4.672,.66,.421,14,rng)
            rushes(m,x+.314,s*4.994,.52,.326,16,rng)


def build():
    kit = {}
    for part, author in (("Vault",vault),("Pier",pier),("Lamp",lamp),
                         ("Cell",cell),("Open",lambda m: cell(m,opened=True)),
                         ("Entry",lambda m: cell(m,entrance=True)),
                         ("Watch",watch),("Sluice",sluice),("Ward",ward)):
        mesh = Carving()
        author(mesh)
        name = "ValeGaol"+part
        kit[name] = [mesh.finish(name)]
    return kit
