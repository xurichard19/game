"""The cliff court outside Blackthorn's lower postern, local +Y toward the Crown.
All pieces share the dungeon threshold origin (27, 12, -9 in the keep).
"""
from math import sin,cos,pi,tau,exp,sqrt
from random import Random
from Keep import Carving,circle
from ValeCathedral import place
from ValeGaol import (wall,arch,fall,rushes,wet_patch,slop_pail,vertical_chain,
                      BED,WALL,BLOCK,TRIM,SLATE,RIB,SHADOW,IRON,RUST,SCALE,EDGE,
                      OAK,BRASS,FLAME,STRAW,SIDES)

ROPE="56_131_104_71"
GILT="59_146_103_49"
PITCH="33_52_41_34"
STAIN="74_63_13_8"
CRUST="74_46_16_11"
RED="73_71_6_4"
ROCK=("79_82_85_83","79_69_73_76","79_95_94_83","79_70_73_68","79_91_91_89")
FERN=("80_71_75_41","80_112_97_51","80_65_60_33")
LOAM="80_51_57_38"


def spike(m,x,y,z,r=.011):
    m.turn(x,y,z,[(-.003,r),(.003,r),(.006,.71*r)],EDGE,6)


def moss(m,rng,x,y,z,r,count):
    for i in range(count):
        t=rng.random()*tau
        a=x+r*rng.uniform(-1,1)
        b=y+r*rng.uniform(-1,1)
        k=rng.uniform(.03,.21)
        h=rng.uniform(.048,.253)
        m.tube([(a,b,z-.02),(a+.35*k*cos(t),b+.35*k*sin(t),z+h*.72),
                (a+k*cos(t),b+k*sin(t),z+h)], [.008,.012,.001],rng.choice(FERN),3,axis=(0,1,0))


def flags(m):
    rng=Random(4641)
    m.tablet(0,6.2,-.74,12.43,12.42,.69,BED)
    for j in range(23):
        d=12.4/23
        y=(j+.5)*d
        x=-6.19
        while x<6.18:
            end=x+rng.uniform(.45,1.13)
            if end>5.81:end=6.19
            z=rng.uniform(-.018,.006)
            m.tablet((end+x)*.5,y,-.139,end-x-.009,d-.011,.139+z,
                     rng.choice(('55_131_126_115','55_109_111_104','55_120_118_108','55_99_97_89')),
                     rng.uniform(.011,.033))
            x=end
    for s in SIDES:
        for x,y,l,d in ((4.61,2.44,.91,.32),(3.58,10.42,.59,.51),(1.91,2.36,.38,.26)):
            wet_patch(m,x*s,y,.003,l,d,rng)
        for i in range(16):
            x,y=(s*5.59,rng.uniform(.9,11.73)) if i<10 else (s*rng.uniform(.3,5.51),11.75)
            fall(m,x,y,.25,.23,14,rng,ROCK)
            moss(m,rng,x,y,.009,.141,17)
        for x,y in ((2.65,1.16),(2.58,4.82),(3.17,1.27),(4.,.32),(2.63,8.8)):
            fall(m,x*s,y,.27,.206,19,rng)
            rushes(m,x*s,y,.26,.185,18,rng)


def lantern(m,x,y,z):
    with place(m,x,y,z):
        for h in (-.292,.233):
            m.turn(0,0,h,[(0,.206),(.038,.25),(.064,.23),(.08,.193)],IRON,8)
        m.turn(0,0,.307,[(0,.25),(.029,.251),(.151,.089),(.19,.074)],SCALE,8)
        m.turn(0,0,.495,[(0,.051),(.055,.058),(.105,.013)],BRASS,8)
        m.turn(0,0,-.201,[(0,.119),(.31,.084),(.407,.068)],"51_254_128_37",8)
        for a in circle(8):
            with place(m,0,0,angle=a):
                m.tablet(.21,0,-.239,.025,.022,.529,IRON,.005)
                for h in (-.134,.076):
                    m.tube([(.204,.071*cos(t),h+.104*sin(t)) for t in circle(12)],.008,BRASS,5,True)
        for h in (-.15,.108):
            m.turn(0,0,h,[(0,.213),(.016,.213)],EDGE,8)


def pennant(m,x,y,top,seed):
    from KeepCloth import settle, sampler
    rng=Random(seed)
    # The lower ends are torn to uneven lengths, but their upper halves
    # still share the same warp. Simulate the bolt before cutting it.
    def cut(d,v):
        return (x+d*.84+v*v*.216,y+.024*sin(29*d+v)+.17*v*v+.083*sin(11*v+5*d)*v,top-3.54*v)
    grid=[[cut(j/16-.5,k/30) for j in range(17)] for k in range(31)]
    anchors=[[k==0 and j%4==0 for j in range(17)] for k in range(31)]
    at=sampler(settle(grid,anchors,slack=.019,drop=.096,wind=(.63,2.93,0)))
    for j in range(16):
        rings=[]
        end=rng.uniform(2.41,3.54)
        for k in range(24):
            v=k/23
            def p(t,b):
                a,h,z=at((j+t)/16,v*end/3.54)
                return a,h+b,z
            rings.append([p(0,0),p(1,0),p(1,.009),p(0,.009)])
        m.loft(rings,"56_145_99_50" if j in (1,14) else "56_108_29_27")
    m.tube([(x-.61,y,top),(x+.61,y,top)],.038,IRON,8,axis=(0,1,0))


