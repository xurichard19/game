"""Compact silhouette for the Wynd display. A single static, solid prop.

The painting faces -X and reads left to right along Y. Keep the centre of
the bounding box at the pivot so it also previews outside the cabinet.
"""
from math import copysign, cos, hypot, sin
from random import Random

from Keep import Carving, circle


BLUE = "82_65_74_82"
DARK = "82_46_50_53"
PEWTER = "82_83_88_91"
ALLOY = "83_136_141_139"
SHADOW = "84_20_22_22"
COAL = "84_45_47_46"
SLATE = "84_62_65_64"
RUBBER = "85_32_33_32"
WORN = "85_50_50_45"
IVORY = "86_201_194_169"
OCHRE = "86_174_138_70"


def panel(m, outline, depth, tint, roll=1., offset=0.):
    """Round the perimeter of a raised enamel panel on both sides."""
    normals=[]
    for p,q in zip(outline,outline[1:]+outline[:1]):
        dy,dz=q[0]-p[0],q[1]-p[1]
        normals.append((-dz/hypot(dy,dz),dy/hypot(dy,dz)))
    area=sum(a*d-c*b for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1]))
    offsets=[]
    for i,(a,b) in enumerate(normals):
        c,d=normals[i-1]
        r=copysign(roll,area)/max(.4,1+a*c+b*d)
        offsets.append((r*(a+c),r*(b+d)))
    w=depth/2
    rings=[]
    for x,t in ((-w,1),(-w+.29*roll,.29),(-w+roll,0),
                (w-roll,0),(w-.29*roll,.29),(w,1)):
        rings.append([(x+offset,y+t*u,z+t*v) for (y,z),(u,v) in zip(outline,offsets)])
    m.loft(rings,tint)


def press(m, x,y,z, width,height, depth,tint, clip=1.5):
    """Cut corners on stamped reliefs. X is the outermost face."""
    a,b=width/2,height/2
    c=min(a*.75,b*.75,clip)
    m.loft([[(x-copysign(d,x),y+u,z+v) for u,v in (
        (a-c,b),(-a+c,b),(-a,b-c),(-a,c-b),(c-a,-b),(a-c,-b),(a,c-b),(a,b-c))]
            for d in (depth,0)],tint)


def relief(m,x,y,z,r):
    side=copysign(1,x)
    m.tube([(x+t*side,y,z) for t in (-1.3,.13,.8,1.3)], [r,r,r*.83,r*.74],
           PEWTER,16,axis=(0,1,0))
    m.tube([(x+t*side,y,z) for t in (1.,1.51)],r*.41,SHADOW,6,axis=(0,1,0))


def band(m,z,stations,tint,n=24):
    m.loft([[(sin(t)*r,y,z+cos(t)*r) for t in circle(n)] for y,r in stations],tint)


def tail(m):
    # Deep rubber edge and a bent outline with a soft highlight along the top.
    panel(m,[(1,93),(10,91),(22,98),(39,189),(32,203),(13,206),(6,203)],
          31,RUBBER,3.)
    panel(m,[(19,118),(28,123),(44,181),(41,208),(17,209),(13,200)],
          27,COAL,2.7)
    for j in range(11):
        y=1.5+.47*j
        m.tablet(0,y,99+9*j,25,5.,4,DARK,1)
    for side in (-1,1):
        m.tube([(side*x,y,z) for x,y,z in (
            (8,16,119),(9,34,121),(9,46,126),(11,125,167),(13,162,183),
            (13,180,187),(13,234,187))],5.3,DARK,14,axis=(0,0,1))
        m.tube([(side*12,32,195),(side*12,213,195)],7.4,BLUE,16,axis=(0,0,1))
        panel(m,[(20,178),(32,173),(58,180),(66,191),(57,207),(23,207)],
              6,SLATE,1.4,side*14)
        relief(m,13.6*side,27,126,4.1)
        relief(m,17*side,27,191,4.1)
    panel(m,[(45,193),(50,207),(59,212),(150,212),(170,204),
             (168,193),(162,189),(59,189)],40,DARK,4.)
    panel(m,[(56,194),(60,207),(149,207),(159,201),(159,195)],
          41.6,COAL,1.7)
    for i in range(4):
        m.tablet(0,61+i*24.,209.,30.,11,3.6,RUBBER,1.1)


