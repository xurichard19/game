"""Private apartments on either side of Blackthorn's presence chamber.

The bay centre is the floor datum. Wall fittings face +X, beds have their
head at +X, and tables run along X. The two ranges share the same joinery.
"""
from math import sin, cos, pi, tau, exp, sqrt
from random import Random
from Keep import Carving, circle, pointed
from KeepCloth import sampler, settle
from ValeCathedral import place, hood, relief
import ValeAudience as audience
import ValeFeast as feast
import ValeRites as rites
import ValeSeat as seat
from ValeHousehold import panel, kist
from ValeGaol import arch


OAK, BOG, EDGE = rites.OAK, seat.EBONY, rites.EDGE
IRON, BRASS, GOLD, GILT = rites.IRON, rites.BRONZE, rites.GOLD, rites.GILT
RED, BLUE, TRIM, IVORY = seat.SILK, "67_31_56_64", seat.THREAD, "56_211_183_130"
GESSO, PORPHYRY, SLATE = "54_156_142_120", rites.PORPHYRY, "54_82_79_76"
LIME, RIB = "54_142_134_120", "54_184_172_143"
PAPER, INK, SEAL = "63_212_174_109", "63_41_29_22", "64_148_22_14"
WOOD=(BOG,OAK,"33_87_56_35","33_93_61_47","33_69_46_32")
HIDE=("64_101_36_24","64_58_64_43","64_73_39_35","64_62_43_35","64_46_60_67")
SIDES=(-1,1)
FADED,HEMP,MOSS="56_122_70_60","66_153_127_91","56_43_65_63"
BUFF,SPLIT="33_147_103_65","33_44_26_20"


def draped(cut, nx, ny, fixed, *, floor=None, **fabric):
    """Settle one midsurface. Bind both faces, piping and embroidery to it."""
    def grid(fn):
        return [[fn(i/nx,j/ny) for i in range(nx+1)] for j in range(ny+1)]
    source=grid(lambda u,v:cut(u,v,0))
    contact=grid(floor) if callable(floor) else floor
    rest=settle(source,grid(fixed),floor=contact,**fabric)
    # Transfer displacements so that the pattern's turned hems retain their
    # designed thickness, even when an edge doubles back over a mattress.
    offset=sampler([[tuple(b-a for a,b in zip(p,q)) for p,q in zip(row,bent)]
                    for row,bent in zip(source,rest)])
    def settled(u,v,s):
        dx,dy,dz=offset(u,v)
        x,y,z=cut(u,v,s)
        return x+dx,y+dy,z+dz
    return settled


def rub(m,x,y,z,rng,w,d,n):
    """Fibres exposed along the grain where objects get dragged across oak."""
    for _ in range(n):
        u=x+rng.uniform(-.74,.74)*w
        v=y+rng.uniform(-1,1)*d
        run=rng.uniform(.082,.33)*w
        skew=rng.uniform(-.011,.011)
        m.tube([(u-run,v-skew,z),(u,v,z+.0007),(u+run*.41,v+skew*.27,z)],
               [.0007,rng.uniform(.0015,.0046),.0008],rng.choice([SPLIT,BUFF,EDGE]),4,axis=(0,0,1))


def stains(m,x,y,z,rad,dye,rng):
    # Partial rings where wet cups stood and dried out.
    for i in range(3):
        a=i*2.1+rng.random()*.27
        path=[]
        for j in range(9):
            t=a+.184*j
            d=rad*rng.uniform(.975,1.018)
            path.append((x+d*cos(t),y+d*sin(t),z))
        m.tube(path,[.001,.002,.003,.004,.003,.003,.002,.002,.001],dye,4,axis=(0,0,1))


def tile(m):
    """Six metre bay of staggered oak, with a painted ceiling above."""
    rng=Random(6157)
    m.tablet(0,0,-.276,6.011,6.011,.207,BOG)
    m.tablet(0,0,7.48,6.011,6.011,.298,BOG)
    for j in range(21):
        y=(j-10)*6/21
        x=-3.
        while x<2.99:
            end=x+rng.uniform(1.25,3.88)
            if end>2.4:end=3.
            m.tablet((x+end)*.5,y,-.083,end-x-.006,6/21-.004,.083,rng.choice(WOOD[1:]),.006)
            for s in SIDES:
                m.turn((x+.048 if s<0 else end-.048),y+s*.087,-.002,
                       [(0,.011),(.004,.009)],IRON,6)
            x=end
    for j in range(3):
        for k in range(3):
            x,y=(j-1)*2,(k-1)*2
            m.tablet(x,y,7.435,1.81,1.81,.069,rng.choice((OAK,EDGE)))
            m.tablet(x,y,7.427,1.59,1.59,.031,BOG)
            for t in range(4):
                with place(m,x,y,angle=pi*.5*t):
                    m.tablet(.875,0,7.348,.098,1.78,.104,EDGE)
                    m.tablet(.802,0,7.391,.051,1.61,.081,BRASS)
            with place(m,x,y,7.382,pi/4):
                m.tablet(0,0,0,.654,.654,.084,EDGE,.021)
                m.tablet(0,0,-.012,.518,.518,.078,RED if (k+j)%2 else BLUE)
            m.turn(x,y,7.286,[(0,.062),(.038,.12),(.098,.149)],GOLD,8)
        for a in (0,pi*.5):
            with place(m,0,0,angle=a):
                m.tablet(x-1,0,7.192,.205,6.,.276,OAK,.032)
                m.tablet(x-1,0,7.176,.103,6.,.033,BRASS,.013)


def wall(m):
    """Three metre partition with linenfold panelling on both sides."""
    rng=Random(1017)
    m.tablet(0,0,-.14,.346,3.009,7.731,SLATE)
    for s in SIDES:
        with place(m,0,0,angle=0 if s==1 else pi):
            for i in range(11):
                z=1.61+.533*i
                n=2 if i%2 else 3
                for j in range(n):
                    m.tablet(.161,3*(j+.5)/n-1.5,z,.124,3/n-.01,.526,
                             rng.choice((GESSO,LIME,"54_128_122_114","54_152_140_123")))
            with place(m,.161,0,scale=.84):
                audience.panelled(m,3.57,2.013,4)
            for h,w,d,t in ((1.61,.361,.088,EDGE),(1.693,.302,.057,BRASS),
                            (5.94,.274,.272,OAK),(6.145,.416,.159,EDGE),
                            (6.37,.271,.75,BOG),(7.008,.395,.142,EDGE)):
                m.tablet(.184,0,h,w,3.002,d,t)
            for k in range(5):
                with place(m,.316,(k-2)*.596,6.644):
                    m.rosette(.03,0,0,.221,4,EDGE,.184,20)
                    m.rosette(.058,0,0,.114,5,BRASS,.18,20)
                    m.tube([(.056,0,0),(.109,0,0)],.045,GOLD,6,axis=(0,1,0))


def gate(m):
    """Two-way oak entrance. Keep the entire 2.6 m passage clear."""
    m.tablet(0,0,3.994,.41,2.625,3.563,LIME)
    for s in SIDES:
        for i in range(10):
            m.loft([[(x,s*y,z) for y,z in ((a,2.46+b),(c,2.46+d),(c,4.047),(a,4.047))]
                    for x in (-.23,.23) for a,b in [pointed(1.3,1.57,i/10.)]
                    for c,d in [pointed(1.3,1.57,(i+1)/10.)]],LIME)
        with place(m,0,0,angle=pi if s<0 else 0):
            arch(m,.312,1.291,1.561,2.461,.182,.348,9)
            hood(m,.478,1.642,1.96,2.46,.081,EDGE,11,.038)
            hood(m,.487,1.557,1.86,2.46,.046,BRASS,11,.14)
            for side in SIDES:
                y=side*1.443
                m.tablet(.21,y,0,.521,.303,2.511,OAK)
                m.turn(.447,y,0,[(0,.149),(.24,.141),(.29,.113),(2.26,.111),
                         (2.35,.142),(2.46,.145)],EDGE,10,.114)
                for h in (.271,1.82,2.327):
                    m.turn(.447,y,h,[(0,.142),(.027,.157),(.043,.148)],BRASS,10)
            m.tablet(.216,0,5.993,.325,2.658,1.173,BOG)
            for h in (5.91,6.211,6.902):
                m.tablet(.301,0,h,.344,2.682,.119,EDGE)
            with place(m,.294,0,5.102,pi,.493):
                seat.sun(m,True)


