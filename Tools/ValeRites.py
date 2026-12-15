"""St Orra's fittings. Local +X points from the nave entrance to the sanctuary.

Dimensions in metres. The altar and its canopy share the centre of the
mensa. Prayer books are instanced separately at the pew origin.
"""
from math import atan2, cos, sin, pi, tau, sqrt
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import place, relief


OAK = "33_78_52_38"
ROOT = "33_51_37_31"
EDGE = "33_98_68_46"
IRON = "34_51_45_45"
BRONZE = "59_105_77_48"
GOLD = "59_194_140_64"
GILT = "59_223_172_87"
CAST = "59_68_57_43"
VERDIGRIS = "59_69_82_66"
MARBLE = "58_183_171_150"
PORPHYRY = "58_93_48_47"
STONE = "54_97_96_93"
IVORY = "54_184_174_141"
WAX = "53_225_198_147"
FIRE = "51_255_168_66"
WINE = "56_101_19_38"
SILK = "56_177_118_55"


def candle(m, x, y, z, r, h, rng, lit=True, melted=False):
    """Cast beeswax with a sunken centre, uneven lip and solidified runs."""
    colour = rng.choice((WAX,"53_173_135_87","53_207_192_158","53_193_161_112"))
    tilt = rng.uniform(-.19,.17)
    lean = rng.uniform(-.062,.067)*h
    rim = []
    for level,radius,warp in ((0.,1.04,0.),(h-.25*r,1.,0.),
                              (h,.96,1.),(h,.79,.95),(h-.21*r,.37,0.)):
        rim.append([(x+r*radius*cos(t)+lean*level/h,y+r*radius*sin(t),
                     z+level+warp*r*(tilt*cos(t)+.056*sin(3*t+y))) for t in circle(10)])
    m.loft(rim,colour)
    if melted:
        for _ in range(rng.randint(2,4)):
            a = rng.uniform(0.,tau)
            px,py = x+.98*r*cos(a),y+.98*r*sin(a)
            drop = rng.uniform(.12,.79)*h
            m.tube([(px+lean*(1.-t*drop/h),py,z+h-t*drop) for t in (0.,.28,.91,1.)],
                   [q*r for q in (.155,.098,.182,.067)],colour,5)
        # A flattened pool of cooled wax clings to the base and brass saucer.
        m.loft([[(x+q*cos(t),y+q*sin(t),z+level) for t,q in
                 ((a,r*radius*(1.+.167*cos(3*a+x)+.18*sin(5*a+17*y))) for a in circle(12))]
                for level,radius in ((.002,1.283),(.013,1.131))],colour)
    wick = z+h-.11*r
    x+=lean
    m.tube([(x,y,wick),(x,y,wick+.022),(x+.009,y,wick+.03)], [.006,.005,.003],IRON,5)
    if lit:
        scale = rng.uniform(.73,1.07)*(.71+r*2.5)
        m.loft([[(x+scale*(radius*cos(a)+.018*t*t),y+scale*radius*sin(a),
                  wick+.018+t*.096*scale) for a in circle(6)]
                for t,radius in ((0.,.006),(.23,.021),(.46,.018),(1.,.002))],FIRE)


def candleshelf(m,x,y,z,length,n,seed):
    rng=Random(seed)
    for i in range(n):
        v=y+length*((i+.5)/n-.5)+rng.uniform(-.018,.018)
        u=x+rng.uniform(-.07,.07)
        candle(m,u,v,z,rng.uniform(.037,.061),rng.uniform(.063,.382),rng,
               (i+seed)%5 not in (1,4),i%4==0)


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
            h=rng.uniform(.068,.492)+(.205 if radius<.18 else 0.)
            candle(m,radius*cos(a),radius*sin(a),.613,rng.uniform(.039,.06),
                   h,rng,h>.224 and i%5!=3,True)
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


