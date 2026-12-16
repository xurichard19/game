"""A weathered, long-dead prisoner on the Bone Scar.

Fit the figure around its pelvis in the local soil frame of ValeOssuary.
The breast and hands face upwards. All dimensions are in metres.
"""
from math import cos, sin, pi, exp, tau
from random import Random
from mathutils import Vector as V

from Keep import circle


SKIN = "87_123_78_48"
HIDE = "87_91_54_32"
SINEW = "87_148_97_64"
INK = "87_53_34_24"
NAIL = "83_147_116_81"
IVORY = "83_165_143_107"
SHIFT = "84_164_136_98"
HEM = "84_112_85_53"
GOWN = "84_69_82_85"
PATCH = "84_65_71_65"
HOSE = "84_84_68_53"
CORD = "88_150_121_75"
CALF = "88_73_48_33"
SOLE = "88_39_29_22"
PLACKET = "84_119_74_49"
SIDES = (-1, 1)


def bell(x, w):
    return exp(-(x / w)**2)


def interp(rows, t):
    for i in range(1, len(rows)):
        a, b = rows[i-1:i+1]
        if t <= b[0]:
            k = max(0., (t-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*k for p,q in zip(a[1:],b[1:]))
    return rows[-1][1:]


def pearl(m, p, radii, dye, n=10):
    x,y,z=p
    w,d,h=radii
    m.loft([[(x+w*cos(a)*cos(t),y+d*sin(a)*cos(t),z+h*sin(t))
             for a in circle(n)] for t in (-1.41,-.86,-.38,.15,.62,1.03,1.41)],dye)


def cord(m, path, r, dye, n=6, closed=False):
    # Transport the section around each bend. Fixed up vectors can collapse
    # on steep turns such as the crook of a finger or a hanging thread.
    points=[V(p) for p in path]
    loops=[]
    for i,p in enumerate(points):
        prev=points[i-1] if i or closed else p
        post=points[(i+1)%len(points)] if i<len(points)-1 or closed else p
        u=(post-prev).normalized()
        dx=u.orthogonal().normalized() if i==0 else (dx-u*dx.dot(u)).normalized()
        dz=u.cross(dx)
        width=r if isinstance(r,(float,int)) else r[i]
        loops.append([tuple(p+(dx*cos(t)+dz*sin(t))*width) for t in circle(n)])
    m.loft(loops,dye,closed)


# Station, transverse offset, mean height, half breadth, front-to-back radius.
# The shift drapes into the waist, over the costal margin, then falls
# away at the left clavicle. It covers the body to the upper thigh.
_CUT=((-.29,.031,.088,.221,.067),(-.16,.016,.089,.192,.086),
      (-.091,.01,.093,.176,.099),(-.022,-.001,.093,.159,.104),
      (.044,-.006,.085,.141,.088),(.088,-.008,.081,.129,.073),
      (.133,-.013,.083,.118,.064),(.181,-.016,.085,.113,.061),
      (.224,-.021,.09,.121,.077),(.264,-.024,.103,.138,.092),
      (.329,-.025,.108,.157,.101),(.377,-.021,.107,.158,.103),
      (.429,-.019,.101,.169,.09),(.466,-.012,.098,.18,.086),
      (.493,-.006,.096,.163,.074),(.517,-.002,.093,.128,.061),
      (.539,.005,.099,.082,.051))


def shirt(y,a):
    x,z,w,d=interp(_CUT,y)
    b=sin(a)
    c=cos(a)
    phase=10*a+2.2*sin(4*a-7*y)-8*y
    drape=.005*sin(phase)+.0036*sin(17*a+14*y+sin(phase))
    drape+=.0023*cos(22*a+8*y+.9*sin(6*a))
    gather=bell(y-.096,.064)
    drape+=.0065*sin(179*y-4*b+3*sin(3*a))*gather
    drape+=.0064*sin(82*y+3*b-.8*sin(phase))*bell(y-.018,.119)
    drape+=.009*bell(y+.205,.11)*sin(16*a+3*y)
    # Project the narrow ribs beneath the collapsed linen, following the
    # sternal angle to each side rather than using parallel grooves.
    u=abs(b)
    ribs=.0095*bell(y-.338,.104)*bell(u-.54,.367)*max(c,0)
    ribs*=cos((y+.061*u+.025*u*u)*211-1.8*b)
    breast=.016*bell(b,.117)*bell(y-.39,.075)
    breast+=.012*bell(y-.47+.027*u,.012)*bell(u-.49,.4)
    depression=.019*bell(b-.13,.42)*bell(y-.182,.067)
    h=z+(d+drape)*c+.024*b*bell(y-.412,.173)
    h+=ribs+max(0.,c)*(breast-depression)
    return V((x+(w+drape)*b,y,max(-.011,h)))


def coat(m,rng):
    def hem(a):
        return -.162+.032*sin(7*a)+.013*cos(19*a)+.01*sin(41*a)
    def point(t,a):
        y=hem(a)*(1.-t)+.539*t
        return tuple(shirt(y,a))
    angles=circle(88)
    m.loft([[point(i/99,a) for a in angles] for i in range(100)],SHIFT)
    cord(m,[point(.01,a) for a in angles],.0037,HEM,6,True)
    # Ragged wool over the linen. Form the two ripped fronts separately,
    # then turn their free edges back to show the thickness of the weave.
    for s in SIDES:
        def edge(y):
            opening=.206+.74*bell(y-.325,.193)+.45*bell(y-.522,.062)
            return s*(opening+.152*sin(16*y+s)+.071*sin(52*y))
        def cloth(t,v,back=0.):
            lo=-.207+.047*sin(11*v+s)+.009*sin(41*v)+.035*sin(67*v)
            lo+=.028*sin(110*v+s)-.042*bell(v-.25,.05)
            y=lo+(.5+.015*cos(5*v)-lo)*t
            a=edge(y)*(1.-v)+s*2.25*v
            p=shirt(y,a)
            wear=.012+.004*sin(26*v+7*y)+.003*sin(58*v-14*y)
            wear+=.018*bell(v,.067)*(.86-.6*cos(47*y))
            wear+=.011*bell(t,.11)*sin(23*v+1.4)
            p+=V((sin(a),0,cos(a)))*(wear+back)
            p.z=max(.003+back,p.z)
            p.z+=.013*bell(t-.057,.13)*bell(v-.314,.21)
            return tuple(p)
        bands=[]
        for i in range(47):
            t=i/46
            bands.append([cloth(t,j/28) for j in range(29)]+
                         [cloth(t,j/28,-.004) for j in reversed(range(29))])
        m.loft(bands,GOWN)
        cord(m,[cloth(i/46,0.) for i in range(47)],.0033,PATCH)
        for j in range(29):
            x,y,z=cloth(0,j/28)
            height=rng.uniform(.014,.068)
            cord(m,[(x,y,z),(x+.005*s,y-height*.44,z-.004),
                    (x+.009*s,y-height,max(.002,z-height*.6))],
                 [.002,.00165,.00075],rng.choice((GOWN,PATCH,HEM)),4)
    # The cord is grubby and no longer taut over the hollow stomach.
    def belt(a,i):
        y=.114+.018*sin(a+.32)+i*.008+.006*cos(2*a+.67*i)
        return (.151*sin(a)-.012,y,.083+.084*cos(a)+.005*sin(5*a+i))
    for i in range(3):
        cord(m,[belt(a,i) for a in circle(74)],.0064,CORD,7,True)
    for j in range(4):
        cord(m,[(.033+.012*sin(a),.116+.008*j+.006*cos(a),.176+.013*cos(a))
                for a in circle(12)],.0042,CORD,6,True)
    for i in range(2):
        cord(m,[(.031+.01*i+.059*t+.023*sin(7*t+i),.116-t*(.197-.073*i),
                 .173+.029*sin(2.41*t)+.004*sin(11*t+i)) for t in [j/21 for j in range(22)]],
             .004,CORD)


def nape(m):
    # The neck lists towards the collar. End the folded hide in an
    # eccentric hollow, with one short crown of pale weathered vertebra.
    sections=((.474,.105,.075,.061),(.508,.109,.063,.061),(.535,.115,.051,.057),
              (.564,.126,.044,.051),(.584,.14,.043,.045),(.598,.148,.041,.041),
              (.595,.149,.032,.031),(.576,.143,.027,.025))
    rings=[]
    for i,(y,z,w,d) in enumerate(sections):
        band=[]
        for a in circle(30):
            k=1.+.08*sin(5*a+16*y)+.07*sin(7*a-8*y)
            t=max(0,(i-2)/4)
            band.append((.008+w*k*sin(a),y+t*(.006*cos(5*a)-.019*cos(a)),z+d*k*cos(a)))
        rings.append(band)
    m.loft(rings,HIDE)
    pearl(m,(.008,.593,.146),(.034,.012,.035),INK)
    for i in range(2):
        pearl(m,(.006,.599+.012*i,.146+.006*i),(.016,.013,.014),IVORY)
    for s in SIDES:
        cord(m,[(s*.06,.505,.132),(s*.034,.544,.151),(s*.026,.571,.162),
                (.009+s*.028,.587,.166)],[.009,.006,.004,.002],SKIN)
        for i in range(3):
            cord(m,[(s*(.012+.007*i),.512,.155),
                    (s*(.01+.008*i),.554,.166+.003*i),
                    (s*(.007+.005*i),.58,.188-.003*i)],[.004,.0027,.001],SINEW,5)
    # Rolled, displaced collar. The dropped front is sewn into the shift.
    for j in range(3):
        cord(m,[(.006+(.116-.016*j)*sin(a),.515+.013*j-.05*cos(a)+.004*cos(5*a+j),
                 .119+(.087-.008*j)*cos(a)+.004*sin(7*a+j)+.013*sin(a))
                for a in circle(49)],.013,HEM if j==2 else SHIFT,7,True)
    # The slit is laced down the sternum. A staggered trim and crossed
    # cords break the regular ribs and make the linen legible.
    for s in SIDES:
        cord(m,[shirt(.328+.009*i,s*(.078+i*.005)) for i in range(17)],
             [.002+i*.00023 for i in range(17)],PLACKET,6)
    for i in range(5):
        y=.352+.024*i
        for s in SIDES:
            a=shirt(y,.106*s)
            b=shirt(y+.021,-.114*s)
            cord(m,[a,shirt(y+.011,0.)+V((0,0,.002*s)),b],.0028,HEM,5)
    # A loose front with several broken stitches.
    for s in SIDES:
        for j in range(7):
            y=.065+.022*j
            u=.43+.39*bell(y-.325,.16)
            a=shirt(y,u*s)
            b=shirt(y+.011,.968*u*s)
            cord(m,[a,a.lerp(b,.54)+V((0,0,.004)),b],.00165,HEM,5)

def limb(m,p,q,profile,dye,n=16,rows=20,cloth=False,seam=0,flex=0.):
    """Tapered anatomy or woven sleeve along the axis between two joints.

    Width and depth vary independently, e.g. the front of a knee
    stays angular while the back of a calf sinks into the ground.
    """
    p,q=V(p),V(q)
    direction=(q-p).normalized()
    across=V((-direction.y,direction.x,0.)).normalized()
    above=direction.cross(across)
    def at(t,a,offset=0.):
        s=t+(.032*sin(a*7)+.025*sin(a*4+1.1))*t**9 if cloth else t
        w,d=interp(profile,s)
        bend=flex*sin(pi*s)
        if cloth:
            k=.087*sin(7*a+5*s)+.061*sin(5*a-9*s)
            k+=.132*sin(38*s+1.8*cos(3*a))*bell(s-.84,.27)
        else:
            k=.051*cos(3*a+6*s)+.039*sin(5*a-2*s)+.018*cos(9*a+4*s)
        ax=cos(a)*(w*(1+k)+offset)
        ay=sin(a)*(d*(1+k)+offset)+bend
        return tuple(p.lerp(q,s)+ax*across+ay*above)
    m.loft([[at(i/rows,a) for a in circle(n)] for i in range(rows+1)],dye)
    if seam:
        cord(m,[at(1.,a,.001) for a in circle(n*2)],.003,HEM,5,True)
        cord(m,[at(j/rows,seam,.001) for j in range(rows+1)],.0024,PATCH,5)
    return at


def hand(m,wrist,aim,side):
    # The right palm is turned to the ground; the open hand rests on
    # its outer edge. Digits wind into different amounts of flexion.
    origin=V(wrist)
    axis=V(aim).normalized()
    lateral=V((-axis.y,axis.x,0.)).normalized()
    dorsal=axis.cross(lateral)
    up=1 if side>0 else -1
    def point(x,y,z):
        # Roll the wrist. The fingers of the inward hand follow the
        # contour of the fallen linen and stay clear of the waist.
        a=.23*y/.15 if side>0 else -.41
        return tuple(origin+lateral*(x*cos(a)-z*sin(a))+axis*y+dorsal*(z*cos(a)+x*sin(a)))
    m.loft([[point(w*cos(t),y,d*sin(t)-.002*cos(4*t))
             for t in circle(19)]
            for y,w,d in ((-.017,.023,.014),(.001,.024,.017),(.016,.029,.019),
                          (.036,.034,.022),(.06,.038,.016),(.078,.038,.013),(.087,.034,.013))],SKIN)
    # Palm ligaments and phalanges. Handedness is mirrored in local
    # coordinates as one palm faces up, the other down.
    for j,(offset,length) in enumerate(((-.027,.073),(-.009,.081),(.010,.076),(.027,.061))):
        y0=.077-.006*abs(j-1)
        x0=offset
        bend=.12+.21*j+.28*(side<0)
        def finger(u):
            t=u*length
            z=-up*length*(.47*bend*u*u+.22*u**3)
            return point(x0*(1+.53*u)+.004*sin(4*u+j),
                         y0+t*(1.-.145*u*bend),z)
        knuckle=point(x0,y0,.004*up)
        pearl(m,knuckle,(.009,.011,.009),SKIN,8)
        cord(m,[point(x0*.43,.001,.014*up),point(x0*.71,.036,.019*up),
                point(x0*.86,.056,.015*up),knuckle],[.0018,.0033,.003,.002],SINEW,5)
        scale=1.-.11*(j==3)
        cord(m,[finger(t) for t in (0.,.105,.28,.421,.5,.68,.73,.87,.955,1.)],
             [r*scale for r in (.009,.0083,.006,.0076,.0067,.0055,.0061,.005,.0051,.003)],SKIN,8)
        tip=V(finger(.924))+axis*.003+dorsal*(.003*up)
        pearl(m,tip,(.0044,.0042,.0031),NAIL,7)
    cord(m,[point(x,y,z*up) for x,y,z in ((-.016,.015,-.009),(-.031,.031,-.01),
            (-.045,.039,-.013),(-.053,.052,-.019),(-.057,.066,-.023),
            (-.056,.081,-.027),(-.05,.09,-.031))],
         [.016,.016,.011,.01,.0084,.0075,.0047],SKIN,9)
    for j in range(3):
        cord(m,[point(.019*t,.027+j*.013+.005*t,.018-.002*t*t)
                for t in (-1.,-.44,0,.33,1.)],.001,HIDE,4)


def arms(m):
    for s,shoulder,elbow,wrist,aim in (
        (-1,(-.173,.449,.085),(-.382,.232,.045),(-.34,-.032,.042),(.21,-1.,-.125)),
        ( 1,( .165,.453,.118),( .348,.211,.032),( .122,.112,.216),(-1.,-.45,-.041))):
        # Elbow and cuff. Sleeves have torn to unequal lengths.
        upper=limb(m,shoulder,elbow,((0,.06,.056),(.41,.042,.036),(.528,.029,.033),
                    (.66,.035,.036),(.84,.024,.024),(.955,.036,.03),(1,.028,.024)),SKIN)
        pearl(m,elbow,(.036,.034,.032),HIDE)
        for j in range(4):
            cord(m,[upper(.5+.042*t,.36+.76*j+.063*t*s) for t in range(12)],
                 [.001,.002,.002,.003,.004,.003,.003,.003,.002,.0025,.002,.001],SINEW,5)
        cuff=V(shoulder).lerp(V(elbow),.52+.096*s)
        limb(m,V(shoulder).lerp(V(elbow),-.056),cuff,
             ((0,.058,.066),(.16,.071,.066),(.47,.061,.058),
              (.85,.058,.053),(1,.056,.052)),GOWN,23,19,True,1.68)
        far=V(shoulder).lerp(V(elbow),.578+.096*s)
        limb(m,V(cuff).lerp(V(shoulder),.24),far,
             ((0,.045,.042),(.51,.051,.043),(.84,.049,.046),(1,.046,.044)),
             SHIFT,19,11,True,1.94)
        fore=limb(m,elbow,wrist,
             ((0,.033,.025),(.12,.04,.03),(.24,.039,.032),(.35,.035,.029),
              (.64,.02,.018),(.84,.019,.015),(.945,.025,.016),(1.,.019,.014)),
             SKIN,21,25,flex=.011 if s>0 else -.014)
        # Taut ridges over the arm. Crosswise folds gather above the wrist.
        for j in range(6):
            a=.14+j*.55
            cord(m,[fore(t,a+1.1*s*t-.31+.03*sin(47*t+j)) for t in (.04,.13,.23,.36,.54,.75,.85,.96)],
                 [.0008,.0018,.003,.0025,.0023,.002,.0018,.0012],
                 HIDE if j%3==0 else SINEW,5)
        for j in range(3):
            cord(m,[fore(.81+.021*j+.017*sin(3*t),t) for t in circle(21)],
                 .0013,HIDE,4,True)
        if s<0:
            for j in range(2):
                cord(m,[fore(.665+.038*j+.026*sin(t+.3),t,.003) for t in circle(22)],
                     .0048,CORD,6,True)
        # Patches of dried, ridged skin where the arm folds.
        for at,t0 in ((fore,.19),(upper,.77)):
            for j in range(9):
                x=t0+j*.013
                cord(m,[at(x+.005*sin(t*4+j)+.013*t,t+.44) for t in (.04,.36,.76,1.,1.38,1.64,2.)],
                     [.0008,.0011,.0014,.0013,.0012,.001,.0008],
                     HIDE if j%3==0 else SKIN,4)
        hand(m,wrist,aim,s)


def foot(m,ankle,s):
    # Fallen feet rotate out from the hips. One shoe survives with its
    # welt and pegs, while a few winding bands cling to the other ankle.
    heel=V(ankle)
    angle=.78 if s>0 else 1.02
    across=V((cos(angle),0,-s*sin(angle)))
    up=V((s*sin(angle),0,cos(angle)))
    def at(x,y,z):
        return tuple(heel+across*x+V((0,y,0))+up*z)
    def form(rows,dye,n=15):
        m.loft([[at(x+w*cos(a),y+d*sin(a),z) for a in circle(n)] for z,x,y,w,d in rows],dye)
    if s<0:
        form(((-.065,.001,-.03,.021,.022),(-.054,0,-.033,.031,.031),
              (-.02,.003,-.019,.036,.051),(.014,0,-.019,.035,.058),
              (.081,-.005,-.028,.028,.038),(.12,-.001,-.037,.033,.023),
              (.141,.005,-.039,.042,.021),(.159,.004,-.043,.033,.016)),SKIN)
        for j in range(5):
            x=.036-.017*j
            z=.206-.008*j
            d=.011-.001*j
            cord(m,[at(x,-.039,.142),at(x,-.04,.157),at(x,-.048,z-.018),
                    at(x+.003,-.046,z-.009),at(x+.005,-.053,z)],
                 [d,.96*d,.78*d,.93*d,.51*d],SKIN,7)
            cord(m,[at(.32*x,.027,.003),at(x*.63,.016,.063),
                    at(x,-.014,.12),at(x,-.02,.149)],
                 [.002,.0027,.003,.0015],SINEW,5)
        for j in range(3):
            form([(.045+.019*j+t,-.004,-.026,.037+t*.11,.051-t*.33)
                  for t in (0.,.008,.017,.021)],HEM if j==2 else SHIFT,17)
    else:
        form(((-.078,0,-.033,.02,.027),(-.059,0,-.031,.039,.037),
              (-.018,0,-.012,.045,.061),(.04,.001,-.022,.043,.057),
              (.102,-.006,-.038,.045,.043),(.148,-.008,-.046,.052,.037),
              (.195,-.011,-.049,.043,.031),(.221,-.013,-.048,.018,.017)),CALF,18)
        width=((-.078,.02),(-.056,.04),(.015,.045),(.061,.039),
               (.128,.055),(.173,.054),(.204,.042),(.224,.014))
        def welt(a,dy):
            z=.074+.151*sin(a)
            x=-.012*max(0.,sin(a))+interp(width,z)[0]*cos(a)/(abs(cos(a))+.04)
            return at(x,-.074+dy+.008*cos(22*z),z)
        m.loft([[welt(a,d) for a in circle(36)] for d in (-.01,-.003,.013)],SOLE)
        cord(m,[welt(a,-.004) for a in circle(44)],.0045,CALF,6,True)
        for i in range(6):
            z=.016+.019*i
            cord(m,[at(-.027,.021-z*.29,z),at(.0,.044-.4*z,z+.006),
                    at(.024,.021-z*.29,z+.008)],.003,HEM,5)


def legs(m):
    for s,hip,knee,ankle in (
        (-1,(-.088,-.007,.087),(-.182,-.403,.062),(-.084,-.793,.048)),
        ( 1,( .088,-.013,.088),( .239,-.367,.126),( .182,-.752,.065))):
        limb(m,hip,knee,((0,.077,.081),(.125,.081,.083),(.36,.074,.074),
             (.74,.05,.054),(.94,.042,.05),(1.,.044,.043)),HOSE,24,26,True,1.005)
        pearl(m,knee,(.044,.049,.04),HIDE)
        pearl(m,(knee[0]+s*.01,knee[1]-.007,knee[2]+.029),(.025,.03,.011),SINEW)
        shin=limb(m,knee,ankle,((0,.04,.044),(.116,.036,.037),(.285,.042,.043),
             (.41,.041,.04),(.52,.033,.034),(.78,.021,.023),(.925,.026,.031),
             (1,.031,.029)),SKIN,19,28,flex=-.012)
        for i in range(4):
            cord(m,[shin(t,.38+i*.7+.46*s*t+.12*cos(9*t+i)) for t in (.014,.126,.27,.42,.63,.82,.93)],
                 [.0018,.003,.003,.0028,.002,.0016,.0016],HIDE if i==3 else SINEW,6)
        for j in range(7):
            cord(m,[shin(.477+.012*j+.03*cos(a-.14*j),a) for a in (.21,.62,.97,1.52,1.84,2.,2.47)],
                 [.0008,.0013,.0016,.0017,.00155,.0011,.0009],HIDE if j%3==2 else SKIN,4)
        # Fragmentary leg windings, buckled at one heel. Woven turns
        # follow the tibia and flare away from the calf where torn.
        first=.263 if s<0 else .685
        for j in range(4):
            t=first+j*.053
            flap=.002+.004*(j%2)
            m.loft([[shin(t+u+.019*sin(a+j)+.006*sin(6*a),a,flap+.004*cos(a*4+u*43))
                     for a in circle(27)] for u in (.0,.009,.039,.066)],
                   HEM if j%2 else SHIFT)
        if s>0:
            limb(m,V(knee).lerp(V(ankle),.49),V(ankle).lerp(V(knee),-.057),
                 ((0,.049,.054),(.34,.042,.049),(.65,.036,.04),(1.,.048,.043)),
                 CALF,22,13,True,2.18)
            for j in range(2):
                cord(m,[shin(.55+.034*j+.02*sin(a),a,.02+.003*sin(2*a))
                        for a in circle(25)],.005,HEM,7,True)
        foot(m,ankle,s)


def withered(m):
    legs(m)
    coat(m,Random(1094))
    nape(m)
    arms(m)
