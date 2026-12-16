"""Osteology of the Bone Scar. Pelvis at origin, sternum facing +Z, neck +Y.
All sections are in metres. The skull and postcranial poses are independent.
"""
from contextlib import contextmanager
from math import cos, sin, pi, tau
from mathutils import Vector as V, Euler
from Keep import circle


DYES = ("83_189_166_130", "83_214_198_161", "83_183_169_144", "83_204_186_153",
        "83_152_135_107", "83_217_203_176", "83_168_152_127")
ROOT = "83_141_118_89"
DEPTH = "83_37_30_22"
TOOTH = "83_227_215_181"
SIDES = (-1,1)


@contextmanager
def turn(m,centre,rotation,ground=None):
    """Rotate a bone group first. Set the lowest extremity down last."""
    first=len(m.p)
    mat=Euler(rotation).to_matrix()
    offset=V(centre)
    yield mat,offset
    pts=[mat @ V(p) for p in m.p[first:]]
    if ground is not None:
        offset.z=ground-min(p.z for p in pts)
    m.p[first:]=[tuple(p+offset) for p in pts]


def sections(m,dye,profile,n=9):
    """Sagittal contour. Each station specifies centre X, Y, Z, width and depth radii."""
    m.loft([[(x+w*sin(a),y,z+d*cos(a)) for a in circle(n)] for x,y,z,w,d in profile],dye)


def knob(m,p,scale,dye,n=6):
    x,y,z=p
    a,b,c=scale
    sections(m,dye,[(x,y+b*t,z,a*w,c*w) for t,w in
                     ((-.94,.39),(-.34,1.),(.49,.94),(.98,.37))],n)


def cup(m,dye,side):
    # The front rim passes under the projecting brow. The inner wall
    # rolls into a dark cup behind the zygomatic arch.
    def edge(t,rise,k):
        c,s=cos(t),sin(t)
        x=.031+.024*c*k*(1.+.08*s)
        y=.004+.020*s*k*(1.+.086*cos(4*t))+.003*c
        return side*x,y,.073-.012*c+rise+.004*s
    m.loft([[edge(a,z,r) for a in circle(15)] for z,r in
            ((-.021,1.45),(-.001,1.32),(.007,1.15),(.009,1.02),
             (.006,.949),(-.004,.929),(-.015,.72),(-.018,.39))],dye,True)
    m.loft([[edge(a,z,r) for a in circle(15)] for z,r in
            ((-.02,1.),(-.001,.949),(.0001,.74))],DEPTH)
    m.tube([(side*x,y,z) for x,y,z in ((.006,.028,.086),(.029,.03,.081),
            (.052,.028,.069),(.061,.019,.057))],[.006,.007,.006,.003],dye,6,axis=(0,0,1))
    m.tube([(side*x,y,z) for x,y,z in ((.061,-.014,.007),(.072,-.017,.036),
            (.062,-.021,.059),(.045,-.026,.073),(.028,-.039,.078))],
           [.007,.006,.011,.012,.01],dye,6,axis=(0,1,0))


def teeth(m,rng,y,z,bottom=False):
    # Incisors, canines and first premolars follow the maxillary arcade.
    for i in range(-6,6):
        if rng.random()<.149:continue
        t=(i+.5)*.228
        w=.0037 if abs(t)<.48 else .0034
        x=.034*sin(t)
        dz=.031*(cos(t)-1.)
        h=.012 if .45<abs(t)<.87 else .008
        if bottom:h=-h*.9
        sections(m,TOOTH,[(x,y+.004*h/abs(h),z+dz,w*.72,.0039),
                          (x,y-.001*h/abs(h),z+dz+.0008,w,.0046),
                          (x,y-h,z+dz,w*.83,.0031)],5)


