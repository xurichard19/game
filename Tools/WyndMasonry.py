"""Moulded stone newel and punched copper lantern for High Wynd, in metres."""
from math import cos, pi, sin
from Keep import Carving, circle

FREESTONE = "32_155_147_133"
CAP = "32_174_166_150"
DRESSED = "32_136_129_117"
SHADOW = "32_95_91_83"
BRASS = "25_187_132_67"
GILT = "25_218_164_87"
BRONZE = "25_105_73_47"
IRON = "34_64_61_57"


def repeat(m, n, motif, start=0.):
    """Rotate a single +X facing carving about the central shaft."""
    for a in circle(n):
        offset = len(m.p)
        motif(m)
        c, s = cos(a+start), sin(a+start)
        m.p[offset:] = [(c*x-s*y, s*x+c*y, z) for x,y,z in m.p[offset:]]


def panel(m):
    # Blind tracery. A deep lancet encloses a pierced quatrefoil and two
    # smaller arches springing from a divider with a brass drop.
    m.tablet(.195,0,.253,.022,.282,.438,SHADOW,.008)
    m.bow(.207,0,.706,.141,.236,.025,FREESTONE,10)
    m.bow(.222,0,.706,.141,.236,.011,CAP,10,5)
    m.rosette(.208,0,.761,.091,0,DRESSED,.129)
    m.rosette(.214,0,.761,.079,4,CAP,.159,28)
    m.rosette(.226,0,.761,.031,5,BRASS,.22,20)
    m.turn(.214,0,.282,[(0,.018),(.206,.014),(.223,.023),(.239,.017)],FREESTONE,8)
    m.turn(.227,0,.459,[(0,.002),(.036,.016),(.048,.007),(.064,.009)],BRASS,7)
    for side in (-1,1):
        m.turn(.205,.139*side,.227,[(0,.033),(.062,.033),(.076,.022),
               (.449,.022),(.462,.029),(.48,.025)],FREESTONE,8)
        m.bow(.212,.061*side,.501,.062,.141,.015,FREESTONE,6,5)
        m.tube([(.219,side*y,z) for y,z in ((.007,.5),(.031,.516),
                (.036,.55),(.064,.572),(.086,.55),(.092,.517),(.122,.5))],.008,CAP,5)
    for y in (-.158,0,.158):
        m.rosette(.237,y,1.058,.049,4,CAP,.256,16)


def newel(m):
    # Chamfered ashlar with a splayed foot, shadow course, and recessed
    # frieze under the outward sweep of the cap. The urn seats at z=1.25.
    def course(profile, material):
        m.loft([[(x,y,z) for x,y in ((a,b),(b,a),(-b,a),(-a,b),
                                      (-a,-b),(-b,-a),(b,-a),(a,-b))]
                for z,a,b in profile], material)
    course([(0,.264,.22),(.014,.277,.237),(.095,.277,.237),(.107,.266,.225),
            (.157,.231,.188),(.187,.229,.185)],DRESSED)
    course([(.181,.221,.18),(.194,.243,.207),(.221,.243,.207),
            (.233,.221,.18),(.261,.211,.17)],CAP)
    course([(.241,.206,.17),(.299,.198,.162),(.915,.198,.162),(.963,.221,.181)],DRESSED)
    course([(.935,.208,.169),(.959,.25,.206),(.984,.254,.21),(.995,.225,.193)],FREESTONE)
    course([(.989,.216,.181),(1.018,.235,.193),(1.106,.235,.193),
            (1.128,.26,.215)],SHADOW)
    course([(1.11,.243,.199),(1.134,.278,.233),(1.155,.278,.233),
            (1.173,.262,.217)],FREESTONE)
    course([(1.166,.261,.216),(1.178,.281,.24),(1.207,.281,.24),
            (1.242,.239,.202),(1.25,.224,.185)],CAP)
    for x in (-.17,.17):
        for y in (-.17,.17):
            m.turn(x,y,.218,[(0,.061),(.046,.059),(.075,.048),(.14,.044),(.582,.044),
                   (.622,.047),(.644,.058),(.695,.065),(.721,.061)],FREESTONE,16,.17)
            for z in (.296,.829):
                m.turn(x,y,z,[(0,.047),(.009,.055),(.025,.052),(.031,.044)],CAP,10)
    repeat(m,4,panel)


def pane(m):
    # Chased cusps above a tapered octagonal pane. The emissive infill in
    # Unreal extends from radius .096 at .066 to radius .107 at .360.
    m.bow(.1,0,.309,.04,.049,.005,BRONZE,6,5)
    m.rosette(.093,0,.109,.019,4,BRASS,.177,16)
    for s in (-1,1):
        m.tube([(.103,s*y,z) for y,z in ((.04,.292),(.025,.301),(.02,.316),
                (.015,.325),(0,.331))],.0033,GILT,5)
        m.tube([(.093,s*y,z) for y,z in ((.039,.137),(.032,.106),(.022,.086),
                (.01,.079),(0,.078))],.0039,BRONZE,5)
    # The open clerestory between eaves and spire vents the hot glass.
    m.rosette(.092,0,.423,.021,4,BRASS,.226,16)


def seam(m):
    m.tube([(.099,0,.065),(.111,0,.363)],.0068,IRON,6,axis=(0,1,0))
    m.tube([(.105,0,.071),(.117,0,.353)],.0023,GILT,5,axis=(0,1,0))
    for r,z in ((.099,.064),(.109,.316)):
        m.turn(r,0,z,[(0,.011),(.009,.013),(.017,.008),(.042,.006)],BRASS,6)
    # Scroll terminal beneath the lip, raised seam and pierced hood.
    m.tube([(x,0,z) for x,z in ((.11,.341),(.12,.358),(.134,.363),(.14,.353),
            (.137,.345),(.131,.344),(.128,.349),(.13,.352))],
           [.004,.004,.004,.0037,.003,.003,.0026,.002],BRASS,5,axis=(0,1,0))
    m.turn(.101,0,.396,[(0,.009),(.017,.006),(.038,.006),(.049,.009)],BRONZE,6)
    m.tube([(x,0,z) for x,z in ((.118,.453),(.093,.459),(.062,.478),
            (.04,.501),(.027,.523))],.0037,GILT,5,axis=(0,1,0))


def lantern(m):
    # A tapered opal sleeve fits just inside the eight copper seams.
    m.turn(0,0,.065,[(0,.093),(.129,.099),(.294,.105)],"37_255_203_106",8)
    for profile, mat in [
            ([(0,.064),(.008,.085),(.016,.086),(.024,.069),(.047,.102)],BRONZE),
            ([(.044,.101),(.051,.113),(.061,.113),(.072,.105),(.078,.1)],BRASS),
            ([(.35,.108),(.365,.129),(.373,.128),(.388,.103),(.403,.1)],BRONZE),
            ([(.373,.128),(.376,.134),(.381,.134),(.383,.121)],GILT),
            ([(.443,.099),(.45,.118),(.455,.116)],BRASS),
            ([(.454,.116),(.459,.09),(.476,.06),(.498,.04),(.521,.026)],IRON),
            ([(.512,.03),(.519,.034),(.531,.024),(.54,.011),(.554,.012)],BRASS)]:
        m.turn(0,0,0,profile,mat,8)
    repeat(m,8,pane,pi/8)
    repeat(m,8,seam)
    m.rosette(0,0,.574,.021,0,IRON,.238,16)


def build():
    post, lamp = Carving(), Carving()
    newel(post)
    lantern(lamp)
    return {"WyndPost":[post.finish("WyndPost")], "WyndLantern":[lamp.finish("WyndLantern")]}
