"""Greywater bay horse, second study. Run from the project root with Blender 5.3."""
from pathlib import Path
import sys, random
from math import sin,cos,pi
import numpy as np
import bpy as b
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).parent))
import ValeBases as B
from ValeBases import loft,bind,material,mesh,subdiv,scene,out

rng=random.Random(893)
B.begin('Horse')
legs=B.horse_rig()
B.group.name='Greywater Bay'
B.group.asset_data.description='Bay horse with independent mane, tail and hoof details. Same rig as ValeBases.'
coat=material('Burnished bay',(.185,.048,.017))
skin=material('Soft muzzle',(.046,.028,.024))
black=material('Depth',(.003,.0015,.001))
hoof=material('Striated horn',(.084,.062,.047))
eye=material('Cornea',(.012,.005,.002))
hair=[material('Ebony %d'%i,c) for i,c in enumerate([(.014,.009,.008),(.028,.015,.011),(.045,.022,.012),(.008,.005,.005)])]

def shader(m):
    return m.node_tree.nodes.get('Principled BSDF')
shader(eye).inputs['Roughness'].default_value=.135
shader(eye).inputs['Coat Weight'].default_value=.6
for m in hair:
    shader(m).inputs['Roughness'].default_value=.44

def grain(m,scale,strength,stretch):
    nt=m.node_tree
    def node(t,x,y):
        a=nt.nodes.new('ShaderNode'+t)
        a.location=x,y
        return a
    coord=node('TexCoord',-1050,-290)
    mult=node('VectorMath',-820,-290)
    mult.operation='MULTIPLY'
    mult.inputs[1].default_value=stretch
    noise=node('TexNoise',-590,-290)
    noise.inputs['Scale'].default_value=scale
    bump=node('Bump',-260,-260)
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=.0014
    for a,c in [(coord.outputs['Generated'],mult.inputs[0]),(mult.outputs[0],noise.inputs[0]),(noise.outputs[0],bump.inputs['Height']),(bump.outputs[0],shader(m).inputs['Normal'])]:
        nt.links.new(a,c)
grain(coat,260,.21,(1,1.1,3))
grain(hoof,66,.35,(1,1,.075))
shader(coat).inputs['Roughness'].default_value=.51
shader(coat).inputs['Sheen Weight'].default_value=.09
paint=coat.node_tree.nodes.new('ShaderNodeVertexColor')
paint.layer_name='Bay'
paint.location=-320,230
coat.node_tree.links.new(paint.outputs[0],shader(coat).inputs['Base Color'])

mass=[]
def volume(rows,axis=2):
    o=loft('Sculpt',rows,coat,axis,48)
    mass.append(o)
    return o
# Chest, withers, barrel, loin and croup.
volume([(x,0,(top+low)/2,w,(top-low)/2) for x,w,low,top in [
    (-.85,.06,1.065,1.19),(-.802,.173,.967,1.29),(-.735,.246,.906,1.364),
    (-.62,.29,.859,1.497),(-.48,.306,.844,1.585),(-.389,.305,.829,1.607),
    (-.28,.313,.806,1.565),(-.14,.346,.78,1.531),(.032,.359,.777,1.514),
    (.167,.34,.809,1.512),(.306,.301,.87,1.525),(.422,.305,.9,1.549),
    (.573,.343,.905,1.587),(.717,.341,.912,1.575),(.844,.302,.935,1.53),
    (.935,.213,1.014,1.464),(.986,.114,1.106,1.386),(1.003,.033,1.19,1.31)]],0)
volume([((fore+crest)/2,0,z,(crest-fore)/2,w) for z,fore,crest,w in [
    (1.11,-.796,-.37,.206),(1.27,-.84,-.305,.24),(1.413,-.861,-.302,.228),
    (1.52,-.899,-.334,.199),(1.6,-.938,-.443,.176),(1.69,-1.034,-.566,.156),
    (1.768,-1.079,-.674,.136),(1.846,-1.045,-.789,.11),(1.90,-1.08,-.885,.082),
    (1.93,-1.087,-.974,.049)]])
# Oblique skull with a hollow beneath the cheek and broad projecting lips.
origin=V((-1.445,0,1.396))
along=V((.637,0,.771)).normalized()
up=V((-along.z,0,along.x))
def face(t,y,h):
    return origin+along*t+up*h+V((0,y,0))
