"""Bind the court portrait in its native metre space (+Z up, face -Y).
The editable Blender rest pose, six-second idle and UE vertex IDs agree.
"""
from math import sin, cos, tau, radians, sqrt
from mathutils import Vector, Euler
import bpy
import numpy as np
import struct


# Both lids pivot about the sclera, independently of each eye's gaze.
LID_TRAVEL=(-15.6,36.7)


def eye_centre(side):
    return (side*.03272,-.13094,1.77983)


def blink(name,frame):
    # Fast downward sweep, brief seal, then a softer release. Sample both
    # lids every frame. Unreal reuses the first gesture at varying intervals.
    upper=name.startswith('Upper')
    curve=(0.,.33,.87,1.,1.,.74,.41,.17,.048,0.) if upper else (
           0.,.10,.54,1.,1.,.89,.58,.27,.105,0.)
    for start in (52,151):
        i=frame-start
        if 0<=i<len(curve):
            return LID_TRAVEL[upper]*curve[i]
    return 0.


def skeleton():
    bones={}
    def add(name,parent,*pos):
        bones[name]=(parent,Vector(pos))
    add('Root',None,0,0,0)
    add('Pelvis','Root',0,-.008,.936)
    add('Spine','Pelvis',0,0,1.098)
    add('Chest','Spine',0,-.009,1.306)
    add('Neck','Chest',0,-.014,1.576)
    add('Head','Neck',0,-.042,1.683)
    add('Apron','Pelvis',0,-.19,.91)
    for side,s in [('R',-1),('L',1)]:
        # Eye pivots are the centres of the two sclera meshes.
        for part in ('Eye','UpperLid','LowerLid'):
            add(part+side,'Head',*eye_centre(s))
        add('Shoulder'+side,'Chest',s*.228,-.016,1.486)
        add('Elbow'+side,'Shoulder'+side,s*.269,-.047,1.174)
        add('Hand'+side,'Elbow'+side,s*(.284 if s<0 else .363),-.198 if s<0 else -.090,.942)
        # The right boot sits a hand behind the left in the portrait.
        # Keep each hinge inside its own leg, with a small bend at rest.
        hip,knee,ankle=(((.112,.025),(.145,-.021),(.164,.055)) if s<0 else
                        ((.112,-.013),(.150,-.098),(.169,-.066)))
        add('Hip'+side,'Pelvis',s*hip[0],hip[1],.908)
        add('Knee'+side,'Hip'+side,s*knee[0],knee[1],.502)
        add('Ankle'+side,'Knee'+side,s*ankle[0],ankle[1],.105)
    return bones


def weights(ob,names,held):
    n=len(ob.data.vertices)
    w=np.zeros((n,len(names)),np.float32)
    if held:
        w[:,names.index('HandR')]=1.
        return w
    xyz=np.empty((n,3),np.float32)
    ob.data.vertices.foreach_get('co',xyz.ravel())
    x,y,z=xyz.T
    role=np.empty(n,np.int32)
    ob.data.attributes['anatomy'].data.foreach_get('value',role)
    def ease(a,b,v=z):
        t=np.clip((v-a)/(b-a),0.,1.)
        return t*t*(3.-2*t)
    # Every chain shares its terminal joint with the next. The glove and
    # carried prop use the same rigid transform, including during turns.
    def set_chain(mask,first,*chain):
        prev=first
        remain=np.ones(n)
        for name,blend in chain:
            w[mask,names.index(prev)]=(remain*(1-blend))[mask]
            remain=remain*blend
            prev=name
        w[mask,names.index(prev)]=remain[mask]
    cloth=(role==4)|((role==0)&(z<.398))
    # The torso and arms share one sculpt. Keep the centre of the chest
    # out of the elbow weights when the hands trail a turn.
    arms=(role==3)&(abs(x)>.184)
    eyes=role==1
    loose=(role==5)&(z<.97)
    rest=~(cloth|arms|eyes|loose|(role==6)|(role==7))
    set_chain(rest,'Pelvis',('Spine',ease(1.,1.19)),('Chest',ease(1.18,1.392)),
              ('Neck',ease(1.537,1.642)*(1.-ease(.094,.201,abs(x)))),
              ('Head',ease(1.607,1.71)))
    set_chain(loose,'Pelvis',('Apron',1.-ease(.692,.966)))
    for end,s in [('R',-1),('L',1)]:
        side=(x<0) if s<0 else (x>=0)
        set_chain(side&eyes,'Eye'+end)
        set_chain(side&(role==6),'UpperLid'+end)
        set_chain(side&(role==7),'LowerLid'+end)
        set_chain(side&cloth,'Pelvis',('Hip'+end,1.-ease(.773,.958)),
                  ('Knee'+end,1.-ease(.411,.581)),('Ankle'+end,1.-ease(.135,.298)))
        set_chain(side&arms,'Chest',('Shoulder'+end,1.-ease(1.399,1.591)),
                  ('Elbow'+end,1.-ease(1.106,1.265)),('Hand'+end,1.-ease(.904,1.012)))
    assert np.allclose(w.sum(axis=1),1.,atol=.0001)
    return w


