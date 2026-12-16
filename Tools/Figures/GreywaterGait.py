"""Build the roadworn bay with editable locomotion. Run from the project root
in Blender 5.3. No handlers, external files or auto-run scripts in the result.
"""
from pathlib import Path
from math import sin, cos, radians, pi, atan2
from cmath import phase, rect
import sys
import bpy as b
import numpy as np
from mathutils import Vector, Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parent))
from GreywaterStride import FPS, GAITS, LEGS, SIDE, TAU, foot, limb, trunk, bend, Stride, blade_motion
from GreywaterFlow import key_groom, groom_controls

ROOT = Path.cwd()
ART = ROOT/'docs/design/characters'
V9 = '--v9' in sys.argv
V8 = '--v8' in sys.argv or V9
STEM = 'ValeHorse-v9' if V9 else 'ValeHorse-v8' if V8 else 'ValeHorse-v7'
OUT = ROOT/'Saved' if '--draft' in sys.argv else ART
b.ops.wm.open_mainfile(filepath=str(ART/'ValeHorse-v6.blend'))
b.context.preferences.filepaths.save_version = 0
scene = b.context.scene
scene.render.fps = FPS
scene.render.fps_base = 1
scene.render.filepath = '//'+STEM+'.png'
cast = b.data.collections['Greywater Bay | Roadworn V6']
cast.name = 'Greywater Bay | Gaits'
cast.asset_data.description = 'Roadworn bay with walk, trot and both canter leads. Foot controls and travel actions.'
rig = b.data.objects['Horse | Rig']
body = b.data.objects['Horse | Body']
arm = rig.data
poses = rig.pose.bones
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active = rig
rig.select_set(True)
V = Vector
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
identity = Quaternion()


def point(p, y):
    return V((p.real,y,p.imag))


def side_plane(v):
    return complex(v.x,v.z)


def sagittal(a):
    return Quaternion(-Y,a)


def seg(leg, i):
    return ('fore' if leg[0]=='F' else 'hind')+str(i)+'.'+leg[1]


def control(label, leg):
    return label+'.'+leg[0]+'.'+leg[1]


def positions(obj):
    a = np.empty((len(obj.data.vertices),3), 'f')
    obj.data.vertices.foreach_get('co',a.ravel())
    return a


