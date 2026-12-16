"""Photo study of the resting muzzle of Greywater Bay. Build in Blender 5.3.

Run at the project root with --render after Blender's -- separator.
Source photographs and the V5 build are documented in docs/assets.md.
The photos informed the proportions only. All geometry and shading are local."""
from pathlib import Path
from math import pi, sin, cos
import sys
import bpy
import numpy as np
from mathutils import Vector

root = Path.cwd()
art = root / 'docs/design/characters'
draft = '--draft' in sys.argv
folder = root/'Saved' if draft else art
stem = 'ValeHorse-v6'
bpy.ops.wm.open_mainfile(filepath=str(art/'ValeHorse-v5.blend'))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
cast = bpy.data.collections['Greywater Bay | Roadworn']
cast.name = 'Greywater Bay | Roadworn V6'
cast.asset_data.description = 'Bay riding horse with relaxed lips, folded nostrils and road-worn coat'
body = bpy.data.objects['Horse | Body']
rig = bpy.data.objects['Horse | Rig']
rng = np.random.default_rng(286031)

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


# The axes of the lowered head. Coordinates in mm along the bridge, out
# towards the cheek, and forward, normal to the bridge. Blender uses metres.
yaw=.167
slope=.97
rear=np.array([cos(yaw),sin(yaw),0.])
side=np.array([-sin(yaw),cos(yaw),0.])
up=np.array([0.,0.,1.])
bridge=rear*cos(slope)+up*sin(slope)
dorsal=up*cos(slope)-rear*sin(slope)
frame=np.stack((bridge,side,dorsal),axis=1)
origin=np.array([-.724,0,1.648])-.701*rear-.06*up

def local(p):
    return ((p-origin)@frame)*1000

def world(q):
    return (q*.001)@frame.T+origin

mesh=body.data
V=read(mesh.vertices,'co')
Q=local(V)


def form_coordinates():
    """Recover the smooth parameter surface before the V3 nose and lip cuts.
    Follow the V3 two-stage edge split. Only coordinates come from this cage.
    """
    import bmesh
    with bpy.data.libraries.load(str(art/'ValeHorse.blend'),link=False) as (src,dst):
        dst.meshes=['Horse | Sculpt']
    cage=dst.meshes[0]
    bm=bmesh.new()
    bm.from_mesh(cage)
    axis=unit(np.array([.637,0.,.771]))
    high=np.array([-axis[2],0.,axis[0]])
    ref=np.array([-1.445,0.,1.396])
    eye=ref+.390*axis+.041*high
    for stage in range(2):
        edges=[]
        for edge in bm.edges:
            x,y,z=edge.verts[0].co
            if x>-.947 or z<1.25:
                continue
            if not stage or x< -1.354 or (abs(x-eye[0])<.075 and abs(z-eye[2])<.064):
                edges.append(edge)
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4],ngon_method='BEAUTY')
    bm.to_mesh(cage)
    bm.free()
    cage.update()
    assert len(cage.vertices)==len(V)
    assert np.array_equal(read(mesh.edges,'vertices',2,'i'),read(cage.edges,'vertices',2,'i'))
    p=read(cage.vertices,'co')
    bpy.data.meshes.remove(cage)
    return (p-ref)@np.stack((axis, np.array([0.,1.,0.]), high),axis=1)*1000

cage=form_coordinates()


