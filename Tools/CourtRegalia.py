"""Decorative court prop. All distress and ornament live in the portrait's bind space."""
from math import cos, sin, exp, tau
from random import Random
from mathutils import Vector
from Keep import Carving


IRON='91_106_107_105'
SILVER='92_189_183_163'
RUSSET='93_151_105_59'
TARNISH='93_80_65_51'
OAK='94_100_68_44'
HIDE='64_55_31_21'
CORD='64_105_73_45'
AXIS=Vector((-.614,-.146,-.776)).normalized()
NORMAL=AXIS.cross(Vector((-.79,-.017,.61))).normalized()
ACROSS=NORMAL.cross(AXIS)
ORIGIN=Vector((-.284,-.184,.878))


def crescent(m):
    # Keep the old silhouette. Ripple the surface and interrupt the bright
    # crescent in a few places so the highlight breaks up as the hand moves.
    scars=((-1.,.008,.07),(-.86,.004,.019),(-.57,.005,.014),(-.53,.002,.009),
           (-.18,.003,.02),(.32,.004,.014),(.77,.006,.018),(.90,.003,.012),(1.,.011,.036))

    def point(t,s,side,raise_by=0.):
        loss=sum(d*exp(-((s-c)/w)**2) for c,d,w in scars)
        ripple=.00029*sin(16*t+3*s)+.00024*cos(11*t-6*s)+.00006*sin(25*s-12*t)
        x=.012+t*(.314-.042*s*s)-loss*t**6
        z=.806+s*(.056+.181*t*t)+.031*t+.0024*t*sin(9*t+3*s)
        y=.025-.020*t+.0013*sin(4*t)+ripple-.002*abs(s)**30
        return x,side*(y+raise_by),z

    # One continuous surface across changes in finish, including the ends.
    bands=(0.,.14,.32,.48,.56,.64,.69,.715,.73,.756,.81,.9,.963,.991,1.)
    loop=[(t,-1) for t in bands]+[(t,1) for t in reversed(bands)]
    first=len(m.paint)
    m.loft([[point(t,j/64-1.,side) for t,side in loop] for j in range(129)],IRON)
    m.materials.extend((SILVER,TARNISH))
    for j in range(128):
        for i,(t,side) in enumerate(loop):
            span=min(t,loop[(i+1)%len(loop)][0])
            if span>=.715:
                m.paint[first+j*len(loop)+i]=m.materials.index(SILVER if span>=.756 else TARNISH)

    # Worn double fillet, interrupted on both sides. The thorn sprigs
    # flank a remnant of the same lozenge as the court gate.
    for side in (-1,1):
        def trace(controls,r,dye):
            line=[]
            for a,b in zip(controls,controls[1:]):
                for i in range(4):
                    u=i*.25
                    line.append(point(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),side,r*.24))
            line.append(point(*controls[-1],side,r*.24))
            m.tube(line,[r*(.47 if i in (0,len(line)-1) else 1.) for i in range(len(line))],
                   dye,5,axis=(0,1,0))
        for t in (.678,.694):
            for start,end in ((-.93,-.71),(-.68,-.28),(-.27,.36),(.42,.84)):
                trace([(t,start+(end-start)*i/9) for i in range(10)],.00112,TARNISH if t<.68 else RUSSET)
        for k in (-1,1):
            trace([(.179,0.),(.365,.49*k),(.478,.19*k),(.512,.084*k)],.0023,TARNISH)
            trace([(.185,.024*k),(.364,.435*k),(.477,.14*k)],.00136,RUSSET)
            trace([(.366,.36*k),(.367,.13*k)],.00135,RUSSET)
            trace([(.536,.024*k),(.564,.29*k),(.602,.62*k),(.604,.84*k)],.00174,TARNISH)
            for t,s in ((.561,.275),(.588,.51),(.599,.665)):
                trace([(t,s*k),(t-.057,(s+.13)*k),(t-.027,s*k),(t,(s-.045)*k)],.00138,RUSSET)
                trace([(t,s*k),(t+.036,(s+.12)*k)],.00122,RUSSET)
        for t,s,r in ((.367,0.,.010),(.536,0.,.005),(.285,.66,.004),(.285,-.66,.004)):
            x,y,z=point(t,s,side)
            stud(m,x,y,z,side,r)


def stud(m,x,y,z,side,r):
    for start,profile,dye in ((-.17,((0,1.25),(.24,1.21),(.34,1.03)),TARNISH),
                              (.08,((0,.88),(.25,.83),(.53,.58),(.58,.32)),RUSSET)):
        m.tube([(x,y+side*r*(start+h),z) for h,w in profile],[w*r for h,w in profile],
               dye,10,axis=(1,0,0))


