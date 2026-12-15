"""The Moon inn, facing local +X. Keep emissive glazing and candles in Unreal."""
from math import atan2, cos, hypot, pi, sin, sqrt
from random import Random
from mathutils import Vector as V
from Keep import Carving, ASH, CAP, SHADE, HOLLOW, IRON, BRASS, circle, pointed

OAK = "20_114_83_58"
WALNUT = "20_86_61_43"
GILT = "1_194_141_76"
LEAD = "1_42_40_39"
PEWTER = "1_178_171_155"
WAX = "24_248_216_165"


def door(m):
    y0,z0=2.4,1.81
    # Split door of arched vertical boards, riveted with scrolling strap hinges.
    m.tablet(.344,y0,-.05,.84,2.27,.166,ASH,.04)
    m.tablet(.227,y0,.103,.57,1.94,.099,CAP)
    for s in (-1,1):
        def top(r):
            return z0+sqrt(.833**2-(r+.083)**2)
        for i in range(6):
            a,b=.004+i*.124,.123+i*.124
            m.loft([[(x,y0+s*r,z) for r,z in
                     [(a,.19),(b,.19),(b,top(b)),(a,top(a))]] for x in (.0,.113)],
                   OAK if i%3 else "20_104_73_49")
        for k,z in enumerate((.49,1.42,1.86)):
            m.tablet(.135,y0+s*.427,z,.054,.656,.075,LEAD)
            m.turn(.16,y0+s*.708,z-.071,[(0,.044),(.201,.044)],IRON,8)
            for q in (-1,1):
                curve=[(.161,y0+s*(.419-.119*sin(t)),z+.035+q*.121*(1-cos(t)))
                       for t in (0,.52,1.1,1.65,2.2,2.85,3.46,4.12,4.75,5.42)]
                m.tube(curve,[.026,.024,.023,.022,.021,.019,.017,.016,.02,.028],IRON)
            for v in (.119,.325,.524,.664):
                m.tube([(.157,y0+s*v,z+.039),(.184,y0+s*v,z+.039)],[.024,.012],BRASS,6,False,(0,1,0))
        m.tablet(.145,y0+s*.14,.984,.063,.137,.27,LEAD)
        m.rosette(.212,y0+s*.14,1.063,.069,0,BRASS,.19,18)
        m.tube([(.145,y0+s*.14,1.14),(.228,y0+s*.14,1.14)],[.043,.027],GILT,8,False,(0,1,0))

        # Recessed ashlar voussoirs bracket three graduated mouldings.
        m.tablet(.12,y0+s*.963,-.05,.34,.46,1.87,SHADE)
        for i in range(14):
            def corner(u,r,h,x):
                w,z=pointed(r,h,u)
                return (x,y0+s*w,z+z0)
            m.loft([[corner(u,r,h,x) for r,h,x in
                     ((.72,.82,-.04),(.72,.82,.243),(1.21,1.523,.243),(1.21,1.523,-.04))]
                    for u in ((i+.012)/14,(i+.988)/14)], ASH if i%2 else SHADE)
        for j in range(3):
            x,r=.24+.056*j,.777+.178*j
            m.turn(x,y0+s*r,0,[(0,.106),(.29,.111),(.353,.079),(.384,.084),(.439,.066),
                   (1.56,.066),(1.59,.083),(1.63,.076),(1.75,.109),(1.81,.118)],CAP if j%2 else ASH,12,.08)
        for z in (.109,1.74):
            m.tablet(.268,y0+s*.964,z,.448,.588,.102,CAP)
        for i in range(9):
            y,h=pointed(1.174,1.498,(i+.53)/10)
            m.tube([(.335,y0+s*(y+.123*sin(t)),z0+h+.108*(1.-cos(t)))
                    for t in (0,.46,.88,1.38,1.85,2.3,2.79)],[.04,.036,.032,.022,.03,.061,.027],ASH)
    for x,r,h,d,mat in ((.24,.769,.893,.057,CAP),(.296,.902,1.06,.087,ASH),
                        (.339,1.053,1.33,.052,SHADE),(.361,1.166,1.493,.069,CAP)):
        m.bow(x,y0,z0,r,h,d,mat,18,8)
    m.turn(.34,y0,3.249,[(0,.072),(.131,.12),(.19,.071),(.24,.083),(.44,.012)],CAP,8)


