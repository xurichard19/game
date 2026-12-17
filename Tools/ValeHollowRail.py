"""Pack trail and quarry clerk's station. Metres, using the Keep finishes.

The trail spans local X = ±1.5 and keeps its posts inside the ends so a
consecutive length can turn back uphill. The ledger opens towards -X.
"""
from math import sin, cos, pi, tau
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
from ValeCliffWork import beam, coin, purse
from ValeGaol import (OAK, IRON, EDGE, SCALE, BRASS, INK, LEATHER,
                      PAPER, SEAL, GLAZE, SOOT, register, docket, warrant, quill)
from ValeBellHollows import strand, rivet, HEMP, TAR, BRONZE, COPPER, SPLIT, Z
from ValeRites import candle


def plank(m, rng, x, y, z, length, width, height, dye, scars):
    """Hand-planed arrises. Vary edge loss along the board, preserving the bed."""
    rings = []
    a = width*.5
    for j in range(31):
        s = j/30
        end = j in (0, 30)
        t = (s-.5)*length
        f = .013 if end else .0021*sin(t*4.)
        p = rng.uniform(.004,.009)+(.016 if j in scars else 0.)
        row = []
        for i,(u,v) in enumerate(((-a+.007,.001),(a-.01,0),(a,.01),
                                    (a,height-.011),(a-.009,height),
                                    (-a+p,height),(-a,height-p),(-a,.01))):
            u += f*(1 if u<0 else -1)
            v -= (.008 if end else 0)*(1 if v>height*.5 else -1)
            row.append((x+t+(.009*sin(i*7.) if end else 0.),y+u,z+v))
        rings.append(row)
    m.loft(rings,dye)


def rail(m):
    rng = Random(6219)
    plank(m,rng,0,0,.335,2.978,.113,.149,OAK[0],(6,13,14,24))
    for s in (-1,1):
        x = s*1.338
        beam(m,(x,0,-.36),(x,0,1.034),.157,.172,
             OAK[1 if s==1 else 2],.014,.012)
        for z,h in ((-.064,.173),(.512,.066),(.922,.044)):
            m.tablet(x,0,z,.174,.189,h,SCALE,.009)
            for sign in (-1,1):
                rivet(m,(x,.094*sign,z+.5*h),(0,sign,0),.012,EDGE)
        for sign in (-1,1):
            # Mortise pinned through both faces. The exposed end of the
            # square peg is chamfered and the backing plate is off centre.
            m.tablet(x,.085*sign,.372,.104,.016,.083,IRON,.005)
            rivet(m,(x,.097*sign,.411),(0,sign,0),.024,EDGE)
            for i in range(4):
                u = x+rng.uniform(-.058,.057)
                m.tube([(u,.085*sign,.592),(u+.005,.087*sign,.636),
                        (u+.003,.086*sign,rng.uniform(.654,.766))],
                       [.004,.003,.0009],rng.choice((SPLIT,OAK[3])),4)
        # A hemp binding passes twice behind the peg and ends in a short,
        # unpicked tail. No loose fibre dips into the walking corridor.
        for j in range(4):
            def wrap(t):
                k=.089/max(abs(cos(t)),abs(sin(t)))
                return (x+k*cos(t),1.07*k*sin(t),.779+.025*j+.014*sin(t*.99))
            m.tube([wrap(t) for t in circle(16)],.015,HEMP if j%3 else TAR,6,True,axis=Z)
        for j in range(6):
            d = rng.uniform(.076,.171)
            u = rng.uniform(-.039,.039)
            m.tube([(x+s*(.074+t*u),-.084-.023*t,.803-t*d)
                    for t in (0,.25,.63,1)],[.005,.0048,.004,.001],HEMP,4)
    # The heavier hawser is laid continuously. Slack accumulates in the
    # centre and the shoulders rise where they enter the post.
    path = [(-1.33+2.66*t,.012*sin(t*pi),.867-.45*t*(1.-t))
            for t in (i/113 for i in range(114))]
    strand(m,path,.037,TAR,19)


