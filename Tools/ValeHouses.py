"""Greywater tenements. Street datum is the foot of the front wall, facing +X.

Each house and its cullable layer of joinery occupy the same 10 by 9 metre
plot. Coordinates are metres. Keep the walls closed behind the short-range
details so that the building also works on exposed corners and cliffs.
"""

from math import cos, sin, pi
from random import Random

import InnBay
import InnDoor
import WyndMasonry
from InnRoof import relief, truss
from Keep import Carving, pointed, circle

OAK = "33_91_68_52"
BLACK = "33_57_45_37"
TAR = "33_44_36_31"
WOOD = ("33_94_79_61", "33_84_65_51", "33_68_54_42", "33_101_78_61")
IRON = "34_58_56_53"
PATINA = "38_72_76_67"
ASH = "32_122_117_108"
TRIM = "32_143_137_127"
SHADE = "32_90_88_86"
QUOINS = (ASH, "32_113_110_106", "32_134_127_117", "32_108_105_101")
CLOUD = "23_30_37_43"
HEARTH = ("23_145_92_55", "23_110_69_34", "23_170_111_70")
LIME = "39_146_136_120"
SLATE = "46_65_70_77"
LEAD = "34_68_71_77"
MASONRY = ("45_124_120_112", "45_109_108_106", "45_124_109_97",
           "45_98_98_102", "45_108_104_97")

# Storeys, upper-floor projection, gable rise, porch centre, porch scale.
PLOTS = ((4, .00, 6.63, 1.06, 1.00),  # Crow steps, paired stone lancets.
         (3, .70, 6.98, -.52, .94),  # Deep limewashed jetty.
         (4, .36, 4.26, -3.1, .98),  # Paired gables over a merchant house.
         (5, .00, 7.39, 1.11, 1.04),  # Tall stone lodging with hanging turret.
         (3, .56, 5.27, 1.04, .89))  # Timber-framed factor's lodging.
GROUND = 3.64
PITCH = 3.07


def place(m, start, x, y, angle):
    c, s = cos(angle), sin(angle)
    m.p[start:] = [(x+u*c-v*s, y+u*s+v*c, z) for u, v, z in m.p[start:]]


def stile(m, x, y, z, d, w, h, material, bevel=.017):
    """Chamfer the two exposed vertical arrises of an upright."""
    e = min(bevel, d*.4, w*.4)
    m.loft([[(x+u, y+v, level) for u, v in
             ((-d, -w*.5), (-e, -w*.5), (0, e-w*.5),
              (0, w*.5-e), (-e, w*.5), (-d, w*.5))]
            for level in (z, z+h)], material)


def rail(m, x, y, z, d, w, h, material, bevel=.015):
    e = min(bevel, d*.4, h*.4)
    m.loft([[(x+u, v, z+t) for u, t in
             ((-d, 0), (-e, 0), (0, e), (0, h-e), (-e, h), (-d, h))]
            for v in (y-w*.5, y+w*.5)], material)


def arch(r, h, n):
    half = [pointed(r, h, j/n) for j in range(n+1)]
    return half + [(-a, b) for a, b in reversed(half[:-1])]


def pane(m, x, y, z, r, h, glass, edge, masonry):
    # Paired lancets. Ring sections are cut on the same centres as the glazing.
    spring = z+h-r*1.36
    arc = arch(r, r*1.36, 6)
    relief(m, x+.032, .056, [(y-r, z), (y+r, z)]+[(y+a, spring+b) for a,b in arc], glass)
    mould = ((-.039, .09), (.037, .09), (.097, .067), (.117, .042), (.092, 0), (-.025, 0))
    m.loft([[(x+depth, y+a*(1+inset/r), spring+b*(1+inset/r))
             for depth, inset in mould] for a,b in arc], edge)
    for side in (-1, 1):
        stile(m, x+.104, y+side*(r+.035), z, .14, .088, spring-z+.012, edge)
    if masonry:
        m.bow(x+.111, y, spring, r+.097, r*1.36+.121, .034, TRIM, 7, 5)
    rail(m, x+.079, y, spring-.12, .08, r*2, .063, edge)
    stile(m, x+.069, y, z, .052, .035, spring-z-.105, IRON)


def window(m, x, y, z, rng, stone=True, pair=True, light=None):
    mat = ASH if stone else BLACK
    width = 1.96 if pair else 1.23
    glass = rng.choice(HEARTH) if rng.random() < .116 else CLOUD
    if light is not None:
        glass = light
    for shift in ((-.421, .421) if pair else (0,)):
        pane(m, x, y+shift, z, .377 if pair else .478, 2., glass, mat, stone)
    rail(m, x+.24, y, z-.15, .35, width, .145, mat, .028)
    rail(m, x+.16, y, z-.22, .22, width-.12, .087, SHADE if stone else OAK)
    for d in (-1, 1):
        stile(m, x+.14, y+d*(width*.5-.1), z, .18, .142, 1.47, mat)
        rail(m, x+.205, y+d*(width*.5-.1), z+1.367, .23, .22, .136, mat)


