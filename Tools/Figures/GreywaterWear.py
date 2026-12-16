"""Greywater Bay V5. Head study and road wear on the V4 riding horse.
Rebuild with Blender 5.3 at the repository root. All dimensions in metres.
"""
from pathlib import Path
from math import pi, sin, cos
import sys
import bpy
import numpy as np
from mathutils import Vector

root = Path.cwd()
art = root / 'docs/design/characters'
worn = '--clean' not in sys.argv
stem = 'ValeHorse-v5' if worn else 'ValeHorse-v5-Clean'
draft = '--draft' in sys.argv
folder = root/'Saved' if draft else art
bpy.ops.wm.open_mainfile(filepath=str(art/'ValeHorse-v4.blend'))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
cast = bpy.data.collections['Greywater Bay | Riding horse']
cast.name = 'Greywater Bay | Roadworn' if worn else 'Greywater Bay | Clean'
cast.asset_data.description = 'Riding horse, winter coat with dried clay, wet peat and meadow litter' if worn else 'V5 riding horse with a clean winter coat'
body = bpy.data.objects['Horse | Body']
rig = bpy.data.objects['Horse | Rig']
rng = np.random.default_rng(18452)

def read(data, key='vector', k=3, dtype=np.float32):
    a=np.empty(len(data)*k,dtype=dtype)
    data.foreach_get(key,a)
    return a.reshape(-1,k)

def write(data,a,key='vector'):
    data.foreach_set(key,np.ascontiguousarray(a,np.float32).ravel())

def sat(t):
    return np.clip(t,0,1)

def smooth(t):
    u=sat(t)
    return u*u*(3-2*u)

def g(x):
    return np.exp(-x*x)

def tint(base,other,f):
    return base+(np.asarray(other)-base)*sat(f)[:,None]

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

# Undo the head turn. Positive t follows the face from the lip to the poll.
yaw=.167
rear=np.array([cos(yaw),sin(yaw),0.])
side=np.array([-sin(yaw),cos(yaw),0.])
vertical=np.array([0.,0.,1.])
theta=.843
T=rear*cos(theta)+vertical*sin(theta)
H=vertical*cos(theta)-rear*sin(theta)
frame=np.stack((T,side,H),axis=1)
origin=np.array([-.724,0,1.648])-.701*rear

def local(p):
    return (p-origin)@frame

def world(p):
    return p@frame.T+origin

V=read(body.data.vertices,'co')


# Repeatable, three-dimensional value noise. Coordinates stay in the rest pose
# so the skin, roots and individual patches match under armature deformation.
lattice = np.random.default_rng(857).uniform(-1,1,65536).astype('f')
def noise(p, scale):
    a=(p*np.asarray(scale,dtype='f')).astype('f')
    i=np.floor(a).astype(np.int32)
    x,y,z=smooth(a-i.astype('f')).T
    v=(i[:,0]*331+i[:,1]*1031+i[:,2]*7919)
    def layer(d):
        return (1-y)*((1-x)*lattice[d&65535]+x*lattice[(d+331)&65535])+y*(
                        (1-x)*lattice[(d+1031)&65535]+x*lattice[(d+1362)&65535])
    return layer(v)*(1-z)+layer(v+7919)*z

def head_mask(p):
    return smooth((-p[:,0]-.878)/.171)*smooth((p[:,2]-1.24)/.24)

def orbit(t,h):
    return .82*(t-.35072)-.572*(h-.03447), .572*(t-.35072)+.82*(h-.03447)

def lip(t):
    return -.042-.027*smooth((t+.029)/.084)-.004*np.sin(24*(t-.036))

