"""The Watchman at Vesper Close. Groom and dress the two existing head poses."""
from math import sin, cos, pi, tau
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from random import Random
import numpy as np
import bpy as b

from HeadsmanVisage import strokes, surface
from Pestilence import ease, falloff as bell, surface as material


def colour(name, rgb, rough=.52, metal=0., spec=.35):
    m=surface(name,rgb,rough,metal,spec)
    m.name='Watchman | '+name
    return m


def lines(col,parent,title,paths,mat,width,closed=False,bevel=0):
    ob=strokes(col,parent,title,paths,mat,width,bevel,closed)
    ob.name=title
    return ob


def groom(col,parent,tree):
    rng=Random(7251)
    rand=rng.uniform
    dark=colour('Wet black-brown',(.0089,.0037,.0022),.466,spec=.24)
    warm=colour('Chestnut glints',(.028,.011,.0051),.425,spec=.26)
    dry=colour('Dry ends',(.051,.028,.017),.554,spec=.21)
    for ob in list(col.objects):
        if ob.parent==parent and ob.name.startswith(('Wet hair','Hair fibres','Silver strands','Swept crown')):
            # Refine.groom stored the goatee and moustache in the same
            # curve data as the fringe. Keep those shorter splines, including
            # the deformation around the open mouth in the night pose.
            if ob.name.startswith(('Hair fibres','Silver strands')):
                chin=[[(*pt.co[:3],pt.radius) for pt in sp.points] for sp in ob.data.splines
                      if len(sp.points)==3 and sp.points[0].co.z<-.035]
                assert len(chin)>300,ob.name
                lines(col,parent,ob.name.split('.')[0]+' | facial',chin,ob.active_material,
                      ob.data.bevel_depth,bevel=ob.data.bevel_resolution)
            b.data.objects.remove(ob,do_unlink=True)

    # Irregular, swept locks follow the evaluated scalp. The thinner
    # strands share the large motion but separate at their damp tips.
    center=V((0,-.048,.009))
    def skin(a,phi):
        d=V((.081*sin(phi)*sin(a),-.099*sin(phi)*cos(a),.106*cos(phi))).normalized()
        p=tree.ray_cast(center,d,.232)[0]
        if p is None:p=center+.093*d
        return p,d
    main,inner=[],[]
    bunches=[[],[],[]]
    for i in range(196):
        angle=(i+rng.random())*tau/196-pi
        s=1 if angle>0 else -1
        side=min(1.,max(0.,(abs(angle)-.56)/.68))
        side=side*side*(3-2*side)
        swing=rand(-.092,.113)+.332
        wispy=abs(angle)<.74 and rng.random()<.22
        end=.752+.071*sin(9*angle)+.093*cos(4*angle)+.654*side+rand(-.087,.08)
        if wispy:end+=rand(.136,.357)
        phase=rand(-pi,pi)
        thick=rand(.0048,.0098)*(.46 if wispy else 1.)
        length=(.099+.041*cos(2.84*angle)+rand(-.023,.047))*side
        origin=rand(.021,.101)
        radius=rand(.78,1.11)*(.52 if wispy else 1.)
        lock=[]
        for j in range(24):
            u=j/23
            a=angle+swing*(1-u)+.032*sin(6*u+phase)*sin(pi*u)
            p,d=skin(a,origin*(1-u)+end*u)
            lift=thick*(.404+.86*sin(pi*u))+.00107*sin(16*u+phase)
            p+=d*lift
            if j==0:p.z-=.006
            if wispy:p.y-=.003*u*u
            lock.append(p)
        if length>.007:
            # Tease out the waves at the nape without flat, blunt ends.
            start=lock[-1].copy()
            for j in range(1,16):
                u=j/15
                clump=side*min(1.,u*2.8)
                wave=(.0049+.0062*u)*sin(8.6*u+phase)
                offset=V((s*((.004*side+wave+.006*sin(4*u+angle))*min(1,u*4)-.012*u**3),
                           .022*u+.008*sin(11*u+phase)*min(1,u*4),-u*length))
                p=start+offset
                p.x+=s*.004*clump
                lock.append(p)
        # Continuous tangents at the ear and through the turn into the nape.
        for _ in range(6):
            lock=[lock[0]]+[(l+2*m+r)*.25 for l,m,r in zip(lock,lock[1:],lock[2:])]+[lock[-1]]
        count=len(lock)
        def taper(j):return min(.047+j*.46,1.,.012+(count-1-j)*.143)
        main.append([(*p,taper(j)*radius) for j,p in enumerate(lock)])
        inner.append([(*(p+V((-.001*sin(angle),.002*cos(angle),-.003))),taper(j)*radius) for j,p in enumerate(lock)])
        for k in range(14):
            off=V(tuple(rand(-.0038,.0038) for _ in range(3)))
            stray=rand(.001,.0073) if k<2 else rand(.0006,.0024)
            q=rand(0,tau)
            path=[]
            for j,p in enumerate(lock):
                u=j/(count-1)
                v=p+off*(.51+.74*u)+V((stray*sin(11*u+q),stray*cos(9*u+q),stray*.55*sin(13*u+q)))
                path.append((*v,taper(j)*radius))
            bunches[2 if k==0 and i%5==0 else (1 if rng.random()<.2 else 0)].append(path)
    lines(col,parent,'Wet hair',main,dark,.00152,bevel=1)
    lines(col,parent,'Swept crown',inner,dark,.00192,bevel=1)
    for paths,mat in zip(bunches,(dark,warm,dry)):
        lines(col,parent,'Hair fibres',paths,mat,.000123)


