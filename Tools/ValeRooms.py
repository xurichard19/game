"""High Wynd ground floors and door fittings, in metres.

The street wall looks into +X. The unscaled shell is 6.6 m deep. Side walls
and the rear share an origin halfway along the wall and face local -X.
The door and horn light use the same offsets as WyndRooms.cpp.
"""
from math import cos, sin, pi, tau
from random import Random

import InnDoor
from Keep import Carving, circle
from ValeStreet import dressed, bond, whinstone
from ValeTrade import OAK, TAR, SCALE, IRON, CORD, WILLOW
from InnStores import cask, sack


CLAY = ("40_134_83_52", "35_106_83_58", "35_84_93_69", "40_161_112_81")
JOINT = "32_63_57_50"
LEAD = "34_65_61_54"
LIME = "39_143_132_109"
WOOL = "36_102_53_42"
TWILL = "36_172_145_98"


def nail(m, x, y, z, r=.011):
    m.tube([(x-.024,y,z),(x,y,z),(x+.006,y,z)], [r*.8,r,r*.7], SCALE, 7, axis=(0,0,1))


def flags(m, rng, boards):
    m.tablet(3.3,0,-.19,6.91,6.91,.155,JOINT)
    if boards:
        for i,(a,b) in enumerate(bond(rng,-3.34,3.34,28,.13)):
            for u,v in bond(rng,-.04,6.64,rng.choice((2,2,3)),.28):
                m.tablet((u+v)/2,(a+b)/2,-.07,v-u-.003,b-a-.004,.07,rng.choice(OAK),.006)
                for x in (u+.057,v-.057):
                    for y in (a+.04,b-.04):
                        m.turn(x,y,-.009,[(0,.006),(.01,.008),(.012,.006)],SCALE,7)
    else:
        for a,b in bond(rng,-3.35,3.35,13,.18):
            for u,v in bond(rng,-.06,6.66,rng.randint(7,10),.29):
                top = rng.uniform(-.002,.003)
                dressed(m,rng,(u+.002,v-.002,a+.002,b-.002),
                        [(-.09,0,0),(-.018,.001,.001),(-.005,.006,.006),(top,.014,.014)],
                        whinstone(rng,43,112),lambda x,y,z:(x,y,z),1,.004)


def ceiling(m,rng):
    m.tablet(3.3,0,3.09,6.98,6.98,.22,TAR)
    for a,b in bond(rng,-3.4,3.4,24,.22):
        m.tablet(3.3,(a+b)/2,3.04+rng.uniform(-.01,.01),6.85,b-a-.006,.07,rng.choice(OAK),.008)
    for i in range(9):
        x=.17+.78*i
        h=.29 if i in (2,6) else .167
        m.tablet(x,0,3.045-h,.89*h,6.87,h+.018,rng.choice(OAK))
        if i not in (2,6):
            continue
        for s in (-1,1):
            m.tablet(x,s*3.238,.04,.234,.211,2.78,rng.choice(OAK))
            m.tablet(x,s*3.22,2.59,.262,.36,.154,TAR)
            m.loft([[(x+u,s*(y+v),z) for u,v in ((-.079,-.082),(.079,-.082),(.079,.082),(-.079,.082))]
                    for y,z in ((3.24,2.06),(3.08,2.29),(2.54,2.79))],rng.choice(OAK))
            for z in (.43,2.13,2.65):
                m.tube([(x,3.25*s,z),(x,3.096*s,z)],.021,TAR,9)
    for s in (-1,1):
        m.tablet(3.3,3.215*s,2.807,6.73,.201,.207,TAR)


