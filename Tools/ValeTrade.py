"""Greywater working props. +X faces the lane, Z=0 is grade or the sign bracket."""
from math import cos, pi, sin, tau
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
from ValeStreet import whinstone
from InnGarden import billet
from InnStores import cask, rope, sack


OAK = ("33_94_74_49", "33_105_79_59", "33_76_59_44", "33_88_69_57", "33_115_89_63")
WILLOW = ("33_118_91_62","33_141_110_76","33_101_83_58")
TAR = "33_57_43_34"
SCALE = "34_53_49_47"
IRON = "34_81_74_68"
COPPER = "38_77_87_81"
CORD = "36_119_94_61"
WATER = "41_49_63_61"
SLATE = "46_61_66_74"


def axle(m,x,y,z,profile,mat,n=16):
    """Turn a profile about local Y."""
    m.loft([[(x+r*cos(t),y+u,z+r*sin(t)) for t in circle(n)] for u,r in profile],mat)


def peg(m,x,y,z,s):
    axle(m,x,y,z,[(0,.017),(s*.011,.021),(s*.019,.016)],IRON,7)


def wheel(m,rng):
    # Twelve tenoned spokes meet six bent felloes. The iron tyre is continuous.
    def segment(angles,section,finish,loop=False):
        m.loft([[(r*cos(a),y,r*sin(a)) for y,r in section] for a in angles],finish,loop)
    for a in circle(6):
        angles=[a+.002+(pi/3.-.004)*i/10 for i in range(11)]
        segment(angles,[(-.037,.584),(-.046,.594),(-.046,.667),(-.038,.679),
                        (.038,.679),(.046,.667),(.046,.594),(.037,.584)],rng.choice(OAK))
        for b in (a+.136,a+.89):
            x,z=.632*cos(b),.632*sin(b)
            peg(m,x,.044,z,1)
            peg(m,x,-.044,z,-1)
    segment(circle(72),[(-.047,.665),(-.047,.684),(-.039,.692),
                        (.039,.692),(.047,.684),(.047,.665)],SCALE,True)
    for a in circle(12):
        rings=[]
        for r,w in ((.081,.046),(.153,.042),(.206,.038),(.49,.026),(.564,.026),(.615,.032)):
            rings.append([(r*cos(a)-w*sin(a)*cos(t),.692*w*sin(t),
                           r*sin(a)+w*cos(a)*cos(t)) for t in circle(8)])
        m.loft(rings,rng.choice(OAK))
    axle(m,0,0,0,[(-.124,.078),(-.112,.099),(-.051,.114),(-.032,.134),
                  (.032,.134),(.048,.117),(.111,.096),(.124,.079)],OAK[0],23)
    for s in (-1,1):
        axle(m,0,0,0,[(s*.063,.108),(s*.069,.116),(s*.097,.107),(s*.106,.097)],IRON,21)
        axle(m,0,0,0,[(s*.103,.051),(s*.14,.053),(s*.151,.041)],SCALE,13)
        m.tube([(-.019,s*.133,-.093),(.016,s*.133,.089)],.013,IRON,8)


