"""Perched ravens on the hoist and the west chain pier. Local +X is forward."""
from math import cos, sin, pi
from mathutils import Vector as V
from random import Random
from Keep import circle
from ValeCathedral import place

JET="90_32_31_34"
SCAPULAR="90_39_41_49"
WING=("90_37_39_45","90_30_34_42","90_39_40_48","90_42_41_45")
BILL="90_52_47_46"
EYE="90_12_10_9"
FOOT="90_54_49_47"


def plume(m,p,q,across,dye):
    """A shallow keel and a swept, asymmetric vane."""
    move=V(q)-V(p)
    across=V(across)
    raised=move.cross(across).normalized()*.0031
    path=[]
    for t,w in ((0,.24),(.21,.93),(.59,1.),(.86,.72),(.994,.086)):
        base=V(p)+move*t+raised*sin(pi*t)
        path.append([tuple(base+w*(across*a+raised*b)) for a,b in
                     ((-.88,0.),(0,1.),(1.,0.),(0,-1.))])
    m.loft(path,dye)


def rook(m,rng,look):
    def body(rows,mat,n=16):
        m.loft([[(x+rx*cos(t),ry*sin(t),z) for t in circle(n)] for z,x,rx,ry in rows],mat)
    body([(.069,-.026,.036,.03),(.078,-.034,.077,.046),(.089,-.048,.092,.063),
          (.124,-.023,.137,.084),(.157,-.001,.143,.086),(.19,.025,.128,.08),
          (.229,.068,.09,.068),(.264,.092,.067,.057),(.299,.095,.052,.044),
          (.315,.09,.032,.026)],JET,24)
    # Staggered throat hackles taper towards the upper breast.
    for i in range(35):
        u=rng.uniform(-1.2,1.2)
        t=rng.uniform(.0,.048)
        v=(cos(u),sin(u))
        plume(m,(.098+.041*v[0],.04*v[1],.3-t),
              (.093+.075*v[0],.074*v[1],.238-t+rng.uniform(-.027,.012)),
              (-.01*v[1],.01*v[0],.004),rng.choice(WING))
    for j in range(-5,6):
        x=-.384+.0026*j*j
        plume(m,(-.105,.007*j,.14),(x,.014*j,.061+.0015*j*j),
              (0.,.013,.00085*j),rng.choice(WING))
    for s in (-1,1):
        # Long flight feathers under the two shorter rows of coverts.
        for band in range(3):
            for j in range(10):
                u=j/9
                start=(.027+.061*band/2-.084*u,s*(.057-.008*u),.156+.069*u)
                end=(-.254-.029*u+.086*band,s*(.053+.02*band-.035*u*u),
                     .062+.09*u+.018*band)
                plume(m,start,end,(.006,s*(-.006*u-.003),.014),rng.choice(WING))
        for j in range(13):
            u=j/12
            plume(m,(.102-.052*u,.043*s,.197+.042*u),
                  (-.032-.123*u,.091*s*(1.-.37*u),.131+.089*u),
                  (-.008,-.004*s,.013),SCAPULAR if j%2 else WING[0])
        y=.039*s
        m.tube([(.012,y,.112),(-.019,y,.063),(.009,y,.011),(.017,y,.006)],
               [.019,.009,.006,.004],FOOT,8,axis=(0,1,0))
        for i in (-1,0,1,2):
            dx=-.051 if i==2 else .056-.013*abs(i)
            dy=.017*i if i!=2 else -.004
            m.tube([(.011+dx*u,y+dy*u,.0037+h) for u,h in
                    ((0,.005),(.21,.002),(.64,0),(.85,.001),(1,-.005))],
                   [.0048,.0039,.0028,.0027,.00047],FOOT,6,axis=(0,0,1))
    with place(m,.095,0,.278,angle=look):
        body([(-.026,.009,.034,.034),(-.009,.012,.06,.049),(.012,.007,.064,.056),
              (.04,.006,.063,.054),(.058,.01,.054,.042),(.069,.011,.034,.03),
              (.072,.012,.017,.018)],JET,24)
        for s in (-1,1):
            m.tube([(.044,s*.035,.033),(.044,s*.048,.033),(.044,s*.05,.033)],
                   [.011,.008,.003],EYE,10,axis=(0,0,1))
            m.tube([(.042,s*.048,.036),(.042,s*.0503,.036)],.00135,"90_145_140_133",7,axis=(0,0,1))
        for s in (-1,1):
            path=[]
            for x,y,z,r in ((.045,.026,.009,.018),(.077,.021,.01,.015),(.11,.013,.006,.009),
                            (.136,.006,-.001,.005),(.143,.001,-.008,.001)):
                path.append([(x,y*sin(a),z+s*(.001+r*(.52+.52*cos(a))*(1.4 if s==1 else .72))) for a in circle(12)])
            m.loft(path,BILL if s==1 else JET)
        for s in (-1,1):
            for j in range(9):
                a=j/8
                plume(m,(.031,.024*s,.044-a*.018),(.08+rng.uniform(0,.009),.018*s,.035-.023*a),
                      (.0025,.0032*s,.0027),JET)


def roost(m):
    rng=Random(4853)
    with place(m,-2.832,12.074,1.067,angle=-.42,scale=1.042):
        rook(m,rng,-.47)
    with place(m,3.35,13.56,3.115,angle=-2.66,scale=.941):
        rook(m,rng,.42)
