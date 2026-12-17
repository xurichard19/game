"""The quarry's three landmarks. Local -X faces the approaching player.

The bell hangs from the centre of its sounding lip. The hoist and chapel
have their origins on the walking surface. All dimensions are in metres.
"""
from bisect import bisect_right
from math import cos, exp, pi, sin, tau
from random import Random

from mathutils import Vector as V
from Keep import Carving, circle, pointed
from ValeCathedral import hood, place, relief
from ValeCliffWork import beam
from ValeGaol import IRON, SCALE, RUST, EDGE, OAK, RIB, WALL, BLOCK, SLATE
from ValeRites import candle, WAX


COPPER = '59_125_95_58'
BRONZE = '59_159_114_63'
HONEY = '59_203_152_86'
PATINA = '59_72_108_93'
BLACK = '34_43_38_33'
SPLIT = '33_50_34_25'
HEMP = '56_148_119_79'
TAR = '56_84_64_41'
SISAL = '56_184_152_104'
Z = V((0, 0, 1))
Y = V((0, 1, 0))


def interpolate(profile, z):
    i = max(1, min(len(profile)-1, bisect_right(profile, (z, 1.e6))))
    (a, r), (b, s) = profile[i-1:i+1]
    return r+(s-r)*(min(b, max(a, z))-a)/(b-a)


def rivet(m, p, d, r, dye=EDGE):
    p, d = V(p), V(d)
    m.tube([p+d*r*u for u in (-.37, .19, .53, .64)],
           [r*b for b in (1., 1., .81, .29)], dye, 8, axis=Z)


def strand(m, points, size, colour=HEMP, twists=8, axis=Z):
    """A laid cable. Parallel transport keeps the strands round bends."""
    pts = list(map(V, points))
    T = [(pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
         for i in range(len(pts))]
    across = T[0].cross(axis).normalized()
    run = [0.]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1]+(b-a).length)
    rails = [[], [], []]
    for p, d, l in zip(pts, T, run):
        across = (across-d*(across @ d)).normalized()
        up = d.cross(across)
        for rail, a in zip(rails, circle(3)):
            t = a + tau*twists*l/run[-1]
            rail.append(p+size*.49*(across*cos(t)+up*sin(t)))
    for path, mat in zip(rails, (colour, colour, HEMP if colour == TAR else SISAL)):
        m.tube(path, size*.54, mat, 5, axis=axis)


def links(m, start, end, n, gauge, seed):
    """Interlocked oval links with slight accumulated twist."""
    a, b = V(start), V(end)
    axis = (b-a).normalized()
    step = (b-a).length/(n-1)
    u = axis.cross(Y).normalized()
    v = axis.cross(u)
    r = Random(seed)
    for i in range(n):
        c = a.lerp(b, i/(n-1))
        tilt = i*(pi*.5+.036)+.08*sin(i*2.1)
        side = u*cos(tilt)+v*sin(tilt)
        m.tube([c+side*(gauge*2.72*cos(t))+axis*((step*.5+gauge)*sin(t))
                for t in circle(16)], gauge, r.choice((SCALE, IRON, IRON, EDGE)), 7, True,
               axis=axis.cross(side))


# The heavy sound bow, paired fillets and sunken frieze are all part of the
# casting. The underside thins towards the shoulder and closes at the crown.
OUTER = [
    (0.,2.34),(.022,2.423),(.078,2.449),(.123,2.443),(.148,2.414),
    (.173,2.351),(.221,2.302),(.26,2.302),(.273,2.311),(.307,2.299),
    (.329,2.271),(.34,2.234),(.49,2.085),(.535,2.052),(.55,2.065),
    (.573,2.062),(.588,2.039),(.6,2.),(.65,1.962),(.673,1.973),
    (.701,1.947),(.72,1.907),(.79,1.85),(.879,1.791),(.918,1.782),
    (.963,1.761),(.995,1.72),(1.05,1.69),(1.24,1.611),(1.46,1.54),
    (1.68,1.488),(1.94,1.446),(2.22,1.409),(2.46,1.389),
    (2.55,1.385),(2.563,1.423),(2.59,1.443),(2.628,1.439),
    (2.659,1.411),(2.675,1.382),(2.714,1.377),(2.725,1.398),
    (2.744,1.398),(2.756,1.376),(3.05,1.37),(3.062,1.395),
    (3.083,1.393),(3.094,1.37),(3.15,1.37),(3.173,1.409),
    (3.21,1.413),(3.236,1.399),(3.256,1.365),(3.31,1.346),
    (3.371,1.305),(3.46,1.186),(3.508,1.09),(3.526,1.098),
    (3.555,1.065),(3.561,.998),(3.628,.789),(3.676,.585),(3.705,.41)]
