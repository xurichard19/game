"""Great hall wings, in metres from the feast hall threshold.

The two serving arches on each cross wall give a through route from tower
to tower and a quieter return by the high windows. Model the service range
on the same plan, then reflect the vertices before winding the final mesh.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random

from Keep import Carving, circle, pointed
from KeepCloth import settle, sampler
from ValeCathedral import place
from ValeCliffWork import beam
import ValeAudience as court
import ValeFeast as feast
import ValeGaol as gaol
from ValeRites import candle, OAK, EDGE, ROOT, BRONZE, GOLD, IRON


SIDES=(-1,1)
BRICK=("54_120_76_56","54_109_63_45","54_143_94_65","54_139_82_59")
OCHRE="66_178_125_57"
RED="67_108_26_28"
FIR="67_24_65_56"
COPPER="34_181_103_59"
PARCHMENT="63_200_165_103"
WALNUT="33_111_66_36"


def portal(m,x,y,angle,w,span,depth):
    with place(m,x,y,0.,angle):
        spring=2.62 if w<1.7 else 2.95
        rise=w*1.26
        gaol.arch(m,0,w,rise,spring,depth+.135,.321,12)
        for side in SIDES:
            for i in range(12):
                slab=[]
                for j in (i,i+1):
                    u,h=pointed(w+.025,rise+.025,j/12)
                    slab.append([(a,side*u,z) for a,z in
                                 ((-depth,spring+h),(depth,spring+h),(depth,7.54),(-depth,7.54))])
                m.loft(slab,gaol.WALL)
            for i in range(7):
                m.tablet(0,side*(w+.152),i*spring/7,2*depth+.224,.324,
                         spring/7-.006,gaol.BLOCK[i%5],.022)
            for a in SIDES:
                m.turn(a*(depth+.094),side*(w+.084),-.02,[(0,.107),(.23,.113),(.28,.071),
                       (spring-.21,.067),(spring-.16,.092),(spring-.056,.127),(spring,.118)],
                       gaol.RIB,10)
        for s in SIDES:
            m.bow(s*(depth+.122),0,spring,w+.21,rise+.21,.061,gaol.TRIM,16)
            m.tablet(s*depth,0,spring+rise+.39,.24,span,.156,gaol.RIB,.032)
            m.turn(s*depth,0,spring+rise-.03,[(0,.104),(.145,.18),(.47,.201),(.551,.21)],gaol.TRIM,8)


def window(m,x,y,angle,seed):
    # Each pair has its own splayed reveal, pitched sill and leaded lozenge fan.
    with place(m,x,y,0.,angle):
        for s in SIDES:
            court.glass(m,.524*s,2.69,4.94,.456,.943,seed+s,2)
            m.bow(.202,.524*s,4.94,.476,1.,.072,gaol.TRIM,14)
        for u in (-1.061,0,1.061):
            m.turn(.219,u,2.574,[(0,.151),(.125,.147),(.182,.085),(2.25,.078),
                   (2.29,.116),(2.386,.129)],gaol.RIB,10)
        gaol.arch(m,.19,1.116,1.63,4.81,.173,.212,11)
        m.rosette(.274,0.,5.925,.341,4,gaol.TRIM,.166,26)
        m.rosette(.287,0.,5.925,.236,4,BRONZE,.074,24)
        m.tablet(.245,0,2.419,.63,2.778,.186,gaol.RIB,.045)
        m.tablet(.31,0,2.587,.584,2.556,.086,gaol.TRIM,.027)
        for s in SIDES:
            m.tablet(.21,1.209*s,2.607,.424,.235,2.255,gaol.WALL,.046)
            m.tablet(.234,1.211*s,4.683,.49,.332,.146,gaol.RIB,.032)


def hammerbeam(m,x,y0,y1):
    # Two raised crucks meet a short collar. The hanging boss stands clear
    # of the stone arch and carries both deep and fine picked-out bands.
    mid=(y0+y1)*.5
    r=(y1-y0)*.5
    m.tablet(x,mid,6.986,.357,2*r,.422,OAK,.034)
    for s in SIDES:
        y=mid+r*s
        if s>0 or y0<27.:
            m.tablet(x,y,4.49,.548,.621,2.803,ROOT,.035)
        m.tablet(x,y-.812*s,5.229,.361,2.176,.295,EDGE,.026)
        m.tablet(x,y-.812*s,5.481,.392,2.231,.067,WALNUT)
        beam(m,(x,y,4.207),(x,y-1.429*s,5.326),.228,.237,OAK)
        u=y-1.733*s
        m.turn(x,u,4.66,[(0,.031),(.121,.12),(.209,.106),(.259,.153),(.354,.12),
               (.414,.154),(.455,.155),(.51,.124),(.616,.17),(2.521,.166)],OAK,8)
        m.turn(x,u,5.051,[(0,.145),(.035,.168),(.075,.172)],BRONZE,10)
        path=[(x,mid+s*(r-1.733)*cos(t*pi/24),5.537+1.51*sin(t*pi/24)) for t in range(13)]
        m.tube(path,.162,EDGE,8)
        for d in SIDES:
            m.tube([(x+d*.128,b,z) for _,b,z in path],.051,WALNUT,7)
        for b,z in ((u,5.381),(u,6.96)):
            m.tube([(x+t,b,z) for t in (-.251,.251)],.046,BRONZE,8,axis=(0,1,0))


def ranges(m,rng,east):
    def stones(x,y,a,width,depth=.43):
        with place(m,x,y,0.,a):
            gaol.wall(m,width,-.04,7.54,rng.randrange(65536),depth)
            for z,h,mat in ((.01,.235,gaol.SLATE),(.24,.069,gaol.RIB),
                            (4.786,.171,gaol.WALL),(6.98,.317,ROOT)):
                m.tablet(.036,0,z,.216,width,h,mat,.017)
    for a,b in ((1.,37.2),(40.8,47.2)):
        stones((a+b)*.5,19.609,pi/2,b-a,.39)
    portal(m,39.,19.44,pi/2,1.8,4.65,.211)
    stones(1.419,25.1,0,11.8,.39)
    stones(46.781,25.1,pi,11.8,.39)
    for a,b in ((1.,1.6),(39.,43.2),(45.6,47.2)):
        stones((a+b)*.5,30.59,-pi/2,b-a,.392)
    for x in (2.8,44.4):
        portal(m,x,30.755,-pi/2,1.2,2.98,.196)
    stones(4.41,34.,0.,6.,.39)
    stones(38.59,34.,pi,6.,.39)
    stones(21.5,36.574,-pi/2,35.,.401)
    for x in (14.4,31.4):
        for s in SIDES:
            for a,b in ((19.4,22.9),(25.7,31.2),(33.8,36.65)):
                stones(x+s*.316,(a+b)*.5,pi if s<0 else 0,b-a,.345)
        portal(m,x,24.3,0.,1.4,3.86,.318)
        portal(m,x,32.5,0.,1.3,3.42,.318)
        for u in SIDES:
            for y in (26.97,29.88):
                m.tablet(x+.341*u,y,0,.356,.473,6.91,gaol.WALL,.051)
                m.tablet(x+.363*u,y,4.665,.447,.53,.187,gaol.RIB,.032)

    for x in (6.2,12.3,17.6,28.2,35.4):
        window(m,x,36.51,-pi/2,round(x*3.))
    window(m,46.71,25.5,pi,107)
    window(m,1.482,24.3,0.,209)
    # The blind wall is lined with carved wainscoting in the court range.
    if east:
        for a,b in ((1.6,13.78),(15.08,30.76),(32.,36.87),(41.,46.59)):
            with place(m,(a+b)*.5,19.66,0.,pi/2):
                court.panelled(m,b-a,1.93,round((b-a)/.931))
    for x,y,w,d in ((24.1,25.1,46.2,11.8),(21.5,34.,35.,6.)):
        m.tablet(x,y,7.493,w,d,.237,ROOT)
        for i in range(round(w/.49)):
            n=round(w/.49)
            m.tablet(x-w*.5+(i+.5)*w/n,y,7.429+rng.uniform(-.004,.004),w/n-.004,
                     d,.095,rng.choice(gaol.OAK),.009)
    for x in (3.21,8.8,12.84,17.6,22.9,28.2,32.89,36.,41.11,44.93):
        m.tablet(x,25.11,7.179,.217,11.77,.331,ROOT)
        if 4.<x<39.:m.tablet(x,33.99,7.179,.217,6.03,.331,ROOT)
    for x in (8.8,17.6,28.2,36.):
        with place(m,x,27.72):
            m.tablet(0,0,-.09,1.,1.,.326,gaol.SLATE,.048)
            m.turn(0,0,.204,[(0,.534),(.113,.534),(.184,.416),(.249,.393),(.318,.427),
                   (.364,.378),(3.793,.368),(3.936,.434),(4.049,.464),(4.174,.54)],gaol.RIB,12)
            for a in circle(8):
                m.turn(.346*cos(a),.346*sin(a),.459,[(0,.083),(.072,.127),
                       (.164,.081),(3.44,.075),(3.615,.119),(3.74,.17)],gaol.WALL,8)
            for z in (.507,3.097,3.916,4.055):
                m.turn(0,0,z,[(0.,.416),(.043,.459),(.089,.453)],BRONZE if east else gaol.SLATE,12)
            m.tablet(0,0,4.324,1.185,1.184,.218,gaol.TRIM,.036)
        hammerbeam(m,x,19.716,27.72)
        hammerbeam(m,x,27.72,36.489)
        gaol.fall(m,x,27.72,.781,.679,13,rng)
    for x in (38.95,14.4,31.4,2.8,44.4):
        gaol.rushes(m,x,24.3 if 5.<x<34. else (20.3 if x<40. and x>38. else 29.8),
                    1.35,.54,20 if east else 41,rng)


def tide_mark(m,x,y,z,r,seed,dye=gaol.LEATHER[1]):
    # Broken deposits left where a wet foot-ring dried against the wood.
    rng=Random(seed)
    for off,length in ((.03,2.03),(2.31,1.27),(4.01,2.16)):
        path=[]
        for j in range(11):
            a=off+j*length/10+seed
            w=rng.uniform(.025,.121)*r
            path.append([(x+(r+u)*cos(a),y+(r+u)*sin(a),z+v)
                         for u,v in ((0,-.003),(w,.0014),(0,.0018),(-w,.0008))])
        m.loft(path,dye)


def drape(m,rng,x,y,z,w,drop,colour,trim,angle=0.,lap=.32,rail=False):
    # A rumpled cloth turns over the edge of a board at y=0. Its longer
    # folds open towards a frayed hem, interrupted by an old pulled thread.
    with place(m,x,y,z,angle):
        # The damp towels fall on both sides of the drying rail. The
        # kitchen cloths rest against a horizontal board on the rear side.
        heights=(-1.,-.67,-.34,-.1,0.,.054,.15,.29,.46,.64,.78,.842,.89,1.)
        grid,pins,support=[],[],[]
        for t in heights:
            row=[]
            over=rail and t<=-.34
            for i in range(-14,15):
                u=i/14
                roll=sin(15*u+1.32*t)+.34*sin(32*u-4*t)+.71*sin(7*u+.9)
                h=.01+.004*roll
                if over:
                    # Local top of oak bearer is four millimetres high.
                    v=(-t-.34)/.66
                    point=(u*w*.5,.127+.017*v*(1.4+roll),.01-lap*v*.54)
                elif t<0:
                    point=(u*w*.5,-(.35 if rail else lap)*t+.011*sin(8*u)*t,h)
                elif t==0:
                    point=(u*w*.5,.003,.011 if rail else .005)
                else:
                    front=.015+t*(.047+.029*roll)
                    point=(.5*u*w*(1.+.044*t)+.023*t*t,-front,
                           h-t*drop+(.021*sin(13*u)+min(.078,.16*drop)*u)*t**4)
                row.append(point)
            grid.append(row)
            pins.append([t==0 or (rail and t==-.34)]*29)
            support.append([.005 if rail else .001]*29 if t<=0 and not over else [-2.]*29)
        linen=settle(grid,pins,floor=support,slack=.021,drop=min(.042,drop*.07),wind=(0.,-.35,0.))
        # Project the hanging sides against the faces of the support.
        for j,t in enumerate(heights):
            for i,(a,b,c) in enumerate(linen[j]):
                if t>0:b=min(b,-.008)
                if rail and t<-.34:b=max(b,.126)
                linen[j][i]=(a,b,c)
        sample=sampler(linen)
        def pt(u,j,b=0.):
            a,y,c=sample((1.+u)*.5,j/(len(heights)-1))
            t=heights[j]
            if rail and t<-.34:return a,y+b,c
            return (a,y,c+b) if t<=0 else (a,y-b,c)
        for i in range(28):
            a,b=i/14.-1.,(i+1)/14.-1.
            m.loft([[pt(u,j,v) for u,v in ((a,0),(b,0),(b,.009),(a,.009))]
                    for j in range(len(heights))],
                   trim if i in (1,3,24,26) else colour)
        for t in (.842,.89):
            m.tube([pt(i/14.,heights.index(t),.012) for i in range(-14,15)],.006,trim,4,axis=(0,0,1))
        for i in range(28):
            x,y,z=pt((i-13.5)/14.,len(heights)-1)
            m.tube([(x,y,z+.008),(x+.006,y-.003,z-rng.uniform(.013,.053))],
                   [.004,.002],colour,4)


def hamper(m,rng,x,y,z,size=1.,fruit=False):
    # Split willow over upright stakes, with a thick twisted rim and ears.
    with place(m,x,y,z,rng.uniform(-.42,.42),size):
        m.turn(0,0,0,[(0,.226),(.029,.251),(.283,.335),(.286,.301),
                       (.054,.219)],gaol.OAK[0],20)
        for a in circle(20):
            m.tube([(r*cos(a),r*sin(a),h) for r,h in ((.222,.001),(.279,.103),(.347,.289))],
                   .012,gaol.RAG,5,axis=(-sin(a),cos(a),0))
        for j in range(11):
            r=.244+.0094*j
            m.tube([((r+d)*cos(t),(r+d)*sin(t),.031+.024*j+.004*sin(t*3.))
                    for t in circle(40) for d in [.012*cos(10*t+pi*j)]],
                   .016 if j<10 else .024,rng.choice(gaol.STRAW),5,True,(0,0,1))
        for s in SIDES:
            m.tube([(.341*s,.109*cos(t),.251+.131*sin(t))
                    for t in (pi*j/12 for j in range(13))],.024,gaol.RAG,6)
        if fruit:
            m.turn(0,0,.111,[(0,.231),(.11,.261)],gaol.OAK[0],14)
            for ring,n in enumerate((4,10,15)):
                for a in circle(n):
                    r=.069+ring*.092
                    with place(m,r*cos(a),r*sin(a),.278-.033*ring,a,1.22):
                        feast.pear(m,rng,rng.random()<.62)
        else:
            for j in range(3):
                with place(m,0.,.025*j-.014,.04+j*.069,.27*j,1.63):
                    feast.folded_linen(m)
            drape(m,rng,.02,-.328,.287,.336,.21,feast.FLAX,RED,lap=.283)


def table(m,rng,x,y,w,d,h=.94,rich=False):
    with place(m,x,y):
        oak=WALNUT if rich else OAK
        boards=max(3,round(d/.253))
        for j in range(boards):
            m.tablet(0,((j+.5)/boards-.5)*d,h-.111,w+rng.uniform(-.03,.02),d/boards-.004,
                     .111,oak if rich else rng.choice(gaol.OAK),.011)
        m.tablet(0.,0.,h*.24,w-.522,.177,.146,ROOT)
        for s in SIDES:
            u=(w*.5-.49)*s
            m.tablet(u,0,.017,.294,d-.113,.118,ROOT,.022)
            m.tablet(u,0,h-.213,.243,d-.081,.126,EDGE,.013)
            m.tablet(0,s*(d*.5-.14),h-.273,w-.41,.128,.182,oak,.016)
            if rich:
                m.tablet(0,s*(d*.5-.065),h-.259,w-.402,.031,.041,BRONZE,.005)
                for i in range(16):
                    m.tube([((i-7.5)*(w-.47)/16,s*(d*.5-t),h-.164) for t in (.1,.05)],
                           [.029,.019],GOLD,6)
            for t in SIDES:
                v=(d*.5-.24)*t
                m.turn(u,v,.089,[(0,.11),(.067,.136),(.093,.11),(.169,.125),
                       (.213,.093),(.471,.078),(h-.36,.127),(h-.288,.143),(h-.223,.112)],oak,10)
                m.turn(u,v,.234,[(0,.122),(.025,.139),(.061,.124)],BRONZE if rich else IRON,10)
                beam(m,(u,v,.31),(u-s*.474,v,h-.126),.112,.093,ROOT)
        # Old peg holes, edge knocks and fine cuts follow the individual boards.
        wear=Random(round(w*10143))
        for j in range(boards):
            v=((j+.5)/boards-.5)*d
            for s in SIDES:
                u=s*(w*.5-.487)
                m.turn(u,v,h-.007,[(0,.018),(.009,.016)],ROOT,7)
            for _ in range(3 if rich else 8):
                u=wear.uniform(-.462,.462)*w
                b=v+wear.uniform(-.084,.084)
                run=wear.uniform(.026,.122)
                dy=wear.uniform(-.034,.034)
                m.tube([(u-run,b-dy,h),(u,b,h+.0007),(u+run*.56,b+dy*.61,h)],
                       [.0008,.0028,.0008],wear.choice((gaol.OAK[0],ROOT,gaol.RAG)),3,axis=(0,0,1))
        for _ in range(6 if rich else 13):
            tide_mark(m,wear.uniform(-.43,.43)*w,wear.uniform(-.33,.33)*d,h,
                      wear.uniform(.042,.091),wear.randrange(4096),gaol.OAK[0])


def case(m,x,y,w,levels,angle=0.,depth=.69):
    with place(m,x,y,0.,angle):
        high=levels[-1]+.114
        m.tablet(0,.43*depth,0,w,.103,high,ROOT)
        for u in (-w*.5,0.,w*.5):
            m.tablet(u,0,0,.102,depth,high,EDGE)
            m.tablet(u,-.5*depth,0,.116,.082,high,ROOT)
            for h in levels:
                m.tube([(u,-depth*.5,h-.027),(u,-depth*.5-.054,h-.027)],.013,BRONZE,7)
        for h in levels:
            m.tablet(0,0,h-.091,w+.055,depth,.091,OAK,.015)
        for z,d,h,mat in ((0.,.1,.118,ROOT),(high-.117,.061,.098,EDGE),(high-.038,.09,.084,ROOT)):
            m.tablet(0.,0.,z,w+d+.102,depth+d,h,mat,.018)


def cooper(m,x,y,h,r,seed,opened=False):
    """Splayed wooden staves, crossed joints on the head, four iron hoops."""
    rng=Random(seed)
    with place(m,x,y,0.,seed*.143):
        n=round(13+r*9.)
        for i,t in enumerate(circle(n)):
            rings=[]
            chipped=rng.uniform(.001,.024)
            for z,k in ((0,.844),(.044,.865),(.27,.971),(.5,1.),(.73,.971),(.96,.865),(1.,.844)):
                a=pi/n
                rings.append([(r*(k-d)*cos(t+a*u),r*(k-d)*sin(t+a*u),z*(h-chipped)) for u,d in
                              ((-.944,.078),(-.992,.022),(-.906,0.),(.906,0.),(.992,.022),(.944,.078))])
            m.loft(rings,rng.choice(gaol.OAK))
        for j,(z,k) in enumerate(((.063,.889),(.248,.971),(.741,.971),(.919,.889))):
            radius=r*k
            t=.06*h
            slope=r*(.026 if j<2 else -.026)
            m.loft([[((radius+a)*cos(u),(radius+a)*sin(u),z*h+v) for a,v in
                     ((-.05,0),(.008,0),(.014,.007),(.014+slope,t-.007),
                      (.008+slope,t),(-.05+slope,t))] for u in circle(n)],IRON,True)
            for v in circle(5):
                m.tube([((radius+a)*cos(v), (radius+a)*sin(v),z*h+t*.5) for a in (-.016,.026)],
                       [.023,.012],gaol.EDGE,6,axis=(0,0,1))
        if opened:
            m.turn(0,0,h*.86,[(0,.83*r),(.007,.828*r)],"69_96_61_25",22)
        else:
            for j in range(-3,4):
                length=r*1.68*sqrt(1.-(j/3.61)**2)
                m.tablet(0,j*.234*r,h-.077,length,.234*r-.004,.048,rng.choice(gaol.OAK),.007)
            m.turn(.149*r,.351*r,h-.047,[(0.,.047),(.048,.04)],ROOT,9)


def crockery(m,rng,x,y,z,w,n,plates=False):
    for i in range(n):
        with place(m,x+w*((i+.5)/n-.5),y+rng.uniform(-.042,.042),z,rng.uniform(-.5,.5)):
            colour=rng.choice(gaol.GLAZE)
            if plates and i%2==0:
                for j in range(rng.randint(2,5)):
                    with place(m,0.,0.,j*.038):
                        feast.dish(m,colour,feast.GLAZE,1.06)
            else:
                gaol.crock(m,0.,0.,0.,rng.uniform(.81,1.22),colour)


def peel(m,x,y,z,ang):
    with place(m,x,y,z,ang):
        m.tube([(0,v,.042) for v in (-.29,-.75,-1.91,-2.051)], [.055,.043,.027,.032],OAK,10)
        edge=[(-.083,-.42),(-.253,-.21),(-.267,.246),(-.215,.39),(-.14,.428)]
        m.loft([[(a*k,b*k,h) for a,b in edge+[(-u,v) for u,v in reversed(edge)]]
                for h,k in ((0,.99),(.021,1.),(.043,.924))],EDGE)


def sack(m,rng,x,y,h):
    with place(m,x,y,0,rng.random()*pi,h):
        rings=[]
        for z,r in ((.01,.211),(.077,.313),(.23,.367),(.537,.317),(.751,.245),
                    (.803,.169),(.848,.129),(.898,.136),(.973,.213),(1.,.208),(.984,.174),(.895,.111)):
            ring=[]
            for a in circle(30):
                f=.01*cos(3*a)+.016*sin(5*a+5*z)+.023*z*sin(9*a-.7*z)
                ring.append((.132*z*z+(r+f)*cos(a),.83*(r+f)*sin(a),
                             z+.032*z**3*sin(3*a)+.016*z**5*cos(5*a+1)))
            rings.append(ring)
        m.loft(rings,gaol.SACK)
        for z in (.841,.866,.892):
            m.tube([(.104+.157*cos(a),.133*sin(a),z+.024*sin(3*a)) for a in circle(20)],
                   .016,gaol.RAG,6,True,axis=(0,0,1))
        m.tube([(.168,-.124,.89),(.159,-.208,.809),(.221,-.246,.696),(.289,-.261,.568)],
               .012,gaol.RAG,5)


def ovens(m,rng):
    # Two oven mouths under one gathered flue. Brickwork is darkest near
    # the oven mouths and alternates facing stones across the centre pier.
    m.tablet(0,.28,0,4.2,1.82,.729,gaol.SLATE,.046)
    m.tablet(0,-.064,.699,4.28,2.24,.172,gaol.TRIM,.047)
    m.tablet(0,.476,.825,4.177,1.194,1.574,gaol.SHADOW,.032)
    for s in SIDES:
        x=.966*s
        with place(m,x,-.496,0,-pi/2):
            gaol.arch(m,0,.567,.634,1.316,.334,.239,11)
        m.tablet(x,-.131,1.88,1.467,.491,.498,gaol.SLATE)
        for j in range(3):
            for u in SIDES:
                m.tablet(x+.702*u,-.495,.846+j*.16,.249,.638,.155,rng.choice(BRICK))
        for _ in range(37):
            u=x+rng.uniform(-.495,.495)
            v=rng.uniform(-.686,-.14)
            dye=rng.choice(feast.CINDER if s<0 else feast.COAL)
            m.turn(u,v,.858,[(0,.078),(.048,.071),(.071,.031)],dye,6)
        for j in range(3):
            m.tablet(-1.842*s,-.136,.674+j*.499,.476,1.793,.486,rng.choice(gaol.BLOCK))
    for j in range(3):
        m.tablet(0,-.09,.601+j*.513,.299,1.346,.503,gaol.WALL)
    for z,w,d,h,c in ((2.014,4.21,1.741,.273,gaol.RIB),(2.275,4.379,2.049,.187,gaol.TRIM),
                       (2.451,4.189,1.936,.24,gaol.SLATE),(4.144,1.94,1.254,3.318,gaol.WALL)):
        m.tablet(0,.092,z,w,d,h,c,.049)
    m.loft([[(a*w,b*d+.17,z) for a,b in ((-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.))]
            for z,w,d in ((2.583,2.066,.961),(4.196,.913,.578))],gaol.WALL)
    for j in range(6):
        m.tablet(0.,-.251+.004*j,4.141+j*.553,2.04,.532,.108,gaol.RIB)
    peel(m,.873,-.577,.872,.891)


def bake(m,rng):
    with place(m,9.1,35.32):ovens(m,rng)
    table(m,rng,9.32,30.36,5.11,1.18,.93)
    for j in range(4):
        with place(m,7.27+j*.712,30.34+.16*cos(j*4),.93,.21*sin(j*1.5)):
            feast.loaf(m,rng)
    with place(m,10.63,30.51,.93):
        feast.throw(m,[(0.,.133),(.026,.154),(.057,.174),(.162,.219),(.189,.214),
                       (.188,.192),(.041,.126)],18,feast.CELADON)
        m.turn(0.,0.,.141,[(0.,.173),(.026,.132),(.056,.063)],"71_213_190_149",17)
    gaol.crock(m,11.36,30.6,.93,.94,feast.SLIP)
    for j in range(31):
        x=rng.uniform(9.66,11.48)
        y=rng.uniform(29.883,30.339)
        m.turn(x,y,.928,[(0,.019),(.003,.021),(.006,.011)],feast.CRUMB,6)
    for x in (7.54,9.22,11.036):sack(m,rng,x,30.43,.724)
    for i,x in enumerate((5.73,7.37,9.12,10.87)):
        cooper(m,x,20.76,1.45 if i%2 else 1.27,.723,244+i,i==2)
    beam(m,(8.74,20.33,.77),(9.69,21.76,2.024),.088,.067,EDGE)
    m.tablet(8.16,19.98,2.31,7.192,.544,.114,OAK)
    for x in (4.867,7.047,9.227,11.407):
        beam(m,(x,19.71,1.825),(x,20.19,2.36),.109,.121,ROOT)
    crockery(m,rng,6.13,20.,2.426,2.51,4)
    crockery(m,rng,10.04,20.,2.426,2.8,5)
    for x in (7.84,9.57):
        gaol.wet_patch(m,x,21.687,.005,.74,.321,rng)
    gaol.rushes(m,9.27,29.41,3.22,.708,97,rng)
    gaol.fall(m,9.12,33.96,2.132,.468,33,rng,feast.COAL)
    # The last of the flour has been dragged into a fan by the rolling pin.
    for i in range(46):
        x=10.58+rng.uniform(-.59,.64)
        y=30.043+rng.uniform(-.12,.15)
        r=.014+.037*rng.random()**3
        m.turn(x,y,.929,[(0,r),(.004,.83*r),(.008,.43*r)],feast.FLAX,7,.178)
    with place(m,10.58,30.096,1.004,.084):
        m.tube([(t,0,0) for t in (-.466,-.311,-.304,-.276,.279,.301,.311,.461)],
               [.026,.023,.045,.066,.066,.049,.026,.032],EDGE,12,axis=(0,1,0))
    drape(m,rng,8.59,29.765,.93,.687,.603,gaol.SACK,RED,lap=.256)
    hamper(m,rng,11.46,30.041,.93,.714)
    for x,z in ((5.73,1.27),(7.37,1.45),(10.87,1.45)):
        with place(m,x,20.886,z-.034,.61*x,1.16):gaol.slop_pail(m)
    for j in range(10):
        herb_bundle(m,rng,4.932+j*.241,20.205,2.32)


def cauldron(m,x,y,z,size,mat):
    with place(m,x,y,z,0.,size):
        feast.throw(m,[(0,.135),(.046,.276),(.14,.366),(.297,.424),(.42,.413),(.574,.363),
                    (.656,.355),(.694,.378),(.715,.383),(.732,.374),(.733,.344),
                    (.717,.329),(.674,.334),(.448,.385),(.204,.342),(.069,.211)],28,mat,{7:gaol.EDGE})
        m.turn(0.,0.,.565,[(0,.364),(.01,.362)],"69_104_64_31",23)
        for s in SIDES:
            m.tube([(.366*s,-.094,.493),(.448*s,-.087,.596),(.456*s,0,.707),
                    (.448*s,.087,.596),(.366*s,.094,.493)],.032,IRON,8)
        m.tube([(.475*cos(pi*i/24),0.,.62+.521*sin(pi*i/24)) for i in range(25)],
               .022,gaol.EDGE,8,axis=(0,1,0))


def chimney(m,rng):
    # A pair of suspended cauldrons occupy the outer bays. The brickwork
    # runs back behind the embers and the smoke hood steps into the flue.
    m.tablet(0,0,-.12,7.58,2.37,.257,gaol.SLATE,.041)
    for j in range(14):
        for i in range(11):
            dye=rng.choice(BRICK if abs(i-5)>2 else (feast.CHAR[0],BRICK[1],gaol.SHADOW))
            m.tablet((i-5)*.588,.864,.092+j*.224,.581,.442,.218,dye,.016)
    for s in SIDES:
        x=s*3.299
        for j in range(9):
            for i in range(3):
                m.tablet(x,(i-1)*.766,.071+j*.35,.941,.759,.344,rng.choice(gaol.BLOCK),.022)
        for z,k,t in ((.04,1.11,.311),(.324,1.096,.104),(2.881,1.14,.281)):
            m.tablet(x,-.013,z,k,2.381,t,gaol.RIB,.038)
        m.turn(x,-1.157,.238,[(0,.271),(.121,.282),(.297,.197),(2.413,.206),
               (2.501,.274),(2.671,.313),(2.812,.334)],gaol.WALL,13)
        for j in range(3):
            m.tube([(x+t,-1.286,1.641+j*.102) for t in (-.157,.157)],
                   .024,BRONZE,8,axis=(0,1,0))
    m.tablet(0.,0.,2.963,7.782,2.361,.437,gaol.TRIM,.071)
    m.tablet(0.,0.,3.381,7.982,2.533,.149,gaol.SLATE,.036)
    m.tablet(0.,0.,3.536,7.787,2.451,.116,gaol.RIB,.026)
    for i in range(11):
        m.tablet((i-5)*.683,-1.199,3.024,.624,.169,.332,gaol.WALL,.025)
        m.tube([((i-5)*.683+.123*cos(t),-1.292,3.19+.122*sin(t)) for t in circle(4)],
               .018,BRONZE,5,True,(0,1,0))
    for j in range(6):
        m.loft([[(s*w,t*d+off,z) for s,t in ((-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.))]
                for u,z in ((j,3.63+.353*j),(j+.964,3.63+.353*(j+.964)))
                for w,d,off in [(3.873-u*.312,1.208-.087*u,.065*u)]],gaol.BLOCK[j%5])
    m.tablet(0.,.361,5.656,4.032,1.43,1.84,gaol.WALL)
    m.tablet(0.,.362,5.684,4.32,1.614,.182,gaol.RIB,.036)
    m.tube([(-3.31,-.656,2.828),(3.31,-.656,2.828)],.068,IRON,12,axis=(0,1,0))
    for i,(x,z,size) in enumerate(((-1.583,.792,1.19),(1.541,.521,.875))):
        cauldron(m,x,-.656,z,size,COPPER if i else IRON)
        gaol.vertical_chain(m,x,-.656,2.86,7+i*4,(2.861-z-1.131*size)/(7+i*4))
    for j in range(142):
        x=rng.uniform(-2.731,2.731)
        y=rng.uniform(-.885,.37)
        r=rng.uniform(.058,.184)
        m.turn(x,y,.128,[(0.,r),(.086,r*.811),(.162,r*.478)],
               rng.choice(feast.CINDER if j%3 else feast.COAL),7)
    for j in range(14):
        x=rng.uniform(-2.07,2.07)
        y=rng.uniform(-.675,.158)
        m.tube([(x-.58,y+.133,.211),(x,y,.251),(x+.52,y-.111,.322)],
               [.104,.089,.076],rng.choice(feast.CHAR),8,axis=(0,0,1))


def herb_bundle(m,rng,x,y,z):
    m.tube([(x,y,z+.075),(x,y,z-.188)],.011,gaol.SACK,6)
    for a in circle(8):
        t=rng.uniform(.26,.563)
        r=rng.uniform(.059,.124)
        def p(u,d=0.):
            return (x+r*u*cos(a)-d*sin(a),y+r*u*sin(a)+d*cos(a),z-.114-u*t)
        m.tube([p(0),p(.67),p(1.)],[.007,.005,.002],gaol.STRAW[1],4)
        for s,u in ((1,.221),(-1,.496),(1,.671)):
            m.loft([[p(u+t,s*d+v) for v,t in ((-.002,0.),(.004,0.),(.004,.09),(-.002,.09))]
                    for d,u in ((.0,u),(.037,u+.107),(.112,u+.174))],
                   rng.choice((feast.LEAF,"65_91_84_40","65_106_123_47")))


def kitchen(m,rng):
    with place(m,22.9,35.38):chimney(m,rng)
    table(m,rng,22.9,28.72,5.96,1.54,.95)
    # The last tray is half made up. Leave the middle board free for work.
    for x,y,a in ((20.51,28.58,.34),(21.213,28.87,-.23)):
        with place(m,x,y,.95,a):feast.loaf(m,rng)
    with place(m,22.061,28.914,.95,-.63):
        feast.dish(m,feast.CELADON,feast.GLAZE,1.51)
        with place(m,0,0,.037):feast.wedge(m,1.131)
    with place(m,24.45,28.376,.952,.48,1.246):feast.orchard(m,rng)
    with place(m,23.89,29.,.95,-.671):feast.ewer(m,feast.SLIP,COPPER)
    with place(m,22.9,28.32,.957,.24,1.57):feast.folded_linen(m)
    with place(m,25.17,28.87,.10):feast.pricket(m,0.,rng)
    gaol.crock(m,25.377,28.328,.95,1.14,gaol.GLAZE[2])
    for j in range(3):
        gaol.crock(m,22.064+j*.584,28.71,.012,1.13,gaol.GLAZE[j])
    # Oak drying horse hung from links at the two transverse bearers.
    for x in (20.75,25.05):
        gaol.vertical_chain(m,x,28.91,7.42,25,.149)
    m.tablet(22.9,28.91,3.644,4.721,.149,.116,OAK)
    for i in range(12):
        if i in (3,8):
            gaol.vertical_chain(m,20.913+.367*i,28.909,3.66,6,.116)
        else:herb_bundle(m,rng,20.913+.367*i,28.909,3.66)
    with place(m,22.9,20.45,0,pi):
        levels=(.274,1.014,1.776,2.518)
        case(m,0.,0.,5.89,levels,depth=.858)
        for j,z in enumerate(levels[:-1]):
            for u in SIDES:
                crockery(m,rng,u*1.457,0.,z,2.534,4+j,j==2)
    for x in (20.47,23.26,25.658):
        gaol.fall(m,x,34.,1.12,.427,16,rng,feast.CHAR)
        gaol.rushes(m,x,28.657,1.22,1.38,52,rng)
    hamper(m,rng,23.263,29.012,.95,.934,True)
    drape(m,rng,20.637,27.949,.95,.838,.615,feast.FLAX,FIR,lap=.243)
    for j in range(6):
        x=19.723+j*1.234
        herb_bundle(m,rng,x,34.025,3.52)
        m.tube([(x,34.24,3.536),(x,34.034,3.57)],.026,IRON,6)
    for s in SIDES:
        with place(m,22.9+s*2.013,28.723,0.,.28*s):
            for j in range(6):
                u=(j%3-1)*.159+.033*cos(j)
                z=.091+.154*(j//3)
                m.tube([(u,-.548,z),(u+.008,.04,z+.017),(u-.04,.513,z+.024)],
                       [.085,.099,.077],rng.choice(gaol.OAK),8)
                m.tube([(u,-.554,z),(u,-.541,z)],.067,EDGE,9)


def buttery(m,rng):
    # Drink is issued from the casks. The press opposite holds clean plate.
    for i,x in enumerate((39.99,41.196)):
        cooper(m,x,29.75,1.25,.579,72+i)
    for j in range(3):
        cooper(m,33.949,27.391+j*1.275,1.48,.63,269+j)
    for i,(x,w) in enumerate(((35.,3.67),(43.,3.69))):
        with place(m,x,20.353,0.,pi):
            levels=(.233,.936,1.722,2.478)
            case(m,0.,0.,w,levels,depth=.74)
            for j,z in enumerate(levels[:-1]):
                for s in SIDES:
                    crockery(m,rng,s*.922,-.033,z,1.498,3,j>0 or i==1)
            with place(m,0.,0.,2.479):
                for s in SIDES:
                    sack(m,rng,s*.817,0.,.619)
    with place(m,41.32,27.14):
        table(m,rng,0.,0.,4.36,1.21,.95)
        with place(m,-1.47,.08,.1):feast.pricket(m,0,rng)
        for i in range(4):
            with place(m,-.989+.354*i,-.084+.23*cos(i*3),.95):
                feast.goblet(m,rng,feast.PEWTER)
        with place(m,.569,-.23,.95,-1.22):
            feast.ewer(m,feast.PEWTER,BRONZE)
        for j in range(5):
            with place(m,1.46,.07,.95+.045*j):
                feast.dish(m,feast.GLAZE,feast.BLUE,1.4,True)
        with place(m,.869,.24,.952,.091,1.598):feast.folded_linen(m)
    # Washing trough with iron spout and jugs waiting to be refilled.
    m.tablet(34.91,35.82,0,5.22,1.139,.537,gaol.WALL)
    for s in SIDES:
        m.tablet(34.91,35.82+.512*s,.466,5.22,.174,.498,gaol.RIB,.032)
        m.tablet(34.91+2.51*s,35.82,.481,.195,1.17,.477,gaol.RIB,.026)
    m.tablet(34.91,35.82,.714,4.882,.886,.014,gaol.WATER,.003)
    for x in (33.214,36.674):
        m.tube([(x,36.621,1.38),(x,36.137,1.38),(x,35.975,1.241),
                (x,35.971,1.134)], [.096,.063,.061,.071],IRON,10)
        gaol.wet_patch(m,x,35.023,.011,.647,.581,rng)
    m.tablet(34.95,36.325,1.867,.752,.504,.111,EDGE)
    for k in range(3):
        candle(m,34.73+.214*k,36.221,1.976,.062,.194+.071*k,rng,True,True)
    # The wash rail and towels are fixed to the side wall above the basin.
    # One pail is still on the drainboard. Leave a trail of wet footprints
    # between the basin and the opened tuns.
    m.tablet(34.905,35.77,.961,1.459,1.226,.068,EDGE,.007)
    drape(m,rng,34.708,35.154,1.031,.587,.774,feast.FLAX,FIR,lap=.823)
    with place(m,35.299,35.537,1.029,.59,1.39):gaol.slop_pail(m)
    with place(m,32.771,35.785,.537,.785,1.17):feast.ewer(m,COPPER,BRONZE)
    for x in (33.214,36.674):
        with place(m,x,36.467,1.386,-pi/2):
            m.rosette(0.,0.,0.,.154,6,COPPER,.291)
            m.rosette(.034,0.,0.,.072,0,BRONZE,.25)
        m.turn(x,36.153,1.389,[(0,.054),(.075,.036),(.101,.073)],COPPER,8)
        m.tube([(x+s*.13,36.153,1.487) for s in SIDES],.027,BRONZE,8,axis=(0,1,0))
        for i in range(3):tide_mark(m,x,35.972,.728,.058+.038*i,i,gaol.EDGE)
    for i in range(12):
        x=33.071+.141*i+.108*(-1 if i%2 else 1)
        y=35.02-.333*i
        with place(m,x,y,.005,-.31+.23*cos(i)):
            for a,b,c in ((-.077,.069,.094),(.085,.057,.042)):
                gaol.wet_patch(m,0,a,.001,b,c,rng)
    # A double pegged oak rail for damp linen along the return.
    with place(m,38.19,34.119,0.,-pi*.5):
        for s in SIDES:
            m.tablet(s*1.649,.141,2.093,.154,.478,.156,ROOT)
            beam(m,(s*1.649,.391,1.711),(s*1.649,-.01,2.17),.071,.071,EDGE)
        m.tablet(0.,0.,2.103,3.641,.109,.127,EDGE)
        for j in range(4):
            drape(m,rng,-1.188+.751*j,-.065,2.226,.624,
                  rng.uniform(.78,1.517),gaol.SACK if j==1 else feast.FLAX,RED if j%2 else FIR,lap=.237,rail=True)
    # An old tap and a smaller shuttered spile sit on opposite sides of
    # each tun. Paired tally scratches cut through the grime on the rims.
    for i in range(3):
        y=27.391+i*1.275
        with place(m,34.545,y,.751-.097*i):
            m.tube([(-.079,0,0),(.032,0,0),(.145,0,-.005),(.208,0,-.051),(.217,0,-.139)],
                   [.081,.066,.041,.034,.037],COPPER,9,axis=(0,1,0))
            m.turn(.085,0,0,[(0,.053),(.095,.037),(.117,.049)],BRONZE,8)
            m.tablet(.085,0,.116,.062,.193,.054,EDGE)
            m.rosette(.027,0.,0.,.095,0,IRON,.21)
            for j in range(3+i):
                a=(j-2)*.028
                m.tube([(-.049,a,.387),(-.069,a+.016,.475)],.007,gaol.SACK,4)
        if i!=0:
            with place(m,34.697,y,.007,.5*i,1.154):gaol.slop_pail(m)
            gaol.wet_patch(m,34.71,y,.011,.351,.309,rng)
    hamper(m,rng,33.976,27.37,1.449,.887,True)
    with place(m,33.949,29.834,1.452,1.25,1.24):feast.ewer(m,feast.SLIP,BRONZE)
    drape(m,rng,40.737,26.528,.948,.581,.647,gaol.SACK,RED,lap=.143)
    gaol.rushes(m,33.892,28.68,1.17,2.38,97,rng)
    gaol.fall(m,37.558,35.64,.642,.794,19,rng,(gaol.CLAY,feast.CELADON))
    m.tablet(33.966,28.49,3.316,.126,4.121,.126,EDGE)
    for y in (26.641,30.316):
        gaol.vertical_chain(m,33.966,y,7.405,24,.167)
    for i in range(6):
        y=26.914+i*.596
        h=2.679+.204*cos(.9*i)
        m.tube([(33.966,y,3.399),(33.966,y,h+.256),(33.856,y,h+.217),
                (33.828,y,h+.304)],.019,IRON,7)
        with place(m,33.728,y,h-.044,-.21+.14*i,.891):
            if i%3:feast.ewer(m,feast.PEWTER if i%2 else COPPER,BRONZE)
            else:gaol.crock(m,0.,0.,0.,1.04,gaol.GLAZE[0])
        for s in SIDES:
            m.tube([(33.701,y+s*.094,h+.183),(33.742,y+s*.088,h+.249),
                    (33.841,y,h+.257),(33.948,y,h+.256)],.012,gaol.RAG,5)


def seat(m,x,y,angle,high=False):
    with place(m,x,y,0,angle,1.29 if high else 1.):
        top=1.531 if high else 1.046
        for s in SIDES:
            for t in SIDES:
                h=top if t>0 else .483
                u,v=s*.296,t*.247
                m.turn(u,v,.033,[(0,.054),(.048,.067),(.127,.041),(.253,.046),
                       (.287,.064),(.339,.055),(h-.071,.042),(h,.058)],ROOT,8)
                if t>0:
                    m.turn(u,v,h-.03,[(0,.059),(.057,.084),(.16,.029),
                           (.184,.041),(.266,.009)],BRONZE,9)
            m.tablet(s*.296,0,.151,.056,.548,.069,EDGE,.008)
        m.tablet(0,0,.399,.703,.651,.105,WALNUT,.025)
        m.tablet(0,.248,.419,.604,.08,top-.417,ROOT)
        m.tablet(0,.199,.634,.467,.071,top-.629,RED if high else FIR,.028)
        m.tablet(0,.239,top-.074,.752,.123,.097,EDGE)
        m.tablet(0,-.029,.489,.634,.505,.089,RED if high else gaol.LEATHER[1],.032)
        for j in range(6):
            m.tube([((j-2.5)*.094,v,.531) for v in (-.271,-.297)],.013,BRONZE,7)
        for s in SIDES:
            m.tube([(s*.294,-.237,.454),(s*.294,-.199,.683),
                    (s*.294,-.151,.724),(s*.294,.253,.716)],.039,WALNUT,8)
        if high:
            for x in (-.173,.173):
                m.tablet(x,.157,.64,.024,.017,.837,GOLD,.004)
            with place(m,0,.149,1.184,-pi/2):
                m.rosette(0,0,0,.147,6,GOLD,.105,24)
                m.rosette(0,0,0,.093,4,BRONZE,.14,16)
            with place(m,0,.235,1.521,-pi/2):
                m.bow(0,0,0,.294,.416,.057,ROOT)
                m.bow(.039,0,0,.221,.316,.019,GOLD)
                m.rosette(0,0,.114,.106,6,BRONZE,.164)


def council_chart(m,rng):
    # Pinned vellum, compass rose, blue river and the procession between
    # the bridges. Survey north is to the right from this seat at the table.
    m.tablet(0.,0.,0.,3.102,1.708,.018,"64_84_43_26",.006)
    m.tablet(0.,0.,.017,2.991,1.583,.011,PARCHMENT,.004)
    for s in SIDES:
        for j in (0,1):
            m.tablet(s*(1.405-.019*j),0,.027,.005,1.433,.003,gaol.INK,.0006)
            m.tablet(0.,s*(.702-.019*j),.027,2.811,.005,.003,gaol.INK,.0006)
        for t in SIDES:
            m.turn(s*1.439,t*.724,.022,[(0,.045),(.025,.048),(.036,.038),
                   (.057,.02),(.095,.014)],BRONZE,10)
        # Ornamental border of gilt printer's flowers, rubbed through at the edges.
        for i in range(31):
            m.turn(.088*(i-15),s*.743,.027,[(0,.018),(.004,.016)],OCHRE,8,.511)
    for j in range(2):
        bend=[(-470.,-.013),(-345.,-.081),(-178.,.037),(-58.,.063),
              (22.,.021),(128.,.011),(231.,.137),(318.,.177),(448.,-.056)]
        stream=[]
        for (x,y),(a,b) in zip(bend,bend[1:]):
            for i in range(13):
                t=i/13
                stream.append((.0028*(x+(a-x)*t),y+(b-y)*t+.006*cos(23*t)+j*.026,.029))
        m.tube(stream,.016 if j else .013,"63_51_88_94",5,axis=(0,0,1))
    route=((-178.,15.),(-171.,-80.),(-68.,-194.),(0.,-212.),(151.,-163.),(226.,-167.),
           (160.,-80.),(120.,10.),(123.,139.),(105.,201.),(-75.,157.),(-154.,102.),(-178.,15.))
    def point(x,y):
        return .0028*x,.0028*y
    m.tube([(*point(x,y),.034) for x,y in route],.008,gaol.SEAL,5,axis=(0,0,1))
    for x,y in ((-178.,15.),(120.,10.)):
        for j in range(5):
            a,b=point(x,y)
            m.tablet(a,b+.024*j-.031,.033,.074,.022,.016,gaol.INK,.003)
    for x,y,mat in ((226.,-167.,BRONZE),(123.,139.,gaol.EDGE),(-68.,-194.,gaol.SEAL),
                    (-75.,157.,gaol.SEAL),(-178.,15.,gaol.BRASS),(120.,10.,gaol.BRASS)):
        a,b=point(x,y)
        with place(m,a,b,.039):
            m.turn(0,0,0,[(0,.065),(.011,.067),(.017,.059),(.024,.053),
                   (.093,.046),(.109,.061),(.123,.061)],mat,10)
            for t in circle(6):
                m.tablet(.046*cos(t),.046*sin(t),.121,.026,.024,.025,mat,.004)
    for i in range(204):
        a=rng.uniform(-1.292,1.272)
        b=rng.uniform(.233,.617)*(-1 if i%2 else 1)
        if a>1. and b<0.:continue
        if -.644<a<.712 and abs(b)>.363:continue
        k=rng.uniform(.007,.023)
        m.tube([(a-k,b,.03),(a,b-k*.904,.03),(a+k,b,.03)],.0028,gaol.INK,3,axis=(0,0,1))
    with place(m,1.163,-.445,.03):
        for t in circle(8):
            with place(m,0,0,0,t):
                r=.151+.062*cos(4*t)
                m.loft([[(x,y,z) for x,y in ((0.,0.),(.054,-.028),(r,0.),(.054,.028))]
                        for z in (0,.004)],gaol.SEAL if r>.15 else gaol.INK)
        m.tube([(.169*cos(t),.169*sin(t),.003) for t in circle(25)],.006,BRONZE,5,True,(0,0,1))


def council(m,rng):
    table(m,rng,22.9,28.71,6.86,2.16,.96,True)
    with place(m,22.9,28.71,.961,.013):council_chart(m,rng)
    for s in SIDES:
        seat(m,22.9+s*3.97,28.71,-s*pi/2+.034*s)
        for j,x in enumerate((20.8,22.18,23.59,24.97)):
            seat(m,x,28.71+s*(1.47+.037*sin(j*9+s)),(pi if s<0 else 0.)+.089*cos(j*2+s))
            if j in (0,3):
                with place(m,x,28.71+s*.783,.96,.24):
                    feast.goblet(m,rng,feast.PEWTER)
        with place(m,22.9+2.63*s,28.71,.11):feast.pricket(m,0,rng)
        with place(m,22.9+1.948*s,28.71,.961,pi*.5*s+.123):
            if s>0:gaol.register(m)
            else:gaol.scrolls(m,5,465)
        with place(m,22.9+2.887*s,28.37,.964,.41):gaol.warrant(m)
    # The earl's witness chair stands one step above the advisory table.
    m.tablet(22.9,35.29,0.,6.61,2.44,.118,gaol.SLATE,.033)
    m.tablet(22.9,35.438,.114,6.42,2.13,.102,gaol.TRIM,.026)
    for i in range(12):
        for j in range(4):
            m.tablet(19.957+.533*i,34.63+.528*j,.211,.528,.522,.036,
                     court.SERPENTINE if (i+j)%2 else court.PAVONAZZO,.006)
    with place(m,22.9,35.34,.248):seat(m,0,0,0.,True)
    for s in SIDES:
        x=22.9+s*2.314
        m.turn(x,35.31,.248,[(0,.237),(.144,.243),(.264,.114),(.39,.186),
               (1.12,.082),(1.236,.138),(1.41,.074),(1.5,.234)],BRONZE,10)
        for t in circle(5):
            candle(m,x+.132*cos(t),35.31+.132*sin(t),1.743,.037,rng.uniform(.123,.383),rng)
    table(m,rng,22.9,20.478,5.62,1.01,.946,True)
    with place(m,22.9,20.486,.946):
        feast.orchard(m,rng)
        for s in SIDES:
            with place(m,s*1.037,0.):feast.ewer(m,feast.PEWTER,BRONZE)
            for i in range(4):
                with place(m,s*(1.644+i*.249),.073*cos(i*4.71)):
                    feast.goblet(m,rng,BRONZE)
    for x in (18.16,27.64):
        with place(m,x,19.966,0.,pi):
            hanging(m,rng,2.011,4.321,RED)
    drape(m,rng,22.259,20.986,.946,.611,.774,FIR,OCHRE,pi,lap=.635)
    with place(m,22.367,20.529,.971,-.45):gaol.warrant(m)
    for j in range(3):
        with place(m,24.682,29.128,.962+j*.013,-.19+.18*j):gaol.warrant(m)
    for s in SIDES:
        for j in range(9):
            gaol.wet_patch(m,22.9+2.63*s+rng.uniform(-.185,.185),28.71+rng.uniform(-.14,.148),
                           .96,.034,.024,rng,gaol.WAX)


def hanging(m,rng,width,drop,mat):
    """Sewn wool and a double line of couching across the folds."""
    top=6.335
    m.tube([(u*width*.574,0,top) for u in SIDES],.046,BRONZE,8,axis=(0,1,0))
    for s in SIDES:
        m.tube([(s*width*.546,0,top),(s*width*.546,.374,top+.131)],.054,IRON,8)
    def cut(u,t):
        h=top-.058-drop*t+.246*t**8*abs(u)+.057*sin(11*u)*t
        wave=.094*cos(18*u+1.5*t)+.014*sin(29*u+5*t)
        depth=min(1.,t*7.)*wave-.065-.057*t
        return (width*.5*u,depth,h)
    # The top can scallop freely between the five suspension rings.
    rings_at=(-17,-9,0,9,17)
    cloth=[[cut(i/18,k/12) for i in range(-18,19)] for k in range(13)]
    pins=[[k==0 and i in rings_at for i in range(-18,19)] for k in range(13)]
    silk=sampler(settle(cloth,pins,slack=.024,drop=.116,wind=(.11,-.73,0.)))
    def p(u,t,v=0.):
        a,b,c=silk((u+1.)*.5,t)
        return a,b+v,c
    for i in range(36):
        a,b=i/18-1,(i+1)/18-1
        rings=[[p(u,k/12,v) for u,v in ((a,0),(b,0),(b,.018),(a,.018))]
               for k in range(13)]
        m.loft(rings,OCHRE if i in (1,3,32,34) else mat)
    for index in rings_at:
        m.tube([(index*width/36,.068*cos(a),top-.061+.106*sin(a)) for a in circle(14)],
               .014,BRONZE,5,True)
    for t in (.044,.87,.919):
        m.tube([p(i/18,t,-.009) for i in range(-18,19)],.018,OCHRE,5,axis=(0,0,1))
    for radius in (.267,.387):
        m.tube([p(radius*(1+.24*cos(7*a))*cos(a),.451+radius*width/(2*drop)*(1+.24*cos(7*a))*sin(a),-.023)
                for a in circle(96)],.027,OCHRE,5,True,axis=(0,1,0))
    for j in range(47):
        x,y,z=p(-1.+j/23.,1.)
        m.tube([(x,y,z+.021),(x+.021,y,z-rng.uniform(.087,.149))],
               [.009,.013],OCHRE,4)


def chest(m,x,y,w,ang):
    with place(m,x,y,0.,ang):
        m.tablet(0.,0.,.095,w,.921,.601,ROOT,.048)
        for j in range(4):
            m.tablet(0,-.463,.121+j*.143,w-.027,.064,.138,gaol.OAK[j])
        m.tablet(0.,0.,.698,w+.048,.964,.114,EDGE,.023)
        for side in SIDES:
            u=side*w*.362
            m.tablet(u,0.,.804,.102,.977,.029,IRON,.005)
            m.tablet(u,-.504,.127,.103,.036,.688,IRON,.009)
            m.tablet(u,0.,.018,.187,.937,.132,ROOT,.022)
            for j in range(4):
                m.tube([(u,a,.171+.191*j) for a in (-.536,-.502)],.019,BRONZE,7)
        m.tablet(0.,-.497,.417,.226,.064,.342,gaol.EDGE,.026)
        m.tablet(0.,-.527,.59,.117,.046,.211,BRONZE,.013)
        with place(m,0,-.549,.522,-pi*.5):m.rosette(0.,0.,0.,.071,0,BRONZE,.197)


def notices(m,rng,x,y,z,angle):
    # Curled and torn lower edges cast a separate shadow on the notice oak.
    with place(m,x,y,z,angle):
        for i in range(6):
            m.tablet(0.,0.,-.654+.219*i,2.316,.099,.216,rng.choice(gaol.OAK),.013)
        for s in SIDES:
            m.tablet(s*1.147,0.,-.721,.114,.172,1.491,ROOT)
            m.tablet(0.,0.,s*.659,2.416,.164,.112,EDGE)
        for i in range(7):
            x=-.795+.527*(i%4)+.18*(i//4)
            h=.525-.479*(i//4)+rng.uniform(-.069,.051)
            with place(m,x,-.062-.027*(i//4),h):
                length=rng.uniform(.422,.629)
                w=rng.uniform(.159,.236)
                def p(u,t,v=0.):
                    return (w*(u+t*.109*sin(i*3.1)),-.073*t**6-.009*sin(6*u+t)-v,
                            -length*t+.02*u+.018*sin(13*u)*t**5)
                m.loft([[p(j/10,t,v) for j,v in [(k,0) for k in range(-10,11)]
                         +[(k,.006) for k in range(10,-11,-1)]] for t in (0,.43,.73,.914,1.)],
                       rng.choice((PARCHMENT,gaol.PAPER,gaol.SACK)))
                for j in range(8):
                    t=.158+.072*j
                    m.tube([p(k/10.,t,.008) for k in range(-8,rng.randrange(1,9))],
                           .004 if j else .011,gaol.INK,4,axis=(0,0,1))
                for u,t,r,dye in ((.12,.046,.019,BRONZE),(.411,.767,.031,gaol.SEAL)):
                    a,b,c=p(u,t,.002)
                    m.tube([(a,b+.015,c),(a,b-.022,c)],r,dye,10)


def accounts(m,rng):
    # Desk and stool are deliberately turned toward the open serving aisle.
    with place(m,34.79,28.32,0,-pi*.5):gaol.desk(m)
    levels=(.261,.924,1.562,2.241,2.913)
    case(m,34.9,35.786,5.362,levels,depth=.865)
    for j,z in enumerate(levels[:-1]):
        for s in SIDES:
            if j%2!=0:
                with place(m,34.9+s*1.313,35.606,z,-pi/2):
                    gaol.books(m,.041,0.,0.,2.267,.484,rng)
            else:
                for k in range(5):
                    with place(m,34.9+s*(.36+.48*k),35.688,z,-pi/2):
                        if k%3:
                            for i in range(3+j//2):
                                with place(m,0,0,i*.111,rng.uniform(-.153,.158)):
                                    gaol.docket(m,rng.choice(gaol.LEATHER))
                        else:gaol.scrolls(m,4,103+j+k)
    for x in (33.973,35.873):chest(m,x,20.519,1.748,pi)
    # Tally marks and split counters on a gridded counting cloth.
    table(m,rng,41.21,28.95,2.96,1.15,.914,True)
    m.tablet(41.769,28.94,.914,1.054,.846,.009,FIR,.002)
    for i in range(6):
        m.tablet(41.316+i*.181,28.94,.922,.009,.848,.002,OCHRE,.0004)
        m.tablet(41.769,28.585+i*.142,.922,1.055,.009,.002,OCHRE,.0004)
    for j in range(5):
        for i in range(5):
            for k in range(rng.randint(0,7)):
                x=41.404+i*.181
                y=28.652+j*.142
                m.turn(x,y,.925+k*.011,[(0.,.033),(.006,.036),(.011,.03)],
                       COPPER if i<3 else GOLD,12)
    with place(m,41.16,28.98,.064):feast.pricket(m,0,rng)
    with place(m,40.39,29.03,.917,.168):gaol.warrant(m)
    table(m,rng,43.279,20.745,4.337,1.183,.913)
    for j in range(4):
        with place(m,42.275+j*.695,20.8,.915,-.059*j):gaol.scrolls(m,4,92+j)
    with place(m,44.98,20.75,.915):gaol.docket(m,gaol.LEATHER[2])
    with place(m,41.68,20.942,.915):gaol.crock(m,0,0,0.,.86,feast.CELADON)
    with place(m,43.348,19.993,0.,pi):hanging(m,rng,2.673,4.304,FIR)
    notices(m,rng,41.18,30.492,2.035,0.)
    gaol.wet_patch(m,40.689,28.713,.915,.111,.063,rng,gaol.INK)
    for j in range(9):
        m.turn(40.716+rng.uniform(-.07,.166),28.703+rng.uniform(-.17,.174),.912,
               [(0,.013),(.005,.009)],gaol.INK,7)
    gaol.crock(m,40.879,29.203,.914,.59,feast.CELADON)
    for j in range(3):
        with place(m,40.879,29.203,1.117,j*1.939):
            with place(m,-.23,-.365,-1.061):gaol.quill(m)
    for j in range(6):
        with place(m,35.681,20.528,.822+j*.106,.307-.093*j):
            gaol.docket(m,rng.choice(gaol.LEATHER))
    gaol.fall(m,34.687,35.159,2.387,.44,17,rng,(PARCHMENT,gaol.LEATHER[3]))


def cloak(m,rng,x,y,height,drop,w,dye):
    # A damp wool cloak gathered under the peg, held shut by a worn neck clasp.
    with place(m,x,y,height,scale=1.):
        def cut(u,t):
            spread=min(1.,.097+t*2.37)+.093*sin(8*t)
            fold=(.041*sin(15*u+2*t)+.045*sin(7*u-.523*t)+.014*cos(26*u))*spread
            return (w*.5*spread*u+.112*t**3,-.089-.118*spread*(1-u*u)+fold,
                    -t*drop+.151*abs(u)**3*t**4+.082*t**4*sin(4*u+2.))
        cutout=[[cut(i/11,j/14) for i in range(-11,12)] for j in range(15)]
        pins=[[j==0]*23 for j in range(15)]
        felt=sampler(settle(cutout,pins,slack=.029,drop=.068,wind=(.14,-.39,0.)))
        def p(u,t,d=0.):
            a,b,c=felt(.5*(1.+u),t)
            return a,b-d,c
        for i in range(22):
            a,b=i/11-1,(i+1)/11-1
            m.loft([[p(u,j/14,v) for u,v in ((a,0.),(b,0.),(b,.011),(a,.011))]
                    for j in range(15)],gaol.RAG if i in (0,21) else dye)
        for t in (.937,.962):
            m.tube([p(i/22,t,.017) for i in range(-22,23)],.008,gaol.RAG,5,axis=(0,0,1))
        m.tube([(0,.103,-.043),(0,-.153,.01),(0,-.212,.119)],.035,EDGE,7)
        for t in (.061,.109,.153):
            m.tube([p(i/18,t,.026) for i in range(-17,18)],.027,dye,7,axis=(0,0,1))
        with place(m,*p(.13,.115,.057),-pi/2):
            m.rosette(0,0,0,.067,0,BRONZE,.179)
            m.tube([(.007,-.071,.009),(.007,.047,-.018)],.007,GOLD,6)
        for j in range(28):
            u=rng.uniform(-.988,.99)
            x,y,z=p(u,1.)
            m.tube([(x,y,z+.009),(x+.009,y-.003,z-rng.uniform(.007,.051))],.004,dye,4)


def watch(m,rng):
    # Bench backs are low enough to see the dice and counters from the door.
    table(m,rng,8.98,30.35,5.53,.99,.879)
    for s in SIDES:
        y=30.35+s*.834
        m.tablet(8.98,y,.434,5.421,.396,.092,EDGE,.021)
        for x in (6.82,8.98,11.14):
            m.tablet(x,y,.01,.159,.369,.437,OAK,.025)
    with place(m,7.14,30.4,.029):feast.pricket(m,0,rng)
    with place(m,8.83,30.35,.878,.041):
        m.tablet(0,0,0,.874,.864,.052,ROOT,.012)
        for i in range(8):
            for j in range(8):
                x,y=(i-3.5)*.099,(j-3.5)*.099
                m.tablet(x,y,.051,.098,.098,.013,gaol.SLATE if (i+j)%2 else gaol.CHALK,.003)
                if i%2==j%2 and rng.random()<.49:
                    m.turn(x,y,.064,[(0.,.038),(.01,.042),(.024,.038),
                           (.027,.029),(.024,.022)],COPPER if i<4 else gaol.EDGE,12)
    with place(m,9.833,30.268,.88):feast.loaf(m,rng)
    with place(m,10.822,30.452,.88):feast.ewer(m,feast.SLIP,BRONZE)
    for j in range(3):
        with place(m,7.614+.238*j,30.278+.108*cos(j*3),.879):
            feast.goblet(m,rng,feast.PEWTER)
    for i in range(3):
        chest(m,7.1+1.978*i,35.74,1.855,0.)
    # The constable's array of keys hangs above the records of the last watch.
    table(m,rng,8.21,20.624,7.992,1.06,.94)
    for i in range(4):
        x=5.312+1.898*i
        with place(m,x,20.583,.94,.21*sin(i)*pi):
            if i==1:gaol.register(m)
            elif i==3:gaol.warrant(m)
            else:gaol.scrolls(m,4,i+27)
        m.tablet(x,20.065,1.671,1.612,.172,.423,OAK,.038)
        for j in range(4):
            if rng.random()<.26:continue
            u=x+.35*(j-1.5)
            m.tube([(u,20.085,1.946),(u,20.259,1.953),(u,20.289,2.01)],.025,IRON,7)
            with place(m,u,20.214,1.844,pi*.5,.777):
                gaol.keys(m,3,rng)
    for x in (6.28,9.13,12.081):
        with place(m,x,19.975,0.,pi):hanging(m,rng,1.726,3.693,FIR)
    gaol.rushes(m,8.924,30.458,2.88,1.828,135,rng)
    # Clothing and satchels left at the end of the watch. The heads of the
    # pegs are driven into a continuous bearer beneath the window sills.
    m.tablet(9.12,36.361,2.123,6.437,.207,.177,ROOT,.019)
    for i,x in enumerate((6.915,8.074,10.272,11.536)):
        cloak(m,rng,x,36.179,2.256,(1.317,1.241,1.298,.981)[i],
              (1.116,.851,.971,.909)[i],(FIR,gaol.RAG,RED,gaol.LEATHER[3])[i])
    with place(m,9.178,36.195,-.911,0.,.837):
        hanging(m,rng,1.426,3.568,RED)
    notices(m,rng,13.904,34.966,2.449,-pi/2)
    for i,x in enumerate((7.311,8.869,10.318)):
        with place(m,x,35.631,.826,.16*i-.251):
            if i==1:
                gaol.scrolls(m,4,818)
                continue
            for j in range(3):
                m.tablet(0,0,j*.119,.826,.542,.129,(gaol.SACK,FIR,gaol.RAG)[j],.046)
            for s in SIDES:
                m.loft([[(s*.237+u,v,h) for v,h in
                         ((-.285,.004),(-.285,.325),(-.238,.375),(.216,.375),(.274,.319),
                          (.274,.01),(.253,.01),(.253,.319),(.213,.361),(-.238,.361),(-.267,.322),(-.267,.004))]
                        for u in (-.026,.026)],gaol.LEATHER[3])
                m.tablet(s*.237,-.289,.183,.093,.026,.091,BRONZE,.009)
    drape(m,rng,10.871,29.851,.879,.767,.672,gaol.SACK,FIR,lap=.422)
    with place(m,10.418,30.437,.883,-.41):feast.dish(m,feast.GLAZE,feast.BLUE)
    with place(m,10.467,30.468,.921,.7):feast.wedge(m,.715)
    for i in range(4):
        with place(m,9.441+.197*sin(i*4),30.017+.121*cos(i*4),.88,.72*i):
            m.tablet(0,0,0,.047,.047,.047,gaol.CHALK,.006)
            for j in range(i+1):
                m.turn(.012*(1-2*(j%2)),.012*(1-2*(j//2)),.045,[(0,.004),(.003,.004)],gaol.INK,7)
    for i in range(9):
        m.turn(7.493+rng.uniform(-.211,.279),30.101+rng.uniform(-.176,.029),.879,
               [(0,.032),(.009,.034),(.012,.029)],COPPER,10)
    with place(m,9.969,29.517,.529,.19):gaol.warrant(m)
    gaol.wet_patch(m,10.794,29.208,.012,.402,.218,rng)
    gaol.fall(m,10.937,29.187,.441,.335,17,rng,(feast.SLIP,gaol.CLAY))
    with place(m,6.389,30.373,0.,.134,1.23):gaol.slop_pail(m)


def build():
    kit={}
    for i,(suffix,author,west) in enumerate((
            ("HouseholdWest",ranges,True),("HouseholdEast",ranges,False),
            ("BakeHouse",bake,True),("Kitchen",kitchen,True),("Buttery",buttery,True),
            ("Constable",watch,False),("Council",council,False),("Accounts",accounts,False))):
        m=Carving()
        name="Vale"+suffix
        rng=Random(7193+31*i)
        if author is ranges:author(m,rng,not west)
        else:author(m,rng)
        if west:m.p[:]=[(x,-y,z) for x,y,z in m.p]
        kit[name]=[m.finish(name)]
    return kit
