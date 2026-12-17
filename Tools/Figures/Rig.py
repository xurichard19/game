"""Bind High Wynd's six reduced sculpts. Run in Blender after Cast.py."""
from pathlib import Path
from math import sin, cos, pi, radians
from mathutils import Vector as V, Quaternion, Euler
import struct, sys
import bpy as b
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
import Cast
import Footsteps
import Devotions

def ease(v, lo, hi):
    t=np.clip((v-lo)/(hi-lo),0,1)
    return t*t*(3.-2.*t)

class Puppet:
    def __init__(self,name):
        self.name=name
        self.knight=name=='ValeKnight'
        self.bent=name=='ValeWatcher'
        self.man=name.startswith('ValeWatch')
        self.mage=name=='ValeSorcerer'
        self.stone=name in ('ValeBenediction','ValeLament')
        self.reach=name=='ValeLament'
        self.stride,self.steps = ((1.19,34) if self.knight else (.93,38) if self.bent else
                                  (1.115,36) if self.man else (.855,44) if self.mage else (.54,44))
        self.names=[]
        self.parents={}
        self.joints={}
        def add(n,parent,x,y,z):
            self.names.append(n)
            self.parents[n]=parent
            self.joints[n]=V((x,y,z))
        add('Root',None,0,0,0)
        self.hip=h=1.186 if self.stone else .965 if self.knight else 1.025 if self.man else .965
        add('Pelvis','Root',0,0,h)
        add('Spine','Pelvis',0,-.08 if self.reach else 0,h+.115)
        add('Chest','Spine',-.08 if self.bent else 0,-.26 if self.reach else 0,h+(.32 if self.stone else .246))
        if self.stone:
            neck=(.063,-.58,1.712) if self.reach else (0,-.04,2.018)
        elif self.man:
            neck=(-.262 if self.bent else 0,-.028,1.608 if self.bent else 1.647)
        else:
            neck=(0,-.05,1.577) if self.mage else (0,0,1.587)
        add('Head','Chest',*neck)
        for s,suf in [(-1,'.R'),(1,'.L')]:
            add('Thigh'+suf,'Pelvis',s*(.133 if self.stone else .103),0,h-.018)
            add('Shin'+suf,'Thigh'+suf,s*(.147 if self.stone else .128),
                (-.18 if s<0 else -.032) if self.reach else -.03+s*.032 if self.knight else -.033,
                .648 if self.stone else .532 if self.knight else .568)
            ay=(-.352 if s<0 else .118) if self.reach else (-.105 if s<0 else 0) if self.stone else .056*s if self.knight else 0
            add('Foot'+suf,'Shin'+suf,s*(.165 if self.stone else .142),ay,.144 if self.stone else .125)
            if self.knight or self.man:
                add('Toe'+suf,'Foot'+suf,s*.142,ay-(.152 if self.knight else .160),.018)
            add('Hem'+suf,'Pelvis',s*.156,0,h-.106)
            if self.stone:
                if self.reach:
                    shoulder=(.055+s*.28,-.438 if s<0 else -.305,1.65)
                    elbow=(-.294,-.77,1.322) if s<0 else (.45,-.271,1.29)
                    wrist=(-.126,-1.173,1.31) if s<0 else (.614,-.557,1.162)
                else:
                    shoulder=(s*.265,-.038,1.939)
                    elbow=(s*.318,-.11,1.561)
                    wrist=(s*.384,-.385,1.506-.025*(s>0))
                add('Wing'+suf,'Chest',.057*(self.reach)+s*.14,-.07 if self.reach else .15,1.666 if self.reach else 1.926)
            elif self.knight:
                shoulder=(s*.228,0,1.494)
                elbow=(s*.291,-.018,1.197)
                wrist=(s*.303,-.115+.017*s,.957)
            elif self.mage:
                shoulder=(s*.197,-.04,1.462)
                elbow=(s*.258,-.037,1.173)
                wrist=(-.27,-.222,1.235) if s<0 else (.29,-.137,.973)
            else:
                shoulder=(s*.216-(.191 if self.bent else 0),0,1.489 if self.bent else 1.547)
                elbow=(-.408,-.16,1.198) if self.bent and s<0 else (s*.284,.165,1.231)
                wrist=(-.246,-.313,1.39) if self.bent and s<0 else (s*.121,.245,1.09)
            add('Arm'+suf,'Chest',*shoulder)
            add('Elbow'+suf,'Arm'+suf,*elbow)
            add('Hand'+suf,'Elbow'+suf,*wrist)
            if self.stone and not self.reach:
                add('Drape'+suf,'Elbow'+suf,*V(elbow).lerp(V(wrist),.31))
        if self.mage:add('Train','Pelvis',0,0,.73)
        self.offset={n:p-self.joints.get(self.parents[n],V()) for n,p in self.joints.items()}
        if not self.stone:Footsteps.performance(self)

    def weights(self,ob,p):
        # Sculpted plates, trim and fingertips follow the same pivot. Use
        # continuous gradients only on skin, fabric and the chain fringe.
        n=ob.name.split('.')[0]
        ispart=n.startswith
        x,y,z=p.T
        m=(p.min(0)+p.max(0))*.5
        side='.L' if m[0]>0 else '.R'
        w=np.zeros((len(p),len(self.names)),np.float32)
        def put(joint,value=1.):
            w[:,self.names.index(joint)]+=value
        def pair(a,d,t):
            put(a,1.-t)
            put(d,t)
        def sides(a,t=1.,q=None):
            if q is None:q=(x>0)
            put(a+'.L',q*t)
            put(a+'.R',(1.-q)*t)
        def legs():
            high=ease(z,.448,.637)
            low=1.-ease(z,.115,.196)
            sides('Thigh',high)
            sides('Shin',1-high-low)
            if self.knight:
                # The spatters are one mesh covering both legs, including
                # the last few plates. Follow each shoe over the toe break.
                flex=ease(-y+.056*np.sign(x)-.152,-.044,.048)
                sides('Foot',low*(1-flex))
                sides('Toe',low*flex)
            else:
                sides('Foot',low)
        def cloth(top,bottom):
            flex=ease(z,bottom,top)
            rear=ease(y,.015,.245) if self.mage else 0.
            if self.mage:put('Train',rear*(1-flex))
            sides('Hem',(1-flex)*(1-rear),ease(x,-.195,.195))
            if self.mage:torso(flex)
            else:put('Pelvis',flex)
        def shoe():
            toe=self.joints['Toe'+side].y
            if n.startswith('Sabaton'):
                amt=ease(toe-m[1],-.03,.045)
            else:
                amt=ease(toe-y,-.044,.048)
            pair('Foot'+side,'Toe'+side,amt)
        def torso(weight=1.):
            low=1.-ease(z,self.hip+.054,self.hip+.207)
            high=ease(z,self.hip+.209,self.hip+.368)
            put('Pelvis',weight*low)
            put('Spine',weight*(1.-high-low))
            put('Chest',weight*high)
        if ob.parent and ob.parent.name.startswith('Gaze'):
            put('Head')
        elif self.knight and ob.parent and ob.parent.name.startswith('Visored sallet'):
            if ispart(('Laced camail','Padded lining','Linked mail')):
                pair('Chest','Head',ease(z,1.566,1.65))
            else:
                put('Head')
        elif self.knight:
            if ispart(('Outsole','Stitched welt','Welt','Leather shoe','Sabaton','Instep','Boot neck','Ankle')):
                shoe()
            elif ispart(('Greave','Backstrap')):
                put('Shin'+side)
            elif ispart('Cuisses'):
                put('Thigh'+side)
            elif ispart('Fan |') and m[2]>.9:
                pair('Arm'+side,'Elbow'+side,.58)
            elif ispart(('Poleyn','Fan |')):
                pair('Thigh'+side,'Shin'+side,.53)
            elif ispart(('Joint padding','Greywater')):
                legs()
            elif ispart(('Pauldron','Shoulder','Fluted shoulder','Rolled shoulder')):
                pair('Chest','Arm'+side,.40 if m[2]>1.47 else .73)
            elif ispart(('Rerebrace','Madder','Worn threads')):
                put('Arm'+side)
            elif ispart('Padded arm'):
                pair('Elbow'+side,'Arm'+side,ease(z,1.14,1.25))
            elif ispart('Couter'):
                pair('Arm'+side,'Elbow'+side,.58)
            elif ispart('Vambrace'):
                put('Elbow'+side)
            elif ispart(('Gauntlet','Gadling','Liner','Cuff','Finger')):
                put('Hand'+side)
            elif ispart(('Tasset','Foot of tasset')):
                pair('Pelvis','Thigh'+side,.66 if m[2]<.89 else .33)
            elif ispart(('Mail skirt','Linked mail')):
                cloth(1.02,.79)
            elif ispart(('Latten |','Peened ')):
                a=(abs(x)>.222)&(z>.70)
                b=(z<.819)&~a
                c=(z>=1.097)&~a
                sides('Hand',a*(z<.938))
                sides('Elbow',a*(z>=.938)*(z<1.19))
                sides('Arm',a*(z>=1.19))
                flex=ease(-y+.056*np.sign(x),.119,.19)
                sides('Foot',b*(z<.145)*(1-flex))
                sides('Toe',b*(z<.145)*flex)
                sides('Shin',b*(z>=.145)*(z<.534))
                sides('Thigh',b*(z>=.534))
                put('Chest',c)
                put('Pelvis',~(a|b|c))
            elif m[2]>1.588:put('Head')
            elif m[2]<1.097:put('Pelvis')
            else:put('Chest')
        elif self.man:
            if n=='Hose':legs()
            elif n in ('Boot','Sole','Boot ties'):shoe()
            elif n in ('Kirtle','Worn hem'):
                q=ease(z,.73,1.025)
                bend=ease(z,1.104,1.413)
                sides('Hem',1.-q,ease(x,-.105,.105))
                put('Pelvis',q-bend)
                put('Chest',bend)
            elif n in ('Crooked sleeve','Leather cuff') or (self.bent and n=='Hand' and m[1]<0):
                if n=='Crooked sleeve':pair('Arm.R','Elbow.R',ease(-y,.105,.259))
                else:put('Hand.R')
            elif n in ('Gathered sleeve','Hand'):
                if n=='Hand':put('Hand'+('.L' if self.bent else side))
                else:pair('Elbow'+side,'Arm'+side,ease(z,1.147,1.35))
            elif n in ('Rain cape','Fold over collar','Ragged edge','Hand stitching'):put('Chest')
            elif m[2]>1.20:put('Chest')
            else:put('Pelvis')
        elif self.mage:
            if ispart(('Undergown','Outer robe','Orphrey','Twisted','Worn couching','Plaited')) or (n=='Worn threads' and m[2]<.2):
                # Above the hips the unbelted panels follow the same spine
                # as the doublet and mantle. Keep the train free below.
                cloth(.973,.18)
            elif ispart(('Pointed bell','Turned cuff','Cuff piping')) or (n=='Worn threads' and abs(m[0])>.15):
                pair('Elbow'+side,'Arm'+side,ease(z,1.114,1.376))
            elif ispart(('Withered','Invocation','Broken nail','Exposed sinew','Funerary','Raw selvedge')):
                put('Hand'+side)
            elif ispart(('Hood','Velvet','Darkness','Veil','Piping','Braid','Needlework','Turn of','Felled','Shroud','Bias','Worn welt','Remnant')):
                put('Head')
            else:torso()
        elif n=='Foot':put('Foot'+side)
        elif ispart('Mantle cascade') and not self.reach:
            pair('Drape'+side,'Elbow'+side,ease(z,1.275,1.572))
        elif ispart(('Falling pleats','Draped overfold','Mantle cascade')):
            cloth(self.hip+.145,.182)
        elif n=='Gathered sleeve':
            cap=ease(z,1.545 if self.reach else 1.79,1.736 if self.reach else 2.014)
            cuff=np.zeros_like(z) if self.reach else ease(-y,.122,.278)*(1.-ease(z,1.61,1.78))
            put('Chest',cap)
            put('Arm'+side,(1.-cap)*(1.-cuff))
            put('Elbow'+side,(1.-cap)*cuff)
        elif n in ('Reaching fingers','Open palm','Wrist'):put('Hand'+side)
        elif n in ('Carved forearm','Elbow'):put('Elbow'+side)
        elif n=='Throat':pair('Chest','Head',ease(z,1.59 if self.reach else 1.87,1.725 if self.reach else 2.069))
        elif n in ('Gathered tunic','Folded neckline','Wrapped sash'):torso()
        elif ispart(('Ink','Visage','Rolled waves','Fine waves','Temple','Loose wave','Forelock','Upper lid','Lid','Closed','Open marble')):
            put('Head')
        else:put('Wing'+side)
        assert np.allclose(w.sum(1),1.,atol=.0001) and w.min()>-.0001,n
        return w


    def pose(self,t,walk=False,statue=-1):
        if walk and not self.stone:
            return Footsteps.cycle(self,t)
        tau=2*pi*t
        phase=cos(tau-.23)
        breath=sin(tau)
        P=self.joints
        relative={n:v.copy() for n,v in self.offset.items()}
        local={n:Quaternion() for n in self.names}
        def turn(n,x=0,y=0,z=0):
            local[n]=Euler(tuple(radians(d) for d in (x,y,z)),'XYZ').to_quaternion()
        if self.stone and not self.reach and statue>0:
            Devotions.carving(self,statue,local)
        elif statue>=0:
            # Eight silhouettes: a quiet figure, blessing, bowed, warding,
            # listening, gathering, grief, and the outstretched left hand.
            nod,tilt,gaze,bow,right,left,spread=[
                (0,0,0,0,0,0,0),(-7,4,18,1,-39,8,11),
                (19,-10,-11,5,13,17,-4),(6,8,19,2,-53,-29,12),
                (-4,-12,-26,-2,-13,22,4),(12,3,6,5,-22,-24,-5),
                (14,9,24,3,-42,16,5),(-8,-5,-15,1,9,-49,13)][statue]
            f=.61 if self.reach else 1.
            turn('Head',nod,tilt,gaze)
            turn('Chest',bow,0,-.24*gaze)
            for s,end,el in [(-1,'.R',right),(1,'.L',left)]:
                turn('Arm'+end,el*.24*f,-s*spread*f,s*.19*el*f)
                turn('Elbow'+end,el*f,0,s*max(0,-el)*-.33*f)
                turn('Hand'+end,-.16*el*f)
                turn('Wing'+end,0,s*spread*.39,s*spread*.36)
        elif not walk:
            if self.stone:
                return [(relative[n],local[n]) for n in self.names]
            size=1. if self.mage else .65 if self.knight else .85
            relative['Chest'].z+=.009*size*breath
            relative['Chest'].y-=.004*size*breath
            turn('Spine',.73*breath*size,.5*phase)
            turn('Chest',-.99*size*breath,0,.82*phase)
            turn('Head',1.6*sin(tau+.7),1.35*phase,(9 if self.man else 3)*sin(tau+.2)+1.5*sin(tau*2))
            for s,end in [(-1,'.R'),(1,'.L')]:
                if self.knight or self.mage:
                    turn('Arm'+end,.88*breath,-s*size*(.7+.67*breath))
                    turn('Elbow'+end,-(3.5 if self.mage and s<0 else .93)*cos(tau-.3))
                    turn('Hand'+end,1.2*sin(tau-.52),s*1.7*phase)
        else:
            # A planted foot moves backward at exactly the translation speed.
            # During recovery a smooth change of support clears the toes.
            sway=sin(tau-.18)
            lift=.5-.5*cos(2*tau-.43)
            h=.017
            relative['Pelvis']+=V((-.037*sway,.002*sin(2*tau),-.061+h*lift))
            turn('Pelvis',0,-2.2*sway,4.8*phase)
            turn('Spine',1.5+.55*sin(tau*2),3.3*sway,-5.7*phase)
            turn('Chest',-.83*sin(2*tau-.45),1.05*sway,-5.1*phase)
            turn('Head',-1.5+.84*sin(tau*2-.88),-1.42*sway,4.7*phase+2*sin(tau))
            hips=local['Pelvis']
            for s,end in [(-1,'.R'),(1,'.L')]:
                u=(t+(.5 if s>0 else 0))%1
                r=max(0.,(u-.58)/.42)
                flying=sin(pi*r)**2
                step=self.stride*(u-.29-r*r*(3-2*r))
                a=sin(2*pi*(u-.10))
                pitch=16*sin(2*pi*r)*sin(pi*r) if r>0 else 0.
                toe=Euler((radians(pitch),0,0)).to_quaternion()
                ankle=P['Foot'+end].copy()
                ankle.y=step+.012*s
                ankle.z+=.084*flying+max(.194*sin(radians(pitch)),-.081*sin(radians(pitch)))
                hip=relative['Pelvis']+hips@relative['Thigh'+end]
                up,low=relative['Shin'+end],relative['Foot'+end]
                thigh,shin=Footsteps.hinge(up,low,ankle-hip,V((.055*s,-1,0)))
                local['Thigh'+end]=hips.inverted()@thigh
                local['Shin'+end]=thigh.inverted()@shin
                local['Foot'+end]=shin.inverted()@toe
                hem='Hem'+end
                relative[hem]+=V((.012*s*sin(tau),step*.245,.065-h*lift+.022*flying))
                local[hem]=hips.inverted()@Euler((step*.26,0,.045*a)).to_quaternion()
                turn('Wing'+end,0,s*2.6*sin(tau-.35),s*1.4*cos(tau))
                turn('Arm'+end,5*cos(2*pi*u),-2*s)
        return [(relative[n],local[n]) for n in self.names]

    def clips(self):
        idle=[self.pose(j/120) for j in range(120)]
        walk=[self.pose(j/self.steps,True) for j in range(self.steps)]
        count=8 if self.reach else 1+2*len(Devotions.BAYS) if self.stone else 1
        art=[self.pose(0,statue=j) for j in range(count)]
        return idle,walk,art

