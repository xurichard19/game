"""Greywater Bay IV. Fit the V3 sculpt, hair curves and rig together in rest space.
Run from the repository root in Blender 5.3 with -- --render --gpu.
"""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path.cwd()
ART = ROOT / 'docs/design/characters'
STEM = 'ValeHorse-v4'
bpy.ops.wm.open_mainfile(filepath=str(ART/'ValeHorse-v3.blend'))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
rig = bpy.data.objects['Horse | Rig']
body = bpy.data.objects['Horse | Body']
assets = bpy.data.collections['Greywater Bay | Winter coat']
assets.name = 'Greywater Bay | Riding horse'
assets.asset_data.description = 'Riding horse in a staggered stand, with editable winter coat and fitted skeleton'

# Landmark pairs on a 1130 x 825 orthographic survey of the left side, facing left.
# Each row lists the old and revised station (forward profile, distance below top).
# The origin is (645, 785.8333), 3 mm per division. The target stations are
# hand-set after comparing the untextured sculpt to standing horse references.
PROFILE = [
    # Poll, pinnae, forehead, orbit, cheek, chin and nasal bridge.
    (274,89,270,24),(290,116,283,48),(277,145,265,72),
    (304,143,298,73),(286,164,279,94),(323,144,322,77),
    (259,153,244,81),(232,180,221,107),(209,214,201,137),
    (234,211,238,133),(253,208,259,132),(221,222,224,146),
    (195,235,187,155),(170,268,164,184),(145,289,144,208),
    (136,310,138,228),(158,298,156,216),(165,277,159,196),
    (153,331,151,249),(171,342,176,255),(193,334,192,250),
    (214,301,207,232),(209,279,203,220),(236,274,223,219),
    (262,261,261,209),(289,249,291,204),(308,232,318,192),
    (276,213,277,150),(256,238,246,178),
    # Nuchal crest, throatlatch and root of the neck.
    (359,158,371,92),(404,186,424,127),(453,220,474,185),
    (493,250,505,222),(516,251,526,233),(547,261,554,245),
    (329,255,333,213),(350,300,351,262),(370,368,383,340),
    (378,265,388,213),(428,302,446,276),
    # Shoulder, withers, rib cage and coupling.
    (364,404,388,392),(374,452,404,439),(402,477,429,466),
    (445,500,454,477),(474,410,488,369),(509,382,521,355),
    (555,438,557,404),(519,503,521,483),(588,521,594,490),
    (658,525,661,486),(714,509,711,469),(749,492,744,442),
    (598,274,603,255),(681,281,676,262),(749,273,736,254),
    # Croup, point of buttock, stifle and gap above the hock.
    (840,258,814,246),(883,261,853,251),(931,282,900,275),
    (964,312,925,316),(979,370,931,373),(968,429,917,430),
    (920,475,893,478),(886,504,883,496),(905,377,870,365),
    (759,476,753,433),(764,508,771,479),(787,525,784,509),
    (826,420,813,399),(815,542,804,542),(851,560,826,564),
    (913,552,888,546),(937,602,913,591),(901,615,871,602),
    (920,643,912,626),(894,641,881,634),
    # Hind cannon and pastern. The hoof stays flat at the ground station.
    (887,696,886,692),(911,698,914,691),(875,720,880,718),
    (912,719,918,714),(889,749,896,747),(858,748,861,745),
    (836,786,843,786),(898,786,898,786),
    # Front elbow, knee, cannon and pastern.
    (436,547,458,537),(502,531,523,510),(467,554,488,534),
    (437,583,468,568),(467,587,503,572),(430,607,464,595),
    (466,607,506,595),(440,646,471,638),(464,646,499,638),
    (440,697,471,692),(464,697,500,692),(430,720,465,718),
    (468,718,504,714),(407,746,445,745),(443,752,481,750),
    (392,786,429,786),(454,786,483,786),
    # Dock and fall of the tail.
    (1003,316,954,314),(1031,346,989,349),(1055,412,1012,417),
    (1057,571,1014,562),(1058,714,1006,712),(1090,786,1038,786)
]

def smooth(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)

def bell(t):
    return np.exp(-t*t)

def fit_field():
    # Thin-plate interpolation keeps the joins between the body and limbs smooth.
    controls = np.asarray(PROFILE,float).reshape(-1,2,2)
    def metres(points):
        return (points-[645,785.83333])*[.003,-.003]
    src = metres(controls[:,0])
    dst = metres(controls[:,1])
    def matrix(p):
        r = ((p[:,None,:]-src[None,:,:])**2).sum(2)
        return np.column_stack((.5*r*np.log(np.maximum(1e-18,r)),p,np.ones(len(p))))
    system = matrix(src)
    system[:,:len(src)] += np.eye(len(src))*.00023
    system = np.vstack((system,np.column_stack((system[:,-3:].T,np.zeros((3,3))))))
    w = np.linalg.solve(system,np.vstack((dst-src,np.zeros((3,2)))))
    # Sample at 6 mm spacing to share the same deformation across all fibres.
    points = np.stack(np.meshgrid(np.arange(-315,295),np.arange(-12,420)),axis=-1)
    field = np.vstack([matrix(p*.006)@w for p in np.array_split(points.reshape(-1,2),66)])
    return field.reshape(*points.shape)

