"""Wynd police changing lockers and molded transit case. All dimensions in metres.

The bank faces -X with its origin on the floor against the wall. The case
shares that facing and its pivot sits directly under its centre.
"""
from math import cos, exp, sin
from random import Random

from Keep import Carving, circle


FRAME = "70_65_79_85"
INNER = "70_109_120_120"
DOORS = ("70_98_114_122","70_91_109_119","70_103_117_122","70_99_115_124","70_90_105_113")
BLACK = "72_17_19_21"
GRIP = "72_32_35_39"
SHELL = "72_44_48_51"
ALLOY = "71_182_184_181"
STEEL = "71_103_106_109"
BRASS = "71_171_136_79"
CHIP = "71_123_119_109"
OXIDE = "70_101_73_54"
INK = "74_36_42_43"
PAPER = "74_218_216_201"
WORN = "74_187_179_150"
NAVY = "72_38_49_67"
CLOTH = "72_52_67_83"
SEAM = "72_21_29_39"


def badge(m,x,y,z,points,paint,depth=.0015):
    """A shallow relief on the front of a panel, in local YZ."""
    m.loft([[(x+d,y+u,z+v) for u,v in points] for d in (.0004,-depth)],paint)


def number(m,y,n):
    # Written inserts behind a folded lip with a rivet at either end.
    m.tablet(-.525,y,2.141,.01,.162,.084,STEEL,.003)
    m.tablet(-.531,y,2.151,.005,.128,.064,WORN if n in (1,4) else PAPER,.001)
    for s in (-1,1):
        rivet(m,-.531,y+.071*s,2.182)
        m.tablet(-.532,y,2.181+s*.032,.009,.131,.006,ALLOY,.001)
    digits = [
        (((3.2,0),(1.5,0),(0,1.5),(0,8.5),(1.5,10),(3.2,10),(3.2,8),
          (2.3,8),(2.3,2),(3.2,2)),
         ((3.8,0),(5.5,0),(7,1.5),(7,8.5),(5.5,10),(3.8,10),(3.8,8),
          (4.7,8),(4.7,2),(3.8,2))),
        (((1,7),(3.7,10),(5.4,10),(5.4,0),(3,0),(3,6.8),(1,5)),),
        (((0,6.7),(0,8.5),(1.5,10),(5.5,10),(7,8.5),(7,5.3),(2.4,2),
          (7,2),(7,0),(0,0),(0,2.8),(4.7,6.2),(4.7,8),(2.3,8),(2.3,6.7)),),
        (((0,10),(5.5,10),(7,8.5),(7,5.8),(6.2,5),(7,4.2),(7,1.5),(5.5,0),
          (0,0),(0,2),(4.7,2),(4.7,4),(1.5,4),(1.5,6),(4.7,6),(4.7,8),(0,8)),),
        (((2.1,10),(4.6,10),(2.1,4),(4.1,4),(4.1,6.5),(6.3,6.5),(6.3,4),
          (7.4,4),(7.4,2),(6.3,2),(6.3,0),(4.1,0),(4.1,2),(0,2),(0,4.5)),),
        (((7,10),(0,10),(0,4.2),(4.7,4.2),(4.7,2),(0,2),(0,0),(5.5,0),
          (7,1.5),(7,4.8),(5.5,6.2),(2.3,6.2),(2.3,8),(7,8)),)]
    for shift,digit in ((-7.8,0),(.8,n)):
        for poly in digits[digit]:
            badge(m,-.5335,y,2.162,[((u+shift)*.0042,v*.0042) for u,v in poly],INK,.0007)


def rivet(m,x,y,z):
    m.tube([(x+.004,y,z),(x-.002,y,z),(x-.004,y,z)],[.005,.005,.003],ALLOY,8,axis=(0,0,1))


def louvres(m,y,z,rows,coat):
    # The front of each pressed vent rolls back into the door at the ends.
    for j in range(rows):
        h=z+.0325*j
        badge(m,-.522,y,h,[(-.157,0),(.157,0),(.15,.013),(-.15,.013)],BLACK,.001)
        m.loft([[(-.52-depth*u,y+v,h+w) for u,w in
                 ((0,.008),(.97,.004),(1,.009),(.83,.016),(.46,.021),(0,.023))]
                for v,depth in ((-.165,.002),(-.158,.012),(-.149,.02),(.149,.02),
                                (.158,.012),(.165,.002))],coat)