skull=volume([(t,0,(u+l)/2,r,(u-l)/2) for t,r,l,u in [
    (-.047,.035,-.025,.043),(-.037,.071,-.063,.079),(-.012,.092,-.084,.098),
    (.025,.102,-.09,.105),(.069,.102,-.094,.108),(.116,.085,-.085,.101),
    (.166,.076,-.072,.097),(.245,.084,-.078,.097),(.306,.097,-.104,.105),
    (.37,.115,-.147,.114),(.436,.132,-.172,.122),(.50,.129,-.162,.121),
    (.572,.108,-.119,.103),(.623,.081,-.072,.069),(.655,.038,-.032,.036)]],0)
for p in skull.data.vertices:p.co=face(*p.co)
for s in (-1,1):
    volume([(-1.062+dx,s*y,z,r,w) for dx,y,z,r,w in [
        (.01,.057,1.846,.065,.043),(.0,.07,1.933,.041,.034),(-.008,.081,1.975,.044,.035),
        (-.023,.094,2.034,.034,.027),(-.042,.106,2.087,.013,.012),(-.05,.11,2.099,.004,.004)]])
for rear,y,names in legs:
    x=.74 if rear else -.59
    rows=[(x-.049,.063,.055,.048),(x-.033,.101,.054,.046),(x-.014,.143,.047,.041),
          (x+.003,.18,.055,.05),(x+.012,.21,.051,.044),(x+.01,.249,.037,.032)]
    rows+=([(.782,.395,.037,.033),(.809,.47,.045,.042),(.819,.516,.063,.049),(.804,.559,.079,.048),
        (.762,.61,.077,.054),(.709,.684,.102,.073),(.615,.757,.147,.094),
        (.535,.843,.188,.121),(.55,.917,.225,.142),(.626,1.05,.268,.166),
        (.683,1.193,.282,.174),(.673,1.319,.265,.165),(.64,1.432,.213,.135),(.606,1.524,.119,.065)] if rear else
        [(-.579,.412,.036,.031),(-.583,.478,.041,.035),(-.59,.522,.056,.048),(-.589,.563,.054,.046),
         (-.575,.615,.051,.047),(-.551,.719,.079,.068),(-.515,.8,.097,.08),
         (-.483,.88,.112,.096),(-.48,.938,.153,.108),(-.537,1.027,.194,.126),
         (-.567,1.142,.204,.149),(-.538,1.238,.19,.154),(-.481,1.347,.156,.141),
         (-.429,1.456,.117,.094),(-.415,1.526,.07,.047)])
    volume([(a,y,z,r,w) for a,z,r,w in rows])
    for label,mat,rings in [
        ('Hoof',hoof,[(0,-.076,.093,.074),(.009,-.076,.093,.074),(.062,-.057,.076,.065),(.087,-.048,.067,.058),(.098,-.044,.059,.051)]),
        ('Sole',hair[0],[(0,-.077,.094,.075),(.009,-.077,.094,.075),(.014,-.075,.092,.074)]),
        ('Coronet',hair[1],[(.077,-.05,.071,.061),(.087,-.047,.071,.062),(.101,-.042,.063,.056),(.119,-.031,.05,.045)])]:
        obj=loft(label,[(x+a,y,z,r,w) for z,a,r,w in rings],mat,n=36)
        for p in obj.data.vertices:
            p.co.z*=1-2.38*(p.co.x-x+.048)
        bind(obj,names[-1])
        bevel=obj.modifiers.new('Worn edge','BEVEL')
        bevel.width=.002
        bevel.segments=3
b.ops.object.select_all(action='DESELECT')
for obj in mass:obj.select_set(True)
b.context.view_layer.objects.active=body=mass[0]
b.ops.object.join()
body.name='Horse | Body'
body.data.remesh_voxel_size=.0065
b.ops.object.voxel_remesh()
b.ops.object.mode_set(mode='EDIT')
b.ops.mesh.select_all(action='SELECT')
b.ops.mesh.vertices_smooth(factor=.72,repeat=13)
b.ops.object.mode_set(mode='OBJECT')