INNER = [
    (0.,2.265),(.022,2.217),(.095,2.153),(.238,2.041),(.389,1.923),
    (.64,1.742),(.911,1.585),(1.25,1.432),(1.73,1.332),(2.12,1.264),
    (2.52,1.236),(3.1,1.224),(3.235,1.19),(3.334,1.032),(3.425,.76),
    (3.48,.57),(3.501,.265)]
FRACTURE = [
    (0.,.312),(.14,.308),(.23,.326),(.37,.305),(.51,.37),
    (.64,.355),(.74,.41),(.79,.397),(.897,.46),(1.05,.453),
    (1.117,.409),(1.21,.425),(1.28,.358),(1.39,.362),(1.46,.324),
    (1.51,.375),(1.57,.361),(1.64,.397),(1.722,.394),(1.81,.434),
    (1.92,.476),(1.964,.461),(2.03,.51),(2.104,.506),(2.17,.53),
    (2.29,.527),(2.37,.567),(2.48,.571)]


def polar(a, z, depth=0.):
    r = interpolate(OUTER, z)+depth
    return -r*cos(a), r*sin(a), z


def casting(m):
    """A through fracture with a widening mouth and broken inner returns.

    Both faces use the same chain of heights up to the tip of the split.
    The split welds into the casting again above the waist.
    """
    end = FRACTURE[-1][0]
    cuts = sorted({z for p in (FRACTURE, OUTER) for z, _ in p if z <= end})
    n = 112
    lip = {}

    def section(z, radius, inside=False):
        split = z < end
        centre = interpolate(FRACTURE, z)
        opening = (.011+.103*(1.-z/end)**1.48) if split else 0.
        ids = []
        for i in range(n+int(split)):
            # Local deformation at the split. A narrow strip breaks away at
            # the skirt without dragging the entire ornamental field round.
            a = tau*i/n+.455
            weight = max(0., 1.-min(i,n-i)/11.)
            a += weight*(centre-.455)
            a += weight*(.5*opening*(1. if i < n/2 else -1.))
            distortion = .0031*sin(a*9.+z*.83)+.0017*cos(a*17.-z*.44)
            if split and i in (0,n):
                a += (.009 if inside else 0.)*sin(34.*z+i)
                distortion += .009*sin(z*57.+i)
            r = radius+distortion
            ids.append(len(m.p))
            m.p.append((-r*cos(a),r*sin(a),z))
        if not split:
            ids.append(ids[0])
        return ids

    def skin(ids, nxt, mat):
        for i in range(n):
            m.face((ids[i], ids[i+1], nxt[i+1], nxt[i]), mat)

    for z in cuts:
        ext = section(z, interpolate(OUTER,z))
        inner = section(z, interpolate(INNER,z), True)
        if z == 0.:
            skin(ext,inner,BRONZE)
        else:
            a, b = lip
            metal = BRONZE if z < .147 or .256 < z < .34 or .528 < z < .58 or .659 < z < .714 else COPPER
            skin(a,ext,metal)
            skin(b,inner,'59_85_65_49')
            for k in (0,-1):
                m.face((a[k],ext[k],inner[k],b[k]),'59_57_47_34')
        lip = (ext,inner)
    for z, r in OUTER:
        if z <= end:
            continue
        face = section(z,r)
        raised = abs(z-2.603)<.051 or abs(z-3.191)<.055 or .015<abs(2.90-z)-.14<.04
        skin(ext,face,HONEY if raised else COPPER)
        ext = face
    for z, r in INNER:
        if z <= end:
            continue
        face = section(z,r,True)
        skin(inner,face,'59_72_61_49')
        inner = face
    skin(ext,inner,PATINA)
    m.turn(0,0,3.426,[(0,.12),(.043,.283),(.145,.46),(.308,.594),(.345,.54)],BRONZE,40)


