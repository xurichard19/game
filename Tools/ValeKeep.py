"""Blackthorn keep, ward and the Crown Stair towers. Model units are metres.

The gate looks out along +X. All keep pieces share the gate threshold origin.
The detached stair turret is centred on its shaft at path elevation.
"""
from math import cos, pi, sin, sqrt
from random import Random

from Keep import Carving, circle, pointed


ASH = '32_112_112_109'
EDGE = '32_138_137_131'
GNEISS = '32_97_99_101'
RUBBLE = '45_101_104_105'
HALL = '45_111_110_109'
SHADOW = '32_54_54_53'
VOID = '32_26_26_26'
STONE = (ASH, '32_120_119_112', '32_124_122_117', '32_102_105_107', '32_114_111_108')
SLATES = ('46_51_60_68', '46_62_68_76', '46_54_62_73', '46_59_65_71')
IRON = '34_70_67_62'
SCALE = '34_51_48_45'
LEAD = '38_67_78_75'
GLASS = '23_31_36_43'
HEARTH = '23_117_72_39'


def place(m, start, x, y, rotation=0., z=0.):
    """The local +X direction is the outward normal of a bay or tower facet."""
    c, s = cos(rotation), sin(rotation)
    m.p[start:] = [(x+c*a-s*b, y+s*a+c*b, z+h) for a,b,h in m.p[start:]]


def course(m, x, y, profile, mat):
    # The last value of each plan is the length of a chamfered corner.
    rings=[]
    for z,a,b,c in profile:
        rings.append([(x+u,y+v,z) for u,v in (
            (a,b-c),(a-c,b),(-a+c,b),(-a,b-c),
            (-a,-b+c),(-a+c,-b),(a-c,-b),(a,-b+c))])
    m.loft(rings,mat)


def strip(m, x, y, z, reach, half, h, mat=ASH):
    # A projecting string course with two drip planes.
    m.loft([[(x+u,y+v,z+w) for u,w in (
        (-.22,0),(.57*reach,0),(reach,h*.27),(reach,h*.63),(.25*reach,h),(-.22,h))]
            for v in (-half, half)],mat)


def lancet(m, x, y, z, r, height, lit=False, paired=False):
    """A splayed sandstone opening, lit slit, projecting sill and hood."""
    rise=1.46*r
    arc=[pointed(r,rise,i/6) for i in range(7)]
    crown=arc+[(-u,v) for u,v in reversed(arc[:-1])]
    frame=[(r,0)]+[(u,v+height-rise) for u,v in crown]+[(-r,0)]
    for frac,offset,sill,tint in ((1.18,.04,-.1,VOID),(.72,.065,.09,HEARTH if lit else GLASS)):
        m.loft([[(x+d,y+u*frac,z+sill+v*(1.-2*sill/height)) for u,v in frame]
                for d in (-.15,offset)],tint)
    # Fog silhouettes the outer drip against the splayed inner jamb and
    # throws a real shadow down the glass even after the lead is culled.
    depth=.16+.19*r
    rebate=[]
    for u,v in frame:
        rebate.append([(x+d,y+u*scale,z+v*(1+(scale-1)*.11)) for d,scale in
                       ((-.11,.76),(.071,.76),(depth,.99),
                        (depth,1.23),(.09,1.42),(-.11,1.42))])
    m.loft(rebate,GNEISS)
    hood=[(x+depth,y+u*1.17,z+v*1.014) for u,v in frame]
    m.tube(hood, min(.136,.194*r), ASH,6)
    strip(m,x,y,z-.205,depth+.117,r*1.52,.21,EDGE)
    if not paired:
        if lit:
            for dz in (.28,.56,.78):
                m.tube([(x+.089,y+i*r*.83,z+height*dz) for i in (-1,1)],.045,IRON,5)
        return
    m.tube([(x+.11,y,z),(x+.11,y,z+height-.95*r)],r*.099,EDGE,8)
    m.bow(x+depth+.008,y,z+height-rise,r*1.31,rise*1.21,.109,EDGE,8)
    for side in (-1,1):
        m.bow(x+.118,y+side*.424*r,z+height-rise*1.19,r*.403,r*.69,.075,ASH,5)
    m.rosette(x+.103,y,z+height-.65*r,r*.282,4,EDGE,.212,20)
    for dz in (.28,.57):
        m.tube([(x+.081,y+i*r*.83,z+height*dz) for i in (-1,1)],.042,IRON,5)


def parapet(m, x, y, z, half, n, rng, wall_above=0.):
    # A curved corbel table holds the stone parapet out beyond the wall.
    span=2*half/n
    m.tablet(x+.165,y,z-.12,1.31,2*half,1.28,GNEISS,.078)
    strip(m,x+.75,y,z+.025,.24,half+.07,.28,EDGE)
    strip(m,x+.75,y,z+.967,.16,half+.05,.24,ASH)
    for j in range(n):
        u=y-half+(j+.5)*span
        w=span*rng.uniform(.52,.61)
        h=rng.uniform(1.09,1.34)
        tint=rng.choice(STONE)
        # A continuous corbel table passes under the high hall. Only
        # the open portions of the walk receive merlons and capstones.
        if abs(u-y)>=wall_above:
            m.tablet(x+.23,u,z+1.15,1.15,w,h,tint,.058)
            m.tablet(x+.24,u,z+1.11+h,1.29,w+.13,.19,ASH,.041)
        for shift in (-.243,.243):
            profile=((-0.23,-1.9),(.14,-1.9),(.25,-1.65),(.29,-1.18),(.42,-.95),
                     (.54,-.88),(.59,-.56),(.79,-.34),(.81,.01),(-.23,.01))
            m.loft([[(x+a,u+shift*span+b,z+c) for a,c in profile] for b in (-.25,.25)],GNEISS)


def projection(m, y, base, top, width, depth):
    """A steeply battered buttress with setbacks at the string courses."""
    stages=[]
    for level,off in ((base,1.),(base+1.,1.),(base+2.,.83),(top-3.7,.67),
                      (top-2.1,.48),(top-.76,.48),(top,.13)):
        a=width*(off+.83)*.5
        stages.append([(-.26,y-a,level),(depth*off*.87,y-a,level),
                       (depth*off,y-a*.7,level),(depth*off,y+a*.7,level),
                       (depth*off*.87,y+a,level),(-.26,y+a,level)])
    m.loft(stages,ASH)
    for z,scale in ((base+.71,1),(top-3.94,.69),(top-1.2,.53)):
        strip(m,0,y,z,depth*scale+.12,width*(scale+.9)*.55,.3,EDGE)


