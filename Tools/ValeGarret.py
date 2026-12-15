"""The upper lodging on High Wynd. All dimensions are metres.

The stair and deck share the lower floor datum. The stair climbs along +X
against the +Y wall. The front wall starts on the upper floor, facing +X.
Keep the open well and both rails aligned with WyndRooms.cpp.
"""
from math import cos, exp, sin
from random import Random

from Keep import Carving, circle
from ValeRooms import casement, nail, LIME
from ValeStreet import bond
from ValeTrade import axle, CORD, OAK, SCALE, TAR


DECK = 3.16
RUN = .25
RISE = DECK / 16
TOE = 1.05
SAWN = "33_124_99_72"
POLISHED = "33_109_84_61"


def grade(x):
    return (x-TOE)*RISE/RUN


def beam(m, start, end, width, height, colour, chamfer=.009):
    """Riven timber along a sloping run, plumb cuts at either joint."""
    a,b=width*.5,height*.5
    c=min(a*.45,b*.45,chamfer)
    shape=((-a+c,b),(a-c,b),(a,b-c),(a,c-b),(a-c,-b),(-a+c,-b),(-a,c-b),(-a,b-c))
    m.loft([[(x,y+u,z+v) for u,v in shape] for x,y,z in (start,end)],colour)


def pin(m,x,y,z):
    axle(m,x,y,z,[(0,.009),(-.009,.012),(-.013,.007)],SCALE,7)


def spike(m,x,y,z):
    m.turn(x,y,z-.011,[(0,.006),(.009,.009),(.014,.007)],SCALE,7)


def post(m,x,y,foot,rail,w,colour):
    # Cut down the shoulders on the newels. The run of the rail ends
    # below a small pyramid, planed flat at the very top.
    a=w*.5
    b=a*.69
    rings=[]
    for z,s in ((foot,.94),(foot+.022,1.),(rail+.058,1.),(rail+.085,.61),(rail+.09,.52)):
        rings.append([(x+u*s,y+v*s,z) for u,v in
                      ((a,b),(b,a),(-b,a),(-a,b),(-a,-b),(-b,-a),(b,-a),(a,-b))])
    m.loft(rings,colour)
    pin(m,x,y-a+.005,rail-.012)


def tread(m,rng,i):
    x=TOE+i*RUN
    z=(i+1)*RISE
    centre=rng.uniform(2.32,2.57)
    wear=rng.uniform(.007,.017)
    # A slightly dished tread, nearly black under the projecting nose.
    # Wear follows the traffic down the middle, leaving two full shoulders.
    rings=[]
    for j in range(18):
        y=1.75+1.45*j/17
        weight=exp(-((y-centre)/.333)**2)
        dip=wear*weight+rng.uniform(.0004,.0022)
        chip=.017 if i%5==2 and j==6 else 0
        edge=-.021+.01*weight+chip+rng.uniform(-.004,.004)
        c=.008 if j in (0,17) else 0
        rings.append([(x+u,y,z+v) for u,v in (
            (edge+.009+c,-.08),(edge+c,-.071),(edge+c,-.034-dip),
            (edge+.006+c,-.016-dip),(edge+.021+c,-.005-dip),
            (edge+.055,-dip-c),(.141,-.67*dip-c),(.24,-c-.001),
            (.25-c,-.012),(.25-c,-.07),(.24,-.08))])
    m.loft(rings,SAWN if i in (3,12) else rng.choice(OAK[:4]))
    for y in (1.852,3.098):
        # The triangular cleats bring the sloping stringers up to the
        # underside of the board. Their iron pins show on the outer cheek.
        m.loft([[(x+u,y+d,max(0.,z+h)) for u,h in
                 ((.002,-.078),(.201,-.078),(.194,-.116),(.002,-.273))]
                for d in (-.061,.061)],OAK[2])
        pin(m,x+.046,y-.057,z-.13)
        for u in (.049,.191):
            spike(m,x+u,y+rng.uniform(-.018,.018),z-.001)


