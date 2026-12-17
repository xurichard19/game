"""Vaulted stair between two halls. Each landing opens on its local -Y side."""
from math import cos, sin, pi
from random import Random
from Keep import Carving, circle
from ValeCathedral import place

BED="54_84_78_72"
RIB="54_158_146_132"
STONE=("54_130_125_116","54_144_139_127","54_113_115_117","54_137_128_117")
IRON="34_66_59_53"
GILT="59_155_103_49"


def bond(m,rng,x1,x2,y,z,h,depth=.29):
    a=x1
    while a<x2:
        b=a+rng.uniform(.65,1.46)
        if b>x2-.36: b=x2
        m.tablet((a+b)/2,y+rng.uniform(-.013,.013),z+.005,b-a-.009,depth,h-.009,rng.choice(STONE),rng.uniform(.01,.021))
        a=b


def lantern(m):
    # Hinged horn lantern, pegged shield and curled wrought iron bracket.
    brass = "59_207_151_78"
    m.tablet(0,.185,-.566,.187,.11,.683,IRON,.019)
    for z in (-.457,.008):
        for s in (-1,1):
            m.tube([(.054*s,.18,z),(.054*s,.117,z),(.054*s,.108,z)],
                   [.017,.022,.013],brass,8)
    m.tube([(0,.192,-.37),(0,-.072,-.37),(0,-.186,-.322),
            (0,-.213,-.273),(0,-.213,-.119)],.026,IRON,10)
    m.tube([(0,.15,-.169),(0,.11,-.137),(0,.069,-.142),(0,.042,-.19),
            (0,.074,-.232),(0,.113,-.214),(0,.09,-.18)],.016,GILT,7)
    m.tube([(0,.146,-.511),(0,.003,-.507),(0,-.129,-.449),
            (0,-.187,-.338),(0,-.191,-.307)],.019,IRON,8)
    m.turn(0,-.21,-.26,[(0,.034),(.022,.062),(.055,.048),(.079,.083),(.142,.16),
                            (.154,.172),(.169,.172),(.183,.152),(.218,.154)],GILT,16)
    m.turn(0,-.21,-.05,[(0,.132),(.34,.156)],"57_255_159_73",8)
    for t in circle(8):
        def pane(a,r,h): return r*cos(a),-.21+r*sin(a),h
        m.tube([pane(t,.143,-.05),pane(t,.164,.31)],.012,IRON,6)
        for s in (-1,1):
            m.tube([pane(t,.144,-.014),pane(t+s*pi/8,.14,.112),
                    pane(t,.162,.251)],.0048,GILT,5)
        m.tube([pane(t,.189,.32),pane(t,.057,.457)],.009,brass,6)
    for z,r,c in ((-.068,.157,IRON),(-.013,.152,brass),(.25,.166,IRON),(.286,.183,brass)):
        m.turn(0,-.21,z,[(0,r),(.011,r+.004),(.021,r)],c,8)
    m.turn(0,-.21,.302,[(0,.17),(.018,.192),(.041,.168),(.157,.048),(.183,.052),
                           (.205,.035),(.223,.057),(.272,.032),(.314,.008)],GILT,8)
    m.rosette(0,-.21,.647,.072,0,IRON,.127,24)


def step(m,x,z,a,b,rng):
    # The nosing wears down in the middle of the flight. Chip the front
    # edge at different places without putting a seam across the tread.
    n=max(4,round((b-a)*4))
    notch=rng.randint(1,n-1)
    rings=[]
    for i in range(n+1):
        y=a+.005+(b-a-.01)*i/n
        wear=max(0,1.-(y/2.36)**2)
        nick=rng.uniform(.016,.046) if i==notch else rng.uniform(.001,.009)
        lip=x-.176+nick
        top=z-rng.uniform(.005,.013)*wear
        drop=.008 if i in (0,n) else 0.
        rings.append([(u,y,h-drop) for u,h in ((x-.161,z-.314),(lip,top-.039-nick),
                      (lip+.009,top-.016-nick*.28),(lip+.033,top-.004),
                      (x+.062,z-.001),(x+.164,z),(x+.181,z-.019),(x+.181,z-.314))])
    m.loft(rings,rng.choice(("55_130_129_122","55_157_154_142","55_144_142_135")))
    # Rubble displaced to the edges, well clear of the walker.
    for _ in range(rng.randrange(5)):
        y=(-1 if a==-3. else 1)*rng.uniform(2.31,2.816)
        r=rng.uniform(.009,.055)
        u=x+rng.uniform(-.103,.113)
        m.loft([[(u+r*k*cos(t),y+r*k*sin(t)*.68,z+h*r) for t in circle(5)]
                for k,h in ((1.,-.13),(.73,.26),(.26,.45))],rng.choice((*STONE,BED)))


