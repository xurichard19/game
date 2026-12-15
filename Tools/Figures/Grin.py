"""A static expression study on the existing Watchman portrait mesh."""
from math import sin,cos,exp,tanh,pi
from random import Random
import Characters as c
from Characters import V, clip, b, np

def strain(x,y,z):
    # The deformation field is in head-local millimetres. Apply it to the
    # short facial hairs too, so they travel with the upper lip and chin.
    x*=1000;y*=1000;z*=1000
    a=abs(x)
    if y>-84:return x/1000,y/1000,z/1000
    q=clip((-y-84)/40)
    def g(i,w):return exp(-(i/w)**2)
    oral=q*g(z+71,24)
    center=clip(1-(a/25)**4)
    split=tanh((z+71.87)/(.17+1.5*(a/22)**8))
    # Upward pull at the outer corners, lift the cheeks under the lower lids.
    dx=.52*x*oral*exp(-(a/33)**3)
    dy=oral*(3.6*g(a-23,7)-2.5*g(a-37,10)+1.7*g(a,17))
    dz=oral*((11.4+.048*x)*g(a-24,13)+center**.55*(6.5*split-1.5))
    dy+=q*(-5.0*g(a-42,13)*g(z+30,16)+2.35*g(a-26+(z+43)*.55,3.7)*g(z+44,19))
    dz+=q*(3.7*g(a-41,16)*g(z+28,16)-4.6*g(z+95,12)*g(a,25))
    # Eyelid separation and arched brow. Preserve the outer canthi.
    w=q*exp(-((a-29.3)/13.7)**4)*g(z+2,12)
    dz+=w*(3.49*tanh((z+3.7)/.95)+1.26)
    dy+=w*(1.1+1.3*g(z-1,3))
    brow=g(a-34,16)*g(z-15,11)*q
    dz+=brow*(7.75+.048*x)-1.9*q*g(a-12,8)*g(z-16,12)
    dy+=q*(-2.1*brow+.53*sin(.88*z+.008*x*x)*g(z-33,10)*g(a,37))
    return ((x+dx)/1000,(y+dy)/1000,(z+dz)/1000)

