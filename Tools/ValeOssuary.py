"""The Bone Scar. All distances refer to the lower postern at the cliff court.
The dirt shelf and its contents use one topographic function. Place figures
in their own frame first, then settle each piece onto the local soil.
"""
from contextlib import contextmanager
from functools import lru_cache
from math import cos, exp, pi, sin, sqrt, tau
from random import Random

from mathutils import Vector
from Keep import Carving, circle
from ValeCathedral import place


BONE = ("83_212_198_167", "83_193_174_133", "83_178_165_141", "83_221_207_186")
TOOTH = "83_222_212_184"
SOCKET = "83_36_30_24"
CLOTH = ("84_121_57_44", "84_72_86_94", "84_109_87_54", "84_72_66_58")
LINEN = ("84_181_167_133", "84_152_145_130", "84_145_125_94")
SOIL = "85_93_82_68"
ROCK = ("86_85_85_81", "86_113_106_98", "86_107_102_95", "86_72_75_72")
SKIN = "87_166_146_123"
BOOT = "88_52_39_31"
CORD = "88_126_100_68"
WOOD = ("88_99_76_51", "88_129_101_73", "88_88_72_60")
HERB = ("89_72_86_48", "89_95_89_52", "89_100_99_62")
SIDES = (-1, 1)


def soil(x,y):
    # A shallow fan of silt spilling out into a steep skirt of scree.
    return (-12.5-.243*(y-21.5) + .126*sin(1.2*x+.6*y)+.10*sin(1.91*y-.42*x)
            + .045*cos(3.32*x+.4*y) + .045*sin(.21*x*y)*sin(.4*x)
            + .025*x*x - .235*max(y-23.,0.)**2 + .193*max(17.2-y,0.)**2)


@contextmanager
def settle(m,x,y,angle=0.,size=1.,lift=0.):
    first=len(m.p)
    with place(m,x,y,angle=angle,scale=size):
        yield
    for i in range(first,len(m.p)):
        u,v,z=m.p[i]
        m.p[i]=u,v,z+soil(u,v)+lift


@contextmanager
def tip(m,x,y,z,a):
    first=len(m.p)
    yield
    c,s=cos(a),sin(a)
    for i in range(first,len(m.p)):
        u,v,h=m.p[i]
        m.p[i]=x+c*u+s*h,y+v,z-s*u+c*h


def body(m,rows,material,n=12,fold=0.):
    # Row centres run along +Y. Vary pleats in phase across sections.
    rings=[]
    for x,y,z,w,d in rows:
        ring=[]
        for t in circle(n):
            f=1.+fold*(sin(7*t+5*y)+.54*sin(4*t-15*y)+.42*sin(11*t+8*y))
            ring.append((x+w*sin(t)*f,y,z+d*cos(t)*f))
        rings.append(ring)
    m.loft(rings,material)


def oval(m,p,r,mat,n=8):
    x,y,z=p
    a,b,c=r
    body(m,[(x,y+b*s,z,a*w,c*w) for s,w in ((-.96,.31),(-.5,.866),(.22,.986),(.77,.637),(.98,.2))],mat,n)


def shaft(m,a,b,r,dye,cloth=False):
    start=Vector(a)
    axis=Vector(b)-start
    side=Vector((-axis.y,axis.x,0.)).normalized()
    up=side.cross(axis).normalized()
    rings=[]
    profile=((0.,.81),(.11,1.),(.38,.92),(.7,.76),(.89,.84),(.95,.81),(1.,.63)) if cloth else (
              (0.,1.47),(.077,1.54),(.22,.98),(.61,.72),(.84,.96),(.95,1.51),(1.,1.36))
    for f,k in profile:
        base=start+axis*f+side*(sin(pi*f)*r*.47)
        ring=[]
        for t in circle(12 if cloth else 6):
            mod=(1.+.094*sin(5*t+8*f)+.067*cos(4*t-11*f)) if cloth else 1.
            ring.append(tuple(base+(side*cos(t)+up*sin(t))*r*mod*k))
        rings.append(ring)
    m.loft(rings,dye)