class Chain:
    def __init__(self, leg):
        self.name = leg
        self.fore = leg[0]=='F'
        self.s = SIDE[leg[1]]
        self.shoe = control('Hoof',leg)
        self.tip = control('Target',leg)
        self.top = 'Blade.'+leg[1] if self.fore else 'Croup'
        self.bones = [seg(leg,i) for i in range(4)]
        # In V6 the side suffixes followed the sign of Y. Use anatomical
        # left (-Y for a -X facing horse) throughout the new armature.
        prev = seg(leg[0]+('R' if self.s==-1 else 'L'),3)
        self.sole = next(o for o in cast.objects if o.name.startswith('Horse | Sole') and prev in o.vertex_groups)
        p = positions(self.sole)
        x = float((p[:,0].max()+p[:,0].min())*.5)
        self.y = float((p[:,1].max()+p[:,1].min())*.5)
        self.anchor = complex(x,0)
        self.toe, self.heel = x-float(p[:,0].min()), float(p[:,0].max())-x
        self.pivot = self.anchor+complex(.039,.092)
        self.fetlock = self.anchor+complex(.081 if self.fore else .092,.187)
        self.knee = complex((-.478 if self.s<0 else -.372) if self.fore else
                            (.746 if self.s<0 else .625),.561 if self.fore else .551)
        self.socket = -.604+1.166j if self.fore else .545+1.374j
        self.upper, self.lower = (.304,.423) if self.fore else (.490,.466)
        self.elbow = bend(self.socket,self.knee,self.upper,self.lower,1 if self.fore else -1)
        self.lengths = self.upper,self.lower,abs(self.knee-self.fetlock)
        self.original = prev
        self.tip_radius = abs(self.fetlock-self.pivot)

    def build(self, edit):
        def new(name, start, end, parent, deform=True):
            e = edit.get(name) or edit.new(name)
            e.parent = edit[parent]
            e.head = point(start,self.y)
            e.tail = point(end,self.y)
            e.align_roll(-Y)
            e.use_deform = deform
            e.use_connect = False
        a,c,d,f = self.bones
        if self.fore:
            new(self.top,-.361+1.478j,self.socket,'barrel')
        new(a,self.socket,self.elbow,self.top)
        new(c,self.elbow,self.knee,a)
        # The reverse chain lets the hoof stay planted while the centre of
        # mass rises. Its end is the live target for the two upper links.
        new(self.shoe,self.anchor-self.toe,self.anchor+self.heel,'root')
        new(f,self.pivot,self.fetlock,self.shoe)
        new(d,self.fetlock,self.knee,f)
        new(self.tip,self.knee,self.knee+.082j,d,False)

    def plan(self, gait, t, actor):
        p,a,beta,k,drift,when = foot(gait,self.name,t,self.toe,self.heel,refine=V8,flow=V9)
        contact = point(p,self.y+self.s*drift)
        # Key the toe itself. This also holds its world position at subframes
        # while the heel rotates upward during breakover.
        actor.place(self.shoe,sagittal(a),contact+sagittal(a)@V((-self.toe,0,0)))
        coronet = p+(self.pivot-self.anchor)*rect(1,a)
        ankle = coronet+rect(self.tip_radius,pi/2-beta)
        # V6 has a slightly staggered stance. Measure each cannon separately.
        shoulder = actor.world('barrel' if self.fore else self.top,point(self.socket,self.y))
        if self.fore:
            # The scapula slides over the ribs, swinging further through
            # the recovery phase. Avoid rotating the entire chest with it.
            sweep = -.105*cos(TAU*(when-.003))
            if V8:
                # Follow protraction of the upper arm, with the blade gliding
                # up towards the withers as the leg returns behind the girth.
                sweep = -.073*cos(TAU*(when+.078))
            lift = (.002+.26*sweep) if V8 else .009+.43*sweep
            if V9:
                sweep,lift = blade_motion(gait,when)
            shoulder.x += sweep
            shoulder.z += lift
        try:
            pivot, elbow, knee = limb(self.fore,side_plane(shoulder),ankle,self.lengths,k,
                                      contact.y-shoulder.y)
        except ValueError as e:
            raise ValueError((gait.name,self.name,t,e)) from e
        if self.fore:
            top = arm.bones[self.top]
            axis = side_plane(top.tail_local-top.head_local)
            base = actor.world('barrel',top.head_local)
            blade = sagittal(phase((pivot-side_plane(base))/axis))
            actor.place(self.top,blade,point(pivot,shoulder.y)-blade@(top.tail_local-top.head_local))
        actor.place(self.bones[3],sagittal(phase((ankle-coronet)/(self.fetlock-self.pivot))))
        actor.place(self.bones[2],sagittal(phase((knee-ankle)/(self.knee-self.fetlock))))


chains = [Chain(leg) for leg in LEGS]


def install():
    b.ops.object.mode_set(mode='EDIT')
    edit = arm.edit_bones
    hip = edit.new('Croup')
    hip.parent = edit['barrel']
    hip.head, hip.tail = (.545,0,1.374),(.808,0,1.446)
    edit['tail'].parent = hip
    tip = edit.new('Switch')
    tip.parent = edit['tail']
    tip.head,tip.tail = (1.06,0,.294),(1.06,.135,.294)
    tip.use_deform = False
    for chain in chains:
        chain.build(edit)
    b.ops.object.mode_set(mode='OBJECT')
    arm.display_type = 'STICK'
    for chain in chains:
        ik = poses[chain.bones[1]].constraints.new('IK')
        ik.name = 'Elbow' if chain.fore else 'Stifle'
        ik.target = rig
        ik.subtarget = chain.tip
        ik.chain_count = 2
        ik.use_stretch = False
        ik.iterations = 128
        for n in chain.bones[:2]:
            poses[n].ik_stretch = 0.
        for obj in cast.objects:
            if obj.name.startswith(('Horse | Hoof','Horse | Sole','Horse | Coronet')):
                if chain.original in obj.vertex_groups:
                    obj.vertex_groups[chain.original].name = chain.shoe
            if obj.name=='Feet | '+chain.original:
                obj.parent_bone = chain.bones[3]
                obj.name = 'Socks | '+chain.name
    for o in cast.objects:
        if o.parent_type=='BONE':
            j = arm.bones[o.parent_bone]
            rest = j.matrix_local.copy()
            rest.translation = j.tail_local
            o.matrix_parent_inverse = rest.inverted()
    for o in cast.objects:
        if o.name.startswith('Coat |'):
            o.hide_set(True)
    b.context.view_layer.update()


