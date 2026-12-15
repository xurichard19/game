"""Blender 5.3. Run from project root with blender -b -t 12 -P Tools/VillainStudies.py"""
import bpy as b, math, random, sys
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
out=Path.cwd()/'docs/design/characters'
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
rng=random.Random(137)
def mat(name,c,metal=0,scale=35):
    m=b.data.materials.new(name); m.use_nodes=True
    m.diffuse_color=(*c,1)
    n=m.node_tree.nodes; link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=.76-.4*metal
    tex=n.new('ShaderNodeTexCoord'); tex.location=(-900,0)
    noise=n.new('ShaderNodeTexNoise'); noise.location=(-700,0)
    noise.inputs['Scale'].default_value=scale; noise.inputs['Detail'].default_value=5
    link(tex.outputs['Object'],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB'); ramp.location=(-420,100)
    for e,f,t in zip(ramp.color_ramp.elements,[.23,1.4],[.32,.68]):
        e.position=t;e.color=(*(v*f for v in c),1)
    link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.location=(-300,-210)
    bump.inputs['Strength'].default_value=.45;bump.inputs['Distance'].default_value=.004
    link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    return m
stone=mat('Limewash',(.46,.43,.36),0,18)
ash=mat('Grey freestone',(.26,.28,.26),0,14)
gold=mat('Tarnished brass',(.49,.27,.075),.75)
dark=mat('Recess',(.004,.003,.004))
wool=mat('Peat wool',(.046,.056,.06),0,82)
hide=mat('Waxed hide',(.068,.034,.022),.14)
red=mat('Madder',(.33,.032,.014),0,54)
bone=mat('Old ivory',(.56,.42,.28))
def group(name,x):
    global root,col
    col=b.data.collections.new(name);sc.collection.children.link(col)
    root=b.data.objects.new(name,None);col.objects.link(root);root.location.x=x
def finish(o,name,m):
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o);o.name=name;o.parent=root;o.data.materials.append(m)
    for p in getattr(o.data,'polygons',[]):p.use_smooth=True
    return o
def ball(name,pos,r,m,rot=(0,0,0)):
    b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=pos)
    o=finish(b.context.object,name,m);o.scale=r;o.rotation_euler=rot
    return o
def line(name,pts,r,m,loop=False):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
    s=d.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=loop
    for p,v in zip(s.points,pts):p.co=(*v[:3],1);p.radius=v[3] if len(v)>3 else 1
    return finish(b.data.objects.new(name,d),name,m)
def ring(x,y,z,r,t,m):
    line('Ring',[(x+r*sin(i*pi/40),y,z+r*cos(i*pi/40)) for i in range(80)],t,m,True)
def robe(name,rows,m,fold=.0,count=12,hem=0,trim=None,split=0):
    N=128;v=[];faces=[]
    for j,row in enumerate(rows):
        z,w,d,x,y=row[:5]; weight=row[5] if len(row)>5 else 1
        for i in range(N):
            a=(i/N-.5)*(2*pi-2*split)+pi
            f=1+weight*fold*(sin(count*a+2*z+.65*sin(4*a))+.45*sin((count+4)*a-3*z))
            v.append((x+w*sin(a)*f,y-d*cos(a)*f,z+(hem*(cos(2*a)*.65+sin(5*a)*.25+.1*sin(19*a)) if j==0 else 0)))
            if j and (i<N-1 or not split):
                k=j*N+i;l=j*N+(i+1)%N;faces.append((k-N,l-N,l,k))
    if not split:faces.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
    o=finish(b.data.objects.new(name,mesh),name,m)
    if split:
        mod=o.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.008
    if trim:line('Binding',v[:N],.006,trim,not split)
    return o
def limb(a,c,r,m):
    u=Vector(c)-Vector(a)
    o=ball('Sleeve',(Vector(a)+Vector(c))/2,(r,r,u.length/2+r*.53),m)
    o.rotation_euler=u.to_track_quat('Z','Y').to_euler()
def hand(x,y,z,s,m):
    ball('Palm',(x,y,z),(.049,.037,.065),m)
    for i in range(4):
        a=x+s*(i-1.5)*.021
        line('Finger',[(a,y-.018,z-.019),(a,y-.032,z-.064),(a-s*.009,y-.017,z-.096+abs(i-1)*.009,.8)],.011,m)
    limb((x-s*.034,y-.014,z+.018),(x-s*.055,y-.039,z-.036),.018,m)