def beam(m):
    """Eleven metre tie, with curved braces and scalloped pendants."""
    m.tablet(0,0,6.64,11.027,.363,.566,OAK,.035)
    for h,w,dye in ((6.61,.396,EDGE),(6.71,.427,BRASS),(7.054,.443,EDGE)):
        m.tablet(0,0,h,11.,w,.064,dye)
    for s in SIDES:
        with place(m,5.226*s,0,angle=pi if s>0 else 0):
            for z,d,w,h,t in ((.01,.56,.598,.314,SLATE),(.278,.593,.627,.12,RIB),
                              (.374,.402,.422,4.09,OAK),(4.311,.583,.672,.248,EDGE),
                              (4.559,.638,.744,.126,BRASS),(4.656,.441,.412,2.032,OAK)):
                m.tablet(.146,0,z,d,w,h,t,.036)
            path=[(.27+3.621*(1-cos(t*pi/26)),4.663+1.83*sin(t*pi/26)) for t in range(14)]
            m.loft([[(x,y,z+d) for y,d in ((-.137,0),(.137,0),(.137,.271),(-.137,.271))]
                    for x,z in path],OAK)
            for d in SIDES:
                m.tube([(x,d*.138,z+.051) for x,z in path],.036,EDGE,6,axis=(0,1,0))
            for a,b in ((.52,5.55),(1.038,5.976),(1.577,6.174)):
                m.tablet(a,0,b,.108,.174,6.76-b,EDGE)
            for u in (1.87,3.86):
                m.turn(u,0,6.096,[(0,.038),(.169,.134),(.291,.074),(.413,.193),
                       (.448,.213),(.669,.216)],BOG,10,.144)
                m.turn(u,0,6.5,[(0,.217),(.036,.225),(.044,.219)],GOLD,10)


def window(m):
    with place(m,.234,0,1.742,scale=.526):
        audience.walk_window(m,0.)
    for s in SIDES:
        m.tablet(.379,s*1.187,1.701,.543,.256,3.733,LIME,.059)
        m.turn(.642,s*1.158,1.694,[(0,.146),(.154,.158),(.227,.114),
                (3.349,.106),(3.433,.157),(3.574,.169)],RIB,9,.095)
    m.bow(.498,0,5.2,1.18,1.625,.124,RIB,12,7)
    m.tablet(.421,0,1.595,.75,2.935,.147,RIB)


def hart(m):
    """Arras with two white harts tethered to the same thorn tree."""
    def ripple(y,z):
        return .484+.05*sin(y*11.8+z*.51)+.021*cos(y*5.-z*1.51)+.013*sin(y*24.)
    def cut(u,v,s):
        y=u*3.45-1.725
        wear=.112*exp(-((u-.236)/.022)**2)+.168*exp(-((u-.84)/.027)**2)
        z=2.+v*3.91-.09*sin(pi*u)+(wear-.12*cos(9.*y))*(1-v)**8
        gather=abs(cos(pi*y/.376))**6*v**14
        return ripple(y,z)*(1-gather)+.49*gather+s*.009,y,z
    def dye(i,j):
        a,b=min(i,63-i),min(j,39-j)
        if j<3 and (i*29+j*7)%11<4:return seat.WEFT
        if a in (1,4) or b in (1,3):return TRIM
        if a<5 or b<4:return RED
        return BLUE
    # Nine brass tabs carry the arras. Bind the raised needlework to the
    # settled ground so the paired harts gather with it between the tabs.
    shape=draped(cut,64,40,lambda u,v:v==1 and (round(u*64)-32)%7==0,
                 slack=.019,drop=.094,wind=(.39,0,0))
    panel(m,64,40,shape,dye,TRIM)
    rng=Random(3902)
    for i in range(131):
        u=i/131
        x,y,z=shape(u,0,0)
        drop=rng.uniform(.042,.134)*(.37 if .772<u<.87 else 1.)
        if rng.random()<.09:continue
        m.tube([(x,y,z+.004),(x-.004,y,z-.032),(x+.011,y+rng.uniform(-.025,.025),z-drop)],
               [.011,.009,.003],HEMP if i%6 else TRIM,4)
    m.tube([(.49,y,6.02) for y in (-1.971,1.971)],.046,BRASS,8)
    for y in (.376*j for j in range(-4,5)):
        m.tablet(.47,y,5.725,.111,.094,.355,BRASS)
    def stitch_point(y,z,lift):
        u=.5+y/3.45
        v=(z-2+.09*sin(pi*u))/3.91
        v+=(z-cut(u,v,0)[2])/3.91
        x,a,h=shape(u,v,1)
        return x+lift,a,h
    def flower(y,z,r,n,dye,size,steps):
        path=[]
        for a in circle(steps):
            d=r*(.81+.19*cos(n*a)) if n else r
            path.append(stitch_point(y+d*cos(a),z+d*sin(a),r*size*.6))
        m.tube(path,r*size,dye,5,True)
    def stitch(points,thickness,dye):
        path=[]
        for (y,z),(u,w) in zip(points,points[1:]):
            n=1+int(max(abs(u-y),abs(w-z))*15)
            for j in range(n):
                a=y+(u-y)*j/n
                h=z+(w-z)*j/n
                path.append(stitch_point(a,h,thickness*.58))
        a,h=points[-1]
        m.tube(path+[stitch_point(a,h,thickness*.58)],thickness,dye,5)
    stitch([(0,2.51),(-.065,3.18),(.034,3.54),(-.044,4.21),(0,4.89)],.058,TRIM)
    for s in SIDES:
        def line(path,t,dye=IVORY):
            stitch([(s*y,z) for y,z in path],t,dye)
        for j in range(3):
            h=3.98+j*.264
            line([(0,h),(.236,h+.284),(.655,h+.316),(1.109-.126*j,h+.573)],.031,TRIM)
            line([(.3,h+.276),(.419,h+.443),(.48,h+.639)],.014,TRIM)
        # Crescent neck, one bent foreleg and a pair of tall antlers.
        line([(1.221,3.327),(1.132,3.381),(.916,3.407),(.716,3.477),
              (.602,3.877),(.452,3.878),(.304,3.83)],.085)
        line([(1.073,3.323),(.917,3.31),(.777,3.3),(.675,3.487)],.104)
        line([(1.099,3.345),(.796,3.394),(.64,3.569),(.553,3.803)],.073)
        line([(.525,3.922),(.63,4.016),(.592,3.934)],.029)
        line([(.313,3.83),(.291,3.857)],.027,BOG)
        line([(.529,3.893),(.494,3.895)],.022,seat.JET)
        line([(1.057,3.342),(1.222,3.461),(1.316,3.498)],.036)
        line([(1.14,3.307),(1.037,3.093),(1.211,2.7)],.049)
        line([(1.015,3.303),(.951,3.087),(.856,2.704)],.033)
        line([(.73,3.319),(.647,2.917),(.583,2.735)],.044)
        line([(.694,3.363),(.344,3.228),(.479,3.015)],.039)
        line([(.602,3.823),(.917,4.074),(1.249,4.12)],.031)
        for j in range(3):
            line([(.719+.175*j,3.972+.044*j),(.795+.177*j,4.244+.062*j)],.019)
        line([(.681,3.61),(.391,3.451),(.121,3.591),(.015,3.832)],.023,RED)
        for j in range(6):
            y=1.547*s
            z=2.68+j*.489
            flower(y,z,.072,4,TRIM,.172,16)
        for j in range(11):
            y=.103+j*.118
            z=2.542+.048*cos(9*y)
            line([(y-.047,z),(y,z+.072),(y+.062,z+.24)],.017,TRIM)
            line([(y,z+.072),(y-.073,z+.116)],.019,TRIM)
        for j in range(4):
            y,z=(.22,.51,.911,1.196)[j],(5.33,5.198,5.224,4.943)[j]
            flower(s*y,z,.09,5,TRIM,.166,20)
        for y in (1.236,1.497):
            m.tube([(.478,s*y,5.933),(.226,s*y,6.176)],.034,IRON,6,axis=(0,1,0))
    flower(0,5.,.298,8,TRIM,.133,36)
    flower(0,5.,.142,0,RED,.221,24)


def rug(m):
    """Selvedge and cut fringe on a four by five metre table carpet."""
    rng=Random(8531)
    def shape(u,v,s):
        x,y=(u-.5)*5,(v-.5)*4
        edge=(2*u-1)**12+(2*v-1)**12
        return x+.012*sin(5*y),y+.009*cos(8*x),.011+.009*s+.006*edge*(1+sin(7*x+5*y))
    def dye(i,j):
        a=min(i,79-i)
        b=min(j,63-j)
        rim=min(a,b)
        worn=13*sin(.46*i)+6*cos(.913*j-i*.126)+7*sin(.672*j+i*.77)
        if abs(j-33)+.62*a+worn*.31<9 and (13*i+5*j)%7<4:
            return HEMP if rim in (1,3,8,10) else FADED
        if rim in (1,3,8,10):return TRIM
        if rim<3 or rim==9:return seat.PURPLE
        if rim<=7:
            rose=(abs((i if b<a else j)%8-4)+abs(rim-5))
            return TRIM if rose==2 else seat.WEFT if not rose else BLUE
        d=abs(i-39.5)+abs(j-31.5)
        if d in (11,15,18):return TRIM
        if d<15:return BLUE
        corner=abs(a-17)+abs(b-17)
        if corner in (3,6):return seat.WEFT
        if corner<6:return MOSS
        return seat.PILE if worn>-13 else RED
    panel(m,80,64,shape,dye,RED)
    for s in SIDES:
        for j in range(85):
            y=(j-42)*.046
            foot=shape((s+1)*.5,.5+y/4,0)
            if 28<j<49 and rng.random()<.34:continue
            m.tube([foot,(2.566*s,y-.008,.012),(s*rng.uniform(2.576,2.664),y+rng.uniform(-.049,.049),.005)],
                   [.013,.015,.004],IVORY,4,axis=(0,0,1))


