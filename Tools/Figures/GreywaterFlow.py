"""Periodic secondary motion for the bay's studio and game grooms, in metres."""
import numpy as np


# Each lock is attached to the same parent as its skin. Sample the parent's
# motion at the free end, where nodding or rolling has the most leverage.
# Name, parent, approximate tip in bind space, natural frequency (Hz).
TIPS = (
    ('Forelock',    'head',   (-1.30, -.04, 1.94), 3.85),
    ('PollFall',    'head',   (-.94,  -.17, 1.81), 3.30),
    ('ManeHigh',    'neck',   (-.78,  -.21, 1.72), 3.08),
    ('ManeMid',     'neck',   (-.61,  -.22, 1.55), 2.77),
    ('ManeLow',     'neck',   (-.43,  -.23, 1.44), 3.14),
    ('WithersFall', 'barrel', (-.28,  -.21, 1.40), 3.62),
    ('TailTip',     'Switch', (1.16,    .0,  .16), 1.73),
)


def follow(drivers, rate, speed):
    """Solve damped, base-excited springs for one *periodic* stride.

    Work on the unique samples only. Each frequency of the base acceleration
    drives a spring in steady state, including the end-to-start transition.
    There is no settling period, accumulated error or runtime simulation.
    """
    count = len(drivers)
    omega = 2*np.pi*np.fft.rfftfreq(count,1/rate)[:,None,None]
    natural = 2*np.pi*np.array([hz for _,_,_,hz in TIPS])[None,:,None]
    response = omega**2/(natural**2-omega**2+1.36j*natural*omega)
    lag = np.fft.irfft(np.fft.rfft(drivers,axis=0)*response,n=count,axis=0)
    # Keep the fall close to the surface. Lift it slightly as the horse
    # accelerates and delay the ripple progressively down the crest.
    pace = speed/3.96
    breeze = .004+.017*pace
    phase = 2*np.pi*np.arange(count)/count
    result = np.empty_like(lag)
    for i,(name,_,_,_) in enumerate(TIPS):
        x,y,z = lag[:,i].T
        a = phase-.58*i
        wave = .72*np.sin(a)+.28*np.sin(2*a+.44*i)
        if name=='Forelock':
            offset = (.17*x-.30*breeze, .56*y+.62*breeze*wave, .19*z+.28*breeze)
            limit = (.013,.020,.016)
        elif name=='TailTip':
            offset = (.62*x+.022*pace, .79*y+.65*breeze*wave, .14*z+.01*pace)
            limit = (.060,.078,.016)
        else:
            offset = (.62*x+.024*pace+breeze*wave,
                      .58*y-breeze*(.49+.46*np.cos(a)),
                      .32*z+.31*breeze*(1+wave))
            limit = (.054,.026,.030)
        result[:,i] = limit*np.tanh(np.stack(offset,axis=1)/limit)
    assert np.isfinite(result).all()
    return result


def key_groom(rig,poses,gait,fps):
    """Key editable tip offsets on the master rig at display rate.

    Like the FK bake, the solver samples the driver between display frames.
    The poses are in place here, before root translation is applied.
    """
    from mathutils import Vector
    drivers = np.array([[tuple(p.world(parent,Vector(tip))) for _,parent,tip,_ in TIPS]
                        for p in poses[:-1]])
    step = len(drivers)//gait.frames
    lag = follow(drivers,fps*step,gait.speed)[::step]
    for i,(name,_,_,_) in enumerate(TIPS):
        if name not in ('Forelock','ManeHigh','ManeLow','TailTip'):
            continue
        for f in range(gait.frames+1):
            rig[name] = lag[f%gait.frames,i].tolist()
            rig.keyframe_insert(data_path=f'["{name}"]',frame=f+1,group='Hair follow through')


def groom_modifier(rig,objects,name,tip,other=None):
    """Use the same spring offsets on the full curves and the scrub mesh.

    Store root station in bind space. Sampling position after deformation
    would sweep the wind down the whole mane when the horse travels.
    """
    import bpy as b
    ng = b.data.node_groups.new('Bay | '+name,'GeometryNodeTree')
    for side in ('INPUT','OUTPUT'):
        ng.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
    link = ng.links.new
    def node(kind,x,y):
        n = ng.nodes.new(kind)
        n.location = x,y
        return n
    def attribute(label,x,y):
        n = node('GeometryNodeInputNamedAttribute',x,y)
        n.data_type = 'FLOAT'
        n.inputs['Name'].default_value = label
        return n.outputs['Attribute']
    def drive(socket,key):
        for i in range(3):
            d = socket.driver_add('default_value',i).driver
            d.type = 'AVERAGE'
            var = d.variables.new()
            var.type = 'SINGLE_PROP'
            var.targets[0].id = rig
            var.targets[0].data_path = f'["{key}"][{i}]'
    src = node('NodeGroupInput',-200,380)
    dst = node('NodeGroupOutput',420,380)
    scale = node('ShaderNodeVectorMath',-100,140)
    scale.operation = 'SCALE'
    change = node('GeometryNodeSetPosition',150,380)
    link(src.outputs[0],change.inputs[0])
    link(scale.outputs[0],change.inputs['Offset'])
    link(change.outputs[0],dst.inputs[0])
    obj = objects[0]
    if tip=='TailTip':
        pos = node('GeometryNodeInputPosition',-980,-60)
        xyz = node('ShaderNodeSeparateXYZ',-780,-60)
        link(pos.outputs[0],xyz.inputs[0])
        u = xyz.outputs['Z']
        low,high = .77,.16
    else:
        u = (attribute('Lock length',-790,-110) if obj.type=='MESH'
             else node('GeometryNodeSplineParameter',-790,-110).outputs['Factor'])
        low,high = .12,1.
    mapping = node('ShaderNodeMapRange',-435,-110)
    mapping.interpolation_type = 'SMOOTHSTEP'
    link(u,mapping.inputs[0])
    mapping.inputs[1].default_value = low
    mapping.inputs[2].default_value = high
    mapping.inputs[4].default_value = .83
    link(mapping.outputs[0],scale.inputs['Scale'])
    if other:
        mix = node('ShaderNodeMix',-432,165)
        mix.data_type = 'VECTOR'
        drive(mix.inputs[4],tip)
        drive(mix.inputs[5],other)
        link(attribute('Crest station',-790,165),mix.inputs[0])
        link(mix.outputs[1],scale.inputs[0])
    else:
        drive(scale.inputs[0],tip)
    for o in objects:
        o.modifiers.new(name,'NODES').node_group = ng


