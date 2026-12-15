"""Fittings for High Wynd. Origin at the front wall, +X into the lane."""
from math import sin, cos, pi, tau, sqrt
from random import Random

from Keep import Carving, circle
from InnGarden import billet
from ValeTrade import basket
from ValeHouses import BLACK, OAK, IRON, PATINA, WOOD

GILT = "25_199_148_72"
PEWTER = "25_147_108_58"
CORD = "36_129_106_77"


def crescent(m):
    """A framed moon on five split boards. The end of the arm keys into
    the projecting corner of the inn's oak bay, immediately above its apron."""
    x, h = 1.914, 3.36
    m.tablet(1.119, 0, 3.845, .199, .206, .696, IRON)
    m.tablet(1.734, 0, 4.223, 1.529, .067, .087, IRON, .008)
    # Two scrolls forged from the same bar, secured at the narrow return.
    for points in (
        [(1.153,3.923),(1.353,4.124),(1.551,4.21),(1.794,4.249),
         (2.063,4.289),(2.375,4.31),(2.526,4.336),(2.612,4.424),
         (2.603,4.534),(2.522,4.583),(2.441,4.547),(2.436,4.485),(2.486,4.479)],
        [(1.155,4.337),(1.266,4.563),(1.489,4.676),(1.683,4.644),
         (1.794,4.513),(1.841,4.38),(1.964,4.308),(2.126,4.34),
         (2.197,4.476),(2.135,4.565),(2.047,4.551),(2.039,4.491)]
    ):
        m.tube([(u,0,z) for u,z in points], [.038-.0018*i for i in range(len(points))],
               IRON, 8, axis=(0,1,0))
    for u in (1.344, 2.328, 2.454):
        m.tablet(u,0,4.194,.042,.091,.147,PATINA,.008)
    for s in (-1,1):
        u=x+.357*s
        for j in range(6):
            k=j%2
            m.tube([(u+k*.037*cos(a), (1-k)*.037*cos(a), 4.201-.089*j+.062*sin(a))
                    for a in circle(14)],.011,IRON,6,True,(1-k,k,0))
        m.turn(u,0,3.693,[(0,.034),(.064,.042),(.092,.023)],PATINA,9)
    for i in range(5):
        edge = [-.494+.198*i+.0485*j for j in range(5)]
        profile = [(x+t,h+s*sqrt(.51**2-t*t)) for s in (1,-1) for t in edge[::s]]
        m.loft([[(u,y,z) for u,z in profile] for y in (-.045,.045)],WOOD[(i+2)%4])
    # Ribbed binding wraps the end grain. Brass stars and a convex crescent
    # catch light independently on each street-facing side.
    m.loft([[(x+r*cos(a),d,h+r*sin(a)) for d,r in
             ((-.059,.475),(-.059,.509),(-.047,.527),(.047,.527),(.059,.509),(.059,.475))]
            for a in circle(60)],IRON,True)
    for s in (-1,1):
        for r in (.404,.479):
            m.tube([(x+r*cos(a),s*.052,h+r*sin(a)) for a in circle(56)],
                   .012,PEWTER,6,True,(0,1,0))
        for a in circle(18):
            u,z=x+.441*cos(a),h+.441*sin(a)
            m.tube([(u,s*.04,z),(u,s*.067,z),(u,s*.072,z)],
                   [.019,.018,.009],PEWTER,7,axis=(0,0,1))
        rings=[]
        for j in range(38):
            a=(j+.018)*pi/37.036
            b=sin(a)
            z=h+.329*cos(a)
            rings.append([(x+s*(.129+b*w),s*(.042+b*d),z) for w,d in
                          ((-.422,0),(-.407,.019),(-.337,.041),(-.223,.033),(-.184,.013),(-.18,0))])
        m.loft(rings,GILT)
        for u,v,r in ((.159,.088,.088),(.024,-.088,.052),(.216,-.139,.036)):
            star=[(x+s*(u+cos(a)*d),h+v+sin(a)*d*1.31) for i,a in enumerate(circle(8))
                  for d in (r if i%2==0 else r*.32,)]
            m.loft([[(xx,s*y,zz) for xx,zz in star] for y in (.036,.072)],GILT)


