"""Pose the local MakeHuman torso and tailor the existing garments in metres."""
import bpy as b
import numpy as np
from numpy import exp, cos, sin, pi
from HeadsmanVisage import patch, strokes, surface
from Pestilence import ease, falloff as bell
from HeadsmanFinish import venous_relief


def joints(side):
    # Each row is the lateral, posterior and vertical position of a joint.
    # A slight difference in shoulder pitch leaves one glove further forward.
    return np.array([[.226,-.002+.011*side,1.559-.009*side],
                     [.296, .018+.029*side,1.24-.006*side],
                     [.328+.001*side,-.135+.033*side,.963-.012*side]])


def trunk(points):
    """Barrel chest and upper back. Apply this to the cut leather too,
    so the straps still lie against the same anatomy after the fitting.
    """
    x,y,z=points.T
    ax=abs(x)
    yoke=ease((1.653-z)/.082)
    ribs=bell(z-1.387,.169)
    belly=bell(z-1.153,.123)
    waist=ease((z-.73)/.355)
    # Strong obliques above a tight waistband, pronounced latissimus shelf
    # below each armpit. Keep the hips broad enough for the planted stance.
    width=.124+.056*ribs+.038*bell(z-1.31,.107)+.027*bell(z-1.57,.073)
    width+=.022*(1-waist)
    thick=.083+.084*waist+.034*ribs
    breast=bell(ax-.091,.082)*bell(z-1.439,.087)*ease((-y-.036)/.069)
    pec=.009*breast-.0028*bell(z-1.353-.04*ax,.012)*ease((-y-.067)/.04)
    pit=.009*bell(z-1.381,.092)*bell(ax-.133,.068)*ease((y-.01)/.067)
    back=.014*bell(z-1.524,.104)*bell(ax-.075,.069)*ease((y-.01)/.05)
    bridge=.034*bell(ax-.118,.078)*bell(z-1.597,.066)
    shoulder=.012*bell(ax-.185,.067)*bell(z-1.581,.069)
    yy=y+(y*thick-.021*belly*ease((-y-.045)/.05)-pec+pit+back)*yoke
    return np.stack((x*(1+width*yoke),yy,z+yoke*(bridge+shoulder)),axis=1)


def unit(x):
    return x/np.linalg.norm(x)


def bend(p,old,new):
    """Articulate in the plane of the elbow, retaining the lateral bone axis."""
    def frame(j):
        u,v=unit(j[1]-j[0]),unit(j[2]-j[1])
        outside=unit(np.cross(v,u))
        return outside,u,v
    out,u,v=frame(old)
    lat,a,bend_to=frame(new)
    # Keep the outer face of each elbow pointing away from the ribcage.
    if lat[0]<0: lat=-lat
    joint=p-old[1]
    d=joint@unit(u+v)
    mid=ease((d+.078)/.156)
    t=(p-old[0])@u
    def map_bone(i,d0,d1):
        k=np.linalg.norm(new[i+1]-new[i])/np.linalg.norm(old[i+1]-old[i])
        across=(joint@out)[:,None]
        front=(joint@np.cross(d0,out))[:,None]
        along=(joint@d0)[:,None]
        # The elbow stays narrow between the upper arm and the forearm belly.
        width=1.284+.443*bell(d+.112,.064)+.303*bell(d-.065,.051)+.489*bell(d+.225,.05)
        across*=1+.082*bell(d+.126,.066)[:,None]
        section=across*lat+front*np.cross(d1,lat)
        return new[1]+k*along*d1+section*width[:,None]
    upper=map_bone(0,u,a)
    lower=map_bone(1,v,bend_to)
    posed=upper+(lower-upper)*mid[:,None]
    # Ease the inside fold open as the forearm extends, keeping the tip
    # of the elbow behind the crease.
    front=joint@np.cross(unit(u+v),out)
    posed+=np.cross(unit(a+bend_to),lat)*(.06*front*bell(d,.044))[:,None]
    return posed,t