def sculpt(points):
    out=points.copy()
    select=(points[:,0]<-.878)&(points[:,2]>1.24)
    if not select.any():
        return out
    p=points[select].astype('d')
    q=local(p)
    t,y,h=q.T
    s=np.tanh(y/.022)
    l=np.abs(y)
    lateral=smooth(l/.078)
    dorsal=smooth((h+.006)/.098)
    # A long, faintly convex nasal plane, flat across the crown and slightly
    # squared at the cut of the nostril. A fine raised edge follows each bone.
    nose=g((t-.213)/.168)
    dt=-.041*smooth((.36-t)/.34)
    dh=dorsal*(.012*nose-.009*g((t-.39)/.102)+.007*g((t-.305)/.066))
    dh+=nose*dorsal*(.007*g((l-.043)/.017)-.003*g(y/.014))
    width=-.009*nose*g((h+.018)/.078)
    width+=.005*g((h-.06-.03*(t-.2))/.021)*nose
    # Trim the jowl into the rear angle of the mandible. The masseter is
    # broad at its origin and has several flat, converging slips below.
    jaw=g((t-.352)/.119)*smooth((.006-h)/.103)
    width-=.021*jaw
    width+=.0095*g((t-.367+.12*(h+.1))/.062)*g((h+.12)/.088)
    width-=.011*g((t-.427-.065*(h+.1))/.024)*g((h+.1)/.114)
    width-=.006*g((t-.259+.42*(h+.052))/.034)*g((h+.077)/.083)
    for i in range(4):
        width+=.0028*g((t-.29-.031*i+(.29-.086*i)*(h+.06)+.003*np.sin(h*57))/.009)*jaw
    dh-=.012*g((t-.35)/.095)*smooth((-.09-h)/.111)
    # End of the facial crest and the hollow below it, buccal vein and branch.
    crest=h+.012+.083*(t-.258)-.24*(t-.254)**2
    width+=.0065*g(crest/.021)*g((t-.292)/.09)
    width-=.0043*g((crest+.036)/.028)*g((t-.244)/.092)
    line=h+.052-.085*(t-.24)+.004*np.sin(t*62)+.0011*np.cos(t*110+s)
    width+=.0036*g(line/.0048)*g((t-.212)/.104)
    width+=.0024*g((line+.42*(t-.178)+.0011*np.sin(180*t))/.0036)*g((t-.224)/.052)
    width+=.0022*g((h-.026+.15*(t-.13)+.002*np.sin(t*74))/.004)*g((t-.137)/.081)
    # Give the brow a distinct orbital shelf and hollow above it. Separate
    # the upper lid from the brow with a tapering crease, fine lower folds
    # and a short furrow extending behind the outer corner.
    u,w=orbit(t,h)
    socket=g(u/.065)*g(w/.042)*lateral
    arc=w+.0085*(u/.033)**2-.0027*np.sin(u*73)
    du=-.171*u*socket
    dw=socket*(-.148*w-.0008-.0024*g((w-.013)/.015)*g((u-.004)/.024)-.247*u)
    dt+=.82*du+.572*dw
    dh+=-.572*du+.82*dw
    width-=.0041*g(u/.039)*g(w/.027)
    width+=.009*g((arc-.036)/.017)*g((u+.001)/.059)
    width-=.015*g((u-.045)/.039)*g((w-.049)/.029)
    width+=.004*g((arc-.02)/.0058)*g((u-.004)/.036)
    width-=.0031*g((arc-.0255)/.0032)*g((u-.004)/.037)
    width+=.004*g((w+.019-.008*(u/.032)**2)/.0063)*g(u/.034)
    for i in range(3):
        fold=w+.025+.005*i-.007*(u/.034)**2-.0016*np.sin(111*u+i*.76)
        width-=.00148*g(fold/.0021)*g((u-.005*i)/.032)
    width-=.0031*g((w+.16*(u-.029)-.002*np.sin(99*u))/.0042)*g((u-.046)/.016)
    width-=.004*g((w+.065+.12*u)/.013)*g((u+.022)/.033)
    # Flared wing, turned rim, deep upper pocket. Pull the front of the
    # upper lip back and bring the chin forward to break the round snout.
    a=t-.001
    b=h-.036
    wing=g(a/.063)*g(b/.048)*smooth((l-.018)/.05)
    dt+=.296*a*wing+.004*wing-.007*wing*g((h-.056)/.02)
    dh+=.45*b*wing+.007*wing
    # Lower cartilage curls into the naris. The thinner top turns forward.
    dt+=wing*(.008*g((b+.013)/.013)*g((a+.004)/.026)
              -.005*g((a-.022)/.016)*g((b-.017)/.014))
    dh-=wing*.0064*g((a-.018)/.018)*g((b+.012)/.016)
    width+=.0055*g((t+.022)/.018)*g((h-.052)/.011)
    width-=.0044*g((t+.013)/.025)*g((h-.071)/.01)
    width-=.003*wing+.0138*wing*g((l-.067)/.022)
    # Ease the bulb of the ala into the nasal wall. Pull the rear corner
    # of the aperture back so that the puff of the upper lip has room.
    dt+=.011*wing*g((a-.009)/.039)*g((b+.006)/.026)
    dh+=.0029*wing-.0068*wing*g((t+.019)/.021)*g((b-.006)/.016)
    width-=.006*g((t+.021)/.029)*g((h-.029)/.036)
    width+=.004*g((t-.031)/.039)*g((h-.026)/.029)
    width-=.0032*g((h-.077-.21*t+5*t*t)/.011)*g(t/.052)
    width-=.0053*g((t-.05+.24*b-.003*np.cos(b*66))/.009)*g(b/.056)
    dt+=.006*g((t+.066)/.044)*g((h-.031)/.052)
    dt-=.016*g((t+.012)/.072)*smooth((-h-.045)/.043)
    dt-=.003*g((t+.058)/.025)*g((h+.025)/.018)
    dt-=.011*g((t+.042)/.034)*g((h+.009)/.046)
    width+=.0016*g((t+.03+.23*h)/.004)*g((h+.018)/.024)
    dt+=.0013*np.sin(339*y+37*h)*g((h+.031)/.014)*g((t+.064)/.018)
    dt+=.003*g(y/.009)*g((t+.067)/.024)*g(h/.058)
    dh+=.014*g((t+.038)/.064)*g((h+.055)/.037)
    dh-=.0074*g((t-.015)/.049)*g((h+.089)/.035)
    dt+=.0067*g((t+.057)/.031)*g((h+.042)/.01)
    dh+=.015*smooth((.15-t)/.13)*smooth((.015-h)/.054)
    dh-=.006*g((t-.016)/.057)*smooth((-h-.082)/.032)
    dh+=.004*g((t-.109)/.063)*smooth((-h-.043)/.064)
    width-=.009*g((t-.118)/.052)*g((h+.045)/.049)
    seam=h-lip(t)
    width+=g((t-.018)/.082)*(.006*g((seam+.016)/.011)+.005*g((seam-.018)/.009))
    width-=.0057*g((h+.072-.13*(t-.064))/.004)*g((t-.067)/.026)
    for i in range(3):
        width-=.0019*g((h+.022+.007*i+.35*t+.002*np.sin(t*96+i))/.0031)*g((t-.046)/.036)
    # A very slight difference between the two sides of the lower face.
    dy=.0037*smooth((.25-t)/.27)+.002*np.sin(34*t)*g(t/.096)
    width+=.00115*noise(q,(61,56,71))+.00057*noise(q,125)
    dh+=.00091*dorsal*noise(q,57)
    # Nodding the head at the poll leaves the neck and body in their V4 pose.
    angle=.127*smooth((.561-t)/.23)
    tc=t+dt-.48
    hc=h+dh
    e=world(np.stack([.48+tc*np.cos(angle)-hc*np.sin(angle),
                      y+dy+s*lateral*width,tc*np.sin(angle)+hc*np.cos(angle)],axis=-1))
    # Turn the openings a little forward. The wings blend back into the
    # bridge and the upper lip rounds over the incisors in side view.
    rc=(e-origin)@rear
    span=abs((e-origin)@side)
    flare=g((e[:,2]-1.598)/.072)*g((rc-.011)/.097)
    push=flare*(-.397*(span-.078))*smooth(span/.081)
    spread=flare*(.335*(rc-.004)-.010)*smooth(span/.076)
    spread-=.006*g((t-.030)/.024)*g((h-.043)/.035)*lateral
    spread-=.0057*g((e[:,2]-1.643)/.022)*g((rc-.002)/.037)*lateral
    spread+=.008*g((t-.079)/.054)*g((h-.027)/.042)*lateral
    spread-=.006*g((t-.013)/.037)*g((h+.033)/.032)*lateral
    e+=(s*spread)[:,None]*side
    pad=g((t+.047)/.054)*g((h+.073)/.033)
    front=g((t+.078)/.032)*g((h+.013)/.019)
    e+=(push-.018*pad-.013*g(y/.057)*g((t+.047)/.073)*g((h-.041)/.06))[:,None]*rear
    e[:,2]+=.006*pad+.0063*front-.002*g((t+.066)/.031)*g((h+.033)/.013)
    # Thin the rims and vary the sweep. One ear listens to the rear.
    ear=smooth(l/.051)*smooth((p[:,2]-2.104)/.056)*smooth((.436-(p-origin)@rear)/.069)
    tip=sat((p[:,2]-2.109)/.169)
    r=(p-origin)@rear
    edge=(r-.312+.028*tip)
    turn=ear*(-.17*edge+tip*(.0195-.0435*s)+s*(l-.086)*.47)
    e+=turn[:,None]*rear
    e+=(s*ear*(.024*tip-.16*(l-.085)-s*.19*edge))[:,None]*side
    e[:,2]-=ear*tip*(.021-.010*s)
    out[select]=tint(p,e,head_mask(p))
    return out