def pew(m):
    """Quartersawn oak, shouldered cheek boards and a little book ledge."""
    rng=Random(88093)
    # Boards follow the shallow rake of the back. Recess the lower rail
    # to leave clearance between the kneeler and the floor.
    for x in (-.134,.081):
        m.tablet(x,0,.43,.214,2.427,.063,EDGE if x>0 else OAK,.009)
    m.tablet(.167,0,.352,.049,2.381,.112,OAK,.008)
    m.tablet(-.204,0,.265,.126,2.415,.218,ROOT,.013)
    m.tablet(-.33,0,.119,.178,2.401,.061,OAK,.012)
    m.tablet(-.276,0,.699,.158,2.381,.052,EDGE,.009)
    m.tablet(-.34,0,.744,.028,2.4,.035,ROOT,.005)
    # Hand-polished back rail. The dipped profile is worn to bare wood at
    # shoulder height, with dark joints at the ends of the run.
    profile=[]
    for j in range(29):
        y=(j-14)*.0868
        wear=.5+.5*sin(y*10.8+.4)
        a=.068+rng.uniform(-.001,.002)
        h=.072-.006*wear
        profile.append([(-.274+x,y,.956+z) for x,z in
                       ((-a,.013),(-a,h-.013),(-a*.74,h),(0,h+.002),
                        (a*.81,h-.005),(a,h-.018),(a,.011),(.05,0.),(-.051,0.))])
    m.loft(profile,EDGE)
    for i in range(9):
        x=-.17+rng.uniform(-.004,.004)
        y=(i-4)*.26+rng.uniform(-.001,.001)
        m.loft([[(x-.116*(z-.471)+u,y+v,z) for u,v in
                 ((-.033,-.123),(-.031,.123),(-.018,.129),(.022,.129),
                  (.038,.12),(.038,-.12),(.027,-.129),(-.021,-.129))]
                for z in (.459,.985)],rng.choice((OAK,ROOT,"33_68_43_31","33_87_57_39")))
        m.tube([(-.259,y,.93),(-.28,y,.93)],.009,IRON,6,axis=(0,1,0))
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
            for h in (-.322,-.063):
                for offset in (-.229,.234):
                    m.tube([(-.024,offset,h),(.012,offset,h)],.013,IRON,7,axis=(0,1,0))
            for j in range(6):
                t=j*tau/6
                u=.086*cos(t)
                v=.086*sin(t)
                m.tube([(-.019,.18*u,.18*v),(-.017,.68*u,.68*v),(-.01,u,v)],
                       [.009,.024,.009],EDGE,6)
            for sign in (-1,1):
                m.tube([(0,sign*.121,.062),(0,sign*.123,-.234),(0,sign*.069,-.284),
                        (0,sign*.04,-.228)],.014,EDGE,5)
    for y in (-.714,.714):
        m.tablet(-.317,y,0.,.171,.113,.171,ROOT,.011)
        m.tube([(-.356,y,.173),(-.273,y,.229),(-.214,y,.378)],.032,IRON,6,axis=(0,1,0))
    # Shallow gouges and cut nail holes along the seat's exposed lip.
    for _ in range(13):
        y=rng.uniform(-1.07,1.055)
        x=.164+rng.uniform(-.022,.009)
        m.tube([(x,y,.492),(x+.006,y+.027,.493),(x+.008,y+.063,.492)],
               [.001,.0028,.0005],ROOT,4,axis=(0,0,1))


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


def missal(m):
    with place(m,.019,.621,.493,-.206,.422):
        book(m)
    # A folded slip tucked between the pages and a worn ribbon marker.
    with place(m,-.021,.746,.497,.273):
        m.tablet(0,0,0,.149,.069,.003,"54_177_154_117",.001)
    m.tube([(.031,.614,.533),(.145,.594,.496),(.198,.582,.493),(.201,.581,.463),
            (.212,.577,.376),(.207,.581,.342)],.006,WINE,5,axis=(0,1,0))


def processional_cross(m,h):
    """Chased Latin cross, with a small trefoil at each end. Base at z=0."""
    with place(m,0,0,scale=h):
        m.tablet(0.,0.,0.,.047,.079,.967,BRONZE,.009)
        m.tablet(0.,0.,.652,.05,.586,.077,BRONZE,.009)
        for s in (-1,1):
            m.tablet(.026*s,0.,.009,.009,.041,.951,GILT,.003)
            m.tablet(.027*s,0.,.672,.011,.576,.037,GILT,.003)
        for y,z in ((0.,.96),(-.273,.692),(.273,.692)):
            relief(m,[(y+.044*cos(a),z+.044*sin(a)) for a in circle(12)],
                   (-.032,.032),GOLD)
            m.rosette(-.032,y,z,.034,3,GILT,.137,18)
        m.rosette(-.036,0.,.693,.069,0,GOLD,.098,20)


