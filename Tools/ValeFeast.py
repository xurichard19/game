"""Blackthorn's lower hall. The open entry cross aisle leads to the two stair passages."""
from math import cos, sin, pi, sqrt, tau
from random import Random
from Keep import Carving, circle, pointed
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
            for d,h in ((.004,-.142),(.005,z-.016),(.019,z)):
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
            m.loft(rings,GREY)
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
                m.turn(a,b,8.029,[(0,.065),(.059,.11),(.135,.256),(.172,.265)],BRONZE,8)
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
        with place(m,t,-.358,0,-pi/2):
            m.bow(0,0,.958,.25,.47,.026,EDGE)
            m.rosette(.012,0,.837,.168,4,BRONZE,.065)
    for i in (-1,0,1):
        with place(m,i*1.236,-.109,2.493,-pi/2):
            m.tablet(.059,0,-.144,.42,1.32,.172,RIB)
            for s in (-1,1):
                m.turn(.169,s*.573,0,[(0,.131),(.089,.143),(.18,.089),(2.65,.09),(2.71,.143)],RIB)
            m.bow(.169,0,2.692,.576,1.355,.108,RIB)
            m.bow(.215,0,2.692,.462,1.203,.047,IRON)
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

def ends(m):
    rng=Random(681)
    # Gate recess and the short service screens.
    for end in (0,48):
        with place(m,end,0,0,pi/2 if end==0 else -pi/2):
            m.tablet(0,.154,-.16,24,.25,8.73,BED)
            for j in range(18):bond(m,rng,-12,12,.01,j*.478-.1,.478)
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
    for i in range(18):
        y=-2.31+(i+.5)*4.62/18
        z=4.06+2.36*sqrt(max(0,1-abs(y/2.31)))
        m.tablet(.216,y,0,.206,.251,z,rng.choice((EDGE,ROOT,OAK)),.01)
    for i in range(4):
        r=2.34+.281*i
        m.bow(.301,0,3.64,r,2.68+.26*i,.142,RIB if i%2 else GREY,20,10)
        for s in (-1,1):
            m.turn(.301,r*s,0,[(0,.198),(.24,.192),(.44,.148),(3.52,.143),(3.64,.21)],RIB)
    for s in (-1,1):
        for z in (.68,2.12,3.65):
            m.tablet(.346,s*1.21,z,.073,2.18,.129,IRON)
            for k in range(8):
                m.tablet(.397,s*(.194+.278*k),z+.027,.063,.075,.073,BRONZE)
        m.rosette(.459,s*.43,1.51,.191,0,GOLD,.159)
    # Broad, soot-darkened inglenook, dogs, clinker and split oak.
    m.tablet(46.02,0,-.05,3.99,8.345,.19,GREY,.061)
    m.tablet(47.62,0,0,.21,7.48,4.13,SOOT)
    for s in (-1,1):
        m.tablet(46.26,s*3.38,0,2.8,.923,3.49,BED)
        m.turn(44.89,s*3.29,.12,[(0,.534),(.33,.53),(.428,.43),(.621,.312),(2.783,.27),
                                 (2.98,.395),(3.11,.578),(3.325,.566)],RIB,16,.135)
        for y in (.88,1.79):
            m.turn(45.21,s*y,.128,[(0,.152),(.11,.14),(.21,.063),(.89,.066),(.972,.112),(1.114,.021)],IRON,10)
            m.tablet(46.19,s*y,.323,2.,.142,.177,IRON)
        with place(m,44.713,2.97*s,3.919,pi):
            for k in range(4):candle(m,rng.uniform(-.1,.1),.25*(k-1),0,.063,rng.uniform(.14,.55),rng,True,True)
    for z,d,w,h,c in ((3.25,2.99,7.91,.297,RIB),(3.54,3.11,8.17,.279,BED),(3.8,3.36,8.32,.119,ASH)):
        m.tablet(46.164,0,z,d,w,h,c)
    m.loft([[(x,y,z) for x,y in ((47.92,-r),(47.92,r),(a,r),(a,-r))]
            for z,r,a in ((3.913,3.82,44.921),(6.5,2.217,46.16),(8.53,2.15,46.2))],GREY)
    for i in range(28):
        x,y=rng.uniform(45,46.91),rng.uniform(-2.41,2.41)
        m.turn(x,y,.16,[(0,.24),(.236,.286),(.329,.12)],"61_179_57_26" if i%4 else SOOT,7)
    for i in range(7):
        x=rng.uniform(45.41,46.88)
        m.tube([(x,-2.52,.42+.055*i),(x+.52,2.28,.43+.067*i)],.201,ROOT,9)


