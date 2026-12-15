"""Greywater's crossings, waterwheel and mill. All dimensions in metres.

Both bridges run along Y between -37 and +37, with finished deck at zero.
The mill origin is in the plane of the riverside facade at water level.
"""
from math import atan2, cos, pi, sin, sqrt, tau
from random import Random

from Keep import Carving, circle, pointed
from InnRoof import lancet, pitch, relief, truss

STONE = ("32_102_103_99", "32_97_94_88", "32_122_118_107", "32_109_107_104",
         "32_110_114_116", "32_97_100_103", "32_119_116_109")
FLAGS = ("43_111_112_111", "43_111_109_105", "43_102_103_101", "43_125_124_117",
         "43_120_115_106", "43_126_124_113", "43_107_113_116", "43_99_100_103")
CAP = "32_132_128_118"
ASH = "32_111_107_98"
DIM = "32_79_79_77"
JOINT = "32_52_52_49"
BLOCK = "45_100_99_96"
IRON = "34_51_50_49"
LEAD = "34_79_77_71"
TAR = "33_51_38_28"
OAK = "33_93_70_49"
BEAM = "33_70_53_38"
BOARDS = (BEAM, TAR, OAK, "33_74_59_49", "33_86_66_51", "33_66_46_30")
SHADE = "33_30_25_23"
LIME = "39_153_144_124"
PANE = "42_36_46_54"
AMBER = "42_156_106_60"


def run(m, x, z, section, material, start=-37., stop=37.):
    """Carry a moulded XZ cross section along the road."""
    m.loft([[(x+a, y, z+b) for a,b in section] for y in (start,stop)], material)


def ashlar(m, rng, x0, x1, y0, y1, z, h, material, bevel=.023, coping=False):
    # Two corners have lost a flake. Each top edge breaks at a different depth.
    corner = rng.uniform(.021, .061)
    cuts = [corner*rng.uniform(.54,1.15) if coping or i%2==0 else 0. for i in range(4)]
    def rim(inset, top):
        a,b,c,d = x0+inset,x1-inset,y0+inset,y1-inset
        ring = []
        for i,(x,y,u,v) in enumerate(((a,c,1,1),(b,c,-1,1),(b,d,-1,-1),(a,d,1,-1))):
            cut = cuts[i]
            pts = [(x,y+cut*v),(x+cut*u,y)] if cut else [(x,y)]
            if i%2:
                pts.reverse()
            for px,py in pts:
                ring.append((px,py,top+rng.uniform(-.003,.003)))
        return ring
    rings = [rim(0.,z),rim(0.,z+h-bevel),rim(bevel,z+h)]
    # Rounded-over rain channels and a few broken arrises on the exposed edge.
    # The two adjacent corners of each spall lose different amounts of stone.
    if rng.random()<(.63 if coping else .31):
        k=rng.randrange(len(rings[-1]))
        for row,drop in ((1,rng.uniform(.013,.039)),(2,rng.uniform(.006,.019))):
            px,py,top=rings[row][k]
            rings[row][k]=(px,py,top-drop)
    if coping:
        rings.insert(0,rim(.017,z-.019))
    m.loft(rings,material)


def joints(rng, extent, count, offset):
    span = extent/count
    return [-extent*.5]+[span*(i-.5*offset+rng.uniform(-.13,.13))-extent*.5
                         for i in range(1,count+offset)]+[extent*.5]


def paving(m, rng, edge):
    # Crown the cartway very slightly, drain against the raised foot of the parapet.
    # Individual flags retain continuous projected UVs so water runs across the joints.
    width = edge*2
    rows = 108
    breaks = joints(rng,74,rows,0)
    for j,(lo,hi) in enumerate(zip(breaks,breaks[1:])):
        pile = joints(rng,width-1.12,5 if edge<3.5 else 7,j%2)
        for a,b in zip(pile,pile[1:]):
            crown = .009-.018*((a+b)*.5/edge)**2
            top = crown+rng.uniform(-.009,.009)
            ashlar(m,rng,a+.004,b-.004,lo+.004,hi-.004,-.119,.119+top,
                   rng.choice(FLAGS),rng.uniform(.012,.027))
    # Every sixth dark border sett carries a recessed drainage grate.
    for side in [-1,1]:
        x=edge*side
        cuts=joints(rng,74,63,0)
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            u,v=sorted((x-.59*side,x-.073*side))
            ashlar(m,rng,u+.033,v,a+.005,b-.005,-.118,.096,FLAGS[i%4],.015)
            if i%6==3:
                x0=(u+v)*.5
                y=(a+b)*.5
                m.tablet(x0,y,-.025,.228,.411,.009,IRON,.002)
                for j in range(-2,3):
                    m.loft([[(px,y+j*.072+dy,h) for dy,h in
                             ((-.013,-.016),(.013,-.016),(.013,-.009),(-.013,-.009))]
                            for px in (x0-.106,x0+.106)],LEAD)


