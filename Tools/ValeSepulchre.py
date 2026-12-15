"""St Orra's lower church. Shared origin on the pavement at the foot of the stair.

X runs east towards the effigy. The two side aisles are lower than the middle
vessel. Large masonry, the stair, the tomb and the wax offerings bake separately.
"""
from math import cos, sin, sqrt, pi, tau, isfinite
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import hood, place, relief


BED = "54_74_75_74"
RIB = "54_111_110_103"
FACE = "54_127_123_113"
LIME = "54_156_149_133"
SHADE = "54_52_55_57"
COAL = "54_42_46_47"
WALL = "45_86_87_86"
WOOD = "33_72_49_34"
IRON = "34_42_37_36"
BRONZE = "38_125_91_52"
PATINA = "38_54_79_74"
EMBER = "51_249_145_52"
JADE = "52_46_111_100"
WAX = "53_212_180_133"
PALE = "53_228_203_163"
SLABS = ("55_112_109_102", "55_121_116_110", "55_109_110_108", "55_127_122_114")
SIDES = (-1, 1)
SPRING = 6.1
SIDE_PIER = 12.76
AISLE_HALF = (SIDE_PIER-7.)*.5


def pointed_head(r, rise, n):
    side = [pointed(r, rise, i/n) for i in range(n+1)]
    return side + [(-u, v) for u, v in side[-2::-1]]


def curtain(m, x, r, spring, rise, halfwidth, top, depth):
    """A closed arch spandrel. The opening below it really is empty."""
    line = [(y, spring+h) for y,h in pointed_head(r,rise,11)]
    outline = line + [(-halfwidth,spring),(-halfwidth,top),(halfwidth,top),(halfwidth,spring)]
    relief(m,outline,(x-depth/2,x+depth/2),BED)


def arch(m, x, r, spring, rise, width, depth, n=9, tint=RIB):
    """Individually cut voussoirs, with a roll just below the hammered edge."""
    for side in SIDES:
        for j in range(n):
            ends = []
            for t in ((j+.012)/n, (j+.988)/n):
                u,z = pointed(r,rise,t)
                v,h = pointed(r+width,rise+width*1.13,t)
                ends.append([(x+dx,side*y,spring+dz) for dx,y,dz in
                             ((-depth,u,z),(.78*depth,u,z),(depth,u*.84+.16*v,z*.84+.16*h),
                              (depth,v,h),(-depth,v,h))])
            m.loft(ends, tint if j%4 else FACE)
    hood(m,x+depth,r+width*.71,rise+width*.8,spring,width*.18,FACE,n)


def wheel(m, r, count, lit=False):
    """Stone rosette with a thin strip of pierced metal behind the spokes."""
    with place(m,0,0,scale=r):
        relief(m,[(cos(a),sin(a)) for a in circle(40)],(-.12,.023),COAL)
        for x,rad,w,col in ((.052,1.,.037,RIB),(.082,.926,.027,FACE),
                            (.062,.78,.029,PATINA),(.08,.26,.038,BRONZE)):
            m.rosette(x,0,0,rad,0,col,w/rad,40)
        if lit:
            m.rosette(.061,0,0,.831,0,JADE,.01,52)
            m.rosette(.087,0,0,.17,6,JADE,.085,36)
        for i,a in enumerate(circle(count)):
            def petal(u,v,d=.114):
                return d,cos(a)*u-sin(a)*v,sin(a)*u+cos(a)*v
            m.tube([petal(.255,0),petal(.383,.013),petal(.76,0)],
                   [.041,.021,.037],RIB,5)
            for side in SIDES:
                m.tube([petal(u,v*side,.079) for u,v in
                        ((.287,0),(.41,.09),(.605,.134),(.70,.062),(.708,0))],
                       .019,FACE,5)
            if lit and i%2==0:
                m.tube([petal(u,0,d=.073) for u in (.43,.631)],.013,JADE,5)
            y,z = petal(.865,0)[1:]
            m.tube([(.05,y,z),(.136,y,z)],[.044,.024],BRONZE,6,axis=(0,0,1))


def pier(m):
    # Clustered shafts run uninterrupted from the battered foot to a bell
    # capital. Each group of rolls has a rib to carry above the abacus.
    m.turn(0,0,-.095,[(0,.97),(.26,.97),(.32,.90),(.37,.89),(.45,.74),
                      (.59,.74),(.67,.625),(5.44,.604),(5.51,.668),(5.65,.669),
                      (5.99,.86),(6.05,.92),(6.19,.94)],BED,12)
    for i,a in enumerate(circle(8)):
        r=.55 if i%2 else .592
        a0,b0=r*cos(a),r*sin(a)
        thick=.14 if i%2 else .198
        m.turn(a0,b0,.261,[(0,thick*1.45),(.205,thick*1.38),(.301,thick),
                           (4.988,thick),(5.08,thick*1.17),(5.175,thick),
                           (5.497,thick*1.72),(5.59,thick*1.81)],RIB if i%2 else FACE,8)
        m.tube([(a0*1.33,b0*1.33,5.54),(a0*1.606,b0*1.606,5.748),
                (a0*1.57,b0*1.57,5.854)],[.031,.098,.026],LIME,5,axis=(0,0,1))
    for z,mat in ((.245,FACE),(5.903,RIB)):
        m.turn(0,0,z,[(0,.897),(.048,.995),(.111,.995),(.149,.88)],mat,8)