class Pose:
    """Build target transforms in armature space before adding root travel."""
    def __init__(self, gait, t):
        self.q = {'root':identity}
        self.xyz = {'root':V((0,0,0))}
        if gait.name=='Idle':
            # Breathing and a small shift at the poll, anchored on all four feet.
            w = TAU*t
            self.place('barrel',sagittal(.004*sin(w)),arm.bones['barrel'].head_local+V((0,.004*sin(w),.002*cos(w))))
            self.place('Croup',Quaternion(X,.008*sin(w)))
            self.place('neck',sagittal(-.048+.017*sin(w-.29)) @ Quaternion(Z,.031*cos(w)))
            self.place('head',sagittal(-.028+.012*sin(2*w)) @ Quaternion(Z,.056*cos(w-.32)))
            self.place('tail',Quaternion(X,.045*sin(w)+.027*sin(3*w)) @ sagittal(.044+.016*cos(w)))
            self.place('Switch',self.q['tail'],self.world('tail',arm.bones['Switch'].head_local)+V((.012,.053*sin(2*w-1),0)))
            for ch in chains:
                if ch.fore:
                    self.place(ch.top,self.q['barrel'])
                for n in (ch.shoe,ch.bones[3],ch.bones[2]):
                    self.place(n,identity)
            return
        front,rear,poll,nose,drift,roll,yaw,tail = trunk(gait,t)
        if V8:
            # The poll describes a smaller arc than the tip of the nose.
            poll = -.072 + (poll+.055)*.68
            nose = -.035 + (nose+.030)*.64
            roll *= .71
        w = TAU*t
        if V9:
            # In the -X bind pose positive sagittal pitch lowers the poll.
            # Let the nose follow the poll instead of rocking the whole neck.
            if gait.name=='Walk':
                poll = .019+.065*cos(2*(w-TAU*.535))
                nose = .014+.045*cos(2*(w-TAU*.582))
            elif gait.lead:
                poll = .031+.079*cos(w-TAU*.59)
                nose = .024+.048*cos(w-TAU*.66)
            else:
                poll = -.013+.019*cos(2*(w-TAU*.24))
                nose = .008+.022*cos(2*(w-TAU*.295))
        # The barrel origin is at the hip. The withers are 1.04 m toward
        # negative X, so their displacement has the opposite sign to pitch.
        body_pitch = atan2(rear-front if V9 else front-rear,1.04)
        barrel = sagittal(body_pitch) @ Quaternion(X,roll) @ Quaternion(Z,-yaw*.23)
        self.place('barrel',barrel,arm.bones['barrel'].head_local+V((0,drift,rear)))
        self.place('Croup',sagittal(body_pitch*.65) @ Quaternion(X,roll*1.37) @ Quaternion(Z,yaw))
        self.place('neck',sagittal(poll) @ Quaternion(Z,.022*sin(w-.82)) @ Quaternion(X,roll*.6))
        self.place('head',sagittal(nose) @ Quaternion(Z,.025*sin(w-1.25)) @ Quaternion(X,-roll*.42))
        self.place('tail',Quaternion(X,tail[1]) @ sagittal(tail[0]))
        rate = 1 if gait.lead else 2
        drag = V((.016+.029*sin(rate*w-2.1),.064*sin(w-2.48),.009*cos(rate*w-.51)))
        self.place('Switch',self.q['tail'],self.world('tail',arm.bones['Switch'].head_local)+self.q['tail']@drag)
        for chain in chains:
            chain.plan(gait,t,self)

    def world(self, n, rest):
        return self.xyz[n]+self.q[n]@(rest-arm.bones[n].head_local)

    def place(self, n, rotation, location=None):
        self.q[n] = rotation
        if location is None:
            j = arm.bones[n]
            location = self.world(j.parent.name,j.head_local)
        self.xyz[n] = location

    def channels(self,n):
        j = arm.bones[n]
        basis = j.matrix_local.to_quaternion()
        inv = basis.inverted()
        if not j.parent:
            # Travel is added only to the key. Keep the neutral parent
            # space unchanged when computing channels for its children.
            return self.xyz[n].copy(),identity
        parent = j.parent.name
        unrotate = self.q[parent].inverted()
        q = inv @ unrotate @ self.q[n] @ basis
        delta = self.xyz[n]-self.world(parent,j.head_local)
        return inv@(unrotate@delta),q.normalized()


