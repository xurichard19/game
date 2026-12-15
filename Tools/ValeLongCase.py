"""The long prop in the police cabinet. Original single-piece game art.

The broad faces are finished on both sides, with local +Z up and the long
axis along Y. Shapes use a common drawing grid, centred and scaled to metres
at export. The casts are closed at both ends, including the glass details.
"""
from math import cos, hypot, sin, tau
from random import Random

from Keep import Carving


COAL = "82_47_51_53"
BLACK = "84_31_32_32"
SLATE = "82_68_73_76"
PATINA = "82_90_96_96"
NICKEL = "83_155_159_155"
OLIVE = "84_106_103_82"
SHADE = "84_73_73_61"
RUBBER = "85_41_42_41"
GRIP = "85_63_62_55"
INK = "86_212_204_174"
SHADOW = "86_17_18_19"
GLASS = "82_44_74_82"


def edge(points, width):
    """Inset the outline to catch a thin highlight on the curved corners."""
    ccw=sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))>0
    amount=width if ccw else -width
    for i,(y,z) in enumerate(points):
        a,b=points[i-1]
        c,d=points[(i+1)%len(points)]
        l,r=hypot(a-y,b-z),hypot(c-y,d-z)
        ny,nz=(b-z)/l,(y-a)/l
        oy,oz=(z-d)/r,(c-y)/r
        w=amount/max(.48,1+ny*oy+nz*oz)
        yield y+w*(ny+oy), z+w*(nz+oz)


def volume(m,paint,half,points,r=1.5,x=0):
    lip=list(edge(points,r))
    m.loft([[(x+t,y,z) for y,z in verts] for t,verts in
            [(-half,lip),(r-half,points),(half-r,points),(half,lip)]],paint)


def medallion(m,x,y,z,r,paint,n=16):
    s=1 if x>0 else -1
    m.tube([(x-s*1.4,y,z),(x-s*.45,y,z),(x,y,z)], [r,r,.9*r],paint,n,axis=(0,1,0))


def stud(m,x,y,z,r=3):
    s=1 if x>0 else -1
    medallion(m,x+s*.4,y,z,r*1.24,BLACK)
    medallion(m,x+s*1.1,y,z,r,NICKEL)
    medallion(m,x+s*1.4,y,z,r*.51,SHADOW,6)


def spine(m,z,sections,paint,n=24):
    m.tube([(0,t,z) for t,_ in sections],[r for _,r in sections],paint,n)


def sweep(m,rows,paint,corner=.26):
    """Bevel all four long edges of a varying-width rounded rectangle."""
    def ring(y,z,rx,rz):
        r=min(rx,rz)*corner
        return [(sx*(rx-r)+r*cos(t),y,z+sz*(rz-r)+r*sin(t))
                for j,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for t in (j*tau/4,(j+.5)*tau/4,(j+1)*tau/4)]
    m.loft([ring(*row) for row in rows],paint)


def rear(m):
    spine(m,0,[(-334,16),(-199,16),(-194,18),(-174,18)],SLATE)
    for y in (-229,-212,-206):
        spine(m,0,[(y,16),(y+1,18),(y+5,18),(y+6,16)],COAL)
    sweep(m,[(-451,0,22,24),(-439,0,26,27),(-369,0,27,27),(-296,1,24,25),
             (-275,1,21,23),(-265,1,18,20)],OLIVE,.72)
    volume(m,SHADE,21,[(-459,23),(-422,21),(-385,-9),(-369,-26),(-417,-103),
                         (-432,-111),(-463,-107)],3)
    volume(m,OLIVE,17,[(-445,-90),(-418,-96),(-329,-48),(-287,-28),(-283,-15),
                        (-301,-14),(-309,-28),(-432,-82)],2.5)
    volume(m,RUBBER,24,[(-473,20),(-466,26),(-451,26),(-452,-107),(-471,-107),(-477,-101)],3)
    for j in range(13):
        z=-97+j*9
        m.tablet(0,-476+(z+97)*.029,z,40,6,4.8,BLACK,1.1)
    for s in (-1,1):
        volume(m,SHADE,2,[(-442,13),(-323,14),(-306,10),(-302,-5),(-439,-7)],1,s*25.5)
        volume(m,OLIVE,2,[(-443,-8),(-394,-15),(-398,-33),(-438,-83)],1,s*21)
        m.tablet(s*23,-430,-52,2,9,29,BLACK,.48)
        stud(m,s*23,-414,-29,3.9)
        for y in (-417,-322):
            stud(m,s*27,y,4,2.8)
        for j in (0,1,5,6):
            m.tablet(s*27.6,-406+j*13,-4,1.9,4,13,OLIVE,.54)