def _paired_lights(m,rng,height,glass):
    """Twin lancets and a pierced quatrefoil, in the local +X face."""
    from Keep import pointed
    # Bring the dressings forward from the bed. The flash of colour sits
    # well behind the jambs, particularly when seen from the flags below.
    rise=1.68
    m.tablet(.094,0,-.046,.145,2.16,height+.11,SHADOW)
    m.loft([[(x,s*max(.006,y),height+z) for x,s in
             ((.036,-1),(.036,1),(.156,1),(.156,-1))]
            for y,z in (pointed(1.08,rise,i/11) for i in range(12))],SHADOW)
    arch(m,.311,1.043,rise,height,.235,.257,9)
    m.bow(.479,0,height,1.346,1.99,.092,RIB,12,7)
    m.bow(.397,0,height,1.405,2.06,.048,TRIM)
    m.rosette(.261,0,height+.953,.321,0,RIB,.162,24)
    m.rosette(.255,0,height+.953,.262,4,TRIM,.134,24)
    for s in SIDES:
        y=.497*s
        # Each light has its own came, two narrow border strips, and
        # saddle bars which disappear into the central mullion.
        m.tablet(.176,y,0,.054,.868,height-.13,glass,.006)
        m.loft([[(x,y+w*k,height-.137+h) for x,k in
                 ((.15,-1),(.15,1),(.201,1),(.201,-1))]
                for w,h in (pointed(.428,.65,j/8) for j in range(8))],glass)
        for a in (-.32,.32):
            m.tablet(.211,y+a,0,.025,.04,height-.153,SCALE,.004)
        m.bow(.298,y,height-.128,.472,.721,.066,TRIM,8)
        for j in range(1,round(height/.64)):
            m.tablet(.222,y,j*height/round(height/.64),.051,.92,.043,IRON,.008)
        for j in range(2,round(height/.68)):
            t=(j-.5)*height/round(height/.68)
            for k in SIDES:
                m.tube([(.212,y-.324,t),(.212,y,t+k*.33),(.212,y+.324,t)],
                       .014,SCALE,4)
        count=round(height/.51)
        for j in range(count):
            m.tablet(.26,s*1.175,j*height/count,.5,.313,height/count-.012,rng.choice(BLOCK))
        m.turn(.492,s*1.156,0,[(0,.171),(.26,.17),(.34,.099),(height-.23,.092),
                   (height-.13,.147),(height,.172)],RIB,8)
        m.tablet(.306,s*1.184,height-.162,.689,.662,.173,TRIM,.025)
    m.tablet(.278,0,0,.25,.121,height-.11,RIB)
    m.turn(.393,0,0,[(0,.12),(.19,.077),(height-.29,.066),(height-.112,.112)],TRIM,8)
    m.tablet(.3,0,-.37,.717,2.86,.25,SLATE,.033)
    m.tablet(.339,0,-.173,.877,3.04,.212,TRIM,.027)