def casement(m, y, sill, rng, h=1.56, width=1.06, timber=False):
    """Secondary openings in courts and narrow alleys."""
    light = rng.choice(HEARTH) if rng.random() < .116 else CLOUD
    relief(m, .026, .047, [(y+u*width, sill+v*h) for u, v in
                          ((-.5,0), (.5,0), (.5,.9), (.3,1), (-.3,1), (-.5,.9))], light)
    casing = OAK if timber else ASH
    for s in (-1, 1):
        stile(m, .105, y+s*width*.5, sill-.02, .17, .119, h+.06, casing)
    rail(m, .185, y, sill-.147, .27, width+.36, .15, casing)
    rail(m, .12, y, sill+h-.07, .18, width+.27, .193, casing)
    if timber or rng.random() < .68:
        rail(m, .078, y, sill+h*.63, .09, width, .069, BLACK)
        stile(m, .086, y, sill, .09, .086, h, BLACK)
    else:
        for side in (-1, 1):
            stile(m, .168, y+side*width*.254, sill+.02, .123, width*.491, h-.09, rng.choice(WOOD))
        for dz in (.19, h-.28):
            rail(m, .191, y, sill+dz, .038, width+.08, .054, IRON)


def return_walls(m, levels, x, rng):
    # Four different exposures. Long side walls have fewer openings by the roof.
    for xx, yy, angle in ((-9,0,pi), (-4.5,-4.99,-pi/2), (-4.5,4.99,pi/2)):
        k = len(m.p)
        for i in range(levels):
            low = 0 if not i else GROUND+(i-1)*PITCH
            if i:
                rail(m, .13, 0, low-.113, .18, 9.92 if xx == -9 else 8.93,
                     .17, BLACK if x else ASH)
            for y in ((-2.9,0,2.9) if xx == -9 else (-2.22,2.51)):
                casement(m, y, low+.83, rng, 1.77 if xx == -9 else 1.38,
                         1.19 if xx == -9 else .88)
        place(m, k, xx, yy, angle)


def jetty(m, x, z, rng):
    # Broad tie beams break the silhouette of the projected upper storeys.
    rail(m, x+.095, 0, z-.185, x+.19, 9.96, .235, BLACK, .036)
    for j in range(-4, 5):
        y = j*1.155
        rail(m, x+.177, y, z-.338, x+.237, .23, .169, rng.choice(WOOD))
        if abs(j) in (0, 1, 3):
            continue
        profile = [(-.07, -.993), (.078, -.992), (x*.12, -.816),
                   (x*.43, -.587), (x*.89, -.425), (x*.96, -.312), (-.07, -.312)]
        m.loft([[(a, y+s, z+h) for a,h in profile] for s in (-.113,.113)], OAK)
        stile(m, .133, y, z-1.115, .15, .208, .809, BLACK)
        m.tablet(.08, y, z-1.19, .25, .27, .139, ASH, .028)


def oriel(m, x, z):
    """Canted oak bay carried on two carved corbels."""
    outline = [(-.11,-1.332),(.637,-.892),(.637,.892),(-.11,1.332)]
    def profile(h, scale):
        return [(x+a*scale,b*scale,z+h) for a,b in outline]
    m.loft([profile(t,k) for t,k in ((.115,.49),(.177,.65),(.336,.987),
                                     (.413,1.039),(.46,1.),(.592,1.))], BLACK)
    m.loft([profile(.575,1.),profile(2.561,1.)],TAR)
    m.loft([profile(2.489,1.02),profile(2.578,1.07),profile(2.669,1.12)], OAK)
    m.loft([profile(2.662,1.145),profile(2.733,1.133),profile(3.17,.08)],SLATE)
    for y in (-.688,0,.688):
        m.loft([[(x+u,y+d,z+h) for u,h in
                 ((-.129,-.735),(.066,-.715),(.143,-.352),(.325,-.037),
                  (.522,.158),(.559,.385),(-.129,.476))]
                for d in (-.082,.082)], OAK)
        m.tablet(x+.051,y,z-.771,.319,.22,.123,BLACK,.019)
    for y in (-.426,.426):
        pane(m,x+.651,y,z+.643,.364,1.782,HEARTH[1],OAK,False)
    for s in (-1,1):
        k=len(m.p)
        pane(m,.012,0,z+.643,.293,1.778,HEARTH[1],OAK,False)
        place(m,k,x+.264,s*1.118,s*1.038)
        stile(m,x+.705,s*.873,z+.562,.139,.144,1.942,BLACK)
    rail(m,x+.746,0,z+.606,.147,1.92,.093,OAK)
    rail(m,x+.793,0,z+2.5,.265,1.993,.094,OAK)


