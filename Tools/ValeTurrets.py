"""Occupied tower rooms flanking the two household ranges.

The inward chord faces -Y, the outside window +Y. A rotated instance on
the west swaps the handed doorway. All furniture has a common floor datum.
"""
from math import atan2, sin, cos, pi, hypot, tau
from random import Random
from Keep import Carving, circle, pointed
from ValeCathedral import place
from ValeGaol import (IRON,BRASS,SLATE,RIB,TRIM,SHADOW,BED,WALL,BLOCK,SCALE,GLAZE,LEATHER,
                      OAK,SEAL,CHALK,PAPER,wall,arch,register,candle,crock,docket,keys,
                      vertical_chain,quill,books,warrant,wet_patch,rushes)
from ValeFeast import dish,ewer,loaf,goblet
from ValeYardCourt import _paired_lights
from ValeCliffWork import coin
DARK="33_46_31_24"
GOLD="59_204_155_78"
WOOL="56_105_37_33"
TEAL="56_38_69_66"
GREEN="56_69_82_38"
DOVE="56_215_191_146"
FIRE="51_233_110_31"
STEEL="34_120_121_113"
SIDES=(-1,1)


def walk(m, opening=0):
    """A short stone tunnel between the two independently vaulted ranges."""
    rng=Random(71856)
    for j in range(12):
        for i in range(5):
            m.tablet((i-2)*.874,(j+.5)*.6,-.18,.866,.594,.18,
                     rng.choice(("55_134_127_119","55_151_143_128","55_125_123_116")),.016)
    for s in SIDES:
        with place(m,s*2.205,3.6,angle=pi if s>0 else 0):
            if s == opening:
                for end in SIDES:
                    with place(m,0,end*2.316):
                        wall(m,2.59,0,3.08,321+end)
                        for z in (.12,2.72,2.96):
                            m.tablet(.081,0,z,.211,2.59,.152,TRIM)
                continue
            wall(m,7.22,0.,3.08,312+s)
            for z in (.12,2.72,2.96):
                m.tablet(.081,0,z,.211,7.19,.152,TRIM)
    m.tablet(0,3.6,5.17,4.8,7.24,1.88,BED)
    for i in range(13):
        a,b=i*pi/13,(i+1)*pi/13
        def rake(lo,hi,r,R):
            return [(d*cos(t),2.94+.931*d*sin(t)) for d,t in ((r,lo),(r,hi),(R,hi),(R,lo))]
        for j in range(9):
            m.loft([[(x,y,z) for x,z in rake(a,b,2.14+rng.uniform(.0,.016),2.42)]
                    for y in (j*.8,j*.8+.8)],rng.choice(BLOCK))
    for v in (.33,2.35,4.91,6.9):
        with place(m,0,v,angle=pi/2):
            arch(m,0,1.932,2.171,2.71,.27,.301)
            for s in SIDES:
                m.turn(0,s*2.049,0,[(0,.267),(.26,.26),(.37,.21),(.45,.158),
                    (2.37,.166),(2.48,.209),(2.6,.239),(2.72,.227)],TRIM,10)
                m.tablet(0,s*2.049,2.51,.526,.499,.19,RIB)
    for s in SIDES:
        for d in (.8,6.63): rushes(m,1.62*s,d,.42,.68,21,rng)
    with place(m,-opening*1.8 if opening else 1.8,3.65,2.1,-opening*pi/2 if opening else pi/2,.644):
        from ValeYardCourt import lantern
        lantern(m,0,0,0)