def _gallery(m):
    # The royal stair climbs behind this wall from left to right. Carry
    # its actual one-in-two grade along the underside of the projecting
    # range, then run the cornice level under the upper landing.
    rng=Random(84071)
    def soffit(x):
        return 16.86+.5*min(0.,x+3.)
    def sweep(a,b,y0,y1,lower,upper,dye):
        stations=[a]+([-3.] if a < -3. < b else [])+[b]
        m.loft([[(x,y,soffit(x)+h) for y,h in
                ((y0,lower),(y1,lower),(y1,upper),(y0,upper))] for x in stations],dye)

    # Mortared ashlar backs the arcade. Keep the full six metres of
    # stair clear behind the viewing gallery and the rising corbels.
    with place(m,0,.101,angle=pi/2):
        wall(m,39.42,12.185,17.39,7142,.287)
    with place(m,0,6.68,angle=pi/2):
        wall(m,39.42,17.07,32.75,7143,.304)
    # Fill the triangular spandrel on the low end of the stair. The
    # backing follows the rake exactly beneath the stepped stone courses.
    m.loft([[(x,y,h) for y,h in ((6.37,soffit(x)),(6.69,soffit(x)),
            (6.69,17.18),(6.37,17.18))] for x in (-19.71,-3.)],BED)
    for j in range(20):
        z=17.07-j*.43
        x=-3.+2.*(z-16.86)
        while x>-19.66:
            end=max(-19.71,x-rng.uniform(.784,1.166))
            m.tablet((x+end)*.5,6.651,z-.419,x-end-.009,.167,.412,rng.choice(BLOCK))
            x=end
    sweep(-19.71,19.71,.041,6.754,-.028,.48,BED)
    for h,d,k,tint in ((-.56,6.764,.175,SLATE),(-.41,6.92,.259,RIB),
                       (-.17,7.04,.14,TRIM),(-.037,6.93,.541,BLOCK[2])):
        sweep(-19.72,19.72,6.27,d,h,h+k,tint)
    for h,d,k,tint in ((17.33,.74,.345,SLATE),(17.62,1.08,.281,RIB),
                       (17.89,1.34,.236,TRIM),(27.72,.68,.322,SLATE),
                       (28.01,.97,.254,RIB),(31.94,1.32,.44,SLATE),(32.3,1.59,.41,RIB)):
        m.tablet(0,max(6.544,6.32+d*.5),h,39.48,d,k,tint,.057)

    piers=sorted(s*(2.74+4.86*i) for s in SIDES for i in range(4))
    for x in piers:
        # A broad arch-shaped bracket bonds to the oldest pier. The
        # lower roll catches light right round the curve of its soffit.
        z=soffit(x)-.24
        reach=min(4.89,z-7.29)
        def arc(t):
            return 1.04+5.74*(1.-cos(t)),z-.49-reach*(1.-sin(t))
        profile=[arc(j*pi/24) for j in range(13)]
        m.loft([[(x+a,y,h+v) for a,v in ((-.53,0),(.53,0),(.53,z+.38-h),(-.53,z+.38-h))]
                for y,h in profile],WALL)
        for j in range(12):
            m.loft([[(x+a,y,h+v) for a,v in ((-.555,.21),(-.59,-.16),(.59,-.16),(.555,.21))]
                    for y,h in (arc(t*pi/24) for t in (j+.014,j+.986))],rng.choice(BLOCK))
        for u in (-.394,0,.394):
            m.tube([(x+u,y,h-.17) for y,h in profile],.104 if u else .146,RIB,8)
        spring=profile[0][1]
        m.tablet(x,.688,6.91,1.166,1.164,max(.47,spring-6.45),WALL,.045)
        m.tablet(x,.802,spring-.18,1.47,1.44,.354,TRIM,.04)
        # Course the older piers up into the ribbed stone brackets.
        if spring>8.3:
            count=round((spring-7.46)/.45)
            step=(spring-7.46)/count
            for row in range(count):
                dye=rng.choice((BED,WALL,"54_84_85_70",BLOCK[3],WALL))
                m.tablet(x,1.216,7.46+step*row,.946,.258,step-.01,dye,.022)
            for s in SIDES:
                m.turn(x+.508*s,1.283,7.46,[(0,.137),(spring-7.84,.116),
                        (spring-7.57,.175)],RIB,7)
            m.tablet(x,1.185,7.51,1.393,.561,.188,RIB,.029)
        # Engaged shafts run past the impost and the great hall lights.
        m.tablet(x,6.859,z-.22,1.073,1.1,32.96-z,WALL,.068)
        for u in (-.391,0,.391):
            r=.248 if not u else .162
            m.turn(x+u,7.31,z,[(0,r),(.38,r+.062),(.48,r),(31.89-z,r),
                    (32.07-z,r+.114),(32.31-z,r+.088)],RIB,8)
        for top in (17.71,21.52,25.36,28.13,32.14):
            m.tablet(x,7.18,top,1.41,1.72,.275,TRIM,.036)
        m.tablet(x,6.84,32.49,1.55,1.821,.411,RIB,.051)
    amber="57_253_142_54"
    dusk="57_65_80_96"
    for i,(a,b) in enumerate(zip(piers,piers[1:])):
        x=(a+b)*.5
        # Diagonal shadow joints break up the underside as it recedes.
        for j in range(5):
            y=1.104*j+.79
            sweep(a,b,y,y+1.09,-.124,.014,rng.choice(BLOCK))
        for j in range(2):
            u=x+(j-.5)*1.63
            sweep(u-.118,u+.118,.216,6.49,-.263,.006,RIB)
        with place(m,x,6.754,19.1,pi/2,1.12):
            _paired_lights(m,rng,5.08,amber if i in (1,4) else dusk)
        if i>=2:
            with place(m,x,.246,10.21,pi/2,.93):
                _paired_lights(m,rng,2.34,amber if i in (3,6) else dusk)
            # Long black-green stains from the two broken sill returns.
            # Wedge each streak into the ashlar so it breaks up naturally
            # at the projecting stones, exposing dry sections between.
            for s in SIDES:
                for j in range(rng.randrange(3,7)):
                    u=x+s*(1.196+rng.uniform(-.205,.186))
                    w=rng.uniform(.024,.085)
                    length=rng.uniform(.5,2.96)
                    dye=rng.choice(("54_72_76_60","54_86_85_70","54_96_100_85"))
                    m.loft([[(u+d+.029*sin(t*3.81+j),v,9.81-length*t)
                             for d,v in ((-w, .114),(w,.114),
                                         (w*(.82-.76*t),.224-.034*t),
                                         (-w*(.82-.76*t),.224-.034*t))]
                            for t in (0,.18,.44,.78,1)],dye)
        # Rubbed slate hoods below the roof drip and slit vents above.
        for u in (-.61,.61):
            m.tablet(x+u,6.774,29.046,.108,.349,1.74,SHADOW)
            for h in (28.929,30.754):
                m.tablet(x+u,6.862,h,.744,.566,.165,TRIM)