def web(m, half, rise):
    """Two intersecting barrel vaults clipped to four diagonal groins.

    At a given height both profiles share their fractional distance from
    the crown. Sweep each web only from the intersection to its outer arch.
    """
    arc = [(u*.25,SPRING+v) for u,v in (pointed(4.,rise,k/11) for k in range(12))]
    for sx in SIDES:
        for sy in SIDES:
            for across in (False,True):
                rings=[]
                for f,z in arc:
                    ring=[]
                    for t,h in ((f-.003,0),(1.006,0),(1.006,.43),(f-.003,.43)):
                        u,v=(f,t) if across else (t,f)
                        ring.append((sx*4.*u,sy*half*v,z+h+(.02 if across else 0.)))
                    rings.append(ring)
                m.loft(rings,BED)
            diagonal=[(sx*4.*f,sy*half*f,z-.06) for f,z in arc]
            m.tube(diagonal,.229 if half>5. else .18,RIB,8,axis=(sy*half,-sx*4.,0))
            m.tube([(x,y,z-.195) for x,y,z in diagonal],.096,FACE,6,axis=(sy*half,-sx*4.,0))
    crown=SPRING+rise
    for dx,dy in ((4.,0),(0.,half)):
        m.tube([(-dx,-dy,crown-.01),(dx,dy,crown-.01)],.139,RIB,6,axis=(0,0,1))
    m.turn(0,0,crown-.85,[(0,.07),(.09,.21),(.163,.16),(.32,.42),(.54,.513),
                           (.59,.574),(.72,.558),(.941,.36)],FACE,12,.123)


def end_arch(m,half,rise):
    # Transverse ribs repeat at every bay boundary, including the two end walls.
    path = [(0,y*half*.25,z+SPRING-.06) for y,z in pointed_head(4.,rise,12)]
    m.tube(path,.318,RIB,8)
    for s in SIDES:
        m.tube([(s*.242,y,z-.11) for _,y,z in path],.116,FACE,6)


def aisle(m):
    # Local +X faces the central vessel. The aisle side receives a second roll.
    curtain(m,0.,3.86,SPRING,5.57,4.03,15.06,.75)
    arch(m,.29,3.56,SPRING,5.34,.49,.247,n=11)
    hood(m,-.43,3.70,5.51,SPRING,.229,RIB,10)
    hood(m,.482,3.558,5.303,SPRING,.105,FACE,10)
    hood(m,.42,4.024,5.994,SPRING,.121,RIB,11)


def sleeper(m, kind):
    """Wall tomb, with the lid of one type lifted on worn feet."""
    m.tablet(.68,0,-.09,1.29,4.38,.335,BED,.057)
    m.tablet(.72,0,.24,1.16,4.08,.14,RIB,.033)
    for s in SIDES:
        m.turn(.739,s*1.32,.37,[(0,.53),(.132,.48),(.291,.364),(.363,.458)],BED,8)
    m.loft([[(.72+u,v,h) for u,v in ((d,l-.11),(d-.1,l),(-d,l),(-d,-l),(d-.1,-l),(d,-l+.11))]
            for h,d,l in ((.708,.44,1.75),(1.29,.608,1.903),(1.39,.60,1.886))],RIB)
    m.tablet(.73,0,1.382,1.39,3.98,.179,FACE,.042)
    m.loft([[(.73+u,v,z) for u,z in ((-.608,1.548),(.608,1.548),(.51,1.639),
                                     (.069,1.938),(-.069,1.938),(-.51,1.639))]
            for v in (-1.802,1.802)],RIB)
    for j in range(-2,3):
        y=j*.682
        m.rosette(1.292,y,1.084,.202,4,FACE,.2,16)
    # Forged screens in alternate recesses. The slotted bronze finials
    # catch candlelight from the adjoining bays.
    if kind%2:
        for j in range(-6,7):
            y=j*.371
            high=2.427+.84*(1.-abs(j)/7.)
            m.turn(1.722,y,-.05,[(0,.038),(high,.037),(high+.061,.093),
                                  (high+.17,.062),(high+.35,.009)],IRON,6)
            if j%2==0:
                m.turn(1.722,y,high-.112,[(0,.064),(.106,.066)],BRONZE,8)
        for h in (.37,1.93,2.08):
            m.tablet(1.734,0,h,.08,5.22,.073,IRON,.014)
        for j in range(-6,6):
            m.rosette(1.735,(j+.5)*.371,1.71,.183,0,PATINA,.096,12)


