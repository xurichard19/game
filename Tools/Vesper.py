"""Original fittings for Vesper Close. All fronts face local +X."""
from math import sin, cos, pi
from Keep import Carving, ASH, SHADE, CAP, BRASS, IRON, COPPER, circle

OAK="20_94_74_57"
SOOT="20_56_49_47"

def wheel(m):
    # Open muntins over the illuminated oculus.
    for x,r,w,mat in [(.04,1.94,.18,SHADE),(.19,1.89,.083,CAP),(.18,1.76,.062,ASH),
                      (.18,.49,.076,CAP),(.11,.37,.052,BRASS)]:
        m.rosette(x,0,0,r,0,mat,w/r,56)
    m.rosette(.19,0,0,.32,6,CAP,.13,48)
    for a in circle(12):
        def pt(r,s,x=.132):
            return (x,r*cos(a)-s*sin(a),r*sin(a)+s*cos(a))
        m.tube([pt(.47,0),pt(1.77,0)],.045,ASH)
        m.tube([pt(.52,0),pt(.8,.18),pt(1.16,.22),pt(1.51,.12),pt(1.72,0)],
               [.06,.038,.05,.043,.065],CAP)
        m.tube([pt(.52,0),pt(.8,-.18),pt(1.16,-.22),pt(1.51,-.12),pt(1.72,0)],
               [.06,.038,.05,.043,.065],CAP)
        _,y,z=pt(1.08,0)
        m.rosette(.14,y,z,.157,0,ASH,.19,16)
        m.tube([pt(1.93,0,.25),pt(1.93,0,.39)],[.081,.005],BRASS,7,False,(0,1,0))

def casement(m):
    # Sill, carved corbels, hinged half shutters and weather hood.
    for h,w,d,z in [(.16,1.81,.38,-.15),(.09,1.63,.25,-.22),(.13,1.75,.26,1.49),
                    (.1,1.87,.39,1.61)]:
        m.tablet(.1,0,z,d,w,h,OAK)
    for s in [-1,1]:
        m.tablet(.07,s*.73,-.01,.21,.136,1.54,SOOT)
        m.tube([(.03,s*.57,-.62),(.08,s*.57,-.43),(.24,s*.57,-.19)],
               [.059,.111,.089],OAK,8,False,(0,1,0))
        for j in range(4):
            m.tablet(.112,s*(.884+.114*j),.012,.083,.11,1.445,OAK if j%2 else SOOT,.008)
        for h in [.18,1.22]:
            m.tablet(.153,s*1.054,h,.039,.445,.075,IRON,.008)
            for k in [.89,1.21]:
                m.tube([(.163,s*k,h+.037),(.196,s*k,h+.037)],[.019,.011],BRASS,6,False,(0,1,0))
    for i in [-1,0,1]:
        m.tablet(.062,i*.334,0,.104,.055 if i else .088,1.54,SOOT,.009)
    m.tablet(.087,0,.97,.102,1.37,.077,SOOT,.009)

def moon(m):
    # Hammered sickle hung between two scrolls.
    m.tablet(0,0,1.02,.1,1.89,.079,IRON)
    for s in [-1,1]:
        for k in range(4):
            m.tube([(.024*cos(a),s*.32+.024*sin(a)*(k%2),.64+.108*k+.069*sin(a)) if k%2
                    else (0,s*.32+.024*cos(a),.64+.108*k+.069*sin(a)) for a in circle(12)],
                   .009,IRON,5,True, (1,0,0) if k%2==0 else (0,1,0))
        m.tube([(0,s*.83,1.02),(0,s*.66,.78),(0,s*.52,.75),(0,s*.44,.83),
                (0,s*.48,.91),(0,s*.55,.89)],.022,COPPER)
    m.rosette(0,0,0,.64,0,IRON,.062,48)
    m.rosette(0,0,0,.59,0,BRASS,.032,48)
    m.tube([(0,.442*cos(a),.445*sin(a)) for a in [1.28+j*.188 for j in range(21)]],
           [.007+.127*sin(pi*j/20) for j in range(21)],BRASS,8)
    m.rosette(0,.179,.04,.191,6,BRASS,.16,36)
    m.tube([(0,.179,.54),(0,.179,.22)],.012,BRASS)
    m.turn(0,0,-.84,[(0,.004),(.135,.073),(.216,.027)],BRASS,8)

def build():
    result={}
    for name,fn in [('GuildRose',wheel),('Shutters',casement),('MoonSign',moon)]:
        m=Carving()
        fn(m)
        result[name]=[m.finish(name)]
    return result