def relief(p,normal,arm):
    """Secondary forms emerge from the continuous arm, including the elbow
    crease, the distal attachment of the deltoid and the wrist extensors.
    """
    x,y,z=p.T
    side=np.sign(x)
    h=z+side*.006-.018
    s,e,w=np.moveaxis(np.array([joints(-1),joints(1)])[(side>0).astype(int)],1,0)
    def mid(i):
        return (e[:,i]+(e[:,i]-w[:,i])*np.minimum(0,(z-e[:,2])/(e[:,2]-w[:,2]))
                +(s[:,i]-e[:,i])*np.maximum(0,(z-e[:,2])/(s[:,2]-e[:,2])))
    a=np.arctan2(abs(x)-mid(0),mid(1)-y)
    def local(c,width):
        return bell(np.arctan2(sin(a-c),cos(a-c)),width)
    # Bias the planes gently. A rounded cross section everywhere conceals the
    # tendon insertions and the direction of pull of the muscles.
    shape=.021*local(1.16,.84)*bell(h-1.505,.064)
    shape+=.0081*local(.27,.54)*bell(h-1.511,.057)
    shape-=.0049*local(.40,.79)*bell(h-1.466+.045*sin(a),.015)
    shape-=.0036*local(2.15,.81)*bell(h-1.392-.047*cos(a),.018)
    shape+=.014*local(-.16,.76)*bell(h-1.347,.069)
    shape+=.0085*local(1.26,.73)*bell(h-1.329,.061)
    shape-=.0029*local(-.72,.21)*bell(h-1.392,.047)
    shape+=.0037*local(-.95,.58)*bell(h-1.322,.057)
    shape+=.0091*local(2.76,.76)*bell(h-1.358,.095)
    shape+=.0042*local(2.07,.46)*bell(h-1.382,.076)
    shift=.65+1.3*(1.346-h)
    shape-=.0058*local(shift,.27)*bell(h-1.339,.077)
    shape+=.0037*local(shift+.30,.32)*bell(h-1.313,.063)
    shape-=.0033*local(.04,.66)*bell(h-1.265-.025*sin(a),.018)
    shape-=.0021*local(-1,.29)*bell(h-1.34,.096)
    shape-=.0028*local(1.92,.31)*bell(h-1.314,.072)
    # Epicondyles, anconeus and the fold across the cubital fossa.
    crease=h-1.213-.012*sin(a-.48)+.003*cos(3*a)+.0031*side*sin(3*a-.42)
    shape-=local(-.14,.91)*(.0019*bell(crease,.011)+.00086*bell(crease+.004,.0032))
    shape+=.004*local(1.62,.41)*bell(h-1.228,.019)
    shape+=.003*local(3.17,.57)*bell(h-1.214,.024)
    ridge=.72+3.59*(h-1.19)
    shape+=.008*local(ridge,.43)*bell(h-1.172,.063)
    shape-=.0027*local(ridge+.59,.20)*bell(h-1.124,.068)
    shape-=.0024*local(-.12,.55)*bell(h-1.196+.023*sin(a),.017)
    shape-=.0025*local(ridge-.37,.167)*bell(h-1.152,.065)
    shape+=.0041*local(-.60,.49)*bell(h-1.163,.052)
    shape-=.0019*local(1.74+3.3*(h-1.1),.21)*bell(h-1.135,.089)
    shape+=.0018*local(-.27,.18)*bell(h-1.074,.073)
    shape+=.0023*local(1.33,.21)*bell(h-1.091,.077)
    # Long anterior fibres insert into the lateral upper arm. Deltoid,
    # brachialis and triceps have different directions and distal ends.
    shape+=.0042*local(.53+3.46*(1.51-h),.42)*bell(h-1.488,.048)
    shape-=.0023*local(.98+2.1*(1.52-h),.17)*bell(h-1.464,.065)
    shape-=.00155*local(1.71+2.7*(h-1.46),.16)*bell(h-1.505,.046)
    shape+=.0033*local(1.82,.46)*bell(h-1.479,.068)
    shape-=.0028*local(1.38,.31)*bell(h-1.416-.068*cos(a),.020)
    shape+=.0039*local(1.34-1.66*(1.35-h),.42)*bell(h-1.328,.066)
    shape-=.00255*local(1.83-4.48*(1.326-h),.19)*bell(h-1.354,.072)
    shape+=.0036*local(2.32,.72)*bell(h-1.346,.055)
    shape-=.0025*local(-.54+2.34*(1.31-h),.16)*bell(h-1.341,.071)
    shape+=.0037*local(-.26,.49)*bell(h-1.331,.043)
    # The distal biceps tendon meets the inside elbow. The brachioradialis
    # sweeps diagonally out from the ulna and narrows above the gauntlet.
    shape+=.0024*local(.038,.21)*bell(h-1.251,.041)
    shape-=.0021*local(-.223,.15)*bell(h-1.263,.029)
    shape-=.00165*local(.36,.18)*bell(h-1.251,.029)
    shape+=.0032*local(1.42,.27)*bell(h-1.232,.016)
    shape+=.0022*local(-1.57,.30)*bell(h-1.213,.026)
    shape+=.0028*local(3.03,.36)*bell(h-1.205,.014)
    shape-=.0018*local(2.36,.22)*bell(h-1.221+.012*cos(a),.026)
    shape+=.0034*local(ridge-.11,.28)*bell(h-1.177,.045)
    shape-=.00215*local(ridge+.42,.159)*bell(h-1.151,.071)
    shape+=.0021*local(-.05+1.88*(h-1.08),.173)*bell(h-1.133,.052)
    shape+=.0033*local(1.53+2.1*(h-1.136),.33)*bell(h-1.145,.056)
    shape-=.0023*local(2.29-2.35*(1.15-h),.19)*bell(h-1.132,.043)
    # The inward crease is narrowest in front of the radius. Carry the
    # same landmark into a subtle red tint in the skin material.
    fold=local(-.08,1.12)*(bell(crease,.0051)+.49*bell(crease+.008,.0035))
    shape-=.00092*fold
    shape+=.0006*local(.1,.88)*bell(crease-.007,.0041)
    creak=h+.008*sin(4.7*a)+.0015*sin(11*a)
    for level in (1.181,1.192,1.197):
        shape-=.00039*local(2.98,.89)*bell(creak-level,.0026)
    # Layer the polish of the wrist binding, tanning at the shoulders and
    # old scratches on the bony side of the forearm in local arm space.
    scars=np.zeros_like(h)
    abrasion=np.zeros_like(h)
    for k,theta,h0,angle,length,width in [
            (-1,.65,1.169,-.54,.024,.0016),(-1,.64,1.161,-.61,.012,.0011),
            (-1,1.55,1.404,.41,.031,.0019),(-1,-.19,1.352,.38,.019,.0015),
            (1,.54,1.104,.39,.027,.0015),(1,1.78,1.167,-.67,.033,.0023),
            (1,1.7,1.174,-.61,.014,.0013),(1,1.13,1.48,-.44,.026,.002)]:
        dist=np.arctan2(sin(a-theta),cos(a-theta))*.062
        across=(h-h0)-angle*dist+.0011*sin(265*dist+theta)+.0005*cos(393*dist)
        edge=bell(dist,length)*(side==k)
        scars+=edge*bell(across,width)*(.678+.11*cos(237*dist+angle))
        abrasion+=edge*bell(across-.0008,width*3.6)
    shape+=.00068*scars-.00029*abrasion
    # Sample the tributary map in arm space and carry its colour along
    # with the relief, including across the elbow.
    veins=np.zeros(len(x))
    tint=veins.copy()
    for k in (-1,1):
        selected=(side==k)&(arm>.001)
        levels=np.linspace(1.02,1.57,440)
        angles=np.linspace(-pi,pi,410)
        rise,blue=venous_relief(angles*k,levels,k)
        column=np.rint((a[selected]/(2*pi)+.5)*(len(angles)-1)).astype(int)
        row=np.clip(np.rint((h[selected]+.013-1.02)/.55*(len(levels)-1)).astype(int),0,len(levels)-1)
        veins[selected]=rise[row,column]
        tint[selected]=blue[row,column]
    # Very slight change of relief on the more relaxed side.
    mask=ease((arm-.35)/.60)*ease((1.633-z)/.052)*ease((z-1.01)/.032)
    fade=mask*ease((h-1.041)/.057)
    p+=normal*(mask*(shape*(1.-.085*side)+1.026*veins))[:,None]
    wear=fade*(.39*fold+.44*abrasion+.33*local(1.95,1.46)*bell(h-1.215,.041))
    return {'Capillaries':mask*tint,'Pressure':wear,'Healed scratches':fade*scars}


