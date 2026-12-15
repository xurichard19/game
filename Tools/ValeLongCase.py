"""Original unmarked bronze long prop, aligned to the first-person pose.

The display, body and animated insert share a common origin. Draw in a
millimetre grid, convert once in pieces(). The large flat planes are solid
satin metal and the open rim has a thin edge of reflective blue glass.
"""
from math import cos, hypot, sin, tau
from random import Random

from ValeCompact import pieces


COAL = "82_39_43_45"
BLACK = "84_31_32_32"
SLATE = "82_59_63_66"
PATINA = "82_83_87_88"
NICKEL = "83_134_138_134"
GRAPHITE = "84_41_42_43"
SHADE = "84_33_33_34"
RUBBER = "85_41_42_41"
GRIP = "85_49_50_51"
SHADOW = "86_15_16_17"
GLASS = "93_38_70_87"
LACQUER = "82_29_32_33"
BRONZE = "94_134_105_77"
SAND = "94_148_120_90"
CUT = "94_104_79_54"
GILT = "94_179_148_110"
GLINT = "83_164_152_129"
WORN = "83_106_110_109"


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


def medallion(m,x,y,z,r,paint,n=16,depth=1.4):
    s=1 if x>0 else -1
    m.tube([(x-s*depth,y,z),(x-s*.45,y,z),(x,y,z)], [r,r,.9*r],paint,n,axis=(0,1,0))


def stud(m,x,y,z,r=3):
    s=1 if x>0 else -1
    medallion(m,x+s*.45,y,z,r*1.31,SHADOW)
    medallion(m,x+s*.79,y,z,r*1.13,PATINA)
    medallion(m,x+s*1.15,y,z,r*.93,COAL)
    medallion(m,x+s*1.4,y,z,r*.54,WORN,6)
    medallion(m,x+s*1.6,y,z,r*.41,SHADOW,6)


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


def printed(m,x,outline,paint,depth=.66):
    """Fine relief with a buried back, for small recesses and edge wear."""
    d=depth if x>0 else -depth
    m.loft([[(a,y,z) for y,z in outline] for a in (x-d,x)],paint)


def rounded(u,v,w,h,r=2,n=4,slope=0):
    """Trace the corners of a two-dimensional casting or recessed stamp."""
    r=min(r,w*.49,h*.49)
    return [(u+su*(w*.5-r)+r*cos(t)+slope*b,v+b)
            for i,(su,sv) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for k in range(n)
            for t in [(i+k/(n-1))*tau/4]
            for b in [sv*(h*.5-r)+r*sin(t)]]


def stroke(m,s,x,y,z,w,h,paint,r=1.2,depth=.82,slope=0):
    printed(m,s*x,rounded(y,z,w,h,r,3,slope),paint,depth)


def fillet(m,x,half,outline,paint,r=.87):
    """Double arc on the outside shoulder keeps the edge in the light."""
    lip=list(edge(outline,r))
    m.loft([[(x+d,y+(u-y)*t,z+(v-z)*t) for (y,z),(u,v) in zip(outline,lip)]
            for d,t in ((-half,1),(-half+.29*r,.29),(-half+r,0),
                        (half-r,0),(half-.29*r,.29),(half,1))],paint)


def recess(m,s,x,y,z,w,h,r,fill,lip,skew=0):
    """Smooth inset relief. Keep the light edge much thinner than the floor."""
    # Reserve straight segments between the arcs of even the thinnest
    # relief. A nearly closed return leaves slivers in the triangulated cap.
    inset=min(2.6,h*.67)
    m.loft([[(s*(x+d),u,v) for u,v in rounded(y,z,w-k,h-k,min(r,(h-k)*.41),4,skew)]
            for d,k in ((-.38,0),(.22,.22),(.31,.92),(-.34,inset))],lip,closed=True)
    stroke(m,s,x+.13,y,z,w-1.33,h-1.33,fill,min(r,(h-1.33)*.41),.87,skew)