def below(m):
    # Split the silhouette with negative space beneath the main casting.
    volume(m,RUBBER,16,[(-155,-26),(-107,-32),(-112,-58),(-145,-133),
                        (-145,-142),(-149,-145),(-188,-136),(-190,-131),
                        (-182,-121),(-161,-73),(-154,-51)],3)
    volume(m,BLACK,17,[(-191,-137),(-189,-129),(-145,-138),(-145,-147)],1.5)
    volume(m,COAL,9,[(-117,-42),(-103,-69),(-98,-73),(-43,-74),(-31,-42),
                     (-24,-42),(-36,-76),(-42,-80),(-101,-79),(-108,-74),(-128,-46)],1.1)
    volume(m,SLATE,4,[(-90,-43),(-92,-57),(-89,-66),(-83,-72),(-88,-70),
                       (-94,-65),(-98,-55),(-98,-43)],.7)
    for s in (-1,1):
        volume(m,GRIP,2,[(-151,-60),(-124,-60),(-151,-128),(-177,-122)],1.2,s*16)
        for j in range(7):
            u,v=-149-j*3.7,-68-j*8
            volume(m,BLACK,1.1,[(u,v),(u+21,v-1),(u+20,v-4),(u-1,v-3)],.58,s*17.8)
    volume(m,COAL,15,[(-30,-30),(34,-31),(42,-95),(54,-138),(74,-176),
                       (71,-181),(9,-200),(-8,-164),(-23,-106)],2.6)
    volume(m,BLACK,17,[(1,-193),(71,-170),(77,-181),(8,-204)],1.6)
    volume(m,PATINA,17.5,[(5,-194),(74,-172),(75,-175),(5,-197)],.6)
    for s in (-1,1):
        for j in range(4):
            u=-18+14*j
            volume(m,SLATE,1.75,[(u,-73),(u+7,-73),(u+13,-113),(u+22,-145),
                                 (u+34,-170+4*j),(u+27,-173+4*j),
                                 (u+15,-147),(u+6,-115)],1,s*15.2)


