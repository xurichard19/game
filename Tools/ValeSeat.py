"""The black sun of the Keep. Dimensions in metres, court viewed along +X.

The dais uses hall coordinates, the chair has its own foot origin. The two
faces of the standard share a shape so each side can use a half-turn copy.
"""
from bisect import bisect_right
from math import cos, sin, pi, tau, sqrt, exp
from random import Random

from Keep import Carving, circle, pointed
from KeepCloth import sampler, settle
from ValeCathedral import place, relief, hood
from ValeProcession import strip


EBONY = "33_53_35_31"
OAK = "33_77_48_34"
ROOT = "33_44_31_28"
IRON = "34_48_48_51"
BRONZE = "59_129_88_49"
GOLD = "59_198_147_76"
GILT = "59_229_188_112"
JET = "58_38_36_42"
GARNET = "68_147_17_28"
PURPLE = "56_65_23_32"
PILE = "56_111_28_35"
VELVET = "67_112_18_32"
SILK = "67_94_15_29"
THREAD = "66_195_149_88"
WEFT = "66_134_84_54"
CORD = "66_138_87_43"
HIDE = "64_73_41_31"


def stud(m,x,y,z,r,dye=GOLD):
    """Domed clench nail or oval cabochon viewed from -X."""
    m.loft([[(x-q*r,y+w*r*cos(a),z+w*r*sin(a)) for a in circle(9)]
            for q,w in ((-.36,.87),(.09,1.),(.44,.79),(.61,.29))],dye)


def cable(m,x,y,z,r,n,dye):
    """Cross-turned bead and reel moulding around a circular mount."""
    def strand(a):
        return (x+.006*cos(n*a),y+(r+.009*sin(n*a))*cos(a),z+(r+.009*sin(n*a))*sin(a))
    m.tube([strand(a) for a in circle(n*5)],.009,dye,5,True)


def scroll(m,path,mat,width,sides=7,axis=(1.,0.,0.),steps=3):
    """A carved return with continuously varying section through the bend."""
    rail=[]
    sizes=[]
    for i in range(len(path)-1):
        a,b,c,d=path[max(0,i-1)],path[i],path[i+1],path[min(i+2,len(path)-1)]
        for j in range(steps):
            t=j/steps
            rail.append(tuple(p+.5*t*(q-u+t*(2*u-5*p+4*q-v+t*(3*(p-q)+v-u)))
                              for u,p,q,v in zip(a,b,c,d)))
            sizes.append(width[i]*(1.-t)+width[i+1]*t)
    m.tube(rail+[path[-1]],sizes+[width[-1]],mat,sides,axis=axis)


def sun(m, cloth=False, pleated=False):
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
            if pleated and abs(cos(a))*tip>.61:
                # Sew narrow sections across the side pleats. One long
                # triangle can pass behind the velvet at the outer ray.
                stem=[]
                for step in range(10):
                    t=step/9
                    r=.28+(tip-.28)*t
                    w=s*(.002+.054*max(0.,min((r-.28)/.1,(tip-r)/(tip-.38))))
                    stem.append([(x,*polar(r,d)) for x,d in
                                 ((0.,0.),(-.044+.019*t,0.),(-.021,w),(0.,w))])
                m.loft(stem,gold if s==1 else old)
                continue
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

    if not cloth:
        # Engraved face, jewel settings, corroded bezels and a rope-work rim.
        cable(m,-.076,0.,0.,.266,21,BRONZE)
        m.rosette(-.054,0.,0.,.359,0,BRONZE,.026,40)
        for i,a in enumerate(circle(16)):
            stud(m,-.056,.197*cos(a),.197*sin(a),.018 if i%4 else .029,
                 GOLD if i%4 else GARNET)
        for i in range(-2,3):
            y=i*.135
            m.tube([(-.041,i*.135,.747),(-.063,i*.216,(1.12,.927,1.021)[abs(i)])],
                   [.013,.019],BRONZE,6)
            stud(m,-.042,i*.219,(1.123,.921,1.024)[abs(i)],.033,GOLD)
        for z in (.664,.778):
            m.tube([(-.05,-.335,z),(-.05,.335,z)],.013,GILT,8)
        stud(m,-.069,0.,0.,.067,GARNET)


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

    # Each stave follows the outline of the shield, cut short of the rolled
    # bronze trim and rubbed down along its exposed edges. A dark seam is
    # visible between the staves beneath the badge.
    for j in range(-3,4):
        y=j*.178
        def bounds(t):
            l=abs(t)
            return max(-1.025+.776*l,-1.212+1.21*l,-2.492+3.65*l),.882+.14*l
        a,b=y-.087,y+.087
        al,ah=bounds(a)
        bl,bh=bounds(b)
        m.loft([[(x,a+trim,al),(x,b-trim,bl),(x,b-trim,bh),(x,a+trim,ah)]
                for x,trim in ((-.113,0.),(-.14,0.),(-.145,.006))],OAK if j%2 else EBONY)
    for s in (-1.,1.):
        for y,z in ((.634,.39),(.346,-.722)):
            foliage(m,-.149,s*y,z,-s,.263 if y>.45 else .279)
        for y,z in ((.675,.742),(.682,.318),(.681,-.085),(.565,-.475),
                    (.346,-.729),(.197,.926)):
            stud(m,-.161,s*y,z,.019,BRONZE)
        m.rosette(-.145,s*.578,.825,.058,4,GOLD,.169,16)
        stud(m,-.148,s*.578,.825,.031,GARNET)
    with place(m,-.143,0.,-.09,scale=.77):
        sun(m)