field = fit_field()

def shape(P):
    x,y,z = P.astype(float).T
    u = np.clip(x/.006+315,0,field.shape[1]-1.001)
    v = np.clip(z/.006+12,0,field.shape[0]-1.001)
    i,j = u.astype(int),v.astype(int)
    du,dv = (u-i)[:,None],(v-j)[:,None]
    dx,dz = ((1-dv)*((1-du)*field[j,i]+du*field[j,i+1])+
             dv*((1-du)*field[j+1,i]+du*field[j+1,i+1])).T
    X = x+dx
    Z = z+dz*smooth(z/.073)
    # The far forefoot rests back, far hind foot steps forward. Preserve the
    # load-bearing near side. Shift with the whole limb rather than the hoof.
    hind = smooth((x+.08)/.39)
    under = 1-smooth((x-.92)/.137)
    leg = smooth((.942-z)/.24)*under*smooth(abs(y)/.095)
    far = smooth((y+.051)/.102)
    X += far*under*np.clip((.981-z)/.858,0,1)*(.194-.396*hind)*smooth(abs(y)/.082)
    # Taper the neck toward the poll, expand the jowl and brow, bring the
    # feet under the shoulder and separate the pectoral masses.
    jaw = bell((x+1.134)/.131)*bell((z-1.67)/.104)
    cheek = bell((x+1.248)/.127)*bell((z-1.741)/.107)
    nose = bell((x+1.416)/.154)*bell((z-1.462)/.167)
    neck = bell((x+.751+.54*(z-1.52))/.227)*bell((z-1.52)/.32)
    ribs = bell((x-.083)/.422)*bell((z-1.16)/.37)
    shoulder = bell((x+.531)/.19)*bell((z-1.17)/.202)
    Y = y*(1+.141*jaw+.128*cheek+.035*nose-.037*neck-.061*ribs+.041*shoulder)
    Y -= np.sign(y)*leg*(.021-.010*hind)
    Y += (y-np.sign(y)*(.155+.015*hind))*leg*(.047-.153*smooth((.18-z)/.1))
    # Broader and shorter ears with a slight outward turn.
    ear = smooth((z-1.922)/.132)*smooth(abs(y)/.051)
    Y += np.sign(y)*ear*.004
    Z += .008*ear*np.sign(y)
    X += .019*ear*np.sign(y)
    X += .011*ear*(1-ear)
    Z += .011*ear
    X -= .009*ear*np.sign(y)
    breast = bell((x+.811)/.119)*bell((z-1.108)/.187)
    X += breast*(.041*bell(y/.044)-.021*bell((abs(y)-.122)/.068))
    # Muscle over the mandible and a transition down to the narrower chin.
    Y += np.sign(y)*smooth(abs(y)/.073)*(
           .015*bell((x+1.111)/.076)*bell((z-1.602)/.064)
         - .006*bell((x+1.205+.56*(z-1.59))/.027)*bell((z-1.587)/.076)
         + .010*bell((x+1.35)/.119)*bell((z-1.57)/.119))
    # Softer flanks and more distinct gaskin and tendons.
    Y += np.sign(y)*smooth(abs(y)/.1)*(
          .012*bell((x-.676+.35*(z-1.01))/.119)*bell((z-1.01)/.175)
        + .009*bell((x-.693-.48*(.76-z))/.064)*bell((z-.722)/.102)
        - .008*bell((x-.813)/.067)*bell((z-1.199)/.196))
    # Flatten the ends of the pectorals, strengthen the cheekbone, leave
    # space between the throat and jaw, and angle the muzzle below the lip.
    X += .029*bell((x+.831)/.105)*bell((z-1.068)/.128)
    X -= .017*bell((x+.872)/.137)*bell((z-1.324)/.124)
    X += .007*bell((x+.931)/.082)*bell((z-1.586)/.171)
    Z -= .008*bell((x+1.414)/.069)*bell((z-1.326)/.052)
    Y += np.tanh(30*y)*.009*bell((x+1.097)/.091)*bell((z-1.619)/.086)
    # Widen the forehead and eye aperture. Soften the diagonal ridge below
    # the orbit and turn the cheek into the flat side of the jaw.
    t=.637*(x+1.445)+.771*(z-1.396)
    h=-.771*(x+1.445)+.637*(z-1.396)
    cheek_side = np.sign(y)*smooth(abs(y)/.079)
    Y += cheek_side*(
            -.0065*bell((t-.29)/.083)*bell((h-.004)/.014)
            +.0067*bell((t-.197)/.094)*bell((h+.036)/.031)
            +.004*bell((t-.242)/.089)*bell((h+.024)/.021)
            +.011*bell((t-.426)/.064)*bell((h-.074)/.047)
            -.006*bell((t-.408)/.067)*bell((h+.123)/.05))
    orbit = bell((x+1.228)/.064)*bell((z-1.723)/.048)
    X += .118*(x+1.228)*orbit
    Z += (.225*(z-1.723)-.215*(x+1.228))*orbit
    # Open out the alar wings. Round the lower lip under the incisors.
    ala = bell((t-.046)/.057)*bell((h-.052)/.044)*smooth(abs(y)/.065)
    X += (-.015+.17*(x+1.456))*ala
    Z += .19*(z-1.465)*ala
    Z -= .009*bell((t-.11)/.062)*bell((h+.038)/.023)
    X += .008*bell((t-.008)/.06)*bell((h+.071)/.047)
    # Expose the lip seam across the front plane. The upper lip projects
    # slightly with the lower lip tucked against the rounded chin.
    lip = bell((t+.014)/.079)*bell((h+.026)/.062)
    chin = bell((t-.012)/.055)*bell((h+.077)/.029)
    X += -.023*lip + .012*chin
    Z += .017*lip - .012*chin
    X += .009*bell((t+.046)/.037)*bell((h-.005)/.056)
    Y *= 1-.175*bell((t+.009)/.062)*bell((h+.019)/.087)
    Y += np.tanh(y*25)*(.006*ala-.009*bell((t-.127)/.061)*bell((h+.009)/.052))
    # Elbow, seat muscles, point of hock and rear tendons.
    X += .027*bell((x+.37)/.091)*bell((z-.936)/.08)
    X -= .071*bell((x-.817)/.138)*bell((z-.934)/.147)*bell(y/.111)
    Z += .035*bell((x-.806)/.125)*bell((z-.934)/.145)*bell(y/.096)
    X += .019*bell((x-.736)/.094)*bell((z-.833)/.083)*smooth(abs(y)/.11)
    X += .011*bell((x-.864)/.029)*bell((z-.53)/.034)
    X -= .009*bell((x-.875)/.04)*bell((z-.607)/.032)
    line = np.where(x>0,.786+(z-.35)*.21,-.58)
    Y -= np.tanh(y*24)*np.tanh(67*(abs(y)-(.155+.015*hind)))*.003*leg*(
        bell((x-line-.008)/.009)*bell((z-.374)/.133))
    # A small turn toward the left shoulder, blended through the neck.
    bend = smooth((-x-.531)/.52)*smooth((z-1.25)/.31+smooth((-x-.912)/.274))
    tilt = .077*bend
    X,Z = (-.924+(X+.924)*np.cos(tilt)-(Z-1.924)*np.sin(tilt),
           1.924+(X+.924)*np.sin(tilt)+(Z-1.924)*np.cos(tilt))
    yaw = .167*bend
    X,Y = (-.724+(X+.724)*np.cos(yaw)-Y*np.sin(yaw),
           (X+.724)*np.sin(yaw)+Y*np.cos(yaw))
    return np.column_stack((X,Y,Z))