def canopy(m):
    """Oilskin over the cooper's bay. A waterlogged middle falls between
    two splayed braces. At the outer spar the cloth turns into a loose hem."""
    rng=Random(84091)
    for s in (-1,1):
        y=1.462*s
        m.tablet(.09,y,1.937,.171,.103,1.237,BLACK)
        m.tube([(.068,y,3.066),(1.761,y,2.615)],.057,OAK,8,axis=(0,1,0))
        m.tube([(.142,y,2.063),(1.292,y,2.723)],.052,BLACK,7,axis=(0,1,0))
        for z in (2.071,2.942):
            m.tube([(.113,y,z),(.198,y,z),(.213,y,z)],[.022,.027,.015],IRON,9,axis=(0,0,1))
        for j in range(6):
            m.tube([(1.743+.083*cos(a),y+.014*j*s,2.681+.081*sin(a))
                    for a in circle(16)],.009,CORD,5,True,(0,1,0))
        m.tube([(1.742,y,2.68),(1.714,y,2.548),(1.761,y,2.446),
                (1.753,y,2.357-.077*s)],.01,CORD,6,axis=(0,1,0))
    for x,z in ((.118,3.139),(1.747,2.678)):
        m.tube([(x,y,z) for y in (-1.756,1.747)],.059,OAK,10)
    # Construct a closed sheet, walking the same folds across panel seams.
    def cloth(i,j):
        y=1.648*j/42
        v=min(i,22)/22
        free=max(i-22,0)/11
        ripple=sin(16*y+.6*sin(5*y)+v*2.)+.51*sin(28*y-4*v)
        # Sag is strongest in the middle. Pin the cloth at both side
        # battens so a water-filled pocket never cuts through the wood.
        drop=max(0.,1.-(y/1.462)**2)
        field=(.056+.177*drop+.022*ripple)*sin(pi*v)
        z=3.244-.484*v-field
        edge=.252+.071*sin(y*5.7)+.039*sin(y*13)+.068*drop+.034*ripple
        z-=free*edge
        x=.075+1.68*v+.095*sin(min(1.,free*3.4)*1.57)+.062*ripple*free
        return x,y+.011*ripple*free,z
    # Each row has a fixed inward thickness along the fold normal.
    hems=[rng.random()*.029 for _ in range(85)]
    skin=[]
    for j in range(-42,43):
        top=[cloth(i,j) for i in range(34)]
        x,y,z=top[-1]
        top[-1]=(x,y,z-hems[j+42])
        inside=[(x-.016*min(1,max(0,(i-21)*.35)),y,z-.016*min(1,max(0,(25-i)*.34)))
                for i,(x,y,z) in enumerate(top)]
        skin.append(top+inside[::-1])
    m.loft(skin,"44_150_122_92")
    for j in (-40,-20,0,20,40):
        m.tube([(x+.009,y,z+.006) for x,y,z in skin[j+42][:34]],.009,CORD,5,axis=(0,1,0))
    for i in (29,31,32):
        m.tube([(row[i][0]+.01,row[i][1],row[i][2]) for row in skin],
               .012 if i==29 else .007,"36_91_45_36",5,axis=(0,0,1))
    for row in rng.sample(skin,21):
        x,y,z=row[33]
        m.tube([(x,y,z+.011),(x+.009,y-.009,z-.02),(x+.011,y-.021,z-rng.uniform(.04,.103))],
               [.006,.004,.002],CORD,4)


