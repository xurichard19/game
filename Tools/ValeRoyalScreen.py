"""The crowned rose at the head of the new audience hall and the gate screen.

Both stand in the hall coordinate frame. The coloured panels are backlit
glass in a closed oak case against the north wall, below the high bridge.
"""
from math import cos, sin, pi, tau
from random import Random

from Keep import Carving, circle
from KeepCloth import sampler, settle
from ValeCathedral import place, hood, relief
from ValeAudience import glass, BLUE, LEAD, RUBY, AUREOLE, CLOUD, FOG, SLATE
from ValeSeat import (sun, stud, foliage, finial, scroll, GOLD, GILT, BRONZE,
                      EBONY, ROOT, OAK, SILK, VELVET, CORD, THREAD, GARNET)
from ValeRites import candle, MARBLE, IVORY, PORPHYRY


def rose(m):
    """Twelve cusped lights around the black sun. Each piece of coloured
    glass has its own bevel of daylight between the soldered lead cames."""
    rng=Random(839)
    def tessera(outline,dye,x):
        relief(m,outline,[x+.014,x],dye)

    def disk(y,z,r,dye,x,n=20):
        tessera([(y+r*cos(a),z+r*sin(a)) for a in circle(n)],dye,x)

    disk(0,0,2.953,LEAD,0.,84)
    for i,a in enumerate(circle(12)):
        def p(r,t):
            return (r*cos(a+t),r*sin(a+t))

        # Narrow red and amber border quarries sit under the stone rebate.
        for row,(r,s,count) in enumerate(((.96,1.16,4),(1.19,1.54,4),
                                         (1.567,1.956,6),(1.98,2.342,6),
                                         (2.36,2.62,6),(2.643,2.837,8))):
            for j in range(count):
                u=(j/count-.5)*pi/6+.008
                v=((j+1)/count-.5)*pi/6-.008
                col=rng.choice((*FOG,CLOUD,BLUE))
                if j==0 or j==count-1:
                    col=RUBY if i%2 else BLUE
                if row==0 or row==5:
                    col=(RUBY,BLUE,AUREOLE,SLATE)[(j+i)%4]
                tessera([p(r,u),p(s,u),p(s,v),p(r,v)],col,-.026)

        # Separate the radial lights with paired mouldings and a boss.
        for angle,r,mat,x in ((pi/12,.053,IVORY,-.057),
                              (pi/12,.017,GOLD,-.108),(-pi/12+.047,.013,LEAD,-.043)):
            m.tube([(x,*p(u,angle)) for u in (.91,2.854)],r,mat,8)
        u,v=p(2.65,pi/12)
        stud(m,-.112,u,v,.084,GOLD)
        stud(m,-.16,u,v,.044,GARNET)
        # The leading of each leaf returns in a trefoil at the point.
        contour=[(1.018,0.),(1.31,-.099),(1.904,-.182),(2.159,-.183),
                 (2.331,-.154),(2.407,-.086),(2.342,-.071),
                 (2.498,-.053),(2.563,0.)]
        leaf=contour+[(r,-t) for r,t in contour[-2:0:-1]]
        for x,r,mat in ((-.054,.041,LEAD),(-.093,.016,GILT)):
            m.tube([(x,*p(u,v)) for u,v in leaf],r,mat,6,True)
        tessera([p(1.159,0.),p(1.537,.083),p(1.779,0.),p(1.537,-.083)],
                AUREOLE if i%2 else RUBY,-.068)
        u,v=p(2.102,0.)
        disk(u,v,.283,LEAD,-.052)
        disk(u,v,.254,BLUE if i%2 else RUBY,-.069)
        m.rosette(-.086,u,v,.211,4,GILT,.083,32)
        disk(u,v,.088,AUREOLE,-.103,10)
    for x,r,w,mat in ((-.072,.876,.097,IVORY),(-.153,.89,.034,GOLD),
                      (-.059,2.853,.036,BRONZE),(-.064,2.986,.116,MARBLE),
                      (-.189,2.955,.051,GILT),(-.133,3.144,.088,EBONY),
                      (-.183,3.229,.035,GOLD)):
        m.rosette(x,0,0,r,0,mat,w/r,96 if r>1. else 48)
    disk(0,0,.823,'57_60_76_98',-.085,42)
    with place(m,-.118,0,-.144,scale=.827):
        sun(m)
    for i,a in enumerate(circle(48)):
        stud(m,-.213,3.161*cos(a),3.161*sin(a),.042 if i%2 else .068,GOLD)


