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
from ValeTrade import cart

OAK = "33_91_68_52"
BLACK = "33_57_45_37"
TAR = "33_44_36_31"
WOOD = ("33_94_79_61", "33_84_65_51", "33_68_54_42", "33_101_78_61")
IRON = "34_58_56_53"
PATINA = "38_72_76_67"
ASH = "32_122_117_108"
TRIM = "32_143_137_127"
SHADE = "32_90_88_86"
QUOINS = (ASH, "32_113_110_106", "32_134_127_117", "32_108_105_101",
          "32_94_93_89", "32_108_99_85", "32_112_115_109", "32_124_119_105")
CLOUD = "23_30_37_43"
HEARTH = ("23_116_77_48", "23_89_57_33", "23_130_91_62")
LIME = "39_106_104_93"
SLATE = "46_65_70_77"
LEAD = "34_68_71_77"
MASONRY = ("45_111_108_102", "45_98_98_92", "45_111_102_94",
           "45_96_96_99", "45_101_99_92", "45_102_98_87", "45_117_110_98")
SALVAGE = ("33_72_65_56", "33_94_84_67", "33_68_61_52", "33_112_100_80")

# Storeys, upper-floor projection, gable rise, porch centre, porch scale.
PLOTS = ((4, .00, 6.63, 1.06, 1.00),  # Crow steps, paired stone lancets.
         (3, .70, 6.98, -.52, .94),  # Deep limewashed jetty.
         (4, .36, 4.26, -3.1, .98),  # Paired gables over a merchant house.
         (5, .00, 7.39, 1.11, 1.04),  # Tall stone lodging with hanging turret.
         (3, .56, 5.27, 1.04, .89),  # Timber-framed factor's lodging.
         (3, .70, 5.14, -.52, .94),  # Long drying loft on the quay.
         (2, .00, 3.17, 1.04, 1.00))  # Croft with a stone byre end.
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


def rail(m, x, y, z, d, w, h, material, bevel=.015, spans=1):
    e = min(bevel, d*.4, h*.4)
    m.loft([[(x+u, v, z+t) for u, t in
             ((-d, 0), (-e, 0), (0, e), (0, h-e), (-e, h), (-d, h))]
            for v in (y+w*(j/spans-.5) for j in range(spans+1))], material)


def arch(r, h, n):
    half = [pointed(r, h, j/n) for j in range(n+1)]
    return half + [(-a, b) for a, b in reversed(half[:-1])]


def pane(m, x, y, z, r, h, glass, edge, masonry, recess=0.):
    # Paired lancets. Ring sections are cut on the same centres as the glazing.
    spring = z+h-r*1.36
    arc = arch(r, r*1.36, 6)
    relief(m, x+.032-recess, .056, [(y-r, z), (y+r, z)]+[(y+a, spring+b) for a,b in arc], glass)
    mould = ((-.039-recess, .09), (.037, .09), (.097, .067), (.117, .042),
             (.092, 0), (-.025-recess, 0))
    m.loft([[(x+depth, y+a*(1+inset/r), spring+b*(1+inset/r))
             for depth, inset in mould] for a,b in arc], edge)
    for side in (-1, 1):
        stile(m, x+.104, y+side*(r+.035), z, .14+recess, .088, spring-z+.012, edge)
    if masonry:
        m.bow(x+.111, y, spring, r+.097, r*1.36+.121, .034, TRIM, 7, 5)
    rail(m, x+.079-recess, y, spring-.12, .08, r*2, .063, edge)
    stile(m, x+.069-recess, y, z, .052, .035, spring-z-.105, IRON)


def window(m, x, y, z, rng, stone=True, pair=True, light=None, recess=0.):
    mat = ASH if stone else BLACK
    width = 1.96 if pair else 1.23
    glass = rng.choice(HEARTH[:2]) if rng.random() < .052 else CLOUD
    if light is not None:
        glass = light
    for shift in ((-.421, .421) if pair else (0,)):
        pane(m, x, y+shift, z, .377 if pair else .478, 2., glass, mat, stone, recess)
    rail(m, x+.24, y, z-.15, .35+recess, width, .145, mat, .028)
    rail(m, x+.16, y, z-.22, .22, width-.12, .087, SHADE if stone else OAK)
    for d in (-1, 1):
        stile(m, x+.14, y+d*(width*.5-.1), z, .18, .142, 1.47, mat)
        rail(m, x+.205, y+d*(width*.5-.1), z+1.367, .23, .22, .136, mat)


def casement(m, y, sill, rng, h=1.56, width=1.06, timber=False, loft=False):
    """Secondary openings in courts and narrow alleys."""
    light = rng.choice(HEARTH) if rng.random() < (.116 if loft else .043) else CLOUD
    relief(m, .026, .047, [(y+u*width, sill+v*h) for u, v in
                          ((-.5,0), (.5,0), (.5,.9), (.3,1), (-.3,1), (-.5,.9))], light)
    casing = OAK if timber else ASH
    for s in (-1, 1):
        stile(m, .105, y+s*width*.5, sill-.02, .17, .119, h+.06, casing)
    rail(m, .185, y, sill-.147, .27, width+.36, .15, casing)
    rail(m, .12, y, sill+h-.07, .18, width+.27, .193, casing)
    if timber or rng.random() < .55:
        rail(m, .078, y, sill+h*.63, .09, width, .069, BLACK)
        stile(m, .086, y, sill, .09, .086, h, BLACK)
    else:
        for j in range(5):
            stile(m, .168, y+(j-2)*width*.2, sill+.02, .123, width*.2-.009,
                  h-.09-.013*sin(8*j+y), rng.choice(SALVAGE), .008)
        for dz in (.19, h-.28):
            rail(m, .191, y, sill+dz, .038, width+.08, .054, IRON)


