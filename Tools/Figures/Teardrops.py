"""Meniscus and cheek rivulets in the local frame of the Benediction sculpt."""
from math import cos, sin, pi, exp, sqrt
from mathutils.bvhtree import BVHTree
import Characters as c


def _pitch():
    m = c.b.data.materials.new('Ink | pooled tears')
    m.diffuse_color = (.005, .004, .004, 1)
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (.0021, .0016, .0023, 1)
    shader.inputs['IOR'].default_value = 1.398
    shader.inputs['Roughness'].default_value = .145
    shader.inputs['Coat Weight'].default_value = .16
    shader.inputs['Coat Roughness'].default_value = .084
    return m


def tears(parent,legacy=False):
    """Trace each path over the finished cheek. All stations below are mm."""
    face = next(o for o in parent.children if o.name.startswith('Visage'))
    tree = BVHTree.FromPolygons([p.co for p in face.data.vertices],
                               [p.vertices[:] for p in face.data.polygons])
    ink = _pitch()

    def depth(x, z):
        hit = tree.ray_cast((x*.001, -.25, -z*.001), (0, 1, 0))[0]
        if hit is None:
            raise ValueError(f'Tear missed cheek at {x}, {z}')
        y = -hit.y*1000
        if legacy and z < 12:
            u=(abs(x)-29)/19
            y=max(y,130-5*u-9*u*u-.72*(z-7))
        elif z < 7:
            # Bridge only the tiny gap between the eyeball and the wet rim.
            r2=1.-((abs(x)-28.85)/15.4)**2-(z/14.6)**2
            y=max(y,112.9+15*sqrt(max(0,r2)))
        return y

    def finish(name, rows):
        # The footprints are sunk into the marble at the edges.
        o = c.grid(name, rows, ink, parent, sub=1, closed=False)
        mod = o.modifiers.new('Contact film', 'SOLIDIFY')
        mod.thickness = .00033
        mod.offset = -1
        return o

    def pool(side):
        if legacy:
            rows=[]
            for j in range(20):
                t=j/19
                row=[]
                for i in range(91):
                    u=-.736+1.52*i/90
                    x=side*(29+19*u)
                    rim=1.03-.4*u+3.85*(1-u*u)
                    q=sin(pi*i/90)**.81
                    w=5.45+.8*sin(8*u+side)+.53*sin(14*u-2*side)+.25*sin(31*u)
                    z=rim+q*(t*w-.68)
                    y=depth(x,z)+q*(.92*sin(pi*t)+.44*(1-t))-.12
                    row.append((x*.001,-y*.001,-z*.001))
                rows.append(row if side<0 else row[::-1])
            return finish('Ink | lower eyelid',rows)
        # Measure the aperture in the actual head, from the cheek upward.
        margin=[]
        for i in range(97):
            x=side*(18.3+21.9*i/96)
            lo,hi=1.8,6.5
            for _ in range(11):
                z=(lo+hi)*.5
                p=tree.ray_cast((x*.001,-.25,-z*.001),(0,1,0))[0]
                if p and p.y<-.112:hi=z
                else:lo=z
            margin.append((x,hi))
        rows=[]
        for j in range(20):
            t=j/19
            row=[]
            for i,(x,rim) in enumerate(margin):
                q=sin(pi*i/96)**.58
                main=24.7 if side<0 else 28.9
                w=1.65+2.9*exp(-((abs(x)-main)/3.65)**2)+1.85*exp(-((abs(x)-35)/2.1)**2)
                z=rim+q*(t*w-.23)
                y=depth(x,z)+q*(.46*sin(pi*t)+.25*(1-t))-.08
                row.append((x*.001,-y*.001,-z*.001))
            rows.append(row if side<0 else row[::-1])
        finish('Ink | lower eyelid',rows)

    def stream(side, knots, amplitude, phase, drop):
        # Interpolate irregular paths and widths with smooth cubic tangents.
        controls=c.np.asarray(knots)
        z0,z1=controls[[0,-1],0]
        slopes=c.np.gradient(controls[:,1:],controls[:,0],axis=0)
        samples=c.np.linspace(z0,z1,int(3*(z1-z0)))
        idx=c.np.clip(c.np.searchsorted(controls[:,0],samples)-1,0,len(controls)-2)
        dz=(controls[idx+1,0]-controls[idx,0])[:,None]
        u=(samples[:,None]-controls[idx,:1])/dz
        values=((1-u)**2*((1+2*u)*controls[idx,1:]+u*dz*slopes[idx])
                +u**2*((3-2*u)*controls[idx+1,1:]+(u-1)*dz*slopes[idx+1]))
        rows=[]
        for z,(x,r) in zip(samples,values):
            x+=amplitude*(.22*sin(.57*z+phase)+.09*sin(1.36*z+phase*.84))
            r*=1+.081*sin(.61*z+phase)+.047*sin(1.27*z+2*phase)
            if not legacy:r*=min(1,.14+(z-z0)/1.45)
            bulge=exp(-((z-z1)/3.3)**2)
            row=[]
            for k in range(19):
                t=1-k/9
                sx=side*x+t*r
                y=depth(sx,z)+(.54*r+.15+.75*bulge)*sqrt(max(0,1-t*t))-.12
                row.append((sx*.001,-y*.001,-z*.001))
            rows.append(row)
        finish('Ink | runnel',rows)
        if drop:
            x=side*x
            y=depth(x,z1)+drop*.4
            c.ball('Ink | hanging drop',(.001*x,-.001*y,-.001*z1),
                   (.001*drop,.00095*drop,.00136*drop),ink,parent)

    for s in (-1,1):
        pool(s)
    if legacy:
        left=[(7.5,25,4.7),(12,25.3,3.06)]
        outer=[(7.1,36.5,2.68),(12,36.6,1.54)]
        right=[(7.4,29.3,4.9),(11,29.7,3.9),(18,30,2.3)]
        inner=(7.4,20.1,2.7)
        short=[(7,38.5,1.28),(11,38.96,.67),(19,39.4,.33),(23,39.2,.23)]
        stream(-1,[(8,20.7,1.3),(12,20.2,.6),(22,21.1,.31),(25,21,.25)],.62,1,.5)
    else:
        left=[(5.7,24.5,3.28),(12,25.3,2.27)]
        outer=[(4.65,35.2,1.65),(12,36.6,1.24)]
        right=[(5.5,28.7,3.1),(11,29.7,2.5),(18,30,2.0)]
        inner=(4.6,21.4,1.85)
        short=[(4.9,35.3,1.25),(11,36.2,.64),(19,37.6,.36),(23,37.7,.23)]
    stream(-1,left+[(17,25.7,1.81),(26,25.1,1.47),
               (34,26.7,1.33),(47,25.2,1.83),(60,25.7,1.53),(74,23.8,1.02),
               (81,22.9,1.03),(87,22.1,1.71)],1,2,1.98)
    stream(-1,outer+[(20,35.8,.79),
               (34,36.1,.48),(41,34.8,.88)],1,1,1.08)
    stream(1,right+[(28,30.3,1.42),
              (38,31.9,1.26),(51,30.5,1.69),(60,29.6,1.17),(71,27.2,1.46)],1,4,1.88)
    stream(1,[inner,(12,21.5,1.34),(22,23.1,1.17),
              (32,23.6,.56),(40,23.3,.72),(51,23.95,.9)],1,3,1.28)
    stream(1,short,.52,5,.44)
