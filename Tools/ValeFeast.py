"""Blackthorn's lower hall. The open entry cross aisle leads to the two stair passages."""
from math import cos, sin, pi, sqrt, tau
from random import Random
from Keep import Carving, circle, pointed
from KeepCloth import settle, sampler
from ValeCathedral import place
from ValeTurnpike import bond, BED, RIB
from ValeRites import candle, OAK, IRON, ROOT, EDGE, BRONZE, GOLD, GILT, WINE

SOOT="54_50_46_43"
GREY="54_125_121_113"
ASH="54_190_178_151"
WARM="57_223_158_73"
SLATE="58_74_72_73"
PORPHYRY="58_116_64_57"


def flags(m):
    rng=Random(2322)
    # Three rings just pick up the highlights along the chisel cuts.
    m.tablet(3,3,-.29,6,6,.227,SOOT)
    for j in range(8):
        a=0.
        while a<6.:
            b=a+rng.choice((.75,1.5,1.125,1.5,1.5))
            if b>5.49: b=6.
            nick=rng.uniform(.018,.113)
            tone=rng.choice((126,135,149,143,132,128,140))
            z=rng.uniform(-.004,.003)
            rings=[]
            wear=rng.uniform(.008,.024)
            for d,h in ((.004,-.142),(.005,z-wear),(wear,z)):
                lo,hi=a+d,b-d
                l,r=j*.75+d,j*.75+.75-d
                rings.append([(lo,l+.022,h),(lo+.025,l,h),(hi-.024,l,h),(hi,l+.032,h),
                              (hi,r-nick,h),(hi-nick,r,h),(lo+.023,r,h),(lo,r-.02,h)])
            m.loft(rings,f"55_{tone}_{tone-3}_{tone-10}")
            a=b


def channel(m):
    # A dark polished strip marking the high road through the court.
    for s in (-1,1):
        for y,w,c in ((2.15,.68,SLATE),(1.87,.045,GOLD),(2.43,.044,BRONZE)):
            m.tablet(3,s*y,.003 if w>.5 else .011,5.999,w,.012,c,.002)
        for i in range(10):
            x=.3+i*.6
            with place(m,x,s*2.15,0,pi/4):
                m.tablet(0,0,.014,.301,.301,.012,ASH,.004)
                m.tablet(0,0,.025,.22,.22,.007,PORPHYRY,.003)
                m.tablet(0,0,.031,.09,.09,.006,GILT,.002)


def columns(m):
    m.tablet(0,0,-.079,1.62,1.62,.313,GREY,.054)
    m.turn(0,0,.194,[(0,.814),(.138,.814),(.315,.697),(.36,.695),(.43,.733),
                   (.507,.735),(.653,.51),(3.43,.51),(3.53,.61),(3.68,.66),
                   (3.706,.58),(4.025,.746),(4.18,.802)],GREY,12)
    for t in circle(8):
        x,y=.496*cos(t),.496*sin(t)
        m.turn(x,y,.695,[(0,.165),(.071,.179),(.112,.14),(.15,.104),(2.946,.104),
                         (2.987,.157),(3.103,.176),(3.37,.24),(3.461,.19)],RIB,9)
        m.turn(x,y,3.706,[(0,.172),(.046,.181),(.077,.173)],BRONZE,9)
        with place(m,x,y,3.84,t):
            for s in [-1,1]:
                m.tube([(.13,0,0),(.187,.054*s,.194),(.264,.086*s,.237),(.275,.055*s,.181)],
                       [.028,.06,.055,.025],ASH,6,axis=(0,1,0))
    for z,r,h,c in ((4.079,1.53,.155,BED),(4.207,1.68,.119,RIB),(4.317,1.52,.19,GREY)):
        m.tablet(0,0,z,r,r,h,c,.031)
    for z,r in ((.337,.813),(.582,.746),(.723,.719),(3.764,.675),(4.086,.733)):
        m.turn(0,0,z,[(0,r-.043),(.018,r),(.047,r),(.062,r-.032)],SLATE,16)
    for a in circle(8):
        x,y=.495*cos(a),.495*sin(a)
        for z in (.874,3.663):
            m.turn(x,y,z,[(0,.138),(.021,.157),(.067,.143)],RIB,10)


def arch(m,x,y,r,rise):
    # Compress a pointed profile across the wider central span so that
    # neither half turns past the crown under the coffered ceiling.
    def section(t):
        h=max(rise,1.25*r)
        a,b=pointed(r,h,t)
        return a,b*rise/h
    for s in (-1,1):
        path=[]
        for i in range(19):
            a,b=section(i/18)
            path.append((x,y+s*a,4.39+b))
        for u,w,c in ((0,.185,GREY),(-.174,.081,RIB),(.174,.081,RIB)):
            m.tube([(a+u,b,c0) for a,b,c0 in path],w,c,8)
        for i in range(12):
            rings=[]
            for j in (i+.008,i+.992):
                a,b=section(j/12)
                rings.append([(x+v,y+s*a,h) for v,h in
                              ((-.246,4.43+b),(.246,4.43+b),(.246,8.342),(-.246,8.342))])
            m.loft(rings,(GREY,"54_134_128_119","54_122_121_114",GREY)[i%4])
        # Scale of the cut stones follows their arch. A narrow fillet
        # on either side catches the reflected firelight below.
        for d in (-.249,.249):
            m.tube([(x+d,b,c0+.18) for _,b,c0 in path],.031,SLATE,5)
            m.tube([(x+d,b,c0+.264) for _,b,c0 in path],.046,RIB,6)
    for z,d,w,c in ((8.018,.72,.118,BED),(8.115,.87,.138,RIB),(8.23,.71,.18,ROOT)):
        m.tablet(x,y,z,d,2*r,w,c)


