"""Paint the two faces of the headsman's court prop into a linear RGBA atlas.

Each square uses the same drawing coordinates as ValeHeadsman, upper left
(-.12, .54), lower right (.38, 1.14). Front is at left. No colour transform.
Channels are iron oxidation, dried stain, scuff highlights and microrelief.
A half-grey relief value is neutral. Pits run darker, raised scale lighter.
"""
from pathlib import Path
import struct
import zlib

import numpy as np


N=1024
DX,DZ=.5/N,.6/N


def _curve(a,b,t):
    k=np.clip((t-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)


def _cloud(rng,x,z,size,stretch=1.):
    """Uneven, non-repeating grain in a pair of local coordinates."""
    u=x/size
    v=z/(size*stretch)
    u=u-u.min()
    v=v-v.min()
    lattice=rng.uniform(-1.,1.,(int(v.max())+2,int(u.max())+2)).astype(np.float32)
    i=u.astype(np.int32)
    j=v.astype(np.int32)
    a=_curve(0.,1.,u-i.astype(np.float32))
    b=_curve(0.,1.,v-j.astype(np.float32))
    return ((1.-b)*((1.-a)*lattice[j,i]+a*lattice[j,i+1])+
            b*((1.-a)*lattice[j+1,i]+a*lattice[j+1,i+1]))


def _wash(x,z,cx,cz,width,depth,angle):
    u=x-cx
    v=z-cz
    c,s=np.cos(angle),np.sin(angle)
    r=((u*c+v*s)/width)**2+((v*c-u*s)/depth)**2
    return np.exp(-r)


def _dab(m,x,z,r,h,angle,opacity,bend=0.):
    """Composite an irregular tapered chip or brush fibre in a small patch."""
    c,s=np.cos(angle),np.sin(angle)
    span_u=abs(c)*r+abs(s)*(h+abs(bend))
    span_v=abs(s)*r+abs(c)*(h+abs(bend))
    i=max(0,int((x-span_u+.12)/DX))
    j=max(0,int((z-span_v-.54)/DZ))
    k=min(N,int((x+span_u+.12)/DX)+1)
    l=min(N,int((z+span_v-.54)/DZ)+1)
    if k<=i or l<=j:return
    du=(np.arange(i,k,dtype=np.float32)+.5)*DX-.12-x
    dv=(np.arange(j,l,dtype=np.float32)[:,None]+.5)*DZ+.54-z
    t=(du*c+dv*s)/r
    d=(dv*c-du*s+bend*(1.-t*t))/h
    a=1.-_curve(.39,1.,d*d+t*t)
    np.maximum(m[j:l,i:k],a*opacity,out=m[j:l,i:k])


def _watermark(rng,x,z,origin,length,width):
    """A broken run of residue with a fork, a drying edge and a heavier foot."""
    u=x-origin[0]
    v=z-origin[1]
    along=.787*v-.617*u
    cross=.787*u+.617*v
    t=np.clip(along/length,0.,1.)
    knots=np.linspace(0.,1.,10)
    drift=np.cumsum(rng.normal(0.,width*.46,len(knots)))
    route=np.interp(t,knots,drift).astype(np.float32)
    w=width*((1.-.84*t)+.64*_curve(.88,.995,t))
    side=(cross-route)/w
    d=side*side+(np.minimum(0.,along)*.38/width)**2+(np.maximum(0.,along-length)/width)**2
    return (1.-_curve(.14,1.67,d))*(1.-.23*t+.29*t**6)


def _stain(rng,x,z,front,scale,pore,grain):
    # Hand-placed islands of residue on the two silver faces. The larger
    # swaths overlap at the downward corner. The opposing sides differ in age.
    if front:
        patches=((.296,1.032,.059,.075,.29,1.27),(.326,.947,.022,.074,.22,.84),
                 (.279,.933,.032,.067,-.16,.73),(.242,.928,.027,.066,-.63,.61),
                 (.266,.856,.034,.049,-.16,.52),(.322,.745,.03,.061,-.09,.92),
                 (.312,.68,.017,.049,-.13,.63),(.231,.771,.059,.027,-.28,.43),
                 (.173,.839,.047,.028,-.68,.38))
        sources=((.282,.783,.119,.0031),(.305,.807,.083,.0014),(.213,.778,.107,.0042),
                 (.235,.795,.088,.0018),(.298,.832,.164,.0045),(.247,.881,.095,.0024),
                 (.275,.919,.123,.0039),(.295,.976,.087,.0047),(.191,.839,.075,.0013))
    else:
        patches=((.279,1.027,.046,.079,-.26,1.12),(.311,1.006,.037,.084,.11,.77),
                 (.284,.959,.021,.063,-.22,.84),(.212,.887,.056,.039,-.61,.63),
                 (.313,.867,.032,.046,.47,.76),(.298,.787,.021,.059,.11,.62),
                 (.283,.656,.027,.058,-.54,.76),(.268,.703,.038,.049,-.79,.60),
                 (.211,.737,.026,.082,.78,.57))
        sources=((.267,.718,.139,.0035),(.292,.689,.137,.0026),(.236,.731,.062,.0021),
                 (.25,.754,.09,.0054),(.286,.837,.145,.0025),(.32,.837,.121,.0057),
                 (.224,.885,.117,.0031),(.262,.975,.076,.0037))
    over=_cloud(rng,x,z,.045)
    skin=_cloud(rng,x,z,.017)
    v=.787*z-.617*x
    u=.787*x+.617*z
    track=_cloud(rng,u+.0014*skin,v,.00168,19.)
    # Silt collects at the boundaries of old washes, with interrupted dry
    # brush marks over the top and fine eroded pinholes in the denser areas.
    a=x+.017*skin+.007*scale+.002*pore
    b=z+.021*over-.008*scale-.002*pore
    layer=np.zeros_like(x)
    for cx,cz,w,h,t,value in patches:
        layer+=value*.865*_wash(a,b,cx,cz,w,h,t)
    weather=.218*over+.154*skin+.137*scale+.091*pore+.041*grain
    depth=layer+weather+.16*track
    coat=_curve(.369,.69,depth)*_curve(.047,.24,layer)
    coat*=.9+.071*scale+.062*skin
    ring=_curve(.23,.42,depth)*(1.-_curve(.424,.59,depth))*_curve(.056,.275,layer)
    coat=np.maximum(coat,.79*ring)
    for cx,cz,length,width in sources:
        path=_watermark(rng,x+.00061*pore,z,(cx,cz),length,width)
        coat=np.maximum(coat,path*rng.uniform(.73,1.)*(.97+.21*pore+.13*track))
    drops=np.zeros_like(coat)
    for cx,cz,w,h,t,_ in patches:
        for _ in range(rng.integers(14,43)):
            r=.00049+.0043*rng.random()**3
            px=cx+rng.normal(-.028,w*1.17)
            pz=cz+rng.normal(.009,h*.66)
            _dab(drops,px,pz,r*rng.uniform(1.,2.4),r,rng.normal(-.89,.21),rng.uniform(.47,1.))
    coat=np.maximum(coat,drops)
    # Thin bare glints break through the residue at the outside of the curve.
    edge=x-(.326-.042*((z-.837)/.237)**2)
    coat*=1.-.74*_curve(-.007,.0004,edge+.0024*pore+.0041*scale+.004*over)
    clean=_curve(.82,1.28,.81*track+scale*.52+pore*.66+grain*.27)
    return np.clip(coat*(1.-.88*clean),0.,1.)


def _tile(front):
    rng=np.random.default_rng(8737 if front else 5207)
    j,i=np.indices((N,N),dtype=np.float32)
    x=(i+.5)*DX-.12
    z=(j+.5)*DZ+.54
    grain=rng.standard_normal(x.shape,dtype=np.float32)
    broad=_cloud(rng,x,z,.063)
    strata=_cloud(rng,x+.007*broad,z,.021)
    scale=_cloud(rng,x+.002*strata,z,.0057)
    pore=_cloud(rng,x,z,.00137)
    hammer=_cloud(rng,.945*x-.327*z,.327*x+.945*z,.0009,6.4)
    # The recessed lozenge and the old rivets retain oxide. On the exposed
    # silver face it survives as smaller islands and grain in the low spots.
    rim=.326-.042*((z-.837)/.237)**2
    exposed=_curve(rim-.094,rim-.029,x+.009*strata+.003*scale)
    edge=_curve(rim-.009,rim+.004,x+.002*scale)
    recess=np.exp(-16.*abs(abs(x-.114)/.055+abs(z-.815)/.045-1.))
    for cx in (-.047,-.012,.018):
        recess+=_wash(x,z,cx,.811,.017,.014,.0)
    age=.45*broad+.35*strata+.28*scale+.217*pore+.069*grain
    pits=_curve(.61,1.19,.34*strata-.83*pore+.44*scale+.22*grain)
    oxide=_curve(-.35,.59,age+.257*recess+.06-.335*exposed)
    oxide=.81*oxide+.071*recess+.4*pits
    stain=_stain(rng,x,z,front,scale,pore,grain)
    strokes=np.zeros_like(x)
    # Brushed arcs with widths below one millimetre, bright chips, displaced
    # clusters of parallel score marks and worn-over isolated scratches.
    for _ in range(184):
        cx=rng.uniform(-.066,.337)
        cz=rng.uniform(.58,1.103)
        angle=rng.uniform(-1.57,1.57)
        span=.002+rng.random()**2*.038
        count=rng.integers(1,8)
        for j in range(count):
            offset=rng.normal(0.,.0022)
            _dab(strokes,cx-offset*np.sin(angle)+rng.normal(0.,.003),
                 cz+offset*np.cos(angle),span*rng.uniform(.61,1.32),
                 rng.uniform(.00026,.00093),rng.normal(angle,.038),
                 rng.uniform(.37,1.),rng.normal(.0,.00054))
    for _ in range(380):
        cz=rng.uniform(.593,1.084)
        cx=.326-.042*((cz-.837)/.237)**2-rng.exponential(.017)
        _dab(strokes,cx,cz,rng.uniform(.00087,.0093),rng.uniform(.00025,.00072),
             rng.normal(.16,.29),rng.uniform(.38,1.))
    scuff=np.maximum(strokes*(.72+.25*pore+.14*grain),_curve(.68,1.32,hammer+.36*pore)*.33)
    scuff+=edge*(.16+.13*scale+.087*grain)
    relief=.52+.061*grain+.085*hammer+.075*pore+.063*scale+.058*oxide-.63*pits
    masks=np.stack((oxide,stain,scuff,relief),axis=-1)
    return np.rint(np.clip(masks,0.,1.)*255.).astype(np.uint8)


def _chunk(tag,body):
    return struct.pack(">I",len(body))+tag+body+struct.pack(">I",zlib.crc32(tag+body))


def bake(out):
    """Write CourtPatina.png under the passed workshop output directory."""
    path=Path(out)
    if path.name!="CourtPatina.png":
        path=path/"CourtPatina.png"
    path.parent.mkdir(parents=True,exist_ok=True)
    data=np.concatenate((_tile(True),_tile(False)),axis=1)
    rows=b"".join(b"\0"+row.tobytes() for row in data)
    header=struct.pack(">IIBBBBB",2*N,N,8,6,0,0,0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+_chunk(b"IHDR",header)+
                     _chunk(b"IDAT",zlib.compress(rows,5))+_chunk(b"IEND",b""))
    return path