def shutter(m, x, y, z, left, width, opening, rng):
    """Leaves vary in angle from one bay to the next."""
    s = -1 if left else 1
    k=len(m.p)
    for i in range(4):
        span=width*.25
        stile(m,.055,-s*(i+.5)*span,z,.079,span-.004,1.246,rng.choice(WOOD),.009)
    for h in (.182,1.067):
        rail(m,.081,-s*.486*width,z+h,.052,width+.021,.072,IRON)
        m.turn(.046,0,z+h-.078,[(0,.029),(.192,.029)],IRON,7)
    place(m,k,x+.161,y+s*width,opening*s)


def upper(m, variant, levels, x, rng):
    eave = GROUND+(levels-1)*PITCH
    lime = x and variant != 2
    if x:
        jetty(m, x, GROUND, rng)
    else:
        rail(m, .165, 0, GROUND-.275, .26, 9.96, .217, ASH)
        rail(m, .21, 0, GROUND-.154, .28, 10.01, .083, TRIM)
    if lime:
        m.tablet(x-.038, 0, GROUND, .099, 9.93, eave-GROUND, LIME)
    for i in range(1, levels):
        z = GROUND+(i-1)*PITCH
        for y in ((-3.22, 0, 3.22) if variant != 2 else (-3.72,-1.29,1.29,3.72)):
            if variant == 3 and y > 0 and i >= 2:
                continue   # The stair turret covers this bay.
            pair = variant not in (2, 3) or (variant == 3 and not y)
            if variant == 1 and i == 1 and y == 0:
                oriel(m,x,z)
            elif variant == 4:
                # Timber transoms below the loading loft.
                k=len(m.p)
                casement(m, y, z+.766, rng, 1.735, 1.311, True)
                place(m,k,x+.032,0.,0.)
            else:
                lit = HEARTH[1] if i == 2 and variant == 3 and y < 0 else None
                window(m, x, y, z+.64, rng, not lime, pair, lit)
                if rng.random()<.48:
                    closed = rng.random()<.55
                    for side in (-1,1):
                        if closed or rng.random() < .72:
                            angle = rng.uniform(.077,.172) if closed else rng.uniform(.612,2.193)
                            shutter(m,x,y,z+.659,side<0,.824 if pair else .5,angle,rng)
        if lime:
            rail(m, x+.12, 0, z+.308, .211, 9.96, .151, BLACK)
            rail(m, x+.123, 0, z+PITCH-.19, .175, 9.96, .23, BLACK)
            for s in (-1, 1):
                for w in (1.056,2.139,4.277,4.863):
                    stile(m, x+.084, s*w, z+.014, .17, .162, PITCH-.034, OAK)
                for a,b in ((1.051,2.14),(4.276,4.859)):
                    truss(m, x+.094, s*a, z+.404, s*b, z+1.65, .126, BLACK)
                    truss(m, x+.097, s*a, z+2.88, s*b, z+1.65, .131, BLACK)
            for k in range(-8,9):
                stile(m, x+.119, .568*k, z, .18, .086, .327, OAK)
        else:
            rail(m, x+.094, 0, z+PITCH-.17, .161, 9.94, .178, ASH)
            rail(m, x+.145, 0, z+PITCH-.093, .197, 10.01, .097, TRIM)
            for s in (-1,1):
                for j in range(8):
                    width = .36+(.236 if j%2 == 0 else 0.)
                    rail(m, x+rng.uniform(.06,.087), s*(4.99-width*.5), z+j*.363, .18,
                         width, .356, rng.choice(QUOINS))
    return eave


def stack(m, x, y, eave, height, n, color):
    """Tapered flues with dog-tooth string courses and soot-dark pots."""
    width = .45*n+.32
    m.tablet(x,y,eave,width,.729,height,color,.041)
    top = eave+height
    for dz, extra, h, mat in ((-.97,.087,.086,SHADE),(-.818,.094,.13,ASH),
                              (-.38,.126,.134,ASH),(-.223,.219,.214,TRIM)):
        m.tablet(x,y,top+dz,width+extra,.734+extra,h,mat)
    for j in range(n):
        u = x+.442*(j-(n-1)*.5)
        m.turn(u,y,top-.042,[(0,.184),(.144,.189),(.267,.151),(.562,.133),(.604,.155),
                             (.687,.157),(.695,.112),(.53,.093)], "40_100_80_66",10)
        m.turn(u,y,top+.477,[(0,.114),(.061,.103)], "34_21_19_17",10)


