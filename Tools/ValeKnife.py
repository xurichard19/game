"""Unmarked first-person and rack sculpture for the police locker.

Upright along local Z. Match the existing stand and animated knight hand.
Keep the steel's changes of plane in the mesh so light travels with the pose.
"""
from math import sin, cos

from Keep import Carving, circle


SMOKE = "96_115_125_134"
STEEL = "96_150_159_167"
BRIGHT = "96_184_192_196"
RIM = "96_214_219_222"
GREY = "83_107_113_115"
GRAPHITE = "95_56_61_65"
LACQUER = "95_35_39_43"
DARK = "82_40_43_45"
MATTE = "84_28_30_31"
GRIP = "85_43_46_48"
PAD = "85_52_54_55"


def facets(m):
    # Keep the familiar silhouette. A broad field of satin steel turns into
    # a narrower highlight at each side, with a shallow dished plane that
    # dies away before the tip. No painted reflections or decals.
    rows = (
        (-27,21,0,2.9,0), (-15,21,0,3,0), (-12,19,1,3,0),
        (-7,20,0,3,0), (-1,19.96,-.04,3,.09), (6,19.92,-.09,2.99,.74),
        (18,19.85,-.19,2.96,1), (38,19.6,-.4,2.9,1), (68,19.22,-.71,2.9,1),
        (86,19,-.9,2.9,.86), (98,18.55,-1.3,2.84,.59), (110,17.8,-2,2.7,.32),
        (119,16.56,-2.56,2.61,.08), (127,15,-3,2.5,0), (135,12.96,-3.33,2.29,0),
        (143,10.3,-3.6,2,0), (150,7.77,-3.83,1.65,0), (158,4.6,-4.1,1.15,0),
        (163,2.18,-4.28,.69,0), (166,.73,-4.39,.29,0))
    rings=[]
    for z,span,offset,depth,amount in rows:
        def flank(s):
            # A swept transition low on the broad face reads as one
            # continuous change in reflection during an oblique swing.
            for u,v in ((.52,-1),(.69,-.978),(.948,-.795),(1,-.73),
                        (1,-.61),(.973-.075*amount,-.54),(.967-.115*amount,-.43),
                        (.979-.077*amount,-.32),(1,-.244),(1,.037),
                        (.947,.127),(.561,.587),(.308,.886),(.226,.937),
                        (.075,1)):
                h=(1-abs(z+7)/8) if -15<z<1 else 0
                # Round the reflection into the adjoining flat in a short
                # arc. Warp the interior rows only, keeping the outline.
                arc=max(0,1-((v+.432)/.181)**2)**.5
                rise=6.42*arc*max(0,1-abs(z-127)/23)
                taper=.98+.02*amount if u<.98 else 1
                yield (s*depth*u*taper,offset+span*v,z+h*4.4*v+rise)
        rings.append([*flank(-1),*reversed(list(flank(1)))])
    # Fans at both caps keep the tangent basis stable after export.
    n=len(rings[0])
    base=len(m.p)
    for ring in rings: m.p.extend(ring)
    finishes=(RIM,BRIGHT,STEEL,SMOKE,STEEL,SMOKE,SMOKE,STEEL,
              STEEL,BRIGHT,BRIGHT,BRIGHT,STEEL,RIM)
    for i in range(len(rings)-1):
        a=base+i*n
        for j in range(n):
            k=(j+1)%n
            f=min(j,n-2-j)
            paint=RIM if f<0 or j==n//2-1 else finishes[f]
            if i<3 and 2<=f<=12:
                paint=GREY if i==0 else SMOKE
            elif i>=12 and 4<=f<=7:
                paint=STEEL
            m.face([a+j,a+k,a+n+k,a+n+j],paint)
    top=base+(len(rings)-1)*n
    for row,z,y in ((base,-27,0),(top,167,-4.45)):
        centre=len(m.p)
        m.p.append((0,y,z))
        for j in range(n):
            m.face([row+j,row+(j+1)%n,centre],BRIGHT if row==top else GREY)


def oval(z,rx,ry,offset=0,power=.71):
    def ease(k): return (1 if k>=0 else -1)*abs(k)**power
    return [(rx*ease(cos(t)),offset+ry*ease(sin(t)),z) for t in circle(48)]


def section(m,profile,paint):
    m.loft([oval(*v) for v in profile],paint)