def altar(m):
    rng=Random(967)
    # A deep granite table on paired shafts, with a carved, recessed frontal.
    for z,w,d,h,finish,b in ((.001,1.455,5.31,.087,STONE,.023),
            (.082,1.346,5.198,.078,IVORY,.017),
            (.157,1.192,5.062,.063,STONE,.013),
            (.212,.792,4.875,.706,STONE,.028),
            (.903,1.258,5.155,.094,STONE,.018),
            (.987,1.37,5.294,.036,GOLD,.009),
            (1.02,1.48,5.4,.14,MARBLE,.029)):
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
    # The frontal hangs from the centre. A woven Latin cross is sewn
    # into the fabric just beyond the edge of the mensa.
    m.tablet(0.,0.,1.159,1.485,1.18,.012,WINE,.003)
    m.tablet(-.746,0.,.219,.018,1.18,.955,WINE,.003)
    for s in (-1,1):
        for y in (.474,.539):
            m.tablet(-.757,y*s,.221,.01,.024,.947,SILK,.002)
        m.tablet(0.,s*.501,1.169,1.481,.049,.006,SILK,.001)
    m.tablet(-.762,0.,.341,.015,.061,.723,SILK,.003)
    m.tablet(-.766,0.,.801,.016,.493,.061,SILK,.003)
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
    # The central door is surmounted by a freestanding gilt cross.
    # A pair of carved palms occupies each of the six side panels.
    c=(spring+1.45)*.5
    if centre:
        m.tablet(-.211,0.,1.43,.517,1.183,.163,MARBLE,.043)
        m.tablet(-.214,0.,1.563,.436,.966,.652,BRONZE,.028)
        m.tablet(-.455,0.,1.644,.046,.72,.517,PORPHYRY,.023)
        for s in (-1,1):
            m.turn(-.467,.391*s,1.566,[(0.,.07),(.108,.074),(.151,.041),
                  (.536,.041),(.593,.081),(.686,.072)],GOLD,9)
        m.tablet(-.23,0.,2.207,.579,1.144,.114,MARBLE,.023)
        m.turn(-.177,0.,2.319,[(0.,.22),(.076,.224),(.207,.091)],GOLD,12)
        with place(m,-.177,0.,2.489):
            processional_cross(m,2.161)
    else:
        extent=(spring-1.83)*.5
        for s in (-1,1):
            m.tube([(-.068,s*u,c+v*extent) for u,v in
                    ((-.14,-.92),(.068,-.52),(.211,0),(.212,.431),(.127,.798))],
                   [.018,.024,.032,.019,.012],GOLD,6)
            for j in range(6):
                t=(j-2.51)*.209
                u=.214-.181*(t-.12)**2
                for a in (-1,1):
                    m.tube([(-.061,s*(u+f*a),c+(t+v)*extent) for f,v in
                           ((0.,-.09),(.102,.041),(.158,.213))],[.014,.046,.005],
                           GILT if j%2 else BRONZE,6)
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


def plinth(m):
    """Veined marble pedestal and recessed red porphyry panels."""
    for z,side,h,b,mat in ((.002,1.62,.117,.033,STONE),(.101,1.531,.144,.033,MARBLE),
            (.235,1.432,.096,.019,STONE),(.321,1.377,.079,.021,MARBLE),
            (.387,1.249,1.216,.021,IVORY),(1.596,1.327,.107,.023,STONE),
            (1.695,1.429,.081,.017,MARBLE),(1.769,1.484,.13,.024,MARBLE)):
        m.tablet(0.,0.,z,side,side,h,mat,b)
    for a in circle(4):
        with place(m,0,0,angle=a):
            m.tablet(-.628,0.,.517,.026,.978,.954,PORPHYRY,.007)
            for sign in (-1,1):
                m.tablet(-.652,.491*sign,.49,.059,.054,1.02,MARBLE,.011)
                m.tablet(-.649,0.,.969+.487*sign,.047,.98,.056,MARBLE,.013)
                m.tablet(-.644,.446*sign,.541,.016,.016,.913,GOLD,.004)
                m.tablet(-.644,0.,.987+.444*sign,.016,.923,.017,GOLD,.004)
                # Half-relief olive shoots frame the shield.
                m.tube([(-.655,sign*y,z) for y,z in
                      ((-.121,.641),(.146,.747),(.301,.897),(.314,1.16),(.271,1.238))],
                      [.014,.018,.024,.013,.005],GOLD,5)
                for v,y in ((.799,.181),(.884,.274),(.977,.304),(1.086,.314)):
                    m.tube([(-.657,sign*(y+.092*t),v+.107*t) for t in (0.,.5,1.)],
                           [.008,.037,.004],GILT,5)
            outline=[(-.212,1.188),(0.,1.244),(.212,1.188),(.202,.975),
                     (.133,.868),(0.,.777),(-.133,.868),(-.202,.975)]
            relief(m,outline,(-.641,-.673),BRONZE)
            m.tube([(-.678,y,z) for y,z in outline],.017,GOLD,6,True)
            m.tablet(-.68,0.,.891,.019,.037,.282,GILT,.004)
            m.tablet(-.68,0.,1.048,.022,.232,.031,GILT,.004)