def dormer(m, rng):
    # Narrow slates lap over the lead flashing above each dormer.
    relief(m,0,2.42,[(-.826,-.14),(.826,-.14),(.826,1.38),(0,2.56),
                      (-.826,1.38)],BLACK)
    casement(m,0,.15,rng,1.082,.793,True)
    for s in (-1,1):
        m.loft([[(x,s*a,z) for a,z in ((0,2.58),(.984,1.14),(.984,1.287),(0,2.76))]
                for x in (-2.54,.21)],SLATE)
        truss(m,.203,0,2.611,s*.984,1.208,.108,OAK)
        stile(m,.126,s*.759,-.14,.217,.127,1.665,OAK)
    m.tube([(x,0,2.742) for x in (-2.56,.224)],.071,LEAD,7,axis=(0,0,1))


def roof(m, variant, eave, x, rise, rng):
    """Overlapping slate fields, staggered gables and dressed stone skewputts."""
    twin = variant == 2
    run = 2.5 if twin else 5.
    for ridge in ((-2.5,2.5) if twin else (0,)):
        h = rise+(.38 if ridge < 0 else 0.)
        peak = eave+h
        outline = [(ridge-run, eave-.065), (ridge+run, eave-.065), (ridge, peak)]
        relief(m,x-.006,x+8.99,outline,MASONRY[variant])
        if variant in (1,4):
            relief(m,x+.013,.058,outline,LIME)
            for y in (-3.,-1.38,0.,1.38,3.):
                stile(m,x+.107,y,eave-.07,.159,.169,h*(1-abs(y)/5.)+.108,BLACK)
            rail(m,x+.137,0,eave+.097,.214,10.,.148,OAK)
            rail(m,x+.127,0,eave+h*.49,.19,5.27,.179,BLACK)
            for s in (-1,1):
                truss(m,x+.137,1.38*s,eave+.26,3.*s,eave+h*.399,.169,BLACK)
                truss(m,x+.143,1.38*s,eave+h*.46,3.*s,eave+.221,.139,OAK)
        if variant != 4:
            window(m,x+.015 if variant != 1 else x+.14,ridge,eave+.582,rng,
                   variant != 1,not twin)
        if h > 5.7:
            m.rosette(x+.163,ridge,eave+h*.571,.427,0,SHADE,.263,18)
            m.rosette(x+.231,ridge,eave+h*.571,.322,4,TRIM,.15,20)
        k = len(m.p)
        casement(m,-ridge,eave+.511,rng,1.55,1.27)
        place(m,k,-9,0,pi)
        for s in (-1,1):
            # A rolled lip and raised seam give each pitch a crisp silhouette.
            lip = .066 if twin and ridge*s < 0 else .186
            m.loft([[(xx,ridge+s*(run-u),eave+u*h/run+t)
                     for u,t in ((-lip,-.082),(-lip,.056),(-lip+.033,.107),
                                 (run,.107),(run,-.116))]
                    for xx in (-9.155,x+.229)],SLATE)
            gutter = ridge+s*(run+lip)
            m.tube([(u,gutter,eave-lip*h/run-.023) for u in (-9.21,x+.281)],
                   .103,PATINA,9,axis=(0,0,1))
            # Extra physical laps at the eave rows, visible edge-on from below.
            for i in range(5):
                u=i*.196*run/h
                z=eave+u*h/run+.102
                m.loft([[(xx,ridge+s*(run-u-d),z+t)
                         for d,t in ((0,-.015),(0,.045),(.17*run/h,.159))]
                        for xx in (-9.142,x+.213)],"27_61_65_73")
            if not twin and variant != 3:
                for p in ((-2.12,-5.092) if variant == 0 else (-4.825,)):
                    k=len(m.p)
                    dormer(m,rng)
                    place(m,k,p,s*4.27,s*pi/2)
                    m.p[k:]=[(a,b,c+eave+.135*h) for a,b,c in m.p[k:]]
            for g in (x+.26,-9.119):
                truss(m,g,ridge+s*(run+lip),eave-lip*h/run,ridge,peak+.031,.253,BLACK)
                truss(m,g+.037,ridge+s*(run+lip),eave-lip*h/run+.153,ridge,peak+.19,.109,ASH)
            if variant in (0,2,3):
                n = 7 if twin else 12
                step = run/n
                for j in range(n):
                    y = ridge+s*(j+.5)*step
                    high = peak-j*h/n+.518
                    rail(m,x+.262,y,high-h/n-.685,.392,step+.009,h/n+.691,rng.choice(QUOINS))
                    rail(m,x+.306,y,high,.47,step+.054,.112,TRIM,.022)
        m.tube([(u,ridge,peak+.129) for u in (-9.28,x+.297)],.139,LEAD,9,axis=(0,0,1))
        if variant != 4:
            m.turn(x+.168,ridge,peak+.025,[(0,.107),(.592,.134),(.694,.103),(.715,.065),
                                          (.83,.089),(.936,.079),(1.454,.016)],IRON,9)
        else:
            # Pulley above the paired loft shutters, with the current tackle tied off.
            k=len(m.p)
            for side in (-1,1):
                for j in range(5):
                    stile(m,.419,side*(j+.5)*.196,eave+.43,.126,.194,2.331,
                          rng.choice(WOOD),.009)
                for dz in (.827,2.216):
                    rail(m,.449,side*.761,eave+dz,.046,.635,.075,IRON)
            m.tablet(.44,0,eave+3.084,1.32,.158,.162,TAR)
            m.tube([(.334,0,eave+3.694),(.912,0,eave+3.177)],.032,IRON,7)
            wheel=[(1.+.157*cos(a),0,eave+3.073+.157*sin(a)) for a in circle(18)]
            m.tube(wheel,.037,IRON,7,True,(0,1,0))
            m.tube([(1.156,0,eave+3.1),(1.153,-.013,eave+1.889),
                    (1.084,-.544,eave+1.06),(.41,-.98,eave+.531)],.019,
                   "36_130_108_82",6,axis=(0,1,0))
            place(m,k,x,0.,0.)
    stack(m,-7.64,(-2.31 if twin else .8),eave,rise+rng.uniform(1.34,2.833),
          (3,2,2,3,1)[variant], MASONRY[variant])
    if variant in (1,2,3):
        stack(m,-2.47,(2.518 if twin else -1.732),eave,rise+.541,2,MASONRY[variant])