def sidewall(m,rng,style):
    # A continuous mortar bed closes every seam below the chipped stone.
    m.tablet(.169,0,-.14,.296,6.81,3.37,JOINT)
    for a,b in bond(rng,0,1.03,4,.155):
        for u,v in bond(rng,-3.37,3.37,rng.randint(10,14),.31):
            relief=rng.uniform(.014,.052)
            dressed(m,rng,(u+.004,v-.003,a,b-.006),
                    [(-.1,0,0),(.002,.003,.001),(relief,.014,.014)],
                    whinstone(rng,32,107),lambda y,z,x:(-x,y,z),1,.005)
    m.tablet(.096,0,1.018,.2,6.81,2.24,LIME if style!=0 else "45_127_122_109")
    m.tablet(.01,0,.957,.17,6.73,.127,TAR if style==2 else OAK[2])
    if style==2:
        for a,b in bond(rng,-3.35,3.35,26,.19):
            m.tablet(-.031,(a+b)/2,1.072,.059,b-a-.007,rng.uniform(1.85,2.07),rng.choice(OAK),.008)
        for z in (1.231,2.55):
            m.tablet(-.069,0,z,.071,6.75,.11,TAR,.01)
    else:
        for y in (-3.2,0,3.2):
            m.tablet(-.032,y,1.041,.145,.167,2.05,rng.choice(OAK))
        if style==1:
            for s in (1,-1):
                m.loft([[(-.093,s*(y+.065),z),(-.093,s*(y-.065),z),(.02,s*(y-.065),z),(.02,s*(y+.065),z)]
                        for y,z in ((3.16,1.41),(2.23,2.93))],OAK[2])


PINTLE = (.06,-.661)


def leaf(m,rng,boards,battens):
    # Draw in the closed door plane, then put the axis through the eyes
    # of both straps. The moving leaf clears the sill and swings into +X.
    m.tablet(-.086,-.005,.058,.071,1.282,2.091,TAR,.005)
    for a,b,h,oak in boards:
        mid=(a+b)/2
        m.tablet(-.066,mid,.061,.071,b-a-.005,h-.048,oak,.007)
        # A second skin of weathered split oak. Short end checks start
        # at the wet foot, beneath the rows of hand-headed nails.
        depth=rng.uniform(.132,.138)
        foot=rng.uniform(.058,.067)
        m.tablet(-depth+.022,mid,foot,.044,b-a-.004,2.15-foot,
                 rng.choice(("33_115_87_63","33_106_82_63","33_99_77_60","33_111_89_69")),.006)
        for i in range(rng.randint(1,3)):
            v=rng.uniform(a+.025,b-.025)
            length=rng.uniform(.065,.22)
            m.tube([(.001-depth,v+rng.uniform(-.003,.003),foot+length*t)
                    for t in (.057,.26,.48,.84,1.)],[.004,.003,.0025,.002,.0014],InnDoor.DEEP,5)
        for z in (.653,1.516,1.969):
            start=len(m.p)
            InnDoor._stud(m,rng,depth,-mid+rng.uniform(-.009,.009),z+rng.uniform(-.005,.005))
            m.p[start:]=[(-x,-y,t) for x,y,t in m.p[start:]]
    for z,oak in zip((.28,1.73),battens):
        m.tablet(.004,-.004,z,.074,1.274,.165,oak,.009)
        m.tablet(.045,-.056,z+.049,.019,1.165,.07,IRON,.006)
        # Roll a hollow eye around the fixed iron pin.
        m.loft([[(PINTLE[0]+r*cos(a),PINTLE[1]+r*sin(a),z+t) for t,r in
                 ((.012,.017),(.012,.023),(.021,.029),(.031,.025),(.133,.025),
                  (.143,.029),(.153,.023),(.153,.017))] for a in circle(20)],SCALE,True)
        for j in range(7):
            nail(m,.056,-.568+j*.176,z+.081)
        # A narrow return around the board edge connects each tapered
        # street strap to the same eye as the inside crossbar.
        m.tablet(-.056,-.645,z+.046,.203,.017,.074,SCALE,.005)
        edge=((-.653,.041),(-.477,.046),(-.062,.031),(.231,.019),(.282,.041),(.343,0.))
        outline=edge+tuple((u,-v) for u,v in reversed(edge[:-1]))
        m.loft([[(-x,y,z+.082+r*s) for y,r in outline]
                for x,s in ((.124,.94),(.148,1.),(.154,.87))],SCALE)
        start=len(m.p)
        for v in (.564,.368,.172,-.024,-.181,-.282):
            InnDoor._stud(m,rng,.154,v,z+.082+rng.uniform(-.003,.003),.016)
        m.p[start:]=[(-x,-y,t) for x,y,t in m.p[start:]]
    # Reuse the porch's forged ring, striking stud and drawbolt, facing
    # the street. The bolt is drawn clear of the latch-side jamb.
    start=len(m.p)
    InnDoor._hardware(m,rng)
    m.p[start:]=[(-.024-x,.18-y,z) for x,y,z in m.p[start:]]
    # Z-brace, black latch and thumb ring on the room side.
    m.loft([[(-.033,v-.085,z),(.037,v-.085,z),(.037,v+.085,z),(-.033,v+.085,z)]
            for v,z in ((-.514,.442),(.514,1.73))],OAK[2])
    for a in (-.43,.35,.47):
        m.tablet(-.009,a,1.015,.068,.058,.22,IRON,.006)
        for z in (1.041,1.206):
            nail(m,.026,a,z)
    m.tablet(.048,.072,1.084,.044,1.093,.075,SCALE,.005)
    for a in (.35,.47):
        m.tube([(.004,a,1.052),(.097,a,1.052),(.097,a,1.184),(.004,a,1.184)],.011,IRON,7,axis=(0,1,0))
    m.tube([(.126,.35+.067*sin(t),1.004+.067*cos(t)) for t in circle(28)],.009,IRON,8,True)
    m.tube([(.085,.35,1.07),(.151,.35,1.07)],.014,SCALE,8,axis=(0,1,0))
    m.p[:]=[(x-PINTLE[0],y-PINTLE[1],z) for x,y,z in m.p]


