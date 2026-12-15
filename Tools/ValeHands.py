"""ValeKnight's plate for the first-person camera, in Workshop's BTK3 format.

Hand poses share ValeSidearm's pivot and axes (+Y forward, +X to the player's
left). The vambraces pivot at the wrist and run along -Y to the elbow at
285 mm. All design dimensions here are millimetres, converted once in build().
"""
from math import cos, sin, exp, pi, tau
from mathutils import Vector as V

from Keep import Carving, circle


# Atelier.py's colours in sRGB. Use the same shader family for the blued lame.
PLATE = "87_156_162_164"
IRON = "87_84_92_101"
LATTEN = "88_193_147_82"
LEATHER = "89_84_53_33"
CORD = "89_48_30_20"
MAIL = "90_108_111_113"
EDGE = "91_197_200_201"
MADDER = "92_114_27_24"
BRASS = "83_124_113_85"
BLACK = "82_39_42_42"
STEEL = "82_76_79_78"

RIGHT = (-32,-239,-53)
LEFT = (83,-221,-78)
CHANGE = (72,-241,-166)


def soft(q, p=.8):
    return (-1 if q<0 else 1)*abs(q)**p


def section(path,t):
    """Cubic through measured stations, with one-sided slopes at the ends."""
    i=min(len(path)-2,max(0,int(t)))
    u=t-i
    a,b,c,d=[path[min(len(path)-1,max(0,k))] for k in range(i-1,i+3)]
    ma=1 if i==0 else .5
    mb=1 if i==len(path)-2 else .5
    return tuple((1-u)**2*((1+2*u)*y+u*ma*(z-x))+
                 u*u*((3-2*u)*z+(u-1)*mb*(w-y)) for x,y,z,w in zip(a,b,c,d))


def shield(m,surface,back,material):
    """Close a double-walled, curved plate with explicit edges at the rims."""
    first=len(m.p)
    n,h=len(surface[0]),len(surface)
    stride=n*h
    for rows in (surface,back):
        for row in rows: m.p.extend(row)
    for i in range(h-1):
        for j in range(n-1):
            k=first+i*n+j
            m.face([k,k+1,k+n+1,k+n],material)
            k+=stride
            m.face([k,k+n,k+n+1,k+1],material)
    for start,step,count in ((first,1,n),(first+n-1,n,h),(first+stride-1,-1,n),
                             (first+stride-n,-n,h)):
        for j in range(count-1):
            k=start+j*step
            m.face([k,k+stride,k+stride+step,k+step],material)


def stud(m,p,n,r,guide=(0,1,0)):
    """Latten dome over the dark shoulder of the hole."""
    n=V(n).normalized()
    a=n.cross(V(guide)).normalized()
    b=n.cross(a)
    def rings(shape,material):
        m.loft([[V(p)+r*(z*n+u*(cos(t)*a+sin(t)*b)) for t in circle(12)]
                for z,u in shape],material)
    rings([(-.32,1.21),(.04,1.24),(.18,1.1)],IRON)
    rings([(-.25,.87),(.23,1),(.56,.85),(.76,.58),(.82,.22)],LATTEN)


def finger(m,path,side=1,thumb=False):
    """Four overlapping lames over the cordovan liner (Sollerets._finger)."""
    def form(i):
        x,y,z,r=section(path,i)
        a=V(section(path,i+.015)[:3])-V(section(path,i-.015)[:3])
        tangent=a.normalized()
        axis=tangent.cross(V((0,0,1))).normalized()
        return V((x,y,z)),r,tangent,side*axis,axis.cross(tangent)
    def pin(i,t,h=0):
        centre,r,_,u,v=form(i)
        return centre+(r+h)*(soft(cos(t),.89)*u+.94*soft(sin(t),.89)*v)
    m.loft([[pin(i/3,t) for t in circle(14)] for i in range(22)],LEATHER)
    for j,(start,end) in enumerate(((0,1.75),(1.45,3.25),(2.97,4.63),(4.32,6.21))):
        # The compensated side roll keeps the thumb plate centred over its
        # nail while the hand uncurls. Do not mirror individual poses.
        roll=1.05 if thumb and side==1 else 0.
        def at(i,a,z=0):
            u=i/5
            k=start+(end-start)*u
            arc=(1.59 if thumb else 1.49)-.1*cos(tau*u)
            h=1.42+1.05*sin(pi*u)+.86*u+.44*exp(-abs(a)*7)
            return pin(k,roll+a*arc,h+z)
        def sheet(h):
            return [[at(i,j/6,h) for j in range(-6,7)] for i in range(6)]
        shield(m,sheet(0),sheet(-1.3),IRON if j==1 else PLATE)
        m.tube([at(5,t/6) for t in range(-6,7)],.68,EDGE,6,axis=form(end)[2])
        if j==0 or (thumb and j==2):
            centre=at(3,0)
            stud(m,centre,centre-at(3,0,-1),1.79 if thumb else 1.57,(0,0,1))