def label(m,x,y,z,scale,tint):
    # White woven POLICE patch. Reuse the same lettering on the transport lid.
    glyphs=(
        (((0,0),(0,10),(5,10),(6.5,8.5),(6.5,5.5),(5,4),(2,4),(2,0)),
         ((2,6),(4.5,6),(4.5,8),(2,8))),
        (((0,1.5),(0,8.5),(1.5,10),(5.3,10),(6.8,8.5),(6.8,1.5),(5.3,0),(1.5,0)),
         ((2,2),(4.8,2),(4.8,8),(2,8))),
        (((0,0),(0,10),(2,10),(2,2),(5.9,2),(5.9,0)),),
        (((0,0),(0,10),(2,10),(2,0)),),
        (((0,1.5),(0,8.5),(1.5,10),(5,10),(6.5,8.5),(6.5,6.5),(4.5,6.5),
          (4.5,8),(2,8),(2,2),(4.5,2),(4.5,3.5),(6.5,3.5),(6.5,1.5),(5,0),(1.5,0)),),
        (((0,0),(0,10),(6,10),(6,8),(2,8),(2,6),(5.6,6),(5.6,4),(2,4),(2,2),(6,2),(6,0)),))
    for pos,glyph in zip((-20.3,-12.6,-4.6,2.6,5.9,14),glyphs):
        for i,path in enumerate(glyph):
            badge(m,x-i*.001,y+pos*scale,z,[(u*scale,v*scale) for u,v in path],BLACK if i else tint,.001)


def press(m,y,n,coat):
    # Soft deformations in broad sheet steel. Keep the rolled perimeter,
    # lock plate and vent rows straight while pressing two shallow dents.
    d=.554
    rng=Random(331+n)
    a,b=rng.uniform(-.166,.024),rng.uniform(-.123,.11)
    t,r=rng.uniform(.62,.793),rng.uniform(1.35,1.53)
    rings=[]
    for h,lip in ([(.133,.004),(.137,0),(.47,0)] +
                  [(p+u,0) for p in (t,r) for u in (-.119,-.075,-.035,0,.038,.078,.119)] +
                  [(1.724,0),(1.953,0),(1.957,.004)]):
        ring=[(-.498-lip,y-d/2+.006+lip,h),(-.503-lip,y-d/2+lip,h),(-.517+lip,y-d/2+lip,h)]
        for j in range(17):
            u=(j-8)*.03375
            dent=.009*exp(-((h-t)/.072)**2-((u-a+.3*(h-t))/.062)**2)
            dent+=.005*exp(-((h-r)/.043)**2-((u-b)/.083)**2)
            ring.append((-.522+lip+dent,y+u,h))
        rings.append(ring+[(-.517+lip,y+d/2-lip,h),(-.503-lip,y+d/2-lip,h),(-.498-lip,y+d/2-.006-lip,h)])
    m.loft(rings,coat)
    # A few scratches around the hasp and chipped paint just above the toe.
    for i in range(18):
        v,h=(rng.uniform(.114,.247),rng.uniform(.92,1.18)) if i<7 else (rng.uniform(-.26,.26),rng.uniform(.15,.25))
        w=rng.uniform(.003,.019)
        lift=rng.uniform(-.008,.008)
        badge(m,-.522,y+v,h,[(0,0),(w*.44,.002+lift*.44),(w,lift),(w*.54,lift*.54-.001)],
              CHIP if i%4 else OXIDE,.0006)


def pull(m,y,n):
    y+=.194
    m.tablet(-.526,y,.961,.012,.092,.256,STEEL,.003)
    m.tablet(-.533,y,1.017,.009,.066,.16,BLACK,.003)
    for h in (.975,1.201):
        rivet(m,-.533,y,h)
    m.tube([(-.531,y,1.039),(-.555,y,1.039),(-.563,y,1.049),(-.563,y,1.146),
            (-.555,y,1.155),(-.531,y,1.155)],.009,ALLOY,10,axis=(0,1,0))
    m.tablet(-.546,y,.988,.037,.014,.024,ALLOY,.003)
    if n in (1,2,5):
        m.tube([(-.554,y-.014,.97),(-.554,y-.014,.999),(-.554,y-.01,1.008),
                (-.554,y,1.011),(-.554,y+.01,1.008),(-.554,y+.014,.999),
                (-.554,y+.014,.97)],.0037,ALLOY,8)
        m.tablet(-.554,y,.932,.023,.047,.048,STEEL if n==2 else BRASS,.004)
        for z in (.939,.971):
            m.tablet(-.554,y,z,.024,.048,.003,GRIP,.001)