# The rest of the horse, including the brow and jaw, is untouched.
zone=(cage[:,0]<191)&(V[:,0]<-1.07)&(V[:,2]>1.275)
t,y,h=cage[zone].T
s=np.tanh(y/20)
w=abs(y)
blend=smooth((191-t)/83)
# Natural closed seam, rising slightly into the rounded mouth corner.
seam=-2.1-11*smooth((t+46)/140)-10.9*g((t-85)/37)-2.3*g((t-88)/8)-5.88*g((t-32)/53)
seam+=1.41*np.sin(t*.069+.37*s)+.68*np.sin(y*.053)+2.8*g((t-73)/13)
lip=h-seam
mouth=smooth((105-t)/23)
corner=g((t-86-.24*lip)/8.86)*g((lip+.54)/8.7)
# Elliptical sections of the nose. Sweep in a shallow S from the floor of
# the nostril to the pocket just above the alar fold.
arc=np.arctan2(h-6.8,w)
a=(t-77+1.8*s)/48.8
bend=2.4*g((a+.55)/.56)-3.9*g((a-.365)/.469)+7.5*g((a-.957)/.287)
f=(arc-.697)*99-bend-.57*s
radius=22.34-2.78*g((a-.45)/.37)+1.19*g((a+.34)/.34)
b=f/radius
r=(abs(a)**2.19+abs(b)**2.19)**(1/2.19)
inside=smooth((1.044-r)/.754)
inner=smooth((b+.37)/.73)
outer=smooth((.13-b)/.61)
# The rolled upper lip meets a wider lower cushion. Both continue through
# the front centreline. Groove depth falls away behind the mouth corner.
pad=(7.64*g((lip-16.1)/16.7)+10.3*g((lip+15.4)/16.2))*mouth
cut=mouth*(7.46*g(lip/2.73)+3.12*g(lip/6.04))+6.9*corner
toward=smooth((39-t)/92)
sidewall=smooth((t+45)/51)*.74+.26
# Fine radial creases fan out from the commissure and fade out on the chin.
track=t+.061*lip-.0108*lip**2+.9*np.sin(.206*lip+.82*s)
grooves=np.zeros_like(t)
for i,pos in enumerate((10,23,33.7,43.6,52,60,67.5,74.3,80.7,87.8,94)):
    phase=track-pos+.73*np.sin(1.72*i+lip*.21+s)
    span=1.88+.39*sin(i*3.551)
    grooves+=(g(phase/span)-.44*g((phase+2.5)/(span*1.6)))*(.82+.24*sin(5.83*i))
grooves*=g((lip-2.4)/31.3)*smooth(abs(lip)/7.7)*smooth((106-t)/24)
puff=pad-cut-2.71*grooves
puff+=4.3*g((t-84-.21*lip)/17.2)*g((lip-6.4)/20.)
puff-=2.6*g((t-103-.39*lip)/6.1)*g((lip-6.7)/19.)
# A shallow chin groove separates the lower roll from the bone.
chin=9.04*g((lip+34)/11.85)*g((t-23)/60)
puff-=chin
puff+=3.5*g((h-17)/22)*g((t-33)/37)
# Turn the nostril inward above the opening. The outside edge is thinner.
# This is one continuous vestibule with the same winding as the head.
alar=(11.4+1.85*inner+3.8*g((a-.75)/.35))*g((r-1.087)/(.425+.095*inner))
alar-=32*inside+2.04*g((r-1.73)/.193)*g((a-.67)/.73)
alar-=2.9*g((r-1.54)/.154)*g((a-.37)/.56)*outer
alar+=5.3*g((a-.417)/.32)*g((b-.91)/.49)
alar-=2.24*g((r-1.83)/.136)*g((a-.33)/.77)*outer
# Narrow ridge and crease along the outer wing. Ramp the floor into the
# opening, leaving a deep shadow above the return of the inner fold.
alar+=4.8*g((r-1.19)/.235)*(.31+.69*outer)*g((a+.13)/1.23)
alar-=3.2*g((r-1.668)/.149)*outer*g((a-.08)/.813)
alar+=11.9*g((a+.55)/.432)*g((b+.18)/.802)
alar+=6.6*g((a+.19)/.46)*g((b+.49)/.204)
alar-=2.5*g((a-.65)/.37)*g((b-.25)/.58)
alar+=6.1*g((a-.35)/.394)*g((b-.734)/.302)
alar-=1.14*g((f-36.6-6.5*a)/3.65)*g((a-.31)/.58)
alar+=2.24*g((a-.18)/.69)*g((b+.94)/.346)
alar+=.31*np.sin(t*.59+2.7*np.sin(h*.157)+s)*g((r-1.74)/.32)*g((a-.49)/.7)
# Tuck the middle of the rim beneath the top flap.
roll=6.85*g((a-.44)/.382)*g((b-.761)/.48)
# Ridges broken by dimpled patches on both sides of the whisker pad.
pits=np.zeros_like(t)
prng=np.random.default_rng(9126)
for j in [-1,1]:
    for row in range(4):
        for k in range(10-row):
            u=-26+k*10.65+row*2.41+prng.uniform(-1.67,1.67)
            z=8.63+row*7.76+prng.uniform(-1.89,1.89)
            if row>1 and u>33:
                continue
            d=np.hypot((t-u)/1.91,(lip-z)/1.83)
            on_side=smooth(j*y/27)
            pits+=on_side*(1.83*g(d/1.54)-2.63*g(d/.69))
