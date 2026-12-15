"""A torn breastplate and a breached gold pauldron.

Replace small patches of the original sheet with irregular annuli. Their
inner edges stay open. The existing thickness modifier returns the sheet
around those edges, leaving real space all the way to the rear shells.
"""
from math import sin,cos,pi,tau,exp,atan2,hypot
from random import Random
import bmesh
from mathutils.bvhtree import BVHTree

# Both plate frames coincide with the bowed harness. Project towards +Y.
CHEST=(-.109,1.412,.0168,794)
SHOULDER=(.218,1.604,.0157,985)
OPENINGS=(CHEST,SHOULDER)


def _opening(armor,plate,opening,label):
    assert plate.parent==armor.root
    mesh=plate.data
    shell=next(m for m in plate.modifiers if m.type=='SOLIDIFY')
    for m in (armor.soot,armor.burnished,armor.inlay):
        mesh.materials.append(m)
    dark,lip,oxides=range(len(mesh.materials)-3,len(mesh.materials))
    shell.material_offset=dark
    shell.material_offset_rim=oxides
    shell.use_rim=True
    bm=bmesh.new()
    bm.from_mesh(mesh)
    atlas=BVHTree.FromBMesh(bm)
    weather=bm.verts.layers.float['Scoured margins']

    def surface(x,z):
        pt=atlas.ray_cast((x,-.34,z),(0.,1.,0.),.34)[0]
        if pt is None:raise ValueError(('Missing plate',x,z))
        return pt.y

    def cut(cx,cz,r,seed):
        rng=Random(seed)
        # Isolate one simply connected piece on the front, avoiding any
        # change to the sides, back, leatherwork or neighbouring gorget.
        removed=set()
        for f in bm.faces:
            x,y,z=f.calc_center_median()
            if y<-.061 and hypot(x-cx,z-cz)<.038:
                removed.add(f)
        assert len(removed)>40
        edges={}
        for f in removed:
            for loop in f.loops:
                if any(t not in removed for t in loop.edge.link_faces):
                    edges[loop.vert]=loop.link_loop_next.vert
        first=min(edges,key=lambda v:(v.co.z,v.co.x))
        ring=[first]
        while edges[ring[-1]]!=first:
            ring.append(edges[ring[-1]])
            assert len(ring)<=len(edges)
        assert len(ring)==len(edges)
        # Retain the outer vertices, removing only faces inside the loop.
        bmesh.ops.delete(bm,geom=list(removed),context='FACES')
        def angle(v):return atan2(v.co.z-cz,v.co.x-cx)
        def wrap(a):return (a+pi)%tau-pi
        angles=[angle(v) for v in ring]
        turns=[wrap(b-a) for a,b in zip(angles,angles[1:]+angles[:1])]
        direction=1 if sum(turns)>0 else -1
        assert abs(sum(turns)-direction*tau)<1.e-4
        count=len(ring)
        # Put more detail along the bent lip. Interpolate from each edge of
        # the surrounding grid, so the cut and the undented area stay welded.
        start=angles[0]
        uniform=[start+direction*tau*i/count for i in range(count)]
        phase=rng.uniform(0,tau)
        chips=[(phase+tau*i/7+rng.uniform(-.29,.24),rng.uniform(.031,.128),
                rng.uniform(.068,.245)) for i in range(7)]
        params=[]
        for i,theta in enumerate(uniform):
            notch=sum(h*exp(-(wrap(theta-a)/w)**2) for a,w,h in chips)
            dist=r*(1+.066*sin(3*theta+phase)+.043*sin(7*theta-.74*phase)+
                    .025*cos(13*theta)+notch+rng.uniform(-.038,.033))
            bend=.0049+.00124*cos(5*theta+phase)+.00119*sin(11*theta)
            bend+=rng.uniform(-.00126,.00118)-.011*notch
            params.append((dist,bend,notch))
        layers=[
            # distance from torn edge, base depth, curl, scuff
            (.0118,.00030,0.,.01),
            (.0096,.00081,0.,.14),
            (.0062,.00178,.04,.43),
            (.0044,.00251,.19,.64),
            (.00265,.00264,.53,.93),
            (.00153,.00280,.66,.75),
            (.00086,.00322,.82,.48),
            (0.,.00342,1.,.33)]
        prev=ring
        for j,(offset,depth,curl,wear) in enumerate(layers):
            row=[]
            for i,theta in enumerate(uniform):
                dist,bend,notch=params[i]
                a=theta
                # Keep the outer two rows convex where they meet the old grid.
                d=offset+(r if j==0 else .58*r+.42*dist if j==1 else dist)
                x=cx+d*cos(a)
                z=cz+d*sin(a)
                y=surface(x,z)+depth+bend*curl
                y+=.00029*sin(9*theta+phase+j*.29)+.00013*sin(4*theta-j*1.81)
                v=bm.verts.new((x,y,z))
                v[weather]=max(0,min(1,wear*(1+rng.uniform(-.43,.33))))
                row.append(v)
            for i,p in enumerate(prev):
                k=(i+1)%count
                f=bm.faces.new((p,prev[k],row[k],row[i]))
                f.smooth=j<6
                f.material_index=0
                if j in (4,5) and rng.random()>.18:
                    f.material_index=oxides if j==4 else dark
                if j==6 and rng.random()>.14:
                    f.material_index=lip
                if j==7:f.material_index=oxides
            prev=row
        for i,p in enumerate(prev):
            bm.edges.get((p,prev[(i+1)%count])).seam=True
        print('OPEN',label,cx,cz,'perimeter vertices',count,'removed quads',len(removed),flush=True)
        return chips

    chips=cut(*opening)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    # Follow a few tears over the deformed lip and into the surviving metal.
    skin=BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    cracks,glints=[],[]
    cx,cz,r,seed=opening
    rng=Random(seed+48)
    for i,(a,_,height) in enumerate(chips):
        length=rng.uniform(.009,.028)*(1 if i%3 else .62)
        path=[]
        for j in range(16):
            u=j/15.
            d=r*(1+height)+.0014+length*u
            theta=a+.085*sin(u*6+i)+rng.uniform(-.034,.034)
            x,z=cx+d*cos(theta),cz+d*sin(theta)
            p=skin.ray_cast((x,-.34,z),(0.,1.,0.),.34)[0]
            if p is not None:path.append((x,p.y-.00008,z))
        if len(path)>3:
            cracks.append(path)
            if i%2:glints.append([(x+.00073,y-.00004,z) for x,y,z in path[1:-2]])
    armor.parent=armor.root
    for lines,title,mat,radius in [(cracks,'Broken plate | cracks',armor.soot,.00072),
                                    (glints,'Broken plate | splinters',armor.burnished,.00032)]:
        if not lines:continue
        ob=armor.wire(title+' • '+label,lines,mat,radius)
        ob.data.bevel_resolution=1
        for sp in ob.data.splines:
            for i,pt in enumerate(sp.points):pt.radius=.048+.95*(1-i/(len(sp.points)-1))**.85