def build(coll,root,body,groups,mat):
    faces=np.array(groups['body'])
    # Keep the continuous shoulder girdle, both arms and the nape. End the
    # skin inside the heavy gloves, belt and the separately sculpted head.
    x,y,z=body.T
    ax=abs(x)
    keep=(z>.887)&(z<1.508)
    src=np.column_stack((ax,y,z))
    dst=np.column_stack((ax*(1.076+.051*bell(z-1.34,.16)),y*1.142+.019,z*1.107))
    torso=ease((.20-ax)/.071)
    dst[:,1]-=torso*bell(z-1.283,.098)*ease((-y-.025)/.077)*(.006+.007*bell(ax-.081,.049))
    dst[:,1]-=.025*ease((z-1.405)/.095)
    wt=np.zeros(len(src))
    for sign,key in ((-1,'r'),(1,'l')):
        def center(name):
            p=body[np.unique(groups['joint-'+key+'-'+name])].mean(0)
            p[0]*=sign
            return p
        old=np.array([center(n) for n in ('shoulder','elbow','hand')])
        new=joints(sign)
        select=(x*sign>.115)&(z>.84)
        p=src[select]
        cut=(p-old[2])@unit(old[2]-old[1])
        keep[select]&=(cut<.014)|(p[:,0]<.328)
        posed,t=bend(p,old,new)
        # Blend through the scapular fold and armpit rather than cutting a
        # seam at the sleeve. Preserve the skin continuous under the braces.
        high=ease((p[:,2]-1.281)/.121)
        start=.172-.045*high
        mix=ease((p[:,0]-start)/(.043+.055*high))
        mix*=ease((p[:,2]-.884)/.23 + np.clip((p[:,0]-.218)/.11,0,1))
        dst[select]+=mix[:,None]*(posed-dst[select])
        wt[select]=mix
    dst[:,0]*=np.sign(x)
    # Cinch the soft tissue underneath the belt and move the upper back
    # in under the yoke. Preserve the axillary fold and the free upper arm.
    level=dst[:,2]
    center=ease((level-1.105)/.34)
    dst[:,0]*=1.-(1-wt)*(.188*(1-center)+.058*center+.14*ease((level-1.575)/.063))
    dst[:,1]+=(1-wt)*(.018*(1-center)-.007*center)
    dst[:,1]*=1.-(1-wt)*(.17*(1-center)+.085*center)
    dst[:,1]+=(1-wt)*ease((-dst[:,1]-.048)/.05)*.009*bell(level-1.39,.053)
    dst+=(trunk(dst)-dst)*(1.-wt)[:,None]
    faces=faces[keep[faces].all(1)]
    ids,inv=np.unique(faces,return_inverse=True)
    ob=patch(coll,root,'Anatomy | shoulders to wrists',dst[ids].tolist(),
             inv.reshape(faces.shape).tolist(),mat,3)
    attr=ob.data.attributes.new('Arm influence','FLOAT','POINT')
    attr.data.foreach_set('value',wt[ids].astype('f'))
    b.context.view_layer.update()
    source=ob.data
    dg=b.context.evaluated_depsgraph_get()
    me=b.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    ob.modifiers.clear()
    ob.data=me
    b.data.meshes.remove(source)
    p=np.empty((len(me.vertices),3),'f')
    n=np.empty_like(p)
    mask=np.empty(len(p),'f')
    me.vertices.foreach_get('co',p.ravel())
    me.vertices.foreach_get('normal',n.ravel())
    me.attributes['Arm influence'].data.foreach_get('value',mask)
    fields=relief(p,n,mask)
    me.vertices.foreach_set('co',p.ravel())
    for name,values in fields.items():
        attr=me.attributes.new(name,'FLOAT','POINT')
        attr.data.foreach_set('value',values.astype('f'))
    me.update()
    # Follicles are sampled over faces by area. A random barycentric
    # offset prevents a regular lattice on the denser elbow topology.
    rng=np.random.default_rng(134)
    me.vertices.foreach_get('normal',n.ravel())
    me.calc_loop_triangles()
    tri=np.empty((len(me.loop_triangles),3),'i')
    me.loop_triangles.foreach_get('vertices',tri.ravel())
    first=tri[:,0]
    exposed=(mask[first]>.97)&(p[first,2]>1.062)&(p[first,2]<1.546)
    tri=tri[exposed]
    v0,v1,v2=np.moveaxis(p[tri],1,0)
    area=np.linalg.norm(np.cross(v1-v0,v2-v0),axis=1).astype(float)
    pick=tri[rng.choice(len(area),11540,p=area/area.sum())]
    weights=rng.dirichlet([1.,1.,1.],len(pick))
    def interpolate(v):
        return (v[pick]*weights[:,:,None]).sum(axis=1)
    position=interpolate(p)
    normal=interpolate(n)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    clips=[[],[]]
    for point,norm in zip(position,normal):
        x,y,z=point
        s=1 if x>0 else -1
        upper=z>1.24
        outer=norm[0]*s
        density=(.395 if upper else .88)+.3*outer+.126*norm[1]
        if rng.random()>density or outer<-.42:continue
        # Hairs sweep diagonally down the radius and backwards over the ulna.
        v=np.array((s*(.19+.18*sin(59*z)),.29 if upper else -.15,-1.))
        v+=rng.normal(0.,.195,3)
        v=unit(v-norm*np.dot(norm,v))
        length=rng.uniform(.0037,.0127)*(.57 if upper else 1.)
        lift=rng.uniform(.11,.278)
        sweep=np.cross(norm,v)*rng.uniform(-.14,.23)
        mid=point+length*(.52*v+.18*sweep+(lift+.09)*norm)
        tip=point+length*(v+sweep+lift*norm)
        bucket=1 if rng.random()<.18 else 0
        clips[bucket].append([(*(point-.00021*norm),.89),(*mid,.82),(*tip,.036)])
    for paths,mat,width in zip(clips,[(.029,.011,.005),(.113,.057,.021)],[.000129,.000105]):
        strokes(coll,root,'Arm hair',paths,surface('Weathered body hair',mat,.69),width,0)
    return ob

