"""Police property room. Coordinates are shared with ValeArmory at the sill.

The wall collection is a single static stage prop. Each silhouette is an
original drawing with raised cast surfaces, wear, and a painted inventory
tag. There are no individual interactive items.
"""
from math import cos, sin, radians
from random import Random

from Keep import Carving

BLACK = "72_27_28_27"
DARK = "70_41_44_43"
IRON = "71_63_66_67"
EDGE = "71_99_104_102"
STEEL = "71_161_163_155"
WALNUT = "81_143_88_54"
KHAKI = "70_119_112_84"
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


class Cast:
    """Translate a two-dimensional illustration into shallow embossed layers."""
    def __init__(self,m,y,z,zoom=1.,angle=0):
        self.m=m
        self.y=y
        self.z=z
        self.c=zoom*.001*cos(radians(angle))
        self.s=zoom*.001*sin(radians(angle))

    def pt(self,u,v):
        return self.y+self.c*u-self.s*v,self.z+self.s*u+self.c*v

    def cut(self,paint,k,outline):
        points=[self.pt(u,v) for u,v in outline]
        cy=sum(y for y,z in points)/len(points)
        cz=sum(z for y,z in points)/len(points)
        face=4.57-k*.004
        self.m.loft([[(x,cy+(y-cy)*f,cz+(z-cz)*f) for y,z in points]
                     for x,f in ((4.616 if not k else face+.009,.97),
                                 (face+.0025,1.),(face,.985))],paint)

    def dot(self,u,v,r,paint,k=4):
        disc(self.m,4.57-k*.004,*self.pt(u,v),r*.001,paint,.0045*(k+1))

    def strip(self,paint,k,u,v,w,h):
        self.cut(paint,k,[(u,v),(u+w,v),(u+w,v+h),(u,v+h)])

    def roll(self,paint,u,v,w,r):
        a,b=self.pt(u,v),self.pt(u+w,v)
        self.m.tube([(4.582,*a),(4.582,*b)],r*.001,paint,14)

    def rest(self,u,v,small=False):
        y,z=self.pt(u,v)
        a=.018 if small else .027
        self.m.tablet(4.694,y,z-.038,.037,a+.01,.076,EDGE,.004)
        for h in (z-.025,z+.025):
            disc(self.m,4.673,y,h,.005,IRON)
        self.m.tube([(4.68,y,z),(4.601,y,z)],a*.42,BLACK,10,axis=(0,1,0))