def recess(m,kind):
    # Two metres of real depth from the broken hood to the burial slab.
    for side in SIDES:
        y=side*3.29
        m.tablet(.58,y,-.09,1.413,1.50,4.526,BED,.066)
        m.turn(1.367,side*2.754,-.10,[(0,.34),(.43,.347),(.54,.21),(4.08,.204),
                                        (4.17,.245),(4.376,.328),(4.511,.343)],RIB,9)
    curtain(m,.63,2.559,4.34,3.915,4.012,12.42,1.42)
    arch(m,1.337,2.446,4.34,3.866,.453,.214)
    hood(m,1.414,2.529,3.981,4.34,.11,FACE,bottom=.17)
    # Overlapping blind lights with narrow gaps between the splays.
    for i in (-1,0,1):
        with place(m,0,i*1.34,0.):
            base=4.08 if i else 4.58
            shape=[(.586,1.27)]+[(y,base+z) for y,z in pointed_head(.586,1.23,6)]+[(-.586,1.27)]
            relief(m,shape,(-.03,.106),COAL)
            hood(m,.17,.626,1.287,base,.10,RIB,6,bottom=1.41)
            if not i:
                m.rosette(.177,0,base+.34,.39,4,FACE,.14,20)
                # Each household has its own seal set on the burial slab.
                m.tube([(.16,0,2.18),(.16,0,base-.13)],.039,PATINA,5)
                m.rosette(.181,0,3.374,.448,0,FACE,.067,24)
                m.rosette(.198,0,3.374,.366,3+kind%5,BRONZE,.081,30)
                if kind%3==0:
                    m.rosette(.19,0,3.374,.139,0,JADE,.063,18)
                else:
                    m.rosette(.19,0,3.374,.14,4,PATINA,.127,16)
            elif kind%2==0:
                m.tube([(.119,0,2.28),(.119,0,base+.22)],.018,JADE,4)
    sleeper(m,kind)


def blind_end(m):
    # A closed pair of lancets finishes each side walk. All mouldings sit
    # within the wall rebate, well above the floor and out of the passage.
    hood(m,.112,2.019,3.36,5.89,.104,RIB,10,bottom=.788)
    for s in SIDES:
        with place(m,0,s*.941):
            ring=[(.804,.912)]+[(u,5.74+v) for u,v in pointed_head(.804,1.646,9)]+[(-.804,.912)]
            relief(m,ring,(-.132,.046),SHADE)
            hood(m,.133,.878,1.713,5.74,.084,FACE,9,bottom=.86)
            m.rosette(.122,0,6.149,.534,3,RIB,.117,21)
            for j in (-1,0,1):
                m.tube([(.083,j*.426,1.003),(.083,j*.426,5.62)],.024,IRON,5)
            for z in (1.52,3.08,4.64,5.54):
                m.tube([(.094,-.835,z),(.094,.835,z)],.038,PATINA,6)
    m.rosette(.106,0,7.936,.676,0,FACE,.105,24)
    m.rosette(.108,0,7.936,.57,4,BRONZE,.095,28)
    m.tablet(.078,0,.708,.321,4.415,.199,RIB,.044)


def apse(m):
    # Rear wall of the lower church. The old bronze wheel has no glass,
    # just thin, luminous joints set into a recessed disc.
    m.tablet(-.398,0,-.21,.80,28.35,15.89,WALL,.06)
    arch(m,.22,5.23,5.661,7.898,.727,.313,n=13)
    for s in SIDES:
        for u in (5.28,5.79):
            m.turn(.24,s*u,-.134,[(0,.38),(.53,.39),(.674,.24),(5.306,.24),
                                  (5.481,.33),(5.823,.383)],RIB,10)
    with place(m,.01,0,8.4):
        wheel(m,3.978,12,True)
    for i in range(-3,4):
        with place(m,.068,1.18*i):
            hood(m,.328,.588,1.11,2.77,.094,FACE,6,bottom=.24)
            m.rosette(.243,0,2.816,.32,3,RIB,.127,18)
    for i in range(3):
        m.tablet(.578,0,-.12+.183*i,1.78-.178*i,8.6-.24*i,.196,RIB,.036)
    m.tablet(.738,0,.424,1.04,7.11,.619,BED,.046)
    m.tablet(.749,0,1.02,1.36,7.47,.17,FACE,.036)


def lower_church(m):
    m.tablet(20,0,15.02,41.4,29.2,.74,SHADE,.063)
    with place(m,40,0,angle=pi):
        apse(m)
    # West face opens into the stair tunnel.
    for s in SIDES:
        m.tablet(-.413,s*8.436,-.24,.836,11.88,15.83,WALL,.064)
    curtain(m,-.41,2.49,2.82,3.16,2.7,15.65,.84)
    arch(m,.123,2.352,2.82,3.035,.439,.188)
    hood(m,.26,2.37,3.08,2.82,.113,FACE,bottom=-.063)
    with place(m,.046,0,10.03):
        wheel(m,2.173,8)
    for side in SIDES:
        m.tablet(20,14.386*side,-.211,41.5,.783,15.81,WALL,.061)
        for x,angle in ((0.,0.),(40.,pi)):
            with place(m,x,(7.+AISLE_HALF)*side,angle=angle):
                blind_end(m)
    for i in range(6):
        with place(m,8.*i,0):
            end_arch(m,7.,8.55)
        for s in SIDES:
            with place(m,8.*i,7.*s):
                pier(m)
            with place(m,8.*i,(7.+AISLE_HALF)*s):
                end_arch(m,AISLE_HALF,5.73)
            with place(m,8.*i,SIDE_PIER*s):
                pier(m)
        if i==5:
            continue
        x=4.+8.*i
        with place(m,x,0):
            web(m,7.,8.55)
        for s in SIDES:
            with place(m,x,7.*s,angle=-s*pi/2):
                aisle(m)
            with place(m,x,(7.+AISLE_HALF)*s):
                web(m,AISLE_HALF,5.73)
            with place(m,x,14.*s,angle=-s*pi/2):
                recess(m,i+(s<0)*2)


