"""Original dark compact showpiece for the Wynd locker.

A common origin links the display and both moving pieces. Keep the support
ellipse and the moving curved part centred on the hand animation tracks.
"""
from math import copysign, cos, hypot, pi, sin
from random import Random

from Keep import Carving, circle


# A polished dark finish follows the long curves. Softer mouldings and the
# duller metal in the seams break up its highlights without any transfers.
BLUED = "95_51_55_59"
STEEL = "95_62_66_69"
CHARCOAL = "95_38_40_43"
VARNISH = "95_45_48_51"
GRAPHITE = "95_67_71_74"
BLACK = "82_32_34_37"
GREY = "83_91_97_101"
NICKEL = "83_123_128_131"
SILVER = "83_151_154_153"
INK = "84_13_15_16"
SHADOW = "84_22_23_23"
SOFT = "84_41_42_43"
RUBBER = "85_32_33_32"
LEATHER = "85_43_44_44"


def panel(m, outline, depth, tint, roll=1., offset=0.):
    """Roll the perimeter on both faces of the casting."""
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


def rivet(m,x,y,z,r,stem=BLUED):
    """Fine dark seam with a low burnished crown."""
    s=copysign(1,x)
    def roll(profile,color,n=16):
        m.loft([[(x+t*s,y+h*r*cos(a),z+h*r*sin(a)) for a in circle(n)]
                for t,h in profile],color)
    roll([(-2.1,1.17),(.19,1.17),(.42,1.10)],SHADOW)
    roll([(.13,1.03),(.62,1.03),(.95,.97),(1.24,.80),(1.3,.64)],stem)
    roll([(1.04,.53),(1.38,.53),(1.49,.43)],BLACK)
    roll([(1.36,.34),(1.51,.34)],INK)


def sweep(m,profile,tint,n=32):
    """A softened oval extruded along the silhouette with a changing centre."""
    m.loft([[(sin(t)*a,y,z+cos(t)*b) for t in circle(n)]
            for y,z,a,b in profile],tint)


def belt(m,z,rows,color,n=32):
    sweep(m,[(y,z,r,r) for y,r in rows],color,n)


def curve(m,profile,tint,power=.65,n=24):
    """Sweep a softly rounded rectangular cross section in the upright plane."""
    def soft(k):
        return copysign(abs(k)**power,k)
    m.loft([[(w*soft(cos(t)),y+r*soft(sin(t)),z) for t in circle(n)]
            for z,y,w,r in profile],tint)


def recess(m,x,y,z,length,height,width,depth,tint):
    """A folded oval lip. Its curved inner return casts a real shadow into the well."""
    sign=copysign(1,x)
    def contour(offset,r):
        return [(x+sign*offset, y+end*(length-height)*.5+r*cos(t), z+r*sin(t))
                for end in (-1,1) for t in (end*-pi/2+j*pi/8 for j in range(9))]
    a=height*.5
    b=a-width
    c=min(.4*width,.33*depth)
    m.loft([contour(d,r) for d,r in ((-.75,a),(depth-c,a),(depth,a-c),
                                    (depth,b+c),(depth-c,b),(-.75,b))],tint,True)
    m.loft([contour(d,b+c) for d in (-.72,.16)],INK)


def open_tail(m):
    # Flat sliver of light along the edge of each arm, negative space in between.
    curve(m,[(87,19,9,6),(88,19,12,8),(93,18,13,10),(115,15,13.5,11),
             (143,14,14,11.6),(164,15,15,12.4),(179,18,16,14.1),
             (192,19,16,15.2),(202,20,15,14.7),(206,21,11,12)],SOFT,.63)
    curve(m,[(86,15,8,4),(88,14,12,7),(110,10,14,7),(140,8,15,7),
             (168,8,16,7),(190,9,16.5,7.5),(202,11,15.6,7.3),
             (206,14,11,4)],RUBBER,.51)
    for j in range(18):
        z=93+j*6.2
        y=.9+.0013*(z-155)**2
        m.tablet(0,y,z,25.3,4.,2.9,RUBBER,.85)
    panel(m,[(9,183),(15,172),(28,166),(38,176),(42,196),
             (37,205),(20,208),(10,204)],32,BLUED,2.8)
    for s in (-1,1):
        panel(m,[(25,177),(39,177),(46,173),(218,173),(223,176),
                 (223,185),(216,188),(53,188),(40,191),(21,191)],
              7.4,CHARCOAL,1.24,s*14)
        panel(m,[(39,182),(54,178),(205,178),(206,182),(52,184)],
              2.3,BLACK,.61,s*17.13)
        panel(m,[(16,182),(22,175),(36,175),(40,190),(34,201),
                 (20,201),(15,198)],5.,VARNISH,1.4,s*15.6)
        rivet(m,18.1*s,27,189,4.1,GRAPHITE)
        m.tube([(s*14,41,186.9),(s*14,205,186.9)],1.41,STEEL,10,axis=(0,0,1))