def gate(m):
    for s in SIDES:
        # Retain the cell passage behind the two layers of the postern.
        # Cover the outer bed of the cell vault below the upper stair.
        with place(m,s*10.92,.41,angle=pi/2):
            wall(m,18.3,-2.38,7.29,642+s,.47)
        with place(m,s*10.92,.103 if s<0 else .15,angle=pi/2):
            wall(m,18.3,7.28,12.19,642+s,.47)
        for i in range(4):
            x=s*(2.74+i*4.86)
            for z,w,d,h,mat in ((-1.,1.51,1.78,1.84,SLATE),(.79,1.32,1.53,.32,TRIM),
                                (1.1,1.064,1.145,6.093,WALL),(7.17,1.31,1.416,.38,TRIM),
                                (7.54,1.05,1.,min(4.71,9.31+.5*(x+3.)),WALL)):
                m.tablet(x,d*.32,z,w,d,h,mat,.044)
            for j in range(15):
                m.tablet(x,.82,1.12+j*.4,1.086,.372,.397,BLOCK[(j+i)%5],.018)
            for k in (1.36,3.74,6.93):
                m.tablet(x,.61,k,1.22,1.297,.124,SLATE,.031)
            if i<2:pennant(m,x,1.261,7.18,32+i+s)
        for z in (6.47,9.78):
            span=18.14 if z>9 and s<0 else 19.76
            m.tablet((span*.5-.02)*s,.129,z,span,.49,.236,RIB,.032)
        for j in range(4):
            x=(3.5+j*4.48)*s
            m.tablet(x,.212,7.46,.282,.14,1.83,SHADOW)
            for h in (7.4,9.27):m.tablet(x,.37,h,.64,.48,.154,RIB)
        lantern(m,2.71*s,1.33,2.47)
        m.tube([(2.71*s,.72,3.35),(2.71*s,1.33,3.35),(2.71*s,1.33,2.97)],.037,IRON,8)
        m.tablet(s*1.93,.22,-.13,.383,.64,3.18,SLATE,.055)
        for j in range(7):m.tablet(s*1.964,.41,j*.407,.42,.416,.398,BLOCK[j%5],.023)
        m.tablet(s*1.96,.353,2.67,.682,.728,.213,TRIM,.045)
    with place(m,0,.29,angle=pi/2):
        wall(m,3.81,4.535,12.22,742)
        arch(m,.08,1.779,1.939,2.721,.243,.408,11)
        arch(m,.075,1.731,1.91,2.729,.312,.135,12)
        for y in (-1.1,1.1):m.tablet(-.03,y,4.192,.305,1.44,.483,WALL)
        m.rosette(.253,0,5.566,.49,7,BRASS,.105,56)
        m.rosette(.253,0,5.566,.29,7,RIB,.17,56)
    # A shallower projecting loft on the outer face of the west range.
    first=len(m.p)
    _gallery(m)
    m.p[first:]=[(x,y if y<1.35 else 1.35+.23*(y-1.35),z)
                 for x,y,z in m.p[first:]]


def rail(m,length,count):
    rng=Random(471+count)
    for j in range(2):
        for i in range(count):
            w=length/count
            if count==14 and i in (4,5,8,9):
                if not j:m.tablet((i+.5)*w,0,-.18,w-.01,.47,.215,rng.choice(BLOCK),.02)
                continue
            m.tablet((i+.5)*w,0,j*.221-.064,w-.009,.483,.217,rng.choice(BLOCK),.029)
    for i in range(count):
        w=length/count
        if count==14 and i in (4,5,8,9):continue
        m.tablet((i+.5)*w,0,.354,w-.012,.533,.134,rng.choice((RIB,SLATE)),.027)
    for i in range(5):
        x=i*length/4
        m.tablet(x,0,.411,.457,.5,.589,WALL,.035)
        m.tablet(x,0,.946,.528,.57,.116,RIB,.026)
        m.turn(x,0,1.04,[(0,.131),(.042,.15),(.156,.056),(.204,.015)],SCALE,8)
        if i==4:continue
        n=31
        for j in range(n):
            f=(j+.5)/n
            ang=j*pi/2+.164*sin(j)
            def chain(t):
                u=f+.69*cos(t)/n
                return (x+length*u/4,.033*sin(t)*cos(ang),
                        .928-.889*u*(1-u)+.033*sin(t)*sin(ang))
            m.tube([chain(t) for t in circle(10)],.0095,RUST if j%6==0 else IRON,5,True,
                   axis=(0,-sin(ang),cos(ang)))


def edge(m):
    with place(m,-6.03,12.17):rail(m,12.06,14)
    for s in SIDES:
        with place(m,6.03*s,0,angle=pi/2):rail(m,12.17,15)
        for y in (3.15,8.97):
            x=5.7*s
            m.tablet(x,y,-.17,.88,.866,.98,SLATE,.062)
            m.tablet(x,y,.79,.945,.929,.159,RIB,.034)
            m.turn(x,y,.92,[(0,.296),(.14,.334),(.227,.186),(.771,.147),(.884,.258),
                            (.91,.257),(.968,.218)],WALL,8)
            for h in (1.206,1.604):m.turn(x,y,h,[(0,.189),(.043,.189)],BRASS,8)
            if y>5:lantern(m,x,y,2.174)
            else:m.turn(x,y,1.87,[(0,.18),(.15,.22),(.34,.084),(.463,.015)],TRIM,8)


def _block_radius(t):
    return .456+.012*sin(5*t)+.01*sin(11*t)+.006*sin(31*t)+.003*sin(47*t+.1)


def _block_top(x,y):
    # The heartwood is hollowed unevenly, with a broad trough worn into it.
    hollow=exp(-((x-.05*y+.014*sin(16*y))/.149)**2)
    return (.697-(.05+.004*sin(32*y))*hollow+.013*x-.009*y+
            .0027*sin(37*x+1.2*sin(11*y))+.0016*cos(48*y-29*x))