def read(data,key='vector'):
    a = np.empty(len(data)*3,np.float32)
    data.foreach_get(key,a)
    return a.reshape(-1,3)

def write(data,positions,key='vector'):
    data.foreach_set(key,np.ascontiguousarray(positions,np.float32).ravel())

def fit_sculpt():
    for o in assets.objects:
        if o.type=='MESH':
            pts=read(o.data.vertices,'co')
            fit=shape(pts)
            write(o.data.vertices,fit,'co')
            o.data.update()

fit_sculpt()

def relax():
    # Blur the transition from the upper limbs into the barrel without losing
    # the eyelid, nostril or lower limb creases. The coat follows via UV roots.
    x,y,z = read(body.data.vertices,'co').T
    mask = smooth((x+1.04)/.28)*smooth((z-.57)/.26)
    mask *= .55+.45*bell(x/.68)
    group = body.vertex_groups.new(name='Volume')
    for k in range(1,33):
        group.add(np.flatnonzero(np.rint(mask*32)==k).tolist(),k/32,'REPLACE')
    m=body.modifiers.new('Muscle transitions','SMOOTH')
    m.vertex_group=group.name
    m.factor=.67
    m.iterations=27
    body.modifiers.move(len(body.modifiers)-1,0)
relax()

def tail_shape(P):
    # Keep the switch off the moving hocks. Only the root follows the dock.
    x,y,z = P.T
    w = smooth((z-1.16)/.27)
    return (shape(P)*w[:,None]+(P+[-.102,0,.013])*(1-w[:,None]))

