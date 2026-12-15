"""Wrought stair rail and bound oak piles below Market Bridge, in metres."""
from math import cos, sin, tau
from random import Random
from Keep import Carving, circle


IRON = "34_72_68_62"
POLISHED = "34_108_105_101"
SCALE = "34_45_43_41"
RUST = "34_86_67_55"
HEMP = "36_119_98_74"


def post(m, x):
    # A cast lead socket sinks through the irregular upper face of the coping.
    m.turn(x,0.,-.035,[(0.,.049),(.034,.061),(.038,.061),(.044,.051)],SCALE,14)
    plate = [(.129,0.),(.077,.052),(0.,.063),(-.077,.052),
             (-.129,0.),(-.077,-.052),(0.,-.063),(.077,-.052)]
    m.loft([[(x+a*r,b*r,z) for a,b in plate]
            for z,r in ((-.016,.95),(.009,1.),(.015,.95))],IRON)
    for side in (-1,1):
        m.turn(x+.084*side,0.,.012,
               [(0.,.011),(.005,.014),(.011,.009),(.014,.004)],POLISHED,8)
    m.turn(x,0.,.01,[(0.,.049),(.012,.051),(.018,.046),(.026,.038),
                    (.036,.037),(.042,.029),(.062,.023),(.068,.026),
                    (.076,.025),(.081,.02)],IRON,14)
    # A half twist in the square bar catches a fine line of reflected sky.
    rings = []
    for i in range(13):
        f = i/12.
        a = tau*.5*f*f*(3.-2.*f)
        r = .0187-.0036*sin(f*tau*.5)
        rings.append([(x+r*(u*cos(a)-v*sin(a)),r*(u*sin(a)+v*cos(a)),.081+.177*f)
                      for u,v in ((1,.72),(.72,1),(-.72,1),(-1,.72),(-1,-.72),
                                  (-.72,-1),(.72,-1),(1,-.72))])
    m.loft(rings,IRON)
    m.turn(x,0.,.239,[(0.,.019),(.003,.025),(.013,.025),(.016,.022),
                       (.026,.024),(.047,.034),(.053,.039),(.064,.036)],IRON,12)
    for z in (.063,.248):
        m.turn(x,0.,z,[(0.,.026),(.002,.027),(.005,.027),(.007,.025)],POLISHED,12)
    for side in (-1,1):
        # Hammered scrolls brace the grip. Thorns turn back into the scroll,
        # keeping both the grasping surface and the walking side clear.
        curve = ((.014,.103),(.048,.137),(.091,.186),(.14,.23),(.19,.267),
                 (.243,.29),(.293,.299),(.339,.302))
        m.tube([(x+side*d,0.,z) for d,z in curve],
               [.013,.011,.009,.009,.009,.009,.012,.015],IRON,8,axis=(0,1,0))
        curl = ((.081,.177),(.096,.212),(.094,.239),(.082,.258),(.065,.267),
                (.05,.266),(.04,.258),(.036,.247),(.042,.235),(.056,.231))
        m.tube([(x+side*d,0.,z) for d,z in curl],
               [.008,.007,.007,.006,.006,.005,.005,.005,.005,.002],IRON,7,axis=(0,1,0))
        leaf = ((.132,.223,.006),(.161,.234,.009),(.194,.239,.016),
                (.226,.24,.012),(.258,.235,.005),(.27,.227,.001))
        m.loft([[(x+side*d,w*y,z+w*u) for y,u in
                 ((.46,0.),(.11,1.),(-.12,1.),(-.46,0.),(-.1,-1.),(.1,-1.))]
                for d,z,w in leaf],IRON)


def rail(m):
    # An almost flat underside and rounded crown. The highest burnished strip
    # continues through each join even on a long pitched flight.
    rings = []
    for i in range(17):
        x = 3.*(i/16.-.5)
        rings.append([(x,.032*cos(a),.324+.026*sin(a)+.0012*sin(i*tau/8))
                      for a in circle(18)])
    m.loft(rings,IRON)
    for x in (-.75,.75):
        post(m,x)
        # Sleeves peened around the two supports.
        m.loft([[(x+d,.032*r*cos(a),.324+.026*r*sin(a)) for a in circle(16)]
                for d,r in ((-.039,.97),(-.034,1.19),(-.028,1.22),(-.022,1.14),
                            (.022,1.14),(.028,1.22),(.034,1.19),(.039,.97))],SCALE)
        for side in (-1,1):
            m.tube([(x,side*d,.324) for d in (.031,.037,.041,.043)],
                   [.011,.011,.009,.004],POLISHED,9,axis=(0,0,1))
    for i in range(16):
        for j in range(3,6):
            m.paint[i*18+j] = m.materials.index(POLISHED)


