"""Windward face of the prison yard.

The walkers stay on the paved side of the coping. The salt-eaten cargo
derrick, its guys and the end of the old landing are on the far side.
Everything is measured from the same door sill as ValeYardCourt.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random
from mathutils import Vector as V
from Keep import Carving, circle, pointed
from ValeCathedral import place
from ValeGaol import IRON, RUST, EDGE, SCALE, OAK, RIB, SLATE, WALL, WAX
from ValeGaol import BRASS, LEATHER, crock, keys, quill, docket, register, warrant, wet_patch, INK, SEAL
from ValeRites import candle
from ValeRavens import roost
from ValeYardCourt import ROCK, FERN

HEMP = "56_125_101_70"
CABLE = "56_80_66_50"
DRIFT = ("33_105_86_66", "33_87_66_52", "33_91_81_66", "33_118_86_57")
BARK = "33_55_46_36"
DYE = ("56_107_34_29", "56_119_37_32", "56_99_30_26")
BRAID = "56_153_105_57"
PEWTER = "34_109_101_84"
DRY = ("80_93_74_44", "80_107_91_57", "80_128_116_79")
Z = V((0, 0, 1))
Y = V((0, 1, 0))


def beam(m, a, b, w, d, dye, wear=.01, split=0.):
    """Chamfered rectangular section with an optionally splintered end."""
    a, b = V(a), V(b)
    axis = (b-a).normalized()
    r = axis.cross(Y if abs(axis.z) > .91 else Z).normalized()
    s = axis.cross(r)
    x, y, k = w*.5, d*.5, min(wear, w*.21, d*.21)
    section = [(x-k,y), (-x+k,y), (-x,y-k), (-x,-y+k),
               (-x+k,-y), (x-k,-y), (x,-y+k), (x,y-k)]
    rings = []
    for i, (p, scale) in enumerate(((a, .88), (a+axis*k, 1.), (b-axis*k, 1.), (b, .86))):
        rings.append([tuple(p+(u*r+v*s)*scale+
                            axis*(split*sin(j*14.7) if i>1 else 0.))
                      for j, (u,v) in enumerate(section)])
    m.loft(rings, dye)


def bolt(m, x, y, z, size=.019):
    m.tube([(x,y+.017,z),(x,y-.009,z),(x,y-.017,z)],
           [size*1.4,size*1.4,size*.83], EDGE, 6)


def lash(m, x, y, z, r, count, rng):
    for i in range(count):
        h=z+.022*i
        m.tube([(x+r*cos(t),y+r*sin(t),h+.009*sin(t+.14*i)) for t in circle(14)],
               .013, HEMP if i%3 else CABLE, 5, True, axis=(0,0,1))
    # Bights open out into separate fibres over the first few inches.
    for i in range(5):
        a=rng.uniform(-.52,.3)
        b=rng.uniform(.09,.29)
        path=[(x+a*u*b+.007*sin(i+u*19),y-r-u*.057+.008*cos(i+u*19),
               z+.014-u*b) for u in (j/8 for j in range(9))]
        m.tube(path, [.0045-.0035*j/8 for j in range(9)], HEMP, 4)


def line(m, a, b, sag, radius=.017):
    a, b = V(a), V(b)
    path=[a.lerp(b,u)-Z*(4.*sag*u*(1.-u)) for u in (j/20 for j in range(21))]
    m.tube(path, radius, CABLE, 7)
    # Thin laid strand catching the grazing light along the upper side.
    d=(b-a).normalized()
    right=d.cross(Z).normalized()
    up=right.cross(d)
    m.tube([a.lerp(b,u)-Z*(4.*sag*u*(1.-u))+
            (cos(t)*right+sin(t)*up)*radius for u,t in
            ((j/99, j*1.12) for j in range(100))],radius*.23,HEMP,4)


def cloth(m, rng, x, y, z, w, drop, pull):
    """Spoiled red wool with a rolled edge and longitudinal tears.

    Adjacent panels sample the same surface until each split. The
    remnants of the braid follow the turn of the windward hems.
    """
    count = 32
    depths = [.48+.26*cos(13*u+.41)**2+.23*sin(6.7*u+.52)**2
              +rng.uniform(-.096,.088) for u in (i/count for i in range(count+1))]
    for j in (2,10,11,23,28):
        depths[j]*=.68
    def point(u,v,t):
        billow=(.038*sin(24*u+3*v)+.025*cos(49*u-v*5+.26)+
                v*.102*sin(9*v+7*u))
        return (x+w*u+pull*v**1.74, y+t-billow-.03-.145*v*v,
                z-drop*v-.09*sin(pi*u)-.031*cos(17*u+8*v)*v)
    for i in range(count):
        dye=BRAID if i in (1,2,29,30) else rng.choice(DYE)
        rings=[]
        for j in range(18):
            section=[]
            for k,t in ((0,0),(1,0),(1,.006),(0,.006)):
                u=(i+k)/count
                v=(j/17)*depths[i+k]
                if j>10:
                    u+=.009*(.5-k)*((j-10)/7)**3
                section.append(point(u,v,t))
            rings.append(section)
        m.loft(rings,dye)
        if i%3==0:
            for _ in range(2):
                u=rng.uniform(.15,.85)
                v=(1.-u)*depths[i]+u*depths[i+1]
                s=(i+u)/count
                extent=rng.uniform(.02,.095)
                m.tube([point(s,v+dv,.002) for dv in (-.016,.014,extent)],
                       [.0037,.0025,.0008],dye,3,axis=(0,1,0))
    m.tube([(x-.083,y,z),(x+w+.083,y,z)],.036,SCALE,8,axis=(0,1,0))
    for i in range(6):
        a=x+w*i/5
        m.tube([(a,y+.048*cos(t),z-.048+.104*sin(t)) for t in circle(10)],
               .008,PEWTER,5,True)
        bolt(m,a,y-.062,z-.073,.012)


def derrick(m,rng):
    """The old offloading frame projects from two corbelled timber pockets."""
    with place(m,4.59,12.86):
        for side in (-1,1):
            x=.56*side
            beam(m, (x,-.91,-.34),(x,1.12,-.28),.249,.264,DRIFT[1],split=.07)
            beam(m, (x,-.74,-2.28),(x,.991,-.33),.181,.205,OAK[0])
            if side>0:
                for j in range(4):
                    beam(m, (-.84,.161+j*.218,-.14),
                         (.77+.065*sin(j*7),.149+j*.218,-.11),
                         .209,.117,DRIFT[j],split=.056)
            beam(m, (x,.36,-.22),(.034*side,0,1.66),.158,.19,DRIFT[2])
        beam(m, (0,0,-2.56),(0,0,2.89),.284,.277,OAK[2],split=.034)
        # Old strips of pitch and exposed grain beneath the binding.
        for j in range(15):
            x=rng.uniform(-.12,.12)
            z=rng.uniform(-.15,2.55)
            m.tube([(x,-.137,z), (x+.005,-.138,z+.09),
                    (x+.008,-.137,z+rng.uniform(.12,.355))],
                   [.002,.004,.001],rng.choice((BARK,DRIFT[3])),4,axis=(0,1,0))
        for h in (-.15,.38,1.286,2.34,2.762):
            m.tablet(0,0,h,.314,.311,.09,IRON,.007)
            for x in (-.099,.099):
                bolt(m,x,-.155,h+.045)
        a=V((.367,-.085,2.364))
        b=V((-1.634,.884,3.186))
        beam(m,a,b,.192,.213,DRIFT[3],split=.048)
        beam(m,(0,.033,1.224),(-.98,.576,2.923),.169,.168,DRIFT[0])
        lash(m,0,0,1.597,.183,5,rng)
        lash(m,0,0,2.17,.181,6,rng)
        # Wheel with peg ends, brake pin and two iron-bound cheeks.
        y=-.264
        x,z=0.,1.022
        for r,d,mat in ((.413,.037,DRIFT[0]),(.451,.013,EDGE),(.378,.012,RUST)):
            m.tube([(x+r*cos(t),y,z+r*sin(t)) for t in circle(29)],
                   d,mat,7,True,axis=(0,1,0))
        for t in circle(9):
            c,s=cos(t),sin(t)
            beam(m,(0,y,z),(.416*c,y,z+.416*s),.042,.052,OAK[1],.006)
            bolt(m,.403*c,y-.028,z+.403*s,.013)
            if c<.7:
                m.tube([(.41*c,y,z+.41*s),(.49*c,y,z+.49*s),(.527*c,y,z+.527*s)],
                       [.025,.022,.029],DRIFT[3],7,axis=(0,1,0))
        m.tube([(0,h,z) for h in (.26,.23,-.237,-.301,-.342,-.38)],
               [.066,.085,.085,.117,.106,.051],SCALE,12)
        bolt(m,0,-.38,z,.035)
        # A closed pair of sheaves hanging below the end of the arm.
        for x,y,z,r in ((-1.448,.796,2.921,.162),(-1.417,.861,1.339,.113)):
            m.tube([(x,y-.094,z),(x,y+.091,z)],r*.41,IRON,10)
            for s in (-1,1):
                dy=y+.067*s
                m.tube([(x+r*cos(t),dy,z+r*sin(t)) for t in circle(18)],
                       r*.18,EDGE,6,True,axis=(0,1,0))
                beam(m,(x,dy,z-r*1.16),(x,dy,z+r*1.19),r*.65,r*.23,DRIFT[3])
            bolt(m,x,y-.094,z,.037)
        for k in (-1,1):
            line(m,(-1.449+k*.142,.796,2.973),(-1.418+k*.099,.856,1.323),.032)
        line(m,(-1.415,.844,1.225),(-1.295,.965,-6.04),.24,.024)
        line(m,(-1.388,.793,3.044),(.097,.196,.788),.146,.024)
        line(m,(0.,0.,2.615),(1.41,-.679,.944),.166)
        line(m,(0.,0.,2.666),(1.391,-.697,.925),.251,.012)
        cloth(m,rng,.057,-.039,2.487,.839,2.017,.292)
        for i in range(7):
            u=i*.018
            m.tube([(-1.288+.02*sin(j*.53+i),.963+.026*cos(j*.53+i),
                     -5.94-j*(.032+u*.19)) for j in range(12)],
                   [.009-.0007*j for j in range(12)],HEMP if i%3 else CABLE,4)


def leaf(m,p,d,w,dye):
    """Creased leaf with its own underside and a slender midrib."""
    tip=V(d)
    across=V((-tip.y,tip.x,.03*tip.z)).normalized()*w
    ridge=tip.cross(across).normalized()*w*.25
    a=V(p)
    m.loft([[a+tip*u-k*across, a+tip*u+k*ridge,
             a+tip*u+k*across, a+tip*u-k*ridge*.27]
            for u,k in ((0,.13),(.39,1.),(.96,.065))],dye)


def fern(m,rng,x,y,z,scale):
    with place(m,x,y,z,angle=rng.random()*tau,scale=scale):
        for k in range(5):
            with place(m,0,0,angle=k*tau/5+rng.uniform(-.43,.43)):
                h=rng.uniform(.185,.38)
                r=rng.uniform(.21,.406)
                def tip(t):
                    return (r*t,.022*sin(4.*t),h*t*(2.319-1.61*t)-.035)
                m.tube([tip(i*.125) for i in range(9)],
                       [.005-.00049*i for i in range(9)],FERN[0],4,axis=(0,1,0))
                for j in range(1,7):
                    t=.171+.112*j
                    size=(1.-.77*t)*rng.uniform(.088,.124)
                    for s in (-1,1):
                        leaf(m,tip(t+.027*s),(.048,size*s,.033-.046*t),
                             size*.194,rng.choice(DRY if k==0 else FERN))


def ivy(m,rng,x,y,z,h):
    # Thin stems of ivy in the wind-raked joints and down the back wall.
    for b in range(3):
        drift=rng.uniform(-.225,.225)
        sag=h*(1.-.23*b)
        def node(t):
            return (x+.06*sin(8*t+b)+drift*t, y+.031*sin(7*t+2*b), z-sag*t)
        n=max(9,round(13*sag))
        m.tube([node(i/n) for i in range(n+1)],.007,BARK,4)
        for j in range(n):
            t=(j+.5)/n
            s=(-1)**(j+b)
            a=rng.uniform(.071,.117)*(1.-.34*t)
            leaf(m,node(t),(a*s,-.058,-.058),a*.49,rng.choice(FERN))


def votive(m,rng,x,y):
    """Short guttered candles in old iron pans along the lip."""
    with place(m,x,y,.488,angle=rng.uniform(-.2,.2)):
        m.turn(0,0,0,[(0,.115),(.026,.136),(.035,.134),(.04,.123),(.03,.109)],IRON,13)
        for j in range(4):
            x,y=.055*cos(j*pi/2),.055*sin(j*pi/2)
            h=rng.uniform(.051,.208)
            r=rng.uniform(.022,.037)
            m.turn(x,y,.03,[(0.,r*1.26),(.022,r),(h*.86,r),
                            (h,.93*r),(h-.012,.53*r)],WAX,9)
            m.tube([(x,y,.021+h),(x+.008,y,.052+h)],.003,SCALE,4)
            for a in circle(4):
                k=rng.uniform(.32,.81)
                m.tube([(x+r*cos(a),y+r*sin(a),.024+h*f) for f in (k,k+.055,.983)],
                       [.004,.009,.005],WAX,4)
        for j in range(6):
            a=j*2.33
            m.turn(.126*cos(a),.125*sin(a),-.004,
                   [(0,rng.uniform(.024,.044)),(.016,.016)],WAX,6)


def remnants(m,rng):
    # A second small cloth on the windward side, still lashed to a
    # cracked length of ash. The old frame lies half in the ravine.
    with place(m,-5.827,12.84,angle=.13):
        beam(m,(0,0,-3.18),(-.161,0,2.56),.172,.195,DRIFT[1],split=.119)
        for j in range(5):
            u=rng.uniform(-.06,.06)
            m.tube([(-.145+u,-.083,2.323),(-.168+u,-.085,2.43),
                    (-.186+u,-.092,rng.uniform(2.52,2.73))],
                   [.009,.018,.003],OAK[2],5)
        cloth(m,rng,-.229,-.08,2.116,.76,2.28,.56)
        for h in (1.78,.646):
            lash(m,-.104-.025*h,0,h,.125,5,rng)
        line(m,(-.141,-.08,1.903),(2.601,.087,-.392),.61,.014)
        for j in range(5):
            x=.15+j*.203
            d=rng.uniform(.83,1.86)
            beam(m,(x,-.775,-.37),(x,d,-.44*d),.19,.097,DRIFT[j%4],split=.118)
            if j in (0,3):
                beam(m,(x,-.86,-2.37),(x,.74,-.521),.211,.205,DRIFT[2])
        beam(m,(-.37,.118,-.372),(2.73,.087,-.461),.214,.228,DRIFT[1],split=.058)
        for j in range(5):
            x=1.3+.241*j
            beam(m,(x,.147,-.416),(x-.044,.89+sin(j)*.11,-2.59+.51*cos(j)),
                 .203,.08,OAK[j%4],split=.144)
        beam(m,(1.16,.306,-.939),(2.48,.341,-.707),.125,.153,IRON)
        line(m,(1.03,.038,-.276),(2.79,.02,-.357),1.75)
    # Old iron staples and pintles bedded in the wall. Offset from the
    # upper chain so the silhouette remains open from the lower postern.
    for j in range(-2,3):
        x=3.015*j
        with place(m,x,12.17):
            for z in (.526,.853):
                m.tablet(0.,-.25,z,.386,.046,.078,IRON,.01)
                for a in (-.14,.14):
                    bolt(m,a,-.276,z+.038)
            m.tablet(0,-.26,.567,.107,.073,.33,SCALE,.017)
            m.tube([(0,-.251,.754),(0,-.355,.754)],.034,EDGE,9)
            m.tube([(.097*cos(t),-.344+.018*cos(t),.678+.087*sin(t))
                    for t in circle(15)],.013,RUST,6,True,axis=(0,1,0))
            m.turn(0,0,1.059,[(0,.151),(.029,.154),(.044,.143)],PEWTER,8)
            if j in (-1,1):
                lash(m,0,0,1.087,.137,3,rng)
        # Projecting granite footings descending to the broken bedrock.
        for k in range(6):
            w=.54+.056*k
            with place(m,x,12.31,-.737-.407*k,angle=rng.uniform(-.06,.06)):
                m.tablet(0.,0.,0.,w,.94+.096*k,.396,rng.choice((RIB,SLATE,WALL)),.047)
        if j:
            ivy(m,rng,x+.208,12.873,-.327,rng.uniform(1.77,2.89))
    for s in (-1,1):
        # Split shoring lies flush against the outside of the rail.
        for i in range(4):
            x=s*(3.128+i*.611)
            beam(m,(x,12.592,-3.33),(x+.073,12.529,.563+.11*cos(i)),
                 .162,.177,DRIFT[i],split=.058)
        beam(m,(3.06*s,12.72,-.49),(5.96*s,12.745,.079),.154,.129,OAK[1])
        for h in (.052,-.53,-1.02):
            beam(m,(2.947*s,12.477,h),(5.94*s,12.483,h-.04),.146,.138,OAK[2])
        for y in (5.73,10.974):
            with place(m,s*6.044,y,angle=-s*pi*.5):
                ivy(m,rng,0,-.235,.501,.375)
        for x in (4.806,3.353,5.231):
            ivy(m,rng,s*x,11.939,.516,.48)
        for x,y,h in ((5.485,1.879,.88),(5.227,7.981,1.09),
                      (5.556,9.766,1.25),(4.892,11.717,1.1),
                      (3.298,11.696,.83),(2.64,11.752,.54)):
            fern(m,rng,s*x,y,.004,h)
        for y in (1.773,4.988 if s<0 else 6.83,7.537,10.06):
            votive(m,rng,s*5.933,y)
    for x in (-5.514,-5.156,-4.674,4.442,3.479,3.852,4.134):
        votive(m,rng,x,12.069)


def broken_face(m,rng):
    """Shelves of dipping fractured basalt with a second, finer spall scale."""
    def flake(x,y,z,width,depth,rise,n=7):
        # Seven or eight close angular changes along the lip, followed
        # by a long fracture down into the underlying mass.
        shear=rng.uniform(-.45,.45)
        dip=rng.uniform(-.611,.211)
        turn=rng.uniform(-.67,.67)
        a,b=cos(turn),sin(turn)
        outline=[]
        for t in circle(n):
            u=cos(t)*rng.uniform(.69,1.19)*width
            v=sin(t)*rng.uniform(.72,1.21)*depth
            outline.append((u*a-v*b,u*b+v*a,u*dip+rng.uniform(-.14,.14)*width))
        rings=[]
        for level,k in ((-1.,1.35),(-.325,.91),(-.183,1.03),(-.091,.97),(-.04,.98),(0,.68)):
            rings.append([(x+u*k+shear*level*width,y+v*k-.13*level*depth,
                           z+level*rise+h) for u,v,h in outline])
        m.loft(rings,rng.choice(ROCK))
    # Dark ledges right under the parapet. Leave an uninterrupted cut
    # down the centre, between the two projecting wings of the outcrop.
    for side in (-1,1):
        for _ in range(42):
            x=side*rng.uniform(2.95,7.16)
            y=rng.uniform(12.08,13.16)
            flake(x,y,rng.uniform(-3.09,-.73),rng.uniform(.15,.59),
                  rng.uniform(.47,.91),rng.uniform(4.,9.))
        for i in range(37):
            x=side*rng.uniform(5.94,6.97)
            y=.298*i+rng.uniform(.5,1.01)
            flake(x,y,rng.uniform(-1.876,-.288),rng.uniform(.76,1.26),
                  rng.uniform(.35,1.01),rng.uniform(5.,13.))
        for j in range(18):
            x=side*rng.uniform(.11,4.75)
            flake(x,rng.uniform(11.97,12.295),rng.uniform(-1.18,-.702),
                  rng.uniform(.27,.712),.379,rng.uniform(2.5,5.78))
    # Follow the same ridges as ValeYardCourt.ridge. Let the joints
    # meander instead of laying another ring of columns in front.
    for row,rad in enumerate((39.,68.,113.)):
        for j in range(6,55):
            t=(j/60-.5)*4.78+.007*row
            if abs(t)<.273 or abs(t+.652)<.122:continue
            r=rad*(1+.13*sin(t*6.+row)+.048*sin(t*23.))
            h=(-6,1.2,9.)[row]+(6,10,20)[row]*(.62*sin(t*4.8-1.5+row)
                    +.28*cos(14*t-row)+.27*sin(22*t+row))
            for i in range(5 if row<2 else 3):
                u=t+rng.uniform(-.046,.046)
                d=r-rad*(.064+.016*i)
                z=h+rad*(rng.uniform(-.015,.042)-.039*i)
                flake(d*sin(u),6.+d*cos(u),z,rng.uniform(.011,.044)*rad,
                      rng.uniform(.02,.046)*rad,.23*rad+10.,6)


def blackthorn(m,rng):
    """A wind-pruned thorn rooted in the outer face of the west wall."""
    def twig(x,y,z,direction,length,r,n):
        a=V((x,y,z))
        d=V(direction).normalized()
        b=a+d*(length*.42)+V((.01,-.05,.09))*length
        c=a+d*(length*.74)+V((.07,.04,.074))*length
        end=a+d*length
        m.tube([a,b,c,end],[r,r*.87,r*.62,r*(.53 if n else .12)],BARK,6 if n>1 else 4)
        if n==0:return
        for j in range(3):
            v=(d+V((rng.uniform(-.66,.86),rng.uniform(-.56,.67),rng.uniform(-.47,.71))))
            v.z=max(-.32,v.z)
            p=(end,c,b)[j]
            twig(*p,v,length*rng.uniform(.43,.71),r*(.63 if j==0 else .45),n-1)
    with place(m,-6.99,10.84,-1.561):
        for t in circle(7):
            a,b=cos(t),sin(t)
            m.tube([(0.,0.,.486),(.23*a,.23*b,.361),
                    (.669*a,.669*b,.331),(.96*a,.96*b,-.372)],
                   [.136,.107,.067,.028],BARK,7)
        m.tube([(0,0,-.761),(-.044,0,.427),(-.27,.06,1.265),
                (-.227,.038,1.762),(-.651,.276,2.574),(-.824,.381,3.136)],
               [.305,.251,.207,.176,.129,.081],BARK,13)
        twig(-.824,.381,3.136,(-.56,.081,.94),1.118,.084,4)
        twig(-.261,.044,1.814,(-.831,-.39,.36),1.18,.113,4)
        twig(-.654,.278,2.553,(.31,.721,.51),1.08,.089,4)
        twig(-.573,.247,2.384,(-.66,-.28,.319),1.13,.079,3)


# Close-up reliefs and the effects left in the warder's care.
GOLD = "59_192_142_78"
BRONZE = "59_108_77_47"
GARNET = "68_128_26_21"
ENAMEL = "62_36_57_58"
PATINA = "59_66_84_67"
SALT = "54_167_162_132"


def coin(m,x,y,z,r,dye=BRASS,face=False):
    """Halfpenny with a milled edge and the seven points of the keep badge."""
    with place(m,x,y,z,scale=r):
        m.turn(0,0,0.,[(0.,.94),(.046,1.),(.122,1.),(.146,.91),(.118,.84)],dye,14)
        m.turn(0,0,.116,[(0.,.698),(.045,.681)],GOLD if face else BRONZE,14,.44)
        m.turn(0,0,.162,[(0.,.205),(.096,.13)],GARNET if face else dye,8)


def jewel(m,x,y,z,r,dye):
    # The local front faces -Y.
    m.tube([(x,y,z),(x,y-r*.45,z),(x,y-r*.79,z)],
           [r,r*.88,r*.51],dye,8,axis=(0,0,1))


def chaplet(m,rng,path,count,r):
    pts=[path(j/count) for j in range(count+1)]
    m.tube(pts,r*.24,CABLE,4,axis=(0,1,0))
    for i,(x,y,z) in enumerate(pts):
        a=r*rng.uniform(.86,1.05)
        dye=GOLD if i%6==0 else rng.choice((GARNET,LEATHER[1],BRONZE))
        m.turn(x,y,z-a,[(0.,a*.45),(.87*a,a),(1.22*a,a*.99),(2*a,a*.365)],dye,6)


def sill(m,rng):
    # The gate buttress has a 45 cm projection above the battered plinth.
    # Chamfer and split the edge independently from the masonry below.
    for j in range(3):
        x=(j-1)*.379
        m.tablet(x,0,0,.375,.451,.049,DRIFT[j],.007)
        for i in (-1,1):
            for k in (-1,1):
                m.turn(x+.156*i,.189*k,.046,[(0,.008),(.006,.006)],RUST,7)
        for i in range(6):
            u=x+rng.uniform(-.171,.171)
            d=rng.uniform(.008,.087)
            m.tube([(u,-.226,.017),(u,-.221,.049),(u+.003,-.224+d,.048)],
                   [.002,.003,.0007],BARK,4)
    for x in (-.476,.476):
        m.tablet(x,-.227,-.213,.074,.032,.278,IRON,.006)
        m.tablet(x,-.189,.043,.074,.091,.016,IRON,.004)
        for h in (-.151,-.019,.031):
            bolt(m,x,-.243,h,.011)


def memorial(m,rng):
    """Sheltered niche. The central boss matches the crest over the arch."""
    sill(m,rng)
    # Tracery, fluted shafts and the hooked hood mould.
    for s in (-1,1):
        rings=[]
        for i in range(23):
            a,h=pointed(.397,.411,i/22)
            rings.append([(s*a,v,d) for v,d in
                          ((.021,.053),(.089,.053),(.089,h+.457),(.021,h+.457))])
        m.loft(rings,"33_66_41_32")
        for r,t,d,g,mat in ((.417,.437,.001,.037,OAK[1]),
                            (.384,.411,-.023,.014,BRONZE),
                            (.365,.384,-.033,.005,GOLD),
                            (.312,.325,.001,.021,DRIFT[1])):
            m.tube([(s*x,d,.447+z) for x,z in
                    (pointed(r,t,i/20) for i in range(21))],g,mat,7,axis=(0,1,0))
        for j in range(3):
            x=s*(.353+j*.047)
            m.turn(x,-.009,.046,[(0,.039),(.059,.037),(.081,.029),
                                 (.312,.019),(.349,.036),(.411,.032)],BRONZE if j==1 else OAK[3],8)
        for h in (.115,.419):
            m.tablet(s*.403,-.006,h,.194,.152,.03,BRASS,.006)
        for j in range(7):
            x,z=pointed(.42,.44,(j+.4)/7)
            jewel(m,s*x,-.035,.447+z,.011,GOLD)
        # Small pointed recesses flank the central roundel.
        for k in (-1,1):
            m.tube([(s*.217+k*x,-.017,.311+z) for x,z in
                    (pointed(.083,.142,j/11) for j in range(12))],.009,BRASS,6,axis=(0,1,0))
            m.tube([(s*.217+.083*k,-.017,.071),(s*.217+.083*k,-.017,.31)],
                   .009,BRASS,6)
        with place(m,s*.219,-.021,.279,angle=-pi*.5):
            m.rosette(0,0,0,.048,4,PATINA,.173,22)
    with place(m,0,-.028,.458,angle=-pi*.5):
        m.tube([(-.057,0.,0.),(-.019,0.,0.)],.169,ENAMEL,29,axis=(0,1,0))
        m.rosette(0,0,0,.185,0,BRONZE,.079,33)
        m.rosette(.007,0,0,.165,0,GOLD,.038,32)
        m.rosette(.008,0,0,.145,7,BRASS,.072,56)
        m.rosette(.017,0,0,.093,7,GOLD,.057,49)
    for i,t in enumerate(circle(14)):
        a,b=sin(t),cos(t)
        r=.284 if not i%2 else .233
        if b<0 and abs(a)>.31:r=.217
        m.loft([[(a*k+b*u,v,.458+b*k-a*u) for u,v in
                 ((-w,-.025),(0.,-.043),(w,-.025),(0.,-.006))]
                 for k,w in ((.192,.005),(.207,.016),(r,.0013))],
               GOLD if i%2 else BRONZE)
    jewel(m,0.,-.057,.458,.046,BRASS)
    jewel(m,0.,-.089,.458,.028,GARNET)
    chaplet(m,rng,lambda t:((t-.5)*.785,-.09-.041*sin(t*pi),
                            .426-.278*sin(pi*t)+.036*sin(t*2*pi)),46,.0114)
    with place(m,.003,-.134,.116,angle=-pi*.5):
        m.rosette(0,0,0,.043,5,GOLD,.164,25)
    # Half-spent tapers, one fresh votive, pennies wedged in the cold wax.
    for k,(x,y,h,r) in enumerate(((-.311,-.157,.265,.041),(.274,-.141,.177,.036),
                                  (-.413,-.109,.148,.037),(.395,-.135,.069,.047),
                                  (-.226,-.112,.109,.032),(.187,-.186,.048,.021))):
        candle(m,x,y,.051,r,h,rng,k<2,True)
    for k in range(8):
        x=rng.uniform(-.158,.15)
        coin(m,x,rng.uniform(-.207,-.144),.05+.0036*(k%2),rng.uniform(.012,.023),
             rng.choice((BRASS,PATINA,GOLD)))
    for x in (-.394,-.319,.369,.285):
        reach=rng.uniform(.065,.143)
        m.tube([(x,-.158,.057),(x+.007,-.209,.056),(x,-.229,.046),
                (x,-.228,.021),(x-.002,-.229,.005),(x,-.202,-reach)],
               [.018,.013,.014,.004,.012,.001],WAX,6)


def ledger(m,rng):
    """Last entry in the gate book. Unsealed correspondence, ink and keys."""
    sill(m,rng)
    with place(m,.019,-.037,.049,angle=pi/2+.086,scale=.945):
        register(m)
    with place(m,-.409,.011,.048,angle=pi/2+.066,scale=.722):
        docket(m,LEATHER[3])
    with place(m,-.394,.015,.125,angle=pi/2-.084,scale=.733):
        warrant(m)
    m.tablet(0,.142,.195,.994,.06,.365,DRIFT[2],.007)
    for j in range(4):
        x=-.322+j*.213
        with place(m,x,.109,.325,angle=.034*sin(j)):
            m.tablet(0.,0.,0.,.192,.058,.159,DRIFT[j],.008)
            m.tube([(0.,.055,.054),(0.,-.078,.054),(0.,-.106,.076)],
                   [.013,.011,.016],IRON,7)
            bolt(m,0.,-.098,.081,.013)
            # Cut groups of tally marks into the oak tally rail.
            for i in range(4 if j!=1 else 2):
                a=-.066+i*.031
                m.tube([(a,-.029,.091),(a+.013,-.03,.146)],.0028,INK,4)
            if j in (0,2):
                m.tube([(-.074,-.029,.107),(.052,-.03,.127)],.0028,INK,4)
    with place(m,-.325,.007,.314,angle=-pi*.5,scale=.537):
        keys(m,4,rng)
    m.turn(.401,-.097,.049,[(0,.078),(.011,.079),(.018,.061),(.058,.059),
                            (.074,.074),(.087,.069),(.087,.049),(.062,.047)],ENAMEL,17)
    m.turn(.401,-.097,.11,[(0,.047),(.007,.048)],"68_18_14_12",15)
    with place(m,.401,-.097,.107,angle=-.65,scale=.823):
        with place(m,-.23,-.365,-1.061):
            quill(m)
    # Stained leather seals and a small wax stamp left beside the book.
    m.turn(.465,.081,.049,[(0,.034),(.017,.033),(.021,.02),(.067,.011),
                           (.104,.029),(.121,.013)],GOLD,11)
    m.tube([(.361,.097,.069),(.321,-.058,.069)],.018,SEAL,8)
    for i in range(6):
        a,b=rng.uniform(.325,.42),rng.uniform(-.207,-.161)
        m.turn(a,b,.049,[(0,.007),(.00086,.005)],"68_33_18_14",6)


def pledge(m,rng,x,side):
    # The two gate-side stanchions carry the ward tokens, each stamped
    # with the same seven points as the old crown.
    with place(m,x,4.508,.0):
        m.tablet(0,-.004,1.343,.079,.019,.219,IRON,.009)
        for z in (1.382,1.526):
            bolt(m,0.,-.026,z,.013)
        m.tube([(0.,-.004,1.425),(0.,-.063,1.422),(0.,-.089,1.457)],
               [.013,.011,.016],EDGE,8)
        for k in (-1,1):
            end=.763 if side==1 else .899
            m.tube([(k*.007,-.062,1.426),(k*.082,-.069,1.295),
                    (k*.074,-.074,1.109),(k*.039,-.038,end+.07),
                    (k*.013,-.038,end+.011)],.006,CABLE if side==1 else HEMP,5)
            for j in range(4):
                z=.916+j*.039 if side==1 else 1.008+j*.023
                u=(z-end-.07)/(1.109-end-.07)
                jewel(m,k*(.039+.035*u),-.038-.035*u-.004,z,.008,
                      GARNET if (j+k)%3 else BRASS)
        if side==1:
            with place(m,0.,-.038,.724,angle=-pi/2):
                m.rosette(0.,0.,.057,.024,0,GOLD,.173,12)
                m.tube([(-.008,0,0),(.007,0,0)],.069,PATINA,17,axis=(0,1,0))
                m.rosette(.008,0.,0.,.063,0,GOLD,.079,20)
                m.rosette(.009,0.,0.,.051,7,BRASS,.115,35)
            jewel(m,0.,-.048,.724,.018,GOLD)
        else:
            with place(m,.0,-.036,.85,angle=-pi*.57,scale=.438):
                keys(m,3,rng)
        for j in range(8):
            x=rng.uniform(-.086,.086)
            z=rng.uniform(.642,1.076)
            m.tube([(x,-.005,z),(x+.001,-.004,z+.037),
                    (x+.008,-.004,z+.105)],[.001,.002,.0006],BARK,3)


def shoe(m,rng,dye):
    """Low welt and caved-in open throat of a wet turnshoe."""
    # Toe points towards -Y, closed heel to the rear.
    def sole(t,k,z):
        v=.155*sin(t)
        return (.061*k*cos(t)*(1.-.13*sin(t)+.09*cos(2*t)),
                v*k,z+.026*max(0.,-sin(t))**5)
    m.loft([[sole(a,k,h) for a in circle(24)]
            for h,k in ((.003,.931),(.008,1.04),(.017,1.025),(.022,.92))],
           LEATHER[3])
    for a in circle(20):
        p=sole(a,1.002,.016)
        q=sole(a+.139,1.002,.016)
        m.tube([p,q],.0018,HEMP,4,axis=(0,0,1))
    rows=[]
    for u,cy,w,d in ((.018,0.,.064,.154),(.035,-.001,.064,.152),
                     (.054,.003,.061,.139),(.067,.019,.058,.087),
                     (.113,.067,.057,.073),(.125,.067,.058,.072),
                     (.144,.069,.053,.065),(.175,.066,.064,.066),
                     (.18,.066,.064,.064),(.178,.066,.057,.06),
                     (.066,.064,.05,.052)):
        rows.append([(w*cos(t)+.009*sin(t*3)*u/.178-.016*(u/.179)**2,
                      cy+d*sin(t)+.008*cos(t*4)*u/.18,
                      u+.015*sin(t*4+.12)*u/.18+.021*(max(0.,-sin(t))**7)*(1.-u/.178))
                     for t in circle(18)])
    m.loft(rows,dye)
    m.tube(rows[7],.004,BARK,5,True,axis=(0,0,1))
    for j in range(4):
        h=.086+j*.018
        m.tube([(-.042,-.002,h),(-.016,-.013,h+.007),(.027,.001,h+.013)],
               .003,CABLE,4,axis=(0,0,1))
        jewel(m,-.041,-.001,h,.005,BRASS)
    for j in (-1,1):
        m.tube([(-.018,-.004,.139),(j*.032,-.024,.16),(j*.041,-.058,.075),
                (j*.028,-.109,.059),(.048*j,-.109,.049)],.0029,HEMP,4,axis=(0,1,0))


def purse(m,rng):
    """Creased hide pinched beneath the cords, belt and copper buckle."""
    def p(t,z,r):
        fold=1.+.132*cos(9*t+z*6.)+.065*sin(4*t)
        return (.011*sin(z*14.)+r*fold*cos(t),.78*r*fold*sin(t),z+.044*r*sin(5*t))
    rows=[ [p(t,h,r) for t in circle(27)] for h,r in
           ((0.,.077),(.019,.118),(.079,.133),(.159,.119),(.202,.058),
            (.229,.039),(.259,.064),(.283,.086),(.287,.077),(.25,.051))]
    m.loft(rows,LEATHER[0])
    m.tube(rows[7],.005,LEATHER[3],4,True,axis=(0,0,1))
    for j in range(3):
        m.tube([p(t,.213+.008*j,.058) for t in circle(18)],.006,HEMP,5,True,
               axis=(0,0,1))
    for j in (-1,1):
        path=[(.01,-.048,.219),(.043*j,-.112,.143),(.064*j,-.112,.081),
              (.083*j,-.091,.051),(.092*j,-.133,.012)]
        m.tube(path,.005,HEMP,5)
        jewel(m,.079*j,-.098,.054,.012,BRASS)
    for h,mat in ((.166,LEATHER[2]),(.178,BRASS)):
        m.tube([(.011+.13*cos(t),.103*sin(t),h-.031*max(0.,-sin(t))) for t in circle(27)],
               .014 if mat==LEATHER[2] else .003,mat,5,True,axis=(0,0,1))
    m.tablet(.0,-.128,.108,.071,.014,.046,BRONZE,.004)
    jewel(m,0,-.137,.129,.013,GOLD)


def mantle(m,rng):
    """A rough fold, draped over the inside of the ledge, weighted by a belt."""
    def p(u,t,b):
        x=.638*(u-.5)
        h=.024*sin(13.*u+2.*t)+.013*cos(34.*u-1.6*t)+.01*cos(41*u+t)
        y=.143-.381*min(1.,t/.462)
        z=.062+.026*sin(pi*min(1.,t/.462))
        drop=max(0.,t-.461)
        return (x+.02*sin(3*t), y-.066*sin(2*drop)-max(0.,-h)*2.*min(1.,drop*9)+b,
                z+h+b-drop*(1.+.12*cos(17*u)+.18*sin(pi*u)))
    for i in range(21):
        dye=BRAID if i in (1,3,18,19) else "56_68_65_50"
        rows=[]
        for j in range(19):
            rows.append([p((i+k)/21,j/18,b) for k,b in
                         ((0.,0.),(1.,0.),(1.,.007),(0.,.007))])
        m.loft(rows,dye)
        for j in range(2):
            a,b,c=p((i+.5*j)/21,1.,0.)
            m.tube([(a,b,c),(a+.006,b-.004,c-.021),
                    (a+.011,b-.01,c-rng.uniform(.034,.119))],
                   [.003,.004,.001],dye,4)
    for h in (0.,.014):
        m.tube([(.184*cos(t),.106*sin(t)-.021,.121+h+.011*cos(t*4))
                for t in circle(25)],.011,LEATHER[3],6,True,axis=(0,0,1))
    m.tube([(-.067,-.124,.123),(-.049,-.186,.097),(.021,-.247,.075),
            (.028,-.298,.061),(.03,-.313,-.108)],.016,LEATHER[0],6)
    m.tablet(.029,-.315,-.091,.056,.011,.056,BRASS,.004)
    m.tablet(.029,-.324,-.079,.039,.008,.029,LEATHER[0],.003)
    bolt(m,.031,-.331,-.064,.006)


def effects(m,rng):
    """On a makeshift shelf at the +X side. Keep the ledge inside the rail."""
    with place(m,5.988,4.902,.488,angle=-pi*.5,scale=.945):
        # Three supports fitted against the inside of the return chain.
        for x in (-.853,-.037,.804):
            beam(m,(x,-.152,0.),(x,-.149,.453),.086,.106,DRIFT[1],.009)
            beam(m,(x,.116,0.),(x,.111,.452),.077,.075,DRIFT[2],.006)
            for h in (.039,.361):
                m.tablet(x,-.148,h,.097,.112,.032,IRON,.005)
                bolt(m,x,-.211,h+.017,.012)
        for i in range(3):
            m.tablet(0,(i-1)*.142,.414,1.932,.14,.066,DRIFT[i],.009)
        for i in range(21):
            x=-.939+i*.092
            if i in (1,10,19):
                m.tablet(x,-.19,.394,.053,.061,.09,IRON,.004)
                bolt(m,x,-.221,.437,.01)
            else:
                s=rng.uniform(.006,.029)
                m.tube([(x,-.213,.463),(x+s,-.207,.48),(x+s,-.178,.481)],
                       [.002,.003,.001],BARK,4)
        with place(m,-.502,0.,.48):
            mantle(m,rng)
        with place(m,-.022,.024,.477,angle=.27):
            purse(m,rng)
        for i in range(9):
            coin(m,rng.uniform(-.155,.205),rng.uniform(-.203,-.115),
                 .481+.003*(i%2),.015,BRASS,i==4)
        for i,(x,y,t) in enumerate(((.325,-.029,.368),(.568,.032,-.156))):
            with place(m,x,y,.478,angle=t):
                shoe(m,rng,LEATHER[2-i])
        crock(m,.798,.042,.48,.51,"62_66_91_74")


def runoff(m,rng):
    """Rain channels beneath the lamp plinths. Moss thickens at the stone joints."""
    for s in (-1,1):
        for y in (3.15,8.97):
            with place(m,s*5.7,y,angle=-s*pi*.5):
                # Water hangs under the drip stone and leaves salt rims.
                for j in range(8):
                    u=rng.uniform(-.367,.374)
                    h=rng.uniform(.075,.66)
                    w=rng.uniform(.008,.04)
                    dye=rng.choice(("54_53_58_46","54_62_61_54","54_39_42_37"))
                    rows=[]
                    for k in range(10):
                        a=k/9
                        z=.8-h*a
                        d=u+.008*cos(j+7*a)
                        r=w*(1.-.91*a)*rng.uniform(.75,1.08)
                        rows.append([(d+p*r,q,z) for p,q in
                                     ((-1,-.431),(-.63,-.435),(1,-.431),(1,-.43),(-1,-.429))])
                    m.loft(rows,dye)
                for i in range(18):
                    a=rng.uniform(-.396,.396)
                    h=rng.uniform(.018,.235)
                    r=rng.uniform(.009,.039)
                    m.tube([(a,-.43,h),(a,-.44,h+r*.12),(a,-.445,h+r*.15)],
                           [r,r*.84,r*.4],rng.choice(("54_72_78_42","54_84_89_52",SALT)),6)
                # Blackened hinge straps with a trefoil boss and two pendants.
                for j in (-1,1):
                    x=j*.308
                    m.tablet(x,-.444,.327,.063,.021,.414,IRON,.008)
                    for z in (.376,.479,.527):
                        bolt(m,x,-.454,z,.012)
                    for k in (-1,1):
                        m.tube([(x,-.453,.465),(x+.061*k,-.459,.541),
                                (x+.072*k,-.449,.596),(x+.037*k,-.447,.609),
                                (x+.032*k,-.451,.576)],.011,IRON,6,axis=(0,1,0))
                with place(m,0.,-.455,.482,angle=-pi/2):
                    m.rosette(.004,0.,0.,.176,7,BRONZE,.098,42)
                    m.rosette(.019,0.,0.,.122,7,EDGE,.089,42)
                jewel(m,0.,-.446,.48,.063,IRON)
                jewel(m,0.,-.476,.48,.044,BRASS)
                for j in (-1,1):
                    candle(m,.367*j,-.355,.948,.027,.107 if j==s else .058,
                           rng,False,True)
                wet_patch(m,0,-.647,.001,.465,.175,rng)
                for i in range(5):
                    a=rng.uniform(-.416,.385)
                    wet_patch(m,a,-.844,.002,.041,rng.uniform(.17,.304),rng)
        # Split oak leaves, twig litter, escaped cord and loose gravel.
        # Thin ribbons of silt and chaff stop short of the centre of the walk.
        for x,y,rx,ry in ((2.662,3.677,.326,.321),(4.414,.681,1.063,.202),
                          (5.448,6.49,.242,1.842),(4.73,11.284,.762,.462),
                          (2.824,9.241,.238,.664),(1.87,2.45,.195,.222)):
            for j in range(22):
                u=s*(x+rng.uniform(-rx,rx))
                v=y+rng.uniform(-ry,ry)
                r=.013+rng.random()**2*.064
                t=rng.uniform(-tau,tau)
                if j%2:
                    leaf(m,V((u,v,-.002)),(.143*cos(t),.143*sin(t),.022),
                         r*.55,rng.choice((*DRY,*FERN)))
                else:
                    outline=[(r*cos(a),r*sin(a)*.653) for a in circle(5)]
                    m.loft([[(u+p*k,v+q*k,h+q*.096) for p,q in outline]
                            for k,h in ((.79,-.025),(1.,.004),(.48,.021))],
                           rng.choice((RIB,SLATE,"54_68_64_55")))
            for j in range(3):
                t=rng.uniform(.0,tau)
                u=s*(x+rng.uniform(-rx,rx))
                v=y+rng.uniform(-ry,ry)
                m.tube([(u+cos(t)*i*.044,v+sin(t)*i*.044+.013*cos(i),
                         .007+.017*sin(i*.71)) for i in range(6)],
                       [.008,.006,.005,.006,.003,.001],BARK,4,axis=(0,0,1))


def handbell(m,x,y,z):
    """Small cast bell with a turned lip, swivel eye and clapper."""
    with place(m,x,y,z):
        m.turn(0,0,0,[(0,.073),(.006,.078),(.016,.076),(.022,.067),
                     (.046,.054),(.111,.042),(.121,.034),(.127,.018)],BRONZE,13)
        for h,r in ((.013,.077),(.025,.065),(.089,.047)):
            m.turn(0,0,h,[(0,r),(.006,r+.003)],BRASS,13)
        m.turn(0,0,-.034,[(0,.009),(.013,.021),(.025,.016),(.049,.008)],EDGE,8)
        with place(m,0,0,.139,angle=-pi*.5):
            m.rosette(0,0,0,.021,0,IRON,.35,10)


def ribbons(m,rng,x,y,z,drop):
    """Tokens tied to the eye of an iron staple, torn along the warp."""
    with place(m,x,y,z):
        m.tube([(.036*cos(t),.035*sin(t),.014*sin(2.*t)) for t in circle(12)],
               .012,DYE[0],5,True,axis=(0,0,1))
        for j in range(4):
            angle=(j-1.5)*.082
            d=drop*rng.uniform(.52,1.07)
            k=rng.uniform(2.,8.)
            rows=[]
            for i in range(13):
                u=i/12
                w=.012+.013*sin(pi*u)**2
                rows.append([(.014*(j-1.5)+u*angle+side*w+.031*sin(3*u),
                              .008*j+v-.042*sin(pi*u)+.032*sin(13*u+k)*u,
                              -u*d+.046*side*u**7+.011*sin(pi*u+k))
                             for side,v in ((-1.,0.),(1.,0.),(1.,.005),(-1.,.005))])
            m.loft(rows,DYE[j%3] if j!=2 else BRAID)
            for a in (0,1):
                q,r,h=rows[-1][a]
                m.tube([(q,r,h+.003),(q+.003,r-.004,h-.024),
                        (q+.018,r+.005,h-rng.uniform(.044,.096))],
                       [.0028,.0019,.0007],HEMP,4)


def offerings_at_edge(m,rng):
    # Only the solid lengths of coping carry offerings. Leave the two
    # downward sight lines through the centre bays empty.
    for s in (-1.,1.):
        x=3.015*s
        with place(m,x,12.17,.0):
            ribbons(m,rng,.066*s,-.365,.647,.365 if s>0 else .288)
            m.tube([(-.131*s,-.248,.888),(-.166*s,-.354,.82),
                    (-.169*s,-.373,.763)],.009,IRON,6)
            handbell(m,-.169*s,-.373,.611)
            # Fluted cap and old, peened mounting nails on the weather cap.
            m.turn(0,0,1.098,[(0.,.126),(.041,.107),(.057,.092)],BRONZE,12,.133)
            for a in circle(7):
                m.turn(.191*cos(a),.191*sin(a),1.055,
                       [(0,.017),(.012,.019),(.018,.011)],RUST,7)
    # A blackthorn wreath below the old bronze crest. Trace two twisted
    # canes around the ring before adding the lighter, dry side of the crown.
    with place(m,0.,11.857,.735):
        for s in (-1,1):
            path=[]
            for i in range(62):
                t=tau*i/62
                r=.209+s*.008*sin(14*t)
                path.append((r*cos(t),.006*s*cos(t*14),r*.926*sin(t)))
            m.tube(path,.008,DRIFT[2] if s>0 else BARK,5,True,axis=(0,1,0))
        for i,t in enumerate(circle(25)):
            a,b=cos(t),sin(t)
            c,d=cos(t+.33),sin(t+.33)
            p=V((.206*a,.0,.191*b))
            q=V((.244*c,-.013,.224*d))
            e=V((.261*c,-.016,.24*d))
            m.tube([p,q,e],[.006,.004,.001],BARK,4,axis=(0,1,0))
            if i%5!=2:
                leaf(m,q,(-.062*d-.028*c,-.023,.065*c-.022*d),
                     rng.uniform(.012,.024),rng.choice(DRY if a<0 else FERN))
            if i%4==0:
                jewel(m,q.x,q.y-.011,q.z,.011,GARNET)
        ribbons(m,rng,-.17,-.019,-.121,.289)
    with place(m,.548,12.124,.488):
        m.turn(0,0,0,[(0,.142),(.021,.166),(.024,.148),(.009,.131)],PATINA,15)
        for i,(x,y,r,h) in enumerate(((.02,.013,.041,.229),(.084,-.049,.03,.168),
                                     (-.079,-.041,.043,.102),(.002,-.084,.028,.073),
                                     (-.046,.071,.03,.122))):
            candle(m,x,y,.014,r,h,rng,i==1,True)
    with place(m,-.539,12.065,.488,angle=-.127,scale=.716):
        warrant(m)
    # Small ballast stone, holding down the last sealed letter.
    m.turn(-.485,12.055,.502,[(0,.044),(.023,.055),(.052,.026)],SLATE,7,.19)



def offerings(m,rng):
    with place(m,2.74,1.268,1.107,angle=pi):
        memorial(m,rng)
    with place(m,-2.74,1.268,1.107,angle=pi):
        ledger(m,rng)
    for s in (-1,1):
        pledge(m,rng,2.38*s,s)
    effects(m,rng)
    runoff(m,rng)
    offerings_at_edge(m,rng)


def build():
    m=Carving()
    derrick(m,Random(2671))
    remnants(m,Random(1093))
    broken_face(m,Random(7251))
    blackthorn(m,Random(3982))
    offerings(m,Random(4304))
    roost(m)
    return {"ValeYardRelics":[m.finish("ValeYardRelics")]}