def hanging(m,s):
    """Velvet pulled up by the cord. Keep the brocade border on the same
    pleats as the fabric, even through the pinched waist of the tieback."""
    # The ring line and the gathered waist carry the weight independently.
    # Put a row through the centre of the braided tie and a vertex at each
    # keeper. Release the intervening fabric and the entire lower skirt.
    nu,nt,tie=48,38,14
    def cut(i,j):
        u,t=i/nu,j/nt
        pull=abs(t-tie/nt)
        width=.383+2.062*pull**.73
        draw=1.-(1.-min(1.,pull*4.))**2
        fall=draw*(1.-(1.-min(1.,(1.-t)*5.))**2)
        fold=8.*pi*u+(.72*sin(4.17*u+5.14*t)+.31*sin(9.7*t+s)+.2*s)*fall
        pleat=(.082+.098*pull)*(sin(fold)+.27*fall*sin(2.*fold+.36))
        x=46.401-.111*(1.-draw)+pleat-fall*(.177*sin(pi*t)**2+.058*sin(5.48*t+s))
        y=4.836-u*width+.093*fall*sin(t*8.-2.*u+s)
        if j<=tie:
            h=j/tie
            z=.218+2.684*h+(1.-h)**2*(.068*cos(fold)+.032*sin(2.*fold)+.23*u)
        else:
            h=(j-tie)/(nt-tie)
            z=2.902+4.568*h-.053*h**5*sin(pi*8.*u)**2
        return x,s*y,z+.202*(y-4.636)*(1.-draw)
    grid=[[cut(i,j) for i in range(nu+1)] for j in range(nt+1)]
    pins=[[j==tie or (j==nt and i%6==0) for i in range(nu+1)] for j in range(nt+1)]
    grid=settle(grid,pins,floor=.111,slack=.008,drop=.092,wind=(-.86,.19*s,0.))
    # Ease the short bends along the warp at the bound waist. Preserve
    # the crease across the tie and the separate pleats in each row.
    for _ in range(2):
        eased=grid.copy()
        for j in range(tie-6,tie+10):
            if j!=tie:
                eased[j]=[tuple(.25*(a+2.*b+c) for a,b,c in zip(low,here,high))
                          for low,here,high in zip(grid[j-1],grid[j],grid[j+1])]
        grid=eased
    curve=sampler(grid)
    # A closed return maintains the shadow face behind each fold.
    layers=[]
    for side in range(2):
        start=len(m.p)
        layers.append(start)
        for j in range(nt+1):
            for i in range(nu+1):
                x,y,z=grid[j][i]
                m.p.append((x+.021*side,y,z))
                k=len(m.p)-1
                if i and j:
                    mat=THREAD if i in (2,44,46) or j==2 else SILK if i>44 or j<3 else VELVET
                    m.face([k-1,k,k-nu-1,k-nu-2],mat)
    for edge in ([i for i in range(nu+1)], [j*(nu+1) for j in range(nt+1)],
                 [nt*(nu+1)+i for i in range(nu+1)], [(j+1)*(nu+1)-1 for j in range(nt+1)]):
        for i,j in zip(edge,edge[1:]):
            a,b=layers
            m.face([a+i,a+j,b+j,b+i],SILK)
    for u in (0.,1.):
        m.tube([curve(u,j/nt) for j in range(nt+1)],.021,CORD,6)
    for i in range(36):
        x,y,z=curve((i+.5)/36.,0.)
        m.turn(x,y,z-.088,[(0.,.022),(.064,.009),(.082,.019),(.102,.014)],THREAD,6)
    for d in (0.,.041,.081):
        m.tube([(46.29+.206*cos(a),s*(4.636+.312*sin(a)),2.865+d+.072*sin(a))
                for a in circle(28)],.024,GOLD if d==.041 else CORD,7,True,axis=(0,0,1))
    for i in range(2):
        y=s*(4.273+.091*i)
        x=46.106+.049*i
        z=2.283-.165*i
        scroll(m,[(46.16,4.51*s,2.85),(x-.05,y,2.739),(x,y,z)],
               CORD,[.021,.03,.024])
        m.turn(x,y,z-.288,[(0.,.093),(.184,.052),(.224,.031),
                            (.257,.056),(.301,.032)],THREAD,14,.24)
        m.turn(x,y,z-.082,[(0.,.052),(.027,.054),(.034,.044)],GOLD,12)
    # The inward ring must still bear on the rod when the fabric is open.
    m.tube([(46.413,s*y,7.688) for y in (2.79,2.821,2.865,2.907,4.939,4.978)],
           [.04,.089,.089,.058,.058,.076],BRONZE,12)
    for y,r in ((2.874,.078),(4.915,.059)):
        m.tube([(x,s*y,7.688) for x in (46.413,46.521,47.149)],
               [r,.043,.06],BRONZE,8,axis=(0,1,0))
        stud(m,46.354,s*y,7.688,.85*r,GOLD)
    for i in range(9):
        x,y,z=grid[nt][6*i]
        m.tube([(46.411+.113*cos(a),y,7.64+.133*sin(a)) for a in circle(12)],
               .019,GOLD,6,True,axis=(0,1,0))
        m.tablet(x+.01,y,z-.071,.062,.062,.127,SILK,.013)
        stud(m,x-.02,y,z-.036,.016,GOLD)