def skull(m,dye,jaw=True):
    # The front faces +Z. The face narrows first at the temples then the jaw.
    rows=((-88,39,8,25),(-67,48,14,48),(-42,63,9,61),(-11,70,1,71),
          (13,72,3,77),(42,76,2,84),(75,69,0,74),(99,52,-2,57),(112,24,-7,35))
    body(m,[(0,y*.001,z*.001,w*.001,d*.001) for y,w,z,d in rows],dye)
    for s in SIDES:
        # Recessed orbits, rolled brow and zygomatic arch.
        oval(m,(s*.033,.002,.070),(.024,.025,.013),SOCKET)
        m.tube([(s*(.032+.024*cos(t)),.001+.025*sin(t),.075-.009*cos(t)) for t in circle(11)],
               .006,dye,5,True,axis=(0,0,1))
        m.tube([(s*.065,-.005,.043),(s*.061,-.022,.069),(s*.031,-.036,.073),(s*.023,-.054,.081)],
               [.007,.012,.009,.012],dye,6,axis=(0,1,0))
        if jaw:
            m.tube([(s*.057,-.03,.016),(s*.055,-.084,.033),(s*.026,-.109,.077),(0,-.111,.088)],
                   [.009,.013,.012,.012],dye,6,axis=(0,0,1))
    oval(m,(0,-.042,.072),(.028,.034,.022),dye)
    body(m,[(0,-.042,.092,.014,.005),(0,-.031,.091,.013,.01),(0,-.01,.088,.003,.004)],SOCKET,5)
    for i in range(-4,5):
        m.tablet(.007*i,-.079,.087-.001*i*i,.0064,.011,.009,TOOTH,.0013)


def chest(m,rng,b):
    # Vertebral column, sacrum and paired iliac crests.
    for i in range(19):
        m.turn(0,.026+i*.028,.026,[(0,.016),(.041,.018),(.053,.013)],b,5)
    oval(m,(0,.009,.068),(.049,.087,.035),b)
    for s in SIDES:
        with place(m,s*.085,.028,.068,angle=-.52*s):
            body(m,[(0,-.09,.012,.031,.021),(0,-.023,.012,.037,.044),
                    (0,.054,.008,.064,.038),(0,.088,.018,.057,.027),(0,.112,.022,.035,.009)],b,8)
        m.tube([(s*.085,.037,.114),(s*.093,-.045,.077),(s*.045,-.09,.068),
                (0.,-.082,.099),(s*.043,-.03,.128)],.012,b,6,axis=(0,0,1))
        m.tube([(0,.498,.17),(s*.104,.491,.168),(s*.173,.47,.112)],.011,b,6,axis=(0,0,1))
        broken=rng.uniform(.19,.95)
        for j in range(11):
            w=.068+.079*sin(.4+.24*j)
            arc=pi*(1. if j<7 else 1.-.102*(j-6))
            if j==7 and s>0:arc*=broken
            def rib(a):
                return (s*(.012+w*sin(a)),.477-.019*j-(.024+.006*j)*sin(.78*a),
                        .113-(.052+.026*sin(.29*j))*cos(a))
            m.tube([rib(arc*i/10) for i in range(11)],.0067,b,5,axis=(0,1,0))
    m.tube([(0,.307,.18),(0,.435,.185),(0,.488,.169)],[.009,.015,.022],b,6,axis=(1,0,0))


@lru_cache(maxsize=1)
def face_mesh():
    # Use only the head and short neck from the credited HM08 base.
    from Figures.anatomy import form
    v,groups=form(True)
    points={}
    faces=[]
    for face in groups['body']:
        if min(v[i,2] for i in face)<1.473: continue
        faces.append([points.setdefault(i,len(points)) for i in face])
    return [(x,z-1.61,-y-.051) for x,y,z in v[list(points)]],faces