def chandelier(m):
    rng=Random(64)
    m.turn(0,0,0,[(0,.044),(.282,.256),(.35,.256),(.44,.163),(.657,.305),(.82,.092),
                  (1.987,.084),(2.16,.171),(2.287,.072),(3.46,.054),(3.591,.26)],BRONZE,16)
    for z,r,w,c in ((.378,1.532,.058,GOLD),(.55,1.51,.097,IRON),(.716,1.532,.039,GOLD)):
        m.tube([(r*cos(t),r*sin(t),z) for t in circle(40)],w,c,8,True,axis=(0,0,1))
    for j,t in enumerate(circle(16)):
        with place(m,0,0,0,t):
            m.turn(1.53,0,.312,[(0,.016),(.16,.112),(.5,.066),(.546,.149),(.618,.162)],GOLD,9)
            candle(m,1.53,0,.924,.056,rng.uniform(.149,.404),rng,True,j%4==1)
            if j%2==0:
                m.tube([(.094,0,.7),(.573,0,.36),(1.14,0,.293),(1.5,0,.52)],.043,BRONZE,6,axis=(0,1,0))
                m.tube([(1.53,0,.74),(.224,0,2.19)],.029,IRON,7,axis=(0,1,0))


def feast(m,seed):
    rng=Random(seed)
    # Board and paired benches on pegged trestles.
    for y in (-1.072,0.,1.072):
        size=1.454 if y==0 else .389
        z=.842 if not y else .462
        n=5 if not y else 2
        for i in range(n):
            m.tablet(0,y+size*((i+.5)/n-.5),z-.095,5.976,size/n-.005,.095,rng.choice((OAK,EDGE)),.012)
        for x in (-2.19,2.19):
            m.tablet(x,y,.025,.143,size*.626,z-.096,OAK)
            m.tablet(x,y,0,.246,size*.927,.097,ROOT)
            m.tablet(x,y,z-.17,.219,size,.079,EDGE)
        m.tablet(0,y,.209,4.82,.126,.129,EDGE)
    m.tablet(0,0,.844,5.99,.475,.009,WINE,.002)
    for y in (-.208,.208):m.tablet(0,y,.854,5.985,.011,.004,"56_175_125_65",.001)
    for s in (-1,1):
        for i in range(5):
            if rng.random()<.19:continue
            x=(i-2)*1.19+rng.uniform(-.075,.075)
            y=s*rng.uniform(.412,.512)
            m.turn(x,y,.843,[(0,.128),(.043,.202),(.054,.2),(.051,.181),(.025,.145)],rng.choice((BRONZE,"34_149_143_131",ROOT)),18)
            if rng.random()<.2:continue
            x+=s*rng.uniform(.268,.432)
            m.turn(x,y*.705,.843,[(0,.066),(.019,.069),(.031,.032),(.104,.02),(.119,.057),
                                  (.159,.069),(.237,.071),(.238,.06),(.154,.053)],rng.choice((GOLD,BRONZE,IRON)),10)
    for x in (-1.85,.282,2.03):
        if rng.random()<.32:continue
        m.turn(x,0,.861,[(0,.096),(.032,.104),(.153,.119),(.223,.07),(.251,.052),
                        (.308,.05),(.34,.061),(.349,.047),(.313,.041)],"58_99_61_42")
        m.tube([(x+.04,0,1.134),(x+.137,0,1.119),(x+.162,0,1.07),(x+.097,0,.964)],.018,BRONZE,7,axis=(0,1,0))
    for i in range(9):
        m.turn(rng.uniform(-.99,-.58),rng.uniform(-.127,.12),.86,[(0,.04),(.049,.077),(.102,.05),(.114,.016)],
               rng.choice(("54_162_71_31","54_144_123_44","54_124_44_35")),9)
    x=1.14 if seed%2 else -1.21
    m.turn(x,0,.856,[(0,.169),(.062,.16),(.144,.053),(.315,.034),(.373,.107),(.424,.108)],GOLD)
    candle(m,x,0,1.27,.057,.342,rng,True,True)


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