def finial(m,x,y,z,scale):
    """Crocketed pinions of the carved screen."""
    with place(m,x,y,z,scale=scale):
        m.turn(0,0,0.,[(0.,.149),(.091,.168),(.129,.19),(.174,.185),
                        (.198,.143),(.668,.071),(.845,.016)],EBONY,12,.17)
        m.turn(0,0,.124,[(0.,.181),(.018,.197),(.041,.19)],GOLD,16)
        m.turn(0,0,.039,[(0.,.163),(.02,.171),(.053,.165)],BRONZE,16)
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
        t=.14+j*.1+.018*sin(5.92*j+width*2.)
        u,v,h=point(t)
        side=width*(1. if j%2 else -.94)
        length=height*(.174-.065*t)
        scroll(m,[(u,v+side*b,h+length*c) for b,c in ((0.,0.),(.146,.17),(.242,.471),
                                                     (.284,.812),(.37,1.))],
               BRONZE if j%2 else IRON,[.077-.044*t,.068-.031*t,.047,.023,.003],8,steps=2)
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
        m.tablet(.771,y,.304,.226,.211,h,ROOT if j%2 else EBONY,.012)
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
    hood(m,.428,.982,3.227,4.021,.132,ROOT,18,2.71)
    hood(m,.321,.928,3.219,3.961,.043,GOLD,18,3.2)
    hood(m,.423,.819,2.655,3.985,.054,BRONZE,17,2.83)
    m.tube([(.624,0.,3.38),(.624,0.,7.313)],[.133,.075],EBONY,9)
    finial(m,.526,0.,7.148,1.262)
    for s in (-1,1):
        for i in range(6):
            y,z=pointed(1.,3.218,(i+.57)/7)
            scroll(m,[(.396,s*(y+b),4.058+z+c) for b,c in
                    ((0.,0.),(.142,.019),(.221,.127),(.178,.341))],
                   GOLD,[.064,.093,.065,.007],7,steps=2)
    # Through-bolts carry both the disc and the upper crown.
    for z,r in ((4.186,.149),(4.934,.049)):
        m.tube([(.211,0.,z),(.924,0.,z)],[r,.79*r],BRONZE,8,axis=(0,1,0))
    with place(m,.218,0.,4.186,scale=1.035):
        sun(m)


def foliage(m,x,y,z,s,r):
    """Paired folded leaves carved into a turning spray at a rail joint."""
    with place(m,x,y,z,scale=r):
        scroll(m,[(0.,s*u,v) for u,v in [(0.,0.),(.41,.41),(.5,.83),(.253,.94),
                                            (.186,.741),(.298,.681)]],
               BRONZE,[.067,.046,.041,.05,.084,.006])
        for off,flank,scale in [(.153,-1.,.62),(.264,1.,.51),(.397,-1.,.42)]:
            rings=[]
            for h,w,d in ((0.,.03,0.),(.24,.091,.114),(.57,.112,.207),
                          (.88,.072,.311),(1.,.011,.225)):
                u=s*(off+flank*d*scale)
                v=off+h*scale
                rings.append([(dx,u+du*w,v) for dx,du in
                              ((-.066,0.),(-.004,.97),(.039,0.),(-.004,-.97))])
            m.loft(rings,GOLD if flank<0. else BRONZE)


def braid(m):
    """Pierced foliage over a black leather field and heavy oak ogee."""
    m.tablet(.54,0.,2.04,.314,1.062,2.562,OAK,.036)
    m.tablet(.341,0.,2.039,.126,.98,2.43,HIDE,.044)
    # Recessed tongue behind the upper sun joins the central beam at its foot.
    m.turn(.531,0.,3.217,[(0.,.143),(.062,.177),(.139,.139),(.212,.133),
                         (.246,.174),(.284,.151),(.427,.117)],EBONY,16)
    m.turn(.562,0.,3.445,[(0.,.169),(.024,.175),(.065,.16)],GOLD,16)
    for s in (-1,1):
        # Foliate spandrels course around the back cushion.
        for i,(y,z,r) in enumerate(((.536,2.43,.373),(.382,2.766,.509),
                                     (.056,2.961,.478),(.38,3.357,.282))):
            foliage(m,.257,s*y,z,s*(-1 if i==3 else 1),r)
        # Drive the clench nails through the raised fillet. The same arc
        # is used for the timber and metal mouldings below.
        for i in range(12):
            y,z=pointed(.576,.911,(i+.5)/12)
            stud(m,-.031,s*y,2.033+z,.015,GOLD if i%3 else GILT)
        for i in range(10):
            stud(m,-.031,.576*s,1.085+.099*i,.016,GOLD)
        for i in range(6):
            y,z=pointed(.99,3.227,(i+.5)/6)
            foliage(m,.337,s*(y+.014),4.021+z,s,.218 if i<4 else .137)
    cable(m,.029,0.,2.297,.173,17,BRONZE)
    m.tube([(.084,0.,2.297),(.001,0.,2.297),(-.018,0.,2.297)],
           [.086,.096,.08],BRONZE,14,axis=(0,1,0))
    # A low, uneven rose cut under six turned-over claws. An oxidised
    # seat separates the lip of the mount from the edge of the garnet.
    m.loft([[(x,r*cos(t+off),2.297+r*sin(t+off)) for t in circle(12)]
            for x,r,off in ((.002,.063,0.),(-.02,.077,0.),(-.033,.071,.068),
                            (-.051,.048,.274),(-.061,.026,.39))],GARNET)
    m.rosette(-.015,0.,2.297,.081,0,IRON,.136,32)
    m.rosette(-.021,0.,2.297,.086,0,GOLD,.076,32)
    for i,t in enumerate(circle(6)):
        m.tube([(x,r*cos(t),2.297+r*sin(t)) for x,r in
                ((-.008,.086),(-.029,.081),(-.043,.067),(-.044,.059))],
               [.008,.009,.007,.004],GILT if i%2 else GOLD,7,axis=(0,-sin(t),cos(t)))
    m.tablet(-.538,0.,.169,.041,.854,.203,ROOT,.024)
    for z in (.167,.369):
        m.tablet(-.56,0.,z-.012,.033,.926,.029,BRONZE,.005)
    for i in range(-2,3):
        m.rosette(-.565,.171*i,.271,.081,4,GOLD,.129,24)
        stud(m,-.566,.171*i,.271,.031,BRONZE)
    for i in range(-5,6):
        stud(m,-.594,.082*i,.458,.013,GOLD)