def balustrade(m, rng, edge, height, high):
    for side in [-1,1]:
        x=side*edge
        # Dark chamfer and recessed bedding course between the much lighter copes.
        run(m,x,0,[(-.268,-.18),(.268,-.18),(.268,.071),(.228,.144),(-.228,.144),
                   (-.268,.071)],DIM)
        run(m,x,height,[(-.218,-.238),(.218,-.238),(.218,-.15),(-.218,-.15)],DIM)
        w=.27 if high else .303
        cuts=joints(rng,74,84,0)
        for a,b in zip(cuts,cuts[1:]):
            y=(a+b)*.5
            top=height+rng.uniform(-.009,.008)
            if min(abs(abs(y)-p) for p in ((9.25,27.75) if high else (11.72,34.8)))<.7:
                top=height
            ashlar(m,rng,x-w,x+w,a+.004,b-.004,height-.177,.177+top-height,
                   rng.choice(FLAGS[1:6]),.021,True)
        # Old iron dogs hold together the replaced stones. They are let into
        # the caps in pairs, with one hammered pin sunk into each side of a joint.
        for i in (8,14,31,43,59,79):
            for d in (-.131,.131):
                y=cuts[i]
                m.tablet(x+d,y,height-.021,.057,.303,.038,IRON,.007)
                for k in (-.109,.109):
                    m.turn(x+d,y+k,height+.012,[(0,.021),(.012,.017)],LEAD,7)
        if high:
            # Paired uprights and continuous chamfered arches. A bright curved
            # arris reads as a narrow ribbon against the distant valley.
            for j in range(65):
                y=-37+j*(74/64)
                t=.172 if j%4==0 else .098
                m.loft([[(x+u*r,y+v*r,h) for u,v in
                         ((1,.73),(.73,1),(-.73,1),(-1,.73),(-1,-.73),(-.73,-1),
                          (.73,-1),(1,-.73))]
                        for h,r in ((.092,t+.031),(.23,t),(.474,t),(.519,t+.027))], ASH)
                if j<64:
                    # The two segments meet in a shallow point over the light.
                    arc=[(.578125*cos(i*pi/10),.34*sin(i*pi/10)-.055*abs(sin(i*pi/5)))
                         for i in range(11)]
                    m.loft([[(x+u,y+.578125+a,z) for u,z in (
                        (-.181,.504+b),(-.14,.472+b),(.14,.472+b),(.181,.504+b),
                        (.181,.889),(-.181,.889))] for a,b in arc],rng.choice(STONE))
        else:
            # Alternate stretcher joints, left rough on the outside of the bridge.
            m.tablet(x,0,.09,.404,73.99,.562,JOINT)
            for k in (0,1):
                cuts=joints(rng,74,87,k)
                for a,b in zip(cuts,cuts[1:]):
                    r=rng.uniform(.218,.246)
                    ashlar(m,rng,x-r,x+r,a+.004,b-.004,.103+k*.261,.257,rng.choice(STONE))
            # Tethering rings on the street face, mounted below the coping.
            for y in (-22.55,-5.781,6.197,22.94):
                m.tablet(x-.244*side,y,.216,.095,.204,.346,IRON,.023)
                m.tube([(x-side*(.272+.104*sin(a)),y,.399+.101*cos(a))
                        for a in [pi*k/10 for k in range(11)]],.023,IRON,8,axis=(0,1,0))
                m.rosette(x-.332*side,y,.252,.115,0,LEAD,.152,24)
        # Drip courses and a row of brackets under the stone deck.
        run(m,x,0,[(u*side,z) for u,z in ((-.29,-1.08),(-.29,-.11),(.258,-.11),
             (.299,-.194),(.286,-.25),(.191,-.326),(.195,-.56),(.125,-.625),
             (.012,-.694),(-.025,-.926),(-.154,-1.05))],ASH)
        for j in range(33):
            y=-36.9+j*73.8/32
            run(m,x,0,[(u*side,z) for u,z in ((-.46,-1.441),(-.134,-1.353),
                (.017,-1.118),(.062,-.788),(.18,-.684),(.18,-.532),(-.459,-.532))],
                rng.choice(STONE),y-.178,y+.178)