def latch(m,y,boards,battens):
    for s,oak in zip((-1,1),battens):
        m.tablet(.003,y+.776*s,0,.266,.152,2.29,oak)
        m.tablet(.02,y+.783*s,0,.313,.17,.27,"32_123_122_113")
        # The stops are outside the swept leaf. They seal the reveals
        # from the sill up to the underside of the lintel.
        m.tablet(-.213,y+.67*s,.008,.071,.123,2.208,OAK[2],.009)
    m.tablet(.005,y,2.159,.303,1.83,.207,OAK[0])
    for a,b,h,oak in boards:
        m.tablet(-.213,y+(a+b)/2,h-.015,.071,b-a+.001,.157,oak,.006)
    m.tablet(.059,y,-.056,.493,1.361,.106,"43_117_110_94")
    m.tablet(-.218,y,-.031,.083,1.364,.116,"43_117_110_94",.009)
    for z in (.28,1.73):
        m.turn(.06,y-.661,z-.021,[(0,.024),(.009,.031),(.026,.027),(.031,.013),
                                  (.178,.013),(.19,.023),(.201,.015)],IRON,16)
        m.tablet(.061,y-.74,z-.018,.048,.163,.027,SCALE,.005)
    m.tube([(.101,y+.741,1.052),(.17,y+.741,1.052),(.17,y+.741,1.184),
            (.101,y+.741,1.184)],.011,IRON,7,axis=(0,1,0))
    # A rowan cross tied above the door with a piece of red thread.
    for s in (-1,1):
        m.tube([(.182,y+s*.146,2.342),(.186,y,2.451),(.173,y-s*.15,2.573)],.014,OAK[4],7)
    for z in (2.427,2.443,2.459,2.475):
        m.turn(.184,y,z,[(0,.029),(.012,.026)],WOOL,8)