def upholstery(m):
    """One continuous padded velvet back. The deep pleats between the
    diamonds soften towards the perimeter where the tacks hold the pile."""
    m.tablet(.23,0.,.554,.191,1.025,1.456,HIDE,.04)
    m.tablet(.18,0.,.531,.08,.997,1.461,SILK,.036)
    m.tablet(.061,0.,1.995,.097,.961,.066,SILK,.017)
    m.tube([(.023,-.476,2.01),(.023,.476,2.01)],.015,CORD,8)
    def quilt(y,z):
        u,v=y/.231,(z-.653)/.262
        # Allow a little slack between tacks while keeping their centres fixed.
        u+=.038*sin(pi*v)*sin(12.*y+3.1*z)
        v+=.036*sin(pi*u)*cos(8.*z-3.*y)
        a=sin(pi*(u+v)/2.)
        b=sin(pi*(u-v)/2.)
        e=1.-min(1.,(.51-abs(y))/.054,(1.991-z)/.06,(z-.582)/.07)
        # The straight folds lead towards the buttons. The small draw of
        # fabric around each button is broken by fine fan-shaped wrinkles.
        tension=exp(-6.6*(a*a+b*b))
        gather=sin(46.*a+17.*b)*sin(34.*b-11.*a)*tension
        seam=exp(-32.*a*a)+exp(-38.*b*b)
        return .042+.077*tension+.008*gather+.013*seam-.031*abs(a*b)**.67+.041*e

    nu,nv=72,99
    first=len(m.p)
    for j in range(nv+1):
        z=.582+1.409*j/nv
        for i in range(nu+1):
            y=1.02*i/nu-.51
            m.p.append((quilt(y,z),y,z))
            if i and j:
                k=len(m.p)-1
                m.face((k,k-nu-1,k-nu-2,k-1),VELVET)
    for j in range(6):
        for i in range(-2,3):
            if (i+j)%2: continue
            y,z=.231*i,.653+.262*j
            x=quilt(y,z)
            m.tube([(.141,y,z),(.052,y,z)],[.022,.016],BRONZE,7,axis=(0,1,0))
            m.rosette(.057,y,z,.024,6,BRONZE,.185,18)
            stud(m,min(.058,x-.021),y,z,.023,GOLD)
    for s in (-1,1):
        m.tube([(.038,s*.509,.588),(.049,s*.509,1.988)],.021,SILK,9)
        m.tube([(.029,s*.492,.588),(.032,s*.492,1.988)],.008,CORD,6)
    # A wool-stuffed squab with piping, tucked corners and a shallow
    # compression in the middle where the lord sits. The two welts are
    # bound through the folds of the leather boxing.
    def shape(t,z,scale):
        def rounded(c):
            return (1 if c>0 else -1)*abs(c)**.29
        u,v=rounded(cos(t)),rounded(sin(t))
        draw=.011*cos(13*t+.81)+.009*sin(9*t)
        scale*=1.+draw*(1.-.8*min(abs(u),abs(v)))
        sag=1.-scale
        return (-.142+.424*u*scale,.51*v*scale,
                z-.027*sag**2+draw*.21*(1.-sag))
    angles=circle(48)
    m.loft([[shape(t,z,r) for t in angles] for z,r in
            ((.52,.88),(.544,.987),(.588,1.),(.631,.986),(.661,.9),(.67,.68),
             (.666,.43),(.665,.16))],VELVET)
    for h,r,c in ((.556,.999,HIDE),(.626,.995,SILK),(.641,.97,CORD)):
        m.tube([shape(t,h,r) for t in angles],.009,c,6,True,axis=(0,0,1))
    # Close the top and bottom tuck. The lower length disappears behind
    # the squab but needs to be present viewed at an angle.
    for row in [first,first+nv*(nu+1)]:
        rail=[m.p[row+i] for i in range(nu+1)]
        m.loft([[(x,y,z),(x,y,z+.011),(.185,y,z+.011),(.185,y,z)] for x,y,z in rail],SILK)


