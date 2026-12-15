"""Hand-finished leather, garment relief and fittings for the executioner."""
from math import tau, pi

import numpy as np
from mathutils import Vector


def _bell(distance, scale):
    return np.exp(-(distance/scale)**2)


def _fade(value):
    t = np.clip(value,0,1)
    return t*t*(3-2*t)


def finish_hide(mat):
    """Supple hide, short fibres, a broken grain and abrasion on the high spots."""
    layer=_Layer(mat)
    apron="dried blood" in mat.name
    glove="Blackened glove" in mat.name
    # Two scales of weathering keep the raised areas chalkier and the low
    # spots in the creases oilier. Noise coordinates stay in local metres.
    broad=layer.noise(-322,-786,"Crease distribution",12.3,5.,.49)
    fine=layer.noise(-326,-1146,"Broken grain",117.,4.6,.31)
    dry=layer.remap(broad,8,-708,"Dry and cracked",.47,.652,.026,.49)
    streak=layer.node("VectorMath",-571,-1789,"Alignment along the hide")
    streak.operation='MULTIPLY'
    layer.link(layer.coord,streak.inputs[0])
    streak.inputs[1].default_value=(.694,.83,2.45 if glove else 1.65)
    ribbon=layer.noise(-331,-1540,"Creased areas",48.,3.4,.64,streak.outputs[0])
    split=layer.remap(ribbon,23,-1117,"Fine folds",.55,.696)
    dark=layer.remap(fine,13,-1535,"Dark leather grain",.29,.53,.67,0.)
    layer.color=layer.mix(layer.color,(.38,.29,.246,1.),dark,117,443,"Dark grain",'MULTIPLY')
    layer.color=layer.mix(layer.color,(.46,.306,.17,1.),split,355,478,"Darken creases",'MULTIPLY')
    scuff=layer.remap(fine,166,89,"Light fibres",.555,.731,0.,.95)
    exposed=layer.mix(scuff,dry,1.,402,96,"Worn flecks",'MULTIPLY')
    raised=(.236,.132,.074,1.) if apron else (.152,.084,.043,1.)
    layer.color=layer.mix(layer.color,raised,exposed,657,562,"Worn leather")
    # Cellular pebbling below the scale of the crease patterns.
    cell=layer.node("TexVoronoi",124,-2041,"Tanned pebble")
    cell.feature='DISTANCE_TO_EDGE'
    cell.inputs['Scale'].default_value=296 if not glove else 461
    layer.link(layer.coord,cell.inputs['Vector'])
    pebbles=layer.remap(cell.outputs['Distance'],419,-1912,"Pitted edges",.014,.132)
    layer.displace(pebbles,401,-682,"Raised grain",.00051,.51)
    layer.displace(split,712,-489,"Stress lines",.00127 if apron else .00069,.52,True)
    layer.displace(exposed,904,-282,"Lifted fibres",.00069,.48)
    local_rough=layer.remap(broad,548,-1322,"Burnished hide",.315,.645,.371,.791)
    layer.rough=layer.mix(layer.rough,local_rough,.54,917,64,"Uneven sheen")
    layer.apply()


def _drape(points):
    # Apply the same smooth field to the skirt, seam bindings, small repair and
    # stitches, so each detail stays against the bent hide on both sides.
    x,y,z=points.T
    a=np.arctan2(x,-y)
    fall=_fade((1.058-z)/.155)*_fade((.313-abs(x))/.07)
    radius = np.zeros_like(x)
    # The heavy apron has held the impression of a bent hip just below the belt.
    for turn,along,height,span,depth in [
            (.32,-.119,.833,.144,.010),(.52,.148,.886,.134,-.0115),
            (-.19,.127,.653,.123,.009),(-.29,-.155,.726,.122,.009),
            (.36,-.086,.541,.136,-.006)]:
        tangent = x-along
        d = z-height-turn*tangent-.025*np.sin(tangent*11.+height*4.)
        radius += depth*_bell(tangent,span)*(_bell(d,.029)-.52*_bell(d-.031,.018))
    radius += .0058*np.cos(15*a+6*z+.73*np.sin(27*z+6*a))*_fade((z-.75)/.24)
    # Vertical tension from the waist alternates with diagonal crumpling from wear.
    ripple = (.0027*np.sin(29*a+12*z+.53*np.sin(z*36+4*a))+
              .00197*np.sin(34*a-48*z+1.4*np.cos(6*a+17*z)))
    radius += ripple
    radius *= fall
    bib=_fade((z-1.116)/.074)*_fade((1.443-z)/.124)
    fold=z+np.sin(x*13.)*.015-.242*x
    radius+=bib*(.00255*np.sin(64*fold)+.00173*np.cos(105*fold+7*x)+ripple*.56)
    x+=radius*np.sin(a)
    y-=radius*np.cos(a)
    z+=.004*fall*np.sin(13*a+3*z)+.003*fall*np.cos(27*a-2*z)
    return points