def acanthus(m,z,r,h,spread,wide,metal):
    """Folded, returning lip of a cast leaf, with its raised midrib."""
    spine=[(0.,0.,.21),(.05,.18,.76),(.182,.418,.686),(.269,.52,1.),
           (.429,.764,.621),(.752,.973,.822),(.959,1.,.48),(1.02,.87,.061)]
    sections=[]
    for bend,rise,span in spine:
        px=r+spread*bend
        width=span*wide
        sections.append([(px+lift*width,y*width,z+rise*h) for y,lift in
                        ((-1.,0.),(-.13,.364),(.13,.364),(1.,0.),(.0,-.136))])
    m.loft(sections,metal)
    m.tube([(r+spread*x+.348*wide*w,0.,z+h*t) for x,t,w in spine],
           [.014,.026,.024,.017,.018,.014,.012,.004],GOLD,5,axis=(0,1,0))


def solomonic(m,hand):
    """Twisted bronze shaft with a continuous vine cast in the raised flute."""
    plinth(m)
    m.turn(0,0,1.885,[(0,.687),(.052,.708),(.143,.648),(.18,.561),(.202,.547),
                 (.258,.591),(.297,.579),(.38,.479),(.466,.447)],CAST,24)
    for z,rad in ((1.936,.7),(2.108,.567),(2.196,.588),(2.324,.487)):
        m.turn(0,0,z,[(-.03,rad*.95),(.0,rad*1.015),(.026,rad),(.052,rad*.93)],GOLD,24)

    # The axis itself spirals and eases back onto the centreline at both
    # collars. Counter-turning shafts share the same start and end heights.
    def shaft(t,a,lift=0.):
        z=2.321+6.211*t
        theta=t*hand*tau*2.31
        sweep=min(1.,max(0.,sin(pi*t)*4.1))
        rad=.397+.026*sin(pi*t)-.032*t+.027*cos(4*a)+lift
        return (.117*sweep*cos(theta)+rad*cos(a+theta),
                .117*sweep*sin(theta)+rad*sin(a+theta),z)

    m.loft([[shaft(j/84,a) for a in circle(32)] for j in range(85)],BRONZE)
    for i,a in enumerate(circle(4)):
        path=[shaft(j/84,a,.006) for j in range(85)]
        m.tube(path,.042,GOLD if i%2 else CAST,6,axis=(0,0,1))
        if i%2:
            # Alternating copper and gilt vine leaves sit above the casting.
            for j in range(21):
                t=(j+.78)/22
                side=(-1)**j
                m.tube([shaft(t+d,a+side*k,q) for d,k,q in
                       ((0.,0.,.026),(.01,.148,.076),(.023,.289,.102),(.036,.294,.071))],
                       [.017,.073,.061,.009],GOLD if j%3 else VERDIGRIS,6)
                if j%4==0:
                    x,y,z=shaft(t+.018,a-side*.123,.049)
                    for dx,dy,dz in ((0.,0.,0.),(.047,.031,-.041),(.026,-.024,-.089)):
                        m.turn(x+dx,y+dy,z+dz,[(-.044,.023),(0.,.052),(.047,.022)],CAST,6)
    for a in circle(12):
        with place(m,0.,0.,angle=a):
            acanthus(m,2.252,.345,.523,.179,.094,BRONZE)
    m.turn(0,0,8.38,[(0,.352),(.096,.453),(.166,.43),(.206,.487),(.32,.42),
                     (.69,.536),(.928,.646),(.991,.735)],CAST,24)
    for z,r in ((8.461,.478),(8.56,.503),(9.291,.678)):
        m.turn(0,0,z,[(-.029,r*.94),(.008,r),(.053,r*.97)],GOLD,22)
    for a in circle(10):
        with place(m,0,0,angle=a):
            acanthus(m,8.538,.434,.547,.246,.174,BRONZE)
        with place(m,0,0,angle=a+pi/10):
            acanthus(m,8.839,.542,.523,.236,.191,GOLD)
    # Diagonal volutes take the square upper block over the circular capital.
    for a in circle(4):
        with place(m,0,0,angle=a+.25*pi):
            m.tube([(u,0.,h) for u,h in ((.415,8.901),(.609,9.217),(.847,9.431),
                    (1.018,9.421),(1.073,9.309),(1.017,9.208),(.912,9.226),(.921,9.298))],
                   [.049,.089,.125,.102,.087,.072,.061,.053],GOLD,8,axis=(0,1,0))
    m.tablet(0,0,9.346,1.52,1.52,.144,CAST,.034)
    m.tablet(0,0,9.486,1.613,1.613,.095,GOLD,.023)