def casement(m,rng,y):
    # Small individual horn lights in a deep, rebated opening. Lights sit
    # between the panes and lattice so the cames can cast real shadows.
    for s in (-1,1):
        m.tablet(-.129,y+s*.651,.945,.437,.136,1.478,OAK[2])
        m.tablet(-.151,y,.917 if s<0 else 2.29,.502,1.534,.133,OAK[0])
    m.tablet(.013,y,.886,.416,1.665,.107,"32_155_151_135")
    m.tablet(-.333,y,1.026,.05,1.23,1.31,"52_214_226_229")
    m.tablet(-.056,y,1.04,.123,.084,1.26,OAK[1])
    m.tablet(-.061,y,1.765,.101,1.18,.071,TAR)
    for s in (-1,1):
        for j in range(-7,8):
            def height(u):
                return 1.67+.284*j+s*u*1.36
            a=max(-.595,min((z-height(0))/(s*1.36) for z in (1.031,2.296)))
            b=min(.595,max((z-height(0))/(s*1.36) for z in (1.031,2.296)))
            if b-a>.032:
                m.tube([(-.091,y+a,height(a)),(-.091,y+b,height(b))],.009,LEAD,6)
    # Repaired half shutter. One split board has been replaced.
    for i in range(3):
        m.tablet(.019,y-.502+.18*i,1.048,.051,.175,1.227,OAK[4 if i==1 else 2],.006)
    for z in (1.16,2.086):
        m.tablet(.055,y-.321,z,.04,.539,.074,TAR,.006)
        for i in range(3):
            nail(m,.077,y-.502+.18*i,z+.042)
    # A jug left on the sill.
    m.turn(.115,y-.37,.994,[(0,.056),(.011,.059),(.07,.089),(.137,.079),(.178,.04),
             (.21,.037),(.215,.046),(.229,.046),(.23,.034),(.215,.031),(.091,.049),(.079,.035)],CLAY[2],22)
    m.tube([(.115,y-.37-v,.994+z) for v,z in ((.029,.198),(.082,.204),(.12,.169),(.121,.113),(.083,.08))],
           .009,CLAY[2],8)


def front(m,rng,door,window,boards,battens):
    # Make real reveals. No coincident backing faces behind the pane.
    gaps=sorted(((door-.662,door+.662,0,2.24),(window-.611,window+.611,.975,2.354)))
    def panel(a,b,z,t):
        if b-a>.03 and t-z>.02:
            m.tablet(-.176,(a+b)/2,z,.357,b-a+.013,t-z,LIME,.008)
    edge=-3.39
    for a,b,z,t in gaps:
        panel(edge,a,-.11,3.21)
        panel(a,b,-.11,z)
        panel(a,b,t,3.21)
        edge=b
    panel(edge,3.39,-.11,3.21)
    latch(m,door,boards,battens)
    casement(m,rng,window)
    for s in (-1,1):
        m.tablet(.042,s*3.198,0,.203,.172,3.05,TAR)
    m.tablet(.031,0,2.729,.183,6.68,.191,OAK[2])


def pantry(m,rng):
    # Two narrow shelves over a meal bin, backed onto X=0.
    for s in (-1,1):
        m.tablet(-.041,.68*s,.11,.097,.126,2.17,TAR)
        for z in (1.18,1.78):
            m.tube([(-.06,.68*s,z-.312),(-.292,.68*s,z-.018)],.043,OAK[0],7,axis=(0,1,0))
    for shelf,z in enumerate((1.18,1.78)):
        m.tablet(-.164,0,z,.343,1.687,.053,rng.choice(OAK),.007)
        for i in range(-2,3):
            x,y=-rng.uniform(.136,.198),i*.294+rng.uniform(-.024,.022)
            if i==0 and shelf:
                continue
            if (i+shelf)%3==1:
                for j in range(2 if i>0 else 4):
                    m.turn(x,y,z+.054+.036*j,[(0,.054),(.012,.055),(.067,.11),(.081,.114),
                           (.084,.107),(.071,.098),(.016,.046)],rng.choice(CLAY),23)
            else:
                h=rng.uniform(.18,.36)
                m.turn(x,y,z+.053,[(0,.062),(.014,.07),(.1,.113),(h*.72,.105),(h-.041,.052),
                       (h-.021,.048),(h-.017,.059),(h,.057),(h,.042),(h-.048,.039),
                       (h*.64,.083),(.043,.054)],rng.choice(CLAY),20)
                for t in (0,.009,.019):
                    m.turn(x,y,z+.053+h*.72-t,[(0,.106),(.005,.107)],CLAY[1],20)
    sack(m,-.32,-.33)
    sack(m,-.41,.125)
    # A hanging twist of garlic and bundles of dried greens.
    for group in range(4):
        x,y=-.375,-.569+group*.22
        low=rng.uniform(1.25,1.463)
        m.tube([(-.258,y,1.836),(x,y,1.821),(x-.025,y,low+.08)],.007,CORD,6)
        if group==0:
            for i in range(11):
                t=i*2.13
                m.turn(x-.021+.036*cos(t),y+.034*sin(t),low+i*.025,
                       [(0,.012),(.015,.031),(.043,.034),(.068,.009),(.079,.006)],TWILL,10,.08)
        else:
            for i in range(23):
                a=rng.random()*tau
                h=rng.uniform(.17,.34)
                d=rng.uniform(.061,.124)
                mat=rng.choice(("36_64_64_36","36_95_92_49","36_81_72_43"))
                m.loft([[(x-.014+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),1.694-h*t)
                         for u,v in ((r-.005,0),(r,-w),(r+.006,0),(r,w))]
                        for t,r,w in ((0,0,.004),(.56,d*.42,.032),(.83,d,.024),(1,d*.81,.002))],mat)


