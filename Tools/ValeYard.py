"""St Orra's churchyard. X is north and Y east, in metres from the burial ground centre."""
from math import cos, pi, sin
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import BASE, COPPER, GREY, IRON, STONE, TRIM, WALL, hood, place
from ValeStreet import bond, dressed, whinstone


def fleck(m,rng,x,y,z,r):
    """Scalloped colonies in hollows on the shaded face of the stone."""
    color=rng.choice(("32_93_92_64","32_78_82_59","32_109_115_89"))
    edge=[(r*rng.uniform(.55,1.)*cos(a),r*rng.uniform(.44,.94)*sin(a)) for a in circle(9)]
    sign=1. if x>0 else -1.
    m.loft([[(x+sign*t,y+u*w,z+v*w) for u,v in edge] for t,w in ((-.007,1.),(.002,.84))],
           color)


def marker(m,rng):
    """An older wheel cross or an irregular hewn slab with weathered shoulders."""
    stone=whinstone(rng,32,rng.randint(86,134))
    first=len(m.p)
    tall=rng.uniform(.792,1.487)
    r=rng.uniform(.302,.436)
    depth=rng.uniform(.089,.145)
    kind=rng.randrange(8)
    if kind==0:
        # The thin ring joins all four arms of the taller cross.
        tall+=.141
        m.tablet(0,0,-.211,.303,.591,.533,stone,.063)
        m.tablet(0,0,.246,.215,.244,tall-.191,stone,.025)
        m.tablet(0,0,tall-.488,.205,.866,.202,stone,.031)
        m.tube([(0,.268*cos(a),tall-.389+.268*sin(a)) for a in circle(29)],
               .052,stone,7,True)
        m.rosette(.106,0,tall-.389,.087,4,GREY,.197,20)
    else:
        if kind==1:
            crown=[(-1.,-.21),(-.34,-.12),(-.125,-.19),(.12,.026),(.57,.03),
                   (.816,-.064),(1.,-.12)]
        elif kind<=3:
            crown=[(-1.,-.291),(-.779,-.195),(-.438,-.132),(0.,0.),(.438,-.132),
                   (.779,-.195),(1.,-.291)]
        else:
            crown=[(-cos(a*pi/17.),-.329*(1.-sin(a*pi/17.))) for a in range(18)]
        outline=[(-.935*r,-.283)]
        outline.extend((y*r+rng.uniform(-.011,.011),tall+h+rng.uniform(-.015,.015))
                       for y,h in crown)
        outline.append((r*.956,-.28))
        rings=[]
        for x,k in ((-depth,.876),(-depth+.009,.959),(-depth+.026,1.),
                    (depth-.025,1.),(depth-.008,.961),(depth,.899)):
            rings.append([(x,y*k,tall*.5+(h-tall*.5)*(.964+.036*k)-.243*(1-k))
                          for y,h in outline])
        m.loft(rings,stone)
        if kind in (2,4,5):
            m.tablet(depth,0,tall-.549,.036,.061,.349,stone,.012)
            m.tablet(depth+.002,0,tall-.361,.043,.239,.061,stone,.012)
        elif kind==7:
            m.rosette(depth,0,tall-.302,.133,4,BASE,.112,21)
            m.rosette(depth,0,tall-.302,.157,0,stone,.089,24)
        for i in range(rng.randint(2,5)):
            fleck(m,rng,depth,rng.choice((-.67,.67))*r,rng.uniform(.136,tall-.382),
                  rng.uniform(.021,.062))
        patches=Random(int(tall*317))
        for i in range(patches.randint(3,6)):
            fleck(m,patches,-depth,patches.uniform(-.58,.58)*r,patches.uniform(.103,tall-.365),
                  patches.uniform(.029,.078))
        if kind in (3,6):
            m.tablet(-depth,0,tall-.56,.041,.063,.346,stone,.013)
            m.tablet(-depth-.005,0,tall-.36,.043,.235,.067,stone,.012)
        if kind==5:
            m.rosette(-depth,0,tall-.33,.169,4,GREY,.103,31)
        if rng.random()<.41:
            m.tablet(0,0,-.093,depth*2.+.181,r*2.26,.303,BASE,.032)
            m.tablet(0,0,.157,depth*2.+.219,r*2.419,.092,stone,.024)

    # Rotate in the soil, so badges and chips follow the same lean.
    ax=rng.uniform(-.096,.112)
    ay=rng.uniform(-.132,.131)
    if kind==1:
        ay*=1.47
    for i in range(first,len(m.p)):
        x,y,z=m.p[i]
        m.p[i]=(x*cos(ax)+z*sin(ax),y*cos(ay)+z*sin(ay),
                z*cos(ax)*cos(ay)-x*sin(ax)-y*sin(ay))
    if rng.random()<.52:
        # A few long, almost buried grave covers, flush with the ground.
        a,b=rng.uniform(1.32,1.97),r*rng.uniform(1.09,1.31)
        dressed(m,rng,(.118,a,-b,b),[(-.137,0.,0.),(.031,.003,.003),
                (.061,.032,.021)],whinstone(rng,43,94),
                lambda x,y,z:(x,y,z-.041*x/a),cuts=2,wear=.007)


