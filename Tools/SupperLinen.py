"""Settle and hem the inn's wool tablecloth once, in Blender, in metres."""
import numpy as np


def twill(path):
    """Bake a repeat of two-over-two wool, with individually dyed yarns."""
    import bpy
    n=1024
    rng=np.random.default_rng(785)
    # Carmine, woad, natural flax, ochre, and a very dark indigo ground.
    dyes=np.array([[118,27,31],[24,36,53],[182,157,111],[164,100,38],
                   [16,16,23],[73,18,31],[128,106,86]],np.float32)/255.
    half=np.repeat([0,5,0,4,2,4,0,5,4,1,4,1,3,1,4,5,0,4,6,4,0],
                   [19,3,6,2,2,2,8,3,4,9,3,8,2,8,4,6,10,2,3,2,22])
    yarn=np.concatenate((half,half[::-1]))
    assert len(yarn)==256
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/4.
    def thread(a,b):
        coord=a+.079*np.sin(.64*b+np.sin(.23*a))+.031*rng.normal(size=a.shape)
        strand=np.floor(coord).astype(int)%256
        light=.66+.34*np.sin(np.pi*(coord%1.))**.48
        return strand,dyes[yarn[strand]]*(light*rng.normal(1.,.063,256)[strand])[...,None]
    i,warp=thread(x,y)
    j,weft=thread(y,x)
    blend=np.where((i-j)%4<2,.92,.08)[...,None]
    pixels=np.ones((n,n,4),np.float32)
    rgb=(warp*blend+weft*(1.-blend))*rng.normal(1.,.08,(n,n,1))
    pixels[:,:,:3]=np.clip(rgb,.005,1.)
    img=bpy.data.images.new('WyndTwill',width=n,height=n,alpha=False)
    img.pixels.foreach_set(pixels.ravel())
    img.filepath_raw=str(path)
    img.file_format='PNG'
    img.save()
    bpy.data.images.remove(img)


def _settle(uv):
    # The centre is pinned under the crockery. Roll the warp over the rounded
    # wooden lip, letting the unpinned corners gather as the skirt falls.
    u,v=uv.transpose(2,0,1)
    c,s=np.cos(.18),np.sin(.18)
    x,y=c*u-s*v+.009, s*u+c*v+.003
    d=np.hypot(x,y)
    a=np.arctan2(y,x)
    over=np.maximum(d-.403,0.)
    bend=np.minimum(over/.050,np.pi/2)
    r=np.minimum(d,.403)+.050*np.sin(bend)
    z=.774-.050*(1.-np.cos(bend))
    skirt=np.maximum(over-.050*np.pi/2,0.)
    # Break symmetry before relaxing the warp, weft and bias constraints.
    r+=skirt*(.22+.19*np.sin(12*a+.7*np.cos(3*a))+.12*np.cos(17*a-4*skirt))
    p=np.stack([r*np.cos(a),r*np.sin(a),z-skirt*.91],axis=-1)
    fixed=d<.449
    anchor=p[fixed].copy()
    step=v[0,1]-v[0,0]
    springs=[(np.s_[:-1,:],np.s_[1:,:],step,.256),
             (np.s_[:,:-1],np.s_[:,1:],step,.256),
             (np.s_[:-1,:-1],np.s_[1:,1:],step*2**.5,.102),
             (np.s_[:-1,1:],np.s_[1:,:-1],step*2**.5,.102)]
    last=p.copy()
    for _ in range(120):
        velocity=(p-last)*.88
        last[:]=p
        p+=velocity
        p[:,:,2]-=.00027
        for _ in range(5):
            p[fixed]=anchor
            delta=np.zeros_like(p)
            for l,h,rest,gain in springs:
                q=p[h]-p[l]
                q*=((1.-rest/np.sqrt(np.einsum('ijk,ijk->ij',q,q)))*gain)[:,:,None]
                delta[l]+=q
                delta[h]-=q
            # Curvature energy on threads, with free boundaries at the hem.
            for line,force in ((p,delta),(p.swapaxes(0,1),delta.swapaxes(0,1))):
                curl=.011*(line[:-2]+line[2:]-2.*line[1:-1])
                force[:-2]-=curl
                force[2:]-=curl
                force[1:-1]+=2.*curl
            p+=delta
            # Sweep the cloth back out of the bevel's rounded collision shell.
            rho=np.hypot(p[:,:,0],p[:,:,1])
            h=np.clip(p[:,:,2]-.720,0.,.05)
            minimum=.401+np.sqrt(.05**2-h*h)
            minimum[(p[:,:,2]<.680)|fixed]=0.
            p[:,:,:2]*=np.maximum(1.,minimum/rho)[:,:,None]
    p[fixed]=anchor
    return p


def _refine(p):
    # Cubic B-spline subdivision preserves the selvage and softens creases.
    for _ in range(2):
        out=np.empty((2*len(p)-1,*p.shape[1:]))
        out[0]=p[0]
        out[-1]=p[-1]
        out[1::2]=(p[:-1]+p[1:])*.5
        out[2:-1:2]=(p[:-2]+6*p[1:-1]+p[2:])*.125
        p=out.swapaxes(0,1)
    return p


def linen(m):
    line=np.linspace(-.62,.62,45)
    pattern=np.stack(np.meshgrid(line,line,indexing='ij'),axis=-1)
    fabric=_refine(_settle(pattern))
    uv=_refine(pattern)
    n=len(fabric)
    normal=np.cross(*np.gradient(fabric,axis=(0,1)))
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    # An ironed square still holds tiny creases. Settle the cloth flat where
    # the plate, candlestick and tankards rest.
    u,v=uv.transpose(2,0,1)
    r=np.hypot(u,v)
    crease=np.sin(61*u+1.7*np.sin(19*v))+.46*np.cos(84*v-2.4*np.cos(9*u))
    drape=.00085*crease*np.clip((r-.34)/.12,0.,1.)
    fabric+=normal*drape[:,:,None]
    first=len(m.p)
    for point,coord in zip(fabric.reshape(-1,3),uv.reshape(-1,2)):
        m.uv[len(m.p)]=tuple(coord)
        m.p.append(tuple(point))
    for i in range(n-1):
        for j in range(n-1):
            k=first+i*n+j
            hem=min(i,j,n-i-2,n-j-2)==0
            m.face((k,k+n,k+n+1,k+1),'41_128_255_255' if hem else '40_128_255_255')
    # Round off the folded edge with a two-millimetre return on the underside.
    grid=np.arange(n*n).reshape(n,n)
    rim=np.concatenate((grid[:-1,0],grid[-1,:-1],grid[:0:-1,-1],grid[0,:0:-1]))
    border=fabric.reshape(-1,3)[rim]
    up=normal.reshape(-1,3)[rim]
    out=np.cross(np.roll(border,-1,axis=0)-np.roll(border,1,axis=0),up)
    out/=np.linalg.norm(out,axis=1,keepdims=True)
    prev=rim+first
    for turn,points in enumerate((border+.001*(out-up),border-.002*up),1):
        loop=np.arange(len(rim))+len(m.p)
        for i,point in enumerate(points):
            m.uv[len(m.p)]=tuple(t*(1.+.0022*turn) for t in m.uv[first+rim[i]])
            m.p.append(tuple(point))
        for j in range(len(rim)):
            m.face((prev[j],prev[j-1],loop[j-1],loop[j]),'41_128_255_255')
        prev=loop
