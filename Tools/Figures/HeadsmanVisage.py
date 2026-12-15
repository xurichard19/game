"""A fitted human head for the Greywater headsman. All coordinates are metres."""
import bpy as b
import numpy as np
from numpy import sin, cos, pi, exp
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from random import Random
import anatomy

LEVEL = 1.792


def surface(name, color, rough=.54, metal=0, spec=.41):
    m = b.data.materials.new('Headsman | ' + name)
    m.diffuse_color = (*color,1.)
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    return m


def placed(coll, root, data, mat):
    ob=b.data.objects.new('HM | '+data.name,data)
    coll.objects.link(ob)
    ob.parent=root
    data.materials.append(mat)
    return ob


def patch(coll,root,name,q,faces,mat,sub=0):
    me=b.data.meshes.new(name)
    me.from_pydata(q,[],faces)
    me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    ob=placed(coll,root,me,mat)
    if sub:
        mod=ob.modifiers.new('Subdivision','SUBSURF')
        mod.levels=mod.render_levels=sub
    return ob


def strokes(coll,root,name,paths,mat,width,bevel=1,closed=False):
    cu=b.data.curves.new(name,'CURVE')
    cu.dimensions='3D'
    cu.bevel_depth=width
    cu.bevel_resolution=bevel
    cu.use_fill_caps=True
    for path in paths:
        sp=cu.splines.new('POLY')
        sp.points.add(len(path)-1)
        for pt,v in zip(sp.points,path):
            pt.co=(*v[:3],1.)
            if len(v)==4:
                pt.radius=v[3]
        sp.use_cyclic_u=closed
    return placed(coll,root,cu,mat)


def complexion():
    mat=surface('Weathered skin',(.30,.134,.071),.46)
    tree=mat.node_tree
    p=tree.nodes.get('Principled BSDF')
    p.location=(520,60)
    p.inputs['Subsurface Weight'].default_value=.213
    p.inputs['Subsurface Scale'].default_value=.0024
    tree.nodes.get('Material Output').location=(870,60)
    link=tree.links.new
    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    base=node('Attribute',-680,690)
    base.attribute_name='Flushed skin'
    loc=node('TexCoord',-1280,0).outputs['Object']
    def grain(freq,y,detail):
        n=node('TexNoise',-1020,y)
        link(loc,n.inputs[0])
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.71
        return n.outputs[0]
    mottling=grain(85,420,5)
    fleck=grain(375,52,3)
    pores=grain(1330,-314,2)
    ramp=node('ValToRGB',-694,264)
    for e,pos,v in zip(ramp.color_ramp.elements,(.29,.715),((.156,.076,.036,1),(1.27,1.22,1.18,1))):
        e.color=v
        e.position=pos
    link(mottling,ramp.inputs[0])
    mul=node('MixRGB',-332,424)
    mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value=.49
    link(base.outputs[0],mul.inputs[1])
    link(ramp.outputs[0],mul.inputs[2])
    link(mul.outputs[0],p.inputs[0])
    blend=node('MixRGB',-620,-130)
    link(fleck,blend.inputs[1])
    link(pores,blend.inputs[2])
    blend.inputs[0].default_value=.72
    bump=node('Bump',-145,-26)
    bump.inputs['Strength'].default_value=.55
    bump.inputs['Distance'].default_value=.00026
    link(blend.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],p.inputs['Normal'])
    spec=node('MapRange',-25,285)
    spec.inputs[3].default_value=.24
    spec.inputs[4].default_value=.69
    link(fleck,spec.inputs[0])
    link(spec.outputs[0],p.inputs['Roughness'])
    return mat