def hood(x,z,m,edge):
    robe('Cowl',[(z-.19,.21,.17,x,.01),(z-.06,.171,.17,x,.015),(z+.12,.155,.16,x,.01),(z+.19,.125,.136,x,.023),(z+.237,.065,.09,x,.045),(z+.25,.01,.025,x,.07)],m,.055,9)
    ball('Shadow',(x,-.126,z),(.132,.082,.172),dark)
    pts=[(x+dx,-.211+.055*abs(dx),z+dz) for dx,dz in [(-.182,-.21),(-.14,-.09),(-.134,.028),(-.104,.104),(-.06,.14),(0,.175),(.06,.14),(.104,.104),(.134,.028),(.14,-.09),(.182,-.21)]]
    for i,(a,y,h) in enumerate(pts):
        line('Hood pleat',[(a,y,h),(a*1.03,.017,h+.072),(x+(a-x)*.64,.13,h+.018)],.047,m)
    line('Hood welt',[(a,y-.044,h) for a,y,h in pts],.009,edge)
group('I   The Bell Mourner',-.64)
robe('Octave',[(0,.39,.32,0,0),(.055,.39,.32,0,0),(.075,.36,.29,0,0),(.109,.36,.29,0,0)],ash)
robe('Shroud',[(.11,.327,.247,0,0),(.16,.32,.24,0,0),(.49,.272,.20,.012,0),(.85,.245,.18,.02,0),(1.17,.18,.143,0,0),(1.5,.24,.16,0,0),(1.61,.14,.1,0,0)],stone,.119,16,0,ash)
for r in [.32,.35]:ring(0,.17,1.78,r,.012,gold)
for i in range(-12,13):
    a=i*.151
    line('Votive ray',[(sin(a)*r,.17,1.78+cos(a)*r,f) for r,f in [(.29,.4),(.35,1),(.47 if i%2==0 else .395,.03)]],.018,gold)
for s in [-1,1]:
    limb((s*.222,0,1.47),(s*.268,-.15,1.13),.104,ash)
    robe('Hanging sleeve',[(.69,.08,.092,s*.289,-.116),(.92,.102,.12,s*.275,-.125),(1.15,.109,.134,s*.25,-.141),(1.29,.079,.098,s*.228,-.14)],ash,.105,10,.055,stone)
    limb((s*.27,-.17,1.15),(s*.091,-.312,1.32),.076,stone)
    hand(.061*s,-.332,1.332,s,stone)
robe('Mantle',[(1.32,.336,.21,0,0),(1.46,.334,.223,0,0),(1.55,.292,.199,0,0),(1.63,.169,.14,0,0)],ash,.072,14,-.102,stone)
hood(0,1.77,stone,gold)
for i in range(-3,4):
    x=i*.022
    line('Tear',[(x,-.211,1.885-abs(x)),(x,-.214,1.74),(x,-.21,1.622+abs(x)*.6,.25)],.004,gold)
ring(0,-.35,1.26,.043,.009,gold)
robe('Passing bell',[(1.043,.103,.103,0,-.35),(1.061,.103,.103,0,-.35),(1.088,.078,.078,0,-.35),(1.196,.052,.052,0,-.35),(1.222,.02,.02,0,-.35)],gold)
ball('Clapper',(0,-.35,1.038),(.026,)*3,gold)
group('II   The Watchman',.62)
for s in [-1,1]:
    x=s*.129;y=s*.095
    ball('Boot',(x,y-.052,.069),(.084,.16,.068),hide)
    ball('Sole',(x,y-.052,.029),(.086,.164,.028),dark)
    robe('Boot shaft',[(.08,.079,.081,x,y),(.19,.061,.073,x,y),(.38,.088,.099,x,y),(.421,.095,.105,x,y)],hide,.048,9,.01)
    limb((x,y,.33),(s*.093,0,1),.095,wool)
