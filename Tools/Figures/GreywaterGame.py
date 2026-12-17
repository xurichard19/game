"""Bake the V9 authoring rig to one skin, independent of Blender IK and hair.
Run from the repository root. Produces BTK3/BTR1, native track data and a
small Blender copy with the same bind vertices and baked bone transforms.
"""
from pathlib import Path
import json
import struct
import sys
import time
import bpy as b
import numpy as np
from mathutils import Vector, Quaternion

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cast import WORK, FOLDER, exposure
from GreywaterCoat import HIDE_RATIO, reduced
from GreywaterStride import GAITS, LEGS, FPS
from GreywaterFlow import TIPS, follow, preview_wind, check_preview

start = time.perf_counter()
model = 'ValeHorse'
b.ops.wm.open_mainfile(filepath=str(FOLDER/'ValeHorse-v9.blend'))
scene = b.context.scene
cast = b.data.collections['Greywater Bay | Gaits']
rig = b.data.objects['Horse | Rig']
body = b.data.objects['Horse | Body']
bones = rig.data.bones
b.ops.object.mode_set(mode='OBJECT')
# Bake a continuous outward chain. The animator's reverse foot and the
# four IK goals do not need to be reconstructed by the runtime.
names = ['root','barrel','neck','head','Croup','tail','Switch','Blade.L','Blade.R']
names += [kind+str(i)+'.'+s for kind in ('fore','hind') for s in 'LR' for i in range(4)]
names += ['Hoof.'+leg+'.'+s for leg in 'FH' for s in 'LR']
index = {n:i for i,n in enumerate(names)}
labels = [n.replace('.','_') for n in names]
parents = []
anchors = {}
for n in names:
    j = bones[n]
    parent = j.parent.name if j.parent else None
    anchor = j.head_local.copy()
    if n.startswith(('fore2','hind2','fore3','hind3')):
        parent = n[:4]+str(int(n[4])-1)+n[5:]
        anchor = j.tail_local.copy()
    if n.startswith('Hoof.'):
        parent = ('fore3.' if n[5]=='F' else 'hind3.')+n[-1]
    anchors[n] = anchor
    parents.append(index[parent] if parent else -1)
    assert parents[-1]<index[n]
rig_names = names.copy()
for name,parent,tip,_ in TIPS:
    parents.append(index[parent])
    anchors[name] = Vector(tip)
    index[name] = len(names)
    names.append(name)
    labels.append(name)
bind = np.array([anchors[n]-(anchors[names[i]] if i>=0 else Vector()) for n,i in zip(names,parents)],'f')
mirror = np.array([-1,1,1,1,-1,-1,1],'f')


SUBSTEPS = 4