# Mirror the sculpt to Unreal (+X forward, +Y anatomical right).
def ue(v):
    return (-v.y,-v.x,v.z)

def export(actor,weights,clips):
    w=np.concatenate(weights)
    order=np.argsort(-w,axis=1,kind='stable')[:,:4]
    strength=np.take_along_axis(w,order,axis=1)
    assert np.min(strength.sum(1))>.9999
    skin=np.concatenate((order,np.rint(strength*255)),axis=1).astype('u1')
    with (Cast.WORK/(actor.name+'.btr')).open('wb') as f:
        f.write(struct.pack('<4s5if',b'BTR1',len(w),len(actor.names),*(len(c) for c in clips),actor.stride))
        for n in actor.names:
            parent=actor.parents[n]
            f.write(struct.pack('<32si3f',n.encode(),actor.names.index(parent) if parent else -1,*ue(actor.offset[n])))
        f.write(skin.tobytes())
        for clip in clips:
            for frame in clip:
                # Mirroring reverses the handedness of the axis of rotation.
                for v,q in frame:
                    f.write(struct.pack('<7f',*ue(v),q.y,q.x,-q.z,q.w))

def parts(actor,collection,root,save):
    Cast.simplify(collection)
    graph=b.context.evaluated_depsgraph_get()
    inverse=root.matrix_world.inverted()
    out=[]
    meshes=[]
    check=[]
    for ob in collection.objects:
        if ob.type not in ('MESH','CURVE') or ob.hide_render or ob.name.startswith('Jamb'):continue
        ev=ob.evaluated_get(graph)
        mesh=ev.to_mesh()
        if not mesh.polygons:
            ev.to_mesh_clear()
            continue
        pos=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',pos.ravel())
        mat=np.asarray(inverse@ev.matrix_world,dtype='f')
        pos=(pos@mat[:3,:3].T+mat[:3,3])*root.scale.x
        out.append(actor.weights(ob,pos))
        check.append(pos)
        if save:
            m=b.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=graph)
            meshes.append((ob,m,ev.matrix_world.copy()))
        ev.to_mesh_clear()
    with (Cast.WORK/(actor.name+'.btk')).open('rb') as f:
        magic,count,_,_,_=struct.unpack('<4sIII32s',f.read(48))
        coords=np.fromfile(f,'<f4',count*3).reshape((-1,3))
    pos=np.concatenate(check)
    assert pos.shape==coords.shape,(actor.name,pos.shape,coords.shape)
    assert np.max(abs(coords-pos[:,[1,0,2]]*[-1,-1,1]))<.00002,actor.name
    return out,meshes


