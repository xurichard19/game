"""A delivery left by the stone drain. Dimensions in metres."""
from math import cos, sin, sqrt, tau
from random import Random
from mathutils import Vector
from Keep import circle

STAVES = ("33_99_77_55","33_120_92_66","33_111_84_59","33_97_76_58","33_126_100_73")
IRON = "34_68_63_57"
HEMP = "36_154_128_87"
FLAX = "36_147_131_102"


def cask(m, x, y):
    rng=Random(739)
    def point(a,h,offset=0):
        r=.332-.055*((h-.43)/.43)**2+offset
        return (x+r*cos(a),y+r*sin(a),h)

    # Individual staves taper into the chime. The last two rows break
    # the sharp edge and give the end grain a little unevenness.
    for a in circle(20):
        b=a+tau/20
        rise=rng.uniform(-.003,.003)
        lip=rng.uniform(-.0015,.0015)
        profile=((a+.003,-.032),(a+.003,-.006),(a+.019,0),(a+.144,.002),
                 (b-.019,0),(b-.003,-.006),(b-.003,-.032))
        m.loft([[point(t,h,d+lip-inset) for t,d in profile] for h,inset in
                ((0,.003),(.01,0),(.127,0),(.269,0),(.43,0),(.579,0),(.723,0),
                 (.844,0),(.854+rise,0),(.86+rise,.005))],rng.choice(STAVES))
    # Clip head boards to the groove cut just inside the rim.
    for j in range(-3,4):
        lo,hi=.073*j-.0358,.073*j+.0358
        line=[lo+(hi-lo)*i/5 for i in range(6)]
        rim=[(s*sqrt(.26**2-v*v),v) for s in (-1,1) for v in line[::s]]
        m.loft([[(x+u,y+v*k,z) for u,v in rim] for z,k in
                ((.811,1.),(.83,1.),(.833,.995))],rng.choice(STAVES))
    # Each iron hoop is lapped over itself and peened at the join.
    for h,join in ((.054,.31),(.233,-.52),(.619,.62),(.802,-.18)):
        def band(a,z,r):
            return point(a,z+h+.0017*sin(4*a+h*11),r)
        profile=[(-.024,-.009),(-.024,.004),(-.021,.008),
                 (.021,.008),(.024,.004),(.024,-.009)]
        m.loft([[band(a,z,r) for z,r in profile] for a in circle(52)],IRON,True)
        m.loft([[band(join+.056*i,z,r+.003) for z,r in profile]
                for i in range(-3,4)],"34_83_78_68")
        for a in (join-.098,join+.098):
            m.tube([band(a,0,d) for d in (.007,.012,.015,.017)],
                   [.012,.012,.009,.004],"34_104_98_87",8,axis=(0,0,1))


def rope(m,x,y):
    # Lay the hawser on the lid from the inside out. Let it ride over the
    # raised lip, then rest against the broadest part of the cask.
    line=[]
    for i in range(301):
        turns=(i-300)/80
        a=turns*tau-.59
        r=.211+.033*turns+.005*sin(3*a)+.004*cos(2*a+turns)
        line.append((r*cos(a),.975*r*sin(a),.848+.001*sin(4*a+.9)))
    line.extend(((.192,-.101,.849),(.207,-.081,.854),(.222,-.062,.862),
                 (.241,-.044,.87),(.259,-.026,.876),(.275,-.013,.875),
                 (.287,-.004,.866),(.296,.002,.852),(.303,.006,.836),
                 (.311,.009,.817),(.316,.011,.8),(.32,.013,.781)))
    for i in range(1,29):
        t=i/28
        line.append((.32+.064*t-.034*t*t,.013+.028*t+.002*sin(t*5),.781-.307*t))

    # Sweep a three-lobed profile, transporting its frame around the bend
    # so the strands stay continuous from the interior to the whipped end.
    points=[Vector((x+dx,y+dy,h)) for dx,dy,h in line]
    axis=Vector((0,0,1))
    twist=0.
    rings=[]
    for i,p in enumerate(points):
        before=points[max(0,i-1)]
        tangent=(points[min(len(points)-1,i+1)]-before).normalized()
        side=tangent.cross(axis).normalized()
        axis=side.cross(tangent)
        twist+=(p-before).length*tau/.134
        ring=[]
        for a in circle(9):
            radius=.0134+.0025*cos(3*a)
            u=axis*cos(a+twist)+side*sin(a+twist)
            ring.append(tuple(p+u*radius))
        rings.append(ring)
    m.loft(rings,HEMP)
    for i in range(6):
        p=points[-1].lerp(points[-5],.29+.085*i)
        m.tube([(p.x+.015*cos(a),p.y+.015*sin(a),p.z+.001*sin(a))
                for a in circle(14)],.0022,"36_86_71_46",5,True,(0,0,1))