def deck(m,rng,edge,height,high):
    m.tablet(0.,0.,-1.364,edge*2-.17,74.,1.315,BLOCK,.038)
    m.tablet(0.,0.,-1.481,edge*2-.066,74.,.223,DIM,.04)
    paving(m,rng,edge)
    balustrade(m,rng,edge,height,high)


def great_vault(m,rng):
    # Radius from the spring and rise of the pointed vault. Angles are measured
    # independently for each moulding so both halves meet exactly at the crown.
    span,rise,base=32.45,45.8,-51.4
    radius=(span*span+rise*rise)/(2*span)
    shift=radius-span
    def arc(t,offset):
        r=radius+offset
        angle=t*atan2(sqrt(r*r-shift*shift),shift)
        return (r*cos(angle)-shift,base+r*sin(angle))
    def crown(y):
        return base+sqrt((radius+2.38)**2-(y+shift)**2)
    n=58
    for side in [-1,1]:
        def ribbon(section,mat,ts):
            m.loft([[(x,side*y,z) for x,off in section for y,z in [arc(t,off)]]
                    for t in ts],mat)
        ribbon([(-2.702,.016),(-2.702,2.38),(2.702,2.38),(2.702,.016)],BLOCK,
               [i/n for i in range(n+1)])
        # Massive cut-water springers rise from the rock. Below the deck, four
        # true arched ribs span the soffit and terminate on the abutments.
        m.tablet(0,side*34.69,-65.1,6.42,4.62,13.86,BLOCK,.124)
        m.tablet(0,side*35.97,base-.2,5.46,2.12,50.5,BLOCK,.073)
        for z,d,w in ((base-1.98,4.77,6.57),(base-.79,5.12,6.65),(base-.23,5.07,6.87)):
            m.tablet(0,side*34.6,z,w,d,.396,CAP,.08)
        for face in [-1,1]:
            x=face*2.71
            for rib in (.91,2.31):
                ribbon([(face*(rib+u),v) for u,v in
                        ((-.203,.187),(-.203,-.083),(-.119,-.208),(0,-.259),
                         (.119,-.208),(.203,-.083),(.203,.187))],ASH,
                       [i/n for i in range(n+1)])
            for i in range(n):
                depth=rng.uniform(.17,.269)
                ribbon([(x+face*u,v) for u,v in ((-.128,.03),(.026,-.061),
                        (depth-.029,-.061),(depth,.013),(depth,2.257),
                        (depth-.074,2.298),(-.127,2.29))],rng.choice(STONE),
                       ((i+.009)/n,(i+.991)/n))
            ribbon([(x+face*u,v) for u,v in ((-.117,2.21),(.261,2.21),(.381,2.28),
                    (.371,2.38),(.245,2.48),(-.122,2.49))],
                   CAP,[i/n for i in range(n+1)])
        # Solid crown over the keystone. The six following bays are open.
        m.loft([[(x,side*y,z) for x,z in ((-2.69,crown(y)-.15),(2.69,crown(y)-.15),
                  (2.69,-1.241),(-2.69,-1.241))] for y in (0,1.85,3.7,5.55,7.4,9.25)],BLOCK)
        for face in [-1,1]:
            xx=face*2.381
            mark=2.721*face
            m.rosette(mark,side*6.677,-3.08,1.382,0,CAP,.09,32)
            m.rosette(mark,side*6.677,-3.08,1.275,4,ASH,.136,40)
            for i in range(2,8):
                y=side*i*4.625
                z=crown(abs(y))-.67
                m.turn(xx,y,z,[(0,.521),(.925,.516),(1.067,.416),(-4.88-z,.359),
                               (-4.604-z,.535),(-4.313-z,.563),(-4.203-z,.482)],
                       rng.choice(STONE),9)
                m.turn(xx+.329*face,y,z,[(.1,.122),(-4.74-z,.103),
                       (-4.56-z,.149),(-4.378-z,.131)],CAP,7)
                if i<7:
                    center=side*(i+.5)*4.625
                    bottom=crown(abs(center))-.33
                    m.turn(xx,center,bottom,[(0,.209),(-4.78-bottom,.132),
                        (-4.543-bottom,.206),(-4.38-bottom,.186)],ASH,7)
                    tracery(m,xx,center)


