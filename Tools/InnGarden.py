"""Covered firewood and a used kindling pail beside the steps."""
from math import ceil, cos, pi, sin, tau
from random import Random
from Keep import circle

BOARDS = ("33_86_68_47", "33_109_86_61", "33_98_77_57", "33_118_92_63")
BARK = ("33_54_44_37", "33_64_53_44", "33_76_62_46")
CUT = ("33_141_103_67", "33_167_125_83", "33_150_119_81", "33_133_98_69")
IRON = "34_79_75_68"


def billet(m,rng,y,z,arc):
    # Each billet retains one strip of bark. The cut crosses the grain at a
    # slight angle, and each end sits proud of its neighbours by a different amount.
    end=rng.uniform(.655,.754)
    skew=rng.uniform(-.17,.17)
    def point(d,u,v):
        return (d+skew*v,y+u,z+v)
    wood,bark=rng.choice(CUT),rng.choice(BARK)
    start=len(m.p)
    for d,r in ((rng.uniform(.193,.268),.95),(.449,1.),(end-.007,1.),(end,.948)):
        m.p.append(point(d,0,0))
        for a,b in arc:
            u=r*rng.uniform(.98,1.02)
            m.p.append(point(d,u*a,u*b))
    n=1+len(arc)
    m.face(reversed(range(start,start+n)),bark)
    for k in range(3):
        for i in range(n):
            if k==2 and i in (0,n-1): continue
            a=start+k*n+i
            b=start+k*n+(i+1)%n
            m.face((a,b,b+n,a+n),wood if i in (0,n-1) else bark)
    # Thin, irregular annual rings on the exposed heartwood. Build directly
    # into the end cap to prevent flicker on distant meshes.
    base=start+3*n
    rows=[]
    for r in (.24,.27,.49,.514,.687,.714,.918):
        row=len(m.p)
        for u,v in arc:
            m.p.append(point(end,r*u,r*v))
        for i in range(n-2):
            if not rows:
                m.face((base,row+i,row+i+1),wood)
            else:
                mat="33_108_78_53" if len(rows)%2 else wood
                last=rows[-1]
                m.face((last+i,row+i,row+i+1,last+i+1),mat)
        rows.append(row)
    last=rows[-1]
    for i in range(n-2):
        m.face((last+i,base+1+i,base+2+i,last+i+1),bark)
    # Close both chamfers using those same ring vertices.
    for side in (0,n-2):
        edge=[base]+[row+side for row in rows]+[base+1+side]
        tip=base-n+side+1
        m.face((base-n,base,tip),wood)
        for a,b in zip(edge,edge[1:]):
            m.face((tip,a,b),wood)


def stack(m,rng):
    # Pack the split sections against a sampled height profile. Only the
    # finished static mesh goes to the game.
    step=.004
    bed=[.047]*119
    for _ in range(56):
        best=None
        radius=rng.uniform(.069,.106)
        sweep=rng.uniform(1.04,2.03)
        for _ in range(22):
            angle=rng.uniform(0.,tau)
            arc=[(r*cos(t),r*sin(t)) for t,r in
                 ((angle+sweep*i/7,radius*rng.uniform(.92,1.06)) for i in range(8))]
            outline=[(0.,0.)]+arc+[(0.,0.)]
            mid=rng.uniform(-min(a for a,b in outline),.472-max(a for a,b in outline))
            low,high={},{}
            for (a,b),(c,d) in zip(outline,outline[1:]):
                for i in range(ceil((mid+min(a,c))/step),ceil((mid+max(a,c))/step)):
                    v=b+(d-b)*(step*i-mid-a)/(c-a)
                    low[i]=min(low.get(i,v),v)
                    high[i]=max(high.get(i,v),v)
            h=max(bed[i]-v for i,v in low.items())-.001
            cost=h+max(high.values())
            if best is None or cost<best[0]:
                best=cost,mid,h,high,arc
        cost,y,z,top,arc=best
        if cost>.459: continue
        billet(m,rng,3.9+y,z,arc)
        for i,v in top.items():
            bed[i]=z+v


def shelter(m,rng):
    # The bed rests on two sleepers. Four stakes hold the split ends in place.
    for x in (.307,.614):
        m.tablet(x,4.136,0,.082,.545,.049,BOARDS[0],.005)
        for y in (3.88,4.392):
            m.tablet(x,y,.038,.052,.041,.435,BOARDS[2],.005)
        m.tablet(x,4.136,.464,.065,.561,.042+(.614-x)*.115,BOARDS[1],.004)
    stack(m,rng)
    # Rough, close-set boards shed water away from the wall.
    for i in range(5):
        start=len(m.p)
        y=3.908+.114*i
        x=rng.uniform(.756,.814)
        m.tablet((x+.182)*.5,y,.503,x-.182,.113,.026,rng.choice(BOARDS),.004)
        for peg in (.307,.614):
            m.turn(peg,y+rng.uniform(-.019,.019),.526,[(0,.007),(.005,.006)],IRON,7)
        for k in range(start,len(m.p)):
            u,v,h=m.p[k]
            m.p[k]=(u,v,h+(.614-u)*.115+.036*(v-y))


def pail(m,rng):
    x,y=.911,4.457
    def stave(t,h,d=0):
        r=.108+.126*h+d
        return x+r*cos(t),y+r*sin(t),h
    m.turn(x,y,.009,[(0,.102),(.012,.104)],BOARDS[0],18)
    for a in circle(16):
        b=a+tau/16
        height=rng.uniform(.229,.24)
        rim=[(a+.005,-.015),(a+.005,-.003),(a+.024,0),((a+b)*.5,.001),
             (b-.024,0),(b-.005,-.003),(b-.005,-.015)]
        m.loft([[stave(t,h,d) for t,d in rim] for h in (.001,.024,height-.004,height)],
               rng.choice(BOARDS))
    for h in (.034,.194):
        m.loft([[stave(t,h+v,d) for v,d in
                 ((-.01,-.003),(-.01,.003),(-.008,.005),(.008,.005),(.01,.003),(.01,-.003))]
                for t in circle(36)],IRON,True)
    for s in (-1,1):
        m.tube([(x,y+s*r,.194) for r in (.125,.144,.15,.154)],
               [.01,.008,.013,.009],IRON,9)
    # The bail has dropped against the side of the pail.
    m.tube([(x+.138*sin(a),y+.144*cos(a),.194-.09*sin(a))
            for a in (pi*i/24 for i in range(25))],.004,IRON,7,axis=(0,0,1))
    for i in range(33):
        a=i*2.4
        r=.091*(i/33)**.5
        h=rng.uniform(.24,.399)
        w=rng.uniform(.011,.019)
        m.tube([(x+r*cos(a)*f,y+r*sin(a)*f,z) for f,z in
                ((.8,.021),(1.09,.212),(1.38,h-.008),(1.41,h))],
               [w,w*.92,w*.9,w*.51],rng.choice(CUT+BARK),rng.choice((4,5,7)))


def garden(m):
    rng=Random(9134)
    shelter(m,rng)
    pail(m,rng)
    for _ in range(23):
        x,y=rng.uniform(.698,.929),rng.uniform(3.811,4.302)
        a=rng.uniform(0.,tau)
        u,v=cos(a),sin(a)
        n=len(m.p)
        length=rng.uniform(.022,.085)
        for d,w,h in ((0,0,.007),(.4,-.006,.007),(.93,.001,.012),(.34,.007,.009)):
            m.p.append((x+length*d*u-v*w,y+length*d*v+u*w,h))
        m.face((n,n+1,n+2,n+3),rng.choice(CUT+BARK))
