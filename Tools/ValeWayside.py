"""Greywater outfields. The west gable and kiln face +X, the gate runs along Y.
The zero line is the ground at the middle of the standing wall. Foundations
extend below the contour. Bake via Workshop.py -- --vale ValeWayside.
"""
from math import cos, pi, sin
from random import Random

from Keep import Carving, circle, pointed
from ValeCathedral import BASE, GREY, TRIM, IRON, COPPER, WALL, place, relief
from ValeHouses import SALVAGE, MASONRY, QUOINS, rail, stile
from ValeStreet import bond, dressed, whinstone


def rubble(m, r, x, y, z, d, w, h, value=108):
    # A chipped cap with the weather face pitched slightly off level.
    bevel = min(.041, h*.17, d*.12, w*.12)
    tilt = r.uniform(-.058,.058)
    dressed(m, r, (-d/2,d/2,-w/2,w/2),
            ((0.,bevel,bevel),(bevel,0,0),(h-bevel,0,0),(h,bevel,bevel)),
            whinstone(r,32,value),lambda u,v,s:(x+u,y+v,z+s+v*tilt), wear=.014)


def gable(m, r):
    """The only surviving part of the hill chapel, looking across the burn.
    Leave the lights and the empty belfry open all the way through.
    """
    m.tablet(0,0,-4.5,1.02,7.26,6.01,WALL,.044)
    m.tablet(0,0,1.41,1.28,3.93,.23,BASE,.047)
    m.tablet(0,0,1.61,1.44,4.02,.15,GREY,.03)
    spring=4.47
    for side in (-1,1):
        # A splayed reveal and two orders of individually cut voussoirs.
        edge=[pointed(1.53,2.65,i/16) for i in range(17)]
        panel=[(1.53,1.5)]+[(w,h+spring) for w,h in edge]+[(0.,7.42),(3.61,7.42),(3.61,1.5)]
        relief(m,[(side*y,z) for y,z in panel],[-.51,.51],r.choice(MASONRY))
        for j in range(8):
            m.tablet(0,side*1.639,1.74+j*.343,1.23,.375,.338,r.choice(QUOINS),.028)
        for j in range(13):
            theta=(j+.011)/13
            end=(j+.989)/13
            stones=[]
            for t in (theta,(theta+end)*.5,end):
                u,h=pointed(1.45,2.56,t)
                v,k=pointed(1.87,2.97,t)
                stones.append([(x,side*y,spring+z) for x,y,z in
                               ((-.61,u+.023,h+.021),(-.58,u,h),(.602,u,h),(.635,u+.023,h+.021),
                                (.635,v-.027,k-.023),(.603,v,k),(-.61,v,k))])
            m.loft(stones,r.choice(QUOINS))
        for x in (-.55,.56):
            m.tube([(x,side*1.965,4.36)]+[(x,side*w,spring+h)
                   for w,h in (pointed(1.965,3.05,t/22) for t in range(23))],.082,GREY,7)
            m.tablet(x,side*1.965,4.18,.29,.28,.21,r.choice(QUOINS),.039)
        m.tablet(0,side*1.385,1.738,.38,.145,2.76,GREY,.024)
        m.bow(0,side*.691,4.42,.69,1.13,.093,GREY,16,7)
        m.bow(.113,side*.691,4.42,.69,1.13,.042,TRIM)
        for sign in (-1,1):
            m.tube([(0,side*.69+sign*.51*t,4.41+.62*(1.-t*t)) for t in
                    (0.,.16,.33,.49,.64,.82,1.)],.043,GREY,6)
        # Broken roof returns fall away in uneven courses. The bell end
        # survived because its buttresses were keyed through the wall.
        wing=3.28*side
        length=4.35 if side<0 else 2.72
        m.tablet(-.44-length*.5,wing,-4.6,length,.67,5.17,WALL,.044)
        for j in range(14):
            run=length*(1.-j*.059)+r.uniform(-.34,.17)
            if run<.31: break
            z=.54+j*.356
            m.tablet(-.42-run*.5,wing,z,run,.66,.36,r.choice(MASONRY),.024)
            rubble(m,r,-.451-run,wing,z,.56,.746,.37)
            if j<3 or j%3==0:
                rubble(m,r,-.44-run*.62,wing+side*.278,z,.24,.31,.29,96)
        for j in range(19):
            z=-.82+j*.379
            width=.534+.266*(j%2)
            m.tablet(0,side*(3.66-.5*width),z,1.118,width,.37,r.choice(QUOINS),.034)
        for z,d,w,h in ((-4.4,1.41,1.,5.7),(1.3,1.19,.86,2.26),(3.55,.96,.765,2.14)):
            m.tablet(d*.49,side*3.02,z,d,w,h,r.choice(MASONRY),.046)
            rubble(m,r,d*.5,side*3.02,z+h-.11,d+.181,w+.14,.224,130)
        # Crow steps march up the gable to the bellcote.
        for j in range(6):
            y=side*(3.365-j*.511)
            z=7.39+j*.386
            m.tablet(0,y,7.211,1.075,.53,z-7.11,r.choice(MASONRY),.018)
            rubble(m,r,0,y,z+.044,1.26,.586,.208,117)
    m.tablet(0,0,1.74,.37,.195,2.78,TRIM,.029)
    m.tablet(0,0,4.36,.49,.39,.161,GREY,.033)
    m.rosette(0,0,5.941,.611,0,GREY,.15,38)
    m.rosette(.012,0,5.941,.516,4,TRIM,.108,42)
    m.tablet(0,0,7.3,1.13,1.503,2.43,WALL,.022)
    m.tablet(0,0,9.55,1.37,1.92,.23,GREY,.054)
    for side in (-1,1):
        for j in range(4):
            m.tablet(0,.684*side,9.73+j*.282,.95,.38,.28,r.choice(QUOINS),.021)
        m.tablet(0,.691*side,10.76,1.06,.53,.174,TRIM,.04)
        for i in range(7):
            m.loft([[(x,side*y,10.91+h) for x,w,z in
                   ((-.47,.495,.72),(.47,.495,.72),(.47,.92,1.22),(-.47,.92,1.22))
                   for y,h in [pointed(w,z,t)]] for t in ((i+.008)/7,(i+.992)/7)],
                   r.choice(QUOINS))
    m.tablet(0,0,12.034,.573,.57,.29,GREY,.036)
    m.turn(0,0,12.214,[(0,.136),(.212,.106),(.24,.151),(.46,.064),(.49,.079),(.91,.021)],COPPER,8)
    m.tablet(0,0,12.828,.061,.44,.05,COPPER,.01)
    # The empty hinge and rotten beam remain in the bell opening.
    rail(m,.128,0,10.604,.284,1.39,.188,SALVAGE[0])
    for y in (-.214,.214):
        m.tube([(0,y+.131*cos(t),10.57+.235*sin(t)) for t in circle(19)],.029,IRON,6,True)