def tracery(m,x,y):
    """Stiff spandrel ribs split into paired lancets under pierced trefoils."""
    for sign in (-1,1):
        m.loft([[(x+u,y+sign*w,z) for u,z in
                ((-.366,-1.254),(-.366,-4.533+h),(-.286,-4.645+h),
                 (.286,-4.645+h),(.366,-4.533+h),(.366,-1.254))]
                for w,h in (pointed(2.3125,3.075,t/9) for t in range(10))],ASH)
        m.bow(x,y+sign*1.156,-4.71,1.156,1.34,.124,CAP,5,6)
    m.rosette(x,y,-2.764,.696,3,CAP,.16,18)
    m.rosette(x,y,-2.764,.718,0,ASH,.095,16)


def low_vaults(m,rng):
    # Squat elliptical profiles on piers with a prow turned towards the current.
    for center,span in ((-23.44,10.48),(0,10.55),(23.44,10.48)):
        n=37
        def bed(i,d):
            a=pi*i/n
            return center+(span+d)*cos(a), -7.79+(5.43+d)*sin(a)
        m.loft([[(x,y,h) for x,h in ((-3.87,z),(3.87,z),(3.87,-1.279),(-3.87,-1.279))]
                for i in range(n+1) for y,z in [bed(i,0)]],BLOCK)
        for sign in [-1,1]:
            for i in range(n):
                w=rng.uniform(3.978,4.042)
                m.loft([[(sign*x,y,z) for x,v in
                        ((3.782,-.035),(w-.049,-.099),(w,-.061),(w,.529),
                         (w-.042,.586),(3.783,.586))
                         for y,z in [bed(t,v)]]
                        for t in (i+.012,i+.988)],rng.choice(STONE))
            for d in (-.049,.552):
                m.tube([(sign*3.982,y,z) for i in range(n+1) for y,z in [bed(i,d)]],
                       .09,CAP,7)
            # Bring the stone returns down to the waterline.
            m.tablet(0,center+sign*(span+.717),-11.86,7.82,1.442,10.57,BLOCK,.036)
    for side in [-1,1]:
        y=side*11.72
        for d in [-1,1]:
            # Chamfered Gothic cutwaters correspond to the lamp standards above.
            shape=[(3.16,-1.36),(4.82,-1.36),(6.36,-.15),(6.36,.15),
                   (4.82,1.36),(3.16,1.36)]
            for z,r,z1,r1,mat in ((-11.7,1.12,-8.2,1.02,BLOCK),(-8.34,1.053,-8.05,1.053,ASH),
                    (-8.07,1.,-4.94,.93,BLOCK),(-4.94,.967,-4.63,.967,CAP),
                    (-4.64,.97,-2.36,.19,DIM),(-2.411,.19,-1.364,.19,ASH)):
                m.loft([[(d*(3.66+(a-3.66)*scale),y+b*scale,h) for a,b in shape]
                        for h,scale in ((z,r),(z1,r1))],mat)
        m.tablet(0,35.44*side,-11.8,8.054,3.24,10.51,BLOCK,.049)


def bridge(high):
    m=Carving()
    rng=Random(5545 if high else 5621)
    if high:
        deck(m,rng,3.1,1.1,True)
        great_vault(m,rng)
    else:
        deck(m,rng,4.,.83,False)
        low_vaults(m,rng)
    return m


def axial(m, y, z, profile, material, n=18):
    """Turn the waterwheel axle and its ironwork along local X."""
    m.loft([[(x,y+r*cos(a),z+r*sin(a)) for a in circle(n)] for x,r in profile],material)