def long_cast(m,y,z,number):
    # Each bay alternates lengths, finishes and periods. All relief work
    # stays within a closed-back, unmoving display mesh.
    p=Cast(m,y,z,[1.01,.93,.98,1.02,.91,1.][number],[1,-1,1,-1,0,-2][number])
    cut,strip=p.cut,p.strip
    trim=(WALNUT,BLACK,DARK,BLACK,KHAKI,"70_76_82_69")[number]
    p.rest(-317,-4)
    p.rest(196,6)
    if number in (0,3):
        cut(trim,0,[(-556,12),(-521,24),(-336,28),(-275,3),(-199,7),(-170,22),
                    (-149,-8),(-180,-32),(-224,-45),(-249,-86),(-267,-83),
                    (-281,-50),(-320,-48),(-536,-111),(-554,-110)])
        cut(BLACK,1,[(-559,17),(-537,21),(-535,-109),(-555,-113)])
        cut(IRON,0,[(-206,27),(-162,46),(21,46),(33,15),(19,-33),(-186,-35),(-207,-20)])
        cut(DARK,1,[(-197,7),(-149,33),(11,33),(13,-21),(-151,-25),(-188,-18)])
        p.roll(IRON,-8,29,572,17)
        p.roll(DARK,4,-4,391 if not number else 297,16)
        cut(trim,0,[(42,22),(280,22),(293,12),(288,-34),(277,-44),(56,-44),(39,-29)])
        for j in range(17):
            strip(IRON if number else "81_89_51_29",1,61+j*12,-33,4,49)
        cut(IRON,2,[(-179,-29),(-163,-65),(-123,-74),(-87,-65),(-77,-32),
                    (-85,-32),(-95,-59),(-123,-64),(-157,-58),(-169,-28)])
        cut(DARK,1,[(488,41),(510,58),(522,58),(523,41)])
        strip(EDGE,1,-112,14,82,9)
        if number:
            cut(DARK,0,[(-275,3),(-223,2),(-206,-56),(-231,-133),(-264,-127),(-248,-57)])
            strip(IRON,1,-126,44,144,14)
    else:
        compact=number in (1,5)
        start=-420 if compact else -488
        end=419 if compact else 522
        # Inked profile, shallow surface offsets and reflected edge lines.
        strip(IRON,0,start,1,-start-78,47)
        if number in (2,5):
            cut(trim,1,[(start,58),(-244,57),(-224,35),(-229,1),(start+94,-12),
                        (start+30,-81),(start,-88)])
            cut(DARK,2,[(start+17,5),(start+91,6),(start+24,-57)])
        else:
            cut(trim,1,[(start,62),(-266,62),(-231,45),(-231,-6),(-278,-17),
                        (start+32,-87),(start,-81)])
            cut(DARK,2,[(start+36,-50),(-325,-8),(start+31,-8)])
            strip(EDGE,2,start+66,17,117,14)
        strip(BLACK,3,start-6,-86,19,147)
        cut(IRON,0,[(-212,41),(-187,76),(85,76),(105,53),(98,-10),
                    (38,-20),(25,-54),(-22,-58),(-37,-21),(-148,-19),(-184,-7)])
        cut(DARK,1,[(-188,56),(-173,65),(81,65),(88,27),(63,9),(-171,10)])
        cut(trim,0,[(-150,-6),(-101,-11),(-136,-115),(-187,-113),(-165,-52)])
        cut(BLACK,1,[(-150,-32),(-119,-38),(-147,-101),(-174,-100)])
        cut(IRON,1,[(-110,-13),(-101,-55),(-52,-55),(-36,-8),(-28,-11),
                    (-46,-63),(-109,-63),(-119,-13)])
        if number==5:
            cut(DARK,0,[(-20,-28),(22,-29),(21,-112),(6,-165),(-12,-194),(-42,-184),(-24,-119)])
        else:
            cut(IRON,0,[(-26,-28),(34,-29),(49,-120),(76,-179),(16,-201),(-9,-152)])
            for j in range(3):
                cut(DARK,1,[(-13+j*14,-62),(-7+j*14,-62),(9+j*14,-136),
                            (29+j*14,-175),(22+j*14,-178),(2+j*14,-139)])
        p.roll(IRON,74,34,end-74,15)
        p.roll(DARK,end-49,34,62,19)
        length=183 if compact else 284
        cut(trim,0,[(82,69),(81+length,69),(99+length,57),(103+length,9),
                    (89+length,-4),(83,-4)])
        strip(EDGE,1,89,53,length-7,4)
        for j in range(0,length-18,16):
            strip(BLACK,1,98+j,17,9,19 if compact else 11)
            strip(IRON,1,98+j,38,9,8)
        strip(IRON,1,-179,70,284,10)
        strip(EDGE,1,-111,39,94,14)
        strip(BLACK,2,-102,43,84,9)
        cut(IRON,1,[(end-111,46),(end-88,94),(end-74,94),(end-65,45),
                    (end-74,45),(end-83,82),(end-100,46)])
        if number==2:
            strip(DARK,1,-153,80,22,36)
            strip(DARK,1,-49,80,22,36)
            p.roll(BLACK,-220,121,302,23)
            for u,r,w in ((-229,32,57),(-152,27,21),(-49,27,21),(35,35,64)):
                p.roll(IRON,u,121,w,r)
        elif number in (1,4):
            cut(DARK,0,[(-127,78),(-114,130),(-87,143),(-41,139),(-29,83)])
            strip(IRON,1,-113,91,66,32)
            p.dot(-80,105,12,BLACK)
        else:
            strip(IRON,1,-152,77,33,22)
    for u,v in [(-164,-8),(-38,-6),(-303,14),(-87,9)]:
        p.dot(u,v,5,EDGE)
        p.dot(u,v,2,BLACK,5)
    # Folded canvas ID band around the end of one exhibit.
    if number in (1,3):
        strip("74_179_158_107",3,-394,-18,33,53)
        strip(INK,4,-386,1,21,6)