def rear(m):
    # Open, tapered black silhouette with a low return at the foot.
    spine(m,0,[(-337,14.5),(-211,14.5),(-199,16),(-176,16)],COAL,40)
    for y,r in ((-237,15),(-213,17),(-205,18.2)):
        spine(m,0,[(y,14.4),(y+.7,r),(y+4.4,r),(y+5.1,14.4)],GRAPHITE,40)
    sweep(m,[(-457,0,17,18),(-448,0,22,23),(-418,0,23,24),(-304,0,22,21),
             (-279,0,19,20),(-274,0,17,17)],GRAPHITE,.81)
    sweep(m,[(-440,9,15,13),(-429,9,19,16),(-318,9,17,14.4),
             (-295,9,12,12.5)],RUBBER,.94)
    fillet(m,0,16,[(-458,17),(-427,15),(-417,-10),(-411,-27),(-418,-48),
                   (-428,-66),(-432,-82),(-426,-91),(-396,-99),(-399,-111),
                   (-450,-112),(-460,-108)],SHADE,3.6)
    fillet(m,0,18.5,[(-464,19),(-456,25),(-441,20),(-441,-106),(-451,-114),
                     (-468,-111),(-470,-85)],RUBBER,3)
    for j in range(13):
        z=-101+j*9
        m.tablet(0,-469+.041*(z+101),z,33,7,5.7,BLACK,1.05)
    fillet(m,0,12,[(-431,-24),(-315,-21),(-290,-11),(-290,-21),(-304,-32),
                   (-370,-37),(-409,-40)],COAL,2.1)
    for s in (-1,1):
        fillet(m,s*17.8,3.4,[(-443,3),(-390,-9),(-381,-26),(-398,-41),
                              (-425,-49),(-444,-80)],GRAPHITE,2)
        fillet(m,s*19,3.9,[(-433,12),(-315,12),(-295,6),(-294,-6),
                            (-410,-12),(-429,-20)],GRAPHITE,1.7)
        recess(m,s,22.9,-359,1,95,13,5,SHADE,LACQUER)
        for j in (-1,1):
            stud(m,s*22.83,-361+j*53,1,2.74)
        medallion(m,s*22.8,-405,-27,11.1,COAL,28,3.6)
        medallion(m,s*23.63,-405,-27,9.56,SLATE,28)
        medallion(m,s*24.2,-405,-27,7.25,SHADOW,28)
        stroke(m,s,16.41,-442,-66,7,28,SHADOW,3)


def below(m):
    # The knight's hand closes on the original animation datum.
    fillet(m,0,16,[(-155,-26),(-107,-32),(-112,-58),(-145,-133),
                    (-145,-142),(-149,-145),(-188,-136),(-190,-131),
                    (-182,-121),(-161,-73),(-154,-51)],RUBBER,4.4)
    volume(m,BLACK,17,[(-191,-137),(-189,-129),(-145,-138),(-145,-147)],1.5)
    volume(m,CUT,8,[(-117,-42),(-103,-69),(-98,-73),(-43,-74),(-31,-42),
                    (-24,-42),(-36,-76),(-42,-79),(-101,-78),(-108,-74),(-128,-46)],1.15)
    volume(m,COAL,4,[(-90,-43),(-92,-57),(-89,-66),(-83,-72),(-88,-70),
                      (-94,-65),(-98,-55),(-98,-43)],.7)
    for s in (-1,1):
        fillet(m,s*15.15,1.4,[(-151,-60),(-122,-60),(-151,-130),(-178,-123)],GRIP,.91)
        for j in range(8):
            for i in range(4):
                u,v=-150.3-j*3.19+i*6.45,-70-j*7.18-1.04*i
                volume(m,GRAPHITE,.77,[(u,v),(u+5.25,v-.76),(u+3,v-6.28),
                                         (u-2.17,v-5.46)],.37,s*16.53)


def insert(m):
    # Broad dark travelling panel, four flutes taper and follow its curve.
    fillet(m,0,15,[(-30,-30),(34,-31),(42,-95),(54,-138),(74,-176),
                    (71,-181),(9,-200),(-8,-164),(-23,-106)],SLATE,3.47)
    volume(m,COAL,16,[(-28,-38),(34,-38),(39,-87),(-25,-88)],1.8)
    volume(m,GRAPHITE,17,[(0,-185),(67,-164),(77,-181),(8,-204)],1.6)
    volume(m,COAL,17.52,[(5,-194),(74,-172),(75,-175),(5,-197)],.6)
    volume(m,RUBBER,17.8,[(5,-199),(73,-177),(76,-181),(8,-204)],1.2)
    for s in (-1,1):
        volume(m,COAL,1.28,[(-6,-163),(61,-143),(69,-164),(4,-186)],.92,s*15.68)
        for j in range(4):
            u=-19+14*j
            fillet(m,s*15.6,1.55,[(u,-73),(u+9,-73),(u+15,-113),(u+25,-148+3.85*j),
                                   (u+16,-151+3.85*j),(u+6,-115)],COAL,.89)
            printed(m,s*17.49,[(u+1,-80),(u+2,-80),(u+7.5,-114),(u+6.45,-113)],PATINA)