def pile(m, rng, x, y, h, tint):
    # Rough-hewn oak, darker near the waterline. A split at the head
    # penetrates through the last three rings of end grain.
    angles = circle(28)
    radii = [.214+rng.uniform(-.008,.006) for _ in angles]
    split = rng.randrange(28)
    def point(i,z,offset,check=0.):
        a = angles[i]
        r = radii[i]+offset+.004*cos(3.*a+z)+.003*sin(7.*a-2.*z)
        if i == split:
            r -= check
        return x+r*cos(a), y+r*sin(a), z
    rings = []
    for z,r in ((0.,.024),(.201,.015),(.335,.012),(.644,.007),
                (1.56,.004),(2.45,.001),(h-.51,.001),(h-.16,0.)):
        rings.append([point(i,z,r,.017 if z>h-.3 else .0) for i in range(28)])
    lip = [rng.uniform(-.022,0.) for _ in angles]
    lip[(split+1)%28] = -.058
    for drop, r, split_depth in ((.025,.0,.043),(.006,-.009,.058),(.0,-.028,.073)):
        rings.append([point(i,h+lip[i]-drop,r,split_depth) for i in range(28)])
    first = len(m.faces)
    m.loft(rings,tint)
    m.faces.pop()
    m.paint.pop()
    center = len(m.p)
    m.p.append((x-.01,y+.016,h-.017))
    last = center-28
    for i in range(28):
        m.face((last+i,last+(i+1)%28,center),"33_111_87_63")
    for mat, count in (("33_63_56_47",84), ("33_42_41_37",56)):
        if mat not in m.materials:
            m.materials.append(mat)
        m.paint[first:first+count] = [m.materials.index(mat)]*count
    for i in rng.sample(range(28),9):
        length = rng.uniform(.16,.81)
        line = [point(i,h-.033-length*f,.002-.004*f)
                for f in (0.,.26,.45,.82,1.)]
        m.tube(line,[.006,.005,.004,.002,.001],"33_32_27_22",5)
    # Forged binding, crimped at the edges, with a short riveted overlap.
    def band(a, z, r):
        return x+r*cos(a), y+r*sin(a), h-.246+z+.004*cos(3*a)
    section = [(-.049,.202),(-.049,.223),(-.044,.228),
               (.044,.228),(.049,.223),(.049,.202)]
    m.loft([[band(a,z,r) for z,r in section] for a in angles],RUST,True)
    join = rng.uniform(-1.,1.)
    m.loft([[band(join+i*.081,z,r+.006) for z,r in section] for i in range(-3,4)],IRON)
    for a in (join-.144,join+.144):
        m.tube([band(a,0.,r) for r in (.231,.24,.246,.248)],
               [.014,.015,.011,.005],POLISHED,8,axis=(0,0,1))


def binding(m, centres, h, turns, radius):
    # Straight tangents bridge the gaps between stakes. The rope's lobed
    # section twists around its axis as it passes over the rough timber.
    path = []
    for (x,y), angle in zip(centres,circle(3)):
        for j in range(15):
            a = angle + (j/14.-.5)*tau/3
            path.append((x+radius*cos(a),y+radius*sin(a),a))
        for j in range(1,11):
            d = .26*3**.5*j/11.
            path.append((x+radius*cos(a)-d*sin(a),y+radius*sin(a)+d*cos(a),a))
    rings = []
    twist = 0.
    for j in range(turns*len(path)+1):
        x,y,a = path[j%len(path)]
        z = h+.054*j/len(path)+.012*sin(j*tau/len(path))
        if j:
            twist += ((x-px)**2+(y-py)**2)**.5*tau/.324
        ring = []
        for t in circle(9):
            r = .026+.004*cos(t*3)
            u = r*cos(t+twist)
            ring.append((x+u*cos(a),y+u*sin(a),z+r*sin(t+twist)))
        rings.append(ring)
        px,py = x,y
    m.loft(rings,HEMP)


def mooring(m):
    rng = Random(3320)
    centres = [(.26*cos(a),.26*sin(a)) for a in circle(3)]
    for (x,y),h,oak in zip(centres,(4.,3.51,3.73),("33_88_69_49","33_83_64_48","33_97_78_56")):
        pile(m,rng,x,y,h,oak)
    binding(m,centres,.52,3,.247)
    binding(m,centres,2.48,4,.237)
    # A dock ring hangs below its staple on the river side.
    m.tablet(.472,0.,2.97,.029,.18,.298,RUST,.014)
    for z in (3.,3.234):
        m.tube([(d,0.,z) for d in (.478,.493,.5,.504)],
               [.02,.021,.016,.006],IRON,9,axis=(0,0,1))
    staple = ((.47,3.168),(.537,3.168),(.556,3.163),(.571,3.148),(.577,3.126),
              (.571,3.104),(.556,3.089),(.537,3.084),(.47,3.084))
    m.tube([(x,0.,z) for x,z in staple],.019,IRON,10,axis=(0,1,0))
    m.tube([(.526+.022*sin(a),.154*cos(a),2.965+.157*sin(a)) for a in circle(42)],
           .0195,POLISHED,10,True,axis=(1,0,0))


def build():
    result = {}
    for name,make in (("ValeRail",rail),("ValeMooring",mooring)):
        m = Carving()
        make(m)
        result[name] = [m.finish(name)]
    return result
