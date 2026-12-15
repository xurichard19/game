"""Hand-forged tavern insignia and embroidered Blackthorn standard for High Wynd."""
from math import cos, sin, pi, tau
from Keep import Carving, circle

GOLD = "25_233_164_65"
LEAF = "25_255_212_121"
SHADE = "25_151_89_31"
STEEL = "34_65_56_50"
VELVET = "24_112_16_32"


def steps(n):
    return [i/n for i in range(n+1)]


def crescent(m):
    # Wrought gallows and a pair of scrolls with chased terminals.
    m.tablet(0, 1.22, .027, .22, .086, .93, STEEL)
    m.tablet(0, .31, .785, .093, 1.91, .077, STEEL)
    m.tablet(0, .31, .844, .112, 1.93, .022, SHADE)
    m.tube([(0,1.21,.08),(0,1.17,.217),(0,1.04,.397),(0,.71,.649),
            (0,.46,.761),(0,.24,.79)], [.075,.041,.034,.028,.025,.022], STEEL)
    for y,z,r,s in [(1.02,.595,.175,1),(.759,.691,.079,1),(.38,.969,.144,-1),
                    (-.351,.997,.144,1),(.022,1.025,.171,1)]:
        path=[(0, y+s*r*(1-.83*t)*sin(7.53*t), z-r*(1-.83*t)*cos(7.53*t)) for t in steps(26)]
        m.tube(path,.017,STEEL)
        m.tube([(-.03,*path[-1][1:]),(.03,*path[-1][1:])],.023,GOLD,8,axis=(0,1,0))
    m.turn(0,-.62,.693,[(0,.009),(.063,.052),(.18,.046),(.243,.064),(.332,.008)],GOLD)
    for y in (.53,-.06,-.278,.104,1.141):
        m.tablet(0,y,.76,.118,.046,.124,SHADE)
    for y,bottom,count in ((.104,.59,2),(-.278,.342,5)):
        for i in range(count):
            path=[(.032*cos(a)*(i%2),y+.032*cos(a)*(1-i%2),bottom+.039+.085*i+.056*sin(a))
                  for a in circle(12)]
            m.tube(path,.009,GOLD,5,True,(0,1,0) if i%2 else (1,0,0))

    # Warp a strip of filigree between two arcs that meet at the horns.
    def arc(v,u,x=0.):
        outside=(.607*cos(v*1.69),.607*sin(v*1.69))
        inside=(.71*cos(v*1.013)-.448,.71*sin(v*1.013))
        return (x,*(a+(b-a)*u for a,b in zip(inside,outside)))
    for u in (0.,1.):
        m.tube([arc(2*t-1,u) for t in steps(56)], [.008+.023*sin(t*pi)**.6 for t in steps(56)],GOLD,9)
        for x in (-.024,.024):
            m.tube([arc(1.45*t-.725,u,x) for t in steps(44)],.009,LEAF,5)
    bounds=(-.93,-.68,-.44,-.16,.16,.44,.68,.93)
    for low,high in zip(bounds,bounds[1:]):
        mid=(low+high)*.5
        m.tube([arc(mid+.5*(high-low)*cos(a),.5+.48*sin(a)) for a in circle(22)],.015,GOLD)
        for s in (-1,1):
            m.tube([arc(mid+s*(t-.5)*(high-low)*.56,.5+.49*cos(pi*t)) for t in steps(12)],.011,LEAF)
        _,y,z=arc(mid,.5)
        m.tube([(x,y,z) for x in (-.038,-.016,.016,.038)],[.015,.037,.037,.015],GOLD,8,axis=(0,1,0))
    # Both faces of the compass star are faceted, with opposing highlights.
    outline=[]
    for i,a in enumerate(circle(16)):
        r=.064 if i%2 else (.18 if i%4 else (.288 if i%8 else .245))
        outline.append((0.,-.278+r*cos(a),.05+r*sin(a)))
    start=len(m.p)
    m.p.extend(outline+[(.088,-.278,.05),(-.088,-.278,.05)])
    for side in (0,1):
        for i in range(16):
            m.face((start+16+side,start+i,start+(i+1)%16),LEAF if (i+side)%2 else GOLD)
    m.tube(outline,.008,GOLD,5,True)
    # Tiny gilded beads pick up the lamp along the dark rim. A cut cabochon
    # is set into both faces of the compass so the return walk has a highlight.
    for x in (-1,1):
        for i in range(23):
            _,y,z=arc((i-11)/14.,.989)
            m.tube([(x*d,y,z) for d in (.023,.039,.043)],[.012,.011,.006],LEAF,7,axis=(0,1,0))
        m.rosette(x*.083,-.278,.05,.042,0,SHADE,.17,28)
        m.tube([(x*d,-.278,.05) for d in (.057,.084,.098)],[.042,.036,.022],
               "35_29_109_104",12,axis=(0,1,0))


