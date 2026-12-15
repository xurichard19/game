"""The coronation train, repaired at the corners and splitting along the warp.
Vertices, the folded edge and all broken yarns share the same worn boundary.
"""
from collections import deque
from math import pi, sin, cos, exp
from random import Random

import numpy as np
import bpy


def _cut(nx,ny):
    # Time softens the corners. Longer tears follow the vertical fibres,
    # interrupted here and there by a short run along the weft.
    j,i=np.mgrid[:ny,:nx]
    u,v=(i+.5)/nx,(j+.5)/ny
    rng=np.random.default_rng(754521)
    rough=rng.standard_normal(u.shape)
    A=u+.0031*np.sin(v*115+u*54)+.0021*np.sin(v*233+21*u)+.0017*rough
    B=v+.0046*np.cos(80*u+19*v)+.0063*np.sin(23*u+7*v)+.0027*rough
    bottom=.008+.036*(np.cos(7*u+1)+1)+.023*np.cos(51*u)+.03*np.sin(23*u)
    bottom+=.008*np.sin(97*u)+.01*np.sin(151*u+1.7)
    bottom+=.023*rng.random(nx)**4
    # Bias both corners of the train. Keep several complete tongues.
    bottom+=.13*np.exp(-((u-.81)/.089)**2)
    keep=B>np.maximum(.006,bottom)
    for x,stop,w,lean in ((.033,.38,.023,.008),(.084,.526,.018,-.038),(.128,.164,.011,.007),
                 (.204,.396,.038,.018),(.235,.283,.012,-.024),(.276,.537,.016,-.015),
                 (.325,.685,.022,.028),(.363,.261,.008,-.012),(.407,.182,.017,-.004),
                 (.445,.317,.027,-.021),(.531,.437,.047,.019),(.58,.17,.012,.009),
                 (.615,.359,.016,-.017),(.673,.482,.028,.036),(.734,.326,.018,-.025),
                 (.814,.594,.044,-.047),(.881,.298,.007,.016),(.922,.713,.029,.021),
                 (.968,.528,.023,-.076)):
        t=np.clip(B/stop,0,1)
        edge=x+lean*(1-t)**1.4+.003*np.sin(17*t+x*81)
        span=w*(1.-t)**.582*(1.+.27*np.cos(12*t+x*37))+.0019
        keep&=~((B<stop)&(np.abs(A-edge)<span))
    # Gouged sides with several torn-out outer bands.
    for side,y,reach,w,rise in ((-1,.214,.068,.076,.011),(-1,.427,.058,.033,.042),
            (-1,.641,.15,.014,-.032),(-1,.771,.088,.059,.017),(-1,.877,.045,.012,.039),
            (1,.183,.081,.064,.041),(1,.372,.155,.031,-.061),
            (1,.61,.062,.022,-.008),(1,.796,.131,.012,.021),(1,.833,.046,.024,-.012)):
        t=np.clip((A if side<0 else 1-A)/reach,0,1)
        keep&=~((t<1)&(np.abs(B-y-t*rise)<w*(1-t)**.77))
    for x,y,w,h,bias in ((.049,.307,.019,.036,.04),(.177,.419,.017,.043,-.265),
             (.142,.49,.011,.016,.12),(.251,.602,.036,.076,.14),
             (.229,.698,.011,.022,-.19),(.261,.531,.016,.021,.02),
             (.098,.847,.02,.009,.24),(.392,.426,.021,.019,-.31),
             (.444,.334,.012,.052,.041),(.519,.501,.013,.032,-.08),
             (.644,.428,.02,.029,.19),(.663,.519,.013,.042,-.54),
             (.733,.685,.04,.073,-.18),(.768,.558,.01,.025,-.17),(.805,.492,.027,.045,.24),
             (.865,.422,.02,.098,-.054),(.858,.742,.013,.023,.21),
             (.932,.668,.022,.029,.06),(.868,.193,.007,.04,-.5)):
        ax=A-x-(B-y)*bias
        ay=B-y
        keep&=((ax/w)**2+(ay/h)**2>1+.29*np.sin(A*124+B*88)+.09*np.cos(u*291+3*v))
    # Remove diagonal contacts that would make the turned edge nonmanifold.
    for _ in range(8):
        nw,ne=keep[:-1,:-1],keep[:-1,1:]
        sw,se=keep[1:,:-1],keep[1:,1:]
        odd=(nw==se)&(ne==sw)&(nw!=ne)
        if not odd.any():break
        nw[odd]=ne[odd]=False
    # Any strip of wool still present must hang from the yoke.
    live=np.zeros_like(keep)
    q=deque([(ny-1,nx//2)])
    while q:
        r,c=q.pop()
        if not (0<=r<ny and 0<=c<nx and keep[r,c] and not live[r,c]):continue
        live[r,c]=True
        q.extend(((r-1,c),(r+1,c),(r,c+1),(r,c-1)))
    return live


def train(a):
    nx,ny=258,278
    cloth=_cut(nx,ny)
    rng=Random(3218)
    def drape(u,v):
        f=2*u-1
        drop=1-v
        phase=2*pi*(u*7+.142*v+.083*sin(5*v+21*u))
        wave=.036*cos(phase)+.012*sin(2*phase+.68)+.006*cos(3*phase+.42)
        tail=.114+.069*f*f+.014*sin(15*u)+.017*cos(33*u)
        width=.223+.229*drop**1.16+.026*sin(pi*drop)
        x=width*f-.092*drop**1.75+.014*drop*sin(12*v+9*f)
        x+=drop**2*(.012*sin(21*u+13*v)+.005*sin(53*u-7*v))
        z=1.612*v+tail*drop+.011*f*v
        free=min(1,max(0,(1.55-z)/.158))
        free=free*free*(3-2*free)
        y=.094+.27*drop**.64+free*(.034+.064*sin(3*f)*drop)
        centre=exp(-(f/.52)**4)
        y+=wave*(.23+.46*free+.38*drop)*(1-.57*centre*v)+.031*sin(9*v+8*f)*drop
        y+=.054*centre*(1-free)
        y-=.091*abs(f)**2+.032*(1-free)*(1-abs(f))
        y+=drop**1.8*(.015*cos(76*u+14*v)+.009*cos(94*u-22*v))
        return x,y,z

    j,i=np.nonzero(cloth)
    base=j*(nx+1)+i
    indices=base[:,None]+np.array([nx+1,nx+2,1,0])
    old,order=np.unique(indices,return_inverse=True)
    order=order.reshape(-1,4)
    uv=np.stack(((old%(nx+1))/nx,(old//(nx+1))/ny),axis=1)
    # Fit both the rolled edge and its loose strands to the real perimeter.
    directed=np.stack([order,np.roll(order,-1,axis=1)],axis=2).reshape(-1,2)
    _,unique,count=np.unique(np.sort(directed,axis=1),axis=0,return_index=True,return_counts=True)
    edge=directed[unique[count==1]]
    tail,head=edge.T
    assert len(set(tail))==len(tail)
    for t in (.332,.246):
        uv[tail]+=t*(uv[head]-uv[tail])
        uv[head]+=t*(uv[tail]-uv[head])
    coords=np.array([drape(u,v) for u,v in uv])
    for idx in tail:
        x,y,z=coords[idx]
        u,v=uv[idx]
        if v>.975:continue
        coords[idx,1]+=rng.uniform(-.0022,.0022)+.0041*sin(117*u+47*v)
        coords[idx,2]+=rng.uniform(-.0018,.0016)
    mesh=bpy.data.meshes.new('Hollow • Ruined coronation train')
    mesh.from_pydata(coords.tolist(),[],order.tolist())
    mesh.materials.append(a.cloth)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(order),bool))
    mesh.uv_layers.new(name='Warp and weft').data.foreach_set('uv',uv[order].astype('f').ravel())
    mesh.update()
    train=a.add('Train • hand-torn damask',mesh)
    selvedge=train.modifiers.new('Exposed cut edge','SOLIDIFY')
    selvedge.thickness=.00131
    selvedge.offset=0.
    worn,dark,flax,gold=[],[],[],[]
    for i,j in edge:
        u,v=uv[i]
        if v>.945:continue
        p,q=coords[i],coords[j]
        if (u<.011 or u>.989) and v>.13 and rng.random()<.942:
            gold.append([p,q])
        if rng.random()<.61:worn.append([p,q])
        if rng.random()<.36:continue
        for _ in range(rng.randint(1,3)):
            x,y,z=p+(q-p)*rng.random()
            drop=rng.uniform(.003,.016)*(.61+1.16*(1.-v))*(1.+.53*sin(147*u+9*v))
            drift=rng.uniform(-.006,.006)
            curl=rng.uniform(.0002,.0013)
            thread=[(x+drift*t+curl*sin(9*t),y+curl*sin(t*7),z-drop*t) for t in (0,.15,.31,.48,.66,.83,1.)]
            (flax if rng.random()<.168 else dark).append(thread)
    for paths,name,mat,radius in ((worn,'Stripped warp',a.linen,.00059),
                (gold,'Moth-eaten braid',a.thread,.00154),(flax,'Faded fibres',a.linen,.00034),
                (dark,'Shredded weft',a.cloth,.00052)):
        o=a.wire(name,paths,mat,radius)
        o.data.bevel_resolution=0
    return drape

