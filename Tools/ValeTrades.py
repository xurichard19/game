"""High Wynd households. Furniture centres on Z=0, trades back onto X=0.

Table fittings share the trestle origin raised .78 m. A dipped candle is
always at (.105, .165) with its flame centre another .225 m above the wood.
"""
from math import cos, pi, sin, tau
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
from ValeTrade import OAK, TAR, IRON, CORD, WILLOW, axle, basket, bucket


PLANED = ("33_128_98_70", "33_142_111_75", "33_103_80_63", "33_121_93_66")
SLIP = "35_166_131_83"
ASH = "35_81_103_85"
OCHRE = "40_148_76_47"
WAX = "40_218_187_132"
WOOL = ("36_116_45_37", "36_63_80_80", "36_165_117_57", "36_178_154_115")


def band(m, profile, finish, n=28):
    """A hollow rolled lip or hoop, with no cap across the bore."""
    m.loft([[(r*cos(t), r*sin(t), z) for z,r in profile] for t in circle(n)],finish,True)


def board(m, rng, x, z, w, length, mat, chip):
    # Riven board laid along Y. A split in the arris opens towards one end.
    rings=[]
    for t in (-1.,-.983,-.86,-.64,-.53,-.3,.06,.34,.62,.76,.89,.985,1.):
        end=abs(t)==1.
        a=w*.5-(.006 if end else 0.)
        cut=.013 if abs(t-chip)<.01 else 0.
        wear=rng.uniform(0.,.004)
        b=.009 if end else 0.
        section=((-a+.008,b),(-a,b+.006),(-a,.044-b-wear),
                 (-a+.007+cut,.052-b), (a-.007,.052-b),(a,.044-b),
                 (a,.007+b),(a-.008,b))
        rings.append([(x+u+.00085*sin(7*t+x),.5*length*t+.023*u,z+h) for u,h in section])
    m.loft(rings,mat)


def trestle(m):
    rng=Random(61231)
    for i,mat in enumerate((0,3,2,0,1)):
        x=.164*(i-2)
        board(m,rng,x,.728,.160,rng.uniform(1.625,1.645),PLANED[mat],rng.choice((-.86,.62,.89)))
        for s in (-1,1):
            y=s*.532+rng.uniform(-.011,.011)
            m.turn(x+.009,y,.775,[(0,.01),(.006,.009),(.008,.007)],TAR,7)
            # The old cleats were moved inwards, leaving a few square nail holes.
            if rng.random()>.38:
                m.tablet(x-.032,s*.689,.776,.009,.011,.005,"33_39_30_23",.001)
    m.tablet(0,0,.194,.087,1.345,.113,OAK[1],.008)
    for s in (-1,1):
        y=.531*s
        m.tablet(0,y,.631,.774,.11,.10,OAK[2],.012)
        m.tablet(0,y,.18,.552,.09,.138,OAK[3],.009)
        # A tusk tenon and a tapered removable key secure the stretcher.
        m.loft([[(x,y+s*v,z) for x,v in ((-.022,.056),(.022,.056),(.022,d),(-.022,d))]
                for d,z in ((.074,.127),(.10,.337),(.091,.354))],PLANED[0])
        for side in (-1,1):
            start=len(m.p)
            m.tablet(side*.294,y,0,.083,.118,.647,rng.choice(OAK),.009)
            for j in range(start,len(m.p)):
                x,v,h=m.p[j]
                m.p[j]=(x-side*.211*h,v,h)
            axle(m,side*.24,y+s*.051,.25,[(0,.017),(s*.017,.017),(s*.021,.014)],TAR,8)
        # The outer faces of two feet are bound where the oak split.
        for i in range(5):
            z=.073+.009*i
            m.tube([((.294-.211*z+.061*cos(t))*s,y+.077*sin(t),z+.003*sin(t+.7))
                    for t in circle(12)],.0052,CORD,5,True,(0,0,1))


