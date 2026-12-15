"""A hand-painted game prop for High Wynd's police room.

One complete closed exterior, upright along local Z, centred for instancing.
The display stand and paper inventory slip belong to ValeDisplay.
"""
from math import sin, cos, tau
from random import Random

from Keep import Carving, circle

BLUED="82_66_73_76"
SATIN="83_137_144_146"
GLOSS="83_188_192_187"
DARK="82_42_48_49"
OLIVE="84_78_81_67"
GRIP="85_46_47_45"
INK="86_46_48_48"
IVORY="86_171_174_153"


def facets(m):
    # The changing planes of brushed metal are modelled in the round.
    # Keep the same number of corners as the highlight narrows at the tip.
    bands=[]
    for z,span,offset,depth in ((-27,21,0,2.9),(-15,21,0,3),(-12,19,1,3),
                                 (-7,20,0,3),(38,19.6,-.4,2.9),(86,19,-.9,2.9),
                                 (110,17.8,-2,2.7),(127,15,-3,2.5),(143,10.3,-3.6,2),
                                 (158,4.6,-4.1,1.15),(167,.32,-4.45,.16)):
        ring=[]
        for x,y in ((-.57,-1),(-1,-.87),(-1,.19),(-.28,.956),(-.09,1),
                    (.09,1),(.28,.956),(1,.19),(1,-.87),(.57,-1)):
            ring.append((depth*x,offset+span*y,z))
        bands.append(ring)
    m.loft(bands,BLUED)
    for color in (SATIN,GLOSS):
        m.materials.append(color)
    for row in range(len(bands)-1):
        for side in (0,2,3,4,5,6,8,9):
            finish=SATIN if side in (0,2,6,8,9) else GLOSS
            if row<3: finish=BLUED if side in (0,2,6,8) else SATIN
            m.paint[row*10+side]=m.materials.index(finish)
    # Shallow acid-etched briar and fine strokes on both faces.
    for s in (-1,1):
        def mark(outline,paint):
            m.loft([[(s*x,y,z) for y,z in outline] for x in (2.35,3.12)],paint)
        mark([(-10,3),(-13,13),(-10.4,10),(-9,13),(-7,10),(-5,13),(-8,3)],IVORY)
        mark([(-9.2,6),(-10,9),(-8,9)],INK)
        for j in range(6):
            z=19+j*1.44
            length=(4.1,6.5,3.1,4.5,5,3.3)[j]
            mark([(-12,z),(-12+length,z),(-12+length,z+.38),(-12,z+.38)],IVORY)


def trim(m):
    # Broad radii, a recessed border and lightly polished corners.
    def oval(z,rx,ry,offset=0):
        def ease(k): return (1 if k>=0 else -1)*abs(k)**.71
        return [(rx*ease(cos(t)),offset+ry*ease(sin(t)),z) for t in circle(32)]
    def section(profile,paint):
        m.loft([oval(*v) for v in profile],paint)
    section([(-164,9.6,14.3),(-163,11.2,16),(-157,13,18),(-146,13.8,18),
             (-131,13.1,16.6),(-103,14.2,17.8),(-76,13.9,17.4),
             (-56,12.8,16),(-45,13,16),(-38,13.8,18.4)],GRIP)
    section([(-167,9.2,14),(-166,11.4,15.8),(-163,12.4,17.1),
             (-158,13.9,18.7),(-155,14.1,18.8),(-154,13.3,18.2)],DARK)
    section([(-155,13.3,18.5),(-154,13.8,18.6),(-153,13.6,18.5)],SATIN)
    section([(-47,12.2,16.5),(-44,14.1,17),(-40,14.4,18.5),
             (-38,14.6,20),(-36,13.9,21)],DARK)
    section([(-39,12.9,20.2),(-38,14.1,25),(-36,14.6,32,1.5),
             (-32,14.7,34,2),(-29,14,32.5,2),(-28,13.2,29,2)],BLUED)
    section([(-29,12,23),(-28,12,24),(-26,11,24),(-25,10.5,22)],SATIN)
    for side in (-1,1):
        def pad(x,z,radius,color):
            m.tube([(side*(x-3),0,z),(side*x,0,z)],radius,color,20,axis=(0,0,1))
        # Softly dished overmoulds with two circular stamped emblems.
        profiles=((-152,13,9),(-146,14,12),(-129,14.6,12.3),(-109,15,13),
                  (-88,15,13),(-62,14.5,11),(-50,13.8,9),(-48,13,8))
        rings=[]
        for z,x,r in profiles:
            rings.append([(side*u,v*r,z) for u,v in (
                (9,-.8),(x-1,-1),(x,-.83),(x+.45,-.48),(x+.52,.48),(x,.83),
                (x-1,1),(9,.8))])
        m.loft(rings,OLIVE)
        for z in (-137,-62):
            pad(15.6,z,4.35,GRIP)
            pad(15.98,z,3.16,SATIN)
            m.tube([(side*15.6,0,z),(side*16.35,0,z)],1.7,INK,6,axis=(0,0,1))
        for j in range(11):
            z=-120+j*4.1
            for sign in (-1,1):
                m.tube([(side*15.34,sign*.2,z),(side*15.25,sign*6.4,z+2.4),
                        (side*14.44,sign*11.82,z+3.9)],.71,GRIP,8)
        # Edge nicks interrupt the long uninterrupted band of paint.
        rng=Random(164+side)
        for j in range(13):
            z=rng.uniform(-147,-54)
            y=rng.choice((-1,1))*rng.uniform(12.0,14.)
            m.tube([(side*11.4,y,z),(side*11.57,y*.946,z+2.)],[.41,.12],BLUED,6)


def build():
    m=Carving()
    facets(m)
    trim(m)
    center=[.5*(min(axis)+max(axis)) for axis in zip(*m.p)]
    m.p[:]=[tuple((pt[i]-center[i])*.001 for i in range(3)) for pt in m.p]
    return {"ValeKnife":[m.finish("ValeKnife")]}