# Model planes and coat markings on the continuous surface, before skinning.
d=body.data
q=np.empty(len(d.vertices)*3,dtype='f')
d.vertices.foreach_get('co',q)
v=q.reshape(-1,3)
x,y,z=v.T
Y=abs(y)
def gauss(a,c,w):return np.exp(-((a-c)/w)**2)
def fade(a):return np.clip(a,0,1)
t=(v-origin[:])@along[:]
h=(v-origin[:])@up[:]
def plane(a,c,w,b,k,r):return gauss(a,c,w)*gauss(b,k,r)
def flank(a,c,w,r,slant=0):return plane(x+(z-c)*slant,a,w,z,c,r)
lift=(.027*flank(-.566,1.207,.128,.199,-.56)-.018*flank(-.406,1.19,.046,.212,-.57)
      +.018*flank(-.419,1.052,.062,.116,.32)-.011*flank(-.307,.944,.046,.121)
      -.022*flank(.355,1.191,.085,.182,.36)+.031*flank(.532,1.121,.133,.225,-.52)
      -.018*flank(.691,1.089,.043,.217,-.52)+.021*flank(.821,1.118,.091,.175,-.23)
      +.013*flank(-.758,1.523,.061,.224,.74)-.015*flank(-.78,1.451,.039,.196,.55)
      +.009*flank(-.63,1.598,.078,.214,1.02))
y+=np.sign(y)*fade(Y/.16)*lift
y+=np.sign(y)*fade(Y/.066)*(.013*plane(t,.412,.094,h,-.079,.081)
    -.012*plane(t,.38,.055,h,.047,.036)+.009*plane(t,.418,.06,h,.076,.027)
    +.009*plane(t,.29,.082,h,.004,.014)-.009*plane(t,.197,.094,h,-.036,.031))
# Muzzle, star and interrupted stripe, dapples, countershading, black leg points.
fuzz=.31*np.sin(109*x+52*z)*np.cos(83*z+53*y)+.15*np.sin(198*y+189*z)
def tint(c,other,m):
    return c+(np.array(other)-c)*fade(m)[:,None]
color=np.tile([.168,.044,.015],(len(v),1))
color=tint(color,[.345,.122,.042],fade((1.32-z)*1.8)*fade((z-.65)*4)+.55*flank(.314,1.079,.18,.184))
color=tint(color,[.055,.018,.009],fade((z-1.33)*3)*fade((x+1.1)*3))
color*= (1+.085*fuzz+.052*np.sin(50*x+5*np.cos(z*32))*np.cos(46*z+3*np.cos(x*28))*fade(Y*4))[:,None]
color=tint(color,[.018,.012,.01],(.788-z+.043*np.sin(x*19)+.027*fuzz)*4)
color=tint(color,[.042,.027,.025],(.2-t+fuzz*.016)*8*fade((-x-.97)*6))
color=tint(color,[.022,.01,.006],(z-1.986)*11)
white=fade((.028+.006*fuzz+.004*np.sin(119*t)-abs(y-.005*np.sin(42*t)))*320)*gauss(t,.46,.055)
white+=fade((.009+.003*fuzz-abs(y-.007*np.sin(38*t)))*370)*gauss(t,.35,.099)
color=tint(color,[.78,.712,.59],white*fade((h-.068)*37)*fade((-x-1.05)*10))
color=tint(color,[.58,.494,.391],(x>.4)*(y<0)*fade((.262+.026*np.sin(x*54)+.012*fuzz-z)*80))
attr=d.color_attributes.new(name='Bay',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',np.column_stack((color,np.ones(len(v)))).astype('f').ravel())
d.vertices.foreach_set('co',v.ravel())
d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),dtype=bool))
d.update()
b.context.view_layer.update()

from mathutils.bvhtree import BVHTree
tree=BVHTree.FromObject(body,b.context.evaluated_depsgraph_get())
def surface(pos,direction):
    p,n,_,_=tree.ray_cast(pos,direction)
    if p is None:raise ValueError(tuple(pos))
    return p,n

def cheek(t,h,s):
    return surface(face(t,s*.39,h),(0,-s,0))[0]

# Tapered sweeps grouped by material and attachment for easier editing.
batches={}
def sweep(label,pts,radii,mat,bone='head',n=8):
    vs,fs=batches.setdefault((label,mat,bone),([],[]))
    start=len(vs)
    for i,p in enumerate(pts):
        u=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        a=u.orthogonal().normalized() if i==0 else (a-u*u.dot(a)).normalized()
        c=u.cross(a)
        for j in range(n):
            angle=2*pi*j/n
            vs.append(p+radii[i]*(a*cos(angle)+c*sin(angle)))
            if i:
                k=start+n*(i-1)
                l=k+j;m=k+(j+1)%n
                fs.append((l,m,m+n,l+n))
    fs.extend([tuple(reversed(range(start,start+n))),tuple(range(len(vs)-n,len(vs)))])
def trace(label,pts,r,mat,bone='head'):
    sweep(label,pts,[r*(.08+.92*abs(sin(pi*i/(len(pts)-1)))**.56) for i in range(len(pts))],mat,bone)