def sculpt(coll,root):
    v,g=anatomy.form(True)
    joints=[v[np.unique(g['joint-'+side+'-eye'])].mean(axis=0) for side in ('r','l')]
    level=np.mean(joints,axis=0)[2]
    face=np.array(g['body'])
    neutral=anatomy.read()[0]
    keep=(neutral[:,2]>.538)&(abs(neutral[:,0])<.105)
    face=face[keep[face].all(1)]
    ids,idx=np.unique(face,return_inverse=True)
    q=v[ids].copy()
    q[:,2]-=level
    # Work in mm around the joint line. Keep the inner corners and brow
    # ridges together when broadening the cranium and setting the jaw.
    x,y,z=(q*1000).T
    a=abs(x)
    def G(x,w):
        return exp(-(x/w)**2)
    front=np.clip((-y-80)/48,0,1)
    lid=front*G(a-29,13.9)*G(z+3.4,10.7)
    brow=front*G(a-26,22)*G(z-15,10)
    nose=front*G(x,14)*G(z+36,24)
    jaw=G(z+87,31)*G(y+93,65)
    malar=front*G(a-41,17)*G(z+22,18)
    cheek=front*G(a-44,15)*G(z+55,18)
    lip=front*G(a,23)*G(z+71,7)
    tuck=front*G(a-25-.48*(z*-1-59),3.4)*G(z+58,18)
    # A compact, low, knit brow. Slight asymmetric nasal bend and jaw.
    dx=x*(1.122+.092*jaw-.034*G(z-40,28))+2.34*nose-.94*lip
    dy=y*1.044-4.2*brow-2.9*malar+1.7*cheek-2.82*nose+1.68*tuck
    dy+=front*(1.46*G(a-5,1.85)*G(z-23,11)+1.46*G(a-32,12)*G(z+14,2.5))
    # The upper lid retracts under a pinched brow and exposes a narrow
    # crescent of white. Slight asymmetry keeps the two eyes alive.
    dz=z*1.071+lid*((3.64+.008*x)*np.tanh((z+3.4)/1.73)+.91)
    dz+=brow*(.168*a-5.38+.043*x)-.98*nose-.068*x*lip
    dz-=1.33*front*G(a-24,7)*G(z+70,9)
    dy+=front*G(z-37,15)*G(a,34)*.43*sin(.777*z+.005*x*x+.53*sin(x*.26))
    # Move the nape into the body's neck volume, preserving the chin.
    dy-=np.clip((-z-87)/60,0,1)*12*(1-front)
    collar=np.clip(((1.664-LEVEL)*1000-dz)/38,0.,1.)
    collar=collar*collar*(3-2*collar)
    dx*=1-.42*collar
    dy+=(-46.-dy)*.40*collar
    new=np.column_stack((dx,dy,dz))*.001+(0,0,LEVEL)
    ob=patch(coll,root,'Visage | fitted HM08',new.tolist(),idx.reshape(face.shape).tolist(),complexion(),2)
    albedo=np.full((len(ids),4),[.321,.147,.086,1.])
    def tint(col,weight):
        t=np.clip(weight,0,1).reshape(-1,1)
        albedo[:,:3]+=(np.array(col)-albedo[:,:3])*t
    tint((.182,.072,.044),.46*G(y+68,55))
    tint((.342,.085,.054),.67*nose+.26*malar)
    tint((.125,.044,.037),front*G(a-29,20)*G(z+3,14))
    tint((.061,.026,.019),.9*front*G(a-32,20)*G(z-12,4.8))
    tint((.207,.048,.039),lip+.46*tuck)
    tint((.018,.008,.004),front*G(z+71,1.2)*G(a,19))
    tint((.078,.043,.029),.56*front*G(z+100,42)*(1-lip))
    tint((.194,.138,.098),np.clip((z-53)*.017,0,.81))
    arr=ob.data.color_attributes.new(name='Flushed skin',type='FLOAT_COLOR',domain='POINT')
    arr.data.foreach_set('color',albedo.astype('f').ravel())
    # A very fine irregularity breaks up the clean subdivided skin surface.
    relief=b.data.textures.new('Facial pores','CLOUDS')
    relief.noise_scale=.003
    relief.noise_depth=1
    mod=ob.modifiers.new('Pitted skin','DISPLACE')
    mod.texture=relief
    mod.strength=.000395
    eyes=[Vector((p[0]*1.122,p[1]*1.044-.0012,LEVEL-.00318)) for p in joints]
    return ob,eyes