def animate(gait, samples, travel):
    label = 'Bay | '+gait.name+(' | Travel' if travel else ' | In place')
    action = b.data.actions.new(label)
    action.use_fake_user = True
    rig.animation_data.action = action
    action['metres_per_second'] = gait.speed
    action['stride_metres'] = gait.length
    action['frames_per_stride'] = gait.frames
    action['travel'] = travel
    for offset in sorted(set(gait.impact)):
        labels = [leg for leg,at in zip(LEGS,gait.impact) if at==offset]
        action.pose_markers.new(' + '.join(labels)).frame = 1+offset
    previous = {}
    for i,pose in enumerate(samples):
        frame = 1+i*gait.frames/(len(samples)-1)
        for n in pose.q:
            bone = poses[n]
            bone.rotation_mode = 'QUATERNION'
            loc,q = pose.channels(n)
            if n in previous and q.dot(previous[n])<0:
                q.negate()
            previous[n] = q
            if n=='root' and travel:
                loc.x = -gait.length*(frame-1)/gait.frames
            if n in ('root','barrel','Switch') or n.startswith(('Hoof.','Blade.')):
                bone.location = loc
                bone.keyframe_insert('location',frame=frame,group=n)
            if n not in ('root','Switch'):
                bone.rotation_quaternion = q
                bone.keyframe_insert('rotation_quaternion',frame=frame,group=n)
    if V9:
        key_groom(rig,samples,gait,FPS)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = 'LINEAR'
                    cycle = curve.modifiers.new('CYCLES')
                    if travel and curve.data_path==poses['root'].path_from_id('location'):
                        cycle.mode_before = cycle.mode_after = 'REPEAT_OFFSET'
    return action


def switch_fall():
    """A second control bends the hair below the dock. Sample the same
    field on the straw in the switch before its armature deformation."""
    ng = b.data.node_groups.new('Bay | Follow the dock','GeometryNodeTree')
    ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        n = ng.nodes.new(kind)
        n.location = x,y
        return n
    link = ng.links.new
    src = node('NodeGroupInput',-800,310)
    dst = node('NodeGroupOutput',550,310)
    pos = node('GeometryNodeInputPosition',-840,0)
    xyz = node('ShaderNodeSeparateXYZ',-680,0)
    link(pos.outputs[0],xyz.inputs[0])
    mul = node('ShaderNodeMath',-225,-50)
    mul.operation = 'MULTIPLY'
    for k,(channel,start,end) in enumerate([('X',.844,.935),('Z',1.18,.177)]):
        mapping = node('ShaderNodeMapRange',-468,115-325*k)
        mapping.interpolation_type = 'SMOOTHSTEP'
        link(xyz.outputs[channel],mapping.inputs[0])
        mapping.inputs[1].default_value = start
        mapping.inputs[2].default_value = end
        link(mapping.outputs[0],mul.inputs[k])
    offset = node('ShaderNodeVectorMath',-12,8)
    offset.operation = 'SCALE'
    link(mul.outputs[0],offset.inputs['Scale'])
    for i in range(3):
        drv = offset.inputs[0].driver_add('default_value',i).driver
        drv.type = 'AVERAGE'
        var = drv.variables.new()
        var.type = 'SINGLE_PROP'
        var.targets[0].id = rig
        var.targets[0].data_path = poses['Switch'].path_from_id('location')+f'[{i}]'
    change = node('GeometryNodeSetPosition',268,310)
    link(src.outputs[0],change.inputs[0])
    link(offset.outputs[0],change.inputs['Offset'])
    link(change.outputs[0],dst.inputs[0])
    for name in ('Tail | Switch','Road | Caught meadow grass'):
        obj = b.data.objects[name]
        obj.modifiers.new('Switch follow through','NODES').node_group = ng
        obj.modifiers.move(len(obj.modifiers)-1,0)


