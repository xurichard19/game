"""Repose the Watchman after fitting the clothes to the old Wynd sculpt.
Coordinates are in the actor's local metres. The head stays a rigid assembly.
"""
import numpy as np
from mathutils import Vector

# The face of the corner and the point where the right palm meets it.
EDGE, STONE = -.146, -.389
WRIST = np.array((-.183, STONE-.021, 1.144))
BOOT = {'Boot','Sole','Boot ties','Boot welt','Cobbler stitch','Turned boot top','Vamp'}
CUFF = {'Leather cuff','Wrist binding','Glover stitch'}


def rotation(before,after):
    return np.array(Vector(before).rotation_difference(Vector(after)).to_matrix())


def turn(x,y,angle):
    c,s=np.cos(angle),np.sin(angle)
    return x*c-y*s, x*s+y*c


def torso(p):
    # Undo the original side shear from Characters before posing. Interpolate
    # along the spine so the belt and shoulder cloth rotate with the ribcage.
    x,y,h=p.T
    z=h
    for _ in range(4):
        bend=np.clip((z-.72)/.94,0.,1.)**2
        z=h+.04*bend
    x=x+.318*bend
    levels=(.45,.66,.85,1.,1.12,1.28,1.42,1.52,1.617)
    def at(*values):
        return np.interp(z,levels,values)
    dx=at(-.015,-.009,-.014,-.029,-.064,-.118,-.16,-.188,-.216)
    dy=at(0,0,.017,.013,-.004,-.029,-.061,-.100,-.142)
    dz=at(-.004,-.017,-.030,-.035,-.039,-.050,-.065,-.075,-.099)
    yaw=at(.084,.10,.12,.144,.211,.29,.31,.29,.24)
    tilt=at(.01,.025,.026,-.031,-.133,-.264,-.293,-.265,-.19)
    pitch=at(0,.015,.024,.052,.087,.139,.18,.20,.19)
    drape=np.clip((.75-z)/.28,0.,1.)
    x,y=turn(x*(1.+.07*drape),y*(1.+.11*drape),yaw)
    y,rise=turn(y,0,pitch)
    x,rise=turn(x,rise,-tilt)
    return np.column_stack((x+dx,y+dy,z+dz+rise))


def stance(p):
    # Plant whole boots, including soles and trim. Take the change in height
    # at the knees, leaving the shafts undistorted.
    x,y,z=p.T
    s=-1 if x.mean()<0 else 1
    weight=np.clip((z-.18)/.47,0,1)
    weight*=weight*(3-2*weight)
    u,v=turn(x-.11*s,y,(-.163 if s<0 else .286)*(1-weight))
    if s<0:
        x=u-.171+.046*weight
        y=v-.087+.054*weight
    else:
        x=u+.145-.053*weight
        y=v+.154-.091*weight
    y-=.036*np.exp(-((z-.475)/.114)**2)
    return np.column_stack((x,y,z-.018*weight))


