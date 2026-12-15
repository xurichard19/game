"""Generate the editable Greywater character maquettes from project root."""
import bpy as b, random, sys
from pathlib import Path
from math import sin,cos,pi,exp
from mathutils import Vector as V, Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import read, form, np
out=Path.cwd()/'docs/design/characters'
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
rng=random.Random(2403)
def material(name,c,scale=20,rough=.65,metal=0,contrast=.3):
    m=b.data.materials.new(name);m.diffuse_color=(*c,1)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    tex=n.new('ShaderNodeTexCoord');tex.location=(-960,0)
    for j in range(2):
        noise=n.new('ShaderNodeTexNoise');noise.location=(-710,100-360*j)
        noise.inputs['Scale'].default_value=scale if not j else max(scale*5,360)
        noise.inputs['Detail'].default_value=5
        link(tex.outputs['Object'],noise.inputs['Vector'])
        if not j:
            ramp=n.new('ShaderNodeValToRGB'); ramp.location=(-430,100)
            for e,f,t in zip(ramp.color_ramp.elements,[1-contrast,1+contrast],[.32,.68]):
                e.position=t;e.color=(*(v*f for v in c),1)
            if name=='Carrara':
                e=ramp.color_ramp.elements.new(.358);e.color=(.31,.286,.266,1)
            link(noise.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
        else:
            bump=n.new('ShaderNodeBump');bump.location=(-300,-250)
            bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.00065
            link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    return m
stone=material('Carrara',(.68,.63,.565),5,.51,0,.084)
wool=material('Woad and peat',(.047,.04,.042),66,.84,0,.55)
hose=material('Hose',(.027,.023,.022),96)
leather=material('Hide',(.086,.045,.028),28,.49,0,.6)
bronze=material('Bell metal',(.36,.226,.122),30,.39,.8)
hair=material('Chestnut',(.026,.013,.009),75,.33)
grey=material('Strays',(.081,.051,.034),95,.4)
skin=material('Skin',(.33,.165,.114),40,.57)
ivory=material('Sclera',(.46,.37,.32))
black=material('Pupil',(.004,.002,.001),25,.2)
def start(name,x):
    global col,base
    col=b.data.collections.new(name);sc.collection.children.link(col)
    base=b.data.objects.new(name,None);col.objects.link(base);base.location.x=x
def obj(name,d,m,parent=None):
    o=b.data.objects.new(name,d);col.objects.link(o);o.parent=parent or base
    d.materials.append(m)
    for f in getattr(d,'polygons',[]):f.use_smooth=True
    return o
def mesh(name,v,f,m,parent=None,sub=0):
    d=b.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
    o=obj(name,d,m,parent)
    if sub:
        mod=o.modifiers.new('Polish','SUBSURF');mod.levels=1;mod.render_levels=sub
    return o
def grid(name,rows,m,parent=None,sub=1,closed=True):
    N=len(rows[0]);f=[]
    for j in range(len(rows)-1):
        for i in range(N if closed else N-1):
            a=j*N+i;c=j*N+(i+1)%N;f.append((a,c,c+N,a+N))
    return mesh(name,[p for row in rows for p in row],f,m,parent,sub)
def ball(name,p,r,m,parent=None):
    b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16)
    temp=b.context.object;d=temp.data;b.data.objects.remove(temp,do_unlink=True)
    o=obj(name,d,m,parent);o.location=p;o.scale=r
    return o
def lines(name,paths,r,m,parent=None):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
    d.use_fill_caps=True;d.resolution_u=3
    for path in paths:
        s=d.splines.new('NURBS');s.points.add(len(path)-1)
        for p,v in zip(s.points,path):p.co=(*v[:3],1);p.radius=v[3] if len(v)>3 else 1
        s.order_u=min(len(path),3);s.use_endpoint_u=True
    return obj(name,d,m,parent)
def ring(x,y,z,w,h,t):
    lines('Forged loop',[[(x+w*cos(i*pi/16),y,z+h*sin(i*pi/16)) for i in range(33)]],t,bronze)