def handle(m):
    # A broad plain surface shows the soft changing planes under the hand.
    base=[(35,262,11,23),(36,262,16,27),(40,262,17.5,28),
          (48,264,16,25),(66,269,16.8,23.8),(84,273,17,23),
          (103,279,16.9,22),(117,282,17,22),(123,282,17.7,24),
          (130,281,18,30),(137,280,18.45,36),(144,278,18.7,41),
          (154,279,19,40),(164,280,18,36)]
    curve(m,base,SOFT,.75)
    curve(m,[(33,261,12,25),(34.6,261,17,28),(38,261,18,29),
             (41,262,17.8,28.5),(42,262,17,26)],CHARCOAL,.76)
    curve(m,[(43,262,15.3,24),(44,263,17.5,26.3),(48,264,16.6,25.5),
             (69,270,17.2,23.8),(87,274,17.41,23.3),(107,280,17.28,22.7),
             (114,282,17.5,22.3),(116,282,16,21)],LEATHER,.77)
    # Rounded negative space with a thin cast rim.
    panel(m,[(289,131),(300,116),(305,106),(310,101),(317,99),(355,99),
             (366,101),(372,105),(375,110),(386,145),(379,146),
             (369,112),(364,108),(355,106),(319,106),(314,108),
             (310,113),(308,122),(304,134)],14.8,CHARCOAL,1.34)
    panel(m,[(321,148),(330,148),(326,141),(324,132),(325,125),
             (330,119),(339,117),(339,115),(331,115),(324,118),
             (320,124),(318,132)],8.6,VARNISH,1.38)


def insert(m):
    # Preserve the animated centreline and a narrow highlight along the entire arc.
    rows=[(3,459,11.4,19.8),(7,458,12.8,21.4),(13,455,13,21),
          (22,451,13,21),(35,444,13,21),(46,439,13,21),
          (58,435,13,21),(71,430,13,21),(83,427,13,21),
          (99,423.5,13,21),(113,421,13,21),(137,417,13,21),
          (159,414,13,21)]
    curve(m,rows,CHARCOAL,.44)
    curve(m,[(0,459,11,21),(1,459,14,22.5),(6,459,14,23.4),
             (8,458,13.2,22.8)],BLACK,.48)
    curve(m,[(6,459,13.6,22.7),(7,459,14.2,23.35),
             (8.25,458,14.25,23.31),(9,458,12.8,21.6)],STEEL,.48)
    for s in (-1,1):
        profile=[(9,458,13,21),*rows[2:-1]]
        for x,dy,width,paint in ((12.43,0,4.74,BLACK),(12.77,0,3.58,STEEL),
                                 (13.1,2.8,.7,GREY),(12.4,-12.2,1.45,BLUED)):
            m.loft([[(s*(x+cos(a)*.85),y+dy+sin(a)*width,z) for a in circle(12)]
                    for z,y,_,_ in profile],paint)
        for z,y in ((13,455),(17,454)):
            press(m,13.4*s,y,z,26.,1.95,1.6,BLUED,.65)


def saddle(m):
    """Soft transition from rounded top into the lower, broad matte moulding."""
    panel(m,[(230,164),(240,142),(253,138),(278,137),(302,140),
             (317,143),(366,143),(375,146),(388,158),(380,178),
             (273,180),(236,176)],38,SOFT,3.)
    panel(m,[(377,161),(384,123),(391,116),(441,116),(447,122),
             (452,165),(446,178),(399,177)],34,CHARCOAL,1.88)
    panel(m,[(383,124),(384,117),(389,115),(443,115),(448,120),
             (447,124),(434,123)],35.8,BLACK,1.47)
    for s in (-1,1):
        x=s*19.
        rivet(m,x,288,153,5.37,CHARCOAL)
        panel(m,[(286,148),(293,148),(304,155),(307,157),(304,161),
                 (291,159),(285,158),(284,154)],4.68,BLUED,1.36,s*20.85)
        for j in range(3):
            press(m,s*23.5,291+j*3,154+j*.61,1.32,4.98,1.26,CHARCOAL,.48)
        rivet(m,x,366,155,3.32,BLUED)
        rivet(m,s*17.1,398,139,3.77,STEEL)


