"""St Orra's faces +X. Only the swinging leaves use a hinge-local origin."""
from contextlib import contextmanager
from math import atan2, cos, pi, sin, sqrt
from random import Random

from Keep import Carving, circle, pointed

STONE = "32_102_104_102"
BASE = "32_76_77_74"
TRIM = "32_132_130_119"
GREY = "32_114_112_106"
WALL = "45_108_108_104"
SLATE = "46_53_57_62"
GLASS = "23_22_26_33"
HEARTH = "23_139_84_31"
IRON = "34_51_47_46"
COPPER = "38_77_90_83"
OAK = "33_71_51_37"
TREAD = "43_108_113_115"
LEAD = "34_48_50_50"
RUBY = "23_63_24_21"
BLUE = "23_21_35_61"
GOLD = "23_66_48_28"


@contextmanager
def place(m, x, y, z=0., angle=0., scale=1.):
    """Transform a bay and its close-up fittings together, including nested rotations."""
    parts = [(m,len(m.p))]
    if hasattr(m,"fittings"):
        parts.append((m.fittings,len(m.fittings.p)))
    yield
    a, b = scale*cos(angle), scale*sin(angle)
    for model,first in parts:
        for i in range(first, len(model.p)):
            u,v,h = model.p[i]
            model.p[i] = (x+a*u-b*v, y+b*u+a*v, z+h*scale)


def relief(m, outline, depths, mat):
    m.loft([[(d,y,z) for y,z in outline] for d in depths], mat)


def hood(m, x, r, h, z, width, mat, n=8, bottom=None):
    """One continuous hood mould. Extend down either jamb for taller openings."""
    points = [(x,y,z+t) for y,t in (pointed(r,h,i/n) for i in range(n+1))]
    if bottom is not None:
        points.insert(0, (x,r,bottom))
    m.tube(points+[(a,-b,c) for a,b,c in points[-2::-1]], width, mat, 6)


def plinth(m, length, courses, seed):
    """The lowest few courses step out from the wall and take most of the wear."""
    rng=Random(seed)
    for k in range(courses):
        bottom=k*.354-.127
        face=.157-.016*k
        left=-.5*length
        while left<.5*length:
            end=min(.5*length,left+rng.uniform(.527,1.064))
            if end>.5*length-.354:
                end=.5*length
            nose=face+rng.uniform(-.024,.019)
            joint=bottom+rng.uniform(.334,.35)
            trim=rng.uniform(.017,.036)
            # Independent chips at the arrises keep long lines from reading as a grid.
            back=[(left+.005,bottom),(end-.007,bottom),
                  (end-.007,joint),(left+.005,joint)]
            front=[(y+sy*rng.uniform(.011,.034),z+sz*rng.uniform(.011,.032))
                   for (y,z),sy,sz in zip(back,(1,-1,-1,1),(1,1,-1,-1))]
            m.loft([[(x,y,z) for y,z in ring] for x,ring in
                    ((-.12,back),(nose-trim,back),(nose,front))],
                   rng.choice((STONE,BASE,GREY,"32_92_94_93")))
            left=end
    m.tablet(.03,0,courses*.354-.124,.49,length+.12,.157,GREY,.041)


def quarries(m,r,h,glass):
    """Slender lead cames clipped to the jambs and spring line of a light."""
    # Continuous diagonals avoid a separate lead frame around each lozenge.
    columns=max(2,round(2*r/.414))
    rows=max(2,round(h/.567))
    dx,dz=2*r/columns,h/rows
    for s in (-1,1):
        for k in range(1-rows,columns):
            bottom,top=max(0,-k),min(rows,columns-k)
            m.tube([(.133,s*((k+i)*dx-r),i*dz) for i in (bottom,top)],.017,LEAD,4)
    # Faded border quarries. Leave the warm lights free of coloured glass.
    if glass==GLASS and columns>=4:
        for j in range(1,rows):
            col=RUBY if j%4==0 else GOLD if j%4==2 else BLUE
            for s in (-1,1):
                relief(m,[(s*(r-dx*(.5+u)),dz*(j+v)) for u,v in
                          ((-.5,0),(0,.5),(.5,0),(0,-.5))],(.104,.123),col)


def lancet(m, r, height, glass=GLASS, split=True):
    """Paired lights with trefoil head, outer hood and a projecting drip sill."""
    rise = r*1.64
    spring = height-rise
    panel = [(r,0.)] + [(y,spring+h) for y,h in
                             (pointed(r,rise,i/10) for i in range(11))]
    relief(m, panel+[(-y,z) for y,z in panel[-2::-1]], (-.18,.115), glass)
    hood(m,.12,r,rise,spring,.099*r,BASE,bottom=0)
    hood(m,.24,1.05*r,rise*1.058,spring,.061*r,TRIM,bottom=0)
    if glass!=BASE and height>4.:
        quarries(m.fittings,r,spring,glass)
    if split:
        m.turn(.175,0,0,[(0,.082*r),(spring,.069*r)],GREY,7)
        for s in (-1,1):
            with place(m,0,s*.49*r):
                hood(m,.21,.47*r,.746*r,spring,.052*r,GREY,5)
        m.rosette(.21,0,spring+.938*r,.316*r,3,TRIM,.141,18)
        for j in range(1,round(spring/1.31)):
            h=spring*j/round(spring/1.31)
            m.tube([(.141,-r,h),(.141,r,h)],.042,IRON,5)
        if r>1.87:
            for s in (-1,1):
                # A pair of secondary cusped lights fits inside each of the
                # great pointed heads. Catch the arch on a projecting capital.
                u=s*r*.49
                m.turn(.177,u,0,[(0,.11),(spring*.94,.083),(spring,.131),
                                  (spring+.081,.097)],GREY,8)
                for direction in (-1,1):
                    with place(m,0,u+direction*.216*r):
                        hood(m,.213,.218*r,.347*r,spring,.026*r,STONE,5)
                m.rosette(.218,u,spring+.462*r,.106*r,3,TRIM,.195,14)
                # A continuous stone reveal closes the gap behind each hood.
                m.loft([[(x,s*y*r,h) for x,y in
                         ((-.05,1.16),(.374,1.114),(.346,1.031),(.116,.948),(-.05,.948))]
                        for h in (-.066,spring)],STONE)
                m.turn(.277,s*r*1.089,0.,[(0,.164),(.32,.177),(.48,.119),
                       (spring-.35,.112),(spring-.25,.152),(spring,.138)],TRIM,8)
                for j in range(8):
                    rings=[]
                    for t in ((j+.012)/8,(j+.988)/8):
                        y,z=pointed(r,rise,t)
                        u,h=pointed(1.154*r,1.137*rise,t)
                        rings.append([(-.068,s*y,spring+z),(.142,s*y,spring+z),
                                      (.367,s*u,spring+h),(-.068,s*u,spring+h)])
                    m.loft(rings,GREY if j%3 else STONE)
    m.tablet(.126,0,-.18,.64,r*2.49,.206,TRIM,.038)


