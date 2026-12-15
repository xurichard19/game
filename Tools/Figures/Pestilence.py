"""The plague physician of Greywater Vale. Dimensions are in metres.

The figure is built in a single collection. Individual pieces pivot at the
neck, wrists, boot heels, mask lenses and belt fittings for editing in Blender.
"""
import bpy as b
import numpy as np
from numpy import cos, sin, exp, pi
import anatomy

TAU = 2 * pi


def unit(v):
    return v/np.linalg.norm(v)


def hand_frame(fingers,palm,s):
    thumb=unit(np.cross(palm,fingers))*s
    return np.stack((thumb,fingers,np.cross(fingers,thumb)*s),axis=1)


def arc(n):
    return np.arange(n) * (TAU / n)


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def falloff(x, radius=1):
    return exp(-(x / radius)**2)


def ease(u):
    u = np.clip(u, 0., 1.)
    return u*u*(3.-2.*u)


def interpolate(knots, t):
    k = np.array(knots, dtype=float)
    u, v = k[:, 0], k[:, 1:]
    m = np.gradient(v, u, axis=0)
    i = np.clip(np.searchsorted(u, t)-1, 0, len(k)-2)
    span = (u[i+1]-u[i])[..., None]
    y = (t-u[i])[..., None] / span
    x = 1.-y
    p = x*x*((1.+2*y)*v[i] + y*span*m[i]) + y*y*((1.+2*x)*v[i+1] - x*span*m[i+1])
    return np.moveaxis(p, -1, 0)


def surface(name, color, rough=.56, metal=0., scale=26., pores=470., contrast=.55,
            depth=.00042, patina=None, sheen=0., earth=False, worn=None):
    mat = b.data.materials.new('MD | '+name)
    mat.diffuse_color = (*color, 1.)
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    bs.location = 650, 90
    nodes.get('Material Output').location = 990, 70
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Sheen Weight'].default_value = sheen

    def node(t, x, y):
        n = nodes.new('ShaderNode'+t)
        n.location = x, y
        return n

    def math(op, a, c, x, y):
        n = node('Math', x, y)
        n.operation = op
        link(a, n.inputs[0])
        if isinstance(c, float):
            n.inputs[1].default_value = c
        else:
            link(c, n.inputs[1])
        return n.outputs[0]

    pos = node('TexCoord', -1370, 60).outputs['Object']

    def noise(freq, y, detail):
        n = node('TexNoise', -1090, y)
        link(pos, n.inputs['Vector'])
        n.inputs['Scale'].default_value = freq
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .68
        return n.outputs[0]

    dye, fibre = noise(scale, 95, 6), noise(pores, -280, 3)
    ramp = node('ValToRGB', -740, 115)
    link(dye, ramp.inputs['Fac'])
    lo, hi = ramp.color_ramp.elements
    lo.position = .315
    lo.color = (*(patina if patina else [v*(1.-contrast) for v in color]), 1.)
    hi.position = .718
    hi.color = (*(min(1., v*(1.+contrast)) for v in color), 1.)
    mid = ramp.color_ramp.elements.new(.49)
    mid.color = (*color, 1.)
    base_color = ramp.outputs[0]
    if earth:
        # Rain drives a broken tide of peat up the fluted hem.
        z = node('SeparateXYZ', -1070, 680)
        link(pos, z.inputs[0])
        dirt = noise(9., 414, 5)
        salt = math('MULTIPLY', z.outputs['Z'], .77, -780, 710)
        edge = math('SUBTRACT', dirt, salt, -555, 660)
        fade = node('ValToRGB', -330, 660)
        fade.color_ramp.elements[0].position = .13
        fade.color_ramp.elements[1].position = .425
        link(edge, fade.inputs[0])
        mix = node('MixRGB', 85, 520)
        link(fade.outputs['Color'], mix.inputs[0])
        link(base_color, mix.inputs[1])
        mix.inputs[2].default_value = (.023,.017,.013,1.)
        base_color = mix.outputs[0]
    if worn:
        # Large damp patches and pale flecks where repeated handling has
        # worn through the surface finish. Follow the original material.
        dust = noise(117., -684, 3)
        dry = math('MULTIPLY_ADD', dye, .64, -830, -860)
        link(dust, dry.node.inputs[2])
        flecks = node('ValToRGB', -540, -815)
        flecks.color_ramp.elements[0].position = .861
        flecks.color_ramp.elements[1].position = .986
        link(dry, flecks.inputs[0])
        abrasion = node('MixRGB', 395, 444)
        link(flecks.outputs[0], abrasion.inputs[0])
        link(base_color, abrasion.inputs[1])
        abrasion.inputs[2].default_value = (*worn,1.)
        base_color = abrasion.outputs[0]
    link(base_color, bs.inputs['Base Color'])
    roughness = math('MULTIPLY_ADD', dye, .37, 90, -76)
    roughness.node.inputs[2].default_value = rough-.185
    link(roughness, bs.inputs['Roughness'])
    bump = node('Bump', 295, -380)
    bump.inputs['Distance'].default_value = depth
    bump.inputs['Strength'].default_value = .32
    link(fibre, bump.inputs['Height'])
    link(bump.outputs[0], bs.inputs['Normal'])
    return mat