def surround(m):
    # Raised end cap, two fine returns where the rough rubber meets its
    # polished black moulding, and a softly rolled collar at the light end.
    section(m,[(-167,9.2,14),(-166.55,10.49,15.2),(-165.4,11.86,16.38),
               (-162.6,12.76,17.41),(-158,13.95,18.7),(-156,14.1,18.8),
               (-155.19,13.87,18.59),(-154.5,13.25,17.93)],LACQUER)
    section(m,[(-155.32,13.28,18.05),(-154.74,13.86,18.58),(-154.08,13.97,18.57),
               (-153.76,13.61,18.29),(-153.3,13.04,17.92)],GREY)
    section(m,[(-154.14,13.17,17.71),(-153.42,13.94,18.32),
               (-151.36,14.23,18.47),(-150.43,13.69,17.8)],DARK)
    section(m,[(-48,12.28,16.22),(-47.21,13.42,16.74),(-45.83,13.92,17.07),
               (-41.17,14.36,18.47),(-40,14.28,19.34),(-39.11,13.84,19.76)],LACQUER)
    section(m,[(-40.28,13.33,18.21),(-39.34,14.33,19.8),(-38.34,14.56,21.2),
               (-37.94,13.64,21.39)],GREY)
    section(m,[(-39,12.9,20.2),(-38,14.1,25),(-36,14.6,32,1.5),
               (-35,14.71,33.44,1.7),(-33.7,14.86,33.92,1.95),
               (-32,14.7,34,2),(-30.31,14.38,33.55,2),
               (-29,14,32.5,2),(-28.27,13.61,31.49,2),(-28,13.2,29,2)],GRAPHITE)
    section(m,[(-28.7,11.84,26.83),(-28.21,12.48,27.07),(-27.71,12.48,26.37),
               (-27.25,11.81,25.33)],MATTE)
    section(m,[(-28.03,11.01,23.92),(-27.61,11.52,24.28),(-26.34,10.71,23.95),
               (-25.46,9.64,23.19),(-25.08,8.7,22.33)],GREY)
    section(m,[(-25.64,7.58,22.8),(-25.17,7.64,22.9),
               (-24.83,7.13,22.6),(-24.65,6.78,22.16)],DARK)


def panel(m,s):
    # The profiled back fits the existing gauntlet. A return around the
    # panel edge gives the matte and polished surfaces separate highlights.
    profile=((-150,13,8),(-147,13.8,10.41),(-140,14.1,11.66),
             (-129,14.38,12.3),(-109,14.75,13),(-88,14.75,13),
             (-72,14.49,12.11),(-62,14.38,11.66),(-53,13.97,9.58),(-49,13,8))
    def surface(z):
        for (lo,x,w),(hi,y,d) in zip(profile,profile[1:]):
            if lo<=z<=hi:
                t=(z-lo)/(hi-lo)
                return (x+(y-x)*t,w+(d-w)*t)
        raise ValueError(z)
    def point(z,u,delta):
        x,w=surface(z)
        return (s*(x+.24-.49*u*u+delta),u*w,z)
    m.loft([[(s*u,v*r,z) for u,v in (
        (8.19,-.69),(x-1.42,-1),(x-.62,-.99),(x+.11,-.86),
        (x+.27,-.73),(x+.27,.73),(x+.11,.86),(x-.62,.99),
        (x-1.42,1),(8.19,.69))] for z,x,r in profile],LACQUER)
    # A curved charcoal island with a short bevel just inside the seam.
    rows=[(-148,.56),(-145,.74),(-140,.81),(-129,.83),(-109,.83),
          (-88,.83),(-72,.83),(-62,.81),(-54,.74),(-51,.56)]
    contour=[(-.87,-.93),(-1,.12),(-.93,.51),(-.83,.65),(-.5,.67),
             (0,.67),(.5,.67),(.83,.65),(.93,.51),(1,.12),(.87,-.93)]
    m.loft([[point(z,u*w,t) for u,t in contour] for z,w in rows],GRIP)
    # Staggered soft diamonds. Each one follows the curved front surface,
    # fading into the border to avoid a jagged silhouette against the hand.
    for j in range(29):
        h=-126.31+j*1.96
        for k in range(-3,4):
            u=(k+.5*(j%2))*.211
            if abs(u)>.58: continue
            rise=.38-.17*abs(u)
            m.loft([[point(h+dz*scale,u+du*scale,d) for dz,du in (
                (1.29,0),(.19,.093),(-1.29,0),(-.19,-.093))]
               for scale,d in ((1,.37),(.93,.71),(.48,.71+rise))],PAD)
    # Flush circular inlays are unmarked. A filleted outer rim, deep seam
    # and low convex centre catch the narrow ceiling light separately.
    for z in (-137,-62):
        x=surface(z)[0]
        for bands,paint in (
            (((-.72,4.45),(.49,4.84),(.86,4.64),(.98,4.21)),MATTE),
            (((.76,4.24),(1.08,4.18),(1.26,3.92),(1.28,3.58)),GREY),
            (((.98,3.7),(1.37,3.56),(1.4,3.17)),DARK),
            (((1.16,3.04),(1.51,3.05),(1.77,2.74),(1.97,1.03)),GRAPHITE)):
            m.tube([(s*(x+dx),0,z) for dx,_ in bands],[r for _,r in bands],
                   paint,24,axis=(0,0,1))


def grip(m):
    section(m,[(-164,9.6,14.3),(-163,11.2,16),(-157,13,18),(-146,13.8,18),
               (-131,13.1,16.6),(-103,14.2,17.8),(-76,13.9,17.4),
               (-56,12.8,16),(-45,13,16),(-38,13.8,18.4)],GRIP)
    for s in (-1,1):
        panel(m,s)


def build():
    m=Carving()
    facets(m)
    surround(m)
    grip(m)
    # Keep the original display centre, including the collar's slight bias.
    m.p[:]=[(x*.001,(y-2)*.001,z*.001) for x,y,z in m.p]
    return {"ValeKnife":[m.finish("ValeKnife")]}