def stair_height(x):
    return max(0.,min(15.,(-2.-x)*.5))


def door(m):
    # A battened oak pair, matching the doorway in the nave above.
    m.tablet(-.367,0,-.18,.664,6.76,7.42,WALL,.074)
    spring,r,rise=2.05,1.12,1.6
    radius=(r*r+rise*rise)/(2*r)
    def height(y):
        return spring+sqrt(max(0.,radius**2-(radius-r+abs(y))**2))
    shape=[(r,-.075)]+[(y,spring+h) for y,h in pointed_head(r,rise,14)]+[(-r,-.075)]
    relief(m,shape,(-.053,.041),COAL)
    arch(m,.079,r,spring,rise,.47,.151)
    hood(m,.197,r+.053,rise+.064,spring,.065,FACE,bottom=-.022)
    for side in SIDES:
        for j in range(7):
            low,hi=side*(.012+j*.157),side*(.163+j*.157)
            # Cut the top of each stile to the curve of the head.
            relief(m,[(low,.018),(hi,.018),(hi,height(hi)-.025),(low,height(low)-.025)],
                   (.039,.088),WOOD if j%3 else "33_79_55_36")
        m.turn(.079,side*1.364,-.039,[(0,.244),(.26,.231),(.357,.145),
                                      (1.831,.146),(1.94,.211),(2.123,.244)],RIB,10)
        m.tablet(.113,side*.039,.023,.071,.044,3.52,IRON,.012)
        for k,z in enumerate((.32,1.49,2.335)):
            m.tablet(.117,.581*side,z-.054,.067,.951,.108,IRON,.012)
            m.turn(.16,side*1.071,z-.166,[(0,.069),(.074,.072),(.096,.054),
                                          (.243,.053),(.263,.072),(.336,.069)],BRONZE,8)
            for s in SIDES:
                path=[(.151,side*y,z+s*h) for y,h in
                      ((.97,0),(.607,0),(.429,.048),(.349,.154),(.396,.205),(.47,.181))]
                m.tube(path,[.026,.031,.029,.024,.031,.018],IRON,5)
            for y in (.211,.58,.92):
                m.tube([(.149,y*side,z),(.179,y*side,z)],[.029,.016],BRONZE,7,axis=(0,0,1))
        y=.25*side
        m.rosette(.126,y,1.154,.132,4,IRON,.27,24)
        m.tube([(.092,y,1.154),(.221,y,1.154)],[.055,.034],BRONZE,9,axis=(0,0,1))
        m.rosette(.22,y,1.047,.107,0,BRONZE,.179,20)
    with place(m,.113,0,2.948):
        wheel(m,.392,7)


def tread(m,x,h,rng,n):
    # Four staggered joints. A few millimetres of wear roll off the leading
    # lip in the middle. The stone skin follows the collision ramp to ±83 mm.
    joints=[-2.51]+[-2.51+1.012*(j+.47*(n%2))+rng.uniform(-.096,.096)
                     for j in range(1,5)]+[2.51]
    for left,right in zip(joints,joints[1:]):
        rings=[]
        for j,y in enumerate((left+.003,left+.023,right-.021,right-.003)):
            wear=.014*max(0.,1.-(y/1.25)**2)+rng.uniform(.0,.007)
            top=h-wear-(.011 if j in (0,3) else 0.)
            nose=x+.171-rng.uniform(.0,.009)
            rings.append([(px,y,z) for px,z in ((x-.168,h-.208),(nose-.019,h-.208),
                                              (nose,h-.136),(nose,top-.026),(nose-.019,top),
                                              (x-.155,top),(x-.168,top-.014))])
        m.loft(rings,rng.choice(SLABS))
    if n%6==0:
        for side in SIDES:
            # A pair of small metal repairs let the candlelight catch the edge.
            m.tablet(x+.014,side*1.859,h-.025,.231,.07,.03,BRONZE,.006)