def silk_tassel(m,x,y,z,scale,cloth,phase):
    """Tie the head to the point of the scallop. Splay the skirt below its binding."""
    with place(m,x,y,z,phase,scale):
        m.turn(0,0,-.151,[(0,.034),(.024,.031),(.073,.018),(.089,.013),
               (.095,.021),(.108,.026),(.12,.019),(.124,.007),(.159,.006)],cloth,16,.21)
        for h,r in ((-.071,.018),(-.064,.019),(-.031,.016)):
            m.turn(0,0,h,[(0,r),(.003,r+.002),(.007,r)],TRIM,10)
        for k,a in enumerate(circle(10)):
            drop=.155+.009*sin(phase+5.8*k)
            m.tube([(.014*cos(a),.014*sin(a),-.067),
                    (.026*cos(a+.19),.026*sin(a+.19),-.112),
                    (.036*cos(a+.22),.036*sin(a+.22),-drop)],
                   [.004,.006,.003],seat.WEFT if k%3 else TRIM,4)


def curtain(m,x,y,length,depth,cloth,tail):
    """Gather a velvet panel in a twisted sash. Drop the hem onto the floor."""
    def shape(u,v,s):
        h=v*2.94
        t=2*u-1.
        sash=exp(-10.*(h-1.144)**2)
        w=.371+.265*v**3-.287*sash+.11*(1-v)**9
        a=w*(t+1.)+(.036+.151*sash)+.054*cos(h*3.)
        drift=.78*sin(8*u+length)+.62*sin(4*h+depth+6*u)
        crease=29*u+.85*h+drift
        pleat=.064*cos(crease)+.024*sin(2*crease)+.019*sin(12.*u+.42*h)
        # The gathering rail runs inside the valance. Below the tie,
        # push the pleats outward to clear the hanging edge of the throw.
        rail=min(1.,max(0.,(v-.58)/.23))
        skirt=exp(-13*(h-.62)**2)
        b=.043*sin(h*5.)+(.93-.65*sash-.31*skirt)*pleat+.072*(1-v)**4+s*.008
        b+=.115*skirt-.139*rail*rail*(3-2*rail)
        b+=.016*sin(33*h+13*u)*exp(-6*(h-.97)**2)
        b+=.03*(1-v)**9*sin(13*u+length*depth)
        return x-length*a,y+depth*b,h+.052+.019*cos(24.*u)*(1-v)**5
    def tint(i,j):
        if j<3 and (17*i+11*j)%9<4:return HEMP if j==1 else seat.PURPLE
        if i in (2,45) or j in (1,29):return seat.WEFT
        if i in (0,47) or j==0:return seat.PURPLE
        return cloth
    # The grain runs from the top rod down through the twisted tieback.
    # The free skirt pools against the floor, outboard of the bed rails.
    shape=draped(shape,48,32,lambda u,v:v==1 or 12<=v*32<=16,
                 floor=.009,slack=.009,drop=.035,wind=(0,.24*depth,0))
    panel(m,48,32,shape,tint,seat.PURPLE)
    for edge in (0,1):
        m.tube([shape(edge,j/32,0) for j in range(33)],.009,TRIM,5)
    for h in (1.179,1.22,1.26):
        m.tube([(x-length*(.241+.158*cos(t)),y+depth*(-.013+.096*sin(t)),h+.023*cos(t))
                for t in circle(19)],.023,TRIM,6,True,(0,0,1))
    if tail:
        cord=[(x-length*(.255+.015*sin(t*pi)),y+depth*(.086+.049*(1-(1-t)**4)),
               1.227-t*.266) for t in (i/8 for i in range(9))]
        m.tube(cord,.012,TRIM,7)
        silk_tassel(m,*cord[-1],1.83,cloth,depth)


def down_pillow(m,side):
    """A piped case propped against the headboard, pinched by its side seams."""
    def case(u,v,s):
        a,b=2*u-1,2*v-1
        edge=(1-a**6)*(1-b**6)
        puff=edge**.44
        dent=.063*exp(-6*((a+.12)**2+(b+.13)**2)) if side<0 else 0.
        pleat=.011*sin(26*a+7*b+side)*b**4+.009*sin(23*b-4*a)*a**6
        pleat+=.007*sin(14*b-7*a+side)*edge
        x=.22*a*(1-.054*b**8)+.008*cos(7*b+2*a)
        y=.403*b*(1-.04*a**8)+.007*sin(8*a+3*b)
        seam=.928+.097*a+.033*a*a+.01*side*b+pleat
        # The lower sack flattens into the mattress under the down.
        height=.119*puff-dent*edge if s>0 else (.127+.097*a+.036*a*a)*puff
        return x,y,seam+s*(.008+height)
    panel(m,24,32,case,lambda i,j:HEMP if j in (1,30) else IVORY,HEMP)
    rim=[case(i/24,0,0) for i in range(24)]+[case(1,j/32,0) for j in range(32)]
    rim+=[case(1-i/24,1,0) for i in range(24)]+[case(0,1-j/32,0) for j in range(32)]
    m.tube(rim,.007,HEMP,5,True,(0,0,1))


