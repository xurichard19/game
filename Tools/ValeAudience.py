"""The lord's high hall. Eight six-metre bays, flanked by a pair of walks.

Positive X points towards the throne. Each truss sits on a transverse pair of
piers on the 7.85 m lines. Wall pieces face south (-Y), with one open lintel
centred on the landing in the fifth bay. The gables have their own origins at
the intersections of the hall axis and the inside face of each end wall.
"""
from math import cos, sin, pi, tau, sqrt, hypot
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import place, relief, hood


MORTAR = "54_61_60_60"
WHIN = "54_99_104_108"
LIME = "54_161_153_138"
EDGE = "54_181_166_150"
PORPHYRY = "58_106_81_78"
SERPENTINE = "58_78_87_89"
PAVONAZZO = "58_160_152_139"
OAK = "33_105_66_40"
BOG = "33_68_43_32"
RUSSET = "33_132_82_46"
WAXED = "33_152_100_55"
PITCH = "33_35_24_22"
BLACK = "34_34_32_31"
GILT = "59_202_146_63"
TARNISH = "59_133_85_39"
LEAD = "34_31_33_41"
RUBY = "57_143_28_28"
AUREOLE = "57_238_180_81"
CLOUD = "57_170_179_189"
BLUE = "57_75_113_149"
SLATE = "57_53_64_83"
FOG = ("57_136_156_176", "57_148_170_183", "57_135_160_171",
       "57_162_179_192", "57_154_164_176")
QUARRY = ("54_122_120_115", "54_140_137_131", "54_154_148_134",
          "54_137_133_128", "54_122_126_132")


def masonry(m, left, right, lo, hi, seed, depth=-.076):
    """Courses with a continuous dark bed behind their chipped arrises."""
    rng = Random(seed)
    span = right-left
    m.tablet(depth-.17, (left+right)*.5, lo, .34, span+.007, hi-lo, MORTAR, .004)
    n = max(1, round((hi-lo)/.43))
    h = (hi-lo)/n
    for j in range(n):
        u = left
        while u < right:
            v = u+rng.uniform(.56, 1.22)
            if v > right-.32:
                v = right
            a = rng.uniform(.009, .027)
            b = rng.uniform(.012, .021)
            z = lo+h*j
            face = depth+rng.uniform(.041, .072)
            m.loft([[(d,y,w) for y,w in ((u+c,z+c), (v-c,z+c), (v-c,z+h-c), (u+c,z+h-c))]
                    for d,c in ((depth-.034, .005), (face-b, .005), (face, a))], rng.choice(QUARRY))
            u = v


