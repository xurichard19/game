"""Build the reusable Greywater Blender cast from the project root."""
from pathlib import Path
import sys, math
import bpy as b, numpy as np
from mathutils import Vector
from math import sin, cos, pi
sys.path.insert(0,str(Path(__file__).parent))
import anatomy

out=Path('docs/design/characters').resolve()
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
scene=b.context.scene
scene.unit_settings.system='METRIC'

def material(name,rgb):
    m=b.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    if not m.node_tree:m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1)
    shader.inputs['Roughness'].default_value=.68
    return m

def link(name,data):
    o=b.data.objects.new(tag+' | '+name,data)
    group.objects.link(o)
    return o

def begin(name):
    global group,tag,bones
    tag=name
    group=b.data.collections.new(name)
    scene.collection.children.link(group)
    group.asset_mark()
    bones={}

def bone(name,parent,a,c):
    bones[name]=(parent,np.array(a,float),np.array(c,float))

def skeleton():
    global rig
    rig=link('Rig',b.data.armatures.new(tag))
    b.context.view_layer.objects.active=rig
    b.ops.object.mode_set(mode='EDIT')
    for name,(parent,a,c) in bones.items():
        e=rig.data.edit_bones.new(name)
        e.head=a
        e.tail=c
        if parent:e.parent=rig.data.edit_bones[parent]
    b.ops.object.mode_set(mode='OBJECT')
    rig.data.display_type='STICK'
    rig.show_in_front=False

def mesh(name,v,f,m):
    d=b.data.meshes.new(tag+' | '+name)
    d.from_pydata(v,[],f)
    d.update()
    d.materials.append(m)
    for p in d.polygons:p.use_smooth=True
    return link(name,d)

def subdiv(o,n=1):
    s=o.modifiers.new('Finish','SUBSURF')
    s.levels=s.render_levels=n

def bind(o,choices=None):
    o.parent=rig
    if isinstance(choices,str):
        o.vertex_groups.new(name=choices).add(list(range(len(o.data.vertices))),1,'REPLACE')
    else:
        v=np.array([p.co[:] for p in o.data.vertices])
        names=choices or list(bones)[1:]
        ds=[]
        for name in names:
            _,a,c=bones[name]
            axis=c-a
            t=np.clip((v-a)@axis/(axis@axis),.08,.92)
            ds.append(np.sum((v-a-t[:,None]*axis)**2,axis=1))
        ds=np.array(ds).T
        idx=ds.argsort()[:,:4]
        dist=np.take_along_axis(ds,idx,axis=1)
        w=np.exp((dist[:,:1]-dist)/(.0038 if tag=='Horse' else .00165))
        w[w<.01]=0
        w/=w.sum(1)[:,None]
        groups=[o.vertex_groups.new(name=n) for n in names]
        for i,row in enumerate(idx):
            for j,k in enumerate(row):
                if w[i,j]:groups[k].add([i],float(w[i,j]),'REPLACE')
    o.modifiers.new('Pose','ARMATURE').object=rig
    return o

def loft(name,rows,m,axis=2,n=20):
    # Radii in the two axes perpendicular to the ordered cross sections.
    v=[];f=[]
    for x,y,z,u,w in rows:
        for j in range(n):
            a=2*pi*j/n
            r=u*cos(a);s=w*sin(a)
            v.append((x+r,y+s,z) if axis==2 else (x,y+r,z+s))
    for i in range(0,len(v)-n,n):
        for j in range(n):
            a=i+j;c=i+(j+1)%n
            f.append((a,c,c+n,a+n))
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    obj=mesh(name,v,f,m)
    layer=obj.data.uv_layers.new()
    for p in obj.data.polygons:
        row,col=divmod(p.index,n)
        for j,k in enumerate(p.loop_indices):
            if len(p.vertices)==4:
                layer.data[k].uv=((col+int(j in (1,2)))/n,.72*(row+int(j>1))/(len(rows)-1))
            else:
                layer.data[k].uv=(.2+.4*(p.index-len(f)+2)+.12*cos(2*pi*j/n),.86+.12*sin(2*pi*j/n))
    return obj

def oval(name,center,r,m,joint):
    x,y,z=center
    rows=[(x,y,z+r[2]*sin(a),r[0]*cos(a),r[1]*cos(a)) for a in np.linspace(-1.53,1.53,16)]
    return bind(loft(name,rows,m),joint)

