"""The Hollow Knight • The vacant seat of Greywater.

Re-use the articulated pieces of the project's field harness. Everything above
the bevor is a new, open shell. No human model, eyes or head live in the helm.
Run build() from the repository root in Blender.
"""
from math import sin, cos, exp, pi, tau, sqrt
from pathlib import Path
from random import Random

import numpy as np
import bpy
from mathutils import Vector


def _blacken(material, colour):
    # Keep the packed handwear, mud and abrasion layers in the old harness.
    tree = material.node_tree
    shader = tree.nodes['Principled BSDF']
    socket = shader.inputs['Base Color']
    tint = tree.nodes.new('ShaderNodeMixRGB')
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = 1.
    tint.inputs[2].default_value = (*colour, 1)
    tint.location = shader.location.copy()
    shader.location.x += 220
    tree.nodes['Material Output'].location.x += 220
    tree.links.new(socket.links[0].from_socket, tint.inputs[1])
    tree.links.new(tint.outputs[0], socket)
    material.diffuse_color = (*(x * y for x,y in zip(material.diffuse_color,colour)),1)


def _finish(name, a, b, metal, roughness, frequency, projection):
    m = bpy.data.materials.new('Hollow • ' + name)
    m.diffuse_color = (*b,1)
    t = m.node_tree
    p = t.nodes['Principled BSDF']
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = roughness
    def node(kind,x,y):
        new = t.nodes.new('ShaderNode'+kind)
        new.location = (x,y)
        return new
    xyz = node('TexCoord',-1070,400)
    xyz.object = projection
    patina = node('TexNoise',-820,440)
    patina.inputs['Scale'].default_value = frequency
    patina.inputs['Detail'].default_value = 6.3
    patina.inputs['Roughness'].default_value = .72
    t.links.new(xyz.outputs['Object'],patina.inputs['Vector'])
    tint = node('ValToRGB',-548,525)
    for stop, col, pos in zip(tint.color_ramp.elements,(a,b),(.294,.703)):
        stop.color = (*col,1)
        stop.position = pos
    t.links.new(patina.outputs[0],tint.inputs[0])
    t.links.new(tint.outputs[0],p.inputs['Base Color'])
    grain = node('TexNoise',-790,80)
    grain.inputs['Scale'].default_value = 440 if metal else 780
    t.links.new(xyz.outputs['Object'],grain.inputs['Vector'])
    bump = node('Bump',-310,30)
    bump.inputs['Distance'].default_value = .00032
    bump.inputs['Strength'].default_value = .53
    t.links.new(grain.outputs[0],bump.inputs['Height'])
    t.links.new(bump.outputs[0],p.inputs['Normal'])
    rough = node('MapRange',-534,225)
    rough.inputs[3].default_value = roughness-.14
    rough.inputs[4].default_value = roughness+.13
    t.links.new(patina.outputs[0],rough.inputs[0])
    t.links.new(rough.outputs[0],p.inputs['Roughness'])
    return m


