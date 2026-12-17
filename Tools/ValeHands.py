"""ValeKnight's plate for the first-person camera, in Workshop's BTK3 format.

Hand poses share ValeSidearm's pivot and axes (+Y forward, +X to the player's
left). The vambraces pivot at the wrist and run along -Y to the elbow at
285 mm. All design dimensions here are millimetres, converted once in build().
"""
from math import cos, sin, exp, pi, tau
from mathutils import Matrix, Vector as V

from Keep import Carving, circle


# Atelier.py's colours in sRGB. Use the same shader family for the blued lame.
PLATE = "87_143_149_152"
BLUED = "87_111_121_130"
IRON = "87_74_81_91"
LATTEN = "88_193_147_82"
LEATHER = "89_63_39_27"
WELT = "89_82_50_29"
CORD = "89_37_23_17"
THREAD = "89_143_106_63"
MAIL = "90_108_111_113"
EDGE = "91_197_200_201"
MADDER = "92_114_27_24"
BLACK = "82_39_42_42"

RIGHT = (-32,-239,-53)
LEFT = (83,-221,-78)
SUPPORT = (90,-195,-107)
SUPPORT_AXIS = V((.50,-.61,-.62)).normalized()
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


def finger(m,path,side=1,thumb=False,roll=None,dorsal=None,wrapped=False):
    """Four overlapping lames over the cordovan liner (Sollerets._finger)."""
    if roll is None:
        roll=1.05 if thumb else 0.
    frames={}
    def form(i):
        if i in frames: return frames[i]
        x,y,z,r=section(path,i)
        a=V(section(path,i+.015)[:3])-V(section(path,i-.015)[:3])
        tangent=a.normalized()
        axis=tangent.cross(V((0,0,1))).normalized()
        # Stay in a common section frame for the plated back, stitch seam
        # and compression folds, including on the opposed thumb.
        if dorsal:
            # On the cupped thumb the last joint bends almost vertically.
            # Project the nail axis to avoid a flip at that tangent.
            u=(V(dorsal)-tangent.dot(V(dorsal))*tangent).normalized()
            v=u.cross(tangent)
        else:
            u,v=side*axis,axis.cross(tangent)
        frames[i]=(V((x,y,z)),r,tangent,
                   u*cos(roll)+v*sin(roll),v*cos(roll)-u*sin(roll))
        return frames[i]
    def pin(i,t,h=0):
        centre,r,_,u,v=form(i)
        # Flatten the pads and pinch the leather at the inside of each joint.
        palm=max(0.,-cos(t))**2
        seam=sum(exp(-((i-fold+.12*sin(t))/.22)**2) for fold in (1.69,3.15,4.62))
        pad=exp(-((i-5.74)/.56)**2)
        r+=palm*(1.27*pad-1.13*seam)+.31*sin(t*6.+i*2.73)
        # Allow extra room over the metacarpal head without changing
        # the inner contact surface. Taper the nail more than the pad.
        knuckle=exp(-((i-1.31)/.82)**2)+.57*exp(-((i-3.2)/.51)**2)
        r+=max(0.,cos(t))*(1.57*knuckle-.51*pad)
        if wrapped:
            # In the cradle pose we see the broad profile of every joint.
            # Taper towards the nail from a fixed leather contact patch.
            distal=min(1.,i/6.)
            relief=(.13 if thumb else .10)+.16*distal**1.4
            centre=centre-u*(r*relief)
            r*=1.-relief
            v=v*(.97+.12*exp(-((i-1.5)/.87)**2))
            if thumb:
                # Fan the inside of the first joint into the palm lining.
                # The metal over the nail keeps its own silhouette.
                web=max(0.,sin(t))
                v*=1.+.39*web*exp(-((i-.93)/1.25)**2)
                # Gather the liner in two short, oblique compressions.
                f=i+.59*cos(t)+.14*sin(2.*t)
                r+=web**3*(1.47*exp(-((f-1.32)/.24)**2)-.84*exp(-((f-1.62)/.18)**2)
                           +.86*exp(-((f-1.91)/.17)**2))
            h*=.76+.09*knuckle
        return centre+(r+h)*(soft(cos(t),.91-.18*palm)*u+.90*soft(sin(t),.86)*v)
    m.loft([[pin(i/5,t) for t in circle(16)] for i in range(36)],LEATHER)
    for fold in (1.69,3.15,4.62):
        # The grain gathers in curved ridges where the glove folds inward.
        path_fold=[pin(fold-.19-.15*sin(pi+j*.23),pi+j*.23,.08) for j in range(-4,5)]
        m.tube(path_fold,[.17,.38,.47,.50,.54,.50,.47,.38,.17],CORD,5,axis=form(fold)[2])
    # Dark piping follows the edge of the two leather halves. Slant each
    # run a little toward the underside as it rounds the tip.
    for s in (-1,1):
        inset=.54 if wrapped and thumb and s>0 else 0.
        path_seam=[pin(i/3,s*(1.69+.18*(i/20)**3-inset),.08) for i in range(2,21)]
        m.tube(path_seam,.58,CORD,5,axis=(0,0,1))
    for j,(start,end) in enumerate(((0,1.75),(1.45,3.25),(2.97,4.63),(4.32,6.21))):
        def at(i,a,z=0):
            u=i/5
            k=start+(end-start)*u+(.36 if j==3 else .22)*u*(1-a*a)
            arc=(1.54 if thumb else 1.41)-.12*cos(tau*u)
            dome=(1.-a*a)**2*(2.93 if j==0 else 2.13 if thumb else 1.66)
            h=1.22+(.71+dome)*sin(pi*u)+1.59*u+.84*exp(-abs(a)*7)
            h+=.69*exp(-((abs(a)-.64)/.16)**2)*sin(pi*u)
            if thumb:
                h+=1.18*exp(-abs(a)*6)+1.43*u**3-.71*(1-u)**3
            angle=a*arc
            if wrapped and thumb:
                # Cut the inner edge back to the welt at the heel. Keep
                # more plate over the knuckle and the end of the thumb.
                angle-=(1.+a)*(.19+.37*exp(-(k/2.14)**2))
            return pin(k,angle,h+z)
        def sheet(h):
            return [[at(i,j/6,h) for j in range(-6,7)] for i in range(6)]
        shield(m,sheet(0),sheet(-1.3),BLUED if j in (1,3) else PLATE)
        m.tube([at(5,t/6) for t in range(-6,7)],.79,EDGE,6,axis=form(end)[2])
        if j in (0,2):
            m.tube([at(4,t/6,.08) for t in range(-6,7)],.46,IRON,5,axis=form(end)[2])
        if thumb:
            # Reinforced thumb has a rolled blued edge, a flared knuckle
            # guard and a dark underlap between neighbouring plates.
            for s in (-1,1):
                m.tube([at(i,s) for i in range(6)],.79,IRON,6,axis=form(start+.62)[3])
            m.tube([at(5,t/6,-1.11) for t in range(-6,7)],1.28,IRON,7,axis=form(end)[2])
            if j==0:
                m.tube([at(4,t/6,.46) for t in range(-6,7)],.48,LATTEN,6,axis=form(end)[2])
        if j==0 or (thumb and j==2):
            centre=at(2,0)
            stud(m,centre,centre-at(2,0,-1),2.03 if thumb else 1.74,form(start+.62)[2])