def flax(m):
    """A hank of flax and drying sheaves tied along an oak pole."""
    rng=Random(2634)
    m.tube([(.601,-1.356,.016),(.59,.07,-.022),(.616,1.336,0)],.034,OAK,10)
    for s in (-1,1):
        y=1.199*s
        m.tablet(.073,y,-.326,.18,.081,.435,IRON)
        m.tube([(.128,y,-.212),(.331,y,-.078),(.552,y,-.042),(.654,y,-.044),(.679,y,.038)],
               .026,IRON,8,axis=(0,1,0))
    for j,y in enumerate((-1.,-.743,-.315,-.064,.106,.708,.941)):
        x=.603
        h=-rng.uniform(.133,.294)
        skew=rng.uniform(-.087,.084)
        m.tube([(x+.041*cos(a),y,.052*sin(a)) for a in circle(14)],.01,CORD,5,True,(0,1,0))
        m.tube([(x,y,-.041),(x,y,h)],.009,CORD,5)
        size=rng.uniform(.274,.444)
        for a in circle(15):
            r=rng.uniform(.04,.114)
            length=rng.uniform(.69,1.23)*size
            d,e=cos(a),sin(a)
            crop=rng.choice(("36_135_103_61","36_164_137_89","36_104_85_47") if j%3
                            else ("36_77_84_53","36_69_71_43","36_86_93_52"))
            def blade(t,w):
                return x+d*w,y+e*w+skew*t,h-length*t
            m.tube([blade(t,w) for t,w in ((-.23,.032),(0,.023),(.41,r*.61),
                    (.71,r),(.88,r*1.13),(1,r*.91))],
                   [.006,.004,.013,.018,.014,.002],crop,5)
            # Thin curling blades escape from the heads of the sheaves.
            if rng.random()<.76:
                m.tube([blade(.34,.57*r),blade(.51,1.22*r),blade(.74,1.59*r),
                        blade(rng.uniform(.86,1.22),1.42*r)],[.003,.009,.005,.001],
                       rng.choice((crop,"36_179_152_102")),4)
        for t in (0.,.014,.024):
            m.turn(x,y,h+t,[(0,.036),(.009,.035)],CORD,9)


def billets(m):
    """Split rounds tied together on the sloping roof of the wood shelter."""
    rng=Random(2658)
    for i in range(7):
        a=i*pi/3
        r=.183 if i<6 else 0.
        t=rng.uniform(0.,tau)
        for j in range(3):
            arc=[]
            for k in range(7):
                angle=t+j*tau/3+.019+2.058*k/6
                d=rng.uniform(.086,.096)
                arc.append((d*cos(angle),d*sin(angle)))
            billet(m,rng,r*cos(a),r*sin(a),arc)
    m.p[:]=[(-y,1.42*(x-.458),z+.15*y) for x,y,z in m.p]
    for y in (-.159,.18):
        for offset in (-.013,0,.013):
            rim=[]
            for i in range(6):
                for k in range(6):
                    a=i*pi/3
                    t=a+pi*(k/15.-1/6)
                    x=.183*cos(a)+.095*cos(t)
                    rim.append((x,y+offset,.183*sin(a)+.095*sin(t)-x*.15))
            m.tube(rim,.008,CORD,6,True,(0,1,0))


def creel(m):
    """High-sided willow basket of flax offcuts beside the casks."""
    basket(m,3187)
    m.p[:]=[(x*1.27,y*1.27,z*1.81) for x,y,z in m.p]
    rng=Random(1098)
    for i in range(23):
        a=i*2.4
        r=rng.uniform(.027,.194)
        z=rng.uniform(.516,.809)
        m.tube([(cos(a)*r*t,sin(a)*r*t,h) for t,h in ((.82,.044),(1.41,.407),(1.54,z))],
               [.023,.032,.019],rng.choice(WOOD),6)


def build():
    out={}
    for tag,make in (("Canopy",canopy),("Crescent",crescent),("Flax",flax),
                     ("Billets",billets),("Creel",creel)):
        m=Carving()
        make(m)
        name="ValeFace"+tag
        out[name]=[m.finish(name)]
    return out