def chair_arm(m,side):
    """Hand-worn end scroll with a beaten bronze ferrule and a recessed jewel."""
    y=side*.599
    m.tablet(-.123,y,.513,.753,.124,.423,ROOT,.028)
    with place(m,-.155,y,.72,angle=-side*pi*.5):
        # Display the bossed, pierced quatrefoils on the outside edge.
        for i in (-1,0,1):
            m.rosette(-.064,.142*i,0.,.067,4,GOLD,.163,20)
            stud(m,-.065,.142*i,0.,.027,BRONZE)
    for x in (-.464,.307):
        m.turn(x,y,.019,[(0,.124),(.059,.137),(.112,.127),(.181,.088),
                         (.301,.082),(.377,.109),(.438,.093),(.512,.082),
                         (.553,.114),(.607,.084),(.797,.076),(.854,.116),
                         (.918,.123),(.973,.108)],OAK,16,.14)
        for z in (.114,.412,.562,.895):
            m.turn(x,y,z,[(0.,.104),(.018,.118),(.035,.124),(.052,.11),
                           (.058,.102)],GOLD if z in (.114,.895) else BRONZE,16)
    path=[(.37,y,1.18),(.233,y,1.117),(.108,y,1.072),(-.19,y,1.025),
          (-.341,y,1.042),(-.434,y,1.093),(-.557,y,1.081),(-.593,y,.983),
          (-.55,y,.908),(-.476,y,.921),(-.437,y,.96),(-.482,y,1.)]
    widths=[.127,.121,.093,.082,.096,.121,.117,.094,.079,.056,.039,.022]
    scroll(m,path,OAK,widths,14,(0,1,0.),4)
    scroll(m,[(x,y+side*(w-.005),z) for (x,_,z),w in zip(path,widths)],
           BRONZE,[.021]*8+[.018,.015,.012,.009],7,(0,1,0.))
    # Tooled leather grip between beaten bronze caps.
    m.tube([(x,y,z) for x,z in ((-.295,1.036),(-.24,1.029),(-.114,1.038),
                                 (.003,1.056),(.107,1.074))],
           [.093,.098,.094,.099,.106],HIDE,16,axis=(0,1,0))
    for x,z,r in [(-.292,1.036,.101),(.097,1.072,.109)]:
        m.tube([(x+u,y,z+.15*u) for u in [-.013,-.008,.008,.013]],
               [r-.01,r,r,r-.01],GOLD,16,axis=(0,1,0))
    with place(m,-.491,y+.115*side,1.035,angle=-side*pi*.5):
        m.tube([(.027,0.,0.),(-.017,0.,0.)],[.096,.086],BRONZE,16,axis=(0,1,0))
        m.rosette(-.026,0.,0.,.076,0,GOLD,.14,20)
        stud(m,-.02,0.,0.,.062,GARNET)
    # Pinions rise from shoulder posts, carried through to the armrests.
    m.turn(.176,y,1.083,[(0.,.122),(.079,.126),(.125,.096),(1.013,.082),
                          (1.042,.106),(1.16,.105),(1.222,.162),
                          (1.316,.187)],EBONY,16,.072)
    for level,radius in [(1.174,.116),(2.13,.112),(2.348,.189)]:
        m.turn(.176,y,level,[(0.,radius),(.017,radius+.016),(.05,radius+.013),
                              (.067,radius)],GOLD,14)
    finial(m,.176,y,2.377,1.404)


def throne(m):
    screen(m)
    # The cushion is lightly bowed, with quilted back and rows of hobnails
    # pressed into the handstitched binding.
    m.tablet(-.067,0.,.063,.932,1.311,.419,EBONY,.062)
    m.tablet(-.083,0.,.001,1.068,1.424,.099,ROOT,.025)
    m.tablet(-.082,0.,.431,1.022,1.455,.095,OAK,.023)
    m.tablet(-.082,0.,.417,1.028,1.459,.028,GOLD,.008)
    m.tablet(.321,0.,.567,.184,1.336,1.774,EBONY,.048)
    # Run the raised surround down to the seat rail. The outer margin
    # supports the bronze nail heads, visible from both arms of the chair.
    for s in [-1,1]:
        m.tablet(.136,.576*s,.541,.256,.154,1.497,EBONY,.024)
    hood(m,.078,.577,.945,2.017,.086,OAK,18,.587)
    upholstery(m)
    hood(m,.128,.574,.892,2.027,.091,EBONY,16,.578)
    hood(m,-.012,.576,.911,2.033,.019,GOLD,24,.578)
    hood(m,.016,.489,.757,2.018,.019,BRONZE,16,1.51)
    m.tube([(.053,0.,2.297),(.672,0.,2.297)],.216,EBONY,24,axis=(0.,1.,0.))
    for r,depth,mat,n in ((.218,.063,EBONY,0),(.195,.038,GOLD,0),
                          (.149,.04,GOLD,6),(.097,.042,GARNET,0)):
        m.rosette(depth,0.,2.297,r,n,mat,.138,32)
    for side in (-1,1):
        chair_arm(m,side)
    braid(m)


TREAD = ('58_124_118_112','58_119_117_118','58_142_138_132','58_137_129_117')


def tapestry(m, path,steps=0):
    """Weave a continuous border around the folds of each stair nose."""
    bands = [(-1.80,PURPLE),(-1.758,THREAD),(-1.733,PURPLE),(-1.713,WEFT),
             (-1.681,PURPLE),(-1.451,THREAD),(-1.404,PURPLE),(-1.37,WEFT),
             (-1.351,PILE),(-1.224,PILE),(-1.05,PILE),(-.841,PILE),
             (-.588,PILE),(-.329,PILE),(0.,PILE)]
    bands += [(-y,bands[i-1][1]) for i,(y,_) in reversed(list(enumerate(bands[:-1])))]
    start = len(m.p)
    n = len(bands)
    for i,(x,z) in enumerate(path):
        wave = sin(pi*i/(len(path)-1))**2
        for y,_ in bands:
            edge = (abs(y)/1.8)**7
            fold = .002*sin(9.*x+2.*y)+.0024*sin(23.*x+y)
            fray = .003*sin(4.*x+9.*y)+.0025*sin(37.*x+2.*y)
            m.p.append((x,y+wave*(fray+edge*.011*sin(21.*x+y)),
                        z+(.0012*sin(6.*x+1.57*y)+edge*(.004+fold))*wave))
        if i:
            for j,(_,dye) in enumerate(bands[:-1]):
                k = start + (i-1)*n + j
                m.face((k,k+n,k+n+1,k+1),dye)
    if steps:
        # The laid damask stays flat above the top riser. At each brass
        # rod it is trapped against the corner of the tread. Let the face
        # settle between the fixings, over the turned nose of the marble.
        end=steps*7+1
        grid=[m.p[start+i*n:start+(i+1)*n] for i in range(end)]
        pins=[[i%7==0 for _ in bands] for i in range(end)]
        floor=[[path[i][1]-(.004 if i%7 in (3,4) else .01) for _ in bands]
               for i in range(end)]
        folds=settle(grid,pins,floor=floor,slack=.012,drop=.011)
        m.p[start:start+end*n]=[point for row in folds for point in row]
    for j in (0,n-1):
        pts=[m.p[start+i*n+j] for i in range(len(path))]
        m.tube([(x,y,z-.005) for x,y,z in pts],.009,CORD,7,axis=(0.,1.,0.))