def pier(m):
    """Bundled stone shafts on a moulded octagonal socle. Spreading leaf cap."""
    m.turn(0, 0, -.07, [(0,.962),(.395,.962),(.477,.866),(.559,.856),
                         (.616,.884),(.668,.813),(.749,.731)], WHIN, 8)
    m.turn(0, 0, .304, [(0,.951),(.036,.972),(.087,.955)], PAVONAZZO, 8)
    # A plinth carrying a stack of dressed drums. Set a recessed line
    # between the two rolls so light grazes the edge of the moulding.
    m.turn(0,0,.574,[(0,.83),(.036,.89),(.061,.89),(.093,.836),
                    (.109,.805),(.168,.802),(.187,.862),(.219,.862),(.247,.81)],PAVONAZZO,24)
    m.turn(0,0,.673,[(0,.816),(.032,.816)],TARNISH,24)
    m.turn(0, 0, .68, [(0,.78),(.16,.692),(.21,.664),(6.39,.634),
                        (6.69,.824),(6.83,.836)], SERPENTINE, 24, .062)
    for j in range(5):
        m.turn(0,0,.889+j*1.223,[(0,.658),(.012,.679),(1.202,.679),(1.215,.659)],
               SERPENTINE if j%2 else "58_89_92_91",24)
    for i, a in enumerate(circle(8)):
        x, y = cos(a), sin(a)
        d = .597 if i%2 else .628
        r = .116 if i%2 else .146
        m.turn(x*d, y*d, .565, [(0,r*1.38),(.128,r*1.36),(.207,r),(.265,r*1.19),
                (.314,r),(.409,r*.884),(6.225,r*.842),(6.255,r),(6.351,r),
                (6.409,r*.886),(6.591,r*1.38),(6.713,r*1.432)],
               PORPHYRY if i%2 else PAVONAZZO, 16)
        m.turn(x*d,y*d,.81,[(0,r*1.33),(.061,r*1.248),(.069,r*1.34),
               (.106,r*1.33),(.151,r*.99),(.182,r*1.04)],LIME,16)
        for z in (1.088, 4.34, 6.824):
            m.turn(x*d, y*d, z, [(0,r),(.016,r*1.174),(.023,r*1.174),
                    (.031,r*1.108),(.067,r*1.108),(.076,r*1.174),(.085,r*1.174),(.099,r)],
                   TARNISH if i%2 else GILT, 16)
            m.tube([(x*t,y*t,z+.049) for t in (d+r,d+1.24*r,d+1.3*r)],
                   [.028,.025,.016],BLACK,8,axis=(0,0,1))
        # A split leaf folded back on its midrib catches low firelight.
        for s in (-1, 1):
            leaf = ((.72,6.959,.021,.017),(.79,7.093,.038,.042),
                    (.89,7.227,.077,.074),(.942,7.264,.128,.046),
                    (.977,7.232,.146,.036),(.972,7.187,.156,.012))
            rings = []
            for j,(r,z,w,b) in enumerate(leaf):
                lo,hi = leaf[max(0,j-1)],leaf[min(j+1,len(leaf)-1)]
                dr,dz = hi[0]-lo[0],hi[1]-lo[1]
                # Rotate the section with the tip so the lip never turns inside out.
                k = min(.021,b*.76)/hypot(dr,dz)
                rings.append([(x*(r+dz*t*k)-y*(s*w+o),y*(r+dz*t*k)+x*(s*w+o),z-dr*t*k)
                              for t,o in ((-1,0.),(0.,-b),(1.,0.),(0.,b))])
            m.loft(rings,LIME)
    for z in (1.087,4.348,6.824):
        m.turn(0,0,z-.044,[(0,.661),(.059,.695),(.103,.714),(.155,.669)], WHIN, 16)
    m.turn(0,0,7.183,[(0,.735),(.097,.863),(.137,.889),(.194,.867),
                        (.242,.917),(.362,.953),(.445,.916)], EDGE, 8)
    m.turn(0,0,7.551,[(0,.912),(.068,.956),(.116,.935),(.17,.884)], GILT, 8)


def arcade(m):
    """A pair of arches. The voussoirs bear directly on the abaci."""
    for side in (-1,1):
        with place(m,3.,side*7.85,angle=-side*pi*.5):
            for s in (-1,1):
                for j in range(9):
                    rings = []
                    for t in ((j+.014)/9, (j+.986)/9):
                        cross = []
                        for d,r in ((-.388,0.), (.388,0.), (.46,.088), (.46,.56),
                                    (.397,.621),(-.397,.621),(-.46,.56),(-.46,.088)):
                            u,h = pointed(2.374+r,3.15+r,t)
                            cross.append((d,s*u,7.684+h))
                        rings.append(cross)
                    m.loft(rings, QUARRY[(j+2*s)%len(QUARRY)])
                # The rear fillet and face rolls stop at the same impost.
                for d,r,h,t,mat in ((.485,2.525,3.29,.097,LIME),(.497,2.674,3.456,.042,TARNISH),
                                   (.485,2.827,3.62,.074,EDGE),(-.482,2.587,3.36,.084,LIME)):
                    m.tube([(d,s*u,7.684+v) for u,v in
                            (pointed(r,h,i/12) for i in range(13))],t,mat,7)
            # A timber bressummer runs lengthwise along the arcades.
            m.tablet(0,0,11.365,.738,6.001,.44,BOG,.066)
            for z in (11.393,11.696):
                m.tablet(0,0,z,.812,6.,.087,RUSSET,.022)
            for j in range(-2,3):
                m.rosette(.379,1.035*j,11.586,.135,4,TARNISH,.204)
            m.turn(0,0,10.547,[(0,.064),(.171,.19),(.278,.17),
                                  (.413,.273),(.65,.211),(.875,.316)],GILT,8)


def ridge(y):
    return 21.3-abs(y)*10.55/12.


def timber(m, x, path, w, h, mat):
    """Hewn, chamfered beam swept in the YZ plane. Also used on curved braces."""
    rings = []
    a, b = w*.5, h*.5
    c = min(a,b)*.239
    for i,(y,z) in enumerate(path):
        p,q = path[max(0,i-1)], path[min(len(path)-1,i+1)]
        u,v = p[0]-q[0],p[1]-q[1]
        n = hypot(u,v)
        rings.append([(x+s, y-v*t/n, z+u*t/n) for s,t in
                      ((-a,-b+c),(-a+c,-b),(a-c,-b),(a,-b+c),
                       (a,b-c),(a-c,b),(-a+c,b),(-a,b-c))])
    m.loft(rings,mat)