def rose(m, r, petals, glass):
    """Spokes branch into cusped petals bounded by a ring of pierced oculi."""
    # Dark glass behind the stonework. Polished ribs stand away from each pane.
    ring = [(r*cos(a),r*sin(a)) for a in circle(64)]
    relief(m,ring,(-.15,.096),glass)
    small=r<2.
    for radius,w,d,col in ((1.07,.035,.184,GREY),(.993,.063,.173,BASE),
                           (.936,.022,.321,TRIM),(.692,.021,.214,TRIM),
                           (.255,.036,.206,GREY),(.213,.019,.32,TRIM)):
        m.rosette(d,0,0,r*radius,0,col,w/radius,24 if small else 52)
    m.rosette(.304,0,0,.178*r,6,TRIM,.126,24 if small else 42)
    for index,angle in enumerate(circle(petals)):
        def point(u,v):
            return (.278,r*(cos(angle)*u-sin(angle)*v),r*(sin(angle)*u+cos(angle)*v))
        scale = 14/petals
        # Inset glass sits behind the stone ribs. Amber lozenges and
        # alternately smoky blue and madder petals frame the red centre.
        def glass_piece(shape,colour):
            relief(m,[point(u,v*scale)[1:] for u,v in shape],(.084,.118),colour)
        glass_piece([(.271,0.),(.377,-.051),(.459,0.),(.377,.051)],
                    GOLD if not small else "23_126_62_27")
        for side in (-1,1):
            glass_piece([(.469,0.),(.521,.044*side),(.601,.044*side),
                         (.673,.113*side),(.673,0.)],
                        (BLUE if index%2 else RUBY) if not small else "23_104_29_22")
        m.tube([point(.21,0),point(.49,0),point(.68,0)], [r*.018,r*.012,r*.019],GREY,6)
        for sign in (-1,1):
            m.tube([point(u,v*scale*sign) for u,v in
                    ((.23,0.),(.347,.064),(.431,.078),(.508,.05),(.591,.056),(.681,.143))],
                   r*.012,TRIM,5)
        _,y,z=point(.807,0)
        m.rosette(.224,y,z,r*.113,0,TRIM,.13,12 if small else 18)
        if not small:
            m.rosette(.263,y,z,r*.092,4,GREY,.116,20)
            relief(m,[(y+.076*r*cos(a),z+.076*r*sin(a)) for a in circle(12)],
                   (.088,.125),RUBY if index%2 else BLUE)
            for s in (-1,1):
                m.tube([point(u,s*scale*v) for u,v in ((.691,.139),(.783,.119),
                         (.843,.108),(.94,.177))],.009*r,STONE,5)


def pinnacle(m,x,y,z,h,w):
    profile=[(0,1.14),(.062,1.14),(.094,.86),(.432,.81),(.445,1.11),
             (.48,1.08),(.582,.73),(.889,.14),(.913,.331),(1.,.036)]
    m.turn(x,y,z,[(v*h,u*w) for v,u in profile],GREY,8,.172)
    for direction in (-1,1):
        m.turn(x,y+direction*w*.82,z+.429*h,[(0,.284*w),(.083*h,.21*w),
                                             (.298*h,.026*w)],TRIM,5)


# Lantern tiers measured from the west-door sill. The long lower openings stay
# nearly vertical before the stonework turns in towards the lead-covered cap.
TIERS = ((45.,7.32),(65.,6.45),(82.,5.17),(96.,3.62),
         (107.,2.26),(115.,1.20),(122.,.39))


def light(m, tier):
    """A splayed, pierced lancet in one face of the octagon."""
    (low,r),(high,end)=TIERS[tier:tier+2]
    rise=high-low
    span=r*sin(pi/8)
    # Each stone lies on the same tapered face, from the recessed soffit
    # through the projecting hood. Leave air between the two sides of the tower.
    def at(u,z,depth=0.):
        k=1.+(end/r-1.)*z/rise
        return (k*(r*cos(pi/8)+depth),k*u,z+low)
    width=.73*span
    head=1.82*width
    spring=rise-head-.39*span
    arch=[pointed(width,head,i/6) for i in range(7)]
    edge=[(1.,0.),(1.,.36),(1.,.72),(1.,1.),(.68,1.),(.34,1.),(0.,1.)]
    for s in (-1,1):
        # A full spandrel closes the irregular gap above the archivolt.
        rings=[]
        for (u,h),(v,t) in zip(arch,edge):
            inside=s*u,spring+h
            outside=s*v*span,spring+t*(rise-spring)
            rings.append([at(*inside,-.33*span),at(*inside),at(*outside),
                          at(*outside,-.33*span)])
        m.loft(rings,STONE)
        m.loft([[at(s*y,z,d) for y,d in ((width,0.),(span,0.),
                (span,-.33*span),(width,-.33*span))] for z in (0.,spring)],STONE)
    rib=[at(x,spring+z) for x,z in arch]
    m.tube(rib+[(x,-y,z) for x,y,z in rib[-2::-1]],.1*span,GREY,6)
    for z,d in ((rise-.23*span,.14*span),(rise,.04*span)):
        m.loft([[at(s*span,z+dz,dx) for dz,dx in
                ((0.,-.44*span),(0.,d),(.081*span,d),(.132*span,-.21*span))]
                for s in (-1,1)],GREY)
    # Paired lights below a quatrefoil. Upper openings are intentionally
    # simpler to keep a legible silhouette from the market bridge.
    if tier<3:
        m.tube([at(0.,z) for z in (0.,spring-.31,spring)],
               [.079*span,.056*span,.09*span],GREY,6,axis=(0,1,0))
        for s in (-1,1):
            curve=[pointed(width*.5,width*.73,j/4) for j in range(5)]
            m.tube([at(s*(u+.5*width),spring+z) for u,z in
                    curve+[(-v,t) for v,t in curve[-2::-1]]],.059*span,GREY,5)
        m.rosette(*at(0.,spring+1.026*width),.356*width,4,TRIM,.193,16)


