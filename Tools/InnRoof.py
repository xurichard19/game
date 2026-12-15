"""High Wynd's jettied attic, crow-stepped ends and intersecting slate roofs."""
from math import cos, pi, sin
from random import Random
from Keep import pointed


OAK = "33_86_73_61"
TAR = "33_58_42_34"
LIME = "39_133_128_114"
ASH = "32_125_119_110"
CAP = "32_155_148_133"
LEAD = "34_59_64_66"
COPPER = "38_92_85_69"
SLATES = ("27_66_72_82", "27_60_65_76", "27_59_67_79", "27_74_79_85", "27_65_71_77")
RIDGE = -4.04
BAY = 1.60
EAVE = 10.57
RUN = 4.70
RISE = 5.83


def relief(m, x, depth, outline, material):
    m.loft([[(a,y,z) for y,z in outline] for a in (x-depth,x)],material)


def truss(m, x, y, z, u, v, width, material=OAK):
    """Square section tie or brace crossing the face of the wall."""
    scale=.5*width/((v-z)**2+(u-y)**2)**.5
    a,b=(v-z)*scale,(y-u)*scale
    relief(m,x,width,[(y+a,z+b),(u+a,v+b),(u-a,v-b),(y-a,z-b)],material)


def lancet(m, x, y, sill, width, height, glass):
    spring=sill+height-width*1.29
    arc=[pointed(width,width*1.29,i/8) for i in range(9)]
    profile=[(-width,sill),(width,sill)]
    profile.extend((a,spring+b) for a,b in arc)
    profile.extend((-a,spring+b) for a,b in reversed(arc[:-1]))
    relief(m,x,.042,[(y+a,z) for a,z in profile],glass)
    m.tube([(x+.047,y+a,z) for a,z in profile],.068,TAR,8,True)
    m.tube([(x+.089,y+a,z) for a,z in profile[2:]],.031,OAK,6)
    # Soldered diamonds trimmed to the jambs below the pointed light.
    for sign in (-1,1):
        for i in range(-1,6):
            z=sill+.34*i
            lo=max(-width,(sill-z)/1.31)
            hi=min(width,(spring-z)/1.31)
            if hi>lo+.04:
                m.tube([(x+.018,y+sign*t,z+1.31*t) for t in (lo,hi)],.013,LEAD,4)
    truss(m,x+.054,y-width,spring,y+width,spring,.071,TAR)
    m.rosette(x+.027,y,spring+width*.50,width*.485,3,LEAD,.154,18)


def attic(m):
    # The front of the jettied storey sits on the cap of the oriel below.
    m.tablet(.051,0,7.12,.64,10.09,.211,TAR)
    m.tablet(.07,0,7.304,.682,10.11,.076,OAK)
    m.tablet(.071,0,7.34,.367,9.94,3.43,LIME)
    for z,h in ((7.74,.142),(9.97,.155),(10.37,.238)):
        m.tablet(.267,0,z,.232,10.05,h,TAR)
    posts=(-4.91,-3.53,-.95,-.318,.32,2.88,3.52,4.91)
    for y in posts:
        m.tablet(.26,y,7.27,.252,.192,3.25,OAK)
        m.tablet(.281,y,7.3,.32,.24,.36,TAR)
        # Rafters emerge between the timber plates below the projecting slates.
        m.tablet(.383,y,10.253,.69,.164,.209,TAR)
        truss(m,.365,y,9.55,y+.015,10.285,.133)
        m.tube([(.301,y,9.82),(.392,y,10.05),(.619,y,10.31)],.089,OAK,6,axis=(0,1,0))
    for left,right in zip(posts,posts[1:]):
        if right-left<2.:
            truss(m,.343,left,7.88,right,9.97,.131)
            truss(m,.326,right,7.88,left,9.97,.131)
            m.tube([(x,(left+right)*.5,8.925) for x in (.33,.364,.381)],
                   [.044,.047,.023],LEAD,8,axis=(0,1,0))
        for t in (.25,.5,.75):
            m.tablet(.262,left+(right-left)*t,7.33,.153,.081,.44,TAR,.008)
    for y,lights in ((-2.24,2),(BAY,3)):
        m.tablet(.364,y,7.78,.535,2.58,.126,OAK)
        m.tablet(.352,y,7.891,.478,2.53,.068,CAP)
        m.tablet(.331,y,9.983,.41,2.54,.132,OAK)
        for i in range(lights):
            pos=y+(i-(lights-1)*.5)*(2.19/lights)
            glass="23_135_85_42" if y<0 and i==1 else "42_32_39_48"
            lancet(m,.295,pos,7.975,1.095/lights-.064,1.94,glass)
        for k in (-1,1):
            m.tablet(.354,y+k*1.119,7.875,.212,.144,2.133,TAR)
            truss(m,.366,y+k*.58,10.43,y+k*1.196,10.062,.128)