def turret(m, eave):
    """Small stair bartizan with a corbelled foot and an iron lightning rod."""
    y = 3.49
    z = eave-7.163
    x = -.516
    m.turn(x,y,z,[(0,.588),(.146,.68),(.253,.672),(.38,.92),(.529,.932),
                  (.738,1.18),(.843,1.207),(.953,1.329),(1.09,1.324)],ASH,24)
    m.turn(x,y,z+1,[(0,1.18),(7.471,1.183)],MASONRY[3],24)
    for dz in (1.08,4.31,7.474,8.22):
        m.turn(x,y,z+dz,[(0,1.17),(.083,1.234),(.184,1.245),(.229,1.207)],TRIM,24)
    for a in (-.82,0,.82):
        k=len(m.p)
        for dz in (1.76,4.95):
            pane(m,1.18,0,z+dz,.248,1.64,CLOUD,SHADE,False)
            rail(m,1.291,0,z+dz-.123,.249,.775,.126,TRIM)
        place(m,k,x,y,a)
    m.turn(x,y,z+8.416,[(0,1.367),(.114,1.407),(.292,1.25),(1.033,.971),
                         (4.722,.108),(4.948,.041)],SLATE,28)
    m.turn(x,y,z+13.22,[(0,.131),(.17,.136),(.274,.05),(1.288,.021)],IRON,12)
    for t in (.436,.751):
        m.tube([(x,y+s,z+13.22+t) for s in (-.214,.214)],.027,IRON,7)


GROUND_WINDOWS = ((-2.336,3.69),(-3.128,3.71),(-.073,3.598),(-2.12,3.647),(-2.672,3.72))


def tenement(m, variant):
    levels, x, rise, door, scale = PLOTS[variant]
    rng = Random(1709+variant)
    eave = GROUND+(levels-1)*PITCH
    wall = MASONRY[variant]
    # Floor plates seal the interior. Hide their joints behind the belt course.
    m.tablet(-4.5,0,-6,9.,9.98,GROUND+6,wall,.045)
    m.tablet((x-9)*.5,0,GROUND-.067,x+9,9.98,eave-GROUND+.067,wall,.046)
    for z, d in ((-.269,.242),(.036,.152)):
        rail(m,d*.61,0,z,d,9.98,.174,ASH)
    for s in (-1,1):
        for k in range(14):
            w = .386 if k%2 else .579
            rail(m,.11,s*(4.987-w*.5),-.465+k*.282,.277,w,.276,rng.choice(QUOINS))
    return_walls(m,levels,x,rng)
    upper(m,variant,levels,x,rng)
    roof(m,variant,eave,x,rise,rng)
    if variant == 3:
        turret(m,eave)

    # These openings are structural and stay visible at a distance.
    outline = [(-.784,0),(.784,0)] + [(a,b+1.81) for a,b in arch(.784,.918,9)]
    relief(m,.034,.101,[(door+y*scale,z*scale) for y,z in outline],TAR)
    for s in (-1,1):
        stile(m,.134,door+s*.981*scale,0.,.174,.348*scale,1.83*scale,ASH)
    m.bow(.103,door,1.81*scale,.935*scale,1.14*scale,.166*scale,ASH,10,6)
    for i, y in enumerate(GROUND_WINDOWS[variant]):
        pair = i == 0
        lit = HEARTH[0] if (variant,i) in ((0,0),(2,1),(4,0)) else CLOUD
        window(m,.049,y,.869,rng,True,pair,lit)
    for i,y in enumerate(GROUND_WINDOWS[variant]):
        rail(m,.154,y,.528,.162,1.54 if not i else .914,.113,TRIM)