def cart(m):
    rng=Random(443)
    hub=-.993
    for s in (-1,1):
        with place(m,hub,s*.778,.682,angle=pi if s<0 else 0.):
            wheel(m,rng)
    axle(m,hub,0,.682,[(-.894,.071),(.894,.071)],TAR,12)
    # Tilt the entire braced bed and handles around the axle, keeping the wheels upright.
    first=len(m.p)
    for s in (-1,1):
        m.tablet(hub,.456*s,.636,.232,.219,.202,TAR)
        rails=[]
        for x,y,w,h in ((-2.124,.457,.074,.073),(-1.338,.466,.07,.076),
                        (.19,.476,.062,.062),(1.561,.366,.047,.049),
                        (1.726,.347,.038,.038),(2.118,.346,.037,.036),(2.139,.346,.027,.026)):
            rails.append([(x,y*s+u*w,.817+v*h) for u,v in
                          ((-.73,1.),(.73,1.),(1.,.71),(1.,-.71),(.73,-1.),(-.73,-1.),
                           (-1.,-.71),(-1.,.71))])
        m.loft(rails,OAK[1])
        for j in range(5):
            m.tube([(1.726+j*.016,.347*s,.817),(1.739+j*.016,.347*s,.817)],
                   .048,CORD,12,axis=(0,1,0))
        for x in (-2.026,-1.141,.012):
            m.tablet(x,s*.616,.825,.081,.077,.836,TAR)
            m.tablet(x,s*.616,1.602,.087,.083,.061,IRON,.006)
            for j in range(4):
                peg(m,x,s*.654,.993+.174*j,s)
        # Two horizontal iron straps bear the tailboard against the posts.
        for j in range(4):
            level=.938+j*.175
            m.tablet(-1.001,.558*s,level,2.214,.054,.148,rng.choice(OAK),.012)
            m.tablet(-2.037 if s<0 else .023,0.,level,.057,1.087,.146,rng.choice(OAK),.009)
        for h in (.954,1.481):
            m.tablet(-2.076,.343*s,h,.034,.539,.067,SCALE,.006)
    for j in range(-3,4):
        m.tablet(-1.026,j*.17,.866,2.188,.167,.078,rng.choice(OAK),.01)
    for x,y,a in ((-.488,.26,.114),(-1.257,-.197,2.46)):
        with place(m,x,y,.941,a,1.26):
            sack(m,0.,0.)
    slope=.249
    for j in range(first,len(m.p)):
        x,y,z=m.p[j]
        m.p[j]=(hub+(x-hub)*cos(slope)+(z-.682)*sin(slope),y,
                .682-(x-hub)*sin(slope)+(z-.682)*cos(slope))


def lapped_roof(m,rng,half,w,eave,slope):
    """Irregular hand-riven boards descending towards the street."""
    count=round(2.*w/.193)
    pitch=w*2/count
    for i in range(count):
        y=-w+(i+.5)*pitch
        end=half-rng.uniform(0.,.039)
        start=len(m.p)
        m.tablet((end-half)*.5,y,eave,end+half,pitch+.006,.056,rng.choice(OAK),.008)
        for x in (-.702*half,.681*half):
            m.turn(x,y+rng.uniform(-.047,.047),eave+.051,[(0,.013),(.009,.01)],IRON,7)
        for j in range(start,len(m.p)):
            u,v,z=m.p[j]
            m.p[j]=(u,v,z-slope*u-.091*(v-y)+.009*sin(4*u+3*y))
    for s in (-1,1):
        x=.687*s*half
        m.tablet(x,0,eave-.126-x*slope,.094,1.96*w,.131,TAR)


def woodpile(m):
    rng=Random(9271)
    for i in range(4):
        y=-1.438+i*.954
        for s in (-1,1):
            x=s*.488
            m.tablet(x,y,-.217,.111,.108,1.843-x*.278,rng.choice(OAK))
        m.tablet(0,y,.039,1.221,.109,.105,TAR)
    for j in range(-3,4):
        m.tablet(j*.156,0,.134,.153,2.984,.065,rng.choice(OAK),.011)
    for z in (.336,.593,.852,1.116,1.377):
        m.tablet(-.568,0,z,.053,2.989,.166,rng.choice(OAK))
    lapped_roof(m,rng,.715,1.543,1.663,.278)
    # A few short rows have been taken from the middle bay. Billets use the inn's
    # real end grain rings, with fresh knots exposed along the split.
    for bay in range(3):
        for row in range((5,3,5)[bay]):
            for j in range(4):
                y=-1.448+.954*bay+.176+.204*j
                u=rng.uniform(-.051,.046)
                radius=rng.uniform(.103,.119)
                if bay==2 and row==4 and j==1:
                    continue
                for k in range(3):
                    start=2*pi*k/3+.184*row
                    arc=[(radius*cos(start+i*.331),radius*sin(start+i*.331)) for i in range(7)]
                    first=len(m.p)
                    billet(m,rng,y,.309+.206*row,arc)
                    for p in range(first,len(m.p)):
                        x,v,h=m.p[p]
                        m.p[p]=(x*1.793-.834+u,v,h)