def refine(col,root):
    night=root['Model']=='ValeWatcher'
    face=next(o for o in col.objects if o.name.startswith('Visage'))
    # Keep the original, pale portrait projection and sockets unmodified.
    # The original Watchman has separate lids, eyes and teeth for each pose.
    b.context.view_layer.update()
    head=BVHTree.FromObject(face,b.context.evaluated_depsgraph_get())
    groom(col,face.parent,head)
    tailor(col,root,night)
    if night:
        from WatchmanPose import pose
        b.context.view_layer.update()
        pose(col,root)


def tailor(col,root,night):
    """Re-cut the existing clothing in resting space, including the lean
    across the doorway. Keep each stitched layer under its original pivot."""
    rng=Random(413)
    rand=rng.uniform
    def dye(*args,**kwargs):
        mat=material(*args,**kwargs)
        mat.name='Watchman | '+mat.name[5:]
        return mat

    top=dye('Combed wool',(.048,.024,.018) if night else (.024,.026,.034),.77,
            scale=19,pores=742,contrast=.67,depth=.00126,sheen=.028,worn=(.063,.036,.028) if night else (.035,.033,.035))
    coat=dye('Madder' if night else 'Woad',(.083,.021,.013) if night else (.031,.029,.029),
             .73,scale=27,pores=640,contrast=.59,depth=.00135,sheen=.023,earth=True,worn=(.106,.038,.024) if night else (.044,.038,.031))
    for fabric in (top,coat):
        fabric.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.236
        fabric.node_tree.nodes['Bump'].inputs['Strength'].default_value=.64
    hose=dye('Stocking',(.023,.017,.014),.68,scale=27,pores=620,earth=True)
    leather=dye('Waxed calfskin',(.057,.025,.012),.456,scale=33,pores=393,depth=.00106,contrast=.64,worn=(.084,.040,.019))
    thread=colour('Saddle wax',(.239,.129,.063),.78)
    line=colour('Gimp',(.084,.044,.022),.66)
    shadow=colour('Under the binding',(.011,.006,.004),.72)
    iron=dye('Tarnished brass',(.226,.126,.051),.392,.79,scale=62,pores=392,
             patina=(.024,.035,.029),depth=.00033)
    skin=dye('Knuckles',(.232,.156,.138),.53,scale=88.,pores=867.,depth=.00042,contrast=.315)
    skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.17
    skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value=.002
    parts={}
    def bend(zz):
        t=np.clip((zz-.72)/.94,0.,1.)
        return np.clip((zz+.04*t*t-.72)/.94,0.,1.)**2 if night else 0.*zz

    def fit(q,name):
        x,y,z=q.T
        # Breast, waist and seat stay on the same line as the leaned head.
        cx=-.318*bend(z)
        width=.876-.047*ease((z-.57)/.425)+.123*ease((z-1.31)/.19)
        x[:]=cx+(x-cx)*width
        if name=='Kirtle':
            rows=q.reshape(-1,408,3)
            base=rows.copy()
            for i in range(18):
                base=(np.roll(base,-2,1)+np.roll(base,2,1)+base*2)*.25
            # Keep the gathers at the waist, relax the parallel pleats,
            # add pulled bias creases at the elbow, belt and left hip.
            a=np.arange(408)*tau/408
            levels=rows[:,:,2]
            wt=.46+.328*(1-np.cos(a*7+levels*8)**2)-.32*bell(levels-1.03,.061)
            rows[:,:,:2]+=(base-rows)[:,:,:2]*wt[:,:,None]
            phase=12*a+5*levels+1.6*np.sin(5*a-2*levels)
            drag=bell(levels-1.018,.146)
            d=.0049*np.sin(phase)+.0027*np.sin(2*phase+.33)+.002*np.sin(18*levels+4*a)
            d+=drag*(.0095*np.sin(44*levels+4*a+np.sin(5*a))+.0054*np.sin(70*levels-3*a))
            rows[:,:,0]+=d*np.sin(a)
            rows[:,:,1]-=d*np.cos(a)
        if name=='Rain cape':
            rows=q.reshape(-1,202,3)
            j=np.arange(85)[:,None]
            a=np.arange(202)*tau/202
            rows[:,:,2]-=.014*np.sin(61*a)*np.exp(-j*.5)
            rows[:,:,2]+=(.017*np.sin(a+.3)+.0061*np.cos(a*6-.4))*np.exp(-j*.048)
            for i in range(7):
                rows[:]=(np.roll(rows,-1,1)+np.roll(rows,1,1)+rows*2)*.25
                rows[1:-1]=(rows[1:-1]*2+rows[2:]+rows[:-2])*.25
        if name=='Fold over collar':
            # Bury the lining below the cape until its rolled edge reaches
            # the throat. Keep the raised edge clear of the facial hair.
            m=1-.213*ease((1.49-z)/.064)
            x[:]=cx+(x-cx)*m
            y[:]*=m
        if name in ('Rain cape','Fold over collar'):
            z[:]-=.014*ease((z-1.392)/.086)
            x[:]+=.01*np.sin(z*21+17*y)*ease((z-1.35)/.092)
        if name in ('Gathered sleeve','Crooked sleeve'):
            r=q.reshape(-1,72,3)
            mid=r.mean(axis=1,keepdims=True)
            for i in range(4):
                r[:]=.5*r+.25*(np.roll(r,-1,axis=1)+np.roll(r,1,axis=1))
            phase=np.arange(len(r))[:,None]*2.48+np.arange(72)*tau*2/72
            r[:]=mid+(r-mid)*(.996+.098*np.sin(phase)+.048*np.cos(phase*1.8))[:,:,None]
        if name=='Hose':
            x[:]+=.0023*np.sin(109*z+24*y)*bell(z-.204,.065)
            y[:]+=(.004*np.sin(120*z+x*24)+.002*np.sin(175*z-x*24))*bell(z-.187,.051)
        if name=='Belt':
            y[:]-=.0027
        if name in ('Belt','Stud','Purse','Purse flap','Backstitch','Straps','Forged loop','Key','Keeper','Belt stitch'):
            z[:]+=.042*(x-cx)-.005*np.sin(7*(x-cx)+.3)
        return q

    for ob in list(col.objects):
        if ob.parent!=root or ob.hide_render or ob.type not in ('MESH','CURVE'):continue
        name=ob.name.split('.')[0]
        if name in ('Jamb','Smile recess'):continue
        if name in ('Hand stitching','Ragged edge','Worn hem','Shank button','Belt stitch'):
            b.data.objects.remove(ob,do_unlink=True)
            continue
        if ob.data.users>1:ob.data=ob.data.copy()
        if name in ('Rain cape','Fold over collar'):mat=top
        elif name in ('Kirtle','Gathered sleeve','Crooked sleeve'):mat=coat
        elif name=='Hand':mat=skin
        elif name=='Hose':mat=hose
        elif name in ('Key','Forged loop','Stud'):mat=iron
        elif name=='Backstitch':mat=thread
        else:mat=leather
        if ob.data.materials:ob.data.materials[0]=mat
        a=np.array(root.matrix_world.inverted() @ ob.matrix_world)
        inv=np.linalg.inv(a)
        if ob.type=='MESH':
            ar=np.empty((len(ob.data.vertices),3),'f')
            ob.data.vertices.foreach_get('co',ar.ravel())
            q=fit(ar@a[:3,:3].T+a[:3,3],name)
            parts.setdefault(name,[]).append((ob,q))
            out=q@inv[:3,:3].T+inv[:3,3]
            ob.data.vertices.foreach_set('co',out.astype('f').ravel())
            ob.data.update()
        else:
            for sp in ob.data.splines:
                pts=np.array([p.co[:3] for p in sp.points])
                if not len(pts):continue
                q=fit(pts@a[:3,:3].T+a[:3,3],name)
                for p,v in zip(sp.points,q@inv[:3,:3].T+inv[:3,3]):p.co=(*v,1)
            if name=='Straps':ob.data.bevel_depth*=.76

    # Fine slubs on the heavy felt are small enough to read optically at
    # portrait distance. Keep the cloth weave in object space as he leans.
    for item in ('Rain cape','Fold over collar','Kirtle','Crooked sleeve','Gathered sleeve'):
        for ob,_ in parts.get(item,[]):
            grain=b.data.textures.new('Pulled wool','CLOUDS')
            grain.noise_scale=.016 if item=='Kirtle' else .0092
            grain.noise_depth=2
            d=ob.modifiers.new('Nap and pulls','DISPLACE')
            d.strength=.00248
            d.texture=grain

    def edge(title,path,radius,m=thread,closed=False,stitch=False):
        p=np.array(path)
        if stitch:
            if closed:p=np.vstack([p,p[0]])
            t=np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))
            n=max(1,int(t[-1]/.0072))
            sample=(np.arange(n)[:,None]+np.array([.05,.38,.715]))*t[-1]/n
            segments=np.stack([np.interp(sample,np.r_[0.,t],v) for v in p.T],axis=2)
            segments[:,1,1]-=.00034
            lines(col,root,title,segments,m,radius)
        else:lines(col,root,title,[p],m,radius,closed,1)
    def knot(title,center,scale,m):
        template=next(o for o in col.objects if o.name.startswith('Hazel.') or o.name=='Hazel')
        ob=template.copy()
        ob.data=template.data.copy()
        ob.name=title
        ob.parent=root
        ob.data.materials[0]=m
        ob.location=center
        ob.rotation_euler=(0,0,0)
        ob.scale=scale
        col.objects.link(ob)
        return ob
    b.context.view_layer.update()
    def project(name):
        ob=parts[name][0][0]
        tree=BVHTree.FromObject(ob,b.context.evaluated_depsgraph_get())
        def front(x,z,bias=0.):
            p,n=tree.ray_cast((x,-.46,z),(0,1,0),.54)[:2]
            if p is None:raise ValueError((name,x,z))
            return np.array(p)-np.array([0,bias,0])
        return front
    def rim(name,n,index,offset=.0015):
        points=parts[name][0][1].reshape(-1,n,3)[index].copy()
        delta=points-points.mean(axis=0)
        return points+offset*delta/np.linalg.norm(delta,axis=1,keepdims=True)

    # The cape turns back over a narrow band of darker wool.
    roll=rim('Rain cape',202,0,.0012)
    edge('Rolled selvedge',roll,.00314,shadow,True)
    edge('Folded bias tape',rim('Rain cape',202,1),.00148,line,True)
    edge('Linen backstitch',rim('Rain cape',202,3,.00257),.00062,thread,True,True)
    fluff=[]
    for p,q in zip(roll,np.roll(roll,-1,axis=0)):
        for _ in range(6):
            x,y,z=p+(q-p)*rng.random()
            d=rand(.0008,.0066)
            fluff.append([(x,y,z,1),(x+.001,y-.002,z-d*.5,.73),(x+rand(-.003,.003),y-.002,z-d,.04)])
    lines(col,root,'Frayed twill',fluff,top,.000278)
    for j in (0,2):
        edge('Skirt binding',rim('Kirtle',408,j,.002),.00163 if j==0 else .00072,shadow if j==0 else line,True,j==2)

    # Real closures lie against the evaluated front of the fabric. Ragged
    # folds and the two different postures put the centres at different depths.
    cape=project('Rain cape')
    front=project('Kirtle')
    def center(z):return -.318*bend(z)
    zs=np.linspace(1.046,1.303-(.022 if night else 0),110)
    def strip(dx):
        return [front(center(z)+dx,z,.0015) for z in zs]
    edge('Turned placket',strip(-.0085),.0021,shadow)
    edge('Buttonhole twist',strip(-.0125),.00059,line,stitch=True)
    for z in np.arange(1.067,1.265,.032):
        x=center(z)
        a=front(x,z,.0021)
        knot('Leather shank button',a,(.006,.005,.00595),iron)
        edge('Bound buttonhole',[front(x+d,z,.00131) for d in np.linspace(-.0065,.0086,8)],.00103,shadow)
        knot('Worn recess',a-(0,.0043,0),(.0033,.001,.0033),leather)
    # Collar fastening. Two figure-eight loops and a round boss on a
    # hammered brass pin. Surface normal follows the fold beneath the pin.
    z=1.337 if night else 1.376
    x=center(z)-.043
    p=cape(x,z,.0037)
    t=(cape(x+.011,z)-cape(x-.011,z))/.022
    u=(cape(x,z+.011)-cape(x,z-.011))/.022
    t[1]=np.clip(t[1],-.56,.56)
    u[1]=np.clip(u[1],-.57,.57)
    t/=np.linalg.norm(t)
    u-=np.dot(u,t)*t
    u/=np.linalg.norm(u)
    n=np.cross(t,u)
    p+=n*.004
    angles=np.linspace(0,tau,85)[:-1]
    def circle(rad,c=p):return [c+rad*(np.cos(a)*t+np.sin(a)*u) for a in angles]
    edge('Border of the brooch',circle(.025),.00365,iron,True)
    edge('Inner bead',circle(.020),.0016,iron,True)
    edge('Pin',[p-.027*t+.002*n,p+.005*n,p+.031*t+.002*n],.00213,iron)
    for a in np.arange(8)*pi/4:
        o=p+.0225*(np.cos(a)*t+np.sin(a)*u)+.003*n
        knot('Brooch stud',o,(.00215,)*3,iron)
    for s in (-1,1):
        loop=[cape(x+s*d,z+.009*np.sin((d-.021)*66)*s,.0025) for d in np.linspace(.021,.075,18)]
        loop[0]=p+s*t*.021+n*.002
        loop[-1][1]+=.0027
        knot('Cloak keeper',loop[-2],(.0058,.0038,.007),leather)
        knot('Keeper stud',loop[-2]-(0,.0032,0),(.0027,.0019,.0027),iron)
        edge('Cloak thong',loop,.00327,leather)
        edge('Split thong',[a+(0,-.0001,-.0054) for a in loop],.00245,leather)
    # Edge-worn leather belt, holes and tongue.
    belt=project('Belt')
    for j in (1,8):
        edge('Belt grain',rim('Belt',192,j,.0016),.0014,shadow,True)
    for j in (2,7):
        edge('Saddler stitches',rim('Belt',192,j,.0022),.00061,thread,True,True)
    for dx in (.045,.061,.078,.095,.112,.129,-.042,-.058):
        z=1.029+.042*dx-.005*sin(7*dx+.3)
        pos=belt(center(z)+dx,z,.0013)
        knot('Punched strap',pos,(.00351,.0021,.00351),shadow)
        if dx<0:knot('Buckle rivet',pos-(0,.0012,0),(.00308,.0021,.00308),iron)
    k=center(1.03)
    edge('Tongue',[(k-.027,-.173,1.026),(k-.011,-.182,1.029),(k+.032,-.173,1.028)],.00243,iron)
    if night:
        for j in (0,-1):
            edge('Wrist binding',rim('Leather cuff',72,j,.0005),.0022,shadow,True)
        edge('Glover stitch',rim('Leather cuff',72,1,.0009),.00082,thread,True,True)
    for ob,q in parts['Boot']:
        rows=q.reshape(-1,96,3)
        edge('Boot welt',rows[0],.0041,shadow,True)
        edge('Cobbler stitch',rows[3],.00094,line,True,True)
        edge('Turned boot top',rows[-1],.0027,line,True)
        for j in (-11,11):
            edge('Vamp',rows[4:26,j],.0014,shadow)