def bed(m,colour):
    """Raised state bed, bagged feather tick, coverlet, valances and tester."""
    rng=Random(4913)
    m.tablet(0,0,.143,2.798,2.305,.117,BOG,.033)
    m.tablet(0,0,.257,2.683,2.219,.226,OAK,.021)
    for h,w,d,k,t in ((.106,2.806,2.369,.038,EDGE),(.21,2.801,2.352,.148,BOG),
                      (.319,2.805,2.354,.043,BRASS),(.443,2.742,2.258,.124,EDGE),
                      (3.001,2.879,2.437,.107,BOG),(3.124,2.918,2.466,.123,EDGE),
                      (3.207,2.961,2.513,.065,GOLD),(3.253,2.998,2.563,.076,OAK)):
        m.tablet(0,0,h,w,d,k,t,.017)
    for s in SIDES:
        for t in SIDES:
            x,y=s*1.313,t*1.087
            m.turn(x,y,0,[(0,.144),(.076,.146),(.089,.109),(.223,.114),(.51,.121),
                       (.626,.156),(.679,.153),(.769,.102),(.802,.118),
                       (.864,.077),(2.657,.071),(2.742,.123),(2.79,.081),
                       (2.934,.151),(3.134,.144)],OAK,12,.113)
            for j in range(4):
                a=pi*j/2.
                m.tube([(x+.075*cos(a+11*i/25.),y+.075*sin(a+11*i/25.),.86+1.814*i/25)
                        for i in range(26)],.022,EDGE,5)
            for h,r in ((.611,.155),(.774,.119),(2.73,.117),(2.953,.158)):
                m.turn(x,y,h,[(0,r),(.018,r+.007),(.04,r)],GOLD,10)
            seat.finial(m,x,y,3.313,.528)
            curtain(m,x,t*1.139,s,t,colour,s<0)
        for a in (0,pi/2):
            with place(m,0,0,angle=a):
                width=1.388 if not a else 1.174
                inset=1.175 if not a else 1.391
                # Braid and pendants follow the same gathered edge, including
                # the alternating depth of each fold across the footboard.
                def shape(u,v,q):
                    hems=tau*7*u
                    hem=2.623+.138*cos(hems)+.014*cos(17*u+s)
                    pleat=2*hems+.65*sin(22*u+.56*s)+.51*v
                    depth=.033*cos(pleat)+.011*sin(2*pleat)+.017*sin(hems+.77*v)
                    return width*(2*u-1),(inset+depth+q*.006)*s,hem+v*(3.074-hem)
                # Settle the scallops between the tacks before binding
                # their individual points to the pendant silk cords.
                shape=draped(shape,112,9,lambda u,v:v==1 and int(112*u)%4==0,
                             slack=.023,drop=.038,wind=(0,.33*s,0))
                panel(m,112,9,shape,lambda i,j:seat.WEFT if j in (1,7) else colour,seat.PURPLE)
                m.tube([shape(i/112,0,0) for i in range(113)],.008,TRIM,5,axis=(0,1,0))
                for k in range(7):
                    silk_tassel(m,*shape((k+.5)/7,0,0),1+.061*cos(k*7+s),colour,k+s)
    # Headboard and the black sun embroidered in the tester.
    with place(m,1.266,0,.461,pi,.911):
        audience.panelled(m,2.305,1.361,3)
    m.tablet(1.301,0,1.489,.114,2.12,1.551,BOG)
    # A padded hanging under the tester. Pull the silk back along the
    # quilting lines and seat the embroidery in the unquilted centre.
    def hanging(u,v,s):
        y,z=(u-.5)*2.086,1.554+1.456*v
        bias=sin(pi*(5*u+4*v))*sin(pi*(5*u-4*v))
        pad=min(1.,max(0.,(abs(y)-.39)*6))
        seam=pad*(1-abs(bias)**.56)
        depth=.024-.018*seam+.002*sin(41*y+5*z)*pad
        return 1.25-.5*(1+s)*(depth+.006),y,z
    panel(m,60,40,hanging,lambda i,j:colour,seat.PURPLE)
    for s in SIDES:
        for offset in (.82,.86):
            m.tube([hanging(.5+s*offset/2,j/40,1) for j in range(41)],
                   .006,seat.WEFT,5)
    with place(m,1.224,0,2.064,scale=.492):
        seat.sun(m,True)
    for i in range(6):
        x=(i-2.5)*.43
        m.rosette(-1.352,x*.732,.395,.081,4,BRASS,.181,16)
    # One broad double mattress with a separately piped hem.
    def ticking_shape(u,v,s):
        a,b=2*u-1,2*v-1
        edge=max(0.,(1-a**20)*(1-b**16))
        wrinkle=.013*sin(24*a+2*b)*b**6+.008*cos(22*b+a*5)*a**4
        return a*1.218*(1-.046*b**8),b*1.013*(1-.059*a**8),.657+s*(.026+.136*edge**.31)+wrinkle
    panel(m,36,30,ticking_shape,lambda i,j:IVORY,TRIM)
    for s in SIDES:
        m.tube([ticking_shape(i/36,(s+1)*.5,0) for i in range(37)],.009,HEMP,5,axis=(0,0,1))
        with place(m,.757+.01*s,s*.438,angle=s*rng.uniform(.02,.071)):
            down_pillow(m,s)
    # Bend the padded cover round the end and side rails. Carry the
    # thickness round the turn so the two skins never meet at the hem.
    def cover(u,v,s):
        a=2*v-1.
        f=max(0.,(abs(a)-.70)/.30)
        k=max(0.,(.19-u)/.19)
        side=1 if a>0 else -1
        foot=pi*.5*min(1.,k/.58)
        flank=pi*.5*min(1.,f/.54)
        x=-1.131+1.595*max(0.,(u-.19)/.81)-.158*sin(foot)
        y=min(1.,abs(a)/.70)*.939+.152*sin(flank)
        turn=.901+.019*cos(5*a)+.012*sin(14*a)
        ridge=.087*exp(-((u-turn)/.048)**2)
        ridge+=.017*cos(10*a+8*u)+.011*sin(19*a-7*u+sin(12*u))
        # Tension folds leading down from the two corners.
        flute=21*a+1.6*sin(8*a)-2*k+.49*sin(13*u)
        gather=31*u+1.8*sin(13*u+side)+2*f
        pleat=.027*cos(flute)+.01*sin(2*flute)
        wrinkle=.035*sin(gather)+.009*cos(gather*2)
        rise=.891+ridge+.012*s+.011*sin(flute)*cos(gather)
        rise+=.012*sin(26*u-13*a)*sin(7*u+8*a)
        x+=.034*u**7*sin(12*a)-sin(foot)*(.012*s+pleat)
        y+=sin(flank)*(.012*s+wrinkle)
        h=rise-.158*(1-cos(foot))-.152*(1-cos(flank))
        h-=.402*max(0.,k-.58)+.434*max(0.,f-.54)-.183*f*k
        h+=.03*k*sin(11*a)+.016*f*sin(20*u)
        y*=side
        return x,y,h
    def dye(i,j):
        b=min(j,71-j)
        if i>57:return IVORY
        if i in (3,55) or b==3:return seat.WEFT
        if i<7 or b<7:return seat.PURPLE
        return colour
    # Leave the fold by the pillows turned back. A soft contact layer
    # separates the wool from the mattress as the two drops pull on it.
    def tick(u,v):
        x,y,_=cover(u,v,0)
        if abs(x)>1.22 or abs(y)>1.015:return .26
        return ticking_shape(.5+x/2.436,.5+y/2.026,1)[2]+.019
    cover=draped(cover,64,72,lambda u,v:.12<v<.88 and .88<u<.914,
                 floor=tick,slack=.012,drop=.041)
    panel(m,64,72,cover,dye,seat.PURPLE)
    for i in (2,6,7,54,58,62):
        m.tube([cover(i/64,j/72,1) for j in range(73)],.005,
               HEMP if i==62 else TRIM,5,axis=(1,0,0))
    for j in (2,6,66,70):
        m.tube([cover(i/64,j/72,1) for i in range(64)],.005,TRIM,5,axis=(0,1,0))
    # A rolled linen edge is softer and less regular than the gold braid.
    m.tube([cover(1,j/72,0) for j in range(73)],.016,IVORY,7)
    # A heavy travelling plaid sits askew on the guest bed. The lord's
    # throw has a double braid and a line of linked silk lozenges.
    lord=colour==RED
    def backing(u,v):
        along=.266+.314*u+(.027 if lord else .061)*(v-.5)+.015*sin(9*v)
        return cover(along,v,1)
    def throw(u,v,s):
        x,y,z=backing(u,v)
        fall=max(0.,(abs(2*v-1)-.70)/.30)
        turn=pi*.5*min(1.,fall/.54)
        crease=.42+.19*cos(7*v)+.053*sin(18*v)
        depth=.044+.012*s+.044*exp(-((u-crease)/.081)**2)
        depth+=.012*sin(13*u-11*v)+.009*cos(26*u+15*v)
        return x,y+(1 if v>.5 else -1)*depth*sin(turn),z+depth*cos(turn)-.039*fall
    def weave(i,j):
        a,b=min(i,31-i),min(j,71-j)
        if b in (1,4,6) or a in (1,3):return HEMP if b<6 else seat.WEFT
        if b<3 or a<2:return seat.PURPLE
        if lord:return seat.PURPLE
        if i%8==3 or j%9==0:return HEMP
        if i%8<3 and j%9<4:return seat.PURPLE
        return BLUE if i%8<3 or j%9<4 else MOSS
    # Simulate the plaid against the already settled blanket. Where it
    # falls past the edge the fringes can hang below the coverlet.
    throw=draped(throw,32,72,lambda u,v:.32<v<.68 and .48<u<.54,
                 floor=lambda u,v:backing(u,v)[2]+.022 if .15<=v<=.85 else .31,
                 slack=.021,drop=.034)
    panel(m,32,72,throw,weave,seat.PURPLE)
    for i in (0,4,28,32):
        m.tube([throw(i/32,j/72,0 if i in (0,32) else 1) for j in range(73)],
               .013 if i in (0,32) else .005,seat.WEFT if i in (0,32) else TRIM,6)
    if lord:
        # Follow the actual mesh between knots rather than the idealised
        # crease, which can be several millimetres above the triangulation.
        border=sampler([[throw(i/32,j/72,1) for i in range(33)] for j in range(73)])
        for j in range(16,57,10):
            for r in (2,5):
                line=[]
                for a,b in ((1,0),(0,1),(-1,0),(0,-1)):
                    for n in range(2*r):
                        i=16+a*(2*r-n)-b*n
                        k=j+.5*(a*n+b*(2*r-n))
                        x,y,z=border(i/32,k/72)
                        line.append((x,y,z+.003))
                m.tube(line,.0055 if r==5 else .007,TRIM if r==5 else seat.WEFT,5,True,(0,0,1))
    for side in (0,1):
        for i in range(30):
            if rng.random()<.116:continue
            x,y,z=throw((i+.5)/30,side,0)
            m.tube([(x,y,z+.004),(x-.002,y,z-.041),(x+rng.uniform(-.019,.021),y-.008,z-rng.uniform(.078,.154))],
                   [.012,.009,.004],HEMP,5)