def fallen(m,rng,bones=False):
    b=rng.choice(BONE)
    suit=rng.choice(CLOTH)
    if bones:
        chest(m,rng,b)
        with tip(m,rng.uniform(-.072,.072),.646,.096,rng.uniform(-1.45,1.15)):
            skull(m,b,rng.random()>.2)
    else:
        # A ragged thigh-length tunic, gathered where the belt and scarf hold it.
        rows=[(-.238,.219,.107),(-.206,.216,.114),(-.163,.221,.12),(-.068,.192,.139),
              (.032,.19,.131),(.117,.146,.127),(.143,.151,.111),(.168,.14,.114),(.193,.158,.12),
              (.291,.164,.128),(.388,.193,.132),(.453,.216,.116),(.487,.186,.09),(.522,.103,.072)]
        body(m,[(.017*sin(y*9),y,.12,w,h) for y,w,h in rows],suit,24,.066)
        body(m,[(0,y,.119,.158,.127) for y in (.127,.164)],BOOT)
        for y in (.489,.513,.539):
            oval(m,(0,y,.121),(.114,.048,.096),rng.choice((suit,BOOT)))
        with tip(m,-.01,.632,.115,rng.choice((-1,1))*rng.uniform(.52,1.42)):
            p,faces=face_mesh()
            origin=len(m.p)
            m.p.extend(p)
            for face in faces:m.face([origin+i for i in face],SKIN)
            oval(m,(0,.041,-.021),(.088,.092,.083),BOOT,12)
            for k in range(13):
                x=(k-6)*.0123
                m.tube([(x,.07,.061-.48*abs(x)),(x,.121,.017),(x*1.05,.101,-.074),
                        (x+sin(k)*.014,.046,-.097)],[.006,.013,.012,.003],BOOT,5)
    for s in SIDES:
        bend=rng.uniform(.01,.64)
        spread=rng.uniform(.34,1.89)
        knee=(s*(.098+.386*sin(bend)),-.40*cos(bend),rng.uniform(.067,.138))
        ankle=(knee[0]+s*.38*sin(bend-.39),knee[1]-.4*cos(bend-.39),.057)
        elbow=(s*(.181+.31*sin(spread)),.452-.309*cos(spread),.075)
        wrist=(elbow[0]+s*.267*sin(spread-.48),elbow[1]-.272*cos(spread-.48),.045)
        for leg,start,mid,end,r in ((True,(.103*s,-.01,.083),knee,ankle,.094),
                                      (False,(s*.173,.448,.12),elbow,wrist,.067)):
            if bones:
                shaft(m,start,mid,.019 if leg else .013,b)
                shaft(m,mid,end,.014 if leg else .01,b)
                shaft(m,(mid[0]+.036*s,mid[1],mid[2]),(end[0]+.025*s,end[1],end[2]),.008,b)
            else:
                shaft(m,start,mid,r,CLOTH[3] if leg else suit,True)
                shaft(m,mid,end,r*.78,BOOT if leg else suit,True)
            with place(m,*end,angle=.88*s if leg else (spread-.46)*s):
                if bones:
                    for j in range(5):
                        x=(j-2)*.014
                        m.tube([(0,0,0),(x*1.6,-.071,.004),(x*1.9,-.105,-.007),(x*2.15,-.159+.008*abs(j-2),-.023)],
                               [.011,.008,.006,.004],b,5)
                elif leg:
                    body(m,[(0,.058,.003,.041,.039),(0,-.008,.012,.058,.06),
                            (.04*s,-.109,.035,.061,.056),(.088*s,-.149,.051,.05,.034)],BOOT,9)
                else:
                    oval(m,(0,-.038,0),(.045,.072,.023),SKIN)
                    for j in range(5):
                        x=(j-2)*.016
                        m.tube([(x,-.056,0),(x*1.13,-.124+.012*abs(j-2),-.006),
                                (x*1.27,-.176+.017*abs(j-2),-.026)],[.011,.009,.006],SKIN,5)


def wrapped(m,rng):
    # Thin sheets follow the shoulders and ankles, pulled in at the cords.
    mat=rng.choice(LINEN)
    rows=((-1.,.049,.041),(-.912,.092,.103),(-.84,.119,.132),(-.76,.105,.081),
          (-.71,.09,.074),(-.67,.108,.084),(-.541,.129,.115),(-.391,.145,.12),
          (-.302,.147,.113),(-.154,.182,.136),(-.009,.223,.128),(.08,.223,.11),
          (.104,.218,.107),(.15,.25,.125),(.261,.244,.14),(.383,.246,.148),(.454,.244,.131),
          (.518,.16,.117),(.545,.1,.076),(.59,.12,.122),(.647,.124,.119),(.695,.1,.094),(.756,.032,.038))
    def centre(y):
        return .021*cos(3*y)-.042*sin(5*y)
    def rise(y):
        return .122+.016*sin(14*y)
    body(m,[(centre(y),y,rise(y),w,h) for y,w,h in rows],mat,28,.064)
    for y,w,h in (rows[4],rows[12],rows[18]):
        for i in range(2):
            m.tube([(centre(y)+1.085*w*cos(a),y+.01*i+.006*cos(a),rise(y)+h*1.07*sin(a))
                    for a in circle(22)],.0061,CORD,5,True,axis=(0,1,0))
    for i in range(5):
        m.tube([(centre(y)+w*sin(i*3+y*5)*.37,y,rise(y)+h*(.905+.13*sin(y*14+i*2)))
                for y,w,h in rows],.009,mat,4)

