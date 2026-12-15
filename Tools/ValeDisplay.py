"""Police property room. Coordinates are shared with ValeArmory at the sill.

Only the cabinet, mounts and labels live here. WyndRooms.cpp places the
four reusable exhibits relative to the same origin.
"""
from random import Random

from Keep import Carving

BLACK = "72_27_28_27"
DARK = "70_41_44_43"
IRON = "71_63_66_67"
EDGE = "71_99_104_102"
STEEL = "71_161_163_155"
GREEN = "70_67_79_73"
NAVY = "70_36_49_63"
DOVE = "70_123_135_129"
PAPER = "74_227_219_190"
INK = "74_33_38_40"
BAYS = (-1.492,0.,1.492)


def graphic(m,x,y,z,shape,paint,depth=.002):
    """Ink or enamel in the YZ plane, facing the entrance (-X)."""
    m.loft([[(x+t,y+u,z+v) for u,v in shape] for t in (depth,0)],paint)


def disc(m,x,y,z,r,paint,depth=.006,n=12):
    m.tube([(x+depth,y,z),(x,y,z)],r,paint,n,axis=(0,1,0))


def tag(m,x,y,z,seed):
    rng=Random(seed)
    m.tablet(x+.003,y,z-.032,.007,.136,.064,EDGE,.002)
    m.tablet(x-.001,y,z-.026,.003,.122,.052,PAPER,.001)
    for i in range(15):
        w=rng.uniform(.0013,.0041)
        m.tablet(x-.003,y-.046+i*.0064,z-.001,.0017,w,.019-.002*(i%3),INK,.0002)
    for i in range(3):
        m.tablet(x-.003,y-.039+.037*i,z-.018,.0015,rng.uniform(.019,.032),.005,INK,.0002)


def header(m):
    # Screenprinted, folded and bolted in place. The letter counters have
    # small breaks so the stencil remains legible under raking light.
    glyph={
        "P":[[(0,0),(0,10),(6,10),(7.5,8.5),(7.5,5),(6,3.5),(3,3.5),(3,5.5),
              (5.3,5.5),(5.3,8),(2.2,8),(2.2,0)]],
        "O":[[(3.7,0),(1.5,0),(0,1.5),(0,8.5),(1.5,10),(3.7,10),(3.7,8),
              (2.2,8),(2.2,2),(3.7,2)],[(4.3,0),(6.5,0),(8,1.5),(8,8.5),
              (6.5,10),(4.3,10),(4.3,8),(5.8,8),(5.8,2),(4.3,2)]],
        "L":[[(0,0),(0,10),(2.2,10),(2.2,2),(7,2),(7,0)]],
        "I":[[(0,0),(0,10),(2.3,10),(2.3,0)]],
        "C":[[(8,3.6),(8,1.5),(6.5,0),(1.5,0),(0,1.5),(0,8.5),(1.5,10),(6.5,10),
              (8,8.5),(8,6.4),(5.8,6.4),(5.8,8),(2.2,8),(2.2,2),(5.8,2),(5.8,3.6)]],
        "E":[[(0,0),(0,10),(7,10),(7,8),(2.2,8),(2.2,6),(6.5,6),(6.5,4),(2.2,4),(2.2,2),(7,2),(7,0)]]}
    m.tablet(4.408,0,2.402,.052,1.21,.32,STEEL,.009)
    m.tablet(4.38,0,2.412,.009,1.19,.30,NAVY,.004)
    for ch,y in zip("POLICE",(-25,-15.8,-6.1,2.4,6.6,16.3)):
        for shape in glyph[ch]:
            graphic(m,4.374,0,2.477,[((a+y)*.017,b*.017) for a,b in shape],"74_231_228_209")
    for y in (-.558,.558):
        for z in (2.452,2.672):
            disc(m,4.371,y,z,.011,EDGE,.012,8)


def pull(m,y,z):
    # Bent tubular drawer pulls with die-cast feet.
    for s in (-1,1):
        m.tablet(4.415,y+s*.097,z-.023,.027,.027,.046,STEEL,.004)
    m.tube([(4.422,y-.097,z),(4.368,y-.097,z),(4.357,y-.083,z),
            (4.357,y+.083,z),(4.368,y+.097,z),(4.422,y+.097,z)],.01,EDGE,10,axis=(0,0,1))