def roof(m):
    """Two boarded slopes, running purlins and common rafters between trusses."""
    rng = Random(774)
    for s in (-1,1):
        # The bed behind the boards closes their fine gaps at the ridge.
        timber(m,3.,[(0.,21.362),(12.24*s,ridge(12.24)+.062)],6.072,.137,PITCH)
        for j in range(28):
            u = .432*j
            path = [(s*y, ridge(y)+rng.uniform(-.017,.001)) for y in (u,u+.421)]
            timber(m,3.,path,6.,.111,rng.choice((BOG,OAK,"33_89_55_40")))
        for y in (1.9,3.81,5.73,7.85,9.84,11.732):
            m.tablet(3.,y*s,ridge(y)-.411,6.,.238,.376,BOG,.027)
            m.tablet(3.,y*s,ridge(y)-.387,6.,.282,.062,WAXED)
        for j in range(1,6):
            path = [(s*y,ridge(y)-.168) for y in (.024,12.035)]
            timber(m,float(j),path,.142,.196,RUSSET if j==3 else OAK)
    m.tablet(3.,0.,20.777,6.,.391,.524,BOG,.041)
    m.tablet(3.,0.,20.794,6.,.421,.071,TARNISH)


def pendant(m, y, low):
    m.turn(0,y,low,[(0,.038),(.255,.103),(.316,.165),(.438,.128),
                      (.496,.202),(.681,.302),(.783,.281),(.828,.334),
                      (.936,.336),(1.079,.275),(1.35,.215),(1.61,.243)],RUSSET,16,.18)
    for z,r in ((.276,.168),(.81,.332),(.927,.34),(1.339,.26)):
        m.turn(0,y,low+z,[(0,r),(.047,r+.026),(.102,r)],GILT,8)
    for a in circle(8):
        path = [(r*cos(a),y+r*sin(a),low+z) for r,z in
                ((.171,.451),(.338,.628),(.377,.788),(.246,1.203))]
        m.tube(path,[.021,.042,.051,.031],TARNISH,5,axis=(-sin(a),cos(a),0.))


def truss(m):
    """Double hammerbeam. Pendants hang from posts tenoned through the arms."""
    for s in (-1,1):
        def beam(path,w,h,mat=OAK,x=0.):
            timber(m,x,[(y*s,z) for y,z in path],w,h,mat)

        m.turn(0,s*7.85,7.65,[(0,.575),(.23,.536),(.38,.447),(5.945,.395)],BOG,8)
        for z in (7.9,10.506,11.137,12.713):
            m.turn(0,s*7.85,z,[(0,.445),(.031,.481),(.204,.481),(.261,.425)],TARNISH,8)
        beam([(12.,10.257),(.04,20.782)],.644,.677,BOG)
        beam([(11.952,10.203),(.083,20.718)],.699,.145,RUSSET)
        beam([(8.18,10.739),(4.012,10.739)],.561,.624)
        beam([(8.14,10.623),(4.027,10.623)],.616,.102,TARNISH)
        beam([(4.4,10.231),(4.4,ridge(4.4)-.467)],.452,.528,BOG)
        pendant(m,s*4.4,9.171)
        for z in (11.183,13.808,16.026):
            m.tablet(0.,4.4*s,z,.527,.615,.137,GILT,.029)
        # A concave knee and a cusped infill over the hammer.
        brace = [(7.85,8.012),(7.587,8.718),(7.18,9.367),(6.713,9.844),
                 (6.081,10.254),(5.344,10.461),(4.4,10.63)]
        beam(brace,.442,.445,RUSSET)
        beam([(7.83,11.),(4.41,16.568)],.347,.39)
        beam([(7.85,11.374),(8.31,11.164),(8.943,10.462),
              (9.731,9.854),(10.76,9.569),(12.,9.413)],.423,.447)
        beam([(7.854,11.205),(7.197,11.724),(6.878,12.3),(6.68,12.837)],.337,.267)
        beam([(6.4,11.),(5.892,11.262),(5.422,11.662),(5.,12.172),(4.4,13.353)],.296,.216)
        for y,z,r in ((5.426,12.403,.579),(7.138,10.004,.368)):
            for d in (-.087,.087):
                m.rosette(d,s*y,z,r,0,RUSSET,.18,24)
                m.rosette(d,s*y,z,r*.851,4,TARNISH,.126,24)
        # The central pair meet high over the runner, leaving an open silhouette.
        tie = [(4.4,11.026),(4.241,12.478),(3.963,13.511),(3.694,14.295),
               (3.287,15.098),(2.626,15.997),(1.91,16.814),(.907,17.639),(0.,18.217)]
        beam(tie,.451,.577,RUSSET)
        for d in (-.223,.223):
            beam(brace,.092,.084,TARNISH,d)
            beam(tie,.085,.105,GILT,d)
        for y,z in ((.912,17.608),(1.848,16.783),(2.703,15.903),(3.413,14.727)):
            beam([(y,z),(y,ridge(y)-.601)],.205,.185)
    timber(m,0.,[(-4.448,16.758),(4.448,16.758)],.392,.342,BOG)
    m.turn(0.,0.,17.794,[(0,.173),(.368,.239),(2.303,.188),(3.219,.239)],BOG,8)
    pendant(m,0.,16.311)


