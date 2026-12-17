"""Seated tailoring and oak chair for the Moon Inn physician, in metres."""
from math import sin, cos
from mathutils import Matrix, Vector
from Keep import Carving, circle

DROP = .40
SHIN_GAIN = .043
TORSO_GAIN = .075
KNEES = (Vector((.036,-.465,.544)), Vector((-.098,-.437,.712)))


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def stature(mesh):
    # Lengthen the shin and thigh independently. Preserve the size of
    # the shoes, the cane grip, the mask and the broad hat.
    for v,role in zip(mesh.vertices, mesh.attributes['joint'].data):
        p = v.co
        if role.value == 2:
            p.z += SHIN_GAIN+TORSO_GAIN
            continue
        p.x *= .93
        p.y -= .042*ease((-p.y-.06)/.32)
        p.z += SHIN_GAIN*min(1.,max(0.,(p.z-.10)/.435))
        if role.value == 1:
            p.z += TORSO_GAIN*min(1.,max(0.,(v.co.z-SHIN_GAIN-.764)/.37))


def boots(col,local):
    result = {}
    for i,name in enumerate(('MD | Boot','MD | Boot.001')):
        root = col.all_objects[name]
        # The grounded sole stays level. The other shin hangs diagonally
        # across the planted leg with the toe turned out.
        axis = Vector((.19,.13,.48)).normalized() if i else Vector((0,0,1))
        turn = Vector((0,0,1)).rotation_difference(axis).to_matrix().to_4x4()
        turn @= Matrix.Rotation(-.38 if i else .16,4,'Z')
        ankle = KNEES[i]-axis*.544
        pose = Matrix.Translation(ankle) @ turn @ (local @ root.matrix_world).inverted()
        for part in root.children_recursive:
            result[part] = pose
    return result


def position(mesh,ob,boot,staff):
    if ob in boot:
        mesh.transform(boot[ob])
        return
    elbow = Vector((-.229,.032,1.151))
    bend = Matrix.Rotation(.28,3,'Z') @ Matrix.Rotation(-1.32,3,'X')
    tag = ob.name.split(' | ')[1].split('.')[0]
    coat = tag in ('Greatcoat','Bound coat edge','French seam','Worn hem')
    sleeve = tag in ('Sleeve','Sleeve seam','Turned sleeve cuff','Hem','Cuff turn','Cuff button','Glove lining','Carpus')
    parent = ob.parent
    hand = parent.name.startswith('MD | Carpus')
    parent_is_left = parent.name == 'MD | Carpus'
    while parent and not sleeve:
        sleeve = parent.name.startswith(('MD | Carpus','MD | Cuff button'))
        parent = parent.parent
    for v in mesh.vertices:
        p = v.co
        x,y,z = p
        if ob in staff:
            p.x += .14
            # Shorten only the straight shaft between ferrule and socket.
            p.z -= DROP*min(1.,max(0.,(z-.055)/.86))
            continue
        # Fingers on the cane extend past the centre line. Move the
        # whole hand with its wrist, including the tips and seams.
        if sleeve and (parent_is_left if hand else x < 0):
            t = ease((1.245-z)/.19)
            p[:] = p.lerp(elbow+bend@(p-elbow),t)
            p.x -= t*.012
        elif sleeve:
            p.x += .14*ease((-y-.055)/.17)
        elif coat and z < 1.055:
            # Gather the front under the belt and fan the back out over
            # the seat. Leave the front open so the boots clear the hem.
            t = (1.055-z)/.86
            back = ease((y+.12)/.20)
            p.z = 1.055-t*(.103+.07*back)
            p.x *= 1.+.20*t
            p.y += .045*t*back
        p.z -= DROP


def chair_and_legs():
    m = Carving()
    wood, edge = '33_103_72_47','33_86_58_40'
    for i in range(3):
        m.tablet(0,(i-1)*.156,.424,.536,.154,.046,wood,.005)
    for s in (-1,1):
        x = s*.218
        for y in (-.185,.185):
            m.turn(x,y,0,[(0,.031),(.014,.035),(.026,.034),(.05,.026),(.115,.028),
                          (.129,.034),(.145,.034),(.16,.028),(.338,.032),(.35,.038),
                          (.369,.038),(.38,.033),(.43,.033)],edge,12)
            if y>0:
                m.tablet(x,y,.46,.056,.056,.636,edge,.005)
                m.turn(x,y,1.09,[(0,.03),(.012,.035),(.025,.025),(.032,.01)],wood)
        m.tablet(x,0,.354,.046,.37,.073,edge,.004)
        m.tablet(x,0,.114,.032,.37,.039,wood,.003)
        m.tablet(0,s*.185,.354,.43,.044,.072,edge,.004)
    m.tablet(0,.19,.968,.43,.037,.112,wood,.007)
    m.tablet(0,.19,.719,.43,.033,.072,wood,.004)
    m.tablet(0,.17,.114,.434,.034,.042,edge,.004)

    # Wool breeches follow separate hip, thigh and patella sections.
    # Blend folds into the turned boot cuffs just below each knee.
    for i,knee in enumerate(KNEES):
        hip = Vector((.093 if i else -.093,.015,.572))
        along = knee-hip
        across = along.cross(Vector((0,0,-1))).normalized()
        up = across.cross(along).normalized()
        rings = []
        for j in range(47):
            t = j/46
            u = -.235+1.39*t
            centre = hip+u*along
            r = (.113-.032*ease(u))*(.12+.88*ease(t/.17)*ease((1-t)/.117))
            ring = []
            for a in circle(42):
                k = r*(1+.032*sin(7*a+u*5)+.024*sin(39*u+2*cos(3*a)))
                ring.append(centre+k*(across*cos(a)+up*sin(a)))
            rings.append(ring)
        wool = '56_77_73_69' if i else '56_70_66_63'
        m.loft(rings,wool)
        m.tube([row[0 if not i else 21] for row in rings[6:-5]],.002,'56_38_35_33',6,axis=(0,0,1))
        axis = Vector((.19,.13,.48)).normalized() if i else Vector((0,0,1))
        m.tube([knee-axis*d for d in (.14,.10,.081,.074,.063,.044,.014,0.)],
               [.047,.052,.065,.069,.064,.069,.073,.069],wool,32)
    # Coat skirts fall beside the chair instead of bridging the knees.
    for s in (-1,1):
        rows = []
        for j in range(32):
            t = j/31
            row = []
            for k in range(31):
                u = k/30
                x = .152+.13*ease(t/.32)+.011*sin(17*u+3*t)*t
                y = -.134-.09*t+(.245+.155*t)*u
                z = .641-.14*min(t/.32,1.)-.36*max(0.,(t-.32)/.68)+.025*sin(4*u)*t
                row.append((s*x,y,z))
            rows.append(row+[(x-s*.005,y,z) for x,y,z in reversed(row)])
        m.loft(rows,'56_33_33_34')
        m.tube([row[0] for row in rows],.003,'64_44_36_29')
    return m.finish('Moon Inn | seated lower body and chair')
