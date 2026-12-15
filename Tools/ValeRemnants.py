"""Tools left in High Wynd. Wall fittings face -X, the tub sits centred
on the floor and drying lines hang along the joists from local Z=0.
"""
from math import cos, exp, pi, sin, tau
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
from ValeHousehold import panel, FLAX, THREAD, WOAD, TICK, RUSH
from ValeTrade import OAK, TAR, IRON, SCALE, CORD, WILLOW, bucket
from ValeTrades import PLANED, SLIP, WOOL, band, bowl, candle
from InnStores import sack


def pin(m,x,y,z,profile,finish,n=12):
    m.loft([[(x+d,y+r*cos(t),z+r*sin(t)) for t in circle(n)]
            for d,r in profile],finish)


def wheel(m,rng):
    # Low, sloping stock, cut down from a door stile.
    for y in (-.76,.63):
        m.tablet(-.414,y,0,.632,.093,.066,OAK[3],.012)
        for s in (-1,1):
            m.tube([(-.414+.21*s,y,.045),(-.414+.106*s,y*.94,.338+.05*y)],
                   [.042,.053],OAK[0],7,axis=(0,1,0))
    start=len(m.p)
    m.tablet(-.414,-.02,.29,.281,1.779,.119,OAK[1],.011)
    for i in range(start,len(m.p)):
        x,y,z=m.p[i]
        m.p[i]=(x,y,z+.05*y)
    # Great wheel on the front of a single oak standard. A tight cord repair
    # holds the broken felloe. The two groove lips are separate in section.
    y0,h=-.36,.943
    m.tablet(-.322,y0,.369,.093,.128,.719,OAK[0],.011)
    m.tube([(-.322,-.731,.355),(-.322,y0,.68)],.035,OAK[1],6)
    pin(m,-.445,y0,h,[(-.146,.021),(-.137,.029),(.17,.026),(.191,.018)],SCALE)
    pin(m,-.445,y0,h,[(-.094,.047),(-.08,.057),(-.065,.054),(-.059,.044),
                    (-.037,.064),(.034,.067),(.049,.054),(.068,.047)],PLANED[2],18)
    for j,a in enumerate(circle(6)):
        m.loft([[(-.46+d,y0+r*cos(t),h+r*sin(t)) for d,r in
                ((-.026,.444),(-.021,.437),(.021,.437),(.026,.444),(.026,.486),
                 (.021,.492),(.012,.492),(.007,.481),(-.007,.481),(-.013,.492),
                 (-.023,.492),(-.026,.487))]
                for t in [a+(pi/3-.003)*k/13 for k in range(14)]],rng.choice(PLANED))
        t=a+.114
        pin(m,-.491,y0+.467*cos(t),h+.467*sin(t),[(0,.008),(.013,.01)],TAR,8)
    for a in circle(12):
        m.loft([[(-.46+w*cos(t),y0+r*cos(a)-w*sin(a)*sin(t),h+r*sin(a)+w*sin(t)*cos(a))
                for t in circle(9)] for r,w in
                ((.044,.019),(.076,.024),(.105,.018),(.129,.02),(.154,.013),
                 (.38,.009),(.393,.013),(.401,.012),(.41,.016),(.45,.016))],rng.choice(OAK))
    for i in range(8):
        a=2.045+.014*i
        m.tube([(-.46+.034*cos(t),y0+(.464+.036*sin(t))*cos(a),h+(.464+.036*sin(t))*sin(a))
                for t in circle(12)],.004,CORD,5,True,(0,-sin(a),cos(a)))
    # The drive band runs from the large rim to a little sheave on the
    # spindle. Its two straight spans are tangent at both ends.
    tip=.565
    for x in (-.526,-.327):
        m.tablet(x,tip,.427,.053,.076,.593,OAK[1],.008)
        for k in range(4):
            m.turn(x,tip,.963+.011*k,[(0,.046),(.008,.048)],CORD,12)
    pin(m,-.46,tip,h,[(-.281,.004),(-.142,.011),(.207,.012)],IRON,11)
    pin(m,-.46,tip,h,[(-.03,.036),(-.024,.048),(-.014,.048),(-.009,.041),
                     (.01,.041),(.014,.048),(.025,.047),(.028,.036)],PLANED[0],20)
    pin(m,-.46,tip,h,[(-.234,.01),(-.18,.036),(-.126,.041),(-.106,.027)],FLAX,20)
    for s in (-1,1):
        d=(.485-.045)/(tip-y0)
        line=[(y0+.485*d,h+.485*s*(1-d*d)**.5),(tip+.045*d,h+.045*s*(1-d*d)**.5)]
        m.tube([(-.46,y,z) for y,z in line],.006,TICK,7)
    # A distaff full of loose, uncombed flax. Tie at the swelling neck.
    m.tube([(-.336,.773,.43),(-.353,.783,1.68)],[.025,.016],OAK[3],9)
    for i,a in enumerate(circle(40)):
        line=[]
        k=rng.uniform(.72,1.07)
        for j,r in enumerate((.12,.121,.102,.103,.109,.102,.068,.037,.045,.038,.018)):
            b=a+.4*sin(j*.52+a)+.038*sin(j*2.19)
            line.append((-.351+k*r*cos(b),.783+k*r*sin(b),1.13+.052*j+.037*sin(3*a+j*.28)))
        m.tube(line,[.003,.012,.019,.018,.017,.014,.015,.011,.01,.006,.004],
               rng.choice((FLAX,THREAD,TICK)),5)
    for z in (1.471,1.49,1.501):
        m.turn(-.351,.783,z,[(0,.059),(.008,.054)],WOOL[0],13)
    m.tube([(-.429,.761,1.18),(-.479,.764,1.058),(-.598,.711,.939),
            (-.646,.654,.912),(-.649,.563,.974)],.004,THREAD,5,axis=(0,0,1))