dark=material('Jet',(.009,.006,.005))
ivory=material('Sclera',(.58,.49,.38))
leather=material('Oiled hide',(.064,.033,.019))
brass=material('Buckle',(.39,.22,.078))
brass.metallic=.7
base,g=anatomy.read()
faces=np.array(g['body'])
uv=[];loops=[]
for line in Path('Tools/Figures/base.obj').read_text().splitlines():
    if line.startswith('vt '):uv.append(list(map(float,line.split()[1:3])))
    if line.startswith('f ') and len(loops)<len(faces):
        loops.append([int(t.split('/')[1])-1 for t in line.split()[1:]])
uv=np.array(uv)[loops]

def human(name,height,targets,color,haircolor,offset):
    begin(name)
    v=base.copy()
    for key,amount in targets.items():
        data=np.loadtxt(Path(__file__).with_name(key+'.target'))
        v[data[:,0].astype(int)]+=amount*data[:,[1,3,2]]*[.1,-.1,.1]
    v[:,2]-=v[:13380,2].min()
    v*=height/v[:13380,2].max()
    def joint(k):return v[np.unique(g['joint-'+k])].mean(0)
    hip=joint('pelvis');neck=joint('neck')
    bone('root',None,(0,0,0),(0,0,.12))
    bone('pelvis','root',hip,joint('spine-4'))
    bone('spine','pelvis',joint('spine-4'),joint('spine-2'))
    bone('chest','spine',joint('spine-2'),neck-[0,0,.055])
    bone('neck','chest',neck-[0,0,.055],neck+[0,0,.038])
    bone('head','neck',neck+[0,0,.038],joint('head-2'))
    for side in 'lr':
        def j(k):return joint(side+'-'+k)
        for key,parent,a,c in [('clavicle','chest','clavicle','shoulder'),('upper_arm','clavicle','shoulder','elbow'),('forearm','upper_arm','elbow','hand'),('hand','forearm','hand','finger-3-4'),('thigh','pelvis','upper-leg','knee'),('shin','thigh','knee','ankle'),('foot','shin','ankle','foot-1'),('toe','foot','foot-1','foot-2')]:
            suffix='.'+side.upper()
            bone(key+suffix,parent if parent in ('chest','pelvis') else parent+suffix,j(a),j(c))
    skeleton()
    skin=material(name+' | Skin',(.46,.254,.164))
    wool=material(name+' | Wool',color)
    hair=material(name+' | Hair',haircolor)
    hose=material(name+' | Hose',(.075,.067,.056))
    def part(label,mask,m,inflate=0):
        ids,fs=np.unique(faces[mask],return_inverse=True)
        o=mesh(label,v[ids],fs.reshape(-1,4),m)
        layer=o.data.uv_layers.new()
        layer.uv.foreach_set('vector',uv[mask].astype('f').ravel())
        if inflate:
            normals=np.array([p.normal[:] for p in o.data.vertices])
            o.data.vertices.foreach_set('co',(v[ids]+normals*inflate).astype('f').ravel())
            o.data.update()
        bind(o,'head' if label=='Crop' else None)
        if inflate:
            s=o.modifiers.new('Tailoring','SMOOTH')
            s.iterations=4
            s.factor=.48
            s=o.modifiers.new('Turned edge','SOLIDIFY')
            s.thickness=.003
        subdiv(o)
        return o
    body=part('Body',np.ones(len(faces),bool),skin)
    x,y,z=v[faces].mean(1).T
    x=abs(x)
    eye=joint('l-eye')
    waist=hip[2]+.096
    arm=(x>.22)&(z>hip[2])
    top=(z>waist-.076)&((z<neck[2]-.003)|((x>.082)&(z<neck[2]+.012)))&((x<.4)|(y>-.105))
    bottom=(z<waist+.01)&~arm
    # A fitted foundation stays opaque under removable garments.
    body.data.materials.append(hose)
    for i in np.flatnonzero((top|bottom)&(z<neck[2]-.05)&(x<.35)):
        body.data.polygons[int(i)].material_index=1
    shirt=part('Shirt',top,wool,.014)
    part('Breeches',bottom&(z>.19),hose,.008)
    for side in 'lr':
        ankle=joint(side+'-ankle')
        toe=joint(side+'-foot-2')
        h=height/1.75
        rows=[]
        for high,back,frontedge,r in [(-.01,.084,-.236,.074),(.009,.084,-.236,.074),(.055,.083,-.229,.072),(.084,.079,-.19,.071),(.118,.074,-.099,.062),(.155,.074,-.078,.062),(.268,.081,-.09,.073),(.276,.086,-.094,.077),(.296,.086,-.094,.077),(.298,.079,-.087,.073)]:
            rows.append((ankle[0]+(toe[0]-ankle[0])*.45*(high<.09),ankle[1]+(back+frontedge)*h/2,high*h,r*h,(back-frontedge)*h/2))
        suffix='.'+side.upper()
        boot=loft('Boot'+suffix,rows,leather)
        subdiv(bind(boot,['shin'+suffix,'foot'+suffix,'toe'+suffix]))
    rows=[]
    for high in [-.043,-.04,.002,.005]:
        band=v[:13380][(abs(v[:13380,2]-waist-high)<.02)&(abs(v[:13380,0])<.22)]
        rows.append((0,(band[:,1].min()+band[:,1].max())/2,waist+high,abs(band[:,0]).max()+.024,np.ptp(band[:,1])/2+.022))
    belt=loft('Belt',rows,leather,n=48)
    for vertex in belt.data.vertices:
        if vertex.co.y>0:
            vertex.co.y+=.025*min(1,vertex.co.y/.058)
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(belt.data)
    bmesh.ops.delete(bm,geom=[p for p in bm.faces if len(p.verts)>4],context='FACES')
    bm.to_mesh(belt.data)
    bm.free()
    subdiv(bind(belt,['pelvis','spine']))
    belt.modifiers.new('Edge','SOLIDIFY').thickness=.004
    front=y[(abs(z-waist)<.025)&(x<.04)].min()
    oval('Clasp',(0,front-.029,waist-.018),(.024,.006,.018),brass,'spine')
    for s in [-1,1]:
        p=eye*[s,1,1]
        oval('Eye',p,(.0135,)*3,ivory,'head')
        oval('Iris',p+[0,-.0126,0],(.006,.0016,.006),hair,'head')
        oval('Pupil',p+[0,-.014,0],(.0028,.0007,.0028),dark,'head')
    line=eye[2]+.052+.007*np.sin(72*x)-.115*np.clip((y-eye[1]+.01)/.132,0,1)
    part('Crop',(z>line)&(z>eye[2]-.057),hair,.009)
    if name.startswith('Woman'):
        oval('Knot',(0,v[:13380][v[:13380,2]>eye[2],1].max()+.022,eye[2]+.005),(.068,.052,.064),hair,'head')
    # Fit the brows to the individual forehead from the front.
    b.context.view_layer.update()
    for sign in (-1,1):
        ridge=[]
        for t in np.linspace(0,1,13):
            a=sign*(.011+.044*t)
            h=eye[2]+.017+.005*sin(t*pi)-.003*t
            hit,pt,_,_=body.ray_cast((a,-.6,h),(0,1,0))
            if hit:
                ridge.append((*pt,.0019,.001+.0025*sin(pi*(t+.1)*.86)))
        if sign<0:ridge.reverse()
        if len(ridge)>2:subdiv(bind(loft('Brow',ridge,hair,0,10),'head'))
    # Raised neckband and small horn fastenings.
    collar=loft('Collar',[(0,neck[1],neck[2]+dz,r,r*.81) for dz,r in [(-.053,.114),(-.046,.109),(-.017,.085),(.001,.08),(.004,.079)]],wool)
    bm=bmesh.new()
    bm.from_mesh(collar.data)
    bmesh.ops.delete(bm,geom=[p for p in bm.faces if len(p.verts)>4],context='FACES')
    bm.to_mesh(collar.data)
    bm.free()
    subdiv(bind(collar,['neck','chest']))
    collar.modifiers.new('Edge','SOLIDIFY').thickness=.004
    for i in range(3):
        z0=neck[2]-.079-i*.033
        hit,pt,_,_=shirt.ray_cast((0,-.6,z0),(0,1,0))
        if hit:oval('Button',pt,(.007,.005,.007),leather,'chest')
    rig.location.x=offset
    group.instance_offset=rig.location