def pointed_panel(m, left, right, r, base, spring, rise, mat, n=13):
    edge = [(r,base)]
    for j in range(n+1):
        u,v = pointed(r,rise,j/n)
        edge.append((u,spring+v))
    relief(m,edge+[(-u,z) for u,z in edge[-2::-1]],(left,right),mat)


def glass(m, y, sill, spring, r, rise, seed, bars=3):
    """Ribbed quarries, cut in diamonds. Dark optical glass behind the cames."""
    rng = Random(seed)
    with place(m,0,y):
        pointed_panel(m,.031,.095,r,sill,spring,rise,rng.choice(FOG))
        hood(m,.127,r,rise,spring,.059,LEAD,9,sill)
        hood(m,.131,r*.864,rise*.816,spring,.022,TARNISH,9,sill)
        h = spring-sill
        w = .807*r
        rows = max(3,round(h/(3.*w/bars)))
        dh,du = h/rows, 2.*w/bars
        # The continuous diagonal lead breaks up the nominally flat sheet.
        for s in (-1,1):
            for k in range(1-rows,bars):
                m.tube([(.119,s*((k+j)*du-w),sill+j*dh)
                        for j in (max(0,-k),min(rows,bars-k))],.014,LEAD,4)
            m.tablet(.121,.929*r*s,sill,.032,.12*r,h,BLUE,.006)
            for j in range(rows):
                col = (SLATE,BLUE,RUBY,BLUE,AUREOLE)[(j+seed)%5]
                relief(m,[(s*(.929*r+x*r),sill+dh*(j+.5+z))
                           for x,z in ((-.06,0.),(0.,.48),(.06,0.),(0.,-.48))],
                       (.146,.154),col)
        for j in range(rows):
            for i in range(bars):
                centre = du*(i+.5)-w
                col = rng.choice((*FOG,BLUE,CLOUD))
                if j%7 in (1,2) and i != 1:
                    col = (RUBY,AUREOLE,SLATE,BLUE)[(i+j+seed)%4]
                relief(m,[(centre+du*u,sill+dh*(j+.5+v)) for u,v in
                          ((-.44,0.),(0.,-.448),(.44,0.),(0.,.448))],(.092,.111),col)
            if j%4 == 0:
                m.tube([(.17,s*r,sill+j*dh) for s in (-1,1)],.022,LEAD,5)
            if j%7 == 2:
                # Painted roundels ringed with a black lead came.
                z=sill+dh*j
                size=min(.218,r*.44)
                for radius,dye,x in ((size,LEAD,.188),(.91*size,BLUE,.194),(.73*size,SLATE,.201)):
                    relief(m,[(radius*cos(t),z+radius*sin(t)) for t in circle(18)],(x-.005,x),dye)
                m.rosette(.212,0,z,.759*size,4,AUREOLE,.091,24)
                relief(m,[(size*.38*cos(t),z+size*.38*sin(t)) for t in circle(8)],(.206,.217),RUBY)
        tips = [(0.,spring+rise*.741),(.457*r,spring+.072*rise),
                (0.,spring-.365*r),(-.457*r,spring+.072*rise)]
        relief(m,tips,(.114,.141),RUBY if seed%3==1 else BLUE)
        m.tube([(.152,u,v) for u,v in tips],.027,LEAD,5,True)
        m.rosette(.153,0.,spring+.259*rise,.231*r,4,AUREOLE,.164,16)


