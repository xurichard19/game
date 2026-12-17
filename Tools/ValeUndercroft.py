"""Vaults below the household ranges. Service bays have a six-metre pitch.
Walls face +X, furniture faces -Y. Each unit has its origin on the flags.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random
from Keep import Carving, circle, pointed
from KeepCloth import settle, sampler
from ValeCathedral import place
from ValeCliffWork import beam, bolt, coin, purse, jewel, GOLD, BRONZE, GARNET, HEMP, PEWTER
from ValeGaol import (arch, wall, masonry, portal, fall, wet_patch, rushes, candle, keys, crock, scrolls,
                      docket, register, warrant, books, BLOCK, RIB, SLATE,
                      BED, TRIM, WALL, AIR, IRON, RUST, SCALE, EDGE, OAK, BRASS, SACK, RAG,
                      SEAL, LEATHER, GLAZE, PAPER, INK, SIDES, WAX, OXIDE, SOOT, SILT,
                      weep, sherds, quill)

FLAGS=("55_126_121_112","55_102_101_93","55_131_124_110","55_113_113_105")
RED="67_103_28_27"
GREEN="67_35_67_53"
CLOTH="56_180_155_118"
CORD="56_85_66_41"
PITCH="33_48_34_26"


def paving(m,w,d,seed):
    rng=Random(seed)
    cracks=Random(seed+231)
    m.tablet(0,0,-.24,w,d,.201,BED,.009)
    rows=round(d/.65)
    for j in range(rows):
        x=-w*.5
        while x<w*.5:
            end=x+rng.uniform(.72,1.35)
            if end>w*.5-.43: end=w*.5
            y=d*((j+.5)/rows-.5)
            height=.105+rng.uniform(-.006,.006)
            m.tablet(.5*(end+x),y,-.107,end-x-.008,d/rows-.011,height,rng.choice(FLAGS),.014)
            if cracks.random()<.123:
                z=height-.107
                points=[(x+.021+(end-x-.042)*i/7,y+cracks.uniform(-.054,.054)+.04*(i-3),z)
                        for i in range(8)]
                m.tube(points,[.002,.005,.004,.007,.005,.003,.005,.001],SOOT,4,axis=(0,0,1))
                a,b,h=points[4]
                m.tube([(a,b,h),(a+.035,b-.075,z),(a+.094,b-.107,z),(a+.109,b-.182,z)],
                       [.005,.003,.003,.001],SOOT,4,axis=(0,0,1))
            x=end


def bay(m):
    paving(m,6.,6.,161)
    rng=Random(6483)
    # Eight webs meet at the sloping groins. Split each web into courses
    # and recess the backing so mortar is visible between the voussoirs.
    for q in range(4):
        with place(m,0.,0.,angle=q*pi/2):
            def section(t,back):
                u,h=pointed(3.,3.17,t)
                return [(x,u,3.32+h+z) for x,z in
                        ((u-.013,back),(3.002,back),(3.002,.176),(u-.013,.176))]
            for i in range(10):
                m.loft([section((i+a)/10.,rng.uniform(-.011,.008)) for a in (.015,.985)],
                       rng.choice(BLOCK))
                m.loft([[(-x,y,z+.024) for x,y,z in section((i+a)/10.,0.)]
                        for a in (.014,.986)],rng.choice((SLATE,WALL,BLOCK[3])))
            for sign in SIDES:
                m.loft([[(sign*x,y,z+.088) for x,y,z in section(i/15,.038)]
                        for i in range(16)],BED)
            rib=[(u,u,3.25+h) for u,h in (pointed(3.,3.17,i/17) for i in range(18))]
            m.tube(rib,.187,RIB,8,axis=(1,-1,0))
            m.tube([(x,y,z-.164) for x,y,z in rib],.081,SLATE,7,axis=(1,-1,0))
    for r in (0.,pi/2):
        with place(m,0,0,angle=r):
            arch(m,-2.975,2.68,2.78,3.31,.233,.467,10)
    m.turn(0,0,5.978,[(0,.153),(.088,.327),(.121,.328),(.227,.433),
                      (.267,.433),(.342,.267),(.58,.318)],TRIM,16,.146)
    m.turn(0,0,5.912,[(0,.062),(.032,.157),(.08,.189)],BRONZE,14,.38)


def blind(m):
    wall(m,6.,0.,6.88,722,.31)
    for h,d,w in ((0.,.27,.286),(.256,.093,.208),(3.12,.22,.31),(3.328,.085,.19)):
        m.tablet(.043,0.,h,w,6.,d,RIB if h>.1 else SLATE,.022)
    rng=Random(983)
    fall(m,.25,-1.18,.133,1.47,17,rng)
    wet_patch(m,.311,1.72,.002,.188,.817,rng)
    weep(m,.184,1.531,.254,.212,SILT,rng)
    for y in (-1.79,-1.04):
        m.tube([(.142,y,.109),(.196,y,.109),(.203,y+.27,.139),(.136,y+.27,.139)],
               .022,SCALE,6,axis=(0,0,1))
        weep(m,.186,y,.112,.105,OXIDE,rng,3)


def opening(m):
    # Clear span 3.6 m. The backing follows the extrados up to the roof.
    arch(m,0,1.81,2.14,2.52,.307,.304,12)
    for s in SIDES:
        with place(m,0,s*2.435):
            wall(m,1.13,0.,6.88,71+s,.23)
        for j in range(12):
            slab=[]
            for k in (j,j+1):
                y,h=pointed(1.922,2.221,k/12)
                slab.append([(x,s*y,z) for x,z in ((-.187,2.52+h),(.146,2.52+h),(.146,6.88),(-.187,6.88))])
            m.loft(slab,BLOCK[(j+s)%5])
        for j in range(7):
            m.tablet(0,1.977*s,j*.36,.62,.343,.355,BLOCK[j%5],.019)
        for z in (0.,2.387):
            m.tablet(.001,2.03*s,z,.771,.46,.145,TRIM,.021)
        m.turn(.29,s*2.011,.132,[(0,.12),(.134,.134),(.216,.086),
                  (2.027,.078),(2.106,.134),(2.225,.138)],SLATE,9)
        m.rosette(.196*s,0,5.164,.364,7,BRONZE,.127,49)
        m.rosette(.213*s,0,5.164,.187,0,TRIM,.18,20)
    m.bow(.289,0,2.518,2.01,2.34,.063,SLATE,15)
    fall(m,.382,-1.998,.234,.287,12,Random(121))
    rushes(m,-.33,1.909,.31,.213,11,Random(137))


def light(m):
    # Splayed high cellar light, narrow enough for a single stone lintel.
    wall(m,6.,0.,3.283,827,.307)
    wall(m,6.,5.38,6.88,164,.307)
    for s in SIDES:
        with place(m,0.,s*1.913):
            wall(m,2.174,3.28,5.394,82+s,.307)
        m.tablet(.026,s*.776,3.267,.329,.17,2.18,RIB,.024)
    m.tablet(-.284,0.,3.218,.124,1.839,2.21,AIR,.013)
    for z in (3.155,5.304): m.tablet(.032,0,z,.485,2.044,.166,TRIM,.019)
    for x in range(-3,4):
        m.turn(.01,.215*x,3.257,[(0.,.027),(2.132,.024)],SCALE,7)
        for h in (3.696,4.772): m.tablet(.008,.215*x,h-.045,.088,.083,.09,RUST,.011)
    for h in (3.696,4.772):m.tablet(-.016,0,h-.024,.057,1.61,.05,IRON,.008)
    m.tablet(.05,0,0,.22,6.,.26,SLATE)
    wet_patch(m,.34,-.86,.001,.32,1.64,Random(581))
    for i in (-3,-2,1,3):
        weep(m,.272,.215*i,3.307,.135,OXIDE,Random(982+i))
    fall(m,.209,-.378,.17,.891,23,Random(142),(SILT,SOOT,SLATE))


def bridge(m):
    paving(m,3.83,1.76,523)
    for s in SIDES:
        with place(m,s*1.886,0,angle=pi if s>0 else 0):
            wall(m,1.76,0.,5.41,773+s,.312)
        rings=[]
        for j in range(13):
            w,h=pointed(1.879,2.244,j/12)
            rings.append([(s*w,y,2.52+h+d) for y,d in ((-.88,0),(.88,0),(.88,.36),(-.88,.36))])
        m.loft(rings,BED)
        fall(m,s*1.744,.041,.073,.676,15,Random(858+s))
        wet_patch(m,s*1.65,-.48*s,.003,.19,.352,Random(196+s))


def tun(m,rng,tap):
    # Each stave has a shoulder over the inset head. The hoops sit on
    # the curved section instead of crossing the widest point mid-air.
    def r(y): return .5-.079*(y/.65)**2
    for i in range(22):
        rings=[]
        for t in (-.65,-.571,-.35,0.,.35,.571,.65):
            a=tau*(i+.009)/22
            b=tau*(i+.991)/22
            rings.append([(d*cos(u),t,d*sin(u)) for u,d in
                          ((a,r(t)),(b,r(t)),(b,r(t)-.041),(a,r(t)-.041))])
        m.loft(rings,rng.choice(OAK))
    for s in SIDES:
        m.tube([(0,s*.563,0),(0,s*.601,0)],.427,OAK[0],24,axis=(0,0,1))
        for i in range(-3,4):
            z=i*.112
            ends=[sqrt(.162-(z+d)**2) for d in (-.055,.055)]
            m.loft([[(k*w,s*y,z+h) for w,h,y in
                     ((ends[0],-.055,.599),(ends[1],.055,.599),(ends[1],.055,.609),(ends[0],-.055,.609))]
                    for k in (-1,1)],rng.choice(OAK))
        for y in (.244,.567):
            m.tube([(0,s*v,0) for v in (y-.036,y-.028,y+.028,y+.036)],
                   [r(v)+k for v,k in ((y-.036,.008),(y-.028,.018),(y+.028,.018),(y+.036,.007))],
                   rng.choice((IRON,SCALE,EDGE)),22,axis=(0,0,1))
            for a in circle(11):
                m.tube([(k*cos(a),s*y,k*sin(a)) for k in (r(y)+.008,r(y)+.027)],.013,EDGE,6,axis=(0,1,0))
    m.tube([(0,-.605,.172),(0,-.639,.172)],.053,PITCH,10)
    # Old pitch dragged down by a leaking bung. One split stave in the
    # lower course is drawn together by an iron patch over the grain.
    wear=Random(722+len(m.p))
    for i in range(4):
        x=wear.uniform(-.037,.037)
        z=wear.uniform(-.064,.084)
        m.tube([(x,-.61,.142),(x-.004,-.609,.103),(x+.012,-.61,z)],
               [.012,.008,.002],PITCH,5)
    if tap or wear.random()<.44:
        z=wear.uniform(-.219,-.114)
        m.tube([(-.304+.039*j,-.609,z+wear.uniform(-.009,.009)) for j in range(8)],
               [.002,.005,.006,.004,.006,.003,.002,.001],PITCH,4,axis=(0,1,0))
        m.tablet(-.172,-.616,z-.092,.071,.019,.184,SCALE,.006)
        for h in (-.067,.067):
            bolt(m,-.172,-.627,z+h,.013)
    for i in range(rng.randrange(2,6)):
        x=.084+i*.036
        beam(m,(x,-.615,.047),(x+.021,-.615,.124),.008,.007,PAPER,.001)
    if tap:
        m.tube([(0,-.589,-.181),(0,-.67,-.181),(0,-.79,-.181),(0,-.845,-.241)],
               [.061,.042,.024,.032],BRONZE,10,axis=(1,0,0))
        m.turn(0,-.708,-.216,[(0,.037),(.1,.033),(.155,.018),(.179,.023)],BRASS,9)
        m.tablet(0,-.708,-.039,.191,.05,.046,PITCH,.012)


def casks(m):
    rng=Random(389)
    for s in SIDES:
        for x in (-1.524,0,1.524): m.tablet(x,.371*s,0,.315,.334,.277,SLATE)
        m.tablet(0,.371*s,.232,3.464,.208,.221,OAK[0],.021)
        for x in (-1.582,-.556,.556,1.582):
            m.tablet(x,.371*s,.449,.169,.211,.193,OAK[1])
        for i in (-1,0,1): bolt(m,i*1.104,.371*s-.103,.337,.023)
    for i in range(5):
        x=(i-1)*1.091 if i<3 else (i-3.5)*1.091
        with place(m,x,0,.923 if i<3 else 1.768,angle=rng.uniform(-.026,.026)):
            tun(m,rng,i==2)
    rushes(m,-1.08,-.691,.72,.154,27,rng)
    wet_patch(m,1.127,-.801,.003,.417,.317,rng)
    wet_patch(m,1.091,-.851,.001,.186,.151,rng,"68_77_27_19")
    for i in range(8):
        wet_patch(m,1.09+rng.uniform(-.19,.19),-.968-.047*i,.001,.019,.013,rng,"68_77_27_19")
    m.tube([(.649,-.914,.037),(.751,-.971,.037)],[.036,.029],RAG,10,axis=(0,0,1))


def bag(m,rng,mat):
    rows=[]
    for h,r in ((0,.24),(.055,.283),(.153,.316),(.314,.288),(.49,.262),
                (.602,.211),(.699,.071),(.74,.069),(.792,.14),(.811,.097),(.74,.038)):
        row=[]
        for a in circle(24):
            k=r*(1+.069*cos(8*a+h*5)+.046*sin(3*a-h*7))
            row.append((.08*h*h+k*cos(a),.831*k*sin(a),h+.036*h*sin(3*a)))
        rows.append(row)
    m.loft(rows,mat)
    # Follow the gathered cloth rather than passing straight through
    # the ridges. The dark thread catches at each end of the darn.
    def hem(i,j,depth):
        x,y,z=rows[i][j]
        return (x,y-depth,z)
    m.tube([hem(i,18,.005) for i in range(7)],.006,CORD,5)
    if mat!=RAG:
        m.loft([[hem(i,j,d) for j,d in ((15,.004),(16,.004),(17,.004),
                                        (17,.009),(16,.009),(15,.009))]
                for i in range(2,5)],RAG)
        for i in (2,4):
            m.tube([hem(i,j,.011) for j in (15,16,17)],.004,CORD,4,axis=(0,0,1))
    for i in range(1,6):
        for t in (.19,.52,.85):
            a,b=hem(i,18,.012),hem(i+1,18,.012)
            x,y,z=[u+t*(v-u) for u,v in zip(a,b)]
            m.tube([(x-.017,y+.009,z-.004),(x,y,z),(x+.017,y+.009,z+.004)],
                   .0028,HEMP,4,axis=(0,0,1))
    for h in (.69,.711,.734):
        m.tube([(.039+.087*cos(a),.071*sin(a),h+.006*cos(a*3)) for a in circle(14)],
               .013,CORD,5,True,axis=(0,0,1))
    m.tube([(.03,-.066,.722),(.118,-.172,.61),(.159,-.195,.441)],.01,HEMP,5)
    m.tablet(.143,-.211,.387,.099,.018,.145,LEATHER[2],.005)
    jewel(m,.143,-.222,.458,.025,SEAL)


def strongbox(m,rng):
    for i in range(5):
        m.tablet(0,0,.119*i,.961,.61,.116,rng.choice(OAK),.007)
    m.tablet(0,0,.601,1.,.632,.084,PITCH,.012)
    for x in (-.399,-.259,.259,.399):
        m.tablet(x,0,.665,.065,.66,.032,IRON,.006)
        for s in SIDES:
            m.tablet(x,.313*s,.011,.065,.034,.665,IRON,.005)
            for h in (.081,.498,.63):bolt(m,x,-.333,h,.011)
    m.tablet(0,-.319,.363,.174,.037,.258,BRONZE,.01)
    m.tablet(0,-.347,.476,.064,.027,.219,EDGE,.01)
    jewel(m,0,-.354,.418,.037,BRASS)
    for x in (-.399,.259):
        with place(m,x,-.331,angle=-pi/2):
            weep(m,0,0,.493,.109,RUST,Random(int(722+x*71)),3)


def stores(m):
    rng=Random(1828)
    for x in (-1.35,0.,1.35):m.tablet(x,0,0,.211,1.53,.149,PITCH,.013)
    for j in range(6):m.tablet(0,(j-2.5)*.25,.137,3.391,.245,.084,rng.choice(OAK),.012)
    for h in range(2):
        for i in range(3):
            with place(m,1.053*(i-1),.376,.221+.697*h,angle=rng.uniform(-.047,.047)):strongbox(m,rng)
    for i in range(5):
        with place(m,.63*(i-2),-.341,.222,rng.uniform(-.46,.45),rng.uniform(.84,1.06)):
            bag(m,rng,rng.choice((SACK,CLOTH,RAG)))
    rushes(m,.8,-.79,.836,.24,37,rng)
    for i in range(57):
        x=rng.gauss(-.57,.184)
        y=rng.uniform(-.705,-.584)
        m.turn(x,y,.221,[(0,.005),(.005,.009),(.011,.003)],HEMP,5)


def trestle(m,rng):
    for side in SIDES:
        x=side*1.157
        m.tablet(x,0,-.01,.219,1.07,.141,PITCH,.016)
        m.tablet(x,0,.749,.186,1.02,.142,OAK[0])
        for y in (-.322,.322):
            m.turn(x,y,.111,[(0,.103),(.085,.109),(.133,.068),(.47,.075),
                              (.536,.095),(.568,.081),(.668,.117)],OAK[1],9)
        beam(m,(x,0,.284),(x*.507,0,.822),.153,.112,OAK[1])
        m.tablet(0,.464*side,.694,2.794,.095,.171,OAK[0])
        for i in range(-3,4): bolt(m,i*.387,.514*side,.768)
    m.tablet(0,0,.226,2.719,.128,.142,PITCH)
    for j in range(5):
        m.tablet(0,(j-2)*.243,.847,3.+rng.uniform(-.025,.018),.238,.103,rng.choice(OAK),.012)
    # The tools hold down the centre of the runner. The two free ends
    # settle independently over the slats, leaving a longer drop in front.
    wear_seed=197+len(m.p)+504  # original runner and fringe vertex count
    section=((-.643,.442),(-.641,.543),(-.638,.687),(-.637,.802),
             (-.629,.901),(-.617,.949),(-.597,.958),(-.496,.958),
             (-.344,.958),(-.181,.958),(.075,.958),(.248,.958),
             (.443,.958),(.597,.958),(.617,.947),(.628,.881),
             (.633,.783),(.635,.664),(.638,.609))
    def cut(i,y,z):
        u=i/12.
        flutter=(.958-z)*1.85
        fold=.026*sin(12*u-7*z)+.012*sin(23*u+3*z)
        t=1 if y>0 else -1
        return (.3645*u+.013*flutter**2,y+t*flutter*fold,
                z+flutter**2*(.027*cos(9*u+t)+.035*u))
    cutout=[[cut(i,y,z) for i in range(-12,13)] for y,z in section]
    pins=[[j in (6,13) or (7<=j<=12 and abs(i)<7) for i in range(-12,13)]
          for j in range(len(section))]
    support=[[.957 if 6<=j<=13 else .32]*25 for j in range(len(section))]
    cloth=settle(cutout,pins,floor=support,slack=.015,drop=.028,wind=(.12,-.41,0.))
    for j,row in enumerate(cloth):
        if 6<=j<=13:continue
        for i,(x,y,z) in enumerate(row):
            row[i]=x,(-1 if j<6 else 1)*max(abs(y),.62),z
    field=sampler(cloth)
    def point(u,j,h=0.):
        x,y,z=field(u,j/(len(section)-1))
        if j<6:return x,y-h,z
        if j>13:return x,y+h,z
        return x,y,z+h
    # One continuous shell keeps the warp smooth without hidden faces
    # between adjacent strips. Only the two outer edges turn under.
    m.loft([[point(i/24,j) for i in range(25)]+
            [point(i/24,j,-.006) for i in range(24,-1,-1)] for j in range(len(section))],RED)
    for s in SIDES:
        for off,width in ((.429,.008),(.394,.0025)):
            m.tube([point(.5+off*s,j,.002) for j in range(len(section))],
                   width,BRASS,6,axis=(1,0,0))
    for i in range(34):
        x,y,z=point((i+.5)/34,0,-.003)
        m.tube([(x,y,z+.005),(x+.005,y-.007,z-.029),(x-.006,y,z-.092+rng.uniform(-.02,.026))],
               .0042,HEMP,4,axis=(1,0,0))
    # Wear on the bare boards does not depend on cloth tessellation.
    wear=Random(wear_seed)
    # Broken arcs of cup marks, long splinters pulled out of the boards,
    # and a wedge holding the front rail in place.
    for x,y,r in ((1.272,-.048,.103),(1.199,-.139,.092),(-1.172,.041,.069)):
        for a,length in ((.11,1.12),(1.55,2.64),(4.273,1.028)):
            m.tube([(x+r*cos(a+length*i/10),y+r*sin(a+length*i/10),.95) for i in range(11)],
                   [.0018]+[wear.uniform(.003,.006) for i in range(9)]+[.001],PITCH,4,axis=(0,0,1))
    for i in range(13):
        x=wear.uniform(.618,1.26)*wear.choice(SIDES)
        y=wear.uniform(-.538,.524)
        m.tube([(x-.175,y,.95),(x,y+.01,.951),(x+.104,y+.007,.95)],
               [.001,.004,.0006],wear.choice((PITCH,OAK[3])),4,axis=(0,0,1))
    m.loft([[(x,y,h) for y,h in ((-.586,.725),(-.489,.722),(-.51,.842),(-.556,.856))]
            for x in (.891,.981)],OAK[3])
    for i in range(4):
        a,b,h=point(.5+(-.301+.008*i)/.729,0)
        m.tube([(a,b,h),(a-.009+.002*i,b-.007,h-.101),
                (a-.032+.008*i,b-.013,h-.125-.014*i)],.0029,HEMP,4)
    return point


def vigil(m):
    m.turn(-1.206,.387,.948,[(0,.173),(.035,.157),(.05,.19),(.068,.166)],BRONZE,14)
    for x,y,h in ((-1.282,.335,.188),(-1.19,.441,.345),(-1.113,.331,.107)):
        candle(m,x,y,1.009,h)
    rng=Random(8271)
    wet_patch(m,-1.241,.236,.948,.084,.09,rng,WAX)
    for i in range(6):
        x=-1.237+rng.uniform(-.057,.04)
        m.tube([(x,.235,1.02),(x+.005,.197,1.001),(x,.199,.953)],
               [.009,.014,.019],WAX,6)
        m.turn(x+rng.uniform(-.117,.141),rng.uniform(.074,.177),.948,
               [(0,.013),(.007,.017),(.012,.007)],WAX,7)


def tithe(m):
    # Unsettled customs dues. One pan still holds the last handful of coin.
    rng=Random(3711)
    trestle(m,rng)
    vigil(m)
    m.turn(0,.102,.957,[(0,.229),(.061,.222),(.091,.134),(.133,.076),
                        (.224,.048),(.978,.035),(1.04,.075),(1.14,.03)],BRONZE,14)
    beam(m,(-.622,.102,1.893),(.622,.102,2.027),.035,.059,GOLD,.007)
    jewel(m,0,.049,1.957,.067,GARNET)
    for s in SIDES:
        x=.574*s
        z=1.348+s*.062
        m.turn(x,.102,z,[(0,.071),(.042,.197),(.073,.234),(.081,.227),(.058,.18),(.012,.076)],BRASS,18)
        for a in circle(3):
            m.tube([(x+.227*cos(a),.102+.227*sin(a),z+.072),(x,.102,z+.61)],.0048,BRONZE,5)
        if s>0:
            m.turn(x,.102,z+.013,[(0,.079),(.113,.065),(.136,.041),(.154,.052)],EDGE,10)
        else:
            for i in range(13):
                a=.107*cos(i*2.47); b=.107*sin(i*2.47)
                coin(m,x+a,.102+b,z+.032+.005*(i//4),.031,GOLD,True)
    for j in range(4):
        x=.51+.137*j
        for i in range(1+2*j):coin(m,x,-.323,.952+.006*i,.04,BRASS,i==j*2)
    with place(m,1.244,.251,.955,-.386):purse(m,rng)
    with place(m,-.821,-.296,.951,.221):warrant(m)
    for i in range(19):coin(m,rng.uniform(-1.41,-.526),rng.uniform(-.051,.197),.953,.027,BRONZE)
    # A cut purse string trails away from a few lost pennies under the bench.
    m.tube([(1.302,-.558,.008),(1.38,-.479,.014),(1.613,-.464,.012),
            (1.588,-.362,.009),(1.416,-.376,.015)],.006,CORD,5,axis=(0,0,1))
    for i in range(6):
        coin(m,rng.uniform(1.306,1.676),rng.uniform(-.62,-.174),.005,.026,BRONZE,i==0)


def notice(m,x,y,z,seed):
    """Singled out by a wax mark and pinned to the rail. The lower right
    corner has pulled away in strips where the parchment hangs loose."""
    rng=Random(seed)
    with place(m,x,y,z):
        def page(s,t,bias=0.):
            v=.315*t
            curl=s*t*.021+.064*t**4+.008*t*sin(8*s)
            tear=(.018*cos(s*16)+.009*sin(s*43))*t**6
            return (s*.119-.017*t,-curl-bias,-v+tear+.009*s)
        for j in range(16):
            m.loft([[page((j+k)/8-1,i/6,d) for k,d in ((0,0),(1,0),(1,.004),(0,.004))]
                    for i in range(7)],PAPER)
        bolt(m,0.,-.01,-.021,.013)
        for i in range(8):
            s=-.801
            while s<.52:
                end=min(.846,s+rng.uniform(.209,.737))
                m.tube([page(s+k*(end-s)/4,.139+.064*i,.005) for k in range(5)],
                       .0035 if i==0 else .0021,INK,4,axis=(0,0,1))
                s=end+.127
        m.tube([page(.44,.727,.007),page(.391,.88,.011),page(.534,1.,.017),
                (.023,-.117,-.368)],.0052,RED,5)
        jewel(m,.036,-.044,-.242,.034,SEAL)
        for j in range(3):
            m.tube([page(-.73+j*.09,.978,.001),(-.096+j*.011,-.056,-.338-.017*j)],
                   [.006,.001],PAPER,4)


def seizure(m):
    # Each tied bundle keeps a docket with it. The valuables and the
    # numbered papers remain together on the shelf above the key hooks.
    rng=Random(5711)
    m.tablet(0,.283,.033,3.43,.087,2.57,PITCH)
    for x in (-1.66,0.,1.66):
        m.tablet(x,0,0,.124,.729,2.628,OAK[0])
    for j,z in enumerate((.181,.942,1.519,2.114,2.623)):
        m.tablet(0,0,z-.087,3.51,.735,.087,OAK[3],.009)
        for x in (-1.474,-.138,.138,1.474):bolt(m,x,-.366,z-.045,.018)
        if 0<j<4:
            for x in (-.828,.828):
                m.tablet(x,-.371,z-.069,.216,.014,.051,BRONZE,.003)
                for k in range(j+1):m.tablet(x-.05+.023*k,-.38,z-.064,.006,.004,.042,PITCH,.001)
    for x in (-.797,.797):
        with place(m,x,-.073,.181,angle=.017):strongbox(m,rng)
    with place(m,-.835,-.263,.943,angle=-pi/2):books(m,0,0,0,1.34,.377,rng)
    for i in range(4):
        with place(m,.328+.323*i,-.119,.942,angle=rng.uniform(-.32,.38)):purse(m,rng)
    for i in range(3):
        with place(m,-1.296+.464*i,-.026,1.519,angle=-pi/2):scrolls(m,4,37+i)
    for i in range(5):
        crock(m,.267+.289*i,-.024,1.519,.646+.08*sin(i),GLAZE[i%4])
    for x in (-1.255,-.628,.313,1.058):
        for i in range(3):
            with place(m,x,-.067,2.114+i*.109,angle=rng.uniform(-.226,.218)):
                docket(m,rng.choice(LEATHER))
    for x in (-1.626,1.62):
        bolt(m,x,-.372,1.913,.026)
        with place(m,x,-.429,1.804,angle=-pi/2,scale=.86):keys(m,3,rng)
    notice(m,1.22,-.383,1.497,121)
    for x,y,a in ((-.148,-.416,.271),(-.29,-.484,1.16),(-.602,-.631,.701)):
        with place(m,x,y,.007,a):
            m.tablet(0,0,0,.221,.172,.002,PAPER,.0005)
            for i in range(6):
                m.tablet(-.018,.014*i-.032,.002,rng.uniform(.072,.16),.004,.001,INK,.0003)
    rushes(m,-1.403,-.354,.379,.137,12,rng)


def docket_table(m):
    rng=Random(761)
    trestle(m,rng)
    vigil(m)
    with place(m,0,-.183,.961,-pi/2+.14):register(m)
    with place(m,.744,.266,.951,-pi/2):scrolls(m,8,223)
    for j in range(3):
        with place(m,-.817,.249,.953+j*.109,.113*j):docket(m,LEATHER[j])
    with place(m,.683,-.284,.955,-.244):warrant(m)
    with place(m,-1.084,-.246,.957,angle=.24):purse(m,rng)
    # A signet, its dropped cord and a seal left at the edge of the desk.
    m.turn(1.11,-.256,.953,[(0,.042),(.019,.046),(.032,.021),(.079,.023),
                             (.104,.049),(.17,.044),(.191,.021)],BRONZE,12)
    m.tube([(1.109,-.25,1.132),(1.205,-.287,.988),(1.38,-.434,.965),
            (1.321,-.521,.967),(1.242,-.377,.966)],.006,RED,5)
    for j in range(4):
        coin(m,-.717+.065*j,-.332+.154*sin(1.72*j),.953,.026,BRASS,j==3)
    x,y=-.594,-.071
    wet_patch(m,x-.062,y,.946,.162,.071,rng,INK)
    for i in range(7):
        wet_patch(m,x+.023*i,y-.055-rng.uniform(.033,.149),.946,.013,.008,rng,INK)
    m.turn(x,y,.95,[(0,.055),(.012,.07),(.074,.068),(.096,.035),
                     (.108,.047),(.121,.044),(.121,.029),(.091,.029)],GLAZE[1],12)
    m.turn(x,y,1.05,[(0,.031),(.005,.031)],SOOT,9)
    with place(m,x-.23,y-.365,-.028):quill(m)


def vintner(m):
    rng=Random(291)
    runner=trestle(m,rng)
    vigil(m)
    with place(m,.17,.114,1.419,scale=.74):tun(m,rng,True)
    for x in (-.074,.416):
        m.tablet(x,.145,.962,.115,.832,.239,PITCH,.017)
    for i in range(4):
        crock(m,-.953 if i<2 else .994,(-.28,.18)[i%2],.95,.767 if i%2 else 1.02,GLAZE[i])
    m.turn(.172,-.452,.961,[(0,.066),(.021,.058),(.034,.026),(.082,.021),(.103,.066),
                             (.163,.091),(.186,.088),(.184,.081),(.146,.071)],PEWTER,13)
    m.turn(.172,-.452,1.103,[(0,.074),(.009,.076)],"68_77_27_19",13)
    wet_patch(m,.195,-.786,.002,.242,.116,rng)
    rushes(m,-.816,.065,.55,.32,34,rng)
    sherds(m,.885,-.627,45,GLAZE[3])
    wet_patch(m,.21,-.536,.955,.097,.083,rng,"68_77_27_19")
    for i in range(4):
        m.tube([runner(.5+(.209+.013*i+.003*(6-j))/.729,j,.001)
                for j in (6,5,4,3,2)], [.009,.008,.006,.004,.002],LEATHER[0],5)


def skirt(m):
    """Raised damp course at the foot of the internal crosswalls."""
    for z,d,h in ((-.04,.779,.216),(.152,.706,.213),(.317,.757,.097)):
        m.tablet(0,0,z,d,5.902,h,SLATE if z<.2 else RIB,.024)


def cross(m):
    masonry(m,0,6.,-.05,6.689,841)
    skirt(m)
    rng=Random(712)
    for s in SIDES:
        with place(m,0,0,angle=pi if s<0 else 0):
            fall(m,.465,s*1.12,.164,.814,18,rng)
            weep(m,.313,s*1.776,1.017,.616,SILT,rng)
            wet_patch(m,.481,s*1.746,.001,.22,.736,rng)
            # A fallen timber shelf has left two dogs in the bed joints.
            for y in (-1.12,1.156):
                m.tablet(.326,y,1.767,.124,.191,.091,SCALE,.013)
                m.tablet(.38,y,1.664,.057,.187,.131,IRON,.011)
                weep(m,.312,y,1.687,.357,OXIDE,rng,3)


def door(m):
    # The broad opening takes a barrel sledge. Spring below the bosses
    # and key the ring into the same bed as the adjacent vault ribs.
    portal(m,6.,2.066,2.241,2.415,6.689,121)
    rng=Random(141)
    for side in SIDES:
        with place(m,0,0,angle=pi if side<0 else 0):
            fall(m,.453,2.136,.181,.088,11,rng)
            rushes(m,.443,-2.23,.144,.186,17,rng)
            weep(m,.398,2.21,1.203,.973,SILT,rng,3)
            # A keeper recessed in the reveal, with two original hinge pins.
            m.tablet(.008,-2.068,1.147,.203,.032,.154,SCALE,.008)
            for z in (.503,1.831):
                m.tablet(.364,2.158,z,.236,.117,.109,IRON,.011)
                m.turn(.46,2.159,z,[(0,.045),(.144,.04),(.16,.027)],RUST,7)


def screen(m):
    """An issue counter built into a complete bearing wall. A low opening
    accepts a bundle of papers, the bars above it secure the locked stores.
    """
    rng=Random(7296)
    masonry(m,0,6.,-.034,.873,461)
    masonry(m,0,6.,2.327,6.689,467)
    for s in SIDES:
        masonry(m,s*2.151,1.698,.873,2.327,77+s)
        for j in range(4):
            m.tablet(0,s*1.376,.853+j*.372,.795,.217,.365,BLOCK[j],.021)
        m.tablet(0,s*1.117,.683,.914,.21,.217,SLATE,.031)
        m.tablet(0,s*1.117,.576,.757,.189,.137,RIB,.022)
    skirt(m)
    # Worn oak writing shelf with supports and an ashlar relieving arch.
    m.tablet(0,0,.797,.874,3.261,.148,SLATE,.017)
    for i in range(4):
        m.tablet((i-1.5)*.284,0,.939,.28,3.107,.092,rng.choice(OAK),.014)
    m.tablet(0,0,2.223,.847,3.36,.287,RIB,.029)
    arch(m,0,1.279,1.304,2.356,.396,.267,9)
    for i in range(-6,7):
        y=.184*i
        z=1.307 if abs(i)<2 else 1.008
        m.turn(0,y,z,[(0,.027),(2.29-z,.029)],SCALE,7)
        for h in (z+.014,2.061):
            m.turn(0,y,h,[(0,.038),(.021,.053),(.077,.046),(.11,.035)],RUST,7)
    for z in (1.303,2.064):
        m.tablet(0,0,z,.117,2.684,.075,IRON,.009)
    # Laced pennant in the tympanum, with the same seal on both sides.
    for s in SIDES:
        with place(m,0,0,angle=s*pi/2):
            m.tablet(0,-.345,3.178,.924,.155,.078,OAK[2],.01)
            def cut(u,v):
                fold=.017*sin(24*u+2.*v)+.012*cos(15*u-3.*v)
                low=2.233+.191*abs(u)+.023*sin(u*13)+.013*sin(u*29)
                return (.358*u,-.451-fold*min(1.,v*8.),3.199*(1-v)+v*low)
            cloth=[[cut(j/11,i/9) for j in range(-11,12)] for i in range(10)]
            pins=[[i==0 and j in (-9,0,9) for j in range(-11,12)] for i in range(10)]
            pennant=sampler(settle(cloth,pins,slack=.021,drop=.043,wind=(0,-.38,0)))
            def cloth_point(u,v,lift=0.):
                x,y,z=pennant(.5*(1+u),v)
                return x,y-lift,z
            for j in range(22):
                m.loft([[cloth_point((j+k)/11-1,i/9,h) for k,h in
                        ((0,0),(1,0),(1,.006),(0,.006))] for i in range(10)],GREEN)
            for off in (-.84,.84):
                m.tube([cloth_point(off,j/17,.008) for j in range(18)],.008,GOLD,5)
            m.tube([cloth_point(.461*cos(a)*(.85+.163*cos(a*7.)),
                                .345+.165*sin(a)*(.85+.163*cos(a*7.)),.01)
                    for a in circle(56)],.011,BRASS,5,True,axis=(0,1,0))
            for i in (-1,0,1):
                m.tablet(i*.29,-.412,3.141,.061,.119,.121,LEATHER[1],.008)
                jewel(m,.29*i,-.473,3.198,.019,BRASS)
            for i in range(-6,7,2):
                bolt(m,i*.184,-.067,1.34,.018)
            notice(m,.924,-.072,1.34,713+s)
            fall(m,.984,-.422,.883,.087,13,rng)
            weep(m,.351,-.235,.784,.367,OXIDE,rng)
    for i in range(4):
        with place(m,.273,.545,1.031+.003*i,angle=.032*i-.047):
            m.tablet(0,0,0,.327,.226,.003,PAPER,.0007)
            if i==3:
                for j in range(6):
                    m.tablet(0,j*.024-.079,.003,rng.uniform(.153,.237),.006,.001,INK,.0003)
                m.turn(.106,.065,.004,[(0,.034),(.005,.039),(.014,.031)],SEAL,8)


def build():
    result={}
    for suffix,fn in (("Bay",bay),("Wall",blind),("Arch",opening),("Light",light),
                      ("Bridge",bridge),("Casks",casks),("Stores",stores),("Tithe",tithe),
                      ("Seizure",seizure),("Docket",docket_table),("Vintner",vintner),
                      ("Screen",screen),("Cross",cross),("Door",door)):
        model=Carving()
        fn(model)
        name="ValeCellar"+suffix
        result[name]=[model.finish(name)]
    return result