def wash(m,rng):
    # Unmatched, tapering staves rise at the two opposing handles.
    with place(m,-.014,-.217):
        m.turn(0,0,0,[(0,.3),(.021,.302)],OAK[2],31)
        for j,a in enumerate(circle(24)):
            height=rng.uniform(.366,.38)+(.065 if j in (6,18) else 0.)
            m.loft([[((r-d)*cos(a+t), (r-d)*sin(a+t),h)
                    for d,t in ((0,-.11),(.006,-.128),(.028,-.128),(.028,.128),(.005,.128),(0,.107))]
                    for h,r in ((0,.301),(.019,.305),(height-.011,.369),(height,.364))],
                   rng.choice(OAK))
            if j in (6,18):
                s=1 if j==6 else -1
                m.tube([(.115*cos(t),s*.368,.415+.069*sin(t)) for t in circle(26)],
                       .013,CORD,7,True,axis=(0,1,0))
        for h in (.071,.291):
            r=.308+.171*h
            band(m,[(h-.018,r-.012),(h-.018,r+.004),(h+.018,r+.01),(h+.018,r-.007)],SCALE,48)
        m.turn(0,0,.088,[(0,.299),(.158,.327),(.164,.324)],"35_78_82_71",36)
        # A sodden hem is wrung across the lip and doubles back into the tub.
        def rag(u,v,side):
            a=(u-.5)*1.27
            pleat=sin(29*u+2.3*cos(3*v))+ .43*sin(53*u+6*v)
            turn=max(0.,min(1.,(v-.26)/.39))
            t=pi*turn
            r=.359-.052*cos(t)-max(.26-v,0.)*.61-.045*max(v-.65,0.)
            r+=.017*pleat*(.25+abs(cos(t)))+.004*side*cos(t)
            z=.389+.028*sin(t)-.62*max(.26-v,0.)-.837*max(v-.65,0.)
            z+=.018*pleat*v-.004*side*sin(t)+.024*sin(5*u)*v**2
            return -r*cos(a),r*sin(a),z
        panel(m,32,28,rag,lambda i,j:WOAD if i in (2,29) or j in (23,25) else "44_165_159_141",TICK)
        for i in range(0,32,2):
            x,y,z=rag(i/32,1,1)
            m.tube([(x,y,z+.003),(x,y+.013,z-rng.uniform(.017,.042))],[.003,.001],TICK,5)
        # Flat washing beetle left in the water.
        m.tube([(.147,-.041,.17),(.193,.052,.312),(.281,.188,.513),(.38,.296,.693)],
               [.053,.062,.031,.026],PLANED[2],10)
    with place(m,.123,.395,angle=.17,scale=1.04):
        bucket(m)
    with place(m,-.247,.371,angle=.73):
        bowl(m,SLIP)
        m.tablet(0,0,.034,.098,.074,.043,"40_191_164_102",.014)
    # Worn hazel brush with a tied bundle of pale rushes.
    with place(m,-.277,.586,angle=.094):
        m.tablet(0,0,.047,.216,.088,.047,OAK[1],.014)
        for i in range(9):
            for j in range(-1,2):
                x,y=.022*(i-4),j*.024
                m.tube([(x,y,.055),(x*1.11,y*1.19,.009)],[.008,.014],rng.choice(RUSH),5)
        m.tube([(-.069,0,.082),(-.052,0,.119),(.051,0,.122),(.072,0,.079)],.009,CORD,7,axis=(0,1,0))