def bay(m):
    rng=Random(134)
    # Carved dark coffers between six-metre masonry arches.
    for y in (-9,0,9):
        span=6 if y else 12
        arch(m,0,y,span*.5,3.42)
        m.tablet(3,y,8.285,6,span,.313,ROOT)
        for k in range(4):
            for j in range(span//2):
                a,b=.75+1.5*k,y-span*.5+1+2*j
                m.tablet(a,b,8.226,1.26,1.74,.119,rng.choice((EDGE,OAK)))
                m.tablet(a,b,8.183,1.12,1.6,.064,ROOT)
                # Turned rosettes lie against the exposed underside of each coffer.
                m.turn(a,b,7.956,[(0,.034),(.042,.108),(.073,.081),(.091,.138),
                                  (.146,.236),(.177,.323),(.259,.329)],ROOT,12,.198)
                m.turn(a,b,8.031,[(0,.097),(.031,.166),(.058,.149)],BRONZE,8)
            m.tablet(1.5*k,y,8.055,.182,span,.296,OAK)
        for j in range(span//2):
            m.tablet(3,y-span*.5+2*j,8.023,6,.176,.344,EDGE)
    for s in (-1,1):
        with place(m,3,s*6,0,pi/2):
            arch(m,0,0,3.,3.42)


def side(m,passage=False):
    # Inner face sits on +Y. A pair of leaded lancets high above the panelling.
    rng=Random(586)
    if passage:
        for s in (-1,1):m.tablet(s*2.4,.201,-.1,1.2,.178,8.6,BED)
        m.tablet(0,.201,4.58,3.61,.178,4.,BED)
    else:m.tablet(0,.201,-.1,6,.181,8.6,BED)
    for j in range(18):
        z=j*.475-.09
        if not passage or j>=10:
            bond(m,rng,-3,3,.082,z,.475)
        else:
            for x in (-3.,1.8):bond(m,rng,x,x+1.2,.082,z,.475)
    for s in (-1,1):
        m.tablet(s*2.83,-.153,0,.42,.51,8.35,GREY)
        m.turn(s*2.7,-.384,0,[(0,.26),(.24,.29),(.4,.195),(3.89,.195),
                                (4.168,.316),(4.403,.349)],RIB,12)
    if passage:
        with place(m,0,-.212,0,-pi/2):
            for x,r,w in ((.07,1.805,.126),(.18,1.997,.096),(.055,2.17,.155)):
                m.bow(x,0,2.46,r,2.24+r-1.805,w,RIB if x==.18 else GREY,16)
                for s in (-1,1):
                    m.turn(x,r*s,0,[(0,w*1.36),(.31,w*1.36),(.44,w),(2.29,w),(2.46,w*1.38)],RIB,10)
            for s in (-1,1):
                for i in range(13):
                    slab=[]
                    for j in (i,i+1):
                        w,h=pointed(1.805,2.24,j/13)
                        slab.append([(d,s*w,z) for d,z in ((-.28,2.46+h),(.069,2.46+h),(.069,4.76),(-.28,4.76))])
                    m.loft(slab,GREY)
        return
    for z,h,d,c in ((.02,.289,.37,ROOT),(.248,1.38,.24,OAK),(1.563,.117,.313,EDGE),(1.662,.086,.39,ROOT)):
        m.tablet(0,-.183,z,6.,d,h,c)
    for i in range(8):
        t=i*.75-2.625
        m.tablet(t,-.305,.358,.589,.064,1.109,ROOT)
        m.tablet(t,-.334,.397,.467,.026,.821,OAK,.011)
        m.tablet(t-.324,-.31,.301,.076,.103,1.247,EDGE,.012)
        with place(m,t,-.358,0,-pi/2):
            m.bow(0,0,.958,.25,.47,.026,EDGE)
            m.rosette(.012,0,.837,.168,4,BRONZE,.065)
            for s in (-1,1):
                m.turn(.009,.249*s,.367,[(0,.045),(.091,.029),(.558,.027),(.599,.034)],EDGE,7)
    for z,d,w,mat in ((.268,-.358,.069,EDGE),(1.558,-.334,.031,BRONZE),
                      (1.702,-.354,.04,EDGE),(2.195,-.173,.114,GREY)):
        m.tablet(0,d,z,5.566,.083,w,mat,.012)
    for i in (-1,0,1):
        with place(m,i*1.236,-.109,2.493,-pi/2):
            m.tablet(.059,0,-.144,.42,1.32,.172,RIB)
            m.tablet(.029,0,-.211,.341,1.315,.079,GREY)
            for s in (-1,1):
                m.turn(.169,s*.573,0,[(0,.131),(.089,.143),(.18,.089),(2.65,.09),(2.71,.143)],RIB)
            m.bow(.169,0,2.692,.576,1.355,.108,RIB)
            m.bow(.215,0,2.692,.462,1.203,.047,IRON)
            m.bow(.232,0,2.692,.506,1.29,.028,SLATE,16)
            m.rosette(.211,0,3.139,.226,4,IRON,.118,20)
            m.rosette(.208,0,3.139,.267,0,BRONZE,.061,20)
            def head(y):return 2.69+1.24*sqrt(max(0,1-abs(y)/.492))
            for k in range(-2,2):
                lo,hi=.236*k,.236*(k+1)
                m.loft([[(d,y,z) for y,z in ((lo,.026),(hi,.026),(hi,head(hi)),(lo,head(lo)))]
                        for d in (.027,.076)],rng.choice(("57_117_148_170","57_110_136_155","57_153_152_132")))
                m.turn(.094,lo,0,[(0,.019),(head(lo),.019)],IRON,5)
                for j in range(12):
                    h=.08+.293*j
                    if h+.295<min(head(lo),head(hi)):
                        m.tube([(.094,lo,h),(.094,hi,h+.29)],.009,IRON,4)
                        m.tube([(.094,hi,h),(.094,lo,h+.29)],.009,IRON,4)
            for z in (.288,1.16,2.036,2.624):
                m.tablet(.124,0,z,.043,1.01,.047,BRONZE)

def ends(m, hearth=True):
    rng=Random(681)
    # The gatehouse ends here. The masonry closes over an open arch, with
    # the same section on the hall face and the passage side of the jamb.
    for end in (0,48):
        with place(m,end,0,0,pi/2 if end==0 else -pi/2):
            if end:
                m.tablet(0,.154,-.16,24,.25,8.73,BED)
                for j in range(18):bond(m,rng,-12,12,.01,j*.478-.1,.478)
            else:
                for s in (-1,1):
                    m.tablet(s*7.175,.154,-.16,9.65,.25,8.73,BED)
                    for j in range(18):
                        a,b=(2.35,12.) if s>0 else (-12.,-2.35)
                        bond(m,rng,a,b,.01,j*.478-.1,.478)
                    # Bed the cut stones against the last transverse rib.
                    for i in range(20):
                        slab=[]
                        for k in (i,i+1):
                            y,h=pointed(2.35,2.98,k/20)
                            slab.append([(s*y,d,z) for d,z in
                                         ((-.126,4.51+h),(.324,4.51+h),(.324,8.51),(-.126,8.51))])
                        m.loft(slab,GREY)
            for s in (-1,1):
                for i in range(5):
                    x=s*(5.+i*1.46)
                    m.tablet(x,-.208,.06,1.447,.221,3.017,OAK)
                    m.tablet(x,-.332,.2,1.229,.051,2.566,ROOT)
                    with place(m,x,-.356,0,-pi/2):
                        m.bow(.02,0,1.83,.557,.914,.042,EDGE)
                        for u in (-.272,0,.272):
                            m.turn(0,u,.24,[(0,.042),(.097,.048),(1.683,.038),(1.72,.065)],EDGE,7)
                        m.rosette(.03,0,2.016,.266,5,BRONZE,.09)
                m.tablet(s*7.91,-.215,3.,7.376,.54,.192,EDGE)
    for i in range(3):
        r=2.35+.226*i
        m.bow(.221,0,4.51,r,2.98+.19*i,.132,RIB if i%2 else GREY,20,10)
        for s in (-1,1):
            m.turn(.221,r*s,0,[(0,.189),(.24,.186),(.44,.137),(4.18,.127),
                               (4.26,.153),(4.37,.184),(4.51,.167)],RIB)
            m.turn(.221,r*s,4.23,[(0,.153),(.033,.17),(.086,.161)],BRONZE)
    m.rosette(.371,0,7.689,.212,8,BRONZE,.133)
    if hearth:
        inglenook(m,rng)


CINDER = ("61_112_33_9","61_89_18_9","61_148_47_11","61_173_49_10")
COAL = ("54_34_29_26","54_46_39_37","54_23_21_20","54_68_62_59")
CHAR = ("33_38_28_21","33_51_37_27","33_45_32_25")
HEWN = ("54_137_128_116","54_150_147_134","54_127_120_107","54_113_106_97")


def brands(m,rng):
    """The fire bed sits below the three existing flame sheets. Only fissures glow."""
    for i in range(142):
        x=rng.uniform(44.91,47.28)
        y=rng.uniform(-2.52,2.52)
        r=rng.uniform(.039,.194)
        if x<45.37:
            r*=.626
        tint=rng.choice(CINDER) if rng.random()<.23 and x>45.25 else rng.choice(COAL)
        t=rng.uniform(.29,.71)
        with place(m,x,y,.139,rng.random()*tau):
            m.loft([[(u*r*cos(a)*rng.uniform(.76,1.23),u*r*sin(a)*rng.uniform(.47,.96),
                     r*(h+rng.uniform(-.079,.074))) for a in circle(6)]
                    for h,u in ((-.072,.73),(.19,1.),(t,.446))],tint)
    # Each half-round has a split side and a ragged skin of charcoal.
    for j,(x,y,z,a,b,r) in enumerate(((45.48,-1.15,.527,.08,2.519,.189),
             (45.68,1.41,.512,-.23,2.051,.194),(46.344,.16,.48,.098,3.952,.213),
             (45.949,-.984,.561,.229,2.866,.181),(45.73,-.687,.801,-.093,2.966,.168),
             (46.116,1.236,.691,-.158,2.548,.161),(45.734,1.783,.816,.362,1.667,.139),
             (46.772,-.913,.421,-.046,2.663,.156))):
        with place(m,x,y,z,a):
            outline=[(1.,-.032),(.731,.53),(.439,.824),(-.081,.973),(-.511,.785),
                     (-.935,.294),(-.986,-.073),(-.711,-.651),(-.394,-.828)]
            slope=rng.uniform(-.054,.041)
            def at(t,u,v):
                return r*u,b*t,r*v+slope*b*t
            rings=[]
            for t,k in ((-.5,.76),(-.464,.961),(-.321,1.012),(.182,.93),
                        (.412,.915),(.477,.958),(.5,.866)):
                rings.append([at(t+rng.uniform(-.008,.008),
                              k*u*rng.uniform(.917,1.08),k*v*rng.uniform(.917,1.08))
                              for u,v in outline])
            m.loft(rings,rng.choice(CHAR))
            for k in range(11):
                t=rng.uniform(-.47,.204)
                run=min(.48-t,rng.uniform(.12,.443))
                theta=2.356+.911*rng.random()
                seam=[]
                for v in (0.,.18,.57,.739,1.):
                    p=theta+.15*sin(17*v+t)
                    seam.append(at(t+v*run,.936*cos(p),.933*sin(p)))
                m.tube(seam,[.003,.013,.023,.012,.003],
                       rng.choice(CINDER if k%3 else COAL),5)
    # A train of fallen ash peters out towards the room.
    for _ in range(63):
        x=rng.uniform(44.114,45.061)
        y=rng.uniform(-2.827,2.827)
        with place(m,x,y,.14,rng.random()*tau):
            t=rng.uniform(.019,.106)*(.38+.67*(x-44.114))
            m.loft([[(t*r*cos(a),.597*t*r*sin(a),t*h) for a in circle(5)]
                    for h,r in ((-.19,.89),(.14,1.),(.337,.46))],rng.choice(COAL))


def andiron(m,x,y):
    with place(m,x,y,.136):
        m.turn(0,0,.21,[(0.,.089),(.102,.084),(.15,.107),(.19,.082),
               (.601,.046),(.669,.077),(.703,.078),(.766,.052),(.808,.084),
               (.948,.13),(1.047,.093),(1.137,.029)],IRON,12,.178)
        m.tablet(.844,0,.176,1.804,.111,.097,IRON,.014)
        m.tablet(1.603,0,.009,.112,.113,.196,IRON)
        for z in (.337,.905,1.247):
            m.turn(0,0,z,[(0,.078),(.031,.096),(.058,.084)],BRONZE,10)
        for s in (-1,1):
            m.tube([(0,s*a,z) for a,z in ((0.,.327),(.147,.27),(.196,.234),
                          (.249,.127),(.244,.067),(.212,.034),(.271,.022))],
                   [.068,.048,.047,.032,.028,.042,.026],IRON,7)
            m.tube([(0,s*a,z) for a,z in ((0.,.618),(.078,.709),(.196,.755),
                          (.223,.83),(.203,.88),(.148,.894),(.119,.864),(.145,.839))],
                   [.024,.024,.021,.019,.017,.014,.012,.007],IRON,6)
        m.tube([(-.046,0,.552),(-.118,0,.559),(-.157,0,.508),(-.158,0,.467)],
               .021,IRON,7,axis=(0,1,0))
        m.rosette(-.142,0,.438,.111,0,BRONZE,.16,16)


def smokehood(m,rng):
    """Rough-cut tapering masonry beneath the armorial escutcheon."""
    def course(z):
        t=min(1.,(z-3.913)/2.587)
        return 44.931+1.229*t,3.838-1.603*t
    m.loft([[(x,y,z) for x,y in ((47.897,-r),(47.897,r),(a,r),(a,-r))]
            for z,r,a in ((3.913,3.826,44.916),(6.5,2.235,46.156),(8.51,2.25,46.156))],BED)
    for j in range(12):
        low=3.913+.38*j
        h=.378
        left=-1.
        n=round(course(low)[1]*2.023)
        while left<1.:
            right=left+rng.uniform(1.37,2.61)/n
            if right>1.-.922/n:
                right=1.
            nose=rng.uniform(.058,.083)
            def ring(z,d,c):
                x,r=course(z)
                return [(x+t,r*v+w,z) for t,v,w in ((.081,left,c),(-d,left,c),(-d,right,-c),(.081,right,-c))]
            m.loft([ring(low+.003,nose-.024,.02),ring(low+.027,nose,.005),
                    ring(low+h-.018,nose,.005),ring(low+h-.003,nose-.02,.022)],rng.choice(HEWN))
            left=right
    for s in (-1,1):
        path=[]
        for z in (3.944,5.973,6.472,8.459):
            x,r=course(z)
            path.append((x-.075,(r-.093)*s,z))
        m.tube(path,.123,RIB,9,axis=(0,1,0))
    for z in (6.43,6.65,7.652):
        m.tablet(46.297,0,z,.733,4.94,.178,RIB,.036)
        m.tablet(46.181,0,z+.113,.564,5.011,.059,SLATE)
    # Corbel behind the suspended badge. Its lower point clears the chimney.
    for side in (-1,1):
        m.tablet(45.525,side*.369,6.062,1.294,.112,.113,IRON)
        m.tube([(44.892,side*.369,6.064),(45.383,side*.369,5.769),
                (45.744,side*.369,5.411)],.067,IRON,8,axis=(0,1,0))
        m.turn(44.953,side*.369,5.914,[(0,.077),(.042,.09),(.153,.075),
               (.261,.079),(.293,.096),(.342,.04)],BRONZE,8)

def inglenook(m,rng):
    # Dark joints between the flagstones catch the falling ash. Behind
    # the fire, fireclay courses successively blacken towards the gather.
    m.tablet(46.02,0,-.05,3.99,8.345,.154,SOOT,.056)
    for i in range(7):
        m.tablet(46.008,1.19*(i-3),.024,3.955,1.177,.116,rng.choice(HEWN),.022)
    m.tablet(47.642,0,.1,.176,7.48,3.28,SOOT)
    for j in range(14):
        left=-3.036
        while left<3.036:
            right=left+rng.uniform(.396,.662)
            if right>2.848:
                right=3.036
            mat=rng.choice(COAL) if j>8 else rng.choice(("54_75_51_42","54_61_47_39","54_57_47_42"))
            m.tablet(47.593+rng.uniform(-.008,.008),(left+right)*.5,.144+.223*j,
                     .234,right-left-.011,.214,mat,.014)
            left=right
    # Last iron crane and hooks hang over the unlit end of the grate.
    m.turn(46.908,2.667,.135,[(0,.122),(.153,.107),(.218,.05),(2.697,.046),(2.79,.087)],IRON,10)
    m.tube([(46.908,2.667,2.436),(46.686,2.207,2.411),(46.167,1.391,2.388)],
           .042,IRON,8,axis=(0,0,1))
    m.tube([(46.908,2.667,1.694),(46.571,2.078,2.392)],.037,IRON)
    for i in range(7):
        m.tube([(46.21+(.046*cos(t) if i%2 else 0.),1.454+(0. if i%2 else .046*cos(t)),
                 2.311-.143*i+.103*sin(t)) for t in circle(12)],
               .012,IRON,5,True,axis=(0,1,0) if i%2 else (1,0,0))
    m.tube([(46.21,1.45,1.379),(46.21,1.509,1.32),(46.21,1.455,1.182),
            (46.21,1.371,1.157),(46.21,1.313,1.221)],.02,IRON,6)
    for s in (-1,1):
        m.tablet(46.26,s*3.38,0,2.8,.923,3.49,BED)
        # Carved jambs with smoke-stained shoulder moulding on the inner face.
        for j in range(10):
            for i in range(4):
                x=45.255+.659*i
                m.tablet(x,s*2.957,j*.311+.139,.648,.235,.298,rng.choice(COAL if j>6 else HEWN),.016)
        y=s*3.294
        m.turn(44.865,y,.128,[(0,.533),(.117,.547),(.181,.498),(.212,.5),(.357,.466),
                (.423,.502),(.514,.393),(.719,.282),(2.542,.277),(2.603,.308),
                (2.684,.268),(2.759,.375),(2.908,.441),(3.146,.529)],GREY,24,.143)
        for h,r in ((.532,.497),(.678,.384),(2.733,.304),(2.859,.369),(3.113,.51)):
            m.turn(44.865,y,h,[(0.,r),(.026,r*1.057),(.056,r)],RIB,16)
        for a in circle(10):
            with place(m,44.865,y,0,a):
                m.tube([(.24,0,.689),(.308,0,.786),(.317,0,.854),(.289,0,2.663),
                        (.324,0,2.743)], [.082,.101,.082,.076,.094],
                       RIB if cos(a)<.41 else GREY,8,axis=(0,1,0))
                m.tube([(.339,0,2.834),(.446,0,3.004),(.528,0,3.052),(.569,0,3.004),
                        (.551,0,2.963)],[.068,.074,.038,.041,.021],ASH,6,axis=(0,1,0))
        for h,w in ((.118,1.086),(3.213,1.134)):
            m.tablet(44.865,y,h,w,w,.116,RIB,.028)
        for y in (.872,2.151):
            andiron(m,45.149,s*y)
        with place(m,44.706,2.96*s,3.919,pi):
            for k in range(5):
                candle(m,rng.uniform(-.085,.091),.216*(k-2),0,.061,rng.uniform(.147,.522),rng,True,True)
    m.tablet(46.164,0,3.25,2.99,7.91,.297,RIB,.036)
    m.tablet(46.164,0,3.54,3.11,8.17,.279,BED,.041)
    m.tablet(46.164,0,3.8,3.36,8.32,.119,ASH,.027)
    for j in range(-10,11):
        y=j*.376
        m.tablet(44.614,y,3.554,.207,.355,.241,rng.choice(HEWN),.021)
        with place(m,44.491,y,3.67,pi):
            m.rosette(0.,0.,0.,.118,4,RIB,.178,16)
            m.rosette(.006,0.,0.,.055,0,BRONZE,.205,12)
    for z,x,h,mat in ((3.538,44.586,.073,GREY),(3.498,44.647,.039,SLATE),
                       (3.748,44.561,.072,ASH)):
        m.tablet(x,0,z,.221,8.173,h,mat,.016)
    smokehood(m,rng)
    brands(m,rng)


def chandelier(m):
    """Pierced latten crown, wrought suspension and turned wooden core."""
    rng=Random(64)

    def hoop(profile,mat,n=64):
        m.loft([[(r*cos(t),r*sin(t),z) for r,z in profile] for t in circle(n)],mat,True)

    # A sheltered metal bed behind the rolled lips. The middle is open,
    # with alternating pierced diamonds and pendants set on the face.
    for height in (.382,.718):
        hoop([(1.458,height-.042),(1.459,height+.039),(1.485,height+.077),
              (1.56,height+.077),(1.581,height+.054),(1.581,height-.044),
              (1.561,height-.06),(1.48,height-.06)],BRONZE)
        for z,r in ((height-.037,1.579),(height+.043,1.579)):
            m.tube([(r*cos(t),r*sin(t),z) for t in circle(64)],.019,GOLD,5,True,axis=(0,0,1))
    # Carved central boss with gilded ribs. The top plate meets the joist.
    m.turn(0,0,0,[(0,.038),(.09,.071),(.127,.123),(.159,.092),
                   (.197,.146),(.277,.195),(.367,.199),(.415,.156),
                   (.481,.171),(.544,.279),(.657,.286),(.782,.157),(.86,.102),
                   (1.674,.071),(1.77,.121),(1.868,.071),(2.168,.156),
                   (2.282,.131),(2.47,.061),(3.346,.062),(3.451,.176),(3.59,.289)],
           ROOT,24,.153)
    for z,r in ((.117,.137),(.476,.183),(.632,.304),(.773,.175),(.89,.113),
                (1.671,.084),(2.157,.161),(2.328,.115),(3.357,.12),(3.516,.259)):
        m.turn(0,0,z,[(0,r*.955),(.022,r*1.083),(.045,r*1.034),(.059,r*.939)],GOLD,16)
    for j,t in enumerate(circle(16)):
        with place(m,0,0,angle=t):
            # Turned drip trays with a dish of pooled wax. Leave a few unlit.
            m.turn(1.53,0,.288,[(0,.027),(.059,.074),(.16,.046),(.197,.069),
                                (.335,.052),(.463,.089),(.535,.056),(.567,.08),
                                (.612,.14),(.647,.15),(.659,.142),(.638,.107),(.623,.061)],
                   BRAZEN,13)
            m.turn(1.53,0,.914,[(0,.151),(.014,.156),(.034,.146)],GILT,12)
            candle(m,1.53,0,.918,.047,rng.uniform(.117,.409),rng,j not in (2,9,12),j%4==1)
            # Copper quatrefoil, one between each pair of sockets.
            with place(m,0.,0.,angle=pi/16):
                m.tube([(1.5,s,z) for s,z in ((0.,.401),(-.254,.561),(0.,.719),(.254,.561))],
                       .026,BRONZE,5,True)
                m.rosette(1.519,0.,.562,.122,4,GOLD,.14,16)
                m.turn(1.504,0.,.241,[(0,.015),(.045,.059),(.097,.042),(.124,.072)],GOLD,6)
            if j%2:
                continue
            # S-braces bearing the basin. Gilt fillets trace the curls below.
            brace=[(.112,0,.686),(.294,0,.579),(.482,0,.403),(.711,0,.302),(.87,0,.311),
                    (1.047,0,.399),(1.242,0,.568),(1.379,0,.631),(1.52,0,.628)]
            m.tube(brace,.05,BRONZE,8,axis=(0,1,0))
            m.tube([(x,y,z-.046) for x,y,z in brace],.016,GOLD,5,axis=(0,1,0))
            m.tube([(1.505,0,.392),(1.421,0,.303),(1.26,0,.284),
                    (1.197,0,.318),(1.186,0,.384),(1.241,0,.437)],.026,GOLD,5,axis=(0,1,0))
            m.tube([(.161,0,.302),(.491,0,.254),(.626,0,.195),(.719,0,.091),
                    (.741,0,.02)], [.031,.047,.046,.056,.011],BRAZEN,6,axis=(0,1,0))
            m.tube([(.135,0,.145),(.201,0,.26),(.229,0,.337),
                    (.203,0,.405),(.169,0,.498)],.015,GILT,5,axis=(0,1,0))
            if j%4==2:
                m.tube([(.105,0,2.21),(1.439,0,.76)],.023,BRONZE,7,axis=(0,1,0))
                continue
            # The long links alternate in two perpendicular planes.
            for i in range(12):
                points=[]
                for theta in circle(10):
                    u=(i+.5+.604*cos(theta))/12.
                    d=.045*sin(theta)
                    x=.111+u*1.35
                    z=2.214-1.441*u
                    points.append((x,d,z) if i%2 else (x+.73*d,0.,z+.684*d))
                m.tube(points,.014,IRON if i%2 else BRAZEN,5,True,
                       axis=(.73,0,.684) if i%2 else (0,1,0))


# Earthenware, pewter and table linen are kept distinct from the polished
# stone of the hall. The last item of each profile is the inside of the pot.
GLAZE = "62_187_163_124"
SLIP = "62_106_58_37"
CELADON = "62_89_104_85"
BLUE = "62_47_66_83"
FLAX = "56_195_177_144"
PEWTER = "34_163_161_153"
TIN = "34_203_192_169"
BRAZEN = "59_154_105_50"
CLARET = "62_64_14_20"
HONEY = "71_188_115_58"
RYE = "71_143_80_37"
CRUMB = "71_219_168_97"
RIND = "65_203_130_54"
DAIRY = "65_225_192_121"
LEAF = "65_67_83_35"
SEED = "65_62_42_22"
DAMSON = ("65_61_35_44","65_76_44_53","65_92_52_55")
GOLD_THREAD = "66_178_128_57"


def throw(m, profile, n, mat, bands=None, flute=0.):
    """One skin with changes of glaze and a hollow mouth, in metres."""
    rings=[]
    for z,r in profile:
        rings.append([(r*cos(a)*(1.-flute*(k%2)), r*sin(a)*(1.-flute*(k%2)),z)
                      for k,a in enumerate(circle(n))])
    m.loft(rings,mat)
    for j,colour in (bands or {}).items():
        if colour not in m.materials:
            m.materials.append(colour)
        offset=len(m.paint)-2-(len(profile)-1-j)*n
        m.paint[offset:offset+n]=[m.materials.index(colour)]*n


def dish(m,mat,trim,r=1.,platter=False):
    # Small unglazed foot, a well, a rolled lip and two bands of slip.
    with place(m,0,0,scale=r):
        throw(m,[(0,.073),(.006,.077),(.01,.077),(.021,.119),(.039,.147),
                 (.043,.155),(.049,.157),(.051,.153),(.044,.144),(.043,.14),
                 (.039,.136),(.025,.109),(.019,.084)],26 if platter else 23,mat,
              {0:SLIP if mat==GLAZE else trim,5:trim,6:trim,8:trim,11:trim})


def goblet(m,rng,mat,floriate=False):
    # A thick, knop-stemmed cup with a folded rim. Some still hold wine.
    throw(m,[(0,.047),(.004,.053),(.009,.054),(.013,.039),(.019,.025),
             (.032,.012),(.067,.011),(.075,.019),(.083,.017),(.088,.012),
             (.101,.033),(.122,.05),(.149,.057),(.191,.065),(.204,.069),
             (.207,.066),(.2,.061),(.145,.052),(.12,.043),(.104,.024)],
          24 if floriate else 14,mat,{1:GILT,6:GILT,9:BRONZE,12:BRONZE,14:GILT})
    if floriate:
        # Repoussé petals spring out of the knop and turn back into the bowl.
        # A narrow raised spine catches the window reflection down each lobe.
        for t in circle(8):
            with place(m,0,0,angle=t):
                m.loft([[(r+d,y*w,z) for d,y in
                         ((-.006,0),(-.002,-1),(.002,-.55),(.004,0),(.002,.55),(-.002,1))]
                        for r,w,z in ((.011,.003,.087),(.034,.011,.103),(.05,.014,.122),
                                      (.054,.009,.137),(.056,.001,.147))],BRAZEN if mat==PEWTER else GOLD)
    if rng.random()<.81:
        z=rng.uniform(.135,.181)
        r=.051+(z-.145)*.192
        m.turn(0,0,z,[(0.,r+.001),(.004,r+.002),(.0025,r-.004)],CLARET,16)


def ewer(m,mat,decoration,relief=False):
    """Salt-glazed stoneware with a pinched pour lip and a pulled strap handle."""
    spout=len(m.p)
    throw(m,[(0,.081),(.011,.089),(.02,.082),(.054,.105),(.112,.124),
             (.167,.127),(.213,.116),(.25,.095),(.277,.071),(.29,.054),
             (.302,.05),(.336,.048),(.362,.056),(.367,.063),(.377,.064),
             (.38,.056),(.37,.05),(.337,.041),(.305,.042),(.276,.064)],
          24,mat,{0:SLIP,1:SLIP,6:decoration,8:decoration,10:decoration,13:decoration})
    for i in range(spout,len(m.p)):
        x,y,z=m.p[i]
        stretch=max(0.,1.-abs(y)*41.)*max(0.,z-.341) if x<0 else 0.
        m.p[i]=(x-.97*stretch,y,z+.32*stretch)
    for v,r in ((.247,.095),(.279,.071),(.31,.049)):
        m.tube([(r*cos(a),r*sin(a),v) for a in circle(20)],.0038,decoration,5,True,(0,0,1))
    if relief:
        # Trailed slip on the belly. Follow the facets of the thrown pot,
        # bedding the lower half of each ridge in the clay while still wet.
        for z,r,d in ((.09,.117,.003),(.18,.124,.0024)):
            m.tube([(r*cos(a),r*sin(a),z+.0017*sin(3*a)) for a in circle(24)],
                   d,decoration,6,True,axis=(0,0,1))
        trail=[]
        for j,a in enumerate(circle(96)):
            z=.135+.036*sin(8*a+.13*sin(a))
            r=.124+.055*(z-.112)-.27*max(0.,z-.167)+.28*min(0.,z-.112)
            r*=cos(pi/24)/cos(pi*((j%4)-2)/48)
            trail.append((r*cos(a),r*sin(a),z))
        m.tube(trail,.0038,decoration,6,True,axis=(0,0,1))
        # The pulled handle has a broad flattened strap, a thumb groove and
        # two swollen pads where it was pressed into the body of the jug.
        rings=[]
        for i in range(21):
            u=i/20.
            t=1.-u
            x=.042*t**3+3*.218*t*t*u+3*.213*t*u*u+.114*u**3
            z=.337*t**3+3*.406*t*t*u+3*.174*t*u*u+.132*u**3
            dx=.176*t*t-.01*t*u-.099*u*u
            dz=.069*t*t-.464*t*u-.042*u*u
            b=(.013+.011*(2*u-1)**8)/sqrt(dx*dx+dz*dz)
            width=.017+.009*(2*u-1)**6
            rings.append([(x+b*dz*d,width*y,z-b*dx*d) for y,d in
                          ((-.95,-.47),(-1.,.4),(-.78,.95),(-.46,1.),(0.,.71),
                           (.46,1.),(.78,.95),(1.,.4),(.95,-.47),(.5,-.86),(-.5,-.86))])
        m.loft(rings,mat)
        # A slightly off-axis neck and a soft sag under the heavy handle.
        for i in range(spout,len(m.p)):
            x,y,z=m.p[i]
            m.p[i]=(x+.034*max(0.,z-.17),y+.011*x,z+.017*x*min(1.,z/.1))
        return
    m.tube([(.044,0,.339),(.084,0,.346),(.132,0,.339),(.174,0,.295),
            (.184,0,.255),(.177,0,.198),(.141,0,.144),(.114,0,.131)],
           [.019,.017,.016,.015,.014,.013,.015,.021],mat,9,axis=(0,1,0))
    m.tube([(.059,0,.349),(.087,0,.354),(.129,0,.348),(.171,0,.312),
            (.195,0,.266),(.19,0,.203),(.15,0,.141)],.004,decoration,5,axis=(0,1,0))


def pear(m,rng,apple):
    # The shoulder swells asymmetrically around the depressed stem socket.
    # Rubbed fruit has a darker blush on its exposed side.
    mat=rng.choice(("65_116_26_20","65_152_47_24","65_148_130_43",
                    "65_109_116_49","65_164_65_30")) if apple else rng.choice(
                       ("65_143_134_53","65_157_121_43","65_111_121_50"))
    size=rng.uniform(.961,1.06)
    profile=((.001,.018),(.006,.026),(.015,.034),(.033,.042),(.052,.045),
             (.065,.042),(.075,.033),(.079,.021),(.076,.012),(.067,.005)) if apple else (
             (.001,.012),(.008,.027),(.023,.039),(.041,.04),(.059,.032),
             (.074,.023),(.091,.018),(.103,.014),(.107,.01),(.104,.005))
    a=rng.random()*tau
    lean=.095*cos(a) if apple else .144*cos(a)
    bands=[]
    for z,r in profile:
        points=[]
        for t in circle(16):
            lobes=sin(5*t+a-z*6.)
            b=r*size*(1.+.043*lobes+.03*sin(3.*t+a))
            rise=z*size+.0011*lobes+.002*sin(t-a)*z*10.
            points.append((b*cos(t)+lean*z,b*sin(t)*(1.+.053*cos(a)),rise))
        bands.append(points)
    m.loft(bands,mat)
    z=profile[-1][0]*size
    x=lean*profile[-1][0]
    m.tube([(x,0,z-.004),(x+.003,.001,z+.009),(x+.008,.003,z+.021),
            (x+.009,.004,z+.026)],[.0037,.0024,.002,.0015],SEED,5)
    if rng.random()>.32:
        with place(m,x+.006,.003,z+.016,a+.15):
            # Twisted, pointed leaf folded along its midrib.
            m.loft([[(u,y,h+d) for y,d in ((0.,-.002),(-b,.0003),(0.,.003),(b,.001))]
                    for u,h,b in ((0.,0.,.001),(.013,.007,.009),(.031,.004,.012),
                                  (.046,-.003,.007),(.055,-.012,.001))],LEAF)


def vine_leaf(m):
    # A cut sprig crushed below the fruit. The blade bends over the rolled
    # rim of the platter, and the raised veins follow the folds on each side.
    edge=[(.0,.003,.001,.046),(.014,.039,.033,.048),(.024,.048,.046,.05),
          (.038,.032,.037,.056),(.046,.061,.048,.065),(.057,.049,.059,.068),
          (.071,.025,.038,.061),(.08,.034,.022,.053),(.094,.018,.028,.039),
          (.104,.021,.014,.026),(.117,.003,.002,.023)]
    def rib(i,t,d=0.):
        x,left,right,h=edge[i]
        y=t*(right if t>0 else left)
        return x,y,h+.078*y+.005*cos(5*t+24*x)*abs(t)+d
    m.loft([[rib(i,t) for t in (-1.,-.51,0.,.53,1.)]+
            [rib(i,t,-.0017) for t in (1.,.53,0.,-.51,-1.)] for i in range(len(edge))],LEAF)
    vein="65_122_123_54"
    m.tube([rib(i,0) for i in range(len(edge))],[.0022-.00014*j for j in range(len(edge))],
           vein,5,axis=(0,1,0))
    for s in (-1,1):
        for j in (0,3,6):
            m.tube([rib(j+k,s*t) for k,t in enumerate((0.,.47,.91))],
                   [.0014,.0011,.00056],vein,4,axis=(0,0,1))


def orchard(m,rng):
    with place(m,0,0,scale=1.31):
        dish(m,CELADON,GLAZE,platter=True)
    with place(m,0,0,.024):
        pear(m,rng,True)
    # Use the well of the platter. A gap at the near rim receives the grapes.
    for j in range(6):
        t=j*.931-.621
        r=.094+.004*sin(t*3)
        with place(m,r*cos(t),r*sin(t),.024,t+.1):
            start=len(m.p)
            pear(m,rng,j not in (1,3))
            # The pears lean outwards against the lip of the platter.
            if j in (1,3):
                tilt=.64 if j==1 else .47
                for i in range(start,len(m.p)):
                    x,y,z=m.p[i]
                    m.p[i]=(x*cos(tilt)+z*sin(tilt),y,z*cos(tilt)-x*sin(tilt)+.01)
    for a in (.767,2.774):
        with place(m,.055*cos(a),.055*sin(a),.084,a+.411):
            pear(m,rng,True)
    # Compact clusters rest against the adjacent fruit and the lip of the dish.
    for tier in range(3):
        for j in range(3-tier):
            for i in range(4-j-tier):
                x=(i-(3-j-tier)*.5)*.033+.007*sin(4*j+tier)
                y=-.086-.031*j-.009*tier+.003*cos(i*3)
                z=.042+.003*j+.029*tier+.002*sin(3*i+tier)
                with place(m,x,y,z,angle=i,scale=rng.uniform(.94,1.055)):
                    m.turn(0,0,-.018,[(0,.008),(.008,.016),(.019,.018),(.032,.013),(.036,.006)],
                           rng.choice(DAMSON),8)
    m.tube([(.049,-.051,.086),(.024,-.075,.115),(-.009,-.104,.112),(-.026,-.123,.09)],
           [.003,.0022,.002,.001],SEED,5)
    for theta in (-1.87,.86):
        with place(m,.137*cos(theta),.137*sin(theta),angle=theta-.14):
            vine_leaf(m)
            m.tube([(-.049,.013,.028),(-.018,-.002,.038),(0.,0.,.046)],.0026,SEED,5,axis=(0,0,1))


def loaf(m,rng):
    """A flour-dusted round scored before firing, on a scarred serving board."""
    m.tablet(0,0,0,.627,.357,.025,EDGE,.011)
    for side in (-1,1):
        m.tablet(side*.286,0,.007,.043,.364,.021,OAK,.009)
    with place(m,.032,.013,.026,.11):
        # Sweep cross sections through the crumb. Three diagonal scores open
        # in the upper crust and fade out before they reach the heel.
        centres=(-.483,.007,.497)
        slices=[-.998,-.98,-.943,-.885,-.782,.784,.871,.949,.976,.998]
        for c in centres:
            slices.extend(c+d for d in (-.192,-.128,-.092,-.057,-.022,.003,.031,.056,.097,.128,.176))
        rings=[]
        colour=[]
        for t in sorted(slices):
            q=sqrt(1.-t*t)
            ring=[]
            dye=[]
            for angle in circle(26):
                u,v=cos(angle),sin(angle)
                x=.21*t
                y=.139*q*u
                x+=.189*y+.005*sin(12.*t+13.*y)*q
                y+=.004*sin(19.*x-2.*v)*q
                depth=min(abs(t-c+.009*sin(43.*y+c)) for c in centres)
                cut=max(0.,1.-depth/.084)*max(0.,(v-.535)/.465)
                h=.027+.014*q+q*v*(.11 if v>0. else .065)
                h+=.0036*sin(46.*x+16.*y)+.0017*cos(111.*x-57.*y)
                h-=.023*cut
                ring.append((x,y,max(0.,h)))
                dye.append(cut)
            rings.append(ring)
            colour.append(dye)
        m.loft(rings,RYE)
        # Assign the exposed interior a lighter finish directly on the cut.
        offset=len(m.paint)-2-26*(len(rings)-1)
        for mat in (HONEY,CRUMB):
            if mat not in m.materials:
                m.materials.append(mat)
        for i in range(len(rings)-1):
            for j in range(26):
                scar=.25*sum(colour[k][v%26] for k in (i,i+1) for v in (j,j+1))
                if scar>.13:
                    m.paint[offset+26*i+j]=m.materials.index(CRUMB if scar>.54 else HONEY)
    for _ in range(11):
        x=rng.uniform(-.248,.17)
        y=rng.uniform(-.163,-.135)
        m.turn(x,y,.025,[(0,.008),(.004,.007),(.01,.002)],rng.choice((HONEY,CRUMB)),5)


def wedge(m,scale):
    # A cut of pressed cheese, its rind left on the outer arc.
    with place(m,0,0,scale=scale):
        outline=[(-.079,0.)]+[(-.079+.15*cos(t*.084),.15*sin(t*.084)) for t in range(-5,6)]
        # Colour the cut wheel directly. A second skin here used to coincide
        # with the first, making the rind break up in the light.
        start=len(m.paint)
        m.loft([[(x*r,y*r,z+u*(.002*sin(63*y)+.031*x)) for x,y in outline]
                for z,r,u in ((0,.96,0.),(.004,1.,0.),(.059,1.,1.),(.064,.946,1.))],DAIRY)
        if RIND not in m.materials:
            m.materials.append(RIND)
        for j in range(3):
            k=start+j*len(outline)+1
            m.paint[k:k+10]=[m.materials.index(RIND)]*10


def trencher(m):
    """A torn heel of bread with a scorched crust and pits in the cut face."""
    rng=Random(311)
    # Ragged broken edge faces the diner. The heel still has the raised
    # crown from the oven and the flat base that rested on the hot stone.
    edge=[(-.064,.021),(-.042,.028),(-.024,.019),(-.009,.023),(.008,.01),(.023,.019),
          (.029,.014),(.052,.026),(.061,.022),(.069,.009),(.064,-.013),(.049,-.028),
          (.021,-.035),(-.032,-.038),(-.056,-.029),(-.068,-.013)]
    begin=len(m.paint)
    m.loft([[(x*r+rng.uniform(-.002,.002),y*r+rng.uniform(-.002,.002),z+u*rng.uniform(-.004,.004))
             for x,y in edge] for r,z,u in ((.87,0.,0.),(1.,.007,.3),(1.03,.023,.7),(.96,.038,1.),(.8,.046,1.))],RYE)
    if CRUMB not in m.materials:
        m.materials.append(CRUMB)
    for i in range(1,3):
        k=begin+i*len(edge)
        m.paint[k:k+8]=[m.materials.index(CRUMB)]*8
    for _ in range(13):
        r=rng.uniform(.002,.006)
        x=rng.uniform(-.052,.056)
        y=rng.uniform(.029,.061)
        m.turn(x,y,0,[(0.,r),(.85*r,.74*r),(r*1.19,.14*r)],rng.choice((HONEY,CRUMB)),5)


def spoon(m):
    # Shallow oval bowl with a rolled edge and an elongated pear-shaped terminal.
    m.loft([[(.026*r*cos(t),.037*r*sin(t),h) for t in circle(10)]
            for r,h in ((.36,0.),(.87,.009),(1.,.016),(.93,.017),(.61,.008),(.32,.005))],TIN)
    m.tube([(0,y,z) for y,z in ((.023,.012),(.043,.008),(.139,.004),
                               (.173,.008),(.189,.007),(.194,.007))],
           [.005,.004,.004,.009,.007,.002],PEWTER,6)


def folded_linen(m):
    # Two soft folds with their warp in register. The spoon flattens the
    # centre while a dog-ear lifts on the loosely folded side of the cloth.
    for k in range(2):
        with place(m,0.,0.,k*.008,k*.105):
            def point(u,v,d):
                h=.002+.0014*sin(7*u+2*v)+.001*cos(11*u-2*v)
                h+=.006*u*u*(1.+.67*sin(6*v+u))
                h+=k*.037*max(0.,u-v-1.15)**2
                return .069*u+.005*sin(5*v+u),.128*v+.004*cos(3*u+v),h+d
            rings=[]
            for j in range(11):
                u=(j-5)*.2
                outline=[(v,.007) for v in (-.988,-.87,-.76,-.5,-.15,.25,.6,.89,.99)]
                rings.append([point(u,v,z) for v,z in outline+[(1.,.0035)]+
                              [(v,0.) for v,_ in reversed(outline)]+[(-1.,.0035)]])
            m.loft(rings,FLAX)
            if k:
                for v,r,col in ((-.87,.0014,GOLD_THREAD),(-.76,.0022,"56_106_68_56"),
                                (.89,.0016,GOLD_THREAD)):
                    m.tube([point(j*.2,v,.0073) for j in range(-5,6)],r,col,5,axis=(0,1,0))


def pricket(m,x,rng):
    with place(m,x,0.,.85):
        throw(m,[(0,.113),(.009,.14),(.021,.143),(.031,.137),(.041,.113),(.067,.102),
                 (.082,.067),(.095,.073),(.108,.056),(.122,.034),(.164,.032),
                 (.195,.051),(.224,.049),(.244,.032),(.308,.028),(.326,.053),
                 (.337,.064),(.344,.047),(.365,.071),(.38,.111),(.414,.117),
                 (.42,.112),(.401,.094),(.392,.061)],24,BRAZEN,
              {2:GILT,5:BRONZE,9:GILT,11:GOLD,14:BRONZE,16:GILT,20:GILT},.062)
        for a in circle(8):
            with place(m,0,0,angle=a):
                m.tube([(.108,0,.067),(.061,0,.112),(.032,0,.197)],
                       [.011,.007,.004],GOLD,5,axis=(0,1,0))
        candle(m,0,0,.399,.048,.356,rng,True,True)
        for t in (1.61,2.91,4.57):
            m.tube([(r*cos(t),r*sin(t),h) for r,h in ((.052,.409),(.091,.416),(.118,.423),
                     (.12,.396),(.121,rng.uniform(.316,.371)))],
                   [.011,.01,.01,.006,.007],"53_196_166_114",6,axis=(-sin(t),cos(t),0))

def runner(m, heraldic):
    # Let the damask settle onto the boards between the heavy dishes.
    # The raised hem, braid and each stitch share the same displaced warp.
    loads=((-1.21,.15),(.222,.12),(-.485,.2),(1.56,.23),(-2.224,.17),(2.512,.094)) if heraldic else (
           (1.14,.15),(-.23,.12),(.531,.2),(-1.764,.23),(1.862,.17),(-2.596,.14))
    steps=72
    warp=[5.98*(j/steps-.5) for j in range(steps+1)]
    cloth,pins=[],[]
    for j,x in enumerate(warp):
        bias=.005*sin(8.7*x)+.004*sin(3.61*x)+.001*sin(25*x)
        row,held=[],[]
        for i in range(-7,8):
            y=.034*i+bias
            hold=any((x-a)**2+y*y<r*r for a,r in loads)
            wrinkle=.009*sin(14*x+11*y)+.005*sin(5*x-8*y)+.007*sin(21*x-9*y)
            h=.846 if hold else .846+max(0.,wrinkle)*(i/7)**2
            row.append((x,y,h))
            held.append(hold or j in (0,steps))
        cloth.append(row)
        pins.append(held)
    silk=sampler(settle(cloth,pins,floor=.846,slack=.009,drop=.006))
    def seam(x,y,lift):
        a,b,c=silk(.5+y/.476,.5+x/5.98)
        return a,b,c+lift-.003
    profile=[(.201,-.001),(.236,.003),(.238,.007),(.233,.01),
             (.204,.009),(.172,.008),(.077,.007)]
    outline=profile+[(-y,h) for y,h in reversed(profile)]
    m.loft([[seam(x,y,h) for y,h in outline] for x in warp],
           WINE if heraldic else "56_73_25_34")
    for s in (-1,1):
        for y,w in ((.193,.003),(.22,.002)):
            m.tube([seam(x,s*y,.01) for x in warp],
                   w,GOLD_THREAD,4,axis=(0,1,0))
        for j in range(-14,15):
            a=j*.206
            m.tube([seam(a+u,s*y,.011) for u,y in ((-.065,.193),(0.,.22),(.065,.193))],
                   .003,"66_186_135_71" if j%2 else "66_138_89_52",4,axis=(0,0,1))


def seat_plank(m,c,tint):
    # Roll off the outside edge where people slide onto the bench. Keep the
    # broad worn seat level so the scratches and pegs still sit in the wood.
    rng=Random(round(c*1000))
    s=1 if c>0. else -1
    outer=abs(c)>1.072
    ends=[rng.uniform(2.956,2.986) for _ in range(2)]
    rings=[]
    for j in range(-21,22):
        x=j*.144 if abs(j)<21 else (-ends[0] if j<0 else ends[1])
        a=rng.uniform(.011,.024) if outer else .007
        b=rng.uniform(.091,.094) if outer else .094
        rings.append([(x,c+s*y,.462-h) for y,h in
                      ((-.085,0.),(b-a,0.),(b-.35*a,.22*a),(b,a),(b,.084),
                       (.081,.095),(-.087,.095),(-.094,.084),(-.094,.01))])
    m.loft(rings,tint)
    # Short end checks open up where the exposed timber has dried. A flush
    # oak plug marks each drawbore, with the dark edge of the hole showing.
    for side,reach in zip((-1,1),ends):
        v=c+rng.uniform(-.036,.036)
        length=rng.uniform(.13,.39)
        m.tube([(side*(reach-length*u),v+w,.462) for u,w in
                ((.009,0),(.25,.004),(.57,-.004),(.66,.001),(1.,-.005))],
               [.0036,.0021,.0016,.0012,.0006],ROOT,5,axis=(0,0,1))
        m.turn(side*2.19,c,.458,[(0.,.02),(.0045,.019),(.005,.014)],ROOT,10)
        m.turn(side*2.19,c,.461,[(0.,.015),(.003,.013)],EDGE,10)


def trestles(m,rng):
    """Tusk tenons through splayed trestles. Head joints banded at the worn edges."""
    for y in (-1.072,0.,1.072):
        size=1.454 if y==0 else .389
        z=.842 if not y else .462
        n=5 if not y else 2
        for i in range(n):
            c=y+size*((i+.5)/n-.5)
            tint=rng.choice((OAK,EDGE,"33_103_65_38"))
            if y:
                seat_plank(m,c,tint)
                continue
            m.tablet(0,c,z-.095,5.976,size/n-.005,.095,tint,.01)
            for x in (-2.19,2.19):
                m.turn(x,c,z-.007,[(0.,.012),(.009,.011)],BRONZE,8)
        for s in (-1,1):
            x=s*2.19
            m.tablet(x,y,.024,.153,size*.61,z-.094,OAK)
            m.tablet(x,y,0,.246,size*.927,.097,ROOT)
            m.tablet(x,y,z-.17,.244,size,.079,EDGE)
            # Peg through the end of the horizontal rail.
            m.tablet(s*2.335,y,.15,.045,.044,.246,ROOT,.006)
            if y:
                m.tablet(x,y,.069,.188,size*.863,.064,EDGE)
                continue
            for t in (-1,1):
                # Curved corner braces follow the broken ogee cut of the foot.
                shape=[(.041,.311),(.219,.514),(.314,.58),(.447,.634),(.529,.64),
                       (.572,.651),(.56,.687),(.038,.687)]
                m.loft([[(x-s*a,y+d,h) for a,h in shape] for d in (t*.306,t*.359)],ROOT)
                m.tablet(x,y+t*.448,.049,.161,.098,.665,EDGE)
                m.turn(x,y+t*.475,.067,[(0,.067),(.041,.083),(.096,.081),
                       (.137,.057),(.392,.041),(.467,.088),(.519,.067),(.57,.107),
                       (.614,.095)],OAK,10)
            with place(m,x+.087*s,y,.472,0. if s==1 else pi):
                m.rosette(0.,0.,0.,.116,6,EDGE,.136,24)
                m.rosette(-.001,0.,0.,.147,0,ROOT,.094,24)
                m.rosette(.009,0.,0.,.047,4,BRAZEN,.23,16)
        m.tablet(0,y,.209,4.82,.126,.129,EDGE)
        if not y:
            for s in (-1,1):
                m.tablet(0,s*.63,.65,5.632,.113,.123,ROOT)
                m.tablet(0,s*.661,.681,5.697,.074,.036,EDGE)


def setting(m,rng,s,j,late):
    x=(j-2)*1.171+rng.uniform(-.061,.073)
    y=s*rng.uniform(.456,.522)
    kind=(j+(0 if s<0 else 3)+int(late))%5
    # A few boards were already being cleared. No two adjacent settings agree.
    if kind==0 and not late:
        return
    size=rng.uniform(.855,1.034)
    with place(m,x,y,.842,angle=rng.uniform(-.31,.25)):
        if kind==1:
            dish(m,PEWTER,TIN,size)
        else:
            dish(m,GLAZE,BLUE if kind!=2 else BRAZEN,size)
        if kind==2:
            with place(m,.012,.006,size*.019,angle=rng.uniform(-pi,pi)):
                wedge(m,.754)
        elif kind==1 and (s<0 or late):
            with place(m,0.,-.007*s,size*.019,angle=(pi if s<0 else 0)+.31,scale=size):
                trencher(m)
        elif kind==3:
            with place(m,.024,-.011,size*.019):
                pear(m,rng,True)
        elif kind==4:
            for i in range(8):
                u,v=rng.uniform(-.063,.063),rng.uniform(-.037,.037)
                m.turn(u,v,size*.019,[(0.,.006),(.004,.008),(.011,.002)],rng.choice((CRUMB,HONEY,RYE)),5)
    # Drinking cups sit clear of the fabric and the handles of neighbouring ewers.
    if kind!=3:
        with place(m,x+s*rng.uniform(.259,.349),s*rng.uniform(.319,.363),.842):
            goblet(m,rng,PEWTER if kind%2 else BRAZEN,floriate=kind in (0,1,4))
    flat=kind in (0,1,3)
    with place(m,x-s*.24,s*.484,.842,rng.uniform(-.183,.179)+(0 if s==1 else pi)):
        if flat:
            with place(m,0.,.056):
                folded_linen(m)
        with place(m,0.,-.023,.02 if flat else .001):
            spoon(m)


def feast(m,seed):
    import KeepUse
    rng=Random(seed)
    late=seed%2==0
    trestles(m,rng)
    KeepUse.dining(m,late)
    runner(m,late)
    for side in (-1,1):
        for j in range(5):
            setting(m,rng,side,j,late)
    pricket(m,-1.21 if late else 1.14,rng)
    with place(m,.222 if late else -.23,.01,.85,.307 if late else 2.857):
        ewer(m,CELADON if late else SLIP,GLAZE,relief=True)
    with place(m,-.485 if late else .531,0,.85,.32):
        orchard(m,rng)
    with place(m,1.56 if late else -1.764,0,.851,.015):
        loaf(m,rng)
    with place(m,-2.224 if late else 1.862,0.,.851,.14):
        dish(m,PEWTER,BRAZEN,1.177,True)
        with place(m,0.,0.,.022,.865):
            wedge(m,1.16)
    if late:
        with place(m,2.512,.006,.85,2.734,.809):
            ewer(m,SLIP,GLAZE,relief=True)
    else:
        with place(m,-2.596,0.,.85,.131,.944):
            dish(m,BLUE,GLAZE)
            with place(m,0.,0.,.021):
                pear(m,rng,False)


def build():
    kit={}
    for key,author in (("Flags",flags),("Border",channel),("Pier",columns),("Bay",bay),
                       ("Wall",side),("Pass",lambda m:side(m,True)),("Ends",ends),
                       ("Wheel",chandelier),("Board",lambda m:feast(m,85)),("Supper",lambda m:feast(m,36))):
        name="ValeFeast"+key
        m=Carving()
        author(m)
        kit[name]=[m.finish(name)]
    return kit