def chimney_breast(m, top):
    # A sandstone flue rises along the party wall and narrows at the gable.
    # Keep its face inside the depth already taken by the return sills.
    rings=[]
    for z,w in ((-2.,.844),(2.1,.844),(3.05,.566),(top-.94,.566),
                (top-.18,.41),(top+.16,.41)):
        rings.append([(u,v,z) for u,v in ((-.14,-w),(.116,-w),(.174,.07-w),
                                         (.174,w-.07),(.116,w),(-.14,w))])
    m.loft(rings,"45_99_97_91")
    for z,w in ((.37,1.78),(2.04,1.77),(3.076,1.273),(top-.97,1.23)):
        rail(m,.214,0,z,.278,w,.151,SHADE)
        rail(m,.229,0,z+.09,.29,w+.09,.082,ASH)
    stack(m,-.31,0,top-.34,3.28,1,"45_110_105_98")


def return_walls(m, variant, levels, x, rng):
    # Four different exposures. Long side walls have fewer openings by the roof.
    for xx, yy, angle in ((-9,0,pi), (-4.5,-4.99,-pi/2), (-4.5,4.99,pi/2)):
        k = len(m.p)
        if yy and (variant in (0,4) or (variant==2 and yy<0)):
            chimney_breast(m,GROUND+(levels-1)*PITCH)
        for i in range(levels):
            low = 0 if not i else GROUND+(i-1)*PITCH
            if i:
                rail(m, .13, 0, low-.113, .18, 9.92 if xx == -9 else 8.93,
                     .17, BLACK if x else ASH)
            for y in ((-2.9,0,2.9) if xx == -9 else (-2.22,2.51)):
                casement(m, y, low+.83, rng, 1.77 if xx == -9 else 1.38,
                         1.19 if xx == -9 else .88)
                if yy and (i==0 or variant==3):
                    # Deep stone relief on windows facing the lane.
                    for s in (-1,1):
                        stile(m,.137,y+s*.523,low+.71,.195,.144,1.58,ASH)
                        rail(m,.136,y+s*.394,low+.511,.184,.182,.197,SHADE)
                    rail(m,.183,y,low+2.31,.21,1.43,.089,TRIM)
                    for d in (-.256,.256):
                        stile(m,.063,y+d,low+.832,.04,.026,1.31,IRON,.004)
                if i==0 and yy:
                    # The pavement often lies well below the back of a house.
                    # A grille replaces a blank cellar wall on those slopes.
                    rail(m,.036,y,-1.09,.115,.854,.501,TAR)
                    rail(m,.133,y,-.602,.164,1.11,.154,ASH)
                    for j in range(-2,3):
                        stile(m,.084,y+.154*j,-1.115,.051,.034,.525,IRON,.007)
        place(m, k, xx, yy, angle)


def jetty(m, x, z, rng):
    # Broad tie beams break the silhouette of the projected upper storeys.
    rail(m, x+.095, 0, z-.185, x+.19, 9.96, .235, BLACK, .036)
    for j in range(-4, 5):
        y = j*1.155
        rail(m, x+.177, y, z-.338, x+.237, .23, .169, rng.choice(WOOD))
        # Rain checks the exposed end grain. A dark iron strap keeps the
        # most weathered outside joists together.
        if j in (-4,-1,2,4):
            rail(m,x+.122,y,z-.352,.082,.252,.203,IRON,.009)
            m.tube([(x+.166,y,z-.257),(x+.198,y,z-.257)],.038,BLACK,7,axis=(0,1,0))
        if abs(j) in (0, 1, 3):
            continue
        # A swept knee thins away from its seat and thickens at the shoulder.
        # Cut a broad, uneven bevel on the face that catches the sky.
        profile=[]
        for i in range(8):
            t=i/7
            u=.057+(x-.027)*t**1.34
            h=z-.989+.621*(1-(1-t)**1.62)
            d=.101+.048*(2*t-1)**2
            edge=.024+.011*sin(11*i+j)
            profile.append([(u+a,y+b,h-a) for a,b in
                           ((-d,-.112),(d-edge,-.112),(d,-.112+edge),
                            (d,.112-edge),(d-edge,.112),(-d,.112))])
        m.loft(profile,OAK)
        stile(m, .133, y, z-1.115, .15, .208, .809, BLACK)
        m.tablet(.08, y, z-1.19, .25, .27, .139, ASH, .028)
    # The soffit has its own narrow planks, visible on the uphill approach.
    for j in range(-14,15):
        rail(m,x-.022,j*.343,z-.077+.013*sin(17*j),x+.059,.342,.083,WOOD[j%4],.009)