def ramp(t):
    u = np.clip(t,0,1)
    return u*u*(3-2*u)


def pectorals(o):
    # Draw the low, central sternum up between the elbows, leaving the outer
    # planes of the paired pectorals. Apply the same rest adjustment to clay.
    p = positions(o)
    x,y,z = p.T.copy()
    chest = np.exp(-((x+.595)/.199)**2-((z-.943)/.186)**2)
    breast = chest*np.exp(-(y/.158)**2)
    p[:,0] += .061*breast + .012*chest
    p[:,2] += .088*breast + .010*chest
    p[:,1] += np.sign(y)*.011*np.exp(-((x+.445)/.190)**2-((z-1.246)/.243)**2)*ramp((abs(y)-.115)/.145)
    o.data.vertices.foreach_set('co',np.ascontiguousarray(p).ravel())
    o.data.update()


def skin(o):
    """Separate each limb below the rib cage. Short, continuous blends at
    the joints and broad transitions over the scapula and gluteals. Apply
    the same fields to the splashes so the clay stays on the moving hide.
    """
    x,y,z = positions(o).T
    if o==body:
        head = np.zeros_like(x)
        index = o.vertex_groups['head'].index
        for v in o.data.vertices:
            for member in v.groups:
                if member.group==index:
                    head[v.index] = member.weight
    else:
        head = ramp((-x-.82)/.27)*ramp((z-1.27)/.20)
    neck = (1-head)*ramp((z-1.234-.65*(x+.56))/.51)*ramp((-.18-x)/.40)
    w = {'head':head,'neck':neck}
    remain = 1-head-neck
    for chain in chains:
        a,c,d,f = chain.bones
        out = y*chain.s
        if chain.fore:
            inside = ramp((-.14-x)/.29)*ramp((x+.87)/.27)
            inside = np.maximum(inside, ramp((-.08-x)/.14)*ramp((.98-z)/.21))
            follow = ramp((1.45-z)/.65)
            upper = ramp((z-.755)/.287)
            knee = ramp((z-.485)/.15)
        else:
            inside = ramp((x-.15)/.34)
            inside = np.maximum(inside, ramp((x-.13)/.165)*ramp((1.034-z)/.24))
            follow = ramp((1.43-z)/.65)
            upper = ramp((z-.692)/.368)
            knee = ramp((z-.466)/.174)
        side = ramp(out/(.057+.193*ramp((z-.785)/.345)))
        if V8 and chain.fore:
            # Slide over the rib cage. The pectorals follow the shoulder
            # blade while the elbow flexes independently underneath them.
            inside = ramp((-.135-x)/.248)*ramp((x+.951)/.29)
            inside = np.maximum(inside,ramp((-.08-x)/.14)*ramp((.969-z)/.223))
            side = ramp(out/(.061+.166*ramp((z-.794)/.35)))
            follow = ramp((1.469-z)/.639)
            upper = ramp((z-.792-.11*(x+.46))/.215)
        mass = remain*inside*side*follow
        ank = ramp((z-.128)/.125)
        sole = ramp((.151-z)/.062)
        w[chain.shoe] = mass*sole
        w[f] = mass*(1-ank)*(1-sole)
        w[d] = mass*ank*(1-knee)
        w[c] = mass*knee*(1-upper)
        if chain.fore:
            w[chain.top] = mass*upper*ramp((z-.884)/.33)
            if V8:
                w[chain.top] = mass*upper*ramp((z-.881-.57*(x+.45))/.267)
            w[a] = mass*upper-w[chain.top]
        else:
            w[a] = mass*upper
        remain -= mass
    w['Croup'] = remain*ramp((x-.145)/.493)
    w['barrel'] = remain-w['Croup']
    # Quantize to 10 bits and return the rounding error to the main joint.
    value = np.stack(list(w.values()))
    value = np.maximum(value,0)
    value /= value.sum(axis=0)
    code = np.rint(1023*value).astype('i')
    code[value.argmax(axis=0),np.arange(len(x))] += 1023-code.sum(axis=0)
    assert (code>=0).all()
    for group in list(o.vertex_groups):
        if group.name!='Volume':
            o.vertex_groups.remove(group)
    for key,weights in zip(w,code):
        select = np.flatnonzero(weights)
        if not len(select):
            continue
        group = o.vertex_groups.new(name=key)
        idx = select[np.argsort(weights[select])]
        for group_ids in np.split(idx,np.flatnonzero(np.diff(weights[idx]))+1):
            group.add(group_ids.tolist(),int(weights[group_ids[0]])/1023,'REPLACE')
    o.modifiers['Pose'].use_deform_preserve_volume = True