def skull(m,rng,dye,mandible=True):
    # Deep occiput, temporal constriction, forehead and paired orbital cups.
    sections(m,dye,[(0,y*.001,z*.001,w*.001,d*.001) for y,z,w,d in (
        (-39,-27,36,37),(-22,-24,55,57),(-3,-19,64,73),
        (19,-12,69,79),(33,-4,72,86),(52,-3,75,88),(72,-5,72,83),
        (89,-6,62,72),(104,-7,43,54),(113,-8,24,33),(115,-9,8,12))],15)
    sections(m,dye,[(0,-.069,.067,.028,.018),(0,-.058,.068,.037,.022),
                    (0,-.049,.069,.037,.018),(0,-.032,.062,.044,.015),
                    (0,-.021,.051,.048,.018),(0,-.005,.034,.051,.017)],11)
    for s in SIDES:
        cup(m,dye,s)
        knob(m,(s*.052,-.023,-.013),(.009,.026,.019),dye)
        m.tube([(s*.018,-.043,.075),(s*.012,-.026,.081),(s*.008,-.009,.089),
                (s*.006,.014,.085),(s*.009,.026,.082)],
               [.007,.006,.004,.006,.009],dye,6,axis=(0,0,1))
        m.tube([(s*.032,-.055,.069),(s*.04,-.041,.062),(s*.05,-.024,.049),
                (s*.066,-.022,.034)],[.005,.008,.01,.007],dye,5,axis=(0,1,0))
    sections(m,DEPTH,[(0,-.047,.088,.011,.004),(0,-.04,.091,.014,.009),
                      (0,-.028,.09,.013,.007),(0,-.01,.089,.003,.005)],7)
    m.tube([(0,-.047,.098),(0,-.032,.095),(0,-.019,.091)],[.002,.0015,.001],dye,4)
    teeth(m,rng,-.067,.086)
    if mandible:
        # A few jaws have shifted sideways or slipped away from the maxilla.
        with turn(m,(rng.uniform(-.007,.007),-.03,.012),
                  (rng.uniform(.02,.24),rng.uniform(-.15,.16),rng.uniform(-.088,.088))):
            path=[(-.055,.014,-.013),(-.054,-.009,-.006),(-.054,-.045,.003),
                  (-.047,-.058,.029),(-.032,-.063,.057),(-.016,-.067,.07),(0,-.068,.071)]
            path.extend([(-x,y,z) for x,y,z in path[:-1][::-1]])
            m.tube(path,[.007,.009,.012,.01,.01,.011,.011,.011,.01,.01,.012,.009,.007],dye,7,axis=(0,1,0))
            for s in SIDES:
                m.tube([(s*.053,-.047,.011),(s*.05,-.024,.013),(s*.042,-.004,.018)],
                       [.01,.009,.004],dye,5,axis=(0,0,1))
            teeth(m,rng,-.058,.072,True)


def pelvis(m,dye):
    # Sacral wedge and fan-shaped ilia. Each obturator opening is a loop
    # running from the acetabulum under the ischium to the pubic arch.
    sections(m,dye,[(0,-.087,.023,.011,.01),(0,-.053,.036,.031,.019),
                    (0,-.019,.05,.044,.026),(0,.035,.063,.053,.025),
                    (0,.069,.061,.033,.018)],8)
    for s in SIDES:
        # Fold the iliac blade around the sacrum, keeping its thin rim.
        def row(k,lift):
            return [(s*(x*k+.097*(1.-k)),y*k+.041*(1.-k),z+lift) for x,y,z in
                    ((.028,.033,.051),(.045,.072,.043),(.08,.102,.038),
                     (.122,.102,.055),(.146,.071,.079),(.139,.03,.126),
                     (.124,.006,.132),(.102,-.016,.089),(.064,-.002,.056))]
        m.loft([row(.83,-.013),row(1.,-.009),row(1.,.004),row(.919,.009),row(.32,-.012)],dye)
        knob(m,(s*.081,-.033,.079),(.031,.036,.024),dye)
        path=[(.084,-.023,.09),(.072,-.078,.054),(.057,-.104,.072),
              (.033,-.102,.105),(.006,-.084,.135),(.012,-.065,.146),
              (.051,-.04,.138),(.083,-.026,.112)]
        m.tube([(s*x,y,z) for x,y,z in path],[.018,.015,.015,.01,.01,.013,.011,.017],
               dye,7,True,axis=(0,1,0))
        m.tube([(s*.046,-.018,.049),(s*.059,-.057,.037),(s*.069,-.089,.067)],
               [.009,.014,.012],dye,5)
    knob(m,(0,-.078,.139),(.012,.018,.013),dye)