def face_colour(c,p,hair):
    mask=head_mask(p)
    subset=mask>0
    if not subset.any():
        return c
    x=p[subset]
    t,y,h=local(x).T
    l=np.abs(y)
    lateral=smooth(l/.08)
    u,w=orbit(t,h)
    grain=noise(x,121)+.46*noise(x,320)
    grain2=noise(x,35)+.45*grain
    col=c[subset].copy()
    # Sun-bleached longer hairs on the cheek and near the temples.
    blaze=smooth((col[:,2]-.059)/.108)
    col*=1+(.148*grain2-.19*(1-blaze))[:,None]
    col=tint(col,[.045,.015,.007],.74*smooth((.148-t+.022*grain2)/.098)*(1-blaze))
    # Charcoal muzzle. Preserve the deep cleft between lips and nasal pocket.
    skin=smooth((.131-t+.026*grain2-.11*h)/.079)
    pigment=(1+.39*grain+.33*grain2)*(.36+.64*smooth((c[subset,0]-.003)/.025))
    col=tint(col,pigment[:,None]*np.array([.012,.0095,.0098]),skin)
    line=lip(t)
    col=tint(col,[.045,.029,.023],.46*g((h-line+.009)/.006)*smooth((.079-t)/.046))
    col*=1-(.89*g((h-line)/.0046)*smooth((.083-t)/.044))[:,None]
    cavity=g((t+.001)/.032)*g((h-.039)/.015)*smooth((l-.024)/.035)
    col*=1-(.97*cavity)[:,None]
    col*=1-(.59*g((h-.04)/.023)*g(t/.033)*smooth((.097-l)/.029))[:,None]
    # Dark, irregular hair around the lids with a narrow tear stain.
    ring=g((u+.004)/.06)*g((w-.002)/.042)*lateral
    brow=g((u-.018)/.082)*g((w-.014)/.058)*lateral
    col=tint(col,[.016,.0065,.0032],brow*(.66+.13*grain))
    col=tint(col,[.007,.004,.003],ring*.862)
    tear=g((w-.269*(u+.035)+.0013*np.sin(u*156))/.007)*g((u+.059)/.044)
    col*=1-(.55*tear*lateral)[:,None]
    ear=smooth((x[:,2]-2.089)/.083)*smooth((.408-(x-origin)@rear)/.063)
    col*=1-(ear*(.62+.19*grain2))[:,None]
    if hair:
        grey=sat((.012+.14*skin+.044*brow+.067*ear)*(1+.74*grain2))
        silver=rng.random(len(x))<grey
        col[silver]=rng.uniform(.27,.79,(silver.sum(),1))*[.29,.228,.171]
    c[subset]=tint(c[subset],col,mask[subset])
    return c