def gaze(coll,root,eyes):
    milk=surface('Sclera',(.248,.181,.137),.31,spec=.4)
    color=milk.node_tree.nodes.new('ShaderNodeAttribute')
    color.attribute_name='Wet sclera'
    color.location=(-290,230)
    milk.node_tree.links.new(color.outputs[0],milk.node_tree.nodes['Principled BSDF'].inputs[0])
    black=surface('Pupil',(.0014,.00078,.00041),.24,spec=.15)
    brown=surface('Hazel',(.068,.037,.016),.24)
    edge=surface('Limbal ring',(.014,.009,.005),.31)
    sheen=surface('Moisture',(.852,.889,.865),.12)
    bs=sheen.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(.87,.91,.98,1)
    bs.inputs['Emission Strength'].default_value=1.84
    capillary=surface('Bloodshot sclera',(.207,.054,.032),.421,spec=.24)
    gold=surface('Iris filaments',(.168,.127,.064),.35)
    def ellipsoid(name,center,r,mat,n=40):
        a=np.linspace(0,2*pi,n,endpoint=False)[None,:]
        t=np.linspace(-pi*.498,pi*.498,n//2+1)[:,None]
        x,y,z=np.broadcast_arrays(cos(t)*sin(a),-cos(t)*cos(a),sin(t))
        pt=np.stack((x,y,z),axis=-1).reshape((-1,3))*r+tuple(center)
        i=np.arange(n*n//2)
        j=i-i%n+(i+1)%n
        fs=np.column_stack((i,j,j+n,i+n)).tolist()
        fs.extend([list(reversed(range(n))),list(range(len(pt)-n,len(pt)))])
        return patch(coll,root,name,pt.tolist(),fs,mat)
    rng=Random(3221)
    for i,center in enumerate(eyes):
        s=2*i-1
        side='R' if s==-1 else 'L'
        orb=ellipsoid('Eye '+side+' | globe',center,(.01638,.01576,.01637),milk,68)
        orb['Eye centre (m)']=tuple(center)
        attr=orb.data.color_attributes.new(name='Wet sclera',type='FLOAT_COLOR',domain='POINT')
        for i,pt in enumerate(orb.data.vertices):
            x,y,z=pt.co-center
            warm=exp(-(x/.0129)**4)*exp(-((z+.00047)/.0071)**4)
            attr.data[i].color=(.174+.298*warm,.037+.322*warm,.028+.306*warm,1.)
        # Tiny vessels emerge from the two canthi and taper out before
        # the iris. Follow the scleral ellipsoid so they stay under the lids.
        vessels=[]
        for j in range(29):
            t=np.linspace(0.,1.,15)
            a=rng.uniform(-.713,.713)+pi*(j%2)
            radius=.0148-t*rng.uniform(.0041,.00794)
            a=a+.026*sin(t*11+j)+.011*cos(t*21+j)+rng.uniform(-.19,.19)*t
            x,z=radius*cos(a),radius*sin(a)
            y=-.01576*np.sqrt(1-(x/.01638)**2-(z/.01637)**2)-.000017
            width=rng.uniform(.44,1.12)*(1.-.97*t)
            vessels.append(np.column_stack((x+center.x,y+center.y,z+center.z,width)))
        strokes(coll,root,'Eye '+side+' | fine veins',vessels,capillary,.000069,0)
        c=center+Vector((-.00032*s,-.01528,.00011))
        ellipsoid('Eye '+side+' | limbus',c,(.00615,.00081,.00615),edge,60)
        c.y-=.00032
        ellipsoid('Eye '+side+' | iris',c,(.00562,.00091,.00562),brown,62)
        paths=[]
        for j in range(123):
            a=2*pi*j/123
            paths.append([(*tuple(c+Vector((r*sin(a),-.000938*(1-(r/.006)**2)**.5,r*cos(a)))),w)
                          for r,w in ((.0028,.2),(.0042,rng.uniform(.3,1.1)),(rng.uniform(.0048,.00582),.06))])
        strokes(coll,root,'Eye '+side+' | amber flecks',paths,gold,.000065,0)
        ellipsoid('Eye '+side+' | pupil',c+Vector((0,-.00077,0)),(.00255,.00032,.00255),black,54)
        for dim,pos in ((.00058,(-.00184,-.00123,.00213)),(.00020,(.00246,-.0011,.00155))):
            ellipsoid('Eye '+side+' | catchlight',c+Vector(pos),dim,sheen,14)

def whiskers(coll,root,bvh):
    # Groom directly on the displaced, smoothed face. A clipped beard is
    # kept short enough to sit beneath the sackcloth and doubled chin seam.
    rng=Random(7712)
    rand=rng.uniform
    brown=surface('Stubble | jet',(.014,.006,.003),.64)
    umber=surface('Stubble | burnt umber',(.036,.015,.007),.62)
    grey=surface('Stubble | iron',(.114,.093,.066),.63)
    paths=[[],[],[]]
    for side in (-1,1):
        hairs=[]
        for j in range(385):
            t=rand(0,1)
            x=side*(.009+.048*t)
            z=LEVEL+.008+.012*t+.004*sin(pi*t)+rand(-.0044,.0044)*(.96-.46*t)
            p,n,_,_=bvh.ray_cast(Vector((x,-.31,z)),Vector((0,1,0)),.215)
            if p is None:continue
            t1=rand(.7,1.2)
            d=Vector((side*(.003+.0048*t),.0043*t*t,.005-.009*t+rand(-.0016,.002)))*t1
            hairs.append([(*tuple(p-n*.00035),1.),(*tuple(p+n*.001+d*.39),.94),(*tuple(p+n*.0007+d),.08)])
        strokes(coll,root,'Brows | rough',hairs,brown,.000139)
        lashes=[]
        for upper in (-1,1):
            for k in range(87):
                u=rand(-.93,.956)
                x=side*(.0329+u*.0133)
                for j in range(68):
                    z=LEVEL-.0036+j*upper*.00016
                    p,n,_,_=bvh.ray_cast(Vector((x,-.27,z)),Vector((0,1,0)),.132)
                    if p is not None:
                        d=Vector((side*(.0007+.0012*u),-rand(.0015,.0038),upper*rand(.00068,.0021)))
                        if upper<0:d*=.48
                        lashes.append([(*tuple(p+n*.00008),1.),(*tuple(p+d*.57+Vector((0,0,-upper*.00058))),.81),(*tuple(p+d),.035)])
                        break
        strokes(coll,root,'Lashes',lashes,brown,.000089,1)
    for i in range(32000):
        a=rand(-1.37,1.37)
        z=rand(-.121,.111)
        co,si=cos(a),sin(a)
        n=Vector((si,-co,0))
        origin=Vector((0,-.045,LEVEL+z))+n*.241
        p,n,_,_=bvh.ray_cast(origin,-n,.22)
        if p is None or abs(n.z)>.95:continue
        x=abs(p.x)
        t=rand(0,1)
        beard=z<(-.093+.052*min(1.,x/.065)+.019*min(1.,x/.072)**6+.003*sin(p.x*180))
        moustache=-.068+.004*cos(x*60)<z<-.052-.011*x/.032 and x<.033
        if not beard and not moustache:continue
        if z<-.115 and x>.06:continue
        l=rand(.0013,.0059) if beard else rand(.0025,.006)
        down=Vector((rand(-.22,.22),rand(-.13,.13),-1.))
        end=p+(down+.43*n)*l
        paths[0 if t<.66 else (1 if t<.956 else 2)].append(
            [(*tuple(p-.00019*n),1.),(*tuple(p+(.39*n+down*.4)*l),.8),(*tuple(end),.065)])
    for line,mat in zip(paths,(brown,umber,grey)):
        strokes(coll,root,'Clipped beard',line,mat,.000115,0)


def build(coll,root):
    bare=b.data.collections.new('Head | man beneath the hood')
    coll.children.link(bare)
    head,eyes=sculpt(bare,root)
    gaze(bare,root,eyes)
    b.context.view_layer.update()
    graph=b.context.evaluated_depsgraph_get()
    bvh=BVHTree.FromObject(head,graph)
    whiskers(bare,root,bvh)
    root['Pupil spacing (mm)']=round(1000*(eyes[1].x-eyes[0].x),2)
    return bvh,eyes