def descent(m):
    rng=Random(17083)
    with place(m,-36.,0,15.):
        door(m)
    for j in range(90):
        x=-32.+(j+.5)/3.
        tread(m,x,stair_height(x),rng,j)
    for lo,hi,h in ((-36.,-32.,15.),(-2.,0.,0.)):
        for j in range(int(hi-lo)):
            for k in range(4):
                m.tablet(lo+j+.50,(k-1.5)*1.25,h-.214,.999,1.25,.214,rng.choice(SLABS),.016)
    path=[(-36.32,15.),(-32.,15.),(-2.,0.),(.06,0.)]
    m.loft([[(x,y,h+v) for y,v in ((-2.66,-.126),(2.66,-.126),(2.66,-.69),(-2.66,-.69))]
            for x,h in path],BED)
    for s in SIDES:
        m.loft([[(x,y*s,h+v) for y,v in ((2.5,-.53),(3.12,-.53),(3.12,3.18),(2.5,3.18))]
                for x,h in path],WALL)
        m.loft([[(x,y*s,h+v) for y,v in ((2.353,-.272),(2.571,-.272),(2.571,.427),
                                         (2.367,.427),(2.31,.37),(2.31,.14))]
                for x,h in path],BED)
        # The lower three courses are individually shifted, with a continuous
        # cap. Outside the channel the sloping wall backs all the joints.
        for j in range(3):
            left=-36.
            while left < -.001:
                right=min(0.,left+rng.uniform(.67,1.26))
                if right>-.24:
                    right=0.
                y=rng.uniform(2.429,2.485)
                z=.428+.324*j
                m.loft([[(x,s*p,stair_height(x)+v) for p,v in
                         ((2.54,z),(y+.023,z+.007),(y,z+.033),(y,z+.29),
                          (y+.019,z+.314),(2.54,z+.319))]
                        for x in (left+.008,right-.006)],rng.choice((RIB,BED,BED,"54_89_87_82")))
                left=right
        m.loft([[(x,y*s,h+v) for y,v in ((2.39,1.386),(2.54,1.386),
                                          (2.54,1.514),(2.335,1.49),(2.335,1.44))]
                for x,h in path],RIB)
        m.tube([(x,s*2.25,h+.921) for x,h in path],.045,BRONZE,8,axis=(0,1,0))
        for x in (-35,-32,-29,-26,-23,-20,-17,-14,-11,-8,-5,-2,-.36):
            z=stair_height(x)
            m.tube([(x,s*y,z+v) for y,v in ((2.501,.704),(2.287,.74),(2.251,.92))],
                   [.054,.03,.041],IRON,6)
    # Sweep the entire roof over both landings and the change of pitch.
    curve=pointed_head(2.5,3.16,10)
    for j,((u,v),(a,b)) in enumerate(zip(curve,curve[1:])):
        m.loft([[(x,y,h+2.82+z) for y,z in
                 ((u,v),(a,b),(a*1.19,b+.49),(u*1.19,v+.49))]
                for x,h in path],BED if j%3 else "54_85_84_81")
    for x in (-35.,-31.,-25.,-19.,-13.,-7.,-1.18):
        with place(m,x,0,stair_height(x)):
            arch(m,0,2.256,2.806,2.865,.38,.257,n=8)
            hood(m,-.242,2.265,2.822,2.806,.102,RIB,9)
            for s in SIDES:
                m.turn(0,s*2.414,-.17,[(0,.244),(.59,.244),(.72,.154),
                                         (2.536,.149),(2.612,.181),(2.806,.247),
                                         (2.982,.264)],RIB,10)
            m.turn(0,0,5.323,[(0,.057),(.094,.166),(.225,.116),(.346,.298),(.678,.244)],
                   FACE,8,.16)