def cabinet(m):
    """Wardrobe. One open leaf exposes the guises of an itinerant court."""
    for h,w,d,k,tint in ((0,.894,2.421,.197,BOG),(.185,.913,2.46,.081,EDGE),
                         (2.205,.891,2.43,.211,OAK),(2.41,.958,2.523,.107,BOG)):
        m.tablet(0,0,h,w,d,k,tint)
    m.tablet(-.337,0,.203,.079,2.303,2.137,BOG)
    for y in (-1.119,0,1.119):
        m.tablet(0,y,.214,.788,.086,2.188,OAK)
        m.turn(.376,y,.252,[(0,.08),(.143,.088),(.253,.061),(1.78,.054),
               (1.848,.091),(2.,.097)],EDGE,8,.136)
    with place(m,.309,.569,.266,scale=.86):
        audience.panelled(m,1.162,2.292,2)
    m.rosette(.678,.268,1.247,.079,0,GOLD,.192,20)
    m.tube([(0,-1.149,2.002),(0,0,2.002)],.033,BRASS,8)
    for j,tint in enumerate((BLUE,TRIM,RED,seat.PURPLE)):
        y=-.949+.25*j
        m.tube([(.064*cos(t),y,2.+.064*sin(t)) for t in circle(10)],.014,GOLD,5,True,(0,1,0))
        def velvet(u,v,s):
            t=u*2.-1.
            fall=.411+.079*j
            pleat=.049*sin(16*u+1.7*v+j)+.017*cos(27*u+4*v)
            z=fall+v*(1.944-fall)+.041*cos(14*u+j)*(1-v)**4
            return .303*t*(1-.88*v**8),y+pleat*(1-v**11)+.009*s,z
        velvet=draped(velvet,16,17,lambda u,v:v==1,
                      slack=.016,drop=.066,floor=.314)
        panel(m,16,17,velvet,lambda i,k:TRIM if k==1 else tint,tint)
    for i in range(7):
        m.rosette(.46,(i-3)*.299,2.314,.075,4,BRASS,.163,16)
    # A punched belt has been slung around the centre stile. Three
    # unequal keys hang from the end above the cupboard sill.
    def strap(u,v,s):
        return .482+.021*sin(9*v)+s*.007,.081+.071*u-.217*v,.851+1.12*v
    panel(m,3,23,strap,lambda i,j:seat.HIDE,BUFF)
    for j in range(6):
        m.tube([(.475,.111-.026*j,.879+.118*j),(.522,.111-.026*j,.879+.118*j)],.009,BRASS,7,axis=(0,1,0))
    m.rosette(.504,.11,.782,.091,0,BRASS,.108,24)
    for i in range(3):
        y=.042+.068*i
        z=.507+.052*i
        m.rosette(.526,y,.737,.051,0,GOLD,.167,16)
        m.tube([(.526,y,.69),(.526,y,z)],.011,BRASS,7)
        for d in (.016,.045):
            m.tablet(.526,y+.018,z+d,.018,.048,.014,GOLD,.002)


def chair(m):
    """Upholstered high-backed oak chair facing -X."""
    for s in SIDES:
        for t in SIDES:
            x,y=.269*s,.27*t
            m.turn(x,y,0,[(0,.049),(.053,.05),(.082,.036),(.132,.043),
                   (.291,.031),(.348,.052),(.449,.049)],OAK,8)
            m.turn(x,y,.292,[(0,.041),(.018,.048),(.024,.047)],BRASS,8)
        m.tablet(0,.27*s,.116,.566,.042,.053,EDGE)
        m.turn(.272,.273*s,.376,[(0,.068),(.411,.049),(.491,.061),(.521,.041),
               (.922,.049),(.965,.067),(1.022,.018)],OAK,9)
        m.turn(.272,.273*s,1.342,[(0,.067),(.045,.073),(.098,.021)],BRASS,8)
    m.tablet(0,0,.375,.658,.664,.091,BOG)
    m.tablet(0,0,.45,.667,.682,.057,EDGE)
    m.tablet(.267,0,.787,.078,.523,.451,BOG)
    m.rosette(.215,0,1.054,.18,4,GOLD,.121,20)
    m.rosette(.214,0,1.054,.078,4,BRASS,.16,20)
    m.bow(.26,0,1.229,.262,.259,.055,EDGE,8)
    def shape(u,v,s):
        a,b=2*u-1,2*v-1
        f=max(0.,(1-a**6)*(1-b**8))
        return a*.29,b*.287,.549+s*(.018+.057*f)+.008*sin(11*a)*b**4
    def thread(i,j):
        if i<4 and j in (5,6,7,10):return FADED
        return seat.PILE if min(i,j,15-i,15-j)<2 else RED
    panel(m,16,16,shape,thread,TRIM)
    # Ladder stitch along a split front seam. The thread goes into the
    # cushion at both ends and stands proud only on the stitched return.
    for i in range(9):
        y=.024+i*.021
        m.tube([(-.28,y,.587),(-.295,y,.561),(-.297,y-.009,.536),(-.279,y-.009,.515)],
               .0031,HEMP,4,axis=(0,1,0))
    for s in SIDES:
        for i in range(6):
            seat.stud(m,.319*s,(i-2.5)*.091,.42,.014,BRASS)


def hearth(m):
    # Use the hall masons' jambs and ironwork at domestic scale. A separate
    # flue climbs above the narrowed gather and through the bedchamber roof.
    with place(m,-22.09,0,scale=.46):
        feast.inglenook(m,Random(755))
    m.tablet(-.43,0,3.864,.72,2.035,3.716,SLATE,.041)
    for j in range(11):
        for s in SIDES:
            m.tablet(-.81,.505*s,3.881+j*.334,.083,.996,.317,SLATE if j%5==0 else LIME)
    with place(m,-1.43,0,2.91,scale=.46):
        seat.crest(m)


def lamp(m):
    """Eight drip trays suspended from a chained bronze wheel."""
    rng=Random(2717)
    m.turn(0,0,3.24,[(0,.038),(.25,.183),(.383,.108),(.456,.194),(.586,.152),
           (1.054,.056),(1.093,.1),(1.418,.075),(1.49,.113),(1.633,.064)],BRASS,12,.157)
    m.tube([(0,0,4.802),(0,0,7.486)],.039,IRON,7)
    for h,r in ((3.566,.729),(3.697,.731),(3.752,.714)):
        m.tube([(r*cos(t),r*sin(t),h) for t in circle(28)],.028,GOLD,6,True,(0,0,1))
    for j,t in enumerate(circle(8)):
        with place(m,0,0,angle=t):
            m.tube([(0,.081,3.61),(0,.424,3.573),(0,.691,3.675),
                    (0,.828,3.601),(0,.889,3.786)],.033,BRASS,7)
            m.turn(0,.889,3.743,[(0,.046),(.04,.104),(.081,.121),(.092,.103)],GOLD,9)
            rites.candle(m,0,.889,3.831,.049,rng.uniform(.163,.357),rng,j!=2,True)
            if j%2:
                m.tube([(0,.696,3.694),(0,.468,4.157),(0,.074,4.746)],.02,IRON,6)


def bath(m):
    """An oval stave bath, copper hoops and rumpled linen under a jug."""
    rng=Random(5421)
    for i in range(36):
        m.loft([[(r*1.223*cos(a),r*.746*sin(a),z) for r,z in
                 ((.803,.083),(.943,.744),(.954,.756),(.991,.751),(1.,.729),(.87,.019))]
                for a in ((i+.009)*tau/36,(i+.991)*tau/36)],rng.choice(WOOD[1:]))
    for h,r in ((.13,.896),(.554,.973),(.695,.996)):
        m.loft([[(1.223*q*cos(a),.746*q*sin(a),z) for q,z in
                 ((r-.023,h-.04),(r+.004,h-.04),(r+.019,h+.04),(r-.014,h+.04))]
                for a in circle(36)],BRASS,True)
    # Cool, dark surface with a capillary ridge against the staves.
    def level(x,y):
        r=sqrt((x+.314)**2+(y-.16)**2)
        edge=(x/1.104)**2+(y/.67)**2
        return .536+.004*sin(46*r)*exp(-2*r)+.0019*cos(26*y+11*x)+.011*edge**14
    def water(u,v,s):
        a,b=2*u-1,2*v-1
        x,y=1.108*a*sqrt(1-.5*b*b),.674*b*sqrt(1-.5*a*a)
        return x,y,level(x,y) if s>0 else .483
    panel(m,49,33,water,lambda i,j:"69_28_42_41","69_31_47_46")
    for i in range(36):
        a=i*tau/36
        for h in (.132,.699):
            x,y=1.222*cos(a),.746*sin(a)
            r=.893 if h<.2 else .991
            m.tube([(x*r,y*r,h),(x*(r+.033),y*(r+.033),h)],
                   [.018,.011],IRON,6,axis=(0,0,1))
    m.tablet(.59,0,.757,.391,1.509,.071,EDGE)
    with place(m,.59,0,.828,pi/2):
        rub(m,.37,0,0,rng,.252,.172,14)
    stains(m,.591,-.203,.829,.095,SPLIT,rng)
    # A comb with two broken teeth lies beside the ewer.
    with place(m,.62,-.413,.828,-.247):
        m.tablet(0,.049,0,.227,.025,.024,BUFF,.006)
        for i in range(19):
            if i in (5,16):continue
            m.tube([(.011*(i-9),.048,.011),(.011*(i-9),-.064,.009)],
                   [.005,.002],BUFF,5,axis=(0,0,1))
    with place(m,.571,.131,.829,angle=.28):
        feast.ewer(m,feast.CELADON,GOLD)
    # Fold a towel across the curved lip. The inner tail just grazes the
    # water and the longer, outer drop rests against the copper hoop.
    def towel(u,v,s):
        t=v*2-1
        x=-.437+.654*u+.013*sin(13*v+2*u)
        r=sqrt(1-(x/1.223)**2)
        turn=max(-1.,min(1.,t/.326))*pi*.5
        pleat=.013*cos(26*u+4*v)+.011*sin(18*u+2*v)
        y=.684*r+(.101*r+.006*s)*sin(turn)+pleat*abs(t)
        drop=max(0.,abs(t)-.326)*(.713 if t>0 else .224)
        z=.706+(.082+.006*s)*cos(turn)-drop+pleat+.024*t*t*sin(13*u)
        return x,y,z
    towel=draped(towel,26,22,lambda u,v:abs(v-.5)<.14,
                 floor=lambda u,v:.535 if v<.5 else .117,slack=.022,drop=.037)
    panel(m,26,22,towel,lambda i,j:BLUE if j in (2,19) else IVORY,IVORY)
    for j in (0,1):
        m.tube([towel(i/26,j,0) for i in range(27)],.007,HEMP,5,axis=(0,1,0))
    for j in range(24):
        a=rng.random()*tau
        d=rng.uniform(.106,.62)
        x,y=d*cos(a)-.219,d*.763*sin(a)
        with place(m,x,y,level(x,y)+.001,a,rng.uniform(.69,1.11)):
            def petal(u,v,s):
                t=2*v-1
                return .079*u,.039*t*(.231+.781*sin(2.568*u)),.011*t*t+.002*s+.006*u
            panel(m,5,4,petal,lambda i,k:RED if j%4 else SEAL,seat.PURPLE)