def groom_controls(rig,guides,proxy):
    import bpy as b
    def station(roots):
        return np.clip((roots+.88)/.42,0.,1.)
    def field(data,name,values,domain='POINT'):
        target = data.attributes.new(name,'FLOAT',domain)
        target.data.foreach_set('value',values.astype('f').ravel())
    mane = b.data.objects['Mane | Neck fall']
    hair = mane.data
    p = np.empty((len(hair.position_data),3),'f')
    hair.position_data.foreach_get('vector',p.ravel())
    field(hair,'Crest station',station(p.reshape(len(hair.curves),-1,3)[:,0,0]),'CURVE')
    count,steps,_ = guides.shape
    field(proxy.data,'Crest station',np.repeat(station(guides[:,0,0]),steps*2))
    field(proxy.data,'Lock length',np.tile(np.repeat(np.linspace(0,1,steps),2),count))
    groom_modifier(rig,[proxy],'Playback wind','ManeHigh','ManeLow')
    groom_modifier(rig,[mane],'Crest wind','ManeHigh','ManeLow')
    groom_modifier(rig,[b.data.objects['Mane | Forelock']],'Brow wind','Forelock')
    groom_modifier(rig,[b.data.objects['Tail | Switch'],b.data.objects['Road | Caught meadow grass']],
                   'Trailing switch','TailTip')


def preview_wind(scene,rig,skin,weights):
    """Blender's interactive wind layer, separate from the nine FK actions.

    Offset the free ends before skinning. The live Gust slider works even on
    a stationary rig. Only Blender's built-in simple drivers are required.
    """
    for name,default,help_text in (
        ('Breeze',.86,'Ambient movement of the long hair during playback'),
        ('Gust',0.,'Sweep the free ends back from the neck, even while paused')):
        rig[name] = default
        rig.id_properties_ui(name).update(min=0.,max=1.,default=default,description=help_text)
    rest = skin.shape_key_add(name='Basis')
    p = np.empty((len(rest.data),3),'f')
    rest.data.foreach_get('co',p.ravel())
    side = np.where(p[:,1]<0,-1.,1.)
    for i,(tip,_,_,_) in enumerate(TIPS):
        shift = np.empty_like(p)
        if tip=='Forelock':
            shift[:] = (-.024,-.061,.022)
        elif tip=='TailTip':
            shift[:] = (.168,-.173,.065)
        else:
            shift[:] = (.082,-.059,.043)
            shift[:,1] *= -side
            shift[side>0] *= .52
        lock = skin.shape_key_add(name='Wind | '+tip,from_mix=False)
        lock.data.foreach_set('co',(p+shift*weights[:,i,None]).ravel())
        driver = lock.driver_add('value').driver
        for label,obj,path in (('gust',rig,'["Gust"]'),('air',rig,'["Breeze"]'),
                               ('end',scene,'frame_end')):
            v = driver.variables.new()
            v.name = label
            v.type = 'SINGLE_PROP'
            if obj==scene:
                v.targets[0].id_type = 'SCENE'
            v.targets[0].id = obj
            v.targets[0].data_path = path
        # A ripple travels along the crest. Match the chosen playback range
        # so the breeze is continuous at each wrap of the timeline.
        a = f'(6.2831853*(frame-1)/max(end,1)-{.61*i:.4f})'
        driver.expression = f'gust+(1-gust)*air*(.38+.255*sin({a})+.12*sin(2*{a}+{.35*i:.4f}))'
    skin.data.update()


def check_preview(scene,rig,skin,weights):
    import bpy as b
    def sample(gust):
        rig['Gust'] = gust
        rig.update_tag()
        b.context.view_layer.update()
        geo = skin.evaluated_get(b.context.evaluated_depsgraph_get()).data
        p = np.empty((len(geo.vertices),3),'f')
        geo.vertices.foreach_get('co',p.ravel())
        return p
    scene.frame_set(1)
    wind = sample(0.)
    change = np.linalg.norm(sample(1.)-wind,axis=1)
    assert np.isfinite(change).all() and change[weights.sum(1)==0].max()<.00001
    assert all(d.driver.is_valid and d.driver.is_simple_expression
               for d in skin.data.shape_keys.animation_data.drivers)
    for i,(tip,_,_,_) in enumerate(TIPS):
        peak = change[weights[:,i]>.1].max()
        print('BAY_PREVIEW',tip,'gust travel',round(1000*peak,1),'mm',flush=True)
        assert .008<peak<.30
    assert np.allclose(wind,sample(0.),atol=.00001)