def _hawser(m):
    # Three strands laid around a spiral. Let the loose end unlay on the
    # planks instead of terminating the coil in a vertical cut.
    rope=("56_122_91_59","56_148_112_73","56_101_76_48")
    for k in range(3):
        points=[]
        for j in range(405):
            a=j/404*tau*3.46
            r=.071+.00591*a+.005*sin(a*2+.53)
            twist=k*tau/3+67.*(.071*a+.002955*a*a)
            u=r+.0074*cos(twist)
            points.append((u*cos(a),u*.92*sin(a),.016+.0074*sin(twist)))
        x,y,z=points[-1]
        for j in range(1,42):
            t=j/41
            v=twist+14*t
            points.append((x-.143*t+.007*(cos(v)-cos(twist))+.035*sin(4*t)+.018*cos(k*tau/3)*t**4,
                           y-.194*t,.016+.0074*sin(v)))
        m.tube(points,.0086,rope[k],5,axis=(0,0,1))
        x,y,z=points[-1]
        for j in range(3):
            m.tube([(x,y,z),(x-.011+.002*j,y-.013,.006),
                    (x-.029+.009*j,y-.032-.009*j,.002)], [.0032,.0019,.00071],rope[k],4,axis=(0,0,1))


def _block(m):
    rng=Random(505)
    def end(a,f,offset=0.):
        r=f*_block_radius(a)
        x,y=r*cos(a),r*sin(a)
        return x,y,_block_top(x,y)+offset
    # Split bark, lifted scales and worn shoulders. Longitudinal timber is
    # projected independently on each piece, unlike the end grain on top.
    for j in range(56):
        ts=[(j+.006)*tau/56,(j+.5)*tau/56,(j+.994)*tau/56]
        chip=rng.uniform(.001,.014) if j%4 else rng.uniform(.018,.043)
        def section(a):
            r=_block_radius(a)
            return [(r*cos(a)*k,r*sin(a)*k,z) for k,z in
                    ((.84,0.),(1.003,0),(.994,.104),(.955,.371),(.992,.571))]+[
                end(a,.986,-.021-chip),end(a,.945,-.003-chip),end(a,.879,-.03),end(a,.84,-.075)]
        m.loft([section(a) for a in ts],rng.choice(('33_83_55_38','33_81_50_31','33_105_72_43','33_90_56_27')))
        for layer in range(rng.randrange(1,4)):
            a=ts[1]+rng.uniform(-.032,.032)
            h=rng.uniform(.125,.328)
            length=rng.uniform(.082,.27)
            w=rng.uniform(.005,.021)
            rows=[]
            for i in range(6):
                t=i/5
                z=h+length*t
                u=a+.008*sin(9*t+j)
                r=_block_radius(u)*(.955+(.039*(.371-z)/.267 if z<.371 else .037*(z-.371)/.23))
                width=w*(.27+.73*sin(t*pi))
                rows.append([((r+d)*cos(u+o*width),(r+d)*sin(u+o*width),z)
                             for o,d in ((-1,-.006),(1,-.006),(.6,.003),(-.41,.006))])
            m.loft(rows,rng.choice((PITCH,OAK[0],OAK[2])))
    m.turn(0,0,.016,[(0,.41),(.492,.405),(.562,.394)],PITCH,36)
    # One contiguous end surface, with actual radial checks cut into the lip.
    # The cap and the inner shoulder overlap, so missing bark shows sapwood.
    n=168
    cracks={j:rng.uniform(.27,.88) for j in rng.sample(range(n),18)}
    cap="72_120_85_57"
    start=len(m.p)
    for i in range(n):
        a=i*tau/n
        for k in range(21):
            f=.004+.946*k/20
            depth=0.
            if i in cracks and f>cracks[i]:
                depth=(f-cracks[i])/(.95-cracks[i])
            m.p.append(end(a,f-.024*depth,-.019*depth))
        m.p.append(end(a,.923,-.131))
    for i in range(n):
        left=start+22*i
        right=start+22*((i+1)%n)
        for k in range(21):
            m.face([left+k,left+k+1,right+k+1,right+k],cap)
    m.face([start+22*i for i in range(n)],cap)
    m.face([start+22*i+21 for i in reversed(range(n))],cap)
    for j in range(29):
        x,y=rng.uniform(-.236,.23),rng.uniform(-.233,.231)
        angle=rng.uniform(-.67,.45)
        span=rng.uniform(.036,.133)
        width=rng.uniform(.0012,.0048)
        cuts=[]
        for i in range(14):
            t=i/13
            u=x+sin(angle)*(2*t-1)*span+.00053*sin(17*t)
            v=y+cos(angle)*(2*t-1)*span
            w=width*(.16+.84*sin(pi*t))
            cuts.append([(u+d*w,v,_block_top(u+d*w,v)+h) for d,h in
                         ((-1,-.005),(1,-.005),(1,.00061),(.11,.0012),(-1,.00042))])
        m.loft(cuts,rng.choice((STAIN,CRUST,PITCH)))
    # Heads of worn rivets, the overlapped strap, and rust in the joint.
    for h,r in ((.113,1.01),(.489,.996)):
        m.loft([[((r+d)*_block_radius(a)*cos(a),(r+d)*_block_radius(a)*sin(a),h+z+.004*sin(3*a))
                 for d,z in ((-.046,.0),(.001,.0),(.014,.008),(.014,.069),(.003,.079),(-.046,.079))]
                for a in circle(112)],IRON,True)
        for a in circle(21):
            k=_block_radius(a)*r+.004
            z=h+.04+rng.uniform(-.005,.005)
            m.tube([((k+d)*cos(a),(k+d)*sin(a),z) for d in (-.021,.005,.009)],
                   [.018,.018,.015],rng.choice((RUST,SCALE)),8,axis=(0,0,1))
            m.tube([((k+d)*cos(a),(k+d)*sin(a),z) for d in (-.01,.014,.021)],
                   [.011,.012,.007],EDGE,7,axis=(0,0,1))
        m.loft([[((r+d)*_block_radius(a)*cos(a),(r+d)*_block_radius(a)*sin(a),h+z)
                 for d,z in ((.009,.005),(.023,.005),(.023,.071),(.009,.071))]
                for a in (-1.56,-1.52,-1.48,-1.44,-1.4,-1.36,-1.32)],SCALE)