# Short raised blackletter inscription on the original mould. Each stroke has
# a bevelled ridge with a thin returning edge cast into the shoulder.
GLYPH = {
    'V': [[(0,1),(.45,0),(1,1)]],
    'O': [[(.5,0),(.06,.19),(.06,.81),(.5,1),(.94,.81),(.94,.19),(.5,0)]],
    'X': [[(0,1),(1,0)],[(0,0),(1,1)]],
    'I': [[(.5,0),(.5,1)],[(.17,1),(.83,1)],[(.17,0),(.83,0)]],
    'N': [[(0,0),(0,1),(1,0),(1,1)]],
    'T': [[(.5,0),(.5,1)],[(0,.87),(0,1),(1,1),(1,.87)]],
    'E': [[(1,.87),(1,1),(.09,1),(.09,0),(1,0),(1,.13)],[(0,.5),(.81,.5)]],
    'B': [[(.05,0),(.05,1),(.69,1),(.95,.87),(.94,.66),(.62,.53),
           (1,.34),(1,.14),(.67,0),(.05,0)],[(0,.53),(.62,.53)]],
    'R': [[(.05,0),(.05,1),(.67,1),(.93,.87),(.93,.67),(.62,.53),(.05,.53)],[(.46,.53),(1,0)]],
    'S': [[(.93,.83),(.61,1),(.14,.91),(.03,.72),(.24,.56),(.8,.44),
           (.96,.27),(.88,.09),(.45,0),(.02,.15)]]}


def legend(m):
    for turn in (0.,pi):
        for i, ch in enumerate('VOX IN TENEBRIS'):
            a = turn+(i-7)*.166
            if ch == ' ':
                m.tube([polar(a+.035*cos(t),2.9+.054*sin(t),.009)
                        for t in circle(4)],.016,BRONZE,5,True,axis=(-cos(a),sin(a),0.))
                continue
            for row in GLYPH[ch]:
                xyz=[polar(a+.112*(u-.5),2.802+.204*v,.007) for u,v in row]
                m.tube(xyz,.017,HONEY,6,axis=(-cos(a),sin(a),0.))
                for u,v in (row[0],row[-1]):
                    if v in (0,1):
                        m.tube([polar(a+.112*(u-.5)+d,2.802+.204*v,.008)
                                for d in (-.021,0.,.021)], [.004,.016,.005],
                               BRONZE,5,axis=(-cos(a),sin(a),0.))
        for i in range(3):
            a = turn+pi*.5+.15*(i-1)
            m.tube([polar(a+.061*cos(t),2.9+.086*sin(t),.008)
                    for t in circle(4)],.015,HONEY,6,True,axis=(-cos(a),sin(a),0.))


def tracery(m):
    """Paired cusps and dropped leaves between the founder's rings."""
    rng = Random(959)
    for j in range(16):
        a = j*tau/16.
        radial = (-cos(a),sin(a),0.)
        if j == 1:
            # The ornament on this bay fell with the broken section.
            continue
        for s in (-1,1):
            path = [(0,2.06),(.046,2.11),(.104,2.131),(.147,2.057),
                    (.162,1.978),(.114,1.89),(.085,1.914),(.067,1.975)]
            m.tube([polar(a+s*d,h,.011) for d,h in path],
                   [.024,.021,.023,.021,.022,.024,.017,.006],BRONZE,6,axis=radial)
            sweep = [(.19,2.51),(.174,2.401),(.135,2.307),(.081,2.282),(.04,2.19),(0,2.069)]
            m.tube([polar(a+s*d,h,.009) for d,h in sweep],.023,BRONZE,6,axis=radial)
            leaf = [(.005,1.97),(.036,1.91),(.063,1.82),(.041,1.71),(0,1.58)]
            m.loft([[polar(a+s*d,h,.002), polar(a+s*d*.4,h,.05),
                     polar(a-s*.004,h,.033),polar(a-s*.004,h,-.013)]
                    for d,h in leaf],HONEY if j%4 == 0 else BRONZE)
        m.tube([polar(a,h,.012) for h in (2.431,2.41,2.33,2.18,2.04,1.96)],
               [.002,.018,.055,.031,.042,.013],HONEY,7,axis=radial)
        for k in range(3):
            az = a+(k-1)*.122
            if .247 < az < .62:
                continue
            t = .62+rng.uniform(-.009,.009)
            m.tube([polar(az,t,u) for u in (-.031,.016,.035)],[.027,.026,.012],
                   BRONZE,8,axis=Z)