def roster(m,y):
    """Folded duty sheet pinned inside the centre door."""
    m.tablet(-.493,y,1.312,.012,.222,.316,PAPER,.001)
    m.tablet(-.484,y,1.585,.008,.189,.009,INK,.001)
    for i in range(3):
        m.tablet(-.485,y-.052+i*.063,1.333,.006,.0016,.226,STEEL,.0004)
    rng=Random(723)
    for row in range(11):
        h=1.337+.021*row
        m.tablet(-.485,y,h,.006,.186,.0013,STEEL,.0003)
        for i in range(3):
            w=rng.uniform(.014,.049)
            m.tablet(-.486,y+.069-i*.063-w/2,h+.008,.008,w,.003,FRAME,.0007)
    for s in (-1,1):
        m.tube([(-.49,y+s*.096,1.612),(-.476,y+s*.096,1.612)],.011,GRIP,12,axis=(0,0,1))


def door(m,y,n,coat):
    start=len(m.p)
    press(m,y,n,coat)
    louvres(m,y,.244,6,coat)
    louvres(m,y,1.737,5,coat)
    pull(m,y,n)
    for h in (.315,1.059,1.825):
        m.tablet(-.526,y-.254,h,.019,.046,.078,coat,.003)
        m.turn(-.537,y-.272,h-.002,[(0,.009),(.081,.009),(.085,.006)],STEEL,10)
        for z in (.019,.059):
            rivet(m,-.535,y-.245,h+z)
    if n==3:
        roster(m,y)
        for s in (-1,1):
            m.tablet(-.49,y+s*.224,.168,.024,.032,1.741,coat,.004)
        # Folded back against the adjoining door, clear of the aisle.
        theta=2.84
        for i in range(start,len(m.p)):
            x0,y0,z=m.p[i]
            dx,dy=x0+.538,y0-y+.272
            m.p[i]=(-.538+dx*cos(theta)-dy*sin(theta),y-.272+dx*sin(theta)+dy*cos(theta),z)


def boots(m):
    """Pair of used black work boots with heavy treads and rolled cuffs."""
    for s in (-1,1):
        y=s*.106
        start=len(m.p)
        # Rubber outsole rolls slightly away from the shelf at the toe.
        shape=[(-.133,-.055),(-.154,-.062),(-.263,-.059),(-.321,-.07),
               (-.396,-.072),(-.425,-.061),(-.447,-.028),(-.447,.028),
               (-.425,.061),(-.396,.072),(-.321,.07),(-.263,.059),(-.154,.062),(-.133,.055)]
        m.loft([[(x,y+v*scale,h+max(0,-.388-x)*.251) for x,v in shape]
                for h,scale in ((.141,.95),(.162,1),(.171,1),(.179,.96))],BLACK)
        for i in range(8):
            m.tablet(-.155-i*.034,y,.126,.026,.121 if i<5 else .138,.027,GRIP,.005)
        m.loft([[(x,y+v*.942,.174+max(0,-.388-x)*.251) for x,v in shape]]+
               [[(x+a*cos(t+.22),y-b*sin(t+.22),h+.005*sin(3*t)) for t in circle(14)]
                for h,x,a,b in ((.197,-.29,.151,.066),(.229,-.287,.13,.063),
                                (.245,-.24,.103,.059),(.291,-.214,.083,.057),
                                (.334,-.207,.069,.064),(.362,-.21,.074,.065),
                                (.402,-.208,.071,.061))],GRIP)
        m.loft([[(-.212+a*cos(t),y+b*sin(t),h) for t in circle(18)]
                for h,a,b in ((.393,.077,.069),(.409,.082,.071),(.42,.075,.063),
                              (.42,.054,.041),(.391,.054,.041))],BLACK,True)
        for i in range(6):
            x=-.349+.059*min(i*.5,1)
            h=.244+i*.022
            for side in (-1,1):
                v=y+.037*side
                m.tube([(x+.025,v,h),(x-.002,v,h)],.006,STEEL,8,axis=(0,0,1))
                m.tube([(x,v,h),(x-.011,y,h+.008),(x,y-.037*side,h+.014)],
                       .0031,SHELL,6,axis=(1,0,0))
        for i in range(start,len(m.p)):
            x0,y0,z=m.p[i]
            angle=s*.104
            m.p[i]=(x0-(y0-y)*sin(angle),y0+(x0+.22)*sin(angle),z)