def summit(m, rng):
    # A single tall rectangular hall. Set the corner stair drums just proud
    # of the wall so their clustered ribs still read against a distant sky.
    mid=-29.
    w=17.
    course(m,mid,0,[(31,18.1,18.1,1.7),(38,18.1,18.1,1.7),(40,w,w,1.4),
                    (93.8,w,w,1.4),(94.,16.8,16.8,1.4)],RUBBLE)
    for rot in circle(4):
        start=len(m.p)
        for y in (-10.6,-4.35,4.35,10.6):
            projection(m,y,39.3,85.3,.68,1.41)
            # Stacked imposts above the buttress lead into the crenellation band.
            m.turn(.474,y,83.33,[(0,.45),(.17,.56),(.31,.56),(.43,.41),
                                (2.88,.26),(3.21,.33),(5.57,.025)],GNEISS,8)
        for z in (40.,51.5,77.,90.5):
            strip(m,0,0,z,.41,15.8,.53,ASH)
        # A high central triplet flanked by narrow shooting slits. The sizes
        # vary between storeys rather than forming a grid of identical holes.
        for sign in (-1,1):
            y=sign*7.32
            lancet(m,0,y,43.,.42,4.75)
            for z in (54.9,65.7,79.25):
                lancet(m,0,y,z,.558,7.07,rng.random()<.12)
            lancet(m,0,sign*2.35,54.66,.508,5.91,rng.random()<.20)
            lancet(m,0,sign*1.605,42.46,.96,6.84,paired=True)
        for i in (-1,0,1):
            lancet(m,0,i*2.36,64.3+abs(i)*1.03,.686,10.18-abs(i)*2.46,rng.random()<.21)
        lancet(m,0,0,78.83,1.52,9.43,paired=True)
        parapet(m,0,0,93.46,14.,10,rng)
        # The stairheads are set behind the outer parapet. Paired shoulders
        # interrupt the long horizontal cut without closing the cleft above it.
        for s in (-1,1):
            y=8.96*s
            course(m,-1.77,y,[(92.4,2.46,1.95,.58),(98.,2.46,1.95,.58),
                              (98.5,2.68,2.1,.62),(98.89,2.68,2.1,.62)],RUBBLE)
            lancet(m,.69,y,94.7,.396,2.69)
            course(m,-1.77,y,[(98.83,2.91,2.29,.59),(99.41,2.67,2.09,.57),
                              (104.51,1.44,.84,.316),(110.1,.119,.096,.03)],SLATES[2])
            for u in (-1.78,1.78):
                m.turn(.64,y+u,91.93,[(0,.33),(6.75,.34),(7.,.48),(7.59,.35),
                                      (10.64,.051)],ASH,8)
        place(m,start,mid+w*cos(rot),w*sin(rot),rot)

    # Four dark, cleft corner pinnacles set across the roof walk. Scarfed
    # stone and recessed lancets carry the eye right up to the lead caps.
    for angle in circle(4):
        x=mid+15.42*cos(angle)-15.42*sin(angle)
        y=15.42*sin(angle)+15.42*cos(angle)
        levels=[(28,3.5,1.32),(52,3.23,1.1),(55,3.,.99),(90.91,3.,.99),
                (92.,3.3,1.12),(99.1,3.3,1.12)]
        course(m,x,y,[(z,a,a,c) for z,a,c in levels],RUBBLE)
        for z,a in ((54.6,3.1),(78.,3.),(91.3,3.22),(98.,3.33)):
            course(m,x,y,[(z+h,a+b,a+b,.93+b*.42) for h,b in
                          ((0,-.09),(.23,.31),(.51,.31),(.78,-.09))],ASH)
        for side in circle(4):
            start=len(m.p)
            if cos(side-angle)+sin(side-angle)>.01:
                for z in (58.,69.,80.):
                    lancet(m,3.,0,z,.33,4.75,rng.random()<.14)
                for lateral in (-1.88,1.88):
                    m.turn(2.99,lateral,54.,[(0,.37),(36.84,.37),(37.5,.41),
                                              (45.2,.41),(51.3,.052)],ASH,8)
            lancet(m,3.3,0,93.54,.5,3.97)
            place(m,start,x,y,side)
        # The last chamber flares out over the drum on stepped stone courses.
        # Deep paired slots cast a single dark band under the bell of the roof.
        course(m,x,y,[(z,r,r,r*.33) for z,r in (
            (98.5,3.15),(99.7,3.95),(100.,4.18),(100.48,4.18),
            (100.78,3.91),(105.94,3.91),(106.31,4.17),(106.77,4.17))],GNEISS)
        for a in circle(4):
            start=len(m.p)
            for u in (-.95,.95):
                m.tablet(3.92,u,101.14,.25,1.16,4.32,VOID,.08)
                m.bow(4.055,u,104.35,.687,1.235,.144,ASH,5)
                for h in (101.57,102.48,103.39,104.3):
                    strip(m,4.,u,h,.22,.576,.25,'33_44_38_35')
            strip(m,3.95,0,100.87,.33,2.55,.35,ASH)
            place(m,start,x,y,a)
        cap=[(106.66,4.49),(107.28,4.52),(108.84,3.52),(117.,1.34),(125.58,.09)]
        course(m,x,y,[(z,r,r,r*.29) for z,r in cap],SLATES[0])
        for a in circle(4):
            m.tube([(x+r*cos(a)-.77*r*sin(a),y+r*sin(a)+.77*r*cos(a),z)
                    for z,r in cap],.104,LEAD,6)
            m.turn(x+4.76*cos(a+pi/4),y+4.76*sin(a+pi/4),99.78,
                   [(0,.46),(5.8,.4),(6.6,.59),(7.32,.45),(12.71,.019)],ASH,8)
        m.turn(x,y,cap[-1][0]-.4,[(0,.18),(.2,.24),(.43,.18),(.82,.021)],LEAD,10)


def finial(m, x, y, z):
    """Lead collar and a wrought mast, echoed in the silhouette at every turn."""
    m.turn(x,y,z,[(0,.181),(.057,.225),(.18,.17),(.27,.107),(.53,.082),
                  (.61,.14),(.73,.121),(.81,.067),(2.29,.048),(2.55,.012)],IRON,14)
    for a in (0.,pi/2):
        k=len(m.p)
        for dz,w in ((1.14,.511),(1.73,.38)):
            m.tube([(0,y0,dz) for y0 in (-w,-w+.043,-w+.091,w-.091,w-.043,w)],
                   [.081,.086,.038,.038,.086,.081],IRON,8)
        place(m,k,x,y,a,z)


def turret_slates(m,x,y,top,pitch,radius):
    """Taper the courses as the roof narrows, breaking bond at each joint."""
    rng=Random(831)
    # A continuous dark sarking closes the joints at grazing angles and at LOD.
    m.turn(x,y,top,[(pitch*i/24,radius(i/24)-.036) for i in range(25)],
           '27_34_39_46',48)
    colours=('27_48_53_58','27_58_65_69','27_53_59_64','27_68_71_72','27_51_58_70')
    count=38
    for row in range(count):
        f=row/count
        # Decreasing the number of slates also keeps their narrow ends
        # wide enough to stay distinct around the crown.
        n=max(9,round(2*pi*radius(f)/(.382-.17*f)))
        phase=rng.random()
        for j in range(n):
            lip=rng.uniform(.033,.069)*(1.-.56*f)
            drop=rng.uniform(-.041,.018)
            rings=[]
            for edge in (0,1):
                a=(j+phase+(.009 if edge==0 else .991))*2*pi/n
                z=drop+rng.uniform(-.013,.013)
                ring=[]
                for h,d in ((z,-.048),(z,lip-.013),(z+.021,lip),(.357,.004),(.357,-.048)):
                    t=f+h/pitch
                    r=radius(min(1.,t))+d
                    ring.append((x+r*cos(a),y+r*sin(a),top+pitch*t))
                rings.append(ring)
            m.loft(rings,rng.choice(colours))