if __name__ == '__main__':
    human('Man 30',1.79,{'male-young':.88,'male-old':.12},(.119,.18,.17),(.049,.022,.011),-3.5)
    human('Woman 20',1.67,{'female-young':1},(.285,.124,.078),(.105,.041,.015),-2.37)
    human('Boy 15',1.61,{'male-child':.36,'male-young':.64},(.185,.204,.131),(.163,.078,.028),-1.28)
    human('Man 60',1.75,{'male-old':.92,'male-young':.08},(.145,.151,.174),(.235,.209,.18),-.17)
    human('Woman 60',1.62,{'female-old':.93,'female-young':.07},(.24,.163,.133),(.35,.32,.285),.94)


def horse_rig():
    bone('root',None,(0,0,0),(0,0,.2))
    bone('barrel','root',(.64,0,1.22),(-.52,0,1.26))
    bone('neck','barrel',(-.52,0,1.26),(-1.01,0,1.82))
    bone('head','neck',(-1.01,0,1.82),(-1.43,0,1.48))
    bone('tail','barrel',(.88,0,1.45),(1.14,0,.35))
    legs=[]
    for s in [-1,1]:
        for rear in [False,True]:
            y=s*(.17 if rear else .155)
            path=[(.62,1.34),(.43,.86),(.81,.52),(.74,.175),(.64,.045)] if rear else [(-.47,1.34),(-.41,.91),(-.58,.54),(-.59,.175),(-.67,.045)]
            parent='barrel'
            names=[]
            for i,(a,c) in enumerate(zip(path,path[1:])):
                k=('hind' if rear else 'fore')+str(i)+('.L' if s>0 else '.R')
                bone(k,parent,(a[0],y,a[1]),(c[0],y,c[1]))
                names.append(k)
                parent=k
            legs.append((rear,y,names))
    skeleton()
    return legs