def mid(m):
    volume(m,COAL,17,[(-203,8),(-194,23),(66,22),(77,10),(69,-22),(47,-33),
                      (41,-65),(-28,-69),(-38,-49),(-153,-49),(-166,-37),
                      (-198,-29)],2.6)
    sweep(m,[(-196,8,19,14),(-181,8,21,18),(57,8,21,18),(71,8,19,14)],SLATE,.6)
    volume(m,SLATE,19,[(-48,-23),(42,-21),(45,-29),(43,-61),(-30,-66),(-39,-40)],2)
    volume(m,PATINA,20,[(-35,-64),(42,-61),(43,-65),(-33,-69)],1)
    for s in (-1,1):
        m.tablet(s*18,-99,-39,3.8,104,22,SLATE,1.25)
        m.tablet(s*20,-63,-12,3,214,6,COAL,1)
        volume(m,PATINA,3.4,[(-162,-11),(-148,-7),(-136,10),(-141,14),(-161,10)],1.7,s*21)
        stud(m,s*24.2,-154,0,4.4)
        stud(m,s*19,-143,-32)
        stud(m,s*19,-60,-33)
        stud(m,s*19,33,-30,3.5)
        medallion(m,s*20,-103,-26,7.3,BLACK)
        medallion(m,s*21,-103,-26,6.3,PATINA,12)
        volume(m,COAL,2,[(-108,-25),(-103,-30),(-80,-37),(-78,-32),(-102,-22)],.9,s*21.2)
        # A shallow enamelled batch seal and a worn pair of inspection stripes.
        m.tablet(s*19.1,6,-54,2,30,18,"82_53_58_60",.6)
        for j in range(5):
            m.tablet(s*20.4,-5+j*5,-46,.94,1.8,5,INK,.23)
        for z,w in ((-49,21),(-52,15)):
            m.tablet(s*20.4,6,z,.98,w,1.25,INK,.24)
        for j in range(2):
            m.tablet(s*21.1,-122+j*4,2,1,2,12,"86_178_147_77",.28)
    m.tablet(-21,-45,-4,4,89,23,COAL,1.45)
    m.tablet(-23,-44,1,2,78,12,BLACK,.8)
    m.tablet(-24,-38,3,1.9,63,7,SLATE,.63)
    for y in (-66,-24):
        m.tablet(-23.5,y,-4,3,7,5,PATINA,.75)
    volume(m,SLATE,2.8,[(-73,-6),(-64,15),(10,15),(13,-2),(6,-6)],1.6,21)
    for y in (-54,-7):
        stud(m,23.5,y,5)
    m.tablet(0,-64,23,28,262,9,COAL,2)
    for j in range(25):
        m.tablet(0,-185+j*10,29,29,6,7,SLATE,1.1)


def upper(m):
    # Black glass, brass inspection paint and ribbed satin sheathing.
    m.tablet(0,-71,33,39,85,14,COAL,2.4)
    volume(m,SLATE,17,[(-110,46),(-94,62),(-47,63),(-33,46)],2.6)
    spine(m,77,[(-119,20),(-115,23),(-97,23),(-89,21),(-45,21),(-35,24),
                (-22,24),(-19,21)],COAL,36)
    for at,side in ((-119,-1),(-19,1)):
        spine(m,77,[(at,19),(at+side*2,18)],GLASS,32)
        for j in range(4):
            a=at-side*j*2.9
            spine(m,77,[(a-side,22.5),(a,24.2),(a+side*1.5,24.2)],SLATE,32)
    for s in (-1,1):
        medallion(m,s*21,-63,78,12,PATINA,22)
        m.tube([(s*18,-63,78),(s*24,-63,78),(s*25,-63,78)], [11,11,10],BLACK,24,axis=(0,1,0))
        medallion(m,s*26,-63,78,9,SLATE,24)
        for j in (-1,1):
            stud(m,s*19.4,-71+26*j,40,3.5)
    m.turn(0,-65,94,[(0,10),(9,11),(12,10)],SLATE,20)
    for z in (99,102):
        m.turn(0,-65,z,[(0,11),(1,11.6),(2,11)],BLACK,20)