class Physician:
    def __init__(self):
        self.rng = np.random.default_rng(179321)
        self.anatomy = anatomy.form(True)
        self.col = b.data.collections.new('The Physician')
        b.context.scene.collection.children.link(self.col)
        self.root = self.pivot('The Physician', None)
        self.loom = surface('Soot black broadcloth', (.0051,.0056,.0061), .84, scale=16., pores=934., sheen=.015, earth=True, contrast=.42, worn=(.009,.009,.008))
        self.cape = surface('Black boiled wool', (.0044,.0045,.0049), .79, scale=14., pores=812., sheen=.019, contrast=.54, worn=(.008,.008,.007))
        self.lining = surface('Black serge', (.003,.0038,.0043), .83, scale=60., sheen=.015)
        self.edge = surface('Black braid', (.009,.009,.007), .62, scale=94., sheen=.021)
        self.hatband = surface('Tarred edge', (.014,.009,.007), .39, depth=.00075, worn=(.072,.039,.018))
        self.calf = surface('Cordovan', (.023,.014,.009), .49, scale=38., pores=523., contrast=.61, worn=(.043,.026,.015))
        self.leather = surface('Black bridle leather', (.009,.007,.006), .49, scale=25., pores=390., contrast=.47, worn=(.016,.012,.008))
        self.boot_hide = surface('Oiled boot leather', (.009,.007,.006), .57, scale=35., pores=490., contrast=.63, worn=(.034,.025,.018))
        self.sole = surface('Stacked hide', (.012,.009,.007), .64, scale=62., pores=324., contrast=.74, worn=(.046,.031,.017),depth=.0014)
        self.kid = surface('Black nappa', (.006,.005,.0045), .461, scale=52., pores=959., worn=(.012,.011,.009), depth=.00062)
        self.ebony = surface('Ebonised pearwood', (.008,.007,.006), .229, scale=31., pores=645., depth=.00008)
        bs=self.ebony.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Coat Weight'].default_value=.78
        bs.inputs['Coat Roughness'].default_value=.138
        self.sewing = surface('Waxed black silk', (.027,.024,.023), .55, scale=121.)
        self.thread = surface('Pale waxed linen', (.277,.176,.08), .56, scale=175.)
        self.pitch = surface('Pitch', (.003,.0016,.001), .71)
        self.gilt = surface('Worn bell brass', (.31,.158,.048), .34,.79, scale=52., contrast=.59,
                            depth=.0002, patina=(.039,.081,.065))
        self.trim = surface('Raised edges', (.53,.301,.098), .31,.83, scale=80., depth=.00011)
        self.tin = surface('Tarnished pewter', (.117,.102,.086), .39,.81, scale=54.)
        self.silver = surface('Antique silver', (.345,.336,.307), .33,.87, scale=63., depth=.000107)
        self.fibre = surface('Wool nap',(.021,.019,.018),.82,sheen=.087)
        for m in (self.loom,self.cape,self.lining,self.edge):
            bs=m.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Specular IOR Level'].default_value=.135
            bs.inputs['Sheen Weight'].default_value=.024
            if m in (self.cape,self.loom):
                nodes=m.node_tree.nodes
                link=m.node_tree.links.new
                broken=nodes.new('ShaderNodeTexNoise')
                broken.location=-294,1029
                broken.inputs['Scale'].default_value=624.
                broken.inputs['Detail'].default_value=2.
                link(nodes.get('Texture Coordinate').outputs['Object'],broken.inputs[0])
                fleece=nodes.new('ShaderNodeValToRGB')
                fleece.location=0,965
                link(broken.outputs[0],fleece.inputs[0])
                fleece.color_ramp.elements[0].position=.41
                fleece.color_ramp.elements[0].color=(.41,.41,.41,1.)
                fleece.color_ramp.elements[1].position=.642
                fleece.color_ramp.elements[1].color=(1.8,1.8,1.8,1.)
                dyed=nodes.new('ShaderNodeMixRGB')
                dyed.location=390,868
                dyed.blend_type='MULTIPLY'
                dyed.inputs[0].default_value=.87
                link(bs.inputs['Base Color'].links[0].from_socket,dyed.inputs[1])
                link(fleece.outputs[0],dyed.inputs[2])
                link(dyed.outputs[0],bs.inputs['Base Color'])
        self.rim = surface('Smoked rawhide', (.119,.061,.026), .48, scale=72.)
        self.bottle = surface('Bottle green', (.003,.017,.014), .22,.12, scale=72., depth=.00002)
        self.amber = surface('Honeyed glass', (.053,.016,.004), .23,.22, scale=40., depth=.00002)
        for item in [self.bottle,self.amber]:
            bs = item.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Coat Weight'].default_value = .74
            bs.inputs['Transmission Weight'].default_value = .42

    def pivot(self, name, parent=None, at=(0,0,0), angles=(0,0,0)):
        ob = b.data.objects.new('MD | '+name, None)
        self.col.objects.link(ob)
        ob.empty_display_size = .035
        ob.empty_display_type = 'PLAIN_AXES'
        ob.parent = parent if parent else getattr(self, 'root', None)
        ob.location = at
        ob.rotation_euler = angles
        return ob

    def item(self, name, data, mat, parent):
        ob = b.data.objects.new('MD | '+name, data)
        self.col.objects.link(ob)
        ob.parent = parent or self.root
        data.materials.append(mat)
        return ob

    def panel(self, name, q, mat, parent=None, loop=True, caps=False, thickness=0., flip=False):
        q = np.array(q)
        if flip:
            q = q[:,::-1]
        levels, count, _ = q.shape
        assert np.isfinite(q).all(), name
        n = count if loop else count-1
        j, i = np.divmod(np.arange(n*(levels-1)), n)
        k = j*count+i
        m = j*count+(i+1)%count
        f = np.stack((k,m,m+count,k+count), axis=1).tolist()
        if caps:
            f += [list(range(count-1,-1,-1)), list(range(count*(levels-1), count*levels))]
        data = b.data.meshes.new(name)
        data.from_pydata(q.reshape(-1,3).tolist(), [], f)
        data.update()
        u0,u1 = i/n,(i+1)/n
        v0,v1 = j/(levels-1),(j+1)/(levels-1)
        uv = np.stack((u0,v0,u1,v0,u1,v1,u0,v1),axis=1).reshape(-1)
        if caps:
            a = arc(count)
            rings = np.stack((.5+.498*sin(a),.5-.498*cos(a)),axis=1)
            uv = np.concatenate((uv,rings[::-1].ravel(),rings.ravel()))
        channels = data.uv_layers.new(name='Cut')
        channels.data.foreach_set('uv',uv.astype(np.float32))
        data.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
        if caps:
            data.polygons[-1].use_smooth = data.polygons[-2].use_smooth = False
        obj = self.item(name, data, mat, parent)
        if thickness:
            mod = obj.modifiers.new('Folded seam', 'SOLIDIFY')
            mod.thickness = thickness
            mod.offset = -1
        return obj

    def cords(self, name, paths, r, mat, parent=None, loop=False, bevel=1):
        data = b.data.curves.new(name,'CURVE')
        data.dimensions = '3D'
        data.bevel_depth = r
        data.bevel_resolution = bevel
        data.use_fill_caps = True
        for path in paths:
            path = np.asarray(path)
            if len(path)<2:
                continue
            s = data.splines.new('POLY')
            s.points.add(len(path)-1)
            s.points.foreach_set('co', np.column_stack((path[:,:3], np.ones(len(path)))).astype('f').ravel())
            if path.shape[1] == 4:
                s.points.foreach_set('radius', np.array(path[:,3],dtype='f'))
            s.use_cyclic_u = loop
        return self.item(name, data, mat, parent)

    def seam(self, name, q, r, mat, parent=None, loop=True):
        return self.cords(name,[q],r,mat,parent,loop)

    def stitches(self, q, mat=None, r=.00062, length=.007, parent=None):
        q = np.array(q)
        s = np.cumsum(np.r_[0.,np.linalg.norm(np.diff(q,axis=0),axis=1)])
        d = np.linspace(0.,s[-1],max(3, int(s[-1]/length)))[:-1]
        xyz = lambda u: np.array([np.interp(u,s,x) for x in q.T]).T
        self.cords('Running stitch', np.stack((xyz(d),xyz(d+.51*length)),axis=1),r,mat or self.thread,parent,bevel=0)

    def loft(self,name,rows,mat,parent=None,n=40,caps=True,thick=0.):
        z,w,d,x,y = np.array(rows).T[:,:,None]
        a = arc(n)[None,:]
        q = xyz(x+w*sin(a), y-d*cos(a), z)
        self.panel(name,q,mat,parent,caps=caps,thickness=thick)
        return q

    def bead(self, name, p, r, mat, parent=None, n=18, tilt=(0,0,0)):
        a = arc(n)[None,:]
        t = np.linspace(-pi/2+.015, pi/2-.015, n//2+2)[:,None]
        q = xyz(cos(t)*sin(a), -cos(t)*cos(a),sin(t))*r
        ob = self.panel(name,q,mat,parent,caps=True)
        ob.location = p
        ob.rotation_euler = tilt
        return ob

    def band(self, name, z, w,d, r,mat,parent=None,x=0.,y=0., n=56):
        a = arc(n)
        self.seam(name, xyz(x+w*sin(a),y-d*cos(a),z), r,mat,parent)

    def path(self, name, centers, radii, mat, parent=None, n=32, folds=0., freq=8, caps=True):
        p = np.array(centers)
        u = np.array([1.,0.,0.])
        rows = []
        ang = arc(n)
        for i,(v,t,rad) in enumerate(zip(p,np.gradient(p,axis=0),radii)):
            t /= np.linalg.norm(t)
            a = np.cross(t,u)
            a /= np.linalg.norm(a)
            u = np.cross(a,t)
            phase = i/(len(p)-1)
            wave = freq*ang+2.*sin(ang*3.-i*.23)+.5*sin(7*ang+phase*1.7)
            size = 1.+folds*(sin(wave)+.32*cos(wave*2)+.84*cos(i*1.25+ang*3.+sin(ang*2+i*.4)))
            rows.append(v+size[:,None]*rad*(sin(ang)[:,None]*u-cos(ang)[:,None]*a))
        self.panel(name,rows,mat,parent,caps=caps)
        return np.array(rows)

    def mask(self):
        import PhysicMask
        return PhysicMask.build(self)

    def clasp(self,parent,loc,w,d,angle=0):
        c=self.pivot('Clasp',parent,loc,(0,0,angle))
        a=arc(40)
        p=lambda u: np.sign(u)*abs(u)**.36
        self.seam('Buckle frame',xyz(w*.5*p(sin(a)),0,d*.5*p(cos(a))),w*.046,self.gilt,c)
        self.seam('Tongue',[(-.5*w,-.002,0),(.1*w,-.005,0),(.19*w,.002,0)],w*.031,self.trim,c,False)


    def nap(self,q,count):
        # The fine felted pile is mostly supplied by the shader. Add
        # a few caught fibres to break the contour in profile.
        r=self.rng
        v=r.integers(0,len(q)-1,count)
        u=r.integers(0,q.shape[1]-1,count)
        a,b=q[v,u+1]-q[v,u],q[v+1,u]-q[v,u]
        point=q[v,u]+a*r.uniform(0.,1.,(count,1))+b*r.uniform(0.,1.,(count,1))
        normalize=lambda x:x/(np.linalg.norm(x,axis=1,keepdims=True)+1.e-11)
        normal=normalize(np.cross(a,b))
        direction=normalize(b+a*r.normal(.0,.88,(count,1)))
        h=r.uniform(.00052,.00215,(count,1))
        base=point-.00027*normal
        peak=point+h*(normal+.55*direction)
        tip=point+h*(.66*normal+1.14*direction)
        paths=np.stack((base,peak,tip),axis=1)
        self.cords('Raised nap',paths,.000083,self.fibre,bevel=0)

    def garments(self):
        # Cut a long unbroken panel with a vent below the last button.
        # Several long folds begin at the hip and open over the leading
        # leg. Shorter darts compress the upper cloth against the belt.
        z=np.linspace(.211,1.549,194)[:,None]
        w,d=interpolate([(.211,.227,.215),(.38,.224,.207),(.68,.199,.174),
                        (.887,.196,.164),(.982,.182,.147),(1.039,.163,.129),
                        (1.074,.145,.112),(1.103,.151,.121),(1.151,.169,.137),
                        (1.214,.152,.128),(1.343,.164,.138),(1.472,.161,.127),
                        (1.549,.105,.097)],z)
        a=np.linspace(0,TAU,242)[None,:]
        hem=ease((.935-z)/.724)
        split=hem**.81*(.469+.018*cos(z*23))+.0003
        a=a*(1.-split/pi)+split
        # The first and last columns run along the button placket.
        ripple=12*a+1.18*sin(a*4+4*z)+1.56*cos(a*2-2*z)+.63*sin(5*a+7*z)
        k=.005*cos(6*a+z*4.)+.005*sin(3*a-13*z)*falloff(z-.672,.46)
        k+=(.006+.007*hem)*(cos(ripple)-.32*cos(2*ripple)+.19*sin(13*a+z*8))
        k+=.0018*sin(23*a+.72*cos(7*a-z*7)+z*9)
        # The cloth falls over the knee of the leading leg and draws
        # diagonally back into a series of bias folds at the opposite hip.
        leg=falloff(a-5.69,.52)
        k+=.046*leg*falloff(z-.52,.287)-.012*falloff(a-5.056,.21)*falloff(z-.63,.29)
        for origin in (.51,.609,.682):
            path=z-origin-.184*(a-5.47)+.031*cos(z*7)
            k+=.009*falloff(a-5.47,.56)*(falloff(path,.038)-.82*falloff(path+.038,.026))
        k*=ease((1.186-z)/.294)
        chest=falloff(z-1.346,.266)
        k+=chest*(.004*sin(8*a+cos(5*a)+z*8)+.002*sin(15*a+z*11+sin(6*a)))
        for i,(center,amplitude,span) in enumerate([
                (1.124,.015,.021),(1.16,-.012,.017),(1.214,.01,.022),
                (1.269,-.007,.019),(1.301,.007,.022),(1.39,-.006,.022)]):
            d0=z-center-.036*cos(a*2+1.24*i)-.012*sin(5*a+1.112*i)
            k+=amplitude*(falloff(d0,span)-.62*falloff(d0-.025,span*.84))
        k+=.006*falloff(z-1.097,.093)*sin(22*a+z*13+sin(2*a+z))
        k*=1.-.959*falloff(z-1.074,.042)
        k*=1.-.68*falloff(sin(a/2),.045)
        # Let the upper body pitch forward over the cane.
        lean=ease((z-1.084)/.415)
        shift=-.022*lean
        q=xyz((w+k)*sin(a)+.011*hem+.009*lean,
              -(d+k)*cos(a)+.015*hem+.073*hem*sin(a)+shift,
              z+hem*(.038*cos(a)+.014*sin(3*a)+.005*cos(13*a)+.039*leg)
              +.004*hem**3*sin(29*a)-.009*lean*sin(a))
        self.panel('Greatcoat',q,self.loom,loop=False,thickness=.004)
        self.nap(q,1540)
        for i,j in [(0,2),(-1,-3)]:
            self.seam('Bound coat edge',q[:,i],.00236,self.edge,loop=False)
            self.stitches(q[:,j],self.sewing,.00072,.005)
        self.seam('Worn hem',q[0],.0024,self.edge,loop=False)
        self.stitches(q[1],self.sewing)
        loose=[]
        for j in self.rng.choice(np.arange(1,241),109,replace=False):
            start=q[0,j]
            n=self.rng.uniform(.003,.016)
            loose.append([start,start+(0,.002,-n*.39),start+(self.rng.uniform(-.004,.004),.003,-n)])
        self.cords('Frayed hem',loose,.00047,self.leather,bevel=0)
        for i in [27,-28,84,-85]:
            self.seam('French seam',q[:,i],.00116,self.cape,loop=False)
        a=arc(112)[None,:]
        t=np.linspace(.512,1.02,83)[:,None]
        k=.008*sin(16*a+sin(a*4+t*9))+.004*sin(29*a+sin(t*14+4*a))
        r=.116+.07*(.99-t)+k
        self.panel('Underskirt',xyz((r+.014)*sin(a),.009-(r-.01)*cos(a)+.077*sin(a)*(1.-t),
                   t+.016*cos(a)+.007*sin(6*a)),self.lining,thickness=.003)
        for j in range(105,167,8):
            center=q[j,0]
            if 1.04<center[2]<1.107:
                continue
            self.bead('Horn button',center+[0,-.003,0],(.0072,.0043,.0072),self.tin)
            for x in [-.0019,.0019]:
                self.bead('Button stitch',center+[x,-.0069,0],.00135,self.pitch,n=9)
            self.seam('Buttonhole',q[j,:5]+[0,-.001,0],.00116,self.edge,loop=False)
        self.mantle()

    def mantle(self):
        # The lower edge dips on the chest and rises above the elbows,
        # leaving each sleeve visible below its point of attachment.
        t=np.linspace(0.,1.,84)[:,None]
        a=arc(216)[None,:]
        # Ease the cape down over the sleeve heads. Keep the depth of the
        # chest and the neckline while cutting in the sides of the pattern.
        w,d,z=interpolate([(0,.262,.203,1.323),(.266,.25,.187,1.411),
                           (.51,.227,.158,1.489),(.641,.196,.141,1.527),
                           (.79,.143,.126,1.566),(1,.092,.096,1.622)],t)
        f=8*a+.85*sin(5*a-1.8*t)+t*2.43
        k=(.0036+.008*(1.-t)**2)*(sin(f)+.27*sin(2*f)+.22*sin(15*a-3*t))
        k+=.0044*cos(4*a+6*t)
        # A gathered seam running from the collar to each shoulder.
        diagonal=t-.42+sin(a*2+.25)*.16-cos(3*a)*.074
        k+=.006*falloff(diagonal,.077)-.004*falloff(diagonal-.089,.034)
        k+=.005*falloff(t-.851+.098*cos(a*2)+.053*cos(a*6),.052)
        k-=.003*falloff(t-.326-.218*sin(4*a-.24),.093)
        # Concertina folds under the collar, broken at the outer edge.
        k+=.0024*falloff(t-.797,.214)*cos(52*t+4*sin(3*a)+sin(8*a))
        k+=.0031*sin(16*a+2.5*t+2*cos(5*a))*falloff(t-.164,.37)
        hem=(.066*sin(a)**2+.012*sin(3*a)+.023*cos(a)-.032+.006*sin(f))
        # Tuck the two facings under the fastening studs on the collar.
        inset=(.019+.009*sin(a))*ease((t-.71)/.154)*falloff(cos(a)-.72,.32)
        p=xyz((w+k)*sin(a)+.006*t,-(d+k)*cos(a)-.012-.02*t+inset,
              z+hem*(1-t)**2+.006*cos(3*a+.51)*t+.004*sin(a*4+t*9.)-.011*sin(a)*(1-t**3))
        self.panel('Shoulder cape',p,self.cape,thickness=.0053)
        self.nap(p,1180)
        self.seam('Corded selvage',p[0],.0022,self.edge)
        self.stitches(p[1],self.sewing,.00079,.0046)
        self.stitches(p[3],self.sewing,.00054,.0059)
        for i in [27,-27,108]:
            self.seam('Dart',p[:,i],.00128,self.edge,loop=False)
            self.stitches(p[:,i-1],self.sewing)
        # Two overlapping storm flaps fall on the same support surface.
        # One folds over the sternum. Binder edges follow the curved cut.
        support=[p]
        for sign in [1,-1]:
            rows,cols=88,78
            u=np.linspace(0.,1.,rows)[:,None]
            v=np.linspace(0.,1.,cols)[None,:]
            index=sign*v*57-sign*(1.-v)*(5.+9.*u)
            top=75.-8.*v
            low=12.+v*19.+4.*sin(5*v)
            column=index%216
            row=low+u*(top-low)
            i,j=np.floor(row).astype(int),np.floor(column).astype(int)
            y,x=(row-i)[:,:,None],(column-j)[:,:,None]
            A=p[i,j]*(1.-x)+p[i,(j+1)%216]*x
            B=p[i+1,j]*(1.-x)+p[i+1,(j+1)%216]*x
            flap=(1.-y)*A+y*B
            # Seat the rear of each flap beneath the mantle seam.
            lift=(.0037+.0036*(sign==1))*(1.-ease((v-.75)/.25))
            angle=column*TAU/216
            flap+=xyz(sin(angle),-cos(angle),.7*u)*lift[:,:,None]
            support.append(flap)
            self.panel('Overlapping storm flap',flap,self.cape,loop=False,flip=sign<0,thickness=.00187)
            self.seam('Flap braid',flap[0],.00122,self.edge,loop=False)
            self.seam('Facing',flap[:,0],.00126,self.edge,loop=False)
            self.stitches(flap[1],self.sewing)
        # The high, standing collar wraps around a separate coif.
        z=np.linspace(1.534,1.72,86)[:,None]
        k=.0026*cos(6*a+41*z)+.0034*sin(167*z+1.32*cos(3*a))
        k+=.0031*sin(129*z+4.1*cos(a+.51)+2.2*sin(a*2))
        width=.091-.017*ease((z-1.642)/.063)
        self.panel('Coif',xyz(.006+(width+k)*sin(a),-.026-(width+.002+k)*cos(a),z),self.lining,caps=True)
        # Two separate biases of linen disappear beneath the chin.
        v=np.linspace(0.,1.,28)[:,None]
        for i in range(2):
            radius=.102-.005*v+.0026*cos(v*6+cos(a*4))+.002*sin(8*a-v*3)-.004*i
            wrap=xyz(.004+radius*sin(a),-.024-(radius+.002)*cos(a),
                     1.567+.031*i+.048*v+.011*cos(2*a+v)+.017*sin(a+i*3)+.003*cos(5*a))
            self.panel('Folded stock',wrap,self.lining,thickness=.003)
            self.seam('Linen fold',wrap[-1],.00178,self.edge)
        t=np.linspace(0.,1.,61)[:,None]
        a=np.linspace(-.45,TAU-.24,154)[None,:]+.36*t
        r=.116-.019*sin(t*pi)+.007*t+.0037*cos(5*a+13*t)
        r+=.004*cos(19*t+sin(3*a)+2*cos(2*a))+.009*ease((a-5.2)/.82)
        r+=.015*falloff(cos(a)+1.,.37)*falloff(t-.66,.3)
        q=xyz(.005+r*sin(a),-.025-(r+.004)*cos(a),
              1.563+.096*t-.059*t*cos(a-.286)+.007*sin(2*a+sin(3*a+4*t)))
        support.append(q)
        self.panel('Standing collar',q,self.cape,loop=False,thickness=.005)
        self.seam('Collar roll',q[-1],.0033,self.edge,loop=False)
        self.seam('Felled seam',q[:,-1],.00196,self.edge,loop=False)
        self.stitches(q[-2],self.sewing)
        # A single V of fine tarnished silver follows the cape over the chest.
        rings=[]
        cloth=np.vstack([mesh.reshape(-1,3) for mesh in support])
        cloth=cloth[(abs(cloth[:,0])<.14)&(cloth[:,1]<0.)]
        a=arc(12)
        for side in (-1,1):
            points=[(0,.101,-.085,1.596),(.23,.098,-.145,1.534),
                    (.54,.066,-.201,1.433),(.81,.027,-.23,1.334),(1,.0,-.237,1.274)]
            u=np.linspace(0.,1.,109)
            x,y,z=interpolate(points,u)
            # Support the links on the outside of the cape. Bridge the
            # valleys between its folds under the weight of the pomander.
            for i in range(1,len(u)-1):
                neighbor=(cloth[:,0]-side*x[i])**2+(cloth[:,2]-z[i])**2
                y[i]=min(y[i],np.min(cloth[:,1]+38.*neighbor)-.006)
            for _ in range(120):
                y[1:-1]=np.minimum(y[1:-1],.5*(y[:-2]+y[2:]))
            path=xyz(side*x,y,z)
            # Fit both pins to the actual collar, keeping a short drape
            # from its sloped sides to the chain on the front of the cape.
            anchor=q[7:-6].reshape(-1,3)
            pin=anchor[np.argmin(np.linalg.norm(anchor-[side*.089,-.107,1.588],axis=1))]
            normal=unit(np.array([pin[0],pin[1]+.022,.019]))
            stud=pin+.0031*normal
            self.bead('Cloak pin',stud,.0074,self.tin)
            self.bead('Cloak pin | crown',stud+.0054*normal,.0045,self.silver)
            span=np.linspace(0.,1.,13,endpoint=False)[:,None]
            lead=stud*(1.-span)+span*path[22]
            lead[:,1]-=.005*sin(span[:,0]*pi)
            path=np.vstack((lead,path[22:]))
            dist=np.cumsum(np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1)])
            path=np.array([np.interp(np.linspace(0,dist[-1],int(dist[-1]/.0048)),dist,v) for v in path.T]).T
            for j,(pt,v) in enumerate(zip(path,np.gradient(path,axis=0))):
                v=unit(v)
                normal=unit(np.cross(v,[1,0,0] if j%2 else [0,1,0]))
                rings.append(pt+.00348*cos(a)[:,None]*v+.00187*sin(a)[:,None]*normal)
        self.cords('Silver chain',rings,.000594,self.silver,loop=True)
        self.medallion()

    def medallion(self):
        """Pierced case for aromatic herbs."""
        m=self.pivot('Pomander',at=(0,-.237,1.248),angles=(pi*.5,0,.09))
        m.scale=(.79,.79,.79)
        self.band('Suspension',.0,.006,.006,.00145,self.silver,m,y=.028)
        self.bead('Case',(0,0,0),(.024,.024,.01),self.tin,m,40)
        self.band('Lip',.001,.024,.024,.0015,self.silver,m)
        self.band('Border',.005,.0215,.0215,.001,self.tin,m)
        t=arc(144)
        r=.015+.004*cos(8*t)
        self.seam('Octofoil',xyz(r*sin(t),r*cos(t),.01-.003*(r/.019)**2),.0013,self.silver,m)
        for a in arc(8):
            self.bead('Perforation',(.014*sin(a),.014*cos(a),.008),(.002,.003,.00072),
                      self.pitch,m,12,tilt=(0,0,-a))
        self.bead('Seal',(0,0,.009),(.006,.006,.003),self.bottle,m)
        self.band('Bezel',.01,.0065,.0065,.001,self.silver,m)

    def arm(self, s):
        # One elbow is flexed to put the palm on the walking stick. The
        # other arm hangs with a slight bend. Work in metres at full scale.
        bent = s > 0
        shoulder = np.array([s*.147+.004, -.022 if bent else .001, 1.47-.009*s])
        elbow = np.array([.216,-.055,1.146] if bent else [-.229,.032,1.151])
        wrist = np.array([.111,-.301,1.108] if bent else [-.271,-.092,.885])
        fore = unit(wrist-elbow)
        fingers = unit(np.array([-.65,-.76,.036]) if bent else np.array([.053,-.159,-.987]))
        palm = np.array([.01,-.012,-1.]) if bent else np.array([.97,.283,-.06])
        frame = hand_frame(fingers, palm, s)
        self.sleeve(s,shoulder,elbow,wrist,fore)
        self.glove(s,wrist,frame)
        if bent:
            self.cane(wrist,frame)

    def sleeve(self,s,shoulder,elbow,wrist,fore):
        # A quadratic easing at the elbow keeps the inside of each sleeve
        # from rolling back and cutting through the outside of the fabric.
        t=np.linspace(0.,1.,125)
        delta=.187 if s>0 else .115
        x=t-.535
        flex=np.where(abs(x)<=delta,(x+delta)**2/(4.*delta),np.maximum(x,0.))
        p=shoulder+(t-flex)[:,None]*((elbow-shoulder)/.535)+flex[:,None]*((wrist-elbow)/.465)
        # Lay out the cloth by parallel-transport from upper arm to wrist.
        u=np.array([1.,0.,0.])
        basis=[]
        for axis in np.gradient(p,axis=0):
            axis=unit(axis)
            v=unit(np.cross(axis,u))
            u=np.cross(v,axis)
            basis.append((u,v))
        u,v=np.array(basis).transpose((1,0,2))
        a=arc(96)[None,:]
        t=t[:,None]
        r,=interpolate([(0,.048),(.105,.056),(.31,.055),(.47,.058),(.528,.062),
                        (.612,.062),(.74,.059),(.92,.056),(1.,.055)],t)
        # Bias folds to the compression side of the bent elbow, opening
        # out into longer, softer creases toward shoulder and cuff.
        pinch=.25+.75*(.5-.5*cos(a))
        wave=8*a+.7*sin(5*a+14*t)+1.12*cos(2*a-4*t)
        k=.0024*(cos(wave)+.58*cos(1.82*wave+1.44*a))+.0016*sin(4*a-19*t)
        for i,(center,width,strength) in enumerate([(.29,.031,.006),(.407,.024,-.012),
                   (.475,.021,.013),(.554,.027,-.013),(.62,.028,.013),(.7,.025,-.01),
                   (.799,.021,-.006),(.88,.016,-.004)]):
            d=t-center-.036*sin(a*2.+i*1.65)-.012*cos(3*a-t*10)
            k+=strength*falloff(d,width)*(.27+pinch*.82)
            k-=strength*.54*falloff(d-width*1.21,width*.79)
        k*=1.-.81*ease((t-.935)/.064)
        radial=u[:,None,:]*sin(a)[:,:,None]-v[:,None,:]*cos(a)[:,:,None]
        q=p[:,None,:]+radial*(r+k)[:,:,None]
        # Press the forearm seam, leaving only soft transverse wrinkles
        # at the cuff. Fine ripples follow the compressed elbow.
        q[1:-1]=.5*q[1:-1]+.25*(q[2:]+q[:-2])
        q[1:-1]=.5*q[1:-1]+.25*(q[2:]+q[:-2])
        self.panel('Sleeve | fulled wool',q,self.loom,thickness=.0046)
        self.nap(q,570)
        self.seam('Sleeve seam',q[:,s*29],.00134,self.edge,loop=False)
        self.stitches(q[:,s*30],self.cape)
        hem=q[-6:]+.00125*radial[-6:]
        self.panel('Turned sleeve cuff',hem,self.cape,thickness=.0024)
        self.seam('Hem',hem[-1],.00192,self.edge)
        self.seam('Cuff turn',hem[0],.00152,self.edge)
        self.stitches(hem[1],self.sewing,.00062,.005)
        # Small horn buttons fasten the cuff slit along its outside edge.
        for j in [103,109,115]:
            i=24*s-6
            normal=radial[j,i]
            center=q[j,i]+.00074*normal
            seat=self.pivot('Cuff button',at=center)
            from mathutils import Vector
            seat.rotation_euler=Vector(normal).to_track_quat('Z','Y').to_euler()
            self.bead('Horn button',(0,0,0),(.0058,.0058,.0027),self.tin,seat,n=20)
            self.band('Button rim',.001,.0049,.0049,.00052,self.leather,seat,n=26)
            self.seam('Button stitch',[(-.0016,0,.0027),(.0016,0,.0027)],.00052,self.sewing,seat,False)
        # Black gloves continue inside the bell of the sleeve.
        a=arc(56)[None,:]
        span=np.linspace(-.113,-.009,28)[:,None]
        k=.002*sin(a*5+span*61)+.0014*cos(247*span+2*cos(4*a))
        k+=.00085*sin(9*a+27*span)
        axis=p[-1]+fore*span
        r=.031-.072*span+k-.004*ease((span+.026)/.017)
        glove=axis[:,None,:]+(u[-1]*sin(a)[:,:,None]-v[-1]*cos(a)[:,:,None])*r[:,:,None]
        self.panel('Glove lining',glove,self.kid,thickness=.003)

    def glove(self,s,wrist,frame):
        """Articulate the local MakeHuman hand in a palm-aligned frame."""
        from mathutils import Vector
        v,g=self.anatomy
        def joint(k):
            return v[np.unique(g['joint-'+('l-' if s==1 else 'r-')+k])].mean(0)

        start=joint('hand')
        joints=np.array([[joint(f'finger-{i}-{j}')-start for j in range(1,5)]
                        for i in range(1,6)])
        along=unit(joints[1:,0].mean(0))
        base=hand_frame(along,s*np.cross(along,joints[1,0]-joints[4,0]),s)
        joints=joints@base
        samples=(v-start)@base
        x,y,z=samples.T
        region=(y>-.049)&(y<.229)&(abs(z)<.084)&(abs(x)<.098)&(v[:,0]*s>.32)
        faces=np.array(g['body'])
        body=faces[region[faces].all(axis=1)]
        ids,indices=np.unique(body,return_inverse=True)
        pts=samples[ids]
        x,y,z=pts.T
        transforms=[]
        weights=[]
        grip=s>0
        joints_after=[]
        flexion=(((.63,1.69,2.61),(.68,1.77,2.65),(.76,1.82,2.66),(.92,1.91,2.68))
                 if grip else ((.12,.62,1.03),(.23,.77,1.16),(.32,.93,1.26),(.41,1.10,1.45)))
        for i,bone in enumerate(joints):
            prev=bone[0].copy()
            rays=[prev]
            for j in range(3):
                a=bone[j]
                old=bone[j+1]-a
                length=np.linalg.norm(old)
                if i==0:
                    # Opposition brings the thumb alongside the first
                    # two fingers, clear of the handle stem.
                    aims=([.67,.31,.68],[.12,.31,.942],[-.49,.62,.6]) if grip else (
                         [.61,.45,.65],[.27,.79,.55],[.04,.94,.34])
                    axis=unit(np.array(aims[j]))
                else:
                    bend=flexion[i-1][j]
                    spread=(.018 if grip else .058)*(2.36-i)*(.86-.19*j)
                    axis=unit(np.array([spread,cos(bend),sin(bend)]))
                d=pts-a
                along=np.clip((d@old)/(length**2),0,1)
                offset=d-along[:,None]*old
                dist=np.linalg.norm(offset,axis=1)
                rot=np.array(Vector(unit(old)).rotation_difference(Vector(axis)).to_matrix())
                transforms.append(prev+d@rot.T)
                weights.append(np.exp(-284*dist))
                prev=prev+axis*length
                rays.append(prev)
            joints_after.append(np.array(rays))
        weights=np.array(weights)
        weights/=np.maximum(weights.sum(axis=0),1.e-30)
        bent=(weights[:,:,None]*np.array(transforms)).sum(axis=0)
        blend=np.maximum(ease((y-.071)/.029),ease((x-.025)/.023)*ease((y-.016)/.029))
        pts=pts+blend[:,None]*(bent-pts)
        # Pad the back of the hand with a single layer of leather. Keep
        # the grain and creases fine relative to a fingertip.
        pts[:,2]*=1.055
        pts[:,0]*=1.038
        pts[:,2]-=.0014*ease((-z-.001)/.012)*sin(y*413+sin(x*66))*falloff(y-.015,.039)
        pts[:,2]+=.00164*sin(y*492+x*56)*falloff(y-.079,.024)
        pts[:,2]+=.00163*sin(y*701+.88*sin(x*94))*falloff(y-.025,.012)
        pts[:,2]-=.00112*falloff(y-.065,.041)*cos(x*308+y*18)*ease(-z/.012)
        data=b.data.meshes.new('Fitted nappa glove')
        data.from_pydata((pts*[-s,1.,1.]).tolist(),[],indices.reshape(body.shape).tolist())
        data.update()
        data.polygons.foreach_set('use_smooth',np.ones(len(body),dtype=bool))
        # Keep the mesh in a right-handed local frame under its wrist.
        pivot=self.pivot('Carpus',at=wrist)
        from mathutils import Matrix
        pivot.rotation_euler=Matrix(frame@np.diag([-s,1,1])).to_euler()
        ob=self.item('Cupped fingers' if grip else 'Resting fingers',data,self.kid,pivot)
        sub=ob.modifiers.new('Round the knuckles','SUBSURF')
        sub.levels=2
        sub.render_levels=2
        hide=b.data.textures.new('Creased nappa','CLOUDS')
        hide.noise_scale=.0043
        hide.noise_depth=2
        mod=ob.modifiers.new('Fine grain','DISPLACE')
        mod.texture=hide
        mod.strength=.00073
        husk=ob.modifiers.new('Glove padding','SOLIDIFY')
        husk.thickness=.00247
        husk.offset=.2
        self.glove_seams(ob,pivot,s,joints_after)

    def glove_seams(self,ob,pivot,s,joints):
        # Project each welt onto the actual posed and subdivided surface.
        # Casting from the dorsal side keeps the knuckle seams in contact
        # with the curved glove even when the fingertips close on the grip.
        from mathutils.bvhtree import BVHTree
        graph=b.context.evaluated_depsgraph_get()
        bvh=BVHTree.FromObject(ob,graph)
        mir=np.array([-s,1.,1.])

        def outer(p,d):
            out=unit(d)*mir
            hit,normal,_,_=bvh.ray_cast(mir*p+out*.026,-out,.031)
            if hit is None:
                return None
            return np.array(hit)+.00014*np.array(normal)

        def raised(path,r,material,stitch=False):
            q=np.array([a for a in path if a is not None])
            if len(q)<4:
                return
            q[1:-1]=(.5*q[1:-1]+.25*(q[2:]+q[:-2]))
            if np.linalg.norm(np.diff(q,axis=0),axis=1).max()>.008:
                return
            self.seam('Glove | welt',q,r,material,pivot,False)
            if stitch:
                self.stitches(q,self.sewing,.00034,.0038,pivot)

        dorsal=np.array([0.,0.,-1.])
        for x in [-.016,.001,.018]:
            for dx in [-.0011,.0011]:
                pts=[]
                for u in np.linspace(0,1,32):
                    p=np.array([x*(.58+.42*u)+dx*sin(pi*u)**.45,.016+u*.061,.0])
                    pts.append(outer(p,dorsal))
                raised(pts,.00074,self.kid,dx<0)
        for j in [-1,1]:
            path=[outer(np.array([x,.007+j*.001+.003*cos(x*114),0]),dorsal)
                  for x in np.linspace(-.026,.026,38)]
            raised(path,.00067,self.leather)
        for i,bones in enumerate(joints[1:]):
            x,y,z=bones.T
            # Side gussets follow a row of samples along each knuckle.
            v=np.linspace(0.,2.94,38)
            line=xyz(np.interp(v,np.arange(4),x),np.interp(v,np.arange(4),y),
                     np.interp(v,np.arange(4),z))
            side=np.array([1.,0.,0.]) if i<2 else np.array([-1.,0.,0.])
            line=line*np.array([1.038,1.,1.055])
            traces=[]
            for p,d in zip(line,np.gradient(line,axis=0)):
                out=unit(np.cross(d,np.array([1.,0.,0.])))
                traces.append(outer(p,out+.93*side))
            raised(traces,.00051,self.kid,True)
            for j in (1,2):
                tip=bones[j]*[1.038,1.,1.055]
                face=unit(np.cross(bones[j+1]-bones[j-1],np.array([1.,0.,0.])))
                for delta in [-.00094,.00076]:
                    marks=[outer(tip+side*dx+unit(bones[j+1]-bones[j-1])*delta,face)
                           for dx in np.linspace(-.0055,.0055,15)]
                    raised(marks,.00039,self.kid)

    def cane(self,wrist,frame):
        # The handle spans the palm side-to-side between thumb and
        # fingertips. Its own origin stays on the floor for editing.
        direction=frame[:,0]
        loc=wrist+frame@np.array([.047,.089,.031])
        x,y,h=loc
        parent=self.pivot('Ebony walking stick',at=(x,y,0),angles=(0,0,np.arctan2(direction[1],direction[0])))
        def turned(name,sections,material):
            self.loft(name,[(z,r,r,0,0) for z,r in sections],material,parent,52)
        turned('Blackthorn stick',[(.008,.009),(.18,.01),(.54,.011),(h-.105,.0125),(h-.05,.0145),(h-.02,.015)],self.ebony)
        turned('Ferrule',[(0,.007),(.002,.009),(.015,.0095),(.045,.01),(.049,.011),(.051,.0097)],self.tin)
        turned('Silver socket',[(h+z,r) for z,r in [(-.134,.013),(-.077,.014),(-.071,.013),(-.047,.014),(-.025,.016),(-.012,.016),(-.003,.014)]],self.tin)
        # A chased running vine on the socket and a slender silver
        # inlay down the length of the polished wooden shaft.
        a=arc(212)
        for z in [-.119,-.091]:
            r=.0134+.018*(z+.119)
            self.seam('Socket | engraved vine',xyz(r*sin(a),-r*cos(a),h+z+.0039*sin(8*a)),.00068,self.silver,parent)
        z=np.linspace(.047,h-.134,82)
        y=np.interp(z,[.008,.18,.54,h-.105],[.009,.01,.011,.0125])
        for a in arc(5):
            self.seam('Inlaid wire',xyz(y*sin(a),-y*cos(a),z),.00048,self.tin,parent,False)
        for z,r,m in [(-.135,.013,self.tin),(-.13,.013,self.trim),(-.077,.014,self.tin),
                      (-.07,.014,self.tin),(-.058,.015,self.tin),(-.05,.015,self.tin),
                      (-.03,.015,self.trim),(-.023,.016,self.tin)]:
            self.band('Turned ring',h+z,r,r,.00147,m,parent)
        # Rounded saddle handle, left open on the thumb side.
        grip=self.pivot('Saddle handle',parent,(0,0,h),(0,pi/2,0))
        self.loft('Polished grip',[(z,r,r,x,0) for z,r,x in [
             (-.125,.005,.012),(-.121,.011,.011),(-.113,.014,.009),(-.098,.015,.005),
             (-.071,.016,.002),(-.044,.017,0.),(-.019,.016,0.),(0.,.019,.004),
             (.011,.015,.005),(.016,.009,.01),(.017,.004,.011)]],self.ebony,grip)
        self.band('End cap',-.115,.014,.014,.0017,self.tin,grip,x=.009)
        self.bead('Silver button',(.011,0,-.124),(.009,.009,.003),self.silver,grip,22)

    def boot(self,s):
        h=self.pivot('Boot',at=(s*.108,-.091 if s<0 else .064,0),angles=(0,0,-.137 if s<0 else .326))
        t=np.linspace(.372,.805,68)[:,None]
        a=arc(54)[None,:]
        r=.046+.023*ease((t-.456)/.184)+.0036*sin(7*a+28*t)+.0045*sin(102*t+2.*cos(3*a))
        self.panel('Breeches',xyz(r*sin(a)-s*.022*ease((t-.381)/.251),
                 -r*cos(a)-s*.054*ease((t-.43)/.32),t),self.lining,h,caps=True)
        self.loft('Heel',[(0,.042,.042,0,.012),(.004,.045,.045,0,.012),
                          (.018,.046,.048,0,.012),(.028,.045,.047,0,.012)],self.sole,h)
        # The toe turns gently upwards and the sole clears the ground
        # at the arch, with only the heel and ball bearing the weight.
        a=arc(112)[None,:]
        t=np.linspace(0,.03,10)[:,None]
        k=.002*falloff(t,.004)+.001*falloff(t-.03,.003)
        width=(.058+.006*cos(a)-k)*sin(a)
        elongation=-.072-(.134-k)*cos(a)
        lift=(.016*ease((-cos(a)-.035)/.46)+.01*ease((cos(a)-.67)/.33))*(1.-t/.03)
        sole=xyz(width,elongation,t+lift)
        self.panel('Sole',sole,self.sole,h,caps=True)
        for row in sole[[3,6]]:
            self.seam('Stacked sole',row,.00097,self.leather,h)
        self.seam('Welt',sole[-1],.00276,self.calf,h)
        self.stitches(sole[-2],self.rim,.00068,.0051,h)
        t=np.linspace(.028,.46,74)[:,None]
        a=arc(66)[None,:]
        w,d,y=interpolate([(.028,.058,.132,-.072),(.052,.056,.126,-.07),(.071,.054,.108,-.054),
                           (.104,.048,.072,-.016),(.14,.047,.055,-.003),(.205,.046,.052,0),
                           (.338,.059,.064,.006),(.46,.057,.064,.003)],t)
        k=.0027*sin(151*t+sin(a*2)*2+.7*cos(6*a))*falloff(t-.18,.092)+.00059*cos(9*a+8*t)
        k+=.004*cos(a)*falloff(t-.029,.047)+.0027*sin(293*t+1.34*cos(5*a))*falloff(t-.099,.022)
        q=xyz((w+k)*sin(a),y-(d+k)*cos(a),t)
        self.panel('High boot',q,self.boot_hide,h,caps=True)
        self.seam('Toe seam',q[6],.00135,self.hatband,h)
        self.stitches(q[5],self.sewing,parent=h)
        self.seam('Side seam',q[:,16*s],.0017,self.calf,h,False)
        self.stitches(q[:,15*s],self.sewing,parent=h)
        # A turned cuff and two narrow bands hold the high riding boots.
        cuff=q[-10:]+xyz(.004*sin(a),-.004*cos(a),0.)
        self.panel('Boot top',cuff,self.calf,h,thickness=.004)
        self.seam('Boot top seam',cuff[0],.00184,self.leather,h)
        self.stitches(cuff[1],self.sewing,parent=h)
        for j in (39,57):
            strap=q[j:j+4]+xyz(.0028*sin(a),-.0028*cos(a),0.)
            self.panel('Calf strap',strap,self.calf,h,thickness=.0034)
            self.seam('Calf strap | edge',strap[0],.00119,self.leather,h)
            self.stitches(strap[1],self.sewing,parent=h)
            self.clasp(h,strap[2,s*7],.03,.021,s*.65)
        faces=q[14:36,:]
        for side in [-1,1]:
            piping=faces[:,side*4]+[side*.0004,-.0005,0]
            self.seam('Boot tongue',piping,.00113,self.calf,h,False)
            self.stitches(faces[:,side*5],self.sewing,parent=h)
        for j in range(16,34,3):
            for side in [-1,1]:
                u=side*3
                p=q[j,u]+[side*.0009,-.0015,0]
                self.bead('Lace eyelet',p,.00262,self.tin,h,n=10)
                if j>16:
                    t=np.linspace(0.,1.,15)[:,None]
                    start=q[j-3,-u]+[-side*.0009,-.0015,0.]
                    cord=start*(1.-t)+p*t
                    cord[:,1]-=(.0039+.00127*side)*sin(pi*t[:,0])
                    self.seam('Crossed boot lace',cord,.00148,self.hatband,h,False)
        ankle=self.loft('Ankle strap',[(.112,.054,.072,0,-.014),(.134,.052,.063,0,-.008)],self.calf,h,54)
        for row in ankle:
            self.seam('Strap welt',row,.00114,self.hatband,h)
        self.clasp(h,(s*.033,-.067,.122),.036,.027,s*.68)
        for j in range(3):
            a=.225*j-.295
            self.bead('Strap hole',(s*.053*sin(a),-.011-.067*cos(a),.122),.00234,self.pitch,h,10)

    def belt(self):
        h=self.pivot('Apothecary belt',at=(0,0,1.074),angles=(.024,.018,0))
        # Narrow bridle belt with turned, burnished edges.
        t=np.linspace(-1.,1.,14)[:,None]
        a=arc(168)[None,:]
        w=.162+.0018*t*t
        depth=.127+.002*t*t
        q=xyz(w*sin(a),-depth*cos(a),.021*t+.003*sin(a*2))
        self.panel('Belt strap',q,self.calf,h,thickness=.005)
        for row in q[::13]:
            self.seam('Burnished edge',row,.00168,self.leather,h)
        for row in q[1::11]:
            self.stitches(row,self.sewing,parent=h)
        self.clasp(h,(0,-.132,.001),.066,.051)
        self.seam('Center bar',[(-.018,-.135,-.021),(-.018,-.135,.024)],.0026,self.tin,h,False)
        self.loft('Buckle keeper',[(-.021,.007,.005,.043,-.123),(.021,.007,.005,.043,-.123)],self.leather,h)
        self.bead('Keeper rivet',(.043,-.128,.003),.00234,self.tin,h,n=14)
        for i in [7,-9,13,-14,24,32,-32,53,-57]:
            self.bead('Belt rivet',q[6,i],.0037,self.tin,h)
        # The tongue is tucked up behind the belt then falls freely at
        # an angle. It keeps a small persistent twist from being cinched.
        t=np.linspace(0,1.,84)[:,None]
        a=np.linspace(-1.,1.,13)[None,:]
        x,y,z,roll=interpolate([(0,-.046,-.103,-.019,.38),
                    (.147,-.052,-.115,.032,.12),(.216,-.057,-.142,.04,-.14),
                    (.303,-.064,-.156,.009,-.38),(.421,-.07,-.161,-.048,-.42),
                    (.696,-.042,-.193,-.158,.15),(1,-.019,-.211,-.234,.49)],t)
        bent=.019*(1.-.36*ease((t-.924)/.076))
        strip=xyz(x+bent*a*cos(roll),y+.001*a*a+bent*a*sin(roll),z+.005*t**6*a**2)
        self.panel('Loose tongue',strip,self.calf,h,loop=False,thickness=.004,flip=True)
        for i in [0,-1]:
            self.seam('Burnishing',strip[:,i],.00126,self.leather,h,False)
        for i in [1,-2]:
            self.stitches(strip[:,i],self.sewing,parent=h)
        for j in range(36,81,7):
            pt=strip[j,6]
            eye=self.pivot('Belt hole',h,pt,(pi/2,0,float(roll[j,0])))
            self.band('Eyelet',.00026,.00289,.0031,.00069,self.tin,eye,n=22)
            self.bead('Punch',(0,0,.00028),(.00248,.00275,.00051),self.pitch,eye,n=14)
        self.bag(h)
        self.phials(h)

    def phials(self,h):
        # Flasks sit in a carrier behind individual narrow straps.
        carrier=self.pivot('Medicine case',h,(-.151,-.118,-.143),(.095,-.096,-.927))
        u=np.linspace(-.06,.06,36)[None,:]
        t=np.linspace(.01,.13,21)[:,None]
        q=xyz(u,.021+2.6*u*u-.016*sin(28*t),t+.008*cos(u*21))
        self.panel('Bottle carrier',q,self.leather,carrier,loop=False,thickness=.005)
        self.seam('Case lip',q[-1],.002,self.calf,carrier,False)
        self.stitches(q[-2],self.rim,.00057,.0047,carrier)
        for side in [-1,1]:
            self.loft('Belt clip',[(.063,.011,.007,side*.038,.012),
                        (.104,.012,.007,side*.038,.029),
                        (.142,.013,.012,side*.038,.039),(.16,.013,.011,side*.038,.048)],self.calf,carrier)
            self.bead('Clip rivet',(side*.038,.027,.141),.004,self.silver,carrier)
        for i in range(3):
            p=self.pivot('Phial',carrier,((i-1)*.038,-.014+.006*(i-1)**2,.011*abs(i-1)),
                         (.032,.023*sin(i*4+1),.12*(i-1)))
            p.scale=(.94,.94,1.-.088*abs(i-1))
            self.loft('Distillate',[(z,r,r,0,0) for z,r in [(0,.012),(.003,.016),(.008,.017),(.069,.017),
                         (.076,.0165),(.082,.012),(.085,.009),(.096,.009),(.097,.011),(.102,.011)]],
                         [self.bottle,self.amber,self.bottle][i],p)
            self.loft('Cork',[(.094,.0075,.0075,0,0),(.109,.009,.009,0,0),(.111,.008,.008,0,0)],self.rim,p)
            self.band('Blown lip',.101,.0108,.0108,.0012,self.bottle if i!=1 else self.amber,p)
            for z in [.022,.057]:
                self.loft('Cradle',[(z,.018,.018,0,0),(z+.011,.018,.018,0,0)],self.calf,p,36,False,.001)
                self.bead('Tack',(0,-.018,z+.006),.002,self.tin,p,12)
                self.band('Strap piping',z+.002,.018,.018,.00057,self.rim,p)
            angle=np.linspace(0.,TAU*3.7,132)
            cord=xyz(.0097*sin(angle),-.0097*cos(angle),.086+.000434*angle)
            self.seam('Seal cord',cord,.00137,self.sewing,p,False)
            self.seam('Tie',[(0,-.01,.092),(.001,-.013,.087),(.004,-.018,.078)],.00089,self.rim,p,False)
            self.bead('Wax seal',(.004,-.018,.078),(.0048,.0019,.0056),self.calf,p,n=18)
            self.bead('Seal impression',(.004,-.0198,.078),(.003,.00052,.0032),self.leather,p,n=13)

    def bag(self,h):
        purse=self.pivot('Drawstring purse',h,(.206,-.069,-.144),(.077,.055,1.104))
        # Two belt hangers tucked behind the shirred top.
        for sign in [-1,1]:
            self.loft('Hanger',[(.022,.013,.009,sign*.022,.017),
                                (.089,.014,.01,sign*.027,.037),
                                (.162,.013,.01,sign*.027,.052)],self.leather,purse)
            self.bead('Hanger pin',(sign*.027,.041,.14),.004,self.tin,purse)
        t=np.linspace(-.083,.119,83)[:,None]
        a=arc(108)[None,:]
        w,d=interpolate([(-.083,.026,.015),(-.073,.066,.033),(-.043,.084,.049),
                         (-.009,.081,.051),(.036,.063,.042),(.079,.031,.022),
                         (.089,.029,.019),(.119,.044,.031)],t)
        gathering=.002+.005*ease((t+.074)/.148)
        k=gathering*(cos(11*a+1.21*sin(a*3+t*11)+9*t)+.54*cos(7*a+t*23))
        k+=.0029*sin(5*a+44*t)+.0013*sin(3*a-84*t)
        k*=1.-.75*falloff(t-.084,.008)
        q=xyz((w+k)*sin(a)+.008*sin(21*t),-(d+k)*cos(a),
              t+.005*sin(7*a)*ease((t-.074)/.044))
        self.panel('Purse | soft leather',q,self.leather,purse,thickness=.0026)
        for row in [q[0],q[-1]]:
            self.seam('Bag piping',row,.00194,self.calf,purse)
        self.stitches(q[-3],self.sewing,parent=purse)
        self.bead('Turned bottom',(0,0,-.082),(.034,.021,.005),self.leather,purse)
        for i in [-23,23]:
            self.seam('Gusset seam',q[:,i],.00122,self.calf,purse,False)
            self.stitches(q[:,i+1],self.sewing,parent=purse)
        for z in [.081,.085,.089]:
            self.band('Drawstring',z,.034,.025,.0025,self.calf,purse,x=.008)
        self.bead('Knot',(.012,-.025,.084),.008,self.calf,purse)
        for i in [-1,1]:
            t=np.linspace(0,1,26)
            cord=xyz(.011+.014*i*t+.006*sin(4*t),-.023-.043*ease(t*1.54),.084-(.096+.012*i)*t)
            self.seam('Tie',cord,.00186,self.calf,purse,False)
            self.bead('Aglet',cord[-1],(.003,.003,.007),self.tin,purse)


def build():
    doctor=Physician()
    doctor.garments()
    doctor.mask()
    doctor.belt()
    for side in [-1,1]:
        doctor.boot(side)
        doctor.arm(side)
    return doctor.col,doctor.root