def horse():
    begin('Horse')
    coat=material('Bay | Coat',(.226,.081,.033))
    mane=material('Bay | Points',(.032,.017,.012))
    horn=material('Bay | Hooves',(.082,.065,.051))
    legs=horse_rig()
    mass=[]
    def section(rows,axis=2):
        mass.append(loft('Volume',rows,coat,axis,32))
    section([(x,0,z,r,h) for x,z,r,h in [
        (-.82,1.15,.076,.12),(-.75,1.19,.22,.254),(-.58,1.21,.3,.36),(-.42,1.22,.32,.38),
        (-.26,1.19,.327,.365),(-.05,1.156,.353,.36),(.17,1.16,.342,.349),(.37,1.2,.288,.309),
        (.58,1.226,.34,.325),(.74,1.216,.333,.318),(.9,1.19,.245,.266),(.984,1.21,.095,.15)]],0)
    section([(x,0,z,r,w) for x,z,r,w in [
        (-.6,1.17,.228,.23),(-.633,1.37,.292,.228),(-.692,1.52,.278,.193),
        (-.785,1.65,.217,.15),(-.88,1.78,.179,.116),(-.973,1.874,.132,.099),(-1.04,1.91,.07,.062)]])
    section([(x,0,z,r,h) for x,z,r,h in [
        (-1.54,1.445,.052,.048),(-1.5,1.448,.093,.091),(-1.433,1.485,.102,.116),
        (-1.363,1.56,.085,.126),(-1.274,1.67,.099,.144),(-1.19,1.74,.135,.17),
        (-1.112,1.773,.139,.178),(-1.028,1.78,.106,.153),(-.98,1.81,.066,.091)]],0)
    for s in [-1,1]:
        section([(-1.078,s*.063,1.86,.062,.05),(-1.087,s*.076,1.96,.051,.037),(-1.115,s*.091,2.035,.032,.024),(-1.14,s*.095,2.082,.008,.008)])
        oval('Eye',(-1.234,s*.114,1.794),(.028,.016,.021),dark,'head')
        oval('Nostril',(-1.482,s*.087,1.493),(.032,.012,.02),dark,'head')
    for rear,y,names in legs:
        x=.74 if rear else -.59
        rows=[(x-.048,.067,.06,.056),(x-.021,.121,.044,.043),(x,.17,.052,.049),(x+.006,.21,.047,.044)]
        rows+=([(.79,.41,.039,.034),(.816,.506,.065,.049),(.802,.56,.076,.058),(.73,.666,.096,.072),(.61,.79,.144,.098),(.556,.89,.199,.126),(.61,1.04,.26,.157),(.679,1.2,.266,.156),(.68,1.32,.225,.134),(.68,1.42,.16,.089),(.68,1.48,.1,.042)] if rear else
               [(-.58,.421,.039,.035),(-.584,.523,.054,.047),(-.58,.576,.056,.051),(-.548,.714,.079,.067),(-.493,.848,.108,.091),(-.47,.952,.156,.122),(-.54,1.154,.191,.146),(-.492,1.412,.126,.1)])
        section([(a,y,z,r,w) for a,z,r,w in rows])
        hoof=loft('Hoof',[(x+a,y,z,r,w) for a,z,r,w in [(-.076,0,.094,.075),(-.076,.012,.094,.075),(-.059,.083,.074,.062),(-.05,.103,.064,.06)]],horn)
        bind(hoof,names[-1])
        bevel=hoof.modifiers.new('Rim','BEVEL')
        bevel.width=.004
        bevel.segments=2
    b.ops.object.select_all(action='DESELECT')
    for o in mass:o.select_set(True)
    b.context.view_layer.objects.active=o=mass[0]
    b.ops.object.join()
    o.name='Horse | Body'
    o.data.remesh_voxel_size=.012
    b.ops.object.voxel_remesh()
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.append(mane)
    for p in o.data.polygons:
        if p.center.z<.43:p.material_index=1
    b.ops.object.mode_set(mode='EDIT')
    b.ops.mesh.select_all(action='SELECT')
    b.ops.mesh.vertices_smooth(factor=.72,repeat=7)
    b.ops.uv.smart_project(island_margin=.002)
    b.ops.object.mode_set(mode='OBJECT')
    bind(o,[k for k in bones if k not in ('tail','root')])
    tail=loft('Tail',[(x,0,z,r,w) for x,z,r,w in [(1.17,.257,.03,.038),(1.175,.34,.087,.072),(1.13,.53,.093,.077),(1.092,.92,.061,.058),(1.05,1.25,.08,.069),(.955,1.436,.084,.07),(.846,1.463,.059,.041)]],mane)
    subdiv(bind(tail,'tail'),2)
    for i in range(14):
        a=2*pi*i/14
        strand=loft('Switch',[(x+r*cos(a),r*sin(a),z,w,w*.88) for x,z,r,w in [(1.19,.173+.103*sin(3*a),.076,.006),(1.18,.345,.087,.029),(1.13,.55,.083,.032),(1.08,.94,.058,.021),(1.053,1.23,.063,.032),(.902,1.42,.045,.018)]],mane,n=8)
        subdiv(bind(strand,'tail'))
    for i in range(16):
        t=i/15
        x=-1.085+.675*t
        z=1.926-.33*t+.045*sin(pi*t)
        lock=loft('Mane',[(x+.073,.139,z-.246,.009,.006),(x+.027,.132,z-.16,.063,.023),(x,.068,z-.043,.063,.044),(x,0,z+.041,.053,.028),(x-.014,0,z+.058,.021,.011)],mane,n=10)
        subdiv(bind(lock,['neck','head','barrel']))
    rig.location.x=3.11
    group.instance_offset=rig.location
    rig.rotation_euler.z=.34

