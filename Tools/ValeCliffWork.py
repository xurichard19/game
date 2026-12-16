"""Windward face of the prison yard.

The walkers stay on the paved side of the coping. The salt-eaten cargo
derrick, its guys and the end of the old landing are on the far side.
Everything is measured from the same door sill as ValeYardCourt.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random
from mathutils import Vector as V
from Keep import Carving, circle
from ValeCathedral import place
from ValeGaol import IRON, RUST, EDGE, SCALE, OAK, RIB, SLATE, WALL, WAX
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
        for y in (1.773,4.988,7.537,10.06):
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


def build():
    m=Carving()
    derrick(m,Random(2671))
    remnants(m,Random(1093))
    broken_face(m,Random(7251))
    blackthorn(m,Random(3982))
    return {"ValeYardRelics":[m.finish("ValeYardRelics")]}