def bell(m):
    casting(m)
    legend(m)
    tracery(m)
    # Suspended clapper. The rounded striking mass hangs just above the lip.
    m.turn(0,0,0,[(-1.04,.123),(-.991,.159),(-.905,.115),(-.62,.09),
                 (-.49,.133),(-.42,.196),(-.334,.278),(-.19,.348),
                 (.03,.361),(.201,.292),(.34,.158),(.53,.133),
                 (2.641,.084),(2.69,.154),(2.831,.118),(3.245,.13),
                 (3.3,.19),(3.487,.167)],SCALE,28)
    for z,r in ((-.918,.148),(-.56,.128),(.449,.16),(3.288,.195)):
        m.turn(0,0,z,[(-.037,.91*r),(-.019,r),(.024,r),(.043,.89*r)],BRONZE,24)
    m.tube([(0,.099*cos(t),-1.15+.159*sin(t)) for t in circle(20)],.039,IRON,8,True)
    # Six cast canons and a cross pin seat the bell against an oak headstock.
    for a in circle(6):
        with place(m,0,0,angle=a):
            path=[(.523,0,3.67),(.571,0,3.807),(.542,0,3.968),(.467,0,4.054),
                  (.367,0,4.123),(.181,0,4.143),(.087,0,4.089),(.069,0,3.717)]
            m.tube(path,[.139,.13,.105,.119,.117,.116,.109,.099],BRONZE,10,axis=Y)
    m.tube([(0,-1.29,3.947),(0,1.29,3.947)],.102,SCALE,16)
    beam(m,(0,-3.19,4.613),(0,3.14,4.613),.773,.805,OAK[1],.057,.031)
    beam(m,(0,-2.66,5.077),(0,2.64,5.077),.619,.215,OAK[0],.025,.012)
    for side in (-1,1):
        for y in (.347,.953,1.189,2.03,2.548,2.982):
            dy = side*y
            m.tablet(0,dy,4.158,.815,.145,.904,SCALE,.019)
            for sign in (-1,1):
                for z in (4.334,4.81):
                    rivet(m,(sign*.405,dy,z),(sign,0,0),.051)
            if y in (.953,1.189):
                m.tablet(0,dy,3.815,.264,.149,.537,IRON,.028)
                rivet(m,(-.139,dy,3.959),(-1,0,0),.054,BRONZE)
        y = side*2.548
        m.tablet(0,y,5.151,.685,.318,.149,IRON,.031)
        m.tube([(0,y+.215*cos(t),5.329+.255*sin(t)) for t in circle(18)],.076,IRON,9,True)
        links(m,(0,y,5.732),(.38*side,side*2.853,20.22),32,.062,732+side)
    # A severed lifting line trails off one end. The mouth remains visible.
    for i in range(6):
        y = -1.36-.084*i
        def wrap(t):
            r = .454/max(abs(cos(t)),abs(sin(t)))
            return r*cos(t),y+.017*sin(2*t),4.613+r*sin(t)
        m.tube([wrap(t) for t in circle(24)],.045,TAR if i%2 else HEMP,6,True,axis=Y)
    strand(m,[(-.446-.09*sin(3*t),-1.788-.221*t-.021*sin(12*t),4.59-2.78*t)
              for t in (i/84 for i in range(85))],.05,TAR,12,Y)
    for i in range(7):
        m.tube([(-.464+.06*sin(i)*t,-2.002+.078*t*cos(i),1.823-t*(.183+.068*sin(i)))
                for t in (0,.46,.7,1)],[.018,.013,.009,.003],HEMP,5)


def wheel(m, y, depth, inner, outer, dye, sides=40, bevel=.008, level=1.16):
    """Hollow turning on the quarry axle, with a round-over on both edges."""
    t = depth*.5
    b = min(t*.67, (outer-inner)*.37, bevel)
    profile = [(-t,inner+b),(-t+b,inner),(t-b,inner),(t,inner+b),
               (t,outer-b),(t-b,outer),(-t+b,outer),(-t,outer-b)]
    m.loft([[(r*cos(a),y+q,level+r*sin(a)) for a in circle(sides)]
            for q,r in profile],dye,True)