def shell(m):
    rng=Random(2894)
    # Eight ashlar panels, the two short returns shelter the entrance.
    corners=[(-3.79,-3.4),(3.79,-3.4),(3.79,1.28),(1.82,3.27),
             (-1.82,3.27),(-3.79,1.28)]
    m.tablet(0,0,6.84,7.98,7.35,.42,BED)
    for i,(a,b) in enumerate(zip(corners[1:],corners[2:]+[corners[0]])):
        x,y=(a[0]+b[0])*.5,(a[1]+b[1])*.5
        angle=atan2(b[1]-a[1],b[0]-a[0])+pi/2
        d=hypot(b[0]-a[0],b[1]-a[1])
        with place(m,x,y,angle=angle):
            wall(m,d+.109,0.,7.,291+i)
            for z,k,h in ((.044,.187,.178),(.204,.147,.134),(1.208,.108,.106),(4.49,.188,.194),(4.68,.27,.098)):
                m.tablet(.046,0,z,k,d+.081,h,TRIM if z>3 else RIB)
            if i in (1,2,3):
                with place(m,.124,0,1.45,scale=.98 if i==2 else .728):
                    _paired_lights(m,rng,2.62 if i==2 else 3.42,"57_155_178_193")
        u,v=b
        m.turn(u,v,0,[(0,.33),(.244,.34),(.423,.247),(.528,.182),
            (3.76,.177),(4.21,.236),(4.33,.313),(4.56,.345)],RIB,10)
        for h in (.28,.49,3.92,4.29,4.48):
            r=.271 if h<4.24 else .328
            m.turn(u,v,h,[(0.,r),(.067,r+.035),(.093,r)],TRIM,10)
    # A stone centre boss and radiating tiers of figured, gilded ribs.
    for a,b in zip(corners,corners[1:]+[corners[0]]):
        def web(t,s):
            return ((1.-s)*((1.-t)*a[0]+t*b[0]),(1.-s)*((1.-t)*a[1]+t*b[1]),4.53+2.31*sin(s*pi/2))
        for j in range(5):
            for k in range(4):
                m.loft([[(x,y,z+v) for t,v in ((k/4,0),((k+1)/4,0),((k+1)/4,.23),(k/4,.23))
                         for x,y,z in [web(t,s)]] for s in (j*.19,(j+1)*.19)],rng.choice(BLOCK))
        for p in (0,.5):
            m.tube([web(p,k/20.) for k in range(21)],.135 if not p else .085,TRIM,8,axis=(0,0,1))
            m.tube([(x,y,z-.088) for x,y,z in [web(p,k/20.) for k in range(21)]],.027,BRASS,6,axis=(0,0,1))
    m.turn(0,0,6.19,[(0,.13),(.091,.17),(.147,.326),(.46,.427),(.57,.56),(.71,.62)],RIB,14,.035)
    for a in circle(10):
        m.turn(.373*cos(a),.373*sin(a),6.45,[(0,.021),(.091,.086),(.208,.054)],BRASS,8)
    # Centre paving, side flags, a chased copper and slate eight-wind dial.
    for i in range(9):
        for j in range(8):
            m.tablet((i-4)*.868,(j-3.5)*.859,-.213,.86,.85,.211,
                     rng.choice(("55_127_124_115","55_141_135_122","55_119_113_108")),.014)
    m.turn(0,-.184,.001,[(0,1.568),(.009,1.555)],SLATE,48)
    for r,w,mat in ((1.52,.037,BRASS),(1.39,.014,GOLD),(1.02,.024,RIB),(.42,.023,BRASS),(.32,.019,BRASS)):
        m.tube([(r*cos(a),r*sin(a)-.184,.014) for a in circle(64)],w,mat,5,True,axis=(0,0,1))
    for i,a in enumerate(circle(16)):
        with place(m,0,-.184,angle=a):
            p=1.33 if not i%2 else .89
            m.loft([[(x,y,z) for x,y in ((.381,0),(.593,-.089),(p,0),(.593,.089))]
                    for z in (.011,.019)],TRIM if i%2 else BRASS)
            for q in (-.057,0,.057):
                m.tablet(1.457,q,.011,.077,.018,.008,GOLD)
    for s in SIDES:
        with place(m,3.56*s,-.91,0,pi if s>0 else 0):
            # Wainscot boards, fielded panels with a tracery rail.
            for j in range(10):
                y=(j-4.5)*.384
                m.tablet(.01,y,.19,.09,.38,1.92,rng.choice(OAK))
                m.tablet(.066,y,.37,.065,.28,1.45,DARK)
                m.tablet(.094,y,.413,.048,.237,1.343,OAK[0])
                m.bow(.12,y,1.59,.095,.14,.018,BRASS,8)
            for z in (.191,.329,1.79,2.04): m.tablet(.081,0,z,.197,3.87,.089,OAK[2])
            for j in (-1,1): candle(m,.12,1.619*j,2.13,.173+.037*j,.049)