def trestle(m,rng):
    for s in (-1,1):
        y = s*.873
        beam(m,(-.483,y,.034),(.488,y,.034),.181,.175,OAK[0],.016,.015)
        beam(m,(-.481,y,.717),(.483,y,.717),.159,.138,OAK[3],.013,.008)
        for k in (-1,1):
            beam(m,(k*.373,y,.071),(k*.254,y,.687),.116,.138,OAK[1],.015)
            beam(m,(k*.282,y,.346),(k*.342,y-s*.439,.703),.079,.084,OAK[1],.011)
            rivet(m,(k*.302,y+.061*s,.348),(0,s,0),.02)
            m.tablet(k*.405,y,-.037,.051,.196,.148,IRON,.007)
        beam(m,(-.368,y,.31),(.366,y,.31),.112,.153,OAK[3],.018,.007)
        beam(m,(0,y+s*.118,.212),(0,y+s*.12,.428),.039,.051,OAK[0],.005)
        for x in (-.37,.37):
            rivet(m,(x,y+s*.08,.724),(0,s,0),.021,SCALE)
    beam(m,(0,-1.043,.307),(0,1.047,.307),.091,.092,OAK[2],.012,.007)
    for x in (-.344,.344):
        beam(m,(x,-.85,.711),(x,.85,.711),.104,.133,OAK[0])
    # Raise only the split boards. The five surface courses stop against
    # a dark iron nib at either end, below the edges of the writing area.
    with place(m,0,0,angle=pi*.5):
        for i in range(5):
            y=(i-2)*.216
            plank(m,rng,0,y,.777,2.338,.213,.083,OAK[(i+2)%4],
                  rng.sample(range(2,28),4))
            for s in (-1,1):
                m.turn(s*.873,y,.853,[(0,.014),(.008,.014),(.01,.009)],SCALE,8)
    for y in (-1.131,1.13):
        m.tablet(.002,y,.769,1.092,.031,.095,SCALE,.004)
        for s in (-1,1):
            rivet(m,(s*.548,y,.815),(s,0,0),.011)
    # A series of tally nicks just below the edge, grouped in fives.
    for j in range(5):
        u=-.21+.116*j
        for i in range(4):
            t=u+i*.017
            m.tube([(-.539,t,.803),(-.541,t+.002,.815),(-.539,t+.003,.836)],
                   [.001,.002,.0004],SPLIT,4)
        m.tube([(-.539,u-.012,.829),(-.541,u+.034,.817),(-.539,u+.063,.811)],
               [.001,.002,.0005],SPLIT,4)


def rolls(m,rng):
    """Hollow rolled membranes, tied off and sealed against an oak tray."""
    m.tablet(0,0,0,.374,.482,.03,OAK[1],.008)
    for s in (-1,1):
        m.tablet(0,.225*s,.021,.378,.026,.112,OAK[0],.007)
        for side in (-1,1):
            rivet(m,(side*.084,.241*s,.069),(0,s,0),.013)
    for j in range(7):
        second = j>=4
        y = -.15+.1*j if not second else -.10+.1*(j-4)
        with place(m,rng.uniform(-.021,.016),y,.081+(.085 if second else 0.),
                   angle=rng.uniform(-.033,.038)):
            length = rng.uniform(.171,.227)
            dye = rng.choice((PAPER,'63_170_141_89','63_186_134_78'))
            pages = []
            for i in range(39):
                a = i/15*tau
                r = .017+.032*i/38
                pages.append([(x,q*cos(a),q*sin(a)) for x,q in (
                    (-length,r),(length+.003*cos(3*a),r),
                    (length+.003*cos(3*a),r+.002),(-length,r+.002))])
            m.loft(pages,dye)
            for d in (-1,1):
                m.tube([(d*.009+.002*sin(3*t),.05*cos(t),.05*sin(t))
                        for t in circle(16)],.0046,HEMP,5,True)
            if second:
                m.turn(0,0,.045,[(0,.018),(.009,.024),(.015,.021),
                                 (.016,.018),(.013,.015)],SEAL,11)
                m.turn(0,0,.058,[(0,.012),(.002,.011)],'64_99_21_14',10,.47)