def oriel(m, x, z, boarded):
    """Canted oak bay. The lower stone corbels clear the cooper's oilskin."""
    first=len(m.p)
    outline = [(-.11,-1.332),(.637,-.892),(.637,.892),(-.11,1.332)]
    def profile(h, scale):
        return [(x+a*scale,b*scale,z+h) for a,b in outline]
    m.loft([profile(t,k) for t,k in ((.115,.49),(.177,.65),(.336,.987),
                                     (.413,1.039),(.46,1.),(.592,1.))], BLACK)
    m.loft([profile(.575,1.),profile(2.561,1.)],TAR)
    m.loft([profile(2.489,1.02),profile(2.578,1.07),profile(2.669,1.12)], OAK)
    m.loft([profile(2.662,1.145),profile(2.733,1.133),profile(3.17,.08)],SLATE)
    for y in (-.688,0,.688):
        if boarded:
            # The projected storey sits 70 cm beyond the stone. Carry the
            # knees inward to a plate above the arch, below the jetty floor.
            knee=((-x,-.735),(.141-x,-.715),(.279-x,-.527),(.457-x,-.368),
                  (.026,-.19),(.349,-.024),(.522,.158),(.559,.385),
                  (.266,.419),(-.287,-.09),(-x,-.423))
            m.tablet(.151,y,z-.771,.389,.22,.123,BLACK,.019)
            m.tube([(.159,y+t,z-.559) for t in (-.103,.103)],.036,IRON,8)
        else:
            knee=((-.129,.104),(.129,.114),(.286,.153),(.453,.226),
                  (.543,.316),(.565,.421),(-.129,.476))
        m.loft([[(x+u,y+d,z+h) for u,h in knee]
                for d in (-.082,.082)], OAK if boarded else ASH)
    for y in (-.426,.426):
        pane(m,x+.651,y,z+.643,.364,1.782,CLOUD,OAK,False)
        for h in (.937,1.318,1.693):
            rail(m,x+.714,y,z+h,.047,.742,.029,LEAD,.005)
    # The drip edge wraps the exposed cheek rather than ending at the mitre.
    m.loft([profile(2.624,1.11),profile(2.662,1.191),profile(2.702,1.194),
            profile(2.735,1.12)],LEAD)
    for s in (-1,1):
        k=len(m.p)
        pane(m,.012,0,z+.643,.293,1.778,CLOUD,OAK,False)
        place(m,k,x+.264,s*1.118,s*1.038)
        stile(m,x+.705,s*.873,z+.562,.139,.144,1.942,BLACK)
        for dz in (.681,2.345):
            rail(m,x+.774,s*.873,z+dz,.193,.192,.082,IRON,.008)
        # Twin upright seams on the two hips of the projecting roof.
        m.tube([(x+.731,s*1.029,z+2.702),(x+.059,s*.076,z+3.181)],.031,LEAD,7)
    rail(m,x+.746,0,z+.606,.147,1.92,.093,OAK)
    rail(m,x+.793,0,z+2.5,.265,1.993,.094,OAK)
    if boarded:
        # One damaged light in the jetty. Cut the patch short of the stone
        # arch and fasten the two ends to the outer post and central stile.
        for j in range(5):
            h=z+.726+j*.216
            rail(m,x+.809,-.419,h,.091,.96+.047*sin(23*j),
                 .203,SALVAGE[j%4],.009)
            for y in (-.819,-.026):
                m.tube([(x+.803,y,h+.103),(x+.822,y,h+.103)],
                       .014,IRON,6,axis=(0,1,0))
    # The stone house carries a deeper bay than the jettied one. Let its
    # outer corners drop a little, without opening the wall-side joint.
    m.p[first:]=[(x+(u-x)*(1.13 if boarded else 1.53),v,
                  h-max(0.,u-x)*(.077+.021*v)) for u,v,h in m.p[first:]]


def shutter(m, x, y, z, left, width, opening, rng):
    """Leaves vary in angle from one bay to the next."""
    s = -1 if left else 1
    k=len(m.p)
    for i in range(4):
        span=width*.25
        mat=rng.choice(WOOD)
        bottom=z+.028*sin(y*2.31+i*6.88+z*5.)
        mid=-s*(i+.5)*span
        r=span*.5-.003
        bow=.012*sin(i+y-z)+.022
        m.loft([[(u+warp,mid+v,h) for u,v in
                 ((-.024,-r),(.043,-r),(.055,.011-r),(.055,r-.011),(.043,r),(-.024,r))]
                for h,warp in ((bottom,-.006),(z+.57,bow),(z+1.246,0.))],mat)
    for h in (.182,1.067):
        rail(m,.081,-s*.486*width,z+h,.052,width+.021,.072,IRON)
        m.turn(.046,0,z+h-.078,[(0,.029),(.192,.029)],IRON,7)
    if left and z<5.:
        truss(m,.098,-s*.069,z+.223,-s*(width-.07),z+1.063,.086,SALVAGE[2])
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
            if i == 1 and ((variant == 1 and y == 0) or (variant == 0 and y < 0)):
                k=len(m.p)
                oriel(m,x,z,variant==1)
                place(m,k,0,y,0.)
            elif variant == 4:
                # Timber transoms below the loading loft.
                k=len(m.p)
                casement(m, y, z+.766, rng, 1.735, 1.311, True)
                place(m,k,x+.032,0.,0.)
            else:
                lit = HEARTH[1] if i == 2 and variant == 3 and y < 0 else None
                window(m, x, y, z+.64, rng, not lime, pair, lit)
                if rng.random()<.66:
                    closed = rng.random()<.71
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
    casement(m,0,.15,rng,1.082,.793,True,loft=True)
    for s in (-1,1):
        m.loft([[(x,s*a,z) for a,z in ((0,2.58),(.984,1.14),(.984,1.287),(0,2.76))]
                for x in (-2.54,.21)],SLATE)
        truss(m,.203,0,2.611,s*.984,1.208,.108,OAK)
        stile(m,.126,s*.759,-.14,.217,.127,1.665,OAK)
    m.tube([(x,0,2.742) for x in (-2.56,.224)],.071,LEAD,7,axis=(0,0,1))


def long_roof(m, variant, eave, x, rise, rng):
    """A ridge parallel to the street. Exposed gable heads carry the flues."""
    centre=(x-9.)*.5
    run=x-centre
    pitch=rise/run
    ridge=eave+rise
    farm=variant==6
    k=len(m.p)
    relief(m,4.98,9.96,[(-run,eave-.081),(run,eave-.081),(0,ridge)],MASONRY[variant])
    place(m,k,centre,0.,pi/2)
    for side in (-1,1):
        for direction in (-1,1):
            # Individual inclined skew stones with lead flashing beneath.
            k=len(m.p)
            for j in range(9):
                a=(j+.008)/9
                b=(j+.993)/9
                h=rng.uniform(.227,.291)
                m.loft([[(u,direction*run*t,ridge-t*rise+v)
                         for u,v in ((-.223,-.148),(.129,-.148),(.129,h-.034),
                                     (.097,h),(-.192,h),(-.223,h-.027))]
                        for t in (a,b)],rng.choice(QUOINS))
            place(m,k,centre,side*4.984,side*pi/2)
        # The roof runs into the skew at each end. The first courses have
        # chipped and displaced slate tails, visible over the gutter.
        def slate(t,up):
            return centre+side*(run-t),eave+t*pitch+up
        m.loft([[(u,y,h) for u,h in (slate(-.317,-.086),slate(-.317,.053),
                                      slate(run,.053),slate(run,-.086))]
                for y in (-4.934,4.934)],SLATE)
        for row in range(3):
            seam=-4.862
            while seam<4.86:
                end=seam+rng.uniform(.242,.394)
                if end>4.713:
                    end=4.862
                toe=-.309+row*.216+rng.uniform(-.028,.022)
                m.loft([[(u,y,h+tilt) for u,h in (slate(toe,.018),slate(toe,.101),
                                                  slate(toe+.297,.063),slate(toe+.297,.018))]
                        for y,tilt in ((seam+.004,0.),(end-.004,rng.uniform(-.018,.016)))],
                       rng.choice(("27_61_65_73","27_76_75_76","27_55_62_69")))
                seam=end
        lip=centre+side*(run+.336)
        level=eave-.317*pitch-.037
        m.tube([(lip,y,level) for y in (-4.981,4.987)],.097,PATINA,9)
        for j in range(15):
            a=-4.714+j*.671
            m.loft([[(lip+side*u,y,level+v) for u,v in
                     ((-.53,-.311),(-.251,-.261),(.052,-.095),(.052,-.041),(-.53,.148))]
                    for y in (a-.063,a+.063)],rng.choice(WOOD))
        # The farmhouse has a single pot and a low, unbroken windward slope.
        if side<0 or not farm:
            stack(m,centre,side*4.517,eave,rise+rng.uniform(1.1,1.696),
                  1 if farm else 2,MASONRY[variant])
    m.tube([(centre,y,ridge+.062) for y in (-5.06,5.06)],.129,LEAD,9)
    for y in ((1.112,) if farm else (-3.08,.098,3.066)):
        k=len(m.p)
        dormer(m,rng)
        m.p[k:]=[(x-.467+u,v+y,eave+.467*pitch+.047+h*min(.94,pitch*.87))
                 for u,v,h in m.p[k:]]