def sleeve(mesh,inv):
    # Two quadratic spans share the tangent at the point of the elbow.
    # Carry an unbroken warp direction through the bend of the cloth.
    shoulder=np.array((-.269,-.059,1.247))
    elbow=np.array((-.273,-.205,.976))
    across=np.array((.041,-.073,-.016))
    spans=[(shoulder,(-.308,-.092,1.181),elbow-across,elbow),
           (elbow,elbow+across,(-.224,-.354,1.068),WRIST)]
    rings=[]
    for a,b,c,d in spans:
        t=np.linspace(0,1,29)[:,None]
        pos=(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
        rings.extend(pos[1:] if rings else pos)
    axis=np.array((0.,1.,0.))
    angle=np.arange(72)*np.pi/36
    rows=[]
    for i,center in enumerate(rings):
        t=rings[min(i+1,len(rings)-1)]-rings[max(i-1,0)]
        t/=np.linalg.norm(t)
        side=np.cross(t,axis)
        side/=np.linalg.norm(side)
        axis=np.cross(side,t)
        radial=np.outer(np.cos(angle),axis)+np.outer(np.sin(angle),side)
        u=i/(len(rings)-1)
        radius=np.interp(u,[0,.12,.27,.46,.52,.68,.87,.96,1],
                           [.044,.062,.074,.074,.072,.069,.050,.034,.031])
        pinch=np.exp(-((u-.56)/.235)**2)
        fold=.027*np.sin(9*angle+6*u)+.016*np.cos(14*angle-4*u)
        ridge=54*u+3.7*np.sin(angle+u*4)
        fold+=(.029+.051*pinch)*np.sin(ridge)+.022*np.cos(2*ridge+.83)
        fold+=.029*np.sin(4*angle-19*u)+.013*np.cos(7*angle+22*u)
        rows.append(center+radial*radius*(1+fold[:,None]))
    xyz=np.vstack(rows)@inv[:3,:3].T+inv[:3,3]
    faces=[]
    for j in range(len(rows)-1):
        for i in range(72):
            a,c=j*72+i,j*72+(i+1)%72
            faces.append((a,c,c+72,a+72))
    mesh.clear_geometry()
    mesh.from_pydata(xyz.tolist(),[],faces,shade_flat=False)
    mesh.update()


def place(name,p):
    if name in BOOT or name=='Hose':
        return stance(p)
    if name in CUFF:
        r=rotation((.039,-.025,.055),(.069,-.063,.075))
        return (p-(-.198,-.303,1.25))@r.T+WRIST
    if name=='Hand' and p[:,1].mean()<0:
        r=rotation((-.166,.852,.496),(0,1,0))
        u=(p-(-.198,-.303,1.25))@r.T
        x,y,z=u.T
        x,z=turn(x,z,-.725)
        z*=1.-.31*np.clip(x/.09,0,1)
        x,z=turn(x,z,.92)
        contact=np.clip((x-.025)/.055,0,1)
        y+=contact*.007
        # Compress the pads against the face of the stone.
        y=np.where(y>.017,.017+.004*np.tanh((y-.017)/.004),y)
        return np.column_stack((x,y,z))+WRIST
    q=torso(p)
    if name=='Hand':
        x,y,z=(q-(.031,.223,.952)).T
        x,z=turn(x,z,-.26)
        z*=1.-.28*np.clip(-x/.09,0,1)
        x,z=turn(x,z,.37)
        q=np.column_stack((x,y+.23*x,z))+(.031,.223,.952)
    if name in ('Purse','Straps'):
        q[:,1]+=.034*np.clip((.98-q[:,2])/.148,0,1)
    return q


def stonework(col):
    # Use the original set dressing as a hidden contact guide in the file.
    blocks=[o for o in col.objects if o.name.startswith('Jamb')]
    mat=blocks[0].active_material
    for node in mat.node_tree.nodes:
        if node.type=='VALTORGB':
            stops=node.color_ramp.elements
            stops[0].color=(.016,.015,.014,1.)
            stops[1].color=(.065,.063,.055,1.)
        elif node.type=='BUMP':
            node.inputs['Strength'].default_value=.56
            node.inputs['Distance'].default_value=.0034
        elif node.type=='TEX_NOISE':
            node.inputs['Roughness'].default_value=.715
            node.inputs['Detail'].default_value=8.
    for i,ob in enumerate(sorted(blocks,key=lambda o:o.location.z)):
        ob.location.x=EDGE-min(v.co.x for v in ob.data.vertices)
        ob.location.y=STONE-min(v.co.y for v in ob.data.vertices)
        ob.modifiers[0].width=.004+.0016*np.sin(i*4.74)
        # Keep the reference plane, but avoid repeating the same stone grain.
        offset=.052*np.sin(i*1.24)
        ob.location.x+=offset
        for v in ob.data.vertices:
            v.co.x-=offset


def pose(col,root):
    stonework(col)
    for ob in col.objects:
        if ob.parent!=root:
            continue
        name=ob.name.partition('.')[0]
        if name=='Gaze':
            ob.location=(-.223,-.125,1.526)
            ob.rotation_euler=(.115,-.085,.038)
            continue
        if ob.hide_render or name=='Jamb':
            continue
        if ob.data.users>1:
            ob.data=ob.data.copy()
        m=np.array(root.matrix_world.inverted()@ob.matrix_world)
        inv=np.linalg.inv(m)
        def apply(points,width):
            v=np.empty(len(points)*width,np.float32)
            points.foreach_get('co',v)
            xyz=v.reshape(-1,width)[:,:3]
            q=place(name,xyz@m[:3,:3].T+m[:3,3])
            xyz[:]=q@inv[:3,:3].T+inv[:3,3]
            points.foreach_set('co',v)
        if name=='Crooked sleeve':
            sleeve(ob.data,inv)
        elif ob.type=='MESH':
            apply(ob.data.vertices,3)
            ob.data.update()
        elif ob.type=='CURVE':
            for spline in ob.data.splines:
                apply(spline.points,4)
    root['Corner (local x, y)']=[EDGE,STONE]


def verify(col,root,graph):
    """Check the corner against the final subdivided and displaced surfaces."""
    edge,front=root['Corner (local x, y)']
    stones=[o for o in col.objects if o.name.startswith('Jamb')]
    back=max(o.location.y+v.co.y for o in stones for v in o.data.vertices)
    assert stones and all(abs(o.location.x+min(v.co.x for v in o.data.vertices)-edge)<1e-5
                          and abs(o.location.y+min(v.co.y for v in o.data.vertices)-front)<1e-5
                          for o in stones)
    soles=[]
    contacts=0
    for ob in col.objects:
        if ob.parent!=root or ob.hide_render or ob.type not in ('MESH','CURVE'):
            continue
        name=ob.name.partition('.')[0]
        ev=ob.evaluated_get(graph)
        me=ev.to_mesh()
        try:
            co=np.empty((len(me.vertices),3),'f')
            if not len(co):
                continue
            me.vertices.foreach_get('co',co.ravel())
            m=np.array(root.matrix_world.inverted()@ev.matrix_world)
            x,y,z=(co@m[:3,:3].T+m[:3,3]).T
            if name=='Sole':
                soles.append(float(z.min()*root.scale.z+root.location.z))
            # The box overestimates a bevelled stone at the arris.
            gap=np.maximum.reduce([edge-x,front-y,y-back])
            if name=='Hand' and y.mean()<0:
                contacts=np.count_nonzero((x>edge+.005)&(np.abs(y-front)<.001))
            assert gap.min()>-.0001,(ob.name,gap.min())
        finally:
            ev.to_mesh_clear()
    assert contacts and len(soles)==2 and max(map(abs,soles))<.0005,(contacts,soles)
    print('CORNER PASS',contacts,'hand samples within 1 mm, sole heights',soles,flush=True)
