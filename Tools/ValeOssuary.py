"""The Bone Scar. All distances refer to the lower postern at the cliff court.
The dirt shelf and its contents use one topographic function. Place figures
in their own frame first, then settle each piece onto the local soil.
"""
from contextlib import contextmanager
from math import cos, pi, sin, tau
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
import ValeBones as bones
from ValeWithered import withered


SOIL = "85_93_82_68"
ROCK = ("86_85_85_81", "86_113_106_98", "86_107_102_95", "86_72_75_72")
BOOT = "88_52_39_31"
CORD = "88_126_100_68"
WOOD = ("88_99_76_51", "88_129_101_73", "88_88_72_60")
HERB = ("89_72_86_48", "89_95_89_52", "89_100_99_62")
SIDES = (-1, 1)


def soil(x,y):
    # A shallow fan of silt spilling out into a steep skirt of scree.
    return (-12.5-.243*(y-21.5) + .082*sin(1.2*x+.6*y)+.037*sin(1.91*y-.42*x)
            + .017*cos(3.32*x+.4*y) + .016*sin(.21*x*y)*sin(.4*x)
            + .025*x*x - .235*max(y-23.,0.)**2 + .193*max(17.2-y,0.)**2)


@contextmanager
def settle(m,x,y,angle=0.,size=1.,lift=0.):
    first=len(m.p)
    with place(m,x,y,angle=angle,scale=size):
        yield
    for i in range(first,len(m.p)):
        u,v,z=m.p[i]
        m.p[i]=u,v,z+soil(u,v)+lift


# Pelvis centre, heading, chest roll, lateral bend and state of preservation.
# The bodies came to rest between three tongues of scree, leaving a runnel
# and a space for the single unburied figure just below the fall.
FALLEN=(
    (-2.63,18.06,-1.31, .39, .15, True),
    (-1.58,18.93,-2.27,-.65, .14,False),
    (-.64,17.74, 1.30,  .25,-.23,False),
    ( .23,18.72, -.71, -.18, .23,False),
    (1.13,17.96, 2.01, 2.75, .12, True),
    (1.83,18.81, 2.38,  .54,-.26,False),
    (2.56,18.55, -.06, -.12, .06, True),
    (-3.18,19.32,-.58, -.48,-.09,False),
    (-2.39,19.98, .59,  .16, .17, True),
    (-1.03,19.58,-1.41, .27,-.31,False),
    (1.07,19.93, 1.36, -.71,-.16,False),
    (2.38,20.24, -.68, -.21, .19,False),
    (3.42,20.19, 2.95, 1.12, .31, True),
    (-3.51,20.89,2.83, 2.96,-.22, True),
    (-2.25,21.12,-.31,  .41, .17,False),
    (-1.41,21.45, .72, -.73,-.21, True),
    (1.32,21.13, 3.07,  .12,-.13,False),
    (2.64,21.26, 1.28, -.14, .13, True),
    (3.21,21.87,-1.43,  .92,-.22, True),
    (-3.22,22.51,-.14, -.17, .32,False),
    (-1.89,22.64,2.03,  .16,-.15, True),
    (-.27,21.91,-1.28, -.47,-.29,False),
    ( .47,22.72, 2.04, 1.46, .27, True),
    (1.95,22.36, 1.63, -.25, .08,False),
    (-1.38,23.36, .81,  .21, .02,False),
    (2.89,23.15, 2.72, 2.85,-.19, True),
    (-.14,23.87,-2.01, -.35,-.05, True),
    (1.34,23.75, -.55,  .25,-.27,False),
)
CORPSE=(-.12,20.75,-1.03)


def reserved(x,y):
    # A narrow buffer stops the scree or a loose skull covering the corpse.
    u=x-CORPSE[0]
    v=y-CORPSE[1]
    t=CORPSE[2]
    return abs(u*cos(t)+v*sin(t))<.55 and -1.08<-u*sin(t)+v*cos(t)<.79


def remains(m):
    # A fixed stream for each skeleton decouples the poses from erosion,
    # breakage and the placement of the gravel, crania and detached limbs.
    for i,(x,y,a,roll,buckle,eroded) in enumerate(FALLEN):
        rng=Random(3971+i*71+(8 if i==15 else 0))
        with settle(m,x,y,a,rng.uniform(.94,1.09),-.014 if eroded else .006):
            bones.skeleton(m,rng,rng.choice(bones.DYES),roll,buckle,eroded)
    with settle(m,*CORPSE,1.):
        withered(m)