def crown(m,start,count,step):
    # Treat the repeated silhouette as a continuous bronze casting, each
    # clipped edge carries a second, narrower highlight.
    end=start+(count-1)*step
    sweep(m,[(start-4,26,9,2.5),(start-3,26,10.2,4.67),
             (end+3,26,10.2,4.67),(end+4,26,9,2.5)],CUT,.47)
    for j in range(count):
        y=start+step*j
        profile=[(-9.55,29.2),(9.55,29.2),(12.5,31.8),(12.5,33.05),(10.75,35),
                 (5.4,35),(4.95,34.5),(-4.95,34.5),(-5.4,35),
                 (-10.75,35),(-12.5,33.05),(-12.5,31.8)]
        m.loft([[(x*k,y+d,32+(z-32)*l) for x,z in profile] for d,k,l in (
            (-3.08,.945,.76),(-2.75,.983,.952),(-2.37,1,1),
            (2.37,1,1),(2.75,.983,.952),(3.08,.945,.76))],BRONZE)
        if j%6==1:
            m.tablet(0,y,34.16,3.5,1.63,.49,CUT,.14)


def bronze_cheek(m,s):
    # A recessed glazed strip sits in the waist of the cast panels. The
    # reflection breaks into angled facets under the overhead strip.
    fillet(m,s*18,2.7,[(-176,-9),(-171,20),(-152,23),(46,23),(62,16),
                        (60,-2),(49,-10)],BRONZE,1.6)
    fillet(m,s*20.15,1.25,[(-165,17),(-157,20),(49,20),(54,16),(47,15),
                            (-157,15)],SAND,.88)
    for j in range(4):
        y=-149+18.35*j
        recess(m,s,20.75,y,4.8,15.34,14.7,3.42,CUT,SAND,.37)
        stroke(m,s,21.08,y,4.8,12.2,11.3,BRONZE,2.75,.85,.37)
    # Two-tone enamel shadow behind the polished seam of the long inset.
    fillet(m,s*20.11,1.72,rounded(-17,3,124,22,7.1,5,.19),CUT,1.23)
    fillet(m,s*21.55,1.12,rounded(-17,3,119,19.8,6.9,5,.19),SAND,.76)
    fillet(m,s*22.08,1.05,rounded(-17,3,115,17.4,6,5,.19),LACQUER,.7)
    fillet(m,s*22.85,.79,rounded(-17,3,111.4,14.74,5.4,5,.19),SHADOW,.58)
    stroke(m,s,23.88,-13.3,4.09,101,10.3,COAL,4.7,.69,.15)
    for j in range(11):
        y=-59+j*2.8
        stroke(m,s,24.19,y,3.51,1.81,9.03,PATINA if j%4 else SLATE,.57,.75,.23)
    fillet(m,s*23.18,1.36,[(-26,-1),(-24,8),(17,8),(27,5),(26,-1),
                            (-4,-2)],SLATE,.71)
    stroke(m,s,24.76,.5,6.59,40.2,1.11,WORN,.4)
    stroke(m,s,24.82,-2,2.85,16.62,5.6,LACQUER,2.65)
    stroke(m,s,25.05,-2,2.18,13.47,2.78,COAL,1.34)
    for y in (-83.8,49):
        stud(m,s*20.7,y,4,2.5)
    # Rolled shoulder tapers to a shallow lip at the rear. Dark graphite
    # framing deliberately breaks the bronze across the moving silhouette.
    fillet(m,s*19.07,1.52,[(-172,-13),(-134,-11),(53,-11),(56,-9),(-147,-8),
                            (-163,-9)],CUT,.86)
    fillet(m,s*20.37,2.87,rounded(-17,-14,107,14.3,3.33),COAL,1.44)
    fillet(m,s*22.69,1.09,rounded(-17,-14,102,11.4,2.87),SLATE,.72)
    for y in (-41,7):
        recess(m,s,23.83,y,-14.1,45.1,8.63,2.46,COAL,LACQUER)
    volume(m,LACQUER,2.3,rounded(-17,-14,5.7,15.63,1.75),.94,s*23.17)
    for y in (-73.23,39.75):
        medallion(m,s*20.8,y,-14.4,4.77,LACQUER)
        medallion(m,s*21.3,y,-14.4,4.18,SLATE)
        medallion(m,s*21.73,y,-14.4,3.4,COAL)
    for y in (-159,-52):
        stud(m,s*17.34,y,-28,3.13)
    medallion(m,s*18,-135,-27,6.34,LACQUER,24)
    medallion(m,s*18.54,-135,-27,5.84,SLATE,24)
    fillet(m,s*18.6,1.7,[(-141,-25),(-136,-31),(-114,-34),(-112,-28),
                          (-135,-22)],COAL,1.25)
    medallion(m,s*20.49,-135,-27,2.9,PATINA)
    for j in range(5):
        y=-127+j*2.7
        stroke(m,s,20.58,y,-27-.64*j,1.34,3.5,SLATE,.42,.81,.23)
    stud(m,s*19.61,33,-30,3.94)
    # Raised rib against the lower bevel, a long flat left unbroken for the
    # subtle brushed reflection in the game material.
    volume(m,SAND,1.66,[(-38,-27),(-34,-24),(-24,-62),(-30,-63)],.81,s*19)
    fillet(m,s*18.31,2.52,rounded(-42,-23,13.21,19.13,4.24),BRONZE,1.58)
    fillet(m,s*20.52,1.77,rounded(-42,-23,10.2,16.7,3.62),COAL,1.13)
    for j in range(5):
        stroke(m,s,22.56,-42,-27.3+2.22*j,6.12,.97,LACQUER,.34)