def forelock(pts):
    # Sweep small, uneven locks over the forehead. Keep the roots in place.
    seeds=np.random.default_rng(411)
    x,y,z=pts[:,0].T
    n=pts.shape[1]
    phase=183*y+235*x+59*z
    wave=np.sin(phase)
    fall=.047+.035*wave+.019*np.cos(phase*2.3)+seeds.normal(0,.013,len(x))
    fly=seeds.uniform(0.,1.,len(x))**8
    for j,f in enumerate(np.linspace(0,1,n)):
        d=fall*f**1.56
        pts[:,j,0]+=-.54*d-(.009+.058*fly)*sin(pi*f)+.006*f*np.sin(phase+5*f)
        pts[:,j,1]+=f*(-.042+.04*wave+.016*np.cos(8*f+phase)-.038*fly)
        pts[:,j,2]+=-d+.021*sin(pi*f)+.012*fly*np.sin(8*f+phase)*f
    return pts

def style():
    mesh=body.data
    colour=mesh.color_attributes['Bay'].data
    a=read(colour,'color',4)
    a[:,:3]=weather(face_colour(a[:,:3],V,False),V,False)
    write(colour,a,'color')
    write(mesh.vertices,sculpt(V),'co')
    mesh.update()
    hide=mesh.materials[0].node_tree
    bsdf=next(n for n in hide.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Specular IOR Level'].default_value=.165
    for obj in list(cast.objects):
        if obj.name.startswith('Horse | Wet eye'):
            iris=obj.data.color_attributes['Iris'].data
            c=read(iris,'color',4)
            c[:,:3]*=[.59,.63,.67]
            write(iris,c,'color')
            vert=obj.data.vertices
            write(vert,sculpt(read(vert,'co')),'co')
            obj.data.update()
        if obj.type!='CURVES':
            continue
        d=obj.data
        p=read(d.position_data)
        n=d.curves[0].points_length
        assert len(p)==n*len(d.curves)
        if obj.name.startswith(('Coat','Feet','Mane','Tail')):
            attr=d.attributes['Fibre'].data
            c=read(attr)
            roots=p[::n]
            if obj.name.startswith(('Coat','Feet')):
                c=weather(face_colour(c,roots,True),roots,True)
            else:
                bleached=rng.random(len(c))<.021
                c[bleached]=rng.uniform(.13,.45,(bleached.sum(),1))*[.35,.23,.139]
            write(attr,np.clip(c,.0001,.96))
        if np.min(p[:,0])<-.878:
            styled=sculpt(p)
            if obj.name=='Mane | Forelock':
                styled=forelock(styled.reshape(-1,n,3))
            write(d.position_data,styled)
        d.update_tag()
    bpy.context.view_layer.update()


def deposits(p):
    x,y,z=p.T
    # Vertical runoff breaks into scattered little flecks around the joints.
    # Change the wind and footfall for each side. Retain much of the white sock.
    m=noise(p,(15,24,11))+.53*noise(p,(38,51,20))
    dust=noise(p,83)+.76*noise(p,184)+.42*noise(p,431)
    fleck=.67*m+.68*dust
    sock=smooth((x-.32)/.23)*smooth(-y/.11)
    ground=smooth((.291-.085*sock+.129*m+.042*dust-z)/.155)
    splatter=smooth((.908-z)/.73)*smooth((fleck+.29-.69*z)/.63)
    belly=g((x-.058)/.575)*smooth((1.171-z+.07*m)/.298)
    flank=g((x-.629-.23*(z-1.1))/.206)*g((z-1.095+.083*np.sign(y))/.241)
    shoulder=g((x+.508+.34*(z-1.08))/.204)*g((z-1.055)/.221)
    chest=g((x+.744)/.138)*g((z-1.182)/.271)
    rub=g((x-.07+.072*y)/.282)*g((z-1.412+.3*(x-.07))/.105)
    above=belly*1.16+.98*flank+.79*shoulder+.54*chest
    crust=smooth((above+.44*fleck-.73)/.59)*smooth((1.59-z)/.18)*smooth((z-.59)/.175)
    clays=smooth((above-.06)/.54)*smooth((fleck-.46)/.54)
    smear=.41*above*smooth((fleck+.92)/1.22)+.63*rub*smooth((m+.94)/1.46)
    amount=sat(ground+.98*splatter+crust+.84*clays+.62*smear)
    # The jaw brushes dried road clay and gets wet around the lips.
    face=head_mask(p)
    if face.any():
        ids=face>0
        t,l,h=local(p[ids]).T
        u,w=orbit(t,h)
        safe=1-smooth((1.55-np.hypot(u/.046,w/.03))/.63)
        patch=(.84*g((t-.245)/.128)*g((h+.087)/.071)
                +.75*g((t-.105)/.095)*g((h-.05-.035*np.tanh(l/.026))/.075)
                +.69*g((t+.031)/.047)*g((h+.054)/.053))
        amount[ids]+=face[ids]*safe*sat(.26*patch+.92*smooth((patch+.55*fleck[ids]-.81)/.58)
                                            *smooth(patch/.48))
    # Sweat and ground-in dust beneath the crest, higher on one side.
    neck=g((x+.737-.43*(1.53-z))/.145)*g((z-1.52+.103*np.sign(y))/.219)
    amount+=neck*smooth((m+.52*dust+.14)/.917)*.5
    return sat(amount),ground,m,dust

def weather(c,p,hair):
    if not worn:
        return c
    amount,ground,m,dust=deposits(p)
    z=p[:,2]
    # Soil on the tips of the winter hairs, darker moisture down at the skin.
    wet=sat(.18+.85*ground+.39*m-.27*dust+.48*smooth((.53-z)/.34))
    drenched=sat(amount*.59+ground*.37+.12*m)
    c*=1-(drenched*.68)[:,None]
    pigment=(np.array([.158,.103,.057])*(1-wet[:,None])+
             np.array([.021,.012,.006])*wet[:,None])
    pigment*=np.maximum(.33,1+.44*dust+.11*m)[:,None]
    if hair:
        pigment*=rng.uniform(.64,1.3,(len(p),1))
    else:
        pigment*=.74
    return tint(c,pigment,amount)

style()


def node(m,kind,x,y):
    n=m.node_tree.nodes.new('ShaderNode'+kind)
    n.location=x,y
    return n

def principled(m):
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def material(label,col,r):
    m=bpy.data.materials.new('Road | '+label)
    if not m.node_tree:
        m.use_nodes=True
    m.diffuse_color=(*col,1)
    b=principled(m)
    b.inputs['Base Color'].default_value=(*col,1)
    b.inputs['Roughness'].default_value=r
    b.inputs['Specular IOR Level'].default_value=.24
    return m

def pores():
    # A sparse pattern of follicles that stays inside the exposed skin.
    # Generated space is three-dimensional and independent of UV seams.
    m=body.data.materials[0]
    link=m.node_tree.links.new
    b=principled(m)
    t,y,h=local(V).T
    weight=smooth((.136-t)/.094)*head_mask(V)
    cavity=g(t/.035)*g((h-.04)/.017)*smooth((abs(y)-.031)/.027)
    weight*=1-.85*cavity
    attr=body.data.attributes.new('Muzzle','FLOAT','POINT')
    write(attr.data,weight,'value')
    f=node(m,'Attribute',-971,713)
    f.attribute_name='Muzzle'
    v=node(m,'TexVoronoi',-1429,468)
    v.inputs['Scale'].default_value=1.
    v.inputs['Randomness'].default_value=.973
    coord=node(m,'TexCoord',-1961,400)
    mult=node(m,'VectorMath',-1725,368)
    mult.operation='MULTIPLY'
    mult.inputs[1].default_value=(831,264,777)
    link(coord.outputs['Generated'],mult.inputs[0])
    link(mult.outputs[0],v.inputs['Vector'])
    pore=node(m,'MapRange',-1180,426)
    link(v.outputs[0],pore.inputs['Value'])
    pore.inputs['From Min'].default_value=.015
    pore.inputs['From Max'].default_value=.245
    pore.inputs['To Min'].default_value=1.
    pore.inputs['To Max'].default_value=0.
    depth=node(m,'Math',-786,440)
    depth.operation='MULTIPLY'
    link(f.outputs['Fac'],depth.inputs[0])
    link(pore.outputs[0],depth.inputs[1])
    bump=node(m,'Bump',-194,557)
    bump.invert=True
    bump.inputs['Strength'].default_value=.476
    bump.inputs['Distance'].default_value=.00049
    link(depth.outputs[0],bump.inputs['Height'])
    link(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],b.inputs['Normal'])
    colour=node(m,'MixRGB',-204,840)
    colour.inputs[2].default_value=(.0015,.0009,.0006,1)
    link(depth.outputs[0],colour.inputs[0])
    link(b.inputs[0].links[0].from_socket,colour.inputs[1])
    link(colour.outputs[0],b.inputs[0])
    b.location=(156,233)
    m.node_tree.nodes['Material Output'].location=(505,242)