def shell(m):
    # Long, uninterrupted blue-black curves carry the overhead strip reflection.
    sweep(m,[(187,190,17,17),(191,190,19,20),(230,190,19.2,21.4),
             (317,190,19.2,21.4),(389,190,19.2,21.4),
             (450,190,19.2,21.4),(464,190,18.1,20.4),
             (471,189,16.5,18.1)],BLUED,48)
    panel(m,[(201,168),(223,166),(235,161),(357,161),
             (371,158),(388,159),(397,161),(449,161),(461,169),
             (462,190),(450,197),(222,194),(203,188)],35.3,CHARCOAL,3.4)
    # Rounded join with the slender parallel arms. The rolled ridge is visible
    # on the near-facing surface during the initial lift from the locker.
    sweep(m,[(177,185,13,16),(178,185,15,18),(182,186,17,20),
             (190,188,19.7,22.6),(196,189,20.31,23.5),
             (208,189,20.5,23.7),(216,189,20.5,23.7),
             (218,189,19.6,22.6)],CHARCOAL,40)
    sweep(m,[(177,185,12.93,15.92),(178,185,15.3,18.2),
             (179.2,185.5,15.96,18.68),(180,185.5,15.64,18.72)],STEEL,40)
    sweep(m,[(175.2,186,9.45,12.48),(175.87,186,11.26,13.12),
             (177.8,186,12.1,13.9)],BLACK,36)
    m.tube([(0,176.2,191),(0,174.97,191),(0,174.5,191)],[5.,5.,4.24],BLUED,24)
    m.tube([(0,175,191),(0,174.2,191)],2.27,INK,16)
    sweep(m,[(206,189,20.1,23.7),(207,189,21.4,24.47),
             (210,189,21.4,24.47),(211,189,20.1,23.7)],BLACK,40)
    sweep(m,[(213,189,20.1,23.19),(213.6,189,20.99,24.2),
             (215,189,20.99,24.2),(215.5,189,20.1,23.19)],STEEL,40)
    # A single flattened facet follows the compound radius over the heel.
    panel(m,[(177,195),(178,202),(181,207),(193,213),(203,214),
             (204,204),(199,192)],19.6,CHARCOAL,2.)
    for i in range(3):
        m.tablet(0,194.61+i*3.31,212.5+i*.31,14,1.63,1.23,BLUED,.35)
    for s in (-1,1):
        # The paired arms continue into a bead at each shoulder.
        panel(m,[(192,168),(225,167),(245,171),(340,171),(367,173),
                 (374,177),(369,183),(306,183),(207,186),
                 (188,184)],5.15,BLACK,1.18,s*17.92)
        panel(m,[(194,172),(223,171),(244,175),(345,175),(365,177),
                 (366,181),(251,181),(198,182)],3.63,CHARCOAL,.94,s*19.84)
        m.tube([(s*19.92,211,180.7),(s*19.92,366,180.7)],
               1.3,STEEL,10,axis=(0,0,1))
        rivet(m,20.4*s,222,174,4.82,STEEL)
        rivet(m,19.1*s,245,166,3.8,CHARCOAL)
        panel(m,[(195,157),(204,151),(209,151),(214,166),(210,176),
                 (201,175)],6.2,BLUED,1.42,s*10.68)
        rivet(m,13.72*s,204,158,3.28,VARNISH)
        m.tube([(s*12.56,221,204.27),(s*12.56,226,205.2),
                (s*12.56,390,205.2),(s*12.56,442,205.2),(s*12.56,449,204.2)],
               [.6,1.74,1.74,1.74,.6],STEEL,10,axis=(0,0,1))
        # Gloss of a slim silver inlay inside a deep, lacquered border.
        recess(m,s*19.13,408,190,54.1,16.3,2.31,1.44,CHARCOAL)
        press(m,s*19.64,407,190,43.67,10.63,1.91,GREY,4.6)
        panel(m,[(386,188),(390,185.64),(425,185.64),(428,189),
                 (427,192),(424,194),(390,194),(386,191.5)],
              2.12,NICKEL,.67,18.96*s)
        panel(m,[(389,190),(391,187.8),(416,187.8),(419,190),
                 (416,193.51),(392,193.51)],1.76,SILVER,.45,19.34*s)
        press(m,s*20.04,420,189,1.62,7.,1.13,BLUED,.48)
        for y in (288,364,442):
            panel(m,[(y-4,199),(y-3,204),(y+3,204),(y+4,199)],
                  5.4,CHARCOAL,.88,s*14.8)
            rivet(m,17.4*s,y,201,1.66,GRAPHITE)
    m.tube([(-14.72,205,158),(14.72,205,158)],3.46,BLACK,16,axis=(0,1,0))