def scale(m):
    """Small assay balance. The loaded pan rests lower than the counterweight."""
    m.turn(0,0,0,[(0,.092),(.011,.099),(.026,.096),(.031,.066),
                  (.052,.051),(.063,.029),(.168,.017),(.357,.014),
                  (.392,.029),(.419,.018),(.47,.011),(.488,.023),
                  (.511,.019),(.529,.004)],BRONZE,14)
    m.tube([(-.048,-.232,.379),(-.044,-.18,.413),(-.043,0,.447),
            (-.043,.184,.455),(-.048,.232,.424)],
           [.008,.011,.017,.012,.008],BRASS,7)
    m.tube([(-.068,0,.449),(.011,0,.449)],.021,IRON,10,axis=Z)
    rivet(m,(-.069,0,.449),(-1,0,0),.018,BRASS)
    for s in (-1,1):
        y = s*.232
        h = .155+s*.0225
        m.rosette(-.048,y,h+.25,.018,0,BRASS,.236,12)
        m.turn(-.048,y,h,[(0,.036),(.022,.072),(.033,.091),(.038,.081),
                          (.023,.067),(.006,.033)],COPPER,23)
        for a in circle(3):
            m.tube([(-.048+.085*cos(a),y+.085*sin(a),h+.034),
                    (-.048,y,h+.245)],.0028,BRASS,5)
        if s>0:
            m.turn(-.048,y,h+.006,[(0,.035),(.046,.029),(.063,.016),
                                    (.071,.023),(.081,.021)],EDGE,8)
        else:
            for i in range(7):
                coin(m,-.048+.012*sin(i),y+.01*cos(3*i),h+.007+i*.004,.022,BRASS)


def desk(m):
    rng = Random(95583)
    trestle(m,rng)
    z=.86
    with place(m,-.237,-.088,z,-.147,1.144):
        register(m)
    with place(m,.304,-.678,z,.038):
        scale(m)
    with place(m,.273,.426,z,-.021):
        rolls(m,rng)
    with place(m,-.196,-.894,z,.038,.864):
        purse(m,rng)
    for j in range(2):
        with place(m,.296,-.085,z+.107*j,.062-.157*j):
            docket(m,LEATHER[1+j])
    with place(m,-.268,.59,z,-.19,.986):
        warrant(m)
    for j in range(4):
        x = -.286+j*.077
        for i in range(1+2*j):
            coin(m,x+rng.uniform(-.002,.002),-.597,z+.0045*i,
                 .027,BRASS,i==2*j)
    for i in range(7):
        coin(m,-.439+.053*i,-.495+.021*sin(i*4.),z,.02,EDGE)
    # Ink on the ledger side of a low necked stoneware bottle.
    x,y = -.122,.341
    m.turn(x,y,z,[(0,.044),(.009,.061),(.058,.064),(.068,.052),
                  (.076,.028),(.088,.03),(.098,.038),(.107,.034),
                  (.108,.025),(.081,.022)],GLAZE[1],14)
    m.turn(x,y,z+.083,[(0,.024),(.002,.024)],SOOT,10)
    with place(m,x-.23,y-.365,z+.067-1.061):
        quill(m)
    for i in range(8):
        r = rng.uniform(.004,.013)
        m.turn(x-.029-i*.024,.317+rng.uniform(-.044,.038),z-.002,
               [(0,r),(.0028,r*.95)],INK,8,.24)
    # A few coiling threads of spent red wax beside the clerk’s seal.
    x,y = -.397,.863
    m.turn(x,y,z,[(0,.034),(.009,.036),(.016,.034),(.024,.021),
                  (.066,.021),(.096,.041),(.122,.037),(.149,.008)],BRONZE,11)
    for i in range(4):
        m.turn(x-.018+.034*i,y+.062+.016*cos(i),z,
               [(0,.01),(.004,.013),(.006,.008)],SEAL,9)
    x,y = -.06,.86
    m.turn(x,y,z,[(0,.101),(.009,.117),(.027,.108),(.053,.05),
                  (.137,.023),(.154,.057),(.173,.108),(.184,.118),
                  (.201,.119),(.208,.106),(.19,.09),(.18,.046)],BRONZE,20)
    candle(m,x,y,z+.179,.06,.283,rng,True,True)
    candle(m,.105,.991,z,.049,.118,rng,True,True)
    candle(m,.144,.848,z,.043,.094,rng,False,True)


def build():
    kit = {}
    for name, author in (('Rail', rail), ('Tally', desk)):
        key = 'ValeHollow'+name
        m = Carving()
        author(m)
        kit[key] = [m.finish(key)]
    return kit
