"""Stone crossing and matching open balustrade, in metres. The front faces +X."""
from math import cos, sin, pi
from Keep import Carving, circle

ASH = "32_158_150_134"
CAP = "32_182_175_157"
SHADE = "32_115_109_101"
MARBLE = "32_139_131_120"
BRASS = "25_166_121_54"


def arcade(m, x, y, z, length, bays, height, return_rail=False):
    """Cusped openings between continuous sill and saddle-back handrail."""
    pitch = length/bays
    for level, width, h, material in [(0,.27,.121,SHADE),(.11,.22,.052,ASH),
                                       (.818,.245,.106,ASH),(.904,.32,.096,CAP)]:
        m.tablet(x,y,z+height*level,width,length,h*height,material,.013)
    for i in range(bays):
        c = y-length*.5+pitch*(i+.5)
        def rib(points,r,material):
            m.tube([(x,c+a*pitch,z+b*height) for a,b in points],r,material,6)
        for s in (-1,1):
            post = c+s*(.5*pitch-.053)
            m.turn(x,post,z+height*.141,[(0,.054),(.057,.061),(.092,.043),
                   (.36*height,.042),(.386*height,.054),(.65*height,.053)], MARBLE,6)
            rib([(s*a,b) for a,b in ((.37,.44),(.36,.57),(.324,.68),(.19,.76),(0,.82))],
                .051,ASH)
            rib([(s*a,b) for a,b in ((.42,.44),(.29,.451),(.203,.54),(.22,.61),(.32,.67))],
                .027,CAP)
        if return_rail:
            rib([(-.198,.556),(-.09,.575),(0,.674),(.09,.575),(.198,.556)],.022,ASH)
            m.rosette(x,c,z+.306*height,.124,4,MARBLE,.164,16)
            for side in (-1,1):
                m.rosette(x+side*.034,c,z+.734*height,.055,0,CAP,.32,10)


def rose(m, x):
    # Leave an aperture in both faces for the in-engine stained glass.
    for dx,r,w,material in ((-.063,.796,.089,SHADE),(.043,.803,.062,ASH),
                             (.08,.747,.026,CAP),(.061,.717,.034,MARBLE),
                             (.049,.214,.03,ASH),(.046,.149,.014,BRASS)):
        m.rosette(x+dx,0,6.19,r,0,material,w/r,48 if r>.6 else 20)
    m.rosette(x+.062,0,6.19,.131,5,CAP,.127,25)
    for angle in circle(10):
        def pt(u,v):
            return (x+.039,u*cos(angle)-v*sin(angle),6.19+u*sin(angle)+v*cos(angle))
        m.tube([pt(.199,0),pt(.679,0)],.021,MARBLE)
        m.tube([pt(r,t) for r,t in ((.223,0),(.31,-.075),(.441,-.09),(.559,-.069),
                 (.619,0),(.559,.069),(.441,.09),(.31,.075))],.018,ASH,5,True)
        a=angle+pi/10
        m.rosette(x+.048,.591*cos(a),6.19+.591*sin(a),.086,0,CAP,.21,12)
    for s in (-1,1):
        m.tube([(x+.065,s*y,z) for y,z in ((1.126,6.65),(.822,6.8),(.368,7.013),
                (.105,7.26),(0,7.387))],.064,ASH)
    m.turn(x,0,7.006,[(0,.147),(.177,.105),(.238,.131),(.312,.074),
                     (.484,.043),(.533,.077),(.665,.006)],CAP,8)


def pin(m,x,y):
    m.tablet(x,y,5.493,.422,.418,1.206,MARBLE)
    for h,w in ((5.572,.49),(5.76,.425),(6.593,.483),(6.704,.506)):
        m.tablet(x,y,h,w,w,.095,ASH)
    m.turn(x,y,6.797,[(0,.21),(.07,.171),(.104,.192),(.42,.124),(.761,.043),
                     (.793,.078),(.845,.071),(.98,.002)],CAP,8)
    for a in circle(4):
        m.turn(x+.147*cos(a),y+.147*sin(a),6.83,[(0,.059),(.188,.065),(.442,.007)],ASH,6)
        m.turn(x+.206*cos(a),y+.206*sin(a),5.832,[(0,.051),(.628,.041),(.789,.051)],ASH,6)


