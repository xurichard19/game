"""Leaded oriel, shuttered casements and pegged joinery on High Wynd."""
from math import ceil, cos, sin
from random import Random
from mathutils import Vector as V
from Keep import pointed

ASH="32_123_121_115"
CAP="32_147_142_130"
SHADE="32_83_82_79"
OAK="33_97_83_69"
HEART="33_69_56_45"
PEG="33_125_104_80"
IRON="34_63_59_54"
WORN="34_103_95_83"
LEAD="34_52_49_46"
UP=V((0,0,1))


def shutter(m,side,low,high):
    """One narrow leaf per outer light, hung on two iron pintles."""
    rng=Random(int(low*100)+side)
    edge=-2.24+side*.88
    def y(d): return edge-side*d
    # Unequal riven boards, eased edges and rain damage at their feet.
    marks=(.021,.162,.313,.435,.584)
    for i,(a,b) in enumerate(zip(marks,marks[1:])):
        width=(b-a)*.5-.001
        mid=(a+b)*.5
        base=low+.026+rng.uniform(0,.012)
        top=high-.03-rng.uniform(0,.006)
        rings=[]
        for z,bow in ((base,-.003),(base+.031,0),((base+top)*.5,.003),(top,0)):
            bevel=rng.uniform(.004,.009)
            front=.264+bow+rng.uniform(-.002,.002)
            rings.append([(x,y(mid+d),z+rng.uniform(-.005,.005)) for x,d in (
                (.22,-width),(.22,width),(front-bevel,width),(front,width-bevel),
                (front,-width+bevel),(front-bevel,-width))])
        m.loft(rings,(OAK,"33_86_74_65","33_102_89_76","33_93_78_60")[i])
    for z in (low+.256,high-.266):
        m.tablet(.213,edge,z-.12,.096,.072,.24,IRON,.006)
        m.turn(.255,edge,z-.078,[(0,.013),(.022,.024),(.037,.024),(.043,.02),
               (.12,.02),(.129,.016),(.141,.009)],WORN,12)
        # Hammered strap, tapered between nails and rolled around the pivot.
        m.loft([[(x,y(d),z+u) for x,u in ((.261,-h),(.274,-h),(.279,0),(.274,h),(.261,h))]
                for d,h in ((0,.034),(.09,.031),(.29,.021),(.444,.013),(.49,.021),
                            (.52,.017),(.546,.005))],IRON)
        for d in (.083,.238,.375,.5):
            m.tube([(.275,y(d),z),(.284,y(d),z),(.288,y(d),z)],
                   [.012,.011,.005],WORN,7,axis=(0,1,0))


def framed(m,a,b,low,high,lights,flat=False):
    """Sweep the same window mouldings around the angled returns of the bay."""
    origin=V((*a,low))
    w=V((*b,low))-origin
    length=w.length
    u=w.normalized()
    n=V((u.y,-u.x,0))
    depth=.115 if flat else .018
    height=high-low
    transom=height*.68
    pitch=length/lights

    def p(x,y,z):
        return origin+u*y+n*(depth+x)+UP*z

    # A sloping sill with a projecting lip and a cyma just below it.
    for z,profile,mat in (
        (0,[(-.119,-.134),(.044,-.134),(.048,-.115),(.069,-.101),(.069,-.073),
            (.092,-.052),(.092,-.006),(.073,.002),(.008,.017),(-.119,.017)],OAK),
        (height,[(-.129,-.024),(.077,-.024),(.1,-.004),(.1,.063),(.119,.074),
                 (.119,.096),(-.129,.096)],HEART),
        (transom,[(-.041,-.037),(.047,-.037),(.061,-.019),(.061,.019),
                  (.047,.037),(-.041,.037)],OAK)):
        m.loft([[p(x,y,z+h) for x,h in profile] for y in (-.067,length+.067)],mat)
    # Mullions have broad shoulders where they meet the transom.
    for j in range(lights+1):
        if not flat and j==0 and a[0]>0: continue
        x,y,_=p(.008,j*pitch,0.)
        r=.077 if j in (0,lights) else .042
        m.turn(x,y,low,[(0,r*1.3),(.074,r*1.3),(.09,r),(.119,r*1.16),(.136,r),
               (transom-.096,r),(transom-.059,r*1.26),(transom+.044,r*1.26),
               (transom+.084,r*.83),(height,r*.83)],OAK,12, .09)

    # Thin square lead cames. Clip continuous diagonals at all four rails.
    spacing=pitch/3
    slope=1.47
    for s in (-1,1):
        for i in range(-3*lights+1,ceil(height/(spacing*slope))):
            y0=max(0.,-i*spacing)
            y1=min(length,height/slope-i*spacing)
            if y1-y0<.012: continue
            path=[p(.002*s,y if s>0 else length-y,slope*(i*spacing+y)) for y in (y0,y1)]
            m.tube(path,.0085 if flat else .011,LEAD,4,axis=n)
    for j in range(lights):
        mid=pitch*(j+.5)
        for s in (-1,1):
            path=[]
            for i in range(11):
                l,h=pointed(.48*pitch,height-transom-.042,i/10.)
                path.append(p(.027,mid+s*l,transom+.018+h))
            m.tube(path,.022,OAK,7,axis=n)