def cooper(m):
    for x,y,a,scale in ((-.131,-.426,-.345,1.351),(-.246,.463,1.17,1.144)):
        with place(m,x,y,-.043,a,scale):
            cask(m,0,0)
            if y<0:
                rope(m,0,0)
    with place(m,.339,.115,-.02,.771,1.268):
        sack(m,0,0)


def basket(m,seed):
    """Splints interlock with the stakes, then tuck beneath a bound rim."""
    rng=Random(seed)
    m.turn(0,0,.001,[(0,.177),(.011,.206),(.025,.206),(.033,.197)],WILLOW[0],24)
    for a in circle(18):
        x,y=cos(a),sin(a)
        m.tube([(x*r,y*r,z) for z,r in ((.013,.199),(.098,.236),(.287,.281),(.308,.273))],
               .008,rng.choice(WILLOW),5)
    for j in range(13):
        z=.022+j*.0219
        rim=[]
        for a in circle(54):
            r=.201+.072*(z/.29)**.736+(-1)**j*.012*cos(9*a)
            h=z+.003*sin(3*a+1.09*z)
            rim.append([((r+d)*cos(a),(r+d)*sin(a),h+t) for d,t in
                       ((-.006,-.011),(.006,-.011),(.006,.011),(-.006,.011))])
        m.loft(rim,rng.choice(WILLOW),True)
    for z in (.291,.306):
        m.tube([(.276*cos(a),.276*sin(a),z) for a in circle(44)],
               .013,WILLOW[0],6,True,(0,0,1))
    for s in (-1,1):
        m.tube([(.102*cos(a),s*.266,.295+.082*sin(a)) for a in circle(32)[:17]],
               .014,WILLOW[1],7,axis=(0,1,0))


def stall(m):
    rng=Random(9178)
    for s in (-1,1):
        y=s*1.531
        for x in (-.654,.657):
            m.tablet(x,y,-.227,.134,.156,2.506-.135*x,rng.choice(OAK))
            m.tube([(x,y,1.868),(x,s*1.131,2.195-.135*x)],
                   .068,TAR,5)
        m.tablet(0,y,.117,1.478,.153,.145,TAR)
        m.tablet(0,y,.754,1.486,.15,.108,OAK[0])
        for j in range(8):
            m.tablet(-.541+.154*j,y,.202,.147,.071,1.974,rng.choice(OAK),.008)
        for h in (.366,1.869):
            m.tablet(0.,s*1.587,h,1.361,.064,.107,TAR)
            for x in (-.605,.605):
                peg(m,x,s*1.616,h,s)
    lapped_roof(m,rng,1.047,1.738,2.373,.135)
    for j in range(22):
        y=-1.459+j*.139
        m.tablet(-.656,y,.116,.068,.135,2.229,rng.choice(OAK),.009)
        m.tablet(.565,y,.131,.049,.136,.691,rng.choice(OAK),.009)
    for h in (.128,.749):
        m.tablet(.607,0,h,.074,3.07,.117,OAK[0])
    for x in (.456,.63,.804,.978):
        m.tablet(x,0,.829,.171,3.113,.094,rng.choice(OAK),.009)
    m.tablet(.236,0,2.121,.17,3.064,.211,TAR)
    # Paired shutters, a sliding bolt and under-counter pegs.
    for s in (-1,1):
        for j in range(9):
            m.tablet(.291,(.094+.158*j)*s,.91,.083,.153,1.219+rng.uniform(-.011,.017),
                     rng.choice(OAK),.007)
        for h in (.986,1.867):
            m.tablet(.362,.729*s,h,.074,1.366,.127,OAK[2])
            m.tablet(.411,s*1.127,h+.034,.035,.711,.074,SCALE)
            for j in range(4):
                y=s*(.859+.167*j)
                m.tube([(.414,y,h+.069),(.447,y,h+.069)],.017,IRON,7,axis=(0,0,1))
        m.tube([(.33,.089*s,1.043),(.33,1.402*s,1.916)],.058,TAR,5)
        m.tablet(.389,s*.14,1.366,.114,.097,.177,IRON)
    m.tube([(.428,-.318,1.46),(.428,.317,1.46)],.034,SCALE,12)
    for x,y,a,scale in ((.738,-.93,.76,.852),(.727,.982,.25,1.032),(.746,.397,2.1,.692)):
        with place(m,x,y,.921,a,scale):
            basket(m,rng.randrange(16000))