def sample(clip,frames,steps=SUBSTEPS,speed=0.):
    rig.animation_data.action = b.data.actions[clip]
    frames *= steps
    out = np.zeros((frames+1,len(names),7),'f')
    drivers = np.empty((frames,len(TIPS),3))
    for f in range(frames+1):
        # Capture the toe pivot between display frames. Interpolating just the
        # 30 Hz FK poses pulls a planted hoof into the ground at breakover.
        scene.frame_set(1+f//steps,subframe=(f%steps)/steps)
        matrices = [rig.pose.bones[n].matrix@bones[n].matrix_local.inverted() for n in rig_names]
        world = [m@anchors[n] for m,n in zip(matrices,rig_names)]
        orientations = [m.to_quaternion().normalized() for m in matrices]
        if f<frames:
            for i,(name,parent,_,_) in enumerate(TIPS):
                drivers[f,i] = matrices[index[parent]]@anchors[name]-world[0]
        for k,parent in enumerate(parents[:len(rig_names)]):
            q = orientations[k]
            t = world[k]
            if parent>=0:
                inv = orientations[parent].inverted()
                t = inv@(t-world[parent])
                q = inv@q
            out[f,k] = (*t,q.x,q.y,q.z,q.w)
            if f and np.dot(out[f-1,k,3:],out[f,k,3:])<0:
                out[f,k,3:] *= -1
    # Root motion is removed above, so travelling clips get the same drag.
    lag = follow(drivers,FPS*steps,speed)
    start_tip = len(rig_names)
    out[:-1,start_tip:,:3] = bind[start_tip:]+lag
    out[:-1,start_tip:,6] = 1.
    out[-1,start_tip:] = out[0,start_tip:]
    spans = np.linalg.norm(np.ptp(lag,axis=0),axis=1)
    assert min(spans)>.002 and max(spans)<.20
    print('BAY_FLOW',clip,'tip spans (mm)',np.round(1000*spans,1),flush=True)
    assert np.isfinite(out).all()
    return out


for o in cast.objects:
    if o!=rig:
        o.hide_viewport = True
clips = {'Idle':sample('Bay | Idle | In place',120,1)}
assert np.allclose(clips['Idle'][0],clips['Idle'][-1],atol=2.e-5)
for gait in GAITS:
    key = gait.name.replace(' ','')
    for travel in (False,True):
        samples = sample('Bay | '+gait.name+(' | Travel' if travel else ' | In place'),
                         gait.frames,speed=gait.speed)
        assert np.allclose(samples[0,1:],samples[-1,1:],atol=2.e-5)
        if travel:
            assert np.allclose(clips[key][:,1:],samples[:,1:],atol=2.e-5)
            assert abs(samples[-1,0,0]+gait.length)<.00001
        clips[key+('Travel' if travel else '')] = samples
rates = {key:(1 if key=='Idle' else SUBSTEPS) for key in clips}
rig.data.pose_position = 'REST'
b.context.view_layer.update()
chunks = []
rng = np.random.default_rng(59549)


def read(items,field,width=3,kind='f'):
    buf = np.empty((len(items),width),kind)
    items.foreach_get(field,buf.ravel())
    return buf


def mesh_weights(o,m):
    weights = np.zeros((len(m.vertices),len(names)),'f')
    keys = {g.index:index[g.name] for g in o.vertex_groups if g.name in index}
    for v in m.vertices:
        for group in v.groups:
            if group.group in keys:
                weights[v.index,keys[group.group]] = group.weight
    return weights


def evaluated(o,ratio,finish):
    m = reduced(o,ratio)
    p = read(m.vertices,'co')
    f = read(m.loop_triangles,'vertices',3,'i')
    w = mesh_weights(o,m)
    if o==body:
        rgb = read(m.color_attributes['Bay'].data,'color',4)[:,:3].copy()
        rgb *= [.92,1.045,1.10]
    elif finish==2:
        rgb = read(m.color_attributes['Iris'].data,'color',4)[:,:3].copy()
    else:
        rgb = np.tile((.047,.032,.021) if finish==1 else (.019,.014,.012),(len(p),1))
    uv = None
    if o==body:
        # Only apply the new charts to the exact faces they were baked for.
        with np.load(WORK/'ValeHorse.uv.npz') as charts:
            assert np.array_equal(charts['faces'],f) and np.allclose(charts['points'],p,atol=1.e-6)
            uv = charts['uv']
    chunks.append((p,f,rgb,w,finish,uv))
    print('Bind',o.name,len(p),len(f),flush=True)


# Preserve curvature on the nostril rims, lids, fetlocks and ears through
# quadric error collapse. Bake the two surface relaxation passes once.
evaluated(body,HIDE_RATIO,0)
for obj in cast.objects:
    if obj.name.startswith('Horse | Wet eye'):
        evaluated(obj,.032,2)
    if obj.name.startswith(('Horse | Hoof','Horse | Sole','Horse | Coronet')):
        evaluated(obj,.51,1 if 'Sole' not in obj.name else 3)


def ramp(x):
    v = np.clip(x,0,1)
    return v*v*(3-2*v)


def locks(name,count,steps,width,per_guide,loose=False):
    hair = b.data.objects[name].data
    curves = len(hair.curves)
    # Follow the centre of each authored bundle through the crest. Keep a
    # little of one real strand's deviation so neighbouring edges don't line up.
    assert curves%per_guide==0 and count<=curves//per_guide
    guide = np.linspace(0,curves//per_guide-1,count).round().astype(int)
    idx = guide*per_guide+rng.integers(per_guide,size=count)
    lines = read(hair.position_data,'vector').reshape(curves,-1,3)
    centre = np.median(lines.reshape(-1,per_guide,lines.shape[1],3)[guide],axis=1)
    strand = lines[idx].copy() if loose else centre*.70+lines[idx]*.30
    # A sparse outer veil breaks up the heavier locks. Lift it just clear
    # of the groom in the local direction away from the neck, face or tail.
    if loose:
        t = np.linspace(0,1,strand.shape[1])[None,:,None]
        if 'Forelock' in name:
            out = np.array([[[-.84,-.21,.51]]])
        elif name.startswith('Tail'):
            out = np.stack([np.cos(2.4*guide),np.sin(2.4*guide),np.zeros(count)],axis=1)[:,None,:]
        else:
            sign = np.sign(centre[:,-1,1]-centre[:,0,1])
            out = np.stack([np.zeros(count),sign,np.zeros(count)],axis=1)[:,None,:]
        # Let a few strands lift clear of the crest without opening a row
        # of identical arches over the neck and forehead.
        rise = .42 if 'Forelock' in name else .56 if 'Neck' in name else 1.
        strand += out*rng.uniform(.011,.041,(count,1,1))*ramp(t/.35)*rise
        strand[:,:,2:3] += np.sin(np.pi*t)*rng.uniform(.014,.052,(count,1,1))*rise
    if 'Neck' in name:
        # Comb a short underlayer over the poll. The topmost guides grow on
        # the ear ridge and otherwise leave daylight under the arch in profile.
        at_poll = ramp((-strand[:,0,0]-.88)/.16)
        depth = (.022 if loose else .032+.017*np.sin(guide*2.19))*at_poll
        t = np.linspace(0,1,strand.shape[1])[None,:]
        strand[:,:,2] -= depth[:,None]*ramp(t/.20)*(1-ramp((t-.27)/.44))
    # Follow arc length through the dense bend over the crest. Smooth the
    # selected guides before resampling without moving the roots or tips.
    for _ in range(5):
        strand[:,1:-1] = .25*(strand[:,:-2]+2*strand[:,1:-1]+strand[:,2:])
    delta = np.diff(strand,axis=1)
    length = np.linalg.norm(delta,axis=2)
    direction = delta/np.maximum(length[:,:,None],1.e-9)
    turn = np.linalg.norm(np.diff(direction,axis=1),axis=2)
    # Allocate segments by curvature as well as distance, especially over
    # the crest and the bend across the top of the tail.
    arc = length+.032*(np.pad(turn,((0,0),(1,0)))+np.pad(turn,((0,0),(0,1))))
    distance = np.cumsum(np.pad(arc,((0,0),(1,0))),axis=1)
    u = np.linspace(0,1,steps)[None,:,None]
    path = np.empty((count,steps,3))
    for i,line in enumerate(strand):
        for axis in range(3):
            path[i,:,axis] = np.interp(u.ravel()*distance[i,-1],distance[i],line[:,axis])
    if not name.startswith('Tail'):
        # Fair the resampled line as well as the original guide. Keep the
        # roots and tips pinned and spread the sharpest turn over a few edges.
        for _ in range(2 if loose else 1):
            path[:,1:-1] = .18*(path[:,:-2]+path[:,2:])+.64*path[:,1:-1]
    # Parallel transport the width of each curved ribbon up from its tip.
    # This keeps the edges from swapping places as the hair rolls over the poll.
    def unit(p):
        return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1.e-9)
    tangent = unit(np.gradient(path,axis=1))
    side = np.empty_like(path)
    facing = [1,0,0] if 'Forelock' in name else [0,1,0]
    side[:,-1] = unit(np.cross(tangent[:,-1],facing))
    for i in range(steps-2,-1,-1):
        t,s = tangent[:,i],side[:,i+1]
        side[:,i] = unit(s-t*(t*s).sum(-1,keepdims=True))
    other = unit(np.cross(tangent,side))
    angle = rng.uniform(-.84,.84,(count,1,1))+u*rng.uniform(-.43,.43,(count,1,1))
    shape = 4.3 if name.startswith('Tail') else 2.75
    thickness = width*(1-(.36 if loose else .67)*u**shape)*rng.uniform(.62,1.14,(count,1,1))
    thickness *= .54+.46*ramp(u/.18)
    edge = thickness*(side*np.cos(angle)+other*np.sin(angle))
    p = np.stack([path-edge,path+edge],axis=2).reshape(-1,3)
    a = np.arange(len(p)).reshape(count,steps,2)[:,:-1,0]
    f = np.stack((a,a+1,a+2,a+1,a+3,a+2),axis=-1).reshape(-1,3)
    w = np.zeros((count,steps,2,len(names)),'f')
    # Split each parent influence between the root and its own tip.
    # Preserve the skin attachment through the bend over the crest.
    free = ramp((u-.12)/.88)*(.99 if loose else .77)
    if name.startswith('Tail'):
        x = ramp((1.18-path[:,:,2])/.99)
        end = ramp((.77-path[:,:,2])/.61)*(.99 if loose else .79)
        w[:,:,:,index['Switch']] = (x*(1-end))[:,:,None]
        w[:,:,:,index['TailTip']] = (x*end)[:,:,None]
        w[:,:,:,index['tail']] = 1-x[:,:,None]
    elif 'Forelock' in name:
        w[:,:,:,index['head']] = 1-free
        w[:,:,:,index['Forelock']] = free
    else:
        x,y,z = path[:,0].T
        h = ramp((-x-.939)/.14)
        n = (1-h)*ramp((z-1.234-.65*(x+.56))/.51)*ramp((-.18-x)/.40)
        # Short locks on the reverse side move less. Alternate adjacent
        # stations within their overlap to avoid a hard part in the mane.
        free = free*np.clip((z-path[:,-1,2])/.28,.36,1.)[:,None,None]
        station = np.clip(np.floor((x+.974)/.206+.24*np.sin(guide*2.4)),0,2)
        for key,tip,weight in (('head','PollFall',h),('barrel','WithersFall',1-h-n)):
            w[:,:,:,index[key]] = weight[:,None,None]*(1-free)
            w[:,:,:,index[tip]] = weight[:,None,None]*free
        w[:,:,:,index['neck']] = n[:,None,None]*(1-free)
        for i,tip in enumerate(('ManeHigh','ManeMid','ManeLow')):
            w[:,:,:,index[tip]] = (n*(station==i))[:,None,None]*free
    assert np.allclose(w.sum(-1),1) and not w[:,0,:,len(rig_names):].any()
    pigment = read(hair.attributes['Fibre'].data,'vector').reshape(curves,-1,3)[idx]
    tint = np.median(pigment,axis=1)
    tint = np.clip(tint,[.012,.0075,.0055],[.032,.020,.014])
    tint = tint*.53+[.006,.0045,.0041]
    if loose:
        tint *= rng.uniform(1.25,2.25,(count,1))
    rgb = np.repeat(tint[:,None,:]*(.81+.63*u),2,axis=1).reshape(-1,3)
    along = np.broadcast_to(.005+.99*u,(count,steps,2)).reshape(-1)
    lane = rng.choice([5,6],count) if loose else rng.choice(5,count,p=[.27,.25,.21,.16,.11])
    across = np.tile([.02,.98],(count,1))
    across[::2] = across[::2,::-1]
    across = np.tile((lane[:,None]+across)/8,(1,steps)).ravel()
    uv = np.stack([across[f],along[f]],axis=-1)
    chunks.append((p,f,rgb,w.reshape(len(p),-1),4,uv))


def bristles(name,count,width):
    # Each of these follows its authored root, curve and pigment. Reserve the
    # final atlas stripe for fine hairs with real, tapered silhouettes.
    hair = b.data.objects[name].data
    particles = len(hair.curves)
    lines = read(hair.position_data,'vector').reshape(particles,-1,3)
    extent = np.linalg.norm(lines[:,-1]-lines[:,0],axis=-1)
    ears = name.startswith('Coat')
    eligible = (lines[:,0,2]>2.15) if ears else (extent>(.012 if 'Lip' in name else .008))
    select = rng.choice(np.flatnonzero(eligible),count,replace=False)
    path = lines[select][:,[0,lines.shape[1]//2,-1]].copy()
    direction = path[:,-1]-path[:,0]
    # Slightly bury the root to meet the simplified skin.
    path[:,0] -= .0019*direction/np.linalg.norm(direction,axis=1)[:,None]
    normal = np.cross(direction,rng.normal(size=(count,3)))
    normal /= np.maximum(np.linalg.norm(normal,axis=1)[:,None],1.e-8)
    offset = normal[:,None,:]*np.array([1.,.65,.11])[None,:,None]*width
    p = np.stack([path-offset,path+offset],axis=2).reshape(-1,3)
    a = np.arange(count)[:,None]*6
    f = (a+np.array([0,1,2,1,3,2,2,3,4,3,5,4])).reshape(-1,3)
    rgb = read(hair.attributes['Fibre'].data,'vector').reshape(particles,-1,3)[select].mean(1)
    w = np.zeros((len(p),len(names)),'f')
    w[:,index['head']] = 1.
    uv = np.tile([[.900,.1],[.975,.1],[.900,.5],[.975,.5],[.900,.9],[.975,.9]],(count,1))
    chunks.append((p,f,np.repeat(rgb,6,axis=0),w,5,uv[f]))
    print('Guard hairs',name,count,flush=True)


# Three covered strips give up two segments each for six more on an
# exposed strip. The triangle and skinning budgets stay the same.
locks('Mane | Neck fall',174,15,.021,43)
locks('Mane | Neck fall',58,24,.026,43,True)
locks('Mane | Forelock',56,13,.011,31)
locks('Mane | Forelock',26,14,.017,31,True)
locks('Tail | Switch',118,14,.026,64)
locks('Tail | Switch',34,14,.042,64,True)
bristles('Whiskers | Lip and chin',86,.00039)
for side in ('Left','Right'):
    bristles('Lashes | '+side,50,.00036)
bristles('Coat | Face and ear velvet',158,.00046)
print('Groom baked',flush=True)

points,faces,colours,skin,ids,coords = [],[],[],[],[],[]
base = 0
for p,f,rgb,w,code,uv in chunks:
    tri = p[f]
    normal = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    valid = np.linalg.norm(normal,axis=-1)>1.e-10
    # The hide and locks have authored UVs. Project the small fittings.
    axes = np.array([[1,2],[0,2],[0,1]])[abs(normal).argmax(axis=1)]
    planar = np.take_along_axis(tri,axes[:,None,:],axis=2)
    if uv is None:
        uv = planar
    else:
        a,d = uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
        bad = abs(a[:,0]*d[:,1]-d[:,0]*a[:,1])<1.e-10
        uv[bad] = planar[bad]
    points.append(p)
    faces.append(f[valid]+base)
    base += len(p)
    coords.append(uv[valid])
    ids.append(np.full(valid.sum(),code,'u1'))
    colours.append(rgb)
    skin.append(w)
f = np.concatenate(faces)
used,lookup = np.unique(f,return_inverse=True)
f = lookup.reshape(-1,3).astype('i')
p = np.concatenate(points)[used].astype('f')
rgb = np.clip(np.concatenate(colours)[used],0,1)
w = np.maximum(0,np.concatenate(skin)[used])
uv = np.concatenate(coords).astype('f')
channels = np.concatenate(ids)
a,d = uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
assert np.isfinite(uv).all() and np.min(abs(a[:,0]*d[:,1]-d[:,0]*a[:,1]))>0
assert np.isfinite(p).all() and np.isfinite(rgb).all() and abs(p[:,2].min())<.001
order = np.argsort(-w,axis=1,kind='stable')[:,:4]
strength = np.take_along_axis(w,order,axis=1)
assert strength.sum(1).min()>.984
values = np.rint(strength/strength.sum(1)[:,None]*255).astype('i')
values[:,0] += 255-values.sum(1)
packed = np.concatenate([order,values],axis=1).astype('u1')
assert np.all(packed[:,4:].sum(1)==255)
visibility = exposure(p,f)
dye = np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)
dye = np.rint(255*np.clip(dye,0,1)).astype('u1')
data = np.zeros(len(f),dtype=[('slot','u1'),('rgb','u1',(3,)),('finish','u1'),
                ('corners',[('vertex','<u4'),('uv','<f4',(2,))],(3,))])
data['rgb'] = np.rint(dye[f].mean(1))
data['slot'] = channels>=4
data['finish'] = channels
data['corners']['vertex'] = f
data['corners']['uv'] = uv
assert data.itemsize==41
with (WORK/(model+'.btk')).open('wb') as fh:
    fh.write(struct.pack('<4sIII32s32s',b'BTK3',len(p),len(f),2,b'Bay',b'BayHair'))
    fh.write((p*mirror[:3]).astype('<f4').tobytes())
    fh.write(np.round(255*visibility).astype('u1').tobytes())
    fh.write(data.tobytes())
(WORK/(model+'.coat')).write_bytes(dye.tobytes())
# Same BTR1 interface as the street actors. Native sequences have a final
# closing key, which the two looping banks in UFigureSteps omit.
with (WORK/(model+'.btr')).open('wb') as fh:
    fh.write(struct.pack('<4s5if',b'BTR1',len(p),len(names),len(clips['Idle'])-1,
                         GAITS[0].frames,1,GAITS[0].length))
    for n,parent,v in zip(labels,parents,bind):
        fh.write(struct.pack('<32si3f',n.encode(),parent,*(v*mirror[:3])))
    fh.write(packed.tobytes())
    for clip in (clips['Idle'][:-1],clips['Walk'][:-1:SUBSTEPS],clips['Idle'][:1]):
        fh.write((clip*mirror).astype('<f4').tobytes())
with (WORK/(model+'.motion')).open('w',encoding='utf-8') as fh:
    json.dump(dict(bones=labels,frames={key:(clip*mirror).tolist() for key,clip in clips.items()},
                   fps={k:FPS*r for k,r in rates.items()}),fh,separators=(',',':'),allow_nan=False)
print('BAY_GAME',len(p),'bind points',len(f),'triangles',len(names),'bones',len(clips),
      'actions',round(time.perf_counter()-start,2),'s',flush=True)

# The portable Blender copy adds a wind preview after the runtime export.
# The high-detail groom, controls and IK stay in the authoring file.
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version = 0
scene = b.context.scene
scene.render.fps = FPS
scene.frame_start,scene.frame_end = 1,GAITS[0].frames
scene.sync_mode = 'FRAME_DROP'
scene.unit_settings.system = 'METRIC'
group = b.data.collections.new('Greywater Bay | Game')
scene.collection.children.link(group)
group.asset_mark()
group.asset_data.description = 'Bay horse with nine baked actions. Matches the Unreal LOD0 bind pose.'
arm = b.data.armatures.new('ValeHorse_Skeleton')
target = b.data.objects.new('ValeHorse',arm)
group.objects.link(target)
target.select_set(True)
b.context.view_layer.objects.active = target
b.ops.object.mode_set(mode='EDIT')
for label,n,parent in zip(labels,names,parents):
    j = arm.edit_bones.new(label)
    j.head = anchors[n]
    j.tail = j.head+Vector((0,.082,0))
    if parent>=0:
        j.parent = arm.edit_bones[labels[parent]]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type = 'STICK'
mesh = b.data.meshes.new('ValeHorse | LOD0')
mesh.from_pydata(p.tolist(),[],f.tolist())
assert not mesh.validate(verbose=True)
mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
mesh.uv_layers.new(name='Surface').uv.foreach_set('vector',uv.ravel())
mesh.uv_layers.new(name='Finish').uv.foreach_set('vector',np.column_stack(
    [np.repeat(channels,3),visibility[f].ravel()]).astype('f').ravel())
paint = mesh.color_attributes.new(name='Bay',type='FLOAT_COLOR',domain='POINT')
paint.data.foreach_set('color',np.column_stack([rgb,np.ones(len(p))]).astype('f').ravel())
mesh.color_attributes.active_color = paint
mesh.update()
skin = b.data.objects.new('ValeHorse_Body',mesh)
group.objects.link(skin)
skin.parent = target
for k,label in enumerate(labels):
    vgroup = skin.vertex_groups.new(name=label)
    row,col = np.nonzero((order==k)&(values>0))
    code = values[row,col]
    for value in np.unique(code):
        vgroup.add(row[code==value].tolist(),int(value)/255.,'REPLACE')
skin.modifiers.new('Runtime skin','ARMATURE').object = target
mat = b.data.materials.new('Bay | Winter coat')
mat.use_nodes = True
nodes = mat.node_tree.nodes
link = mat.node_tree.links.new


def node(kind,x,y,label=''):
    new = nodes.new('ShaderNode'+kind)
    new.location = x,y
    new.label = label
    return new


def texture(name,y):
    tex = node('TexImage',-970,y)
    tex.image = b.data.images.load(str(WORK/(name+'.png')))
    tex.image.alpha_mode = 'CHANNEL_PACKED'
    if name!='T_BayCoat':
        tex.image.colorspace_settings.name = 'Non-Color'
    tex.image.pack()
    link(flip.outputs[0],tex.inputs['Vector'])
    return tex


def surface_uv():
    # The first PNG row is V=0 in BTK3.
    uv_map = node('UVMap',-1490,0)
    uv_map.uv_map = 'Surface'
    flip = node('VectorMath',-1260,0)
    flip.operation = 'MULTIPLY_ADD'
    flip.inputs[1].default_value = (1,-1,1)
    flip.inputs[2].default_value = (0,1,0)
    link(uv_map.outputs[0],flip.inputs[0])
    return flip


flip = surface_uv()
coat = texture('T_BayCoat',215)
nap = texture('T_BayNap',-190)
colour = node('VertexColor',-720,449)
colour.layer_name = 'Bay'
codes = node('UVMap',-1480,530)
codes.uv_map = 'Finish'
split = node('SeparateXYZ',-1260,530)
link(codes.outputs[0],split.inputs[0])
is_hide = node('Math',-1000,530)
is_hide.operation = 'LESS_THAN'
link(split.outputs[0],is_hide.inputs[0])
is_hide.inputs[1].default_value = .5
pigment = node('MixRGB',-410,360)
link(is_hide.outputs[0],pigment.inputs[0])
link(colour.outputs['Color'],pigment.inputs[1])
link(coat.outputs['Color'],pigment.inputs[2])
roughness = node('MixRGB',-240,70)
link(is_hide.outputs[0],roughness.inputs[0])
roughness.inputs[1].default_value = (.59,.59,.59,1)
# Use the same transition as M_Bay on the dry winter coat. The low
# roughness tail in the baked mask belongs to damp mud and fetlocks.
dry = node('MapRange',-698,93,'Dry coat mask')
dry.interpolation_type = 'SMOOTHSTEP'
dry.inputs['From Min'].default_value = .38
dry.inputs['From Max'].default_value = .54
link(coat.outputs['Alpha'],dry.inputs['Value'])
matte = node('Math',-692,-259,'Fur roughness')
matte.operation = 'MULTIPLY_ADD'
matte.inputs[1].default_value = .66
matte.inputs[2].default_value = .292
link(coat.outputs['Alpha'],matte.inputs[0])
coat_finish = node('MixRGB',-470,70,'Damp to dry')
link(dry.outputs[0],coat_finish.inputs[0])
link(coat.outputs['Alpha'],coat_finish.inputs[1])
link(matte.outputs[0],coat_finish.inputs[2])
link(coat_finish.outputs[0],roughness.inputs[2])
normal = node('NormalMap',-430,-460)
normal.uv_map = 'Surface'
nap_scale = node('Math',-683,-492)
nap_scale.operation = 'MULTIPLY'
nap_scale.inputs[1].default_value = 1.16
link(is_hide.outputs[0],nap_scale.inputs[0])
link(nap_scale.outputs[0],normal.inputs['Strength'])
link(nap.outputs['Color'],normal.inputs['Color'])
surface = nodes.get('Principled BSDF')
surface.location = 220,390
nodes.get('Material Output').location = 550,390
link(pigment.outputs[0],surface.inputs['Base Color'])
eye = node('Math',-704,670)
eye.operation = 'COMPARE'
eye.inputs[1].default_value = 2.
eye.inputs[2].default_value = .1
link(split.outputs[0],eye.inputs[0])
film = node('MixRGB',-30,216,'Eye gloss')
link(eye.outputs[0],film.inputs[0])
link(roughness.outputs[0],film.inputs[1])
film.inputs[2].default_value = (.135,.135,.135,1.)
link(film.outputs[0],surface.inputs['Roughness'])
dry_hide = node('Math',-241,-211)
dry_hide.operation = 'MULTIPLY'
link(is_hide.outputs[0],dry_hide.inputs[0])
link(dry.outputs[0],dry_hide.inputs[1])
spec = node('MixRGB',-30,-211,'Fur reflection')
link(dry_hide.outputs[0],spec.inputs[0])
spec.inputs[1].default_value = (.5,.5,.5,1.)
spec.inputs[2].default_value = (.225,.225,.225,1.)
link(spec.outputs[0],surface.inputs['Specular IOR Level'])
link(normal.outputs[0],surface.inputs['Normal'])
mesh.materials.append(mat)

# Keep all cutouts on their own material so the body stays opaque.
mat = b.data.materials.new('Bay | Mane, tail and guard hairs')
mat.use_nodes = True
nodes = mat.node_tree.nodes
link = mat.node_tree.links.new
flip = surface_uv()
strands = texture('T_BayHair',25)
bands = node('SeparateXYZ',-685,15)
link(strands.outputs['Color'],bands.inputs[0])
colour = node('VertexColor',-645,325)
colour.layer_name = 'Bay'
streak = node('MapRange',-480,65,'Fibre pigment')
streak.inputs['To Min'].default_value = .29
streak.inputs['To Max'].default_value = 2.12
link(bands.outputs['X'],streak.inputs['Value'])
# Take the edge off the much lighter raised fibres in lanes five and six.
stripe = node('SeparateXYZ',-974,524)
link(flip.outputs[0],stripe.inputs[0])
veil = node('Math',-689,584,'Flyaway lanes')
veil.operation = 'COMPARE'
veil.inputs[1].default_value = .75
veil.inputs[2].default_value = .125
link(stripe.outputs[0],veil.inputs[0])
depth = node('Math',-454,593)
depth.operation = 'MULTIPLY_ADD'
depth.inputs[1].default_value = -.37
depth.inputs[2].default_value = 1.
link(veil.outputs[0],depth.inputs[0])
value = node('Math',-251,577)
value.operation = 'MULTIPLY'
link(streak.outputs[0],value.inputs[0])
link(depth.outputs[0],value.inputs[1])
tint = node('MixRGB',-210,294)
tint.blend_type = 'MULTIPLY'
tint.inputs[0].default_value = 1
link(colour.outputs[0],tint.inputs[1])
link(value.outputs[0],tint.inputs[2])
coverage = node('MapRange',-459,-285,'Individual hairs')
coverage.interpolation_type = 'SMOOTHSTEP'
coverage.inputs['From Min'].default_value = .21
coverage.inputs['From Max'].default_value = .55
# Cycles integrates the separate fibres directly. Alpha is the coarser
# coverage used by Unreal for subpixel hairs and distant shadows.
link(bands.outputs['Z'],coverage.inputs[0])
bump = node('Bump',-222,-121)
bump.inputs['Distance'].default_value = .00011
bump.inputs['Strength'].default_value = .25
link(bands.outputs['Z'],bump.inputs['Height'])
surface = nodes.get('Principled BSDF')
surface.location = 40,321
nodes.get('Material Output').location = 376,321
# Turn the UV tangent a quarter turn so the sheen follows the length of a lock.
tangent = node('Tangent',-220,-405)
tangent.direction_type = 'UV_MAP'
tangent.uv_map = 'Surface'
link(tangent.outputs[0],surface.inputs['Tangent'])
surface.inputs['Anisotropic'].default_value = .46
surface.inputs['Anisotropic Rotation'].default_value = .25
link(coverage.outputs[0],surface.inputs['Alpha'])
link(tint.outputs[0],surface.inputs['Base Color'])
link(bump.outputs['Normal'],surface.inputs['Normal'])
surface.inputs['Roughness'].default_value = .655
surface.inputs['Specular IOR Level'].default_value = .14
mesh.materials.append(mat)
mesh.polygons.foreach_set('material_index',(channels>=4).astype('i'))
target.animation_data_create()
for title,frames in clips.items():
    act = b.data.actions.new('Bay | '+title)
    act.use_fake_user = True
    act['frames_per_loop'] = (len(frames)-1)//rates[title]
    target.animation_data.action = act
    for i,pose in enumerate(frames):
        frame = 1+i/rates[title]
        for k,label in enumerate(labels):
            bone = target.pose.bones[label]
            v = pose[k]
            bone.location = v[:3]-bind[k]
            bone.rotation_quaternion = Quaternion((v[6],*v[3:6]))
            bone.keyframe_insert('location',frame=frame,group=label)
            bone.keyframe_insert('rotation_quaternion',frame=frame,group=label)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = 'LINEAR'
                    mod = curve.modifiers.new('CYCLES')
                    if title.endswith('Travel') and curve.data_path==target.pose.bones['root'].path_from_id('location'):
                        mod.mode_before = mod.mode_after = 'REPEAT_OFFSET'
target.animation_data.action = b.data.actions['Bay | Walk']
preview_wind(scene,target,skin,w[:,len(rig_names):])
scene.frame_set(1)
for area in b.context.screen.areas:
    space = area.spaces.active
    if area.type=='VIEW_3D':
        view = space.region_3d
        view.view_perspective = 'ORTHO'
        view.view_distance = 4.65
        view.view_location = (-.112,0,1.13)
        view.view_rotation = Vector((2.14,9,-1.42)).to_track_quat('-Z','Y')
        space.overlay.show_overlays = False
        space.shading.type = 'MATERIAL'
        space.shading.color_type = 'VERTEX'
    if area.type=='DOPESHEET_EDITOR':
        space.ui_mode = 'ACTION'
b.context.view_layer.update()
output = str(FOLDER/'ValeHorse-Game.blend')
b.ops.wm.save_as_mainfile(filepath=output,compress=True)

# Validate the saved action curves, including the interpolated poses halfway
# between the 120 Hz samples. Key poses by themselves can hide toe slippage.
b.ops.wm.open_mainfile(filepath=output)
scene = b.context.scene
target = b.data.objects['ValeHorse']
mesh = b.data.objects['ValeHorse_Body'].data
assert not mesh.validate(verbose=True) and not any(lib.users for lib in b.data.libraries)
for name,size in (('T_BayCoat.png',8192),('T_BayNap.png',4096),('T_BayHair.png',2048)):
    image = b.data.images[name]
    assert image.packed_file and tuple(image.size)==(size,size)
assert len(mesh.materials)==2 and sum(p.material_index for p in mesh.polygons)==int((channels>=4).sum())
assert len(b.data.actions)==9 and len(target.pose.bones)==len(names)
assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<1.e-5 for v in mesh.vertices)
check_preview(scene,target,b.data.objects['ValeHorse_Body'],w[:,len(rig_names):])
for gait in GAITS:
    target.animation_data.action = b.data.actions['Bay | '+gait.name.replace(' ','')+'Travel']
    plants = {}
    drift = 0.
    for i in range(2*8*gait.frames+1):
        frame = i/8
        scene.frame_set(int(frame)+1,subframe=frame%1)
        for j,leg in enumerate(LEGS):
            phase = (frame-gait.impact[j])%gait.frames
            if phase>gait.support[j]:
                continue
            foot = target.pose.bones['Hoof_'+leg[0]+'_'+leg[1]].head.copy()
            if not phase or leg not in plants:
                plants[leg] = foot
            drift = max(drift,abs(foot.z),(foot-plants[leg]).length)
    print('BAKED_CONTACT',gait.name,round(drift*1000,3),'mm',flush=True)
    assert drift<.002