def crown(m):
    """A low castellated rim, recessed shadow shapes and a softly rolled top edge."""
    # The crown leans back a little, leaving a clean break in the reflected strip.
    pedestal=[(219,205),(222,212),(232,219),(247,219),
              (258,214),(262,209),(261,204)]
    panel(m,pedestal,25.2,BLACK,1.9)
    for s in (-1,1):
        panel(m,[(224,206),(225,213),(234,217),(241,217),(259,211),
                 (258,206)],5.26,VARNISH,1.52,s*11.41)
        rivet(m,s*13.89,237,211,3.54,STEEL)
    # A hollow rolled edge makes the small top silhouette read against the sky.
    def roll(stops,color):
        m.loft([[(r*cos(t),237+r*sin(t)+.154*(z-216),z-.154*r*sin(t))
                 for t in circle(48)] for z,r in stops],color,True)
    roll([(215,12),(217,14.3),(219,14.5),(220,14),
          (220,10.7),(216,10.7)],BLUED)
    roll([(219.3,10.47),(219.7,11.67),(222.5,11.67),
          (223.4,12.1),(230.9,12.1),(232,11.2),(232,9.1),
          (231.3,8.43),(220,8.43)],CHARCOAL)
    roll([(220,8.9),(225,8.9),(229,8.7),(229.3,6.7),
          (228.8,6.22),(220,6.22)],SHADOW)
    roll([(229.8,12.03),(230.41,12.31),(231.1,12.12),(231.3,11.67)],STEEL)
    # Low relief scallops cluster around the band, with narrower bright edges.
    for i,angle in enumerate(circle(48)):
        if i%12 in (0,1,11):
            continue
        u,v=11.93*cos(angle),11.93*sin(angle)
        m.tube([(u,237+v+.154*h,216+h-.154*v) for h in (7.2,13.96)],
               .52,BLUED,6)
    for t in circle(4):
        dx,dy=cos(t),sin(t)
        profile=[(11.44,2.86),(12.39,2.77),(12.6,2.48),
                 (12.64,2.25),(12.23,1.91),(11.53,1.9)]
        m.loft([[((u*dx+r*dy*cos(a)),238.59+u*dy-r*dx*cos(a),
                  226.31-.154*u*dy+r*sin(a)) for a in circle(24)]
                for u,r in profile],STEEL,True)
        m.tube([(u*dx,238.59+u*dy,226.31-.154*u*dy) for u in (10.61,12.17)],
               1.96,INK,20,axis=(0,0,1))
    m.turn(0,237,0,[(215,9.8),(218.5,9.62),(219,9.12)],BLACK,36)
    # Short taper on the rear shoulder and two burnished pressed dots.
    for s in (-1,1):
        m.tube([(s*8,221.6,208.32),(s*8,220.16,208.32)],
               1.85,GRAPHITE,16)
        m.tube([(s*8,220.5,208.32),(s*8,219.85,208.32)],
               1.14,INK,16)