def tomb(m):
    """A table tomb under a heavy rain-worn cap. Blind arcade on all four faces."""
    rng=Random(301)
    m.tablet(0,0,-.368,3.51,1.857,.549,BASE,.058)
    m.tablet(0,0,.156,3.231,1.713,.134,GREY,.031)
    m.tablet(0,0,.202,3.076,1.491,.851,"32_75_80_79",.052)
    m.tablet(0,0,.991,3.296,1.693,.172,GREY,.044)
    for angle in circle(4):
        n=6 if abs(sin(angle))>.5 else 3
        width=2.853 if n==6 else 1.337
        x=.746 if n==6 else 1.539
        pitch=width/n
        with place(m,0,0,angle=angle):
            for i in range(n+1):
                y=i*pitch-width*.5
                m.turn(x+.012,y,.278,[(0,.067),(.059,.059),(.074,.047),
                       (.378,.037),(.402,.062),(.447,.077)],STONE,9)
                if i<n:
                    m.bow(x+.021,y+pitch*.5,.681,pitch*.497,.304,.034,TRIM,8)
                    m.rosette(x+.019,y+pitch*.5,.733,.096,3,GREY,.144,19)
            for i in range(10):
                fleck(m,rng,x,rng.uniform(-.458,.458)*width,rng.uniform(.324,.503),
                      rng.uniform(.023,.073))
    dressed(m,rng,(-1.688,1.688,-.903,.903),
            [(1.118,.032,.032),(1.159,0.,0.),(1.271,.009,.011),
             (1.324,.067,.064),(1.341,.123,.138)],
            "43_123_122_114",lambda x,y,z:(x,y,z),cuts=7,wear=.012)
    # Low-relief foliated shaft on the lid, inlaid with oxidised copper.
    m.tablet(.146,0,1.332,2.519,.112,.057,STONE)
    m.tablet(-.662,0,1.332,.114,1.194,.057,STONE)
    for x,y in ((-.662,.591),(-.662,-.591),(-1.129,0.),(1.377,0.)):
        m.turn(x,y,1.331,[(0,.128),(.036,.126),(.063,.078)],STONE,11)
    for r,w,mat in ((.313,.026,COPPER),(.398,.039,STONE)):
        m.tube([(-.662+r*cos(t),r*sin(t),1.351) for t in circle(41)],w,mat,7,True,(0,0,1))
    m.turn(-.662,0,1.371,[(0,.143),(.036,.169),(.052,.162),(.077,.099)],COPPER,13)


def burials(m):
    # Matching grid in the estate collision survey. Keep both aisles continuous.
    rng=Random(4704)
    for x in range(-9,19,3):
        for y in range(-12,14,5):
            if 0<=x<=6 and -2<=y<=3:
                continue
            with place(m,x+rng.uniform(-.117,.119),y+rng.uniform(-.119,.095),
                       rng.uniform(-.067,.045),pi/2+rng.uniform(-.162,.144)):
                marker(m,rng)
    with place(m,3.,.5,angle=pi/2):
        tomb(m)