def needle(m):
    """Compound shafts, open lanterns and stepped ranks of crocketed pinnacles."""
    m.turn(0,0,44.38,[(0,8.09),(.81,8.1),(1.1,8.15),(1.34,7.62)],STONE,8)
    # A suspended bell leaves light either side of its lip. The headstock
    # spans the two piers, so the housing still reads through the open arch.
    with place(m,0,0,angle=pi/8):
        m.tablet(0,0,58.1,14.,.95,1.16,"33_48_39_32",.11)
        for x in (-1.06,1.06):
            m.turn(x,0,56.68,[(0,.23),(2.64,.23)],IRON,8)
    m.turn(0,0,50.67,[(0,3.11),(.42,3.14),(.57,2.98),(1.34,2.31),
                      (2.11,2.01),(4.89,1.62),(5.33,1.43),(5.73,.73),
                      (5.81,.43),(7.62,.42)],"38_49_53_49",20)
    m.turn(0,0,49.17,[(0,.24),(.41,.63),(.96,.55),(1.23,.29),(2.1,.29)],IRON,10)
    for angle in circle(8):
        with place(m,0,0,angle=angle):
            for tier in range(len(TIERS)-2):
                light(m,tier)
        with place(m,0,0,angle=angle+pi/8):
            # Buttressed corners rise out of the lantern. The moulding
            # continues up the arris between the setbacks in the pier.
            m.loft([[(r+x*r,y*r,z) for x,y in
                     ((-.18,-.09),(.036,-.117),(.108,-.052),(.108,.052),
                      (.036,.117),(-.18,.09))] for z,r in TIERS],BASE)
            m.tube([(1.095*r,0.,z) for z,r in TIERS],
                   [.046*r+.044 for z,r in TIERS],GREY,6,axis=(0,1,0))
            for (z,r),(peak,end) in zip(TIERS,TIERS[1:]):
                if z<96.:
                    # Each canopy grows from the corner below. Its free
                    # point stands clear of the retreating face above.
                    w=.115*r
                    m.turn(1.074*r,0,z,[(0.,w*1.19),(.52,w*1.36),
                           (1.16,w),(peak-z-1.,w*.83)],STONE,8,.15)
                    pinnacle(m,1.074*r,0,peak-4.,13.3*r/7.,w*.93)
                    # The drip at each setback casts a thin dark band well
                    # below the crockets, even in the fog on the ridge.
                    m.turn(1.074*r,0,peak-4.74,[(0,w*.82),(.54,w*1.3),
                           (.79,w*1.37),(1.03,w*1.02)],GREY,8)
                    for side in (-1,1):
                        m.tube([(1.074*r+w*u,side*.66*w,h) for u,h in
                                ((.32,z+.11),(.71,z+1.1),(.61,peak-4.46))],
                               [.31*w,.223*w,.186*w],GREY,6,axis=(0,1,0))
                else:
                    # Restrict foliage to the crown, where it breaks the sky.
                    count=round((peak-z)/2.05)
                    for j in range(count):
                        f=(j+.41)/count
                        x=1.10*(r+(end-r)*f)
                        h=z+(peak-z)*f
                        w=.19+.108*x
                        m.tube([(x+u*w,0,h+v*w) for u,v in
                                ((0,0),(1.27,.46),(1.71,1.23),(1.47,1.66))],
                               [.62*w,.43*w,.51*w,.131*w],GREY,5,axis=(0,1,0))
    with place(m,0,0,angle=pi/8):
        m.turn(0,0,114.87,[(0,1.21),(6.91,.391)],SLATE,8)
    m.turn(0,0,120.47,[(0,.58),(.85,.571),(1.28,.715),(1.64,.419),
                       (1.89,.22),(2.28,.172)],TRIM,8)
    # Ring crosses at the lead caps echo the smaller cross over the west door.
    m.turn(0,0,122.48,[(0,.244),(4.49,.174),(6.61,.146),(7.12,.034)],IRON,8)
    m.tube([(0,y,126.52) for y in (-2.58,-2.29,2.29,2.58)],
           [.249,.137,.137,.249],IRON,6)
    m.rosette(0,0,126.52,1.55,0,IRON,.096,20)


def flyer(m, start, finish, drop):
    """A raking arch, roll mouldings and a lead flashing between two piers."""
    x,y,z=start
    dx,dy,dz=(b-a for a,b in zip(start,finish))
    with place(m,x,y,z,atan2(dy,dx)):
        length=sqrt(dx*dx+dy*dy)
        section=[]
        for i in range(15):
            a=i*pi/28
            t=sin(a)
            top=dz*t
            section.append((length*t,top,top-1.19-drop*(1.-cos(a))))
        m.loft([[(u,k,h) for k,h in ((-.65,v),(.65,v),(.65,w),(-.65,w))]
                for u,v,w in section],STONE)
        m.loft([[(u,k,v+h) for k,h in ((-.77,-.08),(-.77,.12),(-.52,.316),
                 (.52,.316),(.77,.12),(.77,-.08))] for u,v,_ in (section[0],section[-1])],GREY)
        for s in (-1,1):
            m.tube([(u,.596*s,w) for u,v,w in section],.164,GREY,6,axis=(0,1,0))


def corner_turrets(m):
    # Continue each of the square tower's four corner piers in a cluster
    # of outboard shafts, braced against the octagonal lantern.
    for angle in circle(4):
        with place(m,0,0,angle=angle+pi/4):
            m.turn(12.17,0,6.1,[(0,.59),(1.56,.96),(21.56,.9),
                   (22.03,1.12),(22.9,.95),(36.74,.784),(37.25,.941)],BASE,8,.09)
            for s in (-1,1):
                m.turn(12.73,.614*s,7.5,[(0,.267),(20.46,.231),(21.,.325),
                       (21.44,.246),(35.5,.187),(38.6,.052)],GREY,6)
            pinnacle(m,12.17,0,42.74,23.6,1.15)
            flyer(m,(6.21,0.,57.72),(12.1,0.,49.32),5.35)
            flyer(m,(6.01,0.,64.81),(12.14,0.,55.72),3.66)
            # Slender companion needles and the short arch between them
            # grow out of the outer piers of the square tower.
            for s in (-1,1):
                m.turn(12.37,s*.891,42.61,[(0,.319),(7.57,.307),
                       (7.83,.453),(8.34,.391),(14.12,.031)],GREY,8)
            m.turn(12.17,0,48.57,[(0,1.057),(.64,1.374),(.92,1.393),
                                  (1.13,1.032)],STONE,8)