def entry(m,x):
    # Cut the opening right up to the jamb where a drum meets a cross wall.
    for a,b in ((-3.93,x-1.14),(x+1.14,3.93)):
        if b-a>.073:
            with place(m,(a+b)/2,-3.28,angle=pi/2): wall(m,b-a,0,6.99,223)
    with place(m,x,-3.224,angle=pi/2):
        wall(m,2.34,3.371,6.99,319)
        arch(m,.055,1.063,1.39,2.14,.264,.215)
        for s in SIDES:
            m.tablet(.046,s*1.159,0,.421,.23,2.237,TRIM)
            for j in range(5): m.tablet(.272,s*1.177,j*.415,.084,.237,.397,BLOCK[j])
        for d in (-.62,.62):m.tablet(.019,d,3.04,.24,1.,.624,BED)


def joinery(m,rng):
    # Dovetailed writing table and its turned stretchers.
    for j in range(5): m.tablet(0,(j-2)*.214,.854,2.42,.211,.083,rng.choice(OAK),.012)
    for s in SIDES:
        m.tablet(0,.447*s,.658,2.23,.052,.201,DARK)
        m.tablet(0,.481*s,.761,2.116,.045,.061,OAK[2])
        m.tablet(1.01*s,0,.677,.112,.94,.176,OAK[0])
        for t in SIDES:
            m.turn(s*1.004,t*.406,0,[(0,.088),(.055,.117),(.124,.11),(.157,.063),(.19,.084),
               (.218,.057),(.327,.05),(.467,.097),(.54,.1),(.586,.059),(.62,.086),(.87,.088)],OAK[0],10)
            for k in range(7):
                m.turn(t*(.127+.136*k),s*.49,.721,[(0,.01),(.025,.016)],BRASS,7)
    m.tablet(0,0,.207,2.041,.115,.12,OAK[2])
    for s in SIDES: m.tablet(1.007*s,0,.195,.126,.864,.123,OAK[0])


def armillary(m):
    # An inclined brass ecliptic with day graduations, on a three-toed stand.
    for a in circle(3):
        with place(m,0,0,angle=a):
            m.tube([(.04,0,.16),(.21,0,.103),(.31,0,.035),(.345,0,.04)],.035,BRASS,9,axis=(0,1,0))
    m.turn(0,0,0,[(0,.118),(.072,.15),(.088,.101),(.25,.056),(.32,.082)],GOLD,16)
    m.turn(0,0,.664,[(0,.025),(.012,.057),(.066,.088),(.13,.069),(.156,.027)],BRASS,16)
    for k,(a,b,r,metal) in enumerate(((0,0,.478,GOLD),(pi/2,0,.494,BRASS),
                                    (.79,.47,.455,BRASS),(0,1.25,.426,GOLD),(0,1.66,.404,IRON))):
        def locus(t,l):
            x,y,z=l*cos(t),l*sin(t)*sin(b),l*sin(t)*cos(b)
            return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z+.743)
        n=(-cos(b)*sin(a),cos(b)*cos(a),-sin(b))
        m.tube([locus(t,r) for t in circle(80)],.012 if k else .022,metal,7,True,axis=n)
        if k in (0,3):
            for j,t in enumerate(circle(72)):
                m.tube([locus(t,r-.007),locus(t,r+(.034 if j%6 else .071))],.005,BRASS,5,axis=n)
    m.tube([(0,-.291,.211),(0,.291,1.275)],.017,STEEL,8)

def cage(m,rng):
    # Gilded mews with a single open hatch, an empty perch and a brass bell.
    for h in (.012,.094,.89):
        m.turn(0,0,h,[(0,.446),(.024,.456),(.047,.447)],BRASS,30)
    m.turn(0,0,0,[(0,.431),(.085,.431)],OAK[0],30)
    for j,a in enumerate(circle(32)):
        x,y=.432*cos(a),.432*sin(a)
        m.tube([(x,y,.12 if j not in range(22,27) else .62),
                (x,y,.916),(.88*x,.88*y,1.095),(.46*x,.46*y,1.211),(0,0,1.258)],
               .009 if j%4 else .015,GOLD,7,axis=(1,0,0) if abs(x)<.29 else (0,1,0))
    for h in (.142,.635,.81,1.074):
        r=.433 if h<1 else .39
        m.tube([(r*cos(a),r*sin(a),h) for a in circle(32)],.012,BRASS,6,True,axis=(0,0,1))
    m.turn(0,0,1.223,[(0,.08),(.045,.103),(.152,.023)],GOLD,10)
    m.tube([(-.431,0,.407),(.431,0,.407)],.024,OAK[2],7,axis=(0,1,0))
    with place(m,0,.14,.09,scale=.57): dish(m,GLAZE[1],GOLD)
    for j in range(26):
        a=rng.uniform(0,tau);r=rng.uniform(.11,.381)
        m.turn(r*cos(a),r*sin(a),.09,[(0,.011),(.015,.002)],DOVE,5)


