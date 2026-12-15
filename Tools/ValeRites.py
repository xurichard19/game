"""St Orra's fittings. Local +X points from the nave entrance to the sanctuary.

All pieces stand on z=0 or hang above it, in metres. The two standards use
the column axis as their origin and extend down -Y, towards the nave.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random

from mathutils import Vector
from Keep import Carving, circle, pointed
from ValeCathedral import place, relief


OAK = "33_78_52_38"
ROOT = "33_51_37_31"
EDGE = "33_98_68_46"
IRON = "34_51_45_45"
RUST = "34_79_63_51"
BRONZE = "38_109_81_50"
GOLD = "25_201_147_65"
GILT = "25_232_186_89"
STONE = "54_97_96_93"
IVORY = "54_184_174_141"
WAX = "53_225_198_147"
FIRE = "51_255_168_66"
GLASS = "52_99_183_175"
WINE = "56_101_19_38"
SILK = "56_177_118_55"


def link(m, p, along, across, pitch, radius, finish):
    # The sides of the link are straight. The neighbouring link passes
    # through each curved return in the plane at right angles to this one.
    a = Vector(along)*pitch*.289
    b = Vector(across)*pitch*.352
    bent = Vector(along)*(pitch*.211+radius)
    axis = a.cross(b).normalized()
    path = [p+sign*(bent+a*cos(t)+b*sin(t)) for sign in (1,-1)
            for t in (-pi/2,-pi/6,pi/6,pi/2)]
    m.tube(path,radius,finish,4,True,axis)


def chain(m, start, end, step=.17, sag=0.):
    a,b = Vector(start),Vector(end)
    span = b-a
    count = max(2,round(span.length/step))
    direction = Vector((0.,1.,0.)) if abs(span.normalized().x)>.9 else Vector((1.,0.,0.))
    for i in range(count):
        t = (i+.5)/count
        p = a+t*span
        p.z -= 4.*sag*t*(1.-t)
        tangent = span+Vector((0.,0.,4.*sag*(2.*t-1.)))
        pitch = tangent.length/count
        tangent.normalize()
        normal = tangent.cross(direction).normalized()
        twist = i*pi*.5+.29+.055*sin(2.38*i)
        across = normal*cos(twist)+tangent.cross(normal)*sin(twist)
        link(m,p,tangent,across,pitch,pitch*.084,RUST if i%11==0 else IRON)


def swag(m):
    chain(m,(0.,-6.17,8.05),(0.,6.17,8.05),.153,1.43)
    for side in (-1,1):
        m.tube([(0.,6.1*side,8.05),(0.,6.54*side,8.05)],.059,IRON,8)
        m.rosette(0.,6.11*side,8.05,.114,0,BRONZE,.22,12)


def candle(m, x, y, z, r, h, rng, lit=True, melted=False):
    """Cast beeswax with a sunken centre, uneven lip and solidified runs."""
    colour = rng.choice((WAX,"53_203_168_125","53_234_214_169"))
    tilt = rng.uniform(-.14,.14)
    rim = []
    for level,radius,warp in ((0.,1.04,0.),(h-.25*r,1.,0.),
                              (h,.96,1.),(h,.79,.95),(h-.21*r,.37,0.)):
        rim.append([(x+r*radius*cos(t),y+r*radius*sin(t),
                     z+level+warp*r*(tilt*cos(t)+.056*sin(3*t+y))) for t in circle(10)])
    m.loft(rim,colour)
    if melted:
        for _ in range(rng.randint(2,4)):
            a = rng.uniform(0.,tau)
            px,py = x+.98*r*cos(a),y+.98*r*sin(a)
            drop = rng.uniform(.12,.79)*h
            m.tube([(px,py,z+h-t*drop) for t in (0.,.28,.91,1.)],
                   [q*r for q in (.155,.098,.13,.067)],colour,5)
    wick = z+h-.11*r
    m.turn(x,y,wick,[(0.,.006),(.032,.004)],IRON,5)
    if lit:
        scale = rng.uniform(.85,1.13)*(.8+r*3.4)
        m.loft([[(x+scale*(radius*cos(a)+.018*t*t),y+scale*radius*sin(a),
                  wick+.018+t*.096*scale) for a in circle(6)]
                for t,radius in ((0.,.006),(.23,.021),(.46,.018),(1.,.002))],FIRE)


def candleshelf(m,x,y,z,length,n,seed):
    rng=Random(seed)
    for i in range(n):
        v=y+length*((i+.5)/n-.5)+rng.uniform(-.018,.018)
        u=x+rng.uniform(-.07,.07)
        candle(m,u,v,z,rng.uniform(.039,.064),rng.uniform(.118,.386),rng,i%7!=2)


def votive(m):
    rng=Random(57942)
    m.turn(0,0,0,[(0,.311),(.033,.336),(.07,.336),(.092,.228),(.14,.204),
                   (.264,.119),(.431,.073),(.49,.093),(.544,.212),(.58,.382)],BRONZE,16,.087)
    m.turn(0,0,.57,[(0,.36),(.024,.428),(.077,.448),(.084,.43),(.044,.386)],GOLD,24)
    for z,r in ((.093,.238),(.277,.119),(.426,.103),(.477,.113)):
        m.turn(0,0,z,[(-.014,r*.89),(0,r),(.015,r*.96)],GOLD,12)
    for a in circle(5):
        with place(m,0,0,angle=a):
            m.tube([(0,.371,.05),(0,.274,.069),(0,.17,.172),(0,.11,.41),
                    (0,.211,.476),(0,.355,.411),(0,.386,.494),(0,.32,.566)],
                   [.034,.046,.03,.026,.017,.017,.021,.017],IRON,6)
    for radius,n in ((0.,1),(.14,6),(.289,11)):
        for i,a in enumerate(circle(n)):
            h=rng.uniform(.111,.493)+(.19 if radius<.18 else 0.)
            candle(m,radius*cos(a),radius*sin(a),.613,rng.uniform(.039,.06),h,rng,i%7!=3,True)
    # Left at the foot of the basin, just inside its footprint.
    for px,py,h in ((-.34,-.117,.181),(-.272,-.237,.068),(-.415,.026,.163)):
        candle(m,px,py,.002,.048,h,rng,h>.15,True)


def pricket(m):
    """Brass paschal stand with an iron tripod and a pierced drip tray."""
    rng=Random(171)
    for a in circle(3):
        with place(m,0,0,angle=a):
            m.tube([(0,.363,.027),(0,.352,.117),(0,.428,.218),(0,.344,.301),
                    (0,.213,.233),(0,.093,.497),(0,.069,.67)],
                   [.041,.064,.043,.037,.072,.031,.041],BRONZE,7)
            m.turn(0,.363,0,[(0,.064),(.022,.069),(.055,.051)],GOLD,8)
            m.tube([(0,.103,.52),(0,.28,.431),(0,.27,.36),(0,.196,.374)],.024,GOLD,6)
            m.tube([(0,.049,1.13),(0,.154,1.43),(0,.307,1.51),
                    (0,.312,1.414),(0,.24,1.407),(0,.199,1.49),(0,.254,1.615)],.024,GOLD,6)
            m.turn(0,.254,1.594,[(0,.034),(.062,.111),(.078,.119),(.084,.095)],GOLD,10)
            candle(m,0,.254,1.677,.058,rng.uniform(.27,.47),rng,True,True)
    m.turn(0,0,.085,[(0,.067),(.17,.121),(.263,.156),(.324,.141),(.409,.072),
                      (.48,.084),(.995,.051),(1.113,.101),(1.16,.075),
                      (1.27,.064),(1.497,.077),(1.699,.123)],GOLD,16,.19)
    for level,r in ((.425,.153),(.59,.102),(1.115,.091),(1.354,.103),(1.641,.125)):
        m.turn(0,0,level,[(-.021,.71*r),(0.,r),(.018,.96*r),(.031,.76*r)],BRONZE,12)
    m.turn(0,0,1.761,[(0,.096),(.089,.196),(.136,.203),(.139,.163)],GILT,16)
    candle(m,0,0,1.892,.094,.484,rng,True,True)


def censer(m):
    """Three short stays carry a dark bronze bowl above the side benches."""
    m.turn(0,0,5.721,[(0,.024),(.088,.096),(.208,.051),(.264,.143),(.31,.202),
                       (.395,.293),(.477,.466),(.663,.584),(.72,.577),
                       (.749,.617),(.778,.598),(.771,.502),(.68,.467)],BRONZE,28,.078)
    m.turn(0,0,6.362,[(0,.467),(.033,.472),(.093,.481)],IRON,22)
    for h,r in ((5.94,.11),(6.027,.244),(6.176,.465),(6.411,.584),(6.461,.622)):
        m.turn(0,0,h,[(-.016,r*.947),(0,r*1.02),(.026,r*1.01)],GOLD,24)
    for i,a in enumerate(circle(12)):
        with place(m,0,0,angle=a):
            m.tube([(0,.128,5.958),(0,.264,6.051),(0,.502,6.189),
                    (0,.583,6.34),(0,.608,6.477),(0,.647,6.596)],
                   [.021,.029,.026,.039,.019,.003],GOLD,5)
            # Different curls lift from the glowing charcoal behind the rim.
            h=.267+.096*sin(i*3.77)+.085*cos(i*1.74)
            m.tube([(0,.401,6.41),(.013,.331,6.525),(.062,.303,6.51+h*.64),
                    (-.011,.25+.108*cos(i),6.52+h)],[.033,.058,.019,.003],FIRE,6)
            if i%4==0:
                m.rosette(0,.624,6.456,.087,0,IRON,.209,12)
                chain(m,(0,.641,6.513),(0,.116,8.178),.127)
    m.turn(0,0,6.411,[(0,.414),(.098,.378),(.137,.226)],FIRE,12,.15)
    m.tube([(0,0,6.51),(.079,.063,6.638),(.074,.152,6.765),
            (-.012,.129,6.837),(-.083,.097,7.02)],[.146,.119,.061,.041,.004],FIRE,7)
    m.turn(0,0,8.086,[(0,.041),(.063,.177),(.119,.183),(.242,.065),(.269,.091),
                       (.33,.041)],GOLD,12)
    m.rosette(0,0,8.437,.123,0,IRON,.215,12)
    chain(m,(0,0,8.52),(0,0,31.),.214)


def pew(m):
    """Quartersawn oak, shouldered cheek boards and a little book ledge."""
    # Boards follow the shallow rake of the back. Recess the lower rail
    # to leave clearance between the kneeler and the floor.
    for x in (-.134,.081):
        m.tablet(x,0,.43,.214,2.427,.063,EDGE if x>0 else OAK,.009)
    m.tablet(.167,0,.352,.049,2.381,.112,OAK,.008)
    m.tablet(-.204,0,.265,.126,2.415,.218,ROOT,.013)
    m.tablet(-.33,0,.119,.178,2.401,.061,OAK,.012)
    m.tablet(-.276,0,.699,.158,2.381,.052,EDGE,.009)
    m.tablet(-.34,0,.744,.028,2.4,.035,ROOT,.005)
    m.tablet(-.274,0,.956,.145,2.432,.077,EDGE,.013)
    for i in range(9):
        x=-.17
        y=(i-4)*.26
        m.loft([[(x-.116*(z-.471)+u,y+v,z) for u,v in
                 ((-.033,-.123),(-.031,.123),(-.018,.129),(.022,.129),
                  (.038,.12),(.038,-.12),(.027,-.129),(-.021,-.129))]
                for z in (.459,.985)],OAK if i%3 else ROOT)
    # Carved ends face the central aisle and the row of columns.
    for s in (-1,1):
        y=1.191*s
        m.tablet(0,y,.002,.791,.172,.082,ROOT,.016)
        m.tablet(0,y,.079,.751,.132,.046,EDGE,.009)
        m.tablet(.223,y,.114,.174,.093,.615,OAK,.019)
        m.tablet(-.227,y,.114,.139,.11,.971,OAK,.017)
        m.tablet(-.006,y,.171,.38,.089,.489,ROOT,.013)
        m.loft([[(x,py,z) for x,z in ((-.228,.551),(.221,.552),(.273,.687),
                (.191,.773),(.047,.791),(-.069,.863),(-.145,1.018),(-.233,1.07))]
                for py in (y-.049,y+.049)],OAK)
        for sign in (-1,1):
            m.tube([(x,y+sign*.053,z) for x,z in ((-.219,1.082),(-.156,1.036),
                   (-.086,.895),(.046,.817),(.197,.791),(.278,.727),(.269,.68))],
                   [.041,.033,.029,.034,.056,.047,.029],EDGE,7,axis=(0,1,0))
        for px,base in ((-.232,1.052),(.238,.716)):
            m.turn(px,y,base,[(0,.078),(.031,.088),(.058,.057),(.104,.071),
                              (.157,.037),(.191,.013)],EDGE,8,.121)
            m.turn(px,y,base+.052,[(0,.059),(.016,.069),(.028,.057)],BRONZE,10)
        with place(m,0,y+s*.058,.619,pi*.5):
            m.rosette(0,0,0,.149,0,EDGE,.118,18)
            m.rosette(0,0,0,.13,4,BRONZE,.078,20)
            m.rosette(0,0,0,.061,0,GOLD,.166,10)
            for sign in (-1,1):
                m.tube([(0,sign*.121,.062),(0,sign*.123,-.234),(0,sign*.069,-.284),
                        (0,sign*.04,-.228)],.014,EDGE,5)
    for y in (-.714,.714):
        m.tablet(-.317,y,0.,.171,.113,.171,ROOT,.011)
        m.tube([(-.356,y,.173),(-.273,y,.229),(-.214,y,.378)],.032,IRON,6,axis=(0,1,0))


def banner(m,version):
    """A double-faced brocade hanging from the inner face of a pier.

    Both the woven stripe and the raised goldwork follow the folds. Damage
    increases toward the trailing edge, separating a few warp threads.
    """
    rng=Random(3981+version)
    dye="56_81_16_35" if version else WINE
    dark="56_55_14_24"
    phase=.51+version*2.9
    ztop=15.37
    half=1.19
    origin=-2.437
    length=9.61+.346*version
    cols=44
    rows=28

    def sheet(u,d):
        t=d/length
        bow=.18*sin(.55*d+phase)+.034*sin(1.067*d+t*3.)
        k=u+.054*t*sin(1.1*d-2.3*u+phase)
        fold=.094*cos(12.56*k)+.017*sin(27.2*k+phase+d*.357)
        return (fold*(1.-.32*t)+t*bow,origin+half*u+.061*t*sin(.76*d+phase),
                ztop-d-.103*(1.-u*u)+.025*cos(12.56*u))

    tears=[rng.uniform(.037,.169) for _ in range(cols+1)]
    for i in range(4+version):
        tears[rng.randint(2,cols-2)]+=rng.uniform(.29,.98)
    # Loom stripes are faces of the fabric, so no extra near-coplanar
    # polygons have to sort against the thin cloth.
    points=[]
    for j in range(rows+1):
        row=[]
        for i in range(cols+1):
            u=i*2./cols-1.
            bite=tears[i]+.43*abs(u)+.159*sin(1.8*u+phase)
            edge=(1.,.35,.108,.034)[rows-j] if rows-j<=3 else 0.
            x,y,z=sheet(u,length*j/rows-edge*bite)
            row.append((x,y,z))
        points.append(row)
    start=len(m.paint)
    m.loft([[(x+side*.009,y,z) for side in (-1,1)
             for x,y,z in (row if side<0 else reversed(row))] for row in points],dye)
    stride=2*(cols+1)
    for mat in (SILK,dark):
        if mat not in m.materials:
            m.materials.append(mat)
    for j in range(rows):
        for i in range(cols):
            selvedge=min(i,cols-1-i)
            mat=dye
            if selvedge in (0,3) or j in (0,23) and selvedge>3:
                mat=SILK
            elif selvedge in (1,2) or j==22:
                mat=dark
            if mat!=dye:
                for q in (i,stride-2-i):
                    m.paint[start+stride*j+q]=m.materials.index(mat)
    for i,(x,y,z) in enumerate(points[-1]):
        if i%3==0 or tears[i]>.2:
            m.tube([(x,y,z+.053),(x+.014,y-.007,z-.071),
                    (x+.016,y+.018,z-rng.uniform(.11,.41))],
                   [.014,.012,.003],SILK if i%7==0 else dye,4)

    # Two leaping arcs surround the reliquary wheel. The narrow couched
    # gold cord catches the window light at the crests of the folds.
    def braid(path,width=.028,closed=False,thread=GOLD):
        samples=[]
        for a,b in zip(path,path[1:]+([path[0]] if closed else [])):
            du,dd=b[0]-a[0],b[1]-a[1]
            n=max(1,round(max(abs(du)*24,abs(dd)*2.6)))
            for k in range(n):
                samples.append(sheet(a[0]+k*du/n,a[1]+k*dd/n))
        if not closed:
            samples.append(sheet(*path[-1]))
        for side in (-1,1):
            m.tube([(x+side*.021,y,z) for x,y,z in samples],width,thread,5,closed)

    def lozenge(u,d,w,h):
        return [(u-w,d),(u,d-h),(u+w,d),(u,d+h)]

    for sign in (-1,1):
        # Interlocking diamonds run up each outer selvage.
        braid([(sign*(.907+.032*(-1)**k),.25+.287*k) for k in range(28)],.019)
        braid([(sign*(.907-.032*(-1)**k),.25+.287*k) for k in range(28)],.014)
        for row in range(7):
            centre=.986+1.046*row
            braid(lozenge(sign*.735,centre,.043,.132),.018,True)
        braid([(0.,.53),(.19*sign,1.217),(.443*sign,1.553),(.631*sign,1.613),
               (.593*sign,1.297),(.496*sign,1.221),(.473*sign,1.394)],.036)
        braid([(.056*sign,2.357),(.36*sign,1.946),(.32*sign,1.755),
               (.23*sign,1.75),(.176*sign,1.895)],.026)
        braid([(.608*sign,4.335),(.541*sign,4.766),(.265*sign,5.117),
               (.11*sign,5.481),(.29*sign,5.738),(.486*sign,5.732),
               (.553*sign,5.453),(.368*sign,5.402),(.316*sign,5.539)],.039)
        for d in (6.179,6.663,7.147):
            braid([(.047*sign,d+.391),(.461*sign,d),(.589*sign,d+.041),
                   (.617*sign,d+.171)],.025)
    # Alternating four and eight lobes repeat the pierced halo above the altar.
    for r,flutes,w in ((.627,0,.036),(.527,4+4*version,.024),(.221,0,.031)):
        curve=[]
        for a in circle(40):
            q=r*(.83+.17*cos(flutes*a))
            curve.append((q*cos(a),3.514+1.63*q*sin(a)))
        braid(curve,w,True,GILT if flutes else GOLD)
    braid(lozenge(0,3.514,.122,.839),.029,True)
    braid([(-.489,3.514),(.489,3.514)],.023)
    braid([(0,4.535),(0,7.411)],.036)
    braid(lozenge(0,7.495,.126,.371),.031,True)

    # The iron cantilever and diagonal stay run back into the pier. The
    # silk is secured by five leather tabs and an outer pair of brass stops.
    m.tube([(0.,-.62,ztop+.138),(0.,-3.913,ztop+.138)],.068,IRON,10)
    m.tube([(0.,-.681,ztop+1.546),(0.,-3.598,ztop+.138)],.043,IRON,7)
    for y in (-1.155,-3.714):
        m.loft([[(r*cos(t),y+dy,ztop+.138+r*sin(t)) for t in circle(9)]
                for dy,r in ((.094,.071),(.031,.124),(-.046,.124),(-.114,.074))],GOLD)
    for k in range(5):
        x,y,z=sheet(-1.+k*.5,0.)
        path=[(x-.002,y,z-.142),(x-.024,y,z+.006),(-.1,y,ztop+.134),
              (-.054,y,ztop+.218),(.064,y,ztop+.219),(.094,y,ztop+.103),
              (x+.018,y,z-.128)]
        m.tube(path,.036,BRONZE,6,axis=(0,1,0))


def reliquary(m):
    """The sanctuary cross hangs on three long drop chains, clear of the screen."""
    centre=10.932
    # Corner meetings are hidden by a four-lobed vessel. Broad dark oak
    # faces break up the gilding. Each end splits into a pair of scrolls.
    for i,length in enumerate((2.528,2.743,2.528,4.432)):
        angle=i*pi*.5
        def point(x,u,v):
            return (x,u*cos(angle)-v*sin(angle),centre+u*sin(angle)+v*cos(angle))
        prof=[(.038,.271),(.767,.242),(1.22,.213),(length-.71,.194),
              (length-.511,.239),(length-.319,.354),(length-.247,.303),
              (length-.069,.098),(length,.052)]
        rings=[]
        for u,w in prof:
            rings.append([point(x,u,v) for x,v in
                          ((-.155,w-.047),(-.116,w),(.116,w),(.155,w-.047),
                           (.155,.047-w),(.116,-w),(-.116,-w),(-.155,.047-w))])
        m.loft(rings,ROOT)
        for sign in (-1,1):
            m.tube([point(-.144,u,w*sign) for u,w in prof],.059,GOLD,7)
            m.tube([point(.144,u,w*sign) for u,w in prof],.053,BRONZE,7)
            m.tube([point(-.144,length+d,v*sign) for d,v in
                   ((-.887,.186),(-.431,.476),(-.176,.426),(-.194,.273),
                    (-.307,.24),(-.359,.333))],[.047,.056,.078,.041,.047,.065],GOLD,7)
        m.tube([point(-.171,u,0.) for u in (.531,length-.86,length-.433,length+.269)],
               [.064,.023,.098,.012],GILT,8)
        _,y,z=point(0.,length-.431,0.)
        m.rosette(-.205,y,z,.19,4,GILT,.222,24)
        for step in range(3 if i==3 else 1):
            _,y,z=point(0.,1.48+step*.763,0.)
            m.rosette(-.169,y,z,.088,0,GOLD,.227,10)

    for r,size,depth,tint in ((1.656,.032,.029,GOLD),(1.782,.053,.015,BRONZE),
                              (1.919,.028,.027,GILT),(.664,.084,-.217,GOLD),
                              (.413,.071,-.298,BRONZE),(.28,.074,-.35,GILT)):
        m.rosette(depth,0.,centre,r,0,tint,size,48)
    m.rosette(-.263,0.,centre,.63,4,GILT,.069,40)
    for i,a in enumerate(circle(32)):
        u,v=cos(a),sin(a)
        def ray(r,t=0.,x=.043):
            return (x,r*u-t*v,centre+r*v+t*u)
        m.tube([ray(1.675),ray(1.823),ray(1.942),ray(2.08 if i%2 else 2.271)],
               [.027,.059,.048,.009],GOLD,6)
        if i%8 not in (0,1,7):
            m.tube([ray(.389),ray(.784),ray(1.142),ray(1.651)],
                   [.049,.097 if i%2==0 else .045,.039,.018],GOLD,6)
        if i%8==4:
            for s in (-1,1):
                m.tube([ray(r,t*s) for r,t in ((.528,0.),(.87,.388),(1.178,.419),
                       (1.289,.211),(1.234,.131),(1.115,.152))],.033,GOLD,6)
        m.tube([ray(.389,x=-.258),ray(.66,x=-.244)],.026,GILT,5)
    # A small turquoise wafer is the only luminous object on the cross.
    relief(m,[(.28*cos(t),centre+.28*sin(t)) for t in circle(16)],(-.314,-.355),IRON)
    m.rosette(-.374,0.,centre,.161,0,GLASS,.131,28)
    for s in (-1,1):
        m.tube([(-.393,0.,centre+s*.222),(-.393,.073*s,centre),
                (-.393,0.,centre-s*.222)],.017,GILT,6)
    for y,z,end in ((-2.094,centre+.341,-4.59),(2.094,centre+.341,4.59),(0.,centre+2.862,0.)):
        m.rosette(0.,y,z,.152,0,GOLD,.263,16)
        chain(m,(0.,y,z+.128),(0.,end,31.),.228)


def book(m):
    """An opened, brass-bound book with a split spine and a loose ribbon."""
    for s in (-1,1):
        m.tablet(0.,.192*s,0.,.52,.383,.021,ROOT,.006)
        for corner in (-1,1):
            m.tablet(corner*.22,.337*s,.018,.081,.084,.018,GOLD,.004)
        for i in range(4):
            z=.031+i*.013
            path=((.006,.003),(.071,.026),(.201,.024),(.338,.002))
            m.loft([[(x,(y+i*.002)*s,z+h) for y,h in path] +
                    [(x,(y+i*.002)*s,z+h-.012) for y,h in reversed(path)]
                    for x in (-.237,.237)],"54_196_165_119" if i<3 else IVORY)
        # Gilded initial, rules and broken groups of ink strokes.
        for j in range(13):
            x=.178-j*.03
            y0=.124 if j<3 else .079
            m.tube([(x,y0*s,.098),(x,.184*s,.095),(x,(.284+.022*sin(46*j))*s,.079)],
                   .0024,ROOT if j%5 else BRONZE,4,axis=(1,0,0))
        m.tablet(.143,.091*s,.099,.071,.04,.004,GOLD,.001)
    m.tube([(.21,0.,.091),(-.116,0.,.098),(-.244,.018,.067),(-.295,.033,.01)],
           .013,WINE,5,axis=(0,1,0))


def altar(m):
    rng=Random(967)
    # A deep granite table on paired shafts, with a carved, recessed frontal.
    for z,w,d,h,finish,b in ((.001,1.455,5.31,.087,STONE,.023),
            (.082,1.346,5.198,.078,IVORY,.017),
            (.157,1.192,5.062,.063,STONE,.013),
            (.212,.792,4.875,.706,STONE,.028),
            (.903,1.258,5.155,.094,STONE,.018),
            (.987,1.37,5.294,.036,GOLD,.009),
            (1.02,1.48,5.4,.14,IVORY,.029)):
        m.tablet(0.,0.,z,w,d,h,finish,b)
    for i in range(10):
        y=(i-4.5)*.523
        for s in (-1,1):
            m.turn(s*.457,y,.206,[(0,.114),(.078,.117),(.107,.082),(.142,.089),
                    (.17,.063),(.573,.069),(.591,.093),(.628,.078),(.675,.102),
                    (.713,.121)],IVORY,10,.112)
            for h in (.307,.795):
                m.turn(s*.457,y,h,[(0.,.086),(.029,.083)],GOLD,10)
        if i<9:
            m.bow(-.461,y+.2615,.553,.255,.331,.037,IVORY,7)
            m.rosette(-.428,y+.2615,.507,.146,4,GOLD,.126,20)
    # The frontispiece hangs from the centre. The ornamental cross is sewn
    # on the fabric just beyond the main slab rather than painted on stone.
    m.tablet(0.,0.,1.159,1.485,1.18,.012,WINE,.003)
    m.tablet(-.746,0.,.219,.018,1.18,.955,WINE,.003)
    for s in (-1,1):
        for y in (.474,.539):
            m.tablet(-.757,y*s,.221,.01,.024,.947,SILK,.002)
        m.tablet(0.,s*.501,1.169,1.481,.049,.006,SILK,.001)
    m.rosette(-.761,0.,.769,.272,0,GOLD,.046,40)
    m.rosette(-.762,0.,.769,.219,4,GOLD,.067,36)
    m.tablet(-.77,0.,.341,.018,.033,.756,SILK,.003)
    m.tablet(-.77,0.,.741,.022,.672,.047,SILK,.003)
    for i in range(23):
        y=.05*(i-11)
        m.tube([(-.748,y,.24),(-.765,y,.184),(-.769,y+.009,.179-.054*rng.random())],
               [.011,.013,.007],SILK,4)
    with place(m,-.237,-.134,1.179,-.126):
        book(m)
    # Hammered chalice, foot and lip.
    m.turn(.028,.486,1.175,[(0,.116),(.018,.119),(.041,.071),(.127,.023),(.152,.046),
           (.187,.026),(.227,.063),(.256,.086),(.341,.115),(.348,.117),(.35,.108),
           (.298,.097),(.252,.059),(.231,.026)],GILT,20)
    for side in (-1,1):
        for i in range(3):
            y=side*(1.103+i*.579)
            x=.217+(.14 if i==1 else 0.)
            height=.378 if i==1 else .23
            m.turn(x,y,1.16,[(0,.124),(.024,.132),(.076,.075),(.104,.04),
                (height-.079,.032),(height-.027,.087),(height,.103)],GOLD,12)
            candle(m,x,y,1.16+height,.068,.38 if i==1 else .311,rng,i!=0 or side==1,True)
        candleshelf(m,-.154,1.931*side,1.16,1.013,5,824+side)
        # Small lights sit in the spaces between the shafts on the upper step.
        for i in range(2,5):
            candle(m,-.512,side*(i*.523),.219,.052,rng.uniform(.142,.286),
                   rng,i!=3,True)


def canopy(m, radius, spring, rise, centre=False):
    """Deep oak niche with a pointed hood, cusped inner head and gilt crockets."""
    wall=[(radius,1.424)]
    wall.extend((u,spring+z) for u,z in (pointed(radius,rise,i/12) for i in range(13)))
    relief(m,wall+[(-a,h) for a,h in wall[-2::-1]],(.043,.451),ROOT)
    for s in (-1,1):
        for k in range(5):
            # Split the back panel into small quartered doors with separate stiles.
            pos=s*radius*(k+.5)/5
            m.tablet(.052,pos,1.441,.116,.194*radius,spring-1.428,
                     OAK if k%2==0 else ROOT,.013)
        m.turn(-.186,s*(radius-.132),1.316,
               [(0,.108),(.127,.111),(.286,.055),(spring-1.739,.056),
                (spring-1.658,.08),(spring-1.555,.061),(spring-1.257,.118)],GOLD,9)
        for z in (1.481,spring-.29):
            m.turn(-.186,s*(radius-.132),z,[(0,.124),(.041,.129),(.082,.107)],BRONZE,10)
        # Narrow pierced cusps follow the larger gable.
        cusp=radius*.388
        m.bow(-.201,s*cusp,spring-.227,cusp,rise*.51,.034,GOLD,7)
        for k in range(7 if centre else 4):
            t=(k+.51)/(7 if centre else 4)
            u,h=pointed(radius+.091,rise+.09,t)
            m.tube([(-.223,s*(u+offset),spring+h+lift) for offset,lift in
                    ((-.069,-.023),(.062,.003),(.092,.084),(.027,.108))],
                   [.048,.057,.042,.021],GILT,5)
    m.bow(-.088,0,spring,radius,rise,.144,EDGE,13,8)
    m.bow(-.199,0,spring,radius+.068,rise+.079,.041,GOLD,13)
    m.bow(-.235,0,spring,radius-.051,rise-.044,.038,GILT,13)
    m.bow(-.167,0,spring,radius-.124,rise-.147,.046,BRONZE,11)
    m.tube([(-.194,0,spring-.243),(-.193,0,spring+.618*rise)],
           [.023,.048],GOLD,7)
    m.rosette(-.156,0,spring+.502*rise,radius*.297,0,GOLD,.121,22)
    m.rosette(-.192,0,spring+.502*rise,radius*.24,4,GILT,.124,24)
    # Raised tablets in deep shadow. A single small teal stone in the
    # central medallion echoes the cross without turning the wall luminous.
    c=(spring+1.45)*.5
    r=radius*.541
    m.rosette(-.125,0,c,r,0,BRONZE,.091,28)
    m.rosette(-.155,0,c,r*.92,6,GOLD,.079,36)
    m.rosette(-.182,0,c,r*.431,0,GILT,.104,18)
    m.rosette(-.184,0,c,r*.291,0,GLASS if centre else BRONZE,.134,18)
    for s in (-1,1):
        m.tube([(-.119,0,c+s*r*.367),(-.119,0,c+s*r*.918),
                (-.114,0,c+s*(spring-c-.251))],[.041,.068,.008],GILT,7)
        for up in (-1,1):
            m.tube([(-.132,s*r*u,c+up*r*v) for u,v in ((.071,.963),(.348,1.122),
                   (.634,1.326),(.658,1.491),(.446,1.591),(.292,1.413))],.031,GOLD,6)
    tip=spring+rise+.091
    m.turn(-.127,0,tip-.064,[(0,.122),(.167,.103),(.239,.164),
                      (.401,.062),(.652 if centre else .481,.009)],GOLD,8,.14)


def reredos(m):
    """Seven tabernacles step up towards the crown below the east rose."""
    for z,w,d,h,col in ((.001,1.248,10.372,.143,STONE),(.135,1.178,10.21,.124,IVORY),
            (.244,.727,10.029,.918,ROOT),(1.127,.889,10.126,.161,EDGE),
            (1.241,1.22,10.296,.111,BRONZE),(1.334,1.292,10.35,.11,IVORY)):
        m.tablet(0.,0.,z,w,d,h,col,.032)
    for k in range(-7,8):
        y=k*.667
        m.tablet(-.402,y,.287,.122,.622,.824,OAK,.041)
        m.rosette(-.473,y,.699,.258,4,BRONZE,.107,20)
        m.rosette(-.475,y,.699,.101,0,GOLD,.135,12)
    canopy(m,1.144,4.928,2.217,True)
    for s in (-1,1):
        for i in range(3):
            y=s*(1.833+i*1.274)
            with place(m,0.,y,0.):
                canopy(m,.626,4.524-.526*i,1.247-.082*i)
        for i in range(4):
            y=s*(1.187+1.274*i)
            h=(6.544,5.439,4.878,4.192)[i]
            m.turn(-.061,y,1.37,[(0,.19),(.239,.204),(.354,.124),(h-1.97,.099),
                                (h-1.793,.131),(h-1.716,.194),(h-1.64,.158),
                                (h-1.44,.149),(h-1.29,.181)],EDGE,12,.118)
            for z in (1.684,h-.296,h):
                m.turn(-.061,y,z,[(0,.167),(.046,.212),(.102,.193)],GOLD,8)
            m.turn(-.061,y,h+.095,[(0,.166),(.109,.126),(.635,.041),
                        (.699,.071),(.91,.008)],GILT,8,.163)
            m.turn(-.279,y,1.416,[(0,.08),(.334,.05),(h-1.63,.062),(h-1.536,.012)],GOLD,8)
        candleshelf(m,-.458,s*2.402,1.441,4.39,23,413+s)
        candleshelf(m,-.514,s*2.671,.256,4.48,19,642+s)
        for i in range(4):
            y=s*(1.112+i*1.153)
            m.tablet(-.374,y,1.854,.434,.541,.069,BRONZE,.017)
            m.tube([(-.177,y,1.467),(-.289,y,1.758),(-.51,y,1.881)],
                   [.054,.049,.053],GOLD,6,axis=(0,1,0))
            candleshelf(m,-.469,y,1.92,.467,3,761+s*8+i)


def build():
    out={}
    for name,carve in (("Pew",pew),("BannerA",lambda m:banner(m,0)),("BannerB",lambda m:banner(m,1)),
                       ("Swag",swag),("Censer",censer),("Pricket",pricket),("Votive",votive),
                       ("Altar",altar),("Reliquary",reliquary),("Reredos",reredos)):
        model=Carving()
        carve(model)
        key="ValeOrra"+name
        out[key]=[model.finish(key)]
    return out