def prop():
    m=Carving()
    crescent(m)
    m.tablet(-.01,0,.739,.135,.073,.14,IRON,.01)
    m.tablet(-.072,0,.749,.027,.078,.118,TARNISH,.005)
    for side in (-1,1):
        m.tablet(-.006,side*.036,.752,.109,.008,.111,TARNISH,.003)
        m.tablet(-.006,side*.040,.757,.099,.005,.101,IRON,.002)
        for x,z in ((-.042,.775),(.029,.775),(.029,.841),(-.042,.841),(-.006,.808)):
            stud(m,x,side*.042,z,side,.011 if x==-.006 else .0064)
        m.tube([(x,.043*side,z) for x,z in ((-.037,.808),(-.006,.769),(.025,.808),(-.006,.846))],
               .0018,RUSSET,6,True,axis=(0,1,0))

    # Worn grain, overlapping dark hide, waxed thread and dulled bands.
    rng=Random(875)
    m.turn(0,0,-.19,[(0,.02),(.022,.026),(.091,.022),(.19,.019),(.48,.022),
                     (.89,.027),(.93,.032),(1.07,.025)],OAK,20)
    for z,r in ((-.192,.026),(-.14,.024),(.088,.024),(.111,.022),(.611,.028),
                (.699,.030),(.725,.033),(.876,.031)):
        m.turn(0,0,z,[(0,r-.001),(.003,r+.002),(.012,r+.002),(.016,r-.001)],IRON,20)
        m.turn(0,0,z+.005,[(0,r+.0021),(.001,r+.0028),(.004,r+.0021)],TARNISH,20)
    for i in range(12):
        m.turn(0,0,-.127+i*.017,[(0,.021),(.003,.024),(.015,.024),(.019,.021)],HIDE,16)
    for i in range(6):
        z=.625+.012*i
        m.turn(0,0,z,[(0,.026),(.002,.029),(.01,.029),(.014,.026)],HIDE,18)
        for a in (3.83,4.04):
            m.tube([(.029*cos(a+t),.029*sin(a+t),z+.001+t*.058) for t in (0,.08,.15)],
                   .0012,CORD,5,axis=(1,0,0))
    for i in range(29):
        a=rng.uniform(0,tau)
        z=rng.uniform(.145,.518)
        h=rng.uniform(.016,.089)
        path=[]
        for j in range(6):
            p=z+h*j/5
            r=.019+.003*p/.29 if p<.29 else .022+.005*(p-.29)/.41
            u=a+.022*sin(29*p+a)
            path.append((r*cos(u),r*sin(u),p))
        m.tube(path,[.00016,.00049,.00066,.00061,.0004,.00018],
               rng.choice(('94_133_92_52','94_58_39_26')),4)
    m.p=[tuple(ORIGIN+ACROSS*x+NORMAL*y+AXIS*z) for x,y,z in m.p]
    return m.finish('ValeHeadsmanRegalia')


def preview(ob,path):
    """Pack the two painted faces into the editable Blender portrait."""
    import bpy
    image=bpy.data.images.load(str(path))
    image.colorspace_settings.name='Non-Color'
    image.alpha_mode='CHANNEL_PACKED'
    image.pack()
    mesh=ob.data
    uv=mesh.uv_layers.new(name='Court patina')
    for loop in mesh.loops:
        p=mesh.vertices[loop.vertex_index].co-ORIGIN
        u=.12+p.dot(ACROSS)+(.5 if p.dot(NORMAL)>0 else 0.)
        uv.data[loop.index].uv=(u,1.-(p.dot(AXIS)-.54)/.6)
    for mat in mesh.materials:
        code,r,g,b=map(int,mat.name.split('_'))
        base=tuple((v/255.)**2.2 for v in (r,g,b))+(1.,)
        mat.diffuse_color=base
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        surface=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        surface.inputs['Base Color'].default_value=base
        if code not in (91,92,93):
            continue
        surface.inputs['Metallic'].default_value=.64
        def node(kind,x,y):
            n=nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        coord=node('UVMap',-1200,100)
        coord.uv_map=uv.name
        tile=node('TexImage',-995,100)
        tile.image=image
        link(coord.outputs[0],tile.inputs[0])
        channels=node('SeparateColor',-680,100)
        link(tile.outputs[0],channels.inputs[0])
        patina=node('MixRGB',-480,100)
        patina.inputs[1].default_value=base
        patina.inputs[2].default_value=(.085,.028,.011,1.)
        link(channels.outputs[0],patina.inputs[0])
        stain=node('MixRGB',-245,100)
        stain.inputs[2].default_value=(.071,.005,.002,1.)
        link(channels.outputs[1],stain.inputs[0])
        link(patina.outputs[0],stain.inputs[1])
        link(stain.outputs[0],surface.inputs['Base Color'])
        link(tile.outputs[1],surface.inputs['Roughness'])
        bump=node('Bump',-235,-210)
        bump.inputs['Distance'].default_value=.00065
        link(tile.outputs[1],bump.inputs['Height'])
        link(bump.outputs[0],surface.inputs['Normal'])
