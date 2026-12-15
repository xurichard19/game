"""Turned pewter, ale and a beeswax light. Profiles use millimetres above the cloth."""
from math import atan2, cos, sin, tau
from random import Random

from Keep import circle


PEWTER, BRASS, OXIDE, ALE, FROTH, WAX, WICK = (f"{i}_128_255_255" for i in range(50,57))


def tankard(m, x, y, yaw, level):
    # Rolled mouth, engraved frieze, stepped foot. Repeat the turner's small
    # hammer marks around the bowl, preserving a level base and liquid surface.
    profile = [(0,62),(1,65),(2,66),(4,66),(5,65),(6,63),(8,63),(9,65),
               (11,65),(12,64),(13,62),(16,61),(19,61),(20,62),(22,62),
               (23,60),(26,59),(42,58),(70,56),(82,55),(84,56),(85,57),
               (86,57),(87,55),(111,54),(112,56),(113,56),(114,55),(115,54),
               (122,54),(133,55),(137,56),(138,58),(140,59),(142,59),(144,57),
               (144,55),(143,53),(141,52),(137,52),(119,51),(level-4,51)]
    first = len(m.p)
    n = 48
    def point(a,h,r):
        ripple = .43*sin(3*a+.008*h)+.22*cos(7*a-.019*h)+.11*sin(11*a+yaw)
        return x+(r+ripple)*cos(a), y+(r+ripple)*sin(a), h+.38*sin(5*a+yaw)*h/144
    m.loft([[point(a,h,r) for a in circle(n)] for h,r in profile],PEWTER)
    # Bands share the wall vertices. The longitude seam faces the window.
    for i,(X,Y,H) in enumerate(m.p[first:], first):
        m.uv[i] = (atan2(Y-y,X-x)/tau, H*.001)
    begin = len(m.paint)-2-n*(len(profile)-1)
    for mat, rows in ((BRASS,(2,7,13,21,25,33)), (OXIDE,(5,10,19,27))):
        if mat not in m.materials:
            m.materials.append(mat)
        for j in rows:
            m.paint[begin+n*j:begin+n*(j+1)] = [m.materials.index(mat)]*n

    # A tapered hollow in the sweep of the handle leads into a scrolled thumb rest.
    def scroll(profile, mat, sides=12):
        m.tube([(x+r*cos(yaw),y+r*sin(yaw),h) for r,h,w in profile],
               [w for r,h,w in profile],mat,sides,axis=(-sin(yaw),cos(yaw),0))
    scroll([(57,31,11),(63,31,10),(67,31,8),(74,33,6),(81,37,5),(88,44,5),
            (96,55,6),(105,70,7),(111,84,8),(114,96,9),(113,106,9),(109,114,9),
            (102,121,8),(93,125,7),(84,127,7),(74,126,8),(66,123,9),(61,122,10),
            (54,121,11)],PEWTER)
    scroll([(70,125,5),(78,131,6),(80,136,5),(79,141,4),(75,144,4),(71,144,3),
            (68,142,3),(67,139,3),(69,137,2),(72,138,2)],BRASS,10)
    scroll([(116,79,1),(121,92,2),(122,99,2),(120,107,2),(115,118,2),(105,128,2),
            (95,132,2),(84,134,1)],BRASS,7)
    scroll([(71,33,5),(76,29,5),(78,25,4),(77,21,4),(73,20,3),(71,23,2)],OXIDE,9)

    # Meniscus and broken islands of foam. Separate fills hint at two drinkers.
    m.turn(x,y,level,[(-2,52),(1.2,52),(.3,50),(0,47),(0,44)],ALE,n)
    rng = Random(level)
    for _ in range(5):
        center = rng.uniform(0,tau)
        for j in range(5):
            a = center+.082*j+rng.uniform(-.035,.035)
            r,w = rng.uniform(45,50),rng.uniform(.63,2.45)
            m.turn(x+r*cos(a),y+r*sin(a),level,[(-.3,w),(.47*w,w*.93),(.8*w,w*.45)],FROTH,7)


def chamberstick(m):
    # Dished foot and spreading drip pan either side of a fluted knop.
    m.turn(0,0,0,[(0,81),(1,87),(4,89),(6,88),(8,86),(11,86),(18,95),(20,98),
           (24,98),(26,96),(26,93),(24,91),(23,92),(16,85),(10,74),(9,62),
           (9,51),(11,45),(16,42),(18,36),(19,35),(22,35),(25,32),
           (27,28),(34,24),(49,19),(52,19),(54,23),(58,23),(60,19)],BRASS,48)
    m.turn(0,0,58,[(0,17),(4,24),(9,31),(17,34),(22,33),(29,28),(33,18)],
           BRASS,48,.12)
    m.turn(0,0,88,[(0,16),(3,22),(6,23),(8,21),(9,18),(16,16),(22,16),(31,18),
           (41,26),(46,40),(51,59),(55,67),(58,68),(60,68),(62,66),(62,63),
           (59,61),(57,55),(56,45),(57,40),(60,37),(72,36),(74,39),(78,39),
           (80,36),(80,33),(74,31)],BRASS,48)
    # A rolled finger loop rises out of the upturned lip of the tray.
    m.tube([(-.33*r,.944*r,h) for r,h in ((90,18),(103,24),(115,32),(123,43),
            (125,55),(121,67),(112,74),(101,76),(91,73),(84,64),(82,53),
            (85,42),(92,34),(96,27),(95,21))],5,BRASS,12,axis=(.944,.33,0))


def candle(m):
    # Melted crown rolls back into a concave pool around the charred wick.
    def wax(a,z,r):
        r += .49*sin(5*a+z*.008)+.51*cos(7*a)+.41*sin(2*a+z*.035)
        z += min(1.,max(0.,(z-317)*.1))*(4*sin(a-.7)+2*sin(5*a+.2)+2*cos(8*a))
        return r*cos(a),r*sin(a),z
    m.loft([[wax(a,h,r) for a in circle(52)] for h,r in (
        (153,32),(167,32),(185,32),(213,32),(241,31.5),(275,31.7),(302,31.8),
        (315,32),(323,32),(327,31),(328,28),(327,25),(322,21),(319,18),(318,11))],WAX)
    # Runlets narrow on the shaft and bead where the wax set.
    for a,length,w in ((-.53,115,4.1),(-.35,84,2.8),(-.84,33,6),(-1.5,75,3.5),
                       (.24,38,4.6),(.38,23,6),(.7,98,2.6),(1.62,152,4.3),
                       (1.5,96,3),(2.4,28,4),(3,107,5),(4,46,6)):
        path = [(327,28,1.1),(324,31,1.4),(319,32,1.15),(327-length*.52,31,.73),
                (332-length,31,.76),(328-length,32,1),(325-length,32,.83),(323-length,31,.35)]
        m.tube([wax(a+.045*sin(.083*h+a),h,r) for h,r,_ in path],
               [w*k for _,_,k in path],WAX,9,axis=(-sin(a),cos(a),0))
    m.tube([(0,0,316),(-1,1,322),(-2,1,328),(0,0,334)],[2.3,2,1.65,1.1],
           WICK,9,axis=(0,1,0))


def silver(m):
    first = len(m.p)
    tankard(m,-52,302,1.1,122)
    tankard(m,45,-296,-1.84,105)
    chamberstick(m)
    candle(m)
    m.p[first:] = [(x*.001,y*.001,.774+z*.001) for x,y,z in m.p[first:]]