def stage(m):
    rng=Random(98)
    wear=Random(902)
    # Three leading treads and a bed of old joists, pinned to the flags.
    for k in range(2):
        for j in range(2):
            y=4.195+k*.38+j*.19
            m.tablet(0,y,-.021,4.921,.185,.18+k*.16,rng.choice(OAK),.009)
            for x in (-2.28,-1.26,.04,1.17,2.28):
                spike(m,x,y,.16+k*.16)
    for x in (-2.31,-1.17,0,1.17,2.31):
        m.tablet(x,7.,-.016,.261,4.39,.387,PITCH,.014)
    for y in (4.96,9.13):
        m.tablet(0,y,.041,4.89,.215,.296,OAK[0])
    for x in (-2.388,2.388):
        m.tablet(x,7.05,.047,.135,4.32,.309,OAK[0])
    for i in range(22):
        x=-2.46+(i+.5)*4.92/22
        sections=[4.86,9.25]
        if i in (2,6,11,14,20):sections.insert(1,rng.uniform(6.1,8.5))
        for a,b in zip(sections,sections[1:]):
            m.tablet(x,(a+b)/2,.351,.2184,b-a-.006,.129,rng.choice(OAK),.005)
            for side in SIDES:
                for y in (a+.086,b-.074):
                    u=x+side*.064+wear.uniform(-.005,.005)
                    v=y+wear.uniform(-.008,.008)
                    m.turn(u,v,.478,[(0.,.014),(.0026,.013),(.0031,.011)],wear.choice((RUST,PITCH)),8)
                    spike(m,u,v,.4795,wear.uniform(.0067,.0094))
            for k in range(rng.randrange(2,5)):
                t=x+rng.uniform(-.097,.097)
                y0,y1=(a,a+rng.uniform(.08,.74)) if k%2 else (b,b-rng.uniform(.09,.68))
                m.tube([(t,y0,.478),(t+.003,(y0+y1)*.5,.481),(t-.001,y1,.478)],
                       [.005,.0023,.001],PITCH,4,axis=(0,0,1))
            # Slivers of lifted heartwood in the open checks at the ends.
            for j in range(wear.randint(1,3)):
                u=x+wear.uniform(-.101,.101)
                v=a+.016 if j%2 else b-.015
                d=wear.uniform(.051,.247)*(1 if j%2 else -1)
                w=wear.uniform(.0017,.0063)
                m.loft([[(u-w*f,v+d*t,.475),(u+w*f,v+d*t,.475),
                         (u+.37*w*f,v+d*t,.48+h)] for t,f,h in
                        ((0,.73,.004),(.19,1.,.0026),(.77,.36,.001),(.999,.11,.0004))],
                       wear.choice((OAK[3],PITCH,OAK[1])))
    for s in SIDES:
        for y in (4.62,9.):
            x=2.38*s
            m.tablet(x,y,-.07,.214,.214,1.661,OAK[0],.015)
            for h in (.51,1.46):
                m.tablet(x,y,h,.229,.23,.073,SCALE,.006)
                for a in SIDES:
                    m.tube([(x+a*.067,y-.117,h+.035),(x+a*.067,y-.127,h+.035)],.011,EDGE,7)
            m.tablet(x,y,1.584,.221,.221,.036,IRON,.007)
            m.turn(x,y,1.612,[(0,.082),(.072,.069),(.147,.019)],EDGE,6)
            for i in range(6):
                m.tube([(x+.148*cos(a),y+.148*sin(a),1.154+i*.021+.006*sin(2*a)) for a in circle(16)],
                       .012,ROPE,6,True,axis=(0,0,1))
            # Frayed ends escaping the turns around the posts.
            for k in range(11):
                t=wear.uniform(-2.8,-.37)
                h=1.154+wear.randint(0,5)*.021
                length=wear.uniform(.034,.131)
                m.tube([(x+(.15+.051*u)*cos(t+.098*u),y+(.15+.051*u)*sin(t+.098*u),h-length*u*u)
                        for u in (0.,.3,.5,.8,1.)],[.0026,.002,.0016,.0011,.0006],ROPE,4)
        for j in range(3):
            def line(u):
                return (2.38*s+.009*sin(187*u+j*tau/3),4.68+4.27*u,
                        1.211-.87*u*(1-u)+.009*cos(187*u+j*tau/3))
            m.tube([line(i/245) for i in range(246)],.0106,ROPE,5)
    with place(m,1.88,8.65,.48,angle=-.31,scale=1.24):slop_pail(m)
    with place(m,1.73,7.983,.48):_hawser(m)
    with place(m,0,0,.48):
        for x,y in ((1.84,5.28),(-2.15,6.29),(1.57,8.67),(-1.91,8.71),(-.54,6.45),(1.96,7.09)):
            rushes(m,x,y,.215,.24,21,rng)
            for i in range(15):
                with place(m,x+rng.uniform(-.21,.21),y+rng.uniform(-.22,.22),.004,angle=rng.random()*pi):
                    m.loft([[(-.043,-.008,h),(.064,0,h),(-.022,.012,h+.009)] for h in (0,.006)],rng.choice(OAK))
    with place(m,.36,6.64,.481):_block(m)