def effigy(m):
    """A recumbent choir founder on a folded pall. Face, hands and drapery
    are carved in the round so they read from both walks around the chest."""
    def figure(profiles,stone=LIME,n=18,fold=0.):
        rings=[]
        for x,h,w,d in profiles:
            outline=[]
            for a in circle(n):
                pleat=1.+fold*sin(9.*a+.32*x)
                outline.append((x,w*cos(a)*pleat,h+d*sin(a)*pleat))
            rings.append(outline)
        m.loft(rings,stone)
    m.tablet(.017,0,.015,3.06,1.11,.062,RIB,.018)
    m.tablet(1.043,0,.076,.774,.754,.119,FACE,.039)
    m.tube([(1.026+.392*cos(a),.38*sin(a),.188) for a in circle(42)],.024,BRONZE,6,
           True,axis=(0,0,1))
    for j,a in enumerate(circle(23)):
        if cos(a)<-.52:
            continue
        m.tube([(1.025+r*cos(a),r*sin(a),.19) for r in (.323,.417+.037*(j%2))],
               [.021,.008],LIME,5,axis=(0,0,1))
    figure(((-1.237,.13,.386,.063),(-1.176,.15,.457,.098),(-.953,.16,.424,.093),
            (-.448,.176,.321,.132),(-.268,.196,.296,.151),(.056,.212,.285,.174),
            (.307,.217,.253,.172),(.507,.226,.344,.191),(.674,.231,.354,.172),
            (.765,.228,.24,.107),(.832,.232,.123,.09)),LIME,34,.104)
    for j in range(-4,5):
        u=j/4.
        m.tube([(x,w*u+.017*cos(6.*x+j),h-.084*u*u) for x,w,h in
                ((-1.23,.329,.226),(-1.06,.345,.236),(-.8,.284,.26),(-.441,.23,.308),
                 (-.242,.219,.347),(.20,.183,.386))],
               [.014,.037,.027,.022,.023,.012],LIME,6,axis=(0,0,1))
    for s in SIDES:
        # Slippers emerge from beneath the hem. Two embroidered borders
        # cross the breast and taper into the deep folds on the pall.
        m.tube([(-1.215,s*.12,.17),(-1.319,s*.129,.197),(-1.345,s*.141,.312),
                (-1.321,s*.152,.398)], [.069,.092,.075,.039],FACE,9,axis=(0,1,0))
        m.tube([(.672,s*.181,.373),(.519,s*.159,.404),(.276,s*.14,.384),
                (-.368,s*.148,.347),(-.82,s*.172,.258),(-1.18,s*.218,.245)],
               .017,BRONZE,6,axis=(0,0,1))
        sleeve=[(.649,.256,.225),(.531,.313,.225),(.263,.345,.204),(.192,.311,.22),
                (.224,.228,.304),(.317,.135,.374),(.333,.12,.39)]
        m.tube([(x,s*y,z) for x,y,z in sleeve],[.138,.161,.123,.116,.091,.103,.122],
               LIME,10,axis=(0,0,1))
        m.tube([(.303,s*.138,.375),(.343,s*.111,.413)],[.121,.123],
               BRONZE,10,axis=(0,0,1))
        m.tube([(.324,s*.125,.405),(.412,s*.056,.478),(.456,s*.044,.502)],
               [.056,.067,.058],LIME,10,axis=(0,1,0))
        for i in range(4):
            t=(i-1.5)*.026
            m.tube([(.42-t,s*.044,.471+t),(.477-t,s*.029,.518+t),
                    (.537-t,s*.012,.549+t)],[.018,.017,.01],LIME,7,axis=(0,1,0))
        m.tube([(.372,s*.028,.497),(.413,s*.015,.554),(.464,s*.01,.567)],
               [.022,.017,.013],LIME,8,axis=(0,1,0))
        m.tube([(.36,s*.118,.412),(.419,s*.128,.359),(.598,s*.109,.389),
                (.732,s*.172,.347),(.792,s*.103,.369)],.009,BRONZE,6,axis=(0,1,0))
    # Veil falling back onto the pillow, with a plain fillet across the brow.
    figure(((.751,.249,.188,.111),(.829,.288,.245,.14),(1.022,.29,.263,.171),
            (1.185,.275,.248,.194),(1.29,.242,.221,.128),(1.35,.215,.184,.068)),FACE,30,.069)
    figure(((.788,.342,.071,.065),(.843,.367,.112,.104),(.907,.379,.144,.117),
            (1.029,.381,.161,.132),(1.157,.373,.146,.127),(1.216,.34,.098,.086)),LIME,24)
    for s in SIDES:
        for i in range(4):
            m.tube([(1.223-i*.051,s*.054,.45),(1.161-i*.042,s*.179,.409),
                    (1.098-i*.04,s*.237,.252),(.895-i*.047,s*.294,.19),
                    (.804-i*.043,s*.381,.111)],
                   [.055,.055,.054,.046,.016],FACE,8,axis=(0,1,0))
        # Closed lids, brow line and a lightly incised lip.
        m.tube([(1.009,s*.035,.51),(1.003,s*.064,.507),(1.013,s*.098,.481)],
               [.006,.009,.003],RIB,6,axis=(1,0,0))
        m.tube([(1.049,s*.022,.504),(1.062,s*.066,.509),(1.055,s*.123,.46)],
               [.012,.016,.007],LIME,7,axis=(1,0,0))
        m.tube([(.884,0,.498),(.888,s*.019,.499),(.89,s*.052,.486)],
               [.008,.011,.004],FACE,6,axis=(1,0,0))
    figure(((.919,.479,.016,.018),(.94,.506,.033,.037),(.965,.516,.023,.049),
            (1.044,.509,.013,.017)),LIME,10)
    m.tube([(1.144,.211*cos(a),.36+.159*sin(a)) for a in circle(30)],
           .023,BRONZE,7,True)
    m.turn(1.145,0,.508,[(0,.046),(.021,.044),(.036,.022)],BRONZE,8)
    m.turn(1.145,0,.542,[(0,.019),(.008,.016)],JADE,7)


def bier(m):
    for z,l,w,h,col in ((-.071,6.18,4.416,.191,BED),(.104,6.04,4.255,.119,FACE),
                        (.218,5.916,4.151,.127,RIB),(.331,3.832,1.964,.122,BED),
                        (.449,3.661,1.842,.077,FACE),(.515,3.442,1.62,.563,BED),
                        (1.067,3.597,1.83,.094,RIB),(1.148,3.767,1.922,.139,FACE)):
        m.tablet(0,0,z,l,w,h,col,.034)
    for s in SIDES:
        for x,y,a,count in ((s*1.719,0,(1-s)*pi/2,3),(0,s*.81,s*pi/2,7)):
            with place(m,x,y,angle=a):
                for i in range(count):
                    with place(m,0,(i-(count-1)/2.)*.47,0.):
                        outline=[(.187,.501)]+[(u,z+.801) for u,z in
                                               pointed_head(.187,.238,6)]+[(-.187,.501)]
                        relief(m,outline,(-.027,.02),COAL)
                        hood(m,.056,.208,.26,.799,.034,FACE,6,bottom=.498)
                        m.rosette(.046,0,.758,.134,4,BRONZE,.148,20)
                        m.turn(.047,.234,.515,[(0,.057),(.258,.042),(.319,.061)],RIB,7)
                        if i==count//2:
                            m.rosette(.045,0,.746,.075,0,JADE,.094,16)
                m.tablet(.055,0,1.087,.023,.47*count,.021,BRONZE,.005)
    with place(m,0,0,1.28):
        effigy(m)


