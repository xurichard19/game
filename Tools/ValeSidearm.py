"""Solid fictional display sculpture for the Wynd police collection.

The model is drawn around a common silhouette in local art coordinates.
Only the combined artwork is centred and scaled to metres, with +Y along
the long axis and both sides finished for independent use in a scene.
"""
from math import cos, hypot, sin
from random import Random

from Keep import Carving, circle


BLACK = "84_23_24_25"
COAL = "84_42_43_44"
RUBBER = "85_34_35_35"
GRAIN = "85_45_46_45"
ENAMEL = "95_51_55_59"
OIL = "95_39_41_44"
BLUED = "95_62_66_69"
JET = "82_34_37_40"
STEEL = "82_74_77_81"
GLINT = "83_143_147_148"
WORN = "83_102_108_109"
INK = "84_13_15_16"


def rim(m, profile, tone, n=40):
    m.loft([[(r*cos(t),u,r*sin(t)) for t in circle(n)] for u,r in profile],tone)


def relief(m, side, depth, thickness, outline, tone, bevel=.4):
    """A raised relief on one or both faces of the moulded shell."""
    y=sum(u for u,v in outline)/len(outline)
    z=sum(v for u,v in outline)/len(outline)
    width=max(abs(u-y) for u,v in outline)
    height=max(abs(v-z) for u,v in outline)
    b=min(bevel,.35*width,.35*height,thickness*.34)
    m.loft([[(side*x,u+(y-u)*t/width,v+(z-v)*t/height) for u,v in outline]
            for x,t in ((depth,b),(depth+b,0),(depth+thickness-b,0),(depth+thickness,b))],tone)


def stud(m,s,x,y,z,r):
    """A curtained dark border with a softly rolled steel centre."""
    def arc(profile,tint,n):
        m.loft([[(s*(x+d),y+a*r*cos(t),z+a*r*sin(t)) for t in circle(n)]
                for d,a in profile],tint)
    arc([(-6,1),(-2,1.08),(-1,1.)],INK,24)
    arc([(-5,.96),(-1.2,.96),(-.4,.87),(0,.74)],BLUED,24)
    arc([(-.7,.74),(.19,.74),(.42,.67)],WORN,24)
    arc([(-.5,.54),(.6,.54),(.92,.43)],INK,6)
    arc([(.7,.35),(1,.35)],JET,6)


def rounded(m,y,z,w,d,h,r,tone):
    """Rounded rectangle with small facets at the four corners."""
    c=min(w*.48,d*.48,r)
    p=[(cos(t)*c+(w*.5-c)*(-1 if cos(t)<0 else 1),
        sin(t)*c+(d*.5-c)*(-1 if sin(t)<0 else 1))
       for t in [a+.15708 for a in circle(20)]]
    b=min(h*.18,1.8)
    m.loft([[(f*x,y+f*u,z+v) for x,u in p] for v,f in
            ((0,.96),(b,1),(h-b,1),(h,.96))],tone)