def long_front(m, variant, x, rng):
    """Low ashlar crofts and the two-tier timber drying lofts on the quay."""
    if variant==6:
        rail(m,.123,0,GROUND-.123,.179,9.981,.141,SHADE)
        for y in (-2.685,1.04,3.619):
            casement(m,y,GROUND+.548,rng,1.319,.858)
            for s in (-1,1):
                rail(m,.195,y+s*.359,GROUND+.192,.28,.168,.239,SHADE)
        return
    jetty(m,x,GROUND,rng)
    for floor in range(2):
        base=GROUND+floor*PITCH
        face=x+.108
        rail(m,face+.081,0,base,.231,9.983,.229,BLACK)
        rail(m,face+.048,0,base+2.831,.25,9.973,.226,BLACK)
        # Timber posts at unequal intervals frame a long row of vents above
        # the shop. A few louvres have been boarded over against the weather.
        posts=(-4.801,-3.392,-1.413,.015,1.481,3.397,4.819)
        for y in posts:
            stile(m,face+.087,y,base+.183,.231,.154,2.734,BLACK,.027)
        for j,(a,b) in enumerate(zip(posts,posts[1:])):
            w=b-a-.109
            mid=(a+b)*.5
            if not floor and j in (1,4):
                k=len(m.p)
                casement(m,mid,base+.746,rng,1.693,1.277,True)
                place(m,k,x+.051,0,0)
                continue
            rail(m,face-.071,mid,base+.208,.092,w,2.634,TAR)
            if floor and j!=4:
                for i in range(9):
                    z=base+.325+i*.287
                    m.loft([[(face+u,y,z+v) for u,v in
                             ((-.062,.228),(.091,-.011),(.156,.013),(-.006,.251))]
                            for y in (a+.071,b-.071)],rng.choice(WOOD))
            else:
                count=round(w/.187)
                for i in range(count):
                    yy=mid+w*((i+.5)/count-.5)
                    foot=base+rng.uniform(.213,.269)
                    stile(m,face+rng.uniform(-.024,.017),yy,foot,.095,w/count-.008,
                          base+2.852-foot,rng.choice(SALVAGE if j==4 else WOOD),.008)
                truss(m,face+.071,a+.073,base+(.284 if mid<0 else 2.78),
                      b-.073,base+(2.78 if mid<0 else .284),.122,BLACK)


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
            if not twin or s*ridge > 0:
                # Tapered tails beneath the gutter, framed between party walls.
                for j in range(11):
                    start=-8.79+(8.57+x)*j/10
                    foot=eave-lip*h/run-.016
                    m.loft([[(a,gutter+s*b,foot+c) for b,c in
                             ((-.36,-.315),(-.203,-.293),(.047,-.124),
                              (.047,-.036),(-.36,.012))]
                            for a in (start,start+.119)],WOOD[(j+variant)%4])
            # Extra physical laps at the eave rows, visible edge-on from below.
            for i in range(5):
                u=i*.196*run/h
                z=eave+u*h/run+.102
                m.loft([[(xx,ridge+s*(run-u-d),z+t)
                         for d,t in ((0,-.015),(0,.045),(.17*run/h,.159))]
                        for xx in (-9.142,x+.213)],"27_61_65_73")
            if not twin and variant != 3:
                for p in ((-2.12,-6.91) if variant==0 else (-6.78,) if variant==4 else (-4.825,)):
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
                    high = peak-j*h/n+.518+.022*sin(j*31.8+variant+s)
                    rail(m,x+.262,y,high-h/n-.685,.392,step+.009,h/n+.691,rng.choice(QUOINS))
                    rail(m,x+.306,y,high,.47,step+.054,.112,TRIM,.022)
                if not twin or s*ridge > 0:
                    # A skewputt carries the projecting stone stair at each rake.
                    y=ridge+s*(run-.178)
                    m.loft([[(x+u,y+v,eave+h0) for u,h0 in
                             ((-.1,-.919),(.104,-.919),(.113,-.67),(.192,-.617),
                              (.241,-.399),(.341,-.294),(.341,.011),(-.1,.011))]
                            for v in (-.188,.188)],SHADE)
                    rail(m,x+.439,y,eave-.227,.643,.538,.133,TRIM)
                    rail(m,x+.338,y,eave-.08,.511,.441,.245,ASH)
                    if variant==3:
                        m.turn(x+.052,y,eave+.447,[(0,.198),(.236,.221),
                               (.276,.162),(.572,.129),(1.34,.007)],TRIM,8)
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


