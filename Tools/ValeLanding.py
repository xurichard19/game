"""Greywater's ferry wharf. +X faces the channel, +Y runs along the quay.
Landing and hoist stand on deck datum. The skiff origin is its waterline.
"""
from math import cos, sin
from random import Random

from mathutils import Vector as V
from Keep import Carving, circle
from InnRoof import pitch, relief, truss
from ValeBridges import hatch, LEAD, SHADE
from ValeCathedral import place
from ValeHouses import dormer
from ValeTrade import OAK, TAR, SCALE, IRON, CORD, axle


def beam(m, a, b, w, h, finish):
    """Hewn rectangular spar with chamfered corners and eased end grain."""
    d = V(b)-V(a)
    span = d.length
    d.normalize()
    side = V((0,1,0))
    up = d.cross(side)
    bevel = min(.018,.14*w,.14*h)
    x,y = w*.5,h*.5
    section = [(x,y-bevel),(x-bevel,y),(-x+bevel,y),(-x,y-bevel),
               (-x,bevel-y),(bevel-x,-y),(x-bevel,-y),(x,bevel-y)]
    m.loft([[tuple(V(a)+d*t+(u*side+v*up)*s) for u,v in section]
            for t,s in ((0,.92),(bevel,1),(span-bevel,1),(span,.92))],finish)


def skiff(m):
    rng = Random(1514)
    # Build one strake at a time across a family of gradually flared frames.
    # At the stems the gunwales lift higher than the ends of the keel.
    def rib(t, s):
        width = (.22+.84*(1-(1-s)**2))*(1-.97*t**2)*(.99+.045*t)
        return width, -.39+.98*s+(.53+.11*t)*t**4
    for sign in (-1,1):
        for j in range(8):
            bottom, top = j/8, (j+1)/8
            rings = []
            for i in range(-16,17):
                t = i/16
                a,low = rib(t,bottom)
                b,high = rib(t,top)
                profile = ((a-.024,low),(a+.029,low-.012),(a+.034,low-.007),
                           (b+.014,high+.009),(b-.021,high+.008))
                rings.append([(sign*x,3.47*t,z) for x,z in profile])
            m.loft(rings,TAR if j<3 else rng.choice(OAK))
        rim = []
        for i in range(-22,23):
            x,z = rib(i/22,1)
            rim.append((sign*x,3.47*i/22,z))
        m.tube(rim,.075,TAR,9,axis=(0,0,1))
        for i in range(-5,6):
            t = i/6
            points = []
            for k in range(3,9):
                x,z = rib(t,k/8)
                points.append(((x-.06)*sign,t*3.47,z))
            m.tube(points,.06,OAK[2],6,axis=(0,1,0))
        for t in (.35,-.22):
            x,z = rib(t,1)
            for u in (-.062,.062):
                m.turn(sign*x,3.47*t+u,z,[(-.09,.028),(.15,.027),(.19,.032)],IRON,8)
        t = sign
        m.tube([(0,sign*y,z+.11*t) for y,z in ((3.2,-.05),(3.39,.12),(3.47,.41),
                 (3.51,.98),(3.62,1.23),(3.72,1.33))],
               [.16,.125,.098,.088,.093,.078],OAK[1],8)
        m.tube([(x,sign*3.61,1.26+.11*t) for x in (-.17,.17)],.044,TAR,8,axis=(0,1,0))
    for i in range(-10,11):
        t = i/11
        x,z = rib(t,.56)
        m.tablet(0,t*3.155,z,2*x-.054,.281,.072,rng.choice(OAK),.009)
    for y in (-1.94,-.36,1.12,2.24):
        x,z = rib(y/3.47,.82)
        m.tablet(0,y,z,2*x-.069,.302,.083,rng.choice(OAK))
    # Lash a single oar against the rowlocks. The blade fans out at the stern.
    m.tube([(.62,.98,.52),(.69,.31,.49),(.61,-1.85,.55),(.54,-2.24,.64)],
           [.049,.041,.048,.058],OAK[4],9,axis=(0,0,1))
    m.loft([[(x+u*w,y,z+v*.031) for u,v in ((1,0),(.7,1),(-.7,1),(-1,0),(-.7,-1),(.7,-1))]
            for x,y,z,w in ((.56,-2.14,.62,.053),(.52,-2.35,.68,.105),
                            (.43,-2.98,.79,.123),(.417,-3.06,.807,.097))],OAK[0])


