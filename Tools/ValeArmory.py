"""High Wynd station stores. Metres from the door wall, +X into the room.

The blockwork and floor share the cabinet's origin. Preserve the gap beneath
the existing oak door and the seat of each wall fitting in WyndRooms.cpp.
"""
from math import cos, sin, tau
from random import Random

from Keep import Carving


JAMB = -1.36
BLACK = "72_34_36_35"
RUBBER = "72_51_54_51"
INK = "74_36_38_36"
COVER = "70_140_145_136"
GREEN = "70_70_91_86"
LIP = "70_60_73_69"
STEEL = "71_117_120_119"
ALLOY = "71_165_167_158"
BRASS = "71_172_133_79"
RUST = "74_108_73_48"
PORCELAIN = "70_213_211_190"
LIGHT = "73_255_250_229"
LOW = ("79_91_118_111","79_89_115_109","79_94_120_114","79_95_122_115")
HIGH = ("79_191_190_174","79_197_195_178","79_193_192_176","79_200_198_183")


def floor(m, rng):
    # Trowelled concrete with narrow saw cuts and a hard rubber mat just
    # inside the sill. Its ribs lie well below the swept door's bottom edge.
    m.tablet(2.49,0,-.16,4.98,5.34,.137,"80_66_65_58",.002)
    for i in range(3):
        for j in range(3):
            shade = rng.choice(("80_116_115_107","80_120_119_111","80_117_116_109"))
            m.tablet(.83+i*1.66,(j-1)*1.78,-.041,1.657,1.777,.041,shade,.0018)
    m.tablet(.761,JAMB,-.008,.973,1.295,.019,BLACK,.006)
    for i in range(46):
        m.tablet(.308+i*.0201,JAMB,.009,.015,1.236,.006,RUBBER,.002)


def masonry(m,rng,x,y,dx,dy,length,high=False):
    """Lay a running bond along the wall. Each block has a tucked mortar joint
    and a shallow bevel on the exposed face. The room is to the right in XY.
    """
    def slab(offset,z,depth,h,paint):
        m.tablet(x+dx*length/2+dy*offset,y+dy*length/2-dx*offset,z,
                 length if dx else depth,depth if dx else length,h,paint,.002)

    if not high:
        slab(-.059,-.03,.18,1.03,"79_70_94_87")
        slab(.041,-.012,.033,.126,LIP)
        slab(.051,.098,.023,.019,GREEN)
        slab(.038,.985,.019,.032,GREEN)
    bottom=2.291 if high else 1.
    slab(-.059,bottom,.18,2.951-bottom,"79_160_159_143")
    for row in range(11 if high else 0,15):
        z=max(2.291,row*.2) if high else row*.2
        top=(row+1)*.2
        # Start one block off the edge to get full and half blocks on
        # alternating courses, cutting the last one against each return.
        a = -.20 if row%2 else 0.
        while a<length-.001:
            u,v=max(0,a)+.003,min(a+.40,length)-.003
            a+=.40
            if v-u < .012:
                continue
            face = rng.uniform(.035,.037)
            m.loft([[(x+dx*t+dy*d,y+dy*t-dx*d,h) for t,h in
                     ((u+b,z+.003+b),(v-b,z+.003+b),
                      (v-b,top-.003-b),(u+b,top-.003-b))]
                    for d,b in ((.005,0),(face-.002,0),(face,.002))],
                   rng.choice(HIGH if row>=5 else LOW))


def face_bolt(m,x,y,z,metal=STEEL,r=.006):
    m.tube([(x-.006,y,z),(x+.001,y,z),(x+.003,y,z)],
           [r,r,r*.70],metal,8,axis=(0,1,0))