def shelf(m):
    """Manuscript press. A brass rod keeps the chained folios in place."""
    rng=Random(775)
    m.tablet(-.221,0,.067,.069,2.327,2.576,BOG)
    for y in (-1.141,1.141):
        m.tablet(.016,y,.05,.538,.085,2.556,OAK)
        m.turn(.277,y,.132,[(0,.081),(.157,.095),(.218,.051),(2.218,.05),
               (2.304,.088),(2.445,.073)],EDGE,7,.126)
    for j in range(6):
        h=.124+.486*j
        m.tablet(0,0,h-.072,.557,2.335,.074,OAK)
        m.tablet(.268,0,h-.046,.078,2.386,.054,EDGE)
        if j==5:break
        with place(m,.279,0,h+.008,pi/2):
            rub(m,0,0,0,Random(201+j),1.,.021,18)
        y=-1.087
        while y<1.02:
            w=min(1.095-y,rng.uniform(.075,.131))
            tall=rng.uniform(.252,.387)
            x=rng.uniform(.166,.269)
            dye=rng.choice(HIDE)
            if y<.661 and rng.random()<.122:
                # A space left by the missing volume or a tied packet of charters.
                if rng.random()<.54:
                    for a in range(3):
                        with place(m,.041,y+.151,h+.061*a,rng.uniform(-.081,.074)):
                            m.tablet(0,0,0,.326,.242,.059,PAPER)
                            m.tablet(0,0,.052,.347,.264,.013,dye,.006)
                y+=.355
                continue
            y+=w*.5
            m.tablet(x-.138,y,h,.251,w-.01,tall-.016,PAPER,.005)
            for t in SIDES:
                m.tablet(x-.139,y+t*(w*.5-.006),h,.278,.009,tall,dye,.003)
            m.loft([[(x+w*r*cos(t),y+w*r*sin(t),h+z) for t in circle(8)]
                    for r,z in ((.409,.003),(.48,.014),(.48,tall-.01),(.433,tall))],dye)
            for u in (.14,.29,.81):
                m.tablet(x+.328*w,y,h+tall*u,.034,.848*w,.009,BRASS,.002)
            if rng.random()<.39:
                m.tablet(x+.473*w,y,h+.484*tall,.01,w*.581,.071,TRIM,.003)
            if int(77*y+j)%5==0:
                # Loose marker tabs on well-used bindings.
                m.loft([[(u,v,z) for v,z in ((p,q),(p+.014,q),(p+.014,q+.003),(p,q+.003))]
                        for u,p,q in ((x-.052,y,h+tall-.008),(x+.058,y+.012,h+tall+.005),
                                      (x+.069,y+.017,h+tall-.091),(x+.088,y+.009,h+tall-.138))],
                       RED if j%2 else HEMP)
            y+=w*.5+.007
        if j in (1,3):
            m.tube([(.3,-1.161,h+.072),(.3,1.161,h+.072)],.019,BRASS,7)
            for u in (-.744,.403):
                for n in range(13):
                    y=u+.024*n
                    z=h+.069-.163*sin(pi*n/12.)
                    slope=.032*cos(pi*n/12.)
                    m.tube([(.309+(.025 if n%2 else 0)*sin(t),
                             y+.021*cos(t),z-slope*cos(t)+(.013 if n%2==0 else 0)*sin(t))
                            for t in circle(9)],.005,IRON,4,True,axis=(0,0,1) if n%2 else (1,0,0))
    m.tablet(.019,0,2.55,.638,2.513,.127,EDGE)
    m.tablet(.012,0,2.651,.694,2.584,.091,BOG)


def table(m,width=2.744,depth=1.231):
    """Carved feet and a pegged stretcher below a three-board top."""
    for s in SIDES:
        x=(width*.5-.277)*s
        m.tablet(x,0,.073,.155,depth-.124,.093,OAK)
        m.tablet(x,0,.65,.133,depth-.163,.112,BOG)
        for t in SIDES:
            y=(depth*.5-.169)*t
            m.turn(x,y,0,[(0,.113),(.062,.122),(.114,.093),(.156,.107),
                   (.266,.061),(.367,.087),(.427,.071),(.554,.057),(.66,.111),(.752,.119)],EDGE,10,.108)
            m.turn(x,y,.341,[(0,.094),(.022,.089),(.036,.094)],BRASS,10)
        m.tablet(0,(depth*.5-.106)*s,.606,width-.376,.11,.138,BOG)
        for i in range(9):
            with place(m,(i-4)*(width-.551)/9,(depth*.5-.046)*s,.676,s*pi/2):
                m.rosette(.003,0,0,.056,4,BRASS,.198,16)
    m.tablet(0,0,.129,width-.203,.076,.093,EDGE)
    m.tablet(0,0,.727,width-.095,depth-.019,.058,EDGE)
    for j in range(3):
        m.tablet(0,(j-1)*depth/3,.772,width,depth/3-.003,.078,WOOD[j+1],.009)
    rng=Random(int(113*width))
    for side in SIDES:
        rub(m,0,side*(depth/2-.065),.8504,rng,width*.43,.044,24)
        # A pegged repair across a split at the end of one plank.
        with place(m,side*(width/2-.188),side*depth*.281,.8505,0 if side>0 else pi):
            m.tube([(-.219,-.027,0),(-.064,-.011,0),(.052,.004,0),(.186,.013,-.001)],
                   [.0008,.003,.004,.007],SPLIT,4,axis=(0,0,1))
            for t in SIDES:
                m.loft([[(-w,y,z),(w,y,z),(w,y,z+.005),(-w,y,z+.005)]
                        for w,y,z in ((.017,0,-.003),(.041,.072*t,-.003))],BOG)
                m.turn(0,.043*t,.001,[(0,.009),(.002,.007)],BUFF,7)