def wheel(m, rng):
    # The lower buckets sit in the tailrace. A bowed back and inclined paddle
    # within each pocket catch water from the sluice above the wheel.
    z=4.21
    def p(x,a,r,t=0.):
        return (x,r*cos(a)-t*sin(a),z+r*sin(a)+t*cos(a))
    def hoop(x,r,w,d,mat):
        section=((-w+.008,-d),(w-.008,-d),(w,-d+.008),(w,d-.008),(w-.008,d),
                 (-w+.008,d),(-w,d-.008),(-w,-d+.008))
        m.loft([[p(x+u,a,r+v) for u,v in section] for a in circle(96)],mat,True)

    axial(m,0,z,[(-.4,.284),(4.78,.281)],TAR,16)
    for i,a in enumerate(circle(48)):
        b=a+tau/48
        m.loft([[p(x,t,r) for t,r in ((a,3.67),(a,3.77),(b,3.77),(b,3.67))]
                for x in (1.342,3.458)],rng.choice(BOARDS))
        m.loft([[p(x,a,r,t) for r,t in
                 ((3.74,.244),(4.193,.084),(4.462,.013),(4.458,-.063),
                  (4.173,.007),(3.732,.163))] for x in (1.315,3.485)],rng.choice(BOARDS))
        # Slender riveted blade along the exposed lip of each board.
        m.loft([[p(x,a,r,t) for r,t in ((4.411,-.064),(4.461,-.075),(4.475,-.067),
                       (4.469,.018),(4.412,.034))] for x in (1.4,3.4)],IRON)
    for side in (-1,1):
        x=2.4+side*1.112
        for a in circle(16):
            # Two broad felloes bolted through the ends of the tenoned spokes.
            section=[(-.14,3.697),(-.12,3.661),(.12,3.661),(.14,3.697),
                     (.14,4.428),(.12,4.476),(-.12,4.476),(-.14,4.428)]
            m.loft([[p(x+u,a+tau*t/16,r) for u,r in section]
                    for t in (.004,.333,.666,.996)],rng.choice(BOARDS))
            m.loft([[p(x+d,a,r,t*w) for d,t in ((-.185,-.91),(-.159,-1),(.159,-1),
                    (.184,-.91),(.184,.91),(.159,1),(-.159,1),(-.185,.91))]
                    for r,w in ((.483,.168),(2.34,.126),(3.943,.163))],rng.choice(BOARDS))
            m.loft([[p(x+side*d,a,r,t) for d,t in ((.139,-.06),(.196,-.06),
                    (.196,.06),(.139,.06))] for r in (3.453,4.428)],IRON)
            for r in (3.584,4.198):
                _,y,h=p(0,a,r)
                axial(m,y,h,[(x+side*d,w) for d,w in
                      ((.187,.058),(.209,.058),(.233,.039))],LEAD,7)
        for r in (3.722,4.366):
            hoop(x,r,.158,.038,IRON)
        axial(m,0,z,[(x+d,r) for d,r in ((-.25,.444),(-.205,.668),(.205,.668),
                                 (.25,.444))],OAK,16)
        for d in (-1,1):
            axial(m,0,z,[(x+d*u,r) for u,r in ((.192,.671),(.259,.684),(.31,.479),
                            (.379,.452),(.379,.319),(.384,.312))],IRON,24)
            if d==1:
                for a in circle(16):
                    _,y,h=p(0,a,.55)
                    axial(m,y,h,[(x+.239,.039),(x+.319,.032)],LEAD,7)
    for x in (.28,4.10):
        axial(m,0,z,[(x-.294,.409),(x-.232,.447),(x+.212,.447),(x+.264,.391)],IRON,24)
        m.tablet(x,0,3.409,.702,2.34,.455,BEAM,.045)
        m.tablet(x,0,4.549,.586,1.434,.227,TAR,.024)
        for s in (-1,1):
            m.tablet(x,s*.555,3.874,.579,.345,.956,IRON,.036)
            m.turn(x,s*.555,4.721,[(0,.087),(.15,.081)],LEAD,8)
    # Isolated bearing frame set in two river stones, angle braces between them.
    for side in (-1,1):
        m.turn(4.15,side*1.37,-3.7,[(0,.902),(4.261,.66),(4.437,.729),
              (4.58,.671)],BLOCK,8)
        m.turn(4.15,side*1.37,.756,[(0,.644),(.131,.732),(.235,.659)],CAP,8)
        m.tablet(4.15,side*1.37,.947,.52,.534,2.82,BEAM,.039)
        for h in (1.147,3.113):
            m.tablet(4.15,side*1.37,h,.558,.576,.173,IRON,.034)
        truss(m,4.276,side*1.39,1.731,side*.11,3.39,.291,BEAM)
    m.tablet(4.15,0,3.324,.589,3.517,.306,OAK)
    axial(m,0,z,[(4.697,.307),(4.795,.307),(4.848,.223),(4.936,.193)],LEAD)
    axial(m,0,z,[(4.918,.112),(4.994,.097)],TAR,10)