def lantern_walk(m):
    """Pierced stone gallery and open rain chutes around the bell chamber."""
    for a in circle(4):
        with place(m,0.,0.,angle=a):
            for z,d,h in ((44.86,.84,.435),(46.9,.598,.271)):
                m.tablet(7.996,0.,z,d,15.32,h,STONE,.084)
            for j in range(-3,4):
                y=j*2.14
                m.turn(7.99,y,45.17,[(0,.339),(.371,.218),(1.351,.205),
                       (1.629,.314),(1.821,.302)],GREY,8)
                if j<3:
                    m.rosette(8.,y+1.07,46.073,.794,4,GREY,.187,20)
            # The channel runs continuously through the projecting lip.
            # Leave an open slot between the two worn cheeks of the spout.
            m.loft([[(x,y,z+h) for y,h in ((-.447,0.),(-.299,-.314),
                    (.299,-.314),(.447,0.),(.447,.249),(.214,.249),
                    (.214,.046),(-.214,.046),(-.214,.249),(-.447,.249))]
                    for x,z in ((7.63,44.68),(9.32,44.409),(10.851,44.194))],STONE)
            m.loft([[(x,y,z) for x,z in ((7.44,41.967),(8.03,41.967),
                    (8.17,42.61),(8.48,42.772),(8.55,43.11),(9.39,43.711),
                    (9.91,44.19),(7.44,44.612))] for y in (-.329,.329)],BASE)


def spires(m):
    # A pair of inclined flyers meets on the ridge behind the west gable.
    m.turn(-5.25,0,41.78,[(0,1.46),(8.75,1.12),(9.71,1.36)],STONE,8)
    pinnacle(m,-5.25,0,51.,10.7,.94)
    for s in (-1,1):
        with place(m,-8.,16.*s):
            needle(m)
            corner_turrets(m)
            lantern_walk(m)
        flyer(m,(-5.25,s*9.6,62.8),(-5.25,0.,51.26),6.83)
        # The outboard load path terminates on the existing second aisle
        # buttress and the transept. No added footings in the churchyard.
        for x,y,z,top,w in ((-27.,23.48,22.94,49.36,1.45),
                            (-36.,23.48,22.94,44.31,1.30),
                            (-45.47,23.48,31.94,39.12,1.21)):
            m.turn(x,y*s,z,[(0,w),(top-z-.88,.81*w),(top-z,.91*w)],STONE,8,.083)
            pinnacle(m,x,y*s,top-.74,11.7,w*.76)
            for j in (-1,1):
                m.turn(x,y*s+.91*w*j,z,[(0,.351),(top-z,.25)],GREY,6)
        flyer(m,(-14.1,s*18.49,63.77),(-27.,s*23.48,49.23),14.)
        flyer(m,(-27.,s*23.48,49.23),(-36.,s*23.48,44.28),8.57)
        flyer(m,(-36.,s*23.48,44.28),(-45.47,s*23.48,38.82),6.81)
        with place(m,-36.,s*23.48,32.):
            for dx in (-4.5,4.5):
                with place(m,dx,0.,angle=pi/2):
                    hood(m,0.,4.5,6.1,-1.51,.45,STONE)
        flyer(m,(-52.18,s*4.45,58.6),(-45.47,s*23.48,38.82),7.53)


def crossing(m):
    m.tablet(-54,0,32.,14.,14.,13.4,BASE,.29)
    m.tablet(-54,0,44.7,14.8,14.8,.9,TRIM,.14)
    for angle in circle(4):
        with place(m,-54,0,angle=angle):
            for y in (-5.2,5.2):
                pinnacle(m,5.2,y,43.,15.,.9)
            for y in (-3.84,0,3.84):
                with place(m,7.,y,35.):
                    lancet(m,1.33,8.68,split=False)
    with place(m,-54,0,13.1,scale=.715):
        needle(m)


def stair(m):
    # The last row meets the threshold. The hidden walking ramp is continuous.
    rng=Random(3107)
    for k in range(9):
        edge=6.5-.481*k
        start=-6.2+.103*k
        end=-start
        z=.15*k
        m.tablet(edge-.298,0,-.634,.526,end-start-.108,.659+z,BASE,.019)
        while start<end:
            right=min(end,start+rng.uniform(1.,1.625))
            if right>end-.611:
                right=end
            face=edge+rng.uniform(-.013,.014)
            first=len(m.p)
            m.tablet(face-.282,(start+right)/2,z-.151,.564,right-start-.006,
                     .301+rng.uniform(-.0025,.0025),TREAD,.027)
            for p in range(first,len(m.p)):
                x,y,h=m.p[p]
                wear=rng.uniform(.002,.014) if x>face-.063 else .001
                track=max(0.,1.-((abs(y)-.96)/1.44)**2)
                hollow=track*(.012+.016*max(0.,1.-(face-x)*8.))
                m.p[p]=(x-wear-track*.014,y+rng.uniform(-.002,.002),
                        h-rng.uniform(0.,wear*.75)-hollow)
            start=right
    for i in range(3):
        for j in range(8):
            m.tablet(.43+i*.744,(j-3.5)*1.33,.93,.739,1.324,.42,TREAD,.018)
    m.tablet(1.219,0,-.551,2.47,10.55,1.52,BASE,.021)


def linenfold(m,side):
    """Carved oak folds stand between the wrought straps of each leaf."""
    rng=Random(618+side)
    for i in range(5):
        y=side*(.456+i*.454)
        for base,height in ((.47,.771),(1.573,1.773),(3.716,.827)):
            if i==0 and base==1.573:
                continue  # leave room for the ring and iron plate
            # A gouge rolls out of the oak at both ends of each panel.
            # Each ridge lines up with its corresponding cut at the foot.
            section=[(-.206,-.032),(-.206,.046),(-.17,.059),(-.137,.03),
                     (-.07,.076),(-.031,.059),(0.,.01),(.054,.052),(.132,.071),
                     (.169,.038),(.206,.048),(.206,-.032)]
            rims=[]
            for u,scale in ((0.,.72),(.076,1.),(.21,.78),(.81,.72),(.933,1.),(1.,.67)):
                ring=[]
                for dy,d in section:
                    fold=sin(dy*27+side)*(.047 if u<.5 else -.031)
                    ring.append((.361+d*scale,y+dy,base+u*height+fold))
                rims.append(ring)
            m.loft(rims,rng.choice((OAK,"33_88_64_43","33_78_62_47")))
    for j in range(6):
        y=side*(.229+j*.454)
        m.tablet(.382,y,.17,.089,.057,4.658,OAK,.016)