def panelled(m, width, height, count, x=0.):
    """Joined oak dado with inset fielded panels and an arcade of small cusps."""
    unit = width/count
    m.tablet(x+.058,0.,.048,.164,width,height-.056,BOG,.012)
    for j in range(count):
        y = (j+.5)*unit-width*.5
        m.tablet(x+.138,y,.284,.075,unit-.164,height-.553,OAK)
        m.tablet(x+.181,y,.367,.054,unit-.239,height-.717,BOG)
        m.tablet(x+.205,y-.5*unit+.053,.116,.134,.105,height-.189,RUSSET)
        with place(m,0.,y):
            hood(m,x+.228,unit*.416,unit*.57,height-.5-unit*.516,.039,
                 RUSSET,6,.295)
        m.rosette(x+.221,y,height-.587,.154,4,TARNISH,.117,16)
        # Carve linenfolds into the base panels. Two different depths
        # leave a fine dark valley between the reeds.
        for k in (-1,0,1):
            centre=y+unit*.178*k
            length=height-1.24
            m.loft([[(x+.21+d,centre+u*unit*.074*scale,z) for u,d in
                     ((-.98,-.028),(-1.,.004),(-.64,.034),(0.,.012),
                      (.65,.034),(1.,.004),(.98,-.028))]
                    for z,scale in ((.396,.21),(.479,1.),(.373+length,.96),
                                    (.439+length,.068))],OAK if k else RUSSET)
        for z in (.322,height-.259):
            m.tube([(x+d,y-.5*unit+.053,z) for d in (.258,.281,.291)],
                   [.013,.02,.011],TARNISH,7,axis=(0,0,1))
    for z,t,h,mat in ((0.,.313,.214,BOG),(.173,.331,.087,RUSSET),
                      (height-.298,.314,.133,RUSSET),(height-.152,.389,.117,OAK),
                      (height-.182,.359,.045,TARNISH)):
        m.tablet(x+t*.54,0.,z,t,width,h,mat,.022)


def walk_window(m, sill):
    """Three silver lights in a deeply moulded, splayed reveal."""
    r = 1.722
    spring = 7.357
    pointed_panel(m,-.042,.025,r,sill,spring,2.44,SLATE)
    for j in (-1,0,1):
        y = 1.104*j
        glass(m,y,sill,spring+.68-abs(j)*1.03,.494,.913,211+17*j)
        with place(m,0,y):
            hood(m,.171,.534,.95,spring+.68-abs(j)*1.03,.056,LIME,9,sill)
    for r0,t,d,mat in ((1.681,.074,.139,WHIN),(1.82,.119,.178,LIME),
                       (1.945,.051,.222,PAVONAZZO),(2.073,.044,.291,EDGE)):
        hood(m,d,r0,2.44+r0-r,spring,t,mat,13,sill)
    for s in (-1,1):
        m.turn(.152,.552*s,sill,[(0.,.123),(.202,.092),
                        (6.937-sill,.076),(7.03-sill,.123)],PAVONAZZO,8)
        m.turn(.136,1.836*s,sill,[(0.,.191),(.351,.122),
                        (7.23-sill,.117),(7.39-sill,.175)],SERPENTINE,8)
        m.rosette(.118,1.061*s,8.057,.391,0,LIME,.114,20)
        m.rosette(.128,1.061*s,8.057,.337,4,AUREOLE,.136,20)
        m.rosette(.154,.602*s,8.796,.273,3,LIME,.167,18)
        m.tablet(.067,1.898*s,sill,.258,.402,spring-sill,WHIN)
    m.rosette(.124,0.,9.264,.243,4,LIME,.239,20)
    m.tablet(.107,0,sill-.234,.61,4.354,.228,PAVONAZZO,.052)
    m.tablet(.113,0,sill-.319,.43,4.151,.11,LIME,.027)