def barrel(m, rng):
    """Two cheeks contain a flared oak drum. The last turn falls over the face."""
    z = 1.16
    m.tube([(0,-1.53,z),(0,1.52,z)],.112,IRON,18)
    m.tube([(0,-.752,z),(0,.752,z)],.291,SPLIT,24)
    for a in circle(22):
        b = a+.277
        m.loft([[(u*cos(t),y,z+u*sin(t)) for t,u in
                 ((a,r-.047),(a,r),(b,r),(b,r-.047))]
                for y,r in [(-.762,.326),(-.701,.319),(.693,.32),(.754,.324)]],
               rng.choice(OAK))
    for side in (-1,1):
        y = side*.763
        wheel(m,y,.093,.103,.475,rng.choice(OAK))
        wheel(m,y,.11,.449,.487,IRON)
        wheel(m,y+.054*side,.04,.127,.285,SCALE)
        for a in circle(12):
            rivet(m,(.412*cos(a),y+side*.048,z+.412*sin(a)),(0,side,0),.022,EDGE)
        y = side*1.035
        wheel(m,y,.37,.105,.168,SCALE,24)
        for s in (-1,1):
            wheel(m,y+s*.151,.041,.105,.207,EDGE,24)
        wheel(m,1.485*side,.061,.066,.149,EDGE,12)
        rivet(m,(0,side*1.52,z),(0,side,0),.091,IRON)
    # The empty end exposes the staves. The laid strands leave narrow
    # valleys at the turns, interrupted where a replait crossed the line.
    for j in range(5):
        wheel(m,.415+j*.063,.061,.321,.379,HEMP if j%2 else TAR,32,.024)
    turns = 17
    path = []
    for i in range(turns*32+1):
        t = i/(turns*32)
        a = tau*turns*t+pi
        r = .351+.004*sin(21*t)+.003*cos(63*t)
        path.append((r*cos(a),.36-1.015*t+.005*sin(a*2),z+r*sin(a)))
    strand(m,path,.034,TAR,85,Y)
    # Coil outside the left cheek. The ground line first passes beneath
    # the drum so that it rests clear of the crank and bearing frame.
    tail = []
    for j in range(35):
        t = j/34
        tail.append((-.353-.102*t*t,-.655+.049*t,z-1.091*t))
    for j in range(116):
        t = j/115
        a = pi+tau*2.88*t
        r = .193+.192*t
        tail.append((-.263+r*cos(a),-.365+.232*sin(a)-.241*(1-t)**7,
                     .038+.008*sin(a)+.043*t))
    strand(m,tail,.032,HEMP,21,Y)
    u,v,w = tail[-1]
    for _ in range(9):
        dx,dy = rng.uniform(.046,.151),rng.uniform(-.06,.093)
        m.tube([(u+dx*t,v+dy*t,max(.013,w-.069*t)) for t in (0,.4,.61,.95)],
               [.009,.008,.005,.002],rng.choice((TAR,SISAL,HEMP)),4,axis=Z)


