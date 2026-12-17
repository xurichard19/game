"""Turnpike stairs in the two unused rear bays of the keep.

Origin at the foot of the newel. Both entries face -X. The elevation,
start angle and number of risers are shared with Turnpike.h.
"""
from math import sin, cos, tau, pi, exp
from random import Random
from Keep import Carving, circle, pointed
from ValeCathedral import place
from ValeGaol import BLOCK, BED, RIB, TRIM, BRASS, IRON, SCALE, OAK, arch, rushes
from ValeTurrets import walk
from ValeTurnpike import lantern

TREADS, TURN = 55, 30
RISE, ANGLE, START = 9/TREADS, tau/TURN, pi+pi/6
R = 2.56
STONE = ("55_125_120_115", "55_156_148_131", "55_145_140_127", "55_131_126_121")
BOSS = "59_205_159_72"


def radial(a, r, z):
    return (r*cos(a), r*sin(a), z)


def band(m, a, b, profile, mat, n=3):
    m.loft([[radial(a+(b-a)*i/n, r, z) for r,z in profile] for i in range(n+1)], mat)


def ashlar(m, rng, a, b, r, z, h, mat, newel=False):
    """Bed a curved block in the core. Turn the dressed face out on the newel."""
    side = -1 if newel else 1
    n = 8 if newel else 3
    ends = (rng.uniform(.006,.018), rng.uniform(.006,.018))
    chip = rng.randrange(n+1) if rng.random()<.39 else -1
    upper = rng.choice((False,True))
    rings = []
    for i in range(-1,n+2):
        j = min(n,max(0,i))
        # Hold the vertical joint back from the face, leaving the bed visible.
        t = a+(b-a)*j/n
        edge = i!=j
        if j in (0,n):
            t += (1 if j==0 else -1)*(.0035+(0 if edge else ends[j//n]))/r
        d = ends[j//n] if edge else rng.uniform(-.003,.003)
        lo,hi = rng.uniform(.003,.007), h-rng.uniform(.003,.007)
        foot,head = rng.uniform(.007,.019),rng.uniform(.007,.017)
        if j==chip:
            loss = rng.uniform(.021,.056)
            if upper: head += loss
            else: foot += loss
        profile = ((.092,lo),(.009+foot*.37+d,lo),(d,lo+foot),
                   (d,hi-head),(.008+head*.43+d,hi),(.092,hi))
        rings.append([radial(t,r+side*depth,z+height) for depth,height in profile])
    m.loft(rings,mat)


def flight(m, rng):
    # The trailing edge bears on the next stone. Each riser has its own
    # spalled arris, with the most wear on the walking line.
    wear_rng = Random(1563)
    for i in range(TREADS):
        a = START+i*ANGLE
        z = (i+.5)*RISE
        rings = []
        notch = rng.uniform(.85,2.28)
        line = 1.62+.13*sin(i*.32)
        depth = rng.uniform(.011,.024)
        # Keep the nose radius in metres; angular offsets make the outer end
        # of each step much rounder than the inner one. Localise the chip.
        cuts = [.484+j*.214 for j in range(11)]
        cuts = [r for r in cuts if abs(r-notch)>.1]+[notch-.079,notch,notch+.061]
        for r in sorted(cuts):
            wear = exp(-((r-line)/.426)**2)
            h = z-depth*wear+rng.uniform(-.002,.002)
            nick = rng.uniform(.014,.031) if r==notch else rng.uniform(.001,.005)
            lip = a+(nick-.006+.012*wear)/r
            profile = [(a+.034,z-.34), (lip,h-.075-nick), (lip+.003/r,h-.024-nick),
                       (lip+.014/r,h-.006-nick*.33), (lip+.029/r,h),
                       (a+ANGLE*.69,z-depth*wear*.39), (a+ANGLE-.007,z),
                       (a+ANGLE+.003,z-.018), (a+ANGLE+.025,z-.318)]
            rings.append([radial(t,r,q) for t,q in profile])
        m.loft(rings,rng.choice(STONE))
        # Helical stringer below the outer edge and a shadow joint at the wall.
        curb = z+rng.uniform(.132,.149)
        band(m,a+.001,a+ANGLE-.001,[(2.465,z+.028),(2.45,curb-.028),(2.463,curb-.008),
                          (2.49,curb),(2.596,curb),(2.596,z-.20),(2.473,z-.20)],rng.choice(BLOCK))
        if rng.random()<.32:
            for _ in range(rng.randrange(2,7)):
                x,y,_ = radial(a+rng.uniform(.044,.176),rng.uniform(2.29,2.44),0)
                d = rng.uniform(.008,.042)
                m.loft([[(x+k*d*cos(t), y+k*.81*d*sin(t), z+dz*d) for t in circle(5)]
                        for k,dz in ((1,-.17),(.81,.31),(.39,.59))],rng.choice(BLOCK))

    # Break bond on successive rings of the load-bearing newel.
    m.turn(0,0,-.25,[(0,.55),(13.29,.55)],BED,32)
    for j in range(38):
        z = -.25+j*.35
        start = j*pi/4+wear_rng.uniform(-.15,.15)
        for k in range(4):
            a = start+k*pi/2
            ashlar(m,wear_rng,a,a+pi/2,wear_rng.uniform(.584,.594),z,.35,rng.choice(BLOCK),True)
    for z in (0,9,12):
        m.turn(0,0,z,[(0,.648),(.05,.655),(.083,.635),(.124,.614),(.188,.603)],TRIM,32)
    handrail(m)


def handrail(m):
    def rail(i,r=.72):
        return radial(START+i*ANGLE,r,.98+i*RISE)

    # Each hooked iron has two peened pins and a flared seat under the oak.
    for i in range(1,TREADS,3):
        a = START+i*ANGLE
        with place(m,0,0,i*RISE,angle=a):
            m.tablet(.59,0,.684,.06,.111,.31,IRON,.016)
            m.tube([(.606,0,.787),(.657,0,.795),(.695,0,.818),(.719,0,.863),
                    (.72,0,.904),(.72,0,.927),(.72,0,.96)],
                   [.029,.024,.02,.017,.019,.034,.027],IRON,8,axis=(0,1,0))
            for z in (.727,.946):
                m.tube([(.612,0,z),(.626,0,z),(.636,0,z)],[.021,.021,.01],
                       BRASS,8,axis=(0,1,0))
        # A dished collar with a rubbed brass lip at each timber joint.
        m.tube([rail(i+u) for u in (-.137,-.104,.104,.137)],
               [.044,.049,.049,.044],IRON,12,axis=(0,0,1))
        for side in (-1,1):
            m.tube([rail(i+side*u) for u in (.072,.096,.119)],
                   [.049,.052,.047],BRASS,12,axis=(0,0,1))

    # Separate lengths allow the exported woodgrain to follow the bend.
    # Sink the two returns into stepped sockets instead of raw masonry.
    cuts = [0]+list(range(1,TREADS,3))+[TREADS]
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        path = [rail(k/4) for k in range(4*a,4*b+1)]
        if not a:
            path = [rail(-.36,.557),rail(-.36,.631),rail(-.24,.693)]+path
        if b==TREADS:
            path += [rail(b+.24,.693),rail(b+.36,.631),rail(b+.36,.557)]
        m.tube(path,.042,OAK[1 if j%5==2 else 3],12,axis=(0,0,1))
    for i in (-.36,TREADS+.36):
        with place(m,0,0,.98+i*RISE,START+i*ANGLE):
            m.tube([(x,0,0) for x in (.55,.601,.612,.619,.642)],
                   [.083,.083,.072,.057,.048],IRON,16,axis=(0,0,1))
            m.rosette(.612,0,0,.069,0,BRASS,.067,20)


def landings(m, rng):
    for z in (0,9):
        # Five radial flags on each landing. A short vaulted throat ties
        # the curved wall to the straight wall of the apartment passage.
        for j in range(5):
            a = pi-pi/6+j*ANGLE
            band(m,a+.001,a+ANGLE-.001,[(.51,z-.368),(.51,z-.012),(.538,z),
                 (2.61,z),(2.63,z-.029),(2.63,z-.368)],rng.choice(STONE))
        for j in range(3):
            m.tablet(-3.46+(j+.5)*.46,0,z-.205,.459,2.12,.199,rng.choice(STONE),.01)
        for s in (-1,1):
            for j in range(6):
                for k in range(2):
                    m.tablet(-3.215+.56*k,s*1.088,z+j*.32,.556,.324,.316,rng.choice(BLOCK),.016)
            m.turn(-3.39,s*.956,z,[(0,.145),(.188,.145),(.242,.107),(1.74,.108),
                   (1.82,.149),(1.905,.169)],TRIM,12)
            m.tablet(-3.379,s*1.006,z+1.851,.372,.316,.115,TRIM)
            # The inner order of the arch projects beyond the passage wall.
            # Carry it down to the landing on paired responds and imposts.
            m.turn(-2.362,s*1.047,z,[(0,.149),(.114,.149),(.152,.136),(.178,.142),
                   (.216,.11),(1.682,.109),(1.704,.125),(1.73,.114),
                   (1.814,.159),(1.86,.16)],RIB,14)
            m.tablet(-2.372,s*1.067,z+1.815,.373,.328,.107,TRIM,.015)
        with place(m,-2.872,0,z):
            arch(m,0,.918,1.028,1.89,.636,.191)
            arch(m,-.543,.876,.971,1.89,.196,.119)
            for s in (-1,1):
                for i in range(10):
                    rings=[]
                    for u in (i/10,(i+1)/10):
                        w,h=pointed(.925,1.06,u)
                        rings.append([(x,s*w,q) for x,q in ((-.568,1.91+h),(.507,1.91+h),
                                      (.507,3.5),(-.568,3.5))])
                    m.loft(rings,BED)
            # Taper the keys into the arch. Bed the bronze studs directly
            # into the two exposed faces, including the stair-side crown.
            for side,face in ((-1,-.744),(1,.661)):
                m.loft([[(face-side*d,y*k,3.06+(t-3.06)*k) for y,t in
                         ((-.101,2.914),(.101,2.914),(.143,3.205),(-.143,3.205))]
                        for d,k in ((.24,1.),(.018,1.),(0,.92))],TRIM)
                m.rosette(face,0,3.065,.109,7,BRASS,.13,28)
                m.tube([(face+side*d,0,3.065) for d in (-.008,.013,.032)],
                       [.042,.036,.011],BOSS,8,axis=(0,1,0))
        # A small framed screen seals the blind side under the first
        # flight. A parapet guards the well on the upper landing.
        with place(m,0,0,z,pi+(pi/6 if z else -pi/6)):
            # Stop the lower screen inside the soffit. A fourteenth course
            # would push its coping up through tread 25 on the next turn.
            rows = 4 if z else 13
            m.tablet(1.556,0,-.31,2.09,.125,rows*.292+.31,BED)
            for j in range(rows):
                joints = (.559,1.221,1.883,2.545) if j%2 else (.559,.89,1.552,2.214,2.545)
                for a,b in zip(joints,joints[1:]):
                    m.tablet((a+b)/2,0,.292*j,b-a-.006,.208,.29,rng.choice(BLOCK),.013)
            m.tablet(1.55,0,rows*.292,2.025,.291,.092,TRIM)
            if not z:
                with place(m,1.57,0,0,-pi/2):
                    m.tablet(.112,0,.58,.109,.92,1.591,OAK[1],.04)
                    m.bow(.173,0,1.674,.387,.429,.031,BRASS)
                    m.rosette(.174,0,1.482,.298,8,BRASS,.083,40)
                    for t in circle(8):
                        m.rosette(.168,.328*cos(t),1.482+.328*sin(t),.016,0,BOSS,.41,10)
        with place(m,0,0,z):
            rushes(m,-3.12,.682,.34,.18,15,rng)


def drum(m, rng):
    # Carry the bed joints around the full circumference except at the
    # two actual entries. Vary stone length and bond at each springer.
    wear_rng = Random(1563)
    for j in range(36):
        z = j*.36
        opening = j<9 or 25<=j<34
        lo,hi = (pi+.385,3*pi-.385) if opening else (j*.54,j*.54+tau)
        band(m,lo,hi,[(R+.044,z-.025),(R+.044,z+.37),(R+.265,z+.37),(R+.265,z-.025)],BED,42)
        count=rng.choice((16,17,18,19,20))
        cuts=[lo]+[lo+(hi-lo)*(k+rng.uniform(-.28,.28))/count for k in range(1,count)]+[hi]
        for a,b in zip(cuts,cuts[1:]):
            r=R+rng.uniform(-.021,.009)
            ashlar(m,wear_rng,a,b,r,z,.36,rng.choice(BLOCK))
    # Copper lanterns in the lee of each turn. The two rows of bosses and
    # the cords of the handrail can be followed in either direction.
    for i in (5,17,28,40,51):
        a=START+i*ANGLE
        with place(m,*radial(a,2.357,i*RISE+2.05),angle=a-pi/2,scale=.841):
            lantern(m)
            m.tablet(0,.192,-.763,.297,.143,1.47,SCALE,.045)
            for s in (-1,1):
                m.tablet(s*.141,.11,-.618,.037,.044,1.159,BRASS)
    # Low rib vault and a gilded central boss above the final turn.
    for j in range(12):
        a=j*tau/12
        def dome(t,d,h=0):
            return radial(t, .53+2.11*cos(d), 11.986+.948*sin(d)+h)
        for k in range(4):
            d0,d1=k*.375,(k+1)*.375
            m.loft([[dome(a+l*tau/48,d,h) for d,h in ((d0,0),(d1,0),(d1,.21),(d0,.21))]
                    for l in range(5)],rng.choice(BLOCK))
        m.tube([dome(a,k*.093,-.066) for k in range(17)],.099,TRIM,9,axis=(-sin(a),cos(a),0))
        # The rib over the doorway lands on the arch crown itself.
        if j!=6:
            m.turn(*radial(a,2.526,11.605),[(0,.071),(.151,.166),(.305,.196),(.351,.233)],RIB,12)
    m.turn(0,0,12.33,[(0,.586),(.081,.68),(.119,.66),(.296,.896),(.369,.908),(.563,.929)],TRIM,32,.029)
    for a in circle(16):
        m.turn(*radial(a,.739,12.492),[(0,.028),(.074,.069),(.162,.095)],BRASS,10)


def build():
    out={}
    for s,key in ((1,"ValeViseEast"),(-1,"ValeViseWest")):
        m=Carving()
        walk(m,s)
        out[key]=[m.finish(key)]
    rng=Random(1563)
    m=Carving()
    drum(m,rng)
    landings(m,rng)
    flight(m,rng)
    out["ValeTurnpike"]=[m.finish("ValeTurnpike")]
    return out