def bucket(m):
    rng=Random(77)
    m.turn(0,0,0.,[(0,.144),(.02,.156)],OAK[2],18)
    for a in circle(16):
        h=rng.uniform(.322,.334)
        m.loft([[((r+t)*cos(a+b),(r+t)*sin(a+b),z)
                 for t,b in ((-.024,0.),(-.005,0.),(.001,.04),
                             (.001,.357),(-.005,.39),(-.024,.39))]
                for z,r in ((.001,.154),(h-.006,.196),(h,.19))],rng.choice(OAK))
    for z in (.066,.249):
        m.loft([[((r+z*.128)*cos(a),(r+z*.128)*sin(a),z+d)
                 for r,d in ((.148,-.018),(.161,-.018),(.164,.018),(.148,.018))]
                for a in circle(36)],SCALE,True)
    m.tube([(0,.193*cos(a),.251+.258*sin(a)) for a in circle(40)[:21]],
           .008,IRON,7)


def well(m):
    rng=Random(412)
    # Deep inner shaft, irregular ring courses and worn capstones.
    for row in range(5):
        z=-.225+row*.215
        a=pi*row/14.
        for n in range(14):
            b=a+tau/14
            r=rng.uniform(.982,1.011) if row==4 else rng.uniform(.927,.956)
            h=rng.uniform(.215,.227)
            section=[(.599,0.),(r-.021,0.),(r,.018),(r,h-.033),(r-.024,h),
                     (.607,h),(.578,h-.025),(.578,.018)]
            rings=[]
            for j in range(6):
                theta=a+.003+(b-a-.006)*j/5
                rings.append([((d+rng.uniform(-.004,.006))*cos(theta),d*sin(theta),
                               z+u+rng.uniform(-.004,.005)) for d,u in section])
            m.loft(rings,whinstone(rng,43 if row==4 else 32,113))
            a=b
    m.turn(0,0,.036,[(0,.636),(.067,.637)],WATER,48)
    for s in (-1,1):
        y=.802*s
        m.tablet(0,y,.801,.19,.192,2.313,OAK[2])
        m.tablet(0,y,2.433,1.886,.177,.162,OAK[0])
        for x in (-.661,.661):
            m.tube([(0,y,1.997),(x,y,2.486)],.069,TAR,5,axis=(0,1,0))
            m.tube([(0,y,3.16),(x*1.421,y,2.49)],.076,OAK[2],5,axis=(0,1,0))
        for z in (.867,.948,1.691,2.643):
            m.tablet(0,y,z,.213,.21,.065,SCALE,.011)
    for s in (-1,1):
        # The slate eaves overhang the supports. Raised lead seams shed rain.
        m.loft([[(s*x,y,z) for x,z in ((.008,3.128),(1.043,2.421),
                                        (1.043,2.525),(.008,3.244))]
                for y in (-1.071,1.071)],SLATE)
        for j in range(-3,4):
            m.tube([(0,j*.321,3.252),(s*1.039,j*.321,2.531)],.019,COPPER,7,axis=(0,1,0))
    axle(m,0.,0.,3.224,[(-1.064,.064),(1.064,.064)],COPPER,14)
    axle(m,0.,0.,1.77,[(-.982,.059),(-.544,.071),(-.513,.145),
                       (.513,.145),(.544,.071),(.963,.068)],OAK[0],27)
    m.tube([(0,-.962,1.77),(.273,-.962,1.429)],.041,SCALE,8,axis=(0,1,0))
    axle(m,.273,0,1.429,[(-1.072,.036),(-1.032,.042),(-.925,.041)],OAK[3],12)
    m.tube([(.153*cos(i*pi/16),-.285+.032*i/32,1.77+.153*sin(i*pi/16))
            for i in range(289)],.0164,CORD,7,axis=(0,1,0))
    m.tube([(.153,.003,1.77),(.157,.104,.339)],.0164,CORD,7)
    with place(m,.157,.104,-.165):
        bucket(m)