def grain(m,rng):
    # A lightly listing balance and a stone for the last measure of oats.
    m.tablet(-.414,.362,0,.337,.387,.082,PLANED[2],.017)
    m.turn(-.414,.362,.049,[(0,.072),(.061,.094),(.076,.062),(.217,.043),
                (.24,.057),(.256,.043),(1.21,.03),(1.271,.048),(1.293,.036)],OAK[1],10)
    pin(m,-.414,.362,1.216,[(-.159,.021),(-.123,.027),(.047,.027)],IRON)
    m.tube([(-.512,.362+.472*s,1.216-.094*s) for s in (-1,1)],[.017,.017],SCALE,8)
    for s in (-1,1):
        y=.362+.472*s
        h=1.216-.094*s
        m.tube([(-.512,y+.034*cos(a),h+.03*sin(a)) for a in circle(19)],.008,IRON,7,True)
        for a in circle(3):
            m.tube([(-.512,y,h-.019),(-.512+.159*cos(a),y+.159*sin(a),h-.526)],.005,CORD,6)
        m.turn(-.512,y,h-.596,[(0,.079),(.021,.121),(.064,.169),(.072,.167),(.073,.157),
               (.039,.122),(.012,.07)],"38_139_105_65",24)
        if s==1:
            m.turn(-.512,y,h-.582,[(0,.05),(.016,.08),(.054,.093),(.096,.068),(.123,.036)],
                   "27_85_81_69",8)
    origin=len(m.faces)
    with place(m,-.314,-.684,-.002,angle=-.09,scale=1.35):
        sack(m,0,0)
    # Patch sewn into the two middle pleats, tied sack beside the open one.
    if WOOL[1] not in m.materials:
        m.materials.append(WOOL[1])
    for i in range(6,14):
        for j in range(20,27):
            m.paint[origin+i*48+j]=m.materials.index(WOOL[1])
    with place(m,-.266,.776,-.001,angle=2.13,scale=.915):
        sack(m,0,0)
    with place(m,-.531,-.251):
        # Sag in the open mouth. Worn, striped hem rolls back on itself.
        def husk(a,h,r):
            wrinkle=.65*sin(7*a+4*h)+.35*sin(11*a-6*h)
            d=r+.009*wrinkle+.012*sin(4*a+17*h)
            return d*cos(a),d*sin(a),h+.076*h*sin(3*a)
        for mat,section in ((TICK,[(.002,.11),(.018,.166),(.063,.18),(.144,.176),(.241,.159),
                                  (.298,.161),(.31,.149),(.279,.141),(.175,.15)]),
                            (FLAX,[(.243,.16),(.261,.178),(.301,.178),(.318,.162),(.307,.149),(.276,.149)])):
            m.loft([[husk(t,h,r) for t in circle(36)] for h,r in section],mat)
        m.turn(0,0,.21,[(0,.16),(.048,.149),(.058,.102),(.069,.04)],RUSH[0],27)
        for i in range(121):
            a=rng.random()*tau
            r=rng.uniform(.017,.149)
            h=.28-.14*r
            x,y=r*cos(a),r*sin(a)
            m.tube([(x,y,h-.003),(x+.006,y+.004,h+.004),(x+.009,y+.007,h+.005)],
                   [.004,.006,.002],rng.choice(RUSH),5)