def bench(m):
    rng=Random(2817)
    for s in (-1,1):
        board(m,rng,.087*s,.388,.171,1.245 if s>0 else 1.222,PLANED[1 if s>0 else 2],-.64)
        m.tablet(.109*s,0,.292,.044,1.118,.097,OAK[3],.007)
        # Notched cheeks allow the bench to sit over a raised floor joint.
        outline=((-.162,0.),(-.078,0.),(-.059,.066),(0.,.128),(.058,.066),
                 (.074,0.),(.162,0.),(.118,.306),(.083,.307),(.082,.39),
                 (-.084,.39),(-.084,.306),(-.112,.306))
        m.loft([[(x*k,s*(.487+v-.082*z),z) for x,z in outline]
                for v,k in ((-.046,.95),(-.038,1.),(.038,1.),(.046,.95))],OAK[1])
        for x in (-.076,.082):
            m.turn(x,s*.454,.435,[(0,.012),(.006,.013),(.008,.01)],TAR,8)
    m.tablet(0,0,.16,.059,1.128,.063,OAK[0],.009)


def stool(m):
    m.turn(0,0,.383,[(0,.168),(.009,.185),(.045,.192),(.059,.188),
                    (.067,.181),(.067,.141),(.062,.066)],PLANED[3],28)
    for a in circle(3):
        with place(m,0,0,angle=a):
            m.turn(.106,0,.437,[(0,.022),(.012,.024),(.014,.021)],OAK[2],9)
            start=len(m.p)
            m.turn(.185,0,0.,[(0,.022),(.016,.026),(.064,.024),(.126,.03),
                       (.148,.035),(.194,.033),(.301,.026),(.322,.028),
                       (.333,.037),(.373,.038),(.403,.031)],OAK[1],9)
            for j in range(start,len(m.p)):
                x,y,z=m.p[j]
                m.p[j]=(x-z*.196,y,z)
            m.tube([(.153,0,.153),(-.077,.133,.153)],.014,OAK[3],8,axis=(0,0,1))


def candle(m):
    with place(m,.105,.165):
        m.turn(0,0,0.,[(0,.059),(.005,.066),(.011,.069),(.026,.087),(.033,.086),
               (.038,.083),(.037,.079),(.019,.061),(.014,.039)],ASH,32)
        m.tube([(0,.089+.029*cos(t),.036+.028*sin(t)) for t in circle(20)],
               .007,ASH,7,True)
        band(m,[(.011,.019),(.009,.037),(.025,.032),(.05,.03),(.054,.02)],"34_109_84_56")
        m.turn(0,0,.021,[(0,.021),(.034,.023),(.1,.02),(.151,.019),
               (.168,.018),(.176,.015),(.164,.011),(.162,.007)],WAX,18)
        for a,end in ((.9,.138),(2.6,.092),(3.5,.136),(5.42,.05),(5.65,.131)):
            m.tube([(r*cos(a),r*sin(a),h) for r,h in
                    ((.014,.19),(.018,.18),(.021,end+.016),(.022,end),(.021,end-.005))],
                   [.004,.006,.003,.005,.002],WAX,7)
        m.tube([(0,0,.18),(0,0,.196),(.003,-.006,.207)],.0022,TAR,6)
        m.loft([[(u+r*cos(a),r*sin(a),h) for a in circle(12)] for u,r,h in
                  ((0,.004,.197),(0,.011,.207),(.001,.012,.218),(.004,.008,.237),
                   (.011,.003,.253),(.01,.001,.26))],"51_255_189_93")