def groom_and_rig():
    for o in assets.objects:
        if o.type!='CURVES':
            continue
        pts = read(o.data.position_data)
        deform = tail_shape if o.parent_bone=='tail' else shape
        warped = np.vstack([deform(chunk) for chunk in np.array_split(pts,1+len(pts)//95000)])
        write(o.data.position_data,warped)
        o.data.update_tag()
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for joint in rig.data.edit_bones:
        if joint.name=='root':
            continue
        deform = tail_shape if joint.name=='tail' else shape
        ends=deform(np.array([joint.head[:],joint.tail[:]]))
        joint.head,joint.tail=ends[0],ends[1]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in assets.objects:
        if o.parent_type=='BONE':
            joint=rig.data.bones[o.parent_bone]
            rest=joint.matrix_local.copy()
            rest.translation=joint.tail_local
            o.matrix_parent_inverse=rest.inverted()
    rig.select_set(False)
    bpy.context.view_layer.objects.active=body
    bpy.context.view_layer.update()

groom_and_rig()

def camera(prefix,position,target,scale):
    cam = next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(prefix))
    cam.location=position
    cam.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    return cam

whole = camera('01',(-.68,-9,1.87),(-.165,0,1.117),3.51)
portrait = camera('02',(-5.21,-6,2.7),(-1.101,-.065,1.877),1.248)
eye = camera('03',(-3.8,-5.6,2.42),(-1.195,-.198,1.918),.332)
muzzle = camera('04',(-5.7,-4.7,2.31),(-1.373,-.143,1.64),.389)
reverse = camera('05',(-5.95,5.53,1.69),(-.213,0,1.126),3.53)
side = whole.copy()
side.data=whole.data.copy()
side.name='06 | Conformation'
bpy.data.collections['Studio'].objects.link(side)
camera('06',(-.16,-9,1.12),(-.16,0,1.12),3.49)
scene.camera=whole
scene.render.filepath='//'+STEM+'.png'
draft='--draft' in sys.argv
folder=ROOT/'Saved' if draft else ART
if '--no-save' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(STEM+'.blend')),compress=True)
if '--gpu' in sys.argv:
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = 'OPTIX'
    pref.get_devices()
    if any(d.type=='OPTIX' for d in pref.devices):
        for d in pref.devices:
            d.use=d.type=='OPTIX'
        scene.cycles.device='GPU'
scene.render.use_persistent_data=True
if draft:scene.cycles.samples=8
for cam,suffix,w,h in [(whole,'',2400,1760),(portrait,'-Head',2040,1700),
                       (reverse,'-Front',2100,1580),(side,'-Side',1920,1440),
                       (eye,'-Eye',1680,1120),(muzzle,'-Muzzle',1680,1200)]:
    flag = '-'+suffix.lower() if suffix else '--whole'
    if flag in sys.argv or ('--render' in sys.argv and cam in (whole,portrait,reverse,side)):
        scene.camera=cam
        scene.render.resolution_x,scene.render.resolution_y=w,h
        scene.render.resolution_percentage=49 if draft else 100
        scene.render.filepath=str(folder/(STEM+suffix+'.png'))
        bpy.ops.render.render(write_still=True)

# Optional uncoated comparison at the same world scale. Do this after saving,
# so no reference geometry or material overrides enter the character asset.
if '--compare' in sys.argv:
    with bpy.data.libraries.load(str(ART/'ValeHorse-v3.blend'), link=False) as (data, restored):
        restored.collections = ['Greywater Bay | Winter coat']
    source = restored.collections[0]
    scene.collection.children.link(source)
    clay = bpy.data.materials.new("Wet clay")
    if not clay.node_tree:
        clay.use_nodes=True
    clay.node_tree.nodes["Principled BSDF"].inputs[0].default_value=(.256,.189,.142,1)
    for collection,dx in [(source,-1.446),(assets,1.446)]:
        for obj in collection.objects:
            if obj.type=='CURVES':
                obj.hide_render=True
            elif obj.type=='ARMATURE':
                obj.location.x=dx
            elif obj.type=='MESH' and obj.name.startswith("Horse | Body"):
                obj.data.materials[0]=clay
    camera('06',(-.25,-10,1.135),(-.25,0,1.135),5.92)
    scene.camera=side
    scene.render.resolution_x,scene.render.resolution_y=2368,1040
    scene.render.resolution_percentage=100
    scene.render.filepath=str(folder/(STEM+'-Compare.png'))
    scene.cycles.samples=12
    bpy.ops.render.render(write_still=True)