def wall(m, opening=False):
    with place(m,0.,0.,angle=-pi*.5):
        left = 1.817
        if opening:
            for side in (-1,1):
                masonry(m,*sorted([left*side,3.*side]),-.07,4.63,177+side)
                m.tablet(-.141,2.03*side,0.,.814,.433,4.622,WHIN,.043)
                m.turn(.239,2.019*side,0.,[(0.,.198),(.39,.198),(.492,.147),
                        (4.164,.148),(4.323,.205),(4.421,.197),(4.515,.256)],
                       PAVONAZZO,10)
                m.turn(.235,2.019*side,4.226,[(0.,.168),(.104,.21),(.169,.169)],GILT,10)
            m.tablet(-.123,0.,4.603,1.022,4.702,.285,EDGE,.074)
            m.tablet(.113,0.,4.916,.448,4.728,.241,WHIN,.032)
            m.rosette(.363,0.,5.017,.224,6,GILT,.177)
        else:
            masonry(m,-3.,3.,-.07,2.521,98)
            panelled(m,5.909,1.889,7)
        sill = 5.581 if opening else 2.673
        masonry(m,-3.,3.,4.64 if opening else 2.521,11.177,318 if opening else 304)
        walk_window(m,sill)
        for s in (-1,1):
            # At the bay joint two half-sized piers flank a central groove.
            y = 2.821*s
            m.tablet(.029,y,0.,.416,.334,10.818,WHIN,.035)
            m.turn(.22,y,0.,[(0.,.167),(.439,.162),(.497,.12),
                             (8.845,.111),(9.16,.151),(9.218,.154)],LIME,8)
            for z in (.488,1.747,4.299,7.195,8.893):
                m.turn(.22,y,z,[(0.,.129),(.066,.167),(.12,.153)],TARNISH,8)
            m.tablet(.087,y,9.01,.57,.344,.727,PAVONAZZO,.042)
        for z,d,h,mat in ((10.18,.354,.182,WHIN),(10.35,.391,.149,OAK),
                          (10.474,.408,.078,TARNISH)):
            m.tablet(.114,0,z,d,6.,h,mat)


def gable(m, seed):
    # A dark backing enters both roof slopes above the exposed boarding.
    masonry(m,-12.06,12.06,-.06,10.78,seed)
    relief(m,[(-12.26,10.556),(12.26,10.556),(0.,21.458)],(-.384,-.067),WHIN)
    for i in range(23):
        z = 10.78+.449*i
        r = (21.3-z)*12./10.55
        if r > .46:
            masonry(m,-r,r,z,z+.45,seed+22*i+3,-.092)
    for side in (-1,1):
        # Narrow shafts take the weight of the archivolt flanking the throne.
        for y,h in ((5.58,14.727),(10.568,10.048)):
            m.tablet(.062,y*side,0.,.482,.842,h+.571,WHIN,.048)
            for j in (-1,0,1):
                r = .18 if j==0 else .123
                x = .336 if j==0 else .272
                m.turn(x,(y+.313*j)*side,0.,[(0,r*1.44),(.506,r*1.44),
                              (.705,r),(.852,r*1.212),(.935,r),(h-.211,r),
                              (h-.07,r*1.482),(h+.167,r*1.482)],PAVONAZZO if j==0 else LIME,8)
            for z in (.78,3.637,6.452,9.882,h+.204):
                m.tablet(.133,y*side,z,.756,1.21,.18,LIME,.037)
                m.tablet(.137,y*side,z+.102,.803,1.24,.071,TARNISH,.027)
        # Two narrow lancets light each of the outer walks.
        with place(m,0.,9.154*side):
            glass(m,0.,2.764,7.495,.729,1.699,seed+side,4)
            hood(m,.215,.825,1.843,7.495,.096,LIME,10,2.7)
            hood(m,.244,.945,2.02,7.495,.051,EDGE,10,2.703)
            m.tablet(.141,0.,2.587,.564,2.188,.192,PAVONAZZO,.022)
        with place(m,0.,9.928*side):
            panelled(m,3.822,1.881,5)