# Local centre, yaw, profile. Broken diagonals form a mass below the spillway.
# Separate the old remains along its lower edge where silt has washed through.
FALLEN = ((-1.68,18.71,-2.17,'bone'),(-.47,18.53,.72,'clad'),(.87,18.32,-.24,'sheet'),
          (1.91,18.84,2.46,'bone'),(-2.92,19.4,-.82,'sheet'),(-1.63,19.66,1.56,'sheet'),
          (.08,19.95,-.84,'bone'),(1.02,19.77,2.34,'sheet'),(2.59,20.53,-.69,'clad'),
          (1.34,20.84,-1.92,'bone'),(-.21,21.19,1.98,'clad'),(-1.84,21.26,-.08,'bone'),
          (-2.81,21.45,3.12,'sheet'),(-.36,22.11,.96,'sheet'),(1.43,22.66,-.66,'sheet'),
          (-2.59,23.33,-1.91,'bone'),(.19,23.99,.60,'bone'),(4.18,21.95,1.96,'bone'))


def ledge(m,rng):
    # Continuous cap with weathered toes. Only the near contour is swallowed
    # by the cliff. The visible sides fall into the ravine rather than floating.
    rings=[]
    for j in range(67):
        v=(j/66-.5)*2.
        width=9.28-2.2*v*v-.96*v+.47*sin(8*v)+.45*cos(19*v)
        walk=[]
        for i in range(87):
            u=(i/86-.5)*2.
            x=width*u
            y=20.625+v*(7.3+.6*sin(7*u)+.41*cos(14*u)+.32*cos(23*u))
            x+=rng.uniform(-.044,.044)
            y+=rng.uniform(-.036,.036)
            z=soil(x,y)+rng.uniform(-.028,.013)
            walk.append((x,y,z))
        rings.append([(walk[0][0]-2.24,walk[0][1],-39.)]+walk+[(walk[-1][0]+2.,walk[-1][1],-39.)])
    m.loft(rings,SOIL)


def stone(m,rng,x,y,w,d,h,deep=False):
    n=10 if deep else 6
    z=soil(x,y)
    ring=[(cos(t)*w*rng.uniform(.75,1.17),sin(t)*d*rng.uniform(.75,1.16),rng.uniform(-.19,.14)*h)
          for t in circle(n)]
    cut=rng.choice((-.18,.19,.34))*w
    raked=rng.uniform(-.34,.34)*h
    shape=((-2.,1.4),(-.63,1.14),(-.375,1.05),(.12,.924),(.18,.804),(.26,.83),
           (.64,.753),(.812,.735),(.97,.54)) if deep else ((-.96,1.12),(.45,1.),(.82,.68))
    floor=-38. if deep else z-1.8*h
    rings=[]
    for s,k in shape:
        rings.append([(x+a*k+s*cut+rng.uniform(-.041,.041)*w,y+b*k,
                       (floor if s==-2. else z+h*s)+c+a/w*raked)
                      for a,b,c in ring])
    m.loft(rings,rng.choice(ROCK))


def stones(m,rng):
    for s in SIDES:
        for j in range(22):
            y=14.+.658*j+rng.uniform(-.37,.37)
            x=s*(7.55+1.75*cos(1.64*y)+.52*cos(5.67*y))
            stone(m,rng,x,y,rng.uniform(1.83,2.68),rng.uniform(1.43,2.22),rng.uniform(1.27,3.45),True)
        for j in range(17):
            x=s*j*.51
            y=26.98+sin(3*x)+cos(.35*x)
            stone(m,rng,x,y,rng.uniform(.7,1.26),rng.uniform(.9,1.91),rng.uniform(.59,2.),True)
        for j in range(14):
            stone(m,rng,s*j*.68,15.2+rng.uniform(-.47,.37),rng.uniform(.81,1.6),
                  rng.uniform(.6,1.72),rng.uniform(.56,2.16),True)
    for i in range(234):
        x=rng.uniform(-6.1,6.1)
        y=rng.uniform(15.,26.)
        if min((x-u)**2+(y-v)**2 for u,v,_,_ in FALLEN)<.87: continue
        a=rng.uniform(.12,.672)
        stone(m,rng,x,y,a,rng.uniform(.53,1.72)*a,rng.uniform(.49,1.14)*a)
    # Small irregular fans split off the parent rock along each watercourse.
    for i in range(71):
        u,v=rng.uniform(-6.,6.),rng.uniform(16.,25.5)
        for _ in range(rng.randrange(5,17)):
            x=u+rng.uniform(-.45,.45)
            y=v+rng.uniform(-.69,.69)
            r=.02+.117*rng.random()**2
            stone(m,rng,x,y,r,r*rng.uniform(.39,1.74),r*rng.uniform(.6,1.5))