def pricket(m,rng):
    """A dark barley-twist stem with six cast branches above a marble foot."""
    m.turn(0,0,0.,[(0.,.409),(.044,.432),(.082,.418),(.129,.302),
                   (.233,.244),(.256,.212)],PORPHYRY,12)
    m.turn(0,0,.217,[(0.,.259),(.047,.265),(.119,.179),(.192,.167),
                     (.242,.227),(.305,.222),(.377,.115),(.423,.156),
                     (.497,.101),(1.224,.085),(1.321,.182),(1.39,.148),
                     (1.427,.091),(1.864,.044)],BRONZE,16,.129)
    for z,r in ((.079,.415),(.26,.267),(.453,.239),(.615,.156),(1.447,.123),
                (1.58,.193),(1.802,.099),(1.964,.094)):
        m.turn(0,0,z,[(0.,r-.026),(.022,r),(.046,r-.018)],GOLD,16)
    for i in range(3):
        m.tube([(.092*cos(a+i*tau/3),.092*sin(a+i*tau/3),.689+.75*j/23)
                for j,a in enumerate(circle(24))],.013,GILT,6,axis=(0,0,1))
    def taper(x,y,z,r,h):
        m.turn(x,y,z-.124,[(0.,.049),(.046,.065),(.094,.128),
                            (.129,.142),(.15,.131),(.139,.114)],GOLD,12)
        m.turn(x,y,z-.006,[(0.,.078),(.071,.087),(.089,.094)],BRONZE,10)
        candle(m,x,y,z+.055,r,h,rng,melted=True)
    for i,a in enumerate(circle(6)):
        with place(m,0,0,angle=a):
            z=1.728+.115*(i%2)
            scroll(m,[(0,.075,1.258),(0,.197,1.207),(0,.357,1.279),
                      (0,.428,1.441),(0,.405,z-.089)],GOLD,
                   [.061,.039,.037,.036,.056])
            scroll(m,[(0,.353,1.271),(0,.262,1.42),(0,.183,1.399),
                      (0,.175,1.352),(0,.224,1.34)],BRONZE,[.022,.025,.021,.024,.009])
            taper(0,.405,z,.057,rng.uniform(.213,.414))
    taper(0,0,2.144,.079,.442)