def crest(m):
    # A single, long strip catches the key light. Dark interruptions at the
    # near and far shoulders keep this reflection broken up as the arm moves.
    sweep(m,[(264,207,7,3.6),(270,207,9.1,5.8),
             (343,207,9.1,5.8),(353,208,8.8,5.6),
             (360,210,8.7,6.6),(446,210,8.7,6.6),(451,210,7.5,6.4)],
          VARNISH,32)
    sweep(m,[(402,210.7,6,6),(417,211.3,7.9,7.4),
             (591,211.3,7.9,7.4),(616,211.3,7.31,7.2),
             (623,211,6.1,5.9),(625,211,4.5,4.7)],CHARCOAL,32)
    for y in (449,599):
        sweep(m,[(y,211,7.65,6.7),(y+1.2,211,8.71,8.29),
                 (y+5.12,211,8.71,8.29),(y+6.2,211,7.65,6.7)],BLUED,32)
    for s in (-1,1):
        m.tube([(s*6.12,359,211),(s*6.12,462,212),(s*6.12,599,212)],
               1.63,BLACK,10,axis=(0,0,1))
        m.tube([(s*6.5,295,210.1),(s*6.5,349,210.1)],
               1.22,BLUED,10,axis=(0,0,1))
    # Leave a narrow dark seam in the moulding in place of a graphic.
    m.tablet(0,389,215,4.9,43.5,1.88,BLACK,.55)
    m.tablet(0,391,216.1,2.21,38.1,.98,SHADOW,.26)
    for y in (327.,339.):
        m.turn(0,y,212.16,[(0.,2.7),(.7,2.7),(.98,1.8)],STEEL,20)
        m.turn(0,y,212.74,[(0.,1.67),(.56,1.67)],SHADOW,20)


def cushion(m):
    """Continuous elliptical corrugation, soft outer ribs with a deep narrow valley."""
    # The local hand centre is (0,.122,.080). The exterior envelope is
    # 48 by 52 throughout the contact patch. Keep the ring ends clear of it.
    profile=[(455.3,20.8,21),(459,22,24),(461,22.7,24.7)]
    steps=43
    gap=151./steps
    for i in range(steps):
        for u,d in ((.0,-1.54),(.14,-1.2),(.26,-.41),(.39,-.08),
                    (.57,0.),(.71,-.14),(.86,-.61)):
            profile.append((462+gap*(i+u),24+d,26+d))
    profile.extend([(613,22.5,24.5),(614,22.38,24.2),(616,19.9,22)])
    sweep(m,[(y,188,w,h) for y,w,h in profile],RUBBER,32)
    for y in (456,613.6):
        sweep(m,[(y+t,188,w,w+2) for t,w in ((-3.11,21.1),(-1.66,24.4),
                 (-1.,24.9),(2.76,24.9),(3.62,24.5),(4.97,21.46))],SOFT,40)
    for y in (452.86,617.75):
        sweep(m,[(y+t,188,w,w+2) for t,w in (
                (-1.24,21.42),(-.5,24.36),(.24,24.36),(.94,22.78))],CHARCOAL,40)
    for side in (-1,1):
        # One inset accent on the curved rubber near the seam.
        m.tube([(side*x,467,188) for x in (21,24.46,25.)],
               [4.22,4.22,3.78],CHARCOAL,24,axis=(0,1,0))
        rivet(m,24.8*side,467,188,2.54,GRAPHITE)


def loop(m):
    """The far silhouette is deliberately light and open against the room."""
    sweep(m,[(612,188,16,18),(614,188,20,21.25),
             (626,188,20,21.25),(629,188,18,20)],
          VARNISH,40)
    panel(m,[(603,201),(606,214),(611,221),(621,221),
             (626,218),(629,204)],14.,CHARCOAL,1.77)
    for side in (-1,1):
        panel(m,[(609,206),(611,218),(614,222),(620,223),
                 (625,215),(629,199)],5.8,BLUED,1.48,side*8.24)
        rivet(m,11.15*side,617,215,2.2,STEEL)
    def rim(stops,paint):
        m.loft([[(r*sin(t),617+u,230+r*cos(t)) for t in circle(40)]
                for u,r in stops],paint,True)
    rim([(-6,11.74),(-5.5,12.41),(-4.46,12.96),(5.11,12.96),
         (6.31,12.4),(6.87,11.56),(6.87,10.94),
         (6.12,9.87),(-5.16,9.87),(-6.,10.49)],CHARCOAL)
    rim([(-6.11,11.33),(-6.18,11.73),(-5.32,12.31),(-5.33,11.2)],STEEL)
    rim([(-4.31,10.17),(1.,10.19),(.66,9.72),(-4.12,9.72)],SHADOW)
    m.tablet(0,617,216,3.1,5.4,14.9,CHARCOAL,.69)
    m.tablet(0,614.52,227.32,1.97,.97,3.4,GREY,.28)


