"""Secondary carving for the Black Keep. Dimensions are in metres.

Finish codes match the corresponding aged wood, brass, cloth and stone.
Use separate streams so the condition of an object never moves its fittings.
"""
from math import cos,sin,tau,pi
from random import Random
from Keep import circle
from ValeCathedral import place

WAX = ('53_184_153_95','53_201_172_112','53_222_197_137')
OAK = ('33_53_34_16','33_87_49_30','33_143_92_52','33_162_110_67')
DROSS = ('54_62_53_42','54_84_78_66','54_125_115_94')
HIDE='64_99_56_31'
BRASS='59_156_116_64'
IRON='34_55_45_37'
CORD='56_159_129_89'


def drop(m,x,y,z,r,w,h,dye,rng):
    # Tallow, sealing wax and small beads of liquid gather at a low rim.
    edge=[(r*cos(a)*rng.uniform(.87,1.09),w*sin(a)*rng.uniform(.85,1.12)) for a in circle(13)]
    m.loft([[(x+u*k,y+v*k,z+b*h) for u,v in edge]
            for k,b in ((.92,-.16),(1.,.31),(.73,.89),(.31,1.))],dye)


def tallow(m,x,y,z,r,rng):
    drop(m,x,y,z,r,r*.83,.011,rng.choice(WAX),rng)
    for j in range(13):
        angle=rng.uniform(0,tau)
        d=r*rng.uniform(.46,1.56)
        b=rng.uniform(.009,.041)
        drop(m,x+cos(angle)*d,y+sin(angle)*d*.77,z+.001,b,b*.72,b*.32,rng.choice(WAX),rng)


def checking(m,x,y,z,span,count,rng):
    # Small cuts run with the board. A darker nick has a pale raised fibre.
    for _ in range(count):
        u=x+span*rng.uniform(-.87,.87)
        v=y+rng.uniform(-.029,.029)
        w=rng.uniform(.022,.142)
        slant=rng.uniform(-.008,.008)
        r=rng.uniform(.0014,.0032)
        for side,dye in ((0,rng.choice(OAK[:2])),(r*1.56,rng.choice(OAK[2:]))):
            m.tube([(u-w,v+side,z),(u,v+side+slant,z+.0005),(u+w*.57,v+side+slant*1.3,z)],
                   [.00061,r,.00065],dye,4,axis=(0,0,1))


def cup_ring(m,x,y,z,r,rng):
    for j in range(6):
        a=rng.uniform(0,tau)
        size=r*rng.uniform(.88,1.08)
        length=rng.uniform(.65,1.8)
        m.tube([(x+size*cos(a+i*length/8),y+.96*size*sin(a+i*length/8),z+.001)
                for i in range(9)],[.00084]+[rng.uniform(.0011,.0037) for _ in range(7)]+[.00084],
               rng.choice(OAK[:2]),4,axis=(0,0,1))


def repair(m,x,y,z,rng):
    # A recessed butterfly key spanning a split board, with two small pins.
    with place(m,x,y,z,angle=rng.uniform(-.11,.11)):
        m.loft([[(a,b,c) for a,c in ((-w,-.006),(w,-.006),(w,.0014),(-w,.0014))]
                for b,w in ((-.081,.064),(-.005,.023),(.006,.024),(.081,.065))],OAK[1])
        for s in (-1,1):
            m.turn(0,s*.051,.001,[(0,.009),(.002,.007)],BRASS,9)


def dining(m,late):
    rng=Random(498+19*late)
    for s in (-1,1):
        for i in range(6):
            x=.887*i-2.25+rng.uniform(-.12,.12)
            checking(m,x,.681*s,.8422,.36,10,rng)
            checking(m,x,1.072*s,.4621,.33,6,rng)
        cup_ring(m,rng.uniform(-1.7,1.74),s*.349,.842,.061,rng)
        cup_ring(m,rng.uniform(-1.7,1.74),s*.591,.842,.079,rng)
        repair(m,-2.75*s if late else 2.74*s,.544*s,.842,rng)
    # A crescent of bread crumbs, a cracked nutshell and the edge of a wine
    # stain. Avoid a puddle cut through the centre of a plate.
    for x,s in ((-.567,1.),(1.715,-1.),(-1.76,-1.)):
        for _ in range(19):
            r=rng.uniform(.0027,.014)
            m.turn(x+rng.gauss(.0,.097),s*rng.uniform(.314,.694),.8418,
                   [(0,r),(.67*r,.78*r),(1.3*r,.19*r)],rng.choice(('71_190_134_74','71_224_185_116','71_134_79_38')),5)
    for i in range(10):
        r=rng.uniform(.004,.019)
        drop(m,-.54+rng.uniform(-.089,.08),rng.uniform(-.624,-.48),.8423,r*1.26,r,.0021,'62_68_26_17',rng)
    with place(m,1.648 if late else -1.712,.616,.842,angle=-.27):
        for j in range(2):
            with place(m,j*.057,.009*j,.002,angle=.56*j):
                m.turn(0,0,0,[(0,.012),(.019,.024),(.017,.018),(.008,.011)],'65_113_61_34',9)
    # Wax caught below the head of the candlestick.
    tallow(m,-1.21 if late else 1.14,.123,.85,.067,rng)