GROUND_WINDOWS = ((-2.336,3.69),(-3.128,3.71),(-.073,3.598),(-2.12,3.647),
                  (-2.672,3.72),(-3.128,3.71),(-2.672,3.72))
RECESS = .218


def shop_wall(m, variant, wall):
    """Continue the stone through the reveals. The glazing and leadwork sit
    behind the street wall, including when the separate shutters cull."""
    back = -.245
    m.tablet((-9.+back)*.5,0,-6,9.+back,9.98,GROUND+6,wall,.032)
    def panel(a,b,low,high):
        relief(m,0,.291,[(a,low),(b,low),(b,high),(a,high)],wall)
    panel(-4.981,4.981,-6.,.861)
    panel(-4.981,4.981,2.941,GROUND)
    start=-4.981
    for i,y in enumerate(GROUND_WINDOWS[variant]):
        r=.478 if i else .377
        spring=.869+2.-1.36*r
        half=r if i else r+.421
        panel(start,y-half,.861,2.941)
        for mid in ((y,) if i else (y-.421,y+.421)):
            outline=[(mid+a,spring+b) for a,b in arch(r,1.36*r,6)]
            relief(m,0,.291,outline+[(mid-r,2.941),(mid+r,2.941)],wall)
        if not i:
            panel(y-.044,y+.044,.861,2.941)
        start=y+half
    panel(start,4.981,.861,2.941)


def tenement(m, variant):
    levels, x, rise, door, scale = PLOTS[variant]
    rng = Random(1709+variant)
    eave = GROUND+(levels-1)*PITCH
    wall = MASONRY[variant]
    # Floor plates seal the interior. Hide their joints behind the belt course.
    shop_wall(m,variant,wall)
    m.tablet((x-9)*.5,0,GROUND-.067,x+9,9.98,eave-GROUND+.067,wall,.046)
    for z, d in ((-.269,.242),(.036,.152)):
        rail(m,d*.61,0,z,d,9.98,.174,ASH)
    for s in (-1,1):
        for k in range(14):
            w = .386 if k%2 else .579
            rail(m,.11,s*(4.987-w*.5),-.465+k*.282,.277,w,.276,rng.choice(QUOINS))
    return_walls(m,variant,levels,x,rng)
    if variant in (5,6):
        long_front(m,variant,x,rng)
        long_roof(m,variant,eave,x,rise,rng)
    else:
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
        lit = HEARTH[1] if (variant,i) == (2,1) else CLOUD
        window(m,.049,y,.869,rng,True,pair,lit,RECESS)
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
    courses = (11,13,12,10,11,13,10)[variant]
    for j in range(courses):
        high = .212+(j+1)*3.176/courses+rng.uniform(-.045,.045)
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
                end = a+rng.uniform(.277,1.007)
                if end > b-.246: end=b
                # Where a full block failed, a mason packed the gap with
                # shallow offcuts. Narrower chips keep each face convex.
                beds=[z,high]
                if high-z>.243 and end-a>.447 and rng.random()<.148:
                    beds.insert(1,rng.uniform(z+.101,high-.101))
                for low,top in zip(beds,beds[1:]):
                    size=min(end-a,top-low)
                    edge=min(.022,.122*size)
                    chips=[min(.31*size,rng.uniform(.012,.09)) for _ in range(4)]
                    depth=rng.uniform(.036,.093)
                    rings=[]
                    fracture=rng.randrange(8)
                    batter=rng.uniform(-.097,.088)
                    for x,w in ((-.026,.004),(depth-.019,.005),(depth,edge)):
                        l,r=a+w,end-w
                        s,t=low+w,top-w
                        ring=((l+chips[0],s),(r-chips[1],s),(r,s+chips[1]),(r,t-chips[2]),
                              (r-chips[2],t),(l+chips[3],t),(l,t-chips[3]),(l,s+chips[0]))
                        rings.append([(x+batter*(v-low-.131)+rng.uniform(-.006,.006)
                                       -(.019 if index==fracture else 0.),u,v)
                                      for index,(u,v) in enumerate(ring)])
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


def drying_rail(m):
    """Weathered lengths of linen, turned over a pole on the loft posts."""
    x,z=1.458,GROUND+2.438
    for y in (.015,3.397):
        m.tube([(.875,y,z-.447),(1.307,y,z-.061)],.056,BLACK,7,axis=(0,1,0))
        rail(m,x+.128,y,z-.16,.743,.103,.124,OAK)
        m.turn(x+.093,y,z-.114,[(0,.026),(.214,.021)],IRON,7)
    m.tube([(x,-.22,z),(x,3.646,z)],.055,OAK,10)
    rng=Random(6391)
    for a,b,length,mat in ((.206,1.384,1.368,"44_141_125_99"),
                           (1.901,2.679,1.011,"44_91_54_43")):
        # The compressed creases over the pole open toward the loose hem.
        folds=[]
        for i in range(29):
            t=i/28
            y=a+(b-a)*t
            wave=sin(47*t)+.41*sin(93*t)
            drop=length+.08*sin(17*t)+rng.uniform(-.019,.019)
            points=[(-.108+.022*wave,-.314-.047*sin(16*t)),(-.079,-.093)]
            points+=[(.078*cos(j*pi/8),.078*sin(j*pi/8)) for j in range(8,-1,-1)]
            for j in range(1,10):
                free=j/9
                ripple=sin(47*t+.54*free)+.51*sin(91*t-2.49*free)
                points.append((.084+(.058*ripple+.092*sin(4.1*t))*free,-drop*free))
            # Offset the second surface along the local section normal.
            back=[]
            for j,(u,h) in enumerate(points):
                l,d=points[max(0,j-1)]
                r,e=points[min(len(points)-1,j+1)]
                k=.011/((r-l)**2+(e-d)**2)**.5
                back.append((u+(e-d)*k,h-(r-l)*k))
            folds.append([(x+u,y,z+h) for u,h in points+back[::-1]])
        m.loft(folds,mat)
        for y in (a+.084,b-.101):
            for s in (-1,1):
                stile(m,x+.024+s*.096,y,z-.115,.052,.038,.274,SALVAGE[2],.006)
            rail(m,x+.119,y,z+.081,.223,.048,.056,WOOD[0])


