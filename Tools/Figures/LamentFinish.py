"""Finish both Greywater marble studies in their original object space."""
from math import pi
import numpy as np
import bpy
from numpy import exp, sin, cos, sqrt
from mathutils.bvhtree import BVHTree


def _smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def _bell(x,w):
    return exp(-(x/w)**2)


def _xyz(ob):
    p=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',p.ravel())
    return p.astype(float)


def _replace(ob,pts):
    assert np.isfinite(pts).all(),ob.name
    ob.data.vertices.foreach_set('co',pts.astype('f').ravel())
    ob.data.update()


def _features(points):
    """The face and liquid share this displacement. Dimensions in mm."""
    x,y,z=(points*1000.).T
    a=np.abs(x)
    front=_smooth((-y-61.)/43.)
    g=_bell
    # A continuous sweep from superciliary arch to nose and cheekbone.
    arch=18.4+3.2*g(a-32,13)-4*g(a-47,9)+x*.012
    brow=g(a-29,20)
    dy=brow*(-2.68*g(z-arch,5.6)+1.36*g(z-arch+6.5,3.1))
    dy+=1.2*g(a-30,19)*g(z-7-.9*sin(a*.21),2.4)
    dy-=2.35*g(a-41,14)*g(z+19-.3*(a-39),10)
    dy+=1.47*g(a-28,13)*g(z+11-.008*(a-30)**2,3.55)
    dy+=1.85*g(a-49,15)*g(z+45,18)
    dy-=2.2*g(a,8.6)*g(z-1,21)
    dy+=.92*g(a-9,3.6)*g(z+17,16)
    dy-=1.06*g(a-12,3.1)*g(z+32,5.35)
    dy+=1.23*g(a-16.3,1.8)*g(z+32,5.1)
    dy+=1.28*g(a-9,3.1)*g(z+38,1.74)
    dy+=.7*g(a-18-.42*(-z-35),2.4)*g(z+43,11)
    # Cupids bow, the two columns of the philtrum and the break at the chin.
    dy+=1.8*g(a,2.95)*g(z+47,5)
    dy-=1.12*g(a-4.7,1.9)*g(z+47,4.1)
    dy-=1.83*g(a-5.3,5)*g(z+55,3.44)
    dy-=2.28*g(a-4.2,9.1)*g(z+65.1,3.45)
    dy+=.85*g(a-18,3.1)*g(z+59,3.4)
    dy-=1.3*g(a,18)*g(z+84,12)
    dy+=.56*g(a,13)*g(z+73,3)
    # Slightly soften the angular corners of the original jaw.
    dz=(3.5*g(a,21)*g(z+99,19)+3.3*g(a-20,8)*g(z+96,10)+.67*g(a-6,3.6)*g(z+53,4)
        -.41*g(a,3.9)*g(z+55,6)+.9*g(a-18,4)*g(z+60,6)
        -.68*g(a,13)*g(z+65,4)+.43*g(x-16,7)*g(z+57,9))
    dz-=.52*np.tanh((z+60.)/1.5)*g(z+60,4.9)*g(a,19)
    dx=x*(.083*g(z+73,18)-.095*g(z+56,13)*g(a-52,22)
          +.033*g(z+23,20)-.075*g(z+95,13))
    return points+np.stack((dx,dy,dz),axis=1)*front[:,None]*.001


def _mask(col,parent,name,verts,mat,reverse=False,loop=False):
    rows,n=verts.shape[:2]
    f=np.arange((rows-1)*n).reshape(-1,n)
    k=np.roll(f,-1,axis=1)
    quads=np.stack((f,k,k+n,f+n),axis=-1)
    if not loop:
        quads=quads[:,:-1]
    if reverse:
        quads=quads[:,:,::-1]
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts.reshape(-1,3).tolist(),[],quads.reshape(-1,4).tolist())
    data.materials.append(mat)
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),bool))
    uv=data.uv_layers.new(name='Carving')
    x,y=np.meshgrid(np.linspace(0,1,n+int(loop)),np.linspace(0,1,rows))
    table=np.stack((x,y),axis=-1)
    val=np.stack((table[:-1,:-1],table[:-1,1:],table[1:,1:],table[1:,:-1]),axis=2)
    if reverse:
        val=val[:,:,::-1]
    uv.data.foreach_set('uv',val.astype('f').ravel())
    data.update()
    ob=bpy.data.objects.new(name,data)
    ob.parent=parent
    col.objects.link(ob)
    return ob