def palm(m,path,side):
    """Retain the four moving plates of the field gauntlet over a bent hand."""
    wrapped=len(path[0])>5
    def p(u,a,h=0):
        x,y,z,r,d,*twist=section(path,u)
        # Carry the width of the padded joint through the palm heel.
        # Bulk stays on the back of the hand where the lames overlap.
        heel=exp(-((u-.89)/1.42)**2)
        back=max(0.,cos(a))
        r+=heel*(6.5+3.9*back)+3.1*back*exp(-((u-3.7)/2.55)**2)
        d+=7.9*heel+2.18*exp(-((u-3.57)/2.28)**2)
        if wrapped:
            # Carry the same palm heel around the near side of the hand
            # instead of projecting it edge-on under the fingers.
            near=max(0.,-sin(a))
            bridge=exp(-((u-2.65)/2.7)**2)
            d+=bridge*(4.6+7.1*near)
            r+=bridge*(8.5*near+7.5*back)
            # Bridge the cuff and thumb with the fleshy pad at the heel.
            # The opposite edge sweeps farther forward under the plates.
            # Shape the sections before adding the trim so it follows both.
            ball=exp(-((u-2.52)/1.88)**2)*max(0.,-cos(a))
            outer=exp(-((u-3.84)/1.96)**2)*near
            edge=exp(-((u-4.05)/2.05)**2)*near*back
            sweep=exp(-((u-5.15)/1.83)**2)*near
            y+=6.5*outer+22.*edge-22.*ball+8.5*sweep
            r+=8.*ball+30.*edge
            # Flatten the middle of the lining and carry its breadth
            # out to the thumb web and the far edge of the glove.
            d+=4.5*ball+4.*outer
            x+=3.8*ball
        h+=.54*heel*sin(12*u+2.1*sin(3*a))
        # Turn the palm sections individually to keep the heel seated
        # while the outer knuckles curl up into the supported shape.
        across=side*(r+h)*soft(cos(a),.82)
        if twist:
            y-=across*sin(twist[0])
            across*=cos(twist[0])
        return V((x+across,y,z+(d+h)*soft(sin(a),.86)))
    m.loft([[p(i/4,t,.62*sin(9*t+.58*i)) for t in circle(32)] for i in range(33)],LEATHER)
    # Two pads fold independently across the palm line. The cuts through
    # the facing stay visible as the thumb rolls across the palm.
    if side>0:
        for j,(start,end) in enumerate(((1.02,3.73),(3.91,6.08))):
            def facing(t,v,h=0):
                a=pi+v*(.78+.14*sin(pi*t))+.08*cos(pi*t)
                k=start+(end-start)*t-.31*v+.16*v*v
                if wrapped:
                    # Bow the rows out of the thumb web and gather them
                    # near the crease. Keep the stitch lines on the edges.
                    a+=.96-.13*v
                    a+=(1-v*v)*(.47*(t-.57)+.12*sin(pi*t)-.06*sin(pi*v))
                    k+=(1 if not j else -1)*(.11-.25*v*v)
                    if not j:
                        # Slip the upper edge under the thumb gusset and
                        # ease the cut down into the side of the cuff.
                        a-=.26*(1.-t)*(.5-.5*v)**2
                        k-=.38*(1.-t)**2*(1.-v*v)
                    # Paired lips and valleys taper away at unequal lengths.
                    # Each fold follows a curved row through the panel.
                    def tuck(q,weight):
                        return weight*(exp(-((q-.92)/.74)**2)-.51*exp(-(q/.62)**2))
                    if j:
                        folds=tuck(7*v-1,1.35*(1.-t))+tuck(7*v+2,.78*t)
                    else:
                        # A fold from the root of the thumb meets a shorter
                        # diagonal one, with less tension near the cuff.
                        folds=tuck(10*t-6.1+1.4*v,4.8*exp(-((v+.44)/.38)**2))
                        folds+=tuck(7*v+2.1-.9*t,3.35*exp(-((t-.55)/.31)**2))
                        folds+=tuck(7*v-1-.55*t*t,2.35*exp(-((t-.62)/.34)**2))
                    thickness=1.56+(1.08+folds)*(1.-v*v)*sin(pi*t)+h
                else:
                    bulge=1.79 if j else 3.3+4.3*exp(-3.2*(v+.08)**2)
                    fold=.54*sin(6*pi*t-2.83*v*v)*(1-abs(v)) if not j else 0.
                    thickness=1.42+(bulge*(1.-v*v)+fold)*sin(pi*t)+h
                return p(k,a,thickness)
            def layer(h):
                return [[facing(i/10,k/7,h) for k in range(-7,8)] for i in range(11)]
            shield(m,layer(0),layer(-2.6),WELT if j else LEATHER)
            for s in (-1,1):
                m.tube([facing(i/11,s) for i in range(12)],.78,CORD,5,axis=(1,0,0))
                for i in range(8):
                    m.tube([facing((i+k)/8,s*.87,.27) for k in (.12,.79)],
                           .49,THREAD,5,axis=(1,0,0))
            m.tube([facing(1,i/8) for i in range(-8,9)],.82,CORD,6,axis=(0,1,0))
    for a in (-1.76,1.8):
        m.tube([p(i/3,a,.35) for i in range(24)],.82,CORD,6,axis=(0,0,1))
    # A sliding cuff lame covers the join between the red padded wrist
    # and the first broad plate, including on a tightly flexed gauntlet.
    def plate_angle(a):
        # Stop at the stitched palm panel on the inside of the glove.
        return .72*a-.065 if wrapped else a
    rim=[1.86*i/18 for i in range(-18,19)]
    def skirt(v,a,h=0):
        u=.24+v*.59+.068*cos(a*3.)+.046*cos(a*5.)*v
        return p(u,plate_angle(a),1.41+v*6.94+1.5*sin(pi*v)+h)
    def overlap(h):
        return [[skirt(i/6,a,h) for a in rim] for i in range(7)]
    shield(m,overlap(0),overlap(-2.1),BLUED)
    for v,radius,metal in ((.0,1.,EDGE),(.84,.73,IRON),(1.,1.28,EDGE)):
        m.tube([skirt(v,a) for a in rim],radius,metal,7,axis=(0,1,0))
    for j in range(4):
        def at(u,a,d=0):
            crown=(.5+.5*cos((8.4+.4*j)*a))**2
            sweep=(.11+.19*u)*cos(a)**4+(.31 if j==3 else .17)*crown*u
            k=.62+j*1.49+u*1.77+sweep
            crest=2.4*exp(-abs(a)*7)
            flute=(.5+.5*cos((13-j*.69-1.04*u)*a))**2.75
            h=3.35+3.05*u+crest+2.8*flute*sin(pi*u)+d
            if j==3:
                h+=4.8*crown*sin(pi*u*.89)*exp(-abs(a)**4)
            return p(k,plate_angle(a),h)
        angles=[2.03*i/19 for i in range(-19,20)]
        def sheet(depth):
            return [[at(i/7,a,depth) for a in angles] for i in range(8)]
        shield(m,sheet(0),sheet(-1.84),BLUED if j==0 else PLATE)
        if j==0:
            m.tube([at(0,a) for a in angles],1.1,EDGE,7,axis=(0,1,0))
        m.tube([at(1,a) for a in angles],1.19,EDGE,8,axis=(0,1,0))
        m.tube([at(6/7,a,.06) for a in angles],.59,IRON,5,axis=(0,1,0))
        if j==0:
            m.tube([at(2/7,a,.06) for a in angles],.68,LATTEN,6,axis=(0,1,0))
        for a in (-1.36,1.36):
            c=at(.62,a)
            stud(m,c,c-at(.62,a,-1),2.43)