install()
switch_fall()
body.modifiers['Muscle transitions'].show_viewport = False
for obj in cast.objects:
    if obj.name.startswith('Coat |'):
        obj.hide_viewport = True
        obj.hide_set(False)
    if obj.name=='Road | Caught meadow grass':
        for chain in chains:
            obj.vertex_groups[chain.original].name = chain.shoe
if V8:
    pectorals(body)
    pectorals(b.data.objects['Road | Splashed clay'])
skin(body)
skin(b.data.objects['Road | Splashed clay'])
relax = body.modifiers.new('Shoulder and haunch folds','SMOOTH')
relax.factor = .66
relax.iterations = 15
relax.vertex_group = 'Volume'
relax.show_viewport = False
rig.animation_data_create()
takes = {}
if V8:
    idle = Stride('Idle',120,0.,(),(),(0.,0.))
    idle_poses = [Pose(idle,i/idle.frames) for i in range(idle.frames)]
    animate(idle,idle_poses+[idle_poses[0]],False)
for gait in GAITS:
    count = gait.frames*(4 if V9 else 1)
    samples = [Pose(gait,f/count) for f in range(count)]
    samples.append(samples[0])
    for travel in (False,True):
        takes[gait.name,travel] = animate(gait,samples,travel)
    print('Built',gait.name,gait.frames,gait.speed,flush=True)



def playback_mane():
    """Use tapered ribbons in the viewport. Evaluating the full groom's UV
    surface binding at every scrub would require 720k triangle lookups."""
    mane = b.data.objects['Mane | Neck fall']
    mane.hide_viewport = True
    hair = mane.data
    p = np.empty((len(hair.position_data),3),'f')
    hair.position_data.foreach_get('vector',p.ravel())
    # One playback strip per original guide bundle. The render still uses
    # all 43 individual curves in each bundle.
    guides = p.reshape(len(hair.curves),-1,3)[::43 if V9 else 22,::2]
    count, steps, _ = guides.shape
    tangent = np.gradient(guides,axis=1)
    cross = np.cross(tangent,[0,1.,.15])
    cross /= np.maximum(np.linalg.norm(cross,axis=-1,keepdims=True),1.e-7)
    width = (.001+.006*(1-np.linspace(0,1,steps)**2))[None,:,None]
    v = np.stack([guides-width*cross,guides+width*cross],axis=2).reshape(-1,3)
    idx = np.arange(count*steps).reshape(count,steps)[:,:-1].reshape(-1,1)
    data = b.data.meshes.new('Bay | Mane guides')
    data.from_pydata(v.tolist(),[],(idx*2+[0,1,3,2]).tolist())
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),bool))
    obj = b.data.objects.new('Playback only | Mane',data)
    cast.objects.link(obj)
    obj.parent = rig
    obj.hide_select = True
    obj.hide_render = True
    obj.modifiers.new('Pose','ARMATURE').object = rig
    groups = [obj.vertex_groups.new(name=n) for n in ('barrel','neck','head')]
    for i,(x,y,z) in enumerate(guides[:,0,:]):
        head = ramp((-x-.939)/.14)
        neck = (1-head)*ramp((z-1.234-.65*(x+.56))/.51)*ramp((-.18-x)/.40)
        indices = list(range(i*steps*2,(i+1)*steps*2))
        for g,w in zip(groups,(1-head-neck,neck,head)):
            if w>0:
                g.add(indices,float(w),'REPLACE')
    if V9:
        groom_controls(rig,guides,obj)