def leat(m):
    # A stone-fed wooden launder runs from the upstream mill wall to the
    # highest bucket. Its gate is down and there is no discharge.
    for x in (1.63,3.17):
        m.tablet(x,3.986,8.932,.148,7.7,.666,BEAM)
        m.tablet(x,3.986,9.559,.196,7.768,.097,OAK)
    for j in range(5):
        m.tablet(1.77+.314*j,3.974,8.954,.31,7.782,.136,TAR,.013)
    m.tablet(2.4,4.21,9.081,1.317,6.82,.074,"41_53_58_58")
    for y in (.71,2.85,4.36,5.81,7.61):
        for x in (1.549,3.251):
            m.tablet(x,y,8.899,.057,.146,.846,IRON)
        m.tablet(2.4,y,8.894,1.74,.166,.066,IRON)
    for y in (2.86,4.356,5.812,7.064):
        m.tablet(1.624,y,8.646,3.719,.247,.252,BEAM)
        m.loft([[(x+u,y+dy,z-u) for dy,u in ((-.115,.095),(.115,.095),
                (.115,-.095),(-.115,-.095))]
                for x,z in ((-.124,6.651),(2.684,8.762))],OAK)
    # Sluice timbers, threaded bronze spindle and concealed infeed from the bank.
    for x in (1.591,3.208):
        m.tablet(x,.732,9.446,.238,.215,1.467,TAR)
    m.tablet(2.4,.738,10.708,1.978,.266,.189,OAK)
    m.turn(2.4,.731,9.889,[(0,.088),(.077,.059),(1.445,.059),(1.563,.093)],IRON)
    m.tube([(2.023,.746,11.276),(2.803,.746,11.276)],.047,OAK,10,axis=(0,0,1))
    for j in range(4):
        m.tablet(2.4,.742,9.069+j*.209,1.419,.178,.208,OAK)
    m.tablet(2.4,7.815,8.93,1.708,.116,.676,BEAM)
    for y in (6.6,7.825):
        m.tablet(.722,y,8.914,2.051,.191,.689,OAK)
    m.tablet(.719,7.231,8.911,2.035,1.26,.148,BEAM)
    for x in (1.63,3.17):
        m.tablet(x,6.927,-2.17,.326,.377,11.114,TAR)
        for z in (.171,8.475):
            m.tablet(x,6.927,z,.367,.417,.192,IRON,.029)


def hatch(m, x, y, z, width=1.81):
    # Split oak loading doors ledged with hammered iron. The asymmetrical hinges
    # and half-buried boards are visible from the bridge and the upper quay.
    m.tablet(x,y,z,.134,width+.327,2.66,SHADE)
    m.tablet(x+.128,y,z-.08,.549,width+.615,.178,CAP,.031)
    for k in range(10):
        m.tablet(x+.106,y+(k-4.5)*width*.1,z+.077,.089,width*.1-.008,
                 2.397,BOARDS[k%4],.009)
    for side in (-1,1):
        m.tablet(x+.075,y+side*(width*.5+.117),z,.364,.216,2.661,BLOCK,.024)
        for h in (.422,2.099):
            m.tablet(x+.16,y+side*width*.32,z+h,.038,width*.409,.104,IRON,.013)
            m.turn(x+.188,y+side*(width*.5+.038),z+h-.135,
                   [(0,.035),(.296,.034)],LEAD,9)
            for t in (.17,.334,.457):
                axial(m,y+side*width*t,z+h,[(x+.177,.031),(x+.201,.022)],LEAD,7)
    m.tablet(x+.065,y,z+2.556,.415,width+.697,.216,ASH,.027)
    m.tablet(x+.065,y,z+2.757,.48,width+.786,.119,CAP,.026)
    m.rosette(x+.192,y-.165,z+1.17,.091,0,IRON,.18,18)


def pair(m, x, y, sill, glow=False):
    for side in (-1,1):
        light=y+side*.41
        tint=AMBER if glow else PANE
        if sill<10:
            lancet(m,x,light,sill+.09,.362,1.871,tint)
        else:
            # The high clerestory shows only the moulded surround in relief.
            # The glass finish draws its lead lattice at this viewing distance.
            half=[pointed(.362,.474,i/6) for i in range(7)]
            arc=half+[(-a,b) for a,b in reversed(half[:-1])]
            pane=[(light-.362,sill+.09),(light+.362,sill+.09)]
            pane.extend((light+a,sill+1.496+b) for a,b in arc)
            relief(m,x,.054,pane,tint)
            m.tube([(x+.049,a,b) for a,b in pane],.069,TAR,7,True)
            m.tube([(x+.106,a,b) for a,b in pane[2:]],.029,OAK,5)
            truss(m,x+.074,light-.362,sill+1.496,light+.362,sill+1.496,.078,TAR)
        m.tablet(x+.041,y+side*.893,sill+.044,.278,.166,1.631,ASH,.012)
    m.tablet(x+.057,y,sill-.068,.492,2.197,.179,CAP,.023)
    m.tablet(x+.036,y,sill+1.983,.332,2.128,.148,TAR,.022)