def mid(m):
    fillet(m,0,17.46,[(-205,12),(-196,21),(-129,22),(61,20),(73,10),(66,-15),
                        (51,-25),(41,-65),(-28,-69),(-38,-49),(-153,-49),
                        (-166,-37),(-202,-26)],BRONZE,3.55)
    sweep(m,[(-201,6,17.5,14),(-182,6,19,19.4),(52,6,19,19.4),
             (72,6,17.25,16.58)],BRONZE,.49)
    fillet(m,0,19.48,[(-46,-18),(42,-19),(46,-29),(43,-61),(-30,-66),(-39,-40)],
           BRONZE,2.2)
    fillet(m,0,20.26,[(-35,-61),(42,-57),(43,-65),(-33,-69)],SAND,1.67)
    volume(m,CUT,20.62,[(-34,-65),(42,-61),(43,-63),(-33,-67)],.53)
    for s in (-1,1):
        bronze_cheek(m,s)
    # Narrow wrap at the base, visible when running.
    sweep(m,[(-202,7,17,15),(-198,7,22,19),(-192,7,22,19),(-188,7,19,16)],
          SAND,.72)
    sweep(m,[(-190,18,19,3),(-188,18,25,6),(-179,18,24,7),(-176,18,19,5)],
          LACQUER,.42)
    for s in (-1,1):
        fillet(m,22.5*s,4.2,rounded(-183,18,18,15,2.6,3,.34),COAL,.94)
        for j in range(4):
            stroke(m,s,26.94,-188.74+j*3.2,18,1.42,10.1,LACQUER,.34,.84,.34)
    crown(m,-169,24,10)