def working_front(m, v, rng):
    """A few traces of the tenants, all within the width of the flagged verge."""
    # Hoop-bound rain butt, its tapered staves cut a little proud of the water.
    if v==5:
        drying_rail(m)
    if v in (1,2,5):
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
    if v in (4,6):
        # Empty shelf. Board ends are pinned into a pair of split oak trusses.
        for j in range(4):
            m.tablet(.235+j*.145,-2.668,.691,.14,2.646,.084,WOOD[j],.009)
        for y in (-3.754,-1.582):
            stile(m,.249,y,-.125,.095,.119,.818,TAR)
            for z in (.12,.583):
                m.tube([(.229,y,z),(.274,y,z)],.023,IRON,8,axis=(0,1,0))
            m.tube([(.224,y,.218),(.669,y,.709)],.07,OAK,6,axis=(0,1,0))
            rail(m,.736,y,.627,.618,.133,.068,OAK)
        if v==6:
            # A few butter crocks left upside down on the draining board.
            for y,r in ((-3.476,.134),(-3.103,.164),(-2.559,.139)):
                m.turn(.529,y,.775,[(0,r),(.027,r),(.039,r*.86),(.152,r*1.13),
                       (.194,r*1.07),(.242,r*.74),(.256,r*.73)],"40_132_84_56",12)


def passage_door(m, variant):
    """A former arch narrowed for a single boarded leaf and barred fanlight."""
    rng = Random(914+variant)
    InnDoor._tread(m,.586,.974,-.061,.142,rng)
    # The older dressed stone on the permanent facade stays visible above
    # the lintel. Oak jambs fill the old rebates, with dark packing behind.
    m.tablet(.056,0,.105,.051,1.611,1.925,TAR,.008)
    for s in (-1,1):
        stile(m,.215,s*.936,.07,.251,.489,2.038,BLACK,.031)
        stile(m,.243,s*.724,.14,.123,.139,1.911,OAK,.021)
        m.tablet(.121,s*.924,-.013,.359,.527,.353,SHADE,.04)
        for dz in (.57,1.66):
            m.tube([(.19,s*.936,dz),(.242,s*.936,dz)],.032,IRON,7,axis=(0,1,0))
    rail(m,.282,0,2.02,.32,2.417,.218,BLACK,.029)
    rail(m,.323,0,2.224,.258,2.511,.081,OAK,.012)
    for j in range(-2,3):
        stile(m,.102,.162*j,2.233,.092,.037,.488-.11*abs(j),IRON,.006)
    # Recycled, uneven boards. A new rail is pegged across the wet feet.
    joints = [-.648]+[j*.181+rng.uniform(-.03,.03) for j in range(-2,4)]+[.648]
    for a,b in zip(joints,joints[1:]):
        foot = rng.uniform(.15,.181)
        stile(m,rng.uniform(.132,.142),(a+b)*.5,foot,.082,b-a-.006,
              2.013-foot,rng.choice(SALVAGE),.009)
    rail(m,.177,0,.253,.056,1.291,.163,SALVAGE[(variant-1)%4],.013)
    side=1 if variant in (1,5) else -1
    for z in (.345,.62,1.732):
        if z>.4:
            rail(m,.164,side*.17,z-.04,.038,.962,.081,IRON,.009)
            m.turn(.174,side*.659,z-.095,[(0,.028),(.192,.028)],IRON,9)
        for j in range(4):
            y=side*(.523-.259*j)
            front=.19 if z<.4 else .178
            m.tube([(.13,y,z),(front,y,z)],[.018,.013],IRON,7,axis=(0,1,0))
    rail(m,.158,-side*.476,1.04,.038,.113,.223,IRON)
    m.tube([(.14,-side*.476,1.089),(.222,-side*.476,1.089),
            (.234,-side*.476,1.214),(.14,-side*.476,1.214)],.019,PATINA,8,axis=(0,1,0))


def stones_at_sill(m,y,pair,variant):
    """Paired sill corbels and narrow stones cut against the jamb."""
    half=.88 if pair else .515
    rng=Random(70331+variant*197+int(pair))
    for s in (-1,1):
        u=y+s*(half-.161)
        if variant not in (3,4,6):
            m.loft([[(x,v,z) for x,z in
                    ((.012,.311),(.127,.311),(.146,.389),(.195,.472),
                     (.262,.517),(.267,.681),(.012,.681))]
                    for v in (u-.082,u+.082)],rng.choice(QUOINS))
        if variant==3:
            continue
        # Rotate the face stones outward against the shutter rebates.
        a=.864
        for j in range(5):
            b=2.235 if j==4 else .864+(j+1)*.274+rng.uniform(-.056,.056)
            w=rng.uniform(.167,.238)
            depth=rng.uniform(.201,.239)
            tip=rng.uniform(.025,.067)
            rings=[]
            for x,e in ((.095,.003),(depth-.024,.006),(depth,.022)):
                rim=((e,a+e),(w-e,a+e),(w-e,b-tip),(w-tip,b-e),
                     (.029,b-e),(e,b-.037))
                rings.append([(x+.047*(z-a),y+s*(half-.064+v),z) for v,z in rim])
            m.loft(rings,rng.choice(QUOINS))
            a=b
    # A saddle fixed into the reveals keeps the lead lights upright.
    for offset in ((-.421,.421) if pair else (0,)):
        w=.397 if pair else .498
        for z in (1.267,1.828):
            m.tube([(.109-RECESS,y+offset+v,z) for v in (-w,w)],.018,IRON,7)