def pelmet(m,half):
    """Bronze curtain with scalloped valance, gilt piping and hanging drops."""
    count=72
    rings=[]
    for i in range(count+1):
        u=i/count
        y=half*(2.*u-1.)
        # Three swags gather at four suspension points beneath the cornice.
        low=9.514-.662*abs(sin(u*pi*3))**.74
        x=-.052*sin(tau*23*u)-.027*cos(tau*37*u)
        rings.append([(x*w+d,y,low+(9.877-low)*t) for d,w,t in
                      ((-.044,1.,.0),(-.065,.75,.52),(-.037,.31,1.),
                       (.046,.31,1.),(.021,.75,.52),(.033,1.,.0))])
    m.loft(rings,CAST)
    m.tube([row[0] for row in rings],.043,GOLD,6)
    m.tube([(x-.017,y,z+.103) for (x,y,z),*_ in rings],.023,BRONZE,5)
    for i in range(1,count,3):
        x,y,z=rings[i][0]
        m.turn(x,y,z,[(-.229,.061),(-.147,.039),(-.12,.058),(-.071,.063),
                      (-.041,.028),(.007,.024)],GOLD if i%2 else BRONZE,7,.091)
    for frac in (-1./3.,1./3.):
        with place(m,-.106,frac*half,9.513):
            for s in (-1,1):
                m.tube([(-.025,s*y,z) for y,z in ((0,.183),(.221,.148),(.241,-.074),
                       (.168,-.205),(.108,-.06))],[.069,.075,.056,.032,.013],GOLD,6)
            m.turn(0.,0.,-.564,[(0,.096),(.078,.12),(.244,.061),(.296,.114),
                                  (.383,.087),(.446,.139),(.714,.046)],GILT,10,.142)


def rib(m,reach):
    """An S-shaped diagonal carried on a deep scroll above each capital."""
    def curve(t):
        # Cubic sweep from the curling foot to the lantern collar.
        u=1.-t
        r=reach*u**3+(reach-.424)*3*u*u*t+.97*3*u*t*t+.122*t**3
        z=10.69*u**3+13.903*3*u*u*t+12.139*3*u*t*t+14.133*t**3
        return r,z
    layers=[]
    for i in range(29):
        t=i/28
        r,z=curve(t)
        a,b=curve(t-.003)
        c,d=curve(t+.003)
        scale=(.131+.114*abs(2*t-1))/sqrt((d-b)**2+(c-a)**2)
        layers.append([(r+q*(d-b)*scale,w,z-q*(c-a)*scale) for q,w in
                       ((1.,.134),(.771,.181),(-.81,.181),(-1.,.121),
                        (-1.,-.121),(-.81,-.181),(.771,-.181),(1.,-.134))])
    m.loft(layers,CAST)
    for index in (0,2,5,7):
        m.tube([layer[index] for layer in layers],.039,GOLD,6,axis=(0,1,0))
    for s in (-1,1):
        for j in range(3,26,2):
            r,z=curve(j/28)
            m.tube([(r,s*.151,z),(r,s*.209,z)],.052,BRONZE,8,axis=(0,0,1))
        path=[(reach+u,s*.131,z) for u,z in ((-.903,12.503),(-.521,12.416),
               (-.213,12.327),(.14,12.11),(.323,11.781),(.201,11.517),
               (-.037,11.476),(-.188,11.678),(-.061,11.821),(.03,11.758))]
        m.tube(path,[.047,.076,.091,.139,.144,.121,.106,.089,.066,.059],
               BRONZE,8,axis=(0,1,0))
        m.tube([(r,side+s*.095,h) for r,side,h in path],.024,GILT,5,axis=(0,1,0))