def wrist(m,origin,side,wrapped=False):
    """A broad padded wrist with a deep turn-in under the glove and cuff."""
    c=V(origin)
    axis=SUPPORT_AXIS if wrapped else V((side*.46,-.71,-.53)).normalized()
    x=V((0,0,1)).cross(axis).normalized()
    z=axis.cross(x)
    def pt(s,t,r):
        # The radial and ulnar heads make the wrist oval. Bias its wider
        # side towards the thumb and let the padded folds follow the turn.
        roll=t-side*.22
        swell=1.16*cos(2*roll)+.7*cos(3*roll+.4)
        if wrapped:
            # Carry the padding under the widened bell and feather it out
            # at the heel. All the hems and mail follow this same profile.
            swell+=4.7*exp(-((s+10.)/36.)**2)
            swell+=(3.8+1.3*cos(2*roll))*exp(-((s+19.)/21.)**2)
        fold=.91*sin(4*t+s*.14)+.28*cos(9*t-s*.31)
        return c+(s+fold)*axis+(cos(t)*x+sin(t)*z)*(r+swell)
    def band(points,material):
        m.loft([[pt(s,t,r+.42*cos(8*t+s*.09)) for t in circle(56)]
                for s,r in points],material)
    band([(-47,20),(-42,30),(-36,34),(-30,37),(-27,38),(-23,37),
          (-19,39),(-11,40),(-3,41),(9,42),(22,39),(35,31),(41,23)],LEATHER)
    # Rolled cordovan binding over the quilted foundation. The red wool
    # only shows where the two hems separate at a flexed wrist.
    band([(-31,35),(-29,39),(-27,40),(-24,40),(-21,39)],WELT)
    band([(-23,38),(-21,40),(-17,42),(-7,43),(-4,41)],MADDER)
    for s,r in ((-25,40.1),(-18,42.),(-8,43.1)):
        m.tube([pt(s,t,r+.41*cos(8*t+s*.09)) for t in circle(60)],1.,CORD,6,True,axis=axis)
    for j in range(40):
        m.tube([pt(-14.3+2*k,(j+k)*tau/40,43.1) for k in (.15,.8)],.68,THREAD,5,axis=axis)
    band([(-7,39),(-6,42),(1,43),(10,43),(18,41),(27,36),(34,28)],IRON)
    # Staggered rows of alternating, canted links stand proud of the mail.
    for i in range(4):
        for j in range(30):
            t=(j+.5*i)*tau/30
            loop=[pt(-2+5.53*i+4.1*sin(a),t+.112*cos(a),44.16+(-1)**i*1.52*sin(a))
                  for a in circle(10)]
            m.tube(loop,1.01,MAIL,5,True,axis=x*cos(t)+z*sin(t))