def bowl(m, mat):
    # A missing chip in the rim and two hand-painted bands of slip.
    rings=[]
    for z,r in ((0,.054),(.005,.061),(.013,.061),(.017,.057),(.028,.082),
                (.042,.095),(.064,.111),(.082,.119),(.089,.12),(.093,.116),
                (.091,.111),(.083,.109),(.061,.097),(.027,.059),(.022,.043)):
        rings.append([((r+.0012*sin(3*a))*cos(a),r*sin(a),
                       z+.007*z*sin(4*a)-max(0.,z-.073)*max(0.,1.-6.*abs(3.32-a)))
                      for a in circle(40)])
    m.loft(rings,mat)
    for z,r in ((.059,.108),(.069,.114)):
        band(m,[(z-.002,r-.004),(z-.002,r+.001),(z+.002,r+.003),(z+.002,r-.001)],SLIP,40)


def jug(m):
    rings=[]
    for z,r in ((0,.057),(.008,.064),(.018,.063),(.02,.058),(.053,.082),
                (.086,.093),(.12,.091),(.142,.083),(.18,.052),(.202,.041),
                (.25,.042),(.257,.048),(.265,.046),(.264,.037),(.199,.034),
                (.158,.051),(.11,.063),(.064,.057)):
        rings.append([(r*cos(a)-.03*pull,r*sin(a),z+.011*pull+.004*z*sin(3*a))
                    for a in circle(32) for pull in [max(0.,-cos(a))**12*max(0.,(z-.21)/.055)**2]])
    m.loft(rings,OCHRE)
    m.tube([(x,0,z) for x,z in ((.035,.23),(.073,.244),(.114,.234),(.128,.215),
             (.13,.17),(.111,.128),(.085,.109))],
           [.017,.014,.013,.012,.011,.014,.017],OCHRE,9,axis=(0,1,0))
    for z,r in ((.194,.045),(.203,.042),(.218,.042)):
        band(m,[(z-.003,r-.003),(z,r+.003),(z+.003,r+.002),(z+.004,r-.004)],ASH)


def spoon(m):
    m.loft([[(-.044*r*cos(a),r*.032*sin(a),z) for a in circle(16)]
            for z,r in ((0,.29),(.01,.8),(.022,1.),(.025,.94),(.02,.83),(.006,.25))],PLANED[0])
    m.tube([(x,0,h) for x,h in ((.037,.019),(.057,.021),(.148,.015),(.176,.013),(.181,.014))],
           [.008,.007,.009,.013,.01],PLANED[0],8,axis=(0,0,1))


def meal(m):
    rng=Random(478)
    candle(m)
    with place(m,.15,.547,angle=.44):
        jug(m)
    with place(m,-.205,.525,angle=-.53,scale=.87):
        bowl(m,ASH)
    with place(m,-.195,-.312,angle=.46):
        bowl(m,OCHRE)
        m.turn(0,0,.04,[(0,.079),(.012,.096)],"35_115_82_52",32)
        for i in range(24):
            a,r=rng.uniform(0,tau),rng.uniform(.018,.079)
            with place(m,r*cos(a),r*sin(a),.049,a,.6+rng.random()*.45):
                m.turn(0,0,0.,[(0,.011),(.006,.013),(.011,.008)],
                       rng.choice(("40_150_97_41","40_154_137_89","40_90_96_49")),6)
    for x,y,a in ((-.264,.309,.234),(-.302,-.558,.14)):
        with place(m,x,y,angle=a):
            spoon(m)
    # Dark rye heel with scoring across the crust and a broken end.
    with place(m,.159,-.325,angle=.19):
        m.tablet(0,0,0.,.303,.431,.027,PLANED[2],.012)
        rings=[]
        for t in (-.99,-.9,-.73,-.59,-.54,-.49,-.31,-.21,-.16,-.11,.05,.17,.22,.27,.42,.5,.53):
            r=.116*(1.-t*t)**.5
            score=.009 if t in (-.54,-.16,.22) else 0.
            rings.append([((r+rng.uniform(-.003,.003))*cos(a),t*.173+.003*sin(4*a),
                           .028+max(0.,(.49+sin(a))*.68*r+.002*sin(9*a)-score*max(0.,sin(a))))
                           for a in circle(24)])
        m.loft(rings,"40_128_70_35")
        m.loft([[(x*k,y+d,.035+(z-.035)*k) for x,y,z in rings[-1]]
                for d,k in ((-.008,.925),(.004,.90))],"40_194_152_97")
        for i in range(30):
            x,y=rng.uniform(-.109,.121),rng.uniform(.098,.181)
            r=rng.uniform(.002,.009)
            m.turn(x,y,.027,[(0,r),(.88*r,.74*r)],rng.choice(("40_196_147_81","40_121_80_47")),5)