def front(m):
    spine(m,1,[(58,16),(85,14),(387,14),(393,12),(439,12),(445,14),(458,14)],SLATE)
    sweep(m,[(67,0,21,22),(73,0,25,26),(95,0,25,26),(99,0,23,23)],COAL)
    for i in range(3):
        spine(m,0,[(70+i*8,28),(73+i*8,30),(75+i*8,30),(77+i*8,28)],COAL)
    sweep(m,[(91,0,23,25),(107,0,26,29),(327,0,26,29),(346,0,22,26)],OLIVE,.48)
    m.tablet(0,217,26,26,255,6,COAL,1)
    for j in range(23):
        m.tablet(0,98+10.6*j,31,28,6,5,PATINA,1.15)
    m.tablet(0,212,-33,24,222,7,SHADE,1.6)
    for j in range(18):
        m.tablet(0,110+12*j,-35,23,7,5,COAL,1.15)
    for s in (-1,1):
        for i in range(8):
            y=115+i*27
            for z in (8,-15):
                m.tablet(s*26,y,z,2.3,20,8,SHADE,.64)
                m.tablet(s*27,y,z+1.6,1.9,17,5,BLACK,.69)
            m.tablet(s*26.2,y,0,2.3,18,3.6,"84_125_120_95",.65)
        for j in range(16):
            m.tablet(s*26,109+14*j,-7,3,3.6,14,SHADE,1)
        m.tablet(s*26,316,-12,4,25,26,SHADE,1.5)
        stud(m,s*27.9,316,1,4.25)
    volume(m,COAL,10,[(339,-12),(363,-12),(369,16),(366,59),(358,63),(347,27)],2.6)
    m.tablet(0,362,54,24,14,11,SLATE,1.9)
    for s in (-1,1):
        stud(m,s*10,356,9)
    for y in (372,421,432):
        spine(m,1,[(y,13),(y+1,15),(y+5,15),(y+6,13)],COAL)
    spine(m,1,[(438,14),(442,17),(478,17),(482,15)],COAL,32)
    for i in range(10):
        t=tau*i/10
        x,z=16*cos(t),1+16*sin(t)
        m.tube([(x,450,z),(x,469,z)],1.9,BLACK,8)
    spine(m,1,[(476,17),(479,18),(481,17)],PATINA,32)
    spine(m,1,[(482,12),(483,11)],BLACK)


def lettering(m):
    # A faded stencilled lot number, worn topcoat and fine broken paint
    # where the exposed rim catches the light. Both faces read left to right.
    rng=Random(322)
    glyphs=(
        [(0,0),(0,9),(5,9),(6,8),(6,5.8),(5,4.5),(6,3.7),(6,1),
         (5,0),(2.4,0),(2.4,1.5),(4.3,1.5),(4.3,3.8),(2.4,3.8),(2.4,5.3),
         (4.3,5.3),(4.3,7.5),(1.6,7.5),(1.6,0)],
        [(0,0),(0,1.5),(4.3,1.5),(4.3,3.8),(1.8,3.8),(1.8,5.3),
         (4.3,5.3),(4.3,7.5),(0,7.5),(0,9),(5,9),(6,8),(6,5.8),
         (5,4.5),(6,3.7),(6,1),(5,0)],
        [(0,7),(2,9),(4,9),(4,0),(2.3,0),(2.3,7),(0,5.5)])
    for s in (-1,1):
        for index,glyph in enumerate(glyphs):
            path=[(-365-s*(index*9+y-11),z-1) for y,z in glyph]
            m.loft([[(x*s,y,z) for y,z in path] for x in (27.15,27.96)],INK)
        for j in range(14):
            y=-21+j*3.5
            m.tablet(s*19.05,y,-37,1.25,rng.uniform(.7,2.7),4.8,COAL,.19)
        for i in range(16):
            y,z=-164+10.7*i+rng.uniform(-2,2),rng.uniform(19.6,20.7)
            m.tablet(s*19.78,y,z,.91,rng.uniform(1.4,6),.62,PATINA,.13)
        for i in range(5):
            y=143+36*i+rng.uniform(-6,6)
            m.tablet(s*25.43,y,18.5,1.2,rng.uniform(4,9),.6,"84_136_130_108",.15)
        for j in range(8):
            t=j*tau/8
            medallion(m,s*26.25,-63+7*cos(t),78+7*sin(t),.66,PATINA,7)


def build():
    m=Carving()
    rear(m)
    below(m)
    mid(m)
    upper(m)
    front(m)
    lettering(m)
    centre=[(min(c)+max(c))*.5 for c in zip(*m.p)]
    m.p=[tuple((p[i]-centre[i])*.001 for i in range(3)) for p in m.p]
    return {"ValeLongCase":[m.finish("ValeLongCase")]}