def drum(m, rng, x, y, r, base, top, pitch, near=False):
    """Round stair tower. Its oversailing watch room rests on stone corbels."""
    n=72 if near else 48
    profile=[(base,r+.28),(base+1.2,r+.28),(base+2.,r),
             (top-5.73,r),(top-5.,r+.21),(top-4.94,r+.365),
             (top-4.7,r+.38),(top-.4,r+.38),(top,r+.43)]
    # The four corner drums are occupied. Return their shells into the
    # curtain instead of taking a full cylinder through the two entries.
    corner=abs(y)>30. and not near
    def skin(shape,mat):
        if not corner:
            m.turn(x,y,0,shape,mat,n)
            return
        for j in range(n):
            a=(2*pi)*(j+.5)/n
            section=shape
            if abs(y+r*sin(a))<37.7 and -59.5<x+r*cos(a)<-5.5:
                # The archways only interrupt the two occupied floors.
                # Above the vaults, close the circle beneath the watch
                # room, including the string courses and corbel sockets.
                if shape[-1][0]<=17.8: continue
                if shape[0][0]<17.8:
                    section=[(17.8,r)]+[(z,w) for z,w in shape if z>17.8]
            m.loft([[(x+rad*cos(t),y+rad*sin(t),z) for z,rad in
                     [*section,(section[-1][0],r-.114),(section[0][0],r-.114)]]
                    for t in ((2*pi)*(j+1.001)/n,(2*pi)*(j-.001)/n)],mat)
    skin(profile,RUBBLE)
    for dz,a in ((top-12.98,r),(top-5.03,r+.31),(top-1.1,r+.37),(top-.42,r+.4)):
        skin([(dz,a-.05),(dz+.08,a+.1),(dz+.19,a+.109),(dz+.27,a-.03)],ASH)
    for a in circle(24 if near else 16):
        k=len(m.p)
        m.loft([[(u,b,w+top) for u,w in
                ((r-.16,-6.82),(r+.051,-6.82),(r+.11,-6.27),(r+.247,-6.11),
                 (r+.25,-5.73),(r+.411,-5.56),(r+.422,-4.92),(r-.31,-4.92))]
                for b in (-.205,.205)],rng.choice(STONE))
        place(m,k,x,y,a)
    hearth=int(x)%8
    for i,a in enumerate(circle(8)):
        k=len(m.p)
        # Drop the windows behind the curtain and the upper forecourt.
        def buried(h):
            if near:
                return False
            u=x+(r+.92)*cos(a)
            v=abs(y+(r+.92)*sin(a))
            return ((-58.5<u<-4.5 and v<37.9 and h<22.) or
                    (-49.<u<-8.2 and v<15.5 and h<32.) or
                    (-10.<u<-1. and v<10.5 and h<24.))
        if i%2==0 or near:
            for dz in (top-10.,top-18.,top-26.):
                if dz>=base+1. and not buried(dz+2.1):
                    lancet(m,r,0,dz,.213,1.91,near and i==2 and dz>top-11)
        if not buried(top-1.42):
            lancet(m,r+.38,0,top-4.29,.393,2.51,i==hearth or near and i==3)
        if near:
            # Joints run radially into the haunches. Keep the inset glass
            # in shadow where the small stone hood projects over it.
            for direction in (-1,1):
                m.turn(r+.574,.473*direction,top-4.36,
                       [(0,.112),(.09,.128),(.22,.089),(1.701,.071),
                        (1.812,.111),(1.961,.123),(2.024,.107)],ASH,12)
                for j in range(6):
                    rings=[]
                    for t in ((j+.026)/6,(j+.974)/6):
                        u,h=pointed(.499,.747,t)
                        v,b=pointed(.797,1.102,t)
                        rings.append([(r+dx,direction*dy,top-2.36+dz) for dx,dy,dz in
                                      ((.236,u,h),(.591,u,h),(.553,v,b),(.236,v,b))])
                    m.loft(rings,STONE[(i+j*direction)%len(STONE)])
            m.bow(r+.626,0,top-2.36,.521,.742,.074,EDGE)
            for dz in (-3.64,-2.86):
                m.tube([(r+.488,s*.329,top+dz) for s in (-1,1)],.019,IRON,6)
        place(m,k,x,y,a)

    brim=r+.85
    m.turn(x,y,top-.298,[(0,brim-.58),(.118,brim-.29),(.189,brim-.245),(.28,brim),
                          (.351,brim),(.43,brim-.197)],LEAD,n)
    # The pitch bells out above the gutter. Slate bands overlap, instead of a
    # straight cone whose uninterrupted edge gives away the construction.
    def radius(t):
        return .127+(brim-.137)*(1.-t)**1.49
    if near:
        turret_slates(m,x,y,top,pitch,radius)
    else:
        rings=[]
        for i in range(11):
            t=i/11
            rings.extend(((pitch*t,radius(t)+.083*(1.-.71*t)),
                          (pitch*(t+.89/11),radius(t+.89/11))))
        rings.append((pitch,.11))
        m.turn(x,y,top,rings,rng.choice(SLATES),n)
    for a in circle(12):
        m.tube([(x+(radius(t)+.025)*cos(a),y+(radius(t)+.025)*sin(a),top+pitch*t)
                for t in (0,.06,.12,.2,.33,.48,.6,.7,.82,.9,.96,1.)],
               .047,LEAD,6,axis=(-sin(a),cos(a),0))
    finial(m,x,y,top+pitch-.19)