def flagon(m, tall):
    # Turn a hollow belly, pinch a pouring lip and pull out the strap handle.
    clay=ASH if tall else OCHRE
    rings=[]
    for h,r in ((0,.055),(.006,.063),(.014,.063),(.019,.057),(.041,.071),
                (.074,.078),(.097,.076),(.118,.071),(.135,.064),(.149,.057),
                (.177,.056),(.185,.061),(.192,.062),(.197,.059),(.197,.052),
                (.189,.049),(.149,.048),(.125,.056),(.094,.066),(.04,.057),(.02,.048)):
        ring=[]
        for a in circle(32):
            pull=max(0.,-cos(a))**10*max(0.,(h-.148)/.049)**2
            ring.append((r*cos(a)-.018*pull,r*sin(a),h+.008*pull+.007*h*cos(3*a)))
        rings.append(ring)
    m.loft(rings,clay)
    m.tube([(x,0,h) for x,h in ((.046,.168),(.081,.176),(.113,.166),(.128,.136),
                                (.127,.106),(.104,.073),(.069,.059))],
           [.016,.014,.011,.01,.011,.013,.018],clay,10,axis=(0,1,0))
    # Wet slip dragged in festoons while the clay was turning.
    for h,r in ((.041,.072),(.117,.071),(.133,.065)):
        band(m,[(h-.004,r-.004),(h,r+.003),(h+.003,r+.002),(h+.003,r-.004)],SLIP)
    if tall:
        m.tube([(.078*cos(a),.078*sin(a),.084+.013*sin(a*9)) for a in circle(96)],
               .0032,SLIP,5,True,(0,0,1))
        m.turn(0,0,.142,[(0,.051),(.012,.049)],"35_86_49_22",32)
    else:
        for a in circle(13):
            m.tube([(r*cos(a),r*sin(a),.084) for r in (.071,.079,.083)],
                   [.011,.011,.005],SLIP,7,axis=(0,0,1))
        m.turn(0,0,.051,[(0,.065),(.01,.068)],"35_96_56_24",32)


