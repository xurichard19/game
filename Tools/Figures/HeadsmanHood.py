"""Cut the headsman's cowl on the last formed by his actual face."""
import bpy as b
import numpy as np
from numpy import pi, sin, cos, exp, sqrt, abs
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from Pestilence import interpolate, xyz, ease, falloff as bell, surface as textile
from HeadsmanVisage import patch, strokes, surface

HOOD = 'Hood | hide to reveal face'

# Height, half breadth and depth, centre going back, and lean to the left.
SECTIONS = [
    (1.619,.104,.115,-.060,0), (1.65,.114,.121,-.061,0),
    (1.668,.105,.111,-.060,0), (1.686,.109,.115,-.056,0),
    (1.712,.105,.124,-.052,0), (1.749,.100,.122,-.056,0),
    (1.79,.099,.113,-.055,0), (1.84,.105,.116,-.052,0),
    (1.875,.100,.114,-.049,-.002), (1.906,.099,.097,-.045,-.006),
    (1.929,.098,.066,-.035,-.011), (1.945,.104,.023,-.017,-.014),
    (1.952,.109,.0012,-.010,-.017)]


def jute_tile():
    """Bake interlaced warp and weft as one small, seamless unlit tile.
    Height and yarn shade are independent so the broad creases still read
    when individual slubs become smaller than a screen pixel.
    """
    key='Headsman | flax • height / fibres / light'
    if key in b.data.images:
        return b.data.images[key]
    rng=np.random.default_rng(23198)
    n=768
    t=np.arange(n,dtype=float)/n
    x,y=np.meshgrid(t*2*pi,t*2*pi)
    u=t[None,:]*32+.097*sin(3*y+sin(4*x))+.034*cos(11*y+x)+.033*sin(19*x+3*y)+.026*cos(53*y)
    v=t[:,None]*28+.10*cos(4*x+sin(3*y))+.066*sin(6*y+2*x)+.037*cos(13*x-8*y)+.021*sin(37*x)
    def yarn(a,b,length):
        idx=np.rint(a).astype(int)%length
        hue=rng.uniform(.70,1.07,length)[idx]
        width=rng.uniform(.335,.495,length)[idx]+.033*sin(2.37*sin(2*pi*b)+2*pi*a)+.013*cos(6*pi*b)
        delta=(a-np.rint(a))/width
        height=np.sqrt(np.clip(1-delta**2,0.,1.))
        fibre=.068*sin(10*pi*a+1.3*sin(2*pi*b)+.97*sin(2*pi*a))+.033*sin(30*pi*a+2.25*cos(2*pi*b))
        return height, hue+fibre
    a,tonal=yarn(u,v,32)
    b0,tonal2=yarn(v,u,28)
    raised=.5+.5*cos(pi*u)*cos(pi*v)
    front=a*(.45+.55*raised)
    cross=b0*(1.-.55*raised)
    h=np.maximum(front,cross)
    variation=np.where(front>cross,tonal,tonal2)
    fibre=rng.uniform(-.09,.09,(n,n))
    tile=np.ones((n,n,4),'f')
    tile[:,:,0]=np.clip(h*.87+.24*(variation-.6)+fibre*.4,0,1)
    tile[:,:,1]=np.clip(variation*.8+fibre,0,1)
    tile[:,:,2]=np.clip(.045+h**.7*variation+fibre,0,1)
    image=b.data.images.new(key,n,n,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(tile.ravel())
    image.update()
    image.pack()
    return image


def hessian(name='Rough hessian',shadow=1.,tailored=False):
    mat=textile(name,tuple(shadow*np.array([.083,.047,.024])),.824,
                scale=16.,pores=348.,contrast=.46,depth=.00072,
                patina=tuple(shadow*np.array([.019,.011,.006])))
    mat.name='Headsman | '+name
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.248
    bs.inputs['Sheen Weight'].default_value=.091
    bs.inputs['Sheen Tint'].default_value=(.296,.203,.118,1.)
    link=tree.links.new
    bs.location=(1200,60)
    tree.nodes.get('Material Output').location=(1530,60)
    def node(kind,x,y):
        nd=tree.nodes.new('ShaderNode'+kind)
        nd.location=(x,y)
        return nd
    if tailored:
        cord=node('UVMap',-1210,-910)
        cord.uv_map='Hemp'
        source=cord.outputs[0]
    else:
        cord=node('TexCoord',-1450,-932)
        mult=node('VectorMath',-1200,-926)
        mult.operation='SCALE'
        mult.inputs['Scale'].default_value=15.35
        link(cord.outputs['Object'],mult.inputs[0])
        source=mult.outputs[0]
    tex=node('TexImage',-940,-926)
    tex.image=jute_tile()
    if not tailored:
        tex.projection='BOX'
        tex.projection_blend=.16
    link(source,tex.inputs[0])
    channels=node('SeparateColor',-599,-900)
    link(tex.outputs[0],channels.inputs[0])
    tone=node('ValToRGB',-226,-854)
    lo,hi=tone.color_ramp.elements
    lo.position=.053
    lo.color=(.073,.064,.052,1)
    hi.position=.916
    hi.color=(1.81,1.81,1.69,1)
    link(channels.outputs[2],tone.inputs[0])
    tint=node('MixRGB',665,221)
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=.954
    link(bs.inputs[0].links[0].from_socket,tint.inputs[1])
    link(tone.outputs[0],tint.inputs[2])
    link(tint.outputs[0],bs.inputs[0])
    if tailored:
        stain=node('Attribute',390,645)
        stain.attribute_name='Weathered tow'
        grime=node('MixRGB',946,468)
        grime.blend_type='MULTIPLY'
        grime.inputs[0].default_value=1.
        link(tint.outputs[0],grime.inputs[1])
        link(stain.outputs['Color'],grime.inputs[2])
        link(grime.outputs[0],bs.inputs[0])
    relief=node('Bump',748,-610)
    relief.inputs['Distance'].default_value=.00084
    relief.inputs['Strength'].default_value=.75
    link(channels.outputs[0],relief.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    link(relief.outputs[0],bs.inputs['Normal'])
    return mat


def head_form(bvh):
    """Sample the outermost skin from outside, including nose and ears.
    Smooth the last to bridge undercuts that a tensioned cloth can't enter.
    """
    levels=np.linspace(1.619,1.925,192)
    directions=np.arange(256)*(2*pi/256)
    samples=np.zeros((len(levels),len(directions)))
    for i,(z,(w,d,y,x)) in enumerate(zip(levels, interpolate(SECTIONS,levels).T)):
        ctr=Vector((x,y,z))
        for j,(dx,dy) in enumerate(zip(w*sin(directions),-d*cos(directions))):
            radius=Vector((dx,dy,0))
            axis=radius.normalized()
            hit=bvh.ray_cast(ctr+.32*axis,-axis,.32)[3]
            if hit is not None:
                samples[i,j]=(.32-hit)/radius.length
    def spread(field,axis):
        return np.maximum.reduce([field,np.roll(field,1,axis),np.roll(field,-1,axis)])
    # Leave the collar seam and the peak uninflated.
    smooth=np.pad(samples,((12,12),(0,0)),mode='edge')
    for axis in (1,0,1,0,0):
        smooth=spread(smooth,axis)
    for i in range(22):
        smooth=.5*smooth+.125*sum(np.roll(smooth,s,dim) for dim in (0,1) for s in (-1,1))
    field=np.maximum(samples+.047,smooth[12:-12]+.041)

    def required(a,z):
        x=(a%(2*pi))*len(directions)/(2*pi)
        y=np.clip((z-levels[0])/(levels[1]-levels[0]),0,len(levels)-1.001)
        u,v=x.astype(int),y.astype(int)
        dx,dy=x-u,y-v
        u%=len(directions)
        n=(u+1)%len(directions)
        return ((1-dy)*((1-dx)*field[v,u]+dx*field[v,n])+
                dy*((1-dx)*field[v+1,u]+dx*field[v+1,n]))
    return required


def build(coll,root,bvh,eyes):
    hood=b.data.collections.new(HOOD)
    coll.children.link(hood)
    rng=np.random.default_rng(1031)
    required=head_form(bvh)
    zeye=sum(p.z for p in eyes)/2
    wool=hessian('Hand woven tow',tailored=True)
    border=surface('Cut bias',(.046,.021,.009),.87,spec=.22)
    cord=surface('Sinew',(.157,.093,.047),.67)
    yarn=surface('Fractured thread',(.177,.106,.053),.68)
    thong=surface('Greased black cord',(.018,.009,.005),.53)
    bronze=surface('Eyelets',(.127,.073,.04),.52,.74)
    def point(a,z,pad=0.):
        a,z=np.broadcast_arrays(np.asarray(a),np.asarray(z))
        w,d,y,x=interpolate(SECTIONS,z)
        c=abs(a)
        front=bell(a,.81)
        # Taut across the cheekbones. A slight hollow under the brow,
        # and a ridge formed by the nose above the mouth lacing.
        guide=1-.108*front*bell(z-zeye,.029)
        guide+=.055*bell(z-1.753,.023)*bell(a,.31)
        drape=(.035*sin(8*a+28*z+1.8*cos(3*a-19*z))
               +.023*cos(15*a-36*z+1.1*cos(4*a-34*z))+.011*sin(31*a+67*z+.7*sin(5*a-37*z)))
        drape*=1-.91*front*bell(z-zeye,.061)
        drape+=.038*sin(190*z+6*sin(2*a)+2*sin(5*a+z*37))*bell(z-1.683,.041)
        # Narrow, biased folds radiating from the pull of each corner.
        for rise,offset,weight in ((-.079,-.016,.032),(-.035,.001,.037),(.041,.011,.042)):
            t=z-zeye-offset-rise*(c-.57)-.003*sin(a*9+4)
            drape+=(bell(t,.0074)-.71*bell(t-.008,.0042))*bell(c-.78,.48)*weight
        t=z-1.817-.052*(c-.47)**2+.008*sin(5*a+2)
        drape+=.032*(bell(t,.009)-.65*bell(t-.011,.006))*bell(c-.5,.7)
        t=z-1.708-(c-.15)*.046+.003*cos(a*11)
        drape+=.047*(bell(t,.010)-.79*bell(t+.010,.007))*bell(c-.55,.42)
        # Neck gathering and compression from the drawstring.
        drape+=.047*bell(z-1.672-.006*sin(7*a),.006)-.039*bell(z-1.663,.006)
        # Hanging fold beneath the nose, tension from the shoulders, and
        # a pair of diagonal ridges curling out from the folded crown.
        q=z-1.742+.009*cos(3*a)+.008*sin(8*a)
        drape+=.053*(bell(q,.009)-.82*bell(q+.011,.006))*bell(c,.87)
        for off,gain in ((-.045,.054),(.017,.033)):
            q=z-1.901+.049*cos(a*2.1-.3)+.005*sin(9*a)+off
            drape+=gain*(bell(q,.011)-.87*bell(q+.010,.007))*bell(c-1.,.91)
        t=ease((z-1.879)/.072)
        guide+=drape*(1-t)
        guide+=.016*sin(21*a+3*cos(28*z))*bell(z-1.886,.043)
        guide+=.04*bell(c-1.24,.112)*(1-t)
        minimum=required(a,z)
        r=.5*(guide+minimum+sqrt((guide-minimum)**2+.0036))
        # The sack is sewn flat across the top. The corners hold more
        # shape than the unsupported centre, which sags onto the skull.
        xx=x+(w*r+pad)*sin(a)
        yy=y-(d*r+pad)*cos(a)+t*(.008*sin(5*sin(a))+.005*sin(11*sin(a)))
        zz=z-t*(.010*(cos(a)**2)+.0118*(sin(a)+1)+.0025*sin(8*sin(a))+.0049*bell(sin(a)-.63,.154))
        return xyz(xx,yy,zz)

    # Solve for the centres in the material coordinates of the finished hood.
    angles=np.linspace(-.64,.64,321)
    xs=point(angles,zeye)[:,0]
    centres=np.interp([v.x for v in eyes],xs,angles)
    hx,hz=.225,.0146
    left,right=centres
    aparts=[-pi,left-hx,left+hx,right-hx,right+hx,pi]
    zparts=[1.619,zeye-hz,zeye+hz,1.952]
    def grid(bounds,counts):
        return np.concatenate([np.linspace(l,h,n,endpoint=False) for l,h,n in zip(bounds,bounds[1:],counts)])
    a,z=np.meshgrid(grid(aparts,[97,36,28,36,97]),np.r_[grid(zparts,[93,22,94]),zparts[-1]])
    nz,na=a.shape
    A,Z=a.copy(),z.copy()
    keep=np.ones((nz-1,na),bool)
    def contour(c,u,v):
        s=np.sign(c)
        m=np.maximum(abs(u),abs(v))
        r=np.maximum(np.hypot(u,v),1.e-8)
        x,y=u*m/r,v*m/r
        zz=hz*y*(1-.24*(u/r)**2)+.0026*s*x+.00091*sin(4*x+s*.64)+.00034*sin(13*x+5*y)+.00024*cos(27*x+4*y)
        return c+hx*(x+.025*sin(4*y+s)*m),zeye+zz
    for c in centres:
        u,v=(a-c)/hx,(z-zeye)/hz
        ca,cz=contour(c,u,v)
        mix=ease((1.49-np.maximum(abs(u),abs(v)))/.49)
        A+=(ca-a)*mix
        Z+=(cz-z)*mix
        keep&=~((abs((u[:-1]+np.roll(u[:-1],-1,axis=1))*.5)<1)&(abs((v[:-1]+v[1:])*.5)<1))
    # The narrow eye channels need many more samples than the crown.
    # Move back to uniform spacing before closing the seam at the top.
    A+=(np.linspace(-pi,pi,na,endpoint=False)-A)*ease((Z-1.838)/.108)
    p=point(A,Z).reshape(-1,3)
    f=np.arange((nz-1)*na).reshape(nz-1,na)
    g=np.roll(f,-1,axis=1)
    faces=np.stack([f,g,g+na,f+na],axis=2)[keep]
    used,new=np.unique(faces,return_inverse=True)
    faces=new.reshape(-1,4).tolist()
    # Sew the two halves flat at the peak, keeping subdivision valence low.
    tip=len(used)-na
    for i in range(na//2-1):
        faces.append([tip+(na//4+1+j)%na for j in (i,i+1,na-2-i,na-1-i)])
    cap=patch(hood,root,'Hood | tailored sackcloth',p[used].tolist(),faces,wool,1)
    uv=cap.data.uv_layers.new(name='Hemp')
    # Continuous UVs in metres, wrapped along the back seam. Preserve
    # material spacing across the eye openings, narrowing with the crown.
    ux=A.ravel()[used]
    uz=Z.ravel()[used]
    U=(.103*ux+.0048*sin(4*ux+13*uz)+.005*sin(24*uz+3*ux))/.068
    V=(uz-1.619+.005*sin(3*ux+10*uz)+.0027*cos(6*ux-7*uz))/.068
    vi=np.asarray(faces)
    u=U[vi]
    seam=np.ptp(u,axis=1)>5
    u[seam]+=np.where(u[seam]<0,2*pi*.103/.068,0.)
    UV=np.stack((u,V[vi]),axis=-1)
    uv.data.foreach_set('uv',UV.astype('f').ravel())
    # Salt and sweat stain the weft near the openings. The cloth is
    # darkened with dirt around the cinch and on the rolled seams.
    oa=abs(ux)+.019*sin(33*ux+260*uz)
    oz=uz+.0016*sin(17*ux+51*uz)+.00074*sin(49*ux-382*uz)
    rx=(oa-.355)/.274
    rz=(oz-zeye-.0024*rx)/.0186
    rr=np.hypot(rx,rz)
    grain=.61+.23*sin(158*uz+15*ux)+.16*cos(26*ux+97*uz)
    sweat=.42*bell(rr,1.52)+.34*bell(rr-.93,.32)
    sweat+=.37*bell(oa-.18,.24)*bell(oz-1.722,.053)
    sweat+=.27*bell(oz-1.661,.029)+.26*bell(oa-1.15,.15)
    sweat+=.29*bell(oz-1.943,.017)
    sweat=np.clip(sweat*(.65+.51*grain),0,1)
    tone=np.ones((len(used),4))
    tone[:,:3]-=sweat[:,None]*(.907,.944,.96)
    a0=cap.data.color_attributes.new(name='Weathered tow',type='FLOAT_COLOR',domain='POINT')
    a0.data.foreach_set('color',tone.astype('f').ravel())
    thick=cap.modifiers.new('Turned edges','SOLIDIFY')
    thick.thickness=.002
    thick.offset=-1

    def sew(name,lines,mat,width,closed=False):
        return strokes(hood,root,name,lines,mat,width,closed=closed)
    loops,thread,lint=[],[],[]
    for c in centres:
        def edge(t,pad,lift):
            u,v=cos(t),sin(t)
            m=np.maximum(abs(u),abs(v))
            a,z=contour(c,u/m,v/m)
            return point(a+u*pad*10,z+v*pad,lift)
        t=np.linspace(0,2*pi,128,endpoint=False)
        loops.append(edge(t,.00026,.00053))
        for i in range(28):
            if rng.random()<.27:continue
            t=(i+rng.uniform(-.33,.33))*2*pi/28
            l=np.linspace(0,1,7)
            thread.append(edge(t+.096*l,-.0011+rng.uniform(.0031,.0062)*l,.0005+.00181*sin(pi*l)))
        for t in rng.uniform(0,2*pi,440):
            start=edge(t,rng.uniform(-.001,.003),.0013)
            end=start+rng.normal(size=3)*.00184
            lint.append([(*start,1),(*((start+end)/2+[.0001,-.0006,.0002]),.7),(*end,.1)])
    sew('Eye turnbacks',loops,border,.00078,True)
    sew('Overcast stitch',thread,cord,.00043)
    sew('Torn fibres',lint,yarn,.000104)

    # A pair of felled seams with loose repairs crossing the split.
    joins,stitch,repairs=[],[],[]
    for s in (-1,1):
        def join(t,offset,height):
            a=s*(1.10+.128*sin(8*t+.1)+.055*sin(14*t)+offset+.344*ease((t-.694)/.288))
            return point(a,1.634+.315*t,height)
        t=np.linspace(0,1,224)
        joins.extend([join(t,u,.00075) for u in (-.015,.015)])
        for k in range(46):
            u=np.linspace(0,1,7)
            t=(k+.69*u)/46
            stitch.append(join(t,.054+.011*u,.0003+.001*sin(pi*u)))
        knots=(.205,.224,.406,.429,.466,.711,.747,.921) if s>0 else (.229,.265,.456,.491,.592,.785,.806,.833,.849,.888)
        for k in knots:
            u=np.linspace(0,1,19)
            repairs.append(join(k+.009*u,-.084+.168*u,.0004+.0032*sin(pi*u)))
    sew('Felled seams',joins,border,.00189)
    sew('Running stitch',stitch,cord,.00057)
    sew('Repairs',repairs,cord,.00092)
    # Several split warp ends at the left brow have been caught by
    # crooked tacking stitches, with isolated loops of the original jute.
    wear=[]
    def split(u,jump=0.,lift=0.):
        a=-1.086+.513*u+.015*sin(13*u)
        z=1.878-.044*u+.002*cos(7*u)+.00073*sin(19*u)+jump
        return point(a,z,lift)
    sew('Brow | pulled warp',[split(np.linspace(0.,1.,63),lift=.00016)],border,.00092)
    for i in (0,1,2,3,5,6,7,8):
        u=(i+.58)/9
        t=np.linspace(0,1,13)
        wear.append(split(u+(t-.5)*rng.uniform(.03,.13),(t-.5)*rng.uniform(.005,.011),
                         .0018*sin(pi*t)-.00035))
    sew('Brow | old repairs',wear,cord,.00054)
    # Tops of the front and back halves are rolled together, with a
    # visibly coarse hand-sewn seam and the odd projecting clump of tow.
    top=np.linspace(-pi/2,pi/2,174)
    sew('Folded sack', [point(top,1.951,.00018)],border,.0026)
    stitch=[]
    ends=[]
    for start in np.arange(-.97,.97,.045):
        t=np.arange(14)/13.
        a=np.arcsin(start+.013*t)
        pts=point(a,1.9489)
        end=point(pi-a,1.9489)
        pts+=(end-pts)*t[:,None]
        pts[:,2]+=.00495*sin(pi*t)-.00069
        stitch.append(pts)
        for j in range(7):
            q=pts[rng.integers(2,12)]
            d=rng.normal(size=3)*.00245
            ends.append([(*q,1.),(*(q+.51*d+[0,0,.001]),.7),(*(q+d),.02)])
    sew('Crown stitches',stitch,cord,.00083)
    sew('Crown slubs',ends,yarn,.000119)
    # Loose curled jute and abraded whiskers snag the light at grazing
    # angles. Root each filament in the main sack, clear of the eye holes.
    aa=rng.uniform(-pi,pi,7500)
    zz=rng.uniform(1.63,1.944,len(aa))
    valid=(abs(zz-zeye)>.024)|(abs(abs(aa)-.355)>.275)
    aa,zz=aa[valid],zz[valid]
    n=len(aa)
    reach=rng.uniform(.00065,.0028,n)
    reach*=1.+.57*bell(abs(aa)-1.24,.118)+.82*bell(zz-1.928,.019)
    da=rng.uniform(-1.,1.,n)*reach*9.3
    dz=rng.uniform(-1.,1.,n)*reach
    st=[]
    for t in (0.,.34,.69,1.):
        pt=point(aa+da*t,zz+dz*t,(t+.41*sin(pi*t))*reach-.00016)
        pt[:,2]+=.00045*sin(2*pi*t)*sin(71*aa)
        st.append(np.column_stack((pt,np.full(n,1.-.961*t))))
    tuft=np.stack(st,axis=1)
    strokes(hood,root,'Jute nap',tuft,yarn,.000064,bevel=0)
    # Leather-edged placket. Crossed thongs come up through the brass rings.
    rims,laces,placket=[],[],[]
    for s in (-1,1):
        placket.append(point(.158*s,np.linspace(1.656,1.723,53),.0013))
        for i in range(5):
            z=1.664+i*.014
            a=.126*s
            t=np.arange(32)*pi/16
            rims.append(point(a+.031*cos(t),z+.00297*sin(t),.0024))
            if i<4:
                u=np.linspace(0,1,25)
                laces.append(point(a*(1-2*u),z+.014*u,.0017+(.004+.0019*s)*sin(pi*u)))
    sew('Puckered placket',placket,border,.00297)
    sew('Bronze ferrules',rims,bronze,.00091,True)
    sew('Mouth lacing',laces,thong,.00155)
    b.context.view_layer.update()
    fabric=BVHTree.FromObject(cap,b.context.evaluated_depsgraph_get())
    assert not bvh.overlap(fabric), 'The head protrudes through the fitted hood'
    for eye in eyes:
        for a in np.radians(np.linspace(-18,18,13)):
            for t in np.radians(np.linspace(-9,9,5)):
                d=Vector((sin(a),-cos(a),sin(t)))
                assert fabric.ray_cast(eye,d,.18)[0] is None, 'An eye is covered'
    return hood
