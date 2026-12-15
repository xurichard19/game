"""Solid fictional display sculpture for the Wynd police collection.

The ornament is drawn around a common silhouette in local art coordinates.
Only the combined artwork is centred and scaled to metres, with +Y along
the long axis and both sides finished for independent use in a scene.
"""
from math import cos, sin
from random import Random

from Keep import Carving, circle


BLACK = "84_29_31_32"
COAL = "84_48_50_48"
RUBBER = "85_41_43_40"
GRAIN = "85_58_59_56"
ENAMEL = "82_56_62_66"
OIL = "82_43_47_50"
BLUED = "82_70_78_84"
GLINT = "83_145_147_142"
WORN = "83_107_113_112"
IVORY = "86_195_187_159"
GRAPHITE = "86_94_100_102"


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
    m.loft([[(s*(x+d),y+a*cos(t),z+a*sin(t)) for t in circle(16)]
            for d,a in ((-4,r*.86),(-1,r),(0,r*.83))],OIL)
    m.tube([(s*(x-.8),y,z),(s*(x+.4),y,z)],r*.6,WORN,12,axis=(0,1,0))
    m.tube([(s*x,y,z),(s*(x+.75),y,z)],r*.37,BLACK,6,axis=(0,1,0))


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
        (-288,86,35,68),(-283,86,38,71),(-258,91,39,71),(-211,106,40,68),
        (-188,113,41,67),(-165,120,40,67),(-143,125,39,65),(-122,132,37,65),
        (-110,130,36,64),(-100,129,36,65),(-91,125,36,73),(-79,118,36,90),
        (-68,112,34,96),(-51,125,32,102),(-42,129,31,98))],COAL)
    rounded(m,86,-299,78,150,15,13,BLACK)
    rounded(m,86,-294,80,151,7,14,COAL)
    rounded(m,86,-286,74,139,6,13,OIL)
    # The curved band is cast as one arc, with a flat reflected edge.
    arc=[(164,-118),(177,-127),(190,-133),(202,-135),(286,-135),(298,-133),
         (304,-128),(308,-119),(308,-81),(320,-65),(335,-55),(294,-63),
         (292,-80),(295,-109),(292,-119),(279,-124),(213,-124),(203,-120),
         (185,-98),(180,-71),(156,-62)]
    relief(m,1,-20,40,arc,COAL,2)
    relief(m,1,-11,22,[(219,-65),(239,-67),(229,-82),(226,-95),
           (229,-104),(238,-113),(228,-110),(218,-98),(216,-84)],OIL,1.5)
    for z in (-114,-108,-102,-96,-90):
        m.tablet(0,308,z,35,3,2,BLACK,.55)
    for s in (-1,1):
        relief(m,s,18,3,[(203,-132),(288,-132),(299,-127),(284,-129),(217,-129)],BLACK)

    contours=[(-33,14),(-26,28),(-21,32),(21,32),(26,28),(33,14),
              (33,-24),(31,-29),(26,-33),(-26,-33),(-31,-29),(-33,-24)]
    m.loft([[(x*f,y,z*g) for x,z in contours] for y,f,g in
            ((20,.77,.72),(27,.95,.92),(36,1,1),(432,1,1),(451,.93,.96),
             (459,.87,.89),(462,.80,.81))],ENAMEL)
    m.loft([[(x*f,y,z) for x,z in [(-32,-29),(32,-29),(35,-38),(35,-57),
             (27,-65),(19,-71),(-19,-71),(-27,-65),(-35,-57),(-35,-38)]]
            for y,f in ((3,.61),(7,.8),(22,.96),(52,1),(277,1),(305,.91),
                        (422,.91),(441,.85),(448,.65))],COAL)
    for s in (-1,1):
        relief(m,s,26,9,[(32,-28),(439,-28),(436,-37),(27,-37)],OIL,1.4)
        relief(m,s,23,10,[(294,-49),(435,-49),(432,-57),(292,-57)],OIL,1.3)
    for i in range(6):
        m.tablet(0,326+i*19,-74,55,14,10,BLACK,1.8)
    for y,w,d,h in ((56,56,30,17),(422,14,21,14)):
        m.tablet(0,y,29,w,d,7,OIL,1.8)
        m.tablet(0,y,32,w*.76,d*.71,h,BLACK,2)
    for s in (-1,1):
        m.tube([(s*15,45,42),(s*15,44,42)],3,IVORY,12)
    m.tube([(0,415,40),(0,414,40)],3,IVORY,12)
    m.tablet(0,158,30,26,152,3,BLUED,.8)
    for j in range(5):
        m.tablet(j*4-8,158,32,1.2,146,1.5,OIL,.4)