def tailored(p,kind):
    """Ease the original patterns onto the posed body. The same field moves
    seams, hardware and cloth at each height to keep the sewing attached."""
    x,y,z=p.T
    s=np.sign(x)
    if kind=='glove':
        for side in (-1,1):
            pick=s==side
            w=joints(side)[2].copy()
            w[0]*=side
            w[2]-=.006
            base=np.array([.412*side,-.124+.025*side,.891])
            q=(p[pick]-base)*[.872,.845,.883]
            # Relax the fingers back towards the thigh.
            q[:,0]-=side*.056*q[:,2]
            q[:,1]-=.16*q[:,2]
            # The gauntlet pulls tight around a tapered wrist. Seat the
            # top of the glove inside the cuff and let the curled fingers
            # turn clear of the upper fold of leather at the hip.
            _,elbow,wrist=joints(side)
            line=(elbow-wrist)*[side,1.,1.]
            center=line[:2]*(q[:,2,None]-.006)/line[2]
            radius=np.linalg.norm((q[:,:2]-center)/[.038,.041],axis=1)
            tuck=ease((q[:,2]+.071)/.030)
            compression=tuck*(1.-1./np.maximum(1.,radius))
            q[:,:2]+=(center-q[:,:2])*compression[:,None]
            if side>0:
                flex=ease((-q[:,2]-.054)/.106)
                q[:,0]+=.013*flex
                q[:,1]-=.016*flex
            p[pick]=w+q
        return p
    if kind=='boot':
        # The boot last gets only a small increase. Additional breadth is
        # in the calves and thighs, with the boots set further apart.
        calf=bell(z-.37,.164)
        thigh=bell(z-.75,.215)
        lateral=x*(.77+.089*calf+.086*thigh)+s*(.027-.016*calf)*ease((.88-z)/.279)
        return np.stack((lateral,y*(.87+.082*calf+.123*thigh),z),axis=1)
    if kind=='mantle':
        t=ease((z-1.494)/.163)
        return trunk(np.column_stack((x*(.752+.248*t),y*(.803+.197*t),z)))
    if kind=='neck':
        return p
    # A men's apron drawn in at the waist, with room at the knee to stride.
    q=ease((z-1.18)/.302)
    sx=.746+.017*ease((.86-z)/.275)-.012*q
    sy=.801+.036*ease((1.02-z)/.237)+.069*ease((z-1.15)/.22)
    center=.009*ease((z-1.23)/.268)
    tension=.008*bell(z-1.385,.066)*bell(abs(x)-.126,.091)*ease((-y-.064)/.06)
    # The back of the trunk falls away more sharply than the breast.
    spine=ease((y-.058)/.071)*ease((z-1.094)/.104)*ease((1.576-z)/.109)
    return trunk(np.column_stack((sx*x,sy*y+center-tension-.031*spine,z)))