def vault(m,centre,radius,rise,spring,scale):
    # One sweep describes the solid shell, concentric archivolts and inner soffit.
    steps = 24 if scale==1 else 13
    for side in (-1,1):
        def arc(i,offset=0.):
            a=i/steps
            # The crown meets at a slight point. The tangent at the foot is vertical.
            return (centre+side*(radius+offset)*cos(a*pi*.5),
                    spring+(rise+offset)*(.235*a+.765*sin(a*pi*.5)))
        rings=[]
        for i in range(steps+1):
            y,z=arc(i)
            rings.append([(0,y,z),(-2,y,z),(-2,y,5.459),(0,y,5.459)])
        m.loft(rings,SHADE)
        for x,sign in [(0,1),(-2,-1)]:
            for projection,offset,width,material in [(.014,0,.084,MARBLE),
                            (.038,.115,.038,CAP),(.014,.203,.068,ASH),(.085,.31,.064,CAP)]:
                m.tube([(x+sign*scale*projection,*arc(i,scale*offset)) for i in range(steps+1)],
                       scale*width,material,7)
            # Individual keystones between the inner and outer rolls.
            for i in range(steps):
                a,b=arc(i+.027,.022*scale),arc(i+.973,.022*scale)
                c,d=arc(i+.973,.321*scale),arc(i+.027,.321*scale)
                m.loft([[(x+sign*t*scale,*p) for p in (a,b,c,d)] for t in (-.041,.046)],
                       ASH if i%3 else MARBLE)
        if scale==1:
            for x in (-.319,-1.,-1.681):
                m.tube([(x,*arc(i)) for i in range(steps+1)],.073,MARBLE)
            for direction in (-1,1):
                m.tube([(-1+direction*.857*(1-i/steps),*arc(i)) for i in range(steps+1)],.084,ASH)


def bridge(m):
    vault(m,0,3.135,2.604,2.6,1)
    m.tablet(-1,0,5.442,2.2,10.8,.138,ASH,.023)
    m.tablet(-1,0,5.356,2.073,10.8,.101,MARBLE)
    for s in (-1,1):
        vault(m,s*4.23,.665,1.33,3.09,.593)
        # Bundled shafts rise from stepped octagonal plinths.
        for y,w in ((3.35,.439),(5.106,.56)):
            m.tablet(-1,y*s,-.218,2,w,5.66,SHADE)
            for z,h,d in [(-.165,.437,.56),(.253,.171,.515),(2.49,.133,.513),
                            (2.607,.103,.562),(3.015,.126,.527),(5.22,.152,.537)]:
                m.tablet(-1,y*s,z,2.23,d,h,ASH,.027)
            for x in (-.04,-1.96):
                for j in (-1,0,1):
                    m.turn(x+(.084 if x>-1 else -.084),s*y+j*.167,.407,
                           [(0,.111),(.154,.096),(.194,.074),(1.897,.073),(1.97,.119),
                            (2.082,.127),(2.233,.087),(2.609,.079)],ASH if j else CAP,8)
            for x in (-.16,-1.84):
                pin(m,x,s*y)
        for x in (-.16,-1.84):
            arcade(m,x,s*2.054,5.58,2.492,4,1.12)
            arcade(m,x,s*4.249,5.58,1.72,3,1.12)
        for x,sign in [(0,1),(-2,-1)]:
            for y,z,r in ((2.69,4.978,.321),(3.36,4.29,.284),(4.984,4.823,.267)):
                m.rosette(x+sign*.088,s*y,z,r,0,ASH,.128)
                m.rosette(x+sign*.097,s*y,z,r*.851,4,CAP,.127)
                m.rosette(x+sign*.093,s*y,z,r*.322,0,MARBLE,.26,10)
            m.tube([(x+sign*.06,y*s,z) for y,z in ((1.764,5.348),(2.542,4.89),
                    (3.34,3.87),(4.23,4.747),(5.219,3.695))],.052,MARBLE)
    rose(m,0)
    # Mirror the rear tracery so the glass sits inside the leadwork on both faces.
    k=len(m.p)
    rose(m,-2)
    m.p[k:]=[(-4-x,y,z) for x,y,z in m.p[k:]]
    m.turn(-1,0,4.963,[(0,.027),(.108,.157),(.186,.119),(.224,.21),(.271,.216)],CAP,10)


def build():
    arch,rail=Carving(),Carving()
    bridge(arch)
    arcade(rail,0,0,0,2.4,6,.91,True)
    return {"WyndArch":[arch.finish("WyndArch")],"WyndRail":[rail.finish("WyndRail")]}