def timber(m, x, width, windows, lit):
    """Jettied corn loft. End trusses flank the small leaded windows."""
    x+=.39
    m.tablet(x-.357,0,10.026,.676,width,3.832,LIME)
    for z,h in ((10.126,.267),(10.572,.144),(13.293,.152),(13.648,.309)):
        m.tablet(x,0,z,.366,width+.263,h,BEAM,.016)
    closer=[-width*.5+.041]
    for y in windows:
        closer.extend([y-1.12,y+1.12])
        pair(m,x+.079,y,10.961,y==lit)
    closer.append(width*.5-.041)
    for y in closer:
        m.tablet(x+.048,y,10.128,.218,.211,3.62,TAR)
        m.tablet(x-.153,y,10.005,.984,.285,.291,OAK,.033)
        m.loft([[(a,y+u,z-u2) for u,u2 in ((-.099,.068),(.099,.068),
                (.099,-.068),(-.099,-.068))] for a,z in
                ((x-.486,9.078),(x+.249,10.062))],OAK)
    for i,(a,b) in enumerate(zip(closer,closer[1:])):
        if i%2==0 and b-a>.61:
            truss(m,x+.092,a,10.679,b,13.339,.176,OAK)
            truss(m,x+.124,b,10.679,a,13.339,.189,BEAM)
        for k in range(3):
            m.tablet(x+.079,a+(k+1)*(b-a)*.25,13.597,.734,.121,.207,TAR)


def landing(m,rng):
    # Sluice keeper's walk along the south-facing wall below the loft.
    hatch(m,0,.27,5.906,2.15)
    for side in (-1,1):
        pair(m,.094,3.25*side,6.244,side==1)
    m.tablet(.069,0,5.335,.539,10.387,.311,ASH)
    m.tablet(1.915,0,5.434,.293,10.626,.344,BEAM)
    for y in (-4.83,-2.41,0,2.41,4.83):
        m.tablet(1.016,y,5.504,2.587,.244,.289,OAK,.028)
        m.loft([[(x,y+a,z-a2) for a,a2 in ((-.12,.118),(.12,.118),
                (.12,-.118),(-.12,-.118))]
                for x,z in ((-.056,3.087),(1.859,5.544))],BEAM)
        m.tablet(1.981,y,5.418,.213,.217,1.615,OAK)
        m.tablet(1.981,y,6.827,.262,.266,.068,IRON)
        m.tablet(1.981,y,7.007,.269,.273,.087,BEAM)
        for h in (5.467,5.649):
            axial(m,y,h,[(2.107,.048),(2.138,.035)],IRON,8)
    for k in range(39):
        m.tablet(1.051,(k-19)*.267,5.781,2.139,.259,rng.uniform(.099,.123),
                 rng.choice(BOARDS),.008)
    for y in (-4.83,4.83):
        m.tablet(1.,y,6.812,2.081,.152,.124,OAK)
    for side in (-1,1):
        m.tablet(1.982,side*3.101,6.829,.163,3.87,.147,OAK)
        for j in range(8):
            m.tablet(1.981,side*(1.154+j*.47),5.941,.076,.077,.896,BEAM,.008)
        m.tablet(1.981,side*3.01,5.917,.139,3.883,.143,BEAM)
    # Open hoist gate, a hemp fall and hand-fitted sheave below the eave.
    m.tablet(1.482,.26,9.348,3.249,.187,.237,TAR)
    m.loft([[(x,.258+a,z-a2) for a,a2 in ((-.091,.063),(.091,.063),
            (.091,-.063),(-.091,-.063))]
            for x,z in ((.0,8.537),(1.442,9.378))],BEAM)
    m.tube([(2.798,.26,9.446),(2.798,.26,8.96)],.053,IRON,8)
    axial(m,.26,8.876,[(2.709,.186),(2.747,.206),(2.821,.206),
          (2.881,.193)],OAK)
    m.tube([(2.826,.441,7.538),(2.826,.448,8.862),(2.826,.362,9.034),
            (2.826,.236,9.064),(2.826,.063,8.861),(2.821,.058,6.478)],
           .034,"36_127_96_62",8)
    m.tube([(2.82,.058,6.592),(2.82,.058,6.413),(2.82,.163,6.356),
            (2.82,.241,6.438),(2.82,.237,6.526)],[.026,.032,.031,.026,.009],IRON,8)


