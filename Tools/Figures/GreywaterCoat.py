"""Bake the V9 coat onto the reduced hide. Run in Blender at project root.
The byte rows follow BTK3 (row zero is V=0). Neither map needs a runtime groom.
"""
from pathlib import Path
import struct
import sys
import time
import zlib

import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path.cwd()
OUT = ROOT/'Saved/Dev/Workshop'
OUT.mkdir(parents=True,exist_ok=True)
SIZE = 8192
NORMAL_SIZE = SIZE//2
COUNT = SIZE*SIZE
rng = np.random.default_rng(68431)
start = time.perf_counter()


def log(*data):
    print(f'{time.perf_counter()-start:.1f}s',*data,flush=True)


def read(items,key='vector',width=3,dtype='f'):
    a = np.empty((len(items),width),dtype)
    items.foreach_get(key,a.ravel())
    return a


def smooth(v):
    u = np.clip(v,0,1)
    return u*u*(3-2*u)


def dot(a,b):
    return np.einsum('ij,ij->i',a,b)


def png(name,data,size=SIZE):
    # Explicit rows, no Blender view transform, no premultiplication of roughness.
    def chunk(stream,kind,buf):
        stream.write(struct.pack('>I',len(buf))+kind+buf+struct.pack('>I',zlib.crc32(kind+buf)))
    channels = data.shape[-1]
    with (OUT/(name+'.png')).open('wb') as stream:
        stream.write(b'\x89PNG\r\n\x1a\n')
        chunk(stream,b'IHDR',struct.pack('>2I5B',size,size,8,6 if channels==4 else 2,0,0,0))
        raw = np.zeros((size,1+size*channels),'u1')
        # PNG Sub predicts from the previous pixel, keeping the full
        # resolution map compact when packed inside the Blender asset.
        raw[:,0] = 1
        pixels = data.reshape(size,size,channels)
        raw[:,1:1+channels] = pixels[:,0]
        np.subtract(pixels[:,1:],pixels[:,:-1],out=raw[:,1+channels:].reshape(size,size-1,channels))
        chunk(stream,b'IDAT',zlib.compress(raw.tobytes(),4))
        chunk(stream,b'IEND',b'')
    log('Wrote',name,data.shape)