def trough(m):
    rng=Random(673)
    # Hollowed from one block with rounded returns and a chipped lip.
    def outline(a,b,w,k,water=False):
        for dx,dy,j in ((a,b,0),(-a,b,1),(-a,-b,2),(a,-b,3)):
            for i in range(k):
                t=pi*.5*(j+i/(k-1))
                yield dx+w*cos(t),dy+w*sin(t)
            n=1 if water else (13 if j%2 else 4)
            for i in range(1,n):
                t=1.-2.*i/n
                yield (dx+w*cos(pi*.5*(j+1)),dy*t) if j%2 else (dx*t,dy+w*sin(pi*.5*(j+1)))
    profile=[(-.106,.185,.611,.107),(.296,.186,.611,.118),(.556,.193,.615,.133),
             (.606,.186,.613,.123),(.631,.177,.606,.111),(.631,.139,.571,.067),
             (.598,.128,.561,.061),(.362,.118,.551,.049),(.266,.067,.492,.041)]
    rings=[]
    for h,a,b,w in profile:
        ring=[]
        for j,(x,y) in enumerate(outline(a,b,w,8)):
            bite=max(0.,.048-.027*abs(j-4)) if h>.55 else 0.
            wear=.004*sin(j*1.276)+.003*sin(j*.438)
            ring.append((x+rng.uniform(-.0016,.0016),y+rng.uniform(-.0016,.0016),
                         h+wear+rng.uniform(-.003,.003)-bite))
        rings.append(ring)
    m.loft(rings,"32_106_112_116")
    m.loft([[(x,y,z) for x,y in outline(.146,.58,.084,8,True)] for z in (.462,.517)],WATER)


def shingle(m):
    # Wall face at X=0. The shield is split into four planks at the shoulder.
    m.tablet(.018,0,-.268,.057,.16,.427,SCALE,.017)
    m.tube([(.029,0,0),(.782,0,.022),(1.118,0,.033),(1.197,0,.076),
            (1.194,0,.166),(1.124,0,.189),(1.078,0,.147)],
           [.037,.031,.027,.024,.026,.021,.014],SCALE,9,axis=(0,1,0))
    m.tube([(.031,0,-.206),(.206,0,-.074),(.399,0,-.011),(.549,0,-.028),
            (.634,0,-.124),(.609,0,-.211),(.545,0,-.215),(.526,0,-.166)],
           .021,IRON,8,axis=(0,1,0))
    for x in (.423,.996):
        for j in range(4):
            a=j%2
            m.tube([(x+.028*cos(t)*a,.028*cos(t)*(1-a),-.032-.098*j+.062*sin(t))
                    for t in circle(21)],.0077,IRON,7,True,axis=(1-a,a,0))
    for j in range(4):
        x=.269+j*.219
        def base(u):
            return -.911-.166*(1.-abs(u-.706)/.44)**2
        section=[(x,-.319),(x+.214,-.319),(x+.214,base(x+.214)),
                 (x+.107,base(x+.107)),(x,base(x))]
        m.loft([[(u,y,z) for u,z in section] for y in (-.046,.046)],OAK[(j+3)%5])
    for s in (-1,1):
        for z in (-.861,-.383):
            m.tablet(.706,.057*s,z,.903,.037,.057,SCALE,.006)
            for j in range(4):
                peg(m,.378+.219*j,.072*s,z+.03,s)
        # A worn copper sheaf. No lettering or modern signage.
        for j in (-1,0,1):
            y=.051*s
            m.tube([(.704-.091*j,y,-.791),(.704,y,-.701),(.704+.133*j,y,-.553)],
                   .014,COPPER,7,axis=(0,1,0))
            for i in range(4):
                x=.704+j*(.073+.019*i)
                z=-.598+.032*i
                for side in (-1,1):
                    m.tube([(x,y,z),(x+side*.027+j*.022,y,z+.043)],
                           [.019,.006],COPPER,6,axis=(0,1,0))