def framed(m,a,b,low,high,lights):
    # Build in the plane of each light, including the two angled oriel returns.
    origin=V((*a,low))
    w=V((*b,low))-origin
    length=w.length
    u=w.normalized()
    n=V((u.y,-u.x,0))
    def rail(d,z,depth,height,mat):
        m.loft([[origin+u*y+n*x+V((0,0,h)) for x,h in
                ((d-depth,z),(d,z),(d,z+height),(d-depth,z+height))]
                for y in (-.064,length+.064)],mat)
    for j in range(lights+1):
        x,y,_=origin+w*(j/lights)
        m.turn(x,y,low-.106,[(0,.108),(.14,.106),(.207,.069),(high-low,.069),(high-low+.08,.106)],OAK,8)
    rail(.127,-.158,.251,.18,OAK)
    rail(.138,high-low-.027,.234,.135,WALNUT)
    rail(.063,(high-low)*.63,.084,.078,WALNUT)
    for s in (-1,1):
        for i in range(-8,15):
            bottom=max(0.,-i*.28)
            end=min(length,(high-low)/1.62-i*.28)
            if end-bottom<.02: continue
            path=[origin+n*.014+u*(t if s>0 else length-t)+V((0,0,1.62*(i*.28+t)))
                  for t in (bottom,end)]
            m.tube(path,.012,LEAD,4,False,n)


def bay(m):
    outline=[(0,-.29),(1.08,.47),(1.08,2.73),(0,3.49)]
    # A carved apron and oak entablature wrap around all three sides.
    for z,d,spread,mat in [(3.83,.153,.13,WALNUT),(3.978,.09,.165,OAK),(4.05,.524,.012,WALNUT),
                          (4.532,.066,.18,OAK),(6.61,.254,.04,OAK),(6.851,.153,.23,WALNUT)]:
        m.loft([[(x+spread,1.6+(y-1.6)*(1+spread*.54),h) for x,y in outline]+
                [(-.036,3.49+spread,h),(-.036,-.29-spread,h)] for h in (z,z+d)],mat)
    for j,(a,b) in enumerate(zip(outline,outline[1:])):
        framed(m,a,b,4.69,6.59,4 if j==1 else 2)
        v=V((*b,0))-V((*a,0))
        norm=V((v.y,-v.x,0)).normalized()
        for i in range(4 if j==1 else 2):
            c=V((*a,4.288))+v*((i+.5)/(4 if j==1 else 2))+norm*.055
            for r,k,mat in ((.234,0,OAK),(.203,4,"20_149_102_65"),(.065,0,BRASS)):
                m.tube([c+(V((0,0,sin(t)))+v.normalized()*cos(t))*(r*(.82+.18*cos(k*t)))
                        for t in circle(28)],.022,mat,5,True,norm)
    for y in (.44,1.1,1.78,2.88):
        m.tablet(.588,y,3.691,1.36,.213,.173,WALNUT)
        path=[(.07,y,3.039),(.31,y,3.145),(.56,y,3.344),(.772,y,3.567),(1.039,y,3.74)]
        m.tube(path,[.138,.112,.093,.125,.155],OAK,8,False,(0,1,0))
        m.turn(1.127,y,3.48,[(0,.044),(.106,.117),(.172,.091),(.221,.118)],OAK,8)
    for y in (-4.74,-.372,3.69,4.82):
        m.tablet(.033,y,3.6,.303,.255,7.4,WALNUT)
        for s in (-1,1):
            if abs(y+s*1.07)<5:
                m.tube([(.076,y,8.82),(.076,y+s*1.07,10.44)],.123,OAK,4)
    for z in (.19,3.76,6.68,10.53):
        if z<1.:
            for y,d in ((-1.94,6.12),(4.34,1.32)): m.tablet(.047,y,z,.289,d,.247,ASH)
        else: m.tablet(.058,0,z,.283,10.,.237,WALNUT)
    for low,high in ((.92,2.56),(4.69,6.59)):
        framed(m,(.025,-3.12),(.025,-1.36),low,high,3)
        m.tablet(.06,-2.24,low-.233,.502,2.184,.168,ASH)
        for y in (-3.257,-1.223):
            m.tablet(.03,y,low-.094,.256,.181,high-low+.247,CAP)