def vambrace(m,side):
    """Field-plate sleeve, reoriented onto the wrist-to-elbow axis.

    Station heights, radii, ridge, sweep, stud and chasing patterns follow
    Figures/Sollerets.py _Limbs._arm and _hand. Replace their hanging X/Y
    centreline with the player's moving forearm. The flared bell travels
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
            # Bluing in the rebates, latten wire down the centre. Repeat
            # the pointed arch of the field plate in the chasing.
            for i in (1,count-2):
                m.tube(row(i,.35),1.22,IRON,6,True,axis=(0,1,0))
                m.tube(row(i,1.23),.65,LATTEN,6,True,axis=(0,1,0))
            for j in range(16):
                centre=(j+.5)*tau/16-pi
                points=[at(1.93+1.1*(1.-abs(k/3.)),centre+k*tau/96,.46)
                        for k in range(-3,4)]
                m.tube(points,.7,IRON,6,axis=(sin(centre)*side,0,cos(centre)))
                p=at(2,centre)
                stud(m,p,p-at(2,centre,-1),1.85)
        if studs:
            for i in (count//4,3*count//4):
                for a in (-.96,.96):
                    p=at(i,a)
                    stud(m,p,p-at(i,a,-1),3.15)

    # Gousset hides the elbow and wrist openings even at very acute bends.
    m.loft([[(w*cos(t),-s,(w+1)*sin(t)) for t in circle(48)]
            for s,w in [(-24,24),(-15,35),(-8,39),(1,41),(16,43),(41,44),
                        (83,46),(126,48),(166,52),(197,56),(221,57),(246,56),
                        (294,70),(318,60),(335,55)]],CORD)
    band([(953,47,48),(990,51,53),(1038,57,60),(1091,63,65),
          (1134,64,64),(1159,61,62)],flutes=4.2,ridge=3.5,
         trim=1.62,studs=True,sweep=13,n=92)
    # A pair of sliding returns closes the visible annulus at either end
    # of the cuff. Keep both nested inside the rolled edges at full bend.
    band([(891,41,43),(895,46,47),(905,47,49),(921,46,47)],
         LEATHER,trim=1.1,sweep=6,n=64)
    band([(968,50,52),(986,57,58),(994,58,60),(1005,56,57),
          (1012,54,55)],IRON,flutes=1.7,ridge=1.5,trim=1.35,sweep=6,n=76)
    band([(898,50,54),(926,49,52),(961,54,56),(995,62,64)],BLUED,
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


def release(path,amount,fan):
    """Uncurl a measured chain at the knuckles, keeping each bone length."""
    points=[path[0]]
    for j,(a,b) in enumerate(zip(path,path[1:])):
        arc=amount*(.07,.29,.47,.78,1.,1.09,1.12)[j]
        spread=fan*(.25 if j==0 else 1.)
        delta=V(b[:3])-V(a[:3])
        swung=Matrix.Rotation(arc,3,'Z')@delta
        axis=swung.cross(V((0,0,1))).normalized()
        end=V(points[-1][:3])+Matrix.Rotation(spread,3,axis)@swung
        points.append((*end,b[3]))
    return points


def right(m,opening=False):
    wrist(m,RIGHT,-1)
    palm(m,[(-32,-255,-54,21,22),(-31,-238,-45,28,31),(-25,-218,-29,31,37),
            (-23,-203,-26,31,39),(-30,-183,-25,24,42),(-35,-162,-25,18,42),
            (-34,-146,-25,16,40),(-33,-137,-25,11,35),(-32,-133,-25,6,28)],-1)
    starts=[]
    def digit(path,angle,fan,thumb=False):
        starts.append(len(m.p))
        finger(m,release(path,angle,fan) if opening else path,1 if thumb else -1,thumb)
    digit([(-21,-217,-19,20),(-4,-210,-6,18),(11,-198,5,16),(23,-183,11,14),
           (26,-161,13,13),(27,-143,14,12),(26,-135,15,8),(25,-132,15,2)],-.34,.085,True)
    digit([(-34,-160,5,13),(-36,-145,6,12),(-33,-122,9,11),(-28,-108,10,10),
           (-21,-98,10,10),(-12,-95,10,9),(-5,-96,10,7),(-2,-97,10,2)],.69,.056)
    for z,r,y,x1,x2,arc,fan in [(-14,11.9,-107,26,-36,.92,.018),
            (-35.5,11.2,-111,25,-36,.84,-.024),(-55.5,10.2,-118,21,-33,.71,-.07)]:
        digit([(x2,-161,z,r*1.09),(x2,-138,z+1,r),(x2+9,y-9,z+2,r*1.05),
               (-14,y,z+1,r*.95),(6,y-1,z,r),(x1-5,y-8,z-1,r*.9),
               (x1,y-19,z-2,r*.72),(x1,y-23,z-2,r*.21)],arc,fan)
    return starts+[len(m.p)]


def knife(m,opening=False):
    """The wrist and mail stay on the common joint. Sculpt the closed glove
    around ValeKnife's narrower silhouette, in that mesh's local frame.
    """
    wrist(m,RIGHT,-1)
    first=len(m.p)
    pad=[(-18,-102,-136,21,22),(-17,-86,-124,28,31),
            (-14,-68,-109,31,37),(-12,-51,-102,32,41),
            (-17,-35,-98,30,45),(-26,-20,-96,22,46),
            (-30,-6,-95,16,45),(-29,5,-95,13,40),
            (-26,14,-96,7,32)]
    palm(m,pad,-1)
    # The inside of the palm faces the camera during the recovery.
    # Run a stitched reinforcement under the ball of the thumb.
    def welt(t,k,h=0):
        x,y,z,r,d=section(pad,1.35+2.72*t)
        a=pi-.27*t+k*(.41+.43*sin(pi*t))
        depth=1.08+2.31*sin(pi*t)*(1.-k*k)+h
        return V((x+(r+depth)*soft(-cos(a),.87),y,z+(d+depth)*soft(sin(a),.86)))
    def layer(h):
        return [[welt(i/15,j/7,h) for j in range(-7,8)] for i in range(16)]
    shield(m,layer(0),layer(-2.6),"89_70_42_25")
    for side in (-1,1):
        m.tube([welt(i/15,side) for i in range(16)],.81,CORD,6,axis=(1,0,0))
        for i in range(14):
            m.tube([welt((i+s)/14,.913*side,.2) for s in (.17,.76)],
                   .53,"89_139_100_62",5,axis=(1,0,0))
    # Each successive fingertip stops a little earlier. The leather curls
    # back over the near face, under the articulated steel of the thumb.
    starts=[]
    for z,r,tip,angle,fan in [(-58,11.6,-11,.98,.085),(-82.5,11.8,-12,.88,.023),
                              (-106.5,11.3,-9,.80,-.035),(-129,10.6,-5,.69,-.078)]:
        starts.append(len(m.p))
        path=[(-30,-13,z-2,r*1.10),(-28,9,z,r*1.06),
              (-17,23,z+1,r),(2,27,z,r*.97),(17,22,z,r),
              (24,10,z-1,r*.93),(24,tip+7,z-2,r*.84),(22,tip,z-3,r*.26)]
        finger(m,release(path,angle,fan) if opening else path,-1)
    starts.append(len(m.p))
    thumb=[(-14,-53,-91,18),(3,-44,-82,17),(20,-33,-76,15),
           (33,-23,-73,14),(40,-13,-72,13),(43,-3,-73,12),
           (40,9,-76,8),(37,14,-77,3)]
    finger(m,release(thumb,-.52,.14) if opening else thumb,1,True)
    # Match the local artwork transform in WyndMotion.cpp, including
    # Unreal's sign convention for roll.
    tilt=Matrix.Rotation(-8*pi/180,3,'Z') @ Matrix.Rotation(-7*pi/180,3,'X')
    offset=V((0,-140,71))
    m.p[first:]=[offset+tilt@V(p) for p in m.p[first:]]
    return starts+[len(m.p)]


def support(m,pose="compact"):
    """Sculpt two contact poses and their common, partially released pose.

    The centre of both silhouettes is (0,-138,-42). A hand displacement
    (x,y,z) maps to (-y,z,-x) in prop space. Anchor the heel and arch the
    rest of the hand across the underside. The fingertip paths below are
    offsets from the centre in the hand's local transverse plane.
    """
    # The supporting palm faces up. Give the heel its own wrist socket
    # so the forearm continues through the middle of the metacarpals.
    wrist(m,SUPPORT,1,wrapped=True)
    lift={"compact":0,"rifle":3,"reach":2}[pose]
    heel=len(m.p)
    palm(m,[(94,-206,-110,20,22,.02),(82,-191,-96,27,30,.02),
            (68,-180,-80,29,37,.05),(54,-171,-64,27,42,.09),
            (44,-161,-52,23,44,.14),(42+lift,-150,-44,18,45,.15),
            (44+lift,-139,-40,16,43,.05),(42+lift,-126,-40,12,38,-.09),
            (37+lift,-115,-40,7,31,-.23)],1)
    # Tuck the panel and its piping under the red binding. Ease the
    # compression out before the thumb so the palm keeps its breadth.
    socket=V(SUPPORT)
    for i in range(heel,len(m.p)):
        offset=V(m.p[i])-socket
        along=offset.dot(SUPPORT_AXIS)
        radial=offset-along*SUPPORT_AXIS
        if along>-43. and radial.length>39.:
            t=min(1.,(along+43.)/23.)
            m.p[i]=V(m.p[i])-radial.normalized()*(radial.length-39.)*.58*t*t*(3.-2.*t)

        # Follow the underside of each prop with the inside of the liner.
        x,y,z=m.p[i]
        dy=abs(y+138)
        seat=26.2-max(0.,dy-15) if pose=="rifle" else 25.3*max(0.,1.-(dy/24.)**2)**.5
        gap=seat-x
        if gap>-4:
            m.p[i]=V((x+(gap+4)**2/16,y,z))

    # Let the thumb arch out from the heel. The last joint turns the
    # pad back in, with a softer bend while the glove is opening.
    # The other fingertips reach unequal heights, with the little finger
    # drawing in earlier and closer to the palm during the return.
    if pose=="compact":
        thumb=[(53,-206,-87,28),(35,-201,-66,23),(19,-190,-45,18),
               (7,-177,-25,15),(0,-171,-7,13),(-2,-168,9,11),
               (0,-165,21,8),(3,-163,27,3)]
        arcs=[
            [(43,-5),(39,11),(28,25),(13,34),(-4,36),(-19,30),(-27,22),(-28,18)],
            [(44,-2),(38,15),(25,29),(8,36),(-11,35),(-25,27),(-32,16),(-32,11)],
            [(44,-3),(39,14),(28,27),(12,34),(-6,35),(-20,29),(-26,22),(-27,18)],
            [(43,-8),(39,8),(30,22),(18,30),(4,34),(-8,33),(-15,29),(-17,25)]]
        nail=(-.43,-1.,-.19)
    elif pose=="rifle":
        thumb=[(53,-206,-87,28),(35,-201,-67,23),(18,-190,-46,18),
               (5,-178,-27,15),(-2,-172,-9,13),(-5,-169,7,11),
               (-3,-167,19,8),(0,-165,25,3)]
        arcs=[
            [(45,-6),(41,11),(33,26),(16,34),(-2,35),(-18,34),(-27,30),(-29,26)],
            [(46,-2),(40,16),(29,31),(11,36),(-9,35),(-25,33),(-32,26),(-34,21)],
            [(46,-3),(41,15),(31,28),(14,35),(-4,34),(-18,34),(-25,30),(-27,26)],
            [(45,-8),(40,9),(33,22),(21,31),(7,34),(-5,33),(-13,30),(-15,27)]]
        nail=(-.46,-1.,-.18)
    else:
        thumb=[(53,-206,-87,28),(35,-205,-66,23),(18,-203,-45,18),
               (5,-196,-26,15),(-5,-192,-8,13),(-11,-188,8,11),
               (-12,-184,20,8),(-11,-181,26,3)]
        arcs=[
            [(44,-5),(42,12),(35,30),(24,45),(10,56),(-3,62),(-12,63),(-16,62)],
            [(45,-2),(42,16),(35,34),(22,49),(6,59),(-10,62),(-21,61),(-25,59)],
            [(45,-3),(41,14),(33,30),(20,44),(5,52),(-10,54),(-18,52),(-22,50)],
            [(44,-8),(40,9),(32,23),(20,33),(8,39),(-4,40),(-11,38),(-14,36)]]
        nail=(-.46,-1.,-.24)
    starts=[len(m.p)]
    finger(m,thumb,1,True,0.,nail,wrapped=True)
    for arc,(z,r,drift,roll) in zip(arcs,[(-7,11.3,5,.17),(-30,11.7,2,.04),
                                         (-53,11.,-1,-.05),(-74,9.9,-3,-.18)]):
        starts.append(len(m.p))
        fan=drift*(1.65 if pose=="reach" else 1.)
        radii=(1.06,1,1.05,.98,.99,.93,.75,.24)
        finger(m,[(x,y-138,z+fan*i/7,r*radii[i]) for i,(x,y) in enumerate(arc)],
               roll=roll,wrapped=True)
    return starts+[len(m.p)]


def left(m,release=False):
    wrist(m,LEFT,1)
    palm(m,[(83,-232,-79,20,23),(79,-219,-65,26,29),(63,-199,-51,26,34),
            (52,-176,-43,23,39),(47,-154,-41,20,41),(45,-134,-41,18,41),
            (44,-118,-42,16,38),(42,-109,-44,12,34),(40,-106,-46,7,26)],1)
    if release:
        # Slightly fan the little finger out and retain some flex at the
        # distal knuckles. Keep plate and rivet order identical in all poses.
        finger(m,[(58,-182,-25,19),(48,-167,-7,16),(35,-157,5,14),(19,-145,14,13),
                  (9,-132,22,12),(1,-121,25,11),(-4,-115,25,8),(-5,-112,25,2)],1,True,2.02)
        for z,r,y,d,x in [(-14,12,-51,7,44),(-36,11.4,-45,1,45),
                          (-57,10.8,-49,-4,44),(-76,9.7,-63,-8,39)]:
            finger(m,[(x,-137,z-2,r*1.08),(x-1,-119,z,r),(x-5,-100,z+.4*d,r*1.05),
                      (x-12,y-27,z+.7*d,r*.98),(x-24,y-14,z+d,r),
                      (x-39,y-5,z+d,r*.91),(x-49,y-1,z+d,r*.74),(x-54,y,z+d,r*.19)],1)
        return
    finger(m,[(58,-182,-25,19),(50,-163,-9,16),(45,-145,3,14),(39,-125,10,13),
              (32,-106,13,12),(29,-88,14,11),(27,-80,15,8),(26,-77,15,2)],1,True,2.04)
    for z,r,y,tip,x2 in [(-14,12,-84,-29,44),(-36,11.4,-88,-27,45),
                          (-57,10.8,-93,-24,44),(-76,9.7,-108,-17,39)]:
        finger(m,[(x2,-137,z-2,r*1.08),(x2-2,-120,z,r),(x2-9,y-10,z+2,r*1.05),
                  (19,y-2,z+2,r*.98),(2,y,z,r),(tip+8,y-3,z-2,r*.91),
                  (tip+2,y-11,z-3,r*.74),(tip,y-16,z-3,r*.19)],1)


def insert(m):
    # Smooth black finish with polished returns. No visible markings.
    m.tablet(0,-170,-173,27,39,106,BLACK,2.3)
    m.tablet(0,-170,-174,31,43,8,"82_28_31_34",1.6)
    m.tablet(0,-170,-168,29,41,1.5,"82_62_67_71",.44)
    for side in (-1,1):
        m.tablet(side*13.35,-170,-161,1.2,24,87,"82_48_53_57",.4)
        for k in range(3):
            m.tablet(side*13.9,-176+k*6,-158,1.2,2.3,80,BLACK,.4)


def change(m):
    wrist(m,CHANGE,1)
    palm(m,[(72,-253,-166,20,21),(65,-237,-160,24,27),(46,-218,-155,24,32),
            (36,-200,-149,22,36),(32,-178,-150,19,41),(31,-160,-149,17,40),
            (29,-148,-149,16,37),(28,-141,-149,11,33),(26,-138,-149,6,25)],1)
    finger(m,[(45,-215,-138,18),(28,-211,-133,16),(9,-207,-125,14),(-6,-203,-121,13),
              (-18,-197,-119,12),(-23,-187,-118,11),(-23,-179,-118,8),(-23,-176,-118,2)],1,True,2.25)
    for z,r,y,tip in [(-119,11,-136,-26),(-139,10.9,-137,-26),
                      (-159,10.5,-138,-24),(-178,9.6,-143,-19)]:
        finger(m,[(32,-167,z-2,r*1.09),(30,-153,z,r),(22,y-4,z+2,r*1.07),
                  (6,y,z+1,r*.98),(-11,y-2,z+1,r),(tip+4,y-12,z,r*.9),
                  (tip,y-23,z-1,r*.74),(tip,y-27,z-1,r*.23)],1)


def build():
    objects={}
    poses=(("ValeHandRight",right),("ValeHandRightOpen",lambda m:right(m,True)),
           ("ValeHandKnife",knife),("ValeHandKnifeOpen",lambda m:knife(m,True)),
           ("ValeHandLeft",left),
           ("ValeHandSupport",support),("ValeHandRifle",lambda m:support(m,"rifle")),
           ("ValeHandReach",lambda m:support(m,"reach")),("ValeHandOpen",lambda m:left(m,True)),
           ("ValeHandChange",change),
           ("ValeHandInsert",insert),("ValeVambraceLeft",lambda m:vambrace(m,1)),
           ("ValeVambraceRight",lambda m:vambrace(m,-1)))
    for name,sculpt in poses:
        m=Carving()
        digits=sculpt(m)
        m.p[:]=[(x*.001,y*.001,z*.001) for x,y,z in m.p]
        if name in ("ValeHandRight","ValeHandKnife","ValeHandLeft"):
            basis=(m.faces,m.paint,m.materials)
            source=name
        if name in ("ValeHandRightOpen","ValeHandKnifeOpen","ValeHandSupport","ValeHandRifle",
                    "ValeHandReach","ValeHandOpen","ValeHandChange"):
            # Vertex indices are the morph correspondence in BTK3. Keep the
            # same diagonal through each quad across all poses as well.
            assert (m.faces,m.paint,m.materials)==basis
            template=objects[source][0]
            obj=template.copy()
            if "digit_starts" in obj: del obj["digit_starts"]
            obj.data=template.data.copy()
            obj.name=obj.data.name=name
            assert len(m.p)==len(obj.data.vertices)
            for v,p in zip(obj.data.vertices,m.p):
                v.co=p
            obj.data.update()
            template.users_collection[0].objects.link(obj)
        else:
            obj=m.finish(name)
        if name in ("ValeHandReach","ValeHandRight","ValeHandKnife"):
            # Preserve the boundaries before Unreal splits UV seams.
            assert len(digits)==6 and digits[-1]==len(obj.data.vertices)
            assert all(b>a for a,b in zip(digits,digits[1:]))
            obj["digit_starts"]=digits
        objects[name]=[obj]
    return objects