def washday(m):
    """A throwing jug and the herbs drying over the inn's wash stand."""
    rng=Random(511)
    # MoonInn.yard sets the oak boards exactly .798 m above the sill.
    # Pinch the pourer out of the rim and fold the clay back into the hollow.
    slip="40_87_107_87"
    with place(m,.422,.482,.797,.27):
        rings=[]
        for z,r in ((0,.079),(.006,.086),(.018,.086),(.025,.074),(.053,.098),
                    (.117,.127),(.162,.128),(.211,.112),(.257,.073),(.283,.064),
                    (.344,.069),(.352,.077),(.364,.077),(.366,.065),(.347,.058),
                    (.283,.053),(.246,.062),(.214,.081),(.184,.093),(.141,.091)):
            ring=[]
            for a in circle(44):
                pull=max(0.,-sin(a))**17*max(0.,(z-.283)/.083)**2
                rr=r+.0019*sin(3*a+7*z)+.001*sin(9*a+z)
                ring.append((rr*cos(a),rr*sin(a)-.048*pull,
                             z+.017*pull+.004*sin(4*a+.7)*z))
            rings.append(ring)
        m.loft(rings,slip)
        m.turn(0,0,.151,[(0,.102),(.008,.105)],WATER,24)
        for z,r in ((.162,.13),(.175,.128),(.279,.067),(.31,.069)):
            m.turn(0,0,z,[(0,r-.005),(.004,r+.002),(.008,r-.005)],"35_152_126_83",32)
        m.tube([(0,y,z) for y,z in ((.051,.325),(.112,.343),(.158,.336),
                (.197,.306),(.203,.262),(.197,.217),(.156,.161),(.108,.136))],
               [.028,.022,.019,.017,.017,.016,.021,.026],slip,10)
    # Oak-backed rush brush lying bristles-down beside the bowl.
    with place(m,.645,.493,.797,-.21):
        m.tablet(0,0,.032,.081,.176,.034,OAK[1],.012)
        m.tube([(0,y,z) for y,z in ((-.066,.056),(-.039,.091),(.039,.09),(.062,.056))],
               .013,TAR,7)
        for i in range(4):
            for j in range(9):
                x,y=(i-1.5)*.018,(j-4)*.018
                m.tube([(x,y,.036),(x*1.16,y*1.04,.003)],[.006,.011],rng.choice(WILLOW),5)
    with place(m,.722,.134,.003,.047,.862):
        bucket(m)
        m.turn(0,0,.183,[(0,.166),(.013,.168)],WATER,27)
    # Broken-leaf stems are tied to a peg rail with a loop of hemp.
    m.tablet(.092,-.088,1.921,.118,1.046,.128,OAK[2],.012)
    for y in (-.529,.358):
        m.tube([(.13,y,1.986),(.17,y,1.986)],.024,IRON,8,axis=(0,0,1))
    for i,y in enumerate((-.424,-.079,.247)):
        m.tube([(.093,y,1.975),(.226,y,1.991),(.242,y,2.031)],
               [.018,.02,.024],OAK[0],8,axis=(0,1,0))
        m.tube([(.209,y+.019*cos(a),1.908+.103*sin(a)) for a in circle(19)],
               .006,CORD,5,True)
        length=(.532,.384,.482)[i]
        for a in circle(13):
            span=rng.uniform(.044,.123)
            h=length*rng.uniform(.67,1.12)
            def stem(t):
                return .212+span*cos(a)*t,y+span*sin(a)*t,1.817-t*h
            m.tube([stem(t) for t in (-.12,0.,.36,1.)],[.003,.005,.004,.002],WILLOW[2],5)
            for t in (.28,.47,.68,.89):
                x,v,z=stem(t)
                k=a+t*6.
                l=rng.uniform(.064,.13)
                col=rng.choice(("30_89_99_60","30_59_74_42","30_114_117_72"))
                m.loft([[(x+l*(u*cos(k)-d*sin(k)),v+l*(u*sin(k)+d*cos(k)),
                         z-l*f+th) for d,th in ((-w,0),(0,.005),(w,0),(0,-.004))]
                        for u,f,w in ((0,0,.01),(.39,.26,.139),(.7,.88,.01))],col)
            x,v,z=stem(1.)
            col=("30_121_91_105","30_140_112_66","30_158_136_99")[i]
            m.turn(x,v,z-.059,[(0,.002),(.017,.011),(.045,.013),(.071,.006)],col,6)
        for z in (1.794,1.806,1.818):
            m.turn(.212,y,z,[(0,.023),(.006,.026),(.011,.022)],CORD,10)