def kit(m):
    m.tablet(-.275,0,.484,.474,.568,.022,INNER,.003)
    m.tablet(-.275,0,.87,.474,.568,.022,INNER,.003)
    boots(m)
    for i,(dye,x) in enumerate(((NAVY,-.321),("72_152_168_171",-.312),
                                ("72_183_187_185",-.317),(GRIP,-.329))):
        h=.505+i*.079
        for j in range(2):
            m.tablet(x+.009*j,(i-2)*.009,h+j*.034,.308,.357+i*.009,.045,dye,.013)
        m.tube([(x-.13,-.139,h+.034),(x-.151,-.06,h+.026),
                (x-.144,.067,h+.027),(x-.13,.141,h+.029)],.012,dye,8)
    # Wooden coat hanger and suspension bar.
    m.tube([(-.323,-.29,1.894),(-.323,.29,1.894)],.016,ALLOY,12)
    m.tube([(-.323,0,1.746),(-.323,0,1.835),(-.323,-.027,1.877),(-.323,-.027,1.907),
            (-.323,-.013,1.921),(-.323,.014,1.921),(-.323,.027,1.907),(-.323,.027,1.884)],.0045,ALLOY,8)
    m.tube([(-.323,-.201,1.657),(-.323,0,1.756),(-.323,.201,1.657)],.018,"70_136_94_62",10)

    def cloth(axis,sections,dye):
        # Lateral puckering around the cuffs and seams, sag at the hem.
        rings=[]
        for z,a,b in sections:
            lobe=axis*(.174+(1.67-z)*.079)
            rings.append([(-.323+a*cos(t)+.008*sin(5*t+z*6)+.011*sin(11*z),
                           lobe+b*sin(t)+.007*cos(6*z),z+.007*cos(4*t)) for t in circle(22)])
        m.loft(rings,dye)

    cloth(0,[(.951,.056,.153),(.965,.072,.154),(1.032,.078,.165),(1.336,.076,.144),
             (1.557,.082,.182),(1.648,.088,.193),(1.729,.055,.071)],CLOTH)
    cloth(0,[(1.673,.078,.081),(1.745,.066,.079),(1.777,.065,.076)],NAVY)
    for s in (-1,1):
        cloth(s,[(1.052,.048,.036),(1.126,.049,.043),(1.282,.052,.047),(1.303,.057,.051),
                 (1.336,.047,.046),(1.43,.053,.055),(1.595,.072,.067),(1.639,.064,.054),
                 (1.667,.041,.031)],CLOTH)
        cloth(s,[(1.038,.048,.038),(1.096,.053,.045)],NAVY)
        cloth(s,[(1.541,.078,.071),(1.588,.079,.072)],NAVY)
        m.tablet(-.399,.125*s,1.497,.074,.075,.205,SEAM,.013)
        m.tablet(-.432,.125*s,1.571,.026,.082,.082,NAVY,.006)
    m.tablet(-.407,0,1.104,.103,.344,.476,NAVY,.031)
    m.tablet(-.458,0,1.411,.015,.304,.119,SEAM,.005)
    m.tablet(-.467,0,1.421,.011,.283,.097,BLACK,.005)
    label(m,-.473,0,1.439,.00595,PAPER)
    for z in (1.177,1.232,1.287,1.342):
        m.tablet(-.46,0,z,.014,.331,.029,SEAM,.002)
        for j in range(7):
            m.tablet(-.466,(j-3)*.043,z,.008,.04,.029,NAVY,.002)
    m.tablet(-.411,0,1.092,.136,.38,.064,SEAM,.012)
    for s in (-1,1):
        m.tablet(-.461,s*.121,1.095,.044,.084,.055,NAVY,.006)
        m.tablet(-.484,s*.121,1.103,.01,.021,.047,GRIP,.002)