def divider(m,rng):
    # Half-height screen with an opening above a waist of mismatched boards.
    # The hanging cloth has thickness, gathered loops and an uneven hem.
    for s in (-1,1):
        m.tablet(0,s*.791,0,.119,.115,2.64,TAR)
    for z in (.13,.94,2.36):
        m.tablet(0,0,z,.1,1.59,.12,rng.choice(OAK))
    for a,b in bond(rng,-.736,.736,8,.14):
        m.tablet(.07,(a+b)*.5,.075,.055,b-a-.008,rng.uniform(.96,1.06),rng.choice(OAK),.007)
    def edge(t,s,n):
        w=.815+.39*s+.076*sin(s*3.)
        y=.731-t*w
        x=-.102-.089*s+(.054+.017*s)*sin(31*t+1.58*s)+.028*sin(11*t-3*s)+n
        z=2.31-1.53*s+.026*sin(31*t+1.2*s)+s*(.054*sin(13*t)+.062*sin(4*t))
        return (x,y,z)
    levels=[0,.024,.039,.084,.115,.18,.26,.41,.55,.73,.86,.91,.926,.964,.977,1.]
    for i,(a,b) in enumerate(zip(levels,levels[1:])):
        m.loft([[edge(j/70,s,w) for s,w in ((a,0),(b,0),(b,.007),(a,.007))]
                for j in range(71)],TWILL if i in (1,3,11,13) else WOOL)
    for i in range(7):
        m.tube([(.15*cos(t)-.038,.713-.135*i,2.385+.139*sin(t)) for t in circle(24)],
               .009,CORD,7,True,(0,1,0))


def matting(m,rng):
    # The pile rises at the edge where the ends are folded back and tied.
    m.loft([[(x,y,h+.004*sin(11*x+4*y)*sin(7*y)) for y,h in
            ((-.69,.009),(-.685,.021),(-.58,.018),(0,.013),(.58,.018),(.685,.021),(.69,.009),(.66,.005),(-.66,.005))]
            for x in (i*.056 for i in range(-20,21))],"53_113_83_61")
    for s in (-1,1):
        for i in range(88):
            y=-.66+.015*i
            m.tube([(s*1.106,y,.009),(s*1.142,y+.003,.017),
                    (s*rng.uniform(1.153,1.21),y+rng.uniform(-.013,.013),.008)],
                   [.0045,.005,.003],TWILL if i%4!=3 else WOOL,5,axis=(0,0,1))


def litter(m,rng):
    for i in range(134):
        x,y=rng.uniform(-.42,.42),rng.uniform(-.59,.59)
        a=rng.random()*tau
        d=rng.uniform(.014,.176)
        m.tube([(x,y,.006),(x+.48*d*cos(a),y+.51*d*sin(a),rng.uniform(.01,.021)),
                (x+d*cos(a),y+d*sin(a),.008)],rng.uniform(.0015,.0034),rng.choice(WILLOW),4,axis=(0,0,1))