def hides(m,rng):
    # Green hide pegged to a low rectangular stretching frame. Uneven cords
    # pull the cut pelt into shallow scallops around each tie.
    for s in (-1,1):
        m.tablet(-.335,.816*s,.017,.087,.088,1.901,OAK[3],.012)
        m.tablet(-.364,.816*s,0,.658,.112,.089,OAK[1],.011)
        m.tube([(-.624,.816*s,.073),(-.335,.816*s,.426)],.032,OAK[2],7,axis=(0,1,0))
    for h in (.224,1.782):
        m.tablet(-.383,0,h,.069,1.904,.077,OAK[1],.014)
        for s in (-1,1):
            pin(m,-.417,.816*s,h+.037,[(-.009,.011),(.018,.015)],TAR,7)
    def shape(u,v,side):
        y=2*u-1
        t=2*v-1
        shoulders=exp(-((abs(t)-.74)/.18)**2)
        width=.526-.086*t+.099*shoulders-.037*sin(4*t+u)
        d=.644-.152*y*y+.135*exp(-((abs(y)-.87)/.16)**2)
        pull=cos(16*pi*u)*t**6+cos(16*pi*v)*y**6
        wrinkle=.016*sin(12*u+3*t)+.007*sin(27*u-6*v)+.014*pull
        return -.405-.047*(1-y*y)*(1-t*t)-.005*side+wrinkle, y*(width+.017*pull),1.038+t*(d+.017*pull)
    panel(m,48,48,shape,lambda i,j: "36_157_116_78","36_107_76_54")
    for s in (0,1):
        for i in range(1,8):
            for axis in (0,1):
                u,v=(i/8,s) if axis else (s,i/8)
                x,y,z=shape(u,v,0)
                rail=.259+1.562*s
                post=1.63*s-.815
                loop=[(-.426,y,rail),(-.353,y,rail+.047*(2*s-1)),(-.345,y,rail)] if axis else [
                      (-.383,post,z),(-.353,post+.049*(2*s-1),z),(-.293,post,z)]
                m.tube([(x-.009,y,z),*loop,(x+.009,y,z)],.005,THREAD,5,
                       axis=(0,1,0) if axis else (0,0,1))
    # Two saved offcuts rolled round scraps of broom handle at the foot.
    for i in range(2):
        with place(m,-.513,.262 if i else -.311,.098,angle=.05 if i else -.19):
            m.loft([[(r*cos(a),y,r*sin(a)) for a in circle(24)] for y,r in
                    ((-.222,.048),(-.218,.092),(-.061,.094),(.221,.087),(.228,.037))],
                   "36_89_54_37" if i else "36_149_103_66")
            for y in (-.159,.156):
                m.tube([(.094*cos(t),y,.094*sin(t)) for t in circle(18)],
                       .005,CORD,6,True,axis=(0,1,0))


def line(m,rng,fish):
    # Iron eyes let the two lines drop between ceiling joists.
    for y in (-.72,.72):
        m.tube([(0,y,.027),(0,y,-.057)],.011,SCALE,8)
        m.tube([(0,y+.028*cos(t),-.084+.031*sin(t)) for t in circle(16)],.007,IRON,6,True)
    def cord(y):
        return -.239+.252*y*y
    m.tube([(0,.045*i,cord(.045*i)) for i in range(-16,17)],.011,CORD,7)
    for j in range(7 if fish else 5):
        y=(j-3)*.193 if fish else (j-2)*.282
        h=cord(y)
        m.tube([(.026*cos(t),y,h-.06+.078*sin(t)) for t in circle(22)],
               .005,CORD,6,True,axis=(0,1,0))
        with place(m,0,y,h-.128,rng.uniform(-.54,.72),rng.uniform(.71,1.06)):
            if fish:
                # A salted catch hung by the tails. Fins tuck under the flanks.
                m.loft([[(w*cos(a),l*sin(a)+.017*sin(8*z),z) for a in circle(15)]
                        for z,w,l in ((.036,.006,.049),(.006,.009,.026),(-.024,.014,.018),
                        (-.104,.024,.044),(-.261,.03,.068),(-.312,.027,.064),
                        (-.39,.021,.043),(-.427,.008,.012))],rng.choice(
                            ("40_116_103_78","40_114_109_94","40_89_93_91")))
                for s in (-1,1):
                    pin(m,s*.022,0,-.366,[(0,.012),(.005*s,.01)],"35_46_41_34",8)
                    # Cuts through the skin, fan-shaped gills and forked tail.
                    for k in range(4):
                        z=-.145-.037*k
                        x=.026+.0014*k
                        m.tube([(s*x*.74,-.04,z-.023),(s*x,-.016,z-.011),
                                (s*x*.84,.018,z+.005),(s*x*.45,.035,z+.019)],
                               [.002,.004,.003,.001],"40_175_142_102",5)
                    m.tube([(s*.018,-.056,-.31),(s*.027,-.032,-.318),(s*.026,.004,-.319),
                            (s*.015,.031,-.305)],.004,"40_83_58_44",5)
                    m.loft([[(x,s*v,z) for v,z in ((.001,.022),(.055,.069),(.042,.018),
                             (.007,-.011))] for x in (-.004,.004)],"40_105_77_54")
                    m.loft([[(s*x,y,z+d) for x,y,z in ((.021,.009,-.322),
                            (.031,.037,-.304),(.04,.068,-.226),(.027,.017,-.287))]
                            for d in (-.003,.003)],"40_103_80_62")
                m.turn(0,0,-.019,[(0,.024),(.012,.026),(.02,.027)],CORD,12)
            else:
                for a in circle(13):
                    d=rng.uniform(.035,.102)
                    length=rng.uniform(.276,.461)
                    def stem(t):
                        return d*t*cos(a),d*t*sin(a),-.027-length*t
                    m.tube([stem(t) for t in (-.16,0.,.43,1.)],[.004,.005,.004,.002],rng.choice(WILLOW),5)
                    for t in (.29,.51,.72,.88):
                        x,v,z=stem(t)
                        k=a+3*t+.216*j
                        l=rng.uniform(.071,.117)
                        m.loft([[(x+l*(u*cos(k)-b*sin(k)),v+l*(u*sin(k)+b*cos(k)),
                                z-l*f+rise) for b,rise in ((-w,0),(0,.005),(w,0),(0,-.002))]
                                for u,w,f in ((0,.012,0),(.21,.17,.28),(.371,.146,.57),(.32,.024,.97))],
                               rng.choice(("40_83_88_54","40_106_103_59","40_88_96_61")))
                    x,v,z=stem(1.)
                    m.turn(x,v,z-.037,[(0,.003),(.014,.013),(.034,.008),(.043,.002)],
                           ("40_114_74_55","40_155_118_62","40_133_91_77")[j%3],7)
                for h0 in (-.051,-.041,-.031):
                    m.turn(0,0,h0,[(0,.022),(.007,.026),(.011,.023)],CORD,11)