def street(m, variant):
    levels, x, _, door, scale = PLOTS[variant]
    rng = Random(3451+variant)
    masonry(m,variant,door,scale,rng)
    p=len(m.p)
    if variant in (1,4,5,6):
        passage_door(m,variant)
        centre=0.
    else:
        InnDoor.door(m)
        centre=2.4
    m.p[p:] = [(.012+xx,door+(y-centre)*scale,z*scale) for xx,y,z in m.p[p:]]
    for i,y in enumerate(GROUND_WINDOWS[variant]):
        stones_at_sill(m,y,i==0,variant)
        for s in ((-1,1) if i == 0 and variant in (0,3) else (-1,)):
            k=len(m.p)
            InnBay.shutter(m,s,.86,2.32)
            a = s*(.14 if variant in (1,4) else -.04)
            # Open leaves clear the lamp and drain. Others are pinned shut.
            if variant == 1 and i == 0: a=.41*s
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
                        m.tube([(.09-RECESS,y+offset+side*t,z+t*1.48) for t in (a,b)],.009,IRON,4)
    if variant not in (5,6):
        sconce(m, variant in (0,2))
    working_front(m,variant,rng)
    # The ties are recessed into the mortar. The iron ends are visible beneath
    # the sill or on the narrow piers between paired lights.
    if variant in (0,2,3):
        for y in ((-1.244,2.291) if variant!=2 else (-2.443,2.443)):
            for i in range(1,levels):
                z=GROUND+(i-1)*PITCH+.212
                truss(m,x+.139,y-.125,z-.226,y+.125,z+.236,.049,IRON)
                truss(m,x+.119,y+.141,z-.197,y-.144,z+.207,.054,IRON)
                m.tube([(x-.014,y,z),(x+.168,y,z)],.055,PATINA,8,axis=(0,1,0))
    # The elbow drains into the gutter, never into the projecting floor above.
    u = 4.707 if variant != 2 else -4.72
    top = GROUND+(levels-1)*PITCH
    path = [(.493,u,.123),(.358,u,.149),(.228,u,.29),(.202,u,.376),(.202,u,3.066),
            (x+.262,u,3.342),(x+.264,u,top-.53)]
    if variant in (5,6):
        path.extend([(x+.334,u,top-.462),(x+.336,u,top-.311)])
    else:
        path.extend([(x+.24,u*1.064,top-.279),(x+.173,u*1.098,top-.237)])
    m.tube(path,.067,PATINA,14,axis=(0,1,0))
    for j in range(levels*2):
        y=.202 if j<2 else x+.263
        m.turn(y,u,.36+j*1.608,[(0,.067),(.016,.081),(.041,.086),
                  (.077,.075),(.084,.081),(.096,.065)],IRON,12)
        m.tablet(y-.115,u,.385+j*1.608,.193,.046,.071,IRON,.007)


def draper(m):
    """The dyer's handcart at the inn. The oilcloth is tied over two bent bows."""
    cart(m)
    k=len(m.p)
    for u in (-1.996,-.028):
        m.tube([(u,.606*cos(a*pi/12),1.612+.51*sin(a*pi/12)) for a in range(13)],
               .037,WOOD[0],7)
    # A single double-sided cloth. Its folds hang freely below the sideboards
    # but flatten over the bows. The wet middle dips between those supports.
    def fold(t, v):
        a=abs(v)
        x=-2.106+t*2.21
        drape=max(0.,(a-.6)*2.5)
        sag=sin(pi*t)
        pleat=sin(37*t+.64*sin(14*t)+4*v)+.44*sin(72*t+8*v)
        y=.793*sin(2.06*v)+(.044*pleat+.08*v+.161*v*sag)*drape
        z=1.309+.9*cos(1.83*v)-sag*(.123+.049*v)+.026*pleat
        z-=drape*(.53-.39*sag+.074*cos(t*17+2*v))
        return x+.057*sin(v*8+t*14)*drape,y,z
    rows=[]
    for i in range(53):
        line=[fold(i/52.,j/16.) for j in range(-16,17)]
        rows.append(line+[(x,.981*y,z-.014) for x,y,z in reversed(line)])
    m.loft(rows,"44_134_124_104")
    for s in (-1,1):
        m.tube([fold(i/52.,s) for i in range(53)],.014,"36_93_79_51",5,axis=(0,1,0))
    for t in (.052,.587,.926):
        m.tube([(x,y*1.02,z+.012) for x,y,z in (fold(t,j/16.) for j in range(-16,17))],
               .016,"36_92_76_55",6)
    # Match the tilt of the loaded bed before reducing to handcart size.
    c,s=cos(.249),sin(.249)
    m.p[k:]=[(-.993+(x+.993)*c+(z-.682)*s, y, .682-(x+.993)*s+(z-.682)*c)
             for x,y,z in m.p[k:]]
    m.p[:]=[(.57*x,.57*y,.57*z) for x,y,z in m.p]