def banner(m):
    # The cloth, piping and couched vine all follow the same heavy folds.
    def silk(u,h,raised=0.):
        phase=u*3.15*pi+.44*sin(h*2.5+u)
        wave=.05*sin(phase)+.029*sin(1.97*phase+.42)+.041*cos(u*5.-h*2.)
        return (wave*min(1.,h*3.)+.044*h+raised,.485*u+.053*sin(1.75*h)*h,-h)
    def hem(u):
        return 2.6-.495*abs(u)
    m.tube([(0,y,0) for y in (-.59,.59)],.034,STEEL,10)
    for side in (-1,1):
        m.tube([(0,y*side,0) for y in (.505,.533,.559,.594,.637)],[.041,.046,.073,.054,.009],GOLD,10)
    for k in range(7):
        y=(k-3)*.145
        m.loft([[(r*cos(a),y+d,r*sin(a)-.043) for a in circle(12)]
                for d,r in ((-.047,.079),(-.041,.083),(.041,.083),(.047,.079))],VELVET)
    grid=48
    for i in range(grid+1):
        u=i*2/grid-1
        for j in range(grid+1):
            m.p.append(silk(u,.058+(hem(u)-.058)*j/grid))
            if j and i:
                p=len(m.p)-1
                m.face((p,p-1,p-grid-2,p-grid-1),VELVET)
    for side in (-1,1):
        for u,r in ((.989,.009),(.927,.005)):
            m.tube([silk(u*side,.067+(hem(u)-.075)*t,.006) for t in steps(44)],r,GOLD,5)
        for trim in (.006,.064):
            m.tube([silk(side*t,hem(t)-trim,.007) for t in steps(28)],.008,GOLD,5)
        for t in steps(27):
            x,y,z=silk(side*t,hem(t))
            m.tube([(x,y,z),(x+.01,y+side*.019,z-.082-.014*cos(t*18.))],[.009,.004],GOLD,4)
    m.tube([silk(2*t-1,.076,.009) for t in steps(48)],.009,GOLD,6)
    x,y,z=silk(0.,2.6)
    m.turn(x,y,z-.181,[(0,.044),(.097,.019),(.128,.034),(.186,.009)],GOLD,14,.19)

    # Embossed, asymmetrical thorn shoots. Heights in metres below the rod.
    def shoot(a,b,c,d,r,n=32):
        def point(t):
            return tuple(x*(1-t)**3+3*y*t*(1-t)**2+3*z*t*t*(1-t)+w*t**3
                         for x,y,z,w in zip(a,b,c,d))
        ts=steps(n)
        m.tube([silk(*point(t),.011) for t in ts],[r*(1.-.91*t) for t in ts],GOLD)
        for i in range(n//4):
            t=.115+.79*(i+.15)/(n//4)
            u,h=point(t)
            du,dh=point(t+.019)
            s=-1 if i%2 else 1
            m.tube([silk(u,h,.012),silk(du+s*3*r,dh,.014),silk(du+s*5*r,dh-2*r,.014)],
                   [r*.96,r*.57,.001],LEAF,5)
        return point
    stem=shoot((.04,1.93),(-.66,1.42),(.77,1.11),(.066,.52),.021)
    shoot(stem(.21),(-.35,1.44),(-.71,1.37),(-.6,1.08),.013,20)
    shoot(stem(.46),(.34,1.23),(.63,1.32),(.72,1.02),.015,20)
    shoot(stem(.67),(.24,.827),(-.39,.85),(-.39,.571),.013,20)
    shoot(stem(.82),(.29,.62),(.71,.721),(.649,.404),.012,20)

    # Split gold braid down the sides of the standard. Its two strands
    # cross alternately in relief and follow each of the wool folds.
    for side in (-1,1):
        for phase in (-1,1):
            m.tube([silk(side*(.837+.066*phase*sin(t*16*pi)),.101+1.948*t,
                         .009+.005*phase*cos(t*16*pi)) for t in steps(112)],
                   .006,GOLD if phase>0 else SHADE,4)
        for centre in (.4,1.931):
            for s in (-1,1):
                m.tube([silk(side*.71*t,centre+s*.14*sin(pi*t),.008) for t in steps(28)],
                       .007,GOLD,5)
        for i in range(8):
            h=.22+.244*i
            m.tube([silk(side*.837+.028*cos(a),h+.029*sin(a),.009) for a in circle(8)],
                   .006,LEAF,4,True)
    for h in (.255,2.204):
        m.tube([silk(.225*cos(a),h+.115*sin(a),.007) for a in circle(32)],.007,GOLD,5,True)
        m.tube([silk(.185*cos(a)*(.78+.22*cos(a*6)),h+.089*sin(a)*(.78+.22*cos(a*6)),.01)
                for a in circle(36)],.008,LEAF,4,True)


def build():
    result={}
    for name,author in (("Crescent",crescent),("Banner",banner)):
        m=Carving()
        author(m)
        result[name]=[m.finish(name)]
    return result