def curb(m,rng,length):
    """X follows the boundary. A weathered iron grille is set into the coping."""
    m.tablet(length*.5,0,-1.616,length,.429,2.059,WALL,.014)
    for a,b in bond(rng,0.,length,round(length/.832),.243):
        dressed(m,rng,(a+.004,b-.004,-.264,.264),
                [(.417,.01,.014),(.449,0.,0.),(.561,.012,.003),(.595,.022,.023)],
                whinstone(rng,43,106),lambda x,y,z:(x,y,z-.197*y*y),wear=.008)
    spans=round(length/4.1)
    for j in range(spans):
        a=j*length/spans
        b=(j+1)*length/spans
        drift=rng.uniform(-.055,.012)
        if j:
            post(m,a,0)
        for z in (.697,1.361):
            m.tube([(a,0,z),((a+b)*.5,0,z+drift),(b,0,z)],.038,IRON,6,axis=(0,1,0))
        count=round((b-a)/.268)
        for k in range(1,count):
            x=a+(b-a)*k/count
            h=(1.-abs(1.-2*k/count))*drift
            high=1.547+h
            lean=rng.uniform(-.022,.022)
            if rng.random()<.054:
                lean*=4.9
            # A shallow twist in the flattened tip catches the oblique light.
            rings=[]
            for level,w,d,t in ((.537,.022,.022,0.),(high-.108,.022,.022,0.),
                                (high-.043,.053,.028,.35),(high+.105,.009,.009,.94)):
                rings.append([(x+lean*(level-.62)+p*w*cos(t)-q*d*sin(t),p*w*sin(t)+q*d*cos(t),level)
                              for p,q in ((1,1),(-1,1),(-1,-1),(1,-1))])
            m.loft(rings,IRON)


def post(m,x,y):
    m.tablet(x,y,-.736,.489,.488,2.252,WALL,.049)
    m.tablet(x,y,1.412,.605,.605,.15,GREY,.026)
    m.turn(x,y,1.543,[(0,.318),(.057,.334),(.211,.092),(.252,.061)],STONE,8)


def arch(m):
    """An open pointed arch with a pair of folded iron leaves."""
    rng=Random(735)
    start=len(m.p)
    for s in (-1,1):
        y=2.456*s
        m.tablet(0,y,-1.081,1.278,1.082,3.431,WALL,.061)
        for z in (.099,2.186):
            m.tablet(0,y,z,1.47,1.154,.198,GREY,.038)
        m.tablet(0,y,2.387,1.195,1.04,.302,STONE,.029)
        m.turn(0,y,2.619,[(0.,.598),(.158,.594),(.491,.239),(.534,.303),
                           (.612,.301),(1.642,.028)],GREY,8)
        for x in (-.579,.579):
            m.turn(x,s*2.079,-.06,[(0,.194),(.27,.194),(.329,.158),
                                  (.411,.119),(2.046,.113),(2.154,.152),(2.26,.196)],STONE,12)
        for j in range(13):
            rings=[]
            for t in ((j+.005)/13,(j+.995)/13):
                a,b=pointed(1.942,2.484,t)
                u,v=pointed(2.567,3.274,t)
                rings.append([(x,s*width,2.378+z) for x,width,z in
                              ((-.551,a,b),(.551,a,b),(.571,u,v),(-.571,u,v))])
            m.loft(rings,rng.choice((GREY,"32_112_117_111",STONE)))
        # Each leaf is held against the inside wall, leaving the full width open.
        for x in (-.398,-2.281):
            m.turn(x,1.951*s,.068,[(0,.062),(1.972,.058),(2.044,.086),
                                    (2.211,.028)],IRON,8)
        for z in (.326,1.69):
            m.tube([(-.273,1.951*s,z),(-2.306,1.951*s,z)],.049,IRON,7,axis=(0,1,0))
            m.tablet(-.669,2.121*s,z-.173,.096,.262,.361,IRON,.018)
            m.turn(-.621,1.952*s,z-.133,[(0,.059),(.036,.074),(.069,.059),
                                         (.201,.059),(.221,.073),(.274,.063)],COPPER,9)
        for i in range(1,8):
            x=-.398-i*.235
            h=1.776+.138*(1.+cos(i*pi/4))
            m.turn(x,1.951*s,.101,[(0,.029),(h,.029),(h+.062,.071),
                                    (h+.211,.006)],IRON,6)
    for x in (-.561,.561):
        hood(m,x,2.559,3.239,2.363,.139,GREY,18)
        hood(m,x,1.998,2.624,2.367,.086,TRIM,17)
        m.rosette(x,0,5.233,.208,4,GREY,.128,28)
        m.rosette(x,0,5.233,.249,0,TRIM,.109,24)
    m.turn(0,0,5.533,[(0,.306),(.17,.252),(.243,.284),(.326,.191),
                       (.49,.127),(.668,.021)],STONE,9)
    # The outer hood lines up with the incoming stones at the west boundary.
    for i in range(start,len(m.p)):
        x,y,z=m.p[i]
        m.p[i]=(x*.634 if x>0. else x,y,z)