def spire(m,h):
    m.turn(0,0,h,[(0,.276),(.107,.318),(.19,.257),(.78,.247),(.827,.303),
                  (.896,.286),(1.062,.208),(2.272,.048),(2.341,.105),(2.528,.014)],
           FACE,8,.109)
    for i,a in enumerate(circle(4)):
        with place(m,0,0,h,a):
            hood(m,.231,.117,.231,.474,.027,RIB,5,bottom=.195)
            m.turn(.255,0,.917,[(0,.082),(.098,.121),(.65,.024)],RIB,7)
            m.tube([(.241,0,.891),(.194,0,1.32),(.073,0,2.11)],.024,BRONZE,6,axis=(0,1,0))
            for j in range(3):
                x,z=.228-.041*j,1.201+.281*j
                m.tube([(x,0,z),(x+.092,0,z+.105),(x+.061,0,z+.17)],
                       [.033,.056,.024],RIB,7,axis=(0,1,0))


def shrine_arch(m,r):
    curtain(m,0,r-.123,3.48,2.139,r+.021,6.137,.27)
    arch(m,.118,r-.241,3.48,2.01,.268,.119,11,FACE)
    hood(m,-.161,r-.181,2.08,3.48,.086,RIB,11)
    hood(m,.172,r-.262,1.99,3.48,.045,BRONZE,11)
    for s in SIDES:
        with place(m,.15,s*(r-.46),5.438):
            wheel(m,.295,6)
        # A pierced cusp, attached to the soffit of the main arch.
        w=r-.255
        m.tube([(0,s*w*y,3.48+h) for y,h in
                ((1.,.035),(.948,.432),(.764,.671),(.56,.765),(.66,1.022),(.51,1.458),(.294,1.692),
                 (.23,1.565),(.141,1.824),(.005,2.03))],
               [.07,.062,.058,.043,.058,.071,.07,.036,.046,.067],FACE,7)
        for u,h in ((.569,.767),(.234,1.559)):
            m.rosette(0,s*u*w,3.48+h,.102,3,BRONZE,.24,18)
    # Each bay has a pierced balustrade with matching small pinnacles.
    count=round(r*3.9)
    for i in range(count):
        y=r*((2.*i+1.)/count-1.)
        m.rosette(.012,y,6.419,.22,4,RIB,.169,24)
        m.rosette(.012,y,6.419,.242,0,BRONZE,.061,18)
    for z,d,mat in ((5.898,.46,RIB),(6.062,.527,FACE),(6.625,.33,RIB)):
        m.tablet(0,0,z,d,2.*r,.124,mat,.028)
    for i in range(11):
        u,v=pointed(r+.053,2.29,(i+.34)/11)
        for s in SIDES:
            m.tube([(.237,s*u,3.48+v),(.318,s*u,3.48+v)],
                   [.068,.024],BRONZE,5,axis=(0,0,1))


