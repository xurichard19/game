"""Reopen the saved bay and check both travelling and in-place actions.
All tests run in memory. No changes are written to the character file.
"""
from pathlib import Path
import sys
import bpy as b
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from GreywaterStride import GAITS, LEGS, FPS

folder = 'Saved' if '--draft' in sys.argv else 'docs/design/characters'
v9 = '--v9' in sys.argv
v8 = '--v8' in sys.argv or v9
file = 'ValeHorse-v9.blend' if v9 else 'ValeHorse-v8.blend' if v8 else 'ValeHorse-v7.blend'
b.ops.wm.open_mainfile(filepath=str(Path.cwd()/folder/file))
scene = b.context.scene
cast = b.data.collections['Greywater Bay | Gaits']
rig = b.data.objects['Horse | Rig']
body = b.data.objects['Horse | Body']
bones = rig.pose.bones
assert scene.render.fps==FPS and scene.frame_end==32 and scene.frame_start==1
assert rig.animation_data.action.name=='Bay | Walk | In place'
assert len(b.data.actions)==8+int(v8) and len(bones)==33
assert sum(bool(n.custom_shape) for n in bones)==21
assert sum(len(o.data.curves) for o in cast.objects if o.type=='CURVES' and not o.hide_render)==1072056
assert not any(lib.users for lib in b.data.libraries)
assert not any(i.source=='FILE' and i.filepath and not i.packed_file for i in b.data.images)
assert not body.data.validate(verbose=True)


def vertices(obj):
    p = np.empty((len(obj.data.vertices),3),'f')
    obj.data.vertices.foreach_get('co',p.ravel())
    return p


def shoe(leg):
    return 'Hoof.'+leg[0]+'.'+leg[1]


def transform(key):
    return np.array(bones[key].matrix@rig.data.bones[key].matrix_local.inverted())


def apply(p,mat):
    return p@mat[:3,:3].T+mat[:3,3]


def evaluate(obj):
    return obj.evaluated_get(b.context.evaluated_depsgraph_get())


def check_hair():
    """Compare the actual deformed locks with just the final wind disabled."""
    def lines(obj):
        data = evaluate(obj).data
        if obj.type=='MESH':
            return vertices(evaluate(obj)).reshape(-1,16,2,3).mean(axis=2)
        p = np.empty((len(data.position_data),3),'f')
        data.position_data.foreach_get('vector',p.ravel())
        return p.reshape(len(data.curves),-1,3)
    for name in ('Mane | Neck fall','Playback only | Mane','Mane | Forelock','Tail | Switch'):
        obj = b.data.objects[name]
        hidden = obj.hide_viewport
        obj.hide_viewport = False
        wind = obj.modifiers[-1]
        shifts = []
        for f in (2,8,14):
            scene.frame_set(f)
            moved = lines(obj)
            wind.show_viewport = False
            b.context.view_layer.update()
            delta = moved-lines(obj)
            wind.show_viewport = True
            assert np.isfinite(delta).all() and abs(delta[:,0]).max()<1.e-5,name
            shifts.append(delta[:,-1])
        span = np.linalg.norm(np.ptp(shifts,axis=0),axis=1).max()
        print('Hair',name,'tip motion',round(span*1000,2),'mm',flush=True)
        assert .002<span<.2 and all(fc.driver.is_valid for fc in wind.node_group.animation_data.drivers)
        obj.hide_viewport = hidden
    scene.frame_set(1)


if v9:
    check_hair()


parts = {}
for leg in LEGS:
    foot = [o for o in cast.objects if o.name.startswith(('Horse | Sole','Horse | Hoof','Horse | Coronet'))
            and shoe(leg) in o.vertex_groups]
    assert len(foot)==3
    parts[leg] = np.concatenate([vertices(o) for o in foot])
for obj in cast.objects:
    if obj.type=='MESH':
        ids = {group.index for group in obj.vertex_groups if group.name in bones}
        assert all(abs(1-sum(g.weight for g in v.groups if g.group in ids))<.0001 for v in obj.data.vertices),obj.name
        assert obj.modifiers['Pose'].object==rig