def palm(m,path,side):
    """Retain the four moving plates of the field gauntlet over a bent hand."""
    def p(u,a,h=0):
        x,y,z,r,d=section(path,u)
        return V((x+side*(r+h)*soft(cos(a),.87),y,z+(d+h)*soft(sin(a),.86)))
    m.loft([[p(i/3,t,.62*sin(9*t+.77*i)) for t in circle(28)] for i in range(25)],LEATHER)
    for a in (-1.76,1.8):
        m.tube([p(i/3,a,.35) for i in range(24)],.82,CORD,6,axis=(0,0,1))
    for j in range(4):
        def at(u,a,d=0):
            sweep=(.12+.19*u)*cos(a)**4+.038*cos(a*7)*u
            k=.62+j*1.49+u*1.77+sweep
            crest=1.94*exp(-abs(a)*6)
            flute=(.5+.5*cos((12-j*.58)*a))**2.75
            h=3.5+2.94*u+crest+1.7*flute*sin(pi*u)+d
            return p(k,a,h)
        angles=[2.03*i/19 for i in range(-19,20)]
        def sheet(depth):
            return [[at(i/7,a,depth) for a in angles] for i in range(8)]
        shield(m,sheet(0),sheet(-1.84),PLATE)
        if j==0:
            m.tube([at(0,a) for a in angles],1.1,EDGE,7,axis=(0,1,0))
        m.tube([at(1,a) for a in angles],1.19,EDGE,8,axis=(0,1,0))
        m.tube([at(.83,a,.02) for a in angles],.43,IRON,5,axis=(0,1,0))
        for a in (-1.38,1.38):
            c=at(.62,a)
            stud(m,c,c-at(.62,a,-1),2.12)


def wrist(m,origin,side):
    """Short padded gousset turns inside the mouth of the separate cuff."""
    c=V(origin)
    axis=V((side*.46,-.71,-.53)).normalized()
    x=V((0,0,1)).cross(axis).normalized()
    z=axis.cross(x)
    def pt(s,t,r):
        return c+s*axis+(cos(t)*x+sin(t)*z)*r
    def band(points,material):
        m.loft([[pt(s,t,r+.42*cos(8*t+s*.09)) for t in circle(40)]
                for s,r in points],material)
    band([(-33,18),(-24,27),(-13,32),(-3,33),(9,34),(22,31),(35,24)],CORD)
    band([(-14,29),(-11,34),(-9,35),(-5,35),(-3,34)],MADDER)
    band([(-8,32),(-6,35),(1,36),(9,36),(18,34),(23,29)],MAIL)
    # Staggered rows of alternating, canted links stand proud of the mail.
    for i in range(3):
        for j in range(27):
            t=(j+.5*i)*tau/27
            loop=[pt(-2+5.33*i+3.7*sin(a),t+.116*cos(a),37.35+(-1)**i*1.36*sin(a))
                  for a in circle(10)]
            m.tube(loop,.85,MAIL,5,True,axis=x*cos(t)+z*sin(t))