def landing(m):
    rng = Random(5339)
    # Long fender piles with iron dogs and a trestle framed against the wall.
    for side in (-1,1):
        y = side*1.86
        m.turn(3.36,y,0,[(-12.,.154),(-4.,.195),(-.61,.20),(.67,.182),(.71,.16)],TAR,13)
        for h in (-.81,.13,.51):
            m.turn(3.36,y,h,[(0,.196),(.008,.206),(.092,.206),(.099,.194)],IRON,15)
        for i in range(4):
            h = .27+.041*i
            m.tube([(3.36+.217*cos(a),y+.217*sin(a),h+.033*sin(a)) for a in circle(17)],
                   .022,CORD,6,True,axis=(0,0,1))
        beam(m,(-.28,y,-3.7),(3.12,y,-.41),.25,.32,OAK[2])
        beam(m,(-.22,y,-.31),(3.87,y,-.31),.26,.33,OAK[0])
        for x in (.51,1.23,2.6):
            m.tablet(x,y,-.34,.177,.186,1.36,OAK[1])
            m.tablet(x,y,.866,.192,.198,.097,SCALE)
        for h in (.31,.85):
            beam(m,(.24,y,h),(2.76,y,h),.107,.152,OAK[2])
        for x in (.51,1.23,2.6):
            m.turn(x,y,.925,[(0,.021),(.094,.019)],IRON,6)
    for y in (-.68,.68):
        beam(m,(-.26,y,-.31),(3.72,y,-.31),.206,.316,OAK[2])
    for i in range(15):
        m.tablet(.225+i*.242,rng.uniform(-.03,.03),-.157,.235,4.23,
                 rng.uniform(.151,.16),rng.choice(OAK),.015)
    # Split diagonal knees under the outer ends carry the transverse girder.
    m.tablet(3.34,0,-.747,.25,4.31,.298,OAK[1])
    for side in (-1,1):
        m.tube([(3.34,side*1.86,-2.16),(3.34,side*.39,-.68)],.143,OAK[0],8)


def davit(m):
    # A timber derrick with twin cheeks, wrought pintles and an exposed winch.
    for sign in (-1,1):
        beam(m,(-1.26,sign*.57,.12),(1.28,sign*.57,.12),.25,.27,TAR)
        beam(m,(-1.1,sign*.55,.18),(-.11,sign*.55,1.86),.19,.22,OAK[0])
        m.tablet(0,sign*.55,.16,.274,.235,2.42,OAK[1])
        m.tablet(0,sign*.55,2.33,.291,.258,.124,SCALE)
    for x in (-.83,0.,.84):
        m.tablet(x,0,.19,.23,1.8,.22,OAK[2])
    m.turn(0,0,.32,[(0,.38),(.13,.39),(.27,.282),(4.946,.225),(5.14,.138)],OAK[2],12)
    for h in (.46,1.53,2.12,3.86,4.37,4.76):
        m.turn(0,0,h,[(0,.286),(.023,.308),(.163,.308),(.174,.285)],IRON,14)
    beam(m,(-1.32,0,3.61),(4.37,0,6.48),.292,.34,OAK[1])
    for sign in (-1,1):
        beam(m,(0,sign*.201,2.26),(3.36,sign*.201,5.98),.142,.185,OAK[2])
        beam(m,(-.075,sign*.206,3.36),(1.684,sign*.206,4.94),.131,.141,OAK[3])
    axle(m,0,0,1.61,[(-1.15,.139),(-.45,.152),(.45,.152),(.97,.12)],TAR,14)
    for j in range(8):
        axle(m,0,-.72+.044*j,1.61,[(-.024,.231),(0,.253),(.022,.231)],CORD,13)
    # Turning wheel, visible from the low crossing.
    m.tube([(.88*cos(a),-.924,1.61+.88*sin(a)) for a in circle(36)],
           .078,OAK[3],8,True,axis=(0,1,0))
    for a in circle(10):
        m.tube([(r*cos(a),-.924,1.61+r*sin(a)) for r in (0,1.16)],
               [.068,.045],OAK[0],7,axis=(0,1,0))
    line = -.45
    for x,h in ((-.74,4.31),(4.16,6.44)):
        m.tablet(x,0,h-.72,.166,.23,.82,OAK[0])
        axle(m,x,0,h,[(-.69,.087),(.24,.084)],IRON,12)
        axle(m,x,line,h,[(-.17,.185),(-.14,.214),(.14,.214),(.17,.185)],SCALE,18)
    m.tube([(-.233,line,1.61),(-.93,line,4.26),(-.92,line,4.45),(-.805,line,4.542),
            (4.115,line,6.664),(4.302,line,6.603),(4.378,line,6.443),(4.378,line,.02)],.039,CORD,8,axis=(0,1,0))
    axle(m,4.378,line,.045,[(-.146,.134),(-.127,.182),(.127,.182),(.146,.134)],OAK[1],14)
    m.tube([(4.378,line,-.078),(4.378,line,-.28),(4.5,line,-.47),(4.48,line,-.59),
            (4.34,line,-.623),(4.24,line,-.55),(4.21,line,-.462)],
           [.07,.063,.057,.061,.062,.042,.015],IRON,8,axis=(0,1,0))