def patch(label,center,A,C,N,width,height,depth,mat):
    rings=9;n=36
    vs=[center+depth*N];fs=[]
    for k in range(1,rings+1):
        r=k/rings
        for i in range(n):
            a=2*pi*i/n
            vs.append(center+A*(width*r*cos(a))+C*(height*r*sin(a))+N*(depth*(1-r*r)))
            j=1+(k-1)*n+i;l=1+(k-1)*n+(i+1)%n
            fs.append((0,j,l) if k==1 else (j-n,j,l,l-n))
    bind(mesh(label,vs,fs,mat),'head')

for s in [-1,1]:
    side=V((0,s,0))
    # Project folds and lids onto each side of the skull.
    def socket(f,g):
        t0=.38+.031*f
        h0=.047-.006*f+g*.017*max(0,1-f*f)**.72
        p=cheek(t0,h0,s)
        return p+side*(.0015+(.004+.009*(1-g*g))*(1-f*f))
    vs=[socket(f,g) for f in np.linspace(-.999,.999,37) for g in np.linspace(-1,1,21)]
    fs=[(i,i+21,i+22,i+1)[:: -s] for i in range(36*21) if i%21!=20]
    bind(mesh('Eye',vs,fs,eye),'head')
    for slope in [-1,1]:
        pts=[]
        for f in np.linspace(-1,1,27):
            pts.append(socket(f,slope))
        trace('Eyelids',pts,.0056,skin)
        if slope==1:
            trace('Lashes',[p+side*.003-up*.002 for p in pts],.0026,black)
            trace('Brow',[cheek(.38+.046*f,.079-.021*f*f,s)-side*.004 for f in np.linspace(-1,1,23)],.006,skin)
    # Deep oval nares with a rolled, asymmetric rim.
    p=cheek(.049,.052,s)
    N=(side+up*.55-along*.23).normalized()
    A=(along+up*.24).normalized()
    C=N.cross(A).normalized()
    A=C.cross(N)
    patch('Naris',p+N*.004,A,C,N,.036,.017,.002,black)
    rim=[]
    for a in np.linspace(0,2*pi,44):
        rim.append(p+A*(.036*cos(a))+C*(.018*sin(a))+N*.004)
    sweep('Nostril fold',rim,[.0048+.003*sin(a) for a in np.linspace(0,2*pi,44)],skin)
    pts=[cheek(t0,-.025-.015*sin(18*t0),s) for t0 in np.linspace(-.032,.139,32)]
    trace('Lip seam',pts,.0033,black)
    trace('Lower lip',[p-up*.005 for p in pts],.0043,skin)
    for i in range(28):
        p=cheek(rng.uniform(-.019,.095),rng.uniform(-.054,.016),s)
        sweep('Whiskers',[p,p+side*.012-up*.006,p+side*.022-up*rng.uniform(.01,.034)],[.00048,.0003,.00009],hair[i%3],n=5)
    ear=[]
    for f in np.linspace(0,1,27):
        z0=1.949+.124*f
        p,n=surface(( -1.33,s*(.074+.03*f),z0),(1,0,0))
        ear.append(p)
    trace('Ear velvet',[p+V((.014,0,0)) for p in ear],.019,hair[1])

# Locks lie against the actual crest. Flyaways use the same paths at smaller radii.
for i in range(380):
    a=rng.uniform(-1.044,-.397)
    drift=rng.uniform(.025,.145)
    length=rng.uniform(.173,.322)
    crest=surface((a,0,2.25),(0,0,-1))[0].z
    phase=rng.uniform(0,2*pi)
    r=rng.uniform(.006,.014) if i<100 else rng.uniform(.0006,.0029)
    lift=rng.uniform(.004,.03)+(.008 if i>=100 else 0)
    pts=[V((a,-.002,crest-.026)),V((a,-.012,crest+lift*.63))]
    for f in np.linspace(.025,1,16):
        x0=a+drift*f+.012*sin(phase+9*f)*f
        z0=crest-length*f
        p,normal,_,_=tree.ray_cast((x0,-.58,z0),(0,1,0))
        if p is None:
            p=pts[-1]+V((.008,0,-.014))
            normal=V((0,0,0))
        pts.append(p+normal*(lift+.007*sin(phase+7*f)))
    sweep('Mane',pts,[r*(1-j/17)**.67+.0001 for j in range(18)],hair[rng.choice([0,0,1,1,2,3])],('neck','barrel','head'),6)