def windlass(m):
    rng = Random(1372)
    barrel(m, rng)
    # Splayed braces are pinned to two low sleepers and packed out
    # against the uneven floor with stone and offcuts.
    for k in (-1,1):
        y = 1.035*k
        m.tablet(0,y,-.133,1.997,.433,.247,SLATE,.054)
        beam(m,(-1.029,y,.213),(1.052,y,.213),.359,.24,OAK[0],.019,.017)
        beam(m,(0,y,.245),(0,y,1.515),.341,.279,OAK[1],.027,.019)
        for side in (-1,1):
            x = .856*side
            m.tablet(x,y,.091,.126,.384,.25,IRON,.012)
            rivet(m,(x,y+k*.19,.217),(0,k,0),.033,SCALE)
            beam(m,(x,y,.263),(.109*side,y,.987),.211,.16,OAK[3],.012,.013)
            for t in (.21,.42,.78):
                rivet(m,(x*(1-t)+.109*side*t,y+.104*k,.263+.724*t),
                      (0,k,0),.026,SCALE)
        # Plated end grain, split pins and through-bolted housings.
        for h in (.39,.902,1.372):
            m.tablet(0,y,h,.367,.315,.089,IRON,.011)
            for dx in (-1,1):
                for dy in (-.077,.077):
                    rivet(m,(.182*dx,y+dy,h+.044),(dx,0,0),.018)
        for s in (-1,1):
            m.tablet(.163*s,y,1.011,.052,.304,.32,SCALE,.01)
            for dx in (-.077,.077):
                rivet(m,(.189*s,y+dx,1.221),(s,0,0),.021,BRONZE)
        for j in range(7):
            v = y+rng.uniform(-.116,.11)
            h = rng.uniform(.493,.798)
            m.tube([(-.169,v,h),(-.171,v+.005,h+.055),
                    (-.17,v+.009,min(.9,h+.125))],[.001,.005,.001],
                   rng.choice((SPLIT,OAK[3])),4,axis=Y)
    for x in (-.941,.941):
        beam(m,(x,-1.,.098),(x,1.,.098),.13,.127,OAK[1],.014)
    # Pawl and toothed iron rim on the side opposite the great handwheel.
    z = 1.16
    y = -1.33
    wheel(m,y,.099,.106,.367,SCALE)
    wheel(m,y,.135,.122,.199,OAK[1])
    for a in circle(21):
        outline = [(a,.351),(a+.012,.43),(a+.076,.429),(a+.265,.351)]
        m.loft([[(r*cos(t),b,z+r*sin(t)) for t,r in outline]
                for b in (y-.048,y+.048)],rng.choice((IRON,IRON,RUST)))
    for a in circle(7):
        rivet(m,(.281*cos(a),y-.05,z+.281*sin(a)),(0,-1,0),.023,EDGE)
    beam(m,(-.388,y,.679),(-.23,y,.923),.09,.093,IRON,.009)
    beam(m,(-.388,y,.679),(-.388,-.98,.679),.091,.091,OAK[3])
    rivet(m,(-.388,y-.044,.679),(0,-1,0),.04)
    # Separate felloes, worn handles and a pair of thin forged tyres.
    y = 1.338
    wheel(m,y,.157,.112,.223,OAK[0],16,.015)
    wheel(m,y,.177,.208,.237,IRON,20)
    for i,a in enumerate(circle(10)):
        def pt(r,h=0.,angle=a):
            return r*cos(angle),y+h,z+r*sin(angle)
        beam(m,pt(.17),pt(.666),.082,.068,rng.choice(OAK),.009)
        m.tube([pt(r) for r in (.575,.648,.711,.79,.819,.842)],
               [.052,.058,.037,.035,.052,.033],OAK[3],10,axis=Y)
        m.tube([pt(.693),pt(.721)],[.047,.045],IRON,10,axis=Y)
        arc = []
        for j in range(7):
            t = a-.31+j*.619/6
            arc.append([pt(r,h,t) for r,h in
                        ((.554,-.049),(.579,-.068),(.657,-.068),(.671,-.053),
                         (.671,.051),(.658,.066),(.566,.066),(.554,.048))])
        m.loft(arc,OAK[i%len(OAK)])
        for k in (-1,1):
            rivet(m,pt(.597,.077*k),(0,k,0),.025,EDGE)
            if i%2:
                rivet(m,pt(.174,.078*k),(0,k,0),.021,BRONZE)
    for k in (-1,1):
        wheel(m,y+k*.064,.024,.627,.671,IRON,48,.005)
    # Two iron pegs and a short chain remain jammed against the front foot.
    for x,y in ((-.857,-1.035),(-.882,.301)):
        h = .34 if y < 0 else .14
        m.turn(x,y,h-.01,[(0,.034),(.072,.035),(.088,.047),(.108,.037)],IRON,8)
    links(m,(-.846,-.84,.269),(-.817,-.505,.071),6,.011,873)
    links(m,(-.814,-.473,.048),(-.837,.297,.074),11,.011,644)