def draughts(m):
    """A game of nine men's morris abandoned midway through the moving phase."""
    rng=Random(7361)
    candle(m)
    with place(m,-.209,.294,angle=2.48):
        flagon(m,True)
    with place(m,.201,.533,angle=.42):
        first=len(m.p)
        flagon(m,False)
        for i in range(first,len(m.p)):
            x,y,h=m.p[i]
            m.p[i]=(1.12*x,1.12*y,.83*h)

    def stone(x,y,h,pale):
        mat=rng.choice(("27_208_192_160","27_222_206_171") if pale else
                       ("27_49_53_55","27_37_43_53"))
        with place(m,x,y,h,rng.uniform(0,tau),rng.uniform(.93,1.09)):
            rings=[]
            for z,r in ((0,.018),(.004,.024),(.011,.025),(.019,.02),(.023,.011)):
                rings.append([((r+.0013*sin(3*a))*cos(a),r*.91*sin(a),
                               z*(1.+.082*sin(5*a))) for a in circle(13)])
            m.loft(rings,mat)

    with place(m,-.013,-.27,angle=.087):
        # The three burnt squares are joined only at the side midpoints.
        # A chipped edge, old peg holes and knife marks survive from the seat.
        m.tablet(0,0,0.,.566,.564,.029,"33_173_134_83",.01)
        char="40_46_30_19"
        for a in circle(4):
            with place(m,0,0,angle=a):
                for r in (.074,.148,.222):
                    path=[(r+.0014*sin(j*4.9+r*25),r*(j*.25-1.),.028) for j in range(9)]
                    m.tube(path,.0046,char,6,axis=(0,0,1))
                    for y in (-r,0.):
                        m.turn(r,y,.027,[(0,.009),(.004,.012),(.006,.009)],char,10)
                m.tube([(.074,0,.028),(.148,.001,.028),(.222,0,.028)],
                       .0046,char,6,axis=(0,0,1))
                m.turn(.251,.251,.026,[(0,.01),(.005,.009),(.006,.006)],TAR,8)
                for j in range(5):
                    x=rng.uniform(.213,.26)
                    y=rng.uniform(-.19,.19)
                    m.tube([(x,y,.028),(x-.031,y+.022,.029),(x-.066,y+.061,.029)],
                           [.001,.0019,.0009],OAK[3],5,axis=(0,0,1))
        for x,y in ((-3,-3),(0,-3),(3,-3),(-2,0),(2,2),(-1,1),(1,0)):
            stone(.074*x,.074*y,.031,True)
        for x,y in ((3,0),(0,3),(0,-2),(2,0),(-1,-1),(0,1)):
            stone(.074*x,.074*y,.031,False)
    for x,y in ((-.116,-.633),(-.061,-.638),(-.08,-.693)):
        stone(x,y,0.,False)
    for x,y in ((-.081,.119),(-.139,.102)):
        stone(x,y,0.,True)


def bobbin(m, wool):
    m.turn(0,0,0,[(0,.036),(.005,.042),(.013,.04),(.017,.015),
                   (.107,.016),(.113,.039),(.12,.039),(.124,.032)],PLANED[1],13)
    for i in range(12):
        r=.029+.006*sin(.26*i)
        m.turn(0,0,.015+.0077*i,[(0,r-.003),(.005,r),(.009,r-.002)],wool,13)


def mending(m):
    candle(m)
    with place(m,.046,.564,angle=.34,scale=.744):
        basket(m,1649)
        for x,y,z,a,i in ((.06,-.096,.154,.2,0),(-.107,.055,.177,.55,1),(.112,.099,.152,-.42,2)):
            with place(m,x,y,z,a,1.):
                # Wrap the ball on crossed axes to catch the light in ridges.
                m.turn(0,0,-.095,[(-.001,.022),(.026,.068),(.072,.093),
                                   (.119,.093),(.17,.063),(.189,.024)],WOOL[i],16)
                for k in range(13):
                    a=k*.121
                    t=(k-6)*.077
                    r=.096*cos(t)+.003*sin(k)
                    m.tube([(r*cos(b)*cos(a)-.096*sin(t)*sin(a),r*cos(b)*sin(a)+.096*sin(t)*cos(a),
                            r*sin(b)) for b in circle(18)],.005,WOOL[i],5,True,axis=(-sin(a),cos(a),0))
        for j in (-1,1):
            m.tube([(-.014,.03,.065),(.048+.09*j,.14,.585)],.008,PLANED[0],7)
    # Unfinished patch, pinned at one corner with the thread trailing away.
    with place(m,-.035,-.389,angle=.14):
        rows=[]
        for i in range(23):
            x=(i-11)*.024
            line=[]
            for j in range(21):
                y=(j-10)*.025
                h=.009+.008*sin(34*x+1.3*sin(y*12))+.004*cos(67*x+8*y)
                line.append((x+.012*sin(y*27),y+.009*sin(49*x+y*5),max(.004,h)))
            rows.append(line+[(u,v,z-.004) for u,v,z in line[::-1]])
        m.loft(rows,WOOL[1])
        patch=[row[4:12]+row[-12:-4] for row in rows[6:13]]
        m.loft([[(x,y,h+.004) for x,y,h in row] for row in patch],WOOL[0])
        for row in patch:
            x,y,z=row[0]
            m.tube([(x,y-.009,z),(x,y,z+.007),(x,y+.01,z+.005)],.002,WOOL[3],5)
    for x,y,wool in ((.195,-.038,WOOL[0]),(-.206,.102,WOOL[3]),(-.282,.16,WOOL[1])):
        with place(m,x,y):
            bobbin(m,wool)
    m.tube([(-.19,.1,.033),(-.156,.047,.004),(-.209,.009,.004),(-.307,.03,.004),
            (-.336,-.042,.004),(-.327,-.153,.004),(-.299,-.217,.021),(-.204,-.304,.026)],
           .0024,WOOL[3],5,axis=(0,0,1))