for i in range(104):
    offset=rng.uniform(-.055,.055)
    length=rng.uniform(.125,.235)
    phase=rng.random()*6
    pts=[]
    for f in np.linspace(0,1,16):
        t0=.604-length*f
        p,n=surface(face(t0,offset+.013*sin(f*6+phase)+.035*f,.32),-up)
        pts.append(p+n*(-.011+.023*min(1,f*5)+.007*sin(f*pi)+.004*sin(phase+7*f)))
    r=rng.uniform(.001,.006)
    sweep('Forelock',pts,[r*(1-j/15)**.62+.0001 for j in range(16)],hair[i%4],n=6)
for i in range(235):
    a=i*2.4
    spread=rng.uniform(.08,1)
    length=rng.uniform(1.05,1.32)
    phase=rng.random()*6
    pts=[]
    for f in np.linspace(0,1,25):
        r=(.059+.05*f+.03*sin(pi*f*3))*spread
        pts.append(V((.87+.21*(1-(1-f)**12)+.117*f+.023*sin(phase+8*f)*f+r*cos(a),
                      r*sin(a)+.036*sin(f*6)*f+.014*sin(phase+11*f)*f,1.437-length*f**1.37)))
    width=rng.uniform(.013,.027) if i<65 else rng.uniform(.0008,.0047)
    sweep('Tail',pts,[width*(1-(j/24)**4)+.00012 for j in range(25)],hair[rng.choice([0,0,1,1,2,3])],'tail',6)
for rear,y,names in legs:
    x=.74 if rear else -.59
    for i in range(43):
        a=rng.uniform(-1.06,1.06)
        pts=[V((x+cos(a)*r+shift,y+sin(a)*r,z)) for r,z,shift in [
            (.032,.211,0),(.052,.18,.007),(.054,.146,.012),(.062,rng.uniform(.081,.126),.013)]]
        sweep('Fetlock',pts,[.003,.0035,.002,.00012],hair[i%3],names[-1],5)
for (name,m,bone),(vs,fs) in batches.items():
    obj=mesh(name,vs,fs,m)
    bind(obj,bone)
    if name not in ['Mane','Tail','Forelock','Whiskers','Fetlock']:subdiv(obj)
b.context.view_layer.objects.active=body
b.ops.object.mode_set(mode='EDIT')
b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(island_margin=.001)
b.ops.object.mode_set(mode='OBJECT')
bind(body,[k for k in B.bones if k not in ('tail','root')])
subdiv(body)
B.begin('Studio')
B.group.asset_clear()
floor=mesh('Slate',[(-80,-80,-.001),(80,-80,-.001),(80,80,-.001),(-80,80,-.001)],[(0,1,2,3)],material('Slate',(.117,.135,.143)))
def aim(o,xyz,target):
    o.location=xyz
    o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
for xyz,power,size,col in [((-3.5,-3,4.6),660,3,(1,.87,.73)),((1,2,3.7),880,2.8,(.75,.85,1)),((3,-3,2.6),330,3,(1,.91,.82))]:
    light=B.link('Softbox',b.data.lights.new('Softbox','AREA'))
    light.data.energy=power
    light.data.shape='DISK'
    light.data.size=size
    light.data.color=col
    aim(light,xyz,(0,0,1))
scene.world=b.data.worlds.new('Cloud')
scene.world.color=(.22,.25,.29)
def camera(name,pos,target,scale):
    cam=B.link(name,b.data.cameras.new(name))
    cam.data.type='ORTHO'
    cam.data.ortho_scale=scale
    aim(cam,pos,target)
    return cam
scene.camera=camera('Greywater Bay',(-3,-8,2.01),(-.126,0,1.03),3.43)
portrait=camera('Portrait',(-4.9,-5,2.35),(-1.17,0,1.708),1.16)
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.max_bounces=3
scene.cycles.use_denoising=True
scene.render.resolution_x=1800
scene.render.resolution_y=1320
scene.render.resolution_percentage=100
scene.render.filepath='//ValeHorse.png'
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_perspective='CAMERA'
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
b.ops.object.select_all(action='DESELECT')
b.ops.wm.save_as_mainfile(filepath=str(out/'ValeHorse.blend'),compress=True)
if '--draft' in sys.argv:
    scene.render.resolution_percentage=66
    scene.cycles.samples=7
b.ops.render.render(write_still=True)
scene.camera=portrait
scene.render.filepath='//ValeHorse-Head.png'
scene.render.resolution_y=1500
b.ops.render.render(write_still=True)