def tile(m,x,y,z,length,width,h,colour,rng,step):
    """Asymmetric wear on the noses of the marble blocks. Keep the back
    edges on the bed so dressing a corner cannot open a hole to the void."""
    l=.5*length
    w=.5*width
    depth=rng.uniform(.011,.023)
    chips=[0.]*7
    if rng.random()<.6:
        chips[rng.randrange(1,6)]=rng.uniform(.015,.048)
    edges=[(-l+.003,-w+.036),(-l+.03,-w),(l-.019,-w),(l,-w+.02),
           (l,w-.02),(l-.019,w),(-l+.03,w),(-l+.003,w-.036)]
    edges+=[(-l,w*(1.-j/4)) for j in range(1,8)]
    cross=[]
    for level,inset in [(0.,.013),(.014,0.),(h-.038,0.),(h-.009,.006),(h,depth)]:
        ring=[]
        for j,(px,py) in enumerate(edges):
            nick=chips[j-8] if j>=8 else 0.
            scuff=0.
            if level>h-.04 and px<-.067:
                nick=nick*(.13 if level<h-.018 else 1.)
                scuff=.18*nick+rng.uniform(.001,.008)
                # Darkening and wear follow the footpath beside the runner.
                if step and 1.91<abs(y+py)<2.89:
                    scuff+=.002
            else:
                nick=0.
            ring.append((x+px*(l-inset)/l+nick,y+py*(w-inset)/w,z+level-scuff))
        cross.append(ring)
    m.loft(cross,colour)


def stair_rod(m,x,z):
    """Brass rods sit in the crotch of the steps. Rosettes finish either side."""
    m.tube([(x,y,z) for y in (-1.901,1.901)],.016,BRONZE,10)
    for s in [-1.,1.]:
        m.tube([(x,y*s,z) for y in (1.791,1.823,1.838,1.893,1.919,1.95,1.976)],
               [.027,.039,.042,.029,.041,.042,.004],GOLD,10)
        m.tablet(x+.009,1.849*s,z-.032,.058,.057,.049,BRONZE,.007)


def dais(m):
    r = Random(79551)
    # Depth to the first tread 37 m, width 10 m, rise .17 m. Each step is
    # formed from three runs of dressed marble backed by rubble fill.
    m.tablet(42.12,0.,-.039,9.748,9.66,.18,'54_54_49_45')
    for level in range(5):
        x = 37.+.42*level
        z = .17*level
        y = 5.-.42*level
        m.tablet((x+47.)*.5+.041,0.,z-.018,47.-x-.123,2.*y-.174,.162,'54_68_63_60')
        count = round(2*y/1.32)
        for j in range(count):
            a,b = -y+2*y*j/count, -y+2*y*(j+1)/count
            tile(m,x+.211,(a+b)*.5,z-.015,.419,b-a-.004,.185,r.choice(TREAD),r,True)
            m.tablet(x-.002,(a+b)*.5,z+.089,.011,b-a-.015,.021,BRONZE,.003)
        for s in (-1,1):
            count = round((46.58-x)/1.04)
            length = (46.58-x)/count
            for j in range(count):
                px = x+.42+length*(j+.5)
                with place(m,px,s*(y-.209),z-.015,-s*pi*.5):
                    tile(m,0.,0.,0.,.419,length-.005,.185,r.choice(TREAD),r,False)
                m.tablet(px,s*y,z+.089,length-.012,.01,.021,BRONZE,.003)
        if level:
            stair_rod(m,x-.048,z+.034)
    # Dark figured marble. The inner field is framed by a brass fillet.
    for j in range(6):
        for i in range(8):
            m.tablet(39.1+.9875*(i+.5),5.8*((j+.5)/6-.5),.731,
                     .9815,.961,.119,r.choice(('58_91_83_77','58_94_89_81','58_79_76_73')),.012)
    for s in [-1,1]:
        m.tablet(43.05,2.784*s,.842,7.889,.051,.012,GOLD,.003)
        m.tablet(43.05,2.729*s,.842,7.889,.018,.012,BRONZE,.003)
        for j in range(14):
            x=39.381+j*.558
            strip(m,[(x+.251*cos(a),s*(2.514+.136*sin(a))) for a in circle(4)],
                  .026,.857,BRONZE,True)
            strip(m,[(x+.09*cos(a),s*(2.514+.089*sin(a))) for a in circle(4)],
                  .029,.857,GOLD,True)
    # The runner lies on the dressed stone. The mitres are turned over
    # the leading edge of each block with a slight roll of cloth.
    path = [(36.992,.015)]
    for i in range(5):
        x,h = 37.+.42*i,.17*i
        path += [(x-.015,h+.029),(x-.021,h+.143),(x-.013,h+.171),
                 (x+.013,h+.184),(x+.068,h+.186),(x+.25,h+.181),
                 (x+.386,h+.181)]
    path += [(39.1+.12*i,.864) for i in range(37)]
    tapestry(m,path,steps=5)
    for s in (-1,1):
        for j in range(11):
            v = 39.303+.39*j
            strip(m,[(v+.183*cos(a),s*(1.562+.091*sin(a))) for a in circle(4)],
                  .021,.874,WEFT,True)