def hair_cards():
    # R pigment, G cross-fibre slope, B individual hairs, A the filtered
    # footprint of each group. The last lane is solid for guard hairs.
    n = 2048
    rng = np.random.default_rng(1774)
    cards = np.empty((n,8,n//8,4),'f')
    v = (np.arange(n,dtype='f')[:,None]+.5)/n
    x = np.arange(n//8,dtype='f')[None,:]+.5
    for lane,count in enumerate((5,4,6,5,4,4,3)):
        loose = lane>=5
        bed = np.zeros((n,n//8),'f')
        fibres = np.zeros_like(bed)
        # Bleed pigment through the transparent gaps. A mip averages the
        # neighbouring colours without adding a black border to each hair.
        tone = np.full_like(bed,.44)
        centres = np.linspace(39,217,count)+rng.uniform(-10.,10.,count)
        if loose:
            centres = (41,88,123,202) if lane==5 else (53,136,184)
        for part,centre in enumerate(centres):
            phase = rng.uniform(0.,2*np.pi)
            wave = np.sin(phase+v*rng.uniform(5.,10.))
            drift = rng.uniform(-30.,30.)*v*v
            path = centre+drift+wave*(11. if loose else 7.+5.*v)
            path += 3.6*np.sin(16.*v+phase*1.7)
            width = rng.uniform(4.8,5.6) if loose else rng.uniform(14.,19.)
            taper = 1.-(.42 if loose else .68)*smooth((v-.46)/.56)
            radius = width*taper
            stop = rng.uniform(.81,1.)
            profile = smooth((1.35-abs(x-path)/radius)*1.43)*smooth((stop-v)*12.)
            # At distance only the leading hairs of the veil are wide
            # enough to keep a continuous edge against the sky.
            if not loose or part in ((1,3) if lane==5 else (0,2)):
                np.maximum(bed,profile,out=bed)
            # Streaks at two scales. The broader changes in pigment run
            # continuously along the fall and survive the first few mips.
            grain = (x-path)/taper+2.2*np.sin(phase+.42*x+.96*wave)
            band = np.cos(grain*rng.uniform(.25,.39)+phase)
            dye = rng.uniform(.33,.49)+.26*band
            tone += (dye-tone)*profile

            # Comb a separate fine silhouette with roots close together,
            # a little curl, stray crossings and staggered tapered tips.
            amount = 6 if loose else 13
            for j in range(amount):
                offset = 2.*(j+rng.uniform(.12,.88))/amount-1.
                spread = rng.uniform(-1.,1.)*(24. if loose else 13.)
                ripple = np.sin(rng.uniform(9.,17.)*v+rng.uniform(0.,6.28))
                reach = min(1.,stop+rng.uniform(-.065,.16))
                t = v/reach
                strand = path+offset*(12. if loose else width)*(.86+.29*v)
                strand += (1.8+4.1*v)*ripple+spread*v*v
                r = rng.uniform(.58,1.08) if loose else rng.uniform(.84,1.56)
                r *= 1.-.67*smooth((t-.69)/.31)
                ink = smooth((r+.7-abs(x-strand))*.73)*smooth((1.-t)*38.)
                shade = np.clip(rng.lognormal(-.85,.54),.09,.96)
                tone += (shade-tone)*ink*.73
                np.maximum(fibres,ink,out=fibres)
        border = smooth((122.-abs(x-128.))/9.)
        slope = .5-.56*np.gradient(fibres,axis=1)
        cards[:,lane] = np.stack([tone,slope,fibres*border,bed*border],axis=2)
        log('Hair lane',lane,'near/far coverage',*[round(float((a*border>=.38).mean()),3)
                                                   for a in (fibres,bed)])
    cards[:,7] = (.46,.5,1.,1.)
    png('T_BayHair',np.rint(np.clip(cards,0,1)*255).astype('u1'),n)


def spans(n):
    offsets = np.cumsum(n,dtype='i')
    indices = np.repeat(np.arange(len(n),dtype='i'),n)
    return indices,np.arange(offsets[-1],dtype='i')-(offsets-n)[indices]


def relief(mesh,points):
    # Measure recessed folds and muscle ridges over several rings of the sculpt.
    a,b = read(mesh.edges,'vertices',2,'i').T
    ends = np.concatenate((a,b))
    starts = np.concatenate((b,a))
    n = np.bincount(ends).clip(min=1)
    wide = points.copy()
    for _ in range(24):
        for x in wide.T:
            x[:] = .32*x+.68*np.bincount(ends,x[starts])/n
    return np.tanh(dot(wide-points,read(mesh.vertices,'normal'))/.0032)


def raster(uv,tri):
    # Barycentric coverage of the game mesh. Only allocate bounding boxes
    # in batches so the large triangles on the flanks fit in memory.
    owner = np.full(COUNT,-1,'i')
    pos = np.zeros((COUNT,3),'f')
    for i in range(0,len(uv),192):
        block = uv[i:i+192]
        lo = np.ceil(block.min(1)).astype('i')
        w,h = np.maximum(0,np.floor(block.max(1)).astype('i')-lo+1).T
        row,k = spans(w*h)
        x = lo[row,0]+k%w[row]
        y = lo[row,1]+k//w[row]
        a = block[:,0]
        u,v = (block[:,1]-a).T
        s,t = (block[:,2]-a).T
        inv = 1/(u*t-s*v)
        dx,dy = x.astype('f')-a[row,0],y.astype('f')-a[row,1]
        f = (dx*t[row]-dy*s[row])*inv[row]
        g = (dy*u[row]-dx*v[row])*inv[row]
        ok = (f>=0)&(g>=0)&(f+g<=1)
        pix = (x+y*SIZE)[ok]
        face = row[ok]+i
        owner[pix] = face
        bary = np.stack([1-f[ok]-g[ok],f[ok],g[ok]],axis=1)
        pos[pix] = np.einsum('ij,ijk->ik',bary,tri[face])
    log('Surface coverage',np.count_nonzero(owner>=0))
    return owner,pos


def jacobian(points,uv):
    # Inverse tangent basis, in texels per metre. It follows the turns in
    # the comb around the jaw, flank whorl, ears and fetlocks.
    a,d = points[:,1]-points[:,0],points[:,2]-points[:,0]
    n = np.cross(a,d)
    n /= np.maximum(dot(n,n)[:,None],1.e-24)
    return ((uv[:,1]-uv[:,0])[:,:,None]*np.cross(d,n)[:,None,:]+
            (uv[:,2]-uv[:,0])[:,:,None]*np.cross(n,a)[:,None,:])


def brush(hair,acc,owner,xyz,basis,tree,tri,uv):
    strand = read(hair.position_data).reshape(-1,3,3)
    # The original UV stamp belongs to the sculpt. Reproject the root
    # after simplification so each stroke follows the actual skinned face.
    roots = strand[:,0]
    hit = np.fromiter((tree.find_nearest(p)[2] for p in roots.tolist()),'i',len(roots))
    pigment = read(hair.attributes['Fibre'].data)
    radius = read(hair.attributes['radius'].data,'value',1).reshape(-1,3)[:,0]
    # Deposit each curved fibre on the underlying skin, tapering at the tip.
    # Reject samples that cross onto a different island in the packed UVs.
    for i in range(0,len(roots),20000):
        group = slice(i,i+20000)
        ids = hit[group]
        r = uv[ids,0]+np.einsum('ijk,ik->ij',basis[ids],roots[group]-tri[ids,0])
        p = strand[group]
        curve = np.einsum('ijk,ilk->ilj',basis[ids],p[:,1:]-p[:,0:1])
        lengths = np.linalg.norm(curve[:,1],axis=1)
        samples = np.clip(np.ceil(lengths*1.07),2,156).astype('i')
        row,j = spans(samples)
        t = (j.astype('f')+.5)/samples[row].astype('f')
        bend = 4*curve[:,0]-curve[:,1]
        coords = r[row]+t[:,None]*(bend[row]+t[:,None]*(curve[:,1]-bend)[row])
        density = np.clip(radius[group]*6200.,.36,1.55)*rng.uniform(.52,1.48,len(r)).astype('f')
        side = np.stack([-curve[:,1,1],curve[:,1,0]],axis=1)/np.maximum(lengths[:,None],.01)
        expected = p[row,0]+(p[:,2]-p[:,0])[row]*t[:,None]
        # Give every guide one shorter neighbour. It fans out a fraction
        # of a millimetre with its own pigment and tapers before the guard hair.
        for companion in (False,True):
            xy = coords
            weight = density[row]*(1-.81*t*t)
            ridge = rng.standard_normal(len(r)).astype('f')
            if companion:
                offset = rng.uniform(1.15,2.65,len(r)).astype('f')*np.sign(ridge)
                xy = coords+side[row]*(offset[row]*(.64+.82*t))[:,None]
                weight *= .86*smooth((.94-t)*5.)
            xx,yy = np.floor(xy).astype('i').T
            dx,dy = (xy-np.floor(xy)).T
            tint = pigment[group][row]*(.77+.37*t+.115*ridge[row])[:,None]
            values = np.column_stack((tint,ridge[row],np.ones(len(row),'f')))
            for step,alpha in ((0,(1-dx)*(1-dy)),(1,dx*(1-dy)),(SIZE,dy*(1-dx)),(SIZE+1,dy*dx)):
                pix = np.clip(xx+SIZE*yy+step,0,COUNT-1)
                err = xyz[pix]-expected
                ok = (owner[pix]>=0)&(dot(err,err)<.00081)
                np.add.at(acc,pix[ok],values[ok]*(weight*alpha)[ok,None])
    log(hair.name,len(roots))


def splash(obj,tri,uv,basis,xyz,owner,tree):
    # Each original clay clod has a six-point rim and two poles. Transfer
    # their measured footprint and material without adding the source faces.
    m = obj.data
    lumps = read(m.vertices,'co').reshape(-1,8,3)
    palette = np.array([mat.diffuse_color[:3] for mat in m.materials],'f')
    types = read(m.polygons,'material_index',1,'i').ravel()[::12]
    clay = np.zeros((COUNT,5),'f')
    for part,material in zip(lumps,types):
        center = part[:6].mean(0)
        point,_,face,dist = tree.find_nearest(center,.013)
        if face is None:
            continue
        pixels = uv[face,0]+(part[:6]-tri[face,0])@basis[face].T
        mid = pixels.mean(0)
        delta = pixels-mid
        covariance = delta.T@delta/3+np.eye(2)*.33
        scale = np.sqrt(np.diag(covariance))
        if max(scale)>56:
            continue
        left,top = np.maximum(0,np.floor(mid-1.4*scale)).astype(int)
        right,bottom = np.minimum(SIZE,np.ceil(mid+1.4*scale+1)).astype(int)
        y,x = np.mgrid[top:bottom,left:right]
        pix = (y*SIZE+x).ravel()
        rel = np.column_stack((x.ravel(),y.ravel()))-mid
        d = dot(rel@np.linalg.inv(covariance),rel)
        profile = smooth((1.18-d+rng.uniform(-.28,.28,len(d)))/.71)
        err = xyz[pix]-center
        select = (owner[pix]>=0)&(dot(err,err)<.00073)&(profile>clay[pix,3])
        px = pix[select]
        clay[px,:3] = palette[material]
        clay[px,3] = profile[select]
        clay[px,4] = [.37,.54,.71,.81][material]
    log('Clay coverage',np.count_nonzero(clay[:,3]))
    return clay

def grain(p,size):
    # World-scale variation in the rest pose. Both sides of a UV seam
    # see the same patches of dry dust and darker, matted hair.
    q = p*size
    cell = np.floor(q).astype('i')
    x,y,z = smooth(q-cell.astype('f')).T
    k = cell[:,0]*31+cell[:,1]*317+cell[:,2]*7399
    def plane(k):
        return ((1-y)*((1-x)*lattice[k&65535]+x*lattice[(k+31)&65535])+
                y*((1-x)*lattice[(k+317)&65535]+x*lattice[(k+348)&65535]))
    return (1-z)*plane(k)+z*plane(k+7399)


def colour_coat(pos,base,coat,silt):
    x,y,z = pos.T
    hollow = base[:,3]
    weight = coat[:,4]
    cover = 1-np.exp(-weight*1.16)
    fibre = coat[:,:3]/np.maximum(weight[:,None],1.e-5)
    nap = coat[:,3]/(.50+weight)
    # Keep the dark skin visible on the bare areas around eyes and lips.
    mask = cover[:,None]*.91
    rgb = base[:,:3]*(1-mask)+fibre*mask
    wear = grain(pos,22.)
    dust = grain(pos,96.)
    pores = grain(pos,376.)
    legs = smooth((.98-z)*2.4)
    muzzle = smooth((-x-1.23)*6.5)
    chest = np.exp(-((x+.62)/.25)**2-((z-1.1)/.29)**2)
    flank = np.exp(-((x-.64)/.23)**2-((z-1.11)/.25)**2)
    belly = np.exp(-((x-.04)/.60)**2)*smooth((1.20-z)*3.4)
    rub = smooth(.65*chest+.79*flank+belly+.71*legs+.21*muzzle)
    surface = .36*wear+.6*dust+.47*pores
    flecks = rub*smooth((surface-.14)*1.67)
    wet = smooth((.53-z)*2.6+.27*wear)
    soil = (.5+.5*dust)[:,None]*np.array([.079,.062,.042],'f')+[.083,.057,.031]
    soil = soil*(1-.88*wet[:,None])
    # Chestnut guard hairs over a cooler seal-brown undercoat. Preserve
    # the pale sock, blaze, dark skin and clay when grading the bay pigment.
    bay = smooth((rgb[:,0]-rgb[:,1]-.01)*13)*smooth((.18-rgb[:,2])*12)
    topline = smooth((z-1.24)*3.25)*smooth((x+.48)*3.8)
    points = smooth((.96-z)*2.6)+topline*.52
    density = .057*wear+.255*nap+.074*dust+.054*pores+.115*(cover-.61)
    rgb *= ((1+density-.28*hollow)*(1-.32*bay*points))[:,None]
    rgb *= np.array([.86,1.,1.05],'f')+bay[:,None]*np.array([-.245,-.072,.054],'f')
    rgb = rgb*(1-.76*flecks[:,None])+soil*(.76*flecks[:,None])
    stuck = silt[:,3]
    rgb = rgb*(1-stuck[:,None])+silt[:,:3]*stuck[:,None]*(1+.32*pores[:,None])
    rough = .54+.12*rub+.04*dust+.068*nap+.16*flecks-.18*wet+.061*muzzle+.042*hollow
    rough = rough*(1-stuck)+stuck*silt[:,4]
    # Signed height for the tangent normal. The derivative of pigment
    # would turn the blaze and other flat markings into hard ridges.
    height = .29*nap+.105*cover+.039*pores+.061*dust+.078*wear+.19*flecks+.76*stuck
    rgb = np.clip(rgb,0,1)
    srgb = np.where(rgb<.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)
    return np.rint(255*np.column_stack((srgb,np.clip(rough,.28,.91)))).astype('u1'),height


def pad(index):
    # Copy the nearest island colour out into the mip gutter. Do not mix
    # the white leg, dark lids or muzzle into their neighbours.
    owner = np.full(COUNT,-1,'i')
    owner[index] = index
    img = owner.reshape(SIZE,SIZE)
    for _ in range(28):
        for view in (img,img.T):
            a,c = view[1:],view[:-1]
            np.maximum(a,c,out=a,where=a<0)
            np.maximum(c,a,out=c,where=c<0)
    return owner


def finish(index,pos,base,coat,silt):
    log('Shading surface')
    rgba = np.tile(np.array([85,46,28,158],'u1'),(COUNT,1))
    h = np.zeros(COUNT,'f')
    for i in range(0,len(index),320000):
        selection = slice(i,i+320000)
        pix = index[selection]
        rgba[pix],h[pix] = colour_coat(pos[selection],base[selection],coat[selection],silt[selection])
    log('Padding')
    src = pad(index)
    edge = np.flatnonzero((src>=0)&(src!=np.arange(COUNT,dtype='i')))
    h[edge] = h[src[edge]]
    rgba[edge] = rgba[src[edge]]
    png('T_BayCoat',rgba)
    # Filter heights before differentiating. Fine pigment survives at 8K
    # while the 4K normal avoids sparkle when the shoulder turns in the sun.
    h = h.reshape(NORMAL_SIZE,2,NORMAL_SIZE,2).mean(axis=(1,3))
    dy,dx = np.gradient(h)
    slope = np.stack([-dx,-dy,np.full_like(dx,.74)],axis=2)
    slope /= np.linalg.norm(slope,axis=2,keepdims=True)
    png('T_BayNap',np.rint((1+slope)*127.5).astype('u1'),NORMAL_SIZE)


def charts(p,f,uv):
    # Preserve the original cuts and flatten the final triangles so the
    # long edges across the shoulder don't distort the direction of the hair.
    mesh = b.data.meshes.new('Bay | Hide charts')
    mesh.from_pydata(p.tolist(),[],f.tolist())
    mesh.uv_layers.new(name='Hair').uv.foreach_set('vector',uv.astype('f').ravel())
    mesh.update()
    obj = b.data.objects.new('Hide mapping',mesh)
    b.context.scene.collection.objects.link(obj)
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    b.context.view_layer.objects.active = obj
    b.ops.object.mode_set(mode='EDIT')
    b.ops.mesh.select_all(action='SELECT')
    b.ops.uv.select_all(action='SELECT')
    b.ops.uv.seams_from_islands()
    b.ops.uv.unwrap(method='ANGLE_BASED',margin_method='FRACTION',margin=.0029)
    b.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0029,shape_method='CONVEX')
    b.ops.object.mode_set(mode='OBJECT')
    out = np.empty((len(f),3,2),'f')
    mesh.uv_layers.active.uv.foreach_get('vector',out.ravel())
    b.data.objects.remove(obj,do_unlink=True)
    b.data.meshes.remove(mesh)
    return out


def reduced(obj,ratio):
    obj.hide_viewport = False
    for mod in obj.modifiers:
        mod.show_viewport = mod.type=='SMOOTH'
    if ratio<1:
        mod = obj.modifiers.new('Distance collapse','DECIMATE')
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
    return obj.evaluated_get(b.context.evaluated_depsgraph_get()).data


def transfer(mesh,points):
    # Preserve markings and fine folds on both sides of every UV cut.
    p = read(mesh.vertices,'co')
    f = read(mesh.loop_triangles,'vertices',3,'i')
    tri = p[f]
    source = read(mesh.color_attributes['Bay'].data,'color',4)[:,:3]
    colour = np.column_stack([source,relief(mesh,p)])
    tree = BVHTree.FromPolygons(p,f,all_triangles=True)
    basis = jacobian(tri,np.broadcast_to(np.array([[0,0],[1,0],[0,1]],'f'),(len(f),3,2)))
    result = np.empty((len(points),4),'f')
    for i in range(0,len(points),100000):
        group = points[i:i+100000]
        hit = np.fromiter((tree.find_nearest(x)[2] for x in group.tolist()),'i',len(group))
        u,v = np.einsum('ijk,ik->ij',basis[hit],group-tri[hit,0]).T
        weights = np.maximum(0.,np.column_stack([1-u-v,u,v]))
        weights /= weights.sum(1)[:,None]
        result[i:i+len(group)] = np.einsum('ij,ijk->ik',weights,colour[f[hit]])
    return result


HIDE_RATIO = .041
if __name__=='__main__' and '--hair-only' in sys.argv:
    hair_cards()
elif __name__=='__main__':
    lattice = np.random.default_rng(86134).uniform(-1,1,65536).astype('f')
    hair_cards()
    b.ops.wm.open_mainfile(filepath=str(ROOT/'docs/design/characters/ValeHorse-v9.blend'))
    b.ops.object.mode_set(mode='OBJECT')
    b.data.objects['Horse | Rig'].data.pose_position = 'REST'
    body = b.data.objects['Horse | Body']
    mesh = reduced(body,HIDE_RATIO)
    vertices = read(mesh.vertices,'co')
    faces = read(mesh.loop_triangles,'vertices',3,'i')
    loops = read(mesh.loop_triangles,'loops',3,'i')
    original = read(mesh.uv_layers.active.uv,width=2)[loops]
    coords = charts(vertices,faces,original)
    a,d = coords[:,1]-coords[:,0],coords[:,2]-coords[:,0]
    det = a[:,0]*d[:,1]-d[:,0]*a[:,1]
    assert np.all(det>0) and coords.min()>1/SIZE and coords.max()<1-1/SIZE
    log('Unwrapped',len(faces),'triangles, coverage',float(det.sum()/2))
    uv = coords*SIZE-.5
    tri = vertices[faces]
    owner,xyz = raster(uv,tri)
    surface = np.flatnonzero(owner>=0)
    assert abs(len(surface)/COUNT-det.sum()/2)<.0001, 'overlapping UVs'
    basis = jacobian(tri,uv)
    tree = BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    acc = np.zeros((COUNT,5),'f')
    for obj in b.context.scene.objects:
        if obj.name.startswith('Coat |'):
            brush(obj.data,acc,owner,xyz,basis,tree,tri,uv)
    clay = splash(b.data.objects['Road | Splashed clay'],tri,uv,basis,xyz,owner,tree)
    skin = transfer(body.data,xyz[surface])
    finish(surface,xyz[surface],skin,acc[surface],clay[surface])
    np.savez(OUT/'ValeHorse.uv.npz',points=vertices,faces=faces,uv=coords)