def reliquary(m):
    """The quarrymen cast a palm-sized copy before the first fracture.

    The casting is intact here. From the aisle its dark open mouth falls
    across the raised rays of a discoloured gilt nimbus.
    """
    x = .291
    y = 0.
    h = 2.014
    for offset,r,d in ((.117,.454,.026),(.107,.416,.013),(.101,.275,.017)):
        m.rosette(x+offset,y,h,r,0,BRONZE,d/r,48)
    for i,a in enumerate(circle(24)):
        u,v = cos(a),sin(a)
        def p(s,w=0.):
            return (y+u*s-v*w, h+v*s+u*w)
        r = .53 if i%3 else .583
        outline = [p(.087),p(.281,.029),p(r,.002),p(.274,-.028)]
        m.loft([[(x+d,b,z) for (b,z),d in zip(outline,offsets)]
                for offsets in ((.137,.143,.153,.142),(.091,.127,.132,.122))],
               BRONZE if i%3 else HONEY)
        rivet(m,(x+.101,*p(.44)),(-1,0,0),.021,HONEY if i%4 else PATINA)
    # Four arms of an oak crossbar hold the miniature by a forged staple.
    m.tablet(.209,0.,2.695,.16,.526,.127,OAK[0],.012)
    for side in (-1,1):
        m.tablet(.206,side*.156,2.685,.173,.043,.149,IRON,.006)
        rivet(m,(.118,side*.156,2.739),(-1,0,0),.016,BRONZE)
    links(m,(.139,0.,2.352),(.173,0.,2.691),6,.013,531)
    with place(m,.133,0.,1.834,scale=.11):
        # A closed lost-wax casting with an undercut lip.
        m.loft([[(r*cos(a),r*sin(a),z) for a in circle(28)] for z,r in
                [(0.,2.34),(.08,2.45),(.19,2.366),(.46,2.18),(.84,1.811),
                 (1.11,1.636),(1.59,1.49),(2.38,1.4),(2.495,1.449),
                 (2.67,1.391),(3.13,1.383),(3.31,1.461),(3.59,1.127),
                 (3.72,.445),(3.508,.331),(3.33,.927),(2.918,1.195),
                 (1.86,1.287),(.842,1.57),(.12,2.099)]],BRONZE,True)
        for z,r in ((.21,2.346),(.83,1.813),(2.687,1.39),(3.048,1.354)):
            m.tube([(r*cos(t),r*sin(t),z) for t in circle(26)],
                   .064,HONEY,6,True,axis=Z)
        m.turn(0,0,0,[(-.681,.077),(-.488,.164),(-.281,.111),
                      (-.113,.324),(.156,.39),(.535,.14),(3.78,.167)],IRON,14)
        m.tube([(0.,.331*cos(t),3.93+.428*sin(t)) for t in circle(16)],.117,IRON,7,True)
    # Invocations cast as mobile leaves, suspended along a thin devotional chain.
    for side in (-1,1):
        def cord(t):
            return (.082+.172*t,side*(.147+.871*t),2.727-.472*t-.359*sin(t*pi))
        m.tube([cord(i/40) for i in range(41)],.005,BRONZE,5)
        for i in range(19):
            a,b,z = cord((i+.36)/19)
            m.turn(a,b,z,[(-.018,.007),(-.008,.015),(.007,.015),(.016,.006)],
                   '58_95_53_41' if i%5 else HONEY,8)
            if i%4 == 2:
                d = .095+.04*cos(i)
                relief(m,[(b,z-.018),(b+.022,z-d*.53),(b,z-d),
                          (b-.021,z-d*.43)],(a-.007,a+.003),BRONZE)
        rivet(m,(.259,side*1.018,2.255),(-1,0,0),.026,BRONZE)


def chapel_stone(m, rng):
    # The stepped base presents two unbroken candle ledges above low,
    # individually seated blocks and a pierced apron with dark recesses.
    m.tablet(0,0,-.156,1.318,2.877,.29,SLATE,.044)
    m.tablet(.013,0,.105,1.208,2.74,.108,RIB,.019)
    m.tablet(.022,0,.196,1.094,2.62,.098,WALL,.022)
    for j in range(6):
        m.tablet(.037,(j-2.5)*.42,.28,.953,.414,.472,rng.choice(BLOCK),.019)
    for j in range(5):
        y=(j-2)*.483
        m.tablet(-.433,y,.35,.043,.422,.343,SLATE,.021)
        m.rosette(-.471,y,.511,.143,4,RIB,.151,32)
        m.rosette(-.477,y,.511,.093,4,COPPER,.098,24)
        rivet(m,(-.455,y,.511),(-1,0,0),.038,BRONZE)
    for j in range(6):
        y=(j-2.5)*.483
        m.turn(-.452,y,.247,[(0,.066),(.104,.069),(.141,.048),(.416,.052),
                            (.437,.071),(.477,.078),(.524,.096)],WALL,10,.058)
    m.tablet(.018,0,.723,1.054,2.71,.099,WALL,.025)
    m.tablet(0,0,.805,1.202,2.818,.143,'58_122_115_105',.029)
    m.tablet(.138,0,.943,.856,2.665,.183,SLATE,.02)
    m.tablet(.146,0,1.119,.949,2.756,.075,RIB,.013)
    m.tablet(.346,0,1.192,.457,2.66,.157,WALL,.019)
    m.tablet(.307,0,1.326,.596,2.699,.091,'58_143_133_117',.013)
    # Three stone niches. The side panels echo the central nimbus but are
    # empty except for small scalloped bosses and mineral-darkened backplates.
    for j in (-1,0,1):
        y = j*.968
        r,h,rise = (.575,.911,2.19) if j == 0 else (.273,.427,2.011)
        with place(m,0,y,0):
            outline = [(-r,1.31),(-r,rise)]
            outline += [(-u,rise+v) for u,v in (pointed(r,h,i/12) for i in range(1,13))]
            outline += [(u,rise+v) for u,v in (pointed(r,h,i/12) for i in range(11,-1,-1))]
            outline.append((r,1.31))
            relief(m,outline,(.45,.619),'58_63_63_59')
            hood(m,.439,r,h,rise,.084,WALL,14,1.393)
            hood(m,.363,r+.032,h+.069,rise,.034,RIB,14,1.39)
            hood(m,.372,r-.041,h-.054,rise,.017,BRONZE,14,1.39)
            if j:
                m.rosette(.424,0,2.02,.191,5,EDGE,.096,38)
                m.rosette(.413,0,2.02,.119,5,BRONZE,.118,32)
                rivet(m,(.432,0,2.02),(-1,0,0),.061,COPPER)
    for s in (-1,1):
        for y,z in ((.63,2.334),(1.311,2.179)):
            y *= s
            m.turn(.352,y,1.38,[(0,.14),(.097,.117),(.135,.091),(z-1.52,.09),
                              (z-1.496,.101),(z-1.417,.143),(z-1.38,.127)],
                   RIB,14,.085)
            m.turn(.351,y,z-.01,[(0,.117),(.064,.117),(.118,.074),
                                  (.276,.049),(.36,.003)],WALL,9)
            for h in (1.563,z-.184):
                m.turn(.352,y,h,[(0,.091),(.012,.106),(.035,.103),(.048,.089)],BRONZE,14)
            m.rosette(.21,y,z-.088,.057,4,BRONZE,.258,16)
        # Crocket leaves break the stepped silhouette.
        for j in range(1,7):
            v,u = pointed(.615,.98,j/7)
            m.tube([(.43,s*(v+d),2.19+u+h) for d,h in
                    ((0,0),(.078,.031),(.092,.083),(.136,.126),(.094,.133))],
                   [.028,.033,.029,.039,.019],RIB,6)
    m.turn(.39,0,3.094,[(0,.102),(.123,.094),(.15,.071),(.218,.018)],RIB,9)


