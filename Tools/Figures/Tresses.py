"""Marble hair study. Local head-space stations in millimetres, eye plane at zero."""
from math import cos, sin, pi
from random import Random
import numpy as np
from mathutils import Vector
import Characters as c


def _cubic(keys, segments=8):
    """Clamped cubic spline for centre, width and depth."""
    p = np.asarray([keys[0], *keys, keys[-1]], dtype=float)
    t = np.arange(segments) / segments
    weight = np.stack(((1-t)**3, 4-6*t*t+3*t**3, 1+3*t+3*t*t-3*t**3, t**3), axis=1)/6
    return np.concatenate([weight @ p[k:k+4] for k in range(len(p)-3)] + [p[-1:]])


def _lock(parent, rng, keys, name, normal=(0,-1,0), side=1, size=1., thin=False):
    # Parallel transport keeps carved channels continuous around each turn.
    # The radial cuts feather in and out along the twisting broad face of each lock.
    data = _cubic(keys, 5 if thin else 7)
    path = data[:,:3].copy()
    path[:,0] *= side
    tangent = np.gradient(path,axis=0)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]
    guide = Vector((side*normal[0], normal[1], normal[2]))
    wind = rng.uniform(-1.8,1.8)
    tilt = rng.uniform(-.24,.24)
    phase = rng.uniform(0,2*pi)
    frames = []
    for i, t in enumerate(tangent):
        direction = Vector(t)
        if i:
            guide = Vector(tangent[i-1]).rotation_difference(direction) @ guide
        guide = (guide - direction * guide.dot(direction)).normalized()
        cross = direction.cross(guide)
        f = i/(len(path)-1)
        turn = tilt + wind*f + .42*sin(f*9+phase)
        frames.append((guide*cos(turn)+cross*sin(turn), cross*cos(turn)-guide*sin(turn)))
    axes = np.array(frames)
    u = np.linspace(0,1,len(path))[:,None]
    n = 24 if thin else 48
    a = np.arange(n)[None,:]*2*pi/n
    angle = a+.35*np.sin(7*u+phase)+.09*np.sin(19*u+phase)
    freq = rng.choice((4,5)) if thin else rng.choice((7,8,9))
    # Vary spacing, depth and termination of the incised flutes.
    folds = freq*angle+.67*np.sin(3*a+6*u)+.27*np.sin(14*u-2*a)
    cut = (.226+.094*np.sin(17*u+2*a+phase))*np.power(.5+.5*np.cos(folds),2)
    cut += .073*np.power(.5+.5*np.sin(2.3*freq*angle+2*np.sin(5*a-u*7)),3)
    radial = (1-cut+.052*np.sin(3*a+phase+9*u)+.02*np.sin(7*a-13*u))*size
    x = (np.cos(a)*radial*data[:,4:5])[:,:,None]
    y = (np.sin(a)*radial*data[:,3:4])[:,:,None]
    verts = (path[:,None,:] + x*axes[:,None,0,:] + y*axes[:,None,1,:])*.001
    rings = len(path)
    start = np.arange((rings-1)*n)
    nxt = (start//n)*n+(start+1)%n
    quads = np.stack((start,nxt,nxt+n,start+n),axis=1).tolist()
    quads += [list(reversed(range(n))), list(range((rings-1)*n,rings*n))]
    if not np.isfinite(verts).all():
        raise ValueError("Invalid lock coordinates")
    strand = c.mesh(name,verts.reshape(-1,3).tolist(),quads,c.stone,parent)
    # Follow the cut from root to tip without a UV wrap across any quad.
    arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    v = .03+.94*arc/arc[-1]
    uv = np.empty((len(start),4,2),dtype=np.float32)
    uv[:,:,0] = .025+.73*((start%n)[:,None]+[0,1,1,0])/n
    uv[:,:,1] = v[(start//n)[:,None]+[0,0,1,1]]
    circles = np.stack((np.cos(a[0]),np.sin(a[0])),axis=1)*.084
    coords = np.concatenate((uv.reshape(-1,2), circles[::-1]+[.87,.2], circles+[.87,.79]))
    strand.data.uv_layers.new(name='Cut').data.foreach_set('uv',coords.astype(np.float32).ravel())
    return strand


def tresses(parent, rage):
    """Attach separate carved locks to a head pivot in its local frame."""
    rng = Random(1627 if rage else 3801)
    for side in (-1,1):
        def carve(keys,name,normal=(0,-1,0),size=1,thin=False):
            _lock(parent, rng, keys, name, normal, side, size, thin)


        # Independent sculpted locks run the whole distance from the part to
        # the shoulders. Interleave the crown with smaller locks over each ear.
        for i in range(14):
            q = i/13
            phi = rng.uniform(-.8,.8)+side*.4
            twist = rng.uniform(0,2*pi)
            rise = 7 if rage else 5
            a = .59+q*2.24
            h = rise+103*sin(a)
            y = -43-99*cos(a)
            cx = 89 if q<.45 else 82
            path=[(-1,y+4,h-7,3,2)]
            # Move around the head while keeping the roots on the rounded
            # crest. The first few locks dip towards the forehead.
            for j in range(9):
                t=j/8
                b=(.85+2.2*q)
                x = cx*sin(b)*sin(t*pi*.49)
                x += (5*sin(8*t+phi)+5*sin(t*pi))*t
                if q<.4: x+=7*sin(pi*t)+8*t
                if q>.82:x += 8*sin(pi*t)
                yy = y + (-43-102*cos(b)-y)*t*t
                yy -= 4*sin(t*pi) + 6*sin(2*pi*t+phi)*t
                z = h*cos(t*1.49)+12*sin(t*pi)
                z += (10*sin(2.32*pi*t+phi)+3*sin(t*10+twist))*sin(t*2.7)
                w = 1+.15*cos(t*8+twist)
                r=(8 if j==0 else 15.9)
                path.append((x,yy,z,r*w,11.7*w if j else 6))
            x0,y0,z0=path[-1][:3]
            length = rng.uniform(165,253) + 15*cos(q*pi)
            if i==1: length+=31
            for j in range(1,16):
                t=j/15
                speed=.97-.23*cos(i+side)
                x=x0+13*sin(12*speed*t+phi)+3*sin(23*t+twist)+18*t
                yy=y0+10*cos(13*speed*t+phi)+5*sin(20*t+twist)
                z=z0-length*t
                yy += -51*t*t if q<.24 else 26*t*t
                x += 11*sin(2*pi*t+twist)*t
                if rage:
                    x+=(108+33*cos(2*q*pi) if side<0 else 20)*t
                    yy+=(161 if side<0 else 50)*t
                    z+=((.36+.13*sin(i*2.1))*length if side<0 else 16)*t
                    if side<0:
                        z += (11*sin(13*speed*t+twist)+5*sin(19*t+phi))*min(1,t*5)
                        yy -= 12*t
                    else:
                        yy += 15*t
                else:
                    x += 6*t*sin(2.7*t+twist)
                    z += 4*sin(12*t+twist)
                w = (1-t**2.8)*(.97+.13*cos(t*13+twist))
                path.append((x,yy,z,17*w+.32,13*w+.4))
            carve(path,'Rolled waves',(0,-cos(a),sin(a)))
            if i%2==0:
                branch=[(x+6*sin(j*.82),yy-cos(a)*12,z+7*cos(j*.79),w*.5,d*.5) for j,(x,yy,z,w,d) in enumerate(path)]
                carve(branch,'Fine waves',(0,-cos(a),sin(a)),thin=True)
        # Long forelocks turn back over the ears. Shorter, delicate wisps
        # overlap the contours and gradually fade into the heavier tresses.
        for i in range(3):
            r=i*9
            k=rng.uniform(-2,2)
            path=[(0,-120+r,61+r,1,1),
                  (7,-133+r,65+r,9,6),
                  (24,-140+r,67+r+k,12,8),
                  (42,-138+r,52+r+3*side,12,9),
                  (60,-133+r,29+r+3*side,12,8),
                  (79,-126+r,30+r+k+3*side,13,8),
                  (97,-105+r,46+r,10,8),
                  (98,-82+r,28+r,8,7),
                  (83,-63+r,11+r,6,4),
                  (68,-45+r,4+r,.5,.5)]
            carve(path,'Temple wave',(0,-1,.5))
            if i in (0,2):
                branch = [(x+3*sin(j),y-6,z+6*sin(j*2),w*.34,d*.41)
                       for j,(x,y,z,w,d) in enumerate(path)]
                carve(branch,'Temple accent',(0,-1,.5),thin=True)
        # A few fine tendrils drift free from the silhouette.
        for i in range(3):
            p = i*1.51+side*.5
            path=[(21,-117+i*12,68+i*5,2,1),
                  (56,-107+i*12,64+i*5,9,6),
                  (89,-98+i*12,28+i*5,8,5)]
            for j in range(15):
                t=j/14
                x=90+14*sin(p+12*t)+9*i+16*t
                y=-109+29*i+15*cos(p+12*t)
                z=15-(197+31*sin(p))*t
                if rage:
                    x+=(119 if side<0 else 34)*t
                    y+=(141 if side<0 else 89)*t
                    z+=(106 if side<0 else 46)*t+12*sin(15*t+p)*t
                r=(1-t**3)*(1+.24*sin(9*t+p))
                path.append((x,y,z,9*r+.3,6*r+.3))
            carve(path,'Loose wave',thin=True)
    # Waterfall wisps split away from the main sweep above the temple.
    for s in (-1,1):
        for j in range(3):
            z = 3*j
            y = 6*j+5
            path=[(4,-111+y,74+z,1,1),
                  (24,-137+y,76+z,7,5),
                  (46,-135+y,67+z,6,4),
                  (58,-134+y,54+z,6,4),
                  (77,-129+y,54+z,6,4),
                  (90,-109+y,61+z,5,4),
                  (92,-86+y,46+z,4,3),
                  (94,-53+y,23+z,1,1)]
            _lock(parent,rng,path,'Forelock',(0,-1,.4),s,thin=True)
        for j in range(2):
            path = [(45,-116,48,2,1),(71,-125,25,7,6),
                    (95,-120,34,6,5),(108,-89,22,5,4)]
            for k in range(17):
                t=k/16
                a=13*t+1.5*j+1.1*s
                x=95+12*cos(a)-3*t+4*sin(t*22)
                y=-114+10*sin(a)-24*t+14*j
                z=4-201*t+4*sin(a)
                if rage:
                    x+=(128 if s<0 else 28)*t
                    y+=(145 if s<0 else 45)*t
                    z+=(101 if s<0 else 1)*t+5*sin(t*12)
                w=(1-t**2.5)*(.94+.33*sin(12*t+.61*j))
                path.append((x,y,z,w*8+.2,w*6.2+.2))
            _lock(parent,rng,path,'Temple accent',(.5,-1,0),s,thin=True)