def skein(m,x,y,z,length,wool):
    # Yarn doubled on a hook. A pair of tight hitches pinches the middle.
    for i in range(7):
        loop=[]
        for a in circle(28):
            h=(1.-sin(a))*.5
            w=.061-.043*max(0.,1.-abs(h-.42)*7.)
            loop.append((x+.031*cos(i+a*4),y+w*cos(a)+.012*sin(i+a*5),
                         z-.005*i-length*h))
        m.tube(loop,.011,wool,6,True)
    for i in range(3):
        m.tube([(x+.052*cos(a),y+.041*sin(a),z-.42*length+.011*i-.027)
                for a in circle(14)],.006,CORD,6,True,(0,0,1))


def loom(m):
    rng=Random(2201)
    for s in (-1,1):
        y=.742*s
        m.tablet(-.432,y,0.,.78,.116,.107,OAK[0],.012)
        start=len(m.p)
        m.tablet(-.604,y,.073,.108,.113,2.091,OAK[1],.014)
        for j in range(start,len(m.p)):
            x,v,h=m.p[j]
            m.p[j]=(x+.191*h,v,h)
        m.tube([(-.14,y,.069),(-.428,y,.901)],.052,OAK[3],6,axis=(0,1,0))
        for h in (.82,1.91):
            x=-.604+.191*h
            m.tube([(x,y,h), (x-.064,y,h), (x-.076,y,h)], [.021,.023,.017],TAR,8,axis=(0,0,1))
        m.tube([(-.253,y,1.794),(-.513,y,1.814),(-.536,y,1.852)],
               [.02,.021,.028],PLANED[2],8,axis=(0,1,0))
        skein(m,-.43,y,1.843,.43+.088*s,WOOL[1+s])
    axle(m,-.238,0,1.923,[(-.944,.042),(-.917,.051),(-.664,.053),(-.643,.078),
             (.643,.078),(.668,.054),(.921,.051),(.931,.041)],OAK[1],24)
    axle(m,-.447,0,.826,[(-.886,.032),(-.842,.041),(.846,.042),(.872,.029)],OAK[3])
    # The woven width wraps around the upper beam. Alternating twill borders
    # are part of the cloth itself so a row never peels away from a fold.
    for r in (.087,.094):
        axle(m,-.238,0,1.923,[(-.574,r-.002),(-.569,r),(.563,r),(.572,r-.003)],WOOL[1],28)
    strips=[]
    for i in range(33):
        y=(i-16)*.035
        line=[]
        for j in range(29):
            t=j/28
            x=-.326-.137*t+.009*sin(37*y+t)*sin(pi*t)
            z=1.938-.885*t-.017*cos(y*5)*t+.006*sin(y*25)*t
            line.append((x,y,z))
        strips.append(line+[(x+.012,u,h) for x,u,h in line[::-1]])
    start=len(m.faces)
    m.loft(strips,WOOL[1])
    for mat in WOOL:
        if mat not in m.materials:
            m.materials.append(mat)
    for i in range(32):
        for j in range(58):
            k=min(j,56-j)
            diamond=abs(i%8-3.5)+abs(k-12)
            if i in (1,30) or k in (3,5,21,24):
                dye=2
            elif k in (4,20,25) or 3.<diamond<4.:
                dye=3
            elif 6<k<19 or k==23:
                dye=0
            else:
                continue
            m.paint[start+i*58+j]=m.materials.index(WOOL[dye])
    # Opposing sheds are opened around a round stick. Threads gather to
    # fourteen clay weights so the unfinished lower edge still has tension.
    for i in range(14):
        y=(i-6.5)*.08
        x=-.45-.072*(-1)**i
        h=rng.uniform(.254,.37)
        for j in range(6):
            v=y+(j-2.5)*.0132
            m.tube([(-.455,v,1.069),(-.447-.047*(-1)**j,v,.828),
                    (x,y+.5*(v-y),.61),(x,y+.12*(v-y),h+.064)],
                   .0029,WOOL[3] if j%3 else CORD,5)
        m.turn(x,y,h-.074,[(0,.03),(.013,.043),(.062,.045),(.125,.027),
                          (.144,.014)],"40_143_97_68",10)
        for j in range(3):
            m.turn(x,y,h+.049+j*.008,[(0,.023),(.006,.024),(.009,.017)],CORD,9)