def _shoulder(armor):
    """Locate the uncovered cap by side. The mantle conceals its opposite."""
    def right(name):
        return next(o for o in armor.collection.objects if o.name.startswith(name)
                    and o.parent==armor.root and sum(v.co.x for v in o.data.vertices)>0.)
    # The recess extends above the sleeve. Taper its hidden upper portion
    # under the last articulated lame instead of plugging the damaged shell.
    lining=right('Padded arm')
    for vert in lining.data.vertices:
        t=min(1,max(0,(vert.co.z-1.432)/.152))
        vert.co.z-=.051*t*t*(3-2*t)
    lining.data.update()

    # Clip the surviving parts of the intaglio to the intact metal. A few
    # hairline scratches cross the site. Keep the unbroken ends in place.
    cx,cz,r,_=SHOULDER
    for ob in armor.collection.objects:
        if ob.type!='CURVE' or ob.parent!=armor.root:continue
        if not ob.name.startswith(('Hollow • Intaglio','Hollow • Gouges')):continue
        extra=[]
        splines=ob.data.splines
        for sp in list(splines):
            def ripped(p):
                x,y,z,_=p.co
                return y<-.075 and hypot(x-cx,z-cz)<r+.010
            if not any(ripped(p) for p in sp.points):continue
            keep=[]
            for pt in sp.points:
                if ripped(pt):
                    if len(keep)>1:extra.append(keep)
                    keep=[]
                else:keep.append((pt.co[:],pt.radius))
            if len(keep)>1:extra.append(keep)
            splines.remove(sp)
        for pts in extra:
            sp=splines.new('POLY')
            sp.points.add(len(pts)-1)
            for (co,radius),pt in zip(pts,sp.points):
                pt.co,pt.radius=co,radius
    return right('Fluted shoulder vault')



def _seat_baldric(armor):
    """Take up the slack between the shoulder clasp and the waist.
    The keeper, holes and stitches move together. Preserve the buckle's
    shape and both fixed ends of the strap while clearing the older tear."""
    def ramp(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    for ob in armor.collection.objects:
        if not ob.name.startswith(('Hollow • Baldric •','Hollow • Keeper •')):continue
        blocks=([ob.data.vertices] if ob.type=='MESH' else [s.points for s in ob.data.splines])
        for row in blocks:
            for v in row:
                p=v.co
                u=.615*(p.x+.057)-.788*(p.z-1.414)
                f=ramp((u+.16)/.143)*ramp((.241-u)/.204)
                p.x+=.0176*f
                p.z+=.0137*f
                p.y+=(.0098+.023*ramp((.047-u)/.094))*f
        if ob.type=='MESH':ob.data.update()


def tear(armor):
    _seat_baldric(armor)
    _opening(armor,armor.collection.objects['Globe breast and back'],CHEST,'Chest')
    _opening(armor,_shoulder(armor),SHOULDER,'Shoulder')