puff+=pits
grain=np.sin(.33*t+np.cos(.31*h))*.29*np.cos(.29*h+.087*y)
puff+=grain
T=t-44.6-12.7*g((t+32)/45)*smooth((-lip+7)/25)
T-=2.5*g((t+33)/36)*smooth(w/52)
T+=5.9*g((t+39)/44)*g((lip-5.5)/20)
T-=5.69*g((t+39)/43)*g((lip+26)/17.9)
T+=4.61*g((t+23)/41)*g((lip+49)/11.98)
T-=23*smooth((t-71)/98)*smooth((-h+19)/83)
T+=9.7*g((h+75)/27)*g((t+16)/47)
T-=toward*(puff+2.8*g((h+18)/26))
T+=.078*alar+9.45*inside
Y=y*(.76+.256*smooth((t-47)/91))+.91+1.74*g((t+21)/57)
cheek=13.4*g((t-74)/52)*g((arc-.496)/.395)
Y+=s*(sidewall*puff+.684*alar+.67*roll+cheek)
Y+=s*(4.2*g((t+24)/22)*g((lip+16)/21)+5.9*g((t-70)/42)*g((arc-.236)/.56))
Y-=s*7.3*g((t-43)/39)*g((h+64)/29)
H=h*1.006-31.8+3.2*g((t-115)/58)+.23*grain
H+=.777*alar-.69*roll+3.1*g((t-66)/49)*g((arc-.718)/.78)
H+=5.4*g((t+9)/48)*g((h-53)/38)
H+=5.2*g((h+77)/34)*g((t+16)/64)-12*smooth((t-52)/96)*smooth((-h-6)/65)
H-=.306*lip*g(lip/8.7)*mouth
H+=.7*grooves*g((t-86)/15)
H+=2.1*toward*g((lip+20)/16)
H-=3.1*g((t+22)/41)*g((lip+47)/19)
# A round free edge, then a short break above the chin.
T+=toward*(2.62*g((lip+16)/9.7)-6.14*g((lip+34)/13.5)+4.1*g((lip+54)/12))
T-=toward*4.8*g((lip-4.2)/11.4)
T+=toward*3.1*g((lip+25)/12.9)
H-=toward*3.94*g((lip+22)/15.5)
H+=1.98*g((t-18)/58)*g((arc-.16)/.284)
H+=2.8*outer*g((r-1.12)/.402)*g((a-.38)/.93)
Y+=s*1.1*g((lip+15)/18)*g((t-47)/44)
T+=1.31*s*g((t+26)/42)*g((lip+16)/33)
newV=V.copy()
newV[zone]=tint(V[zone],world(np.stack((T,Y,H),axis=1)),blend)
# Preserve the V5 texture at the transition to the bridge. Dark wet skin in
# the cavity and cooler highlights on the two free edges of the lips.
def paint():
    data=mesh.color_attributes['Bay'].data
    color=read(data,'color',4)
    old=color[zone,:3]
    ripple=.35*np.sin(.205*t+np.sin(.16*h))*np.sin(.237*h-.065*y)+.34*np.cos(.073*t+.051*y+.157*h)
    fleece=smooth((t+6*ripple-78)/86)
    col=np.tile([.018,.0145,.0147],(len(t),1))
    col=tint(col,[.028,.019,.014],g((t+23)/52)*smooth((h+7)/27))
    col=tint(col,[.017,.014,.015],g((lip+9)/24)*mouth)
    col=tint(col,[.006,.0043,.0048],g((r-1.142)/.31)*.79)
    col=tint(col,[.0094,.0032,.0028],smooth((1.055-r)/.57))
    floor=g((a+.66)/.37)*g((b+.28)/.93)*smooth((1.16-r)/.25)
    col=tint(col,[.032,.022,.020],floor*.84)
    col=tint(col,[.048,.037,.033],.59*g((r-1.163)/.24)*smooth((.76-b)/.97))
    col=tint(col,[.062,.038,.021],.69*g((t+31)/38)*g((lip-18)/23))
    col*=1-(.49*g((lip+18)/13)*mouth)[:,None]
    col=tint(col,[.022,.018,.02],.81*g((lip-2)/32)*g((t-61)/47))
    col*=1-(.47*g((r-1.69)/.13)*g((a-.3)/.71)*outer)[:,None]
    col=tint(col,[.00034,.00017,.00012],sat(mouth*g(lip/3.58)*1.31+corner))
    col*=np.maximum(.21,1+.245*ripple+.162*grain-.45*grooves+.31*pits+rng.normal(0,.074,len(t)))[:,None]
    shade=smooth((old[:,0]-.061)/.126)
    col=tint(col,old,sat(fleece*(1-smooth((1.34-r)/.28))+.46*shade))
    color[zone,:3]=tint(old,col,blend)
    write(data,color,'color')
    attr=mesh.attributes['Muzzle'].data
    skin=read(attr,'value',1)
    skin[zone,0]+=blend*(mouth*.1+.87*(1-inside)-skin[zone,0])
    write(attr,skin,'value')
    # The deeper tissue does not catch the large rectangular key light.
    shine=np.full(len(V),.165,'f')
    rim=.172*g((r-1.14)/.238)+.164*g((lip+5)/21)*mouth
    shine[zone]=(.165+rim)*(1-.825*smooth((.91-r)/.29)*smooth((a+1.3)/1.01))
    spec=mesh.attributes.new('Skin sheen','FLOAT','POINT')
    write(spec.data,shine,'value')
    nodes=mesh.materials[0].node_tree
    bsdf=next(n for n in nodes.nodes if n.type=='BSDF_PRINCIPLED')
    attr=nodes.nodes.new('ShaderNodeAttribute')
    attr.attribute_name='Skin sheen'
    attr.location=(-154,-779)
    nodes.links.new(attr.outputs['Fac'],bsdf.inputs['Specular IOR Level'])
    return color[:,:3]