def clip(x):return max(0,min(1,x))
def cloth(name,keys,m,folds,depth,hem=0,N=192,drag=0):
    rows=[]
    for j in range((len(keys)-1)*5+1):
        k=min(j//5,len(keys)-2);u=j/5-k
        z,w,d,x,y=[a+(c-a)*u for a,c in zip(keys[k],keys[k+1])]
        row=[]
        for a in np.arange(N)*(2*pi/N):
            phase=folds*a+2.05*sin(4*a+z)+sin(9*a-3*z)+drag*z+1.8*sin(z*5+a*3)
            f=1+depth*(sin(phase)+.34*sin(phase*2+.8)+.39*sin(18*z+3*a)+.29*sin(36*z+7*a))
            row.append((x+w*sin(a)*f,y-d*cos(a)*f,z+hem*(.4*sin(7*a)+.35*sin(3*a)+.23*sin(23*a)+.1*sin(55*a))*exp(-j*.25)))
        rows.append(row)
    o=grid(name,rows,m);o.modifiers.new('Turned edge','SOLIDIFY').thickness=.003
    return rows
def tube(name,pts,m,folds=9,depth=.06):
    rows=[];u=V((1,0,0))
    for i,p in enumerate(pts):
        t=(V(pts[min(i+1,len(pts)-1)][:3])-V(pts[max(i-1,0)][:3])).normalized()
        v=t.cross(u).normalized();u=v.cross(t).normalized()
        rows.append([V(p[:3])+(cos(a)*u+sin(a)*v)*p[3]*(1+depth*(sin(a*folds+i*.58)+.5*cos(a*5-i))) for a in np.arange(72)*pi/36])
    return grid(name,rows,m)
neutral,_=read()
def part(name,v,g,mask,m,parent=None,sub=1):
    f=np.array(g['body']);f=f[mask[f].all(1)]
    idx,inv=np.unique(f,return_inverse=True)
    return mesh(name,v[idx].tolist(),inv.reshape(f.shape).tolist(),m,parent,sub),idx
def portrait(o):
    m=skin.copy();m.name='Watchman | facial colour';o.data.materials[0]=m
    uv=o.data.uv_layers.new(name='Portrait')
    att=o.data.attributes.new('Falloff','FLOAT','POINT')
    for i,v in enumerate(o.data.vertices):
        x,y,z=v.co
        att.data[i].value=clip((-y-.092)*29)*clip((.071-abs(x))*66)*clip((z+.118)*70)*clip((.077-z)*45)
    for l in o.data.loops:
        x,y,z=o.data.vertices[l.vertex_index].co
        uv.data[l.index].uv=((1435+1990*x)/1672,1-(166-z*(2110 if z>0 else 2280))/941)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    tex=n.new('ShaderNodeTexImage');tex.location=(-860,600)
    tex.image=b.data.images.load(str(out/'Watchman.png'),check_existing=True);tex.image.pack()
    att=n.new('ShaderNodeAttribute');att.attribute_name='Falloff';att.location=(-450,810)
    mix=n.new('ShaderNodeMixRGB');mix.location=(-190,530)
    p=n.get('Principled BSDF');link(p.inputs[0].links[0].from_socket,mix.inputs[1])
    light=n.new('ShaderNodeHueSaturation');light.location=(-490,550);light.inputs['Value'].default_value=1.62
    link(tex.outputs[0],light.inputs['Color']);link(light.outputs[0],mix.inputs[2]);link(att.outputs['Fac'],mix.inputs[0]);link(mix.outputs[0],p.inputs[0])
def head(v,g,male,rage,pos):
    pivot=b.data.objects.new('Gaze',None);col.objects.link(pivot);pivot.parent=base;pivot.location=pos
    pivot.rotation_euler=(.045 if male else (-.11 if rage else .24),.06 if male else .12,-.04 if male else .06)
    eye=v[np.unique(g['joint-l-eye'])].mean(0)
    vs=v.copy();vs[:,2]-=eye[2]
    x,y,z=neutral.T
    if rage:
        for i,(a,b1,h) in enumerate(neutral):
            if h<.595 or b1>-.04:continue
            q=clip((-b1-.04)/.09)
            sep=.66156+.00016*clip(abs(a)/.014)
            drop=.5-.5*np.tanh((h-sep)/(.007+.021*clip((abs(a)-.019)/.032)**2))
            vs[i,2]-=.081*drop*q*clip((h-.595)/.022)
            vs[i,1]+=.005*drop*q+.008*q*exp(-((h-.728)/.017)**2)+.011*q*exp(-((h-.682)/.016)**2-((abs(a)-.041)/.012)**2)
            vs[i,0]*=1-.205*exp(-((h-.665)/.052)**2)*q
            vs[i,2]+=.022*exp(-((h-.753)/.019)**2-(a/.029)**2)*q
            vs[i,1]+=.0035*sin(442*(h+.36*abs(a)))*exp(-((h-.763)/.024)**2-(a/.042)**2)*q
    o,idx=part('Visage',vs,g,(z>(.554 if rage else .524))&(abs(x)<.116),skin if male else stone,pivot,2)
    if male:portrait(o)
    if rage:
        # Carve the opening across the extended jaw. The cutting tool remains editable.
        tool=ball('Negative | scream',(0,-.132,-.102),(.023,.039,.049),stone,pivot)
        tool.hide_render=True;tool.display_type='WIRE';tool.hide_select=True
        cut=o.modifiers.new('Mouth cavity','BOOLEAN');cut.operation='DIFFERENCE';cut.object=tool;cut.solver='EXACT'
        bevel=o.modifiers.new('Lip','BEVEL');bevel.width=.001;bevel.segments=3
        ball('Palate',(0,-.106,-.103),(.024,.011,.049),material('Shadowed marble',(.007,.006,.005)),pivot)
    for s in [-1,1]:
        cx=s*eye[0];cy=-.125 if male else (-.104 if rage else -.1115)
        ball('Eye',(cx,cy,0),(.0127,.0127,.0127),ivory if male else stone,pivot)
        if male:
            ball('Hazel',(cx,cy-.012,0),(.006,.0017,.006),hair,pivot)
            ball('Pupil',(cx,cy-.013,0),(.003,.001,.003),black,pivot)
    if rage:
        for i in range(-3,4):
            for j in range(2):
                ball('Incisor',(i*.0045,-.134+.00036*i*i,-.062-j*.081+.0006*i*i*(2*j-1)),(.0024,.0035,.0048),stone,pivot)
    if rage:
        for s in (-1,1):
            brows=[]
            for j in range(3):
                brows.append([(s*(.005+.047*t),-.136+.023*t*t-.003*sin(t*pi),.053-.029*t+.0045*j,.67*sin(t*pi)) for t in np.arange(17)/16])
            lines('Furrow',brows,.0034,stone,pivot)
    locks(pivot,male)

def locks(parent,male):
    thick=[];fine=[];fly=[]
    for s in [-1,1]:
        for i in range(34):
            t=i/33;phase=rng.uniform(-1,1);length=rng.uniform(.08,.134) if male else rng.uniform(.18,.31)
            a=.77+t*2.33
            path=[]
            for j in range(28):
                u=j/27;h=pi*.5*min(1,u/.43)
                w=.089 if male else .098
                x=w*sin(a)*sin(h);y=-.054-.113*cos(a)*sin(h)
                z=.12*cos(h)-length*max(0,(u-.43)/.57)
                if not male and t<.32:
                    x=.093*sin(h);y=-.149+.113*t+.027*sin(h)
                    z+=.015*sin(3*h+.45)-.022*exp(-(u/.175)**2)
                wave=(.005 if male else .013)*sin(u*16+phase+5*t)
                x+=wave+.035*max(0,u-.5)
                y+=.009*cos(u*16+phase)+(.026*(1-u) if male else 0)
                if male and t<.12:y+=.024
                path.append((s*x,y,z,(.75+.23*sin(u*13+phase))*clip((1-u)*5)*clip(u*12+.27)))
            thick.append(path)
            for n in range(12 if male else 3):
                dx,dy,dz=[rng.uniform(-1,1)*(.009 if male else .016) for _ in range(3)]
                (fly if n==1 else fine).append([(x+dx+.002*sin(j*.65+n),y+dy,z+dz,r) for j,(x,y,z,r) in enumerate(path)])
    if male:
        for k in range(180):
            x=rng.uniform(-.063,.063);h=rng.uniform(.043,.078)
            fine.append([(x*t+.005*sin(t*8+k),-.041-.119*sin(t*1.37),.123-h*t**3,1-t*.85) for t in np.arange(16)/15])
        for k in range(650):
            x=rng.uniform(-.031,.031);t=abs(x)/.034
            z=rng.uniform(-.103,-.082) if k<330 else rng.uniform(-.054,-.047)-.016*t
            y=-.151+.013*t*t+(.008 if k<330 else 0)
            (fine if k%4 else fly).append([(x,y+.005,z,1),(x*1.08,y-.003,z-.006,.8),(x*1.21,y-.004,z-rng.uniform(.006,.018),.09)])
    lines('Locks',thick,.006 if male else .016,hair if male else stone,parent)
    lines('Strands',fine,.00032 if male else .0031,hair if male else stone,parent)
    lines('Strays',fly,.00038 if male else .002,grey if male else stone,parent)
def wing(s,rage):
    # Each vane has a raised rachis, staggered barbs, tapered tip and camber.
    shafts=[]
    for layer in range(5):
        rows=[];verts=[];faces=[]
        count=19+layer*3
        for i in range(count):
            u=i/(count-1);a=sin(u*pi*.5)
            x=.107+.375*a
            z=1.26+.295*sin(pi*u)-.14*u
            if rage:z+=.26*sin(pi*u)+.083*u
            y=.144+.073*a-.028*layer
            dx=.077+.105*u;dz=-(.34+.38*u)
            scale=[1,.73,.53,.36,.22][layer]*rng.uniform(.92,1.06)
            w=(.039-.0035*layer)*rng.uniform(.87,1.13)
            path=[];offset=len(verts)
            for j in range(23):
                t=j/22
                px=x+dx*scale*(t+.32*sin(t*pi));pz=z+dz*scale*t
                py=y+.092*t*t+.0028*i-.026*sin(pi*t)+.037*exp(-t*12)
                width=w*(.48+.56*sin(t*pi))*max(.018,(1-t**4)**.8)
                path.append((s*px,py-.009,pz,1-t*.94))
                for k in range(12):
                    r=cos(k*pi/6)
                    verts.append((s*(px+r*width),py-.005*sin(k*pi/6)-.005*(1-abs(r)),pz+r*width*.36))
                    if j:
                        l=offset+j*12+k;n=offset+j*12+(k+1)%12
                        f=(l-12,n-12,n,l);faces.append(f if s==1 else f[::-1])
            shafts.append(path)
        mesh('Remiges '+str(layer+1),verts,faces,stone,sub=1)
    lines('Quills',shafts,.0026,stone)
    tube('Wing arch',[(s*(.107+.375*sin(u*pi*.5)),.092+.073*sin(u*pi*.5),1.26+(.555 if rage else .295)*sin(pi*u)-(.057 if rage else .14)*u,.057*(1-.88*u)) for u in np.arange(33)/32],stone,7,.035)
def hands(v,g,s,wrist,direction,male,roll):
    joint=v[np.unique(g['joint-'+('l' if s==1 else 'r')+'-hand'])].mean(0)
    D=V(direction).normalized();axis=V((s*.38,-.82,-.48)).normalized()
    R=Matrix.Rotation(roll,3,D)@axis.rotation_difference(D).to_matrix()
    p=(v-joint)@np.array(R).T
    part('Hand',p+np.array(wrist),g,(p@np.array(D)>-.038)&(s*v[:,0]>.32),skin if male else stone,sub=2)
def angel(rage):
    start('II   Lament' if rage else 'I   Benediction',.15 if rage else -1.31)
    v,g=form(False)
    h=.163 if rage else 0
    head(v,g,False,rage,(0,-.31 if rage else 0,1.498-h))
    # Full length pleats, raised knee in pursuit.
    rows=cloth('Gown',[(.009,.308,.247,0,.013),(.035,.275,.206,0,.019),(.16,.234,.18,-.01,.01),(.43,.201,.164,-.015,-.008),(.67,.184,.154,.008,0),(.835,.172,.137,0,0),(.988-h*.3,.126,.103,0,-h*.36)],stone,19,.093,.014,224,6.25)
    o=col.objects['Gown'] if not rage else next(o for o in col.objects if o.name.startswith('Gown'))
    if rage:
        for p in o.data.vertices:
            x,y,z=p.co
            p.co.y-=.352*exp(-((x+.123)/.143)**2-((z-.48)/.327)**2)*clip(-y*9)
    for s in [-1,1]:
        foot=v.copy();foot[:,0]-=s*.062;foot[:,1]-=.018 if s<0 else -.052
        if rage:foot[:,1]-=.143 if s<0 else -.089
        part('Feet',foot,g,(s*v[:,0]>0)&(v[:,2]<.144),stone)
        wing(s,rage)
    # Collar drapes bridge the shoulder folds.
    for j in range(3):
        row=[]
        for a in np.arange(65)*pi/64:
            row.append((-.168*cos(a),-.059-h*1.55-(.112+j*.006)*sin(a),1.319-h-(.083+j*.017)*sin(a)**2+.009*sin(9*a+j)))
        for i in range(len(row)):
            x,y,z=row[i];row[i]=(x,y+.026,z,.94*sin(pi*i/64)**.54)
        lines('Neckline',[row],.009,stone)
    cloth('Bodice',[(.935-.3*h,.132,.107,0,-h*.36),(1.02-.4*h,.128,.102,0,-h*.48),(1.19-.71*h,.169,.135,0,-.024-h),(1.284-h,.203,.11,0,-h*1.41),(1.322-h,.15,.091,0,-h*1.55),(1.344-h,.062,.065,0,-.026-h*1.74)],stone,16,.082,.011,192,-11)
    cloth('Girdle',[(.932-h*.3,.14,.116,0,-h*.36),(.955-h*.3,.151,.123,0,-h*.36),(.98-h*.3,.15,.124,0,-h*.36)],stone,8,.033,.014)
    for s in [-1,1]:
        sh=V((s*.151,-h*1.39,1.273-h))
        elbow=V((s*.258,-.057,1.055))
        end=V((s*.348,-.244,.982));direction=(s*.52,-.85,-.22)
        if rage:
            elbow=V((s*.274,-.49 if s<0 else -.206,1.08 if s<0 else .915))
            end=V((s*.096,-.697,1.081)) if s<0 else V((.401,-.375,.732))
            direction=(-.32,-.76,-.45) if s<0 else (.16,-.54,-.86)
        path=[]
        for j in range(21):
            t=j/20
            p=sh.lerp(elbow,t*2) if t<.5 else elbow.lerp(end,t*2-1)
            path.append((*p,.033+.044*(1-t)+.008*sin(13*t)+.004*sin(31*t)))
        path.insert(0,(*(sh+V((-s*.071,.008,-.013))),.028))
        tube('Sleeve',path,stone,11,.104)
        hands(v,g,s,end,direction,False,s*(1.53 if rage else 2.36))
        cloth('Falling drape',[(elbow.z-.348,.051,.07,elbow.x,elbow.y+.052),(elbow.z-.24,.062,.074,elbow.x,elbow.y+.022),(elbow.z-.08,.08,.092,elbow.x,elbow.y),(elbow.z+.026,.083,.072,elbow.x,elbow.y),(elbow.z+.086,.064,.066,elbow.x-s*.031,elbow.y+.012)],stone,10,.114,.039,96,9)

def watch(peek=False):
    global wool
    original=wool
    if peek:wool=material('Oxblood',(.114,.028,.019),64,.8,0,.52)
    start('IV   The Watchman | Wynd',4) if peek else start('III   The Watchman',1.36)
    v,g=form(True)
    head(v,g,True,False,(0,-.018,1.617))
    cloth('Kirtle',[(.463,.253,.208,0,.021),(.507,.247,.201,0,.02),(.86,.198,.156,0,0),(1.04,.16,.132,0,-.012),(1.119,.185,.15,0,-.017),(1.272,.194,.152,0,-.018),(1.397,.238,.118,0,-.007),(1.453,.087,.092,0,0)],wool,26,.056,.019,256)
    cloth('Cowl',[(1.336,.252,.181,0,0),(1.401,.237,.166,0,-.011),(1.439,.163,.135,0,-.009),(1.467,.134,.121,0,0),(1.496,.102,.096,0,0),(1.474,.061,.062,0,-.023)],wool,9,.067,.048)
    for j in range(3):
        cloth('Folded hood',[(1.377+j*.023,.183-j*.017,.163-j*.013,0,-.015),(1.415+j*.022,.194-j*.018,.17-j*.011,0,-.011),(1.439+j*.024,.156-j*.009,.143-j*.008,0,0),(1.463+j*.021,.098,.096,0,0)],wool,7,.064,.035,128)
    cloth('Belt',[(1.013,.188,.155,0,-.012),(1.049,.186,.154,0,-.012)],leather,8,.012,.004)
    ring(0,-.171,1.029,.031,.018,.0035)
    ring(.104,-.177,.936,.031,.031,.004)
    lines('Keeper',[[(.096,-.15,1.056),(.104,-.18,1.01),(.105,-.176,.962)]],.012,leather)
    for i in range(4):
        x=.081+i*.014;z=.897+.003*abs(i-1);h=z-rng.uniform(.059,.102)
        ring(x,-.181,z,.009,.012,.002)
        lines('Key',[[(x,-.181,z-.01),(x+.009,-.189,h),(x+.023,-.19,h)],[(x+.009,-.189,h+.009),(x+.018,-.189,h+.009)]],.0022,bronze)
    cloth('Purse',[(.748,.047,.027,-.128,-.185),(.778,.083,.043,-.128,-.188),(.86,.067,.038,-.128,-.181),(.895,.052,.021,-.128,-.176)],leather,7,.067)
    for s in [-1,1]:
        x=-.128+s*.037
        lines('Straps',[[(x+.038,-.134,1.041),(x,-.194,.922),(x,-.202,.868)]],.008,leather)
        tube('Hose',[(s*.126,0,.072,.043),(s*.126,0,.175,.039),(s*.122,.004,.342,.073),(s*.12,-.013,.462,.053),(s*.118,-.026,.519,.061),(s*.109,0,.66,.082)],hose,8,.024)
        if peek and s==-1:
            tube('Crooked sleeve',[(-.131,0,1.37,.052),(-.221,0,1.351,.08),(-.251,-.06,1.132,.083),(-.222,-.162,1.069,.06),(-.181,-.274,1.215,.037),(-.121,-.298,1.255,.038),(-.107,-.303,1.271,.033)],wool,14,.116)
            tube('Leather cuff',[(-.165,-.28,1.224,.046),(-.142,-.298,1.246,.044),(-.098,-.304,1.274,.038),(-.091,-.305,1.281,.029)],leather,8,.025)
            hands(v,g,s,(-.107,-.303,1.271),(.89,-.235,.39),True,1.57)
        else:
            tube('Gathered sleeve',[(s*.121,0,1.379,.04),(s*.192,0,1.386,.066),(s*.217,0,1.363,.074),(s*.241,0,1.267,.073),(s*.247,.025,1.199,.072),(s*.244,.063,1.103,.073),(s*.198,.141,1.006,.062),(s*.106,.202,.975,.047)],wool,17,.116)
            hands(v,g,s,(s*.106,.202,.975),(-s,.17,-.26),True,0)
        x=s*.126
        cloth('Boot',[(.021,.063,.139,x,-.061),(.05,.067,.146,x,-.066),(.077,.062,.129,x,-.056),(.111,.054,.071,x,0),(.149,.063,.059,x,0),(.174,.068,.062,x,0)],leather,8,.042,.016,96)
        ball('Sole',(x,-.064,.019),(.069,.155,.019),leather)
        lines('Boot ties',[[(x+s*.049,-.027,.153),(x,-.081,.124),(x-s*.045,-.063,.101)],[(x-s*.05,-.022,.156),(x,-.076,.129),(x+s*.05,-.058,.094)]],.004,leather)
    wool=original
    if peek:
        # Shift the upper body out of cover, keeping both boots planted.
        for ob in list(col.objects):
            if ob.parent!=base:continue
            if ob.type=='EMPTY':
                ob.location.x-=.297;ob.location.z-=.04;ob.rotation_euler=(.055,-.22,-.047)
                continue
            def lean(p):
                t=clip((p.z-.72)/.94);p.x-=.318*t*t;p.z-=.04*t*t
            if ob.type=='MESH':
                if ob.location.length:lean(ob.location)
                else:
                    for vtx in ob.data.vertices:lean(vtx.co)
            elif ob.type=='CURVE':
                for spline in ob.data.splines:
                    for pt in spline.points:lean(pt.co)
        masonry=material('Jamb',(.14,.127,.107),24,.84,0,.6)
        for i in range(12):
            b.ops.mesh.primitive_cube_add(size=1)
            temp=b.context.object;d=temp.data;b.data.objects.remove(temp,do_unlink=True)
            o=obj('Jamb',d,masonry);o.location=(.167,-.245,.09+i*.18)
            for p in d.vertices:p.co.x*=.689;p.co.y*=.101;p.co.z*=.179
            for p in d.polygons:p.use_smooth=False
            mod=o.modifiers.new('Worn arris','BEVEL');mod.width=.002;mod.segments=3
def aim(o,target):
    o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(pos,power,size,color):
    b.ops.object.light_add(type='AREA',location=pos);o=b.context.object
    o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,1))