def masonry(m, variant, door, scale, rng):
    # Each street-level stone has its own chipped arris. Clip their widths
    # where they meet the rebates and the square-ended lintels.
    cuts = [(door,1.083*scale,.0,3.16*scale),
            (GROUND_WINDOWS[variant][0],.99,.636,2.937),
            (GROUND_WINDOWS[variant][1],.619,.636,2.937)]
    y0 = -4.66
    z = .212
    for j in range(12):
        high = .212+(j+1)*.265+rng.uniform(-.018,.018)
        gaps = [(y0,4.66)]
        for center,r,low,top in cuts:
            if high < low or z > top:
                continue
            if z > 1.82*scale and center == door:
                r *= max(.07,(1-((z/scale-1.82)/1.42)**1.58)**.62)
            nxt = []
            for a,b in gaps:
                if a < center-r: nxt.append((a,min(b,center-r)))
                if b > center+r: nxt.append((max(a,center+r),b))
            gaps = nxt
        for a,b in gaps:
            while a < b-.06:
                end = a+rng.uniform(.372,.771)
                if end > b-.23: end=b
                chips = [rng.uniform(.009,.037) for _ in range(4)]
                depth = rng.uniform(.032,.051)
                rings=[]
                for x,w in ((-.026,.003),(depth-.011,.003),(depth,.016)):
                    l,r=a+w,end-w
                    s,t=z+w,high-w
                    ring=((l+chips[0],s),(r-chips[1],s),(r,s+chips[1]),(r,t-chips[2]),
                          (r-chips[2],t),(l+chips[3],t),(l,t-chips[3]),(l,s+chips[0]))
                    rings.append([(x+rng.uniform(-.002,.002),u,v) for u,v in ring])
                m.loft(rings,rng.choice(QUOINS))
                a=end
        z=high


def sconce(m, lit):
    """Copper lantern on a drawn bracket with a rolled end and darkened glass."""
    p=len(m.p)
    # Restrict the chasing to four visible leaves, leaving wider panes for light.
    WyndMasonry.repeat(m,4,WyndMasonry.pane,pi/8)
    for a in circle(8):
        m.tube([(cos(a)*r,sin(a)*r,z) for z,r in ((.071,.098),(.353,.112))],
               .011,IRON,6,axis=(0,1,0))
    m.turn(0,0,0,[(0,.068),(.016,.094),(.044,.092),(.049,.111),(.073,.115)],
           "25_117_87_59",8)
    m.turn(0,0,.342,[(0,.104),(.019,.134),(.034,.139),(.063,.119),(.087,.104),
                     (.126,.132),(.139,.121),(.196,.038),(.226,.021),(.25,.015)],IRON,8)
    m.turn(0,0,.453,[(0,.113),(.009,.136),(.022,.13)],"25_144_106_71",8)
    color = "23_239_160_76" if lit else "23_48_44_38"
    m.turn(0,0,.064,[(0,.096),(.047,.102),(.292,.109)],color,8)
    m.p[p:] = [(.7+x*1.24,2.5+y*1.24,2.18+z*1.24) for x,y,z in m.p[p:]]
    m.tablet(.096,2.5,2.401,.119,.158,.632,IRON)
    m.tablet(.426,2.5,2.925,.753,.073,.052,IRON)
    m.tube([(.118,2.5,2.514),(.269,2.5,2.714),(.409,2.5,2.816),
            (.578,2.5,2.902),(.692,2.5,2.93)],[.039,.032,.025,.024,.023],
           IRON,8,axis=(0,1,0))
    m.tube([(.7+.041*cos(a),2.5,2.914+.062*sin(a)) for a in circle(20)],
           .014,IRON,7,True,(0,1,0))
    m.turn(.801,2.5,2.887,[(0,.026),(.051,.052),(.099,.031),(.167,.009)],PATINA,9)