def supper(m):
    rng=Random(4792)
    table(m)
    # A narrow cloth under the fruit, sewn in different widths of linen.
    # The hanging corners and broken fringe are visible across the room.
    def cloth(u,v,s):
        a=2*v-1
        edge=max(0.,(abs(a)*22-14)/8)
        side=1 if a>0 else -1
        x=(u-.5)*.754+.028*sin(4*v)
        turn=min(1.,edge/.25)*pi*.5
        y=side*(min(abs(a)*22/14,1.)*.606+(.061+s*.004)*sin(turn))
        y+=side*edge*(.022*sin(23*u+edge)+.01*cos(13*u-3*a))
        z=.801+(.053+.004*s)*cos(turn)-.554*max(0.,edge-.25)+.036*edge**3*sin(9*u+4*a)
        return x,y,z
    def stripe(i,j):
        b=min(j,43-j)
        if b in (1,4,5,7) or i in (1,18):return BLUE
        if b==3 or i in (3,16):return seat.WEFT
        return "36_178_156_117"
    cloth=draped(cloth,20,44,lambda u,v:.154<=v<=.846,
                 slack=.027,drop=.045)
    panel(m,20,44,cloth,stripe,HEMP)
    for v in (0,1):
        for i in range(37):
            if i%13==9:continue
            x,y,z=cloth(i/37,v,0)
            m.tube([(x,y,z+.006),(x,y,z-.026),(x+.01*sin(i),y,z-.084+.023*sin(i*14))],
                   [.007,.005,.003],HEMP,4)
    with place(m,-.143,.38,.85,angle=-.128):
        feast.ewer(m,feast.CELADON,GOLD)
    with place(m,.01,-.071,.85,scale=1.071):
        feast.orchard(m,rng)
    with place(m,.446,.267,.85,angle=1.38,scale=.72):
        feast.loaf(m,rng)
    for s in SIDES:
        with place(m,.964*s,0,.851,angle=pi*.5*s):
            feast.dish(m,feast.GLAZE,feast.PEWTER,1.144)
            with place(m,-.247,-.091):
                feast.goblet(m,rng,GILT)
            with place(m,.232,-.117):
                feast.spoon(m)
            with place(m,0,.217):
                feast.folded_linen(m)
    for x in (.624,-.61):
        with place(m,0,-.368):
            feast.pricket(m,x,rng)
    stains(m,.658,.056,.851,.057,seat.PURPLE,rng)
    stains(m,-1.176,.244,.851,.048,BOG,rng)
    for _ in range(29):
        x,y=rng.uniform(.577,.813),rng.uniform(.205,.412)
        r=rng.uniform(.003,.012)
        m.turn(x,y,.85,[(0,r),(r*1.07,r*.55)],rng.choice([HEMP,BUFF]),5)


def purse(m):
    """A drawstring bag. Its leather puckers where the cord bites."""
    profile=((0,.107,.063),(.041,.137,.083),(.126,.115,.083),
             (.188,.058,.04),(.217,.051,.038),(.264,.094,.058),(.284,.107,.071))
    m.loft([[(a*cos(t)+.017*cos(9*t)*cos(t),b*sin(t)+.015*cos(9*t)*sin(t),
              h+.018*sin(3*t)*h/.284)
             for t in circle(36)] for h,a,b in profile],HIDE[2])
    for j in range(2):
        m.tube([(.076*cos(t),.055*sin(t),.19+.017*j+.011*sin(t*3)) for t in circle(24)],
               .009,seat.CORD,5,True,axis=(0,0,1))
    for t in SIDES:
        m.tube([(.072,0,.204),(.111,t*.02,.18),(.122,t*.042,.104),
                (.154,t*.082,.061),(.148,t*.104,.011)],.006,TRIM,6)
        m.turn(.149,t*.104,.005,[(0,.011),(.008,.018),(.024,.012)],BRASS,6)


def chess(m):
    """The ivory king stands alone. The missing men are arranged in a row."""
    table(m)
    m.tablet(0,0,.85,1.033,1.033,.057,BOG,.021)
    m.tablet(0,0,.899,.978,.978,.012,BRASS,.005)
    for i in range(8):
        for j in range(8):
            m.tablet((i-3.5)*.114,(j-3.5)*.114,.907,.113,.113,.016,
                     rites.IVORY if (i+j)%2 else seat.JET,.003)
    def man(x,y,z,dye,kind):
        r=.04 if kind else .031
        h=(.075,.098,.117,.159)[kind]
        m.turn(x,y,z,[(0,r),(.011,r*1.074),(.019,.782*r),(h*.472,.428*r),
               (h*.724,.791*r),(.781*h,.539*r),(.811*h,.713*r),(.972*h,.698*r),
               (h,r*.422)],dye,9,.068)
        if kind==3:
            m.tablet(x,y,z+h,.011,.011,.041,GOLD,.003)
            m.tablet(x,y,z+h+.025,.012,.04,.008,GOLD,.003)
        elif kind:
            for t in circle(5):
                m.turn(x+r*.54*cos(t),y+r*.54*sin(t),z+h-.006,
                       [(0,.008),(.016,.006),(.027,.003)],dye,5)
    man(.285,.057,.923,rites.IVORY,3)
    for i in range(8):
        man(.629,(i-3.5)*.093,.851,rites.IVORY,0)
        man(-.755,(i-3.5)*.093,.851,seat.JET,0)
    for x,y,c in ((-2,1,3),(-2,-3,1),(0,3,1),(3,2,2),(1,1,0),(2,-1,0),(0,-3,0)):
        man(.114*x+.057,.114*y+.057,.923,seat.JET,c)
    rng=Random(3572)
    with place(m,-.988,-.281,.85):
        feast.goblet(m,rng,GOLD)
    with place(m,0,.336):
        feast.pricket(m,1.112,rng)
    with place(m,.969,-.288,.85,-.64):
        purse(m)
    for j in range(6):
        x=.944+.122*cos(j*1.75)+.039*j
        y=-.093+.061*sin(j*1.43)
        m.turn(x,y,.85,[(0,.027),(.006,.029),(.008,.025)],GOLD,11)
    stains(m,-1.102,-.193,.851,.059,seat.PURPLE,rng)
    stains(m,-1.069,-.219,.851,.057,SPLIT,rng)


def docket(m,rng,black):
    # The same mark recurs on the petitions and on a dark bound volume.
    wax=seat.JET if black else SEAL
    m.loft([[(x,y,z+.008*(y/.204)**8+.004*cos(x*31.+y*5.))
             for y,z in ((-.204,0.),(.204,0.),(.204,.009),(-.204,.009))]
            for x in (i*.024 for i in range(-12,13))],PAPER)
    for j in range(12):
        x=-.136+j*.027
        y=-.158
        while y<.11:
            n=rng.randint(3,10)
            length=min(.159-y,.011*n)
            path=[(x+rng.uniform(-.004,.008),y+length*i/n,.018+.004*cos(x*31+(y+length*i/n)*5))
                  for i in range(n+1)]
            m.tube(path,.0024,INK if j!=11 else SEAL,4,axis=(0,0,1))
            y+=length+rng.uniform(.008,.023)
    m.tablet(.206,-.124,.013,.049,.036,.006,SEAL,.002)
    m.tube([(.226,-.091,.02),(.22,.128,.019)],.002,GOLD,4,axis=(0,0,1))
    for s in SIDES:
        m.tube([(-.174,.061,.018),(-.242,.086,.019),
               (-.291,.078+s*.034,.015)],.009,RED,5,axis=(0,0,1))
    m.turn(-.229,.078,.015,[(0,.044),(.009,.05),(.015,.044),(.013,.037)],wax,14,.079)
    with place(m,-.229,.078,.032):
        m.tube([(.031*cos(t),.031*sin(t),0.) for t in circle(15)],
               .003,BRASS,4,True,(0,0,1))
        m.tube([(.022*cos(t)*cos(3*t),.022*sin(t)*cos(3*t),0.) for t in circle(15)],
               .003,GOLD,4,True,(0,0,1))


def ledger(m):
    """Ink follows the bowed page. Several entries have been struck out."""
    rng=Random(26031)
    def height(y):
        y=abs(y)
        if y<.077:return .073+.023*(y-.012)/.065
        if y<.207:return .096-.002*(y-.077)/.13
        return .094-.022*(y-.207)/.137
    for s in SIDES:
        m.tablet(0,.192*s,0,.52,.383,.021,BOG,.006)
        for t in SIDES:
            m.tablet(t*.22,.337*s,.018,.081,.084,.018,GOLD,.004)
        for i in range(4):
            path=[(.012,height(.012)),(.077,height(.077)),(.207,height(.207)),(.344,height(.344))]
            m.loft([[(x,y*s,h-.013*i) for y,h in path]+
                    [(x,y*s,h-.013*i-.012) for y,h in reversed(path)]
                    for x in (-.237,.237)],PAPER if i else "63_193_163_109")
        for j in range(18):
            x=.18-.021*j
            y=.118 if j<4 else .057
            while y<.257:
                r=min(.296,y+rng.uniform(.022,.069))
                pts=[]
                for k in range(8):
                    v=y+(r-y)*k/7
                    pts.append((x+rng.uniform(-.004,.006),v*s,height(v)+.0009))
                m.tube(pts,.0018,INK if j%6 else SEAL,4,axis=(0,0,1))
                y=r+rng.uniform(.007,.013)
            if s>0 and j in (4,6,7,9,12):
                m.tube([(x+.004*sin(44*v),v,height(v)+.002) for v in (.05,.077,.119,.156,.207,.261,.299)],
                       [.002,.004,.005,.003,.004,.003,.0015],SEAL,5,axis=(0,0,1))
        for t in (.036,.317):
            m.tube([(-.214,t*s,height(t)+.001),(.213,t*s,height(t)+.001)],.0016,SEAL,4,axis=(0,0,1))
        m.tablet(.147,.082*s,.093,.078,.047,.006,SEAL,.003)
        m.tube([(.177,.081*s,.103),(.122,.085*s,.103)],.006,GOLD,5,axis=(0,0,1))
    m.tube([(.219,0,.091),(-.108,0,.089),(-.232,.012,.077),(-.281,.032,.007)],
           .009,RED,5,axis=(0,1,0))