def grin():
    rand=Random(761)
    head=next(a for a in c.col.objects if a.name.startswith('Visage'))
    parent=head.parent
    parent.rotation_euler.x=.074
    parent.rotation_euler.z=-.096
    for pt in head.data.vertices:pt.co=strain(*pt.co)
    # Relax the abrupt crease between the cheeks and the mouth corners.
    group=head.vertex_groups.new(name='Dimple')
    for p in head.data.vertices:
        x,y,z=p.co
        if y<-.10:
            weight=exp(-((abs(x)-.034)/.008)**2-((z+.059)/.009)**2)
            if weight>.001:group.add([p.index],weight,'REPLACE')
    m=head.modifiers.new('Lip corners','SMOOTH');m.vertex_group=group.name;m.factor=.63;m.iterations=6
    # Cut only the inside of the smile so the projected cheek texture cannot
    # bridge the lip opening in the wider pose.
    verts=[];faces=[];N=48
    for i in range(65):
        t=(i-32)/32
        x=t*30.6
        center=-71.7+.0112*x*x+.045*x
        half=(.04+6.5*max(0,1-t**4)**.65)
        for j in range(N):
            a=j*2*pi/N
            verts.append((.001*x,-.131+.045*cos(a),.001*(center+half*sin(a))))
            if i:
                k=i*N+j;l=i*N+(j+1)%N
                faces.append((k-N,l-N,l,k))
    faces.extend([tuple(reversed(range(N))),tuple(range(N*64,N*65))])
    tool=c.mesh('Smile recess',verts,faces,c.skin,parent)
    tool.display_type='WIRE';tool.hide_render=True;tool.hide_select=True;tool.hide_set(True)
    cut=head.modifiers.new('Parted lips','BOOLEAN');cut.operation='DIFFERENCE';cut.solver='EXACT';cut.object=tool
    bevel=head.modifiers.new('Vermilion edge','BEVEL');bevel.width=.00042;bevel.segments=3
    for ob in list(c.col.objects):
        if ob.parent!=parent:continue
        if ob.name.startswith(('Brow hairs','Silver strands','Hair fibres')):
            for sp in ob.data.splines:
                root=sp.points[0].co
                if abs(root.x)>.065 or root.y>-.113:continue
                x,y,z=root[:3]
                for p in sp.points:
                    v=p.co
                    if z<-.035:
                        # A moustache pulls away from the incisors.
                        xx,yy,zz=strain(*v[:3])
                        if z>-.075:
                            if abs(x)>.021: yy+=.029*clip((abs(x)-.021)*124)
                            if abs(x)<.025: yy-=.002
                            zz=max(zz,-.062+.006*(xx/.04)**2)
                        p.co=(xx,yy,zz,1)
                    else:
                        p.co=(*strain(*v[:3]),1)
        elif ob.name.startswith(('Eye','Hazel','Pupil')):
            s=1 if ob.location.x>0 else -1
            ob.location=(s*.02931,-.1259,-.0004)
            if ob.name.startswith('Eye'):ob.scale=(.01395,.01395,.01395)
            else:
                ob.location.x+=(-.00054-s*.00025)
                ob.location.z+=.00034
                if ob.name.startswith('Pupil'):
                    ob.location.y-=.01432;ob.scale=(.00274,.00055,.00274)
                else:
                    ob.location.y-=.01341;ob.scale=(.00531,.00112,.00531)
    rim=c.material('Limbal ring',(.019,.014,.01),70,.39)
    amber=c.material('Amber iris',(.084,.049,.018),121,.27,0,.64)
    glint=c.material('Window reflection',(.76,.841,.92),1,.18)
    bs=glint.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(.75,.85,1,1)
    bs.inputs['Emission Strength'].default_value=1.15
    for a in list(c.col.objects):
        if a.name.startswith('Hazel'):
            x,y,z=a.location
            a.data.materials[0]=amber
            c.ball('Dark rim',(x,y+.00015,z),(.00568,.00085,.00568),rim,parent)
            c.ball('Catchlight',(x-.00153,y-.00123,z+.00162),(.00052,.00019,.00048),glint,parent)
            c.ball('Pin light',(x+.00257,y-.00097,z+.00098),(.00027,.00019,.00026),glint,parent)
        elif a.name.startswith('Eye'):
            a.data.materials[0]=c.material('Sclera in shadow',(.30,.243,.217),130,.38,0,.127)
    enamel=c.material('Aged enamel',(.555,.453,.331),168,.32,0,.145)
    gum=c.material('Gingiva',(.139,.034,.024),218,.42)
    throat=c.material('Mouth shadow',(.011,.002,.0011),80,.8)
    # Two tapered arches enamelled individually. Avoid a single white bar.
    for j in range(2):
        for side in [-1,1]:
            widths=([7.85,6.85,6.2,5.9,5.8],[5.42,5.9,6.1,5.6,5.35,5.4])[j]
            edge=.13
            for i,w in enumerate(widths):
                x=edge+w/2;edge+=w
                y=-144.2+.011*x*x+.000016*x**4+1.45*j
                z=-71.1+.0087*x*x+.042*side*x+rand.uniform(-.52,.52)
                h=(10.7 if not j else 9.3)-.33*i
                h*=rand.uniform(.95,1.08)
                z+=(1 if not j else -1)*(.13+h*.5)
                tooth=c.ball('Upper enamel' if not j else 'Lower enamel',(side*x*.001,y*.001,z*.001),
                    ((w*.50-.05)*.001,.00295,h*.0005),enamel,parent)
                for p in tooth.data.vertices:
                    for k in range(3):
                        t=p.co[k];p.co[k]=np.sign(t)*abs(t)**(.50 if k==2 else .66)
                    p.co.x*=1-.096*(1 if not j else -1)*p.co.z
                tooth.rotation_euler.y=rand.uniform(-.078,.078)
                tooth.rotation_euler.z=side*(.024*x+rand.uniform(-.04,.04))
        path=[]
        for x in np.linspace(-32,32,49):
            path.append((x*.001,(-139+.014*x*x+.00002*x**4)*.001,(-71.1+.0087*x*x+.042*x+(10 if j==0 else -10))*.001))
        c.lines('Gum',[path],.0026,gum,parent)
    c.ball('Oral cavity',(0,-.127,-.068),(.029,.012,.013),throat,parent)