def boundary(m):
    rng=Random(8429)
    for x in (-21.5,21.5):
        for y in (-16.5,16.5):
            post(m,x,y)
        with place(m,x,-16.5,angle=pi/2):
            curb(m,rng,33.)
    with place(m,-21.5,16.5):
        curb(m,rng,43.)
    with place(m,-21.5,-16.5):
        curb(m,rng,3.542)
    with place(m,-13.042,-16.5):
        curb(m,rng,34.542)
    with place(m,-15.5,-16.5,angle=-pi/2):
        arch(m)


def footway(m):
    """Split flags leading from the gate to the slab, gradually lost under turf."""
    rng=Random(7731)
    for start,end in bond(rng,-17.,1.26,26,.151):
        for lo,hi in bond(rng,-.989,1.,2,.199):
            if start>-12. and start<-2. and rng.random()<.192:
                continue
            level=rng.uniform(.031,.058)
            def bend(u,v,h):
                t=max(0.,min(1.,(u+15.8)/14.))
                return -15.5+3.9*t*t*(3.-2.*t)-v,u,h-.019*v*v
            dressed(m,rng,(start+.024,end-.024,lo+.016,hi-.016),
                    [(-.134,0.,0.),(level-.014,.003,.003),(level,.024,.026)],
                    whinstone(rng,43,103),bend,cuts=1,wear=.008)
    for lo,hi in bond(rng,-10.647,2.021,19,.144):
        level=rng.uniform(.024,.051)
        for left,right in bond(rng,-.46,1.319,2,.271):
            if rng.random()<.237:
                continue
            dressed(m,rng,(lo+.015,hi-.015,left+.022,right-.022),
                    [(-.126,0.,0.),(level-.019,.003,.003),(level,.021,.024)],
                    whinstone(rng,43,111),lambda x,y,z:(x,y,z-.019*(y-.4)**2),
                    cuts=1,wear=.009)


def growth(m):
    """Clusters of coarse, bent leaves in sheltered edges where scythes miss."""
    rng=Random(6922)
    hues=("37_68_79_41","37_63_73_42","37_86_92_49","37_75_83_52","37_98_89_53")
    def tuft(x,y):
        size=rng.uniform(.79,1.39)
        for j in range(rng.randint(5,10)):
            a=2.39996*j+rng.uniform(-.28,.28)
            u,v=cos(a),sin(a)
            h=size*rng.uniform(.099,.328)
            reach=size*rng.uniform(.094,.251)
            width=size*rng.uniform(.012,.053)
            rings=[]
            for d,height,k in ((.026,-.133,.26),(.213,.628,.88),(.583,1.,1.),(1.,.76,.04)):
                rings.append([(x+u*reach*d-v*b*width*k,y+v*reach*d+u*b*width*k,
                               height*h+c*width*k) for b,c in ((-1.,0.),(0.,.231),(1.,0.))])
            m.loft(rings,rng.choice(hues))
    for x in range(-9,19,3):
        for y in range(-12,14,5):
            if 0<=x<=6 and -2<=y<=3:
                continue
            for i in range(rng.randint(1,3)):
                tuft(x+rng.choice((-1,1))*rng.uniform(.316,.519),y+rng.uniform(-.231,.229))
    for i in range(34):
        x=rng.uniform(-1.,1.)
        side=rng.choice((-1,1))
        tuft(21.094*side,15.9*x)
        if side==1 or abs(x*20.+15.5)>2.947:
            tuft(20.*x,16.074*side)
    for x,y in ((2.1,1.69),(2.05,1.8),(3.957,-.984),(3.988,-.434),
                (-12.429,-16.),(-12.391,-16.195),(-18.581,-16.027)):
        tuft(x,y)


def build():
    m=Carving()
    boundary(m)
    burials(m)
    footway(m)
    growth(m)
    return {"ValeYard":[m.finish("ValeYard")]}