def rack(m,h):
    m.tablet(-.056,0,h-.06,.102,2.09,.12,OAK[2],.009)
    for y in (-.94,-.522,-.06,.424,.949):
        m.tube([(-.068,y,h),(-.232,y,h+.021),(-.249,y,h+.068)],
               [.022,.019,.025],PLANED[2],8,axis=(0,1,0))
        m.tube([(-.097,y+.054,h),(-.118,y+.054,h)],.013,IRON,7,axis=(0,0,1))


def hoop(m,x,y,z,r):
    # Rolled iron hoops hung on the wall rail.
    m.loft([[(x+d,(r+e)*cos(a)+y,(r+e)*sin(a)+z)
             for d,e in ((-.021,-.004),(-.021,.005),(.021,.005),(.021,-.004))]
            for a in circle(40)],IRON,True)


def coopery(m):
    rng=Random(633)
    rack(m,1.62)
    for y,r in ((-.522,.311),(.424,.249),(.949,.136)):
        hoop(m,-.153,y,1.607-r,r)
    hoop(m,-.202,-.522,1.611-.27,.27)
    # An open, half raised barrel. The broadest staves face the wall, the
    # nearest are missing. Spare staves lean against the bench beside it.
    with place(m,-.414,-.355):
        for i,a in enumerate(circle(18)):
            if 8<=i<=10:
                continue
            rings=[]
            for h in (.003,.018,.147,.274,.406,.524,.653,.789,.822,.84):
                r=.308-.054*((h-.421)/.421)**2+.083*h**3
                inset=.006 if h in (.003,.84) else 0.
                rings.append([((r-d-inset)*cos(a+t),(r-d-inset)*sin(a+t),h)
                             for d,t in ((.031,-.169),(.007,-.169),(0.,-.153),
                                         (0.,.153),(.007,.169),(.031,.169))])
            m.loft(rings,rng.choice(PLANED))
        for z,r in ((.08,.275),(.196,.297)):
            band(m,[(z-.026,r-.011),(z-.026,r+.006),(z+.026,r+.012),(z+.026,r-.005)],IRON,40)
    for i in range(4):
        start=len(m.p)
        height=1.05-.044*i
        x0=-.326+i*.033
        m.tablet(x0,-.99+.097*i,0.,.048,.093,height,rng.choice(PLANED),.007)
        for j in range(start,len(m.p)):
            x,y,z=m.p[j]
            t=z/height
            m.p[j]=(x-(x0+.022)*t-.094*sin(t*pi),y+.11*t,z)
    # A shaved stave and curled oak ribbons on a three-board workbench.
    for y in (.171,.916):
        for x in (-.16,-.654):
            m.tablet(x,y,0.,.073,.08,.723,OAK[2],.008)
        m.tablet(-.405,y,.594,.681,.121,.106,OAK[0],.009)
    for i in range(3):
        with place(m,-.167-.236*i,.551):
            board(m,rng,0,.691,.229,1.02,OAK[i],.62)
    m.tablet(-.54,.537,.745,.106,.873,.049,PLANED[1],.007)
    with place(m,-.32,.751,.744,-.67):
        m.tube([(0,-.246,.026),(0,-.172,.038),(0,.078,.057)],
               [.024,.017,.019],OAK[0],9,axis=(1,0,0))
        m.tube([(-.115,.074,.059),(-.104,.074,.059),(.091,.074,.059),(.101,.074,.059)],
               [.047,.062,.061,.051],PLANED[2],10,axis=(0,0,1))
    for i in range(16):
        with place(m,rng.uniform(-.428,-.137),rng.uniform(.133,.513),.745,rng.uniform(0,tau)):
            m.loft([[((r+d)*cos(a),y,.013+(r+d)*sin(a)) for y,d in
                    ((-.009,0),(.009,0),(.009,.002),(-.009,.002))]
                    for j in range(20) for a,r in [(j*.437,.022-j*.00076)]],PLANED[1])