def portal_leaf(m,s):
    """As seen from the court L is +Y. Hinges sit .13 m out and 1.35 m up."""
    rng=Random(731+s)
    with place(m,-.13,-2.69*s):
        # Stop short of the sill, meeting stile and lintel throughout the swing.
        m.tablet(.242,s*1.365,.021,.062,2.71,4.877,"33_42_34_28",.009)
        for i in range(11):
            y=s*(.033+(i+.5)*.244)
            m.tablet(.288,y,.024,.129,.238,4.864,
                     rng.choice((OAK,"33_79_57_39","33_74_55_43")),rng.uniform(.009,.018))
        for y in (.142,2.622):
            m.tablet(.381,y*s,.026,.102,.182,4.851,OAK,.018)
        linenfold(m,s)
        for z in (.303,1.402,3.533,4.625):
            # Fold the straps around the hanging edge to the forged pintle.
            m.tablet(.423,1.415*s,z-.064,.078,2.668,.128,IRON,.014)
            m.tablet(.279,2.718*s,z-.06,.337,.059,.12,IRON,.009)
            m.turn(.13,2.69*s,z-.121,[(0,.047),(.024,.066),(.21,.066),(.239,.046)],IRON,10)
            m.tablet(.17,s*1.424,z-.053,.104,2.52,.106,IRON,.012)
            for i in range(10):
                y=(.177+i*.269)*s
                m.loft([[(x,y+r*cos(a),z+r*sin(a)) for a in circle(8)] for x,r in
                        ((.443,.046),(.472,.047),(.499,.026))],IRON)
            for t in (-1,1):
                m.tube([(.434,s*(.611+.14*sin(a)),z+t*(.115-.119*cos(a)))
                        for a in (0.,.51,1.11,1.7,2.34,3.,3.72,4.43,5.32)],.026,IRON,6)
        m.tablet(.366,.454*s,1.76,.094,.317,.504,IRON)
        m.tube([(.401,.454*s,2.067),(.489,.454*s,2.077),(.551,.454*s,2.066)],
               [.078,.052,.066],IRON,8,axis=(0,0,1))
        m.rosette(.491,.454*s,1.887,.185,0,COPPER,.135,23)


def entry(m):
    """Stone tympanum and receding archivolts above the clear opening."""
    rng=Random(731)
    outline=[(w,4.91+rise) for w,rise in (pointed(2.91,4.72,i/18) for i in range(19))]
    relief(m,outline+[(-y,z) for y,z in outline[-2::-1]],(-.45,.211),BASE)
    m.tablet(.513,0,4.914,.79,5.83,.23,TRIM,.04)
    m.tablet(-.305,0,4.921,.921,6.96,1.912,BASE,.036)
    for s in (-1,1):
        m.tablet(-.203,s*3.101,-.164,.754,.666,5.164,BASE,.026)
        for z in (.303,1.402,3.533,4.625):
            m.tablet(.113,2.834*s,z-.191,.094,.341,.064,IRON,.008)
            m.turn(.13,2.69*s,z-.202,[(0,.055),(.025,.074),(.078,.074)],IRON,10)
    with place(m,.215,0,6.883):
        rose(m,1.26,9,"23_88_32_26")
    for i in range(5):
        x=.354+i*.26
        d=2.89+i*.373
        hood(m,x,d,4.875+.427*i,4.964,.198,GREY if i%2 else BASE,19)
        hood(m,x+.177,d+.071,4.97+.426*i,4.964,.074,TRIM,19)
        for s in (-1,1):
            # The innermost shaft is slimmer to clear the strap ends.
            y=s*(d if i else 3.043)
            profile=[(0,.411),(.427,.404),(.515,.32),(.631,.334),
                     (.831,.206),(.915,.172),(4.491,.169),(4.55,.241),
                     (4.65,.243),(4.889,.336),(5.037,.332)]
            m.turn(x,y,-.071,[(h,r if i else .69*r) for h,r in profile],GREY,14,.081)
            for h in (.721,2.867,4.733):
                m.turn(x,y,h,[(0,.218),(.061,.254),(.105,.231)],TRIM,10)
            for a in (-1.1,-.55,0.,.55,1.1):
                # Curled waterleaf capitals face the light at the jamb.
                m.fittings.tube([(x+r*cos(a),y+r*sin(a)*(1. if i else .64),z) for r,z in
                                ((.165,4.534),(.232,4.663),(.336,4.728),(.36,4.813),(.311,4.848))],
                               [.062,.047,.078,.073,.031],STONE,7,axis=(0,0,1))
    # Each voussoir spans two successive radii so mortar lines follow the arch.
    for s in (-1,1):
        for i in range(24):
            rings=[]
            for t in ((i+.008)/24,(i+.992)/24):
                y,z=pointed(4.553,6.72,t)
                u,v=pointed(5.171,7.614,t)
                rings.append([(-.14,s*y,z+4.964),(1.438,s*y,z+4.964),
                              (1.434,s*u,v+4.964),(-.14,s*u,v+4.964)])
            m.loft(rings,rng.choice((GREY,STONE,BASE)))
            y,z=pointed(4.776,7.11,(i+.5)/24)
            m.turn(1.442,s*y,4.882+z,[(0,.066),(.104,.143),(.201,.057)],TRIM,6)
        # Stone cheeks step back into the same plane as each clustered shaft.
        for i in range(5):
            r=.317+.26*i
            m.tablet(r*.5-.239,s*(3.114+i*.378),-1.39,r+.368,.405,6.221,WALL,.029)
        m.tablet(.847,s*4.026,4.728,1.922,2.485,.298,TRIM,.065)
    hood(m,1.435,5.199,7.664,4.962,.172,GREY,21)
    # A thin outer string of carved petals breaks the flash of the upper roll.
    for s in (-1,1):
        for i in range(17):
            y,z=pointed(5.221,7.703,(i+.31)/17.)
            m.tube([(1.439,s*(y+.302*sin(a)),4.988+z+.264*(1.-cos(a)))
                    for a in (0.,.658,1.376,2.018,2.923)],
                   [.092,.103,.08,.131,.069],GREY,7)
    m.turn(1.451,0,12.414,[(0,.187),(.34,.251),(.48,.114),(.63,.084),
                           (1.97,.077),(2.11,.099)],BASE,8)
    m.rosette(1.451,0,13.79,.392,0,BASE,.166,23)
    m.tube([(1.451,y,13.79) for y in (-.65,-.57,.57,.65)],
           [.129,.076,.076,.129],BASE,8)