def shrine(m):
    # The four tall corner needles float clear of a lower hipped canopy,
    # leaving the bronze bellcote silhouetted against the east wheel.
    with place(m,26.,0.):
        bier(m)
        for s in SIDES:
            with place(m,s*2.09,0,angle=(1-s)*pi/2):
                shrine_arch(m,1.362)
            with place(m,0,s*1.362,angle=s*pi/2):
                shrine_arch(m,2.09)
            for k in SIDES:
                with place(m,2.09*s,1.362*k):
                    m.turn(0,0,.302,[(0,.362),(.148,.335),(.197,.359),(.273,.262),
                                      (.318,.226),(.422,.194),(2.752,.187),(2.843,.242),
                                      (2.904,.224),(3.047,.313),(3.126,.33),(3.201,.319),
                                      (3.263,.262),(5.854,.254),(5.969,.333)],RIB,12,.071)
                    for i,a in enumerate(circle(8)):
                        m.turn(.18*cos(a),.18*sin(a),.679,[(0,.064),(.09,.074),(.136,.048),
                              (2.34,.048),(2.427,.069),(2.452,.062),(2.631,.117)],
                               FACE if i%2 else LIME,7)
                    for z in (.701,1.182,2.715,3.053,3.44,5.79):
                        m.turn(0,0,z,[(0,.234),(.036,.26),(.072,.234)],BRONZE,12)
                    spire(m,6.192)
        m.tablet(0,0,5.978,4.22,2.723,.134,BED,.04)
        m.loft([[(a*u,b*v,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
                for z,u,v in ((6.092,2.131,1.391),(7.27,.66,.592))],PATINA)
        for s in SIDES:
            for j in range(-4,5):
                m.tube([(j*.52,1.379*s,6.08),(j*.164,.584*s,7.27)],
                       .032,BRONZE,5,axis=(1,0,0))
        m.turn(0,0,7.189,[(0,.814),(.111,.87),(.21,.699),(.871,.622),(.921,.738),
                            (1.051,.718),(1.691,.14),(1.791,.165),(2.112,.021)],RIB,8)
        for a in circle(8):
            with place(m,0,0,7.34,a+pi/8):
                m.tablet(.618,0,0,.16,.37,.581,COAL,.016)
                hood(m,.701,.187,.26,.372,.04,FACE,6,bottom=.024)
                m.tube([(.712,0,.143),(.712,0,.409)],.019,JADE,5)
                m.tube([(.684,0,.831),(.201,0,1.456)],.035,BRONZE,5,axis=(0,1,0))
        m.turn(0,0,4.51,[(0,.025),(.211,.16),(.367,.067),(.644,.175),
                           (.729,.135),(.798,.039),(1.497,.039)],BRONZE,8)
        m.turn(0,0,4.834,[(0,.085),(.227,.12)],JADE,8)


def candle(m,rng,h,r,burning):
    wax=rng.choice((WAX,PALE,"53_168_129_83"))
    # A broken rim, a sunk well and a charred taper, with a run of wax
    # down the low lip. Cold stubs are left standing in the same saucer.
    m.loft([[(rad*cos(a),rad*sin(a),z+rise*sin(3*a+.52))
             for a in circle(8)] for z,rad,rise in
            ((-.009,1.18*r,0),(.014,r,0),(h-.014,r,.006),
             (h,.89*r,.008),(h-.014,.48*r,0))],wax)
    for j in range(rng.randrange(1,3)):
        a=rng.random()*tau
        length=rng.uniform(.18,.84)*h
        m.turn(cos(a)*r,sin(a)*r,h-length,[(0,r*.08),(.18*length,r*.27),
                                             (.72*length,r*.15),(.95*length,r*.26)],wax,5)
    m.turn(0,0,h-.017,[(0,.0065),(.037,.005)],IRON,5)
    if burning:
        lean=rng.uniform(-.013,.022)
        length=rng.uniform(.071,.123)
        m.loft([[(shift*lean+rad*cos(a),.011*shift+rad*sin(a),h+.009+v*length)
                 for a in circle(7)] for v,rad,shift in
                ((0,.009,0),(.184,.022,0),(.417,.017,.11),(.75,.008,.51),(1,.002,1.))],EMBER)


def stand(m,rng,h,n,base):
    # Octagonal cup on a wrought stem. The four split scrolls rise out of
    # the knop and curl back beneath the lip.
    if base is not None:
        m.turn(0,0,base,[(0,.184),(.045,.192),(.086,.096),(.118,.053),
                         (h-base-.217,.036),(h-base-.166,.071),(h-base-.12,.04),
                         (h-base-.074,.074)],IRON,10)
        for a in circle(4):
            m.tube([(v*cos(a),v*sin(a),h+z) for v,z in
                    ((.025,-.435),(.098,-.272),(.21,-.19),(.222,-.112),(.16,-.068))],
                   .017,BRONZE,6,axis=(-sin(a),cos(a),0))
    m.turn(0,0,h-.119,[(0,.067),(.03,.134),(.054,.192),(.088,.258),
                         (.102,.267),(.116,.262)],BRONZE,14)
    m.turn(0,0,h-.012,[(0,.203),(.021,.219)],WAX,12,.121)
    for i in range(n):
        a=i*tau/(n-1)+.418
        d=0. if i==0 else .161
        with place(m,d*cos(a),d*sin(a),h,a):
            candle(m,rng,.32 if i==0 else rng.uniform(.076,.29),
                   rng.uniform(.026,.043),i%5!=3)


def offerings(m):
    rng=Random(653)
    for s in SIDES:
        for x in (-33.5,-28.,-22.,-16.,-10.,-4.):
            with place(m,x,2.2*s,stair_height(x)+1.303):
                m.tablet(0,.257*s,-.374,.19,.098,.729,IRON,.037)
                m.tube([(0,s*u,v) for u,v in ((.269,-.339),(.022,-.198),(0,-.067))],
                       [.052,.034,.083],BRONZE,7)
                # Push the ends of the tray along the wall away from the walk.
                first=len(m.p)
                stand(m,rng,0.,4,None)
                for k in range(first,len(m.p)):
                    u,v,h=m.p[k]
                    m.p[k]=(u,v*.55,h)
        for x in (4.,20.,36.):
            with place(m,x,s*12.1):
                stand(m,rng,1.214,7,-.032)
        for x in (23.55,28.45):
            with place(m,x,s*1.751):
                stand(m,rng,1.039,6,.344)
        with place(m,38.91,s*2.3):
            stand(m,rng,1.307,7,None)
        for x in (23.26,28.74):
            for j in range(6):
                with place(m,x+(.05 if j%2 else -.057),s*(.275+.18*j),.345):
                    candle(m,rng,rng.uniform(.079,.18),rng.uniform(.038,.053),j%3==0)


def build():
    parts={}
    for suffix,carve in (("Crypt",lower_church),("CryptStair",descent),
                         ("Shrine",shrine),("Votives",offerings)):
        name="ValeOrra"+suffix
        model=Carving()
        carve(model)
        assert all(isfinite(v) for p in model.p for v in p)
        obj=model.finish(name)
        assert all(p.area>1.e-11 for p in obj.data.polygons),name
        parts[name]=[obj]
    return parts