def writing(m,black=False):
    rng=Random(471 if black else 89)
    table(m)
    for i in range(4):
        with place(m,-.887,.196,.851+.054*i,angle=rng.uniform(-.156,.144)):
            m.tablet(0,0,0,.428,.374,.038,PAPER,.005)
            m.tablet(-.014,0,.037,.478,.397,.016,HIDE[i],.005)
            m.tablet(-.238,0,-.003,.023,.39,.057,HIDE[i],.008)
            for s in SIDES:
                m.tablet(-.09,s*.174,.049,.154,.026,.006,BRASS,.002)
    if black:
        with place(m,.007,-.031,.85,1.722,1.27):
            ledger(m)
        with place(m,.809,-.162,.863,1.973):
            docket(m,rng,True)
        # The last book has a chain running over the edge to the stretcher.
        for j in range(28):
            y=-.374-j*.024
            z=.974-.11*min(1.,j/4.)
            if j>10:y,z=-.624-.056*sin(pi*(j-10)/18),.864-.026*(j-10)
            if j>10:
                path=[(-.162+.015*cos(a),y+(.012 if j%2 else 0)*cos(a),z+.023*sin(a)) for a in circle(9)]
            else:
                path=[(-.162+.012*cos(a),y+.022*sin(a),z+.021*cos(a)*(j%2)) for a in circle(9)]
            m.tube(path,.004,BRASS if j%2 else IRON,4,True,
                   axis=(0,1,0) if j>10 else (0,0,1))
        m.tube([(-.162,-.64,.406),(-.162,-.638,.594),(-.162,-.545,.671)],.015,IRON,7)
    else:
        for i in range(4):
            with place(m,rng.uniform(-.14,.146),rng.uniform(-.2,.17),.85+.021*i,
                       angle=1.251+rng.uniform(-.236,.338)):
                docket(m,rng,False)
        for j in range(7):
            for i in range(rng.randrange(1,7)):
                x=.794+rng.uniform(-.136,.122) if not i else x
                y=-.153+rng.uniform(-.19,.157) if not i else y
                m.turn(x,y,.85+.009*i,[(0,.039),(.005,.043),(.008,.041)],GOLD,10)
        with place(m,.682,.256,.851,-.61):
            purse(m)
    # An ink tide mark and the silver ferrule of a turned seal stamp.
    stains(m,-.604,-.232,.8505,.068,INK,rng)
    for _ in range(15):
        r=rng.uniform(.002,.013)
        m.turn(rng.uniform(-.79,-.512),rng.uniform(-.447,-.318),.8502,[(0,r),(.0018,.78*r)],INK,6)
    m.turn(-.993,-.242,.85,[(0,.045),(.018,.041),(.029,.024),(.073,.021),
           (.093,.036),(.131,.042),(.156,.031),(.167,.009)],EDGE,12)
    m.turn(-.993,-.242,.85,[(0,.046),(.012,.048),(.025,.041),(.034,.027)],GOLD,12)
    # Horn inkwell and a cut goose quill.
    m.turn(-.573,-.266,.851,[(0,.062),(.081,.061),(.117,.048),
          (.121,.059),(.137,.053),(.135,.034),(.119,.036)],INK,10)
    m.tube([(-.571,-.268,.961),(-.639,-.278,1.172),(-.832,-.304,1.46)],
           [.006,.009,.003],IVORY,5,axis=(0,1,0))
    for i in range(31):
        t=i/30.
        for s in SIDES:
            x=-.639-t*.193
            z=1.172+t*.288
            d=.004+.06*sin(pi*t)**.7
            m.tube([(x,-.278-t*.026,z),(x-.031,-.282+s*d-t*.026,z+.046)],
                   [.007,.003],IVORY,4,axis=(0,1,0))
    with place(m,0,.309):
        feast.pricket(m,1.064,rng)


def font(m):
    rng=Random(252)
    table(m,1.681,.811)
    with place(m,0,0,.851,scale=1.71):
        feast.dish(m,feast.CELADON,GILT)
    with place(m,-.509,.037,.851,angle=2.99):
        feast.ewer(m,feast.CELADON,GILT)
    with place(m,.436,-.088,.851,angle=.275):
        feast.folded_linen(m)
    for j in range(3):
        rites.candle(m,.495+.121*j,.246,.85,.043,rng.uniform(.113,.28),rng,j!=1,True)
    stains(m,-.472,-.042,.851,.106,SPLIT,rng)
    # A burnished bronze hand mirror laid face-up beside the basin.
    with place(m,.534,-.297,.851,.093):
        m.turn(0,0,0,[(0,.085),(.013,.091),(.022,.091),(.025,.081)],BRASS,16)
        m.turn(0,0,.023,[(0,.078),(.004,.076)],feast.PEWTER,16)
        m.tube([(-.077,0,.011),(-.112,0,.011),(-.228,0,.01)],
               [.021,.012,.018],GOLD,7,axis=(0,0,1))


def memorial(m):
    """A small ewer of drooping white blooms, with petals on the altar."""
    rng=Random(2205)
    m.turn(0,0,0,[(0,.087),(.028,.109),(.073,.089),(.154,.139),(.231,.127),
           (.308,.061),(.388,.053),(.411,.076),(.422,.076),(.424,.054),(.379,.041)],feast.GLAZE,19)
    m.turn(0,0,.299,[(0,.067),(.023,.066),(.031,.061)],GILT,14)
    leaf="36_78_83_53"
    for j in range(7):
        a=j*2.411
        r=.041+.031*j
        h=.874-r*1.048+rng.uniform(-.048,.046)
        with place(m,0,0,angle=a):
            m.tube([(.01,0,.39),(.063,0,.498),(.8*r,0,h+.025),(r,0,h)],.006,leaf,5,axis=(0,1,0))
            m.loft([[(x,y,z),(x,0,z-.005),(x,-y,z),(x,0,z+.009)]
                    for x,y,z in ((.05,.006,.495),(.147,.04,.562),(.266,.005,.536))],leaf)
            with place(m,r,0,h):
                for t in circle(6):
                    with place(m,0,0,angle=t):
                        m.loft([[(x,y,z),(x,0,z-.008),(x,-y,z),(x,0,z+.005)]
                                for x,y,z in ((.009,.007,0),(.039,.028,.038),(.069,.011,.013))],
                               IVORY if j!=6 else HEMP)
                m.turn(0,0,0,[(0,.021),(.022,.024),(.032,.012)],TRIM,7)
    for _ in range(11):
        a,r=rng.random()*tau,rng.uniform(.148,.312)
        m.turn(r*cos(a),r*sin(a),0,[(0,.019),(.006,.014)],HEMP,5)


def altar(m):
    rites.altar(m)
    with place(m,.499,0,1.16):
        rites.processional_cross(m,1.656)
    with place(m,-.271,-.918,1.161):
        memorial(m)
    # Old offerings have pooled and hardened over the lip of the altar.
    rng=Random(662)
    for sign in SIDES:
        for _ in range(24):
            y=sign*rng.uniform(1.399,2.354)
            x=rng.uniform(-.726,-.311)
            r=rng.uniform(.031,.087)
            m.turn(x,y,1.158,[(0,r),(.011,r*.81),(.016,r*.29)],rites.WAX,8,.086)
            if x-r<-.705:
                m.tube([(x,y,1.168),(-.747,y,1.155),(-.746,y+.011,1.084),
                        (-.746,y+.022,rng.uniform(1.038,1.067))],[.017,.013,.009,.004],rites.WAX,6,axis=(0,1,0))
    # A string of prayer beads spilling across the old book.
    for i in range(40):
        t=i*tau/40
        m.turn(-.324+.141*cos(t),-.105+.293*sin(t),1.269,
               [(0,.009),(.015,.017),(.032,.009)],GOLD if i%5==0 else seat.GARNET,7)


def build():
    kit={}
    for name,author in (
            ("Tile",tile),("Wall",wall),("Gate",gate),("Beam",beam),("Window",window),
            ("Hart",hart),("Bed",lambda m:bed(m,RED)),("Blue",lambda m:bed(m,BLUE)),
            ("Fire",hearth),("Shelf",shelf),("Cabinet",cabinet),("Chair",chair),
            ("Coffer",kist),("Supper",supper),("Chess",chess),("Seal",writing),
            ("Record",lambda m:writing(m,True)),("Font",font),("Altar",altar),
            ("Pew",rites.pew),("Bath",bath),("Lamp",lamp),("Rug",rug)):
        m=Carving()
        author(m)
        key='ValePrivy'+name
        kit[key]=[m.finish(key)]
    return kit