def catch(m,y,z):
    """Blackened escutcheon, rivet heads and a worn iron pull."""
    m.tablet(.176,y,z-.124,.035,.062,.248,LEAD,.007)
    for h in (-.093,.093):
        m.tube([(.188,y,z+h),(.201,y,z+h),(.204,y,z+h)],[.014,.014,.007],WORN,10,axis=(0,1,0))
    m.tube([(.19,y,z),(.213,y,z),(.221,y,z),(.247,y,z)],
           [.029,.026,.014,.013],IRON,12,axis=(0,1,0))
    m.tube([(.236,y,z),(.245,y-.028,z+.015),(.247,y-.066,z+.028),
            (.243,y-.104,z+.029),(.23,y-.153,z+.021),(.223,y-.173,z+.009),
            (.222,y-.185,z-.011),(.223,y-.186,z-.028)],
           [.014,.011,.009,.01,.012,.019,.016,.004],WORN,10)


def lancets(m,low,high):
    shutter(m,-1,low,high)
    if low>1: shutter(m,1,low,high)
    framed(m,(0,-3.12),(0,-1.36),low,high,3,True)
    if low<1:
        catch(m,-2.24+1.76/6,low+.702)
    for x,z,d,span,h,mat in ((.106,-.256,.407,2.21,.096,SHADE),(.117,-.183,.466,2.31,.074,ASH),
                             (.107,-.129,.493,2.34,.047,CAP)):
        m.tablet(x,-2.24,low+z,d,span,h,mat,.012)
    for s in (-1,1):
        # Close the reveal between the leadwork and the recessed glazing.
        m.tablet(.046,-2.24+s*.89,low,.11,.119,high-low,HEART,.007)
        y=-2.24+s*1.032
        m.tablet(.054,y,low-.093,.25,.184,high-low+.236,ASH)
        m.turn(.188,y,low-.11,[(0,.10),(.081,.096),(.098,.076),(.155,.075),(.17,.062),
               (high-low+.104,.062),(high-low+.145,.084),(high-low+.201,.103)],CAP,16,.08)
    # Stepped stone drip course, returned at each side of the reveal.
    for z,w,h,mat in ((.09,.328,.13,SHADE),(.205,.392,.068,ASH),(.265,.491,.048,CAP)):
        m.tablet(.121,-2.24,high+z,w,2.37,h,mat,.01)


def apron(m,a,b,count):
    """Each oak panel is pinned to the rails, following the three bay faces."""
    u=V((*b,0))-V((*a,0))
    n=V((u.y,-u.x,0)).normalized()
    horiz=u.normalized()
    def p(x,y,z):
        return V((*a,z))+n*x+u*y
    panels=count*3
    for j in range(panels):
        left=(j+.011)/panels
        right=(j+.989)/panels
        mark=(j+.5)/panels
        face=.065-.004*(j%3)
        m.loft([[p(x,y,z) for x,y in ((.012,left),(.012,right),
                 (face-.01,right),(face,right-.06/panels),
                 (face,left+.06/panels),(face-.01,left))]
                for z in (4.042,4.542)],OAK if j%4 else HEART)
        for z in (4.118,4.464):
            m.tube([p(x,mark,z) for x in (face-.005,face+.007,face+.011)],
                   [.018,.016,.013],PEG,7,axis=horiz)