pigment=paint()
write(mesh.vertices,newV,'co')
mesh.update()


from mathutils.bvhtree import BVHTree
tri=read(mesh.loop_triangles,'vertices',3,'i')
active=tri[zone[tri].any(axis=1)]
def evaluate(p):
    v1,v2,v3=p[active].transpose(1,0,2)
    return np.cross(v2-v1,v3-v1)
def audit():
    face=evaluate(newV)
    area=np.linalg.norm(face,axis=1)
    print('Minimum double area',area.min(),'triangles',len(face))
    # The normals at old lips and inside the V5 nostrils naturally turn.
    # Test for actual intersections using the new surface against itself.
    tree=BVHTree.FromPolygons(newV,active,all_triangles=True)
    pairs=tree.overlap(tree)
    pairs=[(i,j) for i,j in pairs if i<j and not set(active[i]).intersection(active[j])]
    print('Overlapping triangle pairs',len(pairs))
    for i,j in pairs[::max(1,len(pairs)//9)][:9]:
        print('overlap',cage[active[[i,j]]].mean(1).round(2))
    # The old rounded cage cannot provide a normal reference inside a
    # cavity. Verify shared-edge winding on the continuous surface instead.
    edge=np.concatenate((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]),axis=0)
    key=edge[:,0].astype(np.int64)*len(V)+edge[:,1]
    back=edge[:,1].astype(np.int64)*len(V)+edge[:,0]
    assert np.array_equal(np.sort(key),np.sort(back))
    assert len(np.unique(key))==len(key)
    coords=read(mesh.uv_layers.active.uv,k=2)
    uvtri=read(mesh.loop_triangles,'loops',3,'i')
    x,y,z=coords[uvtri].transpose(1,0,2)
    area_uv=(x-z)[:,0]*(y-z)[:,1]-(x-z)[:,1]*(y-z)[:,0]
    assert np.isfinite(coords).all() and np.min(area_uv)>0
    print('Watertight body, consistent winding. Smallest signed UV area',area_uv.min())
    assert np.isfinite(newV).all() and area.min()>1.e-12
    assert np.array_equal(newV[~zone],V[~zone])
    assert not pairs
audit()


# Match V5 roots by their original UV triangle. The new nostril can have a
# completely different normal than the one at the corresponding V5 vertex.
def bind(tree,points,triangles,positions):
    nearest=[tree.find_nearest(p) for p in points]
    contact=np.asarray([q[0] for q in nearest])
    index=np.array([q[2] for q in nearest])
    i=triangles[index]
    a,b,c=positions[i].transpose(1,0,2)
    u,v,d=b-a,c-a,contact-a
    def dot(x,y):
        return (x*y).sum(1)
    uu,uv,vv,du,dv=dot(u,u),dot(u,v),dot(v,v),dot(d,u),dot(d,v)
    det=uu*vv-uv*uv
    y=(vv*du-uv*dv)/det
    z=(uu*dv-uv*du)/det
    return index,np.stack([1-y-z,y,z],axis=1)

normals=read(mesh.vertices,'normal')
def blend3(arr,index,k):
    return np.einsum('ijk,ij->ik',arr[index],k)

def field(values,other=0.):
    all_values=np.full(len(V),other,dtype=np.float64)
    all_values[zone]=values
    return all_values

rim_field=field(r,6.)
mouth_field=field(lip,99.)
reach=field(blend)
uv=read(mesh.uv_layers.active.uv,k=2).astype('d')
loops=read(mesh.loop_triangles,'loops',3,'i')
mask=zone[tri].any(axis=1)
patch=loops[mask]
uv3=np.column_stack((uv,np.zeros(len(uv))))
chart=BVHTree.FromPolygons(uv3,patch,all_triangles=True)
def offset(attr,weights,ids):
    return np.sum(attr[ids]*weights,axis=1)

def groom():
    obj=bpy.data.objects["Coat | Face and ear velvet"]
    d=obj.data
    roots=read(d.attributes['surface_uv_coordinate'].data,k=2)
    pts=read(d.position_data).reshape(len(roots),-1,3)
    q=local(pts[:,0])
    subset=np.flatnonzero((q[:,0]<184)&(q[:,2]>-239))
    loc=np.column_stack((roots[subset],np.zeros(len(subset))))
    k,bary=bind(chart,loc,patch,uv3)
    match=np.linalg.norm(blend3(uv3,patch[k],bary)-loc,axis=1)<.0000007
    subset=subset[match]
    idx=active[k[match]]
    bary=bary[match]
    P=blend3(newV,idx,bary)
    N=unit(blend3(normals,idx,bary))
    D=offset(reach,bary,idx)
    lipdist=offset(mouth_field,bary,idx)
    near=offset(rim_field,bary,idx)
    nap=smooth((near-1.00)/.33)*smooth(abs(lipdist)/8)
    current=pts[subset]
    tang=current[:,-1]-current[:,0]
    length=np.linalg.norm(tang,axis=1)
    tang=unit(tang-N*np.sum(N*tang,axis=1)[:,None])
    p=P-.00026*N
    lt=(np.minimum(length,.0058)*(.14+.79*nap))[:,None]
    new=np.stack((p,P+lt*(tang*.435+N*.31),P+lt*(tang*.915+N*.374)),1)
    pts[subset]=current+(new-current)*D[:,None,None]
    write(d.position_data,pts)
    rgb=read(d.attributes['Fibre'].data)
    colours=blend3(pigment,idx,bary)*rng.lognormal(-.23,.41,(len(D),1))
    silver=rng.random(len(D))<.035
    colours[silver]*=5.4
    rgb[subset]=tint(rgb[subset],np.clip(colours,.00025,.59),D)
    write(d.attributes['Fibre'].data,rgb)
    d.update_tag()
    print("Reprojected short hair",len(subset))
    # Each old clay fleck is a separate eight-vertex fragment. Carry the
    # entire fragment with its closest surface point, without stretching it.
    clay=bpy.data.objects['Road | Splashed clay'].data
    chips=read(clay.vertices,'co').reshape(-1,8,3)
    mid=chips.mean(1)
    loc=local(mid)
    sel=np.flatnonzero((loc[:,0]<180)&(loc[:,2]>-216)&(mid[:,2]>1.27))
    tree=BVHTree.FromPolygons(V,active,all_triangles=True)
    i,wgt=bind(tree,mid[sel],active,V.astype('d'))
    ind=active[i]
    drift=blend3(newV-V,ind,wgt)
    chips[sel]+=drift[:,None]
    write(clay.vertices,chips,'co')
    clay.update()

groom()

# Area-weighted follicles in local coordinates. Both the new short velvet
# and the existing whiskers remain editable Blender Curves.
def roots_for(prob,count):
    xyz=newV[active]
    area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
    chances=area*np.mean(prob[active],axis=1)
    choice=rng.choice(len(active),size=count,p=chances/chances.sum())
    i=active[choice]
    k=rng.dirichlet([1.,1.,1.],count)
    P=blend3(newV,i,k)
    N=unit(blend3(normals,i,k))
    stamp=blend3(uv,patch[choice],k)
    colour=blend3(pigment,i,k)
    return P,N,stamp,colour

def whiskers():
    obj=bpy.data.objects['Whiskers | Lip and chin']
    d=obj.data
    n=len(d.curves)
    pad_area=(1.62*g((lip-17)/19)+.35*g((lip+33)/13))*smooth((92-t)/45)
    upper=1.71*g((r-1.36)/.23)*smooth((.73-a)/.53)
    chin_area=g((h+71)/21)*g((t-18)/48)
    mask=(pad_area+upper+.71*chin_area)*smooth((r-1.05)/.36)*smooth(abs(lip)/7)
    P,N,_,_=roots_for(field(mask),n)
    positions=local(P)
    dex=np.sign(positions[:,1])
    v=rng.uniform(.09,.55,(n,1))
    flow=unit(N*.95-bridge*v+.18*rng.normal(size=(n,3))+.12*dex[:,None]*side)
    long=rng.random(n)<.135
    length=np.where(long,rng.uniform(.012,.043,n),rng.uniform(.0026,.0097,n))
    f=np.linspace(0.,1.,d.curves[0].points_length)[None,:,None]
    sag=up*rng.uniform(-.46,-.183,(n,1))+rng.normal(0.,.071,(n,3))
    pts=P[:,None]-.00038*N[:,None]+length[:,None,None]*(f*flow[:,None]+f*f*sag[:,None])
    write(d.position_data,pts)
    width=rng.uniform(.000062,.000171,(n,1))
    write(d.attributes['radius'].data,width*(1-.954*f[0,:,0]),'value')
    colour=np.array([.027,.014,.009])*rng.lognormal(-.25,.62,(n,1))
    silver=rng.random(n)<.18
    colour[silver]=rng.uniform(.16,.6,(silver.sum(),1))*[.67,.57,.44]
    write(d.attributes['Fibre'].data,colour)
    d.update_tag()

def velvet():
    n=18300
    mask=(.3+.59*g((h-23)/45)+.64*g((t+19)/37))*smooth((137-t)/61)
    mask+=1.69*g((r-1.194)/.25)
    mask*=smooth((r-.849)/.29)*smooth((abs(lip)-2.)/12)
    P,N,uvs,col=roots_for(field(mask),n)
    src=bpy.data.objects['Coat | Face and ear velvet']
    label='Coat | Muzzle velvet'
    d=bpy.data.hair_curves.new(label)
    d.add_curves([3]*n)
    obj=bpy.data.objects.new(label,d)
    cast.objects.link(obj)
    d.materials.append(src.data.materials[0])
    t0,y0,h0=local(P).T
    direction=-bridge+.38*side*np.tanh(y0[:,None]/31)+rng.normal(0,.35,(n,3))
    flow=unit(direction-N*np.sum(N*direction,axis=1)[:,None])
    length=rng.uniform(.00125,.00319,(n,1))
    pts=np.stack([P-.00019*N,P+length*(.41*flow+.37*N),P+length*(.91*flow+.48*N)],axis=1)
    write(d.position_data,pts)
    radius=d.attributes.new('radius','FLOAT','POINT')
    write(radius.data,rng.uniform(.000038,.000082,(n,1))*[1,.82,.133],'value')
    rgb=col*rng.lognormal(.018,.49,(n,1))
    silver=rng.random(n)<.055
    rgb[silver]=rng.uniform(.06,.33,(silver.sum(),1))*[.75,.6,.44]
    write(d.attributes.new('Fibre','FLOAT_VECTOR','CURVE').data,np.clip(rgb,.00021,.65))
    d.surface=body
    d.surface_uv_map=mesh.uv_layers.active.name
    write(d.attributes.new('surface_uv_coordinate','FLOAT2','CURVE').data,uvs)
    obj.parent=body
    obj.modifiers.new('Follow hide','NODES').node_group=src.modifiers[0].node_group

whiskers()
velvet()
bpy.context.view_layer.update()


def camera(prefix):
    return next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(prefix))