def scatter(m,rng):
    # Never allow a fallen skull to register as the head of any figure,
    # including its neighbours. Favour depressions in the exposed ground.
    necks=[(x-.634*sin(a+b),y+.634*cos(a+b)) for x,y,a,_,b,_ in FALLEN]
    chests=[(x-.361*sin(a+b),y+.361*cos(a+b)) for x,y,a,_,b,_ in FALLEN]
    piles=((-1.88,20.13),(-2.3,21.81),(-.28,21.63),(1.72,19.74),(1.92,21.39),
           (-.86,18.94),(.79,18.19),(2.87,21.05),(-2.46,22.76),(-.57,22.87))
    placed=[]
    for i in range(len(FALLEN)):
        u,v=piles[i%len(piles)]
        for trial in range(250):
            reach=.43+.006*trial
            x=u+rng.uniform(-reach,reach)
            y=v+rng.uniform(-reach,reach)
            if reserved(x,y):continue
            if any((x-a)**2+(y-b)**2<.349**2 for a,b in necks):continue
            if any((x-a)**2+(y-b)**2<.295**2 for a,b in chests):continue
            if any((x-a)**2+(y-b)**2<.239**2 for a,b in placed):continue
            if any((x-a)**2+(y-b)**2<.217**2 for a,b,*_ in FALLEN):continue
            placed.append((x,y))
            break
        else:
            raise RuntimeError('No free soil for skull')
        with settle(m,x,y,rng.uniform(-1.83,1.83),rng.uniform(.963,1.12)):
            roll=rng.uniform(-1.45,1.45) if i%4==0 else rng.uniform(-.76,.76)
            with bones.turn(m,(0.,0.,0.),(rng.uniform(-.59,.37),roll,0.),ground=-.006):
                bones.skull(m,rng,rng.choice(bones.DYES),i%4!=0)
    # Two collapsed rib cages, part of a lumbar chain, and a scatter of
    # long bones, deposited on the lower side of each small washout.
    for x,y,a in ((-1.27,22.23,.31),(2.01,19.86,-1.47)):
        with settle(m,x,y,a):
            with bones.turn(m,(0.,0.,0.),(.22,-.74,.03),ground=-.04):
                bones.torso(m,rng,rng.choice(bones.DYES),True)
    for x,y in piles+((.49,21.67),(1.48,18.88),(-2.79,19.87),(-.62,22.48)):
        if rng.random()>.48:
            with settle(m,x,y,rng.uniform(0,tau)):
                with bones.turn(m,(0.,0.,0.),(.23,.65,.09),ground=-.008):
                    bones.pelvis(m,rng.choice(bones.DYES))
        for j in range(11):
            u=x+rng.uniform(-.51,.51)
            v=y+rng.uniform(-.52,.52)
            if reserved(u,v):continue
            name,length,r=rng.choice((('femur',.442,.018),('tibia',.383,.0142),
                                     ('ulna',.244,.011),('humerus',.294,.0136)))
            with settle(m,u,v,rng.random()*tau,rng.uniform(.87,1.12)):
                bones.long_bone(m,(0.,-.5*length,rng.uniform(.008,.047)),
                                (.012,.5*length,rng.uniform(.01,.065)),r,rng.choice(bones.DYES),name)


def ledge(m,rng):
    # Continuous cap with weathered toes. Only the near contour is swallowed
    # by the cliff. The visible sides fall into the ravine rather than floating.
    rings=[]
    for j in range(67):
        v=(j/66-.5)*2.
        width=9.28-2.2*v*v-.96*v+.47*sin(8*v)+.45*cos(19*v)
        walk=[]
        for i in range(87):
            u=(i/86-.5)*2.
            x=width*u
            y=20.625+v*(7.3+.6*sin(7*u)+.41*cos(14*u)+.32*cos(23*u))
            x+=rng.uniform(-.044,.044)
            y+=rng.uniform(-.036,.036)
            z=soil(x,y)+rng.uniform(-.028,.013)
            walk.append((x,y,z))
        rings.append([(walk[0][0]-2.24,walk[0][1],-39.)]+walk+[(walk[-1][0]+2.,walk[-1][1],-39.)])
    m.loft(rings,SOIL)


def stone(m,rng,x,y,w,d,h,deep=False):
    n=10 if deep else 6
    z=soil(x,y)
    ring=[(cos(t)*w*rng.uniform(.75,1.17),sin(t)*d*rng.uniform(.75,1.16),rng.uniform(-.19,.14)*h)
          for t in circle(n)]
    cut=rng.choice((-.18,.19,.34))*w
    raked=rng.uniform(-.34,.34)*h
    shape=((-2.,1.4),(-.63,1.14),(-.375,1.05),(.12,.924),(.18,.804),(.26,.83),
           (.64,.753),(.812,.735),(.97,.54)) if deep else ((-.96,1.12),(.45,1.),(.82,.68))
    floor=-38. if deep else z-1.8*h
    rings=[]
    for s,k in shape:
        rings.append([(x+a*k+s*cut+rng.uniform(-.041,.041)*w,y+b*k,
                       (floor if s==-2. else z+h*s)+c+a/w*raked)
                      for a,b,c in ring])
    m.loft(rings,rng.choice(ROCK))


