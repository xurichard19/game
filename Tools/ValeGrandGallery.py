"""Gallery between the great hall and the upper court.

The entrances, soffit, balcony and upper flags all use the hall datum.
ValeGrandFlanks repeats at the eight six-metre stations. The three
asymmetric pieces stay at the gate origin. The gallery floor is at +9 m.
"""
from math import sin, cos, pi
from random import Random

from Keep import Carving, pointed
from ValeCathedral import place
from ValeFeast import arch, GREY, ASH, SLATE
from ValeRites import OAK, ROOT, EDGE, BRONZE, GOLD, GILT, PORPHYRY, CAST


def coffers(m, start, stop, y, span, seed):
    """Recessed oak panels between the cross beams, with turned drop roses."""
    rng = Random(seed)
    nx, ny = round((stop-start)/1.5), round(span/2)
    dx, dy = (stop-start)/nx, span/ny
    x = (start+stop)/2
    m.tablet(x,y,8.285,stop-start,span,.565,ROOT)
    for i in range(nx):
        a = start+(i+.5)*dx
        m.tablet(a-dx/2,y,8.046,.194,span,.32,EDGE)
        for j in range(ny):
            b = y-span/2+(j+.5)*dy
            m.tablet(a,b,8.211,dx-.24,dy-.26,.128,rng.choice((OAK,EDGE)))
            m.tablet(a,b,8.172,dx-.38,dy-.4,.063,ROOT)
            m.turn(a,b,7.971,[(0,.051),(.051,.111),(.086,.088),
                              (.175,.315),(.226,.328)],EDGE,12,.21)
            m.turn(a,b,8.009,[(0,.102),(.04,.143),(.071,.144)],GOLD,8)
    for j in range(ny):
        b = y-span/2+j*dy
        m.tablet(x,b,8.023,stop-start,.176,.344,OAK)
        m.tablet(x,b,8.012,stop-start,.047,.05,BRONZE,.009)


def archivolt(m, radius):
    """A dark bed in the stone joints. The rolls face into the open hall."""
    arch(m,0,0,radius,3.42)
    for s in (-1,1):
        rings, cord = [], []
        height = max(3.42,1.25*radius)
        for i in range(25):
            u,v = pointed(radius,height,i/24)
            z = 4.43+3.42*v/height
            cord.append((.272,s*u,z+.303))
            rings.append([(d,s*u,h) for d,h in
                          ((-.167,z),(.167,z),(.167,8.29),(-.167,8.29))])
        m.loft(rings,SLATE)
        m.tube(cord,.024,GOLD,6)
    # The keystone is picked out in two kinds of stone and stamped
    # with a small brass flower on the side which catches the firelight.
    m.tablet(.084,0,7.676,.512,.353,.546,ASH,.045)
    m.rosette(.347,0,7.94,.141,5,GOLD,.238,20)
    m.tube([(.337,0,7.94),(.4,0,7.94)],[.057,.034],BRONZE,8,axis=(0,1,0))


def spandrel(m):
    """Inset stone wheels fill the haunch above each clustered pier."""
    for s in (-1,1):
        # Each bay has its own pair, one either side of the capital.
        with place(m,.253,2.391*s,7.314):
            m.loft([[(x,r*cos(j*pi/10),r*sin(j*pi/10)) for j in range(20)]
                    for x,r in ((-.063,.461),(.021,.462),(.05,.422))],SLATE)
            m.rosette(.038,0,0,.459,0,ASH,.105,24)
            m.rosette(.078,0,0,.375,4,GOLD,.098,24)
            m.rosette(.069,0,0,.261,4,GREY,.142,24)
            m.tube([(.029,0,0),(.093,0,0),(.123,0,0)],
                   [.128,.101,.043],GILT,10,axis=(0,1,0))


def flanks(m):
    for s in (-1,1):
        coffers(m,0.,6.,9*s,6.,381+s)
        arch(m,0,9*s,3.,3.42)
        with place(m,3,6*s,angle=-s*pi/2):
            archivolt(m,3.)
            spandrel(m)
        # Brace the outward step from the lower shafts to the upper
        # pillars. The gilded collar is visible at the gallery spring.
        m.tablet(0,s*7.35,7.99,1.162,3.67,.456,GREY,.052)
        m.tablet(0,s*7.35,8.067,1.221,3.68,.081,BRONZE,.014)


def vault(m):
    # The last entrance arch frames the full height of the new court.
    coffers(m,0.,12.,0.,12.,303)
    for x in (0.,6.,12.):
        with place(m,x,0):
            archivolt(m,6.)
    # Behind the chair a short timber bridge spans between the galleries.
    # Keep its underside above the rear light and its central tracery.
    coffers(m,45.,48.,0.,12.,773)
    for s in (-1,1):
        with place(m,47.9,s*5.448,angle=pi/2):
            m.tablet(0,1.476,7.855,.484,3.172,.553,ROOT,.05)
            bracket = [(0,0,6.04),(0,.242,6.472),(0,.591,6.965),
                       (0,1.034,7.349),(0,1.581,7.627),(0,2.461,7.927)]
            m.tube(bracket,[.215,.219,.211,.198,.182,.171],EDGE,8)
            for d in (-.208,.208):
                m.tube([(d,y,z) for _,y,z in bracket],.039,BRONZE,5)
                m.rosette(d,.53,7.573,.335,4,GOLD,.131)
            m.turn(0,.042,5.896,[(0,.083),(.168,.268),(.33,.314),(.412,.244),
                                  (1.931,.228),(2.049,.267)],OAK,8)