def riddles(m):
    """Thin steamed-oak sieves, the last one propped against the stack."""
    rng=Random(7634)
    def sieve(r):
        m.loft([[((r+d)*cos(a),(r+d)*sin(a),z) for d,z in
                ((-.013,0.),(.001,0.),(.004,.012),(.01,.106),(.007,.112),
                 (-.003,.112),(-.008,.103))] for a in circle(34)],rng.choice(OAK),True)
        for h in (.016,.089):
            m.loft([[((r+d)*cos(a),(r+d)*sin(a),h+z) for d,z in
                    ((.001,0),(.013,.001),(.014,.014),(.001,.016))]
                    for a in circle(27)],COPPER,True)
        for j in range(-9,10):
            u=j*r*.101
            edge=(r*r-u*u)**.5
            m.tube([(-edge,u,.022),(edge,u,.022)],.004,WILLOW[0],4,axis=(0,0,1))
            m.tube([(u,-edge,.029),(u,edge,.029)],.004,WILLOW[2],4,axis=(0,0,1))
    for i in range(3):
        with place(m,.011*sin(i),-.238+i*.009,i*.108):
            sieve(.253-i*.016)
    first=len(m.p)
    sieve(.209)
    tilt=1.23
    for j in range(first,len(m.p)):
        x,y,z=m.p[j]
        m.p[j]=(x,.05+cos(tilt)*y+sin(tilt)*z,.21*sin(tilt)-sin(tilt)*y+cos(tilt)*z)
    for j in range(4):
        with place(m,.112,.425,.001+j*.036,-.14+j*.22):
            m.tablet(0,0,0,.327,.057,.036,OAK[j],.006)