def runner(m):
    """Six metres of faded damask with goldwork at the edges."""
    import KeepUse
    KeepUse.runner(m)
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
        # Distressed pomegranate petals catch the light as the player
        # approaches from the stair. The curled buds sit on opposite axes.
        for s in (-1.,1.):
            for n in (-1.,1.):
                leaf=[(.129,.312),(.084,.461),(.094,.529),(.176,.494),
                      (.212,.394),(.139,.365)]
                strip(m,[(x+n*u,s*v) for u,v in leaf],.018,.021,CORD)
                strip(m,[(x+n*u,s*v) for u,v in
                         [(.376,.603),(.505,.734),(.462,.868),
                          (.388,.875),(.325,.789),(.386,.726)]],.019,.02,PURPLE)
                strip(m,[(x+n*u,s*v) for u,v in
                         [(.353,.164),(.44,.22),(.457,.128),(.383,.139)]],.018,.021,WEFT)
            strip(m,[(x+u,s*v) for u,v in
                     [(0.,.602),(.087,.71),(0.,.841),(-.087,.71)]],.024,.02,PURPLE,True)
        strip(m,[(x+.164*cos(a),.164*sin(a)) for a in circle(8)],.032,.021,CORD,True)
        strip(m,[(x+.098*cos(a),.098*sin(a)) for a in circle(4)],.027,.021,WEFT,True)


def grate(m,rng):
    """Charcoal, partly spent billets and the forged crown of the bowl."""
    m.turn(0.,0.,1.11,[(0.,.172),(.021,.224),(.077,.366),(.162,.446),
                         (.204,.455),(.229,.439),(.231,.406),(.211,.389)],IRON,32)
    for i,a in enumerate(circle(16)):
        with place(m,0.,0.,angle=a):
            # Flat twisted straps rise to a forged leaf at the rim.
            angle=rng.uniform(-.16,.16)
            profile=[(.349,1.173,.03,.016),(.429,1.226,.043,.017),
                     (.466,1.293,.028,.012),(.5,1.417,.023,.013),
                     (.516,1.503,.031,.019),(.534,1.567,.052,.026),
                     (.541,1.604,.043,.022),(.521,1.685,.004,.004)]
            m.loft([[(w*c+.1*angle*(z-1.15),r+t*d,z+.004*d)
                     for c,d in ((0.,1.),(.91,.42),(1.,0.),(.71,-.62),(0.,-1.),
                                 (-.71,-.62),(-1.,0.),(-.91,.42))]
                    for r,z,w,t in profile],BRONZE if i%3 else IRON)
            m.tube([(0.,.545,1.548),(0.,.568,1.585),(.003,.537,1.662)],
                   [.011,.015,.003],GOLD,6)
            for r,z in ((.465,1.285),(.525,1.484)):
                m.tube([(0.,r+u,z) for u in (0.,.024,.043)],
                       [.021,.022,.013],BRONZE if i%2 else GOLD,8)
    for z,rad in ((1.281,.465),(1.481,.52)):
        # Skin the band around the hoop, leaving an open centre for fire.
        section=[(-.036,-.009),(-.029,.017),(.022,.019),(.032,-.007),(.025,-.017)]
        m.loft([[((rad+dr)*cos(a),(rad+dr)*sin(a),z+dz) for dz,dr in section]
                for a in circle(32)],IRON,True)
        m.tube([((rad+.014)*cos(a),(rad+.014)*sin(a),z-.028) for a in circle(36)],
               .013,BRONZE,6,True,(0,0,1))
    m.turn(0.,0.,1.314,[(0.,.432),(.041,.426),(.112,.224)],'61_119_29_8',18)
    # Broken, polygonal lumps sit in the hottest bed. Less light reaches
    # the ashy surface where the charcoal has cooled and begun to split.
    ash=('54_42_38_35','54_53_45_43','54_78_65_57','54_58_49_41')
    for j in range(56):
        r=.413*sqrt((j+.5)/56)
        x,y=r*cos(j*2.4),r*sin(j*2.4)
        h=1.421-.064*(r/.427)**2+rng.uniform(-.024,.036)
        with place(m,x,y,h,angle=rng.uniform(-pi,pi)):
            hot=rng.choice(('61_229_50_9','61_163_32_6','61_104_27_8'))
            shape=[(rng.uniform(.062,.114)*cos(a),rng.uniform(.047,.088)*sin(a),
                    rng.uniform(-.019,.022)) for a in circle(6)]
            for z,dye in ((-.011,hot),(.02,rng.choice(ash))):
                m.loft([[(px*s,py*s,z+rise+dz) for px,py,dz in shape]
                        for rise,s in ((-.035,.7),(.014,1.),(.041,.729),(.056,.373))],dye)
    for i in range(4):
        with place(m,0.,0.,1.452+.023*i,angle=.176+i*pi*.455):
            # Grain runs along the exposed black ridges. Small seams expose
            # the live coal within, beneath the separately rendered flames.
            m.tube([(-.348,.156,-.064),(-.04,.156,0.),(.351,.156,-.063)],
                   [.051,.061,.035],'61_177_41_9',10,axis=(0,1,0))
            for j,a in enumerate(circle(8)):
                verts=[]
                for t in [-.344+rng.uniform(0.,.041),-.094,.083,.342-rng.uniform(0.,.053)]:
                    h=-.17*abs(t)+rng.uniform(-.007,.007)
                    r=.081-.053*abs(t)
                    verts.append([(t,.156+s*r*cos(a+d),h+s*r*sin(a+d))
                                  for s,d in ((.52,-.25),(.92,-.407),(1.,.021),(.96,.327),(.51,.26))])
                m.loft(verts,rng.choice(ash))