def kiln(m,r):
    """Roofless lint kiln with the hearth bricked up, broken chimney and
    the last cope stones clinging to one rake of the gable."""
    m.tablet(0,0,-3.7,.81,5.18,5.76,WALL,.03)
    for s in (-1,1):
        m.tablet(0,s*1.631,2.,.81,1.924,1.42,r.choice(MASONRY),.032)
        length=2.53 if s<0 else 1.58
        m.tablet(-.36-length/2,2.31*s,-3.72,length,.565,4.48,WALL,.028)
        for j in range(7):
            d=length*(1.-.125*j)+r.uniform(-.11,.16)
            z=.697+j*.37
            m.tablet(-.34-d/2,2.31*s,z,d,.568,.375,r.choice(MASONRY),.023)
            rubble(m,r,-d-.39,2.31*s,z,.46,.65,.376)
        for i in range(10):
            m.tablet(0,s*2.39,-.48+i*.391,.897,.42,.384,r.choice(QUOINS),.028)
        m.tablet(0,s*.74,2.06,1.,.183,1.348,BASE,.022)
        # A single rake keeps ambient occlusion off the middle of the
        # wall. Only the weathered coping breaks into individual blocks.
        for j in range(8):
            y=s*(2.61-j*.302)
            if s<0 or j>3:
                with place(m,0,y,3.39+.286*j):
                    first=len(m.p)
                    m.tablet(-.07,0,0,1.08,.52,.144,r.choice(QUOINS),.016)
                    for k in range(first,len(m.p)):
                        x,v,h=m.p[k]
                        m.p[k]=(x,v,.72*h-.95*s*v)
    relief(m,[(-2.61,3.35),(0.,5.868),(2.61,3.35)],(-.411,.411),WALL)
    m.tablet(0,0,3.332,.96,1.991,.297,GREY,.036)
    m.tablet(0,0,1.95,1.042,1.715,.206,BASE,.02)
    for j in range(4):
        if j!=1: stile(m,.16,j*.32-.49,2.135,.104,.278,1.28,r.choice(SALVAGE))
    rail(m,.25,0,2.35,.11,1.481,.129,SALVAGE[0])
    # Massive flue visible on the blackened inner face.
    m.tablet(-.682,0,-3.7,.861,1.93,6.041,"45_71_65_61",.041)
    relief(m,[(-1.,2.259),(-.48,3.761),(.48,3.761),(1.,2.259)],(-1.13,-.372),WALL)
    m.tablet(-.375,0,3.57,1.141,.935,3.076,WALL,.046)
    for j in range(4):
        rubble(m,r,-.375,0,6.324+.204*j,1.37 if j==1 else 1.18,1.045,.208)
    for x in (-.672,-.086):
        m.turn(x,0,7.09,[(0,.211),(.34,.168),(.355,.211),(.416,.191),(.421,.122),(.33,.126)],BASE,9)
    # Projecting cheeks frame the dying fire.
    for s in (-1,1):
        m.tablet(.559,s*.931,-2.,.53,.414,3.48,BASE,.036)
    for j in range(5):
        for a,b in bond(r,-.738,.738,3,.34):
            rubble(m,r,.46,(a+b)*.5,.237+j*.189,.26,b-a,.186,63)
    m.tablet(.6,0,1.236,.644,2.36,.28,GREY,.052)
    m.tablet(.653,0,-1.79,.89,1.97,2.061,WALL,.045)
    for sign in (-1,1):
        # Blackened purlins broken off short at the gable.
        for j in range(3):
            y=sign*(.78+.68*j)
            z=5.54-.97*abs(y)
            d=r.uniform(1.45,2.38)
            m.tablet(.49-d/2,y,z,d,.19,.174,r.choice(SALVAGE),.021)
            m.tablet(.517,y,z+.019,.061,.163,.12,IRON,.012)
        m.tablet(.511,sign*1.646,-1.16,.197,.219,4.48,SALVAGE[2],.019)
    rail(m,.632,0,3.093,.173,4.09,.171,SALVAGE[0])
    # A few missing pegs interrupt the old flax drying rack.
    for j in range(12):
        if j in (2,7,8): continue
        y=-1.78+j*.326
        m.tube([(.591,y,3.169),(r.uniform(.711,.941),y,3.254)],.03,
               r.choice(SALVAGE),7,axis=(0,1,0))