def stones(m,rng):
    for s in SIDES:
        for j in range(22):
            y=14.+.658*j+rng.uniform(-.37,.37)
            x=s*(7.55+1.75*cos(1.64*y)+.52*cos(5.67*y))
            stone(m,rng,x,y,rng.uniform(1.83,2.68),rng.uniform(1.43,2.22),rng.uniform(1.27,3.45),True)
        for j in range(17):
            x=s*j*.51
            y=26.98+sin(3*x)+cos(.35*x)
            stone(m,rng,x,y,rng.uniform(.7,1.26),rng.uniform(.9,1.91),rng.uniform(.59,2.),True)
        for j in range(14):
            stone(m,rng,s*j*.68,15.2+rng.uniform(-.47,.37),rng.uniform(.81,1.6),
                  rng.uniform(.6,1.72),rng.uniform(.56,2.16),True)
    for i in range(234):
        x=rng.uniform(-6.1,6.1)
        y=rng.uniform(15.,26.)
        if reserved(x,y) or min((x-u)**2+(y-v)**2 for u,v,*_ in FALLEN)<1.12: continue
        a=rng.uniform(.12,.672)
        stone(m,rng,x,y,a,rng.uniform(.53,1.72)*a,rng.uniform(.49,1.14)*a)
    # Small irregular fans split off the parent rock along each watercourse.
    for i in range(112):
        u,v=rng.uniform(-6.,6.),rng.uniform(16.,25.5)
        for _ in range(rng.randrange(5,17)):
            x=u+rng.uniform(-.45,.45)
            y=v+rng.uniform(-.69,.69)
            r=.013+.065*rng.random()**2
            if reserved(x,y):r*=.26
            stone(m,rng,x,y,r,r*rng.uniform(.39,1.74),r*rng.uniform(.6,1.5))


    # Weathered fragments gather against the downhill faces of obstacles.
    # These fill gaps in the older heaps, without adding skulls at the neck.
    for x,y in ((-3.1,20.4),(-1.27,22.42),(.77,21.56),(1.92,19.09),(2.6,22.04),
                (1.3,18.54),(-1.66,19.71),(-.4,23.26),(3.27,21.41)):
        for j in range(22):
            with settle(m,x+rng.uniform(-.36,.36),y+rng.uniform(-.23,.22),rng.random()*tau):
                r=rng.uniform(.064,.158)
                h=rng.uniform(.003,.038)
                if j%3:
                    m.tube([(r*cos(.92*t),r*sin(.92*t),h+.023*sin(.69*t))
                            for t in (.0,.52,1.,1.51,1.87)],[.005,.008,.008,.006,.004],
                           rng.choice(bones.DYES),5,axis=(0,0,1))
                else:
                    bones.knob(m,(0.,.02,h),(.024,.028,.021),rng.choice(bones.DYES))


def litter(m,rng):
    # Discarded bier, waterlogged planking, torn bindings and splinters.
    with settle(m,-3.89,21.69,.27):
        for j in range(4):
            with place(m,-.277+j*.18,rng.uniform(-.18,.1),angle=rng.uniform(-.05,.05)):
                m.tablet(0,0,.02,.172,rng.uniform(1.43,1.97),.042,rng.choice(WOOD),.007)
        for s in SIDES:
            m.tablet(0,.508*s,.061,.846,.127,.055,WOOD[2],.008)
            with place(m,.39*s,0,angle=-.095*s):
                m.tablet(0,0,.012,.067,2.37,.125,WOOD[0],.011)
            for j in range(4):
                m.turn(-.26+.17*j,.5*s,.10,[(0,.014),(.022,.016)],BOOT,5)
        for j in range(2):
            m.tube([(.027*t*cos(t),-.064+.043*t*sin(t),.104+.009*j) for t in (i*.197 for i in range(82))],
                   .013,CORD,5,axis=(0,0,1))
    for x,y in ((-.39,17.34),(3.34,19.03),(-1.15,23.63),(3.8,23.42),(-4.29,22.92)):
        for i in range(rng.randint(4,10)):
            with settle(m,x+rng.uniform(-.47,.5),y+rng.uniform(-.54,.54),rng.random()*pi):
                length=rng.uniform(.23,1.48)
                width=rng.uniform(.041,.103)
                tiplen=rng.uniform(.035,.188)
                m.loft([[(0,-length/2,h),(width,-length/2+.059,h),(width,length/2,h),
                         (width*.57,length/2-tiplen,h),(.011,length/2+.038,h)] for h in (.013,.058)],
                       rng.choice(WOOD))


def herbs(m,rng):
    for i in range(89):
        x=rng.uniform(-5.8,5.8)
        y=rng.uniform(16.,25.5)
        if reserved(x,y) or min((x-u)**2+(y-v)**2 for u,v,*_ in FALLEN)<.27: continue
        hue=rng.choice(HERB)
        for j in range(rng.randrange(16,31)):
            with settle(m,x+rng.uniform(-.14,.14),y+rng.uniform(-.13,.13),rng.random()*tau):
                w=rng.uniform(.007,.022)
                h=rng.uniform(.05,.37)
                reach=rng.uniform(.08,.29)
                m.loft([[(-w*k,t*reach,z),(w*k,t*reach,z),(0,t*reach,z+.009)] for k,t,z in
                        ((.45,0,-.041),(1.,.23,.68*h),(.84,.69,.94*h),(.08,1.,.805*h))],hue)


def build():
    m=Carving()
    ledge(m,Random(371))
    stones(m,Random(938))
    remains(m)
    scatter(m,Random(2730))
    litter(m,Random(860))
    herbs(m,Random(614))
    name='ValeYardOssuary'
    return {name:[m.finish(name)]}