def scars(m):
    # These lobes also drive the capillary stain in M_Keep. The thick,
    # reflective film stops at each sawn edge and drains into the joints.
    rng=Random(495)
    lobes=((1.018,6.45,.478,.365),(.819,6.145,.202,.254),
           (.913,6.65,.16,.234),(1.36,6.37,.192,.171),(1.174,6.187,.151,.136))
    step=4.92/22
    for i in range(13,18):
        xc=(i-10.5)*step
        l=max(xc-.105,.541)
        r=min(xc+.105,1.551)
        rings=[]
        for j in range(53):
            x=l+(r-l)*j/52
            low,high=9.,4.
            for cx,cy,a,b in lobes:
                if abs(x-cx)>=a:continue
                dy=b*sqrt(1.-((x-cx)/a)**2)
                low=min(low,cy-dy)
                high=max(high,cy+dy)
            # Fine broken nibs where liquid has soaked into open fibres.
            bleed=exp(-abs(abs(x-xc)-.101)*162.)
            low-=.034*sin(57*x)+.017*sin(253*x)+.010*sin(579*x)+.067*bleed
            high+=.018*cos(87*x)+.021*sin(167*x)+.009*cos(613*x)+.038*bleed
            # The meniscus in the middle is ~2 mm above the board.
            wet=.48225+.00013*cos(53*x)+.00022*sin(21*x+3*i)-.00185*bleed
            if j in (0,52):wet=.48035
            rim=.4802
            rings.append([(x,low,.476),(x,high,.476),(x,high,rim),
                          (x,high-.004,rim+.44*(wet-rim)),(x,high-.012,wet),
                          (x,.5*(low+high),wet+.00025),(x,low+.011,wet),
                          (x,low+.003,rim+.37*(wet-rim)),(x,low,rim)])
        m.loft(rings,RED)
    # Broken beads and tapering rivulets wick along the grain. Keep the
    # larger beads off gaps and away from the puddle so the film stays flat.
    def bead(x,y,w,h,t,mat):
        if abs((x/step)%1.-.5)*step+w+.5*h*abs(sin(t))>.103:return
        if any(((x-a)/u)**2+((y-b)/v)**2<1.19 for a,b,u,v in lobes):return
        with place(m,x,y,.4799,angle=t):
            drop=[(w*cos(u)*(1.-.21*sin(u)),h*sin(u)) for u in circle(8)]
            z=.0005+.093*w
            m.loft([[(a*k,b*k,s) for a,b in drop] for k,s in
                    ((.92,-.003),(1.,.00028),(.82,z),(.42,z*1.24))],mat)
    for x,y in ((.711,5.98),(.882,6.04),(.984,6.15),(1.162,6.19),
                (1.291,6.293),(1.385,6.325),(1.19,6.63),(1.002,6.77)):
        direction=-1 if y<6.5 else 1
        length=rng.uniform(.141,.463)
        width=rng.uniform(.003,.014)
        rows=[]
        for j in range(24):
            t=j/23
            v=y+direction*length*t
            u=x+.002*sin(19*t+x)+.001*cos(52*t)
            w=width*(1.-.87*t)*(.76+.24*sin(14*t+x))
            rows.append([(u-w,v,.477),(u+w,v,.477),(u+w,v,.48055),(u,v,.4812),(u-w,v,.48055)])
        m.loft(rows,rng.choice((CRUST,STAIN)))
        for j in range(6):
            v=y+direction*(length+rng.uniform(.009,.116))
            w=rng.uniform(.0014,.004)
            bead(x+rng.uniform(-.006,.006),v,w,w*1.42,0.,STAIN)
    for _ in range(29):
        t=rng.uniform(-2.4,1.55)
        r=rng.uniform(.51,.934)
        x,y=.882+r*cos(t),6.375+r*sin(t)
        if ((x-.36)**2+(y-6.64)**2)<.216:continue
        dye=rng.choice((STAIN,CRUST,RED))
        for j in range(rng.randint(4,10)):
            a=t+rng.uniform(-.29,.29)
            d=0. if j==0 else rng.uniform(.017,.131)
            w=rng.uniform(.004,.012) if j==0 else rng.uniform(.0012,.0038)
            bead(x+d*cos(a),y+d*sin(a),w,w*rng.uniform(1.,2.06),a-pi/2,dye)
    # Thin streaks follow the outer bark and disappear behind the hoops.
    for k in range(33):
        angle=rng.uniform(-1.61,.92)
        low=rng.uniform(.07,.43)
        high=_block_top(.45*cos(angle),.45*sin(angle))-.012
        width=rng.uniform(.002,.009)
        rings=[]
        for j in range(27):
            t=j/26
            h=low+(high-low)*t
            a=angle+.004*sin(11*t+k)+.0017*sin(21*t)
            if h<.104: factor=1.003-.009*h/.104
            elif h<.371: factor=.994-.039*(h-.104)/.267
            elif h<.601: factor=.955+.037*(h-.371)/.23
            else: factor=.992-.006*min(1.,(h-.601)/.058)
            w=width*(.39+.73*t+.12*sin(8*t+k))
            row=[]
            for side,offset in ((-1.,-.007),(-1.,.0008),(.12,.0021),(1.,.0008),(1.,-.007)):
                u=a+side*w/.445
                r=_block_radius(u)*factor+offset
                row.append((.36+r*cos(u),6.64+r*sin(u),.481+h))
            rings.append(row)
        m.loft(rings,rng.choice((STAIN,STAIN,CRUST,RED)))


