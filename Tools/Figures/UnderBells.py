"""Portrait lighting for the Three Strangers study.

Only the temporary portrait scene uses these distant arches and votives.
Keep each subject fixed under a key light at its own shoulder height.
"""
from math import pi, radians, sqrt, cos, sin
from random import Random
from mathutils import Vector
import bpy as b


def portraits(sc, cast, studio, captions, group, prop, geometry, board, *, close=False):
    rng=Random(7488)
    studio.hide_render = captions.hide_render = True
    chapel=group('Portraits   /   South aisle')
    sc.world.color=(.062,.083,.117)
    sc.view_settings.exposure=-.54
    sc.cycles.max_bounces=4

    def glow(name, rgb, intensity):
        m=b.data.materials.new(name)
        board(m,rgb,intensity)
        m.cycles.emission_sampling='NONE'
        return m

    def lamp(name, location, focus, energy, color, width, height):
        bulb=b.data.lights.new(name,'AREA')
        bulb.size=width
        bulb.shape='RECTANGLE'
        bulb.size_y=height
        bulb.color=color
        bulb.energy=energy
        o=prop(chapel,bulb,location,target=focus)
        return o

    def line(name, paths, size, mat):
        curve=b.data.curves.new(name,'CURVE')
        curve.dimensions='3D'
        curve.bevel_depth=size
        curve.bevel_resolution=2
        curve.use_fill_caps=True
        curve.materials.append(mat)
        for pts in paths:
            s=curve.splines.new('POLY')
            s.points.add(len(pts)-1)
            for p,v in zip(s.points,pts):
                p.co=(*v,1)
        return prop(chapel,curve,(0,0,0))

    def shape(name,pts,material):
        ob=geometry(chapel,name,pts,[tuple(range(len(pts)))],material)
        ob.visible_diffuse=False
        ob.visible_glossy=False
        ob.visible_shadow=False
        return ob

    # Recessed lights of the side aisle. The lead diamonds stay soft and
    # give the plate long highlights. Only the broad windows light the skin.
    sky=glow('Distant leaded glass',(.34,.53,.71),.91)
    rose=glow('Oculus',(.52,.67,.78),.76)
    flame=glow('Candles', (1.,.46,.075),14.)
    wick=glow('Cores', (1.,.81,.34),32.)
    stone=b.data.materials.new('Distant rubble')
    n=stone.node_tree.nodes
    link=stone.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.94
    bs.inputs['Specular IOR Level'].default_value=.15
    noise=n.new('ShaderNodeTexNoise')
    tex=n.new('ShaderNodeTexCoord')
    link(tex.outputs['Object'],noise.inputs[0])
    noise.inputs['Scale'].default_value=2.3
    noise.inputs['Detail'].default_value=6.
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.009,.009,.008,1)
    ramp.color_ramp.elements[1].color=(.107,.114,.117,1)
    link(noise.outputs[0],ramp.inputs[0])
    link(ramp.outputs[0],bs.inputs['Base Color'])
    lead=b.data.materials.new('Dark lead')
    lead.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.011,.014,.018,1)
    geometry(chapel,'Wall', [(-14,4,-.5),(14,4,-.5),(14,4,13),(-14,4,13)],[(0,1,2,3)],stone)
    def arch(x,y,r,bottom,spring):
        span=pi/3
        pts=[(x-r,y,bottom)]
        for i in range(33):
            side=1 if i>16 else -1
            a=(i if i<=16 else 32-i)*span/16.
            pts.append((x+side*r*(2*cos(a)-1),y,spring+2*r*sin(a)))
        return pts+[(x+r,y,bottom)]

    for sign in (-1,1):
        x=sign*1.38
        spring=3.15+.28*sign
        for j in (-1,1):
            u=x+j*.266
            pts=arch(u,3.72,.216,1.428,spring)
            shape('Lancet',pts,sky)
            line('Reveal',[arch(u,3.68,.249,1.395,spring)],.047,stone)
            wires=[]
            for i in range(10):
                z=1.49+i*.172
                for slant in (-1,1):
                    wires.append([(u-.215*slant,3.703,z),(u+.215*slant,3.703,z+.41)])
            for i in range(5):
                wires.append([(u-.22,3.69,1.48+i*.377),(u+.22,3.69,1.48+i*.377)])
            line('Lead lattice',wires,.009,lead)
        for r in (.59,.675,.76):
            line('Orders',[arch(x,4.03-r*.71,r,.5,spring)],.064,stone)
        for j in range(4):
            a=j*pi/2
            xx=x+cos(a)*.138
            zz=spring+.568+sin(a)*.138
            pts=[(xx+.118*cos(i*pi/20),3.72,zz+.118*sin(i*pi/20)) for i in range(41)]
            shape('Quatrefoil',pts[:-1],rose)
            line('Trefoil rim',[pts],.016,stone)
        for j in range(3):
            u=x+sign*(-.845+j*.072)
            line('Shaft',[[(u,3.1+j*.066,-.1),(u,3.1+j*.066,10.)]],.071,stone)
        # A screen of small irregular beeswax lights below the windows.
        for rank in range(2):
            base=1.08+rank*.203
            y=2.27+rank*.26
            span=[(.6*sign,y,base),(1.63*sign,y,base)]
            line('Votive stand',[span,[(1.15*sign,y,base),(1.15*sign,y,-.03)]],.035,lead)
            for j in range(6):
                u=sign*(.69+.126*j+.067*rank+rng.uniform(-.015,.015))
                z=1.27+.21*rank+.21*sin(j*.45)+rng.uniform(-.098,.105)
                line('Socket',[[(u,y,base),(u,y,base+.09)]],.033,lead)
                line('Beeswax',[[(u,y,base+.07),(u,y,z)]],.023,stone)
                for size,mat in ((1.,flame),(.6,wick)):
                    shape('Votive',[(u+size*.015*sin(i*pi/10),y+size*.009,
                                z+.038+size*.038*cos(i*pi/10)) for i in range(20)],mat)
        lamp('Candle bank',(1.03*sign,2.66,1.95),(1.28*sign,3.95,1.68),26,(1.,.32,.066),.7,.28)

    lamp('Night sky',(0,1.53,5.1),(0,3.8,2.6),222,(.47,.62,.83),2.6,2.7)
    # The accent moves up with the tallest subject.
    rigs=[]
    for name,loc,target,power,color,w,h in [
        ('North window',(-1.82,-2.12,2.94),(.1,0,1.33),228,(.95,.92,.85),1.42,2.08),
        ('Recess',(1.97,-1.77,1.3),(.04,0,1.31),66,(.53,.68,.87),1.56,1.9),
        ('Candle rim',(1.29,.74,2.04),(0,-.2,1.43),154,(1.,.548,.249),.36,2.36),
        ('West rim',(-1.42,1.08,2.68),(0,-.1,1.53),272,(.58,.8,1.),.52,2.1),
        ('Pale opening',(.18,-1.81,1.15),(.09,0,1.46),9,(1.,.76,.61),.34,.91)]:
        rigs.append((lamp(name,loc,target,power,color,w,h),loc[2]))

    positions=[
        ('Medicine',.925,(.0,-1.94,.84),(.02,-.02,1.436),57),
        ('Vespers',-.516,(0,-2.93,1.27),(0,0,2.147),60),
        ('The block',-.008,(0,-2.21,1.16),(.0,-.03,1.369),56)]
    if close:
        positions=[
            ('The Watchman',.0,(-.107,-1.812,1.55),(-.216,-.216,1.565),73),
            ('Forgotten vows',-.406,(.0,-2.73,1.952),(.011,-.094,2.34),74),
            ('Hemp and hide',-.223,(.0,-1.92,1.586),(-.007,-.054,1.641),83)]
        lamp('Window slit',(.186,-1.647,1.895),(-.175,-.13,1.794),12.4,(.82,.9,1.),.23,.68)
    hand=lamp('Reflected sky',(.75,-1.06,1.46),(-.05,-.25,1.16),12,(.72,.79,1.),.65,.89)
    for j,(name,yaw,eye,target,lens) in enumerate(positions):
        for i,(col,root) in enumerate(cast):
            col.hide_render=i!=j
        col,root=cast[j]
        root.location.x=0
        # Turn the complete model, independent of the saved turntable action.
        root.delta_rotation_euler.z=-yaw
        hand.hide_render=close or j!=0
        for source,z in rigs:
            source.location.z=z+(.72 if j==1 else .0)
        data=b.data.cameras.new(name)
        data.type='PERSP'
        data.lens=lens
        data.sensor_fit='VERTICAL'
        data.sensor_height=36
        data.dof.use_dof=True
        data.dof.aperture_fstop=(6.3,5.6,6.8)[j] if close else (3.28,3.15,3.02)[j]
        data.dof.aperture_blades=8
        offset=(.042,.123,.089)[j] if close else (.083,.132,.129)[j]
        data.dof.focus_distance=(Vector(target)-Vector(eye)).length-offset
        cam=prop(chapel,data,eye,target=target)
        yield cam
        root.location.x=(-1.30,0,1.30)[j]
        root.delta_rotation_euler.z=0
    for col,root in cast:
        col.hide_render=False
    chapel.hide_render=True
    studio.hide_render=False
