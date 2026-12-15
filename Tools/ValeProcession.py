"""St Orra's. Flagstones, the processional carpet and the compass inlays.
Local +X runs east from the west door. All heights relative to the nave floor.
"""
from math import sin, cos, tau
from random import Random

from Keep import Carving

GOLD = '34_174_131_67'
OLD = '34_127_92_44'
SLATE = '55_58_61_66'
IVORY = '55_166_156_132'


def pavement():
    rng = Random(1681)
    m = Carving()
    m.tablet(4., 3., -.115, 8., 6., .077, '54_48_45_42')
    # Vary the bond but keep an unbroken stone at every module boundary.
    for row in range(8):
        n = rng.choice((7, 8, 9))
        ends = [0.] + [i*8/n+rng.uniform(-.21,.21) for i in range(1,n)] + [8.]
        for lo,hi in zip(ends,ends[1:]):
            gap = rng.uniform(.004,.012)
            w = rng.randrange(103,137)
            m.tablet(.5*(lo+hi),.75*row+.375,-.068,hi-lo-gap,.75-gap,
                     rng.uniform(.061,.068),f'55_{w+3}_{w+1}_{w}',rng.uniform(.006,.017))
    return m


def strip(m, path, width, z, paint, closed=False):
    rings=[]
    for i,(x,y) in enumerate(path):
        a,b=path[i-1 if i or closed else 0]
        c,d=path[(i+1)%len(path) if closed else min(i+1,len(path)-1)]
        scale=width*.5/max(.00001, ((d-b)**2+(c-a)**2)**.5)
        dx,dy=(d-b)*scale,(a-c)*scale
        rings.append([(x+u*dx,y+u*dy,h) for u,h in ((1,z-.004),(-1,z-.004),(-1,z),(1,z))])
    m.loft(rings,paint,closed)


def compass():
    m=Carving()
    def arc(r,n=128):
        return [(r*cos(tau*i/n),r*sin(tau*i/n)) for i in range(n)]
    m.turn(0,0,-.018,[(0.,3.12),(.023,3.12),(.027,3.11)],SLATE,128)
    for r,w in ((.40,.018),(.48,.035),(1.7,.03),(2.38,.012),(2.48,.058),(2.88,.016),(3.04,.046)):
        strip(m,arc(r),w,.015,GOLD,True)
    for i in range(16):
        a=tau*i/16
        def radial(r,off=0.):
            return (r*cos(a)-off*sin(a),r*sin(a)+off*cos(a))
        R=2.31 if i%2==0 else 1.68
        for s in (-1,1):
            v=[radial(.52),radial(.94,s*.163),radial(R)]
            m.loft([[(x,y,z) for x,y in v] for z in (.006,.012)],IVORY if s==1 else OLD)
        filigree=[radial(1.47-.87*cos(t),.35*sin(t)*(.8-.22*cos(t)))
                  for t in (tau*j/30 for j in range(30))]
        strip(m,filigree,.017,.017,OLD,True)
        for j in range(6):
            t=a+tau*j/96
            strip(m,[(r*cos(t),r*sin(t)) for r in (2.57,2.81 if not j else 2.66)],
                  .04 if not j else .018,.015,IVORY if not j else OLD)
    # A thin crescent formed by two eccentric discs, repeated on the tomb.
    m.turn(0,0,.008,[(0.,.35),(.008,.35)],GOLD,48)
    m.turn(.067,0,.016,[(0.,.312),(.006,.31)],SLATE,48)
    return m


def runner():
    m=Carving()
    rng=Random(362)
    yarn='56_112_30_35'
    thread='56_181_132_70'
    # One four-metre repeat. Subtle rumpling towards the selvage.
    bands=[(-1.74,yarn),(-1.7,thread),(-1.683,yarn),(-1.64,thread),
           (-1.62,yarn),(-1.46,thread),(-1.426,yarn),(-1.4,thread),
           (-1.39,yarn),(0.,yarn)]
    bands+= [(-a,bands[j-1][1]) for j,(a,_) in reversed(list(enumerate(bands[:-1])))]
    n=len(bands)
    for i in range(41):
        x=i*.1
        ripple=sin(tau*x/8)**2
        for y,_ in bands:
            v=abs(y)/1.74
            m.p.append((x,y+.008*sin(6*x)*ripple+rng.uniform(-.001,.001)*ripple,
                        .011+v**5*ripple*(.009+.005*sin(x*16+2*y))))
        if i:
            for j in range(n-1):
                k=(i-1)*n+j
                m.face((k,k+n,k+n+1,k+1),bands[j][1])
    # Flat woven braid between the gilt borders.
    for side in (-1,1):
        for j in range(10):
            x=.4*j+.2
            strip(m,[(x+dx,side*(1.54+dy)) for dx,dy in
                     ((-.18,0),(0,-.063),(.18,0),(0,.063))],.012,.025,thread,True)
    return m


def border():
    m=Carving()
    for side in (-1,1):
        for y,w,z,mat in [(2.2,.52,.004,SLATE),(2.39,.024,.009,OLD),
                          (2.02,.02,.009,GOLD),(2.45,.037,.009,IVORY)]:
            m.tablet(4.,side*y,z-.022,7.995,w,.022,mat,.003)
        for j in range(16):
            x=.25+.5*j
            strip(m,[(x+.24*cos(a),side*(2.2+.127*sin(a))) for a in (0,tau/4,tau/2,3*tau/4)],
                  .019,.009,OLD,True)
    return m


def build():
    return {name:[fn().finish(name)] for name,fn in (
        ('ValeOrraFlags',pavement),('ValeOrraCompass',compass),
        ('ValeOrraRunner',runner),('ValeOrraBorder',border))}
