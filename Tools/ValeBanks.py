"""Loose wrack, rushes and water-worn shingle. Aligned with the bank tangent."""
from math import cos, sin, tau
from random import Random

from mathutils import Vector as V
from Keep import Carving, circle


def drift(m):
    rng=Random(752)
    def bough(points,n=10):
        # The same flutes follow the wood around each bend. Ragged breaks expose
        # the lighter heartwood, with narrow torn fibres on the root end.
        if n>6:
            bends=[points[0]]
            for i,current in enumerate(points[1:-1],1):
                for neighbour in (points[i-1],points[i+1]):
                    bends.append(tuple(.752*a+.248*b for a,b in zip(current,neighbour)))
            points=bends+[points[-1]]
        axis=[V(p[:3]) for p in points]
        rings=[]
        shape=[rng.uniform(.86,1.13) for j in range(n)]
        grain=[rng.choice(("33_75_62_49","33_70_58_45","33_65_54_42",
                          "33_84_72_59","33_83_69_56")) for j in range(n)]
        u=V((0,0,1))
        for i,p in enumerate(axis):
            t=(axis[min(i+1,len(axis)-1)]-axis[max(0,i-1)]).normalized()
            v=t.cross(u).normalized()
            u=v.cross(t)
            ring=[]
            for j,a in enumerate(circle(n)):
                r=points[i][3]*shape[j]*rng.uniform(.937,1.06)
                w=a+.066*i
                tear=rng.uniform(-.37,.42)*r if i in (0,len(axis)-1) else 0.
                ring.append(tuple(p+r*(cos(w)*u+sin(w)*v)+t*tear))
            rings.append(ring)
        first=len(m.paint)
        m.loft(rings,"33_124_99_74")
        for i in range(first,len(m.paint)-2):
            tone=grain[(i-first)%n]
            if tone not in m.materials:
                m.materials.append(tone)
            m.paint[i]=m.materials.index(tone)
    bough([(-.06,-1.284,.132,.139),(-.05,-1.1,.112,.131),(.037,-.813,.085,.105),
           (.048,-.604,.082,.127),(.013,-.365,.065,.106),(-.072,-.217,.076,.09),
           (-.132,.065,.106,.077),(-.077,.251,.134,.086),(.031,.521,.094,.058),
           (.099,.725,.059,.048),(.117,.98,.047,.036),(.071,1.249,.054,.024),
           (.077,1.455,.118,.011)],19)
    bough([(.032,-.659,.09,.08),(.187,-.519,.134,.056),(.302,-.296,.183,.05),
           (.345,-.108,.137,.04),(.466,.037,.064,.026),(.554,.32,.004,.012)])
    bough([(.266,-.362,.168,.036),(.391,-.258,.263,.023),(.559,-.178,.3,.011)],8)
    bough([(-.085,.211,.13,.066),(-.187,.39,.177,.049),(-.34,.614,.141,.032),
           (-.478,.793,.093,.022),(-.515,.907,.029,.011)])
    bough([(-.344,.611,.127,.026),(-.356,.751,.21,.017),(-.419,.991,.236,.009)],7)
    bough([(-.067,-.241,.092,.053),(-.108,-.102,.272,.04),(-.137,-.138,.412,.022)])
    bough([(.095,.867,.061,.033),(.194,.961,.115,.022),(.391,1.038,.135,.01)],7)
    for a in circle(7):
        x,z=cos(a),sin(a)
        bough([(-.061+.099*x,-1.219,.133+.103*z,.034),
               (-.052+.144*x,-1.311,.133+.131*z,.022),
               (-.06+.173*x,rng.uniform(-1.46,-1.363),.133+.154*z,.006)],6)


def rush(m):
    rng=Random(8145)
    straw=("30_95_100_48","30_89_91_51","30_69_77_46","30_79_85_51",
           "30_116_103_65","30_103_103_60","30_124_106_70")
    for i in range(53):
        a=i*2.39996
        x,y=cos(a),sin(a)
        d=rng.uniform(.026,.162)
        span=rng.uniform(.084,.291-d*.46)
        h=rng.uniform(.487,.777)-d*1.7
        bow=rng.uniform(.003,.219)
        twist=rng.uniform(-1.29,1.29)
        width=rng.uniform(.005,.012)
        rows=[]
        for t,k in ((-.25,.82),(0,1.),(.28,1.),(.51,.86),(.69,.73),(.834,.51),
                    (.933,.32),(1.,.064)):
            s=max(t,0.)
            r=d+span*s*(.24+.76*s)
            u,v=cos(a+twist*t),sin(a+twist*t)
            z=-.14 if t<0 else t*h-bow*t**4
            rows.append([(x*r+.033*s*s+width*k*(u*b-v*w), y*r+width*k*(v*b+u*w),z)
                         for w,b in ((-1.,0.),(0.,.38),(1.,0.))])
        m.loft(rows,rng.choice(straw))
    for j in range(5):
        a=j*2.376
        x,y=cos(a),sin(a)
        h=rng.uniform(.562,.785)
        def stem(t):
            d=.066+.039*t+.046*t*t
            return (x*d+.047*t**2,y*d,h*t)
        m.tube([stem(t) for t in (-.14/h,.34,.69,1.)],[.005,.004,.0035,.002],straw[2],5)
        m.tube([stem(t) for t in (.79,.82,.868,.927,.988,1.003)],
               [.005,.011,.013,.011,.008,.003],"30_108_80_53",7)
        for i in range(7):
            p=V(stem(.799+i*.021))
            m.tube([p,p+V((.023*cos(3*i),.024*sin(3*i),.035))],[.005,.001],
                   "30_136_109_73",4)


def gravel(m):
    rng=Random(29174)
    # Stagger the washed gravel in a thinning lens, with smaller chips filling
    # the gaps between flattened stones. Irregular profiles keep a worn edge.
    centres=[]
    for i in range(247):
        a=rng.random()*tau
        r=rng.random()**.56
        x,y=r*.651*cos(a),r*.951*sin(a)
        size=rng.uniform(.022,.089)*(1.-.49*r)
        if any((x-u)**2+(y-v)**2<(.852*(size+d))**2 for u,v,d in centres):
            continue
        centres.append((x,y,size))
        if len(centres)>91:
            break
        n=9 if size>.048 else 6
        angle=rng.uniform(0.,tau)
        u,v=cos(angle),sin(angle)
        shape=[rng.uniform(.79,1.13) for _ in range(n)]
        squash=rng.uniform(.58,.981)
        height=rng.uniform(.46,.806)
        profile=[(-.65,.583),(.168,1.),(.874,.671)]
        if n==9:
            profile=[(-.59,.731),(.093,1.),(.692,.93),(.946,.67),(1.,.323)]
        rings=[]
        for h,radius in profile:
            ring=[]
            for j,t in enumerate(circle(n)):
                q=size*radius*shape[j]
                s=q*cos(t)
                b=q*sin(t)*squash
                ring.append((x+u*s-v*b,y+v*s+u*b,
                             size*height*(h+rng.uniform(-.065,.063))+.073*b))
            rings.append(ring)
        m.loft(rings,rng.choice(("43_96_100_99","43_75_76_77","43_117_109_101",
                                 "43_68_74_79","43_104_96_88","43_133_126_116")))


def build():
    out={}
    for label,make in (("ValeDrift",drift),("ValeRush",rush),("ValeGravel",gravel)):
        m=Carving()
        make(m)
        out[label]=[m.finish(label)]
    return out