def ridge():
    """One continuous rock mass below the wall, yard and lower shelf."""
    from mathutils.noise import noise, noise_vector, seed_set
    from ValeCrags import shell, dress
    rng = Random(725)
    rand = rng.uniform
    m = Carving()

    # The wall stands on the rear rib. A blunt spur carries the flags.
    # Its foot widens towards the much lower fan of silt in ValeOssuary.
    outline = ((-1.,0.),(-.80,-.13),(.81,-.12),(1.,0.),(.94,.72),
               (.71,.94),(.25,.99),(-.46,1.),(-.78,.88),(-.98,.53))
    for stations in (
            ((-43.,29.,8.),(-17.,28.,6.5),(-9.,26.,5.),(-2.,25.,2.8),(-.54,24.,1.7)),
            ((-43.,14.,19.),(-20.,10.,16.),(-11.,8.9,13.7),(-3.,7.4,13.),(-.41,7.,12.5)),
            ((-41.,9.,25.),(-21.,8.4,23.),(-15.,7.,22.),(-12.8,6.,18.))):
        m.loft([[(x*w,y*d,z) for x,y in outline] for z,w,d in stations], ROCK[0])

    def bed(x,y,z,w,d,h):
        # The joints determine the long axis of the ledges. A short
        # return under each ledge leaves a shadow above the next block.
        a=rand(-.39,.19)
        rim=[]
        for t in circle(rng.randint(7,10)):
            u,v=cos(t)*w*rand(.72,1.18),sin(t)*d*rand(.73,1.17)
            rim.append((u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)))
        m.loft([[(x+u*k+.13*r,y+v*k-.09*r,
                  z+r+u*.11-v*.073+rand(-.12,.13)) for u,v in rim]
                for r,k in ((-h,.78),(-h*.73,.98),(-h*.13,1.),(0.,.74))], ROCK[0])

    # Abutments follow the same dipping beds on either side of the gate.
    # Vary bed thickness, terminating some before they reach the south wall.
    for s in SIDES:
        for j in range(8):
            x=s*(7.4+2.61*j)
            level=-.84+rand(-1.37,1.14)+.91*sin(.66*x)
            for i in range(7):
                thick=rand(1.93,5.4)
                bed(x+rand(-1.,1.),1.8+i*.75,level,rand(2.,4.1),rand(1.4,3.1),thick+1.17)
                level-=thick
        for j in range(7):
            y=1.8+1.62*j
            for i in range(8):
                x=6.2+.41*i+.57*sin(.81*y+.5*i+s)
                bed(s*x,y,-1.2-i*2.45+rand(-1.2,.17),rand(1.,2.25),rand(1.55,3.),3.96)
    for i in range(6):
        for j in range(8):
            x=1.74*(j-3.5)+rand(-.7,.7)
            bed(x,11.53+.35*i+rand(-.3,.53),-1.18-1.96*i+rand(-.72,.3),
                rand(1.27,2.33),rand(.77,1.79),rand(2.27,3.8))

    obj=m.finish("ValeYardRidge")
    shell(obj,.15)
    seed_set(426)
    for vertex in obj.data.vertices:
        x,y,z=vertex.co
        u,v,w=noise_vector((x*.34,y*.32,z*.47))
        # Same world dip as the valley, with both horizontal axes reversed
        # by the postern actor. Deep angular joints cut across several beds.
        layer=z-.085*x+.038*y+.37*w
        joint=x+.35*y+.14*z+.43*u
        split=abs((joint+.47*sin(.58*x))%3.2-1.6)
        seam=abs((layer+.41*sin(.71*layer))%2.14-1.07)
        cut=.86*max(0.,1.-split/.57)**2+.58*max(0.,1.-seam/.35)**2
        lip=.44*noise((x*.69,y*.79,layer*2.36))+.11*noise((x*3.1,y*2.8,z*2.6))
        weight=max(0.,min(1.,(-z-.35)*.77))
        rx=x+weight*(.71*u+sin(x*.22)*(lip-cut*.68))
        ry=y+weight*(.72*v+lip-cut)
        rz=z+weight*(.38*w+.14*lip)
        # Avoid closing the postern or penetrating the chamber behind it.
        vertex.co=(rx,max(-.95,ry),min(rz,-.31) if abs(rx)<6.65 else rz)
    dress(obj,62400,voxel=.12,keep=True)
    return obj


def build():
    result={}
    for author in (flags,gate,edge,stage,scars):
        mesh=Carving()
        author(mesh)
        name='ValeYard'+author.__name__.title()
        result[name]=[mesh.finish(name)]
    result["ValeYardRidge"]=[ridge()]
    return result