def brazier(m):
    """Contorted wrought iron cradle around a bed of live oak embers."""
    rng = Random(22336)
    m.turn(0.,0.,0.,[(0.,.399),(.041,.46),(.111,.457),(.164,.321),
                      (.208,.31),(.231,.351),(.273,.262)],JET,20)
    m.turn(0.,0.,.221,[(0.,.202),(.083,.21),(.141,.167),(.19,.128),
                        (.27,.108),(.607,.082),(.744,.127),(.822,.18),
                        (.889,.169),(.967,.346)],IRON,16,.164)
    for i,a in enumerate(circle(6)):
        with place(m,0.,0.,angle=a):
            scroll(m,[(0.,r,z) for r,z in ((.11,.34),(.25,.271),(.38,.204),
                    (.446,.281),(.394,.448),(.21,.624),(.179,.887),(.292,1.079),
                    (.416,1.137),(.544,1.224),(.511,1.288),(.456,1.254))],
                   BRONZE,[.052,.046,.048,.034,.042,.047,.043,.073,.031,.027,.022,.012],
                   8,steps=2)
            m.tube([(0.,r,z) for r,z in ((.218,.712),(.311,.812),(.336,.893),(.291,.896))],
                   [.022,.024,.019,.011],GOLD,6)
    for z,r in ((.163,.342),(.532,.169),(.874,.191),(1.064,.233)):
        m.turn(0.,0.,z,[(0.,r*.9),(.031,r),(.065,r*.94)],GOLD,12)
    grate(m,rng)
    # Live flame and cinders are batched separately from this coal bed.