def floor_edge(m,x,y,z,rng):
    # Tiny shards from an earthenware cup. The foot ring has broken off.
    with place(m,x,y,z):
        for i in range(6):
            R=rng.uniform(.033,.094)
            a=rng.uniform(0,tau)
            with place(m,rng.gauss(0,.103),rng.gauss(0,.074),0,angle=a):
                m.loft([[(R*sin(t),R*cos(t)+b,c+.011*(1.-cos(t))) for b,c in
                         ((0,-.001),(.019,.001),(.016,.007),(.004,.009))]
                        for t in (-.79,-.36,.18,.46,.714)],rng.choice(('62_125_62_40','62_141_82_47','62_72_95_77')))


def stair(m):
    rng=Random(9067)
    # Some repairs cover several inches of rail. The wraps advance along
    # its slope, with cut ends disappearing under the binding.
    for x,side in ((7.51,-1),(19.28,-1),(11.65,1),(22.03,1)):
        origin=(x,side*2.426,1.02+.5*(x-6.))
        count=rng.randrange(9,16)
        for j in range(count):
            def turn(a):
                h=.0214*(j+a/tau)
                r=.071+.0017*sin(a*2.33+j)
                return (origin[0]+.8944*h-.4472*r*sin(a),origin[1]+r*cos(a),
                        origin[2]+.4472*h+.8944*r*sin(a))
            m.tube([turn(tau*i/15) for i in range(16)],.0109,HIDE if j%5 else OAK[2],6,axis=(1,0,.5))
    for i in range(54):
        x=6.+(i+.5)/3.
        z=(i+.5)/6.
        s=1 if rng.random()>.5 else -1
        if i in (6,34,48):
            floor_edge(m,x,s*2.41,z,rng)
        for j in range(rng.randint(3,10)):
            v=rng.uniform(2.08,2.74)*s
            u=x+rng.uniform(-.093,.121)
            r=rng.uniform(.005,.036)
            m.turn(u,v,z-.006,[(0,r),(.009,r*.86),(.008+r*.31,r*.41)],rng.choice(DROSS),5)


def runner(m):
    rng=Random(719108)
    # The original weft survives as uneven tufts at both selvages.
    for s in (-1,1):
        for x in (.68,1.97,3.47,4.74,5.57):
            use=rng.randint(5,14)
            for i in range(use):
                u=x+.009*i+rng.uniform(-.004,.004)
                v=1.8+rng.uniform(.021,.091)
                m.tube([(u,s*1.76,.017),(u+.007,s*1.794,.014),
                        (u+rng.uniform(-.019,.018),s*v,.006)],
                       [.0039,.0029,.0014],rng.choice(('56_73_26_29','56_103_43_27',CORD)),4,axis=(0,0,1))
        # A cross-stitched darn at a failing seam.
        with place(m,2.161 if s>0 else 5.18,1.592*s,.024,angle=s*.17):
            for j in range(11):
                u=.018*j
                v=rng.uniform(.024,.042)
                m.tube([(u-.009,-v,-.009),(u-.004,-v,.001),(u+.008,.0,.004),(u+.011,v,-.008)],
                       .0037,'56_139_92_48',5,axis=(1,0,0))


def tower(m,index):
    rng=Random(6979+35*index)
    if index not in (1,4):
        with place(m,0,1.57,.938):
            tallow(m,-1.036,.337,0,.108,rng)
            tallow(m,1.036,.337,0,.129,rng)
            for j in range(4):
                checking(m,rng.uniform(-.81,.81),-.436,.0005,.21,9,rng)
            repair(m,-.987,-.32,0,rng)
            for j in range(3):
                cup_ring(m,rng.uniform(-.82,.81),rng.uniform(-.38,.29),.0001,rng.uniform(.047,.098),rng)
            for s in (-1,1):
                for i in range(4):
                    u=s*(1.02+.03*i)
                    m.tube([(u,.362,.005),(u,.49,.012),(u,.516,-.028),
                            (u+.006,.52,rng.uniform(-.167,-.078))],
                           [.012,.013,.009,.0038],rng.choice(WAX),7,axis=(1,0,0))
    if index in (0,2,5):floor_edge(m,-2.76,-.68,.005,rng)
    if index in (3,4,7):
        for j in range(8):
            tallow(m,rng.choice((-1,1))*rng.uniform(1.32,1.84),rng.uniform(.68,2.26),.005,.069,rng)
    if index==4:
        for j in range(4):
            x,y=1.47+.32*(j//2),1.36+.33*(j%2)
            for i in range(6):
                m.turn(x,y,i*.023,[(0,.136),(.014,.144),(.024,.136)],
                       ('56_73_26_29',CORD,'56_62_77_65','56_123_76_21')[j],21)
            m.turn(x,y,.015,[(0,.044),(.155,.041)],OAK[0],13)