def main():
    cols=Cast.open_cast()
    save='--weights' not in sys.argv
    sc=b.context.scene
    sc.render.fps=30
    sc.frame_start=1
    sc.frame_end=300
    sc.timeline_markers.new('Idle',frame=1)
    sc.timeline_markers.new('Walk in place',frame=121)
    sc.timeline_markers.new('Crypt poses',frame=301)
    for name in Cast.NAMES:
        col=cols[name]
        root=next(o for o in col.objects if o.get('Model')==name)
        actor=Puppet(name)
        weights,meshes=parts(actor,col,root,save)
        clips=actor.clips()
        route=None if actor.stone else Footsteps.street(actor)
        runtime=(clips[0],route or clips[1],clips[2])
        export(actor,weights,runtime)
        print('BOUND',name,len(actor.names),[len(c) for c in runtime],flush=True)
        if save:armature(actor,col,root,weights,meshes,clips,route)
    if save:
        sc.frame_set(1)
        b.context.preferences.filepaths.save_version=0
        b.ops.wm.save_as_mainfile(filepath=str(Cast.FOLDER/'HighWynd-Rigged.blend'),compress=True)


def armature(actor,col,root,weights,meshes,clips,route):
    ctx=b.context
    label=actor.name.removeprefix('Vale')
    data=b.data.armatures.new(label+' | skeleton')
    rig=b.data.objects.new(label+' | controls',data)
    col.objects.link(rig)
    rig.location=root.location
    rig.show_in_front=True
    data.display_type='STICK'
    b.ops.object.select_all(action='DESELECT')
    ctx.view_layer.objects.active=rig
    rig.select_set(True)
    b.ops.object.mode_set(mode='EDIT')
    chain={'Thigh':'Shin','Shin':'Foot','Arm':'Elbow','Elbow':'Hand',
           'Pelvis':'Spine','Spine':'Chest','Chest':'Head'}
    for n in actor.names:
        k=data.edit_bones.new(n)
        k.head=actor.joints[n]
        part=n.split('.')[0]
        tip=chain.get(part)
        if tip:
            k.tail=actor.joints[tip+n[len(part):]]
        else:
            direction={'Root':(0,-.22,0),'Foot':(0,-.158,-.06),'Head':(0,0,.213),
                       'Toe':(0,-.09,0),'Train':(0,.36,-.645),
                       'Hem':(0,.02,-.427),'Drape':(0,0,-.52),'Wing':((1 if n.endswith('.L') else -1)*.382,.1,.169),
                       'Hand':(0,-.13,0) if actor.stone else (0,0,-.12)}
            k.tail=k.head+V(direction[part])
        if actor.parents[n]:k.parent=data.edit_bones[actor.parents[n]]
    b.ops.object.mode_set(mode='OBJECT')
    # Preserve face projection UVs and the individual parts' corner attributes
    # when evaluating the bevels, boolean recesses, curves and cloth folds.
    b.ops.object.select_all(action='DESELECT')
    new=[]
    for (old,mesh,world),w in zip(meshes,weights):
        obj=b.data.objects.new(old.name+' skin',mesh)
        col.objects.link(obj)
        obj.matrix_world=world
        for i,n in enumerate(actor.names):
            if not w[:,i].any():continue
            group=obj.vertex_groups.new(name=n)
            values=np.rint(w[:,i]*255).astype(np.int32)
            for val in np.unique(values):
                if val:group.add(np.flatnonzero(values==val).tolist(),val/255.,'REPLACE')
        obj.select_set(True)
        new.append(obj)
    ctx.view_layer.objects.active=new[0]
    b.ops.object.join()
    skin=ctx.view_layer.objects.active
    skin.name=label+' | bound skin'
    world=skin.matrix_world.copy()
    skin.parent=rig
    skin.matrix_world=world
    deform=skin.modifiers.new('High Wynd','ARMATURE')
    deform.object=rig
    b.data.batch_remove(ids=[old for old,_,_ in meshes])
    # Store proper bone orientations for posing in Blender. The animation
    # exchange instead uses joints whose rest axes parallel the actor axes.
    basis={n:data.bones[n].matrix_local.to_quaternion() for n in actor.names}
    inv={n:q.inverted() for n,q in basis.items()}
    rig.animation_data_create()
    idle,walk,art=clips
    def animate(title,timeline):
        action=b.data.actions.new(label+' | '+title)
        action.use_fake_user=True
        rig.animation_data.action=action
        last={}
        for frame,pose in timeline:
            for n,(pos,q) in zip(actor.names,pose):
                pb=rig.pose.bones[n]
                pb.rotation_mode='QUATERNION'
                value=inv[n]@q@basis[n]
                if n in last and value.dot(last[n])<0:value.negate()
                last[n]=value
                pb.rotation_quaternion=value
                pb.location=inv[n]@(pos-actor.offset[n])
                pb.keyframe_insert('rotation_quaternion',frame=frame,group=n)
                if n in ('Root','Pelvis','Chest','Hem.R','Hem.L','Train'):
                    pb.keyframe_insert('location',frame=frame,group=n)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for point in curve.keyframe_points:point.interpolation='LINEAR'
    animate('Idle',enumerate(idle+[idle[0]],1))
    animate('Walk',enumerate(walk+[walk[0]],1))
    if actor.stone:
        animate('Wynd poses' if actor.reach else 'Crypt poses',enumerate(art,1))
        if not actor.reach:
            for i,entry in enumerate(Devotions.BAYS):
                rig.animation_data.action.pose_markers.new(entry[0]).frame=i+2
    else:
        animate('High Wynd',enumerate(route+[route[0]],1))
    samples=list(enumerate(idle,1))
    for j in range(180):
        # The preview stays in place. High Wynd carries root motion.
        if route:
            pose=walk[j%len(walk)]
            fade=min(1.,j/16.,(179-j)/16.)
            if fade<1:
                pose=[(a.lerp(c,fade),b.slerp(d,fade)) for (a,b),(c,d) in zip(idle[0],pose)]
        else:pose=art[0]
        samples.append((121+j,pose))
    if actor.stone:samples+=list((301+i*12,pose) for i,pose in enumerate(art))
    animate('Preview',samples)
    rig['Stride metres']=actor.stride
    rig['Frames per walking cycle']=actor.steps
    b.ops.object.select_all(action='DESELECT')
    root.hide_set(True)
    ctx.view_layer.update()

if __name__=='__main__':
    main()