def edges():
    # Local X looks into the opening, Y follows the gallery edge.
    yield 12.,0.,0.,12.
    yield 45.,0.,pi,12.
    for s in (-1,1):
        yield 28.5,6*s,-s*pi/2,33.


def cornice(m):
    for x,y,angle,span in edges():
        with place(m,x,y,angle=angle):
            # Mitred at the corners. The dark field rises behind the
            # upper paving and carries a porphyry-and-bronze frieze.
            for front,bottom,top,mat,bevel in (
                    (.274,8.238,8.997,ROOT,.029),(.337,8.241,8.376,EDGE,.033),
                    (.351,8.367,8.426,BRONZE,.014),(.287,8.414,8.851,PORPHYRY,.019),
                    (.342,8.826,8.899,GOLD,.016),(.402,8.892,9.002,EDGE,.025)):
                rings=[]
                for s in (-1,1):
                    rings.append([(u,s*(span*.5-u),z) for u,z in
                                  ((-.239,bottom),(front-bevel,bottom),
                                   (front,bottom+bevel),(front,top-bevel),
                                   (front-bevel,top),(-.239,top))])
                m.loft(rings,mat)
            # Double chevrons follow the edge of the balcony. A worn
            # gilded bead is riveted through each pair of bronze straps.
            for i in range(round(span/.75)):
                a = -span*.5+.375+.75*i
                if abs(a)>span*.5-.55:
                    continue
                m.tube([(.305,a+u,8.629+v) for u,v in
                        ((-.372,0),(0,.183),(.372,0),(0,-.183))],
                       .028,BRONZE,5,True)
                m.tube([(.273,a,8.629),(.334,a,8.629),(.363,a,8.629)],
                       [.096,.072,.036],GOLD,8,axis=(0,1,0))
                if i%2:
                    m.rosette(.318,a,8.629,.132,4,GILT,.108,16)


def post(m,y):
    """An octagonal oak newel with bronze foot and polished neck."""
    m.turn(0,y,9.058,[(0,.126),(.146,.13),(.207,.094),(.232,.108),(.27,.085),
                      (.866,.085),(.934,.116),(.986,.138),(1.043,.14)],EDGE,8)
    for z in (9.227,9.943):
        m.turn(0,y,z,[(0,.113),(.033,.121),(.068,.102)],GOLD,8)


def lights(m,y):
    """Twin cusped lancets and pierced bronze quatrefoil in a 1.5 m panel."""
    m.turn(0,y,9.12,[(0,.074),(.093,.061),(.137,.042),(.409,.042),
                     (.442,.059),(.491,.066)],BRONZE,8)
    for s in (-1,1):
        centre=y+.375*s
        m.bow(0,centre,9.573,.367,.491,.046,EDGE,9,6)
        for k in (-1,1):
            # Tie the cusp back into the outer bow, leaving a narrow
            # pierced slot between the leaf and the wood.
            leaf=[(0,centre+k*u,z) for u,z in
                  ((.357,9.576),(.312,9.653),(.246,9.693),(.164,9.706),
                   (.198,9.737),(.217,9.803),(.178,9.882),(.087,9.947),(0,9.984))]
            m.tube(leaf,.021,GOLD,5)
    m.rosette(0,y,9.906,.161,0,BRONZE,.163,20)
    m.rosette(0,y,9.906,.144,4,GILT,.126,20)


def rail(m):
    for x,y,angle,span in edges():
        with place(m,x,y,angle=angle):
            m.tablet(0,0,8.97,.311,span,.143,ROOT,.026)
            m.tablet(0,0,9.093,.356,span,.059,EDGE,.012)
            m.tablet(0,0,9.144,.294,span,.032,BRONZE,.008)
            m.tablet(0,0,10.027,.233,span,.09,BRONZE,.014)
            m.tablet(0,0,10.089,.312,span,.111,OAK,.036)
            for s in (-1,1):
                m.tablet(.15*s,0,10.129,.021,span,.027,GOLD,.006)
            for i in range(round(span/1.5)):
                a = -span*.5+1.5*i
                post(m,a)
                lights(m,a+.75)


def build():
    models = {}
    for suffix, author in (("Flanks",flanks),("Vault",vault),
                           ("Cornice",cornice),("Rail",rail)):
        name = "ValeGrand"+suffix
        m = Carving()
        author(m)
        models[name] = [m.finish(name)]
    return models