whole,portrait,muzzle,near=[camera(k) for k in ('01','02','04','08')]

def view(name,direction,target,scale):
    c=muzzle.copy()
    c.data=muzzle.data.copy()
    c.name=name
    bpy.data.collections['Studio'].objects.link(c)
    c.location=target+direction*5.
    c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler()
    c.data.ortho_scale=scale
    return c

front=view('09 | Nostrils',-rear+.468*up,origin+.007*up,.37)
profile=view('10 | Closed mouth',-side-.035*rear,origin+.052*rear+.002*up,.422)
muzzle.location=(-5.2,-4.63,1.92)
muzzle.rotation_euler=(Vector(origin+.038*rear+.0005*up)-muzzle.location).to_track_quat('-Z','Y').to_euler()
muzzle.data.ortho_scale=.422
scene.camera=whole
scene.render.filepath='//'+stem+'.png'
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
scene.cycles.samples=5 if draft else 24

for cam,suffix,wid,height in [(muzzle,'-Muzzle',1820,1456),(profile,'-Lips',1760,1420),
                             (front,'-Nose',1640,1392),(portrait,'-Head',2040,1700),
                             (near,'-Gate',1780,1550),(whole,'',2400,1760)]:
    flag='-'+suffix.lower() if suffix else '--whole'
    if flag in sys.argv or '--render' in sys.argv:
        scene.camera=cam
        scene.render.resolution_x,scene.render.resolution_y=wid,height
        scene.render.resolution_percentage=46 if draft else 100
        scene.render.filepath=str(folder/(stem+suffix+'.png'))
        bpy.ops.render.render(write_still=True)