def brackets(m):
    """Pegged hammer beams with swept braces below the oriel."""
    for y in (.44,1.10,1.69,2.81):
        m.tablet(.588,y,3.691,1.36,.213,.173,HEART)
        lift=.381 if y>1.5 else 0.
        def brace(t):
            return V((.044+1.014*t,y,3.012+lift+(.736-lift)*t**1.49))
        # Cut longitudinal chamfers into both edges of each knee.
        rings=[]
        for i in range(12):
            t=i/11
            d=.086+.062*(2*t-1)**4
            rings.append([brace(t)+V((0,q,z)) for q,z in
                        ((-.07,-d),(.07,-d),(.089,.019-d),(.089,d-.019),
                         (.07,d),(-.07,d),(-.089,d-.019),(-.089,.019-d))])
        m.loft(rings,OAK)
        for s in (-1,1):
            for t in (.174,.849):
                m.tube([brace(t)+V((0,s*b,.011)) for b in (.082,.102,.111)],
                       [.035,.03,.016],IRON,8,axis=(1,0,0))
        # End grain sealed with a square cap and a single through-peg.
        m.tablet(1.25,y,3.663,.071,.233,.206,OAK,.015)
        m.tube([(x,y,3.76) for x in (1.28,1.301,1.306)],[.037,.034,.027],PEG,8,axis=(0,1,0))


def counting_room(m):
    """The narrow counting room added above the wash bench. Its end light
    faces the door, and the wall plate bears on three curved oak knees."""
    rng=Random(13179)
    first=len(m.p)
    tar="33_54_43_36"
    patch=("33_69_55_47","33_83_71_61","33_99_81_66",HEART)
    # A recessed, closed shell behind both leaded lights. The three-sided
    # boarded apron overhangs the floor and protects its end grain.
    m.tablet(.456,-2.24,3.863,1.08,2.612,3.075,tar,.028)
    for j in range(13):
        y=-3.558+j*.219
        m.tablet(.577,y,3.803,1.25,.214,.084,rng.choice(patch),.011)
    for z,w,span,h,mat in ((3.863,1.247,2.999,.239,tar),(4.063,1.294,3.069,.079,OAK),
                          (4.461,1.259,2.994,.122,HEART),(6.603,1.281,3.039,.182,tar),
                          (6.776,1.33,3.104,.103,OAK)):
        m.tablet(.568,-2.24,z,w,span,h,mat,.017)
    for y in (-3.603,-2.14,-.911):
        m.tablet(.571,y,3.575,1.398,.208,.269,HEART,.024)
        m.tablet(.148,y,2.947,.222,.223,.747,tar,.019)
        m.tablet(.154,y,2.868,.337,.313,.174,SHADE,.027)
        rings=[]
        for i in range(10):
            t=i/9
            h=3.014+.687*(1-(1-t)**2.24)
            shoulder=.094+.061*(2*t-1)**4
            rings.append([(.113+t*.997,y+u,h+v) for u,v in
                ((-.113,-shoulder+.033),(-.081,-shoulder),(.081,-shoulder),(.113,-shoulder+.033),
                 (.113,shoulder-.026),(.09,shoulder),(-.09,shoulder),(-.113,shoulder-.026))])
        m.loft(rings,OAK)
        for x,z in ((.226,3.193),(.925,3.654)):
            m.tube([(x,y+v,z) for v in (-.128,.126)],.033,PEG,9)
        m.tablet(1.152,y,3.548,.113,.248,.33,IRON,.013)
        m.tube([(1.142,y,3.691),(1.294,y,3.691)],.058,WORN,8,axis=(0,1,0))
    # The front is carried by a pair of pegged corner posts. Short boards
    # follow both exposed returns, overlapping the split ends of the apron.
    for s in (-1,1):
        y=-2.24+s*1.385
        m.tablet(1.111,y,4.073,.225,.182,2.593,tar,.016)
        m.tablet(.172,y,4.052,.183,.167,2.626,HEART)
        for j in range(6):
            x=.27+j*.134
            m.tablet(x,y,4.077,.129,.098,.426,rng.choice(patch),.011)
            if s<0:
                m.tablet(x,y,4.497,.13,.096,2.163,rng.choice(patch),.009)
        for z in (4.182,4.509,6.489):
            m.tablet(1.108,y,z,.257,.219,.081,IRON,.006)
            m.tube([(1.111,y,z+.04),(1.111,y+s*.136,z+.04)],.022,WORN,8)
    for i in range(16):
        y=-3.47+.164*i
        m.tablet(1.094,y,4.099,.108,.159,.391,rng.choice(patch),.009)
        if i in (0,1,14,15):
            m.tablet(1.089,y,4.506,.114,.158,2.117,rng.choice(patch),.012)
    # Narrow side glazing, set back from the mullions by a palm's breadth.
    framed(m,(1.083,-.806),(.151,-.806),4.63,6.534,2)
    m.tablet(.609,-.871,4.571,.932,.035,2.003,"42_51_48_41",.004)
    framed(m,(1.112,-3.307),(1.112,-1.173),4.626,6.528,3)
    m.tablet(1.032,-2.24,4.567,.042,2.163,2.007,"42_37_42_47",.004)
    # A repair over one broken light, with an unpaired board and bent strap.
    for i in range(5):
        y=-3.255+i*.131
        m.tablet(1.213,y,4.631,.081,.127,1.177+rng.uniform(-.041,.023),rng.choice(patch),.006)
    for z in (4.789,5.62):
        m.tablet(1.261,-2.973,z,.034,.771,.069,IRON,.007)
        for y in (-3.246,-2.691):
            m.tube([(1.218,y,z+.034),(1.292,y,z+.034)],.017,WORN,7,axis=(0,1,0))

    # Folded lead over a shallow pitch, with a rolled drip and standing seams.
    section=[(.023,7.179),(1.29,6.916),(1.333,6.904),(1.335,6.821),
             (1.303,6.798),(1.278,6.869),(.023,7.113)]
    m.loft([[(x,y,z) for x,z in section] for y in (-3.808,-.672)],LEAD)
    for j in range(6):
        y=-3.762+j*.608
        m.tube([(.083,y,7.165),(1.293,y,6.922),(1.326,y,6.88)],.023,IRON,7,axis=(0,1,0))
    # Settle the entire projected corner as one piece, including lead and glass.
    m.p[first:]=[(x+.016*sin(2.01*z+y)*x,y+.022*x*sin(2.13*z),
                  z-.065*x-.049*x*cos(y+2.24)) for x,y,z in m.p[first:]]


