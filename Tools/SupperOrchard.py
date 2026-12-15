"""Orchard fruit on wheel-thrown slipware. Dimensions below in millimetres."""
from math import cos, sin, pi, tau
from mathutils import Euler, Vector


def skin(path):
    """Bake a periodic peel atlas. R is blush, G pores, B wax roughness."""
    import numpy as np
    import bpy
    h,w=512,1024
    rng=np.random.default_rng(214)
    v,u=np.mgrid[0:h,0:w].astype(np.float32)
    u/=w
    v/=h
    def noise(x,y,warp=0.):
        table=rng.normal(0,1,(y,x)).astype(np.float32)
        i,j=(u+warp)*x,v*y
        a,b=np.floor(i).astype(int),np.floor(j).astype(int)
        s,t=i-a,j-b
        s,t=s*s*(3-2*s),t*t*(3-2*t)
        return ((1-s)*table[b%y,a%x]+s*table[b%y,(a+1)%x])*(1-t)+(
            (1-s)*table[(b+1)%y,a%x]+s*table[(b+1)%y,(a+1)%x])*t
    pixels=np.zeros((h,w,4),np.float32)
    pixels[:,:,3]=1.
    crisp=noise(260,140)
    warp=noise(13,9)*.003+noise(36,27)*.0014+crisp*.00048
    pixels[:,:,0]=.46+.12*noise(7,4)+.085*noise(34,12,warp)+.096*noise(92,5,warp)+.064*noise(202,10,warp)+.04*crisp
    pixels[:,:,2]=.49+.114*noise(55,32)+.119*crisp+.10*rng.normal(size=(h,w))
    # Dots vary in size and opacity and thin out toward the poles.
    y,x=np.mgrid[-3:4,-3:4]
    for i,j,r in zip(rng.integers(4,w-4,2850),rng.normal(h*.53,h*.178,2850).astype(int),rng.uniform(.4,2.,2850)):
        if j<4 or j>=h-4: continue
        dot=np.exp(-(x*x+y*y)/(r*r))*rng.uniform(.35,1.0)
        pixels[j-3:j+4,i-3:i+4,1]+=dot
    img=bpy.data.images.new('OrchardSkin',width=w,height=h,alpha=False)
    img.pixels.foreach_set(np.clip(pixels,0.,1.).ravel())
    img.filepath_raw=str(path)
    img.file_format='PNG'
    img.save()
    bpy.data.images.remove(img)


def _material(code, seed=128):
    return f"{code}_{seed}_255_255"


def _dish(m):
    # Underside, unglazed foot, rolled lip, beaded rim and level well.
    profile = [(66,5), (69,4), (71,.5), (73,0), (78,0), (80,1), (81,6),
               (96,9), (107,14), (121,23), (135,29), (138,31), (139,34),
               (138,36), (136,37), (134,36.7), (133,35.7), (132,35.6),
               (131,36.2), (129,36), (121,33), (112,28), (105,22),
               (103,21.5), (101,19), (97,17), (91,16)]
    # Support the soft occlusion on the well with concentric rings.
    profile.extend((r,16) for r in range(85,2,-6))
    first, n = len(m.p), 72
    for j, (r, z) in enumerate(profile):
        for i in range(n):
            a = i*tau/n
            d = r * (1 + .004*sin(3*a) + .002*cos(7*a))
            x, y = d*cos(a), d*sin(a)
            rise = max(0., (r-91)/48)*(.67*cos(2*a)+.34*sin(5*a)+.17*cos(9*a))
            m.uv[len(m.p)] = x*.001, y*.001
            m.p.append(((260+x)*.001, (y-10)*.001, (774+z+rise)*.001))
            if j:
                k, l = first+(j-1)*n+i, first+(j-1)*n+(i+1)%n
                mat = 67 if j <= 6 else 66 if j in (15,16,18,23) else 65
                m.face((k,l,l+n,k+n), _material(mat))
    m.face(reversed(range(first,first+n)), _material(67))
    m.face(range(len(m.p)-n,len(m.p)), _material(65))


def _leaf(m, start):
    # The midrib creases the blade. Its two edges curl in opposite directions.
    rib, steps = [], 22
    for i in range(steps+1):
        t = i/steps
        p = start + Vector((21*t+4*sin(pi*t), 57*t, 7*sin(pi*t)-16*t*t))
        rib.append(p*.001)
        w = .33+13*sin(pi*t)**.86*(1.16-.37*t)
        for j in range(-3,4):
            s = j/3
            a = s*w*(1+.045*cos(3*i+s))
            h = a*(.28+.35*sin(4*t))+.20*abs(a)+s*s*sin(5*pi*t)
            k = len(m.p)
            m.uv[k] = t, s
            m.p.append(tuple((p+Vector((-a,.36*a,h)))*.001))
            if j > -3 and i:
                m.face((k-8,k-1,k,k-7), _material(63))
    m.tube(rib, [.00066-.00055*i/steps for i in range(steps+1)], _material(64), 6)


def _apple(m, x, y, radius, tall, tilt, code, seed=128, leaf=False):
    # Radius and height in units of the equatorial radius. Subdivide the
    # meridian, keeping both the blossom recess and the deep stem well.
    arc = [(.026,-.69),(.11,-.782),(.23,-.87),(.38,-.88),(.54,-.82),
           (.72,-.661),(.87,-.416),(.973,-.13),(1,.125),(.968,.39),
           (.873,.613),(.715,.805),(.533,.90),(.392,.913),(.26,.857),
           (.159,.775),(.085,.704),(.026,.682)]
    curve = [Vector(p) for p in [arc[0],*arc,arc[-1],arc[-1]]]
    rot = Euler(tilt).to_matrix()
    n, rings, phase = 48, [], tilt[2]
    for j in range(2*len(arc)-1):
        a,b,c,d = curve[j//2:j//2+4]
        r,z = b if j%2==0 else (9*(b+c)-a-d)/16
        ring = []
        for i in range(n):
            angle = tau*i/n + pi
            lobe = cos(5*angle+.6*z+phase)
            crown = z*z*min(1., 3*r)
            width = r*(1+.016*sin(2*angle)+.01*cos(3*angle+z)+(.008+.029*crown)*lobe)
            h = z*tall+.036*crown*lobe*z+.016*r*sin(angle+.43)
            ring.append(rot @ Vector((width*cos(angle), width*sin(angle), h))*radius)
        rings.append(ring)
    # Set down the lowest lobe after tilting the fruit.
    center = Vector((x,y,789.85-min(p.z for ring in rings for p in ring)))
    first = len(m.p)
    m.loft([[tuple((p+center)*.001) for p in ring] for ring in rings], _material(code,seed))
    for j in range(len(rings)):
        for i in range(n):
            m.uv[first+j*n+i] = i/n, j/(len(rings)-1)
    def local(a,b,c):
        return center + rot @ Vector((a,b,c+.68*tall*radius))
    stem = [local(-.012*t*t,.25*t,t) for t in (-2,2,9,15,21,24)]
    m.tube([p*.001 for p in stem], [.0024,.002,.0016,.0014,.0016,.0014], _material(62), 10)
    if leaf:
        _leaf(m,stem[-2])


def orchard(m):
    _dish(m)
    _apple(m,276, 43,42.5,1.01,(-.16,.12,.45),60,leaf=True)
    _apple(m,299,-42,39.0,.94,(.22,-.22,-.9),61)
    _apple(m,214,-16,42.5,1.08,(.08,.27,1.6),60,190)