def stair(m,rng):
    for i in range(16):
        tread(m,rng,i)
    for y in (1.852,3.098):
        # Seat the foot on the flags with a level cut. The top tenon
        # enters the landing trimmer immediately below its rim.
        rings=[]
        for x in (1.039,1.13,1.37,4.98,5.091):
            top=min(DECK-.032,max(.041,grade(x)-.022))
            low=max(0.,grade(x)-.24)
            rings.append([(x,y+u,h) for u,h in
                         ((-.081,low+.014),(-.068,low),(.068,low),(.081,low+.014),
                          (.081,top-.014),(.068,top),(-.068,top),(-.081,top-.014))])
        m.loft(rings,OAK[0])
    y=1.73
    for x in (1.061,2.299,3.554,4.975):
        h=grade(x)
        post(m,x,y,max(0,h-.213),h+.956,.128,OAK[2])
        for z in (h+.019,h+.257):
            pin(m,x,y-.057,z)
    for z,w,d,finish in ((.245,.061,.093,TAR),(.917,.073,.102,OAK[0]),
                          (.98,.096,.05,POLISHED)):
        beam(m,(1.071,y,grade(1.071)+z),(4.971,y,grade(4.971)+z),w,d,finish)
    for j in range(1,16):
        if j in (5,10):
            continue
        x=TOE+RUN*j
        h=grade(x)
        m.tablet(x,y,h+.227,.047,.052,.7,rng.choice(OAK),.008)
        for z in (.242,.911):
            pin(m,x,y-.03,h+z)
    # A tapered splint, lashed to the split in the bottom end of the rail.
    beam(m,(1.269,1.683,grade(1.269)+.904),(1.938,1.683,grade(1.938)+.904),
         .035,.073,SAWN)
    for x in (1.327,1.851):
        for j in range(5):
            u=x+j*.012
            m.tube([(u+.006*sin(a),1.716+.064*cos(a),grade(u)+.922+.076*sin(a))
                    for a in circle(14)],.006,CORD,5,True)


def boards(m,rng,y0,y1,count,runs):
    # A dark bedding layer seals the gaps, including the short boards
    # on each return. Keep bevels clear of the lip of the stairwell.
    for start,end in runs:
        m.tablet((start+end)/2,(y0+y1)/2,DECK-.105,end-start,y1-y0,.061,TAR,.003)
    for y,v in bond(rng,y0,y1,count,.123):
        for start,end in runs:
            m.tablet((start+end)*.5,(y+v)*.5,DECK-.132,
                     end-start-.004,v-y-.007,.033,rng.choice(OAK),.006)
            n=rng.choice((2,2,3)) if end-start>4 else 1
            for a,b in bond(rng,start,end,n,.208):
                h=DECK-rng.uniform(.0005,.003)
                m.tablet((a+b)*.5,(y+v)*.5,h-.069,b-a-.004,v-y-.005,.069,rng.choice(OAK),.007)
                for x in (a+.054,b-.054):
                    for s in (y+.041,v-.041):
                        spike(m,x,s,h)


def guard(m,rng):
    # Two sides only. The far end opens onto the 1.55 metre deep landing.
    for x in (.63,2.103,3.521,4.97):
        post(m,x,1.623,3.038,DECK+.923,.126,OAK[2])
    post(m,.63,3.176,3.038,DECK+.923,.126,OAK[2])
    for z,d,h,colour in ((.129,.068,.082,TAR),(.895,.079,.091,OAK[0]),(.945,.104,.045,POLISHED)):
        m.tablet(2.8,1.623,DECK+z-h*.5,4.34,d,h,colour,.011)
        m.tablet(.63,2.401,DECK+z-h*.5,d,1.554,h,colour,.011)
    for j in range(1,18):
        if j%6==0:
            continue
        x=.63+j*4.34/18
        m.tablet(x,1.623,DECK+.142,.051,.052,.735,rng.choice(OAK),.007)
        for h in (.129,.887):
            pin(m,x,1.586,DECK+h)
    for j in range(1,6):
        m.tablet(.63,1.623+j*.259,DECK+.139,.052,.054,.737,rng.choice(OAK),.008)


