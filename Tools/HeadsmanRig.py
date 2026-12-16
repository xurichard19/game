"""Bind the court portrait in its native metre space (+Z up, face -Y).
The editable Blender rest pose, six-second idle and UE vertex IDs agree.
"""
from math import sin, cos, tau, radians
from mathutils import Vector, Euler
import bpy
import numpy as np
import struct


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
        add('Eye'+side,'Head',s*.03272,-.13094,1.77983)
        add('Shoulder'+side,'Chest',s*.228,-.016,1.486)
        add('Elbow'+side,'Shoulder'+side,s*.269,-.047,1.174)
        add('Hand'+side,'Elbow'+side,s*(.284 if s<0 else .348),-.161,.942)
        add('Hip'+side,'Pelvis',s*.112,-.012,.908)
        add('Knee'+side,'Hip'+side,s*.147,-.098,.502)
        add('Ankle'+side,'Knee'+side,s*.171,-.058,.105)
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
    arms=(role==3)&((abs(x)>.184)|(z<1.3))
    eyes=role==1
    loose=(role==5)&(z<.97)
    rest=~(cloth|arms|eyes|loose)
    set_chain(rest,'Pelvis',('Spine',ease(1.,1.19)),('Chest',ease(1.18,1.392)),
              ('Neck',ease(1.537,1.642)*(1.-ease(.094,.201,abs(x)))),
              ('Head',ease(1.607,1.71)))
    set_chain(loose,'Pelvis',('Apron',1.-ease(.692,.966)))
    for end,s in [('R',-1),('L',1)]:
        side=(x<0) if s<0 else (x>=0)
        set_chain(side&eyes,'Eye'+end)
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
    elif name.startswith('Shoulder'):
        angles=(.72*air-.41*sway,-.55*sway,.34*air)
    elif name.startswith('Elbow'):angles=(.61*cos(2*t),.32*sway,0.)
    elif name=='Apron':angles=(.51*cos(2*t+.28),.93*sin(t-.67),-.77*cos(t-.58))
    return change,Euler(tuple(map(radians,angles))).to_quaternion()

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
            for name,(parent,pos) in bones.items():
                offset=pos-bones[parent][1] if parent else pos
                delta,rot=idle(name,i/frames)
                if i<frames:
                    f.write(struct.pack('<7f',*(offset+delta),rot.x,rot.y,rot.z,rot.w))
                if i%3==0:
                    joint=rig.pose.bones[name]
                    basis=joint.bone.matrix_local.to_quaternion()
                    joint.rotation_quaternion=basis.inverted()@rot@basis
                    joint.location=basis.inverted()@delta
                    joint.keyframe_insert('location',frame=i+1)
                    joint.keyframe_insert('rotation_quaternion',frame=i+1)
    rig.animation_data.action.name="Keep | Standing watch"
    scene.frame_set(1)
    print('HEADSMAN_BIND',len(skin),len(names),frames,flush=True)