pores()

def horn():
    # Generated coordinates vary with each hoof and travel with it. Fractured
    # upper edge, exposed scuffs on the toe, wet peat in the horn striations.
    m=bpy.data.materials['Foot | Scuffed horn']
    link=m.node_tree.links.new
    b=principled(m)
    before=b.inputs[0].links[0].from_socket
    coord=node(m,'TexCoord',-1530,760).outputs['Generated']
    sep=node(m,'SeparateXYZ',-1280,790)
    link(coord,sep.inputs[0])
    flecks=node(m,'TexNoise',-1300,517)
    flecks.inputs['Scale'].default_value=6.4
    flecks.inputs['Detail'].default_value=6.4
    flecks.inputs['Roughness'].default_value=.73
    flecks.inputs['Distortion'].default_value=.25
    link(coord,flecks.inputs['Vector'])
    rim=node(m,'Math',-1020,780)
    rim.operation='MULTIPLY_ADD'
    link(sep.outputs['Z'],rim.inputs[0])
    rim.inputs[1].default_value=-.287
    link(flecks.outputs['Fac'],rim.inputs[2])
    mask=node(m,'MapRange',-807,859)
    mask.inputs['From Min'].default_value=.316
    mask.inputs['From Max'].default_value=.418
    link(rim.outputs[0],mask.inputs[0])
    ramp=node(m,'ValToRGB',-820,480)
    ramp.color_ramp.elements[0].position=.28
    ramp.color_ramp.elements[0].color=(.106,.071,.037,1)
    ramp.color_ramp.elements[1].position=.6
    ramp.color_ramp.elements[1].color=(.011,.006,.003,1)
    link(flecks.outputs['Fac'],ramp.inputs[0])
    mix=node(m,'MixRGB',-410,646)
    link(mask.outputs[0],mix.inputs[0])
    link(before,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],b.inputs['Base Color'])
    bump=node(m,'Bump',-142,-584)
    bump.inputs['Strength'].default_value=.71
    bump.inputs['Distance'].default_value=.0061
    link(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(flecks.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs[0],b.inputs['Normal'])
    damp=node(m,'MapRange',-383,938)
    link(mask.outputs[0],damp.inputs['Value'])
    damp.inputs['To Min'].default_value=.68
    damp.inputs['To Max'].default_value=.399
    link(damp.outputs[0],b.inputs['Roughness'])
    b.location=(168,310)
    m.node_tree.nodes.get('Material Output').location=(502,310)

if worn:
    horn()

# Two independent mesh layers so clods or straw can be hidden for variants.
# Each connected fragment takes its weights from the surface at its anchor.
class Fragments:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.ids=[]
        self.weights={}

    def piece(self,verts,faces,index,weights):
        start=len(self.v)
        self.v.extend(verts)
        self.f.extend([tuple(start+k for k in face) for face in faces])
        self.ids.extend([int(index)]*len(faces))
        for joint,w in weights:
            if w>0.:
                self.weights.setdefault((joint,w),[]).extend(range(start,len(self.v)))

    def build(self,title,materials):
        data=bpy.data.meshes.new(title)
        data.from_pydata(self.v,[],self.f)
        for m in materials:
            data.materials.append(m)
        data.polygons.foreach_set('material_index',np.asarray(self.ids,dtype='i'))
        data.update()
        obj=bpy.data.objects.new(title,data)
        cast.objects.link(obj)
        obj.parent=rig
        for (bone,weight),idx in self.weights.items():
            group=obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
            group.add(idx,weight,'REPLACE')
        obj.modifiers.new('Pose','ARMATURE').object=rig
        assert not data.validate() and np.isfinite(self.v).all()
        return obj

def skin_weights(obj,i):
    return [(obj.vertex_groups[v.group].name,v.weight) for v in obj.data.vertices[int(i)].groups
            if obj.vertex_groups[v.group].name in rig.pose.bones]

mud=Fragments()
earth=[material(label,c,r) for label,c,r in [
    ('Wet peat',(.012,.0065,.0037),.348),('Loam',(.047,.024,.011),.51),
    ('Ochre clay',(.113,.065,.027),.69),('Dry silt',(.232,.161,.088),.81)]]

# Irregular, low domes with their bases pushed into the hair. Scatter small
# satellites along the splash direction so the spots do not look painted on.
def clod(center,normal,size,height,draw,index,weights):
    u=unit(np.cross(normal, [0.,0.,1.] if abs(normal[2])<.95 else [1.,0.,0.]))
    v=np.cross(normal,u)
    drift=unit(v+draw*u)
    right=np.cross(drift,normal)
    length=rng.uniform(.87,1.91)
    spin=rng.random()*pi
    rim=[]
    for a in range(6):
        angle=spin+a*pi/3+rng.uniform(-.273,.273)
        r=size*rng.uniform(.62,1.29)
        rim.append(center+normal*(height-size*rng.uniform(.04,.36))+
                   r*(right*cos(angle)+length*drift*sin(angle)))
    rim.extend([center+normal*(height+size*.59)+size*.23*drift,center-normal*(size*.43)])
    faces=[]
    for a in range(6):
        faces.extend([(a,(a+1)%6,6),((a+1)%6,a,7)])
    mud.piece(rim,faces,index,weights)
    return drift,right

def splash():
    geom=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    p=read(geom.vertices,'co')
    normals=read(geom.vertices,'normal')
    ids=read(geom.loop_triangles,'vertices',3,'i')
    a,b,c=p[ids].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    centers=V[ids].mean(1)
    amount,ground,_,_=deposits(centers)
    x,y,z=centers.T
    def sample(prob,n):
        wt=area*prob
        return rng.choice(len(wt),n,p=wt/wt.sum())
    head=head_mask(centers)
    t,l,h=local(centers).T
    # Keep the eye, the nostril cavity, the mouth and frog free of debris.
    cheek=(t<.281)&(t>.095)&(h>-.135)&(h<.097)&(abs(l)>.062)
    chin=(t<-.014)&(h<-.001)&(h>-.036)&(abs(l)<.061)
    chosen=np.concatenate([sample((z>.092)*(z<.77)*(.051+amount**1.5),938),
                           sample((z>.769)*(z<1.462)*(abs(y)>.162)*(.002+amount**1.84),700),
                           sample(head*(cheek | chin)*(.076+amount**1.3),153)])
    for j in chosen:
        tri=ids[j]
        w=rng.dirichlet([1.3,1.3,1.3])
        n=unit(w@normals[tri])
        center=w@p[tri]
        source=tri[np.argmax(w)]
        joint=skin_weights(body,source)
        leg=z[j]<.76
        face=head[j]>.5
        radius=(.00085+.0056*rng.random()**2.6)*(.58 if face else 1.)
        lift=.00128 if face else (.0026 if leg else .0024)
        hue=rng.choice(4,p=[.49,.29,.16,.06] if z[j]<.285 else [.21,.27,.32,.20])
        draw=rng.normal(.47,.31)
        d,e=clod(center,n,radius,lift,draw,hue,joint)
        if radius>.003 or rng.random()<.31:
            for k in range(rng.integers(1,4)):
                point=center+radius*rng.uniform(.79,2.67)*d+e*rng.normal(0,radius*.86)
                clod(point,n,radius*rng.uniform(.22,.61),lift*.82,draw,hue,joint)
    for foot in cast.objects:
        if not foot.name.startswith("Horse | Hoof"):
            continue
        m=foot.data
        pts=read(m.vertices,'co')
        tris=read(m.loop_triangles,'vertices',3,'i')
        a,b,c=pts[tris].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        area=np.linalg.norm(normals,axis=1)
        normals=unit(normals)
        prob=area*(abs(normals[:,2])<.79)
        joint=skin_weights(foot,0)
        for tri in rng.choice(len(tris),148,p=prob/prob.sum()):
            k=rng.dirichlet([1.,1.,1.])@pts[tris[tri]]
            if k[2]<.011 or k[2]>rng.uniform(.039,.132):
                continue
            clod(k,normals[tri],rng.uniform(.0009,.0052),.0007,.22,
                 rng.choice([0,1,2],p=[.49,.38,.13]),joint)
    mud.build('Road | Splashed clay',earth)

if worn:
    splash()

litter=Fragments()
straw=[
    material('Reed husk',(.265,.151,.052),.77),
    material('Sedge',(.112,.079,.026),.78),
    material('Broken straw',(.405,.261,.105),.71),
    material('Thatch',(.177,.093,.029),.79),
]

def stalk(path,radii,colour,weights,flat=.54):
    # Taper a bent four-sided stem into a splinter.
    tangent=unit(np.gradient(path,axis=0))
    across=unit(np.cross(tangent,[0.,1.,0.]))
    other=unit(np.cross(tangent,across))
    a=rng.random()*pi
    vertices=[]
    faces=[(3,2,1,0)]
    for i,k in enumerate(path):
        a+=rng.uniform(-.27,.27)
        for j in range(4):
            phi=a+pi*j*.5
            vertices.append(k+radii[i]*(across[i]*cos(phi)+other[i]*flat*sin(phi)))
            if i:
                r=4*(i-1)
                lo,hi=r+j,r+(j+1)%4
                faces.append((lo,hi,hi+4,lo+4))
    faces.append(tuple(range(len(vertices)-4,len(vertices))))
    litter.piece(vertices,faces,colour,weights)

def sprig(p,weights,size,tilt,seedhead=False):
    aim=unit(np.array([sin(tilt),rng.uniform(-.29,.29),-cos(tilt)]))
    cross=unit(np.cross(aim,[0.,1.,0.]))
    bend=cross*rng.uniform(-.27,.27)
    t=np.array([-.25,0.,.33,.48,.69,.81])[:,None]
    path=p+size*(aim*t+bend*t*t)
    path[2:]+=rng.uniform(-.09,.11)*cross*size
    r=rng.uniform(.00063,.00114)
    shade=rng.integers(4)
    stalk(path,r*np.array([1.,1.23,.83,1.24,.88,.25]),shade,weights,.83)
    if seedhead:
        for i in range(6):
            past=path[-3]+(path[-1]-path[-3])*(i*.152)
            direction=unit(aim+cross*(-1)**i*rng.uniform(.24,.66))
            d=direction*rng.uniform(.0056,.0107)
            stalk([past,past+d*.44,past+d,past+1.51*d],
                  [.0004,.00161,.00075,.00007],rng.integers(4),weights)
    if rng.random()<.55:
        blade=aim-cross*rng.uniform(.27,.84)
        start=path[2]
        stalk([start,start+size*blade*.236,start+size*(.283*blade+.22*aim)],
              [.00104,.00182,.00013],rng.integers(4),weights,.31)

def catches():
    # Knot stems into actual outer guide points. Use the same joint as
    # bone-parented hair, or sample the binding at the root for neck hair.
    from mathutils.kdtree import KDTree
    verts=read(body.data.vertices,'co')
    roots=np.where((verts[:,0]<-.24)&(verts[:,2]>1.48))[0]
    tree=KDTree(len(roots))
    for i in roots:
        tree.insert(verts[i],int(i))
    tree.balance()
    for obj in list(cast.objects):
        if obj.type!='CURVES' or not obj.name.startswith(('Feet','Mane','Tail')):
            continue
        strands=read(obj.data.position_data).reshape(len(obj.data.curves),-1,3)
        feet=obj.name.startswith('Feet')
        fringe=obj.name.endswith('Forelock')
        tail=obj.name.startswith('Tail')
        count=(5 if feet else 4 if fringe else 23 if tail else 16)
        for i in range(count):
            j=int(rng.integers(*((2,6) if feet else (9,20) if fringe else
                                 (22,31) if tail else (12,29))))
            column=strands[:,j]
            x,y,z=column.T
            flank=np.sign(y.mean()) if feet else (1 if i%5==4 else -1)
            score=(y*flank if not fringe else -y*.64-x*.86)
            pool=np.flatnonzero((score>np.quantile(score,.843))&(score<np.quantile(score,.984)))
            if not len(pool):
                continue
            index=rng.choice(pool)
            p=column[index]
            if fringe:
                # Keep seedheads high in the forelock, clear of the lids.
                while j>5 and p[2]<2.001:
                    j-=1
                    p=strands[index,j]
            if feet and p[2]<.044:
                continue
            if obj.parent_bone:
                w=[(obj.parent_bone,1.)]
            else:
                _,anchor,_=tree.find(strands[index,0])
                w=skin_weights(body,anchor)
            size=rng.uniform(.016,.061)*(.64 if feet else .69 if fringe else 1.)
            sprig(p,w,size,rng.uniform(-1.39,1.56),i%6==1)
    litter.build('Road | Caught meadow grass',straw)

if worn:
    catches()
bpy.context.view_layer.update()


def shot(prefix):
    return next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(prefix))