def _press_hide(ob):
    if ob.type=='MESH':
        v=ob.data.vertices
        points=np.empty((len(v),3),'f')
        v.foreach_get('co',points.ravel())
        _drape(points)
        v.foreach_set('co',points.ravel())
        ob.data.update()
    elif ob.type=='CURVE':
        control=[p for s in ob.data.splines for p in s.points]
        points=np.array([p.co[:3] for p in control])
        if len(points):
            for p,xyz in zip(control,_drape(points)):
                p.co=(*xyz,1.)


def _glove_wear(ob):
    # Pull the glove leather into shallow folds where each finger bends.
    me=ob.data
    p=np.empty((len(me.vertices),3),'f')
    normals=np.empty_like(p)
    me.vertices.foreach_get('co',p.ravel())
    me.vertices.foreach_get('normal',normals.ravel())
    # The hand is a cloth-lined glove rather than bare fingers. Smooth out
    # fingernail ridges, then loft the pads and fingertips by a few millimetres.
    edges=np.empty((len(me.edges),2),'i')
    me.edges.foreach_get("vertices",edges.ravel())
    a,b=np.vstack((edges,edges[:,::-1])).T
    count=np.bincount(a,minlength=len(p)).clip(min=1)
    for k in range(4):
        mean=np.array([np.bincount(a,weights=p[b,j],minlength=len(p))/count for j in range(3)]).T
        tips=1-.97*_fade((p[:,2]-.777)/.038)
        p+=.33*(mean-p)*tips[:,None]
    p+=normals*(.0023*tips[:,None])
    x,y,z=p.T
    h=z+.016*np.sin(29*x+17*y)
    d=.0015*np.cos(282*h+1.83*np.sin(113*x+53*y))*_bell(z-.802,.077)
    d-=.0026*_bell(h-.798,.005)+.0011*_bell(h-.826,.004)
    d+=.002*_bell(h-.808,.008)
    p+=normals*d[:,None]
    me.vertices.foreach_set('co',p.ravel())
    me.update()


class _Layer:
    """Append a local, editable family of nodes to a material."""
    def __init__(self,mat):
        self.nodes=mat.node_tree.nodes
        self.link=mat.node_tree.links.new
        self.shader=self.nodes.get('Principled BSDF')
        self.x=self.shader.location.x
        for node in self.nodes:
            if node.type in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED'):
                node.location.x+=1260
        ports=self.shader.inputs
        self.color=ports['Base Color'].links[0].from_socket
        self.normal=ports['Normal'].links[0].from_socket
        self.rough=ports['Roughness'].links[0].from_socket
        self.coord=self.node('TexCoord',-570,-1350,'Metres').outputs['Object']

    def node(self,kind,x,y,label):
        n = self.nodes.new("ShaderNode"+kind)
        n.location=(self.x+x,y)
        n.label=label
        return n

    def connect(self,output,socket):
        if isinstance(output,(tuple,float,int)):
            socket.default_value=output
        else:
            self.link(output,socket)

    def noise(self,x,y,label,scale,detail,distortion=0.,vector=None):
        tex=self.node("TexNoise",x,y,label)
        tex.inputs["Scale"].default_value=scale
        tex.inputs["Detail"].default_value=detail
        tex.inputs["Roughness"].default_value=.634
        tex.inputs["Distortion"].default_value=distortion
        self.connect(self.coord if vector is None else vector,tex.inputs["Vector"])
        return tex.outputs[0]

    def remap(self,output,x,y,label,low,high,a=0.,b=1.):
        n=self.node("MapRange",x,y,label)
        for i,v in enumerate((output,low,high,a,b)):
            self.connect(v,n.inputs[i])
        return n.outputs[0]

    def mix(self,a,b,t,x,y,label,mode='MIX'):
        n=self.node("MixRGB",x,y,label)
        n.blend_type=mode
        for i,v in enumerate((t,a,b)):
            self.connect(v,n.inputs[i])
        return n.outputs[0]

    def displace(self,value,x,y,label,height,strength,invert=False):
        n=self.node('Bump',x,y,label)
        n.inputs['Distance'].default_value=height
        n.inputs['Strength'].default_value=strength
        n.invert=invert
        self.link(self.normal,n.inputs['Normal'])
        self.link(value,n.inputs['Height'])
        self.normal=n.outputs[0]

    def apply(self):
        self.link(self.color,self.shader.inputs["Base Color"])
        self.link(self.normal,self.shader.inputs["Normal"])
        self.link(self.rough,self.shader.inputs["Roughness"])