def _face(col,face,stone):
    _replace(face,_features(_xyz(face)))
    for ob in list(col.objects):
        if ob.name.startswith('Ink | hanging'):
            ob.location=_features(np.array([ob.location[:]]))[0]
        elif ob.name.startswith('Ink |'):
            _replace(ob,_features(_xyz(ob)))
    tree=BVHTree.FromPolygons([p.co for p in face.data.vertices],[p.vertices[:] for p in face.data.polygons])
    def depth(x,z):
        pt=tree.ray_cast((x*.001,-.28,z*.001),(0,1,0))[0]
        return pt.y*1000 if pt and pt.y<-.109 else -124.
    opened=any(o.name.startswith('Open marble') for o in col.objects)
    _curls(col,face.parent,stone,opened)
    for s in (-1,1):
        # Carve the lip of the upper eyelid from the deepest part of the
        # socket. Its outside end disappears behind the zygomatic arch.
        u=np.linspace(-1.,1.,79)
        arc=(1-u*u)
        x=(29.+(15.7 if opened else 17.2)*u)*s
        if opened:
            z=-1.14+1.38*u+5.33*arc**1.19-.94*u*arc
            y=-129.69+2.04*u+5.73*u*u
        else:
            z=-3.12+1.22*u-2.75*arc
            y=-130.39+2.38*u+6.33*u*u
        outer=z+5.+(3.9 if opened else 10.)*arc
        base=np.array([depth(X,Z) for X,Z in zip(x,outer)])
        rows=[]
        for t,bulge in [(-.052,2.55),(-.03,.36),(0,-.05),(.062,-.56),(.147,-.78),(.26,-.77),
                         (.43,-.44),(.54,-.12),(.64,.46),(.704,1.6),(.812,1.04),(.938,.5),(1.,1.32)]:
            v=max(0,t)
            # A clean narrow crease catches light at grazing angles.
            q=_smooth(v)*v
            yy=y*(1-q)+base*q+bulge*arc**.36+3.9*(1-arc)**5
            zz=z+(outer-z)*t
            rows.append(np.stack((x,yy,zz),axis=-1))
        ob=_mask(col,face.parent,'Upper lid | carved fold',np.asarray(rows)*.001,stone,reverse=s<0)
        md=ob.modifiers.new('Polish','SUBSURF')
        md.levels=md.render_levels=1
        if not opened: continue
        # Blend the outer canthus back into the cheek. The ink itself
        # continues to spring directly from the measured lower lid.
        v=np.linspace(.44,1.13,43)
        xi=s*(29.+15.7*v)
        corner=np.maximum(0,1-v*v)
        zv=-1.14+1.38*v-4.18*corner**.68
        lip=np.array([depth(a,b) for a,b in zip(xi,zv)])
        amp=_smooth((v-.44)/.27)*_smooth((1.13-v)/.26)
        rows=[]
        for u0 in np.linspace(0.,1.,11):
            zi=zv-6.1*u0+.48
            far=np.array([depth(a,b) for a,b in zip(xi,zi)])
            yi=far*.74+lip*.26+1.07-amp*(1.21+1.48*sin(pi*u0))
            rows.append(np.stack((xi,yi,zi),axis=1))
        _mask(col,face.parent,'Lid | outer corner',np.array(rows)*.001,stone,reverse=s>0)
        # Annular carving is made in the same unpigmented marble as the eye.
        # The pupil is a shallow scooped recess with a single raised fulcrum.
        a=np.linspace(0,2*pi,84,endpoint=False)
        rings=[]
        for r,d in [(6.35,-1.19),(6.06,.16),(5.74,.39),(5.42,.095),(5.23,.065),
                    (4.98,.29),(4.59,.43),(3.39,.62),(2.88,.72),(2.51,.77),
                    (2.29,.44),(2.13,.10),(.67,.02),(.065,.001)]:
            xx=r*cos(a)-s*.36
            zz=r*sin(a)+.48
            yy=-112.90-15*sqrt(1-(xx/15.4)**2-(zz/14.6)**2)-d
            yy+=.065*sin(a*28+2*sin(7*a))*_bell(r-3.7,1.18)
            rings.append(np.stack((xx+28.85*s,yy,zz),axis=-1))
        _mask(col,face.parent,'Open marble eye | carved iris',np.array(rings)*.001,stone,loop=True)
    if not opened:
        # The first study used separate raised eyelid bars. Retain their
        # names and transforms for the face pivot, bury them under the fold.
        for o in col.objects:
            if o.name.startswith(('Upper lid.','Lid margin')) or o.name=='Upper lid':
                o.location.y+=.005