def litter(m,rng):
    # Skulls and interrupted runs of spine rest at different angles.
    for x,y in ((-1.1,20.29),(-2.07,20.42),(-2.66,20.68),(-1.72,22.49),(-2.04,22.67),
                (-1.38,22.81),(-.76,22.94),(.53,22.52),(1.73,21.57),(2.21,21.91),
                (.78,19.13),(-3.27,22.56),(3.14,21.29),(3.47,21.51),(3.62,21.34)):
        with settle(m,x,y,rng.random()*tau,rng.uniform(.91,1.078)):
            with tip(m,0,0,.066,rng.uniform(-1.64,1.67)):
                skull(m,rng.choice(BONE),rng.random()<.32)
        for j in range(rng.randint(3,8)):
            with settle(m,x+rng.uniform(-.44,.44),y+rng.uniform(-.39,.39),rng.random()*tau):
                length=rng.uniform(.083,.248)
                shaft(m,(0,-length,.018),(.02,length,.029),rng.uniform(.009,.022),rng.choice(BONE))
    for x,y,a in ((3.41,19.35,1.421),(-3.8,19.98,-2.11),(-1.1,23.52,.1)):
        with settle(m,x,y,a):
            with tip(m,0,0,.045,.39):
                chest(m,rng,rng.choice(BONE))
    # Discarded bier, waterlogged planking, torn bindings and splinters.
    with settle(m,-3.89,21.69,.27):
        for j in range(4):
            with place(m,-.277+j*.18,rng.uniform(-.18,.1),angle=rng.uniform(-.05,.05)):
                m.tablet(0,0,.02,.172,rng.uniform(1.43,1.97),.042,rng.choice(WOOD),.007)
        for s in SIDES:
            m.tablet(0,.508*s,.061,.846,.127,.055,WOOD[2],.008)
            with place(m,.39*s,0,angle=-.095*s):
                m.tablet(0,0,.012,.067,2.37,.125,WOOD[0],.011)
            for j in range(4):
                m.turn(-.26+.17*j,.5*s,.10,[(0,.014),(.022,.016)],BOOT,5)
        for j in range(2):
            m.tube([(.027*t*cos(t),-.064+.043*t*sin(t),.104+.009*j) for t in (i*.197 for i in range(82))],
                   .013,CORD,5,axis=(0,0,1))
    for x,y in ((-.39,17.34),(3.34,19.03),(-1.15,23.63),(3.8,23.42),(-4.29,22.92)):
        for i in range(rng.randint(4,10)):
            with settle(m,x+rng.uniform(-.47,.5),y+rng.uniform(-.54,.54),rng.random()*pi):
                length=rng.uniform(.23,1.48)
                width=rng.uniform(.041,.103)
                tiplen=rng.uniform(.035,.188)
                m.loft([[(0,-length/2,h),(width,-length/2+.059,h),(width,length/2,h),
                         (width*.57,length/2-tiplen,h),(.011,length/2+.038,h)] for h in (.013,.058)],
                       rng.choice(WOOD))
    for i in range(59):
        x=rng.uniform(-5.5,5.5)
        y=rng.uniform(16.2,24.7)
        with settle(m,x,y,rng.random()*tau):
            def hem(u,v):
                return (.078*v+.017*sin(11*u),u,.027+.019*sin(11*u+v)+.023*abs(u))
            m.loft([[tuple(Vector(hem(j*.045,v))+Vector((0.,0.,z)))
                     for v,z in ((-1.,0.),(.1,0.),(1.,0.),(1.,.007),(.1,.007),(-1.,.007))]
                    for j in range(rng.randrange(4,10))],rng.choice(WOOD+LINEN))


def herbs(m,rng):
    for i in range(99):
        x=rng.uniform(-5.8,5.8)
        y=rng.uniform(16.,25.5)
        if min((x-u)**2+(y-v)**2 for u,v,_,_ in FALLEN)<.27: continue
        hue=rng.choice(HERB)
        for j in range(rng.randrange(16,31)):
            with settle(m,x+rng.uniform(-.14,.14),y+rng.uniform(-.13,.13),rng.random()*tau):
                w=rng.uniform(.007,.022)
                h=rng.uniform(.05,.37)
                reach=rng.uniform(.08,.29)
                m.loft([[(-w*k,t*reach,z),(w*k,t*reach,z),(0,t*reach,z+.009)] for k,t,z in
                        ((.45,0,-.041),(1.,.23,.68*h),(.84,.69,.94*h),(.08,1.,.805*h))],hue)


def build():
    m=Carving()
    ledge(m,Random(371))
    stones(m,Random(938))
    figures=Random(12461)
    for x,y,a,kind in FALLEN:
        with settle(m,x,y,a,figures.uniform(.974,1.08)):
            if kind=='sheet':wrapped(m,figures)
            else:fallen(m,figures,kind=='bone')
    litter(m,Random(860))
    herbs(m,Random(614))
    name='ValeYardOssuary'
    return {name:[m.finish(name)]}