def pitch(m, rng, point, run, span, rows, columns, valley=False):
    """Staggered butt joints and an overlapping lip on each slate course."""
    m.loft([[point(u,v,h) for v,h in ((0,-.134),(span,-.134),(span,0),(0,0))]
            for u in (0,run)],TAR)
    for row in range(rows):
        # Courses shrink a little towards the ridge.
        def step(j):
            f=j/rows
            return run*f*(1+.13*(1.-f))
        joints=[0.]
        for k in range(1,columns+(row%2)):
            joints.append(span*(k-(row%2)*.5+rng.uniform(-.075,.075))/columns)
        joints.append(span)
        for a,b in zip(joints,joints[1:]):
            start=step(row)+rng.uniform(-.008,.008)
            end=step(row+1)+.038
            # Whole buried slates at the cross roof can be omitted.
            if valley:
                x,y,z=point(end,a,0)
                if z+.18<14.-1.55*max(abs(y-BAY),abs(point(end,b,0)[1]-BAY)):
                    continue
            lip=rng.uniform(.049,.065)
            m.loft([[point(u,v,h) for u,h in ((start,.002),(end,-.009),(end,.018),(start,lip))]
                    for v in (a+.003,b-.003)],rng.choice(SLATES))


def cross_gable(m,rng):
    # Forward-facing gable over the projecting bay. The main pitch hides the
    # ends of both valleys. Its oak king post carries the iron finial.
    relief(m,.412,2.733,[(BAY-2.,10.47),(BAY+2.,10.47),(BAY,13.68)],LIME)
    m.tablet(.422,BAY,10.414,.477,4.31,.222,TAR)
    m.tablet(.399,BAY,10.608,.58,4.36,.071,OAK)
    for s in (-1,1):
        def point(u,v,h):
            return (.904-v,BAY+s*(2.22-u),EAVE+1.55*u+h)
        pitch(m,rng,point,2.22,3.38,12,10)
        truss(m,.533,BAY+s*2.04,10.52,BAY,13.73,.205,TAR)
        truss(m,.521,BAY+s*1.54,10.57,BAY+s*.57,11.83,.148)
        truss(m,.54,BAY+s*.567,10.55,BAY+s*.567,12.67,.145,TAR)
        truss(m,.929+s*.007,BAY+s*2.223,10.492,BAY-s*.035,13.964,.209,OAK)
        truss(m,.968,BAY+s*2.196,10.535,BAY,13.91,.054,LEAD)
        # Fold the valley flashing along the line where the two roofs meet.
        def valley(h):
            x=.66-h*RUN/RISE
            y=BAY+s*(2.22-h/1.55)
            z=EAVE+h+.064
            return [(x+a,y+s*b,z+c) for a,b,c in ((-.107,.09,.135),(0,0,0),
                    (.11,-.09,.144),(.11,-.09,.118),(0,0,-.026),(-.107,.09,.109))]
        m.loft([valley(.005),valley(3.43)],LEAD)
        m.turn(.834,BAY+s*2.162,10.091,[(0,.009),(.125,.102),(.262,.061),
               (.344,.123),(.564,.125)],OAK,9)
    lancet(m,.442,BAY,10.82,.411,1.658,"42_34_42_53")
    m.tablet(.408,BAY,10.709,.427,1.26,.113,TAR)
    m.tube([(-2.41,BAY,14.06),(.897,BAY,14.06)],.105,COPPER,10,axis=(0,1,0))
    m.turn(.818,BAY,13.56,[(0,.057),(.208,.157),(.416,.083),(.52,.144),
           (.684,.063),(.775,.116),(.87,.065),(1.31,.006)],COPPER,12)