def upper(m):
    # A low arch with a continuous rolled return visible from the rear.
    # Only the thin blue edge uses the glass finish. Leave the field of
    # view clear through the casting at all times.
    def arch(profile,paint):
        def ring(offset,w,h,r):
            return [(x,-49+offset+.157*(z-70),z)
                    for x,z in rounded(0,70,w,h,r,9)]
        m.loft([ring(*row) for row in profile],paint,closed=True)
    arch([(-12.7,45,37,8.9),(-12.24,46.6,38.6,9.4),(-11.33,47.55,39.55,9.88),
          (6.6,46.6,38.6,9.55),(7.7,45.83,37.83,9.35),(8.15,44.32,36.32,8.67),
          (8.15,40.48,32.48,7.35),(7.6,39.24,31.24,7),(-8.6,39.24,31.24,7),
          (-11.9,40.5,32.5,7.2),(-12.7,42.3,34.3,7.88)],COAL)
    arch([(-12.83,43.4,35.4,8),(-12.61,44,36,8.2),(-12.08,44,36,8.2),
          (-12.07,42.36,34.36,7.94),(-12.85,42.84,34.84,7.95)],PATINA)
    arch([(-10.9,40.28,32.28,7.2),(-10.42,40.8,32.8,7.25),(-7,40.5,32.5,7.23),
          (-7,38.4,30.4,6.72),(-10.76,38.76,30.76,6.92)],LACQUER)
    arch([(-8.68,38.92,30.92,6.83),(-8.28,37.14,29.14,6.61),
          (-7.5,36.4,28.4,6.55),(-6.87,36.27,28.27,6.51),
          (-6.25,36.95,28.95,6.68),(-6.14,39.35,31.35,7)],GLASS)
    # The rear sill rolls down to the base. The lower bezel carries two
    # low circular inlays and narrow scratches cut across the end chamfer.
    sweep(m,[(-127,35,12,2.1),(-123,35,17.3,4.3),(-41,35,18.3,4.3),
             (-35,35,13,2.1)],LACQUER,.44)
    fillet(m,0,18.3,[(-124,39),(-122,46),(-110,50),(-87,52),(-72,54),
                      (-46,54),(-38,49),(-35,39)],COAL,1.7)
    sweep(m,[(-119,43,9,3),(-113,43,14,6),(-78,43,14,9),
             (-76,43,11,7)],GRAPHITE,.57)
    fillet(m,0,14.7,[(-115,46),(-113,50),(-108,51),(-87,54.3),
                      (-71,54),(-70,49)],LACQUER,1.06)
    fillet(m,0,13.8,[(-113,48),(-111,51),(-90,54.44),
                      (-76,54.36),(-75,49)],GRAPHITE,.8)
    # The shallow relief on the rear slope is visible at rest. Sink each
    # lozenge into its plane, avoiding coincident raised and inset faces.
    for j in range(6):
        y=-107.91+3.06*j
        z=51.52+(y+107.91)*.164
        outline=rounded(0,0,22-abs(2.5-j),1.93,.81,5)
        m.loft([[(u*k,y+v*k,z+d+.164*v*k) for u,v in outline]
                for k,d in ((1,-.94),(1,.18),(.97,.47))],COAL)
    m.tablet(0,-82.33,53.76,20.32,5.06,1.13,LACQUER,.34)
    m.tablet(0,-82.33,54.68,14.97,2.53,.54,GLASS,.16)
    for s in (-1,1):
        fillet(m,18.4*s,2.76,[(-125,36),(-119,45),(-92,50),(-80,52),(-66,60),
                              (-49,62),(-34,46),(-37,37),(-47,35)],SLATE,1.58)
        fillet(m,20.37*s,2.44,[(-92,49),(-76,55),(-66,62),(-60,74),(-58.1,79),
                                (-42,81),(-38.3,76),(-40,57),(-36,48),(-38,43),
                                (-83,42)],COAL,1.44)
        fillet(m,21.4*s,1.67,rounded(-77.7,45.3,65.6,11.6,5.63,6),LACQUER,1.12)
        stroke(m,s,23.36,-77.7,45.3,62,8.9,SLATE,4.32)
        stroke(m,s,23.67,-77.7,45.3,55,6.1,COAL,2.99)
        for y in (-104,-51):
            stud(m,s*23.53,y,45.3,2.85)
        stud(m,s*21.3,-117,40,3.41)
        stud(m,s*23.11,-69,56,2.6)
        for j in range(8):
            stroke(m,s,21.3,-99+2.89*j,38,1.2,4.52,LACQUER,.35,.61,.23)
        # Faceted recess in the forward wall of the raised sill.
        for a,r,paint in ((-124.39,3.7,LACQUER),(-124.84,2.79,SLATE),
                          (-125.04,2.33,COAL),(-125.23,1.47,SHADOW)):
            m.tube([(s*8,-120.5,41),(s*8,a+.47,41),(s*8,a,41)],
                   [r,r,r*.91],paint,6 if paint==SHADOW else 20)