def _curls(col,parent,stone,opened):
    # Delicate, fluted S locks tucked beneath the heavier carved waves.
    def strand(s,keys,phase):
        knots=np.array([keys[0],*keys,keys[-1]],float)
        t=np.arange(7)/7.
        weights=np.stack(((1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3),axis=-1)/6.
        path=np.concatenate([weights@knots[j:j+4] for j in range(len(knots)-3)])
        c=path[:,:3].copy()
        c[:,0]*=s
        h=np.linspace(0.,1.,len(c))[:,None]
        def unit(v):
            return v/np.linalg.norm(v,axis=-1,keepdims=True)
        tangent=unit(np.gradient(c,axis=0))
        side=unit(np.cross(tangent,(0,-1,0)))
        normal=np.cross(side,tangent)
        a=np.linspace(0.,2*pi,28,endpoint=False)[None,:]
        r=path[:,3:4]*(1-.22*(.5+.5*sin(5*a+6*h+1.62*cos(h*14+phase)))**2)
        pts=c[:,None,:]+(r*cos(a))[:,:,None]*normal[:,None,:]+(1.36*r*sin(a))[:,:,None]*side[:,None,:]
        _mask(col,parent,'Temple accent | trailing curl',.001*pts,stone,loop=True)
    for side in (-1,1):
        offset=1.3*side
        strand(side,[(0,-125,61,.8),(8,-137,65,2.7),(19,-145,52+offset,3.6),
                  (36,-142,44+offset,2.6),(57,-139,37+offset,3.2),
                  (60,-131,18,3.6),(53,-121,2+offset,3.4),(57,-116,-14,2.9),
                  (72,-106,-23,2.5),(75,-99,-37,2.1),(70,-92,-51,1.3),(60,-94,-53,.16)],3.)
        strand(side,[(10,-136,59,1),(28,-144,43+offset,2),(51,-139,36,1.5),
                  (60,-135,18,1.8),(52,-126,6,1.2),(51,-117,-3,.9),
                  (57,-116,-13,.72),(67,-109,-15,.12)],6.)
        lift=42 if opened and side<0 else -7
        strand(side,[(36,-128,58,1.8),(54,-143,28,3.4),
                  (75,-141,20,3.1),(92,-135,26,3.),(99,-121,16,2.5),
                  (93,-128,-10,2.5),(78,-139,-21,2.3),
                  (68,-123,-49,2.5),(81+lift*.2,-108,-65+lift*.38,2),
                  (88+lift*.61,-86,-82+lift*.49,1.25),(85+lift,-69,-97+lift*.58,.16)],1.)



def _marble(root,wing=False):
    """Coordinates are shared by the entire block, including the face."""
    m=bpy.data.materials.new('Carrara | '+('pennons' if wing else 'weathered ivory'))
    m.diffuse_color=(.72,.686,.641,1.)
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    def node(t,x,y):
        a=n.new('ShaderNode'+t)
        a.location=(x,y)
        return a
    def noise(coords,freq,detail,dist,x,y):
        a=node('TexNoise',x,y)
        a.inputs['Scale'].default_value=freq
        a.inputs['Detail'].default_value=detail
        a.inputs['Distortion'].default_value=dist
        link(coords,a.inputs['Vector'])
        return a.outputs['Fac']
    def ramp(src,colors,x,y):
        a=node('ValToRGB',x,y)
        link(src,a.inputs[0])
        els=a.color_ramp.elements
        for i,(pos,col) in enumerate(colors):
            el=els[i] if i<2 else els.new(pos)
            el.position=pos
            el.color=(*col,1)
        return a.outputs[0]
    def mix(a,b,factor,x,y):
        blend=node('MixRGB',x,y)
        blend.blend_type='MULTIPLY'
        blend.inputs[0].default_value=factor
        link(a,blend.inputs[1])
        link(b,blend.inputs[2])
        return blend.outputs[0]
    coord=node('TexCoord',-2120,0)
    coord.object=root
    pos=coord.outputs['Object']
    stretch=node('Mapping',-1860,460)
    stretch.inputs['Scale'].default_value=(.78,1.1,2.92)
    stretch.inputs['Rotation'].default_value=(.64,.91,.41)
    link(pos,stretch.inputs['Vector'])
    # Pale cloudy layers, thread veins and bands of cooler inclusions.
    strata=noise(stretch.outputs[0],3.45,5.52,.25,-1580,450)
    glow=(.78,.754,.723)
    body=ramp(strata,[(.18,(.486,.461,.422)),(.36,(.704,.665,.612)),
                      (.407,(.597,.574,.553)),(.413,(.321,.316,.312)),
                      (.419,(.617,.601,.557)),(.49,glow),
                      (.596,(.682,.68,.668)),(.627,(.469,.458,.446)),
                      (.632,(.246,.244,.242)),(.64,(.617,.604,.583)),(.79,glow)],-1300,516)
    grime=node('SeparateXYZ',-1600,30)
    link(pos,grime.inputs[0])
    dust=noise(pos,17,5.,.14,-1580,-170)
    height=node('Math',-1280,33)
    height.operation='MULTIPLY_ADD'
    link(dust,height.inputs[0])
    height.inputs[1].default_value=.26
    link(grime.outputs['Z'],height.inputs[2])
    wash=ramp(height.outputs[0],[(0,(.18,.15,.124)),(.185,(.477,.401,.33)),
                                (.24,(.708,.637,.564)),(.39,(1,1,1))],-1030,27)
    stain=mix(body,wash,.86,-694,426)
    # Darken the sheltered cuts. Wear and polish change at the grain scale.
    ao=node('AmbientOcclusion',-930,-250)
    ao.samples=3
    ao.inputs['Distance'].default_value=.043
    ol=ramp(ao.outputs['AO'],[(0,(.218,.158,.13)),(.39,(.648,.595,.551)),(1,(1,1,1))],-646,-150)
    finish=mix(stain,ol,.89,-364,321)
    grit=noise(pos,188.,2.6,.28,-1510,-643)
    mineral=ramp(dust,[(.27,(.88,.874,.82)),(.58,(1,1,1))],-652,766)
    finish=mix(finish,mineral,.86,-287,682)
    gloss=ramp(grit,[(.22,(.285,)*3),(.74,(.614,)*3)],-924,-539)
    def bump(h,d,st,x,y):
        a=node('Bump',x,y)
        link(h,a.inputs['Height'])
        a.inputs['Strength'].default_value=st
        a.inputs['Distance'].default_value=d
        return a
    grain=bump(grit,.00088,.39,-678,-566)
    normal=grain.outputs['Normal']
    if wing:
        curve=node('Attribute',-1470,-1110)
        curve.attribute_name='Chisel phase'
        wave=node('Math',-1170,-1110)
        wave.operation='SINE'
        link(curve.outputs['Fac'],wave.inputs[0])
        ridges=bump(wave.outputs[0],.00076,.35,-391,-748)
        link(normal,ridges.inputs['Normal'])
        normal=ridges.outputs['Normal']
    link(normal,p.inputs['Normal'])
    link(gloss,p.inputs['Roughness'])
    link(finish,p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=.08
    p.inputs['Subsurface Scale'].default_value=.003
    return m


def _relief(ob,index):
    if 'Chisel phase' in ob.data.attributes:
        p=_xyz(ob)
        # Model the raised central quill in the same section as the barbs.
        q=p.reshape(-1,20,3)
        shaft=q[:,7]-q[:,17]
        q[:,7]+=shaft*.091
        for j in (5,9):
            q[:,j]-=shaft*.028
        _replace(ob,p)
        return
    if ob.name.startswith(('Rolled waves','Temple wave')):
        p=_xyz(ob)
        q=p.reshape(-1,48,3)
        core=q.mean(axis=1,keepdims=True)
        s=np.linspace(0.,1.,len(q))[:,None]
        a=np.arange(48)[None,:]*(2*pi/48.)
        t=a+.19*sin(s*9+index)+.134*cos(2*a+5*s)-s*.48
        groove=.024*cos(4*t)-.076*_bell(1+cos(7*t),.44)-.052*_bell(1-sin(11*t+3*s),.46)
        q+=(q-core)*groove[:,:,None]
        md=ob.modifiers.new('Burnish','SUBSURF')
        md.levels=md.render_levels=1
        _replace(ob,p)
    if ob.name.startswith(('Falling pleats','Gathered tunic','Draped overfold','Folded neckline',
                           'Wrapped sash','Gathered sleeve','Mantle cascade')):
        p=_xyz(ob)
        x,y,z=p.T
        # Shallow secondary tension lines run across the broad concave folds.
        t=x+.31*y+.012*sin(y*17+z*6)+.012*cos(z*10+2*y)
        if ob.name.startswith(('Folded neckline','Wrapped sash','Gathered sleeve')):
            t=z+.19*x-.013*cos(x*24)
        f=117*t+.81*sin(42*x+5*y-18*z)
        d=.0018*(.56*cos(f)+.24*sin(2*f+.36)+.19*cos(f*2.42+z*9))
        d*=_smooth(z/.062)*(.62+.38*sin(9*x-23*y+11*z))
        normals=np.empty(p.shape,'f')
        ob.data.vertices.foreach_get('normal',normals.ravel())
        _replace(ob,p+normals*d[:,None])


def refine(col,root):
    face=next(ob for ob in col.objects if ob.name.startswith('Visage'))
    stone=_marble(root)
    feathers=_marble(root,True)
    for i,ob in enumerate(list(col.objects)):
        if ob.type!='MESH' or ob.name.startswith('Ink |'):
            continue
        if ob.data.users>1:
            ob.data=ob.data.copy()
        if ob.active_material and ob.active_material.name.startswith(('Carrara','Benediction')):
            ob.data.materials[ob.active_material_index]=feathers if 'Chisel phase' in ob.data.attributes else stone
        _relief(ob,i)
    _face(col,face,stone)
    return col,root