def silhouette(m):
    # A soft round heel and thumb scallop blend into the long bevelled
    # ridge. The narrow facets catch a strip of light at grazing angles.
    oval=[(cos(t),sin(t)) for t in circle(24)]
    def section(z,u,w,d):
        def soft(v):
            return abs(v)**.60*(1 if v>=0 else -1)
        return [(soft(x)*w,u+soft(y)*d,z) for x,y in oval]
    m.loft([section(*data) for data in (
        (-288,86,35,68),(-283,86,36,71),(-258,91,35,71),(-211,106,36,68),
        (-188,113,36.8,67),(-165,120,36,67),(-143,125,35,65),(-122,132,34,65),
        (-110,130,34,64),(-100,129,34,65),(-91,125,36,73),(-79,118,36,90),
        (-68,112,34,96),(-51,125,32,102),(-42,129,31,98))],COAL)
    rounded(m,86,-299,78,150,15,13,BLACK)
    rounded(m,86,-294,80,151,7,14,COAL)
    rounded(m,86,-286,74,139,6,13,OIL)
    # The curved band is cast as one arc, with a flat reflected edge.
    arc=[(164,-118),(177,-127),(190,-133),(202,-135),(286,-135),(298,-133),
         (304,-128),(308,-119),(308,-81),(320,-65),(335,-55),(294,-63),
         (292,-80),(295,-109),(292,-119),(279,-124),(213,-124),(203,-120),
         (185,-98),(180,-71),(156,-62)]
    relief(m,1,-20,40,arc,COAL,1.37)
    relief(m,1,-11,22,[(219,-65),(239,-67),(229,-82),(226,-95),
           (229,-104),(238,-113),(228,-110),(218,-98),(216,-84)],OIL,1.5)
    for z in (-114,-108,-102,-96,-90):
        m.tablet(0,308,z,35,3,2,BLACK,.55)
    for s in (-1,1):
        relief(m,s,18,3,[(211,-132),(284,-132),(291,-129),(285,-128),(220,-128)],JET,.83)

    # Long polished planes turn through several arcs at the corners. Split
    # the silhouette at intervals so the shadow bake reaches the fingertips.
    quadrant=[(0,32),(12,31.82),(22,31.3),(24,30.88),(25.6,29.83),
              (27,28.4),(32.31,19.05),(33,17.1),(33.44,14.4),
              (33.44,-23.7),(33.03,-25.8),(32.1,-27.52),
              (29.3,-30.12),(27.52,-31.10),(25.7,-31.61),(0,-31.61)]
    contour=quadrant+[(-x,z) for x,z in quadrant[-2:0:-1]]
    m.loft([[(x*f,y,z*g) for x,z in contour] for y,f,g in
            ((20,.865,.854),(21.2,.902,.911),(23,.94,.947),
             (27,.993,.993),(30,1,1),(50,1,1),(120,1,1),(197,1,1),
             (255,1,1),(321,1,1),(370,1,1),(428,1,1),(441,.987,.986),
             (450,.936,.946),(456,.884,.922),(460,.868,.891),
             (461.7,.827,.856),(462,.78,.814))],ENAMEL)
    m.loft([[(x*f,y,z) for x,z in [(-32,-29),(32,-29),(35,-38),(35,-54),
             (34,-57),(31,-61),(27,-65),(22,-69),(16,-71),(-16,-71),
             (-22,-69),(-27,-65),(-31,-61),(-34,-57),(-35,-54),(-35,-38)]]
            for y,f in ((3,.61),(5,.72),(9,.86),(23,.97),(39,1),(56,1),
                        (109,1),(216,1),(277,1),(305,.91),(384,.91),
                        (422,.91),(441,.85),(448,.65))],COAL)
    for s in (-1,1):
        relief(m,s,26,9,[(32,-28),(439,-28),(436,-37),(27,-37)],JET,1.4)
        relief(m,s,23,10,[(294,-49),(435,-49),(432,-57),(292,-57)],OIL,1.3)
    for i in range(6):
        m.tablet(0,326+i*19,-74,55,14,10,BLACK,1.8)


def medallion(m,x,y,z,profile,metal,n=24):
    m.loft([[(x+r*cos(t),y+d,z+r*sin(t)) for t in circle(n)]
            for d,r in profile],metal)


def heel(m):
    """A dark inset backed by a soft radius. Its lip catches a thin highlight."""
    def layer(y,half,height,corner):
        return [(s*(half-corner)+corner*cos(t),y,
                 q*(height-corner)+corner*sin(t)-.82)
                for j,(s,q) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for t in ((j+i/5)*1.57079633 for i in range(6))]
    # A full return inside the rolled lip keeps the recess in shadow.
    m.loft([layer(y,w,h,c) for y,w,h,c in
            ((23,22.8,23.85,7.),(18.6,22.8,23.85,7.),
             (16.5,21.8,23.2,6.7),(15.8,20.7,22.1,6.6),
             (15.8,17.8,19.4,5.6),(16.1,16.93,18.63,5.),
             (17.2,15.95,17.74,4.9),(22.45,15.95,17.74,4.9))],OIL,True)
    m.loft([layer(y,w,h,4.4) for y,w,h in
            ((23,17,18),(18.7,17,18),(17.93,15,16.8))],BLACK)
    m.loft([layer(y,w,h,4.3) for y,w,h in
            ((18.7,14.89,16.4),(17.1,14.76,16.16),(16.68,14.02,15.5))],JET)
    for j in range(7):
        m.tablet(0,16.24,-13.78+1.87*j,25,1.61,1.13,OIL,.34)
    medallion(m,0,16.,6.74,[(1.1,5.4),(.1,5.28),(-.26,4.83)],BLACK)
    medallion(m,0,16.,6.74,[(.5,4.46),(-.44,4.46),(-.81,3.97)],STEEL)
    medallion(m,0,16.,6.74,[(.22,2.15),(-.99,2.15)],INK,12)
    # The darker lower cheek rounds into the gloved palm.
    for j in range(6):
        rounded(m,4.96,-59.6+j*4.18,36+j*1.37,6.,2.93,2.26,BLACK)
    for s in (-1,1):
        medallion(m,s*24.57,20.,-19.43,[(2.74,2.31),(-.48,2.31),(-1.,1.86)],JET,16)