def controls():
    # Outliner-free widgets stored by reference on pose bones. Building their
    # edges in rest space keeps the rings aligned with the horse on both sides.
    colors = {
        'core':((.98,.73,.33),(1.,.9,.63)),
        'L':((.13,.83,.86),(.59,1.,1.)),
        'R':((1.,.39,.19),(1.,.77,.52)),
    }
    animator = arm.collections.new('01  Main controls')
    lower = arm.collections.new('02  Cannon and pastern')
    skeleton = arm.collections.new('03  Upper IK links')
    internal = arm.collections.new('04  Leg targets')
    skeleton.is_visible = internal.is_visible = False
    for n in arm.bones:
        if n.name.startswith('Target.'):
            internal.assign(n)
        elif n.name.startswith(('fore0','fore1','hind0','hind1')):
            skeleton.assign(n)
        elif n.name.startswith(('fore2','fore3','hind2','hind3')):
            lower.assign(n)
        else:
            animator.assign(n)

    def widget(name, coords, color='core', move=False, turn=True):
        p = poses[name]
        inv = arm.bones[name].matrix_local.to_quaternion().inverted()
        data = b.data.meshes.new('Outline | '+name)
        data.from_pydata([inv@V(pt) for pt in coords],
                         [(k,(k+1)%len(coords)) for k in range(len(coords))],[])
        shape = b.data.objects.new('Guide | '+name,data)
        p.custom_shape = shape
        p.use_custom_shape_bone_size = False
        p.custom_shape_wire_width = 2.
        p.color.palette = 'CUSTOM'
        p.color.custom.normal,p.color.custom.select = colors[color]
        p.color.custom.active = (1.,1.,1.)
        p.lock_scale = (True,True,True)
        p.lock_location = (not move,)*3
        p.lock_rotation = (not turn,)*3

    def oval(x,z,w,h,y=0):
        return [(x+w*cos(TAU*k/36),y,z+h*sin(TAU*k/36)) for k in range(36)]

    def diamond(r):
        return [(0,0,r),(r,0,0),(0,0,-r),(-r,0,0)]

    widget('root',[(-1.06,0,.008),(-.69,-.41,.008),(-.69,-.31,.008),
                   (.92,-.31,.008),(.92,.31,.008),(-.69,.31,.008),(-.69,.41,.008)],move=True)
    widget('barrel',oval(-.525,-.014,.32,.19),move=True)
    widget('Croup',oval(0,0,.127,.136))
    widget('neck',oval(-.25,.288,.117,.133))
    widget('head',oval(-.15,-.126,.179,.12))
    widget('tail',oval(.146,-.08,.083,.088))
    widget('Switch',diamond(.07),move=True,turn=False)
    for ch in chains:
        col = ch.name[1]
        if ch.fore:
            widget(ch.top,diamond(.07),col,True)
        widget(ch.shoe,[(-.035,0,-.015),(.208,0,-.015),(.208,0,.081),
                         (.144,0,.118),(.004,0,.061)],col,True)
        widget(ch.bones[3],diamond(.035),col)
        widget(ch.bones[2],oval(0,0,.054,.054),col)
    rig.show_in_front = True
    rig['Forward'] = '-X  |  metres  |  30 fps'
    rig['Left'] = '-Y  |  teal'
    rig['Right'] = '+Y  |  orange'
    rig['Guide'] = 'See the text block Greywater Bay | Start here'
    help_text = b.data.texts.new('Greywater Bay | Start here')
    help_text.write("""GREYWATER BAY    /    V7
Space plays the walk. In the Action Editor pick a Bay action on Horse | Rig.
Choose In place for a fixed camera or Travel for root motion along -X.
Set the end frame to the stride length for a continuous in-place loop.
The matching final pose at N + 1 is for interpolation. Exclude it on export.

Walk       1-32   1.60 metres     HL, FL, HR, FR
Trot       1-22   2.08 metres     HL with FR, HR with FL
Canter L   1-20   2.64 metres     HR, HL with FR, FL
Canter R   1-20   2.64 metres     HL, HR with FL, FR

In Pose Mode use G to move hoof outlines and R to roll them on their toes.
Small rings change the cannon angle. Diamonds move the shoulder blade or
rotate the pastern. Each elbow and stifle follows a two-link IK constraint.
Keep these targets within reach. Teal is the horse's left (-Y), orange right.
Tail turns from its base. Move Switch to put a trailing bend in the hair.
Make your own action copy before editing or replacing any keyed channels.

For a clean view use the Overlays icon. The viewport uses a light mane and
skips the short coat and two smoothing passes for playback. Cycles renders
include the entire groom. Camera 11 frames the in-place horse. V6 is the
original, unmodified resting sculpt.
""")
    if V8:
        guide = help_text.as_string().replace('V7','V9' if V9 else 'V8').replace('Walk       1-32','Idle       1-120  stationary\nWalk       1-32')
        if V9:
            guide += """\nHair follow through keys the free ends in metres. Edit Forelock,
ManeHigh, ManeLow and TailTip under the rig's custom properties.
The game exporter recalculates tip motion from the animated bones.
"""
        help_text.from_string(guide)
    help_text.use_fake_user = True