def gables(m,rng):
    # A twin-gabled grain loft stands one storey above the main drive.
    ridge,eave,runout,rise = -5.,13.961,5.947,7.58
    peak=eave+rise
    for side in (-1,1):
        def point(u,v,h):
            return (ridge+side*(runout-u),v-7.586,eave+rise*u/runout+h)
        pitch(m,rng,point,runout,15.172,21,39)
        y=7.526*side
        m.loft([[(ridge,a,peak),(ridge+5.775,a,eave-.144),(ridge-5.775,a,eave-.144)]
                for a in (y-.196,y+.196)],BLOCK)
        for i in (-1,1):
            for j in range(11):
                x=ridge+i*(j+.5)*.527
                z=peak+.287-j*.672
                m.tablet(x,y,z-1.127,.534,.435,1.139,rng.choice(STONE),.015)
                m.tablet(x,y,z,.566,.507,.146,CAP,.016)
        m.turn(ridge,y,peak+.15,[(0,.109),(.219,.256),(.557,.161),(.613,.197),
               (.742,.111),(1.035,.139),(1.943,.018)],LEAD,12)
        m.tube([(ridge,y-.29,peak+1.466),(ridge,y+.29,peak+1.466)],.045,LEAD,8)
        # Narrow attic light on each gable directly over the grain store.
        k=len(m.p)
        pair(m,.262,0,14.75,False)
        lancet(m,.26,0,17.451,.426,1.83,PANE)
        m.p[k:]=[(ridge-side*v,y+side*x,z) for x,v,z in m.p[k:]]
        x=ridge+runout*side
        m.tube([(x,-7.575,eave),(x,7.575,eave)],.129,LEAD,10)
    m.tube([(ridge,-7.64,peak+.046),(ridge,7.64,peak+.046)],.17,LEAD,13)
    for y in (-4.734,2.36):
        x=-5.72
        m.tablet(x,y,19.35,1.159,.871,3.269,BLOCK)
        for h in (21.79,22.512):
            m.tablet(x,y,h,1.369,1.021,.209,CAP)
        m.tablet(x,y,22.704,1.473,1.177,.119,ASH)
        for s in (-1,1):
            m.turn(x+s*.272,y,22.782,[(0,.211),(.142,.218),(.196,.163),
                   (.714,.157),(.794,.233),(.862,.172),(.826,.113),(.633,.101)],
                   "35_97_66_46",12)


def mill():
    m=Carving()
    rng=Random(581)
    m.tablet(-5.,0,-4.1,10.,14.,14.34,BLOCK,.069)
    m.tablet(-5.,0,-2.5,10.741,14.593,3.739,DIM,.141)
    m.tablet(-5.,0,1.066,10.883,14.771,.298,ASH,.062)
    for s in (-1,1):
        for d in (-1,1):
            for i in range(19):
                a,b=(.741,.561) if i%2 else (.557,.876)
                m.tablet(-5+s*(5.112-a*.5),d*(7.069-b*.5),1.342+i*.464,
                         a,b,.456,rng.choice(STONE),.038)
    # Four different elevations. Local +X always points away from the building
    # until the entire group is rotated into its wall plane.
    for side in (1,-1):
        first=len(m.p)
        timber(m,0,14.656,(-5.11,-1.61,1.61,5.11),-1.61 if side==1 else None)
        if side==1:
            pair(m,.089,-5.72,5.677,False)
            pair(m,.089,5.53,3.677,False)
        else:
            hatch(m,.059,-.91,6.326)
            for y in (-4.18,3.915):
                pair(m,.084,y,6.648,y>0)
        if side<0:
            m.p[first:]=[(-10-x,-y,z) for x,y,z in m.p[first:]]
        first=len(m.p)
        timber(m,0,10.843,(-3.421,0.,3.421),0 if side<0 else None)
        if side<0:
            landing(m,rng)
        else:
            pair(m,.085,-1.88,6.28)
            pair(m,.085,1.88,6.28)
        m.p[first:]=[(-5-side*y,side*(7+x),z) for x,y,z in m.p[first:]]
    gables(m,rng)
    wheel(m,rng)
    leat(m)
    return m


def build():
    result={}
    for name,kit in (("ValeHighArch",bridge(True)), ("ValeMarketBridge",bridge(False)),
                     ("ValeMill",mill())):
        result[name]=[kit.finish(name)]
    return result