def stair(m):
    import KeepUse
    KeepUse.stair(m)
    rng=Random(731)
    def level(x): return max(0,min(9,(x-6)*.5))
    for x in [0.,24.]:
        for j in range(5):
            for i in range(6):
                m.tablet(x+i+.5,j*1.2-2.4,level(x)-.214,.992,1.19,.214,"55_144_138_122",.023)
        with place(m,x if x==0 else 30,0,level(x),pi/2):
            for i in range(15):
                bond(m,rng,-3.,3.,0.,i*.436-.18,.436)
            m.tablet(0,.23 if not x else -.23,-.36,6.,.18,6.9,BED)
    for i in range(54):
        x=6.+(i+.5)/3
        z=(i+.5)/6
        joint=rng.uniform(-1.27,1.27)
        for a,b in [(-3.,joint),(joint,3.)]:
            step(m,x,z,a,b,rng)
    # Springing and vault panels climb at the same pitch as the walking ramp.
    def arc(x,t,r):
        return x,r*cos(t),level(x)+3.28+r*.91*sin(t)
    for i in range(10):
        x=i*3
        for side in (-1,1):
            for a in range(3):
                start=x+a
                end=start+1
                if side<0 and (1<=start<5 or 25<=start<29):continue
                bottom=level(start)-.38
                m.tablet(start+.5,side*3.137,bottom,1.,.27,4.6,BED)
                for h in range(10):
                    m.tablet(start+.5,side*2.96,bottom+.432*h,.991,.17,.422,rng.choice(STONE),.019)
        for j in range(14):
            # Lift the first courses above the side door on the landings.
            if (x<6 or x>=24) and j>=10:continue
            lo,hi=pi*j/14,pi*(j+1)/14
            m.loft([[arc(u,t,r) for t,r in ((lo,2.972),(hi,2.972),(hi,3.131),(lo,3.131))]
                    for u in (x,x+3.)],BED)
            # Individual curved voussoirs over the dark mortar bed.
            count=3+j%2
            for k in range(count):
                l=x+3*k/count
                r=x+3*(k+1)/count
                radius=rng.uniform(2.903,2.925)
                m.loft([[arc(u,t,rad) for u,t in ((l+d,lo+d/3),(r-d,lo+d/3),
                          (r-d,hi-d/3),(l+d,hi-d/3))]
                        for rad,d in ((radius,.018),(radius+.017,.006),(2.99,.004))],
                       rng.choice(STONE))
        if x>0 and x not in (3,27):
            for d,r,rad,mat in ((-.114,2.85,.066,BED),(.114,2.85,.066,BED),(0.,2.827,.119,RIB)):
                m.tube([arc(x+d,j*pi/22,r) for j in range(23)],rad,mat,8)
            for side in (-1,1):
                m.turn(x,side*2.811,level(x)-.18,[(0,.245),(.36,.245),(.43,.178),(3.18,.155),(3.265,.219),(3.48,.258)],RIB,10)
    for x in (3,27):
        # Return of the masonry through the thickness of the landing opening.
        for s in (-1,1):
            m.tablet(x+s*1.9,-2.95,level(x)-.3,.2,.61,4.9,RIB)
        m.tablet(x,-2.51,level(x)+5.14,6.,1.58,1.14,BED)
        m.tablet(x,-3.018,level(x)+4.646,4.16,.33,.589,BED)
        with place(m,x,-2.65,level(x),pi/2):
            m.bow(0,0,2.39,1.81,2.22,.125,RIB,16)
            for side in (-1,1):
                m.turn(0,1.81*side,0,[(0,.203),(.24,.205),(.31,.126),(2.286,.124),(2.39,.185)],RIB)
    # Chunky handrail with bronze collars and separate iron stays.
    for s in (-1,1):
        def rail(x):return x,s*2.426,level(x)+1.02
        m.tube([rail(x) for x in (5.64,6,24,24.36)],.065,IRON,10,axis=(0,1,0))
        for x in range(6,25,3):
            m.turn(x,s*2.426,level(x)-.17,[(0,.142),(.33,.128),(.39,.069),(1.04,.052),(1.12,.097),(1.23,.086)],GILT,10)
            for z,r in ((.127,.144),(.252,.09),(.722,.074),(.973,.076)):
                m.turn(x,s*2.426,level(x)+z,[(0,r),(.016,r+.008),(.041,r)],IRON,12)
            m.turn(x,s*2.426,level(x)+1.05,[(0,.08),(.058,.122),(.122,.091),
                                             (.153,.059),(.241,.012)],GILT,12)
            m.tube([(x,s*2.426,level(x)+.69),(x,s*2.91,level(x)+.51)],.034,IRON)
            m.tube([rail(x+v) for v in (-.141,-.113,.113,.141)],[.073,.086,.086,.073],GILT,10,axis=(0,1,0))


def build():
    kit={}
    for name,author in (("ValeStairVault",stair),("ValeStairSconce",lantern)):
        m=Carving()
        author(m)
        kit[name]=[m.finish(name)]
    return kit