def sweep(m):
    """Softened rectangular sweeps with tapered and flared corners."""
    def soft(k):
        return copysign(abs(k)**.44,k)

    def mould(rows,paint):
        m.loft([[(w*soft(cos(t)),y+r*soft(sin(t)),z) for t in circle(24)]
                for z,y,w,r in rows],paint)

    mould([(37,262,14,25),(39,262,17,27),(44,262,18,28),
           (49,264,17,26),(65,269,17,24),(87,274,17,23),
           (102,279,17,23),(116,282,18,21),(126,282,19,24),
           (137,282,20,31),(145,281,18,35),(163,285,16,29)],COAL)
    mould([(36,262,13,25),(37,262,16,28),(41,262,17,29),(44,262,17,29)],DARK)
    for side in (-1,1):
        panel(m,[(245,51),(274,51),(280,63),(294,113),(289,122),
                 (276,122),(270,117),(248,63)],5,RUBBER,1.6,16*side)
        for j in range(10):
            z=59+j*6
            y=262+j*1.9
            press(m,side*19,y,z,18,1.9,2,COAL)
    # Curved fluting is moulded into the silhouette on both faces.
    rows=[(2,459,11,20),(5,459,13,23),(13,456,13,23),
          (31,446,13,23),(58,435,13,23),(83,427,13,23),
          (113,421,13,23),(137,417,13,23),(159,414,13,23)]
    mould(rows,BLUE)
    for side in (-1,1):
        for u in (-10,0,10):
            m.tube([(side*12,y+u,z) for z,y,_,_ in rows[2:-1]],2.3,DARK,8,
                   axis=(0,1,0))
    mould([(0,459,12,23),(1,459,14,24),(7,459,14,25),(9,459,13.5,25)],DARK)
    for z,y in ((20,453),(105,423)):
        mould([(z,y,13,22),(z+1,y,13.9,23.8),(z+4,y-1,14,23.7),
               (z+5,y-1,13,23)],DARK)
    panel(m,[(280,132),(309,105),(358,104),(371,108),(382,122),(393,153),
             (382,153),(372,126),(364,117),(352,113),(313,114),(299,133)],
          17,COAL,1.9)
    panel(m,[(321,146),(331,145),(325,134),(326,128),(333,121),
             (326,122),(321,126),(318,133)],9,DARK,1.)


def casing(m):
    panel(m,[(202,175),(202,208),(210,222),(237,229),(437,229),(449,218),
             (449,171),(437,155),(261,154),(244,162),(211,166)],43,BLUE,4.)
    panel(m,[(225,170),(240,143),(250,138),(291,136),(314,144),(368,144),
             (380,117),(387,110),(442,110),(450,119),(449,169)],47,COAL,3.25)
    panel(m,[(376,117),(385,109),(441,109),(449,116),(445,125),(381,125)],
          49,DARK,2.)
    panel(m,[(195,161),(186,175),(186,209),(198,224),(217,224),(222,217),
             (222,164),(216,159)],50,DARK,3.)
    band(m,218,[(225,10),(234,14),(451,14),(484,13),(491,8)],BLUE)
    for y,h in ((225,48),(437,39)):
        m.tablet(0,y,182,48,15,h,DARK,2.)
    for side in (-1,1):
        panel(m,[(239,178),(249,171),(437,171),(437,199),(425,206),
                 (249,206),(239,198)],4.6,DARK,1.4,side*21.)
        panel(m,[(247,184),(255,178),(427,178),(431,182),(421,200),
                 (261,200),(247,196)],3.6,BLUE,1.2,side*23.)
        press(m,side*25.4,334,184,151,3,1.8,PEWTER)
        press(m,side*25.6,344 if side<0 else 314,194,88,10,1.9,SHADOW)
        press(m,side*26,352 if side<0 else 305,194,61,6,1.4,DARK)
        for y,z,x,r in ((203,176,25,5),(203,206,25,5),(251,157,23.5,5),
                        (303,158,23.5,4.4),(405,158,23.5,4),(430,133,23.5,4)):
            relief(m,x*side,y,z,r)
        for i in range(3):
            press(m,side*24.1,386+8*i,133,5,10,1.4,SLATE)
        press(m,side*24,274,158,23,9,1.7,DARK)
        for i in range(5):
            press(m,side*24.45,266+i*4,158,1.95,5,1.2,PEWTER)
        press(m,side*22.2,327,213,155,2.5,1.5,PEWTER)
    # Raised rounded bands follow the paint line.
    m.tablet(0,365,227,24,205,6,PEWTER,1.4)
    for j in range(16):
        m.tablet(0,274+j*12,231,24,7.3,5,DARK,1)
    for y in (251,600):
        m.tablet(0,y,222,36,32,12,DARK,2)
        panel(m,[(y-17,231),(y-13,246),(y+1,255),(y+9,247),(y+15,232)],
              14,COAL,1.4)
        for s in (-1,1):
            panel(m,[(y-10,231),(y-10,256),(y+1,262),(y+10,261),(y+10,231)],
                  5,BLUE,1.7,s*13)
            relief(m,s*15.6,y,242,3.5)