def heather(m):
    # Glazed trough with individual sprays of bell heather.
    x,y=.46,3.96
    m.turn(x,y,-.045,[(0,.182),(.098,.218),(.365,.287),(.412,.211),(.461,.203),
                     (.49,.241),(.529,.228)],"1_98_74_64",18)
    rng=Random(827)
    for a in circle(38):
        r=rng.uniform(.083,.389)
        h=.925+rng.uniform(-.12,.21)-r*.32
        def shoot(t):
            return (x+r*cos(a)*t,y+r*sin(a)*t,.469+(h-.469)*sqrt(t))
        m.tube([shoot(t) for t in (0,.16,.36,.64,1.)],[.017,.031,.019,.012,.002],"11_63_81_53",4,False,(0,0,1))
        for j in range(rng.randrange(2,5)):
            m.turn(*shoot(.581+.111*j),[(0,.012),(.023,.023),(.038,.006)],
                   "24_138_82_141" if j%2 else "24_197_127_188",4)


def chair(m,x,y,yaw):
    # Slanted back stiles and splayed turned legs. Rotate only this chair.
    first=len(m.p)
    m.tablet(0,0,.418,.434,.475,.073,OAK)
    for s in (-1,1):
        for t in (-1,1):
            m.tube([(.21*s,.234*t,0),(.193*s,.209*t,.22),(.176*s,.192*t,.443)],
                   [.022,.035,.042],WALNUT,8)
        m.tube([(-.19,s*.204,.449),(-.29,s*.204,1.081)],.032,OAK,8)
        m.turn(-.29,s*.204,1.062,[(0,.039),(.04,.047),(.084,.013)],OAK,8)
        m.tube([(.198,s*.218,.173),(-.198,s*.218,.173)],.019,OAK,6,False,(0,0,1))
    for j in range(-2,3):
        m.tube([(-.181,j*.067,.444),(-.28,j*.067,.989)],.014,OAK)
    m.tablet(-.276,0,.933,.071,.443,.101,OAK)
    for k in range(first,len(m.p)):
        a,b,z=m.p[k]
        m.p[k]=(x+a*cos(yaw)-b*sin(yaw),y+b*cos(yaw)+a*sin(yaw),z)


def supper(m):
    chair(m,-.072,.687,-1.36)
    chair(m,.284,-.716,2.14)
    m.turn(0,0,.001,[(0,.262),(.036,.276),(.079,.188),(.166,.091),(.32,.065),
                  (.394,.122),(.423,.118),(.49,.086),(.634,.122),(.702,.288)],OAK,16)
    m.turn(0,0,.689,[(0,.45),(.045,.464),(.078,.459)],WALNUT,32)
    # A wool square falling over a round table. Warp and weft follow the folds.
    grid=[j*.256+u for j in range(-2,3) for u in (-.125,-.055,-.024,-.014,.0,.037,.047,.075)]
    start=len(m.p)
    for x in grid:
        for y in grid:
            d=hypot(x,y)
            a=atan2(y,x)
            excess=max(0,d-.466)
            r=min(.471,d)+excess*(.23+.117*sin(13*a)+.141*cos(8*a))
            m.p.append((r*cos(a),r*sin(a),.774-.97*excess))
    for i in range(len(grid)-1):
        for j in range(len(grid)-1):
            k=start+i*len(grid)+j
            t,u=i%8,j%8
            code="24_104_35_45"
            if t in (1,6) or u in (1,6): code="24_53_46_59"
            if t==2 or u==2: code="24_171_122_87"
            if t==5 or u==5: code="24_46_21_30"
            m.face((k,k+1,k+1+len(grid),k+len(grid)),code)
    for s in (-1,1):
        x,y=-.064*s,.305*s
        m.turn(x,y,.774,[(0,.065),(.014,.069),(.024,.062),(.126,.059),(.137,.063),
                         (.141,.062),(.141,.056),(.104,.053)],PEWTER,16)
        m.tube([(x+.059+.044*cos(a),y,.847+.047*sin(a))
                for a in (-1.72,-1.17,-.46,.21,.84,1.36,1.79)],.009,PEWTER,6,False,(0,1,0))
    m.turn(0,0,.774,[(0,.093),(.027,.11),(.036,.062),(.065,.026),(.104,.019),
                   (.155,.033),(.166,.069),(.184,.066)],BRASS,16)
    m.turn(0,0,.956,[(0,.041),(.079,.041),(.132,.036),(.141,.026)],WAX)
    m.turn(0,0,1.09,[(0,.004),(.019,.002)],LEAD,6)


def build():
    inn, meal=Carving(),Carving()
    door(inn)
    bay(inn)
    heather(inn)
    supper(meal)
    return {"MoonInn":[inn.finish("MoonInn")], "Supper":[meal.finish("Supper")]}