def entrance(m,rng):
    # The stop sits behind the moving strap hinges. The pintles align
    # exactly with ValeRoomLeaf, including its 58 mm bottom clearance.
    for side in (-1,1):
        y=JAMB+.798*side
        m.tablet(-.046,y,0,.354,.187,2.307,GREEN,.006)
        m.tablet(-.216,JAMB+.676*side,.012,.071,.141,2.198,BLACK,.004)
        m.tablet(.133,y,.004,.036,.178,2.309,LIP,.004)
        m.tablet(.152,y+.069*side,.005,.016,.026,2.302,GREEN,.004)
        m.tablet(.148,y-.071*side,.002,.019,.017,2.313,STEEL,.003)
        m.tablet(.155,y,.014,.015,.18,.264,STEEL,.003)
        for z in (.055,.246,.648,1.621,2.25):
            face_bolt(m,.162 if z<.28 else .15,y+.026*side,z)
        # Most chips sit on the low metal guards and the latch-side lip.
        for i in range(25):
            z=rng.uniform(.04,.95) if i<20 else rng.uniform(.96,1.27)
            x=.163 if z<.278 else .158
            m.tablet(x,y-side*rng.uniform(.064,.078),z,.002,rng.uniform(.002,.007),
                     rng.uniform(.004,.029),rng.choice((RUST,STEEL)),.0004)
    m.tablet(-.213,JAMB,2.109,.071,1.369,.173,BLACK,.006)
    m.tablet(.012,JAMB,2.159,.276,1.426,.155,LIP,.004)
    m.tablet(.15,JAMB,2.286,.021,1.772,.027,GREEN,.004)
    m.tablet(.026,JAMB,-.02,.45,1.413,.07,STEEL,.006)
    for x in (.131,.168,.205):
        m.tablet(x,JAMB,.043,.018,1.282,.009,RUBBER,.002)
    m.tablet(-.219,JAMB,-.016,.084,1.373,.102,BLACK,.009)
    for z in (.28,1.73):
        m.turn(.06,JAMB-.661,z-.021,[(0,.024),(.009,.031),(.026,.027),(.031,.013),
                                     (.178,.013),(.19,.023),(.201,.015)],LIP,16)
        m.tablet(.061,JAMB-.74,z-.018,.048,.163,.027,STEEL,.005)
    m.tube([(.105,JAMB+.737,1.052),(.186,JAMB+.737,1.052),
            (.186,JAMB+.737,1.184),(.105,JAMB+.737,1.184)],.01,STEEL,8,axis=(0,1,0))


def clock(m,y,z):
    # The dial faces +X. From the aisle the minute hand moves towards -Y.
    def disc(x,r,depth,paint,n=56):
        m.tube([(x,y,z),(x+depth,y,z)],r,paint,n,axis=(0,1,0))

    def stroke(x,t,r1,r2,w,paint):
        def point(r):
            return (x,y-r*sin(t),z+r*cos(t))
        m.tube([point(r1),point(r2)],w,paint,6)

    disc(.026,.216,.06,BLACK)
    disc(.08,.209,.012,STEEL)
    disc(.085,.201,.009,BLACK)
    disc(.093,.192,.004,"74_229_225_202")
    for i in range(60):
        major = i%5==0
        stroke(.097,tau*i/60,.15 if major else .171,.183,.006 if major else .0017,INK)
    stroke(.105,tau*10.15/12,-.021,.106,.009,INK)
    stroke(.115,tau*9/60,-.027,.156,.006,INK)
    stroke(.123,tau*32/60,-.046,.173,.0023,"74_138_53_39")
    disc(.096,.014,.032,INK,16)
    disc(.125,.006,.005,BRASS,12)