def studio(version=''):
    b.ops.mesh.primitive_plane_add(size=100)
    b.context.object.data.materials.append(material('Slate',(.055,.061,.074),1,.75,0,.17))
    sc.world=b.data.worlds.new('Mist');sc.world.color=(.21,.225,.26)
    light((2.65,-1.4,2.7),51,1.15,(1,.78,.64))
    light((-3,-3,4),300,2.5,(1,.89,.77))
    light((3,-2,2.6),185,2,(.69,.8,1))
    light((1,1.6,3),345,1.6,(1,.93,.84))
    b.ops.object.camera_add(location=(.59,-8,2.01))
    cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.05;aim(cam,(-.064,0,.886))
    sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=True
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    if any(d.type=='OPTIX' for d in prefs.devices):
        for d in prefs.devices:d.use=d.type=='OPTIX'
        sc.cycles.device='GPU'
    sc.render.resolution_x=2160;sc.render.resolution_y=1100
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
    b.ops.object.select_all(action='DESELECT')
    b.context.preferences.filepaths.save_version=0
    if version:
        sc.render.resolution_x=2880;sc.render.resolution_y=1466
        sc.cycles.samples=32
        sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath='//Figures'+version+'.png'
    b.ops.wm.save_as_mainfile(filepath=str(out/('Figures'+version+'.blend')),compress=True)
    b.ops.render.render(write_still=True)
    cam.location=(3.39,-5,1.45);aim(cam,(3.713,0,1.382));cam.data.ortho_scale=.736
    sc.render.resolution_x=1000;sc.render.resolution_y=1060
    sc.render.filepath='//Wynd'+version+'.png';b.ops.render.render(write_still=True)
    for x,y,z,title in [(-1.31,0,1.495,'Calm'),(.15,-.31,1.29,'Pursuit'),(1.36,0,1.612,'Stalker')]:
        cam.location=(x+1.15,y-4,z+.2);aim(cam,(x,y,z));cam.data.ortho_scale=.42
        sc.render.resolution_x=880;sc.render.resolution_y=840
        sc.render.filepath='//'+title+version+'.png';b.ops.render.render(write_still=True)
if __name__=='__main__':
    angel(False)
    angel(True)
    watch()
    watch(True)
    studio()