def gallery(m, rng, half, h, n, wall_above=0.):
    """Outside face of a low wing below the battlements."""
    parapet(m,0,0,h,half,n,rng,wall_above)
    for z in (.67,h-9.15):
        strip(m,0,0,z,.432,half,.457,EDGE)
    for i in range(n//2):
        y=half*((i+.5)*2/(n//2)-1)
        lancet(m,0,y,h-7.92,.584,4.56,rng.random()<.13)
        lancet(m,0,y,h-15.,.359,2.73)
        if i%2:
            lancet(m,0,y,h-20.,.259,1.84)
        if i and (i%2 or n<11):
            projection(m,y-half/(n//2),-8.,h-2.4,.652,1.47)


def hall_dormer(m,lit):
    """Crow-stepped dormer with the roof cheeks buried in the main hip."""
    m.loft([[(x,y,z) for y,z in ((-1.38,0.),(1.38,0.),(1.38,3.18),
                                 (0.,5.17),(-1.38,3.18))]
            for x in (-4.69,0.)],RUBBLE)
    for side in (-1,1):
        m.loft([[(x,side*y,z) for y,z in ((0.,5.),(1.52,2.97),(1.52,3.22),(0.,5.26))]
                for x in (-4.73,-.12)],SLATES[2])
        for i in range(4):
            y=side*(1.295-.367*i)
            z=2.23+.567*i
            m.tablet(0.,y,z,.505,.39,1.47,GNEISS,.034)
            m.tablet(0.,y,z+1.411,.674,.482,.172,ASH,.047)
    strip(m,0,0,.42,.34,1.474,.361,GNEISS)
    for s in (-1,1):
        lancet(m,0,s*.491,1.059,.347,1.976,lit)
    m.rosette(.097,0,3.79,.354,4,EDGE,.235,20)
    m.turn(0,0,5.192,[(0,.19),(.415,.316),(.713,.19),(1.14,.052)],ASH,8)


def high_light(m,y,sill,r,h,lit):
    """A two-light opening with a stepped hood and radiating arch stones."""
    lancet(m,0.,y,sill,r,h,lit,True)
    spring=sill+h-1.46*r
    for side in (-1,1):
        for j in range(7):
            rings=[]
            for t in ((j+.024)/7,(j+.976)/7):
                u,v=pointed(1.39*r,1.97*r,t)
                a,b=pointed(1.68*r,2.26*r,t)
                rings.append([(depth,y+side*q,spring+w) for depth,q,w in
                              ((-.064,u,v),(.264,u,v),(.216,a,b),(-.064,a,b))])
            m.loft(rings,STONE[(3*j+side)%len(STONE)])
        strip(m,0.,y+side*1.37*r,spring-.143,.351,.41*r,.155,EDGE)
    m.bow(.206,y,spring,1.68*r,2.26*r,.075,ASH,10,6)


def hall_ends(m,rng):
    # The high hall's north gable sits just inside the back curtain.
    # Its oak boarding and the last truss extend to X = -59.04. A wall
    # outside that plane carries the roof walk down onto the full curtain.
    north,south=-59.955,-7.82
    mid=(south+north)/2
    half=(south-north)/2
    course(m,mid,0,[(30.85,half,15.79,.29),(32.72,half,15.79,.29)],HALL)
    for side in (-1,1):
        # Solid returns close the ends of the wall walks where the two
        # long wings stop short of the gable. The gate drums cover the
        # southern ends. The exposed northern returns have their own walk.
        m.tablet(mid,15.41*side,22.61,2*half-.51,.78,8.49,RUBBLE)
        k=len(m.p)
        parapet(m,0.,0.,32.4,3.67,3,rng)
        for offset in (-1.53,1.53):
            lancet(m,0.,offset,25.36,.398,3.24)
        strip(m,0.,0.,24.83,.41,3.71,.32,ASH)
        place(m,k,north+4.13,15.80*side,side*pi/2)

    for rear in (True,False):
        k=len(m.p)
        m.tablet(-.42,0.,22.58,.84,31.60,8.64,RUBBLE)
        parapet(m,0.,0.,32.4,15.39,12,rng)
        strip(m,0.,0.,30.68,.282,15.809,.329,ASH)
        if rear:
            # A deep weathered course at the head of the corbel table
            # casts rain clear of the upper windows of the lower hall.
            strip(m,0.,0.,23.14,.963,15.89,.37,EDGE)
            strip(m,0.,0.,24.15,.332,15.81,.283,ASH)
            high_light(m,0.,24.49,.872,5.231,True)
        else:
            strip(m,0.,0.,25.09,.352,12.12,.311,ASH)
            high_light(m,0.,25.48,.844,4.30,False)
        for s in (-1,1):
            sill=24.57 if rear else 25.54
            lancet(m,0.,s*2.717,sill,.507,28.91-sill)
            high_light(m,s*6.64,sill,.737,29.254-sill,s<0 and not rear)
            if rear:
                high_light(m,s*11.79,sill,.791,29.53-sill,s>0)
            for y in (4.37,8.98):
                projection(m,s*y,22.81,30.32,.385,.714)
            if rear:
                # The longer headers alternate from face to return. The
                # inner corner of each block keys into both backing walls.
                for j in range(15):
                    width,depth=(.94,.61) if j%2 else (.64,.97)
                    m.tablet(.124-depth*.5,s*(15.924-width*.5),23.42+j*.486,
                             depth,width,.48,STONE[j%len(STONE)],.027)
                # A projecting corner stone ties the two parapets together.
                # Its sloping underside springs from the long quoins.
                m.turn(.075,s*15.77,29.76,
                       [(0.,.278),(.42,.278),(.97,.566),(1.27,.592),
                        (1.44,.739),(2.38,1.099),(2.68,1.172),(2.91,1.172),
                        (3.12,1.004),(3.74,1.004),(3.95,.819),(5.14,.817),
                        (5.24,.928),(5.44,.934),(5.72,.361)],ASH,8)
        place(m,k,north if rear else south,0.,pi if rear else 0.)


def ward(m, rng):
    # The former solid plinth ran through the gate, the vault and the bone
    # shelf. Build the perimeter in separate runs around the three floors.
    # The east range is intact. On the west the vaulted way passes
    # beneath the kitchens to the lower postern at local X = -31.6.
    m.tablet(-31.5,-38.22,-22.,55.,.52,44.9,RUBBLE)
    for a,b in ((4.,29.68),(33.52,59.)):
        m.tablet(-(a+b)*.5,38.21,-32.,b-a,.54,55.,RUBBLE)
    m.tablet(-31.6,38.21,-4.34,4.,.54,27.34,RUBBLE)
    for side in (-1,1):
        # Close the upper roof beds without crossing either storey.
        m.tablet(-31.48,25.57*side,17.66,55.,25.80,5.14,RUBBLE)
        m.tablet(-31.5,28.3*side,-24.,55.,20.41,14.46,RUBBLE)
    m.tablet(-59.5,0.,-16.,.91,70.,38.9,RUBBLE)
    for s in (-1,1):
        m.tablet(-5.2,s*18.65,-16.,2.4,32.1,38.9,RUBBLE)
    m.tablet(-5.2,0,8.23,2.4,5.4,14.67,RUBBLE)
    # Ridge of the open hammerbeam roof is 30.43 metres above the hall.
    # Seat each slope in the end walls beneath the roof walk.
    for s in (-1,1):
        m.loft([[(x,y*s,z) for y,z in ((0.,30.8),(13.,20.),(13.,21.),(0.,31.8))]
                for x in (-59.36,-9.9)],SLATES[0])
    for sign in (-1,1):
        if sign<0:
            k=len(m.p)
            gallery(m,rng,22.,22.,14)
            place(m,k,-31.5,sign*38.5,sign*pi/2)
        k=len(m.p)
        gallery(m,rng,10.,22.,7)
        place(m,k,-4.,sign*22.)
        drum(m,rng,-10.72,sign*35.75,5.9,-23.,29.+1.27*sign,13.6)
        drum(m,rng,-55.,sign*35.75,5.42,-15.,24.1,11.47)
    k=len(m.p)
    gallery(m,rng,31.,22.,20,15.8)
    place(m,k,-59.955,0,pi)

    # The long west range still overlooks the service ward.
    for sign in (-1,1):
        h=35.4+sign*1.97
        yc=23.74*sign
        course(m,-31.,yc,[(21.,21.,8.,.91),(h,21.,8.,.91)],HALL)
        for angle,half in ((0,7.5),(pi,7.5),(sign*pi/2,20.7)):
            k=len(m.p)
            for t in (h-.96,h-.37,h-9.73):
                strip(m,0,0,t,.49,half,.435,ASH)
            n=8 if half>10 else 3
            for i in range(n):
                y=2*half*((i+.5)/n-.5)
                lancet(m,0,y,h-8.5,.89,6.28,rng.random()<.19,True)
                if i>0:
                    projection(m,y-half/n,22.,h-1.43,.522,1.04)
            place(m,k,-31.+21.*cos(angle),yc+8.*sin(angle),angle)
        course(m,-31.,yc,[(h-.014,21.72,8.72,.96),(h+.6,21.24,8.24,.92),
                           (h+10.94,14.3,.204,.156)],rng.choice(SLATES))
        m.tablet(-31.,yc,h+10.83,28.95,.62,.4,LEAD,.1)
        # The outer dormers sit over the hall windows. The service wing
        # leaves a clear run of slate below one of its flues.
        for bay in (-2.5,-.5,1.5,2.5):
            if sign*bay>2.:
                continue
            k=len(m.p)
            hall_dormer(m,sign<0 and bay==1.5)
            place(m,k,-31.+bay*5.175,yc+sign*8.26,sign*pi/2,h+.36)
        for side in (-1,1):
            m.tube([(-31.+side*a,yc+sign*b,h+z) for a,b,z in
                    ((21.24,8.24,.1),(20.77,7.78,.71),(14.14,.11,10.91))],
                   .109,LEAD,7,axis=(0,0,1))
        for x in (-45.,-16.):
            m.tablet(x,yc,h+4.,1.58,2.021,9.43,RUBBLE,.104)
            m.tablet(x,yc,h+12.99,1.91,2.43,.37,ASH,.064)
            for s in (-.49,.49):
                m.turn(x,yc+s,h+13.41,[(0,.412),(.84,.404),(.89,.481),(1.,.48)],GNEISS,9)

    hall_ends(m,Random(1862))
    for sign in (-1,1):
        # Bed the south stairheads in the side roofs (17.66–22.80 m).
        # Their 3.81 m battered feet reach the high hall at |Y|=10.77,
        # where the banquet rafters rise to 21 m above the entrance.
        drum(m,rng,-9.18,sign*14.58,3.53,21.95,41.,10.36)


def boss(m,x,y,z,r):
    m.loft([[(x+h*r,y+r*t*cos(a),z+r*t*sin(a)) for a in circle(8)]
            for h,t in ((0,1.),(.32,.91),(.57,.36))],IRON)


def gate_leaf(m, rng, side):
    # Split oak boards terminate against a two-centred arch. A narrow shadow
    # remains between the boards and the flared surround.
    first=len(m.p)
    w,rise=2.34,3.48
    radius=(w*w+rise*rise)/(2*w)
    def head(y):
        return 4.59+sqrt(max(0.,radius**2-(radius-w+y)**2))
    joints=[.009]+[i*.258+rng.uniform(-.025,.025) for i in range(1,9)]+[2.319]
    for lo,hi in zip(joints,joints[1:]):
        x=rng.uniform(-.511,-.495)
        rings=[]
        for d,b in ((-.664,.002),(x-.017,.002),(x,.016)):
            rings.append([(d,lo+b,.19),(d,hi-b,.19)]+
                         [(d,t,head(t)-.01) for t in (hi-b,(lo+hi)*.5,lo+b)])
        m.loft(rings,rng.choice(('33_78_58_42','33_88_70_53','33_91_68_53','33_66_53_44')))
        y=(hi+lo)*.5
        for z in (.68,1.57,2.54,3.67,4.64,5.61,6.58,7.53):
            if z<head(y)-.17:
                boss(m,x-.012,y,z,rng.uniform(.035,.047))
        for _ in range(3):
            y=rng.uniform(lo+.024,hi-.024)
            h=rng.uniform(.09,.54)
            m.tube([(x,y+rng.uniform(-.007,.007),.201+f*h) for f in (0,.22,.73,1)],
                   [.009,.008,.005,.0009],VOID,5)
    # Decorative iron straps with curled split ends.
    for z in (.593,1.38,3.24,4.96):
        ring=[(.08,0),(.27,.114),(.37,.061),(.81,.064),(1.76,.098),(2.3,.121)]
        ring+=list((a,-b) for a,b in reversed(ring[1:]))
        m.loft([[(x,y,z+h*t) for y,h in ring]
                for x,t in ((-.535,.89),(-.437,1.),(-.418,.847))],SCALE)
        for i in range(1,8):
            boss(m,-.433,i*.286,z,.052)
        for sign in (-1,1):
            path=[(-.442,a,z+b*sign) for a,b in (
                (1.91,0),(1.53,.141),(1.27,.335),(1.075,.401),(.964,.364),
                (.911,.273),(.963,.195),(1.052,.198),(1.062,.245))]
            m.tube(path,[.092,.059,.051,.043,.034,.032,.03,.041,.043],SCALE,8)
            boss(m,-.426,1.27,z+.335*sign,.051)
        m.turn(-.363,2.224,z-.274,[(0,.072),(.06,.103),(.17,.103),(.19,.08),
                                    (.34,.08),(.36,.105),(.49,.105),(.55,.042)],IRON,12)
    # A thick iron ring hangs from an escutcheon on each leaf.
    y=.532
    z=2.014
    plate=[(0,-.459),(.09,-.273),(.208,-.116),(.208,.208),(0,.388),
           (-.208,.208),(-.208,-.116),(-.09,-.273)]
    m.loft([[(x,y+a*f,z+b*f) for a,b in plate] for x,f in
            ((-.531,1.),(-.417,1.),(-.4,.91))],SCALE)
    for s in (-1.,1.):
        for dz in (.124,-.109):
            boss(m,-.409,y+s*.147,z+dz,.032)
    m.loft([[(x,y+r*cos(a),z+r*sin(a)) for a in circle(12)] for x,r in
            ((-.434,.137),(-.341,.132),(-.336,.102),(-.239,.064),(-.205,.071))],IRON)
    m.tube([(-.266+.045*sin(a),y+.195*cos(a),z-.19+.189*sin(a)) for a in circle(40)],
           [.034+.023*max(0,-sin(a))**5 for a in circle(40)],IRON,12,True)
    m.p[first:]=[(x,side*y,z) for x,y,z in m.p[first:]]


def jamb(m, rng, sign):
    # Concentric arch orders are built from actual dressed voussoirs.
    k=len(m.p)
    profile=((-1.,0.),(-.377,0.),(-.269,.104),(-.238,.201),(-.03,.211),
             (.091,.357),(.11,.506),(.277,.7),(.413,.717),(.432,.89),
             (.258,1.),(-1.,1.))
    def stone(width):
        return [(x-width*max(0.,u-.31),u) for x,u in profile]
    for i in range(12):
        z=i*.383
        chip=rng.uniform(.025,.083)
        m.loft([[(x-b,2.248+u*1.78,z+dz) for x,u in stone(chip)]
                for b,dz in ((.026,.004),(0,.026),(0,.354),(.024,.379))],rng.choice(STONE))
    for i in range(20):
        chipped=stone(rng.uniform(-.02,.09))
        orders=[]
        for t,b in ((.008,.024),(.09,0),(.5,0),(.93,0),(.99,.021)):
            ring=[]
            for x,u in chipped:
                y,rise=pointed(2.248+u*1.78,3.48+u*2.16,(i+t)/20.)
                ring.append((x-b,y,4.594+rise))
            orders.append(ring)
        m.loft(orders,rng.choice(STONE))
    for a,r,h,rad in ((-.28,2.433,3.71,.102),(-.021,2.659,4.02,.144),
                      (.141,3.189,4.624,.117),(.41,3.824,5.4,.117)):
        m.turn(a,r,0.,[(0,rad*1.711),(.444,rad*1.711),(.514,rad*1.947),
                       (.615,rad*1.943),(.776,rad*1.092),(4.087,rad*1.111),
                       (4.333,rad*1.717),(4.376,rad*1.582),(4.59,rad*2.028)],ASH,20)
        m.tube([(a,y,4.59+v) for y,v in (pointed(r,h,i/42) for i in range(43))],
               rad,EDGE,10)
    m.tablet(-.12,3.14,4.477,1.343,1.849,.185,ASH,.051)
    m.tablet(-.09,3.14,-.01,1.323,1.899,.391,GNEISS,.041)
    m.p[k:]=[(x,sign*y,z) for x,y,z in m.p[k:]]


def threshold(m, rng):
    """Follow the ground slope into the threshold with worn, separate flags."""
    for z,x,width in ((-.714,.91,8.99),(.091,.398,8.42)):
        h=.814 if z<0 else .111
        points=[-width/2]+[width*(i/9-.5)+rng.uniform(-.14,.14) for i in range(1,9)]+[width/2]
        for a,b in zip(points,points[1:]):
            lip=x-rng.uniform(0,.021)
            cut=rng.uniform(.028,.075)
            rings=[]
            for level,e in ((0,.007),(h-.031,.007),(h-.008,.021),(h,.048)):
                edge=[(-1.12,a+e),(lip-e-cut,a+e),(lip-e,a+cut+e)]
                for i in range(1,5):
                    edge.append((lip-e+rng.uniform(-.013,.01),a+(b-a)*i/5))
                edge.extend(((lip-e,b-e-cut),(lip-e-cut,b-e),(-1.12,b-e)))
                rings.append([(u,v,z+level-.029*(1.-(v*.222)**2)**7+
                               rng.uniform(-.003,.003)) for u,v in edge])
            m.loft(rings,rng.choice(('43_98_103_101','43_112_109_104','43_108_108_111')))


def ashlar(m,rng):
    """Staggered chipped facing stones at arm's reach around the doors."""
    for sign in (-1,1):
        k=len(m.p)
        for i in range(31):
            z=.339*i-.3
            # Back the outer voussoirs up to the haunch, overlapping their
            # concealed tail to keep the joint free of daylight.
            width=3.886
            r=(width**2+5.62**2)/(2*width)
            start=max(.0,width-r+sqrt(r*r-max(.0,z-4.59)**2))
            while start<6.238:
                end=start+rng.uniform(.514,1.075)
                if end>5.95:
                    end=6.238
                face=rng.uniform(-.749,-.717)
                nick=rng.uniform(.011,.066)
                rings=[]
                for x,d in ((-.927,.005),(face-.017,.005),(face,.022)):
                    a,b,l,h=start+d,end-d,z+d,z+.339-d
                    rings.append([(x+rng.uniform(-.003,.003),w,v) for w,v in
                                  ((a,l+.01),(a+.01,l),(b-nick,l),(b,l+nick),
                                   (b,h-.016),(b-.016,h),(a+.019,h),(a,h-.019))])
                m.loft(rings,rng.choice(STONE))
                start=end
        m.p[k:]=[(x,sign*y,z) for x,y,z in m.p[k:]]


def gate_hanging(m, sign):
    """Waterlogged wool suspended between the two narrow gate buttresses."""
    from KeepCloth import settle, sampler
    y=sign*5.418
    for side in (-1,1):
        u=y+side*.843
        m.tube([(-.53,u,20.11),(.33,u,20.74),(.33,u,21.06),(-.53,u,21.06)],
               .081,IRON,7,axis=(0,1,0))
    m.tube([(.33,y+u,20.86) for u in (-1.047,-.965,-.895,.895,.965,1.047)],
           [.071,.149,.085,.085,.149,.071],SCALE,9)
    # Give the cloth a real hem on either face. A deep split echoes the keep.
    rng=Random(721+sign)
    def cut(u,f):
        billow=.17*sin(2*pi*f+.4*sign)*f
        x=.33+billow+(.03+.06*f)*sin(9.*u+f*sign*1.6)
        return x,y+.633*u+.08*f*sin(7*f+sign),20.89-f*12.45

    grid=[[cut(i/9.-1.,j/22.) for i in range(19)] for j in range(25)]
    loops=[round(9+9*s*u) for s in (-1,1) for u in (.36,.72)]
    pins=[[j==0 and i in loops for i in range(19)] for j in range(len(grid))]
    panel=sampler(settle(grid,pins,slack=.012,drop=.14,wind=(2.88,sign*.6,0.)))
    def surface(u,f):
        return panel(.5+.5*u,f*22/24)

    sections=[]
    for i in range(19):
        u=i/9.-1.
        end=8.44+1.84*(1.-abs(u))**3+rng.uniform(-.29,.23)+.27*sign*u
        folds=[]
        for j in range(23):
            f=j/22
            if f>.76:
                f-=(end-8.44)/12.45*((f-.76)/.24)**2
            folds.append(surface(u,f))
        sections.append(folds+[(x-.027,v,h) for x,v,h in reversed(folds)])
    m.loft(sections,'36_112_39_34')
    # The dyer's ochre borders and forked thorn device follow the folds.
    # Stop the stitches above the water-damaged tails.
    def braid(path,width):
        m.tube([surface(u,f) for u,f in path],width,'36_155_119_68',5)
    for s in (-1,1):
        braid([(s*.89,i/22) for i in range(21)],.029)
        braid([(s*.61*sin(pi*j/12),.24+j*.011) for j in range(13)],.038)
        for k in range(3):
            braid([(s*step*.074,.361+.04*k+step*.0046) for step in range(6)],.033)
        for u in (.36,.72):
            m.tube([(.306+.106*sin(a),y+.632*s*u,20.817+.131*cos(a))
                    for a in circle(14)],.047,'36_100_37_33',7,True,axis=(0,1,0))
    braid([(0.,.309+j*.017) for j in range(14)],.041)


def gate_passage(m):
    """The street sill and the feast hall share one sloping stone passage."""
    from ValeTurnpike import lantern
    rng=Random(5197)
    start,end=1.12,10.60
    def grade(d):
        return .17*(end-d)/(end-start)

    # The middle stones are worn down. Leave the old thickness at the walls
    # and carry the fall through the joints so daylight cannot show underneath.
    for j in range(6):
        y=-2.43+j*.81
        a=start
        while a<end:
            b=a+rng.uniform(.67,1.42)
            if b>end-.49:b=end
            cut=rng.uniform(.021,.102)
            z=rng.uniform(-.002,.002)
            rings=[]
            for h,e in ((-.188,.004),(-.023,.004),(-.009,.011),(0.,.022)):
                lo,hi=a+e,b-e
                l,r=y+e,y+.81-e
                p=((lo,l+.025),(lo+.027,l),(hi-cut,l),(hi,l+cut),
                   (hi,r-.032),(hi-.032,r),(lo+.024,r),(lo,r-.019))
                rings.append([(-d,u,grade(d)+h+z+.023*(u/2.43)**2)
                              for d,u in p])
            m.loft(rings,rng.choice(('43_96_99_100','43_112_109_104','43_115_113_109')))
            a=b
    m.loft([[(x,y,grade(-x)+z) for y,z in
             ((-2.48,-.31),(2.48,-.31),(2.48,-.064),(-2.48,-.064))]
            for x in (-end-.04,-start+.06)],SHADOW)

    # Dressed quoins and the deep pointed vault continue behind the oak.
    # Set the first pair of shafts beyond the entire arc of the leaves.
    for side in (-1,1):
        m.tablet(-5.68,side*7.16,-.23,9.76,9.48,8.37,HALL)
        for j in range(12):
            a=.823
            while a<end:
                b=a+rng.uniform(.72,1.33)
                if b>end-.38:b=end
                mat=GNEISS if j<2 else rng.choice(STONE)
                m.tablet(-(a+b)*.5,side*rng.uniform(2.453,2.472),-.013+j*.384,
                         b-a-.009,.191,.378,mat,rng.uniform(.012,.025))
                a=b
        for k in range(24):
            a,b=pointed(2.4,3.53,k/24)
            c,d=pointed(2.4,3.53,(k+1)/24)
            m.loft([[(x,side*y,h) for y,h in ((a,b+4.59),(c,d+4.59),(c,8.31),(a,8.31))]
                    for x in (-end,-.821)],GNEISS if k%4 else RUBBLE)
        for z,depth,h in ((.12,.21,.241),(4.28,.27,.147),(4.443,.192,.156)):
            m.tablet(-5.71,side*2.42,z,9.78,depth,h,ASH,.032)
        for x in (-3.15,-6.38,-9.56):
            m.turn(x,side*2.375,-.026,[(0,.206),(.36,.206),(.442,.153),(.473,.172),
                      (.526,.169),(.618,.116),(4.11,.116),(4.189,.17),(4.24,.152),
                      (4.433,.209),(4.495,.205),(4.61,.156)],ASH,12)
            for u in (-.147,.147):
                m.turn(x+u,side*2.39,.34,[(0,.067),(.21,.079),(.26,.054),
                         (3.83,.054),(3.887,.081),(4.12,.084)],GNEISS,8)
            m.tablet(x,side*2.389,4.475,.515,.443,.124,EDGE,.024)
    for x in (-3.15,-6.38,-9.56):
        for dx,w,c in ((-.152,.063,GNEISS),(.152,.063,GNEISS),(0.,.143,ASH)):
            m.bow(x+dx,0,4.59,2.375,3.49,w,c,24,10)
        m.turn(x,0,7.752,[(0,.051),(.084,.185),(.123,.242),(.199,.213),(.39,.215)],EDGE,12,.09)

    # Share the stair lantern casting but use the outdoor glass and metal finishes.
    lamp=Carving()
    lantern(lamp)
    for x,s in ((-4.66,1),(-8.10,-1)):
        first=len(m.p)
        m.p.extend((x+s*u,s*(2.17+v),2.55+h) for u,v,h in lamp.p)
        for face,slot in zip(lamp.faces,lamp.paint):
            mat=lamp.materials[slot]
            if mat.startswith('57_'):mat='23_246_157_71'
            if mat.startswith('59_'):mat='34_162_119_65'
            m.face((first+i for i in face),mat)


def gate(m,rng,leaves):
    course(m,-5.68,0,[(-15,5.39,12.1,1.1),(-2,5.39,12.1,1.1),
                      (-.22,4.88,11.9,1.1)],HALL)
    course(m,-5.68,0,[(8.08,4.88,11.9,1.1),(25.,4.88,11.9,1.1)],HALL)
    gate_passage(m)
    parapet(m,-.8,0,24.70,10.,8,rng)
    threshold(m,rng)
    ashlar(m,rng)
    for sign in (-1,1):
        leaf=Carving()
        gate_leaf(leaf,rng,sign)
        place(leaf,0,.59,-2.323*sign)
        name="ValeGateL" if sign>0 else "ValeGateR"
        leaves[name]=[leaf.finish(name)]
        jamb(m,rng,sign)
        drum(m,rng,-4.73,sign*10.796,3.813,-15.,27.62,10.348)
        gate_hanging(m,sign)
        for dz in (1.65,6.98):
            lancet(m,-.727,sign*5.287,dz,.377,2.92)
        for a in (4.575,6.261):
            k=len(m.p)
            projection(m,sign*a,-2.19,22.97,.377,.804)
            place(m,k,-.8,0)
    strip(m,-.8,0,10.21,.587,6.744,.664)
    strip(m,-.8,0,20.863,.465,6.744,.432,EDGE)
    # Paired carved cinquefoils occupy the spandrels of the pointed gate.
    for y in (-3.074,3.074):
        m.loft([[(x,y+r*cos(a),9.235+r*sin(a)) for a in circle(24)]
                for x,r in ((-.825,.767),(-.607,.767),(-.542,.722))],SHADOW)
        m.rosette(-.527,y,9.235,.679,0,ASH,.123,32)
        m.rosette(-.474,y,9.235,.607,5,EDGE,.113,50)
        m.rosette(-.415,y,9.235,.225,0,ASH,.336,16)
    # Long stone oriel over the door. The corbel springs from a star boss.
    course(m,-.8,0,[(10.03,.14,.18,.087),(11.1,.551,1.286,.29),
                    (11.42,.638,2.685,.531),(12.,.772,3.332,.61),
                    (18.314,.772,3.332,.61),(18.575,.869,3.405,.624)],GNEISS)
    for y in (-1.884,0,1.884):
        lancet(m,-.028,y,12.238,.683,5.73,y==0,True)
        # Hand-set lead lights, braced by the heavier horizontal saddle bars.
        for j in range(13):
            h=12.39+j*.34
            for k in (-1,0):
                for s in (-1,1):
                    m.tube([(.056,k*.472+y+.236+s*.236*t,h+.17*t)
                            for t in (-1,1)],.015,SCALE,5)
    for z in (11.8,18.136,18.48):
        strip(m,-.062,0,z,.31,3.313,.221,EDGE)
    course(m,-.826,0,[(18.67,1.105,3.641,.685),(21.432,.164,1.398,.134)],SLATES[2])
    for y in (-2.917,2.917):
        m.turn(.012,y,11.837,[(0,.232),(.466,.293),(.572,.19),(6.416,.196),
                               (7.,.291),(7.24,.273),(10.587,.011)],ASH,10)


def watch(m,rng):
    drum(m,rng,0.,0.,3.4,-22.,9.,12.,True)
    # Tie the battered base into the first row of windows. Individual
    # wedge stones interrupt the long diagonal stain on the thin drum.
    # The old core stays just behind them as mortar at the open joints.
    dress=Random(7921)
    for row in range(8):
        count=26 if row%3==0 else 24
        z=-20.012+.362*row
        step=2*pi/count
        phase=(row*.47+.056)*step
        joints=[phase+step*(i+dress.uniform(-.134,.134)) for i in range(count)]
        joints.append(joints[0]+2*pi)
        for a,b in zip(joints,joints[1:]):
            r=dress.uniform(3.45,3.485)
            h=dress.uniform(.342,.358)
            cut=dress.uniform(.012,.03)
            rings=[]
            for theta,loss in ((a+.001,.019),(a+.007,0),((a+b)/2,0),
                               (b-.007,0),(b-.001,.018)):
                rings.append([(s*cos(theta),s*sin(theta),z+t) for s,t in
                              ((3.37,.004),(r-.03,.004),(r-loss,cut),
                               (r-loss,h-cut),(r-.028,h),(3.37,h))])
            m.loft(rings,dress.choice(STONE))
    m.turn(0,0,-17.164,[(0,3.39),(.039,3.503),(.072,3.55),(.135,3.55),
                         (.182,3.39)],ASH,72)


def crown_flight(m, rng):
    """One of nineteen sixteen-rise pitches. Origin at the foot, +X uphill."""
    from ValeStreet import bond, dressed, whinstone
    run, rise = 93./19, 49./19
    slope = rise/run
    # A recessed bed closes the risers behind joints and broken noses.
    m.loft([[(x,y,x*slope+h) for y,h in
             ((-1.46,-.54),(1.46,-.54),(1.46,-.143),(-1.46,-.143))]
            for x in (0.,run)], SHADOW)
    for i in range(16):
        start, end = i*run/16, (i+1)*run/16
        mid = (start+end)*.5
        # Break the longer flags along diagonal joints. The opposing edges
        # of a split share the same displacement and the same bedding.
        shear = rng.uniform(-1.11,1.11)
        track = rng.uniform(-.28,.1)
        pitch = rng.uniform(-.036,.031)
        def laid(x,y,z):
            cut = (shear*(x-mid)+.025*sin(29*x))*(1.-(y/1.38)**2)
            groove = max(0.,1.-((y-track)/.78)**2)
            # Feet hollow the lip first. A few whole flags survive between
            # repairs, with the long unbroken centres worn down the furthest.
            wear=groove*(.017+.004*sin(y*12+x*3)+.018*max(0,1.-(x-start)*15))
            return x,y+cut,mid*slope+z+pitch*(x-mid)-wear
        for a,b in bond(rng,-1.38,1.38,rng.choice((1,2,2,3,3)),.26):
            z = rng.uniform(-.004,.005)
            bevel = rng.uniform(.012,.027)
            dressed(m,rng,(start,end,a+.003,b-.003),
                    [(-.26,.006,.003),(-.081,0.,0.),(z-.027,0.,0.),
                     (z-.007,.005,.004),(z,bevel,bevel)],
                    whinstone(rng,43,125),laid,cuts=4 if b-a>1.2 else 3,wear=.014)

    for side,cap in ((1,.84),(-1,.44)):
        def bank(x,y,z):
            return x,side*(1.42+y),x*slope+z
        m.loft([[bank(x,y,h) for y,h in ((-.205,-1.67),(.205,-1.67),
                                           (.205,cap-.144),(-.205,cap-.144))]
                for x in (0.,run)],RUBBLE)
        for i in range(5 if side>0 else 3):
            z = cap-i*.226
            for a,b in bond(rng,0.,run,rng.randint(7,10),.19):
                capstone = i==0 and side>0
                h = z+(rng.uniform(-.093,.043) if capstone else rng.uniform(-.026,.028))
                width = rng.uniform(.226,.288)
                pitch = rng.uniform(-.119,.124) if capstone else 0.
                def hewn(x,y,v):
                    return bank(x,y,v+y*pitch)
                dressed(m,rng,(a+.004,b-.004,-width,width),
                        [(z-.257,.012,.016),(z-.181,0.,0.),(h-.054,.003,.004),
                         (h-.018,.021,.023),(h,.049,.043)],
                        whinstone(rng,32,88 if capstone else 96),hewn,
                        cuts=3 if capstone else 2,wear=.028 if capstone else .022)
    # Short iron sockets and collars pin the rail into the uphill cheek.
    def rail(x):
        return (x,-1.35,.996+x*slope)
    m.tube([rail(0.),rail(run)],.036,IRON,12,axis=(0,1,0))
    for x in (run*.25,run*.75):
        m.turn(x,-1.35,x*slope,[(.32,.07),(.49,.07),(.52,.047),(.54,.031),
                                (.895,.031),(.921,.047),(.99,.048)],IRON,12)
        m.tube([rail(x+d) for d in (-.063,-.053,.053,.063)],
               [.043,.053,.053,.043],SCALE,12,axis=(0,1,0))
        # Paired bent braces and upset ends keep the posts from rocking in
        # their mortises. Each upper weld meets the actual pitch of the rail.
        for s in (-1,1):
            m.tube([(x+s*u,-1.35,.996+(x+s*u)*slope-drop) for u,drop in
                    ((0.,.273),(.042,.186),(.124,.082),(.178,.043),(.218,.018))],
                   [.026,.019,.017,.02,.029],IRON,7,axis=(0,1,0))
        m.turn(x,-1.35,x*slope+.426,[(0,.09),(.062,.099),(.079,.083),
                                      (.145,.078),(.174,.036)],SCALE,8)


def build():
    kit={}
    for i,(name,author) in enumerate((('ValeKeep',summit),('ValeKeepWard',ward),
                                       ('ValeKeepGate',gate),('ValeTurret',watch),
                                       ('ValeCrownA',crown_flight),('ValeCrownB',crown_flight),
                                       ('ValeCrownC',crown_flight))):
        mesh=Carving()
        if author==gate: gate(mesh,Random(453+i),kit)
        else: author(mesh,Random(453+i))
        kit[name]=[mesh.finish(name)]
    return kit