# A temporary studio comparison after saving. Append V5 only during review
# and frame both noses with one orthographic camera at the same scale.
if '--compare' in sys.argv:
    from tempfile import TemporaryDirectory
    from shutil import copyfile

    source=art/'ValeHorse-v5.blend'
    # With --no-save V5 is still open. Blender cannot append from the
    # active file, so read the original collection from a temporary copy.
    with TemporaryDirectory() as tmp:
        if Path(bpy.data.filepath).resolve()==source.resolve():
            source=copyfile(source,Path(tmp)/source.name)
        with bpy.data.libraries.load(str(source),link=False) as (src,dst):
            dst.collections=['Greywater Bay | Roadworn']
    before=dst.collections[0]
    scene.collection.children.link(before)
    right=muzzle.rotation_euler.to_matrix()@Vector((1,0,0))
    for col,sign in [(before,-1),(cast,1)]:
        root_joint=next(o for o in col.objects if o.type=='ARMATURE')
        root_joint.location+=sign*right*.211
        for o in col.objects:
            if o.type=='CURVES' and o.name.startswith(('Mane','Tail','Feet','Coat | Legs','Coat | Flanks')):
                o.hide_render=True
    # Clip the chest behind the adjacent muzzle out of this detail view.
    muzzle.data.clip_end=(muzzle.location-Vector((-1.378,-.111,1.5885))).length+.166
    scene.camera=muzzle
    muzzle.data.ortho_scale=.819
    scene.render.resolution_x=2320
    scene.render.resolution_y=1012
    scene.render.resolution_percentage=43 if draft else 100
    scene.cycles.samples=5 if draft else 23
    scene.render.filepath=str(folder/(stem+'-Compare.png'))
    bpy.ops.render.render(write_still=True)