def nose(m):
    band(m,194,[(425,15),(430,22),(608,22),(631,19),(650,16),
                (671,16),(678,15),(716,15),(719,14),(730,14)],DARK)
    band(m,194,[(650,16),(651,19),(661,19),(663,16),(672,16),(673,19),
                (679,19),(680,17)],BLUE)
    band(m,194,[(700,16),(703,19),(739,19),(743,18),(748,17)],BLUE,32)
    for y in (704,711,718):
        band(m,194,[(y,19.1),(y+.6,19.75),(y+2.1,19.75),(y+2.5,19.1)],DARK)
    band(m,194,[(743,17),(744,17.6),(747,17.5),(749,16.5),(749.5,13)],PEWTER)
    band(m,194,[(749,12),(750,11),(750.1,8)],SHADOW)
    panel(m,[(446,205),(446,156),(459,143),(568,143),(585,140),
             (604,131),(615,131),(633,157),(633,196),(622,211),(457,215)],
          54,COAL,6.)
    panel(m,[(617,199),(626,156),(636,159),(644,171),(643,209),(631,219),
             (621,215)],44,DARK,3.)
    for s in (-1,1):
        panel(m,[(453,196),(461,202),(610,202),(620,193),
                 (617,171),(608,163),(464,163),(453,170)],5,SLATE,1.8,s*26.4)
        press(m,s*29.45,538,185,145,23,1.7,COAL,5)
        for i in range(7):
            y=478+i*19.8
            press(m,s*29.91,y,187,14,7.8,1.2,SHADOW,4.)
            press(m,s*30.14,y,183,10.5,1.1,1.1,PEWTER)
        for i in range(13):
            y=468+10.7*i
            panel(m,[(y,148),(y+5,148),(y+2,163),(y-3,163)],
                  4.2,RUBBER,1.,s*26.8)
        for y in (461,612):
            relief(m,29*s,y,173,3.9)
    band(m,217,[(444,10),(447,12.3),(597,12.3),(607,11),(626,11),(633,8)],DARK)
    for y in (465,586):
        band(m,217,[(y,12),(y+1,14),(y+8,14),(y+9,12)],BLUE)


def patina(m):
    # Faded inventory paint and short, intermittent wear along raised arrises.
    rng=Random(61408)
    for s in (-1,1):
        # An off-white inventory transfer carried on both faces.
        press(m,s*21.15,88,200,26.6,10.4,1.5,WORN,.5)
        for y in (79,84):
            for h in range(4):
                press(m,s*21.54,y+h*.52,197.9+h*1.54,1.,1.42,.91,IVORY,.12)
        for y,z,a,b in ((90,203,4.5,.9),(91.8,201.5,.92,2.4),
                        (90,200,4.6,.9),(88.1,198.5,.92,2.4),
                        (90,197,4.6,.9),(96,203,4.6,.9),(97.7,201.6,.96,2.4),
                        (96.6,199.,.95,2.8),(95.5,197.3,.92,1.3)):
            press(m,s*21.54,y,z,a,b,1.,IVORY,.16)
        press(m,24*s,347,157,37,10,1.6,DARK,1.2)
        for j in range(12):
            press(m,24.35*s,333+j*2.49,157,rng.uniform(.58,1.81),
                  rng.uniform(3.9,6.9),1.,IVORY,.15)
        for i in range(3):
            press(m,s*24.19,314+i*3,157,1.3,4.3,1,OCHRE,.1)
        for x,z,start,end in ((23.48,151,240,301),(24.9,180,263,410),
                              (29,199,468,600),(25.05,170,194,211)):
            for j in range(4):
                y=rng.uniform(start,end-6.)
                d=rng.uniform(1.5,5.7)
                t=rng.uniform(-.43,.43)
                m.loft([[(s*(x+.14-k),y+u,z+v) for u,v in
                         ((0,t),(d,.06),(d-.68,-.34),(.4,t-.31))]
                        for k in (0,.9)],ALLOY)


def build():
    m=Carving()
    tail(m)
    sweep(m)
    casing(m)
    nose(m)
    patina(m)
    # Convert art coordinates to centred workshop metres in one pass.
    centre=[.5*(min(p)+max(p)) for p in zip(*m.p)]
    m.p[:]=[tuple((v-c)*.001 for v,c in zip(p,centre)) for p in m.p]
    return {"ValeCompact":[m.finish("ValeCompact")]}