def dips(m,rng):
    # The chandler has lifted the last pairs of dipped candles out of the
    # cooling pot. Undipped lengths of flax bend over the square top rail.
    for s in (-1,1):
        m.tablet(-.143,s*.655,0,.219,.095,2.05,OAK[2])
        m.tablet(-.291,s*.655,.01,.585,.146,.097,TAR)
    for z in (.64,1.177,1.876):
        m.tablet(-.242,0,z,.083,1.48,.091,OAK[0])
    m.tablet(-.273,0,.604,.556,1.483,.088,OAK[1])
    for j in range(2):
        for i in range(-5,6):
            if j==0 and i>1:
                continue
            x,y,z=-.246,i*.101,.028+(1.268 if j==0 else 1.967)
            m.tube([(x+a,y,z+b) for a,b in ((-.078,-.143),(-.051,-.022),(-.036,-.02),
                    (.044,-.02),(.066,-.062),(.079,-.146))],.004,CORD,7,axis=(0,1,0))
            for s in (-1,1):
                h=rng.uniform(.266,.383)
                mat=rng.choice(("40_168_132_77","40_204_173_104","40_198_158_88"))
                m.turn(x+.078*s,y,z-h-.106,[(0,.015),(.009,.023),(.063,.022),(h-.046,.015),
                       (h-.016,.011),(h,.006)],mat,12)
    for i in range(9):
        m.turn(-.333,rng.uniform(.396,.432),.694+.021*i,[(0,.094),(.007,.097),(.022,.092)],
               "40_161_123_64",14)
    m.turn(-.377,-.431,0,[(0,.134),(.021,.16),(.087,.208),(.17,.209),(.269,.172),
           (.28,.19),(.3,.191),(.301,.162),(.23,.158),(.12,.135)],IRON,22)
    m.turn(-.377,-.431,.134,[(0,.179),(.055,.181)],"40_167_131_80",24)


def ward(m,rng):
    # Willow binding and four small twists of red wool above the bed.
    m.tablet(-.094,0,1.741,.128,.514,.081,OAK[3])
    for i in range(6):
        path=[]
        for t in circle(60):
            r=.281+.015*sin(4*t+i)+.005*i
            path.append((-.216+.024*cos(5*t+i),r*cos(t),1.77+r*sin(t)))
        m.tube(path,.008,rng.choice(WILLOW),5,True)
    for a in circle(4):
        for t in (-.033,0,.032):
            m.tube([(-.216+.039*sin(q),(.293+.047*cos(q))*cos(a+t),1.77+(.293+.047*cos(q))*sin(a+t))
                    for q in circle(18)],.006,WOOL,6,True,axis=(0,-sin(a+t),cos(a+t)))
    for s in (-1,1):
        m.tube([(-.232,.216*s,1.982),(-.232,0,1.784),(-.221,-.226*s,1.556)],.018,OAK[3],7)
        m.tube([(-.251,0,1.787),(-.268,s*.039,1.437),(-.285,s*.036,1.244)],.009,WOOL,6)
        m.turn(-.285,s*.036,1.208,[(0,.011),(.016,.023),(.037,.021),(.049,.01)],"38_123_93_55",10)


def build():
    rng=Random(7849)
    models={}
    def model(name,draw,*args,stream=rng):
        m=Carving()
        draw(m,stream,*args)
        key="Vale"+name
        models[key]=[m.finish(key)]
    model("RoomFlags",flags,False)
    model("RoomOak",flags,True)
    model("RoomJoists",ceiling)
    for i,wall in enumerate(("RoomStone","RoomLime","RoomBoards")):
        model(wall,sidewall,i)
    # Retain the original board and batten draws for each casing so
    # separating the shared leaf leaves the rest of the house unchanged.
    for name,y,window in (("RoomLeft",-1.36,1.39),("RoomRight",1.36,-1.39),("RoomMid",0.,-1.94)):
        boards=[(a,b,rng.uniform(2.118,2.14),rng.choice(OAK))
                for a,b in bond(rng,-.649,.638,7,.10)]
        battens=[rng.choice(OAK) for _ in range(2)]
        model(name,front,y,window,boards,battens)
        if name=="RoomLeft":
            model("RoomLeaf",leaf,boards,battens,stream=Random(9557))
    model("RoomPantry",pantry)
    model("RoomScreen",divider)
    model("RoomRug",matting)
    model("RoomRushes",litter)
    model("RoomAle",lambda m,r: cask(m,0,0))
    model("RoomDips",dips)
    model("RoomWard",ward)
    return models
