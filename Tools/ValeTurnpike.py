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
    # Hinged horn lantern, wall behind is +Y.
    m.tablet(0.,.17,-.25,.19,.085,.59,IRON)
    m.tube([(0,.19,-.44),(0,-.12,-.44),(0,-.21,-.38),(0,-.21,-.12)],.035,IRON)
    m.turn(0,-.21,-.2,[(0,.048),(.086,.153),(.125,.166),(.168,.131)],GILT,8)
    m.turn(0,-.21,-.05,[(0,.132),(.34,.156)],"57_255_133_49",8)
    for t in circle(8):
        m.tube([(.143*cos(t),-.21+.143*sin(t),-.05),(.167*cos(t),-.21+.167*sin(t),.31)],.013,IRON,5)
    m.turn(0,-.21,.284,[(0,.17),(.036,.19),(.157,.048),(.202,.051),(.257,.011)],GILT,8)
    m.turn(0,-.21,.01,[(0,.151),(.014,.151)],IRON,8)


def stair(m):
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
            m.tablet(x,(a+b)/2,z-.35,.351,b-a-.009,.35,rng.choice(("55_130_129_122","55_157_154_142","55_144_142_135")),rng.uniform(.012,.021))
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
            m.loft([[arc(u,t,r) for t,r in ((lo,2.913),(hi,2.913),(hi,3.131),(lo,3.131))]
                    for u in (x,x+3.)],rng.choice(STONE))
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
            m.tube([(x,s*2.426,level(x)+.69),(x,s*2.91,level(x)+.51)],.034,IRON)
            m.tube([rail(x+v) for v in (-.141,-.113,.113,.141)],[.073,.086,.086,.073],GILT,10,axis=(0,1,0))


def build():
    kit={}
    for name,author in (("ValeStairVault",stair),("ValeStairSconce",lantern)):
        m=Carving()
        author(m)
        kit[name]=[m.finish(name)]
    return kit