def working_front(m, v, rng):
    """A few traces of the tenants, all within the width of the flagged verge."""
    # Hoop-bound rain butt, its tapered staves cut a little proud of the water.
    if v in (1,2):
        y=1.412 if v == 2 else 1.379
        x=.423
        for a in circle(19):
            rings=[]
            lip=rng.uniform(.835,.852)
            for h,r in ((-.121,.24),(.12,.269),(.38,.288),(.683,.271),(lip,.254)):
                rings.append([(x+d*cos(a+t),y+d*sin(a+t),h) for t,d in
                              ((.008,r-.025),(.008,r-.005),(.023,r),
                               (.306,r),(.325,r-.005),(.325,r-.025))])
            m.loft(rings,rng.choice(WOOD))
        for z,r in ((.147,.276),(.329,.298),(.67,.284),(.779,.272)):
            hoop = [(0,r-.006),(.006,r),(.048,r),(.055,r-.005),(.055,r-.018),(0,r-.018)]
            m.loft([[(x+b*cos(a),y+b*sin(a),z+u) for u,b in hoop]
                    for a in circle(22)],IRON,True)
        m.turn(x,y,.711,[(0,.255),(.016,.247)],"41_46_54_53",22)
        # A loose escaped stave and two timbers left against the wall.
        for i in range(3):
            a=y+.441+i*.139
            h=rng.uniform(1.036,1.53)
            m.loft([[(u,a+dy,z) for u,z in ((.284,h),(.335,h),(.591,-.09),(.538,-.09))]
                    for dy in (-.061,.06)],rng.choice(WOOD))
    if v == 0:
        # Short billets shelter under the low hood by the left jamb.
        for j in range(6):
            for i in range(7-j//2):
                y=-1.214+i*.141+.075*(j//2)
                z=.052+j*.132
                r=rng.uniform(.069,.084)
                a=rng.uniform(0.,pi)
                profile=[(r*rng.uniform(.85,1.07),a+t) for t in circle(9)]
                m.loft([[(xx+rng.uniform(-.018,.018),y+rr*cos(t),z+rr*sin(t)) for rr,t in profile]
                        for xx in (.104,rng.uniform(.438,.631))],rng.choice(WOOD))
        for u in (-1.319,-.261):
            stile(m,.652,u,-.092,.133,.096,1.064,OAK)
        for j in range(4):
            m.tablet(.451,-1.231+.299*j,.876,.641,.293,.066,WOOD[j],.01)
    if v == 3:
        # Raised hood mouldings for the more formal lodging.
        for i,y in enumerate(GROUND_WINDOWS[v]):
            w=.995 if not i else .711
            m.tablet(.172,y,2.972,.427,2*w+.091,.139,ASH,.015)
            m.tablet(.184,y,3.092,.484,2*w+.199,.073,TRIM,.013)
            for s in (-1,1):
                m.turn(.163,y+s*w,.587,[(0,.169),(.188,.151),(.254,.115),
                       (.327,.107),(2.027,.093),(2.155,.12),(2.286,.144),
                       (2.399,.173)],ASH,12,.118)
    if v == 4:
        # Empty shelf. Board ends are pinned into a pair of split oak trusses.
        for j in range(4):
            m.tablet(.235+j*.145,-2.668,.691,.14,2.646,.084,WOOD[j],.009)
        for y in (-3.754,-1.582):
            stile(m,.249,y,-.125,.095,.119,.818,TAR)
            for z in (.12,.583):
                m.tube([(.229,y,z),(.274,y,z)],.023,IRON,8,axis=(0,1,0))
            m.tube([(.224,y,.218),(.669,y,.709)],.07,OAK,6,axis=(0,1,0))
            rail(m,.736,y,.627,.618,.133,.068,OAK)


def street(m, variant):
    levels, x, _, door, scale = PLOTS[variant]
    rng = Random(3451+variant)
    masonry(m,variant,door,scale,rng)
    # Salvage the inn's forged pintles, interrupted mouldings and oak leaves.
    p=len(m.p)
    InnDoor.door(m)
    m.p[p:] = [(.012+xx,door+(y-2.4)*scale,z*scale) for xx,y,z in m.p[p:]]
    for i,y in enumerate(GROUND_WINDOWS[variant]):
        for s in ((-1,1) if i == 0 and variant in (0,3) else (-1,)):
            k=len(m.p)
            InnBay.shutter(m,s,.86,2.32)
            a = s*(.14 if variant in (1,4) else -.04)
            # Open leaves clear the lamp and drain. Others are pinned shut.
            if variant == 1 and i == 0: a=-1.027*s
            radius = .835 if i == 0 else .542
            m.p[k:] = [(xx-.235,(yy+2.24-s*.88)*radius/.88,z) for xx,yy,z in m.p[k:]]
            place(m,k,.279,y+s*radius,a)
        # Real lead diamonds clipped at the springing line.
        for offset in ((-.421,.421) if not i else (0,)):
            r=.37 if not i else .466
            for side in (-1,1):
                for j in range(-1,7):
                    z=.87+.281*j
                    a=max(-r,(.86-z)/1.48)
                    b=min(r,((2.29 if not i else 2.163)-z)/1.48)
                    if b>a+.021:
                        m.tube([(.09,y+offset+side*t,z+t*1.48) for t in (a,b)],.009,IRON,4)
    sconce(m, variant != 3)
    working_front(m,variant,rng)
    # The elbow drains into the gutter, never into the projecting floor above.
    u = 4.707 if variant != 2 else -4.72
    top = GROUND+(levels-1)*PITCH
    path = [(.493,u,.123),(.358,u,.149),(.228,u,.29),(.202,u,.376),(.202,u,3.066),
            (x+.262,u,3.342),(x+.264,u,top-.43),(x+.24,u*1.064,top-.279),
            (x+.173,u*1.098,top-.237)]
    m.tube(path,.067,PATINA,14,axis=(0,1,0))
    for j in range(levels*2):
        y=.202 if j<2 else x+.263
        m.turn(y,u,.36+j*1.608,[(0,.067),(.016,.081),(.041,.086),
                  (.077,.075),(.084,.081),(.096,.065)],IRON,12)
        m.tablet(y-.115,u,.385+j*1.608,.193,.046,.071,IRON,.007)


def gallery(m):
    """Oak passage between two jetties. Its culvert-like soffit frames the keep."""
    rng=Random(308)
    m.tablet(0,0,.083,6.8,2.767,2.857,BLACK,.042)
    for i in range(21):
        m.tablet(-3.235+i*.3235,0,.058,.318,2.93,.133,rng.choice(WOOD),.011)
    for s in (-1,1):
        k=len(m.p)
        rail(m,.155,0,0,.33,6.83,.29,BLACK,.028)
        rail(m,.19,0,.253,.28,6.865,.097,OAK)
        rail(m,.203,0,2.616,.346,6.92,.263,BLACK)
        rail(m,.147,0,2.521,.238,6.887,.097,OAK)
        for j in range(-3,4):
            y=j*.94
            stile(m,.079,y,.339,.113,.821,.294,rng.choice(WOOD))
            casement(m,y,.736,rng,1.545,.583,True)
            for d in (-.15,.15):
                stile(m,.116,y+d,.434,.066,.041,.167,OAK)
        for j in range(-4,4):
            y=(j+.5)*.94
            stile(m,.193,y,.237,.237,.138,2.58,BLACK)
            m.tablet(.105,y,.247,.238,.184,.162,OAK)
            for t in (-1,1):
                truss(m,.179,y,2.307,y+t*.293,2.636,.097,OAK)
                m.tube([(.174,y,1.05+t*.6),(.219,y,1.05+t*.6)],.026,
                       IRON,7,axis=(0,1,0))
        for side in (-1,1):
            bracket=[(3.48,-1.51),(3.15,-1.51),(3.026,-1.177),
                     (2.76,-.822),(2.41,-.53),(2.132,-.395),(1.34,-.11),
                     (1.22,.019),(1.26,.147),(3.52,.147)]
            relief(m,.063,.23,[(side*a,z) for a,z in bracket],OAK)
            m.tube([(.083,side*a,z+.089) for a,z in bracket[1:8]],.054,BLACK,8)
            rail(m,.136,3.301*side,-1.488,.375,.412,.312,ASH)
        place(m,k,0,s*1.384,s*pi/2)
    for i in range(-3,4):
        m.tablet(i*.918,0,-.103,.21,2.954,.238,BLACK)
    # The roof is pitched across the street. Eaves shelter both window banks.
    for s in (-1,1):
        for r in range(10):
            joints = [-3.41]+[-3.41+(j-.5*(r%2))* .341+rng.uniform(-.011,.011)
                              for j in range(1,20+r%2)] + [3.41]
            for a,b in zip(joints,joints[1:]):
                y0,y1=r*.161+rng.uniform(-.008,.008),(r+1)*.161+.053
                def pos(x,y,h):
                    return (x,s*(1.661-y),2.826+y*1.075+h)
                m.loft([[pos(x,y,h) for y,h in ((y0,-.082),(y1,-.057),(y1,.019),(y0,.089))]
                        for x in (a+.002,b-.002)],rng.choice(("27_58_63_71","27_69_72_77","27_62_65_73")))
        m.tube([(x,1.68*s,2.788) for x in (-3.416,3.416)],.083,PATINA,9,axis=(0,0,1))
    relief(m,3.415,6.83,[(-1.646,2.78),(1.646,2.78),(0,4.59)],BLACK)
    m.tube([(x,0,4.634) for x in (-3.428,3.428)],.116,LEAD,10,axis=(0,0,1))


def build():
    result = {}
    for i, suffix in enumerate("ABCDE"):
        for tag, maker in (("House", tenement), ("Face", street)):
            name = "Vale"+tag+suffix
            model = Carving()
            maker(model, i)
            result[name] = [model.finish(name)]
    model = Carving()
    gallery(model)
    result["ValeGallery"] = [model.finish("ValeGallery")]
    return result