def vambrace(m,side):
    """Field-plate sleeve, reoriented onto the wrist-to-elbow axis.

    Station heights, radii, ridge, sweep, stud and chasing patterns follow
    Figures/Sollerets.py _Limbs._arm and _hand. Replace their hanging X/Y
    centreline with the player's moving forearm. The 94 mm flared bell travels
    with the sleeve to leave the hand free to turn at the mouth of the cuff.
    """
    def band(stations,material=PLATE,flutes=0,ridge=0,trim=0,sweep=0,
             studs=False,chasing=False,n=72):
        count=(len(stations)-1)*5
        def at(i,a,depth=0):
            z,w,d=section(stations,i/5)
            t=i/count
            front=max(0,cos(a))
            ribs=(.5+.5*cos(a*(18-3.8*t)))**2.75
            fan=(1-exp(-75*a*a))*exp(-abs(a)**3)
            relief=flutes*(ribs-.25)*fan*sin(pi*t)**.7+ridge*exp(-10*abs(a))
            offset=sweep*(front**4-.08)*(.72+.28*cos(tau*t))
            # Small dents run continuously through the rolled edges and trim.
            dent=exp(-((a-.72*side-.28*sin(z*.035))/.24)**2-((z-957)/15)**2)
            depth+=relief-1.55*dent+.14*sin(a*9+z*.065)+.09*cos(z*.15+a*7)
            return V((side*(w+depth)*sin(a),897-z-offset,(d+depth)*cos(a)))
        angles=[a-pi for a in circle(n)]
        def row(i,depth=0):
            return [at(i,a,depth) for a in angles]
        # The flared bell needs a real wall and open ends when seen from above.
        rings=[row(i) for i in range(count+1)]
        rings.extend(row(i,-2.1) for i in range(count,-1,-1 if chasing else -2))
        m.loft(rings,material,True)
        if trim:
            for i in (0,count):
                m.tube(row(i),trim,EDGE,7,True,axis=(0,1,0))
        if chasing:
            m.tube(row(count-2,.42),.91,IRON,6,True,axis=(0,1,0))
            m.tube(row(count-1,.37),.65,LATTEN,6,True,axis=(0,1,0))
        if studs:
            for i in (count//4,3*count//4):
                for a in (-.96,.96):
                    p=at(i,a)
                    stud(m,p,p-at(i,a,-1),3.15)

    # Gousset hides the elbow and wrist openings even at very acute bends.
    m.loft([[(w*cos(t),-s,(w+1)*sin(t)) for t in circle(44)]
            for s,w in [(-21,20),(-12,29),(1,33),(23,35),(58,33),
                        (93,34),(166,46),(197,50),(221,53),(246,55),
                        (294,70),(318,60),(335,55)]],MAIL)
    band([(962,36,36),(1016,47,52),(1087,59,61),(1134,62,60),(1159,60,61)],
         flutes=4.2,ridge=3.5,trim=1.62,studs=True,sweep=13,n=92)
    band([(903,44,50),(931,43,47),(973,52,56),(997,65,65)],
         flutes=4,ridge=3,trim=2.2,sweep=8,studs=True,chasing=True,n=96)
    for centre in (1138,1218):
        band([(centre-20,69,81),(centre+10,70,79),(centre+24,68,76)],
             IRON,trim=1.4,sweep=5,n=52)
    band([(1136,74,87),(1162,80,89),(1180,80,91),(1202,78,88),(1219,74,85)],
         ridge=1.2,trim=1.66,sweep=3,studs=True,n=60)
    # Dished fan at the outer face of the couter (_Limbs._wing).
    def fan(t,a,h=0):
        r=58*t*(.96+.16*cos(2*a)+.045*cos(6*a))
        u,v=r*cos(a),r*sin(a)
        bulge=22*(1-t**1.6)+2.5*sin(pi*t)*cos(8*a)
        return V((side*(73+bulge-14*abs(cos(a))*t-6*t*t+h),-283-1.16*v,.84*u+.55*v))
    m.loft([[fan(i/10,a) for a in circle(48)] for i in range(1,11)]+
           [[fan(i/10,a,-2) for a in circle(48)] for i in range(10,0,-1)],PLATE)
    for t,r,paint in ((1,1.8,EDGE),(.86,.82,IRON)):
        m.tube([fan(t,a) for a in circle(48)],r,paint,6,True,axis=(1,0,0))
    stud(m,(95*side,-283,0),(side,0,0),5.6)


def right(m):
    wrist(m,RIGHT,-1)
    palm(m,[(-32,-255,-54,21,22),(-31,-238,-45,28,31),(-25,-218,-29,31,37),
            (-23,-203,-26,31,39),(-30,-183,-25,24,42),(-35,-162,-25,18,42),
            (-34,-146,-25,16,40),(-33,-137,-25,11,35),(-32,-133,-25,6,28)],-1)
    finger(m,[(-21,-217,-19,20),(-4,-210,-6,18),(11,-198,5,16),(23,-183,11,14),
              (26,-161,13,13),(27,-143,14,12),(26,-135,15,8),(25,-132,15,2)],1,True)
    finger(m,[(-34,-160,5,13),(-36,-145,6,12),(-33,-122,9,11),(-28,-108,10,10),
              (-21,-98,10,10),(-12,-95,10,9),(-5,-96,10,7),(-2,-97,10,2)],-1)
    for z,r,y,x1,x2 in [(-14,11.9,-107,26,-36),(-35.5,11.2,-111,25,-36),
                         (-55.5,10.2,-118,21,-33)]:
        finger(m,[(x2,-161,z,r*1.09),(x2,-138,z+1,r),(x2+9,y-9,z+2,r*1.05),
                  (-14,y,z+1,r*.95),(6,y-1,z,r),(x1-5,y-8,z-1,r*.9),
                  (x1,y-19,z-2,r*.72),(x1,y-23,z-2,r*.21)],-1)


def left(m,release=False):
    wrist(m,LEFT,1)
    palm(m,[(83,-232,-79,20,23),(79,-219,-65,26,29),(63,-199,-51,26,34),
            (52,-176,-43,23,39),(47,-154,-41,20,41),(45,-134,-41,18,41),
            (44,-118,-42,16,38),(42,-109,-44,12,34),(40,-106,-46,7,26)],1)
    if release:
        # Slightly fan the little finger out and retain some flex at the
        # distal knuckles. Keep plate and rivet order identical in all poses.
        finger(m,[(58,-182,-25,19),(48,-167,-7,16),(35,-157,5,14),(19,-145,14,13),
                  (9,-132,22,12),(1,-121,25,11),(-4,-115,25,8),(-5,-112,25,2)],1,True)
        for z,r,y,d,x in [(-14,12,-51,7,44),(-36,11.4,-45,1,45),
                          (-57,10.8,-49,-4,44),(-76,9.7,-63,-8,39)]:
            finger(m,[(x,-137,z-2,r*1.08),(x-1,-119,z,r),(x-5,-100,z+.4*d,r*1.05),
                      (x-12,y-27,z+.7*d,r*.98),(x-24,y-14,z+d,r),
                      (x-39,y-5,z+d,r*.91),(x-49,y-1,z+d,r*.74),(x-54,y,z+d,r*.19)],1)
        return
    finger(m,[(58,-182,-25,19),(50,-163,-9,16),(45,-145,3,14),(39,-125,10,13),
              (32,-106,13,12),(29,-88,14,11),(27,-80,15,8),(26,-77,15,2)],1,True)
    for z,r,y,tip,x2 in [(-14,12,-84,-29,44),(-36,11.4,-88,-27,45),
                          (-57,10.8,-93,-24,44),(-76,9.7,-108,-17,39)]:
        finger(m,[(x2,-137,z-2,r*1.08),(x2-2,-120,z,r),(x2-9,y-10,z+2,r*1.05),
                  (19,y-2,z+2,r*.98),(2,y,z,r),(tip+8,y-3,z-2,r*.91),
                  (tip+2,y-11,z-3,r*.74),(tip,y-16,z-3,r*.19)],1)


def insert(m):
    # Abstract game token with a contrasting band around the foot.
    m.tablet(0,-170,-173,27,39,106,BLACK,2.3)
    m.tablet(0,-170,-174,31,43,8,STEEL,1.6)
    m.tablet(0,-170,-168,29,41,1.5,BRASS,.44)
    for side in (-1,1):
        m.tablet(side*13.35,-170,-161,1.2,24,87,STEEL,.4)
        for k in range(3):
            m.tablet(side*13.9,-176+k*6,-158,1.2,2.3,80,BLACK,.4)


def change(m):
    wrist(m,CHANGE,1)
    palm(m,[(72,-253,-166,20,21),(65,-237,-160,24,27),(46,-218,-155,24,32),
            (36,-200,-149,22,36),(32,-178,-150,19,41),(31,-160,-149,17,40),
            (29,-148,-149,16,37),(28,-141,-149,11,33),(26,-138,-149,6,25)],1)
    finger(m,[(45,-215,-138,18),(28,-211,-133,16),(9,-207,-125,14),(-6,-203,-121,13),
              (-18,-197,-119,12),(-23,-187,-118,11),(-23,-179,-118,8),(-23,-176,-118,2)],1,True)
    for z,r,y,tip in [(-119,11,-136,-26),(-139,10.9,-137,-26),
                      (-159,10.5,-138,-24),(-178,9.6,-143,-19)]:
        finger(m,[(32,-167,z-2,r*1.09),(30,-153,z,r),(22,y-4,z+2,r*1.07),
                  (6,y,z+1,r*.98),(-11,y-2,z+1,r),(tip+4,y-12,z,r*.9),
                  (tip,y-23,z-1,r*.74),(tip,y-27,z-1,r*.23)],1)


def build():
    objects={}
    poses=(("ValeHandRight",right),("ValeHandLeft",left),
           ("ValeHandOpen",lambda m:left(m,True)),("ValeHandChange",change),
           ("ValeHandInsert",insert),("ValeVambraceLeft",lambda m:vambrace(m,1)),
           ("ValeVambraceRight",lambda m:vambrace(m,-1)))
    for name,sculpt in poses:
        m=Carving()
        sculpt(m)
        m.p[:]=[(x*.001,y*.001,z*.001) for x,y,z in m.p]
        if name=="ValeHandLeft":
            basis=(m.faces,m.paint,m.materials)
        if name in ("ValeHandOpen","ValeHandChange"):
            # Vertex indices are the morph correspondence in BTK3. Keep the
            # same diagonal through each quad across the three poses as well.
            assert (m.faces,m.paint,m.materials)==basis
            template=objects["ValeHandLeft"][0]
            obj=template.copy()
            obj.data=template.data.copy()
            obj.name=obj.data.name=name
            assert len(m.p)==len(obj.data.vertices)
            for v,p in zip(obj.data.vertices,m.p):
                v.co=p
            obj.data.update()
            template.users_collection[0].objects.link(obj)
        else:
            obj=m.finish(name)
        objects[name]=[obj]
    return objects