def fishery(m):
    rng=Random(5145)
    rack(m,1.775)
    # Suspend a diamond net between two end pegs. The upper line bows and
    # the slack lower edge folds forward under the stone sinkers.
    def net(i,j):
        u,t=i/24,j/18
        y=-.94+1.364*u
        x=-.179-t*(.18+.048*cos(y*22)+.043*sin(9*y+2*t))
        z=1.791-.989*t-.304*sin(u*pi)+.048*t*sin(y*11)
        return x,y,z
    for s in (-1,1):
        for k in range(-18,25,2):
            path=[net(i if s>0 else 24-i,j) for j in range(19)
                  for i in [k+j] if 0<=i<=24]
            if len(path)>1:
                m.tube(path,.0034,CORD,5)
    for j in (0,18):
        m.tube([net(i,j) for i in range(25)],.009,CORD,7)
    for i in range(1,24,3):
        x,y,z=net(i,0)
        m.tube([net(i-1,0),net(i,0),net(i+1,0)],[.019,.033,.018],rng.choice(WILLOW),9)
        x,y,z=net(i,18)
        m.tube([(x,y,z+.006),(x,y,z-.074)],.005,CORD,6)
        m.turn(x,y,z-.112,[(0,.018),(.024,.034),(.053,.032),(.078,.022)],
               "27_93_93_87",8)
    # Coil laid over the last peg, whipped together a little below the crown.
    for i in range(6):
        m.tube([(-.18+.032*cos(i+3*a),.934+.105*cos(a)+.018*sin(3*a+i),
                 1.348+.451*sin(a)+.014*sin(i+a)) for a in circle(38)],.014,CORD,7,True)
    for i in range(4):
        m.tube([(-.18+.053*cos(a),.934+.109*sin(a),1.674+.014*i)
                for a in circle(18)],.008,WOOL[1],6,True,(0,0,1))
    with place(m,-.44,.691,angle=.72,scale=1.19):
        bucket(m)
    with place(m,-.539,-.605,angle=.23,scale=1.01):
        basket(m,4149)


def build():
    models={}
    for name, make in (("ValeTrestle",trestle),("ValeBench",bench),("ValeStool",stool),
                       ("ValeMeal",meal),("ValeMending",mending),("ValeDraughts",draughts),
                       ("ValeLoom",loom),
                       ("ValeCoopery",coopery),("ValeFishery",fishery)):
        m=Carving()
        make(m)
        models[name]=[m.finish(name)]
    return models