def idle(name,u):
    t=tau*u
    air=sin(2*t-.3)+.21*sin(4*t+.1)
    sway=sin(t)+.27*sin(3*t-.4)
    change=Vector((0.,0.,0.))
    angles=(0.,0.,0.)
    if name=='Pelvis':
        change=Vector((.011*sway,.003*cos(t),-.003-.003*cos(t*2)))
        angles=(0.,-.43*sway,.67*cos(t))
    elif name=='Spine':angles=(-.48*air,.86*sway,.59*sin(t-.16))
    elif name=='Chest':
        angles=(-.56*air,.54*sin(t-.35),.68*cos(t+.37))
        change.z=.004*air
    elif name=='Neck':angles=(.62*air,-.45*sway,-.38*cos(t))
    elif name=='Head':angles=(.59*sin(t+.41),-.92*sin(t+.22),.62*sin(2*t))
    elif 'Lid' in name:angles=(blink(name,round(u*180)),0.,0.)
    elif name.startswith('Shoulder'):
        free=name.endswith('L')
        swing=.58*air+(.94 if free else -.53)*sin(t-.27)
        angles=(swing if free else swing-2.5,(-3. if free else 2.5)-.46*sway,.38*air)
    elif name.startswith('Elbow'):
        angles=(.64*cos(2*t-.36),.38*sin(t-.47),.4*sin(t-.23))
    elif name.startswith('Hand'):
        angles=(-.71*cos(2*t-.82),.41*sin(t-.69),.73*sin(t-.62))
    elif name=='Apron':angles=(-4.+.51*cos(2*t+.28),.93*sin(t-.67),-.77*cos(t-.58))
    return change,Euler(tuple(map(radians,angles))).to_quaternion()


def standing_pose(bones,u):
    # The editable idle has the same two fixed sole targets as CourtWatch.
    # Solve the bend in the plane of the sculpted knee as the pelvis sways.
    pose={name:idle(name,u) for name in bones}
    pelvis=bones['Pelvis'][1]
    shift,tilt=pose['Pelvis']
    for side in ('R','L'):
        hip,knee,ankle=('Hip'+side,'Knee'+side,'Ankle'+side)
        h,k,c=(bones[name][1] for name in (hip,knee,ankle))
        a=pelvis+shift+tilt@(h-pelvis)
        axis=(c-a).normalized()
        ab,bc=k-h,c-k
        pole=ab-ab.project(c-h)
        bend=(pole-pole.project(axis)).normalized()
        x=(ab.length_squared-bc.length_squared+(c-a).length_squared)/(2*(c-a).length)
        b=a+x*axis+sqrt(max(0.,ab.length_squared-x*x))*bend
        thigh=ab.rotation_difference(b-a)
        shin=bc.rotation_difference(c-b)
        pose[hip]=(Vector(),tilt.inverted()@thigh)
        pose[knee]=(Vector(),thigh.inverted()@shin)
        pose[ankle]=(Vector(),shin.inverted())
    return pose


def bind(objects,out):
    bones=skeleton()
    names=list(bones)
    scene=bpy.context.scene
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.armatures.new("Headsman")
    rig=bpy.data.objects.new("Court | Executioner",arm)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,point) in bones.items():
        bone=arm.edit_bones.new(name)
        bone.head=point
        child=next((pos for key,(joint,pos) in bones.items() if joint==name and not key.startswith('Eye')),None)
        bone.tail=child if child is not None else point+Vector((0,-.031 if name.startswith('Eye') else -.11,0))
        if 'Lid' in name:bone.tail=point+Vector((0,-.016,.008 if name.startswith('Upper') else -.007))
        if name=='Head':bone.tail=point+Vector((0,0,.19))
        if parent:bone.parent=arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.display_type='STICK'
    packs=[]
    for i,ob in enumerate(objects):
        w=weights(ob,names,i==1)
        order=np.argsort(-w,axis=1,kind='stable')[:,:4]
        vals=np.take_along_axis(w,order,axis=1)
        assert np.allclose(vals.sum(1),1.)
        q=np.rint(255*vals).astype(np.int16)
        q[:,0]+=255-q.sum(1)
        for j,name in enumerate(names):
            group=ob.vertex_groups.new(name=name)
            idx,k=np.where((order==j)&(q>0))
            bins=q[idx,k]
            for v in np.unique(bins):
                group.add(idx[bins==v].tolist(),int(v)/255.,'REPLACE')
        packs.append(np.column_stack((order,q)).astype('u1'))
        ob.parent=rig
        mod=ob.modifiers.new("Court skeleton",'ARMATURE')
        mod.object=rig
    skin=np.concatenate(packs)
    frames=180
    scene.frame_start=1
    scene.frame_end=frames
    scene.render.fps=30
    with (out/'ValeHeadsman.btr').open('wb') as f:
        f.write(struct.pack('<4s5if',b'BTR1',len(skin),len(names),frames,0,0,0.))
        for name,(parent,pos) in bones.items():
            offset=pos-bones[parent][1] if parent else pos
            f.write(struct.pack('<32si3f',name.encode(),names.index(parent) if parent else -1,*offset))
        f.write(skin.tobytes())
        for i in range(frames+1):
            pose=standing_pose(bones,i/frames)
            for name,(parent,pos) in bones.items():
                offset=pos-bones[parent][1] if parent else pos
                delta,rot=pose[name]
                if i<frames:
                    f.write(struct.pack('<7f',*(offset+delta),rot.x,rot.y,rot.z,rot.w))
                if i%3==0 or 'Lid' in name:
                    joint=rig.pose.bones[name]
                    basis=joint.bone.matrix_local.to_quaternion()
                    joint.rotation_quaternion=basis.inverted()@rot@basis
                    joint.location=basis.inverted()@delta
                    joint.keyframe_insert('location',frame=i+1)
                    joint.keyframe_insert('rotation_quaternion',frame=i+1)
    rig.animation_data.action.name="Keep | Standing watch"
    scene.frame_set(1)
    print('HEADSMAN_BIND',len(skin),len(names),frames,flush=True)