whole, portrait, eye, muzzle, reverse, profile=[shot('%02d'%k) for k in range(1,7)]
def aim(cam,pt,scale):
    cam.rotation_euler=(Vector(pt)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
aim(portrait,(-1.10,-.065,1.829),1.288)
aim(eye,(-1.191,-.198,1.91),.339)
aim(muzzle,(-1.36,-.144,1.566),.412)
road=whole.copy()
road.data=whole.data.copy()
road.name='07 | Clay at the heels'
bpy.data.collections['Studio'].objects.link(road)
road.location=(1.27,-6.1,.74)
aim(road,(-.431,-.068,.33),.937)
near=whole.copy()
near.data=whole.data.copy()
near.name='08 | At the gate'
bpy.data.collections['Studio'].objects.link(near)
near.location=(-6.5,-2.76,2.425)
aim(near,(-1.106,-.077,1.823),1.201)
# Neutral window light catches the tear film below the upper lashes.
bpy.data.objects['Tall window'].data.color=(1.,.881,.762)
bpy.data.objects['Eye catch'].data.energy=63
scene.camera=whole
scene.render.filepath='//'+stem+'.png'
# A destructive fold would change the face winding. Test on the rest mesh,
# with no edit to the vertex order, UV seams, or the armature.

def check_sculpt():
    tri=read(body.data.loop_triangles,'vertices',3,np.int32)
    def normals(p):
        a,b,c=p[tri].transpose(1,0,2)
        return np.cross(b-a,c-a)
    p=read(body.data.vertices,'co')
    assert np.isfinite(p).all()
    assert np.array_equal(p[head_mask(V)==0],V[head_mask(V)==0])
    assert (np.sum(normals(p)*normals(V),axis=1)>0).all()
    print('Head check passed. Original winding on',len(tri),'body triangles.')

check_sculpt()
if '--no-save' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(stem+'.blend')),compress=True)
if '--gpu' in sys.argv:
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = 'OPTIX'
    pref.get_devices()
    if any(d.type=='OPTIX' for d in pref.devices):
        for d in pref.devices:
            d.use=d.type=='OPTIX'
        scene.cycles.device='GPU'