def satin(m):
    # A closed, uninterrupted cap with two extremely narrow rolled seams.
    # Long faces are split up for the visibility bake where they leave the hand.
    belt(m,188,[(621,15),(624,17.8),(626,18.9),(630,19.4),(653,19.4),
                (666,19.4),(694,19.4),(749,19.4),(785,19.4),(818,19.4),
                (819,19.15),(820,18.51),(820.5,17.78)],VARNISH,48)
    for y in (630.5,814):
        belt(m,188,[(y-.61,19),(y,19.67),(y+.91,19.67),
                    (y+1.49,19.13)],CHARCOAL,48)
    belt(m,188,[(820.27,17.83),(820.68,17.57),(820.92,16.2)],BLACK,48)
    belt(m,188,[(820.72,12.52),(821.04,12.68),(821.36,11.72)],BLUED,48)
    belt(m,188,[(820.74,11.35),(821.58,10.71)],SHADOW,48)


def scuff(m,rng,center,along,across,normal,span,thickness,tint):
    """A few irregular flakes following one edge, sunk into the underlying bevel."""
    for i in range(3):
        length=span*rng.uniform(.16,.32)
        height=thickness*rng.uniform(.5,1.27)
        start=span*(i/3-.5+rng.uniform(0,.08))
        offset=height*rng.uniform(-.27,.27)
        outline=((0,.36),(.16,1.),(.47,rng.uniform(.52,1.16)),
                 (.63,.94),(1,.58),(.92,.14),(.47,.27),(.21,0))
        m.loft([[tuple(c+(start+u*length)*a+(offset+v*height)*b+depth*n
                  for c,a,b,n in zip(center,along,across,normal))
                 for u,v in outline] for depth in (-.85,.16)],tint)


def patina(m):
    # Wear collects along the two steel arcs visible during a shoulder turn.
    rng=Random(61718)
    for s in (-1,1):
        for y,z,x,span in ((256,178.74,21.66,9),(341,178.62,21.66,13),
                          (404,120.12,17.91,12),(204,177.2,21.64,9),
                          (184,179.32,18.29,14),(290,187,19.05,17)):
            scuff(m,rng,(x*s,y,z),(0,1,0),(0,0,1),(s,0,0),span,.57,
                  rng.choice((GREY,GRAPHITE,NICKEL)))
    for a,y,span in ((.32,267,19),(-.51,283,11),(.4,348,11),
                     (.78,280,21),(.7,326,12),(-.42,393,19),
                     (.92,286,9),(-.93,259,14),(1.3,321,19)):
        n=(sin(a),0,cos(a))
        scuff(m,rng,(19.2*sin(a),y,190+21.4*cos(a)),(0,1,0),
              (cos(a),0,-sin(a)),n,span,.57,GREY)
    for y in (659,727,763):
        a=rng.uniform(.19,1.34)
        scuff(m,rng,(19.4*sin(a),y,188+19.4*cos(a)),(0,1,0),
              (cos(a),0,-sin(a)),(sin(a),0,cos(a)),rng.uniform(9,17),.36,STEEL)
    # Short broken highlights on the nearest rolled seam and corner.
    for a in (.25,.74,.92,1.27):
        n=(sin(a),0,cos(a))
        scuff(m,rng,(21.4*n[0],208.1,189+24.47*n[2]),(n[2],0,-n[0]),
              (0,1,0),n,rng.uniform(1.92,4.51),.62,NICKEL)
    scuff(m,rng,(9.82,189,207.42),(0,.9,.44),(0,-.44,.9),(1,0,0),8,.44,GREY)


def body(m):
    open_tail(m)
    handle(m)
    saddle(m)
    shell(m)
    crest(m)
    crown(m)
    cushion(m)
    loop(m)
    satin(m)
    patina(m)


def pieces(name,body,insert,pivot):
    out={}
    for suffix in ("","View","Insert"):
        m=Carving()
        if suffix!="Insert":
            body(m)
        if suffix!="View":
            insert(m)
        m.p[:]=[tuple((v-c)*.001 for v,c in zip(p,pivot)) for p in m.p]
        out[name+suffix]=[m.finish(name+suffix)]
    return out


def build():
    return pieces("ValeCompact",body,insert,(0,422,108))