def gate(m,r):
    """One split-oak hurdle hung between two field piers, width 4.2 m."""
    for side in (-1,1):
        for j in range(8):
            rubble(m,r,0,1.776*side,-.718+j*.289,r.uniform(.59,.73),r.uniform(.49,.61),.298)
        rubble(m,r,0,1.776*side,1.586,.786,.683,.204,125)
        stile(m,.143,side*1.286,.166,.18,.151,1.314,r.choice(SALVAGE))
    for j in range(5):
        z=.255+.247*j
        rail(m,.004,0,z,.09,2.635,r.uniform(.11,.154),r.choice(SALVAGE),.012)
        for s in (-1,1):
            m.tube([(.132,s*1.286,z+.061),(.154,s*1.286,z+.061)],.019,IRON,7,axis=(0,1,0))
    # Through-brace takes the load from the upper latch corner to the heel.
    relief(m,[(-1.225,.197),(-1.225,.344),(1.211,1.421),(1.211,1.267)],(.01,.086),SALVAGE[0])
    for h in (.318,1.311):
        rail(m,.164,-1.093,h-.05,.036,.926,.10,IRON)
        m.turn(.152,-1.463,h-.114,[(0,.035),(.071,.047),(.185,.046),(.211,.023)],IRON,8)
    rail(m,.186,1.42,.872,.04,.67,.076,IRON,.009)
    for i in range(7):
        x=.243
        m.tube([(x+(.029 if i%2 else 0.)*cos(t),1.24+(.029 if not i%2 else 0.)*cos(t),
                 .913-i*.064+.048*sin(t)) for t in circle(10)],.0085,IRON,5,True,
               (0,1,0) if i%2 else (1,0,0))