class _Armour:
    def __init__(self):
        archive = Path.cwd()/'docs/design/characters/Stature.blend'
        with bpy.data.libraries.load(str(archive),link=False) as (_, data):
            data.collections = ['I   Knight']
        col = self.collection = data.collections[0]
        bpy.context.scene.collection.children.link(col)
        root = self.root = next(o for o in col.objects if not o.parent and o.type=='EMPTY')
        old = next(o for o in root.children if o.name.startswith('Visored sallet'))
        for o in [*old.children_recursive,old]:
            bpy.data.objects.remove(o,do_unlink=True)
        # The long favour tails belong to the walker's own heraldry.
        for o in list(col.objects):
            if o.name.startswith(('Madder | tail','Madder | hem','Worn threads')):
                bpy.data.objects.remove(o,do_unlink=True)
        root.name = col.name = 'Hollow Knight'
        root.location = (0,0,0)
        root.scale = (1.421035,)*3
        root['Design'] = 'Empty field armour • Greywater Vale'
        root['Harness source'] = 'Stature.blend • I   Knight'
        # The articulated field harness supplies the backing materials.
        # The outer silver and gilt plates are fitted after the pose.
        used = {s.material for o in col.objects for s in o.material_slots if s.material}
        colours = {
            'Hammered steel':(.214,.261,.307), 'Blued iron':(.23,.26,.29),
            'Burnished arris':(.54,.595,.615), 'Madder wool':(.26,.52,.49),
            'Antique latten':(.422,.505,.555), 'Cordovan':(.453,.429,.413),
            'Riveted mail':(.31,.347,.381)}
        for m in used:
            for part,colour in colours.items():
                if part in m.name:
                    _blacken(m,colour)
                    m.name = 'Hollow • ' + part
                    break
        self.steel = next(m for m in used if 'Hammered steel' in m.name)
        self.leather = next(m for m in used if 'Cordovan' in m.name)
        self.mail = next(m for m in used if 'Riveted mail' in m.name)
        self.iron = next(m for m in used if 'Blued iron' in m.name)
        self.pale = next(m for m in used if 'Burnished arris' in m.name)
        self.bronze = _finish('Smoked latten',(.035,.022,.012),(.235,.157,.084),.82,.39,27,root)
        self.silver = _finish('Hammered pewter',(.069,.064,.055),(.451,.421,.353),.88,.345,46,root)
        self.inlay = _finish('Black niello',(.002,.003,.004),(.013,.019,.026),.71,.449,31,root)
        self.linen = _finish('Old ash velvet',(.011,.012,.015),(.063,.061,.057),0,.867,22,root)
        self.soot = _finish('Blackened cuts',(.001,.002,.003),(.009,.01,.012),.35,.63,98,root)
        self.cloth = _finish('Oxidised madder',(.003,.002,.002),(.041,.008,.006),0,.786,17,root)
        # Ground splash and rain darken the wool unevenly towards its hem.
        # The coordinate frame is the knight's own root at final placement.
        t = self.cloth.node_tree
        p = t.nodes['Principled BSDF']
        base = p.inputs['Base Color']
        coord = next(n for n in t.nodes if n.type=='TEX_COORD')
        axes = t.nodes.new('ShaderNodeSeparateXYZ')
        axes.location = (-838,-452)
        t.links.new(coord.outputs['Object'],axes.inputs[0])
        flecks = t.nodes.new('ShaderNodeTexNoise')
        flecks.location = (-832,-686)
        flecks.inputs['Scale'].default_value = 51
        flecks.inputs['Detail'].default_value = 6.5
        flecks.inputs['Roughness'].default_value = .695
        t.links.new(coord.outputs['Object'],flecks.inputs[0])
        delta = t.nodes.new('ShaderNodeMath')
        delta.operation = 'SUBTRACT'
        delta.location = (-593,-520)
        t.links.new(flecks.outputs[0],delta.inputs[0])
        t.links.new(axes.outputs[2],delta.inputs[1])
        patina = t.nodes.new('ShaderNodeMapRange')
        patina.location = (-363,-514)
        patina.inputs[1].default_value = -.274
        patina.inputs[2].default_value = .304
        t.links.new(delta.outputs[0],patina.inputs[0])
        mix = t.nodes.new('ShaderNodeMixRGB')
        mix.inputs[2].default_value = (.018,.012,.007,1)
        mix.location = (-127,-345)
        t.links.new(patina.outputs[0],mix.inputs[0])
        t.links.new(base.links[0].from_socket,mix.inputs[1])
        twist = t.nodes.new('ShaderNodeTexNoise')
        twist.location = (-710,-996)
        twist.inputs['Scale'].default_value = 362
        twist.inputs['Detail'].default_value = 2.4
        t.links.new(coord.outputs['Object'],twist.inputs[0])
        fibres = t.nodes.new('ShaderNodeValToRGB')
        fibres.location = (-451,-933)
        for stop,gray,pos in zip(fibres.color_ramp.elements,(.29,1.),(.386,.613)):
            stop.position=pos
            stop.color=(gray,gray,gray,1)
        t.links.new(twist.outputs[0],fibres.inputs[0])
        nap = t.nodes.new('ShaderNodeMixRGB')
        nap.blend_type='MULTIPLY'
        nap.location=(84,-413)
        nap.inputs[0].default_value=.748
        t.links.new(mix.outputs[0],nap.inputs[1])
        t.links.new(fibres.outputs[0],nap.inputs[2])
        t.links.new(nap.outputs[0],base)
        self.thread = _finish('Tarnished braid',(.048,.022,.012),(.395,.224,.079),.41,.53,46,root)
        self.ash = _finish('Unbleached flax',(.111,.065,.031),(.535,.389,.219),.21,.735,39,root)
        for o in col.objects:
            for slot in o.material_slots:
                if slot.material and 'Madder wool' in slot.material.name:
                    slot.material = self.cloth
        self.void = bpy.data.materials.new('Hollow • Unlit interior')
        self.void.diffuse_color = (.00013,.00016,.00025,1)
        t = self.void.node_tree
        interior = t.nodes.new('ShaderNodeEmission')
        interior.inputs['Color'].default_value = self.void.diffuse_color
        t.links.new(interior.outputs[0],t.nodes['Material Output'].inputs[0])
        t.nodes.remove(t.nodes['Principled BSDF'])
        self.parent = root

    def add(self,name,data):
        o = bpy.data.objects.new('Hollow • '+name,data)
        self.collection.objects.link(o)
        o.parent = self.parent
        return o

    def patch(self,name,fn,m,n=88,k=18,thick=.003,loop=False,flip=False,omit=None):
        mesh = bpy.data.meshes.new('Hollow • '+name)
        width = n if loop else n+1
        vertices = [fn(i/n,j/k) for j in range(k+1) for i in range(width)]
        faces,uvs = [],[]
        for j in range(k):
            for i in range(n):
                if omit and omit((i+.5)/n,(j+.5)/k):
                    continue
                cells = [(i/n,j/k),((i+1)/n,j/k),((i+1)/n,(j+1)/k),(i/n,(j+1)/k)]
                uvs.extend(cells[::-1] if flip else cells)
                a = i+j*width
                b = (i+1)%width+j*width
                face = (a,b,b+width,a+width)
                faces.append(face[::-1] if flip else face)
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.materials.append(m)
        mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
        uv = mesh.uv_layers.new(name='Panel')
        uv.data.foreach_set('uv',[v for xy in uvs for v in xy])
        o = self.add(name,mesh)
        if thick:
            wall = o.modifiers.new('Folded edge','SOLIDIFY')
            wall.thickness = thick
            if m != self.cloth:
                bevel = o.modifiers.new('Polish','BEVEL')
                bevel.width = thick*.34
                bevel.segments = 3
                bevel.angle_limit = .64
        return o

    def wire(self,name,paths,mat,r=.0016):
        c = bpy.data.curves.new('Hollow • '+name,'CURVE')
        c.dimensions = '3D'
        c.bevel_depth = r
        c.bevel_resolution = 2
        c.use_fill_caps = True
        for pts in paths:
            line = c.splines.new('POLY')
            line.points.add(len(pts)-1)
            line.points.foreach_set('co',[a for p in pts for a in (*p,1)])
        c.materials.append(mat)
        return self.add(name,c)

    def band(self,name,fn,vs,m,r,n=130):
        self.wire(name, [[fn(i/n,v) for i in range(n+1)] for v in vs],m,r)

    def studs(self,name,points,rad,mat):
        # One editable mesh for each row of fasteners.
        import bmesh
        from mathutils import Matrix
        bm = bmesh.new()
        bm.loops.layers.uv.new('Fasteners')
        for pt in points:
            bmesh.ops.create_icosphere(bm,subdivisions=2,radius=rad,matrix=Matrix.Translation(pt),calc_uvs=True)
        data = bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        data.materials.append(mat)
        data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
        self.add(name,data)


    def helm(self):
        self.parent = self.add('Bascinet • pivot',None)
        self.parent.empty_display_size = .056
        self.parent.location = (-.005,-.094,1.809)
        self.parent.scale = (.876,.883,.832)
        self.parent.rotation_euler = (.681,-.135,.049)
        # A deep open arch. The cheek plates and the aperture are one shell,
        # with a second, light-absorbing inner wall recessed behind the lip.
        def arch(v):
            return .009 + .917 * max(0,sin(v*pi))**.347 * (.713+.407*v)
        def cut(angle,v):
            w = .111 + .013*sin(pi*v)+.005*v
            depth = .146 + .013*sin(pi*v)
            front = max(0,cos(angle))
            return (w*sin(angle), .005-depth*cos(angle)-.014*front**9*(1-v)**3,
                    -.112+.205*v-.041*max(0,-cos(angle))**3*(1-v))
        def shell(u,v):
            return cut(arch(v)+(tau-2*arch(v))*u,v)
        self.patch('Open bevor • cheeks and nape',shell,self.steel,144,84,.006)
        def lining(u,v):
            a = arch(v)*(2*u-1)
            x,y,z = cut(a,v)
            f = sin(pi*v)**.5 * (1-(2*u-1)**2)
            return (x*.903,y+.042+.081*f,z*.901)
        self.patch('Void • recessed lining',lining,self.void,80,84,0)
        def throat(u,v):
            a = u*tau
            return (.089*sin(a),.004-.115*cos(a),-.153+.244*v)
        self.patch('Cavity • unlit throat',throat,self.void,90,17,.003,True)
        def throat_floor(u,v):
            a = u*tau
            return (.101*(.001+.999*v)*sin(a),.01-.122*(.001+.999*v)*cos(a),-.086)
        self.patch('Lip • lining',throat_floor,self.void,64,2,0,True,True)
        def lip(u,v):
            side = 1 if u<.5 else -1
            t = .5-.5*cos(u*tau)
            a = side*(arch(t)+v*.075)
            x,y,z = cut(a,t)
            return (x*1.006,y*1.017,z)
        def reveal(u,v):
            x,y,z = lip(u,0)
            return (x*(1-.136*v), y+.048*v, z*(1-.124*v))
        self.patch('Helm • inner return',reveal,self.inlay,224,15,.002,True,True)
        self.band('Rebated iron reveal',reveal,[.196],self.steel,.0021,216)
        self.band('Internal channel',reveal,[.62],self.soot,.0028,216)
        self.studs('Interior pin heads',[reveal(i/28,.496) for i in range(28)],.00231,self.steel)
        self.band('Shadowed interior edge',reveal,[.846],self.soot,.0015,224)
        self.band('Turned edge of opening',lip,[0],self.pale,.0037,256)
        self.band('Inlaid wire',lip,[.98],self.bronze,.00135,256)
        self.band('Engraved arch',lip,[1.43],self.soot,.0013,256)
        self.studs('Cheek rivets',[lip(u,2.3) for u in (.075,.143,.247,.325,.38,.62,.675,.753,.857,.925)],.0034,self.bronze)

        # Damascened cheek plates. The long cusps parallel the open arch.
        for s in (-1,1):
            def cheek(u,v):
                q = .055+.693*v
                angle = arch(q)+.201+u*(.41+.64*v)
                x,y,z = cut(s*angle,q)
                flare = 1 + .014+.042*sin(pi*v)**.78*sin(pi*u)**.8
                return x*flare,y*flare,z+.022*u**3
            self.patch('Temple • plated cheek',cheek,self.steel,56,26,.0026,flip=s<0)
            curls, grooves = [], []
            for j in range(2):
                def rib(t):
                    return .061+.149*j+.42*t*t,.018+.921*t
                curls.append([cheek(*rib(i/48)) for i in range(49)])
                grooves.append([cheek(rib(i/48)[0]+.045,rib(i/48)[1]) for i in range(49)])
            self.wire('Temple • hammered relief',curls,self.pale,.0019)
            self.wire('Temple • cut lines',grooves,self.inlay,.0013)
            self.wire('Temple • arch',[[cheek(0,j/42) for j in range(43)],
                     [cheek(1,j/42) for j in range(43)]],self.bronze,.00176)

        # Two low, sharply pointed lames under the chin.
        for j in range(2):
            def chin(u,v):
                a = tau*u
                t = j-v
                f = max(0,cos(a))
                w = .122-.008*t
                d = .153-.011*t+.024*f**10
                z = -.121-.034*t-.02*f**6-.026*max(0,-cos(a))**4
                return (w*sin(a),.005-d*cos(a),z)
            self.patch('Bevor lame',chin,self.steel,160,12,.004,True)
            self.band('Bevor roll',chin,[0],self.pale,.0025)
            self.band('Bevor groove',chin,[.214],self.soot,.00092)
            self.band('Chin • rolled fillet',chin,[.272],self.bronze,.00098)
            self.studs('Collar studs',[chin(i,.36) for i in (.08,.125,.2,.27,.37,.63,.73,.8,.875,.92)],.0036,self.bronze)

        # Skull under the hinged visor. Narrow rib continuing over the nape.
        def bowl(u,v):
            a = tau*u
            t = v*1.568
            groove = .006*exp(-abs(sin(7*a))*3)*sin(pi*v)
            w,d = (.124+groove)*cos(t),(.158+groove)*cos(t)
            return (w*sin(a),.008+.032*v-d*cos(a),.084+.119*sin(t)+.014*v**4)
        self.patch('Fluted skull',bowl,self.steel,192,36,.005,True)
        self.band('Tail seam',bowl,[.011,.08],self.pale,.0022)
        # A low medial ridge over the skull. It follows the vault of the
        # head and trails just past the nape.
        def comb(u,v):
            a = (u-.5)*pi
            t = 1-abs(2*u-1)
            y = .008+.032*t+.159*sin(a)+.023*v*cos(a)
            z = .084+.119*cos(a)+.014*t**4+(.012+.006*sin(pi*u))*cos(a)*v
            return (.005*(1-v),y,z)
        self.patch('Skull • low comb',comb,self.steel,128,9,.005)
        self.band('Crest rim',comb,[1],self.pale,.0025)
        self.band('Crest groove',comb,[.26],self.inlay,.00094)

        # Leave the entire aperture unobscured by sweeping the visor upward.
        # The slots lie on the upward-tilted upper plate, never in the void.
        def visor(u,v):
            a = (u-.5)*pi
            f = max(0,cos(a))
            q = abs(sin(a))
            fold = exp(-q*14)
            d = .187 - .052*v + .023*sin(pi*v)+.014*fold
            w = .14-.01*v+.006*sin(pi*v)
            z = .041+.056*f**.72 + .064*v*(.294+f**.62)+(.013+.011*v)*fold
            z += .002*exp(-abs(sin(a*8))*2.7)*sin(pi*v)
            return (w*sin(a),-.002-d*f,z)
        self.wire('Visor arris',[[visor(start+(end-start)*i/85,level) for i in range(86)]
                for level,start,end in ((0,0,.611),(0,.667,1),(1,0,.254),(1,.294,1))],self.pale,.0031)
        self.band('Visor chase',visor,[.192,.915],self.iron,.0011)
        self.band('Visor channel',visor,[.209],self.soot,.0013)
        self.wire('Median ridge',[[visor(.5,i/40) for i in range(41)]],self.pale,.0021)
        # Punch the vents through the moving plate itself and recess the
        # blackened inner screen behind them. Leave the medial keel solid.
        def cutouts(u,v):
            # A broken lower flange, cut through both skins of the rolled edge.
            broken=max(0.,1.-abs(u-.639)/.029)
            if v<.174*broken**1.34: return True
            if u<.317 and abs(.274-u)<.023 and v>1.-.084*max(0.,1.-abs(.274-u)/.023):return True
            a = (abs(u-.5)-.055)/.039
            if a<0 or a>=9:
                return False
            return .288< a%1 < .659 and .255<v<.785-.018*int(a)
        self.patch('Visor • pierced face',visor,self.steel,368,42,.0043,omit=cutouts)
        def screen(u,v):
            x,y,z = visor(.07+.86*u,.196+.635*v)
            return x*.951,y*.945,z-.003
        self.patch('Visor • shadow behind breaths',screen,self.soot,150,14,.0015)
        self.studs('Visor • brass washers',[visor(u,.143) for u in
            (.078,.14,.234,.345,.439,.561,.766,.86,.922)],.00317,self.bronze)
        for sign in (-1,1):
            def pivot(u,v):
                a = tau*u
                return (sign*(.112+.039*v),-.003+.029*cos(a),.054+.029*sin(a))
            self.patch('Visor • axle band',pivot,self.steel,64,5,.003,True,sign<0)
            self.band('Pivot rings',pivot,[.86],self.pale,.0021)
            def cap(u,v):
                a = tau*u
                r = .0289*(1-.999*v)
                return sign*(.151+.007*v),-.003+r*cos(a),.054+r*sin(a)
            self.patch('Visor • hinge plate',cap,self.iron,64,8,.002,True,sign<0)
            self.band('Pivot • rolled lip',cap,[.14],self.bronze,.00178)
            self.band('Pivot • channel',cap,[.293],self.inlay,.0011)
            self.studs('Pivot • pin',[cap(0,.994)],.0102,self.silver)
        self.parent = self.root


    def half_mantle(self):
        # The front corner is pulled in at the fastening. The fabric opens
        # out over the shoulder cap, then disappears under the back train.
        def wool(u,v):
            spread = .93+.126*sin(pi*v)
            a = -.026+v*(pi+.613)-.446*u**1.7*(1-v)**2
            fold = tau*(3.2*u+.516*sin(4*v+.73*u)+.323*v)
            seam = .008*cos(fold)+.0026*cos(2*fold+.74)+.0019*sin(4*fold-.823)
            warp = 1-.78*exp(-((u-.15)/.205)**2-(v/.14)**2)
            r = .18+seam*warp-.048*(2*u-1)**2
            # Clear the rear ridge of the pauldron through the deepest fold.
            overplate = exp(-((u-.65)/.32)**2-((v-.699)/.217)**2)
            r += .024*overplate
            x = -.103-.263*u*spread-.003*max(0,sin(a))**2-.005*sin(fold)
            x += .087*max(0,-cos(a))**2*u - .009*overplate
            y = -.005-r*cos(a)-.018*(1-v)**4+.031*u**4*max(0,cos(a))
            z = 1.554 + r*sin(a) - (.097+.065*max(0,sin(a)))*u**4 - .03*(1-u)**3
            z -= (.018+.063*u)*max(0,-cos(a))**3
            # Ravelled edge and two deep bites through the old gold braid.
            bite = sum(height*exp(-((u-pos)/radius)**2) for pos,radius,height in (
                     (.373,.012,.016),(.427,.018,.010),(.748,.034,.032),(.803,.009,.012)))
            z += (bite+.0021*sin(271*u)+.001*sin(491*u))*exp(-v*16.)
            return x,y,z
        self.patch('Half mantle • wool',wool,self.cloth,108,86,.0034,flip=True)
        def edge(u,v):
            x,y,z = wool(u,v)
            a = -.026+v*(pi+.613)-.446*u**1.7*(1-v)**2
            return x,y-.0019*cos(a),z+.0019*sin(a)
        self.wire('Mantle • bound selvedge',[[edge(u,j/164) for j in range(165)]
                     for u in (.018,.975)],self.linen,.0032)
        self.band('Mantle • lower hem',edge,[.003,.022],self.linen,.002)
        self.band('Mantle • faded couching',edge,[.014],self.thread,.00096)
        self.wire('Mantle • whip stitch',[[edge(u,j/174),edge(u+.009,(j+1)/174)]
                 for u in (.048,.934) for j in range(3,172,2)],self.thread,.00086)
        # Broken herringbone braid sewn round the turned edge.
        self.wire('Mantle • chevron stitching',[
             [edge(.232+(j+t*.5)*.0132,.033+.027*(1-abs(t-1))) for t in range(3)]
                 for j in range(54) if j not in (17,18,42,51)],self.thread,.00093)
        self.band('Mantle • drawn thread',edge,[.068],self.linen,.00117)
        rng=Random(6282)
        yarn=[]
        for i in range(190):
            u=rng.uniform(.218,.991)
            x,y,z=edge(u,.003)
            length=rng.uniform(.001,.012)*(.91+.65*sin(28*u))
            drift=rng.uniform(-.004,.004)
            yarn.append([(x,y,z+.002),(x-.001,y-.00092,z-length*.55),
                         (x+drift,y-.0014,z-length)])
        self.wire('Mantle • loose ends',yarn,self.cloth,.00048)
        x0,y0,z0 = edge(.147,.058)
        def clasp(x,z,h):
            return (x0+x,y0-.028-h+.157*x,z0+z)
        self.studs('Clasp • catch',[(x0,y0-.007,z0)],.024,self.iron)
        self._rose(clasp,.039,'Mantle clasp')
        self.studs('Shoulder • pins',[edge(.124,.068),edge(.138,.005)],.004,self.bronze)


    def mantle(self):
        rnd = Random(1432)
        def fray(n, tears, depth):
            # A few deep, narrow splits surrounded by lighter edge wear.
            rag = [rnd.uniform(-.014,.016) for _ in range(n+1)]
            for scale in (1,.47,.16):
                for _ in range(tears):
                    centre = rnd.randrange(1,n)
                    width = rnd.randint(1,max(2,int(.018*n)))
                    amount = rnd.uniform(.41,1)*depth*scale
                    for i in range(max(0,centre-width),min(n+1,centre+width+1)):
                        rag[i] += amount*(1-abs(i-centre)/width)**1.4
            return rag

        import Threadbare
        cape = Threadbare.train(self)

        # Embroidered vacant lancets on the back are sewn into the cloth
        # coordinates so they follow the folds across the shoulder blades.
        def embroidery(u,v):
            x,y,z = cape(u,v)
            return (x,y+.0019,z)
        arches = []
        for scale in (1,.83):
            for s in (-1,1):
                seam = []
                for i in range(81):
                    t = i/80
                    height = .73 + .131*scale*(2*t-1)
                    width = scale*(.14*sin(t*pi)**.48)*(.64+.52*t)
                    seam.append(embroidery(.5+s*width,height))
                arches.append(seam)
        for angle in (i*tau/7. for i in range(7)):
            arches.append([embroidery(.5+.035*(cos(a)+1.15)*cos(angle)-.035*sin(a)*sin(angle),
                        .731+.018*(cos(a)+1.15)*sin(angle)+.018*sin(a)*cos(angle))
                        for a in (i*tau/64 for i in range(65))])
        self.wire('Broken embroidery • coronation train',arches,self.thread,.00177)

        # Irregular clumps of broken fibres along the low edge.
        def yarn(fn,n,length,depth):
            threads = []
            for i in range(n):
                u = rnd.random()
                x,y,z = fn(u,.003)
                drop = length*rnd.uniform(.15,1)
                for j in range(rnd.randint(1,3)):
                    drift = rnd.uniform(-.011,.007)
                    threads.append([(x+j*.001+drift*k/7+.0012*sin(.8*k+j),
                                     y+depth+.001*sin(k+u*40),z-k*drop/7) for k in range(8)])
            self.wire('Pulled threads',threads,self.cloth,.00074)


        # A pair of independent front panels gathered under the waist belt,
        # with the old billet hanging loose over the left side.
        for sign in (-1,1):
            n_panel = 74
            ripped = fray(n_panel,3,.057)
            def panel(u,v):
                t = 1-v
                end = .587+.092*u+.034*sign + .023*sin(9*u+sign) + ripped[round(u*n_panel)]
                z = 1.143*v+end*t
                x = .003 + u*(.077+.027*t) + t**2*(.03+.013*sin(v*4+sign))
                x = sign*x-.039*t**3
                r = .018*t+.005*sin(v*pi)
                y = -.156-.102*(1-exp(-t*19))+.092*(1-v**3)*abs(x)
                y += r*(sin(10*u+.72*sin(6*v))+ .28*cos(18*u+4*v))
                y += .049*t**2 * sin(3*v+sign)
                return (x,y,z)
            self.patch('Scalloped tabard',panel,self.cloth,n_panel,44,.0015,flip=sign<0)
            yarn(panel,45,.027,0)
            self.wire('Tabard • drawn threads',[[panel(u,j/92) for j in range(6,92)]
                                    for u in (.06,.117,.89,.95)],self.thread,.0011)
            self.wire('Tabard • running stitch',[[panel(.17,j/200),panel(.17,(j+1)/200)]
                                    for j in range(22,199,3)],self.thread,.00065)



    def _rose(self,seat,radius,title,count=8):
        """Raised mullions over a recessed black niello foil.

        The seat maps a disk onto a curved plate. Positive relief points
        out of the harness, and the arch roots enter the central boss.
        """
        def polar(angle,r,z):
            return seat(radius*r*sin(angle),radius*r*cos(angle),radius*z)

        def disk(u,v):
            r = 1-.999*v
            return polar(u*tau,r,.021+.048*r**8)
        self.patch(title+' • dark foil',disk,self.inlay,104,14,.002,True,True)
        def frame(u,v):
            r = .777+.221*v
            return polar(u*tau,r,.081+.068*sin(pi*v)**.66+.022*cos(u*tau*count*2)*sin(pi*v))
        self.patch(title+' • cast rim',frame,self.steel,144,8,.002,True)
        self.band(title+' • damascene',frame,[.13,.88],self.silver,radius*.023)
        self.band(title+' • fretted rim',frame,[.48],self.bronze,radius*.018)
        bars,foils,hearts,stones = [],[],[],[]
        step = tau/count
        for i in range(count):
            a = i*step
            for width,height,depth,bag in ((.47,.75,.106,bars),(.32,.653,.078,foils)):
                path = []
                for k in range(61):
                    v = .5-.5*cos(tau*k/60)
                    da = width*step*max(0,sin(pi*v))**.67*(1-.34*v)
                    path.append(polar(a+(da if k<30 else -da),.166+(height-.166)*v,depth+.022*v))
                bag.append(path)
            # Small trefoils sit between the ribs of the large window.
            petals = []
            for k in range(37):
                b = tau*k/36
                r = (.087+.014*cos(3*b))
                x = (.635+r*cos(b))*sin(a+.5*step)+r*sin(b)*cos(a+.5*step)
                z = (.635+r*cos(b))*cos(a+.5*step)-r*sin(b)*sin(a+.5*step)
                petals.append(seat(x*radius,z*radius,.094*radius))
            hearts.append(petals)
            stones.append(polar(a+.5*step,.882,.164))
        self.wire(title+' • pointed arches',bars,self.silver,radius*.026)
        self.wire(title+' • paired fillets',foils,self.bronze,radius*.0147)
        self.wire(title+' • trefoil',hearts,self.pale,radius*.018)
        self.studs(title+' • pinned rim',stones,radius*.036,self.bronze)
        def centre(u,v):
            r = .209*(1-.996*v)*(1+.095*cos(count*u*tau))
            return polar(u*tau,r,.116+.135*v+.033*sin(pi*v))
        self.patch(title+' • centre',centre,self.steel,80,8,radius*.023,True,True)
        self.band(title+' • gilt rose',centre,[.106,.41],self.bronze,radius*.027)
        self.studs(title+' • central stud',[polar(0,0,.211)],radius*.069,self.silver)



    def leatherwork(self):
        # Creased chest strap supporting the mantle over the breast. The
        # return runs round the side of the harness just above the belt.
        def strap(u,v):
            x = -.153+.331*v
            z = 1.562-.394*v
            # Shoulder, projecting keel, waist.
            y = -.202+.017*v-.02*sin(v*pi)+.142*v**5+.029*exp(-(v/.097)**2)
            return (x+.014*(2*u-1),y-.0025*cos(2*pi*u)+.018*v**3*(2*u-1),
                    z+.014*(2*u-1))
        self.patch('Baldric • oxhide',strap,self.leather,18,105,.0054,flip=True)
        self.wire('Baldric • welt',[[strap(u,i/112) for i in range(113)]
                      for u in (.044,.954)],self.iron,.0014)
        self.wire('Baldric • linen stitch',[[strap(u,j/214),strap(u,(j+1)/214)]
                      for u in (.119,.881) for j in range(1,213,2)],self.thread,.00058)
        self.studs('Baldric • holes',[strap(.5,k/100) for k in range(11,72,5)],.00234,self.inlay)
        self.studs('Baldric • lower tacks',[strap(u,v) for u in (.217,.792) for v in (.873,.972)],
                   .0036,self.bronze)
        def buckle(t,u):
            x,y,z=strap(u,t)
            return x,y-.005,z
        self.wire('Baldric • plain frame',[
             [buckle(.411+.041*cos(t*tau/44),.5+.71*sin(t*tau/44)) for t in range(45)],
             [buckle(.367,.5),buckle(.411,.5),buckle(.458,.5)]],self.bronze,.00337)
        for end in (.314,.509):
            def loop(u,v):
                x,y,z=strap(u,end+.025*v)
                return x,y-.004-.002*sin(pi*u),z
            self.patch('Baldric • leather keeper',loop,self.leather,12,4,.0038,flip=True)
            self.band('Keeper • rolled edge',loop,[0,1],self.iron,.00095)
        for side in (-1,1):
            # Adjustable keepers sit below each elbow and on the greaves.
            for name,cx,cy,cz,w,d in (
                ('Arm',.321,-.151+.018*side+.093,1.171,.064,.069),
                ('Leg',.156,.057*side*.92,.232,.053,.065)):
                def binding(u,v):
                    a = tau*u
                    rise = .024*(v-.5)
                    slope = .51 if name=='Arm' else -.074
                    r = .0011*cos(3*a+side)
                    return (side*(cx+(w+r)*sin(a)),cy+rise*slope-(d+r)*cos(a),
                            cz+rise-.004*cos(a))
                self.patch(name+' • buckled strap',binding,self.leather,88,5,.004,True,side<0)
                self.band(name+' • turned strap edge',binding,[.073,.912],self.iron,.00108)
                self.studs(name+' • copper pins',[binding(u,.5) for u in (.013,.083,.254,.369)],
                           .003,self.bronze)
                self.wire(name+' • strap buckle',[
                      [binding(.168+.051*cos(t*tau/36),.5+.69*sin(t*tau/36)) for t in range(37)],
                      [binding(.115,.5),binding(.217,.5)]],self.bronze,.0023)


    def fitted_pose(self):
        """Set the armour on a relaxed contrapposto in its bind space.

        The forearm and hand roll about the centre of the couter. There
        are no scaling transforms on separate finger plates or knee cops.
        """
        bpy.context.view_layer.update()
        root_inv = self.root.matrix_world.inverted()
        def smooth(x):
            x = np.clip(x,0.,1.)
            return x*x*(3-2*x)

        def shape(points,kind):
            x,y,z = points.T.copy()
            if kind in ('arm','rivets','forearm','elbow','upper'):
                outer = np.ones(len(x)) if kind!='rivets' else ((abs(x)>.23)&(z>.831)).astype(float)
                # The unsupported hand hangs lower. The other elbow
                # articulates inwards to carry its gauntlet across the belt.
                right = (x>0)*outer
                t = smooth((1.322-z)/.142)*right
                if kind=='upper':
                    t = np.zeros(len(x))
                elif kind=='elbow':
                    t = .439*right
                elif kind=='forearm':
                    t = right
                bend, swing = -1.019*t, -1.011*t
                dx,dy,dz = x-.303,y+.022,z-1.255
                forward = dy*np.cos(bend)-dz*np.sin(bend)
                vertical = dz*np.cos(bend)+dy*np.sin(bend)
                x = .303+dx*np.cos(swing)-forward*np.sin(swing)
                y = -.022+dx*np.sin(swing)+forward*np.cos(swing)
                z = 1.255+vertical
                hang = (x<0)*outer*smooth((1.474-z)/.538)
                z -= .059*hang
                y += .071*hang
                x += .018*hang
            if kind in ('leg','rivets'):
                foot = smooth((.932-z)/.53)
                right = (x>0)*foot
                left = (x<0)*foot
                angle = .16*right-.086*left
                dx = x-np.sign(x)*.156
                x = x+dx*(np.cos(angle)-1)-y*np.sin(angle)+.044*right
                y = y*np.cos(angle)+dx*np.sin(angle)+.064*right-.019*left
            # Settle over the left leg, yaw the chest a few degrees
            # against the pelvis and release the weight-bearing shoulder.
            hip = smooth(z/.946)
            lean = smooth((z-1.04)/.704)
            tx = -.032*hip+.017*lean
            turn = -.075*lean+.032*(hip-lean)
            z -= .019*x*lean+.008*lean
            y -= .041*lean*lean
            x,y = x*np.cos(turn)-y*np.sin(turn)+tx,y*np.cos(turn)+x*np.sin(turn)
            return np.stack([x*.921,y*.975,z],axis=1)

        for o in self.collection.objects:
            if o.parent!=self.root:
                continue
            if o.type=='EMPTY':
                o.location=shape(np.array([o.location]),'head')[0]
                o.rotation_euler.z-=.09
                continue
            if o.type not in ('MESH','CURVE'):
                continue
            name = o.name
            if name.startswith(('Couter','Fan |')):
                z0 = (root_inv@o.matrix_world@Vector(o.bound_box[0])).z
                if z0<.82:
                    kind = 'leg'
                elif 'slide' in name:
                    kind = 'forearm' if z0<1.244 else 'upper'
                else:
                    kind = 'elbow'
            elif name.startswith(('Rerebrace','Madder')):
                kind = 'upper'
            elif name.startswith(('Cuff','Vambrace','Gauntlet','Liner','Finger',
                                   'Gadling','Hollow • Arm')):
                kind = 'forearm'
            elif name.startswith('Padded arm'):
                kind = 'arm'
            elif name.startswith(('Sabatons','Leather shoe','Outsole','Welt','Stitched welt',
                    'Boot neck','Joint padding','Greave','Ankle','Backstrap','Cuisses','Poleyn',
                    'Greywater | clay','Instep roll','Hollow • Leg')):
                kind = 'leg'
            elif name.startswith(('Latten | rivet heads','Fan |')):
                kind = 'rivets'
            else:
                kind = 'torso'
            if o.data.users>1:
                o.data = o.data.copy()
            matrix = np.array(root_inv@o.matrix_world)
            inverse = np.linalg.inv(matrix)
            blocks = [(o.data.vertices,3)] if o.type=='MESH' else [(p.points,4) for p in o.data.splines]
            for verts,nd in blocks:
                coords = np.empty((len(verts),nd),'f')
                verts.foreach_get('co',coords.ravel())
                local = coords[:,:3]@matrix[:3,:3].T + matrix[:3,3]
                result = shape(local,kind)
                coords[:,:3] = result@inverse[:3,:3].T + inverse[:3,3]
                verts.foreach_set('co',coords.ravel())
            if o.type=='MESH':
                o.data.update()


def build():
    import Reliquary
    model = _Armour()
    model.helm()
    model.mantle()
    model.half_mantle()
    model.leatherwork()
    model.fitted_pose()
    Reliquary.weather(model)
    bpy.context.view_layer.update()
    return model.collection,model.root