def glass_sun(m):
    """The crest in the painted east light lies on the axis of the chair."""
    with place(m,0.,0.,13.832):
        for j,theta in enumerate(circle(24)):
            # Long and short rays set in separate strips of dark gap glass.
            outer = 1.89 if j%2 else 2.32
            def at(u, r):
                t = theta+u
                return r*cos(t), r*sin(t)
            d = pi/26
            tip = [at(-d,1.15),at(0.,outer),at(d,1.15)]
            relief(m,tip,(.274,.296),LEAD)
            relief(m,[at(-.68*d,1.154),at(0.,outer-.111),at(.68*d,1.154)],
                   (.307,.323),AUREOLE if j%2==0 else RUBY)
        for x,r,mat in ((.334,1.246,BLACK),(.349,1.17,AUREOLE),
                        (.367,.982,SLATE),(.386,.881,AUREOLE)):
            relief(m,[(r*cos(t),r*sin(t)) for t in circle(40)],(x-.012,x),mat)
        m.rosette(.38,0.,0.,1.171,0,TARNISH,.04,40)
        m.rosette(.393,0.,0.,.949,0,GILT,.043,40)
        m.rosette(.396,0.,0.,.88,0,BLACK,.035,40)
        for i,t in enumerate(circle(16)):
            r = 1.093
            m.tube([(.341,r*cos(t),r*sin(t)),(.422,r*cos(t),r*sin(t))],.043,
                   RUBY if i%2 else LEAD,6,axis=(0.,1.,0.))
        # A circlet with one tall taper and two leaves on the rim.
        contour = [(0.,.591),(.173,.165),(.362,.06),(.647,.318),(.452,-.313),
                   (.394,-.363),(.344,-.485)]
        relief(m,contour+[(-y,z) for y,z in contour[:0:-1]],(.398,.451),LEAD)
        m.tube([(.451,y,-.342+.045*cos(y*3.67)) for y in (-.451,-.24,0.,.24,.451)],
               .032,GILT,5)
        for y,z in ((0.,.586),(-.643,.316),(.643,.316)):
            relief(m,[(y+u,z+v) for u,v in ((0.,.117),(.067,0.),(0.,-.12),(-.067,0.))],
                   (.419,.437),BLACK)
        relief(m,[(0,.163),(.127,-.06),(0.,-.258),(-.127,-.06)],(.457,.481),RUBY)


def thorn_tree(m):
    """Hand-forged branching mullions. Barbs remain clear of the crest."""
    rng = Random(32204)

    def branch(nodes, s, x, count):
        path = [(x,s*y,z) for y,z,r in nodes]
        m.tube(path,[r for y,z,r in nodes],BLACK,8)
        m.tube([(x+r,s*y,z) for y,z,r in nodes],[r*.162 for y,z,r in nodes],TARNISH,5)
        for j in range(count):
            a,b = nodes[j%(len(nodes)-1):j%(len(nodes)-1)+2]
            u = rng.uniform(.31,.77)
            y,z,r = [p*(1.-u)+q*u for p,q in zip(a,b)]
            dy,dz = b[0]-a[0],b[1]-a[1]
            length = hypot(dy,dz)
            dy,dz = dy/length,dz/length
            sign = 1. if j%2 else -1.
            d = 1.54*r+.13
            claw = [(x,s*(y+t*dy-sign*w*dz),z+t*dz+sign*w*dy) for t,w in
                    ((0.,r*.39),(.042,d*.54),(.171,d*.914),(.326,d))]
            m.tube(claw,[r*.71,r*.49,r*.263,.006],BLACK,6)

    for s in (-1,1):
        branch([(.13,6.76,.274),(.292,7.611,.237),(.168,8.406,.229),
                (.446,9.165,.214),(1.199,9.914,.185),(1.815,10.438,.153),
                (2.151,11.092,.144),(2.515,11.785,.107),(2.561,12.461,.092),
                (2.802,13.19,.076),(3.45,13.849,.018)],s,.441,10)
        branch([(.42,9.038,.148),(.379,9.843,.133),(.731,10.67,.111),
                (.681,11.138,.1),(1.095,11.75,.074),(1.779,12.443,.01)],s,.428,5)
        branch([(1.273,9.997,.118),(1.846,10.042,.106),(2.967,10.279,.073),
                (3.442,10.854,.059),(4.304,11.166,.021)],s,.432,4)
        branch([(2.517,11.838,.097),(2.921,12.044,.087),(3.524,12.174,.071),
                (3.993,12.8,.021)],s,.41,3)
        branch([(2.588,12.458,.079),(2.449,13.996,.063),(2.027,15.208,.052),
                (2.376,15.962,.013)],s,.416,3)
        branch([(.161,8.134,.145),(1.167,8.402,.117),(1.834,8.708,.082),
                (2.45,9.457,.052),(3.289,9.658,.012)],s,.457,4)


