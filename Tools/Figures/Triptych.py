"""Build and photograph the three Greywater character concepts in Blender 5.3.

Run from the project root with -b --factory-startup -P Tools/Figures/Triptych.py
and optionally append -- --render --details --fit --pair --rear --scale --chapel --outcasts --armour.
Use --review for 16 samples at full resolution.
Use --draft for test frames, --proof for lighter CPU rendering, or
--stills-only to update selected renders without replacing the Blender file.
"""
import bpy as b
from pathlib import Path
from math import radians, pi
from mathutils import Vector
import sys
import numpy as np

HOME = Path.cwd()
ART = HOME / 'docs/design/characters'
TMP = HOME / 'Saved/Dev/Triptych'
TMP.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HOME / 'Tools/Figures'))
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft = '--draft' in args
proof = '--proof' in args and not draft
dest = TMP if draft else ART
STEM = 'ThreeStrangers-v8'
if __name__ == '__main__':
    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.preferences.filepaths.save_version = 0
    sc = b.context.scene
    sc.name = 'Greywater Vale    /    Three strangers'
    sc.unit_settings.system = 'METRIC'
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 5 if draft else 32
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.denoising_use_gpu = False
    sc.cycles.adaptive_threshold = .028 if draft else .012
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 3
    sc.cycles.sample_clamp_indirect = 4
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = -.53
    sc.world = b.data.worlds.new('Linen skylight')
    sc.world.color = (.155, .184, .222)
    if '--gpu' in args:
        prefs = b.context.preferences.addons['cycles'].preferences
        try:
            prefs.compute_device_type = 'OPTIX'
            prefs.refresh_devices()
            if any(d.type == 'OPTIX' for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == 'OPTIX'
                sc.cycles.device = 'GPU'
        except (TypeError, RuntimeError):
            pass


def group(name):
    coll = b.data.collections.new(name)
    sc.collection.children.link(coll)
    return coll


def prop(coll, data, pos, name=None, target=None):
    obj = b.data.objects.new(name or data.name, data)
    coll.objects.link(obj)
    obj.location = pos
    if target is not None:
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj


def geometry(coll, name, vertices, faces, mat):
    me = b.data.meshes.new(name)
    me.from_pydata(vertices, [], faces)
    me.materials.append(mat)
    me.update()
    return prop(coll, me, (0,0,0))


def board(mat, tint, bright=1.):
    nodes = mat.node_tree.nodes
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (320, 0)
    paint = nodes.new('ShaderNodeEmission')
    paint.inputs[0].default_value = (*tint, 1)
    paint.inputs[1].default_value = bright
    mat.node_tree.links.new(paint.outputs[0], output.inputs[0])
    return paint


def atmosphere():
    # Camera-visible cyclorama. A little mottling remains behind the silhouettes.
    m = b.data.materials.new('Scumbled ash')
    ink = board(m, (1, 1, 1))
    nodes = m.node_tree.nodes
    wire = m.node_tree.links.new

    def node(kind, x, y):
        n = nodes.new('ShaderNode' + kind)
        n.location = (x,y)
        return n

    def calc(op, a, c, x, y):
        n = node('Math', x, y)
        n.operation = op
        for i, k in enumerate((a,c)):
            if isinstance(k,(float,int)):
                n.inputs[i].default_value = k
            else:
                wire(k,n.inputs[i])
        return n.outputs[0]

    geo = node('NewGeometry', -1660, 200).outputs['Position']
    dist = node('VectorMath', -1380, 200)
    dist.operation = 'MULTIPLY'
    wire(geo, dist.inputs[0])
    dist.inputs[1].default_value = (.245, 0., .39)
    radius = node('VectorMath', -1160, 200)
    radius.operation = 'DISTANCE'
    wire(dist.outputs[0], radius.inputs[0])
    radius.inputs[1].default_value = (0, 0, .538)
    cloud = node('TexNoise', -1450, -140)
    wire(geo, cloud.inputs[0])
    for key, v in [('Scale',1.25), ('Detail',8.), ('Roughness',.72), ('Distortion',.35)]:
        cloud.inputs[key].default_value = v
    grain = node('TexNoise', -1450, -560)
    wire(geo, grain.inputs[0])
    grain.inputs['Scale'].default_value = 380.
    fine = calc('MULTIPLY',grain.outputs[0],.062,-1160,-495)
    coarse = calc('MULTIPLY',cloud.outputs[0],.43,-1160,-160)
    texture = calc('ADD',coarse,fine,-955,-185)
    depth = calc('ADD',radius.outputs[1],texture,-770,200)
    pigment = node('ValToRGB',-445,180)
    ramp = pigment.color_ramp
    ramp.elements[0].position = .23
    ramp.elements[0].color = (.38, .37, .329, 1)
    ramp.elements[1].position = 1.
    ramp.elements[1].color = (.048, .054, .068, 1)
    ramp.elements.new(.80).color = (.139, .162, .18, 1)
    ramp.interpolation = 'EASE'
    wire(depth,pigment.inputs[0])
    wire(pigment.outputs[0],ink.inputs[0])
    m.diffuse_color = (.19,.20,.22,1)
    backdrop = geometry(studio,'Linen', [(-10,2,-.5),(10,2,-.5),(10,2,8),(-10,2,8)],[(0,1,2,3)],m)
    m.cycles.emission_sampling = 'NONE'
    for flag in ('diffuse','glossy','transmission','shadow'):
        setattr(backdrop,'visible_' + flag,False)

    ground = b.data.materials.new('Weathered slate')
    ground.diffuse_color = (.041,.037,.035,1)
    nodes = ground.node_tree.nodes
    wire = ground.node_tree.links.new
    p = nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = .71
    p.inputs['Specular IOR Level'].default_value = .10
    grain = node('TexNoise', -920, -320)
    grain.inputs['Scale'].default_value = 95
    grain.inputs['Detail'].default_value = 6.
    cloud = node('TexNoise', -920, 100)
    cloud.inputs['Scale'].default_value = 6
    cloud.inputs['Detail'].default_value = 9.
    pos = node('NewGeometry', -1140, 80)
    for n in (grain,cloud):
        wire(pos.outputs[0],n.inputs[0])
    tone = node('ValToRGB',-602,160)
    tone.color_ramp.elements[0].color = (.014,.015,.021,1)
    tone.color_ramp.elements[1].color = (.079,.073,.067,1)
    wire(cloud.outputs[0],tone.inputs[0])
    wire(tone.outputs[0],p.inputs[0])
    bump = node('Bump',-400,-275)
    bump.inputs['Distance'].default_value = .009
    bump.inputs['Strength'].default_value = .36
    wire(grain.outputs['Fac'],bump.inputs['Height'])
    wire(bump.outputs[0],p.inputs['Normal'])
    # Dark falloff in the space directly beneath the inscriptions.
    y = node('SeparateXYZ',-600,-660)
    wire(pos.outputs[0],y.inputs[0])
    fade = node('MapRange',-350,-660)
    fade.interpolation_type = 'SMOOTHSTEP'
    fade.inputs[1].default_value = -1.45
    fade.inputs[2].default_value = .30
    wire(y.outputs[1],fade.inputs[0])
    charcoal = node('Emission',-30,-560)
    charcoal.inputs[0].default_value = (.016,.017,.022,1)
    blend = node('MixShader',400,160)
    wire(fade.outputs[0],blend.inputs[0])
    wire(charcoal.outputs[0],blend.inputs[1])
    wire(p.outputs[0],blend.inputs[2])
    output = nodes.get('Material Output')
    output.location = (670,160)
    wire(blend.outputs[0],output.inputs[0])
    ground.cycles.emission_sampling = 'NONE'
    geometry(studio,'Flagstone', [(-10,-12,0),(10,-12,0),(10,2,0),(-10,2,0)],[(0,1,2,3)],ground)


def light(name, pos, target, power, width, height, color):
    data = b.data.lights.new(name,'AREA')
    data.energy = power
    data.shape = 'RECTANGLE'
    data.size = width
    data.size_y = height
    data.color = color
    return prop(studio,data,pos,target=target)


def camera(name, pos, target, width):
    data = b.data.cameras.new(name)
    data.type = 'ORTHO'
    data.ortho_scale = width
    data.passepartout_alpha = 1.
    return prop(studio,data,pos,target=target)

def lettering(xs, titles, levels):
    # Set the card in camera coordinates. Outlines keep the file self-contained.
    font = Path('C:/Windows/Fonts/BASKVILL.TTF')
    face = b.data.fonts.load(str(font)) if font.exists() else b.data.fonts[0]
    m = b.data.materials.new('Pale gold leaf')
    m.diffuse_color = (.94,.78,.54,1)
    board(m, (1.,.81,.54), 1.8)
    m.cycles.emission_sampling = 'NONE'

    def dress(ob):
        ob.parent = front
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        ob.visible_transmission = False

    def title(i, words, size, space, y):
        data = b.data.curves.new('Inscription','FONT')
        data.font = face
        data.body = words
        data.align_x = data.align_y = 'CENTER'
        data.size = size
        data.space_character = space
        tmp = prop(captions,data,(0,0,0))
        b.context.view_layer.update()
        mesh = b.data.meshes.new_from_object(tmp.evaluated_get(b.context.evaluated_depsgraph_get()))
        b.data.objects.remove(tmp,do_unlink=True)
        b.data.curves.remove(data)
        mesh.materials.append(m)
        dress(prop(captions,mesh,(xs[i],y,-1),words))

    for i in range(3):
        title(i, titles[i], .092, 1.17, -1.468)
        title(i, f'{levels[i]:.2f} m', .074, 1.12, -1.581)
        for side in (-1,1):
            verts = [(xs[i]+side*u, -1.585+v, -1) for u,v in
                     [(.17,-.0019),(.367,0),(.17,.0019),(.146,0),(.154,-.005),(.162,0),(.154,.005)]]
            dress(geometry(captions, 'Hairline', verts, [(0,1,2),(3,4,5,6)],m))
    if font.exists():
        b.data.fonts.remove(face)


def reference(names):
    with b.data.libraries.load(str(ART/'HighWynd-v4.blend'),link=False) as (_, lib):
        lib.collections = names
    for col in lib.collections:
        sc.collection.children.link(col)
    return [(col,next(o for o in col.objects if 'Model' in o)) for col in lib.collections]


def extent(col):
    # Evaluate actual surface vertices, including bevels and curve ends.
    dg = b.context.evaluated_depsgraph_get()
    lo, hi = np.full(3,np.inf), np.full(3,-np.inf)
    verts = 0
    for o in col.all_objects:
        if o.hide_render or o.type not in ('MESH','CURVE','SURFACE','FONT'):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        try:
            if not me or not len(me.vertices):
                continue
            xyz = np.empty((len(me.vertices),3),dtype=np.float32)
            me.vertices.foreach_get('co',xyz.ravel())
            t = np.array(ev.matrix_world,dtype=np.float32)
            for p in xyz, t:
                if not np.isfinite(p).all():
                    raise ValueError(o.name)
            world = xyz @ t[:3,:3].T + t[:3,3]
            lo = np.minimum(lo,world.min(axis=0))
            hi = np.maximum(hi,world.max(axis=0))
            verts += len(xyz)
        finally:
            ev.to_mesh_clear()
    if verts < 1000 or hi[2]-lo[2]<.1:
        raise ValueError(col.name)
    return lo, hi, verts


def inspect_meshes(col):
    # Filled panels keep their tailored UVs. Older procedurally shaded or
    # turned pieces get local box mapping in metres, with explicit seams.
    seen = set()
    faces = 0
    discontinuities = 0
    mismatches = 0
    for ob in col.all_objects:
        if ob.type != 'MESH' or ob.data in seen:
            continue
        me = ob.data
        seen.add(me)
        n = len(me.polygons)
        if not n:
            continue
        if me.validate(verbose=False):
            print('Repaired topology:',me.name)
        faces += n
        m = len(me.loops)
        vertex = np.empty(m,'i')
        edge = np.empty(m,'i')
        start = np.empty(n,'i')
        me.loops.foreach_get('vertex_index',vertex)
        me.loops.foreach_get('edge_index',edge)
        me.polygons.foreach_get('loop_start',start)
        following = np.arange(1,m+1)
        following[np.roll(start,-1)-1] = start
        winding = np.where(vertex<vertex[following],1,-1)
        count = np.bincount(edge)
        wrong = np.flatnonzero((count==2) & (np.bincount(edge,winding)!=0))
        if wrong.size:
            mismatches += wrong.size
            print('CHECK WINDING',me.name,wrong.size)
        uv = np.zeros((m,2),'f')
        layer = me.uv_layers.active
        if layer:
            layer.data.foreach_get('uv',uv.ravel())
        else:
            layer = me.uv_layers.new(name='Workshop')
        if not np.isfinite(uv).all():
            raise ValueError(me.name)
        u,v = uv.astype('d').T
        area = np.add.reduceat(u*v[following] - v*u[following],start)
        missing = (abs(area)<1.e-15)
        if missing.any():
            axes = np.arange(3)
            xyz = np.empty((len(me.vertices),3),'f')
            normal = np.empty((n,3),'f')
            me.vertices.foreach_get('co',xyz.ravel())
            me.polygons.foreach_get('normal',normal.ravel())
            # Select the projection with the largest unsigned planar area.
            axis = np.argmax(abs(normal),axis=1)
            sign = np.sign(normal[np.arange(n),axis])
            poly = np.repeat(np.arange(n),np.diff(np.append(start,m)))
            idx = np.flatnonzero(missing[poly])
            p = poly[idx]
            uv[idx,0] = xyz[vertex[idx],axes[(axis[p]+1)%3]] * sign[p]
            uv[idx,1] = xyz[vertex[idx],axes[(axis[p]+2)%3]]
            layer.data.foreach_set('uv',uv.ravel())
            u,v = uv.astype('d').T
            check = np.add.reduceat(u*v[following]-v*u[following],start)
            if (abs(check)<1.e-15).any():
                print('CHECK AREA',me.name,int((abs(check)<1.e-15).sum()))
        # Match endpoint UVs for each manifold edge, independent of face order.
        k = np.where(winding>0,np.arange(m),following)
        l = np.where(winding<0,np.arange(m),following)
        seams = np.zeros(len(me.edges),dtype=bool)
        me.edges.foreach_get('use_seam',seams)
        for coord in (uv[k,0],uv[k,1],uv[l,0],uv[l,1]):
            delta = np.bincount(edge,coord*winding)
            seams[:len(count)] |= (count==2) & (abs(delta)>1.e-6)
        me.edges.foreach_set('use_seam',seams)
        discontinuities += np.count_nonzero(seams)
    print('AUDIT',col.name,len(seen),'meshes',faces,'faces',discontinuities,
          'seams',mismatches,'winding conflicts',flush=True)


def arrange(col, root, x, angle, height):
    inspect_meshes(col)
    root.rotation_euler.z += radians(angle)
    root.location.x = x
    root.location.y = 0
    lo, hi, _ = extent(col)
    factor = height / (hi[2] - lo[2])
    root.scale *= factor
    root.location.z = (root.location.z - lo[2]) * factor
    root['Height (m)'] = height
    lo, hi, count = extent(col)
    print('SCALE',col.name,lo.round(4),hi.round(4),count,flush=True)
    assert abs(lo[2]) < .0005 and abs(hi[2]-height) < .0005


def render(cam, name, width, height):
    if proof:
        width,height = int(width*.8),int(height*.8)
    sc.camera = cam
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.filepath = str(dest/(name+'.png'))
    b.ops.render.render(write_still=True)



def portraits():
    # The three frames retain their intended vertical field of view when
    # selected in the full landscape scene. Photograph each at 5:6.
    views = [
        ('02   /   Bone and bottle glass',(-1.66,-2.2,1.61),(-1.22,-.08,1.59),.845),
        ('03   /   The last regent',(-.97,-2.95,2.21),(-.04,-.13,2.37),1.158),
        ('04   /   Sackcloth',(1.24,-2.40,1.54),(1.27,-.065,1.59),.871),
        ('05   /   The physician’s grip',(-.41,-2.2,1.56),(-1.16,-.225,1.075),.553),
        ('06   /   Articulated plate',(-.44,-2.85,1.74),(-.035,-.19,1.883),1.022),
        ('07   /   Forearm and harness',(2.94,-2.36,1.347),(1.45,-.128,1.282),.749)]
    views.extend([
        ('09   /   Hood fitting',(1.117,-2.21,1.784),(1.277,-.055,1.774),.42),
        ('10   /   Eye detail',(.799,-2.12,1.789),(1.261,-.144,1.785),.20),
        ('11   /   Physician',(-1.63,-3.04,1.54),(-1.264,-.08,1.346),1.367),
        ('12   /   Headsman',(1.545,-3.12,1.56),(1.287,-.055,1.346),1.367),
        ('13   /   The last watch',(-.714,-6.25,1.673),(-.033,.014,1.401),3.133),
        ('14   /   Gilding and rivets',(1.34,-2.298,1.91),(.117,-.118,1.998),.963),
        ('15   /   Broken plate',(.517,-3.4,2.52),(.097,-.135,2.196),1.124),
        ('16   /   The torn mantle',(1.48,-6.22,1.524),(.068,.016,1.408),3.149)])
    result = []
    for name, pos, target, size in views:
        ob = camera(name,pos,target,size)
        ob.data.sensor_fit = 'VERTICAL'
        result.append(ob)
    return result


def details(views, label='Details', aspect=1.2, panels=3):
    # Keep the renders in scene-linear space until the final sheet.
    w = 416 if draft else (928 if proof else 1120)
    h = int(w*aspect)
    gap = w//125
    total = w*panels + gap*(panels-1)
    pixels = np.full((h,total,4), (.012,.011,.016,1), dtype=np.float32)
    captions.hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = w,h
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_depth = '16'
    for i, shot in enumerate(views):
        sc.camera = shot
        path = TMP / ('%s-%s-%d.exr' % ('draft' if draft else STEM,label,i))
        sc.render.filepath = str(path)
        b.ops.render.render(write_still=True)
        panel = b.data.images.load(str(path))
        block = np.empty(w*h*4,dtype=np.float32)
        panel.pixels.foreach_get(block)
        x = (w+gap)*i
        pixels[:,x:x+w,:] = block.reshape((h,w,4))
        b.data.images.remove(panel)
    card = b.data.images.new('Portraits',total,h,alpha=True,float_buffer=True)
    card.pixels.foreach_set(pixels.ravel())
    card.update()
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    card.save_render(str(dest/(STEM+'-'+label+'.png')), scene=sc)
    b.data.images.remove(card)


def armour():
    yield shots[10]
    yield shots[12]
    sc.frame_set(121)
    try:
        yield shots[13]
    finally:
        sc.frame_set(1)


def fitting():
    # Mask the clothing collection only. Both shots have identical eyes,
    # lens, pose, lighting and exposure.
    hood = cast[2][0].children[Headsman.HeadsmanHood.HOOD]
    try:
        hood.hide_render = True
        yield shots[6]
    finally:
        hood.hide_render = False
    yield shots[6]
    yield shots[7]


# Left to right in both the linked cast and the standalone --scale render.
CENTERS = dict(doctor=-3.11, ripper=-2.014, knight=-.78, angel=.96, mage=2.54, executioner=3.608)
SCALE_SIZE = (3768,1530)
MAGE = 'II   Sorcerer'


def scale_camera():
    light('Far west',(-4.55,-2,3.45),(-3.1,0,1.3),138,1.62,2.22,(1,.86,.73))
    light('Far east',(4.8,-2,3.15),(3.25,0,1.3),205,1.75,2.2,(.94,.92,1))
    light('Hood edge',(3.42,1.09,2.59),(2.54,0,1.47),66,.58,1.38,(.77,.82,1.))
    return camera('08   /   Heights',(.31,-11,1.94),(.31,0,1.385),8.)


def compare():
    # The Wynd figures are linked only into the unsaved comparison frame.
    captions.hide_render = True
    extras = reference(['III   The Watchman', 'II   Lament', MAGE])
    group = dict(doctor=cast[0], ripper=extras[0], knight=cast[1], angel=extras[1],
                 mage=extras[2], executioner=cast[2])
    for role,(col,root) in group.items():
        root.location.x = CENTERS[role]
        print('DATUM',col.name,extent(col)[1][2],flush=True)
    datum = scale_camera()
    render(datum,STEM+'-Scale',*( (1674,680) if draft else SCALE_SIZE ))
    for col,root in extras:
        col.hide_render = True


def outcasts():
    # A second, tighter set of shots for the three revised faces.
    import UnderBells
    cast[0][0].hide_render = True
    (watch,) = reference(['IV   The Watchman | Wynd'])
    revised = [watch,cast[1],cast[2]]
    shots = UnderBells.portraits(sc,revised,studio,captions,group,prop,geometry,board,close=True)
    details(shots,'Outcasts',1.25)
    watch[0].hide_render = True
    cast[0][0].hide_render = False


def turntable():
    # One reversible inspection loop on the three collection roots. Clothing
    # and armour keep their own pivots and no vertex data is animated.
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, 240
    for label, frame in [('Front',1),('Profile',61),('Back',121),('Reverse profile',181)]:
        sc.timeline_markers.new(label,frame=frame)
    for col, root in cast:
        start = root.rotation_euler.z
        for frame, angle in ((1,start),(241,start+2*pi)):
            root.rotation_euler.z = angle
            root.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        action = root.animation_data.action
        action.name = 'Turntable | ' + col.name
        for bag in action.layers[0].strips[0].channelbags:
            for curve in bag.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = 'LINEAR'
        root.rotation_euler.z = start
    sc.frame_set(1)


def prepare():
    for o in studio.objects:
        if o.type in {'LIGHT','CAMERA'}:
            o.hide_set(True)
    for i,(col, root) in enumerate(cast):
        col.name = ('I   /   Plague Doctor','II   /   Hollow Knight','III   /   Executioner')[i]
        root.empty_display_size = .14
        root['Character'] = col.name
        assert len(root.children_recursive)+1 == len(col.all_objects), col.name
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'
            view.shading.show_cavity = True
            view.shading.cavity_type = 'WORLD'
            view.region_3d.view_distance = 5.2
            view.region_3d.view_location = (0,0,1.3)
            view.region_3d.view_perspective = 'CAMERA'
            view.region_3d.view_camera_zoom = -3.
    turntable()


if __name__ == '__main__':
    import Headsman, Hollow, Pestilence
    cast = [Pestilence.build(), Hollow.build(), Headsman.build()]
    names = ['PLAGUE DOCTOR', 'HOLLOW KNIGHT', 'EXECUTIONER']
    heights = [1.95, 2.85, 1.95]
    xs = [-1.30,0,1.30]
    for (col,root), x, a, h in zip(cast,xs,[12,-16,-16],heights):
        arrange(col,root,x,a,h)

    studio = group('IV   /   Portrait studio')
    captions = group('V   /   Scale inscriptions')
    atmosphere()
    light('NW   /   Marbled daylight',(-2.15,-3.1,4.1),(.3,0,1.44),370,2.1,2.85,(1.,.84,.68))
    light('S   /   Cloud',(3.25,-3.75,2.5),(.25,0,1.22),182,2.7,3.6,(.69,.81,1.))
    light('E   /   Edge',(2.62,1.13,3.4),(.06,0,1.41),440,.80,2.82,(.67,.81,1.))
    light('W   /   Lamplight',(-2.71,.82,2.65),(-.65,0,1.34),220,.58,2.72,(1.,.65,.39))
    light('N   /   Skylight',(0,1.,4.6),(0,0,1.1),222,3.4,.62,(.92,.94,1.))
    light('Window   /   Catchlight',(.65,-3.65,1.31),(.1,0,1.75),33,.3,1.9,(1.,.89,.74))
    light('Leadlight   /   Ebony',(-.54,-1.01,1.18),(-1.3,-.26,1.03),16,.174,1.57,(.72,.85,1.))
    front = camera('01   /   Three strangers', (0,-8,2.15), (0,0,1.31), 4.30)
    lettering(xs, names, heights)
    shots = portraits()
    sc.camera = front
    sc.render.resolution_x, sc.render.resolution_y = (1120,896) if draft else (2800,2240)
    sc.render.filepath = '//'+STEM+'.png'
    prepare()
    if not draft and '--stills-only' not in args:
        for img in b.data.images:
            if img.source == 'FILE' and not img.packed_file and img.users:
                img.pack()
        b.ops.wm.save_as_mainfile(filepath=str(dest/(STEM+'.blend')), compress=True)
    if '--review' in args and not draft:
        sc.cycles.samples = 16
        sc.cycles.adaptive_threshold = .017
    if proof:
        sc.cycles.samples = 12
        sc.cycles.adaptive_threshold = .024
    sc.render.use_persistent_data = True
    if '--render' in args or (draft and not set(args).intersection({'--details','--scale','--chapel','--rear','--fit','--pair','--outcasts','--armour'})):
        render(front,STEM,sc.render.resolution_x,sc.render.resolution_y)
    if '--rear' in args:
        sc.frame_set(121)
        render(front,STEM+'-Reverse',*( (1120,896) if draft else (2000,1600) ))
        sc.frame_set(1)
    if '--armour' in args:
        cast[0][0].hide_render = cast[2][0].hide_render = True
        details(armour(),'Armour',1.41)
        cast[0][0].hide_render = cast[2][0].hide_render = False
    if '--fit' in args:
        details(fitting(),'Fitting',1.04)
    if '--pair' in args:
        # Keep the knight's trailing cloak out of the physician's portrait.
        cast[1][0].hide_render = True
        details(shots[8:10],'Pair',1.265,2)
        cast[1][0].hide_render = False
    if '--details' in args:
        details(shots[:3])
        details(shots[3:6],'Workmanship')
    if '--outcasts' in args:
        outcasts()
    if '--scale' in args:
        compare()
    if '--chapel' in args:
        import UnderBells
        shots = UnderBells.portraits(sc,cast,studio,captions,group,prop,geometry,board)
        details(shots,'Chapel',1.34)
