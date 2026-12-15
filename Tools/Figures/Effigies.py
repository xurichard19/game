"""Greywater sculpt studies, revision III. Run from the project root in Blender."""
import sys
from pathlib import Path
from math import sin, cos, pi, exp, sqrt, tanh
sys.path.insert(0, str(Path(__file__).resolve().parent))
import Characters as c
import Refine as study
from Characters import b, np, V, clip, stone, mesh, grid, sc, out
from mathutils.bvhtree import BVHTree

def marble():
    # Metric mapping in world space keeps veins continuous across carved parts.
    nodes=stone.node_tree.nodes
    link=stone.node_tree.links.new
    nodes.clear()
    def node(t,x,y):
        n=nodes.new("ShaderNode"+t);n.location=(x,y)
        return n
    geo=node("NewGeometry",-1460,180)
    pos=geo.outputs["Position"]
    def noise(feed,x,y,scale,detail=4):
        n=node("TexNoise",x,y)
        link(feed,n.inputs["Vector"])
        n.inputs["Scale"].default_value=scale
        n.inputs["Detail"].default_value=detail
        return n
    def vector(a,b,op,x,y):
        n=node("VectorMath",x,y);n.operation=op
        link(a,n.inputs[0])
        if type(b)==tuple:n.inputs[1].default_value=b
        else:link(b,n.inputs[1])
        return n.outputs[0]
    def ramp(feed,x,y,keys):
        n=node("ValToRGB",x,y)
        n.color_ramp.elements.remove(n.color_ramp.elements[1])
        for i,(k,value) in enumerate(keys):
            e=n.color_ramp.elements.new(k) if i else n.color_ramp.elements[0]
            e.position=k;e.color=(*value,1)
        link(feed,n.inputs[0]);return n.outputs[0]
    def mix(a,b,q,x,y,op='MULTIPLY'):
        n=node('MixRGB',x,y);n.blend_type=op
        link(a,n.inputs[1]);link(b,n.inputs[2])
        if isinstance(q,float):n.inputs[0].default_value=q
        else:link(q,n.inputs[0])
        return n.outputs[0]
    warped=vector(pos,vector(noise(pos,-1270,450,11,6).outputs[1],(.069,.087,.076),'MULTIPLY',-1060,540),'ADD',-860,540)
    v=node("TexVoronoi",-659,540);v.feature='DISTANCE_TO_EDGE'
    v.inputs['Scale'].default_value=10.6;link(warped,v.inputs[0])
    web=ramp(v.outputs[0],-430,540,[(0,(.27,.21,.18)),(.004,(.45,.36,.33)),(.013,(.84,.79,.76)),(.041,(1,1,1))])
    vein=noise(warped,-650,105,4.8,5)
    veins=ramp(vein.outputs[0],-430,174,[(.28,(.55,.511,.473)),(.397,(.63,.58,.54)),(.402,(.45,.407,.374)),(.416,(.6,.574,.545)),(.664,(.733,.71,.674))])
    weight=ramp(noise(pos,-920,-277,8).outputs[0],-660,-230,[(.32,(.04,)*3),(.6,(.45,)*3)])
    base=mix(veins,web,weight,-125,357)
    grain=noise(pos,-620,-550,565,3)
    pores=ramp(grain.outputs[0],-380,-470,[(.226,(.15,.135,.104)),(.316,(.85,.81,.78)),(.595,(1,1,1))])
    base=mix(base,pores,.64,90,340)
    ao=node("AmbientOcclusion",-190,-90);ao.inputs['Distance'].default_value=.043;ao.samples=4
    base=mix(base,ao.outputs['Color'],.31,304,364)
    bumps=node('Bump',279,-158)
    link(mix(pores,web,.28,-70,-460),bumps.inputs['Height'])
    bumps.inputs['Distance'].default_value=.00048
    bumps.inputs['Strength'].default_value=.34
    p=node('BsdfPrincipled',525,251);p.name='Principled BSDF'
    link(base,p.inputs['Base Color']);link(bumps.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=.56
    p.inputs['Subsurface Weight'].default_value=.036
    p.inputs['Subsurface Scale'].default_value=.004
    p.inputs['Subsurface Radius'].default_value=(1,.92,.84)
    link(p.outputs[0],node('OutputMaterial',840,200).inputs[0])

def hand(v,g,s,wrist,forward,palm,rage):
    # Express the rest hand in an anatomical frame. Rearticulate each ray
    # around its own knuckles instead of shearing the whole hand.
    def unit(x):return x/np.linalg.norm(x)
    def frame(f,p):
        f=unit(f);a=unit(np.cross(p,f))*s
        return np.stack([a,f,np.cross(f,a)*s],axis=1)
    def joint(k):
        return v[np.unique(g['joint-'+('l-' if s==1 else 'r-')+k])].mean(0)
    start=joint('hand')
    ph=np.array([[joint(f'finger-{i}-{j}')-start for j in range(1,5)] for i in range(1,6)])
    axis=unit(ph[1:,0].mean(0)); thumbside=ph[1,0]-ph[4,0]
    B=frame(axis,s*np.cross(axis,thumbside))
    a=(v-start)@B;ph=ph@B
    x,y,z=a.T
    mask=(y>-.107)&(y<.24)&(abs(z)<.076)&(abs(x)<.108)&(v[:,0]*s>.32)
    ids=np.where(mask)[0];pts=a[ids]
    weights=[];bends=[]
    for i,Q in enumerate(ph):
        if i==0:
            weights.append(np.full(len(ids),-.0018))
            bends.append(pts)
            continue
        dist=np.full(len(ids),1.)
        for k in range(3):
            e=Q[k+1]-Q[k]
            near=np.clip(((pts-Q[k])@e)/(e@e),0,1)
            dist=np.minimum(dist,np.linalg.norm(pts-Q[k]-near[:,None]*e,axis=1))
        # Bend and taper toward individual distal joints.
        x0,y0,z0=pts.T
        u=np.clip((y0-Q[0,1])/(Q[-1,1]-Q[0,1]),0,1.18)
        taper=np.clip(u*2.8,0,1)
        new=pts.copy()
        if rage:
            new[:,0]+=(2.6-i)*.009*taper*u
            new[:,1]+=(.033-.004*i)*taper*u
            new[:,2]+=(.065+.008*sin(6*i+2*s))*taper*u**2-.024*taper*u
        else:
            new[:,0]-=(2.6-i)*.006*u
            new[:,2]+=-.012*u**2
        weights.append(.011-dist)
        bends.append(new)
    w=np.exp(np.array(weights)*460);w/=w.sum(axis=0)
    a[ids]=(w[:,:,None]*np.array(bends)).sum(axis=0)
    tip=frame(np.array(forward),np.array(palm))
    # Round the junction from palm into wrist and hide the section at the base.
    a[:,2]*=1.11
    a[:,(0,2)]*=(1-.84*np.clip((-a[:,1]-.004)/.049,0,1))[:,None]
    mask &= a[:,1]>-.057
    a[:,0]*=1.07
    a[:,1]*=1.09 if rage else .98
    return c.part('Reaching fingers' if rage else 'Open palm',a@tip.T+np.array(wrist),g,mask,stone,sub=2)

def sleeves(v,g,s,rage):
    if not rage:
        shoulder=V((.157*s,0,1.276));elbow=V((s*.217,-.075,1.064))
        wrist=V((s*.265,-.274,1.016-.009*s))
        direction=(s*.68,-.465,-.58);palm=(-s*.06,-.53,.96)
    elif s<0:
        shoulder=V((-.158,-.232,1.117));elbow=V((-.243,-.477,.993))
        wrist=V((-.124,-.758,1.047));direction=(.21,-.997,.01);palm=(-.08,.17,-1)
    else:
        shoulder=V((.149,-.197,1.084));elbow=V((.265,-.151,.896))
        wrist=V((.389,-.372,.848));direction=(.51,-.64,-.61);palm=(-.69,.63,-.45)
    hand(v,g,s,wrist,direction,palm,rage)
    fore=(wrist-elbow).normalized()
    # Continuous stone at the carpus where the bent hand meets the arm.
    c.ball("Wrist",wrist-fore*.012,(.0275,.0275,.0275),stone)
    c.ball("Elbow",elbow,(.066,.063,.067),stone)
    c.tube('Carved forearm',[(*(elbow.lerp(wrist,t)),r) for t,r in [(0,.046),(.18,.053),(.35,.05),(.55,.041),(.85,.030),(.98,.026),(1.025,.023),(1.064,.01),(1.078,.001)]],stone,5,.02)
    # Loft a single folded sleeve from shoulder to elbow. Tilt the weft
    # and gather its lower edge along the underside of the forearm.
    rows=[]
    stations=study.smooth([(*(shoulder+V((-.096*s,0,-.016))),.022),(*(shoulder+V((-.028*s,0,-.001))),.077),(*shoulder,.079),
                           (*shoulder.lerp(elbow,.32),.079),(*shoulder.lerp(elbow,.63),.076),(*shoulder.lerp(elbow,.865),.081),
                           (*elbow,.081),(*elbow.lerp(wrist,.27),.078),(*elbow.lerp(wrist,.53),.068),(*elbow.lerp(wrist,.72 if not rage else .60),.059)],13)
    axis=V((0,-1,0))
    for i,p in enumerate(stations):
        t=i/(len(stations)-1);centre=V(p[:3])
        tang=(V(stations[min(i+1,len(stations)-1)][:3])-V(stations[max(i-1,0)][:3])).normalized()
        second=tang.cross(axis).normalized();axis=second.cross(tang).normalized()
        row=[]
        for a in np.arange(144)*pi/72:
            normal=axis*cos(a)+second*sin(a)
            crease=sin(3*a+6*t)+.55*sin(7*a+2*t)
            cross=50*t+.89*crease+.82*sin(a+9*t)
            high=sin(13*a+2*crease+4*t)+.33*sin(26*a+4*crease+8*t)
            r=p[3]*(1+.135*high*(1-.73*t)+(.085*sin(cross)+.026*sin(2*cross+.55))*clip((t-.35)*4)+.045*sin(5*a-4*t))
            sag=max(0,-normal.z)**1.7*clip((t-.41)*3.1)
            point=centre+normal*r+V((0,0,-sag*(.049 if not rage else .019)))
            point+=tang*(.005*sin(a*5+2*t)+.011*sin(a*2+t))*t
            row.append(point)
        rows.append(row)
    # Return the final rings into the arm, avoiding a hollow sleeve edge.
    for shrink in (.94,.78,.54,.32):
        rows.append([centre+(p-centre)*shrink+fore*(shrink-.82)*.018 for p in rows[len(stations)-1]])
    garment=grid('Gathered sleeve',rows,stone);garment.modifiers.new('Selvedge','SOLIDIFY').thickness=.006
    # Broad hanging mantle draping from the elbow, its hem is free.
    rows=[]
    for j in range(72):
        t=j/71;row=[]
        for a in np.arange(160)*pi/80:
            w=.072-.023*t+.018*sin(pi*t)
            phi=10*a+sin(5*a+t*5)+3*t
            fold=1+.171*sin(phi)+.058*sin(2*phi+.8)+.091*sin(a*4-4*t)+.064*sin(33*t+3*a)*exp(-t*4)
            hem=(.484 if not rage else .165)+.043*cos(a)+.031*sin(a*3)+.026*sin(a*2)
            origin=elbow.lerp(wrist,.30+.175*cos(a))
            x=origin.x+s*(.02*sin(4*t)-.029*t)+sin(a)*w*fold
            y=origin.y+.05*t-cos(a)*w*fold
            z=origin.z+.028-t*hem+.013*sin(a*5)*t
            row.append((x,y,z))
        rows.append(row)
    fall=grid('Mantle cascade',rows[::-1],stone);fall.modifiers.new('Stone thickness','SOLIDIFY').thickness=.004


def carve_head(v,g,rage,test=False,weeping=False):
    pursuit=rage
    if weeping:
        # Use exactly the same eyelids, cheek and mouth sculpt as Benediction.
        rage=False
    if test:
        c.locks=lambda parent,male:None
    else:
        from Tresses import tresses
        c.locks=lambda parent,male:tresses(parent,pursuit)
    # Extend the warped mouth with a sculpted lip and recessed lining.
    study.face(v,g,False,rage,(0,-.31 if pursuit else 0,1.335 if pursuit else 1.511),open_eyes=weeping)
    head=next(a for a in c.col.objects if a.name.startswith('Visage'))
    parent=head.parent
    parent.rotation_euler=(.005,-.038,-.059) if rage else (.195,.287,.213)
    if weeping:parent.rotation_euler=(.068,-.047,.032)
    for a in list(c.col.objects):
        if a.name.startswith(('Incisor','Eye','Palate')):b.data.objects.remove(a,do_unlink=True)
    head.modifiers[0].levels=2
    # Sculpt at the first two subdivision levels. Preserve other parts and the gaze pivot.
    c.b.context.view_layer.objects.active=head
    b.ops.object.modifier_apply(modifier=head.modifiers[0].name)
    d=head.data
    att=d.attributes['Chisel mask']
    for pt in d.vertices:
        x,y,z=pt.co
        a=abs(x)
        q=clip((-y-.074)*28)
        if q==0:continue
        def ridge(center,w):return exp(-((z-center)/w)**2)
        def width(cx,w):return exp(-((a-cx)/w)**2)
        if not rage:
            # Keep the nose, lips and jaw identical for both expressions.
            pt.co.y+=q*(-.0025*ridge(-.004,.008)*width(.028,.012)
                         -.0028*ridge(.016+.003*sin(70*a),.005)*width(.029,.019)
                         -.0043*ridge(-.022,.031)*width(.0,.008)
                         -.0045*ridge(-.055,.005)*width(.007,.014)
                         -.0031*ridge(-.065,.004)*width(.0,.015)
                         +.0024*ridge(-.072,.0035)*width(0,.013)
                         -.002*ridge(-.017,.013)*width(.046,.017))
            pt.co.z+=q*(.0006*width(.02,.006)*ridge(-.06,.009)-.003*ridge(-.099,.012))
            pt.co.x*=1-.083*q*ridge(-.068,.026)
            att.data[pt.index].value=.41*q*clip((.066-a)*70)*clip((z+.104)*60)*clip((.075-z)*60)
            if weeping and -.014<z<.018 and abs(a-.029)<.022:
                weight=q*exp(-((a-.029)/.014)**4)*ridge(.003,.008)
                pt.co.z+=.0025*weight*(.5+.5*tanh((z+.001)/.0012))
                att.data[pt.index].value*=1-.9*weight
        else:
            # Sharpen the orbital rim and lift the inner brow in grief.
            pt.co.y+=q*(.003*ridge(.004,.01)*width(.031,.018)
                         -.006*ridge(.034-.46*a,.007)*width(.031,.024)
                         +.0035*ridge(.044-.47*a,.004)*width(.032,.02)
                         -.004*ridge(-.018,.008)*width(.045,.013)
                         +.004*ridge(-.039,.013)*width(.043,.012)
                         +.0017*sin(z*664+a*294)*width(.034,.017)*ridge(-.012,.008)
                         -.003*ridge(-.025,.038)*width(.002,.007)
                         +.0019*sin(715*a-25*z)*ridge(.037,.016)*width(.005,.01))
            pt.co.x*=1-q*(.14*ridge(-.109,.048)*clip((a-.016)*52)+.115*ridge(-.161,.027))
            pt.co.z-=.013*q*ridge(-.17,.038)
    uv=d.uv_layers.active
    for l in d.loops:
        x,y,z=d.vertices[l.vertex_index].co
        if rage:
            X=1609+x*(1420+500*clip(-z*16))
            Y=547-z*(1570 if z>0 else 1720)
        else:
            X=1632+1680*x+673*z
            Y=157+677*x-1740*z
        uv.data[l.index].uv=(X/1774,1-Y/887)
    # Tuck the base of the cranium into the narrowing throat.
    for pt in d.vertices:
        x,y,z=pt.co
        w=clip((-z-.068)*24)*clip((y+.123)*27)
        pt.co.x*=1-.84*w
        pt.co.y+=(-.03-y)*.72*w
        if rage:
            # Keep the original commissures and buccal folds inside the recess.
            f=exp(-((z+.095)/.014)**2)*exp(-((abs(x)-.022)/.009)**4)
            if y<-.093:
                pt.co.x*=1-.075*f
            if z<-.12 and y>-.119:
                pt.co.x*=1-.57*clip((-z-.12)*26)
    d.update()
    # Relax angular transitions underneath the cheek and across the front of the neck.
    if rage:
        jaw=head.vertex_groups.new(name='Jaw transition')
        for p in d.vertices:
            x,y,z=p.co
            w=clip((-z-.025)*33)*clip((abs(x)-.016)*105)
            if w>.001:jaw.add([p.index],w,'REPLACE')
        relax=head.modifiers.new('Smooth cheek','SMOOTH')
        relax.vertex_group=jaw.name;relax.factor=.72;relax.iterations=14
        head.modifiers.move(len(head.modifiers)-1,0)
    tree=BVHTree.FromPolygons([p.co for p in d.vertices],[p.vertices[:] for p in d.polygons])
    def shell(x,z):
        p=tree.ray_cast((x,-.25,z),(0,1,0))[0]
        return p.y if p else -.12
    def eyelid(side):
        # A carved edge runs through both canthi at the join of the lids.
        rows=[]
        for j in range(27):
            t=j/26;row=[]
            for u in np.linspace(-1,1,52):
                x=.029+.019*u
                k=(1-u*u)
                z=-.004+.0004*u-.003*k
                back=-.13+.005*u+.007*u*u
                y=back+.013*t*t-.0021*sin(pi*t)*k+.002*u*u
                row.append((side*x,y,z+.016*t*k+.003*t))
            rows.append(row)
        o=grid('Upper lid',rows if side>0 else rows[::-1],stone,parent,sub=1,closed=False)
        o.modifiers.new('Eyelid edge','SOLIDIFY').thickness=.0007
        lash=[]
        for x,y,z in rows[0]:
            u=(abs(x)-.029)/.019
            lash.append((x,y-.0005,z,.84*max(0,1-u*u)**.7))
        c.lines('Lid margin',[lash],.00058,stone,parent)
    for side in (-1,1):
        if rage:
            o=c.ball('Blind eye',(side*.0286,-.1018,.001),(.0156,.0142,.0137),stone,parent)
            c.ball('Carved glint',(side*.0286,-.1161,.001),(.00135,.00095,.00135),stone,parent)
        elif weeping:
            eye=c.ball('Open marble eye',(side*.02885,-.1129,0),(.0154,.015,.0146),stone,parent)
            eye.modifiers.new('Polished marble','SUBSURF').levels=1
        else:
            eyelid(side)
            c.ball('Closed lid',(side*.0288,-.112,-.002),(.016,.014,.011),stone,parent)
    if rage:
        tool=next(a for a in c.col.objects if a.name.startswith('Negative'))
        tool.scale=(.0205,.054,.0505);tool.location=(0,-.125,-.101)
        # Rise from the surface at the edge of the oval, then turn into the vault.
        rows=[]
        for offset,depth in [(.006,.006),(.004,.002),(.003,.0003),(.0017,-.0009),(0,-.0018),(-.001,-.0014),(-.0016,.001),(-.002,.009),(-.003,.022),(-.003,.034)]:
            row=[]
            for a in np.arange(128)*pi/64:
                x=(.0205+offset)*sin(a);z=-.101+(.0505+offset)*cos(a)
                y=shell(x,z)+.00034*sin(17*a)
                if y>-.105:y=-.133+.008*abs(sin(a))
                w=exp(-((z+.094)/.015)**2)
                y=y*(1-w)+w*(-.137+.014*(x/.028)**2)
                row.append((x,y+depth,z))
            rows.append(row)
        lip=stone.copy();lip.name='Marble | shadow in the folds'
        n=lip.node_tree.nodes;bs=n.get('Principled BSDF')
        dark=n.new('ShaderNodeHueSaturation');dark.inputs['Value'].default_value=.52;dark.location=(270,640)
        lip.node_tree.links.new(bs.inputs[0].links[0].from_socket,dark.inputs['Color'])
        lip.node_tree.links.new(dark.outputs['Color'],bs.inputs[0])
        grid('Screaming lip',rows,lip,parent)
        lining=c.material('Marble in deep recess',(.074,.069,.061),15,.82)
        c.ball('Vault',(0,-.092,-.101),(.021,.009,.055),lining,parent)
        for i in range(-3,4):
            for j in range(2):
                x=i*.00425+.00035*sin(i*19+j)
                z=-.101+(-1 if j else 1)*(.040-.00075*i*i+.00045*sin(i*4+j))
                y=-.134+.00049*i*i+j*.00565
                tooth=c.ball('Carved tooth',(x,y,z),(.00215,.0034,.0054),stone,parent)
                for p in tooth.data.vertices:
                    for k in range(3):
                        t=p.co[k];p.co[k]=np.sign(t)*abs(t)**.63
                tooth.rotation_euler.y=.028*i
    # Place the neck independently of the tipped head so it enters the tunic.
    h=.163 if pursuit else 0
    rows=[]
    for z,w,r,y in study.smooth([(1.27,.091,.068,-.013),(1.32,.069,.064,-.018),
                    (1.36,.05,.052,-.028),(1.413,.048,.056,-.031),(1.468,.054,.055,-.034)],10):
        row=[]
        for a in np.arange(96)*pi/48:
            f=.0035*exp(-((abs(a-pi)-2.42+(z-1.35)*3)/.18)**2)
            row.append(((w+f)*sin(a),y-(r+f)*cos(a)-h*(1.74+(z-1.35)*2.7),z-h))
        rows.append(row)
    grid('Throat',rows,stone)
    return parent

def angel(rage,quick=False,weeping=False):
    from Vestments import vestments
    c.start('II   Lament' if rage else 'I   Benediction',.15 if rage else -1.31)
    v,g=c.form(False)
    parent=carve_head(v,g,rage,weeping=weeping)
    if weeping:
        from Teardrops import tears
        tears(parent,legacy=True)
    vestments(rage)
    for s in (-1,1):
        foot=v.copy();foot[:,0]-=s*.062;foot[:,1]-=.018 if s<0 else -.052
        if rage:foot[:,1]-=.143 if s<0 else -.089
        c.part('Foot',foot,g,(s*v[:,0]>0)&(v[:,2]<.19),stone,sub=2)
        sleeves(v,g,s,rage)
        if not quick:
            from Plumage import wings
            wings(s,rage)
    if rage: surge()

def surge():
    # Tip the upper figure into the stride. Keep both feet grounded,
    # feather bases at the scapulae, and the face aimed along the aisle.
    def lean(x,y,z):
        t=np.clip((z-.56)/.35,0,1)
        theta=.225*t*t*(3-2*t)
        Y=y+.094;Z=z-.735
        return x+.043*t, Y*np.cos(theta)-Z*np.sin(theta)-.094, Z*np.cos(theta)+Y*np.sin(theta)+.735
    for ob in c.col.objects:
        if ob.parent!=c.base:continue
        if ob.type=='EMPTY':
            ob.location=lean(*ob.location)
            ob.rotation_euler.x-=.018
        elif ob.type=='MESH':
            if ob.location.length:
                ob.location=lean(*ob.location)
                continue
            d=ob.data
            xyz=np.empty(len(d.vertices)*3,dtype=np.float32)
            d.vertices.foreach_get('co',xyz)
            x,y,z=xyz.reshape((-1,3)).T
            X,Y,Z=lean(x,y,z)
            if d.materials[0].name.startswith('Carrara | chisel'):
                # The primaries sweep backwards, counterbalancing the lunge.
                X=x*1.049+.043
                Y=y-.075*np.clip((z-.9)/.32,0,1)
                Z=z-.053*np.exp(-((z-1.08)/.27)**2)
            xyz=np.column_stack((X,Y,Z)).astype(np.float32)
            d.vertices.foreach_set('co',xyz.ravel())
            d.update()


def point_camera(cam,where,target,width):
    cam.location=where;c.aim(cam,target);cam.data.type='ORTHO';cam.data.ortho_scale=width

def studio(draft):
    # A continuous studio sweep keeps the horizon out of portrait frames.
    profile=[(-12,0),(1.15,0)]
    profile.extend((1.15+2.25*sin(t),2.25*(1-cos(t))) for t in np.linspace(.025,pi/2,50))
    profile.append((3.4,10))
    path=[(x,y,z) for y,z in profile for x in (-20,20)]
    stage=b.data.meshes.new('Basalt sweep')
    stage.from_pydata(path,[],[(i,i+1,i+3,i+2) for i in range(0,len(path)-2,2)])
    stage.materials.append(c.material('Basalt',(.058,.06,.066),1.7,.9,0,.15))
    for p in stage.polygons:p.use_smooth=True
    sc.collection.objects.link(b.data.objects.new('Studio sweep',stage))
    sc.world=b.data.worlds.new('North light');sc.world.color=(.168,.188,.219)
    c.light((-3,-3.5,4.7),277,2.85,(1,.94,.87))
    c.light((3,-2.9,2.3),135,2.8,(.78,.85,1))
    c.light((1.1,1.8,3.7),285,2.25,(1,.95,.88))
    b.ops.object.camera_add()
    cam=sc.camera=b.context.object
    sc.render.engine='CYCLES';sc.cycles.samples=4 if draft else 12
    sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    if '--gpu' in sys.argv and any(d.type=='OPTIX' for d in prefs.devices):
        for d in prefs.devices:d.use=d.type=='OPTIX'
        sc.cycles.device='GPU'
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.render.resolution_percentage=100
    sc.view_settings.look='AgX - Medium High Contrast'
    b.context.preferences.filepaths.save_version=0
    return cam

def render(cam,path,width,height):
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(path)
    b.ops.render.render(write_still=True)

def preview():
    folder=Path.cwd()/'Saved'
    marble()
    angel(False);angel(True)
    cam=studio(True)
    point_camera(cam,(-.27,-8,1.54),(-.60,0,.821),3.065)
    render(cam,folder/'ClothCheck.png',1520,984)
    for x,y,z,name in [(-1.31,0,1.496,'Grace'),(.193,-.44,1.222,'Grief')]:
        point_camera(cam,(x+.91,y-3,z+.12),(x,y-.09,z),.406)
        render(cam,folder/(name+'.png'),640,640)


def watch(peek):
    c.locks=study.curls;c.head=study.face;c.cloth=study.fabric
    c.hair.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.49
    c.watch(peek)
    study.tailoring(peek)
    # Refit a double layer around the collar and narrow the sleeves.
    def lean(x,y,z):
        t=clip((z-.72)/.94) if peek else 0
        return x-.318*t*t,y,z-.04*t*t
    cape=c.material('Wet russet' if peek else 'Wet charcoal',(.076,.041,.03) if peek else (.032,.029,.035),150,.74,0,.42)
    shader=cape.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Sheen Weight'].default_value=.135
    collar=[]
    for a in list(c.col.objects):
        if a.name.startswith('Folded hood'):a.hide_render=True;a.hide_set(True)
        if a.name.startswith('Worn hem') and a.data.splines[0].points[0].co.z>1.2:
            a.hide_render=True;a.hide_set(True)
        if a.name.startswith('Cowl'):
            a.hide_render=True;a.hide_set(True)
        if a.name.startswith('Gathered sleeve'):
            for pt in a.data.vertices:
                x,y,z=pt.co
                pt.co.x-=np.sign(x)*.015*clip((z-1)*7)
                pt.co.y+=.006*sin(87*z+25*x+4*sin(y*22))
        if a.name.startswith('Kirtle'):
            for pt in a.data.vertices:
                x,y,z=pt.co
                pt.co.y+=.004*sin(z*45+24*x)*clip((z-.59)*3)
        if a.name.startswith('Boot'):
            if a.type=='MESH':
                for pt in a.data.vertices:
                    x,y,z=pt.co
                    pt.co.x+=np.sign(x)*.012*clip((-y-.103)*9)
                    pt.co.x+=np.sign(x)*.004*sin(z*148+x*37)*clip((z-.09)*28)
                    pt.co.y-=.009*clip((-y-.099)*9)
                    pt.co.z+=.004*clip((-y-.145)*15)
        if a.name.startswith('Sole'):
            a.scale=(.069,.165,.023)
            for pt in a.data.vertices:pt.co.x+=(1 if a.location.x>0 else -1)*.14*clip(-pt.co.y)
        if a.name.startswith('Crooked sleeve'):
            for p in a.data.vertices:
                if p.co.z>1.308:p.co.z-=.031*clip((p.co.z-1.308)*18)
        if a.name.startswith('Visage'):
            for p in a.data.vertices:
                x,y,z=p.co
                p.co.x*=1-.59*clip((-z-.105)*32)
        if a.name.startswith('Gaze'):
            a.rotation_euler.x+=.065 if peek else .026
            a.rotation_euler.z+=.036
        if a.name.startswith(('Hazel','Pupil')):
            a.location.z-=.00087 if peek else .0013
    # Linen and wool at the neckline cover the shoulder under the rain cape.
    for j,(z,w,d) in enumerate(study.smooth([(1.302,.289,.206),(1.37,.265,.178),(1.438,.205,.154),
                    (1.456,.166,.167),(1.467,.143,.143),(1.501,.119,.13),(1.488,.074,.093),(1.455,.051,.052)],12)):
        row=[]
        for a in np.arange(202)*pi/101:
            u=j/84
            phase=12*a+1.5*sin(4*a+2*u)
            radial=(.012*sin(phase)+.006*sin(23*a+7*u))*(1-u)+.009*sin(37*u+4*a+.94*sin(a*6))
            dz=.018*sin(2*a-13*u)+.011*sin(3*a+9*u)-.034*cos(a)+.005*sin(15*a+7*u)
            dz+=.014*exp(-j*.5)*sin(a*61)
            row.append(lean((w+radial)*sin(a),-(d+radial)*cos(a)-.012,z+dz))
        collar.append(row)
    o=grid('Rain cape',collar,cape)
    o.modifiers.new('Hem','SOLIDIFY').thickness=.005
    lining=[]
    for j,(z,w,d) in enumerate(study.smooth([(1.389,.199,.148),(1.436,.174,.155),(1.462,.15,.161),(1.485,.128,.142),(1.505,.103,.111),(1.505,.058,.062),(1.482,.033,.042)],10)):
        lining.append([lean((w+.006*sin(8*a+j*.19))*sin(a),-(d+.008*sin(5*a+j*.3))*cos(a)-.017,z+.013*sin(3*a+j*.17)+.021*sin(a*2-j*.066)-.018*cos(a)) for a in np.arange(160)*pi/80])
    grid('Fold over collar',lining,cape)
    fibres=[]
    for k in range(3):
        for x,y,z in collar[0]:
            d=study.rand(.004,.021)
            fibres.append([(x,y,z+.002,1),(x+.002,y-.002,z-.53*d,.75),(x+study.rand(-.007,.007),y-.001,z-d,.02)])
    c.lines('Ragged edge',fibres,.00066,cape)
    trim=c.material('Chafed wool',(.099,.074,.056),160)
    c.lines('Hand stitching',[[collar[2][j],collar[2][j+1]] for j in range(0,200,2)],.0009,trim)
    # Fine strands do not need a round, multi-step bevel at scene scale.
    for a in c.col.objects:
        if a.type=='CURVE' and a.data.bevel_depth<.002:
            a.data.bevel_resolution=0;a.data.resolution_u=1


def expression_seams():
    # The neutral head has a longer neck base than the old Lament. Tuck the
    # extra rings into the separate neck without changing the cheeks or jaw.
    for group in sc.collection.children:
        for ob in group.objects:
            if 'Watchman' not in group.name and ob.name.startswith('Visage'):
                for p in ob.data.vertices:
                    w=clip((-p.co.z-.114)/.034)
                    p.co.z+=.031*w
                    p.co.y+=.017*w
            if 'Wynd' in group.name and ob.name.startswith('Crooked sleeve'):
                for p in ob.data.vertices:
                    p.co.z-=.034*clip((p.co.z-1.246)/.065)
            if 'Wynd' in group.name and ob.name.startswith('Kirtle'):
                for p in ob.data.vertices:
                    p.co.z-=.032*clip((p.co.z-1.284)/.07)

def presentation(expressions=False):
    marble()
    angel(False);angel(True,weeping=expressions)
    watch(False);watch(True)
    if expressions:
        from Grin import grin
        grin()
        expression_seams()
    cam=studio(False)
    c.light((3.48,-1.12,2.26),42,.97,(1,.78,.59))
    c.light((4.07,1.48,2.35),113,1.29,(.66,.78,1))
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.use_persistent_data=True
    hero=[]
    def shot(name,eye,look,w,px,h,persp=False):
        camera=cam if not hero else cam.copy()
        if hero:
            camera.data=cam.data.copy()
            sc.collection.objects.link(camera)
        camera.name=name
        point_camera(camera,eye,look,w)
        if persp:
            camera.data.type='PERSP';camera.data.lens=w
        hero.append((name,camera,px,h))
    shot('Figures-v4' if expressions else 'Figures-v3',(.4,-8,1.69),(-.114,-.08,.875),3.93,2400,1266)
    shot('Angels',(-.515,-5.53,1.21),(-.561,-.175,.867),60,2220,1380,True)
    shot('Benediction',(-1.116,-1.34,1.46),(-1.31,-.088,1.473),116,1050,1120,True)
    if expressions:
        shot('Lament',(.285,-1.797,1.25),(.197,-.518,1.257),112,1050,1120,True)
        shot('Grin',(3.47,-2.06,1.563),(3.695,-.126,1.557),182,1050,1120,True)
    else:
        shot('Lament',(.298,-1.797,1.257),(.197,-.518,1.22),104,1050,1120,True)
    shot('Watchman-v3',(1.079,-1.51,1.58),(1.36,-.075,1.566),108,988,1088,True)
    shot('Wynd-v3',(3.376,-2.6,1.372),(3.73,-.11,1.399),103,960,1024,True)
    sc.camera=cam
    sc.render.resolution_x=hero[0][2];sc.render.resolution_y=hero[0][3]
    sc.render.filepath='//'+cam.name+'.png'
    b.ops.object.select_all(action='DESELECT')
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
    b.ops.wm.save_as_mainfile(filepath=str(out/(cam.name+'.blend')),compress=True)
    for name,camera,w,h in hero:
        sc.camera=camera
        if name=='Angels':
            for group in sc.collection.children:
                if 'Watchman' in group.name:group.hide_render=True
        if name in ('Grin','Watchman-v3'):
            for group in sc.collection.children:group.hide_render='Watchman' not in group.name
        if expressions:
            if name in ('Watchman-v3','Benediction'):continue
            if name!='Figures-v4':name=name.removesuffix('-v3')+'-v4'
        render(camera,out/(name+'.png'),w,h)
if __name__=='__main__':
    if '--preview' in sys.argv:preview()
    else:presentation('--expressions' in sys.argv)