def _drape_chain(items):
    """Refit the hip chain after the skirt has settled under the girdle."""
    from mathutils.bvhtree import BVHTree
    skirt=next(ob for ob in items if ob.name.startswith('HM | Apron | split skirt'))
    links=sorted((ob for ob in items if ob.name.startswith("HM | Girdle chain")),key=lambda o:o.name)
    tree=BVHTree.FromPolygons([v.co for v in skirt.data.vertices],
                               [p.vertices[:] for p in skirt.data.polygons])
    # A smooth supporting arc follows the outside of the folds. Keep enough
    # clearance for the links that twist perpendicular to the cloth.
    ts=np.linspace(0,1,81)
    a=-.757-1.07*ts
    normal=np.c_[np.sin(a),-np.cos(a),np.zeros_like(a)]
    z=.999-.151*np.sin(np.pi*ts)+.05*ts
    clearance = []
    for d,h in zip(normal,z):
        hit=tree.ray_cast(Vector(.56*d)+Vector((0,0,h)),Vector(-d))[0]
        clearance.append(0. if hit is None else np.linalg.norm(hit.xy)+.025)
    width=np.maximum(.262+.045*np.sin(np.pi*ts),clearance)
    width=np.convolve(np.pad(width,6,mode='edge'),np.ones(13)/13,'valid')
    width[0]=.259
    width[-1]=.274
    samples=normal*width[:,None]
    samples[:,2]=z
    along=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(samples,axis=0),axis=1))]
    distances=np.linspace(0,along[-1],len(links))
    points=np.array([np.interp(distances,along,q) for q in samples.T]).T
    for i,(point,ob) in enumerate(zip(points,links)):
        axis=Vector(points[min(i+1,len(links)-1)]-points[max(i-1,0)]).normalized()
        radial=Vector((point[0],point[1],0)).normalized()
        cross=axis.cross(radial).normalized()
        angle=.26+.163*np.sin(.64*i)+pi*.5*(i%2)
        side=cross*np.cos(angle)+axis.cross(cross)*np.sin(angle)
        spline=ob.data.splines[0]
        for j,v in enumerate(spline.points):
            t=j*tau/len(spline.points)
            loc=Vector(point)+axis*(.0215*np.cos(t))+side*(.0121*np.sin(t))
            v.co=(*loc,1.)
    # Pull the ring forward just enough to clear the leather and the first link.
    first=next(ob for ob in items if ob.name.startswith("HM | Suspension ring"))
    for v in first.data.splines[0].points:
        v.co.x-=.006
        v.co.y-=.012
    # A second keeper at the hip, sized to sit through the final link.
    rear=first.copy()
    rear.data=first.data.copy()
    rear.name='HM | Hip keeper'
    first.users_collection[0].objects.link(rear)
    points=rear.data.splines[0].points
    normal=Vector((np.sin(a[-1]),-np.cos(a[-1]),0.))
    axis=Vector((-normal.y,normal.x,0.))
    center=Vector((0,0,1.078))+.253*normal
    for j,v in enumerate(points):
        t=tau*j/len(points)
        pos=center+Vector((0,0,.031*np.cos(t)))+axis*(.022*np.sin(t))-normal*(.017*np.cos(t))
        v.co=(*pos,1.)



def refine(coll,root):
    """Finish only the body, leaving any face and hood replacement untouched."""
    items=list(coll.objects)
    seen=set()
    for ob in items:
        if ob.name.startswith(('HM | Apron | ', 'HM | Patch','HM | Leather patch',
                               'HM | Snagged warp','HM | Underarm ', 'HM | Bust seam',
                               'HM | Rolled bib')) and "underskirt" not in ob.name:
            _press_hide(ob)
        if ob.name in ("HM | Gloves | r","HM | Gloves | l"):
            _glove_wear(ob)
        if ob.type!='MESH':
            continue
        mat=ob.active_material
        if mat and mat not in seen and mat.name.startswith(('Headsman | Oiled oxhide',
                'Headsman | Heavy tanned apron','Headsman | Scuffed boots','Headsman | Blackened glove')):
            if 'dried blood' not in mat.name:
                finish_hide(mat)
            seen.add(mat)

        if ob.name.startswith('HM | Covered waist'):
            # Tuck the padded underbelt into the small space between the
            # fastening strap and the apron at its upper edge.
            for v in ob.data.vertices:
                if v.co.z>1.076:
                    v.co.x*=1.034
                    v.co.y*=1.044
                    v.co.z+=.012+.005*v.co.x/.224
            ob.data.update()
    _drape_chain(items)