def lockers():
    m=Carving()
    m.tablet(-.235,0,0,.47,2.983,.122,FRAME,.011)
    m.tablet(-.259,0,.096,.518,3.04,.03,INNER,.005)
    m.tablet(-.014,0,.108,.028,3.03,2.335,INNER,.006)
    for i in range(6):
        y=(i-2.5)*.6
        m.tablet(-.249,y,.104,.498,.026,2.34,FRAME,.003)
        m.tablet(-.504,y,.124,.036,.036,2.29,DOORS[1],.004)
    for n,coat in enumerate(DOORS,1):
        y=(n-3)*.6
        m.tablet(-.26,y,1.965,.52,.572,.026,FRAME,.004)
        m.tablet(-.498,y,1.997,.048,.556,.411,coat,.006)
        m.tablet(-.54,y,2.04,.039,.163,.02,STEEL,.003)
        m.tablet(-.552,y,2.021,.016,.164,.026,ALLOY,.003)
        number(m,y,n)
        louvres(m,y,2.264,3,coat)
        if n==3:
            kit(m)
        door(m,y,n,coat)
    m.tablet(-.26,0,2.415,.52,3.04,.045,DOORS[1],.004)
    return m.finish("ValeLockers")


def transit_case():
    m=Carving()
    # The seam of the lid is visible between impact ribs. The rubber feet
    # nest against the raised ridges of the case underneath when stacked.
    m.tablet(0,0,.018,.419,.831,.219,SHELL,.045)
    m.tablet(0,0,.214,.435,.844,.022,GRIP,.006)
    m.tablet(0,0,.236,.427,.834,.103,SHELL,.032)
    for end in (-1,1):
        for v in (-.349,-.171,.171,.349):
            m.tablet(end*.207,v,.026,.058,.064,.184,GRIP,.013)
            m.tablet(end*.207,v,.241,.058,.064,.1,GRIP,.011)
        for v in (-.264,.264):
            m.tablet(end*.215,v,.155,.037,.105,.149,BLACK,.008)
            m.tablet(end*.234,v,.177,.022,.081,.1,STEEL,.004)
            m.tablet(end*.244,v,.181,.015,.061,.074,GRIP,.004)
            m.tablet(end*.249,v,.198,.012,.048,.032,BLACK,.003)
            m.tube([(end*.245,v-.044,.26),(end*.245,v+.044,.26)],.008,ALLOY,10)
        for side in (-1,1):
            m.tablet(side*.144,end*.356,0,.101,.106,.068,GRIP,.011)
            m.tablet(side*.145,end*.355,.305,.108,.102,.065,GRIP,.009)
            m.tablet(side*.142,end*.407,.049,.086,.066,.151,GRIP,.011)
            m.tablet(side*.141,end*.411,.24,.087,.058,.084,GRIP,.01)
        m.tablet(0,end*.407,.114,.214,.035,.086,BLACK,.005)
        m.tablet(0,end*.426,.164,.201,.026,.027,STEEL,.004)
        m.tablet(0,end*.17,.32,.436,.063,.031,GRIP,.006)
        m.tablet(0,end*.349,.322,.404,.063,.031,GRIP,.006)
    m.tablet(-.210,0,.09,.021,.261,.106,GRIP,.007)
    for v in (-.111,.111):
        m.tablet(-.228,v,.116,.037,.041,.095,STEEL,.006)
    m.tube([(-.223,-.11,.16),(-.239,-.11,.108),(-.239,-.089,.095),
            (-.239,.089,.095),(-.239,.11,.108),(-.223,.11,.16)],.013,ALLOY,10)
    m.tablet(-.236,0,.075,.037,.16,.044,BLACK,.008)
    m.tablet(0,0,.333,.332,.234,.013,BLACK,.004)
    start=len(m.p)
    label(m,-.346,0,-.023,.0046,WORN)
    m.p[start:]=[(z,y,-x) for x,y,z in m.p[start:]]
    m.tablet(-.211,.07,.034,.008,.129,.028,PAPER,.001)
    rng=Random(784)
    for i in range(24):
        m.tablet(-.215,.018+i*.0045,.037,.002,rng.uniform(.001,.003),.019,INK,.0004)
    return m.finish("ValeTransitCase")


def build():
    return {"ValeLockers":[lockers()], "ValeTransitCase":[transit_case()]}