for i,g in enumerate(GAITS):
    rig.animation_data.action = b.data.actions['Bay | '+g.name+' | In place']
    for f in (1,1+g.frames//3,1+g.frames*2//3):
        scene.frame_set(f)
        p = vertices(evaluate(body))
        assert np.isfinite(p).all() and p[:,2].min()>.01
        for o in cast.objects:
            if o.name.startswith('Horse | Sole'):
                z = vertices(evaluate(o))[:,2].min()
                key = o.vertex_groups[0].name
                expected = apply(vertices(o),transform(key))[:,2].min()
                assert abs(z-expected)<.0025,(g.name,f,key,z,expected)
        assert all(fc.driver.is_valid for fc in b.data.node_groups['Bay | Follow the dock'].animation_data.drivers)
print('PASS weights, deformers, groom and evaluated soles',flush=True)

# Evaluate just the saved control rig for the dense subframe sweep. Each hoof
# is rigid, so use its measured bind vertices under the live pose matrix.
for o in cast.objects:
    if o!=rig:
        o.hide_viewport=True
sub = 4
for gait in GAITS:
    n = gait.frames
    reference = []
    slip = reach = loop = 0.
    bottom = 1.
    gap = 1.
    for travel in (False,True):
        rig.animation_data.action = action = b.data.actions[
            'Bay | '+gait.name+(' | Travel' if travel else ' | In place')]
        assert action['frames_per_stride']==n
        assert len(action.pose_markers)==len(set(gait.impact))
        anchors = {}
        for j in range(2*sub*n+1):
            f = j/sub
            scene.frame_set(int(f)+1,subframe=f%1)
            root = np.array(bones['root'].head)
            target = -gait.length*f/n if travel else 0.
            assert np.linalg.norm(root-[target,0,0])<1.e-5,(gait.name,f,root)
            sample = np.stack([np.array(pb.matrix) for pb in bones])
            sample[:,:3,3] -= root
            assert np.isfinite(sample).all()
            if not travel and j<sub*n:
                reference.append(sample)
            else:
                loop = max(loop,float(np.max(abs(sample-reference[j%(sub*n)]))))
            if not travel:
                continue
            pads = {}
            for i,leg in enumerate(LEGS):
                key = shoe(leg)
                a = 'fore' if leg[0]=='F' else 'hind'
                knee = bones[a+'1.'+leg[1]].tail
                goal = bones[a+'2.'+leg[1]].tail
                reach = max(reach,(knee-goal).length)
                pads[leg] = points = apply(parts[leg],transform(key))
                bottom = min(bottom,float(points[:,2].min()))
                when = (f-gait.impact[i])%n
                if when<=gait.support[i]:
                    toe = np.array(bones[key].head)
                    if not when or leg not in anchors:
                        anchors[leg] = toe
                    slip = max(slip,float(np.linalg.norm(toe-anchors[leg])),abs(float(toe[2])))
                    assert abs(points[:,2].min())<.001,(gait.name,f,leg,points[:,2].min())
                else:
                    assert points[:,2].min()>-.00005
            if f<n:
                for side in 'LR':
                    a,bp = pads['H'+side],pads['F'+side]
                    if a[:,0].min()-bp[:,0].max()<gap:
                        gap = min(gap,float(np.linalg.norm(a[:,None,:]-bp[None,:,:],axis=-1).min()))
    print(gait.name,'max drift %.4f mm, IK gap %.4f mm, lowest point %.4f mm, minimum hoof separation %.1f mm, loop error %.6f'
          %(1000*slip,1000*reach,1000*bottom,1000*gap,loop),flush=True)
    assert slip<.0001 and reach<.0002 and bottom>-.0001 and gap>.04 and loop<.0001
if v8:
    rig.animation_data.action = b.data.actions['Bay | Idle | In place']
    scene.frame_set(1)
    rest = np.stack([np.array(pb.matrix) for pb in bones])
    for frame in range(2,122):
        scene.frame_set(frame)
        for leg in LEGS:
            assert abs(bones[shoe(leg)].head.z)<1.e-5
    assert np.max(abs(rest-np.stack([np.array(pb.matrix) for pb in bones])))<1.e-5
    print('PASS idle closure and contacts')
print('PASS eight gait actions, two cycles each at 120 samples per second')