def great_light(m):
    """Seven blades behind the crown. The middle quarry is left for the sun."""
    pointed_panel(m,-.04,.031,4.332,6.789,11.743,5.896,SLATE,24)
    for i in range(-3,4):
        y = 1.204*i
        h = (17.376,16.544,15.413,13.918)[abs(i)]
        glass(m,y,6.856,h-1.212,.564,1.212,140+abs(i),3)
        with place(m,0.,y):
            hood(m,.147,.589,1.251,h-1.212,.058,WHIN,10,6.86)
        if i > -3:
            m.turn(.175,y-.602,6.882,[(0.,.129),(.219,.082),
                       ((15.32,14.27,13.11,11.87)[max(abs(i),abs(i-1))]-6.87,.061)],LEAD,7)
    for r,d,w,mat in ((4.302,.175,.133,WHIN),(4.484,.211,.101,LIME),
                      (4.602,.241,.058,TARNISH),(4.72,.247,.106,PAVONAZZO),
                      (4.877,.267,.062,EDGE)):
        hood(m,d,r,5.834+r-4.302,11.743,w,mat,18,6.789)
    for s in (-1,1):
        for j in range(17):
            u,v = pointed(4.933,6.482,(j+.5)/17)
            m.rosette(.223,s*u,11.743+v,.109,4,TARNISH,.206,16)
    m.tablet(.132,0.,6.372,.762,10.147,.378,WHIN,.061)
    m.tablet(.147,0.,6.69,.887,10.216,.205,PAVONAZZO,.046)
    glass_sun(m)
    thorn_tree(m)


def crown(m):
    with place(m,0.,0.,angle=pi):
        gable(m,453)
        great_light(m)
        panelled(m,10.387,2.315,11)
        # The blind arcade gathers the light of the braziers under the great light.
        for j in range(-3,4):
            with place(m,0.,j*1.444):
                pointed_panel(m,.024,.143,.586,2.157,4.813,1.162,BOG)
                pointed_panel(m,.131,.177,.468,2.227,4.712,1.039,PITCH)
                hood(m,.193,.533,1.043,4.753,.051,RUSSET,9,2.206)
                hood(m,.211,.641,1.272,4.822,.071,EDGE,10,2.274)
                m.rosette(.219,0.,4.859,.373,4,TARNISH,.104,20)
                for s in (-1,1):
                    m.turn(.248,s*.619,2.23,[(0,.109),(.17,.103),(.212,.072),(2.31,.069),
                                                (2.509,.111),(2.575,.106)],PORPHYRY,8)
                    m.turn(.239,s*.284,2.23,[(0,.063),(2.161,.054)],RUSSET,6)
                    with place(m,0.,s*.267):
                        hood(m,.207,.252,.411,4.358,.046,TARNISH,7,2.231)
        m.tablet(.082,0.,6.121,.667,10.346,.266,RUSSET)
        m.tablet(.216,0.,6.231,.496,10.37,.09,TARNISH)


def screen(m):
    """A corbelled musicians' loft opposite the throne."""
    gable(m,751)
    panelled(m,10.316,3.998,11)
    for s in (-1.,1.):
        with place(m,0.,2.437*s,4.934):
            walk_window(m,2.742)
    for i in range(-4,5):
        with place(m,0.,1.544*i,angle=pi*.5):
            timber(m,0.,[(0.,2.594),(-.417,3.48),(-.854,4.036),
                         (-1.273,4.362),(-1.755,4.597)],.283,.331,BOG)
            for d in (-.141,.141):
                timber(m,d,[(-.119,2.86),(-.409,3.51),(-.834,4.073),
                              (-1.22,4.382),(-1.729,4.573)],.062,.078,TARNISH)
    m.tablet(.893,0,4.587,1.975,13.751,.332,BOG,.041)
    m.tablet(.893,0,4.781,2.014,13.808,.147,RUSSET,.027)
    with place(m,1.748,0.,4.802):
        panelled(m,13.593,1.523,16)
        for s in (-1,1):
            with place(m,-.831,6.683*s,angle=s*pi*.5):
                panelled(m,1.931,1.523,2)
    m.tablet(1.731,0,6.322,.561,13.763,.094,TARNISH)
    for j in range(-4,5):
        m.turn(1.788,1.679*j,4.293,[(0.,.026),(.137,.112),(.218,.094),
                              (.279,.146),(.385,.137)],GILT,8)
        m.turn(1.792,1.679*j,6.41,[(0.,.143),(.121,.146),(.139,.101),
                              (.252,.118),(.396,.059),(.52,.011)],RUSSET,8)
    m.rosette(.072,0,16.497,0.986,8,EDGE,.074,40)
    m.rosette(.102,0,16.497,1.091,0,TARNISH,.062,40)


def build():
    models = {}
    for suffix, author in (("Pier",pier),("Truss",truss),("Roof",roof),("Arcade",arcade),
                           ("Wall",wall),("Door",lambda m: wall(m,True)),
                           ("Crown",crown),("Screen",screen)):
        name = "ValeCourt"+suffix
        m = Carving()
        author(m)
        models[name] = [m.finish(name)]
    return models