def drip(m, x, y, top, run, rng):
    """Layered runs over the shelf edge with detached globs at their feet."""
    dye = rng.choice((WAX,'53_176_141_93','53_196_162_110'))
    r = rng.uniform(.011,.024)
    lean = rng.uniform(-.023,.025)
    path = [(x+dx,y+lean*t,top-h) for dx,t,h in
            ((.113,0,-.006),(.048,0,-.009),(.01,.05,-.003),(-.002,.09,.012),
             (-.005,.57,.63*run),(-.003,.91,.91*run),(-.009,1.,run),
             (-.009,1.,run+.008))]
    m.tube(path,[q*r for q in (.46,1.51,1.3,1.,.74,.93,.87,.24)],dye,6,axis=Y)


def shrine(m):
    rng = Random(2094)
    chapel_stone(m,rng)
    reliquary(m)
    for row,(x,z,n) in enumerate(((-.501,.948,21),(-.19,1.194,18),(.115,1.417,15))):
        for i in range(n):
            y = 2.58*((i+.5)/n-.5)+rng.uniform(-.013,.013)
            px = x+rng.uniform(-.036,.049)
            if abs(y)<.29 and row==2:
                continue
            height = rng.uniform(.058,.289)+.09*row
            if (i+row*2)%5 == 1:
                height *= .42
            lit = height > .12 and rng.random()<.56
            candle(m,px,y,z,rng.uniform(.033,.053),height,rng,lit,True)
            if row == 0 and i%3 == 0:
                # Crumbs and spent stubs set just behind the procession.
                candle(m,-.362,y+.024,z,.031,rng.uniform(.041,.081),rng,False,True)
            if row != 2 and rng.random()<.79:
                for _ in range(rng.randint(2,4)):
                    drip(m,-.602 if not row else -.332,y+rng.uniform(-.046,.047),
                         z,rng.uniform(.043,.217 if row else .414),rng)
    # Stabilise the high votives in broad patinated copper saucers.
    for s in (-1,1):
        for i in range(3):
            y = s*(.813+i*.172)
            m.turn(.294,y,1.417,[(0,.043),(.011,.075),(.028,.079),(.031,.068),
                                 (.018,.054)],COPPER,16)
            candle(m,.294,y,1.433,.041,rng.uniform(.17,.468),rng,i==1,True)


def build():
    kit = {}
    for name, author in (('Bell', bell), ('Windlass', windlass), ('Shrine', shrine)):
        key = 'ValeHollow'+name
        m = Carving()
        author(m)
        kit[key] = [m.finish(key)]
    return kit