def embroidery(m):
    """Paired goldwork. Subdivide flat strips to follow the deep folds
    rather than bridging them with straight chords of embroidery."""
    def stitch(path, widths, dye, lift=0.):
        path2=[]
        for i,((a,b),(c,d)) in enumerate(zip(path,path[1:])):
            n=min(9,max(1,round(abs(c-a)*19.+abs(d-b)*3.4)))
            for j in range(n):
                t=j/n
                path2.append((a+t*(c-a),b+t*(d-b),widths[i]*(1.-t)+widths[i+1]*t))
        path2.append((*path[-1],widths[-1]))
        strips=[]
        for i,(u,v,w) in enumerate(path2):
            a,b,_=path2[max(0,i-1)]
            c,d,_=path2[min(i+1,len(path2)-1)]
            r=w/max(.00001,sqrt((a-c)**2+(b-d)**2))
            strips.append([(x-lift,u+(b-d)*r*s,v+(c-a)*r*s)
                           for x,s in ((.003,-1),(-.024,-1),(-.024,1),(.003,1))])
        m.loft(strips,dye)

    for s in [-1.,1.]:
        # Curl the acanthus up out of its double-looped knot.
        path=[(0.,-4.578),(.098,-4.32),(.208,-4.13),(.184,-3.896),(.36,-3.66),
              (.599,-3.427),(.838,-3.074),(.928,-2.725),(.936,-2.132),
              (.873,-1.694),(.687,-1.319),(.532,-1.082),(.476,-.794)]
        stitch([(s*y,z) for y,z in path],[.009,.028,.039,.027,.032,.027,.026,
                                          .023,.021,.023,.017,.014,.004],THREAD,.007)
        for i in [2,4,5,6,8,10]:
            y,z=path[i]
            into=-.084 if y>.721 else .146
            stitch([(s*(y+into*t),z+.251*a) for t,a in
                    ((0.,0.),(.733,.182),(1.,.46),(.888,1.))],
                   [.006,.031,.023,.003],WEFT)
        stitch([(s*y,z) for y,z in [(0.,-3.165),(.089,-3.48),(.13,-3.623),
                                     (.012,-3.866),(.096,-4.337),(0.,-4.629)]],
               [.003,.017,.024,.015,.011,.004],THREAD)
        for i in range(2):
            y=.349+.281*i
            z=-3.73+i*.31
            stitch([(s*(y+a),z+b) for a,b in
                    ((0.,0.),(.192,.121),(.221,.265),(.092,.365),(.048,.288),(.119,.26))],
                   [.005,.018,.026,.023,.026,.002],WEFT)
        # Leafy side braid, weathered between the two long gold borders.
        for i in range(6):
            z=-1.246-i*.619
            stitch([(s*(1.089+a),z+u) for a,u in
                    ((0.,-.121),(-.025,.052),(0.,.203),(.021,.042),(0.,-.129))],
                   [.004,.008,.009,.008,.004],THREAD)
        for y,z in ((.738,-1.205),(.266,-3.632),(.686,-4.021)):
            m.rosette(-.028,s*y,z,.073,5,CORD,.167,20)
    for z,r in ((-1.035,.064),(-3.616,.066),(-4.358,.124)):
        m.rosette(-.038,0.,z,r,4,THREAD,.209,20)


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
        m.tablet(0.,y,-.268,.094,.116,.173,HIDE,.013)
        stud(m,-.047,y,-.22,.028,GOLD)
        with place(m,.047,y,-.22,pi):
            stud(m,0.,0.,0.,.028,GOLD)

    def strength(y,z):
        # The heavy interlining spreads the weight of the gold thread.
        span=max((abs(y)-.604)*2.28,(abs(z+2.3)-1.02)*1.32)
        blend=min(1.,max(0.,span))
        return blend*blend*(3.-2.*blend)

    def cut(y,t):
        z=-.163-4.765*t+(hem(y)+4.928)*t**6
        z-=.037*(1.-t)**7*sin(y*pi/.276)**2
        f=min(1.,-z/4.8)
        # The panel has a stiffer interlining under its badge. Deeper
        # troughs gather towards the pier and beneath the keepers.
        bell=.104*sin(pi*y/.276+.79*f)*(.97-.38*f)
        crease=.018*sin(22.768*y-.66*f)+.047*sin(5.3*y+.6*z)
        body=.181*sin(.83*z-.7*y)*f
        bend=strength(y,z)
        x=(-.091+.014*y-.031*(z+2.3))*(1.-bend)
        x+=bend*(body+bell+crease+.065*f**3*sin(y*12.+3.*z))
        return (0. if not t and abs(sin(pi*y/.276))<1.e-6 else x,yc+y,z)

    def hem(y):
        # The damaged lining is pulled to a point where the braid survives.
        k=(1-abs(y)/1.214)
        tear=.243*exp(-492.*(y+.78)**2)+.327*exp(-651.*(y-.296)**2)
        return -4.702-.81*k+.064*cos(8.2*y)+.05*sin(27*y)+.031*sin(93*y)+tear

    # Both faces are exported. The shaped lower selvage and sewn side seams
    # turn over the folds, without the need for a two-sided material.
    side=[(-1.214,PURPLE),(-1.168,THREAD),(-1.104,PURPLE),(-1.06,WEFT),
          (-1.028,SILK)]
    side+= [(i*.276/7,SILK) for i in range(-25,26)]
    side+= [(1.028,WEFT),(1.06,PURPLE),(1.104,THREAD),(1.168,PURPLE),(1.214,PURPLE)]
    rows=36
    cols=len(side)
    ys=[y for y,_ in side]
    cloth=[[cut(y,i/rows) for y in ys] for i in range(rows+1)]
    pins=[[i==0 and abs(sin(pi*y/.276))<1.e-6 for y in ys] for i in range(rows+1)]
    drape=settle(cloth,pins,slack=.013,drop=.094,wind=(-1.57,.34,0.))
    # The embroidered sun has a stiff backing. Fit a plane to its centre
    # and let the deeper, softer folds take over outside the gold rays.
    centre=cols//2
    top,bottom=10,21
    a,b=drape[top][centre],drape[bottom][centre]
    c,d=drape[15][centre-9],drape[15][centre+9]
    for i,row in enumerate(drape):
        for j,(x,y,z) in enumerate(row):
            bend=strength(ys[j],cloth[i][j][2])
            flat=a[0]+(b[0]-a[0])*(z-a[2])/(b[2]-a[2])+(d[0]-c[0])*(y-yc)/(d[1]-c[1])
            row[j]=(flat+(x-flat)*bend,y,z)
    panel=sampler(drape)
    # Locate every applied stitch in the original cut. The lower seam
    # follows a pointed, torn hem so the row spacing varies by column.
    def sewn(y,z):
        j=max(0,min(cols-2,bisect_right(ys,y)-1))
        u=max(0.,min(1.,(y-ys[j])/(ys[j+1]-ys[j])))
        heights=[-((1.-u)*r[j][2]+u*r[j+1][2]) for r in cloth]
        i=max(0,min(rows-1,bisect_right(heights,-z)-1))
        v=max(0.,min(1.,(-z-heights[i])/(heights[i+1]-heights[i])))
        return panel((j+u)/(cols-1),(i+v)/rows)

    start=len(m.p)
    face=cols*(rows+1)
    for sign in (-1,1):
        for i in range(rows+1):
            for j,(y,dye) in enumerate(side):
                x,v,z=drape[i][j]
                m.p.append((x+sign*.008,v,z))
                if i>0 and j>0:
                    k=len(m.p)-1
                    c=(k,k-1,k-1-cols,k-cols)
                    dye=side[j-1][1]
                    if i==rows-1 or i==3: dye=THREAD
                    elif i in (1,rows-2,rows) or j in (4,cols-4): dye=PURPLE
                    m.face(c if sign==1 else c[::-1],dye)
    for line in ([j for j in range(cols)], [face-j-1 for j in range(cols)],
                 [j*cols for j in range(rows+1)], [(j+1)*cols-1 for j in range(rows+1)]):
        for a,b in zip(line,line[1:]):
            a+=start
            b+=start
            m.face([a,b,b+face,a+face],PURPLE)
    for sign in [-1.,1.]:
        base=len(m.p)
        with place(m,0.,0.,-2.46,scale=1.04):
            sun(m,True,pleated=True)
        hem_start=len(m.p)
        embroidery(m)
        for k in range(base,len(m.p)):
            x,y,z=m.p[k]
            sewing=.011 if k<hem_start else .009
            px,py,pz=sewn(y,z)
            m.p[k]=(px+sign*(sewing-.51*x),py,pz)

    rng=Random(213)
    for x,y,z in drape[-1]:
        end=z-rng.uniform(.057,.194)
        m.tube([(x,y,z+.013),(x-.022,y-.018,.5*(z+end)),(x-.035,y-.014,end)],
               [.019,.012,.003],rng.choice((WEFT,PURPLE,VELVET)),5)


def build():
    kit={}
    for name,author in [('Throne',throne),('Dais',dais),('Runner',runner),
                        ('Crest',crest),('Standard',standard),('Brazier',brazier)]:
        key='ValeSeat'+name
        m=Carving()
        author(m)
        kit[key]=[m.finish(key)]
    return kit