def flanks(m, s):
    # Recessed-looking inset, layered arcs and a small inventory stamp.
    relief(m,s,32,1.5,[(112,-23),(132,11),(407,11),(404,-23)],BLUED,.6)
    relief(m,s,32,2.1,[(117,-22),(136,9),(402,9),(400,-22)],ENAMEL,.55)
    for offset,n in ((41,11),(363,6)):
        for i in range(n):
            u=offset+6.6*i
            relief(m,s,32,3.7,[(u,-25),(u+14,14),(u+18,14),(u+4,-25)],OIL,.85)
            relief(m,s,35,1,[(u+2,-22),(u+14,12),(u+15,12),(u+3,-22)],BLUED,.25)
    relief(m,s,32,3.5,[(223,-7),(228,11),(317,11),(322,4),(321,-6),(317,-9),(225,-9)],OIL,1)
    relief(m,s,35,1.6,[(226,-5),(232,9),(312,9),(318,5),(318,-4),(315,-7)],BLUED,.5)
    relief(m,s,30,6.5,[(28,-44),(62,-42),(84,-48),(93,-57),(86,-63),(61,-59),
           (32,-59),(25,-56)],BLACK,1.1)
    for h in (-56,-52,-48):
        m.tablet(s*36,49,h,4,34,2.1,ENAMEL,.6)
    relief(m,s,31,6,[(162,-46),(220,-47),(230,-54),(219,-59),
           (181,-57),(164,-59),(157,-55)],OIL,1.5)
    for i in range(7):
        m.tablet(s*37,168+4*i,-56,2,2,8,BLUED,.45)
    stud(m,s,38,210,-53,5)
    stud(m,s,37,261,-51,8)
    stud(m,s,37,135,-51,5)
    stud(m,s,37,106,-53,4)
    for k in range(3):
        u=136+k*6
        relief(m,s,34,1,[(u,-14),(u+6,-1),(u+9,-1),(u+3,-14)],IVORY,.15)
    for i in range(14):
        # Painted hash marks on the enamel rather than a real marking.
        x=35*s
        m.tablet(x,168+i*2.7,-11,.95,1+(i%2)*.4,5+i%3,GRAPHITE,.19)

    plate=[(24,-273),(57,-153),(81,-97),(166,-95),(185,-113),
           (177,-150),(145,-265),(128,-274)]
    relief(m,s,20,18,plate,BLACK,3)
    relief(m,s,33,7,[(34,-267),(62,-156),(85,-103),(160,-103),(180,-114),
           (171,-149),(139,-259),(126,-268)],RUBBER,2.2)
    relief(m,s,39,2,[(47,-254),(77,-150),(94,-119),(163,-118),
           (157,-148),(128,-247),(117,-255)],GRAIN,.6)
    for u,z in ((97,-119),(117,-248)):
        stud(m,s,43,u,z,8)
    for j in range(6):
        u=64+5*j
        relief(m,s,39,3,[(u,-222),(u+10,-209),(u+12,-209),(u+2,-222)],BLACK,.45)
    # Blackthorn sprig in a worn oval of dark embossed rubber.
    m.tube([(s*39,107,-182),(s*42,107,-182)],22,BLACK,28,axis=(0,1,0))
    m.tube([(s*40,107,-182),(s*43,107,-182)],19,RUBBER,28,axis=(0,1,0))
    for shape in [[(101,-197),(107,-182),(106,-165),(110,-170),(109,-184)],
                  [(108,-179),(118,-173),(117,-179),(108,-185)],
                  [(105,-183),(97,-177),(97,-184),(104,-189)]]:
        relief(m,s,42,2,shape,BLUED,.3)


def endcap(m,rng):
    # A single solid turned shape with satin bands and a sealed dark face.
    rim(m,[(431,19),(462,21),(467,24),(483,24),(489,27),(510,38),(527,40),
           (534,40),(538,39),(557,39),(560,42),(870,42),(879,41),(887,36),
           (890,30),(890.5,22)],OIL)
    for u,v,r,paint in ((469,477,25,ENAMEL),(498,504,36,BLUED),(512,533,41,BLACK),
                        (542,553,40,ENAMEL),(565,582,43,COAL),(591,714,42.6,ENAMEL),
                        (718,829,42.5,ENAMEL),(835,861,43,COAL),(870,877,42.7,BLUED)):
        rim(m,[(u,r-2),(u+.9,r),(v-.9,r),(v,r-2)],paint)
    for u in (508,537,556,586,716,864):
        r=39.7 if u<560 else 42.3
        rim(m,[(u-.7,r-1),(u,r),(u+.5,r-1)],WORN)
    for u,l,r in ((516,13,41),(567,13,43),(837,23,43)):
        for t in circle(40):
            a,b=r*cos(t),r*sin(t)
            m.tube([(a,u,b),(a,u+l,b)],1.32,ENAMEL,6)
    rim(m,[(888,27),(890.7,26),(891,24)],BLUED)
    rim(m,[(890,21),(891.8,20),(892,18)],BLACK)
    for s in (-1,1):
        for k in range(4):
            u=610+4*k
            m.tablet(42.65*s,u,-3,1,1.9,8,IVORY,.25)
        for k in range(19):
            m.tablet(42.62*s,631+2*k,-2,1,rng.uniform(.8,1.4),rng.uniform(3,6),GRAPHITE,.19)
    # Small flakes along the rolled edge break the otherwise continuous
    # highlight. Vary their spacing and width deterministically.
    for k in range(21):
        t=rng.uniform(0,6.28)
        r=42.63
        u=rng.uniform(872,875)
        m.tube([(r*cos(t),u,r*sin(t)),(r*cos(t),u+rng.uniform(.6,1.2),r*sin(t))],
               rng.uniform(.28,.72),WORN,6)


def build():
    m=Carving()
    silhouette(m)
    for s in (-1,1):
        flanks(m,s)
    endcap(m,Random(8402))
    center=[(min(a)+max(a))*.5 for a in zip(*m.p)]
    factor=.416/(max(v[1] for v in m.p)-min(v[1] for v in m.p))
    m.p[:]=[tuple((v-c)*factor for v,c in zip(p,center)) for p in m.p]
    return {"ValeSidearm":[m.finish("ValeSidearm")]}