def drying_line(m,dyer):
    """Pegged undyed linen or freshly fulled wool. The wall is local X=0."""
    rng=Random(248 if dyer else 102)
    def cord(y):
        # Wet cloth pulls the line down between the two oak outriggers.
        return 1.57+.214*y,y,-.113*(1.-(y/2.42)**2)

    m.tube([cord(j*2.42/24) for j in range(-24,25)],.015,CORD,7)
    for s in (-1,1):
        x,y,z=cord(s*2.42)
        m.tablet(.014,y,-.799,.189,.167,1.072,TAR,.024)
        m.tablet(x*.49,y,-.119,x+.238,.112,.095,OAK[0],.017)
        m.tube([(.085,y,-.731),(x*.78,y,-.106)],.063,OAK[3],7,axis=(0,1,0))
        for h in (-.659,-.231,.081):
            m.tablet(.041,y,h,.191,.182,.071,SCALE,.008)
            m.tube([(.116,y,h+.035),(.161,y,h+.035)],.024,IRON,7,axis=(0,1,0))
        m.turn(x,y,-.168,[(0,.039),(.216,.033),(.228,.048),(.261,.041)],SCALE,10)
        for j in range(3):
            m.tube([(x+.06*cos(a),y+.06*sin(a),-.044+.028*j) for a in circle(14)],
                   .015,CORD,5,True,axis=(0,0,1))
        m.tube([(x,y,.021),(x+.079,y,.026),(x+.153,y,-.059),
                (x+.184,y,-.267),(x+.177,y,-.337-.085*s)],.012,CORD,5,axis=(0,1,0))

    rust,indigo,linen,gold="50_124_57_41","50_49_65_77","50_174_157_124","50_160_113_61"
    if dyer:
        pieces=((-2.21,-1.52,.773,rust,gold),(-1.33,-.232,1.327,linen,indigo),
                (.214,1.57,1.131,indigo,linen),(1.724,2.21,.882,gold,rust))
    else:
        pieces=((-2.12,-.616,1.23,"50_154_147_125",rust),(-.407,.341,.748,indigo,gold),
                (.899,1.817,1.12,"50_137_126_99",linen))
    for lo,hi,length,ground,selvedge in pieces:
        phase=rng.uniform(0,tau)
        panels=round((hi-lo)*24.)
        rows=[]
        for i in range(panels+1):
            u=i/panels
            x,y,z=cord(lo+(hi-lo)*u)
            v=sin(pi*u)
            cut=length*(.915+.069*v+.074*(u-.5)*cos(phase))+.023*sin(18*u+phase)
            cut+=rng.uniform(-.008,.008)
            # A short return folds behind the line. The front opens into
            # deep flutes below each peg and a softer bowed centre.
            section=[(-.067+.023*sin(21*u),-.233-.129*v),(-.051,-.091)]
            section.extend((.035*cos(a*pi/6),.035*sin(a*pi/6)) for a in range(6,-1,-1))
            for t in (.054,.14,.25,.36,.5,.65,.78,.866,.892,.92,.963,.989,1.):
                wave=sin(33*u+phase+t*2.2)+.39*sin(61*u-3.04*t+phase)
                bulge=.144*v*sin(3.2*t)+.08*t*sin(7.1*u+phase)+.033*t*t
                section.append((.035+bulge+(.015+.06*t)*wave,-t*(cut+.029*wave)))
            back=[]
            for j,(a,b) in enumerate(section):
                left,down=section[max(0,j-1)]
                right,up=section[min(len(section)-1,j+1)]
                d=.009/((right-left)**2+(up-down)**2)**.5
                back.append((a+d*(up-down),b-d*(right-left)))
            rows.append([(x+a,y-.124*a+.026*b*sin(6*u+phase),z+b)
                         for a,b in section+back[::-1]])
        first=len(m.faces)
        m.loft(rows,ground)
        if selvedge not in m.materials:
            m.materials.append(selvedge)
        size=len(rows[0])
        for i in range(panels):
            for j in range(size):
                # The two coloured woven bands share the actual cloth vertices.
                k=min(j,size-2-j)
                if k in (16,19) or (i in (1,panels-2) and k>8):
                    m.paint[first+i*size+j]=m.materials.index(selvedge)
        for y in (lo+.055,hi-.073):
            px,py,pz=cord(y)
            for s in (-1,1):
                m.tablet(px+.047*s,py,pz-.091,.024,.037,.176,OAK[1],.005)
            m.tablet(px,py,pz+.051,.117,.041,.046,OAK[0],.008)
        for row in rows:
            if rng.random()<.16:
                continue
            x,y,z=row[size//2-1]
            m.tube([(x,y,z+.005),(x+.007,y-.006,z-.023),
                    (x+.011,y+.002,z-rng.uniform(.034,.074))],
                   [.005,.004,.001],ground,4)


def build():
    models={}
    for name,make in (("ValeCart",cart),("ValeWoodpile",woodpile),("ValeCooper",cooper),
                      ("ValeStall",stall),("ValeWell",well),("ValeTrough",trough),
                      ("ValeShingle",shingle),
                      ("ValeFaceWashday",washday),("ValeFaceRiddles",riddles),
                      ("ValeFaceDyeLine",lambda m:drying_line(m,True)),
                      ("ValeFaceHouseLine",lambda m:drying_line(m,False))):
        m=Carving()
        make(m)
        models[name]=[m.finish(name)]
    return models