if __name__ == '__main__':
    horse()


    begin('Studio')
    group.asset_clear()
    floor=mesh('Slate',[(-80,-80,-.011),(80,-80,-.011),(80,80,-.011),(-80,80,-.011)],[(0,1,2,3)],material('Slate',(.145,.155,.16)))
    def aim(o,xyz,target):
        o.location=xyz
        o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    for xyz,power,size,col in [((-3,-4,6),830,5,(1,.87,.75)),((3,2,5),1100,4,(.81,.88,1)),((4,-4,3),350,4,(1,.95,.9))]:
        light=link('Softbox',b.data.lights.new('Softbox','AREA'))
        light.data.energy=power
        light.data.shape='DISK'
        light.data.size=size
        light.data.color=col
        aim(light,xyz,(0,0,1))
    scene.world=b.data.worlds.new('Cloud')
    scene.world.color=(.32,.34,.38)
    cam=scene.camera=link('Lineup',b.data.cameras.new('Lineup'))
    cam.data.type='ORTHO'
    cam.data.ortho_scale=8.75
    aim(cam,(.11,-13,2.31),(.11,0,1))
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_x=2400
    scene.render.resolution_y=740
    scene.render.resolution_percentage=100
    scene.render.filepath='//ValeBases.png'
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
    b.ops.object.select_all(action='DESELECT')
    b.ops.wm.save_as_mainfile(filepath=str(out/'ValeBases.blend'),compress=True)
    b.ops.render.render(write_still=True)



