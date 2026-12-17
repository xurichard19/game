"""The Black Keep, high hall. Metres, hall origin unless noted below."""
from math import cos, sin, pi
from Keep import Carving, circle
from ValeCathedral import place
from ValeFeast import ends, chandelier, BRONZE, GOLD, GILT, IRON, ASH, PORPHYRY, SLATE


def corona(m):
    """Suspended from the great tie pendants. Origin 11.3 m above the runner."""
    with place(m, 0, 0, scale=1.41):
        chandelier(m)
    with place(m, 0, 0, 3.16, pi/16, scale=.86):
        chandelier(m)
    # Stagger the tall finials between the candle bowls. Alternating
    # glass drops catch the light below each fluted copper socket.
    for i,a in enumerate(circle(16)):
        with place(m,0,0,0,a+pi/16):
            m.turn(2.14,0,.99,[(0,.078),(.15,.075),(.22,.143),(.31,.11),
                    (.36,.045),(.58,.044),(.75,.13),(.91,.063),(1.15,.008)],BRONZE,12,.35)
            m.turn(2.14,0,1.32,[(0,.091),(.038,.094),(.066,.056)],GOLD,10)
            m.turn(2.14,0,.02,[(0,.015),(.21,.106),(.297,.064),(.336,.038),
                    (.398,.061),(.487,.056)],GILT if i%2 else "57_163_71_38",8,.12)
            for s in (-1,1):
                m.tube([(2.14,0,1.39),(2.14,s*.108,1.61),(2.14,s*.17,1.66),
                        (2.14,s*.188,1.612),(2.14,s*.147,1.568)],.021,GOLD,6)
    # The cable is a series of alternating real links, bitten by two
    # collars just under the timber and above the upper wheel.
    for i in range(38):
        with place(m,0,0,6.27+.208*i,pi/2*(i%2)):
            m.tube([(.076*cos(a),0,.134*sin(a)) for a in circle(12)],.021,
                   BRONZE if i%4 else GOLD,6,True,axis=(0,1,0))
    for z in (6.18,13.94):
        m.turn(0,0,z-.18,[(0,.095),(.062,.167),(.115,.136),
               (.25,.108),(.305,.156),(.35,.093)],BRONZE,12)


def pavement(m):
    """A six-metre pair of inlaid aisle borders flanking the woven runner."""
    for s in (-1,1):
        y=3.92*s
        for d in (-1,1):
            for offset,w,finish,top in ((0,.206,SLATE,.009),(.052,.039,GOLD,.014),
                                        (-.23,.058,PORPHYRY,.01)):
                m.tablet(3,y+d*(1.11+offset),.003,5.997,w,top-.003,finish,.002)
        for x in (1.5,4.5):
            with place(m,x,y,0,pi/4):
                m.tablet(0,0,.004,1.37,1.37,.006,SLATE,.002)
                m.tablet(0,0,.01,1.308,1.308,.003,BRONZE,.001)
                m.tablet(0,0,.013,1.246,1.246,.003,PORPHYRY,.001)
                for a in circle(4):
                    with place(m,0,0,0,a):
                        m.tablet(.485,.485,.016,.138,.138,.003,ASH,.001)
                m.turn(0,0,.016,[(0,.587),(.005,.587)],GOLD,24,.374)
                m.turn(0,0,.021,[(0,.477),(.004,.477)],ASH,24,.374)
                m.turn(0,0,.025,[(0,.256),(.004,.256)],SLATE,16)
                m.turn(0,0,.029,[(0,.176),(.003,.176)],GILT,16,.465)
            for d in (-1,1):
                with place(m,x+1.5,y+d*.501,0,pi/4):
                    m.tablet(0,0,.004,.648,.648,.006,SLATE,.002)
                    m.tablet(0,0,.01,.537,.537,.003,ASH,.001)
                    m.tablet(0,0,.013,.321,.321,.003,PORPHYRY,.001)


def build():
    models={}
    for suffix,artist in [('Ends',lambda m:ends(m,hearth=False)),
                           ('Corona',corona),('Inlay',pavement)]:
        key='ValeGrand'+suffix
        m=Carving()
        artist(m)
        models[key]=[m.finish(key)]
    return models

