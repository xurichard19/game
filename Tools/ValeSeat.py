"""The black sun of the Keep. Dimensions in metres, court viewed along +X.

The dais uses hall coordinates, the chair has its own foot origin. The two
faces of the standard share a shape so each side can use a half-turn copy.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import place, relief, hood
from ValeProcession import strip


EBONY = "33_61_37_30"
OAK = "33_91_54_34"
ROOT = "33_47_31_28"
IRON = "34_48_48_51"
BRONZE = "59_126_83_45"
GOLD = "59_212_153_74"
GILT = "59_243_193_103"
JET = "58_38_36_42"
GARNET = "58_151_27_24"
PURPLE = "56_72_10_19"
VELVET = "56_135_23_31"
SILK = "56_178_37_43"
THREAD = "56_205_149_78"
WEFT = "56_148_77_45"


def sun(m, cloth=False):
    """A five-point crown above a dark disc. Local face normal is -X."""
    gold, old = (THREAD, WEFT) if cloth else (GILT, GOLD)
    field = '56_36_23_29' if cloth else JET
    for i, a in enumerate(circle(24)):
        def polar(radius, off):
            return cos(a)*radius-sin(a)*off, sin(a)*radius+cos(a)*off
        tip = (.835 if i%4 == 0 else .717) if not i%2 else .59
        tip *= 1.-.28*max(0., sin(a))**3
        # Chased facets fold to a raised ridge along each ray.
        for s in [-1, 1]:
            poly = [polar(.278, 0), polar(.38, s*.055), polar(tip, s*.003)]
            m.loft([[(0., y, z) for y,z in poly],
                    [(x, y, z) for x,(y,z) in zip((-.048,-.022,-.024),poly)]],
                   gold if s == 1 else old)
    m.loft([[(x,r*cos(a),r*sin(a)) for a in circle(32)]
            for x,r in ((.01,.326),(-.047,.314),(-.058,.281))],field)
    m.rosette(-.055,0.,0.,.31,0,gold,.075,32)
    m.rosette(-.065,0.,0.,.225,0,old,.051,32)
    m.rosette(-.071,0.,0.,.133,4,gold,.135)
    relief(m,[(0.,.083),(.048,0.),(0.,-.083),(-.048,0.)],[-.058,-.082],old)
    band=[(-.324,.66),(-.35,.733),(-.37,.759),(-.35,.777),(.35,.777),
          (.37,.759),(.35,.733),(.324,.66)]
    relief(m,band,[0.,-.051],old)
    for j in range(-2,3):
        y=j*.135
        h=(1.196,.995,1.097)[abs(j)]
        x=j*.219
        shape=[(y-.087,.748),(y+.087,.748),(x+.03,h-.115),(x+.051,h-.078),
               (x,h),(x-.051,h-.078),(x-.03,h-.115)]
        relief(m,shape,[0.,-.043],gold)
        relief(m,[(y,.682),(y+.033,.719),(y,.753),(y-.033,.719)],
               [-.05,-.063],PURPLE if cloth else GARNET)


def crest(m):
    """A salt-worn, copper-bound shield above the turn of the stair."""
    profile=[(-.785,1.14),(0.,1.009),(.785,1.14),(.749,-.115),(.652,-.556),
             (.412,-.832),(0.,-1.147),(-.412,-.832),(-.652,-.556),(-.749,-.115)]
    m.loft([[(x,y*r,z*r) for y,z in profile]
            for x,r in ((0.,.94),(-.037,1.),(-.107,.99),(-.131,.94))],EBONY)
    m.tube([(-.108,y*.963,z*.963) for y,z in profile],.038,BRONZE,7,True)
    m.tube([(-.129,y*.88,z*.88) for y,z in profile],.016,GOLD,6,True)
    for y,z in profile:
        m.tube([(-.122,y*.964,z*.964),(-.166,y*.964,z*.964)], [.042,.021],GOLD,8,axis=(0,1,0))
    with place(m,-.132,0.,-.09,scale=.77):
        sun(m)


def finial(m,x,y,z,scale):
    """Crocketed pinions of the carved screen."""
    with place(m,x,y,z,scale=scale):
        m.turn(0,0,0.,[(0.,.149),(.091,.168),(.129,.19),(.174,.185),
                        (.198,.143),(.668,.071),(.845,.016)],EBONY,12,.17)
        m.turn(0,0,.124,[(0.,.181),(.018,.197),(.041,.19)],GOLD,12)
        for a in circle(4):
            with place(m,0,0,angle=a):
                m.tube([(0.,r,h) for r,h in ((.124,.189),(.089,.568),(.029,.839))],
                       [.024,.016,.009],GOLD,5)
                for h,r in ((.334,.122),(.551,.075)):
                    m.tube([(0.,r,h),(0.,r+.073,h+.05),(0.,r+.09,h+.139)],
                           [.035,.048,.009],BRONZE,5)
        m.turn(0,0,.754,[(0,.026),(.055,.061),(.107,.048),(.149,.028),
                          (.223,.065),(.371,.005)],GILT,8,.31)


def thorn(m,x,y,z,height,width):
    """One of a pair of opposed, gnarled stems with carved black boughs."""
    def point(t):
        return (x-.029*sin(1.33*pi*t), y+width*(.10*t+.58*sin(pi*t*1.28)+1.45*t*t),z+height*t)
    path=[point(i/22) for i in range(23)]
    m.tube(path,[.122*(1.-i/22)+.007 for i in range(23)],IRON,8)
    m.tube([(a-.106*(1-i/22),b,c) for i,(a,b,c) in enumerate(path)],
           [.024*(1.-i/22)+.004 for i in range(23)],GOLD,6)
    for j in range(8):
        t=.14+j*.1
        u,v,h=point(t)
        side=width*(1. if j%2 else -.94)
        length=height*(.174-.065*t)
        m.tube([(u,v+side*b,h+length*c) for b,c in ((0.,0.),(.146,.17),(.242,.471),
                                                     (.284,.812),(.37,1.))],
               [.077-.044*t,.068-.031*t,.047,.023,.003],BRONZE if j%2 else IRON,7)
        m.tube([(u,v+.228*side,h+.49*length),(u,v+.414*side,h+.68*length),
                (u,v+.469*side,h+.91*length)],[.037,.027,.004],GOLD,5)


def screen(m):
    # A carved oak screen in three leaves. The centre rises above the chair frame,
    # framed by open tracery, a pierced gold corona and iron blackthorn.
    m.tablet(.696,0.,.003,.725,3.58,.212,ROOT,.048)
    m.tablet(.685,0.,.197,.661,3.469,.127,OAK,.027)
    m.tablet(.685,0.,.271,.681,3.512,.027,GOLD,.008)
    for j in range(-7,8):
        y=.213*j
        h=4.192+.86*max(0.,1.-abs(y)/.824)-.53*abs(y)
        m.tablet(.771,y,.32,.226,.211,h,ROOT if j%2 else EBONY,.012)
    # The oak boards are secured from the back with two ledges, diagonal
    # bracing and square-headed copper pins running through their battens.
    for z in (.719,3.302):
        m.tablet(.919,0.,z-.095,.101,3.121,.19,OAK,.017)
        for i in range(-7,8):
            m.tube([(.969,.213*i,z),(.989,.213*i,z)],[.033,.024],BRONZE,4,
                   axis=(0,1,0))
    for side in (-1,1):
        m.tube([(.951,side*1.454,.763),(.951,side*.197,3.263)],.073,OAK,4)
        m.tablet(.235,side*1.089,.053,.471,.967,.237,EBONY,.037)
        m.tablet(.241,side*1.089,.241,.486,.978,.053,BRONZE,.012)
        m.turn(.169,side*.777,.26,[(0.,.174),(.069,.197),(.129,.155),
                                    (.211,.161),(.25,.139)],BRONZE,12)
        for index,(y,cap,scale) in enumerate(((1.58,3.773,1.),(1.33,4.817,1.12),
                                                (.972,5.514,1.35),(.697,5.066,.79))):
            x=.503 if index%2==0 else .649
            y*=side
            m.turn(x,y,.279,[(0.,.201),(.163,.223),(.251,.178),(.446,.158),
                              (.532,.185),(.583,.141),(cap-.507,.115),(cap-.438,.154),
                              (cap-.329,.174),(cap-.242,.139)],EBONY,12,.176)
            for h in (.455,.855,1.396,3.057,cap-.123):
                m.turn(x,y,h,[(0.,.148),(.021,.17),(.059,.17),(.083,.144)],
                       GOLD if h!=.455 else BRONZE,12)
            finial(m,x,y,cap,scale)
        # Polychrome blind arcading. The paired lancets echo the hall.
        for j in range(3):
            y=side*(.832+.31*j)
            with place(m,.402,y):
                hood(m,.001,.132,.399,2.48-.16*j,.039,OAK,9,.679)
                hood(m,-.027,.098,.33,2.445-.16*j,.012,GOLD,9,.679)
        thorn(m,.209,.704*side,.47,4.494,.838*side)
        thorn(m,.161,.791*side,.31,3.004,.968*side)
        m.rosette(.379,side*1.177,3.043,.183,4,GOLD,.143,16)
    # Continuous tapering hood and a suspended sun, clear of the roof glass.
    hood(m,.428,.982,4.021,3.227,.132,ROOT,18,2.71)
    hood(m,.321,.928,3.961,3.219,.043,GOLD,18,3.2)
    hood(m,.423,.819,3.985,2.655,.054,BRONZE,17,2.83)
    m.tube([(.624,0.,3.38),(.624,0.,7.313)],[.133,.075],EBONY,9)
    finial(m,.526,0.,7.148,1.262)
    for s in (-1,1):
        for i in range(6):
            y,z=pointed(1.,3.218,(i+.57)/7)
            m.tube([(.396,s*(y+b),4.058+z+c) for b,c in
                    ((0.,0.),(.142,.019),(.221,.127),(.178,.341))],
                   [.064,.093,.065,.007],GOLD,6)
    # Through-bolts carry both the disc and the upper crown.
    for z,r in ((4.186,.149),(4.934,.049)):
        m.tube([(.325,0.,z),(.924,0.,z)],[r,.79*r],BRONZE,8,axis=(0,1,0))
    with place(m,.338,0.,4.186,scale=1.035):
        sun(m)


def throne(m):
    screen(m)
    # The cushion is lightly bowed, with quilted back and rows of hobnails
    # pressed into the handstitched binding.
    m.tablet(-.067,0.,.063,.932,1.311,.419,EBONY,.062)
    m.tablet(-.083,0.,.001,1.068,1.424,.099,ROOT,.025)
    m.tablet(-.082,0.,.431,1.022,1.455,.095,OAK,.023)
    m.tablet(-.082,0.,.417,1.028,1.459,.028,GOLD,.008)
    m.tablet(-.107,0.,.521,.891,1.045,.137,VELVET,.048)
    m.tablet(.321,0.,.567,.184,1.336,1.774,EBONY,.048)
    m.tablet(.216,0.,.564,.146,1.071,1.519,PURPLE,.024)
    for j in range(5):
        for i in range(4):
            y=(i-1.5)*.251
            z=.609+.286*j
            m.tablet(.153,y,z,.122,.251,.289,VELVET,.029)
        for i in range(-2,3):
            m.tube([(.174,.251*i,z),(.079,.251*i,z)],
                   [.016,.011],GOLD,7,axis=(0.,1.,0.))
    hood(m,.128,.574,2.027,.892,.091,EBONY,16,.578)
    hood(m,.032,.576,2.033,.911,.031,GILT,16,.578)
    hood(m,.016,.489,2.018,.757,.019,BRONZE,16,1.51)
    m.tube([(.053,0.,2.297),(.672,0.,2.297)],.216,EBONY,24,axis=(0.,1.,0.))
    for r,depth,mat,n in ((.218,.063,EBONY,0),(.195,.038,GOLD,0),
                          (.149,.04,GOLD,6),(.097,.042,GARNET,0)):
        m.rosette(depth,0.,2.297,r,n,mat,.138,32)
    for side in (-1,1):
        # Inset side panels between the lathe-turned upright standards.
        y=side*.599
        m.tablet(-.123,y,.513,.753,.124,.423,ROOT,.028)
        for x in (-.464,.307):
            m.turn(x,y,.019,[(0,.124),(.059,.137),(.112,.127),(.181,.088),
                             (.301,.082),(.377,.109),(.438,.093),(.512,.082),
                             (.553,.114),(.607,.084),(.797,.076),(.854,.116),
                             (.918,.123),(.973,.108)],OAK,12,.172)
            for z in (.114,.412,.562,.895):
                m.turn(x,y,z,[(0,.112),(.018,.128),(.047,.123),(.058,.103)],GOLD,12)
        path=[(.37,y,1.18),(.233,y,1.117),(.108,y,1.072),(-.19,y,1.025),
              (-.391,y,1.027),(-.48,y,1.071),(-.577,y,1.056),(-.609,y,.968),
              (-.56,y,.899),(-.483,y,.934),(-.487,y,.981)]
        m.tube(path,[.135,.128,.099,.092,.134,.143,.106,.084,.057,.045,.019],
               OAK,10,axis=(0,1,0))
        m.tube([(x,y+.098*side,z) for x,y,z in path[:7]],.029,GOLD,6,axis=(0,1,0))
        m.tube([(-.483,y+.092*side,1.02),(-.483,y+.16*side,1.02),
                (-.483,y+.187*side,1.02)],[.078,.068,.037],GARNET,8,axis=(0,0,1))
        finial(m,.176,y,2.377,1.404)
    for i in range(-2,3):
        m.rosette(-.535,.171*i,.287,.081,4,GOLD,.129,16)

TREAD = ('58_124_118_112','58_119_117_118','58_142_138_132','58_137_129_117')


def tapestry(m, path):
    """Weave a continuous border around the folds of each stair nose."""
    bands = [(-1.80,PURPLE),(-1.758,THREAD),(-1.733,PURPLE),(-1.713,WEFT),(-1.681,PURPLE),
             (-1.451,THREAD),(-1.404,PURPLE),(-1.37,WEFT),(-1.351,VELVET),(-.67,VELVET),
             (0.,VELVET)]
    bands += [(-y,bands[i-1][1]) for i,(y,_) in reversed(list(enumerate(bands[:-1])))]
    start = len(m.p)
    n = len(bands)
    for i,(x,z) in enumerate(path):
        wave = sin(pi*i/(len(path)-1))**2
        for y,_ in bands:
            edge = (abs(y)/1.8)**8
            m.p.append((x,y+.007*wave*sin(4*x),z+.004*edge*wave*(1.+sin(9*x+2*y))))
        if i:
            for j,(_,dye) in enumerate(bands[:-1]):
                k = start + (i-1)*n + j
                m.face((k,k+n,k+n+1,k+1),dye)


def dais(m):
    r = Random(79551)
    # Depth to the first tread 37 m, width 10 m, rise .17 m. Each step is
    # formed from three runs of mitred ashlar backed by rubble fill.
    m.tablet(42.12,0.,-.039,9.748,9.66,.18,'54_54_49_45')
    for level in range(5):
        x = 37.+.42*level
        z = .17*level
        y = 5.-.42*level
        m.tablet((x+47.)*.5+.041,0.,z-.018,47.-x-.123,2.*y-.174,.162,'54_68_63_60')
        count = round(2*y/1.32)
        for j in range(count):
            a,b = -y+2*y*j/count, -y+2*y*(j+1)/count
            m.tablet(x+.211,(a+b)*.5,z-.015,.419,b-a-.004,.185,
                     r.choice(TREAD),r.uniform(.011,.019))
            m.tablet(x-.002,(a+b)*.5,z+.089,.011,b-a-.015,.021,BRONZE,.003)
        for s in (-1,1):
            count = round((46.58-x)/1.04)
            length = (46.58-x)/count
            for j in range(count):
                px = x+.42+length*(j+.5)
                m.tablet(px,s*(y-.209),z-.015,length-.005,.419,.185,
                         r.choice(TREAD),r.uniform(.011,.018))
                m.tablet(px,s*y,z+.089,length-.012,.01,.021,BRONZE,.003)
    # Dark figured marble. The inner field is framed by a brass fillet.
    for j in range(6):
        for i in range(8):
            m.tablet(39.1+.9875*(i+.5),5.8*((j+.5)/6-.5),.731,
                     .9815,.961,.119,r.choice(('58_91_83_77','58_94_89_81','58_79_76_73')),.012)
    for s in [-1,1]:
        m.tablet(43.05,2.784*s,.842,7.889,.051,.012,GOLD,.003)
        m.tablet(43.05,2.729*s,.842,7.889,.018,.012,BRONZE,.003)
    # The runner lies on the dressed stone. The mitres are turned over
    # the leading edge of each block with a slight roll of cloth.
    path = [(36.992,.015)]
    for i in range(5):
        x,h = 37.+.42*i,.17*i
        path += [(x-.015,h+.029),(x-.021,h+.143),(x-.013,h+.171),
                 (x+.013,h+.184),(x+.068,h+.186),(x+.25,h+.181),
                 (x+.386,h+.181)]
    path += [(39.1+.12*i,.864) for i in range(37)]
    tapestry(m,path)
    for s in (-1,1):
        for j in range(11):
            v = 39.303+.39*j
            strip(m,[(v+.183*cos(a),s*(1.562+.091*sin(a))) for a in circle(4)],
                  .021,.874,WEFT,True)


def runner(m):
    """Six metres of faded damask with goldwork at the edges."""
    tapestry(m,[(.125*i,.015) for i in range(49)])
    for s in [-1,1]:
        for j in range(15):
            x=.2+.4*j
            strip(m,[(x+.184*cos(a),s*(1.565+.093*sin(a))) for a in circle(4)],
                  .021,.026,WEFT,True)
            strip(m,[(x+.084*cos(a),s*(1.565+.042*sin(a))) for a in circle(4)],
                  .011,.024,THREAD,True)
        for j in range(8):
            x=.375+.75*j
            strip(m,[(x+dx,s*(1.219+dy)) for dx,dy in
                     ((-.363,0),(-.159,-.029),(0,-.096),(.16,-.031),
                      (.363,0),(.16,.031),(0,.096),(-.159,.029))],
                  .017,.019,WEFT,True)
    # Lozenge ground. Keep the worn centres quiet so the spires stand out.
    for j in range(4):
        x=.75+1.50*j
        strip(m,[(x+.728*cos(a),1.111*sin(a)) for a in circle(4)],.035,.018,PURPLE,True)
        strip(m,[(x+.664*cos(a),.992*sin(a)) for a in circle(4)],.018,.019,WEFT,True)
        for off in (0.,.091):
            strip(m,[(x+(.227+off)*cos(a),(.227+off)*sin(a)) for a in circle(16)],
                  .017,.019,PURPLE,True)
        for a in circle(8):
            x1 = x + .227*cos(a)
            y1 = .227*sin(a)
            x2 = x + (.439+.067*abs(sin(a)))*cos(a)
            y2 = (.439+.067*abs(sin(a)))*sin(a)
            strip(m,[(x1,y1),(x2,y2)],.023,.021,WEFT)


def brazier(m):
    """Contorted wrought iron cradle around a bed of live oak embers."""
    rng = Random(22336)
    m.turn(0.,0.,0.,[(0.,.399),(.041,.46),(.111,.457),(.164,.321),
                      (.208,.31),(.231,.351),(.273,.262)],JET,12)
    m.turn(0.,0.,.221,[(0.,.202),(.083,.21),(.141,.167),(.19,.128),
                        (.27,.108),(.607,.082),(.744,.127),(.822,.18),
                        (.889,.169),(.967,.346)],IRON,12,.164)
    for i,a in enumerate(circle(6)):
        with place(m,0.,0.,angle=a):
            m.tube([(0.,r,z) for r,z in ((.11,.34),(.25,.271),(.38,.204),
                    (.446,.281),(.394,.448),(.21,.624),(.179,.887),(.292,1.079),
                    (.416,1.137),(.544,1.224),(.511,1.288),(.456,1.254))],
                   [.052,.046,.048,.034,.042,.047,.043,.073,.031,.027,.022,.012],
                   BRONZE,6)
            m.tube([(0.,r,z) for r,z in ((.218,.712),(.311,.812),(.336,.893),(.291,.896))],
                   [.022,.024,.019,.011],GOLD,6)
    for z,r in ((.163,.342),(.532,.169),(.874,.191),(1.064,.233)):
        m.turn(0.,0.,z,[(0.,r*.9),(.031,r),(.065,r*.94)],GOLD,12)
    m.turn(0.,0.,1.111,[(0.,.162),(.059,.342),(.16,.454),(.206,.462),(.226,.429)],IRON,20)
    for a in circle(16):
        with place(m,0.,0.,angle=a):
            m.tube([(0.,r,z) for r,z in ((.369,1.174),(.457,1.26),(.502,1.479),
                                          (.54,1.557),(.519,1.687))],
                   [.022,.038,.026,.041,.004],BRONZE,6)
    for z,rad in ((1.278,.467),(1.501,.529)):
        m.tube([(rad*cos(a),rad*sin(a),z) for a in circle(32)],.026,BRONZE,6,True,(0,0,1))
    m.turn(0,0,1.319,[(0.,.443),(.041,.422),(.166,.241)],'61_139_26_4',16)
    for j in range(58):
        r=.427*sqrt((j+.5)/58)
        x,y=r*cos(j*2.4),r*sin(j*2.4)
        h=1.468-.104*(r/.427)**2+rng.uniform(-.025,.036)
        with place(m,x,y,h,angle=rng.uniform(-pi,pi)):
            char = rng.choice(('61_239_69_7','61_195_32_6',IRON,'61_92_21_5'))
            m.tablet(0.,0.,-.043,rng.uniform(.093,.21),rng.uniform(.079,.13),.092,char,.021)
            if j%4:
                m.tablet(0.,0.,.009,.125,.084,rng.uniform(.046,.069),IRON,.011)
    # Live flame and cinders are batched separately from this coal bed.

def standard(m):
    """A two-faced silk gonfalon sewn over an iron bracket at the pier."""
    # The rod is socketed just inside the shaft and triangulated by a
    # curved bracket hidden behind the top of the hanging.
    m.tube([(0.,-d,0.) for d in (.266,.7,1.2,3.8,4.025,4.172)],
           [.122,.111,.067,.045,.072,.006],IRON,10)
    for j in [1,-1]:
        m.tube([(0.,-d,j*h) for d,h in ((.266,.52),(.474,.466),(.672,.311),(.995,.099),(1.54,0.))],
               [.073,.084,.066,.033,.023],BRONZE,7)
    for d in (.675,.863,1.061,3.752,3.896):
        m.tube([(0.,-d+t,0.) for t in (-.074,-.041,.039,.059)],
               [.077,.112,.112,.077],GOLD,10)
    # Nine leather keepers cradle the staff, imposing a broad bell fold
    # at each attachment point and a shallow catenary between keepers.
    yc=-2.41
    for j in range(9):
        y=yc+(j-4)*.276
        m.tube([(.085*sin(a),y,.107*cos(a)-.031) for a in circle(12)],
               .023,GOLD,6,True,(0.,1.,0.))
        m.tablet(0.,y,-.248,.094,.111,.158,EBONY,.013)

    def sag(y,z):
        f=min(1.,-z/4.8)
        bell=.069*sin(11.384*y)*(.94-.47*f)
        crease=.016*sin(22.768*y-.66*f)+.025*sin(5.3*y+.6*z)
        body=.13*sin(.83*z-.7*y)*f
        w=max(0.,1.-abs(y)/.96)*max(0.,1.-abs(z+2.46)/1.7)
        return body+(1.-w)**2*(bell+crease)

    def hem(y):
        # The damaged lining is pulled to a point where the braid survives.
        k=(1-abs(y)/1.214)
        return -4.694-.862*k+.136*cos(8.2*y)+.09*sin(27*y)+.07*sin(93*y)

    # Both faces are exported. The shaped lower selvage and sewn side seams
    # turn over the folds, without the need for a two-sided material.
    side=[(-1.214,PURPLE),(-1.168,THREAD),(-1.13,PURPLE),(-1.06,WEFT),
          (-1.028,VELVET)]
    side+= [(i/24.,VELVET) for i in range(-24,25)]
    side+= [(1.028,WEFT),(1.06,PURPLE),(1.13,THREAD),(1.168,PURPLE),(1.214,PURPLE)]
    rows=34
    cols=len(side)
    start=len(m.p)
    face=cols*(rows+1)
    for sign in (-1,1):
        for i in range(rows+1):
            t=i/rows
            for j,(y,dye) in enumerate(side):
                z= -.163+(hem(y)+.163)*t
                z-= .055*(1.-t)**7*sin(y*pi/.276)**2
                m.p.append((sag(y,z)+sign*.008,yc+y,z))
                if i>0 and j>0:
                    k=len(m.p)-1
                    c=(k,k-1,k-1-cols,k-cols)
                    edge=i==rows-1 or i==3
                    m.face(c if sign==1 else c[::-1],THREAD if edge else side[j-1][1])
    for line in ([j for j in range(cols)], [face-j-1 for j in range(cols)],
                 [j*cols for j in range(rows+1)], [(j+1)*cols-1 for j in range(rows+1)]):
        for a,b in zip(line,line[1:]):
            a+=start
            b+=start
            m.face([a,b,b+face,a+face],PURPLE)
    for sign in [-1.,1.]:
        base=len(m.p)
        with place(m,0.,0.,-2.46,scale=1.04):
            sun(m,True)
        hem_start=len(m.p)
        # Embroidered thorn-wreath. The branches merge below the sun into
        # a knotted gold drop, with offshoots shading the pointed ground.
        for s in [-1.,1.]:
            path=[(0.,-4.61),(.067,-4.32),(.196,-4.18),(.146,-3.85),(.34,-3.642),
                  (.614,-3.392),(.839,-3.137),(.927,-2.694),(.924,-2.132),
                  (.867,-1.694),(.717,-1.329),(.588,-.827)]
            m.tube([(-.027,s*y,z) for y,z in path],
                   [.004,.025,.031,.027,.024,.03,.021,.017,.015,.019,.014,.003],THREAD,5)
            for i in [2,4,5,6,8,10]:
                y,z=path[i]
                into=-.09 if y>.72 else .196
                m.tube([(-.022,s*(y+into*t),z+.234*a)
                        for t,a in ((0.,0.),(.733,.182),(1.,1.))],
                       [.012,.037,.003],WEFT,5)
            m.tube([(-.027,s*y,z) for y,z in ((0.,-3.008),(.119,-3.551),(.012,-3.866),
                                                (.096,-4.337),(0.,-4.629))],
                   [.003,.019,.017,.013,.003],THREAD,5)
        for z,r in ((-1.035,.064),(-3.616,.066),(-4.358,.124)):
            m.rosette(-.038,0.,z,r,4,THREAD,.209,16)
        for k in range(base,len(m.p)):
            x,y,z=m.p[k]
            sewing=.006 if k<hem_start else .002
            m.p[k]=(sag(y,z)+sign*(sewing-.51*x),yc+y,z)

    rng=Random(213)
    for y,_ in side:
        z=hem(y)
        end=z-rng.uniform(.044,.237)
        x=sag(y,z)
        m.tube([(x,y+yc,z+.013),(x-.022,y+yc-.018,.5*(z+end)),(x-.035,y+yc-.014,end)],
               [.014,.011,.003],rng.choice((WEFT,PURPLE,VELVET)),5)


def build():
    kit={}
    for name,author in [('Throne',throne),('Dais',dais),('Runner',runner),
                        ('Crest',crest),('Standard',standard),('Brazier',brazier)]:
        key='ValeSeat'+name
        m=Carving()
        author(m)
        kit[key]=[m.finish(key)]
    return kit