def gable(m,r,base,peak):
    relief(m,[(-r,base),(r,base),(0,peak)],(-.343,.224),WALL)
    for s in (-1,1):
        m.tube([(.271,s*r,base),(.271,0.,peak)],.353,GREY,7)
        for j in range(11):
            f=(j+.33)/11
            m.turn(.273,s*(1.-f)*r,base+f*(peak-base),
                   [(0,.217),(.582,.191),(.723,.289),(.961,.069)],TRIM,6)
    pinnacle(m,.126,0,peak-.43,4.118,.367)
    with place(m,.224,0,base+2.967):
        rose(m,1.872,10,GLASS)


def sconce(m):
    """Rain hood, leaded amber glass and wrought scroll beside the west door."""
    m.tablet(.158,0,-.494,.326,.245,1.244,IRON)
    m.tube([(.077,0,-.192),(.432,0,.193),(.661,0,.337),(.846,0,.562)],
           [.112,.079,.06,.081],IRON,9,axis=(0,1,0))
    m.tube([(.3,0,.331),(1.084,0,.331)],.044,IRON,8,axis=(0,1,0))
    m.turn(.884,0,.224,[(0,.047),(.191,.211),(.232,.267),
                         (.274,.276),(.313,.228)],COPPER,8)
    m.turn(.884,0,.53,[(0,.177),(.547,.226)],"23_247_152_54",8)
    for a in circle(8):
        m.tube([(.884+r*cos(a),r*sin(a),z) for r,z in
                ((.183,.493),(.232,1.093))],.019,IRON,5)
    m.turn(.884,0,1.061,[(0,.279),(.067,.319),(.093,.275),(.2,.164),
                          (.392,.034),(.451,.068),(.576,.013)],COPPER,8)


def vestibule(m):
    """The west tower is hollow up to the first nave wall, 8 m behind the door."""
    ash="32_61_61_59"
    dark="32_29_29_28"
    # The flags meet the rear edge of the stair landing. One wide, worn sill
    # extends beneath both doors, just proud of the interior paving.
    m.tablet(-.217,0,-.216,.554,5.594,.219,TREAD,.019)
    m.tablet(-3.84,0,-.359,7.91,6.85,.321,dark)
    for i in range(9):
        x=-.914-i*.84
        for j in range(6):
            m.tablet(x,1.116*(j-2.5),-.192,.834,1.109,.174,
                     "32_67_66_61" if (i+j)%3 else ash,.013)
    m.tablet(-7.77,0,-.205,.312,6.984,6.941,"33_12_13_15",.026)
    m.tablet(-4.1,0,6.281,7.96,6.89,.51,dark)
    for s in (-1,1):
        m.tablet(-4.02,s*3.372,-.112,7.988,.221,6.68,ash)
        m.tablet(-4.12,s*3.246,-.098,7.663,.242,.518,BASE,.049)
        m.tablet(-4.12,s*3.228,2.841,7.672,.231,.163,ash,.037)
    for x in (-3.135,-6.324):
        hood(m,x,3.18,3.334,2.974,.163,ash,16)
        hood(m,x+.122,3.135,3.268,2.974,.079,BASE,16)
        for s in (-1,1):
            m.turn(x,s*3.137,-.099,[(0,.34),(.469,.32),(.513,.236),(.617,.258),
                   (.729,.177),(2.809,.181),(2.853,.226),(2.94,.256),(3.083,.317)],ash,12)
    # A pierced oak screen leaves the centre aisle in near-black silhouette.
    oak="33_37_29_22"
    hood(m,-5.804,1.433,2.175,2.049,.129,oak,14,-.07)
    hood(m,-5.743,1.355,2.094,2.049,.062,IRON,14,-.07)
    m.tablet(-5.859,0,5.476,.269,6.438,.147,oak)
    m.rosette(-5.842,0,4.911,.593,0,oak,.148,30)
    m.rosette(-5.762,0,4.911,.497,6,COPPER,.087,48)
    for s in (-1,1):
        m.tablet(-5.898,s*2.368,-.124,.212,1.789,1.108,oak)
        for z in (.927,3.548):
            m.tablet(-5.859,s*2.313,z,.278,1.967,.153,oak)
        # Carry each mullion down to the curved head of the doorway or rail.
        radius=(1.433**2+2.175**2)/(2*1.433)
        for j in range(8):
            y=.5835+j*.367
            z=2.049+sqrt(radius**2-(y+radius-1.433)**2) if y<1.433 else 3.627
            m.tablet(-5.842,s*y,z,.123,.074,5.527-z,oak,.009)
            if j<7:
                with place(m,-5.818,s*(y+.1835)):
                    hood(m,0,.1835,.357,5.129,.037,oak,7)
        for j in range(5):
            m.tablet(-5.786,s*(1.637+j*.346),.061,.097,.277,.812,oak,.029)
        for j in range(4):
            y=s*(1.71+j*.423)
            with place(m,-5.838,y):
                hood(m,0,.201,.423,3.179,.046,oak,7,.966)
                m.rosette(.041,0,3.104,.147,3,COPPER,.139,16)
        # Keep the middle of the passage clear behind the oak screen.
        for x,y,z in ((-3.579,1.786,1.569),(-6.817,1.214,1.276)):
            m.turn(x,y*s,-.079,[(0,.249),(.187,.201),(.233,.111),(.316,.149),
                   (.454,.061),(z-.162,.062),(z-.096,.144),(z,.083)],IRON,9)
            m.tablet(x,s*y,z-.108,.191,.663,.082,COPPER)
            for j in (-1,0,1):
                w=s*(y+j*.238)
                h=z+(.389 if not j else .191+j*s*.074)
                m.turn(x,w,z-.067,[(0,.051),(.068,.104),(.099,.092)],COPPER,8)
                m.turn(x,w,z,[(0,.048),(h-z,.041)],"32_196_156_102",8)
                m.turn(x,w,h,[(0,.017),(.057,.041),(.103,.031),(.184,.005)],
                       "23_255_184_87",7)