def deck(m,rng):
    boards(m,rng,-3.37,1.7,21,[(-.08,6.68)])
    boards(m,rng,1.7,3.37,7,[(-.08,.7),(5.05,6.68)])
    # Frame the opening before setting the transverse joists. The major
    # headers run into the walls rather than dropping posts into the lane.
    for x in (.591,5.16):
        m.tablet(x,0,2.762,.218,6.78,.327,OAK[2],.013)
    m.tablet(2.871,1.598,2.791,4.382,.204,.289,OAK[0],.014)
    for x in (.116,1.269,1.903,2.528,3.21,3.912,4.586,5.891,6.531):
        end=1.532 if .7<x<5.05 else 3.37
        m.tablet(x,(end-3.37)/2,2.846,.144,end+3.37,.217,rng.choice(OAK),.012)
    for x in (.616,5.129):
        for y in (1.85,3.106):
            m.tablet(x,y,2.821,.145,.214,.242,TAR,.008)
            for z in (2.874,2.998):
                nail(m,.702 if x<1 else 5.043,y,z,.016)
    guard(m,rng)


def shutter(m,rng,y):
    # The other light has lost its horn. A tarred board sits in the old
    # rebate, with unequal salvaged planks across the room side of the frame.
    m.tablet(-.328,y,1.006,.068,1.295,1.368,TAR)
    for s in (-1,1):
        m.tablet(-.126,y+s*.649,.944,.437,.138,1.478,OAK[2])
        m.tablet(-.126,y,.915 if s<0 else 2.293,.485,1.523,.132,OAK[0])
    m.tablet(.019,y,.89,.389,1.622,.102,OAK[1])
    for j,(a,b) in enumerate(bond(rng,y-.592,y+.592,7,.16)):
        m.tablet(-.002,(a+b)*.5,1.026,.053,b-a-.008,rng.uniform(1.254,1.292),
                 SAWN if j==4 else rng.choice(OAK),.007)
        for z in (1.189,2.136):
            nail(m,.071,(a+b)*.5,z+rng.uniform(-.017,.017))
    for z in (1.189,2.136):
        m.tablet(.046,y,z-.052,.047,1.193,.104,OAK[2],.008)
    # A crooked diagonal stiffener, secured beside a rag-stopped draught.
    m.loft([[ (x,y+u+t,z) for x,t in ((.016,-.071),(.073,-.071),(.073,.071),(.016,.071))]
            for u,z in ((.434,1.222),(-.451,2.106))],OAK[1])
    for t in (.11,.5,.886):
        nail(m,.075,y+.434-.885*t,1.222+.884*t)
    for j in range(6):
        m.tube([(.03+.012*sin(5*t+j),y-.542+.049*t+.018*sin(13*t+j),
                 1.915-t*(.132+.039*j)) for t in (0,.2,.4,.55,.77,1)],
               [.012,.018,.015,.021,.014,.006],"36_111_91_69",5)


def front(m,rng):
    def wall(y,v,z,t):
        m.tablet(-.176,(y+v)/2,z,.357,v-y+.012,t-z,LIME,.006)
    a=-3.39
    for y in (-1.4,1.389):
        wall(a,y-.611,-.11,3.21)
        wall(y-.611,y+.611,-.11,.975)
        wall(y-.611,y+.611,2.354,3.21)
        a=y+.611
    wall(a,3.39,-.11,3.21)
    casement(m,rng,-1.4)
    shutter(m,rng,1.389)
    for y in (-3.198,.01,3.198):
        m.tablet(.037,y,0,.196,.173,3.116,TAR)
        for z in (.156,2.767,2.882):
            nail(m,.137,y,z,.017)
    for z,h in ((.069,.154),(2.729,.19)):
        m.tablet(.026,0,z,.177,6.747,h,OAK[2])


def build():
    models={}
    for name,draw,seed in (("ValeGarretStair",stair,7637),
                           ("ValeGarretDeck",deck,2178),
                           ("ValeGarretFront",front,3192)):
        m=Carving()
        draw(m,Random(seed))
        models[name]=[m.finish(name)]
    return models