def crown(m):
    """The low saddle is split down the centre, with rolled near-facing edges."""
    rounded(m,53.4,28.26,59,34,6.84,6.5,JET)
    rounded(m,54.3,34.18,54,29,3.7,4.2,OIL)
    for s in (-1,1):
        profile=[(5.72,34),(5.72,46.86),(6.08,48.25),(7.2,49.),
                 (20.6,49.),(22.93,47.71),(26.82,42.54),(27.1,41.73),
                 (27.1,35.21),(26.07,34)]
        m.loft([[(s*(15+f*(x-15)),y,40+g*(z-40)) for x,z in profile]
                for y,f,g in ((38,.88,.86),(38.74,.97,.96),(39.86,1.,1.),
                              (51,1.,1.),(58,.96,.94),(67,.76,.42))],OIL)
        # Burnished metal wells. No printed graphics or coloured inlays.
        medallion(m,s*15.63,38,41.92,[(.88,4.83),(-.63,4.7),(-1.1,4.33)],BLACK)
        medallion(m,s*15.63,38,41.92,[(.26,3.82),(-1.36,3.8),(-1.77,3.27)],WORN)
        medallion(m,s*15.63,38,41.92,[(-.32,2.82),(-1.98,2.82)],JET)
        for j in range(4):
            m.tablet(s*27.,42.5+2.88*j,36.33,1.03,1.53,5.08,STEEL,.26)
    rounded(m,422.,30.,17.8,26,4.2,3.1,JET)
    relief(m,1,-4.8,9.6,[(411,32),(411,44),(413,46),(422,46),
                          (431,36),(431,32)],OIL,1.1)
    medallion(m,0,411,41,[(1,2.95),(-.42,2.95),(-.82,2.37)],WORN,18)
    # Shallow curved shoulders follow the long bright top facet.
    for s in (-1,1):
        m.tube([(s*24.6,34,29.36),(s*24.6,48,29.36),
                (s*24.6,216,29.36),(s*24.6,429,29.36)],
               1.16,BLUED,10,axis=(0,0,1))
        m.tube([(s*11,76,30.94),(s*11,204,30.94),
                (s*11,364,30.94)],1.54,JET,10,axis=(0,0,1))
    for i in range(5):
        x=3.6*i-7.2
        m.tablet(x,162.,31.36,2.21,166.,1.29,BLUED,.48)
    for y in (74,365):
        m.turn(0,y,31.4,[(0,4.95),(1,4.95),(1.33,4.22)],JET,24)
        m.turn(0,y,32.1,[(0,3.36),(.87,3.36),(1.12,3.14)],STEEL,24)
        m.turn(0,y,32.62,[(0,1.8),(.71,1.8)],BLACK,6)

def flanks(m,s):
    # Two banks of angled flutes. The narrow return on the near edge makes
    # adjacent planes catch slightly different light during the wrist roll.
    for start,n in ((36.,10),(370.,6)):
        for j in range(n):
            y=start+j*7.46
            outline=[(y,-22.7),(y+1.2,-24.),(y+4.5,-24.),
                     (y+18.3,12.),(y+17.5,13.6),(y+13.8,13.6)]
            relief(m,s,32.61,2.86,outline,JET,.73)
            relief(m,s,34.46,1.42,[(y+.85,-21.66),(y+1.92,-22.64),
                   (y+14.84,12.),(y+13.97,12.)],BLUED,.33)
    # Long clean central facets with a dark recess and a curved inset.
    relief(m,s,32.52,1.74,[(123,-25),(130,-21.4),(352,-21.4),
           (363,-25)],OIL,.54)
    relief(m,s,32.5,2.21,[(221,-9),(223,6),(229,13),(308,13),
           (316,8),(316,-6),(310,-11),(227,-11)],JET,.72)
    relief(m,s,34,1.49,[(223,-5),(226,6),(231,10),(306,10),
           (313,6),(313,-5),(309,-9),(230,-9)],BLACK,.48)
    relief(m,s,34.3,2.1,[(228,-4),(230,5),(234,8),(301,8),
           (307,5),(307,-4),(302,-7),(234,-7)],BLUED,.69)
    relief(m,s,35.17,1.47,[(238,4),(299,4),(301,6),(236,6)],STEEL,.44)
    relief(m,s,31.,5.53,[(28,-44),(62,-42),(84,-48),(93,-57),(86,-63),
           (61,-59),(32,-59),(25,-56)],JET,1.16)
    for h in (-56,-52,-48):
        m.tablet(s*36,49,h,4,34,2.1,ENAMEL,.6)
    relief(m,s,31,6,[(162,-46),(220,-47),(230,-54),(219,-59),
           (181,-57),(164,-59),(157,-55)],OIL,1.5)
    for i in range(7):
        m.tablet(s*37,168+4*i,-56,2,2,8,BLUED,.45)
    for y,z,r in ((210,-53,5),(261,-51,8),(135,-51,5),(106,-53,4)):
        stud(m,s,37,y,z,r)