def west(m):
    # Split the old solid ashlar mass and the string course at the opening.
    m.tablet(-5.224,0,7.943,10.448,18.22,25.357,WALL,.063)
    m.tablet(-5.224,0,-8.,10.448,18.22,9.28,WALL,.049)
    for s in (-1,1):
        m.tablet(-5.224,s*6.235,1.236,10.448,5.75,6.768,WALL,.033)
        m.tablet(.114,s*6.092,1.125,.741,6.516,.354,TRIM,.093)
    for z in (15.945,30.86,33.):
        m.tablet(.114,0,z,.741,18.7,.354,TRIM,.093)
    stair(m)
    with place(m,0,0,1.35):
        entry(m)
        vestibule(m)
    with place(m,0,0,23.419):
        rose(m,6.62,16,"23_44_42_46")
        # Individual voussoirs separate the wheel from the ashlar wall.
        # A bevel on the outer arris catches the light above the porch.
        for i in range(48):
            rings=[]
            for t in (.023,.976):
                a=(i+t)*pi/24
                rings.append([(x,r*cos(a),r*sin(a)) for x,r in
                              ((-.11,6.824),(.294,6.824),(.515,7.128),
                               (.51,7.353),(.327,7.508),(-.11,7.508))])
            m.loft(rings,STONE if i%3 else GREY)
    for s in (-1,1):
        with place(m,0,5.853*s,1.881):
            lancet(m,.529,12.39,split=False)
        with place(m,1.235,7.222*s,3.577):
            sconce(m)
        for z in (18.017,28.853):
            with place(m,0,5.681*s,z):
                m.rosette(.179,0,0,.737,0,GREY,.166,21)
                m.rosette(.238,0,0,.593,4,TRIM,.167,21)
    # Continuous row of short blind arches below the upper gable.
    for j in range(-7,8):
        with place(m,0,1.119*j,31.287):
            lancet(m,.447,1.421,BASE,False)
    gable(m,9.123,33.,43.877)


def belfries(m):
    for s in (-1,1):
        with place(m,-8.,s*16.):
            m.tablet(0.,0.,-8.,16.,16.,37.943,WALL,.282)
            m.tablet(0.,0.,29.58,15.37,15.37,15.459,WALL,.224)
            for z,r in ((1.99,16.714),(14.818,16.6),(29.65,16.53),(43.67,16.06),(44.639,16.27)):
                m.tablet(0.,0.,z,r,r,.578,GREY,.126)
            for angle in circle(4):
                with place(m,0,0,angle=angle):
                    # Slightly projecting stone piers mark the octagonal transition.
                    m.tablet(7.778,7.824,-8.,3.075,3.073,35.95,WALL,.293)
                    m.tablet(7.621,7.617,27.867,2.48,2.48,15.673,STONE,.133)
                    pinnacle(m,7.632,7.619,42.81,13.43,1.233)
                    for z in (1.91,7.95,15.361,27.807,43.351):
                        r=3.513 if z<=28 else 2.829
                        m.tablet(7.773,7.777,z,r,r,.422,TRIM,.089)
                    for dx,dy in ((1.412,.783),(.783,1.412)):
                        x,y=7.778+dx,7.824+dy
                        m.turn(x,y,-.384,[(0,.339),(1.017,.308),(1.15,.266),
                                         (2.219,.239),(2.626,.181),(25.6,.179),
                                         (26.05,.262),(27.42,.051)],GREY,9)
                        for z in (4.271,10.858,13.416,18.8,23.2):
                            m.turn(x,y,z,[(0,.214),(.066,.265),(.211,.241)],STONE,8)
                    for y in (-3.029,3.029):
                        with place(m,7.685,y,30.937):
                            lancet(m,2.12,11.67)
                    if angle==0. or sin(angle)*s>.89:
                        with place(m,8.,0):
                            plinth(m,12.932,5,round(191.2+angle*17+s*19))
                        for y in (-3.022,3.022):
                            with place(m,8.,y,16.2):
                                lancet(m,2.395,12.583)
                        with place(m,8.,0,2.941):
                            lancet(m,3.238,11.292)
                    if angle==0.:
                        for y in (-5.674,5.674):
                            m.tablet(8.862,y,-8.,3.713,1.825,13.69,WALL,.277)
                            m.tablet(8.552,y,4.8,2.878,1.458,13.271,WALL,.152)
                            m.tablet(8.328,y,17.91,1.863,1.117,13.894,STONE,.152)
                            for z,w in ((.433,2.),(5.216,1.821),(13.,1.606),
                                        (17.613,1.531),(30.228,1.336)):
                                m.tablet(8.499,y,z,2.314*w,w+.396,.372,TRIM,.073)
                            pinnacle(m,9.237,y,30.54,9.4,.739)
                            m.turn(9.963,y,5.31,[(0,.347),(9.418,.236),(11.02,.053)],GREY,8)
                            with place(m,10.708,y,1.398):
                                lancet(m,.575,3.508,BASE,False)
                        for y in (-5.827,0.,5.827):
                            m.turn(7.71,y,30.3,[(0,.424),(10.718,.298),(11.,.484),
                                               (11.291,.373),(13.61,.229)],TRIM,9)


def roof(m, length, half_width, z, apex):
    relief(m,[(-half_width,z),(half_width,z),(0.,apex)],(-length,0.),SLATE)
    for s in (-1,1):
        m.tablet(-length*.5,s*half_width,z-.463,length,.706,.554,GREY,.073)
        count=round(length/2.18)
        for i in range(count):
            x=-length*(i+.17)/count
            m.tube([(x,s*half_width,z),(x,0,apex)],.084,COPPER,6)
    m.tablet(-length*.5,0,apex-.261,length,.442,.556,COPPER,.091)