def louver(m):
    """Project the sack hoist over the mill's timber launder."""
    rng=Random(525)
    with place(m,.07,-3.69,15.12,scale=1.17):
        dormer(m,rng)
    with place(m,1.19,2.89,14.026):
        relief(m,0,4.93,[(-1.59,-.12),(1.59,-.12),(1.59,2.874),
                         (0,5.44),(-1.59,2.874)],SHADE)
        hatch(m,.044,0,.06,1.96)
        for sign in (-1,1):
            def tile(u,v,h):
                return v-4.94,sign*(1.88-u),2.698+1.58*u+h
            pitch(m,rng,tile,1.88,5.45,9,14)
            truss(m,.492,0,5.51,sign*1.92,2.48,.162,OAK[2])
            truss(m,.499,0,5.11,sign*1.62,2.556,.091,OAK[1])
            y=sign*1.51
            m.tablet(.019,y,-.191,.288,.211,3.226,OAK[0])
            beam(m,(-.815,y,-.886),(.128,y,.12),.159,.172,OAK[2])
            for i in range(7):
                m.tablet(-.51,sign*(1.6+.021*(i%2)),.064+i*.397,
                         1.06,.058,.421,rng.choice(OAK))
        m.tablet(.14,0,2.913,.436,3.641,.196,OAK[2])
        m.tablet(.141,0,-.167,.546,3.552,.192,TAR)
        # Louvred vents let grain dust escape below the ridge.
        for i in range(10):
            z=3.44+.157*i
            w=(5.399-z)*1.076
            m.loft([[(x,y,z+h) for x,h in ((.05,.1),(.18,-.079),(.13,-.115),(.02,.058))]
                    for y in (-w*.5,w*.5)],rng.choice(OAK))
        m.tablet(.224,0,3.36,.133,.119,2.126,OAK[2])
        m.tube([(-4.934,0.,5.672),(.56,0.,5.672)],.129,LEAD,12,axis=(0,0,1))
        m.turn(.318,0.,5.53,[(0,.112),(.213,.136),(.347,.087),(.463,.124),(.88,.008)],LEAD,9)
        beam(m,(-.43,0,3.187),(1.768,0,3.187),.209,.236,OAK[3])
        for s in (-1,1):
            beam(m,(.035,.182*s,3.696),(1.414,.182*s,3.18),.145,.127,OAK[0])
        for x in (.409,1.617):
            m.tablet(x,0,3.029,.126,.287,.309,IRON,.013)
        axle(m,1.614,0,2.96,[(-.111,.119),(.111,.119)],OAK[3],13)
        m.tube([(1.70,0,2.98),(1.702,0,1.62),(1.671,.027,.209),
                (1.534,.056,-.196),(.36,.731,-.064)],.028,CORD,7,axis=(0,1,0))


def build():
    result = {}
    for name,make in (("ValeSkiff",skiff),("ValeLanding",landing),
                      ("ValeDavit",davit),("ValeLouver",louver)):
        model = Carving()
        make(model)
        result[name] = [model.finish(name)]
    return result