def fit(coll):
    from mathutils.bvhtree import BVHTree
    anatomy=next(o for o in coll.objects if o.name.startswith('HM | Anatomy'))
    mesh=BVHTree.FromObject(anatomy,b.context.evaluated_depsgraph_get())

    def place(p,kind):
        q=tailored(p,kind)
        if kind=='mantle':
            # The cut edge and its stitching break over the real shoulder.
            for v in q:
                if v[2]<1.477:continue
                top=mesh.ray_cast((v[0],v[1],1.78),(0,0,-1),.32)[0]
                if top and top.z<1.66:
                    gap=top.z+.011-v[2]
                    v[2]+=.5*(gap+np.hypot(gap,.006))
                # Switch to surface-normal clearance on the steep transition
                # to the back, where a vertical offset gives little stand-off.
                hit,n,_,distance=mesh.find_nearest(v,.035)
                if hit is not None:
                    # The leather braces run under the cowl. Allow for the
                    # raised stitching on the slope of each shoulder blade.
                    brace=bell(abs(v[0])-.121,.053)*ease((v[1]+.005)/.075)
                    gap=.010+.007*brace*ease((1.652-v[2])/.052)-np.dot(v-np.asarray(hit),n)
                    v+=np.asarray(n)*(.5*(gap+np.hypot(gap,.004)))
        if kind in ('brace','bridge'):
            # Bend over the shoulder, then track the back. Keep the two
            # cross pieces layered and the eyelets proud of the leather.
            for v in q:
                if v[2]<1.115: continue
                if kind=='brace':
                    v[1]-=.006*ease((v[1]-.072)/.068)*ease((v[2]-1.48)/.046)
                if v[2]>1.512:
                    hit=mesh.ray_cast((v[0],v[1],1.76),(0,0,-1),.262)[0]
                    if hit:
                        # The doubled leather thins under the cowl. Pull
                        # the seams snug over the crest of the shoulder.
                        gap=hit.z+.012-.004*ease((v[2]-1.54)/.055)-v[2]
                        v[2]+=.5*(gap+np.hypot(gap,.005))
                if v[1]>.054:
                    hit=mesh.ray_cast((v[0],.3,v[2]),(0,-1,0),.30)[0]
                    if hit:
                        margin=.017 if kind=='bridge' else .011-.004*ease((v[2]-1.48)/.05)
                        gap=hit.y+margin-v[1]
                        v[1]+=.5*(gap+np.hypot(gap,.004))
        return q

    for ob in list(coll.objects):
        name=ob.name[5:] if ob.name.startswith('HM | ') else ''
        if not name or name.startswith(('Anatomy','Arm hair','Bracer','Strap pin')):
            continue
        if name.startswith('Gloves'):
            kind='glove'
        elif name.startswith(('Boot','Breeches','Vamp','Soles','Quarter seam')):
            kind='boot'
        elif name.startswith(('Cowl | lappets','Cape ')) or name=='Snagged warp':
            kind='mantle'
        elif name.startswith(('Cowl |','Frayed ends','Neck binding')):
            kind='neck'
        elif name.startswith(('Harness | braces','Harness | raised','Harness | stitches','Shoulder rivets')):
            kind='brace'
        elif name.startswith(('Rear ','Harness | bridge')):
            kind='bridge'
        else:
            kind='apron'
        if ob.type=='MESH':
            v=ob.data.vertices
            p=np.empty((len(v),3),'f')
            v.foreach_get('co',p.ravel())
            v.foreach_set('co',place(p,kind).astype('f').ravel())
            ob.data.update()
        elif ob.type=='CURVE':
            controls=[q for path in ob.data.splines for q in path.points]
            if not controls: continue
            p=np.array([q.co[:3] for q in controls])
            for q,v in zip(controls,place(p,kind)):
                q.co=(*v,1.)
            if kind!='neck':
                ob.data.bevel_depth*=.84


def settle(coll):
    """Shift the pelvis towards the planted boot with a slight counterturn
    through the ribcage. Keep face, eye alignment and both soles unchanged.
    """
    def stance(points):
        x,y,z=points.T
        hip=ease((z-.08)/.89)*ease((1.57-z)/.59)
        foot=ease((.63-z)/.48)
        twist=.067*hip
        # The forward foot turns out slightly at the toe.
        toe=foot*ease((x-.025)/.071)
        xx=x*cos(twist)-y*sin(twist)+.026*hip-.122*toe*(y+.047)
        yy=y*cos(twist)+x*sin(twist)-.041*toe+.015*foot
        zz=z-.024*hip*x
        return np.stack((xx,yy,zz),axis=1)

    for ob in coll.objects:
        if ob.type=='MESH':
            v=ob.data.vertices
            co=np.empty((len(v),3),'f')
            v.foreach_get('co',co.ravel())
            v.foreach_set('co',stance(co).astype('f').ravel())
            ob.data.update()
        elif ob.type=='CURVE':
            controls=[p for sp in ob.data.splines for p in sp.points]
            if not controls:continue
            points=np.array([p.co[:3] for p in controls])
            for p,q in zip(controls,stance(points)):
                p.co=(*q,1.)