def bell(m):
    # Cast shoulder, five moulding wires, hammered inscription bosses.
    def bellmetal(r,z):
        m.turn(0,0,z,[(0,r),(.048,r+.029),(.111,r-.093),(.174,r-.114),(.4,r-.201),
                       (.817,r-.269),(.932,r-.339),(1.,.09),(1.045,.087)],"59_116_79_43",36)
        for h,w in ((.01,r+.011),(.041,r+.026),(.204,r-.117),(.75,r-.245),(.81,r-.256)):
            m.turn(0,0,z+h,[(0,w),(.012,w+.012),(.026,w)],BRASS,32)
        for a in circle(16):
            m.turn((r-.208)*cos(a),(r-.208)*sin(a),z+.405,[(0,.012),(.089,.044),(.171,.009)],BRASS,7)
    bellmetal(.62,1.322)
    m.turn(0,0,1.107,[(0,.038),(.069,.103),(.16,.106),(.216,.044),(.421,.052)],IRON,14)
    m.tablet(0,0,2.36,2.7,.25,.28,OAK[0],.033)
    for s in SIDES:
        for x in (.18,.87):
            m.tablet(s*x,0,2.336,.079,.272,.345,IRON)
        m.tablet(1.06*s,0,0,.216,.684,2.423,OAK[1],.027)
        for j in SIDES:
            m.tube([(1.06*s,.321*j,.3),(1.06*s,.425*j,.621),(1.06*s,.07*j,1.41)],
                   .07,IRON,6)
        m.turn(1.06*s,0,2.61,[(0,.092),(.088,.116),(.21,.022)],BRASS,8)
    m.tube([(.861,-.07,2.62),(.901,-.25,2.18),(.909,-.321,.922),(.866,-.39,.632),
            (.786,-.39,.51),(.701,-.39,.591),(.742,-.392,.892)],.025,"56_144_111_72",8)


def loom(m,rng):
    # Warp-weighted loom. A handful of unpaired red threads are left tied off.
    for s in SIDES:
        m.tablet(1.12*s,0,0,.15,.195,2.51,OAK[1])
        m.tablet(1.12*s,0,0,.222,.859,.139,OAK[0])
    for h,d in ((.31,.05),(1.15,.038),(2.23,.083)):
        m.tube([(-1.216,0,h),(1.216,0,h)],d,OAK[0],10,axis=(0,0,1))
    for k in range(65):
        x=(k-32)*.029
        z=.46+.031*sin(5.*x)+.013*rng.random()
        m.tube([(x,.007,2.18),(x,-.024,1.18),(x,-.084,z)],.004,
               WOOL if k%8==0 else DOVE,5,axis=(1,0,0))
        if k%4==0:
            m.turn(x,-.084,z-.13,[(0,.024),(.028,.05),(.091,.039),(.13,.014)],GLAZE[0],7)
    for j in range(42):
        z=2.221-.024*j
        for k in range(12):
            x=(k-5.5)*.155
            v=abs((j%14)-7)+abs(k-5.5)*1.16
            mat=GOLD if k in (0,11) or 6<v<7 else TEAL if v<6 else WOOL
            m.tablet(x,-.059+.013*sin(x*8+z),z,.157,.027,.026,mat,.004)