def slotted_band(m,s,a,b,cells):
    """Fold one pierced panel along a bevel of the octagonal outer shell.

    A cell starts with a flat rectangle. Its facets fan in to a small rolled
    return around the opening, then back out to the reverse face. Weld the
    borders between adjacent cells. Only the two ends need closing.
    """
    ax,az=a
    bx,bz=b
    h=hypot(bx-ax,bz-az)
    tx,tz=(bx-ax)/h,(bz-az)/h
    vertices={}
    def vertex(u,v,depth):
        p=(s*(ax+v*tx-tz*depth),u,az+v*tz+tx*depth)
        key=tuple(round(k,6) for k in p)
        if key not in vertices:
            vertices[key]=len(m.p)
            m.p.append(p)
        return vertices[key]
    for i,(left,right,w,height,r) in enumerate(cells):
        mid=(left+right)*.5
        # Each quarter goes up the right edge, around the corner, then left
        # on the top edge. Split the straight ends uniformly between rows.
        rect=[]
        for j,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(7):
                t=(k+0.5)/3.5
                q,p=(min(1,2-t),min(t,1)) if j%2==0 else (min(t,1),min(1,2-t))
                rect.append((mid+u*q*(right-left)*.5,(v*p+1)*h*.5))
        face=[vertex(u,v,0) for u,v in rect]
        back=[vertex(u,v,4.23) for u,v in rect]
        last=face
        for depth,k,paint in ((0,0,BRONZE),(.19,.79,SAND),(.91,2.07,BRONZE),
                              (1.12,2.26,CUT),(3.87,2.26,CUT),(4.23,1.66,BRONZE)):
            ring=[vertex(u,v,depth) for u,v in rounded(mid,h*.5,w-k,height-k,r-k*.36,7)]
            for j in range(len(ring)):
                m.face((last[j-1],last[j],ring[j],ring[j-1]),paint)
            last=ring
        for j in range(len(rect)):
            m.face((last[j-1],last[j],back[j],back[j-1]),CUT)
            y,p=rect[j-1]
            z,q=rect[j]
            if abs(y-z)<.00001 and ((i and abs(y-left)<.0001)
                                    or (i+1<len(cells) and abs(y-right)<.0001)):
                continue
            m.face((face[j-1],back[j-1],back[j],face[j]),BRONZE)


def front(m):
    # Animation contact at +.165m. Across the flat the casting is .046m
    # wide with an 8mm chamfer into the underside. Straight swept corners
    # keep the hand and its reflection on the same contact through motion.
    spine(m,0,[(48,13.3),(198,13.3),(228,11.9),(286,11.9)],COAL,40)
    for y in (91,202,232,262):
        spine(m,0,[(y,12.1),(y+1,14.38),(y+4.2,14.38),(y+5.2,12.1)],SLATE,40)
    outline=[(-15,-27),(15,-27),(23,-19),(23,13),(13,24),(-13,24),(-23,13),(-23,-19)]
    m.loft([[(x*scale,y,z*scale) for x,z in outline] for y,scale in
            ((51,.85),(54,.951),(62,1),(82,1))],BRONZE)
    m.loft([[(x*scale,y,z*scale) for x,z in outline] for y,scale in
            ((267,1),(271,1),(274,.97),(275,.91))],BRONZE)
    crown(m,71,21,10)
    volume(m,BRONZE,13,[(80,24),(269,24),(269,18),(80,18)],.8)
    volume(m,BRONZE,15,[(80,-27),(269,-27),(269,-21),(80,-21)],.71)
    # Deep pockets on the middle face, longer openings along the chamfer.
    mid=[(82,121,29,13,3.5),(121,159,28,13,3.5),(159,198,29,13,3.5),
         (198,223,15,13,3.5),(223,267,34,13,3.5)]
    high=[(82,145,46,9.1,3.6),(145,203,42,9.1,3.6),(203,267,48,9.1,3.6)]
    low=[(82,132,37,6.4,2.63),(132,219,68,6.4,2.63),(219,267,35,6.4,2.63)]
    for s in (-1,1):
        slotted_band(m,s,(23,-19),(23,13),mid)
        slotted_band(m,s,(23,13),(13,24),high)
        slotted_band(m,s,(15,-27),(23,-19),low)
        # A shallow floor on two openings and a darker glint further along.
        fillet(m,17.63*s,1.59,rounded(119.9,-3,72,18.36,4.7),CUT,1.1)
        for y in (101.5,140):
            stroke(m,s,19.54,y,-3,27.3,11.2,BRONZE,3.05)
        for y,w in ((114,42),(174,43),(236,49)):
            recess(m,s,23.04,y,9.12,w,2.78,.89,CUT,BRONZE)
        volume(m,SAND,2.13,[(49,-24),(69,-35),(97,-35),(108,-23),
                            (95,-17),(66,-17)],1.34,19.21*s)
        for y in (72,92):
            stud(m,s*21.31,y,-26.72,3.72)
        stud(m,s*22.97,71,-3,3.1)
    nose(m)