def march(m,r):
    """Roadside boundary cross in a small fieldstone cairn."""
    m.tablet(0,0,-.835,.683,.741,1.44,WALL,.044)
    for j,n in enumerate((10,8,6)):
        for i in range(n):
            angle=i*2*pi/n+j*.37
            radius=.74-.184*j
            with place(m,radius*cos(angle),radius*sin(angle),-.279+j*.262,angle):
                rubble(m,r,0,0,0,r.uniform(.394,.623),r.uniform(.359,.528),r.uniform(.31,.48),87+j*8)
    m.tablet(0,0,.491,.857,.927,.22,BASE,.04)
    m.tablet(0,0,.673,.65,.748,.269,GREY,.036)
    m.tablet(0,0,.906,.283,.308,1.74,GREY,.041)
    m.tablet(0,0,1.984,.273,1.178,.257,GREY,.036)
    m.tube([(0,.421*cos(a),2.112+.421*sin(a)) for a in circle(27)],.072,BASE,7,True)
    for s in (-1,1):
        m.rosette(s*.145,0,2.112,.134,4,TRIM,.26,24)
        m.tablet(s*.143,0,1.011,.043,.096,.831,BASE,.012)
    m.tablet(0,0,2.582,.392,.433,.115,TRIM,.027)


def hurdle(m,r):
    """Warped rails at the gate returns. Centre line follows the bank."""
    for y in (-1.14,1.14):
        # Cloven pale retaining its natural taper and a pitched head.
        t=r.uniform(-.074,.074)
        m.loft([[(x*scale+t*z,y+v*scale,z+.71*x if z>1. else z)
                 for x,v in ((-.08,-.053),(-.055,-.077),(.071,-.057),(.085,.042),
                             (.048,.066),(-.047,.07),(-.081,.041))]
                for z,scale in ((-.53,1.26),(.18,1.),(.94,.97),(1.16,.88))],r.choice(SALVAGE))
    for i in range(3):
        z=.19+.33*i
        knots=[]
        for j in range(6):
            y=-1.23+j*.492
            dip=-.046*sin(pi*j/5)+r.uniform(-.015,.015)
            h=r.uniform(.105,.17)
            knots.append([(x,y,z+dip+v) for x,v in
                          ((.034,.011),(.048,0),(.11,0),(.107,h-.019),(.086,h),(.034,h))])
        m.loft(knots,r.choice(SALVAGE))
        for y in (-1.14,1.14):
            m.tube([(.092,y,z+.054),(.124,y,z+.054)],.017,IRON,6,axis=(0,1,0))
    for y in (-1.14,1.14):
        for z in (.873,.899,.931):
            m.tube([(.012+.123*cos(t),y+.106*sin(t),z+.017*cos(t+.38))
                    for t in circle(11)],.012,SALVAGE[1],5,True,axis=(0,0,1))


def build():
    result={}
    for i,(name,fn) in enumerate((("ValeBellGable",gable),("ValeLintKiln",kiln),
                                  ("ValeFieldGate",gate),("ValeMarch",march),
                                  ("ValeHurdle",hurdle))):
        model=Carving()
        fn(model,Random(11473+i))
        result[name]=[model.finish(name)]
    return result