def switchgear(m):
    # Painted steel consumer unit, worn brass label holder and cable drops.
    m.tablet(.099,.48,1.033,.157,.568,.691,LIP,.01)
    m.tablet(.168,.48,1.043,.052,.559,.671,COVER,.006)
    m.tablet(.194,.48,1.465,.005,.197,.055,BRASS,.002)
    m.tablet(.197,.48,1.473,.003,.177,.039,"74_140_113_73",.001)
    for y in (.39,.57):
        face_bolt(m,.198,y,1.493,BRASS,.003)
    for z in (1.122,1.536):
        m.turn(.184,.756,z,[(0,.013),(.092,.013)],STEEL,10)
    for i in range(5):
        z=1.132+.032*i
        m.tablet(.195,.48,z,.003,.193,.011,BLACK,.001)
        m.tablet(.198,.48,z+.005,.013,.198,.007,COVER,.002)
    m.tube([(.187,.262,1.307),(.218,.262,1.307)],.017,STEEL,12,axis=(0,1,0))
    m.tablet(.212,.262,1.253,.016,.016,.062,BLACK,.003)
    for y in (.34,.46):
        m.turn(.075,y,.025,[(0,.018),(1.051,.018)],STEEL,10)
        for z in (.202,.791,1.008):
            m.turn(.075,y,z,[(0,.023),(.029,.023)],COVER,10)
            m.tablet(.05,y,z,.049,.044,.028,GREEN,.002)
    for i in range(3):
        y=.898+i*.071
        m.tube([(.115,.716,1.24+.13*i),(.115,y-.045,1.24+.13*i),
                (.115,y-.012,1.261+.13*i),(.115,y,1.302+.13*i),(.115,y,2.938)],.017,STEEL,10)
    for h in (1.678,2.287,2.65):
        m.tablet(.074,.969,h,.103,.264,.032,GREEN,.004)
        m.tablet(.129,.969,h,.016,.267,.032,ALLOY,.003)
        for y in (.859,1.079):
            face_bolt(m,.137,y,h)
    # Wall switch at hand height beside the door.
    m.tablet(.067,-.235,1.175,.08,.132,.151,COVER,.006)
    m.tablet(.108,-.235,1.182,.009,.122,.137,PORCELAIN,.003)
    m.tablet(.116,-.235,1.222,.02,.035,.058,RUBBER,.003)
    for y in (-.28,-.19):
        face_bolt(m,.113,y,1.25,STEEL,.004)
    m.turn(.065,-.235,1.318,[(0,.012),(1.62,.012)],COVER,10)
    for z in (1.656,2.277):
        m.tablet(.059,-.235,z,.048,.06,.021,STEEL,.002)


def hooks(m):
    m.tablet(.055,1.829,1.567,.054,1.117,.152,GREEN,.005)
    for i in range(5):
        y=1.396+i*.217
        m.tablet(.085,y,1.579,.013,.048,.118,STEEL,.004)
        for z in (1.595,1.681):
            face_bolt(m,.092,y,z,ALLOY,.004)
        for z,w,h in ((1.616,.078,.019),(1.656,.105,.074)):
            x=.087+w
            m.tube([(.087,y,z),(x-.025,y,z),(x-.008,y,z+.005),
                    (x,y,z+h),(x-.002,y,z+h+.012),(x-.003,y,z+h+.016)],
                   [.008,.007,.007,.008,.012,.008],ALLOY,10,axis=(0,1,0))