def cabinet(m):
    # A painted steel carcass with brushed drawer lips and slotted inserts.
    m.tablet(4.907,0,-.02,.29,5.42,3.06,"79_163_162_148")
    m.tablet(4.734,0,0,.39,5.19,.65,IRON)
    m.tablet(4.614,0,.116,.365,5.07,.509,DARK,.007)
    m.tablet(4.595,0,.607,.481,5.17,.057,EDGE,.009)
    m.tablet(4.59,0,.646,.487,5.17,.041,GREEN,.005)
    m.tablet(4.649,0,2.346,.416,5.08,.429,GREEN,.009)
    m.tablet(4.634,0,2.756,.453,5.13,.052,EDGE,.007)
    for i,y in enumerate(BAYS):
        m.tablet(4.759,y,.66,.097,1.493,1.735,"76_153_157_145",.003)
        for j in (-1,1):
            v=y+.714*j
            m.tablet(4.628,v,.676,.194,.051,1.701,DOVE,.003)
            for k in range(13):
                h=.734+.13*k
                m.tablet(4.528,v,h,.011,.016,.045,DARK,.002)
            v=y+.372*j
            m.tablet(4.439,v,.135,.066,.731,.449,GREEN,.008)
            m.tablet(4.418,v,.155,.035,.687,.415,"70_86_98_88",.007)
            tag(m,4.399,v-.207,.476,98+i+j)
            pull(m,v,.475)
            disc(m,4.387,v+.249,.477,.022,STEEL,.019)
            disc(m,4.385,v+.249,.477,.014,IRON)
            m.tablet(4.383,v+.249,.47,.005,.004,.017,BLACK,.001)
            for k in range(3):
                m.tablet(4.398,v,.211+.038*k,.016,.353,.016,DARK,.002)
                m.tablet(4.389,v,.222+.038*k,.027,.364,.017,GREEN,.004)
        if i!=1:
            for j in (-1,1):
                for k in range(4):
                    v=y+j*.28
                    m.tablet(4.44,v,2.464+.048*k,.025,.393,.021,DARK,.003)
                    m.tablet(4.431,v,2.477+.048*k,.042,.402,.023,GREEN,.005)
        for h in (.688,2.326):
            m.tablet(4.587,y,h,.323,1.48,.038,EDGE,.004)
    for y in (-2.238,-.746,.746,2.238):
        m.tablet(4.597,y,.662,.304,.058,1.765,GREEN,.006)
        for z in (.763,1.48,2.255):
            disc(m,4.439,y,z,.013,EDGE,.011,8)
    # Dark mesh returns close the corner gaps.
    for sign in (-1,1):
        y=sign*2.405
        m.tablet(4.64,y,.129,.453,.291,2.65,GREEN,.008)
        m.tablet(4.409,y,.746,.034,.224,1.55,DARK,.004)
        for i in range(8):
            v=y+.027*(i-3.5)
            m.tablet(4.386,v,.764,.013,.008,1.507,EDGE,.002)
        for i in range(36):
            m.tablet(4.386,y,.777+i*.042,.013,.217,.006,EDGE,.001)
    header(m)


def stamp(m,y,z,index):
    # Stamped brass tags with separate dark digits beneath each display.
    x=4.66
    m.tablet(4.686,y,z-.039,.057,.161,.078,IRON,.005)
    m.tablet(x-.003,y,z-.035,.007,.152,.07,"71_175_156_108",.002)
    m.tablet(x-.007,y,z-.029,.003,.142,.058,"74_197_191_166",.001)
    for s in (-1,1):
        disc(m,x-.014,y+.062*s,z,.004,EDGE)
    spans=((0,2,2,.37),(1,1,.37,2),(1,-1,.37,2),
           (0,-2,2,.37),(-1,-1,.37,2),(-1,1,.37,2),(0,0,2,.37))
    digits=("012345","12","01643","01623","5612","05623","056432","012","0123456","015623")
    for v,d in ((-.039,index//10),(-.015,index%10)):
        for k in digits[d]:
            u,t,w,h=spans[int(k)]
            m.tablet(x-.009,y+v+u*.008,z+(t-h/2)*.008,.002,.008*w,.008*h,INK,.0003)
    rng=Random(index)
    for i in range(11):
        u=y+.008+i*.0042
        m.tablet(x-.009,u,z-.003,.002,rng.uniform(.001,.0031),.022,INK,.00022)
    m.tablet(x-.009,y+.029,z-.016,.002,.042,.005,INK,.00028)


def peg(m,y,z,narrow=False,front=4.612):
    # Rolled edges and dark felt on each raised support. Everything here
    # remains attached to the backing sheet when an exhibit is moved.
    w=.026 if narrow else .037
    m.tablet(4.702,y,z-.049,.022,w,.098,EDGE,.003)
    for h in (z-.036,z+.036):
        disc(m,4.686,y,h,.006,IRON,.008,10)
        disc(m,4.685,y,h,.002,BLACK,.003,6)
    m.tube([(4.699,y,z),(4.677,y,z),(4.639,y,z),(4.622,y,z)],
           [.013,.012,.009,.009],IRON,14,axis=(0,0,1))
    m.tube([(4.642,y,z),(4.63,y,z),(front,y,z)],
           [.011,.014,.011],BLACK,16,axis=(0,0,1))


def build():
    frame=Carving()
    cabinet(frame)
    mounts=Carving()
    for i,y in enumerate(BAYS[:2]):
        for j in range(3):
            z=2.056-j*.498
            for u in ((-.31,.244) if not i else (-.207,.171)):
                peg(mounts,y+u,z+.049)
            stamp(mounts,y-.55,z-.159,i*3+j+1)
    for i,y in enumerate((1.17,1.814)):
        for j in range(2):
            z=1.035+j*.398
            for u in (-.124,.088):
                peg(mounts,y+u,z+.046,True)
            stamp(mounts,y,z-.148,7+i+2*(1-j))
    for i in range(6):
        y=1.492+(i-2.5)*.201
        peg(mounts,y,1.889,True)
        peg(mounts,y,2.039,True,4.620)
        stamp(mounts,y,1.732,11+i)
    return {"ValeCabinet":[frame.finish("Police stores")],
            "ValeDisplay":[mounts.finish("Mounts and labels")]}