def reredos(m):
    rng=Random(77820)
    m.tablet(47.6,0,0,.56,9.86,7.856,EBONY,.041)
    # Deep stone rebates cast shadows across the outermost glass.
    with place(m,47.25,0,4.499):
        rose(m)
    for z,depth,h,mat in ((0.,.69,.31,MARBLE),(.254,.767,.076,PORPHYRY),
                          (.324,.709,.109,IVORY),(.418,.672,.049,BRONZE),
                          (1.064,.688,.138,OAK),(1.192,.742,.059,GILT),
                          (7.764,.712,.119,ROOT)):
        m.tablet(47.195,0,z,depth,9.944,h,mat,.017)
    for i in range(-7,8):
        y=.622*i
        m.tablet(47.186,y,.466,.514,.604,.628,OAK,.028)
        m.tablet(46.925,y,.518,.064,.474,.491,ROOT,.017)
        m.rosette(46.882,y,.763,.186,4,BRONZE,.136)
        stud(m,46.856,y,.763,.039,GOLD)
    for s in (-1,1):
        with place(m,47.226,3.795*s,angle=pi):
            glass(m,0.,1.293,5.87,.452,1.478,354,2)
            hood(m,.189,.546,1.62,5.848,.074,IVORY,14,1.264)
            hood(m,.231,.489,1.554,5.866,.023,GOLD,14,1.275)
        for y in (3.211,4.409):
            m.turn(46.946,s*y,1.25,[(0.,.157),(.13,.184),(.251,.107),
                                    (4.344,.093),(4.461,.154),(4.556,.188),
                                    (4.664,.144),(5.88,.102)],MARBLE,12,.159)
            for z in (1.436,2.414,5.624,5.792,6.97):
                m.turn(46.946,s*y,z,[(0.,.127),(.029,.159),(.077,.139)],GOLD,10)
            finial(m,46.946,s*y,7.021,.756)
        # Raised blind tracery fills the spandrels outside the roundel.
        for z in (1.61,6.562):
            for i in range(4):
                foliage(m,47.303,s*(1.942+i*.326),z,s*.85,.468)
        hanging(m,s)
        with place(m,44.,2.64*s,.85):
            pricket(m,rng)


def gate_screen(m):
    """Five blind arches conceal the turn into the prison stair. Both faces
    carry the same joinery. The heraldry faces the arriving procession."""
    with place(m,2.75,-9.,angle=pi/2):
        for i in range(-10,11):
            m.tablet(0,i*.192,.124,.119,.193,3.54,ROOT if i%2 else EBONY,.008)
        for z,w,h,dye in ((0.,.324,.213,ROOT),(.189,.337,.072,OAK),
                          (.279,.251,.023,GOLD),(.327,.197,.066,EBONY),
                          (1.013,.212,.112,OAK),(1.088,.217,.029,GOLD),
                          (3.462,.214,.17,OAK),(3.625,.309,.079,EBONY),
                          (3.702,.314,.028,BRONZE),(3.735,.35,.061,OAK)):
            m.tablet(0,0,z,w,4.166,h,dye,.014)
        for i in range(-2,4):
            y=(i-.5)*.774
            m.tablet(0,y,.027,.214,.108,3.659,OAK,.013)
            finial(m,0.,y,3.773,.671 if i in (-2,3) else .448)
        for side in (-1,1):
            with place(m,0,0,angle=pi if side==1 else 0.):
                for i in range(-2,3):
                    with place(m,0,i*.774):
                        m.tablet(-.062,0,.452,.055,.558,.482,OAK,.018)
                        m.rosette(-.094,0,.691,.175,4,BRONZE,.124)
                        stud(m,-.128,0,.691,.053,GOLD)
                        hood(m,-.096,.326,.714,2.697,.046,OAK,13,1.064)
                        hood(m,-.134,.312,.723,2.694,.013,BRONZE,13,1.077)
                        for k in (-1,1):
                            with place(m,0,.144*k):
                                hood(m,-.093,.131,.327,2.473,.021,BRONZE,8,1.127)
                        m.rosette(-.108,0.,2.954,.139,4,GOLD,.12)
                        if i or side<0:
                            for j in (-1,0,1):
                                m.turn(-.087,.159*j,1.138,[(0.,.036),(.046,.055),
                                        (.111,.032),(1.182,.032),(1.276,.057),
                                        (1.311,.031)],OAK,8,.142)
                if side==1:
                    m.loft([[(x,.658*cos(a),2.01+.658*sin(a)) for a in circle(32)]
                            for x in (-.104,-.141)],EBONY)
                    m.rosette(-.141,0.,2.01,.645,0,GOLD,.036,48)
                    with place(m,-.145,0.,1.915,scale=.547):
                        sun(m)


def build():
    models={}
    for name,author in (('ValeRoyalScreen',reredos),('ValePorterScreen',gate_screen)):
        m=Carving()
        author(m)
        models[name]=[m.finish(name)]
    return models