def gallery(m):
    """Oak passage between two jetties. Its culvert-like soffit frames the keep."""
    rng=Random(308)
    m.tablet(0,0,.083,6.8,2.426,2.857,BLACK,.042)
    for s in (-1,1):
        m.tablet(s*3.338,0,.083,.149,2.767,2.857,BLACK,.014)
    for i in range(21):
        m.tablet(-3.235+i*.3235,0,.058,.318,2.93,.133,rng.choice(WOOD),.011)
    for s in (-1,1):
        k=len(m.p)
        rail(m,.155,0,0,.434,6.83,.29,BLACK,.028,14)
        rail(m,.19,0,.253,.28,6.865,.097,OAK,spans=14)
        rail(m,.203,0,2.616,.452,6.92,.263,BLACK,spans=14)
        rail(m,.147,0,2.521,.462,6.887,.097,OAK,spans=14)
        rail(m,-.014,0,.289,.21,6.731,.442,TAR,spans=14)
        rail(m,-.014,0,2.291,.21,6.731,.284,TAR,spans=14)
        for j in range(-3,4):
            y=j*.94
            # The lower rail protects the split ends of the apron boards.
            for i in range(-2,3):
                stile(m,.072+.012*sin(11*i+9*j),y+i*.159,.338,.117,.153,
                      .303+.016*sin(7*i-j),WOOD[(i+3*j)%4],.008)
            rail(m,.126,y,.345,.169,.807,.054,TAR,.009)
            # Fit the whole sash back inside the oak posts. The old lead
            # diamonds stay against the glass behind the outside repairs.
            sash=len(m.p)
            casement(m,y,.736,rng,1.545,.583,True)
            # Only the windward end of the passage lost its lower lights.
            # Lay short lengths of overlapping timber between the uprights.
            for d in (.347,.627,1.248):
                rail(m,.063,y,.736+d,.028,.59,.024,LEAD,.004)
            # Lead cames across the fanlights and short saddle bars below.
            for sign in (-1,1):
                for z in (1.659,1.914,2.169,2.424):
                    a=max(-.259,(1.711-z)/1.37)
                    b=min(.259,(2.206-z)/1.37)
                    if b>a+.014:
                        m.tube([(.041,y+sign*t,z+1.37*t) for t in (a,b)],.011,LEAD,4)
                stile(m,.046,y+sign*.133,.756,.036,.018,.912,LEAD,.004)
            place(m,sash,-.133,0,0)
            rail(m,.253,y,.591,.405,.935,.128,WOOD[(j+s)%4],.026)
            rail(m,.185,y,2.331,.361,.929,.157,BLACK,.023)
            for sign in (-1,1):
                stile(m,.11,y+sign*.328,.684,.312,.144,1.681,OAK)
            if (s<0 and j in (-3,-2)) or (s>0 and j==2):
                for n in range(5 if j==-3 else 3):
                    rail(m,.142,y,.766+n*.193,.06,.832,.183,SALVAGE[(j+n)%4],.011)
                truss(m,.176,y-.344,.792,y+.344,1.233,.106,SALVAGE[1])
            # Slender crosses under the windows, riveted at the lap.
            truss(m,.152,y-.38,.335,y+.38,.578,.052,OAK)
            truss(m,.126,y-.38,.578,y+.38,.335,.061,OAK)
        for j in range(-4,4):
            y=(j+.5)*.94
            stile(m,.193,y,.237,.408,.172,2.58,BLACK)
            m.tablet(.105,y,.247,.238,.184,.162,OAK)
            for t in (-1,1):
                truss(m,.179,y,2.307,y+t*.293,2.636,.097,OAK)
                m.tube([(.174,y,1.05+t*.6),(.219,y,1.05+t*.6)],.026,
                       IRON,7,axis=(0,1,0))
        # The eaves settle between the walls and leave an uneven fringe of
        # projecting rafter ends below the lead gutter.
        for j in range(-7,8):
            yy=.461*j
            m.loft([[(u,y,z) for u,z in
                     ((.053,2.464),(.177,2.464),(.312,2.594),(.346,2.777),(.053,2.923))]
                    for y in (yy-.057,yy+.057)],WOOD[(j+2)%4])
        for side in (-1,1):
            bracket=[(3.48,-1.51),(3.15,-1.51),(3.026,-1.177),
                     (2.76,-.822),(2.41,-.53),(2.132,-.395),(1.34,-.11),
                     (1.22,.019),(1.26,.147),(3.52,.147)]
            relief(m,.063,.23,[(side*a,z) for a,z in bracket],OAK)
            m.tube([(.083,side*a,z+.089) for a,z in bracket[1:8]],.054,BLACK,8)
            rail(m,.136,3.301*side,-1.488,.375,.412,.312,ASH)
            # A split at the spring has been stitched with a pair of
            # forged straps fixed through to the returning end frame.
            for y,h in ((2.784,-.746),(3.192,-1.264)):
                stile(m,.11,y*side,h,.298,.113,.758-h,IRON,.011)
                for level in (h+.091,-.158,.447):
                    m.tube([(.092,y*side,level),(.146,y*side,level)],.042,
                           PATINA,8,axis=(0,1,0))
        place(m,k,0,s*1.384,s*pi/2)
    for i in range(-3,4):
        m.tablet(i*.918,0,-.103,.21,2.954,.238,BLACK)
    # The roof is pitched across the street. Eaves shelter both window banks.
    for s in (-1,1):
        for r in range(10):
            joints = [-3.41]+[-3.41+(j-.5*(r%2))* .341+rng.uniform(-.037,.037)
                              for j in range(1,20+r%2)] + [3.41]
            for a,b in zip(joints,joints[1:]):
                y0,y1=r*.161+rng.uniform(-.026,.026),(r+1)*.161+.053
                def pos(x,y,h):
                    return (x,s*(1.661-y),2.826+y*1.075+h)
                m.loft([[pos(x,y,h) for y,h in ((y0,-.082),(y1,-.057),(y1,.019),(y0,.089))]
                        for x in (a+.004,b-.004)],rng.choice(("27_77_81_82","27_97_98_96","27_67_73_79")))
        m.tube([(j*.488,1.68*s,2.788) for j in range(-7,8)],.083,PATINA,9,axis=(0,0,1))
    relief(m,3.415,6.83,[(-1.646,2.78),(1.646,2.78),(0,4.59)],BLACK)
    m.tube([(x,0,4.634) for x in (-3.428,3.428)],.116,LEAD,10,axis=(0,0,1))
    # Lower the pitch and settle the ridge slightly between the two houses.
    m.p[:]=[(x,y,z*.885-.277*max(0.,z-2.79)-(.079+.019*sin(x*1.36))*(1.-(x/3.45)**2))
            for x,y,z in m.p]


def build():
    result = {}
    for i, suffix in enumerate("ABCDEFG"):
        for tag, maker in (("House", tenement), ("Face", street)):
            name = "Vale"+tag+suffix
            model = Carving()
            maker(model, i)
            # Settle the structure and the cullable joinery together. The two
            # layers share an affine lean, so every window stays in its rebate.
            lean=(.006,.014,-.002,.004,.009,.009,-.004)[i]
            deflected=(.004,-.003,.005,-.002,.001,.006,-.002)[i]
            model.p[:]=[(a+lean*z,b,z+deflected*b) for a,b,z in model.p]
            result[name] = [model.finish(name)]
    for name, maker in (("ValeGallery", gallery), ("ValeDraper", draper)):
        model = Carving()
        maker(model)
        result[name] = [model.finish(name)]
    return result