def tower_goods(m,index):
    import KeepUse
    KeepUse.tower(m,index)
    rng=Random(698+index*71)
    with place(m,0,1.57):
        if index==1: bell(m)
        elif index==4: loom(m,rng)
        else:
            joinery(m,rng)
            with place(m,0,0,.938):
                if index==0:
                    with place(m,-.3,-.101,angle=1.49):register(m)
                    with place(m,.42,-.26,angle=.254):warrant(m)
                    with place(m,-.845,.14):docket(m,LEATHER[2])
                    for j in range(21):
                        coin(m,.51+rng.uniform(-.262,.32),rng.uniform(.033,.428),.002,.026)
                elif index==2:
                    with place(m,-.427,.132,angle=-.161):loaf(m,rng)
                    with place(m,.421,.18):ewer(m,GLAZE[1],BRASS)
                    for s in SIDES:
                        with place(m,s*.487,-.278):dish(m,GLAZE[2],BRASS)
                        with place(m,s*.842,-.14):goblet(m,rng,BRASS)
                elif index==3:
                    cage(m,rng)
                    with place(m,-.725,-.176,angle=-.175): warrant(m)
                    crock(m,.739,.15,0,.88,GLAZE[1])
                elif index==5:
                    armillary(m)
                    with place(m,.794,-.17,angle=.144,scale=.83):docket(m,LEATHER[0])
                    with place(m,-.794,-.14,angle=1.537,scale=.79): register(m)
                elif index==6:
                    for j in range(8):crock(m,-.836+.226*j,.273,0,.413+.031*j,rng.choice(GLAZE))
                    with place(m,-.47,-.151,angle=1.57):register(m)
                    for h in (.034,.059,.098):m.turn(.39,-.211,h,[(0,.172),(.091,.165)],GLAZE[1],19)
                    m.tube([(.392,-.219,.168),(.617,-.106,.408)],.044,CHALK,9)
                else:
                    # Small votives, one crown and a row of sealed petitions.
                    m.turn(0,0,0,[(0,.209),(.076,.237),(.082,.203),(.116,.192),
                                  (.124,.219),(.156,.218),(.15,.174),(.025,.169)],GOLD,28)
                    for j,a in enumerate(circle(9)):
                        m.turn(.202*cos(a),.202*sin(a),.143,[(0,.042),(.109,.017),(.161,.034),(.2,.009)],BRASS,7)
                    for j in range(7):
                        with place(m,.68*(1 if j%2 else -1),-.14,j*.042,angle=.12*j):
                            warrant(m)
                for s in SIDES:
                    candle(m,1.036*s,.341,.001,rng.uniform(.19,.476))
                    if index==7:
                        for j in range(6):candle(m,(.326+.102*j)*s,.35,0,rng.uniform(.187,.621),.036)
    # Recessed side fittings, each aligned to its individual return.
    for s in SIDES:
        with place(m,s*3.257,-.571,0,pi if s>0 else 0):
            if s<0 and index in (0,3,5,6):
                for i in (-1,1):m.tablet(.05,1.213*i,0,.533,.088,2.236,OAK[1])
                for j,h in enumerate((.152,.61,1.047,1.486,1.943,2.189)):
                    m.tablet(.04,0,h,.538,2.48,.064,OAK[0])
                    if j==5:continue
                    if index==6 or (j%3==2 and index!=0):
                        for k in range(-4,5):
                            crock(m,.11,k*.258,h+.065,rng.uniform(.244,.47),rng.choice(GLAZE))
                    elif index==0:
                        for k in range(-3,4):
                            with place(m,.302,k*.316,h+.427,scale=.55):
                                if (j*7+k)%9:keys(m,3,rng)
                    else:
                        books(m,.254,0,h+.065,2.21 if j%2 else 1.72,.284 if j<4 else .135,rng)
            else:
                # A long oak settle with pegged panelled front and tied cushions.
                m.tablet(.084,0,0,.53,2.39,.408,DARK)
                for k in range(5):
                    y=(k-2)*.457
                    m.tablet(.352,y,.044,.069,.415,.299,OAK[(index+k)%4])
                    m.rosette(.401,y,.185,.067,5,BRASS,.164,18)
                for k in (-1,1):
                    m.tablet(.084,.581*k,.409,.538,1.136,.128,TEAL if index%2 else WOOL,.073)
                    m.tablet(.088,k*1.17,.316,.577,.092,.394,OAK[1])
                if index in (2,4,7):
                    with place(m,.133,.553,.543,angle=.314):docket(m,LEATHER[1])
                for k in range(4):
                    with place(m,.32,.6*k-.92,1.864,scale=.75):
                        if k!=index%4:keys(m,2,rng)
    if index in (0,1,2,3):rushes(m,-1.056,-1.726,1.44,.45,62,rng)


NAMES=("Porter","Belfry","Vigil","Mews","Loom","Orrery","Physic","Crown")
def build():
    out={}
    def add(key,fn,*args):
        m=Carving()
        fn(m,*args)
        name='Vale'+key
        out[name]=[m.finish(name)]
    add("KeepLink",walk)
    add("TowerShell",shell)
    for name,x in (("Left",-2.721),("Centre",0.),("Right",2.721)):
        add("Tower"+name,entry,x)
    for i,name in enumerate(NAMES):add("Tower"+name,tower_goods,i)
    return out