def nave(m):
    m.tablet(-43.,0,-8.,70.,18.,41.18,WALL,.118)
    with place(m,-.04,0):
        roof(m,78.,9.36,33.,43.877)
    for s in (-1,1):
        with place(m,-54,0,angle=s*pi/2):
            # Transepts. Upper windows are framed by the gable and the corner piers.
            m.tablet(15,0,-8.,30.,18.,41.153,WALL,.141)
            with place(m,30.,0):
                roof(m,30.,9.342,32.909,43.344)
                gable(m,9.045,33.024,43.344)
                plinth(m,15.691,4,s*361)
                with place(m,0,0,23.373):
                    rose(m,6.164,14,GLASS)
                m.tablet(0,0,15.503,.791,18.12,.486,GREY,.117)
                for y in (-4.77,0.,4.77):
                    with place(m,0,y,1.816):
                        lancet(m,1.783,12.744,HEARTH if y==0 else GLASS)
                for t in (-1,1):
                    m.tablet(0.,t*8.5,-8.,2.514,2.192,41.,WALL,.139)
                    for z in (0.,6.74,15.316,23.607,31.776):
                        m.tablet(.08,t*8.5,z,2.966,2.719,.44,TRIM,.118)
                    pinnacle(m,.162,t*8.5,32.215,12.457,1.108)
                    for i in range(3):
                        with place(m,-(i+.5)*6.,t*9.,21.,t*pi/2):
                            lancet(m,1.978,10.902)
                    for x in (-7.88,-3.47):
                        with place(m,x,t*9.,1.722,t*pi/2):
                            lancet(m,1.609,13.95)

    # A raised polygonal choir over a lower, outward-stepping ambulatory.
    # Flat stone faces meet the semicircle's chord exactly.
    for radius,z,top,w,window in ((14.57,-8.,14.618,2.17,2.009),
                                  (9.02,13.,33.,1.511,20.696)):
        for i in range(7):
            az=pi/2+(i+.5)*pi/7
            d=radius*cos(pi/14)
            width=radius*sin(pi/14)
            with place(m,-78.,0,angle=az):
                m.loft([[(u,v,h) for u,v in ((-.893,-.152),(d,-width),(d,width),
                                               (-.893,.152))] for h in (z,top)],WALL)
                with place(m,d,0,window):
                    lancet(m,w,11.013)
                if z<0.:
                    with place(m,d,0):
                        plinth(m,width*2.,4,83+i)
                m.tablet(d,0,top-.388,.694,width*2.13,.458,GREY,.078)
                inner,rise=(8.318,5.919) if z<0. else (.351,10.799)
                m.loft([[(u,t*u*sin(pi/14)/cos(pi/14),h+dz) for t,dz in
                         ((-1,-.342),(1,-.342),(1,.039),(-1,.039))]
                        for u,h in ((d+.21,top),(inner,top+rise))],SLATE)
        for i in range(8):
            az=pi/2+i*pi/7
            with place(m,-78.,0,angle=az):
                m.tablet(radius,0.,z,1.51,1.374,top-z,STONE,.184)
                pinnacle(m,radius,0.,top-.21,6.153,.697)


def flying_buttress(m):
    """One full structural bay normal to the nave, outer pier to the high vault."""
    # The lower half tapers in steps and shows a narrow blind niche.
    m.tablet(24.224,0,-8.,4.19,2.514,19.2,WALL,.178)
    m.tablet(23.826,0,10.962,3.39,2.221,8.51,WALL,.147)
    m.tablet(23.478,0,19.33,2.92,1.964,4.515,STONE,.135)
    for z,run in ((1.44,4.44),(10.753,4.451),(19.118,3.572),(23.382,3.211)):
        m.tablet(22.043+run*.5,0,z,run,1.+.451*run,.421,GREY,.088)
    with place(m,26.329,0,2.126):
        lancet(m,.741,7.84,BASE,False)
    with place(m,26.319,0):
        plinth(m,2.339,4,1298)
    pinnacle(m,23.478,0,23.21,10.451,1.041)
    for s in (-1,1):
        m.turn(26.125,s*1.127,0.,[(0,.391),(1.624,.391),(1.771,.217),
                                  (10.529,.207),(10.971,.278),(12.411,.083)],GREY,8)
    # Both relieving arcs are solid below their raking, lead-capped stringers.
    for z,fall in ((24.782,6.701),(31.357,6.741)):
        def span(t):
            return (8.89+t*14.19,z-t*fall,z-1.516-t*fall*.514-fall*1.34*(1.-sqrt(1.-t*t)))
        rings=[]
        for i in range(18):
            u,v,w=span(sin(i*pi/34))
            rings.append([(u,k,h) for k,h in ((-.57,v),(.57,v),(.57,w),(-.57,w))])
        m.loft(rings,STONE)
        m.loft([[(u,k,v+h) for k,h in ((-.698,0.),(-.698,.159),(-.571,.242),
                                         (.571,.242),(.698,.159),(.698,0.))]
                for u,v,_ in (span(0.),span(1.))],GREY)
        for s in (-1,1):
            m.tube([(u,.507*s,w) for u,_,w in (span(sin(i*pi/28)) for i in range(15))],
                   .119,TRIM,6,axis=(0,1,0))
    # A secondary arch carries the exterior pier into the aisle wall.
    with place(m,20.586,0,angle=pi/2):
        hood(m,0,2.285,4.688,8.094,.551,STONE)


def aisles(m):
    for side in (-1,1):
        with place(m,0,0,angle=side*pi/2):
            for start,end in ((-45.,-15.4),(-78.,-63.)):
                length=end-start
                middle=-side*(start+end)*.5
                m.tablet(13.597,middle,-8.,10.806,length,22.327,WALL,.194)
                m.tablet(18.977,middle,1.251,.835,length,.457,TRIM,.074)
                m.tablet(18.911,middle,14.241,1.048,length,.517,TRIM,.113)
                with place(m,19.,middle):
                    plinth(m,length,4,round(middle*51))
                m.loft([[(x,middle+t*length*.5,z) for x,z in
                         ((8.65,14.411),(19.489,14.411),(8.65,20.718))]
                         for t in (-1,1)],SLATE)
                for i in range(round(length/2.5)):
                    u=middle+length*.5-i*2.5
                    m.tube([(8.79,u,20.695),(19.353,u,14.473)],.066,COPPER,6,axis=(0,1,0))
            for j,x in enumerate((-22.5,-31.5,-40.5,-67.5,-75.)):
                with place(m,19.,-side*x,2.023):
                    lancet(m,2.832 if x>-72 else 1.944,11.052,HEARTH if j==1 else GLASS)
                with place(m,9.,-side*x,20.647):
                    lancet(m,3.02 if x>-72 else 1.88,11.213)
            for x in (-18.,-27.,-36.,-45.,-63.,-72.):
                with place(m,0,-side*x):
                    m.tablet(9.316,0,19.31,1.581,1.687,14.117,GREY,.179)
                    pinnacle(m,9.451,0,32.691,6.486,.741)
                    m.tablet(19.,0.,-8.,1.709,1.82,22.733,STONE,.118)
                    if x not in (-45.,-63.):
                        flying_buttress(m)
                    else:
                        pinnacle(m,19.,0.,14.311,6.926,.74)


def build():
    pieces={}
    fittings=Carving()
    for label,carve in (("Nave",nave),("Aisles",aisles),("West",west),
                        ("Bell",belfries),("Spires",spires),("Cross",crossing)):
        name="ValeOrra"+label
        model=Carving()
        model.fittings=fittings
        carve(model)
        pieces[name]=[model.finish(name)]
    pieces["ValeFaceOrra"]=[fittings.finish("ValeFaceOrra")]
    for label,side in (("L",1),("R",-1)):
        name="ValeOrraPortal"+label
        leaf=Carving()
        portal_leaf(leaf,side)
        pieces[name]=[leaf.finish(name)]
    return pieces