def torso(m,rng,dye,damaged):
    # Vary curvature and rib spring from person to person. Keep a distinct
    # lumbar gap between the floating ribs and the anterior iliac crests.
    sway=rng.uniform(-.047,.047)
    def bend(y):
        return sway*sin(6.*y)
    for j in range(22):
        y=.065+.023*j
        x=bend(y)
        z=.053+.019*sin(11.*y+.35)
        r=.017+.004*cos(6.*y)
        sections(m,dye,[(x,y+v,z,r*k,r*k*.82) for v,k in
                        ((-.009,.94),(-.005,1.17),(.004,.88),(.01,1.16))],5)
        m.tube([(x-1.68*r,y,z-.007),(x,y-.005,z-.018),(x+1.68*r,y,z-.007)],
               [.004,.008,.004],dye,4,axis=(0,0,1))
    span=rng.uniform(.924,1.054)
    for s in SIDES:
        # Each pair leaves the spine, curves out and turns back towards
        # the sternum. The false ribs turn up under the cartilage margin.
        for j in range(12):
            if damaged and rng.random()<.158: continue
            w=(.085+.068*sin(.291*j+.15))*span
            d=.063+.041*sin(.263*j+.216)
            arc=(3.035 if j<7 else (2.82,2.69,2.47,1.72,1.24)[j-7])
            if (damaged and rng.random()<.36) or rng.random()<.047:
                arc*=rng.uniform(.33,.88)
            y=.487-.019*j
            count=max(5,int(arc*3.55))
            path=[]
            for k in range(count+1):
                a=arc*k/count
                dy=-(.036+.0048*j)*sin(.79*a)+.012*cos(2.7*a)+.016*max(0.,a-2.32)
                path.append((bend(y+dy)+s*(.009+w*sin(a)),y+dy,.052+d*(1.-cos(a))))
            m.tube(path,[.0067+.0018*sin(i*pi/count) for i in range(count+1)],dye,5,axis=(0,1,0))
        # Clavicle and broad scapula behind each shoulder.
        x=bend(.5)
        m.tube([(x+s*u,y,z) for u,y,z in ((.014,.474,.191),(.061,.482,.176),(.091,.496,.166),
                (.133,.502,.127),(.176,.487,.104))],[.013,.008,.007,.008,.012],dye,6,axis=(0,0,1))
        p=[(.048,.471,.01),(.049,.398,.009),(.083,.319,.018),
           (.112,.399,.024),(.178,.465,.072),(.151,.498,.062)]
        m.loft([[(x+s*u,y,z+h) for u,y,z in p] for h in (0,.013)],dye)
        m.tube([(x+s*.055,.447,.02),(x+s*.106,.461,.045),(x+s*.165,.479,.086)],
               [.006,.011,.016],dye,5,axis=(0,1,0))
    m.tube([(bend(y),y,z) for y,z in ((.295,.24),(.351,.256),(.41,.24),(.462,.201),(.481,.193))],
           [.006,.014,.012,.019,.018],dye,7)