def baldachin(m):
    """An openwork ciborium over the altar on four handed Solomonic shafts."""
    x,y=3.32,4.08
    for u in (-x,x):
        for v in (-y,y):
            with place(m,u,v):
                solomonic(m,1 if u*v>0 else -1)
                for z,w,h,tint in ((9.573,1.839,.176,BRONZE),(9.735,1.711,.411,CAST),
                                   (10.135,1.783,.117,GOLD),(10.243,1.894,.196,BRONZE),
                                   (10.43,1.933,.076,GILT),(10.503,1.809,.182,CAST)):
                    m.tablet(0.,0.,z,w,w,h,tint,.019)
            with place(m,0,0,angle=atan2(v,u)):
                rib(m,sqrt(x*x+y*y))
    for a in range(4):
        with place(m,0,0,angle=a*pi*.5):
            half,depth=(x,y) if a%2 else (y,x)
            with place(m,-depth-.283,0.,0.):
                pelmet(m,half-.585)
            for z,w,d,h,col in ((9.562,.763,.0,.181,CAST),(9.704,.921,.0,.079,GOLD),
                     (9.78,.873,.0,.419,BRONZE),(10.191,.941,.0,.107,GILT),
                     (10.294,1.134,.0,.127,BRONZE),(10.412,1.204,.0,.108,GOLD),
                     (10.509,.948,.0,.148,CAST)):
                m.tablet(-depth,d,z,w,half*2.,h,col,.023)
            # Dentils, leaf bosses and two smaller finials on each frontage.
            for i in range(-10,11):
                v=i*(half-.97)/10
                m.tablet(-depth-.494,v,10.133,.155,.115,.133,BRONZE,.012)
                m.tube([(-depth-.416,v,9.961),(-depth-.477,v,9.961)],.063,
                       GOLD,6,axis=(0,1,0))
            for side in (-1,1):
                m.turn(-depth-.167,side*(half-.649),10.645,
                       [(0.,.26),(.077,.283),(.168,.151),(.281,.121),
                        (.36,.228),(.613,.19),(.669,.126),(.769,.211),
                        (.818,.138),(.938,.064),(1.079,.026)],BRONZE,12,.128)
                for z,r in ((10.746,.245),(11.042,.213),(11.391,.207)):
                    m.turn(-depth-.167,side*(half-.649),z,[(0.,r),(.036,r*1.106)],GILT,12)
    # A coffered soffit and gilded glory are visible looking up from the
    # altar rail. The roof follows the square plan below the open ribs.
    m.tablet(0.,0.,9.69,x*2.,y*2.,.21,CAST,.048)
    for s in (-1,1):
        m.tablet(0.,s*(y-.58),9.608,x*2.-.973,.104,.089,GOLD,.019)
        m.tablet(s*(x-.58),0.,9.607,.104,y*2.-.973,.089,GOLD,.019)
    for r,depth,mat in ((1.188,9.613,BRONZE),(.94,9.505,GOLD),(.741,9.42,BRONZE)):
        m.turn(0.,0.,depth,[(0.,r*.957),(.064,r),(.114,r*.996)],mat,32)
    for i,a in enumerate(circle(44)):
        with place(m,0.,0.,angle=a):
            m.tube([(u,0.,9.56) for u in (.968,1.237,1.927 if i%2 else 2.371)],
                   [.052,.096,.004],GILT if i%2 else GOLD,6,axis=(0,0,1))
    # Orb and cross at the apex of the four curved ribs.
    m.turn(0,0,13.701,[(0.,.321),(.142,.551),(.248,.584),(.411,.324),
                       (.479,.184)],BRONZE,24)
    m.turn(0,0,14.072,[(0.,.113),(.087,.22),(.183,.281),(.336,.275),
                       (.444,.202),(.523,.071)],GOLD,22)
    m.turn(0,0,14.297,[(0.,.286),(.054,.286)],CAST,24)
    with place(m,0.,0.,14.526):
        processional_cross(m,1.221)


def build():
    out={}
    for name,carve in (("Pew",pew),("Missal",missal),("Pricket",pricket),("Votive",votive),
                       ("Altar",altar),("Baldachin",baldachin),("Reredos",reredos)):
        model=Carving()
        carve(model)
        key="ValeOrra"+name
        out[key]=[model.finish(key)]
    return out