def bay(m):
    outline=[(0,-.29),(1.08,.47),(1.08,2.73),(0,3.49)]
    for y in (-4.74,-.372,3.69,4.82):
        m.tablet(.036,y,3.59,.305,.251,3.56,HEART)
    for y,d in ((-1.94,6.12),(4.34,1.32)):
        m.tablet(.047,y,.19,.289,d,.247,ASH)
        m.tablet(.058,y,.396,.306,d,.053,CAP,.009)
    for z in (3.76,6.68):
        m.tablet(.058,0,z,.283,10.,.237,HEART)
        m.tablet(.192,0,z+.026,.047,10.,.043,OAK,.008)
    lancets(m,.92,2.56)
    counting_room(m)
    brackets(m)
    # Each course follows all three facets, keeping the mitres closed.
    def course(mat,profile):
        m.loft([[(x+d,1.6+(y-1.6)*(1+d*.535),z) for x,y in outline]+
                [(-.036,3.49+d,z),(-.036,-.29-d,z)] for z,d in profile],mat)
    course(HEART,[(3.834,.084),(3.871,.119),(3.943,.117),(3.969,.151),(3.995,.15)])
    course(OAK,[(3.983,.163),(4.013,.18),(4.041,.16),(4.052,.09)])
    course(HEART,[(4.041,.036),(4.066,.024),(4.511,.024),(4.549,.068)])
    course(OAK,[(4.528,.087),(4.548,.182),(4.584,.17),(4.6,.11)])
    course(OAK,[(6.611,.125),(6.679,.125),(6.704,.088),(6.786,.089),(6.834,.183)])
    course(HEART,[(6.822,.189),(6.86,.194),(6.919,.253),(6.983,.253),(7.019,.121)])
    for i,(a,b) in enumerate(zip(outline,outline[1:])):
        count=4 if i==1 else 2
        apron(m,a,b,count)
        framed(m,a,b,4.69,6.59,count)