def night_light(m,rng):
    """Base of the wall cleat at the origin. Flame at (-.225, 0, .431)."""
    # A split oak cleat is pinned to the masonry and braced with a
    # hand-cut knee. The lower nail retains a square scrap of sheet iron.
    m.tablet(-.017,0,0,.056,.123,.624,OAK[2],.009)
    m.tablet(-.185,0,.167,.307,.246,.039,PLANED[2],.007)
    knee=[(-.032,.053),(-.075,.053),(-.103,.077),(-.105,.098),
          (-.155,.128),(-.217,.138),(-.263,.138),(-.269,.176),(-.032,.176)]
    m.loft([[(x,y,.176+(z-.176)*k) for x,z in knee] for y,k in
            ((-.033,.93),(-.027,1.),(.028,1.),(.033,.94))],OAK[1])
    for h in (.032,.598):
        m.tablet(-.048,0,h-.021,.012,.056,.041,SCALE,.003)
        pin(m,-.05,0,h,[(.026,.007),(-.005,.008),(-.009,.013),(-.016,.009)],IRON,7)
    for y in (-.091,.094):
        m.turn(-.082,y,.199,[(0,.007),(.008,.009),(.011,.005)],IRON,7)
    # The beaten, slightly oval copper dish curves forward at the rim.
    # A ragged rolled lip catches the light above the wick.
    rings=[]
    for r,d in ((.018,.044),(.063,.049),(.097,.058),(.119,.074),(.128,.083),
                (.131,.092),(.128,.097),(.121,.092),(.114,.077),(.095,.064),
                (.063,.056),(.031,.052),(.016,.051)):
        ring=[]
        for t in circle(40):
            dent=.0016*sin(7*t+17*r)+.001*sin(15*t)+rng.uniform(-.0009,.0009)
            radius=r*(1.+.017*sin(3*t)+.008*sin(13*t))
            ring.append((-d+dent,radius*cos(t),.43+1.109*radius*sin(t)))
        rings.append(ring)
    m.loft(rings,"38_158_94_49")
    for a in (.13,2.37,4.11):
        pin(m,-.054,.03*cos(a),.43+.03*sin(a),[(.012,.004),(-.004,.007),(-.007,.004)],SCALE,8)
    with place(m,-.33,-.165,.206):
        candle(m)
    # Old tallow clings under the edge of the shelf below the saucer.
    wax="40_174_147_99"
    for y,h in ((-.036,.158),(-.02,.134),(-.009,.176),(.042,.15)):
        m.tube([(-.302,y,.214),(-.326,y,.208),(-.339,y,.201),
                (-.34,y+.002,h+.009),(-.34,y,h),(-.34,y,h-.004)],
               [.006,.008,.007,.003,.005,.002],wax,7,axis=(0,1,0))


def build():
    models={}
    for name,make,seed in (("ValeFlaxWheel",wheel,5678),("ValeWashTub",wash,9416),
                           ("ValeGrainWeights",grain,442),("ValeHideFrame",hides,2143),
                           ("ValeDryHerbs",lambda m,r:line(m,r,False),9036),
                           ("ValeDryFish",lambda m,r:line(m,r,True),3213),
                           ("ValeNightLight",night_light,402)):
        m=Carving()
        make(m,Random(seed))
        models[name]=[m.finish(name)]
    return models