def stack(m,x,y,top,pots):
    # A stepped haunch of stone, two drip courses, and dark open chimney pots.
    base=14.9
    width=.42*pots+.23
    m.tablet(x,y,base,width,.741,top-base,ASH,.028)
    for side in (-1,1):
        a=x+side*(width*.5)
        z=EAVE+RISE*(1-abs(a-RIDGE)/RUN)
        m.tablet(a,y,z-.067,.193,.916,.314,LEAD,.012)
        m.loft([[(u,y+side*v,EAVE+RISE*(1-abs(u-RIDGE)/RUN)+h)
                 for v,h in ((.325,-.019),(.449,-.019),(.449,.235),(.325,.235))]
                for u in (x-width*.5,RIDGE,x+width*.5)],LEAD)
    for dz,extra,h in ((-.7,.09,.102),(-.215,.14,.126),(-.105,.248,.146)):
        m.tablet(x,y,top+dz,width+extra,.741+extra,h,CAP)
    for i in range(pots):
        a=x+(i-(pots-1)*.5)*.42
        m.turn(a,y,top,[(0,.189),(.158,.19),(.195,.142),(.533,.127),(.598,.168),
               (.673,.16),(.683,.121),(.507,.096)],"35_125_80_54",12)
        m.turn(a,y,top+.493,[(0,.118),(.025,.106)],"34_27_23_21",12)


def roof(m):
    rng=Random(1537)
    attic(m)
    cross_gable(m,rng)
    high=EAVE+RISE
    for s in (-1,1):
        def point(u,v,h):
            return (RIDGE+s*(RUN-u),v-4.94,EAVE+RISE*u/RUN+h)
        pitch(m,rng,point,RUN,9.88,23 if s>0 else 17,31 if s>0 else 22,s>0)
        # Copper gutter with folded bead, interrupted by the gable.
        for lo,hi in (((-4.96,BAY-2.09),(BAY+2.09,4.96)) if s>0 else ((-4.96,4.96),)):
            x=RIDGE+s*RUN
            section=[(x+.104*cos(pi*i/8),EAVE-.029-.103*sin(pi*i/8)) for i in range(9)]
            section += [(x+.089*cos(pi*i/8),EAVE-.029-.088*sin(pi*i/8)) for i in reversed(range(9))]
            m.loft([[(a,y,z) for a,z in section] for y in (lo,hi)],COPPER)
            m.tube([(x+s*.094,y,EAVE-.029) for y in (lo,hi)],.022,LEAD,7)
        # Mortared crow steps stand proud of the two slopes at each party wall.
        for side in (-1,1):
            y=4.887*side
            m.loft([[(RIDGE,v,high),(RIDGE+s*4.33,v,10.69),(RIDGE,v,10.69)]
                    for v in (y-.117,y+.117)],ASH)
            for k in range(11):
                x=RIDGE+s*(k+.5)*.407
                z=high+.132-k*.505
                m.tablet(x,y,z-.94,.405,.289,.942,ASH,.012)
                m.tablet(x,y,z,.46,.35,.088,CAP,.015)
    m.tube([(RIDGE,y,high+.042) for y in (-4.96,4.96)],.151,COPPER,12)
    for i in range(-8,9):
        y=i*.564
        m.tube([(RIDGE,v,high+.042) for v in (y-.025,y+.025)],.174,LEAD,12)
    stack(m,RIDGE+.18,-3.29,17.09,3)
    stack(m,RIDGE-.34,3.97,16.98,2)