# Unequal radii and curved axes distinguish each long bone at a distance.
# Stations are length fraction, cross section, fore-aft depth and lateral bow.
PROFILES={
    "humerus": ((0,1.39,1.65,.02),(.08,1.75,1.52,.24),(.15,1.18,1.02,.21),
                (.25,.83,1.01,.04),(.52,.81,.88,-.28),(.76,.75,.74,-.26),
                (.88,1.29,.87,-.14),(.96,1.83,1.2,0.),(1.,1.47,1.13,0.)),
    "ulna": ((0,1.34,1.24,0.),(.09,1.33,1.74,-.29),(.18,1.12,1.07,-.41),
             (.52,.79,.86,-.5),(.86,.62,.7,-.13),(.97,1.,1.28,0.),(1.,.82,.91,0.)),
    "radius": ((0,1.31,1.29,0.),(.07,.92,1.08,.34),(.16,.88,.97,.42),(.37,.84,.83,.68),
               (.72,.73,.88,.55),(.94,1.44,1.21,.14),(1.,1.66,1.,.1)),
    "femur": ((0.,1.26,1.28,.12),(.079,1.07,.98,.99),(.105,1.94,1.57,1.78),
              (.17,1.36,1.2,1.83),(.27,1.,1.15,1.64),(.47,.857,.92,1.46),
              (.74,.86,.97,.83),(.849,1.22,1.17,.48),(.93,1.88,1.67,.08),
              (.98,2.04,1.46,.08),(1.,1.28,1.04,.06)),
    "tibia": ((0.,1.9,1.67,0.),(.075,1.96,1.47,.083),(.12,1.46,1.21,-.28),
              (.215,1.08,1.27,-.29),(.39,.88,1.12,-.39),(.64,.77,.98,-.35),
              (.81,.851,.92,-.27),(.94,1.32,1.19,-.16),(1.,1.42,1.26,.0)),
    "fibula": ((0,1.74,1.55,0.),(.17,1.12,1.04,.46),(.52,.73,1.12,.94),(.91,.98,1.17,.34),(1.,1.66,1.54,0.))
}


def long_bone(m,start,end,r,dye,kind,side=1.):
    p=V(start)
    d=V(end)-p
    axis=d.normalized()
    lat=V((-axis.y,axis.x,0.)).normalized()*side
    up=axis.cross(lat)
    n=8 if r>.014 else 6
    rings=[]
    for f,w,h,bow in PROFILES[kind]:
        centre=p+d*f+(lat*bow+up*(.44*sin(pi*f)))*r
        rings.append([tuple(centre+(w*lat*cos(t)+h*up*sin(t))*r*(1.+.074*cos(3*t+f))) for t in circle(n)])
    m.loft(rings,dye)
    if kind in ('femur','humerus'):
        knob(m,start,(r*1.56,r*1.38,r*1.49),dye)
        for s in SIDES:
            q=V(end)-d*.035+lat*(s*r*1.26)
            knob(m,q,(r*.98,r*1.39,r*1.22),dye)


def extremity(m,rng,dye,p,angle,side,foot):
    # Digits have separate metacarpals and phalanges. The thumb and hallux
    # start further back, with only two terminal bones.
    with turn(m,p,(rng.uniform(-.27,.12),side*rng.uniform(-.86,.5),angle),ground=-.006):
        if foot:
            knob(m,(0.,.011,-.003),(.038,.064,.031),dye)
            knob(m,(0.,-.042,.008),(.042,.042,.026),dye)
            for j in (-1,0,1):
                knob(m,(j*.018,-.077,.013),(.014,.027,.022),dye,6)
        for i in range(5):
            x=(i-2)*.0155*side
            knob(m,(x*.8,-.043 if foot else -.006,.006),
                 (.013,.025,.012) if foot else (.009,.013,.008),dye,5)
            start=V((x*.84,-.052 if foot else -.015,.008))
            width=.011 if foot else .0067
            length=.112 if foot else .073
            if i==0 and not foot:
                length*=.66
                x*=1.42
            a=.11*(i-2)+rng.uniform(-.07,.07)
            end=V((x*1.33,-length-(.038 if foot else .012),.007+.009*sin(i)))
            m.tube([start,start.lerp(end,.44)+V((0.,0.,.003)),end],
                   [width,width*.68,width*1.15],dye,5)
            bend=rng.uniform(-.721,.16)
            span=.058 if foot else (.064,.081,.091,.082,.066)[i]
            for f in ((.574,.42) if i==0 else (.47,.293,.22)):
                d=span*f
                start=end+V((0.,-.001,0.))
                end=start+V((side*d*sin(a),-d*cos(a)*cos(bend),d*sin(bend)))
                m.tube([start,start.lerp(end,.51),end],[width*.96,width*.71,width*.94],dye,5)
                bend-=rng.uniform(.034,.325)
                width*=.84