def nose(m):
    # A smooth, dark counterweight to the bronze. The narrow scallops and
    # inlaid lozenges share a curved surface with the uninterrupted middle.
    spine(m,0,[(269,12),(281,12),(284,17.7),(289,18.61),(321,18.61),
               (322,17.65),(323.4,17.65),(324.2,19.6),(326,20.1),
               (586.4,20.1),(589.7,19.5),(591.5,17.68)],COAL,64)
    for y,r,paint in ((281,15.38,SLATE),(288,18.89,COAL),(320,19,SLATE),
                      (326,20.32,LACQUER),(582,20.47,SLATE)):
        spine(m,0,[(y-1,r-1),(y,r),(y+.81,r),(y+1.3,r-1)],paint,48)
    for i in range(8):
        a=i*tau/8
        for y,w,h,r in ((303.6,24.5,8.5,18.61),(537,77.5,9.58,20.1)):
            # Sweep the engraving around the curved surface, keeping both
            # edges flush instead of projecting a flat panel across it.
            def line(k,d):
                return [((r+d)*cos(a+t/r),u,(r+d)*sin(a+t/r))
                        for u,t in rounded(y,0,w-k,h-k,(h-k)*.45,6)]
            m.loft([line(k,d) for k,d in ((0,-.53),(.13,.18),(1,.21),(2.2,-.37))],
                   SLATE,closed=True)
            m.loft([line(1,-.67),line(1.25,.03)],LACQUER)


def edge_wear(m):
    # Cluster the scuffs on the shoulders. Keep the large bronze faces clear
    # for their own surface grain and the changing reflection during a turn.
    rng=Random(7109)
    def fleck(w,h):
        t=rng.uniform(-.4,.4)
        return [(0,-h*.15),(.17*w,-h*.55),(.37*w,-h*.31),(.43*w,-h*.55),
                (w,t*h),(.62*w,(t+.24)*h),(.28*w,h*.42)]
    for s in (-1,1):
        for x,z,lo,hi,count,paint in (
            (21.71,17.23,-153,36,18,GILT),(20.92,13.74,-162,39,7,SAND),
            (17.76,-42,-139,-62,7,SAND),(23.97,-18.34,-61,6,5,PATINA),
            (19.74,-58,-19,33,6,GILT),(23.23,12,86,263,11,GILT),
            (23.16,-17.44,92,262,7,SAND),(18.64,40.9,-122,-83,4,WORN)):
            for j in range(count):
                y=lo+(hi-lo)*(j+rng.random()*.8)/count
                a=z+rng.uniform(-.57,.48)
                outline=fleck(rng.uniform(.74,5.4),rng.uniform(.25,.62))
                printed(m,x*s,[(y+u,a+v) for u,v in outline],paint,.95)
    for start,count in ((-169,24),(71,21)):
        for j in range(count):
            if -127<start+10*j<-33 or rng.random()<.25:
                continue
            side=rng.choice((-1,1))
            x=rng.uniform(5.32,8.17)
            y=start+10*j+rng.choice((-2.32,2.32))
            outline=fleck(rng.uniform(.8,2.43),rng.uniform(.27,.75))
            m.loft([[(side*(x+u),y+v,z) for u,v in outline] for z in (34.46,35.22)],GLINT)
    for j in range(7):
        x=rng.uniform(-12,9.5)
        y=-58.65+rng.uniform(-.17,.53)
        outline=fleck(rng.uniform(.69,3.2),rng.uniform(.24,.66))
        m.loft([[(x+u,y+v,z) for u,v in outline] for z in (88.39,89.99)],WORN)


def body(m):
    rear(m)
    below(m)
    mid(m)
    upper(m)
    front(m)
    edge_wear(m)


def build():
    return pieces("ValeLongCase",body,insert,(0,0,-62))