robe('Tunic',[(.68,.211,.149,0,0),(1,.178,.15,0,0),(1.33,.204,.15,-.04,0),(1.54,.242,.14,-.092,0),(1.6,.098,.111,-.108,0)],wool,.04)
robe('Split riding coat',[(.26,.323,.223,.035,.077),(.63,.26,.201,.018,.025),(.98,.198,.17,0,0),(1.17,.177,.161,-.017,0)],wool,.09,11,.092,hide,.39)
for s in [-1,1]:
    a=(-.088+s*.213,0,1.48);c=(s*.289-.053,-.065,1.16)
    end=(-.443,-.233,1.375) if s<0 else (.259,-.176,.851)
    limb(a,c,.087,wool);limb(c,end,.076,hide)
    hand(*end,s,hide)
    for j in range(3):
        p=Vector(c).lerp(Vector(end),.42+j*.147)
        u=(Vector(end)-Vector(c)).normalized()
        limb(p-u*.012,p+u*.012,.081,wool)
robe('Belt',[(1.03,.205,.179,0,0),(1.107,.201,.179,0,0)],hide,0,12,0,gold)
line('Buckle',[(x,-.188,z) for x,z in [(-.046,1.04),(.046,1.04),(.046,1.101),(-.046,1.101)]],.009,gold,True)
for i in range(5):
    ball('Button',(-i*.014,-.162,1.144+i*.064),(.011,)*3,gold)
ring(.155,-.165,.977,.069,.008,gold)
for i in range(4):
    x=.102+i*.035;z=.906+.015*abs(i-1);h=z-.105-rng.random()*.085
    ring(x,-.18,z,.019,.0045,gold)
    line('Key',[(x,-.18,z-.019),(x+.014,-.185,h),(x+.034,-.185,h)],.005,gold)
    line('Ward',[(x+.012,-.185,h+.015),(x+.03,-.185,h+.015)],.005,gold)
robe('Shoulder cape',[(1.308,.356,.231,-.066,0),(1.48,.324,.21,-.092,0),(1.566,.25,.18,-.111,0),(1.619,.133,.13,-.124,0)],wool,.064,13,.077,hide)
hood(-.156,1.743,wool,hide)
x=-.156
robe('Funeral mask',[(1.618,.023,.035,x,-.205),(1.708,.08,.059,x,-.186),(1.762,.093,.054,x,-.18),(1.845,.069,.036,x,-.178)],bone)
for s in [-1,1]:
    ball('Eye slit',(x+s*.042,-.233,1.756),(.034,.013,.011),dark,(0,-s*.22,0))
    line('Stain',[(x+s*.054,-.232,1.75),(x+s*.049,-.229,1.71,.3)],.004,hide)
line('Bridge',[(x,-.235,1.786,.25),(x,-.263,1.707,1),(x,-.246,1.685,.25)],.014,bone)
for i in range(3):
    ball('Scarf',(-.14,-.082,1.547+i*.039),(.216,.199,.059),red,(.1,.13*(-1)**i,0))
robe('Scarf tail',[(.824,.057,.021,-.185,-.206),(1.176,.062,.022,-.159,-.2),(1.45,.076,.036,-.177,-.234),(1.585,.068,.042,-.213,-.238)],red,.14,6,.042)
group('Studio',0)
floor=mat('Slate',(.072,.089,.104),0,3)
b.ops.mesh.primitive_plane_add(size=200);finish(b.context.object,'Floor',floor)
sc.world=b.data.worlds.new('Haar');sc.world.color=(.17,.2,.245)
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(pos,power,size,color):
    b.ops.object.light_add(type='AREA',location=pos);o=b.context.object
    o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,1))
light((-3,-3,4),360,2.3,(1,.85,.68))
light((3,-2,2.6),165,2,(.56,.72,1))
light((1,1.6,3),480,1.6,(1,.72,.45))
b.ops.object.camera_add(location=(1.45,-8,2.36))
cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=2.83;aim(cam,(0,0,1.115))
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
if any(d.type=='OPTIX' for d in prefs.devices):
    for d in prefs.devices:d.use=d.type=='OPTIX'
    sc.cycles.device='GPU'
sc.render.resolution_x=1600;sc.render.resolution_y=1440
sc.render.filepath='//Pair.png'
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
b.ops.object.select_all(action='DESELECT')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Greywater.blend'))
b.ops.render.render(write_still=True)