scene.render.use_persistent_data=True
if draft:
    scene.cycles.samples=8
for cam,suffix,w,h in [(whole,'',2400,1760),(portrait,'-Head',2040,1700),
                       (reverse,'-Front',2100,1580),(profile,'-Side',1920,1440),
                       (eye,'-Eye',1680,1120),(muzzle,'-Muzzle',1680,1200),(road,'-Road',1640,1280),
                       (near,'-Gate',1780,1550)]:
    flag = '-'+suffix.lower() if suffix else '--whole'
    if flag in sys.argv or ('--render' in sys.argv and cam in (whole,portrait,reverse,profile,near)):
        scene.camera=cam
        scene.render.resolution_x,scene.render.resolution_y=w,h
        scene.render.resolution_percentage=49 if draft else 100
        scene.render.filepath=str(folder/(stem+suffix+'.png'))
        bpy.ops.render.render(write_still=True)


if draft and '--study' in sys.argv:
    for name,place in [('Lateral',(-.1,-6,1.785)),('Direct',(-7,-1.051,1.815))]:
        near.location=place
        aim(near,(-1.216,-.086,1.841),1.121)
        scene.camera=near
        scene.render.resolution_x,scene.render.resolution_y=1720,1640
        scene.render.resolution_percentage=50
        scene.render.filepath=str(folder/(stem+'-'+name+'.png'))
        bpy.ops.render.render(write_still=True)