def pipework(m):
    # High heating pipe and return, clamped to the side wall above the
    # lockers. The smaller steel conduit serves the bench opposite.
    for y,r,paint in ((-2.469,.044,COVER),(-2.569,.027,STEEL),(2.56,.019,COVER)):
        axis=(0,1,0)
        m.tube([(.108,y,-.001),(.108,y,2.455),(.134,y,2.526),
                (.192,y,2.578),(.262,y,2.601),(4.519,y,2.601)],r,paint,16,axis=axis)
        for z in (.206,1.081,2.239):
            m.turn(.108,y,z,[(0,r+.005),(.032,r+.005)],STEEL,16)
            m.tablet(.062,y,z,.077,.041,.032,GREEN,.004)
        for x in (.312,1.607,3.032,4.023):
            m.tube([(x-.026,y,2.601),(x+.026,y,2.601)],r+.007,STEEL,16,axis=axis)
    for x in (.312,1.607,3.032,4.023):
        m.tablet(x,-2.511,2.538,.049,.285,.017,LIP,.003)
        m.tablet(x,-2.615,2.492,.049,.065,.125,LIP,.004)
        m.tablet(x,2.601,2.569,.038,.133,.021,STEEL,.003)
    # Galvanised duct, with sheet seams, flange collars and a pressed grille.
    m.tablet(2.248,2.215,2.584,4.442,.417,.255,"71_139_143_139",.008)
    for x in (.205,1.395,2.713,3.962):
        m.tablet(x,2.215,2.574,.029,.438,.277,STEEL,.004)
        m.tablet(x,2.215,2.551,.047,.528,.024,LIP,.003)
        for y in (1.971,2.461):
            m.turn(x,y,2.537,[(0,.012),(.027,.012),(.028,.006),(.401,.006)],STEEL,8)
    m.tablet(.791,2.006,2.601,.93,.067,.219,COVER,.008)
    m.tablet(.791,1.971,2.625,.861,.015,.172,BLACK,.002)
    for i in range(8):
        m.tablet(.791,1.961,2.634+.02*i,.854,.023,.009,ALLOY,.002)
    for x in (.386,.79,1.196):
        m.tablet(x,1.956,2.615,.014,.02,.187,STEEL,.002)


def fluorescent(m,x,y,length):
    # Enamel reflector with turned lips, ceramic holders and a pair of
    # ageing full-length fluorescent tubes. Mounted below the concrete slab.
    end=length/2
    m.tablet(x,y,2.842,.159,length,.06,COVER,.005)
    m.tablet(x,y,2.831,.238,length-.003,.017,PORCELAIN,.003)
    for s in (-1,1):
        m.tablet(x,y+s*(end-.171),2.894,.096,.05,.075,STEEL,.004)
        m.loft([[(x+s*a,v,z) for a,z in ((.114,2.847),(.167,2.778),(.16,2.776),(.108,2.84))]
                for v in (y-end,y+end)],PORCELAIN)
        m.tablet(x+.163*s,y,2.772,.012,length,.013,COVER,.002)
        u=x+s*.064
        m.tube([(u,y-end+.037,2.796),(u,y+end-.037,2.796)],.017,LIGHT,16)
        for side in (-1,1):
            v=y+side*(end-.022)
            m.tablet(u,v,2.773,.048,.037,.071,PORCELAIN,.004)
            m.tube([(u,v-.029,2.796),(u,v+.029,2.796)],.019,STEEL,12)


def ceiling(m):
    m.tablet(2.49,0,2.927,4.98,5.37,.115,"79_125_124_113",.003)
    for i in range(5):
        m.tablet(.498+i*.996,0,2.917,.992,5.34,.061,"79_168_166_151",.002)
    for x,count,length in ((1.91,2,1.1),(3.68,3,3.8/3)):
        for i in range(count):
            fluorescent(m,x,(i-(count-1)*.5)*length,length-.008)
        m.tube([(x,-2.65,2.899),(x,2.618,2.899)],.011,STEEL,10)
        for y in (-2.098,-1.346,1.346):
            m.tablet(x,y,2.88,.061,.022,.063,COVER,.002)


def build():
    rng=Random(713)
    m=Carving()
    floor(m,rng)
    masonry(m,rng,0,-2.67,0,1,2.67+JAMB-.85)
    masonry(m,rng,0,JAMB+.85,0,1,2.67-JAMB-.85)
    masonry(m,rng,0,JAMB-.85,0,1,1.7,True)
    masonry(m,rng,0,2.67,1,0,4.98)
    masonry(m,rng,4.98,-2.67,-1,0,4.98)
    masonry(m,rng,4.98,2.67,0,-1,5.34)
    entrance(m,rng)
    clock(m,.46,2.168)
    switchgear(m)
    hooks(m)
    pipework(m)
    ceiling(m)
    return {"ValeArmory":[m.finish("ValeArmory")]}