def limb(m,rng,dye,s,start,angle,turn_at_joint,leg,broken):
    # A stretched arm and a buckled knee leave very different silhouettes.
    # Set the joints down before joining them with rigid shafts.
    rise=rng.uniform(.039,.116) if leg else rng.uniform(.029,.056)
    if leg and abs(turn_at_joint)>1.12:
        rise+=.073
    length=.436 if leg else .309
    reach=max(.12 if leg else .027,length**2-(start[2]-rise)**2)**.5
    mid=V((start[0]+s*sin(angle)*reach,start[1]-cos(angle)*reach,rise))
    end_angle=angle+turn_at_joint
    reach=.399 if leg else .249
    end=V((mid.x+s*sin(end_angle)*reach,mid.y-cos(end_angle)*reach,.041 if leg else .025))
    long_bone(m,start,mid,.0179 if leg else .014,dye,'femur' if leg else 'humerus',s)
    if broken and rng.random()<.21:return
    # Flatten the paired lower bones onto the local surface.
    v=V((s*cos(end_angle),sin(end_angle),.041))
    long_bone(m,mid-.008*v,end-.009*v,.015 if leg else .011,dye,'tibia' if leg else 'ulna',s)
    long_bone(m,mid+v*.021,end+v*.016,.0078 if leg else .0095,dye,'fibula' if leg else 'radius',s)
    if leg and rng.random()>.36:
        knob(m,mid+V((.006*s,.0,.028)),(.021,.025,.013),dye)
    if broken and rng.random()<.65:return
    if rng.random()>.1:
        extremity(m,rng,dye,end,s*(end_angle+rng.uniform(-.32,1.23 if leg else .51)),s,leg)


def skeleton(m,rng,dye,roll,buckle,broken=False):
    # Pelvis, rib cage and limbs have independent fall angles. The vertebral
    # column leans into the hip as the chest rotates onto its side or front.
    roll_p=roll+rng.uniform(-.23,.24)
    with turn(m,(0.,0.,0.),(0.,roll_p,0.),ground=-.01) as (hips,p):
        pelvis(m,dye)
    with turn(m,(0.,.0,.0),(0.,roll,buckle),ground=-.009) as (shoulders,q):
        torso(m,rng,dye,broken)
    lower=p+hips @ V((0.,.036,.057))
    upper=q+shoulders @ V((0.,.086,.065))
    m.tube([lower,lower.lerp(upper,.52),upper],[.024,.019,.018],dye,7)
    for s in SIDES:
        if not (broken and s==1 and rng.random()<.31):
            scap=q+shoulders @ V((s*.169,.469,.088))
            mirrored=1 if cos(roll)>.0 else -1
            flex=rng.uniform(.053,1.96)
            if rng.random()<.3: flex+=1.09
            elbow=rng.uniform(-1.72,.74)
            limb(m,rng,dye,s*mirrored,scap,flex+buckle*s*mirrored,elbow,False,broken)
        if broken and s==-1 and rng.random()<.31:continue
        mirrored=1 if cos(roll_p)>.0 else -1
        start=p+hips @ V((s*.088,-.046,.087))
        hip=rng.uniform(-.17,.71)
        flex=rng.uniform(-.61,.57)
        if rng.random()<.34:
            hip+=.55
            flex-=1.04
        limb(m,rng,dye,s*mirrored,start,hip,flex,True,broken)