def sack(m,x,y):
    # The weight spreads against the flags. Long creases converge on the
    # drawcord, with smaller compression folds above the foot of the sack.
    def cloth(a,h,r,offset=0.):
        t=h/.4
        neck=min(1.,max(0.,(h-.19)*5.8))
        fold=sin(8*a+1.3*sin(3*a)+t*2.)+.42*sin(13*a-.7*t)
        weight=.013*sin(3*a+t*4.)+.006*cos(5*a-t)
        bulge=.008*cos(71*h+2.3*sin(a*3)+t*3.)*(1.-neck)
        rr=r+offset+weight*(1.-neck)+bulge+(.004+.009*neck)*fold*min(1.,r/.09)
        lip=max(0.,(h-.405)/.061)
        z=h+min(1.,h*10.)*(1.-neck)*.012*sin(3*a+8*t)+lip*.013*sin(4*a)
        return (x-.049*t*t+rr*cos(a),y+.022*t+.925*rr*sin(a),z)

    profile=((.002,.136),(.009,.171),(.021,.193),(.042,.205),(.054,.197),
             (.071,.203),(.093,.205),(.119,.206),(.14,.201),(.166,.203),
             (.197,.195),(.227,.188),(.258,.176),(.287,.161),(.315,.14),
             (.342,.115),(.361,.091),(.375,.065),(.385,.049),(.393,.044),
             (.403,.044),(.411,.054),(.425,.069),(.45,.081),(.466,.084),
             (.465,.079),(.45,.076),(.425,.064),(.409,.046),(.4,.023))
    m.loft([[cloth(a,h,r) for a in circle(48)] for h,r in profile],FLAX)
    # A double welt runs up the exposed seam. Short hand stitches pull
    # the two edges together, following the bulges in the stuffed fabric.
    def seam(h,r,shift=0.):
        return cloth(-.133+.08*sin(13*h)+shift/r,h,r,.0025)
    for side in (-1,1):
        m.tube([seam(h,r,.004*side) for h,r in profile[1:18]],.0035,
               "36_124_105_76",6,axis=(0,1,0))
    for h,r in profile[2:17]:
        u,v,w=seam(h,r)
        m.tube([(u,v-.008,w+.003),(u+.006,v,w),(u,v+.008,w-.003)],
               .0016,"36_174_153_108",5,axis=(0,0,1))

    # Three tight turns of cord, a knot and two cut ends over one shoulder.
    for i in range(3):
        loop=[(x-.048+.048*cos(a),y+.022+.045*sin(a),.389+.007*i+.002*cos(a))
              for a in circle(28)]
        m.tube(loop,.0048,HEMP,7,True,(0,0,1))
    m.tube([(x-.007+.01*cos(a),y+.042+.006*cos(a),.397+.009*sin(a))
            for a in circle(14)],.006,HEMP,6,True,(0,1,0))
    for s in (-1,1):
        tail=[(x-.006,y+.043,.397),(x+.01,y+.055,.386),
              (x+.037,y+.067+.013*s,.36),(x+.063,y+.079+.025*s,.328),
              (x+.083,y+.082+.034*s,.302+.013*s)]
        m.tube(tail,[.004,.005,.004,.004,.005],HEMP,7,axis=(0,1,0))


def stores(m):
    x,y=.559,-4.415
    cask(m,x,y)
    rope(m,x,y)
    sack(m,.698,-3.806)