def short_cast(m,y,z,i):
    a=Cast(m,y,z,1.14,[0,1,-2,2,-1,1][i])
    a.rest(-60,23,True)
    a.rest(53,22,True)
    bright=i in (2,3)
    coat=EDGE if bright else IRON
    a.cut(DARK,0,[(-124,21),(119,21),(116,-7),(-17,-11),(-44,-105),
                  (-102,-102),(-74,-24),(-86,-4),(-126,0)])
    a.cut(BLACK,1,[(-76,-13),(-30,-22),(-51,-94),(-95,-93)])
    a.cut(coat,0,[(-73,-15),(-42,-18),(-2,-41),(22,-32),(23,1),(32,0),(29,-38),
                  (4,-50),(-21,-47),(-57,-21)])
    if i in (3,5):
        a.roll(coat,-15,22,157,17)
        a.strip(IRON,1,-13,-2,121,21)
        a.strip(IRON,1,-78,24,113,26)
        a.cut(WALNUT if i==3 else BLACK,2,[(-86,-10),(-48,-20),(-40,-88),(-52,-108),
                                             (-106,-94),(-98,-65)])
        a.strip(coat,2,-64,-10,82,51)
        for j in range(3):
            a.strip(DARK,3,-55+j*23,7,13,28)
    else:
        a.cut(STEEL if bright else IRON,1,[(-105,12),(-99,50),(126,50),(126,13)])
        a.strip(DARK if bright else EDGE,2,-93,14,205,4)
        a.strip(IRON,1,97,48,14,9)
        a.strip(DARK,1,-89,47,26,9)
        a.strip(BLACK,2,-104,-106,60,9)
        for j in range(8):
            a.strip(DARK,2,-94+j*5,21,2,22)
        for j in range(7):
            a.strip(IRON,2,-81+j*2,-84+j*7,26,2)
    a.dot(-61,-37,4,EDGE)
    a.dot(-78,-81,3,EDGE)


def blade_cast(m,y,i):
    a=Cast(m,y,1.914,1.32,[0,2,-1,1,-2,0][i])
    # Alternating polished steel highlights and darkened flats.
    shapes=[
        [(-21,0),(-20,157),(-1,217),(19,142),(19,0)],
        [(-20,0),(-23,159),(-17,204),(15,157),(21,82),(19,0)],
        [(-17,0),(-17,134),(4,179),(15,125),(18,0)],
        [(-27,0),(-25,165),(-4,218),(19,162),(21,0)],
        [(-18,0),(-18,168),(14,129),(21,72),(17,0)],
        [(-22,0),(-24,152),(-7,204),(23,135),(19,0)]]
    outline=shapes[i]
    a.rest(0,-72,True)
    a.rest(0,64,True)
    a.cut(IRON if i%2 else EDGE,0,outline)
    a.cut(STEEL,1,[(7,5),(7,115)]+outline[2:])
    a.cut(DARK,0,[(-20,7),(20,7),(18,-132),(12,-148),(-14,-148),(-19,-132)])
    a.cut([BLACK,WALNUT,KHAKI,DARK,WALNUT,BLACK][i],1,
          [(-15,-19),(16,-19),(15,-125),(10,-137),(-13,-137),(-16,-125)])
    a.strip(IRON,2,-33,-11,66,13)
    if i in (0,3,5):
        for k in range(8):
            a.strip(BLACK,2,-18,-37-k*11,37,4)
    else:
        for v in (-36,-111):
            a.dot(0,v,4,STEEL)
    a.strip(EDGE,2,-19,-147,38,8)


def build():
    frame=Carving()
    cabinet(frame)
    wall=Carving()
    for i,y in enumerate(BAYS[:2]):
        for j,z in enumerate((2.056,1.558,1.062)):
            long_cast(wall,y,z,i*3+j)
            tag(frame,4.705,y-.533,z-.196,11*i+j)
    for j in range(2):
        for i in range(3):
            y=BAYS[2]+(i-1)*.439
            z=1.02+.385*j
            short_cast(wall,y,z,i+j*3)
            tag(frame,4.705,y,z-.198,30+i+j*3)
    for i in range(6):
        y=BAYS[2]+(i-2.5)*.201
        blade_cast(wall,y,i)
        tag(frame,4.705,y,1.634,73+i)
    return {"ValeCabinet":[frame.finish("Police stores")],
            "ValeDisplay":[wall.finish("Collection")]}