def wrap(m,s):
    # Keep a matte edge around the darker pebbled centre, with no emblem.
    relief(m,s,20,18,[(24,-272),(28,-245),(57,-153),(78,-103),
           (88,-97),(153,-97),(176,-103),(184,-119),(177,-150),
           (145,-264),(128,-274),(37,-274)],BLACK,2.87)
    relief(m,s,33,7,[(31,-267),(34,-246),(62,-156),(81,-107),
           (90,-101),(154,-101),(169,-107),(179,-118),(171,-149),
           (139,-260),(125,-268),(45,-268)],RUBBER,1.98)
    relief(m,s,38,3.25,[(43,-253),(74,-149),(89,-114),(152,-112),
           (168,-119),(162,-145),(134,-246),(119,-256),(54,-256)],GRAIN,.91)
    # Broad stipples are actual relief. The shader supplies the finer grain.
    for j in range(20):
        z=-239+j*5.72
        for i in range(11):
            y=62+j*1.71+6.29*i+(j%2)*3.15
            if min(hypot(y-u,z-v) for u,v in ((97,-119),(117,-248)))<13:
                continue
            m.loft([[(s*x,y+r*cos(t),z+r*sin(t)) for t in circle(6)]
                    for x,r in ((40.97,2.73),(41.49,2.44),(41.95,1.54))],GRAIN)
    for y,z in ((97,-119),(117,-248)):
        stud(m,s,42.91,y,z,8.24)


def endcap(m,rng):
    # A closed satin silhouette. A pair of restrained knurled collars
    # interrupts the reflected ceiling strips, with no bright paint.
    rim(m,[(431,19),(461,21),(467,24),(483,24),(489,27),(510,38),
           (527,40),(534,40),(538,39),(557,39),(560,42),(590,42),
           (670,42),(754,42),(840,42),(870,42),(879,41),(887,36),
           (890,30),(890.5,22)],OIL,56)
    for u,v,r,paint in ((469,477,25,ENAMEL),(498,504,36,BLUED),(512,533,41,JET),
                        (542,553,40,ENAMEL),(565,582,43,JET),(591,829,42.6,ENAMEL),
                        (835,861,43,JET),(870,877,42.7,BLUED)):
        rim(m,[(u,r-2),(u+.9,r),(v-.9,r),(v,r-2)],paint,56)
    for u in (508,537,556,586,864):
        r=39.7 if u<560 else 42.3
        rim(m,[(u-.7,r-1),(u,r),(u+.5,r-1)],STEEL)
    for u,l,r in ((516,13,41),(837,23,43)):
        for t in circle(52):
            a,b=r*cos(t),r*sin(t)
            m.tube([(a,u,b),(a,u+l,b)],1.26,ENAMEL,8)
    rim(m,[(888,27),(890.7,26),(891,24)],BLUED)
    rim(m,[(890,21),(891.8,20),(892,18)],BLACK)
    # Fine, irregular wear broken across the last rolled seam.
    for k in range(15):
        t=rng.uniform(0,6.28)
        r=42.63
        u=rng.uniform(872,875)
        m.tube([(r*cos(t),u,r*sin(t)),(r*cos(t),u+rng.uniform(.6,1.2),r*sin(t))],
               rng.uniform(.28,.58),WORN,6)
    for s in (-1,1):
        for y,z in ((61,15.4),(135,-19),(170,14.4),(339,-22.7),(389,15.4)):
            for j in range(3):
                u=y+j*rng.uniform(4.,7.)
                w=rng.uniform(1.2,4.3)
                v=z+rng.uniform(-.3,.3)
                relief(m,s,32.8,1.72 if z<-20 else .93,[(u,v),
                       (u+.78,v+.57),(u+w,v+.59),(u+w-.54,v+.11)],WORN,.09)


def build():
    m=Carving()
    silhouette(m)
    heel(m)
    crown(m)
    for s in (-1,1):
        flanks(m,s)
        wrap(m,s)
    endcap(m,Random(8402))
    # This pivot is shared with ValeHands. Preserve the old rig origin
    # even if a bead, casting or return is adjusted in a future art pass.
    center=(0.,447.5,-125.)
    factor=.416/889.
    m.p[:]=[tuple((v-c)*factor for v,c in zip(p,center)) for p in m.p]
    return {"ValeSidearm":[m.finish("ValeSidearm")]}