def layout():
    rig.animation_data.action = takes['Walk',False]
    scene.frame_start,scene.frame_end = 1,GAITS[0].frames
    scene.sync_mode = 'FRAME_DROP'
    scene.tool_settings.use_keyframe_insert_auto = False
    scene.frame_set(1)
    cam = b.data.objects['06 | Conformation'].copy()
    cam.data = cam.data.copy()
    cam.name = '11 | Footfall'
    b.data.collections['Studio'].objects.link(cam)
    target = V((-.12,0,1.16))
    cam.location = (-2.55,-11,2.35)
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = 4.42
    scene.camera = cam
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    for o in b.data.collections['Studio'].objects:
        o.hide_set(True)
    for obj in cast.objects:
        if obj.type=='MESH':
            obj.color = (.255,.093,.036,1) if obj==body else (.045,.027,.019,1)
        if obj.type=='CURVES':
            obj.color = (.045,.026,.019,1)
    for area in b.context.screen.areas:
        space = area.spaces.active
        if area.type=='VIEW_3D':
            view = space.region_3d
            view.view_perspective = 'ORTHO'
            view.view_distance = 4.75
            view.view_location = target
            view.view_rotation = (-V((-2.1,-9,1.68))).to_track_quat('-Z','Y')
            space.overlay.show_relationship_lines = False
            space.overlay.show_extras = False
            space.overlay.show_cursor = False
            space.overlay.show_floor = True
            space.overlay.show_overlays = True
            space.shading.type = 'SOLID'
            space.shading.light = 'STUDIO'
            space.shading.studio_light = 'paint.sl'
            space.shading.color_type = 'OBJECT'
        if area.type=='DOPESHEET_EDITOR':
            space.ui_mode = 'ACTION'
            space.show_region_ui = False
    b.context.view_layer.objects.active = rig
    rig.select_set(True)
    b.ops.object.mode_set(mode='POSE')
    b.ops.pose.select_all(action='DESELECT')
    b.context.view_layer.update()


playback_mane()
controls()
layout()
if '--no-save' not in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(OUT/(STEM+'.blend')),compress=True)
